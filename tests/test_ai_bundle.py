"""Dossier d'analyse IA (`campaigns/ai_bundle.py`) et publication sans Google Drive par défaut.

Test repris de l'ancien fichier de préparation des campagnes v8.1 (supprimé), porté en preset V9_0.
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

from campaigns.ai_bundle import write_ai_analysis_bundle
from scripts_cloud.publish_digest import publish_campaign_digest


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
            "rules_preset": "V9_0",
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
            "mean_tours": 6.9,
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


def test_google_drive_disabled_by_default_and_ai_bundle_complete(tmp_path: Path) -> None:
    sig = inspect.signature(publish_campaign_digest)
    assert sig.parameters["upload_drive"].default is False

    sample_digest = _dummy_campaign_digest(
        "campagne_test_ai_bundle",
        extra={
            "active_core_rules": {"should_be_stripped": True},
            "tested_tiles_rules": [{"slot": "G1"}],
            "consignes_restitution_auteur": {"should_be_stripped": True},
            "strategic_agency": {"n_twins": 4},
        },
    )
    stage_digest = _dummy_campaign_digest(
        "stage_01_ref",
        extra={
            "active_core_rules": {"should_be_stripped": True},
            "referentiel_v90": {"ok": True},
        },
    )
    md_path, json_path = write_ai_analysis_bundle(
        campaign_name="suite_test_ai_bundle",
        manifest={"campaign_name": "suite_test_ai_bundle", "rules_preset": "V9_0"},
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
    assert "strategic_agency" in parsed["results"]
    assert "01_ref" in parsed["stages_full_results"]
    assert "active_core_rules" not in parsed["stages_full_results"]["01_ref"]

    md_txt = md_raw.decode("utf-8")
    assert "DONNEES_COMPLETES_suite_test_ai_bundle.json" in md_txt
    assert "docs/sources_v9/regles_coeur_v9_0.md" in md_txt
    assert "docs/sources_v9/referentiel_evaluation_v9_0.md" in md_txt
    assert "Détail complet par étape" in md_txt
    assert "## Étape 01" in md_txt
