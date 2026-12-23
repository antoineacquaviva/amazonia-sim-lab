"""Enjeu des décisions : où la partie se joue-t-elle ?

Test de perturbation. Sur une table et un tirage (un « bloc »), la partie est jouée par le bot, puis
rejouée en remplaçant un type de décision par un coup légal tiré au hasard, pour toute la table et
toute la partie : la 1re pose, la 2e pose, le dé des Oiseaux, le choix d'un pouvoir ou d'une cible,
l'ordre de résolution, l'Accalmie. La perte de score dit ce que vaut de bien jouer ce type de
décision. La même chose est faite tour par tour : toutes les décisions d'un tour jouées au hasard.

Le bot est interrogé à chaque décision, même quand son choix est remplacé : son état interne et
ses tirages restent ceux de la partie de base, et seuls les choix visés changent.
"""

from __future__ import annotations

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
from engine.core import Action, Agent, play_game
from engine.rng import BagPiece, GameScenario
from engine.state import GameConfig, GameState, PlayerObservation

SCHEMA = "enjeux-v2"
BLOCS_MIN = 16  # premier regard, toujours joué
TYPES: tuple[str, ...] = ("VAGUE1", "VAGUE2", "DE", "OPTION", "ORDRE", "ACCALMIE")
LIBELLES: dict[str, str] = {
    "VAGUE1": "1re pose",
    "VAGUE2": "2e pose",
    "DE": "dé des Oiseaux",
    "OPTION": "choix d'un pouvoir ou d'une cible",
    "ORDRE": "ordre de résolution",
    "ACCALMIE": "Accalmie",
}
TOURS: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7)
_HASARD = "B0_UNIFORME"

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Tâche picklable : (cercle, difficulté, graine de tirage, graine de bot, bot, types visés, tours visés, options)
_Tache = tuple[int, str, int, int, str, tuple[str, ...], tuple[int, ...], ConfigItems]
# Résultat : (score officiel en arbres, décisions réelles par type dans l'ordre de TYPES, dernier tour joué)
_Issue = tuple[int, tuple[int, ...], int]


class Perturbe:
    """Joue comme `bot`, sauf les décisions visées, tirées au hasard parmi les coups légaux.

    Sans tour précisé, le type est visé pendant toute la partie. `decisions` compte les décisions
    réelles de chaque type : celles où il y avait au moins deux choix.
    """

    def __init__(self, bot: Agent, hasard: Agent, types: Sequence[str] = (), tours: Sequence[int] = ()) -> None:
        self.bot = bot
        self.hasard = hasard
        self.types = frozenset(types)
        self.tours = frozenset(tours)
        self.decisions: dict[str, int] = dict.fromkeys(TYPES, 0)

    def _vise(self, genre: str, obs: PlayerObservation) -> bool:
        return genre in self.types and (not self.tours or obs.tour in self.tours)

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        genre = "VAGUE1" if wave == 1 else "VAGUE2"
        # La passe de confirmation de la 2e vague prolonge la même décision : elle n'est pas recomptée
        if len(legal_actions) > 1 and not (wave == 2 and obs.tentative_wave2):
            self.decisions[genre] += 1
        choix = self.bot.choose_wave_action(obs, legal_actions, wave=wave)
        if self._vise(genre, obs):
            return self.hasard.choose_wave_action(obs, legal_actions, wave=wave)
        return choix

    def choose_wave2_lock(self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        if self._vise("VAGUE2", obs):
            return True  # une pose tirée au hasard est définitive
        crochet = getattr(self.bot, "choose_wave2_lock", None)
        return True if crochet is None else bool(crochet(obs, chosen_action, legal_actions))

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        if dice[0] != dice[1]:
            self.decisions["DE"] += 1
        choix = self.bot.choose_oiseaux_die(obs, piece, dice)
        return self.hasard.choose_oiseaux_die(obs, piece, dice) if self._vise("DE", obs) else choix

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        if len(items) > 1:
            self.decisions["ORDRE"] += 1
        choix = self.bot.choose_order(obs, context, items)
        return self.hasard.choose_order(obs, context, items) if self._vise("ORDRE", obs) else choix

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        if len(options) > 1:
            self.decisions["OPTION"] += 1
        choix = self.bot.choose_option(obs, context, tile_id, options)
        return self.hasard.choose_option(obs, context, tile_id, options) if self._vise("OPTION", obs) else choix

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        if len(legal_actions) > 1:
            self.decisions["ACCALMIE"] += 1
        choix = self.bot.choose_accalmie_action(obs, legal_actions)
        return self.hasard.choose_accalmie_action(obs, legal_actions) if self._vise("ACCALMIE", obs) else choix


def _jouer(tache: _Tache) -> _Issue:
    cid, difficulte, g_tirage, g_bot, kind, types, tours, options = tache
    cercle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(options)
    neutralisees = frozenset(kw.pop("neutralized_tiles", ()))
    if kind == "H1_PARAVENTS_OUVERTS":
        kw.setdefault("open_paravents_bound", True)
    etat = GameState(
        GameConfig(peuples=cercle.peuples, difficulty=difficulte, neutralized_tiles=neutralisees, **kw)
    )
    agent = Perturbe(make_agent(kind, bot_seed=g_bot), make_agent(_HASARD, bot_seed=g_bot), types, tours)
    fin = play_game(etat, GameScenario.generate(g_tirage), agent, check_invariants=False)
    return (int(fin.score_final), tuple(agent.decisions[t] for t in TYPES), int(fin.tour_fin))


def _mesure(valeurs: Sequence[float], nd: int = 2) -> dict[str, Any]:
    moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return {"valeur": round(moy, nd), "ic95": [None, None]}
    return {"valeur": round(moy, nd), "ic95": [round(bas, nd), round(haut, nd)]}


def enjeux_des_decisions(
    *,
    bot: str = "B3_ATTENTIF",
    options: ConfigItems = (),
    blocs: int = 96,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Joue le test de perturbation et rend un constat compact (schéma enjeux-v1)."""
    if bot not in AGENT_KINDS:
        raise ValueError(f"Bot inconnu : {bot!r}. Bots : {', '.join(AGENT_KINDS)}")
    if bot == "B0_FORET_SANS_DEFENSE":
        raise ValueError("La forêt sans défense ne prend aucune décision : rien à perturber")
    if "difficulty" in dict(options):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    if blocs < 2:
        raise ValueError("Il faut au moins 2 blocs")
    diffs = tuple(difficulties)
    pools = table_pools(n_players=n_players)
    pas = len(pools) * len(diffs)
    n_blocs = max(pas, (int(blocs) // pas) * pas)
    minimum = min(n_blocs, max(pas, (BLOCS_MIN // pas) * pas))
    # Une partie de base, une par type, une par tour, une où tout est tiré au hasard
    variantes: list[tuple[tuple[str, ...], tuple[int, ...]]] = [
        ((), ()),
        *(((t,), ()) for t in TYPES),
        *((TYPES, (tour,)) for tour in TOURS),
        (TYPES, ()),
    ]

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    bases: list[float] = []
    fins: list[int] = []
    pertes: list[list[float]] = [[] for _ in variantes[1:]]
    comptes: list[list[float]] = [[] for _ in TYPES]
    joues = 0
    arret = "BLOCS_DEMANDES"
    try:
        for debut in range(0, n_blocs, pas):
            if debut >= minimum and time.perf_counter() - t0 >= budget_s:
                arret = "BUDGET_DE_TEMPS"
                break
            taches: list[_Tache] = []
            for i in range(debut, debut + pas):
                cercle, difficulte = pair_table(pools, diffs, i)
                g_tirage = base_seed * 1_000_003 + i * 7919 + 91
                g_bot = base_seed * 1_000_033 + i * 104_729 + 97
                taches.extend(
                    (cercle.circle_id, difficulte, g_tirage, g_bot, bot, types, tours, options)
                    for types, tours in variantes
                )
            if pool is None:
                issues = [_jouer(t) for t in taches]
            else:
                issues = pool.map(_jouer, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
            for q in range(0, len(issues), len(variantes)):
                base, decisions, dernier_tour = issues[q]
                bases.append(float(base))
                fins.append(dernier_tour)
                for k, n in enumerate(decisions):
                    comptes[k].append(float(n))
                for k in range(1, len(variantes)):
                    pertes[k - 1].append(float(base - issues[q + k][0]))
            joues += pas
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    def fiche(k: int) -> dict[str, Any]:
        vals = pertes[k]
        return {
            "perte_arbres": _mesure(vals),
            "parties_changees_pct": round(100.0 * sum(1 for v in vals if v != 0.0) / len(vals), 1),
        }

    par_type: dict[str, Any] = {}
    for k, t in enumerate(TYPES):
        n_moy = sum(comptes[k]) / len(comptes[k])
        perte = sum(pertes[k]) / len(pertes[k])
        par_type[t] = {
            "libelle": LIBELLES[t],
            "decisions_par_partie": round(n_moy, 1),
            **fiche(k),
            "perte_par_decision_arbres": round(perte / n_moy, 3) if n_moy > 0.0 else None,
        }
    # Une partie finie avant le tour visé n'y perd rien, par construction : la perte d'un tour se
    # lit parmi les parties qui l'atteignent (la moyenne sur tous les blocs est gardée à côté).
    par_tour: dict[str, Any] = {}
    for k, tour in enumerate(TOURS):
        atteint = [v for v, fin in zip(pertes[len(TYPES) + k], fins, strict=True) if fin >= tour]
        par_tour[str(tour)] = {
            **fiche(len(TYPES) + k),
            "parties_qui_atteignent_ce_tour_pct": round(100.0 * len(atteint) / len(fins), 1),
            "perte_si_atteint_arbres": _mesure(atteint) if atteint else None,
        }
    return {
        "schema": SCHEMA,
        "question": question,
        "bot": bot,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "plan": {
            "blocs": joues,
            "blocs_demandes": n_blocs,
            "arret": arret,
            "parties_par_bloc": len(variantes),
            "tailles_de_table": [pl[0].n_players for pl in pools],
            "difficultes": list(diffs),
        },
        "score_de_base_arbres": _mesure(bases),
        "par_type": par_type,
        "par_tour": par_tour,
        "tout_au_hasard": fiche(len(variantes) - 2),
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": joues * len(variantes),
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def _txt(m: dict[str, Any]) -> str:
    """Une perte s'écrit sans signe : 14.05 arbres perdus. Un nombre négatif est un gain."""
    v, (bas, haut) = m["valeur"], m["ic95"]
    return f"{v:.2f}" if bas is None else f"{v:.2f} [{bas:.2f} ; {haut:.2f}]"


def render_enjeux(result: dict[str, Any]) -> str:
    """Constat texte : une ligne par type de décision, puis une ligne par tour."""
    plan = result["plan"]
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Enjeu des décisions, bot {result['bot']} : {plan['blocs']} blocs (une table, un tirage, {plan['parties_par_bloc']} parties)"
        + (f" — arrêté par le budget de temps avant les {plan['blocs_demandes']} blocs demandés" if plan["arret"] == "BUDGET_DE_TEMPS" else "")
    )
    lines.append("Jeu : " + ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in result["jeu"].items()))
    lines.append(
        f"Score de base : {result['score_de_base_arbres']['valeur']} arbres. Perte = arbres perdus quand toute la table "
        "joue ce type de décision au hasard, toute la partie"
    )
    lines.append("type de décision | décisions réelles par partie | perte en arbres [IC95] | parties changées % | perte par décision")
    for f in sorted(result["par_type"].values(), key=lambda f: -f["perte_arbres"]["valeur"]):
        lines.append(
            f"{f['libelle']} | {f['decisions_par_partie']} | {_txt(f['perte_arbres'])} | {f['parties_changees_pct']} | "
            + ("—" if f["perte_par_decision_arbres"] is None else f"{f['perte_par_decision_arbres']:.3f}")
        )
    lines.append(
        "Toutes les décisions d'un seul tour au hasard, parmi les parties qui atteignent ce tour (leur part) : "
        + ", ".join(
            f"T{tour} —" if f["perte_si_atteint_arbres"] is None
            else f"T{tour} {f['perte_si_atteint_arbres']['valeur']:.1f} ({f['parties_qui_atteignent_ce_tour_pct']:.0f} %)"
            for tour, f in result["par_tour"].items()
        )
    )
    lines.append(f"Tout au hasard, toute la partie : {_txt(result['tout_au_hasard']['perte_arbres'])} arbres")
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s")
    return "\n".join(lines)


__all__ = ["LIBELLES", "SCHEMA", "TYPES", "Perturbe", "enjeux_des_decisions", "render_enjeux"]
