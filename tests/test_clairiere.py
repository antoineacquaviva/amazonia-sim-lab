"""Règle à l'essai « La Clairière aux Racines » : chaque phrase de la règle, vérifiée sur le moteur.

La règle est éteinte par défaut : sans `clairiere=True`, le jeu reste v1.0-rc5 (les parties témoins
le vérifient). Ces tests comparent, partout où c'est utile, le jeu de base et la règle à l'essai.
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
    resolve_wave_simultaneous,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.core import ConcertationCursor, _advance_stepper

MRO = ("M", "R", "O")  # #01 et #02 (M-R), #05 et #06 (R-O), #03 et #04 (O-M) ; quorum : 2 joueurs
VEILLER_01 = ("TUILE", "#01", False)
VEILLER_05 = ("TUILE", "#05", False)


class _AgentInterdit:
    """Un agent qu'on ne doit jamais solliciter."""

    def _refus(self, *_a: Any, **_k: Any) -> Any:
        raise AssertionError("l'agent ne devait pas être sollicité")

    choose_wave_action = choose_oiseaux_die = choose_order = choose_option = choose_accalmie_action = _refus


def _etat(peuples: tuple[str, ...] = MRO, *, clairiere: bool = True, **options: Any) -> GameState:
    return GameState(GameConfig(peuples=peuples, clairiere=clairiere, **options))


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


def test_la_regle_est_eteinte_par_defaut_et_ses_complements_l_exigent() -> None:
    base = GameConfig(peuples=MRO)
    assert not (base.clairiere or base.tapir_clairiere or base.termitiere_clairiere or base.eveil_marge_veilleurs)
    assert base.clairiere_cases_sombres_min == 0
    complements: tuple[dict[str, Any], ...] = (
        {"tapir_clairiere": True},
        {"termitiere_clairiere": True},
        {"eveil_marge_veilleurs": True},
        {"clairiere_cases_sombres_min": 3},
    )
    for complement in complements:
        with pytest.raises(ValueError, match="clairiere=true"):
            GameConfig(peuples=MRO, **complement)
        GameConfig(peuples=MRO, clairiere=True, **complement)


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
        assert run_step5b_menage_ou_decompte(st) is None
        assert st.hands == [2, 2, 2] and not st.veilleurs()
        return st

    seul = menage((0,), True)
    assert not seul.tiles["#01"].repousse_epuisee and seul.tile_free_places("#01") == 1
    formee = menage((0, 1), True)
    assert formee.tiles["#01"].repousse_epuisee and formee.tiles["#05"].repousse_epuisee
    assert menage((0,), False).tiles["#01"].repousse_epuisee  # jeu de base : usée dès qu'elle a servi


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
        st = _etat(table, **options)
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
