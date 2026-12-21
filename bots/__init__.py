"""Agents simulés étanches v1.0-rc1 S1/S2 (100 % stdlib PyPy/CPython, zéro code par tuile)."""

from __future__ import annotations

from bots.agents import (
    AttentiveCoreAgent,
    DoctrineCoreAgent,
    ExpertRolloutCoreAgent,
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
from bots.search import ProphetBenchmarkAgent, SearchReferenceAgent
from bots.valuation import (
    DEFAULT_WEIGHTS,
    ObjectiveMode,
    ValueWeights,
    evaluate_post_turn_state,
    evaluate_state,
)

__all__ = (
    "AGENT_KINDS",
    "DEFAULT_WEIGHTS",
    "AttentiveCoreAgent",
    "DoctrineCoreAgent",
    "ExpertRolloutCoreAgent",
    "FamilyRandomAgent",
    "HeuristicParameterizedAgent",
    "MixedTeamAgent",
    "MyopicCoreAgent",
    "ObjectiveMode",
    "OccasionalCoreAgent",
    "PhaseSplitAgent",
    "ProphetBenchmarkAgent",
    "SearchReferenceAgent",
    "UniformRandomAgent",
    "ValueWeights",
    "brier_score",
    "compute_wave2_confirm_assignments",
    "deduce_unseen_pieces",
    "evaluate_post_turn_state",
    "evaluate_state",
    "make_agent",
    "make_cross_play_team",
    "make_game_setup",
    "make_leader_team",
    "make_shapley_coalition_team",
    "make_weak_link_team",
    "predict_machine_column_probs",
    "sample_belief_worlds",
)
