"""Générateur des 32 trajectoires témoins figées bit-à-bit du Cœur V8.1 scellé (`contracts/reference_trajectories_v8_1.json`)."""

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
from engine.state import RULES_PRESET_V8_1, GameConfig, GameState
from engine.telemetry import TelemetryTracker

OUT_PATH = ROOT / "contracts" / "reference_trajectories_v8_1.json"


def _case_specs() -> list[tuple[str, dict[str, Any]]]:
    specs: list[tuple[str, dict[str, Any]]] = [
        ("v81_m1_3j_mei", {"n_players": 3, "mode": 1, "peuples": ("M", "E", "I"), "exp_seed": 8101, "rep_id": 0}),
        ("v81_m1_4j_mrhi", {"n_players": 4, "mode": 1, "peuples": ("M", "R", "H", "I"), "exp_seed": 8102, "rep_id": 1}),
        ("v81_m2_3j_mro", {"n_players": 3, "mode": 2, "peuples": ("M", "R", "O"), "exp_seed": 8103, "rep_id": 0}),
        ("v81_m2_4j_mohe", {"n_players": 4, "mode": 2, "peuples": ("M", "O", "H", "E"), "exp_seed": 8104, "rep_id": 1}),
        ("v81_m3_4j_mrhi", {"n_players": 4, "mode": 3, "peuples": ("M", "R", "H", "I"), "exp_seed": 8105, "rep_id": 0}),
        ("v81_m3_5j_moehi", {"n_players": 5, "mode": 3, "peuples": ("M", "O", "E", "H", "I"), "exp_seed": 8106, "rep_id": 1}),
        ("v81_m4_3j_mei_fwd", {"n_players": 3, "mode": 4, "peuples": ("M", "E", "I"), "exp_seed": 8110, "rep_id": 0}),
        ("v81_m4_3j_iem_rev", {"n_players": 3, "mode": 4, "peuples": ("I", "E", "M"), "exp_seed": 8110, "rep_id": 0}),
        ("v81_m4_3j_hei_fwd", {"n_players": 3, "mode": 4, "peuples": ("H", "E", "I"), "exp_seed": 8111, "rep_id": 0}),
        ("v81_m4_3j_ieh_rev", {"n_players": 3, "mode": 4, "peuples": ("I", "E", "H"), "exp_seed": 8111, "rep_id": 0}),
        ("v81_m4_4j_mrhi_fwd", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 8112, "rep_id": 0}),
        ("v81_m4_4j_ihrm_rev", {"n_players": 4, "mode": 4, "peuples": ("I", "H", "R", "M"), "exp_seed": 8112, "rep_id": 0}),
        ("v81_m4_4j_mohe_dh", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 8113, "rep_id": 2, "continue_after_early_victory": True}),
        ("v81_m4_4j_ehom_dh", {"n_players": 4, "mode": 4, "peuples": ("E", "H", "O", "M"), "exp_seed": 8113, "rep_id": 2, "continue_after_early_victory": True}),
        ("v81_m4_5j_moehi_fwd", {"n_players": 5, "mode": 4, "peuples": ("M", "O", "E", "H", "I"), "exp_seed": 8114, "rep_id": 0}),
        ("v81_m4_5j_iheom_rev", {"n_players": 5, "mode": 4, "peuples": ("I", "H", "E", "O", "M"), "exp_seed": 8114, "rep_id": 0}),
        ("v81_m4_5j_mrohi_dh", {"n_players": 5, "mode": 4, "peuples": ("M", "R", "O", "H", "I"), "exp_seed": 8115, "rep_id": 3, "continue_after_early_victory": True}),
        ("v81_m4_6j_mhoire_fwd", {"n_players": 6, "mode": 4, "peuples": ("M", "H", "O", "I", "R", "E"), "exp_seed": 8116, "rep_id": 0}),
        ("v81_m4_6j_eriohm_rev", {"n_players": 6, "mode": 4, "peuples": ("E", "R", "I", "O", "H", "M"), "exp_seed": 8116, "rep_id": 0}),
        ("v81_m4_6j_mroehi_dh", {"n_players": 6, "mode": 4, "peuples": ("M", "R", "O", "E", "H", "I"), "exp_seed": 8117, "rep_id": 4, "continue_after_early_victory": True}),
        ("v81_probe_duel_entry_only", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 8120, "rep_id": 1, "probe_duel_entry_only": True}),
        ("v81_probe_croc_2def", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 8121, "rep_id": 1, "probe_croc_2def": True}),
        ("v81_probe_no_ralliement", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 8122, "rep_id": 1, "probe_no_ralliement": True}),
        ("v81_lever_start_p3_p4_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 8130, "rep_id": 1, "continue_after_early_victory": True, "v81_machines_start_p3_p4": True}),
        ("v81_lever_start_p3_p4_6j", {"n_players": 6, "mode": 4, "peuples": ("M", "R", "O", "E", "H", "I"), "exp_seed": 8131, "rep_id": 2, "continue_after_early_victory": True, "v81_machines_start_p3_p4": True}),
        ("v81_lever_abatteuse_soft_4j", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 8132, "rep_id": 1, "continue_after_early_victory": True, "v81_abatteuse_soft_stump_first": True}),
        ("v81_lever_abatteuse_soft_6j", {"n_players": 6, "mode": 4, "peuples": ("M", "H", "O", "I", "R", "E"), "exp_seed": 8133, "rep_id": 2, "continue_after_early_victory": True, "v81_abatteuse_soft_stump_first": True}),
        ("v81_lever_p3_p4_and_soft_dh", {"n_players": 4, "mode": 4, "peuples": ("M", "R", "H", "I"), "exp_seed": 8134, "rep_id": 0, "continue_after_early_victory": True, "v81_machines_start_p3_p4": True, "v81_abatteuse_soft_stump_first": True}),
        ("v81_lever_min_early_t5", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 8135, "rep_id": 0, "continue_after_early_victory": True, "v81_min_early_victory_turn": 5}),
        ("v81_lever_alt_cap2_essaim_cap4", {"n_players": 4, "mode": 4, "peuples": ("E", "I", "H", "R"), "exp_seed": 8136, "rep_id": 2, "v81_alterations_cap": 2, "v81_essaim_cap": 4}),
        ("v81_lever_vigie_frontiers", {"n_players": 4, "mode": 4, "peuples": ("M", "O", "H", "E"), "exp_seed": 8137, "rep_id": 1, "v81_vigie_opens_frontiers": True}),
        ("v81_lever_croc_neighbors", {"n_players": 5, "mode": 4, "peuples": ("M", "R", "O", "H", "I"), "exp_seed": 8138, "rep_id": 1, "v81_croc_neighbors_only": True}),
    ]
    return specs


def build_reference_trajectories_v8_1() -> dict[str, Any]:
    cases_out: list[dict[str, Any]] = []
    for cid, kw in _case_specs():
        cfg = GameConfig(
            n_players=int(kw["n_players"]),
            mode=int(kw["mode"]),
            peuples=tuple(str(p) for p in kw["peuples"]),
            exp_seed=int(kw["exp_seed"]),
            rep_id=int(kw["rep_id"]),
            max_revision_passes=4,
            rules_preset=RULES_PRESET_V8_1,
            continue_after_early_victory=bool(kw.get("continue_after_early_victory", False)),
            probe_duel_entry_only=bool(kw.get("probe_duel_entry_only", False)),
            probe_croc_2def=bool(kw.get("probe_croc_2def", False)),
            probe_no_ralliement=bool(kw.get("probe_no_ralliement", False)),
            v81_min_early_victory_turn=int(kw.get("v81_min_early_victory_turn", 1)),
            v81_machines_start_p3_p4=bool(kw.get("v81_machines_start_p3_p4", False)),
            v81_abatteuse_soft_stump_first=bool(kw.get("v81_abatteuse_soft_stump_first", False)),
            v81_croc_neighbors_only=bool(kw.get("v81_croc_neighbors_only", False)),
            v81_alterations_cap=int(kw.get("v81_alterations_cap", 3)),
            v81_essaim_cap=int(kw.get("v81_essaim_cap", 5)),
            v81_vigie_opens_frontiers=bool(kw.get("v81_vigie_opens_frontiers", False)),
        )
        st = GameState(cfg)
        trk = TelemetryTracker()
        over = play_game_b0(st, telemetry=trk)
        ed = get_edited_game_over(st, over)
        summary = trk.summary()
        v81_summary = trk.v80_summary()
        assert summary.mem_debt_score == 0
        assert v81_summary.m11_1_violations == 0

        cases_out.append(
            {
                "case_id": cid,
                "era": "v8.1",
                "config": {
                    "n_players": cfg.n_players,
                    "mode": cfg.mode,
                    "peuples": list(cfg.peuples),
                    "exp_seed": cfg.exp_seed,
                    "rep_id": cfg.rep_id,
                    "max_revision_passes": cfg.max_revision_passes,
                    "rules_preset": cfg.rules_preset,
                    "continue_after_early_victory": cfg.continue_after_early_victory,
                    "probe_duel_entry_only": cfg.probe_duel_entry_only,
                    "probe_croc_2def": cfg.probe_croc_2def,
                    "probe_no_ralliement": cfg.probe_no_ralliement,
                    "v81_min_early_victory_turn": cfg.v81_min_early_victory_turn,
                    "v81_machines_start_p3_p4": cfg.v81_machines_start_p3_p4,
                    "v81_abatteuse_soft_stump_first": cfg.v81_abatteuse_soft_stump_first,
                    "v81_croc_neighbors_only": cfg.v81_croc_neighbors_only,
                    "v81_alterations_cap": cfg.v81_alterations_cap,
                    "v81_essaim_cap": cfg.v81_essaim_cap,
                    "v81_vigie_opens_frontiers": cfg.v81_vigie_opens_frontiers,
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
                    "m11_1_violations": v81_summary.m11_1_violations,
                    "edited_tour_fin": ed.tour_fin,
                    "edited_cause_fin": ed.cause_fin,
                    "edited_score_arbres": ed.score_arbres,
                },
            }
        )

    return {
        "schema_version": "8.1.0",
        "description": (
            "Trajectoires témoins figées bit-à-bit du Cœur V8.1 scellé "
            "(V8.1-Blanc, 3-6J, miroirs chiraux, Double Horizon, 3 sondes §5 et leviers de contingence §6) sous B0."
        ),
        "cases": cases_out,
    }


def main() -> int:
    payload = build_reference_trajectories_v8_1()
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"generate_reference_trajectories_v8_1.py : OK ({len(payload['cases'])} cases -> {OUT_PATH})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
