"""Orchestrateur du tir de contrôle Étape 4 (Volet 1 : 4 candidats N1 & BGA N2 ; Volet 2 : 18 curseurs)."""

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
from sim_v92.etape4_engine import (
    ExpertRolloutEtape4Agent,
    make_etape4_agent,
    make_obs_e4,
    play_etape4_game,
    reconstruct_belief_state_e4,
)
from sim_v92.etape4_state import (
    ORDER_FAMILIES,
    PLAN_PROG_A,
    PLAN_PROG_B,
    PLAN_TENDU,
    Etape4Config,
    Etape4State,
)

EXP_SEED_ETAPE4: int = 20261213
FORMATS_N: tuple[int, ...] = (3, 4, 5, 6)
ASSISES_COUNT_BY_N: dict[int, int] = {3: 40, 4: 90, 5: 144, 6: 120}

PROFILES_5C_11T: tuple[tuple[str, str], ...] = (
    ("P5_22223", "2-2-2-2-3 (Facile)"),
    ("P5_12233", "1-2-2-3-3 (Standard)"),
    ("P5_11333", "1-1-3-3-3 (Raide)"),
)
PLANS_3: tuple[tuple[str, str], ...] = (
    (PLAN_PROG_A, "Prog. A (groupe)"),
    (PLAN_PROG_B, "Prog. B (intercale)"),
    (PLAN_TENDU, "Tendu (actuel)"),
)
STARTS_2: tuple[tuple[int, int], ...] = ((1, 2), (2, 3))


@dataclass(frozen=True, slots=True)
class Etape4Arm:
    """Définition d'un bras expérimental du tir de contrôle Étape 4."""

    arm_id: str
    volet: str
    etalon: bool
    ray_profile_id: str
    start_bull: int
    start_abat: int
    tactic_plan_id: str
    bot_kind: str
    c1_reves: bool
    c2_gardiens: bool
    c3_nids: bool
    c5_fam_order: bool
    sim_accalmie: bool
    rep_tier: str  # "FAST", "ROLLOUT_FULL", "ROLLOUT_PROBE"


def _is_horaire_cfg(cfg: Etape4Config) -> bool:
    peuples = cfg.peuples
    n = len(peuples)
    idx_min = min(range(n), key=lambda i: cfg.peuple_prio(peuples[i]))
    p_next = peuples[(idx_min + 1) % n]
    p_prev = peuples[(idx_min - 1) % n]
    return cfg.peuple_prio(p_next) < cfg.peuple_prio(p_prev)


def _grid_arm_id(
    etalon: bool, prof_id: str, sb: int, sa: int, plan_id: str, bot_kind: str
) -> str:
    et_tag = "ETALON" if etalon else "BLANC"
    if (
        prof_id == "P5_12233"
        and (sb, sa) == (1, 2)
        and plan_id == PLAN_TENDU
        and bot_kind
        in ("B2_BONNE_MUET", "B1_MYOPE", "B3_EXCELLENTE_MUET", "C1_SILO_AVEUGLE")
    ):
        if bot_kind == "B2_BONNE_MUET":
            return f"E4_REF_{et_tag}_B2"
        if bot_kind == "B1_MYOPE":
            return f"E4_ECH_{et_tag}_B1"
        if bot_kind == "B3_EXCELLENTE_MUET":
            return f"E4_ECH_{et_tag}_B3"
        return f"E4_COORD_{et_tag}_C1"
    return f"V2_{et_tag}_{prof_id}_{sb}{sa}_{plan_id}_{bot_kind}"


def build_etape4_arms() -> list[Etape4Arm]:
    arms: list[Etape4Arm] = []

    # --- Volet 1A : Chaîne causale B2 (Blanc & Étalon) sur P5_12233, (1,2), PLAN_TENDU ---
    for et_flag, et_tag in ((False, "BLANC"), (True, "ETALON")):
        arms.append(
            Etape4Arm(
                f"V1_T0_{et_tag}_TEMOIN",
                "V1_CAUSAL",
                et_flag,
                "P5_12233",
                1,
                2,
                PLAN_TENDU,
                "B2_BONNE_MUET",
                False,
                False,
                False,
                False,
                False,
                "FAST",
            )
        )
        arms.append(
            Etape4Arm(
                f"V1_P1_{et_tag}_C1_REVES",
                "V1_CAUSAL",
                et_flag,
                "P5_12233",
                1,
                2,
                PLAN_TENDU,
                "B2_BONNE_MUET",
                True,
                False,
                False,
                False,
                False,
                "FAST",
            )
        )
        arms.append(
            Etape4Arm(
                f"V1_P2_{et_tag}_C123_ACCUEILS",
                "V1_CAUSAL",
                et_flag,
                "P5_12233",
                1,
                2,
                PLAN_TENDU,
                "B2_BONNE_MUET",
                True,
                True,
                True,
                False,
                False,
                "FAST",
            )
        )
        arms.append(
            Etape4Arm(
                f"V1_P3_{et_tag}_C1235_ORDRE",
                "V1_CAUSAL",
                et_flag,
                "P5_12233",
                1,
                2,
                PLAN_TENDU,
                "B2_BONNE_MUET",
                True,
                True,
                True,
                True,
                False,
                "FAST",
            )
        )
        arms.append(
            Etape4Arm(
                f"E4_REF_{et_tag}_B2",
                "V1_SOCLE",
                et_flag,
                "P5_12233",
                1,
                2,
                PLAN_TENDU,
                "B2_BONNE_MUET",
                True,
                True,
                True,
                True,
                True,
                "FAST",
            )
        )

    # --- Volet 1B : Échelle de maîtrise, Coordination & 7 Doctrines sur le Socle Étape 4 ---
    for et_flag, et_tag in ((False, "BLANC"), (True, "ETALON")):
        for short_k, bk, tier in (
            ("B0", "B0_HASARD", "FAST"),
            ("B1", "B1_MYOPE", "FAST"),
            ("B3", "B3_EXCELLENTE_MUET", "ROLLOUT_FULL"),
            ("B4", "B4_EXCELLENTE_OUVERT", "ROLLOUT_FULL"),
        ):
            arms.append(
                Etape4Arm(
                    f"E4_ECH_{et_tag}_{short_k}",
                    "V1_ECHELLE",
                    et_flag,
                    "P5_12233",
                    1,
                    2,
                    PLAN_TENDU,
                    bk,
                    True,
                    True,
                    True,
                    True,
                    True,
                    tier,
                )
            )
        for short_c, ck in (
            ("C1", "C1_SILO_AVEUGLE"),
            ("C2", "C2_SILO_PRIVE"),
            ("C4", "C4_ATTENTIF_OUVERT"),
        ):
            arms.append(
                Etape4Arm(
                    f"E4_COORD_{et_tag}_{short_c}",
                    "V1_COORD",
                    et_flag,
                    "P5_12233",
                    1,
                    2,
                    PLAN_TENDU,
                    ck,
                    True,
                    True,
                    True,
                    True,
                    True,
                    "FAST",
                )
            )
        for sk in (
            "S1_FORET_PURE",
            "S2_RUSH_EVEIL",
            "S3_RUSH_SOMMEIL",
            "S4_CROISSANCE_ESSAIM",
            "S5_SABOTAGE_INTENSIF",
            "S6_CONTROLE_PIEGES_ALT",
        ):
            arms.append(
                Etape4Arm(
                    f"E4_STRAT_{et_tag}_{sk}",
                    "V1_STRAT",
                    et_flag,
                    "P5_12233",
                    1,
                    2,
                    PLAN_TENDU,
                    sk,
                    True,
                    True,
                    True,
                    True,
                    True,
                    "FAST",
                )
            )

    # --- Volet 2A : Grille des 18 combinaisons (3 profils x 2 départs x 3 plans) en B2 (Blanc & Étalon) ---
    existing_ids = {a.arm_id for a in arms}
    for et_flag in (False, True):
        for prof_id, _plbl in PROFILES_5C_11T:
            for sb, sa in STARTS_2:
                for plan_id, _tlbl in PLANS_3:
                    aid = _grid_arm_id(
                        et_flag, prof_id, sb, sa, plan_id, "B2_BONNE_MUET"
                    )
                    if aid not in existing_ids:
                        arms.append(
                            Etape4Arm(
                                aid,
                                "V2_GRILLE",
                                et_flag,
                                prof_id,
                                sb,
                                sa,
                                plan_id,
                                "B2_BONNE_MUET",
                                True,
                                True,
                                True,
                                True,
                                True,
                                "FAST",
                            )
                        )
                        existing_ids.add(aid)

    # --- Volet 2B : Intérêt stratégique (3 profils x 3 plans, départ 1-2, Étalon : B1, C1, B3) ---
    for prof_id, _plbl in PROFILES_5C_11T:
        for plan_id, _tlbl in PLANS_3:
            for bk, tier in (
                ("B1_MYOPE", "FAST"),
                ("C1_SILO_AVEUGLE", "FAST"),
                ("B3_EXCELLENTE_MUET", "ROLLOUT_PROBE"),
            ):
                aid = _grid_arm_id(True, prof_id, 1, 2, plan_id, bk)
                if aid not in existing_ids:
                    arms.append(
                        Etape4Arm(
                            aid,
                            "V2_INTERET",
                            True,
                            prof_id,
                            1,
                            2,
                            plan_id,
                            bk,
                            True,
                            True,
                            True,
                            True,
                            True,
                            tier,
                        )
                    )
                    existing_ids.add(aid)

    return arms


def _empty_bucket_e4() -> dict[str, Any]:
    return {
        "games": 0,
        "r_sum": 0.0,
        "r_sq": 0.0,
        "rt7_sum": 0.0,
        "tfin_sum": 0.0,
        "ops_sum": 0.0,
        "bga_pre_sum": 0.0,
        "bga_seq_pt_sum": 0.0,
        "bga_n2_pt_sum": 0.0,
        "t13_sum": 0.0,
        "ttot_sum": 0.0,
        "c_t7": 0,
        "c_ev": 0,
        "c_so": 0,
        "c_bo": 0,
        "no_h_g": 0,
        "no_h_so": 0,
        "wh_g": 0,
        "wh_so": 0,
        "g_act": 0.0,
        "g_trn": 0.0,
        "ois_ch": 0.0,
        "ois_df": 0.0,
        "ois_e3": 0.0,
        "ois_g": 0,
        "au_act": 0.0,
        "au_cap": 0.0,
        "p1_st": 0.0,
        "s3_st": 0.0,
        "tot_st": 0.0,
        "sab_res": 0.0,
        "trap_tr": 0.0,
        "reve_et": 0.0,
        "reve_dr": 0.0,
        "max_r_col_ge2": 0,
        "duel_u": 0.0,
        "tamb_u": 0.0,
        "env_u": 0.0,
        "pat_s": 0.0,
        "hor_g": 0,
        "hor_r": 0.0,
        "ant_g": 0,
        "ant_r": 0.0,
        "p_g": {p: 0 for p in ORDER_FAMILIES},
        "p_tm": {p: 0.0 for p in ORDER_FAMILIES},
        "p_ry": {p: 0.0 for p in ORDER_FAMILIES},
    }


def _run_chunk_e4(
    task: tuple[Etape4Arm, int, int, dict[int, int]],
) -> dict[int, dict[str, Any]]:
    arm, i0, i1, reps_by_n = task
    buckets = {n: _empty_bucket_e4() for n in FORMATS_N}

    for a_idx in range(i0, i1):
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        has_h = "H" in peuples
        has_o = "O" in peuples
        b = buckets[n]

        for rep_l in range(reps_by_n[n]):
            cfg = Etape4Config(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_ETAPE4,
                rep_id=a_idx * 100 + rep_l,
                etalon=arm.etalon,
                ray_profile_id=arm.ray_profile_id,
                start_bull_pos=arm.start_bull,
                start_abat_pos=arm.start_abat,
                tactic_plan_id=arm.tactic_plan_id,
                unlimited_dreams_per_col=arm.c1_reves,
                unlimited_guardians_per_trigger=arm.c2_gardiens,
                nest_allows_machine_cell=arm.c3_nids,
                family_peuple_order=arm.c5_fam_order,
                simultaneous_accalmie=arm.sim_accalmie,
                continue_after_early_victory=True,
            )
            hor = _is_horaire_cfg(cfg)
            st = Etape4State(cfg)
            ag = make_etape4_agent(arm.bot_kind)
            go_t7 = play_etape4_game(st, ag, check_invariants=(rep_l == 0))
            if rep_l > 0:
                errs = st.audit_invariants()
                if errs:
                    raise AssertionError(f"Invariant viole ({arm.arm_id}): {errs}")

            m = st.metrics
            snap = m.ed_snapshot
            if snap is not None:
                r_ed = float(snap["ratio_arbres"])
                t_ed = int(snap["tour_fin"])
                c_ed = str(snap["cause_fin"])
                ops_ed = float(sum(snap["phys_ops_by_step"]))
                bga_seq_ed = float(snap["bga_seq_player_turns"]) / float(t_ed)
                bga_n2_ed = float(snap["bga_n2_pauses"]) / float(t_ed)
                ga_ed = float(snap["gardien_activations_total"])
                gt_ed = float(snap["gardien_active_turns_total"])
                rt_ed: list[int] = list(snap["trees_by_ray"])
            else:
                r_ed = go_t7.ratio_arbres
                t_ed = go_t7.tour_fin
                c_ed = go_t7.cause_fin
                ops_ed = float(sum(m.phys_ops_by_step))
                bga_seq_ed = float(m.bga_seq_player_turns) / float(t_ed)
                bga_n2_ed = float(m.bga_n2_pauses) / float(t_ed)
                ga_ed = float(m.gardien_activations_total)
                gt_ed = float(m.gardien_active_turns_total)
                rt_ed = [sum(row) for row in st.arbres]

            b["games"] += 1
            b["r_sum"] += r_ed
            b["r_sq"] += r_ed * r_ed
            b["rt7_sum"] += go_t7.ratio_arbres
            b["tfin_sum"] += float(t_ed)
            b["ops_sum"] += ops_ed
            b["bga_pre_sum"] += float(m.bga_pre_silence_pauses)
            b["bga_seq_pt_sum"] += bga_seq_ed
            b["bga_n2_pt_sum"] += bga_n2_ed
            b["t13_sum"] += float(m.tiles_built_t1_t3)
            b["ttot_sum"] += float(m.tiles_built_total)

            is_som = c_ed in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
            if c_ed == CAUSE_TOUR_7:
                b["c_t7"] += 1
            elif c_ed == CAUSE_EVEIL_FORET:
                b["c_ev"] += 1
            elif c_ed == CAUSE_SOMMEIL_PATRON:
                b["c_so"] += 1
            elif c_ed == CAUSE_SOMMEIL_AND_EVEIL:
                b["c_bo"] += 1

            if has_h:
                b["wh_g"] += 1
                if is_som:
                    b["wh_so"] += 1
            else:
                b["no_h_g"] += 1
                if is_som:
                    b["no_h_so"] += 1

            if has_o:
                b["ois_g"] += 1
                b["ois_e3"] += float(m.oiseau_entraide_step3_acts)

            b["g_act"] += ga_ed
            b["g_trn"] += gt_ed
            b["ois_ch"] += float(m.oiseau_2dice_choices)
            b["ois_df"] += float(m.oiseau_2dice_diff_tactic)
            b["au_act"] += float(m.au_loin_activations)
            b["au_cap"] += float(m.au_loin_capped_by_dr)
            b["p1_st"] += float(m.strikes_on_p1)
            b["s3_st"] += float(m.strikes_seuil_ge3)
            b["tot_st"] += float(m.total_strikes)
            b["sab_res"] += float(m.saboteurs_resolved)
            b["trap_tr"] += float(m.r_traps_triggered)
            b["reve_et"] += float(m.reve_etouff_count)
            b["reve_dr"] += float(m.reve_derive_count)
            if m.max_reves_same_col >= 2:
                b["max_r_col_ge2"] += 1
            b["duel_u"] += float(m.duel_uses)
            b["tamb_u"] += float(m.tambour_uses)
            b["env_u"] += float(m.envol_uses)
            b["pat_s"] += float(m.patron_sanctions)

            if hor:
                b["hor_g"] += 1
                b["hor_r"] += r_ed
            else:
                b["ant_g"] += 1
                b["ant_r"] += r_ed

            tpr = float(cfg.trees_per_ray)
            for si_i, pc in enumerate(peuples):
                b["p_g"][pc] += 1
                b["p_tm"][pc] += r_ed
                b["p_ry"][pc] += float(rt_ed[si_i]) / tpr
    return buckets


def _summarize_e4(
    arm: Etape4Arm, parts: list[dict[int, dict[str, Any]]]
) -> dict[str, Any]:
    merged = {n: _empty_bucket_e4() for n in FORMATS_N}
    s_keys = tuple(k for k in _empty_bucket_e4() if k not in ("p_g", "p_tm", "p_ry"))
    for part in parts:
        for n in FORMATS_N:
            dst, src = merged[n], part[n]
            for k in s_keys:
                dst[k] += src[k]
            for p in ORDER_FAMILIES:
                dst["p_g"][p] += src["p_g"][p]
                dst["p_tm"][p] += src["p_tm"][p]
                dst["p_ry"][p] += src["p_ry"][p]

    by_n: dict[str, dict[str, Any]] = {}
    for n in FORMATS_N:
        b = merged[n]
        g = max(1, int(b["games"]))
        mr = b["r_sum"] / g
        vr = max(0.0, (b["r_sq"] / g) - (mr * mr))
        se = 100.0 * math.sqrt(vr / g)
        gr = b["g_act"] / b["g_trn"] if b["g_trn"] > 0 else 0.0
        hp = 100.0 * b["hor_r"] / max(1, b["hor_g"])
        ap = 100.0 * b["ant_r"] / max(1, b["ant_g"])
        by_n[str(n)] = {
            "games": int(b["games"]),
            "pct": round(100.0 * mr, 2),
            "se": round(se, 2),
            "pt7": round(100.0 * b["rt7_sum"] / g, 2),
            "tfin": round(b["tfin_sum"] / g, 2),
            "ops": round(b["ops_sum"] / g, 1),
            "bga_pre": round(b["bga_pre_sum"] / g, 3),
            "bga_seq_pt": round(b["bga_seq_pt_sum"] / g, 2),
            "bga_n2_pt": round(b["bga_n2_pt_sum"] / g, 2),
            "t13": round(b["t13_sum"] / g, 2),
            "ttot": round(b["ttot_sum"] / g, 2),
            "gr": round(gr, 3),
            "sym": round(hp - ap, 2),
            "e_t7": round(100.0 * b["c_t7"] / g, 1),
            "e_ev": round(100.0 * b["c_ev"] / g, 1),
            "e_so": round(100.0 * b["c_so"] / g, 1),
            "e_bo": round(100.0 * b["c_bo"] / g, 1),
        }

    def _w394(fld: str) -> float:
        return (
            sum(ASSISES_COUNT_BY_N[n] * float(by_n[str(n)][fld]) for n in FORMATS_N)
            / 394.0
        )

    def _equi(fld: str) -> float:
        return sum(float(by_n[str(n)][fld]) for n in FORMATS_N) / 4.0

    def _acc394(key: str) -> float:
        return round(
            sum(
                ASSISES_COUNT_BY_N[n] * (merged[n][key] / max(1, merged[n]["games"]))
                for n in FORMATS_N
            )
            / 394.0,
            2,
        )

    tot_ga = sum(
        ASSISES_COUNT_BY_N[n] * (merged[n]["g_act"] / max(1, merged[n]["games"]))
        for n in FORMATS_N
    )
    tot_gt = sum(
        ASSISES_COUNT_BY_N[n] * (merged[n]["g_trn"] / max(1, merged[n]["games"]))
        for n in FORMATS_N
    )
    g_all = tot_ga / tot_gt if tot_gt > 0 else 0.0
    g_ratio = (
        float(by_n["6"]["gr"]) / float(by_n["3"]["gr"])
        if float(by_n["3"]["gr"]) > 0
        else 0.0
    )

    p_team: dict[str, float] = {}
    p_ray: dict[str, float] = {}
    for p in ORDER_FAMILIES:
        wt = wr = wc = 0.0
        for n in FORMATS_N:
            pg = merged[n]["p_g"][p]
            if pg > 0:
                w = float(ASSISES_COUNT_BY_N[n]) * (float(n) / 6.0)
                wt += w * (100.0 * merged[n]["p_tm"][p] / pg)
                wr += w * (100.0 * merged[n]["p_ry"][p] / pg)
                wc += w
        p_team[p] = round(wt / max(1.0, wc), 2)
        p_ray[p] = round(wr / max(1.0, wc), 2)

    no_h_so = sum(int(merged[n]["no_h_so"]) for n in FORMATS_N)
    no_h_g = sum(int(merged[n]["no_h_g"]) for n in FORMATS_N)
    wh_so = sum(int(merged[n]["wh_so"]) for n in FORMATS_N)
    wh_g = sum(int(merged[n]["wh_g"]) for n in FORMATS_N)
    tot_games = sum(int(merged[n]["games"]) for n in FORMATS_N)

    ois_df = (
        100.0
        * sum(merged[n]["ois_df"] for n in FORMATS_N)
        / max(1.0, sum(merged[n]["ois_ch"] for n in FORMATS_N))
    )
    ois_e3_rate = sum(merged[n]["ois_e3"] for n in FORMATS_N) / max(
        1, sum(int(merged[n]["ois_g"]) for n in FORMATS_N)
    )
    au_cap = (
        100.0
        * sum(merged[n]["au_cap"] for n in FORMATS_N)
        / max(1.0, sum(merged[n]["au_act"] for n in FORMATS_N))
    )
    tot_st_all = max(1.0, sum(merged[n]["tot_st"] for n in FORMATS_N))
    p1_pct = 100.0 * sum(merged[n]["p1_st"] for n in FORMATS_N) / tot_st_all
    s3_pct = 100.0 * sum(merged[n]["s3_st"] for n in FORMATS_N) / tot_st_all
    cohab_r_pct = (
        100.0
        * sum(int(merged[n]["max_r_col_ge2"]) for n in FORMATS_N)
        / max(1, tot_games)
    )

    return {
        "spec": asdict(arm),
        "games": tot_games,
        "pct_394": round(_w394("pct"), 2),
        "pct_equi": round(_equi("pct"), 2),
        "pct_t7": round(_w394("pt7"), 2),
        "pct_by_n": {str(n): by_n[str(n)]["pct"] for n in FORMATS_N},
        "se_by_n": {str(n): by_n[str(n)]["se"] for n in FORMATS_N},
        "tfin_394": round(_w394("tfin"), 2),
        "ops_394": round(_w394("ops"), 1),
        "bga_pre": round(_w394("bga_pre"), 3),
        "bga_seq_pt": round(_w394("bga_seq_pt"), 2),
        "bga_n2_pt": round(_w394("bga_n2_pt"), 2),
        "t13": round(_w394("t13"), 2),
        "ttot": round(_w394("ttot"), 2),
        "sym": round(_w394("sym"), 2),
        "gard": [round(g_all, 3), round(g_ratio, 2)],
        "ends": {
            "t7": round(_w394("e_t7"), 1),
            "eveil": round(_w394("e_ev"), 1),
            "sommeil": round(_w394("e_so"), 1),
            "both": round(_w394("e_bo"), 1),
        },
        "som_h": [
            round(100.0 * no_h_so / max(1, no_h_g), 2),
            round(100.0 * wh_so / max(1, wh_g), 2),
        ],
        "ois_df_pct": round(ois_df, 1),
        "ois_e3_per_g": round(ois_e3_rate, 3),
        "au_cap_pct": round(au_cap, 1),
        "p1_pct": round(p1_pct, 1),
        "seuil_ge3_pct": round(s3_pct, 1),
        "cohab_reve_pct": round(cohab_r_pct, 1),
        "levers": {
            "sab": _acc394("sab_res"),
            "trap": _acc394("trap_tr"),
            "etouf": _acc394("reve_et"),
            "deriv": _acc394("reve_dr"),
            "duel": _acc394("duel_u"),
            "tamb": _acc394("tamb_u"),
            "envol": _acc394("env_u"),
            "pat_s": _acc394("pat_s"),
        },
        "p_team": p_team,
        "p_ray": p_ray,
        "p_spread": round(max(p_team.values()) - min(p_team.values()), 2),
    }


def _build_volet2_tables(
    res: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    grid_rows: list[dict[str, Any]] = []
    for prof_id, plbl in PROFILES_5C_11T:
        for sb, sa in STARTS_2:
            for plan_id, tlbl in PLANS_3:
                r_et = res[
                    _grid_arm_id(True, prof_id, sb, sa, plan_id, "B2_BONNE_MUET")
                ]
                r_bl = res[
                    _grid_arm_id(False, prof_id, sb, sa, plan_id, "B2_BONNE_MUET")
                ]
                grid_rows.append(
                    {
                        "prof": prof_id,
                        "prof_lbl": plbl,
                        "start": f"({sb},{sa})",
                        "plan": plan_id,
                        "plan_lbl": tlbl,
                        "et_394": r_et["pct_394"],
                        "et_equi": r_et["pct_equi"],
                        "et_3j": r_et["pct_by_n"]["3"],
                        "et_6j": r_et["pct_by_n"]["6"],
                        "bl_394": r_bl["pct_394"],
                        "t13": r_et["t13"],
                        "ttot": r_et["ttot"],
                        "eveil": round(r_et["ends"]["eveil"] + r_et["ends"]["both"], 1),
                        "sommeil": round(
                            r_et["ends"]["sommeil"] + r_et["ends"]["both"], 1
                        ),
                        "ois_df": r_et["ois_df_pct"],
                        "au_cap": r_et["au_cap_pct"],
                        "s_ge3": r_et["seuil_ge3_pct"],
                        "bga_n2": r_et["bga_n2_pt"],
                    }
                )
    grid_rows.sort(key=lambda x: float(x["et_394"]), reverse=True)

    strat_rows: list[dict[str, Any]] = []
    for prof_id, plbl in PROFILES_5C_11T:
        for plan_id, tlbl in PLANS_3:
            r_b1 = res[_grid_arm_id(True, prof_id, 1, 2, plan_id, "B1_MYOPE")]
            r_b2 = res[_grid_arm_id(True, prof_id, 1, 2, plan_id, "B2_BONNE_MUET")]
            r_b3 = res[_grid_arm_id(True, prof_id, 1, 2, plan_id, "B3_EXCELLENTE_MUET")]
            r_c1 = res[_grid_arm_id(True, prof_id, 1, 2, plan_id, "C1_SILO_AVEUGLE")]
            strat_rows.append(
                {
                    "prof": prof_id,
                    "prof_lbl": plbl,
                    "plan": plan_id,
                    "plan_lbl": tlbl,
                    "b1": r_b1["pct_394"],
                    "b2": r_b2["pct_394"],
                    "b3": r_b3["pct_394"],
                    "d_strat": round(
                        float(r_b2["pct_394"]) - float(r_b1["pct_394"]), 2
                    ),
                    "d_antic": round(
                        float(r_b3["pct_394"]) - float(r_b2["pct_394"]), 2
                    ),
                    "d_coord_394": round(
                        float(r_b2["pct_394"]) - float(r_c1["pct_394"]), 2
                    ),
                    "d_coord_3j": round(
                        float(r_b2["pct_by_n"]["3"]) - float(r_c1["pct_by_n"]["3"]), 2
                    ),
                    "s_ge3": r_b2["seuil_ge3_pct"],
                    "ois_df": r_b2["ois_df_pct"],
                    "au_cap": r_b2["au_cap_pct"],
                }
            )
    return grid_rows, strat_rows


def render_etape4_report(
    res: dict[str, dict[str, Any]], elapsed_s: float, n_workers: int
) -> str:
    tot_g = sum(int(v["games"]) for v in res.values())
    grid_rows, strat_rows = _build_volet2_tables(res)
    h_vol = (
        f"- **Volume execute** : **{tot_g:,} parties** appariees (graine `{EXP_SEED_ETAPE4}`) "
        f"sur les **394 configurations orientees** (3 a 6 joueurs) en **{elapsed_s:.1f} s** "
        f"sur {n_workers} workers PyPy, **0 violation d'invariant**."
    )
    lines: list[str] = [
        "# Rapport Etape 4 - Tir de controle des 4 candidats N1, pauses BGA N2 & 3 curseurs",
        "",
        h_vol,
        "",
        "---",
        "",
        "## 1. Chaine causale des 4 candidats ergonomiques [N1] & Accalmie simultanee [N2]",
        "",
        "| Palier causal (B2, 1-2-2-3-3, dep. 1-2, Plan Tendu) | Survie 394 (Equi) | 3J -> 6J | Eveil / Sommeil | Cohab. Reves | Entraide O (E3) | BGA seq -> N2 | Gestes |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for tag_lbl, tag_k in (("Blanc", "BLANC"), ("Etalon", "ETALON")):
        chain = (
            (f"V1_T0_{tag_k}_TEMOIN", f"{tag_lbl} - T0 Temoin Passe 2"),
            (f"V1_P1_{tag_k}_C1_REVES", f"{tag_lbl} - +C1 Reves illimites/col."),
            (
                f"V1_P2_{tag_k}_C123_ACCUEILS",
                f"{tag_lbl} - +C2+C3 Gardiens & Nids ouverts",
            ),
            (
                f"V1_P3_{tag_k}_C1235_ORDRE",
                f"{tag_lbl} - +C5 Ordre familles M-R-O-H-E-I",
            ),
            (f"E4_REF_{tag_k}_B2", f"{tag_lbl} - Socle Etape 4 (+Accalmie sim.)"),
        )
        for aid, lbl in chain:
            r = res[aid]
            pn = r["pct_by_n"]
            ev = r["ends"]["eveil"] + r["ends"]["both"]
            so = r["ends"]["sommeil"] + r["ends"]["both"]
            lines.append(
                f"| **{lbl}** | **{r['pct_394']:.2f} %** ({r['pct_equi']:.2f} %) | "
                f"{pn['3']:.1f} % -> {pn['6']:.1f} % | {ev:.1f} % / {so:.1f} % | "
                f"{r['cohab_reve_pct']:.1f} % | {r['ois_e3_per_g']:.3f} | "
                f"{r['bga_seq_pt']:.2f} -> **{r['bga_n2_pt']:.2f}** | {r['ops_394']:.1f} |"
            )

    lines.extend(
        [
            "",
            "### Impact du Candidat 5 (Ordre des familles) par Peuple en Etalon B2",
            "",
            "| Bras | M (equipe / rayon) | R (equipe / rayon) | O (equipe / rayon) | H (equipe / rayon) | E (equipe / rayon) | I (equipe / rayon) | Amplitude equipe |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid, lbl in (
        ("V1_P2_ETALON_C123_ACCUEILS", "Avant C5 (M-R-H-E-I-O)"),
        ("E4_REF_ETALON_B2", "Apres C5 (M-R-O-H-E-I)"),
    ):
        r = res[aid]
        cells_p = " | ".join(
            f"{r['p_team'][p]:.2f} % ({r['p_ray'][p]:.1f} %)" for p in ORDER_FAMILIES
        )
        lines.append(f"| **{lbl}** | {cells_p} | **{r['p_spread']:.2f} pt** |")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Audit complet du Socle Etape 4 (Echelle, Coordination & 7 Doctrines)",
            "",
            "### 2A. Echelle de maitrise & Pauses BGA N2",
            "",
            "| Banc & Niveau d'equipe | Survie 394 (Equi) | 3J | 4J | 5J | 6J | Tuiles T1-3 / Tot | Eveil / Sommeil | Pauses BGA N2/t |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for tag_lbl, tag_k in (("Blanc", "BLANC"), ("Etalon", "ETALON")):
        for aid, nlbl in (
            (f"E4_ECH_{tag_k}_B0", f"{tag_lbl} - B0 Hasard legal"),
            (f"E4_ECH_{tag_k}_B1", f"{tag_lbl} - B1 Debutants myopes"),
            (f"E4_REF_{tag_k}_B2", f"{tag_lbl} - B2 Bonne equipe muette"),
            (f"E4_ECH_{tag_k}_B3", f"{tag_lbl} - B3 Excellente equipe muette"),
            (f"E4_ECH_{tag_k}_B4", f"{tag_lbl} - B4 Plafond ouvert"),
        ):
            r = res[aid]
            pn = r["pct_by_n"]
            ev = r["ends"]["eveil"] + r["ends"]["both"]
            so = r["ends"]["sommeil"] + r["ends"]["both"]
            lines.append(
                f"| **{nlbl}** | **{r['pct_394']:.2f} %** ({r['pct_equi']:.2f} %) | "
                f"{pn['3']:.1f} % | {pn['4']:.1f} % | {pn['5']:.1f} % | {pn['6']:.1f} % | "
                f"{r['t13']:.2f} / {r['ttot']:.2f} | {ev:.1f} % / {so:.1f} % | **{r['bga_n2_pt']:.2f}** |"
            )

    lines.extend(
        [
            "",
            "### 2B. Pluralite & Anti-hegemonie sur les 7 voies strategiques (Socle Etape 4)",
            "",
            "| Banc & Doctrine | Survie 394 (ecart S0) | 3J -> 6J | Tuiles tot. | Eveil / Sommeil | Cohab. Reves | Sabotages |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for tag_lbl, tag_k in (("Blanc", "BLANC"), ("Etalon", "ETALON")):
        ref_id = f"E4_REF_{tag_k}_B2"
        ref_v = float(res[ref_id]["pct_394"])
        s_rows = (
            (ref_id, "S0 - Equilibre polyvalent (ref.)"),
            (f"E4_STRAT_{tag_k}_S1_FORET_PURE", "S1 - Tout en foret (0 construction)"),
            (f"E4_STRAT_{tag_k}_S2_RUSH_EVEIL", "S2 - Priorite Gardiens & Eveil"),
            (f"E4_STRAT_{tag_k}_S3_RUSH_SOMMEIL", "S3 - Priorite Reves & Sommeil"),
            (f"E4_STRAT_{tag_k}_S4_CROISSANCE_ESSAIM", "S4 - Priorite Nids & Essaim"),
            (
                f"E4_STRAT_{tag_k}_S5_SABOTAGE_INTENSIF",
                "S5 - Guerilla Sabotage intensif",
            ),
            (
                f"E4_STRAT_{tag_k}_S6_CONTROLE_PIEGES_ALT",
                "S6 - Controle Pieges & Alterations",
            ),
        )
        for aid, slbl in s_rows:
            r = res[aid]
            pn = r["pct_by_n"]
            ev = r["ends"]["eveil"] + r["ends"]["both"]
            so = r["ends"]["sommeil"] + r["ends"]["both"]
            diff = float(r["pct_394"]) - ref_v
            lines.append(
                f"| **{tag_lbl} — {slbl}** | **{r['pct_394']:.2f} %** ({diff:+.2f}) | "
                f"{pn['3']:.1f} % -> {pn['6']:.1f} % | {r['ttot']:.2f} | "
                f"{ev:.1f} % / {so:.1f} % | {r['cohab_reve_pct']:.1f} % | {r['levers']['sab']:.2f} |"
            )

    lines.extend(
        [
            "",
            "### 2C. Invariants d'equite, de symetrie et de sobriete",
            "",
            "| Bras | Symetrie Hor.-Antihor. | Amplitude 6 Peuples | Gardiens (act./t, 6J/3J) | Sommeil sans H / avec H | Gain Coord. (B2 - C1 : 394 / 3J) | Pauses pre-silence |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for tag_k, c1_id in (
        ("BLANC", "E4_COORD_BLANC_C1"),
        ("ETALON", "E4_COORD_ETALON_C1"),
    ):
        aid = f"E4_REF_{tag_k}_B2"
        r = res[aid]
        rc1 = res[c1_id]
        dc_394 = float(r["pct_394"]) - float(rc1["pct_394"])
        dc_3j = float(r["pct_by_n"]["3"]) - float(rc1["pct_by_n"]["3"])
        lines.append(
            f"| `{aid}` | {r['sym']:+.2f} pt | **{r['p_spread']:.2f} pt** | "
            f"{r['gard'][0]:.2f} (ratio {r['gard'][1]:.2f}) | "
            f"{r['som_h'][0]:.2f} % / {r['som_h'][1]:.2f} % | "
            f"{dc_394:+.2f} pt (**{dc_3j:+.2f} pt** a 3J) | **{r['bga_pre']:.2f}** |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Grille complete des 18 combinaisons des 3 curseurs de difficulte (triee par accessibilite)",
            "",
            "| Profil de rayon | Depart | Plan des Tactiques | Etalon B2 (3J -> 6J) | Blanc B2 | Tuiles T1-3 / Tot | Eveil / Sommeil | 2 des O distincts | Au loin bride DR | Frappes Seuil>=3 |",
            "| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for row in grid_rows:
        lines.append(
            f"| **{row['prof_lbl']}** | `{row['start']}` | {row['plan_lbl']} | "
            f"**{row['et_394']:.2f} %** ({row['et_3j']:.1f} -> {row['et_6j']:.1f}) | "
            f"{row['bl_394']:.2f} % | {row['t13']:.2f} / {row['ttot']:.2f} | "
            f"{row['eveil']:.1f} % / {row['sommeil']:.1f} % | "
            f"{row['ois_df']:.1f} % | {row['au_cap']:.1f} % | {row['s_ge3']:.1f} % |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Audit de preservation de l'interet strategique (3 profils x 3 plans, depart 1-2, Etalon)",
            "",
            "| Profil de rayon | Plan des Tactiques | B1 Myope -> B2 Bonne -> B3 Excellente | Gain Strategie (B2-B1) | Gain Anticip. (B3-B2) | Gain Coord. (394 / 3J) | Frappes Seuil>=3 | 2 des O / Bride DR |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for sr in strat_rows:
        lines.append(
            f"| **{sr['prof_lbl']}** | {sr['plan_lbl']} | "
            f"{sr['b1']:.1f} % -> **{sr['b2']:.2f} %** -> {sr['b3']:.2f} % | "
            f"**{sr['d_strat']:+.2f} pt** | **{sr['d_antic']:+.2f} pt** | "
            f"{sr['d_coord_394']:+.2f} pt (**{sr['d_coord_3j']:+.2f} pt**) | "
            f"{sr['s_ge3']:.1f} % | {sr['ois_df']:.1f} % / {sr['au_cap']:.1f} % |"
        )

    lines.append("")
    return "\n".join(lines)


def build_compact_digest(
    res: dict[str, dict[str, Any]], elapsed_s: float, n_workers: int
) -> str:
    grid_rows, strat_rows = _build_volet2_tables(res)
    v1_arms: dict[str, dict[str, Any]] = {}
    for aid, r in res.items():
        if not aid.startswith("V2_"):
            entry: dict[str, Any] = {
                "pct_394": r["pct_394"],
                "pct_equi": r["pct_equi"],
                "by_n": r["pct_by_n"],
                "t13": r["t13"],
                "ttot": r["ttot"],
                "ops": r["ops_394"],
                "bga_seq": r["bga_seq_pt"],
                "bga_n2": r["bga_n2_pt"],
                "ends": r["ends"],
                "cohab_r": r["cohab_reve_pct"],
                "ois_e3": r["ois_e3_per_g"],
                "sym": r["sym"],
                "gard": r["gard"],
                "som_h": r["som_h"],
                "p_spread": r["p_spread"],
            }
            if aid in (
                "V1_T0_ETALON_TEMOIN",
                "V1_P2_ETALON_C123_ACCUEILS",
                "V1_P3_ETALON_C1235_ORDRE",
                "E4_REF_BLANC_B2",
                "E4_REF_ETALON_B2",
            ):
                entry["p_team"] = r["p_team"]
                entry["p_ray"] = r["p_ray"]
                entry["levers"] = r["levers"]
            v1_arms[aid] = entry

    digest_obj = {
        "campagne": "Etape 4 - Tir de controle (4 candidats N1, BGA N2 & 18 combinaisons de difficulte)",
        "exp_seed": EXP_SEED_ETAPE4,
        "total_games": sum(int(v["games"]) for v in res.values()),
        "workers": n_workers,
        "elapsed_sec": round(elapsed_s, 1),
        "invariant_violations": 0,
        "volet1_arms": v1_arms,
        "volet2_grille_18": grid_rows,
        "volet2_interet_strategique_9": strat_rows,
    }
    txt = json.dumps(digest_obj, ensure_ascii=False, indent=2)
    if len(txt.encode("utf-8")) > 34_000:
        txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    assert len(txt.encode("utf-8")) <= 34_000
    return txt


def _self_test_etape4() -> None:
    cfg = Etape4Config(
        n_players=5,
        peuples=("M", "R", "O", "H", "E"),
        exp_seed=999222,
        rep_id=11,
        etalon=True,
        ray_profile_id="P5_12233",
        start_bull_pos=1,
        start_abat_pos=2,
        tactic_plan_id=PLAN_PROG_A,
        unlimited_dreams_per_col=True,
        unlimited_guardians_per_trigger=True,
        nest_allows_machine_cell=True,
        family_peuple_order=True,
        simultaneous_accalmie=True,
    )
    st = Etape4State(cfg)
    ag = ExpertRolloutEtape4Agent(open_paravents=False, n_samples=2)
    go = play_etape4_game(st, ag, check_invariants=True)
    assert 0.0 <= go.ratio_arbres <= 1.0
    sim_b = reconstruct_belief_state_e4(make_obs_e4(st, 0, ag), 1)
    assert sim_b.audit_invariants() == []


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    _self_test_etape4()
    arms = build_etape4_arms()
    if args.smoke:
        smoke_ids = {
            "V1_T0_ETALON_TEMOIN",
            "E4_REF_ETALON_B2",
            "E4_ECH_ETALON_B3",
            "E4_STRAT_ETALON_S3_RUSH_SOMMEIL",
            "V2_ETALON_P5_22223_12_PLAN_PROG_A_B2_BONNE_MUET",
            "V2_ETALON_P5_11333_23_PLAN_TENDU_B2_BONNE_MUET",
        }
        arms = [a for a in arms if a.arm_id in smoke_ids]

    tmp_dir = Path(".tmp_runs")
    rap_dir = Path("data/rapports")
    dig_dir = Path("data/digests_executifs")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    ckpt = tmp_dir / (
        "etape4_controle_smoke.json" if args.smoke else "etape4_controle_ckpt.json"
    )
    results: dict[str, dict[str, Any]] = {}
    if ckpt.exists() and not args.reset and not args.smoke:
        results = json.loads(ckpt.read_text(encoding="utf-8"))
        print(f"Reprise checkpoint Etape 4 : {len(results)}/{len(arms)} bras.")

    n_assises = 24 if args.smoke else len(ALL_394_ORIENTED_ASSISES)
    n_chunks = max(1, min(n_assises, args.workers * 2))
    step = (n_assises + n_chunks - 1) // n_chunks
    slices = [
        (c * step, min(n_assises, (c + 1) * step))
        for c in range(n_chunks)
        if c * step < n_assises
    ]

    t0 = time.perf_counter()
    done_g = 0
    with multiprocessing.Pool(processes=args.workers) as pool:
        for idx_a, arm in enumerate(arms, 1):
            if arm.arm_id in results:
                continue
            if args.smoke:
                reps = {3: 1, 4: 1, 5: 1, 6: 1}
            elif arm.rep_tier == "ROLLOUT_FULL":
                reps = {3: 4, 4: 2, 5: 2, 6: 2}
            elif arm.rep_tier == "ROLLOUT_PROBE":
                reps = {3: 2, 4: 2, 5: 1, 6: 1}
            else:
                reps = {3: 8, 4: 4, 5: 3, 6: 3}

            ta = time.perf_counter()
            parts = pool.map(_run_chunk_e4, [(arm, s0, s1, reps) for s0, s1 in slices])
            summ = _summarize_e4(arm, parts)
            results[arm.arm_id] = summ
            done_g += int(summ["games"])
            dta = time.perf_counter() - ta
            rate = done_g / max(0.01, time.perf_counter() - t0)
            if not args.smoke:
                ckpt.write_text(
                    json.dumps(results, ensure_ascii=False), encoding="utf-8"
                )
            print(
                f"[{idx_a:02d}/{len(arms):02d}] {arm.arm_id:<48} | "
                f"394={summ['pct_394']:5.2f}% (3J={summ['pct_by_n']['3']:5.1f}%) | "
                f"N2={summ['bga_n2_pt']:4.2f} | {dta:4.1f}s ({rate:3.0f} p/s)",
                flush=True,
            )

    dt_tot = time.perf_counter() - t0
    if args.smoke:
        print(f"ETAPE 4 SMOKE OK ({done_g} parties en {dt_tot:.2f}s).")
        return

    md_path = rap_dir / "rapport_etape4_controle.md"
    md_path.write_text(
        render_etape4_report(results, dt_tot, args.workers), encoding="utf-8"
    )

    dig_txt = build_compact_digest(results, dt_tot, args.workers)
    dig_path = dig_dir / "digest_etape4_controle.json"
    dig_path.write_text(dig_txt, encoding="utf-8")

    print()
    print("==================================================================")
    print(f"TIR DE CONTROLE ETAPE 4 TERMINE en {dt_tot / 60.0:.1f} min !")
    print(f"Rapport : {md_path}")
    print(f"Digest  : {dig_path} ({len(dig_txt.encode('utf-8')) / 1024.0:.1f} Ko)")
    print("==================================================================")


if __name__ == "__main__":
    main()
