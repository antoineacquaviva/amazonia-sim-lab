"""Lot 4 : cause des défaites (campaigns/causes.py, scripts/labo.py causes)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from bots import make_agent
from campaigns import labo
from campaigns.causes import (
    ARBRES,
    CAUSES,
    CLES,
    FDR,
    MACHINES,
    RANGS,
    SCHEMA,
    TOURS,
    Geographe,
    causes_des_defaites,
    fiche_de_partie,
    render_causes,
    valeurs_q,
)
from campaigns.stats import benjamini_hochberg, cluster_stats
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


def test_chaque_compteur_du_moteur_va_dans_sa_ligne() -> None:
    """Des compteurs tous différents : aucune ligne du grand livre ni de l'entonnoir n'est prise pour une autre."""
    metrics = SimpleNamespace(
        draws_machine=200,
        draws_infiltre=3,
        tile_built_turn={"#01": 1, "#02": 2},
        souches_retirees_ordinaire=1,
        arbres_retires_ordinaire=2,
        arbres_retires_coupe_rase=4,
        souches_retirees_coupe_rase=8,
        m_fate_parade=2,
        m_fate_piegee=4,
        m_fate_alteree=6,
        m_fate_etouffe_engagement=8,
        m_fate_etouffe_reve=10,
        m_fate_etouffe_toucan=12,
        m_fate_captif_anaconda=14,
        m_fate_rayon_rase=16,
        m_fate_percee_ordinaire=18,
        m_fate_percee_coupe_rase=20,
    )
    etat = SimpleNamespace(metrics=metrics, config=SimpleNamespace(n_players=4))
    fin = SimpleNamespace(arbres_debout=22, conversions_effectives=3, souches=7, score_final=25, tour_fin=5)
    f = fiche_de_partie(etat, fin)  # type: ignore[arg-type]
    foret = 44.0
    assert f["debout"] == pytest.approx(100 * 22 / foret) and f["repousses"] == pytest.approx(100 * 3 / foret)
    assert f["restes_souches"] == pytest.approx(100 * 4 / foret)
    assert f["retires_percee"] == pytest.approx(100 * 3 / foret) and f["retires_coupe_rase"] == pytest.approx(100 * 12 / foret)
    attendu = {"paree": 1, "piegee": 2, "alteree": 3, "etouffee_engagement": 4, "etouffee_reve": 5, "etouffee_toucan": 6,
               "captive": 7, "rayon_rase": 8, "percee": 9, "coupe_rase": 10}  # fmt: skip
    assert {k: f[k] for k in attendu} == {k: pytest.approx(float(v)) for k, v in attendu.items()}
    assert (f["machines"], f["infiltres"], f["tuiles"], f["fin_anticipee"]) == (200.0, 3.0, 2.0, 100.0)
    assert f["score"] == pytest.approx(100 * 25 / foret)


def test_la_geographie_retrouve_les_compteurs_du_moteur() -> None:
    """L'observateur, branché hors du moteur, redonne ses totaux, et reconstitue le Seuil sans erreur."""
    percees = coeurs = au_loin = 0
    for i, cercle in enumerate(ALL_197_CIRCLES[2::11]):
        diff = ("NORMAL", "DIFFICILE")[i % 2]
        for kind in ("B0_UNIFORME", "B1_DEBUTANT", "B3_ATTENTIF"):
            etat = GameState(GameConfig(peuples=cercle.peuples, difficulty=diff))
            geo = Geographe()
            fin = play_game(
                etat, GameScenario.generate(500 + i), make_agent(kind, bot_seed=600 + i), check_invariants=False, invariant_hook=geo
            )
            f = fiche_de_partie(etat, fin, geo)
            m, foret = etat.metrics, 11.0 * cercle.n_players
            assert geo.desaccords == 0, (cercle.key, kind)
            assert f["cr_coeur"] + f["cr_patron"] == pytest.approx(f["retires_coupe_rase"])
            assert f["retires_bulldozer"] + f["retires_abatteuse"] == pytest.approx(f["retires_percee"])
            assert sum(f[k] for k, _ in CAUSES) == pytest.approx(sum(f[k] for k, _ in RANGS)) == pytest.approx(sum(f[k] for k, _ in TOURS))
            # Le rang 5 ne connaît que la Coupe rase, et chaque cœur tombé y laisse ses 4 arbres
            assert f["retires_rang5"] == pytest.approx(f["cr_coeur"]) == pytest.approx(100.0 * 4 * geo.n_coeur / foret)
            assert f["coeurs_tombes"] == pytest.approx(100.0 * geo.n_coeur / cercle.n_players) and geo.n_coeur <= cercle.n_players
            # L'Abatteuse ne retire que des souches, une à la fois ; le Bulldozer seul retire des arbres debout
            assert f["retires_abatteuse"] * foret / 100.0 <= m.souches_retirees_ordinaire + 1e-9
            assert f["retires_bulldozer"] * foret / 100.0 >= m.arbres_retires_ordinaire - 1e-9
            assert f["couches"] == pytest.approx(100.0 * m.arbres_couches_en_souches / foret)
            assert geo.n_coeur + geo.n_ordinaires <= m.m_fate_percee_ordinaire + m.m_fate_percee_coupe_rase
            assert geo.n_coeur_sans_defense + geo.n_coeur_a_un_point <= geo.n_coeur and geo.n_coeur_au_loin <= geo.n_coeur
            coeurs += geo.n_coeur
            au_loin += geo.n_coeur_au_loin
            percees += geo.n_coeur + geo.n_ordinaires
    assert percees > 500
    # Au loin est la première cause de chute d'un cœur, sans être la seule
    assert 0.4 * coeurs < au_loin < coeurs


def test_un_ecart_etabli_passe_le_controle_des_fausses_decouvertes() -> None:
    res = _petit(parties=48)
    lignes = res["ecarts"]["B1_DEBUTANT -> B3_ATTENTIF"]
    assert any(ln["etabli"] for ln in lignes.values())
    for ln in lignes.values():
        if ln["etabli"]:
            bas, haut = ln["ic95"]
            assert (bas > 0.0 or haut < 0.0) and ln["q"] is not None and ln["q"] <= FDR
    # Une ligne dont l'intervalle exclut zéro mais dont la valeur q dépasse le plafond n'est pas dite établie
    assert all(not ln["etabli"] for ln in lignes.values() if ln["q"] is None or ln["q"] > FDR)
    texte = render_causes(res)
    assert "bois retiré, sur 100 arbres au départ : Coupe rase au cœur" in texte and "cœurs tombés" in texte
    b3 = res["bras"]["B3_ATTENTIF"]
    assert b3["cr_coeur"]["valeur"] + b3["cr_patron"]["valeur"] == pytest.approx(b3["retires_coupe_rase"]["valeur"], abs=0.11)


def test_valeurs_q_d_un_contraste() -> None:
    """Chaque ligne reçoit la valeur q de Benjamini-Hochberg calculée sur tout le contraste, jamais moins que sa valeur p."""
    deltas = {
        "nette": [1.0, 1.2, 0.9, 1.1, 1.3, 0.8],
        "limite": [0.9, -0.3, 0.8, -0.1, 0.7, 0.2],
        "bruit": [0.5, -0.6, 0.4, -0.5, 0.3, -0.2],
        "sans_ecart": [0.0] * 6,
    }
    q = valeurs_q(deltas)
    assert set(q) == {"nette", "limite", "bruit"}
    p = {cle: cluster_stats(deltas[cle])[4] for cle in q}
    assert [q[cle] for cle in q] == pytest.approx(benjamini_hochberg([p[cle] for cle in q]))
    assert all(q[cle] >= p[cle] for cle in q) and q["limite"] > p["limite"] > 0.0
