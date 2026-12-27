"""Les deux familles de bots lisent la Veillée dans la règle en vigueur (`bots/veille.py`).

Dans le jeu de base, cette lecture donne les nombres d'avant : les parties témoins « bots » le
vérifient partie par partie. Ces tests vérifient la lecture elle-même, et que les bots savent
déclencher l'Éveil de la Forêt sous la Clairière.
"""

from __future__ import annotations

import pytest

from bots import ObjectiveMode, make_agent
from bots.valuation import DEFAULT_WEIGHTS, evaluate_state
from bots.veille import lire_la_veillee
from engine import (
    OUTCOME_TRIOMPHE_EVEIL,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    ConcertationCursor,
    GameConfig,
    GameScenario,
    GameState,
    play_game,
    reconstruct_open_state,
    run_step4b_assaut,
)
from engine.core import finish_accalmie
from engine.state import JEU_RC5, OptionsDuJeuRc5

MRO = ("M", "R", "O")  # quorum : 2 joueurs
_COEUR_SEUL: OptionsDuJeuRc5 = {"clairiere": True, "tapir_clairiere": False, "termitiere_clairiere": False}
MHIE = ("M", "H", "I", "E")  # le Tapir (Mammifères, Humains) y siège ; quorum : 3 joueurs


def test_dans_le_jeu_de_base_la_lecture_donne_les_nombres_d_avant() -> None:
    for table in (MRO, MHIE, ("M", "R", "O", "H", "E", "I")):
        st = GameState(GameConfig(peuples=table, **JEU_RC5))
        veillee = lire_la_veillee(st.config, st.make_observation(0).tiles)
        assert veillee.quorum == len(table) // 2 + 1
        assert veillee.joueurs_a_reunir() == veillee.quorum
        assert veillee.d_office == frozenset() and not veillee.places_communes
        assert [veillee.marge(pions) for pions in (0, 2, 4)] == [0, 2, 4]  # la marge se compte en pions
        assert veillee.formee_avec(range(veillee.quorum))
        assert not veillee.formee_avec(range(veillee.quorum - 1))


def test_sous_la_clairiere_la_marge_est_celle_des_gardiens_et_nids_enracines() -> None:
    st = GameState(GameConfig(peuples=MRO, clairiere=True))
    for tid in ("#01", "#05"):
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    st.tiles["#05"].repousse_epuisee = True  # une Mini-Tuile rangée compte encore
    veillee = lire_la_veillee(st.config, st.make_observation(1).tiles)
    assert veillee.places_communes and veillee.marge_acquise == 2
    assert [veillee.marge(pions) for pions in (0, 1, 3)] == [2, 2, 2]

    avec_un_nid = GameState(GameConfig(peuples=("M", "R", "I"), clairiere=True))
    for tid in ("#01", "#16"):  # un Gardien et un Nid
        avec_un_nid.tiles[tid].status = STATUS_EN_REPOUSSE
    assert lire_la_veillee(avec_un_nid.config, avec_un_nid.tiles.values()).marge_acquise == 2

    # Témoin « Clairière pure » : la marge se compte en pions, comme dans le jeu de base
    temoin = GameState(GameConfig(peuples=MRO, clairiere=True, eveil_marge_veilleurs=True))
    temoin.tiles["#01"].status = STATUS_EN_REPOUSSE
    assert lire_la_veillee(temoin.config, temoin.tiles.values()).marge(1) == 1


def test_celui_qui_veille_d_office_n_a_pas_de_pion_a_poser() -> None:
    st = GameState(GameConfig(peuples=MHIE, clairiere=True, tapir_clairiere=True))
    mammiferes = st.config.seat_of("MAMMIFERES")
    assert mammiferes is not None
    autres = [s for s in range(4) if s != mammiferes]
    # Tant que la tuile n'est pas Active, personne ne veille d'office
    assert lire_la_veillee(st.config, st.make_observation(0).tiles).d_office == frozenset()

    tapir = "#07"
    st.tiles[tapir].status = STATUS_ACTIF
    for seat in range(4):  # tous les joueurs lisent la même chose : l'information est publique
        veillee = lire_la_veillee(st.config, st.make_observation(seat).tiles)
        assert veillee.d_office == frozenset({mammiferes})
        assert veillee.quorum == 3 and veillee.joueurs_a_reunir() == 2
        assert not veillee.formee_avec(())  # il faut au moins un vrai pion
        assert not veillee.formee_avec(autres[:1])
        assert veillee.formee_avec(autres[:2])
        assert veillee.hors_d_office({mammiferes, *autres[:2]}) == set(autres[:2])

    # Sans la nouvelle carte, les Mammifères veillent comme tout le monde
    ancien = GameState(GameConfig(peuples=MHIE, tapir_clairiere=False))
    ancien.tiles[tapir].status = STATUS_ACTIF
    assert lire_la_veillee(ancien.config, ancien.tiles.values()).d_office == frozenset()


@pytest.mark.parametrize(
    ("bot", "objectif", "graines"),
    [
        ("B3_ATTENTIF", ObjectiveMode.TRIOMPHE_PRIORITAIRE, (17, 24)),
        ("B4_EXPERT", ObjectiveMode.EQUILIBRE, (1, 14)),
    ],
)
def test_les_deux_familles_savent_declencher_l_eveil_sous_la_regle(
    bot: str, objectif: ObjectiveMode, graines: tuple[int, ...]
) -> None:
    # Sur ("O", "H", "I"), #19 La Ruche des Mélipones s'enracine d'elle-même sous v1.0-rc
    for graine in graines:
        st = GameState(GameConfig(peuples=("O", "H", "I"), clairiere=True))
        resultat = play_game(
            st,
            GameScenario.generate(graine),
            make_agent(bot, bot_seed=graine, objective=objectif),
            check_invariants=True,
        )
        assert resultat.outcome == OUTCOME_TRIOMPHE_EVEIL and resultat.tour_fin <= 6
        assert st.veillee_formee()


def _apres_l_assaut(clairiere: bool = False) -> GameState:
    """Deux Veilleurs sur trois joueurs, aucune Percée : l'Éveil est acquis à la fin de l'Assaut."""
    regle = _COEUR_SEUL if clairiere else JEU_RC5
    st = GameState(GameConfig(peuples=MRO, continue_after_triomphe=True, **regle))
    for tid, seat in (("#01", 0), ("#05", 1)):
        st.tiles[tid].status = STATUS_EN_REPOUSSE
        st.tiles[tid].occupants = [seat]
        st.hands[seat] -= 1
    run_step4b_assaut(st)
    st.etape = "5A_ACCALMIE"
    return st


def test_une_fin_anticipee_simulee_se_juge_comme_dans_le_jeu_de_base() -> None:
    """Garde-fou de la mesure : même barème sous les deux règles, sinon l'écart mesuré vient du bot.

    Trouvé le 24 déc. 2026 : la première adaptation jugeait une fin anticipée simulée comme une
    position ordinaire sous la Clairière. Les bots n'évitaient plus le Sommeil du Patron (+5 points
    de parties finies par cette voie), et cet écart passait pour un effet de la règle.
    """

    base, clairiere = _apres_l_assaut(), _apres_l_assaut(clairiere=True)
    assert base.triomphe_snapshot is None  # jeu de base : le Bilan attend la fin de l'Accalmie
    arret = clairiere.triomphe_snapshot  # Clairière : le Bilan vient de prononcer l'Éveil
    assert arret is not None and arret.outcome == OUTCOME_TRIOMPHE_EVEIL

    for objectif in (ObjectiveMode.EQUILIBRE, ObjectiveMode.TRIOMPHE_PRIORITAIRE, ObjectiveMode.SEUIL):
        prime_base = evaluate_state(base, objectif) - base.total_arbres()
        prime_clairiere = evaluate_state(clairiere, objectif) - arret.score_final
        assert prime_base == pytest.approx(prime_clairiere) and prime_base > 0.0

    # Le bot qui ne regarde que le score du Tour 7 ignore la fin anticipée sous les deux règles
    pur = ObjectiveMode.CONSERVATION_PURE
    assert evaluate_state(base, pur) == pytest.approx(evaluate_state(clairiere, pur))
    # Les simulations longues jugent la position, pas l'arrêt : c'est ce que demande ce réglage
    sans_arret = clairiere.clone()
    sans_arret.triomphe_snapshot = None
    position = evaluate_state(clairiere, ObjectiveMode.EQUILIBRE, compter_la_fin=False)
    assert position == pytest.approx(evaluate_state(sans_arret, ObjectiveMode.EQUILIBRE))
    assert position != pytest.approx(evaluate_state(clairiere, ObjectiveMode.EQUILIBRE))
    assert DEFAULT_WEIGHTS.triomphe_bonus_base > 0.0
    # Un décompte d'un tour passé ne se recompte pas
    clairiere.tour += 1
    sans_arret.tour += 1
    assert evaluate_state(clairiere, ObjectiveMode.EQUILIBRE) == pytest.approx(
        evaluate_state(sans_arret, ObjectiveMode.EQUILIBRE)
    )


_AVEC_PRIME = (ObjectiveMode.EQUILIBRE, ObjectiveMode.TRIOMPHE_PRIORITAIRE, ObjectiveMode.SEUIL)


def test_une_fin_simulee_ne_se_compte_plus_une_fois_l_accalmie_passee() -> None:
    """Contre-expertise du 24 déc. 2026 : la même fin recevait deux notes selon la règle.

    Dans le jeu de base, une simulation qui va au bout de l'Accalmie a passé le Bilan : la position
    se juge alors comme une position ordinaire. Sous la Clairière, la note gardait la prime de fin.
    Le bot attentif perdait ainsi 8 Sommeils sur 1 536 paires, et le perdu passait pour un effet
    de la règle.
    """
    base, clairiere = _apres_l_assaut(), _apres_l_assaut(clairiere=True)
    prime_en_cours = {o: evaluate_state(clairiere, o) for o in _AVEC_PRIME}
    assert finish_accalmie(base) is None and base.triomphe_snapshot is not None  # le Bilan du jeu de base
    for phase in ("5A_DONE", "5B_BUILD_GOV"):
        base.concertation_cursor = clairiere.concertation_cursor = ConcertationCursor(phase=phase)
        for objectif in _AVEC_PRIME:
            passee = evaluate_state(clairiere, objectif)
            assert passee == pytest.approx(evaluate_state(base, objectif))  # même note sous les deux règles
            assert passee != pytest.approx(prime_en_cours[objectif])  # et ce n'est plus la note de l'arrêt
    base.concertation_cursor = clairiere.concertation_cursor = None
    base.etape = clairiere.etape = "5B_MENAGE"
    for objectif in _AVEC_PRIME:
        assert evaluate_state(clairiere, objectif) == pytest.approx(evaluate_state(base, objectif))


def test_une_fin_anterieure_ne_redonne_pas_de_prime() -> None:
    """Contre-expertise du 24 déc. 2026 : après une fin officielle, le bot la re-récompensait.

    Un état reconstruit depuis une observation d'après fin porte un rappel daté du tour courant.
    Sous la Clairière, la note le prenait pour une fin prononcée dans la simulation : les bots
    couraient après une fin déjà acquise, et le score projeté au Tour 7 en était faussé.
    """
    for clairiere in (False, True):
        fini = _apres_l_assaut(clairiere=clairiere)
        if not clairiere:
            finish_accalmie(fini)
            fini.etape = "5A_ACCALMIE"
        assert fini.fin_prononcee_ici()
        fini.paravents_ouverts = True  # l'Accalmie se joue paravents ouverts
        rebati = reconstruct_open_state(fini.make_observation(0))
        assert rebati.triomphe_snapshot is not None and not rebati.fin_prononcee_ici()
        rebati.etape = "5A_ACCALMIE"
        rebati.concertation_cursor = None
        for objectif in _AVEC_PRIME:
            sans_prime = evaluate_state(rebati, objectif, compter_la_fin=False)
            assert evaluate_state(rebati, objectif) == pytest.approx(sans_prime)
        # ... alors que la même position, avec une fin prononcée ici, vaut la note de l'arrêt
        if clairiere:
            assert evaluate_state(fini, ObjectiveMode.EQUILIBRE) != pytest.approx(
                evaluate_state(rebati, ObjectiveMode.EQUILIBRE)
            )
