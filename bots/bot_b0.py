"""Bot Baseline B0 (Réflexe, K_max = 0) — 100 % stdlib PyPy 3.11, isolation stricte Cœur V8.0."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from engine.core_engine import (
    DEC_ACCALMIE_6_1,
    DEC_CHOIX_CASE_GARDIEN,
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
    DEC_PATRON_DEMONTAGE_5_8,
    DEC_PLACEMENT_NID_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REVE_ETOUFFER_4_4,
    DEC_REVE_INHALATION_4_4,
    DEC_REVISION_DEFENSEUR_2,
    DEC_SABOTAGE_CIBLE_4_2,
    DEC_SETUP_ALTERATION_FONDATRICE,
    DEC_SETUP_CROC_FONDATEUR,
    DEC_SETUP_ESSAIM_FONDATEUR,
    apply_choice,
    step_until_decision,
)
from engine.primitives import DecisionRequest, GameOver
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CAMPEMENT_CAP,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    DUEL_NONE,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PIEGE_ACTIF,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    V9_TACTIC_PILONNAGE,
    V9_TACTIC_REVERS,
    GameConfig,
    GameState,
    HandObs,
    PlayerObservation,
    col_advances_towards_heart,
    col_has_seuil_plus_one,
    is_saboteur_card,
    unpack_machine_card,
    v9_tactic_advances_towards_heart,
    v9_tactic_has_seuil_plus_one,
)

__all__ = (
    "BotB0",
    "choose_b0",
    "play_game_b0",
    "resolve_v8_strike_target_obs",
    "score_target_b0",
)


def _tiebreak_u64(cfg: GameConfig, obs: PlayerObservation, opt_idx: int) -> int:
    """Bris d'égalité déterministe sans biais de siège 0 via rng.py (zéro accès `_buf`)."""
    salt = (obs.step * 31 + opt_idx) & 0xFFFFFFFF
    return rand_u64(
        cfg.exp_seed,
        cfg.rep_id,
        SRC_BOT_TIEBREAK,
        obs.tour,
        obs.observer_seat,
        salt,
    )


def resolve_v8_strike_target_obs(
    obs: PlayerObservation,
    cfg: GameConfig,
    m_ray: int,
    m_pos: int,
    col_1_6: int,
    m_type: int | None = None,
) -> tuple[int, int, int, bool, bool] | None:
    """Résout `(target_ray, target_p, seuil, started_on_own_dr, target_is_dr)` depuis `obs` (§ 4.2, § 4.4 & Marche arrière V8.1/V9.0)."""
    if m_pos <= 0 or not (1 <= col_1_6 <= 6):
        return None
    dr_own = obs.dernier_rempart_of_ray(m_ray)
    if dr_own is None:
        return None
    started_dr = m_pos == dr_own
    n = obs.n_players

    if m_type is not None and cfg.is_v81_or_v90 and obs.machine_has_alteration(m_ray, m_type):
        prev_p = obs.next_non_razed_towards_border(m_ray, m_pos)
        t_ray, t_p = (m_ray, prev_p) if prev_p is not None else (m_ray, m_pos)
        if obs.is_route(t_ray, t_p):
            return None
        seuil = cfg.seuil_base_parcel(t_p)
        target_is_dr = obs.is_dernier_rempart(t_ray, t_p)
        return (t_ray, t_p, seuil, started_dr, target_is_dr)

    if cfg.is_v90:
        tac = obs.v9_active_col_tactic(col_1_6)
        if tac == V9_TACTIC_PILONNAGE:
            t_ray, t_p = m_ray, m_pos
        elif tac == V9_TACTIC_REVERS:
            prev_p = obs.next_non_razed_towards_border(m_ray, m_pos)
            t_ray, t_p = (m_ray, prev_p) if prev_p is not None else (m_ray, m_pos)
        elif tac == "INCURSION":
            if not started_dr:
                nxt = obs.next_non_razed_towards_heart(m_ray, m_pos)
                t_ray, t_p = (m_ray, nxt) if nxt is not None else (m_ray, m_pos)
            else:
                t_ray, t_p = m_ray, m_pos
        else:  # ENFONCEMENT : Sur place (+0), avance après frappe
            t_ray, t_p = m_ray, m_pos
        if obs.is_route(t_ray, t_p):
            return None
        seuil = cfg.seuil_base_parcel(t_p) + (1 if v9_tactic_has_seuil_plus_one(tac) else 0)
        target_is_dr = obs.is_dernier_rempart(t_ray, t_p)
        return (t_ray, t_p, seuil, started_dr, target_is_dr)

    if col_1_6 in (1, 4, 6):
        t_ray, t_p = m_ray, m_pos
    elif col_1_6 == 3:
        prev_p = obs.next_non_razed_towards_border(m_ray, m_pos)
        t_ray, t_p = (m_ray, prev_p) if prev_p is not None else (m_ray, m_pos)
    elif col_1_6 == 2:
        if not started_dr:
            nxt = obs.next_non_razed_towards_heart(m_ray, m_pos)
            if nxt is None:
                return None
            t_ray, t_p = m_ray, nxt
        else:
            neigh = (m_ray + 1) % n
            dr_n = obs.dernier_rempart_of_ray(neigh)
            t_ray, t_p = (neigh, dr_n) if dr_n is not None else (m_ray, m_pos)
    elif col_1_6 == 5:
        if not started_dr:
            nxt = obs.next_non_razed_towards_heart(m_ray, m_pos)
            if nxt is None:
                return None
            t_ray, t_p = m_ray, nxt
        else:
            neigh = (m_ray - 1) % n
            dr_n = obs.dernier_rempart_of_ray(neigh)
            t_ray, t_p = (neigh, dr_n) if dr_n is not None else (m_ray, m_pos)
    else:
        return None

    if obs.is_route(t_ray, t_p):
        return None
    seuil = cfg.seuil_base_parcel(t_p) + (1 if col_has_seuil_plus_one(col_1_6) else 0)
    target_is_dr = obs.is_dernier_rempart(t_ray, t_p)
    return (t_ray, t_p, seuil, started_dr, target_is_dr)


def _compute_threat_and_machine_masks(
    obs: PlayerObservation,
    cfg: GameConfig,
    own_hand: HandObs,
) -> tuple[int, int]:
    """Calcule en entier 30 bits les masques de menaces privées connues et de machines présentes."""
    threat_mask = 0
    machine_mask = 0
    n = obs.n_players
    no_blank = cfg.is_v81_or_v90

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st = obs.machine_pos_status(r, mt)
            if st != MACHINE_STATUS_RETIRED and pos > 0:
                machine_mask |= 1 << (r * MAX_P + (pos - 1))

    if own_hand.card == CARD_PATRON:
        own_r = obs.observer_seat
        d1 = own_hand.d1 or 1
        d2 = own_hand.d2 or d1
        d_hi = max(d1, d2)
        d_lo = min(d1, d2)
        cols_by_mt = (
            ((MACHINE_ABATTEUSE, d1), (MACHINE_BULLDOZER, d1))
            if obs.tour >= 6
            else ((MACHINE_ABATTEUSE, d_hi), (MACHINE_BULLDOZER, d_lo))
        )
        for mt_p, col_p in cols_by_mt:
            pos_p, st_p = obs.machine_pos_status(own_r, mt_p)
            if (
                st_p != MACHINE_STATUS_RETIRED
                and pos_p > 0
                and (no_blank or not obs.machine_has_alteration(own_r, mt_p))
                and 1 <= col_p <= 6
            ):
                if obs.reve_at_case(col_p) > 0 and obs.reve_choke_capacity(col_p) >= 1:
                    continue
                res_t = resolve_v8_strike_target_obs(
                    obs, cfg, own_r, pos_p, col_p, m_type=mt_p
                )
                if res_t is not None:
                    tr, tp, _s, _sdr, t_is_dr = res_t
                    if (
                        not no_blank
                        and mt_p == MACHINE_ABATTEUSE
                        and obs.parcel_arbres(tr, tp) == 0
                        and not t_is_dr
                    ):
                        continue
                    threat_mask |= 1 << (tr * MAX_P + (tp - 1))
    elif own_hand.card is not None and 1 <= own_hand.card <= 12:
        ray, m_type = unpack_machine_card(own_hand.card)
        pos, st = obs.machine_pos_status(ray, m_type)
        col = own_hand.lecture_m
        if (
            st != MACHINE_STATUS_RETIRED
            and pos > 0
            and (no_blank or not obs.machine_has_alteration(ray, m_type))
            and col is not None
            and 1 <= col <= 6
            and not (obs.reve_at_case(col) > 0 and obs.reve_choke_capacity(col) >= 1)
        ):
            res_t = resolve_v8_strike_target_obs(obs, cfg, ray, pos, col, m_type=m_type)
            if res_t is not None:
                tr, tp, _s, _sdr, t_is_dr = res_t
                if not (
                    not no_blank
                    and m_type == MACHINE_ABATTEUSE
                    and obs.parcel_arbres(tr, tp) == 0
                    and not t_is_dr
                ):
                    threat_mask |= 1 << (tr * MAX_P + (tp - 1))

    return threat_mask, machine_mask


def _score_defender_target(
    obs: PlayerObservation,
    cfg: GameConfig,
    target: tuple[Any, ...],
    threat_mask: int,
    machine_mask: int,
    own_hand: HandObs,
    drew_sabotage_or_none: bool,
    is_first_defender: bool,
) -> int:
    """Score heuristique réflexe B0 (entier, K_max = 0, zéro inférence bayésienne)."""
    kind = target[0]

    if kind == "FORET":
        _, r, p = target
        r_i, p_i = int(r), int(p)
        defs = obs.parcel_defenseurs(r_i, p_i)
        ins = obs.parcel_insectes(r_i, p_i)
        cur_def = defs + ins
        seuil_base = cfg.seuil_base_parcel(p_i)
        bit = 1 << (r_i * MAX_P + (p_i - 1))
        score = 100

        if obs.parcel_piege(r_i, p_i) == PIEGE_ACTIF:
            return 55
        if (threat_mask & bit) and cur_def < seuil_base + 1:
            patron_threat = (
                cfg.is_v90
                and obs.patron_figurine_ray == r_i
                and obs.parcel_arbres(r_i, p_i) >= 1
                and not cfg.v90_patron_no_coupe_rase
            )
            score += 640 if (obs.is_dernier_rempart(r_i, p_i) or patron_threat) else 560
        if (machine_mask & bit) and cur_def < seuil_base:
            score += 180
        if obs.is_dernier_rempart(r_i, p_i) and cur_def < seuil_base:
            score += 130
        if cfg.is_v90:
            if (
                not (machine_mask & bit)
                and not (threat_mask & bit)
                and cfg.accessories_enabled
                and cfg.seat_of_peuple("R") is not None
                and obs.r_trap_reserve >= 1
                and obs.tour <= 6
                and defs == 0
            ):
                score += 165
        elif (
            not (machine_mask & bit)
            and not (threat_mask & bit)
            and obs.ray_has_personal_trap_in_reserve(r_i)
            and obs.tour <= 7
            and defs == 1
        ):
            score += 195
        if obs.parcel_has_nid(r_i, p_i) and defs == 0 and obs.tour >= 6:
            score += 160
        return score

    if kind == "LISIERE":
        _, slot_idx = target
        s_i = int(slot_idx)
        if obs.mode < 2 or s_i >= len(cfg.lisiere_slots):
            return 0
        tile_id, st_l, constructors = obs.lisiere_tile_info(s_i)
        if not cfg.can_place_defender_on_lisiere_status(st_l):
            return 0
        fam, _, _ = SYNERGY_META[tile_id]
        if cfg.is_v90:
            if obs.tour >= 7 and fam in (FAMILLE_GARDIEN, FAMILLE_REVE):
                return 20
            fam_bonus = 95 if fam == FAMILLE_REVE else (85 if fam == FAMILLE_CROISSANCE else 70)
            if constructors == 1:
                return 590 + fam_bonus
            if drew_sabotage_or_none and obs.tour <= 5:
                return 410 + fam_bonus
            return 230 + fam_bonus
        fam_bonus = 95 if fam == FAMILLE_REVE else (85 if fam == FAMILLE_CROISSANCE else 60)
        if constructors == 1:
            return 590 + fam_bonus
        if drew_sabotage_or_none and obs.tour <= 6:
            return 410 + fam_bonus
        return 230 + fam_bonus

    if kind == "DEPOT":
        if cfg.is_v90:
            return 0
        if obs.campement_sabotage_stock <= 0 or obs.depot_total_occupancy >= CAMPEMENT_CAP:
            return 0
        if obs.tour >= 8:
            return 30
        if obs.depot_total_occupancy == 1:
            return 540
        if drew_sabotage_or_none and obs.tour <= 5:
            return 350
        return 115

    if kind in ("REVE", "REVE_ACTIVATION"):
        _, case_c = target
        c_i = int(case_c)
        if obs.reve_at_case(c_i) <= 0:
            return 0
        own_hits = (
            own_hand.card is not None
            and 1 <= own_hand.card <= 12
            and own_hand.lecture_m == c_i
        ) or (
            own_hand.card == CARD_PATRON
            and c_i in (own_hand.d1 or 0, own_hand.d2 or 0)
        )
        if cfg.is_v81_or_v90:
            cur_r_defs = obs.reve_activation_defenders(c_i)
            if cur_r_defs >= 2:
                return 0
            if cur_r_defs == 1:
                if own_hits:
                    return 490
                if c_i == 1:
                    return 65
                return 220 if obs.player_def1_reve_case(obs.observer_seat) != c_i else 85
            if c_i == 1:
                return 310
            if cfg.is_v90 and c_i > (7 - obs.tour + 1):
                return 175 if own_hits else 95
            return 240 if own_hits else 145
        if (not is_first_defender) and obs.player_def1_reve_case(obs.observer_seat) == c_i:
            return 55
        if own_hits:
            return 490
        if c_i <= 2 and obs.reve_activation_defenders(c_i) == 0:
            return 280
        return 90

    return 0


def _score_oiseau_die_b0(
    obs: PlayerObservation,
    cfg: GameConfig,
    col_1_6: int,
) -> int:
    """Évalue réflexivement le dé `col_1_6` choisi par O à l'Étape 4 — Temps 1."""
    if obs.reve_at_case(col_1_6) > 0 and obs.reve_choke_capacity(col_1_6) > obs.count_markers_on_column(col_1_6):
        return 300
    h_o = obs.hand_of(obs.observer_seat)
    if h_o.card is None:
        return 0

    machines_to_check: list[tuple[int, int]] = []
    if 1 <= h_o.card <= 12:
        machines_to_check.append(unpack_machine_card(h_o.card))
    elif h_o.card == CARD_PATRON:
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st = obs.machine_pos_status(obs.observer_seat, mt)
            if st != MACHINE_STATUS_RETIRED and pos > 0:
                machines_to_check.append((obs.observer_seat, mt))

    no_blank = cfg.is_v81_or_v90
    advances = (
        v9_tactic_advances_towards_heart(obs.v9_active_col_tactic(col_1_6))
        if cfg.is_v90
        else col_advances_towards_heart(col_1_6)
    )
    sc = 0
    for rm, mt in machines_to_check:
        pos_m, st_m = obs.machine_pos_status(rm, mt)
        if st_m == MACHINE_STATUS_RETIRED or pos_m <= 0:
            continue
        is_alt = no_blank and obs.machine_has_alteration(rm, mt)
        res = resolve_v8_strike_target_obs(obs, cfg, rm, pos_m, col_1_6, m_type=mt)
        if res is None:
            continue
        tr, tp, seuil, started_dr, t_is_dr = res
        if (not no_blank) and mt == MACHINE_ABATTEUSE and obs.parcel_arbres(tr, tp) == 0 and not t_is_dr:
            sc += 180 - (40 if advances and not started_dr else 0)
            continue
        if obs.parcel_piege(tr, tp) == PIEGE_ACTIF:
            sc += 120
        elif obs.parcel_defenseurs(tr, tp) + obs.parcel_insectes(tr, tp) >= seuil:
            sc += 110
        else:
            patron_cr = (
                cfg.is_v90
                and obs.patron_figurine_ray == tr
                and obs.parcel_arbres(tr, tp) >= 1
                and not cfg.v90_patron_no_coupe_rase
            )
            dr_pen = 240 if cfg.is_v90 else 220
            sc -= dr_pen if (t_is_dr or patron_cr) else (45 * obs.parcel_arbres(tr, tp) + 30)
        if is_alt:
            sc += 45
        elif advances and not started_dr:
            sc -= 55
    return sc


class BotB0:
    """Agent réflexe B0 V8.0 (`K_max = 0`) opérant exclusivement sur `PlayerObservation`."""

    @staticmethod
    def choose(obs: PlayerObservation, decision: DecisionRequest, cfg: GameConfig) -> Any:
        opts = decision.options
        assert len(opts) >= 1
        if len(opts) == 1:
            return opts[0]

        dtype = decision.decision_type

        if dtype == DEC_SETUP_CROC_FONDATEUR:
            for pref_p in (4, 5, 1, 3, 2):
                if pref_p in opts:
                    return pref_p
            return opts[0]

        if dtype == DEC_SETUP_ALTERATION_FONDATRICE:
            return MACHINE_BULLDOZER if MACHINE_BULLDOZER in opts else opts[0]

        if dtype == DEC_SETUP_ESSAIM_FONDATEUR:
            return (2, 3) if (2, 3) in opts else opts[0]

        if dtype in (DEC_OISEAU_VIGIE_1_3, DEC_OISEAU_VIGIE_RAYON_RASE):
            own_h = obs.hand_of(obs.observer_seat)
            if own_h.card is not None and 1 <= own_h.card <= 12:
                rm, _ = unpack_machine_card(own_h.card)
                if rm in opts:
                    return rm
            if obs.observer_seat in opts:
                return obs.observer_seat
            return opts[0]

        if dtype == DEC_HUMAIN_CHAMAN_2_1:
            own_h = obs.hand_of(obs.observer_seat)
            if (
                own_h.card is not None
                and 1 <= own_h.card <= 12
                and own_h.lecture_m is not None
                and obs.reve_at_case(own_h.lecture_m) > 0
                and CHAMAN_CHANT in opts
            ):
                return CHAMAN_CHANT
            return CHAMAN_TAMBOUR if CHAMAN_TAMBOUR in opts else opts[0]

        if dtype in (DEC_POSE_DEFENSEUR_1, DEC_POSE_DEFENSEUR_2):
            own_hand = obs.hand_of(obs.observer_seat)
            drew_sab = (
                (not own_hand.has_card)
                or (own_hand.card == CARD_SABOTAGE)
                or (cfg.is_v90 and own_hand.card is not None and is_saboteur_card(own_hand.card))
            )
            threat_mask, machine_mask = _compute_threat_and_machine_masks(obs, cfg, own_hand)
            is_def1 = dtype == DEC_POSE_DEFENSEUR_1

            best_choice = opts[0]
            best_sc = -10**9
            best_tb = -1
            best_idx = 0

            for idx, opt in enumerate(opts):
                if is_def1:
                    tgt = opt
                elif isinstance(opt, tuple) and len(opt) == 2 and opt[0] in ("POSER_REFLEXION", "POSER_DEFINITIF"):
                    tgt = opt[1]
                else:
                    tgt = opt
                sc = _score_defender_target(
                    obs, cfg, tgt, threat_mask, machine_mask, own_hand, drew_sab, is_def1
                )
                if sc > best_sc:
                    best_sc = sc
                    best_tb = -1
                    best_idx = idx
                    best_choice = opt
                elif sc == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_choice = opt
            return best_choice

        if dtype == DEC_REVISION_DEFENSEUR_2:
            for opt in opts:
                if isinstance(opt, tuple) and opt[0] == "VERROUILLER_DEFINITIF":
                    return opt
            return opts[0]

        if dtype == DEC_MAMMIFERE_DUEL_2:
            if obs.duel_state[0] == DUEL_NONE:
                if cfg.is_v90:
                    for opt in opts:
                        if isinstance(opt, tuple) and opt[0] == "POSER_DUEL" and int(opt[2]) >= 2:
                            return opt
                else:
                    for opt in opts:
                        if isinstance(opt, tuple) and opt[0] == "POSER_DUEL":
                            return opt
            for opt in opts:
                if opt == ("PASSER",) or opt == "PASSER":
                    return opt
            return opts[0]

        if dtype == DEC_ORDRE_CONSTRUCTION_3_1:
            return opts[0]

        if dtype == DEC_CHOIX_GARDIEN_DECLENCHEUR:
            return opts[0]

        if dtype == DEC_CHOIX_CASE_GARDIEN:
            prio_map = {
                TRIG_PARADE: 65,
                TRIG_INSECTE: 58 if cfg.has_insectes_peuple else 15,
                TRIG_PIEGEAGE: 52,
                TRIG_SABOTAGE: 46,
                TRIG_REVE: 44 if cfg.nb_peuples_oniriques > 0 else 12,
                TRIG_ALERTE: 30,
            }
            return max(
                opts,
                key=lambda ic: (prio_map.get(int(ic), 20), _tiebreak_u64(cfg, obs, opts.index(ic))),
            )

        if dtype == DEC_PLACEMENT_NID_3_1:
            return max(
                opts,
                key=lambda rp: (
                    1 if int(rp[1]) in (3, 4) else 0,
                    obs.parcel_arbres(int(rp[0]), int(rp[1])),
                    int(rp[1]),
                    _tiebreak_u64(cfg, obs, opts.index(rp)),
                ),
            )

        if dtype == DEC_OISEAU_CHOIX_DE_4_1:
            return max(
                opts,
                key=lambda d: (_score_oiseau_die_b0(obs, cfg, int(d)), -int(d)),
            )

        if dtype == DEC_SABOTAGE_CIBLE_4_2:
            return max(
                opts,
                key=lambda rm_mt: (
                    obs.machine_pos_status(int(rm_mt[0]), int(rm_mt[1]))[0],
                    1 if obs.machine_engaged_col(int(rm_mt[0]), int(rm_mt[1])) > 0 else 0,
                    1 if int(rm_mt[1]) == MACHINE_BULLDOZER else 0,
                ),
            )

        if dtype == DEC_ORDRE_NID_4_3A:
            return opts[0]

        if dtype == DEC_ECLOSION_NID_4_3A:
            best_ec = opts[0]
            best_sc_ec = -10**9
            for opt in opts:
                if opt[0] == "PASSER_RESERVE_VIDE":
                    sc_ec = -100
                else:
                    dr, dp = int(opt[1]), int(opt[2])
                    has_active_m = any(
                        obs.machine_pos_status(dr, mt) == (dp, 0)
                        and obs.machine_engaged_col(dr, mt) > 0
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    )
                    sc_ec = (
                        (250 if has_active_m else 80)
                        + 15 * dp
                        - 40 * obs.parcel_insectes(dr, dp)
                    )
                    if opt[0] == "PRELEVER_ET_PONDRE":
                        sr, sp = int(opt[3]), int(opt[4])
                        src_active = any(
                            obs.machine_pos_status(sr, mt) == (sp, 0)
                            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                        )
                        if src_active:
                            sc_ec -= 180
                if sc_ec > best_sc_ec:
                    best_sc_ec = sc_ec
                    best_ec = opt
            return best_ec

        if dtype == DEC_HARCELEMENT_4_3B:
            best_h: Any = ("PASSER",)
            best_gain = 0
            for opt in opts:
                if opt[0] == "PASSER":
                    continue
                _, rm, mt, dst_col = opt
                rm_i, mt_i, dc_i = int(rm), int(mt), int(dst_col)
                cur_col = obs.machine_engaged_col(rm_i, mt_i)
                gain = 0
                if obs.reve_at_case(dc_i) > 0 and obs.reve_choke_capacity(dc_i) > obs.count_markers_on_column(dc_i):
                    gain = 300
                elif col_advances_towards_heart(cur_col) and not col_advances_towards_heart(dc_i):
                    gain = 90
                if gain > best_gain:
                    best_gain = gain
                    best_h = opt
            return best_h

        if dtype == DEC_REVE_ETOUFFER_4_4:
            return max(
                opts,
                key=lambda combo: (
                    len(combo),
                    sum(
                        obs.machine_pos_status(int(rm), int(mt))[0] * 10
                        + (4 if int(mt) == MACHINE_BULLDOZER else 0)
                        for rm, mt in combo
                    ),
                ),
            )

        if dtype == DEC_ENVOUTEMENT_4_4:
            return max(
                opts,
                key=lambda rm_mt: (
                    obs.machine_pos_status(int(rm_mt[0]), int(rm_mt[1]))[0],
                    1 if int(rm_mt[1]) == MACHINE_BULLDOZER else 0,
                ),
            )

        if dtype == DEC_REVE_INHALATION_4_4:
            if "INHALER" in opts and (obs.tour >= 4 or obs.count_rooted_reves() + 1 >= cfg.sommeil_required_threshold()):
                return "INHALER"
            return "MAINTENIR_COL_1" if "MAINTENIR_COL_1" in opts else opts[0]

        if dtype == DEC_PATRON_DEMONTAGE_5_8:
            def _dismantle_cost(sl_idx: int) -> tuple[int, int]:
                tid, _, _ = obs.lisiere_tile_info(int(sl_idx))
                fam, _, num = SYNERGY_META[tid]
                if fam == FAMILLE_GARDIEN:
                    tilted = any(
                        g.gardien_num == num and g.tilted for g in obs.piste_gardiens
                    )
                    return (0 if not tilted else 1, num)
                if fam == FAMILLE_REVE:
                    col = next((c for c in range(1, 7) if obs.reve_at_case(c) == num), 6)
                    return (2 if col >= 4 else 4, col)
                return (3, num)

            return min(opts, key=_dismantle_cost)

        if dtype == DEC_ACCALMIE_6_1:
            best_acc: Any = ("PASSER",)
            best_sc_a = 0
            root_pivot = 4 if cfg.is_v90 else 5
            for opt in opts:
                act = opt[0]
                if act == "PASSER":
                    continue
                if act in ("POSER_PIEGE_PERSO", "POSER_CROC", "POSER_PIEGE_R"):
                    r_a, p_a = int(opt[1]), int(opt[2])
                    pat_b = 60 if (cfg.is_v90 and obs.patron_figurine_ray == r_a) else 0
                    base_trap_sc = 125 if cfg.is_v90 else 120
                    sc_a = base_trap_sc + 25 * p_a + 20 * obs.parcel_arbres(r_a, p_a) + pat_b
                elif act == "DEPLACER_PIEGE_R":
                    sr_a, sp_a, dr_a, dp_a = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
                    sc_src = 25 * sp_a + 20 * obs.parcel_arbres(sr_a, sp_a)
                    sc_dst = 25 * dp_a + 20 * obs.parcel_arbres(dr_a, dp_a)
                    sc_a = 40 + (sc_dst - sc_src) if sc_dst > sc_src + 25 else 0
                elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                    if obs.tour < root_pivot and not obs.post_early_victory:
                        early_g_sc = 115 if cfg.is_v90 else 95
                        sc_a = early_g_sc if act == "ENRACINER_GARDIEN" else 40
                    else:
                        sl_a = int(opt[1])
                        tid_a, _, _ = obs.lisiere_tile_info(sl_a)
                        motif, _, _ = TILE_REPOUSSE_SPEC[tid_a]
                        cap_a = 2 if motif == "[2]" or motif == "[1+1]" else 1
                        root_base_sc = 160 if cfg.is_v90 else 150
                        sc_a = root_base_sc + 40 * cap_a
                elif act == "INFILTRER_SABOTAGE":
                    sc_a = 105 if obs.tour <= 4 else (35 if obs.tour == 5 else 0)
                else:
                    sc_a = 10
                if sc_a > best_sc_a:
                    best_sc_a = sc_a
                    best_acc = opt
            return best_acc

        best_gen = opts[0]
        best_u_gen = _tiebreak_u64(cfg, obs, 0)
        for idx in range(1, len(opts)):
            u = _tiebreak_u64(cfg, obs, idx)
            if u > best_u_gen:
                best_u_gen = u
                best_gen = opts[idx]
        return best_gen


def choose_b0(state: GameState, decision: DecisionRequest) -> Any:
    """Point d'entrée isolé : extrait uniquement `PlayerObservation` pour `decision.decideur`."""
    obs = state.get_observation(decision.decideur)
    return BotB0.choose(obs, decision, state.cfg)


def score_target_b0(
    obs: PlayerObservation,
    cfg: GameConfig,
    _belief: Any,
    target: tuple[Any, ...],
    is_first_defender: bool,
) -> float:
    """Adaptateur TargetScorer isolé exposant le score réflexe B0 d'un siège."""
    own_hand = obs.hand_of(obs.observer_seat)
    drew_sab = (
        (not own_hand.has_card)
        or (own_hand.card == CARD_SABOTAGE)
        or (cfg.is_v90 and own_hand.card is not None and is_saboteur_card(own_hand.card))
    )
    t_mask, m_mask = _compute_threat_and_machine_masks(obs, cfg, own_hand)
    return float(
        _score_defender_target(
            obs, cfg, target, t_mask, m_mask, own_hand, drew_sab, is_first_defender
        )
    )


def play_game_b0(
    state: GameState,
    *,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    on_decision: Callable[[GameState, DecisionRequest, Any], None] | None = None,
) -> GameOver:
    """Exécute une partie complète pilotée par B0 jusqu'à GameOver avec garde-fou max_steps."""
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            cfg = state.cfg
            raise RuntimeError(
                f"Garde-fou max_steps={max_steps} dépassé : "
                f"mode={cfg.mode}, chassis_id={chassis_id}, n_players={cfg.n_players}, "
                f"exp_seed={cfg.exp_seed}, rep_id={cfg.rep_id}, tour={state.tour}, "
                f"step={state.step}, continuation={state._continuation!r}"
            )
        out = step_until_decision(
            state, max_internal_steps=max(2000, max_steps), telemetry=telemetry
        )
        if isinstance(out, GameOver):
            return out
        choice = choose_b0(state, out)
        if on_decision is not None:
            on_decision(state, out, choice)
        apply_choice(state, choice, telemetry=telemetry)
