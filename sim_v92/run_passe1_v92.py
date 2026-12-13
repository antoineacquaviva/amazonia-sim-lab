"""Orchestrateur multi-coeurs PyPy de l'Etape 3 / Passe 1 (Paliers 1..3, 12 couples & sonde 3 tactiques)."""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from campaigns.designs import ALL_394_ORIENTED_ASSISES
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
)
from engine.state import PEUPLE_DRAW_PRIORITY
from sim_v92.bot_v92 import AttentiveV92Agent
from sim_v92.engine_v92 import RandomLegalV92Agent, V92Agent, play_v92_game
from sim_v92.state_v92 import (
    COL_EVOL_2TAC,
    COL_EVOL_3TAC,
    V92Config,
    V92State,
)

EXP_SEED_PASSE1: int = 20261210
PEUPLES_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
FORMATS_N: tuple[int, ...] = (3, 4, 5, 6)
ASSISES_COUNT_BY_N: dict[int, int] = {3: 40, 4: 90, 5: 144, 6: 120}

MATERIAL_COUPLES: tuple[tuple[str, int, int], ...] = (
    ("P5_12233", 1, 2),
    ("P5_12233", 1, 3),
    ("P5_12233", 2, 3),
    ("P5_12233", 2, 4),
    ("P5_12333", 1, 2),
    ("P5_12333", 2, 3),
    ("P5_11333", 1, 2),
    ("P5_11333", 2, 3),
    ("P4_1233", 1, 2),
    ("P4_1233", 2, 3),
    ("P5_22223", 1, 2),
    ("P5_22223", 2, 3),
)

PROFILE_LABELS: dict[str, str] = {
    "P5_12233": "1-2-2-3-3 (5c, 11 arb.)",
    "P5_12333": "1-2-3-3-3 (5c, 12 arb.)",
    "P5_11333": "1-1-3-3-3 (5c, 11 arb.)",
    "P4_1233": "1-2-3-3 (4c, 9 arb.)",
    "P5_22223": "2-2-2-2-3 (5c, 11 arb. Decouv.)",
}


@dataclass(frozen=True, slots=True)
class ArmSpec:
    """Definition immuable d'un bras experimental de la Passe 1."""

    arm_id: str
    group: str
    palier: int
    etalon: bool
    three_tactics: bool
    ray_profile_id: str
    start_bull: int
    start_abat: int
    bot_mode: str
    is_core: bool


def _is_horaire(peuples: tuple[str, ...]) -> bool:
    n = len(peuples)
    idx_min = min(range(n), key=lambda i: PEUPLE_DRAW_PRIORITY[peuples[i]])
    p_next = peuples[(idx_min + 1) % n]
    p_prev = peuples[(idx_min - 1) % n]
    return PEUPLE_DRAW_PRIORITY[p_next] < PEUPLE_DRAW_PRIORITY[p_prev]


def _make_agent(bot_mode: str) -> V92Agent:
    if bot_mode == "RND":
        return RandomLegalV92Agent()
    if bot_mode == "OPEN":
        return AttentiveV92Agent(open_paravents=True)
    if bot_mode == "SILO":
        return AttentiveV92Agent(blind_all_paravents=True, silo_wave_snapshot=True)
    return AttentiveV92Agent()


def build_passe1_arms() -> list[ArmSpec]:
    """Construit les 65 bras apparies de la Passe 1."""
    arms: list[ArmSpec] = [
        ArmSpec(
            "P1_BLANC_P5_12233_23",
            "PALIERS",
            1,
            False,
            False,
            "P5_12233",
            2,
            3,
            "ATT",
            True,
        ),
        ArmSpec(
            "P2_BLANC_P5_12233_23",
            "PALIERS",
            2,
            False,
            False,
            "P5_12233",
            2,
            3,
            "ATT",
            True,
        ),
        ArmSpec(
            "P2_ETALON_P5_12233_23",
            "PALIERS",
            2,
            True,
            False,
            "P5_12233",
            2,
            3,
            "ATT",
            True,
        ),
    ]
    for prof, sb, sa in MATERIAL_COUPLES:
        arms.append(
            ArmSpec(
                f"P3_BLANC_{prof}_{sb}{sa}",
                "MATERIEL",
                3,
                False,
                False,
                prof,
                sb,
                sa,
                "ATT",
                True,
            )
        )
        arms.append(
            ArmSpec(
                f"P3_ETALON_{prof}_{sb}{sa}",
                "MATERIEL",
                3,
                True,
                False,
                prof,
                sb,
                sa,
                "ATT",
                True,
            )
        )
    for prof, sb, sa in MATERIAL_COUPLES:
        arms.append(
            ArmSpec(
                f"P3_OPEN_BLANC_{prof}_{sb}{sa}",
                "CONTROLE",
                3,
                False,
                False,
                prof,
                sb,
                sa,
                "OPEN",
                False,
            )
        )
        arms.append(
            ArmSpec(
                f"P3_SILO_BLANC_{prof}_{sb}{sa}",
                "CONTROLE",
                3,
                False,
                False,
                prof,
                sb,
                sa,
                "SILO",
                False,
            )
        )
    for prof, sb, sa in (
        ("P5_12233", 1, 2),
        ("P5_12233", 2, 3),
        ("P5_12333", 1, 2),
        ("P5_12333", 2, 3),
    ):
        arms.append(
            ArmSpec(
                f"P3_OPEN_ETALON_{prof}_{sb}{sa}",
                "CONTROLE",
                3,
                True,
                False,
                prof,
                sb,
                sa,
                "OPEN",
                False,
            )
        )
    for sb, sa in ((1, 2), (2, 3)):
        arms.append(
            ArmSpec(
                f"P3_RND_BLANC_P5_12233_{sb}{sa}",
                "CONTROLE",
                3,
                False,
                False,
                "P5_12233",
                sb,
                sa,
                "RND",
                False,
            )
        )
    for sb, sa in ((1, 2), (2, 3)):
        arms.append(
            ArmSpec(
                f"P3_3TAC_BLANC_P5_12233_{sb}{sa}",
                "SONDE_3TAC",
                3,
                False,
                True,
                "P5_12233",
                sb,
                sa,
                "ATT",
                True,
            )
        )
        arms.append(
            ArmSpec(
                f"P3_3TAC_ETALON_P5_12233_{sb}{sa}",
                "SONDE_3TAC",
                3,
                True,
                True,
                "P5_12233",
                sb,
                sa,
                "ATT",
                True,
            )
        )
        arms.append(
            ArmSpec(
                f"P3_3TAC_OPEN_BLANC_P5_12233_{sb}{sa}",
                "SONDE_3TAC",
                3,
                False,
                True,
                "P5_12233",
                sb,
                sa,
                "OPEN",
                False,
            )
        )
        arms.append(
            ArmSpec(
                f"P3_3TAC_SILO_BLANC_P5_12233_{sb}{sa}",
                "SONDE_3TAC",
                3,
                False,
                True,
                "P5_12233",
                sb,
                sa,
                "SILO",
                False,
            )
        )
    return arms


def _empty_n_bucket() -> dict[str, Any]:
    return {
        "games": 0,
        "ratio_ed_sum": 0.0,
        "ratio_ed_sq_sum": 0.0,
        "ratio_t7_sum": 0.0,
        "tour_ed_sum": 0.0,
        "ops_steps": [0.0, 0.0, 0.0, 0.0, 0.0],
        "insect_ops_sum": 0.0,
        "bga_pre_sum": 0.0,
        "bga_mid_sum": 0.0,
        "bga_turns_pt_sum": 0.0,
        "bga_atoms_pt_sum": 0.0,
        "tiles_t13_sum": 0.0,
        "tiles_tot_sum": 0.0,
        "c_t7": 0,
        "c_eveil": 0,
        "c_sommeil": 0,
        "c_both": 0,
        "no_h_games": 0,
        "no_h_sommeil": 0,
        "with_h_games": 0,
        "with_h_sommeil": 0,
        "gard_act_sum": 0.0,
        "gard_turns_sum": 0.0,
        "trigs": [0.0, 0.0, 0.0],
        "strikes_p1_sum": 0.0,
        "strikes_tot_sum": 0.0,
        "au_loin_act_sum": 0.0,
        "au_loin_cap_sum": 0.0,
        "ois_ch_sum": 0.0,
        "ois_diff_sum": 0.0,
        "felled_turns": [0.0] * 7,
        "pat_draws_sum": 0.0,
        "pat_sanc_sum": 0.0,
        "pat_dism_sum": 0.0,
        "sab_inf_sum": 0.0,
        "sab_res_sum": 0.0,
        "duel_sum": 0.0,
        "tamb_sum": 0.0,
        "envol_sum": 0.0,
        "trap_trig_sum": 0.0,
        "reve_der_sum": 0.0,
        "reve_eto_sum": 0.0,
        "hor_games": 0,
        "hor_ratio_sum": 0.0,
        "anti_games": 0,
        "anti_ratio_sum": 0.0,
        "p_games": {p: 0 for p in PEUPLES_ORDER},
        "p_team_sum": {p: 0.0 for p in PEUPLES_ORDER},
        "p_ray_sum": {p: 0.0 for p in PEUPLES_ORDER},
    }


def _run_chunk(
    task: tuple[ArmSpec, int, int, dict[int, int]],
) -> dict[int, dict[str, Any]]:
    arm, idx_start, idx_end, reps_by_n = task
    buckets: dict[int, dict[str, Any]] = {n: _empty_n_bucket() for n in FORMATS_N}

    for a_idx in range(idx_start, idx_end):
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        hor = _is_horaire(peuples)
        has_h = "H" in peuples
        n_reps = reps_by_n[n]
        b = buckets[n]

        for rep_local in range(n_reps):
            rep_id = a_idx * 100 + rep_local
            cfg = V92Config(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_PASSE1,
                rep_id=rep_id,
                palier=arm.palier,
                etalon=arm.etalon,
                three_tactics=arm.three_tactics,
                ray_profile_id=arm.ray_profile_id,
                start_bull_pos=arm.start_bull,
                start_abat_pos=arm.start_abat,
                continue_after_early_victory=True,
            )
            st = V92State(cfg)
            ag = _make_agent(arm.bot_mode)
            step_check = rep_local == 0
            go_t7 = play_v92_game(st, ag, check_invariants=step_check)
            if not step_check:
                errs = st.audit_invariants()
                if errs:
                    raise AssertionError(
                        f"Invariant final viole ({arm.arm_id}): {errs}"
                    )

            m = st.metrics
            snap = m.ed_snapshot
            if snap is not None:
                ratio_ed = float(snap["ratio_arbres"])
                tour_ed = int(snap["tour_fin"])
                cause_ed = str(snap["cause_fin"])
                ops_ed: list[int] = list(snap["phys_ops_by_step"])
                bga_t_ed = int(snap["bga_seq_player_turns"])
                bga_a_ed = int(snap["bga_seq_atomic_decisions"])
                g_act_ed = int(snap["gardien_activations_total"])
                g_trn_ed = int(snap["gardien_active_turns_total"])
                ray_trees_ed: list[int] = list(snap["trees_by_ray"])
            else:
                ratio_ed = go_t7.ratio_arbres
                tour_ed = go_t7.tour_fin
                cause_ed = go_t7.cause_fin
                ops_ed = list(m.phys_ops_by_step)
                bga_t_ed = m.bga_seq_player_turns
                bga_a_ed = m.bga_seq_atomic_decisions
                g_act_ed = m.gardien_activations_total
                g_trn_ed = m.gardien_active_turns_total
                ray_trees_ed = [sum(row) for row in st.arbres]

            b["games"] += 1
            b["ratio_ed_sum"] += ratio_ed
            b["ratio_ed_sq_sum"] += ratio_ed * ratio_ed
            b["ratio_t7_sum"] += go_t7.ratio_arbres
            b["tour_ed_sum"] += float(tour_ed)
            for i in range(5):
                b["ops_steps"][i] += float(ops_ed[i])
            b["insect_ops_sum"] += float(m.insect_ops)
            b["bga_pre_sum"] += float(m.bga_pre_silence_pauses)
            b["bga_mid_sum"] += float(m.bga_mid_strike_interrupts)
            b["bga_turns_pt_sum"] += float(bga_t_ed) / float(tour_ed)
            b["bga_atoms_pt_sum"] += float(bga_a_ed) / float(tour_ed)
            b["tiles_t13_sum"] += float(m.tiles_built_t1_t3)
            b["tiles_tot_sum"] += float(m.tiles_built_total)

            is_som = cause_ed in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
            if cause_ed == CAUSE_TOUR_7:
                b["c_t7"] += 1
            elif cause_ed == CAUSE_EVEIL_FORET:
                b["c_eveil"] += 1
            elif cause_ed == CAUSE_SOMMEIL_PATRON:
                b["c_sommeil"] += 1
            elif cause_ed == CAUSE_SOMMEIL_AND_EVEIL:
                b["c_both"] += 1

            if has_h:
                b["with_h_games"] += 1
                if is_som:
                    b["with_h_sommeil"] += 1
            else:
                b["no_h_games"] += 1
                if is_som:
                    b["no_h_sommeil"] += 1

            b["gard_act_sum"] += float(g_act_ed)
            b["gard_turns_sum"] += float(g_trn_ed)
            for i in range(3):
                b["trigs"][i] += float(m.trigger_events_by_type[i])
            b["strikes_p1_sum"] += float(m.strikes_on_p1)
            b["strikes_tot_sum"] += float(m.total_strikes)
            b["au_loin_act_sum"] += float(m.au_loin_activations)
            b["au_loin_cap_sum"] += float(m.au_loin_capped_by_dr)
            b["ois_ch_sum"] += float(m.oiseau_2dice_choices)
            b["ois_diff_sum"] += float(m.oiseau_2dice_diff_tactic)
            for t_i in range(7):
                b["felled_turns"][t_i] += float(m.trees_felled_by_turn[t_i])

            b["pat_draws_sum"] += float(m.patron_draws)
            b["pat_sanc_sum"] += float(m.patron_sanctions)
            b["pat_dism_sum"] += float(m.patron_dismantles)
            b["sab_inf_sum"] += float(m.saboteurs_infiltrated)
            b["sab_res_sum"] += float(m.saboteurs_resolved)
            b["duel_sum"] += float(m.duel_uses)
            b["tamb_sum"] += float(m.tambour_uses)
            b["envol_sum"] += float(m.envol_uses)
            b["trap_trig_sum"] += float(m.r_traps_triggered)
            b["reve_der_sum"] += float(m.reve_derive_count)
            b["reve_eto_sum"] += float(m.reve_etouff_count)

            if hor:
                b["hor_games"] += 1
                b["hor_ratio_sum"] += ratio_ed
            else:
                b["anti_games"] += 1
                b["anti_ratio_sum"] += ratio_ed

            tpr = float(cfg.trees_per_ray)
            for seat_i, p_code in enumerate(peuples):
                b["p_games"][p_code] += 1
                b["p_team_sum"][p_code] += ratio_ed
                b["p_ray_sum"][p_code] += float(ray_trees_ed[seat_i]) / tpr

    return buckets


def _merge_and_summarize(
    arm: ArmSpec, parts: list[dict[int, dict[str, Any]]]
) -> dict[str, Any]:
    merged: dict[int, dict[str, Any]] = {n: _empty_n_bucket() for n in FORMATS_N}
    scalar_keys = (
        "games",
        "ratio_ed_sum",
        "ratio_ed_sq_sum",
        "ratio_t7_sum",
        "tour_ed_sum",
        "insect_ops_sum",
        "bga_pre_sum",
        "bga_mid_sum",
        "bga_turns_pt_sum",
        "bga_atoms_pt_sum",
        "tiles_t13_sum",
        "tiles_tot_sum",
        "c_t7",
        "c_eveil",
        "c_sommeil",
        "c_both",
        "no_h_games",
        "no_h_sommeil",
        "with_h_games",
        "with_h_sommeil",
        "gard_act_sum",
        "gard_turns_sum",
        "strikes_p1_sum",
        "strikes_tot_sum",
        "au_loin_act_sum",
        "au_loin_cap_sum",
        "ois_ch_sum",
        "ois_diff_sum",
        "pat_draws_sum",
        "pat_sanc_sum",
        "pat_dism_sum",
        "sab_inf_sum",
        "sab_res_sum",
        "duel_sum",
        "tamb_sum",
        "envol_sum",
        "trap_trig_sum",
        "reve_der_sum",
        "reve_eto_sum",
        "hor_games",
        "hor_ratio_sum",
        "anti_games",
        "anti_ratio_sum",
    )
    for part in parts:
        for n in FORMATS_N:
            dst = merged[n]
            src = part[n]
            for k in scalar_keys:
                dst[k] += src[k]
            for i in range(5):
                dst["ops_steps"][i] += src["ops_steps"][i]
            for i in range(3):
                dst["trigs"][i] += src["trigs"][i]
            for i in range(7):
                dst["felled_turns"][i] += src["felled_turns"][i]
            for p in PEUPLES_ORDER:
                dst["p_games"][p] += src["p_games"][p]
                dst["p_team_sum"][p] += src["p_team_sum"][p]
                dst["p_ray_sum"][p] += src["p_ray_sum"][p]

    by_n: dict[str, dict[str, Any]] = {}
    for n in FORMATS_N:
        b = merged[n]
        g = max(1, int(b["games"]))
        mean_r = b["ratio_ed_sum"] / g
        var_r = max(0.0, (b["ratio_ed_sq_sum"] / g) - (mean_r * mean_r))
        se_pct = 100.0 * math.sqrt(var_r / g)
        ops_st = [b["ops_steps"][i] / g for i in range(5)]
        g_rate = (
            b["gard_act_sum"] / b["gard_turns_sum"] if b["gard_turns_sum"] > 0 else 0.0
        )
        hor_pct = 100.0 * b["hor_ratio_sum"] / max(1, b["hor_games"])
        anti_pct = 100.0 * b["anti_ratio_sum"] / max(1, b["anti_games"])
        by_n[str(n)] = {
            "games": int(b["games"]),
            "pct_ed": round(100.0 * mean_r, 2),
            "se_pct": round(se_pct, 2),
            "pct_t7": round(100.0 * b["ratio_t7_sum"] / g, 2),
            "tour_fin": round(b["tour_ed_sum"] / g, 2),
            "ops_total": round(sum(ops_st), 1),
            "ops_steps": [round(x, 1) for x in ops_st],
            "insect_ops": round(b["insect_ops_sum"] / g, 1),
            "bga_pre_pauses": round(b["bga_pre_sum"] / g, 3),
            "bga_seq_pt": round(b["bga_turns_pt_sum"] / g, 2),
            "bga_atoms_pt": round(b["bga_atoms_pt_sum"] / g, 2),
            "tiles_t13": round(b["tiles_t13_sum"] / g, 2),
            "tiles_tot": round(b["tiles_tot_sum"] / g, 2),
            "gard_rate": round(g_rate, 3),
            "sym_diff_pt": round(hor_pct - anti_pct, 2),
            "felled_turns": [round(b["felled_turns"][i] / g, 2) for i in range(7)],
            "pat_sanc": round(b["pat_sanc_sum"] / g, 2),
            "pat_draws": round(b["pat_draws_sum"] / g, 2),
            "pat_dism": round(b["pat_dism_sum"] / g, 2),
            "strikes_p1_pct": round(
                100.0 * b["strikes_p1_sum"] / max(1.0, b["strikes_tot_sum"]), 1
            ),
            "au_loin_cap_pct": round(
                100.0 * b["au_loin_cap_sum"] / max(1.0, b["au_loin_act_sum"]), 1
            ),
            "au_loin_act": round(b["au_loin_act_sum"] / g, 2),
            "ois_diff_pct": round(
                100.0 * b["ois_diff_sum"] / max(1.0, b["ois_ch_sum"]), 1
            ),
            "pct_t7_end": round(100.0 * b["c_t7"] / g, 1),
            "pct_eveil": round(100.0 * b["c_eveil"] / g, 1),
            "pct_sommeil": round(100.0 * b["c_sommeil"] / g, 1),
            "pct_both": round(100.0 * b["c_both"] / g, 1),
            "no_h_som_pct": round(
                100.0 * b["no_h_sommeil"] / max(1, b["no_h_games"]), 2
            ),
            "with_h_som_pct": round(
                100.0 * b["with_h_sommeil"] / max(1, b["with_h_games"]), 2
            ),
        }

    def _w394(field: str) -> float:
        return (
            sum(ASSISES_COUNT_BY_N[n] * float(by_n[str(n)][field]) for n in FORMATS_N)
            / 394.0
        )

    def _equi(field: str) -> float:
        return sum(float(by_n[str(n)][field]) for n in FORMATS_N) / 4.0

    tot_games = sum(int(merged[n]["games"]) for n in FORMATS_N)
    tot_g_act = sum(
        ASSISES_COUNT_BY_N[n] * (merged[n]["gard_act_sum"] / max(1, merged[n]["games"]))
        for n in FORMATS_N
    )
    tot_g_trn = sum(
        ASSISES_COUNT_BY_N[n]
        * (merged[n]["gard_turns_sum"] / max(1, merged[n]["games"]))
        for n in FORMATS_N
    )
    gard_rate_all = tot_g_act / tot_g_trn if tot_g_trn > 0 else 0.0
    g3 = float(by_n["3"]["gard_rate"])
    g6 = float(by_n["6"]["gard_rate"])
    gard_ratio_6_3 = (g6 / g3) if g3 > 0.0 else 0.0

    ops_steps_394 = [
        round(
            sum(
                ASSISES_COUNT_BY_N[n] * float(by_n[str(n)]["ops_steps"][i])
                for n in FORMATS_N
            )
            / 394.0,
            1,
        )
        for i in range(5)
    ]
    felled_394 = [
        round(
            sum(
                ASSISES_COUNT_BY_N[n] * float(by_n[str(n)]["felled_turns"][i])
                for n in FORMATS_N
            )
            / 394.0,
            2,
        )
        for i in range(7)
    ]

    peuples_team: dict[str, float] = {}
    peuples_ray: dict[str, float] = {}
    for p in PEUPLES_ORDER:
        w_t = 0.0
        w_r = 0.0
        w_c = 0.0
        for n in FORMATS_N:
            pg = merged[n]["p_games"][p]
            if pg > 0:
                weight = float(ASSISES_COUNT_BY_N[n]) * (float(n) / 6.0)
                w_t += weight * (100.0 * merged[n]["p_team_sum"][p] / pg)
                w_r += weight * (100.0 * merged[n]["p_ray_sum"][p] / pg)
                w_c += weight
        peuples_team[p] = round(w_t / max(1.0, w_c), 2)
        peuples_ray[p] = round(w_r / max(1.0, w_c), 2)

    tot_no_h_som = sum(int(merged[n]["no_h_sommeil"]) for n in FORMATS_N)
    tot_no_h_g = sum(int(merged[n]["no_h_games"]) for n in FORMATS_N)
    tot_wh_som = sum(int(merged[n]["with_h_sommeil"]) for n in FORMATS_N)
    tot_wh_g = sum(int(merged[n]["with_h_games"]) for n in FORMATS_N)

    tot_au_act = sum(merged[n]["au_loin_act_sum"] for n in FORMATS_N)
    tot_au_cap = sum(merged[n]["au_loin_cap_sum"] for n in FORMATS_N)
    tot_ois_ch = sum(merged[n]["ois_ch_sum"] for n in FORMATS_N)
    tot_ois_df = sum(merged[n]["ois_diff_sum"] for n in FORMATS_N)
    tot_st_p1 = sum(merged[n]["strikes_p1_sum"] for n in FORMATS_N)
    tot_st_all = sum(merged[n]["strikes_tot_sum"] for n in FORMATS_N)

    def _acc_394(key: str) -> float:
        return round(
            sum(
                ASSISES_COUNT_BY_N[n] * (merged[n][key] / max(1, merged[n]["games"]))
                for n in FORMATS_N
            )
            / 394.0,
            2,
        )

    return {
        "spec": asdict(arm),
        "games": tot_games,
        "pct_394": round(_w394("pct_ed"), 2),
        "pct_equi": round(_equi("pct_ed"), 2),
        "pct_t7_394": round(_w394("pct_t7"), 2),
        "pct_by_n": {str(n): by_n[str(n)]["pct_ed"] for n in FORMATS_N},
        "se_by_n": {str(n): by_n[str(n)]["se_pct"] for n in FORMATS_N},
        "tour_fin_394": round(_w394("tour_fin"), 2),
        "ops_total_394": round(_w394("ops_total"), 1),
        "ops_steps_394": ops_steps_394,
        "insect_ops_394": round(_w394("insect_ops"), 1),
        "bga_pre_394": round(_w394("bga_pre_pauses"), 3),
        "bga_seq_pt_394": round(_w394("bga_seq_pt"), 2),
        "bga_atoms_pt_394": round(_w394("bga_atoms_pt"), 2),
        "tiles_t13_394": round(_w394("tiles_t13"), 2),
        "tiles_t13_3j": by_n["3"]["tiles_t13"],
        "tiles_tot_394": round(_w394("tiles_tot"), 2),
        "sym_diff_394": round(_w394("sym_diff_pt"), 2),
        "gard_rate_all": round(gard_rate_all, 3),
        "gard_rate_3j": g3,
        "gard_rate_6j": g6,
        "gard_ratio_6_3": round(gard_ratio_6_3, 2),
        "ends_394": {
            "t7": round(_w394("pct_t7_end"), 1),
            "eveil": round(_w394("pct_eveil"), 1),
            "sommeil": round(_w394("pct_sommeil"), 1),
            "both": round(_w394("pct_both"), 1),
        },
        "sommeil_no_h_pct": round(100.0 * tot_no_h_som / max(1, tot_no_h_g), 2),
        "sommeil_with_h_pct": round(100.0 * tot_wh_som / max(1, tot_wh_g), 2),
        "strikes_p1_pct": round(100.0 * tot_st_p1 / max(1.0, tot_st_all), 1),
        "au_loin_act_394": _acc_394("au_loin_act_sum"),
        "au_loin_cap_pct": round(100.0 * tot_au_cap / max(1.0, tot_au_act), 1),
        "ois_diff_pct": round(100.0 * tot_ois_df / max(1.0, tot_ois_ch), 1),
        "felled_turns_394": felled_394,
        "patron_394": {
            "draws": _acc_394("pat_draws_sum"),
            "sanctions": _acc_394("pat_sanc_sum"),
            "dismantles": _acc_394("pat_dism_sum"),
        },
        "acc_394": {
            "sab_inf": _acc_394("sab_inf_sum"),
            "sab_res": _acc_394("sab_res_sum"),
            "duel": _acc_394("duel_sum"),
            "tambour": _acc_394("tamb_sum"),
            "envol": _acc_394("envol_sum"),
            "trap_trig": _acc_394("trap_trig_sum"),
            "reve_der": _acc_394("reve_der_sum"),
            "reve_eto": _acc_394("reve_eto_sum"),
        },
        "peuples_team": peuples_team,
        "peuples_ray": peuples_ray,
        "peuples_spread_team": round(
            max(peuples_team.values()) - min(peuples_team.values()), 2
        ),
    }


def _oiseau_theoretical_diff_by_turn(three_tactics: bool) -> list[float]:
    table = COL_EVOL_3TAC if three_tactics else COL_EVOL_2TAC
    rates: list[float] = []
    for turn_1_7 in range(1, 8):
        n_flip = turn_1_7 - 1
        tacs = [table[col_c][1 if (col_c - 1) < n_flip else 0] for col_c in range(1, 7)]
        diff_pairs = sum(
            1 for d1 in range(6) for d2 in range(6) if d1 != d2 and tacs[d1] != tacs[d2]
        )
        rates.append(round(100.0 * diff_pairs / 30.0, 1))
    return rates


def generate_markdown_report(
    results: dict[str, dict[str, Any]], elapsed_sec: float, n_workers: int
) -> str:
    tot_games = sum(int(v["games"]) for v in results.values())
    b_vol = (
        f"- **Volume execute** : **{tot_games:,} parties** appariees (graine CRN `{EXP_SEED_PASSE1}`) "
        f"sur les **394 configurations orientees** (3 a 6 joueurs), **0 violation d'invariant**."
    )
    b_exec = (
        f"- **Execution** : {len(results)} bras sur {n_workers} workers PyPy 3.11 en "
        f"**{elapsed_sec:.1f} s** ({tot_games / max(1.0, elapsed_sec):.0f} parties/s)."
    )
    b_cib = (
        "- **Cibles Referentiel Etape 2 (bonne equipe attentive muette)** : "
        "**40 % a 48 %** d'arbres sauves sur le Coeur a blanc (autour de 43-45 %), "
        "**58 % a 66 %** avec les **30 tuiles etalons** ; **<= 450 gestes** a blanc (**<= 520** etalon) ; "
        "**0 pause avant silence** et **<= 3,0 pauses BGA/tour** a blanc (**<= 5,0** etalon) ; "
        "symetrie horaire/antihoraire **<= 0,50 pt** ; Gardiens **0,60 a 1,40 act./tour** (ratio 6J/3J **0,80 a 1,25**)."
    )
    lines: list[str] = [
        "# Rapport Etape 3 / Passe 1 - Paliers d'allegement, calibrage materiel & sonde 3 tactiques",
        "",
        b_vol,
        b_exec,
        b_cib,
        "",
        "---",
        "",
        "## 1. Trajectoire causale : Temoin 9.0 -> Palier 1 -> Palier 2 -> Palier 3 (depart 2, 3)",
        "",
        "| Palier & Banc | Survie 394 | Equi 3..6J | 3J | 4J | 5J | 6J | Gestes | Pauses pre-sil. | Pauses BGA/t | Tuiles T1-3 | Eveil / Sommeil |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        "| **Temoin V9.0 (40 188 p.)** | **52,55 %** | - | - | - | - | - | **404,0** | > 0 (Vigie) | - | - | Ref. verrouillee |",
    ]

    chain_ids = (
        ("P1_BLANC_P5_12233_23", "Palier 1 - Coeur a blanc"),
        ("P2_BLANC_P5_12233_23", "Palier 2 - Coeur a blanc"),
        ("P3_BLANC_P5_12233_23", "Palier 3 - Coeur a blanc"),
        ("P2_ETALON_P5_12233_23", "Palier 2 - 30 tuiles etalons"),
        ("P3_ETALON_P5_12233_23", "Palier 3 - 30 tuiles etalons"),
    )
    for aid, label in chain_ids:
        r = results[aid]
        pbn = r["pct_by_n"]
        ev = r["ends_394"]["eveil"] + r["ends_394"]["both"]
        so = r["ends_394"]["sommeil"] + r["ends_394"]["both"]
        lines.append(
            f"| **{label}** | **{r['pct_394']:.2f} %** | {r['pct_equi']:.2f} % | "
            f"{pbn['3']:.1f} % | {pbn['4']:.1f} % | {pbn['5']:.1f} % | {pbn['6']:.1f} % | "
            f"{r['ops_total_394']:.1f} | {r['bga_pre_394']:.2f} | {r['bga_seq_pt_394']:.2f} | "
            f"{r['tiles_t13_394']:.2f} | {ev:.1f} % / {so:.1f} % |"
        )

    lines.extend(
        [
            "",
            "**Ventilation des gestes physiques par etape (Palier 3, depart 2-3) :**",
        ]
    )
    for aid, label in (
        ("P3_BLANC_P5_12233_23", "Palier 3 Blanc (2,3)"),
        ("P3_ETALON_P5_12233_23", "Palier 3 Etalon (2,3)"),
    ):
        st_ops = results[aid]["ops_steps_394"]
        lines.append(
            f"- **{label}** ({results[aid]['ops_total_394']:.1f} gestes, dont Essaim {results[aid]['insect_ops_394']:.1f}) : "
            f"E1 Menace `{st_ops[0]}` | E2 Pose `{st_ops[1]}` | E3 Constr. `{st_ops[2]}` | "
            f"E4 Parcours 1->6 `{st_ops[3]}` | E5 Accalmie & Menage `{st_ops[4]}`."
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Balayage materiel croise sur le Palier 3 (12 couples profil x depart, 2 tactiques)",
            "",
            "| Profil de rayon | Depart (Bull, Abat) | Blanc (394 / Equi) | Etalon (394 / Equi) | Gain Etalon | 3J Blanc / Etalon | Plafond Ouvert (ecart) | Gain coord. 3J (Att-Silo) | Tuiles T1-3 (B / E) | Frappes case 1 | Gestes (B / E) | Pauses BGA/t (B / E) | Cible 40-48 / 58-66 |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )

    for prof, sb, sa in MATERIAL_COUPLES:
        rb = results[f"P3_BLANC_{prof}_{sb}{sa}"]
        re = results[f"P3_ETALON_{prof}_{sb}{sa}"]
        ro = results[f"P3_OPEN_BLANC_{prof}_{sb}{sa}"]
        rs = results[f"P3_SILO_BLANC_{prof}_{sb}{sa}"]
        b394 = float(rb["pct_394"])
        e394 = float(re["pct_394"])
        gain_et = e394 - b394
        gap_open = float(ro["pct_394"]) - b394
        coord_3j = float(rb["pct_by_n"]["3"]) - float(rs["pct_by_n"]["3"])
        ok_b = 40.0 <= b394 <= 48.0
        ok_e = 58.0 <= e394 <= 66.0
        verdict = (
            "OUI (B+E)"
            if (ok_b and ok_e)
            else ("Blanc seul" if ok_b else ("Etalon seul" if ok_e else "Hors cible"))
        )
        lines.append(
            f"| {PROFILE_LABELS[prof]} | **({sb}, {sa})** | "
            f"**{b394:.1f} %** / {rb['pct_equi']:.1f} % | "
            f"**{e394:.1f} %** / {re['pct_equi']:.1f} % | "
            f"+{gain_et:.1f} pt | {rb['pct_by_n']['3']:.1f} % / {re['pct_by_n']['3']:.1f} % | "
            f"{ro['pct_394']:.1f} % (+{gap_open:.1f}) | +{coord_3j:.1f} pt | "
            f"{rb['tiles_t13_394']:.2f} / {re['tiles_t13_394']:.2f} | "
            f"{rb['strikes_p1_pct']:.1f} % | "
            f"{rb['ops_total_394']:.0f} / {re['ops_total_394']:.0f} | "
            f"{rb['bga_seq_pt_394']:.2f} / {re['bga_seq_pt_394']:.2f} | **{verdict}** |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Symetrie horaire/antihoraire, regularite des Gardiens & controle du Sommeil sans Humains",
            "",
            "| Bras Etalon / Blanc | Symetrie Hor.-Antihor. | Gardiens act./tour (cible 0,6-1,4) | Gardiens 3J -> 6J | Ratio echelle 6J/3J (cible 0,8-1,25) | Sommeil sans H / avec H |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
    )

    check_ids = [
        "P3_BLANC_P5_12233_12",
        "P3_ETALON_P5_12233_12",
        "P3_BLANC_P5_12233_23",
        "P3_ETALON_P5_12233_23",
        "P3_BLANC_P5_12333_12",
        "P3_ETALON_P5_12333_12",
        "P3_BLANC_P5_12333_23",
        "P3_ETALON_P5_12333_23",
        "P3_BLANC_P5_11333_12",
        "P3_ETALON_P5_11333_12",
        "P3_BLANC_P4_1233_12",
        "P3_ETALON_P4_1233_12",
        "P3_BLANC_P5_22223_12",
        "P3_ETALON_P5_22223_12",
    ]
    for aid in check_ids:
        r = results[aid]
        lines.append(
            f"| `{aid}` | {r['sym_diff_394']:+.2f} pt | **{r['gard_rate_all']:.2f}** | "
            f"{r['gard_rate_3j']:.2f} -> {r['gard_rate_6j']:.2f} | **{r['gard_ratio_6_3']:.2f}** | "
            f"{r['sommeil_no_h_pct']:.2f} % / {r['sommeil_with_h_pct']:.2f} % |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Equite des 6 Peuples et usage des accessoires (Palier 3)",
            "",
            "| Configuration | M (eq / ray) | R (eq / ray) | O (eq / ray) | H (eq / ray) | E (eq / ray) | I (eq / ray) | Amplitude equipe | Accessoires / partie (Duel, Piege, Envol, Tamb., Sab.) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid in (
        "P3_BLANC_P5_12233_12",
        "P3_ETALON_P5_12233_12",
        "P3_BLANC_P5_12233_23",
        "P3_ETALON_P5_12233_23",
        "P3_BLANC_P5_12333_12",
        "P3_ETALON_P5_12333_12",
        "P3_3TAC_BLANC_P5_12233_12",
        "P3_3TAC_ETALON_P5_12233_12",
    ):
        r = results[aid]
        pt = r["peuples_team"]
        pr = r["peuples_ray"]
        ac = r["acc_394"]
        acc_s = (
            f"D={ac['duel']:.1f}, P={ac['trap_trig']:.1f}, Env={ac['envol']:.1f}, "
            f"T={ac['tambour']:.1f}, Sab={ac['sab_res']:.1f}"
        )
        lines.append(
            f"| `{aid}` | {pt['M']:.1f}/{pr['M']:.1f} | {pt['R']:.1f}/{pr['R']:.1f} | "
            f"{pt['O']:.1f}/{pr['O']:.1f} | {pt['H']:.1f}/{pr['H']:.1f} | "
            f"{pt['E']:.1f}/{pr['E']:.1f} | {pt['I']:.1f}/{pr['I']:.1f} | "
            f"**{r['peuples_spread_team']:.2f} pt** | {acc_s} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 5. Sonde comparative : 2 tactiques (Devant / Sur place) vs 3 tactiques (+ Au loin)",
            "",
            "| Systeme & Depart (profil 1-2-2-3-3) | Survie 394 (Equi) | Survie 3J | Ecart Ouvert - Muet | Sanctions Patron (dism.) | 2 des Oiseaux : tactiques distinctes | Au loin bride par DR | Frappes case 1 | Gestes |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    probe_rows = (
        (
            "2 tactiques - Blanc (1,2)",
            "P3_BLANC_P5_12233_12",
            "P3_OPEN_BLANC_P5_12233_12",
        ),
        (
            "3 tactiques - Blanc (1,2)",
            "P3_3TAC_BLANC_P5_12233_12",
            "P3_3TAC_OPEN_BLANC_P5_12233_12",
        ),
        (
            "2 tactiques - Etalon (1,2)",
            "P3_ETALON_P5_12233_12",
            "P3_OPEN_ETALON_P5_12233_12",
        ),
        ("3 tactiques - Etalon (1,2)", "P3_3TAC_ETALON_P5_12233_12", ""),
        (
            "2 tactiques - Blanc (2,3)",
            "P3_BLANC_P5_12233_23",
            "P3_OPEN_BLANC_P5_12233_23",
        ),
        (
            "3 tactiques - Blanc (2,3)",
            "P3_3TAC_BLANC_P5_12233_23",
            "P3_3TAC_OPEN_BLANC_P5_12233_23",
        ),
        (
            "2 tactiques - Etalon (2,3)",
            "P3_ETALON_P5_12233_23",
            "P3_OPEN_ETALON_P5_12233_23",
        ),
        ("3 tactiques - Etalon (2,3)", "P3_3TAC_ETALON_P5_12233_23", ""),
    )
    for label, aid, open_id in probe_rows:
        r = results[aid]
        gap_s = (
            f"+{float(results[open_id]['pct_394']) - float(r['pct_394']):.2f} pt"
            if open_id
            else "-"
        )
        pat = r["patron_394"]
        au_s = (
            f"{r['au_loin_cap_pct']:.1f} % ({r['au_loin_act_394']:.2f} act.)"
            if r["spec"]["three_tactics"]
            else "-"
        )
        lines.append(
            f"| **{label}** | **{r['pct_394']:.2f} %** ({r['pct_equi']:.2f} %) | "
            f"**{r['pct_by_n']['3']:.2f} %** | {gap_s} | "
            f"{pat['sanctions']:.2f} ({pat['dismantles']:.2f}) | "
            f"**{r['ois_diff_pct']:.1f} %** | {au_s} | "
            f"{r['strikes_p1_pct']:.1f} % | {r['ops_total_394']:.1f} |"
        )

    th_2tac = _oiseau_theoretical_diff_by_turn(False)
    th_3tac = _oiseau_theoretical_diff_by_turn(True)
    lines.extend(
        [
            "",
            "**Variete tactique theorique des 2 des Oiseaux (hors doubles) du Tour 1 au Tour 7 :**",
            "- **2 tactiques (pivot col. 5)** : "
            + " | ".join(f"T{i + 1}: `{th_2tac[i]} %`" for i in range(7)),
            "- **3 tactiques (pivots col. 2 & 5)** : "
            + " | ".join(f"T{i + 1}: `{th_3tac[i]} %`" for i in range(7)),
            "",
            "**Courbe d'attrition moyenne (arbres abattus par tour, T1 -> T7) :**",
        ]
    )
    for aid in (
        "P3_BLANC_P5_12233_12",
        "P3_3TAC_BLANC_P5_12233_12",
        "P3_BLANC_P5_12233_23",
        "P3_3TAC_BLANC_P5_12233_23",
        "P3_BLANC_P5_12333_12",
    ):
        ft = results[aid]["felled_turns_394"]
        ft_s = " | ".join(f"T{i + 1}: `{ft[i]:.2f}`" for i in range(7))
        lines.append(f"- `{aid}` : {ft_s}")

    lines.append("")
    return "\n".join(lines)


def build_compact_digest(
    results: dict[str, dict[str, Any]], elapsed_sec: float, n_workers: int
) -> dict[str, Any]:
    compact_arms: dict[str, Any] = {}
    for aid, r in results.items():
        sp = r["spec"]
        entry: dict[str, Any] = {
            "g": r["games"],
            "pal": sp["palier"],
            "et": sp["etalon"],
            "3t": sp["three_tactics"],
            "prof": sp["ray_profile_id"],
            "st": [sp["start_bull"], sp["start_abat"]],
            "bot": sp["bot_mode"],
            "p394": r["pct_394"],
            "pequi": r["pct_equi"],
            "pt7": r["pct_t7_394"],
            "pn": r["pct_by_n"],
            "ops": r["ops_total_394"],
            "bga_pre": r["bga_pre_394"],
            "bga_pt": r["bga_seq_pt_394"],
            "t13": r["tiles_t13_394"],
            "ttot": r["tiles_tot_394"],
            "sym": r["sym_diff_394"],
            "gr": [r["gard_rate_all"], r["gard_ratio_6_3"]],
            "ends": r["ends_394"],
            "som_h": [r["sommeil_no_h_pct"], r["sommeil_with_h_pct"]],
            "p1_pct": r["strikes_p1_pct"],
            "ois_df": r["ois_diff_pct"],
            "pat": [r["patron_394"]["sanctions"], r["patron_394"]["dismantles"]],
        }
        if sp["bot_mode"] == "ATT":
            entry["ops_st"] = r["ops_steps_394"]
            entry["felled"] = r["felled_turns_394"]
            entry["p_team"] = r["peuples_team"]
            entry["p_ray"] = r["peuples_ray"]
            entry["acc"] = r["acc_394"]
        if sp["three_tactics"]:
            entry["au_loin"] = [r["au_loin_act_394"], r["au_loin_cap_pct"]]
        compact_arms[aid] = entry

    return {
        "campagne": "Etape 3 - Passe 1 (Paliers 1..3, 12 couples materiels & sonde 3 tactiques)",
        "exp_seed": EXP_SEED_PASSE1,
        "temoin_v90": {"pct_394": 52.55, "ops_total": 404.0, "games": 40188},
        "cibles_etape2": {
            "blanc_pct": [40.0, 48.0],
            "etalon_pct": [58.0, 66.0],
            "ops_max": [450, 520],
            "bga_pauses_max": [3.0, 5.0],
            "sym_max_pt": 0.5,
            "gardien_rate": [0.6, 1.4],
            "gardien_ratio_6_3": [0.8, 1.25],
        },
        "total_games": sum(int(v["games"]) for v in results.values()),
        "workers": n_workers,
        "elapsed_sec": round(elapsed_sec, 1),
        "oiseau_2des_theorique_t1_t7": {
            "2_tactiques": _oiseau_theoretical_diff_by_turn(False),
            "3_tactiques": _oiseau_theoretical_diff_by_turn(True),
        },
        "arms": compact_arms,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    arms = build_passe1_arms()
    if args.smoke:
        arms = arms[:4]

    tmp_dir = Path(".tmp_runs")
    rap_dir = Path("data/rapports")
    dig_dir = Path("data/digests_executifs")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    ckpt_path = tmp_dir / (
        "passe1_v92_smoke_ckpt.json" if args.smoke else "passe1_v92_checkpoint.json"
    )
    results: dict[str, dict[str, Any]] = {}
    if ckpt_path.exists() and not args.reset and not args.smoke:
        results = json.loads(ckpt_path.read_text(encoding="utf-8"))
        print(f"Reprise checkpoint : {len(results)}/{len(arms)} bras deja calcules.")

    n_assises = 40 if args.smoke else len(ALL_394_ORIENTED_ASSISES)
    n_chunks = max(1, min(n_assises, args.workers * 2))
    step = (n_assises + n_chunks - 1) // n_chunks
    slices = [
        (c * step, min(n_assises, (c + 1) * step))
        for c in range(n_chunks)
        if c * step < n_assises
    ]

    t_start = time.perf_counter()
    done_games = 0
    with multiprocessing.Pool(processes=args.workers) as pool:
        for idx_a, arm in enumerate(arms, 1):
            if arm.arm_id in results:
                continue
            if args.smoke:
                reps_map = {3: 1, 4: 1, 5: 1, 6: 1}
            elif arm.is_core:
                reps_map = {3: 8, 4: 4, 5: 3, 6: 3}
            else:
                reps_map = {3: 6, 4: 3, 5: 2, 6: 2}

            t_arm = time.perf_counter()
            tasks = [(arm, s0, s1, reps_map) for s0, s1 in slices]
            parts = pool.map(_run_chunk, tasks)
            summary = _merge_and_summarize(arm, parts)
            results[arm.arm_id] = summary
            done_games += int(summary["games"])
            dt_arm = time.perf_counter() - t_arm
            dt_tot = time.perf_counter() - t_start
            rate = done_games / max(0.01, dt_tot)

            if not args.smoke:
                ckpt_path.write_text(
                    json.dumps(results, ensure_ascii=False), encoding="utf-8"
                )
            print(
                f"[{idx_a:02d}/{len(arms):02d}] {arm.arm_id:<33} | "
                f"394={summary['pct_394']:5.2f}% (3J={summary['pct_by_n']['3']:5.1f}%) | "
                f"ops={summary['ops_total_394']:5.1f} | T1-3={summary['tiles_t13_394']:4.2f} | "
                f"{dt_arm:4.1f}s ({rate:3.0f} p/s)",
                flush=True,
            )

    total_elapsed = time.perf_counter() - t_start
    if args.smoke:
        print(f"BRIQUE 4/4 SMOKE OK ({done_games} parties en {total_elapsed:.2f}s).")
        return

    md_text = generate_markdown_report(results, total_elapsed, args.workers)
    md_path = rap_dir / "rapport_passe1_v9_2_paliers_et_calibrage.md"
    md_path.write_text(md_text, encoding="utf-8")

    digest_obj = build_compact_digest(results, total_elapsed, args.workers)
    dig_path = dig_dir / "digest_passe1_v9_2_calibrage.json"
    dig_json = json.dumps(digest_obj, ensure_ascii=False, indent=2)
    if len(dig_json.encode("utf-8")) > 34_000:
        dig_json = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    dig_path.write_text(dig_json, encoding="utf-8")
    kb = len(dig_json.encode("utf-8")) / 1024.0

    print()
    print("==================================================================")
    print(f"PASSE 1 TERMINEE AVEC SUCCES en {total_elapsed / 60.0:.1f} min !")
    print(f"Rapport Markdown : {md_path}")
    print(f"Digest JSON      : {dig_path} ({kb:.1f} Ko)")
    print("==================================================================")


if __name__ == "__main__":
    main()
