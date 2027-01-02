"""Joueurs à projet (`bots/projet.py`) : cloisonnement, étanchéité, plan commun, symétrie, pions Oubli."""

from __future__ import annotations

import ast
import re
from dataclasses import replace as dataclass_replace
from pathlib import Path
from typing import Any

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import AGENT_KINDS, make_agent
from bots.famille3 import _etat_de_base
from bots.projet import (
    _GARDIEN_A_OUBLIS,
    _NIDS_A_OUBLIS,
    _ORDRE_REVES,
    _REVE_QUI_ATTIRE,
    _REVE_QUI_GLISSE,
    CONDUITES,
    PLAN_EVEIL,
    PLAN_SOMMEIL,
    PROFILS_PROJET,
    PROJET_KINDS,
    JoueurProjet,
    TableProjet,
    _table_projet,
)
from campaigns.temoins import _OTHER_KINDS
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    Action,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    list_legal_wave_actions,
    play_game,
    resolve_wave_simultaneous,
)
from engine.catalog import CATALOG_30_TILES
from engine.core import play_from_cursor
from engine.state import STATUS_ACTIF
from tests.test_famille3_bots import _autre_tirage_cache
from tests.test_surcouches import _MINI

RACINE = Path(__file__).resolve().parent.parent
SECS = ("B7_SOMMEIL_SEC", "B7_EVEIL_SEC")


def _cfg(peuples: tuple[str, ...], **extra: Any) -> GameConfig:
    return GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
        **{**_MINI, **extra},
    )


def _cercle(n: int, *avec: str) -> tuple[str, ...]:
    return next(c.peuples for c in ALL_197_CIRCLES if c.n_players == n and all(p in c.peuples for p in avec))


def test_cloisonnement_et_cartes_reconnues_par_leur_lien() -> None:
    """Aucun numéro de Carte, et rien d'autre que le moteur et le joueur par anticipation."""
    src = (RACINE / "bots" / "projet.py").read_text(encoding="utf-8")
    assert re.search(r"#\d\d", src) is None
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] in ("bots", "campaigns", "analysis"):
            assert node.module in ("bots.famille3", "bots.presages"), node.module
    assert [CATALOG_30_TILES[t].famille for t in _ORDRE_REVES] == ["REVE"] * 10 and len(set(_ORDRE_REVES)) == 10
    assert _REVE_QUI_ATTIRE is not None and _REVE_QUI_GLISSE is not None and _GARDIEN_A_OUBLIS is not None
    assert CATALOG_30_TILES[_GARDIEN_A_OUBLIS].famille == "GARDIEN"
    assert [CATALOG_30_TILES[t].famille for t in _NIDS_A_OUBLIS] == ["NID", "NID"]


def test_inscription_au_panel_sans_toucher_aux_temoins() -> None:
    assert set(PROJET_KINDS) <= set(AGENT_KINDS)
    assert not set(PROJET_KINDS) & set(_OTHER_KINDS)
    for kind, (plans, budget) in PROFILS_PROJET.items():
        ag = make_agent(kind, bot_seed=5)
        assert isinstance(ag, JoueurProjet) and ag.plans == plans and ag.budget == budget
        assert set(plans) <= set(CONDUITES)
    with pytest.raises(ValueError, match="Plans inconnus"):
        JoueurProjet(1, plans=("AUTRE",))


def test_hors_du_jeu_candidat_le_joueur_a_projet_joue_comme_b6() -> None:
    """Sur v1.0-rc5, aucune habitude de table ne s'applique : mêmes coups, même score que `B6_ROLLOUT`."""
    peuples = _cercle(3, "OISEAUX", "HUMAINS")
    scores = []
    for kind in ("B6_ROLLOUT", "B7_CHOIX"):
        st = GameState(GameConfig(peuples=peuples, difficulty="NORMAL"))
        res = play_game(st, GameScenario.generate(4242), make_agent(kind, bot_seed=6), check_invariants=True)
        scores.append((res.outcome, res.tour_fin, res.score_final, tuple(r.total_arbres() for r in st.rayons)))
    assert scores[0] == scores[1]


@pytest.mark.parametrize("kind", SECS)
def test_conduites_seules_de_3j_a_6j(kind: str) -> None:
    """Le plan joué par habitude : aucun coup illégal, invariants et journal propres, à toutes les tailles."""
    gestes: dict[str, int] = {}
    for n in (3, 4, 5, 6):
        st = GameState(_cfg(_cercle(n, "HUMAINS", "MAMMIFERES")), record_journal=True)
        play_game(st, GameScenario.generate(5500 + n), make_agent(kind, bot_seed=3), check_invariants=True)
        assert audit_invariants(st) == []
        assert st.fact_journal is not None
        journal = st.fact_journal.to_dict()
        rep, _ = validate_fact_journal(journal, strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
        for op in journal["operations"]:
            gestes[op["action"]] = gestes.get(op["action"], 0) + 1
    assert gestes.get("PION_OUBLI", 0) >= 6
    if kind == "B7_EVEIL_SEC":
        assert gestes.get("JETON_PRIS", 0) >= 4 and gestes.get("JETON_PARE", 0) >= 3


@pytest.mark.parametrize(("kind", "tailles"), [("B7_SOMMEIL_SEC", (4, 5)), ("B7_EVEIL_SEC", (4, 5)), ("B7_CHOIX", (3,))])
def test_symetrie_chirale_et_rotative(kind: str, tailles: tuple[int, ...]) -> None:
    for n in tailles:
        cid = next(
            c.circle_id for c in ALL_197_CIRCLES if c.n_players == n and "OISEAUX" in c.peuples and "HUMAINS" in c.peuples
        )
        direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
        issues = []
        for orient in (direct, miroir, direct[1:] + direct[:1]):
            st = GameState(_cfg(orient))
            ag = make_agent(kind, bot_seed=777)
            res = play_game(st, GameScenario.generate(7700 + n), ag, check_invariants=False)
            assert isinstance(ag, JoueurProjet) and ag.decisions_non_retrouvees == 0
            par_peuple = tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient))
            issues.append((res.tour_fin, res.outcome, res.score_final, par_peuple))
        assert issues[0] == issues[1] == issues[2], (kind, n, issues)


def _au_tour(peuples: tuple[str, ...], tour: int, graine: int) -> GameState:
    """Une vraie partie arrêtée à l'ouverture de la 1re vague du tour demandé."""
    st = GameState(_cfg(peuples, sans_arret_presage=True))
    ag = make_agent("B7_EVEIL_SEC", bot_seed=1)
    sc = GameScenario.generate(graine)
    while True:
        play_from_cursor(st, ag, sc, stop_at_stage="CAND_STEP2_INIT")
        if st.tour >= tour:
            return st
        play_from_cursor(st, ag, sc, stop_at_stage="CAND_STEP4_CHECK_STOP")


def test_toute_la_table_choisit_le_meme_plan_sans_se_parler() -> None:
    """Chaque siège, avec son propre tirage caché, arrive au même plan ; et ce plan ne dépend d'aucun tirage caché."""
    for n, tour in ((4, 1), (5, 2)):
        st = _au_tour(_cercle(n, "HUMAINS", "OISEAUX"), tour, 9100 + n)
        st.wave = 1
        plans = set()
        for moi in st.config.universal_seats:
            for variante in (st, _autre_tirage_cache(st, moi, 300 + moi)):
                ag = JoueurProjet(11)
                obs = variante.make_observation(moi)
                table = _table_projet(obs.config)
                plans.add(ag.plan_du_tour(obs, table, _etat_de_base(obs, table)))
        assert len(plans) == 1 and plans <= {PLAN_SOMMEIL, PLAN_EVEIL}


def test_etancheite_a_l_information_cachee() -> None:
    """Tirages cachés des partenaires changés, observation identique : même décision, dans les deux vagues."""
    examens = 0
    for n, tour in ((3, 2), (4, 3)):
        st = _au_tour(_cercle(n, "HUMAINS", "ENTITES"), tour, 8800 + n)
        st.etape = "2_POSE"
        st.wave1_available = [st.hands[s] >= 1 for s in range(n)]
        st.wave2_available = [st.hands[s] >= 2 for s in range(n)]
        st.wave = 1
        st.turn_cursor = None
        poses: dict[int, Action] = {}
        for vague in (1, 2):
            poses = {}
            for moi in st.config.universal_seats:
                if not (st.wave1_available if vague == 1 else st.wave2_available)[moi]:
                    continue
                legal = list_legal_wave_actions(st, moi, wave=vague)
                obs = st.make_observation(moi)
                ref = JoueurProjet(13).choose_wave_action(obs, legal, wave=vague)
                assert ref in legal
                st2 = _autre_tirage_cache(st, moi, 50 * n + 10 * vague + moi)
                obs2 = st2.make_observation(moi)
                assert obs2 == obs
                assert JoueurProjet(13).choose_wave_action(obs2, legal, wave=vague) == ref
                examens += 1
                poses[moi] = ref
            if vague == 1:
                resolve_wave_simultaneous(st, poses, wave=1)
                st.wave = 2
        provisoires = tuple((s, poses[s]) for s in st.config.universal_seats if s in poses)
        moi = provisoires[0][0]
        legal = list_legal_wave_actions(st, moi, wave=2)
        obs = dataclass_replace(st.make_observation(moi), tentative_wave2=provisoires)
        obs2 = dataclass_replace(_autre_tirage_cache(st, moi, 4000 + n).make_observation(moi), tentative_wave2=provisoires)
        assert obs2 == obs
        assert JoueurProjet(13).choose_wave_action(obs, legal, wave=2) == JoueurProjet(13).choose_wave_action(obs2, legal, wave=2)
        examens += 1
    assert examens >= 12


def test_le_joueur_a_projet_lit_les_pions_oubli() -> None:
    """Une case sans pion n'Oublie plus : le Combat annoncé y a lieu, même sous un Rêve servi par deux Défenseurs."""
    peuples = _cercle(4, "HUMAINS", "ENTITES")
    st = GameState(_cfg(peuples, pions_oubli=(0, 1, 0, 2, 0, 1)))
    table = _table_projet(st.config)
    assert isinstance(table, TableProjet)
    assert [table.case_d_oubli(st, c) for c in range(1, 7)] == [False, True, False, True, False, True]
    reve = next(t for t in table.reves if st.tiles[t].status == STATUS_A_CONSTRUIRE)
    ts = st.tiles[reve]
    ts.status = STATUS_ACTIF
    ts.occupants = [0, 1]
    ray = st.rayons[2]
    for case, attendu in ((2, False), (3, True)):
        ts.reve_col = case
        assert (table.combat(st, 2, ray.abatteuse.mtype, case) is not None) is attendu, case
    sans = GameState(_cfg(peuples, pions_oubli=None, mini_plateau=False))
    t2 = _table_projet(sans.config)
    assert [t2.case_d_oubli(sans, c) for c in range(1, 7)] == [True] * 5 + [False]
