"""Instruments de diagnostic externes (Phase 0 C2), inactifs par défaut et agnostiques aux bots."""

from __future__ import annotations

from typing import TYPE_CHECKING

from instruments.dramaturgie import (
    TENSION_MILESTONES,
    instrument_single_game,
    render_dramaturgie_markdown,
    run_dramaturgie_analysis,
)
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

if TYPE_CHECKING:
    from instruments.charge_table import (
        CLAUSE_STATIC_AUDIT,
        CONTINUOUS_MODES,
        ChargeTableObserver,
        aggregate_charge_records,
        audit_clause_keys_static,
        measure_game_charge,
        render_charge_table_markdown,
        run_charge_table_analysis,
    )

_LAZY_CHARGE_TABLE: frozenset[str] = frozenset(
    (
        "CLAUSE_STATIC_AUDIT",
        "CONTINUOUS_MODES",
        "ChargeTableObserver",
        "aggregate_charge_records",
        "audit_clause_keys_static",
        "measure_game_charge",
        "render_charge_table_markdown",
        "run_charge_table_analysis",
    )
)


def __getattr__(name: str) -> object:
    if name in _LAZY_CHARGE_TABLE:
        from instruments import charge_table

        return getattr(charge_table, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = (
    "CLAUSE_STATIC_AUDIT",
    "CONTINUOUS_MODES",
    "STOP_FAMILIES",
    "TENSION_MILESTONES",
    "ChargeTableObserver",
    "aggregate_charge_records",
    "audit_clause_keys_static",
    "compare_rescaled_difficulty",
    "compute_ablation_report",
    "instrument_single_game",
    "measure_game_charge",
    "probe_game_decision_stakes",
    "render_ablation_markdown",
    "render_charge_table_markdown",
    "render_decision_stakes_markdown",
    "render_dramaturgie_markdown",
    "render_equilibre_markdown",
    "run_ablation_registry",
    "run_charge_table_analysis",
    "run_decision_stakes_probe",
    "run_dramaturgie_analysis",
    "run_equilibre_rescaled",
)
