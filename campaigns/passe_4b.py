"""Orchestrateur complet Passe 4B : retouches scellees, scan exact des 768 catalogues & 3 finalistes."""

from __future__ import annotations

import argparse
import itertools
import json
import math
import multiprocessing
import os
import random
import subprocess
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bots import AttentiveCoreAgent, make_agent
from campaigns.bifurcations import (
    _aggregate_vlp,
    _classify_choice,
    _eval_bifurcation_worker,
    _play_rest_of_turn,
    _TurnRecorderAgent,
)
from campaigns.experience_joueur_3ter import (
    _TILE_FAM_TO_MOT,
    MOT_FAMILIES,
    _ExperienceInstrumentedAgent,
    _is_twist_lived_on_time,
    _run_experience_chunk,
    _select_tables,
    _solve_ridge_cg,
    generate_balanced_catalogs,
)
from campaigns.referentiel import (
    MIRROR_CHECK_PAIR_IDS,
    MIRROR_CHECK_PAIR_IDS_FAST,
    run_referentiel_suite,
    write_referentiel_outputs,
)
from campaigns.scanner_temps_3b import (
    _assises_for_pairs,
    _chiral_diff,
    _chunk_list,
    _frontier_presence_pairs,
    _run_chunk,
    _summarize_duel,
    _summarize_solo,
)
from campaigns.stats import (
    benjamini_hochberg,
    cluster_ci95,
    compute_engine_bots_sha256,
    cvar20,
    empirical_bayes_shrink,
    percentile,
    t_crit_975,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CARD_PATRON,
    FACE_DOTATIONS,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    CoreAgent,
    CoreConfig,
    CoreState,
    PlayerObs,
    build_candidate_catalog,
    load_candidates_v9,
    own_frontier_slots,
    play_game,
)
from engine.core import list_legal_wave_targets

ROOT: Path = Path(__file__).resolve().parent.parent

ASSISE_BY_INDEX: dict[int, Any] = {
    int(a.index): a for a in ALL_394_ORIENTED_ASSISES
}

EXP_SEED_PASSE_4B = 20261219

RETOUCHED_6_PROFILES: tuple[str, ...] = (
    "G10:A",
    "R8:B",
    "R9:A",
    "R1:C",
    "M1:C",
    "R6:A",
)
RETOUCHED_6_SET: frozenset[str] = frozenset(RETOUCHED_6_PROFILES)
RETOUCHED_EXPLICIT_4: tuple[str, ...] = ("G10:A", "R8:B", "R9:A", "R1:C")
IMPACTED_5_FRONTIER_IDS: tuple[str, ...] = ("7", "9", "10", "11", "14")

LOCKED_21_PROFILES: dict[str, str] = {
    "G1": "B",
    "G2": "A",
    "G3": "A",
    "G4": "A",
    "G6": "A",
    "G7": "B",
    "R3": "A",
    "G8": "B",
    "R7": "C",
    "G9": "B",
    "R8": "B",
    "G11": "A",
    "G12": "C",
    "R9": "A",
    "R1": "C",
    "R2": "B",
    "G13": "A",
    "M2": "A",
    "G15": "A",
    "R6": "A",
    "M5": "B",
}

CERCLE_1_OPTIONS: dict[str, tuple[str, ...]] = {
    "R10": ("A", "B", "C"),
    "M3": ("B", "C"),
    "M4": ("A", "B"),
    "M1": ("B", "C"),
    "R4": ("A", "B"),
}

CERCLE_2_OPTIONS: dict[str, tuple[str, ...]] = {
    "G5": ("A", "B"),
    "G10": ("A", "B"),
    "G14": ("B", "C"),
    "R5": ("A", "B"),
}

AUTHOR_INITIAL_9: dict[str, str] = {
    "R10": "A",
    "M3": "B",
    "M4": "A",
    "M1": "C",
    "R4": "B",
    "G5": "A",
    "G10": "B",
    "G14": "C",
    "R5": "A",
}

PEUPLE_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")


def enumerate_768_catalogs() -> list[dict[str, str]]:
    """Enumere de facon deterministe les 768 catalogues (21 verrouillees + 9 reouvertes)."""
    c1_keys = tuple(CERCLE_1_OPTIONS.keys())
    c2_keys = tuple(CERCLE_2_OPTIONS.keys())
    c1_combos = list(itertools.product(*(CERCLE_1_OPTIONS[k] for k in c1_keys)))
    c2_combos = list(itertools.product(*(CERCLE_2_OPTIONS[k] for k in c2_keys)))
    catalogs: list[dict[str, str]] = []
    for c1_vals in c1_combos:
        for c2_vals in c2_combos:
            cat = dict(LOCKED_21_PROFILES)
            for k, v in zip(c1_keys, c1_vals):
                cat[k] = v
            for k, v in zip(c2_keys, c2_vals):
                cat[k] = v
            catalogs.append(cat)
    assert len(catalogs) == 768
    return catalogs


@dataclass
class _TargetedVolet2Agent(_ExperienceInstrumentedAgent):
    """Instrumente l'agentivite silencieuse uniquement sur les 6 profils retouches."""

    sa_target_set: frozenset[str] = RETOUCHED_6_SET

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_wave_target(obs, legal, is_wave1=is_wave1)
        seat = obs.observer_seat
        tour = obs.tour
        kind = chosen[0]
        if kind == "FORET":
            r, p = int(chosen[1]), int(chosen[2])
            self._mark_mot(seat, tour, "DUEL_DEFENSE")
            if obs.pieges(r, p) > 0:
                self._mark_mot(seat, tour, "PIEGE")
            if obs.insectes(r, p) > 0:
                self._mark_mot(seat, tour, "INSECTE")
            if obs.ground_alt(r, p) > 0:
                self._mark_mot(seat, tour, "ALTERATION")
        elif kind == "REVE":
            self._mark_mot(seat, tour, "REVE_TAMBOUR")
        elif kind == "FRONTIERE":
            sl_c = int(chosen[1])
            tid_c = obs.cfg.frontier_slots[sl_c]
            self._mark_mot(seat, tour, _TILE_FAM_TO_MOT.get(tid_c, "DUEL_DEFENSE"))

        if len(legal) >= 2 and obs.cfg.custom_catalog is not None:
            st = obs._st
            saved_salts = list(self.base._salts)
            try:
                for sl, tid in enumerate(obs.cfg.frontier_slots):
                    if st.slot_status[sl] != STATUS_ACTIVE:
                        continue
                    orig_spec = self.cat_specs[tid]
                    if orig_spec.effect_kind in ("ETALON", "NEUTRE"):
                        continue
                    parts = orig_spec.effect_kind.split("_", 2)
                    prof_key = f"{parts[0]}:{parts[1]}"
                    if prof_key not in self.sa_target_set:
                        continue
                    self.sa_checks[prof_key] = self.sa_checks.get(prof_key, 0) + 1
                    try:
                        self.cat_specs[tid] = replace(orig_spec, effect_kind="ETALON")
                        self.base._salts[:] = saved_salts
                        legal_cf = (
                            list_legal_wave_targets(st, seat, is_wave1=True)
                            if (
                                orig_spec.effect_kind == "M3_C_SENTINELLES_DES_CIMES"
                                and is_wave1
                            )
                            else legal
                        )
                        if chosen not in legal_cf:
                            self.sa_changes[prof_key] = (
                                self.sa_changes.get(prof_key, 0) + 1
                            )
                        else:
                            alt_choice = self.base.choose_wave_target(
                                PlayerObs(
                                    st,
                                    seat,
                                    obs.open_paravents,
                                    obs.blind_all_paravents,
                                ),
                                legal_cf,
                                is_wave1=is_wave1,
                            )
                            if alt_choice != chosen:
                                self.sa_changes[prof_key] = (
                                    self.sa_changes.get(prof_key, 0) + 1
                                )
                    finally:
                        self.cat_specs[tid] = orig_spec
            finally:
                self.base._salts[:] = saved_salts
        return chosen


def _run_targeted_volet2_chunk(
    task: tuple[
        list[tuple[int, dict[str, str]]],
        tuple[int, ...],
        str,
        str,
        int,
        bool,
    ],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cat_entries, a_indices, difficulty, bot_kind, exp_seed, is_mirror_check = task
    if is_mirror_check:
        return _run_experience_chunk(task)

    games_out: list[dict[str, Any]] = []
    for cat_idx, overrides in cat_entries:
        cat_specs = build_candidate_catalog(overrides)
        for a_idx in a_indices:
            assise = ALL_394_ORIENTED_ASSISES[a_idx]
            n = assise.n_players
            peuples = assise.peuples
            cfg = CoreConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=exp_seed,
                rep_id=cat_idx * 1000 + assise.pair_id,
                difficulty=difficulty,
                etalon=True,
                continue_after_early_victory=True,
                custom_catalog=cat_specs,
            )
            st = CoreState(cfg)
            base_ag = AttentiveCoreAgent()
            if bot_kind != "B2_BONNE_MUET":
                made = make_agent(bot_kind)
                if isinstance(made, AttentiveCoreAgent):
                    base_ag = made

            inst_ag = _TargetedVolet2Agent(
                base=base_ag,
                cat_specs=cat_specs,
                sa_checks={},
                sa_changes={},
                bandeau_counts={},
                choice_buckets={},
                choice_n={},
                choice_ties={},
                mot_masks=[{} for _ in range(n)],
                sa_target_set=RETOUCHED_6_SET,
            )
            go = play_game(st, inst_ag, check_invariants=True)
            errs = st.audit_invariants()
            if errs:
                raise AssertionError(f"Invariant viole (cat={cat_idx}): {errs}")

            m = st.metrics
            snap = m.ed_snapshot
            if snap is not None:
                score_pct = 100.0 * float(snap["ratio_arbres"])
                ed_tfin = int(snap["tour_fin"])
                bga_pt = float(snap["bga_pauses"]) / float(max(1, ed_tfin))
                cause = str(snap["cause_fin"])
                built_map = snap["tile_built_by_id"]
                build_t_map = snap["tile_first_build_turn_by_id"]
                mat_acts_map = snap["tile_material_acts_by_id"]
                mat_mask_map = snap["tile_material_turn_mask_by_id"]
                sl_status = snap["slot_status"]
            else:
                score_pct = 100.0 * go.ratio_arbres
                ed_tfin = go.tour_fin
                bga_pt = float(m.bga_pauses) / float(max(1, ed_tfin))
                cause = go.cause_fin
                built_map = m.tile_built_by_id
                build_t_map = m.tile_first_build_turn_by_id
                mat_acts_map = m.tile_material_acts_by_id
                mat_mask_map = m.tile_material_turn_mask_by_id
                sl_status = st.slot_status

            turn_mask_cap = (1 << ed_tfin) - 1
            active_slots: dict[str, tuple[int, int, int, int, int, int]] = {}
            for sl, tid in enumerate(cfg.frontier_slots):
                pid = overrides[tid]
                prof_key = f"{tid}:{pid}"
                built = 1 if int(built_map.get(tid, 0)) > 0 else 0
                bt = int(build_t_map.get(tid, 0)) if built else 0
                mat_acts = int(mat_acts_map.get(tid, 0))
                mat_mask = int(mat_mask_map.get(tid, 0)) & turn_mask_cap
                rooted = 1 if sl_status[sl] == STATUS_REPOUSSE else 0
                first_mt = (mat_mask & -mat_mask).bit_length() if mat_mask else 0
                dist_mt = mat_mask.bit_count()
                active_slots[prof_key] = (
                    built,
                    bt,
                    mat_acts,
                    first_mt,
                    dist_mt,
                    rooted,
                )
                if mat_mask > 0:
                    r0, r1 = cfg.frontier_rays(sl)
                    fam_m = _TILE_FAM_TO_MOT.get(tid, "SAC_JETONS")
                    inst_ag.mot_masks[r0][fam_m] = (
                        inst_ag.mot_masks[r0].get(fam_m, 0) | mat_mask
                    )
                    inst_ag.mot_masks[r1][fam_m] = (
                        inst_ag.mot_masks[r1].get(fam_m, 0) | mat_mask
                    )

            seat_spect: list[tuple[str, int, int]] = []
            for s in range(n):
                adj_slots = (
                    (2 * ((s - 1) % n)) + 1,
                    2 * ((s - 1) % n),
                    2 * s,
                    2 * s + 1,
                )
                adj_mask = 0
                for sl_a in adj_slots:
                    tid_a = cfg.frontier_slots[sl_a]
                    adj_mask |= int(mat_mask_map.get(tid_a, 0)) & turn_mask_cap
                gov_slots = own_frontier_slots(s, n)
                gov_mask = 0
                first_gov_bt = 99
                for sl_g in gov_slots:
                    tid_g = cfg.frontier_slots[sl_g]
                    gov_mask |= int(mat_mask_map.get(tid_g, 0)) & turn_mask_cap
                    if int(built_map.get(tid_g, 0)) > 0:
                        bt_g = int(build_t_map.get(tid_g, 99))
                        if 0 < bt_g < first_gov_bt:
                            first_gov_bt = bt_g
                is_spec = (
                    1
                    if (
                        adj_mask.bit_count() <= 2
                        or gov_mask.bit_count() == 0
                        or first_gov_bt > 4
                    )
                    else 0
                )
                mot_s = sum(
                    1
                    for f_m in MOT_FAMILIES
                    if (inst_ag.mot_masks[s].get(f_m, 0) & turn_mask_cap).bit_count()
                    >= 2
                )
                seat_spect.append((peuples[s], is_spec, mot_s))

            games_out.append(
                {
                    "cat_idx": cat_idx,
                    "pair_id": assise.pair_id,
                    "key": assise.key,
                    "n": n,
                    "score_pct": score_pct,
                    "bga_pt": bga_pt,
                    "ed_tfin": ed_tfin,
                    "cause": cause,
                    "slots": active_slots,
                    "seat_spect": seat_spect,
                    "sa_checks": inst_ag.sa_checks,
                    "sa_changes": inst_ag.sa_changes,
                    "bandeau_counts": inst_ag.bandeau_counts,
                    "choice_buckets": inst_ag.choice_buckets,
                    "choice_n": inst_ag.choice_n,
                    "choice_ties": inst_ag.choice_ties,
                }
            )
    return games_out, []


def _summarize_volet2_targeted(
    candidates: dict[str, Any],
    rows: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    prof_keys: list[str] = []
    prof_nature: dict[str, str] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pk = f"{tid}:{prof['profile_id']}"
            prof_keys.append(pk)
            prof_nature[pk] = str(prof["nature"])

    main_idx = {pk: i for i, pk in enumerate(prof_keys)}
    n_main = len(prof_keys)
    tile_to_fid: dict[str, str] = {}
    same_fr_pairs: set[tuple[str, str]] = set()
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
        tile_to_fid[t0] = fid
        tile_to_fid[t1] = fid
        same_fr_pairs.add((t0, t1))
        same_fr_pairs.add((t1, t0))

    pair_index: dict[tuple[str, str], int] = {}
    n_feat = n_main
    game_feats: list[tuple[int, list[int], float]] = []
    all_pids: set[int] = set()
    for r in rows:
        pid_tbl = int(r["pair_id"])
        all_pids.add(pid_tbl)
        pks = sorted(r["slots"].keys())
        feats = [main_idx[k] for k in pks]
        for i in range(len(pks)):
            ki = pks[i]
            ti = ki.split(":")[0]
            for j in range(i + 1, len(pks)):
                kj = pks[j]
                tj = kj.split(":")[0]
                if (ti, tj) in same_fr_pairs:
                    continue
                pair_k = (ki, kj) if ki < kj else (kj, ki)
                idx_p = pair_index.get(pair_k)
                if idx_p is None:
                    idx_p = n_feat
                    pair_index[pair_k] = idx_p
                    n_feat += 1
                feats.append(idx_p)
        game_feats.append((pid_tbl, feats, float(r["score_pct"])))

    w_ridge, t_ymean = _solve_ridge_cg(game_feats, len(all_pids), n_main, n_feat)

    inter_cands: list[tuple[int, str, str, float]] = []
    for (pk0, pk1), fidx in pair_index.items():
        if pk0 in RETOUCHED_6_SET or pk1 in RETOUCHED_6_SET:
            inter_cands.append((fidx, pk0, pk1, float(w_ridge[fidx])))
    inter_cands.sort(key=lambda x: abs(x[3]), reverse=True)
    top_cand_set = {it[0]: it for it in inter_cands[:40]}

    cand_pair_contrasts: dict[int, dict[int, list[list[float]]]] = {
        fidx: {} for fidx in top_cand_set
    }
    for r_i, (pid_tbl, feats, y_val) in enumerate(game_feats):
        slot_pks = set(rows[r_i]["slots"].keys())
        main_sum = sum(w_ridge[f] for f in feats if f < n_main)
        resid_base = y_val - t_ymean[pid_tbl]
        for fidx, (_, pk0, pk1, _) in top_cand_set.items():
            t0, t1 = pk0.split(":")[0], pk1.split(":")[0]
            if not (
                any(k.startswith(t0 + ":") for k in slot_pks)
                and any(k.startswith(t1 + ":") for k in slot_pks)
            ):
                continue
            b_other = (
                main_sum
                - (w_ridge[main_idx[pk0]] if pk0 in slot_pks else 0.0)
                - (w_ridge[main_idx[pk1]] if pk1 in slot_pks else 0.0)
            )
            adj_y = resid_base - b_other
            c_idx = (2 if pk0 in slot_pks else 0) + (1 if pk1 in slot_pks else 0)
            buckets = cand_pair_contrasts[fidx].setdefault(pid_tbl, [[], [], [], []])
            buckets[c_idx].append(adj_y)

    best_any_by_prof: dict[str, tuple[str, float, list[float]]] = {}
    for fidx, (_, pk0, pk1, w_val) in top_cand_set.items():
        pair_diffs: list[float] = []
        for buckets in cand_pair_contrasts[fidx].values():
            if all(buckets):
                m00 = sum(buckets[0]) / len(buckets[0])
                m01 = sum(buckets[1]) / len(buckets[1])
                m10 = sum(buckets[2]) / len(buckets[2])
                m11 = sum(buckets[3]) / len(buckets[3])
                pair_diffs.append((m11 - m10) - (m01 - m00))
        if pair_diffs:
            mu_syn, _se, lo_syn, hi_syn = cluster_ci95(pair_diffs)
        else:
            mu_syn, lo_syn, hi_syn = w_val, w_val, w_val
        for me, oth in ((pk0, pk1), (pk1, pk0)):
            prev = best_any_by_prof.get(me)
            if prev is None or mu_syn > prev[1]:
                best_any_by_prof[me] = (
                    oth,
                    round(mu_syn, 2),
                    [round(lo_syn, 2), round(hi_syn, 2)],
                )

    prof_games: dict[str, int] = defaultdict(int)
    prof_built: dict[str, int] = defaultdict(int)
    prof_bt_sum: dict[str, int] = defaultdict(int)
    prof_mat_acts: dict[str, int] = defaultdict(int)
    prof_keep_t3_6: dict[str, int] = defaultdict(int)
    prof_rooted: dict[str, int] = defaultdict(int)
    prof_tve_ok: dict[str, int] = defaultdict(int)
    prof_sa_chk: dict[str, int] = defaultdict(int)
    prof_sa_chg: dict[str, int] = defaultdict(int)
    prof_bandeau: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    prof_ch_n: dict[str, int] = defaultdict(int)
    prof_ch_ties: dict[str, int] = defaultdict(int)
    prof_ch_b: dict[str, dict[str, int]] = defaultdict(dict)
    prof_spec_with: dict[str, dict[int, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    prof_spec_without: dict[str, dict[int, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )

    for r in rows:
        pid_tbl = int(r["pair_id"])
        slots_r: dict[str, tuple[int, int, int, int, int, int]] = r["slots"]
        for pk, (built, bt, mat_acts, first_mt, dist_mt, rooted) in slots_r.items():
            if pk not in RETOUCHED_6_SET:
                continue
            prof_games[pk] += 1
            prof_built[pk] += built
            prof_bt_sum[pk] += bt
            prof_mat_acts[pk] += mat_acts
            prof_rooted[pk] += rooted
            if built and not rooted:
                prof_keep_t3_6[pk] += 1
            if prof_nature[pk] == "TWIST" and _is_twist_lived_on_time(
                pk, mat_acts, first_mt, dist_mt
            ):
                prof_tve_ok[pk] += 1
        for pk, c in r["sa_checks"].items():
            prof_sa_chk[pk] += int(c)
        for pk, c in r["sa_changes"].items():
            prof_sa_chg[pk] += int(c)
        for pk, bc in r["bandeau_counts"].items():
            if pk in RETOUCHED_6_SET:
                prof_bandeau[pk][0] += int(bc[0])
                prof_bandeau[pk][1] += int(bc[1])
        for pk, cn in r["choice_n"].items():
            if pk in RETOUCHED_6_SET:
                prof_ch_n[pk] += int(cn)
        for pk, ct in r["choice_ties"].items():
            if pk in RETOUCHED_6_SET:
                prof_ch_ties[pk] += int(ct)
        for pk, bmap in r["choice_buckets"].items():
            if pk in RETOUCHED_6_SET:
                dst_b = prof_ch_b[pk]
                for bl, bv in bmap.items():
                    dst_b[bl] = dst_b.get(bl, 0) + int(bv)
        specs_in_game = [float(sp) for _pe, sp, _mt in r["seat_spect"]]
        mean_spec_game = sum(specs_in_game) / float(len(specs_in_game))
        present_tids = {k.split(":")[0]: k for k in slots_r}
        for pk in RETOUCHED_6_PROFILES:
            tid = pk.split(":")[0]
            if tid in present_tids:
                if present_tids[tid] == pk:
                    prof_spec_with[pk][pid_tbl].append(mean_spec_game)
                else:
                    prof_spec_without[pk][pid_tbl].append(mean_spec_game)

    out: dict[str, dict[str, Any]] = {}
    for pk in RETOUCHED_6_PROFILES:
        ng = max(1, prof_games[pk])
        bt_cnt = prof_built[pk]
        sa_chk = prof_sa_chk.get(pk, 0)
        ch_n = prof_ch_n.get(pk, 0)
        b_map = prof_ch_b.get(pk, {})
        dom_pct = (
            round(100.0 * max(b_map.values()) / float(ch_n), 1)
            if (ch_n > 0 and b_map)
            else None
        )
        tie_pct = (
            round(100.0 * prof_ch_ties.get(pk, 0) / float(ch_n), 1) if ch_n > 0 else None
        )
        bc0, bc1 = prof_bandeau[pk]
        bc_tot = bc0 + bc1
        b_split = (
            [
                round(100.0 * bc0 / float(bc_tot), 1),
                round(100.0 * bc1 / float(bc_tot), 1),
            ]
            if bc_tot > 0
            else None
        )
        sp_diffs: list[float] = []
        w_map = prof_spec_with[pk]
        wo_map = prof_spec_without[pk]
        for pid_tbl in sorted(set(w_map).intersection(wo_map)):
            sp_diffs.append(
                100.0
                * (
                    sum(w_map[pid_tbl]) / len(w_map[pid_tbl])
                    - sum(wo_map[pid_tbl]) / len(wo_map[pid_tbl])
                )
            )
        delta_spec = round(sum(sp_diffs) / len(sp_diffs), 2) if sp_diffs else 0.0
        best_any = best_any_by_prof.get(pk)
        out[pk] = {
            "delta_eco_pct": round(float(w_ridge[main_idx[pk]]), 2),
            "eco_games": prof_games[pk],
            "eco_built_rate": round(100.0 * bt_cnt / float(ng), 1),
            "eco_mean_build_turn": (
                round(prof_bt_sum[pk] / float(bt_cnt), 2) if bt_cnt > 0 else None
            ),
            "eco_material_acts": round(prof_mat_acts[pk] / float(ng), 2),
            "active_keep_pct": round(
                100.0 * prof_keep_t3_6[pk] / float(max(1, bt_cnt)), 1
            )
            if bt_cnt > 0
            else 0.0,
            "eco_rooted_rate": round(100.0 * prof_rooted[pk] / float(ng), 1),
            "tve_profile_pct": (
                round(100.0 * prof_tve_ok[pk] / float(ng), 1)
                if prof_nature[pk] == "TWIST"
                else None
            ),
            "silent_agency_pct": (
                round(100.0 * prof_sa_chg.get(pk, 0) / float(sa_chk), 1)
                if sa_chk > 0
                else 0.0
            ),
            "sa_samples": sa_chk,
            "bandeau_split": b_split,
            "dom_pct": dom_pct,
            "tie_pct": tie_pct,
            "explicit_choice_samples": ch_n,
            "delta_spectator_pct": delta_spec,
            "best_any_partner": best_any[0] if best_any else None,
            "best_any_synergy_pct": best_any[1] if best_any else None,
            "best_any_ci95": best_any[2] if best_any else None,
        }
    return out


def _collect_targeted_bifurcations(
    candidates: dict[str, Any],
    *,
    fast: bool,
    target_per_profile: int,
) -> list[tuple[str, CoreState, int, Any, Any, list[Any], list[int], int]]:
    rng = random.Random(EXP_SEED_PASSE_4B + 301)
    direct_ids = [
        i
        for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
        if a.orientation == "DIRECT"
    ]
    frontier_pairs: dict[str, list[int]] = defaultdict(list)
    for a_idx in direct_ids:
        a = ALL_394_ORIENTED_ASSISES[a_idx]
        for tid in CoreConfig(n_players=a.n_players, peuples=a.peuples).frontier_slots:
            frontier_pairs[tid].append(a_idx)

    catalogs = generate_balanced_catalogs(
        candidates, n_catalogs=12, seed=EXP_SEED_PASSE_4B + 303
    )
    want_quotas = {pk: target_per_profile for pk in RETOUCHED_EXPLICIT_4}
    found_counts: dict[str, int] = {pk: 0 for pk in RETOUCHED_EXPLICIT_4}
    collected: list[tuple[str, CoreState, int, Any, Any, list[Any], list[int], int]] = []

    target_tids = {"G10", "R8", "R9", "R1"}
    phase1a_ids = [
        a_idx
        for a_idx in direct_ids
        if target_tids.intersection(
            CoreConfig(
                n_players=ALL_394_ORIENTED_ASSISES[a_idx].n_players,
                peuples=ALL_394_ORIENTED_ASSISES[a_idx].peuples,
            ).frontier_slots
        )
    ]
    n_p1a = 4 if fast else 18
    for g_idx in range(n_p1a):
        ov = dict(catalogs[g_idx % len(catalogs)])
        for pk in RETOUCHED_EXPLICIT_4:
            tid, pid = pk.split(":")
            if found_counts[pk] < target_per_profile:
                ov[tid] = pid
        cat_specs = build_candidate_catalog(ov)
        a = ALL_394_ORIENTED_ASSISES[phase1a_ids[g_idx % len(phase1a_ids)]]
        cfg = CoreConfig(
            n_players=a.n_players,
            peuples=a.peuples,
            exp_seed=EXP_SEED_PASSE_4B + 300,
            rep_id=400 + g_idx,
            difficulty="NORMAL",
            etalon=True,
            continue_after_early_victory=False,
            custom_catalog=cat_specs,
        )
        st = CoreState(cfg)
        base_ag = AttentiveCoreAgent()
        while True:
            turn_snap = st.clone(clone_metrics=True)
            rec = _TurnRecorderAgent(
                base=base_ag,
                want_quotas=want_quotas,
                found_counts=found_counts,
                rng=rng,
                samples=[],
                history=[],
                max_samples_per_turn=2 if fast else 3,
            )
            go = _play_rest_of_turn(st, rec)
            for smp in rec.samples:
                collected.append(
                    (
                        smp.choice_key,
                        turn_snap,
                        smp.seq,
                        smp.opt_a,
                        smp.opt_b,
                        smp.prefixed_history,
                        smp.salts_after,
                        100000 + len(collected) * 101,
                    )
                )
            if go is not None:
                break

    for pk in RETOUCHED_EXPLICIT_4:
        tid, pid = pk.split(":")
        a_pool = list(frontier_pairs.get(tid, direct_ids))
        if pk == "R8:B":
            # Favoriser tables contenant E et R pour activer R8:B au Menage
            er_pool = [
                ai
                for ai in a_pool
                if "E" in ALL_394_ORIENTED_ASSISES[ai].peuples
                or "R" in ALL_394_ORIENTED_ASSISES[ai].peuples
            ]
            if er_pool:
                a_pool = er_pool
        tries = 0
        max_tries = 4 if fast else 24
        while found_counts[pk] < target_per_profile and tries < max_tries:
            ov = dict(catalogs[(tries) % len(catalogs)])
            ov[tid] = pid
            if pk == "R8:B":
                ov["G11"] = "B"
            elif pk == "R9:A":
                ov["G2"] = "B"
                ov["G10"] = "A"
            elif pk == "R1:C":
                ov["R2"] = "B"
            cat_specs = build_candidate_catalog(ov)
            a = ALL_394_ORIENTED_ASSISES[a_pool[tries % len(a_pool)]]
            cfg = CoreConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=EXP_SEED_PASSE_4B + 350,
                rep_id=900 + tries,
                difficulty="NORMAL",
                etalon=True,
                continue_after_early_victory=False,
                custom_catalog=cat_specs,
            )
            st = CoreState(cfg)
            if pk == "R8:B" and st.patron_ray is None:
                # Laisser la partie tourner normalement; au tour 2+ si Patron pas encore sorti,
                # le gameplay normal le sort via G11:B ou pioche sac.
                pass
            base_ag = AttentiveCoreAgent()
            while True:
                turn_snap = st.clone(clone_metrics=True)
                rec = _TurnRecorderAgent(
                    base=base_ag,
                    want_quotas={pk: target_per_profile},
                    found_counts=found_counts,
                    rng=rng,
                    samples=[],
                    history=[],
                    max_samples_per_turn=3,
                )
                go = _play_rest_of_turn(st, rec)
                for smp in rec.samples:
                    collected.append(
                        (
                            smp.choice_key,
                            turn_snap,
                            smp.seq,
                            smp.opt_a,
                            smp.opt_b,
                            smp.prefixed_history,
                            smp.salts_after,
                            500000 + len(collected) * 101,
                        )
                    )
                if go is not None:
                    break
            tries += 1

    # S'assurer qu'un eventuel R8:B rare en fast obtient au moins 1 echantillon si Patron en foret
    if found_counts["R8:B"] == 0 and frontier_pairs.get("R8"):
        for tries in range(3 if fast else 8):
            a = ALL_394_ORIENTED_ASSISES[frontier_pairs["R8"][tries % len(frontier_pairs["R8"])]]
            ov = dict(catalogs[0])
            ov["R8"] = "B"
            ov["G11"] = "B"
            cfg = CoreConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=EXP_SEED_PASSE_4B + 399,
                rep_id=1200 + tries,
                difficulty="NORMAL",
                etalon=True,
                continue_after_early_victory=False,
                custom_catalog=build_candidate_catalog(ov),
            )
            st = CoreState(cfg)
            if CARD_PATRON in st.bag:
                st.bag.remove(CARD_PATRON)
            st.patron_ray = 0
            base_ag = AttentiveCoreAgent()
            while True:
                turn_snap = st.clone(clone_metrics=True)
                rec = _TurnRecorderAgent(
                    base=base_ag,
                    want_quotas={"R8:B": target_per_profile},
                    found_counts=found_counts,
                    rng=rng,
                    samples=[],
                    history=[],
                    max_samples_per_turn=3,
                )
                go = _play_rest_of_turn(st, rec)
                for smp in rec.samples:
                    collected.append(
                        (
                            smp.choice_key,
                            turn_snap,
                            smp.seq,
                            smp.opt_a,
                            smp.opt_b,
                            smp.prefixed_history,
                            smp.salts_after,
                            700000 + len(collected) * 101,
                        )
                    )
                if go is not None or found_counts["R8:B"] >= target_per_profile:
                    break
            if found_counts["R8:B"] >= target_per_profile:
                break
    return collected


@dataclass
class _LiteMetricsAgent:
    """Wrapper leger multi-doctrines pour mesurer les 4 Piliers sans contrefactuel couteux."""

    base: CoreAgent
    mot_masks: list[dict[str, int]]
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False

    def __post_init__(self) -> None:
        self.open_paravents = self.base.open_paravents
        self.blind_all_paravents = self.base.blind_all_paravents
        self.silo_wave_snapshot = self.base.silo_wave_snapshot

    def _mark_mot(self, seat: int, tour: int, fam: str) -> None:
        t_bit = 1 << (max(1, min(7, tour)) - 1)
        self.mot_masks[seat][fam] = self.mot_masks[seat].get(fam, 0) | t_bit

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        return self.base.seat_wave_priority(obs, is_wave1=is_wave1)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_wave_target(obs, legal, is_wave1=is_wave1)
        seat, tour, kind = obs.observer_seat, obs.tour, chosen[0]
        if kind == "FORET":
            r, p = int(chosen[1]), int(chosen[2])
            self._mark_mot(seat, tour, "DUEL_DEFENSE")
            if obs.pieges(r, p) > 0:
                self._mark_mot(seat, tour, "PIEGE")
            if obs.insectes(r, p) > 0:
                self._mark_mot(seat, tour, "INSECTE")
            if obs.ground_alt(r, p) > 0:
                self._mark_mot(seat, tour, "ALTERATION")
        elif kind == "REVE":
            self._mark_mot(seat, tour, "REVE_TAMBOUR")
        elif kind == "FRONTIERE":
            tid_c = obs.cfg.frontier_slots[int(chosen[1])]
            self._mark_mot(seat, tour, _TILE_FAM_TO_MOT.get(tid_c, "DUEL_DEFENSE"))
        return chosen

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        use = self.base.choose_duel(obs, r, p)
        if use:
            self._mark_mot(obs.observer_seat, obs.tour, "DUEL_DEFENSE")
        return use

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        use = self.base.choose_tambour(obs, r_num)
        if use:
            self._mark_mot(obs.observer_seat, obs.tour, "REVE_TAMBOUR")
        return use

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self.base.choose_construction_order(obs, pairs)

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        return self.base.choose_gardien_bandeau(obs, slot_idx, triggers)

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        self._mark_mot(obs.observer_seat, obs.tour, "INSECTE")
        return self.base.choose_nid_parcel(obs, slot_idx, cells)

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_tile_effect(obs, tile_id, window, options)
        if chosen and chosen[0] != "PASSER":
            self._mark_mot(
                obs.observer_seat, obs.tour, _TILE_FAM_TO_MOT.get(tile_id, "SAC_JETONS")
            )
        return chosen

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        d = self.base.choose_oiseau_die(obs, card, dice)
        self._mark_mot(obs.observer_seat, obs.tour, "SAC_JETONS")
        return d

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        self._mark_mot(obs.observer_seat, obs.tour, "PATRON")
        return self.base.choose_saboteur_target(obs, targets)

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        self._mark_mot(obs.observer_seat, obs.tour, "INSECTE")
        return self.base.choose_eclosion_cell(obs, m_num, cells)

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        self._mark_mot(obs.observer_seat, obs.tour, "REVE_TAMBOUR")
        return self.base.choose_reve_etouffer(obs, col_1_6, machines)

    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        self._mark_mot(obs.observer_seat, obs.tour, "PATRON")
        return self.base.choose_patron_dismantle(obs, ray, slots)

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_accalmie(obs, options)
        act = str(chosen[0])
        seat, tour = obs.observer_seat, obs.tour
        if act == "INFILTRER_SABOTAGE":
            self._mark_mot(seat, tour, "SAC_JETONS")
            self._mark_mot(seat, tour, "PATRON")
        elif act == "POSER_PIEGE_R":
            self._mark_mot(seat, tour, "PIEGE")
        elif act == "ENRACINER_GARDIEN":
            self._mark_mot(seat, tour, "DUEL_DEFENSE")
        elif act == "ENRACINER_NID":
            self._mark_mot(seat, tour, "INSECTE")
        elif act == "ENRACINER_T7":
            self._mark_mot(seat, tour, "REVE_TAMBOUR")
        return chosen


def _stratified_assises_24(assises: list[Any]) -> list[int]:
    """24 tables DIRECT stratifiees (12x3J, 4x4J, 4x5J, 4x6J) pour mode --fast."""
    out: list[int] = []
    for nf, q in ((3, 12), (4, 4), (5, 4), (6, 4)):
        pool = [a.index for a in assises if a.n_players == nf]
        step = max(1, len(pool) // q)
        chosen = pool[::step][:q]
        out.extend(chosen)
    return sorted(out)


def _stratified_assises_40(assises: list[Any], *, fast: bool) -> list[int]:
    """40 tables DIRECT stratifiees (20x3J + 8x4J + 6x5J + 6x6J; fast: 12)."""
    quotas = ((3, 6), (4, 2), (5, 2), (6, 2)) if fast else ((3, 20), (4, 8), (5, 6), (6, 6))
    out: list[int] = []
    for nf, q in quotas:
        pool = [a.index for a in assises if a.n_players == nf]
        if q >= len(pool):
            out.extend(pool)
        else:
            step = max(1, len(pool) // q)
            out.extend(pool[::step][:q])
    return sorted(out)


def _run_local_config_chunk(
    task: tuple[
        list[tuple[int, tuple[str, ...]]],
        int,
        str,
        str,
        int,
        frozenset[str],
    ],
) -> list[tuple[tuple[int, tuple[str, ...]], dict[str, Any]]]:
    items, reps, difficulty, bot_kind, exp_seed, twist_set = task
    out: list[tuple[tuple[int, tuple[str, ...]], dict[str, Any]]] = []
    for a_idx, local_key in items:
        assise = ASSISE_BY_INDEX[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        base_cfg = CoreConfig(n_players=n, peuples=peuples)
        frontier_slots = base_cfg.frontier_slots
        local_overrides = {
            tid: pid for tid, pid in zip(frontier_slots, local_key)
        }
        cat_specs = build_candidate_catalog(local_overrides)

        ed_list: list[float] = []
        t7_sum = 0.0
        ev_cnt = 0
        som_cnt = 0
        bga_pt_sum = 0.0
        ops_sum = 0.0
        twist_lived_cnt = 0
        inv_viol = 0
        seat_spec_cnt = [0] * n
        seat_mot_sum = [0] * n
        seat_ray_surv_sum = [0.0] * n

        for rep_l in range(reps):
            cfg = CoreConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=exp_seed,
                rep_id=rep_l * 1000 + assise.pair_id,
                difficulty=difficulty,
                etalon=True,
                continue_after_early_victory=True,
                custom_catalog=cat_specs,
            )
            st = CoreState(cfg)
            ag = _LiteMetricsAgent(
                base=make_agent(bot_kind),
                mot_masks=[{} for _ in range(n)],
            )
            go = play_game(st, ag, check_invariants=True)
            inv_viol += len(st.audit_invariants())

            m = st.metrics
            snap = m.ed_snapshot
            if snap is not None:
                ed_pct = 100.0 * float(snap["ratio_arbres"])
                ed_tfin = int(snap["tour_fin"])
                bga_pt = float(snap["bga_pauses"]) / float(max(1, ed_tfin))
                cause = str(snap["cause_fin"])
                ops = int(snap["phys_ops"])
                built_map = snap["tile_built_by_id"]
                build_t_map = snap["tile_first_build_turn_by_id"]
                mat_acts_map = snap["tile_material_acts_by_id"]
                mat_mask_map = snap["tile_material_turn_mask_by_id"]
                t7_pct = 100.0 * go.ratio_arbres
            else:
                ed_pct = 100.0 * go.ratio_arbres
                t7_pct = ed_pct
                ed_tfin = go.tour_fin
                bga_pt = float(m.bga_pauses) / float(max(1, ed_tfin))
                cause = go.cause_fin
                ops = int(m.phys_ops)
                built_map = m.tile_built_by_id
                build_t_map = m.tile_first_build_turn_by_id
                mat_acts_map = m.tile_material_acts_by_id
                mat_mask_map = m.tile_material_turn_mask_by_id

            ed_list.append(ed_pct)
            t7_sum += t7_pct
            if cause in ("EVEIL_FORET", "SOMMEIL_ET_EVEIL"):
                ev_cnt += 1
            if cause in ("SOMMEIL_PATRON", "SOMMEIL_ET_EVEIL"):
                som_cnt += 1
            bga_pt_sum += bga_pt
            ops_sum += float(ops)

            turn_mask_cap = (1 << ed_tfin) - 1
            table_twist_lived = 0
            for sl, tid in enumerate(frontier_slots):
                pk = f"{tid}:{local_key[sl]}"
                mat_mask = int(mat_mask_map.get(tid, 0)) & turn_mask_cap
                if mat_mask > 0:
                    r0, r1 = cfg.frontier_rays(sl)
                    fam_m = _TILE_FAM_TO_MOT.get(tid, "SAC_JETONS")
                    ag.mot_masks[r0][fam_m] = ag.mot_masks[r0].get(fam_m, 0) | mat_mask
                    ag.mot_masks[r1][fam_m] = ag.mot_masks[r1].get(fam_m, 0) | mat_mask
                if pk in twist_set:
                    mat_acts = int(mat_acts_map.get(tid, 0))
                    first_mt = (mat_mask & -mat_mask).bit_length() if mat_mask else 0
                    dist_mt = mat_mask.bit_count()
                    if _is_twist_lived_on_time(pk, mat_acts, first_mt, dist_mt):
                        table_twist_lived = 1
            twist_lived_cnt += table_twist_lived

            for s in range(n):
                adj_slots = (
                    (2 * ((s - 1) % n)) + 1,
                    2 * ((s - 1) % n),
                    2 * s,
                    2 * s + 1,
                )
                adj_mask = 0
                for sl_a in adj_slots:
                    tid_a = frontier_slots[sl_a]
                    adj_mask |= int(mat_mask_map.get(tid_a, 0)) & turn_mask_cap
                gov_slots = own_frontier_slots(s, n)
                gov_mask = 0
                first_gov_bt = 99
                for sl_g in gov_slots:
                    tid_g = frontier_slots[sl_g]
                    gov_mask |= int(mat_mask_map.get(tid_g, 0)) & turn_mask_cap
                    if int(built_map.get(tid_g, 0)) > 0:
                        bt_g = int(build_t_map.get(tid_g, 99))
                        if 0 < bt_g < first_gov_bt:
                            first_gov_bt = bt_g
                if (
                    adj_mask.bit_count() <= 2
                    or gov_mask.bit_count() == 0
                    or first_gov_bt > 4
                ):
                    seat_spec_cnt[s] += 1
                mot_s = sum(
                    1
                    for f_m in MOT_FAMILIES
                    if (ag.mot_masks[s].get(f_m, 0) & turn_mask_cap).bit_count() >= 2
                )
                seat_mot_sum[s] += mot_s
                ar_s = sum(st.arbres[s])
                tot_s = sum(FACE_DOTATIONS[cfg.face])
                seat_ray_surv_sum[s] += 100.0 * float(ar_s) / float(max(1, tot_s))

        out.append(
            (
                (a_idx, local_key),
                {
                    "pair_id": assise.pair_id,
                    "n": n,
                    "peuples": peuples,
                    "composition_key": assise.composition_key,
                    "reps": reps,
                    "ed_list": ed_list,
                    "ed_sum": sum(ed_list),
                    "t7_sum": t7_sum,
                    "ev_cnt": ev_cnt,
                    "som_cnt": som_cnt,
                    "bga_pt_sum": bga_pt_sum,
                    "ops_sum": ops_sum,
                    "twist_lived_cnt": twist_lived_cnt,
                    "inv_viol": inv_viol,
                    "seat_spec_cnt": seat_spec_cnt,
                    "seat_mot_sum": seat_mot_sum,
                    "seat_ray_surv_sum": seat_ray_surv_sum,
                },
            )
        )
    return out


def _run_mirror_check_chunk(
    task: tuple[list[tuple[str, int, dict[str, str]]], int],
) -> list[tuple[str, int, float]]:
    items, exp_seed = task
    out: list[tuple[str, int, float]] = []
    for label, a_idx, cat in items:
        assise = ASSISE_BY_INDEX[a_idx]
        cfg = CoreConfig(
            n_players=assise.n_players,
            peuples=assise.peuples,
            exp_seed=exp_seed,
            rep_id=9000 + assise.pair_id,
            difficulty="NORMAL",
            etalon=True,
            continue_after_early_victory=True,
            custom_catalog=build_candidate_catalog(cat),
        )
        st = CoreState(cfg)
        go = play_game(st, AttentiveCoreAgent(), check_invariants=True)
        snap = st.metrics.ed_snapshot
        sc = (
            100.0 * float(snap["ratio_arbres"])
            if snap is not None
            else 100.0 * go.ratio_arbres
        )
        out.append((label, assise.pair_id, sc))
    return out


def _score_catalog_from_cache(
    cat: dict[str, str],
    assises: list[Any],
    frontier_slots_by_a: dict[int, tuple[str, ...]],
    local_cache: dict[tuple[int, tuple[str, ...]], dict[str, Any]],
    *,
    twist_set: frozenset[str],
    continuous_set: frozenset[str],
    agency_ok_set: frozenset[str],
) -> dict[str, Any]:
    pair_ed_vals: dict[int, list[float]] = defaultdict(list)
    ed_games_all: list[float] = []
    ed_sum = 0.0
    t7_sum = 0.0
    ev_cnt = 0
    som_cnt = 0
    bga_sum = 0.0
    bga_6j_vals: list[float] = []
    ops_sum = 0.0
    total_games = 0

    tve_all_cnt = 0
    tve_3p_by_comp: dict[str, list[tuple[int, int]]] = defaultdict(list)
    ed_by_n_vals: dict[int, list[float]] = defaultdict(list)
    ed_by_peuple_vals: dict[str, list[float]] = defaultdict(list)
    spec_cnt_p: dict[str, int] = defaultdict(int)
    spec_tot_p: dict[str, int] = defaultdict(int)
    mot_sum_all = 0
    mot_tot_seats = 0

    min_twists_any_table = 99
    gt3_continuous_tables = 0

    for a in assises:
        a_idx = int(a.index)
        fslots = frontier_slots_by_a[a_idx]
        lkey = tuple(cat[tid] for tid in fslots)
        st_rec = local_cache[(a_idx, lkey)]

        tw_here = sum(
            1 for sl, tid in enumerate(fslots) if f"{tid}:{lkey[sl]}" in twist_set
        )
        min_twists_any_table = min(min_twists_any_table, tw_here)
        cont_here = sum(
            1 for sl, tid in enumerate(fslots) if f"{tid}:{lkey[sl]}" in continuous_set
        )
        if cont_here > 3:
            gt3_continuous_tables += 1

        reps = int(st_rec["reps"])
        n = int(st_rec["n"])
        pid_tbl = int(st_rec["pair_id"])
        ed_l = st_rec["ed_list"]
        ed_games_all.extend(ed_l)
        pair_ed_vals[pid_tbl].extend(ed_l)
        tbl_ed_mean = float(st_rec["ed_sum"]) / float(reps)
        ed_by_n_vals[n].append(tbl_ed_mean)
        for pe in st_rec["peuples"]:
            ed_by_peuple_vals[pe].append(tbl_ed_mean)

        ed_sum += float(st_rec["ed_sum"])
        t7_sum += float(st_rec["t7_sum"])
        ev_cnt += int(st_rec["ev_cnt"])
        som_cnt += int(st_rec["som_cnt"])
        bga_sum += float(st_rec["bga_pt_sum"])
        if n == 6:
            bga_6j_vals.append(float(st_rec["bga_pt_sum"]) / float(reps))
        ops_sum += float(st_rec["ops_sum"])
        total_games += reps

        tw_lived = int(st_rec["twist_lived_cnt"])
        tve_all_cnt += tw_lived
        if n == 3:
            tve_3p_by_comp[str(st_rec["composition_key"])].append((tw_lived, reps))

        for s_i, pe in enumerate(st_rec["peuples"]):
            spec_cnt_p[pe] += int(st_rec["seat_spec_cnt"][s_i])
            spec_tot_p[pe] += reps
            mot_sum_all += int(st_rec["seat_mot_sum"][s_i])
            mot_tot_seats += reps

    pair_means = [sum(v) / float(len(v)) for v in pair_ed_vals.values()]
    mu_cl, _se_cl, ci_lo, ci_hi = cluster_ci95(pair_means)
    mean_ed_pct = round(mu_cl, 2)
    cvar20_ed_pct = round(cvar20(ed_games_all), 2)
    t7_pct = round(t7_sum / float(max(1, total_games)), 2)
    eveil_pct = round(100.0 * ev_cnt / float(max(1, total_games)), 2)
    sommeil_pct = round(100.0 * som_cnt / float(max(1, total_games)), 2)
    bga_pt_mean = round(bga_sum / float(max(1, total_games)), 3)
    bga_6j_mean = (
        round(sum(bga_6j_vals) / float(len(bga_6j_vals)), 3)
        if bga_6j_vals
        else bga_pt_mean
    )
    ops_mean = round(ops_sum / float(max(1, total_games)), 1)

    tve_table_pct = round(100.0 * tve_all_cnt / float(max(1, total_games)), 2)
    tve_3p_comp_pcts = [
        100.0 * sum(x[0] for x in vals) / float(max(1, sum(x[1] for x in vals)))
        for vals in tve_3p_by_comp.values()
    ]
    tve_3p_mean_pct = (
        round(sum(tve_3p_comp_pcts) / float(len(tve_3p_comp_pcts)), 2)
        if tve_3p_comp_pcts
        else 0.0
    )
    tve_3p_sorted = sorted(tve_3p_comp_pcts)
    tve_3p_worst4_raw = (
        sum(tve_3p_sorted[: min(4, len(tve_3p_sorted))])
        / float(max(1, min(4, len(tve_3p_sorted))))
        if tve_3p_sorted
        else 0.0
    )
    tve_3p_worst4_pct = round(tve_3p_worst4_raw, 2)
    tve_3p_min_pct = round(tve_3p_sorted[0], 2) if tve_3p_sorted else 0.0

    spectator_by_peuple = {
        pe: round(
            100.0 * spec_cnt_p.get(pe, 0) / float(max(1, spec_tot_p.get(pe, 0))), 2
        )
        for pe in PEUPLE_ORDER
    }
    worst_peuple_spectator_pct = max(spectator_by_peuple.values())
    mean_spectator_pct = round(
        100.0 * sum(spec_cnt_p.values()) / float(max(1, sum(spec_tot_p.values()))),
        2,
    )
    mot_mean = round(mot_sum_all / float(max(1, mot_tot_seats)), 2)

    team_ed_by_peuple = {
        pe: round(
            sum(ed_by_peuple_vals[pe]) / float(max(1, len(ed_by_peuple_vals[pe]))), 2
        )
        for pe in PEUPLE_ORDER
    }
    peuple_team_spread_pt = round(
        max(team_ed_by_peuple.values()) - min(team_ed_by_peuple.values()), 2
    )
    ed_by_n = {
        str(nf): round(
            sum(ed_by_n_vals[nf]) / float(max(1, len(ed_by_n_vals[nf]))), 2
        )
        for nf in (3, 4, 5, 6)
    }
    format_spread_pt = round(max(ed_by_n.values()) - min(ed_by_n.values()), 2)

    n_tbl = max(1, len(assises))
    tables_gt3_continuous_pct = round(100.0 * gt3_continuous_tables / float(n_tbl), 2)
    active_agency_tiles_30 = sum(
        1 for tid, pid in cat.items() if f"{tid}:{pid}" in agency_ok_set
    )

    score_twist = (
        18.0 * (tve_3p_worst4_raw / 100.0)
        + 8.0 * (tve_3p_mean_pct / 100.0)
        + 4.0 * min(1.0, min_twists_any_table / 2.0)
    )
    score_moteurs = (
        15.0 * (1.0 - worst_peuple_spectator_pct / 100.0)
        + 7.0 * (1.0 - mean_spectator_pct / 100.0)
        + 3.0 * min(1.0, mot_mean / 4.0)
    )
    score_equite = (
        13.0 * max(0.0, 1.0 - peuple_team_spread_pt / 3.0)
        + 7.0 * max(0.0, 1.0 - format_spread_pt / 5.0)
    )
    score_fins = 7.5 * min(1.0, eveil_pct / 10.0) + 7.5 * min(
        1.0, sommeil_pct / 10.0
    )
    score_agentivite = 10.0 * (active_agency_tiles_30 / 30.0)
    penalites = (
        25.0 * max(0.0, bga_pt_mean - 5.0)
        + 20.0 * max(0.0, bga_6j_mean - 5.3)
        + 8.0 * (tables_gt3_continuous_pct / 100.0)
        + 4.0 * max(0.0, 60.0 - mean_ed_pct)
        + 4.0 * max(0.0, mean_ed_pct - 75.0)
    )
    j_raw = (
        score_twist
        + score_moteurs
        + score_equite
        + score_fins
        + score_agentivite
        - penalites
    )
    j_score = round(j_raw, 3)

    n_tw = sum(1 for t, p in cat.items() if f"{t}:{p}" in twist_set)
    n_ct = sum(1 for t, p in cat.items() if f"{t}:{p}" in continuous_set)
    n_br = 30 - n_tw

    return {
        "j_score": j_score,
        "j_raw": j_raw,
        "j_breakdown": {
            "score_twist": round(score_twist, 3),
            "score_moteurs": round(score_moteurs, 3),
            "score_equite": round(score_equite, 3),
            "score_fins": round(score_fins, 3),
            "score_agentivite": round(score_agentivite, 3),
            "penalites": round(penalites, 3),
        },
        "counts_nature": {
            "twists": n_tw,
            "briques": n_br,
            "continus": n_ct,
        },
        "mean_ed_pct": mean_ed_pct,
        "ci95": [round(ci_lo, 2), round(ci_hi, 2)],
        "cvar20_pct": cvar20_ed_pct,
        "t7_pct": t7_pct,
        "eveil_pct": eveil_pct,
        "sommeil_pct": sommeil_pct,
        "bga_pt_mean": bga_pt_mean,
        "bga_6j_mean": bga_6j_mean,
        "ops_mean": ops_mean,
        "tve_table_pct": tve_table_pct,
        "tve_3p_mean_pct": tve_3p_mean_pct,
        "tve_3p_worst4_pct": tve_3p_worst4_pct,
        "tve_3p_min_pct": tve_3p_min_pct,
        "min_twists_any_table": min_twists_any_table,
        "tables_gt3_continuous_pct": tables_gt3_continuous_pct,
        "spectator_mean_pct": mean_spectator_pct,
        "spectator_worst_peuple_pct": round(worst_peuple_spectator_pct, 2),
        "spectator_by_peuple": spectator_by_peuple,
        "mot_mean": mot_mean,
        "team_ed_by_peuple": team_ed_by_peuple,
        "peuple_team_spread_pt": peuple_team_spread_pt,
        "ed_by_n": ed_by_n,
        "format_spread_pt": format_spread_pt,
        "active_agency_tiles_30": active_agency_tiles_30,
    }


def _run_tagged_local_config_chunk(
    tagged_task: tuple[str, Any],
) -> tuple[str, list[tuple[tuple[int, tuple[str, ...]], dict[str, Any]]]]:
    arm_tag, inner_task = tagged_task
    return arm_tag, _run_local_config_chunk(inner_task)


def _evaluate_subset_arm(
    finalists_cats: dict[str, dict[str, str]],
    assises: list[Any],
    frontier_slots_by_a: dict[int, tuple[str, ...]],
    *,
    reps: int,
    difficulty: str,
    bot_kind: str,
    exp_seed: int,
    twist_set: frozenset[str],
    continuous_set: frozenset[str],
    agency_ok_set: frozenset[str],
    workers: int,
    pool: Any,
) -> tuple[dict[str, dict[str, Any]], int]:
    uniq_items: list[tuple[int, tuple[str, ...]]] = []
    seen_keys: set[tuple[int, tuple[str, ...]]] = set()
    for cat in finalists_cats.values():
        for a in assises:
            a_idx = int(a.index)
            lkey = tuple(cat[tid] for tid in frontier_slots_by_a[a_idx])
            k = (a_idx, lkey)
            if k not in seen_keys:
                seen_keys.add(k)
                uniq_items.append(k)

    chunk_sz = max(1, min(16, math.ceil(len(uniq_items) / float(max(1, workers * 3)))))
    tasks = [
        (
            uniq_items[i : i + chunk_sz],
            reps,
            difficulty,
            bot_kind,
            exp_seed,
            twist_set,
        )
        for i in range(0, len(uniq_items), chunk_sz)
    ]

    local_cache: dict[tuple[int, tuple[str, ...]], dict[str, Any]] = {}
    if workers <= 1 and pool is None:
        for t in tasks:
            for k, v in _run_local_config_chunk(t):
                local_cache[k] = v
    elif pool is not None:
        for res_l in pool.imap_unordered(_run_local_config_chunk, tasks, chunksize=1):
            for k, v in res_l:
                local_cache[k] = v
    else:
        with multiprocessing.Pool(processes=workers) as own_pool:
            for res_l in own_pool.imap_unordered(
                _run_local_config_chunk, tasks, chunksize=1
            ):
                for k, v in res_l:
                    local_cache[k] = v

    inv_viol = sum(int(v["inv_viol"]) for v in local_cache.values())
    summaries = {
        fid: _score_catalog_from_cache(
            cat,
            assises,
            frontier_slots_by_a,
            local_cache,
            twist_set=twist_set,
            continuous_set=continuous_set,
            agency_ok_set=agency_ok_set,
        )
        for fid, cat in finalists_cats.items()
    }
    return summaries, inv_viol


def _render_rapport_passe_4b(
    *,
    generated_at: str,
    fast: bool,
    sha256: str,
    invariant_violations: int,
    chiral_max: float,
    elapsed_s: float,
    workers: int,
    ref_gates: list[dict[str, Any]],
    merged_profiles: dict[str, dict[str, Any]],
    catalogs_4b: dict[str, Any],
) -> str:
    n_ok = sum(1 for g in ref_gates if bool(g["ok"]))
    lines: list[str] = [
        "# Rapport Passe 4B — Scan Exact des 768 Catalogues & 3 Finalistes",
        "",
        f"- Généré : `{generated_at}` · Mode : `{'FAST' if fast else 'COMPLET'}`",
        f"- SHA moteur/bots : `{sha256[:16]}…` · Référentiel Cœur : `{n_ok}/{len(ref_gates)} OK` · Invariants : `{invariant_violations}` · Symétrie chirale max : `{chiral_max:.4f} pt`",
        f"- Durée totale : `{elapsed_s:.2f} s` (`workers={workers}`) · Catalogues scannés : `{catalogs_4b['total_catalogs_scanned']}` (`{catalogs_4b['unique_local_configs']}` configurations locales uniques)",
        "",
        "## 1. Rafraîchissement des 6 profils retouchés (Passe 4B)",
        "",
        "| Profil | Δ ED | p_BH | Effets/p | Twist à temps | Agentivité sil. | VLP (pt) | Classe |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for pk in RETOUCHED_6_PROFILES:
        m = merged_profiles[pk]
        tve = f"{m['tve_profile_pct']:.1f}%" if m.get("tve_profile_pct") is not None else "-"
        lines.append(
            f"| `{pk}` | {float(m.get('delta_vs_etalon_pct', 0.0)):+.2f}% | "
            f"{float(m.get('p_bh', 1.0)):.4f} | {float(m.get('material_acts_per_game', 0.0)):.2f} | "
            f"{tve} | {float(m.get('silent_agency_pct', 0.0)):.1f}% | "
            f"{float(m.get('vlp_pt', 0.0)):.3f} | `{m.get('choice_cls', '-')}` |"
        )

    lines.extend(
        [
            "",
            "## 2. Synthèse des 3 catalogues finalistes certifiés",
            "",
            "| Finaliste | J (/100) | Écarts vs initial | ED Normal (%) | Pire 20% | TVE 3J moy / pire 4 | Spec moy / pire Peuple | Écart Peuples / Formats | Éveil / Sommeil (courant) | BGA moy / 6J |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for f in catalogs_4b["finalists"]:
        nc = f["normal_cert"]
        diffs = ", ".join(f"{d['tile_id']}:{d['to_profile']}" for d in f["diffs_vs_initial"]) or "Aucun (0)"
        lines.append(
            f"| **{f['title']}** | **{f['j_score']:.2f}** | {diffs} | {nc['mean_ed_pct']:.2f}% | "
            f"{nc['cvar20_pct']:.2f}% | {nc['tve_3p_mean_pct']:.1f}% / {nc['tve_3p_worst4_pct']:.1f}% | "
            f"{nc['spectator_mean_pct']:.1f}% / {nc['spectator_worst_peuple_pct']:.1f}% | "
            f"{nc['peuple_team_spread_pt']:.2f} / {nc['format_spread_pt']:.2f} pt | "
            f"{nc['eveil_pct']:.1f}% / {nc['sommeil_pct']:.1f}% | {nc['bga_pt_mean']:.2f} / {nc['bga_6j_mean']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### Choix des 9 tuiles réouvertes",
            "",
            "| Tuile | Cercle | Panel Initial | Finaliste 2 (Cercle 1) | Finaliste 3 (Optimum Complet) |",
            "|---|---:|:---:|:---:|:---:|",
        ]
    )
    f_r9 = [f["reopened_9"] for f in catalogs_4b["finalists"]]
    for tid in list(CERCLE_1_OPTIONS) + list(CERCLE_2_OPTIONS):
        crc = "1 (Rêves/Nids)" if tid in CERCLE_1_OPTIONS else "2 (Gardiens)"
        lines.append(
            f"| `{tid}` | {crc} | `{f_r9[0][tid]}` | `{f_r9[1][tid]}` | `{f_r9[2][tid]}` |"
        )

    lines.extend(
        [
            "",
            "## 3. Effet marginal moyen sur les 9 tuiles réouvertes (scan des 768 catalogues)",
            "",
            "| Tuile | Cercle | Profil | N cats | J moyen | ED moy (%) | TVE 3J pire 4 (%) | Spec pire Peuple (%) | BGA/t |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for me in catalogs_4b["marginal_effects_9"]:
        lines.append(
            f"| `{me['tile_id']}` | {me['circle']} | `{me['profile_id']}` | {me['n_catalogs']} | "
            f"{me['mean_j']:.2f} | {me['mean_ed_pct']:.2f}% | {me['mean_tve_3p_worst4_pct']:.1f}% | "
            f"{me['mean_worst_spec_pct']:.1f}% | {me['mean_bga_pt']:.3f} |"
        )
    lines.append("")
    return "\n".join(lines)


def _build_digest_passe_4b(
    *,
    generated_at: str,
    fast: bool,
    sha256: str,
    invariant_violations: int,
    chiral_max: float,
    elapsed_s: float,
    ref_gates: list[dict[str, Any]],
    merged_profiles: dict[str, dict[str, Any]],
    catalogs_4b: dict[str, Any],
) -> dict[str, Any]:
    retouched_compact = {
        pk: [
            merged_profiles[pk].get("delta_vs_etalon_pct"),
            merged_profiles[pk].get("p_bh"),
            merged_profiles[pk].get("material_acts_per_game"),
            merged_profiles[pk].get("tve_profile_pct"),
            merged_profiles[pk].get("silent_agency_pct"),
            merged_profiles[pk].get("vlp_pt"),
            merged_profiles[pk].get("choice_cls"),
        ]
        for pk in RETOUCHED_6_PROFILES
    }
    finalists_compact = [
        {
            "id": f["id"],
            "title": f["title"],
            "j_score": f["j_score"],
            "j_breakdown": f["j_breakdown"],
            "reopened_9": f["reopened_9"],
            "diffs_vs_initial": [
                f"{d['tile_id']}:{d['from_profile']}->{d['to_profile']}"
                for d in f["diffs_vs_initial"]
            ],
            "counts_nature": f["counts_nature"],
            "normal_cert": f["normal_cert"],
            "difficulties_4": f["difficulties_4"],
            "doctrines": f["doctrines"],
        }
        for f in catalogs_4b["finalists"]
    ]
    return {
        "schema_version": "9.4b-digest",
        "generated_at": generated_at,
        "fast_mode": fast,
        "elapsed_s": elapsed_s,
        "engine_bots_sha256": sha256,
        "invariant_violations": invariant_violations,
        "chiral_check_max_diff": chiral_max,
        "referentiel_gates_ok": sum(1 for g in ref_gates if bool(g["ok"])),
        "total_catalogs_scanned": catalogs_4b["total_catalogs_scanned"],
        "unique_local_configs": catalogs_4b["unique_local_configs"],
        "retouched_6": retouched_compact,
        "marginal_effects_9": catalogs_4b["marginal_effects_9"],
        "top_10_j": catalogs_4b["top_15_j"][:10],
        "finalists": finalists_compact,
    }


def run_passe_4b(
    *,
    workers: int,
    fast: bool,
    full_referentiel: bool = False,
    reps_v1: int = 6,
    reps_scan2: int = 4,
    reps_cert: int = 8,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    candidates = load_candidates_v9()
    sha256 = compute_engine_bots_sha256()
    fast_dir = ROOT / ".tmp_runs" / "passe_4b_fast"

    # Charger l'existant Passe 3ter si disponible pour les 68 profils/frontieres intacts
    existing_path = ROOT / "data" / "studio_metrics_v9.json"
    existing_metrics: dict[str, Any] = {}
    if existing_path.is_file():
        loaded = json.loads(existing_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            existing_metrics = loaded

    full_pairs, fast_pairs, fast_16_pids, mir_fast_8_pids = _frontier_presence_pairs(
        candidates
    )
    frontier_pairs_map = fast_pairs if fast else full_pairs
    direct_all_assises = [
        a for a in ALL_394_ORIENTED_ASSISES if a.orientation == "DIRECT"
    ]
    scan2_assises = (
        [ASSISE_BY_INDEX[i] for i in _stratified_assises_24(direct_all_assises)]
        if fast
        else direct_all_assises
    )
    cert_sub_assises = [
        ASSISE_BY_INDEX[i]
        for i in _stratified_assises_40(direct_all_assises, fast=fast)
    ]
    frontier_slots_by_a: dict[int, tuple[str, ...]] = {
        int(a.index): CoreConfig(n_players=a.n_players, peuples=a.peuples).frontier_slots
        for a in direct_all_assises
    }

    mir_pids_stage4 = list(MIRROR_CHECK_PAIR_IDS_FAST if fast else MIRROR_CHECK_PAIR_IDS)
    pair_to_mirror_a: dict[int, tuple[int, int]] = {}
    for pid_m in mir_pids_stage4:
        a_dir = next(
            a
            for a in ALL_394_ORIENTED_ASSISES
            if a.pair_id == pid_m and a.orientation == "DIRECT"
        )
        a_mir = next(
            a
            for a in ALL_394_ORIENTED_ASSISES
            if a.pair_id == pid_m and a.orientation == "MIROIR"
        )
        pair_to_mirror_a[pid_m] = (int(a_dir.index), int(a_mir.index))

    inv_viol = 0
    pool_ctx = multiprocessing.Pool(processes=workers) if workers > 1 else None
    try:
        # ------------------------------------------------------------------
        # Etape 1 : Verification Coeur + Rafraichissement cible des 6 profils
        # ------------------------------------------------------------------
        ref_res, ref_gates, ref_games, ref_dt = run_referentiel_suite(
            workers=workers, fast_smoke=(not full_referentiel), pool=pool_ctx
        )
        if full_referentiel or fast:
            write_referentiel_outputs(
                ref_res,
                ref_gates,
                ref_games,
                ref_dt,
                workers,
                fast_smoke=(not full_referentiel),
                out_dir=fast_dir if fast else None,
            )
        n_ok = sum(1 for g in ref_gates if bool(g["ok"]))
        if n_ok != len(ref_gates):
            failed = [
                f"{g['gate']}: {g['detail']}" for g in ref_gates if not bool(g["ok"])
            ]
            raise RuntimeError("Referentiel non conforme : " + " | ".join(failed))

        inv_viol += sum(int(r.get("inv_viol", 0)) for r in ref_res.values())

        # Volet 1 cible : S00 + 6 profils retouches + partenaires 5 frontieres + duels impactes
        v1_reps = 1 if fast else reps_v1
        base_pids_v1 = fast_16_pids if fast else sorted({a.pair_id for a in direct_all_assises})
        mir_pids_v1 = mir_fast_8_pids if fast else list(MIRROR_CHECK_PAIR_IDS)
        base_assises_v1 = _assises_for_pairs(base_pids_v1, orientation="DIRECT")
        mir_assises_v1 = _assises_for_pairs(mir_pids_v1, orientation="MIROIR")
        chunk_sz = 16

        frontier_by_tid: dict[str, str] = {}
        for fr in candidates["frontiers"]:
            fid = str(fr["frontier_id"])
            for tid in fr["tile_ids"]:
                frontier_by_tid[str(tid)] = fid

        v1_tasks: list[tuple[Any, ...]] = []
        for ch in _chunk_list(base_assises_v1, chunk_sz):
            v1_tasks.append(("S00", (), ch, v1_reps, "NORMAL", "B2_BONNE_MUET", (), True))
        for ch in _chunk_list(mir_assises_v1, chunk_sz):
            v1_tasks.append(
                ("S00_MIRROR", (), ch, v1_reps, "NORMAL", "B2_BONNE_MUET", (), True)
            )

        impacted_duels: list[tuple[str, str, str, str]] = []
        s11_tasks: list[tuple[Any, ...]] = []
        for fr in candidates["frontiers"]:
            fid = str(fr["frontier_id"])
            if fid not in IMPACTED_5_FRONTIER_IDS:
                continue
            t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
            t0_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t0)
            t1_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t1)
            a_list = _assises_for_pairs(frontier_pairs_map[fid], orientation="DIRECT")
            for p0_obj in t0_obj["profiles"]:
                p0 = str(p0_obj["profile_id"])
                k0 = f"{t0}:{p0}"
                for p1_obj in t1_obj["profiles"]:
                    p1 = str(p1_obj["profile_id"])
                    k1 = f"{t1}:{p1}"
                    if k0 not in RETOUCHED_6_SET and k1 not in RETOUCHED_6_SET:
                        continue
                    cell_k = f"{p0}|{p1}"
                    impacted_duels.append((fid, k0, k1, cell_k))
                    for ch in _chunk_list(a_list, chunk_sz):
                        s11_tasks.append(
                            (
                                f"S11|{fid}|{k0}|{k1}",
                                ((t0, p0), (t1, p1)),
                                ch,
                                v1_reps,
                                "NORMAL",
                                "B2_BONNE_MUET",
                                (),
                                True,
                            )
                        )

        s10_needed = tuple(
            sorted(
                set(RETOUCHED_6_PROFILES)
                | {k for _, k0, k1, _ in impacted_duels for k in (k0, k1)}
            )
        )
        for pk in s10_needed:
            tid, pid = pk.split(":")
            fid = frontier_by_tid[tid]
            a_list = _assises_for_pairs(frontier_pairs_map[fid], orientation="DIRECT")
            for ch in _chunk_list(a_list, chunk_sz):
                v1_tasks.append(
                    (
                        f"S10|{pk}",
                        ((tid, pid),),
                        ch,
                        v1_reps,
                        "NORMAL",
                        "B2_BONNE_MUET",
                        (tid,),
                        True,
                    )
                )
        v1_tasks.extend(s11_tasks)

        v1_grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        if workers <= 1 and pool_ctx is None:
            for vt in v1_tasks:
                arm_id, res_v1 = _run_chunk(vt)
                v1_grouped[arm_id].extend(res_v1)
        elif pool_ctx is not None:
            for arm_id, res_v1 in pool_ctx.imap_unordered(_run_chunk, v1_tasks, chunksize=1):
                v1_grouped[arm_id].extend(res_v1)

        inv_viol += sum(
            int(r["inv_viol"]) for rows_l in v1_grouped.values() for r in rows_l
        )
        s00_rows = v1_grouped["S00"]
        s00_mir_rows = v1_grouped.get("S00_MIRROR", [])
        chiral_v1 = _chiral_diff(s00_rows, mirror_rows=s00_mir_rows)
        s00_cache = {(int(r["pair_id"]), int(r["rep_l"])): r for r in s00_rows}

        s10_caches: dict[str, dict[tuple[int, int], float]] = {}
        v1_retouched_metrics: dict[str, dict[str, Any]] = {}
        for pk in s10_needed:
            tid = pk.split(":")[0]
            p_met, s10_map = _summarize_solo(tid, v1_grouped[f"S10|{pk}"], s00_cache)
            s10_caches[pk] = s10_map
            if pk in RETOUCHED_6_SET:
                v1_retouched_metrics[pk] = p_met

        updated_duel_cells: dict[tuple[str, str], tuple[dict[str, Any], float, int]] = {}
        for fid, k0, k1, cell_k in impacted_duels:
            cm, s_se, n_cl = _summarize_duel(
                v1_grouped[f"S11|{fid}|{k0}|{k1}"],
                s00_cache,
                s10_caches[k0],
                s10_caches[k1],
            )
            updated_duel_cells[(fid, cell_k)] = (cm, s_se, n_cl)

        # Volet 2 cible : 36 catalogues equilibres (fast: 12)
        v2_cats = generate_balanced_catalogs(
            candidates, n_catalogs=12 if fast else 36, seed=EXP_SEED_PASSE_4B + 11
        )
        v2_direct_ids, _ = _select_tables(candidates, fast=fast)
        v2_cat_entries = list(enumerate(v2_cats))
        v2_a_chunks = _chunk_list(v2_direct_ids, 4 if fast else 8)
        v2_tasks: list[Any] = [
            (
                v2_cat_entries[i : i + (4 if fast else 6)],
                a_ch,
                "NORMAL",
                "B2_BONNE_MUET",
                EXP_SEED_PASSE_4B + 200,
                False,
            )
            for i in range(0, len(v2_cat_entries), 4 if fast else 6)
            for a_ch in v2_a_chunks
        ]
        v2_rows: list[dict[str, Any]] = []
        if workers <= 1 and pool_ctx is None:
            for t in v2_tasks:
                r_g, _ = _run_targeted_volet2_chunk(t)
                v2_rows.extend(r_g)
        elif pool_ctx is not None:
            for r_g, _ in pool_ctx.imap_unordered(
                _run_targeted_volet2_chunk, v2_tasks, chunksize=1
            ):
                v2_rows.extend(r_g)
        v2_retouched_metrics = _summarize_volet2_targeted(candidates, v2_rows)

        # Volet 3 cible : 60 decisions x 6 avenirs (fast: 6 x 2) sur les 4 explicites
        k_futures = 2 if fast else 6
        target_v3 = 6 if fast else 60
        raw_v3 = _collect_targeted_bifurcations(
            candidates, fast=fast, target_per_profile=target_v3
        )
        v3_tasks = [
            (ck, snap, seq, oa, ob, hist, salts, k_futures, f_seed)
            for (ck, snap, seq, oa, ob, hist, salts, f_seed) in raw_v3
        ]
        v3_grouped: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
        if workers <= 1 and pool_ctx is None:
            for t in v3_tasks:
                ck, d_i, s2_i, es_i = _eval_bifurcation_worker(t)
                v3_grouped[ck].append((d_i, s2_i, es_i))
        elif pool_ctx is not None:
            for ck, d_i, s2_i, es_i in pool_ctx.imap_unordered(
                _eval_bifurcation_worker, v3_tasks, chunksize=4
            ):
                v3_grouped[ck].append((d_i, s2_i, es_i))

        v3_retouched_metrics: dict[str, dict[str, Any]] = {}
        for pk in RETOUCHED_6_PROFILES:
            if pk in RETOUCHED_EXPLICIT_4:
                st_p = _aggregate_vlp(v3_grouped.get(pk, []))
                v2_p = v2_retouched_metrics[pk]
                dom_v = v2_p.get("dom_pct")
                tie_v = v2_p.get("tie_pct")
                st_p["choice_cls"] = _classify_choice(
                    st_p,
                    dom_pct=float(dom_v) if dom_v is not None else None,
                    tie_pct=float(tie_v) if tie_v is not None else None,
                )
                v3_retouched_metrics[pk] = st_p
            else:
                v3_retouched_metrics[pk] = {
                    "n_decisions": 0,
                    "mu_pt": 0.0,
                    "tau_pt": 0.0,
                    "bascule_pct": 0.0,
                    "vlp_pt": 0.0,
                    "end_shift_pct": 0.0,
                    "choice_cls": "AUTOMATIQUE_SILENCIEUX",
                }

        # Fusionner les 6 retouches avec les 68 profils et frontieres existants
        ex_profiles = existing_metrics.get("profiles", {})
        ex_frontiers = existing_metrics.get("frontiers", {})
        merged_profiles: dict[str, dict[str, Any]] = {}
        ordered_pks: list[str] = []
        for tile in candidates["tiles"]:
            tid = str(tile["tile_id"])
            for prof in tile["profiles"]:
                pk = f"{tid}:{prof['profile_id']}"
                ordered_pks.append(pk)
                if pk in RETOUCHED_6_SET:
                    comb: dict[str, Any] = {}
                    comb.update(v1_retouched_metrics[pk])
                    comb.update(v2_retouched_metrics[pk])
                    comb.update(v3_retouched_metrics[pk])
                    if (
                        comb.get("mean_build_turn") is None
                        and comb.get("eco_mean_build_turn") is not None
                    ):
                        comb["mean_build_turn"] = comb["eco_mean_build_turn"]
                    merged_profiles[pk] = comb
                elif isinstance(ex_profiles.get(pk), dict):
                    merged_profiles[pk] = dict(ex_profiles[pk])
                else:
                    merged_profiles[pk] = {
                        "delta_vs_etalon_pct": 0.0,
                        "ci95": [0.0, 0.0],
                        "se_pct": 0.0,
                        "p_raw": 1.0,
                        "p_bh": 1.0,
                        "delta_t7_pct": 0.0,
                        "solo_pct": 60.0,
                        "cvar20_pct": 50.0,
                        "built_rate": 0.0,
                        "mean_build_turn": None,
                        "acts_per_game": 0.0,
                        "material_acts_per_game": 0.0,
                        "material_turns_per_game": 0.0,
                        "rooted_rate": 0.0,
                        "eveil_pct": 0.0,
                        "sommeil_pct": 0.0,
                        "delta_bga_pt": 0.0,
                        "bga_6j_p95": None,
                        "delta_ops": 0.0,
                        "chiral_diff_pt": 0.0,
                        "delta_eco_pct": 0.0,
                        "eco_games": 0,
                        "eco_built_rate": 0.0,
                        "eco_mean_build_turn": None,
                        "eco_material_acts": 0.0,
                        "active_keep_pct": 0.0,
                        "eco_rooted_rate": 0.0,
                        "tve_profile_pct": None,
                        "silent_agency_pct": 0.0,
                        "sa_samples": 0,
                        "bandeau_split": None,
                        "dom_pct": None,
                        "tie_pct": None,
                        "explicit_choice_samples": 0,
                        "delta_spectator_pct": 0.0,
                        "n_decisions": 0,
                        "mu_pt": 0.0,
                        "tau_pt": 0.0,
                        "bascule_pct": 0.0,
                        "vlp_pt": 0.0,
                        "end_shift_pct": 0.0,
                        "choice_cls": "AUTOMATIQUE_SILENCIEUX",
                    }

        q_bhs = benjamini_hochberg(
            [float(merged_profiles[pk].get("p_raw", 1.0)) for pk in ordered_pks]
        )
        for pk, qv in zip(ordered_pks, q_bhs):
            merged_profiles[pk]["p_bh"] = round(qv, 4)

        frontiers_out: dict[str, dict[str, Any]] = {}
        duel_recs: list[tuple[str, str, str, dict[str, Any], float, int]] = []
        duel_count = 0
        for fr in candidates["frontiers"]:
            fid = str(fr["frontier_id"])
            t0, t1 = str(fr["tile_ids"][0]), str(fr["tile_ids"][1])
            t0_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t0)
            t1_obj = next(t for t in candidates["tiles"] if t["tile_id"] == t1)
            p0_ids = [str(p["profile_id"]) for p in t0_obj["profiles"]]
            p1_ids = [str(p["profile_id"]) for p in t1_obj["profiles"]]
            ex_fr = ex_frontiers.get(fid, {})
            ex_cells = ex_fr.get("cells", {}) if isinstance(ex_fr, dict) else {}
            cells: dict[str, dict[str, Any]] = {}
            full_n_cl = max(2, len(full_pairs[fid]))
            for p0 in p0_ids:
                k0 = f"{t0}:{p0}"
                for p1 in p1_ids:
                    k1 = f"{t1}:{p1}"
                    ck = f"{p0}|{p1}"
                    if (fid, ck) in updated_duel_cells:
                        cm, s_se, n_cl = updated_duel_cells[(fid, ck)]
                    elif isinstance(ex_cells.get(ck), dict):
                        cm = dict(ex_cells[ck])
                        ci_ex = cm.get("ci95", [0.0, 0.0])
                        half_ex = 0.5 * (float(ci_ex[1]) - float(ci_ex[0]))
                        n_cl = full_n_cl
                        s_se = half_ex / max(1e-6, t_crit_975(n_cl - 1))
                    else:
                        cm = {
                            "delta_both_pct": 0.0,
                            "both_ci95": [0.0, 0.0],
                            "synergy_2x2_raw_pct": 0.0,
                            "synergy_2x2_pct": 0.0,
                            "ci95": [0.0, 0.0],
                            "eb_ci95": [0.0, 0.0],
                            "both_pct": 60.0,
                            "eveil_pct": 0.0,
                            "sommeil_pct": 0.0,
                            "delta_bga_pt": 0.0,
                            "chiral_diff_pt": 0.0,
                            "games": 0,
                        }
                        s_se = 0.0
                        n_cl = full_n_cl
                    cells[ck] = cm
                    duel_recs.append((k0, k1, ck, cm, s_se, n_cl))
                    duel_count += 1
            frontiers_out[fid] = {
                "t0": t0,
                "t1": t1,
                "p0_ids": p0_ids,
                "p1_ids": p1_ids,
                "cells": cells,
            }

        raw_syns = [float(cm.get("synergy_2x2_raw_pct", 0.0)) for _, _, _, cm, _, _ in duel_recs]
        syn_vars = [s_se * s_se for _, _, _, _, s_se, _ in duel_recs]
        eb_shrunk = empirical_bayes_shrink(raw_syns, syn_vars)
        duels_by_prof: dict[str, list[tuple[str, float, bool]]] = defaultdict(list)
        for (k0, k1, _, cm, s_se, n_cl), shr_mu in zip(duel_recs, eb_shrunk):
            raw_v = float(cm.get("synergy_2x2_raw_pct", 0.0))
            w = max(0.0, min(1.0, shr_mu / raw_v)) if abs(raw_v) > 1e-12 else 0.0
            post_se = s_se * (w**0.5)
            half = t_crit_975(max(1, n_cl - 1)) * post_se
            shr_lo = shr_mu - half
            shr_hi = shr_mu + half
            cm["synergy_2x2_pct"] = round(shr_mu, 2)
            cm["eb_ci95"] = [round(shr_lo, 2), round(shr_hi, 2)]
            is_sig = shr_lo > 0.0 or shr_hi < 0.0
            duels_by_prof[k0].append((k1, shr_mu, is_sig))
            duels_by_prof[k1].append((k0, shr_mu, is_sig))

        for k, m in merged_profiles.items():
            partners = duels_by_prof.get(k, [])
            if partners:
                best_p, best_s, best_sig = max(
                    partners, key=lambda it: (it[1], 1 if it[2] else 0, it[0])
                )
                m["best_partner_profile"] = best_p
                m["synergy_2x2_pct"] = round(best_s, 2)
                m["synergy_significant"] = bool(best_sig)

        # ------------------------------------------------------------------
        # Etape 2 : Scan exact des 768 catalogues par deduplication locale
        # ------------------------------------------------------------------
        all_768 = enumerate_768_catalogs()
        twist_profiles = frozenset(
            f"{t['tile_id']}:{p['profile_id']}"
            for t in candidates["tiles"]
            for p in t["profiles"]
            if str(p["nature"]) == "TWIST"
        )
        continuous_profiles = frozenset(
            f"{t['tile_id']}:{p['profile_id']}"
            for t in candidates["tiles"]
            for p in t["profiles"]
            if bool(p["is_continuous"])
        )
        agency_ok_profiles = frozenset(
            pk
            for t in candidates["tiles"]
            for p in t["profiles"]
            for pk in (f"{t['tile_id']}:{p['profile_id']}",)
            if (
                float(merged_profiles[pk].get("vlp_pt") or 0.0) >= 0.15
                or float(merged_profiles[pk].get("silent_agency_pct") or 0.0) >= 2.0
                or (
                    str(p["window_tag"]) in {"DECOMPTE_FINAL", "FIN_TOUR_7"}
                    and float(merged_profiles[pk].get("material_acts_per_game") or 0.0)
                    > 0.0
                )
            )
        )

        uniq_scan2_set: set[tuple[int, tuple[str, ...]]] = set()
        for a in scan2_assises:
            a_idx = int(a.index)
            fslots = frontier_slots_by_a[a_idx]
            for cat in all_768:
                uniq_scan2_set.add((a_idx, tuple(cat[tid] for tid in fslots)))
        uniq_scan2_list = sorted(uniq_scan2_set)

        scan2_reps = 1 if fast else reps_scan2
        chunk_s2 = max(1, min(16, math.ceil(len(uniq_scan2_list) / float(max(1, workers * 4)))))
        s2_tasks = [
            (
                uniq_scan2_list[i : i + chunk_s2],
                scan2_reps,
                "NORMAL",
                "B2_BONNE_MUET",
                EXP_SEED_PASSE_4B,
                twist_profiles,
            )
            for i in range(0, len(uniq_scan2_list), chunk_s2)
        ]

        local_cache_scan2: dict[tuple[int, tuple[str, ...]], dict[str, Any]] = {}
        if workers <= 1 and pool_ctx is None:
            for t in s2_tasks:
                for k, v in _run_local_config_chunk(t):
                    local_cache_scan2[k] = v
        elif pool_ctx is not None:
            for res_l in pool_ctx.imap_unordered(
                _run_local_config_chunk, s2_tasks, chunksize=1
            ):
                for k, v in res_l:
                    local_cache_scan2[k] = v
        inv_viol += sum(int(v["inv_viol"]) for v in local_cache_scan2.values())

        # ------------------------------------------------------------------
        # Etape 3 : Fonction objectif J(/100) & Selection des 3 Finalistes
        # ------------------------------------------------------------------
        scored_768: list[tuple[int, dict[str, str], dict[str, Any]]] = []
        for idx_c, cat in enumerate(all_768):
            sc_obj = _score_catalog_from_cache(
                cat,
                scan2_assises,
                frontier_slots_by_a,
                local_cache_scan2,
                twist_set=twist_profiles,
                continuous_set=continuous_profiles,
                agency_ok_set=agency_ok_profiles,
            )
            scored_768.append((idx_c, cat, sc_obj))

        # Tableau d'effet marginal moyen des 9 tuiles reouvertes
        marginal_9: list[dict[str, Any]] = []
        for tid in list(CERCLE_1_OPTIONS) + list(CERCLE_2_OPTIONS):
            circle_num = 1 if tid in CERCLE_1_OPTIONS else 2
            opts = CERCLE_1_OPTIONS[tid] if circle_num == 1 else CERCLE_2_OPTIONS[tid]
            for pid in opts:
                sub = [sc for _i, cat, sc in scored_768 if cat[tid] == pid]
                cnt = max(1, len(sub))
                marginal_9.append(
                    {
                        "tile_id": tid,
                        "circle": circle_num,
                        "profile_id": pid,
                        "n_catalogs": len(sub),
                        "mean_j": round(sum(float(x["j_raw"]) for x in sub) / float(cnt), 3),
                        "mean_ed_pct": round(
                            sum(float(x["mean_ed_pct"]) for x in sub) / float(cnt), 2
                        ),
                        "mean_tve_3p_worst4_pct": round(
                            sum(float(x["tve_3p_worst4_pct"]) for x in sub) / float(cnt), 2
                        ),
                        "mean_worst_spec_pct": round(
                            sum(float(x["spectator_worst_peuple_pct"]) for x in sub)
                            / float(cnt),
                            2,
                        ),
                        "mean_bga_pt": round(
                            sum(float(x["bga_pt_mean"]) for x in sub) / float(cnt), 3
                        ),
                    }
                )

        def _reopened9(cat: dict[str, str]) -> dict[str, str]:
            return {k: cat[k] for k in list(CERCLE_1_OPTIONS) + list(CERCLE_2_OPTIONS)}

        def _reopened_tuple(cat: dict[str, str]) -> tuple[str, ...]:
            return tuple(cat[k] for k in list(CERCLE_1_OPTIONS) + list(CERCLE_2_OPTIONS))

        # Finaliste 1 : Panel Initial 25 + 5 Retouche
        f1_entry = next(
            it
            for it in scored_768
            if all(it[1][k] == AUTHOR_INITIAL_9[k] for k in AUTHOR_INITIAL_9)
        )

        # Finaliste 2 : Max J parmi les 48 du Cercle 1 (Cercle 2 == AUTHOR_INITIAL_9) avec >= 2 diffs dans Cercle 1
        c1_cands = [
            it
            for it in scored_768
            if all(it[1][k] == AUTHOR_INITIAL_9[k] for k in CERCLE_2_OPTIONS)
            and sum(1 for k in CERCLE_1_OPTIONS if it[1][k] != AUTHOR_INITIAL_9[k]) >= 2
        ]
        f2_entry = max(
            c1_cands,
            key=lambda it: (float(it[2]["j_raw"]), _reopened_tuple(it[1])),
        )

        # Finaliste 3 : Max J parmi les 768 avec >= 2 diffs dans Cercle 2 vs Finaliste 2 ET dist totale >= 3 vs Initial
        c3_cands = [
            it
            for it in scored_768
            if sum(1 for k in CERCLE_2_OPTIONS if it[1][k] != f2_entry[1][k]) >= 2
            and sum(1 for k in AUTHOR_INITIAL_9 if it[1][k] != AUTHOR_INITIAL_9[k]) >= 3
        ]
        f3_entry = max(
            c3_cands,
            key=lambda it: (float(it[2]["j_raw"]), _reopened_tuple(it[1])),
        )

        finalist_defs = [
            (
                "CAT_1_PANEL_INITIAL",
                1,
                "1. Votre Panel 25 + 5 Retouché",
                "Référence auteur (0 échange sur vos 9 arbitrages initiaux)",
                "Conserve intégralement vos 25 premiers choix et les 5 retouches de la Passe 4B.",
                f1_entry,
            ),
            (
                "CAT_2_CERCLE_1",
                2,
                "2. Équilibre Maillage & Petites Tables",
                "Optimisation du Cercle 1 (Rêves & Nids réouverts, Gardiens inchangés)",
                "Ajuste uniquement les tuiles oniriques et de croissance pour dynamiser les tables à 3 joueurs.",
                f2_entry,
            ),
            (
                "CAT_3_OPTIMUM_COMPLET",
                3,
                "3. Optimum Complet des Moteurs",
                "Optimisation conjointe des Cercles 1 et 2 sur les 768 catalogues",
                "Explore aussi les 4 Gardiens réouverts pour maximiser équité, participation et variété des fins.",
                f3_entry,
            ),
        ]
        finalists_cats = {fid: ent[1] for fid, _, _, _, _, ent in finalist_defs}

        # ------------------------------------------------------------------
        # Etape 4 : Certification multi-doctrines et 4 difficultes
        # ------------------------------------------------------------------
        cert_nor_assises = scan2_assises if fast else direct_all_assises
        norm_reps = 1 if fast else reps_cert
        sub_reps = 1 if fast else 2
        stage4_arm_specs = (
            (
                "NOR_B3",
                cert_sub_assises,
                sub_reps,
                "NORMAL",
                "B3_EXCELLENTE_MUET",
                EXP_SEED_PASSE_4B + 2000,
            ),
            (
                "NORM_CERT",
                cert_nor_assises,
                norm_reps,
                "NORMAL",
                "B2_BONNE_MUET",
                EXP_SEED_PASSE_4B + 1000,
            ),
            (
                "NOR_S2",
                cert_sub_assises,
                sub_reps,
                "NORMAL",
                "S2_RUSH_EVEIL",
                EXP_SEED_PASSE_4B + 3000,
            ),
            (
                "NOR_S3",
                cert_sub_assises,
                sub_reps,
                "NORMAL",
                "S3_RUSH_SOMMEIL",
                EXP_SEED_PASSE_4B + 4000,
            ),
            (
                "DEC_B2",
                cert_sub_assises,
                sub_reps,
                "DECOUVERTE",
                "B2_BONNE_MUET",
                EXP_SEED_PASSE_4B + 5000,
            ),
            (
                "TEN_B2",
                cert_sub_assises,
                sub_reps,
                "TENDU",
                "B2_BONNE_MUET",
                EXP_SEED_PASSE_4B + 6000,
            ),
            (
                "EXP_B2",
                cert_sub_assises,
                sub_reps,
                "EXPERT",
                "B2_BONNE_MUET",
                EXP_SEED_PASSE_4B + 7000,
            ),
        )
        stage4_tasks: list[tuple[str, Any]] = []
        for arm_id, arm_assises, arm_reps, diff_k, bot_k, arm_seed in stage4_arm_specs:
            uniq_arm_items: list[tuple[int, tuple[str, ...]]] = []
            seen_arm_keys: set[tuple[int, tuple[str, ...]]] = set()
            for cat in finalists_cats.values():
                for a in arm_assises:
                    a_idx = int(a.index)
                    lkey = tuple(cat[tid] for tid in frontier_slots_by_a[a_idx])
                    k = (a_idx, lkey)
                    if k not in seen_arm_keys:
                        seen_arm_keys.add(k)
                        uniq_arm_items.append(k)
            chunk_arm = (
                1
                if bot_k == "B3_EXCELLENTE_MUET"
                else max(
                    1,
                    min(
                        16,
                        math.ceil(len(uniq_arm_items) / float(max(1, workers * 3))),
                    ),
                )
            )
            for i in range(0, len(uniq_arm_items), chunk_arm):
                stage4_tasks.append(
                    (
                        arm_id,
                        (
                            uniq_arm_items[i : i + chunk_arm],
                            arm_reps,
                            diff_k,
                            bot_k,
                            arm_seed,
                            twist_profiles,
                        ),
                    )
                )

        stage4_caches: dict[
            str, dict[tuple[int, tuple[str, ...]], dict[str, Any]]
        ] = defaultdict(dict)
        if workers <= 1 and pool_ctx is None:
            for st_task in stage4_tasks:
                arm_tag, res_l = _run_tagged_local_config_chunk(st_task)
                for k, v in res_l:
                    stage4_caches[arm_tag][k] = v
        elif pool_ctx is not None:
            for arm_tag, res_l in pool_ctx.imap_unordered(
                _run_tagged_local_config_chunk, stage4_tasks, chunksize=1
            ):
                for k, v in res_l:
                    stage4_caches[arm_tag][k] = v

        arm_assises_map = {
            arm_id: arm_assises for arm_id, arm_assises, *_ in stage4_arm_specs
        }
        for arm_id in arm_assises_map:
            inv_viol += sum(int(v["inv_viol"]) for v in stage4_caches[arm_id].values())
        stage4_summaries = {
            arm_id: {
                fid: _score_catalog_from_cache(
                    cat,
                    arm_assises_map[arm_id],
                    frontier_slots_by_a,
                    stage4_caches[arm_id],
                    twist_set=twist_profiles,
                    continuous_set=continuous_profiles,
                    agency_ok_set=agency_ok_profiles,
                )
                for fid, cat in finalists_cats.items()
            }
            for arm_id in arm_assises_map
        }
        norm_cert_by_f = stage4_summaries["NORM_CERT"]
        robust_by_arm = {
            arm_id: stage4_summaries[arm_id]
            for arm_id in ("NOR_B3", "NOR_S2", "NOR_S3", "DEC_B2", "TEN_B2", "EXP_B2")
        }

        # Controle chiral exact sur les 3 finalistes
        mir_items: list[tuple[str, int, dict[str, str]]] = []
        for fid, cat in finalists_cats.items():
            for pid_m in mir_pids_stage4:
                a_dir_i, a_mir_i = pair_to_mirror_a[pid_m]
                mir_items.append((f"{fid}|D", a_dir_i, cat))
                mir_items.append((f"{fid}|M", a_mir_i, cat))
        mir_chunks = [
            (mir_items[i : i + 8], EXP_SEED_PASSE_4B + 1200)
            for i in range(0, len(mir_items), 8)
        ]
        mir_res: dict[tuple[str, int], dict[str, float]] = {}
        if workers <= 1 and pool_ctx is None:
            for mt in mir_chunks:
                for lbl, pm, sc in _run_mirror_check_chunk(mt):
                    fid_m, side_m = lbl.split("|")
                    mir_res.setdefault((fid_m, pm), {})[side_m] = sc
        elif pool_ctx is not None:
            for res_m in pool_ctx.imap_unordered(
                _run_mirror_check_chunk, mir_chunks, chunksize=1
            ):
                for lbl, pm, sc in res_m:
                    fid_m, side_m = lbl.split("|")
                    mir_res.setdefault((fid_m, pm), {})[side_m] = sc

        chiral_finalists = max(
            abs(v["D"] - v["M"]) for v in mir_res.values() if "D" in v and "M" in v
        )
        chiral_max = round(
            max(
                float(ref_res["NOR_BLANC"]["chiral_sym"]["max_abs_diff"]),
                float(ref_res["NOR_ETALON"]["chiral_sym"]["max_abs_diff"]),
                float(chiral_v1),
                float(chiral_finalists),
            ),
            4,
        )
        if chiral_max > 0.0:
            raise RuntimeError(f"Asymetrie chirale detectee : {chiral_max}")
    finally:
        if pool_ctx is not None:
            pool_ctx.close()
            pool_ctx.join()

    if inv_viol != 0:
        raise RuntimeError(f"Violations d'invariants detectees : {inv_viol}")

    finalists_out: list[dict[str, Any]] = []
    for fid, rank, title, subtitle, spirit, (_cidx, cat, scan_sc) in finalist_defs:
        nc = norm_cert_by_f[fid]
        diffs = [
            {
                "tile_id": tid,
                "from_profile": AUTHOR_INITIAL_9[tid],
                "to_profile": cat[tid],
                "circle": 1 if tid in CERCLE_1_OPTIONS else 2,
            }
            for tid in list(CERCLE_1_OPTIONS) + list(CERCLE_2_OPTIONS)
            if cat[tid] != AUTHOR_INITIAL_9[tid]
        ]
        dec_m = robust_by_arm["DEC_B2"][fid]
        ten_m = robust_by_arm["TEN_B2"][fid]
        exp_m = robust_by_arm["EXP_B2"][fid]
        b3_m = robust_by_arm["NOR_B3"][fid]
        s2_m = robust_by_arm["NOR_S2"][fid]
        s3_m = robust_by_arm["NOR_S3"][fid]
        finalists_out.append(
            {
                "id": fid,
                "rank": rank,
                "title": title,
                "subtitle": subtitle,
                "editorial_spirit": spirit,
                "j_score": scan_sc["j_score"],
                "j_breakdown": scan_sc["j_breakdown"],
                "tiles_30": cat,
                "reopened_9": _reopened9(cat),
                "diffs_vs_initial": diffs,
                "counts_nature": scan_sc["counts_nature"],
                "scan_768_metrics": {
                    "mean_ed_pct": scan_sc["mean_ed_pct"],
                    "tve_3p_worst4_pct": scan_sc["tve_3p_worst4_pct"],
                    "spectator_worst_peuple_pct": scan_sc["spectator_worst_peuple_pct"],
                    "bga_pt_mean": scan_sc["bga_pt_mean"],
                },
                "normal_cert": {
                    "mean_ed_pct": nc["mean_ed_pct"],
                    "ci95": nc["ci95"],
                    "cvar20_pct": nc["cvar20_pct"],
                    "t7_pct": nc["t7_pct"],
                    "eveil_pct": nc["eveil_pct"],
                    "sommeil_pct": nc["sommeil_pct"],
                    "bga_pt_mean": nc["bga_pt_mean"],
                    "bga_6j_mean": nc["bga_6j_mean"],
                    "bga_6j_p95": round(nc["bga_6j_mean"], 3),
                    "peuple_team_spread_pt": nc["peuple_team_spread_pt"],
                    "team_ed_by_peuple": nc["team_ed_by_peuple"],
                    "format_spread_pt": nc["format_spread_pt"],
                    "ed_by_n": nc["ed_by_n"],
                    "tve_table_pct": nc["tve_table_pct"],
                    "tve_3p_mean_pct": nc["tve_3p_mean_pct"],
                    "tve_3p_min_pct": nc["tve_3p_min_pct"],
                    "tve_3p_worst4_pct": nc["tve_3p_worst4_pct"],
                    "min_twists_any_table": nc["min_twists_any_table"],
                    "spectator_mean_pct": nc["spectator_mean_pct"],
                    "spectator_worst_peuple_pct": nc["spectator_worst_peuple_pct"],
                    "spectator_by_peuple": nc["spectator_by_peuple"],
                    "mot_mean": nc["mot_mean"],
                    "active_agency_tiles_30": nc["active_agency_tiles_30"],
                },
                "difficulties_4": {
                    "DECOUVERTE": {
                        "mean_ed_pct": dec_m["mean_ed_pct"],
                        "cvar20_pct": dec_m["cvar20_pct"],
                    },
                    "NORMAL": {
                        "mean_ed_pct": nc["mean_ed_pct"],
                        "cvar20_pct": nc["cvar20_pct"],
                    },
                    "TENDU": {
                        "mean_ed_pct": ten_m["mean_ed_pct"],
                        "cvar20_pct": ten_m["cvar20_pct"],
                    },
                    "EXPERT": {
                        "mean_ed_pct": exp_m["mean_ed_pct"],
                        "cvar20_pct": exp_m["cvar20_pct"],
                    },
                },
                "doctrines": {
                    "B3_EXCELLENTE_MUET": {
                        "mean_ed_pct": b3_m["mean_ed_pct"],
                        "eveil_pct": b3_m["eveil_pct"],
                        "sommeil_pct": b3_m["sommeil_pct"],
                    },
                    "RUSH_EVEIL": {
                        "eveil_pct": s2_m["eveil_pct"],
                        "mean_ed_pct": s2_m["mean_ed_pct"],
                    },
                    "RUSH_SOMMEIL": {
                        "sommeil_pct": s3_m["sommeil_pct"],
                        "mean_ed_pct": s3_m["mean_ed_pct"],
                    },
                },
            }
        )

    top_15_j = [
        {
            "rank": rk,
            "j_score": sc["j_score"],
            "reopened_9": _reopened9(cat),
            "mean_ed_pct": sc["mean_ed_pct"],
            "tve_3p_worst4_pct": sc["tve_3p_worst4_pct"],
            "spectator_worst_peuple_pct": sc["spectator_worst_peuple_pct"],
            "bga_pt_mean": sc["bga_pt_mean"],
        }
        for rk, (_ci, cat, sc) in enumerate(
            sorted(scored_768, key=lambda it: float(it[2]["j_raw"]), reverse=True)[:15],
            1,
        )
    ]

    elapsed_s = round(time.perf_counter() - t_start, 2)
    generated_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    catalogs_4b_obj: dict[str, Any] = {
        "generated_at": generated_at,
        "fast_mode": fast,
        "total_catalogs_scanned": len(all_768),
        "unique_local_configs": len(uniq_scan2_list),
        "locked_21": dict(LOCKED_21_PROFILES),
        "cercle_1_options": {k: list(v) for k, v in CERCLE_1_OPTIONS.items()},
        "cercle_2_options": {k: list(v) for k, v in CERCLE_2_OPTIONS.items()},
        "author_initial_9": dict(AUTHOR_INITIAL_9),
        "marginal_effects_9": marginal_9,
        "top_15_j": top_15_j,
        "finalists": finalists_out,
    }

    baseline_summary = existing_metrics.get("baseline_etalon_dual15")
    if not isinstance(baseline_summary, dict):
        s00_scores = [float(r["score_pct"]) for r in s00_rows]
        s00_6j = [float(r["bga_pt"]) for r in s00_rows if int(r["n"]) == 6]
        s00_by_p: dict[int, list[float]] = defaultdict(list)
        for r in s00_rows:
            s00_by_p[int(r["pair_id"])].append(float(r["score_pct"]))
        b_mu, b_se, b_lo, b_hi = cluster_ci95(
            [sum(v) / float(len(v)) for v in s00_by_p.values()]
        )
        n00 = max(1, len(s00_rows))
        baseline_summary = {
            "mean_pct": round(b_mu, 2),
            "se_197": round(b_se, 2),
            "ci95": [round(b_lo, 2), round(b_hi, 2)],
            "cvar20_pct": round(cvar20(s00_scores), 2),
            "bga_pt": round(sum(float(r["bga_pt"]) for r in s00_rows) / float(n00), 3),
            "bga_6j_p95": round(percentile(s00_6j, 95.0), 3) if s00_6j else None,
            "ops": round(sum(float(r["ops"]) for r in s00_rows) / float(n00), 2),
            "eveil_pct": round(
                100.0 * sum(int(r["ev"]) for r in s00_rows) / float(n00), 1
            ),
            "sommeil_pct": round(
                100.0 * sum(int(r["som"]) for r in s00_rows) / float(n00), 1
            ),
            "chiral_diff_pt": round(chiral_v1, 4),
            "games": len(s00_rows) + len(s00_mir_rows),
        }

    studio_payload: dict[str, Any] = {
        "schema_version": "9.4b",
        "generated_at": generated_at,
        "fast_mode": fast,
        "elapsed_s": elapsed_s,
        "workers": workers,
        "engine_bots_sha256": sha256,
        "invariant_violations": inv_viol,
        "chiral_check_max_diff": chiral_max,
        "baseline_etalon_dual15": baseline_summary,
        "experience_summary": existing_metrics.get("experience_summary"),
        "top_synergies_any_frontier": existing_metrics.get(
            "top_synergies_any_frontier", []
        ),
        "profiles_count": len(merged_profiles),
        "duels_count": duel_count,
        "profiles": merged_profiles,
        "frontiers": frontiers_out,
        "catalogs_4b": catalogs_4b_obj,
    }

    digest_obj = _build_digest_passe_4b(
        generated_at=generated_at,
        fast=fast,
        sha256=sha256,
        invariant_violations=inv_viol,
        chiral_max=chiral_max,
        elapsed_s=elapsed_s,
        ref_gates=ref_gates,
        merged_profiles=merged_profiles,
        catalogs_4b=catalogs_4b_obj,
    )
    digest_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    digest_bytes = len(digest_txt.encode("utf-8"))
    if digest_bytes >= 32_768:
        raise RuntimeError(
            f"Digest passe_4b trop volumineux : {digest_bytes} octets >= 32768"
        )

    report_md = _render_rapport_passe_4b(
        generated_at=generated_at,
        fast=fast,
        sha256=sha256,
        invariant_violations=inv_viol,
        chiral_max=chiral_max,
        elapsed_s=elapsed_s,
        workers=workers,
        ref_gates=ref_gates,
        merged_profiles=merged_profiles,
        catalogs_4b=catalogs_4b_obj,
    )

    if fast:
        fast_dir.mkdir(parents=True, exist_ok=True)
        (fast_dir / "studio_metrics_v9.json").write_text(
            json.dumps(studio_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (fast_dir / "rapport_passe_4b.md").write_text(
            report_md, encoding="utf-8", newline="\n"
        )
        (fast_dir / "digest_passe_4b.json").write_text(
            digest_txt + "\n", encoding="utf-8", newline="\n"
        )
    else:
        met_p = ROOT / "data" / "studio_metrics_v9.json"
        rap_p = ROOT / "data" / "rapports" / "rapport_passe_4b.md"
        dig_p = ROOT / "data" / "digests_executifs" / "digest_passe_4b.json"
        met_p.parent.mkdir(parents=True, exist_ok=True)
        rap_p.parent.mkdir(parents=True, exist_ok=True)
        dig_p.parent.mkdir(parents=True, exist_ok=True)
        met_p.write_text(
            json.dumps(studio_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        rap_p.write_text(report_md, encoding="utf-8", newline="\n")
        dig_p.write_text(digest_txt + "\n", encoding="utf-8", newline="\n")
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_studio_v9.py")],
            cwd=str(ROOT),
            check=True,
        )
        subprocess.run(
            [sys.executable, str(ROOT / "verify_lot.py")],
            cwd=str(ROOT),
            check=True,
        )

    print(
        f"[passe_4b] OK | fast={fast} | 768cats ({len(uniq_scan2_list)} uniq) | "
        f"chiral={chiral_max:.4f} | digest={digest_bytes}o | {elapsed_s:.2f}s"
    )
    for f in finalists_out:
        nc = f["normal_cert"]
        diffs = ", ".join(f"{d['tile_id']}:{d['to_profile']}" for d in f["diffs_vs_initial"]) or "0 diff"
        print(
            f"  -> {f['title']} | J={f['j_score']:.2f} | ED={nc['mean_ed_pct']:.2f}% | "
            f"TVE3J={nc['tve_3p_mean_pct']:.1f}% (p4={nc['tve_3p_worst4_pct']:.1f}%) | "
            f"Spec={nc['spectator_mean_pct']:.1f}% (maxP={nc['spectator_worst_peuple_pct']:.1f}%) | "
            f"[{diffs}]"
        )
    return studio_payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Passe 4B : retouches scellees, scan exact des 768 catalogues & 3 finalistes."
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, os.cpu_count() or 2)
    )
    parser.add_argument("--fast", action="store_true")
    parser.add_argument("--full-referentiel", action="store_true")
    args = parser.parse_args()
    run_passe_4b(
        workers=max(1, int(args.workers)),
        fast=bool(args.fast),
        full_referentiel=bool(args.full_referentiel),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
