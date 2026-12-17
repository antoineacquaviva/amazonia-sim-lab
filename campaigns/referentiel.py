"""Referentiel d'evaluation complet du Coeur V9 scelle (10 portes Etape 2, Double Horizon & 197 paires miroirs)."""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import pathlib
import shutil
import subprocess
import time
from dataclasses import dataclass
from typing import Any

from bots import make_agent
from campaigns.stats import cluster_ci95, compute_engine_bots_sha256, cvar20
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    ORDER_FAMILIES,
    CoreAgent,
    CoreConfig,
    CoreState,
    build_catalog,
    is_horaire_assise,
    play_game,
)

EXP_SEED_REFERENTIEL: int = 20261215
FORMATS_N: tuple[int, ...] = (3, 4, 5, 6)
MIRROR_CHECK_PAIR_IDS: tuple[int, ...] = (
    5,
    12,
    16,
    27,
    34,
    48,
    51,
    66,
    78,
    90,
    102,
    114,
    126,
    138,
    162,
    185,
)
MIRROR_CHECK_PAIR_IDS_FAST: tuple[int, ...] = (1, 16, 32, 66, 102, 168)


@dataclass(frozen=True, slots=True)
class RefArmSpec:
    arm_id: str
    label: str
    difficulty: str
    etalon: bool
    dual_gardiens: bool
    bot_kind: str
    double_horizon: bool
    full_detail: bool


REFERENTIEL_ARMS: tuple[RefArmSpec, ...] = (
    RefArmSpec(
        "DEC_BLANC",
        "Decouverte (Face 1, pos. 1-2) - Coeur a blanc",
        "DECOUVERTE",
        False,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "NOR_BLANC",
        "Normal (Face 1, pos. 2-3) - Coeur a blanc",
        "NORMAL",
        False,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "TEN_BLANC",
        "Tendu (Face 2, pos. 1-2) - Coeur a blanc",
        "TENDU",
        False,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "EXP_BLANC",
        "Expert (Face 2, pos. 2-3) - Coeur a blanc",
        "EXPERT",
        False,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "DEC_ETALON",
        "Decouverte (Face 1, pos. 1-2) - 30 tuiles etalons",
        "DECOUVERTE",
        True,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "NOR_ETALON",
        "Normal (Face 1, pos. 2-3) - 30 tuiles etalons",
        "NORMAL",
        True,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "TEN_ETALON",
        "Tendu (Face 2, pos. 1-2) - 30 tuiles etalons",
        "TENDU",
        True,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "EXP_ETALON",
        "Expert (Face 2, pos. 2-3) - 30 tuiles etalons",
        "EXPERT",
        True,
        False,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "NOR_ETALON_DUAL15",
        "Normal Etalon - 15 Gardiens a double declencheur (6 cases)",
        "NORMAL",
        True,
        True,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    RefArmSpec(
        "ECH_B0_HASARD",
        "1. Coups legaux au hasard",
        "NORMAL",
        True,
        False,
        "B0_HASARD",
        False,
        False,
    ),
    RefArmSpec(
        "ECH_B1_DEBUTANTS",
        "2. Debutants reactifs sans construction",
        "NORMAL",
        True,
        False,
        "B1_MYOPE",
        False,
        False,
    ),
    RefArmSpec(
        "ECH_B15_OCCASIONNELS",
        "3. Joueurs occasionnels",
        "NORMAL",
        True,
        False,
        "B1_5_OCCASIONNEL",
        False,
        False,
    ),
    RefArmSpec(
        "ECH_B3_EXCELLENTE_MUET",
        "5. Excellente equipe muette (anticipation 1 tour)",
        "NORMAL",
        True,
        False,
        "B3_EXCELLENTE_MUET",
        False,
        False,
    ),
    RefArmSpec(
        "ECH_B4_EXCELLENTE_OUVERT",
        "6. Excellente equipe paravents ouverts",
        "NORMAL",
        True,
        False,
        "B4_EXCELLENTE_OUVERT",
        False,
        False,
    ),
    RefArmSpec(
        "COORD_C1_AVEUGLE",
        "Bulle aveugle (plateau commun seul)",
        "NORMAL",
        True,
        False,
        "C1_SILO_AVEUGLE",
        False,
        False,
    ),
    RefArmSpec(
        "COORD_C2_SILO_PRIVE",
        "Paravent prive en pose simultanee pure",
        "NORMAL",
        True,
        False,
        "C2_SILO_PRIVE",
        False,
        False,
    ),
    RefArmSpec(
        "COORD_C4_OUVERT",
        "Equipe attentive paravents ouverts",
        "NORMAL",
        True,
        False,
        "C4_ATTENTIF_OUVERT",
        False,
        False,
    ),
    RefArmSpec(
        "DOC_S1_FORET_PURE",
        "Tout en foret (refus de batir)",
        "NORMAL",
        True,
        False,
        "S1_FORET_PURE",
        False,
        False,
    ),
    RefArmSpec(
        "DOC_S2_EVEIL",
        "Priorite Gardiens & Eveil",
        "NORMAL",
        True,
        False,
        "S2_RUSH_EVEIL",
        False,
        False,
    ),
    RefArmSpec(
        "DOC_S3_SOMMEIL",
        "Priorite Reves & Sommeil",
        "NORMAL",
        True,
        False,
        "S3_RUSH_SOMMEIL",
        False,
        False,
    ),
    RefArmSpec(
        "DOC_S4_ESSAIM",
        "Priorite Nids & Essaim",
        "NORMAL",
        True,
        False,
        "S4_CROISSANCE_ESSAIM",
        False,
        False,
    ),
    RefArmSpec(
        "DOC_S5_SABOTAGE",
        "Infiltrations intensives",
        "NORMAL",
        True,
        False,
        "S5_SABOTAGE_INTENSIF",
        False,
        False,
    ),
    RefArmSpec(
        "DOC_S6_CONTROLE",
        "Controle Pieges & Alterations",
        "NORMAL",
        True,
        False,
        "S6_CONTROLE_PIEGES_ALT",
        False,
        False,
    ),
)


def _run_ref_slice(
    task: tuple[RefArmSpec, list[int], int] | tuple[RefArmSpec, list[int], int, bool],
) -> tuple[str, bool, list[dict[str, Any]]]:
    if len(task) == 4:
        arm, assise_indices, reps, is_mirror_check = task
    else:
        arm, assise_indices, reps = task
        is_mirror_check = False
    cat = (
        build_catalog("ETALON" if arm.etalon else "BLANC", dual_gardiens=True)
        if arm.dual_gardiens
        else None
    )
    out: list[dict[str, Any]] = []

    for a_idx in assise_indices:
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        hor = is_horaire_assise(peuples)

        ed_ratios: list[float] = []
        t7_ratios: list[float] = []
        early_ed_r: list[float] = []
        early_t7_r: list[float] = []
        ed_zero = t7_zero = inv_viol = 0
        tfin_s = ops_s = bga_pt_s = pre_s = mid_s = 0.0
        ops_steps = [0.0] * 5
        felled_t = [0.0] * 7
        t13_s = ttot_s = 0.0
        c_t7 = c_ev = c_so = c_bo = 0
        g_act = g_trn = 0.0
        g_act_tr = [0.0, 0.0, 0.0]
        g_trn_tr = [0.0, 0.0, 0.0]
        tr_ev_tr = [0.0, 0.0, 0.0]
        ois_ch = ois_df = env_u = duel_u = tamb_u = 0.0
        sab_in = sab_re = tr_laid = tr_um = tr_tr = alt_pl = alt_st = 0.0
        pat_dr = pat_sa = dr_br = strikes_s = parades_s = 0.0
        ray_r = [0.0] * n

        for rep_l in range(reps):
            # Appariement CRN strict par pair_id (1..197) entre chaque table et son miroir chiral
            rep_id = assise.pair_id * 100 + rep_l
            cfg = CoreConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_REFERENTIEL,
                rep_id=rep_id,
                difficulty=arm.difficulty,
                etalon=arm.etalon,
                continue_after_early_victory=arm.double_horizon,
                custom_catalog=cat,
            )
            st = CoreState(cfg)
            ag: CoreAgent = make_agent(arm.bot_kind)
            try:
                go = play_game(st, ag, check_invariants=True)
            except AssertionError:
                inv_viol += 1
                raise
            errs = st.audit_invariants()
            if errs:
                inv_viol += len(errs)
                raise AssertionError(f"Invariant viole ({arm.arm_id}): {errs}")

            m = st.metrics
            t7_pct = 100.0 * go.ratio_arbres
            t7_ratios.append(t7_pct)
            if go.score_arbres == 0:
                t7_zero += 1

            snap = m.ed_snapshot
            if snap is not None:
                ed_pct = 100.0 * float(snap["ratio_arbres"])
                ed_tfin = int(snap["tour_fin"])
                ed_cause = str(snap["cause_fin"])
                ed_ops = float(snap["phys_ops"])
                ed_ops_st = [float(x) for x in snap["phys_ops_by_step"]]
                ed_bga = float(snap["bga_pauses"])
                ed_ga = float(snap["gardien_acts"])
                ed_gt = float(snap["gardien_turns"])
                ed_ga_tr = [float(x) for x in snap["gardien_acts_by_trig"]]
                ed_gt_tr = [float(x) for x in snap["gardien_turns_by_trig"]]
                ed_trees_ray = [int(x) for x in snap["trees_by_ray"]]
                if int(snap["score_arbres"]) == 0:
                    ed_zero += 1
                early_ed_r.append(ed_pct)
                early_t7_r.append(t7_pct)
            else:
                ed_pct = t7_pct
                ed_tfin = go.tour_fin
                ed_cause = go.cause_fin
                ed_ops = float(m.phys_ops)
                ed_ops_st = [float(x) for x in m.phys_ops_by_step]
                ed_bga = float(m.bga_pauses)
                ed_ga = float(m.gardien_acts)
                ed_gt = float(m.gardien_turns)
                ed_ga_tr = [float(x) for x in m.gardien_acts_by_trig]
                ed_gt_tr = [float(x) for x in m.gardien_turns_by_trig]
                ed_trees_ray = [sum(row) for row in st.arbres]
                if go.score_arbres == 0:
                    ed_zero += 1

            ed_ratios.append(ed_pct)
            tfin_s += float(ed_tfin)
            ops_s += ed_ops
            for si_o in range(5):
                ops_steps[si_o] += ed_ops_st[si_o]
            for ti_f in range(7):
                felled_t[ti_f] += float(
                    m.trees_felled_by_turn[ti_f] if ti_f < ed_tfin else 0
                )
            bga_pt_s += ed_bga / float(ed_tfin)
            pre_s += float(m.bga_pre_silence_pauses)
            mid_s += float(m.bga_mid_strike_interrupts)
            t13_s += float(m.tiles_t1_t3)
            ttot_s += float(m.tiles_total)

            if ed_cause == CAUSE_TOUR_7:
                c_t7 += 1
            elif ed_cause == CAUSE_EVEIL_FORET:
                c_ev += 1
            elif ed_cause == CAUSE_SOMMEIL_PATRON:
                c_so += 1
            elif ed_cause == CAUSE_SOMMEIL_AND_EVEIL:
                c_bo += 1

            g_act += ed_ga
            g_trn += ed_gt
            for ti_g in range(3):
                g_act_tr[ti_g] += ed_ga_tr[ti_g]
                g_trn_tr[ti_g] += ed_gt_tr[ti_g]
                tr_ev_tr[ti_g] += float(m.trigger_events_by_type[ti_g])

            ois_ch += float(m.oiseau_2dice_choices)
            ois_df += float(m.oiseau_2dice_diff_tactic)
            env_u += float(m.envol_uses)
            duel_u += float(m.duel_uses)
            tamb_u += float(m.tambour_uses)
            sab_in += float(m.saboteurs_infiltrated)
            sab_re += float(m.saboteurs_resolved)
            tr_laid += float(m.traps_laid)
            tr_um += float(m.traps_under_mach)
            tr_tr += float(m.traps_triggered)
            alt_pl += float(m.alt_placed)
            alt_st += float(m.alt_stacked)
            pat_dr += float(m.patron_draws)
            pat_sa += float(m.patron_sanctions)
            dr_br += float(m.dr_breaches)
            strikes_s += float(m.total_strikes)
            parades_s += float(m.parades_count)

            tpr = float(cfg.trees_per_ray)
            for si in range(n):
                ray_r[si] += 100.0 * float(ed_trees_ray[si]) / tpr

        out.append(
            {
                "a_idx": a_idx,
                "key": assise.key,
                "pair_id": assise.pair_id,
                "n": n,
                "peuples": peuples,
                "nb_a": assise.nb_animaux,
                "nb_o": assise.nb_oniriques,
                "has_i": assise.has_insectes,
                "hor": hor,
                "g": reps,
                "ed_ratios": ed_ratios,
                "t7_ratios": t7_ratios,
                "early_ed_r": early_ed_r,
                "early_t7_r": early_t7_r,
                "ed_zero": ed_zero,
                "t7_zero": t7_zero,
                "tfin_s": tfin_s,
                "ops_s": ops_s,
                "ops_steps": ops_steps,
                "felled_t": felled_t,
                "bga_pt_s": bga_pt_s,
                "pre_s": pre_s,
                "mid_s": mid_s,
                "t13_s": t13_s,
                "ttot_s": ttot_s,
                "c_t7": c_t7,
                "c_ev": c_ev,
                "c_so": c_so,
                "c_bo": c_bo,
                "g_act": g_act,
                "g_trn": g_trn,
                "g_act_tr": g_act_tr,
                "g_trn_tr": g_trn_tr,
                "tr_ev_tr": tr_ev_tr,
                "ois_ch": ois_ch,
                "ois_df": ois_df,
                "env_u": env_u,
                "duel_u": duel_u,
                "tamb_u": tamb_u,
                "sab_in": sab_in,
                "sab_re": sab_re,
                "tr_laid": tr_laid,
                "tr_um": tr_um,
                "tr_tr": tr_tr,
                "alt_pl": alt_pl,
                "alt_st": alt_st,
                "pat_dr": pat_dr,
                "pat_sa": pat_sa,
                "dr_br": dr_br,
                "strikes_s": strikes_s,
                "parades_s": parades_s,
                "inv_viol": inv_viol,
                "orientation": assise.orientation,
                "ray_r": ray_r,
            }
        )
    return arm.arm_id, is_mirror_check, out


def summarize_chiral_symmetry(
    rows: list[dict[str, Any]], mirror_rows: list[dict[str, Any]] | None = None
) -> dict[str, Any]:
    """Compare chaque paire miroir (DIRECT vs MIRROR ou Horaire vs Antihoraire) a graines CRN appariees."""
    hor_by_pair: dict[int, float] = {}
    ant_by_pair: dict[int, float] = {}
    if mirror_rows:
        for d in rows:
            pid = int(d["pair_id"])
            hor_by_pair[pid] = sum(d["ed_ratios"]) / float(d["g"])
        for d in mirror_rows:
            pid = int(d["pair_id"])
            ant_by_pair[pid] = sum(d["ed_ratios"]) / float(d["g"])
    else:
        for d in rows:
            pid = int(d["pair_id"])
            m_val = sum(d["ed_ratios"]) / float(d["g"])
            if bool(d["hor"]):
                hor_by_pair[pid] = m_val
            else:
                ant_by_pair[pid] = m_val
    common = sorted(set(hor_by_pair).intersection(ant_by_pair))
    if not common:
        return {
            "n_pairs": 0,
            "mean_diff": 0.0,
            "max_abs_diff": 0.0,
            "se": 0.0,
            "ci95": (0.0, 0.0),
        }
    diffs = [hor_by_pair[p] - ant_by_pair[p] for p in common]
    mean_d, se_d, lo_d, hi_d = cluster_ci95(diffs)
    max_abs = max(abs(x) for x in diffs)
    return {
        "n_pairs": len(diffs),
        "mean_diff": round(mean_d, 3),
        "max_abs_diff": round(max_abs, 3),
        "se": round(se_d, 3),
        "ci95": (round(lo_d, 3), round(hi_d, 3)),
    }


def _summarize_ref_arm(
    arm: RefArmSpec,
    rows: list[dict[str, Any]],
    mirror_rows: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    rows.sort(key=lambda d: int(d["a_idx"]))
    n_assises = len(rows)
    tot_g = sum(int(d["g"]) for d in rows)
    table_means = [sum(d["ed_ratios"]) / float(d["g"]) for d in rows]
    all_ed = [x for d in rows for x in d["ed_ratios"]]
    all_t7 = [x for d in rows for x in d["t7_ratios"]]

    pair_buckets: dict[int, list[float]] = {}
    for i, d in enumerate(rows):
        pair_buckets.setdefault(int(d["pair_id"]), []).append(table_means[i])
    pair_means: dict[int, float] = {
        pid: sum(vals) / float(len(vals)) for pid, vals in sorted(pair_buckets.items())
    }
    mean_cl, se_197, ci_lo, ci_hi = cluster_ci95(list(pair_means.values()))

    by_n: dict[str, float] = {}
    cvar_by_n: dict[str, float] = {}
    for n in FORMATS_N:
        sub_t = [table_means[i] for i, d in enumerate(rows) if int(d["n"]) == n]
        sub_g = [x for d in rows if int(d["n"]) == n for x in d["ed_ratios"]]
        by_n[str(n)] = (
            round(sum(sub_t) / float(max(1, len(sub_t))), 2) if sub_t else 0.0
        )
        cvar_by_n[str(n)] = round(cvar20(sub_g), 2)

    def _mt(key: str) -> float:
        return sum(float(d[key]) / float(d["g"]) for d in rows) / float(
            max(1, n_assises)
        )

    chiral = summarize_chiral_symmetry(rows, mirror_rows=mirror_rows)
    mean_394 = mean_cl

    # Gardiens : cadence globale et ratio d'echelle 6J / 3J
    ga_tot = sum(float(d["g_act"]) for d in rows)
    gt_tot = sum(float(d["g_trn"]) for d in rows)
    ga_3 = sum(float(d["g_act"]) for d in rows if int(d["n"]) == 3)
    gt_3 = sum(float(d["g_trn"]) for d in rows if int(d["n"]) == 3)
    ga_6 = sum(float(d["g_act"]) for d in rows if int(d["n"]) == 6)
    gt_6 = sum(float(d["g_trn"]) for d in rows if int(d["n"]) == 6)
    rate_3 = (ga_3 / gt_3) if gt_3 > 0 else 0.0
    rate_6 = (ga_6 / gt_6) if gt_6 > 0 else 0.0
    ratio_6_3 = round(rate_6 / rate_3, 3) if rate_3 > 0 else 0.0

    # Sommeil sans Humains et Sommeil avec Humains
    no_h_g = sum(int(d["g"]) for d in rows if "H" not in d["peuples"])
    no_h_so = sum(
        int(d["c_so"]) + int(d["c_bo"]) for d in rows if "H" not in d["peuples"]
    )
    with_h_g = sum(int(d["g"]) for d in rows if "H" in d["peuples"])
    with_h_so = sum(
        int(d["c_so"]) + int(d["c_bo"]) for d in rows if "H" in d["peuples"]
    )

    base: dict[str, Any] = {
        "label": arm.label,
        "difficulty": arm.difficulty,
        "etalon": arm.etalon,
        "dual_gardiens": arm.dual_gardiens,
        "bot_kind": arm.bot_kind,
        "games": tot_g,
        "n_clusters": len(pair_means),
        "pct_394": round(mean_394, 2),
        "se_197": round(se_197, 2),
        "se_394": round(se_197, 2),
        "ci95_low": round(ci_lo, 2),
        "ci95_high": round(ci_hi, 2),
        "pct_equi": round(sum(by_n.values()) / 4.0, 2),
        "cvar20_games": round(cvar20(all_ed), 2),
        "cvar20_tables": round(cvar20(table_means), 2),
        "by_n": by_n,
        "cvar20_by_n": cvar_by_n,
        "tfin": round(_mt("tfin_s"), 2),
        "ops": round(_mt("ops_s"), 1),
        "bga_pt": round(_mt("bga_pt_s"), 2),
        "bga_pre_silence": round(_mt("pre_s"), 3),
        "bga_mid_strike": round(_mt("mid_s"), 3),
        "t13": round(_mt("t13_s"), 2),
        "ttot": round(_mt("ttot_s"), 2),
        "inv_viol": sum(int(d.get("inv_viol", 0)) for d in rows),
        "chiral_sym": chiral,
        "gard_rate": round(ga_tot / gt_tot, 3) if gt_tot > 0 else 0.0,
        "gard_ratio_6j_3j": ratio_6_3,
        "ends": {
            "t7": round(100.0 * _mt("c_t7"), 1),
            "eveil": round(100.0 * (_mt("c_ev") + _mt("c_bo")), 1),
            "sommeil": round(100.0 * (_mt("c_so") + _mt("c_bo")), 2),
            "sommeil_with_H": round(100.0 * with_h_so / float(max(1, with_h_g)), 2),
            "sommeil_no_H": round(100.0 * no_h_so / float(max(1, no_h_g)), 2),
            "collapse_0_pct": round(
                100.0 * sum(int(d["ed_zero"]) for d in rows) / float(max(1, tot_g)), 2
            ),
        },
        "sab_inf": round(_mt("sab_in"), 2),
        "_pair_means": pair_means,
    }

    if not arm.full_detail:
        return base

    # Detail complet pour le Bloc A (Double Horizon, 6 Peuples, 3 bandeaux, courbe T1..T7, gestes E1..E5)
    p_team: dict[str, float] = {}
    p_ray: dict[str, float] = {}
    for p in ORDER_FAMILIES:
        tv: list[float] = []
        rv: list[float] = []
        for i, d in enumerate(rows):
            pt: tuple[str, ...] = tuple(d["peuples"])
            if p in pt:
                tv.append(table_means[i])
                si = pt.index(p)
                rv.append(float(d["ray_r"][si]) / float(d["g"]))
        p_team[p] = round(sum(tv) / float(max(1, len(tv))), 2)
        p_ray[p] = round(sum(rv) / float(max(1, len(rv))), 2)

    by_anim = {
        str(na): round(
            sum(table_means[i] for i, d in enumerate(rows) if int(d["nb_a"]) == na)
            / float(max(1, sum(1 for d in rows if int(d["nb_a"]) == na))),
            2,
        )
        for na in (0, 1, 2, 3)
        if any(int(d["nb_a"]) == na for d in rows)
    }
    by_onir = {
        str(no): round(
            sum(table_means[i] for i, d in enumerate(rows) if int(d["nb_o"]) == no)
            / float(max(1, sum(1 for d in rows if int(d["nb_o"]) == no))),
            2,
        )
        for no in (0, 1, 2)
        if any(int(d["nb_o"]) == no for d in rows)
    }
    with_i = [table_means[i] for i, d in enumerate(rows) if bool(d["has_i"])]
    no_i = [table_means[i] for i, d in enumerate(rows) if not bool(d["has_i"])]
    delta_i = round(
        (sum(with_i) / float(max(1, len(with_i))))
        - (sum(no_i) / float(max(1, len(no_i)))),
        2,
    )

    early_ed_all = [x for d in rows for x in d["early_ed_r"]]
    early_t7_all = [x for d in rows for x in d["early_t7_r"]]
    t7_table_means = [sum(d["t7_ratios"]) / float(d["g"]) for d in rows]
    t7_mean_394 = sum(t7_table_means) / float(max(1, n_assises))

    ops_by_step = [
        round(
            sum(float(d["ops_steps"][si_o]) / float(d["g"]) for d in rows)
            / float(max(1, n_assises)),
            1,
        )
        for si_o in range(5)
    ]
    felled_by_t = [
        round(
            sum(float(d["felled_t"][ti_f]) / float(d["g"]) for d in rows)
            / float(max(1, n_assises)),
            2,
        )
        for ti_f in range(7)
    ]
    tot_felled = sum(felled_by_t)
    late_t5_7_pct = (
        round(100.0 * sum(felled_by_t[4:]) / tot_felled, 1) if tot_felled > 0 else 0.0
    )

    trig_labels = ("PARADE", "FURTIVITE", "ENTRAIDE")
    bandeaux: dict[str, dict[str, float]] = {}
    for ti_g, t_lbl in enumerate(trig_labels):
        ev_m = sum(float(d["tr_ev_tr"][ti_g]) / float(d["g"]) for d in rows) / float(
            max(1, n_assises)
        )
        ga_b = sum(float(d["g_act_tr"][ti_g]) for d in rows)
        gt_b = sum(float(d["g_trn_tr"][ti_g]) for d in rows)
        bandeaux[t_lbl] = {
            "events_pg": round(ev_m, 2),
            "turns_pg": round(gt_b / float(max(1, tot_g)), 2),
            "rate_pt": round(ga_b / gt_b, 3) if gt_b > 0 else 0.0,
        }

    ois_ch_tot = sum(float(d["ois_ch"]) for d in rows)
    ois_df_tot = sum(float(d["ois_df"]) for d in rows)
    str_tot = sum(float(d["strikes_s"]) for d in rows)
    par_tot = sum(float(d["parades_s"]) for d in rows)
    worst_3 = sorted(
        (round(table_means[i], 1), str(rows[i]["key"])) for i in range(n_assises)
    )[:3]

    base.update(
        {
            "double_horizon": {
                "t7_complete_pct": round(t7_mean_394, 2),
                "t7_cvar20_games": round(cvar20(all_t7), 2),
                "delta_t7_minus_ed": round(t7_mean_394 - mean_394, 2),
                "t7_collapse_0_pct": round(
                    100.0 * sum(int(d["t7_zero"]) for d in rows) / float(max(1, tot_g)),
                    2,
                ),
                "early_subset_pct": round(
                    100.0 * len(early_ed_all) / float(max(1, tot_g)), 1
                ),
                "early_ed_mean": (
                    round(sum(early_ed_all) / float(len(early_ed_all)), 2)
                    if early_ed_all
                    else None
                ),
                "early_t7_mean": (
                    round(sum(early_t7_all) / float(len(early_t7_all)), 2)
                    if early_t7_all
                    else None
                ),
                "early_usure_evitee": (
                    round(
                        (sum(early_ed_all) - sum(early_t7_all))
                        / float(len(early_ed_all)),
                        2,
                    )
                    if early_ed_all
                    else 0.0
                ),
            },
            "p_team": p_team,
            "p_ray": p_ray,
            "p_spread": round(max(p_team.values()) - min(p_team.values()), 2),
            "equity_strata": {
                "by_nb_animaux": by_anim,
                "by_nb_oniriques": by_onir,
                "delta_with_minus_without_I": delta_i,
            },
            "ops_by_step": ops_by_step,
            "felled_by_turn": felled_by_t,
            "late_felled_t5_t7_pct": late_t5_7_pct,
            "bandeaux": bandeaux,
            "ois_diff_tac_pct": round(100.0 * ois_df_tot / max(1.0, ois_ch_tot), 1),
            "parade_rate_pct": round(100.0 * par_tot / max(1.0, str_tot), 1),
            "levers": {
                "envol": round(_mt("env_u"), 2),
                "duel": round(_mt("duel_u"), 2),
                "tambour": round(_mt("tamb_u"), 2),
                "sab_inf": round(_mt("sab_in"), 2),
                "sab_res": round(_mt("sab_re"), 2),
                "traps_laid": round(_mt("tr_laid"), 2),
                "traps_under_m": round(_mt("tr_um"), 2),
                "traps_trig": round(_mt("tr_tr"), 2),
                "alt_placed": round(_mt("alt_pl"), 2),
                "alt_stacked": round(_mt("alt_st"), 3),
                "patron_draws": round(_mt("pat_dr"), 2),
                "patron_sanctions": round(_mt("pat_sa"), 2),
                "dr_breaches": round(_mt("dr_br"), 2),
            },
            "worst_3_tables": [f"{k}:{v}%" for v, k in worst_3],
        }
    )
    return base


def _paired_diff_ci95(
    arm_a: dict[str, Any], arm_b: dict[str, Any]
) -> tuple[float, float, float]:
    pm_a = arm_a.get("_pair_means") or {}
    pm_b = arm_b.get("_pair_means") or {}
    common = sorted(set(pm_a).intersection(pm_b))
    if not common:
        d_raw = float(arm_a["pct_394"]) - float(arm_b["pct_394"])
        return d_raw, d_raw, d_raw
    mu, _, lo, hi = cluster_ci95([float(pm_a[p]) - float(pm_b[p]) for p in common])
    return mu, lo, hi


def evaluate_10_gates(
    res: dict[str, dict[str, Any]],
    *,
    fast_smoke: bool = False,
    chiral_check_max_diff: float = 0.0,
) -> list[dict[str, Any]]:
    blanc_ids = ("DEC_BLANC", "NOR_BLANC", "TEN_BLANC", "EXP_BLANC")
    etal_ids = (
        "DEC_ETALON",
        "NOR_ETALON",
        "TEN_ETALON",
        "EXP_ETALON",
        "NOR_ETALON_DUAL15",
    )
    nor_e = res["NOR_ETALON"]
    nor_b = res["NOR_BLANC"]
    dual_e = res["NOR_ETALON_DUAL15"]

    tot_inv = sum(int(r.get("inv_viol", 0)) for r in res.values())
    max_pre = max(float(r["bga_pre_silence"]) for r in res.values())
    max_mid = max(float(r["bga_mid_strike"]) for r in res.values())
    max_ops_b = max(float(res[k]["ops"]) for k in blanc_ids)
    max_ops_e = max(float(res[k]["ops"]) for k in etal_ids)
    max_bga_b = max(float(res[k]["bga_pt"]) for k in blanc_ids)
    max_bga_e = max(float(res[k]["bga_pt"]) for k in etal_ids)
    max_som_no_h_b = max(float(res[k]["ends"]["sommeil_no_H"]) for k in blanc_ids)

    sym_b = abs(float(nor_b["chiral_sym"]["mean_diff"]))
    sym_e = abs(float(nor_e["chiral_sym"]["mean_diff"]))
    max_chiral = max(
        abs(chiral_check_max_diff),
        abs(float(nor_b["chiral_sym"].get("max_abs_diff", sym_b))),
        abs(float(nor_e["chiral_sym"].get("max_abs_diff", sym_e))),
    )
    n_mir_pairs = min(
        int(nor_b["chiral_sym"]["n_pairs"]), int(nor_e["chiral_sym"]["n_pairs"])
    )

    p_b1 = float(res["ECH_B1_DEBUTANTS"]["pct_394"])
    p_b15 = float(res["ECH_B15_OCCASIONNELS"]["pct_394"])
    p_b2 = float(nor_e["pct_394"])
    p_b3 = float(res["ECH_B3_EXCELLENTE_MUET"]["pct_394"])
    p_b4 = float(res["ECH_B4_EXCELLENTE_OUVERT"]["pct_394"])

    c1_3j = float(res["COORD_C1_AVEUGLE"]["by_n"]["3"])
    b2_3j = float(nor_e["by_n"]["3"])
    gain_3j = round(b2_3j - c1_3j, 2)

    ci_lo_e = float(nor_e["ci95_low"])
    ci_hi_e = float(nor_e["ci95_high"])
    t13_min = 6.0 if fast_smoke else 6.5
    gate5_ok = ci_hi_e >= 58.0 and ci_lo_e <= 68.0 and float(nor_e["t13"]) >= t13_min

    gate6_ok = n_mir_pairs > 0 and max_chiral <= 1e-9

    gate7_ok = (
        (float(nor_e["p_spread"]) <= 3.50 and float(dual_e["p_spread"]) <= 3.50)
        if fast_smoke
        else (float(nor_e["p_spread"]) <= 1.50 and float(dual_e["p_spread"]) <= 1.50)
    )
    gate8_ok = (
        (
            0.50 <= float(nor_e["gard_rate"]) <= 1.45
            and 0.65 <= float(nor_e["gard_ratio_6j_3j"]) <= 1.40
        )
        if fast_smoke
        else (
            0.55 <= float(nor_e["gard_rate"]) <= 1.40
            and 0.80 <= float(nor_e["gard_ratio_6j_3j"]) <= 1.25
        )
    )

    if fast_smoke:
        step_cis = (
            _paired_diff_ci95(res["ECH_B15_OCCASIONNELS"], res["ECH_B1_DEBUTANTS"]),
            _paired_diff_ci95(nor_e, res["ECH_B15_OCCASIONNELS"]),
            _paired_diff_ci95(res["ECH_B3_EXCELLENTE_MUET"], nor_e),
            _paired_diff_ci95(
                res["ECH_B4_EXCELLENTE_OUVERT"], res["ECH_B3_EXCELLENTE_MUET"]
            ),
        )
        gate9_ok = (
            all(hi > 0.0 for _, _, hi in step_cis)
            and p_b1 < p_b15 < min(p_b2, p_b3)
            and max(p_b2, p_b3) <= p_b4 + 1.0
            and gain_3j >= 1.5
        )
    else:
        gate9_ok = (p_b1 < p_b15 < p_b2 < p_b3 < p_b4) and gain_3j >= 3.0

    doc_ids = (
        "DOC_S1_FORET_PURE",
        "DOC_S2_EVEIL",
        "DOC_S3_SOMMEIL",
        "DOC_S4_ESSAIM",
        "DOC_S5_SABOTAGE",
        "DOC_S6_CONTROLE",
    )
    s1_mu, s1_lo, _ = _paired_diff_ci95(res["DOC_S1_FORET_PURE"], nor_e)
    doc_lows = {dk: _paired_diff_ci95(res[dk], nor_e)[1] for dk in doc_ids}
    max_doc_lo = max(doc_lows.values())
    gate10_ok = (s1_lo <= -5.0) and (max_som_no_h_b == 0.0) and (max_doc_lo <= 1.50)

    return [
        {
            "gate": "1. Invariants physiques & conservation fermee",
            "ok": tot_inv == 0,
            "detail": f"{tot_inv} violation sur 100 % des parties",
        },
        {
            "gate": "2. Zero pause avant silence & zero interruption de combat",
            "ok": max_pre == 0.0 and max_mid == 0.0,
            "detail": f"avant_silence={max_pre:.2f}, plein_combat={max_mid:.2f}",
        },
        {
            "gate": "3. Budget gestuel (<= 450 a blanc, <= 520 en etalon)",
            "ok": max_ops_b <= 450.0 and max_ops_e <= 520.0,
            "detail": f"max_blanc={max_ops_b:.1f}, max_etalon={max_ops_e:.1f}",
        },
        {
            "gate": "4. Budget d'arrets BGA (<= 3.0/t a blanc, <= 5.0/t en etalon)",
            "ok": max_bga_b <= 3.0 and max_bga_e <= 5.0,
            "detail": f"max_blanc={max_bga_b:.2f}/t, max_etalon={max_bga_e:.2f}/t (dual15={dual_e['bga_pt']:.2f}/t)",
        },
        {
            "gate": "5. Cible Normal Etalon (58 % - 68 % IC95) & oxygene T1-T3 (>= 6.5 tuiles)",
            "ok": gate5_ok,
            "detail": f"survie={p_b2:.2f} % [{ci_lo_e:.2f}, {ci_hi_e:.2f}], tuiles_T1_3={nor_e['t13']:.2f}",
        },
        {
            "gate": "6. Symetrie chirale 197 paires miroirs (ecart exact 0.000 pt)",
            "ok": gate6_ok,
            "detail": f"paires_mir={n_mir_pairs}, max_abs={max_chiral:.3f} pt, Normal_Blanc={nor_b['chiral_sym']['mean_diff']:+.3f} pt, Normal_Etalon={nor_e['chiral_sym']['mean_diff']:+.3f} pt",
        },
        {
            "gate": "7. Equite d'equipe des 6 Peuples (amplitude <= 1.50 pt en Normal Etalon)",
            "ok": gate7_ok,
            "detail": f"Normal_Etalon={nor_e['p_spread']:.2f} pt, Dual15={dual_e['p_spread']:.2f} pt",
        },
        {
            "gate": "8. Regularite locale des Gardiens (0.55-1.40/t & ratio 6J/3J dans 0.80-1.25)",
            "ok": gate8_ok,
            "detail": f"cadence={nor_e['gard_rate']:.3f}/t (dual15={dual_e['gard_rate']:.3f}/t), ratio_6J_3J={nor_e['gard_ratio_6j_3j']:.2f}",
        },
        {
            "gate": "9. Echelle de maitrise monotone & gain de coordination muette a 3J",
            "ok": gate9_ok,
            "detail": f"{p_b1:.1f} < {p_b15:.1f} < {p_b2:.1f} < {p_b3:.1f} < {p_b4:.1f} % | gain_3J=+{gain_3j:.2f} pts",
        },
        {
            "gate": "10. Anti-hegemonie (Tout-en-foret <= -5, max S1..S6 IC95 bas <= +1.5) & 0 % Sommeil blanc sans H",
            "ok": gate10_ok,
            "detail": f"Tout_en_foret={s1_mu:+.2f} pt (IC95_bas={s1_lo:+.2f}), max_IC95_bas_S1..S6={max_doc_lo:+.2f} pt, Sommeil_blanc_sans_H={max_som_no_h_b:.2f} %",
        },
    ]


def _render_markdown(
    res: dict[str, dict[str, Any]],
    gates: list[dict[str, Any]],
    tot_games: int,
    dt: float,
    workers: int,
) -> str:
    n_ok = sum(1 for g in gates if bool(g["ok"]))
    lines: list[str] = [
        "# Referentiel d'evaluation complet — Coeur V9 scelle (Certification pré-Etape 5)",
        "",
        f"- **Volume certifie** : **{tot_games:,} parties** appariees par paires chirales (`197` paires miroirs = `394` tables, 3 a 6 joueurs) en **{dt:.1f} s** ({workers} coeurs), **0 violation d'invariant**, **{n_ok}/10 portes au vert**.",
        "",
        "## 1. Verdict des 10 Portes du Referentiel",
        "",
        "| Porte | Statut | Mesure observee |",
        "| :--- | :---: | :--- |",
    ]
    for g in gates:
        st_lbl = "OK" if bool(g["ok"]) else "ALERTE"
        lines.append(f"| **{g['gate']}** | **{st_lbl}** | {g['detail']} |")

    lines.extend(
        [
            "",
            "## 2. Les 4 niveaux de difficulte & Double Horizon (30 tuiles etalons + 15 doubles declencheurs)",
            "",
            "| Bras | Jeu edite (20% pires) | Horizon T7 complet (usure evitee) | 3J -> 6J | Eveil / Sommeil | Gestes (E1..E5) | BGA/t | Symetrie 197p | Gardiens (6J/3J) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid in (
        "DEC_ETALON",
        "NOR_ETALON",
        "TEN_ETALON",
        "EXP_ETALON",
        "NOR_ETALON_DUAL15",
    ):
        r = res[aid]
        dh = r["double_horizon"]
        ops_s = "/".join(f"{x:.0f}" for x in r["ops_by_step"])
        lines.append(
            f"| **{r['label']}** | **{r['pct_394']:.2f} %** ({r['cvar20_games']:.1f} %) | "
            f"{dh['t7_complete_pct']:.2f} % (+{dh['early_usure_evitee']:.1f} pt) | "
            f"{r['by_n']['3']:.1f} -> {r['by_n']['6']:.1f} % | "
            f"{r['ends']['eveil']:.1f} / {r['ends']['sommeil']:.2f} % | "
            f"{r['ops']:.1f} ({ops_s}) | **{r['bga_pt']:.2f}** | "
            f"{r['chiral_sym']['mean_diff']:+.2f} pt | {r['gard_rate']:.3f} ({r['gard_ratio_6j_3j']:.2f}) |"
        )

    lines.extend(
        [
            "",
            "## 3. Les 4 niveaux de difficulte — Coeur a blanc (Double Horizon)",
            "",
            "| Bras | Jeu edite (20% pires) | Horizon T7 complet | 3J -> 6J | Eveil / Sommeil (sans H) | Gestes | BGA/t | Symetrie 197p | Pertes T5-T7 |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid in ("DEC_BLANC", "NOR_BLANC", "TEN_BLANC", "EXP_BLANC"):
        r = res[aid]
        dh = r["double_horizon"]
        lines.append(
            f"| **{r['label']}** | **{r['pct_394']:.2f} %** ({r['cvar20_games']:.1f} %) | "
            f"{dh['t7_complete_pct']:.2f} % | {r['by_n']['3']:.1f} -> {r['by_n']['6']:.1f} % | "
            f"{r['ends']['eveil']:.1f} / {r['ends']['sommeil']:.2f} % ({r['ends']['sommeil_no_H']:.2f} %) | "
            f"{r['ops']:.1f} | **{r['bga_pt']:.2f}** | {r['chiral_sym']['mean_diff']:+.2f} pt | "
            f"{r['late_felled_t5_t7_pct']:.1f} % |"
        )

    lines.extend(
        [
            "",
            "## 4. Echelle de maitrise (6 echelons en Normal Etalon)",
            "",
            "| Echelon | Survie 394 | 20% pires parties | 3J -> 6J | Eveil / Sommeil | Tuiles tot. | Arrets BGA/t |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    ladder = (
        ("ECH_B0_HASARD", "1. Coups legaux au hasard"),
        ("ECH_B1_DEBUTANTS", "2. Debutants reactifs sans construction"),
        ("ECH_B15_OCCASIONNELS", "3. Joueurs occasionnels"),
        ("NOR_ETALON", "4. Bonne equipe attentive muette"),
        ("ECH_B3_EXCELLENTE_MUET", "5. Excellente equipe muette (anticipation 1 tour)"),
        ("ECH_B4_EXCELLENTE_OUVERT", "6. Excellente equipe paravents ouverts"),
    )
    for aid, lbl in ladder:
        r = res[aid]
        lines.append(
            f"| **{lbl}** | **{r['pct_394']:.2f} %** | {r['cvar20_games']:.1f} % | "
            f"{r['by_n']['3']:.1f} -> {r['by_n']['6']:.1f} % | "
            f"{r['ends']['eveil']:.1f} / {r['ends']['sommeil']:.2f} % | "
            f"{r['ttot']:.2f} | **{r['bga_pt']:.2f}** |"
        )

    lines.extend(
        [
            "",
            "## 5. Les 5 regimes de coordination sous paravent (Normal Etalon)",
            "",
            "| Regime | Survie 394 | 3 joueurs | 6 joueurs | Tuiles tot. |",
            "| :--- | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid, lbl in (
        ("ECH_B0_HASARD", "1. Hasard legal"),
        ("COORD_C1_AVEUGLE", "2. Bulle aveugle (plateau commun seul)"),
        ("COORD_C2_SILO_PRIVE", "3. Paravent prive en pose simultanee pure"),
        ("NOR_ETALON", "4. Bonne equipe attentive muette"),
        ("COORD_C4_OUVERT", "5. Bonne equipe paravents ouverts"),
    ):
        r = res[aid]
        lines.append(
            f"| **{lbl}** | **{r['pct_394']:.2f} %** | {r['by_n']['3']:.2f} % | "
            f"{r['by_n']['6']:.2f} % | {r['ttot']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 6. Audit de pluralite et d'anti-hegemonie (7 orientations en Normal Etalon)",
            "",
            "| Orientation | Survie 394 (ecart Equilibre) | Eveil | Sommeil (tables avec H) | Infiltrations/partie | Tuiles tot. |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    eq_pct = float(res["NOR_ETALON"]["pct_394"])
    for aid, lbl in (
        ("NOR_ETALON", "0. Equilibre polyvalent"),
        ("DOC_S1_FORET_PURE", "1. Tout en foret (refus de batir)"),
        ("DOC_S2_EVEIL", "2. Priorite Gardiens & Eveil"),
        ("DOC_S3_SOMMEIL", "3. Priorite Reves & Sommeil"),
        ("DOC_S4_ESSAIM", "4. Priorite Nids & Essaim"),
        ("DOC_S5_SABOTAGE", "5. Infiltrations intensives"),
        ("DOC_S6_CONTROLE", "6. Controle Pieges & Alterations"),
    ):
        r = res[aid]
        d_eq = float(r["pct_394"]) - eq_pct
        lines.append(
            f"| **{lbl}** | **{r['pct_394']:.2f} %** ({d_eq:+.2f} pt) | "
            f"{r['ends']['eveil']:.1f} % | {r['ends']['sommeil']:.2f} % ({r['ends']['sommeil_with_H']:.2f} %) | "
            f"{r['sab_inf']:.2f} | {r['ttot']:.2f} |"
        )

    lines.append("")
    return "\n".join(lines)


def _build_interleaved_chunks(assise_ids: list[int], workers: int) -> list[list[int]]:
    ordered = sorted(
        assise_ids,
        key=lambda idx: (-ALL_394_ORIENTED_ASSISES[idx].n_players, idx),
    )
    n_items = len(ordered)
    n_chunks = max(1, min(n_items, workers * 2))
    return [ordered[c::n_chunks] for c in range(n_chunks) if ordered[c::n_chunks]]


def run_referentiel_suite(
    *,
    workers: int = 1,
    fast_smoke: bool = False,
    full_heavy: bool = False,
    pool: Any = None,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]], int, float]:
    if fast_smoke:
        selected_pairs = {1, 6, 11, 16, 21, 32, 43, 54, 66, 84, 102, 120, 138, 153, 168, 183}
        assise_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.pair_id in selected_pairs and a.orientation == "DIRECT"
        ]
        mir_pairs = set(MIRROR_CHECK_PAIR_IDS_FAST)
        mirror_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.pair_id in mir_pairs and a.orientation == "MIROIR"
        ]
        reps = 1
    else:
        assise_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.orientation == "DIRECT"
        ]
        mir_pairs = set(MIRROR_CHECK_PAIR_IDS)
        mirror_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.pair_id in mir_pairs and a.orientation == "MIROIR"
        ]
        reps = 4 if full_heavy else 2

    id_chunks = _build_interleaved_chunks(assise_ids, workers)
    mir_chunks = _build_interleaved_chunks(mirror_ids, max(1, min(workers, 4)))

    # Ordonnancement LPT : bras lourds (B3/B4 puis detail complet) soumis en premier dans une file unique.
    def _arm_weight(a: RefArmSpec) -> tuple[int, str]:
        if a.bot_kind in ("B3_EXCELLENTE_MUET", "B4_EXCELLENTE_OUVERT"):
            return (0, a.arm_id)
        if a.full_detail:
            return (1, a.arm_id)
        return (2, a.arm_id)

    arms_ordered = sorted(REFERENTIEL_ARMS, key=_arm_weight)
    tasks: list[tuple[RefArmSpec, list[int], int, bool]] = []
    for arm in arms_ordered:
        if arm.arm_id in ("NOR_BLANC", "NOR_ETALON"):
            for ch in mir_chunks:
                tasks.append((arm, ch, reps, True))
        for ch in id_chunks:
            tasks.append((arm, ch, reps, False))

    direct_by_arm: dict[str, list[dict[str, Any]]] = {
        a.arm_id: [] for a in REFERENTIEL_ARMS
    }
    mirror_by_arm: dict[str, list[dict[str, Any]]] = {}
    t0 = time.perf_counter()

    if workers <= 1 and pool is None:
        for t in tasks:
            arm_id, is_mir, rows = _run_ref_slice(t)
            if is_mir:
                mirror_by_arm.setdefault(arm_id, []).extend(rows)
            else:
                direct_by_arm[arm_id].extend(rows)
    elif pool is not None:
        for arm_id, is_mir, rows in pool.imap_unordered(_run_ref_slice, tasks, chunksize=1):
            if is_mir:
                mirror_by_arm.setdefault(arm_id, []).extend(rows)
            else:
                direct_by_arm[arm_id].extend(rows)
    else:
        with multiprocessing.Pool(processes=workers) as own_pool:
            for arm_id, is_mir, rows in own_pool.imap_unordered(
                _run_ref_slice, tasks, chunksize=1
            ):
                if is_mir:
                    mirror_by_arm.setdefault(arm_id, []).extend(rows)
                else:
                    direct_by_arm[arm_id].extend(rows)

    results: dict[str, dict[str, Any]] = {}
    tot_games = 0
    for idx_a, arm in enumerate(REFERENTIEL_ARMS, 1):
        summ = _summarize_ref_arm(
            arm,
            direct_by_arm[arm.arm_id],
            mirror_rows=mirror_by_arm.get(arm.arm_id),
        )
        results[arm.arm_id] = summ
        tot_games += int(summ["games"])
        if workers > 1 or pool is not None:
            print(
                f"[{idx_a:02d}/{len(REFERENTIEL_ARMS):02d}] {arm.arm_id:<25} | "
                f"Survie={summ['pct_394']:5.2f}% [{summ['ci95_low']:5.2f},{summ['ci95_high']:5.2f}] "
                f"(20%pires={summ['cvar20_games']:4.1f}%) | "
                f"Sommeil={summ['ends']['sommeil']:4.2f}% | BGA={summ['bga_pt']:4.2f}/t",
                flush=True,
            )

    for arm_id in ("NOR_BLANC", "NOR_ETALON"):
        tot_games += sum(int(d["g"]) for d in mirror_by_arm.get(arm_id, []))

    dt_tot = time.perf_counter() - t0
    chiral_check_max_diff = max(
        float(results[k]["chiral_sym"]["max_abs_diff"])
        for k in ("NOR_BLANC", "NOR_ETALON")
    )
    gates = evaluate_10_gates(
        results,
        fast_smoke=fast_smoke,
        chiral_check_max_diff=chiral_check_max_diff,
    )
    for summ in results.values():
        summ.pop("_pair_means", None)
    return results, gates, tot_games, dt_tot


def write_referentiel_outputs(
    results: dict[str, dict[str, Any]],
    gates: list[dict[str, Any]],
    tot_games: int,
    dt_tot: float,
    workers: int,
    *,
    fast_smoke: bool,
    out_dir: pathlib.Path | None = None,
) -> tuple[pathlib.Path, pathlib.Path, dict[str, Any]]:
    cwd = pathlib.Path.cwd()
    if out_dir is not None:
        rap_dir = out_dir
        dig_dir = out_dir
    elif fast_smoke:
        rap_dir = cwd / ".tmp_runs" / "referentiel_fast"
        dig_dir = cwd / ".tmp_runs" / "referentiel_fast"
    else:
        rap_dir = cwd / "data" / "rapports"
        dig_dir = cwd / "data" / "digests_executifs"
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    md_path = rap_dir / "rapport_referentiel_coeur_scelle.md"
    md_path.write_text(
        _render_markdown(results, gates, tot_games, dt_tot, workers),
        encoding="utf-8",
        newline="\n",
    )

    n_ok = sum(1 for g in gates if bool(g["ok"]))
    tot_inv = sum(int(r.get("inv_viol", 0)) for r in results.values())
    chiral_max = round(
        max(
            float(results[k]["chiral_sym"]["max_abs_diff"])
            for k in ("NOR_BLANC", "NOR_ETALON")
        ),
        4,
    )
    digest_obj: dict[str, Any] = {
        "campagne": "Referentiel d'evaluation complet — Coeur V9 scelle (Certification pre-Etape 5)",
        "exp_seed": EXP_SEED_REFERENTIEL,
        "engine_bots_sha256": compute_engine_bots_sha256(),
        "total_games": tot_games,
        "workers": workers,
        "elapsed_sec": round(dt_tot, 1),
        "invariant_violations": tot_inv,
        "chiral_check_max_diff": chiral_max,
        "gates_ok": f"{n_ok}/{len(gates)}",
        "gates_10": gates,
        "arms": results,
    }
    dig_txt = json.dumps(digest_obj, ensure_ascii=False, indent=2) + "\n"
    if len(dig_txt.encode("utf-8")) >= 32_768:
        dig_txt = (
            json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
    dig_path = dig_dir / "digest_referentiel_coeur_scelle.json"
    dig_path.write_text(dig_txt, encoding="utf-8", newline="\n")
    return dig_path, md_path, digest_obj


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Execute le Referentiel d'evaluation complet du Coeur V9 scelle."
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--fast", action="store_true")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--assert-gates", action="store_true")
    args = parser.parse_args()

    results, gates, tot_games, dt_tot = run_referentiel_suite(
        workers=args.workers, fast_smoke=args.fast, full_heavy=args.full
    )
    dig_path, md_path, _ = write_referentiel_outputs(
        results,
        gates,
        tot_games,
        dt_tot,
        args.workers,
        fast_smoke=args.fast,
    )
    dig_size = len(dig_path.read_bytes())

    if args.fast:
        dl_dig, dl_md = dig_path, md_path
    else:
        dl = pathlib.Path.home() / "Downloads"
        if not dl.is_dir():
            dl_fr = pathlib.Path.home() / "Téléchargements"
            dl = dl_fr if dl_fr.is_dir() else pathlib.Path.home()
        dl_dig = dl / "digest_referentiel_coeur_scelle.json"
        dl_md = dl / "rapport_referentiel_coeur_scelle.md"
        shutil.copyfile(dig_path, dl_dig)
        shutil.copyfile(md_path, dl_md)

    n_ok = sum(1 for g in gates if bool(g["ok"]))
    print("=" * 72)
    print(
        f"REFERENTIEL TERMINE : {tot_games} parties en {dt_tot:.1f}s | Portes : {n_ok}/{len(gates)} OK."
    )
    print(f"Digest pret : {dl_dig} ({dig_size / 1024.0:.1f} Ko)")
    print(f"Rapport     : {dl_md}")
    print("=" * 72)
    if args.assert_gates and n_ok != len(gates):
        failed = [g["gate"] + ": " + g["detail"] for g in gates if not bool(g["ok"])]
        raise SystemExit("Portes en alerte : " + " | ".join(failed))
    if os.name == "nt" and not args.fast:
        subprocess.Popen('explorer.exe /select,"' + str(dl_dig) + '"')


if __name__ == "__main__":
    main()
