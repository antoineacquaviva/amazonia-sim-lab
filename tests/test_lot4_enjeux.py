"""Lot 4 : enjeu des décisions (campaigns/enjeux.py, scripts/labo.py enjeux)."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from campaigns import labo
from campaigns.enjeux import (
    SCHEMA,
    TYPES,
    Perturbe,
    _jouer,
    enjeux_des_decisions,
    render_enjeux,
)
from engine.assises import ALL_197_CIRCLES
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState
from scripts.labo import main as labo_main
from scripts.tir import valider_commande


def _seul(cercle: Any, diff: str, graine: int, bot: int, kind: str) -> int:
    etat = GameState(GameConfig(peuples=cercle.peuples, difficulty=diff))
    return play_game(etat, GameScenario.generate(graine), make_agent(kind, bot_seed=bot), check_invariants=False).score_final


def test_sans_perturbation_la_partie_est_celle_du_bot() -> None:
    """L'enveloppe relaie toutes les décisions, crochet de 2e vague compris."""
    for i, cercle in enumerate(ALL_197_CIRCLES[5::45]):
        diff = ("NORMAL", "DIFFICILE")[i % 2]
        graine, bot = 6100 + i, 6200 + i
        for kind in ("B2_FAMILIAL", "B3_ATTENTIF", "B4_EXPERT") if i < 2 else ("B2_FAMILIAL", "B3_ATTENTIF"):
            score, decisions, dernier_tour = _jouer((cercle.circle_id, diff, graine, bot, kind, (), (), ()))
            assert score == _seul(cercle, diff, graine, bot, kind), (cercle.key, kind)
            assert 1 <= dernier_tour <= 7
            assert len(decisions) == len(TYPES) and decisions[TYPES.index("VAGUE1")] > 0
            # Viser un tour qui n'existe pas ne change rien non plus
            assert _jouer((cercle.circle_id, diff, graine, bot, kind, TYPES, (8,), ()))[0] == score


def test_tout_au_hasard_est_la_partie_du_bot_uniforme() -> None:
    for i, cercle in enumerate(ALL_197_CIRCLES[2::60]):
        diff = ("NORMAL", "DIFFICILE")[i % 2]
        graine, bot = 6300 + i, 6400 + i
        score, _decisions, _fin = _jouer((cercle.circle_id, diff, graine, bot, "B3_ATTENTIF", TYPES, (), ()))
        assert score == _seul(cercle, diff, graine, bot, "B0_UNIFORME"), cercle.key


def test_une_pose_tiree_au_hasard_est_definitive() -> None:
    cercle = ALL_197_CIRCLES[0]
    obs = GameState(GameConfig(peuples=cercle.peuples)).make_observation(0)
    bot: Any = make_agent("B3_ATTENTIF", bot_seed=1)
    hasard = make_agent("B0_UNIFORME", bot_seed=1)
    action = ("FORET", 0, 1, False)
    assert Perturbe(bot, hasard, ("VAGUE2",)).choose_wave2_lock(obs, action, (action, ("PASSER",))) is True
    # Hors des décisions visées, le crochet du bot décide
    libre = Perturbe(bot, hasard, ("VAGUE1",))
    assert libre.choose_wave2_lock(obs, action, (action,)) is bot.choose_wave2_lock(obs, action, (action,))


def _petit(**kw: Any) -> dict[str, Any]:
    args: dict[str, Any] = {"blocs": 16, "n_players": (3,), "difficulties": ("NORMAL",), "workers": 1, "budget_s": 60.0}
    args.update(kw)
    return enjeux_des_decisions(**args)


def test_petit_plan_complet_et_deterministe() -> None:
    un = _petit()
    assert un["schema"] == SCHEMA and un["plan"]["blocs"] == 16 and un["plan"]["parties_par_bloc"] == 1 + 6 + 7 + 1
    assert un["tracabilite"]["parties"] == 16 * 15
    deux = _petit(workers=2)
    for cle in ("par_type", "par_tour", "tout_au_hasard", "score_de_base_arbres"):
        assert un[cle] == deux[cle], cle
    assert set(un["par_type"]) == set(TYPES) and set(un["par_tour"]) == {str(t) for t in range(1, 8)}
    # L'ordre de résolution est automatique dans le jeu par défaut : aucune décision réelle, aucune perte
    ordre = un["par_type"]["ORDRE"]
    assert ordre["decisions_par_partie"] == 0.0 and ordre["parties_changees_pct"] == 0.0
    assert ordre["perte_arbres"]["valeur"] == 0.0 and ordre["perte_par_decision_arbres"] is None
    assert un["par_type"]["VAGUE2"]["perte_arbres"]["valeur"] > 0.0
    assert un["tout_au_hasard"]["perte_arbres"]["valeur"] > 0.0
    texte = render_enjeux(un)
    for attendu in ("Enjeu des décisions, bot B3_ATTENTIF : 16 blocs", "2e pose", "Toutes les décisions d'un seul tour au hasard", "Tout au hasard"):
        assert attendu in texte, attendu


def test_budget_garde_fous_et_commande(capsys: pytest.CaptureFixture[str]) -> None:
    court = _petit(blocs=20, budget_s=0.0)
    assert court["plan"]["arret"] == "BUDGET_DE_TEMPS" and court["plan"]["blocs"] == 16 < court["plan"]["blocs_demandes"] == 20
    for mauvais in ({"bot": "B9_ABSENT"}, {"blocs": 1}, {"options": labo.parse_overrides(["difficulty=NORMAL"])}):
        with pytest.raises(ValueError):
            _petit(**mauvais)
    code = labo_main(["enjeux", "--blocs", "16", "--joueurs", "3", "--difficulte", "NORMAL", "--workers", "1"])
    sortie = capsys.readouterr().out
    assert code == 0 and "Enjeu des décisions" in sortie and "1re pose" in sortie
    assert labo_main(["enjeux", "--budget-s", "500"]) == 2
    assert valider_commande(["enjeux", "--bot", "B4_EXPERT", "--blocs", "96", "--budget-s", "3000"])[0] == "enjeux"


class _Espion:
    """Joueur au hasard qui note à quelle vague et à quel tour on le consulte."""

    def __init__(self, graine: int) -> None:
        self.hasard = make_agent("B0_UNIFORME", bot_seed=graine)
        self.vagues: list[int] = []
        self.tours: set[int] = set()

    def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
        self.vagues.append(wave)
        self.tours.add(obs.tour)
        return self.hasard.choose_wave_action(obs, legal_actions, wave=wave)

    def __getattr__(self, nom: str) -> Any:
        return getattr(self.hasard, nom)


def _partie_espionnee(types: tuple[str, ...], tours: tuple[int, ...]) -> _Espion:
    cercle = ALL_197_CIRCLES[60]
    etat = GameState(GameConfig(peuples=cercle.peuples, difficulty="NORMAL", disable_triomphe=True))
    espion = _Espion(11)
    agent = Perturbe(make_agent("B3_ATTENTIF", bot_seed=12), espion, types, tours)  # type: ignore[arg-type]
    play_game(etat, GameScenario.generate(13), agent, check_invariants=False)
    return espion


def test_la_pose_visee_est_la_bonne_vague_et_le_tour_vise_est_le_seul() -> None:
    """« 1re pose » ne tire au hasard que la 1re vague, « 2e pose » que la 2e ; un tour visé, que ce tour."""
    assert set(_partie_espionnee(("VAGUE1",), ()).vagues) == {1}
    assert set(_partie_espionnee(("VAGUE2",), ()).vagues) == {2}
    assert _partie_espionnee(TYPES, (3,)).tours == {3}
    assert _partie_espionnee(TYPES, ()).tours == {1, 2, 3, 4, 5, 6, 7}


def test_chaque_perte_est_rangee_sous_son_type_et_sous_son_tour(monkeypatch: pytest.MonkeyPatch) -> None:
    """Avec des parties de synthèse, la perte de chaque type et de chaque tour se retrouve à sa place."""
    from campaigns import enjeux as module

    def faux(tache: Any) -> tuple[int, tuple[int, ...], int]:
        _cid, _diff, g_tirage, _g_bot, _kind, types, tours, _options = tache
        dernier_tour = 5 if g_tirage % 2 else 7  # une partie sur deux finit au Tour 5
        if not types:
            perte = 0
        elif tours:
            perte = tours[0] if tours[0] <= dernier_tour else 0  # un tour jamais atteint ne coûte rien
        elif len(types) == 1:
            perte = 10 + TYPES.index(types[0])
        else:
            perte = 40
        return (100 - perte, tuple(range(1, len(TYPES) + 1)), dernier_tour)

    monkeypatch.setattr(module, "_jouer", faux)
    res = enjeux_des_decisions(blocs=16, workers=1, n_players=(3, 4), budget_s=60.0)
    for k, t in enumerate(TYPES):
        assert res["par_type"][t]["perte_arbres"]["valeur"] == 10 + k
        assert res["par_type"][t]["decisions_par_partie"] == k + 1
    assert res["tout_au_hasard"]["perte_arbres"]["valeur"] == 40
    for tour in (1, 2, 3, 4, 5):
        f = res["par_tour"][str(tour)]
        assert f["perte_arbres"]["valeur"] == tour and f["parties_qui_atteignent_ce_tour_pct"] == 100.0
        assert f["perte_si_atteint_arbres"]["valeur"] == tour
    for tour in (6, 7):
        f = res["par_tour"][str(tour)]
        # La moitié des parties finit au Tour 5 : la moyenne sur tous les blocs divise la perte par deux
        assert f["parties_qui_atteignent_ce_tour_pct"] == 50.0
        assert f["perte_arbres"]["valeur"] == tour / 2 and f["perte_si_atteint_arbres"]["valeur"] == tour
    texte = render_enjeux(res)
    assert "T7 7.0 (50 %)" in texte and "+" not in texte.split("Traçabilité")[0].split("type de décision")[1]
