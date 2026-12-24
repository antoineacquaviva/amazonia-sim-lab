"""Les deux familles de bots lisent la Veillée dans la règle en vigueur (`bots/veille.py`).

Dans le jeu de base, cette lecture donne les nombres d'avant : les parties témoins « bots » le
vérifient partie par partie. Ces tests vérifient la lecture elle-même, et que les bots savent
déclencher l'Éveil de la Forêt sous la règle à l'essai.
"""

from __future__ import annotations

import pytest

from bots import ObjectiveMode, make_agent
from bots.veille import lire_la_veillee
from engine import (
    OUTCOME_TRIOMPHE_EVEIL,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    play_game,
)

MRO = ("M", "R", "O")  # quorum : 2 joueurs
MHIE = ("M", "H", "I", "E")  # le Tapir (Mammifères, Humains) y siège ; quorum : 3 joueurs


def test_dans_le_jeu_de_base_la_lecture_donne_les_nombres_d_avant() -> None:
    for table in (MRO, MHIE, ("M", "R", "O", "H", "E", "I")):
        st = GameState(GameConfig(peuples=table))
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
    ancien = GameState(GameConfig(peuples=MHIE, clairiere=True))
    ancien.tiles[tapir].status = STATUS_ACTIF
    assert lire_la_veillee(ancien.config, ancien.tiles.values()).d_office == frozenset()


@pytest.mark.parametrize(
    ("bot", "objectif", "graines"),
    [
        ("B3_ATTENTIF", ObjectiveMode.TRIOMPHE_PRIORITAIRE, (1, 2, 4, 5)),
        ("B4_EXPERT", ObjectiveMode.EQUILIBRE, (1, 2)),
    ],
)
def test_les_deux_familles_savent_declencher_l_eveil_sous_la_regle(
    bot: str, objectif: ObjectiveMode, graines: tuple[int, ...]
) -> None:
    for graine in graines:
        st = GameState(GameConfig(peuples=MRO, clairiere=True))
        resultat = play_game(
            st,
            GameScenario.generate(graine),
            make_agent(bot, bot_seed=graine, objective=objectif),
            check_invariants=True,
        )
        assert resultat.outcome == OUTCOME_TRIOMPHE_EVEIL and resultat.tour_fin <= 6
        assert st.veillee_formee()
