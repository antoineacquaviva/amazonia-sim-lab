"""Labo de mesure : comparaison appariée et séquentielle de deux variantes du jeu.

Une « cellule » est un couple (bot, objectif). Dans chaque cellule, la référence et la variante
jouent les mêmes tables avec les mêmes tirages et la même graine de bot ; on ne mesure que les
écarts par paire. Chaque taille de table pèse autant, quel que soit le nombre de paires. Le nombre
de paires double à chaque regard, et la mesure s'arrête dès que l'écart est connu à la précision
visée (jamais avant 96 paires), que le plafond de paires est atteint ou que le budget de temps est
épuisé. Le temps laissé par les cellules rapides est redonné aux cellules imprécises.

Le résultat tient en un petit dictionnaire (quelques centaines d'octets par cellule), lisible par
un humain comme par une IA sans charger de gros rapport.
"""

from __future__ import annotations

import hashlib
import json
import math
import multiprocessing as mp
import platform
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, fields
from typing import Any

from bots import AGENT_KINDS, ObjectiveMode, make_agent
from campaigns.metrics_s3 import (
    MEASURE_JOUEE,
    MEASURE_NON_JOUEE,
    extract_game_sample,
    tile_measure_status,
)
from campaigns.runner_s5 import _BALANCED_BY_N, _git_head_sha
from campaigns.stats import (
    cluster_stats,
    compute_engine_bots_sha256,
    t_crit_two_sided,
)
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, UNIVERSAL_ORDER, CircleSpec
from engine.catalog import ALL_TILE_IDS, CATALOG_30_TILES
from engine.core import play_game
from engine.regles import PARADE_COUCHE_MODES, PROFILS_PISTE
from engine.rng import GameScenario
from engine.state import (
    HORLOGES_PISTE_TACTIQUES,
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    RULESET_PROFILES,
    GameConfig,
    GameState,
)

SCHEMA = "labo-v1"

# Options de GameConfig qu'une variante peut modifier
CONFIG_KEYS: tuple[str, ...] = (
    "difficulty",
    "chiffres_graves",
    "start_bulldozer_override",
    "start_abatteuse_override",
    "neutralized_tiles",
    "hidden_neutralized_tiles",
    "neutralize_nid_ponte",
    "no_defenders_mode",
    "open_paravents_bound",
    "wave2_confirm_pass",
    "forbid_infiltrer",
    "undifferentiated_machines_probe",
    "disable_triomphe",
    "build_wave2_only",
    "build_end_of_turn",
    "auto_order_same_player",
    "preplan_wave2",
    "early_oiseaux_die",
    "piste_tactiques",
    "tactiques_params",
    "repousse_symbols",
    "dotation_pieges_poses",
    "dotation_anneaux_poses",
    "dotation_insectes_poses",
    # « La Clairière aux Racines » (active par défaut) et ses deux témoins
    "clairiere",
    "clairiere_cases_sombres_min",
    "eveil_marge_veilleurs",
    "tapir_clairiere",
    "termitiere_clairiere",
    # Dossier 2ter (socle simplifié actif par défaut : zone d'Oubli fixe 1..5) et témoins
    "gardiens_vague1",
    "tambour_appel",
    "oubli_case_entiere",
    "oubli_zone_fixe",
    "oubli_zone_modulee",
    "cheffe_chantier_entame",
    # Socle Volet 3A (maintien après Combat par défaut ; options d'essai conservées)
    "parade_maintien",
    "parade_couche",
    "profil_piste",
    # Volet 3B (options à l'essai : remparts des 3 peuples et recul sur Parade)
    "parade_super_recul",
    "caiman_recul",
    "atele_coeur",
    "toucan_frein",
    "permutation_16_19",
    "guepier_sur_place",
    "ibijau_double_glisse",
    "insectes_depart_2",
    # Dossier 4 — Volet 4A (pré-choix direct du dé des Oiseaux dès la 2e vague)
    "oiseaux_prechoix_vague2",
    # Profil de règles explicite (v1_0_rc ou v1_0_candidat)
    "ruleset_profile",
    "central_card_override",
    "central_track_overrides",
    "parcelle_init_bulldozer",
    "parcelle_init_abatteuse",
    "parcelle_init_piege_reptiles",
    "parcelles_init_insectes",
    "sans_arret_presage",
    "presage_seuils_override",
)

# Les trois valeurs d'une fin anticipée demandées par l'auteur (décision 13)
OBJECTIFS_TROIS: tuple[str, ...] = (
    ObjectiveMode.CONSERVATION_PURE.value,
    ObjectiveMode.EQUILIBRE.value,
    ObjectiveMode.TRIOMPHE_PRIORITAIRE.value,
)
OBJECTIF_LIBELLES: dict[str, str] = {
    ObjectiveMode.CONSERVATION_PURE.value: "fin anticipée sans bonus",
    ObjectiveMode.EQUILIBRE.value: "fin anticipée avec bonus",
    ObjectiveMode.TRIOMPHE_PRIORITAIRE.value: "fin anticipée prioritaire",
    ObjectiveMode.SEUIL.value: "seuil de réussite",
    "FIXE": "objectif propre au bot",
}
# Profils dont make_agent transmet réellement l'objectif demandé
_KINDS_WITH_OBJECTIVE: frozenset[str] = frozenset(
    (
        "C1_BULLE_AVEUGLE",
        "H1_PARAVENTS_OUVERTS",
        "B3_ATTENTIF",
        "B3_PRUDENT",
        "B4_EXPERT",
        "B5_QUASI_OPTIMAL",
        "B3_SANS_APPARIEMENT",
        "B4_SANS_APPARIEMENT",
        "STYLE_JARDINIER",
        "STYLE_SABOTEUR",
        "STYLE_CONTROLEUR",
        "STYLE_ETOUFFEUR",
        "STYLE_EGOISTE",
        "STYLE_CLAIRIERE",
        # 3e famille (déroulement par le moteur, sans barème)
        "B6_ROLLOUT",
        "B6_ROLLOUT_X2",
        "B6_ROLLOUT_X4",
    )
)
_SEARCH_KINDS: frozenset[str] = frozenset(
    ("B4_EXPERT", "B5_QUASI_OPTIMAL", "H1_PARAVENTS_OUVERTS", "B4_SANS_APPARIEMENT")
)
_ROLLOUT_KINDS: frozenset[str] = frozenset(
    ("B6_ROLLOUT", "B6_ROLLOUT_X2", "B6_ROLLOUT_X4")
)
_RANDOM_KINDS: frozenset[str] = frozenset(
    ("B0_UNIFORME", "B0_FAMILLES", "B0_FORET_SANS_DEFENSE")
)


def _bot_family(kind: str) -> str:
    """Famille méthodologique d'un profil de bot (Arbitrage 2A Porte 0)."""
    if kind in _ROLLOUT_KINDS:
        return "deroulement"
    if kind in _SEARCH_KINDS:
        return "recherche"
    if kind in _RANDOM_KINDS:
        return "aleatoire"
    return "heuristique"


LOOKS: tuple[int, ...] = (24, 48, 96, 192, 384, 768, 1536, 3072, 6144)
# Aucun arrêt sur la précision ou sur l'absence de différence avant ce nombre de paires :
# à 24 paires, un écart rare passe inaperçu et l'intervalle de Student couvre mal.
MIN_STOP_PAIRS = 96
# Ordre de passage des cellules : les bots rapides d'abord, pour qu'ils concluent à coup sûr
_KIND_COST: dict[str, int] = {
    "B4_EXPERT": 1,
    "B4_SANS_APPARIEMENT": 1,
    "H1_PARAVENTS_OUVERTS": 1,
    "B5_QUASI_OPTIMAL": 2,
    "B6_ROLLOUT": 2,
    "B6_ROLLOUT_X2": 3,
    "B6_ROLLOUT_X4": 4,
}

VERDICT_IDENTIQUE = "IDENTIQUE"
VERDICT_POSITIF = "EFFET_POSITIF"
VERDICT_NEGATIF = "EFFET_NEGATIF"
VERDICT_NEGLIGEABLE = "NEGLIGEABLE"
VERDICT_INDETERMINE = "INDETERMINE"
VERDICT_NON_MESURABLE = "NON_MESURABLE"

ConfigItems = tuple[tuple[str, Any], ...]


def _freeze(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(v) for v in value)
    return value


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _coerce(key: str, value: Any, raw: str) -> Any:
    """Vérifie le type d'une valeur de variante ; lève ValueError plutôt que de deviner."""
    default = _DEFAULTS[key]
    bad = ValueError(f"Valeur invalide pour {key} : {raw!r} (défaut : {json.dumps(_jsonable(default))})")
    if key in ("neutralized_tiles", "hidden_neutralized_tiles"):
        tiles = (value,) if isinstance(value, str) else value
        if not isinstance(tiles, (list, tuple)) or not all(isinstance(t, str) for t in tiles):
            raise bad
        unknown = [t for t in tiles if t not in ALL_TILE_IDS]
        if unknown:
            raise ValueError(f"Tuiles inconnues : {unknown}")
        return tuple(sorted(tiles))
    if key == "difficulty":
        if value not in DIFFICULTIES:
            raise ValueError(f"Difficulté inconnue : {raw!r}. Niveaux : {', '.join(DIFFICULTIES)}")
        return value
    if key == "parade_couche":
        if not isinstance(value, str) or value not in PARADE_COUCHE_MODES:
            raise ValueError(
                f"parade_couche invalide : {raw!r}. Valeurs : {', '.join(PARADE_COUCHE_MODES)}"
            )
        return value
    if key == "profil_piste":
        if not isinstance(value, str) or value not in PROFILS_PISTE:
            raise ValueError(
                f"profil_piste invalide : {raw!r}. Valeurs : {', '.join(PROFILS_PISTE)}"
            )
        return value
    if key == "ruleset_profile":
        if not isinstance(value, str) or value not in RULESET_PROFILES:
            raise ValueError(
                f"ruleset_profile invalide : {raw!r}. Valeurs : {', '.join(RULESET_PROFILES)}"
            )
        return value
    if key == "central_card_override":
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError(f"central_card_override invalide : {raw!r}")
        return value
    if key == "central_track_overrides":
        if not isinstance(value, (list, tuple, dict)):
            raise ValueError(f"central_track_overrides invalide : {raw!r}")
        if isinstance(value, dict):
            return tuple(
                sorted(
                    (
                        str(k),
                        tuple(int(x) for x in v),
                    )
                    for k, v in value.items()
                )
            )
        return tuple(
            sorted(
                (str(item[0]), tuple(int(x) for x in item[1]))
                for item in value
            )
        )
    if key == "presage_seuils_override":
        if value is None:
            return None
        if isinstance(value, dict):
            return tuple(
                sorted(
                    (
                        f"#{int(str(k).strip()):02d}"
                        if str(k).strip().isdigit()
                        else str(k).strip(),
                        tuple(int(x) for x in v),
                    )
                    for k, v in value.items()
                )
            )
        if isinstance(value, (list, tuple)):
            return tuple(
                sorted(
                    (
                        f"#{int(str(item[0]).strip()):02d}"
                        if str(item[0]).strip().isdigit()
                        else str(item[0]).strip(),
                        tuple(int(x) for x in item[1]),
                    )
                    for item in value
                )
            )
        raise ValueError(f"presage_seuils_override invalide : {raw!r}")
    if key == "parcelles_init_insectes":
        if value is None:
            return None
        if not isinstance(value, (list, tuple)) or not all(_is_int(v) for v in value):
            raise bad
        return tuple(int(v) for v in value)
    if isinstance(default, bool):
        if value is not True and value is not False:
            raise ValueError(f"{key} attend true ou false, pas {raw!r}")
        return value
    if default is None or _is_int(default):
        if not (_is_int(value) or (value is None and default is None)):
            raise bad
        return value
    if key in ("chiffres_graves", "repousse_symbols"):
        if not isinstance(value, list) or not all(_is_int(v) for v in value):
            raise bad
        return tuple(value)
    if key == "piste_tactiques":
        if isinstance(value, str) and value.strip().upper() in HORLOGES_PISTE_TACTIQUES:
            return HORLOGES_PISTE_TACTIQUES[value.strip().upper()]
        ok = isinstance(value, list) and all(
            isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) for x in v) for v in value
        )
    else:  # tactiques_params
        ok = isinstance(value, list) and all(
            isinstance(v, list)
            and len(v) == 3
            and isinstance(v[0], str)
            and _is_int(v[1])
            and _is_int(v[2])
            for v in value
        )
    if not ok:
        raise bad
    return _freeze(value)


def parse_overrides(items: Sequence[str]) -> ConfigItems:
    """Convertit des « clé=valeur » (valeur au format JSON) en options de GameConfig triées.

    Le texte brut n'est accepté que pour une difficulté, un identifiant de tuile ou les options
    chaînes (`parade_couche`, `profil_piste`, `ruleset_profile`, `piste_tactiques`).
    """
    out: dict[str, Any] = {}
    for item in items:
        key, sep, raw = item.partition("=")
        key = key.strip()
        if not sep or key not in CONFIG_KEYS:
            raise ValueError(
                f"Option de variante inconnue : {item!r}. Options : {', '.join(CONFIG_KEYS)}"
            )
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            if key not in (
                "difficulty",
                "neutralized_tiles",
                "hidden_neutralized_tiles",
                "parade_couche",
                "profil_piste",
                "ruleset_profile",
                "central_card_override",
                "piste_tactiques",
            ):
                raise ValueError(
                    f"Valeur illisible pour {key} : {raw!r} (format JSON attendu, par exemple true ou [1,1,2])"
                ) from None
            value = raw.strip()
        out[key] = _coerce(key, value, raw)
    return tuple(sorted(out.items()))


def _jsonable(value: Any) -> Any:
    return sorted(value) if isinstance(value, frozenset) else value


def config_defaults() -> dict[str, Any]:
    """Valeurs par défaut des options réglables (le jeu v1.0-rc5)."""
    by_name = {f.name: f.default for f in fields(GameConfig)}
    return {key: _jsonable(by_name[key]) for key in CONFIG_KEYS}


_DEFAULTS: dict[str, Any] = config_defaults()


@dataclass(frozen=True, slots=True)
class Bras:
    """Un bras de la comparaison : des options de GameConfig et, au besoin, un bot imposé."""

    config: ConfigItems = ()
    bot: str | None = None

    def describe(self) -> dict[str, Any]:
        d: dict[str, Any] = {k: v for k, v in self.config}
        if self.bot is not None:
            d["bot"] = self.bot
        return d if d else {"jeu": "v1.0-rc5 par défaut"}


def _neutralized(arm: Bras) -> frozenset[str]:
    return frozenset(dict(arm.config).get("neutralized_tiles", ()))


def table_pools(
    required_tiles: frozenset[str] = frozenset(),
    n_players: Sequence[int] = (3, 4, 5, 6),
    excluded_tiles: frozenset[str] = frozenset(),
) -> list[list[CircleSpec]]:
    """Tables éligibles, une liste par taille, chacune dans un ordre qui équilibre Peuples et tuiles.

    Une table est éligible si toutes les tuiles requises y siègent et aucune des tuiles exclues.
    """
    sizes = sorted(set(n_players))
    if not sizes or any(n not in _BALANCED_BY_N for n in sizes):
        raise ValueError(f"Tailles de table invalides : {tuple(n_players)} (3 à 6 joueurs)")
    pools = [
        [
            c
            for c in _BALANCED_BY_N[n]
            if required_tiles <= set(c.active_tiles) and not (excluded_tiles & set(c.active_tiles))
        ]
        for n in sizes
    ]
    pools = [pool for pool in pools if pool]
    if not pools:
        sans = f" sans {sorted(excluded_tiles)}" if excluded_tiles else ""
        raise ValueError(
            f"Aucune table ne réunit {sorted(required_tiles)}{sans} à {tuple(sizes)} joueurs"
        )
    return pools


def pair_table(
    pools: Sequence[Sequence[CircleSpec]], diffs: Sequence[str], i: int
) -> tuple[CircleSpec, str]:
    """Table et difficulté de la paire i.

    Les tailles de table alternent : chacune pèse autant dans tout préfixe, et les petites tailles
    reviennent avec d'autres tirages quand leurs tables sont épuisées. La difficulté alterne d'une
    table à la suivante et bascule à chaque nouveau passage sur la même table.
    """
    slot = i % len(pools)
    rnd = i // len(pools)
    pool = pools[slot]
    pos, cycle = rnd % len(pool), rnd // len(pool)
    return (pool[pos], diffs[(pos + slot + cycle) % len(diffs)])


# Tâche picklable : (circle_id, difficulté, graine tirages, graine bot, bot, objectif, options, tuiles suivies)
_Task = tuple[int, str, int, int, str, str, ConfigItems, tuple[str, ...]]
# Résultat : (score officiel, score T7, palets initiaux, fin anticipée, tuiles suivies bâties,
# empreinte de l'état final, somme des tours de construction des tuiles suivies, déclenchements
# de leurs pouvoirs, voie de la fin anticipée). Les six premiers champs disent si deux parties
# sont les mêmes.
_Outcome = tuple[int, int, int, bool, int, str, int, int, str]
_N_IDENTITY = 6
# Voies d'une fin anticipée, dans l'ordre du constat
VOIES_DE_FIN: tuple[tuple[str, str], ...] = (
    ("eveil", OUTCOME_TRIOMPHE_EVEIL),
    ("sommeil", OUTCOME_TRIOMPHE_SOMMEIL),
    ("double", OUTCOME_TRIOMPHE_DOUBLE),
)

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}


def _play(task: _Task) -> _Outcome:
    cid, difficulty, sc_seed, bot_seed, kind, objective, config_items, watch = task
    circle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(config_items)
    neut = frozenset(kw.pop("neutralized_tiles", ()))
    h_neut = frozenset(kw.pop("hidden_neutralized_tiles", ()))
    diff = str(kw.pop("difficulty", difficulty))  # seulement si les deux bras la fixent
    if kind == "B0_FORET_SANS_DEFENSE":
        kw.setdefault("no_defenders_mode", True)
    if kind == "H1_PARAVENTS_OUVERTS":
        kw.setdefault("open_paravents_bound", True)
    cfg = GameConfig(
        peuples=circle.peuples,
        difficulty=diff,
        neutralized_tiles=neut,
        hidden_neutralized_tiles=h_neut,
        continue_after_triomphe=True,
        **kw,
    )
    st = GameState(cfg)
    obj = ObjectiveMode.EQUILIBRE if objective == "FIXE" else ObjectiveMode(objective)
    ag = make_agent(kind, bot_seed=bot_seed, objective=obj)
    play_game(st, GameScenario.generate(sc_seed), ag, check_invariants=False)
    smp = extract_game_sample(st, cid, 0, scenario_seed=sc_seed, bot_seed=bot_seed)
    built = dict(smp.tile_built_turn)
    return (
        smp.official_score_final,
        smp.t7_score_final,
        smp.total_palets,
        smp.is_triomphe,
        sum(1 for t in watch if t in built),
        hashlib.sha256(repr(st.canonical_snapshot()[:-1]).encode("utf-8")).hexdigest()[:12],
        sum(built[t] for t in watch if t in built),
        sum(dict(smp.tile_activations).get(t, 0) for t in watch),
        smp.official_outcome if smp.is_triomphe else "",
    )


def _ci(values: Sequence[float], alpha: float = 0.05) -> tuple[float, float, float, float]:
    """(moyenne, borne basse, borne haute, écart-type) ; bornes = moyenne si moins de 2 valeurs."""
    n = len(values)
    mean, se, _lo, _hi, _p = cluster_stats(values)
    if n < 2:
        return (mean, mean, mean, 0.0)
    half = t_crit_two_sided(n - 1, alpha) * se
    return (mean, mean - half, mean + half, se * math.sqrt(n))


def _r(x: float, nd: int = 2) -> float:
    return round(float(x), nd)


def _metric(deltas: Sequence[float], ref_values: Sequence[float]) -> dict[str, Any]:
    mean, lo, hi, _sd = _ci(deltas)
    return {
        "reference": _r(sum(ref_values) / float(len(ref_values))),
        "ecart": _r(mean),
        "ic95": [_r(lo), _r(hi)] if len(deltas) >= 2 else None,
    }


def _decide(
    deltas: Sequence[float], seuil: float, precision: float, *, identical: bool | None = None
) -> tuple[str, str | None]:
    """Retourne (verdict, raison d'arrêt ou None s'il faut continuer).

    La règle d'arrêt ne regarde que la précision atteinte (demi-largeur de l'IC à 95 %), jamais le
    signe de l'écart : multiplier les regards ne fabrique donc pas d'effet. Avec une précision
    visée égale à la moitié du seuil, l'arrêt sur la précision tranche toujours : l'intervalle
    exclut zéro ou tient dans ± le seuil.
    """
    n = len(deltas)
    can_stop = n >= MIN_STOP_PAIRS
    if identical is None:
        identical = all(d == 0.0 for d in deltas)
    if identical:
        return (VERDICT_IDENTIQUE, "AUCUNE_DIFFERENCE" if can_stop else None)
    if n < 2:
        return (VERDICT_INDETERMINE, None)
    _mean, lo95, hi95, _sd = _ci(deltas, 0.05)
    if -seuil <= lo95 and hi95 <= seuil:
        verdict = VERDICT_NEGLIGEABLE
    elif lo95 > 0.0:
        verdict = VERDICT_POSITIF
    elif hi95 < 0.0:
        verdict = VERDICT_NEGATIF
    else:
        verdict = VERDICT_INDETERMINE
    half95 = 0.5 * (hi95 - lo95)
    return (verdict, "PRECISION_ATTEINTE" if can_stop and half95 <= precision else None)


class _Cell:
    """Une cellule (bot, objectif) : mesure reprenable tant qu'il reste du budget."""

    def __init__(
        self,
        kind: str,
        objective: str,
        reference: Bras,
        variante: Bras,
        pools: Sequence[Sequence[CircleSpec]],
        diffs: Sequence[str],
        *,
        seuil: float,
        precision: float,
        max_pairs: int,
        base_seed: int,
        watch: tuple[str, ...],
        watch_in_reference: bool,
    ) -> None:
        self.kind = kind
        self.objective = objective
        self.reference = reference
        self.variante = variante
        self.pools = pools
        self.diffs = list(diffs)
        self.seuil = seuil
        self.precision = precision
        self.base_seed = base_seed
        self.watch = watch
        self.watch_in_reference = watch_in_reference
        self.looks = [n for n in LOOKS if n < max_pairs] + [max_pairs]
        self.refs: list[_Outcome] = []
        self.vars: list[_Outcome] = []
        self.verdict = VERDICT_INDETERMINE
        self.stop: str | None = None
        self.seconds = 0.0

    @property
    def resumable(self) -> bool:
        return self.stop == "BUDGET_DE_TEMPS"

    def _tasks(self, start: int, end: int) -> list[_Task]:
        ref_kind = self.reference.bot or self.kind
        var_kind = self.variante.bot or self.kind
        tasks: list[_Task] = []
        for i in range(start, end):
            c, diff = pair_table(self.pools, self.diffs, i)
            sc_seed = self.base_seed * 1_000_003 + i * 7919
            b_seed = self.base_seed * 1_000_033 + i * 104_729 + 17
            common = (c.circle_id, diff, sc_seed, b_seed)
            tasks.append((*common, ref_kind, self.objective, self.reference.config, self.watch))
            tasks.append((*common, var_kind, self.objective, self.variante.config, self.watch))
        return tasks

    def advance(
        self, deadline: float, run_map: Callable[[list[_Task]], list[_Outcome]]
    ) -> None:
        """Enchaîne les regards jusqu'à un arrêt (précision, plafond) ou jusqu'à l'échéance."""
        self.stop = None
        for target in self.looks:
            done = len(self.refs)
            if target <= done:
                continue
            if done > 0:
                per_pair = self.seconds / float(done)
                if time.perf_counter() + per_pair * (target - done) > deadline:
                    self.stop = "BUDGET_DE_TEMPS"
                    return
            t0 = time.perf_counter()
            outs = run_map(self._tasks(done, target))
            self.seconds += time.perf_counter() - t0
            self.refs.extend(outs[0::2])
            self.vars.extend(outs[1::2])
            self.verdict, reason = _decide(
                self._deltas(0), self.seuil, self.precision, identical=self._n_changed() == 0
            )
            if reason is not None:
                self.stop = reason
                return
        self.stop = "PLAFOND_DE_PAIRES"

    @property
    def cost_rank(self) -> int:
        kinds = (self.reference.bot or self.kind, self.variante.bot or self.kind)
        return max(_KIND_COST.get(k, 0) for k in kinds)

    def _n_changed(self) -> int:
        """Paires dont le score, la fin ou l'état final diffère entre les deux bras."""
        return sum(
            1
            for r, v in zip(self.refs, self.vars, strict=True)
            if r[:_N_IDENTITY] != v[:_N_IDENTITY]
        )

    def _deltas(self, idx: int) -> list[float]:
        return [float(int(v[idx]) - int(r[idx])) for r, v in zip(self.refs, self.vars, strict=True)]

    def report(self) -> dict[str, Any]:
        refs, vars_ = self.refs, self.vars
        n = len(refs)
        ref_kind = self.reference.bot or self.kind
        var_kind = self.variante.bot or self.kind
        d_off = self._deltas(0)
        d_pct = [
            100.0 * (v[0] / float(v[2]) - r[0] / float(r[2])) for r, v in zip(refs, vars_, strict=True)
        ]
        d_tri = [100.0 * (float(v[3]) - float(r[3])) for r, v in zip(refs, vars_, strict=True)]
        _mean, _lo, _hi, sd = _ci(d_off)
        wins = sum(1.0 if d > 0.0 else (0.5 if d == 0.0 else 0.0) for d in d_off)
        cell: dict[str, Any] = {
            # Le bot qui joue vraiment : celui des bras quand ils le nomment, sinon celui de la cellule
            "bot": ref_kind if ref_kind == var_kind else f"{ref_kind} -> {var_kind}",
            "famille_bot": _bot_family(var_kind),
            "objectif": self.objective,
            "n_paires": n,
            "arret": self.stop,
            "verdict": self.verdict,
            "score_officiel_arbres": _metric(d_off, [float(r[0]) for r in refs]),
            "score_officiel_pct_foret": _metric(d_pct, [100.0 * r[0] / float(r[2]) for r in refs]),
            "score_tour7_arbres": _metric(self._deltas(1), [float(r[1]) for r in refs]),
            "fins_anticipees_pct": _metric(d_tri, [100.0 * float(r[3]) for r in refs]),
            # Part des parties finies par chaque voie, dans chaque bras
            "fins_par_voie_pct": {
                nom: {
                    "reference": _r(100.0 * sum(1 for o in refs if o[8] == code) / float(n)),
                    "variante": _r(100.0 * sum(1 for o in vars_ if o[8] == code) / float(n)),
                }
                for nom, code in VOIES_DE_FIN
            },
            "prob_superiorite_pct": _r(100.0 * wins / float(n), 1),
            "parties_changees_pct": _r(100.0 * self._n_changed() / float(n), 1),
            "ecart_type_des_ecarts": _r(sd),
            "secondes": _r(self.seconds, 1),
        }
        if self.verdict == VERDICT_IDENTIQUE:
            # Zéro différence sur n paires : borne haute à 95 % de la part de parties changées
            cell["parties_changees_borne95_pct"] = _r(100.0 * (1.0 - 0.05 ** (1.0 / float(n))), 1)
        if self.verdict == VERDICT_INDETERMINE and sd > 0.0:
            # Repère de planification : paires pour détecter un vrai écart égal au seuil avec 80 %
            # de puissance et un risque bilatéral de 5 % : n = (1,96 + 0,84)² × sd² / seuil²
            cell["paires_pour_detecter_le_seuil"] = math.ceil(
                7.85 * sd * sd / (self.seuil * self.seuil)
            )
        if self.watch:
            src = refs if self.watch_in_reference else vars_
            n_built = sum(1 for o in src if o[4] == len(self.watch))
            status = tile_measure_status(n_built, n)
            cell["tuiles_suivies_baties_pct"] = _r(100.0 * n_built / float(n), 1)
            cell["measure_status"] = status
            if len(self.watch) == 1 and n_built > 0:
                built_games = [o for o in src if o[4] == 1]
                cell["tour_moyen_de_construction"] = _r(sum(o[6] for o in built_games) / float(n_built), 1)
                cell["declenchements_par_partie_batie"] = _r(
                    sum(o[7] for o in built_games) / float(n_built), 2
                )
            if status == MEASURE_NON_JOUEE:
                # Le bot ne bâtit pas la tuile : l'écart mesure le bot, pas la tuile
                cell["verdict"] = VERDICT_NON_MESURABLE
        return cell


def _robustness(cells: Sequence[dict[str, Any]]) -> dict[str, Any]:
    verdicts = [str(c["verdict"]) for c in cells]
    families = {str(c["famille_bot"]) for c in cells}
    non_random_families = families - {"aleatoire"}
    firm = [v for v in verdicts if v not in (VERDICT_INDETERMINE, VERDICT_NON_MESURABLE)]
    groups = {VERDICT_NEGLIGEABLE if v == VERDICT_IDENTIQUE else v for v in firm}
    if len(groups) >= 2:
        label = "DEPEND_DU_BOT_OU_DE_L_OBJECTIF"
    elif not firm:
        label = "RIEN_D_ETABLI"
    elif len(firm) < len(verdicts) or len(cells) < 2 or len(non_random_families) < 2:
        label = "A_CONFIRMER"
    else:
        label = "ROBUSTE"
    return {
        "verdict": label,
        "n_cellules": len(cells),
        "familles_de_bots": sorted(families),
        "verdicts": verdicts,
    }


def compare(
    reference: Bras,
    variante: Bras,
    *,
    bots: Sequence[str] = ("B4_EXPERT",),
    objectifs: Sequence[str] = (ObjectiveMode.EQUILIBRE.value,),
    seuil_arbres: float = 1.0,
    precision_arbres: float | None = None,
    max_pairs: int = 768,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
    avec_tuiles: Sequence[str] = (),
    sans_tuiles: Sequence[str] = (),
) -> dict[str, Any]:
    """Compare une variante à une référence et retourne un constat compact (schéma labo-v1).

    `avec_tuiles` et `sans_tuiles` restreignent la mesure aux tables où ces tuiles siègent, ou
    ne siègent pas : c'est ce qui isole une règle des cartes qui l'accompagnent.
    """
    for t in (*avec_tuiles, *sans_tuiles):
        if t not in ALL_TILE_IDS:
            raise ValueError(f"Tuile inconnue : {t!r}")
    if set(avec_tuiles) & set(sans_tuiles):
        raise ValueError("Une même tuile ne peut pas être demandée et exclue")
    for kind in (*bots, *(b for b in (reference.bot, variante.bot) if b is not None)):
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    if seuil_arbres <= 0.0 or max_pairs < 2:
        raise ValueError("seuil_arbres doit être > 0 et max_pairs >= 2")
    # Valide les options avant de lancer le moindre calcul
    for arm in (reference, variante):
        kw = dict(arm.config)
        kw.pop("neutralized_tiles", None)
        GameConfig(peuples=("M", "R", "O"), **kw)

    if seuil_arbres <= 0.0:
        raise ValueError("seuil_arbres doit être > 0")
    precision = 0.5 * seuil_arbres if precision_arbres is None else float(precision_arbres)
    if precision <= 0.0:
        raise ValueError("precision_arbres doit être > 0")
    if not bots or not objectifs or not difficulties:
        raise ValueError("Il faut au moins un bot, un objectif et une difficulté")
    if max_pairs < 2:
        raise ValueError("max_pairs doit être >= 2")
    for obj in objectifs:
        ObjectiveMode(obj)
    fixes = ["difficulty" in dict(arm.config) for arm in (reference, variante)]
    if fixes[0] != fixes[1]:
        raise ValueError(
            "difficulty ne peut pas être fixée dans un seul bras : l'autre jouerait les deux "
            "niveaux. Fixe-la dans les deux bras, ou restreins la mesure avec difficulties "
            "(--difficulte)."
        )
    neut_ref, neut_var = _neutralized(reference), _neutralized(variante)
    watch = tuple(sorted(neut_ref ^ neut_var))
    watch_in_reference = bool(watch) and set(watch) <= set(neut_var)
    pools = table_pools(
        frozenset(neut_ref | neut_var) | frozenset(avec_tuiles),
        n_players,
        frozenset(sans_tuiles),
    )
    diffs = list(difficulties)

    # Si les deux bras imposent leur bot, la liste de bots ne change plus rien : une seule famille
    both_fixed = reference.bot is not None and variante.bot is not None
    cells_plan: list[tuple[str, str]] = []
    for kind in (bots[0],) if both_fixed else bots:
        kinds = (reference.bot or kind, variante.bot or kind)
        uses_objective = any(k in _KINDS_WITH_OBJECTIVE for k in kinds)
        for obj in objectifs if uses_objective else ("FIXE",):
            if (kind, obj) not in cells_plan:
                cells_plan.append((kind, obj))

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    try:

        def _run_map(tasks: list[_Task]) -> list[_Outcome]:
            if pool is None:
                return [_play(t) for t in tasks]
            return pool.map(_play, tasks, chunksize=max(1, len(tasks) // (n_workers * 8)))

        states = [
            _Cell(
                kind,
                obj,
                reference,
                variante,
                pools,
                diffs,
                seuil=seuil_arbres,
                precision=precision,
                max_pairs=max_pairs,
                base_seed=base_seed,
                watch=watch,
                watch_in_reference=watch_in_reference,
            )
            for kind, obj in cells_plan
        ]
        # Le premier regard (24 paires) est toujours joué. Ensuite : parts égales, bots rapides
        # d'abord, puis le temps restant va aux cellules que le temps seul a arrêtées.
        pending = sorted(states, key=lambda c: c.cost_rank)
        while pending:
            progressed = False
            for idx, cell_state in enumerate(pending):
                remaining = budget_s - (time.perf_counter() - t0)
                share = max(0.0, remaining) / float(len(pending) - idx)
                before = len(cell_state.refs)
                cell_state.advance(time.perf_counter() + share, _run_map)
                progressed = progressed or len(cell_state.refs) > before
            pending = [c for c in pending if c.resumable]
            if not progressed:
                break
        cells = [c.report() for c in states]
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    return {
        "schema": SCHEMA,
        "question": question,
        "reference": reference.describe(),
        "variante": variante.describe(),
        "sens": "ecart = variante - reference, sur tables, tirages et graines de bot identiques",
        "seuil_arbres": seuil_arbres,
        "precision_visee_arbres": precision,
        "tables_eligibles": sum(len(pool) for pool in pools),
        **(
            {"tables": {"avec": sorted(avec_tuiles), "sans": sorted(sans_tuiles)}}
            if avec_tuiles or sans_tuiles
            else {}
        ),
        "tailles_de_table": [pool[0].n_players for pool in pools],
        "difficultes": diffs,
        "cellules": cells,
        "robustesse": _robustness(cells),
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": 2 * sum(int(c["n_paires"]) for c in cells),
            "secondes": _r(time.perf_counter() - t0, 1),
        },
    }


# Diagnostics de l'état des lieux par tuile
DIAG_JAMAIS_BATIE = "JAMAIS_BATIE"
DIAG_RAREMENT_BATIE = "RAREMENT_BATIE"
DIAG_POUVOIR_MUET = "POUVOIR_MUET"
DIAG_POUVOIR_UTILE = "POUVOIR_UTILE"
DIAG_POUVOIR_NUISIBLE = "POUVOIR_NUISIBLE"
DIAG_SANS_EFFET_NET = "SANS_EFFET_NET"
DIAG_A_PRECISER = "A_PRECISER"
# Sous cette part de parties changées, une tuile bâtie est dite muette
SEUIL_POUVOIR_MUET_PCT = 5.0


def tile_diagnosis(built_pct: float, changed_pct: float, verdict: str) -> str:
    """Classe l'usage d'une tuile par un bot : d'abord la pose, puis l'effet de son pouvoir."""
    status = tile_measure_status(round(built_pct * 10.0), 1000)
    if status == MEASURE_NON_JOUEE:
        return DIAG_JAMAIS_BATIE
    if status != MEASURE_JOUEE:
        return DIAG_RAREMENT_BATIE
    if changed_pct < SEUIL_POUVOIR_MUET_PCT:
        return DIAG_POUVOIR_MUET
    return {
        VERDICT_POSITIF: DIAG_POUVOIR_UTILE,
        VERDICT_NEGATIF: DIAG_POUVOIR_NUISIBLE,
        VERDICT_NEGLIGEABLE: DIAG_SANS_EFFET_NET,
        VERDICT_IDENTIQUE: DIAG_POUVOIR_MUET,
    }.get(verdict, DIAG_A_PRECISER)


def examen_tuiles(
    *,
    bots: Sequence[str] = ("B3_ATTENTIF",),
    tiles: Sequence[str] = ALL_TILE_IDS,
    pairs: int = 96,
    seuil_arbres: float = 1.0,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    workers: int = 2,
    base_seed: int = 20261223,
) -> dict[str, Any]:
    """État des lieux : pour chaque tuile et chaque bot, la tuile est-elle bâtie, et que vaut son pouvoir ?

    Chaque ligne compare le jeu normal au même jeu où la tuile est neutralisée (elle se bâtit et
    repousse, mais son pouvoir est éteint), sur les tables qui la contiennent. Le nombre de paires
    est fixe : il n'y a pas d'arrêt anticipé, donc pas de regard répété sur les données.
    """
    for kind in bots:
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    unknown = [t for t in tiles if t not in ALL_TILE_IDS]
    if unknown or not tiles or not bots:
        raise ValueError(f"Tuiles inconnues ou liste vide : {unknown}")
    if pairs < 24:
        raise ValueError("Il faut au moins 24 paires par tuile")
    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    rows: list[dict[str, Any]] = []
    try:

        def _run_map(tasks: list[_Task]) -> list[_Outcome]:
            if pool is None:
                return [_play(t) for t in tasks]
            return pool.map(_play, tasks, chunksize=max(1, len(tasks) // (n_workers * 8)))

        plan = [(kind, tid) for kind in sorted(bots, key=lambda k: _KIND_COST.get(k, 0)) for tid in tiles]
        for idx, (kind, tid) in enumerate(plan):
            cell = _Cell(
                kind,
                ObjectiveMode.EQUILIBRE.value if kind in _KINDS_WITH_OBJECTIVE else "FIXE",
                Bras(config=(("neutralized_tiles", (tid,)),)),
                Bras(),
                table_pools(frozenset({tid})),
                list(difficulties),
                seuil=seuil_arbres,
                precision=1e-9,
                max_pairs=pairs,
                base_seed=base_seed,
                watch=(tid,),
                watch_in_reference=False,
            )
            remaining = budget_s - (time.perf_counter() - t0)
            cell.advance(time.perf_counter() + max(0.0, remaining) / float(len(plan) - idx), _run_map)
            rep = cell.report()
            verdict = str(rep["verdict"])
            tdef = CATALOG_30_TILES[tid]
            rows.append(
                {
                    "tuile": tid,
                    "nom": tdef.name,
                    "famille": tdef.famille,
                    "bot": kind,
                    "n_paires": rep["n_paires"],
                    "batie_pct": rep["tuiles_suivies_baties_pct"],
                    "tour_moyen_de_construction": rep.get("tour_moyen_de_construction"),
                    "declenchements_par_partie_batie": rep.get("declenchements_par_partie_batie"),
                    "parties_changees_pct": rep["parties_changees_pct"],
                    "valeur_arbres": rep["score_officiel_arbres"],
                    "verdict": verdict,
                    "diagnostic": tile_diagnosis(
                        float(rep["tuiles_suivies_baties_pct"]),
                        float(rep["parties_changees_pct"]),
                        verdict,
                    ),
                }
            )
    finally:
        if pool is not None:
            pool.close()
            pool.join()
    counts: dict[str, dict[str, int]] = {}
    for row in rows:
        by_bot = counts.setdefault(str(row["bot"]), {})
        by_bot[str(row["diagnostic"])] = by_bot.get(str(row["diagnostic"]), 0) + 1
    return {
        "schema": SCHEMA,
        "examen": "tuiles",
        "sens": "valeur = jeu normal - même jeu avec le pouvoir de la tuile éteint, en arbres",
        "paires_visees": pairs,
        "seuil_arbres": seuil_arbres,
        "lignes": rows,
        "bilan_par_bot": {bot: dict(sorted(c.items())) for bot, c in counts.items()},
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": 2 * sum(int(r["n_paires"]) for r in rows),
            "secondes": _r(time.perf_counter() - t0, 1),
        },
    }


def render_examen(result: dict[str, Any]) -> str:
    """Une ligne par tuile et par bot."""
    lines = [
        f"Valeur = jeu normal - même jeu avec le pouvoir de la tuile éteint, en arbres ({result['paires_visees']} paires visées par tuile)",
        "tuile | bot | bâtie % | tour | déclench. | parties changées % | valeur [IC95] | diagnostic",
    ]
    for r in result["lignes"]:
        val = r["valeur_arbres"]
        ic = "" if val["ic95"] is None else f" [{val['ic95'][0]:+.1f} ; {val['ic95'][1]:+.1f}]"
        tour = "-" if r["tour_moyen_de_construction"] is None else r["tour_moyen_de_construction"]
        decl = "-" if r["declenchements_par_partie_batie"] is None else r["declenchements_par_partie_batie"]
        court = "" if r["n_paires"] >= result["paires_visees"] else f" ({r['n_paires']} paires)"
        lines.append(
            f"{r['tuile']} {r['nom']} | {r['bot']} | {r['batie_pct']} | {tour} | {decl} | "
            f"{r['parties_changees_pct']} | {val['ecart']:+.2f}{ic} | {r['diagnostic']}{court}"
        )
    for bot, counts in result["bilan_par_bot"].items():
        lines.append(f"Bilan {bot} : " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    tr = result["tracabilite"]
    lines.append(
        f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s"
    )
    return "\n".join(lines)


def render_text(result: dict[str, Any]) -> str:
    """Résumé lisible d'un constat (une ligne par cellule)."""
    lines: list[str] = []
    if result.get("question"):
        lines.append(f"Question : {result['question']}")
    lines.append(f"Référence : {json.dumps(result['reference'], ensure_ascii=False)}")
    lines.append(f"Variante  : {json.dumps(result['variante'], ensure_ascii=False)}")
    lines.append(
        f"Écart = variante - référence, en arbres au score officiel "
        f"(seuil d'intérêt : {result['seuil_arbres']} arbre)"
    )
    tables = result.get("tables")
    if tables:
        morceaux = [
            f"{mot} {', '.join(ids)}" for mot, ids in (("avec", tables["avec"]), ("sans", tables["sans"])) if ids
        ]
        lines.append(f"Tables : {' ; '.join(morceaux)} ({result['tables_eligibles']} tables)")
    for c in result["cellules"]:
        off = c["score_officiel_arbres"]
        tri = c["fins_anticipees_pct"]
        ic = "IC95 indisponible" if off["ic95"] is None else f"IC95 [{off['ic95'][0]:+.2f} ; {off['ic95'][1]:+.2f}]"
        extra = ""
        voies = c.get("fins_par_voie_pct")
        if voies:
            extra = " | " + ", ".join(
                f"{nom} {voies[cle]['reference']} -> {voies[cle]['variante']} %"
                for nom, cle in (("Éveil", "eveil"), ("Sommeil", "sommeil"), ("les deux", "double"))
            )
        if "measure_status" in c:
            extra += f" | tuile bâtie {c['tuiles_suivies_baties_pct']} % ({c['measure_status']})"
        if "parties_changees_borne95_pct" in c:
            extra += f" | moins de {c['parties_changees_borne95_pct']} % de parties changées"
        if "paires_pour_detecter_le_seuil" in c:
            extra += (
                f" | repère : ~{c['paires_pour_detecter_le_seuil']} paires pour détecter "
                f"{result['seuil_arbres']} arbre"
            )
        lines.append(
            f"- {c['bot']} / {OBJECTIF_LIBELLES.get(c['objectif'], c['objectif'])} : "
            f"{off['ecart']:+.2f} arbre(s), {ic}, réf. {off['reference']} | "
            f"fins anticipées {tri['reference']} % ({tri['ecart']:+.1f}) | "
            f"{c['n_paires']} paires, {c['secondes']} s | {c['verdict']} ({c['arret']}){extra}"
        )
    rob = result["robustesse"]
    tr = result["tracabilite"]
    lines.append(f"Robustesse : {rob['verdict']} ({rob['n_cellules']} cellule(s), {', '.join(rob['familles_de_bots'])})")
    lines.append(
        f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s"
    )
    return "\n".join(lines)


BANC_D3A_BOTS: tuple[str, ...] = ("B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT")
REF_D3A_TRIPLET: tuple[bool, str, str] = (False, "aucun", "1-1-2-3-4")
_D3A_STRATES_8: tuple[tuple[int, str], ...] = (
    (0, "NORMAL"),
    (1, "DIFFICILE"),
    (2, "NORMAL"),
    (3, "DIFFICILE"),
    (0, "DIFFICILE"),
    (1, "NORMAL"),
    (2, "DIFFICILE"),
    (3, "NORMAL"),
)

# Tâche picklable : (circle_id, difficulté, graine tirages, graine bot, bot, maintien, couche, piste)
_D3ATask = tuple[int, str, int, int, str, bool, str, str]
# Issue compacte picklable d'une partie Volet 3A
_D3AOutcome = tuple[
    int,  # 0: n_players
    bool,  # 1: diff_is_hard
    int,  # 2: total_palets
    int,  # 3: score_final
    str,  # 4: outcome
    int,  # 5: tour_fin
    int,  # 6: machines_piste
    int,  # 7: m_parade
    int,  # 8: m_parade_couche
    int,  # 9: m_redressements
    int,  # 10: m_oubliees_reve
    int,  # 11: m_oubliees_hors_reve
    int,  # 12: m_alterees
    int,  # 13: m_rayon_rase
    int,  # 14: m_piegees
    int,  # 15: m_percees_ord
    int,  # 16: m_coupes_rases
    int,  # 17: coeurs_tombes
    int,  # 18: tuiles_baties
    int,  # 19: ac_infiltrer
    int,  # 20: ac_enraciner
    int,  # 21: ac_piege
    int,  # 22: ac_passer
    tuple[tuple[str, int], ...],  # 23: (peuple, arbres_debout_final)
    int,  # 24: phys_ops
    int,  # 25: bga_pauses
]


def _play_d3a(task: _D3ATask) -> _D3AOutcome:
    cid, diff, sc_seed, bot_seed, kind, maintien, couche, piste = task
    circle = _CIRCLES_BY_ID[cid]
    cfg = GameConfig(
        peuples=circle.peuples,
        difficulty=diff,
        parade_maintien=maintien,
        parade_couche=couche,
        profil_piste=piste,
    )
    st = GameState(cfg)
    ag = make_agent(kind, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
    res = play_game(st, GameScenario.generate(sc_seed), ag, check_invariants=False)
    m = st.metrics
    ac = m.accalmie_counts
    return (
        cfg.n_players,
        diff == "DIFFICILE",
        cfg.total_initial_palets,
        res.score_final,
        res.outcome,
        res.tour_fin,
        m.total_machine_fates(),
        m.m_fate_parade,
        m.m_parade_couche,
        m.m_redressement_ouverture,
        m.m_fate_etouffe_reve,
        m.m_fate_etouffe_toucan + m.m_fate_captif_anaconda + m.m_fate_etouffe_engagement,
        m.m_fate_alteree,
        m.m_fate_rayon_rase,
        m.m_fate_piegee,
        m.m_fate_percee_ordinaire,
        m.m_fate_percee_coupe_rase,
        sum(1 for r in st.rayons if not r.parcel(5).est_boisee),
        len(m.tile_built_turn),
        int(ac.get("INFILTRER", 0)),
        int(ac.get("ENRACINER", 0)),
        int(ac.get("TENDRE_PIEGE", 0)),
        int(ac.get("PASSER", 0)),
        tuple((r.peuple, r.total_arbres()) for r in st.rayons),
        m.phys_ops,
        m.bga_pauses,
    )


def _summarize_d3a_cell(
    triplet: tuple[bool, str, str],
    bot: str,
    outs: Sequence[_D3AOutcome],
    refs: Sequence[_D3AOutcome],
) -> dict[str, Any]:
    maintien, couche, piste = triplet
    n = len(outs)
    inv = 1.0 / float(n)
    pct_all = [100.0 * o[3] / float(o[2]) for o in outs]
    pct_norm = [100.0 * o[3] / float(o[2]) for o in outs if not o[1]]
    pct_hard = [100.0 * o[3] / float(o[2]) for o in outs if o[1]]
    pct_by_n: dict[str, float | None] = {}
    for nj in (3, 4, 5, 6):
        vals = [100.0 * o[3] / float(o[2]) for o in outs if o[0] == nj]
        pct_by_n[f"{nj}J"] = _r(sum(vals) / float(len(vals)), 2) if vals else None

    deltas = [float(o[3] - r[3]) for o, r in zip(outs, refs, strict=True)]
    mean_d, lo_d, hi_d, _sd_d = _ci(deltas)

    tot_machines = sum(o[6] for o in outs)
    tot_parades = sum(o[7] for o in outs)

    def _mpct(val: int) -> float:
        return _r(100.0 * val / float(tot_machines), 2) if tot_machines > 0 else 0.0

    inf_s = sum(o[19] for o in outs)
    enr_s = sum(o[20] for o in outs)
    pie_s = sum(o[21] for o in outs)
    pas_s = sum(o[22] for o in outs)
    ac_tot = inf_s + enr_s + pie_s + pas_s

    def _ac_pct(val: int) -> float:
        return _r(100.0 * val / float(ac_tot), 1) if ac_tot > 0 else 0.0

    peuple_sums: dict[str, int] = dict.fromkeys(UNIVERSAL_ORDER, 0)
    peuple_cnts: dict[str, int] = dict.fromkeys(UNIVERSAL_ORDER, 0)
    for o in outs:
        for peuple, arb in o[23]:
            peuple_sums[peuple] += arb
            peuple_cnts[peuple] += 1
    arbres_par_peuple = {
        p: _r(peuple_sums[p] / float(peuple_cnts[p]), 2) if peuple_cnts[p] > 0 else None
        for p in UNIVERSAL_ORDER
    }

    tot_tours = sum(max(1, o[5]) for o in outs)
    tot_ops = sum(o[24] for o in outs)
    tot_bga = sum(o[25] for o in outs)
    outs_6j = [o for o in outs if o[0] == 6]
    tot_tours_6j = sum(max(1, o[5]) for o in outs_6j)
    tot_bga_6j = sum(o[25] for o in outs_6j)

    ops_par_tour = _r(tot_ops / float(tot_tours), 2)
    ops_par_partie = _r(tot_ops * inv, 2)
    bga_par_tour = _r(tot_bga / float(tot_tours), 2)
    bga_par_tour_6j = _r(tot_bga_6j / float(tot_tours_6j), 2) if tot_tours_6j > 0 else None

    inf_moy = _r(inf_s * inv, 3)
    enr_moy = _r(enr_s * inv, 3)
    pie_moy = _r(pie_s * inv, 3)
    pas_moy = _r(pas_s * inv, 3)

    return {
        "parade_maintien": maintien,
        "parade_couche": couche,
        "profil_piste": piste,
        "bot": bot,
        "objectif": ObjectiveMode.EQUILIBRE.value,
        "n_paires": n,
        "pct_foret": _r(sum(pct_all) * inv, 2),
        "pct_foret_normal": _r(sum(pct_norm) / float(len(pct_norm)), 2) if pct_norm else None,
        "pct_foret_difficile": _r(sum(pct_hard) / float(len(pct_hard)), 2) if pct_hard else None,
        "pct_foret_par_joueurs": pct_by_n,
        "pct_foret_3j": pct_by_n["3J"],
        "pct_foret_4j": pct_by_n["4J"],
        "pct_foret_5j": pct_by_n["5J"],
        "pct_foret_6j": pct_by_n["6J"],
        "arbres_moy": _r(sum(o[3] for o in outs) * inv, 2),
        "delta_arbres_vs_ref": _r(mean_d, 3),
        "ic95_delta_vs_ref": [_r(lo_d, 3), _r(hi_d, 3)] if n >= 2 else None,
        "pct_tour7": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_DECOMPTE_FINAL) * inv, 1),
        "pct_eveil": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_TRIOMPHE_EVEIL) * inv, 1),
        "pct_sommeil": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_TRIOMPHE_SOMMEIL) * inv, 1),
        "pct_double": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_TRIOMPHE_DOUBLE) * inv, 1),
        "tours_moy": _r(sum(o[5] for o in outs) * inv, 2),
        "machines_piste_par_partie": _r(tot_machines * inv, 2),
        "pct_parades": _mpct(tot_parades),
        "pct_parades_couchant": _mpct(sum(o[8] for o in outs)),
        "pct_parades_couchant_sur_parades": (
            _r(100.0 * sum(o[8] for o in outs) / float(tot_parades), 2) if tot_parades > 0 else 0.0
        ),
        "redressements_par_partie": _r(sum(o[9] for o in outs) * inv, 3),
        "pct_oubliees_reve": _mpct(sum(o[10] for o in outs)),
        "pct_oubliees_hors_reve": _mpct(sum(o[11] for o in outs)),
        "pct_alterees": _mpct(sum(o[12] for o in outs)),
        "pct_rayon_rase": _mpct(sum(o[13] for o in outs)),
        "pct_piegees": _mpct(sum(o[14] for o in outs)),
        "pct_percees_ord": _mpct(sum(o[15] for o in outs)),
        "pct_coupes_rases": _mpct(sum(o[16] for o in outs)),
        "pct_coeurs_tombes": _r(sum(100.0 * o[17] / float(o[0]) for o in outs) * inv, 2),
        "tuiles_baties_moy": _r(sum(o[18] for o in outs) * inv, 2),
        "infiltrations_moy": inf_moy,
        "enracinements_moy": enr_moy,
        "pieges_moy": pie_moy,
        "passer_moy": pas_moy,
        "accalmie": {
            "infiltrations_moy": inf_moy,
            "enracinements_moy": enr_moy,
            "pieges_moy": pie_moy,
            "passer_moy": pas_moy,
            "choix_pct": {
                "INFILTRER": _ac_pct(inf_s),
                "ENRACINER": _ac_pct(enr_s),
                "TENDRE_PIEGE": _ac_pct(pie_s),
                "PASSER": _ac_pct(pas_s),
            },
        },
        "arbres_debout_par_peuple": arbres_par_peuple,
        "phys_ops_par_tour": ops_par_tour,
        "phys_ops_par_partie": ops_par_partie,
        "arrets_bga_par_tour": bga_par_tour,
        "arrets_bga_par_tour_6j": bga_par_tour_6j,
        "charge": {
            "phys_ops_par_tour": ops_par_tour,
            "phys_ops_par_partie": ops_par_partie,
            "arrets_bga_par_tour": bga_par_tour,
            "arrets_bga_par_tour_6j": bga_par_tour_6j,
        },
    }


def banc_d3a(
    *,
    pistes: Sequence[str] = tuple(PROFILS_PISTE),
    maintiens: Sequence[bool] = (False, True),
    couches: Sequence[str] = PARADE_COUCHE_MODES,
    bots: Sequence[str] = BANC_D3A_BOTS,
    paires: int = 192,
    budget_s: float = 120.0,
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Banc de mesure Volet 3A (maintien après Parade, machine couchée, profils de piste)."""
    if paires < 1:
        raise ValueError(f"paires doit être >= 1, reçu {paires}")
    pistes_l = list(dict.fromkeys(str(p) for p in pistes))
    if not pistes_l or any(p not in PROFILS_PISTE for p in pistes_l):
        raise ValueError(f"pistes invalides : {pistes_l!r} (autorisées : {tuple(PROFILS_PISTE)})")
    maintiens_l = list(dict.fromkeys(bool(m) for m in maintiens))
    if not maintiens_l:
        raise ValueError("maintiens ne peut pas être vide")
    couches_l = list(dict.fromkeys(str(c) for c in couches))
    if not couches_l or any(c not in PARADE_COUCHE_MODES for c in couches_l):
        raise ValueError(f"couches invalides : {couches_l!r} (autorisées : {PARADE_COUCHE_MODES})")
    bots_l = list(dict.fromkeys(str(b) for b in bots))
    if not bots_l or any(b not in AGENT_KINDS for b in bots_l):
        raise ValueError(f"bots invalides : {bots_l!r}")

    requested_triplets: list[tuple[bool, str, str]] = [
        (m, c, p) for p in pistes_l for m in maintiens_l for c in couches_l
    ]
    eval_triplets: list[tuple[bool, str, str]] = list(requested_triplets)
    if REF_D3A_TRIPLET not in eval_triplets:
        eval_triplets.insert(0, REF_D3A_TRIPLET)

    pools = table_pools(n_players=(3, 4, 5, 6))
    pair_specs: list[tuple[int, str, int, int]] = []
    for i in range(paires):
        slot, diff = _D3A_STRATES_8[i % 8]
        k = i // 8
        circle = pools[slot][k % len(pools[slot])]
        sc_seed = base_seed * 1_000_003 + i * 7919
        b_seed = base_seed * 1_000_033 + i * 104_729 + 17
        pair_specs.append((circle.circle_id, diff, sc_seed, b_seed))

    arms: list[tuple[tuple[bool, str, str], str]] = [
        (triplet, bot) for triplet in eval_triplets for bot in bots_l
    ]
    outcomes: dict[tuple[tuple[bool, str, str], str], list[_D3AOutcome]] = {
        arm: [] for arm in arms
    }

    t0 = time.perf_counter()
    deadline = t0 + max(0.0, float(budget_s))
    n_done = 0
    arret = "PLAFOND_DE_PAIRES"
    first_batch = min(paires, 24)
    batch_ends: list[int] = [first_batch]
    pos = first_batch
    while pos < paires:
        pos = min(paires, pos + 64)
        batch_ends.append(pos)

    pool = mp.Pool(processes=workers) if workers > 1 else None
    try:
        for target in batch_ends:
            if n_done > 0:
                per_pair = (time.perf_counter() - t0) / float(n_done)
                if time.perf_counter() + per_pair * (target - n_done) > deadline:
                    arret = "BUDGET_DE_TEMPS"
                    break
            batch_specs = pair_specs[n_done:target]
            tasks: list[_D3ATask] = [
                (cid, diff, sc_seed, b_seed, bot, triplet[0], triplet[1], triplet[2])
                for triplet, bot in arms
                for cid, diff, sc_seed, b_seed in batch_specs
            ]
            res_list = (
                [_play_d3a(t) for t in tasks]
                if pool is None
                else pool.map(_play_d3a, tasks, chunksize=4)
            )
            step = len(batch_specs)
            for idx_arm, arm in enumerate(arms):
                outcomes[arm].extend(res_list[idx_arm * step : (idx_arm + 1) * step])
            n_done = target
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    cellules: list[dict[str, Any]] = []
    for p in pistes_l:
        for m in maintiens_l:
            for c in couches_l:
                triplet = (m, c, p)
                for bot in bots_l:
                    cellules.append(
                        _summarize_d3a_cell(
                            triplet,
                            bot,
                            outcomes[(triplet, bot)],
                            outcomes[(REF_D3A_TRIPLET, bot)],
                        )
                    )

    elapsed = time.perf_counter() - t0
    return {
        "schema": "banc-d3a-v1",
        "question": question,
        "reference": {
            "parade_maintien": REF_D3A_TRIPLET[0],
            "parade_couche": REF_D3A_TRIPLET[1],
            "profil_piste": REF_D3A_TRIPLET[2],
        },
        "plan": {
            "paires_demandees": paires,
            "paires_jouees": n_done,
            "arret": arret,
            "pistes": pistes_l,
            "maintiens": maintiens_l,
            "couches": couches_l,
            "bots": bots_l,
            "strates": "8 strates égales {NORMAL, DIFFICILE} x {3, 4, 5, 6}",
        },
        "cellules": cellules,
        "tracabilite": {
            "commit": _git_head_sha(),
            "empreinte_moteur_bots": compute_engine_bots_sha256(),
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "graine": base_seed,
            "parties": n_done * len(arms),
            "secondes": _r(elapsed, 2),
        },
    }


def render_banc_d3a(report: dict[str, Any]) -> str:
    """Résumé lisible d'un banc Volet 3A (une ligne par cellule)."""
    plan = report["plan"]
    tr = report["tracabilite"]
    lines: list[str] = []
    if report.get("question"):
        lines.append(f"Question : {report['question']}")
    lines.append(
        f"Banc Volet 3A — {plan['paires_jouees']}/{plan['paires_demandees']} paire(s) CRN ({plan['arret']}), "
        f"réf. (maintien=False, couche=aucun, piste=1-1-2-3-4)"
    )
    lines.append(
        "piste | maint | couche | bot | %forêt (N/D) | arbres | Δ vs réf. [IC95] | %T7/%Év/%So | %Par/%Couch/Redr | ops/t | bga/t"
    )
    for c in report["cellules"]:
        ic = c["ic95_delta_vs_ref"]
        ic_s = "n.d." if ic is None else f"[{ic[0]:+.2f};{ic[1]:+.2f}]"
        pn = "-" if c["pct_foret_normal"] is None else f"{c['pct_foret_normal']:.1f}"
        pd = "-" if c["pct_foret_difficile"] is None else f"{c['pct_foret_difficile']:.1f}"
        lines.append(
            f"{c['profil_piste']} | {int(c['parade_maintien'])} | {c['parade_couche']} | {c['bot']} | "
            f"{c['pct_foret']:.1f} ({pn}/{pd}) | {c['arbres_moy']:.2f} | "
            f"{c['delta_arbres_vs_ref']:+.2f} {ic_s} | "
            f"{c['pct_tour7']:.1f}/{c['pct_eveil']:.1f}/{c['pct_sommeil']:.1f} | "
            f"{c['pct_parades']:.1f}/{c['pct_parades_couchant']:.1f}/{c['redressements_par_partie']:.2f} | "
            f"{c['phys_ops_par_tour']:.1f} | {c['arrets_bga_par_tour']:.2f}"
        )
    lines.append(
        f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s"
    )
    return "\n".join(lines)


D3B_OPTION_KEYS: tuple[str, ...] = (
    "parade_super_recul",
    "caiman_recul",
    "atele_coeur",
    "toucan_frein",
    "permutation_16_19",
    "guepier_sur_place",
    "ibijau_double_glisse",
    "insectes_depart_2",
)
D3B_TILES_WATCH: tuple[str, ...] = ("#01", "#03", "#05", "#12", "#16", "#18", "#19")

_D3B_SOCLE: dict[str, bool] = {k: False for k in D3B_OPTION_KEYS}

_D3B_NOYAU: dict[str, bool] = {
    **_D3B_SOCLE,
    "caiman_recul": True,
    "atele_coeur": True,
    "toucan_frein": True,
    "permutation_16_19": True,
    "guepier_sur_place": True,
}

BANC_D3B_PRESETS: dict[str, dict[str, bool]] = {
    "socle": dict(_D3B_SOCLE),
    "recul_seul": {**_D3B_SOCLE, "parade_super_recul": True},
    "noyau": dict(_D3B_NOYAU),
    "noyau_recul": {**_D3B_NOYAU, "parade_super_recul": True},
    "noyau_ibijau": {**_D3B_NOYAU, "ibijau_double_glisse": True},
    "noyau_ins2": {**_D3B_NOYAU, "insectes_depart_2": True},
    "complet_epure": {
        **_D3B_NOYAU,
        "ibijau_double_glisse": True,
        "insectes_depart_2": True,
    },
    "complet_recul": {
        **_D3B_NOYAU,
        "ibijau_double_glisse": True,
        "insectes_depart_2": True,
        "parade_super_recul": True,
    },
}
BANC_D3B_BOTS: tuple[str, ...] = BANC_D3A_BOTS
REF_D3B_PRESET: str = "socle"

# Tâche picklable : (circle_id, difficulté, graine tirages, graine bot, bot, preset)
_D3BTask = tuple[int, str, int, int, str, str]
# Issue compacte picklable d'une partie Volet 3B
_D3BOutcome = tuple[
    int,  # 0: n_players
    bool,  # 1: diff_is_hard
    int,  # 2: total_palets
    int,  # 3: score_final
    str,  # 4: outcome
    int,  # 5: tour_fin
    int,  # 6: machines_piste
    int,  # 7: m_parade
    int,  # 8: m_parade_couche
    int,  # 9: m_redressements
    int,  # 10: m_oubliees_reve
    int,  # 11: m_oubliees_hors_reve
    int,  # 12: m_alterees
    int,  # 13: m_rayon_rase
    int,  # 14: m_piegees
    int,  # 15: m_percees_ord
    int,  # 16: m_coupes_rases
    int,  # 17: coeurs_tombes
    int,  # 18: tuiles_baties
    int,  # 19: ac_infiltrer
    int,  # 20: ac_enraciner
    int,  # 21: ac_piege
    int,  # 22: ac_passer
    tuple[tuple[str, int], ...],  # 23: (peuple, arbres_debout_final)
    int,  # 24: phys_ops
    int,  # 25: bga_pauses
    int,  # 26: m_parade_recul
    tuple[tuple[str, bool, bool, bool, int], ...],  # 27: (tid, in_circle, built, rooted, acts)
]


def _play_d3b(task: _D3BTask) -> _D3BOutcome:
    cid, diff, sc_seed, bot_seed, kind, preset = task
    circle = _CIRCLES_BY_ID[cid]
    opts = BANC_D3B_PRESETS[preset]
    cfg = GameConfig(
        peuples=circle.peuples,
        difficulty=diff,
        **opts,  # type: ignore[arg-type]
    )
    st = GameState(cfg)
    ag = make_agent(kind, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
    res = play_game(st, GameScenario.generate(sc_seed), ag, check_invariants=False)
    m = st.metrics
    ac = m.accalmie_counts
    act_set = frozenset(cfg.active_tiles)
    t3b = tuple(
        (
            tid,
            tid in act_set,
            tid in m.tile_built_turn,
            tid in m.tile_rooted_turn,
            int(m.tile_activations.get(tid, 0)),
        )
        for tid in D3B_TILES_WATCH
    )
    return (
        cfg.n_players,
        diff == "DIFFICILE",
        cfg.total_initial_palets,
        res.score_final,
        res.outcome,
        res.tour_fin,
        m.total_machine_fates(),
        m.m_fate_parade,
        m.m_parade_couche,
        m.m_redressement_ouverture,
        m.m_fate_etouffe_reve,
        m.m_fate_etouffe_toucan + m.m_fate_captif_anaconda + m.m_fate_etouffe_engagement,
        m.m_fate_alteree,
        m.m_fate_rayon_rase,
        m.m_fate_piegee,
        m.m_fate_percee_ordinaire,
        m.m_fate_percee_coupe_rase,
        sum(1 for r in st.rayons if not r.parcel(5).est_boisee),
        len(m.tile_built_turn),
        int(ac.get("INFILTRER", 0)),
        int(ac.get("ENRACINER", 0)),
        int(ac.get("TENDRE_PIEGE", 0)),
        int(ac.get("PASSER", 0)),
        tuple((r.peuple, r.total_arbres()) for r in st.rayons),
        m.phys_ops,
        m.bga_pauses,
        m.m_parade_recul,
        t3b,
    )


def _summarize_d3b_cell(
    preset: str,
    bot: str,
    outs: Sequence[_D3BOutcome],
    refs: Sequence[_D3BOutcome],
) -> dict[str, Any]:
    raw_opts = BANC_D3B_PRESETS[preset]
    full_opts = {k: bool(raw_opts.get(k, False)) for k in D3B_OPTION_KEYS}
    n = len(outs)
    inv = 1.0 / float(n)
    pct_all = [100.0 * o[3] / float(o[2]) for o in outs]
    pct_norm = [100.0 * o[3] / float(o[2]) for o in outs if not o[1]]
    pct_hard = [100.0 * o[3] / float(o[2]) for o in outs if o[1]]
    pct_by_n: dict[str, float | None] = {}
    for nj in (3, 4, 5, 6):
        vals = [100.0 * o[3] / float(o[2]) for o in outs if o[0] == nj]
        pct_by_n[f"{nj}J"] = _r(sum(vals) / float(len(vals)), 2) if vals else None

    deltas = [float(o[3] - r[3]) for o, r in zip(outs, refs, strict=True)]
    mean_d, lo_d, hi_d, _sd_d = _ci(deltas)

    tot_machines = sum(o[6] for o in outs)
    tot_parades = sum(o[7] for o in outs)
    tot_reculs = sum(o[26] for o in outs)

    def _mpct(val: int) -> float:
        return _r(100.0 * val / float(tot_machines), 2) if tot_machines > 0 else 0.0

    inf_s = sum(o[19] for o in outs)
    enr_s = sum(o[20] for o in outs)
    pie_s = sum(o[21] for o in outs)
    pas_s = sum(o[22] for o in outs)
    ac_tot = inf_s + enr_s + pie_s + pas_s

    def _ac_pct(val: int) -> float:
        return _r(100.0 * val / float(ac_tot), 1) if ac_tot > 0 else 0.0

    peuple_sums: dict[str, int] = dict.fromkeys(UNIVERSAL_ORDER, 0)
    peuple_cnts: dict[str, int] = dict.fromkeys(UNIVERSAL_ORDER, 0)
    for o in outs:
        for peuple, arb in o[23]:
            peuple_sums[peuple] += arb
            peuple_cnts[peuple] += 1
    arbres_par_peuple = {
        p: _r(peuple_sums[p] / float(peuple_cnts[p]), 2) if peuple_cnts[p] > 0 else None
        for p in UNIVERSAL_ORDER
    }

    tuiles_3b: dict[str, dict[str, Any]] = {}
    for idx_t, tid in enumerate(D3B_TILES_WATCH):
        pres = [o[27][idx_t] for o in outs if o[27][idx_t][1]]
        n_pres = len(pres)
        if n_pres > 0:
            n_bat = sum(1 for x in pres if x[2])
            n_enr = sum(1 for x in pres if x[3])
            tot_act = sum(x[4] for x in pres)
            tuiles_3b[tid] = {
                "parties_presente": n_pres,
                "batie_pct": _r(100.0 * n_bat / float(n_pres), 1),
                "enracinee_pct": _r(100.0 * n_enr / float(n_pres), 1),
                "activations_par_partie_presente": _r(tot_act / float(n_pres), 3),
                "activations_par_partie_batie": (
                    _r(tot_act / float(n_bat), 3) if n_bat > 0 else 0.0
                ),
            }
        else:
            tuiles_3b[tid] = {
                "parties_presente": 0,
                "batie_pct": None,
                "enracinee_pct": None,
                "activations_par_partie_presente": None,
                "activations_par_partie_batie": None,
            }

    tot_tours = sum(max(1, o[5]) for o in outs)
    tot_ops = sum(o[24] for o in outs)
    tot_bga = sum(o[25] for o in outs)
    outs_6j = [o for o in outs if o[0] == 6]
    tot_tours_6j = sum(max(1, o[5]) for o in outs_6j)
    tot_bga_6j = sum(o[25] for o in outs_6j)

    ops_par_tour = _r(tot_ops / float(tot_tours), 2)
    ops_par_partie = _r(tot_ops * inv, 2)
    bga_par_tour = _r(tot_bga / float(tot_tours), 2)
    bga_par_tour_6j = _r(tot_bga_6j / float(tot_tours_6j), 2) if tot_tours_6j > 0 else None

    inf_moy = _r(inf_s * inv, 3)
    enr_moy = _r(enr_s * inv, 3)
    pie_moy = _r(pie_s * inv, 3)
    pas_moy = _r(pas_s * inv, 3)

    return {
        "preset": preset,
        "options": full_opts,
        "bot": bot,
        "objectif": ObjectiveMode.EQUILIBRE.value,
        "n_paires": n,
        "pct_foret": _r(sum(pct_all) * inv, 2),
        "pct_foret_normal": _r(sum(pct_norm) / float(len(pct_norm)), 2) if pct_norm else None,
        "pct_foret_difficile": _r(sum(pct_hard) / float(len(pct_hard)), 2) if pct_hard else None,
        "pct_foret_par_joueurs": pct_by_n,
        "pct_foret_3j": pct_by_n["3J"],
        "pct_foret_4j": pct_by_n["4J"],
        "pct_foret_5j": pct_by_n["5J"],
        "pct_foret_6j": pct_by_n["6J"],
        "arbres_moy": _r(sum(o[3] for o in outs) * inv, 2),
        "delta_arbres_vs_ref": _r(mean_d, 3),
        "ic95_delta_vs_ref": [_r(lo_d, 3), _r(hi_d, 3)] if n >= 2 else None,
        "pct_tour7": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_DECOMPTE_FINAL) * inv, 1),
        "pct_eveil": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_TRIOMPHE_EVEIL) * inv, 1),
        "pct_sommeil": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_TRIOMPHE_SOMMEIL) * inv, 1),
        "pct_double": _r(100.0 * sum(1 for o in outs if o[4] == OUTCOME_TRIOMPHE_DOUBLE) * inv, 1),
        "tours_moy": _r(sum(o[5] for o in outs) * inv, 2),
        "machines_piste_par_partie": _r(tot_machines * inv, 2),
        "pct_parades": _mpct(tot_parades),
        "parade_reculs_par_partie": _r(tot_reculs * inv, 3),
        "pct_parades_reculant": _mpct(tot_reculs),
        "pct_parades_reculant_sur_parades": (
            _r(100.0 * tot_reculs / float(tot_parades), 2) if tot_parades > 0 else 0.0
        ),
        "pct_parades_couchant": _mpct(sum(o[8] for o in outs)),
        "pct_parades_couchant_sur_parades": (
            _r(100.0 * sum(o[8] for o in outs) / float(tot_parades), 2) if tot_parades > 0 else 0.0
        ),
        "redressements_par_partie": _r(sum(o[9] for o in outs) * inv, 3),
        "pct_oubliees_reve": _mpct(sum(o[10] for o in outs)),
        "pct_oubliees_hors_reve": _mpct(sum(o[11] for o in outs)),
        "pct_alterees": _mpct(sum(o[12] for o in outs)),
        "pct_rayon_rase": _mpct(sum(o[13] for o in outs)),
        "pct_piegees": _mpct(sum(o[14] for o in outs)),
        "pct_percees_ord": _mpct(sum(o[15] for o in outs)),
        "pct_coupes_rases": _mpct(sum(o[16] for o in outs)),
        "pct_coeurs_tombes": _r(sum(100.0 * o[17] / float(o[0]) for o in outs) * inv, 2),
        "tuiles_baties_moy": _r(sum(o[18] for o in outs) * inv, 2),
        "tuiles_3b": tuiles_3b,
        "infiltrations_moy": inf_moy,
        "enracinements_moy": enr_moy,
        "pieges_moy": pie_moy,
        "passer_moy": pas_moy,
        "accalmie": {
            "infiltrations_moy": inf_moy,
            "enracinements_moy": enr_moy,
            "pieges_moy": pie_moy,
            "passer_moy": pas_moy,
            "choix_pct": {
                "INFILTRER": _ac_pct(inf_s),
                "ENRACINER": _ac_pct(enr_s),
                "TENDRE_PIEGE": _ac_pct(pie_s),
                "PASSER": _ac_pct(pas_s),
            },
        },
        "arbres_debout_par_peuple": arbres_par_peuple,
        "phys_ops_par_tour": ops_par_tour,
        "phys_ops_par_partie": ops_par_partie,
        "arrets_bga_par_tour": bga_par_tour,
        "arrets_bga_par_tour_6j": bga_par_tour_6j,
        "charge": {
            "phys_ops_par_tour": ops_par_tour,
            "phys_ops_par_partie": ops_par_partie,
            "arrets_bga_par_tour": bga_par_tour,
            "arrets_bga_par_tour_6j": bga_par_tour_6j,
        },
    }


def banc_d3b(
    *,
    presets: Sequence[str] = tuple(BANC_D3B_PRESETS),
    bots: Sequence[str] = BANC_D3B_BOTS,
    paires: int = 192,
    budget_s: float = 120.0,
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Banc de mesure Volet 3B (remparts des 3 peuples, permutation #16/#19 et recul sur Parade)."""
    if paires < 1:
        raise ValueError(f"paires doit être >= 1, reçu {paires}")
    presets_l = list(dict.fromkeys(str(p) for p in presets))
    if not presets_l or any(p not in BANC_D3B_PRESETS for p in presets_l):
        raise ValueError(
            f"presets invalides : {presets_l!r} (autorisés : {tuple(BANC_D3B_PRESETS)})"
        )
    bots_l = list(dict.fromkeys(str(b) for b in bots))
    if not bots_l or any(b not in AGENT_KINDS for b in bots_l):
        raise ValueError(f"bots invalides : {bots_l!r}")

    eval_presets: list[str] = list(presets_l)
    if REF_D3B_PRESET not in eval_presets:
        eval_presets.insert(0, REF_D3B_PRESET)

    pools = table_pools(n_players=(3, 4, 5, 6))
    pair_specs: list[tuple[int, str, int, int]] = []
    for i in range(paires):
        slot, diff = _D3A_STRATES_8[i % 8]
        k = i // 8
        circle = pools[slot][k % len(pools[slot])]
        sc_seed = base_seed * 1_000_003 + i * 7919
        b_seed = base_seed * 1_000_033 + i * 104_729 + 17
        pair_specs.append((circle.circle_id, diff, sc_seed, b_seed))

    arms: list[tuple[str, str]] = [
        (preset, bot) for preset in eval_presets for bot in bots_l
    ]
    outcomes: dict[tuple[str, str], list[_D3BOutcome]] = {arm: [] for arm in arms}

    t0 = time.perf_counter()
    deadline = t0 + max(0.0, float(budget_s))
    n_done = 0
    arret = "PLAFOND_DE_PAIRES"
    first_batch = min(paires, 24)
    batch_ends: list[int] = [first_batch]
    pos = first_batch
    while pos < paires:
        pos = min(paires, pos + 64)
        batch_ends.append(pos)

    pool = mp.Pool(processes=workers) if workers > 1 else None
    try:
        for target in batch_ends:
            if n_done > 0:
                per_pair = (time.perf_counter() - t0) / float(n_done)
                if time.perf_counter() + per_pair * (target - n_done) > deadline:
                    arret = "BUDGET_DE_TEMPS"
                    break
            batch_specs = pair_specs[n_done:target]
            tasks: list[_D3BTask] = [
                (cid, diff, sc_seed, b_seed, bot, preset)
                for preset, bot in arms
                for cid, diff, sc_seed, b_seed in batch_specs
            ]
            res_list = (
                [_play_d3b(t) for t in tasks]
                if pool is None
                else pool.map(_play_d3b, tasks, chunksize=4)
            )
            step = len(batch_specs)
            for idx_arm, arm in enumerate(arms):
                outcomes[arm].extend(res_list[idx_arm * step : (idx_arm + 1) * step])
            n_done = target
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    cellules: list[dict[str, Any]] = []
    for preset in presets_l:
        for bot in bots_l:
            cellules.append(
                _summarize_d3b_cell(
                    preset,
                    bot,
                    outcomes[(preset, bot)],
                    outcomes[(REF_D3B_PRESET, bot)],
                )
            )

    elapsed = time.perf_counter() - t0
    return {
        "schema": "banc-d3b-v1",
        "question": question,
        "reference": {
            "preset": REF_D3B_PRESET,
            "options": {k: False for k in D3B_OPTION_KEYS},
        },
        "plan": {
            "paires_demandees": paires,
            "paires_jouees": n_done,
            "arret": arret,
            "presets": presets_l,
            "bots": bots_l,
            "strates": "8 strates égales {NORMAL, DIFFICILE} x {3, 4, 5, 6}",
        },
        "cellules": cellules,
        "tracabilite": {
            "commit": _git_head_sha(),
            "empreinte_moteur_bots": compute_engine_bots_sha256(),
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "graine": base_seed,
            "parties": n_done * len(arms),
            "secondes": _r(elapsed, 2),
        },
    }


def render_banc_d3b(report: dict[str, Any]) -> str:
    """Résumé lisible d'un banc Volet 3B (une ligne par cellule)."""
    plan = report["plan"]
    tr = report["tracabilite"]
    lines: list[str] = []
    if report.get("question"):
        lines.append(f"Question : {report['question']}")
    lines.append(
        f"Banc Volet 3B — {plan['paires_jouees']}/{plan['paires_demandees']} paire(s) CRN ({plan['arret']}), "
        f"réf. preset={REF_D3B_PRESET} (socle main : maintien=True, piste=1-1-2-3-4)"
    )
    lines.append(
        "preset | bot | %forêt (N/D) | arbres | Δ vs réf. [IC95] | %T7/%Év/%So | %Par/RecPar | ops/t | bga/t"
    )
    for c in report["cellules"]:
        ic = c["ic95_delta_vs_ref"]
        ic_s = "n.d." if ic is None else f"[{ic[0]:+.2f};{ic[1]:+.2f}]"
        pn = "-" if c["pct_foret_normal"] is None else f"{c['pct_foret_normal']:.1f}"
        pd = "-" if c["pct_foret_difficile"] is None else f"{c['pct_foret_difficile']:.1f}"
        lines.append(
            f"{c['preset']} | {c['bot']} | "
            f"{c['pct_foret']:.1f} ({pn}/{pd}) | {c['arbres_moy']:.2f} | "
            f"{c['delta_arbres_vs_ref']:+.2f} {ic_s} | "
            f"{c['pct_tour7']:.1f}/{c['pct_eveil']:.1f}/{c['pct_sommeil']:.1f} | "
            f"{c['pct_parades']:.1f}/{c['parade_reculs_par_partie']:.2f} | "
            f"{c['phys_ops_par_tour']:.1f} | {c['arrets_bga_par_tour']:.2f}"
        )
    lines.append(
        f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s"
    )
    return "\n".join(lines)


__all__ = [
    "BANC_D3A_BOTS",
    "BANC_D3B_BOTS",
    "BANC_D3B_PRESETS",
    "CONFIG_KEYS",
    "D3B_OPTION_KEYS",
    "LOOKS",
    "MIN_STOP_PAIRS",
    "OBJECTIFS_TROIS",
    "REF_D3A_TRIPLET",
    "REF_D3B_PRESET",
    "SCHEMA",
    "Bras",
    "banc_d3a",
    "banc_d3b",
    "compare",
    "config_defaults",
    "examen_tuiles",
    "pair_table",
    "parse_overrides",
    "render_banc_d3a",
    "render_banc_d3b",
    "render_examen",
    "render_text",
    "table_pools",
    "tile_diagnosis",
]
