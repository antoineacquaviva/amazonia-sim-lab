"""Cause des défaites : où passent les arbres, et ce que devient chaque machine piochée.

Deux comptabilités exactes, tirées des compteurs du moteur à la fin officielle de la partie :

- le grand livre des arbres, pour 100 arbres au départ : debout, repoussés au Décompte (ces deux
  lignes font le score), restés souches, retirés par une Percée ordinaire, retirés par une Coupe rase ;
- l'entonnoir des menaces, pour 100 machines piochées : parée, piégée, altérée, étouffée (à
  l'Engagement, par un Rêve, par le Toucan), captive de l'Anaconda, arrivée sur un rayon rasé,
  Percée ordinaire, Coupe rase.

Chaque ligne de chaque comptabilité somme à 100. Plusieurs « bras » jouent les mêmes tables et les
mêmes tirages : des niveaux de joueurs, ou le même bot sur le jeu de base et sur une variante. Les
écarts entre bras sont mesurés partie par partie : ils disent par où une bonne équipe, ou une règle,
gagne ses arbres.
"""

from __future__ import annotations

import itertools
import json
import multiprocessing as mp
import platform
import time
from collections.abc import Sequence
from typing import Any

from bots import AGENT_KINDS, make_agent
from campaigns.labo import ConfigItems, _jsonable, pair_table, table_pools
from campaigns.runner_s5 import _git_head_sha
from campaigns.stats import cluster_stats, compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, CircleSpec
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState

SCHEMA = "causes-v1"
PARTIES_MIN = 24  # premier regard, toujours joué

ARBRES: tuple[tuple[str, str], ...] = (
    ("debout", "debout"),
    ("repousses", "repoussés au Décompte"),
    ("restes_souches", "restés souches"),
    ("retires_percee", "retirés par une Percée"),
    ("retires_coupe_rase", "retirés par une Coupe rase"),
)
MACHINES: tuple[tuple[str, str], ...] = (
    ("paree", "parées"),
    ("piegee", "piégées"),
    ("alteree", "altérées"),
    ("etouffee_engagement", "étouffées à l'Engagement"),
    ("etouffee_reve", "étouffées par un Rêve"),
    ("etouffee_toucan", "étouffées par le Toucan"),
    ("captive", "captives de l'Anaconda"),
    ("rayon_rase", "arrivées sur un rayon rasé"),
    ("percee", "Percées ordinaires"),
    ("coupe_rase", "Coupes rases"),
)
AUTRES: tuple[tuple[str, str], ...] = (
    ("score", "score en % de forêt"),
    ("machines", "machines piochées par partie"),
    ("infiltres", "Infiltrés piochés par partie"),
    ("tuiles", "tuiles bâties par partie"),
    ("fin_anticipee", "fins anticipées en %"),
)
CLES: tuple[str, ...] = tuple(k for k, _ in (*ARBRES, *MACHINES, *AUTRES))
_LIBELLES: dict[str, str] = dict((*ARBRES, *MACHINES, *AUTRES))

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Tâche picklable : (cercle, difficulté, graine de tirage, graine de bot, bot, options)
_Tache = tuple[int, str, int, int, str, ConfigItems]


def fiche_de_partie(etat: GameState, fin: Any) -> dict[str, float]:
    """Les deux comptabilités d'une partie finie. Les arbres sont en % des arbres du départ."""
    m = etat.metrics
    foret = 11.0 * etat.config.n_players
    machines = float(m.draws_machine)

    def part(n: int) -> float:
        return 100.0 * n / machines if machines > 0.0 else 0.0

    return {
        "debout": 100.0 * fin.arbres_debout / foret,
        "repousses": 100.0 * fin.conversions_effectives / foret,
        "restes_souches": 100.0 * (fin.souches - fin.conversions_effectives) / foret,
        "retires_percee": 100.0 * (m.souches_retirees_ordinaire + m.arbres_retires_ordinaire) / foret,
        "retires_coupe_rase": 100.0 * (m.arbres_retires_coupe_rase + m.souches_retirees_coupe_rase) / foret,
        "paree": part(m.m_fate_parade),
        "piegee": part(m.m_fate_piegee),
        "alteree": part(m.m_fate_alteree),
        "etouffee_engagement": part(m.m_fate_etouffe_engagement),
        "etouffee_reve": part(m.m_fate_etouffe_reve),
        "etouffee_toucan": part(m.m_fate_etouffe_toucan),
        "captive": part(m.m_fate_captif_anaconda),
        "rayon_rase": part(m.m_fate_rayon_rase),
        "percee": part(m.m_fate_percee_ordinaire),
        "coupe_rase": part(m.m_fate_percee_coupe_rase),
        "score": 100.0 * fin.score_final / foret,
        "machines": machines,
        "infiltres": float(m.draws_infiltre),
        "tuiles": float(len(m.tile_built_turn)),
        "fin_anticipee": 100.0 if fin.tour_fin < 7 else 0.0,
    }


def _jouer(tache: _Tache) -> tuple[float, ...]:
    cid, difficulte, g_tirage, g_bot, kind, options = tache
    cercle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(options)
    neutralisees = frozenset(kw.pop("neutralized_tiles", ()))
    if kind == "B0_FORET_SANS_DEFENSE":
        kw.setdefault("no_defenders_mode", True)
    if kind == "H1_PARAVENTS_OUVERTS":
        kw.setdefault("open_paravents_bound", True)
    etat = GameState(
        GameConfig(peuples=cercle.peuples, difficulty=difficulte, neutralized_tiles=neutralisees, **kw)
    )
    fin = play_game(etat, GameScenario.generate(g_tirage), make_agent(kind, bot_seed=g_bot), check_invariants=False)
    fiche = fiche_de_partie(etat, fin)
    return tuple(fiche[k] for k in CLES)


def _mesure(valeurs: Sequence[float], nd: int = 1) -> dict[str, Any]:
    moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return {"valeur": round(moy, nd), "ic95": [None, None]}
    return {"valeur": round(moy, nd), "ic95": [round(bas, nd), round(haut, nd)]}


def causes_des_defaites(
    *,
    bots: Sequence[str] = ("B3_ATTENTIF",),
    options: ConfigItems = (),
    variante: ConfigItems = (),
    parties: int = 192,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Joue les bras sur les mêmes parties et rend les deux comptabilités (schéma causes-v1).

    Sans variante, les bras sont les bots, et les écarts sont donnés entre bots voisins. Avec une
    variante, chaque bot joue le jeu de base puis la variante, et l'écart est variante moins base.
    """
    kinds = list(bots)
    if not kinds or len(set(kinds)) != len(kinds):
        raise ValueError("Donne un à plusieurs bots distincts")
    for kind in kinds:
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    if "difficulty" in dict(options) or "difficulty" in dict(variante):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    if parties < 2:
        raise ValueError("Il faut au moins 2 parties par bras")
    diffs = tuple(difficulties)
    pools = table_pools(n_players=n_players)
    pas = len(pools) * len(diffs)
    n_parties = max(pas, (int(parties) // pas) * pas)
    minimum = min(n_parties, max(pas, (PARTIES_MIN // pas) * pas))
    jeu_variante = tuple(sorted({**dict(options), **dict(variante)}.items()))
    if variante:
        bras = [(f"{k} / jeu de base", k, options) for k in kinds] + [(f"{k} / variante", k, jeu_variante) for k in kinds]
        ecarts = [(f"{k} / jeu de base", f"{k} / variante") for k in kinds]
    else:
        bras = [(k, k, options) for k in kinds]
        ecarts = list(itertools.pairwise(kinds))

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    fiches: dict[str, list[tuple[float, ...]]] = {nom: [] for nom, _, _ in bras}
    joues = 0
    arret = "PARTIES_DEMANDEES"
    try:
        for debut in range(0, n_parties, pas):
            if debut >= minimum and time.perf_counter() - t0 >= budget_s:
                arret = "BUDGET_DE_TEMPS"
                break
            taches: list[_Tache] = []
            for i in range(debut, debut + pas):
                cercle, difficulte = pair_table(pools, diffs, i)
                g_tirage = base_seed * 1_000_003 + i * 7919 + 101
                g_bot = base_seed * 1_000_033 + i * 104_729 + 103
                taches.extend((cercle.circle_id, difficulte, g_tirage, g_bot, kind, opts) for _, kind, opts in bras)
            if pool is None:
                issues = [_jouer(t) for t in taches]
            else:
                issues = pool.map(_jouer, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
            for q, issue in enumerate(issues):
                fiches[bras[q % len(bras)][0]].append(issue)
            joues += pas
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    def colonne(nom: str, cle: str) -> list[float]:
        k = CLES.index(cle)
        return [f[k] for f in fiches[nom]]

    par_bras = {nom: {cle: _mesure(colonne(nom, cle)) for cle in CLES} for nom, _, _ in bras}
    entre: dict[str, Any] = {}
    for a, b in ecarts:
        lignes: dict[str, Any] = {}
        for cle in CLES:
            m = _mesure([y - x for x, y in zip(colonne(a, cle), colonne(b, cle), strict=True)])
            bas, haut = m["ic95"]
            lignes[cle] = {**m, "etabli": bas is not None and haut is not None and (bas > 0.0 or haut < 0.0)}
        entre[f"{a} -> {b}"] = lignes
    return {
        "schema": SCHEMA,
        "question": question,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "variante": {k: _jsonable(v) for k, v in variante} or None,
        "plan": {
            "parties_par_bras": joues,
            "parties_demandees": n_parties,
            "arret": arret,
            "tailles_de_table": [pl[0].n_players for pl in pools],
            "difficultes": list(diffs),
        },
        "bras": par_bras,
        "ecarts": entre,
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": joues * len(bras),
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def render_causes(result: dict[str, Any]) -> str:
    """Constat texte : deux lignes par bras, puis les écarts établis."""
    plan = result["plan"]
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Cause des défaites : {plan['parties_par_bras']} parties par bras, mêmes tables et mêmes tirages"
        + (f" — arrêté par le budget de temps avant les {plan['parties_demandees']} parties demandées" if plan["arret"] == "BUDGET_DE_TEMPS" else "")
    )

    def jeu(d: dict[str, Any]) -> str:
        return ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in d.items())

    lines.append("Jeu : " + jeu(result["jeu"]) + (f" ; variante : {jeu(result['variante'])}" if result["variante"] else ""))
    for nom, b in result["bras"].items():
        lines.append(
            f"{nom} — sur 100 arbres au départ : "
            + ", ".join(f"{b[k]['valeur']} {lib}" for k, lib in ARBRES)
            + f" (score {b['score']['valeur']} % ; fins anticipées {b['fin_anticipee']['valeur']} % ; {b['tuiles']['valeur']} tuiles bâties)"
        )
        lines.append(
            f"{nom} — sur 100 machines piochées ({b['machines']['valeur']} par partie) : "
            + ", ".join(f"{b[k]['valeur']} {lib}" for k, lib in MACHINES if b[k]["valeur"] >= 0.05)
        )
    for titre, e in result["ecarts"].items():
        etablis = sorted((k for k in CLES if e[k]["etabli"]), key=lambda k: -abs(e[k]["valeur"]))
        if etablis:
            lines.append(f"Écarts établis, {titre} :")
            lines.extend(
                f"- {_LIBELLES[k]} : {e[k]['valeur']:+} [{e[k]['ic95'][0]:+} ; {e[k]['ic95'][1]:+}]" for k in etablis
            )
        else:
            lines.append(f"Écarts établis, {titre} : aucun")
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s")
    return "\n".join(lines)


__all__ = ["ARBRES", "CLES", "MACHINES", "SCHEMA", "causes_des_defaites", "fiche_de_partie", "render_causes"]
