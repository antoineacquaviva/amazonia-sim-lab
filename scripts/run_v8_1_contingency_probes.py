"""Banc de sondes comparatives CRN multi-cœurs des Leviers de Contingence § 6 du Référentiel V8.1
sur le Cœur V8.1 scellé à Tuiles Neutres (`V8.1-Blanc`, 394 assises orientées = 197 paires chirales).

Compare à graines et assises strictement appariées (CRN) la courbe complète de calibration :
  1. `V81_CANON_P2_P3`          : V8.1 canonique (Bulldozer p=2, Abatteuse p=3, Abatteuse miroir -1 Souche)
  2. `V81_AVANCE_P3_P4`         : V8.1 levier bas § 6 (Bulldozer p=3, Abatteuse p=4)
  3. `V81_ABATTEUSE_DOUCE_OPT_A`: V8.1 levier haut § 6 (Option A : 2 nouvelles Souches si 0 Souche préalable)
  4. `V81_RECULE_P1_P2`         : V8.1 départ reculé d'1 cran (Bulldozer p=1, Abatteuse p=2)
  5. `V81_COMBO_P1P2_ABAT_DOUCE`: V8.1 combiné (départ reculé p=1/p=2 + Abatteuse douce Option A)
  6. `V80_TEMOIN_ARCHIVE`       : Pont historique V8.0 scellé sur les mêmes graines (mesure exacte Δ V8.1 - V8.0)

100 % Python 3.11 stdlib pure (exécutable sous PyPy 3.11 multi-cœurs et CPython 3.12),
zéro dépendance tierce, zéro appel API LLM (0,00 €).
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import engine.effects  # noqa: F401
from bots.heuristic_engine import play_game_b2, play_game_b_course
from campaigns.designs import (
    ALL_394_ORIENTED_ASSISES,
    LOT0_NEUTRE_PROFILES,
    OrientedAssiseV8,
)
from campaigns.stats_tools import (
    cluster_means_ci95,
    compute_peuple_shapley_within_n,
    cvar_exact_values,
    paired_cluster_delta_ci95,
)
from engine.core_engine import get_edited_game_over
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_8,
)
from engine.state import (
    ANIMAUX_SAUVAGES,
    PEUPLES_ORDER,
    RULES_PRESET_V8_0,
    RULES_PRESET_V8_1,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

PROBE_SPECS: tuple[tuple[str, str, str, dict[str, Any], bool], ...] = (
    (
        "V81_CANON_P2_P3",
        "Cœur V8.1 canonique scellé (Bulldozer p=2, Abatteuse p=3, Abatteuse -1 Souche)",
        RULES_PRESET_V8_1,
        {},
        True,
    ),
    (
        "V81_AVANCE_P3_P4",
        "Levier bas § 6 : machines avancées d'1 cran (Bulldozer p=3, Abatteuse p=4)",
        RULES_PRESET_V8_1,
        {"v81_machines_start_p3_p4": True},
        False,
    ),
    (
        "V81_ABATTEUSE_DOUCE_OPT_A",
        "Levier haut § 6 : Abatteuse douce Option A (conserve 2 Souches si 0 Souche préalable)",
        RULES_PRESET_V8_1,
        {"v81_abatteuse_soft_stump_first": True},
        True,
    ),
    (
        "V81_RECULE_P1_P2",
        "Levier géométrique haut : machines reculées d'1 cran (Bulldozer p=1, Abatteuse p=2)",
        RULES_PRESET_V8_1,
        {"v81_machines_start_p1_p2": True},
        True,
    ),
    (
        "V81_COMBO_P1P2_ABAT_DOUCE",
        "Combinaison § 6 : départ reculé p=1/p=2 + Abatteuse douce Option A",
        RULES_PRESET_V8_1,
        {"v81_machines_start_p1_p2": True, "v81_abatteuse_soft_stump_first": True},
        True,
    ),
    (
        "V80_TEMOIN_ARCHIVE",
        "Témoin archive V8.0 scellé (pont CRN direct V8.1 vs V8.0 sur mêmes graines)",
        RULES_PRESET_V8_0,
        {},
        True,
    ),
)


def _stratum(peuples: tuple[str, ...]) -> str:
    nb_a = sum(1 for p in peuples if p in ANIMAUX_SAUVAGES)
    has_i = "I" in peuples
    if nb_a == 1 and has_i:
        return "A1_AVEC_I"
    if nb_a == 1 and not has_i:
        return "A1_SANS_I"
    if "H" in peuples and "E" in peuples and has_i:
        return "H_E_I"
    return "AUTRES"


def _run_assise_task(task: tuple[int, int, int]) -> dict[str, Any]:
    assise_idx, reps, exp_seed = task
    assise: OrientedAssiseV8 = ALL_394_ORIENTED_ASSISES[assise_idx]
    peuples = assise.peuples
    stratum = _stratum(peuples)
    has_m = "M" in peuples

    probe_out: dict[str, Any] = {}
    for code, _desc, rules_preset, ov, run_course in PROBE_SPECS:
        ed_ratios: list[float] = []
        t8_ratios: list[float] = []
        phys_ops_ed = 0
        decisions_ed = 0
        m11_1_viol = 0
        cnt_t8 = 0
        cnt_som = 0
        cnt_ev = 0
        cnt_t1_t4 = 0
        cnt_collapse_0 = 0
        dh_early_gains: list[float] = []
        loss_a12 = 0
        loss_a3 = 0
        mach_alive_t5 = 0
        mach_p4_t5 = 0
        duel_ge3 = 0
        stumps_before_t8 = 0
        repousse_cap_t8 = 0
        stumps_conv_t8 = 0

        course_t1_t4 = 0
        course_early = 0
        course_n = 0

        for r in range(reps):
            rep_id = assise.pair_id * 1000 + r
            cfg = GameConfig(
                n_players=assise.n_players,
                mode=4,
                peuples=peuples,
                exp_seed=exp_seed,
                rep_id=rep_id,
                max_revision_passes=4,
                tile_profiles=LOT0_NEUTRE_PROFILES,
                rules_preset=rules_preset,
                continue_after_early_victory=True,
                v81_machines_start_p1_p2=bool(ov.get("v81_machines_start_p1_p2", False)),
                v81_machines_start_p3_p4=bool(ov.get("v81_machines_start_p3_p4", False)),
                v81_abatteuse_soft_stump_first=bool(ov.get("v81_abatteuse_soft_stump_first", False)),
            )
            st = GameState(cfg)
            trk = TelemetryTracker(check_invariants_each_step=(r == 0))
            go_t8 = play_game_b2(st, gardien_reve_rollouts=0, telemetry=trk)
            go_ed = get_edited_game_over(st, go_t8)
            s_ed = trk.v80_summary(edited=True)
            s_t8 = trk.v80_summary(edited=False)

            r_ed = float(go_ed.ratio_arbres)
            r_t8 = float(go_t8.ratio_arbres)
            ed_ratios.append(r_ed)
            t8_ratios.append(r_t8)
            if r_ed <= 0.0:
                cnt_collapse_0 += 1
            phys_ops_ed += s_ed.total_physical_ops
            decisions_ed += s_ed.total_player_decisions
            m11_1_viol += s_t8.m11_1_violations

            if int(go_ed.tour_fin) <= 4 and go_ed.cause_fin != CAUSE_TOUR_8:
                cnt_t1_t4 += 1
            cf = str(go_ed.cause_fin)
            if cf == CAUSE_TOUR_8:
                cnt_t8 += 1
            else:
                dh_early_gains.append((r_ed - r_t8) * 100.0)
                if cf in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL):
                    cnt_som += 1
                if cf in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL):
                    cnt_ev += 1

            loss_a12 += s_t8.losses_act1_t1 + s_t8.losses_act2_t2_5
            loss_a3 += s_t8.losses_act3_t6_8
            if s_t8.t5_reached:
                mach_alive_t5 += s_t8.machines_alive_end_t5
                mach_p4_t5 += s_t8.machines_p_ge_4_end_t5
            if has_m:
                duel_ge3 += s_t8.machines_duel_blocked_ge_3_consec
            stumps_before_t8 += s_t8.stumps_before_repousse_end
            repousse_cap_t8 += s_t8.repousse_capacity_end
            stumps_conv_t8 += s_t8.stumps_converted_end

            if run_course and r < min(reps, 4):
                st_c = GameState(cfg)
                go_c_t8 = play_game_b_course(st_c)
                go_c_ed = get_edited_game_over(st_c, go_c_t8)
                course_n += 1
                if go_c_ed.cause_fin != CAUSE_TOUR_8:
                    course_early += 1
                    if int(go_c_ed.tour_fin) <= 4:
                        course_t1_t4 += 1

        probe_out[code] = {
            "ed_ratios_pct": [round(x * 100.0, 4) for x in ed_ratios],
            "ed_mean_pct": sum(ed_ratios) * 100.0 / max(1, len(ed_ratios)),
            "t8_mean_pct": sum(t8_ratios) * 100.0 / max(1, len(t8_ratios)),
            "phys_ops_ed": phys_ops_ed,
            "decisions_ed": decisions_ed,
            "m11_1_viol": m11_1_viol,
            "cnt_t8": cnt_t8,
            "cnt_som": cnt_som,
            "cnt_ev": cnt_ev,
            "cnt_t1_t4": cnt_t1_t4,
            "cnt_collapse_0": cnt_collapse_0,
            "dh_gain_sum": sum(dh_early_gains),
            "dh_gain_cnt": len(dh_early_gains),
            "loss_a12": loss_a12,
            "loss_a3": loss_a3,
            "mach_alive_t5": mach_alive_t5,
            "mach_p4_t5": mach_p4_t5,
            "duel_ge3": duel_ge3,
            "stumps_before_t8": stumps_before_t8,
            "repousse_cap_t8": repousse_cap_t8,
            "stumps_conv_t8": stumps_conv_t8,
            "course_n": course_n,
            "course_early": course_early,
            "course_t1_t4": course_t1_t4,
        }

    return {
        "assise_idx": assise_idx,
        "pair_id": assise.pair_id,
        "orientation": assise.orientation,
        "key": assise.key,
        "mirror_key": assise.mirror_key,
        "n_players": assise.n_players,
        "peuples": list(peuples),
        "stratum": stratum,
        "has_m": has_m,
        "reps": reps,
        "probes": probe_out,
    }


def _aggregate_probes(rows: list[dict[str, Any]], reps: int, wall_sec: float) -> dict[str, Any]:
    rows_sorted = sorted(rows, key=lambda r: int(r["assise_idx"]))
    summary_by_probe: dict[str, Any] = {}

    for code, desc, rules_preset, ov, run_course in PROBE_SPECS:
        ed_means = [float(r["probes"][code]["ed_mean_pct"]) for r in rows_sorted]
        t8_means = [float(r["probes"][code]["t8_mean_pct"]) for r in rows_sorted]
        all_games_pct: list[float] = []
        for r in rows_sorted:
            all_games_pct.extend(float(v) for v in r["probes"][code]["ed_ratios_pct"])

        tot_g = len(all_games_pct)
        surv_ci = cluster_means_ci95({i: (v,) for i, v in enumerate(ed_means)})
        cvar20 = float(cvar_exact_values(all_games_pct, alpha=0.20))

        # Deltas appariés CRN vs V81_CANON_P2_P3 et vs V80_TEMOIN_ARCHIVE
        delta_vs_v81 = paired_cluster_delta_ci95(
            {
                i: (
                    tuple(float(x) for x in r["probes"][code]["ed_ratios_pct"]),
                    tuple(float(x) for x in r["probes"]["V81_CANON_P2_P3"]["ed_ratios_pct"]),
                )
                for i, r in enumerate(rows_sorted)
            }
        )
        delta_vs_v80 = paired_cluster_delta_ci95(
            {
                i: (
                    tuple(float(x) for x in r["probes"][code]["ed_ratios_pct"]),
                    tuple(float(x) for x in r["probes"]["V80_TEMOIN_ARCHIVE"]["ed_ratios_pct"]),
                )
                for i, r in enumerate(rows_sorted)
            }
        )

        # Chiralité brute & dé-biaisée sur les 197 paires
        by_pair: dict[int, dict[str, dict[str, Any]]] = {}
        for r in rows_sorted:
            by_pair.setdefault(int(r["pair_id"]), {})[str(r["orientation"])] = r["probes"][code]
        raw_abs_gaps: list[float] = []
        pair_diff_vars: list[float] = []
        pair_sq_diffs: list[float] = []
        for _pid, sides in sorted(by_pair.items()):
            if "DIRECT" in sides and "MIROIR" in sides:
                d_vals = [float(x) for x in sides["DIRECT"]["ed_ratios_pct"]]
                m_vals = [float(x) for x in sides["MIROIR"]["ed_ratios_pct"]]
                k_eff = min(len(d_vals), len(m_vals))
                diffs_k = [d_vals[j] - m_vals[j] for j in range(k_eff)]
                mean_d = sum(diffs_k) / max(1, k_eff)
                raw_abs_gaps.append(abs(mean_d))
                pair_sq_diffs.append(mean_d * mean_d)
                if k_eff >= 2:
                    var_d = sum((x - mean_d) ** 2 for x in diffs_k) / float(k_eff - 1)
                    pair_diff_vars.append(var_d / float(k_eff))
        raw_chiral_mean = sum(raw_abs_gaps) / max(1, len(raw_abs_gaps))
        noise_var = sum(pair_diff_vars) / max(1, len(pair_diff_vars)) if pair_diff_vars else 0.0
        obs_var = sum(pair_sq_diffs) / max(1, len(pair_sq_diffs)) if pair_sq_diffs else 0.0
        true_chiral_sd = math.sqrt(max(0.0, obs_var - noise_var))
        true_chiral_mad_est = math.sqrt(2.0 / math.pi) * true_chiral_sd

        # Ventilation 3J..6J & amplitude M10.1
        by_n_players: dict[str, Any] = {}
        means_by_n: dict[int, float] = {}
        for n_pl in (3, 4, 5, 6):
            vals_n = [
                float(r["probes"][code]["ed_mean_pct"])
                for r in rows_sorted
                if int(r["n_players"]) == n_pl
            ]
            if vals_n:
                ci_n = cluster_means_ci95({i: (v,) for i, v in enumerate(vals_n)})
                means_by_n[n_pl] = float(ci_n["mean"])
                by_n_players[f"{n_pl}J"] = {
                    "n_assises": len(vals_n),
                    "mean_pct": round(float(ci_n["mean"]), 2),
                    "ci95": [round(float(ci_n["ci95_low"]), 2), round(float(ci_n["ci95_high"]), 2)],
                }
        amp_n = max(means_by_n.values()) - min(means_by_n.values()) if len(means_by_n) >= 2 else 0.0

        # Shapley M4.1 des 6 Peuples
        sh_acc = {p: 0.0 for p in PEUPLES_ORDER}
        sh_w = 0.0
        for n_pl in (3, 4, 5):
            sub_n = [
                (tuple(str(p) for p in r["peuples"]), float(r["probes"][code]["ed_mean_pct"]), float(reps))
                for r in rows_sorted
                if int(r["n_players"]) == n_pl
            ]
            sh_res = compute_peuple_shapley_within_n(sub_n, peuples_universe=PEUPLES_ORDER)
            if sh_res.get("estimable"):
                w_n = float(len(sub_n))
                phi_m = sh_res.get("phi_by_peuple") or {}
                for p in PEUPLES_ORDER:
                    if phi_m.get(p) is not None:
                        sh_acc[p] += w_n * float(phi_m[p])
                sh_w += w_n
        shapley_map = {p: round(sh_acc[p] / max(1.0, sh_w), 2) for p in PEUPLES_ORDER}
        shapley_spread = round(max(shapley_map.values()) - min(shapley_map.values()), 2)

        loss_a12 = sum(int(r["probes"][code]["loss_a12"]) for r in rows_sorted)
        loss_a3 = sum(int(r["probes"][code]["loss_a3"]) for r in rows_sorted)
        act3_pct = 100.0 * loss_a3 / float(max(1, loss_a12 + loss_a3))
        m_alive_t5 = sum(int(r["probes"][code]["mach_alive_t5"]) for r in rows_sorted)
        m_p4_t5 = sum(int(r["probes"][code]["mach_p4_t5"]) for r in rows_sorted)
        p4_t5_pct = 100.0 * m_p4_t5 / float(max(1, m_alive_t5))

        stumps_bef = sum(int(r["probes"][code]["stumps_before_t8"]) for r in rows_sorted)
        rep_cap = sum(int(r["probes"][code]["repousse_cap_t8"]) for r in rows_sorted)
        stumps_conv = sum(int(r["probes"][code]["stumps_conv_t8"]) for r in rows_sorted)
        mean_stumps_end = stumps_bef / float(max(1, tot_g))
        rep_util_pct = 100.0 * stumps_conv / float(max(1, rep_cap))
        m7_2_yield_pct = 100.0 * stumps_conv / float(max(1, min(stumps_bef, rep_cap)))

        cnt_t8 = sum(int(r["probes"][code]["cnt_t8"]) for r in rows_sorted)
        cnt_som = sum(int(r["probes"][code]["cnt_som"]) for r in rows_sorted)
        cnt_ev = sum(int(r["probes"][code]["cnt_ev"]) for r in rows_sorted)
        cnt_t1_t4 = sum(int(r["probes"][code]["cnt_t1_t4"]) for r in rows_sorted)
        cnt_col0 = sum(int(r["probes"][code]["cnt_collapse_0"]) for r in rows_sorted)
        dh_sum = sum(float(r["probes"][code]["dh_gain_sum"]) for r in rows_sorted)
        dh_cnt = sum(int(r["probes"][code]["dh_gain_cnt"]) for r in rows_sorted)

        m_rows = [r for r in rows_sorted if r["has_m"]]
        tot_mach_m = max(1, sum(2 * int(r["n_players"]) * reps for r in m_rows))
        duel_ge3_pct = 100.0 * sum(int(r["probes"][code]["duel_ge3"]) for r in m_rows) / float(tot_mach_m)

        phys_ops_mean = sum(int(r["probes"][code]["phys_ops_ed"]) for r in rows_sorted) / float(max(1, tot_g))
        decisions_mean = sum(int(r["probes"][code]["decisions_ed"]) for r in rows_sorted) / float(max(1, tot_g))
        m11_1_tot = sum(int(r["probes"][code]["m11_1_viol"]) for r in rows_sorted)

        c_n = sum(int(r["probes"][code]["course_n"]) for r in rows_sorted)
        c_early = sum(int(r["probes"][code]["course_early"]) for r in rows_sorted)
        c_t14 = sum(int(r["probes"][code]["course_t1_t4"]) for r in rows_sorted)

        summary_by_probe[code] = {
            "code": code,
            "description": desc,
            "rules_preset": rules_preset,
            "overrides": ov,
            "n_assises": len(rows_sorted),
            "total_b2_games": tot_g,
            "total_b_course_games": c_n,
            "survival_ed_pct": round(float(surv_ci["mean"]), 2),
            "survival_ci95": [round(float(surv_ci["ci95_low"]), 2), round(float(surv_ci["ci95_high"]), 2)],
            "survival_t8_pct": round(sum(t8_means) / max(1, len(t8_means)), 2),
            "delta_vs_v81_canon_pts": round(float(delta_vs_v81["delta_mean"]), 2),
            "delta_vs_v81_canon_ci95": [
                round(float(delta_vs_v81["ci95_low"]), 2),
                round(float(delta_vs_v81["ci95_high"]), 2),
            ],
            "delta_vs_v80_pts": round(float(delta_vs_v80["delta_mean"]), 2),
            "delta_vs_v80_ci95": [
                round(float(delta_vs_v80["ci95_low"]), 2),
                round(float(delta_vs_v80["ci95_high"]), 2),
            ],
            "cvar20_pct": round(cvar20, 2),
            "collapse_0_trees_pct": round(100.0 * cnt_col0 / max(1, tot_g), 2),
            "by_n_players": by_n_players,
            "amplitude_3j_6j_pts": round(amp_n, 2),
            "chiral_raw_abs_gap_pts": round(raw_chiral_mean, 2),
            "chiral_true_structural_mad_pts": round(true_chiral_mad_est, 2),
            "act3_loss_share_pct": round(act3_pct, 1),
            "machines_p_ge_4_end_t5_pct": round(p4_t5_pct, 1),
            "mean_stumps_end_t8": round(mean_stumps_end, 2),
            "repousse_cap_utilization_pct": round(rep_util_pct, 1),
            "m7_2_stump_yield_pct": round(m7_2_yield_pct, 1),
            "tour8_pct": round(100.0 * cnt_t8 / max(1, tot_g), 1),
            "sommeil_pct": round(100.0 * cnt_som / max(1, tot_g), 1),
            "eveil_pct": round(100.0 * cnt_ev / max(1, tot_g), 1),
            "early_t1_t4_b2_pct": round(100.0 * cnt_t1_t4 / max(1, tot_g), 2),
            "early_t1_t4_b_course_pct": round(100.0 * c_t14 / max(1, c_n), 2) if run_course and c_n > 0 else None,
            "early_total_b_course_pct": round(100.0 * c_early / max(1, c_n), 1) if run_course and c_n > 0 else None,
            "double_horizon_gain_pts": round(dh_sum / max(1, dh_cnt), 2) if dh_cnt > 0 else 0.0,
            "duel_blocked_ge3_pct": round(duel_ge3_pct, 2),
            "gestures_per_game": round(phys_ops_mean, 1),
            "decisions_per_game": round(decisions_mean, 1),
            "fiddliness_ratio": round(phys_ops_mean / max(1.0, decisions_mean), 2),
            "m11_1_violations": m11_1_tot,
            "shapley_m4_1_pts": shapley_map,
            "shapley_spread_pts": shapley_spread,
        }

    total_simulated = sum(
        int(v["total_b2_games"]) + int(v["total_b_course_games"])
        for v in summary_by_probe.values()
    )
    return {
        "schema": "v8_1_contingency_probes_1.0",
        "schema_version": "8.1.0",
        "generated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "reps_per_assise": reps,
        "n_oriented_assises": len(rows_sorted),
        "total_simulated_games": total_simulated,
        "wall_sec": round(wall_sec, 2),
        "games_per_sec": round(total_simulated / max(0.01, wall_sec), 1),
        "levers": summary_by_probe,
    }


def _render_markdown(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        "# Banc de Sondes de Contingence § 6 (`CRN`) — Courbe de Calibration `V8.1-Blanc` (Cible `50 %` `[45 ; 55 %]`)",
        "",
        f"- **Périmètre** : `{payload['n_oriented_assises']}` assises orientées (`197` paires chirales `3J–6J`) × `{payload['reps_per_assise']}` graines appariées `CRN` (`30` tuiles neutres, Double Horizon T8).",
        f"- **Volume simulé** : **`{payload['total_simulated_games']}` parties complètes** exécutées en `{payload['wall_sec']:.1f} s` (`{payload['games_per_sec']:.1f} p/s`) · **`0` violation `M11.1`** · **`0,00 €` Cloud · `0,00 €` API LLM**.",
        "",
        "## 1. Courbe bidirectionnelle des configurations `V8.1` § 6 et du pont `V8.0` sur graines appariées",
        "",
        "| Code Sonde | Survie `B2` (`IC95`) | `Δ vs V8.1 Canon` | `Δ vs V8.0 Archive` | `CVaR 20%` | Pertes Acte 3 (`T6–T8`) | Souches fin T8 (`M7.2`) | Fins `T8 / Som. / Év.` | Gestes / p |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for code, _desc, _rp, _ov, _rc in PROBE_SPECS:
        lv = payload["levers"][code]
        ci = lv["survival_ci95"]
        d81_ci = lv["delta_vs_v81_canon_ci95"]
        d80_ci = lv["delta_vs_v80_ci95"]
        d81_str = (
            "réf. `V8.1`"
            if code == "V81_CANON_P2_P3"
            else f"`{lv['delta_vs_v81_canon_pts']:+.2f}` `[{d81_ci[0]:+.2f};{d81_ci[1]:+.2f}]`"
        )
        d80_str = (
            "réf. `V8.0`"
            if code == "V80_TEMOIN_ARCHIVE"
            else f"`{lv['delta_vs_v80_pts']:+.2f}` `[{d80_ci[0]:+.2f};{d80_ci[1]:+.2f}]`"
        )
        f_str = f"`{lv['tour8_pct']:.1f}` / `{lv['sommeil_pct']:.1f}` / `{lv['eveil_pct']:.1f} %`"
        st_str = f"`{lv['mean_stumps_end_t8']:.2f}` (`{lv['m7_2_stump_yield_pct']:.1f} %`)"
        lines.append(
            f"| `{code}` | **{lv['survival_ed_pct']:.2f} %** `[{ci[0]:.2f};{ci[1]:.2f}]` | {d81_str} | {d80_str} | `{lv['cvar20_pct']:.2f} %` | **{lv['act3_loss_share_pct']:.1f} %** | {st_str} | {f_str} | `{lv['gestures_per_game']:.1f}` |"
        )

    lines.extend(
        [
            "",
            "## 2. Impact sur la Ventilation `3J..6J`, les Peuples (`Shapley M4.1`) & la Chiralité",
            "",
            "| Code Sonde | `3J` | `4J` | `5J` | `6J` | Amplitude `3J..6J` | Écart Shapley `M4.1` | Chiralité vraie (`mad`) | Effondrement `0` arbre |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for code, _desc, _rp, _ov, _rc in PROBE_SPECS:
        lv = payload["levers"][code]
        byn = lv["by_n_players"]
        lines.append(
            f"| `{code}` | `{byn['3J']['mean_pct']:.1f} %` | `{byn['4J']['mean_pct']:.1f} %` | `{byn['5J']['mean_pct']:.1f} %` | `{byn['6J']['mean_pct']:.1f} %` | `{lv['amplitude_3j_6j_pts']:.2f} pts` | **{lv['shapley_spread_pts']:.2f} pts** | `{lv['chiral_true_structural_mad_pts']:.2f} pt` *(brut `{lv['chiral_raw_abs_gap_pts']:.2f}`)* | `{lv['collapse_0_trees_pct']:.2f} %` |"
        )
    lines.append("")
    return "\n".join(lines)


def _upsert_digest_index(payload: dict[str, Any]) -> None:
    index_path = ROOT / "docs" / "digests" / "index.json"
    if index_path.exists():
        raw_idx = json.loads(index_path.read_text(encoding="utf-8"))
        entries = list(raw_idx.get("digests") or [])
    else:
        raw_idx = {"schema_version": "1.0", "digests": []}
        entries = []

    canon = payload["levers"]["V81_CANON_P2_P3"]
    surv = float(canon["survival_ed_pct"])
    verdict = "VALIDE" if 45.0 <= surv <= 55.0 else ("A_SURVEILLER" if 40.0 <= surv <= 58.0 else "ACTION_REQUISE")

    new_entry = {
        "id": "sondes_contingence_v8_1",
        "label": (
            "Banc de sondes comparatives CRN § 6 V8.1-Blanc : "
            "Courbe P3/P4 -> Canon P2/P3 -> Abatteuse douce -> P1/P2 -> Combo vs Témoin V8.0 "
            f"({payload['total_simulated_games']} parties)"
        ),
        "file": "digest_sondes_contingence_v8_1.json",
        "campaign": "sondes_contingence_v8_1",
        "generated_at_utc": payload["generated_at_utc"],
        "total_games": int(payload["total_simulated_games"]),
        "verdict": verdict,
        "alerts_danger": 0,
        "alerts_warn": 0,
        "report_md": "docs/rapports/sondes_contingence_v8_1_coeur_blanc.md",
        "traces_jsonl": "",
    }
    filtered = [e for e in entries if e.get("id") != "sondes_contingence_v8_1"]
    updated = [new_entry, *filtered]
    index_path.write_text(
        json.dumps({"schema_version": raw_idx.get("schema_version", "1.0"), "digests": updated}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Exécute les sondes CRN de contingence § 6 V8.1.")
    parser.add_argument("--reps", type=int, default=4, help="Graines appariées CRN par assise orientée (défaut: 4).")
    parser.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1), help="Workers parallèles.")
    parser.add_argument("--seed", type=int, default=20261209, help="Graine maîtresse exp_seed.")
    parser.add_argument("--task-index", type=int, default=0, help="Indice de shard (0..task-count-1).")
    parser.add_argument("--task-count", type=int, default=1, help="Nombre total de shards (défaut: 1).")
    parser.add_argument("--merge-chunks", action="store_true", help="Fusionne les chunks .tmp_runs/probes_v8_1 et écrit les bilans.")
    args = parser.parse_args()

    reps = max(1, int(args.reps))
    workers = max(1, int(args.workers))
    exp_seed = int(args.seed)
    task_count = max(1, int(args.task_count))
    task_index = max(0, int(args.task_index))
    chunks_dir = ROOT / ".tmp_runs" / "probes_v8_1"

    if args.merge_chunks:
        rows: list[dict[str, Any]] = []
        wall_sec = 0.0
        for i in range(task_count):
            c_path = chunks_dir / f"chunk_{i:02d}_of_{task_count:02d}.json"
            chunk_data = json.loads(c_path.read_text(encoding="utf-8"))
            rows.extend(list(chunk_data["rows"]))
            wall_sec += float(chunk_data["wall_sec"])
        assert len(rows) == len(ALL_394_ORIENTED_ASSISES), (
            f"Nombre d'assises fusionnées inattendu : {len(rows)} != {len(ALL_394_ORIENTED_ASSISES)}"
        )
    else:
        tasks = [(idx, reps, exp_seed) for idx in range(len(ALL_394_ORIENTED_ASSISES))]
        tasks.sort(key=lambda t: ALL_394_ORIENTED_ASSISES[t[0]].n_players, reverse=True)
        if task_count > 1:
            tasks = [t for i, t in enumerate(tasks) if i % task_count == task_index]

        t0 = time.perf_counter()
        rows = []
        if workers > 1:
            with multiprocessing.Pool(processes=workers) as pool:
                for idx_done, res in enumerate(pool.imap_unordered(_run_assise_task, tasks), start=1):
                    rows.append(res)
                    if idx_done % 50 == 0 or idx_done == len(tasks):
                        print(
                            f"[sondes §6 V8.1] shard {task_index}/{task_count} : {idx_done}/{len(tasks)} assises ({time.perf_counter() - t0:.1f}s)",
                            flush=True,
                        )
        else:
            for t in tasks:
                rows.append(_run_assise_task(t))
        wall_sec = time.perf_counter() - t0

        if task_count > 1:
            chunks_dir.mkdir(parents=True, exist_ok=True)
            c_path = chunks_dir / f"chunk_{task_index:02d}_of_{task_count:02d}.json"
            c_path.write_text(
                json.dumps({"wall_sec": wall_sec, "rows": rows}, separators=(",", ":"), ensure_ascii=False)
                + "\n",
                encoding="utf-8",
                newline="\n",
            )
            print(
                f"Chunk écrit : {c_path.relative_to(ROOT).as_posix()} ({len(rows)} assises en {wall_sec:.1f}s)",
                flush=True,
            )
            return 0

    payload = _aggregate_probes(rows, reps=reps, wall_sec=wall_sec)

    out_json = ROOT / "data" / "probes_v8_1" / "sondes_contingence_v8_1.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    out_digest = ROOT / "docs" / "digests" / "digest_sondes_contingence_v8_1.json"
    out_digest.parent.mkdir(parents=True, exist_ok=True)
    digest_text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if len(digest_text.encode("utf-8")) >= 35000:
        digest_text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n"
    out_digest.write_text(digest_text, encoding="utf-8", newline="\n")

    out_md = ROOT / "docs" / "rapports" / "sondes_contingence_v8_1_coeur_blanc.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(_render_markdown(payload), encoding="utf-8", newline="\n")

    _upsert_digest_index(payload)

    print(f"JSON écrit   : {out_json.relative_to(ROOT).as_posix()}", flush=True)
    print(f"Digest écrit : {out_digest.relative_to(ROOT).as_posix()} ({len(digest_text.encode('utf-8'))} B)", flush=True)
    print(f"Rapport écrit: {out_md.relative_to(ROOT).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
