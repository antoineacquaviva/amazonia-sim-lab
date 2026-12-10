"""Tests miroirs exhaustifs des 18 Invariants (INV-01..INV-18) et des cas limites Section 12 du Cœur V8 scellé."""

from __future__ import annotations

from engine.core_engine import (
    DEC_ENVOUTEMENT_4_4,
    DEC_HARCELEMENT_4_3B,
    DEC_OISEAU_CHOIX_DE_4_1,
    DEC_PATRON_DEMONTAGE_5_8,
    DEC_REVE_ETOUFFER_4_4,
    DEC_REVE_INHALATION_4_4,
    DEC_SETUP_ALTERATION_FONDATRICE,
    DEC_SETUP_CROC_FONDATEUR,
    DEC_SETUP_ESSAIM_FONDATEUR,
    _step_continuation,
    apply_choice,
    compute_attack_target_and_seuil,
    get_edited_game_over,
    list_accalmie_options,
    list_legal_targets,
    resolve_single_machine_attack,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_TOUR_8,
    DecisionRequest,
    GameOver,
    list_registered_tiles,
    verb_alterer,
    verb_etouffer,
    verb_glisser_reve,
    verb_pondre_k,
    verb_reculer,
    verb_semer_au_sac,
)
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MARKER_MACHINE_TOKEN,
    MARKER_PATRON_DIE,
    MARKER_PATRON_TOKEN,
    PIEGE_ACTIF,
    STEP_4_1_ENGAGEMENT,
    STEP_4_3_ESSAIM,
    STEP_4_4_REVES,
    STEP_5_1_ATTACKS,
    STEP_6_1_ACCALMIE,
    STEP_6_2_BILAN,
    STEP_6_3_MENAGE,
    TRIG_ALERTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    GameConfig,
    GameState,
    act_of_tour,
    bonus_draws_for_tour,
    get_layout_report,
    machine_card_code,
)
from engine.telemetry import (
    TelemetryTracker,
    audit_physical_table_state,
    count_active_transient_modifiers,
)


def _finish_setup_default(
    state: GameState, telemetry: TelemetryTracker | None = None
) -> DecisionRequest | GameOver:
    out = step_until_decision(state, telemetry=telemetry)
    while isinstance(out, DecisionRequest) and out.decision_type in (
        DEC_SETUP_CROC_FONDATEUR,
        DEC_SETUP_ALTERATION_FONDATRICE,
        DEC_SETUP_ESSAIM_FONDATEUR,
    ):
        apply_choice(state, out.options[0], telemetry=telemetry)
        out = step_until_decision(state, telemetry=telemetry)
    return out


def _jump_to_step(state: GameState, step_code: int) -> None:
    state._continuation.clear()
    state.step = step_code


def _return_current_hands_to_bag(state: GameState) -> list[int]:
    pool = list(state.remaining_bag_cards())
    for s in range(state.cfg.n_players):
        c, _d1, _d2, _, _ = state.get_player_hand(s)
        if c != CARD_NONE:
            pool.append(c)
        state.set_player_hand(s, CARD_NONE, 0, 0)
    state.set_bag_cards(pool)
    return pool


def _engage_from_bag_for_test(state: GameState, ray: int, m_type: int, col_1_6: int) -> None:
    pool = _return_current_hands_to_bag(state)
    code = machine_card_code(ray, m_type)
    assert code in pool, f"Jeton machine ({ray},{m_type}) absent du sac : {pool}"
    pool.remove(code)
    state.set_bag_cards(pool)
    state.engage_machine_on_column(ray, m_type, col_1_6, MARKER_MACHINE_TOKEN)


def test_inv_01_layout_384_bytes_and_30_neutral_tiles_registered() -> None:
    """INV-01 : bytearray(384) avec réserve >= 32 octets, mem_debt == 0 et 30 tuiles neutres enregistrées."""
    rep = get_layout_report()
    assert rep["capacity_bytes"] == 384
    assert rep["free_bytes"] >= 32
    assert len(list_registered_tiles()) == 30

    cfg = GameConfig(
        n_players=6, mode=4, peuples=("M", "R", "O", "H", "E", "I"), exp_seed=7, rules_preset="V8_0"
    )
    st = GameState(cfg)
    assert count_active_transient_modifiers(st) == 0
    assert audit_physical_table_state(st) == []


def test_inv_02_setup_foundations_and_screen_opacity() -> None:
    """INV-02 : Fondations de Mise en place (Croc y compris sous machine, Altération, Essaim) et opacité sac/2d6."""
    cfg = GameConfig(
        n_players=6, mode=4, peuples=("M", "R", "O", "H", "E", "I"), exp_seed=11, rules_preset="V8_0"
    )
    st = GameState(cfg)
    tel = TelemetryTracker()

    req1 = step_until_decision(st, telemetry=tel)
    assert isinstance(req1, DecisionRequest) and req1.decision_type == DEC_SETUP_CROC_FONDATEUR
    assert req1.options == (1, 2, 3, 4, 5)
    apply_choice(st, 3, telemetry=tel)

    req2 = step_until_decision(st, telemetry=tel)
    assert isinstance(req2, DecisionRequest) and req2.decision_type == DEC_SETUP_ALTERATION_FONDATRICE
    apply_choice(st, MACHINE_ABATTEUSE, telemetry=tel)

    req3 = step_until_decision(st, telemetry=tel)
    assert isinstance(req3, DecisionRequest) and req3.decision_type == DEC_SETUP_ESSAIM_FONDATEUR
    apply_choice(st, (2, 3), telemetry=tel)

    assert st.get_croc_parcel() == (1, 3)
    assert st.has_machine_alteration(4, MACHINE_ABATTEUSE)
    assert st.alteration_reserve == 2
    assert st.essaim_reserve == 3

    req_vigie = step_until_decision(st, telemetry=tel)
    assert isinstance(req_vigie, DecisionRequest)
    obs_m = st.get_observation(0)
    assert not obs_m.paravents_ouverts
    assert obs_m.hand_of(0).d1 is not None and obs_m.hand_of(0).d2 is not None
    for ally in range(1, 6):
        h_ally = obs_m.hand_of(ally)
        assert h_ally.has_card and h_ally.card is None and h_ally.d1 is None and h_ally.d2 is None
    assert audit_physical_table_state(st) == []


def test_inv_03_dernier_rempart_and_coupe_rase() -> None:
    """INV-03 : Dernier Rempart dynamique et Coupe rase intégrale (Abatteuse comme Bulldozer)."""
    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=19, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)

    st.set_parcel_arbres_souches(0, 5, 1, 2)
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 4, 0)
    _jump_to_step(st, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, 2)
    while st._continuation:
        _step_continuation(st)

    assert st.is_route_forestiere(0, 5)
    assert st.dernier_rempart_of_ray(0) == 4
    assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[0] == 4
    assert audit_physical_table_state(st) == []


def test_inv_04_chiral_overflows_col2_col5_and_fallback() -> None:
    """INV-04 : Débordements depuis son Dernier Rempart en col. 2 (↻) et col. 5 (↺), et rabattement Sur place."""
    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=23, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)

    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 5, 0)
    t_ray2, t_p2, seuil2, started_dr2, target_dr2, mode2 = compute_attack_target_and_seuil(
        st, 0, MACHINE_BULLDOZER, 2
    )
    assert (t_ray2, t_p2, seuil2, started_dr2, target_dr2, mode2) == (
        1,
        5,
        3,
        True,
        True,
        "DEBORDEMENT_HORAIRE",
    )

    t_ray5, t_p5, _s5, _sd5, _td5, mode5 = compute_attack_target_and_seuil(
        st, 0, MACHINE_BULLDOZER, 5
    )
    assert (t_ray5, t_p5, mode5) == (2, 5, "DEBORDEMENT_ANTIHORAIRE")

    st.clear_croc()
    for p in range(1, 6):
        st.set_parcel_arbres_souches(1, p, 0, 0)
    st.set_machine_pos_status(1, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    st.set_machine_pos_status(1, MACHINE_BULLDOZER, 0, MACHINE_STATUS_RETIRED)
    t_ray_fb, t_p_fb, _sfb, _sdfb, _tdfb, mode_fb = compute_attack_target_and_seuil(
        st, 0, MACHINE_BULLDOZER, 2
    )
    assert (t_ray_fb, t_p_fb, mode_fb) == (0, 5, "RABATTEMENT_SUR_PLACE")
    assert audit_physical_table_state(st) == []


def test_inv_05_blank_strike_advances_without_consuming_trap_or_parade() -> None:
    """INV-05 : Frappe à blanc (Abatteuse sur 0 Arbre hors Dernier Rempart) n'active ni Piège ni Parade ni Alerte, mais avance."""
    cfg = GameConfig(n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=29, rules_preset="V8_0")
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    tel = TelemetryTracker()

    st.set_parcel_arbres_souches(0, 3, 0, 2)
    st.set_parcel_piege(0, 3, PIEGE_ACTIF)
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 3, 0)

    _jump_to_step(st, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, 1, telemetry=tel)
    while st._continuation:
        item = st._continuation[-1]
        if item[0] == "WAIT_DECISION":
            break
        _step_continuation(st, telemetry=tel)

    assert st.get_parcel_piege(0, 3) == PIEGE_ACTIF
    assert st.get_parcel_souches(0, 3) == 2
    assert not st.is_trigger_lit(TRIG_PIEGEAGE)
    assert not st.is_trigger_lit(TRIG_ALERTE)
    assert not st.tour_marker_tilted
    assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[0] == 4
    assert tel.blank_strikes == 1
    assert audit_physical_table_state(st) == []


def test_inv_06_three_acts_and_menage_switches_case2_case6() -> None:
    """INV-06 : Bascules physiques du Ménage fin Tour 1 (Le Patron au sac) et fin Tour 5 (2e dé rangé, 2 bonus)."""
    assert [act_of_tour(t) for t in range(1, 9)] == [1, 2, 2, 2, 2, 3, 3, 3]
    assert [bonus_draws_for_tour(t) for t in range(1, 9)] == [1, 1, 1, 1, 1, 2, 2, 2]

    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=31, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    assert not st.patron_in_game
    assert not st.act3_second_die_boxed

    # Exécuter le Ménage du Tour 1 -> Le Patron entre au sac (Case 2) !
    _jump_to_step(st, STEP_6_3_MENAGE)
    step_until_decision(st)
    assert st.tour == 2
    assert st.patron_in_game

    # Exécuter le Ménage du Tour 5 -> 2e dé rangé hors O (Case 6) !
    _return_current_hands_to_bag(st)
    st.tour = 5
    _jump_to_step(st, STEP_6_3_MENAGE)
    step_until_decision(st)
    assert st.tour == 6
    assert st.act3_second_die_boxed
    assert audit_physical_table_state(st) == []


def test_inv_07_patron_acte2_vs_acte3_max_one_dismantle_and_screen_figurine() -> None:
    """INV-07 : Le Patron (Acte 2 vs Acte 3 frappes jumelles), max 1 démontage/tour et figurine devant paravent."""
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=37, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    tel = TelemetryTracker()

    idx_g1 = st.find_lisiere_slot_by_tile_id("G1")
    idx_g7 = st.find_lisiere_slot_by_tile_id("G7")
    assert idx_g1 is not None and idx_g7 is not None
    st.set_gardien_at_case(TRIG_PARADE, 1, False)
    st.set_lisiere_tile_state(idx_g1, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_ALERTE, 7, False)
    st.set_lisiere_tile_state(idx_g7, LISIERE_CONSTRUCTED, 0)

    while st.campement_sabotage_stock > 0:
        verb_semer_au_sac(st, 1)
    pool = _return_current_hands_to_bag(st)
    st.tour = 6
    st.patron_in_game = True
    st.act3_second_die_boxed = True
    for s in range(1, 4):
        pool.remove(CARD_SABOTAGE)
        if cfg.peuples[s] == "O":
            st.set_player_hand(s, CARD_SABOTAGE, 4, 5)
        else:
            st.set_player_hand(s, CARD_SABOTAGE, 4, 0)
    st.set_player_hand(0, CARD_PATRON, 1, 0)
    st.set_bag_cards(pool)
    _jump_to_step(st, STEP_4_1_ENGAGEMENT)

    req = step_until_decision(st, telemetry=tel)
    assert st.get_machine_engaged_col(0, MACHINE_ABATTEUSE) == 1
    assert st.get_machine_marker_kind(0, MACHINE_ABATTEUSE) == MARKER_PATRON_TOKEN
    assert st.get_machine_engaged_col(0, MACHINE_BULLDOZER) == 1
    assert st.get_machine_marker_kind(0, MACHINE_BULLDOZER) == MARKER_PATRON_DIE
    assert st.patron_figurine_ray == 0
    assert audit_physical_table_state(st) == []

    while isinstance(req, DecisionRequest) and req.decision_type != DEC_PATRON_DEMONTAGE_5_8:
        apply_choice(st, req.options[0], telemetry=tel)
        req = step_until_decision(st, telemetry=tel)

    assert isinstance(req, DecisionRequest) and req.decision_type == DEC_PATRON_DEMONTAGE_5_8
    chosen_slot = req.options[0]
    apply_choice(st, chosen_slot, telemetry=tel)

    assert st.get_lisiere_tile_state(chosen_slot) == (LISIERE_UNCONSTRUCTED, 0)
    assert st.patron_figurine_ray is None
    assert st.patron_figurine_screen_seat == 0

    req_next = step_until_decision(st, telemetry=tel)
    while isinstance(req_next, DecisionRequest) and st.step == STEP_5_1_ATTACKS:
        assert req_next.decision_type != DEC_PATRON_DEMONTAGE_5_8
        apply_choice(st, req_next.options[0], telemetry=tel)
        req_next = step_until_decision(st, telemetry=tel)
    assert tel.patron_dismantled_total == 1
    assert audit_physical_table_state(st) == []


def test_inv_08_duel_mono_face_entry_and_exit_and_probe() -> None:
    """INV-08 : Duel mono-face bloque l'entrée ET la sortie (sauf sous probe_duel_entry_only)."""
    for probe_entry_only in (False, True):
        cfg = GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "R", "O"),
            exp_seed=41,
            rules_preset="V8_0",
            probe_duel_entry_only=probe_entry_only,
        )
        st = GameState(cfg)
        _finish_setup_default(st)

        st.set_duel_parcel(0, 3)
        _jump_to_step(st, STEP_5_1_ATTACKS)
        resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, 1)
        st._continuation.clear()
        assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2

        st.place_defender_foret(0, 0, 0, 3, 2)
        st.place_defender_foret(1, 0, 0, 3, 2)
        resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, 1)
        st._continuation.clear()
        expected_pos = 4 if probe_entry_only else 3
        assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[0] == expected_pos


def test_inv_09_croc_1def_vs_probe_2def_and_no_personal_trap_for_r() -> None:
    """INV-09 : R n'a pas de Piège personnel, Croc déplaçable à l'Accalmie sur >= 1 Défenseur debout (ou 2 sous sonde)."""
    for probe_2def in (False, True):
        cfg = GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "R", "O"),
            exp_seed=43,
            rules_preset="V8_0",
            probe_croc_2def=probe_2def,
        )
        st = GameState(cfg)
        _finish_setup_default(st)
        _jump_to_step(st, STEP_6_1_ACCALMIE)
        assert not st.ray_has_personal_trap_in_reserve(1)

        st.place_defender_foret(2, 0, 2, 4, 2)
        opts_r = list_accalmie_options(st, 1)
        has_croc_2_4 = ("POSER_CROC", 2, 4) in opts_r
        assert has_croc_2_4 == (not probe_2def)
        assert not any(o[0] == "POSER_PIEGE_PERSO" for o in opts_r)


def test_inv_10_oiseaux_2d6_all_acts_vigie_ralliement_and_probe() -> None:
    """INV-10 : Ralliement Vigie en 2.1 (désactivé sous probe_no_ralliement) et choix du dé Oiseau en 4.1."""
    for no_rall in (False, True):
        cfg = GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "R", "O", "H"),
            exp_seed=47,
            rules_preset="V8_0",
            probe_no_ralliement=no_rall,
        )
        st = GameState(cfg)
        _finish_setup_default(st)
        st.set_vigie_ray(2)

        t_m = list_legal_targets(st, 0, is_first_defender=True)
        rays_m = {t[1] for t in t_m if t[0] == "FORET"}
        assert rays_m == ({0} if no_rall else {0, 2})

        t_h = list_legal_targets(st, 3, is_first_defender=True)
        rays_h = {t[1] for t in t_h if t[0] == "FORET"}
        assert rays_h == {0, 1, 2, 3}

    cfg3 = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=53, rules_preset="V8_0"
    )
    st3 = GameState(cfg3)
    _finish_setup_default(st3)
    while st3.campement_sabotage_stock > 0:
        verb_semer_au_sac(st3, 1)
    pool3 = _return_current_hands_to_bag(st3)
    st3.tour = 6
    st3.patron_in_game = True
    st3.act3_second_die_boxed = True
    pool3.remove(CARD_SABOTAGE)
    pool3.remove(CARD_SABOTAGE)
    st3.set_bag_cards(pool3)
    st3.set_player_hand(0, CARD_SABOTAGE, 3, 0)
    st3.set_player_hand(1, CARD_SABOTAGE, 4, 0)
    st3.set_player_hand(2, CARD_PATRON, 2, 5)
    _jump_to_step(st3, STEP_4_1_ENGAGEMENT)
    req_o = step_until_decision(st3)
    assert isinstance(req_o, DecisionRequest) and req_o.decision_type == DEC_OISEAU_CHOIX_DE_4_1
    assert set(req_o.options) == {2, 5}
    assert audit_physical_table_state(st3) == []


def test_inv_11_humains_tambour_and_chant_passe_muraille() -> None:
    """INV-11 : Chaman Tambour (capacité d'étouffement = 2) et Chaman Chant Passe-Muraille (saute Gardiens et Rêves)."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=59, rules_preset="V8_0")
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    seat_h = 3

    # Sur (M, R, O, H), H gouverne R3 (sur H_M) et R5 (sur O_H).
    # Plaçons R5 en col 2 (bloqueur) et R3 en col 3 avec Tambour + Chant et 4 machines en col 3 :
    # Tambour(2) + Chant(1) = 3 étouffements -> il reste 1 marqueur sur col 3 (colonne NON dégagée !)
    # ET R5 bloque col 2 -> grâce au Chant Passe-Muraille, R3 quitte sa colonne non dégagée ET saute R5 pour atterrir en col 1 !
    idx_r3 = st.find_lisiere_slot_by_tile_id("R3")
    idx_r5 = st.find_lisiere_slot_by_tile_id("R5")
    assert idx_r3 is not None and idx_r5 is not None
    st.set_lisiere_tile_state(idx_r3, LISIERE_CONSTRUCTED, 0)
    st.set_reve_num_at_col(3, 3)
    st.set_lisiere_tile_state(idx_r5, LISIERE_CONSTRUCTED, 0)
    st.set_reve_num_at_col(2, 5)

    st.set_humain_chaman_archetype(0, CHAMAN_TAMBOUR)
    st.set_humain_chaman_archetype(1, CHAMAN_CHANT)
    st.place_defender_reve(seat_h, 0, 3, 2)
    st.place_defender_reve(seat_h, 1, 3, 2)
    _engage_from_bag_for_test(st, 0, MACHINE_ABATTEUSE, 3)
    _engage_from_bag_for_test(st, 0, MACHINE_BULLDOZER, 3)
    _engage_from_bag_for_test(st, 1, MACHINE_ABATTEUSE, 3)
    _engage_from_bag_for_test(st, 1, MACHINE_BULLDOZER, 3)

    assert st.get_observation(0).reve_choke_capacity(3) == 3
    _jump_to_step(st, STEP_4_4_REVES)
    out = step_until_decision(st)
    assert isinstance(out, DecisionRequest) and out.decision_type == DEC_REVE_ETOUFFER_4_4
    apply_choice(st, out.options[0])  # Étouffer 3 des 4 machines
    out = step_until_decision(st)
    assert isinstance(out, DecisionRequest) and out.decision_type == DEC_REVE_INHALATION_4_4
    assert st.count_markers_on_column(3) == 1
    assert st.get_reve_num_at_col(1) == 3
    apply_choice(st, "MAINTENIR_COL_1")
    step_until_decision(st)

    assert st.get_reve_num_at_col(1) == 3
    assert audit_physical_table_state(st) == []


def test_inv_12_entites_alterations_intercept_and_envoutement() -> None:
    """INV-12 : Altération intercepte l'engagement au Temps 1 (retour réserve, jeton défaussé) et Envoûtement au Temps 4."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "E"), exp_seed=61, rules_preset="V8_0")
    st = GameState(cfg)
    _finish_setup_default(st)
    tel = TelemetryTracker()

    while st.campement_sabotage_stock > 0:
        verb_semer_au_sac(st, 1)
    pool = _return_current_hands_to_bag(st)

    assert verb_alterer(st, 0, MACHINE_BULLDOZER, telemetry=tel)
    alt_before = st.alteration_reserve

    code_bu0 = machine_card_code(0, MACHINE_BULLDOZER)
    pool.remove(code_bu0)
    st.set_player_hand(0, code_bu0, 2, 5)
    for s in range(1, 4):
        pool.remove(CARD_SABOTAGE)
        st.set_player_hand(s, CARD_SABOTAGE, 3, 4)
    st.set_bag_cards(pool)

    _jump_to_step(st, STEP_4_1_ENGAGEMENT)
    step_until_decision(st, telemetry=tel)

    assert not st.has_machine_alteration(0, MACHINE_BULLDOZER)
    assert st.alteration_reserve >= alt_before + 1
    assert tel.alterations_triggered >= 1
    assert audit_physical_table_state(st) == []

    # Envoûtement au Temps 4
    idx_r2 = st.find_lisiere_slot_by_tile_id("R2")
    assert idx_r2 is not None
    st.set_lisiere_tile_state(idx_r2, LISIERE_CONSTRUCTED, 0)
    st.set_reve_num_at_col(5, 2)
    st.place_defender_reve(3, 0, 5, 2)
    st.place_defender_reve(2, 0, 5, 2)
    for r_i in range(4):
        for mt_i in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.get_machine_engaged_col(r_i, mt_i) != 0:
                st.release_machine_marker_to_discard(r_i, mt_i)
            if st.has_machine_alteration(r_i, mt_i):
                st.set_machine_alteration(r_i, mt_i, False)
                st.alteration_reserve += 1
    st.return_turn_discard_and_shuffle_bag_6_3(inject_patron=False)
    _engage_from_bag_for_test(st, 0, MACHINE_ABATTEUSE, 5)
    _engage_from_bag_for_test(st, 1, MACHINE_ABATTEUSE, 5)

    _jump_to_step(st, STEP_4_4_REVES)
    req_et = step_until_decision(st, telemetry=tel)
    assert isinstance(req_et, DecisionRequest) and req_et.decision_type == DEC_REVE_ETOUFFER_4_4
    apply_choice(st, req_et.options[0], telemetry=tel)
    req_env = step_until_decision(st, telemetry=tel)
    assert isinstance(req_env, DecisionRequest) and req_env.decision_type == DEC_ENVOUTEMENT_4_4
    apply_choice(st, (1, MACHINE_ABATTEUSE), telemetry=tel)
    assert st.has_machine_alteration(1, MACHINE_ABATTEUSE)
    assert audit_physical_table_state(st) == []


def test_inv_13_razed_ray_machine_token_boxed_without_bag_search() -> None:
    """INV-13 : Zéro fouille du sac lorsqu'un rayon est rasé ; jeton écarté dans la boîte et repioché à sa pioche naturelle."""
    cfg = GameConfig(n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=64, rules_preset="V8_0")
    st = GameState(cfg)
    _finish_setup_default(st)
    pool = _return_current_hands_to_bag(st)

    # Raser le rayon 0 (M) sans toucher au sac
    st.set_ray_personal_trap_in_reserve(0, True)
    for p in range(1, 6):
        st.set_parcel_arbres_souches(0, p, 0, 0)
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 0, MACHINE_STATUS_RETIRED)

    # Mettre les 2 jetons du rayon 0 en tête du sac, suivis d'un Sabotage
    c_ab0 = machine_card_code(0, MACHINE_ABATTEUSE)
    c_bu0 = machine_card_code(0, MACHINE_BULLDOZER)
    pool.remove(c_ab0)
    pool.remove(c_bu0)
    pool.remove(CARD_SABOTAGE)
    st.set_bag_cards([c_ab0, c_bu0, CARD_SABOTAGE, *pool])

    drawn, boxed = st.draw_from_bag_skipping_razed()
    assert drawn == CARD_SABOTAGE
    assert boxed == 2
    assert st.is_machine_token_boxed(0, MACHINE_ABATTEUSE)
    assert st.is_machine_token_boxed(0, MACHINE_BULLDOZER)
    st.push_turn_discard(drawn)
    assert audit_physical_table_state(st) == []


def test_inv_14_insectes_5_closed_eclosion_and_harcelement_before_reves() -> None:
    """INV-14 : Circuit fermé de 5 Insectes, Éclosion (Pondre 1 même réserve vide par prélèvement) et Harcèlement avant Rêves."""
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "E", "I"), exp_seed=67, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    tel = TelemetryTracker()

    while st.essaim_reserve > 0:
        verb_pondre_k(st, 0, 5, 1)
    assert st.essaim_reserve == 0
    placed = verb_pondre_k(st, 1, 2, 1, fallback_sources=((0, 5),))
    assert placed == 1
    assert st.get_parcel_insectes(1, 2) == 1
    assert audit_physical_table_state(st) == []

    st.set_machine_pos_status(1, MACHINE_BULLDOZER, 2, 0)
    _engage_from_bag_for_test(st, 1, MACHINE_BULLDOZER, 4)
    idx_r10 = st.find_lisiere_slot_by_tile_id("R10")
    assert idx_r10 is not None
    st.set_lisiere_tile_state(idx_r10, LISIERE_CONSTRUCTED, 0)
    st.set_reve_num_at_col(5, 10)
    st.place_defender_reve(2, 0, 5, 2)

    _jump_to_step(st, STEP_4_3_ESSAIM)
    req_h = step_until_decision(st, telemetry=tel)
    assert isinstance(req_h, DecisionRequest) and req_h.decision_type == DEC_HARCELEMENT_4_3B
    assert ("HARCELER", 1, MACHINE_BULLDOZER, 5) in req_h.options
    apply_choice(st, ("HARCELER", 1, MACHINE_BULLDOZER, 5), telemetry=tel)

    out_next = step_until_decision(st, telemetry=tel)
    if isinstance(out_next, DecisionRequest) and out_next.decision_type == DEC_HARCELEMENT_4_3B:
        apply_choice(st, ("PASSER",), telemetry=tel)
        out_next = step_until_decision(st, telemetry=tel)
    if isinstance(out_next, DecisionRequest) and out_next.decision_type == DEC_REVE_ETOUFFER_4_4:
        apply_choice(st, out_next.options[0], telemetry=tel)
        step_until_decision(st, telemetry=tel)

    assert st.get_machine_engaged_col(1, MACHINE_BULLDOZER) == 0
    assert audit_physical_table_state(st) == []


def test_inv_15_nid_joker_sommeil_and_eveil_and_double_horizon_t8() -> None:
    """INV-15 : Joker Nid min(1, N_rep), SOMMEIL_AND_EVEIL simultané et Double Horizon T8."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "H", "E", "I"),
        exp_seed=71,
        rules_preset="V8_0",
        continue_after_early_victory=True,
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    tel = TelemetryTracker()

    for tid in ("G7", "R1", "R2", "M5", "M1"):
        idx = st.find_lisiere_slot_by_tile_id(tid)
        assert idx is not None
        st.set_lisiere_tile_state(idx, LISIERE_ROOTED, 0)

    st.tour = 4
    st.patron_in_game = True
    pool = list(st.remaining_bag_cards()) + [CARD_PATRON]
    st.set_bag_cards(pool)
    st.set_tour_marker_tilted(False)
    _jump_to_step(st, STEP_6_2_BILAN)

    out = step_until_decision(st, telemetry=tel)
    snap = st.get_early_closure_snapshot()
    assert snap is not None
    assert snap[0] == 4
    assert st.post_early_victory

    while isinstance(out, DecisionRequest):
        apply_choice(st, out.options[0], telemetry=tel)
        out = step_until_decision(st, telemetry=tel)

    assert isinstance(out, GameOver)
    assert out.tour_fin == 8 and out.cause_fin == CAUSE_TOUR_8
    edited = get_edited_game_over(st, out)
    assert edited.tour_fin == 4
    assert edited.cause_fin == CAUSE_SOMMEIL_AND_EVEIL
    assert audit_physical_table_state(st) == []
    summary = tel.v80_summary(edited=True)
    assert summary.m11_1_violations == 0
    assert tel.edited_horizon is not None
    assert tel.edited_horizon.cause_fin == CAUSE_SOMMEIL_AND_EVEIL


def test_inv_16_six_official_verbs_behave_cleanly() -> None:
    """INV-16 : Les 6 Verbes officiels (Reculer, Étouffer, Altérer, Semer au sac, Glisser un Rêve, Pondre k) respectent M11.1."""
    cfg = GameConfig(n_players=6, mode=4, peuples=("M", "R", "O", "H", "E", "I"), exp_seed=73, rules_preset="V8_0")
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)

    assert verb_reculer(st, 0, MACHINE_ABATTEUSE)
    assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[0] == 2
    _engage_from_bag_for_test(st, 0, MACHINE_ABATTEUSE, 3)
    assert verb_etouffer(st, 0, MACHINE_ABATTEUSE)
    assert st.get_machine_engaged_col(0, MACHINE_ABATTEUSE) == 0
    assert verb_alterer(st, 0, MACHINE_BULLDOZER)
    assert st.has_machine_alteration(0, MACHINE_BULLDOZER)
    camp_b = st.campement_sabotage_stock
    assert verb_semer_au_sac(st, 1) == 1
    assert st.campement_sabotage_stock == camp_b - 1
    idx_r1 = st.find_lisiere_slot_by_tile_id("R1")
    assert idx_r1 is not None
    st.set_lisiere_tile_state(idx_r1, LISIERE_CONSTRUCTED, 0)
    st.set_reve_num_at_col(5, 1)
    st.place_defender_reve(3, 0, 5, 2)
    assert verb_glisser_reve(st, 5, 2)
    assert st.get_reve_num_at_col(2) == 1 and st.get_observation(0).reve_activation_defenders(2) == 1
    assert verb_pondre_k(st, 2, 4, 2) == 2
    assert st.get_parcel_insectes(2, 4) == 2
    assert audit_physical_table_state(st) == []


def test_inv_17_accalmie_t1_to_t7_only_and_only_tilted_gardien_can_root() -> None:
    """INV-17 : Accalmie aux Tours 1–7 uniquement (absente au Tour 8) et Enracinement réservé aux Gardiens inclinés (ou Nids actifs)."""
    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=79, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)

    idx_g1 = st.find_lisiere_slot_by_tile_id("G1")
    assert idx_g1 is not None
    st.set_lisiere_tile_state(idx_g1, LISIERE_CONSTRUCTED, 0)
    st.place_defender_foret(0, 0, 0, 1, 2)

    # Gardien droit -> non enracinable
    st.set_gardien_at_case(TRIG_PARADE, 1, False)
    _jump_to_step(st, STEP_6_1_ACCALMIE)
    assert not any(o[0] == "ENRACINER_GARDIEN" for o in list_accalmie_options(st, 0))

    # Gardien incliné -> enracinable en payant le retour en main d'1 Défenseur debout sur la frontière M_R
    st.set_gardien_at_case(TRIG_PARADE, 1, True)
    assert ("ENRACINER_GARDIEN", idx_g1, 0, 1) in list_accalmie_options(st, 0)

    # Tour 8 -> 0 Accalmie
    st.tour = 8
    assert list_accalmie_options(st, 0) == (("PASSER",),)


def test_inv_18_repousse_finale_applies_motifs_on_surviving_stumps() -> None:
    """INV-18 : En fin de partie, chaque tuile physiquement face Repousse convertit les Souches survivantes selon [2], [1+1] ou [1]."""
    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=83, rules_preset="V8_0"
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)

    # G1 (M > R, motif [2] sur rayon 0) et G3 (M > O, motif [1+1] sur rayons 0 et 2) en Repousse
    idx_g1 = st.find_lisiere_slot_by_tile_id("G1")
    idx_g3 = st.find_lisiere_slot_by_tile_id("G3")
    assert idx_g1 is not None and idx_g3 is not None
    st.set_lisiere_tile_state(idx_g1, LISIERE_ROOTED, 0)
    st.set_lisiere_tile_state(idx_g3, LISIERE_ROOTED, 0)

    # Créons 3 Souches sur (0, 5) et 2 Souches sur (2, 5)
    st.set_parcel_arbres_souches(0, 5, 0, 3)
    st.set_parcel_arbres_souches(2, 5, 1, 2)
    trees_before = st.total_arbres_plateau()

    st.tour = 8
    st.patron_in_game = True
    st.set_bag_cards([*st.remaining_bag_cards(), CARD_PATRON])
    _jump_to_step(st, STEP_6_2_BILAN)
    res = step_until_decision(st)
    assert isinstance(res, GameOver)
    # Rayon 0 convertit 2 (G1) + 1 (G3) = 3 Souches ; Rayon 2 convertit 1 (G3) Souche -> +4 Arbres debout !
    assert res.score_arbres == trees_before + 4
    assert audit_physical_table_state(st) == []


def test_19_clone_byte_independence_and_384b_memory_budget() -> None:
    """Budget mémoire fixe 384 octets (>= 32 libres) et indépendance à l'octet près de `GameState.clone()`."""
    from engine.state import (
        BUF_CAPACITY,
        MIN_FREE_RESERVE_BYTES,
        STATE_BUF_SIZE,
        get_layout_report,
    )

    report = get_layout_report()
    assert report["capacity_bytes"] == STATE_BUF_SIZE == BUF_CAPACITY == 384
    assert report["free_bytes"] >= MIN_FREE_RESERVE_BYTES == 32
    assert 0 < report["used_bytes"] <= 384 - 32

    cfg = GameConfig(
        n_players=6,
        mode=4,
        peuples=("M", "R", "O", "H", "E", "I"),
        exp_seed=101,
        rep_id=7,
        rules_preset="V8_0",
    )
    s1 = GameState(cfg)
    req = step_until_decision(s1)
    assert isinstance(req, DecisionRequest)

    snap_before = s1.raw_used_bytes()
    s2 = s1.clone()
    assert s2.raw_used_bytes() == snap_before
    assert s2._buf is not s1._buf
    assert s2._continuation is not s1._continuation

    apply_choice(s2, req.options[0])
    s2.set_parcel_arbres_souches(0, 2, 0, 2)
    assert s1.raw_used_bytes() == snap_before


def test_20_terminal_repousse_finale_idempotent() -> None:
    """Relire un état terminé est strictement idempotent (aucune seconde Repousse Finale)."""
    from bots.bot_b0 import play_game_b0
    from engine.core_engine import apply_repousse_finale

    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=42, rep_id=0, rules_preset="V8_0"
    )
    st = GameState(cfg)
    trk = TelemetryTracker()
    res1 = play_game_b0(st, max_steps=2000, telemetry=trk)
    bytes_after_end = st.raw_used_bytes()
    turns_measured_after_end = trk.turns_measured
    assert st.repousse_finale_applied is True

    res2 = step_until_decision(st, telemetry=trk)
    res3 = apply_repousse_finale(st)
    assert res1 == res2 == res3
    assert st.raw_used_bytes() == bytes_after_end
    assert trk.turns_measured == turns_measured_after_end

