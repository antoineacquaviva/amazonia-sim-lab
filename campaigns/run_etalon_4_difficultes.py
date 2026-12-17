"""Tir etalon officiel de cloture d'Etape 4 sur les 4 niveaux de difficulte (394 tables)."""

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
    CoreConfig,
    CoreState,
    build_catalog,
    is_horaire_assise,
    play_game,
)

EXP_SEED_ETALON_FINAL: int = 20261215
FORMATS_N: tuple[int, ...] = (3, 4, 5, 6)


@dataclass(frozen=True, slots=True)
class BenchmarkArm:
    arm_id: str
    group: str
    label: str
    difficulty: str
    etalon: bool
    dual_gardiens: bool
    bot_kind: str


# AUDIT [DEAD-11 | CODE-MORT | MINEUR] : campagne entièrement couverte par referentiel.py (12 bras sur ses 23),
# avec des graines non appariées entre miroirs (rep_id = a_idx * 100 + rep_l). STATUS.md cite encore ses
# chiffres (59,06 et 58,74 %). Piste : archiver le script et son digest, puis pointer Dockerfile.worker vers le
# Référentiel ou le scanner.
BENCHMARK_ARMS: tuple[BenchmarkArm, ...] = (
    # 1. Les 4 niveaux de difficulte officiels (Coeur a blanc & 30 tuiles etalons)
    BenchmarkArm(
        "DEC_BLANC",
        "DIFF_BLANC",
        "Decouverte (Face 1, pos. 1-2) - Coeur a blanc",
        "DECOUVERTE",
        False,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "NOR_BLANC",
        "DIFF_BLANC",
        "Normal (Face 1, pos. 2-3) - Coeur a blanc",
        "NORMAL",
        False,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "TEN_BLANC",
        "DIFF_BLANC",
        "Tendu (Face 2, pos. 1-2) - Coeur a blanc",
        "TENDU",
        False,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "EXP_BLANC",
        "DIFF_BLANC",
        "Expert (Face 2, pos. 2-3) - Coeur a blanc",
        "EXPERT",
        False,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "DEC_ETALON",
        "DIFF_ETALON",
        "Decouverte (Face 1, pos. 1-2) - 30 tuiles etalons",
        "DECOUVERTE",
        True,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "NOR_ETALON",
        "DIFF_ETALON",
        "Normal (Face 1, pos. 2-3) - 30 tuiles etalons",
        "NORMAL",
        True,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "TEN_ETALON",
        "DIFF_ETALON",
        "Tendu (Face 2, pos. 1-2) - 30 tuiles etalons",
        "TENDU",
        True,
        False,
        "B2_BONNE_MUET",
    ),
    BenchmarkArm(
        "EXP_ETALON",
        "DIFF_ETALON",
        "Expert (Face 2, pos. 2-3) - 30 tuiles etalons",
        "EXPERT",
        True,
        False,
        "B2_BONNE_MUET",
    ),
    # 2. Preparation Etape 5 : 15 Gardiens a double declencheur sur les 6 cases
    BenchmarkArm(
        "NOR_ETALON_DUAL15",
        "ETAPE5_READY",
        "Normal Etalon - 15 Gardiens a double declencheur (6 cases)",
        "NORMAL",
        True,
        True,
        "B2_BONNE_MUET",
    ),
    # 3. Echelle de maitrise et cout du silence en mode Normal Etalon
    BenchmarkArm(
        "NOR_ETALON_B0_HASARD",
        "ECHELLE_NORMAL",
        "Normal Etalon - Coups legaux au hasard",
        "NORMAL",
        True,
        False,
        "B0_HASARD",
    ),
    BenchmarkArm(
        "NOR_ETALON_B1_DEBUTANTS",
        "ECHELLE_NORMAL",
        "Normal Etalon - Equipe debutante reactive",
        "NORMAL",
        True,
        False,
        "B1_MYOPE",
    ),
    BenchmarkArm(
        "NOR_ETALON_C4_OUVERT",
        "ECHELLE_NORMAL",
        "Normal Etalon - Equipe attentive paravents ouverts",
        "NORMAL",
        True,
        False,
        "C4_ATTENTIF_OUVERT",
    ),
)


def _run_arm_slice(
    task: tuple[BenchmarkArm, int, int, dict[int, int]],
) -> list[dict[str, Any]]:
    arm, i0, i1, reps_by_n = task
    cat = (
        build_catalog("ETALON" if arm.etalon else "BLANC", dual_gardiens=True)
        if arm.dual_gardiens
        else None
    )
    out: list[dict[str, Any]] = []

    for a_idx in range(i0, i1):
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        hor = is_horaire_assise(peuples)
        reps = reps_by_n[n]

        ratios: list[float] = []
        tfin_s = ops_s = bga_pt_s = t13_s = ttot_s = 0.0
        c_t7 = c_ev = c_so = c_bo = 0
        g_act = g_trn = ois_ch = ois_df = 0.0
        sab_in = sab_re = tr_laid = tr_um = tr_tr = alt_pl = alt_st = dr_br = 0.0
        ray_r = [0.0] * n

        for rep_l in range(reps):
            cfg = CoreConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_ETALON_FINAL,
                rep_id=a_idx * 100 + rep_l,
                difficulty=arm.difficulty,
                etalon=arm.etalon,
                custom_catalog=cat,
            )
            st = CoreState(cfg)
            ag = make_agent(arm.bot_kind)
            go = play_game(st, ag, check_invariants=(rep_l == 0))
            if rep_l > 0:
                errs = st.audit_invariants()
                if errs:
                    raise AssertionError(f"Invariant viole ({arm.arm_id}): {errs}")

            m = st.metrics
            ratios.append(100.0 * go.ratio_arbres)
            tfin_s += float(go.tour_fin)
            ops_s += float(m.phys_ops)
            bga_pt_s += float(m.bga_pauses) / float(go.tour_fin)
            t13_s += float(m.tiles_t1_t3)
            ttot_s += float(m.tiles_total)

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
            sab_in += float(m.saboteurs_infiltrated)
            sab_re += float(m.saboteurs_resolved)
            tr_laid += float(m.traps_laid)
            tr_um += float(m.traps_under_mach)
            tr_tr += float(m.traps_triggered)
            alt_pl += float(m.alt_placed)
            alt_st += float(m.alt_stacked)
            dr_br += float(m.dr_breaches)

            tpr = float(cfg.trees_per_ray)
            for si in range(n):
                ray_r[si] += 100.0 * sum(st.arbres[si]) / tpr

        out.append(
            {
                "a_idx": a_idx,
                "n": n,
                "peuples": peuples,
                "hor": hor,
                "g": reps,
                "ratios": ratios,
                "tfin_s": tfin_s,
                "ops_s": ops_s,
                "bga_pt_s": bga_pt_s,
                "t13_s": t13_s,
                "ttot_s": ttot_s,
                "c_t7": c_t7,
                "c_ev": c_ev,
                "c_so": c_so,
                "c_bo": c_bo,
                "g_act": g_act,
                "g_trn": g_trn,
                "ois_ch": ois_ch,
                "ois_df": ois_df,
                "sab_in": sab_in,
                "sab_re": sab_re,
                "tr_laid": tr_laid,
                "tr_um": tr_um,
                "tr_tr": tr_tr,
                "alt_pl": alt_pl,
                "alt_st": alt_st,
                "dr_br": dr_br,
                "ray_r": ray_r,
            }
        )
    return out


def _cvar20(vals: list[float]) -> float:
    if not vals:
        return 0.0
    ordered = sorted(vals)
    k = max(1, math.ceil(0.20 * len(ordered)))
    return round(sum(ordered[:k]) / float(k), 2)


def _summarize_arm(arm: BenchmarkArm, rows: list[dict[str, Any]]) -> dict[str, Any]:
    rows.sort(key=lambda d: int(d["a_idx"]))
    n_assises = len(rows)
    table_means = [sum(d["ratios"]) / float(d["g"]) for d in rows]
    all_game_ratios = [x for d in rows for x in d["ratios"]]

    by_n: dict[str, float] = {}
    cvar_by_n: dict[str, float] = {}
    for n in FORMATS_N:
        sub_t = [table_means[i] for i, d in enumerate(rows) if int(d["n"]) == n]
        sub_g = [x for d in rows if int(d["n"]) == n for x in d["ratios"]]
        by_n[str(n)] = round(sum(sub_t) / float(len(sub_t)), 2)
        cvar_by_n[str(n)] = _cvar20(sub_g)

    def _mean_table(key: str) -> float:
        return sum(float(d[key]) / float(d["g"]) for d in rows) / float(n_assises)

    hor_v = [table_means[i] for i, d in enumerate(rows) if bool(d["hor"])]
    ant_v = [table_means[i] for i, d in enumerate(rows) if not bool(d["hor"])]
    sym = (sum(hor_v) / float(len(hor_v))) - (sum(ant_v) / float(len(ant_v)))

    p_team: dict[str, float] = {}
    p_ray: dict[str, float] = {}
    for p in ORDER_FAMILIES:
        tv: list[float] = []
        rv: list[float] = []
        for i, d in enumerate(rows):
            peuples_t: tuple[str, ...] = tuple(d["peuples"])
            if p in peuples_t:
                tv.append(table_means[i])
                si = peuples_t.index(p)
                rv.append(float(d["ray_r"][si]) / float(d["g"]))
        p_team[p] = round(sum(tv) / float(len(tv)), 2)
        p_ray[p] = round(sum(rv) / float(len(rv)), 2)

    ga_m = _mean_table("g_act")
    gt_m = _mean_table("g_trn")
    ois_ch_tot = sum(float(d["ois_ch"]) for d in rows)
    ois_df_tot = sum(float(d["ois_df"]) for d in rows)

    mean_394 = sum(table_means) / float(n_assises)
    var_t = sum((v - mean_394) ** 2 for v in table_means) / float(max(1, n_assises - 1))

    return {
        "spec": asdict(arm),
        "games": sum(int(d["g"]) for d in rows),
        "pct_394": round(mean_394, 2),
        "se_394": round(math.sqrt(var_t / float(n_assises)), 2),
        "pct_equi": round(sum(by_n.values()) / 4.0, 2),
        "cvar20_games": _cvar20(all_game_ratios),
        "cvar20_tables": _cvar20(table_means),
        "by_n": by_n,
        "cvar20_by_n": cvar_by_n,
        "tfin": round(_mean_table("tfin_s"), 2),
        "ops": round(_mean_table("ops_s"), 1),
        "bga_pt": round(_mean_table("bga_pt_s"), 2),
        "t13": round(_mean_table("t13_s"), 2),
        "ttot": round(_mean_table("ttot_s"), 2),
        "sym": round(sym, 2),
        "gard_rate": round(ga_m / gt_m, 3) if gt_m > 0 else 0.0,
        "ois_diff_tac_pct": round(100.0 * ois_df_tot / max(1.0, ois_ch_tot), 1),
        "ends": {
            "t7": round(100.0 * _mean_table("c_t7"), 1),
            "eveil": round(100.0 * (_mean_table("c_ev") + _mean_table("c_bo")), 1),
            "sommeil": round(100.0 * (_mean_table("c_so") + _mean_table("c_bo")), 1),
        },
        "levers": {
            "sab_inf": round(_mean_table("sab_in"), 2),
            "sab_res": round(_mean_table("sab_re"), 2),
            "traps_laid": round(_mean_table("tr_laid"), 2),
            "traps_under_m": round(_mean_table("tr_um"), 2),
            "traps_trig": round(_mean_table("tr_tr"), 2),
            "alt_placed": round(_mean_table("alt_pl"), 2),
            "alt_stacked": round(_mean_table("alt_st"), 3),
            "dr_breaches": round(_mean_table("dr_br"), 2),
        },
        "p_team": p_team,
        "p_ray": p_ray,
        "p_spread": round(max(p_team.values()) - min(p_team.values()), 2),
    }


def _render_report(
    res: dict[str, dict[str, Any]], tot_games: int, dt: float, workers: int
) -> str:
    lines: list[str] = [
        "# Etape 4 - Tir etalon officiel du Coeur V9 scelle (4 niveaux de difficulte)",
        "",
        f"- **Volume execute** : **{tot_games:,} parties** appariees (graine `{EXP_SEED_ETALON_FINAL}`) sur les **394 configurations de table** (3 a 6 joueurs) en **{dt:.1f} s** ({workers} coeurs), **0 violation d'invariant**.",
        "",
        "## 1. Etalonnage des 4 niveaux de difficulte — 30 tuiles etalons",
        "",
        "| Niveau de difficulte | Survie 394 (Equi) | 20% pires parties | 3J -> 4J -> 5J -> 6J | Eveil / Sommeil | Tuiles T1-3 / Tot | Gestes | Arrets BGA/t | Amplitude 6 Peuples |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for aid in ("DEC_ETALON", "NOR_ETALON", "TEN_ETALON", "EXP_ETALON"):
        r = res[aid]
        bn = r["by_n"]
        lines.append(
            f"| **{r['spec']['label']}** | **{r['pct_394']:.2f} %** ({r['pct_equi']:.2f} %) | "
            f"{r['cvar20_games']:.1f} % | {bn['3']:.1f} -> {bn['4']:.1f} -> {bn['5']:.1f} -> {bn['6']:.1f} % | "
            f"{r['ends']['eveil']:.1f} / {r['ends']['sommeil']:.1f} % | "
            f"{r['t13']:.2f} / {r['ttot']:.2f} | {r['ops']:.1f} | **{r['bga_pt']:.2f}** | {r['p_spread']:.2f} pt |"
        )

    lines.extend(
        [
            "",
            "## 2. Etalonnage des 4 niveaux de difficulte — Coeur a blanc (sans texte de tuile)",
            "",
            "| Niveau de difficulte | Survie 394 (Equi) | 20% pires parties | 3J -> 4J -> 5J -> 6J | Eveil / Sommeil | Tuiles T1-3 / Tot | Gestes | Arrets BGA/t | Amplitude 6 Peuples |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid in ("DEC_BLANC", "NOR_BLANC", "TEN_BLANC", "EXP_BLANC"):
        r = res[aid]
        bn = r["by_n"]
        lines.append(
            f"| **{r['spec']['label']}** | **{r['pct_394']:.2f} %** ({r['pct_equi']:.2f} %) | "
            f"{r['cvar20_games']:.1f} % | {bn['3']:.1f} -> {bn['4']:.1f} -> {bn['5']:.1f} -> {bn['6']:.1f} % | "
            f"{r['ends']['eveil']:.1f} / {r['ends']['sommeil']:.1f} % | "
            f"{r['t13']:.2f} / {r['ttot']:.2f} | {r['ops']:.1f} | **{r['bga_pt']:.2f}** | {r['p_spread']:.2f} pt |"
        )

    lines.extend(
        [
            "",
            "## 3. Echelle de maitrise, cout du silence & accueil des 15 Gardiens a double declencheur (Mode Normal Etalon)",
            "",
            "| Profil evalue | Survie 394 | 20% pires parties | 3J -> 6J | Tuiles tot. | Cadence Gardiens | Arrets BGA/t |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid in (
        "NOR_ETALON_B0_HASARD",
        "NOR_ETALON_B1_DEBUTANTS",
        "NOR_ETALON",
        "NOR_ETALON_DUAL15",
        "NOR_ETALON_C4_OUVERT",
    ):
        r = res[aid]
        bn = r["by_n"]
        lines.append(
            f"| **{r['spec']['label']}** | **{r['pct_394']:.2f} %** | {r['cvar20_games']:.1f} % | "
            f"{bn['3']:.1f} -> {bn['6']:.1f} % | {r['ttot']:.2f} | {r['gard_rate']:.3f}/t | **{r['bga_pt']:.2f}** |"
        )

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()

    reps = {3: 1, 4: 1, 5: 1, 6: 1} if args.fast else {3: 4, 4: 2, 5: 2, 6: 2}
    n_assises = len(ALL_394_ORIENTED_ASSISES)
    n_chunks = max(1, min(n_assises, args.workers * 2))
    step = (n_assises + n_chunks - 1) // n_chunks
    slices = [
        (c * step, min(n_assises, (c + 1) * step))
        for c in range(n_chunks)
        if c * step < n_assises
    ]

    results: dict[str, dict[str, Any]] = {}
    tot_games = 0
    t0 = time.perf_counter()

    with multiprocessing.Pool(processes=args.workers) as pool:
        for idx_a, arm in enumerate(BENCHMARK_ARMS, 1):
            ta = time.perf_counter()
            parts = pool.map(_run_arm_slice, [(arm, s0, s1, reps) for s0, s1 in slices])
            flat = [row for chunk in parts for row in chunk]
            summ = _summarize_arm(arm, flat)
            results[arm.arm_id] = summ
            tot_games += int(summ["games"])
            dt_a = time.perf_counter() - ta
            rate = tot_games / max(0.01, time.perf_counter() - t0)
            print(
                f"[{idx_a:02d}/{len(BENCHMARK_ARMS):02d}] {arm.arm_id:<24} | "
                f"Survie={summ['pct_394']:5.2f}% (3J={summ['by_n']['3']:4.1f}% -> 6J={summ['by_n']['6']:4.1f}%) | "
                f"BGA={summ['bga_pt']:4.2f}/t | {dt_a:4.1f}s ({rate:4.0f} p/s)",
                flush=True,
            )

    dt_tot = time.perf_counter() - t0
    rap_dir = pathlib.Path("data/rapports")
    dig_dir = pathlib.Path("data/digests_executifs")
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    md_path = rap_dir / "rapport_etalon_4_difficultes.md"
    md_path.write_text(
        _render_report(results, tot_games, dt_tot, args.workers),
        encoding="utf-8",
        newline="\n",
    )

    digest_obj = {
        "campagne": "Etape 4 - Tir etalon officiel du Coeur V9 scelle (4 niveaux de difficulte & accueil 15 doubles declencheurs)",
        "exp_seed": EXP_SEED_ETALON_FINAL,
        "total_games": tot_games,
        "workers": args.workers,
        "elapsed_sec": round(dt_tot, 1),
        "invariant_violations": 0,
        "arms": results,
    }
    dig_txt = json.dumps(digest_obj, ensure_ascii=False, indent=2) + "\n"
    if len(dig_txt.encode("utf-8")) > 33_000:
        dig_txt = (
            json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
    dig_path = dig_dir / "digest_etalon_4_difficultes.json"
    dig_path.write_text(dig_txt, encoding="utf-8", newline="\n")

    dl = pathlib.Path.home() / "Downloads"
    if not dl.is_dir():
        dl = pathlib.Path.home()
    dl_dig = dl / "digest_etalon_4_difficultes.json"
    dl_md = dl / "rapport_etalon_4_difficultes.md"
    shutil.copyfile(dig_path, dl_dig)
    shutil.copyfile(md_path, dl_md)

    print("=" * 70)
    print(
        f"TIR ETALON FINAL TERMINE : {tot_games} parties en {dt_tot:.1f}s (0 defaut)."
    )
    print(f"Digest pret : {dl_dig} ({len(dig_txt.encode('utf-8')) / 1024.0:.1f} Ko)")
    print(f"Rapport     : {dl_md}")
    print("=" * 70)
    # AUDIT [BUG-07 | BOGUE | MINEUR] : appel Windows sans garde : FileNotFoundError sous Linux et dans Docker,
    # donc code de sortie en erreur après un tir réussi. Piste : if os.name == "nt", comme dans referentiel.py.
    subprocess.Popen('explorer.exe /select,"' + str(dl_dig) + '"')


if __name__ == "__main__":
    main()
