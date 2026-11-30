"""Smoke-tests dédiés aux prises d'accroche du Mode 4 v7.0 (30 tuiles actives).

Vérifie que le socle v7.0 préserve l'intégralité du câblage Mode 4 :
1. Sélection des 2*N tuiles actives selon le voisinage autour de la table (MATRICE_PAIRES)
   et gouvernance unitaire par peuple d'origine.
2. Repousse visuelle en frontière (`root_tile_on_frontier` + `apply_repousse_finale` +
   comptabilité `da_arbres_repousse_finale`).
3. Déplacement de Rêve (`verb_glisser_reve`) et fin `Sommeil du Contremaître` en Acte 2 (Tours 5–7).
4. Piste-horloge directe (`sweep_gardiens`, inclinaison à 90°, zéro pari) et inversion
   de lecture du dé secret via `HOOK_1_3_LECTURE_DE`.
5. Pouvoirs propres des Rêves (`HOOK_3_2_OUVERTURE_REVE`), Nids (`4.2` + `HOOK_4_2_NID_APRES_PROD`),
   et Pièges localisés (`HOOK_5_APRES_PARADE_PIEGE`).
6. Parties complètes Mode 4 couvrant les 30 tuiles actives (`G1..G15`, `R1..R10`, `M1..M5`)
   avec `B0`, `B1`, `B2` et `mem_debt == 0`.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import engine.effects  # noqa: F401
from bots.bot_b0 import play_game_b0
from bots.heuristic_engine import play_game_b1, play_game_b2
from engine.core_engine import (
    _advance_continuation,
    _resolve_nid_block,
    apply_choice,
    resolve_single_machine_attack,
    step_until_decision,
    sweep_gardiens,
)
from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_TOUR_8,
    HOOK_1_3_LECTURE_DE,
    HOOK_5_APRES_PARADE_PIEGE,
    DecisionRequest,
    EffectHandler,
    GameOver,
    _RegistryStore,
    prim_mod_loi_du_coeur,
    register_tile,
    verb_glisser_reve,
)
from engine.state import (
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_STATUS_NORMAL,
    MATRICE_PAIRES,
    PIEGE_ACTIF,
    STEP_1_3_DICE,
    STEP_2_1_DEF1,
    STEP_5_3_END_CHECK,
    SYNERGY_META,
    TILE_R_BASE,
    TRIG_REVE,
    GameConfig,
    GameState,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker

ALL_30_TILES_CIRCLES: tuple[tuple[str, ...], ...] = (
    ("M", "R", "O"),
    ("M", "R", "H", "I"),
    ("M", "R", "O", "H", "E"),
    ("M", "R", "O", "H", "E", "I"),
    ("M", "O", "E", "R", "I", "H"),
    ("M", "E", "R", "H", "O", "I"),
)


@contextmanager
def _temporary_tile_hook(
    slot_id: str, profile: str, hooks: tuple[str, ...], handler: EffectHandler
) -> Iterator[None]:
    """Enregistre temporairement un profil de tuile test et restaure le registre global ensuite."""
    snap_by_key = dict(_RegistryStore.by_key)
    snap_by_hook = {k: list(v) for k, v in _RegistryStore.by_hook.items()}
    try:
        register_tile(slot_id, profile, hooks=hooks)(handler)
        yield
    finally:
        _RegistryStore.by_key.clear()
        _RegistryStore.by_key.update(snap_by_key)
        _RegistryStore.by_hook.clear()
        _RegistryStore.by_hook.update(snap_by_hook)


def test_panier2_2xn_adjacency_selection_and_unitary_governance() -> None:
    """Sélection des 2*N tuiles actives selon les paires adjacentes et gouvernance par peuple."""
    seen_all_30: set[str] = set()
    for peuples in ALL_30_TILES_CIRCLES:
        n = len(peuples)
        cfg = GameConfig(n_players=n, mode=4, peuples=peuples, exp_seed=7401)
        assert len(cfg.lisiere_slots) == 2 * n
        assert len(set(cfg.lisiere_slots)) == 2 * n

        for idx in range(n):
            p_left = peuples[idx]
            p_right = peuples[(idx + 1) % n]
            expected_pair = MATRICE_PAIRES[f"{p_left}_{p_right}"]
            actual_pair = (cfg.lisiere_slots[2 * idx], cfg.lisiere_slots[2 * idx + 1])
            assert actual_pair == expected_pair
            for tid in actual_pair:
                seen_all_30.add(tid)
                _, origin_peuple, _ = SYNERGY_META[tid]
                assert origin_peuple in (p_left, p_right)
                gov_seat = cfg.seat_of_peuple(origin_peuple)
                assert gov_seat is not None and peuples[gov_seat] == origin_peuple

    expected_30 = (
        {f"G{i}" for i in range(1, 16)}
        | {f"R{i}" for i in range(1, 11)}
        | {f"M{i}" for i in range(1, 6)}
    )
    assert seen_all_30 == expected_30


def test_panier2_souches_and_repousse_finale_v7_0() -> None:
    """Repousse visuelle en frontière ([2] sur G1) au décompte final + `da_arbres_repousse_finale`."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=7402)
    st = GameState(cfg)
    st.tour = 8
    slot_g1 = st.find_lisiere_slot_by_tile_id("G1")
    assert slot_g1 is not None
    st.set_lisiere_tile_state(slot_g1, LISIERE_CONSTRUCTED, 0)
    st.root_tile_on_frontier(slot_g1)
    st.set_parcel_arbres_souches(0, 2, 0, 2)  # 2 souches sur rayon M (0) -> +2 arbres repoussés
    arbres_avant = st.total_arbres_plateau()

    trk = TelemetryTracker()
    st.step = STEP_5_3_END_CHECK
    over = step_until_decision(st, telemetry=trk)
    assert isinstance(over, GameOver)
    assert over.cause_fin == CAUSE_TOUR_8
    assert over.score_arbres == arbres_avant + 2
    assert trk.summary().da_arbres_repousse_finale == 2


def test_panier2_tile_driven_reve_advance_and_sommeil_contremaitre_5_3() -> None:
    """Glissement d'un Rêve (`verb_glisser_reve`) et fin Sommeil `1–2` en Acte 2 (Tour 5)."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=7403)
    st = GameState(cfg)
    st.tour = 5  # Acte 2 (Tours 5–7 uniquement)
    assert cfg.total_reves_partie == 2
    st.set_tactique_at_rank(0, TILE_R_BASE + 1)
    st.set_tactique_at_rank(2, TILE_R_BASE + 2)
    assert st.is_sommeil_victory() is False

    assert verb_glisser_reve(st, 2) == 1
    assert st.get_tactique_at_rank(1) == TILE_R_BASE + 2
    assert st.is_sommeil_victory() is True

    st.step = STEP_5_3_END_CHECK
    over = step_until_decision(st)
    assert isinstance(over, GameOver)
    assert over.cause_fin == CAUSE_REVE_RANG_1


def test_panier2_gardiens_piste_horloge_and_passive_die_inversion() -> None:
    """Piste-horloge directe (`sweep_gardiens` -> inclinaison 90°) & inversion de lecture du dé via `HOOK_1_3_LECTURE_DE`."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "E", "I"), exp_seed=7404)
    st = GameState(cfg)
    st.tour = 2
    st.set_gardien_at_case(TRIG_REVE, 10, tilted=False)  # G10 Matamata sur Rêve (case 2)
    st.light_trigger(TRIG_REVE)
    opened = sweep_gardiens(st)
    while st._continuation:
        rem = _advance_continuation(st)
        if isinstance(rem, DecisionRequest):
            apply_choice(st, rem.options[0])
    assert opened >= 1
    assert st.is_gardien_tilted(TRIG_REVE) is True

    def _invert_die_to_max(state: GameState, _hook: str, ctx: dict[str, Any]) -> None:
        seat = int(ctx["seat"])
        card, d1, d2, _lec, bound = state.get_player_hand(seat)
        if 1 <= card <= 12:
            prim_mod_loi_du_coeur(state, "LOI_INV_LECTURE_DE_MAX", active=True)
            state.set_player_hand(seat, card, d1, d2, max(d1, d2), bound)

    with _temporary_tile_hook("G10", "T_DIE", (HOOK_1_3_LECTURE_DE,), _invert_die_to_max):
        cfg_d = GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "R", "O", "H"),
            tile_profiles=(("G10", "T_DIE"),),
            exp_seed=7405,
        )
        st_d = GameState(cfg_d)
        st_d.tour = 1
        st_d.set_gardien_at_case(TRIG_REVE, 10, tilted=False)
        for s in range(4):
            st_d.set_player_hand(s, machine_card_code(s, MACHINE_ABATTEUSE), 0, 0, 0, 0)
        st_d.step = STEP_1_3_DICE
        while st_d.step < STEP_2_1_DEF1:
            req_d = step_until_decision(st_d)
            if not isinstance(req_d, DecisionRequest) or st_d.step >= STEP_2_1_DEF1:
                break
            apply_choice(st_d, req_d.options[0])
        checked_diff = 0
        for s in range(4):
            _, d1, d2, lec_m, _ = st_d.get_player_hand(s)
            assert lec_m == max(d1, d2)
            if d1 != d2:
                checked_diff += 1
        assert checked_diff >= 1


def test_panier2_nids_and_piege_hooks_v7_0() -> None:
    """Hooks propres des Nids (4.2) et Pièges localisés (`HOOK_5_APRES_PARADE_PIEGE`)."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("E", "I", "H", "R"), exp_seed=7406)
    st = GameState(cfg)
    st.tour = 2
    st.set_parcel_nid(1, 3, 2, active_ce_tour=False)
    st.set_parcel_insectes(1, 3, 0)
    _resolve_nid_block(st, 2)
    while st._continuation:
        rem_m2 = _advance_continuation(st)
        if isinstance(rem_m2, DecisionRequest):
            apply_choice(st, rem_m2.options[0])
    assert st.get_parcel_insectes(1, 3) >= 1 or st.get_croc_parcel() is not None

    observed_events: list[tuple[str, dict[str, Any]]] = []

    def _observer_handler(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
        _ = state
        observed_events.append((hook, dict(ctx)))

    with _temporary_tile_hook(
        "G10",
        "T_OBS",
        (HOOK_5_APRES_PARADE_PIEGE,),
        _observer_handler,
    ):
        cfg_obs = GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "R", "O", "H"),
            tile_profiles=(("G10", "T_OBS"),),
            exp_seed=7407,
        )
        st_obs = GameState(cfg_obs)
        st_obs.tour = 2
        st_obs.paravents_ouverts = True
        st_obs.set_gardien_at_case(TRIG_REVE, 10, tilted=False)
        st_obs.set_machine_pos_status(0, MACHINE_ABATTEUSE, 2, MACHINE_STATUS_NORMAL)
        st_obs.set_parcel_piege(0, 2, PIEGE_ACTIF)
        # T1 = SUR_PLACE en PROFIL_A_V7 -> frappe (0, 2) piégée
        resolve_single_machine_attack(st_obs, 0, MACHINE_ABATTEUSE, cfg_obs.tactique_spec(1))

    piege_ev = [c for h, c in observed_events if h == HOOK_5_APRES_PARADE_PIEGE]
    assert len(piege_ev) == 1 and piege_ev[0]["ray"] == 0 and piege_ev[0]["target_p"] == 2


def test_panier2_end_to_end_mode4_all_30_tiles_b0_b1_b2() -> None:
    """Smoke bout-en-bout Mode 4 sur 6 tables N=3..6 couvrant les 30 tuiles actives × B0/B1/B2."""
    for idx, peuples in enumerate(ALL_30_TILES_CIRCLES):
        cfg = GameConfig(
            n_players=len(peuples),
            mode=4,
            peuples=peuples,
            exp_seed=7410 + idx,
            rep_id=0,
            max_revision_passes=1,
        )
        for runner in (play_game_b0, play_game_b1, play_game_b2):
            st = GameState(cfg)
            trk = TelemetryTracker()
            over = runner(st, telemetry=trk)
            assert 1 <= over.tour_fin <= 8
            assert 0.0 <= over.ratio_arbres <= 1.0
            assert trk.summary().mem_debt_score == 0
    cfg_m2 = GameConfig(n_players=4, mode=2, peuples=("M", "R", "H", "I"), exp_seed=7420)
    trk_m2 = TelemetryTracker()
    over_m2 = play_game_b2(GameState(cfg_m2), telemetry=trk_m2)
    assert 1 <= over_m2.tour_fin <= 8
    assert trk_m2.summary().mem_debt_score == 0
