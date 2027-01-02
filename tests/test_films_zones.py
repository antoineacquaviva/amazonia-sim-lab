"""Tests des films de zones (`campaigns/films_zones.py`) : le calcul hors ligne doit redonner les vraies fins."""

from __future__ import annotations

import json
from typing import Any

import pytest

from campaigns.films_zones import (
    deballer,
    emballer,
    film_du_journal,
    fins_ouvertes,
    frequences,
    rejouer_jauges,
    rejouer_zones,
)
from campaigns.marche2_candidat import derive_exploration_seeds, executer_marche2
from engine import (
    ALL_197_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    play_game,
)
from tests.test_surcouches import _MINI


def _jouer(peuples: tuple[str, ...], kind: str, graine: int, bot: int, **extra: Any) -> GameState:
    from bots import make_agent

    st = GameState(
        GameConfig(
            peuples=peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=None,
            continue_after_triomphe=False,
            **{**_MINI, **extra},
        ),
        record_journal=True,
    )
    play_game(st, GameScenario.generate(graine), make_agent(kind, bot_seed=bot), check_invariants=False)
    return st


@pytest.mark.parametrize(
    ("za", "zb", "ze", "zs"),
    [((3, 4, 5, 6), (5, 5, 5, 5), (2, 2, 2, 2), (5, 5, 5, 5)), ((4, 5, 6, 7), (4, 4, 4, 4), (3, 3, 3, 3), (4, 4, 4, 4))],
)
def test_le_film_redonne_les_vraies_fins(za: tuple[int, ...], zb: tuple[int, ...], ze: tuple[int, ...], zs: tuple[int, ...]) -> None:
    """Recettes aveugles aux zones : même issue et même tour, en vrai et hors ligne."""
    vues = 0
    for circle in ALL_197_CIRCLES[::9]:
        graine, bot = derive_exploration_seeds(20261229, circle.circle_id, "NAT", 0)
        for kind in ("S_REVES_COMPLET", "C_CHAINE_SOBRE"):
            pleine = _jouer(circle.peuples, kind, graine, bot, sans_arret_presage=True)
            assert pleine.fact_journal is not None
            film = film_du_journal(pleine.fact_journal.to_dict(), circle.circle_id)
            i = circle.n_players - 3
            issue, tour = rejouer_zones(film, za[i], zb[i], ze[i], zs[i])
            vraie = _jouer(circle.peuples, kind, graine, bot, zone_a=za, zone_b=zb, zone_eveil=ze, zone_sommeil=zs)
            assert vraie.result is not None
            attendu = str(vraie.result.outcome).removeprefix("TRIOMPHE_") if "TRIOMPHE" in str(vraie.result.outcome) else ""
            assert (issue, tour) == (attendu, int(vraie.result.tour_fin) if attendu else 7), (circle.peuples, kind)
            vues += bool(issue)
    assert vues >= 3


def test_le_film_redonne_les_vraies_fins_avec_une_limite_par_tour() -> None:
    limites = (7, 7, 6, 5, 4, 4)
    vues = 0
    for circle in ALL_197_CIRCLES[::9]:
        graine, bot = derive_exploration_seeds(20261229, circle.circle_id, "NAT", 0)
        pleine = _jouer(circle.peuples, "S_REVES_COMPLET", graine, bot, sans_arret_presage=True)
        assert pleine.fact_journal is not None
        film = film_du_journal(pleine.fact_journal.to_dict(), circle.circle_id)
        issue, tour = rejouer_zones(film, limites, 5, 2, 5)
        vraie = _jouer(circle.peuples, "S_REVES_COMPLET", graine, bot, zone_a_par_tour=limites)
        assert vraie.result is not None and vraie.fact_journal is not None
        assert vraie.fact_journal.to_dict()["meta"]["zone_a_par_tour"] == list(limites)
        attendu = str(vraie.result.outcome).removeprefix("TRIOMPHE_") if "TRIOMPHE" in str(vraie.result.outcome) else ""
        assert (issue, tour) == (attendu, int(vraie.result.tour_fin) if attendu else 7), circle.peuples
        vues += bool(issue)
    assert vues >= 2


@pytest.mark.parametrize(("maxi", "ze", "zs", "wj", "wp"), [(4, 14, 17, 1, 1), ((3, 5, 4, 3, 3, 3), 15, 17, 3, 2)])
def test_le_film_redonne_les_vraies_fins_avec_les_jauges(maxi: int | tuple[int, ...], ze: int, zs: int, wj: int, wp: int) -> None:
    vues = 0
    limites = (maxi,) * 6 if isinstance(maxi, int) else maxi
    for circle in ALL_197_CIRCLES[::9]:
        graine, bot = derive_exploration_seeds(20261229, circle.circle_id, "NAT", 0)
        for kind in ("S_REVES_COMPLET", "C_CHAINE_SOBRE"):
            pleine = _jouer(circle.peuples, kind, graine, bot, sans_arret_presage=True)
            assert pleine.fact_journal is not None
            film = film_du_journal(pleine.fact_journal.to_dict(), circle.circle_id)
            issue, tour = rejouer_jauges(film, maxi, ze, zs, wj, wp)
            vraie = _jouer(
                circle.peuples, kind, graine, bot, jauge_max=limites, poids_jeton=wj, poids_pion=wp,
                zone_eveil=(ze,) * 4, zone_sommeil=(zs,) * 4,
            )
            assert vraie.result is not None and vraie.fact_journal is not None
            assert vraie.fact_journal.to_dict()["meta"]["jauge_max"] == list(limites)
            attendu = str(vraie.result.outcome).removeprefix("TRIOMPHE_") if "TRIOMPHE" in str(vraie.result.outcome) else ""
            assert (issue, tour) == (attendu, int(vraie.result.tour_fin) if attendu else 7), (circle.peuples, kind)
            vues += bool(issue)
    assert vues >= 3


def test_fins_ouvertes_selon_les_peuples() -> None:
    assert fins_ouvertes(("MAMMIFERES", "INSECTES", "REPTILES")) == 1
    assert fins_ouvertes(("HUMAINS", "INSECTES", "ENTITES")) == 2
    assert fins_ouvertes(("HUMAINS", "OISEAUX", "ENTITES")) == 3


def test_volet_films_zones() -> None:
    cfg = {k: list(v) if isinstance(v, tuple) else v for k, v in _MINI.items()}
    res = executer_marche2(volet="films-zones", profils=("S_REVES_SIMPLE",), limite_cercles=8, workers=1, config_json=json.dumps(cfg))
    fs = res["synthese"]["films"]["S_REVES_SIMPLE"]
    films = deballer(fs["parties"])
    assert fs["n"] == len(films) == 8 and emballer(films) == fs["parties"]
    f = frequences(films, (3, 4, 5, 6), (5, 5, 5, 5), (2, 2, 2, 2), (5, 5, 5, 5))
    assert 0.0 <= f["fins"] <= 100.0 and set(f["par_taille"]) == {3, 4, 5, 6}
