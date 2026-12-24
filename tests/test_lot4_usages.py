"""Usage des pions (campaigns/usages.py) : la privation retire les coups visés, eux seuls, et chaque colonne est la bonne."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from campaigns.usages import (
    LIEUX,
    PRIVATIONS,
    SCHEMA,
    Prive,
    render_usages,
    usages_d_une_pose,
    usages_des_poses,
)
from engine.assises import ALL_197_CIRCLES, CircleSpec
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState
from scripts.labo import main as labo_main
from scripts.tir import valider_commande

_AVEC_TOUS = next(c for c in ALL_197_CIRCLES if c.n_players == 6)


class _Espion:
    """Bot attentif qui note les listes de coups qu'on lui présente, avec le Peuple, la vague et leurs usages."""

    def __init__(self, graine: int) -> None:
        self.bot = make_agent("B3_ATTENTIF", bot_seed=graine)
        self.vus: list[tuple[str, int, frozenset[str]]] = []
        self.accalmies: list[frozenset[str]] = []

    def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
        usages = frozenset(u for a in legal_actions for u in usages_d_une_pose(obs, a))
        self.vus.append((obs.observer_peuple, wave, usages))
        return self.bot.choose_wave_action(obs, legal_actions, wave=wave)

    def choose_accalmie_action(self, obs: Any, legal_actions: Any) -> Any:
        self.accalmies.append(frozenset(str(a[0]) for a in legal_actions))
        return self.bot.choose_accalmie_action(obs, legal_actions)

    def __getattr__(self, nom: str) -> Any:
        return getattr(self.bot, nom)


def _partie(
    interdits: tuple[tuple[str, str], ...], peuple: str = "", *, cercle: CircleSpec = _AVEC_TOUS, graine: int = 41, espion: bool = False
) -> tuple[GameState, Any, Any]:
    etat = GameState(GameConfig(peuples=cercle.peuples, difficulty="NORMAL", disable_triomphe=True))
    bot: Any = _Espion(graine + 1) if espion else make_agent("B3_ATTENTIF", bot_seed=graine + 1)
    agent = Prive(bot, interdits, peuple, compter=True)
    fin = play_game(etat, GameScenario.generate(graine), agent, check_invariants=False)
    return etat, bot, (fin, agent)


def test_sans_privation_la_partie_est_celle_du_bot() -> None:
    """L'enveloppe relaie toutes les décisions, crochet de 2e vague compris."""
    for i, cercle in enumerate(ALL_197_CIRCLES[7::47]):
        for kind in ("B2_FAMILIAL", "B3_ATTENTIF", "B4_EXPERT") if i < 1 else ("B2_FAMILIAL", "B3_ATTENTIF"):
            scores = []
            for enveloppe in (False, True):
                etat = GameState(GameConfig(peuples=cercle.peuples, difficulty=("NORMAL", "DIFFICILE")[i % 2]))
                bot = make_agent(kind, bot_seed=900 + i)
                agent = Prive(bot, compter=True) if enveloppe else bot
                scores.append(play_game(etat, GameScenario.generate(800 + i), agent, check_invariants=False).score_final)
            assert scores[0] == scores[1], (cercle.key, kind)


def test_prive_de_chantier_rien_ne_se_construit() -> None:
    etat, _bot, _ = _partie(())
    assert len(etat.metrics.tile_built_turn) >= 3
    etat, _bot, (_fin, agent) = _partie(PRIVATIONS["construction"][1])
    assert len(etat.metrics.tile_built_turn) == 0
    assert not any(u.startswith("CHANTIER") for (_p, usages) in agent.poses.values() for u in usages)


def test_la_privation_retire_les_coups_vises_et_eux_seuls() -> None:
    _etat, libre, _ = _partie((), espion=True)
    assert any("TAMBOUR" in u for p, _w, u in libre.vus if p == "HUMAINS")
    assert any("FORET_AUTRE" in u for _p, w, u in libre.vus if w == 2)
    assert any("INFILTRER" in a for a in libre.accalmies)

    _etat, bot, _ = _partie(PRIVATIONS["tambour"][1], espion=True)
    assert not any("TAMBOUR" in u for _p, _w, u in bot.vus)
    # Les Rêves restent offerts aux Humains, sans le Tambour
    assert any({"REVE", "CHANTIER_REVE"} & u for p, _w, u in bot.vus if p == "HUMAINS")

    # « * » vaut pour les deux vagues ; « V2 » ne touche pas à la 1re
    _etat, bot, _ = _partie(PRIVATIONS["entraide"][1], espion=True)
    assert not any("FORET_AUTRE" in u for _p, w, u in bot.vus if w == 2)
    _etat, bot, _ = _partie(PRIVATIONS["tuiles_v1"][1], espion=True)
    assert not any({"REVE", "GARDIEN", "SANCTUAIRE"} & u for _p, w, u in bot.vus if w == 1 and "FORET_SOI" in u)
    assert any({"REVE", "GARDIEN"} & u for _p, w, u in bot.vus if w == 2)

    # Un seul Peuple privé : les autres gardent tous leurs coups
    _etat, bot, _ = _partie((("*", "REVE"),), "INSECTES", espion=True)
    assert not any("REVE" in u for p, _w, u in bot.vus if p == "INSECTES")
    assert any("REVE" in u for p, _w, u in bot.vus if p != "INSECTES")

    etat, bot, _ = _partie(PRIVATIONS["infiltration"][1], espion=True)
    assert not any("INFILTRER" in a for a in bot.accalmies) and all("PASSER" in a for a in bot.accalmies)
    assert etat.metrics.draws_infiltre == 0


def test_la_liste_entiere_est_rendue_si_la_privation_ne_laisse_rien() -> None:
    """La pose reste obligatoire : privé de tout ce qui est offert, le bot reçoit la liste complète."""
    _etat, bot, _ = _partie((("V1", "FORET_SOI"), ("V1", "REVE"), ("V1", "GARDIEN"), ("V1", "SANCTUAIRE")), espion=True)
    premieres = [u for _p, w, u in bot.vus if w == 1]
    assert premieres and all(u for u in premieres)
    assert any("FORET_SOI" in u for u in premieres)


def _petit(**kw: Any) -> dict[str, Any]:
    args: dict[str, Any] = {
        "blocs": 16,
        "workers": 1,
        "usages": ("construction", "entraide", "tambour", "duel"),
        "budget_s": 60.0,
    }
    args.update(kw)
    return usages_des_poses(**args)


def test_repartition_et_privations_d_un_petit_plan() -> None:
    un = _petit()
    deux = _petit(workers=2)
    sans_horloge = [{**res, "tracabilite": {**res["tracabilite"], "secondes": 0, "workers": 0}} for res in (un, deux)]
    assert sans_horloge[0] == sans_horloge[1]
    assert un["schema"] == SCHEMA and un["plan"]["blocs"] == 16 and un["plan"]["parties_par_bloc"] == 5
    assert un["tracabilite"]["parties"] == 80
    table = un["repartition"]["table"]
    for moment in ("V1", "V2"):
        assert sum(table[moment]["lieux_pct"].values()) == pytest.approx(100.0, abs=0.5)
        assert set(table[moment]["lieux_pct"]) == {u for u, _ in LIEUX}
    # Règles de la rc5 : on ne construit qu'en 2e vague, et la 1re pose ne sort pas de son rayon
    v1, v2 = table["V1"]["lieux_pct"], table["V2"]["lieux_pct"]
    assert v1["CHANTIER_GARDIEN"] == v1["CHANTIER_REVE"] == v1["CHANTIER_NID"] == v1["FORET_AUTRE"] == 0.0
    assert v2["CHANTIER_GARDIEN"] + v2["CHANTIER_REVE"] + v2["CHANTIER_NID"] > 20.0 and v2["FORET_AUTRE"] > 0.0
    assert table["V1"]["poses_par_partie"] > table["V2"]["poses_par_partie"] > 0.0
    assert sum(table["ACCALMIE"]["gestes_pct"].values()) == pytest.approx(100.0, abs=0.5)
    humains = un["repartition"]["par_peuple"]["HUMAINS"]
    assert humains["V2"]["accessoires_pct"]["TAMBOUR"] > 0.0 and humains["V2"]["accessoires_pct"]["DUEL"] == 0.0
    assert un["repartition"]["par_peuple"]["MAMMIFERES"]["V1"]["accessoires_pct"]["TAMBOUR"] == 0.0

    chantier = un["par_usage"]["construction"]
    assert chantier["tuiles_baties"] == 0.0 and un["base"]["tuiles_baties"] > 3.0
    assert chantier["perte_arbres"]["valeur"] > 5.0 and chantier["etabli"] and chantier["parties_changees_pct"] == 100.0
    tambour = un["par_usage"]["tambour"]
    assert tambour["peuple_concerne"] == "HUMAINS" and 0.0 < tambour["tables_avec_ce_peuple_pct"] < 100.0
    # Sans Humains à la table, la partie privée du Tambour est la partie de base
    assert tambour["parties_changees_pct"] <= tambour["tables_avec_ce_peuple_pct"]
    assert tambour["perte_avec_ce_peuple_arbres"]["valeur"] >= tambour["perte_arbres"]["valeur"] > 0.0
    assert "peuple_concerne" not in un["par_usage"]["entraide"]
    texte = render_usages(un)
    assert "usage retiré | perte [IC95]" in texte and "tables avec HUMAINS" in texte and "2e vague (" in texte


def test_priver_un_seul_peuple_ne_joue_que_ses_tables() -> None:
    res = _petit(usages=("tambour",), peuple="HUMAINS", n_players=(3, 4))
    assert res["peuple_prive"] == "HUMAINS" and res["plan"]["parties_par_bloc"] == 2
    # Les Humains siègent à chaque partie, les autres Peuples à une partie sur deux environ
    poses = {p: f["V1"]["poses_par_partie"] for p, f in res["repartition"]["par_peuple"].items()}
    assert poses["HUMAINS"] > 1.3 * max(v for p, v in poses.items() if p != "HUMAINS")
    assert "perte_avec_ce_peuple_arbres" not in res["par_usage"]["tambour"]
    assert "le Peuple HUMAINS joue sans cet usage" in render_usages(res)


def test_budget_garde_fous_et_commande(capsys: pytest.CaptureFixture[str]) -> None:
    court = _petit(blocs=64, budget_s=0.0, usages=("duel",))
    assert court["plan"]["arret"] == "BUDGET_DE_TEMPS" and court["plan"]["blocs"] == 16
    with pytest.raises(ValueError, match="Privations inconnues"):
        _petit(usages=("telepathie",))
    with pytest.raises(ValueError, match="Peuple inconnu"):
        _petit(peuple="ELFES")
    with pytest.raises(ValueError, match="rien à répartir"):
        _petit(bot="B0_FORET_SANS_DEFENSE")
    assert labo_main(["usages", "--blocs", "16", "--usages", "construction", "--budget-s", "0", "--workers", "1"]) == 0
    assert "aucun chantier : plus rien ne se construit" in capsys.readouterr().out
    assert labo_main(["usages", "--budget-s", "400"]) == 2
    assert valider_commande(["usages", "--bot", "B4_EXPERT", "--blocs", "192", "--budget-s", "3000"])[0] == "usages"
