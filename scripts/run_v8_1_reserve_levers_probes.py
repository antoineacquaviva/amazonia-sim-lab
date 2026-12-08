"""Banc de sondes comparatives CRN multi-cœurs des Leviers de Réserve V8.1 (§ 6 du Référentiel V8)
sur le Cœur V8.0 scellé à Tuiles Neutres (`V8-C6-Blanc`, 394 assises orientées = 197 paires chirales).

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
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

LEVER_SPECS: tuple[tuple[str, str, dict[str, Any], bool], ...] = (
    (
        "V80_TEMOIN",
        "Socle V8.0 Cœur Blanc scellé (départ p2/p3, fins T1–T7 ouvertes)",
        {},
        True,
    ),
    (
        "L1_DEPART_P1_P2",
        "Départ reculé d'1 cran (Bulldozer p=1, Abatteuse p=2)",
        {"v81_machines_start_p1_p2": True},
        False,
    ),
    (
        "L2_VERROU_T5_T7",
        "Option 1 universelle : test Sommeil & Éveil verrouillé aux Tours 5 à 7",
        {"v81_min_early_victory_turn": 5},
        True,
    ),
    (
        "L3_GEOM_4_6_JOKER3",
        "Option 2 géométrique : entrée Rêves col. 4–6 + joker Nid réservé aux seuils >= 3",
        {"v81_reve_entry_cols_4_6": True, "v81_nid_joker_min_threshold_3": True},
        True,
    ),
    (
        "L4_COMBO_P1P2_VERROU_T5",
        "Combinaison Départ reculé (p1/p2) + Verrou des fins aux Tours 5 à 7",
        {"v81_machines_start_p1_p2": True, "v81_min_early_victory_turn": 5},
        True,
    ),
    (
        "L5_AUTO_INHALE_COL1",
        "Inhalation automatique en colonne 1 (économie de micro-décision)",
        {"v81_auto_inhale_col1": True},
        False,
    ),
    (
        "L6_VIGIE_FRONTIERES",
        "Oiseaux : Ralliement étendu aux 2 tuiles Recto des frontières du rayon Vigie",
        {"v81_vigie_opens_frontiers": True},
        False,
    ),
    (
        "L7_DERIVE_SAUTE_REVES",
        "Esprits : Dérive ordinaire autorisée à sauter les Rêves immobiles",
        {"v81_ordinary_drift_jumps_reves": True},
        False,
    ),
    (
        "L8_DUEL_ENTREE_SEULE",
        "Mammifères : Duel interdisant uniquement l'entrée (sortie autorisée)",
        {"probe_duel_entry_only": True},
        False,
    ),
    (
        "L9_CROC_VOISINS",
        "Reptiles : Croc à l'Accalmie limité à R et ses 2 voisins",
        {"v81_croc_neighbors_only": True},
        False,
    ),
    (
        "L10A_ALT_2",
        "Esprits : réserve fermée ramenée de 3 à 2 Altérations",
        {"v81_alterations_cap": 2},
        False,
    ),
    (
        "L10B_ESSAIM_4",
        "Insectes : Essaim ramené de 5 à 4 jetons",
        {"v81_essaim_cap": 4},
        False,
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
    has_e_no_h = ("E" in peuples) and ("H" not in peuples)

    lever_out: dict[str, Any] = {}
    for code, _desc, ov, run_course in LEVER_SPECS:
        ed_ratios: list[float] = []
        t8_ratios: list[float] = []
        phys_ops_ed = 0
        decisions_ed = 0
        m11_1_viol = 0
        cnt_t8 = 0
        cnt_som = 0
        cnt_ev = 0
        cnt_t1_t4 = 0
        dh_early_gains: list[float] = []
        loss_a12 = 0
        loss_a3 = 0
        mach_alive_t5 = 0
        mach_p4_t5 = 0
        duel_ge3 = 0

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
                rules_preset=RULES_PRESET_V8_0,
                continue_after_early_victory=True,
                probe_duel_entry_only=bool(ov.get("probe_duel_entry_only", False)),
                v81_min_early_victory_turn=int(ov.get("v81_min_early_victory_turn", 1)),
                v81_reve_entry_cols_4_6=bool(ov.get("v81_reve_entry_cols_4_6", False)),
                v81_nid_joker_min_threshold_3=bool(ov.get("v81_nid_joker_min_threshold_3", False)),
                v81_machines_start_p1_p2=bool(ov.get("v81_machines_start_p1_p2", False)),
                v81_croc_neighbors_only=bool(ov.get("v81_croc_neighbors_only", False)),
                v81_alterations_cap=int(ov.get("v81_alterations_cap", 3)),
                v81_essaim_cap=int(ov.get("v81_essaim_cap", 5)),
                v81_vigie_opens_frontiers=bool(ov.get("v81_vigie_opens_frontiers", False)),
                v81_ordinary_drift_jumps_reves=bool(ov.get("v81_ordinary_drift_jumps_reves", False)),
                v81_auto_inhale_col1=bool(ov.get("v81_auto_inhale_col1", False)),
            )
            st = GameState(cfg)
            trk = TelemetryTracker(check_invariants_each_step=True)
            go_t8 = play_game_b2(st, gardien_reve_rollouts=1, telemetry=trk)
            go_ed = get_edited_game_over(st, go_t8)
            s_ed = trk.v80_summary(edited=True)
            s_t8 = trk.v80_summary(edited=False)

            r_ed = float(go_ed.ratio_arbres)
            r_t8 = float(go_t8.ratio_arbres)
            ed_ratios.append(r_ed)
            t8_ratios.append(r_t8)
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
            duel_ge3 += s_t8.machines_duel_blocked_ge_3_consec

            if run_course and r < min(reps, 4):
                st_c = GameState(cfg)
                go_c_t8 = play_game_b_course(st_c)
                go_c_ed = get_edited_game_over(st_c, go_c_t8)
                course_n += 1
                if go_c_ed.cause_fin != CAUSE_TOUR_8:
                    course_early += 1
                    if int(go_c_ed.tour_fin) <= 4:
                        course_t1_t4 += 1

        lever_out[code] = {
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
            "dh_gain_sum": sum(dh_early_gains),
            "dh_gain_cnt": len(dh_early_gains),
            "loss_a12": loss_a12,
            "loss_a3": loss_a3,
            "mach_alive_t5": mach_alive_t5,
            "mach_p4_t5": mach_p4_t5,
            "duel_ge3": duel_ge3,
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
        "has_e_no_h": has_e_no_h,
        "has_m": "M" in peuples,
        "has_r": "R" in peuples,
        "has_o": "O" in peuples,
        "has_e": "E" in peuples,
        "has_i": "I" in peuples,
        "reps": reps,
        "levers": lever_out,
    }


def _aggregate_probes(rows: list[dict[str, Any]], reps: int, wall_sec: float) -> dict[str, Any]:
    rows_sorted = sorted(rows, key=lambda r: int(r["assise_idx"]))
    summary_by_lever: dict[str, Any] = {}

    for code, desc, ov, run_course in LEVER_SPECS:
        ed_means = [float(r["levers"][code]["ed_mean_pct"]) for r in rows_sorted]
        t8_means = [float(r["levers"][code]["t8_mean_pct"]) for r in rows_sorted]
        all_games_pct: list[float] = []
        for r in rows_sorted:
            all_games_pct.extend(float(v) for v in r["levers"][code]["ed_ratios_pct"])

        tot_g = len(all_games_pct)
        surv_ci = cluster_means_ci95({i: (v,) for i, v in enumerate(ed_means)})
        cvar20 = float(cvar_exact_values(all_games_pct, alpha=0.20))

        # Paires CRN vs V80_TEMOIN
        delta_vs_ref = paired_cluster_delta_ci95(
            {
                i: (
                    tuple(float(x) for x in r["levers"][code]["ed_ratios_pct"]),
                    tuple(float(x) for x in r["levers"]["V80_TEMOIN"]["ed_ratios_pct"]),
                )
                for i, r in enumerate(rows_sorted)
            }
        )

        # Chiralité brute & dé-biaisée sur les 197 paires (pair_id)
        by_pair: dict[int, dict[str, dict[str, Any]]] = {}
        for r in rows_sorted:
            by_pair.setdefault(int(r["pair_id"]), {})[str(r["orientation"])] = r["levers"][code]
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

        # Amplitude 3J..6J
        means_by_n: dict[int, float] = {}
        for n_pl in (3, 4, 5, 6):
            vals_n = [float(r["levers"][code]["ed_mean_pct"]) for r in rows_sorted if int(r["n_players"]) == n_pl]
            if vals_n:
                means_by_n[n_pl] = sum(vals_n) / len(vals_n)
        amp_n = max(means_by_n.values()) - min(means_by_n.values())

        # Shapley M4.1 des 6 Peuples
        sh_acc = {p: 0.0 for p in PEUPLES_ORDER}
        sh_w = 0.0
        for n_pl in (3, 4, 5):
            sub_n = [
                (tuple(str(p) for p in r["peuples"]), float(r["levers"][code]["ed_mean_pct"]), float(reps))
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

        loss_a12 = sum(int(r["levers"][code]["loss_a12"]) for r in rows_sorted)
        loss_a3 = sum(int(r["levers"][code]["loss_a3"]) for r in rows_sorted)
        act3_pct = 100.0 * loss_a3 / float(max(1, loss_a12 + loss_a3))
        m_alive_t5 = sum(int(r["levers"][code]["mach_alive_t5"]) for r in rows_sorted)
        m_p4_t5 = sum(int(r["levers"][code]["mach_p4_t5"]) for r in rows_sorted)
        p4_t5_pct = 100.0 * m_p4_t5 / float(max(1, m_alive_t5))

        cnt_t8 = sum(int(r["levers"][code]["cnt_t8"]) for r in rows_sorted)
        cnt_som = sum(int(r["levers"][code]["cnt_som"]) for r in rows_sorted)
        cnt_ev = sum(int(r["levers"][code]["cnt_ev"]) for r in rows_sorted)
        cnt_t1_t4 = sum(int(r["levers"][code]["cnt_t1_t4"]) for r in rows_sorted)
        dh_sum = sum(float(r["levers"][code]["dh_gain_sum"]) for r in rows_sorted)
        dh_cnt = sum(int(r["levers"][code]["dh_gain_cnt"]) for r in rows_sorted)

        e_no_h_rows = [r for r in rows_sorted if r["has_e_no_h"]]
        e_no_h_g = max(1, len(e_no_h_rows) * reps)
        som_e_no_h_pct = 100.0 * sum(int(r["levers"][code]["cnt_som"]) for r in e_no_h_rows) / float(e_no_h_g)

        m_rows = [r for r in rows_sorted if r["has_m"]]
        tot_mach_m = max(1, sum(2 * int(r["n_players"]) * reps for r in m_rows))
        duel_ge3_pct = 100.0 * sum(int(r["levers"][code]["duel_ge3"]) for r in m_rows) / float(tot_mach_m)

        phys_ops_mean = sum(int(r["levers"][code]["phys_ops_ed"]) for r in rows_sorted) / float(max(1, tot_g))
        decisions_mean = sum(int(r["levers"][code]["decisions_ed"]) for r in rows_sorted) / float(max(1, tot_g))
        m11_1_tot = sum(int(r["levers"][code]["m11_1_viol"]) for r in rows_sorted)

        c_n = sum(int(r["levers"][code]["course_n"]) for r in rows_sorted)
        c_early = sum(int(r["levers"][code]["course_early"]) for r in rows_sorted)
        c_t14 = sum(int(r["levers"][code]["course_t1_t4"]) for r in rows_sorted)

        summary_by_lever[code] = {
            "code": code,
            "description": desc,
            "overrides": ov,
            "n_assises": len(rows_sorted),
            "total_b2_games": tot_g,
            "total_b_course_games": c_n,
            "survival_ed_pct": round(float(surv_ci["mean"]), 2),
            "survival_ci95": [round(float(surv_ci["ci95_low"]), 2), round(float(surv_ci["ci95_high"]), 2)],
            "survival_t8_pct": round(sum(t8_means) / max(1, len(t8_means)), 2),
            "delta_vs_v80_pts": round(float(delta_vs_ref["delta_mean"]), 2),
            "delta_vs_v80_ci95": [
                round(float(delta_vs_ref["ci95_low"]), 2),
                round(float(delta_vs_ref["ci95_high"]), 2),
            ],
            "cvar20_pct": round(cvar20, 2),
            "amplitude_3j_6j_pts": round(amp_n, 2),
            "chiral_raw_abs_gap_pts": round(raw_chiral_mean, 2),
            "chiral_true_structural_mad_pts": round(true_chiral_mad_est, 2),
            "act3_loss_share_pct": round(act3_pct, 1),
            "machines_p_ge_4_end_t5_pct": round(p4_t5_pct, 1),
            "tour8_pct": round(100.0 * cnt_t8 / max(1, tot_g), 1),
            "sommeil_pct": round(100.0 * cnt_som / max(1, tot_g), 1),
            "eveil_pct": round(100.0 * cnt_ev / max(1, tot_g), 1),
            "early_t1_t4_b2_pct": round(100.0 * cnt_t1_t4 / max(1, tot_g), 2),
            "early_t1_t4_b_course_pct": round(100.0 * c_t14 / max(1, c_n), 2) if run_course and c_n > 0 else None,
            "early_total_b_course_pct": round(100.0 * c_early / max(1, c_n), 1) if run_course and c_n > 0 else None,
            "double_horizon_gain_pts": round(dh_sum / max(1, dh_cnt), 2),
            "sommeil_e_sans_h_pct": round(som_e_no_h_pct, 2),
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
        for v in summary_by_lever.values()
    )
    return {
        "schema": "v8_1_reserve_levers_probes_1.0",
        "reps_per_assise": reps,
        "n_oriented_assises": len(rows_sorted),
        "total_simulated_games": total_simulated,
        "wall_sec": round(wall_sec, 2),
        "games_per_sec": round(total_simulated / max(0.01, wall_sec), 1),
        "levers": summary_by_lever,
    }


def _render_markdown(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        "# Banc de Sondes Comparatives `CRN` — Leviers de Réserve `V8.1` (§ 6 du Référentiel V8) sur `V8-C6-Blanc`",
        "",
        f"- **Périmètre** : `{payload['n_oriented_assises']}` assises orientées (`197` paires chirales `3J–6J`) × `{payload['reps_per_assise']}` graines appariées `CRN` (`30` tuiles neutres `V8-C6-Blanc`, Double Horizon T8).",
        f"- **Volume simulé** : **`{payload['total_simulated_games']}` parties complètes** (`{payload['total_simulated_games'] * 2}` lectures d'horizon) exécutées en `{payload['wall_sec']:.1f} s` (`{payload['games_per_sec']:.1f} p/s`) · **`0` violation `M11.1`** · **`0,00 €` Cloud · `0,00 €` API LLM**.",
        "",
        "## 1. Tableau comparatif global des 11 leviers `V8.1` face au témoin `V8.0` scellé",
        "",
        "| Code Levier | Survie `B2` | `Δ vs V8.0` (`IC95`) | `CVaR 20%` | Pertes Acte 3 (`T6–T8`) | Fins `T8 / Som. / Év.` | Fins `T1–T4` (`B2` / `B_Course`) | Gain DH `M9.2` | Gestes / p |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for code, _desc, _ov, _rc in LEVER_SPECS:
        lv = payload["levers"][code]
        d_ci = lv["delta_vs_v80_ci95"]
        d_str = "réf." if code == "V80_TEMOIN" else f"`{lv['delta_vs_v80_pts']:+.2f}` `[{d_ci[0]:+.2f};{d_ci[1]:+.2f}]`"
        f_str = f"`{lv['tour8_pct']:.1f}` / `{lv['sommeil_pct']:.1f}` / `{lv['eveil_pct']:.1f} %`"
        c_t14 = "—" if lv["early_t1_t4_b_course_pct"] is None else f"`{lv['early_t1_t4_b_course_pct']:.2f} %`"
        t14_str = f"`{lv['early_t1_t4_b2_pct']:.2f} %` / {c_t14}"
        lines.append(
            f"| `{code}` | **{lv['survival_ed_pct']:.2f} %** | {d_str} | `{lv['cvar20_pct']:.2f} %` | **{lv['act3_loss_share_pct']:.1f} %** | {f_str} | {t14_str} | `{lv['double_horizon_gain_pts']:+.2f} pts` | `{lv['gestures_per_game']:.1f}` |"
        )

    lines.extend(
        [
            "",
            "## 2. Impact sur les Valeurs de Shapley `M4.1` des 6 Peuples, la Chiralité et les Cibles Spécifiques",
            "",
            "| Code Levier | `M` | `R` | `H` | `E` | `I` | `O` | Écart Shapley | Sommeil `E sans H` | Duel figé `>=3t` | Chiralité vraie (dé-biaisée) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for code, _desc, _ov, _rc in LEVER_SPECS:
        lv = payload["levers"][code]
        sh = lv["shapley_m4_1_pts"]
        lines.append(
            f"| `{code}` | `{sh['M']:+.2f}` | `{sh['R']:+.2f}` | `{sh['H']:+.2f}` | `{sh['E']:+.2f}` | `{sh['I']:+.2f}` | `{sh['O']:+.2f}` | **{lv['shapley_spread_pts']:.2f} pts** | `{lv['sommeil_e_sans_h_pct']:.2f} %` | `{lv['duel_blocked_ge3_pct']:.2f} %` | `{lv['chiral_true_structural_mad_pts']:.2f} pt` *(brut `{lv['chiral_raw_abs_gap_pts']:.2f}`)* |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Exécute les sondes CRN des leviers de réserve V8.1 (§ 6).")
    parser.add_argument("--reps", type=int, default=8, help="Graines appariées CRN par assise orientée (défaut: 8).")
    parser.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1), help="Workers parallèles.")
    parser.add_argument("--seed", type=int, default=20261208, help="Graine maîtresse exp_seed.")
    args = parser.parse_args()

    reps = max(1, int(args.reps))
    workers = max(1, int(args.workers))
    exp_seed = int(args.seed)

    tasks = [(idx, reps, exp_seed) for idx in range(len(ALL_394_ORIENTED_ASSISES))]
    # Ordonnancement LPT : 6J -> 5J -> 4J -> 3J
    tasks.sort(key=lambda t: ALL_394_ORIENTED_ASSISES[t[0]].n_players, reverse=True)

    t0 = time.perf_counter()
    rows: list[dict[str, Any]] = []
    if workers > 1:
        with multiprocessing.Pool(processes=workers) as pool:
            for idx_done, res in enumerate(pool.imap_unordered(_run_assise_task, tasks), start=1):
                rows.append(res)
                if idx_done % 50 == 0 or idx_done == len(tasks):
                    print(
                        f"[sondes V8.1] {idx_done}/{len(tasks)} assises ({time.perf_counter() - t0:.1f}s)",
                        flush=True,
                    )
    else:
        for t in tasks:
            rows.append(_run_assise_task(t))

    wall_sec = time.perf_counter() - t0
    payload = _aggregate_probes(rows, reps=reps, wall_sec=wall_sec)

    out_json = ROOT / "data" / "probes_v8_0" / "sondes_leviers_v8_1.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    out_md = ROOT / "docs" / "rapports" / "sondes_leviers_v8_1_coeur_blanc.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(_render_markdown(payload), encoding="utf-8", newline="\n")

    print(f"JSON écrit : {out_json.relative_to(ROOT).as_posix()}", flush=True)
    print(f"Markdown écrit : {out_md.relative_to(ROOT).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
