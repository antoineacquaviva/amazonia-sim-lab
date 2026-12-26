"""Tests unitaires Volet 3B (Commit 1 moteur & banc de mesure) : remparts des 3 peuples, permutation #16/#19, double glissement #12, dotation Insectes 2 et recul sur Parade."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bots import make_agent
from campaigns.labo import (
    BANC_D3B_PRESETS,
    CONFIG_KEYS,
    D3B_OPTION_KEYS,
    parse_overrides,
)
from campaigns.registre import (
    MOTS_DES_OPTIONS,
    instrument_d_un_resultat,
    mesures_principales,
)
from engine import (
    CATALOG_30_TILES,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MODE_ECLOSION,
    MODE_PASSIF,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    effective_tile_mode,
    machine_piece,
    play_game,
    run_step4a_engagement,
    run_step4b_assaut,
    tile_auto_roots_clairiere_on_eclosion,
    tile_cancels_sur_place_seuil,
    tile_cancels_sur_place_with_insect,
    tile_caps_avance_to_one,
    tile_coeur_defense_bonus,
    tile_def_insect_defense_bonus,
    tile_etouffes_oiseaux_discarded_die,
    tile_glides_per_defender,
    tile_keeps_one_defender_on_parade,
    tile_keeps_one_insect_on_parade,
    tile_protects_souches_on_percee,
    tile_recoils_after_combat,
    tile_recoils_on_parade_only,
)
from engine.core import _reveal_and_apply_toucan
from engine.state import JEU_RC5, SeatDrawState
from scripts.labo import main as labo_main
from scripts.tir import valider_commande


def _engage(st: GameState, seat: int, mtype: str, col: int) -> None:
    mach = st.machine_of(seat, mtype)
    piece = machine_piece(mach.peuple, mtype)
    st.bag.remove(piece)
    mach.track_col = col


def test_options_3b_defauts_helpers_purs_et_expositions() -> None:
    cfg_def = GameConfig(peuples=("M", "R", "O", "H", "E", "I"))
    # Socle candidat v1.0-rc : profil 6 noyau_ins2 + oiseaux_prechoix_vague2 activés par défaut
    assert cfg_def.parade_maintien is True
    assert cfg_def.parade_couche == "aucun"
    assert cfg_def.profil_piste == "1-1-2-3-4"
    assert cfg_def.oiseaux_prechoix_vague2 is True
    assert "oiseaux_prechoix_vague2" in CONFIG_KEYS
    assert "oiseaux_prechoix_vague2" in MOTS_DES_OPTIONS
    expected_3b_defaults = {
        "parade_super_recul": False,
        "caiman_recul": True,
        "atele_coeur": True,
        "toucan_frein": True,
        "permutation_16_19": True,
        "guepier_sur_place": True,
        "ibijau_double_glisse": False,
        "insectes_depart_2": True,
    }
    for k in D3B_OPTION_KEYS:
        assert getattr(cfg_def, k) is expected_3b_defaults[k]
        assert k in CONFIG_KEYS
        assert k in MOTS_DES_OPTIONS

    cfg = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        **dict.fromkeys(D3B_OPTION_KEYS, False),  # type: ignore[arg-type]
    )

    # Normalisation booléenne dans __post_init__
    cfg_on = GameConfig(
        peuples=("M", "R", "O"),
        parade_super_recul=1,  # type: ignore[arg-type]
        caiman_recul=1,  # type: ignore[arg-type]
        atele_coeur=1,  # type: ignore[arg-type]
        toucan_frein=1,  # type: ignore[arg-type]
        permutation_16_19=1,  # type: ignore[arg-type]
        guepier_sur_place=1,  # type: ignore[arg-type]
        ibijau_double_glisse=1,  # type: ignore[arg-type]
        insectes_depart_2=1,  # type: ignore[arg-type]
    )
    for k in D3B_OPTION_KEYS:
        assert getattr(cfg_on, k) is True

    parsed = dict(parse_overrides([f"{k}=true" for k in D3B_OPTION_KEYS]))
    assert parsed == dict.fromkeys(D3B_OPTION_KEYS, True)
    with pytest.raises(ValueError, match="attend true ou false"):
        parse_overrides(["caiman_recul=2"])

    # Vérification des helpers purs sensibles à GameConfig
    assert effective_tile_mode(cfg, CATALOG_30_TILES["#16"]) == MODE_ECLOSION
    assert effective_tile_mode(cfg, CATALOG_30_TILES["#19"]) == MODE_PASSIF
    assert effective_tile_mode(cfg_on, CATALOG_30_TILES["#16"]) == MODE_PASSIF
    assert effective_tile_mode(cfg_on, CATALOG_30_TILES["#19"]) == MODE_ECLOSION
    cfg_rc5 = GameConfig(**JEU_RC5, peuples=("M", "I", "H"), permutation_16_19=False)
    assert effective_tile_mode(cfg_rc5, CATALOG_30_TILES["#16"]) == MODE_PASSIF
    assert effective_tile_mode(cfg_rc5, CATALOG_30_TILES["#19"]) == MODE_PASSIF
    assert tile_keeps_one_insect_on_parade(cfg_rc5, "#16") is True
    assert tile_keeps_one_insect_on_parade(cfg, "#16") is False
    assert tile_keeps_one_insect_on_parade(cfg_on, "#16") is False

    assert tile_auto_roots_clairiere_on_eclosion(cfg, "#16") is True
    assert tile_auto_roots_clairiere_on_eclosion(cfg, "#19") is False
    assert tile_auto_roots_clairiere_on_eclosion(cfg_on, "#16") is False
    assert tile_auto_roots_clairiere_on_eclosion(cfg_on, "#19") is True

    assert tile_glides_per_defender(cfg, "#12") == 1
    assert tile_glides_per_defender(cfg_on, "#12") == 2
    assert tile_glides_per_defender(cfg_on, "#11") == 0

    assert tile_coeur_defense_bonus(cfg, "#03") == 0
    assert tile_coeur_defense_bonus(cfg_on, "#03") == 1
    assert tile_keeps_one_defender_on_parade(cfg, "#03") is True
    assert tile_keeps_one_defender_on_parade(cfg_on, "#03") is False

    assert tile_def_insect_defense_bonus(cfg, "#16") == 0
    assert tile_def_insect_defense_bonus(cfg_on, "#16") == 1
    assert tile_def_insect_defense_bonus(cfg_on, "#19") == 0
    assert tile_protects_souches_on_percee(cfg, "#19") is True
    assert tile_protects_souches_on_percee(cfg_on, "#19") is False

    assert tile_cancels_sur_place_seuil(cfg, "#18") is False
    assert tile_cancels_sur_place_seuil(cfg_on, "#18") is True
    assert tile_cancels_sur_place_with_insect(cfg, "#18") is True
    assert tile_cancels_sur_place_with_insect(cfg_on, "#18") is False

    assert tile_caps_avance_to_one(cfg, "#05") is False
    assert tile_caps_avance_to_one(cfg_on, "#05") is True
    assert tile_etouffes_oiseaux_discarded_die(cfg, "#05") is True
    assert tile_etouffes_oiseaux_discarded_die(cfg_on, "#05") is False

    assert tile_recoils_after_combat(cfg, "#01") is False
    assert tile_recoils_after_combat(cfg_on, "#01") is True
    assert tile_recoils_on_parade_only(cfg, "#01") is True
    assert tile_recoils_on_parade_only(cfg_on, "#01") is False

    # Neutralisation respectée sur tous les helpers
    cfg_neut = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        neutralized_tiles=frozenset({"#01", "#03", "#05", "#12", "#16", "#18", "#19"}),
        caiman_recul=True,
        atele_coeur=True,
        toucan_frein=True,
        permutation_16_19=True,
        guepier_sur_place=True,
        ibijau_double_glisse=True,
    )
    assert tile_auto_roots_clairiere_on_eclosion(cfg_neut, "#19") is False
    assert tile_glides_per_defender(cfg_neut, "#12") == 0
    assert tile_coeur_defense_bonus(cfg_neut, "#03") == 0
    assert tile_def_insect_defense_bonus(cfg_neut, "#16") == 0
    assert tile_cancels_sur_place_seuil(cfg_neut, "#18") is False
    assert tile_caps_avance_to_one(cfg_neut, "#05") is False
    assert tile_recoils_after_combat(cfg_neut, "#01") is False

    cmd = ["banc-d3b", "--presets", "socle,noyau,complet_recul", "--paires", "8"]
    assert valider_commande(cmd) == cmd
    assert tuple(BANC_D3B_PRESETS) == (
        "socle",
        "recul_seul",
        "noyau",
        "noyau_recul",
        "noyau_ibijau",
        "noyau_ins2",
        "complet_epure",
        "complet_recul",
    )


def test_parade_super_recul_seul() -> None:
    # 1) Parade exacte (defense == seuil == 2) : pas de recul
    st_eq = GameState(GameConfig(peuples=("M", "R", "O"), parade_super_recul=True))
    p3 = st_eq.rayons[0].parcel(3)  # chiffre gravé 2
    p3.defenseurs.extend([0, 1])
    st_eq.hands[0] -= 1
    st_eq.hands[1] -= 1
    st_eq.rayons[0].abatteuse.pos = 2
    _engage(st_eq, 0, MACHINE_ABATTEUSE, 3)  # Devant : avance 1 -> pos 3, Seuil = 2
    run_step4b_assaut(st_eq)
    assert st_eq.metrics.m_fate_parade == 1
    assert st_eq.rayons[0].abatteuse.pos == 3
    assert st_eq.metrics.m_parade_recul == 0
    assert audit_invariants(st_eq) == []

    # 2) Super-Parade (defense == 3 > seuil == 2) : recul 3 -> 2, +1 phys_op, m_parade_recul == 1
    st_sup = GameState(GameConfig(peuples=("M", "R", "O"), parade_super_recul=True))
    p3_s = st_sup.rayons[0].parcel(3)
    p3_s.defenseurs.extend([0, 1, 2])
    for s in range(3):
        st_sup.hands[s] -= 1
    st_sup.rayons[0].abatteuse.pos = 2
    _engage(st_sup, 0, MACHINE_ABATTEUSE, 3)
    ops_before = st_sup.metrics.phys_ops_by_step[3]
    run_step4b_assaut(st_sup)
    assert st_sup.metrics.m_fate_parade == 1
    assert st_sup.rayons[0].abatteuse.pos == 2
    assert st_sup.metrics.m_parade_recul == 1
    # Avance (1) + jeton au sac (1) + recul (1) = 3 gestes
    assert st_sup.metrics.phys_ops_by_step[3] - ops_before == 3
    assert p3_s.defenseurs == [0, 1, 2]
    assert audit_invariants(st_sup) == []

    # 3) Super-Parade en parcelle 1 (bordure) : reculer_machine retourne False -> 0 m_parade_recul
    st_b = GameState(GameConfig(peuples=("M", "R", "O"), parade_super_recul=True))
    st_b.rayons[0].bulldozer.pos = 1
    st_b.rayons[0].parcel(1).defenseurs.extend([0, 1, 2])
    for s in range(3):
        st_b.hands[s] -= 1
    _engage(st_b, 0, MACHINE_BULLDOZER, 5)  # Sur place : pos 1, Seuil 2 < def 3
    run_step4b_assaut(st_b)
    assert st_b.rayons[0].bulldozer.pos == 1
    assert st_b.metrics.m_parade_recul == 0
    assert audit_invariants(st_b) == []


def test_caiman_recul_apres_tout_combat_et_cumul_franc() -> None:
    # 1) Recul après Parade exacte, après Percée ordinaire et après Coupe rase non rasante sur frontière R-M
    cfg = GameConfig(peuples=("M", "R", "O"), caiman_recul=True)
    st = GameState(cfg)
    st.tiles["#01"].status = STATUS_ACTIF
    # Retirer le piège initial R en parcelle 3 pour observer le combat direct sur R(1)
    st.rayons[1].parcel(3).piege = False
    st.reserve_pieges += 1

    # Percée ordinaire sur M(0) en parcelle 3 (Abatteuse pos 2 -> 3 sous Devant, 0 défense) -> recule 3 -> 2 !
    # Coupe rase sur R(1) en parcelle 5 (Bulldozer pos 4 -> 5 sous Devant, 0 défense) :
    # _vider_parcelle repositionne 5 -> 4, puis #01 recule encore 4 -> 3 !
    st.rayons[1].bulldozer.pos = 4
    # Hors frontière O(2) : Percée ordinaire en parcelle 3 -> reste en 3 (pas de recul #01)
    _engage(st, 0, MACHINE_ABATTEUSE, 3)
    _engage(st, 1, MACHINE_BULLDOZER, 3)
    _engage(st, 2, MACHINE_ABATTEUSE, 3)
    run_step4b_assaut(st)
    assert st.rayons[0].abatteuse.pos == 2
    assert st.rayons[0].parcel(3).souches == 2
    assert st.rayons[1].bulldozer.pos == 3
    assert not st.rayons[1].parcel(5).est_boisee
    assert st.rayons[2].abatteuse.pos == 3
    assert st.metrics.tile_activations.get("#01", 0) == 2
    assert audit_invariants(st) == []

    # 2) Cumul franc sans exception : Super-Parade (defense > seuil) + parade_super_recul + caiman_recul -> 2 reculs !
    st_cum = GameState(
        GameConfig(
            peuples=("M", "R", "O"),
            parade_super_recul=True,
            caiman_recul=True,
        )
    )
    st_cum.tiles["#01"].status = STATUS_ACTIF
    st_cum.rayons[0].abatteuse.pos = 3
    p4 = st_cum.rayons[0].parcel(4)  # chiffre gravé 3
    p4.defenseurs.extend([0, 0, 1, 2])
    st_cum.hands = [0, 1, 1]
    _engage(st_cum, 0, MACHINE_ABATTEUSE, 3)  # Devant : pos 3 -> 4, Seuil 3 < def 4
    run_step4b_assaut(st_cum)
    # 4 -> 3 (recul de Super-Parade) -> 2 (recul de #01) !
    assert st_cum.metrics.m_fate_parade == 1
    assert st_cum.metrics.m_parade_recul == 1
    assert st_cum.metrics.tile_activations.get("#01", 0) == 1
    assert st_cum.rayons[0].abatteuse.pos == 2
    assert audit_invariants(st_cum) == []


def test_atele_coeur_bonus_defense_et_extinction_ancien_maintien() -> None:
    # 1) Extinction de l'ancien maintien d'1 Défenseur de #03 même sous parade_maintien=False
    st_old_off = GameState(
        GameConfig(
            peuples=("M", "O", "R"),
            parade_maintien=False,
            atele_coeur=True,
        )
    )
    st_old_off.tiles["#03"].status = STATUS_ACTIF
    p3 = st_old_off.rayons[0].parcel(3)  # rang 3 != Cœur
    p3.defenseurs.extend([0, 1])
    st_old_off.hands[0] -= 1
    st_old_off.hands[1] -= 1
    _engage(st_old_off, 0, MACHINE_ABATTEUSE, 3)  # pos 2 -> 3, Seuil 2 == def 2 -> Parade
    run_step4b_assaut(st_old_off)
    assert st_old_off.metrics.m_fate_parade == 1
    assert p3.defenseurs == []  # Ancien pouvoir de #03 bien éteint !
    assert st_old_off.metrics.tile_activations.get("#03", 0) == 0
    assert audit_invariants(st_old_off) == []

    # 2) +1 défense sur Cœur (rang 5, chiffre gravé 4) avec >= 1 vrai Défenseur sur frontière M ou O
    st_c = GameState(GameConfig(peuples=("M", "O", "I"), atele_coeur=True))
    st_c.tiles["#03"].status = STATUS_ACTIF
    # Sur M(0) Cœur : 3 vrais Défenseurs + #03 (+1) = 4 >= Seuil 4 (Devant depuis pos 4 -> 5) -> Parade !
    st_c.rayons[0].abatteuse.pos = 4
    st_c.rayons[0].parcel(5).defenseurs.extend([0, 1, 2])
    for s in range(3):
        st_c.hands[s] -= 1
    # Sur O(1) Cœur : 3 Insectes SANS vrai Défenseur -> pas de bonus #03 -> 3 < 4 -> Percée Coupe rase !
    st_c.rayons[1].abatteuse.pos = 4
    st_c.rayons[1].parcel(5).insectes = 3
    st_c.reserve_insectes -= 3
    # Sur I(2) Cœur (hors frontière M-O) : 1 vrai Défenseur + 2 Insectes -> pas de bonus #03 -> 3 < 4 -> Coupe rase !
    st_c.rayons[2].abatteuse.pos = 4
    st_c.rayons[2].parcel(2).insectes = 0
    st_c.reserve_insectes += 1
    st_c.rayons[2].parcel(5).defenseurs.append(0)
    st_c.hands[0] -= 1
    st_c.rayons[2].parcel(5).insectes = 2
    st_c.reserve_insectes -= 2

    _engage(st_c, 0, MACHINE_ABATTEUSE, 3)
    _engage(st_c, 1, MACHINE_ABATTEUSE, 3)
    _engage(st_c, 2, MACHINE_ABATTEUSE, 3)
    run_step4b_assaut(st_c)
    assert st_c.rayons[0].parcel(5).arbres_debout == 4  # Paré grâce au +1 de #03 !
    assert not st_c.rayons[1].parcel(5).est_boisee  # Insectes seuls : pas de +1
    assert not st_c.rayons[2].parcel(5).est_boisee  # Hors frontière : pas de +1
    assert st_c.metrics.tile_activations.get("#03", 0) == 1
    assert audit_invariants(st_c) == []


def test_toucan_frein_avance_plafonnee_et_extinction_de_ecarte() -> None:
    cfg = GameConfig(peuples=("O", "R", "M"), toucan_frein=True)
    st = GameState(cfg)
    st.tiles["#05"].status = STATUS_ACTIF
    # Retirer le piège initial R(1) en parcelle 3
    st.rayons[1].parcel(3).piege = False
    st.reserve_pieges += 1

    # 1) Extinction de l'ancien pouvoir à la révélation sur le dé écarté des Oiseaux
    p_o_ab = machine_piece("O", MACHINE_ABATTEUSE)
    p_r_ab = machine_piece("R", MACHINE_ABATTEUSE)
    p_m_ab = machine_piece("M", MACHINE_ABATTEUSE)
    for bp in (p_o_ab, p_r_ab, p_m_ab):
        st.bag.remove(bp)
    # O garde dé 1 (Au loin : avance 2, Seuil -1) et écarte dé 2, où R pose son Abatteuse !
    st.seat_draws[0] = SeatDrawState(
        drawn_piece=p_o_ab, dice=(1, 2), kept_die=1, discarded_die=2
    )
    st.seat_draws[1] = SeatDrawState(drawn_piece=p_r_ab, dice=(2,))
    st.seat_draws[2] = SeatDrawState(drawn_piece=p_m_ab, dice=(1,))
    _reveal_and_apply_toucan(st)
    assert st.metrics.m_fate_etouffe_toucan == 0
    assert st.rayons[1].abatteuse.track_col == 2  # Non étouffée par le dé écarté !
    assert st.metrics.tile_activations.get("#05", 0) == 0

    # 2) En 4.B Pas 2 : sur O(0) et R(1) sous Au loin (cases 1 et 2), avance plafonnée à 1 parcelle (2 -> 3 au lieu de 4)
    # tout en conservant le modificateur -1 du Seuil d'Au loin (chiffre gravé 2 - 1 = Seuil 1) !
    # Posons 1 seul Défenseur en (0, 3) : il suffit à parer Seuil 1 !
    st.rayons[0].parcel(3).defenseurs.append(0)
    st.hands[0] -= 1
    run_step4b_assaut(st)
    assert st.rayons[0].abatteuse.pos == 3
    assert st.rayons[0].parcel(3).arbres_debout == 2  # Paré avec 1 pion grâce à Seuil -1 conservé !
    assert st.rayons[1].abatteuse.pos == 3  # R(1) plafonné à 2 -> 3 aussi
    assert st.rayons[2].abatteuse.pos == 4  # M(2) hors frontière O-R avance bien de 2 (2 -> 4)
    assert st.metrics.tile_activations.get("#05", 0) == 2
    assert audit_invariants(st) == []


def test_permutation_16_19_eclosion_defense_et_extinction_ruche() -> None:
    cfg = GameConfig(peuples=("I", "M", "H"), permutation_16_19=True)
    st = GameState(cfg)
    # Activer #16 (I->M) sur (0, 2) qui porte déjà 1 Insecte initial, et #19 (I->H) sur (2, 2) avec 1 Insecte
    st.tiles["#16"].status = STATUS_ACTIF
    st.tiles["#16"].nid_pos = (0, 2)
    st.rayons[0].parcel(2).nid_id = "#16"

    st.tiles["#19"].status = STATUS_ACTIF
    st.tiles["#19"].nid_pos = (2, 2)
    st.rayons[2].parcel(2).nid_id = "#19"
    st.rayons[2].parcel(2).insectes = 1
    st.reserve_insectes -= 1

    # 1) Éclosion 4.A.4 :
    # - #16 pond 1 Insecte (passe à 2 Insectes en (0, 2)) mais RESTE ACTIF (ne s'enracine plus) !
    # - #19 pond 1 Insecte (passe à 2 Insectes en (2, 2)) et S'ENRACINE aussitôt dans la Clairière en laissant les 2 Insectes !
    run_step4a_engagement(st, make_agent("B1_DEBUTANT", bot_seed=1))
    assert st.tiles["#16"].status == STATUS_ACTIF
    assert st.rayons[0].parcel(2).nid_id == "#16"
    assert st.rayons[0].parcel(2).insectes == 2
    assert st.tiles["#19"].status == STATUS_EN_REPOUSSE
    assert st.rayons[2].parcel(2).nid_id is None
    assert st.rayons[2].parcel(2).insectes == 2
    assert st.metrics.tile_activations.get("#19", 0) == 1
    assert audit_invariants(st) == []

    # 2) Combat 4.B avec #16 ACTIF (+1 défense si >= 1 vrai Défenseur ET >= 1 Insecte sur frontière I-M) :
    # Parcelle (1, 4) chez M : chiffre gravé 3, case 3 (Devant, pos 3 -> 4, Seuil 3).
    # 1 vrai Défenseur + 1 Insecte + #16 (+1) = 3 >= 3 -> Parade !
    st.rayons[1].abatteuse.pos = 3
    st.rayons[1].parcel(4).defenseurs.append(1)
    st.hands[1] -= 1
    st.rayons[1].parcel(4).insectes = 1
    st.reserve_insectes -= 1
    _engage(st, 1, MACHINE_ABATTEUSE, 3)
    run_step4b_assaut(st)
    assert st.metrics.m_fate_parade == 1
    assert st.rayons[1].parcel(4).arbres_debout == 3
    assert st.metrics.tile_activations.get("#16", 0) == 1
    assert audit_invariants(st) == []

    # 3) Extinction de l'ancien pouvoir passif de #19 (protection des Souches sur Percée ordinaire)
    st2 = GameState(GameConfig(peuples=("I", "H", "M"), permutation_16_19=True))
    st2.tiles["#19"].status = STATUS_ACTIF
    st2.tiles["#19"].nid_pos = (0, 1)
    st2.rayons[0].parcel(1).nid_id = "#19"
    p_h3 = st2.rayons[1].parcel(3)
    p_h3.arbres_debout = 0
    p_h3.souches = 2
    p_h3.insectes = 1
    st2.reserve_insectes -= 1
    st2.rayons[1].bulldozer.pos = 2
    _engage(st2, 1, MACHINE_BULLDOZER, 3)  # Devant : pos 2 -> 3, Seuil 2 > def 1 -> Percée Bulldozer
    run_step4b_assaut(st2)
    # L'ancien passif de #19 aurait protégé les 2 Souches ; sous permutation_16_19=True elles sont retirées !
    assert p_h3.souches == 0
    assert st2.palets_retires == 2
    assert st2.clause_counters["ruche_protection_souches_percee_zero"] == 0
    assert audit_invariants(st2) == []


def test_guepier_sur_place_sans_insecte_sur_frontiere_et_extinction_hors_frontiere() -> None:
    st = GameState(GameConfig(peuples=("I", "O", "M"), guepier_sur_place=True))
    st.tiles["#18"].status = STATUS_ACTIF
    st.tiles["#18"].nid_pos = (0, 1)
    st.rayons[0].parcel(1).nid_id = "#18"

    # Sur O(1) (frontière I-O), parcelle 2 (chiffre 1), 0 Insecte, 1 seul Défenseur, case 5 (Sur place) :
    # Seuil = 1 + 0 = 1 -> Parade !
    st.rayons[1].parcel(2).defenseurs.append(1)
    st.hands[1] -= 1
    _engage(st, 1, MACHINE_ABATTEUSE, 5)

    # Sur M(2) (HORS frontière I-O), parcelle 2 (chiffre 1) AVEC 1 Insecte, case 5 (Sur place) :
    # L'ancien pouvoir aurait annulé +1 ; sous guepier_sur_place=True, Seuil = 1 + 1 = 2 > def 1 -> Percée !
    st.rayons[2].parcel(2).insectes = 1
    st.reserve_insectes -= 1
    _engage(st, 2, MACHINE_ABATTEUSE, 5)

    run_step4b_assaut(st)
    assert st.rayons[1].parcel(2).arbres_debout == 1  # Paré sans Insecte sur frontière !
    assert st.rayons[2].parcel(2).souches == 1  # Percé hors frontière malgré l'Insecte !
    assert st.metrics.tile_activations.get("#18", 0) == 1
    assert audit_invariants(st) == []


def test_ibijau_double_glisse_et_enracinement_propre() -> None:
    # 1 Défenseur sur #12 : le Rêve actif en case 6 glisse 2 fois (6 -> 4) à 0 pause BGA supplémentaire
    st = GameState(GameConfig(peuples=("O", "E", "M"), ibijau_double_glisse=True))
    st.tiles["#12"].status = STATUS_ACTIF
    st.tiles["#12"].occupants = [0]
    st.hands[0] -= 1
    st.tiles["#26"].status = STATUS_ACTIF
    st.tiles["#26"].reve_col = 6
    pauses_before = st.metrics.bga_pauses
    run_step4a_engagement(st, make_agent("B1_DEBUTANT", bot_seed=1))
    assert st.tiles["#26"].status == STATUS_ACTIF
    assert st.tiles["#26"].reve_col == 4
    assert st.metrics.bga_pauses == pauses_before  # 1 seul Rêve actif -> 0 pause BGA
    assert st.metrics.tile_activations.get("#12", 0) == 1
    assert audit_invariants(st) == []

    # Rêve en case 2 : 1er glissement -> case 1, 2nd glissement -> EN_REPOUSSE !
    st2 = GameState(GameConfig(peuples=("O", "E", "M"), ibijau_double_glisse=True))
    st2.tiles["#12"].status = STATUS_ACTIF
    st2.tiles["#12"].occupants = [0]
    st2.hands[0] -= 1
    st2.tiles["#26"].status = STATUS_ACTIF
    st2.tiles["#26"].reve_col = 2
    run_step4a_engagement(st2, make_agent("B1_DEBUTANT", bot_seed=1))
    assert st2.tiles["#26"].status == STATUS_EN_REPOUSSE
    assert st2.tiles["#26"].reve_col == 0
    assert audit_invariants(st2) == []


def test_insectes_depart_2_normal_difficile_et_sans_insectes() -> None:
    # NORMAL : Abatteuse en rang 2 (index 1) -> 1 Insecte en rang 2 (index 1), 1 en rang 3 (index 2), 3 en réserve
    st_n = GameState(GameConfig(peuples=("M", "R", "I"), difficulty="NORMAL", insectes_depart_2=True))
    s_i = st_n.config.seat_of("I")
    assert s_i is not None
    assert [p.insectes for p in st_n.rayons[s_i].parcelles] == [0, 1, 1, 0, 0]
    assert st_n.reserve_insectes == 3
    assert st_n.total_insectes_en_foret() + st_n.reserve_insectes == 5
    assert audit_invariants(st_n) == []

    # DIFFICILE : Abatteuse en rang 3 (index 2) -> 1 Insecte en rang 3 (index 2), 1 en rang 4 (index 3), 3 en réserve
    st_d = GameState(GameConfig(peuples=("M", "R", "I"), difficulty="DIFFICILE", insectes_depart_2=True))
    s_id = st_d.config.seat_of("I")
    assert s_id is not None
    assert [p.insectes for p in st_d.rayons[s_id].parcelles] == [0, 0, 1, 1, 0]
    assert st_d.reserve_insectes == 3
    assert st_d.total_insectes_en_foret() + st_d.reserve_insectes == 5
    assert audit_invariants(st_d) == []

    # Table sans Insectes : 0 Insecte en forêt et 0 en réserve
    st_no = GameState(GameConfig(peuples=("M", "R", "O"), insectes_depart_2=True))
    assert st_no.reserve_insectes == 0
    assert st_no.total_insectes_en_foret() == 0
    assert audit_invariants(st_no) == []


def test_parties_completes_bots_avec_invariants_volet_3b() -> None:
    cfg = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        difficulty="DIFFICILE",
        **BANC_D3B_PRESETS["complet_recul"],  # type: ignore[arg-type]
    )
    for idx, kind in enumerate(("B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT")):
        st = GameState(cfg)
        play_game(
            st,
            GameScenario.generate(7100 + idx),
            make_agent(kind, bot_seed=8100 + idx),
            check_invariants=True,
        )
        assert st.metrics.total_machine_fates() == st.metrics.draws_machine


def test_smoke_banc_d3b(tmp_path: Path) -> None:
    out_json = tmp_path / "banc_d3b_smoke.json"
    code = labo_main(
        [
            "banc-d3b",
            "--presets",
            "socle,noyau,complet_recul",
            "--paires",
            "8",
            "--workers",
            "1",
            "--sortie",
            str(out_json),
        ]
    )
    assert code == 0
    data = json.loads(out_json.read_text(encoding="utf-8"))
    assert data["schema"] == "banc-d3b-v1"
    assert instrument_d_un_resultat(data) == "banc-d3b"
    assert len(mesures_principales(data)) == 9
    assert data["plan"]["paires_jouees"] == 8
    assert data["plan"]["presets"] == ["socle", "noyau", "complet_recul"]
    assert len(data["cellules"]) == 9
    required_keys = (
        "preset",
        "options",
        "bot",
        "n_paires",
        "pct_foret",
        "pct_foret_normal",
        "pct_foret_difficile",
        "pct_foret_par_joueurs",
        "pct_foret_3j",
        "pct_foret_4j",
        "pct_foret_5j",
        "pct_foret_6j",
        "arbres_moy",
        "delta_arbres_vs_ref",
        "ic95_delta_vs_ref",
        "pct_tour7",
        "pct_eveil",
        "pct_sommeil",
        "pct_double",
        "tours_moy",
        "machines_piste_par_partie",
        "pct_parades",
        "parade_reculs_par_partie",
        "pct_parades_reculant",
        "pct_parades_couchant",
        "redressements_par_partie",
        "pct_oubliees_reve",
        "pct_oubliees_hors_reve",
        "pct_piegees",
        "pct_percees_ord",
        "pct_coupes_rases",
        "pct_coeurs_tombes",
        "tuiles_baties_moy",
        "tuiles_3b",
        "infiltrations_moy",
        "enracinements_moy",
        "pieges_moy",
        "passer_moy",
        "accalmie",
        "arbres_debout_par_peuple",
        "phys_ops_par_tour",
        "phys_ops_par_partie",
        "arrets_bga_par_tour",
        "arrets_bga_par_tour_6j",
        "charge",
    )
    for c in data["cellules"]:
        assert c["n_paires"] == 8
        for k in required_keys:
            assert k in c, k
            assert c[k] is not None, k
        if c["preset"] == "socle":
            assert c["delta_arbres_vs_ref"] == 0.0
            assert c["ic95_delta_vs_ref"] == [0.0, 0.0]
            assert c["parade_reculs_par_partie"] == 0.0
