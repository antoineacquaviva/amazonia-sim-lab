"""Croyance bayésienne isolée, Ticks discrets 1..3 et révision muette 2.2 Cœur V8.0 (stdlib PyPy 3.11)."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from bots.bot_b0 import resolve_v8_strike_target_obs
from engine.core_engine import (
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    advance_step2_to_2_2,
    apply_mammifere_duel_choice,
    apply_step2_def1,
    apply_step2_def2,
    apply_step2_revision,
    finish_step2_to_3_1,
    list_duel_options_for_m,
    list_legal_targets,
)
from engine.primitives import DecisionRequest
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CAMPEMENT_CAP,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_NONE,
    CHAMAN_TAMBOUR,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PIEGE_ACTIF,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_4_1_ENGAGEMENT,
    SYNERGY_META,
    TRACK_LEN,
    GameConfig,
    GameState,
    HandObs,
    PlayerObservation,
    bonus_draws_for_tour,
    col_advances_towards_heart,
    is_saboteur_card,
    machine_card_code,
    unpack_machine_card,
    v9_tactic_advances_towards_heart,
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
    "resolve_v8_strike_target_obs",
    "select_best_vigie_target",
    "select_humain_chaman_2_1",
    "softmax_select_index",
)

NUM_PARCELS: int = 30

# Lois exactes sur 2d6 et 1d6 équilibrés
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
# Pour O (choisit le meilleur de ses 2d6, favorisant modérément les colonnes non-marche 3,4,6 ou Rêves)
_OISEAU_2D6_PROBS: tuple[float, ...] = (
    5.0 / 36.0,
    5.0 / 36.0,
    8.0 / 36.0,
    7.0 / 36.0,
    4.0 / 36.0,
    7.0 / 36.0,
)

TargetScorer = Callable[
    [PlayerObservation, GameConfig, "BeliefSummary", tuple[Any, ...], bool], float
]
TargetFilter = Callable[[tuple[Any, ...], bool], bool]
DecisionCallback = Callable[[GameState, DecisionRequest, Any], None]
ObsProvider = Callable[[GameState, int], PlayerObservation]


class BlindParaventObservation:
    """Vue aveugle sur tous les paravents (y compris le sien) avant l'ouverture Étape 4 (zéro accès _buf/_snap)."""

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

    def discarded_die_of(self, _seat: int) -> int | None:
        return None

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)


def make_blind_observation(state: GameState, seat: int) -> PlayerObservation:
    """Construit une observation physiquement purgée de tous les paravents (y compris `seat`) avant Étape 4."""
    if state.paravents_ouverts:
        return state.get_observation(seat)
    orig_hand = state.get_player_hand(seat)
    own_has_card = orig_hand[0] != CARD_NONE
    state.set_player_hand(seat, CARD_NONE, 0, 0)
    try:
        inner = state.get_observation(seat)
    finally:
        state.set_player_hand(seat, orig_hand[0], orig_hand[1], orig_hand[2])
    return BlindParaventObservation(inner, own_has_card)  # type: ignore[return-value]


_ALL_30_SLOTS: tuple[str, ...] = (
    *(f"G{i}" for i in range(1, 16)),
    *(f"R{i}" for i in range(1, 11)),
    *(f"M{i}" for i in range(1, 6)),
)


def is_tile_text_active(cfg: GameConfig, tile_id: str | None) -> bool:
    """Vrai si l'emplacement est actif (non `NEUTRE`) en Mode 3 ou 4."""
    if tile_id is None or cfg.mode < 3:
        return False
    return cfg.profile_for_slot(tile_id) is not None


def any_tile_text_active(cfg: GameConfig, tile_ids: tuple[str, ...] | None = None) -> bool:
    """Vrai si au moins un emplacement de `tile_ids` (ou du catalogue 30 tuiles) est non `NEUTRE`."""
    if cfg.mode < 3:
        return False
    slots = tile_ids if tile_ids is not None else _ALL_30_SLOTS
    return any(cfg.profile_for_slot(tid) is not None for tid in slots)


def is_r7_active_at_rank_obs(_obs: PlayerObservation, _cfg: GameConfig, _rank_1_6: int) -> bool:
    return False


def is_r8_charge_at_rank_obs(_obs: PlayerObservation, _cfg: GameConfig, _rank_1_6: int) -> bool:
    return False


def resolve_tactique_targets_obs(
    obs: PlayerObservation,
    cfg: GameConfig,
    ray: int,
    pos_m: int,
    t_code: int,
) -> tuple[int, ...]:
    """Retourne la parcelle locale visée sur `ray` si la frappe reste sur `ray`, ou `()` si Débordement voisin."""
    res = resolve_v8_strike_target_obs(obs, cfg, ray, pos_m, t_code)
    if res is None:
        return ()
    t_ray, t_p, _s, _sdr, _tdr = res
    return (t_p,) if t_ray == ray else ()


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
    """Résumé bayésien V8 calculé exclusivement depuis PlayerObservation (zéro fuite _buf)."""

    p_neighbor_sabotage: float
    drew_sabotage_or_none: bool
    own_machine_cancelled_by_reve: bool
    parcel_strike_prob: tuple[float, ...]
    parcel_expected_seuil: tuple[float, ...]
    parcel_bulldo_prob: tuple[float, ...]
    reve_open_prob_by_rank: tuple[float, ...]
    coop_lisiere_signals: int
    coop_furtivite_signals: int = 0
    parcel_charge_prob: tuple[float, ...] = ()  # En V8 : prob de Coupe rase / avancée critique
    own_machine_cancel_prob: float = 0.0
    coop_depot_signals: int = 0
    ray_inspection_prob: tuple[float, ...] = ()
    parcel_coupe_rase_prob: tuple[float, ...] = ()
    column_expected_machines: tuple[float, ...] = ()
    coop_reve_signals: int = 0
    infer_ally_signals: bool = True


@dataclass(frozen=True, slots=True)
class OpenPreRevealSummary:
    """Décomposition exacte des attaques connues et du sac restant en paravents ouverts pré-Étape 4."""

    entries_by_rank: tuple[tuple[tuple[int, int, int, int, int, int, int], ...], ...]
    remaining_bag_after_cas_a: tuple[int, ...]
    insp_prob: tuple[float, ...]
    patron_drawer_seat: int | None
    own_altered_cancelled: bool


def _col_advances_obs(obs: PlayerObservation, cfg: GameConfig, col_1_6: int) -> bool:
    if cfg.is_v90:
        return v9_tactic_advances_towards_heart(obs.v9_active_col_tactic(col_1_6))
    return col_advances_towards_heart(col_1_6)


def _public_unseen_bag_and_hands_pool(obs: PlayerObservation) -> list[int]:
    """Reconstruit exactement le multi-ensemble des jetons présents dans `(sac ∪ paravents fermés)`."""
    n = obs.n_players
    pool: list[int] = []
    if obs.cfg.is_v90:
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if obs.is_machine_token_boxed(r, mt):
                    continue
                if obs.machine_marker_kind(r, mt) == 1:  # MARKER_MACHINE_TOKEN sur la piste
                    continue
                pool.append(machine_card_code(r, mt))
        for _ in range(obs.public_saboteurs_in_cycle_count()):
            pool.append(CARD_SABOTAGE)
        if obs.patron_figurine_ray is None:
            pool.append(CARD_PATRON)
        return pool

    disc = list(obs.turn_discard_cards)

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if obs.is_machine_token_boxed(r, mt):
                continue
            code = machine_card_code(r, mt)
            mk = obs.machine_marker_kind(r, mt)
            if mk == 1:  # MARKER_MACHINE_TOKEN sur la piste
                continue
            if code in disc:
                disc.remove(code)
                continue
            pool.append(code)

    sab_circ = obs.sabotage_in_circulation
    for _ in range(sab_circ):
        if CARD_SABOTAGE in disc:
            disc.remove(CARD_SABOTAGE)
        else:
            pool.append(CARD_SABOTAGE)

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
                pool.append(CARD_PATRON)

    return pool


def extract_open_pre_reveal_attacks(
    obs: PlayerObservation, cfg: GameConfig
) -> OpenPreRevealSummary:
    """Résout exactement les mains ouvertes `0..N-1`, Le Patron et le sac restant avant Temps 1."""
    n = obs.n_players
    own_seat = obs.observer_seat
    remaining_bag = _public_unseen_bag_and_hands_pool(obs)
    entries_by_rank: list[list[tuple[int, int, int, int, int, int, int]]] = [
        [] for _ in range(TRACK_LEN)
    ]
    patron_seat: int | None = None
    own_altered_cancelled = False
    revealed_machines: set[tuple[int, int]] = set()
    seat_o = cfg.seat_of_peuple("O")
    no_blank = cfg.is_v81_or_v90

    for s in range(n):
        h = obs.hand_of(s)
        if not h.has_card or h.card is None or h.card == CARD_NONE:
            continue
        if cfg.is_v90 and is_saboteur_card(h.card):
            if CARD_SABOTAGE in remaining_bag:
                remaining_bag.remove(CARD_SABOTAGE)
            continue
        if h.card in remaining_bag:
            remaining_bag.remove(h.card)
        if h.card == CARD_PATRON:
            patron_seat = s
            continue
        if 1 <= h.card <= 12:
            r_m, mt_m = unpack_machine_card(h.card)
            revealed_machines.add((r_m, mt_m))
            pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
            if st_m == MACHINE_STATUS_RETIRED or pos_m <= 0:
                continue
            if obs.machine_is_etouffee(r_m, mt_m) or (
                (not no_blank) and obs.machine_has_alteration(r_m, mt_m)
            ):
                if s == own_seat:
                    own_altered_cancelled = True
                continue
            if s == seat_o and h.d1 is not None and h.d2 is not None:
                # O choisira son meilleur dé à l'ouverture (préférer Rêve à capacité d'étouffement active ou colonne non-marche)
                col_m = (
                    h.d2
                    if (obs.reve_choke_capacity(h.d2) > 0 or not _col_advances_obs(obs, cfg, h.d2))
                    else h.d1
                )
            else:
                col_m = h.lecture_m or (h.d1 or 0)
            if 1 <= col_m <= TRACK_LEN:
                entries_by_rank[col_m - 1].append((s, h.card, r_m, mt_m, pos_m, st_m, 0))

    insp_prob = [0.0] * n
    if cfg.is_v90:
        if obs.patron_figurine_ray is not None and not obs.is_ray_razed(obs.patron_figurine_ray):
            insp_prob[obs.patron_figurine_ray] = 1.0
    elif patron_seat is not None and not obs.is_ray_razed(patron_seat):
        insp_prob[patron_seat] = 1.0
        hp = obs.hand_of(patron_seat)
        d1_p = hp.d1 or 1
        d2_p = hp.d2 or d1_p
        if obs.tour >= 6:
            col_ab = d1_p
            col_bu = d1_p
        else:
            col_ab = max(d1_p, d2_p)
            col_bu = min(d1_p, d2_p)
        for idx_p, (mt_p, col_p) in enumerate(
            ((MACHINE_ABATTEUSE, col_ab), (MACHINE_BULLDOZER, col_bu))
        ):
            if (patron_seat, mt_p) in revealed_machines:
                continue
            pos_p, st_p = obs.machine_pos_status(patron_seat, mt_p)
            if (
                st_p == MACHINE_STATUS_RETIRED
                or pos_p <= 0
                or ((not no_blank) and obs.machine_has_alteration(patron_seat, mt_p))
            ):
                continue
            c_p = machine_card_code(patron_seat, mt_p)
            if c_p in remaining_bag:
                remaining_bag.remove(c_p)
            if 1 <= col_p <= TRACK_LEN:
                entries_by_rank[col_p - 1].append(
                    (patron_seat + idx_p * 6, c_p, patron_seat, mt_p, pos_p, st_p, 0)
                )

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
    """Infère la carte bayésienne V8/V9 des menaces et signaux uniquement depuis `obs` (mémoïsée)."""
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
    n = obs.n_players
    own_seat = obs.observer_seat
    own_hand = obs.hand_of(own_seat)
    seat_o = cfg.seat_of_peuple("O")
    no_blank = cfg.is_v81_or_v90
    is_v90 = cfg.is_v90

    drew_sab = (
        (not own_hand.has_card)
        or (own_hand.card == CARD_SABOTAGE)
        or (is_v90 and own_hand.card is not None and is_saboteur_card(own_hand.card))
    )
    own_cancelled = False
    own_cancel_prob = 0.0

    strike_prob = [0.0] * NUM_PARCELS
    seuil_sum = [0.0] * NUM_PARCELS
    seuil_w = [0.0] * NUM_PARCELS
    bulldo_prob = [0.0] * NUM_PARCELS
    adv_or_cr_prob = [0.0] * NUM_PARCELS
    coupe_rase_prob = [0.0] * NUM_PARCELS
    reve_prob = [0.0] * TRACK_LEN
    col_machines = [0.0] * TRACK_LEN
    insp_prob = [0.0] * n
    if is_v90 and obs.patron_figurine_ray is not None and not obs.is_ray_razed(obs.patron_figurine_ray):
        insp_prob[obs.patron_figurine_ray] = 1.0

    # Signaux coopératifs alliés (chantiers 1/2 et Campement 1/2 ouverts par d'autres joueurs)
    own_l1 = obs.player_def1_lisiere_slot(own_seat)
    own_l2 = obs.player_def2_lisiere_slot(own_seat)
    lis_signals = 0
    if obs.mode >= 2:
        for slot_idx in range(len(cfg.lisiere_slots)):
            _, st_l, nb_c = obs.lisiere_tile_info(slot_idx)
            own_on_slot = (1 if own_l1 == slot_idx else 0) + (1 if own_l2 == slot_idx else 0)
            if cfg.can_place_defender_on_lisiere_status(st_l) and nb_c == 1 and own_on_slot == 0:
                lis_signals += 1

    own_on_depot = (1 if obs.player_def1_on_depot(own_seat) else 0) + (
        1 if obs.player_def2_on_depot(own_seat) else 0
    )
    depot_signals = (
        0
        if is_v90
        else (
            1
            if (
                obs.campement_sabotage_stock > 0
                and obs.depot_total_occupancy == 1
                and own_on_depot == 0
            )
            else 0
        )
    )
    own_r1 = obs.player_def1_reve_case(own_seat)
    own_r2 = obs.player_def2_reve_case(own_seat)
    reve_signals = sum(
        1
        for c_rk in range(1, TRACK_LEN + 1)
        if obs.reve_at_case(c_rk) > 0
        and obs.reve_activation_defenders(c_rk) == 1
        and own_r1 != c_rk
        and own_r2 != c_rk
    )

    def _accumulate_machine_col_strike(
        m_ray: int,
        m_type: int,
        col_1_6: int,
        prob: float,
        *,
        apply_reve_choke: bool = True,
    ) -> float:
        """Ajoute une attaque de `(m_ray, m_type)` en colonne `col_1_6` avec probabilité `prob`.

        Retourne la probabilité d'exécution effective après éventuel étouffement par un Rêve défendu.
        """
        if prob <= 1e-6 or not (1 <= col_1_6 <= TRACK_LEN):
            return 0.0
        pos_m, st_m = obs.machine_pos_status(m_ray, m_type)
        if st_m == MACHINE_STATUS_RETIRED or pos_m <= 0:
            return 0.0
        if obs.machine_is_etouffee(m_ray, m_type) or (
            (not no_blank) and obs.machine_has_alteration(m_ray, m_type)
        ):
            return 0.0

        col_idx = col_1_6 - 1
        col_machines[col_idx] += prob
        eff_prob = prob
        if obs.reve_at_case(col_1_6) > 0:
            reve_prob[col_idx] = min(1.0, reve_prob[col_idx] + prob)
            if apply_reve_choke:
                choke_cap = obs.reve_choke_capacity(col_1_6)
                if no_blank:
                    if choke_cap >= 1:
                        eff_prob = prob * 0.12
                else:
                    if choke_cap >= 2:
                        eff_prob = 0.0
                    elif choke_cap == 1:
                        eff_prob = prob * 0.18
        if eff_prob <= 1e-6:
            return 0.0

        res = resolve_v8_strike_target_obs(obs, cfg, m_ray, pos_m, col_1_6, m_type=m_type)
        if res is None:
            return 0.0
        t_ray, t_p, seuil, started_dr, t_is_dr = res

        # En V8.0 uniquement : frappe à blanc possible ; zéro frappe à blanc en V8.1/V9.0
        if (not no_blank) and m_type == MACHINE_ABATTEUSE and obs.parcel_arbres(t_ray, t_p) == 0 and not t_is_dr:
            return 0.0

        idx = t_ray * MAX_P + (t_p - 1)
        strike_prob[idx] = min(3.0, strike_prob[idx] + eff_prob)
        seuil_sum[idx] += eff_prob * float(seuil)
        seuil_w[idx] += eff_prob
        patron_coupe_rase = (
            is_v90
            and obs.patron_figurine_ray == t_ray
            and obs.parcel_arbres(t_ray, t_p) >= 1
            and not cfg.v90_patron_no_coupe_rase
        )
        if m_type == MACHINE_BULLDOZER or t_is_dr or patron_coupe_rase:
            bulldo_prob[idx] = min(1.5, bulldo_prob[idx] + eff_prob)
        is_alt = no_blank and obs.machine_has_alteration(m_ray, m_type)
        if t_is_dr or patron_coupe_rase:
            coupe_rase_prob[idx] = min(2.0, coupe_rase_prob[idx] + eff_prob)
            adv_or_cr_prob[idx] = min(2.0, adv_or_cr_prob[idx] + eff_prob)
        elif (not is_alt) and _col_advances_obs(obs, cfg, col_1_6) and not started_dr:
            adv_or_cr_prob[idx] = min(2.0, adv_or_cr_prob[idx] + 0.65 * eff_prob)
        return eff_prob

    # Cas 1 : Après l'Engagement (Étape 4 Temps 2..Étape 5/6) — lire directement les marqueurs posés sur la piste !
    if obs.paravents_ouverts and obs.step > STEP_4_1_ENGAGEMENT:
        p_sab_post = 0.0
        for r_i in range(n):
            if obs.is_ray_under_patron_inspection(r_i):
                insp_prob[r_i] = 1.0
            for mt_i in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                col_i = obs.machine_engaged_col(r_i, mt_i)
                if col_i > 0 and not obs.machine_attacked_this_turn(r_i, mt_i):
                    _accumulate_machine_col_strike(
                        r_i,
                        mt_i,
                        col_i,
                        1.0,
                        apply_reve_choke=(obs.step <= 44),
                    )
    # Cas 2 : Paravents ouverts avant Temps 1 (B2_OPEN / OMNISCIENT à l'Étape 2)
    elif obs.paravents_ouverts:
        open_pre = extract_open_pre_reveal_attacks(obs, cfg)
        p_sab_post = 0.0
        insp_prob = list(open_pre.insp_prob)
        if open_pre.own_altered_cancelled:
            own_cancelled = True
            own_cancel_prob = 1.0

        engaged_open: set[tuple[int, int]] = set()
        for rank_idx in range(TRACK_LEN):
            col_1_6 = rank_idx + 1
            entries_rk = open_pre.entries_by_rank[rank_idx]
            cap_k = obs.reve_choke_capacity(col_1_6) if obs.reve_at_case(col_1_6) > 0 else 0
            # Trier par danger décroissant pour savoir quelles machines survivent à l'étouffement
            ordered_e = sorted(
                entries_rk,
                key=lambda e: (e[4], 1 if e[3] == MACHINE_BULLDOZER else 0),
                reverse=True,
            )
            for idx_e, (s_e, _c_e, r_m, mt_m, _pos_m, _st_m, _r) in enumerate(ordered_e):
                engaged_open.add((r_m, mt_m))
                col_machines[rank_idx] += 1.0
                if idx_e < cap_k:
                    if s_e == own_seat:
                        own_cancelled = True
                        own_cancel_prob = 1.0
                    continue
                _accumulate_machine_col_strike(r_m, mt_m, col_1_6, 1.0, apply_reve_choke=False)

        rem_bag = open_pre.remaining_bag_after_cas_a
        n_bonus = 0 if is_v90 else bonus_draws_for_tour(obs.tour)
        if rem_bag and n_bonus > 0:
            if cfg.is_v81:
                avail_bag_m = [
                    c_b
                    for c_b in rem_bag
                    if 1 <= c_b <= 12 and unpack_machine_card(c_b) not in engaged_open
                ]
                p_pick = min(1.0, float(n_bonus) / float(len(avail_bag_m))) if avail_bag_m else 0.0
            else:
                p_pick = min(1.0, float(n_bonus) / float(len(rem_bag)))
            for c_b in rem_bag:
                if not (1 <= c_b <= 12):
                    continue
                r_b, mt_b = unpack_machine_card(c_b)
                if (r_b, mt_b) in engaged_open:
                    continue
                for col_1_6 in range(1, TRACK_LEN + 1):
                    _accumulate_machine_col_strike(
                        r_b, mt_b, col_1_6, p_pick * _MAX_2D6_PROBS[col_1_6 - 1]
                    )
    # Cas 3 : Paravents fermés (Étape 1 / Étape 2 en jeu réel muet)
    else:
        pool = _public_unseen_bag_and_hands_pool(obs)
        unknown_seats: list[int] = []
        known_machines: set[tuple[int, int]] = set()

        for s in range(n):
            h = obs.hand_of(s)
            if not h.has_card:
                continue
            if h.card is None:
                unknown_seats.append(s)
                continue
            if is_v90 and is_saboteur_card(h.card):
                if CARD_SABOTAGE in pool:
                    pool.remove(CARD_SABOTAGE)
                continue
            if h.card in pool:
                pool.remove(h.card)
            if 1 <= h.card <= 12:
                rm, mt = unpack_machine_card(h.card)
                known_machines.add((rm, mt))
                if (not no_blank) and obs.machine_has_alteration(rm, mt):
                    if s == own_seat:
                        own_cancelled = True
                        own_cancel_prob = 1.0
                    continue
                if s == seat_o and h.d1 is not None and h.d2 is not None:
                    # O évalue son meilleur des 2 dés
                    d_a, d_b = h.d1, h.d2
                    adv_a = _col_advances_obs(obs, cfg, d_a)
                    adv_b = _col_advances_obs(obs, cfg, d_b)
                    pref = (
                        d_b
                        if (obs.reve_choke_capacity(d_b) > 0 or (adv_a and not adv_b))
                        else d_a
                    )
                    exec_p = _accumulate_machine_col_strike(rm, mt, pref, 1.0)
                else:
                    col_k = h.lecture_m or (h.d1 or 0)
                    exec_p = _accumulate_machine_col_strike(rm, mt, col_k, 1.0)
                if s == own_seat and exec_p < 0.25:
                    own_cancelled = exec_p <= 1e-6
                    own_cancel_prob = 1.0 - exec_p
            elif (not is_v90) and h.card == CARD_PATRON:
                # Le joueur `s` détient Le Patron sous son paravent !
                insp_prob[s] = 1.0
                d1_p = h.d1 or 1
                d2_p = h.d2 or d1_p
                col_ab = d1_p if obs.tour >= 6 else max(d1_p, d2_p)
                col_bu = d1_p if obs.tour >= 6 else min(d1_p, d2_p)
                denom_p = max(1, len(pool))
                n_unk = len(unknown_seats)
                # Probabilité que la machine de `s` ne soit PAS sous un paravent allié
                p_avail = max(0.0, 1.0 - float(n_unk) / float(max(1, denom_p)))
                for mt_p, cp in ((MACHINE_ABATTEUSE, col_ab), (MACHINE_BULLDOZER, col_bu)):
                    c_code = machine_card_code(s, mt_p)
                    if c_code in pool:
                        _accumulate_machine_col_strike(s, mt_p, cp, max(0.35, p_avail))

        sab_rem = sum(1 for c in pool if c == CARD_SABOTAGE)
        unseen_machine_codes = [c for c in pool if 1 <= c <= 12]
        if is_v90:
            # En V9.0, Le Patron n'est JAMAIS sous un paravent fermé et il y a 0 tirage bonus :
            # l'urne des paravents fermés ne contient que les machines et Saboteurs non vus.
            patron_rem = 0
            denom = max(1, len(unseen_machine_codes) + sab_rem)
        else:
            patron_rem = 1 if CARD_PATRON in pool else 0
            denom = max(1, len(pool))
        p_sab_prior = float(sab_rem) / float(denom)

        coop_ev = min(3, lis_signals + depot_signals) if infer_ally_signals else 0
        if p_sab_prior > 0.0 and coop_ev > 0:
            lr = 1.0 + 0.25 * coop_ev
            odds = (p_sab_prior / max(1e-6, 1.0 - p_sab_prior)) * lr
            p_sab_post = odds / (1.0 + odds)
        else:
            p_sab_post = p_sab_prior

        n_unk = len(unknown_seats)
        n_bonus = 0 if is_v90 else bonus_draws_for_tour(obs.tour)
        # Loi des dés d'un joueur adverse inconnu (V9 : 1d6 uniforme T1..T7 sauf O 2d6 ; V8 : min(2d6) T1..T5, 1d6 T6..T8)
        unk_has_o = (seat_o is not None) and (seat_o in unknown_seats)
        base_player_probs = _UNIFORM_1D6_PROBS if (is_v90 or obs.tour >= 6) else _MIN_2D6_PROBS
        if unk_has_o and n_unk >= 1:
            w_o = 1.0 / float(n_unk)
            player_col_probs = tuple(
                (1.0 - w_o) * base_player_probs[k] + w_o * _OISEAU_2D6_PROBS[k]
                for k in range(TRACK_LEN)
            )
        else:
            player_col_probs = base_player_probs

        # Signal Vigie de O : si O est inconnu et a orienté la Vigie vers `vr != seat_o`, légère surpondération de `vr`
        vr = obs.vigie_ray
        vigie_boost_ray = (
            vr
            if (infer_ally_signals and unk_has_o and vr is not None and vr != seat_o)
            else None
        )

        # Probabilité d'inspection Le Patron sur les sièges inconnus (V8 uniquement ; V9 déjà public)
        if (not is_v90) and patron_rem > 0 and n_unk > 0:
            p_ally_has_patron = min(1.0, float(n_unk) / float(denom))
            per_ally_pat = p_ally_has_patron / float(n_unk)
            for s_u in unknown_seats:
                if not obs.is_ray_razed(s_u):
                    insp_prob[s_u] = per_ally_pat

        # Contributions des machines encore dans `pool`
        m_rem = max(1, len(unseen_machine_codes))
        expected_non_sab_ally_draws = float(n_unk) * max(0.0, 1.0 - p_sab_post)
        if is_v90:
            p_drawn_by_ally_base = min(1.0, expected_non_sab_ally_draws / float(m_rem))
            p_bonus_per_rem = 0.0
            rem_after_allies = 1.0
        else:
            p_drawn_by_ally_base = min(0.92, expected_non_sab_ally_draws / float(m_rem + patron_rem))
            rem_after_allies = max(1.0, float(denom - n_unk))
            if cfg.is_v81:
                sum_rem_avail = max(
                    1.0,
                    sum(
                        max(
                            0.0,
                            1.0
                            - p_drawn_by_ally_base
                            - (
                                insp_prob[unpack_machine_card(cx)[0]] * 0.75
                                if unpack_machine_card(cx)[0] in unknown_seats
                                else 0.0
                            ),
                        )
                        for cx in unseen_machine_codes
                    ),
                )
                p_bonus_per_rem = min(1.0, float(n_bonus) / sum_rem_avail)
            else:
                p_bonus_per_rem = min(0.85, float(n_bonus) / rem_after_allies)

        for c_u in unseen_machine_codes:
            r_u, mt_u = unpack_machine_card(c_u)
            p_ally = p_drawn_by_ally_base
            if vigie_boost_ray == r_u:
                p_ally = min(0.96, p_ally * 1.35)
            p_pat_u = 0.0 if is_v90 else (insp_prob[r_u] * 0.75 if r_u in unknown_seats else 0.0)
            if is_v90:
                p_drawn_by_bonus = 0.0
            elif cfg.is_v81:
                p_drawn_by_bonus = max(0.0, 1.0 - p_ally - p_pat_u) * p_bonus_per_rem
            else:
                p_drawn_by_bonus = min(0.85, (1.0 - p_drawn_by_ally_base) * (float(n_bonus) / rem_after_allies))
            pat_probs = (
                _UNIFORM_1D6_PROBS
                if (is_v90 or obs.tour >= 6)
                else (_MAX_2D6_PROBS if mt_u == MACHINE_ABATTEUSE else _MIN_2D6_PROBS)
            )
            tot_scale = min(1.0, p_ally + p_drawn_by_bonus + p_pat_u)
            if tot_scale <= 1e-6:
                continue
            raw_sum = p_ally + p_drawn_by_bonus + p_pat_u
            k_norm = tot_scale / raw_sum
            for col_1_6 in range(1, TRACK_LEN + 1):
                c_idx = col_1_6 - 1
                p_col = k_norm * (
                    p_ally * player_col_probs[c_idx]
                    + p_drawn_by_bonus * _MAX_2D6_PROBS[c_idx]
                    + p_pat_u * pat_probs[c_idx]
                )
                _accumulate_machine_col_strike(r_u, mt_u, col_1_6, p_col)

    exp_seuil: list[float] = []
    for r in range(n):
        for p in range(1, MAX_P + 1):
            idx = r * MAX_P + (p - 1)
            if p <= cfg.p_max and not obs.is_route(r, p):
                if seuil_w[idx] > 1e-6:
                    exp_seuil.append(seuil_sum[idx] / seuil_w[idx])
                else:
                    exp_seuil.append(float(cfg.seuil_base_parcel(p)))
            else:
                exp_seuil.append(1.0)

    return BeliefSummary(
        p_neighbor_sabotage=p_sab_post,
        drew_sabotage_or_none=drew_sab,
        own_machine_cancelled_by_reve=own_cancelled,
        parcel_strike_prob=tuple(strike_prob),
        parcel_expected_seuil=tuple(exp_seuil),
        parcel_bulldo_prob=tuple(bulldo_prob),
        reve_open_prob_by_rank=tuple(reve_prob),
        coop_lisiere_signals=lis_signals,
        coop_furtivite_signals=0,
        parcel_charge_prob=tuple(adv_or_cr_prob),
        own_machine_cancel_prob=own_cancel_prob,
        coop_depot_signals=depot_signals,
        ray_inspection_prob=tuple(insp_prob),
        parcel_coupe_rase_prob=tuple(coupe_rase_prob),
        column_expected_machines=tuple(col_machines),
        coop_reve_signals=reve_signals,
        infer_ally_signals=bool(infer_ally_signals),
    )


def compute_private_urgency(
    obs: PlayerObservation,
    cfg: GameConfig,
    bel: BeliefSummary,
    *,
    is_first_defender: bool = True,
) -> tuple[int, float]:
    """Calcule `(tick in {1, 2, 3}, U_i in [0, 1])` depuis l'information privée du joueur."""
    own_seat = obs.observer_seat
    own_hand = obs.hand_of(own_seat)

    # 1. Sabotage / Saboteur sous paravent : Tick 1 si ouverture ou complétion d'une tuile / Campement
    if bel.drew_sabotage_or_none:
        if bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0:
            return 1, 0.94
        return 1, 0.84

    # 2. Le Patron (sous paravent en V8 ou devant son rayon en V9) : forte urgence de sécuriser son propre rayon
    if own_hand.card == CARD_PATRON or (cfg.is_v90 and obs.patron_figurine_ray == own_seat):
        own_peuple = cfg.peuples[own_seat]
        gov_active = sum(
            1
            for sl_i in range(len(cfg.lisiere_slots))
            if obs.lisiere_tile_info(sl_i)[1] == LISIERE_CONSTRUCTED
            and SYNERGY_META[obs.lisiere_tile_info(sl_i)[0]][1] == own_peuple
        )
        u_pat = min(0.95, 0.76 + 0.08 * gov_active)
        return (1 if u_pat >= 0.80 else 2), u_pat

    if bel.own_machine_cancelled_by_reve:
        return (2, 0.56) if (bel.coop_lisiere_signals > 0 or bel.coop_depot_signals > 0) else (3, 0.28)

    u_val = 0.36
    if own_hand.card is not None and 1 <= own_hand.card <= 12:
        r_m, mt_m = unpack_machine_card(own_hand.card)
        pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
        col_m = own_hand.lecture_m or (own_hand.d1 or 0)
        if st_m != MACHINE_STATUS_RETIRED and pos_m > 0 and 1 <= col_m <= 6:
            res = resolve_v8_strike_target_obs(obs, cfg, r_m, pos_m, col_m, m_type=mt_m)
            if res is not None:
                tr, tp, seuil, _sdr, t_is_dr = res
                cur_def = obs.parcel_defenseurs(tr, tp) + obs.parcel_insectes(tr, tp)
                if obs.parcel_piege(tr, tp) != PIEGE_ACTIF and cur_def < seuil:
                    can_reach = (not is_first_defender) or (tr == own_seat) or (tr == obs.vigie_ray)
                    danger = 0.66 if can_reach else 0.54
                    if t_is_dr or mt_m == MACHINE_BULLDOZER or (cfg.is_v90 and obs.patron_figurine_ray == tr and obs.parcel_arbres(tr, tp) >= 1):
                        danger += 0.20
                    u_val = max(u_val, min(0.92, danger))

    has_coop = (
        bel.coop_lisiere_signals > 0
        or bel.coop_depot_signals > 0
        or (cfg.is_v81_or_v90 and bel.coop_reve_signals > 0)
    )
    if has_coop:
        u_val = max(u_val, 0.55)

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
    kind, a, b = state.decode_def_loc(raw)
    if kind == "FORET":
        return ("FORET", a, b)
    if kind == "LISIERE":
        return ("LISIERE", a)
    if kind == "DEPOT":
        return ("DEPOT",)
    if kind == "REVE":
        return ("REVE", a)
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


def select_best_vigie_target(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    *,
    allowed_opts: tuple[Any, ...] | None = None,
    emit_private_signals: bool = True,
) -> int:
    """Choisit le rayon survivant optimal `0..N-1` pour la Vigie à la fin de l'Étape 1 (Ralliement 2.1, § 7.3)."""
    seat_o = obs.observer_seat
    own_h = obs.hand_of(seat_o)
    surviving = (
        tuple(int(r) for r in allowed_opts if isinstance(r, int))
        if allowed_opts is not None
        else tuple(r for r in range(obs.n_players) if not obs.is_ray_razed(r))
    )
    if not surviving:
        return seat_o

    eval_bel = (
        belief
        if emit_private_signals
        else build_belief_summary(
            BlindParaventObservation(obs, own_h.has_card),  # type: ignore[arg-type]
            cfg,
            infer_ally_signals=False,
        )
    )

    private_threat_ray: int | None = None
    private_threat_is_dr = False
    if emit_private_signals and own_h.card is not None and 1 <= own_h.card <= 12:
        rm, mt = unpack_machine_card(own_h.card)
        pos_m, st_m = obs.machine_pos_status(rm, mt)
        if st_m != MACHINE_STATUS_RETIRED and pos_m > 0 and (
            cfg.is_v81_or_v90 or not obs.machine_has_alteration(rm, mt)
        ):
            d1 = own_h.d1 or 1
            d2 = own_h.d2 or d1
            # Même avec le meilleur des 2 dés de O, quel rayon est menacé ?
            res1 = resolve_v8_strike_target_obs(obs, cfg, rm, pos_m, d1, m_type=mt)
            res2 = resolve_v8_strike_target_obs(obs, cfg, rm, pos_m, d2, m_type=mt)
            for res_c in (res1, res2):
                if res_c is not None:
                    tr_c, tp_c, seuil_c, _sdr, t_dr_c = res_c
                    if (not cfg.is_v81_or_v90) and mt == MACHINE_ABATTEUSE and obs.parcel_arbres(tr_c, tp_c) == 0 and not t_dr_c:
                        continue
                    if obs.parcel_piege(tr_c, tp_c) != PIEGE_ACTIF and obs.parcel_insectes(tr_c, tp_c) < seuil_c:
                        private_threat_ray = tr_c
                        private_threat_is_dr = private_threat_is_dr or t_dr_c

    best_ray = surviving[0]
    best_sc = -1e12
    cur_v = obs.vigie_ray

    for r_c in surviving:
        bel_r = belief if (emit_private_signals or r_c == seat_o) else eval_bel
        # Danger cumulé sur le rayon `r_c` (pondérant fortement le Dernier Rempart et les Seuils >= 2 qui réclament du Ralliement !)
        r_sc = 0.0
        for p_c in range(1, cfg.p_max + 1):
            if obs.is_route(r_c, p_c):
                continue
            idx = r_c * MAX_P + (p_c - 1)
            sp = bel_r.parcel_strike_prob[idx]
            cr_p = bel_r.parcel_coupe_rase_prob[idx] if bel_r.parcel_coupe_rase_prob else 0.0
            seuil_b = cfg.seuil_base_parcel(p_c)
            if obs.parcel_piege(r_c, p_c) == PIEGE_ACTIF:
                sp *= 0.25
                cr_p *= 0.25
            # Le Ralliement 2.1 est surtout précieux quand un allié seul (1 pion en 2.1) ne suffit pas à parer Seuil >= 2 !
            need_rally = 1.45 if (seuil_b - obs.parcel_insectes(r_c, p_c)) >= 2 else 0.75
            r_sc += need_rally * (
                sp * (22.0 * obs.parcel_arbres(r_c, p_c) + 18.0) + cr_p * 65.0
            )
        # Pression structurelle : machines profondes (p >= 4) sans Altération sur `r_c`
        for mt_c in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos_c, st_c = obs.machine_pos_status(r_c, mt_c)
            if st_c != MACHINE_STATUS_RETIRED and pos_c >= 4 and not obs.machine_has_alteration(r_c, mt_c):
                r_sc += 28.0 + (12.0 if mt_c == MACHINE_BULLDOZER else 0.0)

        if private_threat_ray == r_c and r_c != seat_o:
            r_sc += 95.0 if private_threat_is_dr else 62.0
        elif private_threat_ray == r_c and r_c == seat_o:
            r_sc += 75.0 if private_threat_is_dr else 40.0

        # Si O n'a aucune menace pressante sur son propre rayon, ouvrir le Ralliement à un allié exposé est plus utile
        # que de laisser la Vigie redondante sur le propre rayon de O (qui a déjà droit à son propre rayon en 2.1 !)
        if r_c == seat_o and private_threat_ray != seat_o:
            r_sc -= 14.0
        if cur_v == r_c:
            r_sc += 2.0  # Légère hystérésis anti-bruit à égalité stricte

        if r_sc > best_sc + 1e-9:
            best_sc = r_sc
            best_ray = r_c

    return best_ray


def select_humain_chaman_2_1(
    obs: PlayerObservation,
    cfg: GameConfig,
    target: tuple[Any, ...],
) -> int:
    """Arbitre l'archétype du 1er Défenseur Humain (Tambour vs Chant) selon la cible 2.1 (§ 7.4)."""
    if target[0] in ("REVE", "REVE_ACTIVATION"):
        col_r = int(target[1])
        # Si un autre Rêve bloque à gauche ou si col_r >= 3 et Sommeil recherché -> Chant Passe-Muraille !
        has_blocker_left = any(obs.reve_at_case(c) > 0 for c in range(1, col_r))
        exp_m = 0.0
        bel = build_belief_summary(obs, cfg)
        if bel.column_expected_machines and 1 <= col_r <= TRACK_LEN:
            exp_m = bel.column_expected_machines[col_r - 1]
        # En Acte 3 ou sur colonne très chargée (>= 1.35 machines attendues), Tambour (2 étouffements) prime !
        if exp_m >= 1.35 or (obs.tour >= 6 and exp_m >= 0.95):
            return CHAMAN_TAMBOUR
        if has_blocker_left or (col_r == 2 and obs.reve_at_case(1) == 0 and not obs.post_early_victory):
            return CHAMAN_CHANT
        return CHAMAN_CHANT if col_r >= 2 else CHAMAN_TAMBOUR

    # Si H pose son 1er pion hors Rêve (ex: Forêt/Lisière), garder le Chant ou le Tambour en main pour le 2e pion !
    # Si un Rêve actif existe sur une colonne menacée par >= 2 machines ou en Acte 3, garder Tambour pour Def2 (-> poser Chant en Def1)
    any_reve_heavy = False
    bel = build_belief_summary(obs, cfg)
    for c in range(1, TRACK_LEN + 1):
        if obs.reve_at_case(c) > 0:
            em = bel.column_expected_machines[c - 1] if bel.column_expected_machines else 0.0
            if em >= 1.25 or obs.tour >= 6:
                any_reve_heavy = True
                break
    return CHAMAN_CHANT if any_reve_heavy else CHAMAN_TAMBOUR


def _choose_duel_for_m_step2(
    state: GameState,
    seat_m: int,
    obs: PlayerObservation,
    belief: BeliefSummary,
) -> tuple[Any, ...] | None:
    """Évalue la meilleure option de Duel mono-face pour M après une pose en forêt à l'Étape 2 (§ 7.1)."""
    d_opts = list_duel_options_for_m(state, seat_m)
    if not d_opts:
        return None

    def _duel_value_on_parcel(r: int, p: int) -> float:
        if obs.is_route(r, p):
            return -100.0
        dr = obs.dernier_rempart_of_ray(r)
        val = 0.0
        # 1. Machine sur (r, p) empêchée de quitter (r, p) vers le cœur (désactivé en V9.0 et sous sonde probe_duel_entry_only)
        if not (state.cfg.probe_duel_entry_only or state.cfg.is_v90) and dr is not None and p < dr:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos_m, st_m = obs.machine_pos_status(r, mt)
                if st_m != MACHINE_STATUS_RETIRED and pos_m == p and not obs.machine_has_alteration(r, mt):
                    val += 55.0 + (22.0 if p == dr - 1 else 0.0) + (12.0 if mt == MACHINE_BULLDOZER else 0.0)
        # 2. Machine juste en amont de (r, p) empêchée d'entrer sur (r, p) (notamment si (r, p) est le Dernier Rempart !)
        prev_p = obs.next_non_razed_towards_border(r, p)
        if prev_p is not None:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos_m, st_m = obs.machine_pos_status(r, mt)
                if st_m != MACHINE_STATUS_RETIRED and pos_m == prev_p and not obs.machine_has_alteration(r, mt):
                    val += 52.0 + (35.0 if dr == p else 0.0) + (12.0 if mt == MACHINE_BULLDOZER else 0.0)
        # Pénalité si la parcelle risque fortement une Percée non parée ce tour (qui renverrait le Duel en réserve)
        idx = r * MAX_P + (p - 1)
        sp = belief.parcel_strike_prob[idx]
        cur_def = obs.parcel_defenseurs(r, p) + obs.parcel_insectes(r, p)
        if obs.parcel_piege(r, p) != PIEGE_ACTIF and cur_def < belief.parcel_expected_seuil[idx] and sp > 0.35:
            val -= 45.0 * sp
        return val

    cur_duel = state.get_duel_parcel()
    cur_val = _duel_value_on_parcel(cur_duel[0], cur_duel[1]) if cur_duel is not None else 5.0
    best_opt: tuple[Any, ...] = ("PASSER",)
    best_val = cur_val

    for opt in d_opts:
        if opt[0] == "POSER_DUEL":
            r_d, p_d = int(opt[1]), int(opt[2])
            v = _duel_value_on_parcel(r_d, p_d)
            if v > best_val + 4.0:
                best_val = v
                best_opt = opt
    return best_opt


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
    """Active le Duel de M lors d'une pose en forêt à l'Étape 2 (la Vigie ayant été orientée en 1.3)."""
    _ = emit_private_signals
    cfg = state.cfg
    if not cfg.accessories_enabled or cfg.peuples[seat] != "M" or target[0] != "FORET":
        return
    d_opts = list_duel_options_for_m(state, seat)
    if not d_opts:
        return
    dec_m = DecisionRequest(
        seat,
        DEC_MAMMIFERE_DUEL_2,
        d_opts,
        {"tour": state.tour, "step": "2"},
    )
    acc_hook = getattr(scorer, "choose_step2_accessory", None) if scorer is not None else None
    choice_m: Any = None
    if acc_hook is not None:
        cand_m = acc_hook(obs, cfg, belief, dec_m)
        if cand_m in d_opts:
            choice_m = cand_m
    if choice_m is None:
        choice_m = _choose_duel_for_m_step2(state, seat, obs, belief) or ("PASSER",)
    if telemetry is not None:
        telemetry.record_player_decision(state, seat)
    if on_decision is not None:
        on_decision(state, dec_m, choice_m)
    apply_mammifere_duel_choice(state, seat, choice_m, telemetry=telemetry)


def resolve_step2_2_from_state(
    state: GameState,
    scorer: TargetScorer,
    *,
    k_max_passes: int | None = None,
    epsilon_base: float = 24.0,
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
    """Résout l'Étape 2.2 V8 (pose initiale Ticks 1..3 + passes de révision muette + retrait orphelins 1/2)."""
    cfg = state.cfg
    n = cfg.n_players
    max_passes = (
        0
        if cfg.is_v90
        else (
            min(4, max(0, k_max_passes))
            if k_max_passes is not None
            else min(4, max(0, cfg.max_revision_passes))
        )
    )
    urg_provider = urgency_obs_provider if urgency_obs_provider is not None else obs_provider
    state._continuation.clear()

    # 1. Pose initiale du 2e Défenseur en Ticks discrets t = 1, 2, 3
    remaining = [
        s
        for s in range(n)
        if (
            state.next_hand_defender_idx(s) is not None
            if cfg.is_v90
            else state.get_player_def_loc_raw(s, 1) == 0
        )
    ]
    face_tag = "POSER_DEFINITIF" if cfg.is_v90 else "POSER_REFLEXION"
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
            if telemetry is not None:
                telemetry.record_player_decision(state, s)
            if not legal_2:
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_2,
                            (("PASSER_IMPASSE",),),
                            {"tour": state.tour, "step": "2.2", "phase": "init"},
                        ),
                        ("PASSER_IMPASSE",),
                    )
                apply_step2_def2(state, s, ("PASSER_IMPASSE",), telemetry=telemetry)
                state.set_player_def2_definitif(s, True)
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
                choice_init = (face_tag, target_2)
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_2,
                            tuple((face_tag, t) for t in legal_2),
                            {"tour": state.tour, "step": "2.2", "phase": "init"},
                        ),
                        choice_init,
                    )
                apply_step2_def2(state, s, choice_init, telemetry=telemetry)
                if max_passes == 0:
                    state.set_player_def2_definitif(s, True)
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
                if telemetry is not None:
                    telemetry.record_player_decision(state, s)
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
                apply_step2_revision(
                    state, s, ("DEPLACER_REFLEXION", best_alt), telemetry=telemetry
                )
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

        if moved_in_pass == 0:
            break

    # 3. Retrait en fin de révision des 2es Défenseurs restés orphelins (1/2) sur une tuile Recto ou le Campement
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
                _, st_lo, nb_co = obs_s.lisiere_tile_info(int(cur_sp[1]))
                is_orphan = cfg.can_place_defender_on_lisiere_status(st_lo) and nb_co == 1
            if not is_orphan:
                continue

            def _is_viable_fallback(cand_t: tuple[Any, ...], o_ref: PlayerObservation) -> bool:
                ck = cand_t[0]
                if ck == "DEPOT":
                    return (
                        o_ref.campement_sabotage_stock > 0
                        and o_ref.depot_total_occupancy == CAMPEMENT_CAP - 1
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
                    if telemetry is not None:
                        telemetry.record_player_decision(state, s)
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
                    apply_step2_revision(
                        state, s, ("DEPLACER_REFLEXION", fallback_t), telemetry=telemetry
                    )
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
    if kind in ("REVE", "REVE_ACTIVATION"):
        _, case_c = cur_spot
        c_i = int(case_c)
        own_hand = obs.hand_of(obs.observer_seat)
        own_hits = (
            own_hand.card is not None
            and 1 <= own_hand.card <= 12
            and own_hand.lecture_m == c_i
            and obs.player_def1_reve_case(obs.observer_seat) != c_i
        )
        return base + (180.0 if own_hits else 0.0)
    if kind == "LISIERE":
        _, slot_idx = cur_spot
        _, st_l, nb_c = obs.lisiere_tile_info(int(slot_idx))
        if cfg.can_place_defender_on_lisiere_status(st_l) and nb_c == 2:
            return base + 420.0
        if cfg.can_place_defender_on_lisiere_status(st_l) and nb_c == 1:
            return base - 260.0
    elif kind == "DEPOT":
        if obs.depot_total_occupancy >= CAMPEMENT_CAP:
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
    epsilon_base: float = 24.0,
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
    """Résout intégralement l'Étape 2 V8 (2.1 en Ticks 1..3 puis 2.2 en Ticks 1..3 + révision)."""
    cfg = state.cfg
    n = cfg.n_players
    urg_provider = urgency_obs_provider if urgency_obs_provider is not None else obs_provider
    state._continuation.clear()

    if state.step == STEP_2_1_DEF1:
        rem_1 = [
            s
            for s in range(n)
            if (
                state.next_hand_defender_idx(s) is not None
                if cfg.is_v90
                else state.get_player_def_loc_raw(s, 0) == 0
            )
        ]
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
                    if telemetry is not None:
                        telemetry.record_player_decision(state, s)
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
                    apply_step2_def1(state, s, ("PASSER_IMPASSE",), telemetry=telemetry)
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
                        not cfg.is_v81_or_v90
                        and cfg.accessories_enabled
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
                        other_ch = CHAMAN_CHANT if chosen_ch == CHAMAN_TAMBOUR else CHAMAN_TAMBOUR
                        state.set_humain_chaman_archetype(0, chosen_ch)
                        state.set_humain_chaman_archetype(1, other_ch)
                        if telemetry is not None:
                            telemetry.record_player_decision(state, s)
                        if on_decision is not None:
                            on_decision(state, dec_ch, chosen_ch)
                    if telemetry is not None:
                        telemetry.record_player_decision(state, s)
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
                    apply_step2_def1(state, s, t_best, telemetry=telemetry)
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
        advance_step2_to_2_2(state)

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
