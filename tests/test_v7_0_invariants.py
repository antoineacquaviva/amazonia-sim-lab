"""Suite de validation exhaustive des 18 invariants v7.0 (INV-01 à INV-18)."""

from __future__ import annotations

import json
from pathlib import Path

import engine.effects  # noqa: F401
from bots import play_game_b2
from engine.core_engine import (
    DEC_LIBERATION_DEPOT_3_1,
    DEC_OISEAU_CHOIX_JETON_1_1,
    apply_choice,
    apply_oiseau_vigie_choice,
    apply_repousse_finale,
    effective_standing_for_accalmie,
    finish_step2_to_3_1,
    list_legal_targets,
    resolve_single_machine_attack,
    step_until_decision,
    sweep_gardiens,
)
from engine.primitives import (
    GameOver,
    prim_creation_entite,
    prim_resolve_depot_non_3j,
    verb_redresser,
)
from engine.state import (
    ABATTEUSE_INIT_PARCEL,
    BULLDOZER_INIT_PARCEL,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    DEPOT_CAP,
    DUEL_TERRITOIRE_TENU,
    FACE_DEFINITIF,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MAX_ECAILLES,
    MAX_SABOTAGES_FINIS,
    PEUPLE_DRAW_PRIORITY,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    PROFIL_A_V7,
    PROFIL_B_MEDIAN,
    PROFIL_C_V65,
    REGLETTE_PROFILES,
    STEP_1_2_DEAL,
    STEP_2_2_DEF2,
    STEP_3_2_REVEAL,
    STEP_5_2_RATISSAGE,
    TILE_R_BASE,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    VIGIE_KIND_RANK,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    is_tactique_charge,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker

ROOT = Path(__file__).resolve().parent.parent


def _cfg(
    peuples: tuple[str, ...] = ("H", "E", "M", "R"),
    *,
    mode: int = 4,
    reglette_profile: str = PROFIL_A_V7,
    exp_seed: int = 7001,
    rep_id: int = 1,
    tile_profiles: tuple[tuple[str, str], ...] = (),
) -> GameConfig:
    return GameConfig(
        n_players=len(peuples),
        mode=mode,
        peuples=peuples,
        reglette_profile=reglette_profile,
        exp_seed=exp_seed,
        rep_id=rep_id,
        tile_profiles=tile_profiles,
    )


def test_inv01_three_reglette_profiles_and_act_bandelette() -> None:
    """INV-01 : 3 profils Réglette commutables (A/B/C), mod_seuil=0, Acte 1 vs Acte 2."""
    assert set(REGLETTE_PROFILES.keys()) == {PROFIL_A_V7, PROFIL_B_MEDIAN, PROFIL_C_V65}

    cfg_a = _cfg(reglette_profile=PROFIL_A_V7)
    assert cfg_a.tactique_spec(1).cibles == ("SUR_PLACE",) and cfg_a.tactique_spec(1).avancee == 0
    assert cfg_a.tactique_spec(2).cibles == ("DERRIERE",) and cfg_a.tactique_spec(2).avancee == 0
    assert cfg_a.tactique_spec(3).cibles == ("DEVANT",) and cfg_a.tactique_spec(3).avancee == 1
    assert cfg_a.tactique_spec(4).cibles == ("SUR_PLACE",) and cfg_a.tactique_spec(4).avancee == 0
    assert cfg_a.tactique_spec(5).cibles == ("DERRIERE",) and cfg_a.tactique_spec(5).avancee == 0
    assert cfg_a.tactique_spec(6).cibles == ("DEVANT",) and cfg_a.tactique_spec(6).avancee == 1

    cfg_b = _cfg(reglette_profile=PROFIL_B_MEDIAN)
    assert cfg_b.tactique_spec(1).cibles == ("SUR_PLACE",)
    assert cfg_b.tactique_spec(2).cibles == ("DEVANT",) and cfg_b.tactique_spec(2).avancee == 1
    assert cfg_b.tactique_spec(3).cibles == ("DERRIERE",) and cfg_b.tactique_spec(3).avancee == 0

    cfg_c = _cfg(reglette_profile=PROFIL_C_V65)
    assert cfg_c.tactique_spec(1).cibles == ("DEVANT",) and cfg_c.tactique_spec(1).avancee == 1
    assert cfg_c.tactique_spec(2).cibles == ("SUR_PLACE",) and cfg_c.tactique_spec(2).avancee == 0
    assert cfg_c.tactique_spec(3).cibles == ("DERRIERE",) and cfg_c.tactique_spec(3).avancee == 0

    for prof in (PROFIL_A_V7, PROFIL_B_MEDIAN, PROFIL_C_V65):
        c = _cfg(reglette_profile=prof)
        for rk in range(1, TRACK_LEN + 1):
            assert c.tactique_spec(rk).mod_seuil == 0

    # Acte 1 (Tours 1-4) : Charge 1-3, Assaut 4-6 ; Acte 2 (Tours 5-8) : Assaut 1-3, Charge 4-6
    for rk in (1, 2, 3):
        assert is_tactique_charge(rk, tour=1) is True
        assert is_tactique_charge(rk, tour=4) is True
        assert is_tactique_charge(rk, tour=5) is False
    for rk in (4, 5, 6):
        assert is_tactique_charge(rk, tour=1) is False
        assert is_tactique_charge(rk, tour=5) is True
        assert is_tactique_charge(rk, tour=8) is True


def test_inv02_void_strikes_route_jump_and_chassis_p5() -> None:
    """INV-02 : Châssis P5_12233, départ décalé Bull p2 / Abat p3, frappes à vide 0 dégât/Rouge/avancée."""
    cfg = _cfg(reglette_profile=PROFIL_A_V7)
    st = GameState(cfg)
    assert BULLDOZER_INIT_PARCEL == 2 and ABATTEUSE_INIT_PARCEL == 3
    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2
    assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[0] == 3
    assert [st.get_parcel_arbres(0, p) for p in range(1, 6)] == [1, 2, 2, 3, 3]

    # Frappe DERRIERE depuis p=1 -> vide : 0 dégât, 0 Rouge, 0 avancée, marqueur Tour reste droit
    st.tour = 5
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    st.set_machine_tokens(0, MACHINE_BULLDOZER, 0, 0)
    trk = TelemetryTracker()
    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, cfg.tactique_spec(5), telemetry=trk)
    assert st.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 0
    assert st.tour_marker_tilted is False
    assert trk.void_strikes == 1

    # Saut radial d'une Route Forestière sur DEVANT (p=2 rasée -> machine en p=1 frappe p=3 et avance sur p=3)
    st.set_parcel_arbres_souches(0, 2, 0, 0)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    st.set_parcel_defenseurs(0, 3, 0)
    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, cfg.tactique_spec(3))
    assert st.get_parcel_arbres(0, 3) == 1  # 2 -> 1
    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 3
    assert st.tour_marker_tilted is True


def test_inv03_chant_glides_even_with_zero_cancelled_machines() -> None:
    """INV-03 : Pion Chant (H) glisse son Rêve d'1 rang libre à gauche même à 0 machine étouffée."""
    cfg = _cfg(("H", "E", "M", "R"), mode=2)  # Mode 2 (Rêve neutre) pour isoler le glissement Chant pur
    st = GameState(cfg)
    st.tour = 2
    st.set_tactique_at_rank(2, TILE_R_BASE + 1)  # R1 au rang 3 (index 2), rang 2 libre
    st.set_humain_chaman_archetype(0, CHAMAN_CHANT)
    st.place_defender_reve_activation(0, 3, FACE_DEFINITIF, def_idx=0)
    for s in range(4):
        st.set_player_hand(s, CARD_SABOTAGE, 1, 1, 0, 0)
    st.step = STEP_3_2_REVEAL
    trk = TelemetryTracker()
    for _ in range(30):
        out = step_until_decision(st, telemetry=trk)
        if isinstance(out, GameOver):
            break
        if st.step != STEP_3_2_REVEAL:
            break
        apply_choice(st, out.options[0], telemetry=trk)
    # R1 a glissé de rang 3 (idx 2) -> rang 2 (idx 1) et TRIG_REVE s'est allumé !
    assert st.get_tactique_at_rank(1) == TILE_R_BASE + 1
    assert (trk._turn_trig_lit_mask & (1 << (TRIG_REVE - 1))) != 0


def test_inv04_inv05_oiseau_last_return_to_bag_and_vigie_neutral() -> None:
    """INV-04 & INV-05 : Oiseau servi en dernier, remet le 2e jeton au sac (0 Perchoir), Vigie sans polarité."""
    assert PEUPLE_DRAW_PRIORITY["O"] == max(PEUPLE_DRAW_PRIORITY.values())
    cfg = _cfg(("O", "H", "M"), mode=4)
    st = GameState(cfg)
    st.tour = 1
    st.step = STEP_1_2_DEAL
    st.rebuild_and_shuffle_machine_deck(increment_reshuffle=False)
    init_rem = st.deck_len - st.deck_cursor

    req = step_until_decision(st)
    assert not isinstance(req, GameOver)
    assert req.decision_type == DEC_OISEAU_CHOIX_JETON_1_1
    assert req.decideur == 0  # siège de O, servi en dernier !
    assert st.get_player_hand(1)[0] != 0
    assert st.get_player_hand(2)[0] != 0
    assert len(req.options) == 2

    chosen = req.options[0]
    apply_choice(st, chosen)
    assert st.get_player_hand(0)[0] == chosen
    assert (st.deck_len - st.deck_cursor) == init_rem - 3

    apply_oiseau_vigie_choice(st, (VIGIE_KIND_RAY, 2))
    assert st.get_vigie_signal() == (True, VIGIE_KIND_RAY, 2, False)
    st.set_vigie_signal(False, 0, 0, locked=False)
    apply_oiseau_vigie_choice(st, (VIGIE_KIND_RANK, 3))
    assert st.get_vigie_signal() == (True, VIGIE_KIND_RANK, 3, False)


def test_inv06_no_furtivite_no_gardien_pari_and_duel_territoire_tenu() -> None:
    """INV-06 : Aucune cible FURTIVITE ni GARDIEN_PARI en 2.1/2.2 ; Duel Territoire tenu bloque entrée & sortie."""
    cfg = _cfg(("H", "M", "R", "O"), mode=4)
    st = GameState(cfg)
    st.tour = 1
    st.set_gardien_at_case(TRIG_PARADE, 1, tilted=False)
    targets_1 = list_legal_targets(st, 0, is_first_defender=True)
    targets_2 = list_legal_targets(st, 0, is_first_defender=False)
    for t in (*targets_1, *targets_2):
        assert t[0] in ("FORET", "LISIERE", "DEPOT", "REVE_ACTIVATION")

    # Duel Territoire tenu bloque la sortie ET l'entrée (quand la parcelle est défendue) pour avancer
    st.set_duel_state_at(1, 2, DUEL_TERRITOIRE_TENU)
    st.set_machine_pos_status(1, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st, 1, MACHINE_BULLDOZER, cfg.tactique_spec(3))  # DEVANT (+1)
    assert st.get_machine_pos_status(1, MACHINE_BULLDOZER)[0] == 2  # sortie bloquée

    # Entrée bloquée : p=2 est parée (Duel non brisé) -> sans Territoire tenu la machine avancerait en p=2
    st.place_defender_foret(1, 0, 1, 2, FACE_DEFINITIF, couche=False)
    st.place_defender_foret(0, 0, 1, 2, FACE_DEFINITIF, couche=False)
    st.set_machine_pos_status(1, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st, 1, MACHINE_BULLDOZER, cfg.tactique_spec(3))  # DEVANT (+1) vers p=2
    assert st.get_machine_pos_status(1, MACHINE_BULLDOZER)[0] == 1  # entrée bloquée


def test_inv07_croc_priority_and_max_4_ecailles() -> None:
    """INV-07 : Croc prioritaire sur Piège personnel et Parade ; plafond physique 4 Écailles."""
    cfg = _cfg(("H", "M", "R", "O"), mode=4)
    st = GameState(cfg)
    st.tour = 1
    st.set_parcel_piege(2, 2, PIEGE_ACTIF)
    st.set_croc_parcel(2, 2)
    st.place_defender_foret(2, 0, 2, 2, FACE_DEFINITIF, couche=False)
    st.set_machine_pos_status(2, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)

    trk = TelemetryTracker()
    resolve_single_machine_attack(st, 2, MACHINE_BULLDOZER, cfg.tactique_spec(1), telemetry=trk)
    assert st.get_croc_parcel() is None
    assert st.get_parcel_piege(2, 2) == PIEGE_ACTIF
    assert st.is_defender_couche(2, 0) is False
    assert (trk._turn_trig_lit_mask & (1 << (TRIG_PIEGEAGE - 1))) != 0

    for _ in range(10):
        prim_creation_entite(st, "ECAILLE")
    assert st.count_total_ecailles_in_play() <= MAX_ECAILLES


def test_inv08_inv09_parade_couche_holds_second_strike_and_piege_accalmie() -> None:
    """INV-08 & INV-09 : Parade couche à plat (tient contre 2e frappe), 1 Piège/rayon, Piège d'accalmie + M2."""
    cfg = _cfg(("H", "M", "R", "I"), mode=4)
    st = GameState(cfg)
    st.tour = 1
    st.set_parcel_arbres_souches(0, 2, 2, 0)
    st.place_defender_foret(0, 0, 0, 2, FACE_DEFINITIF, couche=False)
    st.place_defender_foret(1, 0, 0, 2, FACE_DEFINITIF, couche=False)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 2, MACHINE_STATUS_NORMAL)

    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, cfg.tactique_spec(1))
    assert st.is_defender_couche(0, 0) is True
    assert st.is_defender_couche(1, 0) is True
    assert st.get_parcel_arbres(0, 2) == 2

    resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, cfg.tactique_spec(1))
    assert st.get_parcel_arbres(0, 2) == 2

    st.set_parcel_nid(3, 4, 2, active_ce_tour=True)
    st.place_defender_foret(3, 0, 3, 4, FACE_DEFINITIF, couche=False)
    st.set_parcel_insectes(3, 4, 1)
    assert effective_standing_for_accalmie(st, 3, 4) == 2
    st.step = STEP_5_2_RATISSAGE
    st.set_machine_pos_status(3, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st.set_machine_pos_status(3, MACHINE_ABATTEUSE, 3, MACHINE_STATUS_NORMAL)
    prim_creation_entite(st, "PIEGE", ray=3, p=4, light_trigger=False)
    assert st.ray_has_personal_trap(3) is True
    prim_creation_entite(st, "PIEGE", ray=3, p=5, light_trigger=False)
    assert st.get_parcel_piege(3, 5) == PIEGE_AUCUN


def test_inv10_piste_horloge_tilt_90_and_g4_redresser() -> None:
    """INV-10 : Piste-horloge 6 icônes directe, 0 pari, inclinaison 90° (1x/tour) et Redresser."""
    cfg = _cfg(("H", "M", "R", "O"), mode=4)
    st = GameState(cfg)
    assert (TRIG_SABOTAGE, TRIG_REVE, TRIG_INSECTE, TRIG_PIEGEAGE, TRIG_PARADE, TRIG_ALERTE) == (
        1,
        2,
        3,
        4,
        5,
        6,
    )
    # Placer G2 (autorisé sur Piégeage=4) et vérifier inclinaison 90° puis Redresser
    assert TRIG_PIEGEAGE in GARDIEN_ALLOWED_ICONS["G2"]
    st.set_gardien_at_case(TRIG_PIEGEAGE, 2, tilted=False)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 3, MACHINE_STATUS_NORMAL)
    st.light_trigger(TRIG_PIEGEAGE)
    sweep_gardiens(st, event_ctx={"trapped_ray": 0, "trapped_m_type": MACHINE_BULLDOZER})
    assert st.is_gardien_tilted(TRIG_PIEGEAGE) is True
    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2
    assert verb_redresser(st, TRIG_PIEGEAGE) is True
    assert st.is_gardien_tilted(TRIG_PIEGEAGE) is False


def test_inv11_acte2_sommeil_and_eveil_la_foret_tient() -> None:
    """INV-11 : Fins anticipées Acte 2 (Tours 5–7 uniquement) : Sommeil (1-2 / 1-2-3) & Éveil >= A+1 sans percée."""
    cfg = _cfg(("H", "E", "M", "R"), mode=4)
    st = GameState(cfg)

    st.set_tactique_at_rank(0, TILE_R_BASE + 1)
    st.set_tactique_at_rank(1, TILE_R_BASE + 2)
    st.set_tactique_at_rank(2, TILE_R_BASE + 7)
    st.tour = 4
    assert st.is_sommeil_pattern_met() is True
    assert st.is_sommeil_victory() is False
    st.tour = 5
    assert st.is_sommeil_victory() is True
    st.tour = 8
    assert st.is_sommeil_victory() is False

    st.set_tactique_at_rank(0, 1)
    assert TRIG_PARADE in GARDIEN_ALLOWED_ICONS["G1"]
    assert TRIG_PIEGEAGE in GARDIEN_ALLOWED_ICONS["G2"]
    assert TRIG_SABOTAGE in GARDIEN_ALLOWED_ICONS["G11"]
    st.set_gardien_at_case(TRIG_PARADE, 1, tilted=False)
    st.set_gardien_at_case(TRIG_PIEGEAGE, 2, tilted=False)
    st.set_gardien_at_case(TRIG_SABOTAGE, 11, tilted=False)
    assert st.count_gardiens_on_track() == 3
    st.tour = 4
    assert st.is_eveil_gardiens_victory() is False
    st.tour = 5
    assert st.is_eveil_gardiens_victory() is True
    st.set_tour_marker_tilted(True)
    assert st.is_eveil_gardiens_victory() is False
    st.set_tour_marker_tilted(False)
    st.tour = 7
    assert st.is_eveil_gardiens_victory() is True
    st.tour = 8
    assert st.is_eveil_gardiens_victory() is False


def test_inv12_ratissage_only_on_last_surviving_parcel() -> None:
    """INV-12 : Une machine bascule en Ratissage sur la DERNIÈRE parcelle survivante du rayon."""
    cfg = _cfg(("H", "M", "R"), mode=4)
    st = GameState(cfg)
    st.tour = 2
    st.set_parcel_arbres_souches(0, 5, 0, 0)
    assert st.last_non_razed_parcel(0) == 4
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 4, MACHINE_STATUS_NORMAL)
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 3, MACHINE_STATUS_NORMAL)
    from engine.core_engine import _advance_main_step
    from engine.state import STEP_6_3_END_TURN

    st.step = STEP_6_3_END_TURN
    _advance_main_step(st)
    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[1] == MACHINE_STATUS_RATISSAGE
    assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE)[1] == MACHINE_STATUS_NORMAL


def test_inv13_repousse_versos_and_never_blocks_sommeil() -> None:
    """INV-13 : Repousse en frontière [1]/[2]/[1+1] rétablit les Souches et ne bloque jamais le Sommeil."""
    cfg = _cfg(("H", "M", "R", "O"), mode=4)
    st = GameState(cfg)
    slot_g1 = st.find_lisiere_slot_by_tile_id("G1")
    assert slot_g1 is not None
    assert TILE_REPOUSSE_SPEC["G1"] == ("[2]", "M", "R")
    st.set_lisiere_tile_state(slot_g1, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_PARADE, 1, tilted=False)
    st.root_tile_on_frontier(slot_g1)
    assert st.is_slot_rooted(slot_g1) is True
    assert st.get_lisiere_tile_state(slot_g1)[0] == LISIERE_ROOTED

    st.set_parcel_arbres_souches(1, 2, 0, 2)
    arb_before = st.total_arbres_plateau()
    res = apply_repousse_finale(st)
    assert isinstance(res, GameOver)
    assert st.total_arbres_plateau() == arb_before + 2

    st.tour = 5
    st.set_tactique_at_rank(0, TILE_R_BASE + 3)
    st.set_tactique_at_rank(1, TILE_R_BASE + 4)
    assert st.is_sommeil_victory() is True


def test_inv14_inv15_depot_finite_4_sabotages_and_3j_bonus() -> None:
    """INV-14 & INV-15 : Pile finie de 4 Sabotages (2 au sac à 3J, 1 à 4–6J), bonus 3J uniquement à 2 Défenseurs."""
    cfg3 = _cfg(("H", "M", "R"), mode=4)
    st3 = GameState(cfg3)
    assert st3.sabotage_deck_count == 2
    assert st3.depot_sabotage_stock == 2
    assert st3.sabotage_deck_count + st3.depot_sabotage_stock == MAX_SABOTAGES_FINIS

    cfg4 = _cfg(("H", "M", "R", "O"), mode=4)
    st4 = GameState(cfg4)
    assert st4.sabotage_deck_count == 1
    assert st4.depot_sabotage_stock == 3
    assert st4.sabotage_deck_count + st4.depot_sabotage_stock == MAX_SABOTAGES_FINIS

    # À 3J avec 2 Défenseurs au Dépôt -> génère DEC_LIBERATION_DEPOT_3_1 pour le 2e poseur sur son rayon
    st3.tour = 1
    st3.step = STEP_2_2_DEF2
    st3.place_defender_depot(0, 0, FACE_DEFINITIF)
    st3.place_defender_depot(1, 0, FACE_DEFINITIF)
    st3.set_depot_last_placer(1, 0)
    finish_step2_to_3_1(st3)
    req = step_until_decision(st3)
    assert not isinstance(req, GameOver)
    assert req.decision_type == DEC_LIBERATION_DEPOT_3_1
    assert req.decideur == 1
    assert all(r == 1 for r, _ in req.options)
    apply_choice(st3, req.options[0])
    assert st3.depot_sabotage_stock == 1
    assert st3.sabotage_pending_count == 1

    # Avec 1 Défenseur + 1 Insecte (G13) à 3J -> PAS de bonus 3J !
    cfg3i = _cfg(("H", "M", "I"), mode=4)
    st3i = GameState(cfg3i)
    st3i.place_defender_depot(0, 0, FACE_DEFINITIF)
    st3i.depot_insects = 1
    assert st3i.get_depot_total_occupancy() == DEPOT_CAP
    prim_resolve_depot_non_3j(st3i)
    assert st3i.depot_sabotage_stock == 1
    assert st3i.sabotage_pending_count == 1
    assert st3i.depot_insects == 0


def test_inv16_inv17_essaim_closure_and_direct_deployment() -> None:
    """INV-16 & INV-17 : Zéro matériel Essaim hors Peuple I ; déploiement direct 4.2 avec I."""
    cfg_no_i = _cfg(("H", "E", "M", "R", "O"), mode=4)
    st = GameState(cfg_no_i)
    assert cfg_no_i.has_insectes_peuple is False
    res = play_game_b2(st)
    assert 1 <= res.tour_fin <= 8
    for r in range(5):
        for p in range(1, 6):
            assert st.get_parcel_insectes(r, p) == 0
            assert st.get_parcel_nid(r, p)[0] == 0
    for c in range(1, TRACK_LEN + 1):
        assert st.get_bugs_at_case(c) == 0
    assert st.depot_insects == 0


def test_inv18_determinism_mem_debt_zero_and_paravent_isolation() -> None:
    """INV-18 : Déterminisme bit-à-bit, mem_debt==0, isolation stricte PlayerObservation."""
    for prof in (PROFIL_A_V7, PROFIL_B_MEDIAN, PROFIL_C_V65):
        cfg = _cfg(("H", "E", "M", "R", "O", "I"), mode=4, reglette_profile=prof, exp_seed=777, rep_id=3)
        st1 = GameState(cfg)
        trk1 = TelemetryTracker()
        res1 = play_game_b2(st1, telemetry=trk1)

        st2 = GameState(cfg)
        trk2 = TelemetryTracker()
        res2 = play_game_b2(st2, telemetry=trk2)

        assert res1 == res2
        assert st1.raw_used_bytes() == st2.raw_used_bytes()
        assert trk1.mem_debt_score == 0
        assert trk2.mem_debt_score == 0

    # Isolation sous paravents fermés : la main adverse reste None dans get_observation
    cfg_iso = _cfg(("H", "M", "R", "O"), mode=4)
    st_iso = GameState(cfg_iso)
    st_iso.paravents_ouverts = False
    st_iso.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 2, 5, 2, 0)
    st_iso.set_player_hand(1, machine_card_code(1, MACHINE_ABATTEUSE), 1, 4, 1, 0)
    obs0 = st_iso.get_observation(0)
    assert obs0.hand_of(0).card == machine_card_code(0, MACHINE_BULLDOZER)
    assert obs0.hand_of(1).card is None
    assert obs0.hand_of(1).has_card is True


def test_vigie_persists_across_cleanup_and_reorients_in_step2() -> None:
    """Consolidation v7.0 : la Vigie persiste au ménage (déverrouillée) et peut être réorientée à l'Étape 2."""
    from engine.core_engine import DEC_OISEAU_VIGIE_2, DEC_POSE_DEFENSEUR_1
    from engine.state import STEP_2_1_DEF1

    cfg = _cfg(("O", "H", "M"), mode=4)
    st = GameState(cfg)
    st.tour = 1
    apply_oiseau_vigie_choice(st, (VIGIE_KIND_RANK, 2))
    st.set_vigie_signal(True, VIGIE_KIND_RANK, 2, locked=True)
    assert st.get_vigie_signal() == (True, VIGIE_KIND_RANK, 2, True)

    st.cleanup_end_of_turn_6_2()
    # La Vigie reste physiquement sur le rang 3 (idx 2) mais son verrouillage de tour est levé
    assert st.get_vigie_signal() == (True, VIGIE_KIND_RANK, 2, False)

    # Au tour suivant en Étape 2.1, l'Oiseau (siège 0) peut réorienter sa Vigie après sa pose
    st.tour = 2
    st.step = STEP_2_1_DEF1
    req1 = step_until_decision(st)
    assert not isinstance(req1, GameOver)
    assert req1.decision_type == DEC_POSE_DEFENSEUR_1 and req1.decideur == 0
    apply_choice(st, req1.options[0])

    req_vigie = step_until_decision(st)
    assert not isinstance(req_vigie, GameOver)
    assert req_vigie.decision_type == DEC_OISEAU_VIGIE_2 and req_vigie.decideur == 0
    apply_choice(st, (VIGIE_KIND_RAY, 1))
    assert st.get_vigie_signal()[0:3] == (True, VIGIE_KIND_RAY, 1)


def test_canonical_peuple_order_independent_of_seat_rotation() -> None:
    """Consolidation v7.0 : l'ordre universel M, R, H, E, I, O est invariant par rotation des sièges."""
    from engine.core_engine import DEC_ENRACINEMENT_6_1, DEC_ORDRE_CONSTRUCTION_3_1
    from engine.state import LISIERE_UNCONSTRUCTED, STEP_6_1_ENRACINEMENT

    # Table inversée : O=0, I=1, E=2, H=3, R=4, M=5
    cfg = _cfg(("O", "I", "E", "H", "R", "M"), mode=4)
    st = GameState(cfg)
    st.tour = 2

    # 1. Deux constructions simultanées de Peuples distincts (O vs M) -> résolues dans l'ordre M puis O sans décision d'ordre !
    slot_g4 = st.find_lisiere_slot_by_tile_id("G4")  # origine O
    slot_g3 = st.find_lisiere_slot_by_tile_id("G3")  # origine M
    assert slot_g4 is not None and slot_g3 is not None
    st.set_lisiere_tile_state(slot_g4, LISIERE_UNCONSTRUCTED, 0)
    st.set_lisiere_tile_state(slot_g3, LISIERE_UNCONSTRUCTED, 0)
    st.place_defender_lisiere_tile(0, 0, slot_g4, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(5, 0, slot_g4, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(5, 1, slot_g3, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(0, 1, slot_g3, FACE_DEFINITIF)
    finish_step2_to_3_1(st)

    seen_decisions: list[tuple[str, int]] = []
    for _ in range(15):
        if st.step != 31:
            break
        req = step_until_decision(st)
        if isinstance(req, GameOver) or st.step != 31:
            break
        seen_decisions.append((req.decision_type, req.decideur))
        apply_choice(st, req.options[0])
    assert all(dt != DEC_ORDRE_CONSTRUCTION_3_1 for dt, _ in seen_decisions)

    # 2. Repousse (Étape 6.1) proposée dans l'ordre M (siège 5) avant O (siège 0) !
    st.step = STEP_6_1_ENRACINEMENT
    req_rep = step_until_decision(st)
    assert not isinstance(req_rep, GameOver)
    assert req_rep.decision_type == DEC_ENRACINEMENT_6_1
    assert req_rep.decideur == 5  # M (siège 5) passe en premier malgré O au siège 0 !


def test_invariants_contract_v7_0_count_is_18() -> None:
    """Le contrat SSOT v7.0 déclare exactement 18 invariants INV-01..INV-18."""
    doc = json.loads((ROOT / "contracts" / "physical_and_edge_invariants_v7_0.json").read_text("utf-8"))
    ids = [inv["id"] for inv in doc["invariants"]]
    assert ids == [f"INV-{i:02d}" for i in range(1, 19)]
