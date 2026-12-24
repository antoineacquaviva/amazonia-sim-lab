"""Lot 4 : synergies entre tuiles (campaigns/synergies.py, scripts/labo.py synergies)."""

from __future__ import annotations

import itertools
from typing import Any

import pytest

from campaigns import labo
from campaigns.stats import cluster_stats
from campaigns.synergies import (
    SCHEMA,
    _controler,
    _verdict,
    lire_bloc,
    plan_du_bloc,
    render_synergies,
    synergies,
)
from scripts.labo import main as labo_main
from scripts.tir import valider_commande

TUILES_6: tuple[str, ...] = ("#03", "#01", "#06", "#02", "#05", "#04")


def test_plan_du_bloc_partage_les_parties_entre_les_paires() -> None:
    plan, paires = plan_du_bloc(TUILES_6)
    # Jeu complet, 6 tuiles seules, 15 paires, tous les pouvoirs éteints : 23 parties pour 15 indices
    assert len(paires) == 15 and len(plan) == 1 + 6 + 15 + 1
    assert plan[0] == frozenset() and plan[-1] == frozenset(TUILES_6)
    assert [len(j) for j in plan[1:7]] == [1] * 6 and [len(j) for j in plan[7:22]] == [2] * 15
    assert paires == sorted(paires) and all(a < b for a, b in paires)
    # Avec une cible : seules ses paires, et pas de partie « tout éteint »
    plan_c, paires_c = plan_du_bloc(TUILES_6, ("#02",))
    assert len(paires_c) == 5 and all("#02" in p for p in paires_c)
    assert len(plan_c) == 1 + 6 + 5 and all(len(j) <= 2 for j in plan_c)


def test_lire_bloc_retrouve_exactement_des_effets_connus() -> None:
    """Score fabriqué : un apport par tuile active et un apport par paire de tuiles actives."""
    apport: dict[str, float] = {t: float(i + 1) for i, t in enumerate(sorted(TUILES_6))}
    couple: dict[tuple[str, str], float] = {p: 0.0 for p in itertools.combinations(sorted(TUILES_6), 2)}
    couple[("#01", "#02")] = 2.0  # synergie
    couple[("#03", "#06")] = -1.5  # redondance

    def score(eteintes: frozenset[str]) -> float:
        actives = [t for t in sorted(TUILES_6) if t not in eteintes]
        return 30.0 + sum(apport[t] for t in actives) + sum(couple[p] for p in itertools.combinations(actives, 2))

    plan, paires = plan_du_bloc(TUILES_6)
    indices, valeurs, ensemble = lire_bloc(TUILES_6, (), [score(j) for j in plan])
    assert indices == pytest.approx(couple)
    # La valeur d'un pouvoir dans le jeu complet compte ses interactions avec les autres
    assert valeurs["#01"] == pytest.approx(apport["#01"] + 2.0) and valeurs["#03"] == pytest.approx(apport["#03"] - 1.5)
    assert valeurs["#04"] == pytest.approx(apport["#04"])
    assert ensemble is not None
    tout, somme = ensemble
    assert tout == pytest.approx(sum(apport.values()) + 0.5)
    # Somme des valeurs moins valeur d'ensemble = somme des interactions (même signe que l'indice)
    assert somme - tout == pytest.approx(sum(couple.values()))
    # Avec une cible, les indices de ses paires sont les mêmes, et l'ensemble n'est pas mesuré
    plan_c, paires_c = plan_du_bloc(TUILES_6, ("#01",))
    indices_c, _valeurs_c, ensemble_c = lire_bloc(TUILES_6, ("#01",), [score(j) for j in plan_c])
    assert ensemble_c is None and indices_c == pytest.approx({p: couple[p] for p in paires_c})
    assert len(paires) == 15
    with pytest.raises(ValueError):
        lire_bloc(TUILES_6, (), [1.0, 2.0])


def _paire(**kw: Any) -> dict[str, Any]:
    args: dict[str, Any] = {"paire": ("#02", "#06"), "blocs": 8, "workers": 1, "budget_s": 60.0}
    args.update(kw)
    return synergies(**args)


def test_plan_2x2_d_une_paire_deterministe_et_conforme_au_labo() -> None:
    un = _paire()
    assert un["schema"] == SCHEMA and un["depistage"] is None and len(un["confirmations"]) == 1
    c = un["confirmations"][0]
    assert c["tuiles"] == ["#02", "#06"] and c["blocs"] == 8 and c["arret"] == "BLOCS_DEMANDES"
    assert c["verdict"] in ("SYNERGIE", "REDONDANCE", "NEGLIGEABLE", "INDETERMINE")
    assert un["tracabilite"]["parties"] == 8 * 4
    assert _paire(workers=2)["confirmations"] == un["confirmations"]
    # L'ordre des deux tuiles ne change rien
    assert _paire(paire=("#06", "#02"))["confirmations"] == un["confirmations"]
    # Premier bloc recalculé à la main avec la partie du labo
    pools = labo.table_pools(required_tiles=frozenset({"#02", "#06"}))
    cercle, diff = labo.pair_table(pools, ("NORMAL", "DIFFICILE"), 0)
    graine, bot = 20261223 * 1_000_003 + 71, 20261223 * 1_000_033 + 73

    def partie(eteintes: tuple[str, ...]) -> float:
        cfg = labo.parse_overrides([f"neutralized_tiles={list(eteintes)!r}".replace("'", '"')])
        return float(labo._play((cercle.circle_id, diff, graine, bot, "B3_ATTENTIF", "EQUILIBRE", cfg, ()))[0])

    attendu = partie(()) - partie(("#02",)) - partie(("#06",)) + partie(("#02", "#06"))
    seul = _paire(blocs=2)
    deux_blocs = seul["confirmations"][0]["interaction_arbres"]["valeur"]
    cercle2, diff2 = labo.pair_table(pools, ("NORMAL", "DIFFICILE"), 1)
    graine2, bot2 = 20261223 * 1_000_003 + 7919 + 71, 20261223 * 1_000_033 + 104_729 + 73

    def partie2(eteintes: tuple[str, ...]) -> float:
        cfg = labo.parse_overrides([f"neutralized_tiles={list(eteintes)!r}".replace("'", '"')])
        return float(labo._play((cercle2.circle_id, diff2, graine2, bot2, "B3_ATTENTIF", "EQUILIBRE", cfg, ()))[0])

    attendu2 = partie2(()) - partie2(("#02",)) - partie2(("#06",)) + partie2(("#02", "#06"))
    assert deux_blocs == pytest.approx((attendu + attendu2) / 2.0, abs=0.006)


def test_une_tuile_deja_eteinte_n_a_aucune_interaction() -> None:
    """Une version comparée à elle-même donne zéro : éteinte par le jeu, la tuile n'interagit plus."""
    r = _paire(options=labo.parse_overrides(['neutralized_tiles=["#02"]']))
    c = r["confirmations"][0]
    assert c["interaction_arbres"] == {"valeur": 0.0, "ic95": [0.0, 0.0]} and c["verdict"] == "NEGLIGEABLE"
    assert list(r["jeu"]["neutralized_tiles"]) == ["#02"]


def test_depistage_cible_puis_confirmation_sur_tirages_neufs() -> None:
    args: dict[str, Any] = {
        "tuiles": ("#01",),
        "blocs": 16,
        "confirmer": 1,
        "blocs_confirmation": 8,
        "n_players": (3,),
        "difficulties": ("NORMAL",),
        "workers": 1,
        "budget_s": 60.0,
    }
    un = synergies(**args)
    dep = un["depistage"]
    assert dep["blocs"] == 16 and dep["arret"] == "BLOCS_DEMANDES" and dep["tuiles_imposees"] == ["#01"]
    assert dep["ensemble"] is None  # avec une cible, la partie « tout éteint » n'est pas jouée
    assert dep["paires_vues"] >= dep["paires_jugees"] >= 1
    assert all("#01" in (a, b) and 0.0 <= q <= 1.0 and n >= 6 for a, b, _v, _d, n, q in dep["toutes_les_paires"])
    assert dep["pouvoirs"]["#01"]["blocs"] == 16
    # 16 blocs de 1 + 6 + 5 parties, puis une confirmation de 8 blocs de 4 parties
    assert un["tracabilite"]["parties"] == 16 * 12 + 8 * 4
    assert len(un["confirmations"]) == 1 and un["confirmations"][0]["blocs"] == 8
    deux = synergies(**{**args, "workers": 2})
    assert deux["depistage"] == dep and deux["confirmations"] == un["confirmations"]
    # « Tirages neufs » : la confirmation est le plan 2 × 2 de la paire joué sur la graine suivante, pas sur celle du dépistage
    confirmee = un["confirmations"][0]
    commun = {k: v for k, v in args.items() if k not in ("tuiles", "blocs", "confirmer", "blocs_confirmation")}
    seule = {graine: synergies(paire=confirmee["tuiles"], blocs=8, base_seed=graine, **commun)["confirmations"][0] for graine in (20261223, 20261224)}
    assert confirmee["interaction_arbres"] == seule[20261224]["interaction_arbres"]
    assert seule[20261223]["interaction_arbres"] != seule[20261224]["interaction_arbres"]
    texte = render_synergies(un)
    for attendu in ("Dépistage dans le jeu complet : 16 blocs", "tables contenant #01", "Plan 2 × 2 dans le jeu complet, sur des tirages neufs"):
        assert attendu in texte, attendu


def test_depistage_complet_mesure_l_ensemble_des_pouvoirs_et_respecte_le_budget() -> None:
    r = synergies(blocs=64, confirmer=0, n_players=(3,), difficulties=("NORMAL",), workers=2, budget_s=0.0)
    dep = r["depistage"]
    # Le premier regard (16 blocs) est joué, puis le budget arrête
    assert dep["arret"] == "BUDGET_DE_TEMPS" and dep["blocs"] == 16 < dep["blocs_demandes"] == 64
    assert r["tracabilite"]["parties"] == 16 * 23 and r["confirmations"] == []
    ens = dep["ensemble"]
    assert set(ens) == {"valeur_de_tous_les_pouvoirs_arbres", "somme_des_valeurs_de_chacun_arbres", "somme_moins_ensemble_arbres"}
    assert ens["somme_moins_ensemble_arbres"]["valeur"] == pytest.approx(
        ens["somme_des_valeurs_de_chacun_arbres"]["valeur"] - ens["valeur_de_tous_les_pouvoirs_arbres"]["valeur"], abs=0.011
    )
    assert "arrêté par le budget de temps" in render_synergies(r) and "Tous les pouvoirs d'une table valent ensemble" in render_synergies(r)


def test_garde_fous_et_commande(capsys: pytest.CaptureFixture[str]) -> None:
    for mauvais in (
        {"paire": ("#02", "#02")},
        {"paire": ("#02", "#99")},
        {"paire": ("#02",)},
        {"bot": "B9_ABSENT"},
        {"options": labo.parse_overrides(["difficulty=NORMAL"])},
        {"blocs": 1},
    ):
        with pytest.raises(ValueError):
            _paire(**mauvais)
    assert labo_main(["synergies", "--paire", "#02,#06", "--blocs", "4", "--workers", "1"]) == 0
    sortie = capsys.readouterr().out
    assert "#02 Le Jaguar × #06 L'Iguane vert" in sortie and "4 blocs" in sortie
    assert labo_main(["synergies", "--budget-s", "500"]) == 2
    assert labo_main(["synergies", "--paire", "#02,#99"]) == 2
    assert valider_commande(["synergies", "--blocs", "1728", "--confirmer", "8", "--budget-s", "3000"])[0] == "synergies"


def test_valeurs_q_de_benjamini_hochberg() -> None:
    lignes: list[dict[str, Any]] = [{"p": 0.01}, {"p": 0.04}, {"p": 0.03}]
    _controler(lignes)
    assert [ln["q"] for ln in lignes] == pytest.approx([0.03, 0.04, 0.04])


def test_negligeable_demande_tout_l_intervalle_dans_le_seuil() -> None:
    # Zéro est dans l'intervalle, sa demi-largeur tient dans le seuil, mais une redondance de 1,4 arbre n'est pas exclue
    large = [-0.7 - 2.3] * 20 + [-0.7 + 2.3] * 20
    moy, _se, bas, haut, _p = cluster_stats(large)
    assert bas < -1.0 < 0.0 < haut and max(haut - moy, moy - bas) <= 1.0
    assert _verdict(large, 1.0) == "INDETERMINE"
    serre = [-0.2 - 1.0] * 20 + [-0.2 + 1.0] * 20
    assert _verdict(serre, 1.0) == "NEGLIGEABLE"
    assert _verdict([-1.5 - 1.0] * 20 + [-1.5 + 1.0] * 20, 1.0) == "REDONDANCE"
    assert _verdict([1.5 - 1.0] * 20 + [1.5 + 1.0] * 20, 1.0) == "SYNERGIE"
