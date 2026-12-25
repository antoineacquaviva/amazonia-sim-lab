"""Usage des pions : où vont les poses, et ce que vaut chaque usage.

Deux lectures, sur les mêmes tables et les mêmes tirages :

- **la répartition** : dans la partie de base, où vont les pions à la 1re vague, à la 2e vague et à
  l'Accalmie, pour toute la table et Peuple par Peuple ;
- **la privation** : la même partie est rejouée par le même bot, privé d'un usage. Les coups de cet
  usage sont retirés de sa liste avant qu'il choisisse ; s'il ne lui reste rien, la liste entière
  lui est rendue. La perte dit ce que vaut l'usage pour ce bot, qui reporte ses pions sur le
  meilleur usage restant.

`enjeux` tire la décision au hasard ; ici le bot joue de son mieux sans une famille de coups. Les
deux se complètent : `enjeux` dit qu'une décision pèse, `usages` dit par quel usage elle pèse.

Le moteur n'est pas modifié : la privation est faite par un joueur enveloppe, comme dans `enjeux`.
Une privation n'est pas une variante de règle : les autres joueurs simulés ne savent pas que le
coup est retiré, et un bot à recherche l'imagine encore chez ses partenaires.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import platform
import time
from collections import Counter
from collections.abc import Sequence
from typing import Any

from bots import AGENT_KINDS, make_agent
from campaigns.labo import ConfigItems, _jsonable, pair_table, table_pools
from campaigns.runner_s5 import _git_head_sha
from campaigns.stats import cluster_stats, compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, UNIVERSAL_ORDER, CircleSpec
from engine.catalog import CATALOG_30_TILES
from engine.core import Action, Agent, play_game
from engine.rng import BagPiece, GameScenario
from engine.state import (
    STATUS_A_CONSTRUIRE,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameState,
    PlayerObservation,
)

SCHEMA = "usages-v1"
BLOCS_MIN = 16  # premier regard, toujours joué
VAGUES: tuple[tuple[str, str], ...] = (("V1", "1re vague"), ("V2", "2e vague"))
LIEUX: tuple[tuple[str, str], ...] = (
    ("FORET_SOI", "son propre rayon"),
    ("FORET_AUTRE", "le rayon d'un autre"),
    ("CHANTIER_GARDIEN", "un Gardien à construire"),
    ("CHANTIER_REVE", "un Rêve à construire"),
    ("CHANTIER_NID", "un Nid à construire"),
    ("REVE", "un Rêve actif"),
    ("GARDIEN", "un Gardien actif"),
    ("SANCTUAIRE", "un sanctuaire"),
    ("PASSER", "aucune pose"),
)
ACCESSOIRES: tuple[tuple[str, str], ...] = (("DUEL", "avec le Duel"), ("TAMBOUR", "avec le Tambour"))
ACCALMIE: tuple[tuple[str, str], ...] = (
    ("ENRACINER", "Enraciner"),
    ("INFILTRER", "S'infiltrer"),
    ("TENDRE_PIEGE", "Tendre un Piège"),
    ("PASSER", "ne rien faire"),
)
_LIBELLES: dict[str, str] = dict((*LIEUX, *ACCESSOIRES, *ACCALMIE))

# Privation : nom -> (libellé, coups retirés sous la forme (moment ou « * », usage), Peuple seul concerné)
PRIVATIONS: dict[str, tuple[str, tuple[tuple[str, str], ...], str]] = {
    "construction": (
        "aucun chantier : plus rien ne se construit",
        (("*", "CHANTIER_GARDIEN"), ("*", "CHANTIER_REVE"), ("*", "CHANTIER_NID")),
        "",
    ),
    "chantier_gardien": ("aucun Gardien construit", (("*", "CHANTIER_GARDIEN"),), ""),
    "chantier_reve": ("aucun Rêve construit", (("*", "CHANTIER_REVE"),), ""),
    "chantier_nid": ("aucun Nid construit", (("*", "CHANTIER_NID"),), ""),
    "seulement_gardiens": ("on ne construit que des Gardiens", (("*", "CHANTIER_REVE"), ("*", "CHANTIER_NID")), ""),
    "seulement_reves": ("on ne construit que des Rêves", (("*", "CHANTIER_GARDIEN"), ("*", "CHANTIER_NID")), ""),
    "seulement_nids": ("on ne construit que des Nids", (("*", "CHANTIER_GARDIEN"), ("*", "CHANTIER_REVE")), ""),
    "entraide": ("2e pose jamais dans la forêt d'un autre", (("V2", "FORET_AUTRE"),), ""),
    "renfort_chez_soi": ("2e pose jamais sur son propre rayon", (("V2", "FORET_SOI"),), ""),
    "tuiles_v1": ("1re pose en forêt seulement", (("V1", "REVE"), ("V1", "GARDIEN"), ("V1", "SANCTUAIRE")), ""),
    "reve": ("personne sur un Rêve actif", (("*", "REVE"),), ""),
    "gardien": ("personne sur un Gardien actif", (("*", "GARDIEN"),), ""),
    "sanctuaire": ("personne sur un sanctuaire", (("*", "SANCTUAIRE"),), ""),
    "tambour": ("sans le Tambour", (("*", "TAMBOUR"),), "HUMAINS"),
    "duel": ("sans le Duel", (("*", "DUEL"),), "MAMMIFERES"),
    "enracinement": ("aucun Enracinement choisi (celui de fin de Tour 7 reste automatique)", (("ACCALMIE", "ENRACINER"),), ""),
    "infiltration": ("aucune Infiltration", (("ACCALMIE", "INFILTRER"),), ""),
    "piege": ("aucun Piège tendu", (("ACCALMIE", "TENDRE_PIEGE"),), "REPTILES"),
}

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Tâche picklable : (cercle, difficulté, graine de tirage, graine de bot, bot, coups retirés, Peuple privé, compter, options)
_Tache = tuple[int, str, int, int, str, tuple[tuple[str, str], ...], str, bool, ConfigItems]
# Résultat : (score officiel en arbres, tuiles bâties, fin anticipée, comptes d'usages de la partie)
_Issue = tuple[int, int, bool, tuple[tuple[str, int], ...]]


def usages_d_une_pose(obs: PlayerObservation, action: Action) -> tuple[str, ...]:
    """Le lieu d'une pose de vague, suivi de l'accessoire joint s'il y en a un."""
    if action[0] == "FORET":
        lieu = "FORET_SOI" if action[1] == obs.observer_seat else "FORET_AUTRE"
        return (lieu, "DUEL") if action[3] else (lieu,)
    if action[0] == "TUILE":
        famille = CATALOG_30_TILES[action[1]].famille
        statut = obs.tile(action[1]).status
        if statut == STATUS_A_CONSTRUIRE:
            lieu = f"CHANTIER_{famille}"
        elif statut == STATUS_EN_REPOUSSE:
            lieu = "SANCTUAIRE"
        else:
            lieu = "REVE" if famille == "REVE" else "GARDIEN"
        return (lieu, "TAMBOUR") if action[2] else (lieu,)
    if action[0] == "PISTE":
        return ("REVE", "TAMBOUR") if action[2] else ("REVE",)
    return ("PASSER",)


class Prive:
    """Joue comme `bot`, privé de certains usages : leurs coups sont retirés avant qu'il choisisse.

    `interdits` liste des couples (moment, usage) ; le moment est « V1 », « V2 », « ACCALMIE » ou
    « * » pour toute la partie. Avec `peuple`, seul ce Peuple est privé. Si la privation ne laisse
    aucun coup, la liste entière est rendue : la pose reste obligatoire.
    """

    def __init__(
        self, bot: Agent, interdits: Sequence[tuple[str, str]] = (), peuple: str = "", *, compter: bool = False
    ) -> None:
        self.bot = bot
        self.interdits = tuple(interdits)
        self.peuple = peuple
        self.compter = compter
        # Dernier choix de chaque (siège, tour, vague) : la passe de confirmation remplace le premier
        self.poses: dict[tuple[int, int, str], tuple[str, tuple[str, ...]]] = {}
        self.accalmies: list[tuple[str, str]] = []

    def garder(self, obs: PlayerObservation, legal: tuple[Action, ...], moment: str) -> tuple[Action, ...]:
        if not self.interdits or (self.peuple and obs.observer_peuple != self.peuple):
            return legal
        vises = {usage for quand, usage in self.interdits if quand in ("*", moment)}
        if not vises:
            return legal
        if moment == "ACCALMIE":
            garde = tuple(a for a in legal if a[0] not in vises)
        else:
            garde = tuple(a for a in legal if vises.isdisjoint(usages_d_une_pose(obs, a)))
        return garde or legal

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        moment = "V1" if wave == 1 else "V2"
        choix = self.bot.choose_wave_action(obs, self.garder(obs, legal_actions, moment), wave=wave)
        if self.compter:
            self.poses[(obs.observer_seat, obs.tour, moment)] = (obs.observer_peuple, usages_d_une_pose(obs, choix))
        return choix

    def choose_wave2_lock(self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        crochet = getattr(self.bot, "choose_wave2_lock", None)
        return True if crochet is None else bool(crochet(obs, chosen_action, self.garder(obs, legal_actions, "V2")))

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        return self.bot.choose_oiseaux_die(obs, piece, dice)

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return self.bot.choose_order(obs, context, items)

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        return self.bot.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        choix = self.bot.choose_accalmie_action(obs, self.garder(obs, legal_actions, "ACCALMIE"))
        if self.compter and len(legal_actions) > 1:
            self.accalmies.append((obs.observer_peuple, str(choix[0])))
        return choix

    def comptes(self) -> Counter[str]:
        """Usages de la partie, à plat : « moment|usage|Peuple » (Peuple vide : toute la table)."""
        out: Counter[str] = Counter()
        for (_siege, _tour, moment), (peuple, usages) in self.poses.items():
            for qui in ("", peuple):
                out[f"{moment}|POSES|{qui}"] += 1
                for usage in usages:
                    out[f"{moment}|{usage}|{qui}"] += 1
        for peuple, geste in self.accalmies:
            for qui in ("", peuple):
                out[f"ACCALMIE|CHOIX|{qui}"] += 1
                out[f"ACCALMIE|{geste}|{qui}"] += 1
        return out


def _jouer(tache: _Tache) -> _Issue:
    cid, difficulte, g_tirage, g_bot, kind, interdits, peuple, compter, options = tache
    cercle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(options)
    neutralisees = frozenset(kw.pop("neutralized_tiles", ()))
    if kind == "H1_PARAVENTS_OUVERTS":
        kw.setdefault("open_paravents_bound", True)
    etat = GameState(
        GameConfig(peuples=cercle.peuples, difficulty=difficulte, neutralized_tiles=neutralisees, **kw)
    )
    agent = Prive(make_agent(kind, bot_seed=g_bot), interdits, peuple, compter=compter)
    fin = play_game(etat, GameScenario.generate(g_tirage), agent, check_invariants=False)
    comptes = tuple(sorted(agent.comptes().items())) if compter else ()
    return (int(fin.score_final), len(etat.metrics.tile_built_turn), fin.tour_fin < 7, comptes)


def _mesure(valeurs: Sequence[float], nd: int = 2) -> dict[str, Any]:
    moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return {"valeur": round(moy, nd), "ic95": [None, None]}
    return {"valeur": round(moy, nd), "ic95": [round(bas, nd), round(haut, nd)]}


def _repartition(comptes: Counter[str], qui: str, parties: int) -> dict[str, Any]:
    """Parts des lieux et des accessoires à chaque vague, puis gestes d'Accalmie, pour un Peuple ou la table."""
    out: dict[str, Any] = {}
    for moment, _ in VAGUES:
        total = comptes[f"{moment}|POSES|{qui}"]
        out[moment] = {
            "poses_par_partie": round(total / parties, 1),
            "lieux_pct": {u: round(100.0 * comptes[f"{moment}|{u}|{qui}"] / total, 1) for u, _ in LIEUX} if total else {},
            "accessoires_pct": {u: round(100.0 * comptes[f"{moment}|{u}|{qui}"] / total, 1) for u, _ in ACCESSOIRES} if total else {},
        }
    total = comptes[f"ACCALMIE|CHOIX|{qui}"]
    out["ACCALMIE"] = {
        "choix_par_partie": round(total / parties, 1),
        "gestes_pct": {u: round(100.0 * comptes[f"ACCALMIE|{u}|{qui}"] / total, 1) for u, _ in ACCALMIE} if total else {},
    }
    return out


def usages_des_poses(
    *,
    bot: str = "B3_ATTENTIF",
    options: ConfigItems = (),
    usages: Sequence[str] = (),
    peuple: str = "",
    blocs: int = 96,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Joue la répartition et les privations, et rend un constat compact (schéma usages-v1).

    `usages` choisit les privations (toutes par défaut). Avec `peuple`, seul ce Peuple est privé, et
    seules les tables où il siège sont jouées.
    """
    if bot not in AGENT_KINDS:
        raise ValueError(f"Bot inconnu : {bot!r}. Bots : {', '.join(AGENT_KINDS)}")
    if bot == "B0_FORET_SANS_DEFENSE":
        raise ValueError("La forêt sans défense ne pose aucun pion : rien à répartir")
    if "difficulty" in dict(options):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    inconnus = [u for u in usages if u not in PRIVATIONS]
    if inconnus:
        raise ValueError(f"Privations inconnues : {inconnus}. Privations : {', '.join(PRIVATIONS)}")
    if peuple and peuple not in UNIVERSAL_ORDER:
        raise ValueError(f"Peuple inconnu : {peuple!r}. Peuples : {', '.join(UNIVERSAL_ORDER)}")
    if blocs < 2:
        raise ValueError("Il faut au moins 2 blocs")
    noms = [u for u in PRIVATIONS if not usages or u in usages]
    diffs = tuple(difficulties)
    pools = table_pools(n_players=n_players)
    if peuple:
        pools = [p for p in ([c for c in pool if peuple in c.peuples] for pool in pools) if p]
        if not pools:
            raise ValueError(f"Aucune table de {tuple(n_players)} joueurs ne compte {peuple}")
    pas = len(pools) * len(diffs)
    n_blocs = max(pas, (int(blocs) // pas) * pas)
    minimum = min(n_blocs, max(pas, (BLOCS_MIN // pas) * pas))

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    bases: list[float] = []
    tuiles_base: list[float] = []
    fins_base: list[float] = []
    tables: list[tuple[str, ...]] = []
    pertes: dict[str, list[float]] = {u: [] for u in noms}
    tuiles: dict[str, list[float]] = {u: [] for u in noms}
    fins: dict[str, list[float]] = {u: [] for u in noms}
    comptes: Counter[str] = Counter()
    joues = 0
    arret = "BLOCS_DEMANDES"
    par_bloc = 1 + len(noms)
    try:
        for debut in range(0, n_blocs, pas):
            if debut >= minimum and time.perf_counter() - t0 >= budget_s:
                arret = "BUDGET_DE_TEMPS"
                break
            taches: list[_Tache] = []
            for i in range(debut, debut + pas):
                cercle, difficulte = pair_table(pools, diffs, i)
                g_tirage = base_seed * 1_000_003 + i * 7919 + 131
                g_bot = base_seed * 1_000_033 + i * 104_729 + 137
                tables.append(cercle.peuples)
                taches.append((cercle.circle_id, difficulte, g_tirage, g_bot, bot, (), "", True, options))
                taches.extend(
                    (cercle.circle_id, difficulte, g_tirage, g_bot, bot, PRIVATIONS[u][1], peuple, False, options)
                    for u in noms
                )
            if pool is None:
                issues = [_jouer(t) for t in taches]
            else:
                issues = pool.map(_jouer, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
            for q in range(0, len(issues), par_bloc):
                score, n_tuiles, fin, usages_de_base = issues[q]
                bases.append(float(score))
                tuiles_base.append(float(n_tuiles))
                fins_base.append(100.0 if fin else 0.0)
                comptes.update(dict(usages_de_base))
                for k, u in enumerate(noms, start=1):
                    pertes[u].append(float(score - issues[q + k][0]))
                    tuiles[u].append(float(issues[q + k][1]))
                    fins[u].append(100.0 if issues[q + k][2] else 0.0)
            joues += pas
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    par_usage: dict[str, Any] = {}
    for u in noms:
        libelle, _coups, concerne = PRIVATIONS[u]
        vals = pertes[u]
        bas, haut = _mesure(vals)["ic95"]
        fiche: dict[str, Any] = {
            "libelle": libelle,
            "perte_arbres": _mesure(vals),
            "etabli": bas is not None and (bas > 0.0 or haut < 0.0),
            "parties_changees_pct": round(100.0 * sum(1 for v in vals if v != 0.0) / len(vals), 1),
            "tuiles_baties": round(sum(tuiles[u]) / len(vals), 1),
            "fins_anticipees_pct": round(sum(fins[u]) / len(vals), 1),
        }
        if concerne and not peuple:
            avec = [v for v, table in zip(vals, tables, strict=True) if concerne in table]
            fiche["peuple_concerne"] = concerne
            fiche["tables_avec_ce_peuple_pct"] = round(100.0 * len(avec) / len(vals), 1)
            fiche["perte_avec_ce_peuple_arbres"] = _mesure(avec) if avec else None
        par_usage[u] = fiche
    presents = [p for p in UNIVERSAL_ORDER if comptes[f"V1|POSES|{p}"] or comptes[f"V2|POSES|{p}"]]
    return {
        "schema": SCHEMA,
        "question": question,
        "bot": bot,
        "peuple_prive": peuple or None,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "plan": {
            "blocs": joues,
            "blocs_demandes": n_blocs,
            "arret": arret,
            "parties_par_bloc": par_bloc,
            "tailles_de_table": [pl[0].n_players for pl in pools],
            "difficultes": list(diffs),
        },
        "base": {
            "score_arbres": _mesure(bases),
            "tuiles_baties": round(sum(tuiles_base) / len(bases), 1),
            "fins_anticipees_pct": round(sum(fins_base) / len(bases), 1),
        },
        "repartition": {
            "table": _repartition(comptes, "", joues),
            "par_peuple": {p: _repartition(comptes, p, joues) for p in presents},
        },
        "par_usage": par_usage,
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": joues * par_bloc,
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def _txt(m: dict[str, Any]) -> str:
    v, (bas, haut) = m["valeur"], m["ic95"]
    return f"{v:.2f}" if bas is None else f"{v:.2f} [{bas:.2f} ; {haut:.2f}]"


def _parts(parts: dict[str, float], limite: int = 9) -> str:
    """Les usages d'une vague par part décroissante, sans ceux qui n'arrivent jamais."""
    tries = sorted(((v, k) for k, v in parts.items() if v > 0.0), key=lambda vk: (-vk[0], vk[1]))
    return ", ".join(f"{_LIBELLES[k]} {v:.0f} %" for v, k in tries[:limite]) or "aucune"


def render_usages(result: dict[str, Any]) -> str:
    """Constat texte : la répartition des poses, puis une ligne par usage retiré."""
    plan, base = result["plan"], result["base"]
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Usage des pions, bot {result['bot']} : {plan['blocs']} blocs (une table, un tirage, {plan['parties_par_bloc']} parties)"
        + (f" — arrêté par le budget de temps avant les {plan['blocs_demandes']} blocs demandés" if plan["arret"] == "BUDGET_DE_TEMPS" else "")
    )
    lines.append("Jeu : " + ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in result["jeu"].items()))
    lines.append(
        f"Partie de base : {base['score_arbres']['valeur']} arbres, {base['tuiles_baties']} tuiles bâties, "
        f"{base['fins_anticipees_pct']} % de fins anticipées"
    )
    table = result["repartition"]["table"]
    for moment, nom in VAGUES:
        f = table[moment]
        accessoires = ", ".join(f"{_LIBELLES[k]} {v:.0f} %" for k, v in f["accessoires_pct"].items() if v > 0.0)
        lines.append(
            f"{nom} ({f['poses_par_partie']} poses par partie) : {_parts(f['lieux_pct'])}" + (f" ; {accessoires}" if accessoires else "")
        )
    acc = table["ACCALMIE"]
    lines.append(f"Accalmie ({acc['choix_par_partie']} choix par partie) : {_parts(acc['gestes_pct'])}")
    lines.append("Par Peuple, les trois premiers lieux de la 1re vague / de la 2e vague :")
    for p, f in result["repartition"]["par_peuple"].items():
        lines.append(f"  {p} : {_parts(f['V1']['lieux_pct'], 3)} / {_parts(f['V2']['lieux_pct'], 3)}")
    cible = f"le Peuple {result['peuple_prive']}" if result["peuple_prive"] else "toute la table"
    lines.append(f"Privation ({cible} joue sans cet usage ; perte en arbres, positive si l'usage sert) :")
    lines.append("usage retiré | perte [IC95] | parties changées % | tuiles bâties | fins anticipées %")
    for f in sorted(result["par_usage"].values(), key=lambda f: -f["perte_arbres"]["valeur"]):
        ligne = (
            f"{f['libelle']} | {_txt(f['perte_arbres'])}{'' if f['etabli'] else ' (non établi)'} | "
            f"{f['parties_changees_pct']} | {f['tuiles_baties']} | {f['fins_anticipees_pct']}"
        )
        if f.get("perte_avec_ce_peuple_arbres"):
            ligne += f" | tables avec {f['peuple_concerne']} : {_txt(f['perte_avec_ce_peuple_arbres'])}"
        lines.append(ligne)
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s")
    return "\n".join(lines)


__all__ = [
    "ACCALMIE",
    "ACCESSOIRES",
    "LIEUX",
    "PRIVATIONS",
    "SCHEMA",
    "Prive",
    "render_usages",
    "usages_d_une_pose",
    "usages_des_poses",
]
