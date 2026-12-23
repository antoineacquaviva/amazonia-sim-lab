"""Lot 4 : part de la chance (campaigns/chance.py, scripts/labo.py chance)."""

from __future__ import annotations

import math
import random
from typing import Any

import pytest

from campaigns import labo
from campaigns.chance import (
    SCHEMA,
    TABLES_MIN,
    _jouer,
    composantes,
    graines,
    intervalles,
    khi2_quantile,
    part_de_chance,
    render_chance,
    resumer,
    superiorite,
    tirage_mixte,
)
from engine.assises import ALL_197_CIRCLES
from engine.rng import GameScenario
from scripts.labo import main as labo_main
from scripts.tir import valider_commande


def _grille(rng: random.Random, n_p: int, n_d: int, n_r: int, sd: tuple[float, float, float, float]) -> list[list[list[float]]]:
    s_p, s_d, s_pd, s_e = sd
    a = [rng.gauss(0.0, s_p) for _ in range(n_p)]
    b = [rng.gauss(0.0, s_d) for _ in range(n_d)]
    return [
        [[50.0 + a[p] + b[d] + ab + rng.gauss(0.0, s_e) for _ in range(n_r)] for d in range(n_d) for ab in (rng.gauss(0.0, s_pd),)]
        for p in range(n_p)
    ]


def test_composantes_sans_biais_sur_des_variances_connues() -> None:
    """Sur beaucoup de tables simulées, la moyenne des estimations retrouve les variances mises."""
    rng = random.Random(20261223)
    sd = (3.0, 1.5, 2.0, 1.0)
    cumul = {"pioche": 0.0, "des": 0.0, "rencontre": 0.0, "bot": 0.0, "chance": 0.0, "var_moyenne": 0.0}
    moyennes: list[float] = []
    n = 6000
    for _ in range(n):
        c = composantes(_grille(rng, 4, 4, 2, sd))
        for k in cumul:
            cumul[k] += float(c[k] or 0.0) / n
        moyennes.append(float(c["moyenne"] or 0.0))
    assert cumul["pioche"] == pytest.approx(9.0, rel=0.06)
    assert cumul["des"] == pytest.approx(2.25, rel=0.10)
    assert cumul["rencontre"] == pytest.approx(4.0, rel=0.06)
    assert cumul["bot"] == pytest.approx(1.0, rel=0.04)
    assert cumul["chance"] == pytest.approx(15.25, rel=0.05)
    # La variance annoncée pour la moyenne d'une table est bien celle qu'on observe entre tables
    m = sum(moyennes) / n
    observee = sum((v - m) ** 2 for v in moyennes) / (n - 1)
    assert cumul["var_moyenne"] == pytest.approx(observee, rel=0.06)


def test_composantes_cas_exacts() -> None:
    # Effet de la pioche seul : tout le reste vaut zéro
    y = [[[10.0 * p, 10.0 * p] for _ in range(3)] for p in range(4)]
    c = composantes(y)
    assert c["des"] == pytest.approx(0.0) and c["rencontre"] == pytest.approx(0.0) and c["bot"] == pytest.approx(0.0)
    assert c["pioche"] == pytest.approx(sum((10.0 * p - 15.0) ** 2 for p in range(4)) / 3.0)
    assert c["chance"] == pytest.approx(float(c["pioche"] or 0.0)) and c["total"] == pytest.approx(float(c["chance"] or 0.0))
    # Sans réplique, le bruit du bot ne se sépare pas : il est compté dans la rencontre
    sans = composantes([[[1.0], [2.0]], [[4.0], [3.0]]])
    assert sans["bot"] is None and sans["total"] == pytest.approx(float(sans["chance"] or 0.0))
    with pytest.raises(ValueError):
        composantes([[[1.0, 2.0]]])


def test_superiorite_bornes_et_egalite() -> None:
    bas = [[[float(10 * p + d), float(10 * p + d)] for d in range(3)] for p in range(3)]
    separees, meme = superiorite(bas, bas)
    assert meme == 0.5  # même tirage, même partie : égalité, comptée pour moitié
    assert separees == pytest.approx(0.5)  # deux équipes identiques : une chance sur deux
    haut = [[[v + 100.0 for v in case] for case in ligne] for ligne in bas]
    assert superiorite(haut, bas) == (1.0, 1.0)
    assert superiorite(bas, haut) == (0.0, 0.0)


def test_khi2_quantile_proche_des_tables() -> None:
    assert khi2_quantile(0.975, 40) == pytest.approx(59.342, rel=0.002)
    assert khi2_quantile(0.025, 40) == pytest.approx(24.433, rel=0.002)
    assert khi2_quantile(0.975, 5) == pytest.approx(12.833, rel=0.01)


def test_tirage_mixte_separe_la_pioche_et_les_des() -> None:
    a, b = GameScenario.generate(11), GameScenario.generate(22)
    assert tirage_mixte(11, 11) == a
    mixte = tirage_mixte(11, 22)
    assert mixte.bag_priorities == a.bag_priorities and mixte.draw_seat_order == a.draw_seat_order
    assert mixte.dice_rolls == b.dice_rolls and mixte.dice_rolls != a.dice_rolls
    # Les graines d'un plan sont toutes distinctes d'une case à l'autre
    vues = {graines(7, t, p, d, r) for t in range(5) for p in range(4) for d in range(4) for r in range(2)}
    assert len(vues) == 5 * 4 * 4 * 2
    assert len({g[0] for g in vues}) == 5 * 4 and len({g[1] for g in vues}) == 5 * 4 and len({g[2] for g in vues}) == len(vues)
    # Une même pioche garde sa graine quels que soient les dés, et l'inverse
    assert graines(7, 3, 2, 0, 0)[0] == graines(7, 3, 2, 3, 1)[0]
    assert graines(7, 3, 0, 2, 0)[1] == graines(7, 3, 3, 2, 1)[1]


def test_meme_score_officiel_que_le_labo() -> None:
    """À pioche et dés de même graine, la partie est celle du labo : mêmes scores, officiel et Tour 7."""
    for i, cercle in enumerate(ALL_197_CIRCLES[::40]):
        diff = ("NORMAL", "DIFFICILE")[i % 2]
        graine, bot = 5000 + i, 9000 + i
        officiel, tour7, anticipee = _jouer((cercle.circle_id, diff, graine, graine, bot, "B3_ATTENTIF", ()))
        ref = labo._play((cercle.circle_id, diff, graine, bot, "B3_ATTENTIF", "EQUILIBRE", (), ()))
        assert (officiel, tour7, anticipee) == (ref[0], ref[1], ref[3])


def _petit(**kw: Any) -> dict[str, Any]:
    args: dict[str, Any] = {
        "bots": ("B2_FAMILIAL", "B3_ATTENTIF"),
        "tables": 4,
        "pioches": 2,
        "des": 2,
        "repliques": 2,
        "difficulties": ("NORMAL",),
        "n_players": (3,),
        "workers": 1,
        "budget_s": 60.0,
    }
    args.update(kw)
    return part_de_chance(**args)


def test_petit_plan_complet_et_deterministe() -> None:
    un = _petit()
    assert un["schema"] == SCHEMA
    assert un["plan"]["tables"] == 4 and un["plan"]["arret"] == "TABLES_DEMANDEES"
    assert un["tracabilite"]["parties"] == 4 * 2 * 2 * 2 * 2
    # Même résultat avec deux processus
    deux = _petit(workers=2)
    for cle in ("niveaux", "entre_niveaux", "part_de_chance_sur_l_echelle_pct", "plan"):
        assert un[cle] == deux[cle], cle
    b3 = un["niveaux"]["B3_ATTENTIF"]
    # Le bot attentif ne tire rien au hasard : rejouer le même tirage donne la même partie
    assert b3["bruit_propre_au_bot_pct"]["valeur"] == 0.0
    assert un["niveaux"]["B2_FAMILIAL"]["bruit_propre_au_bot_pct"]["valeur"] > 0.0
    ori = b3["origine_de_la_chance_pct"]
    assert sum(ori[k]["valeur"] for k in ori) == pytest.approx(100.0, abs=0.2)
    e = un["entre_niveaux"]["B2_FAMILIAL>B3_ATTENTIF"]
    assert e["ecart_pct_foret"]["valeur"] > 0.0 and e["superiorite_parties_separees_pct"]["valeur"] > 50.0
    assert 0.0 <= un["part_de_chance_sur_l_echelle_pct"]["valeur"] <= 100.0
    texte = render_chance(un)
    for attendu in ("Chance, à table fixée", "D'où elle vient", "Bruit propre au bot", "Entre niveaux", "Part de chance sur cette échelle"):
        assert attendu in texte, attendu


def test_budget_epuise_apres_le_premier_regard_et_garde_fous() -> None:
    court = _petit(bots=("B3_ATTENTIF",), tables=20, budget_s=0.0)
    # Le premier regard (16 tables) est toujours joué, puis le budget arrête
    assert court["plan"]["arret"] == "BUDGET_DE_TEMPS"
    assert court["plan"]["tables"] == TABLES_MIN < court["plan"]["tables_demandees"] == 20
    assert court["entre_niveaux"] == {} and court["part_de_chance_sur_l_echelle_pct"] is None
    assert "arrêté par le budget de temps" in render_chance(court)
    for mauvais in (
        {"bots": ("B9_ABSENT",)},
        {"bots": ("B3_ATTENTIF", "B3_ATTENTIF")},
        {"pioches": 1},
        {"tables": 1},
        {"options": labo.parse_overrides(["difficulty=NORMAL"])},
    ):
        with pytest.raises(ValueError):
            _petit(**mauvais)


def test_une_option_du_jeu_change_la_mesure() -> None:
    base = _petit(bots=("B3_ATTENTIF",))
    sans = _petit(bots=("B3_ATTENTIF",), options=labo.parse_overrides(["forbid_infiltrer=true"]))
    assert sans["jeu"] == {"forbid_infiltrer": True}
    assert sans["niveaux"]["B3_ATTENTIF"]["score_arbres"] != base["niveaux"]["B3_ATTENTIF"]["score_arbres"]


def test_intervalles_encadrent_et_sont_reproductibles() -> None:
    rng = random.Random(3)
    tables: list[dict[str, Any]] = []
    for i in range(24):
        fiche: dict[str, float] = {}
        for k, v in composantes(_grille(rng, 4, 4, 2, (3.0, 1.5, 2.0, 1.0))).items():
            fiche[k] = float(v or 0.0)
        fiche["moyenne_arbres"] = fiche["moyenne"] * 0.44
        fiche["chance_tour7"] = fiche["chance"]
        fiche["fins"] = 0.25
        tables.append({"n": 3 + i % 4, "difficulte": ("NORMAL", "DIFFICILE")[(i // 4) % 2], "niveaux": {"X": fiche}, "paires": {}})
    points = resumer(tables, ["X"])
    ic = intervalles(tables, ["X"], graine=1)
    assert ic == intervalles(tables, ["X"], graine=1)
    assert ic != intervalles(tables, ["X"], graine=2)
    for cle in ("X|chance_pct", "X|moyenne_pct", "X|part_pioche_pct"):
        bas, haut = ic[cle]
        assert bas <= points[cle] <= haut and haut > bas, cle
    assert points["X|chance_pct"] == pytest.approx(math.sqrt(15.25), rel=0.25)
    assert points["ddl_tables"] == 24 - 8


def test_commande_du_labo_et_tir_a_la_demande(capsys: pytest.CaptureFixture[str]) -> None:
    code = labo_main(
        ["chance", "--bots", "B3_ATTENTIF", "--tables", "4", "--pioches", "2", "--des", "2", "--joueurs", "3", "--difficulte", "NORMAL", "--workers", "1"]
    )
    sortie = capsys.readouterr().out
    assert code == 0 and "Part de la chance : 4 tables" in sortie and "B3_ATTENTIF" in sortie
    assert labo_main(["chance", "--budget-s", "500"]) == 2  # plafond local, comme les autres commandes
    assert labo_main(["chance", "--bots", "B9_ABSENT", "--tables", "4", "--joueurs", "3", "--difficulte", "NORMAL"]) == 2
    assert valider_commande(["chance", "--bots", "B4_EXPERT", "--tables", "48", "--budget-s", "3000"])[0] == "chance"
