"""Tests des extensions v6.5 pour la grande campagne d'audit et d'équilibrage (Option C1)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import engine.effects  # noqa: F401
from bots.heuristic_engine import play_game_b2
from campaigns.designs import (
    ALL_V6_5_FORK_FAMILIES,
    V6_5_ATOMIC_FORK_FAMILIES,
    run_v6_5_causal_forks_on_config,
)
from campaigns.modular_analytics import (
    build_v64_forks_summary,
    build_v65_diagnostics_block,
)
from campaigns.ockham_and_traces import (
    REMARKABLE_CATEGORIES,
    RemarkableBookmarkTracker,
    V64DecisionAuditRecorder,
    extract_remarkable_traces_jsonl,
    load_human_traces_jsonl,
    select_top_remarkable_bookmarks,
    summarize_v64_ockham_audit,
)
from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.v65_comparison import (
    build_v65_vs_v64_comparison,
    load_v64_reference_bundle,
    render_v65_vs_v64_markdown_sections,
)
from campaigns.worker_main import _execute_manifest_unit, resolve_manifest_plan
from engine.state import GameConfig, GameState
from engine.telemetry import TelemetryTracker

ROOT = Path(__file__).resolve().parent.parent


def test_v65_manifest_integrity_and_quotas() -> None:
    manifest_path = ROOT / "campaigns" / "manifests" / "audit_equilibrage_v6_5.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert data["schema_version"] == "6.5"
    assert data["manifest_type"] == "campaign_suite"
    assert data["seed"] == 20261128
    spot = data["spot_resilience"]
    assert spot["machine_type"] == "n2-highcpu-16"
    assert int(spot["max_parallelism"]) <= 6
    assert int(spot["workers"]) * int(spot["max_parallelism"]) <= 96

    stages = data["stages"]
    assert len(stages) == 5
    stage5 = stages[4]
    assert stage5["micro_forks"] is True
    assert tuple(stage5["fork_families"]) == ALL_V6_5_FORK_FAMILIES
    assert int(stages[0]["extract_remarkable_traces"]["max_games"]) >= 16


def test_v65_atomic_causal_micro_forks_trigger_and_determinism() -> None:
    """Vérifie que les 6 nouvelles familles v6.5 déclenchent des ancres CRN déterministes."""
    cfg0 = GameConfig(
        n_players=6,
        peuples=("H", "M", "E", "O", "I", "R"),
        mode=4,
        exp_seed=20261128,
        rep_id=0,
    )
    res_a = run_v6_5_causal_forks_on_config(
        cfg0,
        n_selection_rollouts=1,
        n_eval_rollouts=1,
        fork_families=V6_5_ATOMIC_FORK_FAMILIES,
    )
    res_b = run_v6_5_causal_forks_on_config(
        cfg0,
        n_selection_rollouts=1,
        n_eval_rollouts=1,
        fork_families=V6_5_ATOMIC_FORK_FAMILIES,
    )
    assert res_a == res_b

    counts: dict[str, int] = {
        "derriere": 0,
        "sabotage": 0,
        "oiseau_de": 0,
        "perch_orient": 0,
        "perch_none": 0,
        "bug_devant": 0,
        "duel_pose": 0,
        "reve1": 0,
        "sommeil_marche": 0,
    }
    for rep in (0, 2):
        cfg = GameConfig(
            n_players=6,
            peuples=("H", "M", "E", "O", "I", "R"),
            mode=4,
            exp_seed=20261128,
            rep_id=rep,
        )
        cf = (
            res_a
            if rep == 0
            else run_v6_5_causal_forks_on_config(
                cfg,
                n_selection_rollouts=1,
                n_eval_rollouts=1,
                fork_families=V6_5_ATOMIC_FORK_FAMILIES,
            )
        )
        counts["derriere"] += int(cf.has_v65_parade_derriere_charge_fork)
        counts["sabotage"] += int(cf.has_v65_sabotage_fork)
        counts["oiseau_de"] += int(cf.has_v65_oiseau_de_fork)
        counts["perch_orient"] += int(cf.has_v65_oiseau_perchoir_orient_fork)
        counts["perch_none"] += int(cf.has_v65_oiseau_perchoir_vs_none_fork)
        counts["bug_devant"] += int(cf.has_v65_bug_devant_fork)
        counts["duel_pose"] += int(cf.has_v65_duel_pose_fork)
        counts["reve1"] += int(cf.has_v65_reve_rang1_fork)
        counts["sommeil_marche"] += int(cf.has_v65_sommeil_marche_fork)

    assert counts["oiseau_de"] > 0
    assert counts["perch_none"] > 0
    assert counts["duel_pose"] > 0
    assert sum(counts.values()) >= 4


def test_v65_ockham_new_oiseau_dilemmas_and_new_trace_categories(tmp_path: Path) -> None:
    """Vérifie les nouveaux dilemmes Oiseau Ockham et les nouvelles catégories de replays v6.5."""
    for cat in (
        "v65_curupira_rank1",
        "v65_duel_lock_enter_leave",
        "v65_tapir_bourbier",
        "v65_ratissage_rush",
        "v65_void_strikes_p1",
    ):
        assert cat in REMARKABLE_CATEGORIES

    rec = V64DecisionAuditRecorder()
    tracker = RemarkableBookmarkTracker()
    for rep in range(10):
        cfg = GameConfig(
            n_players=6,
            peuples=("H", "M", "E", "O", "I", "R"),
            mode=4,
            exp_seed=20261128,
            rep_id=rep,
        )
        trk = TelemetryTracker()
        st = GameState(cfg)
        res = play_game_b2(st, telemetry=trk, on_decision=rec)
        tracker.observe(
            cfg=cfg,
            res=res,
            bot="B2",
            variant_id="BASE",
            chassis_id=0,
            cascade_max=int(trk.summary().cascade_sweeps),
            assise_key="N6-HMEOIR",
            telemetry=trk,
        )

    summary = summarize_v64_ockham_audit(rec.to_compact_dict(), min_samples=1)
    internal = summary["v64_internal_dilemmas"]
    assert "oiseau_de_min_vs_max" in internal
    assert internal["oiseau_de_min_vs_max"]["n_decisions"] > 0
    assert "oiseau_perchoir_1_1" in internal
    assert internal["oiseau_perchoir_1_1"]["n_decisions"] > 0

    bms = select_top_remarkable_bookmarks(tracker.to_json_list(), max_games=20)
    cats = {b.category for b in bms}
    assert len(cats & {"v65_curupira_rank1", "v65_duel_lock_enter_leave", "v65_ratissage_rush", "v65_void_strikes_p1"}) >= 2

    out_jsonl = tmp_path / "traces_v65_test.jsonl"
    meta = extract_remarkable_traces_jsonl(bms[:4], output_path=out_jsonl, campaign_name="test_v65")
    assert meta["n_games"] == min(4, len(bms))
    loaded = load_human_traces_jsonl(out_jsonl)
    assert len(loaded) == meta["n_decisions"]
    assert len({r.game_id for r in loaded}) == meta["n_games"]


def test_v65_worker_unit_diagnostics_forks_and_v64_comparison() -> None:
    """Vérifie le pipeline complet worker -> v65_diagnostics -> v64_forks -> v65_vs_v64_comparison."""
    mini_manifest: dict[str, Any] = {
        "schema_version": "6.5",
        "campaign_name": "smoke_v6_5_unit",
        "mode": 4,
        "player_counts": [6],
        "table_selection": "BENCHMARK_ASSISES",
        "reps_per_assise": 1,
        "bots": ["B2"],
        "micro_forks": True,
        "fork_selection_rollouts": 1,
        "fork_eval_rollouts": 2,
        "fork_families": list(V6_5_ATOMIC_FORK_FAMILIES),
        "include_v64_ockham_audit": True,
        "seed": 20261128,
    }
    plan = resolve_manifest_plan(mini_manifest)
    rows = [_execute_manifest_unit(u) for u in plan["units"][:1]]
    assert rows
    assert all("sum_ratio_arbres_communs" in r for r in rows)
    assert all("comm4_bp_counts_json" in r for r in rows)
    assert all("games_with_ratissage" in r for r in rows)
    assert all("sum_void_strikes" in r for r in rows)
    assert all("sum_duel_blocks_leave" in r for r in rows)
    assert all("sum_r7_turns_at_rank1" in r for r in rows)

    v65_diag = build_v65_diagnostics_block(rows, seed=20261128)
    assert v65_diag is not None
    assert v65_diag["global"]["n_games"] > 0
    assert 0.0 <= float(v65_diag["global"]["mean_ratio_arbres_communs"]) <= 1.0
    assert v65_diag["global"]["cvar20_comm4_ratio"] is not None

    # Agrégation manuelle des colonnes de forks sur nos 4 unités
    fork_agg: dict[str, Any] = {}
    for r in rows:
        for k, v in r.items():
            if k.startswith(("fork_", "sum_delta_v_", "sum_sq_delta_v_", "sum_delta_som_", "sum_sq_delta_som_")):
                fork_agg[k] = fork_agg.get(k, 0) + v
    c64 = build_v64_forks_summary(fork_agg)
    assert any(k.startswith("v65_") for k in c64)

    # Test du comparateur v6.5 vs référence archivée v6.4 (si présente dans le dépôt)
    ref_bundle = load_v64_reference_bundle(root=ROOT)
    assert ref_bundle is not None
    fake_digest: dict[str, Any] = {
        "schema_version": "6.5",
        "campaign": "audit_equilibrage_v6_5",
        "totals": {
            "total_games": 1000,
            "mean_ratio_arbres": 0.70,
            "cvar20_ratio": 0.52,
            "pct_tour_8": 80.0,
            "pct_reve_rang_1": 15.0,
            "pct_reveil_gardiens": 5.0,
            "mean_tours": 7.5,
        },
        "telemetry": {
            "mean_fiddliness_ops": 2.40,
            "mean_physical_ops": 490.0,
            "mean_player_decisions": 215.0,
        },
        "by_bot": {
            "B0": {"n_games": 200, "mean_ratio_arbres": 0.43, "cvar20_ratio": 0.25, "pct_tour_8": 95.0, "pct_reve_rang_1": 1.0, "pct_reveil_gardiens": 0.0},
            "B2": {"n_games": 200, "mean_ratio_arbres": 0.71, "cvar20_ratio": 0.54, "pct_tour_8": 80.0, "pct_reve_rang_1": 16.0, "pct_reveil_gardiens": 4.0},
        },
        "v65_diagnostics": v65_diag,
        "forks": {"causal_v6_4": c64},
    }
    comp = build_v65_vs_v64_comparison(fake_digest, v64_bundle=ref_bundle)
    assert comp is not None
    assert "B2" in comp["by_bot"]
    fake_digest["v65_vs_v64_comparison"] = comp

    md_lines = render_v65_vs_v64_markdown_sections(fake_digest)
    assert any("10. Mise en regard systématique" in ln for ln in md_lines)
    full_md = render_campaign_markdown_report(fake_digest)
    assert "## 10. Mise en regard systématique" in full_md

    exec_dig = build_executive_digest(fake_digest, max_bytes=34_000)
    raw_size = len(json.dumps(exec_dig, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    assert raw_size <= 34_000
