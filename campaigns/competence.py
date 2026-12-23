"""Épreuve de la première pose : où un joueur devrait-il poser son premier Défenseur ?

Pour une position de jeu et un joueur, l'épreuve calcule ce que rapporte chaque pose légale de
1re vague, en arbres au Décompte du Tour 7. Le joueur ne voit pas les tirages des autres : chaque
pose est donc évaluée sur plusieurs « mondes », c'est-à-dire plusieurs tirages du tour qui donnent
au joueur exactement la même vue. La suite de la partie est jouée par un bot de référence.

L'épreuve répond à deux questions :
- une tuile est-elle une bonne pose, ou sa faiblesse est-elle démontrée ? (avantage de la tuile
  sur la meilleure autre pose, moyenné sur les positions où elle est accessible) ;
- un bot choisit-il la bonne pose ? (regret : ce que la meilleure pose aurait rapporté de plus).

Par défaut, les positions sont produites par le bot témoin bâtisseur, qui ne dépend d'aucun bot
du panel : elles sont identiques sur toute branche qui joue le même jeu, mais peu réalistes.
`positions_par` permet de les faire produire par un bot du panel, pour des positions plus proches
de vraies parties ; elles dépendent alors de ce bot.

Ce module fait partie du banc commun : il ne dépend que du moteur, des bots, de
`campaigns/banc_commun.py` et de `campaigns/temoins.py`.
"""

from __future__ import annotations

import multiprocessing as mp
import platform
import time
from collections.abc import Sequence
from typing import Any

from bots import AGENT_KINDS, make_agent
from campaigns.banc_commun import commit_courant, departs, empreinte_du_code, moyenne_ic
from campaigns.temoins import BatisseurAleatoire
from engine import GameConfig, GameScenario, GameState
from engine.assises import ALL_197_CIRCLES, CircleSpec
from engine.catalog import ALL_TILE_IDS, CATALOG_30_TILES
from engine.core import (
    Action,
    Agent,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.rng import BagPiece
from engine.state import PlayerObservation

SCHEMA = "epreuve-pose-v2"
TOURS_EPREUVE: tuple[int, ...] = (2, 3, 4, 5, 6, 7)
TEMOIN = "TEMOIN_BATISSEUR"
_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Verdicts par tuile
POSE_SOUVENT_LA_MEILLEURE = "SOUVENT_LA_MEILLEURE_POSE"
POSE_RAREMENT_LA_MEILLEURE = "RAREMENT_LA_MEILLEURE_POSE"
POSE_PARTAGEE = "PARTAGE"
POSE_TROP_PEU_DE_CAS = "TROP_PEU_DE_CAS"
MIN_CAS_PAR_TUILE = 12


class _PoseForcee:
    """Joue comme le bot de base, sauf la 1re pose d'un siège, imposée (ou seulement relevée)."""

    def __init__(self, base: Agent, seat: int, action: Action | None = None) -> None:
        self.base = base
        self.seat = seat
        self.action = action
        self.legal: tuple[Action, ...] | None = None
        self.obs: PlayerObservation | None = None

    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        chosen = self.base.choose_wave_action(obs, legal_actions, wave=wave)
        if wave == 1 and obs.observer_seat == self.seat and self.legal is None:
            self.legal = legal_actions
            self.obs = obs
            if self.action is not None:
                return self.action
        return chosen

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        return self.base.choose_oiseaux_die(obs, piece, dice)

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return self.base.choose_order(obs, context, items)

    def choose_option(
        self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]
    ) -> Action:
        return self.base.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        return self.base.choose_accalmie_action(obs, legal_actions)

    def choose_wave2_lock(
        self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]
    ) -> bool:
        """Crochet facultatif du moteur (pose définitive ou en réflexion) : à relayer tel quel."""
        lock_fn = getattr(self.base, "choose_wave2_lock", None)
        return True if lock_fn is None else bool(lock_fn(obs, chosen_action, legal_actions))


def _finir_le_tour(state: GameState, scenario: GameScenario, agent: Agent) -> None:
    """Étapes 2 à 5 du tour courant (l'Étape 1 est déjà jouée)."""
    run_step2_pose_et_revelation(state, agent)
    run_step3_constructions(state, agent)
    run_step4a_engagement(state, agent)
    run_step4b_assaut(state)
    if run_step5a_accalmie(state, agent) is None:
        run_step5b_menage_ou_decompte(state)


def _finir_la_partie(state: GameState, scenario: GameScenario, agent: Agent) -> int:
    """Termine la partie depuis l'Étape 2 du tour courant ; rend les arbres au Décompte du Tour 7."""
    _finir_le_tour(state, scenario, agent)
    while state.result is None:
        run_step1_ecoute(state, scenario)
        _finir_le_tour(state, scenario, agent)
    assert state.result is not None
    return state.result.score_final


def _cible(action: Action) -> str:
    """Identifiant de tuile visé par une pose, ou « FORET »."""
    return str(action[1]) if action[0] == "TUILE" else "FORET"


def avantage_croise(valeurs: Sequence[Sequence[float]], groupe_a: Sequence[int], groupe_b: Sequence[int]) -> float:
    """Avantage du meilleur du groupe A sur le meilleur du groupe B, sans biais de sélection.

    `valeurs[i][w]` est la valeur de l'action i dans le monde w. Choisir le meilleur de chaque
    groupe et mesurer l'écart sur les mêmes mondes favoriserait le groupe le plus nombreux : ici
    le choix se fait sur une moitié des mondes et la mesure sur l'autre, dans les deux sens.
    """
    n_w = len(valeurs[0])
    halves = (range(0, n_w, 2), range(1, n_w, 2))
    total = 0.0
    for pick, measure in (halves, halves[::-1]):

        def best(group: Sequence[int], pick: range = pick) -> int:
            return max(group, key=lambda i: (sum(valeurs[i][w] for w in pick), -i))

        a, b = best(groupe_a), best(groupe_b)
        total += sum(valeurs[a][w] - valeurs[b][w] for w in measure) / float(len(measure))
    return total / 2.0


_Task = tuple[int, str, int, int, int, int, int, str, tuple[str, ...], tuple[str, ...], str]


def _position(task: _Task) -> list[dict[str, Any]]:
    """Une position : tous les joueurs dont la vue a pu être reproduite assez de fois."""
    cid, difficulty, gen_seed, sc_seed, tour, n_mondes, max_essais, suite, candidats, cibles, par = task
    circle = _CIRCLES_BY_ID[cid]
    cfg = GameConfig(peuples=circle.peuples, difficulty=difficulty, continue_after_triomphe=True)
    state = GameState(cfg)
    scenario = GameScenario.generate(sc_seed)
    temoin: Agent = (
        BatisseurAleatoire(bot_seed=gen_seed) if par == TEMOIN else make_agent(par, bot_seed=gen_seed)
    )
    while state.result is None and state.tour < tour:
        run_step1_ecoute(state, scenario)
        _finir_le_tour(state, scenario, temoin)
    if state.result is not None or state.tour != tour:
        return []
    base = state.clone()
    vrai = base.clone()
    run_step1_ecoute(vrai, scenario)
    seats = range(circle.n_players)
    vues = [vrai.make_observation(s) for s in seats]

    # Quels joueurs ont une pose à étudier ? (au moins 2 poses légales, dont une tuile ciblée)
    legales: dict[int, tuple[Action, ...]] = {}
    for s in seats:
        sonde = _PoseForcee(make_agent(suite, bot_seed=gen_seed), s)
        _finir_le_tour(vrai.clone(), scenario, sonde)
        if sonde.legal is None or len(sonde.legal) < 2:
            continue
        tuiles = {_cible(a) for a in sonde.legal} - {"FORET"}
        if tuiles and (not cibles or tuiles & set(cibles)):
            legales[s] = sonde.legal
    if not legales:
        return []

    # Mondes : autres tirages du même tour qui donnent au joueur exactement la même vue
    mondes: dict[int, list[tuple[GameState, GameScenario]]] = {s: [(vrai, scenario)] for s in legales}
    essais = 0
    while essais < max_essais and any(len(m) < n_mondes for m in mondes.values()):
        essais += 1
        alt = GameScenario.generate(sc_seed * 1_000_003 + essais)
        monde = base.clone()
        run_step1_ecoute(monde, alt)
        for s, found in mondes.items():
            if len(found) < n_mondes and monde.make_observation(s) == vues[s]:
                found.append((monde, alt))

    out: list[dict[str, Any]] = []
    for s, actions in legales.items():
        found = mondes[s]
        if len(found) < n_mondes:
            continue
        valeurs: list[list[float]] = []
        for action in actions:
            ligne: list[float] = []
            for w, (monde, alt) in enumerate(found):
                # Même graine de bot pour toutes les poses d'un même monde : écarts appariés
                agent = _PoseForcee(make_agent(suite, bot_seed=gen_seed * 7919 + w), s, action)
                ligne.append(float(_finir_la_partie(monde.clone(), alt, agent)))
            valeurs.append(ligne)
        idx = list(range(len(actions)))
        moyennes = [sum(v) / float(len(v)) for v in valeurs]
        par_tuile: dict[str, dict[str, float]] = {}
        for tid in sorted({_cible(a) for a in actions} - {"FORET"}):
            dedans = [i for i in idx if _cible(actions[i]) == tid]
            dehors = [i for i in idx if _cible(actions[i]) != tid]
            if dehors:
                par_tuile[tid] = {
                    "avantage": avantage_croise(valeurs, dedans, dehors),
                    "meilleure": float(max(idx, key=lambda i: (moyennes[i], -i)) in dedans),
                }
        choix: dict[str, dict[str, Any]] = {}
        for kind in candidats:
            reponse = make_agent(kind, bot_seed=gen_seed).choose_wave_action(vues[s], actions, wave=1)
            k = actions.index(reponse)
            choix[kind] = {
                "cible": _cible(reponse),
                # Regret sans biais : la « meilleure pose » est choisie sur une moitié des mondes
                "regret": avantage_croise(valeurs, idx, [k]),
            }
        out.append(
            {
                "table": circle.key,
                "difficulte": difficulty,
                "tour": tour,
                "peuple": circle.peuples[s],
                "n_poses": len(actions),
                "tuiles": par_tuile,
                "choix": choix,
            }
        )
    return out


def verdict_de_pose(n: int, stat: dict[str, Any], part_meilleure_pct: float) -> str:
    """Classe une tuile d'après son avantage moyen sur la meilleure autre pose."""
    if n < MIN_CAS_PAR_TUILE or stat["ic95"] is None:
        return POSE_TROP_PEU_DE_CAS
    lo, hi = stat["ic95"]
    if lo > 0.0:
        return POSE_SOUVENT_LA_MEILLEURE
    if hi < 0.0 and part_meilleure_pct < 25.0:
        return POSE_RAREMENT_LA_MEILLEURE
    return POSE_PARTAGEE


def epreuve_premiere_pose(
    *,
    candidats: Sequence[str] = ("B3_ATTENTIF",),
    suite: str = "B3_ATTENTIF",
    tuiles: Sequence[str] = (),
    positions_par: str = TEMOIN,
    positions: int = 24,
    mondes: int = 12,
    max_essais: int = 6000,
    tours: Sequence[int] = TOURS_EPREUVE,
    budget_s: float = 120.0,
    workers: int = 2,
    base_seed: int = 20261223,
) -> dict[str, Any]:
    """Joue l'épreuve sur `positions` positions et rend le bilan par tuile et par bot."""
    for kind in (*candidats, suite, *(() if positions_par == TEMOIN else (positions_par,))):
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    unknown = [t for t in tuiles if t not in ALL_TILE_IDS]
    if unknown:
        raise ValueError(f"Tuiles inconnues : {unknown}")
    if not candidats or positions < 1 or mondes < 4 or mondes % 2 or max_essais < 1:
        raise ValueError("Il faut un candidat, une position, et un nombre pair de mondes (4 au moins)")
    if not tours or any(t < 2 or t > 7 for t in tours):
        raise ValueError("Tours de l'épreuve : de 2 à 7")
    starts = departs(tuiles)
    if not starts:
        raise ValueError(f"Aucune table ne contient {sorted(tuiles)}")
    # Chaque taille de table fournit autant de positions : la vue d'un joueur se retrouve plus
    # rarement aux grandes tables, qui sinon domineraient les positions sans donner de cas.
    par_taille: dict[int, list[tuple[CircleSpec, str]]] = {}
    for circle, diff in starts:
        par_taille.setdefault(circle.n_players, []).append((circle, diff))
    pools = [par_taille[n] for n in sorted(par_taille)]
    t0 = time.perf_counter()
    tasks: list[_Task] = []
    for i in range(positions):
        pool = pools[i % len(pools)]
        circle, diff = pool[(i // len(pools)) % len(pool)]
        tasks.append(
            (
                circle.circle_id,
                diff,
                base_seed + i,
                base_seed * 31 + i * 7919,
                tours[(i // len(pools)) % len(tours)],
                mondes,
                max_essais,
                suite,
                tuple(candidats),
                tuple(tuiles),
                positions_par,
            )
        )
    items: list[dict[str, Any]] = []
    done = 0
    n_workers = max(1, int(workers))
    lot = 2 * n_workers
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    try:
        # Par lots, pour pouvoir s'arrêter au budget sans dépendre de l'ordre d'arrivée
        while done < len(tasks) and (done == 0 or time.perf_counter() - t0 < budget_s):
            chunk = tasks[done : done + lot]
            results = [_position(t) for t in chunk] if pool is None else pool.map(_position, chunk, chunksize=1)
            for res in results:
                items.extend(res)
            done += len(chunk)
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    par_tuile: list[dict[str, Any]] = []
    for tid in ALL_TILE_IDS:
        cas = [it for it in items if tid in it["tuiles"]]
        if not cas or (tuiles and tid not in tuiles):
            continue
        avantages = [float(it["tuiles"][tid]["avantage"]) for it in cas]
        part = 100.0 * sum(float(it["tuiles"][tid]["meilleure"]) for it in cas) / float(len(cas))
        stat = moyenne_ic(avantages)
        ligne: dict[str, Any] = {
            "tuile": tid,
            "nom": CATALOG_30_TILES[tid].name,
            "famille": CATALOG_30_TILES[tid].famille,
            "n_cas": len(cas),
            "avantage_arbres": stat,
            "meilleure_pose_pct": round(part, 1),
            "verdict": verdict_de_pose(len(cas), stat, part),
            "choisie_pct": {
                kind: round(100.0 * sum(it["choix"][kind]["cible"] == tid for it in cas) / float(len(cas)), 1)
                for kind in candidats
            },
        }
        par_tuile.append(ligne)
    par_bot: dict[str, Any] = {}
    for kind in candidats:
        if items:
            regrets = [float(it["choix"][kind]["regret"]) for it in items]
            par_bot[kind] = {"n_cas": len(items), "regret_arbres": moyenne_ic(regrets)}
    return {
        "schema": SCHEMA,
        "sens": (
            "avantage = arbres au Décompte du Tour 7 si le joueur pose sur la tuile, moins la "
            "meilleure autre pose ; regret = ce que la meilleure pose aurait rapporté de plus"
        ),
        "suite_jouee_par": suite,
        "positions_produites_par": positions_par,
        "mondes_par_cas": mondes,
        "positions_demandees": positions,
        "positions_jouees": done,
        "cas": len(items),
        "tuiles": par_tuile,
        "bots": par_bot,
        "tracabilite": {
            "commit": commit_courant(),
            "empreinte_moteur_et_bots": empreinte_du_code(),
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def render_epreuve(result: dict[str, Any]) -> str:
    lines = [
        (
            "Épreuve de la première pose. Avantage = arbres gagnés en posant sur la tuile plutôt que "
            f"sur la meilleure autre pose (positions de {result['positions_produites_par']}, "
            f"suite jouée par {result['suite_jouee_par']}, {result['mondes_par_cas']} mondes par cas)"
        ),
        "tuile | cas | avantage [IC95] | meilleure pose % | choisie % par bot | verdict",
    ]
    for r in result["tuiles"]:
        st = r["avantage_arbres"]
        ic = "" if st["ic95"] is None else f" [{st['ic95'][0]:+.2f} ; {st['ic95'][1]:+.2f}]"
        choisie = ", ".join(f"{k} {v}" for k, v in r["choisie_pct"].items())
        lines.append(
            f"{r['tuile']} {r['nom']} | {r['n_cas']} | {st['moyenne']:+.2f}{ic} | "
            f"{r['meilleure_pose_pct']} | {choisie} | {r['verdict']}"
        )
    for kind, b in result["bots"].items():
        st = b["regret_arbres"]
        ic = "" if st["ic95"] is None else f" [{st['ic95'][0]:+.2f} ; {st['ic95'][1]:+.2f}]"
        lines.append(f"Regret de {kind} : {st['moyenne']:+.2f} arbre par pose{ic}, sur {b['n_cas']} cas")
    tr = result["tracabilite"]
    lines.append(
        f"Traçabilité : commit {tr['commit']}, {tr['python']}, {result['positions_jouees']} positions "
        f"sur {result['positions_demandees']}, {result['cas']} cas, {tr['secondes']} s"
    )
    return "\n".join(lines)


__all__ = [
    "MIN_CAS_PAR_TUILE",
    "SCHEMA",
    "TEMOIN",
    "TOURS_EPREUVE",
    "avantage_croise",
    "epreuve_premiere_pose",
    "render_epreuve",
    "verdict_de_pose",
]
