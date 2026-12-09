"""Tests dédiés aux audits Simplicité & Légèreté, Difficulté & Coupes V8.1, et aux 3 campagnes simultanées."""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

from campaigns.ai_bundle import write_ai_analysis_bundle
from campaigns.reporting import (
    build_executive_digest,
    estimate_campaign_cost_and_duration,
    render_campaign_markdown_report,
)
from campaigns.v81_difficulty_audit import (
    DIFFICULTY_LEVERS_ORDER,
    DifficultyAuditConfig,
    render_difficulty_audit_markdown_sections,
    run_difficulty_audit_unit_pass,
    summarize_difficulty_audit_from_db_rows,
)
from campaigns.v81_simplicity_audit import (
    RULE_SPECS_ORDER,
    SIMPLICITY_ABLATIONS_ORDER,
    STEP_BUCKETS_ORDER,
    SimplicityAuditConfig,
    render_simplicity_audit_markdown_sections,
    run_simplicity_audit_unit_pass,
    summarize_simplicity_audit_from_db_rows,
)
from campaigns.worker_main import resolve_manifest_plan
from run_campaign import _upsert_digest_index_entry
from scripts_cloud.publish_digest import publish_campaign_digest

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS_DIR = ROOT / "campaigns" / "manifests"


def _dummy_campaign_digest(
    campaign_name: str,
    *,
    extra: dict[str, Any],
) -> dict[str, Any]:
    return {
        "campaign": campaign_name,
        "description": f"Test unitaire {campaign_name}",
        "generated_at_utc": "2026-12-09T00:00:00Z",
        "plan": {
            "mode": 4,
            "table_selection": "ALL_394_ORIENTED_ASSISES",
            "player_counts": [3, 4, 5, 6],
            "bots": ["B2"],
            "rules_preset": "V8_1",
        },
        "execution": {
            "backend": "local",
            "tasks": 2,
            "workers": 2,
            "seed": 20261209,
            "job_wall_sec": 12.3,
        },
        "totals": {
            "total_games": 4,
            "n_shards": 2,
            "n_cells": 2,
            "n_configurations": 1,
            "mean_score_arbres": 6.2,
            "mean_ratio_arbres": 0.41,
            "cvar20_ratio": 0.12,
            "mean_tours": 7.6,
            "pct_tour_8": 75.0,
            "pct_reve_rang_1": 15.0,
            "pct_reveil_gardiens": 10.0,
            "pct_effondrement": 0.0,
        },
        "telemetry": {
            "mean_mem_debt": 0.0,
            "mean_active_laws": 0.0,
            "max_active_laws": 0,
            "mean_fiddliness_ops": 2.4,
            "mean_physical_ops": 320.0,
            "mean_player_decisions": 130.0,
            "mean_cascade_sweeps": 0.0,
        },
        "alerts": [
            {
                "level": "info",
                "code": "TEST_OK",
                "text": "Test digest structurel",
            }
        ],
        "by_bot": {},
        "by_mode": [],
        "by_n_players": [],
        "by_variant": [],
        "by_variant_x_n_players": [],
        "tile_metrics": {},
        **extra,
    }


def test_simplicity_audit_unit_summary_and_digest_budget() -> None:
    unit_full = run_simplicity_audit_unit_pass(
        mode=4,
        peuples=("M", "R", "E", "I", "H", "O"),
        exp_seed=20261211,
        rep_start=1,
        n_games=2,
        tile_profiles=(),
        assise_key="6J_MREIHO",
        simp_cfg=SimplicityAuditConfig(
            enabled=True,
            include_ablations=True,
            ablation_reps_cap=1,
            rollout_checks_per_game=2,
            rollout_det_count=1,
            gardien_reve_rollouts=0,
        ),
    )
    unit_short = run_simplicity_audit_unit_pass(
        mode=4,
        peuples=("M", "R", "H"),
        exp_seed=20261211,
        rep_start=10,
        n_games=1,
        tile_profiles=(),
        assise_key="3J_MRH",
        simp_cfg=SimplicityAuditConfig(
            enabled=True,
            include_ablations=True,
            ablation_reps_cap=1,
            rollout_checks_per_game=1,
            rollout_det_count=1,
            gardien_reve_rollouts=0,
        ),
    )

    assert unit_full["ablations"]["S05_SANS_RALLIEMENT_VIGIE"]["eligible"] is True
    assert unit_short["ablations"]["S05_SANS_RALLIEMENT_VIGIE"]["eligible"] is False
    assert unit_short["ablations"]["S11_SANS_MARCHE_ARRIERE_E"]["eligible"] is False
    assert unit_full["ergonomics"]["sum_phys_ed"] == sum(
        unit_full["ergonomics"]["step_phys_ops"][k] for k in STEP_BUCKETS_ORDER
    )

    rows = [
        {"assise_key": "6J_MREIHO", "simplicity_audit_json": json.dumps(unit_full)},
        {"assise_key": "3J_MRH", "simplicity_audit_json": json.dumps(unit_short)},
    ]
    summary = summarize_simplicity_audit_from_db_rows(rows)
    assert summary is not None
    assert [r["rule_id"] for r in summary["rules_matrix"]] == list(RULE_SPECS_ORDER)
    assert [a["ablation_id"] for a in summary["causal_ablations"]] == list(SIMPLICITY_ABLATIONS_ORDER)
    assert [s["step_id"] for s in summary["step_breakdown"]] == list(STEP_BUCKETS_ORDER)

    md_lines = render_simplicity_audit_markdown_sections(summary)
    assert any("Matrice des 18 règles" in line for line in md_lines)

    exec_d = build_executive_digest(
        _dummy_campaign_digest("test_simplicity", extra={"simplicity_audit": summary}),
        max_bytes=34000,
    )
    assert len(json.dumps(exec_d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) <= 34000
    md_full = render_campaign_markdown_report(
        _dummy_campaign_digest("test_simplicity", extra={"simplicity_audit": summary})
    )
    assert "## Audit de Simplicité & Légèreté V8.1" in md_full


def test_difficulty_audit_unit_conservation_and_digest_budget() -> None:
    unit_diff = run_difficulty_audit_unit_pass(
        mode=4,
        peuples=("M", "R", "I", "H"),
        exp_seed=20261212,
        rep_start=1,
        n_games=2,
        tile_profiles=(),
        assise_key="4J_MRIH",
        diff_cfg=DifficultyAuditConfig(
            enabled=True,
            include_skill_ladder=True,
            include_difficulty_levers=True,
            ladder_reps_cap=1,
            b3_reps_cap=1,
            lever_reps_cap=1,
            gardien_reve_rollouts=0,
        ),
    )

    summary = summarize_difficulty_audit_from_db_rows(
        [{"assise_key": "4J_MRIH", "difficulty_audit_json": json.dumps(unit_diff)}]
    )
    assert summary is not None
    cc = summary["cut_conditions"]
    tot_trees = int(cc["trees_raw_total"])
    assert sum(int(o["trees_raw_count"]) for o in cc["by_origin"]) == tot_trees
    assert sum(int(c["trees_raw_count"]) for c in cc["by_cause"]) == tot_trees
    assert [lv["lever_id"] for lv in summary["difficulty_levers"]] == list(DIFFICULTY_LEVERS_ORDER)
    assert summary["skill_ladder"]["b3_mean_pct"] is not None

    md_lines = render_difficulty_audit_markdown_sections(summary)
    assert any("Autopsie du Patron" in line for line in md_lines)

    exec_d = build_executive_digest(
        _dummy_campaign_digest("test_difficulty", extra={"difficulty_audit": summary}),
        max_bytes=34000,
    )
    assert len(json.dumps(exec_d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) <= 34000


def test_triple_manifests_plan_and_estimates() -> None:
    suite_doc = json.loads(
        (MANIFESTS_DIR / "suite_v8_1_evaluation_globale_multicritere.json").read_text(encoding="utf-8")
    )
    assert suite_doc["manifest_type"] == "campaign_suite"
    assert len(suite_doc["stages"]) == 4
    assert suite_doc["stages"][-1]["stage_name"] == "04_micro_forks_causaux_v8_1"
    assert suite_doc["stages"][-1]["micro_forks"] is True
    for st in suite_doc["stages"]:
        m = {k: v for k, v in st.items() if k != "stage_name"}
        for k in ("schema_version", "seed", "player_counts", "rules_preset", "base_instance", "continue_after_early_victory"):
            m.setdefault(k, suite_doc[k])
        plan = resolve_manifest_plan(m)
        est = estimate_campaign_cost_and_duration(plan, backend="local", tasks=4, workers=32)
        assert est["total_games"] > 0
        assert est["effective_total_games"] >= est["total_games"]

    diff_doc = json.loads(
        (MANIFESTS_DIR / "campagne_v8_1_audit_difficulte_coupes.json").read_text(encoding="utf-8")
    )
    assert int(diff_doc["difficulty_audit"]["b3_assise_stride"]) == 10

    for fname in (
        "campagne_v8_1_audit_simplicite_legerete.json",
        "smoke_v8_1_audit_simplicite_legerete.json",
        "campagne_v8_1_audit_difficulte_coupes.json",
        "smoke_v8_1_audit_difficulte_coupes.json",
    ):
        doc = json.loads((MANIFESTS_DIR / fname).read_text(encoding="utf-8"))
        plan = resolve_manifest_plan(doc)
        est = estimate_campaign_cost_and_duration(plan, backend="local", tasks=4, workers=2)
        assert est["effective_total_games"] > est["total_games"]


def test_concurrent_digest_index_upsert_idempotent(tmp_path: Path) -> None:
    idx_path = tmp_path / "index.json"
    _upsert_digest_index_entry(
        idx_path,
        {"id": "camp_1", "file": "digest_camp_1.json", "total_games": 100},
    )
    _upsert_digest_index_entry(
        idx_path,
        {"id": "camp_2", "file": "digest_camp_2.json", "total_games": 200},
    )
    _upsert_digest_index_entry(
        idx_path,
        {"id": "camp_3", "file": "digest_camp_3.json", "total_games": 300},
    )
    _upsert_digest_index_entry(
        idx_path,
        {"id": "camp_2", "file": "digest_camp_2.json", "total_games": 222},
    )
    obj = json.loads(idx_path.read_text(encoding="utf-8"))
    ids = [d["id"] for d in obj["digests"]]
    assert ids == ["camp_2", "camp_3", "camp_1"]
    assert obj["digests"][0]["total_games"] == 222


def test_google_drive_disabled_by_default_and_ai_bundle_complete(tmp_path: Path) -> None:
    sig = inspect.signature(publish_campaign_digest)
    assert sig.parameters["upload_drive"].default is False

    sample_digest = _dummy_campaign_digest(
        "campagne_test_ai_bundle",
        extra={
            "active_core_rules": {"should_be_stripped": True},
            "tested_tiles_rules": [{"slot": "G1"}],
            "consignes_restitution_auteur": {"should_be_stripped": True},
            "difficulty_audit": {"n_assises": 1, "n_games": 4},
        },
    )
    stage_digest = _dummy_campaign_digest(
        "stage_01_ref",
        extra={
            "active_core_rules": {"should_be_stripped": True},
            "referentiel_v80": {"ok": True},
        },
    )
    md_path, json_path = write_ai_analysis_bundle(
        campaign_name="suite_test_ai_bundle",
        manifest={"campaign_name": "suite_test_ai_bundle", "rules_preset": "V8_1"},
        digest=sample_digest,
        report_markdown="# Rapport Test\n\nContenu détaillé.",
        out_dir=tmp_path,
        stage_digests=[("01_ref", stage_digest)],
        stage_markdowns=[("01_ref", "## Étape 01\n\nDétails étape.")],
    )
    assert md_path.exists() and json_path.exists()

    md_raw = md_path.read_bytes()
    json_raw = json_path.read_bytes()
    assert not md_raw.startswith(b"\xef\xbb\xbf") and b"\r\n" not in md_raw
    assert not json_raw.startswith(b"\xef\xbb\xbf") and b"\r\n" not in json_raw

    parsed = json.loads(json_raw.decode("utf-8"))
    assert "campaign_brief" in parsed
    assert len(parsed["campaign_brief"]["analysis_questions"]) >= 3
    assert "metrics_dictionary" in parsed
    assert "manifest" in parsed
    assert "active_core_rules" not in parsed["results"]
    assert "tested_tiles_rules" not in parsed["results"]
    assert "difficulty_audit" in parsed["results"]
    assert "01_ref" in parsed["stages_full_results"]
    assert "active_core_rules" not in parsed["stages_full_results"]["01_ref"]

    md_txt = md_raw.decode("utf-8")
    assert "DONNEES_COMPLETES_suite_test_ai_bundle.json" in md_txt
    assert "regles_coeur_v8_1.md" in md_txt
    assert "Détail complet par étape" in md_txt
    assert "## Étape 01" in md_txt
