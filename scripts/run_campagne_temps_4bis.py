"""Campagne complète Temps 4bis (`9.5a_candidat` + 4 sondes comparatives, 5 Volets).

Usage :
  uv run python scripts/run_campagne_temps_4bis.py --quick --workers 4
  pypy3 scripts/run_campagne_temps_4bis.py --full --workers 8
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import sys
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bots import make_agent
from campaigns.stats import (
    cluster_ci95,
    cluster_stats,
    compute_engine_bots_sha256,
    cvar20,
    percentile,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CATALOG_95A_MAP,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    PROBE_F2_VERSOS_GRADUES,
    PROBE_M1_ENGAGEMENT_FIN_E2,
    PROBE_M2_ARBRES_SEULS_F1,
    PROBE_P0_RAYON_22223,
    RULESET_94C_SCELLE,
    RULESET_95A_CANDIDAT,
    STATUS_REPOUSSE,
    SYNERGY_META,
    CoreConfig,
    CoreState,
    OrientedAssise,
    build_95a_catalog,
    build_candidate_catalog,
    play_game,
)

EXP_SEED_VERIF: int = 20261218
PEUPLE_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
DIFFICULTIES_4: tuple[str, ...] = ("DECOUVERTE", "NORMAL", "TENDU", "EXPERT")
ALL_30_TILES: tuple[str, ...] = tuple(CATALOG_95A_MAP.keys())

VOLET2_ARMS: tuple[str, ...] = (
    "B0_HASARD",
    "B1_MYOPE",
    "B1_5_OCCASIONNEL",
    "B2_BONNE_MUET",
    "B3_EXCELLENTE_MUET",
    "B4_EXCELLENTE_OUVERT",
    "C1_SILO_AVEUGLE",
    "C2_SILO_PRIVE",
    "C4_ATTENTIF_OUVERT",
    "S1_FORET_PURE",
    "S2_RUSH_EVEIL",
    "S3_RUSH_SOMMEIL",
    "S4_CROISSANCE_ESSAIM",
    "S5_SABOTAGE_INTENSIF",
    "S6_CONTROLE_PIEGES_ALT",
)

PROBES_4: tuple[str, ...] = (
    PROBE_P0_RAYON_22223,
    PROBE_M1_ENGAGEMENT_FIN_E2,
    PROBE_F2_VERSOS_GRADUES,
    PROBE_M2_ARBRES_SEULS_F1,
)

_QUICK_PAIR_IDS: tuple[int, ...] = (1, 4, 6, 16, 32, 79, 138)
_QUICK_MIRROR_PAIR_IDS: tuple[int, ...] = (4, 32, 79, 138)
_QUICK_LOO_TILES: tuple[str, ...] = ("G2", "G4", "G7", "R2", "R8", "G12", "G13")

_ASSISE_BY_INDEX: dict[int, OrientedAssise] = {
    int(a.index): a for a in ALL_394_ORIENTED_ASSISES
}
_DIRECT_ASSISES: list[OrientedAssise] = [
    a for a in ALL_394_ORIENTED_ASSISES if a.orientation == "DIRECT"
]
_MIRROR_BY_PAIR: dict[int, OrientedAssise] = {
    int(a.pair_id): a for a in ALL_394_ORIENTED_ASSISES if a.orientation == "MIROIR"
}

_WORKER_CAT_CACHE: dict[tuple[str, str], Any] = {}


def _get_catalog(ruleset: str, override_tile: str, override_val: str) -> Any:
    key = (f"{ruleset}:{override_tile}", override_val)
    cat = _WORKER_CAT_CACHE.get(key)
    if cat is not None:
        return cat
    if ruleset == RULESET_94C_SCELLE:
        ov = {override_tile: override_val} if override_tile else {}
        cat = build_candidate_catalog(ov) if ov else None
    else:
        ov = {override_tile: override_val} if override_tile else None
        cat = build_95a_catalog(ov)
    _WORKER_CAT_CACHE[key] = cat
    return cat


def _run_one_task(task: tuple[Any, ...]) -> dict[str, Any]:
    (
        assise_idx,
        rep_l,
        difficulty,
        agent_kind,
        ruleset,
        probe_id,
        override_tile,
        override_val,
    ) = task
    a = _ASSISE_BY_INDEX[int(assise_idx)]
    rep_id = int(a.pair_id) * 100 + int(rep_l)
    cat = _get_catalog(ruleset, override_tile, override_val)
    cfg = CoreConfig(
        n_players=int(a.n_players),
        peuples=a.peuples,
        exp_seed=EXP_SEED_VERIF,
        rep_id=rep_id,
        difficulty=difficulty,
        etalon=True,
        custom_catalog=cat,
        ruleset_variant=ruleset,
        probe_id=probe_id,
    )
    st = CoreState(cfg)
    agent = make_agent(agent_kind)
    go = play_game(st, agent, check_invariants=True)
    invs = st.audit_invariants()
    m = st.metrics
    n = cfg.n_players
    trees_per_ray = float(cfg.trees_per_ray)
    score_palets = int(go.score_arbres)
    palets_per_player = score_palets / float(n)
    score_pct = 100.0 * float(go.ratio_arbres)
    win_7p = 1 if score_palets >= 7 * n else 0

    ray_palets: dict[str, int] = {}
    ray_souches_end: dict[str, int] = {}
    ray_razed: dict[str, int] = {}
    for r, p_code in enumerate(cfg.peuples):
        a_r = sum(st.arbres[r])
        s_r = sum(st.souches[r])
        ray_palets[p_code] = a_r + (s_r if (cfg.is_95a and cfg.stumps_count_as_points) else 0)
        ray_souches_end[p_code] = s_r
        ray_razed[p_code] = 1 if st.is_ray_empty(r) else 0

    present_tiles = tuple(cfg.frontier_slots)
    verso_tiles = tuple(
        tid
        for sl, tid in enumerate(cfg.frontier_slots)
        if st.slot_status[sl] == STATUS_REPOUSSE
    )
    has_oe_frontier = int(("O" in cfg.peuples and "E" in cfg.peuples) and (
        abs(cfg.peuples.index("O") - cfg.peuples.index("E")) in (1, n - 1)
    ))
    return {
        "pair_id": int(a.pair_id),
        "orient": a.orientation,
        "rep_l": int(rep_l),
        "rep_id": rep_id,
        "n": n,
        "peuples": "".join(cfg.peuples),
        "nb_animaux": cfg.nb_animaux,
        "has_h": int("H" in cfg.peuples),
        "has_oe_frontier": has_oe_frontier,
        "trees_per_ray": trees_per_ray,
        "score_palets": score_palets,
        "palets_per_player": palets_per_player,
        "score_pct": score_pct,
        "win_7p": win_7p,
        "tour_fin": int(go.tour_fin),
        "cause": go.cause_fin,
        "inv_violations": len(invs),
        "bga_pauses": m.bga_pauses,
        "bga_pre_silence": m.bga_pre_silence_pauses,
        "bga_mid_strike": m.bga_mid_strike_interrupts,
        "bga_gardien_assaut": m.bga_gardien_assaut_pauses,
        "phys_ops": m.phys_ops,
        "parades": m.parades_count,
        "percees": m.percees_count,
        "percees_by_mtype": list(m.percees_by_mtype),
        "palets_lost_by_mtype": list(m.palets_lost_by_mtype),
        "trees_felled_by_mtype": list(m.trees_felled_by_mtype),
        "stumps_created_total": m.stumps_created_total,
        "stumps_created_p4": m.stumps_created_p4,
        "stumps_cleared_by_bull": m.stumps_cleared_by_bull,
        "stumps_end_total": st.total_souches(),
        "reve_etouff": m.reve_etouff,
        "reve_gliss": m.reve_gliss,
        "tambour_uses": m.tambour_uses,
        "patron_draws": m.patron_draws,
        "patron_dismantles": m.patron_dismantles,
        "gardien_acts_by_trig": list(m.gardien_acts_by_trig),
        "gardien_socle_picks": {
            k: list(v) for k, v in m.gardien_socle_picks_by_id.items()
        },
        "present_tiles": present_tiles,
        "verso_tiles": verso_tiles,
        "tile_built": dict(m.tile_built_by_id),
        "tile_first_turn": dict(m.tile_first_build_turn_by_id),
        "tile_acts": dict(m.tile_acts_by_id),
        "tile_mat_acts": dict(m.tile_material_acts_by_id),
        "tile_mat_mask": dict(m.tile_material_turn_mask_by_id),
        "ray_palets": ray_palets,
        "ray_souches_end": ray_souches_end,
        "ray_razed": ray_razed,
        "temoin_eveil_couche": int(st.temoin_eveil_couche),
        "r6a_mat": m.tile_material_acts_by_id.get("R6", 0),
    }


def _mean(xs: list[float]) -> float:
    return (sum(xs) / len(xs)) if xs else 0.0


def _std(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    mu = _mean(xs)
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (len(xs) - 1))


def _summarize_rows(rows: list[dict[str, Any]], *, include_tables: bool = False) -> dict[str, Any]:
    if not rows:
        return {"n_games": 0}
    n_g = len(rows)
    pcts = [float(r["score_pct"]) for r in rows]
    pals = [float(r["palets_per_player"]) for r in rows]
    wins = [float(r["win_7p"]) for r in rows]
    by_pair_pct: dict[int, list[float]] = defaultdict(list)
    by_pair_win: dict[int, list[float]] = defaultdict(list)
    by_pair_pal: dict[int, list[float]] = defaultdict(list)
    for r in rows:
        by_pair_pct[r["pair_id"]].append(r["score_pct"])
        by_pair_win[r["pair_id"]].append(float(r["win_7p"]))
        by_pair_pal[r["pair_id"]].append(r["palets_per_player"])

    pair_pct_means = {k: _mean(v) for k, v in by_pair_pct.items()}
    pair_win_means = {k: _mean(v) for k, v in by_pair_win.items()}
    pair_pal_means = {k: _mean(v) for k, v in by_pair_pal.items()}
    ci_pct = cluster_ci95(list(pair_pct_means.values()))
    ci_win = cluster_ci95(list(pair_win_means.values()))

    eveil_causes = (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL)
    som_causes = (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
    n_eveil = sum(1 for r in rows if r["cause"] in eveil_causes)
    n_som = sum(1 for r in rows if r["cause"] in som_causes)
    n_both = sum(1 for r in rows if r["cause"] == CAUSE_SOMMEIL_AND_EVEIL)

    # Formats 3J..6J
    by_n: dict[str, dict[str, Any]] = {}
    for fmt_n in (3, 4, 5, 6):
        sub = [r for r in rows if r["n"] == fmt_n]
        if not sub:
            continue
        by_n[f"{fmt_n}J"] = {
            "n_games": len(sub),
            "score_pct": round(_mean([r["score_pct"] for r in sub]), 2),
            "palets_per_player": round(_mean([r["palets_per_player"] for r in sub]), 3),
            "win_rate_7p": round(100.0 * _mean([float(r["win_7p"]) for r in sub]), 2),
            "eveil_pct": round(100.0 * sum(1 for r in sub if r["cause"] in eveil_causes) / len(sub), 2),
            "sommeil_pct": round(100.0 * sum(1 for r in sub if r["cause"] in som_causes) / len(sub), 2),
            "bga_pt": round(_mean([r["bga_pauses"] / max(1, r["tour_fin"]) for r in sub]), 2),
            "bga_gardien_assaut_pt": round(_mean([r["bga_gardien_assaut"] / max(1, r["tour_fin"]) for r in sub]), 2),
            "ops_pt": round(_mean([r["phys_ops"] / max(1, r["tour_fin"]) for r in sub]), 2),
            "t_mean": round(_mean([float(r["tour_fin"]) for r in sub]), 2),
            "stumps_p4_per_game": round(_mean([float(r["stumps_created_p4"]) for r in sub]), 3),
            "stumps_end_per_player": round(_mean([r["stumps_end_total"] / float(fmt_n) for r in sub]), 3),
        }

    # Eveil par nb_animaux
    eveil_by_nba: dict[str, dict[str, Any]] = {}
    for nba in sorted({r["nb_animaux"] for r in rows}):
        sub = [r for r in rows if r["nb_animaux"] == nba]
        eveil_by_nba[str(nba)] = {
            "n_games": len(sub),
            "eveil_pct": round(100.0 * sum(1 for r in sub if r["cause"] in eveil_causes) / len(sub), 2),
        }

    # Sommeil avec/sans H et avec/sans frontiere O-E (G12/R9)
    som_split: dict[str, dict[str, Any]] = {}
    for lbl, pred in (
        ("avec_H", lambda r: r["has_h"] == 1),
        ("sans_H", lambda r: r["has_h"] == 0),
        ("avec_OE", lambda r: r["has_oe_frontier"] == 1),
        ("sans_OE", lambda r: r["has_oe_frontier"] == 0),
        ("sans_H_sans_OE", lambda r: r["has_h"] == 0 and r["has_oe_frontier"] == 0),
    ):
        sub = [r for r in rows if pred(r)]
        if sub:
            som_split[lbl] = {
                "n_games": len(sub),
                "sommeil_pct": round(100.0 * sum(1 for r in sub if r["cause"] in som_causes) / len(sub), 2),
            }

    # Equite 6 peuples (equipe & rayon)
    peuple_eq: dict[str, dict[str, Any]] = {}
    for p_code in PEUPLE_ORDER:
        team_vals = [r["score_pct"] for r in rows if p_code in r["ray_palets"]]
        team_win = [float(r["win_7p"]) for r in rows if p_code in r["ray_palets"]]
        ray_pct = [
            100.0 * r["ray_palets"][p_code] / max(1.0, r["trees_per_ray"])
            for r in rows
            if p_code in r["ray_palets"]
        ]
        ray_s_end = [float(r["ray_souches_end"][p_code]) for r in rows if p_code in r["ray_souches_end"]]
        ray_raz = [float(r["ray_razed"][p_code]) for r in rows if p_code in r["ray_razed"]]
        if team_vals:
            peuple_eq[p_code] = {
                "n_games": len(team_vals),
                "team_score_pct": round(_mean(team_vals), 2),
                "team_win_7p": round(100.0 * _mean(team_win), 2),
                "ray_score_pct": round(_mean(ray_pct), 2),
                "ray_palets": round(_mean([float(r["ray_palets"][p_code]) for r in rows if p_code in r["ray_palets"]]), 3),
                "ray_souches_end": round(_mean(ray_s_end), 3),
                "ray_razed_pct": round(100.0 * _mean(ray_raz), 2),
            }

    # Socles GARDE / RIPOSTE / RENFORT
    soc_tot = [0, 0, 0]
    soc_by_n: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        fmt_k = f"{r['n']}J"
        for cnts in r["gardien_socle_picks"].values():
            for i in range(3):
                soc_tot[i] += cnts[i]
                soc_by_n[fmt_k][i] += cnts[i]
    soc_sum = max(1, sum(soc_tot))
    socle_pct = {
        "GARDE": round(100.0 * soc_tot[0] / soc_sum, 2),
        "RIPOSTE": round(100.0 * soc_tot[1] / soc_sum, 2),
        "RENFORT": round(100.0 * soc_tot[2] / soc_sum, 2),
        "total_picks": sum(soc_tot),
        "by_format": {
            k: {
                "GARDE": round(100.0 * v[0] / max(1, sum(v)), 2),
                "RIPOSTE": round(100.0 * v[1] / max(1, sum(v)), 2),
                "RENFORT": round(100.0 * v[2] / max(1, sum(v)), 2),
            }
            for k, v in sorted(soc_by_n.items())
        },
    }

    # Bilan Souches & ecart Abatteuse vs Bulldozer
    stumps_info = {
        "created_total_mean": round(_mean([float(r["stumps_created_total"]) for r in rows]), 3),
        "created_p4_mean": round(_mean([float(r["stumps_created_p4"]) for r in rows]), 3),
        "cleared_by_bull_mean": round(_mean([float(r["stumps_cleared_by_bull"]) for r in rows]), 3),
        "end_surviving_total_mean": round(_mean([float(r["stumps_end_total"]) for r in rows]), 3),
        "end_surviving_per_player": round(_mean([r["stumps_end_total"] / float(r["n"]) for r in rows]), 3),
        "r6a_mat_acts_mean": round(_mean([float(r["r6a_mat"]) for r in rows]), 3),
        "percees_abat_mean": round(_mean([float(r["percees_by_mtype"][0]) for r in rows]), 3),
        "percees_bull_mean": round(_mean([float(r["percees_by_mtype"][1]) for r in rows]), 3),
        "palets_lost_abat_mean": round(_mean([float(r["palets_lost_by_mtype"][0]) for r in rows]), 3),
        "palets_lost_bull_mean": round(_mean([float(r["palets_lost_by_mtype"][1]) for r in rows]), 3),
        "trees_felled_abat_mean": round(_mean([float(r["trees_felled_by_mtype"][0]) for r in rows]), 3),
        "trees_felled_bull_mean": round(_mean([float(r["trees_felled_by_mtype"][1]) for r in rows]), 3),
    }

    out: dict[str, Any] = {
        "n_games": n_g,
        "inv_violations": sum(r["inv_violations"] for r in rows),
        "score_pct_mean": round(_mean(pcts), 2),
        "score_pct_std": round(_std(pcts), 2),
        "score_pct_ci95_half": round(float(ci_pct[3] - ci_pct[0]), 2),
        "score_pct_cvar20": round(float(cvar20(pcts)), 2),
        "palets_per_player_mean": round(_mean(pals), 3),
        "palets_per_player_std": round(_std(pals), 3),
        "win_rate_7p": round(100.0 * _mean(wins), 2),
        "win_rate_7p_ci95_half": round(100.0 * float(ci_win[3] - ci_win[0]), 2),
        "deciles_pct": {
            f"P{q}": round(float(percentile(pcts, q)), 2) for q in (10, 25, 50, 75, 90)
        },
        "deciles_palets_p": {
            f"P{q}": round(float(percentile(pals, q)), 3) for q in (10, 25, 50, 75, 90)
        },
        "eveil_pct": round(100.0 * n_eveil / n_g, 2),
        "sommeil_pct": round(100.0 * n_som / n_g, 2),
        "both_pct": round(100.0 * n_both / n_g, 2),
        "t_mean": round(_mean([float(r["tour_fin"]) for r in rows]), 2),
        "bga_pt": round(_mean([r["bga_pauses"] / max(1, r["tour_fin"]) for r in rows]), 2),
        "bga_pre_silence_pt": round(_mean([r["bga_pre_silence"] / max(1, r["tour_fin"]) for r in rows]), 2),
        "bga_mid_strike_pt": round(_mean([r["bga_mid_strike"] / max(1, r["tour_fin"]) for r in rows]), 2),
        "bga_gardien_assaut_pt": round(_mean([r["bga_gardien_assaut"] / max(1, r["tour_fin"]) for r in rows]), 2),
        "ops_pt": round(_mean([r["phys_ops"] / max(1, r["tour_fin"]) for r in rows]), 2),
        "parades_mean": round(_mean([float(r["parades"]) for r in rows]), 2),
        "percees_mean": round(_mean([float(r["percees"]) for r in rows]), 2),
        "gardien_acts_by_trig_mean": [
            round(_mean([float(r["gardien_acts_by_trig"][i]) for r in rows]), 2)
            for i in range(3)
        ],
        "reve_etouff_mean": round(_mean([float(r["reve_etouff"]) for r in rows]), 2),
        "reve_gliss_mean": round(_mean([float(r["reve_gliss"]) for r in rows]), 2),
        "tambour_uses_mean": round(_mean([float(r["tambour_uses"]) for r in rows]), 2),
        "patron_draws_mean": round(_mean([float(r["patron_draws"]) for r in rows]), 2),
        "patron_dismantles_mean": round(_mean([float(r["patron_dismantles"]) for r in rows]), 2),
        "by_format": by_n,
        "eveil_by_nb_animaux": eveil_by_nba,
        "sommeil_split": som_split,
        "peuple_equity": peuple_eq,
        "socle_split": socle_pct,
        "stumps_and_machines": stumps_info,
    }
    if include_tables:
        pair_meta: dict[int, tuple[int, str]] = {}
        for r in rows:
            pair_meta[r["pair_id"]] = (r["n"], r["peuples"])
        all_tab = [
            {
                "pair_id": pid,
                "n": pair_meta[pid][0],
                "peuples": pair_meta[pid][1],
                "score_pct": round(pair_pct_means[pid], 2),
                "palets_per_player": round(pair_pal_means[pid], 3),
                "win_rate_7p": round(100.0 * pair_win_means[pid], 2),
            }
            for pid in sorted(pair_pct_means.keys())
        ]
        all_tab_sorted = sorted(all_tab, key=lambda x: x["score_pct"], reverse=True)
        out["top_10_tables"] = all_tab_sorted[:10]
        out["flop_10_tables"] = all_tab_sorted[-10:][::-1]
        out["tables_3j"] = [t for t in all_tab if t["n"] == 3]
    return out


def _compute_tile_clockwork(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for tid in ALL_30_TILES:
        act_rows = [r for r in rows if tid in r["present_tiles"]]
        n_pres = len(act_rows)
        if n_pres == 0:
            continue
        builds = sum(r["tile_built"].get(tid, 0) for r in act_rows)
        n_built_games = sum(1 for r in act_rows if r["tile_built"].get(tid, 0) > 0)
        ft_vals = [float(r["tile_first_turn"][tid]) for r in act_rows if tid in r["tile_first_turn"]]
        n_verso = sum(1 for r in act_rows if tid in r["verso_tiles"])
        acts = sum(r["tile_acts"].get(tid, 0) for r in act_rows)
        mat_acts = sum(r["tile_mat_acts"].get(tid, 0) for r in act_rows)
        mat_turns = sum(int(r["tile_mat_mask"].get(tid, 0)).bit_count() for r in act_rows)
        soc = [0, 0, 0]
        for r in act_rows:
            c = r["gardien_socle_picks"].get(tid)
            if c is not None:
                soc[0] += c[0]
                soc[1] += c[1]
                soc[2] += c[2]
        out[tid] = {
            "effect_key": CATALOG_95A_MAP[tid],
            "famille": SYNERGY_META[tid][0],
            "n_present": n_pres,
            "build_rate_pct": round(100.0 * n_built_games / n_pres, 1),
            "builds_per_game": round(builds / n_pres, 2),
            "avg_first_turn": round(_mean(ft_vals), 2) if ft_vals else 0.0,
            "verso_rate_pct": round(100.0 * n_verso / n_pres, 1),
            "acts_per_game": round(acts / n_pres, 2),
            "mat_acts_per_game": round(mat_acts / n_pres, 2),
            "mat_turns_per_game": round(mat_turns / n_pres, 2),
            "socle_picks": soc,
        }
    return out


def _paired_delta(
    base_rows: list[dict[str, Any]],
    alt_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    b_map = {(r["pair_id"], r["rep_l"]): r for r in base_rows}
    diffs_pct: dict[int, list[float]] = defaultdict(list)
    diffs_win: dict[int, list[float]] = defaultdict(list)
    for r in alt_rows:
        br = b_map.get((r["pair_id"], r["rep_l"]))
        if br is None:
            continue
        diffs_pct[r["pair_id"]].append(br["score_pct"] - r["score_pct"])
        diffs_win[r["pair_id"]].append(100.0 * (br["win_7p"] - r["win_7p"]))
    if not diffs_pct:
        return {
            "n_pairs": 0,
            "n_games": 0,
            "delta_pct": 0.0,
            "ci95_half": 0.0,
            "p_value": 1.0,
            "delta_win_7p": 0.0,
            "delta_win_7p_ci95": 0.0,
        }
    m_pct = {k: _mean(v) for k, v in diffs_pct.items()}
    m_win = {k: _mean(v) for k, v in diffs_win.items()}
    st_p = cluster_stats(list(m_pct.values()))
    st_w = cluster_stats(list(m_win.values()))
    return {
        "n_pairs": len(m_pct),
        "n_games": sum(len(v) for v in diffs_pct.values()),
        "delta_pct": round(float(st_p[0]), 2),
        "ci95_half": round(float(st_p[3] - st_p[0]), 2),
        "p_value": round(float(st_p[4]), 5),
        "delta_win_7p": round(float(st_w[0]), 2),
        "delta_win_7p_ci95": round(float(st_w[3] - st_w[0]), 2),
    }


def _select_active_assises_for_tile(
    assises: list[OrientedAssise], tid: str, max_n: int
) -> list[OrientedAssise]:
    gov = SYNERGY_META[tid][1]
    fam = SYNERGY_META[tid][0]
    p_idx = tid
    active: list[OrientedAssise] = []
    for a in assises:
        cfg = CoreConfig(
            n_players=int(a.n_players),
            peuples=a.peuples,
            exp_seed=EXP_SEED_VERIF,
            rep_id=0,
            ruleset_variant=RULESET_95A_CANDIDAT,
        )
        if p_idx in cfg.frontier_slots and gov in a.peuples:
            if fam == "GARDIEN" and cfg.nb_animaux < 1:
                continue
            active.append(a)
    active.sort(key=lambda x: (x.n_players, x.pair_id))
    if len(active) <= max_n:
        return active
    step = len(active) / float(max_n)
    return [active[int(i * step)] for i in range(max_n)]


def _render_markdown(digest: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Rapport de Vérification Temps 4bis — `9.5a_candidat` & 4 Sondes")
    lines.append("")
    lines.append(f"- **Date UTC :** `{digest['timestamp_utc']}`")
    lines.append(f"- **Mode :** `{digest['mode']}` (`workers={digest['workers']}`, `seed={digest['exp_seed']}`)")
    lines.append(f"- **Interpréteur :** `{digest['python_impl']}` `{digest['python_version']}`")
    lines.append(f"- **SHA256 moteur+bots :** `{digest['engine_bots_sha256']}`")
    lines.append(f"- **Total parties simulées :** `{digest['total_games']}` ({digest['elapsed_s']} s)")
    lines.append(f"- **Violations d'invariants :** `{digest['invariant_violations']}`")
    lines.append(f"- **Symétrie chirale (`chiral_max_diff`) :** `{digest['chiral_max_diff']:.4f}`")
    lines.append("")

    # Volet 1
    lines.append("## Volet 1 — Tronc Candidat `9.5a_candidat` (4 difficultés)")
    lines.append("")
    lines.append("| Difficulté | Parties | Score % | Palets/J | % >= 7N | P10/P25/P50/P75/P90 (%) | Éveil % | Sommeil % | BGA/t | BGA-G4/t | Ops/t | T moy |")
    lines.append("|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|")
    for diff in DIFFICULTIES_4:
        s = digest["volet_1"][diff]
        d = s["deciles_pct"]
        dec_s = f"{d['P10']:.1f}/{d['P25']:.1f}/{d['P50']:.1f}/{d['P75']:.1f}/{d['P90']:.1f}"
        lines.append(
            f"| {diff} | {s['n_games']} | {s['score_pct_mean']:.2f} ± {s['score_pct_ci95_half']:.2f} "
            f"| {s['palets_per_player_mean']:.3f} | {s['win_rate_7p']:.2f} | {dec_s} "
            f"| {s['eveil_pct']:.1f} | {s['sommeil_pct']:.1f} | {s['bga_pt']:.2f} | {s['bga_gardien_assaut_pt']:.2f} "
            f"| {s['ops_pt']:.1f} | {s['t_mean']:.2f} |"
        )
    lines.append("")
    v1n = digest["volet_1"]["NORMAL"]
    lines.append("### Par format (`NORMAL`)")
    lines.append("| Format | Parties | Score % | Palets/J | % >= 7N | Éveil % | Sommeil % | Souches P4/p | Souches fin/J | BGA/t | Ops/t |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for fk, fv in v1n["by_format"].items():
        lines.append(
            f"| {fk} | {fv['n_games']} | {fv['score_pct']:.2f} | {fv['palets_per_player']:.3f} "
            f"| {fv['win_rate_7p']:.2f} | {fv['eveil_pct']:.1f} | {fv['sommeil_pct']:.1f} "
            f"| {fv['stumps_p4_per_game']:.3f} | {fv['stumps_end_per_player']:.3f} | {fv['bga_pt']:.2f} | {fv['ops_pt']:.1f} |"
        )
    lines.append("")
    lines.append("### Sommeil (`H` & frontière `O-E`) et Éveil (`nb_animaux`)")
    lines.append("| Segment Sommeil | Parties | Sommeil % |")
    lines.append("|---|---:|---:|")
    for sk, sv in v1n["sommeil_split"].items():
        lines.append(f"| {sk} | {sv['n_games']} | {sv['sommeil_pct']:.2f} |")
    lines.append("")
    lines.append("| nb_animaux | Parties | Éveil % |")
    lines.append("|---|---:|---:|")
    for ak, av in v1n["eveil_by_nb_animaux"].items():
        lines.append(f"| {ak} | {av['n_games']} | {av['eveil_pct']:.2f} |")
    lines.append("")
    lines.append("### Équité des 6 Peuples (`NORMAL`)")
    lines.append("| Peuple | Parties | Équipe % | % >= 7N | Rayon % | Rayon palets | Souches fin | Rasé % |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for pk in PEUPLE_ORDER:
        pv = v1n["peuple_equity"].get(pk)
        if pv:
            lines.append(
                f"| {pk} | {pv['n_games']} | {pv['team_score_pct']:.2f} | {pv['team_win_7p']:.2f} "
                f"| {pv['ray_score_pct']:.2f} | {pv['ray_palets']:.3f} | {pv['ray_souches_end']:.3f} | {pv['ray_razed_pct']:.2f} |"
            )
    lines.append("")
    dp_pal = v1n["deciles_palets_p"]
    lines.append(
        f"- **Déciles `NORMAL` (palets/J) :** P10 `{dp_pal['P10']:.3f}` | P25 `{dp_pal['P25']:.3f}` "
        f"| P50 `{dp_pal['P50']:.3f}` | P75 `{dp_pal['P75']:.3f}` | P90 `{dp_pal['P90']:.3f}`"
    )
    lines.append("")
    if v1n.get("tables_3j"):
        lines.append(f"### Tables `3J` (`NORMAL`, {len(v1n['tables_3j'])} tables)")
        lines.append("| pair_id | Peuples | Score % | Palets/J | % >= 7N |")
        lines.append("|---:|---|---:|---:|---:|")
        for t in v1n["tables_3j"]:
            lines.append(
                f"| {t['pair_id']} | `{t['peuples']}` | {t['score_pct']:.2f} "
                f"| {t['palets_per_player']:.3f} | {t['win_rate_7p']:.2f} |"
            )
        lines.append("")
    if v1n.get("top_10_tables"):
        lines.append("### Top 10 & Flop 10 tables (`NORMAL`)")
        lines.append("| Rang | pair_id | N | Peuples | Score % | Palets/J | % >= 7N |")
        lines.append("|---|---:|---:|---|---:|---:|---:|")
        for i_t, t in enumerate(v1n["top_10_tables"], 1):
            lines.append(
                f"| Top {i_t} | {t['pair_id']} | {t['n']} | `{t['peuples']}` "
                f"| {t['score_pct']:.2f} | {t['palets_per_player']:.3f} | {t['win_rate_7p']:.2f} |"
            )
        for i_t, t in enumerate(v1n["flop_10_tables"], 1):
            lines.append(
                f"| Flop {i_t} | {t['pair_id']} | {t['n']} | `{t['peuples']}` "
                f"| {t['score_pct']:.2f} | {t['palets_per_player']:.3f} | {t['win_rate_7p']:.2f} |"
            )
        lines.append("")

    # Volet 2
    lines.append("## Volet 2 — Échelle des Bots, Communication & Pathologies Solo")
    lines.append("")
    lines.append("| Agent | Parties | Score % | Palets/J | % >= 7N | Δ vs B2 (%) | Éveil % | Sommeil % | BGA/t |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for arm in VOLET2_ARMS:
        s = digest["volet_2"]["arms"].get(arm)
        if not s:
            continue
        dp = digest["volet_2"]["deltas_vs_b2"].get(arm, {}).get("delta_pct", 0.0)
        lines.append(
            f"| {arm} | {s['n_games']} | {s['score_pct_mean']:.2f} | {s['palets_per_player_mean']:.3f} "
            f"| {s['win_rate_7p']:.2f} | {dp:+.2f} | {s['eveil_pct']:.1f} | {s['sommeil_pct']:.1f} | {s['bga_pt']:.2f} |"
        )
    lines.append("")

    # Volet 3
    lines.append("## Volet 3 — Horlogerie des 30 tuiles, Socles, Souches & Piliers UX")
    lines.append("")
    soc = v1n["socle_split"]
    lines.append(f"- **Répartition globale des 6 socles libres (`{soc['total_picks']}` choix) :** GARDE `{soc['GARDE']:.2f}%` | RIPOSTE `{soc['RIPOSTE']:.2f}%` | RENFORT `{soc['RENFORT']:.2f}%`")
    stm = v1n["stumps_and_machines"]
    lines.append(
        f"- **Bilan Souches :** créées `{stm['created_total_mean']:.2f}` | créées P4 `{stm['created_p4_mean']:.2f}` "
        f"| déblayées Bulldozer `{stm['cleared_by_bull_mean']:.2f}` | survivantes fin `{stm['end_surviving_total_mean']:.2f}` "
        f"(`{stm['end_surviving_per_player']:.2f}`/J) | `R6:A` `{stm['r6a_mat_acts_mean']:.2f}`"
    )
    lines.append(
        f"- **Écart Abatteuse vs Bulldozer :** percées `{stm['percees_abat_mean']:.2f}` vs `{stm['percees_bull_mean']:.2f}` "
        f"| palets perdus `{stm['palets_lost_abat_mean']:.2f}` vs `{stm['palets_lost_bull_mean']:.2f}` "
        f"| arbres couchés `{stm['trees_felled_abat_mean']:.2f}` vs `{stm['trees_felled_bull_mean']:.2f}`"
    )
    lines.append("")
    lines.append("| Tuile | Profil `9.5a` | Construit % | Tour 1 | Verso % | Actes mat. | Tours mat. | Socles [G/Ri/Re] |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---|")
    for tid in ALL_30_TILES:
        tv = digest["volet_3"]["tiles"].get(tid)
        if tv:
            lines.append(
                f"| {tid} | `{tv['effect_key']}` | {tv['build_rate_pct']:.1f} | {tv['avg_first_turn']:.2f} "
                f"| {tv['verso_rate_pct']:.1f} | {tv['mat_acts_per_game']:.2f} | {tv['mat_turns_per_game']:.2f} "
                f"| {tv['socle_picks']} |"
            )
    lines.append("")

    # Volet 4
    lines.append("## Volet 4 — Leave-One-Out apparié (CRN) des 30 tuiles")
    lines.append("")
    lines.append("| Tuile | Profil | Paires | Δ vs NEUTRE (%) | Δ >=7N | Δ vs ETALON (%) |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for tid, lv in digest["volet_4"].items():
        dn = lv["vs_neutre"]
        de = lv["vs_etalon"]
        lines.append(
            f"| {tid} | `{CATALOG_95A_MAP[tid]}` | {dn['n_pairs']} "
            f"| {dn['delta_pct']:+.2f} ± {dn['ci95_half']:.2f} | {dn['delta_win_7p']:+.2f} "
            f"| {de['delta_pct']:+.2f} ± {de['ci95_half']:.2f} |"
        )
    lines.append("")

    # Volet 5
    lines.append("## Volet 5 — Comparatif `9.4c_scelle` vs `9.5a_candidat` vs 4 Sondes")
    lines.append("")
    lines.append("| Variante | Parties | Score % | Palets/J | % >= 7N | Δ vs 9.5a (%) | BGA/t | BGA-G4/t | Souches P4 | Abat vs Bull (palets) | GARDE/RIP/REN |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|")
    for v_name in ("9.4c_scelle", "9.5a_candidat", *PROBES_4):
        sv = digest["volet_5"]["variants"].get(v_name)
        if not sv:
            continue
        dp = digest["volet_5"]["deltas_vs_95a"].get(v_name, {}).get("delta_pct", 0.0)
        st_m = sv["stumps_and_machines"]
        so_s = sv["socle_split"]
        lines.append(
            f"| `{v_name}` | {sv['n_games']} | {sv['score_pct_mean']:.2f} | {sv['palets_per_player_mean']:.3f} "
            f"| {sv['win_rate_7p']:.2f} | {dp:+.2f} | {sv['bga_pt']:.2f} | {sv['bga_gardien_assaut_pt']:.2f} "
            f"| {st_m['created_p4_mean']:.2f} | {st_m['palets_lost_abat_mean']:.2f} vs {st_m['palets_lost_bull_mean']:.2f} "
            f"| {so_s['GARDE']:.0f}/{so_s['RIPOSTE']:.0f}/{so_s['RENFORT']:.0f} |"
        )
    lines.append("")
    if digest["volet_5"].get("sonde_p0_ladder"):
        lines.append("### Sous-analyse `SONDE_P0_RAYON_22223` (4 difficultés)")
        lines.append("| Difficulté | Score % | % >= 7N | Souches P4 | Abat vs Bull (palets) |")
        lines.append("|---|---:|---:|---:|---|")
        for diff in DIFFICULTIES_4:
            sp = digest["volet_5"]["sonde_p0_ladder"][diff]
            st_m = sp["stumps_and_machines"]
            lines.append(
                f"| {diff} | {sp['score_pct_mean']:.2f} | {sp['win_rate_7p']:.2f} "
                f"| {st_m['created_p4_mean']:.2f} | {st_m['palets_lost_abat_mean']:.2f} vs {st_m['palets_lost_bull_mean']:.2f} |"
            )
        lines.append("")
    if digest["volet_5"].get("sonde_m1_loo"):
        sm1 = digest["volet_5"]["variants"].get(PROBE_M1_ENGAGEMENT_FIN_E2)
        lines.append("### Sous-analyse `SONDE_M1_ENGAGEMENT_FIN_E2` (Socles, BGA & LOO `G2:A` / `G4:A`)")
        if sm1:
            so_m1 = sm1["socle_split"]
            lines.append(
                f"- **BGA/t :** `{sm1['bga_pt']:.2f}` (pré-silence `{sm1['bga_pre_silence_pt']:.2f}`, "
                f"assaut Gardiens `{sm1['bga_gardien_assaut_pt']:.2f}`) | "
                f"**Socles :** GARDE `{so_m1['GARDE']:.1f}%` / RIPOSTE `{so_m1['RIPOSTE']:.1f}%` / RENFORT `{so_m1['RENFORT']:.1f}%`"
            )
        for tid, lv in digest["volet_5"]["sonde_m1_loo"].items():
            lines.append(
                f"- **`{tid}` vs `NEUTRE` :** `{lv['delta_pct']:+.2f} ± {lv['ci95_half']:.2f}%` "
                f"(`>=7N`: `{lv['delta_win_7p']:+.2f}%`)"
            )
        lines.append("")
    v_f2 = digest["volet_5"]["variants"].get(PROBE_F2_VERSOS_GRADUES)
    v_m2 = digest["volet_5"]["variants"].get(PROBE_M2_ARBRES_SEULS_F1)
    if v_f2 and v_m2:
        lines.append("### Équité des 6 Peuples — `9.5a_candidat` vs `SONDE_F2` vs `SONDE_M2`")
        lines.append("| Peuple | 9.5a Éq./Ray (%) | F2 Éq./Ray (%) | M2 Éq./Ray (%) |")
        lines.append("|---|---|---|---|")
        for pk in PEUPLE_ORDER:
            p95 = v1n["peuple_equity"].get(pk)
            pf2 = v_f2["peuple_equity"].get(pk)
            pm2 = v_m2["peuple_equity"].get(pk)
            if p95 and pf2 and pm2:
                lines.append(
                    f"| {pk} | {p95['team_score_pct']:.2f} / {p95['ray_score_pct']:.2f} "
                    f"| {pf2['team_score_pct']:.2f} / {pf2['ray_score_pct']:.2f} "
                    f"| {pm2['team_score_pct']:.2f} / {pm2['ray_score_pct']:.2f} |"
                )
        lines.append("")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Campagne Temps 4bis (9.5a_candidat + 4 sondes)")
    mode_grp = parser.add_mutually_exclusive_group(required=True)
    mode_grp.add_argument("--quick", action="store_true", help="Fumée rapide (.tmp_runs/temps_4bis_quick/)")
    mode_grp.add_argument("--full", action="store_true", help="Campagne complète (data/)")
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    parser.add_argument("--out-md", type=str, default="")
    parser.add_argument("--out-json", type=str, default="")
    args = parser.parse_args()

    t0 = time.monotonic()
    is_quick = bool(args.quick)
    workers = max(1, int(args.workers))

    if is_quick:
        base_out = ROOT / ".tmp_runs" / "temps_4bis_quick"
        out_md = Path(args.out_md) if args.out_md else base_out / "rapport_verif_temps_4bis_candidat.md"
        out_json = Path(args.out_json) if args.out_json else base_out / "digest_temps_4bis_candidat.json"
        direct = [a for a in _DIRECT_ASSISES if a.pair_id in _QUICK_PAIR_IDS]
        mirror_pids = list(_QUICK_MIRROR_PAIR_IDS)
        reps_main, reps_other, reps_v2, reps_loo, n_loo_tables = 1, 1, 1, 1, 4
        loo_tiles = _QUICK_LOO_TILES
    else:
        out_md = Path(args.out_md) if args.out_md else ROOT / "data" / "rapports" / "rapport_verif_temps_4bis_candidat.md"
        out_json = Path(args.out_json) if args.out_json else ROOT / "data" / "digests_executifs" / "digest_temps_4bis_candidat.json"
        direct = list(_DIRECT_ASSISES)
        mirror_pids = [int(a.pair_id) for a in direct]
        reps_main, reps_other, reps_v2, reps_loo, n_loo_tables = 12, 6, 6, 6, 64
        loo_tiles = ALL_30_TILES

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    total_games = 0
    inv_violations = 0
    chiral_max_diff = 0.0

    with multiprocessing.Pool(processes=workers) as pool:
        def _exec(tasks: list[tuple[Any, ...]]) -> list[dict[str, Any]]:
            nonlocal total_games, inv_violations
            if not tasks:
                return []
            res = pool.map(_run_one_task, tasks, chunksize=max(1, len(tasks) // (workers * 4)))
            total_games += len(res)
            inv_violations += sum(r["inv_violations"] for r in res)
            return res

        # --- Volet 1: 9.5a_candidat 4 difficulties + chiral mirror check ---
        v1_raw: dict[str, list[dict[str, Any]]] = {}
        for diff in DIFFICULTIES_4:
            n_r = reps_main if diff == "NORMAL" else reps_other
            tasks = [
                (int(a.index), r_l, diff, "B2_BONNE_MUET", RULESET_95A_CANDIDAT, "", "", "")
                for a in direct
                for r_l in range(n_r)
            ]
            v1_raw[diff] = _exec(tasks)

        # Mirror check on NORMAL reps 0..1 (or 0 in quick)
        mir_reps = 1 if is_quick else 2
        dir_map = {
            (r["pair_id"], r["rep_l"]): r
            for r in v1_raw["NORMAL"]
            if r["pair_id"] in mirror_pids and r["rep_l"] < mir_reps
        }
        mir_tasks = [
            (int(_MIRROR_BY_PAIR[pid].index), r_l, "NORMAL", "B2_BONNE_MUET", RULESET_95A_CANDIDAT, "", "", "")
            for pid in mirror_pids
            for r_l in range(mir_reps)
        ]
        mir_rows = _exec(mir_tasks)
        for mr in mir_rows:
            dr = dir_map[(mr["pair_id"], mr["rep_l"])]
            diff_v = abs(dr["score_pct"] - mr["score_pct"])
            chiral_max_diff = max(chiral_max_diff, diff_v)

        v1_summary = {
            diff: _summarize_rows(v1_raw[diff], include_tables=(diff == "NORMAL"))
            for diff in DIFFICULTIES_4
        }

        # --- Volet 2: Bots, Comm, Solo pathologies ---
        v2_raw: dict[str, list[dict[str, Any]]] = {}
        b2_base = [r for r in v1_raw["NORMAL"] if r["rep_l"] < reps_v2]
        v2_raw["B2_BONNE_MUET"] = b2_base
        for arm in VOLET2_ARMS:
            if arm == "B2_BONNE_MUET":
                continue
            tasks = [
                (int(a.index), r_l, "NORMAL", arm, RULESET_95A_CANDIDAT, "", "", "")
                for a in direct
                for r_l in range(reps_v2)
            ]
            v2_raw[arm] = _exec(tasks)
        v2_summary = {
            "arms": {arm: _summarize_rows(rows) for arm, rows in v2_raw.items()},
            "deltas_vs_b2": {
                arm: _paired_delta(rows, b2_base) for arm, rows in v2_raw.items()
            },
        }

        # --- Volet 3: 30-tile clockwork ---
        v3_summary = {"tiles": _compute_tile_clockwork(v1_raw["NORMAL"])}

        # --- Volet 4: Paired Leave-One-Out 30 tiles ---
        v4_summary: dict[str, Any] = {}
        for tid in loo_tiles:
            act_a = _select_active_assises_for_tile(direct, tid, n_loo_tables)
            n_tasks = [
                (int(a.index), r_l, "NORMAL", "B2_BONNE_MUET", RULESET_95A_CANDIDAT, "", tid, "NEUTRE")
                for a in act_a
                for r_l in range(reps_loo)
            ]
            e_tasks = [
                (int(a.index), r_l, "NORMAL", "B2_BONNE_MUET", RULESET_95A_CANDIDAT, "", tid, "ETALON")
                for a in act_a
                for r_l in range(reps_loo)
            ]
            n_rows = _exec(n_tasks)
            e_rows = _exec(e_tasks)
            v4_summary[tid] = {
                "vs_neutre": _paired_delta(b2_base, n_rows),
                "vs_etalon": _paired_delta(b2_base, e_rows),
            }

        # --- Volet 5: 9.4c_scelle ref + 4 Probes ---
        v5_raw: dict[str, list[dict[str, Any]]] = {"9.5a_candidat": v1_raw["NORMAL"]}
        ref_tasks = [
            (int(a.index), r_l, "NORMAL", "B2_BONNE_MUET", RULESET_94C_SCELLE, "", "", "")
            for a in direct
            for r_l in range(reps_main)
        ]
        v5_raw["9.4c_scelle"] = _exec(ref_tasks)

        sonde_p0_ladder: dict[str, Any] = {}
        for probe in PROBES_4:
            p_tasks = [
                (int(a.index), r_l, "NORMAL", "B2_BONNE_MUET", RULESET_95A_CANDIDAT, probe, "", "")
                for a in direct
                for r_l in range(reps_main)
            ]
            v5_raw[probe] = _exec(p_tasks)
            if probe == PROBE_P0_RAYON_22223:
                sonde_p0_ladder["NORMAL"] = _summarize_rows(v5_raw[probe])
                for diff in ("DECOUVERTE", "TENDU", "EXPERT"):
                    d_tasks = [
                        (int(a.index), r_l, diff, "B2_BONNE_MUET", RULESET_95A_CANDIDAT, probe, "", "")
                        for a in direct
                        for r_l in range(reps_other)
                    ]
                    sonde_p0_ladder[diff] = _summarize_rows(_exec(d_tasks))

        # SONDE_M1 sub-analysis: LOO G2:A and G4:A
        m1_base = [r for r in v5_raw[PROBE_M1_ENGAGEMENT_FIN_E2] if r["rep_l"] < reps_loo]
        sonde_m1_loo: dict[str, Any] = {}
        for tid_m1 in ("G2", "G4"):
            act_m1 = _select_active_assises_for_tile(direct, tid_m1, n_loo_tables)
            t_m1 = [
                (
                    int(a.index),
                    r_l,
                    "NORMAL",
                    "B2_BONNE_MUET",
                    RULESET_95A_CANDIDAT,
                    PROBE_M1_ENGAGEMENT_FIN_E2,
                    tid_m1,
                    "NEUTRE",
                )
                for a in act_m1
                for r_l in range(reps_loo)
            ]
            sonde_m1_loo[tid_m1] = _paired_delta(m1_base, _exec(t_m1))

    elapsed_s = round(time.monotonic() - t0, 2)
    digest: dict[str, Any] = {
        "schema_version": "temps_4bis_v1",
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "mode": "quick" if is_quick else "full",
        "workers": workers,
        "exp_seed": EXP_SEED_VERIF,
        "python_impl": sys.implementation.name,
        "python_version": sys.version.split()[0],
        "engine_bots_sha256": compute_engine_bots_sha256(),
        "total_games": total_games,
        "elapsed_s": elapsed_s,
        "invariant_violations": inv_violations,
        "chiral_max_diff": round(chiral_max_diff, 6),
        "volet_1": v1_summary,
        "volet_2": v2_summary,
        "volet_3": v3_summary,
        "volet_4": v4_summary,
        "volet_5": {
            "variants": {k: _summarize_rows(v) for k, v in v5_raw.items()},
            "deltas_vs_95a": {
                k: _paired_delta(v, v1_raw["NORMAL"]) for k, v in v5_raw.items()
            },
            "sonde_p0_ladder": sonde_p0_ladder,
            "sonde_m1_loo": sonde_m1_loo,
        },
    }

    out_json.write_text(
        json.dumps(digest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    out_md.write_text(_render_markdown(digest), encoding="utf-8")

    print(
        f"[Temps 4bis | {digest['mode']}] {total_games} parties en {elapsed_s}s | "
        f"invariants={inv_violations} | chiral_max_diff={chiral_max_diff:.4f}"
    )
    print(f"  JSON : {out_json}")
    print(f"  MD   : {out_md}")
    if inv_violations != 0:
        raise SystemExit(2)
    if chiral_max_diff > 1e-9:
        raise SystemExit(3)


if __name__ == "__main__":
    main()
