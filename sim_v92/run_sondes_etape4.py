"""Brique 3/3 : Tir de controle comparatif apparie (T0, D, E1, E2, D+E1, D+E1+E2) sur les 394 tables."""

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
from dataclasses import dataclass
from typing import Any

from campaigns.designs import ALL_394_ORIENTED_ASSISES
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
)
from sim_v92.sondes_bot import AttentiveSondeAgent
from sim_v92.sondes_core import (
    ORDER_FAMILIES,
    SondeConfig,
    SondeState,
    play_sonde_game,
)

EXP_SEED_SONDES: int = 20261215
FORMATS_N: tuple[int, ...] = (3, 4, 5, 6)


@dataclass(frozen=True, slots=True)
class BancSpec:
    banc_id: str
    label: str
    face: int
    start_bull: int
    start_abat: int
    etalon: bool


@dataclass(frozen=True, slots=True)
class ArmSpec:
    arm_id: str
    arm_label: str
    probe_d: bool
    probe_e1: bool
    probe_e2: bool


BANCS: tuple[BancSpec, ...] = (
    BancSpec("F1_BLANC", "Normal (Face 1, pos. 2-3) - Coeur a blanc", 1, 2, 3, False),
    BancSpec("F1_ETALON", "Normal (Face 1, pos. 2-3) - 30 tuiles etalons", 1, 2, 3, True),
    BancSpec("F2_BLANC", "Tendu (Face 2, pos. 1-2) - Coeur a blanc", 2, 1, 2, False),
    BancSpec("F2_ETALON", "Tendu (Face 2, pos. 1-2) - 30 tuiles etalons", 2, 1, 2, True),
)

ARMS: tuple[ArmSpec, ...] = (
    ArmSpec("T0_TEMOIN", "0. Temoin actuel", False, False, False),
    ArmSpec("S1_D", "1. Sonde D (de Oiseaux fin 2e vague)", True, False, False),
    ArmSpec("S2_E1", "2. Sonde E1 (cumul Alterations)", False, True, False),
    ArmSpec("S3_E2", "3. Sonde E2 (Piege libre Accalmie)", False, False, True),
    ArmSpec("S4_D_E1", "4. Combinaison D + E1", True, True, False),
    ArmSpec("S5_D_E1_E2", "5. Combinaison D + E1 + E2", True, True, True),
)


def _is_horaire(cfg: SondeConfig) -> bool:
    peuples = cfg.peuples
    n = len(peuples)
    idx_min = min(range(n), key=lambda i: cfg.peuple_prio(peuples[i]))
    p_next = peuples[(idx_min + 1) % n]
    p_prev = peuples[(idx_min - 1) % n]
    return cfg.peuple_prio(p_next) < cfg.peuple_prio(p_prev)


def _run_slice(
    task: tuple[BancSpec, ArmSpec, int, int, dict[int, int]]
) -> list[dict[str, Any]]:
    banc, arm, i0, i1, reps_by_n = task
    out: list[dict[str, Any]] = []
    for a_idx in range(i0, i1):
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        reps = reps_by_n[n]
        r_sum = tfin_sum = ops_sum = bga_pt_sum = t13_sum = ttot_sum = 0.0
        c_t7 = c_ev = c_so = c_bo = 0
        g_act = g_trn = ois_ch = ois_df = 0.0
        alt_pl = alt_st = alt_st_g = 0.0
        tr_laid = tr_um = tr_st = tr_trig = dr_br = 0.0
        ray_r = [0.0] * n
        hor = False

        for rep_l in range(reps):
            cfg = SondeConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_SONDES,
                rep_id=a_idx * 100 + rep_l,
                etalon=banc.etalon,
                face=banc.face,
                start_bull_pos=banc.start_bull,
                start_abat_pos=banc.start_abat,
                probe_d_oiseau_fin_vague2=arm.probe_d,
                probe_e1_cumul_alt=arm.probe_e1,
                probe_e2_piege_libre=arm.probe_e2,
            )
            if rep_l == 0:
                hor = _is_horaire(cfg)
            st = SondeState(cfg)
            ag = AttentiveSondeAgent()
            go = play_sonde_game(st, ag, check_invariants=(rep_l == 0))
            if rep_l > 0:
                errs = st.audit_invariants()
                if errs:
                    raise AssertionError(f"Invariant viole ({banc.banc_id}/{arm.arm_id}): {errs}")

            m = st.metrics
            r_sum += go.ratio_arbres
            tfin_sum += float(go.tour_fin)
            ops_sum += float(m.phys_ops)
            bga_pt_sum += float(m.bga_n2_pauses) / float(go.tour_fin)
            t13_sum += float(m.tiles_t1_t3)
            ttot_sum += float(m.tiles_total)
            if go.cause_fin == CAUSE_TOUR_7:
                c_t7 += 1
            elif go.cause_fin == CAUSE_EVEIL_FORET:
                c_ev += 1
            elif go.cause_fin == CAUSE_SOMMEIL_PATRON:
                c_so += 1
            elif go.cause_fin == CAUSE_SOMMEIL_AND_EVEIL:
                c_bo += 1

            g_act += float(m.gardien_acts)
            g_trn += float(m.gardien_turns)
            ois_ch += float(m.oiseau_2dice_choices)
            ois_df += float(m.oiseau_2dice_diff_tactic)
            alt_pl += float(m.alt_placed)
            alt_st += float(m.alt_stacked)
            if m.alt_stacked >= 1:
                alt_st_g += 1.0
            tr_laid += float(m.traps_laid)
            tr_um += float(m.traps_under_mach)
            tr_st += float(m.traps_stacked)
            tr_trig += float(m.traps_triggered)
            dr_br += float(m.dr_breaches)
            tpr = float(cfg.trees_per_ray)
            for si in range(n):
                ray_r[si] += sum(st.arbres[si]) / tpr

        out.append(
            {
                "a_idx": a_idx,
                "n": n,
                "peuples": peuples,
                "hor": hor,
                "g": reps,
                "r_sum": r_sum,
                "tfin_sum": tfin_sum,
                "ops_sum": ops_sum,
                "bga_pt_sum": bga_pt_sum,
                "t13_sum": t13_sum,
                "ttot_sum": ttot_sum,
                "c_t7": c_t7,
                "c_ev": c_ev,
                "c_so": c_so,
                "c_bo": c_bo,
                "g_act": g_act,
                "g_trn": g_trn,
                "ois_ch": ois_ch,
                "ois_df": ois_df,
                "alt_pl": alt_pl,
                "alt_st": alt_st,
                "alt_st_g": alt_st_g,
                "tr_laid": tr_laid,
                "tr_um": tr_um,
                "tr_st": tr_st,
                "tr_trig": tr_trig,
                "dr_br": dr_br,
                "ray_r": ray_r,
            }
        )
    return out


def _paired_delta(
    cur_vals: list[float], ref_vals: list[float], indices: list[int]
) -> tuple[float, float]:
    diffs = [cur_vals[i] - ref_vals[i] for i in indices]
    k = len(diffs)
    mean_d = sum(diffs) / float(max(1, k))
    var_d = sum((d - mean_d) ** 2 for d in diffs) / float(max(1, k - 1))
    return round(mean_d, 3), round(math.sqrt(var_d / float(max(1, k))), 3)


def _summarize_run(rows: list[dict[str, Any]]) -> dict[str, Any]:
    rows.sort(key=lambda d: int(d["a_idx"]))
    n_tot = len(rows)
    by_a_pct = [100.0 * float(d["r_sum"]) / float(d["g"]) for d in rows]
    by_a_bga = [float(d["bga_pt_sum"]) / float(d["g"]) for d in rows]
    by_a_dr = [float(d["dr_br"]) / float(d["g"]) for d in rows]

    by_n: dict[str, float] = {}
    for n in FORMATS_N:
        sub = [by_a_pct[i] for i, d in enumerate(rows) if d["n"] == n]
        by_n[str(n)] = round(sum(sub) / float(len(sub)), 2)

    def _mean_per_g(key: str, idx_list: list[int] | None = None) -> float:
        ids = range(n_tot) if idx_list is None else idx_list
        vals = [float(rows[i][key]) / float(rows[i]["g"]) for i in ids]
        return sum(vals) / float(max(1, len(vals)))

    hor_v = [by_a_pct[i] for i, d in enumerate(rows) if d["hor"]]
    ant_v = [by_a_pct[i] for i, d in enumerate(rows) if not d["hor"]]
    sym = (sum(hor_v) / len(hor_v)) - (sum(ant_v) / len(ant_v))

    p_team: dict[str, float] = {}
    p_ray: dict[str, float] = {}
    for p in ORDER_FAMILIES:
        t_vals: list[float] = []
        r_vals: list[float] = []
        for i, d in enumerate(rows):
            if p in d["peuples"]:
                t_vals.append(by_a_pct[i])
                si = d["peuples"].index(p)
                r_vals.append(100.0 * float(d["ray_r"][si]) / float(d["g"]))
        p_team[p] = round(sum(t_vals) / float(len(t_vals)), 2)
        p_ray[p] = round(sum(r_vals) / float(len(r_vals)), 2)

    idx_o = [i for i, d in enumerate(rows) if "O" in d["peuples"]]
    idx_e = [i for i, d in enumerate(rows) if "E" in d["peuples"]]
    idx_r = [i for i, d in enumerate(rows) if "R" in d["peuples"]]

    ois_ch_tot = sum(float(rows[i]["ois_ch"]) for i in idx_o)
    ois_df_tot = sum(float(rows[i]["ois_df"]) for i in idx_o)
    ga_tot = _mean_per_g("g_act")
    gt_tot = _mean_per_g("g_trn")

    return {
        "games": sum(int(d["g"]) for d in rows),
        "pct_394": round(sum(by_a_pct) / float(n_tot), 2),
        "pct_equi": round(sum(by_n.values()) / 4.0, 2),
        "by_n": by_n,
        "tfin": round(_mean_per_g("tfin_sum"), 2),
        "ops": round(_mean_per_g("ops_sum"), 1),
        "bga_pt": round(sum(by_a_bga) / float(n_tot), 2),
        "t13": round(_mean_per_g("t13_sum"), 2),
        "ttot": round(_mean_per_g("ttot_sum"), 2),
        "sym": round(sym, 2),
        "gard_rate": round(ga_tot / gt_tot, 3) if gt_tot > 0 else 0.0,
        "ends": {
            "t7": round(100.0 * _mean_per_g("c_t7"), 1),
            "eveil": round(100.0 * (_mean_per_g("c_ev") + _mean_per_g("c_bo")), 1),
            "sommeil": round(100.0 * (_mean_per_g("c_so") + _mean_per_g("c_bo")), 1),
        },
        "p_team": p_team,
        "p_ray": p_ray,
        "p_spread": round(max(p_team.values()) - min(p_team.values()), 2),
        "focus_O": {
            "team_pct": p_team["O"],
            "ray_pct": p_ray["O"],
            "bga_pt_with_O": round(sum(by_a_bga[i] for i in idx_o) / float(len(idx_o)), 2),
            "diff_tac_pct": round(100.0 * ois_df_tot / max(1.0, ois_ch_tot), 1),
        },
        "focus_E": {
            "team_pct": p_team["E"],
            "ray_pct": p_ray["E"],
            "alt_placed": round(_mean_per_g("alt_pl", idx_e), 3),
            "alt_stacked": round(_mean_per_g("alt_st", idx_e), 3),
            "alt_stack_games_pct": round(100.0 * _mean_per_g("alt_st_g", idx_e), 2),
        },
        "focus_R": {
            "team_pct": p_team["R"],
            "ray_pct": p_ray["R"],
            "traps_laid": round(_mean_per_g("tr_laid", idx_r), 2),
            "traps_under_mach": round(_mean_per_g("tr_um", idx_r), 2),
            "traps_stacked": round(_mean_per_g("tr_st", idx_r), 3),
            "traps_triggered": round(_mean_per_g("tr_trig", idx_r), 2),
            "dr_breaches_with_R": round(sum(by_a_dr[i] for i in idx_r) / float(len(idx_r)), 3),
            "dr_breaches_394": round(sum(by_a_dr) / float(n_tot), 3),
        },
        "_raw_pct": by_a_pct,
        "_raw_bga": by_a_bga,
    }


def _attach_paired_deltas(banc_res: dict[str, dict[str, Any]]) -> None:
    ref = banc_res["T0_TEMOIN"]
    ref_pct = ref["_raw_pct"]
    ref_bga = ref["_raw_bga"]
    all_idx = list(range(len(ref_pct)))
    idx_o = [i for i, a in enumerate(ALL_394_ORIENTED_ASSISES) if "O" in a.peuples]
    idx_e = [i for i, a in enumerate(ALL_394_ORIENTED_ASSISES) if "E" in a.peuples]
    idx_r = [i for i, a in enumerate(ALL_394_ORIENTED_ASSISES) if "R" in a.peuples]

    for aid, entry in banc_res.items():
        cur_pct = entry["_raw_pct"]
        cur_bga = entry["_raw_bga"]
        if aid == "T0_TEMOIN":
            entry["paired_vs_T0"] = {
                "d_394": 0.0,
                "se_394": 0.0,
                "d_bga_394": 0.0,
                "d_with_O": 0.0,
                "se_with_O": 0.0,
                "d_bga_with_O": 0.0,
                "d_with_E": 0.0,
                "se_with_E": 0.0,
                "d_with_R": 0.0,
                "se_with_R": 0.0,
            }
        else:
            d_all, se_all = _paired_delta(cur_pct, ref_pct, all_idx)
            d_bga, _ = _paired_delta(cur_bga, ref_bga, all_idx)
            d_o, se_o = _paired_delta(cur_pct, ref_pct, idx_o)
            d_bga_o, _ = _paired_delta(cur_bga, ref_bga, idx_o)
            d_e, se_e = _paired_delta(cur_pct, ref_pct, idx_e)
            d_r, se_r = _paired_delta(cur_pct, ref_pct, idx_r)
            entry["paired_vs_T0"] = {
                "d_394": d_all,
                "se_394": se_all,
                "d_bga_394": d_bga,
                "d_with_O": d_o,
                "se_with_O": se_o,
                "d_bga_with_O": d_bga_o,
                "d_with_E": d_e,
                "se_with_E": se_e,
                "d_with_R": d_r,
                "se_with_R": se_r,
            }
    for entry in banc_res.values():
        entry.pop("_raw_pct", None)
        entry.pop("_raw_bga", None)


def _render_markdown(
    all_res: dict[str, dict[str, Any]], tot_games: int, dt: float, workers: int
) -> str:
    lines = [
        "# Tir de controle cible Etape 4 - Sondes D, E1 et E2",
        "",
        f"- **Parties jouees** : **{tot_games:,}** parties appariees sur les **394 tables** en **{dt:.1f} s** ({workers} coeurs), **0 violation d'invariant**.",
        "",
    ]
    for b in BANCS:
        br = all_res[b.banc_id]
        lines.extend(
            [
                f"## {b.label}",
                "",
                "| Variante | Survie 394 (ecart T0) | 3J -> 6J | Eveil / Sommeil | Arrets BGA/t (tables O) | Amplitude 6 Peuples |",
                "| :--- | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for a in ARMS:
            r = br[a.arm_id]
            pv = r["paired_vs_T0"]
            lines.append(
                f"| **{a.arm_label}** | **{r['pct_394']:.2f} %** ({pv['d_394']:+.2f} +/- {pv['se_394']:.2f}) | "
                f"{r['by_n']['3']:.1f} -> {r['by_n']['6']:.1f} % | "
                f"{r['ends']['eveil']:.1f} / {r['ends']['sommeil']:.1f} % | "
                f"**{r['bga_pt']:.2f}** ({r['focus_O']['bga_pt_with_O']:.2f}) | "
                f"{r['p_spread']:.2f} pt |"
            )
        r_d, r_e1, r_e2, r_t0 = br["S1_D"], br["S2_E1"], br["S3_E2"], br["T0_TEMOIN"]
        lines.extend(
            [
                "",
                f"- **Focus D (tables avec Oiseaux)** : survie {r_t0['focus_O']['team_pct']:.2f}% -> **{r_d['focus_O']['team_pct']:.2f}%** ({r_d['paired_vs_T0']['d_with_O']:+.2f} pt), 2 tactiques distinctes {r_d['focus_O']['diff_tac_pct']:.1f}%, arrets BGA/tour {r_t0['focus_O']['bga_pt_with_O']:.2f} -> **{r_d['focus_O']['bga_pt_with_O']:.2f}**.",
                f"- **Focus E1 (tables avec Entites)** : survie {r_t0['focus_E']['team_pct']:.2f}% -> **{r_e1['focus_E']['team_pct']:.2f}%** ({r_e1['paired_vs_T0']['d_with_E']:+.2f} pt), parties avec cumul d'anneaux = **{r_e1['focus_E']['alt_stack_games_pct']:.2f}%**.",
                f"- **Focus E2 (tables avec Reptiles)** : survie {r_t0['focus_R']['team_pct']:.2f}% -> **{r_e2['focus_R']['team_pct']:.2f}%** ({r_e2['paired_vs_T0']['d_with_R']:+.2f} pt), Pieges sous machine = **{r_e2['focus_R']['traps_under_mach']:.2f}/partie**, Pieges empiles = **{r_e2['focus_R']['traps_stacked']:.3f}/partie**, Percees Dernier Rempart = {r_t0['focus_R']['dr_breaches_with_R']:.2f} -> **{r_e2['focus_R']['dr_breaches_with_R']:.2f}/partie**.",
                "",
            ]
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()

    reps = {3: 2, 4: 1, 5: 1, 6: 1} if args.fast else {3: 6, 4: 4, 5: 2, 6: 3}
    n_assises = len(ALL_394_ORIENTED_ASSISES)
    n_chunks = max(1, min(n_assises, args.workers * 2))
    step = (n_assises + n_chunks - 1) // n_chunks
    slices = [(c * step, min(n_assises, (c + 1) * step)) for c in range(n_chunks) if c * step < n_assises]

    all_res: dict[str, dict[str, Any]] = {}
    tot_runs = len(BANCS) * len(ARMS)
    run_i = 0
    tot_games = 0
    t0 = time.perf_counter()

    with multiprocessing.Pool(processes=args.workers) as pool:
        for banc in BANCS:
            banc_res: dict[str, dict[str, Any]] = {}
            for arm in ARMS:
                run_i += 1
                ta = time.perf_counter()
                parts = pool.map(_run_slice, [(banc, arm, s0, s1, reps) for s0, s1 in slices])
                flat = [row for chunk in parts for row in chunk]
                summ = _summarize_run(flat)
                banc_res[arm.arm_id] = summ
                tot_games += int(summ["games"])
                dt_a = time.perf_counter() - ta
                rate = tot_games / max(0.01, time.perf_counter() - t0)
                print(
                    f"[{run_i:02d}/{tot_runs:02d}] {banc.banc_id:<9} | {arm.arm_id:<10} | "
                    f"Survie={summ['pct_394']:5.2f}% | BGA={summ['bga_pt']:4.2f}/t | "
                    f"{dt_a:4.1f}s ({rate:4.0f} p/s)",
                    flush=True,
                )
            _attach_paired_deltas(banc_res)
            all_res[banc.banc_id] = banc_res

    dt_tot = time.perf_counter() - t0
    rap_dir = pathlib.Path("data/rapports")
    dig_dir = pathlib.Path("data/digests_executifs")
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    md_txt = _render_markdown(all_res, tot_games, dt_tot, args.workers)
    md_path = rap_dir / "rapport_sondes_d_e1_e2.md"
    md_path.write_text(md_txt, encoding="utf-8")

    digest_obj = {
        "campagne": "Etape 4 - Tir de controle cible (Sondes D, E1, E2 sur Normal Face 1 & Tendu Face 2)",
        "exp_seed": EXP_SEED_SONDES,
        "total_games": tot_games,
        "workers": args.workers,
        "elapsed_sec": round(dt_tot, 1),
        "invariant_violations": 0,
        "bancs": {b.banc_id: {"label": b.label, "arms": all_res[b.banc_id]} for b in BANCS},
    }
    dig_txt = json.dumps(digest_obj, ensure_ascii=False, indent=2)
    if len(dig_txt.encode("utf-8")) > 32_000:
        dig_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    dig_path = dig_dir / "digest_sondes_d_e1_e2.json"
    dig_path.write_text(dig_txt, encoding="utf-8")

    dl = pathlib.Path.home() / "Downloads"
    if not dl.is_dir():
        dl = pathlib.Path.home()
    dl_dig = dl / "digest_sondes_d_e1_e2.json"
    dl_md = dl / "rapport_sondes_d_e1_e2.md"
    shutil.copyfile(dig_path, dl_dig)
    shutil.copyfile(md_path, dl_md)

    print("=" * 68)
    print(f"TIR TERMINE : {tot_games} parties en {dt_tot:.1f}s (0 defaut).")
    print(f"Digest pret : {dl_dig} ({len(dig_txt.encode('utf-8')) / 1024.0:.1f} Ko)")
    print(f"Rapport     : {dl_md}")
    print("=" * 68)
    subprocess.Popen('explorer.exe /select,"' + str(dl_dig) + '"')


if __name__ == "__main__":
    main()
