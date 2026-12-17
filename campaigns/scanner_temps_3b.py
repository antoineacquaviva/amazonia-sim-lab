"""Scanner statistique hybride Temps 3B : 71 profils individuels + 85 face-a-face 2x2 sur fond ETALON_DUAL15."""

from __future__ import annotations

import argparse
import json
import math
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

# Quantiles t_{0.975, df} exacts pour IC95 par grappes (paires chirales).
_T_CRIT_975: dict[int, float] = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
    15: 2.131,
    20: 2.086,
    30: 2.042,
    40: 2.021,
    60: 2.000,
    63: 1.9983,
    100: 1.984,
    196: 1.9721,
}


def _t_crit_975(df: int) -> float:
    if df <= 0:
        return 1.96
    if df in _T_CRIT_975:
        return _T_CRIT_975[df]
    keys = sorted(_T_CRIT_975.keys())
    if df > keys[-1]:
        return 1.96
    lo = max(k for k in keys if k < df)
    hi = min(k for k in keys if k > df)
    frac = (df - lo) / float(hi - lo)
    return _T_CRIT_975[lo] * (1.0 - frac) + _T_CRIT_975[hi] * frac


def _frontier_presence_pairs(
    candidates: dict[str, Any],
) -> tuple[dict[str, list[int]], dict[str, list[int]]]:
    """Pour chaque frontiere (1..15), liste les assises et paires chirales de presence."""
    assise_pairs_by_tid: dict[str, set[int]] = defaultdict(set)
    pair_n: dict[int, int] = {}
    for a in ALL_394_ORIENTED_ASSISES:
        pair_n[a.pair_id] = a.n_players
        cfg = CoreConfig(n_players=a.n_players, peuples=a.peuples)
        for tid in cfg.frontier_slots:
            assise_pairs_by_tid[tid].add(a.pair_id)

    full_pairs: dict[str, list[int]] = {}
    fast_pairs: dict[str, list[int]] = {}
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
        pids = sorted(assise_pairs_by_tid[t0] & assise_pairs_by_tid[t1])
        full_pairs[fid] = pids

        buckets: dict[int, list[int]] = defaultdict(list)
        for pid in pids:
            buckets[pair_n[pid]].append(pid)
        picked: list[int] = []
        idx_by_n = {nf: 0 for nf in (3, 4, 5, 6)}
        while len(picked) < min(8, len(pids)):
            prog = False
            for nf in (3, 4, 5, 6):
                blist = buckets.get(nf, [])
                cur = idx_by_n[nf]
                if cur < len(blist):
                    picked.append(blist[cur])
                    idx_by_n[nf] = cur + 1
                    prog = True
                    if len(picked) >= min(8, len(pids)):
                        break
            if not prog:
                break
        fast_pairs[fid] = sorted(picked)
    return full_pairs, fast_pairs


# AUDIT [PERF-01 | PERFORMANCE | MAJEUR] : chaque paire est jouée dans ses deux orientations, qui donnent la
# même partie au bit près : la moitié du tir est redondante. Piste : ne jouer que l'orientation DIRECT (x2
# immédiat) et garder un échantillon miroir de 5 % comme test de symétrie.
def _assises_for_pairs(pair_ids: list[int]) -> list[int]:
    pset = set(pair_ids)
    return [i for i, a in enumerate(ALL_394_ORIENTED_ASSISES) if a.pair_id in pset]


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
    arm_id, overrides_tup, a_indices, reps, difficulty, bot_kind, watch_tids, check_inv = task
    if overrides_tup:
        cat = build_candidate_catalog(dict(overrides_tup))
    else:
        # AUDIT [STAT-09 | STATISTIQUE | MAJEUR] : fond étalon uniforme : muet pour les méta-profils (G11:A,
        # R9:A, R2:A n'ont que des étalons à copier, aucun de leurs choix n'y change le score). Les écarts entre
        # profils d'une même tuile corrèlent à 0,87 avec un écosystème complet, et le meilleur profil change sur
        # 9 tuiles sur 30. Piste : ajouter un volet sur catalogues complets tirés au hasard.
        cat = build_catalog("ETALON", dual_gardiens=True)

    rows: list[dict[str, Any]] = []
    for a_idx in a_indices:
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        hor = is_horaire_assise(peuples)
        slot_by_tid = {
            tid: sl
            for sl, tid in enumerate(CoreConfig(n_players=n, peuples=peuples).frontier_slots)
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
            go = play_game(
                st,
                ag,
                # AUDIT [TEST-06 | TEST | MINEUR] : une partie sur 48 est auditée, et aucun duel. Piste :
                # auditer au moins l'état final de chaque partie, comme le Référentiel, et compter les
                # violations dans le digest.
                check_invariants=(check_inv and rep_l == 0 and a_idx == a_indices[0]),
            )
            m = st.metrics
            # AUDIT [STAT-01 | STATISTIQUE | CRITIQUE] : score lu au Tour 7 d'une partie prolongée après la
            # victoire : le gain d'un Éveil ou d'un Sommeil anticipé disparaît. G12:C vaut +2,7 pt en jeu réel
            # et +0,3 ici ; M4:B +2,5 contre 0,0 ; G11:C 0,0 contre -1,5. Pauses et gestes incluent aussi ces
            # tours fantômes. Piste : score principal = ed_snapshot["ratio_arbres"] s'il existe, T7 en colonne
            # secondaire.
            score_pct = 100.0 * go.ratio_arbres
            # AUDIT [STAT-07 | STATISTIQUE | MINEUR] : seule la moyenne des pauses est gardée. Sur 96 catalogues
            # complets elle reste sous 5 par tour (3,5 à 4,4), mais à 6 joueurs le 95e centile vaut 6,0 et le
            # maximum 7,6. Piste : publier moyenne, 95e centile et valeur par format.
            bga_pt = float(m.bga_pauses) / float(max(1, go.tour_fin))
            ops = float(m.phys_ops)

            cause = m.ed_snapshot["cause_fin"] if m.ed_snapshot is not None else go.cause_fin
            ev_hit = 1 if cause in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL) else 0
            som_hit = 1 if cause in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL) else 0

            watch_stats: dict[str, tuple[int, int, int]] = {}
            for tid, sl in slot_by_tid.items():
                built = 1 if m.tile_built_by_id.get(tid, 0) > 0 else 0
                acts = int(m.tile_acts_by_id.get(tid, 0))
                rooted = 1 if st.slot_status[sl] == STATUS_REPOUSSE else 0
                watch_stats[tid] = (built, acts, rooted)

            rows.append(
                {
                    "a_idx": a_idx,
                    "pair_id": assise.pair_id,
                    "hor": hor,
                    "rep_l": rep_l,
                    "score_pct": score_pct,
                    "bga_pt": bga_pt,
                    "ops": ops,
                    "ev": ev_hit,
                    "som": som_hit,
                    "watch": watch_stats,
                }
            )
    return arm_id, rows


def _cluster_ci95(pair_diffs: list[float]) -> tuple[float, float, float]:
    m = len(pair_diffs)
    if m == 0:
        return 0.0, 0.0, 0.0
    mu = sum(pair_diffs) / float(m)
    if m == 1:
        return mu, mu, mu
    var = sum((x - mu) ** 2 for x in pair_diffs) / float(m - 1)
    se = math.sqrt(var / float(m))
    half = _t_crit_975(m - 1) * se
    return mu, mu - half, mu + half


# AUDIT [FACT-07 | DUPLICATION | MINEUR] : définition différente de referentiel.py (n // 5 contre ceil(0,20 n)).
# Piste : module statistique commun.
def _cvar20(scores: list[float]) -> float:
    if not scores:
        return 0.0
    s_sorted = sorted(scores)
    k = max(1, len(s_sorted) // 5)
    return sum(s_sorted[:k]) / float(k)


def _chiral_diff(rows: list[dict[str, Any]]) -> float:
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
    return (sum(diffs) / float(len(diffs))) if diffs else 0.0


def _summarize_solo(
    tid: str,
    rows: list[dict[str, Any]],
    s00_cache: dict[tuple[int, int], dict[str, Any]],
) -> tuple[dict[str, Any], dict[tuple[int, int], float]]:
    scores = [float(r["score_pct"]) for r in rows]
    n_g = max(1, len(rows))
    solo_pct = sum(scores) / float(n_g)
    cvar20_pct = _cvar20(scores)

    by_pair_deltas: dict[int, list[float]] = defaultdict(list)
    by_pair_bga: dict[int, list[float]] = defaultdict(list)
    by_pair_ops: dict[int, list[float]] = defaultdict(list)
    s10_scores: dict[tuple[int, int], float] = {}

    built_cnt = acts_cnt = rooted_cnt = ev_cnt = som_cnt = 0
    for r in rows:
        key = (int(r["a_idx"]), int(r["rep_l"]))
        base = s00_cache[key]
        sc = float(r["score_pct"])
        s10_scores[key] = sc
        pid = int(r["pair_id"])
        by_pair_deltas[pid].append(sc - float(base["score_pct"]))
        by_pair_bga[pid].append(float(r["bga_pt"]) - float(base["bga_pt"]))
        by_pair_ops[pid].append(float(r["ops"]) - float(base["ops"]))
        ev_cnt += int(r["ev"])
        som_cnt += int(r["som"])
        w = r["watch"].get(tid)
        if w is not None:
            built_cnt += int(w[0])
            acts_cnt += int(w[1])
            rooted_cnt += int(w[2])

    pair_means = [sum(v) / float(len(v)) for v in by_pair_deltas.values()]
    d_mu, d_lo, d_hi = _cluster_ci95(pair_means)
    bga_means = [sum(v) / float(len(v)) for v in by_pair_bga.values()]
    ops_means = [sum(v) / float(len(v)) for v in by_pair_ops.values()]

    metrics = {
        "delta_vs_etalon_pct": round(d_mu, 2),
        "ci95": [round(d_lo, 2), round(d_hi, 2)],
        "solo_pct": round(solo_pct, 2),
        "cvar20_pct": round(cvar20_pct, 2),
        "built_rate": round(100.0 * built_cnt / float(n_g), 1),
        "acts_per_game": round(acts_cnt / float(n_g), 2),
        "rooted_rate": round(100.0 * rooted_cnt / float(n_g), 1),
        "eveil_pct": round(100.0 * ev_cnt / float(n_g), 1),
        "sommeil_pct": round(100.0 * som_cnt / float(n_g), 1),
        "delta_bga_pt": round(sum(bga_means) / float(max(1, len(bga_means))), 3),
        "delta_ops": round(sum(ops_means) / float(max(1, len(ops_means))), 2),
        "chiral_diff_pt": round(_chiral_diff(rows), 3),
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
) -> dict[str, Any]:
    n_g = max(1, len(rows))
    by_pair_both: dict[int, list[float]] = defaultdict(list)
    by_pair_syn: dict[int, list[float]] = defaultdict(list)
    by_pair_bga: dict[int, list[float]] = defaultdict(list)
    ev_cnt = som_cnt = 0
    scores: list[float] = []

    for r in rows:
        key = (int(r["a_idx"]), int(r["rep_l"]))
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

    b_mu, b_lo, b_hi = _cluster_ci95(
        [sum(v) / float(len(v)) for v in by_pair_both.values()]
    )
    s_mu, s_lo, s_hi = _cluster_ci95(
        [sum(v) / float(len(v)) for v in by_pair_syn.values()]
    )
    bga_means = [sum(v) / float(len(v)) for v in by_pair_bga.values()]
    return {
        "delta_both_pct": round(b_mu, 2),
        "both_ci95": [round(b_lo, 2), round(b_hi, 2)],
        "synergy_2x2_pct": round(s_mu, 2),
        "ci95": [round(s_lo, 2), round(s_hi, 2)],
        "both_pct": round(sum(scores) / float(n_g), 2),
        "eveil_pct": round(100.0 * ev_cnt / float(n_g), 1),
        "sommeil_pct": round(100.0 * som_cnt / float(n_g), 1),
        "delta_bga_pt": round(sum(bga_means) / float(max(1, len(bga_means))), 3),
        "chiral_diff_pt": round(_chiral_diff(rows), 3),
        "games": len(rows),
    }


def _chunk_list(items: list[int], chunk_size: int) -> list[tuple[int, ...]]:
    return [
        tuple(items[i : i + chunk_size]) for i in range(0, len(items), chunk_size)
    ]


def _render_report_md(payload: dict[str, Any]) -> str:
    b = payload["baseline_etalon_dual15"]
    profiles = payload["profiles"]
    frontiers = payload["frontiers"]
    lines: list[str] = [
        "# Rapport Scanner Temps 3B — 71 Profils V9 & 85 Face-à-face 2×2",
        "",
        f"- Généré : `{payload['generated_at']}` · Mode : `{'FAST' if payload['fast_mode'] else 'COMPLET'}`",
        f"- Protocole : `seed={payload['exp_seed']}`, `reps={payload['reps']}`, `difficulty={payload['difficulty']}`, `bot={payload['bot']}`",
        f"- Durée d'exécution : `{payload['elapsed_s']} s` (`workers={payload['workers']}`)",
        f"- Baseline `ETALON_DUAL15` : `{b['mean_pct']} %` · `CVaR20={b['cvar20_pct']} %` · `BGA/t={b['bga_pt']}` · `ops={b['ops']}` · `Éveil={b['eveil_pct']} %` · `Sommeil={b['sommeil_pct']} %` · `symétrie={b['chiral_diff_pt']} pt`",
        "",
        "## Volet 1 — 71 profils individuels (classés par Delta vs Étalon)",
        "",
        "| Profil | Δ Étalon | IC95 | CVaR20 | Bâti | Act/p | Repousse | Éveil | Sommeil | Δ BGA/t | Meilleur binôme | Synergie | Sym. |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    ordered = sorted(
        profiles.items(),
        key=lambda kv: kv[1]["delta_vs_etalon_pct"],
        reverse=True,
    )
    for k, m in ordered:
        syn_val = m["synergy_2x2_pct"]
        syn_txt = f"{syn_val:+.2f} %" if syn_val is not None else "-"
        lines.append(
            f"| `{k}` | {m['delta_vs_etalon_pct']:+.2f} % | [{m['ci95'][0]:+.2f}, {m['ci95'][1]:+.2f}] | "
            f"{m['cvar20_pct']:.2f} % | {m['built_rate']:.1f} % | {m['acts_per_game']:.2f} | "
            f"{m['rooted_rate']:.1f} % | {m['eveil_pct']:.1f} % | {m['sommeil_pct']:.1f} % | "
            f"{m['delta_bga_pt']:+.3f} | `{m['best_partner_profile'] or '-'}` | "
            f"{syn_txt} | {m['chiral_diff_pt']:.3f} |"
        )
    lines.extend(["", "## Volet 2 — Synthèse des 85 face-à-face par frontière", ""])
    for fid in sorted(frontiers.keys(), key=lambda x: int(x)):
        fm = frontiers[fid]
        lines.append(f"### Frontière {fid} (`{fm['t0']}` × `{fm['t1']}`)")
        for cell_k, cm in fm["cells"].items():
            p0, p1 = cell_k.split("|")
            lines.append(
                f"- `{fm['t0']}:{p0}` + `{fm['t1']}:{p1}` : "
                f"Δ duo `{cm['delta_both_pct']:+.2f} %` · synergie `{cm['synergy_2x2_pct']:+.2f} %` "
                f"`[{cm['ci95'][0]:+.2f}, {cm['ci95'][1]:+.2f}]` · sym `{cm['chiral_diff_pt']:.3f}`"
            )
    lines.append("")
    return "\n".join(lines)


def _build_digest_json(payload: dict[str, Any]) -> dict[str, Any]:
    prof_compact = {
        k: {
            "d": m["delta_vs_etalon_pct"],
            "ci": m["ci95"],
            "b": m["built_rate"],
            "a": m["acts_per_game"],
            "r": m["rooted_rate"],
            "ev": m["eveil_pct"],
            "so": m["sommeil_pct"],
            "bga": m["delta_bga_pt"],
            "ops": m["delta_ops"],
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
                "ci": cm["ci95"],
            }
    return {
        "schema_version": "9.3b-digest",
        "generated_at": payload["generated_at"],
        "fast_mode": payload["fast_mode"],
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
) -> dict[str, Any]:
    t_start = time.perf_counter()
    candidates = load_candidates_v9()
    full_pairs, fast_pairs = _frontier_presence_pairs(candidates)
    frontier_pairs_map = fast_pairs if fast else full_pairs

    frontier_by_tid: dict[str, str] = {}
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        for tid in fr["tile_ids"]:
            frontier_by_tid[str(tid)] = fid

    if fast:
        needed_pairs = sorted({pid for pids in frontier_pairs_map.values() for pid in pids})
        base_assises = _assises_for_pairs(needed_pairs)
        chunk_sz = 16
    else:
        base_assises = list(range(len(ALL_394_ORIENTED_ASSISES)))
        chunk_sz = 16

    tasks: list[tuple[Any, ...]] = []
    for ch in _chunk_list(base_assises, chunk_sz):
        tasks.append(("S00", (), ch, reps, difficulty, bot_kind, (), True))

    tile_assises: dict[str, list[int]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        fid = frontier_by_tid[tid]
        a_list = _assises_for_pairs(frontier_pairs_map[fid])
        tile_assises[tid] = a_list
        for prof in tile["profiles"]:
            pid = str(prof["profile_id"])
            arm_key = f"S10|{tid}:{pid}"
            for ch in _chunk_list(a_list, chunk_sz):
                tasks.append(
                    (arm_key, ((tid, pid),), ch, reps, difficulty, bot_kind, (tid,), True)
                )

    # AUDIT [STAT-02 | STATISTIQUE | MAJEUR] : les 85 duels de même frontière portent environ 1 % de la variance
    # d'interaction (écart-type 0,22 pt, contre 1,68 entre frontières voisines). Aucune des synergies confirmées
    # (G10:A x G11:A +2,7 ; G12:A x M5:B +1,9 ; G12:A x R10:A +1,5) n'y figure. Piste : remplacer ce volet par
    # des catalogues complets et une régression profils + paires.
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
        a_list = _assises_for_pairs(frontier_pairs_map[fid])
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
                            False,
                        )
                    )

    grouped_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    if workers <= 1:
        for t in tasks:
            arm_id, res = _run_chunk(t)
            grouped_rows[arm_id].extend(res)
    else:
        with multiprocessing.Pool(processes=workers) as pool:
            # AUDIT [PERF-08 | PERFORMANCE | MINEUR] : sous PyPy, chaque processus met environ 3 000 parties à
            # chauffer : le gain se perd sur les tirs courts. Plateau mesuré avec PyPy 7.3.15 : 1,15 à 1,35 fois
            # CPython 3.13 seulement. Piste : peu de processus longs, un seul Pool pour toute la campagne,
            # --fast sous CPython.
            for arm_id, res in pool.imap_unordered(_run_chunk, tasks, chunksize=1):
                grouped_rows[arm_id].extend(res)

    s00_rows = grouped_rows["S00"]
    s00_cache: dict[tuple[int, int], dict[str, Any]] = {
        (int(r["a_idx"]), int(r["rep_l"])): r for r in s00_rows
    }
    s00_scores = [float(r["score_pct"]) for r in s00_rows]
    n00 = max(1, len(s00_rows))
    baseline_summary = {
        "mean_pct": round(sum(s00_scores) / float(n00), 2),
        "cvar20_pct": round(_cvar20(s00_scores), 2),
        "bga_pt": round(sum(float(r["bga_pt"]) for r in s00_rows) / float(n00), 3),
        "ops": round(sum(float(r["ops"]) for r in s00_rows) / float(n00), 2),
        "eveil_pct": round(100.0 * sum(int(r["ev"]) for r in s00_rows) / float(n00), 1),
        "sommeil_pct": round(100.0 * sum(int(r["som"]) for r in s00_rows) / float(n00), 1),
        "chiral_diff_pt": round(_chiral_diff(s00_rows), 3),
        "games": len(s00_rows),
    }

    profiles_out: dict[str, dict[str, Any]] = {}
    s10_caches: dict[str, dict[tuple[int, int], float]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pid = str(prof["profile_id"])
            key_short = f"{tid}:{pid}"
            rows = grouped_rows[f"S10|{key_short}"]
            p_metrics, s10_map = _summarize_solo(tid, rows, s00_cache)
            profiles_out[key_short] = p_metrics
            s10_caches[key_short] = s10_map

    frontiers_out: dict[str, dict[str, Any]] = {}
    duels_by_profile: dict[str, list[tuple[str, float]]] = defaultdict(list)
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
                cm = _summarize_duel(rows_11, s00_cache, s10_caches[k0], s10_caches[k1])
                cells[f"{p0}|{p1}"] = cm
                syn_v = float(cm["synergy_2x2_pct"])
                duels_by_profile[k0].append((k1, syn_v))
                duels_by_profile[k1].append((k0, syn_v))
                duel_count += 1
        frontiers_out[fid] = {
            "t0": t0,
            "t1": t1,
            "p0_ids": p0_ids,
            "p1_ids": p1_ids,
            "cells": cells,
        }

    for k, m in profiles_out.items():
        partners = duels_by_profile.get(k, [])
        if partners:
            # AUDIT [STAT-03 | STATISTIQUE | MAJEUR] : « meilleur binôme » = maximum de 2 à 3 estimations
            # bruitées : biais de sélection systématique, sans intervalle de confiance ni correction pour 156
            # comparaisons. Piste : rétrécir vers 0 (Bayes empirique) et n'afficher que les binômes dont l'IC95
            # corrigé exclut 0.
            best_p, best_s = max(partners, key=lambda it: (it[1], it[0]))
            m["best_partner_profile"] = best_p
            m["synergy_2x2_pct"] = round(best_s, 2)

    elapsed_s = round(time.perf_counter() - t_start, 2)
    payload: dict[str, Any] = {
        "schema_version": "9.3b",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fast_mode": fast,
        "exp_seed": EXP_SEED_SCANNER_3B,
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
    }

    report_md = _render_report_md(payload)
    digest_obj = _build_digest_json(payload)
    digest_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    if len(digest_txt.encode("utf-8")) >= 32768:
        raise RuntimeError(
            f"Digest trop volumineux : {len(digest_txt.encode('utf-8'))} octets >= 32768"
        )

    if fast:
        out_dir = ROOT / ".tmp_runs" / "scanner_fast"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "studio_metrics_v9.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (out_dir / "rapport_scanner_temps_3b.md").write_text(
            report_md, encoding="utf-8", newline="\n"
        )
        (out_dir / "digest_scanner_temps_3b.json").write_text(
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
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build_studio_v9.py")],
                check=True,
                cwd=str(ROOT),
            )

    print(
        f"[scanner_temps_3b] OK | fast={fast} | profils={len(profiles_out)}/71 | "
        f"duels={duel_count}/85 | baseline={baseline_summary['mean_pct']:.2f}% | "
        f"digest={len(digest_txt.encode('utf-8'))} o | {elapsed_s:.2f}s"
    )
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scanner statistique hybride Temps 3B (71 profils + 85 face-a-face)."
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
        # AUDIT [STAT-04 | STATISTIQUE | MAJEUR] : 3 répétitions : IC95 médian de ± 0,74 pt et écart détectable
        # de 1,05 pt, alors que 47 profils sur 71 sont à moins de 0,6 pt de l'étalon. Piste : 10 répétitions,
        # pour le coût de 5 une fois les miroirs retirés (PERF-01).
        default=3,
        help="Repetitions par assise orientee (defaut: 3).",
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
        help="Mode fumee Sandbox (8 paires chirales = 16 tables, reps=1, sortie .tmp_runs/scanner_fast/).",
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
