"""Tests unitaires et d'intégration de l'étude d'Agentivité & de Palette Stratégique (v7.0)."""

from __future__ import annotations

import json
from pathlib import Path

import engine.effects  # noqa: F401
from bots.b2_economy import load_economie_catalog_from_sources
from bots.human_eval import load_human_traces_jsonl
from campaigns.reporting import (
    build_executive_digest,
    format_campaign_quote_5_lines,
    generate_balancing_alerts,
    render_campaign_markdown_report,
)
from campaigns.strategic_agency import (
    ALL_7_COMPASS_IDS,
    PASSIVE_COMPASS_ID,
    AgencyStudyConfig,
    PaletteAccumulator,
    extract_remarkable_agency_twins_jsonl,
    parse_agency_study_config,
    play_twin_game_with_focal_compass,
    run_seat_agency_twin_cluster,
    summarize_agency_study_from_rows,
)
from campaigns.worker_main import _execute_manifest_unit, resolve_manifest_plan
from engine.state import PROFIL_A_V7, GameConfig, GameState

ROOT = Path(__file__).resolve().parent.parent


def test_economie_catalog_docker_spec_bundle_fallback_parity(tmp_path: Path) -> None:
    """Vérifie que le repli Docker (`spec_bundle_v6_0.json` sans `contracts/`) produit le même graphe `economie_bot`."""
    from_canon = load_economie_catalog_from_sources(
        v7_canon_path=ROOT / "contracts" / "tiles_canon_v7_0.json",
        spec_bundle_path=ROOT / "data" / "spec_bundle_v6_0.json",
    )
    missing_canon = tmp_path / "absent_tiles_canon_v7_0.json"
    from_bundle = load_economie_catalog_from_sources(
        v7_canon_path=missing_canon,
        spec_bundle_path=ROOT / "data" / "spec_bundle_v6_0.json",
    )
    assert len(from_canon) == 30
    assert from_bundle == from_canon


def test_palette_accumulator_zero_side_effect_and_rich_metrics() -> None:
    """Le Scanner de Palette dans l'Instant n'altère aucun octet de l'état de jeu (`delta == 0`)."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("H", "E", "M", "O"),
        reglette_profile=PROFIL_A_V7,
        exp_seed=20261130,
        rep_id=7,
    )
    st_plain = GameState(cfg)
    go_plain = play_twin_game_with_focal_compass(
        st_plain, focal_seat=0, compass_id="TEMOIN", on_decision=None
    )

    acc = PaletteAccumulator(
        observed_seats=frozenset({0, 1, 2, 3}),
        viability_band_centitrees=35.0,
        rollout_checks_per_game=1,
        rollouts_per_branch=2,
    )
    st_obs = GameState(cfg)
    go_obs = play_twin_game_with_focal_compass(
        st_obs, focal_seat=0, compass_id="TEMOIN", on_decision=acc
    )

    assert st_plain.raw_used_bytes() == st_obs.raw_used_bytes()
    assert go_plain == go_obs

    compact = acc.to_compact_dict()
    glob = compact["global"]
    assert glob["n_decisions"] >= 20
    assert glob["sum_viable_families"] >= glob["n_decisions"]
    assert glob["n_rollout_checks"] == 1
    assert set(compact["by_peuple"].keys()) == {"H", "E", "M", "O"}


def test_twin_cluster_determinism_and_compass_differentiation() -> None:
    """Sur mêmes dés et alliés constants, les 7 boussoles sont reproductibles et déforment réellement la partie."""
    ag_cfg = AgencyStudyConfig(
        enabled=True,
        focus_peuples=("M", "H", "E", "O"),
        compasses=ALL_7_COMPASS_IDS,
        include_passive_baseline=True,
        viability_drop_tol=0.03,
        palette_rollout_checks_per_game=0,
    )
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "H", "E", "O"),
        reglette_profile=PROFIL_A_V7,
        exp_seed=20261130,
        rep_id=11,
    )

    cl_a = run_seat_agency_twin_cluster(cfg, focal_seat=1, agency_cfg=ag_cfg)
    cl_b = run_seat_agency_twin_cluster(cfg, focal_seat=1, agency_cfg=ag_cfg)

    assert cl_a["best_ratio"] == cl_b["best_ratio"]
    assert cl_a["n_viable_compasses"] == cl_b["n_viable_compasses"]
    assert cl_a["viable_compass_ids"] == cl_b["viable_compass_ids"]
    assert 1 <= cl_a["n_viable_compasses"] <= 7
    assert cl_a["passive_outcome"] is not None
    assert set(cl_a["outcomes"].keys()) == set(ALL_7_COMPASS_IDS)

    # Sur un mini-lot de 3 graines, au moins 2 boussoles produisent une empreinte matérielle ou défensive distincte
    total_tvd = 0.0
    total_jacc = 0.0
    for rep in (11, 12, 13):
        c_rep = GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "H", "E", "O"),
            reglette_profile=PROFIL_A_V7,
            exp_seed=20261130,
            rep_id=rep,
        )
        res = run_seat_agency_twin_cluster(c_rep, focal_seat=1, agency_cfg=ag_cfg)
        total_tvd += float(res["max_defense_tvd"])
        total_jacc += float(res["mean_motor_jaccard"])
    assert total_tvd > 0.05 or total_jacc > 0.05


def test_agency_manifest_worker_synthesis_report_and_traces(tmp_path: Path) -> None:
    """Valide de bout en bout le flux : manifeste -> devis -> worker -> synthèse -> digest < 35 Ko -> rapport -> traces."""
    manifest = {
        "schema_version": "7.0",
        "campaign_name": "test_agency_e2e",
        "description": "Test bout-en-bout du module Agentivité & Palette v7.0",
        "campaign_kind": "AGENCY",
        "mode": 4,
        "seed": 20261130,
        "player_counts": [3],
        "base_instance": {"peuples_cercle": ["M", "H", "E"]},
        "games_per_configuration": 2,
        "bots": ["B2"],
        "agency_study": {
            "enabled": True,
            "focus_peuples": ["M", "H"],
            "compasses": "ALL_7",
            "include_passive_baseline": True,
            "palette_rollout_checks_per_game": 1,
            "palette_rollouts_per_branch": 1,
            "max_seats_per_rep": 1,
        },
        "extract_remarkable_traces": {"enabled": True, "max_games": 2},
    }
    parsed = parse_agency_study_config(manifest["agency_study"])
    assert parsed.enabled is True
    assert parsed.focus_peuples == ("M", "H")

    plan = resolve_manifest_plan(manifest)
    quote = format_campaign_quote_5_lines(manifest, plan, backend="local", workers=2)
    assert "Agentivité & Palette (7 boussoles)" in quote
    assert "jumelles" in quote

    rows = [_execute_manifest_unit(u) for u in plan["units"]]
    assert all("agency_study_json" in r for r in rows)

    ag_summary = summarize_agency_study_from_rows(rows)
    assert ag_summary is not None
    assert ag_summary["global_agency"]["n_seat_clusters"] == 2
    assert PASSIVE_COMPASS_ID in ag_summary["compass_profiles"]
    assert ag_summary["global_palette"]["n_decisions"] > 0

    digest = {
        "campaign": "test_agency_e2e",
        "generated_at_utc": "2026-11-30T11:00:00Z",
        "plan": {"mode": 4, "player_counts": [3], "bots": ["B2"], "table_selection": "DEFAULT"},
        "totals": {
            "total_games": 2,
            "mean_ratio_arbres": 0.80,
            "cvar20_ratio": 0.72,
            "pct_tour_8": 50.0,
            "pct_reve_rang_1": 25.0,
            "pct_reveil_gardiens": 25.0,
        },
        "strategic_agency": ag_summary,
    }
    alerts = generate_balancing_alerts(digest)
    digest["alerts"] = alerts
    exec_d = build_executive_digest(digest, max_bytes=34_000)
    exec_bytes = len(json.dumps(exec_d, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    assert exec_bytes < 34_000
    assert "strategic_agency" in exec_d or "strategic_agency_summary" in exec_d

    exec_compact = build_executive_digest({**digest, "padding_blob": "x" * 20_000}, max_bytes=12_000)
    compact_bytes = len(
        json.dumps(exec_compact, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    )
    assert compact_bytes <= 12_000
    assert "strategic_agency_summary" in exec_compact

    md_report = render_campaign_markdown_report(digest)
    assert "Étude d'Agentivité & de Palette Stratégique par Joueur" in md_report
    assert "Matrice d'empreinte des Boussoles Stratégiques" in md_report

    # Vérification de l'export JSONL `human_trace_1.0` des paires jumelles
    trace_file = tmp_path / "traces_twins.jsonl"
    tr_meta = extract_remarkable_agency_twins_jsonl(
        ag_summary["remarkable_twin_bookmarks"],
        output_path=trace_file,
        campaign_name="test_agency_e2e",
        max_pairs=1,
    )
    assert tr_meta["n_games"] == 2
    loaded = load_human_traces_jsonl(trace_file)
    assert len(loaded) == tr_meta["n_decisions"] > 0
