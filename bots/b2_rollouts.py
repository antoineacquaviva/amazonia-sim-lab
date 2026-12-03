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
from engine.rng import SRC_DICE, rand_u64, roll_d6
from engine.state import (
    CARD_ECAILLE,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    DEPOT_CAP,
    EARLY_END_V7_3,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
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
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    VIGIE_KIND_RAY,
    GameState,
    PlayerObservation,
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
        if h.card in remaining_pool:
            remaining_pool.remove(h.card)

    # 3. Échantillonner sans remise les mains inconnues avec pondération par signaux publics alliés
    if (not obs.paravents_ouverts) and unknown_seats and remaining_pool:
        own_l1 = obs.player_def1_lisiere_slot(seat)
        own_l2 = obs.player_def2_lisiere_slot(seat)

        ally_lis_sig = 0
        if obs.mode >= 2:
            for s_idx in range(2 * n):
                _, st_l, cnt_l = obs.lisiere_tile_info(s_idx)
                own_on_l = (1 if own_l1 == s_idx else 0) + (1 if own_l2 == s_idx else 0)
                if cfg.can_place_defender_on_lisiere_status(st_l) and cnt_l == 1 and own_on_l == 0:
                    ally_lis_sig += 1

        own_on_dep = (1 if obs.player_def1_on_depot(seat) else 0) + (
            1 if obs.player_def2_on_depot(seat) else 0
        )
        ally_dep_sig = 1 if (obs.depot_total_occupancy == 1 and own_on_dep == 0) else 0
        sab_weight = 1.0 + 0.25 * min(3, ally_lis_sig + ally_dep_sig)

        v_act, v_kind, v_idx, _ = obs.vigie_signal
        seat_o = cfg.seat_of_peuple("O")

        keyed_pool: list[tuple[float, int, int]] = []
        for idx_p, c_code in enumerate(remaining_pool):
            if c_code in (CARD_SABOTAGE, CARD_ECAILLE):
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
    if not obs.paravents_ouverts and seat_o is not None and seat != seat_o:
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


def evaluate_turn_state_trees(state: GameState) -> float:
    """Évalue un état de fin de tour v7.0/v7.3 (non terminal) en espérance d'arbres finaux."""
    cfg = state.cfg
    n = cfg.n_players
    p_max = cfg.p_max
    cur_trees = float(state.total_arbres_plateau())
    rem_turns = max(0, 8 - state.tour)

    future_loss = 0.34 * float(n) * float(rem_turns)
    machine_pressure = 0.0
    assets = 0.0
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st == MACHINE_STATUS_RETIRED or pos <= 0:
                continue
            rouges = state.get_machine_effective_rouges(r, mt)
            _, bleus = state.get_machine_tokens(r, mt)
            net_red = max(0, rouges - bleus)
            machine_pressure += 0.25 * (pos / float(p_max)) + 0.30 * float(net_red)
            if st == MACHINE_STATUS_RATISSAGE:
                machine_pressure += 0.55
            if rem_turns > 0 and state.has_machine_alteration(r, mt):
                assets += 0.90

    sab_tot = min(
        6,
        state.sabotage_deck_count
        + state.sabotage_pending_count
        + state.ecaille_deck_count
        + state.ecaille_pending_count,
    )
    if sab_tot > 0 and rem_turns > 0:
        assets += 0.28 * float(min(4, rem_turns)) * float(sab_tot)
    if state.get_croc_parcel() is not None and rem_turns > 0:
        assets += 0.65
    if state.get_duel_state()[0] == 2 and rem_turns > 0:
        assets += 0.45

    for r in range(n):
        for p in range(1, p_max + 1):
            if state.is_route_forestiere(r, p):
                continue
            if state.get_parcel_piege(r, p) == PIEGE_ACTIF:
                assets += 0.70
            ins = state.get_parcel_insectes(r, p)
            if ins > 0:
                assets += 0.22 * float(min(3, ins))

    if cfg.mode >= 2:
        post_ev = state.post_early_victory
        paid_recall_mode = cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF
        for slot_idx in range(2 * n):
            st_l, _ = state.get_lisiere_tile_state(slot_idx)
            tid_l = cfg.lisiere_slots[slot_idx]
            if st_l == LISIERE_CONSTRUCTED:
                assets += 0.35 if is_tile_text_active(cfg, tid_l) else 0.22
            elif st_l == LISIERE_ROOTED:
                motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid_l]
                a_orig = 2 if motif == "[2]" else 1
                a_vois = 1 if motif == "[1+1]" else 0
                s_orig = cfg.seat_of_peuple(orig_p)
                s_vois = cfg.seat_of_peuple(vois_p)
                sch_o = (
                    sum(
                        state.get_parcel_souches(s_orig, p_s)
                        for p_s in range(1, p_max + 1)
                        if not state.is_route_forestiere(s_orig, p_s)
                    )
                    if s_orig is not None
                    else 0
                )
                sch_v = (
                    sum(
                        state.get_parcel_souches(s_vois, p_s)
                        for p_s in range(1, p_max + 1)
                        if not state.is_route_forestiere(s_vois, p_s)
                    )
                    if s_vois is not None
                    else 0
                )
                w_rt = 0.25 if paid_recall_mode else 0.90
                assets += w_rt * float(min(sch_o, a_orig) + min(sch_v, a_vois))
        if is_v7_4_early_end_mode(cfg.early_end_mode):
            req_som = cfg.sommeil_required_reves()
            if (not post_ev) and req_som > 0 and rem_turns > 0:
                rt_r = state.count_rooted_reves()
                assets += 0.55 * float(min(rt_r, req_som))
                if rt_r < req_som:
                    for rk in range(TRACK_LEN):
                        if is_reve_code(state.get_tactique_at_rank(rk)):
                            assets += (0.55 if rk == 0 else 0.35 * float(TRACK_LEN - rk) / float(TRACK_LEN))
        else:
            sommeil_open = (not post_ev) and (
                cfg.early_end_mode != EARLY_END_V7_3 or state.count_rooted_reves() == 0
            )
            if sommeil_open:
                for rk in range(TRACK_LEN):
                    if is_reve_code(state.get_tactique_at_rank(rk)):
                        assets += 0.35 * float(TRACK_LEN - rk) / float(TRACK_LEN)
        if cfg.nb_animaux_sauvages >= 1:
            g_cnt = state.count_gardiens_on_track()
            if is_eveil_rooted_mode(cfg.early_end_mode):
                assets += 0.16 * float(g_cnt)
                if not post_ev and rem_turns > 0:
                    rt_g = state.count_rooted_gardiens()
                    req_ev = cfg.nb_animaux_sauvages + 1
                    assets += 0.28 * float(min(rt_g, req_ev))
                    if rt_g >= req_ev:
                        assets += 0.85
            else:
                assets += (0.12 if post_ev else 0.28) * float(g_cnt)
                if (not post_ev) and g_cnt >= cfg.nb_animaux_sauvages + 1 and rem_turns > 0:
                    assets += 0.85

    return cur_trees + assets - future_loss - machine_pressure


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
) -> dict[tuple[Any, ...], float]:
    """Compare en CRN (`n_rollouts` mondes partagés) chaque candidat à `baseline_target`."""
    n_det = max(1, n_rollouts)
    if not candidate_targets:
        return {baseline_target: 0.0}

    det_worlds = [
        determinize_state_from_obs(state, obs, det_idx=20 + d_i) for d_i in range(n_det)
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


def arbitrate_step2_gardien_reve_crn(
    state: GameState,
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    target_filter: TargetFilter | None = None,
    counterfactual_open_paravents: bool = False,
    n_rollouts: int = 8,
    min_gain_trees: float = 0.10,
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

    for s in range(n):
        if state.get_player_def_loc_raw(s, 1) == 0 or state.is_player_def2_definitif(s):
            continue
        cur_spot = _current_def2_target_local(state, s)
        if cur_spot is None:
            continue

        if counterfactual_open_paravents and not state.paravents_ouverts:
            saved_p = state.paravents_ouverts
            state.paravents_ouverts = True
            try:
                obs_s = state.get_observation(s)
            finally:
                state.paravents_ouverts = saved_p
        else:
            obs_s = state.get_observation(s)

        bel_s = build_belief_summary(obs_s, cfg)

        # Éviter de défaire une parade Forêt critique (> 2.45 arbres directs) ou un binôme 2/2 complet
        if cur_spot[0] == "FORET":
            cur_f_trees = score_forest_marginal_trees(
                obs_s, cfg, bel_s, int(cur_spot[1]), int(cur_spot[2]), is_held=True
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
                        obs_s, cfg, bel_s, int(tgt[1]), int(tgt[2]), is_held=False
                    )
                    if sc_f > best_f_sc:
                        best_f_sc = sc_f
                        best_f = tgt
            if best_f is not None and best_f not in eval_list:
                eval_list.append(best_f)

        if not eval_list:
            continue

        eval_cands = tuple(eval_list)
        deltas = evaluate_gardien_reve_candidates_crn(
            state,
            obs_s,
            s,
            cur_spot,
            eval_cands,
            chooser=chooser,
            n_rollouts=n_rollouts,
        )

        best_cand = cur_spot
        best_delta = 0.0
        for cand in eval_cands:
            d_val = deltas.get(cand, 0.0)
            if d_val > best_delta:
                best_delta = d_val
                best_cand = cand

        if (
            best_cand != cur_spot
            and best_delta >= min_gain_trees
            and apply_step2_def2(
                state, s, ("DEPLACER_REFLEXION", best_cand), check_legal=False, telemetry=telemetry
            )
        ):
            moves += 1

    return moves
