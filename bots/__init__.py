"""Agents simulés étanches v1.0-rc5 (100 % stdlib PyPy/CPython, zéro code par tuile)."""

from __future__ import annotations

from bots.agents import (
    AttentiveCoreAgent,
    FamilyRandomAgent,
    HeuristicParameterizedAgent,
    MyopicCoreAgent,
    OccasionalCoreAgent,
    UniformRandomAgent,
    compute_wave2_confirm_assignments,
)
from bots.automates import AUTOMATE_KINDS, make_automate_agent
from bots.beliefs import (
    brier_score,
    deduce_unseen_pieces,
    predict_machine_column_probs,
    sample_belief_worlds,
)
from bots.famille3 import FAMILLE3_KINDS, RolloutAgent, make_famille3_agent
from bots.panel import (
    AGENT_KINDS,
    MixedTeamAgent,
    PhaseSplitAgent,
    make_agent,
    make_cross_play_team,
    make_game_setup,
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

__all__ = (
    "AGENT_KINDS",
    "AUTOMATE_KINDS",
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
    "make_automate_agent",
    "make_cross_play_team",
    "make_famille3_agent",
    "make_game_setup",
    "make_leader_team",
    "make_shapley_coalition_team",
    "make_weak_link_team",
    "predict_machine_column_probs",
    "sample_belief_worlds",
)
