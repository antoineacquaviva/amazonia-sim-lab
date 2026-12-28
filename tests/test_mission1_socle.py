"""Tests de non-régression du Lot 1.A : profilage v1.0-rc, séparation arrêt/T7 et motif d'Enracinement."""

from __future__ import annotations

import pytest

from bots import make_agent
from campaigns.labo import parse_overrides
from campaigns.metrics_s3 import extract_game_sample
from engine import (
    ALL_197_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    RULESET_PROFILE_RC,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    glisser_reve,
    play_game,
)
from engine.core import _dernier_enracinement


def test_ruleset_profile_defaut_et_validation() -> None:
    cfg = GameConfig(peuples=("M", "R", "O"))
    assert cfg.ruleset_profile == RULESET_PROFILE_RC
    assert GameConfig(peuples=("M", "R", "O"), ruleset_profile=RULESET_PROFILE_CANDIDAT).ruleset_profile == "v1_0_candidat"
    with pytest.raises(ValueError):
        GameConfig(peuples=("M", "R", "O"), ruleset_profile="inconnu")  # type: ignore[arg-type]
    assert parse_overrides(["ruleset_profile=v1_0_candidat"]) == (("ruleset_profile", "v1_0_candidat"),)
    assert parse_overrides(['ruleset_profile="v1_0_rc"']) == (("ruleset_profile", "v1_0_rc"),)
    with pytest.raises(ValueError):
        parse_overrides(["ruleset_profile=v9"])


def test_separation_stricte_arret_officiel_et_prolongation_t7_n6_mrohei() -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.key == "N6-MROHEI")
    samples = {}
    for cont in (False, True):
        st = GameState(
            GameConfig(
                peuples=circle.peuples,
                difficulty="NORMAL",
                continue_after_triomphe=cont,
            )
        )
        play_game(st, GameScenario.generate(500007), make_agent("B3_ATTENTIF", bot_seed=700007))
        samples[cont] = extract_game_sample(
            st, circle.circle_id, 0, scenario_seed=500007, bot_seed=700007
        )

    off_only = samples[False]
    prolonged = samples[True]

    # Tous les champs officiels doivent être strictement identiques entre cont=False et cont=True
    official_fields = (
        "official_outcome",
        "official_tour_fin",
        "official_score_final",
        "official_arbres_debout",
        "official_souches",
        "official_ratio_score",
        "potential_repousse_score_at_triomphe",
        "ray_trees_official",
        "bga_pauses",
        "bga_pauses_by_step",
        "bga_assaut_pauses",
        "bga_assaut_invalid_pauses",
        "phys_ops",
        "phys_ops_by_step",
        "tiles_built",
        "builds_by_turn",
        "tile_built_turn",
        "tile_rooted_turn",
        "tile_rooted_reason",
        "tile_activations",
        "tile_bag_entries",
        "tile_demount_count",
        "tile_first_invest_turn",
        "tile_invest_pawns_total",
        "bga_pauses_by_tile",
        "draws_patron",
        "draws_infiltre",
        "draws_mini_tuile",
        "draws_machine",
        "anaconda_captive_turns",
        "machine_fates",
        "palet_ledger",
        "wave_tile_collisions",
        "wave_evicted_pawns",
        "wave_tambour_evictions",
        "orphan_build_pawns",
        "w2_revision_rounds",
        "w2_revised_moves",
        "automatic_roots",
        "preplanned_moves",
        "fallback_moves",
        "early_dice",
        "accalmie_counts",
        "clauses",
        "is_triomphe",
        "strict_trees_saved_pct",
        "official_turns",
        "bga_pauses_per_turn",
        "phys_ops_per_turn",
        "tambour_used_count",
        "turn_snapshots",
        "official_exhausted_sanctuaries",
    )
    for field_name in official_fields:
        assert getattr(off_only, field_name) == getattr(prolonged, field_name), (
            f"Fuite sur le champ officiel {field_name}: "
            f"{getattr(off_only, field_name)!r} != {getattr(prolonged, field_name)!r}"
        )

    assert off_only.official_tour_fin == 6
    assert off_only.official_score_final == 44
    assert off_only.phys_ops == 382
    assert off_only.tiles_built == 9
    assert "#06" not in dict(off_only.tile_built_turn)
    assert off_only.t7_projection is None

    proj = prolonged.t7_projection
    assert proj is not None
    assert proj.score_final == 40
    assert proj.phys_ops == 453
    assert proj.tiles_built == 10
    assert "#06" in dict(proj.tile_built_turn)

    # Le Rêve #23 sorti par Glissement conserve son motif 'glissement'
    reasons = dict(off_only.tile_rooted_reason)
    assert reasons.get("#23") == "glissement"


def test_motif_enracinement_glissement_non_ecrase() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O", "H", "E", "I"), difficulty="NORMAL"))
    st.tour = 3
    ts23 = st.tiles["#23"]
    ts23.status = STATUS_ACTIF
    ts23.reve_col = 1
    assert glisser_reve(st, "#23") is True
    assert ts23.status == STATUS_EN_REPOUSSE
    assert st.metrics.tile_rooted_turn["#23"] == 3
    assert st.metrics.tile_rooted_reason["#23"] == "glissement"

    # Un appel ultérieur (ou le Dernier Enracinement) ne doit jamais écraser le motif ni le tour
    st.tour = 7
    st.record_tile_rooted("#23", reason="dernier")
    _dernier_enracinement(st, une_tuile_par_gouverneur=False)
    assert st.metrics.tile_rooted_turn["#23"] == 3
    assert st.metrics.tile_rooted_reason["#23"] == "glissement"
