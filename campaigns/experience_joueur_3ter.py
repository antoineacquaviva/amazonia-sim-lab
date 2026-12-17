"""Volet 2 Passe 3ter : Campagne 'Vrais Catalogues Complets' & 4 Piliers Experience Joueur."""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import random
import time
import zlib
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bots import (
    AttentiveCoreAgent,
    reconstruct_belief_state,
)
from bots.agents import evaluate_mid_turn_state
from campaigns.referentiel import MIRROR_CHECK_PAIR_IDS, MIRROR_CHECK_PAIR_IDS_FAST
from campaigns.stats import (
    cluster_ci95,
    compute_engine_bots_sha256,
    percentile,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    CoreAgent,
    CoreConfig,
    CoreState,
    PlayerObs,
    apply_tile_option,
    build_candidate_catalog,
    build_catalog,
    list_legal_wave_targets,
    load_candidates_v9,
    own_frontier_slots,
    play_game,
)
from engine.state import PEUPLE_TO_ID

ROOT: Path = Path(__file__).resolve().parent.parent
EXP_SEED_EXPERIENCE_3TER: int = 20261217

MOT_FAMILIES: tuple[str, ...] = (
    "ALTERATION",
    "PIEGE",
    "INSECTE",
    "REVE_TAMBOUR",
    "SAC_JETONS",
    "PATRON",
    "DUEL_DEFENSE",
)

ONE_SHOT_TWIST_KEYS: frozenset[str] = frozenset(
    {"G2:A", "G7:B", "G12:A", "G14:C"}
)
ENDGAME_TWIST_KEYS: frozenset[str] = frozenset({"M4:B", "R6:B"})

_TILE_FAM_TO_MOT: dict[str, str] = {
    "G1": "SAC_JETONS",
    "G2": "PIEGE",
    "G3": "DUEL_DEFENSE",
    "G4": "SAC_JETONS",
    "G5": "PIEGE",
    "G6": "SAC_JETONS",
    "G7": "REVE_TAMBOUR",
    "G8": "SAC_JETONS",
    "G9": "PIEGE",
    "G10": "ALTERATION",
    "G11": "PATRON",
    "G12": "REVE_TAMBOUR",
    "G13": "INSECTE",
    "G14": "INSECTE",
    "G15": "SAC_JETONS",
    "R1": "REVE_TAMBOUR",
    "R2": "REVE_TAMBOUR",
    "R3": "DUEL_DEFENSE",
    "R4": "DUEL_DEFENSE",
    "R5": "REVE_TAMBOUR",
    "R6": "INSECTE",
    "R7": "ALTERATION",
    "R8": "PIEGE",
    "R9": "ALTERATION",
    "R10": "ALTERATION",
    "M1": "INSECTE",
    "M2": "INSECTE",
    "M3": "INSECTE",
    "M4": "INSECTE",
    "M5": "ALTERATION",
}


def generate_balanced_catalogs(
    candidates: dict[str, Any],
    n_catalogs: int,
    seed: int = EXP_SEED_EXPERIENCE_3TER,
) -> list[dict[str, str]]:
    """Genere n_catalogs catalogues complets ou chaque profil apparait a frequence uniforme."""
    per_tile: dict[str, list[str]] = {}
    for t_idx, tile in enumerate(candidates["tiles"]):
        tid = str(tile["tile_id"])
        pids = [str(p["profile_id"]) for p in tile["profiles"]]
        k = len(pids)
        q, r = divmod(n_catalogs, k)
        seq = pids * q + [pids[(t_idx + i) % k] for i in range(r)]
        rng = random.Random(seed ^ zlib.crc32(tid.encode("utf-8")))
        rng.shuffle(seq)
        per_tile[tid] = seq
    return [
        {tid: seq[c_idx] for tid, seq in per_tile.items()}
        for c_idx in range(n_catalogs)
    ]


def _select_tables(
    candidates: dict[str, Any], *, fast: bool
) -> tuple[list[int], list[int]]:
    if not fast:
        direct_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.orientation == "DIRECT"
        ]
        mir_set = set(MIRROR_CHECK_PAIR_IDS)
        mirror_ids = [
            i
            for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
            if a.orientation == "MIROIR" and a.pair_id in mir_set
        ]
        return direct_ids, mirror_ids

    # Mode fast : 16 tables DIRECT (10 tables 3J stratifiees + 2x4J + 2x5J + 2x6J couvrant les 15 frontieres)
    direct_all = [
        (i, a)
        for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
        if a.orientation == "DIRECT"
    ]
    n3_all = [i for i, a in direct_all if a.n_players == 3]
    n3_ids = n3_all[:: max(1, len(n3_all) // 10)][:10]
    cov_fids: set[str] = set()
    fid_by_tid: dict[str, str] = {}
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        for tid in fr["tile_ids"]:
            fid_by_tid[str(tid)] = fid
    for i in n3_ids:
        a = ALL_394_ORIENTED_ASSISES[i]
        cfg = CoreConfig(n_players=a.n_players, peuples=a.peuples)
        for tid in cfg.frontier_slots:
            cov_fids.add(fid_by_tid[tid])

    extra_ids: list[int] = []
    for nf, quota in ((4, 2), (5, 2), (6, 2)):
        cands = [i for i, a in direct_all if a.n_players == nf]
        for _ in range(quota):
            best_i = max(
                (ix for ix in cands if ix not in extra_ids),
                key=lambda ix: (
                    len(
                        {
                            fid_by_tid[tid]
                            for tid in CoreConfig(
                                n_players=ALL_394_ORIENTED_ASSISES[ix].n_players,
                                peuples=ALL_394_ORIENTED_ASSISES[ix].peuples,
                            ).frontier_slots
                            if fid_by_tid[tid] not in cov_fids
                        }
                    ),
                    -ALL_394_ORIENTED_ASSISES[ix].pair_id,
                ),
            )
            extra_ids.append(best_i)
            a_b = ALL_394_ORIENTED_ASSISES[best_i]
            for tid in CoreConfig(
                n_players=a_b.n_players, peuples=a_b.peuples
            ).frontier_slots:
                cov_fids.add(fid_by_tid[tid])

    selected_direct = sorted(n3_ids + extra_ids)
    mir_set = set(MIRROR_CHECK_PAIR_IDS_FAST)
    mirror_ids = [
        i
        for i, a in enumerate(ALL_394_ORIENTED_ASSISES)
        if a.orientation == "MIROIR" and a.pair_id in mir_set
    ]
    return selected_direct, mirror_ids


def _semantic_option_bucket(
    obs: PlayerObs, tile_id: str, opt: tuple[Any, ...]
) -> str:
    act = str(opt[0])
    if act == "PASSER":
        return "PASSER"
    if act == "G11A_COPIER":
        return f"COPIER:{opt[2]}"
    if act == "G3C_REBONDIR":
        return f"REBOND:{opt[1]}"
    if act in (
        "G7C_GLISSER_REVE",
        "G12C_GLISSER_SAUT",
        "R9A_COPIER_REVE",
        "R9A_SONNER_GARDIEN",
        "R8B_MENAGE_PATRON",
        "R9A_POSER_CASE",
    ):
        if act == "R9A_SONNER_GARDIEN":
            return f"R9A:{opt[2]}"
        if act == "R8B_MENAGE_PATRON":
            r_dst = int(opt[2])
            return "R8B:" + ("LAISSER" if r_dst == obs.patron_ray else obs.cfg.peuples[r_dst])
        if act == "R9A_POSER_CASE":
            col = int(opt[2])
            return "R9A_CASE:" + ("BAS" if col <= 2 else ("MIL" if col <= 4 else "HAUT"))
        return act
    opt_len = len(opt)
    if opt_len >= 2 and str(opt[opt_len - 1]) in ("GAUCHE", "DROITE"):
        return f"{act}:{opt[opt_len - 1]}"
    if act in ("G6B_DETOURNER", "G14A_BUG_PISTE", "M5B_MYCELIUM"):
        col = int(opt[opt_len - 1])
        bracket = "BAS" if col <= 2 else ("MIL" if col <= 4 else "HAUT")
        return f"{act}:{bracket}"
    if act == "G4A_DEPLACER":
        col = int(opt[opt_len - 1])
        bracket = "BAS" if col <= 2 else ("MIL" if col <= 4 else "HAUT")
        return f"{act}:{bracket}"
    if act in (
        "M3B_APPEL_ESSAIM",
        "M5A_RAPPEL_ESSAIM",
        "G14B_PONTE_DU_TEJU",
        "G2B_PIEGE_LOIN",
        "G4C_PLONGER",
        "G8A_SURPLUS",
        "G9A_ETREINDRE",
        "G10A_ANNEAU_SOL",
        "G15A_DEFAUSSER_ALT",
        "G5B_PIEGE",
        "G9B_ENCRES",
        "R8A_PIEGE_MIROIR",
        "G3A_SAUT",
        "G11C_VERS_REVE",
        "G12B_RECUL_SOUCHE",
        "G7B_ECHANGE_REVE",
        "R10A_FEUX_FOLLETS",
        "PONDRE",
        "RECULER",
    ):
        for arg in opt[1:]:
            if isinstance(arg, int) and 0 <= arg < obs.cfg.n_players:
                r = int(arg)
                role = (
                    "PATRON"
                    if r == obs.patron_ray
                    else ("SOI" if r == obs.observer_seat else "AUTRE")
                )
                return f"{act}:{role}"
        return act
    return f"{tile_id}:{act}"


_EVAL_SUBAGENT_FOR_TIES: CoreAgent | None = None


def _get_eval_subagent() -> CoreAgent:
    global _EVAL_SUBAGENT_FOR_TIES
    if _EVAL_SUBAGENT_FOR_TIES is None:
        from bots.agents import _LOOKAHEAD_SUBAGENT  # type: ignore[attr-defined]

        _EVAL_SUBAGENT_FOR_TIES = _LOOKAHEAD_SUBAGENT
    assert _EVAL_SUBAGENT_FOR_TIES is not None
    return _EVAL_SUBAGENT_FOR_TIES


@dataclass
class _ExperienceInstrumentedAgent:
    base: AttentiveCoreAgent
    cat_specs: dict[str, Any]
    # Collecte sur les emplacements actifs (idx frontiere -> counters)
    sa_checks: dict[str, int]
    sa_changes: dict[str, int]
    bandeau_counts: dict[str, list[int]]
    choice_buckets: dict[str, dict[str, int]]
    choice_n: dict[str, int]
    choice_ties: dict[str, int]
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

        # Mesure en ligne de l'Agentivite silencieuse (AS) des tuiles actives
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
                    self.sa_checks[prof_key] = self.sa_checks.get(prof_key, 0) + 1
                    try:
                        self.cat_specs[tid] = replace(
                            orig_spec,
                            effect_kind="ETALON",
                        )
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
                                PlayerObs(st, seat, obs.open_paravents, obs.blind_all_paravents),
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
        chosen = self.base.choose_gardien_bandeau(obs, slot_idx, triggers)
        tid = obs.cfg.frontier_slots[slot_idx]
        eff_k = obs.cfg.tile_spec(tid).effect_kind
        parts = eff_k.split("_", 2)
        if len(parts) >= 2 and parts[1] in ("A", "B", "C"):
            prof_key = f"{parts[0]}:{parts[1]}"
            cnts = self.bandeau_counts.setdefault(prof_key, [0, 0])
            idx = 0 if len(triggers) == 0 or chosen == triggers[0] else 1
            cnts[idx] += 1
        return chosen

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
        eff_k = obs.cfg.tile_spec(tile_id).effect_kind
        parts = eff_k.split("_", 2)
        prof_key = f"{parts[0]}:{parts[1]}" if len(parts) >= 2 else tile_id

        if len(options) < 2:
            chosen = self.base.choose_tile_effect(obs, tile_id, window, options)
            if chosen and chosen[0] != "PASSER":
                self._mark_mot(
                    obs.observer_seat, obs.tour, _TILE_FAM_TO_MOT.get(tile_id, "SAC_JETONS")
                )
            return chosen

        # Evaluation exacte + mesure simultanee de DOM et EGA sans doublon de calcul
        if all(o[0] in ("PASSER", "RECULER") for o in options):
            chosen = self.base._choose_etalon_recul(obs, tile_id, options)
            is_tie = False
        elif window == "NID_ECLOSION" and all(
            o[0] == "PONDRE" and len(o) == 3 for o in options
        ):
            cells = tuple((int(o[1]), int(o[2])) for o in options)
            rc, pc = self.base.choose_eclosion_cell(obs, int(tile_id[1:]), cells)
            chosen = ("PONDRE", rc, pc)
            is_tie = False
        else:
            pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
            n_beliefs = (
                1
                if (obs.paravents_ouverts and eff_k != "G6_A_LE_CRI_QUI_REVELE")
                else 4
            )
            salts = [
                700 + ((self.base._salts[pid] + b * 31) & 0x3F)
                for b in range(n_beliefs)
            ]
            beliefs = [reconstruct_belief_state(obs, salt) for salt in salts]
            totals = [0.0] * len(options)
            tiebreaks = [0.0] * len(options)
            valid = [False] * len(options)
            sub_ag = _get_eval_subagent()
            for b_idx, base_sim in enumerate(beliefs):
                for o_idx, opt in enumerate(options):
                    sim_o = base_sim.clone(clone_metrics=False)
                    ok = apply_tile_option(sim_o, sub_ag, opt, track=False)
                    if ok:
                        valid[o_idx] = True
                        totals[o_idx] += evaluate_mid_turn_state(sim_o)
                        if b_idx == 0:
                            tiebreaks[o_idx] = self.base._opt_domain_tiebreak(
                                obs, base_sim, sim_o, opt
                            )
            best_opt, best_val = options[0], -1e9
            inv_b = 1.0 / float(n_beliefs)
            raw_vals = sorted(
                (totals[i] * inv_b for i in range(len(options)) if valid[i]),
                reverse=True,
            )
            is_tie = len(raw_vals) >= 2 and abs(raw_vals[0] - raw_vals[1]) <= 1e-6
            for o_idx, opt in enumerate(options):
                if not valid[o_idx]:
                    continue
                v = totals[o_idx] * inv_b + tiebreaks[o_idx]
                if v > best_val + 1e-9 or (
                    abs(v - best_val) <= 1e-9
                    and self.base._jitter(obs, scale=1e-7) > 5e-8
                ):
                    best_val, best_opt = v, opt
            chosen = best_opt

        self.choice_n[prof_key] = self.choice_n.get(prof_key, 0) + 1
        if is_tie:
            self.choice_ties[prof_key] = self.choice_ties.get(prof_key, 0) + 1
        b_lbl = _semantic_option_bucket(obs, tile_id, chosen)
        b_map = self.choice_buckets.setdefault(prof_key, {})
        b_map[b_lbl] = b_map.get(b_lbl, 0) + 1
        if chosen[0] != "PASSER":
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
        seat = obs.observer_seat
        tour = obs.tour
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


def _run_experience_chunk(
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
    games_out: list[dict[str, Any]] = []
    mir_out: list[dict[str, Any]] = []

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
            if is_mirror_check:
                ag: CoreAgent = AttentiveCoreAgent()
                go = play_game(st, ag, check_invariants=True)
                snap = st.metrics.ed_snapshot
                score_pct = (
                    100.0 * float(snap["ratio_arbres"])
                    if snap is not None
                    else 100.0 * go.ratio_arbres
                )
                mir_out.append(
                    {
                        "cat_idx": cat_idx,
                        "pair_id": assise.pair_id,
                        "score_pct": score_pct,
                    }
                )
                continue

            base_ag = AttentiveCoreAgent()
            if bot_kind != "B2_BONNE_MUET":
                from bots import make_agent

                made = make_agent(bot_kind)
                if isinstance(made, AttentiveCoreAgent):
                    base_ag = made

            inst_ag = _ExperienceInstrumentedAgent(
                base=base_ag,
                cat_specs=cat_specs,
                sa_checks={},
                sa_changes={},
                bandeau_counts={},
                choice_buckets={},
                choice_n={},
                choice_ties={},
                mot_masks=[{} for _ in range(n)],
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

            # Pilier 4 : sieges spectateurs & MOT(s)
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
                        if bt_g > 0 and bt_g < first_gov_bt:
                            first_gov_bt = bt_g
                is_spec = 1 if (
                    adj_mask.bit_count() <= 2
                    or gov_mask.bit_count() == 0
                    or first_gov_bt > 4
                ) else 0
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
    return games_out, mir_out


def _solve_ridge_cg(
    game_rows: list[tuple[int, list[int], float]],
    n_pairs_all: int,
    n_main: int,
    n_feat: int,
    *,
    lambda_main: float = 5.0,
    lambda_pair: float = 100.0,
    max_iter: int = 45,
) -> tuple[list[float], dict[int, float]]:
    """Resout (X_c^T X_c + D) w = X_c^T y_c par Gradient Conjugue avec effets fixes table."""
    n_obs = len(game_rows)
    if n_obs == 0 or n_feat == 0:
        return [0.0] * n_feat, {}

    lam = [lambda_main] * n_main + [lambda_pair] * (n_feat - n_main)
    t_cnt: dict[int, int] = defaultdict(int)
    t_ysum: dict[int, float] = defaultdict(float)
    for pid, _feats, yv in game_rows:
        t_cnt[pid] += 1
        t_ysum[pid] += yv
    t_ymean = {pid: t_ysum[pid] / float(cnt) for pid, cnt in t_cnt.items()}

    rhs = [0.0] * n_feat
    for pid, feats, yv in game_rows:
        yc = yv - t_ymean[pid]
        for f in feats:
            rhs[f] += yc

    def _matvec(v: list[float]) -> list[float]:
        u = [0.0] * n_obs
        t_usum: dict[int, float] = defaultdict(float)
        for idx, (pid, feats, _) in enumerate(game_rows):
            acc = 0.0
            for f in feats:
                acc += v[f]
            u[idx] = acc
            t_usum[pid] += acc
        t_umean = {pid: s / float(t_cnt[pid]) for pid, s in t_usum.items()}
        out = [lam[f] * v[f] for f in range(n_feat)]
        for idx, (pid, feats, _) in enumerate(game_rows):
            uc = u[idx] - t_umean[pid]
            for f in feats:
                out[f] += uc
        return out

    w = [0.0] * n_feat
    r = list(rhs)
    p = list(r)
    rsold = sum(x * x for x in r)
    if rsold <= 1e-18:
        return w, t_ymean
    for _ in range(max_iter):
        ap = _matvec(p)
        denom = sum(p[i] * ap[i] for i in range(n_feat))
        if abs(denom) <= 1e-18:
            break
        alpha = rsold / denom
        for i in range(n_feat):
            w[i] += alpha * p[i]
            r[i] -= alpha * ap[i]
        rsnew = sum(x * x for x in r)
        if rsnew < 1e-10:
            break
        beta = rsnew / rsold
        for i in range(n_feat):
            p[i] = r[i] + beta * p[i]
        rsold = rsnew
    _ = n_pairs_all
    return w, t_ymean


def _is_twist_lived_on_time(
    prof_key: str, mat_acts: int, first_mt: int, dist_mt: int
) -> bool:
    if prof_key in ENDGAME_TWIST_KEYS:
        return mat_acts >= 1
    if prof_key in ONE_SHOT_TWIST_KEYS:
        return 1 <= first_mt <= 4
    return 1 <= first_mt <= 4 and dist_mt >= 2


def run_experience_3ter(
    *,
    workers: int = 1,
    fast: bool = False,
    n_catalogs: int | None = None,
    difficulty: str = "NORMAL",
    bot_kind: str = "B2_BONNE_MUET",
    pool: Any = None,
    s00_pair_means: dict[int, float] | None = None,
    write_outputs: bool = True,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    candidates = load_candidates_v9()
    n_cats = n_catalogs if n_catalogs is not None else (18 if fast else 300)
    catalogs = generate_balanced_catalogs(candidates, n_cats)
    direct_ids, mirror_ids = _select_tables(candidates, fast=fast)

    # S00 fallback si appele en autonome
    direct_pair_ids = [ALL_394_ORIENTED_ASSISES[i].pair_id for i in direct_ids]
    base_means: dict[int, float] = dict(s00_pair_means or {})
    missing_s00_idx = [
        i
        for i in direct_ids
        if ALL_394_ORIENTED_ASSISES[i].pair_id not in base_means
    ]
    if missing_s00_idx:
        cat_et = build_catalog("ETALON", dual_gardiens=True)
        for ix in missing_s00_idx:
            a = ALL_394_ORIENTED_ASSISES[ix]
            st_0 = CoreState(
                CoreConfig(
                    n_players=a.n_players,
                    peuples=a.peuples,
                    exp_seed=EXP_SEED_EXPERIENCE_3TER,
                    rep_id=a.pair_id * 100,
                    difficulty=difficulty,
                    etalon=True,
                    continue_after_early_victory=True,
                    custom_catalog=cat_et,
                )
            )
            go_0 = play_game(st_0, AttentiveCoreAgent(), check_invariants=True)
            sn_0 = st_0.metrics.ed_snapshot
            base_means[a.pair_id] = (
                100.0 * float(sn_0["ratio_arbres"])
                if sn_0 is not None
                else 100.0 * go_0.ratio_arbres
            )

    # Decoupage equilibre des catalogues x tables
    ordered_direct = sorted(
        direct_ids, key=lambda idx: (-ALL_394_ORIENTED_ASSISES[idx].n_players, idx)
    )
    tasks: list[Any] = []
    # Premier tache: verification chirale sur catalogue 0
    if mirror_ids:
        tasks.append(
            (
                [(0, catalogs[0])],
                tuple(mirror_ids),
                difficulty,
                bot_kind,
                EXP_SEED_EXPERIENCE_3TER,
                True,
            )
        )
    cat_pairs = list(enumerate(catalogs))
    n_cat_chunks = max(1, min(len(cat_pairs), workers * 2))
    c_chunks = [cat_pairs[k::n_cat_chunks] for k in range(n_cat_chunks)]
    a_chunk_sz = 8 if fast else 16
    a_chunks = [
        tuple(ordered_direct[i : i + a_chunk_sz])
        for i in range(0, len(ordered_direct), a_chunk_sz)
    ]
    for cc in c_chunks:
        for ac in a_chunks:
            tasks.append(
                (cc, ac, difficulty, bot_kind, EXP_SEED_EXPERIENCE_3TER, False)
            )

    rows: list[dict[str, Any]] = []
    mir_rows: list[dict[str, Any]] = []
    if workers <= 1 and pool is None:
        for t in tasks:
            g_part, m_part = _run_experience_chunk(t)
            rows.extend(g_part)
            mir_rows.extend(m_part)
    elif pool is not None:
        for g_part, m_part in pool.imap_unordered(
            _run_experience_chunk, tasks, chunksize=1
        ):
            rows.extend(g_part)
            mir_rows.extend(m_part)
    else:
        with multiprocessing.Pool(processes=workers) as own_pool:
            for g_part, m_part in own_pool.imap_unordered(
                _run_experience_chunk, tasks, chunksize=1
            ):
                rows.extend(g_part)
                mir_rows.extend(m_part)

    # Controle chiral sur catalogue 0
    cat0_direct = {
        int(r["pair_id"]): float(r["score_pct"])
        for r in rows
        if int(r["cat_idx"]) == 0
    }
    chiral_diffs = [
        abs(cat0_direct[int(mr["pair_id"])] - float(mr["score_pct"]))
        for mr in mir_rows
        if int(mr["pair_id"]) in cat0_direct
    ]
    chiral_check_max_diff = round(max(chiral_diffs) if chiral_diffs else 0.0, 4)

    # Indexation des 74 profils & frontieres
    prof_keys: list[str] = []
    prof_nature: dict[str, str] = {}
    frontier_of_tile: dict[str, str] = {}
    for fr in candidates["frontiers"]:
        fid = str(fr["frontier_id"])
        for tid in fr["tile_ids"]:
            frontier_of_tile[str(tid)] = fid
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pk = f"{tid}:{prof['profile_id']}"
            prof_keys.append(pk)
            prof_nature[pk] = str(prof["nature"])

    main_idx = {pk: i for i, pk in enumerate(prof_keys)}
    n_main = len(prof_keys)
    pair_feat_idx: dict[tuple[int, int], int] = {}
    pair_feat_keys: list[tuple[str, str]] = []
    game_feats: list[tuple[int, list[int], float]] = []

    for r in rows:
        pid_tbl = int(r["pair_id"])
        slots_m = sorted(main_idx[pk] for pk in r["slots"])
        feats = list(slots_m)
        for a_i in range(len(slots_m)):
            ma = slots_m[a_i]
            for b_i in range(a_i + 1, len(slots_m)):
                mb = slots_m[b_i]
                key_p = (ma, mb)
                fidx = pair_feat_idx.get(key_p)
                if fidx is None:
                    fidx = n_main + len(pair_feat_keys)
                    pair_feat_idx[key_p] = fidx
                    pair_feat_keys.append((prof_keys[ma], prof_keys[mb]))
                feats.append(fidx)
        y_val = float(r["score_pct"]) - float(base_means[pid_tbl])
        game_feats.append((pid_tbl, feats, y_val))

    w_ridge, t_ymean = _solve_ridge_cg(
        game_feats,
        len(set(direct_pair_ids)),
        n_main,
        n_main + len(pair_feat_keys),
        lambda_main=5.0,
        lambda_pair=100.0,
    )

    # Top synergies inter-frontieres (frontier(t1) != frontier(t2)) avec IC95 par grappes
    inter_cands: list[tuple[int, str, str, float]] = []
    for pf_i, (pk0, pk1) in enumerate(pair_feat_keys):
        t0, t1 = pk0.split(":")[0], pk1.split(":")[0]
        if frontier_of_tile[t0] != frontier_of_tile[t1]:
            w_val = w_ridge[n_main + pf_i]
            inter_cands.append((n_main + pf_i, pk0, pk1, w_val))
    inter_cands.sort(key=lambda it: (-it[3], it[1], it[2]))
    top_cand_set = {it[0]: it for it in inter_cands[:60]}

    # Pour chaque top paire candidate, calculer le contraste factoriel 2x2 corrige des autres profils par table
    cand_pair_contrasts: dict[int, dict[int, list[list[float]]]] = {
        fidx: {} for fidx in top_cand_set
    }
    for r_i, (pid_tbl, feats, y_val) in enumerate(game_feats):
        r_obj = rows[r_i]
        slot_pks = set(r_obj["slots"].keys())
        main_sum = sum(w_ridge[f] for f in feats if f < n_main)
        resid_base = y_val - t_ymean[pid_tbl]
        for fidx, (_, pk0, pk1, _) in top_cand_set.items():
            t0, t1 = pk0.split(":")[0], pk1.split(":")[0]
            if not (any(k.startswith(t0 + ":") for k in slot_pks) and any(k.startswith(t1 + ":") for k in slot_pks)):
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

    inter_synergies_all: list[dict[str, Any]] = []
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
            mu_syn, se_syn, lo_syn, hi_syn = cluster_ci95(pair_diffs)
        else:
            mu_syn, se_syn, lo_syn, hi_syn = w_val, 0.0, w_val, w_val
        entry = {
            "pair": f"{pk0} × {pk1}",
            "p0": pk0,
            "p1": pk1,
            "synergy_pct": round(mu_syn, 2),
            "ridge_pct": round(w_val, 2),
            "ci95": [round(lo_syn, 2), round(hi_syn, 2)],
            "se": round(se_syn, 3),
            "n_tables": len(pair_diffs),
        }
        inter_synergies_all.append(entry)
        for me, oth in ((pk0, pk1), (pk1, pk0)):
            prev = best_any_by_prof.get(me)
            if prev is None or mu_syn > prev[1]:
                best_any_by_prof[me] = (oth, round(mu_syn, 2), [round(lo_syn, 2), round(hi_syn, 2)])

    inter_synergies_all.sort(
        key=lambda e: (float(e["synergy_pct"]), float(e["ridge_pct"])),
        reverse=True,
    )
    top_synergies_25 = inter_synergies_all[:25]

    # Aggregation Piliers 1, 2 & 4 par profil & par table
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
    prof_spec_with: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    prof_spec_without: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))

    # Par table & composition 3J
    tbl_tve_all: dict[int, list[int]] = defaultdict(list)
    tbl_tve_n: dict[int, list[int]] = defaultdict(list)
    comp3_rows: dict[str, list[int]] = defaultdict(list)
    comp3_pair_id: dict[str, int] = {}
    spec_by_peuple: dict[str, list[int]] = defaultdict(list)
    all_mot: list[int] = []
    bga_all: list[float] = []
    bga_6j: list[float] = []

    for r in rows:
        pid_tbl = int(r["pair_id"])
        n = int(r["n"])
        bga_all.append(float(r["bga_pt"]))
        if n == 6:
            bga_6j.append(float(r["bga_pt"]))

        table_twist_lived = 0
        has_any_twist = False
        slots_r: dict[str, tuple[int, int, int, int, int, int]] = r["slots"]
        for pk, (built, bt, mat_acts, first_mt, dist_mt, rooted) in slots_r.items():
            prof_games[pk] += 1
            prof_built[pk] += built
            prof_bt_sum[pk] += bt
            prof_mat_acts[pk] += mat_acts
            prof_rooted[pk] += rooted
            if built and not rooted:
                prof_keep_t3_6[pk] += 1
            if prof_nature[pk] == "TWIST":
                has_any_twist = True
                if _is_twist_lived_on_time(pk, mat_acts, first_mt, dist_mt):
                    prof_tve_ok[pk] += 1
                    table_twist_lived = 1

        if has_any_twist:
            tbl_tve_all[pid_tbl].append(table_twist_lived)
            tbl_tve_n[n].append(table_twist_lived)
            if n == 3:
                ck = str(r["key"]).split(":")[1] if ":" in str(r["key"]) else str(r["key"])
                comp3_rows[ck].append(table_twist_lived)
                comp3_pair_id[ck] = pid_tbl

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

        specs_in_game = [float(sp) for _pe, sp, _mt in r["seat_spect"]]
        mean_spec_game = sum(specs_in_game) / float(len(specs_in_game))
        for pe, is_sp, mot_s in r["seat_spect"]:
            spec_by_peuple[pe].append(int(is_sp))
            all_mot.append(int(mot_s))

        present_tids = {k.split(":")[0]: k for k in slots_r}
        for pk in prof_keys:
            tid = pk.split(":")[0]
            if tid in present_tids:
                if present_tids[tid] == pk:
                    prof_spec_with[pk][pid_tbl].append(mean_spec_game)
                else:
                    prof_spec_without[pk][pid_tbl].append(mean_spec_game)

    profiles_v2: dict[str, dict[str, Any]] = {}
    for pk in prof_keys:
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
        tie_pct = round(100.0 * prof_ch_ties.get(pk, 0) / float(ch_n), 1) if ch_n > 0 else None
        bc0, bc1 = prof_bandeau[pk]
        bc_tot = bc0 + bc1
        b_split = (
            [round(100.0 * bc0 / float(bc_tot), 1), round(100.0 * bc1 / float(bc_tot), 1)]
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
        profiles_v2[pk] = {
            "delta_eco_pct": round(float(w_ridge[main_idx[pk]]), 2),
            "eco_games": prof_games[pk],
            "eco_built_rate": round(100.0 * bt_cnt / float(ng), 1),
            "eco_mean_build_turn": (
                round(prof_bt_sum[pk] / float(bt_cnt), 2) if bt_cnt > 0 else None
            ),
            "eco_material_acts": round(prof_mat_acts[pk] / float(ng), 2),
            "active_keep_pct": round(100.0 * prof_keep_t3_6[pk] / float(max(1, bt_cnt)), 1)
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

    tve_all_vals = [v for lst in tbl_tve_all.values() for v in lst]
    tve_table_pct = (
        round(100.0 * sum(tve_all_vals) / float(len(tve_all_vals)), 1)
        if tve_all_vals
        else 0.0
    )
    tve_by_n = {
        str(nf): round(100.0 * sum(vals) / float(len(vals)), 1)
        for nf, vals in sorted(tbl_tve_n.items())
        if vals
    }
    tve_by_3p_comp = {
        ck: round(100.0 * sum(vals) / float(len(vals)), 1)
        for ck, vals in sorted(comp3_rows.items(), key=lambda kv: comp3_pair_id[kv[0]])
        if vals
    }
    spectator_rate_by_peuple = {
        pe: round(100.0 * sum(vals) / float(max(1, len(vals))), 1)
        for pe, vals in sorted(spec_by_peuple.items())
    }
    all_spec = [x for vals in spec_by_peuple.values() for x in vals]
    spectator_rate_pct = (
        round(100.0 * sum(all_spec) / float(len(all_spec)), 1) if all_spec else 0.0
    )
    mot_mean = round(sum(all_mot) / float(max(1, len(all_mot))), 2)

    elapsed_s = round(time.perf_counter() - t_start, 2)
    payload: dict[str, Any] = {
        "schema_version": "9.3ter",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fast_mode": fast,
        "exp_seed": EXP_SEED_EXPERIENCE_3TER,
        "engine_bots_sha256": compute_engine_bots_sha256(),
        "chiral_check_max_diff": chiral_check_max_diff,
        "n_catalogs": n_cats,
        "n_tables": len(direct_ids),
        "games": len(rows) + len(mir_rows),
        "elapsed_s": elapsed_s,
        "experience_summary": {
            "tve_table_pct": tve_table_pct,
            "tve_by_n": tve_by_n,
            "tve_by_3p_comp": tve_by_3p_comp,
            "spectator_rate_pct": spectator_rate_pct,
            "spectator_rate_by_peuple": spectator_rate_by_peuple,
            "mot_mean": mot_mean,
            "bga_pt_mean": round(sum(bga_all) / float(max(1, len(bga_all))), 3),
            "bga_6j_p95": round(percentile(bga_6j, 95.0), 3) if bga_6j else None,
        },
        "profiles": profiles_v2,
        "top_synergies_any_frontier": top_synergies_25,
    }

    if write_outputs:
        target_dir = (
            out_dir
            if out_dir is not None
            else (
                ROOT / ".tmp_runs" / "experience_fast"
                if fast
                else ROOT / "data" / "digests_executifs"
            )
        )
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / "experience_3ter_summary.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    print(
        f"[experience_3ter] OK | fast={fast} | cats={n_cats} | tables={len(direct_ids)} | "
        f"games={len(rows)} | TVE={tve_table_pct:.1f}% | spec={spectator_rate_pct:.1f}% | "
        f"MOT={mot_mean:.2f} | chiral={chiral_check_max_diff:.4f} | {elapsed_s:.2f}s"
    )
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Volet 2 Passe 3ter : catalogues complets equilibres et 4 Piliers Experience Joueur."
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--catalogs", type=int, default=None)
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()
    run_experience_3ter(
        workers=max(1, int(args.workers)),
        fast=bool(args.fast),
        n_catalogs=args.catalogs,
        write_outputs=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
