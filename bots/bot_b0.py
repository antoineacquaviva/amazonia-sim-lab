"""Bot Baseline B0 (Réflexe, K_max = 0) — 100 % stdlib PyPy 3.11, isolation stricte v7.0."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from engine.core_engine import (
    DEC_CHOIX_CASE_GARDIEN,
    DEC_CHOIX_CIBLE_REVE_3_2,
    DEC_DEPLOIEMENT_NID_4_2,
    DEC_ENRACINEMENT_6_1,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_LIBERATION_BATISSEUR_3_1,
    DEC_LIBERATION_DEPOT_3_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_CHOIX_DE_1_3,
    DEC_OISEAU_CHOIX_JETON_1_1,
    DEC_OISEAU_VIGIE_2,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_PIEGE_ACCALMIE_5_2,
    DEC_PLACEMENT_NID_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REPTILE_POSE_CROC_3_2,
    DEC_REVISION_DEFENSEUR_2,
    DEC_SABOTAGE_CIBLE_3_2,
    apply_choice,
    step_until_decision,
)
from engine.primitives import DecisionRequest, GameOver
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CARD_ECAILLE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    DEPOT_CAP,
    DUEL_TERRITOIRE_TENU,
    EARLY_END_V7_3,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    HandObs,
    PlayerObservation,
    is_eveil_rooted_mode,
    is_reve_code,
    is_tactique_code,
    is_v7_4_early_end_mode,
    machine_threat_key_3_2,
    unpack_machine_card,
)

__all__ = (
    "BotB0",
    "choose_b0",
    "play_game_b0",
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


def _prev_non_razed_b0(obs: PlayerObservation, ray: int, from_p: int) -> int | None:
    for p_cand in range(from_p - 1, 0, -1):
        if not obs.is_route(ray, p_cand):
            return p_cand
    return None


def _next_non_razed_b0(obs: PlayerObservation, p_max: int, ray: int, from_p: int) -> int | None:
    for p_cand in range(from_p + 1, p_max + 1):
        if not obs.is_route(ray, p_cand):
            return p_cand
    return None


def _resolve_target_b0(
    obs: PlayerObservation, cfg: GameConfig, ray: int, pos: int, rank_1_6: int
) -> tuple[int, ...]:
    """Résout la parcelle cible d'une attaque mobile (y compris pré-recul R7 v7.0)."""
    if pos <= 0 or not is_tactique_code(rank_1_6):
        return ()
    r7_here = (
        cfg.mode >= 3
        and cfg.profile_for_slot("R7") is not None
        and obs.reve_at_case(rank_1_6) == 7
    )
    eff_pos = pos
    if r7_here:
        p_back = _prev_non_razed_b0(obs, ray, pos)
        if p_back is not None:
            eff_pos = p_back
    spec = cfg.tactique_spec(rank_1_6)
    out: list[int] = []
    for c_kind in spec.cibles:
        if c_kind == "SUR_PLACE":
            if not obs.is_route(ray, eff_pos):
                out.append(eff_pos)
        elif c_kind == "DEVANT":
            p_fwd = _next_non_razed_b0(obs, cfg.p_max, ray, eff_pos)
            if p_fwd is not None:
                out.append(p_fwd)
        elif c_kind == "DERRIERE":
            p_b = _prev_non_razed_b0(obs, ray, eff_pos)
            if p_b is not None:
                out.append(p_b)
    return tuple(out)


def _compute_threat_and_machine_masks(
    obs: PlayerObservation,
    cfg: GameConfig,
    own_hand: HandObs,
) -> tuple[int, int]:
    """Calcule en entier 30 bits (zéro allocation) les masques de menaces connues et de machines."""
    threat_mask = 0
    machine_mask = 0
    n = obs.n_players

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st = obs.machine_pos_status(r, mt)
            if st != MACHINE_STATUS_RETIRED and pos > 0:
                bit = 1 << (r * MAX_P + (pos - 1))
                machine_mask |= bit
                if st == MACHINE_STATUS_RATISSAGE:
                    threat_mask |= bit

    if cfg.patron_enabled and own_hand.card == CARD_PATRON:
        own_r = obs.observer_seat
        d_hi = max(own_hand.d1 or 1, own_hand.d2 or 1)
        d_lo = min(own_hand.d1 or 1, own_hand.d2 or 1)
        for mt_p, rk_p in ((MACHINE_ABATTEUSE, d_hi), (MACHINE_BULLDOZER, d_lo)):
            pos_p, st_p = obs.machine_pos_status(own_r, mt_p)
            if st_p == MACHINE_STATUS_NORMAL and pos_p > 0 and 1 <= rk_p <= 6:
                t_cp, _ = obs.tactique_code_bugs(rk_p - 1)
                if is_reve_code(t_cp) and obs.reve_activation_defenders(rk_p) == 0:
                    t_cp = rk_p
                if is_tactique_code(t_cp):
                    for tp in _resolve_target_b0(obs, cfg, own_r, pos_p, t_cp):
                        threat_mask |= 1 << (own_r * MAX_P + (tp - 1))
    elif own_hand.card is not None and 1 <= own_hand.card <= 2 * n:
        ray, m_type = unpack_machine_card(own_hand.card)
        lec_m = own_hand.lecture_m
        if lec_m is not None and 1 <= lec_m <= 6:
            t_code, _ = obs.tactique_code_bugs(lec_m - 1)
            # Sous un Rêve sans Défenseur (inactif), la machine exécute la Tactique imprimée T{lec_m}
            if is_reve_code(t_code) and obs.reve_activation_defenders(lec_m) == 0:
                t_code = lec_m
            if is_tactique_code(t_code):
                pos, st = obs.machine_pos_status(ray, m_type)
                if st != MACHINE_STATUS_RETIRED and pos > 0:
                    for tp in _resolve_target_b0(obs, cfg, ray, pos, t_code):
                        threat_mask |= 1 << (ray * MAX_P + (tp - 1))

    return threat_mask, machine_mask


def _active_machine_mask(obs: PlayerObservation) -> int:
    mask = 0
    for r in range(obs.n_players):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st = obs.machine_pos_status(r, mt)
            if st != MACHINE_STATUS_RETIRED and pos > 0:
                mask |= 1 << (r * MAX_P + (pos - 1))
    return mask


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
    """Score heuristique réflexe B0 v7.0/v7.3 (entier, K_max = 0, zéro inférence bayésienne)."""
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
            return 65
        if obs.mode >= 2 and defs == 0 and obs.parcel_has_nid(r_i, p_i):
            score += 480
        if (threat_mask & bit) and cur_def < seuil_base:
            score += 620 if r_i == obs.observer_seat else 540
        if (machine_mask & bit) and cur_def < seuil_base:
            score += 180
        # Piège d'accalmie réflexe : 2e Défenseur debout sur parcelle sans machine si le rayon n'a pas son Piège
        if (
            not (machine_mask & bit)
            and not (threat_mask & bit)
            and not obs.ray_has_personal_trap(r_i)
            and obs.tour <= 7
            and defs == 1
        ):
            score += 210
        if obs.parcel_arbres(r_i, p_i) == 1:
            score += 60
        return score

    if kind == "LISIERE":
        _, slot_idx = target
        if obs.mode < 2 or int(slot_idx) >= 2 * obs.n_players:
            return 0
        tile_id, st_l, constructors = obs.lisiere_tile_info(int(slot_idx))
        fam, _, _ = SYNERGY_META[tile_id]
        if st_l == LISIERE_CONSTRUCTED:
            if not obs.can_recall_lisiere_slot(int(slot_idx)):
                return 0
            is_v74_som = is_v7_4_early_end_mode(cfg.early_end_mode)
            v73_eveil_g = (
                is_eveil_rooted_mode(cfg.early_end_mode)
                and not obs.post_early_victory
                and fam == FAMILLE_GARDIEN
                and cfg.nb_animaux_sauvages >= 1
                and obs.count_rooted_gardiens() < cfg.nb_animaux_sauvages + 1
            )
            v74_som_r = (
                is_v74_som
                and not obs.post_early_victory
                and fam == FAMILLE_REVE
                and cfg.nb_peuples_oniriques >= 1
                and obs.count_rooted_reves() < cfg.sommeil_required_reves()
                and obs.tour <= 7
            )
            if not obs.post_early_victory and not v73_eveil_g and not v74_som_r and obs.tour < 6:
                return 15
            if not obs.post_early_victory and obs.tour <= 7:
                if fam == FAMILLE_REVE and (not is_v74_som) and (
                    cfg.early_end_mode != EARLY_END_V7_3 or obs.count_rooted_reves() == 0
                ):
                    return 15
                if (
                    not is_eveil_rooted_mode(cfg.early_end_mode)
                    and tile_id.startswith("G")
                    and cfg.nb_animaux_sauvages >= 1
                    and obs.count_gardiens_on_track() <= cfg.nb_animaux_sauvages + 1
                ):
                    return 15
            motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tile_id]
            a_orig = 2 if motif == "[2]" else 1
            a_vois = 1 if motif == "[1+1]" else 0
            s_orig = cfg.seat_of_peuple(orig_p)
            s_vois = cfg.seat_of_peuple(vois_p)
            sch_o = (
                sum(
                    obs.parcel_souches(s_orig, p_s)
                    for p_s in range(1, cfg.p_max + 1)
                    if not obs.is_route(s_orig, p_s)
                )
                if s_orig is not None
                else 0
            )
            sch_v = (
                sum(
                    obs.parcel_souches(s_vois, p_s)
                    for p_s in range(1, cfg.p_max + 1)
                    if not obs.is_route(s_vois, p_s)
                )
                if (a_vois > 0 and s_vois is not None)
                else 0
            )
            eff_gain = min(sch_o, a_orig) + min(sch_v, a_vois)
            if v74_som_r:
                if constructors == 1:
                    return 520 + 40 * eff_gain
                if drew_sabotage_or_none:
                    return 340 + 35 * eff_gain
                return 120 + 25 * eff_gain
            if eff_gain <= 0:
                return 20
            if constructors == 1:
                return 520 + 60 * eff_gain
            if drew_sabotage_or_none and (obs.tour >= 7 or obs.post_early_victory or v73_eveil_g):
                return 360 + 55 * eff_gain
            return 85 + 35 * eff_gain
        fam_bonus = 90 if fam == FAMILLE_REVE else (70 if fam == FAMILLE_CROISSANCE else 55)
        if constructors == 1:
            return 580 + fam_bonus
        if drew_sabotage_or_none and obs.tour <= 6:
            return 420 + fam_bonus
        return 240 + fam_bonus

    if kind == "DEPOT":
        if obs.depot_sabotage_stock <= 0 or obs.depot_total_occupancy >= DEPOT_CAP:
            return 0
        if obs.tour >= 8:
            return 35
        occ = obs.depot_total_occupancy
        if occ == 1:
            return 560 if obs.n_players == 3 else 520
        if drew_sabotage_or_none and obs.tour <= 6:
            return 370
        return 120

    if kind == "REVE_ACTIVATION":
        _, case_c = target
        c_i = int(case_c)
        if obs.reve_at_case(c_i) <= 0:
            return 0
        own_hits = (
            own_hand.card is not None
            and 1 <= own_hand.card <= 2 * obs.n_players
            and own_hand.lecture_m == c_i
        )
        if (not is_first_defender) and obs.player_def1_reve_case(obs.observer_seat) == c_i:
            return 45
        return 440 if own_hits else 70

    return 0


class BotB0:
    """Agent réflexe B0 v7.0/v7.3 (`K_max = 0`) opérant exclusivement sur `PlayerObservation`."""

    @staticmethod
    def choose(obs: PlayerObservation, decision: DecisionRequest, cfg: GameConfig) -> Any:
        opts = decision.options
        assert len(opts) >= 1
        if len(opts) == 1:
            return opts[0]

        dtype = decision.decision_type

        if dtype in (DEC_POSE_DEFENSEUR_1, DEC_POSE_DEFENSEUR_2):
            own_hand = obs.hand_of(obs.observer_seat)
            drew_sab = (not own_hand.has_card) or (
                own_hand.card in (CARD_SABOTAGE, CARD_ECAILLE)
            )
            threat_mask, machine_mask = _compute_threat_and_machine_masks(obs, cfg, own_hand)
            is_def1 = dtype == DEC_POSE_DEFENSEUR_1

            best_choice = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0

            if is_def1:
                for idx, opt in enumerate(opts):
                    sc = _score_defender_target(
                        obs,
                        cfg,
                        opt,
                        threat_mask,
                        machine_mask,
                        own_hand,
                        drew_sab,
                        True,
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

            # DEC_POSE_DEFENSEUR_2 (K_max = 0 : pose directe en choix définitif)
            for idx, opt in enumerate(opts):
                act_kind, target = opt
                if act_kind != "POSER_DEFINITIF":
                    continue
                sc = _score_defender_target(
                    obs,
                    cfg,
                    target,
                    threat_mask,
                    machine_mask,
                    own_hand,
                    drew_sab,
                    False,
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
                if opt[0] == "VERROUILLER_DEFINITIF":
                    return opt
            return opts[0]

        if dtype == DEC_OISEAU_CHOIX_JETON_1_1:
            # Garde un Sabotage ou une Écaille en main (zéro frappe), sinon la machine la moins dangereuse
            for cand_c in opts:
                if int(cand_c) in (CARD_SABOTAGE, CARD_ECAILLE):
                    return cand_c
            best_c = opts[0]
            best_score_c = -10**9
            seat_o = obs.observer_seat
            for cand_c in opts:
                ci = int(cand_c)
                if 1 <= ci <= 2 * obs.n_players:
                    rm, mt = unpack_machine_card(ci)
                    pos, _ = obs.machine_pos_status(rm, mt)
                    sc_c = -10 * pos - 5 * obs.machine_effective_rouges(rm, mt)
                elif ci == CARD_PATRON:
                    own_norm_o = sum(
                        1
                        for mt_o in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                        if obs.machine_pos_status(seat_o, mt_o)[1] == MACHINE_STATUS_NORMAL
                        and obs.machine_pos_status(seat_o, mt_o)[0] > 0
                    )
                    sc_c = -15 if own_norm_o == 0 else (-45 * own_norm_o)
                else:
                    sc_c = 0
                if sc_c > best_score_c:
                    best_score_c = sc_c
                    best_c = cand_c
            return best_c

        if dtype == DEC_OISEAU_CHOIX_DE_1_3:
            best_rk = opts[0]
            best_sc_rk = -10**9
            own_h_o = obs.hand_of(obs.observer_seat)
            for rk in opts:
                ri = int(rk)
                t_c, _ = obs.tactique_code_bugs(ri - 1)
                if is_reve_code(t_c) and obs.reve_activation_defenders(ri) >= 1:
                    sc_rk = 240
                else:
                    spec = cfg.tactique_spec(ri)
                    r7_here = (
                        cfg.mode >= 3
                        and cfg.profile_for_slot("R7") is not None
                        and obs.reve_at_case(ri) == 7
                    )
                    sc_rk = 120 if is_reve_code(t_c) else 0
                    if own_h_o.card is not None and 1 <= own_h_o.card <= 2 * obs.n_players:
                        rm, mt_o = unpack_machine_card(own_h_o.card)
                        pos_m, st_m = obs.machine_pos_status(rm, mt_o)
                        if st_m != MACHINE_STATUS_RETIRED and pos_m > 0:
                            tgts = _resolve_target_b0(obs, cfg, rm, pos_m, ri)
                            if not tgts:
                                sc_rk += 165
                            else:
                                tgt_p = tgts[0]
                                if r7_here:
                                    sc_rk += 90
                                elif spec.avancee > 0:
                                    sc_rk -= 55
                                elif spec.cibles == ("DERRIERE",):
                                    sc_rk += 20
                                if obs.parcel_piege(rm, tgt_p) == PIEGE_ACTIF:
                                    sc_rk += 45
                                sc_rk -= 12 * obs.parcel_arbres(rm, tgt_p)
                if sc_rk > best_sc_rk:
                    best_sc_rk = sc_rk
                    best_rk = rk
            return best_rk

        if dtype == DEC_SABOTAGE_CIBLE_3_2:
            best_m = opts[0]
            best_sc_m = (-1, -1, -1, -1)
            for cand in opts:
                r_m, mt_m = int(cand[0]), int(cand[1])
                pos_m, _ = obs.machine_pos_status(r_m, mt_m)
                r_tok = obs.machines[r_m * 2 + mt_m].rouges
                key_m = (
                    1 if r_tok >= 1 else 0,
                    r_tok,
                    pos_m,
                    1 if mt_m == MACHINE_BULLDOZER else 0,
                )
                if key_m > best_sc_m:
                    best_sc_m = key_m
                    best_m = cand
            return best_m

        if dtype == DEC_HUMAIN_CHAMAN_2_1:
            own_hand = obs.hand_of(obs.observer_seat)
            own_hits_reve = (
                own_hand.card is not None
                and 1 <= own_hand.card <= 2 * obs.n_players
                and own_hand.lecture_m is not None
                and obs.reve_at_case(own_hand.lecture_m) > 0
            )
            if own_hits_reve and CHAMAN_CHANT in opts:
                return CHAMAN_CHANT
            if CHAMAN_TAMBOUR in opts:
                return CHAMAN_TAMBOUR
            return opts[0]

        if dtype == DEC_MAMMIFERE_DUEL_2:
            if obs.duel_state[0] != DUEL_TERRITOIRE_TENU and "POSER_DUEL_DEFI" in opts:
                return "POSER_DUEL_DEFI"
            return "PASSER" if "PASSER" in opts else opts[0]

        if dtype == DEC_OISEAU_VIGIE_2:
            own_hand = obs.hand_of(obs.observer_seat)
            if own_hand.card is not None and 1 <= own_hand.card <= 2 * obs.n_players:
                r_m, _ = unpack_machine_card(own_hand.card)
                cand_v = (VIGIE_KIND_RAY, r_m)
                if cand_v in opts:
                    return cand_v
            cand_own = (VIGIE_KIND_RAY, obs.observer_seat)
            if cand_own in opts:
                return cand_own
            return "PASSER" if "PASSER" in opts else opts[0]

        if dtype == DEC_REPTILE_POSE_CROC_3_2:
            best_rp = opts[0]
            best_sc_rp = -1
            for rp in opts:
                r_c, p_c = int(rp[0]), int(rp[1])
                sc_rp = (
                    obs.parcel_arbres(r_c, p_c) * 40
                    + (60 if obs.parcel_piege(r_c, p_c) == PIEGE_AUCUN else 0)
                    + (45 if obs.parcel_has_nid(r_c, p_c) else 0)
                    + p_c * 15
                )
                if sc_rp > best_sc_rp:
                    best_sc_rp = sc_rp
                    best_rp = rp
            return best_rp

        if dtype == DEC_CHOIX_CIBLE_REVE_3_2:

            def _seat_threat_b0(s_id: int) -> tuple[int, int, int, int, int]:
                h_s = obs.hand_of(s_id)
                if h_s.card is not None and 1 <= h_s.card <= 2 * obs.n_players:
                    rm, mt = unpack_machine_card(h_s.card)
                    pos_m, st_m = obs.machine_pos_status(rm, mt)
                    return machine_threat_key_3_2(
                        s_id, pos_m, st_m, obs.machine_effective_rouges(rm, mt)
                    )
                return (0, 0, 0, 0, -s_id)

            return max(
                opts,
                key=lambda combo: (
                    len(combo),
                    tuple(sorted((_seat_threat_b0(int(s_i)) for s_i in combo), reverse=True)),
                    _tiebreak_u64(cfg, obs, opts.index(combo)),
                ),
            )

        if dtype == DEC_PIEGE_ACCALMIE_5_2:
            ray_p = int(decision.context.get("ray", obs.observer_seat))
            best_p = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, cand_p in enumerate(opts):
                p_i = int(cand_p)
                sc = (
                    obs.parcel_arbres(ray_p, p_i) * 35
                    + (50 if obs.parcel_has_nid(ray_p, p_i) else 0)
                    + p_i * 12
                )
                if sc > best_sc:
                    best_sc = sc
                    best_tb = -1
                    best_idx = idx
                    best_p = cand_p
                elif sc == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_p = cand_p
            return best_p

        if dtype == DEC_ENRACINEMENT_6_1:
            if not obs.post_early_victory and obs.tour < 6:
                return "PASSER" if "PASSER" in opts else opts[0]
            best_root: Any = "PASSER" if "PASSER" in opts else opts[0]
            best_sc_rt = 0
            g_cnt = obs.count_gardiens_on_track()
            req_eveil = cfg.nb_animaux_sauvages + 1
            for opt in opts:
                if opt == "PASSER":
                    continue
                sl_idx = int(opt)
                tid_rt, _, _ = obs.lisiere_tile_info(sl_idx)
                fam_rt, orig_p, _ = SYNERGY_META[tid_rt]
                if not obs.post_early_victory:
                    if (
                        not is_eveil_rooted_mode(cfg.early_end_mode)
                        and tid_rt.startswith("G")
                        and cfg.nb_animaux_sauvages >= 1
                        and obs.tour <= 6
                        and g_cnt <= req_eveil
                    ):
                        continue
                    if fam_rt == FAMILLE_REVE and obs.tour <= 6:
                        continue
                motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid_rt]
                a_orig = 2 if motif == "[2]" else 1
                a_vois = 1 if motif == "[1+1]" else 0
                s_orig = cfg.seat_of_peuple(orig_p)
                s_vois = cfg.seat_of_peuple(vois_p)
                sch_o = (
                    sum(
                        obs.parcel_souches(s_orig, p_s)
                        for p_s in range(1, cfg.p_max + 1)
                        if not obs.is_route(s_orig, p_s)
                    )
                    if s_orig is not None
                    else 0
                )
                sch_v = (
                    sum(
                        obs.parcel_souches(s_vois, p_s)
                        for p_s in range(1, cfg.p_max + 1)
                        if not obs.is_route(s_vois, p_s)
                    )
                    if s_vois is not None
                    else 0
                )
                gain = min(sch_o, a_orig) + min(sch_v, a_vois)
                if gain <= 0:
                    continue
                if obs.tour == 6 and gain < 2:
                    continue
                sc_rt = gain * 100 + (30 if obs.tour == 7 else 0)
                if sc_rt > best_sc_rt:
                    best_sc_rt = sc_rt
                    best_root = opt
            return best_root

        if dtype == DEC_ORDRE_CONSTRUCTION_3_1:
            best_slot = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, slot_idx in enumerate(opts):
                tid, _, _ = obs.lisiere_tile_info(int(slot_idx))
                fam, _, _ = SYNERGY_META[tid]
                prio = 3 if fam == FAMILLE_REVE else (2 if fam == FAMILLE_CROISSANCE else 1)
                if prio > best_sc:
                    best_sc = prio
                    best_tb = -1
                    best_idx = idx
                    best_slot = slot_idx
                elif prio == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_slot = slot_idx
            return best_slot

        if dtype == DEC_CHOIX_CASE_GARDIEN:
            has_ins_p = cfg.has_insectes_peuple
            best_case = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, c_num in enumerate(opts):
                c_int = int(c_num)
                if c_int == TRIG_PARADE:
                    w = 65
                elif c_int == TRIG_INSECTE:
                    w = 55 if has_ins_p else 15
                elif c_int == TRIG_PIEGEAGE:
                    w = 50
                elif c_int == TRIG_SABOTAGE:
                    w = 45
                elif c_int == TRIG_REVE:
                    w = 40 if cfg.total_reves_partie > 0 else 15
                elif c_int == TRIG_ALERTE:
                    w = 35
                else:
                    w = 25
                if w > best_sc:
                    best_sc = w
                    best_tb = -1
                    best_idx = idx
                    best_case = c_num
                elif w == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_case = c_num
            return best_case

        if dtype == DEC_PLACEMENT_NID_3_1:
            best_nid_pos = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, (r, p) in enumerate(opts):
                sc = int(p) * 100 + obs.parcel_arbres(int(r), int(p))
                if sc > best_sc:
                    best_sc = sc
                    best_tb = -1
                    best_idx = idx
                    best_nid_pos = (r, p)
                elif sc == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_nid_pos = (r, p)
            return best_nid_pos

        if dtype == DEC_LIBERATION_BATISSEUR_3_1:
            m_mask = _active_machine_mask(obs)
            best_lib = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, opt in enumerate(opts):
                _, _, r, p = opt
                has_m = bool(m_mask & (1 << (int(r) * MAX_P + (int(p) - 1))))
                sc = 100 if has_m else 50
                if sc > best_sc:
                    best_sc = sc
                    best_tb = -1
                    best_idx = idx
                    best_lib = opt
                elif sc == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_lib = opt
            return best_lib

        if dtype == DEC_LIBERATION_DEPOT_3_1:
            m_mask = _active_machine_mask(obs)
            best_dep = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, opt in enumerate(opts):
                r_d, p_d = int(opt[0]), int(opt[1])
                has_m = bool(m_mask & (1 << (r_d * MAX_P + (p_d - 1))))
                sc = (120 if has_m else 50) + obs.parcel_arbres(r_d, p_d) * 15
                if sc > best_sc:
                    best_sc = sc
                    best_tb = -1
                    best_idx = idx
                    best_dep = opt
                elif sc == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_dep = opt
            return best_dep

        if dtype == DEC_DEPLOIEMENT_NID_4_2:
            nid_r = int(decision.context.get("ray", 0))
            nid_p = int(decision.context.get("p", 1))
            m_mask = _active_machine_mask(obs)
            best_mv = opts[0]
            best_sc = -1
            best_tb = -1
            best_idx = 0
            for idx, mv in enumerate(opts):
                mk = mv[0]
                sc = 50
                if mk == "BUG":
                    t_code, t_bugs = obs.tactique_code_bugs(int(mv[1]) - 1)
                    sc = 420 if (is_tactique_code(t_code) and t_bugs == 0) else 220
                elif mk == "FORET":
                    dst_r, dst_p = int(mv[1]), int(mv[2])
                    if m_mask & (1 << (dst_r * MAX_P + (dst_p - 1))):
                        sc = 320
                    elif dst_r == nid_r and dst_p == nid_p and obs.parcel_insectes(nid_r, nid_p) < 2:
                        sc = 280
                    else:
                        sc = 120

                if sc > best_sc:
                    best_sc = sc
                    best_tb = -1
                    best_idx = idx
                    best_mv = mv
                elif sc == best_sc:
                    if best_tb < 0:
                        best_tb = _tiebreak_u64(cfg, obs, best_idx)
                    tb = _tiebreak_u64(cfg, obs, idx)
                    if tb > best_tb:
                        best_tb = tb
                        best_idx = idx
                        best_mv = mv
            return best_mv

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
    drew_sab = own_hand.card is None or own_hand.card in (CARD_SABOTAGE, CARD_ECAILLE)
    t_mask, m_mask = _compute_threat_and_machine_masks(obs, cfg, own_hand)
    return float(
        _score_defender_target(obs, cfg, target, t_mask, m_mask, own_hand, drew_sab, is_first_defender)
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
                f"step={state.step}, continuation={state._continuation!r}, "
                f"state_hex={state.raw_used_bytes().hex()}"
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
