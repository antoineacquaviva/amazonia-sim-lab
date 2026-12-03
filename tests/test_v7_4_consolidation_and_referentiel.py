"""Tests de consolidation, de calibration, de rigueur statistique et du Référentiel v7.4 (`I1..I11`)."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from bots.b2_rollouts import evaluate_turn_state_trees
from bots.belief_and_ticks import build_belief_summary
from bots.bot_b3_rh import (
    _paired_margin_separated,
    _rank_candidates_for_b3,
    _unwrap_step2_option_target,
    evaluate_horizon_state,
)
from bots.heuristic_engine import play_game_b2
from bots.surgical_switches import (
    ALPHA_GRID,
    SURGICAL_SWITCH_NAMES,
    make_alpha_weights,
    play_game_surgical,
    play_mixed_seat_passenger_b0,
    scan_game_counterfactual_dilemmas,
)
from campaigns.digest_builder import (
    build_active_core_rules,
    compute_bots_code_fingerprint,
)
from campaigns.referentiel_v74 import (
    compact_referentiel_v74_for_executive_digest,
    summarize_referentiel_v74_from_db_rows,
)
from campaigns.reporting import (
    build_executive_digest,
    estimate_campaign_cost_and_duration,
    format_campaign_quote_5_lines,
    render_campaign_markdown_report,
)
from campaigns.stats_tools import (
    benjamini_hochberg_fdr,
    compute_peuple_shapley_within_n,
    compute_realization_index,
    eval_threshold_with_ci95,
    gini_coefficient,
    jensen_shannon_divergence,
    probability_of_superiority,
)
from campaigns.worker_main import _execute_manifest_unit, resolve_manifest_plan
from engine.core_engine import DEC_POSE_DEFENSEUR_2
from engine.primitives import DecisionRequest
from engine.state import GameConfig, GameState
from engine.telemetry import (
    TelemetryProtocol,
    TelemetryTracker,
    audit_physical_table_state,
    compute_physical_table_state_hash,
)

ROOT = Path(__file__).resolve().parent.parent


def test_b2_leaf_calibration_and_unified_b3_horizon() -> None:
    """Vérifie l'unification B2/B3 à la feuille et la valorisation sans double comptage des souches."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("H", "M", "R", "I"),
        rules_preset="V7_4_UNIFIED",
        r7_choice_slide_or_alter=True,
        exp_seed=74100,
        rep_id=0,
    )
    st = GameState(cfg)
    val_trees = evaluate_turn_state_trees(st)
    val_norm = evaluate_horizon_state(st)
    total_init = float(cfg.n_players * sum(cfg.dotation_arbres))
    assert math.isclose(val_norm, val_trees / total_init, rel_tol=1e-12, abs_tol=1e-12)
    assert 0.0 <= val_norm <= 1.0


def test_b3_student_t_stopping_and_def2_candidate_unwrapping() -> None:
    """Vérifie le critère exact de Student sur m >= 2 et le dépliage des options Def2 dans B3."""
    # m = 1 ne doit jamais déclencher d'arrêt prématuré
    assert not _paired_margin_separated([0.50], 0.035)
    # m = 2 (df = 1, t_0.975 = 12.706) : un écart bruité [0.02, 0.14] (moyenne 0.08, SE 0.06) ne passe pas
    assert not _paired_margin_separated([0.02, 0.14], 0.035)
    # m = 2 très net et reproductible [0.10, 0.102] (moyenne 0.101, SE 0.001 -> 12.706 * SE = 0.0127) passe
    assert _paired_margin_separated([0.10, 0.102], 0.035)

    t1, p1 = _unwrap_step2_option_target(("POSER_REFLEXION", ("LISIERE", 2)), is_first=False)
    assert t1 == ("LISIERE", 2)
    assert p1 == 0.0
    t2, p2 = _unwrap_step2_option_target(("POSER_DEFINITIF", ("FORET", 0, 3)), is_first=False)
    assert t2 == ("FORET", 0, 3)
    assert p2 < 0.0

    # Vérifie que _rank_candidates_for_b3 note réellement les cibles Def2 enveloppées et stratifie hors FORET
    cfg = GameConfig(n_players=4, mode=4, peuples=("H", "M", "R", "I"), exp_seed=74101, rep_id=1)
    st = GameState(cfg)
    obs = st.get_observation(0)
    opts = (
        ("POSER_REFLEXION", ("FORET", 0, 2)),
        ("POSER_REFLEXION", ("FORET", 0, 3)),
        ("POSER_REFLEXION", ("FORET", 0, 4)),
        ("POSER_REFLEXION", ("LISIERE", 0)),
        ("POSER_DEFINITIF", ("DEPOT",)),
    )
    dec = DecisionRequest(decideur=0, decision_type=DEC_POSE_DEFENSEUR_2, options=opts, context={})
    ranked = _rank_candidates_for_b3(obs, dec, cfg, max_candidates=3)
    assert len(ranked) == 3
    for r_opt in ranked:
        assert r_opt in opts


def test_belief_memoization_and_telemetry_protocol_and_table_audit() -> None:
    """Vérifie le cache déterministe de croyances, TelemetryProtocol et l'audit physique M11.1."""
    trk = TelemetryTracker()
    assert isinstance(trk, TelemetryProtocol)

    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("H", "E", "M", "O"),
        rules_preset="V7_4_UNIFIED",
        r7_choice_slide_or_alter=True,
        exp_seed=74102,
        rep_id=2,
    )
    st = GameState(cfg)
    obs = st.get_observation(0)
    b_a = build_belief_summary(obs, cfg, infer_ally_signals=True)
    b_b = build_belief_summary(obs, cfg, infer_ally_signals=True)
    assert b_a is b_b
    b_sourd = build_belief_summary(obs, cfg, infer_ally_signals=False)
    assert b_sourd.coop_lisiere_signals == 0
    assert b_sourd.coop_depot_signals == 0

    h0 = compute_physical_table_state_hash(st)
    h1 = compute_physical_table_state_hash(st.clone())
    assert h0 == h1 and len(h0) == 64
    assert audit_physical_table_state(st) == 0

    over = play_game_b2(st, telemetry=trk)
    assert 0.0 <= over.ratio_arbres <= 1.0
    v74 = trk.v74_summary()
    assert v74.table_audit_checks >= 1
    assert v74.table_audit_violations == 0
    assert v74.blank_tile_activations == 0
    assert len(v74.clock_icon_turns_lit) == 6
    assert len(v74.phys_ops_by_turn) == over.tour_fin


def test_stats_tools_v74_extensions_and_bot_fingerprint() -> None:
    """Vérifie r(x), verdicts IC95 à 3 états, FDR BH, probabilité de supériorité, D_JS, Gini et Shapley."""
    # Indice de réalisation r(x)
    assert (
        compute_realization_index(
            76.0, target_low=72.0, target_high=80.0, crit_low=62.0, crit_high=88.0
        )
        == 1.0
    )
    assert (
        compute_realization_index(
            60.0, target_low=72.0, target_high=80.0, crit_low=62.0, crit_high=88.0
        )
        == 0.0
    )
    assert (
        compute_realization_index(
            67.0, target_low=72.0, target_high=80.0, crit_low=62.0, crit_high=88.0
        )
        == 0.5
    )

    # Verdict à 3 états sous IC95
    spec_rng = {"op": "in_range", "target_low": 72.0, "target_high": 80.0}
    assert (
        eval_threshold_with_ci95(75.0, spec_rng, ci95_low=73.0, ci95_high=77.0)["ci_verdict"]
        == "VALIDATED"
    )
    assert (
        eval_threshold_with_ci95(75.0, spec_rng, ci95_low=70.0, ci95_high=77.0)["ci_verdict"]
        == "INCONCLUSIVE"
    )
    assert (
        eval_threshold_with_ci95(68.0, spec_rng, ci95_low=65.0, ci95_high=70.0)["ci_verdict"]
        == "REJECTED"
    )

    # Benjamini-Hochberg FDR
    fdr = benjamini_hochberg_fdr([("G1", 0.004), ("G2", 0.045), ("G3", 0.60)], alpha=0.05)
    assert fdr["G1"]["significant_fdr"] is True
    assert fdr["G3"]["significant_fdr"] is False

    # Probabilité de supériorité, Jensen-Shannon et Gini
    assert probability_of_superiority([10.0, 20.0], [1.0, 2.0]) == 1.0
    assert probability_of_superiority([5.0], [5.0]) == 0.5
    assert jensen_shannon_divergence([10.0, 10.0], [10.0, 10.0]) == 0.0
    assert math.isclose(jensen_shannon_divergence([10.0, 0.0], [0.0, 10.0]), 1.0, abs_tol=1e-9)
    assert gini_coefficient([5.0, 5.0, 5.0, 5.0]) == 0.0
    assert gini_coefficient([0.0, 0.0, 0.0, 100.0]) == 0.75

    # Valeurs de Shapley exactes à somme nulle sur jeu additif pur (N=3 parmi 6 Peuples)
    true_w = {"H": 3.0, "E": 2.0, "M": 1.0, "R": -1.0, "O": -2.0, "I": -3.0}
    peuples = ("H", "E", "M", "R", "O", "I")
    subsets_3: list[tuple[tuple[str, ...], float, float]] = []
    for i in range(6):
        for j in range(i + 1, 6):
            for k in range(j + 1, 6):
                ps = (peuples[i], peuples[j], peuples[k])
                subsets_3.append((ps, 75.0 + sum(true_w[p] for p in ps), 1.0))
    shap_res = compute_peuple_shapley_within_n(subsets_3)
    assert shap_res["estimable"] is True
    shap = shap_res["phi_by_peuple"]
    assert abs(sum(float(v) for v in shap.values())) < 1e-4
    assert shap["H"] > shap["E"] > shap["M"] > shap["R"] > shap["O"] > shap["I"]

    # Empreinte déterministe du code des bots
    fp1 = compute_bots_code_fingerprint()
    fp2 = compute_bots_code_fingerprint()
    assert fp1 == fp2 and len(fp1["bots_sha256"]) == 64
    rules_doc = build_active_core_rules()
    assert rules_doc["bot_code_fingerprint"] == fp1


def test_surgical_switches_bit_exact_temoin_and_counterfactual_scanner() -> None:
    """Vérifie que TEMOIN == play_game_b2 bit-à-bit et que tous les interrupteurs tournent proprement."""
    assert "TEMOIN" in SURGICAL_SWITCH_NAMES
    assert make_alpha_weights(0.50) == make_alpha_weights(0.5000000001)
    assert len(ALPHA_GRID) == 5

    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("H", "M", "I"),
        rules_preset="V7_4_UNIFIED",
        r7_choice_slide_or_alter=True,
        exp_seed=74200,
        rep_id=0,
    )
    st_ref = GameState(cfg)
    over_ref = play_game_b2(st_ref, gardien_reve_rollouts=0)

    st_tem = GameState(cfg)
    over_tem = play_game_surgical(st_tem, switch="TEMOIN", gardien_reve_rollouts=0)
    assert over_tem == over_ref
    assert st_tem.raw_used_bytes() == st_ref.raw_used_bytes()

    for sw in (
        "AVEUGLE",
        "SOURD",
        "OMNISCIENT",
        "FIGE",
        "SILO",
        "SANS_RAPPEL",
        "MYOPE_SOUCHES",
        "ORDRE_FIXE",
    ):
        st_sw = GameState(cfg)
        ov_sw = play_game_surgical(st_sw, switch=sw, gardien_reve_rollouts=2)
        assert 0.0 <= ov_sw.ratio_arbres <= 1.0

    st_mix = GameState(cfg)
    ov_mix = play_mixed_seat_passenger_b0(st_mix, passenger_seat=0, gardien_reve_rollouts=2)
    assert 0.0 <= ov_mix.ratio_arbres <= 1.0

    st_scan = GameState(cfg)
    ov_scan, scan = scan_game_counterfactual_dilemmas(
        st_scan, n_rollouts=1, max_decisions_sampled=4, gardien_reve_rollouts=2
    )
    assert 0.0 <= ov_scan.ratio_arbres <= 1.0
    assert scan.decisions_evaluated >= 1
    assert sum(scan.peuple_action_counts["H"].values()) >= 1


def test_referentiel_v74_end_to_end_pipeline_and_digest_budget() -> None:
    """Vérifie la chaîne complète manifest -> worker_main -> summarize -> executive digest (< 35 Ko) -> Markdown."""
    smoke_path = ROOT / "campaigns" / "manifests" / "smoke_referentiel_v7_4.json"
    audit_path = ROOT / "campaigns" / "manifests" / "audit_referentiel_v7_4.json"
    smoke_manifest = json.loads(smoke_path.read_text(encoding="utf-8"))
    audit_manifest = json.loads(audit_path.read_text(encoding="utf-8"))

    audit_plan = resolve_manifest_plan(audit_manifest)
    assert len(audit_plan["units"]) == 197

    # Exécute un mini-plan rapide sur 2 assises repères (3J et 4J)
    mini_manifest = dict(smoke_manifest)
    mini_manifest["games_per_configuration"] = 1
    mini_manifest["referentiel_v74"] = {
        "enabled": True,
        "ablation_reps_cap": 1,
        "gardien_reve_rollouts": 1,
        "dilemma_rollouts": 1,
        "max_dilemmas_per_game": 2,
        "include_tile_loo_sample": True,
    }
    plan = resolve_manifest_plan(mini_manifest)
    est = estimate_campaign_cost_and_duration(plan, backend="local", tasks=1, workers=2)
    assert est["referentiel_v74_extra_games"] > 0
    quote = format_campaign_quote_5_lines(mini_manifest, plan, backend="local", tasks=1, workers=2)
    assert len(quote.splitlines()) == 5
    assert "Référentiel consolidé v7.4" in quote

    rows: list[dict[str, Any]] = []
    for u in plan["units"][:2]:
        row = _execute_manifest_unit(u)
        assert row.get("referentiel_v74_json")
        rows.append(row)

    ref_block = summarize_referentiel_v74_from_db_rows(rows)
    assert ref_block is not None
    assert len(ref_block["intentions"]) == 11
    assert len(ref_block["star_criteria_22"]) == 22
    codes = [c["code"] for c in ref_block["star_criteria_22"]]
    assert codes[0] == "M1.1" and codes[-1] == "M11.2"
    for crit in ref_block["star_criteria_22"]:
        assert 0.0 <= float(crit["realization_r"]) <= 1.0
        assert crit["ci_verdict"] in ("VALIDATED", "INCONCLUSIVE", "REJECTED", "POINT_ONLY")

    compact = compact_referentiel_v74_for_executive_digest(ref_block)
    assert len(compact["star_criteria_22"]) == 22

    fake_digest: dict[str, Any] = {
        "campaign": "smoke_referentiel_v7_4",
        "generated_at_utc": "2026-12-03T00:00:00Z",
        "plan": {
            "mode": 4,
            "player_counts": [3, 4],
            "bots": ["B2"],
            "table_selection": "BENCHMARK_ASSISES",
        },
        "totals": {
            "total_games": sum(int(r["n_games"]) for r in rows),
            "mean_ratio_arbres": 0.78,
            "cvar20_ratio": 0.66,
            "pct_tour_8": 40.0,
            "pct_reve_rang_1": 30.0,
            "pct_reveil_gardiens": 30.0,
            "pct_effondrement": 0.0,
        },
        "referentiel_v74": ref_block,
    }
    exec_d = build_executive_digest(fake_digest)
    encoded_exec = json.dumps(exec_d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    assert len(encoded_exec) < 35_000
    assert "referentiel_v74" in exec_d

    md = render_campaign_markdown_report(fake_digest)
    assert "Référentiel d'intentions v7.4 (`I1..I11`)" in md
    assert "`M1.1`" in md and "`M11.2`" in md
