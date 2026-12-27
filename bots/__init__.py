"""Agents simulés étanches v1.0-rc5 (100 % stdlib PyPy/CPython, zéro code par tuile)."""

from __future__ import annotations

from bots import panel as _panel
from bots.agents import (
    AttentiveCoreAgent,
    FamilyRandomAgent,
    HeuristicParameterizedAgent,
    MyopicCoreAgent,
    OccasionalCoreAgent,
    UniformRandomAgent,
    compute_wave2_confirm_assignments,
)
from bots.beliefs import (
    brier_score,
    deduce_unseen_pieces,
    predict_machine_column_probs,
    sample_belief_worlds,
)
from bots.famille3 import FAMILLE3_KINDS, RolloutAgent, make_famille3_agent
from bots.panel import (
    MixedTeamAgent,
    PhaseSplitAgent,
    make_cross_play_team,
    make_leader_team,
    make_shapley_coalition_team,
    make_weak_link_team,
)
from bots.search import SearchReferenceAgent
from bots.valuation import (
    DEFAULT_WEIGHTS,
    ObjectiveMode,
    ValueWeights,
    evaluate_state,
)
from engine.core import Agent
from engine.state import GameConfig, GameState


class _Profils(tuple[str, ...]):
    """Le panel historique, plus les profils de la 3e famille reconnus à l'appartenance.

    L'itération, l'ordre et la longueur restent ceux du panel historique (`bots/panel.py`) : les
    parties témoins (`campaigns/temoins.py`) jouent une table par profil énuméré et leur référence
    (`tests/temoins_rc5.json`) est gelée. Seul `in` reconnaît aussi `FAMILLE3_KINDS`, ce qui suffit
    aux instruments du labo (`choices=AGENT_KINDS`, `kind not in AGENT_KINDS`).
    """

    __slots__ = ()

    def __contains__(self, kind: object) -> bool:
        return tuple.__contains__(self, kind) or kind in FAMILLE3_KINDS


AGENT_KINDS: tuple[str, ...] = _Profils(_panel.AGENT_KINDS)


def make_agent(
    kind: str,
    *,
    bot_seed: int = 0,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    target_ratio: float = 0.65,
    weights: ValueWeights = DEFAULT_WEIGHTS,
) -> Agent:
    """Instancie un agent par son nom canonique : panel historique ou 3e famille (sans barème)."""
    if kind in FAMILLE3_KINDS:
        return make_famille3_agent(kind, bot_seed=bot_seed, objective=objective, target_ratio=target_ratio)
    return _panel.make_agent(
        kind, bot_seed=bot_seed, objective=objective, target_ratio=target_ratio, weights=weights
    )


def make_game_setup(
    circle_peuples: tuple[str, ...],
    difficulty: str = "NORMAL",
    kind: str = "B3_ATTENTIF",
    *,
    bot_seed: int = 0,
    neutralized_tiles: frozenset[str] = frozenset(),
    continue_after_triomphe: bool = False,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    target_ratio: float = 0.65,
) -> tuple[GameState, Agent]:
    """Crée (GameState, Agent) : panel historique ou 3e famille."""
    if kind in FAMILLE3_KINDS:
        cfg = GameConfig(
            peuples=circle_peuples,
            difficulty=difficulty,
            neutralized_tiles=neutralized_tiles,
            continue_after_triomphe=continue_after_triomphe,
        )
        return (
            GameState(cfg),
            make_agent(kind, bot_seed=bot_seed, objective=objective, target_ratio=target_ratio),
        )
    return _panel.make_game_setup(
        circle_peuples,
        difficulty,
        kind,
        bot_seed=bot_seed,
        neutralized_tiles=neutralized_tiles,
        continue_after_triomphe=continue_after_triomphe,
        objective=objective,
        target_ratio=target_ratio,
    )


__all__ = (
    "AGENT_KINDS",
    "DEFAULT_WEIGHTS",
    "FAMILLE3_KINDS",
    "AttentiveCoreAgent",
    "FamilyRandomAgent",
    "HeuristicParameterizedAgent",
    "MixedTeamAgent",
    "MyopicCoreAgent",
    "ObjectiveMode",
    "OccasionalCoreAgent",
    "PhaseSplitAgent",
    "RolloutAgent",
    "SearchReferenceAgent",
    "UniformRandomAgent",
    "ValueWeights",
    "brier_score",
    "compute_wave2_confirm_assignments",
    "deduce_unseen_pieces",
    "evaluate_state",
    "make_agent",
    "make_cross_play_team",
    "make_famille3_agent",
    "make_game_setup",
    "make_leader_team",
    "make_shapley_coalition_team",
    "make_weak_link_team",
    "predict_machine_column_probs",
    "sample_belief_worlds",
)
