"""Tests unitaires de la campagne comparative CRN v7.0 des 3 profils de Réglette."""

from __future__ import annotations

import json
from pathlib import Path

from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.v70_reglette_comparison import (
    V70_REGLETTE_ORDER,
    V70_TARGET_THRESHOLDS,
    build_v70_reglette_comparison,
    render_v70_reglette_markdown_sections,
)
from campaigns.worker_main import resolve_manifest_plan, run_campaign_manifest
from run_campaign import aggregate_campaign_duckdb

ROOT = Path(__file__).resolve().parent.parent


def test_comparatif_reglette_manifests_crn_pairing() -> None:
    """Vérifie l'appariement strict CRN des 3 profils sur les 197 assises pour les 2 manifestes v7.0."""
    full_path = ROOT / "campaigns" / "manifests" / "comparatif_reglette_v7_0.json"
    smoke_path = ROOT / "campaigns" / "manifests" / "smoke_comparatif_reglette_v7_0.json"
    assert full_path.exists() and smoke_path.exists()

    full_manifest = json.loads(full_path.read_text(encoding="utf-8"))
    full_plan = resolve_manifest_plan(full_manifest)
    assert full_plan["reglette_profiles"] == V70_REGLETTE_ORDER
    assert full_plan["reference_variant_id"] == "PROFIL_A_V7"
    assert full_plan["bots"] == ("B0", "B1", "B2", "B2_OPEN", "B3")
    # 197 assises * 3 profils * (4 bots * 40 + 1 bot B3 * 16) = 104 016 parties
    assert full_plan["total_games"] == 197 * 3 * (4 * 40 + 16)

    # Vérification stricte CRN : mêmes (exp_seed, rep_start, n_games) pour A, B et C sur chaque (bot, assise)
    by_ba: dict[tuple[str, str], dict[str, tuple[int, int, int]]] = {}
    for u in full_plan["units"]:
        by_ba.setdefault((str(u["bot"]), str(u["assise_key"])), {})[str(u["reglette_profile"])] = (
            int(u["exp_seed"]),
            int(u["rep_start"]),
            int(u["n_games"]),
        )
    assert len(by_ba) == 5 * 197
    for (bot_k, ak), prof_map in by_ba.items():
        assert set(prof_map.keys()) == set(V70_REGLETTE_ORDER), f"Profils incomplets sur {bot_k}/{ak}"
        assert prof_map["PROFIL_A_V7"] == prof_map["PROFIL_B_MEDIAN"] == prof_map["PROFIL_C_V65"]

    smoke_manifest = json.loads(smoke_path.read_text(encoding="utf-8"))
    smoke_plan = resolve_manifest_plan(smoke_manifest)
    assert smoke_plan["reglette_profiles"] == V70_REGLETTE_ORDER
    assert smoke_plan["bots"] == ("B1", "B2", "B3")
    assert smoke_plan["total_games"] == 11 * 3 * 3 * 1


def test_v70_reglette_comparison_end_to_end_local_mini(tmp_path: Path, monkeypatch) -> None:
    """Exécute un mini-tir local CRN sur 3 profils (M-H-I, M-R-O, 6J) et valide toute la scorecard v7.0."""
    import campaigns.digest_builder as db_mod
    import run_campaign as rc_mod

    manifest = {
        "schema_version": "7.0",
        "campaign_name": "unit_v70_reglette_mini",
        "description": "Mini validation CRN v7.0 A/B/C",
        "mode": 4,
        "seed": 20261130,
        "player_counts": [3, 6],
        "table_selection": "BENCHMARK_ASSISES",
        "reps_per_assise": 1,
        "bots": ["B1", "B2"],
        "reglette_profiles": ["PROFIL_A_V7", "PROFIL_B_MEDIAN", "PROFIL_C_V65"],
        "include_v6_audit_blocks": True,
        "include_v64_ockham_audit": True,
    }
    manifest_file = tmp_path / "mini_v70.json"
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    plan = resolve_manifest_plan(manifest)
    shards_dir = tmp_path / "shards"
    rc = run_campaign_manifest(
        manifest_source=str(manifest_file),
        task_index=0,
        task_count=1,
        workers=1,
        local_out_dir=str(shards_dir),
    )
    assert rc == 0

    digests_dir = tmp_path / "data_digests"
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(db_mod, "DEFAULT_DIGESTS_DIR", digests_dir)
    monkeypatch.setattr(db_mod, "ROOT", tmp_path)
    monkeypatch.setattr(rc_mod, "ROOT", tmp_path)

    parquet_path = tmp_path / "cells.parquet"
    _d_path, _p_path, digest = aggregate_campaign_duckdb(
        manifest=manifest,
        plan=plan,
        shards_dir=shards_dir,
        parquet_path=parquet_path,
        backend="local",
        job_name="unit-v70-mini",
        tasks=1,
        job_wall_sec=0.5,
    )

    comp = digest.get("v70_reglette_comparison")
    assert isinstance(comp, dict)
    assert comp["profiles_compared"] == list(V70_REGLETTE_ORDER)
    assert comp["reference_bot"] == "B2"

    for prof in V70_REGLETTE_ORDER:
        pinfo = comp["profiles"][prof]
        g = pinfo["global_ref_bot"]
        assert g["n_games"] > 0
        assert g["mem_debt_total"] == 0
        assert g["cvar20_pct"] is not None
        assert g["total_strike_attempts"] > 0
        assert g["pct_blank_strikes_total"] is not None
        assert g["mean_physical_ops"] > 0
        assert g["ops_per_decision"] is not None
        assert pinfo["gap_3j_6j_pts"] is not None
        assert pinfo["dispersion"]["dispersion_inter_assises_pts"] is not None
        assert pinfo["focus_mro_ref_bot"] is not None
        assert pinfo["focus_mhi_ref_bot"] is not None
        assert pinfo["humains_sans_entites_30_ref_bot"] is not None
        assert pinfo["planner_advantage"]["b2_minus_b1"] is not None
        assert pinfo["ockham_gt90"]["faux_dilemmes_gt90_count"] is not None
        assert set(pinfo["thresholds_check"].keys()) == set(V70_TARGET_THRESHOLDS.keys())

    assert "PROFIL_A_V7_minus_PROFIL_C_V65" in comp["crn_paired_comparisons"]
    assert "PROFIL_B_MEDIAN_minus_PROFIL_C_V65" in comp["crn_paired_comparisons"]
    assert "PROFIL_A_V7_minus_PROFIL_B_MEDIAN" in comp["crn_paired_comparisons"]

    md_lines = render_v70_reglette_markdown_sections(digest)
    assert any("Comparatif CRN v7.0" in ln for ln in md_lines)
    full_md = render_campaign_markdown_report(digest)
    assert "## 11. Comparatif CRN v7.0 des profils de Réglette" in full_md

    exec_d = build_executive_digest(digest, max_bytes=34_000)
    assert isinstance(exec_d, dict)

    # Appel direct sans lignes -> None propre
    assert build_v70_reglette_comparison([]) is None
