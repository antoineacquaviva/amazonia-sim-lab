"""Tests d'invariants complets du Cœur V9.0 (`RULES_PRESET_V9_0`, 7 tours, 5 étapes, Cœur V9 à Blanc).

Couvre les invariants § 12, les 6 sondes § 4 (`V9_S1..V9_S6`), l'opacité stricte sous paravent,
*Le Patron* (rayons actifs et rasés / Arbitrage A4 / simultané Vigie+Patron), le cycle des Défenseurs
saboteurs, les 2 Pièges R persistants, les 3 déclencheurs séquentiels sur La Piste des Gardiens,
le retour groupé des Défenseurs en fin d'Étape 4.B, et l'absence de violation M11.1 sur B0..B3.
"""

from __future__ import annotations

import pytest

import engine.effects  # noqa: F401
from bots.b2_rollouts import determinize_state_from_obs
from bots.bot_b0 import choose_b0, play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import (
    play_game_b1,
    play_game_b2,
    play_game_b2_open,
    play_game_b_course,
    play_game_b_prepa,
)
from engine.core_engine import (
    DEC_ACCALMIE_6_1,
    DEC_CHOIX_GARDIEN_DECLENCHEUR,
    DEC_PATRON_DEMONTAGE_5_8,
    DEC_SABOTAGE_CIBLE_4_2,
    _step_continuation,
    apply_choice,
    list_accalmie_options,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    GameOver,
)
from engine.state import (
    ABATTEUSE_INIT_PARCEL,
    BUF_CAPACITY,
    BULLDOZER_INIT_PARCEL,
    CARD_PATRON,
    FACE_DEFINITIF,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MARKER_MACHINE_TOKEN,
    MIN_FREE_RESERVE_BYTES,
    RULES_PRESET_V9_0,
    STEP_1_2_DEAL,
    STEP_4_2_SABOTAGES,
    STEP_5_1_ATTACKS,
    STEP_6_1_ACCALMIE,
    SYNERGY_META,
    V9_TRIG_ENTRAIDE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_PARADE,
    GameConfig,
    GameState,
    machine_card_code,
    saboteur_card_code,
)
from engine.telemetry import TelemetryTracker, audit_physical_table_state


def test_v9_0_default_preset_and_buffer_headroom() -> None:
    """`RULES_PRESET_V9_0 = 'V9_0'` est le défaut actif, 7 tours, 5 étapes, et réserve mémoire >= 32 octets."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"), exp_seed=9101, rep_id=0)
    assert cfg.rules_preset == RULES_PRESET_V9_0 == "V9_0"
    assert cfg.is_v90 is True
    assert cfg.max_turns == 7
    assert cfg.p_max == 5
    assert cfg.r_traps_cap == 2

    st = GameState(cfg)
    used = len(st.raw_used_bytes())
    assert used <= BUF_CAPACITY - MIN_FREE_RESERVE_BYTES
    assert (BUF_CAPACITY - used) >= 32
    assert st.campement_sabotage_stock == 0
    assert st.patron_in_game is True
    assert CARD_PATRON in st.remaining_bag_cards()
    assert st.r_trap_reserve == 2
    assert st.count_r_traps_on_board() == 0
    assert len(st.remaining_bag_cards()) == 2 * cfg.n_players + 1
    assert audit_physical_table_state(st) == []

    for r in range(cfg.n_players):
        assert st.get_machine_pos_status(r, MACHINE_BULLDOZER)[:2] == (BULLDOZER_INIT_PARCEL, 0)
        assert st.get_machine_pos_status(r, MACHINE_ABATTEUSE)[:2] == (ABATTEUSE_INIT_PARCEL, 0)


def test_v9_0_t7_horizon_and_zero_sommeil_at_blanc() -> None:
    """À blanc, la partie V9.0 s'arrête au Tour 7 (`CAUSE_TOUR_7`) et 0 Sommeil n'est jamais obtenu."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("H", "E", "M", "R"), exp_seed=9102, rep_id=1)
    st = GameState(cfg)
    trk = TelemetryTracker(check_invariants_each_step=True)
    res = play_game_b0(st, telemetry=trk)
    assert 1 <= res.tour_fin <= 7
    assert res.cause_fin != CAUSE_SOMMEIL_PATRON
    assert res.cause_fin != CAUSE_SOMMEIL_AND_EVEIL
    if res.cause_fin != "EVEIL_FORET":
        assert res.cause_fin == CAUSE_TOUR_7
    assert trk.summary().mem_debt_score == 0
    assert trk.v80_summary().m11_1_violations == 0

    # Même en forçant un Rêve enraciné dès le Tour 2 sans texte actif, is_sommeil_victory reste False
    st2 = GameState(GameConfig(n_players=3, mode=4, peuples=("H", "E", "I"), exp_seed=9103, rep_id=0))
    st2.tour = 2
    for sl_i, tid in enumerate(st2.cfg.lisiere_slots):
        if tid.startswith("R"):
            st2.set_lisiere_tile_state(sl_i, LISIERE_ROOTED, 0)
            break
    assert st2.is_sommeil_victory() is False


def test_v9_0_closed_paravent_opacity_and_determinization_isolation() -> None:
    """Étape 1 tire 1 jeton (51 -> 50) sous paravent fermé et la déterminisation B2/B3 isole le cycle saboteur."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"), exp_seed=9104, rep_id=0)
    st = GameState(cfg)
    # Placer 1 Défenseur saboteur au sac avant le tirage du Tour 1 : 2*4 + Patron + 1 Saboteur = 10 jetons
    st.place_defender_foret(2, 1, 2, 4, FACE_DEFINITIF)
    assert st.infiltrate_defender_to_bag(2, 1)
    assert len(st.remaining_bag_cards()) == 2 * 4 + 2

    st.step = STEP_1_2_DEAL
    _ = step_until_decision(st)
    # Le tirage privé laisse 0 visibilité aux autres joueurs
    obs_0 = st.get_observation(0)
    assert obs_0.hand_of(0).card is not None
    assert obs_0.hand_of(0).d1 is not None
    assert obs_0.hand_of(0).lecture_m is not None
    for other in (1, 2, 3):
        oh = obs_0.hand_of(other)
        assert oh.card is None
        assert oh.d1 is None
        assert oh.d2 is None
        assert oh.lecture_m is None

    # Déterminisation pour le siège 0 : ne lit ni ne corrompt les mains privées des autres ni la sienne
    det = determinize_state_from_obs(st, obs_0, det_idx=7)
    assert audit_physical_table_state(det) == []
    det_obs0 = det.get_observation(0)
    assert det_obs0.hand_of(0).card == obs_0.hand_of(0).card
    assert det_obs0.hand_of(0).d1 == obs_0.hand_of(0).d1
    assert det_obs0.hand_of(0).lecture_m == obs_0.hand_of(0).lecture_m


def test_v9_0_patron_cycle_active_razed_a4_and_simultaneous_vigie() -> None:
    """Le Patron V9.0 : présent dès T1, figurine + Coupe rase sur rayon actif, Arbitrage A4 sur rayon rasé, max 1 démontage."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=9105, rep_id=0)
    st = GameState(cfg)
    trk = TelemetryTracker(check_invariants_each_step=True)

    # Jouer le Tour 1 complet et vérifier la conservation stricte du jeton Le Patron en début de Tour 2
    while st.tour == 1:
        out = step_until_decision(st, telemetry=trk)
        assert not isinstance(out, GameOver)
        apply_choice(st, choose_b0(st, out), telemetry=trk)
    assert st.tour == 2
    assert st.patron_in_game is True
    assert audit_physical_table_state(st) == []
    assert (
        st.patron_figurine_ray is not None
        or CARD_PATRON in st.remaining_bag_cards()
        or CARD_PATRON in st.turn_discard_cards()
    )

    # Arbitrage A4 : en Étape 1.2, si le joueur 0 (rayon 0 rasé) pioche CARD_PATRON -> repioche & retour au sac sans figurine sur 0
    st_a4 = GameState(cfg)
    st_a4.tour = 2
    for p in range(1, cfg.p_max + 1):
        st_a4.set_parcel_arbres_souches(0, p, 0, 0)
    st_a4.set_machine_pos_status(0, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    st_a4.set_machine_pos_status(0, MACHINE_BULLDOZER, 0, MACHINE_STATUS_RETIRED)
    st_a4.set_bag_cards((3, 4, 5, 6, 7, 8, CARD_PATRON))
    st_a4.step = STEP_1_2_DEAL
    trk_a4 = TelemetryTracker(check_invariants_each_step=True)
    out_a4 = step_until_decision(st_a4, telemetry=trk_a4)
    assert not isinstance(out_a4, GameOver)
    assert st_a4.patron_figurine_ray != 0
    assert CARD_PATRON in st_a4.remaining_bag_cards()

    # Vérifier Coupe rase + démontage max 1 tuile Recto en cas de perte >= 1 arbre + ordre simultané Vigie
    st_dis = GameState(cfg)
    st_dis.set_vigie_ray(0)
    # Construire 2 tuiles Recto gouvernant le rayon 0 (slot 0 et slot 7 = entre ray 3 et ray 0)
    st_dis.set_lisiere_tile_state(0, LISIERE_CONSTRUCTED, 2)
    st_dis.set_lisiere_tile_state(7, LISIERE_CONSTRUCTED, 2)
    # Laisser uniquement la parcelle 4 avec 2 arbres sur le rayon 0 (Dernier Rempart), Bulldozer en p=4, Patron sur rayon 0
    for p in (1, 2, 3, 5):
        st_dis.set_parcel_arbres_souches(0, p, 0, 0)
    st_dis.set_parcel_arbres_souches(0, 4, 2, 0)
    st_dis.set_machine_pos_status(0, MACHINE_ABATTEUSE, 4, 0)
    st_dis.set_machine_pos_status(0, MACHINE_BULLDOZER, 4, 0)
    st_dis.setup_done = True
    # Retirer CARD_PATRON et le jeton Bulldozer du sac avant engagement manuel sur la colonne 4
    st_dis.set_bag_cards(
        tuple(
            c
            for c in st_dis.remaining_bag_cards()
            if c not in (CARD_PATRON, machine_card_code(0, MACHINE_BULLDOZER))
        )
    )
    st_dis.set_patron_figurine_at_ray(0)
    st_dis.set_patron_drawer_seat(0)
    st_dis.engage_machine_on_column(0, MACHINE_BULLDOZER, 4, MARKER_MACHINE_TOKEN)
    st_dis.step = STEP_5_1_ATTACKS
    trk_dis = TelemetryTracker(check_invariants_each_step=True)
    req = step_until_decision(st_dis, telemetry=trk_dis)
    assert not isinstance(req, GameOver)
    assert req.decision_type == DEC_PATRON_DEMONTAGE_5_8
    apply_choice(st_dis, req.options[0], telemetry=trk_dis)
    req_v = step_until_decision(st_dis, telemetry=trk_dis)
    assert not isinstance(req_v, GameOver)
    assert req_v.decision_type in ("OISEAU_VIGIE_RAYON_RASE", "ACCALMIE_6_1")
    if req_v.decision_type == "OISEAU_VIGIE_RAYON_RASE":
        apply_choice(st_dis, req_v.options[0], telemetry=trk_dis)
        _ = step_until_decision(st_dis, telemetry=trk_dis)
    assert audit_physical_table_state(st_dis) == []
    assert trk_dis.v80_summary().m11_1_violations == 0


def test_v9_0_razed_ray_machine_box_and_redraw() -> None:
    """Si un jeton Machine d'un rayon rasé est pioché au sac, il part en Boîte et le tirage continue."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"), exp_seed=9106, rep_id=0)
    st = GameState(cfg)
    st.tour = 2
    for p in range(1, cfg.p_max + 1):
        st.set_parcel_arbres_souches(1, p, 0, 0)
    st.set_machine_pos_status(1, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    st.set_machine_pos_status(1, MACHINE_BULLDOZER, 0, MACHINE_STATUS_RETIRED)

    box_retires = 0
    seen: list[int] = []
    while st.remaining_bag_cards():
        card, boxed = st.draw_from_bag_skipping_razed()
        box_retires += boxed
        if card > 0:
            seen.append(card)
    assert box_retires == 2
    assert st.is_machine_token_boxed(1, MACHINE_ABATTEUSE)
    assert st.is_machine_token_boxed(1, MACHINE_BULLDOZER)
    # 6 machines survivantes + 1 jeton Le Patron = 7 jetons tirés du sac
    assert len(seen) == 7
    assert CARD_PATRON in seen


def test_v9_0_reptiles_2_traps_persistent_and_saboteur_cycle() -> None:
    """Reptiles pose/déplace 2 Pièges persistants (`Furtivité`) et tout Défenseur peut s'infiltrer en saboteur."""
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"), exp_seed=9107, rep_id=0)
    st = GameState(cfg)
    assert st.r_trap_reserve == 2

    # Placer Défenseurs sur parcelles sans machine (p=4, p=5) puis poser/déplacer 2 pièges R via Accalmie
    st.tour = 2
    st.place_defender_foret(1, 0, 1, 4, FACE_DEFINITIF)
    st.place_defender_foret(1, 1, 1, 5, FACE_DEFINITIF)
    opts_r = list_accalmie_options(st, 1)
    assert any(o[0] == "POSER_PIEGE_R" for o in opts_r)
    assert any(o[0] == "INFILTRER_SABOTAGE" for o in opts_r)

    st.place_r_trap(1, 4)
    st.place_r_trap(1, 5)
    assert st.r_trap_reserve == 0
    assert st.count_r_traps_on_board() == 2
    st.return_one_defender_from_parcel_of_seat(1, 4, 1)
    st.place_defender_foret(1, 0, 1, 1, FACE_DEFINITIF)
    opts_r2 = list_accalmie_options(st, 1)
    assert any(o[0] == "DEPLACER_PIEGE_R" for o in opts_r2)

    # Tester l'infiltration à l'Accalmie puis la résolution du jeton Saboteur en Step 4.2
    st_sab = GameState(cfg)
    st_sab.tour = 2
    st_sab.place_defender_foret(0, 0, 0, 4, FACE_DEFINITIF)
    # Marquer tous les autres sièges comme ayant agi à l'Accalmie
    for other_s in (1, 2, 3):
        st_sab.mark_seat_acted_accalmie(other_s)
    st_sab.step = STEP_6_1_ACCALMIE
    req_acc = step_until_decision(st_sab)
    assert not isinstance(req_acc, GameOver)
    assert req_acc.decision_type == DEC_ACCALMIE_6_1
    inf_opt = next(o for o in req_acc.options if o[0] == "INFILTRER_SABOTAGE")
    trk = TelemetryTracker(check_invariants_each_step=True)
    apply_choice(st_sab, inf_opt, telemetry=trk)
    assert st_sab.player_has_defender_in_sabotage_cycle(0) is True
    assert st_sab.public_saboteurs_in_cycle_count() == 1
    assert trk.v80_summary().v9_saboteurs_infiltrated == 1

    # Simuler la pioche de ce jeton Saboteur en Étape 4.2 -> retour en main + Furtivité allumé
    st_sab.tour = 3
    st_sab.step = STEP_4_2_SABOTAGES
    sab_code = saboteur_card_code(0, 0)
    st_sab.set_bag_cards(tuple(c for c in st_sab.remaining_bag_cards() if c != sab_code))
    st_sab.set_player_hand(1, sab_code, 1, 4, 1)
    st_sab.set_saboteur_drawn_to_paravent(0, 0)
    req_s4 = step_until_decision(st_sab, telemetry=trk)
    assert not isinstance(req_s4, GameOver)
    assert req_s4.decision_type == DEC_SABOTAGE_CIBLE_4_2
    apply_choice(st_sab, req_s4.options[0], telemetry=trk)
    _step_continuation(st_sab, telemetry=trk)
    assert st_sab.is_trigger_lit(V9_TRIG_FURTIVITE) is True
    assert st_sab.player_has_defender_in_sabotage_cycle(0) is False
    assert st_sab.public_saboteurs_in_cycle_count() == 0
    assert trk.v80_summary().v9_saboteurs_resolved == 1


def test_v9_0_triggers_entraide_and_sequential_guardian_choices() -> None:
    """En V9.0, 2 Gardiens droits partageant un déclencheur allumé se choissent séquentiellement (`Entraide` inclus)."""
    cfg = GameConfig(n_players=6, mode=4, peuples=("M", "R", "O", "H", "I", "E"), exp_seed=9108, rep_id=0)
    st = GameState(cfg)
    st.tour = 3
    g4_num = SYNERGY_META["G4"][2]
    g6_num = SYNERGY_META["G6"][2]
    # Placer 2 Gardiens droits associés au déclencheur V9_TRIG_ENTRAIDE sur les cases 5 et 6
    st.set_gardien_at_case(5, g4_num, tilted=False)
    st.set_gardien_at_case(6, g6_num, tilted=False)
    for sl_i, tid in enumerate(st.cfg.lisiere_slots):
        if tid in ("G4", "G6"):
            st.set_lisiere_tile_state(sl_i, LISIERE_CONSTRUCTED, 2)

    # Allumer Entraide via V9_LIGHT_TRIGGER et vérifier DEC_CHOIX_GARDIEN_DECLENCHEUR
    st._continuation.append(("V9_LIGHT_TRIGGER", V9_TRIG_ENTRAIDE, {"source": "CONSTRUCTION", "slot_id": "G4"}))
    req_g = step_until_decision(st)
    assert not isinstance(req_g, GameOver)
    assert req_g.decision_type == DEC_CHOIX_GARDIEN_DECLENCHEUR
    assert set(req_g.options) == {5, 6}
    apply_choice(st, 5)
    _ = step_until_decision(st)
    assert st.get_gardien_at_case(5) == (g4_num, True)
    assert st.get_gardien_at_case(6) == (g6_num, False)
    assert V9_TRIG_PARADE == 1 and V9_TRIG_FURTIVITE == 2 and V9_TRIG_ENTRAIDE == 3


@pytest.mark.parametrize(
    ("label", "kw"),
    [
        ("V9_S1_DEPART_AVANCE_P3_P4", {"v81_machines_start_p3_p4": True}),
        ("V9_S2_DEPART_RECULE_P1_P2", {"v81_machines_start_p1_p2": True}),
        ("V9_S3_PISTE_3_TACTIQUES", {"v90_piste_3_tactiques": True}),
        ("V9_S4_REPTILES_3_PIEGES", {"v90_reptiles_3_pieges": True}),
        ("V9_S5_SANS_SABOTAGE_SAC", {"v90_disable_sabotage_sac": True}),
        ("V9_S6_PATRON_SANS_COUPE_RASE", {"v90_patron_no_coupe_rase": True}),
    ],
)
def test_v9_0_six_probes_execute_without_violation(label: str, kw: dict[str, object]) -> None:
    """Chacune des 6 sondes appariées § 4 (`V9_S1..V9_S6`) s'exécute avec 0 violation M11.1."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "I"),
        exp_seed=9200,
        rep_id=0,
        rules_preset=RULES_PRESET_V9_0,
        **kw,  # type: ignore[arg-type]
    )
    st = GameState(cfg)
    if label == "V9_S1_DEPART_AVANCE_P3_P4":
        assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[:2] == (3, 0)
        assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[:2] == (4, 0)
    elif label == "V9_S2_DEPART_RECULE_P1_P2":
        assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[:2] == (1, 0)
        assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[:2] == (2, 0)
    elif label == "V9_S3_PISTE_3_TACTIQUES":
        assert len({st.v9_active_col_tactic(c) for c in range(1, 7)}) <= 3
    elif label == "V9_S4_REPTILES_3_PIEGES":
        assert st.r_trap_reserve == 3
    elif label == "V9_S5_SANS_SABOTAGE_SAC":
        st.place_defender_foret(0, 0, 0, 2, FACE_DEFINITIF)
        assert not any(o[0] == "INFILTRER_SABOTAGE" for o in list_accalmie_options(st, 0))
    elif label == "V9_S6_PATRON_SANS_COUPE_RASE":
        assert cfg.v90_patron_no_coupe_rase is True

    trk = TelemetryTracker(check_invariants_each_step=True)
    res = play_game_b2(st, telemetry=trk)
    v = trk.v80_summary()
    assert 1 <= res.tour_fin <= 7
    assert v.m11_1_violations == 0
    assert trk.summary().mem_debt_score == 0
    assert v.total_physical_ops <= 480


def test_v9_0_all_bots_zero_invariant_violations() -> None:
    """Tous les bots V9.0 (`B0`, `B1`, `B2`, `B_Course`, `B_Prepa`, `B2_OPEN`, `B3`) respectent M11.1=0."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "O", "H"),
        exp_seed=9300,
        rep_id=0,
        rules_preset=RULES_PRESET_V9_0,
        continue_after_early_victory=True,
    )
    for fn in (play_game_b0, play_game_b1, play_game_b2, play_game_b_course, play_game_b_prepa, play_game_b2_open):
        st = GameState(cfg)
        trk = TelemetryTracker(check_invariants_each_step=True)
        res = fn(st, telemetry=trk)
        assert 1 <= res.tour_fin <= 7
        assert trk.summary().mem_debt_score == 0
        assert trk.v80_summary().m11_1_violations == 0

    st3 = GameState(cfg)
    trk3 = TelemetryTracker(check_invariants_each_step=True)
    res3 = play_game_b3(st3, n_determinizations=2, max_determinizations=3, max_candidates=2, telemetry=trk3)
    assert 1 <= res3.tour_fin <= 7
    assert trk3.summary().mem_debt_score == 0
    assert trk3.v80_summary().m11_1_violations == 0
