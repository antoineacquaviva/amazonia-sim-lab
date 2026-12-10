"""Interrupteurs chirurgicaux de B2, postures B_Course/B_Prepa, passager B0 mixte et scanner de dilemmes — Cœur V8.0.

Implémente les ablations causales exigées par le Référentiel d'Évaluation V8 (C1–C6) :
- `TEMOIN`          : B2 complet (bit-à-bit identique à `play_game_b2`) ;
- `AVEUGLE`         : masque le propre paravent du décideur aux Étapes 1.3 et 2 (`M1.1`) ;
- `SOURD`           : coupe l'émission et l'inférence des signaux de paravent / Vigie (`D1.1`) ;
- `OMNISCIENT`      : plafond d'équipe à paravents ouverts (`D1.1`, `D1.2`) ;
- `FIGE`            : verrouille immédiatement `Def2` sans passe de révision (`M1.2`) ;
- `SILO`            : interdit l'entraide hors propre rayon et le co-bâtissage `1+1` (`M2.1`) ;
- `COURSE`          : posture `B_Course` (course aux victoires anticipées Sommeil / Éveil) ;
- `PREPA`           : posture `B_Prepa` (thésaurisation pure sans parer) ;
- `SANS_RAPPEL`     : interdit toute Inhalation volontaire et tout Enracinement à l'Accalmie ;
- `RAPPEL_IMMEDIAT` : force l'Inhalation et l'Enracinement prioritaires dès qu'offerts ;
- `MYOPE_SOUCHES`   : annule la valorisation défensive des Souches ;
- `ORDRE_FIXE`      : résout les égalités d'ordre (`3.1`, `4.3a`) en ordre fixe naïf ;
- `play_mixed_seat_passenger_b0` : remplace un unique siège `P` par `B0` face à `N-1` alliés `B2` (`M4.1`) ;
- `scan_game_counterfactual_dilemmas` : mesure l'écart contrefactuel local en arbres (`M6.1`, `M6.2`, `M4.2`).

100 % stdlib PyPy 3.11 / CPython 3.12, zéro dépendance tierce, zéro accès `_buf`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

from bots.b2_economy import DEFAULT_B2_WEIGHTS, B2Weights
from bots.b2_rollouts import (
    determinize_state_from_obs,
    evaluate_turn_state_trees,
    rollout_end_of_turn_trees,
)
from bots.belief_and_ticks import (
    TargetFilter,
    _apply_step2_tick_accessories,
    build_belief_summary,
    compute_private_urgency,
    make_blind_observation,
    order_seats_by_tick_and_urgency,
    resolve_step2_2_from_state,
    resolve_step2_full_with_ticks,
    select_best_vigie_target,
    select_humain_chaman_2_1,
)
from bots.bot_b0 import BotB0
from bots.heuristic_engine import (
    BotB2,
    choose_b2,
    make_b2_scorer,
    play_game_b2,
    play_game_b2_open,
    play_game_b_course,
    play_game_b_prepa,
    score_decision_options_centitrees,
    score_target_b2,
)
from engine.core_engine import (
    DEC_ACCALMIE_6_1,
    DEC_CHOIX_GARDIEN_DECLENCHEUR,
    DEC_ECLOSION_NID_4_3A,
    DEC_ENVOUTEMENT_4_4,
    DEC_HARCELEMENT_4_3B,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_CHOIX_DE_4_1,
    DEC_OISEAU_VIGIE_1_3,
    DEC_OISEAU_VIGIE_RAYON_RASE,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_ORDRE_NID_4_3A,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REVE_INHALATION_4_4,
    DEC_SABOTAGE_CIBLE_4_2,
    advance_step2_to_2_2,
    apply_choice,
    apply_mammifere_duel_choice,
    apply_step2_def1,
    apply_step2_def2,
    apply_step2_revision,
    finish_step2_to_3_1,
    list_duel_options_for_m,
    list_legal_targets,
    step_until_decision,
)
from engine.primitives import DecisionRequest, GameOver
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CHAMAN_CHANT,
    CHAMAN_NONE,
    CHAMAN_TAMBOUR,
    STEP_1_4_VIGIE,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_4_1_ENGAGEMENT,
    GameConfig,
    GameState,
)

__all__ = (
    "ACTION_PROFILE_CATS",
    "ALPHA_GRID",
    "SURGICAL_SWITCH_NAMES",
    "DecisionDilemmaScanResult",
    "make_alpha_weights",
    "play_game_surgical",
    "play_mixed_seat_passenger_b0",
    "scan_game_counterfactual_dilemmas",
)

SURGICAL_SWITCH_NAMES: tuple[str, ...] = (
    "TEMOIN",
    "AVEUGLE",
    "SOURD",
    "OMNISCIENT",
    "FIGE",
    "SILO",
    "COURSE",
    "PREPA",
    "SANS_RAPPEL",
    "RAPPEL_IMMEDIAT",
    "MYOPE_SOUCHES",
    "ORDRE_FIXE",
)

ALPHA_GRID: tuple[float, ...] = (0.0, 0.25, 0.50, 0.75, 1.0)

ACTION_PROFILE_CATS: tuple[str, ...] = (
    "FORET_PROPRE",
    "FORET_ALLIEE",
    "LISIERE_CONSTR",
    "LISIERE_RAPPEL",
    "DEPOT_CAMP",
    "REVE_DEFENSE",
    "SABOTAGE_CIBLE",
    "NID_ESSAIM",
    "ACCESSOIRE_PEUPLE",
)


def make_alpha_weights(alpha: float, base: B2Weights = DEFAULT_B2_WEIGHTS) -> B2Weights:
    """Construit la pondération `B2Weights` le long de l'axe `alpha in [0, 1]` (`0.50` == `base`)."""
    a = max(0.0, min(1.0, float(alpha)))
    if abs(a - 0.50) <= 1e-9:
        return base
    inv_mult = 2.0 * a
    par_mult = max(0.15, 2.0 * (1.0 - a))
    return replace(
        base,
        forest_parade_mult=base.forest_parade_mult * par_mult,
        forest_base_trees=base.forest_base_trees * par_mult,
        route_penalty_trees=base.route_penalty_trees * par_mult,
        coupe_rase_extra_trees=base.coupe_rase_extra_trees * par_mult,
        lisiere_complete_base=base.lisiere_complete_base * inv_mult,
        lisiere_open_covered_base=base.lisiere_open_covered_base * inv_mult,
        lisiere_open_default_base=base.lisiere_open_default_base * inv_mult,
        depot_complete_base=base.depot_complete_base * inv_mult,
        depot_open_covered_base=base.depot_open_covered_base * inv_mult,
        depot_open_default_base=base.depot_open_default_base * inv_mult,
        reve_base_trees=base.reve_base_trees * inv_mult,
        early_victory_drive=base.early_victory_drive * max(0.25, inv_mult),
    )


def _resolve_step2_silo_strict(
    state: GameState,
    *,
    scorer: Any,
    telemetry: Any | None = None,
) -> None:
    """Résout l'Étape 2 en mode `SILO` strict : zéro entraide hors propre rayon ni co-bâtissage `1+1`."""
    cfg = state.cfg
    n = cfg.n_players
    state._continuation.clear()

    def _allowed_silo_target(seat_s: int, tgt: tuple[Any, ...]) -> bool:
        tk = str(tgt[0])
        if tk == "PASSER_IMPASSE":
            return True
        if tk == "FORET":
            return int(tgt[1]) == seat_s
        if tk == "LISIERE":
            sl = int(tgt[1])
            _stl, cnt_l = state.get_lisiere_tile_state(sl)
            if cnt_l == 0:
                return True
            own_l0 = state.get_player_def_loc_raw(seat_s, 0)
            if own_l0 != 0:
                kd0, ad0, _ = state.decode_def_loc(own_l0)
                if kd0 == "LISIERE" and int(ad0) == sl:
                    return True
            return False
        if tk == "DEPOT":
            occ_d = state.get_depot_total_occupancy()
            if occ_d == 0:
                return True
            own_l0 = state.get_player_def_loc_raw(seat_s, 0)
            return own_l0 != 0 and state.decode_def_loc(own_l0)[0] == "DEPOT"
        return tk in ("REVE", "REVE_ACTIVATION")

    def _pick_silo(seat_s: int, cands: tuple[Any, ...], *, is_first: bool, salt: int) -> Any:
        obs_s = state.get_observation(seat_s)
        bel_s = build_belief_summary(obs_s, cfg, infer_ally_signals=False)
        best_t = cands[0]
        best_v = -1e12
        best_tb = -1
        for idx_c, cand in enumerate(cands):
            v = float(scorer(obs_s, cfg, bel_s, cand, is_first))
            tb = int(
                rand_u64(
                    cfg.exp_seed, cfg.rep_id, SRC_BOT_TIEBREAK, state.tour, seat_s, salt * 64 + idx_c
                )
                & 0xFFFFFFFF
            )
            if v > best_v or (v == best_v and tb > best_tb):
                best_v = v
                best_tb = tb
                best_t = cand
        return best_t

    if state.step == STEP_2_1_DEF1:
        items_21 = [
            (
                s,
                *compute_private_urgency(
                    make_blind_observation(state, s),
                    cfg,
                    build_belief_summary(make_blind_observation(state, s), cfg, infer_ally_signals=False),
                    is_first_defender=True,
                ),
            )
            for s in range(n)
            if state.next_hand_defender_idx(s) is not None
        ]
        for s in order_seats_by_tick_and_urgency(items_21, cfg, state.tour, 311):
            leg_1 = list_legal_targets(state, s, is_first_defender=True)
            silo_1 = tuple(t for t in leg_1 if _allowed_silo_target(s, t))
            eff_1 = silo_1 if silo_1 else leg_1
            if not eff_1:
                if telemetry is not None:
                    telemetry.record_player_decision(state, s)
                apply_step2_def1(state, s, ("PASSER_IMPASSE",), telemetry=telemetry)
                continue
            ch_1 = _pick_silo(s, eff_1, is_first=True, salt=311)
            if (
                not cfg.is_v81_or_v90
                and cfg.accessories_enabled
                and cfg.peuples[s] == "H"
                and state.get_humain_chaman_archetype(0) == CHAMAN_NONE
            ):
                obs_h = state.get_observation(s)
                ch0 = select_humain_chaman_2_1(obs_h, cfg, ch_1)
                state.set_humain_chaman_archetype(0, ch0)
                state.set_humain_chaman_archetype(
                    1, CHAMAN_CHANT if ch0 == CHAMAN_TAMBOUR else CHAMAN_TAMBOUR
                )
                if telemetry is not None:
                    telemetry.record_player_decision(state, s)
            if telemetry is not None:
                telemetry.record_player_decision(state, s)
            apply_step2_def1(state, s, ch_1, telemetry=telemetry)
            if cfg.accessories_enabled and cfg.peuples[s] == "M" and ch_1[0] == "FORET":
                obs_m = state.get_observation(s)
                bel_m = build_belief_summary(obs_m, cfg, infer_ally_signals=False)
                _apply_step2_tick_accessories(
                    state, s, ch_1, obs_m, bel_m, emit_private_signals=False, telemetry=telemetry
                )
        advance_step2_to_2_2(state)

    if state.step == STEP_2_2_DEF2:
        pose_act = "POSER_DEFINITIF" if cfg.max_revision_passes <= 0 else "POSER_REFLEXION"
        items_22 = [
            (
                s,
                *compute_private_urgency(
                    make_blind_observation(state, s),
                    cfg,
                    build_belief_summary(make_blind_observation(state, s), cfg, infer_ally_signals=False),
                    is_first_defender=False,
                ),
            )
            for s in range(n)
            if state.next_hand_defender_idx(s) is not None
        ]
        for s in order_seats_by_tick_and_urgency(items_22, cfg, state.tour, 321):
            leg_2 = list_legal_targets(state, s, is_first_defender=False)
            silo_2 = tuple(t for t in leg_2 if _allowed_silo_target(s, t))
            eff_2 = silo_2 if silo_2 else leg_2
            if telemetry is not None:
                telemetry.record_player_decision(state, s)
            if not eff_2:
                apply_step2_def2(state, s, ("PASSER_IMPASSE",), telemetry=telemetry)
                if not cfg.is_v90:
                    state.set_player_def2_definitif(s, True)
                continue
            ch_2 = _pick_silo(s, eff_2, is_first=False, salt=321)
            apply_step2_def2(state, s, (pose_act, ch_2), telemetry=telemetry)
            if not cfg.is_v90:
                state.set_player_def2_definitif(s, True)
        finish_step2_to_3_1(state, telemetry=telemetry)


def play_game_surgical(
    state: GameState,
    switch: str = "TEMOIN",
    *,
    alpha: float | None = None,
    gardien_reve_rollouts: int = 2,
    telemetry: Any | None = None,
    max_steps: int = 2000,
) -> GameOver:
    """Exécute une partie complète sous un interrupteur chirurgical V8."""
    sw = switch.strip().upper()
    if sw not in SURGICAL_SWITCH_NAMES:
        raise ValueError(
            f"Interrupteur chirurgical inconnu : {switch!r} (attendus : {SURGICAL_SWITCH_NAMES})"
        )

    if sw == "TEMOIN" and alpha is None:
        return play_game_b2(
            state,
            gardien_reve_rollouts=gardien_reve_rollouts,
            telemetry=telemetry,
            max_steps=max_steps,
        )
    if sw == "OMNISCIENT" and alpha is None:
        return play_game_b2_open(
            state,
            gardien_reve_rollouts=gardien_reve_rollouts,
            telemetry=telemetry,
            max_steps=max_steps,
        )
    if sw == "COURSE" and alpha is None:
        return play_game_b_course(state, telemetry=telemetry, max_steps=max_steps)
    if sw == "PREPA" and alpha is None:
        return play_game_b_prepa(state, telemetry=telemetry, max_steps=max_steps)

    weights = DEFAULT_B2_WEIGHTS
    if alpha is not None:
        weights = make_alpha_weights(alpha, weights)
    if sw == "RAPPEL_IMMEDIAT":
        weights = replace(weights, early_victory_drive=2.8)
    elif sw == "MYOPE_SOUCHES":
        weights = replace(weights, souche_saved_trees=0.0, res_souche_w=0.0)

    infer_sig = sw not in ("SOURD", "SILO")
    emit_sig = sw not in ("SOURD", "SILO")
    retreat_orph = sw != "SILO"
    scorer = (
        score_target_b2
        if (weights is DEFAULT_B2_WEIGHTS and retreat_orph)
        else make_b2_scorer(weights=weights, retreat_orphans=retreat_orph)
    )

    def _target_filter(tgt: tuple[Any, ...], _is_first: bool) -> bool:
        tk = str(tgt[0])
        if tk == "PASSER_IMPASSE":
            return True
        if alpha is not None and alpha <= 1e-9:
            return tk == "FORET"
        return True

    use_filter: TargetFilter | None = (
        _target_filter if (alpha is not None and alpha <= 1e-9) else None
    )
    obs_prov = make_blind_observation if sw == "AVEUGLE" else None
    urg_prov = make_blind_observation if sw in ("AVEUGLE", "SOURD") else None
    eff_k_max = 0 if sw == "FIGE" else 2

    def _chooser(st_now: GameState, dec_now: DecisionRequest) -> Any:
        opts = dec_now.options
        if len(opts) == 1:
            return opts[0]
        dt = dec_now.decision_type
        if sw == "ORDRE_FIXE" and dt in (DEC_ORDRE_CONSTRUCTION_3_1, DEC_ORDRE_NID_4_3A):
            return opts[0]
        if sw == "SANS_RAPPEL":
            if dt == DEC_REVE_INHALATION_4_4 and "MAINTENIR_COL_1" in opts:
                return "MAINTENIR_COL_1"
            if dt == DEC_ACCALMIE_6_1:
                non_root = tuple(
                    o for o in opts if o[0] not in ("ENRACINER_GARDIEN", "ENRACINER_NID")
                )
                if non_root:
                    sub_dec = DecisionRequest(dec_now.decideur, dt, non_root, dec_now.context)
                    return BotB2.choose(
                        st_now.get_observation(dec_now.decideur),
                        sub_dec,
                        st_now.cfg,
                        weights=weights,
                    )
        if sw == "RAPPEL_IMMEDIAT":
            if dt == DEC_REVE_INHALATION_4_4 and "INHALER" in opts:
                return "INHALER"
            if dt == DEC_ACCALMIE_6_1:
                for cand_o in opts:
                    if cand_o[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                        return cand_o
        if sw == "SILO" and dt == DEC_OISEAU_VIGIE_1_3 and dec_now.decideur in opts:
            # En SILO, O laisse la Vigie sur son propre rayon
            return dec_now.decideur
        if (
            sw == "AVEUGLE"
            and STEP_1_4_VIGIE <= st_now.step < STEP_4_1_ENGAGEMENT
            and not st_now.paravents_ouverts
        ):
            return BotB2.choose(
                make_blind_observation(st_now, dec_now.decideur),
                dec_now,
                st_now.cfg,
                weights=weights,
            )
        if (
            not emit_sig
            and dt == DEC_OISEAU_VIGIE_1_3
            and not st_now.paravents_ouverts
        ):
            obs_o = st_now.get_observation(dec_now.decideur)
            bel_o = build_belief_summary(obs_o, st_now.cfg, infer_ally_signals=False)
            return select_best_vigie_target(
                obs_o, st_now.cfg, bel_o, allowed_opts=opts, emit_private_signals=False
            )
        return choose_b2(st_now, dec_now, weights=weights)

    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError(f"Garde-fou max_steps={max_steps} dépassé (switch={sw})")
        out = step_until_decision(
            state, max_internal_steps=max(2000, max_steps), telemetry=telemetry
        )
        if isinstance(out, GameOver):
            return out
        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            if sw == "SILO":
                _resolve_step2_silo_strict(state, scorer=scorer, telemetry=telemetry)
            else:
                resolve_step2_full_with_ticks(
                    state,
                    scorer,
                    k_max_passes=eff_k_max,
                    epsilon_base=24.0,
                    epsilon_step=12.0,
                    infer_ally_signals=infer_sig,
                    emit_private_signals=emit_sig,
                    target_filter=use_filter,
                    telemetry=telemetry,
                    obs_provider=obs_prov,
                    urgency_obs_provider=urg_prov,
                )
            continue
        ch = _chooser(state, out)
        apply_choice(state, ch, telemetry=telemetry)


def play_mixed_seat_passenger_b0(
    state: GameState,
    passenger_seat: int,
    *,
    gardien_reve_rollouts: int = 0,
    telemetry: Any | None = None,
    max_steps: int = 2000,
) -> GameOver:
    """Joue une partie où `passenger_seat` suit `B0` et les `N-1` alliés suivent `B2` (`M4.1`)."""
    _ = gardien_reve_rollouts
    cfg = state.cfg
    n = cfg.n_players
    assert 0 <= passenger_seat < n

    def _mixed_chooser(st_now: GameState, dec_now: DecisionRequest) -> Any:
        if dec_now.decideur == passenger_seat:
            obs_p = st_now.get_observation(passenger_seat)
            return BotB0.choose(obs_p, dec_now, st_now.cfg)
        return choose_b2(st_now, dec_now)

    def _resolve_mixed_step2(st_now: GameState) -> None:
        st_now._continuation.clear()
        if st_now.step == STEP_2_1_DEF1:
            rem_1 = [s for s in range(n) if st_now.next_hand_defender_idx(s) is not None]
            for tick in (1, 2, 3):
                if not rem_1:
                    break
                t_items: list[tuple[int, int, float]] = []
                for s in rem_1:
                    if s == passenger_seat:
                        if tick == 2:
                            t_items.append((s, 2, 0.50))
                    else:
                        obs_s = st_now.get_observation(s)
                        bel_s = build_belief_summary(obs_s, cfg)
                        t_s, u_s = compute_private_urgency(
                            obs_s, cfg, bel_s, is_first_defender=True
                        )
                        if t_s <= tick or tick == 3:
                            t_items.append((s, tick, u_s))
                for s in order_seats_by_tick_and_urgency(t_items, cfg, st_now.tour, 410 + tick):
                    leg_1 = list_legal_targets(st_now, s, is_first_defender=True)
                    obs_s = st_now.get_observation(s)
                    if not leg_1:
                        if telemetry is not None:
                            telemetry.record_player_decision(st_now, s)
                        apply_step2_def1(st_now, s, ("PASSER_IMPASSE",), telemetry=telemetry)
                    else:
                        if s == passenger_seat:
                            dec_p1 = DecisionRequest(
                                s, DEC_POSE_DEFENSEUR_1, leg_1, {"tour": st_now.tour}
                            )
                            t_ch1 = BotB0.choose(obs_s, dec_p1, cfg)
                        else:
                            bel_s = build_belief_summary(obs_s, cfg)
                            t_ch1 = max(
                                enumerate(leg_1),
                                key=lambda iv: (
                                    score_target_b2(obs_s, cfg, bel_s, iv[1], True),
                                    int(
                                        rand_u64(
                                            cfg.exp_seed,
                                            cfg.rep_id,
                                            SRC_BOT_TIEBREAK,
                                            st_now.tour,
                                            s,
                                            iv[0],
                                        )
                                        & 0xFFFF
                                    ),
                                ),
                            )[1]
                        if (
                            not cfg.is_v81_or_v90
                            and cfg.accessories_enabled
                            and cfg.peuples[s] == "H"
                            and st_now.get_humain_chaman_archetype(0) == CHAMAN_NONE
                        ):
                            if s == passenger_seat:
                                dec_ch = DecisionRequest(
                                    s,
                                    DEC_HUMAIN_CHAMAN_2_1,
                                    (CHAMAN_TAMBOUR, CHAMAN_CHANT),
                                    {"tour": st_now.tour},
                                )
                                ch_a = int(BotB0.choose(obs_s, dec_ch, cfg))
                            else:
                                ch_a = select_humain_chaman_2_1(obs_s, cfg, t_ch1)
                            st_now.set_humain_chaman_archetype(0, ch_a)
                            st_now.set_humain_chaman_archetype(
                                1, CHAMAN_CHANT if ch_a == CHAMAN_TAMBOUR else CHAMAN_TAMBOUR
                            )
                            if telemetry is not None:
                                telemetry.record_player_decision(st_now, s)
                        if telemetry is not None:
                            telemetry.record_player_decision(st_now, s)
                        apply_step2_def1(st_now, s, t_ch1, telemetry=telemetry)
                        if cfg.accessories_enabled and cfg.peuples[s] == "M" and t_ch1[0] == "FORET":
                            d_opts = list_duel_options_for_m(st_now, s)
                            if d_opts:
                                if s == passenger_seat:
                                    d_ch = BotB0.choose(
                                        obs_s,
                                        DecisionRequest(s, DEC_MAMMIFERE_DUEL_2, d_opts, {}),
                                        cfg,
                                    )
                                    if telemetry is not None:
                                        telemetry.record_player_decision(st_now, s)
                                    apply_mammifere_duel_choice(st_now, s, d_ch, telemetry=telemetry)
                                else:
                                    bel_m = build_belief_summary(obs_s, cfg)
                                    _apply_step2_tick_accessories(
                                        st_now, s, t_ch1, obs_s, bel_m, telemetry=telemetry
                                    )
                    rem_1.remove(s)
            advance_step2_to_2_2(st_now)

        if st_now.step != STEP_2_2_DEF2:
            return
        # Le passager B0 pose (et verrouille en V8) immédiatement son Def2 (K_max = 0)
        if st_now.next_hand_defender_idx(passenger_seat) is not None:
            pose_p2 = "POSER_DEFINITIF" if cfg.max_revision_passes <= 0 else "POSER_REFLEXION"
            leg_p2 = list_legal_targets(st_now, passenger_seat, is_first_defender=False)
            obs_p2 = st_now.get_observation(passenger_seat)
            if telemetry is not None:
                telemetry.record_player_decision(st_now, passenger_seat)
            if not leg_p2:
                apply_step2_def2(st_now, passenger_seat, ("PASSER_IMPASSE",), telemetry=telemetry)
            else:
                dec_p2 = DecisionRequest(
                    passenger_seat,
                    DEC_POSE_DEFENSEUR_2,
                    tuple((pose_p2, t) for t in leg_p2),
                    {"tour": st_now.tour},
                )
                ch_p2 = BotB0.choose(obs_p2, dec_p2, cfg)
                apply_step2_def2(st_now, passenger_seat, ch_p2, telemetry=telemetry)
            if not cfg.is_v90:
                st_now.set_player_def2_definitif(passenger_seat, True)

        # Les N - 1 alliés B2 posent et révisent coopérativement (K_max=0 en V9)
        resolve_step2_2_from_state(
            st_now,
            score_target_b2,
            k_max_passes=(0 if cfg.max_revision_passes <= 0 else 2),
            epsilon_base=24.0,
            epsilon_step=12.0,
            telemetry=telemetry,
        )

    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError(
                f"Garde-fou max_steps={max_steps} dépassé (passenger_b0={passenger_seat})"
            )
        out = step_until_decision(
            state, max_internal_steps=max(2000, max_steps), telemetry=telemetry
        )
        if isinstance(out, GameOver):
            return out
        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            _resolve_mixed_step2(state)
            continue
        ch = _mixed_chooser(state, out)
        apply_choice(state, ch, telemetry=telemetry)


@dataclass(slots=True)
class DecisionDilemmaScanResult:
    """Résultat agrégé par partie du scanner contrefactuel de dilemmes (`M6.1`, `M6.2`) et profils (`M4.2`)."""

    decisions_evaluated: int = 0
    meaningful_decisions_eps05: int = 0
    true_dilemmas_top2_le10: int = 0
    dominant_rails_gt20: int = 0
    cosmetic_choices_lt025: int = 0
    peuple_action_counts: dict[str, dict[str, int]] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.peuple_action_counts is None:
            self.peuple_action_counts = {
                p: {cat: 0 for cat in ACTION_PROFILE_CATS} for p in ("M", "R", "O", "H", "E", "I")
            }


def _classify_action_category(_state: GameState, dec: DecisionRequest, choice: Any) -> str | None:
    seat = dec.decideur
    dt = dec.decision_type
    if dt in (DEC_POSE_DEFENSEUR_1, DEC_POSE_DEFENSEUR_2):
        tgt = (
            choice[1]
            if (dt == DEC_POSE_DEFENSEUR_2 and isinstance(choice, tuple) and len(choice) >= 2)
            else choice
        )
        if not isinstance(tgt, tuple) or not tgt:
            return None
        tk = str(tgt[0])
        if tk == "FORET" and len(tgt) >= 2:
            return "FORET_PROPRE" if int(tgt[1]) == seat else "FORET_ALLIEE"
        if tk == "LISIERE":
            return "LISIERE_CONSTR"
        if tk == "DEPOT":
            return "DEPOT_CAMP"
        if tk in ("REVE", "REVE_ACTIVATION"):
            return "REVE_DEFENSE"
        return None
    if dt == DEC_SABOTAGE_CIBLE_4_2:
        return "SABOTAGE_CIBLE"
    if dt in (DEC_ECLOSION_NID_4_3A, DEC_HARCELEMENT_4_3B):
        return "NID_ESSAIM"
    if dt == DEC_REVE_INHALATION_4_4 and choice == "INHALER":
        return "LISIERE_RAPPEL"
    if dt == DEC_ACCALMIE_6_1 and isinstance(choice, tuple):
        if choice[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
            return "LISIERE_RAPPEL"
        if choice[0] == "INFILTRER_SABOTAGE":
            return "SABOTAGE_CIBLE"
        if choice[0] in ("POSER_CROC", "POSER_PIEGE_R", "DEPLACER_PIEGE_R"):
            return "ACCESSOIRE_PEUPLE"
        if choice[0] == "POSER_PIEGE_PERSO":
            return "FORET_PROPRE"
    if dt in (
        DEC_HUMAIN_CHAMAN_2_1,
        DEC_MAMMIFERE_DUEL_2,
        DEC_OISEAU_CHOIX_DE_4_1,
        DEC_OISEAU_VIGIE_1_3,
        DEC_OISEAU_VIGIE_RAYON_RASE,
        DEC_ENVOUTEMENT_4_4,
        DEC_CHOIX_GARDIEN_DECLENCHEUR,
    ):
        return "ACCESSOIRE_PEUPLE"
    return None


def _eval_decision_counterfactual_trees(
    state: GameState,
    dec: DecisionRequest,
    cfg: GameConfig,
    *,
    n_rollouts: int = 2,
) -> tuple[float, float] | None:
    """Retourne `(span_trees, top2_gap_trees)` par déroulement CRN court sur options stratifiées."""
    opts = dec.options
    if len(opts) < 2:
        return None
    seat = dec.decideur
    if not (0 <= seat < cfg.n_players):
        return None

    obs = state.get_observation(seat)
    bel = build_belief_summary(obs, cfg)
    heur_scores = score_decision_options_centitrees(obs, cfg, bel, dec)
    if len(heur_scores) != len(opts):
        return None

    ranked = sorted(range(len(opts)), key=lambda i: (-heur_scores[i], i))
    pick_indices: list[int] = [ranked[0], ranked[1]]
    mid_idx = ranked[len(ranked) // 2]
    if mid_idx not in pick_indices:
        pick_indices.append(mid_idx)
    worst_idx = ranked[-1]
    if worst_idx not in pick_indices:
        pick_indices.append(worst_idx)

    n_det = max(1, n_rollouts)
    det_worlds = [
        determinize_state_from_obs(state, obs, det_idx=70 + d_i) for d_i in range(n_det)
    ]

    dt = dec.decision_type
    in_step2 = state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and dt in (
        DEC_POSE_DEFENSEUR_1,
        DEC_POSE_DEFENSEUR_2,
        DEC_MAMMIFERE_DUEL_2,
        DEC_HUMAIN_CHAMAN_2_1,
    )

    vals: list[float] = []
    for opt_idx in pick_indices:
        cand = opts[opt_idx]
        acc = 0.0
        for dw in det_worlds:
            sim = dw.clone()
            if in_step2:
                if dt == DEC_POSE_DEFENSEUR_1 and isinstance(cand, tuple):
                    apply_step2_def1(sim, seat, cand)
                elif dt == DEC_POSE_DEFENSEUR_2 and isinstance(cand, tuple):
                    if len(cand) >= 1 and cand[0] in (
                        "DEPLACER_REFLEXION",
                        "DEPLACER_DEFINITIF",
                        "GARDER_REFLEXION",
                        "VERROUILLER_DEFINITIF",
                    ):
                        apply_step2_revision(sim, seat, cand)
                    else:
                        apply_step2_def2(sim, seat, cand)
                elif dt == DEC_MAMMIFERE_DUEL_2 and isinstance(cand, tuple):
                    apply_mammifere_duel_choice(sim, seat, cand)
                elif dt == DEC_HUMAIN_CHAMAN_2_1 and isinstance(cand, int):
                    ch_v = int(cand)
                    other_v = CHAMAN_CHANT if ch_v == CHAMAN_TAMBOUR else CHAMAN_TAMBOUR
                    sim.set_humain_chaman_archetype(0, ch_v)
                    sim.set_humain_chaman_archetype(1, other_v)
                resolve_step2_full_with_ticks(
                    sim,
                    score_target_b2,
                    k_max_passes=(0 if cfg.max_revision_passes <= 0 else 2),
                    epsilon_base=24.0,
                    epsilon_step=12.0,
                )
            else:
                out_w = step_until_decision(sim, max_internal_steps=200)
                if isinstance(out_w, GameOver):
                    acc += float(out_w.score_arbres)
                    continue
                if out_w.decision_type == dt and cand in out_w.options:
                    apply_choice(sim, cand)
                else:
                    acc += evaluate_turn_state_trees(sim)
                    continue
            acc += rollout_end_of_turn_trees(sim, chooser=choose_b2, max_steps=600)
        vals.append(acc / float(n_det))

    if len(vals) < 2:
        return None
    vals_desc = sorted(vals, reverse=True)
    span_t = vals_desc[0] - vals_desc[-1]
    top2_gap_t = vals_desc[0] - vals_desc[1]
    return span_t, top2_gap_t


def scan_game_counterfactual_dilemmas(
    state: GameState,
    *,
    n_rollouts: int = 2,
    max_decisions_sampled: int = 12,
    gardien_reve_rollouts: int = 2,
    telemetry: Any | None = None,
) -> tuple[GameOver, DecisionDilemmaScanResult]:
    """Joue une partie `B2` en mesurant l'écart contrefactuel local en arbres (`M6.1`, `M6.2`) et `D_JS` (`M4.2`)."""
    cfg = state.cfg
    scan = DecisionDilemmaScanResult()
    seen_counter = 0

    def _on_dec(st_now: GameState, dec_now: DecisionRequest, ch_now: Any) -> None:
        nonlocal seen_counter
        s_dec = dec_now.decideur
        if 0 <= s_dec < cfg.n_players and not st_now.post_early_victory:
            p_code = cfg.peuples[s_dec]
            cat = _classify_action_category(st_now, dec_now, ch_now)
            if cat is not None and p_code in scan.peuple_action_counts:
                scan.peuple_action_counts[p_code][cat] += 1

        if st_now.post_early_victory or len(dec_now.options) < 2:
            return
        if dec_now.context.get("phase") in ("retreat", "retreat_orphan"):
            return
        seen_counter += 1
        if scan.decisions_evaluated >= max_decisions_sampled:
            return
        if seen_counter % 2 != 1 and st_now.tour < (4 if cfg.is_v90 else 5):
            return
        res_cf = _eval_decision_counterfactual_trees(st_now, dec_now, cfg, n_rollouts=n_rollouts)
        if res_cf is None:
            return
        span_t, top2_gap_t = res_cf
        scan.decisions_evaluated += 1
        if span_t >= 0.50:
            scan.meaningful_decisions_eps05 += 1
            if top2_gap_t <= 1.00:
                scan.true_dilemmas_top2_le10 += 1
        if top2_gap_t > 2.00:
            scan.dominant_rails_gt20 += 1
        if span_t < 0.25:
            scan.cosmetic_choices_lt025 += 1

    over = play_game_b2(
        state,
        gardien_reve_rollouts=gardien_reve_rollouts,
        telemetry=telemetry,
        on_decision=_on_dec,
    )
    return over, scan
