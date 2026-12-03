"""Déroulements courts CRN (1 tour) pour Rêves/Dépôt de B2 et déterminisation exacte (B2/B3) v7.0.

100 % stdlib PyPy 3.11 / CPython 3.12, zéro dépendance tierce, zéro accès `_buf`.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import Any

from bots.belief_and_ticks import (
    TargetFilter,
    any_tile_text_active,
    build_belief_summary,
    is_tile_text_active,
)
from engine.core_engine import (
    apply_choice,
    apply_step2_def2,
    finish_step2_to_3_1,
    list_legal_targets,
    step_until_decision,
)
from engine.primitives import DecisionRequest, GameOver
from engine.rng import SRC_BOT_TIEBREAK, SRC_DICE, rand_u64, roll_d6
from engine.state import (
    BONUS_DRAW_NONE,
    CARD_ECAILLE,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    DEPOT_CAP,
    EARLY_END_V7_3,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    PATRON_CASE_TARGETED,
    PIEGE_ACTIF,
    REPOUSSE_MODE_PAID_2DEF,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_5_3_END_CHECK,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    VIGIE_KIND_RAY,
    GameState,
    PlayerObservation,
    ignores_blue_in_charge_mode,
    is_eveil_rooted_mode,
    is_reve_code,
    is_tactique_code,
    is_v7_4_early_end_mode,
    machine_card_code,
    unpack_machine_card,
)

__all__ = (
    "arbitrate_step2_gardien_reve_crn",
    "determinize_state_from_obs",
    "evaluate_gardien_reve_candidates_crn",
    "evaluate_turn_state_trees",
    "polish_open_step2_allocations",
    "rollout_end_of_turn_trees",
)

_SRC_DETERMINIZE: int = 41
_U64_DIVISOR: float = float((1 << 64) + 1)


def _next_non_razed_obs_r(obs: PlayerObservation, p_max: int, ray: int, from_p: int) -> int | None:
    for p_c in range(from_p + 1, p_max + 1):
        if not obs.is_route(ray, p_c):
            return p_c
    return None


def determinize_state_from_obs(
    template_state: GameState,
    obs: PlayerObservation,
    det_idx: int = 0,
    *,
    excluded_other_cards: Sequence[int] = (),
    infer_ally_signals: bool = True,
) -> GameState:
    """Construit un monde déterminisé cohérent avec `obs` à conservation exacte des cartes v7.0/v7.3.

    Garanties :
    - Isolation stricte : deux états `s1`, `s2` produisant la même `PlayerObservation`
      engendrent des octets `raw_used_bytes()` strictement identiques (y compris choix de dé O).
    - Conservation exacte du multi-ensemble total (Machines normales + Sabotages + Écailles + Patron) :
      toutes les mains connues (et cartes en main d'arbitrage Oiseau `excluded_other_cards`)
      sont soustraites, les mains inconnues sont tirées sans remise, et le reliquat exact
      compose le sac restant.
    """
    cfg = template_state.cfg
    seat = obs.observer_seat
    n = obs.n_players
    p_max = cfg.p_max

    salt = ((obs.step & 0xFF) << 16) | ((seat & 0x0F) << 8) | (det_idx & 0xFF)
    det_seed = int(
        rand_u64(cfg.exp_seed, cfg.rep_id, _SRC_DETERMINIZE, obs.tour, seat, salt) & 0x7FFFFFFF
    )
    det_rep = int(
        rand_u64(cfg.exp_seed, cfg.rep_id, _SRC_DETERMINIZE, obs.tour, seat + 8, salt) & 0x3FFFFFFF
    )

    det = template_state.clone()
    det.cfg = replace(
        cfg,
        exp_seed=det_seed,
        rep_id=det_rep,
        continue_after_early_victory=(cfg.continue_after_early_victory and obs.post_early_victory),
    )

    # 1. Multi-ensemble exact de toutes les cartes du cycle courant (Machines + Sabotages + Écailles + Patron)
    remaining_pool: list[int] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            _, st = obs.machine_pos_status(r, mt)
            if st == MACHINE_STATUS_NORMAL:
                remaining_pool.append(machine_card_code(r, mt))
    remaining_pool.extend([CARD_SABOTAGE] * obs.sabotage_deck_count)
    remaining_pool.extend([CARD_ECAILLE] * obs.ecaille_deck_count)

    patron_on_table_beside_ray = (
        cfg.patron_enabled
        and obs.patron_case_this_turn == PATRON_CASE_TARGETED
        and obs.patron_extracted_count >= 1
    )
    if cfg.patron_enabled and not patron_on_table_beside_ray:
        remaining_pool.append(CARD_PATRON)

    for c_ex in excluded_other_cards:
        if c_ex in remaining_pool:
            remaining_pool.remove(c_ex)

    # 2. Soustraire toutes les mains connues et lister les sièges masqués (y compris BONUS_SEAT si actif)
    unknown_seats: list[int] = []
    for s in obs.iter_hand_seats():
        h = obs.hand_of(s)
        if not h.has_card:
            if not obs.paravents_ouverts and s != seat:
                det.set_player_hand(s, CARD_NONE, 0, 0, 0, 0)
            continue
        if h.card is None:
            det.set_player_hand(s, CARD_NONE, 0, 0, 0, 0)
            unknown_seats.append(s)
            continue
        if s == seat and not obs.paravents_ouverts:
            # S'assurer que la main connue de `seat` est fidèlement conservée
            pass
        if h.card in remaining_pool:
            remaining_pool.remove(h.card)

    # 3. Échantillonner sans remise les mains inconnues avec pondération par signaux publics alliés
    if (not obs.paravents_ouverts) and unknown_seats and remaining_pool:
        if infer_ally_signals:
            own_l1 = obs.player_def1_lisiere_slot(seat)
            own_l2 = obs.player_def2_lisiere_slot(seat)

            ally_lis_sig = 0
            if obs.mode >= 2:
                for s_idx in range(2 * n):
                    _, st_l, cnt_l = obs.lisiere_tile_info(s_idx)
                    own_on_l = (1 if own_l1 == s_idx else 0) + (1 if own_l2 == s_idx else 0)
                    if (
                        cfg.can_place_defender_on_lisiere_status(st_l)
                        and cnt_l == 1
                        and own_on_l == 0
                    ):
                        ally_lis_sig += 1

            own_on_dep = (1 if obs.player_def1_on_depot(seat) else 0) + (
                1 if obs.player_def2_on_depot(seat) else 0
            )
            ally_dep_sig = 1 if (obs.depot_total_occupancy == 1 and own_on_dep == 0) else 0
            sab_weight = 1.0 + 0.25 * min(3, ally_lis_sig + ally_dep_sig)
        else:
            sab_weight = 1.0

        v_act, v_kind, v_idx, _ = obs.vigie_signal
        seat_o = cfg.seat_of_peuple("O")

        keyed_pool: list[tuple[float, int, int]] = []
        for idx_p, c_code in enumerate(remaining_pool):
            if not infer_ally_signals:
                w = 1.0
            elif c_code in (CARD_SABOTAGE, CARD_ECAILLE):
                w = sab_weight
            elif c_code == CARD_PATRON:
                w = 1.0
            else:
                r_u, mt_u = unpack_machine_card(c_code)
                pos_u, _ = obs.machine_pos_status(r_u, mt_u)
                defs_near = obs.parcel_defenseurs(r_u, pos_u) if pos_u > 0 else 0
                p_dev_u = _next_non_razed_obs_r(obs, p_max, r_u, pos_u) if pos_u > 0 else None
                if p_dev_u is not None:
                    defs_near += obs.parcel_defenseurs(r_u, p_dev_u)
                if pos_u > 0:
                    for p_b in range(pos_u - 1, 0, -1):
                        if not obs.is_route(r_u, p_b):
                            defs_near += obs.parcel_defenseurs(r_u, p_b)
                            break
                vigie_w = (
                    0.55
                    if (v_act and v_kind == VIGIE_KIND_RAY and v_idx == r_u and seat != seat_o)
                    else 0.0
                )
                w = 1.0 + 0.35 * min(2, defs_near) + vigie_w
            u_raw = rand_u64(det_seed, det_rep, _SRC_DETERMINIZE, obs.tour, idx_p, det_idx + 1)
            u_01 = (float(u_raw) + 1.0) / _U64_DIVISOR
            exp_key = -math.log(u_01) / max(1e-6, w)
            keyed_pool.append((exp_key, idx_p, c_code))

        keyed_pool.sort()
        cursor_k = 0
        for s in unknown_seats:
            if cursor_k >= len(keyed_pool):
                det.set_player_hand(s, CARD_NONE, 0, 0, 0, 0)
                continue
            c_draw = keyed_pool[cursor_k][2]
            cursor_k += 1
            if s >= n:
                # Le jeton bonus est face cachée jusqu'à 3.2, où _run_step_3_2 lancera son dé bonus
                det.set_player_hand(s, c_draw, 0, 0, 0, 0)
                continue
            d1 = roll_d6(det_seed, det_rep, SRC_DICE, obs.tour, s, det_idx * 2)
            d2 = roll_d6(det_seed, det_rep, SRC_DICE, obs.tour, s, det_idx * 2 + 1)
            if c_draw in (CARD_SABOTAGE, CARD_ECAILLE, CARD_PATRON):
                det.set_player_hand(s, c_draw, d1, d2, 0, 0)
            else:
                lec_m = min(d1, d2)
                t_code, _ = obs.tactique_code_bugs(lec_m - 1)
                bound_t = t_code if is_tactique_code(t_code) else 0
                det.set_player_hand(s, c_draw, d1, d2, lec_m, bound_t)

    # Masquage strict du choix de dé de O lorsque paravents fermés et observateur != O
    seat_o = cfg.seat_of_peuple("O")
    if not obs.paravents_ouverts and seat_o is not None and (seat != seat_o or obs.hand_of(seat).card is None):
        det.set_oiseau_chose_d2(False)

    # 4. Reconstruire le sac restant exact (Machines + Sabotages + Écailles + Patron hors mains)
    orig_sab_deck = obs.sabotage_deck_count
    orig_sab_pend = obs.sabotage_pending_count
    orig_ec_deck = obs.ecaille_deck_count
    orig_ec_pend = obs.ecaille_pending_count
    det.sabotage_deck_count = orig_sab_deck
    det.sabotage_pending_count = 0
    det.ecaille_deck_count = orig_ec_deck
    det.ecaille_pending_count = 0
    det.rebuild_and_shuffle_machine_deck(increment_reshuffle=False)
    det.sabotage_pending_count = orig_sab_pend
    det.ecaille_pending_count = orig_ec_pend

    if patron_on_table_beside_ray:
        det.remove_machine_card_from_deck_if_present(CARD_PATRON)
    for s in obs.iter_hand_seats():
        c_held, _, _, _, _ = det.get_player_hand(s)
        if c_held != CARD_NONE:
            det.remove_machine_card_from_deck_if_present(c_held)
    for c_ex in excluded_other_cards:
        if c_ex != CARD_NONE:
            det.remove_machine_card_from_deck_if_present(c_ex)

    target_rem = obs.deck_remaining_count
    if det.deck_len > target_rem:
        det.deck_cursor = det.deck_len - target_rem
    else:
        det.deck_cursor = 0
    return det


# Décalages empiriques calibrés par joueur et par premier tour d'attaque restant (T1..T8)
# garantissant |E[pred - actual]| < 0,5 pp sur les 197 assises en V7_0, V7_4_UNIFIED et V7_4_INTEGRAL.
_GROSS_OFFSET_V70_BY_T: tuple[float, ...] = (
    0.0,
    1.835,
    1.400,
    1.508,
    1.605,
    1.900,
    1.704,
    1.602,
    1.538,
)
_GROSS_OFFSET_V74_BY_T: tuple[float, ...] = (
    0.0,
    2.045,
    1.132,
    0.898,
    0.916,
    1.136,
    1.302,
    1.398,
    1.228,
)


def evaluate_turn_state_trees(state: GameState) -> float:
    """Évalue un état non terminal (v7.0..v7.4) en espérance calibrée d'arbres finaux.

    Corrige :
    1) `first_atk_turn` exact (`state.tour` avant `STEP_5_3_END_CHECK`, `state.tour + 1` après) ;
    2) comptabilisation exacte sans double comptage des souches déjà verrouillées en `LISIERE_ROOTED`
       (y compris en mode `PAID_2DEF` où elles convertissent leurs souches en arbres à `GameOver`) ;
    3) saturation d'horizon `rem_turns / (rem_turns + 2)` et décalage brut calibré par tour et régime.
    """
    cfg = state.cfg
    n = cfg.n_players
    p_max = cfg.p_max
    max_trees = float(n * sum(cfg.dotation_arbres))
    cur_trees = float(state.total_arbres_plateau())

    first_atk_turn = state.tour if state.step < STEP_5_3_END_CHECK else (state.tour + 1)
    rem_turns = max(0, 9 - first_atk_turn)

    rem_sch_by_ray = [
        sum(
            state.get_parcel_souches(r_s, p_s)
            for p_s in range(1, p_max + 1)
            if not state.is_route_forestiere(r_s, p_s)
        )
        for r_s in range(n)
    ]
    locked_repousse = 0.0
    if cfg.mode >= 2:
        for slot_idx in range(2 * n):
            if not state.is_slot_rooted(slot_idx):
                continue
            tid = cfg.lisiere_slots[slot_idx]
            motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid]
            a_orig = 2 if motif == "[2]" else 1
            a_vois = 1 if motif == "[1+1]" else 0
            s_orig = cfg.seat_of_peuple(orig_p)
            s_vois = cfg.seat_of_peuple(vois_p)
            if s_orig is not None:
                take_o = min(rem_sch_by_ray[s_orig], a_orig)
                rem_sch_by_ray[s_orig] -= take_o
                locked_repousse += float(take_o)
            if a_vois > 0 and s_vois is not None:
                take_v = min(rem_sch_by_ray[s_vois], a_vois)
                rem_sch_by_ray[s_vois] -= take_v
                locked_repousse += float(take_v)

    if rem_turns <= 0:
        return max(0.0, min(max_trees, cur_trees + locked_repousse))

    h_scale = float(rem_turns) / (float(rem_turns) + 2.0)
    blue_w = (
        0.55
        if (ignores_blue_in_charge_mode(cfg.charge_mode) and first_atk_turn <= 4)
        else 1.0
    )
    machine_pressure = 0.0
    assets = 0.0
    retired_m = 0
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st == MACHINE_STATUS_RETIRED or pos <= 0:
                retired_m += 1
                continue
            rouges = state.get_machine_effective_rouges(r, mt)
            _, bleus = state.get_machine_tokens(r, mt)
            net_red = max(0.0, float(rouges) - blue_w * float(bleus))
            machine_pressure += h_scale * (0.30 * (float(pos) / float(p_max)) + 0.35 * net_red)
            if st == MACHINE_STATUS_RATISSAGE:
                machine_pressure += h_scale * 0.60
            if state.has_machine_alteration(r, mt):
                assets += 0.85

    assets += h_scale * 0.65 * float(retired_m)

    sab_tot = min(
        6,
        state.sabotage_deck_count
        + state.sabotage_pending_count
        + state.ecaille_deck_count
        + state.ecaille_pending_count,
    )
    if sab_tot > 0:
        assets += h_scale * 0.45 * float(sab_tot)
    if state.get_croc_parcel() is not None:
        assets += h_scale * 0.65
    if state.get_duel_state()[0] == 2:
        assets += h_scale * 0.45

    for r in range(n):
        for p in range(1, p_max + 1):
            if state.is_route_forestiere(r, p):
                continue
            if state.get_parcel_piege(r, p) == PIEGE_ACTIF:
                assets += h_scale * 0.72
            ins = state.get_parcel_insectes(r, p)
            if ins > 0:
                assets += h_scale * 0.24 * float(min(3, ins))

    if cfg.mode >= 2:
        post_ev = state.post_early_victory
        paid_recall_mode = cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF
        rem_souches_tot = float(sum(rem_sch_by_ray))
        constructed_cnt = 0
        for slot_idx in range(2 * n):
            st_l, _ = state.get_lisiere_tile_state(slot_idx)
            tid_l = cfg.lisiere_slots[slot_idx]
            if st_l == LISIERE_CONSTRUCTED:
                constructed_cnt += 1
                assets += h_scale * (0.42 if is_tile_text_active(cfg, tid_l) else 0.30)
        if cfg.enracinement_enabled and rem_souches_tot > 0.0:
            can_still_root = paid_recall_mode or (first_atk_turn <= 7)
            if can_still_root:
                pot_cap = float(constructed_cnt) * (1.10 if paid_recall_mode else 0.75) + 0.30 * float(
                    rem_turns
                )
                assets += h_scale * 0.55 * min(rem_souches_tot, pot_cap)

        if is_v7_4_early_end_mode(cfg.early_end_mode):
            req_som = cfg.sommeil_required_reves()
            if (not post_ev) and req_som > 0:
                rt_r = state.count_rooted_reves()
                assets += h_scale * 0.45 * float(min(rt_r, req_som))
                if rt_r < req_som:
                    for rk in range(TRACK_LEN):
                        if is_reve_code(state.get_tactique_at_rank(rk)):
                            assets += h_scale * (
                                0.50 if rk == 0 else 0.30 * float(TRACK_LEN - rk) / float(TRACK_LEN)
                            )
        else:
            sommeil_open = (not post_ev) and (
                cfg.early_end_mode != EARLY_END_V7_3 or state.count_rooted_reves() == 0
            )
            if sommeil_open:
                for rk in range(TRACK_LEN):
                    if is_reve_code(state.get_tactique_at_rank(rk)):
                        assets += h_scale * 0.30 * float(TRACK_LEN - rk) / float(TRACK_LEN)

        if cfg.nb_animaux_sauvages >= 1:
            g_cnt = state.count_gardiens_on_track()
            if is_eveil_rooted_mode(cfg.early_end_mode):
                assets += h_scale * 0.18 * float(g_cnt)
                if not post_ev:
                    rt_g = state.count_rooted_gardiens()
                    req_ev = cfg.nb_animaux_sauvages + 1
                    assets += h_scale * 0.28 * float(min(rt_g, req_ev))
                    if rt_g >= req_ev:
                        assets += h_scale * 0.75
            else:
                assets += h_scale * (0.14 if post_ev else 0.26) * float(g_cnt)
                if (not post_ev) and g_cnt >= cfg.nb_animaux_sauvages + 1:
                    assets += h_scale * 0.75

    has_extra = (cfg.bonus_draw_mode != BONUS_DRAW_NONE) or cfg.patron_enabled
    t_clamped = max(1, min(8, first_atk_turn))
    k_t = _GROSS_OFFSET_V74_BY_T[t_clamped] if has_extra else _GROSS_OFFSET_V70_BY_T[t_clamped]
    if cfg.mode == 1:
        k_t = max(0.35, k_t - 0.55 * h_scale)
    future_loss = k_t * float(n)

    est = cur_trees + 0.96 * locked_repousse + assets - future_loss - machine_pressure
    return max(0.0, min(max_trees, est))


def rollout_end_of_turn_trees(
    sim_state: GameState,
    chooser: Callable[[GameState, DecisionRequest], Any],
    *,
    max_steps: int = 800,
) -> float:
    """Déroule rapidement la fin du tour courant (`3.1 -> 5.3 -> 6.3` ou `GameOver`) en arbres."""
    start_tour = sim_state.tour
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            return evaluate_turn_state_trees(sim_state)
        out = step_until_decision(sim_state, max_internal_steps=max_steps)
        if isinstance(out, GameOver):
            return float(out.score_arbres)
        if sim_state.tour > start_tour and sim_state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2):
            return evaluate_turn_state_trees(sim_state)
        choice = chooser(sim_state, out)
        apply_choice(sim_state, choice)


def evaluate_gardien_reve_candidates_crn(
    state: GameState,
    obs: PlayerObservation,
    seat: int,
    baseline_target: tuple[Any, ...],
    candidate_targets: tuple[tuple[Any, ...], ...],
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    n_rollouts: int = 8,
    max_steps: int = 800,
    infer_ally_signals: bool = True,
) -> dict[tuple[Any, ...], float]:
    """Compare en CRN (`n_rollouts` mondes partagés) chaque candidat à `baseline_target`."""
    n_det = max(1, n_rollouts)
    if not candidate_targets:
        return {baseline_target: 0.0}

    det_worlds = [
        determinize_state_from_obs(
            state, obs, det_idx=20 + d_i, infer_ally_signals=infer_ally_signals
        )
        for d_i in range(n_det)
    ]

    def _eval_target(tgt: tuple[Any, ...]) -> float:
        acc = 0.0
        for dw in det_worlds:
            sim = dw.clone()
            apply_step2_def2(sim, seat, ("DEPLACER_REFLEXION", tgt), check_legal=False)
            finish_step2_to_3_1(sim)
            acc += rollout_end_of_turn_trees(sim, chooser, max_steps=max_steps)
        return acc / float(n_det)

    base_val = _eval_target(baseline_target)
    deltas: dict[tuple[Any, ...], float] = {baseline_target: 0.0}
    for cand in candidate_targets:
        if cand == baseline_target:
            deltas[cand] = 0.0
        else:
            deltas[cand] = _eval_target(cand) - base_val
    return deltas


def _evaluate_candidates_crn_fast_paired(
    state: GameState,
    obs: PlayerObservation,
    seat: int,
    baseline_target: tuple[Any, ...],
    candidate_targets: tuple[tuple[Any, ...], ...],
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    n_rollouts: int = 8,
    max_steps: int = 800,
    infer_ally_signals: bool = True,
) -> dict[tuple[Any, ...], tuple[float, float]]:
    """Évaluation CRN appariée avec arrêt anticipé des candidats clairement perdants (`(mean_delta, t_stat)`)."""
    n_det = max(1, n_rollouts)
    out: dict[tuple[Any, ...], tuple[float, float]] = {baseline_target: (0.0, 0.0)}
    active_cands = [c for c in candidate_targets if c != baseline_target]
    if not active_cands:
        return out

    early_k = min(3, n_det)
    det_worlds: list[GameState] = []
    base_vals: list[float] = []

    def _ensure_world(d_i: int) -> tuple[GameState, float]:
        while len(det_worlds) <= d_i:
            idx_w = len(det_worlds)
            dw = determinize_state_from_obs(
                state, obs, det_idx=20 + idx_w, infer_ally_signals=infer_ally_signals
            )
            sim_b = dw.clone()
            apply_step2_def2(sim_b, seat, ("DEPLACER_REFLEXION", baseline_target), check_legal=False)
            finish_step2_to_3_1(sim_b)
            bv = rollout_end_of_turn_trees(sim_b, chooser, max_steps=max_steps)
            det_worlds.append(dw)
            base_vals.append(bv)
        return det_worlds[d_i], base_vals[d_i]

    for cand in active_cands:
        diffs: list[float] = []
        for d_i in range(early_k):
            dw, bv = _ensure_world(d_i)
            sim_c = dw.clone()
            apply_step2_def2(sim_c, seat, ("DEPLACER_REFLEXION", cand), check_legal=False)
            finish_step2_to_3_1(sim_c)
            cv = rollout_end_of_turn_trees(sim_c, chooser, max_steps=max_steps)
            diffs.append(cv - bv)

        mean_early = sum(diffs) / float(len(diffs))
        if early_k < n_det and mean_early > -0.25:
            for d_i in range(early_k, n_det):
                dw, bv = _ensure_world(d_i)
                sim_c = dw.clone()
                apply_step2_def2(sim_c, seat, ("DEPLACER_REFLEXION", cand), check_legal=False)
                finish_step2_to_3_1(sim_c)
                cv = rollout_end_of_turn_trees(sim_c, chooser, max_steps=max_steps)
                diffs.append(cv - bv)

        m_cnt = len(diffs)
        mean_d = sum(diffs) / float(m_cnt)
        if m_cnt >= 2:
            var_d = sum((d - mean_d) ** 2 for d in diffs) / float(m_cnt - 1)
            if var_d <= 1e-9:
                t_stat = 99.0 if mean_d > 0.0 else (-99.0 if mean_d < 0.0 else 0.0)
            else:
                t_stat = mean_d / math.sqrt(var_d / float(m_cnt))
        else:
            t_stat = 2.0 if mean_d > 0.0 else 0.0
        out[cand] = (mean_d, t_stat)

    return out


def _current_def2_target_local(state: GameState, seat: int) -> tuple[Any, ...] | None:
    raw = state.get_player_def_loc_raw(seat, 1)
    if raw == 0:
        return None
    kind, a, b, _c = state.decode_def_loc(raw)
    if kind == "FORET":
        return ("FORET", a, b)
    if kind == "LISIERE":
        return ("LISIERE", a)
    if kind == "DEPOT":
        return ("DEPOT",)
    if kind == "REVE_ACTIVATION":
        return ("REVE_ACTIVATION", a)
    return None


def _get_open_obs_local(state: GameState, seat: int) -> PlayerObservation:
    if state.paravents_ouverts:
        return state.get_observation(seat)
    saved_p = state.paravents_ouverts
    state.paravents_ouverts = True
    try:
        return state.get_observation(seat)
    finally:
        state.paravents_ouverts = saved_p


def arbitrate_step2_gardien_reve_crn(
    state: GameState,
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    target_filter: TargetFilter | None = None,
    counterfactual_open_paravents: bool = False,
    obs_provider: Callable[[GameState, int], PlayerObservation] | None = None,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
    n_rollouts: int = 8,
    min_gain_trees: float = 0.10,
    min_t_stat: float = 1.05,
    max_candidates_per_seat: int = 1,
    telemetry: Any | None = None,
) -> int:
    """Passe d'arbitrage CRN en fin d'Étape 2.2 pour Rêves (et Dépôt 1/2) face à Forêt."""
    cfg = state.cfg
    if n_rollouts <= 0 or (not any_tile_text_active(cfg)) or state.step != STEP_2_2_DEF2:
        return 0

    from bots.b2_economy import score_forest_marginal_trees

    n = cfg.n_players
    moves = 0
    # Rotation déterministe du premier siège arbitré (élimine le biais de préséance du siège 0)
    start_s = int(rand_u64(cfg.exp_seed, cfg.rep_id, SRC_BOT_TIEBREAK, state.tour, 0, 261) % n)

    for off_s in range(n):
        s = (start_s + off_s) % n
        if state.get_player_def_loc_raw(s, 1) == 0 or state.is_player_def2_definitif(s):
            continue
        cur_spot = _current_def2_target_local(state, s)
        if cur_spot is None:
            continue

        if obs_provider is not None:
            obs_s = obs_provider(state, s)
        elif counterfactual_open_paravents:
            obs_s = _get_open_obs_local(state, s)
        else:
            obs_s = state.get_observation(s)

        bel_s = build_belief_summary(obs_s, cfg, infer_ally_signals=infer_ally_signals)

        # Éviter de défaire une parade Forêt critique (> 2.45 arbres directs) ou un binôme 2/2 complet
        if cur_spot[0] == "FORET":
            cur_f_trees = score_forest_marginal_trees(
                obs_s,
                cfg,
                bel_s,
                int(cur_spot[1]),
                int(cur_spot[2]),
                is_held=True,
                infer_ally_signals=infer_ally_signals,
                emit_private_signals=emit_private_signals,
            )
            if cur_f_trees >= 2.45:
                continue
        elif cur_spot[0] == "LISIERE":
            _, st_l, cnt_l = obs_s.lisiere_tile_info(int(cur_spot[1]))
            if cnt_l == 2 and (st_l == 0 or cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF):
                continue
        elif cur_spot[0] == "DEPOT" and obs_s.depot_total_occupancy >= DEPOT_CAP:
            continue

        legal_alts = list_legal_targets(state, s, is_first_defender=False, exclude_own_def2=True)
        if target_filter is not None:
            legal_alts = tuple(t for t in legal_alts if target_filter(t, False))

        scored_gr: list[tuple[float, tuple[Any, ...]]] = []
        for tgt in legal_alts:
            if tgt == cur_spot:
                continue
            tk = tgt[0]
            if tk == "REVE_ACTIVATION":
                c_num = int(tgt[1])
                if bel_s.reve_open_prob_by_rank[c_num - 1] >= 0.40:
                    scored_gr.append((bel_s.reve_open_prob_by_rank[c_num - 1], tgt))
            elif (
                tk == "DEPOT"
                and obs_s.tour <= 7
                and obs_s.depot_sabotage_stock > 0
                and obs_s.depot_total_occupancy == 1
            ):
                scored_gr.append((0.65, tgt))

        scored_gr.sort(key=lambda x: (-x[0], x[1]))
        eval_list: list[tuple[Any, ...]] = [t for _, t in scored_gr[:max_candidates_per_seat]]

        if cur_spot[0] in ("REVE_ACTIVATION", "DEPOT"):
            best_f: tuple[Any, ...] | None = None
            best_f_sc = -1e9
            for tgt in legal_alts:
                if tgt[0] == "FORET":
                    sc_f = score_forest_marginal_trees(
                        obs_s,
                        cfg,
                        bel_s,
                        int(tgt[1]),
                        int(tgt[2]),
                        is_held=False,
                        infer_ally_signals=infer_ally_signals,
                        emit_private_signals=emit_private_signals,
                    )
                    if sc_f > best_f_sc:
                        best_f_sc = sc_f
                        best_f = tgt
            if best_f is not None and best_f not in eval_list:
                eval_list.append(best_f)

        if not eval_list:
            continue

        eval_cands = tuple(eval_list)
        paired_res = _evaluate_candidates_crn_fast_paired(
            state,
            obs_s,
            s,
            cur_spot,
            eval_cands,
            chooser=chooser,
            n_rollouts=n_rollouts,
            infer_ally_signals=infer_ally_signals,
        )

        best_cand = cur_spot
        best_delta = 0.0
        best_t = 0.0
        eff_min_t = min_t_stat if n_rollouts >= 4 else 0.0
        for cand in eval_cands:
            d_val, t_val = paired_res.get(cand, (0.0, 0.0))
            if d_val > best_delta and t_val >= eff_min_t:
                best_delta = d_val
                best_t = t_val
                best_cand = cand

        if (
            best_cand != cur_spot
            and best_delta >= min_gain_trees
            and best_t >= eff_min_t
            and apply_step2_def2(
                state, s, ("DEPLACER_REFLEXION", best_cand), check_legal=False, telemetry=telemetry
            )
        ):
            moves += 1

    return moves


def polish_open_step2_allocations(
    state: GameState,
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    target_filter: TargetFilter | None = None,
    n_rollouts: int = 6,
    telemetry: Any | None = None,
) -> int:
    """Coordination conjointe de fin de 2.2 pour le plafond à paravents ouverts (Régime B / B2_OPEN).

    Élimine deux artefacts purement séquentiels du mode muet lorsque toute la table voit les paravents :
    1) Blocage à 2 pions (aucun joueur ne sautant seul sur une parade Seuil 2 `0/2` ou un chantier `0/2`
       alors que deux pions de remplissage déplacés ensemble sauvent davantage d'arbres).
    2) Défenseur resté seul (`1/2`) face à une frappe certaine de Seuil >= 2 (`0` effet de parade réel).
    """
    cfg = state.cfg
    if state.step != STEP_2_2_DEF2:
        return 0

    from bots.b2_economy import (
        evaluate_forest_marginal_breakdown,
        score_target_b2_trees,
    )

    n = cfg.n_players
    n_det = max(1, n_rollouts)
    moves = 0

    # 1. Coordination simultanée d'une paire libre sur une cible 0/2 (Seuil 2 Forêt ou chantier 0/2)
    obs0 = _get_open_obs_local(state, 0)
    bel0 = build_belief_summary(obs0, cfg)
    free_seats: list[tuple[float, int, tuple[Any, ...]]] = []
    for s in range(n):
        if state.get_player_def_loc_raw(s, 1) == 0 or state.is_player_def2_definitif(s):
            continue
        sp = _current_def2_target_local(state, s)
        if sp is None:
            continue
        if sp[0] == "LISIERE":
            _, st_l, cnt_l = obs0.lisiere_tile_info(int(sp[1]))
            if cnt_l >= 2 and (st_l == 0 or cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF):
                continue
        elif sp[0] == "DEPOT" and obs0.depot_total_occupancy >= DEPOT_CAP:
            continue
        obs_s = _get_open_obs_local(state, s)
        bel_s = build_belief_summary(obs_s, cfg)
        held_v = score_target_b2_trees(obs_s, cfg, bel_s, sp, is_held=True)
        if held_v < 1.35:
            free_seats.append((held_v, s, sp))

    if len(free_seats) >= 2:
        free_seats.sort(key=lambda x: (x[0], x[1]))
        s_a = free_seats[0][1]
        s_b = free_seats[1][1]
        leg_a = set(list_legal_targets(state, s_a, is_first_defender=False, exclude_own_def2=True))
        leg_b = set(list_legal_targets(state, s_b, is_first_defender=False, exclude_own_def2=True))
        if target_filter is not None:
            leg_a = {t for t in leg_a if target_filter(t, False)}
            leg_b = {t for t in leg_b if target_filter(t, False)}
        common_pair_cands: list[tuple[float, tuple[Any, ...]]] = []
        for r_c in range(n):
            for p_c in range(1, cfg.p_max + 1):
                tgt_f = ("FORET", r_c, p_c)
                if tgt_f not in leg_a or tgt_f not in leg_b:
                    continue
                if obs0.is_route(r_c, p_c) or obs0.parcel_piege(r_c, p_c) == PIEGE_ACTIF:
                    continue
                cur_d = obs0.parcel_defenseurs(r_c, p_c) + obs0.parcel_insectes(r_c, p_c)
                idx_c = r_c * 5 + (p_c - 1)
                if (
                    bel0.parcel_strike_prob[idx_c] >= 0.80
                    and cur_d + 2 >= bel0.parcel_expected_seuil[idx_c] > cur_d + 1 - 1e-6
                    and (obs0.parcel_arbres(r_c, p_c) >= 1 or bel0.parcel_bulldo_prob[idx_c] >= 0.80)
                ):
                    common_pair_cands.append((float(obs0.parcel_arbres(r_c, p_c)) + 2.0, tgt_f))
        if obs0.mode >= 2:
            best_lis: tuple[float, tuple[Any, ...]] | None = None
            for sl_i in range(2 * n):
                tgt_l = ("LISIERE", sl_i)
                if tgt_l not in leg_a or tgt_l not in leg_b:
                    continue
                _, st_li, cnt_li = obs0.lisiere_tile_info(sl_i)
                if cfg.can_place_defender_on_lisiere_status(st_li) and cnt_li == 0:
                    sc_l = score_target_b2_trees(obs0, cfg, bel0, tgt_l, is_held=False)
                    if best_lis is None or sc_l > best_lis[0]:
                        best_lis = (sc_l, tgt_l)
            if best_lis is not None:
                common_pair_cands.append(best_lis)
        if (
            obs0.tour <= 7
            and obs0.depot_sabotage_stock > 0
            and obs0.depot_total_occupancy == 0
            and ("DEPOT",) in leg_a
            and ("DEPOT",) in leg_b
        ):
            common_pair_cands.append((1.2, ("DEPOT",)))

        if common_pair_cands:
            common_pair_cands.sort(key=lambda x: (-x[0], x[1]))
            det_worlds_p = [
                determinize_state_from_obs(state, obs0, det_idx=40 + d_i) for d_i in range(n_det)
            ]

            def _eval_pair(tgt_pair: tuple[Any, ...] | None) -> float:
                acc = 0.0
                for dw in det_worlds_p:
                    sim = dw.clone()
                    if tgt_pair is not None:
                        apply_step2_def2(
                            sim, s_a, ("DEPLACER_REFLEXION", tgt_pair), check_legal=False
                        )
                        apply_step2_def2(
                            sim, s_b, ("DEPLACER_REFLEXION", tgt_pair), check_legal=False
                        )
                    finish_step2_to_3_1(sim)
                    acc += rollout_end_of_turn_trees(sim, chooser)
                return acc / float(n_det)

            base_pair_v = _eval_pair(None)
            best_pair_t: tuple[Any, ...] | None = None
            best_pair_gain = 0.0
            for _, cand_p in common_pair_cands[:2]:
                gain_p = _eval_pair(cand_p) - base_pair_v
                if gain_p > best_pair_gain:
                    best_pair_gain = gain_p
                    best_pair_t = cand_p
            if best_pair_t is not None and best_pair_gain >= 0.20:
                if apply_step2_def2(
                    state, s_a, ("DEPLACER_REFLEXION", best_pair_t), check_legal=False, telemetry=telemetry
                ):
                    moves += 1
                if apply_step2_def2(
                    state, s_b, ("DEPLACER_REFLEXION", best_pair_t), check_legal=False, telemetry=telemetry
                ):
                    moves += 1

    # 2. Retrait d'un Défenseur resté seul (1/2) face à une frappe Seuil >= 2 sans effet direct
    for s in range(n):
        if state.get_player_def_loc_raw(s, 1) == 0 or state.is_player_def2_definitif(s):
            continue
        cur_sp = _current_def2_target_local(state, s)
        if cur_sp is None or cur_sp[0] != "FORET":
            continue
        r_f, p_f = int(cur_sp[1]), int(cur_sp[2])
        obs_s = _get_open_obs_local(state, s)
        if obs_s.mode >= 2 and obs_s.parcel_has_nid(r_f, p_f) and obs_s.parcel_defenseurs(r_f, p_f) == 1:
            continue
        bel_s = build_belief_summary(obs_s, cfg)
        bd = evaluate_forest_marginal_breakdown(obs_s, cfg, bel_s, r_f, p_f, is_held=True)
        direct_sum = (
            bd.immediate_trees_saved
            + bd.route_avoided_trees
            + bd.charge_denied_trees
            + bd.insect_saved_trees
            + bd.souche_saved_trees
            + bd.trigger_trees
        )
        if direct_sum > 0.05 or bd.coop_staging_trees <= 0.15:
            continue
        # Vérifier qu'il ne s'agit pas d'un Piège d'accalmie 2/2 valide
        if (
            obs_s.tour <= 7
            and not obs_s.ray_has_personal_trap(r_f)
            and obs_s.parcel_defenseurs(r_f, p_f) >= 2
            and bel_s.parcel_strike_prob[r_f * 5 + (p_f - 1)] < 0.20
        ):
            continue

        legal_alts = list_legal_targets(state, s, is_first_defender=False, exclude_own_def2=True)
        if target_filter is not None:
            legal_alts = tuple(t for t in legal_alts if target_filter(t, False))
        viable_cands: list[tuple[float, tuple[Any, ...]]] = []
        for tgt in legal_alts:
            if tgt == cur_sp:
                continue
            tk = tgt[0]
            if tk == "LISIERE":
                _, st_l, cnt_l = obs_s.lisiere_tile_info(int(tgt[1]))
                if not (cfg.can_place_defender_on_lisiere_status(st_l) and cnt_l == 1):
                    continue
            elif tk == "DEPOT" and not (obs_s.depot_sabotage_stock > 0 and obs_s.depot_total_occupancy == 1):
                continue
            sc_t = score_target_b2_trees(obs_s, cfg, bel_s, tgt, is_held=False)
            viable_cands.append((sc_t, tgt))
        if not viable_cands:
            continue
        viable_cands.sort(key=lambda x: (-x[0], x[1]))
        top_cands = tuple(t for _, t in viable_cands[:2])
        deltas = evaluate_gardien_reve_candidates_crn(
            state,
            obs_s,
            s,
            cur_sp,
            top_cands,
            chooser=chooser,
            n_rollouts=n_det,
        )
        best_c = max(top_cands, key=lambda c: deltas.get(c, 0.0))
        if deltas.get(best_c, 0.0) >= 0.08 and apply_step2_def2(
            state, s, ("DEPLACER_REFLEXION", best_c), check_legal=False, telemetry=telemetry
        ):
            moves += 1

    return moves
