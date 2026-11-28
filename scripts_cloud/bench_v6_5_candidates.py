"""Banc d'essai comparatif CRN apparié v6.4 vs 4 candidats v6.5 (Séquence Autonome 1).

Architecture modulaire par étapes checkpointées (100 % stdlib PyPy 3.11) pour
garantir zéro perte et une parallélisation locale fiable sur 2 vCPU :
  - `bloc_a`         : 197 assises B2 Tuiles Actives (V6_4_REF + C1..C4), shardable par `--rep` et `--half`
  - `bloc_a_bounded` : sensibilité C1_BOUNDED appariée CRN aux mêmes graines que `bloc_a`
  - `bloc_b`         : 197 assises B2 Tuiles Neutres (ALL_NEUTRE, V6_4_REF + C1..C4)
  - `bloc_c_b3`      : sonde B3 MCTS + B2 apparié sur 10 assises stratifiées (3J..6J)
  - `bloc_c_forks`   : micro-forks causaux sur les 10 assises stratifiées
  - `bloc_d_loo`     : retrait LOO CRN apparié sur `R7`, `G2`, `G9` (réutilise `bloc_a` pour la moitié ON)
  - `bloc_e_focus`   : renfort 20 reps CRN sur les 5 assises focales (`N3-HMI/HOI/ROI/HEI`, `N6-HMEOIR`)
  - `merge`          : fusionne tous les shards en `data/digests/bench_v6_5_comparatif.json`
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b2
from campaigns.designs import (
    enumerate_197_canonical_assises,
    run_v6_4_causal_forks_on_config,
)
from campaigns.ockham_and_traces import (
    V64DecisionAuditRecorder,
    merge_v64_ockham_audits,
    summarize_v64_ockham_audit,
)
from engine.effects import load_all_effects
from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
)
from engine.state import GameConfig, GameState
from engine.telemetry import TelemetryTracker

NEUTRE_30: tuple[tuple[str, str], ...] = tuple(
    [(f"G{i}", "NEUTRE") for i in range(1, 16)]
    + [(f"R{i}", "NEUTRE") for i in range(1, 11)]
    + [(f"M{i}", "NEUTRE") for i in range(1, 6)]
)

SEED_ACTIVE = 202665
SEED_NEUTRAL = 202666
SEED_B3 = 202667
SEED_FOCUS = 202669


@dataclass(frozen=True, slots=True)
class VariantSpec:
    vid: str
    label: str
    profil_piste: str
    tactique_profile: str
    bounded_advance_on_new_route: bool = False


MAIN_VARIANTS: tuple[VariantSpec, ...] = (
    VariantSpec("V6_4_REF", "Réf. v6.4 (P4 2-2-3-3)", "P4_2233", "V6_4", False),
    VariantSpec("C1_1ARBRE", "C1 Favori 1 Arbre (1-2-2-3-3, Dev/Sur/Der)", "P5_12233", "V6_5_DEV_SUR_DER", False),
    VariantSpec("C2_1SOUCHE", "C2 Variante 1 Souche (S-2-2-3-3, Dev/Sur/Der)", "P5_S2233", "V6_5_DEV_SUR_DER", False),
    VariantSpec("C3_60PIONS", "C3 Plafond 60 pions (1-2-2-2-3, Dev/Sur/Der)", "P5_12223", "V6_5_DEV_SUR_DER", False),
    VariantSpec("C4_ORDRE_INIT", "C4 Témoin ordre initial (1-2-2-3-3, Sur/Dev/Der)", "P5_12233", "V6_5_SUR_DEV_DER", False),
)

BOUNDED_VARIANT = VariantSpec(
    "C1_BOUNDED",
    "C1 Sensibilité avancée bornée sur Route créée",
    "P5_12233",
    "V6_5_DEV_SUR_DER",
    True,
)

ALL_ACTIVE_VARIANTS: tuple[VariantSpec, ...] = (*MAIN_VARIANTS, BOUNDED_VARIANT)

STRATIFIED_KEYS: tuple[str, ...] = (
    "N3-HMI",
    "N3-HOI",
    "N3-ROI",
    "N3-HEI",
    "N4-HEMI",
    "N4-HMOR",
    "N5-HMEOR",
    "N5-HMORI",
    "N6-HMEOIR",
    "N6-HEMOIR",
)

FOCUS_3J_6J_KEYS: tuple[str, ...] = ("N3-HMI", "N3-HOI", "N3-ROI", "N3-HEI", "N6-HMEOIR")


def _worker_init() -> None:
    load_all_effects()


def _make_cfg(
    variant: VariantSpec,
    peuples: tuple[str, ...],
    exp_seed: int,
    rep_id: int,
    *,
    tile_profiles: tuple[tuple[str, str], ...] = (),
) -> GameConfig:
    return GameConfig(
        mode=4,
        n_players=len(peuples),
        peuples=peuples,
        exp_seed=exp_seed,
        rep_id=rep_id,
        profil_piste=variant.profil_piste,
        tactique_profile=variant.tactique_profile,
        bounded_advance_on_new_route=variant.bounded_advance_on_new_route,
        tile_profiles=tile_profiles,
    )


def _run_b2_game_record(
    variant: VariantSpec,
    assise_key: str,
    peuples: tuple[str, ...],
    exp_seed: int,
    rep_id: int,
    *,
    tile_profiles: tuple[tuple[str, str], ...] = (),
    record_ockham: bool = True,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    cfg = _make_cfg(variant, peuples, exp_seed, rep_id, tile_profiles=tile_profiles)
    state = GameState(cfg)
    trk = TelemetryTracker()
    aud = V64DecisionAuditRecorder() if record_ockham else None
    go = play_game_b2(state, telemetry=trk, on_decision=aud)
    s = trk.summary()
    n = cfg.n_players
    arbres_p1 = sum(state.get_parcel_arbres(r, 1) for r in range(n)) if cfg.p_max == 5 else 0
    acts = trk.tile_activations
    rec = {
        "vid": variant.vid,
        "assise_key": assise_key,
        "n_players": n,
        "has_oiseau": "O" in peuples,
        "has_r7": "R7" in cfg.lisiere_slots,
        "has_g2": "G2" in cfg.lisiere_slots,
        "has_g9": "G9" in cfg.lisiere_slots,
        "rep_id": rep_id,
        "tour_fin": go.tour_fin,
        "cause_fin": go.cause_fin,
        "score_arbres": go.score_arbres,
        "ratio_arbres": go.ratio_arbres,
        "arbres_communs_fin": trk.arbres_communs_fin,
        "ratio_arbres_communs": trk.ratio_arbres_communs,
        "ratio_communs_base10": trk.arbres_communs_fin / float(10 * n),
        "arbres_p1_fin": arbres_p1,
        "fiddliness_ratio": s.fiddliness_ratio,
        "total_physical_ops": s.total_physical_ops,
        "total_player_decisions": s.total_player_decisions,
        "ratissage_entered": 1 if trk.ok_ratissage_entries_6_3 > 0 else 0,
        "ratissage_entries": trk.ok_ratissage_entries_6_3,
        "first_ratissage_tour": trk.first_ratissage_tour,
        "act1_reached": trk.act1_reached,
        "power_tokens_end_act1": trk.power_tokens_end_act1,
        "blue_tokens_end_act1": trk.blue_tokens_end_act1,
        "power_tokens_end_game": trk.power_tokens_end_game,
        "blue_tokens_end_game": trk.blue_tokens_end_game,
        "void_strikes": trk.void_strikes,
        "duel_blocks_leave": trk.duel_blocks_leave,
        "duel_blocks_enter": trk.duel_blocks_enter,
        "bourbier_blocks": trk.bourbier_blocks,
        "r7_turns_at_rank1": trk.r7_turns_at_rank1,
        "r7_rank1_reversals": trk.r7_rank1_reversals,
        "r7_other_reversals": trk.r7_other_reversals,
        "act_R7": int(acts.get("R7", 0)),
        "act_G2": int(acts.get("G2", 0)),
        "act_G7": int(acts.get("G7", 0)),
        "act_G9": int(acts.get("G9", 0)),
        "act_G12": int(acts.get("G12", 0)),
        "mem_debt": s.mem_debt_score,
    }
    return rec, (aud.to_compact_dict() if aud is not None else None)


def _worker_b2_chunk(args: tuple[Any, ...]) -> dict[str, Any]:
    assise_chunk, variants, exp_seed, rep_ids, tile_profiles, record_ockham = args
    rows_by_vid: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in variants}
    auds_by_vid: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in variants}
    for assise_key, peuples in assise_chunk:
        for rep_id in rep_ids:
            for v in variants:
                rec, aud = _run_b2_game_record(
                    v,
                    assise_key,
                    peuples,
                    exp_seed,
                    rep_id,
                    tile_profiles=tile_profiles,
                    record_ockham=record_ockham,
                )
                rows_by_vid[v.vid].append(rec)
                if aud is not None:
                    auds_by_vid[v.vid].append(aud)
    merged_auds = {
        vid: merge_v64_ockham_audits(alst) for vid, alst in auds_by_vid.items() if alst
    }
    return {"rows_by_vid": rows_by_vid, "merged_auds": merged_auds}


def _worker_b3_task(args: tuple[Any, ...]) -> dict[str, Any]:
    assise_key, peuples, exp_seed, rep_id, variants = args
    b2_rows: list[dict[str, Any]] = []
    b3_rows: list[dict[str, Any]] = []
    b3_auds: dict[str, dict[str, Any]] = {}
    for v in variants:
        rec_b2, _ = _run_b2_game_record(
            v, assise_key, peuples, exp_seed, rep_id, record_ockham=False
        )
        b2_rows.append(rec_b2)
        cfg = _make_cfg(v, peuples, exp_seed, rep_id)
        st3 = GameState(cfg)
        trk3 = TelemetryTracker()
        aud3 = V64DecisionAuditRecorder()
        go3 = play_game_b3(
            st3,
            n_determinizations=2,
            max_candidates=3,
            horizon_turns=1,
            telemetry=trk3,
            on_decision=aud3,
        )
        s3 = trk3.summary()
        b3_rows.append(
            {
                "vid": v.vid,
                "assise_key": assise_key,
                "n_players": cfg.n_players,
                "rep_id": rep_id,
                "tour_fin": go3.tour_fin,
                "cause_fin": go3.cause_fin,
                "score_arbres": go3.score_arbres,
                "ratio_arbres": go3.ratio_arbres,
                "ratio_arbres_communs": trk3.ratio_arbres_communs,
                "fiddliness_ratio": s3.fiddliness_ratio,
                "ratissage_entered": 1 if trk3.ok_ratissage_entries_6_3 > 0 else 0,
                "power_tokens_end_act1": trk3.power_tokens_end_act1,
                "act1_reached": trk3.act1_reached,
                "mem_debt": s3.mem_debt_score,
            }
        )
        b3_auds[v.vid] = aud3.to_compact_dict()
    return {"b2_rows": b2_rows, "b3_rows": b3_rows, "b3_auds": b3_auds}


def _worker_forks_task(args: tuple[Any, ...]) -> list[dict[str, Any]]:
    assise_key, peuples, exp_seed, rep_id, variants = args
    out: list[dict[str, Any]] = []
    for v in variants:
        cfg = _make_cfg(v, peuples, exp_seed, rep_id)
        cf = run_v6_4_causal_forks_on_config(
            cfg,
            target_tour=2,
            is_b2=True,
            n_selection_rollouts=2,
            n_eval_rollouts=3,
            fork_families=("CORE_2_1_2_2", "FURTIVITE_SENTINELLES", "EVEIL_A_PLUS_1"),
        )
        out.append(
            {
                "vid": v.vid,
                "assise_key": assise_key,
                "rep_id": rep_id,
                "has_2_1": cf.has_2_1_anchor,
                "dv_2_1_b0": cf.delta_v_2_1_b2_vs_b0,
                "has_2_1_reve": cf.has_2_1_reve_fork,
                "dv_2_1_reve": cf.delta_v_2_1_reve,
                "has_furt_rp": cf.has_furt_rive_piege_fork,
                "dv_furt_rp": cf.delta_v_furt_rive_piege,
                "has_furt_rs": cf.has_furt_rive_sabotage_fork,
                "dv_furt_rs": cf.delta_v_furt_rive_sabotage,
                "has_6_1_enrac": cf.has_6_1_enracinement_fork,
                "dv_6_1_enrac": cf.delta_v_6_1_enracinement,
                "has_gpari": cf.has_2_2_gardien_pari_fork,
                "dv_gpari": cf.delta_v_2_2_gardien_pari,
            }
        )
    return out


def _chunk_list(items: list[Any], n_chunks: int) -> list[list[Any]]:
    if not items:
        return []
    k = max(1, min(n_chunks, len(items)))
    chunks: list[list[Any]] = [[] for _ in range(k)]
    for i, item in enumerate(items):
        chunks[i % k].append(item)
    return chunks


def _mean(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def _ci95(vals: list[float]) -> float:
    n = len(vals)
    if n <= 1:
        return 0.0
    m = sum(vals) / n
    var = sum((x - m) ** 2 for x in vals) / (n - 1)
    return 1.96 * math.sqrt(var / n)


def _cvar20(vals: list[float]) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    k = max(1, math.ceil(0.20 * len(s)))
    return sum(s[:k]) / k


def _extract_sabotage_split(ockham_summary: dict[str, Any]) -> dict[str, Any]:
    sab = (ockham_summary.get("v64_internal_dilemmas") or {}).get("sabotage_cible_3_2")
    if not sab:
        return {"n": 0, "refroidir_pct": None, "reculer_pct": None}
    counts = sab.get("distribution", {})
    n_tot = int(sab.get("n_decisions", 0))
    ref_c = int(counts.get("REFROIDIR_ROUGE", 0))
    rec_c = int(counts.get("RECULER_MOBILE", 0))
    return {
        "n": n_tot,
        "refroidir_pct": round(100.0 * ref_c / n_tot, 2) if n_tot else None,
        "reculer_pct": round(100.0 * rec_c / n_tot, 2) if n_tot else None,
    }


def _summarize_b2_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n_games = len(rows)
    assert n_games > 0
    mem_debt_total = sum(int(r["mem_debt"]) for r in rows)
    assert mem_debt_total == 0, f"Dette mémoire détectée : {mem_debt_total}"

    ratios = [float(r["ratio_arbres"]) for r in rows]
    comm_ratios = [float(r["ratio_arbres_communs"]) for r in rows]
    comm_b10 = [float(r["ratio_communs_base10"]) for r in rows]
    fidd = [float(r["fiddliness_ratio"]) for r in rows]
    ops = [float(r["total_physical_ops"]) for r in rows]
    decs = [float(r["total_player_decisions"]) for r in rows]
    tours = [float(r["tour_fin"]) for r in rows]
    rat_ent = [float(r["ratissage_entered"]) for r in rows]
    rat_cnt = [float(r["ratissage_entries"]) for r in rows]
    rat_tours = [float(r["first_ratissage_tour"]) for r in rows if int(r["first_ratissage_tour"]) > 0]

    act1_rows = [r for r in rows if int(r["act1_reached"]) == 1]
    red_act1 = [float(r["power_tokens_end_act1"]) for r in act1_rows]
    blue_act1 = [float(r["blue_tokens_end_act1"]) for r in act1_rows]
    red_end = [float(r["power_tokens_end_game"]) for r in rows]
    blue_end = [float(r["blue_tokens_end_game"]) for r in rows]

    t8_pct = 100.0 * sum(1 for r in rows if r["cause_fin"] == CAUSE_TOUR_8) / n_games
    som_pct = 100.0 * sum(1 for r in rows if r["cause_fin"] == CAUSE_REVE_RANG_1) / n_games
    ev_pct = 100.0 * sum(1 for r in rows if r["cause_fin"] == CAUSE_REVEIL_GARDIENS) / n_games

    by_n: dict[str, dict[str, Any]] = {}
    for np_i in (3, 4, 5, 6):
        sub = [r for r in rows if int(r["n_players"]) == np_i]
        if sub:
            sr = [float(x["ratio_arbres"]) for x in sub]
            sc = [float(x["ratio_arbres_communs"]) for x in sub]
            by_n[f"{np_i}J"] = {
                "n_games": len(sub),
                "survie_pct": round(100.0 * _mean(sr), 2),
                "survie_ci95": round(100.0 * _ci95(sr), 2),
                "survie_comm4_pct": round(100.0 * _mean(sc), 2),
                "cvar20_pct": round(100.0 * _cvar20(sr), 2),
                "sommeil_pct": round(100.0 * sum(1 for x in sub if x["cause_fin"] == CAUSE_REVE_RANG_1) / len(sub), 2),
                "eveil_pct": round(100.0 * sum(1 for x in sub if x["cause_fin"] == CAUSE_REVEIL_GARDIENS) / len(sub), 2),
                "ratissage_pct": round(100.0 * _mean([float(x["ratissage_entered"]) for x in sub]), 2),
                "fiddliness": round(_mean([float(x["fiddliness_ratio"]) for x in sub]), 3),
            }

    o_yes = [r for r in rows if bool(r["has_oiseau"])]
    o_no = [r for r in rows if not bool(r["has_oiseau"])]
    r7_rows = [r for r in rows if bool(r["has_r7"])]
    r7_rk1_rows = [r for r in r7_rows if int(r["r7_turns_at_rank1"]) > 0]
    g2_rows = [r for r in rows if bool(r["has_g2"])]
    g9_rows = [r for r in rows if bool(r["has_g9"])]

    gap_6_3 = (
        round(by_n["6J"]["survie_pct"] - by_n["3J"]["survie_pct"], 2)
        if ("6J" in by_n and "3J" in by_n)
        else 0.0
    )
    gap_6_3_comm = (
        round(by_n["6J"]["survie_comm4_pct"] - by_n["3J"]["survie_comm4_pct"], 2)
        if ("6J" in by_n and "3J" in by_n)
        else 0.0
    )

    return {
        "n_games": n_games,
        "mem_debt_total": mem_debt_total,
        "survie_globale_pct": round(100.0 * _mean(ratios), 2),
        "survie_globale_ci95": round(100.0 * _ci95(ratios), 2),
        "survie_comm4_pct": round(100.0 * _mean(comm_ratios), 2),
        "survie_comm4_ci95": round(100.0 * _ci95(comm_ratios), 2),
        "survie_comm4_base10_pct": round(100.0 * _mean(comm_b10), 2),
        "arbres_p1_fin_par_rayon": round(_mean([float(r["arbres_p1_fin"]) / float(r["n_players"]) for r in rows]), 3),
        "cvar20_globale_pct": round(100.0 * _cvar20(ratios), 2),
        "cvar20_comm4_pct": round(100.0 * _cvar20(comm_ratios), 2),
        "gap_6j_3j_pts": gap_6_3,
        "gap_6j_3j_comm4_pts": gap_6_3_comm,
        "fiddliness_ratio": round(_mean(fidd), 3),
        "mean_physical_ops": round(_mean(ops), 1),
        "mean_player_decisions": round(_mean(decs), 1),
        "ops_per_decision_global": round(sum(ops) / max(1.0, sum(decs)), 3),
        "ratissage_pct": round(100.0 * _mean(rat_ent), 2),
        "mean_ratissage_entries": round(_mean(rat_cnt), 3),
        "mean_first_ratissage_tour": round(_mean(rat_tours), 2) if rat_tours else None,
        "red_end_act1": round(_mean(red_act1), 2),
        "red_end_act1_per_player": round(
            _mean([float(r["power_tokens_end_act1"]) / float(r["n_players"]) for r in act1_rows]), 2
        ),
        "blue_end_act1": round(_mean(blue_act1), 2),
        "red_end_game": round(_mean(red_end), 2),
        "blue_end_game": round(_mean(blue_end), 2),
        "fin_tour8_pct": round(t8_pct, 2),
        "fin_sommeil_pct": round(som_pct, 2),
        "fin_eveil_pct": round(ev_pct, 2),
        "mean_tour_fin": round(_mean(tours), 2),
        "mean_void_strikes": round(_mean([float(r["void_strikes"]) for r in rows]), 2),
        "mean_duel_blocks_leave": round(_mean([float(r["duel_blocks_leave"]) for r in rows]), 2),
        "mean_duel_blocks_enter": round(_mean([float(r["duel_blocks_enter"]) for r in rows]), 2),
        "mean_bourbier_blocks": round(_mean([float(r["bourbier_blocks"]) for r in rows]), 3),
        "oiseau_impact": {
            "with_O_survie_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in o_yes]), 2),
            "without_O_survie_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in o_no]), 2),
            "delta_O_pts": round(
                100.0 * (_mean([float(x["ratio_arbres"]) for x in o_yes]) - _mean([float(x["ratio_arbres"]) for x in o_no])),
                2,
            ),
            "with_O_sommeil_pct": round(
                100.0 * sum(1 for x in o_yes if x["cause_fin"] == CAUSE_REVE_RANG_1) / max(1, len(o_yes)), 2
            ),
            "without_O_sommeil_pct": round(
                100.0 * sum(1 for x in o_no if x["cause_fin"] == CAUSE_REVE_RANG_1) / max(1, len(o_no)), 2
            ),
        },
        "r7_diagnostics": {
            "n_games_with_r7": len(r7_rows),
            "pct_games_r7_reaches_rk1": round(100.0 * len(r7_rk1_rows) / max(1, len(r7_rows)), 2),
            "mean_r7_turns_at_rk1": round(_mean([float(x["r7_turns_at_rank1"]) for x in r7_rows]), 2),
            "mean_r7_rk1_reversals": round(_mean([float(x["r7_rank1_reversals"]) for x in r7_rows]), 2),
            "mean_r7_other_reversals": round(_mean([float(x["r7_other_reversals"]) for x in r7_rows]), 2),
            "mean_r7_activations": round(_mean([float(x["act_R7"]) for x in r7_rows]), 2),
            "survie_when_r7_rk1_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in r7_rk1_rows]), 2)
            if r7_rk1_rows
            else None,
            "survie_when_r7_not_rk1_pct": round(
                100.0 * _mean([float(x["ratio_arbres"]) for x in r7_rows if int(x["r7_turns_at_rank1"]) == 0]),
                2,
            )
            if len(r7_rows) > len(r7_rk1_rows)
            else None,
        },
        "tile_activations_when_present": {
            "G2": round(_mean([float(x["act_G2"]) for x in g2_rows]), 2),
            "G9": round(_mean([float(x["act_G9"]) for x in g9_rows]), 2),
            "R7": round(_mean([float(x["act_R7"]) for x in r7_rows]), 2),
        },
        "by_n": by_n,
    }


def _paired_deltas_vs_ref(
    ref_rows: list[dict[str, Any]], cand_rows: list[dict[str, Any]]
) -> dict[str, Any]:
    ref_map = {(r["assise_key"], int(r["rep_id"])): r for r in ref_rows}
    d_glob: list[float] = []
    d_comm: list[float] = []
    d_fidd: list[float] = []
    d_rat: list[float] = []
    d_som: list[float] = []
    d_red1: list[float] = []
    for c in cand_rows:
        key = (c["assise_key"], int(c["rep_id"]))
        if key not in ref_map:
            continue
        r = ref_map[key]
        d_glob.append(100.0 * (float(c["ratio_arbres"]) - float(r["ratio_arbres"])))
        d_comm.append(100.0 * (float(c["ratio_arbres_communs"]) - float(r["ratio_arbres_communs"])))
        d_fidd.append(float(c["fiddliness_ratio"]) - float(r["fiddliness_ratio"]))
        d_rat.append(100.0 * (float(c["ratissage_entered"]) - float(r["ratissage_entered"])))
        d_som.append(
            100.0
            * (
                (1.0 if c["cause_fin"] == CAUSE_REVE_RANG_1 else 0.0)
                - (1.0 if r["cause_fin"] == CAUSE_REVE_RANG_1 else 0.0)
            )
        )
        if int(c["act1_reached"]) == 1 and int(r["act1_reached"]) == 1:
            d_red1.append(float(c["power_tokens_end_act1"]) - float(r["power_tokens_end_act1"]))
    return {
        "n_pairs": len(d_glob),
        "delta_survie_glob_pts": round(_mean(d_glob), 2),
        "delta_survie_glob_ci95": round(_ci95(d_glob), 2),
        "delta_survie_comm4_pts": round(_mean(d_comm), 2),
        "delta_survie_comm4_ci95": round(_ci95(d_comm), 2),
        "delta_fiddliness": round(_mean(d_fidd), 3),
        "delta_fiddliness_ci95": round(_ci95(d_fidd), 3),
        "delta_ratissage_pts": round(_mean(d_rat), 2),
        "delta_sommeil_pts": round(_mean(d_som), 2),
        "delta_red_end_act1": round(_mean(d_red1), 2),
    }


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")


def _run_pool_b2(
    assises_subset: list[tuple[str, tuple[str, ...]]],
    variants: tuple[VariantSpec, ...],
    exp_seed: int,
    rep_ids: list[int],
    *,
    tile_profiles: tuple[tuple[str, str], ...],
    record_ockham: bool,
    workers: int,
) -> dict[str, Any]:
    chunks = _chunk_list(assises_subset, workers * 8)
    tasks = [
        (ch, variants, exp_seed, rep_ids, tile_profiles, record_ockham) for ch in chunks
    ]
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=workers, initializer=_worker_init) as pool:
        parts = pool.map(_worker_b2_chunk, tasks)
    rows_by_vid: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in variants}
    aud_parts: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in variants}
    for part in parts:
        for vid, rlist in part["rows_by_vid"].items():
            rows_by_vid[vid].extend(rlist)
        for vid, md in part["merged_auds"].items():
            aud_parts[vid].append(md)
    merged_auds = {
        vid: merge_v64_ockham_audits(alst) for vid, alst in aud_parts.items() if alst
    }
    return {"rows_by_vid": rows_by_vid, "merged_auds": merged_auds}


def _get_loo_assises_for_slot(slot_id: str) -> list[tuple[str, tuple[str, ...]]]:
    pool_a: list[tuple[str, tuple[str, ...]]] = []
    for a in enumerate_197_canonical_assises():
        cfg_p = GameConfig(mode=4, n_players=a.n_players, peuples=a.peuples)
        if slot_id in cfg_p.lisiere_slots:
            pool_a.append((a.key, a.peuples))
    step = max(1, len(pool_a) // 40)
    return pool_a[::step][:40]


def cmd_bloc_a(shards_dir: Path, rep: int, half: int, workers: int) -> None:
    t0 = time.perf_counter()
    all_197 = [(a.key, a.peuples) for a in enumerate_197_canonical_assises()]
    subset = all_197[half::2]
    res = _run_pool_b2(
        subset,
        MAIN_VARIANTS,
        SEED_ACTIVE,
        [rep],
        tile_profiles=(),
        record_ockham=True,
        workers=workers,
    )
    out = shards_dir / f"bloc_a_r{rep}_h{half}.json"
    _save_json(out, res)
    print(f"[bloc_a r={rep} h={half}] {len(subset)}x5 games done in {time.perf_counter()-t0:.1f}s -> {out}", flush=True)


def cmd_bloc_a_bounded(shards_dir: Path, reps: int, workers: int) -> None:
    t0 = time.perf_counter()
    all_197 = [(a.key, a.peuples) for a in enumerate_197_canonical_assises()]
    res = _run_pool_b2(
        all_197,
        (BOUNDED_VARIANT,),
        SEED_ACTIVE,
        list(range(reps)),
        tile_profiles=(),
        record_ockham=True,
        workers=workers,
    )
    out = shards_dir / "bloc_a_bounded.json"
    _save_json(out, res)
    print(f"[bloc_a_bounded] 197x{reps} games done in {time.perf_counter()-t0:.1f}s -> {out}", flush=True)


def cmd_bloc_b(shards_dir: Path, reps: int, workers: int) -> None:
    t0 = time.perf_counter()
    all_197 = [(a.key, a.peuples) for a in enumerate_197_canonical_assises()]
    res = _run_pool_b2(
        all_197,
        MAIN_VARIANTS,
        SEED_NEUTRAL,
        list(range(reps)),
        tile_profiles=NEUTRE_30,
        record_ockham=False,
        workers=workers,
    )
    out = shards_dir / "bloc_b_neutral.json"
    _save_json(out, res)
    print(f"[bloc_b] 197x{reps}x5 neutral games done in {time.perf_counter()-t0:.1f}s -> {out}", flush=True)


def cmd_bloc_c_b3(shards_dir: Path, rep_start: int, rep_end: int, workers: int) -> None:
    t0 = time.perf_counter()
    assise_by_key = {a.key: a.peuples for a in enumerate_197_canonical_assises()}
    tasks = [
        (ak, assise_by_key[ak], SEED_B3, r_i, MAIN_VARIANTS)
        for ak in STRATIFIED_KEYS
        for r_i in range(rep_start, rep_end)
    ]
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=workers, initializer=_worker_init) as pool:
        parts = pool.map(_worker_b3_task, tasks)
    b2_rows = [r for p in parts for r in p["b2_rows"]]
    b3_rows = [r for p in parts for r in p["b3_rows"]]
    b3_auds_by_vid: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in MAIN_VARIANTS}
    for p in parts:
        for vid, ad in p["b3_auds"].items():
            b3_auds_by_vid[vid].append(ad)
    merged_b3_auds = {vid: merge_v64_ockham_audits(al) for vid, al in b3_auds_by_vid.items()}
    out = shards_dir / f"bloc_c_b3_r{rep_start}_{rep_end}.json"
    _save_json(out, {"b2_rows": b2_rows, "b3_rows": b3_rows, "merged_b3_auds": merged_b3_auds})
    print(
        f"[bloc_c_b3 r={rep_start}..{rep_end}] {len(b3_rows)} B3 games done in {time.perf_counter()-t0:.1f}s -> {out}",
        flush=True,
    )


def cmd_bloc_c_forks(shards_dir: Path, reps: int, workers: int) -> None:
    t0 = time.perf_counter()
    assise_by_key = {a.key: a.peuples for a in enumerate_197_canonical_assises()}
    tasks = [
        (ak, assise_by_key[ak], SEED_B3, r_i, MAIN_VARIANTS)
        for ak in STRATIFIED_KEYS
        for r_i in range(reps)
    ]
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=workers, initializer=_worker_init) as pool:
        parts = pool.map(_worker_forks_task, tasks)
    fork_rows = [row for part in parts for row in part]
    out = shards_dir / "bloc_c_forks.json"
    _save_json(out, {"fork_rows": fork_rows})
    print(f"[bloc_c_forks] {len(fork_rows)} fork probes done in {time.perf_counter()-t0:.1f}s -> {out}", flush=True)


def cmd_bloc_d_loo(shards_dir: Path, slot_id: str, reps: int, workers: int) -> None:
    """Exécute uniquement la moitié OFF (slot=NEUTRE) sur les mêmes graines SEED_ACTIVE que bloc_a !"""
    t0 = time.perf_counter()
    chosen = _get_loo_assises_for_slot(slot_id)
    res = _run_pool_b2(
        chosen,
        MAIN_VARIANTS,
        SEED_ACTIVE,
        list(range(reps)),
        tile_profiles=((slot_id, "NEUTRE"),),
        record_ockham=False,
        workers=workers,
    )
    out = shards_dir / f"bloc_d_loo_{slot_id}.json"
    _save_json(out, {"slot_id": slot_id, "assises": [k for k, _ in chosen], "off_rows_by_vid": res["rows_by_vid"]})
    print(
        f"[bloc_d_loo {slot_id}] {len(chosen)}x{reps}x5 OFF games done in {time.perf_counter()-t0:.1f}s -> {out}",
        flush=True,
    )


def cmd_bloc_e_focus(shards_dir: Path, reps: int, workers: int) -> None:
    """Renfort CRN apparié sur les 5 assises focales (N3-HMI, N3-HOI, N3-ROI, N3-HEI, N6-HMEOIR)."""
    t0 = time.perf_counter()
    assise_by_key = {a.key: a.peuples for a in enumerate_197_canonical_assises()}
    focus_list = [(ak, assise_by_key[ak]) for ak in FOCUS_3J_6J_KEYS]
    res = _run_pool_b2(
        focus_list,
        MAIN_VARIANTS,
        SEED_FOCUS,
        list(range(reps)),
        tile_profiles=(),
        record_ockham=False,
        workers=workers,
    )
    out = shards_dir / "bloc_e_focus.json"
    _save_json(out, res)
    print(f"[bloc_e_focus] 5x{reps}x5 focus games done in {time.perf_counter()-t0:.1f}s -> {out}", flush=True)


def cmd_merge(shards_dir: Path, out_path: Path) -> None:
    # 1. Charger Bloc A + Bloc A bounded
    active_rows: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in ALL_ACTIVE_VARIANTS}
    active_aud_parts: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in ALL_ACTIVE_VARIANTS}
    for p in sorted(shards_dir.glob("bloc_a_r*_h*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for vid, rlist in d["rows_by_vid"].items():
            active_rows[vid].extend(rlist)
        for vid, md in d["merged_auds"].items():
            active_aud_parts[vid].append(md)

    bnd_file = shards_dir / "bloc_a_bounded.json"
    if bnd_file.exists():
        d_b = json.loads(bnd_file.read_text(encoding="utf-8"))
        for vid, rlist in d_b["rows_by_vid"].items():
            active_rows[vid].extend(rlist)
        for vid, md in d_b["merged_auds"].items():
            active_aud_parts[vid].append(md)

    active_summary: dict[str, Any] = {}
    active_deltas_vs_v64: dict[str, Any] = {}
    active_ockham: dict[str, Any] = {}
    for v in ALL_ACTIVE_VARIANTS:
        if not active_rows[v.vid]:
            continue
        active_summary[v.vid] = _summarize_b2_rows(active_rows[v.vid])
        merged_o = merge_v64_ockham_audits(active_aud_parts[v.vid])
        sum_o = summarize_v64_ockham_audit(merged_o)
        int_d = sum_o.get("v64_internal_dilemmas") or {}
        eff_d = sum_o.get("tile_effect_dilemmas") or {}
        flagged_d = sum_o.get("flagged_false_dilemmas") or {}
        active_ockham[v.vid] = {
            "sabotage_cible_3_2": _extract_sabotage_split(sum_o),
            "oiseau_de_1_3": int_d.get("oiseau_de_1_3"),
            "mammifere_duel_2": int_d.get("mammifere_duel_2"),
            "false_dilemmas_internal": flagged_d.get("internal", []),
            "false_dilemmas_tile_effects": flagged_d.get("tile_effects", []),
            "internal": int_d,
            "tile_effects_focus": {
                k: eff_d.get(k)
                for k in ("BUG_DEVIATION_SYNAPTIQUE_3_2", "G2_ANACONDA", "G7_TAPIR", "G12_IBIJAU")
                if eff_d.get(k)
            },
        }
        if v.vid != "V6_4_REF":
            active_deltas_vs_v64[v.vid] = _paired_deltas_vs_ref(
                active_rows["V6_4_REF"], active_rows[v.vid]
            )
    c1_vs_bounded_delta = (
        _paired_deltas_vs_ref(active_rows["C1_1ARBRE"], active_rows["C1_BOUNDED"])
        if active_rows["C1_BOUNDED"]
        else {}
    )

    # 2. Charger Bloc B (Neutre)
    neutral_summary: dict[str, Any] = {}
    neutral_deltas_vs_v64: dict[str, Any] = {}
    neu_file = shards_dir / "bloc_b_neutral.json"
    if neu_file.exists():
        d_n = json.loads(neu_file.read_text(encoding="utf-8"))
        n_rows = d_n["rows_by_vid"]
        for v in MAIN_VARIANTS:
            neutral_summary[v.vid] = _summarize_b2_rows(n_rows[v.vid])
        for v in MAIN_VARIANTS:
            if v.vid != "V6_4_REF":
                neutral_deltas_vs_v64[v.vid] = _paired_deltas_vs_ref(n_rows["V6_4_REF"], n_rows[v.vid])

    # 3. Charger Bloc C (B3 MCTS + Micro-forks)
    b2_strat: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in MAIN_VARIANTS}
    b3_strat: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in MAIN_VARIANTS}
    b3_aud_parts: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in MAIN_VARIANTS}
    for p in sorted(shards_dir.glob("bloc_c_b3_r*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for r in d["b2_rows"]:
            b2_strat[r["vid"]].append(r)
        for r in d["b3_rows"]:
            b3_strat[r["vid"]].append(r)
        for vid, md in d["merged_b3_auds"].items():
            b3_aud_parts[vid].append(md)

    forks_by_vid: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in MAIN_VARIANTS}
    fk_file = shards_dir / "bloc_c_forks.json"
    if fk_file.exists():
        d_f = json.loads(fk_file.read_text(encoding="utf-8"))
        for fr in d_f["fork_rows"]:
            forks_by_vid[fr["vid"]].append(fr)

    b3_summary: dict[str, Any] = {}
    for v in MAIN_VARIANTS:
        b2r = b2_strat[v.vid]
        b3r = b3_strat[v.vid]
        if not b3r:
            continue
        assert sum(int(x["mem_debt"]) for x in b3r) == 0
        b2_map = {(x["assise_key"], int(x["rep_id"])): x for x in b2r}
        d_surv = [
            100.0 * (float(x["ratio_arbres"]) - float(b2_map[(x["assise_key"], int(x["rep_id"]))]["ratio_arbres"]))
            for x in b3r
        ]
        b2_som = 100.0 * sum(1 for x in b2r if x["cause_fin"] == CAUSE_REVE_RANG_1) / len(b2r)
        b3_som = 100.0 * sum(1 for x in b3r if x["cause_fin"] == CAUSE_REVE_RANG_1) / len(b3r)
        b2_ev = 100.0 * sum(1 for x in b2r if x["cause_fin"] == CAUSE_REVEIL_GARDIENS) / len(b2r)
        b3_ev = 100.0 * sum(1 for x in b3r if x["cause_fin"] == CAUSE_REVEIL_GARDIENS) / len(b3r)

        by_focus: dict[str, Any] = {}
        for ak in FOCUS_3J_6J_KEYS:
            s2 = [x for x in b2r if x["assise_key"] == ak]
            s3 = [x for x in b3r if x["assise_key"] == ak]
            by_focus[ak] = {
                "n": len(s3),
                "b2_survie_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in s2]), 2),
                "b3_survie_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in s3]), 2),
                "b2_sommeil_pct": round(100.0 * sum(1 for x in s2 if x["cause_fin"] == CAUSE_REVE_RANG_1) / max(1, len(s2)), 2),
                "b3_sommeil_pct": round(100.0 * sum(1 for x in s3 if x["cause_fin"] == CAUSE_REVE_RANG_1) / max(1, len(s3)), 2),
            }

        b3_ock = summarize_v64_ockham_audit(merge_v64_ockham_audits(b3_aud_parts[v.vid]))
        f_rows = forks_by_vid[v.vid]

        def _fstat(fk: str, vk: str, flist: list[dict[str, Any]] = f_rows) -> dict[str, Any]:
            vs = [float(x[vk]) for x in flist if bool(x[fk])]
            return {"n": len(vs), "mean_dv": round(_mean(vs), 4), "ci95": round(_ci95(vs), 4)}

        b3_summary[v.vid] = {
            "n_games": len(b3r),
            "b2_strat_survie_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in b2r]), 2),
            "b3_strat_survie_pct": round(100.0 * _mean([float(x["ratio_arbres"]) for x in b3r]), 2),
            "delta_b3_minus_b2_survie_pts": round(_mean(d_surv), 2),
            "delta_b3_minus_b2_survie_ci95": round(_ci95(d_surv), 2),
            "b2_strat_sommeil_pct": round(b2_som, 2),
            "b3_strat_sommeil_pct": round(b3_som, 2),
            "delta_b3_minus_b2_sommeil_pts": round(b3_som - b2_som, 2),
            "b2_strat_eveil_pct": round(b2_ev, 2),
            "b3_strat_eveil_pct": round(b3_ev, 2),
            "b3_fiddliness": round(_mean([float(x["fiddliness_ratio"]) for x in b3r]), 3),
            "b3_sabotage_cible_3_2": _extract_sabotage_split(b3_ock),
            "focus_assises": by_focus,
            "micro_forks": {
                "dv_2_1_vs_b0": _fstat("has_2_1", "dv_2_1_b0"),
                "dv_2_1_reve": _fstat("has_2_1_reve", "dv_2_1_reve"),
                "dv_furt_rp": _fstat("has_furt_rp", "dv_furt_rp"),
                "dv_furt_rs": _fstat("has_furt_rs", "dv_furt_rs"),
                "dv_6_1_enrac": _fstat("has_6_1_enrac", "dv_6_1_enrac"),
                "dv_gpari": _fstat("has_gpari", "dv_gpari"),
            },
        }

    # 4. Charger Bloc D (LOO R7, G2, G9 apparié à Bloc A ON)
    loo_summary: dict[str, dict[str, Any]] = {}
    for slot_id in ("R7", "G2", "G9"):
        lf = shards_dir / f"bloc_d_loo_{slot_id}.json"
        if not lf.exists():
            continue
        d_l = json.loads(lf.read_text(encoding="utf-8"))
        loo_summary[slot_id] = {}
        for v in MAIN_VARIANTS:
            on_map = {(r["assise_key"], int(r["rep_id"])): r for r in active_rows[v.vid]}
            off_list = d_l["off_rows_by_vid"].get(v.vid, [])
            pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
            for roff in off_list:
                assert int(roff["mem_debt"]) == 0
                ron = on_map.get((roff["assise_key"], int(roff["rep_id"])))
                if ron is not None:
                    pairs.append((ron, roff))
            d_s = [100.0 * (float(a["ratio_arbres"]) - float(b["ratio_arbres"])) for a, b in pairs]
            d_c = [100.0 * (float(a["ratio_arbres_communs"]) - float(b["ratio_arbres_communs"])) for a, b in pairs]
            d_som = [
                100.0
                * (
                    (1.0 if a["cause_fin"] == CAUSE_REVE_RANG_1 else 0.0)
                    - (1.0 if b["cause_fin"] == CAUSE_REVE_RANG_1 else 0.0)
                )
                for a, b in pairs
            ]
            d_rat = [100.0 * (float(a["ratissage_entered"]) - float(b["ratissage_entered"])) for a, b in pairs]
            entry: dict[str, Any] = {
                "n_pairs": len(pairs),
                "delta_survie_pts": round(_mean(d_s), 2),
                "delta_survie_ci95": round(_ci95(d_s), 2),
                "delta_comm4_pts": round(_mean(d_c), 2),
                "delta_sommeil_pts": round(_mean(d_som), 2),
                "delta_ratissage_pts": round(_mean(d_rat), 2),
                "mean_activations": round(_mean([float(a[f"act_{slot_id}"]) for a, _ in pairs]), 2),
            }
            if slot_id == "R7":
                rk1_pairs = [(a, b) for a, b in pairs if int(a["r7_turns_at_rank1"]) > 0]
                entry["pct_pairs_rk1"] = round(100.0 * len(rk1_pairs) / max(1, len(pairs)), 2)
                entry["delta_survie_when_rk1_pts"] = (
                    round(_mean([100.0 * (float(a["ratio_arbres"]) - float(b["ratio_arbres"])) for a, b in rk1_pairs]), 2)
                    if rk1_pairs
                    else None
                )
                entry["mean_rk1_reversals_when_rk1"] = (
                    round(_mean([float(a["r7_rank1_reversals"]) for a, _ in rk1_pairs]), 2)
                    if rk1_pairs
                    else None
                )
            loo_summary[slot_id][v.vid] = entry

    # 5. Charger Bloc E (Focus assises 20 reps + Bloc A)
    focus_summary: dict[str, dict[str, Any]] = {}
    foc_file = shards_dir / "bloc_e_focus.json"
    foc_rows_by_vid: dict[str, list[dict[str, Any]]] = {v.vid: [] for v in MAIN_VARIANTS}
    if foc_file.exists():
        d_e = json.loads(foc_file.read_text(encoding="utf-8"))
        for vid, rl in d_e["rows_by_vid"].items():
            foc_rows_by_vid[vid].extend(rl)
    for v in MAIN_VARIANTS:
        combined = [r for r in active_rows[v.vid] if r["assise_key"] in FOCUS_3J_6J_KEYS] + foc_rows_by_vid[v.vid]
        focus_summary[v.vid] = {}
        for ak in FOCUS_3J_6J_KEYS:
            sub = [r for r in combined if r["assise_key"] == ak]
            if not sub:
                continue
            sr = [float(x["ratio_arbres"]) for x in sub]
            sc = [float(x["ratio_arbres_communs"]) for x in sub]
            focus_summary[v.vid][ak] = {
                "n_games": len(sub),
                "survie_pct": round(100.0 * _mean(sr), 2),
                "survie_ci95": round(100.0 * _ci95(sr), 2),
                "survie_comm4_pct": round(100.0 * _mean(sc), 2),
                "cvar20_pct": round(100.0 * _cvar20(sr), 2),
                "sommeil_pct": round(100.0 * sum(1 for x in sub if x["cause_fin"] == CAUSE_REVE_RANG_1) / len(sub), 2),
                "ratissage_pct": round(100.0 * _mean([float(x["ratissage_entered"]) for x in sub]), 2),
            }

    report = {
        "meta": {
            "variants": {
                v.vid: {
                    "label": v.label,
                    "profil_piste": v.profil_piste,
                    "tactique_profile": v.tactique_profile,
                    "bounded_advance_on_new_route": v.bounded_advance_on_new_route,
                }
                for v in ALL_ACTIVE_VARIANTS
            },
            "stratified_assises": list(STRATIFIED_KEYS),
            "focus_assises": list(FOCUS_3J_6J_KEYS),
        },
        "bloc_a_197_b2_active": active_summary,
        "bloc_a_paired_deltas_vs_v64": active_deltas_vs_v64,
        "bloc_a_c1_vs_c1_bounded_delta": c1_vs_bounded_delta,
        "bloc_a_ockham_active": active_ockham,
        "bloc_b_197_b2_neutral": neutral_summary,
        "bloc_b_neutral_deltas_vs_v64": neutral_deltas_vs_v64,
        "bloc_c_stratified_b3_and_forks": b3_summary,
        "bloc_d_loo_r7_g2_g9": loo_summary,
        "bloc_e_focus_assises_b2": focus_summary,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[MERGE] Saved complete comparative digest -> {out_path}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Banc comparatif CRN v6.4 vs candidats v6.5")
    parser.add_argument(
        "--stage",
        required=True,
        choices=(
            "bloc_a",
            "bloc_a_bounded",
            "bloc_b",
            "bloc_c_b3",
            "bloc_c_forks",
            "bloc_d_loo",
            "bloc_e_focus",
            "merge",
        ),
    )
    parser.add_argument("--shards-dir", type=Path, default=Path("/tmp/bench_v6_5_shards"))
    parser.add_argument("--rep", type=int, default=0)
    parser.add_argument("--half", type=int, default=0, choices=(0, 1))
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--rep-start", type=int, default=0)
    parser.add_argument("--rep-end", type=int, default=2)
    parser.add_argument("--slot", type=str, default="R7", choices=("R7", "G2", "G9"))
    parser.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 2))
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT_DIR / "data" / "digests" / "bench_v6_5_comparatif.json",
    )
    args = parser.parse_args()

    if args.stage == "bloc_a":
        cmd_bloc_a(args.shards_dir, args.rep, args.half, args.workers)
    elif args.stage == "bloc_a_bounded":
        cmd_bloc_a_bounded(args.shards_dir, args.reps, args.workers)
    elif args.stage == "bloc_b":
        cmd_bloc_b(args.shards_dir, args.reps, args.workers)
    elif args.stage == "bloc_c_b3":
        cmd_bloc_c_b3(args.shards_dir, args.rep_start, args.rep_end, args.workers)
    elif args.stage == "bloc_c_forks":
        cmd_bloc_c_forks(args.shards_dir, args.reps, args.workers)
    elif args.stage == "bloc_d_loo":
        cmd_bloc_d_loo(args.shards_dir, args.slot, args.reps, args.workers)
    elif args.stage == "bloc_e_focus":
        cmd_bloc_e_focus(args.shards_dir, args.reps, args.workers)
    elif args.stage == "merge":
        cmd_merge(args.shards_dir, args.out)


if __name__ == "__main__":
    main()
