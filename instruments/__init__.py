"""Instruments de diagnostic externes (Phase 0 C2), inactifs par défaut et agnostiques aux bots."""

from __future__ import annotations

from instruments.equilibre import (
    compare_rescaled_difficulty,
    render_equilibre_markdown,
    run_equilibre_rescaled,
)
from instruments.poids_interet import (
    STOP_FAMILIES,
    compute_ablation_report,
    probe_game_decision_stakes,
    render_ablation_markdown,
    render_decision_stakes_markdown,
    run_ablation_registry,
    run_decision_stakes_probe,
)

__all__ = (
    "STOP_FAMILIES",
    "compare_rescaled_difficulty",
    "compute_ablation_report",
    "probe_game_decision_stakes",
    "render_ablation_markdown",
    "render_decision_stakes_markdown",
    "render_equilibre_markdown",
    "run_ablation_registry",
    "run_decision_stakes_probe",
    "run_equilibre_rescaled",
)
