"""Tests unitaires moteur du Dossier 2ter (Oubli de case entière par zone et Tambour d'appel)."""

from __future__ import annotations

import pytest

from bots import UniformRandomAgent
from campaigns.labo import CONFIG_KEYS, parse_overrides
from campaigns.metrics_s3 import _strip_one_reve_watch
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
    assert_assaut_pauses_valid,
    audit_invariants,
    init_concertation_stepper,
    list_legal_wave_actions,
    machine_piece,
    max_col_oubli_reve,
    play_game,
    query_concertation_decision,
    resolve_wave_simultaneous,
    run_step4b_assaut,
)
from engine.core import _build_obs_after_own_act1, _is_reve_4a2_ready
from engine.state import JEU_RC5


def _engage(st: GameState, seat: int, mtype: str, col: int) -> None:
    mach = st.machine_of(seat, mtype)
    st.bag.remove(machine_piece(mach.peuple, mtype))
    mach.track_col = col


def test_options_defaut_et_validation_config() -> None:
    cfg = GameConfig(peuples=("M", "R", "O", "H"))
    assert cfg.gardiens_vague1 is True
    assert cfg.tambour_appel is True
    assert cfg.oubli_case_entiere is True
    assert cfg.oubli_zone_fixe is None
    assert cfg.oubli_zone_modulee is False
    assert cfg.cheffe_chantier_entame is False

    # L'ancien jeu d'avant Dossier 2ter reste instanciable sans erreur
    legacy = GameConfig(
        peuples=("M", "R", "O", "H"),
        gardiens_vague1=False,
        tambour_appel=False,
        oubli_case_entiere=False,
    )
    assert legacy.gardiens_vague1 is False
    assert legacy.tambour_appel is False
    assert legacy.oubli_case_entiere is False

    for k in (
        "gardiens_vague1",
        "tambour_appel",
        "oubli_case_entiere",
        "oubli_zone_fixe",
        "oubli_zone_modulee",
        "cheffe_chantier_entame",
    ):
        assert k in CONFIG_KEYS

    with pytest.raises(ValueError, match="oubli_zone_fixe exige oubli_case_entiere"):
        GameConfig(peuples=("M", "R", "O"), oubli_case_entiere=False, oubli_zone_fixe=4)
    with pytest.raises(ValueError, match="oubli_zone_fixe invalide"):
        GameConfig(peuples=("M", "R", "O"), oubli_case_entiere=True, oubli_zone_fixe=0)
    with pytest.raises(ValueError, match="oubli_zone_fixe invalide"):
        GameConfig(peuples=("M", "R", "O"), oubli_case_entiere=True, oubli_zone_fixe=7)
    with pytest.raises(ValueError, match="oubli_zone_fixe invalide"):
        GameConfig(
            peuples=("M", "R", "O"),
            oubli_case_entiere=True,
            oubli_zone_fixe=True,  # type: ignore[arg-type]
        )

    assert dict(parse_overrides(["oubli_case_entiere=true", "oubli_zone_fixe=4"])) == {
        "oubli_case_entiere": True,
        "oubli_zone_fixe": 4,
    }
    assert dict(parse_overrides(["oubli_case_entiere=true", "oubli_zone_fixe=5"])) == {
        "oubli_case_entiere": True,
        "oubli_zone_fixe": 5,
    }
    assert dict(parse_overrides(["oubli_case_entiere=true", "oubli_zone_fixe=null"])) == {
        "oubli_case_entiere": True,
        "oubli_zone_fixe": None,
    }
    assert dict(parse_overrides(["oubli_zone_modulee=true"])) == {
        "oubli_zone_modulee": True,
    }


def test_max_col_oubli_reve_selon_oniriques_et_borne_fixe() -> None:
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O"), oubli_case_entiere=False)) == 6
    assert max_col_oubli_reve(GameConfig(peuples=("M", "H", "O", "E"), oubli_case_entiere=False)) == 6

    # Nouveau socle par défaut : zone d'Oubli fixe 1..5 sur les 197 tables (0, 1 ou 2 Oniriques)
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O"))) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O", "H"))) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O", "E"))) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "H", "O", "E"))) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O", "H", "E", "I"))) == 5
    assert all(
        max_col_oubli_reve(GameConfig(peuples=c.peuples)) == 5
        for c in ALL_197_CIRCLES
    )

    # Ancienne modulation 1..5 / 1..4 préservée sous oubli_zone_modulee=True
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O"), oubli_zone_modulee=True)) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O", "H"), oubli_zone_modulee=True)) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "R", "O", "E"), oubli_zone_modulee=True)) == 5
    assert max_col_oubli_reve(GameConfig(peuples=("M", "H", "O", "E"), oubli_zone_modulee=True)) == 4
    assert (
        max_col_oubli_reve(
            GameConfig(peuples=("M", "R", "O", "H", "E", "I"), oubli_zone_modulee=True)
        )
        == 4
    )

    # oubli_zone_fixe prime sur le défaut et sur oubli_zone_modulee
    assert (
        max_col_oubli_reve(
            GameConfig(peuples=("M", "R", "O", "H"), oubli_zone_fixe=4)
        )
        == 4
    )
    assert (
        max_col_oubli_reve(
            GameConfig(peuples=("M", "H", "O", "E"), oubli_zone_modulee=True, oubli_zone_fixe=5)
        )
        == 5
    )


def test_sas_haut_sans_oubli_mais_glissement_et_pouvoirs_actifs() -> None:
    # 1 Onirique (H) -> zone 1..5, sas = case 6
    st1 = GameState(
        GameConfig(
            peuples=("M", "R", "O", "H"),
            tambour_appel=True,
            oubli_case_entiere=True,
        )
    )
    ts21 = st1.tiles["#21"]
    ts21.status = STATUS_ACTIF
    ts21.reve_col = 6
    ts21.occupants = [0, 3]
    st1.hands[0] -= 1
    st1.hands[3] -= 1
    _engage(st1, 2, MACHINE_ABATTEUSE, 6)  # sur la case 6 (sas)
    _engage(st1, 0, MACHINE_ABATTEUSE, 5)  # frontière de #21, combattue au rang 2 (Seuil 1+1=2)
    run_step4b_assaut(st1)
    # Aucun Oubli en case 6 : la machine des Oiseaux perce normalement
    assert len(st1.rayons[2].jetons_percee) == 1
    assert st1.metrics.m_fate_etouffe_reve == 0
    # Pouvoir #21 actif depuis le sas (bonus +2 contre Seuil 2 sur rayon 0 -> Parade)
    assert st1.metrics.tile_activations.get("#21", 0) >= 1
    assert len(st1.rayons[0].jetons_percee) == 0
    # Glissement normal de 2 cases depuis le sas
    assert ts21.reve_col == 4
    assert ts21.occupants == []
    assert audit_invariants(st1) == []

    # 2 Oniriques (H, E) avec oubli_zone_modulee=True -> zone 1..4, sas = cases 5 et 6 (#22 et #23 sur R-H-O-E)
    st2 = GameState(
        GameConfig(
            peuples=("R", "H", "O", "E"),
            tambour_appel=True,
            oubli_case_entiere=True,
            oubli_zone_modulee=True,
        )
    )
    for tid, col in (("#22", 5), ("#23", 6)):
        st2.tiles[tid].status = STATUS_ACTIF
        st2.tiles[tid].reve_col = col
    st2.tiles["#22"].occupants = [0]
    st2.tiles["#23"].occupants = [1, 2]
    st2.hands[0] -= 1
    st2.hands[1] -= 1
    st2.hands[2] -= 1
    assert _is_reve_4a2_ready(st2, "#22") is True
    assert _is_reve_4a2_ready(st2, "#23") is True
    _engage(st2, 2, MACHINE_ABATTEUSE, 6)
    run_step4b_assaut(st2)
    assert st2.metrics.m_fate_etouffe_reve == 0
    assert len(st2.rayons[2].jetons_percee) == 1
    assert st2.tiles["#22"].reve_col == 4  # 5 -> 4
    assert st2.tiles["#23"].reve_col == 3  # 6 -> 5 puis 3 (saute #22 en 4)
    assert audit_invariants(st2) == []

    # #24 (Tambour) et #28 (Siffleur) actifs depuis le sas (H-E-O) avec oubli_zone_modulee=True
    st3 = GameState(
        GameConfig(
            peuples=("H", "E", "O"),
            tambour_appel=True,
            oubli_case_entiere=True,
            oubli_zone_modulee=True,
        )
    )
    st3.tiles["#24"].status = STATUS_ACTIF
    st3.tiles["#24"].reve_col = 5
    st3.tiles["#24"].tambour = True
    st3.tambour_en_reserve = False
    st3.tiles["#28"].status = STATUS_ACTIF
    st3.tiles["#28"].reve_col = 6
    assert _is_reve_4a2_ready(st3, "#24") is True
    assert audit_invariants(st3) == []


def test_oubli_collectif_anneaux_ordre_universel_et_recul_esprit() -> None:
    # 2 Oniriques -> zone 1..4 ; test aussi oubli_zone_fixe=5 sur la même table
    cfg = GameConfig(
        peuples=("M", "H", "O", "E"),
        tambour_appel=True,
        oubli_case_entiere=True,
        oubli_zone_fixe=5,
    )
    st = GameState(cfg)
    s_m = cfg.seat_of("M")
    s_o = cfg.seat_of("O")
    s_h = cfg.seat_of("H")
    s_e = cfg.seat_of("E")
    assert s_m is not None and s_o is not None and s_h is not None and s_e is not None

    # #26 L'Esprit aux Pas Inversés (E -> M) en case 5
    ts26 = st.tiles["#26"]
    ts26.status = STATUS_ACTIF
    ts26.reve_col = 5
    ts26.occupants = [s_e, s_o]
    st.hands[s_e] -= 1
    st.hands[s_o] -= 1

    # Avancer les machines pour observer le recul collectif
    st.rayons[s_m].abatteuse.pos = 3
    st.rayons[s_m].bulldozer.pos = 3
    st.rayons[s_o].abatteuse.pos = 3
    # Rayon H rasé avec Abatteuse sur col=5 : doit être remis en boîte sans consommer d'anneau
    st.rayons[s_h].est_rase = True
    st.rayons[s_h].abatteuse.retiree = True
    st.rayons[s_h].bulldozer.retiree = True
    st.rayons[s_h].abatteuse.pos = 0
    st.rayons[s_h].bulldozer.pos = 0
    st.bag.remove(machine_piece("HUMAINS", MACHINE_BULLDOZER))
    st.rayons[s_h].bulldozer.jeton_boite = True
    for p in st.rayons[s_h].parcelles:
        p.arbres_debout = 0
        p.souches = 0
    st.palets_retires += cfg.palets_per_ray

    _engage(st, s_m, MACHINE_ABATTEUSE, 5)
    _engage(st, s_m, MACHINE_BULLDOZER, 5)
    _engage(st, s_o, MACHINE_ABATTEUSE, 5)
    _engage(st, s_h, MACHINE_ABATTEUSE, 5)  # rayon rasé sur col=5
    _engage(st, s_o, MACHINE_BULLDOZER, 6)  # sur case 6 : NE doit PAS être oubliée

    assert st.reserve_anneaux == 2
    run_step4b_assaut(st)

    # Les 3 machines actives sur col=5 sont oubliées ; celle sur col=6 perce
    assert st.metrics.m_fate_etouffe_reve == 3
    assert st.metrics.m_fate_rayon_rase == 1
    assert st.rayons[s_h].abatteuse.jeton_boite is True
    assert len(st.rayons[s_o].jetons_percee) == 1
    assert st.rayons[s_o].jetons_percee[0].subtype == MACHINE_BULLDOZER

    # Anneaux Entités attribués par Ordre universel (M avant O) et Abatteuse avant Bulldozer
    assert st.reserve_anneaux == 0
    assert st.rayons[s_m].abatteuse.anneaux == 1
    assert st.rayons[s_m].bulldozer.anneaux == 1
    assert st.rayons[s_o].abatteuse.anneaux == 0

    # Recul collectif #26 (une seule activation comptée)
    assert st.rayons[s_m].abatteuse.pos == 2
    assert st.rayons[s_m].bulldozer.pos == 2
    assert st.rayons[s_o].abatteuse.pos == 2
    assert st.metrics.tile_activations.get("#26", 0) == 1
    assert audit_invariants(st) == []


def test_oubli_collectif_sans_entites_ne_pose_pas_danneau() -> None:
    cfg = GameConfig(
        peuples=("M", "H", "O", "E"),
        tambour_appel=True,
        oubli_case_entiere=True,
    )
    st = GameState(cfg)
    ts21 = st.tiles["#21"]
    ts21.status = STATUS_ACTIF
    ts21.reve_col = 4
    ts21.occupants = [0, 2]  # M et O (pas E)
    st.hands[0] -= 1
    st.hands[2] -= 1
    _engage(st, 2, MACHINE_ABATTEUSE, 4)  # hors frontière de #21 mais même case
    run_step4b_assaut(st)
    assert st.metrics.m_fate_etouffe_reve == 1
    assert st.reserve_anneaux == 2
    assert st.rayons[2].abatteuse.anneaux == 0
    assert audit_invariants(st) == []


def test_oubli_zone_fixe_4_bloque_case_5_a_1_onirique() -> None:
    cfg = GameConfig(
        peuples=("M", "R", "O", "H"),
        tambour_appel=True,
        oubli_case_entiere=True,
        oubli_zone_fixe=4,
    )
    st = GameState(cfg)
    ts = st.tiles["#21"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 5
    ts.occupants = [0, 3]
    st.hands[0] -= 1
    st.hands[3] -= 1
    _engage(st, 0, MACHINE_ABATTEUSE, 5)
    run_step4b_assaut(st)
    assert st.metrics.m_fate_etouffe_reve == 0
    assert len(st.rayons[0].jetons_percee) == 1
    assert audit_invariants(st) == []


def test_gardiens_vague1_ouvre_volontaires_actifs_a_toute_la_table() -> None:
    # ("M", "R", "O", "H") : #01 (M -> R) volontaire, #02 (M -> O?) vérifions via catalogue
    st = GameState(GameConfig(peuples=("M", "R", "O", "H"), gardiens_vague1=True))
    from engine.catalog import CATALOG_30_TILES

    vol_tid = next(
        tid for tid in st.config.active_tiles if CATALOG_30_TILES[tid].is_voluntary_gardien
    )
    ref_tid = next(
        tid for tid in st.config.active_tiles if CATALOG_30_TILES[tid].is_reflex_gardien
    )
    f0, f1 = st.config.tile_frontier_seats(vol_tid)
    outsider = next(s for s in range(4) if s not in (f0, f1))

    # Tant que A_CONSTRUIRE : interdit en Vague 1
    assert ("TUILE", vol_tid, False) not in list_legal_wave_actions(st, outsider, wave=1)
    # Dès qu'ACTIF : ouvert même hors frontière ; réflexe reste interdit
    st.tiles[vol_tid].status = STATUS_ACTIF
    st.tiles[ref_tid].status = STATUS_ACTIF
    acts = list_legal_wave_actions(st, outsider, wave=1)
    assert ("TUILE", vol_tid, False) in acts
    assert ("TUILE", ref_tid, False) not in acts


def test_tambour_appel_releve_vague2_ara_et_effets() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "R"), tambour_appel=True)
    st = GameState(cfg)
    s_m, s_h, s_o, s_r = 0, 1, 2, 3

    # 1) Rêve A_CONSTRUIRE avec 1 Défenseur + Tambour garde 1 place libre ; pas de pose Tambour
    ts21 = st.tiles["#21"]
    ts21.occupants = [s_h]
    ts21.tambour = True
    st.hands[s_h] -= 1
    st.tambour_en_reserve = False
    assert st.tile_free_places("#21") == 1
    assert ("TUILE", "#21", True) not in list_legal_wave_actions(st, s_h, wave=2)
    assert ("TUILE", "#21", False) in list_legal_wave_actions(st, s_m, wave=2)

    # Relève en Vague 2 avec collision : M (Voisin) bat O (tiers), qui se replie devant son Abatteuse
    resolve_wave_simultaneous(
        st,
        {s_m: ("TUILE", "#21", False), s_o: ("TUILE", "#21", False)},
        wave=2,
    )
    assert ts21.occupants == [s_h, s_m]
    assert ts21.tambour is False
    assert st.tambour_en_reserve is True
    assert s_o in st.rayons[s_o].parcel(st.rayons[s_o].abatteuse.pos).defenseurs
    assert audit_invariants(st) == []

    # 2) Relève via #11 L'Ara rouge
    st2 = GameState(GameConfig(peuples=("M", "H", "O", "R"), tambour_appel=True))
    st2.tiles["#11"].status = STATUS_ACTIF
    st2.tiles["#11"].occupants = [s_r]
    st2.hands[s_r] -= 1
    ts_r = st2.tiles["#21"]
    ts_r.status = STATUS_ACTIF
    ts_r.reve_col = 4
    ts_r.occupants = [s_h]
    ts_r.tambour = True
    st2.hands[s_h] -= 1
    st2.tambour_en_reserve = False
    st2.etape = "4A_ENGAGEMENT"
    init_concertation_stepper(st2, "4A_ENGAGEMENT")
    from engine.core import _apply_stepper_choice_raw

    dec = query_concertation_decision(st2)
    assert dec is not None and dec.context == "STEP4A3_ARA"
    assert ("ARA_REVE", "#21") in dec.choices
    _apply_stepper_choice_raw(st2, dec, ("ARA_REVE", "#21"))
    assert ts_r.occupants == [s_h, s_r]
    assert ts_r.tambour is False
    assert st2.tambour_en_reserve is True
    assert audit_invariants(st2) == []

    # 3) Rêve ACTIF avec 1 Défenseur + Tambour : pas d'Oubli, glisse de 2, #21 = +1 seulement
    st3 = GameState(cfg)
    t21 = st3.tiles["#21"]
    t21.status = STATUS_ACTIF
    t21.reve_col = 5
    t21.occupants = [s_h]
    t21.tambour = True
    st3.hands[s_h] -= 1
    st3.tambour_en_reserve = False
    # Parcelle rang 2 (Seuil 1+1=2 en case 5 claire) : bonus #21 = 1 < 2 -> Percée
    _engage(st3, s_m, MACHINE_ABATTEUSE, 5)
    run_step4b_assaut(st3)
    assert st3.metrics.m_fate_etouffe_reve == 0
    assert len(st3.rayons[s_m].jetons_percee) == 1
    assert t21.reve_col == 3  # glisse de 2 cases (occupants + tambour)
    assert st3.tambour_en_reserve is True
    assert audit_invariants(st3) == []

    # 4) #22 exige >= 1 vrai Défenseur sous tambour_appel
    st4 = GameState(GameConfig(peuples=("M", "H", "R"), tambour_appel=True))
    st4.tiles["#22"].status = STATUS_ACTIF
    st4.tiles["#22"].reve_col = 4
    st4.tiles["#22"].tambour = True
    st4.tambour_en_reserve = False
    assert _is_reve_4a2_ready(st4, "#22") is False
    st4_base = GameState(GameConfig(peuples=("M", "H", "R"), tambour_appel=False))
    st4_base.tiles["#22"].status = STATUS_ACTIF
    st4_base.tiles["#22"].reve_col = 4
    st4_base.tiles["#22"].tambour = True
    st4_base.tambour_en_reserve = False
    assert _is_reve_4a2_ready(st4_base, "#22") is True

    # 5) _build_obs_after_own_act1 (chemin historique tapir_clairiere=False)
    st5 = GameState(
        GameConfig(
            peuples=("M", "H", "O", "R"),
            tambour_appel=True,
            **JEU_RC5,
        )
    )
    st5.tiles["#21"].status = STATUS_ACTIF
    st5.tiles["#21"].reve_col = 6
    obs5 = st5.make_observation(s_h)
    legal5 = list_legal_wave_actions(st5, s_h, wave=1)
    obs_after, legal_extra = _build_obs_after_own_act1(
        obs5, ("TUILE", "#21", True), legal5
    )
    assert obs_after.tile("#21").free_places == 1
    assert ("TUILE", "#21", False) in legal_extra
    assert ("TUILE", "#21", True) not in legal_extra


def test_tambour_appel_construction_et_strip_one_reve_watch() -> None:
    # Construction toujours acquise à 1 Défenseur + Tambour
    st = GameState(GameConfig(peuples=("M", "H", "O"), tambour_appel=True))
    st.tiles["#21"].occupants = [1]
    st.tiles["#21"].tambour = True
    st.hands[1] -= 1
    st.tambour_en_reserve = False
    st.etape = "5B_MENAGE"
    init_concertation_stepper(st, "5B_MENAGE")
    dec = query_concertation_decision(st)
    assert dec is None
    assert st.tiles["#21"].status == STATUS_ACTIF
    assert st.tambour_en_reserve is True

    # _strip_one_reve_watch respecte tambour_appel et oubli_case_entiere
    st2 = GameState(
        GameConfig(
            peuples=("M", "H", "O", "E"),
            tambour_appel=True,
            oubli_case_entiere=True,
        )
    )
    ts = st2.tiles["#21"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4
    ts.occupants = [0]
    ts.tambour = True
    st2.hands[0] -= 1
    st2.tambour_en_reserve = False
    _engage(st2, 2, MACHINE_ABATTEUSE, 4)
    # 1 seul vrai Défenseur -> pas armé sous tambour_appel
    assert _strip_one_reve_watch(st2) is False
    ts.tambour = False
    st2.tambour_en_reserve = True
    ts.occupants.append(1)
    st2.hands[1] -= 1
    assert _strip_one_reve_watch(st2) is True
    assert len(ts.occupants) == 1
    assert st2.hands[1] == 2


def test_cheffe_chantier_entame() -> None:
    st = GameState(
        GameConfig(
            peuples=("M", "H", "O"),
            tambour_appel=True,
            cheffe_chantier_entame=True,
        )
    )
    st.tiles["#23"].status = STATUS_ACTIF
    st.tiles["#23"].reve_col = 5
    st.tiles["#23"].occupants = [1]
    st.tiles["#23"].tambour = True
    st.hands[1] -= 1
    st.tambour_en_reserve = False
    # 0 chantier entamé : #23 n'est pas prête
    assert _is_reve_4a2_ready(st, "#23") is False

    # 1 chantier entamé : construction automatique à 0 pause BGA
    st.tiles["#21"].occupants = [0]
    st.hands[0] -= 1
    assert _is_reve_4a2_ready(st, "#23") is True
    st.etape = "4A_ENGAGEMENT"
    init_concertation_stepper(st, "4A_ENGAGEMENT")
    assert query_concertation_decision(st) is None
    assert st.tiles["#21"].status == STATUS_ACTIF
    assert st.hands[0] == 2
    assert audit_invariants(st) == []

    # 2 chantiers entamés : décision STEP4A2_CHEFFE proposant uniquement les 2 entamés
    st2 = GameState(
        GameConfig(
            peuples=("M", "H", "O"),
            cheffe_chantier_entame=True,
        )
    )
    st2.tiles["#23"].status = STATUS_ACTIF
    st2.tiles["#23"].reve_col = 5
    st2.tiles["#23"].occupants = [0, 1]
    st2.hands[0] -= 1
    st2.hands[1] -= 1
    st2.tiles["#21"].occupants = [2]
    st2.hands[2] -= 1
    st2.tiles["#03"].status = STATUS_A_CONSTRUIRE
    st2.tiles["#03"].occupants = [1]
    st2.hands[1] -= 1
    st2.etape = "4A_ENGAGEMENT"
    init_concertation_stepper(st2, "4A_ENGAGEMENT")
    dec = query_concertation_decision(st2)
    assert dec is not None and dec.context == "STEP4A2_CHEFFE"
    assert set(dec.choices) == {("BATIR", "#03"), ("BATIR", "#21")}
    assert audit_invariants(st2) == []


def test_fuzzer_d2ter_3_a_6_joueurs_invariants() -> None:
    combos = (
        {},
        {"oubli_zone_modulee": True},
        {
            "gardiens_vague1": False,
            "tambour_appel": False,
            "oubli_case_entiere": False,
        },
        {
            "gardiens_vague1": True,
            "tambour_appel": True,
            "oubli_case_entiere": True,
            "oubli_zone_fixe": 4,
        },
        {
            "gardiens_vague1": True,
            "tambour_appel": True,
            "oubli_case_entiere": True,
            "oubli_zone_fixe": 5,
            "cheffe_chantier_entame": True,
        },
        {"oubli_case_entiere": True},
    )
    for idx in range(48):
        circle = ALL_197_CIRCLES[(idx * 7) % len(ALL_197_CIRCLES)]
        opts = combos[idx % len(combos)]
        st = GameState(GameConfig(peuples=circle.peuples, **opts))  # type: ignore[arg-type]
        res = play_game(
            st,
            GameScenario.generate(99000 + idx),
            UniformRandomAgent(bot_seed=500 + idx),
            check_invariants=True,
        )
        assert 1 <= res.tour_fin <= 7
        assert_assaut_pauses_valid(st)
        # Vérifie que STATUS_EN_REPOUSSE n'est pas cassé
        assert all(
            ts.status in (STATUS_A_CONSTRUIRE, STATUS_ACTIF, STATUS_EN_REPOUSSE)
            for ts in st.tiles.values()
        )
