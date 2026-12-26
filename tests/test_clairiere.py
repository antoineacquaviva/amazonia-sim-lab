"""« La Clairière aux Racines » : chaque phrase de la règle, vérifiée sur le moteur.

La règle est le jeu par défaut depuis son adoption par l'auteur (24 déc. 2026). Le jeu v1.0-rc5
reste une option (`JEU_RC5`) : ces tests comparent les deux partout où c'est utile.
"""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from engine import (
    MACHINE_ABATTEUSE,
    OUTCOME_TRIOMPHE_EVEIL,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    check_triomphe_outcome,
    list_legal_wave_actions,
    machine_piece,
    play_game,
    reconstruct_open_state,
    resolve_wave_simultaneous,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.core import (
    ConcertationCursor,
    _advance_stepper,
    _repartir_la_clairiere,
    finish_accalmie,
)
from engine.state import JEU_RC5

MRO = ("M", "R", "O")  # #01 et #02 (M-R), #05 et #06 (R-O), #03 et #04 (O-M) ; quorum : 2 joueurs
VEILLER_01 = ("TUILE", "#01", False)
VEILLER_05 = ("TUILE", "#05", False)


class _AgentInterdit:
    """Un agent qu'on ne doit jamais solliciter."""

    def _refus(self, *_a: Any, **_k: Any) -> Any:
        raise AssertionError("l'agent ne devait pas être sollicité")

    choose_wave_action = choose_oiseaux_die = choose_order = choose_option = choose_accalmie_action = _refus


def _etat(peuples: tuple[str, ...] = MRO, *, clairiere: bool = True, **options: Any) -> GameState:
    """Le Cœur de la Clairière avec les anciennes cartes, sauf demande ; `clairiere=False` : le jeu v1.0-rc5."""
    cartes = {"tapir_clairiere": False, "termitiere_clairiere": False}
    return GameState(GameConfig(peuples=peuples, clairiere=clairiere, **{**cartes, **options}))


def _enraciner(st: GameState, *tuiles: str) -> None:
    for tid in tuiles:
        st.tiles[tid].status = STATUS_EN_REPOUSSE


def _veiller(st: GameState, tid: str, seat: int) -> None:
    st.tiles[tid].occupants = [seat]
    st.hands[seat] -= 1


def _percees(st: GameState, n: int) -> None:
    for _ in range(n):
        st.rayons[2].jetons_percee.append(machine_piece("OISEAUX", MACHINE_ABATTEUSE))


def _souches(st: GameState, n: int) -> None:
    for rang in range(1, n + 1):
        parcelle = st.rayons[1].parcel(min(rang, 5))
        parcelle.arbres_debout -= 1
        parcelle.souches += 1


def _sombres(st: GameState, n: int) -> None:
    st.col_sombre = [i >= 6 - n for i in range(6)]
    st.tour = n + 1


# --------------------------------------------------------------------------- options


def test_la_regle_est_le_jeu_par_defaut_et_l_ancien_jeu_reste_une_option() -> None:
    """Adoptée par l'auteur le 24 déc. 2026 : Cœur, nouveau Tapir et nouvelle Termitière par défaut."""
    jeu = GameConfig(peuples=MRO)
    assert jeu.clairiere and jeu.tapir_clairiere and jeu.termitiere_clairiere
    assert not jeu.eveil_marge_veilleurs and jeu.clairiere_cases_sombres_min == 0  # les deux témoins
    ancien = GameConfig(peuples=MRO, **JEU_RC5)
    assert not (ancien.clairiere or ancien.tapir_clairiere or ancien.termitiere_clairiere)
    # Les compléments n'ont de sens qu'avec le Cœur de la Clairière
    complements: tuple[dict[str, Any], ...] = (
        {"tapir_clairiere": True},
        {"termitiere_clairiere": True},
        {"eveil_marge_veilleurs": True},
        {"clairiere_cases_sombres_min": 3},
    )
    for complement in complements:
        with pytest.raises(ValueError, match="clairiere=true"):
            GameConfig(peuples=MRO, **{**JEU_RC5, **complement})
        GameConfig(peuples=MRO, **complement)


# --------------------------------------------------------------------------- veiller


def test_les_places_de_la_clairiere_sont_communes_des_la_1re_vague() -> None:
    """« Les places de la Clairière sont communes » : #05 est sur la frontière R-O, les Mammifères y veillent."""
    for clairiere in (False, True):
        st = _etat(clairiere=clairiere)
        _enraciner(st, "#05")
        legales = list_legal_wave_actions(st, 0, wave=1)
        assert (VEILLER_05 in legales) is clairiere
        assert VEILLER_05 in list_legal_wave_actions(st, 1, wave=1)  # sa propre frontière, dans les deux jeux


def test_un_seul_veilleur_par_joueur_et_par_tour() -> None:
    for clairiere in (False, True):
        st = _etat(clairiere=clairiere)
        _enraciner(st, "#01", "#05")
        _veiller(st, "#01", 0)
        assert (VEILLER_05 in list_legal_wave_actions(st, 0, wave=2)) is not clairiere
        assert VEILLER_05 in list_legal_wave_actions(st, 1, wave=2)


def test_les_volontaires_en_surnombre_sont_departages_par_l_ordre_universel() -> None:
    """Deux places, trois volontaires sur la même Mini-Tuile : Mammifères puis Reptiles veillent,
    les Oiseaux se replient devant leur Abatteuse. Dans le jeu de base, une seule place était prise."""
    st = _etat()
    _enraciner(st, "#01", "#05")
    resolve_wave_simultaneous(st, {0: VEILLER_01, 1: VEILLER_01, 2: VEILLER_01}, wave=1)
    assert st.tiles["#01"].occupants == [0] and st.tiles["#05"].occupants == [1]
    assert sorted(st.veilleurs()) == [0, 1] and st.veillee_formee()
    repli = st.rayons[2].parcel(st.rayons[2].abatteuse.pos)
    assert repli.defenseurs == [2] and st.hands == [1, 1, 1]

    base = _etat(clairiere=False)
    _enraciner(base, "#01", "#05")
    resolve_wave_simultaneous(base, {0: VEILLER_01, 1: VEILLER_01, 2: VEILLER_01}, wave=1)
    assert base.tiles["#01"].occupants == [1] and base.tiles["#05"].occupants == []  # le Gouverneur d'abord


def test_la_clairiere_ferme_au_tour_7_et_le_temoin_l_ouvre_a_trois_cases_sombres() -> None:
    st = _etat()
    _enraciner(st, "#01")
    assert st.clairiere_ouverte() and st.tile_free_places("#01") == 1  # Tour 1 : aucune case sombre
    _sombres(st, 6)
    assert not st.clairiere_ouverte() and st.tile_free_places("#01") == 0

    temoin = _etat(clairiere_cases_sombres_min=3)
    _enraciner(temoin, "#01", "#05")
    _veiller(temoin, "#01", 0)
    _veiller(temoin, "#05", 1)
    _sombres(temoin, 2)
    assert not temoin.clairiere_ouverte() and check_triomphe_outcome(temoin) is None
    _sombres(temoin, 3)
    assert temoin.clairiere_ouverte() and check_triomphe_outcome(temoin) == OUTCOME_TRIOMPHE_EVEIL


# --------------------------------------------------------------------------- l'Éveil de la Forêt


def test_l_eveil_demande_la_veillee_formee_et_plus_d_enracines_que_de_percees() -> None:
    def etat(veilleurs: tuple[int, ...], percees: int, ranges: tuple[str, ...] = (), **options: Any) -> GameState:
        st = _etat(**options)
        _enraciner(st, "#01", "#05", *ranges)
        for tid in ranges:
            st.tiles[tid].repousse_epuisee = True  # Mini-Tuile déjà rangée sur sa Grande Carte
        for tid, seat in zip(("#01", "#05"), veilleurs, strict=False):
            _veiller(st, tid, seat)
        _percees(st, percees)
        return st

    assert check_triomphe_outcome(etat((0, 1), 0)) == OUTCOME_TRIOMPHE_EVEIL
    assert check_triomphe_outcome(etat((0, 1), 1)) == OUTCOME_TRIOMPHE_EVEIL  # 2 Enracinés > 1 Percée
    assert check_triomphe_outcome(etat((0, 1), 2)) is None  # 2 Enracinés, 2 Percées
    assert check_triomphe_outcome(etat((0, 1), 2, ("#03",))) == OUTCOME_TRIOMPHE_EVEIL  # une rangée compte
    assert check_triomphe_outcome(etat((0,), 0)) is None  # un seul joueur veille : Veillée non formée
    # Témoin « Clairière pure » : la marge se compte en pions Veilleurs
    assert check_triomphe_outcome(etat((0, 1), 2, ("#03",), eveil_marge_veilleurs=True)) is None
    assert check_triomphe_outcome(etat((0, 1), 1, eveil_marge_veilleurs=True)) == OUTCOME_TRIOMPHE_EVEIL


def test_le_bilan_a_lieu_juste_apres_l_assaut_et_arrete_le_chantier() -> None:
    def etat(clairiere: bool) -> GameState:
        st = _etat(clairiere=clairiere)
        _enraciner(st, "#01", "#05")
        _veiller(st, "#01", 0)
        _veiller(st, "#05", 1)
        return st

    st = etat(True)
    run_step4b_assaut(st)  # aucune machine engagée : aucune Percée
    assert st.result is not None and st.result.outcome == OUTCOME_TRIOMPHE_EVEIL
    assert run_step5a_accalmie(st, _AgentInterdit()) is st.result  # ni Accalmie, ni Constructions

    base = etat(False)
    run_step4b_assaut(base)
    assert base.result is None  # jeu de base : le Bilan attend la fin de l'Accalmie


def test_dernier_enracinement_une_tuile_par_gouverneur_lors_d_un_arret_anticipe() -> None:
    st = _etat()
    _enraciner(st, "#01", "#05")
    _veiller(st, "#01", 1)
    _veiller(st, "#05", 2)
    st.tiles["#02"].status = st.tiles["#03"].status = STATUS_ACTIF  # deux Gardiens des Mammifères
    st.rayons[0].parcel(1).defenseurs += [0]
    st.rayons[0].parcel(2).defenseurs += [0]
    st.hands[0] -= 2
    _souches(st, 5)
    run_step4b_assaut(st)
    assert st.result is not None and st.result.outcome == OUTCOME_TRIOMPHE_EVEIL
    assert (st.tiles["#02"].status, st.tiles["#03"].status) == (STATUS_EN_REPOUSSE, STATUS_ACTIF)
    assert st.result.symboles == 3 and st.result.conversions_effectives == 3


def test_tour_7_arret_apres_l_assaut_et_dernier_enracinement_sans_limite() -> None:
    """Un pion posé sur une tuile ne sert qu'elle : il passe d'abord, et le pion en forêt sert l'autre."""
    st = _etat()
    _sombres(st, 6)
    st.tiles["#02"].status = st.tiles["#03"].status = STATUS_ACTIF
    st.tiles["#02"].occupants = [0]
    st.rayons[0].parcel(1).defenseurs += [0]
    st.hands[0] -= 2
    _souches(st, 5)
    run_step4b_assaut(st)
    assert st.result is None
    assert (st.tiles["#02"].status, st.tiles["#03"].status) == (STATUS_EN_REPOUSSE, STATUS_EN_REPOUSSE)
    assert run_step5a_accalmie(st, _AgentInterdit()) is None  # pas d'Accalmie au Tour 7
    fin = run_step5b_menage_ou_decompte(st)
    assert fin is not None and fin.symboles == 2 and fin.tour_fin == 7


def test_dernier_enracinement_s_arrete_quand_toutes_les_souches_sont_couvertes() -> None:
    st = _etat()
    _sombres(st, 6)
    st.tiles["#02"].status = st.tiles["#03"].status = STATUS_ACTIF
    st.rayons[0].parcel(1).defenseurs += [0, 0]
    st.hands[0] -= 2
    _souches(st, 1)
    run_step4b_assaut(st)
    assert [st.tiles[t].status for t in ("#02", "#03")].count(STATUS_EN_REPOUSSE) == 1


def test_dernier_enracinement_un_meme_pion_ne_sert_qu_une_fois() -> None:
    """Confirmé par l'auteur le 24 déc. 2026 : le geste n'est pas gratuit, il faut un pion par tuile."""
    st = _etat()
    _sombres(st, 6)
    st.tiles["#02"].status = st.tiles["#03"].status = STATUS_ACTIF  # deux Gardiens des Mammifères
    st.rayons[0].parcel(1).defenseurs += [0]  # un seul pion, sur un rayon commun aux deux frontières
    st.hands[0] -= 1
    _souches(st, 5)
    run_step4b_assaut(st)
    assert (st.tiles["#02"].status, st.tiles["#03"].status) == (STATUS_EN_REPOUSSE, STATUS_ACTIF)


def test_dernier_enracinement_un_veilleur_de_la_clairiere_ne_compte_pas() -> None:
    """Confirmé par l'auteur le 24 déc. 2026 : seul un Défenseur sur la tuile ou en forêt enracine."""
    st = _etat()
    _enraciner(st, "#01", "#05")
    _veiller(st, "#01", 0)  # le seul pion posé des Mammifères veille dans la Clairière
    _veiller(st, "#05", 1)
    st.tiles["#02"].status = STATUS_ACTIF  # leur Gardien reste Actif, sans Défenseur éligible
    _souches(st, 5)
    run_step4b_assaut(st)
    assert st.result is not None and st.result.outcome == OUTCOME_TRIOMPHE_EVEIL
    assert st.tiles["#02"].status == STATUS_ACTIF and st.result.symboles == 2


def test_la_partie_qui_continue_garde_le_decompte_de_l_arret_sans_toucher_au_plateau() -> None:
    st = _etat(continue_after_triomphe=True)
    _enraciner(st, "#01", "#05")
    _veiller(st, "#01", 1)
    _veiller(st, "#05", 2)
    st.tiles["#02"].status = STATUS_ACTIF
    st.rayons[0].parcel(1).defenseurs += [0]
    st.hands[0] -= 1
    _souches(st, 5)
    run_step4b_assaut(st)
    assert st.result is None and st.triomphe_snapshot is not None
    assert st.triomphe_snapshot.outcome == OUTCOME_TRIOMPHE_EVEIL and st.triomphe_snapshot.symboles == 3
    assert st.tiles["#02"].status == STATUS_ACTIF  # le Dernier Enracinement n'a eu lieu que sur la copie


# --------------------------------------------------------------------------- Ménage


def test_une_mini_tuile_n_est_rangee_que_si_la_veillee_etait_formee() -> None:
    def menage(veilleurs: tuple[int, ...], clairiere: bool) -> GameState:
        st = _etat(clairiere=clairiere)
        _enraciner(st, "#01", "#05")
        for tid, seat in zip(("#01", "#05"), veilleurs, strict=False):
            _veiller(st, tid, seat)
        _percees(st, 2)  # assez de Percées pour que la Veillée, même formée, n'éveille pas la Forêt
        run_step4b_assaut(st)
        assert st.result is None
        assert run_step5b_menage_ou_decompte(st) is None
        assert st.hands == [2, 2, 2] and not st.veilleurs() and not st.veillee_au_bilan
        return st

    seul = menage((0,), True)
    assert not seul.tiles["#01"].repousse_epuisee and seul.tile_free_places("#01") == 1
    formee = menage((0, 1), True)
    assert formee.tiles["#01"].repousse_epuisee and formee.tiles["#05"].repousse_epuisee
    assert menage((0,), False).tiles["#01"].repousse_epuisee  # jeu de base : usée dès qu'elle a servi


def test_le_bilan_fait_foi_pour_ranger_les_places() -> None:
    """Décision de l'auteur du 24 déc. 2026, sur un cas trouvé par la contre-expertise.

    Le nouveau Tapir fait compter les Mammifères tant qu'il est Actif. S'il s'enracine pendant
    l'Accalmie, ou s'il est bâti en fin de tour, la Veillée n'est plus la même au Ménage qu'au Bilan.
    C'est le verdict du Bilan qui range les Mini-Tuiles occupées.
    """
    table = ("M", "H", "O")  # #07 Le Tapir (M-H), #11 (O-H) ; quorum : 2 joueurs

    def apres_le_bilan(tapir: str) -> GameState:
        st = _etat(table, tapir_clairiere=True)
        st.tiles["#07"].status = tapir
        _enraciner(st, "#11")
        _veiller(st, "#11", 1)  # un seul vrai Veilleur, celui des Humains
        _percees(st, 1)  # un Enraciné, une Percée : la marge manque, pas d'Éveil
        run_step4b_assaut(st)
        assert st.result is None
        return st

    # Formée au Bilan grâce au Tapir, puis le Tapir s'enracine pendant l'Accalmie
    st = apres_le_bilan(STATUS_ACTIF)
    assert st.veillee_au_bilan and st.make_observation(2).veillee_au_bilan  # verdict public
    st.paravents_ouverts = True
    assert reconstruct_open_state(st.make_observation(2)).veillee_au_bilan  # les bots le simulent
    _enraciner(st, "#07")
    assert not st.veillee_formee()  # au Ménage, les Mammifères ne comptent plus
    assert run_step5b_menage_ou_decompte(st) is None
    assert st.tiles["#11"].repousse_epuisee and st.tile_free_places("#11") == 0  # rangée quand même
    assert not st.veillee_au_bilan  # le verdict ne vaut que pour son tour

    # Pas formée au Bilan, puis le Tapir est bâti en fin de tour
    st = apres_le_bilan("A_CONSTRUIRE")
    assert not st.veillee_au_bilan
    st.tiles["#07"].status = STATUS_ACTIF
    assert st.veillee_formee()  # au Ménage, elle le serait
    assert run_step5b_menage_ou_decompte(st) is None
    assert not st.tiles["#11"].repousse_epuisee and st.tile_free_places("#11") == 1  # la place reste


def test_le_compteur_d_usage_du_nouveau_tapir_suit_les_bilans_ou_il_compte() -> None:
    """Relecture d'Antigravity (25 déc. 2026) : le compteur restait à zéro pour le nouveau Tapir."""
    table = ("M", "H", "O")  # #07 Le Tapir (M-H), #11 (O-H)

    def usages(tapir: str, siege_du_veilleur: int | None) -> int:
        st = _etat(table, tapir_clairiere=True, track_metrics=True)
        st.tiles["#07"].status = tapir
        _enraciner(st, "#11")
        if siege_du_veilleur is not None:
            _veiller(st, "#11", siege_du_veilleur)
        _percees(st, 1)
        run_step4b_assaut(st)
        return st.metrics.tile_activations.get("#07", 0)

    assert usages(STATUS_ACTIF, 1) == 1  # il fait compter les Mammifères
    assert usages(STATUS_ACTIF, None) == 0  # personne ne veille : il ne compte personne
    assert usages(STATUS_ACTIF, 0) == 0  # les Mammifères veillent déjà avec leur pion
    assert usages("A_CONSTRUIRE", 1) == 0  # pas encore bâti


# --------------------------------------------------------------------------- les deux tuiles


def test_nouveau_tapir_zero_place_et_les_mammiferes_veillent_avec_un_vrai_veilleur() -> None:
    table = ("M", "H", "O")  # #07 Le Tapir (M-H), #11 (H-O), #03 et #04 (O-M)

    def etat(**options: Any) -> GameState:
        st = _etat(table, **options)
        st.tiles["#07"].status = STATUS_ACTIF
        _enraciner(st, "#11")
        return st

    assert etat().tile_free_places("#07") == 2  # ancien Tapir : Gardien à deux places
    st = etat(tapir_clairiere=True)
    assert st.tile_free_places("#07") == 0
    assert not st.veillee_formee() and st.joueurs_qui_veillent() == set()  # personne ne veille : le Tapir non plus
    _veiller(st, "#11", 2)
    assert st.joueurs_qui_veillent() == {0, 2} and st.veillee_formee()
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_EVEIL
    st.tiles["#07"].status = STATUS_EN_REPOUSSE  # Enraciné : son effet cesse, il offre une place
    assert st.joueurs_qui_veillent() == {2} and st.tile_free_places("#07") == 1

    sans = etat()
    _veiller(sans, "#11", 2)
    assert sans.joueurs_qui_veillent() == {2}
    eteint = etat(tapir_clairiere=True, neutralized_tiles=frozenset({"#07"}))
    _veiller(eteint, "#11", 2)
    assert eteint.joueurs_qui_veillent() == {2}


def test_nouvelle_termitiere_s_enracine_des_deux_insectes_apres_la_ponte() -> None:
    table = ("M", "I", "O")  # #16 La Termitière-Cathédrale (I-M)

    def eclosion(insectes: int, **options: Any) -> GameState:
        st = _etat(table, permutation_16_19=False, **options)
        ts = st.tiles["#16"]
        ts.status, ts.nid_pos = STATUS_ACTIF, (0, 2)
        parcelle = st.rayons[0].parcel(2)
        parcelle.nid_id, parcelle.insectes = "#16", insectes
        st.reserve_insectes -= insectes
        st.concertation_cursor = ConcertationCursor(phase="4A4_LOOP")
        assert _advance_stepper(st, stop_at_4a_sub=None, auto_run_4b=False) is None
        return st

    st = eclosion(1, termitiere_clairiere=True)
    parcelle = st.rayons[0].parcel(2)
    assert st.tiles["#16"].status == STATUS_EN_REPOUSSE and st.tiles["#16"].nid_pos is None
    assert parcelle.insectes == 2 and parcelle.nid_id is None  # le Nid part, les Insectes restent
    assert st.tile_free_places("#16") == 1  # une place dans la Clairière

    assert eclosion(0, termitiere_clairiere=True).tiles["#16"].status == STATUS_ACTIF  # un seul Insecte
    assert eclosion(1).tiles["#16"].status == STATUS_ACTIF  # ancienne Termitière : elle reste Active


# --------------------------------------------------------------------------- contre-expertise
# Erreurs glissées dans une copie que les tests ne voyaient pas (24 déc. 2026) : un test chacune.


def test_un_veilleur_sur_un_nid_compte_et_les_nids_comptent_dans_la_marge() -> None:
    st = _etat(("M", "R", "I"))  # #16 est un Nid (I-M), #01 un Gardien (R-M)
    _enraciner(st, "#16", "#01")
    _veiller(st, "#16", 0)
    _veiller(st, "#01", 1)
    assert sorted(st.veilleurs()) == [0, 1] and st.veillee_formee()
    _percees(st, 1)
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_EVEIL  # 1 Gardien + 1 Nid > 1 Percée
    _percees(st, 1)
    assert check_triomphe_outcome(st) is None


def test_la_file_commune_respecte_la_mini_tuile_visee_et_un_seul_veilleur_par_joueur() -> None:
    st = _etat()
    _enraciner(st, "#01", "#05")
    seul = _repartir_la_clairiere(st, {"#05": [(0, False, False)]})
    assert seul == {"#05": ([(0, False, False)], [])}  # il visait #05 : il l'a, pas la première libre
    # Le même joueur avec deux pions dans la vague (pion de plus prêté) : un seul veille
    deux = _repartir_la_clairiere(st, {"#01": [(0, False, False)], "#05": [(0, False, True)]})
    assert deux == {"#01": ([(0, False, False)], []), "#05": ([], [(0, False, True)])}


def test_dernier_enracinement_parcelle_boisee_gouverneur_et_jamais_un_reve() -> None:
    def tour_7(table: tuple[str, ...] = MRO) -> GameState:
        st = _etat(table)
        _sombres(st, 6)
        _souches(st, 5)
        return st

    # Un pion sur une parcelle rasée (plus aucun palet, ni Arbre ni Souche) n'enracine pas
    st = tour_7()
    st.tiles["#02"].status = STATUS_ACTIF
    rasee = st.rayons[0].parcel(1)
    rasee.arbres_debout = rasee.souches = 0
    rasee.defenseurs += [0]
    st.hands[0] -= 1
    run_step4b_assaut(st)
    assert st.tiles["#02"].status == STATUS_ACTIF

    # Le pion d'un voisin n'enracine pas la tuile d'un autre Gouverneur
    st = tour_7()
    st.tiles["#01"].status = STATUS_ACTIF  # gouvernée par les Reptiles, frontière avec les Mammifères
    st.rayons[0].parcel(1).defenseurs += [0]  # seul un pion des Mammifères est en place
    st.hands[0] -= 1
    run_step4b_assaut(st)
    assert st.tiles["#01"].status == STATUS_ACTIF

    # Un Rêve ne s'enracine pas
    st = tour_7(("M", "H", "O"))
    st.tiles["#21"].status = STATUS_ACTIF  # un Rêve des Humains
    st.rayons[1].parcel(1).defenseurs += [1]
    st.hands[1] -= 1
    run_step4b_assaut(st)
    assert st.tiles["#21"].status == STATUS_ACTIF


def test_au_tour_7_personne_n_est_interroge_meme_avec_une_action_possible() -> None:
    st = _etat()
    _sombres(st, 6)
    st.rayons[0].parcel(1).defenseurs += [0]  # un pion en forêt : s'infiltrer serait possible
    st.hands[0] -= 1
    run_step4b_assaut(st)
    assert run_step5a_accalmie(st, _AgentInterdit()) is None
    # ... et le parcours pas à pas (celui que simulent les bots) ne s'arrête pas non plus
    st = _etat()
    _sombres(st, 6)
    st.rayons[0].parcel(1).defenseurs += [0]
    st.hands[0] -= 1
    st.concertation_cursor = ConcertationCursor(phase="4A_DONE")
    assert _advance_stepper(st, stop_at_4a_sub=None, auto_run_4b=True) is None


def test_pas_de_second_bilan_apres_l_accalmie() -> None:
    st = _etat()
    _enraciner(st, "#01", "#05")
    _veiller(st, "#01", 0)
    _veiller(st, "#05", 1)
    _percees(st, 2)  # Veillée formée, mais 2 Enracinés pour 2 Percées : pas d'Éveil au Bilan
    run_step4b_assaut(st)
    assert st.result is None and st.triomphe_snapshot is None
    _enraciner(st, "#02")  # un Gardien de plus, enraciné pendant l'Accalmie
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_EVEIL  # la marge y serait maintenant...
    assert finish_accalmie(st) is None and st.result is None  # ... mais le Bilan est passé


def test_une_fin_deja_prononcee_n_est_pas_prononcee_une_seconde_fois() -> None:
    st = _etat(continue_after_triomphe=True)
    _enraciner(st, "#01", "#05")
    _veiller(st, "#01", 1)
    _veiller(st, "#05", 2)
    run_step4b_assaut(st)
    premiere = st.triomphe_snapshot
    assert premiere is not None and st.result is None
    _sombres(st, 2)  # deux tours plus tard, les conditions sont encore réunies
    run_step4b_assaut(st)
    assert st.triomphe_snapshot is premiere and premiere.tour_fin == 1


def test_nouvelle_termitiere_perd_son_ancien_pouvoir_et_s_eteint_avec_le_reste() -> None:
    table = ("M", "I", "O")

    def parade(**options: Any) -> int:
        """Trois Insectes repoussent l'Abatteuse des Insectes : combien en reste-t-il sur la parcelle ?"""
        st = _etat(table, permutation_16_19=False, **options)
        st.tiles["#16"].status = STATUS_ACTIF
        parcelle = st.rayons[1].parcel(2)
        parcelle.insectes = 3
        st.reserve_insectes -= 3
        machine = st.machine_of(1, MACHINE_ABATTEUSE)
        st.bag.remove(machine_piece(machine.peuple, MACHINE_ABATTEUSE))
        machine.track_col = 5  # case 5 claire : Sur place, Seuil 2
        run_step4b_assaut(st)
        assert not st.rayons[1].jetons_percee
        return parcelle.insectes

    assert parade() == 1  # ancienne Termitière : un Insecte reste après la Parade
    assert parade(termitiere_clairiere=True) == 0  # la nouvelle n'a plus ce pouvoir

    # Pouvoir éteint (mesure « allumé contre éteint ») : elle pond, mais ne s'enracine pas d'elle-même
    st = _etat(table, permutation_16_19=False, termitiere_clairiere=True, neutralized_tiles=("#16",))
    ts = st.tiles["#16"]
    ts.status, ts.nid_pos = STATUS_ACTIF, (0, 2)
    parcelle = st.rayons[0].parcel(2)
    parcelle.nid_id, parcelle.insectes = "#16", 1
    st.reserve_insectes -= 1
    st.concertation_cursor = ConcertationCursor(phase="4A4_LOOP")
    assert _advance_stepper(st, stop_at_4a_sub=None, auto_run_4b=False) is None
    assert ts.status == STATUS_ACTIF


# --------------------------------------------------------------------------- parties entières


@pytest.mark.parametrize(
    "options",
    [
        {},
        {"tapir_clairiere": True, "termitiere_clairiere": True},
        {"clairiere_cases_sombres_min": 3, "eveil_marge_veilleurs": True},
        {"tapir_clairiere": True, "termitiere_clairiere": True, "continue_after_triomphe": True},
    ],
)
def test_des_parties_entieres_se_jouent_sans_rompre_un_invariant(options: dict[str, Any]) -> None:
    for graine, table, bot in (
        (11, ("M", "H", "I"), "B2_FAMILIAL"),
        (12, ("M", "R", "O", "H", "E", "I"), "B3_ATTENTIF"),
        (13, ("H", "M", "I", "E"), "B4_EXPERT"),
    ):
        st = _etat(table, **options)
        resultat = play_game(st, GameScenario.generate(graine), make_agent(bot, bot_seed=graine), check_invariants=True)
        assert 0 <= resultat.score_final <= st.config.total_initial_palets and 1 <= resultat.tour_fin <= 7
