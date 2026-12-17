"""Scanner statistique hybride Passe 3ter : 74 profils individuels + 92 face-a-face 2x2 sur fond ETALON_DUAL15."""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import subprocess
import sys
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bots import make_agent
from campaigns.stats import (
    benjamini_hochberg,
    cluster_ci95,
    cluster_stats,
    compute_engine_bots_sha256,
    cvar20,
    empirical_bayes_shrink,
    percentile,
    t_crit_975,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    STATUS_REPOUSSE,
    CoreConfig,
    CoreState,
    build_candidate_catalog,
    build_catalog,
    is_horaire_assise,
    load_candidates_v9,
    play_game,
)

ROOT: Path = Path(__file__).resolve().parent.parent
EXP_SEED_SCANNER_3B: int = 20261216


def _frontier_presence_pairs(
    candidates: dict[str, Any],
) -> tuple[dict[str, list[int]], dict[str, list[int]], list[int], list[int]]:
    """Liste les paires chirales de presence (1..15), le jeu fast stratifie 16 tables et 8 miroirs."""
    assise_pairs_by_tid: dict[str, set[int]] = defaultdict(set)
    pair_frontiers: dict[int, set[str]] = defaultdict(set)
    pair_n: dict[int, int] = {}
    fid_by_tid: dict[str, str] = {}
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        for tid in fr["tile_ids"]:
            fid_by_tid[str(tid)] = fid

    for a in ALL_394_ORIENTED_ASSISES:
        if a.orientation != "DIRECT":
            continue
        pair_n[a.pair_id] = a.n_players
        cfg = CoreConfig(n_players=a.n_players, peuples=a.peuples)
        for tid in cfg.frontier_slots:
            assise_pairs_by_tid[tid].add(a.pair_id)
            pair_frontiers[a.pair_id].add(fid_by_tid[tid])

    full_pairs: dict[str, list[int]] = {}
    all_fids: list[str] = []
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        all_fids.append(fid)
        t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
        full_pairs[fid] = sorted(assise_pairs_by_tid[t0] & assise_pairs_by_tid[t1])

    # Selection deterministe de 16 paires (4 par format 3..6J) couvrant chaque frontiere >= 3 fois.
    cov_count: dict[str, int] = {fid: 0 for fid in all_fids}
    fast_16: list[int] = []
    used_pids: set[int] = set()
    for round_idx in range(4):
        for nf in (3, 4, 5, 6):
            cands = [
                pid for pid, np_v in pair_n.items() if np_v == nf and pid not in used_pids
            ]
            best_pid = max(
                cands,
                key=lambda pid: (
                    sum(1 for f in pair_frontiers[pid] if cov_count[f] < 3),
                    sum(1.0 / (1.0 + cov_count[f]) for f in pair_frontiers[pid]),
                    -pid,
                ),
            )
            fast_16.append(best_pid)
            used_pids.add(best_pid)
            for f in pair_frontiers[best_pid]:
                cov_count[f] += 1
        if round_idx == 3:
            break

    fast_16.sort()
    fast_set = set(fast_16)
    fast_pairs = {
        fid: [pid for pid in pids if pid in fast_set] for fid, pids in full_pairs.items()
    }
    mir_fast_8: list[int] = []
    for nf in (3, 4, 5, 6):
        mir_fast_8.extend([pid for pid in fast_16 if pair_n[pid] == nf][:2])
    mir_fast_8.sort()
    return full_pairs, fast_pairs, fast_16, mir_fast_8


def _assises_for_pairs(
    pair_ids: list[int], *, orientation: str = "DIRECT"
) -> list[int]:
    pset = set(pair_ids)
    return [
        i
        for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
        if a.pair_id in pset and a.orientation == orientation
    ]


def _run_chunk(
    task: tuple[
        str,
        tuple[tuple[str, str], ...],
        tuple[int, ...],
        int,
        str,
        str,
        tuple[str, ...],
        bool,
    ],
) -> tuple[str, list[dict[str, Any]]]:
    (
        arm_id,
        overrides_tup,
        a_indices,
        reps,
        difficulty,
        bot_kind,
        watch_tids,
        check_inv,
    ) = task
    if overrides_tup:
        cat = build_candidate_catalog(dict(overrides_tup))
    else:
        cat = build_catalog("ETALON", dual_gardiens=True)

    rows: list[dict[str, Any]] = []
    for a_idx in a_indices:
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        hor = is_horaire_assise(peuples)
        slot_by_tid = {
            tid: sl
            for sl, tid in enumerate(
                CoreConfig(n_players=n, peuples=peuples).frontier_slots
            )
            if tid in watch_tids
        }
        for rep_l in range(reps):
            cfg = CoreConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_SCANNER_3B,
                rep_id=assise.pair_id * 100 + rep_l,
                difficulty=difficulty,
                etalon=True,
                continue_after_early_victory=True,
                custom_catalog=cat,
            )
            st = CoreState(cfg)
            ag = make_agent(bot_kind)
            inv_viol = 0
            try:
                go = play_game(st, ag, check_invariants=check_inv)
            except AssertionError:
                inv_viol += 1
                raise
            errs = st.audit_invariants()
            if errs:
                inv_viol += len(errs)
                raise AssertionError(f"Invariant viole ({arm_id}): {errs}")

            m = st.metrics
            score_t7_pct = 100.0 * go.ratio_arbres
            snap = m.ed_snapshot
            if snap is not None:
                score_pct = 100.0 * float(snap["ratio_arbres"])
                ed_tfin = int(snap["tour_fin"])
                ops = float(snap["phys_ops"])
                bga_pt = float(snap["bga_pauses"]) / float(max(1, ed_tfin))
                cause = str(snap["cause_fin"])
                built_map = snap["tile_built_by_id"]
                build_t_map = snap["tile_first_build_turn_by_id"]
                acts_map = snap["tile_acts_by_id"]
                mat_acts_map = snap["tile_material_acts_by_id"]
                mat_mask_map = snap["tile_material_turn_mask_by_id"]
                sl_status = snap["slot_status"]
            else:
                score_pct = score_t7_pct
                ed_tfin = go.tour_fin
                ops = float(m.phys_ops)
                bga_pt = float(m.bga_pauses) / float(max(1, ed_tfin))
                cause = go.cause_fin
                built_map = m.tile_built_by_id
                build_t_map = m.tile_first_build_turn_by_id
                acts_map = m.tile_acts_by_id
                mat_acts_map = m.tile_material_acts_by_id
                mat_mask_map = m.tile_material_turn_mask_by_id
                sl_status = st.slot_status

            ev_hit = 1 if cause in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL) else 0
            som_hit = (
                1 if cause in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL) else 0
            )
            turn_mask_cap = (1 << ed_tfin) - 1

            watch_stats: dict[str, tuple[int, int, int, int, int, int]] = {}
            for tid, sl in slot_by_tid.items():
                built = 1 if int(built_map.get(tid, 0)) > 0 else 0
                bt = int(build_t_map.get(tid, 0)) if built else 0
                acts = int(acts_map.get(tid, 0))
                mat_acts = int(mat_acts_map.get(tid, 0))
                mat_turns = (int(mat_mask_map.get(tid, 0)) & turn_mask_cap).bit_count()
                rooted = 1 if sl_status[sl] == STATUS_REPOUSSE else 0
                watch_stats[tid] = (built, bt, acts, mat_acts, mat_turns, rooted)

            rows.append(
                {
                    "a_idx": a_idx,
                    "pair_id": assise.pair_id,
                    "n": n,
                    "hor": hor,
                    "rep_l": rep_l,
                    "score_pct": score_pct,
                    "score_t7_pct": score_t7_pct,
                    "ed_tfin": ed_tfin,
                    "bga_pt": bga_pt,
                    "ops": ops,
                    "ev": ev_hit,
                    "som": som_hit,
                    "inv_viol": inv_viol,
                    "watch": watch_stats,
                }
            )
    return arm_id, rows


def _chiral_diff(
    rows: list[dict[str, Any]], mirror_rows: list[dict[str, Any]] | None = None
) -> float:
    if mirror_rows:
        d_by_key = {
            (int(r["pair_id"]), int(r["rep_l"])): float(r["score_pct"]) for r in rows
        }
        m_by_key = {
            (int(r["pair_id"]), int(r["rep_l"])): float(r["score_pct"])
            for r in mirror_rows
        }
        diffs = [
            abs(d_by_key[k] - m_by_key[k])
            for k in sorted(set(d_by_key).intersection(m_by_key))
        ]
        return max(diffs) if diffs else 0.0
    by_pair_hor: dict[int, list[float]] = defaultdict(list)
    by_pair_mir: dict[int, list[float]] = defaultdict(list)
    for r in rows:
        pid = int(r["pair_id"])
        sc = float(r["score_pct"])
        if r["hor"]:
            by_pair_hor[pid].append(sc)
        else:
            by_pair_mir[pid].append(sc)
    diffs = [
        abs(
            (sum(by_pair_hor[pid]) / float(len(by_pair_hor[pid])))
            - (sum(by_pair_mir[pid]) / float(len(by_pair_mir[pid])))
        )
        for pid in sorted(by_pair_hor.keys())
        if pid in by_pair_mir
    ]
    return max(diffs) if diffs else 0.0


def _summarize_solo(
    tid: str,
    rows: list[dict[str, Any]],
    s00_cache: dict[tuple[int, int], dict[str, Any]],
) -> tuple[dict[str, Any], dict[tuple[int, int], float]]:
    scores = [float(r["score_pct"]) for r in rows]
    n_g = max(1, len(rows))
    solo_pct = sum(scores) / float(n_g)
    cvar20_pct = cvar20(scores)

    by_pair_deltas: dict[int, list[float]] = defaultdict(list)
    by_pair_t7: dict[int, list[float]] = defaultdict(list)
    by_pair_bga: dict[int, list[float]] = defaultdict(list)
    by_pair_ops: dict[int, list[float]] = defaultdict(list)
    s10_scores: dict[tuple[int, int], float] = {}
    bga_6j: list[float] = []

    built_cnt = build_t_sum = acts_cnt = mat_acts_cnt = mat_turns_cnt = rooted_cnt = (
        ev_cnt
    ) = som_cnt = 0
    for r in rows:
        key = (int(r["pair_id"]), int(r["rep_l"]))
        base = s00_cache[key]
        sc = float(r["score_pct"])
        sc_t7 = float(r["score_t7_pct"])
        s10_scores[key] = sc
        pid = int(r["pair_id"])
        by_pair_deltas[pid].append(sc - float(base["score_pct"]))
        by_pair_t7[pid].append(sc_t7 - float(base["score_t7_pct"]))
        by_pair_bga[pid].append(float(r["bga_pt"]) - float(base["bga_pt"]))
        by_pair_ops[pid].append(float(r["ops"]) - float(base["ops"]))
        if int(r["n"]) == 6:
            bga_6j.append(float(r["bga_pt"]))
        ev_cnt += int(r["ev"])
        som_cnt += int(r["som"])
        w = r["watch"].get(tid)
        if w is not None:
            b_flag, bt, acts, m_acts, m_turns, rooted = w
            built_cnt += int(b_flag)
            build_t_sum += int(bt)
            acts_cnt += int(acts)
            mat_acts_cnt += int(m_acts)
            mat_turns_cnt += int(m_turns)
            rooted_cnt += int(rooted)

    pair_means = [sum(v) / float(len(v)) for v in by_pair_deltas.values()]
    d_mu, d_se, d_lo, d_hi, p_raw = cluster_stats(pair_means)
    t7_means = [sum(v) / float(len(v)) for v in by_pair_t7.values()]
    d_t7 = sum(t7_means) / float(max(1, len(t7_means)))
    bga_means = [sum(v) / float(len(v)) for v in by_pair_bga.values()]
    ops_means = [sum(v) / float(len(v)) for v in by_pair_ops.values()]

    metrics: dict[str, Any] = {
        "delta_vs_etalon_pct": round(d_mu, 2),
        "ci95": [round(d_lo, 2), round(d_hi, 2)],
        "se_pct": round(d_se, 3),
        "p_raw": round(p_raw, 6),
        "p_bh": 1.0,
        "delta_t7_pct": round(d_t7, 2),
        "solo_pct": round(solo_pct, 2),
        "cvar20_pct": round(cvar20_pct, 2),
        "built_rate": round(100.0 * built_cnt / float(n_g), 1),
        "mean_build_turn": (
            round(build_t_sum / float(built_cnt), 2) if built_cnt > 0 else None
        ),
        "acts_per_game": round(acts_cnt / float(n_g), 2),
        "material_acts_per_game": round(mat_acts_cnt / float(n_g), 2),
        "material_turns_per_game": round(mat_turns_cnt / float(n_g), 2),
        "rooted_rate": round(100.0 * rooted_cnt / float(n_g), 1),
        "eveil_pct": round(100.0 * ev_cnt / float(n_g), 1),
        "sommeil_pct": round(100.0 * som_cnt / float(n_g), 1),
        "delta_bga_pt": round(sum(bga_means) / float(max(1, len(bga_means))), 3),
        "bga_6j_p95": round(percentile(bga_6j, 95.0), 3) if bga_6j else None,
        "delta_ops": round(sum(ops_means) / float(max(1, len(ops_means))), 2),
        "chiral_diff_pt": 0.0,
        "best_partner_profile": None,
        "synergy_2x2_pct": None,
        "games": len(rows),
    }
    return metrics, s10_scores


def _summarize_duel(
    rows: list[dict[str, Any]],
    s00_cache: dict[tuple[int, int], dict[str, Any]],
    s10_scores: dict[tuple[int, int], float],
    s01_scores: dict[tuple[int, int], float],
) -> tuple[dict[str, Any], float, int]:
    n_g = max(1, len(rows))
    by_pair_both: dict[int, list[float]] = defaultdict(list)
    by_pair_syn: dict[int, list[float]] = defaultdict(list)
    by_pair_bga: dict[int, list[float]] = defaultdict(list)
    ev_cnt = som_cnt = 0
    scores: list[float] = []

    for r in rows:
        key = (int(r["pair_id"]), int(r["rep_l"]))
        base = s00_cache[key]
        sc11 = float(r["score_pct"])
        sc00 = float(base["score_pct"])
        sc10 = s10_scores[key]
        sc01 = s01_scores[key]
        pid = int(r["pair_id"])
        by_pair_both[pid].append(sc11 - sc00)
        by_pair_syn[pid].append((sc11 - sc00) - (sc10 - sc00) - (sc01 - sc00))
        by_pair_bga[pid].append(float(r["bga_pt"]) - float(base["bga_pt"]))
        scores.append(sc11)
        ev_cnt += int(r["ev"])
        som_cnt += int(r["som"])

    b_mu, _, b_lo, b_hi = cluster_ci95(
        [sum(v) / float(len(v)) for v in by_pair_both.values()]
    )
    s_mu, s_se, s_lo, s_hi = cluster_ci95(
        [sum(v) / float(len(v)) for v in by_pair_syn.values()]
    )
    bga_means = [sum(v) / float(len(v)) for v in by_pair_bga.values()]
    cell = {
        "delta_both_pct": round(b_mu, 2),
        "both_ci95": [round(b_lo, 2), round(b_hi, 2)],
        "synergy_2x2_raw_pct": round(s_mu, 2),
        "synergy_2x2_pct": round(s_mu, 2),
        "ci95": [round(s_lo, 2), round(s_hi, 2)],
        "eb_ci95": [round(s_lo, 2), round(s_hi, 2)],
        "both_pct": round(sum(scores) / float(n_g), 2),
        "eveil_pct": round(100.0 * ev_cnt / float(n_g), 1),
        "sommeil_pct": round(100.0 * som_cnt / float(n_g), 1),
        "delta_bga_pt": round(sum(bga_means) / float(max(1, len(bga_means))), 3),
        "chiral_diff_pt": 0.0,
        "games": len(rows),
    }
    return cell, s_se, len(by_pair_syn)


def _chunk_list(items: list[int], chunk_size: int) -> list[tuple[int, ...]]:
    ordered = sorted(
        items, key=lambda idx: (-ALL_394_ORIENTED_ASSISES[idx].n_players, idx)
    )
    return [
        tuple(ordered[i : i + chunk_size]) for i in range(0, len(ordered), chunk_size)
    ]


def _render_report_md(payload: dict[str, Any]) -> str:
    b = payload["baseline_etalon_dual15"]
    profiles = payload["profiles"]
    frontiers = payload["frontiers"]
    lines: list[str] = [
        "# Rapport Scanner Passe 3ter — 74 Profils V9 & 92 Face-a-face 2×2",
        "",
        f"- Généré : `{payload['generated_at']}` · Mode : `{'FAST' if payload['fast_mode'] else 'COMPLET'}`",
        f"- Protocole : `seed={payload['exp_seed']}`, `reps={payload['reps']}`, `difficulty={payload['difficulty']}`, `bot={payload['bot']}`",
        f"- SHA moteur/bots : `{payload['engine_bots_sha256'][:16]}…` · Violations d'invariants : `{payload['invariant_violations']}` · Symétrie chirale max : `{payload['chiral_check_max_diff']:.4f} pt`",
        f"- Durée d'exécution : `{payload['elapsed_s']} s` (`workers={payload['workers']}`)",
        f"- Baseline `ETALON_DUAL15` : `{b['mean_pct']} %` (IC95 `{b['ci95']}`) · `CVaR20={b['cvar20_pct']} %` · `BGA/t={b['bga_pt']}` (`6J p95={b['bga_6j_p95']}`) · `ops={b['ops']}`",
        "",
        "## Volet 1 — 74 profils individuels (score ED principal, classés par Δ Étalon)",
        "",
        "| Profil | Δ ED | IC95 | p_BH | Δ T7 | Bâti (T) | Effets réels/p | Repousse | Éveil | Sommeil | Δ BGA/t | 6J p95 | Meilleur binôme | Syn. EB |",
        "|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    ordered = sorted(
        profiles.items(),
        key=lambda kv: kv[1]["delta_vs_etalon_pct"],
        reverse=True,
    )
    for k, m in ordered:
        syn_val = m["synergy_2x2_pct"]
        syn_txt = f"{syn_val:+.2f} %" if syn_val is not None else "-"
        bt_txt = (
            f"{m['built_rate']:.1f}% (T{m['mean_build_turn']:.1f})"
            if m["mean_build_turn"] is not None
            else f"{m['built_rate']:.1f}%"
        )
        bga6_txt = f"{m['bga_6j_p95']:.2f}" if m["bga_6j_p95"] is not None else "-"
        lines.append(
            f"| `{k}` | {m['delta_vs_etalon_pct']:+.2f} % | [{m['ci95'][0]:+.2f}, {m['ci95'][1]:+.2f}] | "
            f"{m['p_bh']:.3f} | {m['delta_t7_pct']:+.2f} % | {bt_txt} | {m['material_acts_per_game']:.2f} | "
            f"{m['rooted_rate']:.1f} % | {m['eveil_pct']:.1f} % | {m['sommeil_pct']:.1f} % | "
            f"{m['delta_bga_pt']:+.3f} | {bga6_txt} | `{m['best_partner_profile'] or '-'}` | {syn_txt} |"
        )
    lines.extend(["", "## Synthèse des 92 face-à-face par frontière (Bayes empirique)", ""])
    for fid in sorted(frontiers.keys(), key=lambda x: int(x)):
        fm = frontiers[fid]
        lines.append(f"### Frontière {fid} (`{fm['t0']}` × `{fm['t1']}`)")
        for cell_k, cm in fm["cells"].items():
            p0, p1 = cell_k.split("|")
            lines.append(
                f"- `{fm['t0']}:{p0}` + `{fm['t1']}:{p1}` : "
                f"Δ duo `{cm['delta_both_pct']:+.2f} %` · syn EB `{cm['synergy_2x2_pct']:+.2f} %` "
                f"`[{cm['eb_ci95'][0]:+.2f}, {cm['eb_ci95'][1]:+.2f}]` (brut `{cm['synergy_2x2_raw_pct']:+.2f} %`)"
            )
    lines.append("")
    return "\n".join(lines)


def _build_digest_json(payload: dict[str, Any]) -> dict[str, Any]:
    prof_compact = {
        k: {
            "d": m["delta_vs_etalon_pct"],
            "ci": m["ci95"],
            "pbh": m["p_bh"],
            "dt7": m["delta_t7_pct"],
            "b": m["built_rate"],
            "tb": m["mean_build_turn"],
            "ma": m["material_acts_per_game"],
            "r": m["rooted_rate"],
            "ev": m["eveil_pct"],
            "so": m["sommeil_pct"],
            "bga": m["delta_bga_pt"],
            "bga6": m["bga_6j_p95"],
            "bp": m["best_partner_profile"],
            "syn": m["synergy_2x2_pct"],
        }
        for k, m in payload["profiles"].items()
    }
    duels_compact: dict[str, dict[str, Any]] = {}
    for fid, fm in payload["frontiers"].items():
        for ck, cm in fm["cells"].items():
            p0, p1 = ck.split("|")
            duels_compact[f"{fm['t0']}:{p0}+{fm['t1']}:{p1}"] = {
                "f": int(fid),
                "d": cm["delta_both_pct"],
                "syn": cm["synergy_2x2_pct"],
                "ci": cm["eb_ci95"],
            }
    return {
        "schema_version": "9.3ter-digest",
        "generated_at": payload["generated_at"],
        "fast_mode": payload["fast_mode"],
        "engine_bots_sha256": payload["engine_bots_sha256"],
        "invariant_violations": payload["invariant_violations"],
        "chiral_check_max_diff": payload["chiral_check_max_diff"],
        "protocol": {
            "exp_seed": payload["exp_seed"],
            "reps": payload["reps"],
            "difficulty": payload["difficulty"],
            "bot": payload["bot"],
            "baseline": "ETALON_DUAL15",
        },
        "baseline": payload["baseline_etalon_dual15"],
        "counts": {
            "profiles": len(prof_compact),
            "duels": len(duels_compact),
        },
        "profiles": prof_compact,
        "duels": duels_compact,
    }


def run_scanner(
    *,
    workers: int,
    reps: int,
    difficulty: str,
    bot_kind: str,
    fast: bool,
    update_studio: bool,
    pool: Any = None,
    write_outputs: bool = True,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    candidates = load_candidates_v9()
    full_pairs, fast_pairs, fast_16_pids, mir_fast_8_pids = _frontier_presence_pairs(
        candidates
    )
    frontier_pairs_map = fast_pairs if fast else full_pairs

    frontier_by_tid: dict[str, str] = {}
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        for tid in fr["tile_ids"]:
            frontier_by_tid[str(tid)] = fid

    if fast:
        base_pids = fast_16_pids
        mir_pids = mir_fast_8_pids
    else:
        base_pids = sorted(
            {a.pair_id for a in ALL_394_ORIENTED_ASSISES if a.orientation == "DIRECT"}
        )
        mir_pids = [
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
        ]
    base_assises = _assises_for_pairs(base_pids, orientation="DIRECT")
    mir_assises = _assises_for_pairs(mir_pids, orientation="MIROIR")
    chunk_sz = 16

    tasks: list[tuple[Any, ...]] = []
    for ch in _chunk_list(base_assises, chunk_sz):
        tasks.append(("S00", (), ch, reps, difficulty, bot_kind, (), True))
    for ch in _chunk_list(mir_assises, chunk_sz):
        tasks.append(("S00_MIRROR", (), ch, reps, difficulty, bot_kind, (), True))

    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        fid = frontier_by_tid[tid]
        a_list = _assises_for_pairs(frontier_pairs_map[fid], orientation="DIRECT")
        for prof in tile["profiles"]:
            pid = str(prof["profile_id"])
            arm_key = f"S10|{tid}:{pid}"
            for ch in _chunk_list(a_list, chunk_sz):
                tasks.append(
                    (arm_key, ((tid, pid),), ch, reps, difficulty, bot_kind, (tid,), True)
                )

    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
        a_list = _assises_for_pairs(frontier_pairs_map[fid], orientation="DIRECT")
        t0_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t0)
        t1_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t1)
        for p0_obj in t0_obj["profiles"]:
            p0 = str(p0_obj["profile_id"])
            for p1_obj in t1_obj["profiles"]:
                p1 = str(p1_obj["profile_id"])
                arm_key = f"S11|{fid}|{t0}:{p0}|{t1}:{p1}"
                for ch in _chunk_list(a_list, chunk_sz):
                    tasks.append(
                        (
                            arm_key,
                            ((t0, p0), (t1, p1)),
                            ch,
                            reps,
                            difficulty,
                            bot_kind,
                            (),
                            True,
                        )
                    )

    grouped_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    if workers <= 1 and pool is None:
        for t in tasks:
            arm_id, res = _run_chunk(t)
            grouped_rows[arm_id].extend(res)
    elif pool is not None:
        for arm_id, res in pool.imap_unordered(_run_chunk, tasks, chunksize=1):
            grouped_rows[arm_id].extend(res)
    else:
        with multiprocessing.Pool(processes=workers) as own_pool:
            for arm_id, res in own_pool.imap_unordered(_run_chunk, tasks, chunksize=1):
                grouped_rows[arm_id].extend(res)

    invariant_violations = sum(
        int(r["inv_viol"]) for rows_l in grouped_rows.values() for r in rows_l
    )

    s00_rows = grouped_rows["S00"]
    s00_mir_rows = grouped_rows.get("S00_MIRROR", [])
    chiral_check_max_diff = round(
        _chiral_diff(s00_rows, mirror_rows=s00_mir_rows), 4
    )
    s00_cache: dict[tuple[int, int], dict[str, Any]] = {
        (int(r["pair_id"]), int(r["rep_l"])): r for r in s00_rows
    }
    s00_by_pair: dict[int, list[float]] = defaultdict(list)
    for r in s00_rows:
        s00_by_pair[int(r["pair_id"])].append(float(r["score_pct"]))
    s00_pair_means = {
        pid: sum(v) / float(len(v)) for pid, v in sorted(s00_by_pair.items())
    }
    b00_mu, b00_se, b00_lo, b00_hi = cluster_ci95(list(s00_pair_means.values()))
    s00_scores = [float(r["score_pct"]) for r in s00_rows]
    s00_6j_bga = [float(r["bga_pt"]) for r in s00_rows if int(r["n"]) == 6]
    n00 = max(1, len(s00_rows))
    baseline_summary = {
        "mean_pct": round(b00_mu, 2),
        "se_197": round(b00_se, 2),
        "ci95": [round(b00_lo, 2), round(b00_hi, 2)],
        "cvar20_pct": round(cvar20(s00_scores), 2),
        "bga_pt": round(sum(float(r["bga_pt"]) for r in s00_rows) / float(n00), 3),
        "bga_6j_p95": round(percentile(s00_6j_bga, 95.0), 3) if s00_6j_bga else None,
        "ops": round(sum(float(r["ops"]) for r in s00_rows) / float(n00), 2),
        "eveil_pct": round(100.0 * sum(int(r["ev"]) for r in s00_rows) / float(n00), 1),
        "sommeil_pct": round(
            100.0 * sum(int(r["som"]) for r in s00_rows) / float(n00), 1
        ),
        "chiral_diff_pt": chiral_check_max_diff,
        "games": len(s00_rows) + len(s00_mir_rows),
    }

    profiles_out: dict[str, dict[str, Any]] = {}
    s10_caches: dict[str, dict[tuple[int, int], float]] = {}
    ordered_prof_keys: list[str] = []
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pid = str(prof["profile_id"])
            key_short = f"{tid}:{pid}"
            rows = grouped_rows[f"S10|{key_short}"]
            p_metrics, s10_map = _summarize_solo(tid, rows, s00_cache)
            profiles_out[key_short] = p_metrics
            s10_caches[key_short] = s10_map
            ordered_prof_keys.append(key_short)

    p_bhs = benjamini_hochberg(
        [float(profiles_out[k]["p_raw"]) for k in ordered_prof_keys]
    )
    for k, qv in zip(ordered_prof_keys, p_bhs):
        profiles_out[k]["p_bh"] = round(qv, 4)

    frontiers_out: dict[str, dict[str, Any]] = {}
    duel_records: list[tuple[str, str, str, str, dict[str, Any], float, int]] = []
    duel_count = 0
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
        t0_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t0)
        t1_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t1)
        p0_ids = [str(p["profile_id"]) for p in t0_obj["profiles"]]
        p1_ids = [str(p["profile_id"]) for p in t1_obj["profiles"]]
        cells: dict[str, dict[str, Any]] = {}
        for p0 in p0_ids:
            k0 = f"{t0}:{p0}"
            for p1 in p1_ids:
                k1 = f"{t1}:{p1}"
                rows_11 = grouped_rows[f"S11|{fid}|{k0}|{k1}"]
                cm, s_se, n_cl = _summarize_duel(
                    rows_11, s00_cache, s10_caches[k0], s10_caches[k1]
                )
                cells[f"{p0}|{p1}"] = cm
                duel_records.append((fid, k0, k1, f"{p0}|{p1}", cm, s_se, n_cl))
                duel_count += 1
        frontiers_out[fid] = {
            "t0": t0,
            "t1": t1,
            "p0_ids": p0_ids,
            "p1_ids": p1_ids,
            "cells": cells,
        }

    raw_syns = [float(cm["synergy_2x2_raw_pct"]) for _, _, _, _, cm, _, _ in duel_records]
    syn_vars = [s_se * s_se for _, _, _, _, _, s_se, _ in duel_records]
    eb_shrunk = empirical_bayes_shrink(raw_syns, syn_vars)
    duels_by_profile: dict[str, list[tuple[str, float, bool]]] = defaultdict(list)
    for (fid, k0, k1, _, cm, s_se, n_cl), shr_mu in zip(duel_records, eb_shrunk):
        raw_v = float(cm["synergy_2x2_raw_pct"])
        if abs(raw_v) > 1e-12:
            w = max(0.0, min(1.0, shr_mu / raw_v))
        else:
            w = 0.0
        post_se = s_se * (w**0.5)
        half = t_crit_975(max(1, n_cl - 1)) * post_se
        shr_lo = shr_mu - half
        shr_hi = shr_mu + half
        cm["synergy_2x2_pct"] = round(shr_mu, 2)
        cm["eb_ci95"] = [round(shr_lo, 2), round(shr_hi, 2)]
        is_sig = shr_lo > 0.0 or shr_hi < 0.0
        duels_by_profile[k0].append((k1, shr_mu, is_sig))
        duels_by_profile[k1].append((k0, shr_mu, is_sig))

    for k, m in profiles_out.items():
        partners = duels_by_profile.get(k, [])
        if partners:
            best_p, best_s, best_sig = max(
                partners, key=lambda it: (it[1], 1 if it[2] else 0, it[0])
            )
            m["best_partner_profile"] = best_p
            m["synergy_2x2_pct"] = round(best_s, 2)
            m["synergy_significant"] = bool(best_sig)

    elapsed_s = round(time.perf_counter() - t_start, 2)
    payload: dict[str, Any] = {
        "schema_version": "9.3ter",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fast_mode": fast,
        "exp_seed": EXP_SEED_SCANNER_3B,
        "engine_bots_sha256": compute_engine_bots_sha256(),
        "invariant_violations": invariant_violations,
        "chiral_check_max_diff": chiral_check_max_diff,
        "reps": reps,
        "difficulty": difficulty,
        "bot": bot_kind,
        "workers": workers,
        "elapsed_s": elapsed_s,
        "baseline_etalon_dual15": baseline_summary,
        "profiles_count": len(profiles_out),
        "duels_count": duel_count,
        "profiles": profiles_out,
        "frontiers": frontiers_out,
        "_s00_pair_means": s00_pair_means,
    }

    if write_outputs:
        serialize_payload = {k: v for k, v in payload.items() if k != "_s00_pair_means"}
        report_md = _render_report_md(serialize_payload)
        digest_obj = _build_digest_json(serialize_payload)
        digest_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
        if len(digest_txt.encode("utf-8")) >= 32768:
            raise RuntimeError(
                f"Digest trop volumineux : {len(digest_txt.encode('utf-8'))} octets >= 32768"
            )

        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "studio_metrics_v9.json").write_text(
                json.dumps(serialize_payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            (out_dir / "rapport_scanner_temps_3b.md").write_text(
                report_md, encoding="utf-8", newline="\n"
            )
            (out_dir / "digest_scanner_temps_3b.json").write_text(
                digest_txt + "\n", encoding="utf-8", newline="\n"
            )
        elif fast:
            f_dir = ROOT / ".tmp_runs" / "scanner_fast"
            f_dir.mkdir(parents=True, exist_ok=True)
            (f_dir / "studio_metrics_v9.json").write_text(
                json.dumps(serialize_payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            (f_dir / "rapport_scanner_temps_3b.md").write_text(
                report_md, encoding="utf-8", newline="\n"
            )
            (f_dir / "digest_scanner_temps_3b.json").write_text(
                digest_txt + "\n", encoding="utf-8", newline="\n"
            )
        else:
            rep_p = ROOT / "data" / "rapports" / "rapport_scanner_temps_3b.md"
            dig_p = ROOT / "data" / "digests_executifs" / "digest_scanner_temps_3b.json"
            rep_p.parent.mkdir(parents=True, exist_ok=True)
            dig_p.parent.mkdir(parents=True, exist_ok=True)
            rep_p.write_text(report_md, encoding="utf-8", newline="\n")
            dig_p.write_text(digest_txt + "\n", encoding="utf-8", newline="\n")
            if update_studio:
                met_p = ROOT / "data" / "studio_metrics_v9.json"
                met_p.write_text(
                    json.dumps(serialize_payload, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                    newline="\n",
                )
                subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "build_studio_v9.py")],
                    check=True,
                    cwd=str(ROOT),
                )

    print(
        f"[scanner_temps_3b] OK | fast={fast} | profils={len(profiles_out)}/74 | "
        f"duels={duel_count}/92 | baseline={baseline_summary['mean_pct']:.2f}% | "
        f"chiral={chiral_check_max_diff:.4f} | {elapsed_s:.2f}s"
    )
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scanner statistique hybride Passe 3ter (74 profils + 92 face-a-face)."
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=max(1, os.cpu_count() or 1),
        help="Nombre de workers multiprocessing (defaut: nproc).",
    )
    parser.add_argument(
        "--reps",
        type=int,
        default=8,
        help="Repetitions par assise DIRECT (defaut: 8).",
    )
    parser.add_argument(
        "--difficulty",
        type=str,
        default="NORMAL",
        help="Niveau de difficulte (defaut: NORMAL).",
    )
    parser.add_argument(
        "--bot",
        type=str,
        default="B2_BONNE_MUET",
        help="Profil d'agent simule (defaut: B2_BONNE_MUET).",
    )
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Mode fumee Sandbox (16 tables DIRECT + 8 miroirs, reps=1, sortie .tmp_runs/scanner_fast/).",
    )
    parser.add_argument(
        "--update-studio",
        action="store_true",
        help="Ecrit data/studio_metrics_v9.json et recompile docs/data/studio_bundle_v9.js (hors --fast).",
    )
    args = parser.parse_args()
    reps = 1 if args.fast else max(1, int(args.reps))
    run_scanner(
        workers=max(1, int(args.workers)),
        reps=reps,
        difficulty=str(args.difficulty),
        bot_kind=str(args.bot),
        fast=bool(args.fast),
        update_studio=bool(args.update_studio),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
