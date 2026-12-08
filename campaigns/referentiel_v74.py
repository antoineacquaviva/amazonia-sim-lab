"""Pont de compatibilité `referentiel_v74` vers le Référentiel d'Évaluation V8.0 (`campaigns/referentiel_v80.py`)."""

from __future__ import annotations

from typing import Any

from campaigns.referentiel_v80 import (
    AXE_LABELS_V80_FR as INTENTION_LABELS_FR,
)
from campaigns.referentiel_v80 import (
    ReferentielV80Config,
    run_referentiel_v80_unit_pass,
    summarize_referentiel_v80_from_db_rows,
)
from campaigns.referentiel_v80 import (
    compact_referentiel_v80_for_executive_digest as compact_referentiel_v74_for_executive_digest,
)
from campaigns.referentiel_v80 import (
    estimate_referentiel_v80_extra_games_for_unit as estimate_referentiel_extra_games_for_unit,
)
from campaigns.referentiel_v80 import (
    parse_referentiel_v80_config as parse_referentiel_v74_config,
)
from campaigns.referentiel_v80 import (
    render_referentiel_v80_markdown_sections as render_referentiel_v74_markdown_sections,
)

__all__ = (
    "INTENTION_LABELS_FR",
    "ReferentielV74Config",
    "compact_referentiel_v74_for_executive_digest",
    "estimate_referentiel_extra_games_for_unit",
    "parse_referentiel_v74_config",
    "render_referentiel_v74_markdown_sections",
    "run_referentiel_v74_unit_pass",
    "summarize_referentiel_v74_from_db_rows",
)

ReferentielV74Config = ReferentielV80Config


def run_referentiel_v74_unit_pass(
    *,
    peuples: tuple[str, ...],
    mode: int = 4,
    tile_profiles: tuple[tuple[str, str], ...] = (),
    exp_seed: int = 20260800,
    rep_start: int = 0,
    n_games: int = 4,
    assise_key: str = "",
    ref_cfg: ReferentielV80Config,
    profil_piste: str = "P5_12233",
    rules_preset: str = "V8_0",
    **_legacy_kwargs: Any,
) -> dict[str, Any]:
    return run_referentiel_v80_unit_pass(
        peuples=peuples,
        mode=mode,
        tile_profiles=tile_profiles,
        exp_seed=exp_seed,
        rep_start=rep_start,
        n_games=n_games,
        assise_key=assise_key,
        ref_cfg=ref_cfg,
        profil_piste=profil_piste,
        rules_preset=rules_preset,
        v8_overrides=_legacy_kwargs,
    )


def summarize_referentiel_v74_from_db_rows(
    rows: list[dict[str, Any]], **_kwargs: Any
) -> dict[str, Any]:
    return summarize_referentiel_v80_from_db_rows(rows)
