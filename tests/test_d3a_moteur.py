"""Tests unitaires Volet 3A (Commit 1 moteur & banc de mesure) : maintien après Parade, machine couchée et profils de piste."""

from __future__ import annotations

import json
from pathlib import Path
from types import MappingProxyType

import pytest

from bots import make_agent
from campaigns.labo import CONFIG_KEYS, parse_overrides
from campaigns.registre import MOTS_DES_OPTIONS
from engine import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PARADE_COUCHE_MODES,
    PROFILS_PISTE,
    STATUS_ACTIF,
    GameConfig,
    GameScenario,
    GameState,
    apply_concertation_choice,
    audit_invariants,
    list_accalmie_actions,
    machine_piece,
    play_game,
    query_concertation_decision,
    reculer_machine,
    run_step1_ecoute,
    run_step4b_assaut,
    run_step5b_menage_ou_decompte,
)
from engine.core import _reveal_and_apply_toucan, _vider_parcelle, run_wave2_and_reveal
from engine.regles import (
    PARADE_COUCHE_MODES as REGLES_PARADE_COUCHE_MODES,
)
from engine.regles import (
    PROFILS_PISTE as REGLES_PROFILS_PISTE,
)
from scripts.labo import main as labo_main
from scripts.tir import valider_commande


def _engage(st: GameState, seat: int, mtype: str, col: int) -> None:
    mach = st.machine_of(seat, mtype)
    piece = machine_piece(mach.peuple, mtype)
    st.bag.remove(piece)
    mach.track_col = col


def test_options_defauts_validations_et_expositions() -> None:
    assert PARADE_COUCHE_MODES == REGLES_PARADE_COUCHE_MODES == ("aucun", "super", "toute")
    assert PROFILS_PISTE == REGLES_PROFILS_PISTE
    assert tuple(PROFILS_PISTE) == ("1-1-2-3-4", "1-2-2-3-3", "2-2-2-2-3", "1-1-3-3-3")
    assert all(sum(v) == 11 for v in PROFILS_PISTE.values())

    cfg = GameConfig(peuples=("M", "R", "O"))
    assert cfg.parade_maintien is True
    assert cfg.parade_couche == "aucun"
    assert cfg.profil_piste == "1-1-2-3-4"
    assert cfg.parcel_trees == (1, 1, 2, 3, 4)

    legacy = GameConfig(peuples=("M", "R", "O"), parade_maintien=False)
    assert legacy.parade_maintien is False

    for key in ("parade_maintien", "parade_couche", "profil_piste"):
        assert key in CONFIG_KEYS
        assert key in MOTS_DES_OPTIONS

    assert parse_overrides(["parade_maintien=true", "parade_couche=super", "profil_piste=2-2-2-2-3"]) == (
        ("parade_couche", "super"),
        ("parade_maintien", True),
        ("profil_piste", "2-2-2-2-3"),
    )
    assert parse_overrides(['parade_couche="toute"', 'profil_piste="1-1-3-3-3"']) == (
        ("parade_couche", "toute"),
        ("profil_piste", "1-1-3-3-3"),
    )

    with pytest.raises(ValueError, match="parade_couche"):
        GameConfig(peuples=("M", "R", "O"), parade_couche="invalide")
    with pytest.raises(ValueError, match="profil_piste"):
        GameConfig(peuples=("M", "R", "O"), profil_piste="1-1-1-1-1")
    with pytest.raises(ValueError, match="Conflit"):
        GameConfig(peuples=("M", "R", "O"), profil_piste="2-2-2-2-3", chiffres_graves=(1, 1, 2, 3, 3))
    with pytest.raises(ValueError, match="parade_couche"):
        parse_overrides(["parade_couche=invalide"])
    with pytest.raises(ValueError, match="profil_piste"):
        parse_overrides(["profil_piste=9-9-9-9-9"])

    cmd = [
        "banc-d3a",
        "--pistes",
        "1-1-2-3-4",
        "--maintien",
        "false,true",
        "--couche",
        "aucun,super",
        "--paires",
        "8",
    ]
    assert valider_commande(cmd) == cmd


def test_parade_maintien_deuxieme_machine_accalmie_menage_et_atele() -> None:
    # 1) Maintien de 2 Défenseurs (+ Duel + #03 L'Atèle actif), retour des Insectes, 0 phys_op relève
    cfg = GameConfig(
        peuples=("M", "O", "I", "R"),
        difficulty="NORMAL",
        parade_maintien=True,
        insectes_depart_2=False,
    )
    st = GameState(cfg)
    s_m, s_r, s_o, s_i = (cfg.seat_of(p) for p in ("M", "R", "O", "I"))
    assert s_m is not None and s_r is not None and s_o is not None and s_i is not None
    # #03 L'Atèle actif sur la frontière M-O (redondant mais sans erreur sous parade_maintien)
    st.tiles["#03"].status = STATUS_ACTIF
    p3 = st.rayons[s_m].parcel(3)  # chiffre gravé 2
    p3.defenseurs.extend([s_m, s_r])
    st.hands[s_m] -= 1
    st.hands[s_r] -= 1
    p3.duel = True
    st.duel_en_reserve = False
    p3.insectes = 1
    st.reserve_insectes -= 1
    st.rayons[s_m].abatteuse.pos = 2
    st.rayons[s_m].bulldozer.pos = 2
    # Deux machines en case 3 (Devant : avance 1, Seuil normal = 2) -> défense = 2 + 1 + 1 = 4 >= 2
    _engage(st, s_m, MACHINE_ABATTEUSE, 3)
    _engage(st, s_m, MACHINE_BULLDOZER, 3)
    ops_before = st.metrics.phys_ops_by_step[3]
    run_step4b_assaut(st)
    # Les 2 Défenseurs et le Duel restent sur la parcelle 3 malgré la Parade contre Abatteuse ;
    # contre Bulldozer (désormais sur parcelle 3 aussi), défense = 2 + 1 (Duel) = 3 >= 2 -> Parade !
    assert st.metrics.m_fate_parade == 2
    assert p3.defenseurs == [s_m, s_r]
    assert p3.duel is True
    assert p3.insectes == 0 and st.reserve_insectes == 4
    # Aucun phys_op de relève des Défenseurs ni du Duel :
    # Abatteuse (avance 1, insectes 1, jeton sac 1) + Bulldozer (avance 1, jeton sac 1) = 5
    assert st.metrics.phys_ops_by_step[3] - ops_before == 5
    assert audit_invariants(st) == []

    # Disponibilité à l'Accalmie : INFILTRER, ENRACINER, TENDRE_PIEGE
    st.tiles["#02"].status = STATUS_ACTIF  # Gardien gouverné par M sur M-R
    acc_m = list_accalmie_actions(st, s_m)
    acc_r = list_accalmie_actions(st, s_r)
    assert any(a[0] == "INFILTRER" and a[1] == s_m and a[2] == 3 for a in acc_m)
    assert any(a[0] == "ENRACINER" and a[1] == "#02" and a[2] == "FORET" for a in acc_m)
    assert any(a[0] == "TENDRE_PIEGE" and a[1] == s_m and a[2] == 3 for a in acc_r)

    # Retour en main et Duel en réserve au Ménage (5.B)
    run_step5b_menage_ou_decompte(st)
    assert p3.defenseurs == []
    assert p3.duel is False and st.duel_en_reserve is True
    assert st.hands[s_m] == 2 and st.hands[s_r] == 2
    assert audit_invariants(st) == []

    # 2) Si une Percée ultérieure vide la parcelle, les Défenseurs rentrent plus tôt
    st2 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", parade_maintien=True))
    p1 = st2.rayons[0].parcel(1)  # chiffre gravé 1
    p1.defenseurs.append(0)
    st2.hands[0] -= 1
    st2.rayons[0].abatteuse.pos = 1
    st2.rayons[0].bulldozer.pos = 1
    # Parade sur case 5 (Sur place, avance 0, Seuil=2) : pas assez si 1 def ; utilisons case 1 (Au loin, avance 2 -> parcelle 3)
    # Mettons la machine en parcelle 1 avec case 5 (seuil 2), 2 defs -> Parade maintenue puis Patron coupe rase !
    st2.patron_ray = 0
    st2.bag.remove(next(bp for bp in st2.bag if bp.kind == "PATRON"))
    p1.defenseurs.append(1)
    st2.hands[1] -= 1
    _engage(st2, 0, MACHINE_ABATTEUSE, 5)  # Sur place : avance 0, Seuil 1+1=2 ; def=2 -> Parade maintenue
    run_step4b_assaut(st2)
    assert st2.metrics.m_fate_parade == 1
    assert p1.defenseurs == [0, 1]
    # Le Bulldozer frappe en case 1 (Au loin) si sur parcelle 1? Forçons un vidage direct sur p1 (simulant Percée vidant p1)
    st2.palets_retires += p1.arbres_debout + p1.souches
    p1.arbres_debout = 0
    p1.souches = 0
    _vider_parcelle(st2, 0, 1)
    assert p1.defenseurs == []
    assert st2.hands[0] == 2 and st2.hands[1] == 2
    assert audit_invariants(st2) == []


def test_parade_couche_aucun_super_et_toute() -> None:
    def _run_parade(mode: str, n_defs: int) -> GameState:
        cfg = GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", parade_couche=mode)
        st = GameState(cfg)
        p3 = st.rayons[0].parcel(3)  # chiffre gravé 2
        for s in range(n_defs):
            p3.defenseurs.append(s)
            st.hands[s] -= 1
        st.rayons[0].abatteuse.pos = 2
        _engage(st, 0, MACHINE_ABATTEUSE, 3)  # Devant : avance 1, Seuil = 2
        run_step4b_assaut(st)
        assert st.metrics.m_fate_parade == 1
        assert audit_invariants(st) == []
        return st

    # Parade exacte (defense == seuil == 2)
    st_aucun_eq = _run_parade("aucun", 2)
    assert st_aucun_eq.rayons[0].abatteuse.couchee is False
    assert st_aucun_eq.metrics.m_parade_couche == 0

    st_super_eq = _run_parade("super", 2)
    assert st_super_eq.rayons[0].abatteuse.couchee is False
    assert st_super_eq.metrics.m_parade_couche == 0

    st_toute_eq = _run_parade("toute", 2)
    assert st_toute_eq.rayons[0].abatteuse.couchee is True
    assert st_toute_eq.rayons[0].abatteuse.track_col == 0
    assert machine_piece("M", MACHINE_ABATTEUSE) in st_toute_eq.bag
    assert st_toute_eq.metrics.m_parade_couche == 1

    # Super-Parade (defense == 3 > seuil == 2)
    st_aucun_sup = _run_parade("aucun", 3)
    assert st_aucun_sup.rayons[0].abatteuse.couchee is False
    assert st_aucun_sup.metrics.m_parade_couche == 0

    st_super_sup = _run_parade("super", 3)
    assert st_super_sup.rayons[0].abatteuse.couchee is True
    assert st_super_sup.metrics.m_parade_couche == 1

    st_toute_sup = _run_parade("toute", 3)
    assert st_toute_sup.rayons[0].abatteuse.couchee is True
    assert st_toute_sup.metrics.m_parade_couche == 1


def test_cycle_complet_machine_couchee_ecoute_oiseaux_toucan_et_ouverture() -> None:
    cfg = GameConfig(peuples=("M", "R", "O", "E"), difficulty="NORMAL", parade_couche="toute")
    st = GameState(cfg)
    s_m, s_o, s_e = cfg.seat_of("M"), cfg.seat_of("O"), cfg.seat_of("E")
    assert s_m is not None and s_o is not None and s_e is not None

    mach_ab = st.rayons[s_m].abatteuse
    mach_bu = st.rayons[s_m].bulldozer
    mach_ab.couchee = True
    mach_ab.anneaux = 1
    st.reserve_anneaux -= 1
    assert audit_invariants(st) == []

    # Persistance au Ménage (5.B) + l'autre machine agit normalement
    run_step5b_menage_ou_decompte(st)
    assert mach_ab.couchee is True
    assert mach_ab.anneaux == 1
    mach_bu.pos = 2
    _engage(st, s_m, MACHINE_BULLDOZER, 3)  # avance 1 -> parcelle 3 (2 arbres), Percée -> reste en 3
    run_step4b_assaut(st)
    assert mach_bu.pos == 3
    assert mach_ab.couchee is True

    # Éligible au recul en forêt (#06 / reculer_machine) en restant couchée
    assert reculer_machine(st, s_m, MACHINE_ABATTEUSE) is True
    assert mach_ab.pos == 1 and mach_ab.couchee is True

    # Éligible à #08 Le Boto (pose d'anneau) en restant couchée
    st.etape = "4A_ENGAGEMENT"
    st.concertation_cursor = None
    st.tiles["#08"].status = STATUS_ACTIF
    st.tiles["#08"].in_bag = True
    st.tiles["#08"].drawn_by_seat = s_m
    dec = query_concertation_decision(st)
    assert dec is not None and dec.context == "STEP4A1_BOTO"
    assert ("ALTERER", s_m, MACHINE_ABATTEUSE) in dec.choices
    apply_concertation_choice(st, ("ALTERER", s_m, MACHINE_ABATTEUSE))
    assert mach_ab.anneaux == 2 and mach_ab.couchee is True
    assert audit_invariants(st) == []

    # Repioche à l'Écoute par les Oiseaux : garde secret sans repiocher, sans dé, 0 pause dé Oiseaux, 0 #05
    st.tiles["#05"].status = STATUS_ACTIF  # Toucan toco actif
    target_piece = machine_piece("M", MACHINE_ABATTEUSE)
    other_piece = machine_piece("R", MACHINE_ABATTEUSE)
    sc = GameScenario.generate(42)
    # Mettre la priorité la plus basse (donc piochée en premier) sur target_piece pour Oiseaux
    tour = st.tour
    prios = dict(sc.bag_priorities[tour])
    prios[target_piece] = -10.0
    prios[other_piece] = -5.0
    new_bag_prios = dict(sc.bag_priorities)
    new_bag_prios[tour] = MappingProxyType(prios)
    new_order = dict(sc.draw_seat_order)
    new_order[tour] = ("OISEAUX", "MAMMIFERES", "REPTILES", "ENTITES")
    sc2 = GameScenario(
        scenario_seed=sc.scenario_seed,
        bag_priorities=MappingProxyType(new_bag_prios),
        draw_seat_order=MappingProxyType(new_order),
        dice_rolls=sc.dice_rolls,
    )
    draws_before = st.metrics.draws_machine
    run_step1_ecoute(st, sc2)
    sd_o = st.seat_draws[s_o]
    assert sd_o.drawn_piece == target_piece
    assert sd_o.dice == ()
    assert st.metrics.draws_machine == draws_before + 3  # M, R, E seulement (O tient machine couchée)
    assert audit_invariants(st) == []

    # Étanchéité : un autre siège à paravent fermé ne voit que has_secret_draw=True
    obs_m = st.make_observation(s_m)
    assert obs_m.seat_draws[s_o].has_secret_draw is True
    assert obs_m.seat_draws[s_o].revealed_piece is None
    assert obs_m.seat_draws[s_o].dice == ()
    assert obs_m.rayons[s_m].abatteuse.couchee is True

    # Avec #30 (Tisseur de Lucioles) ouvert au début du tour, le paravent de E est visible normalement
    st_t = GameState(GameConfig(peuples=("M", "E", "I"), difficulty="NORMAL", parade_couche="toute"))
    s_et = st_t.config.seat_of("E")
    assert s_et is not None
    st_t.rayons[s_et].abatteuse.couchee = True
    st_t.tiles["#30"].status = STATUS_ACTIF
    ab_e = machine_piece("E", MACHINE_ABATTEUSE)
    sc_t = GameScenario.generate(99)
    p_t = dict(sc_t.bag_priorities[1])
    p_t[ab_e] = -10.0
    bp_t = dict(sc_t.bag_priorities)
    bp_t[1] = MappingProxyType(p_t)
    ord_t = dict(sc_t.draw_seat_order)
    ord_t[1] = ("ENTITES", "MAMMIFERES", "INSECTES")
    run_step1_ecoute(
        st_t,
        GameScenario(
            scenario_seed=sc_t.scenario_seed,
            bag_priorities=MappingProxyType(bp_t),
            draw_seat_order=MappingProxyType(ord_t),
            dice_rolls=sc_t.dice_rolls,
        ),
    )
    assert st_t.make_observation(0).seat_draws[s_et].revealed_piece == ab_e
    assert st_t.make_observation(0).seat_draws[s_et].dice == ()

    # En Vague 2 sans choix de pose (wave2_available tous False), Oiseaux avec machine couchée -> 0 pause BGA et 0 #05
    st.wave1_available = [False] * 4
    st.wave2_available = [False] * 4
    pauses_before = st.metrics.bga_pauses
    ops2_before = st.metrics.phys_ops_by_step[2]
    run_wave2_and_reveal(st, make_agent("B1_DEBUTANT", bot_seed=1))
    assert st.metrics.bga_pauses == pauses_before
    assert st.metrics.tile_activations.get("#05", 0) == 0
    assert mach_ab.couchee is False
    assert mach_ab.track_col == 0
    assert target_piece in st.bag
    assert st.metrics.phys_ops_by_step[2] - ops2_before == 2
    assert st.metrics.m_redressement_ouverture == 1
    run_step4b_assaut(st)
    # 1 fate du _engage manuel précédent + 3 fates des 3 jetons révélés = 4 ; draws_machine = 3
    assert st.metrics.draws_machine == 3
    assert st.metrics.total_machine_fates() == 4
    assert audit_invariants(st) == []

    # Test direct de _reveal_and_apply_toucan sur rayon rasé avec machine couchée : reset couchee=False
    st_r = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", parade_couche="toute"))
    st_r.rayons[0].abatteuse.couchee = True
    for p in st_r.rayons[0].parcelles:
        st_r.palets_retires += p.arbres_debout + p.souches
        p.arbres_debout = 0
        p.souches = 0
    _vider_parcelle(st_r, 0, 1)
    assert st_r.rayons[0].est_rase is True
    assert st_r.rayons[0].abatteuse.retiree is True
    assert st_r.rayons[0].abatteuse.couchee is False
    assert audit_invariants(st_r) == []
    # Sanity check _reveal_and_apply_toucan direct
    st_r2 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", parade_couche="toute"))
    st_r2.rayons[0].abatteuse.couchee = True
    st_r2.bag.remove(machine_piece("M", MACHINE_ABATTEUSE))
    st_r2.seat_draws[0].drawn_piece = machine_piece("M", MACHINE_ABATTEUSE)
    st_r2.seat_draws[0].dice = ()
    _reveal_and_apply_toucan(st_r2)
    assert st_r2.rayons[0].abatteuse.couchee is False
    assert st_r2.rayons[0].abatteuse.track_col == 0
    assert machine_piece("M", MACHINE_ABATTEUSE) in st_r2.bag


def test_profils_piste_et_invariants_couchee() -> None:
    for nom, attendu in PROFILS_PISTE.items():
        for diff, (sb, sa) in (("NORMAL", (1, 2)), ("DIFFICILE", (2, 3))):
            cfg = GameConfig(peuples=("M", "R", "O", "H"), difficulty=diff, profil_piste=nom)
            st = GameState(cfg)
            assert cfg.parcel_trees == attendu
            assert (cfg.start_bulldozer, cfg.start_abatteuse) == (sb, sa)
            for r in st.rayons:
                assert tuple(p.arbres_debout for p in r.parcelles) == attendu
                assert tuple(p.chiffre_grave for p in r.parcelles) == attendu
                assert all(p.souches == 0 for p in r.parcelles)
                assert r.total_arbres() == 11
            assert audit_invariants(st) == []

    # Violation d'invariants : retiree + couchee, et couchee + track_col != 0
    st_bad = GameState(GameConfig(peuples=("M", "R", "O"), parade_couche="toute"))
    st_bad.rayons[0].abatteuse.couchee = True
    st_bad.rayons[0].abatteuse.track_col = 2
    errs = audit_invariants(st_bad)
    assert any("couchée sur piste" in e for e in errs)

    st_bad2 = GameState(GameConfig(peuples=("M", "R", "O"), parade_couche="toute"))
    st_bad2.rayons[0].abatteuse.retiree = True
    st_bad2.rayons[0].abatteuse.couchee = True
    errs2 = audit_invariants(st_bad2)
    assert any("retirée et couchée" in e for e in errs2)


def test_parties_completes_bots_avec_invariants_volet_3a() -> None:
    cfg_socle = GameConfig(peuples=("M", "R", "O", "H", "E", "I"))
    assert cfg_socle.parade_maintien is True
    assert cfg_socle.parade_couche == "aucun"
    assert cfg_socle.profil_piste == "1-1-2-3-4"
    cfg_complet = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        difficulty="NORMAL",
        parade_maintien=True,
        parade_couche="toute",
        profil_piste="2-2-2-2-3",
    )
    for cfg in (cfg_socle, cfg_complet):
        for idx, kind in enumerate(("B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT")):
            st = GameState(cfg)
            play_game(
                st,
                GameScenario.generate(5000 + idx),
                make_agent(kind, bot_seed=6000 + idx),
                check_invariants=True,
            )
            assert st.metrics.total_machine_fates() == st.metrics.draws_machine


def test_smoke_banc_d3a(tmp_path: Path) -> None:
    out_json = tmp_path / "banc_d3a_smoke.json"
    code = labo_main(
        [
            "banc-d3a",
            "--pistes",
            "1-1-2-3-4",
            "--maintien",
            "false,true",
            "--couche",
            "aucun",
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
    assert data["schema"] == "banc-d3a-v1"
    assert data["plan"]["paires_jouees"] == 8
    assert len(data["cellules"]) == 6
    required_keys = (
        "parade_maintien",
        "parade_couche",
        "profil_piste",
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
        "pct_parades_couchant",
        "redressements_par_partie",
        "pct_oubliees_reve",
        "pct_oubliees_hors_reve",
        "pct_piegees",
        "pct_percees_ord",
        "pct_coupes_rases",
        "pct_coeurs_tombes",
        "tuiles_baties_moy",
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
        if (c["parade_maintien"], c["parade_couche"], c["profil_piste"]) == (False, "aucun", "1-1-2-3-4"):
            assert c["delta_arbres_vs_ref"] == 0.0
            assert c["ic95_delta_vs_ref"] == [0.0, 0.0]
