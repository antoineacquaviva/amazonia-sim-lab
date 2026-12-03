"""Contre-expertise hors-échantillon B3 - B2 (v7.4) & Extraction des 5 replays éditoriaux ciblés (human_trace_1.0).

1. Contre-expertise hors-échantillon (`rep_id = 100..135`, 36 paires CRN/assise) sur les 3 plus forts
   écarts `B3 - B2` de la campagne principale `campagne_v7_4_double_horizon` :
   - `N4-HREI` (+13,6 pts sur n=6)
   - `N3-ERI`  (+11,1 pts sur n=6)
   - `N4-MRIO` (+10,6 pts sur n=6)
   Met à jour `data/probes_v7_4/sondes_comparatives_v7_4.json` avec la clé `probe_4_b3_countercheck_oos`.

2. Extraction des 5 replays éditoriaux ciblés (`docs/traces/traces_v7_4_ciblees_editorial.jsonl`, format `human_trace_1.0`) :
   - `v74_sommeil_o1` : victoire par Sommeil du Patron v7.4 à 1 Peuple onirique (2 Rêves inhalés au rang 1)
   - `v74_sommeil_o2` : victoire par Sommeil du Patron v7.4 à 2 Peuples oniriques (3 Rêves inhalés au rang 1)
   - `v74_patron_dismantle_rk1` : marche du Sommeil contrariée par un démontage du Patron au rang 1
   - `v74_stationnement_rk1` : cas réel de stationnement au rang 1 (`MAX_TREES`, `sommeil_rank1_waiting_turns >= 1`)
   - `v74_4j_h_i_essaim` : partie 4J + Humains + Insectes illustrant le nouveau pilotage de l'Essaim
"""

from __future__ import annotations

import json
import math
import multiprocessing
import statistics
import sys
import time
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import engine.effects  # noqa: F401
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b2
from bots.human_eval import HumanDecisionRecord, write_human_traces_jsonl
from campaigns.ockham_and_traces import RemarkableGameBookmark, _make_trace_capturer
from engine.state import (
    PROFIL_A_V7,
    RULES_PRESET_V7_4_UNIFIED,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

PROBES_JSON: Path = ROOT / "data" / "probes_v7_4" / "sondes_comparatives_v7_4.json"
RAW_ROWS_JSONL: Path = ROOT / "data" / "probes_v7_4" / "raw_rows.jsonl"
TARGETED_TRACES_OUT: Path = ROOT / "docs" / "traces" / "traces_v7_4_ciblees_editorial.jsonl"

OUTLIER_ASSISES: list[tuple[str, tuple[str, ...]]] = [
    ("N4-HREI", ("H", "R", "E", "I")),
    ("N3-ERI", ("E", "R", "I")),
    ("N4-MRIO", ("M", "R", "I", "O")),
]


def _run_oos_pair(args: tuple[str, tuple[str, ...], int]) -> dict[str, Any]:
    key, peuples, rep_id = args
    n_pl = len(peuples)
    cfg = GameConfig(
        n_players=n_pl,
        mode=4,
        peuples=peuples,
        coordonnateur_initial=rep_id % n_pl,
        max_revision_passes=3,
        exp_seed=20261204,
        rep_id=rep_id,
        reglette_profile=PROFIL_A_V7,
        rules_preset=RULES_PRESET_V7_4_UNIFIED,
        sommeil_closing_policy="ASAP",
        r7_choice_slide_or_alter=True,
        continue_after_early_victory=True,
    )
    trk2 = TelemetryTracker()
    st2 = GameState(cfg)
    r2 = play_game_b2(st2, k_max_passes=3, max_steps=2000, telemetry=trk2)
    ed2 = trk2.edited_horizon_or_final(r2)

    trk3 = TelemetryTracker()
    st3 = GameState(cfg)
    r3 = play_game_b3(
        st3,
        k_max_passes=3,
        max_steps=2000,
        telemetry=trk3,
        n_determinizations=2,
        max_determinizations=4,
        max_candidates=4,
        horizon_turns=1,
    )
    ed3 = trk3.edited_horizon_or_final(r3)

    return {
        "assise_key": key,
        "rep_id": rep_id,
        "b2_ed": float(ed2.ratio_arbres) * 100.0,
        "b3_ed": float(ed3.ratio_arbres) * 100.0,
        "diff_ed": (float(ed3.ratio_arbres) - float(ed2.ratio_arbres)) * 100.0,
        "b2_t8": float(r2.ratio_arbres) * 100.0,
        "b3_t8": float(r3.ratio_arbres) * 100.0,
        "diff_t8": (float(r3.ratio_arbres) - float(r2.ratio_arbres)) * 100.0,
    }


def _extract_targeted_replays() -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in RAW_ROWS_JSONL.read_text(encoding="utf-8").splitlines() if line.strip()]
    # For o<=1, P2_INT_ASAP is identical to UNIFIED_ASAP
    uni_asap = [r for r in rows if r["tag"] == "P2_UNI_ASAP"] + [
        r for r in rows if r["tag"] == "P2_INT_ASAP" and r["o_cnt"] <= 1
    ]
    uni_max = [r for r in rows if r["tag"] == "P2_UNI_MAX"] + [
        r for r in rows if r["tag"] == "P2_INT_MAX" and r["o_cnt"] <= 1
    ]

    picks: list[tuple[str, dict[str, Any], str, str]] = []

    # 1. Sommeil v7.4 at o=1 (2 Dreams inhaled at rank 1)
    c1 = [r for r in uni_asap if r["o_cnt"] == 1 and r["is_sommeil"] and r["recall_reves_rk1"] >= 2]
    c1.sort(key=lambda r: (r["tour_ed"], -r["ratio_ed"]))
    if c1:
        picks.append(("v74_sommeil_o1", c1[0], "ASAP", "Victoire Sommeil v7.4 à 1 Peuple onirique (2 Rêves inhalés au rang 1)"))

    # 2. Sommeil v7.4 at o=2 (3 Dreams inhaled at rank 1)
    c2 = [r for r in uni_asap if r["o_cnt"] == 2 and r["is_sommeil"] and r["recall_reves_rk1"] >= 3]
    c2.sort(key=lambda r: (r["tour_ed"], -r["ratio_ed"]))
    if c2:
        picks.append(("v74_sommeil_o2", c2[0], "ASAP", "Victoire Sommeil v7.4 à 2 Peuples oniriques (3 Rêves inhalés au rang 1)"))

    # 3. Dream march thwarted by Patron dismantling a Dream at rank 1
    c3 = [r for r in uni_asap if r["patron_dism_rk1"] >= 1 and r["recall_reves_rk1"] >= 1 and not r["is_sommeil"]]
    c3.sort(key=lambda r: (-r["patron_dism_rk1"], -r["patron_dism_reves"]))
    if c3:
        picks.append(("v74_patron_dismantle_rk1", c3[0], "ASAP", "Marche du Sommeil contrariée par démontage du Patron au rang 1"))

    # 4. Real parking at rank 1 under MAX_TREES
    c4 = [r for r in uni_max if r["sommeil_wait_turns"] >= 1]
    c4.sort(key=lambda r: (-r["sommeil_wait_turns"], -r["recall_reves_rk1"]))
    if c4:
        picks.append(("v74_stationnement_rk1", c4[0], "MAX_TREES", "Stationnement au rang 1 en politique MAX_TREES"))

    # 5. 4J + Humains + Insectes illustrating optimized Essaim piloting
    c5 = [r for r in uni_asap if r["n_players"] == 4 and r["has_H"] and r["has_I"] and r["parade_insectes"] >= 2]
    c5.sort(key=lambda r: (-r["parade_insectes"], -r["ratio_ed"]))
    if c5:
        picks.append(("v74_4j_h_i_essaim", c5[0], "ASAP", "Table 4J+H+I illustrant le nouveau pilotage Essaim (parades Insectes, faible BUG%)"))

    all_records: list[HumanDecisionRecord] = []
    meta_out: list[dict[str, Any]] = []
    for idx, (cat, row, policy, note) in enumerate(picks, start=1):
        peuples = tuple(row["peuples"])
        n_pl = len(peuples)
        cfg = GameConfig(
            n_players=n_pl,
            mode=4,
            peuples=peuples,
            coordonnateur_initial=int(row["rep_id"]) % n_pl,
            max_revision_passes=3,
            exp_seed=20261204,
            rep_id=int(row["rep_id"]),
            reglette_profile=PROFIL_A_V7,
            rules_preset=RULES_PRESET_V7_4_UNIFIED,
            sommeil_closing_policy=policy,
            r7_choice_slide_or_alter=False,
            continue_after_early_victory=False,
        )
        bm = RemarkableGameBookmark(
            category=cat,
            metric_value=float(row["ratio_ed"]),
            bot="B2",
            variant_id=f"V7_4_UNIFIED_{policy}",
            n_players=n_pl,
            mode=4,
            peuples=peuples,
            chassis_id=0,
            tile_profiles=(),
            exp_seed=20261204,
            rep_id=int(row["rep_id"]),
            coordonnateur_initial=int(row["rep_id"]) % n_pl,
            max_revision_passes=3,
            cause_fin=str(row["cause_ed"]),
            tour_fin=int(row["tour_ed"]),
            ratio_arbres=float(row["ratio_ed"]),
            score_arbres=int(row["score_ed"]),
            note=note,
            reglette_profile=PROFIL_A_V7,
        )
        game_id = f"v74_editorial_{idx:02d}_{cat}_{row['assise_key']}_rep{row['rep_id']}"
        game_records: list[HumanDecisionRecord] = []
        capturer = _make_trace_capturer(bm, game_id, game_records, 200)
        st = GameState(cfg)
        res = play_game_b2(st, on_decision=capturer)
        all_records.extend(game_records)
        meta_out.append({
            "game_id": game_id,
            "category": cat,
            "assise_key": row["assise_key"],
            "rep_id": row["rep_id"],
            "policy": policy,
            "cause_fin": res.cause_fin,
            "tour_fin": res.tour_fin,
            "ratio_arbres_pct": round(res.ratio_arbres * 100.0, 2),
            "recall_reves_rk1": row["recall_reves_rk1"],
            "patron_dism_rk1": row["patron_dism_rk1"],
            "sommeil_wait_turns": row["sommeil_wait_turns"],
            "parade_insectes": row["parade_insectes"],
            "decisions_logged": len(game_records),
            "note": note,
        })

    TARGETED_TRACES_OUT.parent.mkdir(parents=True, exist_ok=True)
    write_human_traces_jsonl(TARGETED_TRACES_OUT, all_records)
    return meta_out


def main() -> None:
    t0 = time.perf_counter()
    print("=== 1. Extraction des 5 replays éditoriaux ciblés (human_trace_1.0) ===", flush=True)
    replays_meta = _extract_targeted_replays()
    for m in replays_meta:
        print(f"  {m['category']:25s} | {m['assise_key']:10s} rep={m['rep_id']:2d} | {m['cause_fin']} T{m['tour_fin']} ({m['ratio_arbres_pct']}%) | {m['decisions_logged']} déc.", flush=True)

    print("\n=== 2. Contre-expertise hors-échantillon B3 - B2 (3 assises x 36 paires = 216 parties) ===", flush=True)
    jobs = [(k, p, rep) for k, p in OUTLIER_ASSISES for rep in range(100, 136)]
    with multiprocessing.Pool(8) as pool:
        rows = pool.map(_run_oos_pair, jobs)

    oos_summary: dict[str, Any] = {}
    for k, _ in OUTLIER_ASSISES:
        sub = [r for r in rows if r["assise_key"] == k]
        diffs_ed = [r["diff_ed"] for r in sub]
        diffs_t8 = [r["diff_t8"] for r in sub]
        mu_ed = statistics.mean(diffs_ed)
        se_ed = statistics.stdev(diffs_ed) / math.sqrt(len(diffs_ed))
        mu_t8 = statistics.mean(diffs_t8)
        se_t8 = statistics.stdev(diffs_t8) / math.sqrt(len(diffs_t8))
        oos_summary[k] = {
            "n_pairs": len(sub),
            "b2_ed_pct": round(statistics.mean(r["b2_ed"] for r in sub), 2),
            "b3_ed_pct": round(statistics.mean(r["b3_ed"] for r in sub), 2),
            "diff_ed_pts": round(mu_ed, 2),
            "ci95_ed": [round(mu_ed - 1.96 * se_ed, 2), round(mu_ed + 1.96 * se_ed, 2)],
            "b2_t8_pct": round(statistics.mean(r["b2_t8"] for r in sub), 2),
            "b3_t8_pct": round(statistics.mean(r["b3_t8"] for r in sub), 2),
            "diff_t8_pts": round(mu_t8, 2),
            "ci95_t8": [round(mu_t8 - 1.96 * se_t8, 2), round(mu_t8 + 1.96 * se_t8, 2)],
        }
        print(f"  {k:10s}: B2={oos_summary[k]['b2_ed_pct']}% vs B3={oos_summary[k]['b3_ed_pct']}% -> diff_ed={mu_ed:+.2f} {oos_summary[k]['ci95_ed']} | diff_t8={mu_t8:+.2f} {oos_summary[k]['ci95_t8']}", flush=True)

    payload = json.loads(PROBES_JSON.read_text(encoding="utf-8"))
    payload["probe_4_b3_countercheck_oos"] = {
        "rep_range": "100..135",
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "assises": oos_summary,
    }
    payload["targeted_editorial_replays"] = replays_meta
    PROBES_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Done in {time.perf_counter() - t0:.1f}s -> updated {PROBES_JSON} & {TARGETED_TRACES_OUT}", flush=True)


if __name__ == "__main__":
    main()
