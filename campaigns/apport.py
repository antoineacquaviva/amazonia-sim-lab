"""Apport de chaque Peuple : ce que la table perd quand son siège joue de façon neutre.

Plan. Un « bloc » est une table et un tirage. Dans chaque bloc, toutes les équipes mixtes possibles
sont jouées : chaque Peuple est tenu soit par le bot fort, soit par le bot neutre (2 puissance N
parties pour N joueurs, 64 au plus), sur le même tirage et les mêmes graines de bot.

La valeur de Shapley d'un Peuple est le gain moyen de la table quand ce Peuple passe du jeu neutre
au jeu fort, toutes les compositions du reste de l'équipe étant pesées équitablement. Les valeurs
des Peuples d'une table ont pour somme exacte l'écart entre l'équipe toute forte et l'équipe toute
neutre : c'est un partage, pas une estimation de plus. L'indice d'interaction de deux Peuples dit
si bien jouer ensemble rapporte plus que la somme des deux (ils se renforcent) ou moins (l'un
compense l'autre). Son signe dépend du bot neutre choisi : il se lit avec prudence.

Le même bloc donne deux mesures descriptives dans le jeu fort : ce que valent les pouvoirs des
tuiles que le Peuple gouverne (jeu complet moins jeu où elles sont éteintes), et les arbres
restés debout sur son rayon.
"""

from __future__ import annotations

import json
import math
import multiprocessing as mp
import platform
import time
from collections.abc import Sequence
from typing import Any

from bots import AGENT_KINDS, MixedTeamAgent, make_agent
from campaigns.labo import ConfigItems, _jsonable, pair_table, table_pools
from campaigns.runner_s5 import _git_head_sha
from campaigns.stats import cluster_stats, compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, UNIVERSAL_ORDER, CircleSpec
from engine.catalog import CATALOG_30_TILES
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState

SCHEMA = "apport-v1"
BLOCS_MIN = 16  # premier regard, toujours joué

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Tâche picklable : (cercle, difficulté, graine de tirage, graine de bot, bot fort, bot neutre,
# masque des sièges forts, options, tuiles éteintes)
_Tache = tuple[int, str, int, int, str, str, int, ConfigItems, tuple[str, ...]]
# Résultat : (score officiel en arbres, arbres debout par siège)
_Issue = tuple[int, tuple[int, ...]]


def _jouer(tache: _Tache) -> _Issue:
    cid, difficulte, g_tirage, g_bot, fort, neutre, masque, options, eteintes = tache
    cercle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(options)
    neutralisees = frozenset(kw.pop("neutralized_tiles", ())) | frozenset(eteintes)
    etat = GameState(
        GameConfig(peuples=cercle.peuples, difficulty=difficulte, neutralized_tiles=neutralisees, **kw)
    )
    agent_fort = make_agent(fort, bot_seed=g_bot)
    agent_neutre = make_agent(neutre, bot_seed=g_bot)
    equipe = MixedTeamAgent(
        agents_by_peuple={p: agent_fort for s, p in enumerate(cercle.peuples) if (masque >> s) & 1},
        default_agent=agent_neutre,
    )
    fin = play_game(etat, GameScenario.generate(g_tirage), equipe, check_invariants=False)
    debout = tuple(sum(p.arbres_debout for p in r.parcelles) for r in etat.rayons)
    return (int(fin.score_final), debout)


def shapley(v: Sequence[float], n: int) -> list[float]:
    """Valeurs de Shapley de n joueurs ; `v[masque]` est le score quand les sièges du masque jouent fort."""
    if len(v) != 1 << n:
        raise ValueError("Il faut un score par équipe mixte possible")
    poids = [math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n) for k in range(n)]
    out = [0.0] * n
    for masque in range(1 << n):
        k = masque.bit_count()
        for i in range(n):
            if not (masque >> i) & 1:
                out[i] += poids[k] * (v[masque | (1 << i)] - v[masque])
    return out


def interactions(v: Sequence[float], n: int) -> dict[tuple[int, int], float]:
    """Indice d'interaction de Shapley de chaque paire de sièges (positif : bien jouer ensemble rapporte plus)."""
    if len(v) != 1 << n:
        raise ValueError("Il faut un score par équipe mixte possible")
    if n < 2:
        return {}
    poids = [math.factorial(k) * math.factorial(n - k - 2) / math.factorial(n - 1) for k in range(n - 1)]
    out: dict[tuple[int, int], float] = {}
    for i in range(n):
        for j in range(i + 1, n):
            bi, bj = 1 << i, 1 << j
            total = 0.0
            for masque in range(1 << n):
                if masque & (bi | bj):
                    continue
                k = masque.bit_count()
                total += poids[k] * (v[masque | bi | bj] - v[masque | bi] - v[masque | bj] + v[masque])
            out[(i, j)] = total
    return out


def _mesure(valeurs: Sequence[float], nd: int = 2) -> dict[str, Any]:
    moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return {"valeur": round(moy, nd), "ic95": [None, None]}
    return {"valeur": round(moy, nd), "ic95": [round(bas, nd), round(haut, nd)]}


def apport_des_peuples(
    *,
    fort: str = "B3_ATTENTIF",
    neutre: str = "B1_DEBUTANT",
    options: ConfigItems = (),
    blocs: int = 96,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Joue toutes les équipes mixtes de chaque bloc et rend un constat compact (schéma apport-v1)."""
    for kind in (fort, neutre):
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    if fort == neutre:
        raise ValueError("Le bot fort et le bot neutre doivent être deux bots différents")
    for kind in (fort, neutre):
        if kind in ("B0_FORET_SANS_DEFENSE", "H1_PARAVENTS_OUVERTS"):
            raise ValueError(f"{kind} est un réglage de toute la table : il ne peut pas tenir un seul siège")
    if "difficulty" in dict(options):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    if blocs < 2:
        raise ValueError("Il faut au moins 2 blocs")
    diffs = tuple(difficulties)
    pools = table_pools(n_players=n_players)
    pas = len(pools) * len(diffs)
    n_blocs = max(pas, (int(blocs) // pas) * pas)
    minimum = min(n_blocs, max(pas, (BLOCS_MIN // pas) * pas))

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    par_peuple: dict[str, dict[str, list[float]]] = {
        p: {"shapley": [], "part_equitable": [], "tuiles": [], "debout": [], "seul": [], "sans": []} for p in UNIVERSAL_ORDER
    }
    voisins: list[float] = []
    voisins_des_grandes: list[float] = []
    eloignes: list[float] = []
    par_paire: dict[tuple[str, str], list[float]] = {}
    totaux: list[float] = []
    forts_pct: list[float] = []
    neutres_pct: list[float] = []
    parties = 0
    joues = 0
    arret = "BLOCS_DEMANDES"
    try:
        for debut in range(0, n_blocs, pas):
            if debut >= minimum and time.perf_counter() - t0 >= budget_s:
                arret = "BUDGET_DE_TEMPS"
                break
            plan: list[tuple[CircleSpec, int]] = []
            taches: list[_Tache] = []
            for i in range(debut, debut + pas):
                cercle, difficulte = pair_table(pools, diffs, i)
                n = cercle.n_players
                g_tirage = base_seed * 1_000_003 + i * 7919 + 81
                g_bot = base_seed * 1_000_033 + i * 104_729 + 83
                taches.extend(
                    (cercle.circle_id, difficulte, g_tirage, g_bot, fort, neutre, masque, options, ())
                    for masque in range(1 << n)
                )
                plein = (1 << n) - 1
                for p in cercle.peuples:
                    gouvernees = tuple(sorted(t for t in cercle.active_tiles if CATALOG_30_TILES[t].gouverneur == p))
                    taches.append((cercle.circle_id, difficulte, g_tirage, g_bot, fort, neutre, plein, options, gouvernees))
                plan.append((cercle, (1 << n) + n))
            if pool is None:
                issues = [_jouer(t) for t in taches]
            else:
                issues = pool.map(_jouer, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
            parties += len(taches)
            q = 0
            for cercle, taille in plan:
                n = cercle.n_players
                bloc = issues[q : q + taille]
                q += taille
                v = [float(b[0]) for b in bloc[: 1 << n]]
                plein = (1 << n) - 1
                phi = shapley(v, n)
                total = v[plein] - v[0]
                totaux.append(total)
                forts_pct.append(100.0 * v[plein] / (11.0 * n))
                neutres_pct.append(100.0 * v[0] / (11.0 * n))
                debout = bloc[plein][1]
                for s, p in enumerate(cercle.peuples):
                    fiche = par_peuple[p]
                    fiche["shapley"].append(phi[s])
                    fiche["part_equitable"].append(total / n)
                    fiche["tuiles"].append(v[plein] - float(bloc[(1 << n) + s][0]))
                    fiche["debout"].append(float(debout[s]))
                    fiche["seul"].append(v[1 << s] - v[0])
                    fiche["sans"].append(v[plein] - v[plein ^ (1 << s)])
                for (a, b), val in interactions(v, n).items():
                    adjacents = (b - a) in (1, n - 1)
                    (voisins if adjacents else eloignes).append(val)
                    if adjacents and n >= 4:
                        voisins_des_grandes.append(val)
                    if adjacents:
                        cle = tuple(sorted((cercle.peuples[a], cercle.peuples[b]), key=UNIVERSAL_ORDER.index))
                        par_paire.setdefault((cle[0], cle[1]), []).append(val)
            joues += pas
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    peuples: dict[str, Any] = {}
    for p in UNIVERSAL_ORDER:
        fiche = par_peuple[p]
        if len(fiche["shapley"]) < 2:
            continue
        equitable = sum(fiche["part_equitable"]) / len(fiche["part_equitable"])
        moyenne = sum(fiche["shapley"]) / len(fiche["shapley"])
        # Écart à la part équitable, bloc par bloc : positif, le Peuple pèse plus que sa part
        ecart = [a - b for a, b in zip(fiche["shapley"], fiche["part_equitable"], strict=True)]
        peuples[p] = {
            "blocs": len(fiche["shapley"]),
            "apport_arbres": _mesure(fiche["shapley"]),
            "poids_relatif": round(moyenne / equitable, 2) if abs(equitable) > 1e-9 else None,
            "ecart_a_la_part_equitable_arbres": _mesure(ecart),
            "seul_a_bien_jouer_arbres": _mesure(fiche["seul"]),
            "seul_a_mal_jouer_arbres": _mesure(fiche["sans"]),
            "pouvoirs_de_ses_tuiles_arbres": _mesure(fiche["tuiles"]),
            "arbres_debout_sur_son_rayon": _mesure(fiche["debout"]),
        }
    return {
        "schema": SCHEMA,
        "question": question,
        "fort": fort,
        "neutre": neutre,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "plan": {
            "blocs": joues,
            "blocs_demandes": n_blocs,
            "arret": arret,
            "tailles_de_table": [pl[0].n_players for pl in pools],
            "difficultes": list(diffs),
        },
        "equipe_forte_pct_foret": _mesure(forts_pct, 1) if forts_pct else None,
        "equipe_neutre_pct_foret": _mesure(neutres_pct, 1) if neutres_pct else None,
        "gain_total_arbres": _mesure(totaux) if totaux else None,
        "peuples": peuples,
        "interaction_de_jeu": {
            "entre_voisins_arbres": _mesure(voisins) if voisins else None,
            # À 3 joueurs tout le monde est voisin : la comparaison avec les éloignés se fait de 4 à 6 joueurs
            "entre_voisins_tables_de_4_a_6_arbres": _mesure(voisins_des_grandes) if voisins_des_grandes else None,
            "entre_eloignes_arbres": _mesure(eloignes) if eloignes else None,
            "par_frontiere": {
                f"{a}×{b}": {**_mesure(vals), "blocs": len(vals)}
                for (a, b), vals in sorted(par_paire.items())
                if len(vals) >= 6
            },
        },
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


def _txt(m: dict[str, Any] | None, nd: int = 2) -> str:
    if m is None:
        return "non mesuré"
    v, (bas, haut) = m["valeur"], m["ic95"]
    return f"{v:+.{nd}f}" if bas is None else f"{v:+.{nd}f} [{bas:+.{nd}f} ; {haut:+.{nd}f}]"


def _nom(peuple: str) -> str:
    return peuple.capitalize()


def render_apport(result: dict[str, Any]) -> str:
    """Constat texte : une ligne par Peuple, puis la coopération."""
    plan = result["plan"]
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Apport de chaque Peuple : {plan['blocs']} blocs (une table, un tirage, toutes les équipes mixtes "
        f"{result['fort']} / {result['neutre']})"
        + (f" — arrêté par le budget de temps avant les {plan['blocs_demandes']} blocs demandés" if plan["arret"] == "BUDGET_DE_TEMPS" else "")
    )
    lines.append("Jeu : " + ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in result["jeu"].items()))
    if result["gain_total_arbres"] is not None:
        lines.append(
            f"Équipe toute forte : {result['equipe_forte_pct_foret']['valeur']} % de forêt ; toute neutre : "
            f"{result['equipe_neutre_pct_foret']['valeur']} % ; gain à partager : {_txt(result['gain_total_arbres'])} arbres par table"
        )
    lines.append(
        "Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | "
        "pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)"
    )
    for p, f in sorted(result["peuples"].items(), key=lambda kv: -kv[1]["apport_arbres"]["valeur"]):
        lines.append(
            f"{_nom(p)} | {_txt(f['apport_arbres'])} | {f['poids_relatif']} | {_txt(f['ecart_a_la_part_equitable_arbres'])} | "
            f"{_txt(f['pouvoirs_de_ses_tuiles_arbres'])} | {f['arbres_debout_sur_son_rayon']['valeur']}"
        )
    inter = result["interaction_de_jeu"]
    if inter["entre_voisins_arbres"] is not None:
        ligne = f"Bien jouer à deux, moins la somme des deux : entre voisins {_txt(inter['entre_voisins_arbres'])} arbre(s)"
        if inter["entre_eloignes_arbres"] is not None and inter["entre_voisins_tables_de_4_a_6_arbres"] is not None:
            ligne += (
                f" ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins "
                f"{_txt(inter['entre_voisins_tables_de_4_a_6_arbres'])}, entre éloignés {_txt(inter['entre_eloignes_arbres'])}"
            )
        lines.append(ligne + " (positif : les deux se renforcent ; négatif : l'un compense l'autre)")
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s")
    return "\n".join(lines)


__all__ = ["SCHEMA", "apport_des_peuples", "interactions", "render_apport", "shapley"]
