"""Ancrage de docs/REGLES_RC5_MOTEUR.md : les affirmations de la fiche qui s'écartent du livret scellé.

Ces tests ne couvrent pas toute la fiche (les règles propres aux 30 tuiles sont testées ailleurs).
Si l'un d'eux change de résultat, la fiche de règles doit être mise à jour dans le même commit.
"""

from __future__ import annotations

from bots import make_agent
from engine import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    PATRON_PIECE,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    check_triomphe_outcome,
    compute_final_scoring,
    infiltre_piece,
    list_accalmie_actions,
    list_legal_wave_actions,
    machine_piece,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step4b_assaut,
    run_step5b_end_of_turn_constructions,
    run_step5b_menage_ou_decompte,
)
from engine.core import _auto_enraciner_end_of_tour7
from engine.state import PISTE_TACTIQUES_HORLOGE

TABLE_6 = ("M", "R", "O", "H", "E", "I")
COL_SUR_PLACE_T1 = 5  # case 5 claire : Sur place, Seuil + 1


def _engage(st: GameState, seat: int, mtype: str, col: int) -> None:
    """Pose le jeton Machine du rayon `seat` sur la case `col` de la Piste des Tactiques."""
    mach = st.machine_of(seat, mtype)
    st.bag.remove(machine_piece(mach.peuple, mtype))
    mach.track_col = col


def test_fiche_mise_en_place_et_dotations() -> None:
    for diff, (bull, abat) in (("NORMAL", (1, 2)), ("DIFFICILE", (2, 3))):
        st = GameState(GameConfig(peuples=TABLE_6, difficulty=diff))
        cfg = st.config
        assert cfg.chiffres_graves == (1, 1, 2, 3, 4)
        assert (cfg.start_bulldozer, cfg.start_abatteuse) == (bull, abat)
        assert all(r.total_arbres() == 11 for r in st.rayons)
        assert len(st.bag) == 2 * 6 + 1 and PATRON_PIECE in st.bag
        assert st.hands == [2] * 6
        s_r, s_e, s_i = (cfg.seat_of(p) for p in ("R", "E", "I"))
        assert s_r is not None and s_e is not None and s_i is not None
        assert [p.rang for p in st.rayons[s_r].parcelles if p.piege] == [abat + 1]
        assert st.reserve_pieges == 1
        assert st.rayons[s_e].abatteuse.anneaux == 1 and st.reserve_anneaux == 2
        assert [(p.rang, p.insectes) for p in st.rayons[s_i].parcelles if p.insectes] == [
            (abat, 1),
            (abat + 1, 1),
        ]
        assert st.reserve_insectes == 3
        assert st.duel_en_reserve and st.tambour_en_reserve
        st_ins1 = GameState(GameConfig(peuples=TABLE_6, difficulty=diff, insectes_depart_2=False))
        assert [(p.rang, p.insectes) for p in st_ins1.rayons[s_i].parcelles if p.insectes] == [
            (abat, 1)
        ]
        assert st_ins1.reserve_insectes == 4


def test_fiche_piste_des_tactiques_et_horloge_de_droite_a_gauche() -> None:
    faces = {
        c: (clair.name, sombre.name) for c, (clair, sombre) in PISTE_TACTIQUES_HORLOGE.items()
    }
    assert faces == {
        1: ("AU_LOIN", "SUR_PLACE"),
        2: ("AU_LOIN", "SUR_PLACE"),
        3: ("DEVANT", "SUR_PLACE"),
        4: ("DEVANT", "SUR_PLACE"),
        5: ("SUR_PLACE", "DEVANT"),
        6: ("SUR_PLACE", "DEVANT"),
    }
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    run_step5b_menage_ou_decompte(st)
    assert st.col_sombre == [False, False, False, False, False, True]
    run_step5b_menage_ou_decompte(st)
    assert st.col_sombre == [False, False, False, False, True, True]


def test_fiche_infiltre_pioche_rentre_en_main_sans_recul() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    positions = [(r.abatteuse.pos, r.bulldozer.pos) for r in st.rayons]
    st.bag = [infiltre_piece("MAMMIFERES")]
    st.infiltre_in_bag[0] = True
    st.hands[0] = 1
    run_step1_ecoute(st, GameScenario.generate(7))
    assert st.hands[0] == 2 and st.infiltre_in_bag[0] is False
    assert all(sd.drawn_piece is None for sd in st.seat_draws)
    assert sum(sd.infiltre_returned_owner == 0 for sd in st.seat_draws) == 1
    assert [(r.abatteuse.pos, r.bulldozer.pos) for r in st.rayons] == positions


def test_fiche_parade_renvoie_tous_les_insectes_en_reserve() -> None:
    st = GameState(GameConfig(peuples=TABLE_6))
    s_i = st.config.seat_of("I")
    assert s_i is not None
    parcelle = st.rayons[s_i].parcel(2)
    parcelle.insectes = 3
    st.reserve_insectes = 2
    _engage(st, s_i, MACHINE_ABATTEUSE, COL_SUR_PLACE_T1)  # Seuil = 1 + 1 = 2
    run_step4b_assaut(st)
    assert parcelle.arbres_debout == 1 and parcelle.insectes == 0
    assert st.reserve_insectes == 5
    assert not st.rayons[s_i].jetons_percee


def test_fiche_percee_ordinaire_un_seul_effet_et_defenseurs_restent() -> None:
    # Abatteuse : les Arbres deviennent des Souches, rien n'est retiré ; le Défenseur reste en forêt
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    p_ab = st.rayons[0].parcel(2)
    p_ab.defenseurs.append(0)
    st.hands[0] -= 1
    _engage(st, 0, MACHINE_ABATTEUSE, COL_SUR_PLACE_T1)  # Seuil 2 > défense 1
    run_step4b_assaut(st)
    assert (p_ab.arbres_debout, p_ab.souches) == (0, 1)
    assert p_ab.defenseurs == [0] and st.hands[0] == 1
    assert st.palets_retires == 0 and len(st.rayons[0].jetons_percee) == 1

    # Abatteuse sur Souches seules : 1 Souche retirée
    st2 = GameState(GameConfig(peuples=("M", "R", "O")))
    p2 = st2.rayons[0].parcel(3)
    p2.arbres_debout, p2.souches = 0, 2
    st2.rayons[0].abatteuse.pos = 3
    _engage(st2, 0, MACHINE_ABATTEUSE, COL_SUR_PLACE_T1)
    run_step4b_assaut(st2)
    assert (p2.arbres_debout, p2.souches) == (0, 1) and st2.palets_retires == 1

    # Bulldozer : toutes les Souches, sans toucher à l'Arbre ; sinon 1 Arbre
    st3 = GameState(GameConfig(peuples=("M", "R", "O")))
    p3 = st3.rayons[0].parcel(3)
    p3.arbres_debout, p3.souches = 1, 1
    st3.rayons[0].bulldozer.pos = 3
    _engage(st3, 0, MACHINE_BULLDOZER, COL_SUR_PLACE_T1)
    run_step4b_assaut(st3)
    assert (p3.arbres_debout, p3.souches) == (1, 0)

    st4 = GameState(GameConfig(peuples=("M", "R", "O")))
    p4 = st4.rayons[0].parcel(3)
    st4.rayons[0].bulldozer.pos = 3
    _engage(st4, 0, MACHINE_BULLDOZER, COL_SUR_PLACE_T1)
    run_step4b_assaut(st4)
    assert (p4.arbres_debout, p4.souches) == (1, 0)


def test_fiche_coupe_rase_sur_le_rang_5_seulement() -> None:
    # Rang 5 : Coupe rase
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    st.rayons[0].abatteuse.pos = 5
    _engage(st, 0, MACHINE_ABATTEUSE, COL_SUR_PLACE_T1)
    run_step4b_assaut(st)
    assert not st.rayons[0].parcel(5).est_boisee and st.palets_retires == 4

    # Rang 5 déjà vide : le rang 4 est le Dernier Rempart, mais la Percée y reste ordinaire
    st2 = GameState(GameConfig(peuples=("M", "R", "O")))
    st2.rayons[0].parcel(5).arbres_debout = 0
    st2.palets_retires = 4
    assert st2.rayons[0].dernier_rempart() == 4
    st2.rayons[0].abatteuse.pos = 4
    _engage(st2, 0, MACHINE_ABATTEUSE, COL_SUR_PLACE_T1)
    run_step4b_assaut(st2)
    p4 = st2.rayons[0].parcel(4)
    assert (p4.arbres_debout, p4.souches) == (0, 3) and st2.palets_retires == 4

    # Devant Le Patron : Coupe rase partout, puis Le Patron retourne au sac
    st3 = GameState(GameConfig(peuples=("M", "R", "O")))
    st3.bag.remove(PATRON_PIECE)
    st3.patron_ray = 0
    _engage(st3, 0, MACHINE_ABATTEUSE, COL_SUR_PLACE_T1)
    run_step4b_assaut(st3)
    assert not st3.rayons[0].parcel(2).est_boisee
    assert st3.patron_ray is None and PATRON_PIECE in st3.bag


def test_fiche_patron_retourne_au_sac_a_chaque_menage() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    st.bag.remove(PATRON_PIECE)
    st.patron_ray = 1
    run_step5b_menage_ou_decompte(st)
    assert st.patron_ray is None and PATRON_PIECE in st.bag


def test_fiche_reve_veille_sa_frontiere_et_glisse_par_occupant() -> None:
    reve = "#21"  # Humains -> Mammifères, neutralisé : seule la mécanique commune des Rêves joue
    st = GameState(
        GameConfig(
            peuples=("M", "H", "O"),
            neutralized_tiles=frozenset({reve}),
            gardiens_vague1=False,
            tambour_appel=False,
            oubli_case_entiere=False,
        )
    )
    ts = st.tiles[reve]
    ts.status = STATUS_ACTIF
    ts.reve_col = 3
    ts.occupants = [0, 1]
    st.hands[0] -= 1
    st.hands[1] -= 1
    _engage(st, 0, MACHINE_ABATTEUSE, 5)  # frontière du Rêve, case plus à droite
    _engage(st, 2, MACHINE_ABATTEUSE, 3)  # même case, mais hors frontière
    run_step4b_assaut(st)
    assert machine_piece("MAMMIFERES", MACHINE_ABATTEUSE) in st.bag
    assert not st.rayons[0].jetons_percee and st.rayons[0].total_arbres() == 11
    assert len(st.rayons[2].jetons_percee) == 1
    assert ts.reve_col == 1 and ts.occupants == [] and st.hands[:2] == [2, 2]


def test_fiche_vague_1_sans_tuile_a_construire_ni_foret_si_rayon_rase() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    w1 = list_legal_wave_actions(st, 0, wave=1)
    w2 = list_legal_wave_actions(st, 0, wave=2)
    assert all(a[0] == "FORET" and a[1] == 0 for a in w1)
    assert sum(a[0] == "TUILE" for a in w2) == len(st.config.active_tiles)
    assert {a[1] for a in w2 if a[0] == "FORET"} == {0, 1, 2}
    st.rayons[0].est_rase = True
    assert list_legal_wave_actions(st, 0, wave=1) == (("PASSER",),)


def test_fiche_accalmie_avec_ses_propres_pions_et_un_piege_par_parcelle() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    s_r = st.config.seat_of("R")
    assert s_r is not None
    # Un pion allié posé chez les Reptiles ne leur donne aucune action
    st.rayons[s_r].parcel(2).defenseurs.append(0)
    st.hands[0] -= 1
    assert list_accalmie_actions(st, s_r) == (("PASSER",),)
    # Avec leur propre pion : Infiltration et Pièges, jamais sur la parcelle déjà piégée
    st.rayons[s_r].parcel(1).defenseurs.append(s_r)
    st.hands[s_r] -= 1
    acts = list_accalmie_actions(st, s_r)
    assert ("INFILTRER", s_r, 1) in acts
    pieges = [a for a in acts if a[0] == "TENDRE_PIEGE"]
    assert pieges and all((a[4], a[5]) != (s_r, 3) for a in pieges)
    assert {a[3] if a[3] == "RESERVE" else "FORET" for a in pieges} == {"RESERVE", "FORET"}


def test_fiche_vague_1_tout_reve_actif_accessible_decision_15() -> None:
    reve = "#21"  # frontière Humains-Mammifères
    st = GameState(GameConfig(peuples=("M", "H", "O")))
    st.tiles[reve].status = STATUS_ACTIF
    st.tiles[reve].reve_col = 6
    for wave in (1, 2):
        assert all(
            ("TUILE", reve, False) in list_legal_wave_actions(st, seat, wave=wave)
            for seat in range(3)
        ), wave
    # Les Humains peuvent y joindre le Tambour dès la 1re vague, y compris sur leur propre Rêve
    assert ("TUILE", reve, True) in list_legal_wave_actions(st, 1, wave=1)
    # Une tuile À construire reste inaccessible en 1re vague
    assert not any(
        a[0] == "TUILE" and st.tiles[str(a[1])].status != STATUS_ACTIF
        for seat in range(3)
        for a in list_legal_wave_actions(st, seat, wave=1)
    )


def test_fiche_tambour_compte_pour_construire_un_reve() -> None:
    reve = "#21"
    st = GameState(GameConfig(peuples=("M", "H", "O")))
    pose = ("TUILE", reve, True)
    assert pose not in list_legal_wave_actions(st, 1, wave=1)
    assert pose in list_legal_wave_actions(st, 1, wave=2)
    resolve_wave_simultaneous(st, {1: pose}, wave=2)
    assert st.tiles[reve].occupants == [1] and st.tiles[reve].tambour
    run_step5b_end_of_turn_constructions(st, make_agent("B0_UNIFORME", bot_seed=1))
    ts = st.tiles[reve]
    assert ts.status == STATUS_ACTIF and ts.reve_col == 6
    assert st.hands[1] == 2 and st.tambour_en_reserve


def test_fiche_veillee_des_racines_quorum_et_percees() -> None:
    def _etat(veilleurs: tuple[int, int], n_percees: int) -> GameState:
        st = GameState(GameConfig(peuples=("M", "R", "O")))
        for tid, seat in zip(("#01", "#03"), veilleurs, strict=True):
            st.tiles[tid].status = STATUS_EN_REPOUSSE
            st.tiles[tid].occupants = [seat]
            st.hands[seat] -= 1
        for _ in range(n_percees):
            st.rayons[2].jetons_percee.append(machine_piece("OISEAUX", MACHINE_ABATTEUSE))
        return st

    assert check_triomphe_outcome(_etat((0, 1), 0)) == OUTCOME_TRIOMPHE_EVEIL
    assert check_triomphe_outcome(_etat((0, 1), 1)) == OUTCOME_TRIOMPHE_EVEIL  # 2 > 1
    assert check_triomphe_outcome(_etat((0, 1), 2)) is None  # 2 Veilleurs, 2 Percées
    assert check_triomphe_outcome(_etat((0, 0), 0)) is None  # un seul joueur veille


def test_fiche_sommeil_du_patron_reve_devant_la_nuit() -> None:
    def _etat(patron: bool, case_sombre: bool) -> GameState:
        st = GameState(GameConfig(peuples=("M", "H", "O")))
        st.tiles["#21"].status = STATUS_ACTIF
        st.tiles["#21"].reve_col = 3
        st.col_sombre[2] = case_sombre
        if patron:
            st.bag.remove(PATRON_PIECE)
            st.patron_ray = 0
        return st

    assert check_triomphe_outcome(_etat(True, False)) == OUTCOME_TRIOMPHE_SOMMEIL
    assert check_triomphe_outcome(_etat(False, False)) is None
    assert check_triomphe_outcome(_etat(True, True)) is None
    en_repousse = _etat(True, True)
    en_repousse.tiles["#21"].status = STATUS_EN_REPOUSSE
    en_repousse.tiles["#21"].reve_col = 0
    assert check_triomphe_outcome(en_repousse) == OUTCOME_TRIOMPHE_SOMMEIL


def test_fiche_decompte_symboles_valables_sur_toute_la_table() -> None:
    st = GameState(GameConfig(peuples=("M", "H", "I")))
    for tid in ("#07", "#21", "#16"):  # un Gardien, un Rêve, un Nid
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    st.rayons[0].parcel(3).arbres_debout, st.rayons[0].parcel(3).souches = 0, 2
    st.rayons[1].parcel(4).arbres_debout, st.rayons[1].parcel(4).souches = 2, 1
    res = compute_final_scoring(st)
    assert res.symboles == 1 + 1 + 2
    assert res.arbres_debout == 30 and res.souches == 3
    assert res.conversions_effectives == 3 and res.symboles_excedentaires == 1
    assert res.score_final == 33


def test_fiche_enracinement_automatique_du_tour_7_exige_un_pion_du_gouverneur() -> None:
    def _etat(pion_du_gouverneur: bool) -> GameState:
        st = GameState(GameConfig(peuples=("M", "R", "O")))
        st.tour = 7
        st.col_sombre = [True] * 6
        st.tiles["#01"].status = STATUS_ACTIF  # Gardien gouverné par les Reptiles
        st.rayons[0].parcel(3).arbres_debout, st.rayons[0].parcel(3).souches = 1, 1
        if pion_du_gouverneur:
            st.rayons[0].parcel(1).defenseurs.append(1)
            st.hands[1] -= 1
        return st

    sans = _etat(False)
    _auto_enraciner_end_of_tour7(sans)
    assert sans.tiles["#01"].status == STATUS_ACTIF
    avec = _etat(True)
    _auto_enraciner_end_of_tour7(avec)
    assert avec.tiles["#01"].status == STATUS_EN_REPOUSSE and avec.hands[1] == 2
    assert STATUS_A_CONSTRUIRE not in (sans.tiles["#01"].status, avec.tiles["#01"].status)
