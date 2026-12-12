"""Générateur des 32 trajectoires témoins figées bit-à-bit du Cœur V9.0 (`contracts/reference_trajectories_v9_0.json`)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import engine.effects  # noqa: F401
from bots.bot_b0 import play_game_b0
from engine.core_engine import get_edited_game_over
from engine.state import RULES_PRESET_V9_0, GameConfig, GameState
from engine.telemetry import TelemetryTracker

OUT_PATH = ROOT / "contracts" / "reference_trajectories_v9_0.json"


def _case_specs() -> list[tuple[str, dict[str, Any]]]:
    specs: list[tuple[str, dict[str, Any]]] = [
        ("v90_m1_3j_mei", {"n_players": 3, "mode": 1, "peuples": ("M", "E", "I"), "exp_seed": 9001, "rep_id": 0}),
        ("v90_m1_4j_mrhi", {"n_players": 4, "mode": 1, "peuples": ("M", "R", "H", "I"), "exp_seed": 9002, "rep_id": 1}),
        ("v90_m2_3j_mro", {"n_players": 3, "mode": 2, "peuples": ("M", "R", "O"), "exp_seed": 9003, "rep_id": 0}),
        ("v90_m2_4j_mohe", {"n_players": 4, "mode": 2, "peuples": ("M", "O", "H", "E"), "exp_seed": 9004, "rep_id": 1}),
        ("v90_m3_4j_mrhi", {"n_players": 4, "mode": 3, "peuples": ("M", "R", "H", "I"), "exp_seed": 9005, "rep_id": 0}),
        ("v90_m3_5j_moehi", {"n_players": 5, "mode": 3, "peuples": ("M", "O", "E", "H", "I"), "exp_seed": 9006, "rep_id": 1}),
        ("v90_m4_3j_mei_fwd", {"n_players": 3, "mode": 4, "peuples": ("M", "E", "I"), "exp_seed": 9010, "rep_id": 0}),
        ("v90_m4_3j_iem_rev", {"n_players": 3, "mode": 4, "peuples": ("I", "E", "M"), "exp_seed": 9010, "rep_id": 0}),
        ("v90_m4_3j_hei_fwd", {"n_players": 3, "mode": 4, "peuples": ("H", "E", "I"), "exp_seed": 9011, "rep_id": 0}),
        ("v90_m4_3j_ieh_rev", {"n_players": 3, "mode": 4, "peuples": ("I", "E", "H"), "exp_seed": 9011, "rep_id": 0}),
        ("v90_m4_4j_mrhi_fwd", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 9012, "rep_id": 0}),
        ("v90_m4_4j_ihrm_rev", {"n_players": 4, "mode": 4, "peuples": ("I", "H", "R", "M"), "exp_seed": 9012, "rep_id": 0}),
        ("v90_m4_4j_mohe_dh", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 9013, "rep_id": 2, "continue_after_early_victory": True}),
        ("v90_m4_4j_ehom_dh", {"n_players": 4, "mode": 4, "peuples": ("E", "H", "O", "M"), "exp_seed": 9013, "rep_id": 2, "continue_after_early_victory": True}),
        ("v90_m4_5j_moehi_fwd", {"n_players": 5, "mode": 4, "peuples": ("M", "O", "E", "H", "I"), "exp_seed": 9014, "rep_id": 0}),
        ("v90_m4_5j_iheom_rev", {"n_players": 5, "mode": 4, "peuples": ("I", "H", "E", "O", "M"), "exp_seed": 9014, "rep_id": 0}),
        ("v90_m4_5j_mrohi_dh", {"n_players": 5, "mode": 4, "peuples": ("M", "R", "O", "H", "I"), "exp_seed": 9015, "rep_id": 3, "continue_after_early_victory": True}),
        ("v90_m4_6j_mhoire_fwd", {"n_players": 6, "mode": 4, "peuples": ("M", "H", "O", "I", "R", "E"), "exp_seed": 9016, "rep_id": 0}),
        ("v90_m4_6j_eriohm_rev", {"n_players": 6, "mode": 4, "peuples": ("E", "R", "I", "O", "H", "M"), "exp_seed": 9016, "rep_id": 0}),
        ("v90_m4_6j_mroehi_dh", {"n_players": 6, "mode": 4, "peuples": ("M", "R", "O", "E", "H", "I"), "exp_seed": 9017, "rep_id": 4, "continue_after_early_victory": True}),
        ("v90_probe_s1_start_p3_p4_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 9020, "rep_id": 1, "continue_after_early_victory": True, "v90_machines_start_p3_p4": True}),
        ("v90_probe_s1_start_p3_p4_6j", {"n_players": 6, "mode": 4, "peuples": ("M", "H", "O", "I", "R", "E"), "exp_seed": 9021, "rep_id": 2, "continue_after_early_victory": True, "v90_machines_start_p3_p4": True}),
        ("v90_probe_s2_start_p1_p2_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 9022, "rep_id": 1, "continue_after_early_victory": True, "v90_machines_start_p1_p2": True}),
        ("v90_probe_s2_start_p1_p2_6j", {"n_players": 6, "mode": 4, "peuples": ("M", "R", "O", "E", "H", "I"), "exp_seed": 9023, "rep_id": 2, "continue_after_early_victory": True, "v90_machines_start_p1_p2": True}),
        ("v90_probe_s3_piste_3_tac_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 9024, "rep_id": 1, "v90_piste_3_tactiques": True}),
        ("v90_probe_s3_piste_3_tac_5j", {"n_players": 5, "mode": 4, "peuples": ("M", "R", "O", "H", "I"), "exp_seed": 9025, "rep_id": 2, "v90_piste_3_tactiques": True}),
        ("v90_probe_s4_r_3_pieges_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 9026, "rep_id": 1, "v90_reptiles_3_pieges": True}),
        ("v90_probe_s4_r_3_pieges_6j", {"n_players": 6, "mode": 4, "peuples": ("M", "H", "O", "I", "R", "E"), "exp_seed": 9027, "rep_id": 2, "v90_reptiles_3_pieges": True}),
        ("v90_probe_s5_no_sab_sac_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 9028, "rep_id": 1, "v90_disable_sabotage_sac": True}),
        ("v90_probe_s5_no_sab_sac_5j", {"n_players": 5, "mode": 4, "peuples": ("M", "O", "E", "H", "I"), "exp_seed": 9029, "rep_id": 2, "v90_disable_sabotage_sac": True}),
        ("v90_probe_s6_patron_no_cr_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 9030, "rep_id": 1, "v90_patron_no_coupe_rase": True}),
        ("v90_probe_s6_patron_no_cr_6j", {"n_players": 6, "mode": 4, "peuples": ("M", "R", "O", "E", "H", "I"), "exp_seed": 9031, "rep_id": 2, "v90_patron_no_coupe_rase": True}),
    ]
    return specs


def build_reference_trajectories_v9_0() -> dict[str, Any]:
    cases_out: list[dict[str, Any]] = []
    for cid, kw in _case_specs():
        cfg = GameConfig(
            n_players=int(kw["n_players"]),
            mode=int(kw["mode"]),
            peuples=tuple(str(p) for p in kw["peuples"]),
            exp_seed=int(kw["exp_seed"]),
            rep_id=int(kw["rep_id"]),
            max_revision_passes=4,
            rules_preset=RULES_PRESET_V9_0,
            continue_after_early_victory=bool(kw.get("continue_after_early_victory", False)),
            v90_machines_start_p1_p2=bool(kw.get("v90_machines_start_p1_p2", False)),
            v90_machines_start_p3_p4=bool(kw.get("v90_machines_start_p3_p4", False)),
            v90_piste_3_tactiques=bool(kw.get("v90_piste_3_tactiques", False)),
            v90_reptiles_3_pieges=bool(kw.get("v90_reptiles_3_pieges", False)),
            v90_disable_sabotage_sac=bool(kw.get("v90_disable_sabotage_sac", False)),
            v90_patron_no_coupe_rase=bool(kw.get("v90_patron_no_coupe_rase", False)),
        )
        st = GameState(cfg)
        trk = TelemetryTracker()
        over = play_game_b0(st, telemetry=trk)
        ed = get_edited_game_over(st, over)
        summary = trk.summary()
        v9_summary = trk.v90_summary()
        assert summary.mem_debt_score == 0
        assert v9_summary.m11_1_violations == 0

        cases_out.append(
            {
                "case_id": cid,
                "era": "v9.0",
                "config": {
                    "n_players": cfg.n_players,
                    "mode": cfg.mode,
                    "peuples": list(cfg.peuples),
                    "exp_seed": cfg.exp_seed,
                    "rep_id": cfg.rep_id,
                    "max_revision_passes": cfg.max_revision_passes,
                    "rules_preset": cfg.rules_preset,
                    "continue_after_early_victory": cfg.continue_after_early_victory,
                    "v90_machines_start_p1_p2": cfg.v90_machines_start_p1_p2,
                    "v90_machines_start_p3_p4": cfg.v90_machines_start_p3_p4,
                    "v90_piste_3_tactiques": cfg.v90_piste_3_tactiques,
                    "v90_reptiles_3_pieges": cfg.v90_reptiles_3_pieges,
                    "v90_disable_sabotage_sac": cfg.v90_disable_sabotage_sac,
                    "v90_patron_no_coupe_rase": cfg.v90_patron_no_coupe_rase,
                },
                "expected": {
                    "tour_fin": over.tour_fin,
                    "cause_fin": over.cause_fin,
                    "score_arbres": over.score_arbres,
                    "ratio_arbres_bp": round(over.ratio_arbres * 10000),
                    "final_state_sha256": hashlib.sha256(st.raw_used_bytes()).hexdigest(),
                    "total_physical_ops": summary.total_physical_ops,
                    "total_player_decisions": summary.total_player_decisions,
                    "mem_debt_score": summary.mem_debt_score,
                    "m11_1_violations": v9_summary.m11_1_violations,
                    "edited_tour_fin": ed.tour_fin,
                    "edited_cause_fin": ed.cause_fin,
                    "edited_score_arbres": ed.score_arbres,
                    "v9_trigger_lit_counts": list(v9_summary.v9_trigger_lit_counts),
                    "v9_patron_draws": v9_summary.v9_patron_draws,
                    "v9_patron_sanctions": v9_summary.v9_patron_sanctions,
                },
            }
        )

    return {
        "schema_version": "9.0.0",
        "description": (
            "Trajectoires témoins figées bit-à-bit du Cœur V9.0 "
            "(V9_0 Blanc, 7 tours, 5 étapes, 3–6J, miroirs chiraux, Double Horizon et 6 sondes V9_S1..V9_S6) sous B0."
        ),
        "cases": cases_out,
    }


def main() -> int:
    payload = build_reference_trajectories_v9_0()
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"generate_reference_trajectories_v9_0.py : OK ({len(payload['cases'])} cases -> {OUT_PATH})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
