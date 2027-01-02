"""Instrument Marche 2 : campagnes `v1_0_candidat` sous `FactJournal` (Mode Normal + Sonde 1-2 vs 2-3).

Volets supportés :
- `v1a-socle` : Mode `NORMAL` (`197` naturels et/ou `579` forcés) sur profils choisis.
- `p1-ablation` : Mode `NORMAL`, sonde à 3 bras (`active`, `muette_connue`, `muette_a_l_insu`)
  sur les 30 Grandes Cartes (`64` tables chacune).
- `p2-rejeux` : Mode `NORMAL`, rejeux contrefactuels stratifiés sur `K` avenirs communs +
  choix témoin `B1_DEBUTANT` sur chaque état cloné.
- `p3-cooperation` : Mode `NORMAL`, paires avec/sans convention (dont `B6_ROLLOUT` sans
  convention) et équipes mixtes (`1 B1 + (N-1) Expert`, `1 Expert + (N-1) B1`).
- `v2-difficile` : Mode `DIFFICILE` (Départ `2-3`), uniquement sur les `197` tables naturelles
  avec les mêmes graines d'exploration que le Mode `NORMAL`.

100 % bibliothèque standard Python, compatible CPython 3.12+ et PyPy 3.11.
N'importe jamais `campaigns.registre`, `catalogue`, `lecture`, `controle` ni `mouvements`.
"""

from __future__ import annotations

import copy
import gzip
import hashlib
import json
import platform
import subprocess
import time
from collections.abc import Iterator, Sequence
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from bots import AGENT_KINDS, MixedTeamAgent, ObjectiveMode, make_agent
from campaigns.sonde_candidat import (
    NID_MODE_TEXTE_ENTIER,
    SeatAgentConfig,
    build_candidat_team,
    compute_first_divergence_tour,
    enumerate_394_natural_starts,
    enumerate_1158_forced_starts,
)
from campaigns.stats import compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, CircleSpec
from engine.catalog import ALL_TILE_IDS, CATALOG_30_TILES, FAMILLE_NID
from engine.core import (
    Agent,
    advance_until_decision,
    apply_decision,
    dispatch_agent_decision,
    play_from_cursor,
    play_game,
)
from engine.fin_alternative import derived_seed
from engine.rng import GameScenario
from engine.state import (
    CARTES_REMODELEES,
    DEFAULT_CHIFFRES_GRAVES,
    HORLOGE_H0,
    HORLOGE_H1_ALTERNEE,
    HORLOGE_H2_EQUILIBREE_222,
    HORLOGES_PISTE_TACTIQUES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameState,
)

SCHEMA_MARCHE2: str = "marche2-candidat-v1"
VOLETS_MARCHE2: tuple[str, ...] = (
    "v1a-socle",
    "p1-ablation",
    "p2-rejeux",
    "p3-cooperation",
    "p3-clandestin",
    "v2-difficile",
    "menace-piste",
    "films-zones",
)
BOT_ALIASES: dict[str, str] = {"B0_ALEATOIRE": "B0_UNIFORME"}
P2_ETAPES_CIBLES: tuple[str, ...] = ("2_POSE", "3_OUVERTURE_ASSAUT", "4_CLOTURE")
_SIZES: tuple[int, ...] = (3, 4, 5, 6)
_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

REGLAGES_MARCHE3: dict[str, dict[str, Any]] = {
    "C0_TEMOIN_M2": {
        "chiffres_graves": (1, 1, 2, 3, 4),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 1,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (2, 3),
    },
    "C1_POS_22": {
        "chiffres_graves": (1, 1, 2, 3, 4),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (3, 4),
    },
    "C2_POS_23": {
        "chiffres_graves": (1, 1, 2, 3, 4),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 3,
        "parcelle_init_piege_reptiles": 4,
        "parcelles_init_insectes": (3, 4),
    },
    "C3_POS_22_INS1": {
        "chiffres_graves": (1, 1, 2, 3, 4),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (3,),
    },
    "C4_FORET_11233_D22": {
        "chiffres_graves": (1, 1, 2, 3, 3),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (3, 4),
    },
    "C5_FORET_12224_D12": {
        "chiffres_graves": (1, 2, 2, 2, 4),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 1,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (2, 3),
    },
    "C6_FORET_12233_D23": {
        "chiffres_graves": (1, 2, 2, 3, 3),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 3,
        "parcelle_init_piege_reptiles": 4,
        "parcelles_init_insectes": (3, 4),
    },
    "C7_FORET_12234_D22": {
        "chiffres_graves": (1, 2, 2, 3, 4),
        "piste_tactiques": HORLOGE_H0,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (3, 4),
    },
    "C8_HORLOGE_H1_D22": {
        "chiffres_graves": (1, 1, 2, 3, 4),
        "piste_tactiques": HORLOGE_H1_ALTERNEE,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (3, 4),
    },
    "C9_CROISE_12234_H2_D22": {
        "chiffres_graves": (1, 2, 2, 3, 4),
        "piste_tactiques": HORLOGE_H2_EQUILIBREE_222,
        "parcelle_init_bulldozer": 2,
        "parcelle_init_abatteuse": 2,
        "parcelle_init_piege_reptiles": 3,
        "parcelles_init_insectes": (3, 4),
    },
}

REGLAGE_ALIASES: dict[str, str] = {
    k.split("_", 1)[0]: k for k in REGLAGES_MARCHE3
}


def resolve_reglage_marche3(name: str | None) -> tuple[str | None, dict[str, Any]]:
    """Résout un identifiant de réglage Marche 3 (`C0..C9` ou nom complet) en overrides `GameConfig`."""
    if name is None or not str(name).strip():
        return (None, {})
    raw = str(name).strip().upper()
    canon = REGLAGE_ALIASES.get(raw, raw)
    if canon not in REGLAGES_MARCHE3:
        raise ValueError(
            f"Réglage Marche 3 inconnu : {name!r} (attendu dans {sorted(REGLAGES_MARCHE3)})"
        )
    return (canon, dict(REGLAGES_MARCHE3[canon]))


def sonde_difficile_marche3_overrides(base_overrides: dict[str, Any]) -> dict[str, Any]:
    """Construit le cran de mise en place Mode Difficile associé à un finaliste Marche 3."""
    out = dict(base_overrides)
    sb = int(out.get("parcelle_init_bulldozer", 1))
    sa = int(out.get("parcelle_init_abatteuse", 2))
    base_ins = tuple(out.get("parcelles_init_insectes", (2, 3)))
    if (sb, sa) == (1, 2):
        out["parcelle_init_bulldozer"] = 2
        out["parcelle_init_abatteuse"] = 3
        out["parcelle_init_piege_reptiles"] = 4
        out["parcelles_init_insectes"] = (3, 4)
    elif (sb, sa) == (2, 2):
        out["parcelle_init_bulldozer"] = 2
        out["parcelle_init_abatteuse"] = 3
        out["parcelle_init_piege_reptiles"] = 4
        out["parcelles_init_insectes"] = (4,) if len(base_ins) == 1 else (3, 4)
    elif (sb, sa) == (2, 3):
        out["parcelle_init_bulldozer"] = 3
        out["parcelle_init_abatteuse"] = 3
        out["parcelle_init_piege_reptiles"] = 4
        out["parcelles_init_insectes"] = (4,)
    else:
        out["parcelle_init_bulldozer"] = min(3, sb + 1)
        out["parcelle_init_abatteuse"] = min(3, sa + 1)
        out["parcelle_init_piege_reptiles"] = 4
        out["parcelles_init_insectes"] = (4,)
    return out


def parse_extra_config_json(
    *,
    reglage: str | None = None,
    sans_arret_presage: bool = False,
    presage_seuils_json: str | None = None,
    config_json: str | None = None,
    is_v2_difficile: bool = False,
) -> tuple[str | None, dict[str, Any]]:
    """Assemble proprement les options `GameConfig` optionnelles d'un tir Marche 3."""
    canon_reg, overrides = resolve_reglage_marche3(reglage)
    if config_json and config_json.strip():
        extra = json.loads(config_json)
        if not isinstance(extra, dict):
            raise ValueError("--config-json doit être un objet JSON.")
        for k, v in extra.items():
            if k == "chiffres_graves":
                overrides[k] = tuple(int(x) for x in v)
            elif k == "parcelles_init_insectes":
                overrides[k] = None if v is None else tuple(int(x) for x in v)
            elif k == "piste_tactiques":
                if isinstance(v, str) and v.strip().upper() in HORLOGES_PISTE_TACTIQUES:
                    overrides[k] = HORLOGES_PISTE_TACTIQUES[v.strip().upper()]
                else:
                    overrides[k] = tuple((str(a), str(b)) for a, b in v)
            else:
                overrides[k] = v
    if is_v2_difficile and (canon_reg is not None or bool(overrides)):
        if "chiffres_graves" not in overrides:
            overrides["chiffres_graves"] = DEFAULT_CHIFFRES_GRAVES
        overrides = sonde_difficile_marche3_overrides(overrides)
    if sans_arret_presage:
        overrides["sans_arret_presage"] = True
    if presage_seuils_json and presage_seuils_json.strip():
        raw_ps = json.loads(presage_seuils_json)
        if not isinstance(raw_ps, dict):
            raise ValueError("--presage-seuils-json doit être un objet JSON {id: [s3,s4,s5,s6]}.")
        overrides["presage_seuils_override"] = {
            str(k): tuple(int(x) for x in vals) for k, vals in raw_ps.items()
        }
    return (canon_reg, overrides)


def resolve_marche2_bot(name: str) -> str:
    """Normalise un nom de profil (ex. `B0_ALEATOIRE` -> `B0_UNIFORME`) et vérifie sa présence."""
    raw = str(name).strip()
    resolved = BOT_ALIASES.get(raw, raw)
    if resolved not in AGENT_KINDS:
        raise ValueError(f"Profil bot inconnu : {name!r}")
    return resolved


def is_holdout_seed_m4(scenario_seed: int) -> bool:
    """Identique à `analysis.lecteurs_v1.seed_holdout.is_holdout_seed` (tiers scellé Marche 4)."""
    digest = hashlib.sha256(f"holdout_v1:{int(scenario_seed)}".encode()).digest()
    return (int.from_bytes(digest, "big") % 3) == 0


def derive_exploration_seeds(
    base_seed: int,
    circle_id: int,
    slot_tag: str,
    rep_idx: int = 0,
) -> tuple[int, int]:
    """Dérive `(scenario_seed, bot_seed)` déterministes garantis hors réserve Marche 4."""
    attempt = 0
    while True:
        cand = (
            derived_seed(
                f"m2_sc:{base_seed}:{circle_id}:{slot_tag}:{rep_idx}:{attempt}",
                base_seed,
            )
            & 0x7FFFFFFFFFFFFFFF
        )
        if not is_holdout_seed_m4(cand):
            sc_seed = int(cand)
            break
        attempt += 1
        if attempt > 1000:
            raise RuntimeError("Impossible de dériver une graine hors réserve M4.")
    bot_seed = int(
        derived_seed(
            f"m2_bot:{base_seed}:{circle_id}:{slot_tag}:{rep_idx}",
            base_seed,
        )
        & 0x7FFFFFFFFFFFFFFF
    )
    return (sc_seed, bot_seed)


def count_agent_dnr(ag: Agent) -> int:
    """Compte les `decisions_non_retrouvees` sur un agent simple ou une équipe mixte."""
    if isinstance(ag, MixedTeamAgent):
        seen: set[int] = set()
        total = 0
        for member in (
            *ag._by_seat.values(),
            *ag._by_peuple.values(),
            ag._default,
        ):
            oid = id(member)
            if oid not in seen:
                seen.add(oid)
                total += int(getattr(member, "decisions_non_retrouvees", 0))
        return total
    return int(getattr(ag, "decisions_non_retrouvees", 0))


def _parse_tiles_arg(spec: str) -> tuple[str, ...]:
    s = spec.strip().lower()
    if not s or s == "toutes":
        return ALL_TILE_IDS
    if "-" in s and "," not in s and not s.startswith("#"):
        a_s, b_s = s.split("-", 1)
        lo, hi = int(a_s), int(b_s)
        return tuple(f"#{i:02d}" for i in range(lo, hi + 1) if f"#{i:02d}" in CATALOG_30_TILES)
    out: list[str] = []
    for tok in spec.split(","):
        t = tok.strip()
        if not t:
            continue
        tid = "#" + t.lstrip("#").zfill(2)
        if tid not in CATALOG_30_TILES:
            raise ValueError(f"Tuile inconnue : {tok!r}")
        if tid not in out:
            out.append(tid)
    return tuple(out)


def _select_circle_ids(limite_cercles: int | None, tailles: Sequence[int] | None = None) -> set[int] | None:
    """Départs retenus (`None` : tous). `tailles` ne garde que ces nombres de joueurs, puis `limite_cercles` stratifie."""
    voulues = tuple(sorted({int(t) for t in tailles})) if tailles else _SIZES
    if not set(voulues) <= set(_SIZES):
        raise ValueError(f"Taille de table inconnue : {tailles!r} (attendu parmi {_SIZES!r})")
    by_size: dict[int, list[int]] = {sz: [] for sz in voulues}
    for c in ALL_197_CIRCLES:
        if c.n_players in by_size:
            by_size[c.n_players].append(c.circle_id)
    if limite_cercles is None or limite_cercles <= 0:
        return {cid for ids in by_size.values() for cid in ids} if tailles else None
    chosen: set[int] = set()
    rem = int(limite_cercles)
    idx = 0
    while rem > 0:
        added = False
        for sz in voulues:
            if idx < len(by_size[sz]) and rem > 0:
                chosen.add(by_size[sz][idx])
                rem -= 1
                added = True
        if not added:
            break
        idx += 1
    return chosen


def _play_journal_with_dnr(
    peuples: tuple[str, ...],
    difficulty: str,
    *,
    kind: str,
    centrale_id: str | None,
    scenario_seed: int,
    bot_seed: int,
    convention_entraide: bool | None = None,
    seat_configs: Sequence[SeatAgentConfig] | None = None,
    neutralized_tiles: frozenset[str] = frozenset(),
    hidden_neutralized_tiles: frozenset[str] = frozenset(),
    neutralize_nid_ponte: bool = True,
    continue_after_triomphe: bool = True,
    config_overrides: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], int]:
    if is_holdout_seed_m4(scenario_seed):
        raise ValueError(f"Graine scellée M4 interdite : {scenario_seed}")
    ag, agents_par_siege, conventions_par_siege = build_candidat_team(
        peuples,
        kind=kind,
        bot_seed=bot_seed,
        objective=ObjectiveMode.EQUILIBRE,
        convention_entraide=convention_entraide,
        seat_configs=seat_configs,
    )
    extra = dict(config_overrides or {})
    if extra.get("sans_arret_presage"):
        continue_after_triomphe = False
    cfg = GameConfig(
        peuples=peuples,
        difficulty=difficulty,
        neutralized_tiles=neutralized_tiles,
        hidden_neutralized_tiles=hidden_neutralized_tiles,
        neutralize_nid_ponte=neutralize_nid_ponte,
        continue_after_triomphe=continue_after_triomphe,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=centrale_id,
        **extra,
    )
    st = GameState(cfg, record_journal=True)
    assert st.fact_journal is not None
    st.fact_journal.configure_team(
        agents_par_siege=agents_par_siege,
        conventions_par_siege=conventions_par_siege,
        bot_seed=bot_seed,
        scenario_seed=scenario_seed,
    )
    play_game(st, GameScenario.generate(scenario_seed), ag, check_invariants=False)
    dnr = count_agent_dnr(ag)
    return (st.fact_journal.to_dict(), dnr)


class _JsonlGzSink:
    def __init__(self, fh: Any) -> None:
        self._fh = fh

    def write(self, obj: dict[str, Any]) -> None:
        if self._fh is not None:
            self._fh.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")


@contextmanager
def _open_jsonl_gz_writer(path: Path | None) -> Iterator[_JsonlGzSink]:
    if path is None:
        yield _JsonlGzSink(None)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, mode="wt", encoding="utf-8", compresslevel=6, newline="\n") as fh:
        yield _JsonlGzSink(fh)


def _run_pool(worker_fn: Any, tasks: Sequence[tuple[Any, ...]], workers: int) -> list[Any]:
    if not tasks:
        return []
    eff_w = max(1, min(int(workers), len(tasks)))
    if eff_w == 1:
        return [worker_fn(t) for t in tasks]
    chunk = max(1, len(tasks) // (eff_w * 4))
    with ProcessPoolExecutor(max_workers=eff_w) as pool:
        return list(pool.map(worker_fn, tasks, chunksize=chunk))


# --- Workers picklables top-level ---


_USAGES: tuple[str, ...] = (
    "gardiens_batis",
    "nids_batis",
    "reves_batis",
    "parades",
    "parades_avec_insecte",
    "parades_avec_protege",
    "mises_sous_protection",
    "sorties_de_protege",
    "protections_manquees",
    "pieges_tendus",
    "pieges_declenches",
    "oublis",
    "oublis_par_un_gardien",
    # Jeton spécial, pions Oubli et mini-plateau (0 partout quand ces options sont éteintes)
    "pions_oubli",
    "pions_oubli_t1_t3",
    "jetons_pris",
    "jetons_pares",
    "arbres_zone_b",
    "zone_a_pleine",
)


def _usages_d_une_partie(journal: dict[str, Any]) -> dict[str, int]:
    """Compteurs d'usage lus dans le journal d'une partie (lecture seule, aucune règle)."""
    u = dict.fromkeys(_USAGES, 0)
    turns = journal.get("turns") or []
    if turns:
        for tid, etat in turns[-1].get("tuiles_etat", {}).items():
            if etat == "A_CONSTRUIRE":
                continue
            fam = CATALOG_30_TILES[tid].famille
            u["nids_batis" if fam == FAMILLE_NID else ("gardiens_batis" if fam == "GARDIEN" else "reves_batis")] += 1
    for op in journal.get("operations") or []:
        act = op.get("action", "")
        if act == "PARADE":
            u["parades"] += 1
            det = op.get("detail", "")
            if "insectes_presents=0" not in det:
                u["parades_avec_insecte"] += 1
            if "proteges=" in det and "proteges=0" not in det:
                u["parades_avec_protege"] += 1
        elif act in ("POSE_VAGUE1_PROTECTION", "POSE_VAGUE2_PROTECTION"):
            u["mises_sous_protection"] += 1
        elif act == "SORTIE_PROTEGE":
            u["sorties_de_protege"] += 1
        elif act == "PROTECTION_MANQUEE":
            u["protections_manquees"] += 1
        elif act.startswith("TENDRE_PIEGE"):
            u["pieges_tendus"] += 1
        elif act == "DECLENCHEMENT_PIEGE":
            u["pieges_declenches"] += 1
        elif act == "PION_OUBLI":
            u["pions_oubli"] += 1
            if int(op.get("tour") or 0) <= 3:
                u["pions_oubli_t1_t3"] += 1
        elif act == "JETON_PRIS":
            u["jetons_pris"] += 1
        elif act == "JETON_PARE":
            u["jetons_pares"] += 1
        elif act == "ARBRE_ZONE_B":
            u["arbres_zone_b"] += 1
        elif act == "ZONE_A_PLEINE":
            u["zone_a_pleine"] += 1
        elif act == "OUBLI_MACHINE":
            u["oublis"] += 1
            src = str(op.get("source", ""))
            if src in CATALOG_30_TILES and CATALOG_30_TILES[src].famille == "GARDIEN":
                u["oublis_par_un_gardien"] += 1
    return u


def _detail_d_une_cellule(
    vals: list[tuple[int, float, float, int, str, dict[str, int]]],
) -> dict[str, Any]:
    """Détail d'une cellule profil x plan : fins anticipées par famille, tailles de table, usages par partie."""

    def bloc(sel: list[tuple[int, float, float, int, str, dict[str, int]]]) -> dict[str, Any]:
        w = sum(x[2] for x in sel)
        if w <= 0:
            return {"n": 0}

        def part(cond: Any) -> float:
            return round(100.0 * sum(x[2] for x in sel if cond(x)) / w, 2)

        return {
            "n": len(sel),
            "score_pct_moy": round(100.0 * sum(x[1] * x[2] for x in sel) / w, 3),
            "t1_t4_pct": part(lambda x: x[3] <= 4),
            "t5_t6_pct": part(lambda x: 5 <= x[3] <= 6),
            "t7_pct": part(lambda x: x[3] == 7),
            "fin_eveil_pct": part(lambda x: x[3] <= 6 and "EVEIL" in x[4]),
            "fin_sommeil_pct": part(lambda x: x[3] <= 6 and "SOMMEIL" in x[4]),
        }

    tout = bloc(vals)
    w_tot = sum(x[2] for x in vals)
    usages = {
        k: (round(sum(x[5][k] * x[2] for x in vals) / w_tot, 3) if w_tot > 0 else 0.0) for k in _USAGES
    }
    return {
        "fin_eveil_pct": tout.get("fin_eveil_pct", 0.0),
        "fin_sommeil_pct": tout.get("fin_sommeil_pct", 0.0),
        "par_taille": {str(n): bloc([x for x in vals if x[0] == n]) for n in (3, 4, 5, 6)},
        "usages_par_partie": usages,
    }


def _essai_d_une_partie(journal: dict[str, Any]) -> dict[str, Any] | None:
    """Présages tirés, bonus et emplois des Cartes à l'essai (`engine/essai.py`) ; None si ces règles sont éteintes."""
    tirage: tuple[str, str] = ("", "")
    bonus: dict[str, int] = {}
    gestes: dict[str, int] = {}
    vu = False
    for op in journal.get("operations") or []:
        act = str(op.get("action", ""))
        if act == "TIRAGE_PRESAGES":
            vu = True
            det = dict(x.split("=", 1) for x in str(op.get("detail", "")).split(";") if "=" in x)
            tirage = (det.get("eveil", ""), det.get("sommeil", ""))
        elif act == "BONUS_PRESAGE":
            vu = True
            det = dict(x.split("=", 1) for x in str(op.get("detail", "")).split(";") if "=" in x)
            nom = det.get("presage", "?")
            bonus[nom] = bonus.get(nom, 0) + int(det.get("pose") or 0)
        else:
            src = str(op.get("source", ""))
            if src in CARTES_REMODELEES and op.get("porteur") == "P3_CARTE":
                cle = f"{src}:{act}"
                gestes[cle] = gestes.get(cle, 0) + 1
    if not vu:
        return None
    turns = journal.get("turns") or []
    etats = turns[-1].get("tuiles_etat", {}) if turns else {}
    return {
        "tirage": tirage,
        "bonus": bonus,
        "gestes": gestes,
        "table": sorted(etats),
        "baties": sorted(t for t, e in etats.items() if e != "A_CONSTRUIRE"),
    }


def _detail_essai(vals: Sequence[tuple[dict[str, Any], float, int, str]]) -> dict[str, Any]:
    """Résultats par Présage tiré et par Carte. `vals` : (essai, score, dernier tour, issue) de chaque partie."""
    par_presage: dict[str, list[float]] = {}
    gestes: dict[str, int] = {}
    cartes: dict[str, list[float]] = {}
    for e, ratio, tour_fin, issue in vals:
        for sorte, nom in zip(("EVEIL", "SOMMEIL"), e["tirage"], strict=True):
            if not nom:
                continue
            a = par_presage.setdefault(f"{sorte}:{nom}", [0.0] * 5)
            a[0] += 1
            a[1] += ratio
            a[2] += tour_fin <= 6 and sorte in issue
            a[3] += e["bonus"].get(nom, 0)
            a[4] += e["bonus"].get(nom, 0) > 0
        for k, nb in e["gestes"].items():
            gestes[k] = gestes.get(k, 0) + nb
        baties = set(e["baties"])
        for t in e["table"]:
            c = cartes.setdefault(t, [0.0] * 4)
            c[0] += 1
            c[1] += ratio
            if t in baties:
                c[2] += 1
                c[3] += ratio
    return {
        "par_presage": {
            k: {
                "n": int(a[0]),
                "score_pct_moy": round(100.0 * a[1] / a[0], 2),
                "sa_fin_pct": round(100.0 * a[2] / a[0], 2),
                "marqueurs_bonus": round(a[3] / a[0], 3),
                "parties_avec_bonus_pct": round(100.0 * a[4] / a[0], 1),
            }
            for k, a in sorted(par_presage.items())
        },
        "gestes_pour_100_parties": {k: round(100.0 * v / len(vals), 2) for k, v in sorted(gestes.items())},
        "cartes": {
            t: {"en_jeu": int(c[0]), "batie_pct": round(100.0 * c[2] / c[0], 1)} for t, c in sorted(cartes.items())
        },
    }


def _par_cercle(vals: Sequence[tuple[int, float, int, str]]) -> dict[str, list[int]]:
    """Résultats par départ (ordre des cercles), pour comparer deux réglages table par table.

    `score` : moyenne en dixièmes de point ; `eveil` et `sommeil` : nombre de fins anticipées ; `n` : parties.
    """
    acc: dict[int, list[float]] = {}
    for cid, ratio, tour_fin, issue in vals:
        a = acc.setdefault(cid, [0.0, 0.0, 0.0, 0.0])
        a[0] += 1
        a[1] += ratio
        a[2] += tour_fin <= 6 and "EVEIL" in issue
        a[3] += tour_fin <= 6 and "SOMMEIL" in issue
    ordre = sorted(acc)
    return {
        "cercles": ordre,
        "n": [int(acc[c][0]) for c in ordre],
        "score": [round(1000.0 * acc[c][1] / acc[c][0]) for c in ordre],
        "eveil": [int(acc[c][2]) for c in ordre],
        "sommeil": [int(acc[c][3]) for c in ordre],
    }


def _worker_standard_game(task: tuple[Any, ...]) -> dict[str, Any]:
    (
        volet,
        plan_name,
        profil_label,
        bot_kind,
        conv_override,
        circle_id,
        peuples,
        difficulty,
        centrale_id,
        weight,
        sc_seed,
        bot_seed,
        cfg_ov,
    ) = task
    j, dnr = _play_journal_with_dnr(
        peuples,
        difficulty,
        kind=bot_kind,
        centrale_id=centrale_id,
        scenario_seed=sc_seed,
        bot_seed=bot_seed,
        convention_entraide=conv_override,
        config_overrides=cfg_ov,
    )
    return {
        "volet": volet,
        "plan": plan_name,
        "profil": profil_label,
        "circle_id": int(circle_id),
        "weight": float(weight),
        "dnr": dnr,
        "holdout": is_holdout_seed_m4(sc_seed),
        "journal": j,
    }


def _worker_p1_active(task: tuple[Any, ...]) -> dict[str, Any]:
    profil_label, bot_kind, circle_id, peuples, sc_seed, bot_seed, cfg_ov = task
    j, dnr = _play_journal_with_dnr(
        peuples,
        "NORMAL",
        kind=bot_kind,
        centrale_id="AUTO",
        scenario_seed=sc_seed,
        bot_seed=bot_seed,
        config_overrides=cfg_ov,
    )
    return {
        "profil": profil_label,
        "circle_id": int(circle_id),
        "dnr": dnr,
        "holdout": is_holdout_seed_m4(sc_seed),
        "journal": j,
    }


def _worker_p1_pair_muted(task: tuple[Any, ...]) -> dict[str, Any]:
    profil_label, bot_kind, tile_id, circle_id, peuples, sc_seed, bot_seed, cfg_ov = task
    nid_mode = NID_MODE_TEXTE_ENTIER
    neut_ponte = True
    j_mc, dnr_mc = _play_journal_with_dnr(
        peuples,
        "NORMAL",
        kind=bot_kind,
        centrale_id="AUTO",
        scenario_seed=sc_seed,
        bot_seed=bot_seed,
        neutralized_tiles=frozenset({tile_id}),
        neutralize_nid_ponte=neut_ponte,
        config_overrides=cfg_ov,
    )
    j_mi, dnr_mi = _play_journal_with_dnr(
        peuples,
        "NORMAL",
        kind=bot_kind,
        centrale_id="AUTO",
        scenario_seed=sc_seed,
        bot_seed=bot_seed,
        hidden_neutralized_tiles=frozenset({tile_id}),
        neutralize_nid_ponte=neut_ponte,
        config_overrides=cfg_ov,
    )
    return {
        "profil": profil_label,
        "tile_id": tile_id,
        "circle_id": int(circle_id),
        "nid_mode": nid_mode if CATALOG_30_TILES[tile_id].famille == FAMILLE_NID else "non_applicable",
        "dnr": dnr_mc + dnr_mi,
        "holdout": is_holdout_seed_m4(sc_seed),
        "muette_connue": j_mc,
        "muette_a_l_insu": j_mi,
    }


def _worker_p2_decision(task: tuple[Any, ...]) -> dict[str, Any]:
    (
        profil_label,
        bot_kind,
        circle_id,
        peuples,
        sc_seed,
        bot_seed,
        target_etape,
        slot_ordinal,
        future_seeds,
        max_opts,
        cfg_ov,
    ) = task
    extra = dict(cfg_ov or {})
    cont_tri = not bool(extra.get("sans_arret_presage"))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        continue_after_triomphe=cont_tri,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="AUTO",
        **extra,
    )
    st = GameState(cfg, record_journal=True)
    assert st.fact_journal is not None
    st.fact_journal.configure_team(
        agents_par_siege=[bot_kind] * len(peuples),
        conventions_par_siege=[True] * len(peuples),
        bot_seed=bot_seed,
        scenario_seed=sc_seed,
    )
    ag = make_agent(bot_kind, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
    b1_ag = make_agent("B1_DEBUTANT", bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
    sc = GameScenario.generate(sc_seed)

    picked: tuple[int, Any, GameState, Any] | None = None
    fallback: tuple[int, Any, GameState, Any] | None = None
    seen_target = 0
    seen_any = 0

    while True:
        req = advance_until_decision(st, sc)
        if req is None:
            break
        assert st.fact_journal is not None
        d_idx = len(st.fact_journal.decisions)
        opts_len = 2 if req.kind in ("WAVE2_LOCK", "OISEAUX_DIE") else len(req.options)
        if 2 <= opts_len <= max_opts:
            if st.tour <= 6 and (fallback is None or seen_any == slot_ordinal):
                fallback = (d_idx, req, st.clone(), copy.deepcopy(st.fact_journal))
            seen_any += 1
            if req.etape == target_etape and st.tour <= 6:
                if seen_target == slot_ordinal or picked is None:
                    picked = (d_idx, req, st.clone(), copy.deepcopy(st.fact_journal))
                seen_target += 1
        ch = dispatch_agent_decision(st, req, ag)
        apply_decision(st, ch, sc, actor_seat=req.seat, request_id=req.request_id)

    # Synchronise meta & finit la partie d'origine (déjà terminée si boucle sortie)
    assert st.fact_journal is not None
    st.fact_journal.sync_state_meta(st, scenario_seed=sc_seed)
    j_orig = st.fact_journal.to_dict()
    total_dnr = count_agent_dnr(ag)
    chosen = picked if picked is not None else fallback
    if chosen is None:
        return {
            "ok": False,
            "profil": profil_label,
            "circle_id": int(circle_id),
            "target_etape": target_etape,
            "dnr": total_dnr,
            "holdout": is_holdout_seed_m4(sc_seed),
            "n_games": 1,
        }

    d_idx, req_s, st_snap, fj_pref = chosen
    if req_s.kind == "WAVE2_LOCK":
        opts: tuple[Any, ...] = (True, False)
    elif req_s.kind == "OISEAUX_DIE":
        opts = (0, 1)
    else:
        opts = req_s.options

    b1_choice_idx: str | None = None
    try:
        b1_opt = dispatch_agent_decision(st_snap.clone(), req_s, b1_ag)
        b1_choice_idx = str(list(opts).index(b1_opt))
    except ValueError:
        b1_choice_idx = None
    total_dnr += count_agent_dnr(b1_ag)

    branches: dict[str, list[dict[str, Any]]] = {}
    n_games = 1
    holdout_hit = is_holdout_seed_m4(sc_seed)
    for oi, opt in enumerate(opts):
        seq: list[dict[str, Any]] = []
        for fseed in future_seeds:
            if is_holdout_seed_m4(fseed):
                holdout_hit = True
            bst = st_snap.clone()
            bst.fact_journal = copy.deepcopy(fj_pref)
            fsc = GameScenario.generate(fseed)
            ag_b = make_agent(bot_kind, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
            apply_decision(bst, opt, fsc, actor_seat=req_s.seat, request_id=req_s.request_id)
            play_from_cursor(bst, ag_b, fsc)
            total_dnr += count_agent_dnr(ag_b)
            assert bst.fact_journal is not None
            bst.fact_journal.sync_state_meta(bst, scenario_seed=fseed)
            seq.append(bst.fact_journal.to_dict())
            n_games += 1
        branches[str(oi)] = seq

    return {
        "ok": True,
        "profil": profil_label,
        "circle_id": int(circle_id),
        "target_etape": target_etape,
        "decision_idx": int(d_idx),
        "nb_options": len(opts),
        "b1_choice": b1_choice_idx,
        "dnr": total_dnr,
        "holdout": holdout_hit,
        "n_games": n_games,
        "journal": j_orig,
        "branches": branches,
    }


def _worker_p3_mixte(task: tuple[Any, ...]) -> dict[str, Any]:
    (
        contraste_name,
        profil_label,
        seat_configs,
        circle_id,
        peuples,
        sc_seed,
        bot_seed,
        cfg_ov,
    ) = task
    j, dnr = _play_journal_with_dnr(
        peuples,
        "NORMAL",
        kind="MIXTE",
        centrale_id="AUTO",
        scenario_seed=sc_seed,
        bot_seed=bot_seed,
        seat_configs=seat_configs,
        config_overrides=cfg_ov,
    )
    return {
        "contraste": contraste_name,
        "profil": profil_label,
        "circle_id": int(circle_id),
        "dnr": dnr,
        "holdout": is_holdout_seed_m4(sc_seed),
        "journal": j,
    }


# --- Synthèse compacte par volet ---


def _ratio_of_journal(j: dict[str, Any]) -> float:
    r = j.get("result") or {}
    return float(r.get("ratio_score") or 0.0)


def _score_of_journal(j: dict[str, Any]) -> int:
    r = j.get("result") or {}
    return int(r.get("score_final") or 0)


def _git_short_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            cwd=Path(__file__).resolve().parent.parent,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "inconnu"


def executer_marche2(
    *,
    volet: str,
    profils: Sequence[str],
    plans: Sequence[str] = ("naturel", "force"),
    tuiles: str = "toutes",
    graines: int = 1,
    decisions_par_profil: int = 36,
    k_avenirs: int = 6,
    max_options_p2: int = 24,
    limite_cercles: int | None = None,
    journals_gz: Path | None = None,
    workers: int = 2,
    graine: int = 20261229,
    question: str = "",
    reglage: str | None = None,
    sans_arret_presage: bool = False,
    presage_seuils_json: str | None = None,
    config_json: str | None = None,
    profils_graines: str | None = None,
    partenaire: str = "B6_ROLLOUT",
    tailles: Sequence[int] | None = None,
) -> dict[str, Any]:
    """Exécute un volet de la Marche 2 / Marche 3 en exportant les `FactJournal` en streaming gzip."""
    if volet not in VOLETS_MARCHE2:
        raise ValueError(f"Volet inconnu : {volet!r} (attendu dans {VOLETS_MARCHE2!r})")
    t0 = time.monotonic()
    seeds_per_prof: dict[str, int] = {}
    if profils_graines and profils_graines.strip():
        resolved_profils: list[tuple[str, str]] = []
        for item in profils_graines.split(","):
            tok = item.strip()
            if not tok:
                continue
            p_raw, sep, g_raw = tok.partition(":")
            p_lbl = p_raw.strip()
            b_k = resolve_marche2_bot(p_lbl)
            n_g = max(1, int(g_raw.strip())) if sep and g_raw.strip() else max(1, int(graines))
            resolved_profils.append((p_lbl, b_k))
            seeds_per_prof[p_lbl] = n_g
    else:
        resolved_profils = [
            (p.strip(), resolve_marche2_bot(p)) for p in profils if p.strip()
        ]
        for p_lbl, _ in resolved_profils:
            seeds_per_prof[p_lbl] = max(1, int(graines))
    if not resolved_profils:
        raise ValueError("Aucun profil fourni.")

    is_v2 = volet == "v2-difficile"
    canon_reg, eff_cfg_ov = parse_extra_config_json(
        reglage=reglage,
        sans_arret_presage=bool(sans_arret_presage),
        presage_seuils_json=presage_seuils_json,
        config_json=config_json,
        is_v2_difficile=is_v2,
    )

    circle_filter = _select_circle_ids(limite_cercles, tailles)
    nat_all = enumerate_394_natural_starts()
    nat_normal = [ns for ns in nat_all if ns.difficulty == "NORMAL"]
    nat_difficile = [ns for ns in nat_all if ns.difficulty == "DIFFICILE"]
    forced_normal = [fs for fs in enumerate_1158_forced_starts() if fs.difficulty == "NORMAL"]
    if circle_filter is not None:
        nat_normal = [ns for ns in nat_normal if ns.circle_id in circle_filter]
        nat_difficile = [ns for ns in nat_difficile if ns.circle_id in circle_filter]
        forced_normal = [fs for fs in forced_normal if fs.circle_id in circle_filter]

    total_dnr = 0
    holdout_violations = 0
    n_games = 0
    synthese: dict[str, Any] = {}

    with _open_jsonl_gz_writer(journals_gz) as writer:
        if volet in ("v1a-socle", "v2-difficile"):
            eff_plans = ("naturel",) if is_v2 else tuple(p.strip() for p in plans if p.strip())
            tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                n_rep_prof = seeds_per_prof.get(label, max(1, int(graines)))
                for rep_idx in range(n_rep_prof):
                    if "naturel" in eff_plans:
                        src_nat = nat_difficile if is_v2 else nat_normal
                        for ns in src_nat:
                            sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", rep_idx)
                            tasks.append(
                                (
                                    "v2" if is_v2 else "v1a",
                                    "naturel",
                                    label,
                                    bot_kind,
                                    None,
                                    ns.circle_id,
                                    ns.peuples,
                                    ns.difficulty,
                                    ns.central_card_override,
                                    1.0,
                                    sc_s,
                                    bt_s,
                                    eff_cfg_ov,
                                )
                            )
                    if "force" in eff_plans and not is_v2:
                        for fs in forced_normal:
                            tag = f"FRC:{fs.centrale_id or 'PURE'}"
                            sc_s, bt_s = derive_exploration_seeds(graine, fs.circle_id, tag, rep_idx)
                            tasks.append(
                                (
                                    "v1a",
                                    "force",
                                    label,
                                    bot_kind,
                                    None,
                                    fs.circle_id,
                                    fs.peuples,
                                    fs.difficulty,
                                    fs.centrale_id,
                                    fs.weight,
                                    sc_s,
                                    bt_s,
                                    eff_cfg_ov,
                                )
                            )
            rows = _run_pool(_worker_standard_game, tasks, workers)
            stats_acc: dict[tuple[str, str], list[tuple[float, float, int, str]]] = {}
            detail_acc: dict[tuple[str, str], list[tuple[int, float, float, int, str, dict[str, int]]]] = {}
            cercle_acc: dict[tuple[str, str], list[tuple[int, float, int, str]]] = {}
            essai_acc: dict[tuple[str, str], list[tuple[dict[str, Any], float, int, str]]] = {}
            for row in rows:
                n_games += 1
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                j = row["journal"]
                writer.write(
                    {
                        "record_type": "journal",
                        "volet": row["volet"],
                        "plan": row["plan"],
                        "profil": row["profil"],
                        "weight": row["weight"],
                        "journal": j,
                    }
                )
                r = j["result"]
                stats_acc.setdefault((row["profil"], row["plan"]), []).append(
                    (float(r["ratio_score"]), float(row["weight"]), int(r["tour_fin"]), str(r["outcome"]))
                )
                cercle_acc.setdefault((row["profil"], row["plan"]), []).append(
                    (int(row["circle_id"]), float(r["ratio_score"]), int(r["tour_fin"]), str(r["outcome"]))
                )
                essai = _essai_d_une_partie(j)
                if essai is not None:
                    essai_acc.setdefault((row["profil"], row["plan"]), []).append(
                        (essai, float(r["ratio_score"]), int(r["tour_fin"]), str(r["outcome"]))
                    )
                detail_acc.setdefault((row["profil"], row["plan"]), []).append(
                    (
                        int(j["meta"]["n_players"]),
                        float(r["ratio_score"]),
                        float(row["weight"]),
                        int(r["tour_fin"]),
                        str(r["outcome"]),
                        _usages_d_une_partie(j),
                    )
                )
            par_cellule: dict[str, dict[str, Any]] = {}
            for (prof, plan_n), vals in sorted(stats_acc.items()):
                w_tot = sum(w for _, w, _, _ in vals)
                moy_r = sum(x * w for x, w, _, _ in vals) / w_tot if w_tot > 0 else 0.0
                t7_w = sum(w for _, w, tf, _ in vals if tf == 7)
                t14_w = sum(w for _, w, tf, _ in vals if tf <= 4)
                t56_w = sum(w for _, w, tf, _ in vals if 5 <= tf <= 6)
                par_cellule[f"{prof}|{plan_n}"] = {
                    "profil": prof,
                    "plan": plan_n,
                    "difficulty": "DIFFICILE" if is_v2 else "NORMAL",
                    "n": len(vals),
                    "score_pct_moy": round(moy_r * 100.0, 3),
                    "t1_t4_pct": round((t14_w / w_tot) * 100.0, 2) if w_tot > 0 else 0.0,
                    "t5_t6_pct": round((t56_w / w_tot) * 100.0, 2) if w_tot > 0 else 0.0,
                    "t7_pct": round((t7_w / w_tot) * 100.0, 2) if w_tot > 0 else 0.0,
                }
                par_cellule[f"{prof}|{plan_n}"].update(_detail_d_une_cellule(detail_acc[(prof, plan_n)]))
                par_cellule[f"{prof}|{plan_n}"]["par_cercle"] = _par_cercle(cercle_acc[(prof, plan_n)])
                if (prof, plan_n) in essai_acc:
                    par_cellule[f"{prof}|{plan_n}"]["essai"] = _detail_essai(essai_acc[(prof, plan_n)])
            synthese = {"cellules": par_cellule}

        elif volet == "p1-ablation":
            tile_list = _parse_tiles_arg(tuiles)
            tile_set = set(tile_list)
            filter_active_circles = len(tile_set) < len(ALL_TILE_IDS)
            # 1) Joue le bras active une fois par (profil, circle_id) concerné
            act_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                for ns in nat_normal:
                    if filter_active_circles and not (
                        tile_set.intersection(_CIRCLES_BY_ID[ns.circle_id].active_tiles)
                    ):
                        continue
                    sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", 0)
                    act_tasks.append((label, bot_kind, ns.circle_id, ns.peuples, sc_s, bt_s, eff_cfg_ov))
            act_rows = _run_pool(_worker_p1_active, act_tasks, workers)
            act_map: dict[tuple[str, int], dict[str, Any]] = {}
            for row in act_rows:
                n_games += 1
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                act_map[(row["profil"], int(row["circle_id"]))] = row["journal"]
                writer.write(
                    {
                        "record_type": "p1_active",
                        "profil": row["profil"],
                        "circle_id": int(row["circle_id"]),
                        "journal": row["journal"],
                    }
                )
            # 2) Joue les paires (muette_connue, muette_a_l_insu) par (profil, tile_id, circle_id)
            pair_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                for tid in tile_list:
                    for ns in nat_normal:
                        c = _CIRCLES_BY_ID[ns.circle_id]
                        if tid not in c.active_tiles:
                            continue
                        sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", 0)
                        pair_tasks.append((label, bot_kind, tid, ns.circle_id, ns.peuples, sc_s, bt_s, eff_cfg_ov))
            pair_rows = _run_pool(_worker_p1_pair_muted, pair_tasks, workers)
            by_prof_tile: dict[tuple[str, str], list[tuple[int, int, int]]] = {}
            for row in pair_rows:
                n_games += 2
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                j_act = act_map[(row["profil"], int(row["circle_id"]))]
                j_mc = row["muette_connue"]
                j_mi = row["muette_a_l_insu"]
                first_div = compute_first_divergence_tour(j_act, j_mi)
                j_mi["meta"]["first_divergence_tour"] = first_div
                writer.write(
                    {
                        "record_type": "p1_trio_arms",
                        "profil": row["profil"],
                        "tile_id": row["tile_id"],
                        "circle_id": int(row["circle_id"]),
                        "nid_mode": row["nid_mode"],
                        "first_divergence_tour": first_div,
                        "muette_connue": j_mc,
                        "muette_a_l_insu": j_mi,
                    }
                )
                ya = _score_of_journal(j_act)
                yk = _score_of_journal(j_mc)
                yi = _score_of_journal(j_mi)
                by_prof_tile.setdefault((row["profil"], row["tile_id"]), []).append(
                    (ya - yk, ya - yi, yi - yk)
                )
            p1_sum: dict[str, dict[str, Any]] = {}
            for (prof, tid), diffs in sorted(by_prof_tile.items()):
                n_t = len(diffs)
                p1_sum[f"{prof}|{tid}"] = {
                    "profil": prof,
                    "tile_id": tid,
                    "n_trios": n_t,
                    "v_moy_arbres": round(sum(x[0] for x in diffs) / n_t, 4),
                    "f_moy_arbres": round(sum(x[1] for x in diffs) / n_t, 4),
                    "r_moy_arbres": round(sum(x[2] for x in diffs) / n_t, 4),
                }
            synthese = {"tuiles": list(tile_list), "n_trios_total": len(pair_rows), "par_tuile": p1_sum}

        elif volet == "p2-rejeux":
            by_size: dict[int, list[int]] = {sz: [ns.circle_id for ns in nat_normal if len(ns.peuples) == sz] for sz in _SIZES}
            active_sizes = [sz for sz in _SIZES if by_size[sz]]
            p2_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                n_dec = max(1, int(decisions_par_profil))
                for idx in range(n_dec):
                    sz = active_sizes[idx % len(active_sizes)]
                    c_list = by_size[sz]
                    cid = c_list[(idx // len(active_sizes)) % len(c_list)]
                    etape = P2_ETAPES_CIBLES[idx % len(P2_ETAPES_CIBLES)]
                    slot_ord = idx // (len(active_sizes) * len(P2_ETAPES_CIBLES))
                    sc_s, bt_s = derive_exploration_seeds(graine, cid, f"P2S:{idx}", 0)
                    fseeds = [
                        derive_exploration_seeds(graine, cid, f"P2F:{idx}", k)[0]
                        for k in range(max(1, int(k_avenirs)))
                    ]
                    p2_tasks.append(
                        (
                            label,
                            bot_kind,
                            cid,
                            _CIRCLES_BY_ID[cid].peuples,
                            sc_s,
                            bt_s,
                            etape,
                            slot_ord,
                            fseeds,
                            max(2, int(max_options_p2)),
                            eff_cfg_ov,
                        )
                    )
            rows = _run_pool(_worker_p2_decision, p2_tasks, workers)
            ok_count = 0
            evid_naif = 0
            par_prof: dict[str, dict[str, Any]] = {}
            for row in rows:
                n_games += int(row["n_games"])
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                ps = par_prof.setdefault(
                    row["profil"],
                    {"n_rejeux": 0, "n_b1_top": 0, "impact_arbres_sum": 0.0},
                )
                if not row["ok"]:
                    continue
                ok_count += 1
                ps["n_rejeux"] += 1
                opt_means: dict[str, float] = {}
                for ok_k, seq in row["branches"].items():
                    opt_means[ok_k] = sum(_score_of_journal(jb) for jb in seq) / len(seq)
                best_opt = max(opt_means.items(), key=lambda kv: (kv[1], kv[0]))[0]
                impact = max(opt_means.values()) - min(opt_means.values())
                ps["impact_arbres_sum"] += impact
                if row["b1_choice"] is not None and row["b1_choice"] == best_opt:
                    evid_naif += 1
                    ps["n_b1_top"] += 1
                writer.write(
                    {
                        "record_type": "p2_rejeu",
                        "profil": row["profil"],
                        "circle_id": row["circle_id"],
                        "target_etape": row["target_etape"],
                        "decision_idx": row["decision_idx"],
                        "b1_choice": row["b1_choice"],
                        "journal": row["journal"],
                        "branches": row["branches"],
                    }
                )
            for ps in par_prof.values():
                nr = ps["n_rejeux"]
                ps["impact_arbres_moy"] = round(ps["impact_arbres_sum"] / nr, 4) if nr > 0 else 0.0
                del ps["impact_arbres_sum"]
            synthese = {
                "n_rejeux_ok": ok_count,
                "n_rejeux_demandes": len(p2_tasks),
                "k_avenirs": max(1, int(k_avenirs)),
                "n_b1_top": evid_naif,
                "par_profil": par_prof,
            }

        elif volet == "p3-cooperation":
            ref_tasks: list[tuple[Any, ...]] = []
            # Référence B1_DEBUTANT sur tous les cercles couverts
            for ns in nat_normal:
                sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", 0)
                ref_tasks.append(
                    ("p3_ref", "naturel", "B1_DEBUTANT", "B1_DEBUTANT", None, ns.circle_id, ns.peuples, "NORMAL", "AUTO", 1.0, sc_s, bt_s, eff_cfg_ov)
                )
            for label, bot_kind in resolved_profils:
                for ns in nat_normal:
                    sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", 0)
                    ref_tasks.append(
                        ("p3_ref", "naturel", label, bot_kind, True, ns.circle_id, ns.peuples, "NORMAL", "AUTO", 1.0, sc_s, bt_s, eff_cfg_ov)
                    )
                    if bot_kind == "B6_ROLLOUT":
                        ref_tasks.append(
                            ("p3_ref", "naturel", "B6_SANS_CONVENTION", bot_kind, False, ns.circle_id, ns.peuples, "NORMAL", "AUTO", 1.0, sc_s, bt_s, eff_cfg_ov)
                        )
            ref_rows = _run_pool(_worker_standard_game, ref_tasks, workers)
            ref_map: dict[tuple[str, int], float] = {}
            for row in ref_rows:
                n_games += 1
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                writer.write(
                    {
                        "record_type": "p3_ref",
                        "profil": row["profil"],
                        "circle_id": row["circle_id"],
                        "journal": row["journal"],
                    }
                )
                ref_map[(row["profil"], int(row["circle_id"]))] = _ratio_of_journal(row["journal"])

            mix_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                for ns in nat_normal:
                    n = len(ns.peuples)
                    sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", 0)
                    for seat_s in range(n):
                        cfgs_1b1 = tuple(
                            ("B1_DEBUTANT", None) if i == seat_s else (bot_kind, True)
                            for i in range(n)
                        )
                        cfgs_1exp = tuple(
                            (bot_kind, True) if i == seat_s else ("B1_DEBUTANT", None)
                            for i in range(n)
                        )
                        mix_tasks.append((f"ablation_1b1:{label}:s{seat_s}", label, cfgs_1b1, ns.circle_id, ns.peuples, sc_s, bt_s, eff_cfg_ov))
                        mix_tasks.append((f"heros_1expert:{label}:s{seat_s}", label, cfgs_1exp, ns.circle_id, ns.peuples, sc_s, bt_s, eff_cfg_ov))
            mix_rows = _run_pool(_worker_p3_mixte, mix_tasks, workers)
            deltas_acc: dict[str, list[float]] = {}
            for row in mix_rows:
                n_games += 1
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                cname = str(row["contraste"])
                fam_tag = cname.split(":", 1)[0]
                prof = str(row["profil"])
                cid = int(row["circle_id"])
                writer.write(
                    {
                        "record_type": "p3_mixte",
                        "contraste": cname,
                        "profil": prof,
                        "circle_id": cid,
                        "journal": row["journal"],
                    }
                )
                r_mix = _ratio_of_journal(row["journal"])
                r_ref = ref_map.get((prof, cid))
                if r_ref is not None:
                    deltas_acc.setdefault(f"{fam_tag}:{prof}", []).append(r_mix - r_ref)
            # Écart convention B6 - muet B6 si exécuté
            b6_conv_deltas: list[float] = []
            for ns in nat_normal:
                c_val = ref_map.get(("B6_ROLLOUT", ns.circle_id))
                m_val = ref_map.get(("B6_SANS_CONVENTION", ns.circle_id))
                if c_val is not None and m_val is not None:
                    b6_conv_deltas.append(c_val - m_val)
            if b6_conv_deltas:
                deltas_acc["convention_vs_muet:B6_ROLLOUT"] = b6_conv_deltas
            synthese = {
                "n_refs": len(ref_rows),
                "n_mixtes": len(mix_rows),
                "contrastes": {
                    k: {"n": len(vs), "delta_ratio_moy": round(sum(vs) / len(vs), 5)}
                    for k, vs in sorted(deltas_acc.items())
                },
            }

        elif volet == "p3-clandestin":
            part_label = partenaire.strip() or "B6_ROLLOUT"
            part_kind = resolve_marche2_bot(part_label)
            cland_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                for ns in nat_normal:
                    n = len(ns.peuples)
                    sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", 0)
                    for seat_s in range(n):
                        cfgs = tuple(
                            (bot_kind, True) if i == seat_s else (part_kind, True)
                            for i in range(n)
                        )
                        peuple_s = ns.peuples[seat_s]
                        cland_tasks.append(
                            (
                                f"clandestin:{label}:{part_label}:s{seat_s}:{peuple_s}",
                                label,
                                cfgs,
                                ns.circle_id,
                                ns.peuples,
                                sc_s,
                                bt_s,
                                eff_cfg_ov,
                            )
                        )
            cland_rows = _run_pool(_worker_p3_mixte, cland_tasks, workers)
            by_auto_peuple: dict[tuple[str, str], list[float]] = {}
            by_auto_surv: dict[str, list[tuple[float, float]]] = {}
            for row in cland_rows:
                n_games += 1
                total_dnr += int(row["dnr"])
                if row["holdout"]:
                    holdout_violations += 1
                cname = str(row["contraste"])
                parts_c = cname.split(":")
                seat_s = int(parts_c[3][1:])
                peuple_s = parts_c[4]
                prof = str(row["profil"])
                cid = int(row["circle_id"])
                j = row["journal"]
                writer.write(
                    {
                        "record_type": "p3_clandestin",
                        "automate": prof,
                        "partenaire": part_label,
                        "circle_id": cid,
                        "seat_automate": seat_s,
                        "peuple_automate": peuple_s,
                        "journal": j,
                    }
                )
                r_fin = _ratio_of_journal(j)
                by_auto_peuple.setdefault((prof, peuple_s), []).append(r_fin)
                res_j = j.get("result") or {}
                arbres_v = res_j.get("arbres_avant_repousse_par_secteur") or ()
                if len(arbres_v) >= 3 and seat_s < len(arbres_v):
                    own_a = float(arbres_v[seat_s])
                    mates_a = (sum(float(x) for x in arbres_v) - own_a) / (len(arbres_v) - 1)
                    by_auto_surv.setdefault(prof, []).append((own_a, mates_a))
            synthese = {
                "partenaire": part_label,
                "n_parties": len(cland_rows),
                "par_automate": {
                    prof: {
                        "n": len(vals),
                        "arbres_secteur_auto_moy": round(sum(x[0] for x in vals) / len(vals), 3),
                        "arbres_secteur_partenaires_moy": round(sum(x[1] for x in vals) / len(vals), 3),
                    }
                    for prof, vals in sorted(by_auto_surv.items())
                },
                "par_automate_peuple": {
                    f"{prof}|{peu}": {
                        "n": len(vs),
                        "score_pct_moy": round((sum(vs) / len(vs)) * 100.0, 3),
                    }
                    for (prof, peu), vs in sorted(by_auto_peuple.items())
                },
            }

        elif volet == "films-zones":
            from campaigns.films_zones import emballer, film_du_journal

            cfg_7t = {**eff_cfg_ov, "sans_arret_presage": True}
            fz_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                for rep_idx in range(seeds_per_prof.get(label, max(1, int(graines)))):
                    for ns in nat_normal:
                        sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", rep_idx)
                        fz_tasks.append(
                            ("fz", "naturel", label, bot_kind, None, ns.circle_id, ns.peuples, "NORMAL", None, 1.0, sc_s, bt_s, cfg_7t)
                        )
            films_par_profil: dict[str, list[Any]] = {}
            for row in _run_pool(_worker_standard_game, fz_tasks, workers):
                n_games += 1
                total_dnr += int(row["dnr"])
                holdout_violations += int(bool(row["holdout"]))
                films_par_profil.setdefault(row["profil"], []).append(film_du_journal(row["journal"], int(row["circle_id"])))
            synthese = {
                "films": {
                    p_lbl: {"n": len(fs), "score_pct_moy": round(sum(f[6] for f in fs) / len(fs), 3), "parties": emballer(fs)}
                    for p_lbl, fs in sorted(films_par_profil.items())
                }
            }

        elif volet == "menace-piste":
            # Import tardif : ce module lit lui-même les outils de la Marche 2
            from campaigns.menace_piste import releve_d_une_partie, synthese_menace

            men_tasks: list[tuple[Any, ...]] = []
            for label, bot_kind in resolved_profils:
                for rep_idx in range(seeds_per_prof.get(label, max(1, int(graines)))):
                    for ns in nat_normal:
                        sc_s, bt_s = derive_exploration_seeds(graine, ns.circle_id, "NAT", rep_idx)
                        men_tasks.append((label, bot_kind, ns.circle_id, ns.peuples, sc_s, bt_s, eff_cfg_ov))
            men_rows = _run_pool(releve_d_une_partie, men_tasks, workers)
            n_games += sum(int(r["parties"]) for r in men_rows)
            holdout_violations += sum(1 for t in men_tasks if is_holdout_seed_m4(int(t[4])))
            synthese = synthese_menace(men_rows)

    duree_s = round(time.monotonic() - t0, 2)
    json_cfg_ov = {
        k: (
            {str(pk): list(pv) for pk, pv in v.items()}
            if isinstance(v, dict)
            else ([list(x) if isinstance(x, tuple) else x for x in v] if isinstance(v, tuple) else v)
        )
        for k, v in sorted(eff_cfg_ov.items())
    }
    return {
        "schema": SCHEMA_MARCHE2,
        "instrument": "marche2-candidat",
        "volet": volet,
        "question": question,
        "duree_s": duree_s,
        "parametres": {
            "profils": [p for p, _ in resolved_profils],
            "partenaire": partenaire.strip() if volet == "p3-clandestin" else None,
            "profils_graines": seeds_per_prof,
            "plans": list(plans),
            "tuiles": tuiles,
            "graines": int(graines),
            "decisions_par_profil": int(decisions_par_profil),
            "k_avenirs": int(k_avenirs),
            "max_options_p2": int(max_options_p2),
            "limite_cercles": limite_cercles,
            "tailles": sorted({int(t) for t in tailles}) if tailles else None,
            "graine": int(graine),
            "reglage": canon_reg,
            "sans_arret_presage": bool(eff_cfg_ov.get("sans_arret_presage", False)),
            "config_overrides": json_cfg_ov,
            "journals_gz": str(journals_gz) if journals_gz is not None else None,
        },
        "synthese": synthese,
        "decisions_non_retrouvees_total": total_dnr,
        "holdout_violations": holdout_violations,
        "tracabilite": {
            "commit": _git_short_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": int(workers),
            "graine": int(graine),
            "parties": n_games,
            "secondes": duree_s,
        },
    }


def formater_constat_marche2(res: dict[str, Any]) -> str:
    """Constat texte compact pour `scripts/tir.py lire` et le résumé GitHub Actions."""
    tr = res["tracabilite"]
    prm = res.get("parametres") or {}
    reg_tag = f", reglage={prm['reglage']}" if prm.get("reglage") else ""
    sap_tag = ", 7T_pleins" if prm.get("sans_arret_presage") else ""
    lines = [
        f"Marche 2/3 [{res['volet']}{reg_tag}{sap_tag}] : {tr['parties']} partie(s) en {res['duree_s']} s | dnr={res['decisions_non_retrouvees_total']} | holdout_violations={res['holdout_violations']}",
    ]
    syn = res.get("synthese") or {}
    if "cellules" in syn:
        for k, c in sorted(syn["cellules"].items()):
            lines.append(
                f"  {k} (n={c['n']}, {c['difficulty']}) : score={c['score_pct_moy']:.2f}% | T1-T4={c['t1_t4_pct']:.2f}% | T5-T6={c['t5_t6_pct']:.2f}% | T7={c['t7_pct']:.2f}%"
            )
            if "par_taille" in c:
                tailles = " | ".join(
                    f"{n}J {c['par_taille'][n]['score_pct_moy']:.1f}%" for n in ("3", "4", "5", "6") if c["par_taille"][n].get("n")
                )
                lines.append(
                    f"      fins anticipées : Éveil {c['fin_eveil_pct']:.1f}% | Sommeil {c['fin_sommeil_pct']:.1f}% ; score par taille : {tailles}"
                )
    elif "films" in syn:
        for prof, fs in sorted(syn["films"].items()):
            lines.append(f"  {prof} (n={fs['n']}, sept tours pleins) : score={fs['score_pct_moy']:.2f}% ; films des zones dans le JSON")
    elif "menace" in syn:
        from campaigns.menace_piste import constat_menace

        lines += constat_menace(syn)
    elif "par_tuile" in syn:
        lines.append(f"  Trios P1 : {syn.get('n_trios_total', 0)} sur tuiles={len(syn.get('tuiles', []))}")
    elif "par_profil" in syn:
        lines.append(f"  Rejeux P2 OK : {syn.get('n_rejeux_ok', 0)} / {syn.get('n_rejeux_demandes', 0)} (K={syn.get('k_avenirs', 0)})")
        for prof, ps in sorted(syn["par_profil"].items()):
            lines.append(
                f"  {prof} : rejeux={ps['n_rejeux']} | impact_moy={ps['impact_arbres_moy']:.3f} arbres | B1_top={ps['n_b1_top']}"
            )
    elif "contrastes" in syn:
        lines.append(f"  P3 : refs={syn.get('n_refs', 0)}, mixtes={syn.get('n_mixtes', 0)}")
        for k, c in sorted(syn["contrastes"].items()):
            lines.append(f"  {k} (n={c['n']}) : delta_ratio={c['delta_ratio_moy']:+.4f}")
    return "\n".join(lines)


__all__ = (
    "BOT_ALIASES",
    "REGLAGES_MARCHE3",
    "REGLAGE_ALIASES",
    "SCHEMA_MARCHE2",
    "VOLETS_MARCHE2",
    "count_agent_dnr",
    "derive_exploration_seeds",
    "executer_marche2",
    "formater_constat_marche2",
    "is_holdout_seed_m4",
    "parse_extra_config_json",
    "resolve_marche2_bot",
    "resolve_reglage_marche3",
    "sonde_difficile_marche3_overrides",
)
