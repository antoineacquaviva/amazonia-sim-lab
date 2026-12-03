"""Croyance bayésienne isolée, Ticks discrets 1..3 et révision muette 2.2 v7.0 (stdlib PyPy 3.11)."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from engine.core_engine import (
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_VIGIE_2,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    advance_step2_to_2_2,
    apply_mammifere_duel_choice,
    apply_oiseau_vigie_choice,
    apply_step2_def1,
    apply_step2_def2,
    clear_step2_pending_wait,
    finish_step2_to_3_1,
    list_legal_targets,
)
from engine.primitives import DecisionRequest
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    BONUS_DRAW_1D6,
    BONUS_DRAW_NONE,
    BONUS_SEAT,
    CARD_ECAILLE,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_NONE,
    CHAMAN_TAMBOUR,
    DEPOT_CAP,
    DUEL_DEFI,
    DUEL_NONE,
    DUEL_TERRITOIRE_TENU,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    NUM_PARCELS,
    PATRON_EXTRA_SEAT,
    PIEGE_ACTIF,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_2_REVEAL,
    SYNERGY_META,
    TRACK_LEN,
    VIGIE_KIND_RANK,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    HandObs,
    PlayerObservation,
    ignores_blue_in_charge_mode,
    is_eveil_rooted_mode,
    is_reve_code,
    is_tactique_charge,
    is_tactique_code,
    is_v7_4_early_end_mode,
    machine_card_code,
    machine_threat_key_3_2,
    resolve_reve_rank_cancellations,
    unpack_machine_card,
)

__all__ = (
    "BeliefSummary",
    "BlindParaventObservation",
    "DecisionCallback",
    "HeldAwareScorer",
    "ObsProvider",
    "OpenPreRevealSummary",
    "TargetFilter",
    "TargetScorer",
    "any_tile_text_active",
    "build_belief_summary",
    "compute_private_urgency",
    "extract_open_pre_reveal_attacks",
    "is_r7_active_at_rank_obs",
    "is_r8_charge_at_rank_obs",
    "is_tile_text_active",
    "make_blind_observation",
    "order_seats_by_tick_and_urgency",
    "resolve_step2_2_from_state",
    "resolve_step2_full_with_ticks",
    "resolve_tactique_targets_obs",
    "select_best_vigie_target",
    "select_humain_chaman_2_1",
    "softmax_select_index",
)

# Loi exacte de M = min(D1, D2) sur 2D6 équilibrés : P(M = k) = (13 - 2k) / 36 pour k = 1..6
_MIN_2D6_PROBS: tuple[float, ...] = (
    11.0 / 36.0,
    9.0 / 36.0,
    7.0 / 36.0,
    5.0 / 36.0,
    3.0 / 36.0,
    1.0 / 36.0,
)
_UNIFORM_1D6_PROBS: tuple[float, ...] = (1.0 / 6.0,) * 6
_MAX_2D6_PROBS: tuple[float, ...] = (
    1.0 / 36.0,
    3.0 / 36.0,
    5.0 / 36.0,
    7.0 / 36.0,
    9.0 / 36.0,
    11.0 / 36.0,
)

TargetScorer = Callable[[PlayerObservation, GameConfig, "BeliefSummary", tuple[Any, ...], bool], float]
TargetFilter = Callable[[tuple[Any, ...], bool], bool]
DecisionCallback = Callable[[GameState, DecisionRequest, Any], None]
ObsProvider = Callable[[GameState, int], PlayerObservation]


class BlindParaventObservation:
    """Vue aveugle sur tous les paravents (y compris le sien) avant l'ouverture 3.2 (zéro accès _buf/_snap)."""

    __slots__ = ("_inner", "_own_has_card", "observer_seat")

    def __init__(self, inner: PlayerObservation, own_has_card: bool | None = None) -> None:
        self._inner: PlayerObservation = inner
        self._own_has_card: bool = (
            inner.hand_of(inner.observer_seat).has_card if own_has_card is None else own_has_card
        )
        self.observer_seat: int = inner.observer_seat

    def __eq__(self, other: object) -> bool:
        if isinstance(other, BlindParaventObservation):
            return self._inner == other._inner and self._own_has_card == other._own_has_card
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self._inner, self._own_has_card))

    def hand_of(self, seat: int) -> HandObs:
        if not self._inner.paravents_ouverts and seat == self.observer_seat:
            return HandObs(self._own_has_card, None, None, None, None, None)
        return self._inner.hand_of(seat)

    @property
    def hands(self) -> tuple[HandObs, ...]:
        return tuple(self.hand_of(s) for s in range(self._inner.n_players))

    @property
    def oiseau_chose_d2(self) -> bool:
        if not self._inner.paravents_ouverts:
            return False
        return self._inner.oiseau_chose_d2

    def discarded_die_of(self, seat: int) -> int | None:
        if not self._inner.paravents_ouverts:
            return None
        return self._inner.discarded_die_of(seat)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)


def make_blind_observation(state: GameState, seat: int) -> PlayerObservation:
    """Construit une observation physiquement purgée de tous les paravents (y compris `seat`) avant 3.2."""
    if state.paravents_ouverts:
        return state.get_observation(seat)
    orig_hand = state.get_player_hand(seat)
    orig_o = state.get_oiseau_chose_d2()
    own_has_card = orig_hand[0] != CARD_NONE
    state.set_player_hand(seat, CARD_NONE, 0, 0, 0, 0)
    state.set_oiseau_chose_d2(False)
    try:
        inner = state.get_observation(seat)
    finally:
        state.set_player_hand(seat, *orig_hand)
        state.set_oiseau_chose_d2(orig_o)
    return BlindParaventObservation(inner, own_has_card)  # type: ignore[return-value]


def is_tile_text_active(cfg: GameConfig, tile_id: str | None) -> bool:
    """Vrai si `tile_id` a son pouvoir texte actif (Mode >= 3 et profil non `NEUTRE`)."""
    if cfg.mode < 3 or not tile_id:
        return False
    return cfg.profile_for_slot(tile_id) is not None


def any_tile_text_active(cfg: GameConfig, tile_ids: tuple[str, ...] | None = None) -> bool:
    """Vrai si au moins une tuile en jeu (`cfg.lisiere_slots` ou `tile_ids`) possède un texte actif."""
    if cfg.mode < 3:
        return False
    slots = tile_ids if tile_ids is not None else cfg.lisiere_slots
    return any(cfg.profile_for_slot(tid) is not None for tid in slots)


@runtime_checkable
class HeldAwareScorer(Protocol):
    retreat_orphans: bool

    def __call__(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        target: tuple[Any, ...],
        is_first_defender: bool,
    ) -> float: ...

    def held_score(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        cur_spot: tuple[Any, ...],
    ) -> float: ...


@dataclass(frozen=True, slots=True)
class BeliefSummary:
    """Résumé bayésien calculé exclusivement depuis PlayerObservation (zéro fuite _buf)."""

    p_neighbor_sabotage: float
    drew_sabotage_or_none: bool
    own_machine_cancelled_by_reve: bool
    parcel_strike_prob: tuple[float, ...]
    parcel_expected_seuil: tuple[float, ...]
    parcel_bulldo_prob: tuple[float, ...]
    reve_open_prob_by_rank: tuple[float, ...]
    coop_lisiere_signals: int
    coop_furtivite_signals: int
    parcel_charge_prob: tuple[float, ...] = ()
    own_machine_cancel_prob: float = 0.0
    coop_depot_signals: int = 0
    ray_inspection_prob: tuple[float, ...] = ()


def _next_non_razed_obs(obs: PlayerObservation, p_max: int, r: int, from_p: int) -> int | None:
    for p_cand in range(from_p + 1, p_max + 1):
        if not obs.is_route(r, p_cand):
            return p_cand
    return None


def _prev_non_razed_obs(obs: PlayerObservation, r: int, from_p: int) -> int | None:
    for p_cand in range(from_p - 1, 0, -1):
        if not obs.is_route(r, p_cand):
            return p_cand
    return None


def is_r7_active_at_rank_obs(obs: PlayerObservation, cfg: GameConfig, rank_1_6: int) -> bool:
    """Vrai si R7 (Le Curupira) siège activement au rang `rank_1_6` (Recul 1 avant frappe + 0 avancée)."""
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return False
    return is_tile_text_active(cfg, "R7") and obs.reve_at_case(rank_1_6) == 7


def is_r8_charge_at_rank_obs(obs: PlayerObservation, cfg: GameConfig, rank_1_6: int) -> bool:
    """Vrai si R8 (La Boiúna) siège au rang `rank_1_6` ou sur un rang adjacent ±1 (Assaut → Charge)."""
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return False
    if not is_tile_text_active(cfg, "R8"):
        return False
    for r_chk in range(1, TRACK_LEN + 1):
        if obs.reve_at_case(r_chk) == 8:
            return abs(rank_1_6 - r_chk) <= 1
    return False


def resolve_tactique_targets_obs(
    obs: PlayerObservation,
    cfg: GameConfig,
    ray: int,
    pos_m: int,
    t_code: int,
) -> tuple[int, ...]:
    """Résout les parcelles visées par `(ray, pos_m)` au rang `t_code` depuis `PlayerObservation`.

    Respecte `cfg.tactique_spec(t_code)` (Profils A/B/C), saut radial des Routes,
    et en v7.0 le pré-recul `R7` (Le Curupira recule d'1 parcelle avant sa frappe).
    """
    if pos_m <= 0 or not is_tactique_code(t_code):
        return ()
    spec = cfg.tactique_spec(t_code)
    eff_pos = pos_m
    if is_r7_active_at_rank_obs(obs, cfg, t_code):
        p_prev = _prev_non_razed_obs(obs, ray, pos_m)
        if p_prev is not None:
            eff_pos = p_prev
    out: list[int] = []
    for c_kind in spec.cibles:
        if c_kind == "SUR_PLACE":
            if not obs.is_route(ray, eff_pos):
                out.append(eff_pos)
        elif c_kind == "DEVANT":
            p_tgt = _next_non_razed_obs(obs, cfg.p_max, ray, eff_pos)
            if p_tgt is not None:
                out.append(p_tgt)
        elif c_kind == "DERRIERE":
            p_back = _prev_non_razed_obs(obs, ray, eff_pos)
            if p_back is not None:
                out.append(p_back)
    return tuple(out)


def _machine_effective_tokens_obs(
    machines: tuple[Any, ...], r: int, m_type: int
) -> tuple[int, int]:
    """Jetons physiques (rouges, bleus) de la machine."""
    m_self = machines[r * 2 + m_type]
    return m_self.rouges, m_self.bleus


def _prob_at_least_k(probs: list[float], k: int) -> float:
    """Probabilité exacte P(sum X_i >= k) pour des Bernoulli indépendantes X_i ~ Bern(p_i)."""
    if k <= 0:
        return 1.0
    if not probs or len(probs) < k:
        return 0.0
    dp = [0.0] * (k + 1)
    dp[0] = 1.0
    for p_raw in probs:
        p = max(0.0, min(1.0, p_raw))
        if p <= 0.0:
            continue
        q = 1.0 - p
        dp[k] = dp[k] + dp[k - 1] * p
        for j in range(k - 1, 0, -1):
            dp[j] = dp[j] * q + dp[j - 1] * p
        dp[0] *= q
    return max(0.0, min(1.0, dp[k]))


def _prob_unseen_beats_known(
    unseen_key4: tuple[int, int, int, int],
    known_key4: tuple[int, int, int, int],
    known_seat: int,
    unknown_seats: list[int],
) -> float:
    """Probabilité qu'une machine adverse inconnue batte une machine connue selon `machine_threat_key_3_2`."""
    if unseen_key4 > known_key4:
        return 1.0
    if unseen_key4 < known_key4:
        return 0.0
    if not unknown_seats:
        return 0.0
    wins = sum(1 for s_u in unknown_seats if s_u < known_seat)
    return wins / len(unknown_seats)


@dataclass(frozen=True, slots=True)
class OpenPreRevealSummary:
    """Décomposition exacte des attaques connues et du sac restant en paravents ouverts pré-3.2."""

    entries_by_rank: tuple[tuple[tuple[int, int, int, int, int, int, int], ...], ...]
    remaining_bag_after_cas_a: tuple[int, ...]
    insp_prob: tuple[float, ...]
    patron_drawer_seat: int | None
    own_altered_cancelled: bool


def extract_open_pre_reveal_attacks(
    obs: PlayerObservation, cfg: GameConfig
) -> OpenPreRevealSummary:
    """Résout exactement les mains ouvertes 0..N-1, Le Patron (Cas A/B) et le sac restant avant 3.2."""
    n = obs.n_players
    own_seat = obs.observer_seat
    remaining_bag: list[int] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            _, st = obs.machine_pos_status(r, mt)
            if st == MACHINE_STATUS_NORMAL:
                remaining_bag.append(machine_card_code(r, mt))
    remaining_bag.extend([CARD_SABOTAGE] * obs.sabotage_deck_count)
    remaining_bag.extend([CARD_ECAILLE] * obs.ecaille_deck_count)
    if cfg.patron_enabled:
        remaining_bag.append(CARD_PATRON)

    entries_by_rank: list[list[tuple[int, int, int, int, int, int, int]]] = [
        [] for _ in range(TRACK_LEN)
    ]
    patron_seat: int | None = None
    own_altered_cancelled = False

    for s in range(n):
        h = obs.hand_of(s)
        if not h.has_card or h.card is None or h.card == CARD_NONE:
            continue
        if h.card in remaining_bag:
            remaining_bag.remove(h.card)
        if cfg.patron_enabled and h.card == CARD_PATRON:
            patron_seat = s
            continue
        if 1 <= h.card <= 2 * n:
            r_m, mt_m = unpack_machine_card(h.card)
            pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
            if st_m != MACHINE_STATUS_NORMAL or pos_m <= 0:
                continue
            if (
                obs.machine_is_etouffee(r_m, mt_m)
                or obs.machine_attacked_this_turn(r_m, mt_m)
                or obs.machine_has_alteration(r_m, mt_m)
            ):
                if s == own_seat:
                    own_altered_cancelled = True
                continue
            eff_rk = (
                h.bound_tactique
                if (h.bound_tactique is not None and 1 <= h.bound_tactique <= TRACK_LEN)
                else (h.lecture_m or 0)
            )
            if 1 <= eff_rk <= TRACK_LEN:
                eff_red_m = obs.machine_effective_rouges(r_m, mt_m)
                entries_by_rank[eff_rk - 1].append(
                    (s, h.card, r_m, mt_m, pos_m, st_m, eff_red_m)
                )

    insp_prob = [0.0] * n
    if cfg.patron_enabled and patron_seat is not None:
        insp_prob[patron_seat] = 1.0
        hp = obs.hand_of(patron_seat)
        d_max = max(hp.d1 or 1, hp.d2 or 1)
        d_min = min(hp.d1 or 1, hp.d2 or 1)
        c_ab = machine_card_code(patron_seat, MACHINE_ABATTEUSE)
        c_bu = machine_card_code(patron_seat, MACHINE_BULLDOZER)
        ab_ext = c_ab in remaining_bag
        if ab_ext:
            remaining_bag.remove(c_ab)
        bu_ext = c_bu in remaining_bag
        if bu_ext:
            remaining_bag.remove(c_bu)

        def _append_patron_ext(seat_slot: int, card_c: int, mt_e: int, rk_1_6: int) -> None:
            if not (1 <= rk_1_6 <= TRACK_LEN):
                return
            pos_e, st_e = obs.machine_pos_status(patron_seat, mt_e)
            if st_e != MACHINE_STATUS_NORMAL or pos_e <= 0:
                return
            if obs.machine_has_alteration(patron_seat, mt_e):
                return
            red_e = obs.machine_effective_rouges(patron_seat, mt_e)
            entries_by_rank[rk_1_6 - 1].append(
                (seat_slot, card_c, patron_seat, mt_e, pos_e, st_e, red_e)
            )

        if ab_ext and bu_ext:
            _append_patron_ext(patron_seat, c_ab, MACHINE_ABATTEUSE, d_max)
            _append_patron_ext(PATRON_EXTRA_SEAT, c_bu, MACHINE_BULLDOZER, d_min)
        elif ab_ext:
            _append_patron_ext(patron_seat, c_ab, MACHINE_ABATTEUSE, d_max)
        elif bu_ext:
            _append_patron_ext(patron_seat, c_bu, MACHINE_BULLDOZER, d_max)
    elif (
        cfg.patron_enabled
        and cfg.bonus_draw_mode != BONUS_DRAW_NONE
        and remaining_bag
        and CARD_PATRON in remaining_bag
    ):
        p_case_b = 1.0 / float(len(remaining_bag))
        for r_i in range(n):
            insp_prob[r_i] = p_case_b

    return OpenPreRevealSummary(
        entries_by_rank=tuple(tuple(x) for x in entries_by_rank),
        remaining_bag_after_cas_a=tuple(remaining_bag),
        insp_prob=tuple(insp_prob),
        patron_drawer_seat=patron_seat,
        own_altered_cancelled=own_altered_cancelled,
    )


_BELIEF_CACHE_CAP: int = 256
_BELIEF_CACHE: dict[tuple[Any, GameConfig, bool], BeliefSummary] = {}


def build_belief_summary(
    obs: PlayerObservation,
    cfg: GameConfig,
    *,
    infer_ally_signals: bool = True,
) -> BeliefSummary:
    """Infère la carte bayésienne des menaces et signaux uniquement depuis `obs` (mémoïsée)."""
    cache_key = (obs, cfg, bool(infer_ally_signals))
    cached = _BELIEF_CACHE.get(cache_key)
    if cached is not None:
        return cached
    res = _compute_belief_summary_uncached(obs, cfg, infer_ally_signals=infer_ally_signals)
    if len(_BELIEF_CACHE) >= _BELIEF_CACHE_CAP:
        _BELIEF_CACHE.clear()
    _BELIEF_CACHE[cache_key] = res
    return res


def _compute_belief_summary_uncached(
    obs: PlayerObservation,
    cfg: GameConfig,
    *,
    infer_ally_signals: bool = True,
) -> BeliefSummary:
    """Calcul complet non mémoïsé de `BeliefSummary` exclusivement depuis `obs`."""
    n = obs.n_players
    p_max = cfg.p_max
    own_seat = obs.observer_seat
    own_hand = obs.hand_of(own_seat)
    machines = obs.machines

    drew_sab = (not own_hand.has_card) or (own_hand.card in (CARD_SABOTAGE, CARD_ECAILLE))
    own_cancelled = False
    own_cancel_prob = 0.0

    strike_prob = [0.0] * NUM_PARCELS
    seuil_sum = [0.0] * NUM_PARCELS
    seuil_w = [0.0] * NUM_PARCELS
    bulldo_prob = [0.0] * NUM_PARCELS
    charge_prob = [0.0] * NUM_PARCELS
    reve_prob = [0.0] * TRACK_LEN

    # Signaux coopératifs ALLIÉS (excluant strictement les propres pions de `own_seat`)
    own_l1 = obs.player_def1_lisiere_slot(own_seat)
    own_l2 = obs.player_def2_lisiere_slot(own_seat)
    lis_signals = 0
    if obs.mode >= 2:
        for slot_idx in range(2 * n):
            _, st_l, nb_c = obs.lisiere_tile_info(slot_idx)
            own_on_slot = (1 if own_l1 == slot_idx else 0) + (1 if own_l2 == slot_idx else 0)
            if cfg.can_place_defender_on_lisiere_status(st_l) and nb_c == 1 and own_on_slot == 0:
                lis_signals += 1

    own_on_depot = (1 if obs.player_def1_on_depot(own_seat) else 0) + (
        1 if obs.player_def2_on_depot(own_seat) else 0
    )
    depot_signals = (
        1
        if (
            obs.depot_sabotage_stock > 0
            and obs.depot_total_occupancy == 1
            and own_on_depot == 0
        )
        else 0
    )

    v_act, v_kind, v_idx, _ = obs.vigie_signal
    seat_o = cfg.seat_of_peuple("O")
    ignore_blue_chg = ignores_blue_in_charge_mode(cfg.charge_mode)

    def _add_strike(
        r: int,
        m_type: int,
        target_p: int,
        mod_seuil: int,
        prob: float,
        *,
        is_charge: bool = False,
        gains_charge_red: bool | None = None,
    ) -> None:
        if prob <= 0.0 or obs.is_route(r, target_p):
            return
        idx = r * MAX_P + (target_p - 1)
        rouges, bleus = _machine_effective_tokens_obs(machines, r, m_type)
        if is_charge:
            rouges = 0
            if ignore_blue_chg:
                bleus = 0
        base_s = cfg.seuil_base_parcel(target_p)
        s_eff = float(max(1, base_s + rouges - bleus + mod_seuil))
        strike_prob[idx] = min(2.5, strike_prob[idx] + prob)
        seuil_sum[idx] += prob * s_eff
        seuil_w[idx] += prob
        if m_type == MACHINE_BULLDOZER:
            bulldo_prob[idx] = min(1.0, bulldo_prob[idx] + prob)
        eff_chg_gain = is_charge if gains_charge_red is None else gains_charge_red
        if eff_chg_gain:
            charge_prob[idx] = min(2.0, charge_prob[idx] + prob)

    def _add_tactique_strikes(r: int, m_type: int, pos_m: int, t_code: int, prob: float) -> None:
        if prob <= 0.0 or not is_tactique_code(t_code):
            return
        spec = cfg.tactique_spec(t_code)
        chg = is_tactique_charge(t_code, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, t_code)
        for tp in resolve_tactique_targets_obs(obs, cfg, r, pos_m, t_code):
            _add_strike(
                r, m_type, tp, spec.mod_seuil, prob, is_charge=chg, gains_charge_red=chg
            )

    # 1. Machines en Ratissage : certitude publique (ASSAUT permanent : SUR_PLACE)
    normal_deck_machines: list[tuple[int, int, int]] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st = obs.machine_pos_status(r, mt)
            if st == MACHINE_STATUS_RETIRED or pos == 0:
                continue
            if st == MACHINE_STATUS_RATISSAGE:
                if not obs.machine_is_etouffee(r, mt) and not obs.machine_attacked_this_turn(r, mt):
                    _add_strike(r, mt, pos, 0, 1.0, is_charge=False)
            elif st == MACHINE_STATUS_NORMAL:
                normal_deck_machines.append((machine_card_code(r, mt), r, mt))

    # 2a. Paravents ouverts AVANT la révélation 3.2 (Régime B / B2_OPEN) : résolution exacte
    #     incluant les Altérations pré-3.2, Le Patron (Cas A / Cas B) et la pioche BONUS_SEAT du sac restant.
    if obs.paravents_ouverts and obs.step < STEP_3_2_REVEAL:
        open_pre = extract_open_pre_reveal_attacks(obs, cfg)
        p_sab_post = 0.0
        insp_prob = list(open_pre.insp_prob)
        if open_pre.own_altered_cancelled:
            own_cancelled = True
            own_cancel_prob = 1.0

        for rank_idx in range(TRACK_LEN):
            entries_open = open_pre.entries_by_rank[rank_idx]
            if not entries_open:
                continue
            case_1_6 = rank_idx + 1
            t_code, _ = obs.tactique_code_bugs(rank_idx)
            if is_reve_code(t_code):
                reve_prob[rank_idx] = 1.0
                n_def_r = obs.reve_activation_defenders(case_1_6)
                cancelled_seats = resolve_reve_rank_cancellations(
                    [(e[0], e[4], e[5], e[6]) for e in entries_open],
                    n_def_r,
                )
                for s_e, _c_e, r_m, mt_m, pos_m, _st_m, _red_m in entries_open:
                    if s_e in cancelled_seats:
                        if s_e == own_seat:
                            own_cancelled = True
                            own_cancel_prob = 1.0
                        continue
                    _add_tactique_strikes(r_m, mt_m, pos_m, case_1_6, 1.0)
            else:
                for _s_e, _c_e, r_m, mt_m, pos_m, _st_m, _red_m in entries_open:
                    _add_tactique_strikes(r_m, mt_m, pos_m, t_code, 1.0)

        rem_bag = open_pre.remaining_bag_after_cas_a
        if cfg.bonus_draw_mode != BONUS_DRAW_NONE and rem_bag:
            inv_bag = 1.0 / float(len(rem_bag))
            bonus_rk_probs = (
                _UNIFORM_1D6_PROBS if cfg.bonus_draw_mode == BONUS_DRAW_1D6 else _MAX_2D6_PROBS
            )
            for c_b in rem_bag:
                if not (1 <= c_b <= 2 * n):
                    continue
                r_b, mt_b = unpack_machine_card(c_b)
                pos_b, st_b = obs.machine_pos_status(r_b, mt_b)
                if (
                    st_b != MACHINE_STATUS_NORMAL
                    or pos_b <= 0
                    or obs.machine_has_alteration(r_b, mt_b)
                ):
                    continue
                for rank_idx in range(TRACK_LEN):
                    p_b_rk = inv_bag * bonus_rk_probs[rank_idx]
                    case_1_6 = rank_idx + 1
                    t_code, _ = obs.tactique_code_bugs(rank_idx)
                    if is_reve_code(t_code):
                        reve_prob[rank_idx] = 1.0 - (1.0 - reve_prob[rank_idx]) * (1.0 - p_b_rk)
                        n_def_r = obs.reve_activation_defenders(case_1_6)
                        if n_def_r > len(open_pre.entries_by_rank[rank_idx]):
                            continue
                        _add_tactique_strikes(r_b, mt_b, pos_b, case_1_6, p_b_rk)
                    else:
                        _add_tactique_strikes(r_b, mt_b, pos_b, t_code, p_b_rk)
    else:
        # 2b. Collecte standard des mains visibles et inconnues (paravents fermés ou >= 3.2)
        known_machine_cards: set[int] = set()
        known_sabotages = 0
        unknown_seats: list[int] = []
        known_by_rank: list[list[tuple[int, int, int, int, int, int, int]]] = [
            [] for _ in range(TRACK_LEN)
        ]

        for s in obs.iter_hand_seats():
            h = obs.hand_of(s)
            if not h.has_card:
                continue
            if h.card is None:
                unknown_seats.append(s)
                continue
            if h.card in (CARD_SABOTAGE, CARD_ECAILLE):
                known_sabotages += 1
                continue
            if 1 <= h.card <= 2 * n:
                known_machine_cards.add(h.card)
                r_m, mt_m = unpack_machine_card(h.card)
                pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
                if st_m != MACHINE_STATUS_NORMAL or pos_m <= 0:
                    continue
                if obs.machine_is_etouffee(r_m, mt_m) or obs.machine_attacked_this_turn(r_m, mt_m):
                    if s == own_seat:
                        own_cancelled = True
                        own_cancel_prob = 1.0
                    continue
                if obs.paravents_ouverts and obs.step > STEP_3_2_REVEAL:
                    b_rk = h.bound_tactique or 0
                    if not (1 <= b_rk <= TRACK_LEN):
                        if s == own_seat:
                            own_cancelled = True
                            own_cancel_prob = 1.0
                        continue
                    eff_rk = b_rk
                else:
                    eff_rk = (
                        h.bound_tactique
                        if (h.bound_tactique is not None and 1 <= h.bound_tactique <= TRACK_LEN)
                        else (h.lecture_m or 0)
                    )
                if 1 <= eff_rk <= TRACK_LEN:
                    eff_red_m = obs.machine_effective_rouges(r_m, mt_m)
                    known_by_rank[eff_rk - 1].append(
                        (s, h.card, r_m, mt_m, pos_m, st_m, eff_red_m)
                    )

        unknown_holders = len(unknown_seats)
        insp_prob = [0.0] * n
        bonus_in_unknown_seats = BONUS_SEAT in unknown_seats
        has_bonus_unknown = cfg.bonus_draw_mode != BONUS_DRAW_NONE and (
            bonus_in_unknown_seats
            or (not obs.paravents_ouverts and cfg.patron_enabled and obs.deck_remaining_count > 0)
        )

        # 3. Paravents ouverts (>= 3.2) : résolution exacte
        if obs.paravents_ouverts or (unknown_holders == 0 and not has_bonus_unknown):
            p_sab_post = 0.0
            if cfg.patron_enabled:
                for r_i in range(n):
                    if obs.is_ray_under_patron_inspection(r_i):
                        insp_prob[r_i] = 1.0
            for rank_idx in range(TRACK_LEN):
                entries = known_by_rank[rank_idx]
                if not entries:
                    continue
                case_1_6 = rank_idx + 1
                t_code, _ = obs.tactique_code_bugs(rank_idx)
                if is_reve_code(t_code):
                    reve_prob[rank_idx] = 1.0
                    if obs.step <= STEP_3_2_REVEAL:
                        n_def_r = obs.reve_activation_defenders(case_1_6)
                        cancelled_seats = resolve_reve_rank_cancellations(
                            [(e[0], e[4], e[5], e[6]) for e in entries],
                            n_def_r,
                        )
                    else:
                        cancelled_seats = set()
                    for s_e, _c_e, r_m, mt_m, pos_m, _st_m, _red_m in entries:
                        if s_e in cancelled_seats:
                            if s_e == own_seat:
                                own_cancelled = True
                                own_cancel_prob = 1.0
                            continue
                        _add_tactique_strikes(r_m, mt_m, pos_m, case_1_6, 1.0)
                else:
                    for _s_e, _c_e, r_m, mt_m, pos_m, _st_m, _red_m in entries:
                        _add_tactique_strikes(r_m, mt_m, pos_m, t_code, 1.0)
        else:
            # 4. Paravents fermés : loi bayésienne des mains adverses (+ pioche bonus & Le Patron éventuels)
            unseen_machines = [
                item for item in normal_deck_machines if item[0] not in known_machine_cards
            ]
            m_rem = len(unseen_machines)
            sab_rem = max(0, obs.sabotage_deck_count + obs.ecaille_deck_count - known_sabotages)
            own_drew_patron = cfg.patron_enabled and own_hand.card == CARD_PATRON
            patron_rem = 1 if (cfg.patron_enabled and not own_drew_patron) else 0
            denom = max(1, m_rem + sab_rem + patron_rem)
            p_sab_prior = sab_rem / denom

            coop_evidence = min(3, lis_signals + depot_signals) if infer_ally_signals else 0
            if p_sab_prior > 0.0 and coop_evidence > 0:
                lr = 1.0 + 0.25 * coop_evidence
                odds = (p_sab_prior / max(1e-6, 1.0 - p_sab_prior)) * lr
                p_sab_post = odds / (1.0 + odds)
            else:
                p_sab_post = p_sab_prior

            player_unknown_cnt = unknown_holders - (1 if bonus_in_unknown_seats else 0)
            expected_player_draws = player_unknown_cnt * (1.0 - p_sab_post)
            expected_bonus_draws = (
                (float(m_rem) / float(denom))
                if (has_bonus_unknown and patron_rem > 0)
                else ((1.0 - p_sab_prior) if has_bonus_unknown else 0.0)
            )
            expected_active_draws = (
                expected_player_draws + expected_bonus_draws
                if has_bonus_unknown
                else expected_player_draws
            )
            bonus_rk_probs = (
                _UNIFORM_1D6_PROBS if cfg.bonus_draw_mode == BONUS_DRAW_1D6 else _MAX_2D6_PROBS
            )

            # Inférence d'inspection Le Patron (v7.3) et extraction ciblée Cas A sous le paravent de own_seat
            if cfg.patron_enabled:
                if own_drew_patron:
                    insp_prob[own_seat] = 1.0
                    d_hi = max(own_hand.d1 or 1, own_hand.d2 or 1)
                    d_lo = min(own_hand.d1 or 1, own_hand.d2 or 1)
                    bag_pool_tot = max(1, player_unknown_cnt + obs.deck_remaining_count)
                    p_in_bag = min(1.0, float(obs.deck_remaining_count) / float(bag_pool_tot))
                    own_norm_mts: list[tuple[int, int]] = []
                    for mt_p in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                        pos_p, st_p = obs.machine_pos_status(own_seat, mt_p)
                        if st_p == MACHINE_STATUS_NORMAL and pos_p > 0:
                            own_norm_mts.append((mt_p, pos_p))

                    def _patron_rank_exec_prob(rk_1_6: int) -> tuple[int, float]:
                        tc_p, _ = obs.tactique_code_bugs(rk_1_6 - 1)
                        if is_reve_code(tc_p):
                            reve_prob[rk_1_6 - 1] = 1.0 - (1.0 - reve_prob[rk_1_6 - 1]) * (
                                1.0 - p_in_bag
                            )
                            ndef_p = obs.reve_activation_defenders(rk_1_6)
                            if ndef_p >= 2:
                                return rk_1_6, 0.0
                            if ndef_p == 1:
                                return rk_1_6, 0.25
                            return rk_1_6, 1.0
                        return tc_p, 1.0

                    if len(own_norm_mts) == 1:
                        mt0, pos0 = own_norm_mts[0]
                        if not obs.machine_has_alteration(own_seat, mt0) and p_in_bag > 0.0:
                            eff_tc0, p_ex0 = _patron_rank_exec_prob(d_hi)
                            _add_tactique_strikes(own_seat, mt0, pos0, eff_tc0, p_in_bag * p_ex0)
                    elif len(own_norm_mts) == 2:
                        (mt_a, pos_a), (mt_b, pos_b) = own_norm_mts[0], own_norm_mts[1]
                        if not obs.machine_has_alteration(own_seat, mt_a) and p_in_bag > 0.0:
                            eff_tca, p_exa = _patron_rank_exec_prob(d_hi)
                            _add_tactique_strikes(own_seat, mt_a, pos_a, eff_tca, p_in_bag * p_exa)
                        if not obs.machine_has_alteration(own_seat, mt_b) and p_in_bag > 0.0:
                            p_both = (
                                p_in_bag
                                * float(max(0, obs.deck_remaining_count - 1))
                                / float(max(1, bag_pool_tot - 1))
                            )
                            p_b_only = max(0.0, p_in_bag - p_both)
                            if p_both > 0.0:
                                eff_tcb_lo, p_exb_lo = _patron_rank_exec_prob(d_lo)
                                _add_tactique_strikes(
                                    own_seat, mt_b, pos_b, eff_tcb_lo, p_both * p_exb_lo
                                )
                            if p_b_only > 0.0:
                                eff_tcb_hi, p_exb_hi = _patron_rank_exec_prob(d_hi)
                                _add_tactique_strikes(
                                    own_seat, mt_b, pos_b, eff_tcb_hi, p_b_only * p_exb_hi
                                )
                else:
                    p_case_b = (1.0 / float(denom)) if has_bonus_unknown else 0.0
                    p_case_a_each = 1.0 / float(denom)
                    for r_i in range(n):
                        p_r = p_case_b
                        if r_i != own_seat and r_i in unknown_seats:
                            p_r = min(1.0, p_r + p_case_a_each)
                        insp_prob[r_i] = p_r

            unseen_info: list[tuple[int, int, int, int, tuple[int, int, int, int], float]] = []
            bonus_card_probs: list[float] = []
            if m_rem > 0 and expected_active_draws > 0.0:
                weights: list[float] = []
                w_total = 0.0
                for _, r_u, mt_u in unseen_machines:
                    if infer_ally_signals:
                        pos_u, _ = obs.machine_pos_status(r_u, mt_u)
                        defs_near = obs.parcel_defenseurs(r_u, pos_u) if pos_u > 0 else 0
                        p_dev_u = _next_non_razed_obs(obs, p_max, r_u, pos_u) if pos_u > 0 else None
                        if p_dev_u is not None:
                            defs_near += obs.parcel_defenseurs(r_u, p_dev_u)
                        if pos_u > 0:
                            p_back_u = _prev_non_razed_obs(obs, r_u, pos_u)
                            if p_back_u is not None:
                                defs_near += obs.parcel_defenseurs(r_u, p_back_u)
                        vigie_boost = (
                            0.55
                            if (
                                v_act
                                and v_kind == VIGIE_KIND_RAY
                                and v_idx == r_u
                                and own_seat != seat_o
                            )
                            else 0.0
                        )
                        w_m = 1.0 + 0.35 * min(2, defs_near) + vigie_boost
                    else:
                        w_m = 1.0
                    weights.append(w_m)
                    w_total += w_m

                denom_bonus_m = (
                    max(
                        1,
                        sum(
                            1
                            for _, r_q, _ in unseen_machines
                            if not (own_drew_patron and r_q == own_seat)
                        ),
                    )
                    if own_drew_patron
                    else m_rem
                )
                for idx_u, (_, r_u, mt_u) in enumerate(unseen_machines):
                    pos_u, st_u = obs.machine_pos_status(r_u, mt_u)
                    if pos_u <= 0 or st_u == MACHINE_STATUS_RETIRED:
                        continue
                    p_card = min(
                        0.95, expected_player_draws * (weights[idx_u] / max(1e-6, w_total))
                    )
                    eff_red_u = obs.machine_effective_rouges(r_u, mt_u)
                    k4_u = (1, 1 if st_u == MACHINE_STATUS_RATISSAGE else 0, eff_red_u, pos_u)
                    unseen_info.append((r_u, mt_u, pos_u, st_u, k4_u, p_card))
                    if has_bonus_unknown:
                        p_b_u = (
                            0.0
                            if (
                                obs.machine_has_alteration(r_u, mt_u)
                                or (own_drew_patron and r_u == own_seat)
                            )
                            else min(0.95, expected_bonus_draws / float(denom_bonus_m))
                        )
                        bonus_card_probs.append(p_b_u)

            # 4a. Résolution des mains connues (ex. own_seat)
            for rank_idx in range(TRACK_LEN):
                entries = known_by_rank[rank_idx]
                if not entries:
                    continue
                case_1_6 = rank_idx + 1
                t_code, _ = obs.tactique_code_bugs(rank_idx)
                if not is_reve_code(t_code):
                    for _s_e, _c_e, r_m, mt_m, pos_m, _st_m, _red_m in entries:
                        _add_tactique_strikes(r_m, mt_m, pos_m, t_code, 1.0)
                    continue

                reve_prob[rank_idx] = 1.0
                n_def_r = obs.reve_activation_defenders(case_1_6)
                p_m_val = _MIN_2D6_PROBS[rank_idx]
                for s_e, _c_e, r_m, mt_m, pos_m, st_m, red_m in entries:
                    if n_def_r <= 0:
                        p_exec_k = 1.0
                    else:
                        my_key = machine_threat_key_3_2(s_e, pos_m, st_m, red_m)
                        known_ahead = sum(
                            1
                            for e2 in entries
                            if e2[0] != s_e
                            and machine_threat_key_3_2(e2[0], e2[4], e2[5], e2[6]) > my_key
                        )
                        rem_def = n_def_r - known_ahead
                        if rem_def <= 0:
                            p_exec_k = 1.0
                        elif rem_def > unknown_holders:
                            p_exec_k = 0.0
                        else:
                            my_key4 = my_key[:4]
                            ahead_probs: list[float] = []
                            for u_i, (_ru, _mtu, _posu, _stu, k4_u, p_card) in enumerate(
                                unseen_info
                            ):
                                p_beat = _prob_unseen_beats_known(
                                    k4_u, my_key4, s_e, unknown_seats
                                )
                                if p_beat > 0.0:
                                    p_hit = p_card * p_m_val
                                    if has_bonus_unknown:
                                        p_hit += bonus_card_probs[u_i] * bonus_rk_probs[rank_idx]
                                    ahead_probs.append(p_hit * p_beat)
                            p_exec_k = _prob_at_least_k(ahead_probs, rem_def)
                    p_cancel_k = 1.0 - p_exec_k
                    if s_e == own_seat:
                        own_cancel_prob = p_cancel_k
                        own_cancelled = p_cancel_k >= 0.5
                    if p_exec_k > 0.0:
                        _add_tactique_strikes(r_m, mt_m, pos_m, case_1_6, p_exec_k)

            # 4b. Résolution des mains inconnues adverses (+ pioche bonus éventuelle)
            if unseen_info:
                rem_unknown_scale = (
                    max(0.0, expected_active_draws - 1.0) / max(1e-6, expected_active_draws)
                    if unknown_holders > 1
                    else 0.0
                )
                for idx_u, (r_u, mt_u, pos_u, _st_u, k4_u, p_card_u) in enumerate(unseen_info):
                    if (
                        has_bonus_unknown
                        and obs.machine_has_alteration(r_u, mt_u)
                        and p_card_u <= 0.0
                    ):
                        continue
                    for rank_idx in range(TRACK_LEN):
                        p_m_val = _MIN_2D6_PROBS[rank_idx]
                        p_joint = p_card_u * p_m_val
                        if has_bonus_unknown:
                            p_joint = min(
                                0.98, p_joint + bonus_card_probs[idx_u] * bonus_rk_probs[rank_idx]
                            )
                        t_code, _ = obs.tactique_code_bugs(rank_idx)
                        case_1_6 = rank_idx + 1
                        p_exec = p_joint
                        if is_reve_code(t_code):
                            reve_prob[rank_idx] = 1.0 - (1.0 - reve_prob[rank_idx]) * (
                                1.0 - p_joint
                            )
                            n_def_r = obs.reve_activation_defenders(case_1_6)
                            if n_def_r > 0:
                                ahead_all: list[float] = []
                                for s_k, _ck, _rk, _mtk, pos_k, st_k, red_k in known_by_rank[
                                    rank_idx
                                ]:
                                    k4_k = machine_threat_key_3_2(s_k, pos_k, st_k, red_k)[:4]
                                    p_k_beats_u = 1.0 - _prob_unseen_beats_known(
                                        k4_u, k4_k, s_k, unknown_seats
                                    )
                                    if p_k_beats_u > 0.0:
                                        ahead_all.append(p_k_beats_u)
                                if unknown_holders > 1:
                                    for idx_v, (_rv, _mtv, _posv, _stv, k4_v, p_card_v) in enumerate(
                                        unseen_info
                                    ):
                                        if idx_v == idx_u:
                                            continue
                                        if k4_v > k4_u:
                                            p_v_beats = 1.0
                                        elif k4_v == k4_u:
                                            p_v_beats = 0.5
                                        else:
                                            p_v_beats = 0.0
                                        if p_v_beats > 0.0:
                                            p_v_rk = (
                                                min(0.95, p_card_v * rem_unknown_scale) * p_m_val
                                            )
                                            if has_bonus_unknown:
                                                p_v_rk = min(
                                                    0.95,
                                                    p_v_rk
                                                    + bonus_card_probs[idx_v]
                                                    * rem_unknown_scale
                                                    * bonus_rk_probs[rank_idx],
                                                )
                                            ahead_all.append(p_v_rk * p_v_beats)
                                p_not_cancelled = _prob_at_least_k(ahead_all, n_def_r)
                                p_exec = p_joint * p_not_cancelled
                        _add_tactique_strikes(r_u, mt_u, pos_u, case_1_6, p_exec)

    expected_seuil: list[float] = []
    for r in range(n):
        for p in range(1, MAX_P + 1):
            idx = r * MAX_P + (p - 1)
            if p <= p_max and seuil_w[idx] > 1e-6:
                expected_seuil.append(seuil_sum[idx] / seuil_w[idx])
            elif p <= p_max:
                expected_seuil.append(float(max(1, cfg.seuil_base_parcel(p))))
            else:
                expected_seuil.append(1.0)

    return BeliefSummary(
        p_neighbor_sabotage=p_sab_post,
        drew_sabotage_or_none=drew_sab,
        own_machine_cancelled_by_reve=own_cancelled,
        parcel_strike_prob=tuple(strike_prob),
        parcel_expected_seuil=tuple(expected_seuil),
        parcel_bulldo_prob=tuple(bulldo_prob),
        reve_open_prob_by_rank=tuple(reve_prob),
        coop_lisiere_signals=lis_signals,
        coop_furtivite_signals=depot_signals,
        parcel_charge_prob=tuple(charge_prob),
        own_machine_cancel_prob=own_cancel_prob,
        coop_depot_signals=depot_signals,
        ray_inspection_prob=tuple(insp_prob),
    )


def compute_private_urgency(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary | None = None,
    *,
    is_first_defender: bool = True,
) -> tuple[int, float]:
    """Calcule `(tick_1_2_3, U_i)` avec `U_i in [0, 1]` exclusivement depuis `PlayerObservation`."""
    bel = belief if belief is not None else build_belief_summary(obs, cfg)
    own_seat = obs.observer_seat
    own_hand = obs.hand_of(own_seat)

    # En paravents ouverts pré-3.2 (Régime B / B2_OPEN), l'urgence en 2.1 est pilotée par les menaces
    # connues sur le rayon local `own_seat` (seul `own_seat` ou H pouvant y poser un 1er Défenseur !),
    # et non par le seul jeton tiré par `own_seat`.
    if obs.paravents_ouverts and obs.step < STEP_3_2_REVEAL:
        if is_first_defender:
            local_danger = 0.0
            for tp in range(1, cfg.p_max + 1):
                if obs.is_route(own_seat, tp) or obs.parcel_piege(own_seat, tp) == PIEGE_ACTIF:
                    continue
                idx_l = own_seat * MAX_P + (tp - 1)
                s_pr = bel.parcel_strike_prob[idx_l]
                cur_d = obs.parcel_defenseurs(own_seat, tp) + obs.parcel_insectes(own_seat, tp)
                if s_pr >= 0.45 and cur_d < bel.parcel_expected_seuil[idx_l]:
                    arb_l = obs.parcel_arbres(own_seat, tp)
                    d_sc = 0.84 + 0.04 * min(3, arb_l)
                    if bel.ray_inspection_prob and bel.ray_inspection_prob[own_seat] >= 0.5:
                        d_sc += 0.06
                    local_danger = max(local_danger, min(0.97, d_sc))
            if local_danger >= 0.80:
                return 1, local_danger
            if bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0:
                return 1, 0.89
            if cfg.peuples[own_seat] == "H":
                return 1, 0.82
            return 2, 0.64
        # En 2.2 (portée globale), compléter d'abord les urgences ouvertes / binômes 1/2
        if bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0:
            return 1, 0.90
        max_table_gap = 0.0
        for r_t in range(obs.n_players):
            for tp in range(1, cfg.p_max + 1):
                if obs.is_route(r_t, tp) or obs.parcel_piege(r_t, tp) == PIEGE_ACTIF:
                    continue
                idx_t = r_t * MAX_P + (tp - 1)
                if (
                    bel.parcel_strike_prob[idx_t] >= 0.45
                    and obs.parcel_defenseurs(r_t, tp) + obs.parcel_insectes(r_t, tp)
                    < bel.parcel_expected_seuil[idx_t]
                ):
                    max_table_gap = max(max_table_gap, 0.82)
        if max_table_gap >= 0.80:
            return 1, max_table_gap
        return 2, 0.60

    # 1. Émetteur altruiste Sabotage / pénurie : agit prioritairement au Tick 1
    if bel.drew_sabotage_or_none:
        has_coop_slot = obs.mode >= 2 or obs.depot_sabotage_stock > 0
        u_sab = 0.94 if has_coop_slot else 0.84
        if bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0:
            u_sab = min(0.99, u_sab + 0.04)
        return 1, u_sab

    # 1bis. Détenteur de « Le Patron » (v7.3) : Visite ciblée certaine sur son propre rayon !
    if cfg.patron_enabled and own_hand.card == CARD_PATRON:
        norm_cnt = sum(
            1
            for mt_p in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if obs.machine_pos_status(own_seat, mt_p)[1] == MACHINE_STATUS_NORMAL
            and obs.machine_pos_status(own_seat, mt_p)[0] > 0
            and not obs.machine_has_alteration(own_seat, mt_p)
        )
        gov_active = 0
        if obs.mode >= 2:
            own_peuple = cfg.peuples[own_seat]
            for sl_i in range(2 * obs.n_players):
                tid_i, st_li, _ = obs.lisiere_tile_info(sl_i)
                if st_li == LISIERE_CONSTRUCTED and SYNERGY_META[tid_i][1] == own_peuple:
                    gov_active += 1
        u_pat = 0.72 + 0.08 * norm_cnt + 0.05 * gov_active
        u_pat = max(0.0, min(0.92, u_pat))
        return (1 if u_pat >= 0.80 else 2), u_pat

    # 2. Carte Machine annulée par un Rêve : faible urgence privée
    if bel.own_machine_cancelled_by_reve:
        if bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0:
            return 2, 0.56
        return 3, 0.28

    # 3. Joueur détenant une carte Machine active
    u_val = 0.35
    eveil_ready = (
        not obs.post_early_victory
        and cfg.nb_animaux_sauvages >= 1
        and (
            (1 <= obs.tour <= 7 and obs.count_rooted_gardiens() >= cfg.nb_animaux_sauvages + 1)
            if is_eveil_rooted_mode(cfg.early_end_mode)
            else (
                5 <= obs.tour <= 7
                and obs.count_gardiens_on_track() >= cfg.nb_animaux_sauvages + 1
            )
        )
    )
    if own_hand.card is not None and 1 <= own_hand.card <= 2 * obs.n_players:
        r_m, mt_m = unpack_machine_card(own_hand.card)
        pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
        lec = own_hand.lecture_m
        if st_m == MACHINE_STATUS_NORMAL and pos_m > 0 and lec is not None and 1 <= lec <= 6:
            t_code, _ = obs.tactique_code_bugs(lec - 1)
            eff_t_code = lec if is_reve_code(t_code) else t_code
            if is_tactique_code(eff_t_code):
                spec = cfg.tactique_spec(eff_t_code)
                cand_ps = list(resolve_tactique_targets_obs(obs, cfg, r_m, pos_m, eff_t_code))
                for tp in cand_ps:
                    cur_def = obs.parcel_defenseurs(r_m, tp) + obs.parcel_insectes(r_m, tp)
                    idx = r_m * MAX_P + (tp - 1)
                    seuil_est = bel.parcel_expected_seuil[idx]
                    piege_armed = obs.parcel_piege(r_m, tp) == PIEGE_ACTIF
                    if not piege_armed and cur_def < seuil_est:
                        own_ray_access = (not is_first_defender) or (r_m == own_seat)
                        arbres = obs.parcel_arbres(r_m, tp)
                        danger = 0.62 if own_ray_access else 0.52
                        if arbres <= 1 or mt_m == MACHINE_BULLDOZER:
                            danger += 0.16
                        if spec.avancee > 0:
                            danger += 0.05
                        if eveil_ready:
                            danger += 0.14
                        u_val = max(u_val, min(0.88, danger))

    # Bonus d'opportunité si un voisin a ouvert un chantier ou le Dépôt de Sabotage
    if bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0:
        u_val = max(u_val, 0.54)

    u_clamped = max(0.0, min(1.0, u_val))
    if u_clamped >= 0.80:
        return 1, u_clamped
    if u_clamped >= 0.45:
        return 2, u_clamped
    return 3, u_clamped


def order_seats_by_tick_and_urgency(
    items: list[tuple[int, int, float]],
    cfg: GameConfig,
    tour: int,
    sous_etape: int,
) -> list[int]:
    """Trie `(seat, tick, U_i)` par Tick croissant puis `U_i` décroissant avec bris d'égalité PRNG sans biais."""
    keyed: list[tuple[int, int, int, int]] = []
    for seat, tick, u_val in items:
        tb = rand_u64(cfg.exp_seed, cfg.rep_id, SRC_BOT_TIEBREAK, tour, sous_etape, seat)
        keyed.append((tick, -round(u_val * 1_000_000), -tb, seat))
    keyed.sort()
    return [item[3] for item in keyed]


_U64_NORM_SOFTMAX: float = float(1 << 64)


def softmax_select_index(
    scores: list[float],
    tau: float,
    cfg: GameConfig,
    obs: PlayerObservation,
    salt: int,
) -> int:
    """Sélectionne un indice dans `scores` par softmax déterministe (`rand_u64`) à température `tau`."""
    m = len(scores)
    assert m >= 1
    if m == 1:
        return 0
    if tau <= 0.0:
        best_idx = 0
        best_sc = scores[0]
        best_tb = -1
        for idx in range(1, m):
            sc = scores[idx]
            if sc > best_sc + 1e-9:
                best_sc = sc
                best_idx = idx
                best_tb = -1
            elif abs(sc - best_sc) <= 1e-9:
                if best_tb < 0:
                    best_tb = rand_u64(
                        cfg.exp_seed,
                        cfg.rep_id,
                        SRC_BOT_TIEBREAK,
                        obs.tour,
                        obs.observer_seat,
                        (salt * 64 + best_idx) & 0xFFFFFFFF,
                    )
                tb = rand_u64(
                    cfg.exp_seed,
                    cfg.rep_id,
                    SRC_BOT_TIEBREAK,
                    obs.tour,
                    obs.observer_seat,
                    (salt * 64 + idx) & 0xFFFFFFFF,
                )
                if tb > best_tb:
                    best_tb = tb
                    best_idx = idx
        return best_idx

    max_s = max(scores)
    inv_tau = 1.0 / tau
    weights: list[float] = []
    total_w = 0.0
    for s_val in scores:
        z = (s_val - max_s) * inv_tau
        w = math.exp(z) if z > -60.0 else 0.0
        weights.append(w)
        total_w += w

    if total_w <= 0.0:
        return 0

    u_raw = rand_u64(
        cfg.exp_seed,
        cfg.rep_id,
        SRC_BOT_TIEBREAK,
        obs.tour,
        obs.observer_seat,
        (salt * 97 + 13) & 0xFFFFFFFF,
    )
    threshold = (float(u_raw) / _U64_NORM_SOFTMAX) * total_w
    acc = 0.0
    for idx, w in enumerate(weights):
        acc += w
        if acc >= threshold:
            return idx
    return m - 1


def _pick_best_target_isolated(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    targets: tuple[Any, ...],
    scorer: TargetScorer,
    *,
    is_first_defender: bool,
    sous_etape_salt: int,
) -> tuple[tuple[Any, ...], float]:
    assert len(targets) >= 1
    tau = float(getattr(scorer, "softmax_tau", 0.0))
    if tau > 0.0 and len(targets) > 1:
        scores = [scorer(obs, cfg, belief, cand, is_first_defender) for cand in targets]
        chosen_idx = softmax_select_index(scores, tau, cfg, obs, sous_etape_salt)
        return targets[chosen_idx], scores[chosen_idx]

    best_t = targets[0]
    best_sc = scorer(obs, cfg, belief, best_t, is_first_defender)
    best_tb = -1
    best_idx = 0

    for idx in range(1, len(targets)):
        cand = targets[idx]
        sc = scorer(obs, cfg, belief, cand, is_first_defender)
        if sc > best_sc + 1e-9:
            best_sc = sc
            best_tb = -1
            best_idx = idx
            best_t = cand
        elif abs(sc - best_sc) <= 1e-9:
            if best_tb < 0:
                best_tb = rand_u64(
                    cfg.exp_seed,
                    cfg.rep_id,
                    SRC_BOT_TIEBREAK,
                    obs.tour,
                    obs.observer_seat,
                    (sous_etape_salt * 64 + best_idx) & 0xFFFFFFFF,
                )
            tb = rand_u64(
                cfg.exp_seed,
                cfg.rep_id,
                SRC_BOT_TIEBREAK,
                obs.tour,
                obs.observer_seat,
                (sous_etape_salt * 64 + idx) & 0xFFFFFFFF,
            )
            if tb > best_tb:
                best_tb = tb
                best_idx = idx
                best_t = cand
    return best_t, best_sc


def _get_isolated_obs(
    state: GameState,
    seat: int,
    *,
    counterfactual_open_paravents: bool = False,
    obs_provider: ObsProvider | None = None,
) -> PlayerObservation:
    if obs_provider is not None:
        return obs_provider(state, seat)
    if not counterfactual_open_paravents or state.paravents_ouverts:
        return state.get_observation(seat)
    saved = state.paravents_ouverts
    state.paravents_ouverts = True
    try:
        return state.get_observation(seat)
    finally:
        state.paravents_ouverts = saved


def _current_def2_target_public(state: GameState, seat: int) -> tuple[Any, ...] | None:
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


def _filter_legal_targets(
    targets: tuple[Any, ...],
    target_filter: TargetFilter | None,
    *,
    is_first_defender: bool,
    fallback_if_empty: bool,
) -> tuple[Any, ...]:
    if target_filter is None:
        return targets
    filtered = tuple(t for t in targets if target_filter(t, is_first_defender))
    if filtered or not fallback_if_empty:
        return filtered
    return targets


def _is_tile_active_and_constructed_obs(obs: PlayerObservation, cfg: GameConfig, tile_id: str) -> bool:
    if obs.mode < 2 or not is_tile_text_active(cfg, tile_id):
        return False
    for idx in range(2 * obs.n_players):
        tid, st_l, _ = obs.lisiere_tile_info(idx)
        if tid == tile_id:
            return st_l == LISIERE_CONSTRUCTED
    return False


def select_best_vigie_target(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    *,
    allowed_opts: tuple[Any, ...] | None = None,
    emit_private_signals: bool = True,
) -> Any:
    """Évalue conjointement les rayons `(VIGIE_KIND_RAY, r)` et les rangs `(VIGIE_KIND_RANK, k)` pour la Vigie."""
    own_h = obs.hand_of(obs.observer_seat)
    own_ray: int | None = None
    own_rank: int | None = None
    if own_h.card is not None and 1 <= own_h.card <= 2 * obs.n_players:
        own_ray, _ = unpack_machine_card(own_h.card)
        if own_h.lecture_m is not None and 1 <= own_h.lecture_m <= TRACK_LEN:
            own_rank = own_h.lecture_m

    r5_rk = next(
        (c for c in range(1, TRACK_LEN + 1) if is_tile_text_active(cfg, "R5") and obs.reve_at_case(c) == 5),
        None,
    )
    r9_rk = next(
        (c for c in range(1, TRACK_LEN + 1) if is_tile_text_active(cfg, "R9") and obs.reve_at_case(c) == 9),
        None,
    )
    g6_on = _is_tile_active_and_constructed_obs(obs, cfg, "G6")
    g5_on = _is_tile_active_and_constructed_obs(obs, cfg, "G5")
    g11_on = _is_tile_active_and_constructed_obs(obs, cfg, "G11")
    m3_on = _is_tile_active_and_constructed_obs(obs, cfg, "M3")
    g15_on = _is_tile_active_and_constructed_obs(obs, cfg, "G15")

    eval_bel = belief
    if not emit_private_signals:
        g3_on = _is_tile_active_and_constructed_obs(obs, cfg, "G3")
        g4_on = _is_tile_active_and_constructed_obs(obs, cfg, "G4")
        any_mech_vigie = (
            g3_on
            or g4_on
            or g5_on
            or g6_on
            or g11_on
            or g15_on
            or m3_on
            or r5_rk is not None
            or r9_rk is not None
        )
        if not any_mech_vigie and (allowed_opts is None or "PASSER" in allowed_opts):
            return "PASSER"
        eval_bel = build_belief_summary(
            BlindParaventObservation(obs, own_h.has_card),  # type: ignore[arg-type]
            cfg,
            infer_ally_signals=False,
        )
        if own_ray != obs.observer_seat:
            own_ray = None
            own_rank = None

    best_opt: Any = "PASSER"
    best_sc = -1.0

    def _consider(cand: tuple[int, int], sc: float) -> None:
        nonlocal best_opt, best_sc
        if allowed_opts is not None and cand not in allowed_opts:
            return
        if sc > best_sc + 1e-9:
            best_sc = sc
            best_opt = cand

    ray_vigie_tile_on = g6_on or g5_on or r9_rk is not None or m3_on or g15_on
    for r_c in range(obs.n_players):
        bel_for_ray = belief if (emit_private_signals or r_c == obs.observer_seat) else eval_bel
        r_sc = sum(
            bel_for_ray.parcel_strike_prob[r_c * MAX_P + (p_c - 1)]
            * (obs.parcel_arbres(r_c, p_c) * 28.0 + 18.0)
            for p_c in range(1, cfg.p_max + 1)
            if not obs.is_route(r_c, p_c)
        )
        if own_ray == r_c:
            if emit_private_signals:
                r_sc += 95.0
            elif ray_vigie_tile_on:
                r_sc += 45.0
        for mt_c in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos_c, st_c = obs.machine_pos_status(r_c, mt_c)
            if (
                st_c != MACHINE_STATUS_RETIRED
                and pos_c > 0
                and (g6_on or g5_on or r9_rk is not None)
                and obs.machines[r_c * 2 + mt_c].rouges >= 1
            ):
                r_sc += 35.0
        if m3_on and r_sc > 30.0:
            r_sc += 35.0
        if g15_on and r_sc > 20.0:
            r_sc += 20.0
        _consider((VIGIE_KIND_RAY, r_c), r_sc)

    for k in range(TRACK_LEN):
        rk_1_6 = k + 1
        t_code, _ = obs.tactique_code_bugs(k)
        k_sc = 10.0
        if emit_private_signals and own_rank == rk_1_6:
            k_sc += 75.0
        if (
            r5_rk is not None
            and r5_rk != rk_1_6
            and not is_reve_code(t_code)
            and (obs.reve_activation_defenders(r5_rk) >= 1 or rk_1_6 <= 2 or own_rank == rk_1_6)
        ):
            k_sc += 165.0 + float(TRACK_LEN - rk_1_6) * 22.0
        if r9_rk is not None and r9_rk != rk_1_6 and not is_reve_code(t_code):
            step_9 = -1 if k < (r9_rk - 1) else 1
            mid_blocked = (
                abs(rk_1_6 - r9_rk) == 2
                and is_reve_code(obs.tactique_code_bugs((r9_rk - 1) + step_9)[0])
            )
            if abs(rk_1_6 - r9_rk) <= 2 and not mid_blocked and (rk_1_6 < r9_rk or own_rank == rk_1_6):
                k_sc += 155.0 + float(TRACK_LEN - rk_1_6) * 18.0
        if g11_on and is_reve_code(t_code) and obs.reve_activation_defenders(rk_1_6) == 0:
            k_sc += 170.0 + float(TRACK_LEN - rk_1_6) * 12.0
        if g6_on and not is_reve_code(t_code):
            spec_k = cfg.tactique_spec(t_code)
            k_sc += (92.0 if spec_k.avancee > 0 else 42.0) + (35.0 if own_rank == rk_1_6 else 0.0)
        _consider((VIGIE_KIND_RANK, k), k_sc)

    cur_v = obs.vigie_signal
    if (
        isinstance(best_opt, tuple)
        and cur_v[:3] == (True, int(best_opt[0]), int(best_opt[1]))
        and (allowed_opts is None or "PASSER" in allowed_opts)
    ):
        return "PASSER"
    return best_opt


def select_humain_chaman_2_1(
    obs: PlayerObservation,
    cfg: GameConfig,
    target: tuple[Any, ...],
) -> int:
    """Arbitre activement l'archétype du 1er Défenseur Humain (Tambour vs Chant) selon la cible 2.1."""
    seat_h = obs.observer_seat
    if target[0] == "FORET" and int(target[1]) != seat_h:
        return CHAMAN_TAMBOUR
    if target[0] == "REVE_ACTIVATION":
        case_r = int(target[1])
        r_num = obs.reve_at_case(case_r)
        if (
            is_v7_4_early_end_mode(cfg.early_end_mode)
            and not obs.post_early_victory
            and obs.tour <= 6
            and obs.count_rooted_reves() < cfg.sommeil_required_reves()
            and case_r == 2
            and obs.reve_at_case(1) == 0
        ):
            return CHAMAN_CHANT
        if (
            r_num == 1
            and is_tile_text_active(cfg, "R1")
            and case_r < TRACK_LEN
            and obs.reve_at_case(case_r + 1) > 0
        ):
            return CHAMAN_TAMBOUR
        if r_num == 3 and is_tile_text_active(cfg, "R3") and obs.duel_state[0] != DUEL_NONE:
            return CHAMAN_TAMBOUR
        if r_num == 6 and is_tile_text_active(cfg, "R6"):
            ins_avail = obs.tactique_code_bugs(case_r - 1)[1]
            for p_code in ("H", "I"):
                r_p = cfg.seat_of_peuple(p_code)
                if r_p is not None:
                    ins_avail += sum(obs.parcel_insectes(r_p, p_i) for p_i in range(1, cfg.p_max + 1))
            if ins_avail >= 2:
                return CHAMAN_TAMBOUR
        return CHAMAN_CHANT
    own_h = obs.hand_of(seat_h)
    if (
        own_h.card is not None
        and 1 <= own_h.card <= 2 * obs.n_players
        and own_h.lecture_m is not None
        and obs.reve_at_case(own_h.lecture_m) > 0
        and target[0] != "FORET"
    ):
        return CHAMAN_CHANT
    return CHAMAN_TAMBOUR


def _apply_step2_tick_accessories(
    state: GameState,
    seat: int,
    target: tuple[Any, ...],
    obs: PlayerObservation,
    belief: BeliefSummary,
    *,
    scorer: Any | None = None,
    emit_private_signals: bool = True,
    telemetry: Any | None = None,
    on_decision: DecisionCallback | None = None,
) -> None:
    """Active les accessoires Step 2 (M Duel DEFI, O Vigie sans polarité) avec parité télémétrique exacte."""
    cfg = state.cfg
    if not cfg.accessories_enabled:
        return
    acc_hook = getattr(scorer, "choose_step2_accessory", None) if scorer is not None else None
    p_code = cfg.peuples[seat]
    if p_code == "M" and target[0] == "FORET":
        r_m, p_m = int(target[1]), int(target[2])
        if not state.is_route_forestiere(r_m, p_m) and state.get_duel_state() != (DUEL_DEFI, r_m, p_m):
            dec_m = DecisionRequest(
                seat,
                DEC_MAMMIFERE_DUEL_2,
                ("POSER_DUEL_DEFI", "PASSER"),
                {"tour": state.tour, "ray": r_m, "p": p_m},
            )
            if acc_hook is not None:
                m_ans = acc_hook(obs, cfg, belief, dec_m)
                chose_duel = m_ans == "POSER_DUEL_DEFI"
            else:
                idx_m = r_m * MAX_P + (p_m - 1)
                chose_duel = (
                    obs.duel_state[0] != DUEL_TERRITOIRE_TENU
                    and (belief.parcel_strike_prob[idx_m] >= 0.15 or obs.duel_state[0] == DUEL_NONE)
                )
            if on_decision is not None:
                on_decision(
                    state,
                    dec_m,
                    "POSER_DUEL_DEFI" if chose_duel else "PASSER",
                )
            apply_mammifere_duel_choice(state, chose_duel, r_m, p_m, telemetry=telemetry)
    elif p_code == "O" and not state.get_vigie_signal()[3]:
        v_opts: list[Any] = ["PASSER"]
        for r_i in range(obs.n_players):
            v_opts.append((VIGIE_KIND_RAY, r_i))
        for k_i in range(TRACK_LEN):
            v_opts.append((VIGIE_KIND_RANK, k_i))
        dec_v = DecisionRequest(
            seat,
            DEC_OISEAU_VIGIE_2,
            tuple(v_opts),
            {"tour": state.tour},
        )
        if acc_hook is not None:
            vigie_choice = acc_hook(obs, cfg, belief, dec_v)
            if vigie_choice not in dec_v.options:
                vigie_choice = select_best_vigie_target(
                    obs, cfg, belief, emit_private_signals=emit_private_signals
                )
        else:
            vigie_choice = select_best_vigie_target(
                obs, cfg, belief, emit_private_signals=emit_private_signals
            )
        if on_decision is not None:
            on_decision(state, dec_v, vigie_choice)
        apply_oiseau_vigie_choice(state, vigie_choice, telemetry=telemetry)


def resolve_step2_2_from_state(
    state: GameState,
    scorer: TargetScorer,
    *,
    k_max_passes: int | None = None,
    epsilon_base: float = 28.0,
    epsilon_step: float = 12.0,
    counterfactual_open_paravents: bool = False,
    obs_provider: ObsProvider | None = None,
    urgency_obs_provider: ObsProvider | None = None,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
    target_filter: TargetFilter | None = None,
    on_after_def2_init: Callable[[GameState], None] | None = None,
    post_revision_hook: Callable[[GameState], int] | None = None,
    telemetry: Any | None = None,
    on_decision: DecisionCallback | None = None,
) -> dict[str, int]:
    """Résout l'Étape 2.2 (pose initiale Ticks 1..3 + jusqu'à K_max passes de révision muette)."""
    cfg = state.cfg
    n = cfg.n_players
    max_passes = (
        min(4, max(0, k_max_passes))
        if k_max_passes is not None
        else min(4, max(0, cfg.max_revision_passes))
    )
    urg_provider = urgency_obs_provider if urgency_obs_provider is not None else obs_provider
    clear_step2_pending_wait(state)

    # 1. Pose initiale du 2e Défenseur en Ticks discrets t = 1, 2, 3
    remaining = [s for s in range(n) if state.get_player_def_loc_raw(s, 1) == 0]
    for current_tick in (1, 2, 3):
        if not remaining:
            break
        tick_candidates: list[tuple[int, int, float]] = []
        for s in remaining:
            obs_u = _get_isolated_obs(
                state,
                s,
                counterfactual_open_paravents=counterfactual_open_paravents,
                obs_provider=urg_provider,
            )
            bel_u = build_belief_summary(obs_u, cfg, infer_ally_signals=infer_ally_signals)
            t_s, u_s = compute_private_urgency(obs_u, cfg, bel_u, is_first_defender=False)
            if t_s <= current_tick or current_tick == 3:
                tick_candidates.append((s, current_tick, u_s))

        ordered = order_seats_by_tick_and_urgency(
            tick_candidates, cfg, state.tour, 220 + current_tick
        )
        for s in ordered:
            obs_s = _get_isolated_obs(
                state,
                s,
                counterfactual_open_paravents=counterfactual_open_paravents,
                obs_provider=obs_provider,
            )
            bel_s = build_belief_summary(obs_s, cfg, infer_ally_signals=infer_ally_signals)
            legal_2 = _filter_legal_targets(
                list_legal_targets(state, s, is_first_defender=False),
                target_filter,
                is_first_defender=False,
                fallback_if_empty=True,
            )
            if not legal_2:
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_2,
                            (("POSER_DEFINITIF", ("PASSER_IMPASSE",)),),
                            {"tour": state.tour, "step": "2.2", "phase": "init"},
                        ),
                        ("POSER_DEFINITIF", ("PASSER_IMPASSE",)),
                    )
                apply_step2_def2(
                    state,
                    s,
                    ("POSER_DEFINITIF", ("PASSER_IMPASSE",)),
                    check_legal=False,
                    telemetry=telemetry,
                )
            else:
                target_2, _ = _pick_best_target_isolated(
                    obs_s,
                    cfg,
                    bel_s,
                    legal_2,
                    scorer,
                    is_first_defender=False,
                    sous_etape_salt=220 + current_tick,
                )
                act_kind = "POSER_REFLEXION" if max_passes > 0 else "POSER_DEFINITIF"
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_2,
                            tuple((act_kind, t) for t in legal_2),
                            {"tour": state.tour, "step": "2.2", "phase": "init"},
                        ),
                        (act_kind, target_2),
                    )
                apply_step2_def2(
                    state, s, (act_kind, target_2), check_legal=False, telemetry=telemetry
                )
                _apply_step2_tick_accessories(
                    state,
                    s,
                    target_2,
                    obs_s,
                    bel_s,
                    scorer=scorer,
                    emit_private_signals=emit_private_signals,
                    telemetry=telemetry,
                    on_decision=on_decision,
                )
            remaining.remove(s)

    if on_after_def2_init is not None:
        on_after_def2_init(state)

    # 2. Passes de révision 1..max_passes par gain marginal Delta_V_i > epsilon_r
    passes_done = 0
    total_rev_moves = 0
    for pass_idx in range(1, max_passes + 1):
        refl_seats = [
            s
            for s in range(n)
            if state.get_player_def_loc_raw(s, 1) != 0 and not state.is_player_def2_definitif(s)
        ]
        if not refl_seats:
            break

        passes_done += 1
        eps_r = epsilon_base + (pass_idx - 1) * epsilon_step
        pass_items: list[tuple[int, int, float]] = []
        for s in refl_seats:
            obs_u = _get_isolated_obs(
                state,
                s,
                counterfactual_open_paravents=counterfactual_open_paravents,
                obs_provider=urg_provider,
            )
            bel_u = build_belief_summary(obs_u, cfg, infer_ally_signals=infer_ally_signals)
            t_s, u_s = compute_private_urgency(obs_u, cfg, bel_u, is_first_defender=False)
            pass_items.append((s, t_s, u_s))

        ordered_rev = order_seats_by_tick_and_urgency(
            pass_items, cfg, state.tour, 230 + pass_idx
        )
        moved_in_pass = 0
        for s in ordered_rev:
            cur_spot = _current_def2_target_public(state, s)
            if cur_spot is None:
                continue
            legal_alt = _filter_legal_targets(
                tuple(
                    t
                    for t in list_legal_targets(
                        state, s, is_first_defender=False, exclude_own_def2=True
                    )
                    if t != cur_spot
                ),
                target_filter,
                is_first_defender=False,
                fallback_if_empty=False,
            )
            if not legal_alt:
                apply_step2_def2(
                    state, s, ("GARDER_REFLEXION", None), check_legal=False, telemetry=telemetry
                )
                continue

            obs_s = _get_isolated_obs(
                state,
                s,
                counterfactual_open_paravents=counterfactual_open_paravents,
                obs_provider=obs_provider,
            )
            bel_s = build_belief_summary(obs_s, cfg, infer_ally_signals=infer_ally_signals)
            cur_val = _score_held_spot(obs_s, cfg, bel_s, cur_spot, scorer)
            best_alt, best_alt_val = _pick_best_target_isolated(
                obs_s,
                cfg,
                bel_s,
                legal_alt,
                scorer,
                is_first_defender=False,
                sous_etape_salt=230 + pass_idx,
            )
            if best_alt_val - cur_val > eps_r:
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_2,
                            tuple(("DEPLACER_REFLEXION", t) for t in legal_alt),
                            {"tour": state.tour, "step": "2.2", "phase": "revision", "pass": pass_idx},
                        ),
                        ("DEPLACER_REFLEXION", best_alt),
                    )
                moved = apply_step2_def2(
                    state,
                    s,
                    ("DEPLACER_REFLEXION", best_alt),
                    check_legal=False,
                    telemetry=telemetry,
                )
                if moved:
                    _apply_step2_tick_accessories(
                        state,
                        s,
                        best_alt,
                        obs_s,
                        bel_s,
                        scorer=scorer,
                        emit_private_signals=emit_private_signals,
                        telemetry=telemetry,
                        on_decision=on_decision,
                    )
                    moved_in_pass += 1
                    total_rev_moves += 1
            else:
                apply_step2_def2(
                    state, s, ("GARDER_REFLEXION", None), check_legal=False, telemetry=telemetry
                )

        if moved_in_pass == 0:
            break

    # 3. Retrait propre en fin de passes « en réflexion » des Défenseurs restés seuls (1/2)
    #    sur un chantier de Lisière ou sur le Dépôt de Sabotage (0 effet sans binôme complet), pour B2.
    if max_passes > 0 and isinstance(scorer, HeldAwareScorer) and scorer.retreat_orphans:
        for s in range(n):
            if state.get_player_def_loc_raw(s, 1) == 0 or state.is_player_def2_definitif(s):
                continue
            cur_sp = _current_def2_target_public(state, s)
            if cur_sp is None or cur_sp[0] not in ("DEPOT", "LISIERE"):
                continue
            obs_s = _get_isolated_obs(
                state,
                s,
                counterfactual_open_paravents=counterfactual_open_paravents,
                obs_provider=obs_provider,
            )
            is_orphan = False
            if cur_sp[0] == "DEPOT":
                is_orphan = obs_s.depot_total_occupancy == 1
            elif cur_sp[0] == "LISIERE" and obs_s.mode >= 2:
                _, sl_o = cur_sp
                _, st_lo, nb_co = obs_s.lisiere_tile_info(int(sl_o))
                is_orphan = cfg.can_place_defender_on_lisiere_status(st_lo) and nb_co == 1
            if not is_orphan:
                continue

            def _is_viable_fallback(cand_t: tuple[Any, ...], o_ref: PlayerObservation) -> bool:
                ck = cand_t[0]
                if ck == "DEPOT":
                    return (
                        o_ref.depot_sabotage_stock > 0
                        and o_ref.depot_total_occupancy == DEPOT_CAP - 1
                    )
                if ck == "LISIERE":
                    if o_ref.mode < 2:
                        return False
                    _, st_c, nb_cc = o_ref.lisiere_tile_info(int(cand_t[1]))
                    return cfg.can_place_defender_on_lisiere_status(st_c) and nb_cc == 1
                return True

            legal_viable = _filter_legal_targets(
                tuple(
                    t
                    for t in list_legal_targets(
                        state, s, is_first_defender=False, exclude_own_def2=True
                    )
                    if _is_viable_fallback(t, obs_s)
                ),
                target_filter,
                is_first_defender=False,
                fallback_if_empty=False,
            )
            if legal_viable:
                bel_s = build_belief_summary(obs_s, cfg, infer_ally_signals=infer_ally_signals)
                cur_sc_o = _score_held_spot(obs_s, cfg, bel_s, cur_sp, scorer)
                fallback_t, fallback_sc = _pick_best_target_isolated(
                    obs_s,
                    cfg,
                    bel_s,
                    legal_viable,
                    scorer,
                    is_first_defender=False,
                    sous_etape_salt=253,
                )
                if fallback_sc - cur_sc_o > epsilon_base:
                    if on_decision is not None:
                        on_decision(
                            state,
                            DecisionRequest(
                                s,
                                DEC_POSE_DEFENSEUR_2,
                                tuple(("DEPLACER_REFLEXION", t) for t in legal_viable),
                                {"tour": state.tour, "step": "2.2", "phase": "retreat_orphan"},
                            ),
                            ("DEPLACER_REFLEXION", fallback_t),
                        )
                    moved = apply_step2_def2(
                        state,
                        s,
                        ("DEPLACER_REFLEXION", fallback_t),
                        check_legal=False,
                        telemetry=telemetry,
                    )
                    if moved:
                        _apply_step2_tick_accessories(
                            state,
                            s,
                            fallback_t,
                            obs_s,
                            bel_s,
                            scorer=scorer,
                            emit_private_signals=emit_private_signals,
                            telemetry=telemetry,
                            on_decision=on_decision,
                        )
                        total_rev_moves += 1

    if post_revision_hook is not None and max_passes > 0:
        total_rev_moves += int(post_revision_hook(state))

    finish_step2_to_3_1(state, telemetry=telemetry)
    return {"passes_executed": passes_done, "revision_moves": total_rev_moves}


def _score_held_spot(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    cur_spot: tuple[Any, ...],
    scorer: TargetScorer,
) -> float:
    """Évalue la valeur marginale du poste déjà occupé par le 2e Défenseur du joueur."""
    if isinstance(scorer, HeldAwareScorer):
        return scorer.held_score(obs, cfg, belief, cur_spot)
    kind = cur_spot[0]
    base = scorer(obs, cfg, belief, cur_spot, False)
    if kind == "REVE_ACTIVATION":
        _, case_c = cur_spot
        c_i = int(case_c)
        own_hand = obs.hand_of(obs.observer_seat)
        own_hits = (
            own_hand.card is not None
            and 1 <= own_hand.card <= 2 * obs.n_players
            and own_hand.lecture_m == c_i
            and obs.player_def1_reve_case(obs.observer_seat) != c_i
        )
        return base + (180.0 if own_hits else -120.0)
    if kind == "LISIERE":
        _, slot_idx = cur_spot
        _, st_l, nb_c = obs.lisiere_tile_info(int(slot_idx))
        if cfg.can_place_defender_on_lisiere_status(st_l) and nb_c == 2:
            return base + 420.0
        if cfg.can_place_defender_on_lisiere_status(st_l) and nb_c == 1:
            return base - 260.0
    elif kind == "DEPOT":
        if obs.depot_total_occupancy >= DEPOT_CAP:
            return base + 360.0
        return base - 220.0
    elif kind == "FORET":
        _, r, p = cur_spot
        r_i, p_i = int(r), int(p)
        defs = obs.parcel_defenseurs(r_i, p_i)
        tot_def = defs + obs.parcel_insectes(r_i, p_i)
        idx = r_i * MAX_P + (p_i - 1)
        seuil_e = belief.parcel_expected_seuil[idx]
        s_prob = belief.parcel_strike_prob[idx]
        if obs.mode >= 2 and obs.parcel_has_nid(r_i, p_i) and defs == 1:
            return base + 350.0
        if s_prob > 0.15 and (tot_def - 1) < seuil_e <= tot_def:
            return base + 360.0 * min(1.5, s_prob)
        if tot_def - 1 >= seuil_e:
            return base - 190.0
    return base


def resolve_step2_full_with_ticks(
    state: GameState,
    scorer: TargetScorer,
    *,
    k_max_passes: int | None = None,
    epsilon_base: float = 28.0,
    epsilon_step: float = 12.0,
    counterfactual_open_paravents: bool = False,
    obs_provider: ObsProvider | None = None,
    urgency_obs_provider: ObsProvider | None = None,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
    target_filter: TargetFilter | None = None,
    on_after_def2_init: Callable[[GameState], None] | None = None,
    post_revision_hook: Callable[[GameState], int] | None = None,
    telemetry: Any | None = None,
    on_decision: DecisionCallback | None = None,
) -> dict[str, int]:
    """Résout intégralement l'Étape 2 (2.1 en Ticks 1..3 puis 2.2 en Ticks 1..3 + révision)."""
    cfg = state.cfg
    n = cfg.n_players
    urg_provider = urgency_obs_provider if urgency_obs_provider is not None else obs_provider
    clear_step2_pending_wait(state)

    if state.step == STEP_2_1_DEF1:
        rem_1 = [s for s in range(n) if state.get_player_def_loc_raw(s, 0) == 0]
        for current_tick in (1, 2, 3):
            if not rem_1:
                break
            tick_items: list[tuple[int, int, float]] = []
            for s in rem_1:
                obs_u = _get_isolated_obs(
                    state,
                    s,
                    counterfactual_open_paravents=counterfactual_open_paravents,
                    obs_provider=urg_provider,
                )
                bel_u = build_belief_summary(obs_u, cfg, infer_ally_signals=infer_ally_signals)
                t_s, u_s = compute_private_urgency(obs_u, cfg, bel_u, is_first_defender=True)
                if t_s <= current_tick or current_tick == 3:
                    tick_items.append((s, current_tick, u_s))

            ordered_1 = order_seats_by_tick_and_urgency(
                tick_items, cfg, state.tour, 210 + current_tick
            )
            for s in ordered_1:
                obs_s = _get_isolated_obs(
                    state,
                    s,
                    counterfactual_open_paravents=counterfactual_open_paravents,
                    obs_provider=obs_provider,
                )
                bel_s = build_belief_summary(obs_s, cfg, infer_ally_signals=infer_ally_signals)
                legal_1 = _filter_legal_targets(
                    list_legal_targets(state, s, is_first_defender=True),
                    target_filter,
                    is_first_defender=True,
                    fallback_if_empty=True,
                )
                if not legal_1:
                    if on_decision is not None:
                        on_decision(
                            state,
                            DecisionRequest(
                                s,
                                DEC_POSE_DEFENSEUR_1,
                                (("PASSER_IMPASSE",),),
                                {"tour": state.tour, "step": "2.1"},
                            ),
                            ("PASSER_IMPASSE",),
                        )
                    apply_step2_def1(
                        state, s, ("PASSER_IMPASSE",), check_legal=False, telemetry=telemetry
                    )
                else:
                    t_best, _ = _pick_best_target_isolated(
                        obs_s,
                        cfg,
                        bel_s,
                        legal_1,
                        scorer,
                        is_first_defender=True,
                        sous_etape_salt=210 + current_tick,
                    )
                    if (
                        cfg.accessories_enabled
                        and cfg.peuples[s] == "H"
                        and state.get_humain_chaman_archetype(0) == CHAMAN_NONE
                    ):
                        dec_ch = DecisionRequest(
                            s,
                            DEC_HUMAIN_CHAMAN_2_1,
                            (CHAMAN_TAMBOUR, CHAMAN_CHANT),
                            {"tour": state.tour, "step": "2.1"},
                        )
                        acc_hook_21 = getattr(scorer, "choose_step2_accessory", None)
                        if acc_hook_21 is not None:
                            cand_ch = acc_hook_21(obs_s, cfg, bel_s, dec_ch)
                            chosen_ch = (
                                int(cand_ch)
                                if cand_ch in (CHAMAN_TAMBOUR, CHAMAN_CHANT)
                                else select_humain_chaman_2_1(obs_s, cfg, t_best)
                            )
                        else:
                            chosen_ch = select_humain_chaman_2_1(obs_s, cfg, t_best)
                        state.set_humain_chaman_archetype(0, chosen_ch)
                        if telemetry is not None:
                            telemetry.record_player_decision(state, s)
                        if on_decision is not None:
                            on_decision(state, dec_ch, chosen_ch)
                    if on_decision is not None:
                        on_decision(
                            state,
                            DecisionRequest(
                                s,
                                DEC_POSE_DEFENSEUR_1,
                                legal_1,
                                {"tour": state.tour, "step": "2.1"},
                            ),
                            t_best,
                        )
                    apply_step2_def1(state, s, t_best, check_legal=False, telemetry=telemetry)
                    _apply_step2_tick_accessories(
                        state,
                        s,
                        t_best,
                        obs_s,
                        bel_s,
                        scorer=scorer,
                        emit_private_signals=emit_private_signals,
                        telemetry=telemetry,
                        on_decision=on_decision,
                    )
                rem_1.remove(s)
        advance_step2_to_2_2(state, telemetry=telemetry)

    if state.step == STEP_2_2_DEF2:
        return resolve_step2_2_from_state(
            state,
            scorer,
            k_max_passes=k_max_passes,
            epsilon_base=epsilon_base,
            epsilon_step=epsilon_step,
            counterfactual_open_paravents=counterfactual_open_paravents,
            obs_provider=obs_provider,
            urgency_obs_provider=urgency_obs_provider,
            infer_ally_signals=infer_ally_signals,
            emit_private_signals=emit_private_signals,
            target_filter=target_filter,
            on_after_def2_init=on_after_def2_init,
            post_revision_hook=post_revision_hook,
            telemetry=telemetry,
            on_decision=on_decision,
        )
    return {"passes_executed": 0, "revision_moves": 0}
