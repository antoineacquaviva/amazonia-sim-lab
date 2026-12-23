"""Lot 4 : cause des défaites (campaigns/causes.py, scripts/labo.py causes)."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from campaigns import labo
from campaigns.causes import (
    ARBRES,
    CLES,
    MACHINES,
    SCHEMA,
    causes_des_defaites,
    fiche_de_partie,
    render_causes,
)
from engine.assises import ALL_197_CIRCLES
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState
from scripts.labo import main as labo_main
from scripts.tir import valider_commande


def test_les_deux_comptabilites_sont_exactes() -> None:
    """Chaque arbre du départ et chaque machine piochée a une issue, et une seule."""
    for i, cercle in enumerate(ALL_197_CIRCLES[1::13]):
        diff = ("NORMAL", "DIFFICILE")[i % 2]
        for kind in ("B0_UNIFORME", "B1_DEBUTANT", "B3_ATTENTIF"):
            etat = GameState(GameConfig(peuples=cercle.peuples, difficulty=diff))
            fin = play_game(etat, GameScenario.generate(300 + i), make_agent(kind, bot_seed=400 + i), check_invariants=False)
            f = fiche_de_partie(etat, fin)
            assert set(f) == set(CLES)
            assert sum(f[k] for k, _ in ARBRES) == pytest.approx(100.0), (cercle.key, kind)
            assert sum(f[k] for k, _ in MACHINES) == pytest.approx(100.0), (cercle.key, kind)
            assert f["score"] == pytest.approx(f["debout"] + f["repousses"])
            assert f["score"] == pytest.approx(100.0 * fin.score_final / (11.0 * cercle.n_players))
            assert all(v >= 0.0 for v in f.values())
            # Même score officiel que le labo
            ref = labo._play((cercle.circle_id, diff, 300 + i, 400 + i, kind, "EQUILIBRE", (), ()))
            assert fin.score_final == ref[0]


def _petit(**kw: Any) -> dict[str, Any]:
    args: dict[str, Any] = {
        "bots": ("B1_DEBUTANT", "B3_ATTENTIF"),
        "parties": 24,
        "n_players": (3,),
        "difficulties": ("NORMAL",),
        "workers": 1,
        "budget_s": 60.0,
    }
    args.update(kw)
    return causes_des_defaites(**args)


def test_niveaux_compares_sur_les_memes_parties() -> None:
    un = _petit()
    assert un["schema"] == SCHEMA and un["plan"]["parties_par_bras"] == 24 and un["tracabilite"]["parties"] == 48
    deux = _petit(workers=2)
    assert un["bras"] == deux["bras"] and un["ecarts"] == deux["ecarts"]
    assert list(un["bras"]) == ["B1_DEBUTANT", "B3_ATTENTIF"] and list(un["ecarts"]) == ["B1_DEBUTANT -> B3_ATTENTIF"]
    e = un["ecarts"]["B1_DEBUTANT -> B3_ATTENTIF"]
    for cle in CLES:
        attendu = un["bras"]["B3_ATTENTIF"][cle]["valeur"] - un["bras"]["B1_DEBUTANT"][cle]["valeur"]
        assert e[cle]["valeur"] == pytest.approx(attendu, abs=0.11), cle
    assert e["score"]["etabli"] is True and e["score"]["valeur"] > 0.0
    for nom in un["bras"]:
        assert sum(un["bras"][nom][k]["valeur"] for k, _ in ARBRES) == pytest.approx(100.0, abs=0.3)
    texte = render_causes(un)
    for attendu in ("sur 100 arbres au départ", "sur 100 machines piochées", "Écarts établis, B1_DEBUTANT -> B3_ATTENTIF"):
        assert attendu in texte, attendu


def test_variante_de_regle_et_version_comparee_a_elle_meme() -> None:
    sans = _petit(bots=("B3_ATTENTIF",), variante=labo.parse_overrides(["forbid_infiltrer=true"]))
    assert list(sans["bras"]) == ["B3_ATTENTIF / jeu de base", "B3_ATTENTIF / variante"]
    assert list(sans["ecarts"]) == ["B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante"]
    assert sans["variante"] == {"forbid_infiltrer": True}
    assert "variante : forbid_infiltrer=true" in render_causes(sans)
    # Une variante égale au jeu de base : tous les écarts valent exactement zéro, aucun n'est établi
    meme = _petit(bots=("B3_ATTENTIF",), variante=labo.parse_overrides(["forbid_infiltrer=false"]))
    lignes = meme["ecarts"]["B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante"]
    assert all(m["valeur"] == 0.0 and m["etabli"] is False for m in lignes.values())
    assert "aucun" in render_causes(meme)


def test_budget_garde_fous_et_commande(capsys: pytest.CaptureFixture[str]) -> None:
    court = _petit(bots=("B3_ATTENTIF",), parties=40, budget_s=0.0)
    assert court["plan"]["arret"] == "BUDGET_DE_TEMPS" and court["plan"]["parties_par_bras"] == 24 < court["plan"]["parties_demandees"] == 40
    assert court["ecarts"] == {}
    for mauvais in (
        {"bots": ("B9_ABSENT",)},
        {"bots": ("B3_ATTENTIF", "B3_ATTENTIF")},
        {"parties": 1},
        {"variante": labo.parse_overrides(["difficulty=NORMAL"])},
    ):
        with pytest.raises(ValueError):
            _petit(**mauvais)
    code = labo_main(["causes", "--bots", "B3_ATTENTIF", "--parties", "24", "--joueurs", "3", "--difficulte", "NORMAL", "--workers", "1"])
    sortie = capsys.readouterr().out
    assert code == 0 and "Cause des défaites : 24 parties par bras" in sortie
    assert labo_main(["causes", "--budget-s", "500"]) == 2
    assert valider_commande(["causes", "--bots", "B3_ATTENTIF,B4_EXPERT", "--parties", "768", "--budget-s", "3000"])[0] == "causes"
