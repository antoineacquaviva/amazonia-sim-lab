"""Sondes comparatives appariées CRN pour la campagne v7.4 (100 % local PyPy 3.11, 0 € Cloud/LLM).

Exécute sur les 197 assises canoniques (3J-6J) :
1. Sonde 1 — Pont v7.3 (effet pur de l'optimisation du bot Essaim à règles RULES_PRESET_V7_3 constantes) :
   - `exp_seed = 20261203` (identique à la campagne officielle v7.3)
   - `B2` : 12 graines/assise (2 364 parties) — ventilation globale, 3J-6J, 4J sans I / 4J+I sans H / 4J+H+I, Essaim/G13
   - `B3` : 3 graines/assise appariées CRN (591 paires) + 24 paires dédiées sur `N4-ERMI`
2. Sonde 2 — Factoriel 2x2 CRN sur Le Sommeil du Patron v7.4 (`V7_4_INTEGRAL` vs `V7_4_UNIFIED` x `ASAP` vs `MAX_TREES`) :
   - `exp_seed = 20261204`, `B2`, 12 graines/assise sur les 197 assises (2 364 parties/bras)
   - Exploite l'identité bit-à-bit vérifiée sur `o=0` (ASAP==MAX_TREES) et `o<=1` (INTEGRAL==UNIFIED)
   - Stratification complète globale, 3J-6J, `o=0/1/2`, calendrier Acte 1 T1-T4, marche des Rêves, démontages Patron (total & rang 1),
     coût d'une marche inachevée, stationnement rang 1, et bilan Double Horizon `Arbres(T_exploit) - Arbres(T8)` avec IC95.
3. Sonde 3 — Option `R7 Le Curupira` (`r7_choice_slide_or_alter = True` vs `False`) :
   - Appariement CRN exact sur les 64 assises contenant `R7` (dont 15 `E sans H` et 49 `E + H`), 12 graines/assise (768 paires/mode),
     en `V7_4_INTEGRAL` et `V7_4_UNIFIED`, avec activations `R7`, marche/rappel rang 1, Sommeil et survie (IC95).

Sorties isolées :
- `data/probes_v7_4/sondes_comparatives_v7_4.json`
- `docs/rapports/sondes_comparatives_v7_4.md`
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import statistics
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b2
from campaigns.designs import enumerate_197_canonical_assises
from campaigns.stats_tools import cvar_exact_values, paired_diff_cluster_ci95
from engine.core_engine import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
    get_edited_game_over,
)
from engine.state import (
    FAMILLE_REVE,
    PEUPLES_ONIRIQUES,
    PROFIL_A_V7,
    RULES_PRESET_V7_3,
    RULES_PRESET_V7_4_INTEGRAL,
    RULES_PRESET_V7_4_UNIFIED,
    SYNERGY_META,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

OUT_JSON: Path = ROOT / "data" / "probes_v7_4" / "sondes_comparatives_v7_4.json"
OUT_MD: Path = ROOT / "docs" / "rapports" / "sondes_comparatives_v7_4.md"
R7_TID: str = next(tid for tid, m in SYNERGY_META.items() if m[0] == FAMILLE_REVE and m[2] == 7)


def _mean_ci95_cluster(by_cluster: dict[str, list[float]]) -> dict[str, float]:
    """Moyenne globale et IC95 par grappes d'assises (approximation normale CR1)."""
    all_vals: list[float] = []
    cl_means: list[float] = []
    for vals in by_cluster.values():
        if vals:
            all_vals.extend(vals)
            cl_means.append(sum(vals) / len(vals))
    if not all_vals:
        return {"mean": 0.0, "ci_lo": 0.0, "ci_hi": 0.0, "half_width": 0.0, "n": 0}
    mu = sum(all_vals) / len(all_vals)
    k = len(cl_means)
    if k < 2:
        if len(all_vals) < 2:
            return {"mean": mu, "ci_lo": mu, "ci_hi": mu, "half_width": 0.0, "n": len(all_vals)}
        sd = statistics.stdev(all_vals)
        hw = 1.96 * sd / math.sqrt(len(all_vals))
        return {"mean": mu, "ci_lo": mu - hw, "ci_hi": mu + hw, "half_width": hw, "n": len(all_vals)}
    mean_cl = sum(cl_means) / k
    var_cl = sum((m - mean_cl) ** 2 for m in cl_means) / (k - 1)
    se = math.sqrt(var_cl / k)
    hw = 1.96 * se
    return {"mean": mu, "ci_lo": mu - hw, "ci_hi": mu + hw, "half_width": hw, "n": len(all_vals)}


def _run_single_game(args: tuple[str, str, str, bool, str, tuple[str, ...], int, int]) -> dict[str, Any]:
    """Exécute une partie double horizon complète (B2 ou B3) et retourne la ligne télémétrique."""
    tag, preset, closing_policy, r7_opt, bot_name, peuples, exp_seed, rep_id = args
    n_pl = len(peuples)
    cfg = GameConfig(
        n_players=n_pl,
        mode=4,
        peuples=peuples,
        coordonnateur_initial=rep_id % n_pl,
        max_revision_passes=3,
        exp_seed=exp_seed,
        rep_id=rep_id,
        reglette_profile=PROFIL_A_V7,
        rules_preset=preset,
        sommeil_closing_policy=closing_policy,
        r7_choice_slide_or_alter=r7_opt,
        continue_after_early_victory=True,
    )
    trk = TelemetryTracker()
    st = GameState(cfg)
    if bot_name == "B3":
        res = play_game_b3(
            st,
            k_max_passes=3,
            max_steps=2000,
            telemetry=trk,
            n_determinizations=2,
            max_determinizations=4,
            max_candidates=4,
            horizon_turns=1,
        )
    else:
        res = play_game_b2(st, k_max_passes=3, max_steps=2000, telemetry=trk)

    ts = trk.summary()
    ed = trk.edited_horizon_or_final(res)
    ed_res = get_edited_game_over(st, res)
    o_cnt = sum(1 for p in peuples if p in PEUPLES_ONIRIQUES)
    ta_raw = getattr(ed, "tile_activations", ())
    ta_map = dict(ta_raw) if ta_raw else {}
    r7_acts = int(ta_map.get(R7_TID, 0))

    return {
        "tag": tag,
        "assise_key": f"N{n_pl}-{''.join(peuples)}",
        "n_players": n_pl,
        "peuples": "".join(peuples),
        "o_cnt": o_cnt,
        "has_I": "I" in peuples,
        "has_H": "H" in peuples,
        "has_E": "E" in peuples,
        "has_R7": R7_TID in cfg.lisiere_slots,
        "rep_id": rep_id,
        "bot": bot_name,
        "ratio_ed": float(ed.ratio_arbres),
        "ratio_t8": float(res.ratio_arbres),
        "score_ed": int(ed.score_arbres),
        "score_t8": int(res.score_arbres),
        "delta_trees": int(ed.score_arbres) - int(res.score_arbres),
        "tour_ed": int(ed.tour_fin),
        "cause_ed": str(ed.cause_fin),
        "is_early": bool(ed.cause_fin in (CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS)),
        "is_sommeil": bool(ed.cause_fin == CAUSE_REVE_RANG_1),
        "is_eveil": bool(ed.cause_fin == CAUSE_REVEIL_GARDIENS),
        "is_t8": bool(ed.cause_fin == CAUSE_TOUR_8),
        "is_collapse": bool(ed_res.score_arbres == 0),
        "mem_debt": int(ed.mem_debt_score),
        "phys_ops_ed": int(ed.total_physical_ops),
        "phys_ops_t8": int(ts.total_physical_ops),
        "recall_reves_rk1": int(ed.repousse_recall_reves_rank1),
        "recall_reves_total": int(ed.repousse_recall_reves),
        "patron_dism_total": int(ed.patron_dismantled_total),
        "patron_dism_reves": int(ed.patron_dismantled_reves),
        "patron_dism_rk1": int(ed.patron_rank1_reves_dismantled),
        "sommeil_wait_turns": int(ed.sommeil_rank1_waiting_turns),
        "nid_deploy_bug": int(ed.nid_deploy_bug),
        "nid_deploy_foret": int(ed.nid_deploy_foret),
        "bugs_unused_end": int(ed.bugs_unused_end),
        "insectes_unused_end": int(ed.insectes_foret_unused_end),
        "parade_insectes": int(ed.da_parade_avec_insectes),
        "g13_depot": int(ed.g13_depot_uses),
        "g13_parcel": int(ed.g13_parcel_uses),
        "r7_activations": r7_acts,
    }


def _summarize_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if n == 0:
        return {"n": 0}
    by_cl_ed: dict[str, list[float]] = {}
    by_cl_t8: dict[str, list[float]] = {}
    for r in rows:
        k = r["assise_key"]
        by_cl_ed.setdefault(k, []).append(r["ratio_ed"] * 100.0)
        by_cl_t8.setdefault(k, []).append(r["ratio_t8"] * 100.0)
    ed_ci = _mean_ci95_cluster(by_cl_ed)
    t8_ci = _mean_ci95_cluster(by_cl_t8)

    ratios_ed = [r["ratio_ed"] * 100.0 for r in rows]
    cvar20_ed = cvar_exact_values(ratios_ed, alpha=0.20)
    som_rows = [r for r in rows if r["is_sommeil"]]
    ev_rows = [r for r in rows if r["is_eveil"]]
    early_rows = [r for r in rows if r["is_early"]]

    som_a1 = sum(1 for r in som_rows if r["tour_ed"] <= 4)
    ev_a1 = sum(1 for r in ev_rows if r["tour_ed"] <= 4)
    by_turn_som = {f"T{t}": sum(1 for r in som_rows if r["tour_ed"] == t) / n * 100.0 for t in range(1, 8)}
    by_turn_ev = {f"T{t}": sum(1 for r in ev_rows if r["tour_ed"] == t) / n * 100.0 for t in range(1, 8)}

    def _cf_stats(subset: list[dict[str, Any]]) -> dict[str, Any]:
        if not subset:
            return {"n": 0}
        by_cl: dict[str, list[float]] = {}
        deltas = [float(r["delta_trees"]) for r in subset]
        for r in subset:
            by_cl.setdefault(r["assise_key"], []).append(float(r["delta_trees"]))
        ci = _mean_ci95_cluster(by_cl)
        return {
            "n": len(subset),
            "mean": round(ci["mean"], 3),
            "ci95": [round(ci["ci_lo"], 3), round(ci["ci_hi"], 3)],
            "median": round(statistics.median(deltas), 2),
            "pct_pos": round(sum(1 for d in deltas if d > 0) / len(deltas) * 100.0, 2),
            "pct_zero": round(sum(1 for d in deltas if d == 0) / len(deltas) * 100.0, 2),
            "pct_neg": round(sum(1 for d in deltas if d < 0) / len(deltas) * 100.0, 2),
        }

    # Unfinished dream march cost (games on o>=1 with >=1 dream recalled at rank 1 that did NOT end in Sommeil)
    o_ge1 = [r for r in rows if r["o_cnt"] >= 1]
    march_unfinished = [r for r in o_ge1 if r["recall_reves_rk1"] >= 1 and not r["is_sommeil"]]
    march_zero = [r for r in o_ge1 if r["recall_reves_rk1"] == 0 and not r["is_sommeil"]]

    nid_bug = sum(r["nid_deploy_bug"] for r in rows)
    nid_for = sum(r["nid_deploy_foret"] for r in rows)
    g13_dep = sum(r["g13_depot"] for r in rows)
    g13_par = sum(r["g13_parcel"] for r in rows)
    ins_rows = [r for r in rows if r["has_I"]]

    return {
        "n": n,
        "mem_debt_nonzero": sum(1 for r in rows if r["mem_debt"] != 0),
        "survie_ed_pct": round(ed_ci["mean"], 3),
        "survie_ed_ci95": [round(ed_ci["ci_lo"], 3), round(ed_ci["ci_hi"], 3)],
        "survie_t8_pct": round(t8_ci["mean"], 3),
        "survie_t8_ci95": [round(t8_ci["ci_lo"], 3), round(t8_ci["ci_hi"], 3)],
        "cvar20_ed_pct": round(cvar20_ed, 3),
        "collapse_pct": round(sum(1 for r in rows if r["is_collapse"]) / n * 100.0, 3),
        "tour_mean": round(sum(r["tour_ed"] for r in rows) / n, 3),
        "pct_t8": round(sum(1 for r in rows if r["is_t8"]) / n * 100.0, 2),
        "pct_sommeil": round(len(som_rows) / n * 100.0, 2),
        "pct_sommeil_a1": round(som_a1 / n * 100.0, 3),
        "pct_eveil": round(len(ev_rows) / n * 100.0, 2),
        "pct_eveil_a1": round(ev_a1 / n * 100.0, 3),
        "pct_early_a1": round((som_a1 + ev_a1) / n * 100.0, 3),
        "sommeil_by_turn": {k: round(v, 3) for k, v in by_turn_som.items()},
        "eveil_by_turn": {k: round(v, 3) for k, v in by_turn_ev.items()},
        "recall_reves_rk1_mean": round(sum(r["recall_reves_rk1"] for r in rows) / n, 3),
        "patron_dism_total_mean": round(sum(r["patron_dism_total"] for r in rows) / n, 3),
        "patron_dism_reves_mean": round(sum(r["patron_dism_reves"] for r in rows) / n, 3),
        "patron_dism_rk1_mean": round(sum(r["patron_dism_rk1"] for r in rows) / n, 4),
        "sommeil_wait_turns_mean": round(sum(r["sommeil_wait_turns"] for r in rows) / n, 4),
        "sommeil_wait_games_pct": round(sum(1 for r in rows if r["sommeil_wait_turns"] > 0) / n * 100.0, 3),
        "cf_all_early": _cf_stats(early_rows),
        "cf_sommeil": _cf_stats(som_rows),
        "cf_eveil": _cf_stats(ev_rows),
        "unfinished_march": {
            "n_unfinished": len(march_unfinished),
            "pct_of_o_ge1": round(len(march_unfinished) / max(1, len(o_ge1)) * 100.0, 2),
            "survie_unfinished_pct": round(
                sum(r["ratio_ed"] * 100.0 for r in march_unfinished) / max(1, len(march_unfinished)), 2
            ),
            "score_unfinished_trees": round(
                sum(r["score_ed"] for r in march_unfinished) / max(1, len(march_unfinished)), 2
            ),
            "n_zero_recall": len(march_zero),
            "survie_zero_recall_pct": round(
                sum(r["ratio_ed"] * 100.0 for r in march_zero) / max(1, len(march_zero)), 2
            ),
            "score_zero_recall_trees": round(
                sum(r["score_ed"] for r in march_zero) / max(1, len(march_zero)), 2
            ),
        },
        "essaim": {
            "n_insect_games": len(ins_rows),
            "bug_deploy_pct": round(nid_bug / max(1, nid_bug + nid_for) * 100.0, 2),
            "bugs_unused_end": round(
                sum(r["bugs_unused_end"] for r in ins_rows) / max(1, len(ins_rows)), 2
            ),
            "insectes_unused_end": round(
                sum(r["insectes_unused_end"] for r in ins_rows) / max(1, len(ins_rows)), 2
            ),
            "parade_insectes_mean": round(
                sum(r["parade_insectes"] for r in ins_rows) / max(1, len(ins_rows)), 2
            ),
            "g13_depot_pct": round(g13_dep / max(1, g13_dep + g13_par) * 100.0, 2),
            "g13_total_uses": g13_dep + g13_par,
        },
        "r7_activations_mean": round(sum(r["r7_activations"] for r in rows) / n, 3),
        "phys_ops_ed_mean": round(sum(r["phys_ops_ed"] for r in rows) / n, 1),
        "phys_ops_per_turn": round(
            sum(r["phys_ops_ed"] for r in rows) / max(1, sum(r["tour_ed"] for r in rows)), 2
        ),
    }


def _paired_diff_summary(
    rows_a: list[dict[str, Any]],
    rows_b: list[dict[str, Any]],
    field: str,
    scale: float = 1.0,
) -> dict[str, Any]:
    """Calcule la différence appariée CRN (A - B) avec IC95 par grappes d'assises."""
    idx_b = {(r["assise_key"], r["rep_id"]): r for r in rows_b}
    by_cl: dict[str, list[float]] = {}
    for ra in rows_a:
        rb = idx_b.get((ra["assise_key"], ra["rep_id"]))
        if rb is not None:
            diff = (float(ra[field]) - float(rb[field])) * scale
            by_cl.setdefault(ra["assise_key"], []).append(diff)
    if not by_cl:
        return {"n_pairs": 0}
    n_pairs = sum(len(v) for v in by_cl.values())
    if len(by_cl) >= 2:
        res = paired_diff_cluster_ci95(by_cl)
        return {
            "n_pairs": n_pairs,
            "n_clusters": len(by_cl),
            "mean_diff": round(float(res["mean_delta"]), 4),
            "ci95": [round(float(res["ci95_low"]), 4), round(float(res["ci95_high"]), 4)],
            "se": round(float(res["se_clustered"]), 4),
        }
    ci = _mean_ci95_cluster(by_cl)
    return {
        "n_pairs": n_pairs,
        "n_clusters": len(by_cl),
        "mean_diff": round(ci["mean"], 4),
        "ci95": [round(ci["ci_lo"], 4), round(ci["ci_hi"], 4)],
        "se": round(ci["half_width"] / 1.96, 4),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--reps", type=int, default=12)
    parser.add_argument("--b3-reps-v73", type=int, default=3)
    args = parser.parse_args()

    t_start = time.perf_counter()
    assises = enumerate_197_canonical_assises()
    reps = args.reps
    b3_reps = args.b3_reps_v73
    print(f"=== SONDES COMPARATIVES CRN v7.4 ({len(assises)} assises, reps={reps}, b3_v73={b3_reps}, workers={args.workers}) ===", flush=True)

    # ------------------------------------------------------------------
    # Build jobs for all 3 probes
    # ------------------------------------------------------------------
    # Probe 1: v7.3 bridge (seed 20261203)
    jobs_p1_b2 = [
        ("P1_V73_B2", RULES_PRESET_V7_3, "ASAP", False, "B2", a.peuples, 20261203, r)
        for a in assises
        for r in range(reps)
    ]
    # Extra B2 reps on N4-ERMI (rep 12..23) for 24-pair B3 vs B2 check
    ermi_assise = next(a for a in assises if f"N{len(a.peuples)}-{''.join(a.peuples)}" == "N4-ERMI")
    jobs_p1_ermi_b2 = [
        ("P1_V73_ERMI_B2", RULES_PRESET_V7_3, "ASAP", False, "B2", ermi_assise.peuples, 20261203, r)
        for r in range(reps, 24)
    ]
    jobs_p1_b3 = [
        ("P1_V73_B3", RULES_PRESET_V7_3, "ASAP", False, "B3", a.peuples, 20261203, r)
        for a in assises
        for r in range(b3_reps)
    ] + [
        ("P1_V73_ERMI_B3", RULES_PRESET_V7_3, "ASAP", False, "B3", ermi_assise.peuples, 20261203, r)
        for r in range(b3_reps, 24)
    ]

    # Probe 2: 2x2 factorial Sommeil (seed 20261204)
    # Arm 1: INTEGRAL + ASAP (all 197)
    jobs_p2_ia = [
        ("P2_INT_ASAP", RULES_PRESET_V7_4_INTEGRAL, "ASAP", False, "B2", a.peuples, 20261204, r)
        for a in assises
        for r in range(reps)
    ]
    # Arm 2: INTEGRAL + MAX_TREES (o>=1: 190 assises; o=0 identical to IA)
    jobs_p2_im = [
        ("P2_INT_MAX", RULES_PRESET_V7_4_INTEGRAL, "MAX_TREES", False, "B2", a.peuples, 20261204, r)
        for a in assises
        if sum(1 for p in a.peuples if p in PEUPLES_ONIRIQUES) >= 1
        for r in range(reps)
    ]
    # Arm 3: UNIFIED + ASAP (o==2: 130 assises; o<=1 identical to IA)
    jobs_p2_ua = [
        ("P2_UNI_ASAP", RULES_PRESET_V7_4_UNIFIED, "ASAP", False, "B2", a.peuples, 20261204, r)
        for a in assises
        if sum(1 for p in a.peuples if p in PEUPLES_ONIRIQUES) == 2
        for r in range(reps)
    ]
    # Arm 4: UNIFIED + MAX_TREES (o==2: 130 assises; o<=1 identical to IM)
    jobs_p2_um = [
        ("P2_UNI_MAX", RULES_PRESET_V7_4_UNIFIED, "MAX_TREES", False, "B2", a.peuples, 20261204, r)
        for a in assises
        if sum(1 for p in a.peuples if p in PEUPLES_ONIRIQUES) == 2
        for r in range(reps)
    ]

    # Probe 3: R7 Curupira A/B on the 64 assises containing R7 (seed 20261204)
    r7_assises = [
        a for a in assises
        if R7_TID in GameConfig(n_players=len(a.peuples), mode=4, peuples=a.peuples).lisiere_slots
    ]
    jobs_p3_int = [
        ("P3_R7_INT", RULES_PRESET_V7_4_INTEGRAL, "ASAP", True, "B2", a.peuples, 20261204, r)
        for a in r7_assises
        for r in range(reps)
    ]
    jobs_p3_uni = [
        ("P3_R7_UNI", RULES_PRESET_V7_4_UNIFIED, "ASAP", True, "B2", a.peuples, 20261204, r)
        for a in r7_assises
        for r in range(reps)
    ]

    all_jobs = (
        jobs_p1_b3
        + jobs_p1_b2
        + jobs_p1_ermi_b2
        + jobs_p2_ia
        + jobs_p2_im
        + jobs_p2_ua
        + jobs_p2_um
        + jobs_p3_int
        + jobs_p3_uni
    )
    print(f"Total simulations réelles à exécuter : {len(all_jobs)} (B3={len(jobs_p1_b3)}, B2={len(all_jobs)-len(jobs_p1_b3)})", flush=True)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    raw_jsonl = OUT_JSON.parent / "raw_rows.jsonl"
    by_tag: dict[str, list[dict[str, Any]]] = {}
    done = 0
    with raw_jsonl.open("w", encoding="utf-8") as fout, multiprocessing.Pool(args.workers) as pool:
        for row in pool.imap_unordered(_run_single_game, all_jobs, chunksize=8):
            by_tag.setdefault(row["tag"], []).append(row)
            fout.write(json.dumps(row, ensure_ascii=False) + "\n")
            done += 1
            if done % 1000 == 0 or done == len(all_jobs):
                fout.flush()
                dt = time.perf_counter() - t_start
                print(f"  [{done:5d}/{len(all_jobs)}] {dt:6.1f}s ({done/dt:5.2f} p/s)", flush=True)

    # Reconstruct full 197-assise arms for Probe 2 (exact identity on unchanged strata)
    ia_rows = by_tag["P2_INT_ASAP"]
    im_rows = by_tag["P2_INT_MAX"] + [r for r in ia_rows if r["o_cnt"] == 0]
    ua_rows = by_tag["P2_UNI_ASAP"] + [r for r in ia_rows if r["o_cnt"] <= 1]
    um_rows = by_tag["P2_UNI_MAX"] + [r for r in im_rows if r["o_cnt"] <= 1]
    assert len(ia_rows) == len(im_rows) == len(ua_rows) == len(um_rows) == 197 * reps

    # Probe 1 assembly
    p1_b2_rows = by_tag["P1_V73_B2"]
    p1_b3_rows = by_tag["P1_V73_B3"]
    p1_ermi_b2 = [r for r in p1_b2_rows if r["assise_key"] == "N4-ERMI"] + by_tag.get("P1_V73_ERMI_B2", [])
    p1_ermi_b3 = [r for r in p1_b3_rows if r["assise_key"] == "N4-ERMI"] + by_tag.get("P1_V73_ERMI_B3", [])

    def _strat_4j(rows: list[dict[str, Any]]) -> dict[str, Any]:
        r4 = [r for r in rows if r["n_players"] == 4]
        return {
            "4J_all": _summarize_rows(r4),
            "4J_sans_I": _summarize_rows([r for r in r4 if not r["has_I"]]),
            "4J_I_total": _summarize_rows([r for r in r4 if r["has_I"]]),
            "4J_I_sans_H": _summarize_rows([r for r in r4 if r["has_I"] and not r["has_H"]]),
            "4J_H_I": _summarize_rows([r for r in r4 if r["has_I"] and r["has_H"]]),
        }

    def _strat_arm(rows: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "global": _summarize_rows(rows),
            "by_n": {f"{n}J": _summarize_rows([r for r in rows if r["n_players"] == n]) for n in (3, 4, 5, 6)},
            "by_o": {f"o_{o}": _summarize_rows([r for r in rows if r["o_cnt"] == o]) for o in (0, 1, 2)},
            "4J_subfamilies": _strat_4j(rows),
        }

    # Probe 3 assembly (64 R7 assises: R7=True vs R7=False from Probe 2)
    p3_int_true = by_tag["P3_R7_INT"]
    p3_int_false = [r for r in ia_rows if r["has_R7"]]
    p3_uni_true = by_tag["P3_R7_UNI"]
    p3_uni_false = [r for r in ua_rows if r["has_R7"]]

    def _r7_block(rows_true: list[dict[str, Any]], rows_false: list[dict[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for label, pred in [
            ("all_64_r7", lambda r: True),
            ("15_E_sans_H", lambda r: not r["has_H"]),
            ("49_E_avec_H", lambda r: r["has_H"]),
        ]:
            rt = [r for r in rows_true if pred(r)]
            rf = [r for r in rows_false if pred(r)]
            out[label] = {
                "r7_false": _summarize_rows(rf),
                "r7_true": _summarize_rows(rt),
                "diff_survie_ed_pts": _paired_diff_summary(rt, rf, "ratio_ed", 100.0),
                "diff_survie_t8_pts": _paired_diff_summary(rt, rf, "ratio_t8", 100.0),
                "diff_sommeil_pts": _paired_diff_summary(rt, rf, "is_sommeil", 100.0),
                "diff_recall_rk1": _paired_diff_summary(rt, rf, "recall_reves_rk1", 1.0),
                "diff_r7_activations": _paired_diff_summary(rt, rf, "r7_activations", 1.0),
            }
        return out

    elapsed = time.perf_counter() - t_start
    payload: dict[str, Any] = {
        "generated_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_sec": round(elapsed, 2),
        "total_simulated_games": len(all_jobs),
        "reps_per_assise": reps,
        "b3_reps_v73": b3_reps,
        "probe_1_v73_bridge": {
            "seed": 20261203,
            "b2": _strat_arm(p1_b2_rows),
            "b3_global": _summarize_rows(p1_b3_rows),
            "diff_b3_minus_b2_ed_pts": _paired_diff_summary(p1_b3_rows, p1_b2_rows, "ratio_ed", 100.0),
            "diff_b3_minus_b2_t8_pts": _paired_diff_summary(p1_b3_rows, p1_b2_rows, "ratio_t8", 100.0),
            "n4_ermi_24pairs": {
                "b2": _summarize_rows(p1_ermi_b2),
                "b3": _summarize_rows(p1_ermi_b3),
                "diff_ed_pts": _paired_diff_summary(p1_ermi_b3, p1_ermi_b2, "ratio_ed", 100.0),
                "diff_t8_pts": _paired_diff_summary(p1_ermi_b3, p1_ermi_b2, "ratio_t8", 100.0),
            },
        },
        "probe_2_v74_factorial": {
            "seed": 20261204,
            "arms": {
                "INTEGRAL_ASAP": _strat_arm(ia_rows),
                "INTEGRAL_MAX_TREES": _strat_arm(im_rows),
                "UNIFIED_ASAP": _strat_arm(ua_rows),
                "UNIFIED_MAX_TREES": _strat_arm(um_rows),
            },
            "paired_contrasts": {
                "UNIFIED_ASAP_minus_INTEGRAL_ASAP_all": {
                    "survie_ed_pts": _paired_diff_summary(ua_rows, ia_rows, "ratio_ed", 100.0),
                    "survie_t8_pts": _paired_diff_summary(ua_rows, ia_rows, "ratio_t8", 100.0),
                    "sommeil_pts": _paired_diff_summary(ua_rows, ia_rows, "is_sommeil", 100.0),
                    "t8_pts": _paired_diff_summary(ua_rows, ia_rows, "is_t8", 100.0),
                    "eveil_pts": _paired_diff_summary(ua_rows, ia_rows, "is_eveil", 100.0),
                },
                "UNIFIED_ASAP_minus_INTEGRAL_ASAP_o2": {
                    "survie_ed_pts": _paired_diff_summary(
                        [r for r in ua_rows if r["o_cnt"] == 2],
                        [r for r in ia_rows if r["o_cnt"] == 2],
                        "ratio_ed",
                        100.0,
                    ),
                    "sommeil_pts": _paired_diff_summary(
                        [r for r in ua_rows if r["o_cnt"] == 2],
                        [r for r in ia_rows if r["o_cnt"] == 2],
                        "is_sommeil",
                        100.0,
                    ),
                },
                "INTEGRAL_MAX_minus_ASAP_all": {
                    "survie_ed_pts": _paired_diff_summary(im_rows, ia_rows, "ratio_ed", 100.0),
                    "sommeil_pts": _paired_diff_summary(im_rows, ia_rows, "is_sommeil", 100.0),
                    "wait_turns": _paired_diff_summary(im_rows, ia_rows, "sommeil_wait_turns", 1.0),
                },
                "UNIFIED_MAX_minus_ASAP_all": {
                    "survie_ed_pts": _paired_diff_summary(um_rows, ua_rows, "ratio_ed", 100.0),
                    "sommeil_pts": _paired_diff_summary(um_rows, ua_rows, "is_sommeil", 100.0),
                    "wait_turns": _paired_diff_summary(um_rows, ua_rows, "sommeil_wait_turns", 1.0),
                },
            },
        },
        "probe_3_r7_curupira": {
            "seed": 20261204,
            "n_r7_assises": len(r7_assises),
            "INTEGRAL_ASAP": _r7_block(p3_int_true, p3_int_false),
            "UNIFIED_ASAP": _r7_block(p3_uni_true, p3_uni_false),
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved JSON -> {OUT_JSON} ({elapsed:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
