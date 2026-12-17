"""Volet 3 Passe 3ter : Banc de bifurcations reprenable & Valeur de Lecture du Plateau (VLP)."""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import random
import time
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bots import AttentiveCoreAgent
from campaigns.experience_joueur_3ter import (
    _select_tables,
    _semantic_option_bucket,
    generate_balanced_catalogs,
)
from campaigns.stats import compute_engine_bots_sha256
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CoreAgent,
    CoreConfig,
    CoreState,
    PlayerObs,
    build_candidate_catalog,
    load_candidates_v9,
    run_step1_menace,
    run_step2_wave,
    run_step3_constructions,
    run_step4_assaut,
    run_step5_bilan_menage,
)

ROOT: Path = Path(__file__).resolve().parent.parent
EXP_SEED_BIFURCATIONS: int = 20261218
MACRO_KEYS: tuple[str, ...] = (
    "MACRO_BUILD_T1_T3",
    "MACRO_BANDEAU_GARDIEN",
    "MACRO_ROOT_T4_T6",
)


def _norm_pdf(z: float) -> float:
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


@dataclass
class _DecisionSample:
    choice_key: str
    seq: int
    opt_a: Any
    opt_b: Any
    salts_after: list[int]
    prefixed_history: list[Any]


@dataclass
class _TurnRecorderAgent:
    """Enregistre les decisions du bot sur un tour complet et recolte les bifurcations candidates."""

    base: AttentiveCoreAgent
    want_quotas: dict[str, int]
    found_counts: dict[str, int]
    rng: random.Random
    samples: list[_DecisionSample]
    history: list[Any]
    max_samples_per_turn: int = 3
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False

    def __post_init__(self) -> None:
        self.open_paravents = self.base.open_paravents
        self.blind_all_paravents = self.base.blind_all_paravents
        self.silo_wave_snapshot = self.base.silo_wave_snapshot

    def _record_decision(
        self,
        choice_key: str | None,
        chosen: Any,
        alt_opt: Any | None,
    ) -> Any:
        seq = len(self.history)
        if (
            choice_key is not None
            and alt_opt is not None
            and alt_opt != chosen
            and len(self.samples) < self.max_samples_per_turn
        ):
            q = self.want_quotas.get(choice_key, 0)
            c = self.found_counts.get(choice_key, 0)
            if c < q:
                self.samples.append(
                    _DecisionSample(
                        choice_key=choice_key,
                        seq=seq,
                        opt_a=chosen,
                        opt_b=alt_opt,
                        salts_after=list(self.base._salts),
                        prefixed_history=list(self.history),
                    )
                )
                self.found_counts[choice_key] = c + 1
        self.history.append(chosen)
        return chosen

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        return self.base.seat_wave_priority(obs, is_wave1=is_wave1)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_wave_target(obs, legal, is_wave1=is_wave1)
        alt_opt: Any = None
        ckey: str | None = None
        if obs.tour in (1, 2, 3) and self.found_counts.get("MACRO_BUILD_T1_T3", 0) < self.want_quotas.get("MACRO_BUILD_T1_T3", 0):
            front_opts = tuple(o for o in legal if o[0] == "FRONTIERE")
            other_opts = tuple(o for o in legal if o[0] in ("FORET", "REVE"))
            if front_opts and other_opts:
                ckey = "MACRO_BUILD_T1_T3"
                opp = other_opts if chosen[0] == "FRONTIERE" else front_opts
                alt_opt = self.base._eval_wave(obs, opp, is_wave1=is_wave1)[0]
        return self._record_decision(ckey, chosen, alt_opt)

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        chosen = self.base.choose_duel(obs, r, p)
        return bool(self._record_decision(None, chosen, None))

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        chosen = self.base.choose_tambour(obs, r_num)
        return bool(self._record_decision(None, chosen, None))

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        chosen = self.base.choose_construction_order(obs, pairs)
        return self._record_decision(None, chosen, None)

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        chosen = self.base.choose_gardien_bandeau(obs, slot_idx, triggers)
        alt_opt: Any = None
        ckey: str | None = None
        if len(triggers) >= 2:
            ckey = "MACRO_BANDEAU_GARDIEN"
            alt_opt = triggers[1] if chosen == triggers[0] else triggers[0]
        return int(self._record_decision(ckey, chosen, alt_opt))

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        chosen = self.base.choose_nid_parcel(obs, slot_idx, cells)
        return self._record_decision(None, chosen, None)

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_tile_effect(obs, tile_id, window, options)
        alt_opt: Any = None
        ckey: str | None = None
        if len(options) >= 2:
            eff_k = obs.cfg.tile_spec(tile_id).effect_kind
            parts = eff_k.split("_", 2)
            if len(parts) >= 2 and parts[1] in ("A", "B", "C"):
                ckey = f"{parts[0]}:{parts[1]}"
                b_chosen = _semantic_option_bucket(obs, tile_id, chosen)
                diff_bucket = [
                    o
                    for o in options
                    if o != chosen and _semantic_option_bucket(obs, tile_id, o) != b_chosen
                ]
                pool_alt = diff_bucket if diff_bucket else [o for o in options if o != chosen]
                if pool_alt:
                    alt_opt = pool_alt[self.rng.randrange(len(pool_alt))]
        return self._record_decision(ckey, chosen, alt_opt)

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        chosen = self.base.choose_oiseau_die(obs, card, dice)
        return int(self._record_decision(None, chosen, None))

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        chosen = self.base.choose_saboteur_target(obs, targets)
        return self._record_decision(None, chosen, None)

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        chosen = self.base.choose_eclosion_cell(obs, m_num, cells)
        return self._record_decision(None, chosen, None)

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        chosen = self.base.choose_reve_etouffer(obs, col_1_6, machines)
        return self._record_decision(None, chosen, None)

    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        chosen = self.base.choose_patron_dismantle(obs, ray, slots)
        return int(self._record_decision(None, chosen, None))

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        chosen = self.base.choose_accalmie(obs, options)
        alt_opt: Any = None
        ckey: str | None = None
        if obs.tour in (4, 5, 6):
            enr_opts = [o for o in options if str(o[0]).startswith("ENRACINER")]
            non_enr = [o for o in options if not str(o[0]).startswith("ENRACINER")]
            if enr_opts and non_enr:
                ckey = "MACRO_ROOT_T4_T6"
                if str(chosen[0]).startswith("ENRACINER"):
                    alt_opt = next((o for o in non_enr if o[0] == "PASSER"), non_enr[0])
                else:
                    alt_opt = enr_opts[0]
        return self._record_decision(ckey, chosen, alt_opt)


@dataclass
class _ScriptedTurnReplayAgent:
    """Rejoue le prefixe exact des decisions [0..target_seq-1], impose forced_opt en target_seq, puis delegue."""

    history: list[Any]
    target_seq: int
    forced_opt: Any
    salts_after_target: list[int]
    tail_bot: AttentiveCoreAgent
    seq: int = 0
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False

    def __post_init__(self) -> None:
        self.open_paravents = self.tail_bot.open_paravents
        self.blind_all_paravents = self.tail_bot.blind_all_paravents
        self.silo_wave_snapshot = self.tail_bot.silo_wave_snapshot

    def _next_step(self, fn: Any) -> Any:
        cur = self.seq
        self.seq += 1
        if cur < self.target_seq:
            return self.history[cur]
        if cur == self.target_seq:
            self.tail_bot._salts[:] = self.salts_after_target
            return self.forced_opt
        return fn()

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        return self.tail_bot.seat_wave_priority(obs, is_wave1=is_wave1)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        return self._next_step(
            lambda: self.tail_bot.choose_wave_target(obs, legal, is_wave1=is_wave1)
        )

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        return bool(self._next_step(lambda: self.tail_bot.choose_duel(obs, r, p)))

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        return bool(self._next_step(lambda: self.tail_bot.choose_tambour(obs, r_num)))

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._next_step(
            lambda: self.tail_bot.choose_construction_order(obs, pairs)
        )

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        return int(
            self._next_step(
                lambda: self.tail_bot.choose_gardien_bandeau(obs, slot_idx, triggers)
            )
        )

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._next_step(
            lambda: self.tail_bot.choose_nid_parcel(obs, slot_idx, cells)
        )

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        return self._next_step(
            lambda: self.tail_bot.choose_tile_effect(obs, tile_id, window, options)
        )

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        return int(
            self._next_step(
                lambda: self.tail_bot.choose_oiseau_die(obs, card, dice)
            )
        )

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._next_step(
            lambda: self.tail_bot.choose_saboteur_target(obs, targets)
        )

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._next_step(
            lambda: self.tail_bot.choose_eclosion_cell(obs, m_num, cells)
        )

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._next_step(
            lambda: self.tail_bot.choose_reve_etouffer(obs, col_1_6, machines)
        )

    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        return int(
            self._next_step(
                lambda: self.tail_bot.choose_patron_dismantle(obs, ray, slots)
            )
        )

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        return self._next_step(
            lambda: self.tail_bot.choose_accalmie(obs, options)
        )


def _play_rest_of_turn(st: CoreState, agent: CoreAgent) -> Any:
    run_step1_menace(st, track=True)
    run_step2_wave(st, agent, track=True)
    run_step3_constructions(st, agent, track=True)
    run_step4_assaut(st, agent, track=True)
    return run_step5_bilan_menage(st, agent, check_invariants=False, track=True)


def _finish_game_from_next_turn(st: CoreState, agent: CoreAgent) -> tuple[float, str]:
    while True:
        go = _play_rest_of_turn(st, agent)
        if go is not None:
            return 100.0 * float(go.ratio_arbres), str(go.cause_fin)


def _eval_bifurcation_worker(
    task: tuple[
        str,
        CoreState,
        int,
        Any,
        Any,
        list[Any],
        list[int],
        int,
        int,
    ],
) -> tuple[str, float, float, float]:
    (
        choice_key,
        turn_snap,
        seq,
        opt_a,
        opt_b,
        pref_hist,
        salts_after,
        k_futures,
        future_seed_base,
    ) = task

    st_a = turn_snap.clone(clone_metrics=True)
    ag_a = _ScriptedTurnReplayAgent(
        history=pref_hist,
        target_seq=seq,
        forced_opt=opt_a,
        salts_after_target=list(salts_after),
        tail_bot=AttentiveCoreAgent(),
    )
    go_a = _play_rest_of_turn(st_a, ag_a)

    st_b = turn_snap.clone(clone_metrics=True)
    ag_b = _ScriptedTurnReplayAgent(
        history=pref_hist,
        target_seq=seq,
        forced_opt=opt_b,
        salts_after_target=list(salts_after),
        tail_bot=AttentiveCoreAgent(),
    )
    go_b = _play_rest_of_turn(st_b, ag_b)

    diffs: list[float] = []
    shifts = 0
    for k in range(k_futures):
        fut_rep = future_seed_base + k * 9973
        if go_a is not None:
            sc_a = 100.0 * float(go_a.ratio_arbres)
            c_a = str(go_a.cause_fin)
        else:
            sim_a = st_a.clone(clone_metrics=False)
            sim_a.cfg = replace(
                sim_a.cfg, rep_id=fut_rep, continue_after_early_victory=False
            )
            sc_a, c_a = _finish_game_from_next_turn(sim_a, AttentiveCoreAgent())

        if go_b is not None:
            sc_b = 100.0 * float(go_b.ratio_arbres)
            c_b = str(go_b.cause_fin)
        else:
            sim_b = st_b.clone(clone_metrics=False)
            sim_b.cfg = replace(
                sim_b.cfg, rep_id=fut_rep, continue_after_early_victory=False
            )
            sc_b, c_b = _finish_game_from_next_turn(sim_b, AttentiveCoreAgent())

        diffs.append(sc_a - sc_b)
        if c_a != c_b:
            shifts += 1

    delta_i = sum(diffs) / float(max(1, k_futures))
    if k_futures > 1:
        var_k = sum((d - delta_i) ** 2 for d in diffs) / float(k_futures - 1)
        sigma2_i = var_k / float(k_futures)
    else:
        sigma2_i = 0.0
    end_shift_i = float(shifts) / float(max(1, k_futures))
    return choice_key, delta_i, sigma2_i, end_shift_i


def _collect_decisions(
    candidates: dict[str, Any],
    *,
    fast: bool,
    target_per_profile: int,
    target_per_macro: int,
) -> list[tuple[str, CoreState, int, Any, Any, list[Any], list[int], int]]:
    direct_ids, _ = _select_tables(candidates, fast=fast)
    n_cats = 36 if fast else 300
    catalogs = generate_balanced_catalogs(candidates, n_cats, seed=EXP_SEED_BIFURCATIONS)

    want_quotas: dict[str, int] = {mk: target_per_macro for mk in MACRO_KEYS}
    prof_keys: list[str] = []
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pk = f"{tid}:{prof['profile_id']}"
            prof_keys.append(pk)
            want_quotas[pk] = target_per_profile

    found_counts: dict[str, int] = defaultdict(int)
    rng = random.Random(EXP_SEED_BIFURCATIONS)
    collected: list[tuple[str, CoreState, int, Any, Any, list[Any], list[int], int]] = []

    max_games = 36 if fast else 1200
    game_idx = 0
    # Phase 1A : balayage equilibre de catalogues complets
    for c_idx, ov in enumerate(catalogs):
        if game_idx >= max_games:
            break
        cat_specs = build_candidate_catalog(ov)
        step = max(1, len(direct_ids) // (4 if fast else 12))
        for a_idx in direct_ids[c_idx % step :: step]:
            if game_idx >= max_games:
                break
            a = ALL_394_ORIENTED_ASSISES[a_idx]
            cfg = CoreConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=EXP_SEED_BIFURCATIONS,
                rep_id=400000 + game_idx,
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
            game_idx += 1

    # Phase 1B : complement cible pour profils a choix rares n'ayant pas atteint le quota
    frontier_pairs: dict[str, list[int]] = defaultdict(list)
    for a_idx in direct_ids:
        a = ALL_394_ORIENTED_ASSISES[a_idx]
        for tid in CoreConfig(n_players=a.n_players, peuples=a.peuples).frontier_slots:
            frontier_pairs[tid].append(a_idx)

    # Ne cibler que les profils explicites (non purement automatiques / continus connues)
    min_req = 1 if fast else 20
    all_choice_cands = [
        pk
        for tile in candidates["tiles"]
        for prof in tile["profiles"]
        for pk in (f"{tile['tile_id']}:{prof['profile_id']}",)
        if not bool(prof["is_continuous"])
        and str(prof["window_tag"]) != "DECOMPTE_BILAN"
        and found_counts.get(pk, 0) < min(min_req, target_per_profile)
    ]
    extra_idx = 0
    for pk in all_choice_cands:
        tid, pid = pk.split(":")
        a_pool = frontier_pairs.get(tid, direct_ids)
        if not a_pool:
            continue
        tries = 0
        max_tries = 2 if fast else 30
        target_sub = 1 if fast else 25
        while found_counts.get(pk, 0) < target_sub and tries < max_tries:
            ov = dict(catalogs[(extra_idx + tries) % len(catalogs)])
            ov[tid] = pid
            # Favoriser la co-presence de R9/G11 si profil miroir/copie
            if pk in ("G11:A", "R9:A", "R2:A", "G3:C"):
                ov["G10"] = "A"
                ov["R1"] = "C"
                ov["G8"] = "A"
            cat_specs = build_candidate_catalog(ov)
            a = ALL_394_ORIENTED_ASSISES[a_pool[tries % len(a_pool)]]
            cfg = CoreConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=EXP_SEED_BIFURCATIONS,
                rep_id=800000 + extra_idx * 100 + tries,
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
                    want_quotas={pk: target_per_profile},
                    found_counts=found_counts,
                    rng=rng,
                    samples=[],
                    history=[],
                    max_samples_per_turn=2,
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
        extra_idx += 1

    return collected


def _aggregate_vlp(rows: list[tuple[float, float, float]]) -> dict[str, Any]:
    m = len(rows)
    if m == 0:
        return {
            "n_decisions": 0,
            "mu_pt": 0.0,
            "tau_pt": 0.0,
            "bascule_pct": 0.0,
            "vlp_pt": 0.0,
            "end_shift_pct": 0.0,
        }
    deltas = [r[0] for r in rows]
    sig2s = [r[1] for r in rows]
    shifts = [r[2] for r in rows]
    mu = sum(deltas) / float(m)
    var_d = sum((x - mu) ** 2 for x in deltas) / float(max(1, m - 1)) if m > 1 else 0.0
    tau2 = max(0.0, var_d - (sum(sig2s) / float(m)))
    tau = math.sqrt(tau2)
    if tau <= 1e-6:
        bascule = 0.0
        vlp = 0.0
    else:
        z = abs(mu) / tau
        bascule = _norm_cdf(-z)
        vlp = max(0.0, tau * _norm_pdf(z) - abs(mu) * bascule)
    return {
        "n_decisions": m,
        "mu_pt": round(mu, 3),
        "tau_pt": round(tau, 3),
        "bascule_pct": round(100.0 * bascule, 1),
        "vlp_pt": round(vlp, 3),
        "end_shift_pct": round(100.0 * (sum(shifts) / float(m)), 1),
    }


def _classify_choice(
    stats: dict[str, Any],
    *,
    dom_pct: float | None,
    tie_pct: float | None,
) -> str:
    if int(stats["n_decisions"]) == 0:
        return "AUTOMATIQUE_SILENCIEUX"
    vlp = float(stats["vlp_pt"])
    mu = float(stats["mu_pt"])
    basc = float(stats["bascule_pct"])
    dom = float(dom_pct) if dom_pct is not None else 50.0
    tie = float(tie_pct) if tie_pct is not None else 0.0
    if vlp >= 0.25:
        if dom <= 90.0 and tie <= 80.0:
            return "VRAI_DILEMME"
        return "RAIL_OU_TIRAGE_BOT"
    if abs(mu) >= 0.50 and basc < 15.0:
        return "EVIDENCE_TRIVIALE"
    if vlp >= 0.12:
        return "CHOIX_NUANCE"
    return "FAUX_CHOIX"


def run_bifurcations(
    *,
    workers: int = 1,
    fast: bool = False,
    pool: Any = None,
    volet2_profiles: dict[str, dict[str, Any]] | None = None,
    write_outputs: bool = True,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    candidates = load_candidates_v9()
    k_futures = 2 if fast else 6
    target_per_profile = 6 if fast else 100
    target_per_macro = 8 if fast else 120

    raw_samples = _collect_decisions(
        candidates,
        fast=fast,
        target_per_profile=target_per_profile,
        target_per_macro=target_per_macro,
    )
    tasks = [
        (ck, snap, seq, oa, ob, hist, salts, k_futures, f_seed)
        for (ck, snap, seq, oa, ob, hist, salts, f_seed) in raw_samples
    ]

    grouped: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    if workers <= 1 and pool is None:
        for t in tasks:
            ck, d_i, s2_i, es_i = _eval_bifurcation_worker(t)
            grouped[ck].append((d_i, s2_i, es_i))
    elif pool is not None:
        for ck, d_i, s2_i, es_i in pool.imap_unordered(
            _eval_bifurcation_worker, tasks, chunksize=4
        ):
            grouped[ck].append((d_i, s2_i, es_i))
    else:
        with multiprocessing.Pool(processes=workers) as own_pool:
            for ck, d_i, s2_i, es_i in own_pool.imap_unordered(
                _eval_bifurcation_worker, tasks, chunksize=4
            ):
                grouped[ck].append((d_i, s2_i, es_i))

    macro_out: dict[str, dict[str, Any]] = {}
    for mk in MACRO_KEYS:
        st_m = _aggregate_vlp(grouped.get(mk, []))
        st_m["choice_cls"] = _classify_choice(st_m, dom_pct=50.0, tie_pct=0.0)
        macro_out[mk] = st_m

    prof_out: dict[str, dict[str, Any]] = {}
    v2_map = volet2_profiles or {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pk = f"{tid}:{prof['profile_id']}"
            st_p = _aggregate_vlp(grouped.get(pk, []))
            v2_p = v2_map.get(pk, {})
            dom_v = v2_p.get("dom_pct")
            tie_v = v2_p.get("tie_pct")
            st_p["choice_cls"] = _classify_choice(
                st_p,
                dom_pct=float(dom_v) if dom_v is not None else None,
                tie_pct=float(tie_v) if tie_v is not None else None,
            )
            prof_out[pk] = st_p

    elapsed_s = round(time.perf_counter() - t_start, 2)
    payload: dict[str, Any] = {
        "schema_version": "9.3ter",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fast_mode": fast,
        "exp_seed": EXP_SEED_BIFURCATIONS,
        "engine_bots_sha256": compute_engine_bots_sha256(),
        "k_futures": k_futures,
        "decisions_sampled": len(raw_samples),
        "elapsed_s": elapsed_s,
        "macro_bifurcations": macro_out,
        "profiles": prof_out,
    }

    if write_outputs:
        target_dir = (
            out_dir
            if out_dir is not None
            else (
                ROOT / ".tmp_runs" / "bifurcations_fast"
                if fast
                else ROOT / "data" / "digests_executifs"
            )
        )
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / "bifurcations_3ter.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    n_vrai = sum(1 for v in prof_out.values() if v["choice_cls"] == "VRAI_DILEMME")
    n_faux = sum(1 for v in prof_out.values() if v["choice_cls"] == "FAUX_CHOIX")
    print(
        f"[bifurcations] OK | fast={fast} | decisions={len(raw_samples)} | k={k_futures} | "
        f"VRAI_DILEMME={n_vrai} | FAUX_CHOIX={n_faux} | {elapsed_s:.2f}s"
    )
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Volet 3 Passe 3ter : banc de bifurcations & VLP (Piliers 2 & 3)."
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()
    run_bifurcations(
        workers=max(1, int(args.workers)),
        fast=bool(args.fast),
        write_outputs=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
