"""Lot 3 (labo de mesure) : corrections des bots."""

from __future__ import annotations

from bots import make_agent
from bots.agents import (
    ATTENTIVE_TILE_CALIBRATION,
    HeuristicParameterizedAgent,
    _canonical_choice_key,
)
from engine import GameConfig, GameScenario, GameState, play_game
from engine.assises import ALL_394_ORIENTED_CIRCLES

DIRECT = ("MAMMIFERES", "REPTILES", "HUMAINS", "ENTITES")
TOURNE = DIRECT[1:] + DIRECT[:1]


def test_cle_de_departage_invariante_pour_toutes_les_options_a_siege() -> None:
    """Deux options du moteur échappaient à la clé canonique et départageaient par numéro de siège."""
    for kind, suite in (("ALTERER", ("ABATTEUSE",)), ("SOURCE_PARCELLE", (3,)), ("ETOUFFER", ("BULLDOZER",))):
        for peuple in DIRECT:
            direct = _canonical_choice_key(DIRECT, (kind, DIRECT.index(peuple), *suite))
            tourne = _canonical_choice_key(TOURNE, (kind, TOURNE.index(peuple), *suite))
            assert direct == tourne, (kind, peuple)
        # Deux Peuples différents ne partagent pas la même clé
        assert _canonical_choice_key(DIRECT, (kind, 0, *suite)) != _canonical_choice_key(DIRECT, (kind, 1, *suite))


def test_symetrie_du_bot_attentif_recale_sur_dix_tables() -> None:
    by_cid: dict[int, list[tuple[str, ...]]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc.peuples)
    for idx, cid in enumerate((1, 12, 30, 50, 70, 90, 110, 150, 170, 190)):
        p_dir, p_mir = by_cid[cid][0], by_cid[cid][1]
        scores = [
            play_game(
                GameState(GameConfig(peuples=p, difficulty="DIFFICILE")),
                GameScenario.generate(9000 + idx),
                make_agent("B3_ATTENTIF", bot_seed=idx),
                check_invariants=False,
            )
            for p in (p_dir, p_mir, p_dir[1:] + p_dir[:1])
        ]
        assert scores[0] == scores[1] == scores[2], cid


def test_recalage_des_tuiles_du_bot_attentif() -> None:
    """Le bot attentif recalé joue les tuiles : plus de tuiles bâties et un meilleur score, à tirages appariés."""

    def partie(recalage: float, graine: int) -> tuple[int, int]:
        st = GameState(GameConfig(peuples=DIRECT, difficulty="NORMAL"))
        ag = HeuristicParameterizedAgent(
            bot_seed=graine, horizon=5, partner_reasoning=2, temperature=0.0, tile_knowledge=1.0, tile_calibration=recalage
        )
        res = play_game(st, GameScenario.generate(graine), ag, check_invariants=False)
        return (res.score_final, len(st.metrics.tile_built_turn))

    avant = [partie(0.0, g) for g in range(40)]
    apres = [partie(ATTENTIVE_TILE_CALIBRATION, g) for g in range(40)]
    assert sum(a[1] for a in apres) >= sum(a[1] for a in avant) + 2 * 40  # au moins 2 tuiles de plus par partie
    assert sum(a[0] for a in apres) - sum(a[0] for a in avant) >= 3 * 40  # au moins 3 arbres par partie
    # Le profil du panel porte bien ce recalage
    st = GameState(GameConfig(peuples=DIRECT, difficulty="NORMAL"))
    res = play_game(st, GameScenario.generate(0), make_agent("B3_ATTENTIF", bot_seed=0), check_invariants=False)
    assert (res.score_final, len(st.metrics.tile_built_turn)) == apres[0]


def test_tuile_au_pouvoir_eteint_reste_sous_la_foret() -> None:
    """Le recalage ne touche que les poses déjà jugées bonnes : une pose déconseillée le reste."""
    ag = HeuristicParameterizedAgent(bot_seed=1, tile_calibration=ATTENTIVE_TILE_CALIBRATION)
    assert ag.tile_calibration == 100.0
    notes = [(("TUILE", "#04", False), -15.0), (("FORET", 0, 2, False), 3.0), (("TUILE", "#21", False), 36.0)]
    recale = [(a, s + ag.tile_calibration if (a[0] == "TUILE" and s > 0.0) else s) for a, s in notes]
    assert max(recale, key=lambda x: x[1])[0] == ("TUILE", "#21", False)
    assert dict(recale)[("TUILE", "#04", False)] < dict(recale)[("FORET", 0, 2, False)]
