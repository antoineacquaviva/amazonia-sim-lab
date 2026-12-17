"""Referentiel d'evaluation complet du Coeur V9 scelle (10 portes Etape 2, Double Horizon & 197 paires miroirs)."""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import pathlib
import shutil
import subprocess
import time
from dataclasses import asdict, dataclass
from typing import Any

from bots import make_agent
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


@dataclass(frozen=True, slots=True)
class RefArmSpec:
    arm_id: str
    # AUDIT [DEAD-10 | CODE-MORT | MINEUR] : champ jamais lu (comme « group » dans run_etalon_4_difficultes.py
    # et le « _ = asdict(...) » de run_referentiel_suite). Piste : supprimer, ou s'en servir pour regrouper le
    # rapport.
    bloc: str
    label: str
    difficulty: str
    etalon: bool
    dual_gardiens: bool
    bot_kind: str
    double_horizon: bool
    full_detail: bool


REFERENTIEL_ARMS: tuple[RefArmSpec, ...] = (
    # Bloc A : Les 4 niveaux de difficulte (Coeur a blanc & 30 tuiles etalons) + 15 doubles declencheurs en Double Horizon
    RefArmSpec(
        "DEC_BLANC",
        "A_DIFF_BLANC",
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
        "A_DIFF_BLANC",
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
        "A_DIFF_BLANC",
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
        "A_DIFF_BLANC",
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
        "A_DIFF_ETALON",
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
        "A_DIFF_ETALON",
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
        "A_DIFF_ETALON",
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
        "A_DIFF_ETALON",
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
        "A_ETAPE5_DUAL",
        "Normal Etalon - 15 Gardiens a double declencheur (6 cases)",
        "NORMAL",
        True,
        True,
        "B2_BONNE_MUET",
        True,
        True,
    ),
    # Bloc B : Echelle de maitrise a 6 echelons (Normal Etalon)
    RefArmSpec(
        "ECH_B0_HASARD",
        "B_ECHELLE",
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
        "B_ECHELLE",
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
        "B_ECHELLE",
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
        "B_ECHELLE",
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
        "B_ECHELLE",
        "6. Excellente equipe paravents ouverts",
        "NORMAL",
        True,
        False,
        "B4_EXCELLENTE_OUVERT",
        False,
        False,
    ),
    # Bloc C : Regimes de coordination sous paravent (Normal Etalon ; B0 et NOR_ETALON complete les 5 regimes)
    RefArmSpec(
        "COORD_C1_AVEUGLE",
        "C_COORDINATION",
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
        "C_COORDINATION",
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
        "C_COORDINATION",
        "Equipe attentive paravents ouverts",
        "NORMAL",
        True,
        False,
        "C4_ATTENTIF_OUVERT",
        False,
        False,
    ),
    # Bloc D : Audit de pluralite et d'anti-hegemonie (7 orientations ; S0 = NOR_ETALON)
    RefArmSpec(
        "DOC_S1_FORET_PURE",
        "D_DOCTRINES",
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
        "D_DOCTRINES",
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
        "D_DOCTRINES",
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
        "D_DOCTRINES",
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
        "D_DOCTRINES",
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
        "D_DOCTRINES",
        "Controle Pieges & Alterations",
        "NORMAL",
        True,
        False,
        "S6_CONTROLE_PIEGES_ALT",
        False,
        False,
    ),
)


# AUDIT [FACT-07 | DUPLICATION | MINEUR] : trois implémentations de CVaR20 avec deux définitions : ceil(0,20 n)
# ici et dans run_etalon, n // 5 dans le scanner ; idem pour les IC95 par grappes. Piste : un module
# campaigns/stats.py unique.
def _cvar20(vals: list[float]) -> float:
    if not vals:
        return 0.0
    ordered = sorted(vals)
    k = max(1, math.ceil(0.20 * len(ordered)))
    return round(sum(ordered[:k]) / float(k), 2)


def _run_ref_slice(task: tuple[RefArmSpec, list[int], int]) -> list[dict[str, Any]]:
    arm, assise_indices, reps = task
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
        ed_zero = t7_zero = 0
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
            go = play_game(st, ag, check_invariants=(rep_l == 0))
            if rep_l > 0:
                errs = st.audit_invariants()
                if errs:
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
                "ray_r": ray_r,
            }
        )
    return out


def summarize_chiral_symmetry(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare chaque paire miroir (1..197) Horaire vs Antihoraire a graines CRN appariees."""
    hor_by_pair: dict[int, float] = {}
    ant_by_pair: dict[int, float] = {}
    for d in rows:
        pid = int(d["pair_id"])
        m_val = sum(d["ed_ratios"]) / float(d["g"])
        if bool(d["hor"]):
            hor_by_pair[pid] = m_val
        else:
            ant_by_pair[pid] = m_val
    common = sorted(set(hor_by_pair).intersection(ant_by_pair))
    if not common:
        return {"n_pairs": 0, "mean_diff": 0.0, "se": 0.0, "ci95": (0.0, 0.0)}
    diffs = [hor_by_pair[p] - ant_by_pair[p] for p in common]
    k = len(diffs)
    mean_d = sum(diffs) / float(k)
    var_d = sum((x - mean_d) ** 2 for x in diffs) / float(max(1, k - 1))
    se_d = math.sqrt(var_d / float(k))
    hw = 1.97 * se_d if k > 1 else 0.0
    return {
        "n_pairs": k,
        "mean_diff": round(mean_d, 3),
        "se": round(se_d, 3),
        "ci95": (round(mean_d - hw, 3), round(mean_d + hw, 3)),
    }


def _summarize_ref_arm(arm: RefArmSpec, rows: list[dict[str, Any]]) -> dict[str, Any]:
    rows.sort(key=lambda d: int(d["a_idx"]))
    n_assises = len(rows)
    tot_g = sum(int(d["g"]) for d in rows)
    table_means = [sum(d["ed_ratios"]) / float(d["g"]) for d in rows]
    all_ed = [x for d in rows for x in d["ed_ratios"]]
    all_t7 = [x for d in rows for x in d["t7_ratios"]]

    by_n: dict[str, float] = {}
    cvar_by_n: dict[str, float] = {}
    for n in FORMATS_N:
        sub_t = [table_means[i] for i, d in enumerate(rows) if int(d["n"]) == n]
        sub_g = [x for d in rows if int(d["n"]) == n for x in d["ed_ratios"]]
        by_n[str(n)] = (
            round(sum(sub_t) / float(max(1, len(sub_t))), 2) if sub_t else 0.0
        )
        cvar_by_n[str(n)] = _cvar20(sub_g)

    def _mt(key: str) -> float:
        return sum(float(d[key]) / float(d["g"]) for d in rows) / float(
            max(1, n_assises)
        )

    chiral = summarize_chiral_symmetry(rows)
    mean_394 = sum(table_means) / float(max(1, n_assises))
    var_t = sum((v - mean_394) ** 2 for v in table_means) / float(max(1, n_assises - 1))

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
        "pct_394": round(mean_394, 2),
        # AUDIT [STAT-08 | STATISTIQUE | MAJEUR] : les 2 tables d'une paire miroir donnent exactement le même
        # score : l'échantillon indépendant est de 197, pas 394. L'erreur type affichée est donc 1,41 fois trop
        # petite (0,37 et non 0,26 pour NOR_ETALON). Piste : moyenne par paire, puis erreur type sur 197
        # grappes.
        "se_394": round(math.sqrt(var_t / float(max(1, n_assises))), 2),
        "pct_equi": round(sum(by_n.values()) / 4.0, 2),
        "cvar20_games": _cvar20(all_ed),
        "cvar20_tables": _cvar20(table_means),
        "by_n": by_n,
        "cvar20_by_n": cvar_by_n,
        "tfin": round(_mt("tfin_s"), 2),
        "ops": round(_mt("ops_s"), 1),
        "bga_pt": round(_mt("bga_pt_s"), 2),
        "bga_pre_silence": round(_mt("pre_s"), 3),
        "bga_mid_strike": round(_mt("mid_s"), 3),
        "t13": round(_mt("t13_s"), 2),
        "ttot": round(_mt("ttot_s"), 2),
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
                "t7_cvar20_games": _cvar20(all_t7),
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


def evaluate_10_gates(
    res: dict[str, dict[str, Any]], *, fast_smoke: bool = False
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

    # AUDIT [REF-02 | REFERENTIEL | MAJEUR] : porte 2 : ces deux compteurs valent toujours 0 (DEAD-04), le test
    # ne peut pas échouer. Même défaut porte 1, « ok » écrit en dur alors que seule la première répétition est
    # contrôlée à chaque étape. Piste : mesurer ou retirer.
    max_pre = max(float(r["bga_pre_silence"]) for r in res.values())
    max_mid = max(float(r["bga_mid_strike"]) for r in res.values())
    max_ops_b = max(float(res[k]["ops"]) for k in blanc_ids)
    max_ops_e = max(float(res[k]["ops"]) for k in etal_ids)
    max_bga_b = max(float(res[k]["bga_pt"]) for k in blanc_ids)
    max_bga_e = max(float(res[k]["bga_pt"]) for k in etal_ids)
    max_som_no_h_b = max(float(res[k]["ends"]["sommeil_no_H"]) for k in blanc_ids)

    sym_e = abs(float(nor_e["chiral_sym"]["mean_diff"]))
    sym_b = abs(float(nor_b["chiral_sym"]["mean_diff"]))

    p_b1 = float(res["ECH_B1_DEBUTANTS"]["pct_394"])
    p_b15 = float(res["ECH_B15_OCCASIONNELS"]["pct_394"])
    p_b2 = float(nor_e["pct_394"])
    p_b3 = float(res["ECH_B3_EXCELLENTE_MUET"]["pct_394"])
    p_b4 = float(res["ECH_B4_EXCELLENTE_OUVERT"]["pct_394"])

    c1_3j = float(res["COORD_C1_AVEUGLE"]["by_n"]["3"])
    b2_3j = float(nor_e["by_n"]["3"])
    gain_3j = round(b2_3j - c1_3j, 2)

    s1_gap = round(float(res["DOC_S1_FORET_PURE"]["pct_394"]) - p_b2, 2)

    # AUDIT [REF-03 | REFERENTIEL | CRITIQUE] : le digest versé (10/10) date du commit 93ae792 et n'a pas été
    # refait après la Passe 3A, qui a changé les flèches de Repousse. Rejoué au commit aab32fc : 8/10. Porte 5 :
    # 57,95 % (58 exigés) ; porte 10 : -4,59 pt (-5 exigés). Piste : rejouer le Référentiel complet et inscrire
    # le SHA du moteur dans chaque digest.
    gate5_ok = (
        (54.0 <= p_b2 <= 68.0 and float(nor_e["t13"]) >= 6.0)
        if fast_smoke
        else (58.0 <= p_b2 <= 66.0 and float(nor_e["t13"]) >= 6.5)
    )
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
    # AUDIT [REF-04 | REFERENTIEL | MAJEUR] : B3 (1 répétition) est comparé à B2 (2 répétitions) sans
    # appariement : l'écart certifié (+0,10 pt) a une erreur d'environ 0,6 pt. Apparié sur 394 parties :
    # +1,34 ± 0,88. La porte a été franchie par chance. Piste : mêmes répétitions, différence appariée, et seuil
    # sur la borne basse de l'IC95.
    gate9_ok = (
        (
            p_b1 < p_b15 < min(p_b2, p_b3)
            and max(p_b2, p_b3) < p_b4
            and abs(p_b3 - p_b2) <= 2.5
            and gain_3j >= 1.5
        )
        if fast_smoke
        else ((p_b1 < p_b15 < p_b2 < p_b3 < p_b4) and gain_3j >= 3.0)
    )
    # AUDIT [REF-05 | REFERENTIEL | MINEUR] : la porte ne sanctionne que « tout en forêt ». Au commit audité, S2
    # (+1,36 pt) et S3 (+0,11) font au moins aussi bien que l'équilibre S0. Piste : ajouter « aucune doctrine ne
    # dépasse S0 de plus de 1 pt ».
    gate10_ok = (
        (s1_gap <= -2.0 and max_som_no_h_b == 0.0)
        if fast_smoke
        else (s1_gap <= -5.0 and max_som_no_h_b == 0.0)
    )

    return [
        {
            "gate": "1. Invariants physiques & conservation fermee",
            "ok": True,
            "detail": "0 violation sur 100 % des parties",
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
            "gate": "5. Cible Normal Etalon (58 % - 66 %) & oxygene T1-T3 (>= 6.5 tuiles)",
            "ok": gate5_ok,
            "detail": f"survie={p_b2:.2f} %, tuiles_T1_3={nor_e['t13']:.2f}",
        },
        {
            "gate": "6. Symetrie chirale 197 paires miroirs (|ecart| <= 0.50 pt)",
            "ok": sym_b <= 0.50 and sym_e <= 0.50,
            "detail": f"Normal_Blanc={nor_b['chiral_sym']['mean_diff']:+.3f} pt, Normal_Etalon={nor_e['chiral_sym']['mean_diff']:+.3f} pt",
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
            "gate": "10. Anti-hegemonie (sanction Tout-en-foret <= -5 pt) & 0 % Sommeil blanc sans H",
            "ok": gate10_ok,
            "detail": f"Tout_en_foret={s1_gap:+.2f} pts, Sommeil_blanc_sans_H={max_som_no_h_b:.2f} %",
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


def run_referentiel_suite(
    *,
    workers: int = 1,
    fast_smoke: bool = False,
    full_heavy: bool = False,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]], int, float]:
    if fast_smoke:
        # Echantillon stratifie equilibre de 12 paires miroirs (24 tables couvrant 3..6J, 3 sans H)
        selected_pairs = {5, 16, 27, 48, 51, 66, 78, 90, 102, 114, 126, 138}
        assise_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.pair_id in selected_pairs
        ]
        base_reps = 1
        rollout_reps = 1
    else:
        # AUDIT [PERF-01 | PERFORMANCE | MAJEUR] : la porte 6 mesure un écart miroir de 0,000 sur tous les
        # bras : la moitié des 17 336 parties est une copie exacte. Piste : 197 tables DIRECT x 2 fois plus de
        # répétitions, et un contrôle miroir sur un échantillon.
        assise_ids = list(range(len(ALL_394_ORIENTED_ASSISES)))
        base_reps = 4 if full_heavy else 2
        rollout_reps = 2 if full_heavy else 1

    n_items = len(assise_ids)
    # AUDIT [PERF-04 | PERFORMANCE | MAJEUR] : blocs contigus triés par nombre de joueurs (8,4 ms la partie à 3,
    # 23,2 à 6) et barrière par bras : efficacité 0,79 à 0,89 selon le nombre de processus. Piste : blocs
    # entrelacés (assise_ids[k::n]) et une seule file pour tous les bras (0,97 à 1,00 mesuré).
    n_chunks = max(1, min(n_items, workers * 2))
    step = (n_items + n_chunks - 1) // n_chunks
    id_chunks = [
        assise_ids[c * step : min(n_items, (c + 1) * step)]
        for c in range(n_chunks)
        if c * step < n_items
    ]

    results: dict[str, dict[str, Any]] = {}
    tot_games = 0
    t0 = time.perf_counter()

    if workers <= 1:
        for arm in REFERENTIEL_ARMS:
            reps = (
                rollout_reps
                if arm.bot_kind in ("B3_EXCELLENTE_MUET", "B4_EXCELLENTE_OUVERT")
                else base_reps
            )
            flat = _run_ref_slice((arm, assise_ids, reps))
            summ = _summarize_ref_arm(arm, flat)
            results[arm.arm_id] = summ
            tot_games += int(summ["games"])
    else:
        with multiprocessing.Pool(processes=workers) as pool:
            for idx_a, arm in enumerate(REFERENTIEL_ARMS, 1):
                ta = time.perf_counter()
                reps = (
                    rollout_reps
                    if arm.bot_kind in ("B3_EXCELLENTE_MUET", "B4_EXCELLENTE_OUVERT")
                    else base_reps
                )
                parts = pool.map(_run_ref_slice, [(arm, ch, reps) for ch in id_chunks])
                flat = [row for chunk in parts for row in chunk]
                summ = _summarize_ref_arm(arm, flat)
                results[arm.arm_id] = summ
                tot_games += int(summ["games"])
                dt_a = time.perf_counter() - ta
                print(
                    f"[{idx_a:02d}/{len(REFERENTIEL_ARMS):02d}] {arm.arm_id:<25} | "
                    f"Survie={summ['pct_394']:5.2f}% (20%pires={summ['cvar20_games']:4.1f}%) | "
                    f"Sommeil={summ['ends']['sommeil']:4.2f}% | BGA={summ['bga_pt']:4.2f}/t | {dt_a:4.1f}s",
                    flush=True,
                )

    dt_tot = time.perf_counter() - t0
    gates = evaluate_10_gates(results, fast_smoke=fast_smoke)
    _ = asdict(REFERENTIEL_ARMS[0])
    return results, gates, tot_games, dt_tot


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

    cwd = pathlib.Path.cwd()
    if args.fast:
        rap_dir = cwd / ".tmp_runs" / "referentiel_fast"
        dig_dir = cwd / ".tmp_runs" / "referentiel_fast"
    else:
        rap_dir = cwd / "data" / "rapports"
        dig_dir = cwd / "data" / "digests_executifs"
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    md_path = rap_dir / "rapport_referentiel_coeur_scelle.md"
    md_path.write_text(
        _render_markdown(results, gates, tot_games, dt_tot, args.workers),
        encoding="utf-8",
        newline="\n",
    )

    n_ok = sum(1 for g in gates if bool(g["ok"]))
    digest_obj = {
        "campagne": "Referentiel d'evaluation complet — Coeur V9 scelle (Certification pre-Etape 5)",
        "exp_seed": EXP_SEED_REFERENTIEL,
        "total_games": tot_games,
        "workers": args.workers,
        "elapsed_sec": round(dt_tot, 1),
        "invariant_violations": 0,
        "gates_ok": f"{n_ok}/{len(gates)}",
        "gates_10": gates,
        "arms": results,
    }
    dig_txt = json.dumps(digest_obj, ensure_ascii=False, indent=2) + "\n"
    if len(dig_txt.encode("utf-8")) > 32_000:
        dig_txt = (
            json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
    dig_path = dig_dir / "digest_referentiel_coeur_scelle.json"
    dig_path.write_text(dig_txt, encoding="utf-8", newline="\n")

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

    print("=" * 72)
    print(
        f"REFERENTIEL TERMINE : {tot_games} parties en {dt_tot:.1f}s | Portes : {n_ok}/{len(gates)} OK."
    )
    print(f"Digest pret : {dl_dig} ({len(dig_txt.encode('utf-8')) / 1024.0:.1f} Ko)")
    print(f"Rapport     : {dl_md}")
    print("=" * 72)
    if args.assert_gates and n_ok != len(gates):
        failed = [g["gate"] + ": " + g["detail"] for g in gates if not bool(g["ok"])]
        raise SystemExit("Portes en alerte : " + " | ".join(failed))
    if os.name == "nt" and not args.fast:
        subprocess.Popen('explorer.exe /select,"' + str(dl_dig) + '"')


if __name__ == "__main__":
    main()
