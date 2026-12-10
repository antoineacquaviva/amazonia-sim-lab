"""Tests miroirs normatifs du Cœur V8.1 scellé et leviers de contingence § 6 (V8_0 préservé intact)."""

from __future__ import annotations

from bots.bot_b0 import play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b2
from engine.core_engine import (
    DEC_PATRON_DEMONTAGE_5_8,
    DEC_REVE_ETOUFFER_4_4,
    DEC_SETUP_ALTERATION_FONDATRICE,
    DEC_SETUP_CROC_FONDATEUR,
    DEC_SETUP_ESSAIM_FONDATEUR,
    _step_continuation,
    apply_choice,
    compute_attack_target_and_seuil,
    list_legal_targets,
    resolve_single_machine_attack,
    step_until_decision,
)
from engine.primitives import (
    DecisionRequest,
    verb_alterer,
)
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MARKER_MACHINE_TOKEN,
    PIEGE_ACTIF,
    RULES_PRESET_V8_0,
    RULES_PRESET_V8_1,
    STEP_4_1_ENGAGEMENT,
    STEP_4_4_REVES,
    STEP_5_1_ATTACKS,
    TRIG_ALERTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    GameConfig,
    GameState,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker, audit_physical_table_state


def _finish_setup_default(
    state: GameState, telemetry: TelemetryTracker | None = None
) -> DecisionRequest | object:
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


def test_v81_default_preset_and_all_n_sabotages_at_campement() -> None:
    """Le socle V8.1 archivé place tous les N Sabotages au Campement (0 au sac initial)."""
    cfg_v81 = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "H", "E"), exp_seed=8101, rules_preset=RULES_PRESET_V8_1
    )
    assert cfg_v81.rules_preset == RULES_PRESET_V8_1
    assert cfg_v81.is_v81 is True

    for n, peup in (
        (3, ("M", "R", "O")),
        (4, ("M", "R", "H", "E")),
        (5, ("M", "R", "O", "H", "E")),
        (6, ("M", "R", "O", "H", "E", "I")),
    ):
        st = GameState(
            GameConfig(
                n_players=n,
                mode=4,
                peuples=peup,
                exp_seed=8102 + n,
                rules_preset=RULES_PRESET_V8_1,
            )
        )
        assert st.campement_sabotage_stock == n
        assert CARD_SABOTAGE not in st.remaining_bag_cards()
        for s in range(n):
            c, _, _, _, _ = st.get_player_hand(s)
            assert c != CARD_SABOTAGE
        assert audit_physical_table_state(st) == []

    # Rétrocompatibilité V8.0 : Campement < N et Sabotage(s) au sac initial
    st_v80 = GameState(
        GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "R", "O"),
            exp_seed=8103,
            rules_preset=RULES_PRESET_V8_0,
        )
    )
    assert st_v80.cfg.is_v81 is False
    assert st_v80.campement_sabotage_stock < 3
    bag_plus_hands_v80 = list(st_v80.remaining_bag_cards()) + [
        st_v80.get_player_hand(s)[0] for s in range(3)
    ]
    assert st_v80.campement_sabotage_stock == 2
    assert bag_plus_hands_v80.count(CARD_SABOTAGE) == 2


def test_v81_zero_defender_posture_immediate_hand_return_and_trap_shield() -> None:
    """Zéro posture en V8.1 : tout Défenseur rentre en main après toute frappe non piégée ; seul un Piège les protège."""
    # 1. Parade réussie en forêt -> retour immédiat en main, zéro posture couchée
    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=8105, rules_preset=RULES_PRESET_V8_1
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    tel = TelemetryTracker()

    st.set_parcel_arbres_souches(0, 1, 1, 0)
    st.place_defender_foret(0, 0, 0, 1, 2)
    st.place_defender_foret(2, 0, 0, 1, 2)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, 0)

    _jump_to_step(st, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, 1, telemetry=tel)
    while st._continuation:
        _step_continuation(st, telemetry=tel)

    assert st.is_trigger_lit(TRIG_PARADE)
    assert st.get_parcel_defenseurs(0, 1) == 0
    assert st.get_player_def_loc_raw(0, 0) == 0
    assert st.get_player_def_loc_raw(2, 0) == 0
    assert not st.is_defender_couche(0, 0)
    assert not st.is_defender_couche(2, 0)
    assert audit_physical_table_state(st) == []

    # 2. Percée non piégée malgré 1 Défenseur présent -> retour immédiat en main également
    st_b = GameState(cfg)
    _finish_setup_default(st_b)
    _return_current_hands_to_bag(st_b)
    st_b.set_parcel_arbres_souches(0, 4, 2, 0)  # Seuil 3 sur p=4
    st_b.place_defender_foret(0, 0, 0, 4, 2)
    st_b.set_machine_pos_status(0, MACHINE_BULLDOZER, 4, 0)
    _jump_to_step(st_b, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st_b, 0, MACHINE_BULLDOZER, 1)
    while st_b._continuation:
        _step_continuation(st_b)

    assert st_b.is_trigger_lit(TRIG_ALERTE)
    assert st_b.get_parcel_defenseurs(0, 4) == 0
    assert st_b.get_player_def_loc_raw(0, 0) == 0
    assert not st_b.is_defender_couche(0, 0)

    # 3. Piège bouclier (Croc ou Piège perso) -> absorbe seul la frappe et laisse les Défenseurs debout
    st_t = GameState(cfg)
    _finish_setup_default(st_t)
    _return_current_hands_to_bag(st_t)
    st_t.set_parcel_piege(0, 2, PIEGE_ACTIF)
    st_t.place_defender_foret(0, 0, 0, 2, 2)
    st_t.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, 0)
    _jump_to_step(st_t, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st_t, 0, MACHINE_BULLDOZER, 1)
    while st_t._continuation:
        _step_continuation(st_t)

    assert st_t.is_trigger_lit(TRIG_PIEGEAGE)
    assert st_t.get_parcel_piege(0, 2) == 0
    assert st_t.get_parcel_defenseurs(0, 2) == 1
    assert not st_t.is_defender_couche(0, 0)
    assert audit_physical_table_state(st_t) == []

    # 4. Préservation V8.0 : coucher sur place conservé sous rules_preset="V8_0"
    st_v80 = GameState(
        GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "R", "O"),
            exp_seed=8105,
            rules_preset=RULES_PRESET_V8_0,
        )
    )
    _finish_setup_default(st_v80)
    _return_current_hands_to_bag(st_v80)
    st_v80.set_parcel_arbres_souches(0, 1, 1, 0)
    st_v80.place_defender_foret(0, 0, 0, 1, 2)
    st_v80.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, 0)
    _jump_to_step(st_v80, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st_v80, 0, MACHINE_BULLDOZER, 1)
    while st_v80._continuation:
        _step_continuation(st_v80)
    assert st_v80.get_parcel_defenseurs(0, 1) == 1
    assert st_v80.is_defender_couche(0, 0)


def test_v81_mirror_abatteuse_zero_blank_and_option_a() -> None:
    """Abatteuse en miroir : tous Arbres -> Souches puis -1 Souche (0 coup nul) + Option A (§ 6)."""
    # Canon V8.1 : (2, 0) -> (0, 1), puis (0, 1) -> Route (0, 0) ; zéro frappe à blanc
    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=8107, rules_preset=RULES_PRESET_V8_1
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    tel = TelemetryTracker()

    st.set_parcel_arbres_souches(0, 3, 2, 0)
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 3, 0)
    _jump_to_step(st, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, 4, telemetry=tel)
    while st._continuation:
        _step_continuation(st, telemetry=tel)

    assert st.get_parcel_arbres(0, 3) == 0
    assert st.get_parcel_souches(0, 3) == 1
    assert tel.blank_strikes == 0

    # Deuxième frappe sur la même parcelle à 0 Arbre, 1 Souche -> détruit la Souche et crée une Route
    resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, 4, telemetry=tel)
    while st._continuation:
        _step_continuation(st, telemetry=tel)
    assert st.is_route_forestiere(0, 3)
    assert tel.blank_strikes == 0
    assert audit_physical_table_state(st) == []

    # Option A (§ 6) : v81_abatteuse_soft_stump_first=True
    st_opt_a = GameState(
        GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "R", "O"),
            exp_seed=8108,
            rules_preset=RULES_PRESET_V8_1,
            v81_abatteuse_soft_stump_first=True,
        )
    )
    _finish_setup_default(st_opt_a)
    _return_current_hands_to_bag(st_opt_a)
    st_opt_a.set_parcel_arbres_souches(0, 3, 2, 0)
    st_opt_a.set_machine_pos_status(0, MACHINE_ABATTEUSE, 3, 0)
    _jump_to_step(st_opt_a, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st_opt_a, 0, MACHINE_ABATTEUSE, 4)
    while st_opt_a._continuation:
        _step_continuation(st_opt_a)
    # 0 Souche préalable -> conserve les 2 nouvelles Souches
    assert st_opt_a.get_parcel_arbres(0, 3) == 0
    assert st_opt_a.get_parcel_souches(0, 3) == 2

    # Sur (0, 2) avec (0 Arbre, 1 Souche) -> retire 1 Souche (Route), jamais à blanc
    st_opt_a.set_parcel_arbres_souches(0, 2, 0, 1)
    st_opt_a.set_machine_pos_status(0, MACHINE_ABATTEUSE, 2, 0)
    resolve_single_machine_attack(st_opt_a, 0, MACHINE_ABATTEUSE, 4)
    while st_opt_a._continuation:
        _step_continuation(st_opt_a)
    assert st_opt_a.is_route_forestiere(0, 2)


def test_v81_alteration_engages_normally_then_marche_arriere_step5() -> None:
    """Altération V8.1 : engage en Temps 1 puis déraille en Marche arrière (Seuil +0, Derrière, Recul) à l'Étape 5."""
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "H", "E"), exp_seed=8111, rules_preset=RULES_PRESET_V8_1
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    tel = TelemetryTracker()

    # Retirer toute Altération existante puis altérer Bulldozer M (placé en p=3 pour reculer p=3 -> p=2 sans raser p=1)
    for r in range(4):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.has_machine_alteration(r, mt):
                st.set_machine_alteration(r, mt, False)
                st.alteration_reserve += 1
    assert st.alteration_reserve == 3
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 4, 0)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 3, 0)
    assert verb_alterer(st, 0, MACHINE_BULLDOZER, telemetry=tel)
    assert st.alteration_reserve == 2

    pool = _return_current_hands_to_bag(st)
    code_bu0 = machine_card_code(0, MACHINE_BULLDOZER)
    code_ab1 = machine_card_code(1, MACHINE_ABATTEUSE)
    code_bu1 = machine_card_code(1, MACHINE_BULLDOZER)
    code_ab2 = machine_card_code(2, MACHINE_ABATTEUSE)
    pool.remove(code_bu0)
    pool.remove(code_ab1)
    pool.remove(code_bu1)
    pool.remove(code_ab2)
    st.set_player_hand(0, code_bu0, 4, 6)  # min=4 -> engagée en col. 4
    st.set_player_hand(1, code_ab1, 1, 6)
    st.set_player_hand(2, code_bu1, 1, 6)
    st.set_player_hand(3, code_ab2, 1, 6)
    st.set_bag_cards(pool)

    from engine.core_engine import _resolve_engagement_1a_1b_1c

    _jump_to_step(st, STEP_4_1_ENGAGEMENT)
    _resolve_engagement_1a_1b_1c(st, telemetry=tel)
    # En V8.1, la machine altérée s'engage bien en Temps 1 et conserve son Altération
    assert st.get_machine_engaged_col(0, MACHINE_BULLDOZER) == 4
    assert st.has_machine_alteration(0, MACHINE_BULLDOZER)

    # Cible de Marche arrière : Derrière (p=2), Seuil gravé +0 = 2 (col 4 ignorée!)
    assert compute_attack_target_and_seuil(st, 0, MACHINE_BULLDOZER, 4) == (
        0,
        2,
        2,
        False,
        False,
        "MARCHE_ARRIERE_DERRIERE",
    )

    # Exécuter l'attaque en Étape 5 : p=2 perd 1 Arbre (reste 1 Arbre, survivante), Bulldozer recule 3 -> 2, Altération revient en réserve
    _jump_to_step(st, STEP_5_1_ATTACKS)
    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, 4, telemetry=tel)
    while st._continuation:
        _step_continuation(st, telemetry=tel)

    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2
    assert not st.has_machine_alteration(0, MACHINE_BULLDOZER)
    assert st.alteration_reserve == 3
    assert st.is_trigger_lit(TRIG_ALERTE)
    assert tel.v80_summary().marche_arriere_count == 1
    assert audit_physical_table_state(st) == []


def _run_step4_reves_only(
    state: GameState, telemetry: TelemetryTracker | None = None
) -> DecisionRequest | None:
    from engine.core_engine import _advance_main_step

    while state.step == STEP_4_4_REVES or state._continuation:
        if state._continuation:
            out = _step_continuation(state, telemetry=telemetry)
            if isinstance(out, DecisionRequest):
                return out
            continue
        out = _advance_main_step(state, telemetry=telemetry)
        if isinstance(out, DecisionRequest):
            return out
    return None


def test_v81_reves_col6_entry_2slots_mode_derive_etouffement_envoutement_and_col1_auto() -> None:
    """Rêves V8.1 : col. 6 seule, max 2 places, Mode Dérive (1 pion), Mode Étouffement+Envoûtement (2 pions), sortie col. 1."""
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "H", "E"), exp_seed=8113, rules_preset=RULES_PRESET_V8_1
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)
    tel = TelemetryTracker()

    # 1. Entrée exclusivement en colonne 6 (sur M-R-H-E : H_E porte R1, E_M porte R7)
    idx_r1 = st.find_lisiere_slot_by_tile_id("R1")
    idx_r7 = st.find_lisiere_slot_by_tile_id("R7")
    assert idx_r1 is not None and idx_r7 is not None
    st.set_lisiere_tile_state(idx_r1, LISIERE_CONSTRUCTED, 0)
    st.set_reve_num_at_col(6, 1)

    # Quand col 6 est occupée, R7 (Rêve) ne peut PAS être ciblé même si col 1..5 sont libres
    t_e_when_c6_full = list_legal_targets(st, 3, is_first_defender=True)
    assert not any(t[0] == "CONSTRUCT" and t[1] == idx_r7 for t in t_e_when_c6_full)

    # 2. Chamanes unifiés : peu importe TAMBOUR ou CHANT, capacité toujours bornée au Mode Dérive (1 pion) vs Étouffement (2 pions)
    st.set_humain_chaman_archetype(0, CHAMAN_TAMBOUR)
    st.set_humain_chaman_archetype(1, CHAMAN_CHANT)
    st.place_defender_reve(2, 0, 6, 2)  # 1 seul pion H sur R1 en col 6
    _engage_from_bag_for_test(st, 0, MACHINE_ABATTEUSE, 6)  # 1 machine sur col 6

    _jump_to_step(st, STEP_4_4_REVES)
    out = _run_step4_reves_only(st, telemetry=tel)
    assert out is None or out.decision_type != DEC_PATRON_DEMONTAGE_5_8
    # Avec 1 pion -> Mode Dérive : la machine en col 6 n'est PAS étouffée et R1 glisse 6 -> 5 !
    assert st.get_machine_engaged_col(0, MACHINE_ABATTEUSE) == 6
    assert st.get_reve_num_at_col(5) == 1
    assert st.get_reve_num_at_col(6) == 0
    assert st.is_trigger_lit(TRIG_REVE)
    assert tel.v80_summary().reve_mode_derive_1def_count == 1
    assert audit_physical_table_state(st) == []

    # 3. Loi des 2 places + Mode Étouffement à 2 pions (H + E) + Envoûtement sans Dérive
    for r in range(4):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.has_machine_alteration(r, mt):
                st.set_machine_alteration(r, mt, False)
                st.alteration_reserve += 1
    st.release_machine_marker_to_discard(0, MACHINE_ABATTEUSE)
    st.return_turn_discard_and_shuffle_bag_6_3(inject_patron=False)

    st.place_defender_reve(2, 0, 5, 2)
    st.place_defender_reve(3, 0, 5, 2)  # 2e pion = E sur col 5 -> capacité saturée à 2 !
    # Aucun 3e pion ne doit voir ("REVE", 5) légal
    assert ("REVE", 5) not in list_legal_targets(st, 1, is_first_defender=False)

    _engage_from_bag_for_test(st, 0, MACHINE_ABATTEUSE, 5)
    _engage_from_bag_for_test(st, 1, MACHINE_BULLDOZER, 5)
    _jump_to_step(st, STEP_4_4_REVES)
    req_et = _run_step4_reves_only(st, telemetry=tel)
    assert isinstance(req_et, DecisionRequest) and req_et.decision_type == DEC_REVE_ETOUFFER_4_4
    # Exactement 1 machine étouffée
    assert all(len(opt) == 1 for opt in req_et.options)
    chosen_machine = req_et.options[0][0]
    apply_choice(st, req_et.options[0], telemetry=tel)
    _run_step4_reves_only(st, telemetry=tel)

    assert st.get_machine_engaged_col(*chosen_machine) == 0
    assert st.has_machine_alteration(*chosen_machine)
    # Pas de Dérive en Mode Étouffement -> reste en col 5
    assert st.get_reve_num_at_col(5) == 1
    assert tel.v80_summary().reve_mode_etouffement_2def_count == 1

    # 4. Sortie automatique en Repousse depuis colonne 1 en Mode Dérive
    st.set_reve_num_at_col(5, 0)
    st.set_reve_num_at_col(1, 1)
    st.place_defender_reve(2, 0, 1, 2)
    _jump_to_step(st, STEP_4_4_REVES)
    res_col1 = _run_step4_reves_only(st, telemetry=tel)
    assert res_col1 is None
    assert st.get_reve_num_at_col(1) == 0
    assert st.get_lisiere_tile_state(idx_r1) == (LISIERE_ROOTED, 0)
    assert st.get_player_def_loc_raw(2, 0) == 0
    assert tel.v80_summary().reve_auto_repousse_col1_count == 1
    assert audit_physical_table_state(st) == []


def test_v81_no_nid_joker_in_sommeil_and_eveil_t1_to_t7() -> None:
    """Suppression du joker Nid en V8.1 : Sommeil exige R_rep >= o+1 et Éveil exige G_rep >= A+1."""
    cfg_81 = GameConfig(
        n_players=4, mode=4, peuples=("M", "H", "E", "I"), exp_seed=8117, rules_preset=RULES_PRESET_V8_1
    )
    st = GameState(cfg_81)
    _finish_setup_default(st)
    for tid in ("G7", "R1", "R2", "M5", "M1"):  # G_rep=1 (A=1), R_rep=2 (o=2), N_rep=2
        idx = st.find_lisiere_slot_by_tile_id(tid)
        assert idx is not None
        st.set_lisiere_tile_state(idx, LISIERE_ROOTED, 0)
    st.tour = 4
    st.set_tour_marker_tilted(False)

    # Nids ne comptent PAS en V8.1 : besoin strict de R_rep >= 3 et G_rep >= 2
    assert not st.is_sommeil_victory()
    assert not st.is_eveil_gardiens_victory()

    idx_r10 = st.find_lisiere_slot_by_tile_id("R10")
    idx_g13 = st.find_lisiere_slot_by_tile_id("G13")
    assert idx_r10 is not None and idx_g13 is not None
    st.set_lisiere_tile_state(idx_r10, LISIERE_ROOTED, 0)
    st.set_lisiere_tile_state(idx_g13, LISIERE_ROOTED, 0)
    assert st.is_sommeil_victory()
    assert st.is_eveil_gardiens_victory()

    # Sous V8.0, 2 Rêves + 1 Gardien + Nid joker suffisent encore
    st_80 = GameState(
        GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "H", "E", "I"),
            exp_seed=8117,
            rules_preset=RULES_PRESET_V8_0,
        )
    )
    _finish_setup_default(st_80)
    for tid in ("G7", "R1", "R2", "M5"):
        idx = st_80.find_lisiere_slot_by_tile_id(tid)
        assert idx is not None
        st_80.set_lisiere_tile_state(idx, LISIERE_ROOTED, 0)
    st_80.tour = 4
    assert st_80.is_sommeil_victory()
    assert st_80.is_eveil_gardiens_victory()


def test_v81_guaranteed_bonus_draws_temps_1b() -> None:
    """Temps 1b V8.1 garantit 1 (T1-5) ou 2 (T6-8) machines disponibles au max(2d6) en ignorant doublons/Patron/Sabotage."""
    from engine.core_engine import _resolve_engagement_1a_1b_1c
    from engine.primitives import verb_semer_au_sac

    cfg = GameConfig(
        n_players=3, mode=4, peuples=("M", "R", "O"), exp_seed=8119, rules_preset=RULES_PRESET_V8_1
    )
    st = GameState(cfg)
    _finish_setup_default(st)
    _return_current_hands_to_bag(st)

    # Semer 2 Sabotages puis préparer un sac contrôlé avec Sabotage + doublon de (0, Abatteuse) devant (1, Bulldozer)
    verb_semer_au_sac(st, 2)
    pool = list(st.remaining_bag_cards())
    c_ab0 = machine_card_code(0, MACHINE_ABATTEUSE)
    c_bu0 = machine_card_code(0, MACHINE_BULLDOZER)
    c_ab1 = machine_card_code(1, MACHINE_ABATTEUSE)
    c_bu1 = machine_card_code(1, MACHINE_BULLDOZER)

    for c in (c_ab0, c_bu0, c_ab1, c_bu1, CARD_SABOTAGE):
        pool.remove(c)
    st.tour = 3
    st.patron_in_game = True
    # Seat 0 (M) tient Le Patron -> engage (0, Abatteuse) en Temps 1a pendant que c_ab0 reste légitimement dans le sac
    st.set_player_hand(0, CARD_PATRON, 1, 2)
    st.set_player_hand(1, c_bu0, 2, 3)
    st.set_player_hand(2, c_ab1, 3, 3)
    st.set_bag_cards([CARD_SABOTAGE, c_ab0, c_bu1, *pool])

    _jump_to_step(st, STEP_4_1_ENGAGEMENT)
    _resolve_engagement_1a_1b_1c(st)
    # Le bonus doit avoir écarté Sabotage + doublon c_ab0 et garanti l'engagement de c_bu1
    assert st.get_machine_engaged_col(1, MACHINE_BULLDOZER) >= 1
    assert audit_physical_table_state(st) == []


def test_v81_contingency_start_p3_p4_and_full_bot_games() -> None:
    """Levier § 6 P3/P4 + parties complètes B0/B2/B3 en V8.1 à zéro défaut M11.1."""
    cfg_p34 = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "I"),
        exp_seed=8123,
        rules_preset=RULES_PRESET_V8_1,
        v81_machines_start_p3_p4=True,
    )
    st_p34 = GameState(cfg_p34)
    for r in range(4):
        assert st_p34.get_machine_pos_status(r, MACHINE_BULLDOZER)[0] == 3
        assert st_p34.get_machine_pos_status(r, MACHINE_ABATTEUSE)[0] == 4
    assert audit_physical_table_state(st_p34) == []

    for bot_fn in (play_game_b0, play_game_b2):
        st_run = GameState(
            GameConfig(
                n_players=4,
                mode=4,
                peuples=("M", "R", "H", "I"),
                exp_seed=8129,
                rules_preset=RULES_PRESET_V8_1,
                continue_after_early_victory=True,
            )
        )
        tel = TelemetryTracker()
        over = bot_fn(st_run, telemetry=tel)
        assert over.tour_fin == 8
        v81_s = tel.v80_summary()
        assert v81_s.m11_1_violations == 0
        assert audit_physical_table_state(st_run) == []
        for s in range(4):
            for d in (0, 1):
                assert not st_run.is_defender_couche(s, d)

    st_b3 = GameState(
        GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "R", "O"),
            exp_seed=8131,
            rules_preset=RULES_PRESET_V8_1,
            continue_after_early_victory=True,
        )
    )
    tel_b3 = TelemetryTracker()
    over_b3 = play_game_b3(st_b3, n_determinizations=2, max_determinizations=2, max_candidates=2, telemetry=tel_b3)
    assert over_b3.tour_fin == 8
    assert tel_b3.v80_summary().m11_1_violations == 0
    assert audit_physical_table_state(st_b3) == []


def test_v81_step2_impasse_all_rays_razed_terminates() -> None:
    """Cas extrême où les 3 rayons sont rasés et le Campement saturé : l'Étape 2.1 doit passer proprement sans boucle infinie."""
    cfg = GameConfig(
        n_players=3,
        mode=1,
        rules_preset=RULES_PRESET_V8_1,
        peuples=("M", "E", "I"),
        profil_piste="P5_12233",
        exp_seed=910_000,
        rep_id=12,
        max_revision_passes=0,
    )
    st = GameState(cfg)
    tel = TelemetryTracker()
    over = play_game_b0(st, max_steps=2000, telemetry=tel)
    assert over.tour_fin == 8
    assert tel.v80_summary().m11_1_violations == 0
    assert audit_physical_table_state(st) == []

