"""Synergies entre tuiles : deux pouvoirs valent-ils plus, ou moins, ensemble que séparément ?

L'indice d'interaction de deux tuiles A et B est, sur tirages identiques : le score avec A et B,
moins le score avec A seule, moins le score avec B seule, plus le score sans aucune des deux.
Positif : synergie. Négatif : redondance. « Sans » veut dire tuile neutralisée : elle se bâtit et
repousse, mais son pouvoir est éteint.

Plan d'ordre 2 autour du jeu complet. Un « bloc » est une table et un tirage. Dans chaque bloc on
joue : le jeu complet, le jeu avec chaque tuile éteinte, le jeu avec chaque paire de tuiles éteinte,
et le jeu avec tous les pouvoirs éteints. Le jeu complet et les parties à une tuile éteinte servent
à toutes les paires de la table : une table à 6 joueurs donne ses 66 indices en 80 parties, au lieu
de 264 en les mesurant un par un. Chaque indice est mesuré dans le jeu complet, toutes les autres
tuiles actives, sans modèle. Le même bloc donne la valeur de chaque pouvoir (jeu complet moins jeu
sans lui), et ce que valent tous les pouvoirs de la table ensemble. Si retirer les pouvoirs un par
un coûte moins au total que les retirer tous, c'est qu'ils se remplacent : redondance d'ensemble.

Les intervalles viennent de la dispersion entre blocs. Avec 435 paires, le hasard fabrique des
faux positifs : le taux de fausses découvertes est tenu par la procédure de Benjamini-Hochberg, et
les paires les plus fortes sont rejouées sur des tirages neufs, parce qu'un dépistage choisit
toujours ses candidats en partie par chance.
"""

from __future__ import annotations

import itertools
import json
import math
import multiprocessing as mp
import platform
import time
from collections.abc import Callable, Sequence
from typing import Any

from bots import AGENT_KINDS
from campaigns.labo import ConfigItems, _jsonable, _play, _Task, pair_table, table_pools
from campaigns.runner_s5 import _git_head_sha
from campaigns.stats import (
    benjamini_hochberg,
    cluster_stats,
    compute_engine_bots_sha256,
)
from engine.assises import DIFFICULTIES, CircleSpec
from engine.catalog import ALL_TILE_IDS, CATALOG_30_TILES

SCHEMA = "synergies-v1"
BLOCS_MIN = 16  # premier regard, toujours joué
BLOCS_MIN_PAR_PAIRE = 6  # en dessous, une paire n'est pas jugée
FDR = 0.10
_OBJECTIF = "EQUILIBRE"

Paire = tuple[str, str]


def plan_du_bloc(actives: Sequence[str], cibles: Sequence[str] = ()) -> tuple[list[frozenset[str]], list[Paire]]:
    """Jeux de tuiles à éteindre dans un bloc, et paires que ce bloc mesure.

    Ordre : aucune tuile éteinte, chaque tuile utile seule, chaque paire mesurée, puis (sans cible)
    toutes les tuiles de la table. Avec des cibles, seules les paires qui en contiennent une sont
    mesurées.
    """
    toutes = sorted(actives)
    paires = [
        (a, b) for a, b in itertools.combinations(toutes, 2) if not cibles or a in cibles or b in cibles
    ]
    seules = sorted({t for p in paires for t in p})
    plan = [frozenset(), *(frozenset({t}) for t in seules), *(frozenset(p) for p in paires)]
    if not cibles:
        plan.append(frozenset(toutes))
    return plan, paires


def lire_bloc(
    actives: Sequence[str], cibles: Sequence[str], scores: Sequence[float]
) -> tuple[dict[Paire, float], dict[str, float], tuple[float, float] | None]:
    """Indices d'interaction, valeurs des pouvoirs et (valeur de tous les pouvoirs, somme des valeurs) d'un bloc."""
    plan, paires = plan_du_bloc(actives, cibles)
    if len(scores) != len(plan):
        raise ValueError("Le bloc n'a pas autant de scores que de parties prévues")
    seules = sorted({t for p in paires for t in p})
    complet = scores[0]
    seul = dict(zip(seules, scores[1 : 1 + len(seules)], strict=True))
    deux = dict(zip(paires, scores[1 + len(seules) : 1 + len(seules) + len(paires)], strict=True))
    valeurs = {t: complet - s for t, s in seul.items()}
    indices = {(a, b): complet - seul[a] - seul[b] + deux[(a, b)] for a, b in paires}
    ensemble = None if cibles else (complet - scores[-1], sum(valeurs.values()))
    return indices, valeurs, ensemble


def _tache(
    cercle: CircleSpec, difficulte: str, g_tirage: int, g_bot: int, kind: str, options: ConfigItems, eteintes: frozenset[str]
) -> _Task:
    base = frozenset(dict(options).get("neutralized_tiles", ()))
    cfg = tuple(sorted({**dict(options), "neutralized_tiles": base | eteintes}.items()))
    return (cercle.circle_id, difficulte, g_tirage, g_bot, kind, _OBJECTIF, cfg, ())


def _nom(tid: str) -> str:
    return f"{tid} {CATALOG_30_TILES[tid].name}"


def _mesure(valeurs: Sequence[float], nd: int = 2) -> dict[str, Any]:
    moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return {"valeur": round(moy, nd), "ic95": [None, None]}
    return {"valeur": round(moy, nd), "ic95": [round(bas, nd), round(haut, nd)]}


def _verdict(valeurs: Sequence[float], seuil: float) -> str:
    _moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return "INDETERMINE"
    if bas > 0.0:
        return "SYNERGIE"
    if haut < 0.0:
        return "REDONDANCE"
    # Même règle que `labo.py comparer` : négligeable si tout l'intervalle tient dans ± le seuil
    return "NEGLIGEABLE" if -seuil <= bas and haut <= seuil else "INDETERMINE"


def _controler(lignes: list[dict[str, Any]]) -> None:
    """Ajoute à chaque paire dépistée sa valeur q de Benjamini-Hochberg, calculée sur toutes les paires."""
    for ln, q_val in zip(lignes, benjamini_hochberg([ln["p"] for ln in lignes]), strict=True):
        ln["q"] = q_val


def synergies(
    *,
    bot: str = "B3_ATTENTIF",
    options: ConfigItems = (),
    tuiles: Sequence[str] = (),
    paire: Sequence[str] = (),
    blocs: int = 96,
    confirmer: int = 3,
    blocs_confirmation: int = 96,
    seuil_arbres: float = 1.0,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Mesure les interactions entre tuiles, puis confirme les plus fortes (schéma synergies-v1).

    Avec `paire`, seule cette paire est mesurée, en plan 2 × 2. Avec `tuiles`, seules les tables qui
    contiennent toutes ces tuiles sont jouées, et seules les paires qui en contiennent une sont
    mesurées.
    """
    if bot not in AGENT_KINDS:
        raise ValueError(f"Bot inconnu : {bot!r}. Bots : {', '.join(AGENT_KINDS)}")
    for t in (*tuiles, *paire):
        if t not in ALL_TILE_IDS:
            raise ValueError(f"Tuile inconnue : {t!r}")
    if paire and (len(paire) != 2 or paire[0] == paire[1]):
        raise ValueError("Une paire, ce sont deux tuiles distinctes")
    if "difficulty" in dict(options):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    if blocs < 2 or blocs_confirmation < 2 or confirmer < 0 or seuil_arbres <= 0.0:
        raise ValueError("Il faut au moins 2 blocs et un seuil positif")
    diffs = tuple(difficulties)
    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    parties = 0

    def jouer(taches: list[_Task]) -> list[float]:
        nonlocal parties
        parties += len(taches)
        if pool is None:
            return [float(_play(t)[0]) for t in taches]
        issues = pool.map(_play, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
        return [float(i[0]) for i in issues]

    depistage: dict[str, Any] | None = None
    confirmations: list[dict[str, Any]] = []
    try:
        if paire:
            cible = (min(paire), max(paire))
            confirmations.append(
                _plan_2x2(cible, jouer, t0, budget_s, bot, options, diffs, n_players, base_seed, blocs, seuil_arbres)
            )
        else:
            part = 0.7 if confirmer > 0 else 1.0
            depistage, candidates = _depister(
                jouer, t0, budget_s * part, bot, options, tuiles, diffs, n_players, base_seed, blocs
            )
            a_confirmer = candidates[:confirmer]
            for rang, cible in enumerate(a_confirmer):
                # Le temps restant est partagé entre les paires ; un premier regard est toujours joué
                ecoule = time.perf_counter() - t0
                echeance = ecoule + max(0.0, budget_s - ecoule) / (len(a_confirmer) - rang)
                confirmations.append(
                    _plan_2x2(
                        cible, jouer, t0, echeance, bot, options, diffs, n_players, base_seed + 1, blocs_confirmation, seuil_arbres
                    )
                )
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    return {
        "schema": SCHEMA,
        "question": question,
        "bot": bot,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "depistage": depistage,
        "confirmations": confirmations,
        "seuil_arbres": seuil_arbres,
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": parties,
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def _depister(
    jouer: Callable[[list[_Task]], list[float]],
    t0: float,
    budget_s: float,
    bot: str,
    options: ConfigItems,
    tuiles: Sequence[str],
    diffs: Sequence[str],
    n_players: Sequence[int],
    base_seed: int,
    blocs: int,
) -> tuple[dict[str, Any], list[Paire]]:
    pools = table_pools(required_tiles=frozenset(tuiles), n_players=n_players)
    pas = len(pools) * len(diffs)
    n_blocs = max(pas, (int(blocs) // pas) * pas)
    minimum = min(n_blocs, max(pas, (BLOCS_MIN // pas) * pas))
    par_paire: dict[Paire, list[float]] = {}
    par_tuile: dict[str, list[float]] = {}
    ensembles: list[tuple[float, float]] = []
    joues = 0
    arret = "BLOCS_DEMANDES"
    for debut in range(0, n_blocs, pas):
        if debut >= minimum and time.perf_counter() - t0 >= budget_s:
            arret = "BUDGET_DE_TEMPS"
            break
        tables: list[tuple[tuple[str, ...], int]] = []
        taches: list[_Task] = []
        for i in range(debut, debut + pas):
            cercle, difficulte = pair_table(pools, diffs, i)
            actives = tuple(cercle.active_tiles)
            plan, _paires = plan_du_bloc(actives, tuiles)
            g_tirage = base_seed * 1_000_003 + i * 7919 + 61
            g_bot = base_seed * 1_000_033 + i * 104_729 + 67
            taches.extend(_tache(cercle, difficulte, g_tirage, g_bot, bot, options, e) for e in plan)
            tables.append((actives, len(plan)))
        scores = jouer(taches)
        q = 0
        for actives, n in tables:
            indices, valeurs, ensemble = lire_bloc(actives, tuiles, scores[q : q + n])
            q += n
            for cle, v in indices.items():
                par_paire.setdefault(cle, []).append(v)
            for t, v in valeurs.items():
                par_tuile.setdefault(t, []).append(v)
            if ensemble is not None:
                ensembles.append(ensemble)
        joues += pas

    lignes: list[dict[str, Any]] = []
    for cle in sorted(par_paire):
        vals = par_paire[cle]
        if len(vals) < BLOCS_MIN_PAR_PAIRE:
            continue
        moy, se, bas, haut, p = cluster_stats(vals)
        lignes.append({"paire": cle, "valeur": moy, "se": se, "bas": bas, "haut": haut, "blocs": len(vals), "p": p})
    _controler(lignes)

    def force(ln: dict[str, Any]) -> float:
        if ln["se"] > 0.0:
            return abs(ln["valeur"]) / ln["se"]
        return math.inf if abs(ln["valeur"]) > 0.0 else 0.0

    par_force = sorted(lignes, key=lambda ln: (-force(ln), ln["paire"]))
    etablies = [ln for ln in par_force if ln["q"] <= FDR]
    demis = sorted((ln["haut"] - ln["bas"]) / 2.0 for ln in lignes)

    def fiche(ln: dict[str, Any]) -> dict[str, Any]:
        return {
            "tuiles": list(ln["paire"]),
            "interaction_arbres": {"valeur": round(ln["valeur"], 2), "ic95": [round(ln["bas"], 2), round(ln["haut"], 2)]},
            "blocs": ln["blocs"],
            "q": round(ln["q"], 4),
        }

    depistage: dict[str, Any] = {
        "blocs": joues,
        "blocs_demandes": n_blocs,
        "arret": arret,
        "tables_eligibles": sum(len(p) for p in pools),
        "tuiles_imposees": list(tuiles),
        "paires_jugees": len(lignes),
        "paires_vues": len(par_paire),
        "precision_mediane_arbres": round(demis[len(demis) // 2], 2) if demis else None,
        "taux_de_fausses_decouvertes": FDR,
        "synergies": [fiche(ln) for ln in etablies if ln["valeur"] > 0.0],
        "redondances": [fiche(ln) for ln in etablies if ln["valeur"] < 0.0],
        "pistes_non_etablies": [fiche(ln) for ln in par_force if ln["q"] > FDR][:6],
        "toutes_les_paires": [
            [ln["paire"][0], ln["paire"][1], round(ln["valeur"], 2), round((ln["haut"] - ln["bas"]) / 2.0, 2), ln["blocs"], round(ln["q"], 4)]
            for ln in lignes
        ],
        "pouvoirs": {t: {**_mesure(par_tuile[t]), "blocs": len(par_tuile[t])} for t in sorted(par_tuile)},
        "ensemble": None,
    }
    if ensembles:
        depistage["ensemble"] = {
            "valeur_de_tous_les_pouvoirs_arbres": _mesure([e[0] for e in ensembles]),
            "somme_des_valeurs_de_chacun_arbres": _mesure([e[1] for e in ensembles]),
            # Même signe que l'indice d'une paire. Négatif : retirer un pouvoir coûte moins que sa part,
            # les autres le remplacent (redondance). Positif : chacun est nécessaire aux autres.
            "somme_moins_ensemble_arbres": _mesure([e[1] - e[0] for e in ensembles]),
        }
    return depistage, [ln["paire"] for ln in par_force]


def _plan_2x2(
    paire: Paire,
    jouer: Callable[[list[_Task]], list[float]],
    t0: float,
    echeance_s: float,
    bot: str,
    options: ConfigItems,
    diffs: Sequence[str],
    n_players: Sequence[int],
    base_seed: int,
    blocs: int,
    seuil: float,
) -> dict[str, Any]:
    """Plan 2 × 2 d'une paire dans le jeu complet, par tranches, jusqu'aux blocs demandés ou à l'échéance."""
    pools = table_pools(required_tiles=frozenset(paire), n_players=n_players)
    indices: list[float] = []
    tranche = 8
    arret = "BLOCS_DEMANDES"
    while len(indices) < blocs:
        if len(indices) >= 3 * tranche and time.perf_counter() - t0 >= echeance_s:
            arret = "BUDGET_DE_TEMPS"
            break
        fin = min(blocs, len(indices) + tranche)
        taches: list[_Task] = []
        for i in range(len(indices), fin):
            cercle, difficulte = pair_table(pools, diffs, i)
            g_tirage = base_seed * 1_000_003 + i * 7919 + 71
            g_bot = base_seed * 1_000_033 + i * 104_729 + 73
            taches.extend(
                _tache(cercle, difficulte, g_tirage, g_bot, bot, options, e)
                for e in (frozenset(), frozenset({paire[0]}), frozenset({paire[1]}), frozenset(paire))
            )
        scores = jouer(taches)
        indices.extend(
            scores[q] - scores[q + 1] - scores[q + 2] + scores[q + 3] for q in range(0, len(scores), 4)
        )
    return {
        "tuiles": list(paire),
        "tables_eligibles": sum(len(p) for p in pools),
        "arret": arret,
        "interaction_arbres": _mesure(indices),
        "blocs": len(indices),
        "verdict": _verdict(indices, seuil),
    }


def _txt(m: dict[str, Any]) -> str:
    v, (bas, haut) = m["valeur"], m["ic95"]
    return f"{v:+.2f}" if bas is None else f"{v:+.2f} [{bas:+.2f} ; {haut:+.2f}]"


def render_synergies(result: dict[str, Any]) -> str:
    """Constat texte : les interactions établies, les pistes, les confirmations."""
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Synergies entre tuiles, bot {result['bot']}. Indice = score avec les deux pouvoirs, moins chacun seul, "
        "plus aucun des deux, en arbres (positif : synergie ; négatif : redondance)"
    )
    lines.append("Jeu : " + ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in result["jeu"].items()))
    dep = result["depistage"]
    if dep is not None:
        lines.append(
            f"Dépistage dans le jeu complet : {dep['blocs']} blocs (une table, un tirage)"
            + (f" — arrêté par le budget de temps avant les {dep['blocs_demandes']} blocs demandés" if dep["arret"] == "BUDGET_DE_TEMPS" else "")
            + (f" ; tables contenant {', '.join(dep['tuiles_imposees'])}" if dep["tuiles_imposees"] else "")
            + f" ; {dep['paires_jugees']} paires jugées sur {dep['paires_vues']} vues"
            + (f", précision médiane ±{dep['precision_mediane_arbres']} arbre(s)" if dep["precision_mediane_arbres"] is not None else "")
        )
        for titre, cle in (("Synergies établies", "synergies"), ("Redondances établies", "redondances")):
            if dep[cle]:
                lines.append(f"{titre} (taux de fausses découvertes {int(100 * dep['taux_de_fausses_decouvertes'])} %) :")
                lines.extend(
                    f"- {_nom(f['tuiles'][0])} × {_nom(f['tuiles'][1])} : {_txt(f['interaction_arbres'])} ({f['blocs']} blocs)"
                    for f in dep[cle][:8]
                )
                if len(dep[cle]) > 8:
                    lines.append(f"- … et {len(dep[cle]) - 8} autre(s), dans le fichier de sortie")
            else:
                lines.append(f"{titre} : aucune")
        if dep["pistes_non_etablies"]:
            lines.append("Pistes les plus fortes, non établies :")
            lines.extend(
                f"- {_nom(f['tuiles'][0])} × {_nom(f['tuiles'][1])} : {_txt(f['interaction_arbres'])} ({f['blocs']} blocs)"
                for f in dep["pistes_non_etablies"][:4]
            )
        pv = dep["pouvoirs"]
        if pv:
            tri = sorted(pv, key=lambda t: -pv[t]["valeur"])
            lines.append(
                "Valeur des pouvoirs dans le jeu complet : les plus utiles "
                + ", ".join(f"{_nom(t)} {pv[t]['valeur']:+.1f}" for t in tri[:3])
                + " ; les moins utiles "
                + ", ".join(f"{_nom(t)} {pv[t]['valeur']:+.1f}" for t in tri[-3:])
            )
        ens = dep["ensemble"]
        if ens is not None:
            ecart = ens["somme_moins_ensemble_arbres"]
            if ecart["ic95"][0] is not None and ecart["ic95"][0] > 0.0:
                sens = "complémentarité d'ensemble (retirer un pouvoir coûte plus que sa part)"
            elif ecart["ic95"][1] is not None and ecart["ic95"][1] < 0.0:
                sens = "redondance d'ensemble (quand un pouvoir manque, les autres le remplacent en partie)"
            else:
                sens = "ni complémentarité ni redondance d'ensemble établie"
            lines.append(
                f"Tous les pouvoirs d'une table valent ensemble {_txt(ens['valeur_de_tous_les_pouvoirs_arbres'])} arbre(s) ; "
                f"retirés un par un du jeu complet, ils coûtent au total {_txt(ens['somme_des_valeurs_de_chacun_arbres'])} ; "
                f"écart {_txt(ecart)} : {sens}"
            )
    if result["confirmations"]:
        lines.append("Plan 2 × 2 dans le jeu complet" + (", sur des tirages neufs :" if dep is not None else " :"))
        for c in result["confirmations"]:
            lines.append(
                f"- {_nom(c['tuiles'][0])} × {_nom(c['tuiles'][1])} : {_txt(c['interaction_arbres'])} arbre(s), "
                f"{c['blocs']} blocs ({c['tables_eligibles']} tables possibles) | {c['verdict']}"
                + (" (arrêté par le budget de temps)" if c["arret"] == "BUDGET_DE_TEMPS" else "")
            )
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s")
    return "\n".join(lines)


__all__ = [
    "SCHEMA",
    "lire_bloc",
    "plan_du_bloc",
    "render_synergies",
    "synergies",
]
