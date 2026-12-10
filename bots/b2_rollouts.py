"""Déroulements courts CRN (1 tour) pour Rêves/Lisières/Campement de B2 et déterminisation exacte (B2/B3) Cœur V8.0.

100 % stdlib PyPy 3.11 / CPython 3.12, zéro dépendance tierce, zéro accès `_buf`.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import Any

from bots.belief_and_ticks import (
    TargetFilter,
    build_belief_summary,
)
from engine.core_engine import (
    apply_choice,
    apply_step2_def2,
    apply_step2_revision,
    finish_step2_to_3_1,
    list_legal_targets,
    step_until_decision,
)
from engine.primitives import DecisionRequest, GameOver
from engine.rng import (
    SRC_DICE,
    SRC_MACHINE_SHUFFLE,
    rand_u64,
    roll_d6,
    shuffle_deterministic,
)
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    DUEL_NONE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    PIEGE_ACTIF,
    STEP_2_2_DEF2,
    STEP_6_2_BILAN,
    STEP_6_3_MENAGE,
    TRACK_LEN,
    GameState,
    PlayerObservation,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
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


def _normalize_step2_target(tgt: tuple[Any, ...]) -> tuple[Any, ...]:
    if tgt and tgt[0] == "REVE_ACTIVATION":
        return ("REVE", int(tgt[1]))
    return tgt


def determinize_state_from_obs(
    template_state: GameState,
    obs: PlayerObservation,
    det_idx: int = 0,
    *,
    excluded_other_cards: Sequence[int] = (),
    infer_ally_signals: bool = True,
) -> GameState:
    """Construit un monde déterminisé cohérent avec `obs` à conservation exacte des jetons V8.0.

    Garanties strictes :
    1. Isolation : deux états `s1`, `s2` produisant la même `PlayerObservation` engendrent des
       octets `raw_used_bytes()` strictement identiques (aucune lecture du sac ni des paravents alliés).
    2. Conservation `M11.1` : multi-ensemble exact `(Machines non écartées + Sabotages en circulation + Patron si T >= 2)`
       moins la Défausse du tour ouverte, les marqueurs posés sur la piste et les mains connues ;
       aucun allié ne reçoit jamais en main le jeton d'un rayon déjà rasé (il reste dans le sac).
    """
    cfg = template_state.cfg
    seat = obs.observer_seat
    n = obs.n_players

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
    is_v90 = cfg.is_v90
    if is_v90:
        det.reset_saboteur_paravent_to_sac()

    # 1. Reconstruire depuis `obs` seul le multi-ensemble exact des jetons non encore visibles sur la piste / Défausse
    disc = list(obs.turn_discard_cards)
    remaining_pool: list[int] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if obs.is_machine_token_boxed(r, mt):
                continue
            code = machine_card_code(r, mt)
            if obs.machine_marker_kind(r, mt) == 1:
                continue
            if code in disc:
                disc.remove(code)
                continue
            remaining_pool.append(code)

    patron_bag_only: list[int] = []
    if is_v90:
        for os_i in range(n):
            for od_i in (0, 1):
                if obs.player_def_loc_public(os_i, od_i)[0] == "SABOTAGE_SAC":
                    remaining_pool.append(saboteur_card_code(os_i, od_i))
        if obs.patron_figurine_ray is None and CARD_PATRON not in excluded_other_cards:
            patron_bag_only.append(CARD_PATRON)
    else:
        for _ in range(obs.sabotage_in_circulation):
            if CARD_SABOTAGE in disc:
                disc.remove(CARD_SABOTAGE)
            else:
                remaining_pool.append(CARD_SABOTAGE)

        if obs.patron_in_game:
            patron_on_track = any(
                obs.machine_marker_kind(r, mt) == 2
                for r in range(n)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            if not patron_on_track:
                if CARD_PATRON in disc:
                    disc.remove(CARD_PATRON)
                else:
                    remaining_pool.append(CARD_PATRON)

    for c_ex in excluded_other_cards:
        if c_ex in remaining_pool:
            remaining_pool.remove(c_ex)

    # 2. Soustraire toutes les mains connues dans `obs` et lister les sièges masqués
    unknown_seats: list[int] = []
    for s in range(n):
        h = obs.hand_of(s)
        if not h.has_card:
            det.set_player_hand(s, CARD_NONE, 0, 0)
            continue
        if h.card is None:
            det.set_player_hand(s, CARD_NONE, 0, 0)
            unknown_seats.append(s)
            continue
        det.set_player_hand(s, h.card, h.d1 or 0, h.d2 or 0)
        if is_v90 and is_saboteur_card(h.card):
            os_k, od_k = unpack_saboteur_card(h.card)
            det.set_saboteur_drawn_to_paravent(os_k, od_k)
        if h.card in remaining_pool:
            remaining_pool.remove(h.card)

    # 3. Séparer les éventuels jetons de rayons déjà rasés encore dans le sac (ne peuvent JAMAIS être en main joueur !)
    bag_only_razed: list[int] = []
    drawable_for_hands: list[int] = []
    for c_code in remaining_pool:
        if 1 <= c_code <= 12:
            r_c, _mt_c = unpack_machine_card(c_code)
            if obs.is_ray_razed(r_c):
                bag_only_razed.append(c_code)
                continue
        drawable_for_hands.append(c_code)

    # 4. Échantillonner sans remise les mains inconnues sous paravent fermé
    leftover_for_bag: list[int] = []
    if (not obs.paravents_ouverts) and unknown_seats and drawable_for_hands:
        if infer_ally_signals:
            own_l1 = obs.player_def1_lisiere_slot(seat)
            own_l2 = obs.player_def2_lisiere_slot(seat)
            ally_lis_sig = 0
            for s_idx in range(len(cfg.lisiere_slots)):
                _, st_l, cnt_l = obs.lisiere_tile_info(s_idx)
                own_on_l = (1 if own_l1 == s_idx else 0) + (1 if own_l2 == s_idx else 0)
                if cfg.can_place_defender_on_lisiere_status(st_l) and cnt_l == 1 and own_on_l == 0:
                    ally_lis_sig += 1
            own_on_dep = (1 if obs.player_def1_on_depot(seat) else 0) + (
                1 if obs.player_def2_on_depot(seat) else 0
            )
            ally_dep_sig = 1 if (obs.depot_total_occupancy == 1 and own_on_dep == 0) else 0
            sab_weight = 1.0 + 0.25 * min(3, ally_lis_sig + ally_dep_sig)
        else:
            sab_weight = 1.0

        seat_o = cfg.seat_of_peuple("O")
        vr = obs.vigie_ray
        keyed_pool: list[tuple[float, int, int]] = []
        for idx_p, c_code in enumerate(drawable_for_hands):
            if not infer_ally_signals:
                w = 1.0
            elif c_code == CARD_SABOTAGE:
                w = sab_weight
            elif is_saboteur_card(c_code):
                w = 1.15 if infer_ally_signals else 1.0
            elif c_code == CARD_PATRON:
                w = 1.0
            else:
                r_u, mt_u = unpack_machine_card(c_code)
                pos_u, _ = obs.machine_pos_status(r_u, mt_u)
                defs_near = obs.parcel_defenseurs(r_u, pos_u) if pos_u > 0 else 0
                nxt_p = obs.next_non_razed_towards_heart(r_u, pos_u) if pos_u > 0 else None
                if nxt_p is not None:
                    defs_near += obs.parcel_defenseurs(r_u, nxt_p)
                vigie_w = 0.45 if (vr == r_u and seat != seat_o and vr != seat_o) else 0.0
                w = 1.0 + 0.30 * min(2, defs_near) + vigie_w
            u_raw = rand_u64(det_seed, det_rep, _SRC_DETERMINIZE, obs.tour, idx_p, det_idx + 1)
            u_01 = (float(u_raw) + 1.0) / _U64_DIVISOR
            exp_key = -math.log(u_01) / max(1e-6, w)
            keyed_pool.append((exp_key, idx_p, c_code))

        keyed_pool.sort()
        is_act3 = obs.tour >= 6
        cursor_k = 0
        for s in unknown_seats:
            if cursor_k >= len(keyed_pool):
                det.set_player_hand(s, CARD_NONE, 0, 0)
                continue
            c_draw = keyed_pool[cursor_k][2]
            cursor_k += 1
            d1 = roll_d6(det_seed, det_rep, SRC_DICE, obs.tour, s, det_idx * 2)
            has_second_die = (
                bool(cfg.accessories_enabled and cfg.peuples[s] == "O")
                if is_v90
                else ((not is_act3) or (cfg.accessories_enabled and cfg.peuples[s] == "O"))
            )
            d2 = (
                roll_d6(det_seed, det_rep, SRC_DICE, obs.tour, s, det_idx * 2 + 1)
                if has_second_die
                else 0
            )
            det.set_player_hand(s, c_draw, d1, d2)
            if is_v90 and is_saboteur_card(c_draw):
                os_d, od_d = unpack_saboteur_card(c_draw)
                det.set_saboteur_drawn_to_paravent(os_d, od_d)

        for rem_idx in range(cursor_k, len(keyed_pool)):
            leftover_for_bag.append(keyed_pool[rem_idx][2])
    else:
        leftover_for_bag.extend(drawable_for_hands)

    # 5. Mélanger déterministement le sac restant depuis `det_seed`, `det_rep` (zéro dépendance à l'ordre secret réel !)
    bag_all = leftover_for_bag + bag_only_razed + patron_bag_only
    shuffled_bag = shuffle_deterministic(
        bag_all, det_seed, det_rep, SRC_MACHINE_SHUFFLE, obs.tour, det_idx + 17
    )
    det.set_bag_cards(shuffled_bag)
    return det


def evaluate_turn_state_trees(state: GameState) -> float:
    """Évalue l'espérance finale d'Arbres debout `[0, 11*N]` d'un état non terminal en V8."""
    cfg = state.cfg
    n = cfg.n_players
    p_max = cfg.p_max
    total_cap = float(n * cfg.init_trees_per_ray)

    standing_trees = float(state.total_arbres_plateau())

    # 1. Conversion attendue des Souches par les tuiles déjà physiquement en Repousse
    quotas = [0] * n
    for slot_idx, _tid, motif, _o, _v in state.list_rooted_tiles():
        edge_idx = slot_idx // 2
        r_l = edge_idx
        r_r = (edge_idx + 1) % n
        r_orig, r_vois = (r_l, r_r) if (slot_idx % 2 == 0) else (r_r, r_l)
        if motif == "[2]":
            quotas[r_orig] += 2
        elif motif == "[1+1]":
            quotas[r_orig] += 1
            quotas[r_vois] += 1
        else:
            quotas[r_orig] += 1

    repousse_trees = 0.0
    for r in range(n):
        repousse_trees += float(min(quotas[r], state.total_souches_rayon(r)))

    # 2. Actifs défensifs présents sur le plateau (Nids, Rêves, Gardiens, Pièges, Insectes, Altérations, Duel)
    rem_turns = max(0, cfg.max_turns - state.tour + (1 if state.step < STEP_6_2_BILAN else 0))
    if rem_turns == 0:
        return max(0.0, min(total_cap, standing_trees + repousse_trees))

    active_nids = sum(1 for m_num in range(1, 6) if state.get_nid_position(m_num) is not None)
    active_reves = sum(1 for c in range(1, TRACK_LEN + 1) if state.get_reve_num_at_col(c) > 0)
    active_gardiens = sum(
        1 for c in range(1, TRACK_LEN + 1) if state.get_gardien_at_case(c)[0] > 0
    )
    traps_board = sum(
        1
        for r in range(n)
        for p in range(1, p_max + 1)
        if not state.is_route_forestiere(r, p) and state.get_parcel_piege(r, p) == PIEGE_ACTIF
    )
    insects_board = state.count_total_insects_on_board()
    alterations_on_m = state.count_alterations_on_machines()
    has_duel = state.get_duel_state()[0] != DUEL_NONE
    sab_cycle_bonus = (0.50 * state.public_saboteurs_in_cycle_count()) if cfg.is_v90 else 0.0

    assets_bonus = (
        0.55 * traps_board
        + 0.30 * insects_board
        + (0.42 if cfg.is_v81_or_v90 else 0.60) * alterations_on_m
        + (0.35 if has_duel else 0.0)
        + sab_cycle_bonus
        + 0.45 * active_nids * min(3, rem_turns)
        + 0.50 * active_reves * min(3, rem_turns)
        + 0.30 * active_gardiens
    )

    # 3. Attrition résiduelle attendue des machines encore en jeu (plus forte si pos >= 4 et en Finale)
    expected_loss = 0.0
    fin_start_prev = 4 if cfg.is_v90 else 5
    act3_turns = max(0, min(rem_turns, cfg.max_turns - max(fin_start_prev, state.tour - 1)))
    act12_turns = max(0, rem_turns - act3_turns)
    per_machine_rate = (0.20 * act12_turns + 0.34 * act3_turns) / max(1.0, float(n) * 0.5)
    for r in range(n):
        dr = state.dernier_rempart_of_ray(r)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st == MACHINE_STATUS_RETIRED or pos <= 0:
                continue
            depth_mult = 1.45 if (dr is not None and pos == dr) else (1.18 if pos >= 4 else 0.85)
            expected_loss += per_machine_rate * depth_mult

    est = standing_trees + repousse_trees + assets_bonus - expected_loss
    return max(0.0, min(total_cap, est))


def rollout_end_of_turn_trees(
    sim_state: GameState,
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    max_steps: int = 400,
) -> float:
    """Déroule `sim_state` jusqu'au Bilan / Ménage de fin du tour courant et évalue `evaluate_turn_state_trees`."""
    start_tour = sim_state.tour
    was_post_early = sim_state.post_early_victory
    steps = 0
    while steps < max_steps:
        steps += 1
        out = step_until_decision(sim_state, max_internal_steps=max_steps)
        if isinstance(out, GameOver):
            return float(out.score_arbres)
        if (not was_post_early) and sim_state.post_early_victory:
            return float(sim_state.early_closure_arbres) + 0.15
        if sim_state.tour > start_tour or sim_state.step == STEP_6_3_MENAGE:
            return evaluate_turn_state_trees(sim_state)
        choice = chooser(sim_state, out)
        apply_choice(sim_state, choice)
    return evaluate_turn_state_trees(sim_state)


def evaluate_gardien_reve_candidates_crn(
    template_state: GameState,
    obs: PlayerObservation,
    seat: int,
    base_target: tuple[Any, ...],
    candidate_targets: Sequence[tuple[Any, ...]],
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    n_rollouts: int = 6,
) -> dict[tuple[Any, ...], float]:
    """Compare en variables aléatoires communes (CRN) `candidate_targets` contre `base_target` sur 1 tour."""
    norm_base = _normalize_step2_target(base_target)
    results: dict[tuple[Any, ...], float] = {}
    if not candidate_targets or n_rollouts <= 0:
        return {t: 0.0 for t in candidate_targets}

    # Pré-générer `n_rollouts` mondes déterminisés strictement isolés sur `obs`
    worlds = [
        determinize_state_from_obs(template_state, obs, det_idx=k) for k in range(n_rollouts)
    ]

    base_vals: list[float] = []
    for w in worlds:
        sim_b = w.clone()
        if sim_b.cfg.is_v90:
            apply_step2_def2(sim_b, seat, ("POSER_DEFINITIF", norm_base))
        else:
            apply_step2_revision(sim_b, seat, ("DEPLACER_DEFINITIF", norm_base))
        finish_step2_to_3_1(sim_b)
        base_vals.append(rollout_end_of_turn_trees(sim_b, chooser=chooser))

    for orig_cand in candidate_targets:
        norm_c = _normalize_step2_target(orig_cand)
        acc_diff = 0.0
        for idx_w, w in enumerate(worlds):
            sim_c = w.clone()
            if sim_c.cfg.is_v90:
                apply_step2_def2(sim_c, seat, ("POSER_DEFINITIF", norm_c))
            else:
                apply_step2_revision(sim_c, seat, ("DEPLACER_DEFINITIF", norm_c))
            finish_step2_to_3_1(sim_c)
            v_c = rollout_end_of_turn_trees(sim_c, chooser=chooser)
            acc_diff += v_c - base_vals[idx_w]
        results[orig_cand] = acc_diff / float(n_rollouts)

    return results


def arbitrate_step2_gardien_reve_crn(
    state: GameState,
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    target_filter: TargetFilter | None = None,
    n_rollouts: int = 4,
    telemetry: Any | None = None,
) -> int:
    """Arbitre par courts rollouts CRN isolés un basculement Forêt <-> Rêve/Lisière compétitif en fin de 2.2."""
    from bots.b2_economy import score_target_b2_trees

    if state.step != STEP_2_2_DEF2 or n_rollouts <= 0 or state.cfg.max_revision_passes <= 0:
        return 0
    cfg = state.cfg
    moves = 0
    for s in range(cfg.n_players):
        if state.get_player_def_loc_raw(s, 1) == 0 or state.is_player_def2_definitif(s):
            continue
        obs = state.get_observation(s)
        bel = build_belief_summary(obs, cfg)
        kind_cur, a_cur, b_cur = state.decode_def_loc(state.get_player_def_loc_raw(s, 1))
        cur_t: tuple[Any, ...] = (
            ("FORET", a_cur, b_cur)
            if kind_cur == "FORET"
            else (
                ("LISIERE", a_cur)
                if kind_cur == "LISIERE"
                else (("REVE", a_cur) if kind_cur == "REVE" else ("DEPOT",))
            )
        )
        cur_sc = score_target_b2_trees(obs, cfg, bel, cur_t, False, is_held_spot=True)
        legal = list_legal_targets(state, s, is_first_defender=False, exclude_own_def2=True)
        if target_filter is not None:
            legal = tuple(t for t in legal if target_filter(t, False))

        # Chercher au plus 2 candidats Rêve / Lisière complétée à moins de 0,45 arbre du choix courant
        cands: list[tuple[float, tuple[Any, ...]]] = []
        for t in legal:
            if t == cur_t or t[0] not in ("REVE", "LISIERE"):
                continue
            if t[0] == "LISIERE" and obs.lisiere_tile_info(int(t[1]))[2] != 1:
                continue
            sc_t = score_target_b2_trees(obs, cfg, bel, t, False)
            if abs(sc_t - cur_sc) <= 0.45:
                cands.append((sc_t, t))
        if not cands:
            continue
        cands.sort(reverse=True)
        top_cands = [t for _sc, t in cands[:2]]
        deltas = evaluate_gardien_reve_candidates_crn(
            state, obs, s, cur_t, top_cands, chooser=chooser, n_rollouts=n_rollouts
        )
        best_c, best_d = max(deltas.items(), key=lambda kv: kv[1])
        if best_d > 0.28:
            apply_step2_revision(state, s, ("DEPLACER_REFLEXION", best_c), telemetry=telemetry)
            moves += 1
    return moves


def polish_open_step2_allocations(
    state: GameState,
    *,
    chooser: Callable[[GameState, DecisionRequest], Any],
    telemetry: Any | None = None,
) -> int:
    """Polissage d'équipe à paravents ouverts (`B2_OPEN` / `OMNISCIENT`) en fin d'Étape 2.2."""
    if not state.paravents_ouverts or state.step != STEP_2_2_DEF2:
        return 0
    return arbitrate_step2_gardien_reve_crn(
        state, chooser=chooser, n_rollouts=3, telemetry=telemetry
    )
