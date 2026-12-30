"""Tests de la bibliothèque isolée des 6 routines réflexes Marche 3bis (`A1..A6`)."""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import AUTOMATE_KINDS, MixedTeamAgent, make_agent
from bots.automates import A6CoinDeNappeAgent
from bots.famille3 import RolloutAgent
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    assert_assaut_pauses_valid,
    audit_invariants,
    play_game,
)
from engine.core import make_decision_observation
from engine.state import DecisionRequest

ROOT = Path(__file__).resolve().parent.parent


def test_hygiene_ast_et_etancheite_automates() -> None:
    """Zéro identifiant de tuile `#NN` (même en commentaire) et zéro import interdit."""
    src_path = ROOT / "bots" / "automates.py"
    src = src_path.read_text(encoding="utf-8")
    assert re.search(r"#\d\d", src) is None, "Littéral #NN interdit dans bots/automates.py"
    tree = ast.parse(src, filename=src_path.as_posix())
    forbidden = ("bots.valuation", "bots.search", "bots.famille3", "valuation", "search", "famille3")
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            for f in forbidden:
                assert not node.module.startswith(f), f"Import interdit : {node.module}"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                for f in forbidden:
                    assert not alias.name.startswith(f), f"Import interdit : {alias.name}"
    assert len(AUTOMATE_KINDS) == 6


@pytest.mark.parametrize("kind", AUTOMATE_KINDS)
def test_automates_tables_homogenes_3j_a_6j(kind: str) -> None:
    """Chaque routine `A1..A6` joue sans erreur de 3J à 6J avec invariants et M0.1 propres."""
    for n_players in (3, 4, 5, 6):
        circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players)
        cfg = GameConfig(
            peuples=circle.peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="AUTO",
        )
        st = GameState(cfg, record_journal=True)
        ag = make_agent(kind, bot_seed=100 + n_players)
        res = play_game(st, GameScenario.generate(5500 + n_players), ag, check_invariants=True)
        assert res.tour_fin >= 1
        assert audit_invariants(st) == []
        assert_assaut_pauses_valid(st)
        assert st.fact_journal is not None
        rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
        assert rep.ok_details and not rep.detail_errors


@pytest.mark.parametrize("kind", AUTOMATE_KINDS)
def test_automates_tables_mixtes_avec_b6_rollout(kind: str) -> None:
    """Chaque routine cohabite avec `B6_ROLLOUT` (`check_invariants=True`, `dnr == 0`)."""
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3)
    cfg = GameConfig(
        peuples=circle.peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="AUTO",
    )
    b6 = make_agent("B6_ROLLOUT", bot_seed=202)
    auto = make_agent(kind, bot_seed=203)
    assert isinstance(b6, RolloutAgent)
    team = MixedTeamAgent(
        agents_by_seat={0: auto, 1: b6, 2: b6},
        default_agent=b6,
    )
    st = GameState(cfg, record_journal=True)
    res = play_game(st, GameScenario.generate(6601), team, check_invariants=True)
    assert res.tour_fin >= 1
    assert audit_invariants(st) == []
    assert_assaut_pauses_valid(st)
    assert b6.decisions_non_retrouvees == 0
    assert st.fact_journal is not None
    rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
    assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
    assert rep.ok_details and not rep.detail_errors


@pytest.mark.parametrize("kind", AUTOMATE_KINDS)
def test_automates_symetrie_chirale_et_rotative(kind: str) -> None:
    """Invariance stricte 0.000 sur cercle direct, miroir et rotation pour `A1..A6`."""
    cid = next(c.circle_id for c in ALL_197_CIRCLES if c.n_players == 4)
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
    rot1 = direct[1:] + direct[:1]
    outcomes: list[tuple[int, str, int, tuple[int, ...]]] = []
    for orient in (direct, miroir, rot1):
        cfg = GameConfig(
            peuples=orient,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="AUTO",
        )
        st = GameState(cfg)
        ag = make_agent(kind, bot_seed=777)
        res = play_game(st, GameScenario.generate(7700), ag, check_invariants=True)
        by_peuple = tuple(
            st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient)
        )
        outcomes.append((res.tour_fin, res.outcome, res.score_final, by_peuple))
    assert outcomes[0] == outcomes[1] == outcomes[2], (kind, outcomes)


def test_a6_en_reflexion_et_confirmation_repli() -> None:
    """Vérifie que `A6_COIN_DE_NAPPE` pose en `EN_REFLEXION` et applique les 3 cas de confirmation."""
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 4)
    cfg = GameConfig(
        peuples=circle.peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="AUTO",
    )
    st = GameState(cfg)
    chantiers = [tid for tid, ts in st.tiles.items() if ts.status == STATUS_A_CONSTRUIRE]
    assert len(chantiers) >= 2
    t_own, t_ally = chantiers[0], chantiers[1]
    a6 = A6CoinDeNappeAgent(bot_seed=42)

    legal = (
        ("FORET", 0, 5, False),
        ("FORET", 0, 3, False),
        ("TUILE", t_own, False),
        ("TUILE", t_ally, False),
    )

    def _obs(tentative: tuple[tuple[int, tuple[object, ...]], ...], locked: tuple[int, ...]) -> PlayerObservation:
        req = DecisionRequest(
            request_id=1,
            seat=0,
            kind="WAVE2_CONFIRM" if tentative else "WAVE2",
            etape="2_POSE",
            context="CAND_VAGUE2_CONFIRM" if tentative else "CAND_VAGUE2",
            moment="VAGUE2_CONFIRM" if tentative else "VAGUE2",
            options=legal,
            wave=2,
            tentative_wave2=tentative,
            wave2_locked_seats=locked,
        )
        return make_decision_observation(st, req)

    # 1) Pose sur chantier -> EN_REFLEXION (lock == False)
    obs_init = _obs((), ())
    assert a6.choose_wave2_lock(obs_init, ("TUILE", t_own, False), legal) is False

    # 2) Confirmation cas A : chantier réunit >= 2 bâtisseurs -> confirme dessus
    obs_2 = _obs(((0, ("TUILE", t_own, False)), (1, ("TUILE", t_own, False))), ())
    assert a6.choose_wave_action(obs_2, legal, wave=2) == ("TUILE", t_own, False)

    # 3) Confirmation cas B : seul (1/2) mais chantier voisin a 1 bâtisseur DEFINITIF -> rallie
    obs_ally = _obs(((0, ("TUILE", t_own, False)), (1, ("TUILE", t_ally, False))), (1,))
    assert a6.choose_wave_action(obs_ally, legal, wave=2) == ("TUILE", t_ally, False)

    # 4) Confirmation cas C : seul (1/2) et aucun DEFINITIF voisin -> repli en forêt
    obs_solo = _obs(((0, ("TUILE", t_own, False)),), ())
    act_solo = a6.choose_wave_action(obs_solo, legal, wave=2)
    assert act_solo[0] == "FORET"
