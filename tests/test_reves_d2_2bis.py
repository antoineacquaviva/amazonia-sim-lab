"""Tests unitaires moteur pour le banc d'essai des Rêves : Dossier 2 et Dossier 2bis-A / 2bis-B."""

from __future__ import annotations

import pytest

from bots import make_agent
from engine import (
    ALL_197_CIRCLES,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    list_legal_wave_actions,
    machine_piece,
    play_game,
    query_concertation_decision,
    reconstruct_open_state,
    resolve_wave_simultaneous,
    run_step4b_assaut,
    run_step5b_end_of_turn_constructions,
)
from engine.core import (
    _advance_stepper,
    _apply_stepper_choice_raw,
    _build_obs_after_own_act1,
    _is_reve_4a2_ready,
)


def _engage(st: GameState, seat: int, mtype: str, col: int) -> None:
    mach = st.machine_of(seat, mtype)
    st.bag.remove(machine_piece(mach.peuple, mtype))
    mach.track_col = col


def test_options_defaut_et_validations_dependances() -> None:
    cfg = GameConfig(peuples=("M", "R", "O"))
    assert not cfg.gardiens_vague1
    assert not cfg.tambour_appel
    assert not cfg.cheffe_chantier_entame
    assert not cfg.cheffe_chantier_allie
    assert not cfg.oubli_chaine
    assert not cfg.oubli_empilement

    with pytest.raises(ValueError, match="cheffe_chantier_allie"):
        GameConfig(peuples=("M", "H", "O"), cheffe_chantier_allie=True)
    with pytest.raises(ValueError, match="mutuellement exclusifs"):
        GameConfig(peuples=("M", "H", "O"), tambour_appel=True, oubli_chaine=True)
    with pytest.raises(ValueError, match="oubli_empilement"):
        GameConfig(peuples=("M", "H", "O"), oubli_empilement=True)

    # Normalisation booléenne via object.__setattr__
    cfg_norm = GameConfig(
        peuples=("M", "H", "O"),
        gardiens_vague1=1,  # type: ignore[arg-type]
        oubli_chaine=1,  # type: ignore[arg-type]
        oubli_empilement=0,  # type: ignore[arg-type]
    )
    assert cfg_norm.gardiens_vague1 is True
    assert cfg_norm.oubli_chaine is True
    assert cfg_norm.oubli_empilement is False


def test_gardiens_vague1_ouvre_hors_frontiere_et_exclut_reflexes_et_tapir() -> None:
    # Cercle (M, O, H, E) : #04 (M-O) volontaire hors frontière H(2)/E(3)
    cfg_off = GameConfig(peuples=("M", "O", "H", "E"), gardiens_vague1=False)
    st_off = GameState(cfg_off)
    st_off.tiles["#04"].status = STATUS_ACTIF
    assert ("TUILE", "#04", False) not in list_legal_wave_actions(st_off, 2, wave=1)

    cfg_on = GameConfig(peuples=("M", "O", "H", "E"), gardiens_vague1=True)
    st_on = GameState(cfg_on)
    st_on.tiles["#04"].status = STATUS_ACTIF
    for seat in range(4):
        w1 = list_legal_wave_actions(st_on, seat, wave=1)
        assert ("TUILE", "#04", False) in w1
    # Plein : plus accessible
    st_on.tiles["#04"].occupants = [0, 1]
    st_on.hands[0] -= 1
    st_on.hands[1] -= 1
    assert ("TUILE", "#04", False) not in list_legal_wave_actions(st_on, 2, wave=1)
    # #07 Le Tapir (M-H) : 0 place sous tapir_clairiere=True
    st_tap = GameState(GameConfig(peuples=("M", "H", "O", "E"), gardiens_vague1=True))
    st_tap.tiles["#07"].status = STATUS_ACTIF
    assert not any(
        ("TUILE", "#07", False) in list_legal_wave_actions(st_tap, s, wave=1) for s in range(4)
    )
    # Gardien réflexe #01 (M-R) : jamais accessible
    st_on2 = GameState(GameConfig(peuples=("M", "R", "O", "H"), gardiens_vague1=True))
    st_on2.tiles["#01"].status = STATUS_ACTIF
    assert ("TUILE", "#01", False) not in list_legal_wave_actions(st_on2, 3, wave=1)


def test_tambour_appel_releve_v2_collision_ara_et_mini_tuile() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "E"), tambour_appel=True)
    st = GameState(cfg)
    reve = "#21"  # Gouverneur=H (1), Voisin=M (0)
    st.tiles[reve].status = STATUS_ACTIF
    st.tiles[reve].reve_col = 4

    # 1) Humains posent avec Tambour : conserve 1 place libre pour un 2e vrai Défenseur
    resolve_wave_simultaneous(st, {1: ("TUILE", reve, True)}, wave=1)
    ts = st.tiles[reve]
    assert ts.occupants == [1] and ts.tambour is True and not st.tambour_en_reserve
    assert st.tile_free_places(reve) == 1
    assert ("TUILE", reve, False) in list_legal_wave_actions(st, 0, wave=2)
    assert ("TUILE", reve, True) not in list_legal_wave_actions(st, 1, wave=2)

    # 2) Collision simultanée en Vague 2 : Mammifères (voisin=0) battent Oiseaux (2) et Entités (3)
    resolve_wave_simultaneous(
        st,
        {0: ("TUILE", reve, False), 2: ("TUILE", reve, False)},
        wave=2,
    )
    assert ts.occupants == [1, 0]
    assert ts.tambour is False and st.tambour_en_reserve is True
    assert st.rayons[2].parcel(st.rayons[2].abatteuse.pos).defenseurs == [2]
    assert audit_invariants(st) == []

    # 3) Relève via Mini-Tuile additionnelle du Tapir en Vague 1 (tapir_clairiere=False)
    cfg_t = GameConfig(
        peuples=("M", "H", "O"),
        clairiere=False,
        tapir_clairiere=False,
        termitiere_clairiere=False,
        tambour_appel=True,
    )
    st_t = GameState(cfg_t)
    st_t.tiles["#21"].status = STATUS_ACTIF
    st_t.tiles["#21"].reve_col = 5
    st_t.tiles["#07"].status = STATUS_ACTIF
    st_t.tiles["#07"].lent_mini_to_seat = 1
    st_t.tiles["#07"].lent_mini_in_hand = True
    obs_after, legal_extra = _build_obs_after_own_act1(
        st_t.make_observation(1), ("TUILE", "#21", True), list_legal_wave_actions(st_t, 1, wave=1)
    )
    assert obs_after.tile("#21").free_places == 1
    assert ("TUILE", "#21", False) in legal_extra
    resolve_wave_simultaneous(
        st_t,
        {1: ("TUILE", "#21", True)},
        wave=1,
        extra_mini_submission=("#07", 1, ("TUILE", "#21", False)),
    )
    assert st_t.tiles["#21"].occupants == [1, 1]
    assert st_t.tiles["#21"].tambour is False and st_t.tambour_en_reserve is True
    assert st_t.tiles["#07"].lent_mini_loc == ("TUILE", "#21")
    assert audit_invariants(st_t) == []

    # 4) Relève via #11 L'Ara rouge (ARA_REVE), arrêt avant 4.B pour inspecter l'état
    st_a = GameState(cfg)
    st_a.tiles[reve].status = STATUS_ACTIF
    st_a.tiles[reve].reve_col = 4
    st_a.tiles[reve].occupants = [1]
    st_a.tiles[reve].tambour = True
    st_a.hands[1] -= 1
    st_a.tambour_en_reserve = False
    st_a.tiles["#11"].status = STATUS_ACTIF
    st_a.tiles["#11"].occupants = [2]
    st_a.hands[2] -= 1
    st_a.etape = "4A_ENGAGEMENT"
    dec = _advance_stepper(st_a, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert dec is not None and dec.context == "STEP4A3_ARA"
    assert ("ARA_REVE", reve) in dec.choices
    _apply_stepper_choice_raw(st_a, dec, ("ARA_REVE", reve))
    assert st_a.tiles[reve].occupants == [1, 2]
    assert st_a.tiles[reve].tambour is False and st_a.tambour_en_reserve is True
    assert audit_invariants(st_a) == []


def test_tambour_appel_construction_assaut_guerriere_et_activiste() -> None:
    cfg = GameConfig(peuples=("M", "H", "R", "E"), tambour_appel=True)

    # 1) Construction fin de tour inchangée avec 1 Défenseur + Tambour
    st_c = GameState(cfg)
    resolve_wave_simultaneous(st_c, {1: ("TUILE", "#21", True)}, wave=2)
    run_step5b_end_of_turn_constructions(st_c, make_agent("B0_UNIFORME", bot_seed=1))
    assert st_c.tiles["#21"].status == STATUS_ACTIF and st_c.tiles["#21"].reve_col == 6
    assert st_c.hands[1] == 2 and st_c.tambour_en_reserve is True

    # 2) Assaut : 1 Défenseur + Tambour glisse de 2 mais n'Oublie PAS
    st_1 = GameState(cfg)
    st_1.tiles["#26"].status = STATUS_ACTIF
    st_1.tiles["#26"].reve_col = 4
    st_1.tiles["#26"].occupants = [1]
    st_1.tiles["#26"].tambour = True
    st_1.hands[1] -= 1
    st_1.tambour_en_reserve = False
    _engage(st_1, 0, MACHINE_ABATTEUSE, 5)
    run_step4b_assaut(st_1)
    assert st_1.tiles["#26"].reve_col == 2
    assert st_1.metrics.m_fate_etouffe_reve == 0
    assert len(st_1.rayons[0].jetons_percee) == 1
    assert st_1.tambour_en_reserve is True and st_1.hands[1] == 2

    # 3) Assaut : 2 vrais Défenseurs (dont Entités) Oublient + anneau + recul #26 + glissent de 2
    st_2 = GameState(cfg)
    st_2.tiles["#26"].status = STATUS_ACTIF
    st_2.tiles["#26"].reve_col = 4
    st_2.tiles["#26"].occupants = [1, 3]
    st_2.hands[1] -= 1
    st_2.hands[3] -= 1
    st_2.rayons[0].abatteuse.pos = 3
    _engage(st_2, 0, MACHINE_ABATTEUSE, 5)
    res_ann_before = st_2.reserve_anneaux
    run_step4b_assaut(st_2)
    assert st_2.tiles["#26"].reve_col == 2
    assert st_2.metrics.m_fate_etouffe_reve == 1
    assert st_2.rayons[0].abatteuse.anneaux == 1
    assert st_2.reserve_anneaux == res_ann_before - 1
    assert st_2.rayons[0].abatteuse.pos == 2
    assert st_2.metrics.tile_activations.get("#26", 0) == 1

    # 4) #21 La Guerrière : seul len(occupants) compte (pas le Tambour)
    st_21 = GameState(cfg)
    st_21.tiles["#21"].status = STATUS_ACTIF
    st_21.tiles["#21"].reve_col = 6  # après case 5
    st_21.tiles["#21"].occupants = [1]
    st_21.tiles["#21"].tambour = True
    st_21.hands[1] -= 1
    st_21.tambour_en_reserve = False
    # Case 5 claire : Sur place, avance=0, mod=+1 ; parcelle 2 chiffre=1 -> seuil=2
    # Sans bonus Tambour : défense=0 < 2 -> Percée ; si Tambour comptait : défense=1 (still < 2), donc mettre 1 pion en forêt
    st_21.rayons[0].parcel(2).defenseurs.append(0)
    st_21.hands[0] -= 1
    _engage(st_21, 0, MACHINE_ABATTEUSE, 5)
    run_step4b_assaut(st_21)
    # Avec bonus Guerrière=1 (seul len(occupants)) : defense = 1 + 1 = 2 == seuil -> PARADE !
    assert st_21.metrics.m_fate_parade == 1
    # Vérifier le cas contraire : 0 vrai Défenseur + Tambour (état théorique) ne donne pas de bonus
    st_21b = GameState(cfg)
    st_21b.tiles["#21"].status = STATUS_ACTIF
    st_21b.tiles["#21"].reve_col = 6
    st_21b.tiles["#21"].tambour = True
    st_21b.tambour_en_reserve = False
    st_21b.rayons[0].parcel(2).defenseurs.append(0)
    st_21b.hands[0] -= 1
    _engage(st_21b, 0, MACHINE_ABATTEUSE, 5)
    run_step4b_assaut(st_21b)
    assert len(st_21b.rayons[0].jetons_percee) == 1

    # 5) #22 L'Activiste exige len(occupants) >= 1
    st_22 = GameState(cfg)
    st_22.tiles["#22"].status = STATUS_ACTIF
    st_22.tiles["#22"].reve_col = 4
    st_22.tiles["#22"].tambour = True
    st_22.tambour_en_reserve = False
    assert not _is_reve_4a2_ready(st_22, "#22")
    st_22.tiles["#22"].occupants = [1]
    assert _is_reve_4a2_ready(st_22, "#22")


def test_cheffe_chantier_entame_et_allie() -> None:
    # 0 chantier entamé -> aucun effet
    st0_base = GameState(GameConfig(peuples=("M", "H", "O"), cheffe_chantier_entame=True))
    st0_base.tiles["#23"].status = STATUS_ACTIF
    st0_base.tiles["#23"].reve_col = 4
    st0_base.tiles["#23"].occupants = [1, 2]
    st0_base.hands[1] -= 1
    st0_base.hands[2] -= 1
    st0 = st0_base.clone()
    assert not _is_reve_4a2_ready(st0, "#23")
    st0.etape = "4A_ENGAGEMENT"
    assert query_concertation_decision(st0) is None

    # 1 chantier entamé -> construction automatique à 0 pause BGA
    st1 = st0_base.clone()
    st1.tiles["#03"].occupants = [1]
    st1.hands[1] -= 1
    assert _is_reve_4a2_ready(st1, "#23")
    st1.etape = "4A_ENGAGEMENT"
    assert query_concertation_decision(st1) is None
    assert st1.tiles["#03"].status == STATUS_ACTIF
    assert st1.metrics.bga_pauses == 0
    assert st1.hands[1] == 2
    assert audit_invariants(st1) == []

    # 2 chantiers entamés -> STEP4A2_CHEFFE avec exactement ces 2 cibles
    st2 = st0_base.clone()
    st2.tiles["#03"].occupants = [1]
    st2.hands[1] -= 1
    st2.tiles["#04"].occupants = [0]
    st2.hands[0] -= 1
    st2.etape = "4A_ENGAGEMENT"
    st2.concertation_cursor = None
    dec = _advance_stepper(st2, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert dec is not None and dec.context == "STEP4A2_CHEFFE"
    assert dec.choices == (("BATIR", "#03"), ("BATIR", "#04"))

    # Témoin cheffe_chantier_allie : exclut #03 (Humains seuls) et construit #04 auto (0 pause)
    st_allie = GameState(
        GameConfig(
            peuples=("M", "H", "O"),
            cheffe_chantier_entame=True,
            cheffe_chantier_allie=True,
        )
    )
    st_allie.tiles["#23"].status = STATUS_ACTIF
    st_allie.tiles["#23"].reve_col = 4
    st_allie.tiles["#23"].occupants = [1, 2]
    st_allie.hands[1] -= 1
    st_allie.hands[2] -= 1
    st_allie.tiles["#03"].occupants = [1]
    st_allie.hands[1] -= 1
    assert not _is_reve_4a2_ready(st_allie, "#23")
    st_allie.tiles["#04"].occupants = [0]
    st_allie.hands[0] -= 1
    assert _is_reve_4a2_ready(st_allie, "#23")
    st_allie.etape = "4A_ENGAGEMENT"
    assert query_concertation_decision(st_allie) is None
    assert st_allie.tiles["#03"].status == STATUS_A_CONSTRUIRE
    assert st_allie.tiles["#04"].status == STATUS_ACTIF
    assert audit_invariants(st_allie) == []


def test_oubli_chaine_2bis_a_poses_collisions_et_tambour() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "E"), oubli_chaine=True, oubli_empilement=False)
    st = GameState(cfg)
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 3  # Gouverneur=H (1), Voisin=M (0)
    assert st.tile_free_places("#21") == 0

    w1_h = list_legal_wave_actions(st, 1, wave=1)
    assert not any(a[0] == "TUILE" and a[1] == "#21" for a in w1_h)
    assert ("PISTE", 3, False) in w1_h
    assert ("PISTE", 3, True) in w1_h
    assert ("PISTE", 1, False) in w1_h
    assert ("PISTE", 1, True) not in w1_h  # pas de Rêve en case 1

    # Chantier de Rêve #23 en V2 garde 2 places et la relève du Tambour tant qu'il est en réserve
    assert ("TUILE", "#23", True) in list_legal_wave_actions(st, 1, wave=2)

    # Collision sur case 3 (Rêve #21 : H > M > O) et sur case 1 (sans Rêve : M < O < H < E)
    resolve_wave_simultaneous(
        st,
        {
            0: ("PISTE", 3, False),
            1: ("PISTE", 3, True),
            2: ("PISTE", 1, False),
            3: ("PISTE", 1, False),
        },
        wave=1,
    )
    assert st.piste_defenseurs[2] == [1]
    assert st.tiles["#21"].tambour is True and not st.tambour_en_reserve
    assert st.piste_defenseurs[0] == [2]  # OISEAUX < ENTITES dans UNIVERSAL_RANK
    assert st.rayons[0].parcel(st.rayons[0].abatteuse.pos).defenseurs == [0]
    assert st.rayons[3].parcel(st.rayons[3].abatteuse.pos).defenseurs == [3]
    assert st.metrics.wave_tile_collisions[0] == 2
    assert st.metrics.wave_evicted_pawns[0] == 2
    assert audit_invariants(st) == []

    # Case 3 déjà occupée : plus légale en V2 sous 2bis-A ; Tambour déjà posé donc indisponible sur #23
    w2_h = list_legal_wave_actions(st, 1, wave=2)
    assert ("PISTE", 3, False) not in list_legal_wave_actions(st, 0, wave=2)
    assert ("TUILE", "#23", False) in w2_h
    assert ("TUILE", "#23", True) not in w2_h


def test_oubli_chaine_2bis_b_empilement_et_seuil_tout_ou_rien() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "E"), oubli_chaine=True, oubli_empilement=True)
    st = GameState(cfg)
    st.tiles["#26"].status = STATUS_ACTIF
    st.tiles["#26"].reve_col = 2
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 3

    # Chaîne 1..3 avec 1 pion sur col 1, 1 pion (E) + Tambour sur col 2, 2 pions (M, O) sur col 3
    resolve_wave_simultaneous(
        st,
        {
            0: ("PISTE", 3, False),
            1: ("PISTE", 2, True),
            2: ("PISTE", 3, False),
            3: ("PISTE", 2, False),
        },
        wave=1,
    )
    assert st.piste_defenseurs[1] == [1, 3]  # ordre canonique : H(1) avant E(3)
    assert st.piste_defenseurs[2] == [0, 2]
    assert st.tiles["#26"].tambour is True
    assert st.metrics.wave_tile_collisions[0] == 0

    # Retirer 1 pion de col 2 pour tester un échec de seuil tout-ou-rien sur col 2 sans briser la chaîne vers col 3 !
    st.piste_defenseurs[1] = [3]
    st.hands[1] += 1
    st.piste_defenseurs[0] = [1]
    st.hands[1] -= 1
    # 2 machines sur col 2 (1 seul Défenseur + Tambour qui ne compte pas) -> 0 oubli sur col 2
    _engage(st, 0, MACHINE_ABATTEUSE, 2)
    _engage(st, 2, MACHINE_ABATTEUSE, 2)
    # 2 machines sur col 3 (2 Défenseurs) -> Oubli des 2 sur col 3 !
    _engage(st, 0, MACHINE_BULLDOZER, 3)
    _engage(st, 2, MACHINE_BULLDOZER, 3)
    # Tambour sur un chantier #23 en attente de construction : doit être PRÉSERVÉ au Reflux !
    st.tiles["#23"].occupants = [1]
    st.hands[1] -= 1

    # Retester avec un Tambour actif sur #26
    assert st.tiles["#26"].tambour is True
    run_step4b_assaut(st)
    # col 2 : échec tout-ou-rien -> les 2 machines ont percé/combattu (pas étouffées par Rêve)
    assert st.machine_of(0, MACHINE_ABATTEUSE).track_col == 0
    assert st.machine_of(2, MACHINE_ABATTEUSE).track_col == 0
    # col 3 : chaîne non brisée malgré échec col 2 -> les 2 machines Oubliées !
    assert st.metrics.m_fate_etouffe_reve == 2
    assert machine_piece("MAMMIFERES", MACHINE_BULLDOZER) in st.bag
    assert machine_piece("OISEAUX", MACHINE_BULLDOZER) in st.bag
    # Reflux : #26 avait Tambour sur col 2 -> glisse de 2 (case 2 -> 1 -> En Repousse !), #21 glisse de 1 (case 3 -> 2)
    assert st.tiles["#26"].status == STATUS_EN_REPOUSSE
    assert st.tiles["#21"].status == STATUS_ACTIF and st.tiles["#21"].reve_col == 2
    assert st.piste_defenseurs == [[], [], [], [], [], []]
    assert st.tambour_en_reserve is True
    assert audit_invariants(st) == []


def test_oubli_chaine_reflux_preserve_tambour_sur_chantier() -> None:
    cfg = GameConfig(peuples=("M", "H", "O"), oubli_chaine=True, oubli_empilement=False)
    st = GameState(cfg)
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 4
    st.piste_defenseurs[3] = [0]
    st.hands[0] -= 1
    # Tambour sur chantier #23 en Vague 2
    resolve_wave_simultaneous(st, {1: ("TUILE", "#23", True)}, wave=2)
    assert st.tiles["#23"].tambour is True and not st.tambour_en_reserve
    run_step4b_assaut(st)
    assert st.tiles["#21"].reve_col == 3
    assert st.tiles["#23"].tambour is True and not st.tambour_en_reserve
    run_step5b_end_of_turn_constructions(st, make_agent("B0_UNIFORME", bot_seed=1))
    assert st.tiles["#23"].status == STATUS_ACTIF and st.tambour_en_reserve is True
    assert audit_invariants(st) == []


def test_oubli_chaine_4a_siffleur_ara_ibijau_chamane_cheffe_activiste_guerriere() -> None:
    # Cercle 4J (M, H, E, O) : frontières (M,H)=#07/#21, (H,E)=#24/#29, (E,O)=#12/#28, (O,M)=#03/#04
    st = GameState(
        GameConfig(
            peuples=("M", "H", "E", "O"),
            oubli_chaine=True,
            oubli_empilement=False,
            cheffe_chantier_entame=True,
        )
    )
    # #28 Siffleur en case 3, activé par O(3) ; #24 Chamane en case 5 avec Tambour, activé par H(1)
    st.tiles["#28"].status = STATUS_ACTIF
    st.tiles["#28"].reve_col = 3
    st.tiles["#24"].status = STATUS_ACTIF
    st.tiles["#24"].reve_col = 5
    st.tiles["#24"].tambour = True
    st.tambour_en_reserve = False
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 6
    st.tiles["#12"].status = STATUS_ACTIF
    st.piste_defenseurs[2] = [3]
    st.hands[3] -= 1
    st.piste_defenseurs[4] = [1]
    st.hands[1] -= 1

    assert _is_reve_4a2_ready(st, "#24")

    # Siffleur : transférer depuis col 3 vers col 6 + tester reconstruction ouverte
    st.paravents_ouverts = True
    st.etape = "4A_ENGAGEMENT"
    st_rec = reconstruct_open_state(st.make_observation(2))
    assert st_rec.piste_defenseurs == st.piste_defenseurs

    dec = _advance_stepper(st, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert dec is not None and dec.context == "STEP4A2_SIFFLEUR"
    assert ("SIFFLEUR_PISTE_GARDIEN", 3, "#12") in dec.choices
    assert ("SIFFLEUR_PISTE_PISTE", 3, 6) in dec.choices
    assert any(c[0] == "SIFFLEUR_PISTE_FORET" for c in dec.choices)
    # Transférer vers col 6 -> puis #24 (auto glisse #21 de 6 -> 4, saute #24 en 5)
    _apply_stepper_choice_raw(st, dec, ("SIFFLEUR_PISTE_PISTE", 3, 6))
    nxt2 = _advance_stepper(st, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert st.piste_defenseurs[2] == [] and st.piste_defenseurs[5] == [3]
    assert nxt2 is None
    assert st.tiles["#21"].reve_col == 4
    assert audit_invariants(st) == []

    # #23 Cheffe sous oubli_chaine : activée dès 1 pion sur sa case sans chaîne 1..2 (table M, H, O, E)
    st_23 = GameState(
        GameConfig(
            peuples=("M", "H", "O", "E"),
            oubli_chaine=True,
            oubli_empilement=False,
            cheffe_chantier_entame=True,
        )
    )
    st_23.tiles["#23"].status = STATUS_ACTIF
    st_23.tiles["#23"].reve_col = 2
    st_23.piste_defenseurs[1] = [0]
    st_23.hands[0] -= 1
    st_23.tiles["#11"].occupants = [0]
    st_23.hands[0] -= 1
    assert _is_reve_4a2_ready(st_23, "#23")
    st_23.etape = "4A_ENGAGEMENT"
    assert _advance_stepper(st_23, stop_at_4a_sub="4A_DONE", auto_run_4b=False) is None
    assert st_23.tiles["#11"].status == STATUS_ACTIF
    assert audit_invariants(st_23) == []

    # #22 Activiste sous oubli_chaine : table avec R-H
    st_22 = GameState(
        GameConfig(
            peuples=("M", "R", "H", "O", "E", "I"),
            oubli_chaine=True,
            oubli_empilement=False,
            cheffe_chantier_entame=True,
        )
    )
    st_22.tiles["#22"].status = STATUS_ACTIF
    st_22.tiles["#22"].reve_col = 4
    assert not _is_reve_4a2_ready(st_22, "#22")
    st_22.piste_defenseurs[3] = [1]
    st_22.hands[1] -= 1
    assert _is_reve_4a2_ready(st_22, "#22")

    # #11 Ara rouge (ARA_PISTE) + #12 Ibijau (ne bouge pas piste_defenseurs)
    st_g = GameState(
        GameConfig(
            peuples=("M", "H", "O", "E"),
            oubli_chaine=True,
            oubli_empilement=False,
        )
    )
    st_g.tiles["#21"].status = STATUS_ACTIF
    st_g.tiles["#21"].reve_col = 4
    st_g.tiles["#11"].status = STATUS_ACTIF
    st_g.tiles["#11"].occupants = [2]
    st_g.hands[2] -= 1
    st_g.tiles["#12"].status = STATUS_ACTIF
    st_g.tiles["#12"].occupants = [1]
    st_g.hands[1] -= 1
    st_g.piste_defenseurs[3] = [0]
    st_g.hands[0] -= 1
    st_g.etape = "4A_ENGAGEMENT"
    d1 = _advance_stepper(st_g, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert d1 is not None and d1.context == "STEP4A3_ARA"
    assert ("ARA_PISTE", 1) in d1.choices
    assert ("ARA_PISTE", 4) not in d1.choices
    _apply_stepper_choice_raw(st_g, d1, ("ARA_PISTE", 1))
    d2 = _advance_stepper(st_g, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert st_g.piste_defenseurs[0] == [2]
    assert d2 is None  # Ibijau : un seul Rêve actif (#21) -> glisse 4 -> 3 sans bouger piste_defenseurs[3]
    assert st_g.tiles["#21"].reve_col == 3
    assert st_g.piste_defenseurs[3] == [0]
    assert audit_invariants(st_g) == []

    # #21 La Guerrière donne +1 fixe pendant tout l'Assaut dès qu'activée
    st_21 = GameState(
        GameConfig(
            peuples=("M", "H", "O", "E"),
            oubli_chaine=True,
            oubli_empilement=False,
        )
    )
    st_21.tiles["#21"].status = STATUS_ACTIF
    st_21.tiles["#21"].reve_col = 4
    st_21.piste_defenseurs[3] = [1]
    st_21.hands[1] -= 1
    # Machine en case 5 (Sur place, seuil 2), 1 Défenseur en forêt sur parcelle 2 -> +1 Guerrière = 2 -> PARADE
    st_21.rayons[0].parcel(2).defenseurs.append(0)
    st_21.hands[0] -= 1
    _engage(st_21, 0, MACHINE_ABATTEUSE, 5)
    run_step4b_assaut(st_21)
    assert st_21.metrics.m_fate_parade == 1
    assert st_21.metrics.tile_activations.get("#21", 0) == 1
    assert audit_invariants(st_21) == []


def test_oubli_chaine_entites_anneaux_multiples_et_recul_26() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "E"), oubli_chaine=True, oubli_empilement=True)
    st = GameState(cfg)
    st.tiles["#26"].status = STATUS_ACTIF
    st.tiles["#26"].reve_col = 2
    st.piste_defenseurs[0] = [0]
    st.piste_defenseurs[1] = [1, 3, 3]
    st.hands[0] -= 1
    st.hands[1] -= 1
    st.hands[3] -= 2
    st.rayons[0].abatteuse.pos = 3
    st.rayons[2].abatteuse.pos = 3
    _engage(st, 0, MACHINE_ABATTEUSE, 2)
    _engage(st, 2, MACHINE_ABATTEUSE, 2)
    ann_before = st.reserve_anneaux
    assert ann_before >= 2
    run_step4b_assaut(st)
    assert st.metrics.m_fate_etouffe_reve == 2
    assert st.rayons[0].abatteuse.anneaux == 1
    assert st.rayons[2].abatteuse.anneaux == 1
    assert st.reserve_anneaux == ann_before - 2
    assert st.rayons[0].abatteuse.pos == 2
    assert st.rayons[2].abatteuse.pos == 2
    assert audit_invariants(st) == []


def test_oubli_chaine_siffleur_retire_tambour_seulement_si_vide() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "E"), oubli_chaine=True, oubli_empilement=True)
    st = GameState(cfg)
    st.tiles["#28"].status = STATUS_ACTIF
    st.tiles["#28"].reve_col = 3
    st.tiles["#28"].tambour = True
    st.tambour_en_reserve = False
    st.piste_defenseurs[2] = [1, 2]
    st.hands[1] -= 1
    st.hands[2] -= 1
    st.etape = "4A_ENGAGEMENT"
    dec = _advance_stepper(st, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert dec is not None and dec.context == "STEP4A2_SIFFLEUR"
    _apply_stepper_choice_raw(st, dec, ("SIFFLEUR_PISTE_PISTE", 2, 1))
    # Il reste H(1) sur col 3 -> le Tambour RESTE sur #28
    assert st.piste_defenseurs[2] == [1]
    assert st.tiles["#28"].tambour is True and not st.tambour_en_reserve

    # Si le dernier pion quitte col 3 -> Tambour retourné en réserve
    st.etape = "4A_ENGAGEMENT"
    st.concertation_cursor = None
    dec2 = _advance_stepper(st, stop_at_4a_sub="4A_DONE", auto_run_4b=False)
    assert dec2 is not None and dec2.context == "STEP4A2_SIFFLEUR"
    _apply_stepper_choice_raw(st, dec2, ("SIFFLEUR_PISTE_PISTE", 1, 2))
    assert st.piste_defenseurs[2] == []
    assert st.tiles["#28"].tambour is False and st.tambour_en_reserve is True


@pytest.mark.parametrize(
    "opts",
    [
        {"gardiens_vague1": True, "tambour_appel": True, "cheffe_chantier_entame": True},
        {"gardiens_vague1": True, "oubli_chaine": True, "cheffe_chantier_entame": True},
        {
            "gardiens_vague1": True,
            "oubli_chaine": True,
            "oubli_empilement": True,
            "cheffe_chantier_entame": True,
        },
    ],
)
def test_parties_completes_aleatoires_invariants_3_a_6_joueurs(opts: dict[str, bool]) -> None:
    # 1 cercle de chaque taille (3, 4, 5, 6) incluant Humains & Entités quand possible
    chosen = []
    for n in (3, 4, 5, 6):
        pool = [c for c in ALL_197_CIRCLES if c.n_players == n]
        chosen.append(next((c for c in pool if "H" in c.peuples and "E" in c.peuples), pool[0]))
    for idx, circle in enumerate(chosen):
        for bot_kind in ("B0_UNIFORME", "B0_FAMILLES"):
            st = GameState(GameConfig(peuples=circle.peuples, **opts))  # type: ignore[arg-type]
            res = play_game(
                st,
                GameScenario.generate(9000 + idx * 17),
                make_agent(bot_kind, bot_seed=50 + idx),
                check_invariants=True,
            )
            assert 1 <= res.tour_fin <= 7
            assert st.piste_defenseurs == [[], [], [], [], [], []]
