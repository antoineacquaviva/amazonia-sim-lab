"""Tests des tables à projet (`bots/surcouches.py`) : recettes de contrôle du mini-plateau des fins anticipées."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import AGENT_KINDS, make_agent
from bots.routines_externes import RoutineAgent
from bots.surcouches import (
    _NIDS_A_OUBLIS,
    _ORDRE_REVES,
    SURCOUCHE_KINDS,
    SURCOUCHES,
    SurcoucheEveil,
    SurcoucheReves,
)
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    play_game,
)
from engine.catalog import CATALOG_30_TILES

ROOT = Path(__file__).resolve().parent.parent

_MINI: dict[str, Any] = {
    "tenir_coute_que_coute": False,
    "coups_d_eclat": False,
    "harpie_une_proie": True,
    "piege_sur_demande": True,
    "protection_gardien": True,
    "jeton_special": True,
    "pions_oubli": (1, 1, 1, 1, 1, 0),
    "mini_plateau": True,
}


def _cfg(peuples: tuple[str, ...], *, mini: bool = True) -> GameConfig:
    if mini:
        return GameConfig(
            peuples=peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=None,
            **_MINI,
        )
    return GameConfig(peuples=peuples, difficulty="NORMAL", ruleset_profile=RULESET_PROFILE_CANDIDAT, central_card_override="AUTO")


def _jouer(code: str, peuples: tuple[str, ...], sc_seed: int, *, mini: bool = True) -> tuple[GameState, Counter[str]]:
    st = GameState(_cfg(peuples, mini=mini), record_journal=True)
    play_game(st, GameScenario.generate(sc_seed), make_agent(code, bot_seed=11), check_invariants=True)
    assert st.fact_journal is not None
    return st, Counter(str(op["action"]) for op in st.fact_journal.to_dict()["operations"])


def test_aucun_numero_de_carte_dans_le_module() -> None:
    src = (ROOT / "bots" / "surcouches.py").read_text(encoding="utf-8")
    assert re.search(r"#\d\d", src) is None


def test_registre_des_tables_a_projet() -> None:
    assert set(SURCOUCHE_KINDS) <= set(AGENT_KINDS)
    assert len({SURCOUCHES[k][3] for k in SURCOUCHE_KINDS}) == len(SURCOUCHE_KINDS)
    for code in SURCOUCHE_KINDS:
        base, reves, eveil, _nom = SURCOUCHES[code]
        assert base in AGENT_KINDS and base not in SURCOUCHE_KINDS and (reves or eveil)
    ag = make_agent("S_REVES_COMPLET", bot_seed=3)
    assert isinstance(ag, SurcoucheReves) and isinstance(ag.base, RoutineAgent)
    assert ag.base.spec.code == "C_APPEL_PIEGE" and ag.gestes == frozenset("DBWPHN")
    ev = make_agent("S_EVEIL", bot_seed=3)
    assert isinstance(ev, SurcoucheEveil) and ev.gardiens_max == 2
    # Ce que la surcouche ne redéfinit pas revient au joueur de base
    assert ag.decisions_non_retrouvees == 0


def test_cartes_de_la_recette_reconnues_par_leur_lien() -> None:
    assert [CATALOG_30_TILES[t].famille for t in _ORDRE_REVES] == ["REVE"] * 10
    assert len(set(_ORDRE_REVES)) == 10
    tetes = [(CATALOG_30_TILES[t].gouverneur, CATALOG_30_TILES[t].voisin) for t in _ORDRE_REVES[:4]]
    assert tetes == [("HUMAINS", "ENTITES"), ("ENTITES", "OISEAUX"), ("ENTITES", "HUMAINS"), ("HUMAINS", "OISEAUX")]
    assert [int(t[1:]) for t in _ORDRE_REVES[4:]] == sorted(int(t[1:]) for t in _ORDRE_REVES[4:])
    assert [CATALOG_30_TILES[t].famille for t in _NIDS_A_OUBLIS] == ["NID", "NID"]


@pytest.mark.parametrize("code", SURCOUCHE_KINDS)
def test_tables_a_projet_de_3j_a_6j(code: str) -> None:
    """Chaque table à projet joue de 3J à 6J sous le mini-plateau, et sous le candidat d'origine, sans geste illégal."""
    for n_players in (3, 4, 5, 6):
        circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players)
        st, _g = _jouer(code, circle.peuples, 5500 + n_players)
        assert audit_invariants(st) == []
        assert st.fact_journal is not None
        rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
    circle4 = next(c for c in ALL_197_CIRCLES if c.n_players == 4)
    st, _g = _jouer(code, circle4.peuples, 5504, mini=False)
    assert audit_invariants(st) == []


@pytest.mark.parametrize("code", SURCOUCHE_KINDS)
def test_tables_a_projet_symetrie_chirale_et_rotative(code: str) -> None:
    """Invariance stricte sur cercle direct, miroir et rotations, à quatre et à cinq joueurs."""
    for n_players in (4, 5):
        cid = next(
            c.circle_id
            for c in ALL_197_CIRCLES
            if c.n_players == n_players and "HUMAINS" in c.peuples and "MAMMIFERES" in c.peuples
        )
        direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
        issues: list[tuple[int, str, int, tuple[int, ...]]] = []
        for orient in (direct, miroir, direct[1:] + direct[:1], direct[2:] + direct[:2]):
            st = GameState(_cfg(orient))
            res = play_game(st, GameScenario.generate(7700 + n_players), make_agent(code, bot_seed=777), check_invariants=True)
            par_peuple = tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient))
            issues.append((res.tour_fin, res.outcome, res.score_final, par_peuple))
        assert issues[0] == issues[1] == issues[2] == issues[3], (code, n_players, issues)


def test_la_recette_de_reves_batit_des_reves_et_oublie() -> None:
    reves = oublis = 0
    cercle = next(c for c in ALL_197_CIRCLES if c.n_players == 5 and "HUMAINS" in c.peuples and "ENTITES" in c.peuples)
    for sc_seed in (4242, 4243, 4244):
        st, gestes = _jouer("S_REVES_COMPLET", cercle.peuples, sc_seed)
        reves += sum(
            1 for t in st.tiles.values() if CATALOG_30_TILES[t.tile_id].famille == "REVE" and t.status != "A_CONSTRUIRE"
        )
        oublis += gestes["PION_OUBLI"]
    assert reves >= 6 and oublis >= 6


def test_la_table_qui_vise_l_eveil_prend_et_joue_des_jetons() -> None:
    pris = poses = 0
    cercle = next(c for c in ALL_197_CIRCLES if c.n_players == 4 and "MAMMIFERES" in c.peuples and "REPTILES" in c.peuples)
    for sc_seed in (4242, 4243, 4244):
        st, gestes = _jouer("S_EVEIL", cercle.peuples, sc_seed)
        batis = [t for t in st.tiles.values() if CATALOG_30_TILES[t.tile_id].famille == "GARDIEN" and t.status != "A_CONSTRUIRE"]
        assert len(batis) >= 1
        pris += gestes["JETON_PRIS"]
        poses += gestes["POSE_VAGUE1_JETON"] + gestes["POSE_VAGUE2_JETON"]
    assert pris >= 3 and poses >= 3
