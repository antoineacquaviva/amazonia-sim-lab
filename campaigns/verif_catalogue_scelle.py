"""Verification complete du Catalogue Scelle V9 & Horlogerie pre-Temps 5 (4 Volets)."""

from __future__ import annotations

import argparse
import importlib.util
import json
import multiprocessing
import os
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bots import AttentiveCoreAgent, make_agent
from campaigns.experience_joueur_3ter import (
    _TILE_FAM_TO_MOT,
    MOT_FAMILIES,
    _ExperienceInstrumentedAgent,
    _is_twist_lived_on_time,
)
from campaigns.referentiel import FORMATS_N, MIRROR_CHECK_PAIR_IDS
from campaigns.stats import (
    cluster_ci95,
    compute_engine_bots_sha256,
    cvar20,
    percentile,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    CoreAgent,
    CoreConfig,
    CoreState,
    GameOver,
    PlayerObs,
    build_candidate_catalog,
    list_legal_wave_targets,
    load_candidates_v9,
    own_frontier_slots,
    run_step1_menace,
    run_step2_wave,
    run_step3_constructions,
    run_step4_assaut,
    run_step5_bilan_menage,
)

ROOT: Path = Path(__file__).resolve().parent.parent
EXP_SEED_VERIF: int = 20261218
PEUPLE_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
DIFFICULTIES_4: tuple[str, ...] = ("DECOUVERTE", "NORMAL", "TENDU", "EXPERT")

FAST_16_PAIR_IDS: tuple[int, ...] = (
    1,
    4,
    6,
    7,
    15,
    16,
    17,
    19,
    32,
    43,
    51,
    74,
    79,
    113,
    138,
    141,
)
FAST_6_MIRROR_PAIR_IDS: tuple[int, ...] = (4, 16, 32, 51, 79, 138)
FAST_4_STRAT_PAIR_IDS: tuple[int, ...] = (4, 32, 79, 138)

VOLET2_FAST_ARMS: tuple[str, ...] = (
    "B0_HASARD",
    "B1_MYOPE",
    "B1_5_OCCASIONNEL",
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
VOLET2_HEAVY_ARMS: tuple[str, ...] = (
    "B3_EXCELLENTE_MUET",
    "B4_EXCELLENTE_OUVERT",
)
VOLET2_ARM_ORDER: tuple[str, ...] = (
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
SPECIALIZED_DOCTRINES: tuple[str, ...] = (
    "S1_FORET_PURE",
    "S2_RUSH_EVEIL",
    "S3_RUSH_SOMMEIL",
    "S4_CROISSANCE_ESSAIM",
    "S5_SABOTAGE_INTENSIF",
    "S6_CONTROLE_PIEGES_ALT",
)

ASSISE_BY_INDEX: dict[int, Any] = {
    int(a.index): a for a in ALL_394_ORIENTED_ASSISES
}


def load_sealed_catalog_v9(root: Path = ROOT) -> dict[str, Any]:
    path = root / "contracts" / "catalog_scelle_v9.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("tiles"), dict):
        raise TypeError(f"Format invalide dans {path}")
    if len(data["tiles"]) != 30:
        raise ValueError(f"Attendu 30 tuiles dans {path}, trouve {len(data['tiles'])}")
    return data


def play_game_stepwise(
    st: CoreState,
    agent: CoreAgent,
    *,
    check_invariants: bool = True,
    continuous_tids: frozenset[str] = frozenset(),
) -> tuple[GameOver, dict[str, Any]]:
    """Pilote par etapes publiques identique a play_game, mesurant Repousse ED et lois continues."""
    cfg = st.cfg
    n = cfg.n_players
    max_cont_active = 0
    ed_repousse: dict[str, Any] | None = None

    while True:
        run_step1_menace(st, track=True)
        run_step2_wave(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        run_step3_constructions(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        if ed_repousse is None and continuous_tids:
            cur_cont = sum(
                1
                for sl, tid in enumerate(cfg.frontier_slots)
                if st.slot_status[sl] == STATUS_ACTIVE and tid in continuous_tids
            )
            max_cont_active = max(max_cont_active, cur_cont)

        run_step4_assaut(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        pre_souches: list[int] | None = None
        pre_arbres: list[int] | None = None
        pre_insectes: list[int] | None = None
        if ed_repousse is None:
            pre_souches = [sum(st.souches[r]) for r in range(n)]
            pre_arbres = [sum(st.arbres[r]) for r in range(n)]
            pre_insectes = [sum(st.insectes[r]) for r in range(n)]

        go = run_step5_bilan_menage(
            st, agent, check_invariants=check_invariants, track=True
        )
        if ed_repousse is None and (st.post_early_victory or go is not None):
            assert (
                pre_souches is not None
                and pre_arbres is not None
                and pre_insectes is not None
            )
            snap = st.metrics.ed_snapshot
            if st.post_early_victory and snap is not None:
                ed_slot_status = [int(x) for x in snap["slot_status"]]
                ed_trees_after = [int(x) for x in snap["trees_by_ray"]]
            else:
                ed_slot_status = [int(x) for x in st.slot_status]
                ed_trees_after = [sum(st.arbres[r]) for r in range(n)]

            sl_r6 = cfg.slot_of_tile("R6")
            r6a_on = (
                sl_r6 is not None
                and ed_slot_status[sl_r6] in (STATUS_ACTIVE, STATUS_REPOUSSE)
                and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
            )
            r6a_convertis = [
                min(pre_souches[r], pre_insectes[r]) if r6a_on else 0 for r in range(n)
            ]
            souches_dispo = [pre_souches[r] - r6a_convertis[r] for r in range(n)]
            fleches_quota = [0] * n
            for sl in range(2 * n):
                if ed_slot_status[sl] == STATUS_REPOUSSE:
                    motif = cfg.tile_spec(cfg.frontier_slots[sl]).repousse_motif
                    r_o, r_v = cfg.frontier_rays(sl)
                    fleches_quota[r_o] += 2 if motif == "[2]" else 1
                    if motif == "[1+1]":
                        fleches_quota[r_v] += 1
            arbres_convertis = [min(souches_dispo[r], fleches_quota[r]) for r in range(n)]
            fleches_perdues = [max(0, fleches_quota[r] - souches_dispo[r]) for r in range(n)]
            souches_orphelines = [
                max(0, souches_dispo[r] - fleches_quota[r]) for r in range(n)
            ]
            for r in range(n):
                if (
                    pre_arbres[r] + r6a_convertis[r] + arbres_convertis[r]
                    != ed_trees_after[r]
                ):
                    raise AssertionError(
                        f"Bilan Souches/Fleches incoherent sur rayon {r}: "
                        f"{pre_arbres[r]}+{r6a_convertis[r]}+{arbres_convertis[r]} != {ed_trees_after[r]}"
                    )
            ed_repousse = {
                "r6a_convertis": r6a_convertis,
                "souches_dispo": souches_dispo,
                "fleches_quota": fleches_quota,
                "arbres_convertis": arbres_convertis,
                "fleches_perdues": fleches_perdues,
                "souches_orphelines": souches_orphelines,
                "max_cont_active": max_cont_active,
            }

        if go is not None:
            assert ed_repousse is not None
            return go, ed_repousse


@dataclass
class _VerifInstrumentedAgent(_ExperienceInstrumentedAgent):
    """Instrumente les 4 Piliers et bandeaux en n'activant sa_checks que sur rep_l == 0."""

    enable_sa: bool = True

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

        if self.enable_sa and len(legal) >= 2 and obs.cfg.custom_catalog is not None:
            st = obs._st
            saved_salts = list(self.base._salts)
            saved_cache_active = st._step2_cache_active
            try:
                st._step2_cache_active = False
                for sl, tid in enumerate(obs.cfg.frontier_slots):
                    if st.slot_status[sl] != STATUS_ACTIVE:
                        continue
                    orig_spec = self.cat_specs[tid]
                    if orig_spec.effect_kind in ("ETALON", "NEUTRE"):
                        continue
                    parts = orig_spec.effect_kind.split("_", 2)
                    prof_key = f"{parts[0]}:{parts[1]}"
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
                st._step2_cache_active = saved_cache_active
                self.base._salts[:] = saved_salts
        return chosen


def _select_assises(*, fast: bool) -> dict[str, Any]:
    direct_all = [
        a for a in ALL_394_ORIENTED_ASSISES if a.orientation == "DIRECT"
    ]
    mirror_by_pair = {
        a.pair_id: a
        for a in ALL_394_ORIENTED_ASSISES
        if a.orientation == "MIROIR"
    }
    direct_by_pair = {a.pair_id: a for a in direct_all}

    if fast:
        direct_assises = [direct_by_pair[p] for p in FAST_16_PAIR_IDS]
        mirror_assises = [mirror_by_pair[p] for p in FAST_6_MIRROR_PAIR_IDS]
        strat60_assises = [direct_by_pair[p] for p in FAST_4_STRAT_PAIR_IDS]
    else:
        direct_assises = direct_all
        # 32 miroirs stratifies (8x3J + 8x4J + 8x5J + 8x6J), incluant MIRROR_CHECK_PAIR_IDS
        mir_pids: list[int] = list(MIRROR_CHECK_PAIR_IDS)
        mir_set = set(mir_pids)
        for nf in FORMATS_N:
            existing_n = [p for p in mir_pids if direct_by_pair[p].n_players == nf]
            need = 8 - len(existing_n)
            if need > 0:
                pool_n = [
                    a.pair_id
                    for a in direct_all
                    if a.n_players == nf and a.pair_id not in mir_set
                ]
                step = max(1, len(pool_n) // need)
                picks = pool_n[::step][:need]
                for p in picks:
                    mir_pids.append(p)
                    mir_set.add(p)
        mirror_assises = [mirror_by_pair[p] for p in sorted(mir_pids)]

        # 60 tables stratifiees pour B3 / B4 (20x3J + 15x4J + 15x5J + 10x6J)
        strat60_assises = []
        for nf, q in ((3, 20), (4, 15), (5, 15), (6, 10)):
            pool = [a for a in direct_all if a.n_players == nf]
            if q >= len(pool):
                strat60_assises.extend(pool)
            else:
                step = max(1, len(pool) // q)
                strat60_assises.extend(pool[::step][:q])
        strat60_assises.sort(key=lambda a: a.pair_id)

    return {
        "direct": direct_assises,
        "mirror": mirror_assises,
        "strat60": strat60_assises,
    }


def _chunk_list(items: list[Any], chunk_size: int) -> list[list[Any]]:
    return [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]


def _extract_ed_fields(st: CoreState, go: GameOver) -> dict[str, Any]:
    m = st.metrics
    snap = m.ed_snapshot
    if snap is not None:
        return {
            "ed_pct": 100.0 * float(snap["ratio_arbres"]),
            "ed_score": int(snap["score_arbres"]),
            "t7_pct": 100.0 * go.ratio_arbres,
            "ed_tfin": int(snap["tour_fin"]),
            "cause": str(snap["cause_fin"]),
            "ed_ops": int(snap["phys_ops"]),
            "bga_pt": float(snap["bga_pauses"]) / float(max(1, int(snap["tour_fin"]))),
            "trees_by_ray": [int(x) for x in snap["trees_by_ray"]],
            "built_map": snap["tile_built_by_id"],
            "build_t_map": snap["tile_first_build_turn_by_id"],
            "mat_acts_map": snap["tile_material_acts_by_id"],
            "mat_mask_map": snap["tile_material_turn_mask_by_id"],
            "slot_status": snap["slot_status"],
            "has_early": True,
        }
    return {
        "ed_pct": 100.0 * go.ratio_arbres,
        "ed_score": go.score_arbres,
        "t7_pct": 100.0 * go.ratio_arbres,
        "ed_tfin": go.tour_fin,
        "cause": go.cause_fin,
        "ed_ops": int(m.phys_ops),
        "bga_pt": float(m.bga_pauses) / float(max(1, go.tour_fin)),
        "trees_by_ray": [sum(row) for row in st.arbres],
        "built_map": m.tile_built_by_id,
        "build_t_map": m.tile_first_build_turn_by_id,
        "mat_acts_map": m.tile_material_acts_by_id,
        "mat_mask_map": m.tile_material_turn_mask_by_id,
        "slot_status": list(st.slot_status),
        "has_early": False,
    }


def _run_volet1_chunk(
    task: tuple[
        str,
        list[int],
        int,
        dict[str, str],
        frozenset[str],
        bool,
        bool,
    ],
) -> tuple[str, list[dict[str, Any]]]:
    arm_id, a_indices, reps, sealed_map, continuous_tids, instrument, is_mirror = task
    difficulty = "NORMAL" if arm_id.startswith("NORMAL") else arm_id
    cat_specs = build_candidate_catalog(sealed_map)
    rows: list[dict[str, Any]] = []

    for a_idx in a_indices:
        assise = ASSISE_BY_INDEX[a_idx]
        n = int(assise.n_players)
        peuples: tuple[str, ...] = tuple(assise.peuples)
        for rep_l in range(reps):
            rep_id = int(assise.pair_id) * 100 + rep_l
            cfg = CoreConfig(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_VERIF,
                rep_id=rep_id,
                difficulty=difficulty,
                etalon=True,
                continue_after_early_victory=True,
                custom_catalog=cat_specs,
            )
            st = CoreState(cfg)
            if instrument and not is_mirror:
                inst_ag = _VerifInstrumentedAgent(
                    base=AttentiveCoreAgent(),
                    cat_specs=cat_specs,
                    sa_checks={},
                    sa_changes={},
                    bandeau_counts={},
                    choice_buckets={},
                    choice_n={},
                    choice_ties={},
                    mot_masks=[{} for _ in range(n)],
                    enable_sa=(rep_l == 0),
                )
                go, ed_rep = play_game_stepwise(
                    st,
                    inst_ag,
                    check_invariants=True,
                    continuous_tids=continuous_tids,
                )
            else:
                inst_ag = None
                go, ed_rep = play_game_stepwise(
                    st,
                    AttentiveCoreAgent(),
                    check_invariants=True,
                    continuous_tids=frozenset(),
                )

            errs = st.audit_invariants()
            inv_viol = len(errs)
            if inv_viol > 0:
                raise AssertionError(f"Invariant viole ({arm_id}, {assise.key}): {errs}")

            ed_f = _extract_ed_fields(st, go)
            m = st.metrics
            tpr = float(cfg.trees_per_ray)
            ray_surv = [
                100.0 * float(ed_f["trees_by_ray"][si]) / tpr for si in range(n)
            ]
            ed_tfin = int(ed_f["ed_tfin"])
            built_map = ed_f["built_map"]
            tiles_built_cnt = sum(int(v) for v in built_map.values())

            row: dict[str, Any] = {
                "a_idx": a_idx,
                "pair_id": int(assise.pair_id),
                "rep_l": rep_l,
                "key": str(assise.key),
                "n": n,
                "peuples": peuples,
                "nb_animaux": int(assise.nb_animaux),
                "ed_pct": float(ed_f["ed_pct"]),
                "ed_score": int(ed_f["ed_score"]),
                "t7_pct": float(ed_f["t7_pct"]),
                "has_early": bool(ed_f["has_early"]),
                "ed_tfin": ed_tfin,
                "cause": str(ed_f["cause"]),
                "ed_ops": int(ed_f["ed_ops"]),
                "ops_pt": float(ed_f["ed_ops"]) / float(max(1, ed_tfin)),
                "bga_pt": float(ed_f["bga_pt"]),
                "pre_s": int(m.bga_pre_silence_pauses),
                "mid_s": int(m.bga_mid_strike_interrupts),
                "inv_viol": inv_viol,
                "ray_surv": ray_surv,
                "tiles_built": tiles_built_cnt,
            }

            if inst_ag is not None:
                build_t_map = ed_f["build_t_map"]
                mat_acts_map = ed_f["mat_acts_map"]
                mat_mask_map = ed_f["mat_mask_map"]
                sl_status = ed_f["slot_status"]
                turn_mask_cap = (1 << ed_tfin) - 1
                slots_info: dict[str, tuple[int, int, int, int, int, int, int]] = {}
                for sl, tid in enumerate(cfg.frontier_slots):
                    pid = sealed_map[tid]
                    prof_key = f"{tid}:{pid}"
                    built = 1 if int(built_map.get(tid, 0)) > 0 else 0
                    bt = int(build_t_map.get(tid, 0)) if built else 0
                    mat_acts = int(mat_acts_map.get(tid, 0))
                    mat_mask = int(mat_mask_map.get(tid, 0)) & turn_mask_cap
                    rooted = 1 if sl_status[sl] == STATUS_REPOUSSE else 0
                    active_end = 1 if sl_status[sl] == STATUS_ACTIVE else 0
                    first_mt = (mat_mask & -mat_mask).bit_length() if mat_mask else 0
                    dist_mt = mat_mask.bit_count()
                    slots_info[prof_key] = (
                        built,
                        bt,
                        mat_acts,
                        first_mt,
                        dist_mt,
                        rooted,
                        active_end,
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

                row.update(
                    {
                        "slots": slots_info,
                        "seat_spect": seat_spect,
                        "sa_checks": inst_ag.sa_checks,
                        "sa_changes": inst_ag.sa_changes,
                        "bandeau_counts": inst_ag.bandeau_counts,
                        "choice_buckets": inst_ag.choice_buckets,
                        "choice_n": inst_ag.choice_n,
                        "choice_ties": inst_ag.choice_ties,
                        "ed_repousse": ed_rep,
                    }
                )
            rows.append(row)
    return arm_id, rows


def _run_volet2_chunk(
    task: tuple[str, list[tuple[int, int]], dict[str, str]],
) -> tuple[str, list[dict[str, Any]]]:
    bot_kind, items, sealed_map = task
    cat_specs = build_candidate_catalog(sealed_map)
    rows: list[dict[str, Any]] = []
    for a_idx, rep_l in items:
        assise = ASSISE_BY_INDEX[a_idx]
        n = int(assise.n_players)
        peuples: tuple[str, ...] = tuple(assise.peuples)
        rep_id = int(assise.pair_id) * 100 + rep_l
        cfg = CoreConfig(
            n_players=n,
            peuples=peuples,
            exp_seed=EXP_SEED_VERIF,
            rep_id=rep_id,
            difficulty="NORMAL",
            etalon=True,
            continue_after_early_victory=False,
            custom_catalog=cat_specs,
        )
        st = CoreState(cfg)
        ag: CoreAgent = make_agent(bot_kind)
        go, _ = play_game_stepwise(st, ag, check_invariants=True)
        errs = st.audit_invariants()
        inv_viol = len(errs)
        if inv_viol > 0:
            raise AssertionError(f"Invariant viole ({bot_kind}, {assise.key}): {errs}")
        m = st.metrics
        rows.append(
            {
                "a_idx": a_idx,
                "pair_id": int(assise.pair_id),
                "rep_l": rep_l,
                "n": n,
                "ed_pct": 100.0 * go.ratio_arbres,
                "cause": str(go.cause_fin),
                "bga_pt": float(m.bga_pauses) / float(max(1, go.tour_fin)),
                "tiles_built": int(m.tiles_total),
                "pre_s": int(m.bga_pre_silence_pauses),
                "mid_s": int(m.bga_mid_strike_interrupts),
                "inv_viol": inv_viol,
            }
        )
    return bot_kind, rows


def _run_volet4_chunk(
    task: tuple[str, str, list[tuple[int, int]], dict[str, str]],
) -> tuple[str, str, list[dict[str, Any]]]:
    tid, repl_mode, items, sealed_map = task
    mod_map = dict(sealed_map)
    mod_map[tid] = repl_mode
    cat_specs = build_candidate_catalog(mod_map)
    rows: list[dict[str, Any]] = []
    for a_idx, rep_l in items:
        assise = ASSISE_BY_INDEX[a_idx]
        rep_id = int(assise.pair_id) * 100 + rep_l
        cfg = CoreConfig(
            n_players=int(assise.n_players),
            peuples=tuple(assise.peuples),
            exp_seed=EXP_SEED_VERIF,
            rep_id=rep_id,
            difficulty="NORMAL",
            etalon=True,
            continue_after_early_victory=True,
            custom_catalog=cat_specs,
        )
        st = CoreState(cfg)
        go, _ = play_game_stepwise(st, AttentiveCoreAgent(), check_invariants=True)
        errs = st.audit_invariants()
        inv_viol = len(errs)
        if inv_viol > 0:
            raise AssertionError(
                f"Invariant viole (LOO {tid}->{repl_mode}, {assise.key}): {errs}"
            )
        ed_f = _extract_ed_fields(st, go)
        m = st.metrics
        rows.append(
            {
                "a_idx": a_idx,
                "pair_id": int(assise.pair_id),
                "rep_l": rep_l,
                "ed_pct": float(ed_f["ed_pct"]),
                "bga_pt": float(ed_f["bga_pt"]),
                "pre_s": int(m.bga_pre_silence_pauses),
                "mid_s": int(m.bga_mid_strike_interrupts),
                "inv_viol": inv_viol,
            }
        )
    return tid, repl_mode, rows


def _summarize_volet1_mode(
    rows: list[dict[str, Any]],
    *,
    is_normal: bool = False,
    twist_set: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    by_pair: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_pair[int(r["pair_id"])].append(r)

    pair_means = [
        sum(float(r["ed_pct"]) for r in grp) / float(len(grp))
        for _, grp in sorted(by_pair.items())
    ]
    mean_ed, se_197, ci_lo, ci_hi = cluster_ci95(pair_means)
    all_ed = [float(r["ed_pct"]) for r in rows]
    all_t7 = [float(r["t7_pct"]) for r in rows]
    n_games = max(1, len(rows))

    early_rows = [r for r in rows if bool(r["has_early"])]
    early_usure = (
        sum(float(r["ed_pct"]) - float(r["t7_pct"]) for r in early_rows)
        / float(len(early_rows))
        if early_rows
        else 0.0
    )

    c_t7 = sum(1 for r in rows if r["cause"] == CAUSE_TOUR_7)
    c_ev = sum(
        1
        for r in rows
        if r["cause"] in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL)
    )
    c_so = sum(
        1
        for r in rows
        if r["cause"] in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
    )
    with_h = [r for r in rows if "H" in r["peuples"]]
    no_h_e = [r for r in rows if "E" in r["peuples"] and "H" not in r["peuples"]]
    so_with_h = sum(
        1
        for r in with_h
        if r["cause"] in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
    )
    so_no_h_e = sum(
        1
        for r in no_h_e
        if r["cause"] in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
    )

    ev_by_anim: dict[str, float] = {}
    for na in (1, 2, 3):
        sub_na = [r for r in rows if int(r["nb_animaux"]) == na]
        if sub_na:
            ev_na = sum(
                1
                for r in sub_na
                if r["cause"] in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL)
            )
            ev_by_anim[str(na)] = round(100.0 * ev_na / float(len(sub_na)), 1)

    by_n: dict[str, float] = {}
    cvar20_by_n: dict[str, float] = {}
    bga_by_n: dict[str, float] = {}
    for nf in FORMATS_N:
        sub = [r for r in rows if int(r["n"]) == nf]
        if sub:
            eds_n = [float(r["ed_pct"]) for r in sub]
            by_n[str(nf)] = round(sum(eds_n) / float(len(eds_n)), 2)
            cvar20_by_n[str(nf)] = round(cvar20(eds_n), 2)
            bga_by_n[str(nf)] = round(
                sum(float(r["bga_pt"]) for r in sub) / float(len(sub)), 3
            )
    format_spread_pt = (
        round(max(by_n.values()) - min(by_n.values()), 2) if by_n else 0.0
    )

    peuple_team_pct: dict[str, float] = {}
    peuple_ray_pct: dict[str, float] = {}
    for pe in PEUPLE_ORDER:
        t_vals: list[float] = []
        r_vals: list[float] = []
        for grp in by_pair.values():
            peuples_t: tuple[str, ...] = grp[0]["peuples"]
            if pe in peuples_t:
                si = peuples_t.index(pe)
                t_vals.append(
                    sum(float(x["ed_pct"]) for x in grp) / float(len(grp))
                )
                r_vals.append(
                    sum(float(x["ray_surv"][si]) for x in grp) / float(len(grp))
                )
        peuple_team_pct[pe] = round(
            sum(t_vals) / float(max(1, len(t_vals))), 2
        )
        peuple_ray_pct[pe] = round(
            sum(r_vals) / float(max(1, len(r_vals))), 2
        )
    spread_team_pt = round(
        max(peuple_team_pct.values()) - min(peuple_team_pct.values()), 2
    )
    spread_ray_pt = round(
        max(peuple_ray_pct.values()) - min(peuple_ray_pct.values()), 2
    )

    bga_6j = [float(r["bga_pt"]) for r in rows if int(r["n"]) == 6]
    mean_t7 = sum(all_t7) / float(n_games)

    out: dict[str, Any] = {
        "games": len(rows),
        "n_tables": len(by_pair),
        "mean_ed_pct": round(mean_ed, 2),
        "se_197": round(se_197, 2),
        "ci95": [round(ci_lo, 2), round(ci_hi, 2)],
        "cvar20_games_pct": round(cvar20(all_ed), 2),
        "cvar20_tables_pct": round(cvar20(pair_means), 2),
        "collapse_0_pct": round(
            100.0 * sum(1 for r in rows if int(r["ed_score"]) == 0) / float(n_games), 2
        ),
        "mean_t7_pct": round(mean_t7, 2),
        "delta_t7_minus_ed_pt": round(mean_t7 - mean_ed, 2),
        "early_subset_pct": round(100.0 * len(early_rows) / float(n_games), 1),
        "early_usure_evitee_pt": round(early_usure, 2),
        "tour_7_pct": round(100.0 * c_t7 / float(n_games), 1),
        "eveil_pct": round(100.0 * c_ev / float(n_games), 1),
        "sommeil_pct": round(100.0 * c_so / float(n_games), 2),
        "sommeil_with_H_pct": round(
            100.0 * so_with_h / float(max(1, len(with_h))), 2
        ),
        "sommeil_no_H_pct": (
            round(100.0 * so_no_h_e / float(len(no_h_e)), 2) if no_h_e else 0.0
        ),
        "eveil_by_nb_animaux": ev_by_anim,
        "by_n": by_n,
        "cvar20_by_n": cvar20_by_n,
        "format_spread_pt": format_spread_pt,
        "peuple_team_pct": peuple_team_pct,
        "spread_team_pt": spread_team_pt,
        "peuple_ray_pct": peuple_ray_pct,
        "spread_ray_pt": spread_ray_pt,
        "mean_tour_fin": round(
            sum(int(r["ed_tfin"]) for r in rows) / float(n_games), 2
        ),
        "ops_mean": round(sum(int(r["ed_ops"]) for r in rows) / float(n_games), 1),
        "ops_per_turn": round(
            sum(float(r["ops_pt"]) for r in rows) / float(n_games), 2
        ),
        "bga_pt_mean": round(
            sum(float(r["bga_pt"]) for r in rows) / float(n_games), 3
        ),
        "bga_by_n": bga_by_n,
        "bga_6j_p95": round(percentile(bga_6j, 95.0), 3) if bga_6j else None,
        "bga_pre_silence_max": float(max(int(r["pre_s"]) for r in rows)),
        "bga_mid_strike_max": float(max(int(r["mid_s"]) for r in rows)),
        "invariant_violations": sum(int(r["inv_viol"]) for r in rows),
    }

    if is_normal:
        table_records: list[dict[str, Any]] = []
        tables_3p: list[dict[str, Any]] = []
        for pid, grp in sorted(by_pair.items()):
            eds = [float(r["ed_pct"]) for r in grp]
            ev_g = sum(
                1
                for r in grp
                if r["cause"] in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL)
            )
            so_g = sum(
                1
                for r in grp
                if r["cause"] in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
            )
            bga_g = sum(float(r["bga_pt"]) for r in grp) / float(len(grp))
            rec: dict[str, Any] = {
                "pair_id": pid,
                "key": str(grp[0]["key"]),
                "n": int(grp[0]["n"]),
                "peuples": "".join(grp[0]["peuples"]),
                "mean_ed_pct": round(sum(eds) / float(len(eds)), 2),
                "cvar20_pct": round(cvar20(eds), 2),
                "eveil_pct": round(100.0 * ev_g / float(len(grp)), 1),
                "sommeil_pct": round(100.0 * so_g / float(len(grp)), 1),
                "bga_pt": round(bga_g, 3),
            }
            table_records.append(rec)

            if int(grp[0]["n"]) == 3:
                tw_ok = 0
                spec_tot = 0
                spec_cnt = 0
                for r in grp:
                    lived = 0
                    for pk, (_bt, _t, ma, fmt, dmt, _ro, _ae) in r["slots"].items():
                        if pk in twist_set and _is_twist_lived_on_time(
                            pk, ma, fmt, dmt
                        ):
                            lived = 1
                            break
                    tw_ok += lived
                    for _pe, is_sp, _mt in r["seat_spect"]:
                        spec_tot += 1
                        spec_cnt += int(is_sp)
                rec3 = dict(rec)
                rec3["tve_pct"] = round(100.0 * tw_ok / float(len(grp)), 1)
                rec3["spectator_pct"] = round(
                    100.0 * spec_cnt / float(max(1, spec_tot)), 1
                )
                tables_3p.append(rec3)

        by_ed_asc = sorted(table_records, key=lambda x: (float(x["mean_ed_pct"]), x["pair_id"]))
        by_ed_desc = sorted(table_records, key=lambda x: (-float(x["mean_ed_pct"]), x["pair_id"]))
        out["tables_3p_20"] = tables_3p
        out["hardest_10_tables"] = by_ed_asc[:10]
        out["highest_10_tables"] = by_ed_desc[:10]

    return out


def _summarize_volet2_arm(
    arm_id: str,
    rows: list[dict[str, Any]],
    b2_cache: dict[tuple[int, int], dict[str, Any]],
) -> dict[str, Any]:
    by_pair: dict[int, list[dict[str, Any]]] = defaultdict(list)
    diff_by_pair: dict[int, list[float]] = defaultdict(list)
    for r in rows:
        pid = int(r["pair_id"])
        by_pair[pid].append(r)
        ref = b2_cache[(int(r["a_idx"]), int(r["rep_l"]))]
        diff_by_pair[pid].append(float(r["ed_pct"]) - float(ref["score_pct"]))

    pair_means = [
        sum(float(r["ed_pct"]) for r in grp) / float(len(grp))
        for _, grp in sorted(by_pair.items())
    ]
    mean_ed, _se, _lo, _hi = cluster_ci95(pair_means)
    pair_diffs = [
        sum(vals) / float(len(vals)) for _, vals in sorted(diff_by_pair.items())
    ]
    d_mu, _d_se, d_lo, d_hi = cluster_ci95(pair_diffs)

    by_n: dict[str, float] = {}
    for nf in FORMATS_N:
        sub = [float(r["ed_pct"]) for r in rows if int(r["n"]) == nf]
        if sub:
            by_n[str(nf)] = round(sum(sub) / float(len(sub)), 2)

    n_games = max(1, len(rows))
    c_ev = sum(
        1
        for r in rows
        if r["cause"] in (CAUSE_EVEIL_FORET, CAUSE_SOMMEIL_AND_EVEIL)
    )
    c_so = sum(
        1
        for r in rows
        if r["cause"] in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
    )
    return {
        "arm_id": arm_id,
        "games": len(rows),
        "n_tables": len(by_pair),
        "mean_ed_pct": round(mean_ed, 2),
        "by_n": by_n,
        "delta_vs_b2_pt": round(d_mu, 2),
        "ci95_vs_b2": [round(d_lo, 2), round(d_hi, 2)],
        "eveil_pct": round(100.0 * c_ev / float(n_games), 1),
        "sommeil_pct": round(100.0 * c_so / float(n_games), 2),
        "tiles_built_mean": round(
            sum(int(r["tiles_built"]) for r in rows) / float(n_games), 2
        ),
        "bga_pt": round(
            sum(float(r["bga_pt"]) for r in rows) / float(n_games), 3
        ),
    }


def _summarize_volet3_horlogerie(
    normal_rows: list[dict[str, Any]],
    candidates: dict[str, Any],
    sealed_map: dict[str, str],
) -> dict[str, Any]:
    prof_meta: dict[str, dict[str, Any]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        pid_s = sealed_map[tid]
        pr_obj = next(p for p in tile["profiles"] if str(p["profile_id"]) == pid_s)
        prof_meta[f"{tid}:{pid_s}"] = {
            "tile_id": tid,
            "profile_id": pid_s,
            "name": str(tile["name"]),
            "title": str(pr_obj["title"]),
            "famille": str(tile["famille"]),
            "nature": str(pr_obj["nature"]),
            "is_continuous": bool(pr_obj["is_continuous"]),
            "repousse_motif": str(tile["repousse_motif"]),
            "triggers": list(tile["triggers"]),
        }

    twist_set = frozenset(
        pk for pk, meta in prof_meta.items() if meta["nature"] == "TWIST"
    )
    continuous_tids = frozenset(
        meta["tile_id"] for meta in prof_meta.values() if meta["is_continuous"]
    )

    # Souches & Fleches par Peuple et par format
    rep_p: dict[str, dict[str, int]] = {
        pe: {
            "rays": 0,
            "r6a_convertis": 0,
            "souches_dispo": 0,
            "fleches_quota": 0,
            "arbres_convertis": 0,
            "fleches_perdues": 0,
            "souches_orphelines": 0,
        }
        for pe in PEUPLE_ORDER
    }
    rep_n: dict[int, dict[str, int]] = {
        nf: {
            "games": 0,
            "r6a_convertis": 0,
            "souches_dispo": 0,
            "fleches_quota": 0,
            "arbres_convertis": 0,
            "fleches_perdues": 0,
            "souches_orphelines": 0,
        }
        for nf in FORMATS_N
    }

    # Par tuile & 4 Piliers
    prof_games: dict[str, int] = defaultdict(int)
    prof_built: dict[str, int] = defaultdict(int)
    prof_bt_sum: dict[str, int] = defaultdict(int)
    prof_mat_acts: dict[str, int] = defaultdict(int)
    prof_rooted: dict[str, int] = defaultdict(int)
    prof_active_end: dict[str, int] = defaultdict(int)
    prof_tve_ok: dict[str, int] = defaultdict(int)
    prof_sa_chk: dict[str, int] = defaultdict(int)
    prof_sa_chg: dict[str, int] = defaultdict(int)
    prof_bandeau: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    prof_ch_n: dict[str, int] = defaultdict(int)
    prof_ch_ties: dict[str, int] = defaultdict(int)
    prof_ch_b: dict[str, dict[str, int]] = defaultdict(dict)

    tve_all_list: list[int] = []
    tve_by_n_list: dict[int, list[int]] = defaultdict(list)
    comp3_tve: dict[str, list[int]] = defaultdict(list)
    comp3_pid: dict[str, int] = {}
    spec_by_p: dict[str, list[int]] = defaultdict(list)
    spec_by_p_n: dict[int, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    all_mot: list[int] = []
    max_cont_list: list[int] = []
    seen_tables_slots: dict[int, int] = {}

    for r in normal_rows:
        n = int(r["n"])
        pid_tbl = int(r["pair_id"])
        peuples: tuple[str, ...] = r["peuples"]

        if pid_tbl not in seen_tables_slots:
            cfg_t = CoreConfig(n_players=n, peuples=peuples)
            seen_tables_slots[pid_tbl] = sum(
                1 for tid in cfg_t.frontier_slots if tid in continuous_tids
            )

        ed_rep = r["ed_repousse"]
        max_cont_list.append(int(ed_rep["max_cont_active"]))
        rn_acc = rep_n[n]
        rn_acc["games"] += 1
        for si, pe in enumerate(peuples):
            rp = rep_p[pe]
            rp["rays"] += 1
            for k_f in (
                "r6a_convertis",
                "souches_dispo",
                "fleches_quota",
                "arbres_convertis",
                "fleches_perdues",
                "souches_orphelines",
            ):
                val = int(ed_rep[k_f][si])
                rp[k_f] += val
                rn_acc[k_f] += val

        tw_lived_game = 0
        slots_r: dict[str, tuple[int, int, int, int, int, int, int]] = r["slots"]
        for pk, (built, bt, mat_acts, first_mt, dist_mt, rooted, active_end) in slots_r.items():
            prof_games[pk] += 1
            prof_built[pk] += built
            prof_bt_sum[pk] += bt
            prof_mat_acts[pk] += mat_acts
            prof_rooted[pk] += rooted
            prof_active_end[pk] += active_end
            if pk in twist_set and _is_twist_lived_on_time(
                pk, mat_acts, first_mt, dist_mt
            ):
                prof_tve_ok[pk] += 1
                tw_lived_game = 1

        tve_all_list.append(tw_lived_game)
        tve_by_n_list[n].append(tw_lived_game)
        if n == 3:
            ck = str(r["key"])
            comp3_tve[ck].append(tw_lived_game)
            comp3_pid[ck] = pid_tbl

        for pk, c in r["sa_checks"].items():
            prof_sa_chk[pk] += int(c)
        for pk, c in r["sa_changes"].items():
            prof_sa_chg[pk] += int(c)
        for pk, bc in r["bandeau_counts"].items():
            prof_bandeau[pk][0] += int(bc[0])
            prof_bandeau[pk][1] += int(bc[1])
        for pk, cn in r["choice_n"].items():
            prof_ch_n[pk] += int(cn)
        for pk, ct in r["choice_ties"].items():
            prof_ch_ties[pk] += int(ct)
        for pk, bmap in r["choice_buckets"].items():
            dst_b = prof_ch_b[pk]
            for bl, bv in bmap.items():
                dst_b[bl] = dst_b.get(bl, 0) + int(bv)

        for pe, is_sp, mot_s in r["seat_spect"]:
            spec_by_p[pe].append(int(is_sp))
            spec_by_p_n[n][pe].append(int(is_sp))
            all_mot.append(int(mot_s))

    repousse_by_peuple: dict[str, dict[str, Any]] = {}
    for pe in PEUPLE_ORDER:
        rp = rep_p[pe]
        rays = max(1, rp["rays"])
        fq = rp["fleches_quota"]
        sd = rp["souches_dispo"]
        ac = rp["arbres_convertis"]
        repousse_by_peuple[pe] = {
            "rays": rp["rays"],
            "r6a_convertis_pg": round(rp["r6a_convertis"] / float(rays), 3),
            "souches_dispo_pg": round(sd / float(rays), 3),
            "fleches_quota_pg": round(fq / float(rays), 3),
            "arbres_convertis_pg": round(ac / float(rays), 3),
            "fleches_perdues_pg": round(rp["fleches_perdues"] / float(rays), 3),
            "souches_orphelines_pg": round(rp["souches_orphelines"] / float(rays), 3),
            "rendement_fleches_pct": round(100.0 * ac / float(fq), 1) if fq > 0 else 0.0,
            "couverture_souches_pct": round(100.0 * ac / float(sd), 1) if sd > 0 else 100.0,
        }

    repousse_by_n: dict[str, dict[str, Any]] = {}
    for nf in FORMATS_N:
        rn_acc = rep_n[nf]
        if rn_acc["games"] <= 0:
            continue
        gm = float(rn_acc["games"])
        fq = rn_acc["fleches_quota"]
        sd = rn_acc["souches_dispo"]
        ac = rn_acc["arbres_convertis"]
        repousse_by_n[str(nf)] = {
            "games": rn_acc["games"],
            "r6a_convertis_pg": round(rn_acc["r6a_convertis"] / gm, 2),
            "souches_dispo_pg": round(sd / gm, 2),
            "fleches_quota_pg": round(fq / gm, 2),
            "arbres_convertis_pg": round(ac / gm, 2),
            "fleches_perdues_pg": round(rn_acc["fleches_perdues"] / gm, 2),
            "souches_orphelines_pg": round(rn_acc["souches_orphelines"] / gm, 2),
            "rendement_fleches_pct": round(100.0 * ac / float(fq), 1) if fq > 0 else 0.0,
            "couverture_souches_pct": round(100.0 * ac / float(sd), 1) if sd > 0 else 100.0,
        }

    tiles_30: dict[str, dict[str, Any]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        pid_s = sealed_map[tid]
        pk = f"{tid}:{pid_s}"
        meta = prof_meta[pk]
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
            if (meta["famille"] == "GARDIEN" and bc_tot > 0)
            else None
        )
        tiles_30[tid] = {
            "profile_id": pid_s,
            "name": meta["name"],
            "title": meta["title"],
            "famille": meta["famille"],
            "nature": meta["nature"],
            "is_continuous": meta["is_continuous"],
            "repousse_motif": meta["repousse_motif"],
            "triggers": meta["triggers"],
            "games": prof_games[pk],
            "built_pct": round(100.0 * bt_cnt / float(ng), 1),
            "mean_build_turn": (
                round(prof_bt_sum[pk] / float(bt_cnt), 2) if bt_cnt > 0 else None
            ),
            "mat_acts_pg": round(prof_mat_acts[pk] / float(ng), 2),
            "rooted_pct": round(100.0 * prof_rooted[pk] / float(ng), 1),
            "active_end_pct": round(100.0 * prof_active_end[pk] / float(ng), 1),
            "bandeau_split_pct": b_split,
            "silent_agency_pct": (
                round(100.0 * prof_sa_chg.get(pk, 0) / float(sa_chk), 1)
                if sa_chk > 0
                else 0.0
            ),
            "sa_samples": sa_chk,
            "dom_pct": dom_pct,
            "tie_pct": tie_pct,
            "explicit_choice_samples": ch_n,
            "tve_profile_pct": (
                round(100.0 * prof_tve_ok[pk] / float(ng), 1)
                if meta["nature"] == "TWIST"
                else None
            ),
        }

    comp3_pcts = [
        (ck, 100.0 * sum(vals) / float(len(vals)))
        for ck, vals in sorted(comp3_tve.items(), key=lambda kv: comp3_pid[kv[0]])
        if vals
    ]
    comp3_sorted = sorted(comp3_pcts, key=lambda x: (x[1], x[0]))
    worst4_vals = [v for _, v in comp3_sorted[: min(4, len(comp3_sorted))]]
    spectator_by_peuple = {
        pe: round(
            100.0 * sum(spec_by_p[pe]) / float(max(1, len(spec_by_p[pe]))), 2
        )
        for pe in PEUPLE_ORDER
    }
    spectator_by_peuple_and_n: dict[str, dict[str, float]] = {}
    for nf in FORMATS_N:
        if spec_by_p_n[nf]:
            spectator_by_peuple_and_n[str(nf)] = {
                pe: round(
                    100.0
                    * sum(spec_by_p_n[nf][pe])
                    / float(len(spec_by_p_n[nf][pe])),
                    2,
                )
                for pe in PEUPLE_ORDER
                if spec_by_p_n[nf][pe]
            }
    all_spec = [x for vals in spec_by_p.values() for x in vals]
    n_normal_games = max(1, len(normal_rows))
    n_tables_uniq = max(1, len(seen_tables_slots))
    gt3_slots = sum(1 for c in seen_tables_slots.values() if c > 3)

    piliers_4 = {
        "tve_all_pct": round(
            100.0 * sum(tve_all_list) / float(max(1, len(tve_all_list))), 1
        ),
        "tve_by_n": {
            str(nf): round(100.0 * sum(vals) / float(len(vals)), 1)
            for nf, vals in sorted(tve_by_n_list.items())
            if vals
        },
        "tve_3p_mean_pct": (
            round(sum(v for _, v in comp3_pcts) / float(len(comp3_pcts)), 1)
            if comp3_pcts
            else 0.0
        ),
        "tve_3p_worst4_pct": (
            round(sum(worst4_vals) / float(len(worst4_vals)), 1)
            if worst4_vals
            else 0.0
        ),
        "tve_3p_min_pct": round(comp3_sorted[0][1], 1) if comp3_sorted else 0.0,
        "tve_3p_min_key": comp3_sorted[0][0] if comp3_sorted else "",
        "spectator_all_pct": (
            round(100.0 * sum(all_spec) / float(len(all_spec)), 2) if all_spec else 0.0
        ),
        "spectator_worst_peuple_pct": round(
            max(spectator_by_peuple.values()), 2
        ),
        "spectator_by_peuple": spectator_by_peuple,
        "spectator_by_peuple_and_n": spectator_by_peuple_and_n,
        "mot_mean": round(sum(all_mot) / float(max(1, len(all_mot))), 2),
        "continuous_active_mean": round(
            sum(max_cont_list) / float(max(1, len(max_cont_list))), 2
        ),
        "games_gt3_continuous_active_pct": round(
            100.0
            * sum(1 for c in max_cont_list if c > 3)
            / float(n_normal_games),
            2,
        ),
        "tables_gt3_continuous_slots_pct": round(
            100.0 * gt3_slots / float(n_tables_uniq), 2
        ),
    }

    return {
        "repousse_by_peuple": repousse_by_peuple,
        "repousse_by_n": repousse_by_n,
        "piliers_4": piliers_4,
        "tiles_30": tiles_30,
    }


def _summarize_volet4_loo(
    candidates: dict[str, Any],
    volet4_grouped: dict[tuple[str, str], list[dict[str, Any]]],
    b2_cache: dict[tuple[int, int], dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        neu_rows = volet4_grouped.get((tid, "NEUTRE"), [])
        eta_rows = volet4_grouped.get((tid, "ETALON"), [])

        d_neu_by_p: dict[int, list[float]] = defaultdict(list)
        bga_neu_by_p: dict[int, list[float]] = defaultdict(list)
        for r in neu_rows:
            pid = int(r["pair_id"])
            ref = b2_cache[(int(r["a_idx"]), int(r["rep_l"]))]
            d_neu_by_p[pid].append(float(ref["score_pct"]) - float(r["ed_pct"]))
            bga_neu_by_p[pid].append(float(ref["bga_pt"]) - float(r["bga_pt"]))

        d_eta_by_p: dict[int, list[float]] = defaultdict(list)
        for r in eta_rows:
            pid = int(r["pair_id"])
            ref = b2_cache[(int(r["a_idx"]), int(r["rep_l"]))]
            d_eta_by_p[pid].append(float(ref["score_pct"]) - float(r["ed_pct"]))

        neu_cl = [sum(v) / float(len(v)) for _, v in sorted(d_neu_by_p.items())]
        eta_cl = [sum(v) / float(len(v)) for _, v in sorted(d_eta_by_p.items())]
        bga_cl = [sum(v) / float(len(v)) for _, v in sorted(bga_neu_by_p.items())]

        mu_n, _se_n, lo_n, hi_n = cluster_ci95(neu_cl)
        mu_e, _se_e, lo_e, hi_e = cluster_ci95(eta_cl)
        mu_bga = sum(bga_cl) / float(max(1, len(bga_cl)))

        out[tid] = {
            "n_presence_tables": len(neu_cl),
            "games_per_arm": len(neu_rows),
            "delta_recto_vs_neutre_pt": round(mu_n, 2),
            "ci95_vs_neutre": [round(lo_n, 2), round(hi_n, 2)],
            "delta_vs_etalon_in_eco_pt": round(mu_e, 2),
            "ci95_vs_etalon": [round(lo_e, 2), round(hi_e, 2)],
            "delta_bga_vs_neutre": round(mu_bga, 3),
        }
    return out


def _render_rapport_verif(payload: dict[str, Any]) -> str:
    meta = payload["meta"]
    v1 = payload["volet1_difficulties"]
    v2 = payload["volet2_scale_doctrines"]
    v3 = payload["volet3_horlogerie_t5"]
    v4 = payload["volet4_loo_30"]
    nor = v1["NORMAL"]
    p4 = v3["piliers_4"]

    lines: list[str] = [
        "# Rapport de Vérification Complète — Catalogue Scellé V9 (`9.4c-scelle`)",
        "",
        f"- **Date de génération :** `{meta['generated_at']}` · **Mode :** `{'FAST (Sandbox)' if meta['fast_mode'] else 'COMPLET (VM)'}`",
        f"- **Empreinte moteur/bots SHA256 :** `{meta['engine_bots_sha256'][:16]}…` · **Graine :** `{meta['exp_seed']}` · **Durée :** `{meta['elapsed_s']:.2f} s` (`workers={meta['workers']}`)",
        f"- **Portes d'intégrité :** `invariant_violations={meta['invariant_violations']}` · `chiral_max_diff={meta['chiral_max_diff']:.4f} pt` · `bga_pre_silence_max={meta['bga_pre_silence_max']:.1f}` · `bga_mid_strike_max={meta['bga_mid_strike_max']:.1f}`",
        f"- **Catalogue :** `{meta['sealed_catalog']['label']}`",
        "",
        "---",
        "",
        "## 1. Synthèse & Étalonnage des 4 difficultés (Volet 1)",
        "",
        "| Difficulté | Parties | ED moy (%) [IC95] | SE_197 | CVaR20 (p / t) | Effondr. 0% | T7 (%) | Δ(T7−ED) | Usure évitée | Tour 7 (%) | Éveil (%) | Sommeil (%) | Sommeil (H / sans H) | Écart Peuples (eq / ray) | Formats 3J..6J (spread) | BGA/t (6J P95) | Ops (ops/t) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    for diff in DIFFICULTIES_4:
        d = v1[diff]
        fmt_str = "/".join(f"{d['by_n'].get(str(nf), 0.0):.1f}" for nf in FORMATS_N if str(nf) in d["by_n"])
        bga_p95 = f"{d['bga_6j_p95']:.2f}" if d.get("bga_6j_p95") is not None else "-"
        lines.append(
            f"| **{diff}** | {d['games']} | {d['mean_ed_pct']:.2f}% [{d['ci95'][0]:.2f};{d['ci95'][1]:.2f}] | "
            f"{d['se_197']:.2f} | {d['cvar20_games_pct']:.2f}% / {d['cvar20_tables_pct']:.2f}% | "
            f"{d['collapse_0_pct']:.2f}% | {d['mean_t7_pct']:.2f}% | {d['delta_t7_minus_ed_pt']:+.2f} | "
            f"{d['early_usure_evitee_pt']:+.2f} | {d['tour_7_pct']:.1f}% | {d['eveil_pct']:.1f}% | "
            f"{d['sommeil_pct']:.2f}% | {d['sommeil_with_H_pct']:.1f}% / {d['sommeil_no_H_pct']:.2f}% | "
            f"{d['spread_team_pt']:.2f} / {d['spread_ray_pt']:.2f} pt | {fmt_str} ({d['format_spread_pt']:.2f}) | "
            f"{d['bga_pt_mean']:.3f} ({bga_p95}) | {d['ops_mean']:.0f} ({d['ops_per_turn']:.1f}) |"
        )

    lines.extend(
        [
            "",
            "### Équité des 6 Peuples & Éveil selon le nombre d'Animaux",
            "",
            "| Difficulté | Équipe M / R / O / H / E / I (%) | Rayon M / R / O / H / E / I (%) | Éveil par nb Animaux (1 / 2 / 3) |",
            "|---|---|---|---|",
        ]
    )
    for diff in DIFFICULTIES_4:
        d = v1[diff]
        pt_str = " / ".join(f"{d['peuple_team_pct'][p]:.1f}" for p in PEUPLE_ORDER)
        pr_str = " / ".join(f"{d['peuple_ray_pct'][p]:.1f}" for p in PEUPLE_ORDER)
        ea_str = " / ".join(
            f"{d['eveil_by_nb_animaux'].get(str(na), 0.0):.1f}%"
            for na in (1, 2, 3)
        )
        lines.append(f"| **{diff}** | {pt_str} | {pr_str} | {ea_str} |")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Les 20 tables à 3 joueurs & tables extrêmes (`NORMAL`)",
            "",
            "| # | Table 3J | Peuples | ED moy (%) | CVaR20 (%) | Éveil (%) | Sommeil (%) | TVE (%) | Spectateurs (%) | BGA/t |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for rec3 in nor["tables_3p_20"]:
        lines.append(
            f"| {rec3['pair_id']} | `{rec3['key']}` | {rec3['peuples']} | {rec3['mean_ed_pct']:.2f}% | "
            f"{rec3['cvar20_pct']:.2f}% | {rec3['eveil_pct']:.1f}% | {rec3['sommeil_pct']:.1f}% | "
            f"{rec3['tve_pct']:.1f}% | {rec3['spectator_pct']:.1f}% | {rec3['bga_pt']:.3f} |"
        )

    lines.extend(
        [
            "",
            "### 10 tables les plus dures vs 10 tables les plus hautes (`NORMAL`)",
            "",
            "| Rang | Table dure | N | ED (%) | CVaR20 (%) | Table haute | N | ED (%) | CVaR20 (%) |",
            "|---:|---|---:|---:|---:|---|---:|---:|---:|",
        ]
    )
    for rk in range(min(len(nor["hardest_10_tables"]), len(nor["highest_10_tables"]))):
        hd = nor["hardest_10_tables"][rk]
        hg = nor["highest_10_tables"][rk]
        lines.append(
            f"| {rk + 1} | `{hd['key']}` | {hd['n']}J | {hd['mean_ed_pct']:.2f}% | {hd['cvar20_pct']:.2f}% | "
            f"`{hg['key']}` | {hg['n']}J | {hg['mean_ed_pct']:.2f}% | {hg['cvar20_pct']:.2f}% |"
        )

    c3p = v2["coordination_3p"]
    anti_h = v2["anti_hegemony"]
    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Échelle de maîtrise, coordination muette & 7 doctrines (`NORMAL`, Volet 2)",
            "",
            f"- **Gain de coordination muette à 3 joueurs :** `B2 - C1 = {c3p['b2_minus_c1_3p_pt']:+.2f} pt` (IC95 `[{c3p['b2_minus_c1_3p_ci95'][0]:+.2f} ; {c3p['b2_minus_c1_3p_ci95'][1]:+.2f}]`) · `B2 - C2 = {c3p['b2_minus_c2_3p_pt']:+.2f} pt` (IC95 `[{c3p['b2_minus_c2_3p_ci95'][0]:+.2f} ; {c3p['b2_minus_c2_3p_ci95'][1]:+.2f}]`)",
            f"- **Anti-hégémonie doctrines (`S1..S6`) :** meilleure doctrine spécialisée `{anti_h['best_specialized_doctrine']}` à `{anti_h['max_specialized_delta_vs_b2_pt']:+.2f} pt` vs `B2_BONNE_MUET`.",
            "",
            "| Bras / Doctrine | Tables | Parties | ED moy (%) | 3J / 4J / 5J / 6J (%) | Δ vs B2 [IC95] | Éveil (%) | Sommeil (%) | Tuiles bâties | BGA/t |",
            "|---|---:|---:|---:|---|---|---:|---:|---:|---:|",
        ]
    )
    for arm_id in VOLET2_ARM_ORDER:
        a = v2["arms"][arm_id]
        fn = "/".join(f"{a['by_n'].get(str(nf), 0.0):.1f}" for nf in FORMATS_N if str(nf) in a["by_n"])
        lines.append(
            f"| `{arm_id}` | {a['n_tables']} | {a['games']} | {a['mean_ed_pct']:.2f}% | {fn} | "
            f"{a['delta_vs_b2_pt']:+.2f} [{a['ci95_vs_b2'][0]:+.2f};{a['ci95_vs_b2'][1]:+.2f}] | "
            f"{a['eveil_pct']:.1f}% | {a['sommeil_pct']:.2f}% | {a['tiles_built_mean']:.2f} | {a['bga_pt']:.3f} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Apport réel des 30 tuiles en écosystème (Ablation Leave-One-Out, Volet 4)",
            "",
            "| Tuile | Choix | Tables | Parties/bras | Δ vs Neutre (recto) [IC95] | Δ vs Étalon en écosystème [IC95] | Δ BGA vs Neutre |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for tid, t30 in v3["tiles_30"].items():
        l4 = v4[tid]
        lines.append(
            f"| `{tid}:{t30['profile_id']}` | {t30['title']} | {l4['n_presence_tables']} | {l4['games_per_arm']} | "
            f"{l4['delta_recto_vs_neutre_pt']:+.2f} [{l4['ci95_vs_neutre'][0]:+.2f};{l4['ci95_vs_neutre'][1]:+.2f}] | "
            f"{l4['delta_vs_etalon_in_eco_pt']:+.2f} [{l4['ci95_vs_etalon'][0]:+.2f};{l4['ci95_vs_etalon'][1]:+.2f}] | "
            f"{l4['delta_bga_vs_neutre']:+.3f} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 5. Tableau de bord d'horlogerie Temps 5 (`NORMAL`, Volet 3)",
            "",
            "### 5.1. Bilan exact Souches & Flèches de Repousse par Peuple (à la vraie fin `ED`)",
            "",
            "| Peuple | Rayons | R6:A converties/r | Souches dispo/r | Flèches quota/r | Arbres convertis/r | Flèches perdues/r | Souches orphelines/r | Rendement flèches | Couverture souches |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for pe in PEUPLE_ORDER:
        rp = v3["repousse_by_peuple"][pe]
        lines.append(
            f"| **{pe}** | {rp['rays']} | {rp['r6a_convertis_pg']:.3f} | {rp['souches_dispo_pg']:.3f} | "
            f"{rp['fleches_quota_pg']:.3f} | {rp['arbres_convertis_pg']:.3f} | {rp['fleches_perdues_pg']:.3f} | "
            f"{rp['souches_orphelines_pg']:.3f} | {rp['rendement_fleches_pct']:.1f}% | {rp['couverture_souches_pct']:.1f}% |"
        )

    lines.extend(
        [
            "",
            "### Bilan Souches & Flèches de Repousse par format (`3J..6J`, par table)",
            "",
            "| Format | Parties | R6:A conv./p | Souches dispo/p | Flèches quota/p | Arbres conv./p | Flèches perdues/p | Souches orphelines/p | Rendement | Couverture |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for nf_s, rn in v3["repousse_by_n"].items():
        lines.append(
            f"| **{nf_s}J** | {rn['games']} | {rn['r6a_convertis_pg']:.2f} | {rn['souches_dispo_pg']:.2f} | "
            f"{rn['fleches_quota_pg']:.2f} | {rn['arbres_convertis_pg']:.2f} | {rn['fleches_perdues_pg']:.2f} | "
            f"{rn['souches_orphelines_pg']:.2f} | {rn['rendement_fleches_pct']:.1f}% | {rn['couverture_souches_pct']:.1f}% |"
        )

    tve_n_str = " / ".join(
        f"{nf}J:{p4['tve_by_n'].get(str(nf), 0.0):.1f}%"
        for nf in FORMATS_N
        if str(nf) in p4["tve_by_n"]
    )
    spec_p_str = " / ".join(f"{pe}:{p4['spectator_by_peuple'][pe]:.1f}%" for pe in PEUPLE_ORDER)
    lines.extend(
        [
            "",
            "### 5.2. 4 Piliers Expérience Joueur",
            "",
            f"- **Twists vécus à temps :** global `{p4['tve_all_pct']:.1f}%` ({tve_n_str}) · 3J moy `{p4['tve_3p_mean_pct']:.1f}%` · pire 4 3J `{p4['tve_3p_worst4_pct']:.1f}%` · min `{p4['tve_3p_min_pct']:.1f}%` (`{p4['tve_3p_min_key']}`)",
            f"- **Sièges spectateurs :** global `{p4['spectator_all_pct']:.2f}%` · pire Peuple `{p4['spectator_worst_peuple_pct']:.2f}%` ({spec_p_str})",
            f"- **Diversité motrice (`MOT`) :** `{p4['mot_mean']:.2f}` familles/siège · **Lois continues simultanées max :** `{p4['continuous_active_mean']:.2f}` (`{p4['games_gt3_continuous_active_pct']:.2f}%` des parties > 3 simultanées, `{p4['tables_gt3_continuous_slots_pct']:.2f}%` des tables avec > 3 emplacements continus)",
            "",
            "### 5.3. Horlogerie des 30 tuiles & bandeaux des 15 Gardiens",
            "",
            "| Tuile | Nature | Bâtie (%) | Tour bât. | Actes/p | Enrac. (%) | Active fin (%) | Bandeau 1er/2e | AS (%) | DOM / EGA (%) | TVE (%) |",
            "|---|---|---:|---:|---:|---:|---:|---|---:|---|---:|",
        ]
    )
    for tid, t30 in v3["tiles_30"].items():
        bt_s = f"{t30['mean_build_turn']:.2f}" if t30["mean_build_turn"] is not None else "-"
        bs_s = (
            f"{t30['bandeau_split_pct'][0]:.1f}% / {t30['bandeau_split_pct'][1]:.1f}%"
            if t30["bandeau_split_pct"] is not None
            else "-"
        )
        de_s = (
            f"{t30['dom_pct']:.1f}% / {t30['tie_pct']:.1f}%"
            if (t30["dom_pct"] is not None and t30["tie_pct"] is not None)
            else "-"
        )
        tve_s = f"{t30['tve_profile_pct']:.1f}%" if t30["tve_profile_pct"] is not None else "-"
        lines.append(
            f"| `{tid}:{t30['profile_id']}` | {t30['nature'][:2]} | {t30['built_pct']:.1f}% | {bt_s} | "
            f"{t30['mat_acts_pg']:.2f} | {t30['rooted_pct']:.1f}% | {t30['active_end_pct']:.1f}% | "
            f"{bs_s} | {t30['silent_agency_pct']:.1f}% | {de_s} | {tve_s} |"
        )
    lines.append("")
    return "\n".join(lines)


def _build_digest_verif(payload: dict[str, Any]) -> dict[str, Any]:
    meta = payload["meta"]
    v1 = payload["volet1_difficulties"]
    v2 = payload["volet2_scale_doctrines"]
    v3 = payload["volet3_horlogerie_t5"]
    v4 = payload["volet4_loo_30"]

    v1_compact: dict[str, Any] = {}
    for diff in DIFFICULTIES_4:
        d = v1[diff]
        entry: dict[str, Any] = {
            "g": d["games"],
            "ed": d["mean_ed_pct"],
            "se": d["se_197"],
            "ci": d["ci95"],
            "cv_g": d["cvar20_games_pct"],
            "cv_t": d["cvar20_tables_pct"],
            "z0": d["collapse_0_pct"],
            "t7": d["mean_t7_pct"],
            "d_t7": d["delta_t7_minus_ed_pt"],
            "usure": d["early_usure_evitee_pt"],
            "end_t7": d["tour_7_pct"],
            "ev": d["eveil_pct"],
            "som": d["sommeil_pct"],
            "som_H": d["sommeil_with_H_pct"],
            "som_noH": d["sommeil_no_H_pct"],
            "ev_a": d["eveil_by_nb_animaux"],
            "by_n": d["by_n"],
            "cv_n": d["cvar20_by_n"],
            "fmt_sp": d["format_spread_pt"],
            "p_eq": d["peuple_team_pct"],
            "sp_eq": d["spread_team_pt"],
            "p_ray": d["peuple_ray_pct"],
            "sp_ray": d["spread_ray_pt"],
            "tfin": d["mean_tour_fin"],
            "ops": d["ops_mean"],
            "ops_t": d["ops_per_turn"],
            "bga": d["bga_pt_mean"],
            "bga_n": d["bga_by_n"],
            "bga_6p95": d["bga_6j_p95"],
        }
        if diff == "NORMAL":
            entry["t3p_20"] = [
                [
                    r["key"],
                    r["mean_ed_pct"],
                    r["cvar20_pct"],
                    r["eveil_pct"],
                    r["sommeil_pct"],
                    r["tve_pct"],
                    r["spectator_pct"],
                    r["bga_pt"],
                ]
                for r in d["tables_3p_20"]
            ]
            entry["hard_10"] = [
                [r["key"], r["mean_ed_pct"], r["cvar20_pct"]]
                for r in d["hardest_10_tables"]
            ]
            entry["high_10"] = [
                [r["key"], r["mean_ed_pct"], r["cvar20_pct"]]
                for r in d["highest_10_tables"]
            ]
        v1_compact[diff] = entry

    v2_arms_compact = {
        arm_id: [
            a["n_tables"],
            a["games"],
            a["mean_ed_pct"],
            a["delta_vs_b2_pt"],
            a["ci95_vs_b2"],
            a["eveil_pct"],
            a["sommeil_pct"],
            a["tiles_built_mean"],
            a["bga_pt"],
            a["by_n"],
        ]
        for arm_id, a in v2["arms"].items()
    }

    tiles_30_compact = {
        tid: [
            t["profile_id"],
            t["built_pct"],
            t["mean_build_turn"],
            t["mat_acts_pg"],
            t["rooted_pct"],
            t["active_end_pct"],
            t["bandeau_split_pct"],
            t["silent_agency_pct"],
            t["dom_pct"],
            t["tie_pct"],
            t["tve_profile_pct"],
        ]
        for tid, t in v3["tiles_30"].items()
    }

    v4_compact = {
        tid: [
            l4["n_presence_tables"],
            l4["delta_recto_vs_neutre_pt"],
            l4["ci95_vs_neutre"],
            l4["delta_vs_etalon_in_eco_pt"],
            l4["ci95_vs_etalon"],
            l4["delta_bga_vs_neutre"],
        ]
        for tid, l4 in v4.items()
    }

    return {
        "schema_version": "9.4c-digest",
        "generated_at": meta["generated_at"],
        "fast_mode": meta["fast_mode"],
        "exp_seed": meta["exp_seed"],
        "elapsed_s": meta["elapsed_s"],
        "engine_bots_sha256": meta["engine_bots_sha256"],
        "invariant_violations": meta["invariant_violations"],
        "chiral_max_diff": meta["chiral_max_diff"],
        "bga_pre_silence_max": meta["bga_pre_silence_max"],
        "bga_mid_strike_max": meta["bga_mid_strike_max"],
        "tiles": meta["sealed_catalog"]["tiles"],
        "volet1": v1_compact,
        "volet2": {
            "coordination_3p": v2["coordination_3p"],
            "anti_hegemony": v2["anti_hegemony"],
            "arms": v2_arms_compact,
        },
        "volet3": {
            "piliers_4": v3["piliers_4"],
            "repousse_by_peuple": v3["repousse_by_peuple"],
            "repousse_by_n": v3["repousse_by_n"],
            "tiles_30": tiles_30_compact,
        },
        "volet4_loo": v4_compact,
    }


def run_verif_catalogue_scelle(
    *,
    workers: int,
    fast: bool,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    candidates = load_candidates_v9()
    sealed_obj = load_sealed_catalog_v9()
    sealed_map: dict[str, str] = {
        str(k): str(v) for k, v in sealed_obj["tiles"].items()
    }
    sha256 = compute_engine_bots_sha256()

    prof_by_key = {
        f"{t['tile_id']}:{p['profile_id']}": p
        for t in candidates["tiles"]
        for p in t["profiles"]
    }
    twist_set = frozenset(
        f"{tid}:{pid}"
        for tid, pid in sealed_map.items()
        if str(prof_by_key[f"{tid}:{pid}"]["nature"]) == "TWIST"
    )
    continuous_tids = frozenset(
        tid
        for tid, pid in sealed_map.items()
        if bool(prof_by_key[f"{tid}:{pid}"]["is_continuous"])
    )

    assises_sel = _select_assises(fast=fast)
    direct_assises = assises_sel["direct"]
    mirror_assises = assises_sel["mirror"]
    strat60_assises = assises_sel["strat60"]

    direct_indices = [int(a.index) for a in direct_assises]
    mirror_indices = [int(a.index) for a in mirror_assises]
    strat60_indices = [int(a.index) for a in strat60_assises]

    reps_nor = 1 if fast else 12
    reps_other_diff = 1 if fast else 6
    reps_mir = 1 if fast else 2
    reps_v2_fast = 1 if fast else 3
    reps_v2_heavy = 1 if fast else 2
    reps_v4 = 1 if fast else 6

    inv_viol = 0
    pre_s_max = 0
    mid_s_max = 0
    pool_ctx = multiprocessing.Pool(processes=workers) if workers > 1 else None
    try:
        # ------------------------------------------------------------------
        # Volet 1 : 4 difficultes + miroir chiral
        # ------------------------------------------------------------------
        v1_tasks: list[tuple[Any, ...]] = []
        chunk_nor = 8 if fast else 12
        for ch in _chunk_list(direct_indices, chunk_nor):
            v1_tasks.append(
                ("NORMAL", ch, reps_nor, sealed_map, continuous_tids, True, False)
            )
        for ch in _chunk_list(mirror_indices, 8):
            v1_tasks.append(
                (
                    "NORMAL_MIRROR",
                    ch,
                    reps_mir,
                    sealed_map,
                    frozenset(),
                    False,
                    True,
                )
            )
        for diff in ("DECOUVERTE", "TENDU", "EXPERT"):
            for ch in _chunk_list(direct_indices, 16):
                v1_tasks.append(
                    (
                        diff,
                        ch,
                        reps_other_diff,
                        sealed_map,
                        frozenset(),
                        False,
                        False,
                    )
                )

        v1_grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        if workers <= 1 and pool_ctx is None:
            for vt in v1_tasks:
                arm_id, res_r = _run_volet1_chunk(vt)
                v1_grouped[arm_id].extend(res_r)
        elif pool_ctx is not None:
            for arm_id, res_r in pool_ctx.imap_unordered(
                _run_volet1_chunk, v1_tasks, chunksize=1
            ):
                v1_grouped[arm_id].extend(res_r)

        for rows_l in v1_grouped.values():
            for r in rows_l:
                inv_viol += int(r["inv_viol"])
                pre_s_max = max(pre_s_max, int(r["pre_s"]))
                mid_s_max = max(mid_s_max, int(r["mid_s"]))

        normal_rows = v1_grouped["NORMAL"]
        mir_rows = v1_grouped["NORMAL_MIRROR"]

        # Cache memoire B2_BONNE_MUET rep_l in 0..5 pour Volets 2 & 4
        b2_cache: dict[tuple[int, int], dict[str, Any]] = {}
        for r in normal_rows:
            if int(r["rep_l"]) <= 5:
                b2_cache[(int(r["a_idx"]), int(r["rep_l"]))] = {
                    "a_idx": int(r["a_idx"]),
                    "pair_id": int(r["pair_id"]),
                    "rep_l": int(r["rep_l"]),
                    "n": int(r["n"]),
                    "ed_pct": float(r["ed_pct"]),
                    "score_pct": float(r["ed_pct"]),
                    "bga_pt": float(r["bga_pt"]),
                    "cause": str(r["cause"]),
                    "tiles_built": int(r["tiles_built"]),
                }

        dir_by_pid_rep = {
            (int(r["pair_id"]), int(r["rep_l"])): float(r["ed_pct"])
            for r in normal_rows
            if int(r["rep_l"]) < reps_mir
        }
        chiral_diffs = [
            abs(dir_by_pid_rep[(int(mr["pair_id"]), int(mr["rep_l"]))] - float(mr["ed_pct"]))
            for mr in mir_rows
        ]
        chiral_max = round(max(chiral_diffs) if chiral_diffs else 0.0, 4)

        v1_summaries: dict[str, Any] = {}
        for diff in DIFFICULTIES_4:
            v1_summaries[diff] = _summarize_volet1_mode(
                v1_grouped[diff],
                is_normal=(diff == "NORMAL"),
                twist_set=twist_set,
            )
        v1_summaries["NORMAL"]["chiral_max_diff"] = chiral_max
        v1_summaries["NORMAL"]["mirror_games"] = len(mir_rows)

        # ------------------------------------------------------------------
        # Volet 2 : Echelle de maitrise, coordination muette & doctrines
        # ------------------------------------------------------------------
        v2_tasks: list[tuple[str, list[tuple[int, int]], dict[str, str]]] = []
        # B3 & B4 en tete (6J d'abord, 1 partie/tache) pour eviter l'attente de fin de file
        heavy_items = sorted(
            [(a_idx, r_l) for a_idx in strat60_indices for r_l in range(reps_v2_heavy)],
            key=lambda it: (-int(ASSISE_BY_INDEX[it[0]].n_players), it[0], it[1]),
        )
        for bot_k in VOLET2_HEAVY_ARMS:
            for item in heavy_items:
                v2_tasks.append((bot_k, [item], sealed_map))

        fast_items = [
            (a_idx, r_l) for a_idx in direct_indices for r_l in range(reps_v2_fast)
        ]
        for bot_k in VOLET2_FAST_ARMS:
            ch_sz = 16 if bot_k in ("B0_HASARD", "B1_MYOPE", "B1_5_OCCASIONNEL") else 12
            for ch in _chunk_list(fast_items, ch_sz):
                v2_tasks.append((bot_k, ch, sealed_map))

        v2_grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        if workers <= 1 and pool_ctx is None:
            for t2 in v2_tasks:
                bk, res2 = _run_volet2_chunk(t2)
                v2_grouped[bk].extend(res2)
        elif pool_ctx is not None:
            for bk, res2 in pool_ctx.imap_unordered(
                _run_volet2_chunk, v2_tasks, chunksize=1
            ):
                v2_grouped[bk].extend(res2)

        for rows2 in v2_grouped.values():
            for r in rows2:
                inv_viol += int(r["inv_viol"])
                pre_s_max = max(pre_s_max, int(r["pre_s"]))
                mid_s_max = max(mid_s_max, int(r["mid_s"]))

        b2_v2_rows = [
            b2_cache[(a_idx, r_l)]
            for a_idx in direct_indices
            for r_l in range(reps_v2_fast)
        ]
        v2_grouped["B2_BONNE_MUET"] = b2_v2_rows

        v2_arms_summary: dict[str, Any] = {
            arm_id: _summarize_volet2_arm(arm_id, v2_grouped[arm_id], b2_cache)
            for arm_id in VOLET2_ARM_ORDER
        }

        def _paired_b2_minus(arm_k: str, *, only_3p: bool) -> tuple[float, list[float]]:
            by_p: dict[int, list[float]] = defaultdict(list)
            for r in v2_grouped[arm_k]:
                if only_3p and int(r["n"]) != 3:
                    continue
                ref = b2_cache[(int(r["a_idx"]), int(r["rep_l"]))]
                by_p[int(r["pair_id"])].append(float(ref["score_pct"]) - float(r["ed_pct"]))
            cl = [sum(v) / float(len(v)) for _, v in sorted(by_p.items())]
            mu, _se, lo, hi = cluster_ci95(cl)
            return round(mu, 2), [round(lo, 2), round(hi, 2)]

        d_c1_3p, ci_c1_3p = _paired_b2_minus("C1_SILO_AVEUGLE", only_3p=True)
        d_c2_3p, ci_c2_3p = _paired_b2_minus("C2_SILO_PRIVE", only_3p=True)
        d_c1_all, ci_c1_all = _paired_b2_minus("C1_SILO_AVEUGLE", only_3p=False)
        d_c2_all, ci_c2_all = _paired_b2_minus("C2_SILO_PRIVE", only_3p=False)

        best_doc = max(
            SPECIALIZED_DOCTRINES,
            key=lambda dk: float(v2_arms_summary[dk]["delta_vs_b2_pt"]),
        )
        v2_summary: dict[str, Any] = {
            "arms": v2_arms_summary,
            "coordination_3p": {
                "b2_minus_c1_3p_pt": d_c1_3p,
                "b2_minus_c1_3p_ci95": ci_c1_3p,
                "b2_minus_c2_3p_pt": d_c2_3p,
                "b2_minus_c2_3p_ci95": ci_c2_3p,
                "b2_minus_c1_all_pt": d_c1_all,
                "b2_minus_c1_all_ci95": ci_c1_all,
                "b2_minus_c2_all_pt": d_c2_all,
                "b2_minus_c2_all_ci95": ci_c2_all,
            },
            "anti_hegemony": {
                "best_specialized_doctrine": best_doc,
                "max_specialized_delta_vs_b2_pt": v2_arms_summary[best_doc][
                    "delta_vs_b2_pt"
                ],
                "all_specialized_deltas_pt": {
                    dk: v2_arms_summary[dk]["delta_vs_b2_pt"]
                    for dk in SPECIALIZED_DOCTRINES
                },
            },
        }

        # ------------------------------------------------------------------
        # Volet 3 : Horlogerie Temps 5 depuis les parties NORMAL du Volet 1
        # ------------------------------------------------------------------
        v3_summary = _summarize_volet3_horlogerie(normal_rows, candidates, sealed_map)

        # ------------------------------------------------------------------
        # Volet 4 : Ablation Leave-One-Out (30 tuiles x NEUTRE & ETALON)
        # ------------------------------------------------------------------
        presence_by_tid: dict[str, list[int]] = defaultdict(list)
        for a in direct_assises:
            fslots = CoreConfig(n_players=a.n_players, peuples=a.peuples).frontier_slots
            for tid in fslots:
                presence_by_tid[tid].append(int(a.index))

        v4_tasks: list[tuple[str, str, list[tuple[int, int]], dict[str, str]]] = []
        for tile in candidates["tiles"]:
            tid = str(tile["tile_id"])
            pres_indices = presence_by_tid[tid]
            if fast:
                pres_indices = pres_indices[:4]
            items_t = [
                (a_idx, r_l) for a_idx in pres_indices for r_l in range(reps_v4)
            ]
            for repl_mode in ("NEUTRE", "ETALON"):
                for ch in _chunk_list(items_t, 16):
                    v4_tasks.append((tid, repl_mode, ch, sealed_map))

        v4_grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        if workers <= 1 and pool_ctx is None:
            for t4 in v4_tasks:
                tid4, rm4, res4 = _run_volet4_chunk(t4)
                v4_grouped[(tid4, rm4)].extend(res4)
        elif pool_ctx is not None:
            for tid4, rm4, res4 in pool_ctx.imap_unordered(
                _run_volet4_chunk, v4_tasks, chunksize=1
            ):
                v4_grouped[(tid4, rm4)].extend(res4)

        for rows4 in v4_grouped.values():
            for r in rows4:
                inv_viol += int(r["inv_viol"])
                pre_s_max = max(pre_s_max, int(r["pre_s"]))
                mid_s_max = max(mid_s_max, int(r["mid_s"]))

        v4_summary = _summarize_volet4_loo(candidates, v4_grouped, b2_cache)
    finally:
        if pool_ctx is not None:
            pool_ctx.close()
            pool_ctx.join()

    if inv_viol != 0:
        raise RuntimeError(f"Violations d'invariants detectees : {inv_viol}")
    if chiral_max > 0.0:
        raise RuntimeError(f"Asymetrie chirale detectee : {chiral_max}")
    if pre_s_max > 0 or mid_s_max > 0:
        raise RuntimeError(
            f"Pauses BGA interdites detectees : pre_silence={pre_s_max}, mid_strike={mid_s_max}"
        )

    elapsed_s = round(time.perf_counter() - t_start, 2)
    generated_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    games_total = (
        sum(int(v1_summaries[d]["games"]) for d in DIFFICULTIES_4)
        + int(v1_summaries["NORMAL"]["mirror_games"])
        + sum(
            int(v2_arms_summary[a]["games"])
            for a in VOLET2_ARM_ORDER
            if a != "B2_BONNE_MUET"
        )
        + sum(int(x["games_per_arm"]) * 2 for x in v4_summary.values())
    )

    payload: dict[str, Any] = {
        "meta": {
            "schema_version": "9.4c-scelle",
            "generated_at": generated_at,
            "fast_mode": fast,
            "exp_seed": EXP_SEED_VERIF,
            "workers": workers,
            "elapsed_s": elapsed_s,
            "games_total": games_total,
            "engine_bots_sha256": sha256,
            "invariant_violations": inv_viol,
            "chiral_max_diff": chiral_max,
            "bga_pre_silence_max": float(pre_s_max),
            "bga_mid_strike_max": float(mid_s_max),
            "sealed_catalog": sealed_obj,
        },
        "volet1_difficulties": v1_summaries,
        "volet2_scale_doctrines": v2_summary,
        "volet3_horlogerie_t5": v3_summary,
        "volet4_loo_30": v4_summary,
    }

    digest_obj = _build_digest_verif(payload)
    digest_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    digest_bytes = len(digest_txt.encode("utf-8"))
    if digest_bytes >= 32_768:
        raise RuntimeError(
            f"Digest verif_catalogue_scelle trop volumineux : {digest_bytes} >= 32768"
        )

    report_md = _render_rapport_verif(payload)

    studio_verif_block: dict[str, Any] = {
        "schema_version": "9.4c-scelle",
        "generated_at": generated_at,
        "fast_mode": fast,
        "elapsed_s": elapsed_s,
        "games_total": games_total,
        "engine_bots_sha256": sha256,
        "invariant_violations": inv_viol,
        "chiral_max_diff": chiral_max,
        "bga_pre_silence_max": float(pre_s_max),
        "bga_mid_strike_max": float(mid_s_max),
        "difficulties": v1_summaries,
        "volet2": v2_summary,
        "volet3": v3_summary,
        "volet4": v4_summary,
    }

    if fast:
        fast_dir = ROOT / ".tmp_runs" / "verif_scelle_fast"
        fast_dir.mkdir(parents=True, exist_ok=True)
        (fast_dir / "rapport_verif_catalogue_scelle.md").write_text(
            report_md, encoding="utf-8", newline="\n"
        )
        (fast_dir / "digest_verif_catalogue_scelle.json").write_text(
            digest_txt + "\n", encoding="utf-8", newline="\n"
        )
        (fast_dir / "verif_catalogue_scelle_summary.json").write_text(
            json.dumps(studio_verif_block, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    else:
        rap_p = ROOT / "data" / "rapports" / "rapport_verif_catalogue_scelle.md"
        dig_p = ROOT / "data" / "digests_executifs" / "digest_verif_catalogue_scelle.json"
        met_p = ROOT / "data" / "studio_metrics_v9.json"
        rap_p.parent.mkdir(parents=True, exist_ok=True)
        dig_p.parent.mkdir(parents=True, exist_ok=True)
        rap_p.write_text(report_md, encoding="utf-8", newline="\n")
        dig_p.write_text(digest_txt + "\n", encoding="utf-8", newline="\n")

        existing_metrics: dict[str, Any] = {}
        if met_p.is_file():
            loaded = json.loads(met_p.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing_metrics = loaded
        existing_metrics["verif_catalogue_scelle"] = studio_verif_block
        met_p.write_text(
            json.dumps(existing_metrics, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_studio_v9.py")],
            cwd=str(ROOT),
            check=True,
        )
        has_dev_tools = all(
            importlib.util.find_spec(mod) is not None
            for mod in ("ruff", "pyright", "pytest")
        )
        uv_bin = shutil.which("uv")
        if has_dev_tools or uv_bin is None:
            verify_cmd = [sys.executable, str(ROOT / "verify_lot.py")]
        else:
            verify_cmd = [uv_bin, "run", "python", str(ROOT / "verify_lot.py")]
        subprocess.run(verify_cmd, cwd=str(ROOT), check=True)

    nor_s = v1_summaries["NORMAL"]
    print(
        f"[verif_catalogue_scelle] OK | fast={fast} | games={games_total} | "
        f"NORMAL={nor_s['mean_ed_pct']:.2f}% (CVaR20={nor_s['cvar20_games_pct']:.2f}%) | "
        f"chiral={chiral_max:.4f} | inv={inv_viol} | digest={digest_bytes}o | {elapsed_s:.2f}s"
    )
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verification complete du Catalogue Scelle V9 & Horlogerie pre-Temps 5."
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, os.cpu_count() or 2)
    )
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()
    run_verif_catalogue_scelle(
        workers=max(1, int(args.workers)),
        fast=bool(args.fast),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
