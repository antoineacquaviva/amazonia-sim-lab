"""Lot 2 (labo de mesure) : curseurs de variantes et comparaison appariée séquentielle."""

from __future__ import annotations

from typing import Any

import pytest

from campaigns.labo import (
    CONFIG_KEYS,
    MIN_STOP_PAIRS,
    SCHEMA,
    Bras,
    _decide,
    _robustness,
    compare,
    config_defaults,
    examen_tuiles,
    pair_table,
    parse_overrides,
    render_examen,
    render_text,
    table_pools,
    tile_diagnosis,
)
from campaigns.stats import t_crit_two_sided
from engine import (
    DEFAULT_PISTE_TACTIQUES,
    DEFAULT_REPOUSSE_SYMBOLS,
    DEFAULT_TACTIQUES_PARAMS,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    compute_final_scoring,
    play_game,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.state import PISTE_TACTIQUES_HORLOGE
from scripts.labo import main as labo_main


def _sans_temps(result: dict[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in result.items() if k != "tracabilite"}
    out["cellules"] = [{k: v for k, v in c.items() if k != "secondes"} for c in result["cellules"]]
    return out


def test_quantile_de_student_general() -> None:
    assert abs(t_crit_two_sided(4, 0.05) - 2.7764) < 1e-3
    assert abs(t_crit_two_sided(23, 0.01) - 2.8073) < 1e-3
    assert abs(t_crit_two_sided(1000, 0.05) - 1.9623) < 1e-3


def test_curseurs_par_defaut_identiques_au_jeu_rc5() -> None:
    cfg = GameConfig(peuples=("M", "R", "O"))
    assert cfg.piste_tactiques == DEFAULT_PISTE_TACTIQUES
    assert cfg.tactiques_params == DEFAULT_TACTIQUES_PARAMS == (
        ("AU_LOIN", 2, -1),
        ("DEVANT", 1, 0),
        ("SUR_PLACE", 0, 1),
    )
    assert cfg.repousse_symbols == DEFAULT_REPOUSSE_SYMBOLS == (1, 1, 2)
    st = GameState(cfg)
    for col in range(1, 7):
        assert st.tactic_at(col) is PISTE_TACTIQUES_HORLOGE[col][0]
    assert set(config_defaults()) == set(CONFIG_KEYS)
    assert config_defaults()["chiffres_graves"] == (1, 1, 2, 3, 4)


def test_curseurs_piste_seuils_repousse_et_dotations() -> None:
    cfg = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        piste_tactiques=(("DEVANT", "AU_LOIN"),) * 6,
        tactiques_params=(("AU_LOIN", 2, -1), ("DEVANT", 1, 0), ("SUR_PLACE", 0, 2)),
        repousse_symbols=(1, 0, 3),
        dotation_pieges_poses=2,
        dotation_anneaux_poses=3,
        dotation_insectes_poses=2,
    )
    st = GameState(cfg)
    assert audit_invariants(st) == []
    assert st.tactic_at(4).name == "DEVANT" and st.make_observation(0).tactics[0].avance == 1
    st.col_sombre[3] = True
    assert st.tactic_at(4).name == "AU_LOIN"
    assert (st.reserve_pieges, st.reserve_anneaux, st.reserve_insectes) == (0, 0, 3)
    s_r, s_e, s_i = (cfg.seat_of(p) for p in ("R", "E", "I"))
    assert s_r is not None and s_e is not None and s_i is not None
    assert [p.rang for p in st.rayons[s_r].parcelles if p.piege] == [3, 4]
    assert st.rayons[s_e].abatteuse.anneaux == 3
    assert [(p.rang, p.insectes) for p in st.rayons[s_i].parcelles if p.insectes] == [(2, 1), (3, 1)]
    st.col_sombre[3] = False

    # Barème de Repousse : (Gardien, Rêve, Nid) = (1, 0, 3)
    par_famille: dict[str, str] = {}
    for tid in sorted(st.tiles):
        par_famille.setdefault(CATALOG_30_TILES[tid].famille, tid)
    assert set(par_famille) == {FAMILLE_GARDIEN, FAMILLE_REVE, FAMILLE_NID}
    for tid in par_famille.values():  # un Gardien, un Rêve et un Nid en Repousse
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    assert compute_final_scoring(st).symboles == 1 + 0 + 3

    # Une partie complète sous variante respecte tous les invariants
    from campaigns.temoins import BatisseurAleatoire

    res = play_game(GameState(cfg), GameScenario.generate(3), BatisseurAleatoire(bot_seed=3))
    assert 0 <= res.score_final <= 66

    for bad in (
        {"piste_tactiques": (("DEVANT", "AU_LOIN"),) * 5},
        {"piste_tactiques": (("DEVANT", "ZIGZAG"),) * 6},
        {"tactiques_params": (("AU_LOIN", 2, -1), ("DEVANT", 1, 0))},
        {"repousse_symbols": (1, 1)},
        {"repousse_symbols": (1, -1, 2)},
        {"dotation_insectes_poses": 6},
        {"dotation_pieges_poses": 3},
    ):
        with pytest.raises(ValueError):
            GameConfig(peuples=("M", "R", "O"), **bad)  # type: ignore[arg-type]


def test_pouvoir_qui_annule_le_malus_de_sur_place_suit_les_reglages() -> None:
    """La tuile qui annule le malus de Sur place s'attache à la Tactique, pas au chiffre +1."""
    from bots import make_agent

    def activations(params: tuple[tuple[str, int, int], ...]) -> int:
        total = 0
        tables = [c for pool in table_pools(frozenset({"#18"})) for c in pool][:32]
        for i, c in enumerate(tables):
            st = GameState(
                GameConfig(peuples=c.peuples, continue_after_triomphe=True, tactiques_params=params)
            )
            play_game(st, GameScenario.generate(1000 + i), make_agent("B3_ATTENTIF", bot_seed=i))
            total += st.metrics.tile_activations.get("#18", 0)
        return total

    assert activations(DEFAULT_TACTIQUES_PARAMS) > 0
    assert activations((("AU_LOIN", 2, -1), ("DEVANT", 1, 0), ("SUR_PLACE", 0, 2))) > 0
    # Sans malus sur Sur place, rien à annuler, même si une autre Tactique porte un +1
    assert activations((("AU_LOIN", 2, 1), ("DEVANT", 1, 0), ("SUR_PLACE", 0, 0))) == 0


def test_parse_overrides() -> None:
    items = parse_overrides(
        ["forbid_infiltrer=true", "chiffres_graves=[1,2,2,3,3]", 'neutralized_tiles=["#17","#02"]']
    )
    assert dict(items) == {
        "forbid_infiltrer": True,
        "chiffres_graves": (1, 2, 2, 3, 3),
        "neutralized_tiles": ("#02", "#17"),
    }
    assert [k for k, _ in items] == sorted(k for k, _ in items)
    assert dict(parse_overrides(["difficulty=DIFFICILE", "neutralized_tiles=#05"])) == {
        "difficulty": "DIFFICILE",
        "neutralized_tiles": ("#05",),
    }
    assert dict(parse_overrides(["start_bulldozer_override=null", "dotation_pieges_poses=2"])) == {
        "start_bulldozer_override": None,
        "dotation_pieges_poses": 2,
    }
    assert dict(parse_overrides(['tactiques_params=[["AU_LOIN",2,-1],["DEVANT",1,0],["SUR_PLACE",0,2]]']))[
        "tactiques_params"
    ] == (("AU_LOIN", 2, -1), ("DEVANT", 1, 0), ("SUR_PLACE", 0, 2))
    # Aucune valeur n'est devinée : un type inattendu est refusé, pas converti
    for bad in (
        "nb_tours=9",
        "forbid_infiltrer",
        "forbid_infiltrer=False",
        "forbid_infiltrer=oui",
        "forbid_infiltrer=1",
        "repousse_symbols=[1,1.9,2]",
        "repousse_symbols=5",
        "dotation_pieges_poses=1.5",
        "dotation_pieges_poses=abc",
        "dotation_pieges_poses=true",
        "difficulty=EXTREME",
        'neutralized_tiles=["#99"]',
        "piste_tactiques=[1,2]",
    ):
        with pytest.raises(ValueError):
            parse_overrides([bad])
    with pytest.raises(ValueError):
        compare(Bras(), Bras(config=parse_overrides(["chiffres_graves=[1,2]"])), workers=1)
    for kw in ({"bots": ("B9_INCONNU",)}, {"bots": ()}, {"n_players": (7,)}, {"objectifs": ("GAGNER",)}):
        with pytest.raises(ValueError):
            compare(Bras(), Bras(), workers=1, **kw)  # type: ignore[arg-type]


def test_difficulte_fixee_dans_un_seul_bras_refusee() -> None:
    normal = Bras(config=parse_overrides(["difficulty=NORMAL"]))
    difficile = Bras(config=parse_overrides(["difficulty=DIFFICILE"]))
    with pytest.raises(ValueError, match="un seul bras"):
        compare(normal, Bras(), workers=1)
    with pytest.raises(ValueError, match="un seul bras"):
        compare(Bras(), difficile, workers=1)
    # Fixée des deux côtés, la comparaison est appariée : mêmes tables, niveau différent
    res = compare(normal, difficile, bots=("B3_ATTENTIF",), max_pairs=24, workers=1)
    assert res["cellules"][0]["score_officiel_arbres"]["ecart"] < 0.0
    res = compare(normal, normal, bots=("B3_ATTENTIF",), max_pairs=24, workers=1)
    assert res["cellules"][0]["verdict"] == "IDENTIQUE"


def test_tables_du_labo_chaque_taille_pese_autant() -> None:
    pools = table_pools()
    assert [p[0].n_players for p in pools] == [3, 4, 5, 6]
    assert sum(len(p) for p in pools) == 197
    diffs = ("NORMAL", "DIFFICILE")
    for n in (24, 96, 768):
        pairs = [pair_table(pools, diffs, i) for i in range(n)]
        tailles = [c.n_players for c, _ in pairs]
        assert all(tailles.count(k) == n // 4 for k in (3, 4, 5, 6))
        assert abs(sum(1 for _, d in pairs if d == "NORMAL") - n // 2) <= 2
    # Une petite table revient à l'autre niveau au passage suivant
    n3 = len(pools[0])
    assert pair_table(pools, diffs, 0)[0] is pair_table(pools, diffs, 4 * n3)[0]
    assert pair_table(pools, diffs, 0)[1] != pair_table(pools, diffs, 4 * n3)[1]
    assert {pair_table(pools, ("DIFFICILE",), i)[1] for i in range(40)} == {"DIFFICILE"}
    avec = table_pools(frozenset({"#17"}))
    assert sum(len(p) for p in avec) == 64 and all("#17" in c.active_tiles for p in avec for c in p)
    assert [p[0].n_players for p in table_pools(n_players=(6,))] == [6]
    with pytest.raises(ValueError):
        table_pools(frozenset({"#01", "#16", "#21"}), n_players=(3,))


def test_regle_d_arret_sur_la_precision_seule() -> None:
    n = MIN_STOP_PAIRS
    # Jamais d'arrêt avant le minimum de paires, même sans aucune différence
    assert _decide([0.0] * 24, 1.0, 0.5) == ("IDENTIQUE", None)
    assert _decide([0.0] * n, 1.0, 0.5) == ("IDENTIQUE", "AUCUNE_DIFFERENCE")
    assert _decide([0.2, -0.1] * 12, 1.0, 0.5) == ("NEGLIGEABLE", None)
    # Scores égaux mais parties différentes : ce n'est pas IDENTIQUE
    assert _decide([0.0] * n, 1.0, 0.5, identical=False) == ("NEGLIGEABLE", "PRECISION_ATTEINTE")
    # Effet net mais encore imprécis : le verdict existe, la mesure continue
    large = [8.0, -2.0] * (n // 2)
    assert _decide(large, 1.0, 0.5) == ("EFFET_POSITIF", None)
    assert _decide([-d for d in large], 1.0, 0.5) == ("EFFET_NEGATIF", None)
    # Même dispersion, signe opposé : même décision d'arrêt (la règle ignore le signe)
    serre = [3.0, 3.5] * (n // 2)
    assert _decide(serre, 1.0, 0.5) == ("EFFET_POSITIF", "PRECISION_ATTEINTE")
    assert _decide([-d for d in serre], 1.0, 0.5) == ("EFFET_NEGATIF", "PRECISION_ATTEINTE")
    assert _decide([0.2, -0.1] * (n // 2), 1.0, 0.5) == ("NEGLIGEABLE", "PRECISION_ATTEINTE")
    assert _decide([8.0, -8.0] * (n // 2), 1.0, 0.5) == ("INDETERMINE", None)
    # À la précision par défaut (la moitié du seuil), un arrêt sur la précision tranche toujours
    for centre in (-1.2, -0.75, -0.5, -0.2, 0.0, 0.3, 0.5, 0.9):
        verdict, arret = _decide([centre + 2.4, centre - 2.4] * (n // 2), 1.0, 0.5)
        assert arret == "PRECISION_ATTEINTE" and verdict != "INDETERMINE"
    # Une précision plus lâche, demandée exprès, peut s'arrêter sans trancher
    assert _decide([0.6 + 4.0, 0.6 - 4.0] * (n // 2), 1.0, 1.0) == ("INDETERMINE", "PRECISION_ATTEINTE")


def test_etiquettes_de_robustesse() -> None:
    def cell(verdict: str, famille: str) -> dict[str, Any]:
        return {"verdict": verdict, "famille_bot": famille}

    def label(*cells: dict[str, Any]) -> str:
        return str(_robustness(cells)["verdict"])

    assert label(cell("EFFET_NEGATIF", "recherche"), cell("EFFET_NEGATIF", "heuristique")) == "ROBUSTE"
    assert label(cell("EFFET_NEGATIF", "recherche"), cell("INDETERMINE", "heuristique")) == "A_CONFIRMER"
    assert label(cell("EFFET_NEGATIF", "recherche"), cell("EFFET_NEGATIF", "recherche")) == "A_CONFIRMER"
    assert label(cell("EFFET_NEGATIF", "recherche")) == "A_CONFIRMER"
    assert (
        label(cell("EFFET_NEGATIF", "recherche"), cell("EFFET_POSITIF", "heuristique"))
        == "DEPEND_DU_BOT_OU_DE_L_OBJECTIF"
    )
    assert label(cell("IDENTIQUE", "recherche"), cell("NEGLIGEABLE", "heuristique")) == "ROBUSTE"
    assert label(cell("INDETERMINE", "recherche"), cell("NON_MESURABLE", "heuristique")) == "RIEN_D_ETABLI"
    # Arbitrage 2A Porte 0 : 3e famille "deroulement" distincte, et "aleatoire" ne suffit pas à ROBUSTE
    assert label(cell("EFFET_NEGATIF", "deroulement"), cell("EFFET_NEGATIF", "heuristique")) == "ROBUSTE"
    assert label(cell("EFFET_NEGATIF", "deroulement"), cell("EFFET_NEGATIF", "recherche")) == "ROBUSTE"
    assert label(cell("EFFET_NEGATIF", "deroulement"), cell("EFFET_NEGATIF", "aleatoire")) == "A_CONFIRMER"
    assert label(cell("EFFET_NEGATIF", "heuristique"), cell("EFFET_NEGATIF", "aleatoire")) == "A_CONFIRMER"
    assert _robustness((cell("EFFET_NEGATIF", "deroulement"), cell("EFFET_NEGATIF", "aleatoire")))["familles_de_bots"] == [
        "aleatoire",
        "deroulement",
    ]

    from campaigns.labo import _bot_family

    assert _bot_family("B0_UNIFORME") == "aleatoire"
    assert _bot_family("B0_FAMILLES") == "aleatoire"
    assert _bot_family("B0_FORET_SANS_DEFENSE") == "aleatoire"
    assert _bot_family("B3_ATTENTIF") == "heuristique"
    assert _bot_family("STYLE_CLAIRIERE") == "heuristique"
    assert _bot_family("B4_EXPERT") == "recherche"
    assert _bot_family("B6_ROLLOUT") == "deroulement"
    assert _bot_family("B6_ROLLOUT_X2") == "deroulement"
    assert _bot_family("B6_ROLLOUT_X4") == "deroulement"


def test_a_contre_a_donne_exactement_zero() -> None:
    res = compare(Bras(), Bras(), bots=("B3_ATTENTIF",), workers=1)
    assert res["schema"] == SCHEMA
    (cell,) = res["cellules"]
    assert cell["verdict"] == "IDENTIQUE" and cell["arret"] == "AUCUNE_DIFFERENCE"
    assert cell["n_paires"] == MIN_STOP_PAIRS and cell["parties_changees_pct"] == 0.0
    assert cell["parties_changees_borne95_pct"] == 3.1
    for key in ("score_officiel_arbres", "score_tour7_arbres", "fins_anticipees_pct"):
        assert cell[key]["ecart"] == 0.0 and cell[key]["ic95"] == [0.0, 0.0]
    assert "IDENTIQUE" in render_text(res)


def test_effet_connu_retrouve_et_signe_inverse_si_on_echange_les_bras() -> None:
    nu = Bras(config=parse_overrides(["no_defenders_mode=true"]))
    kw: dict[str, Any] = {"bots": ("B1_DEBUTANT",), "max_pairs": 48, "workers": 1}
    perte = compare(Bras(), nu, **kw)
    gain = compare(nu, Bras(), **kw)
    c_perte, c_gain = perte["cellules"][0], gain["cellules"][0]
    assert c_perte["verdict"] == "EFFET_NEGATIF" and c_gain["verdict"] == "EFFET_POSITIF"
    assert c_perte["objectif"] == "FIXE"  # le débutant ignore l'objectif demandé
    off_p, off_g = c_perte["score_officiel_arbres"], c_gain["score_officiel_arbres"]
    assert off_p["ecart"] == -off_g["ecart"] and off_p["ecart"] < -5.0
    assert off_p["ic95"][1] < 0.0 < off_g["ic95"][0]
    assert off_p["reference"] + off_p["ecart"] == pytest.approx(off_g["reference"], abs=0.02)
    assert perte["robustesse"]["verdict"] == "A_CONFIRMER"  # une seule cellule


def test_labo_deterministe_quel_que_soit_le_nombre_de_workers() -> None:
    variante = Bras(config=parse_overrides(["forbid_infiltrer=true"]))
    kw: dict[str, Any] = {"bots": ("B3_ATTENTIF", "B1_DEBUTANT"), "max_pairs": 24, "budget_s": 60.0}
    r1 = compare(Bras(), variante, workers=1, **kw)
    r2 = compare(Bras(), variante, workers=2, **kw)
    assert _sans_temps(r1) == _sans_temps(r2)
    assert [c["n_paires"] for c in r1["cellules"]] == [24, 24]
    assert {c["famille_bot"] for c in r1["cellules"]} == {"heuristique"}
    assert r1["tracabilite"]["parties"] == 96


def test_regards_successifs_jusqu_a_la_precision_visee() -> None:
    variante = Bras(config=parse_overrides(["forbid_infiltrer=true"]))
    res = compare(Bras(), variante, bots=("B3_ATTENTIF",), seuil_arbres=2.0, workers=2)
    (cell,) = res["cellules"]
    assert res["precision_visee_arbres"] == 1.0 and res["tailles_de_table"] == [3, 4, 5, 6]
    assert cell["arret"] == "PRECISION_ATTEINTE" and cell["verdict"] == "EFFET_NEGATIF"
    assert cell["n_paires"] in (96, 192, 384)
    lo, hi = cell["score_officiel_arbres"]["ic95"]
    assert 0.5 * (hi - lo) <= 1.0 and hi < 0.0
    assert cell["parties_changees_pct"] > 50.0
    assert "paires_pour_detecter_le_seuil" not in cell


def test_budget_epuise_apres_le_premier_regard() -> None:
    variante = Bras(config=parse_overrides(["forbid_infiltrer=true"]))
    res = compare(Bras(), variante, bots=("B3_ATTENTIF",), precision_arbres=0.01, budget_s=0.0, workers=1)
    (cell,) = res["cellules"]
    assert cell["n_paires"] == 24 and cell["arret"] == "BUDGET_DE_TEMPS"


def test_tuile_jamais_batie_declaree_non_mesurable() -> None:
    sans = Bras(config=parse_overrides(['neutralized_tiles=["#10"]']))
    res = compare(sans, Bras(), bots=("B1_DEBUTANT",), max_pairs=24, workers=1)
    (cell,) = res["cellules"]
    assert res["tables_eligibles"] == 64
    assert cell["tuiles_suivies_baties_pct"] == 0.0 and cell["measure_status"] == "NON_JOUEE"
    assert cell["verdict"] == "NON_MESURABLE"
    assert res["robustesse"]["verdict"] == "RIEN_D_ETABLI"


def test_cli_options_et_plafond_de_budget_local(capsys: pytest.CaptureFixture[str]) -> None:
    for sub in ("comparer", "tuile"):
        with pytest.raises(SystemExit) as fin:
            labo_main([sub, "--help"])
        assert fin.value.code == 0 and "--budget-s" in capsys.readouterr().out
    assert labo_main(["options"]) == 0
    assert "forbid_infiltrer = false" in capsys.readouterr().out
    assert labo_main(["comparer", "--budget-s", "999"]) == 2
    assert "refusé hors VM" in capsys.readouterr().err
    for bad in (
        ["comparer", "--variante", "nb_tours=9"],
        ["comparer", "--variante", "forbid_infiltrer=False"],
        ["comparer", "--reference", "difficulty=NORMAL"],
        ["comparer", "--joueurs", "7"],
        ["comparer", "--bots", ""],
        ["comparer", "--robuste", "--bots", "B3_ATTENTIF"],
        ["tuile", "#99"],
    ):
        assert labo_main(bad) == 2, bad
        assert capsys.readouterr().err.startswith("Erreur : ")
    court = ["--bots", "B1_DEBUTANT", "--max-paires", "24", "--workers", "1"]
    assert labo_main(["tuile", "#10", *court]) == 0
    assert "NON_MESURABLE" in capsys.readouterr().out
    assert labo_main(["comparer", "--bots", "B3_ATTENTIF", "--max-paires", "24", "--workers", "1"]) == 0
    assert "IDENTIQUE" in capsys.readouterr().out


def test_diagnostic_d_une_tuile() -> None:
    assert tile_diagnosis(2.1, 1.0, "IDENTIQUE") == "JAMAIS_BATIE"
    assert tile_diagnosis(4.9, 40.0, "EFFET_POSITIF") == "JAMAIS_BATIE"
    assert tile_diagnosis(16.7, 15.6, "NEGLIGEABLE") == "RAREMENT_BATIE"
    assert tile_diagnosis(60.0, 2.0, "NEGLIGEABLE") == "POUVOIR_MUET"
    assert tile_diagnosis(60.0, 0.0, "IDENTIQUE") == "POUVOIR_MUET"
    assert tile_diagnosis(75.0, 71.9, "EFFET_POSITIF") == "POUVOIR_UTILE"
    assert tile_diagnosis(75.0, 71.9, "EFFET_NEGATIF") == "POUVOIR_NUISIBLE"
    assert tile_diagnosis(35.4, 35.4, "NEGLIGEABLE") == "SANS_EFFET_NET"
    assert tile_diagnosis(35.4, 35.4, "INDETERMINE") == "A_PRECISER"


def test_etat_des_lieux_par_tuile(capsys: pytest.CaptureFixture[str]) -> None:
    # Le bot débutant ne bâtit aucune tuile ; le bot attentif bâtit ce Rêve presque toujours
    res = examen_tuiles(bots=("B1_DEBUTANT", "B3_ATTENTIF"), tiles=("#12", "#21"), pairs=24, workers=1)
    jamais, _, _, reve = res["lignes"]
    assert (jamais["bot"], jamais["tuile"], jamais["batie_pct"], jamais["diagnostic"]) == (
        "B1_DEBUTANT",
        "#12",
        0.0,
        "JAMAIS_BATIE",
    )
    assert jamais["tour_moyen_de_construction"] is None
    assert jamais["parties_changees_pct"] == 0.0
    assert (reve["bot"], reve["tuile"], reve["famille"], reve["n_paires"]) == ("B3_ATTENTIF", "#21", "REVE", 24)
    assert reve["batie_pct"] > 80.0 and reve["parties_changees_pct"] > 50.0
    assert 1.0 <= reve["tour_moyen_de_construction"] <= 7.0
    assert reve["declenchements_par_partie_batie"] > 0.0
    assert sum(res["bilan_par_bot"]["B3_ATTENTIF"].values()) == 2
    texte = render_examen(res)
    assert "#12 L'Ibijau" in texte and "JAMAIS_BATIE" in texte
    for bad in ({"tiles": ("#99",)}, {"bots": ("B9",)}, {"pairs": 8}, {"tiles": ()}):
        with pytest.raises(ValueError):
            examen_tuiles(workers=1, **bad)  # type: ignore[arg-type]
    court = ["examen", "--bots", "B1_DEBUTANT", "--tuiles", "#12", "--paires", "24", "--workers", "1"]
    assert labo_main(court) == 0
    assert "Bilan B1_DEBUTANT : JAMAIS_BATIE 1" in capsys.readouterr().out
    assert labo_main(["examen", "--budget-s", "999"]) == 2
    assert labo_main(["examen", "--tuiles", "#99"]) == 2


def test_la_cellule_porte_le_bot_qui_joue_vraiment() -> None:
    """Défaut corrigé le 24 déc. 2026 : deux bras qui nomment le même bot donnaient l'étiquette de `--bots`."""
    meme = Bras(bot="B2_FAMILIAL")
    (cell,) = compare(meme, meme, max_pairs=24, workers=1)["cellules"]
    assert cell["bot"] == "B2_FAMILIAL" and cell["famille_bot"] == "heuristique"
    # Sans bot sur les bras, la cellule garde celui de `bots` ; avec deux bots différents, elle nomme les deux
    (cell,) = compare(Bras(), Bras(), bots=("B3_ATTENTIF",), max_pairs=24, workers=1)["cellules"]
    assert cell["bot"] == "B3_ATTENTIF"
    (cell,) = compare(Bras(bot="B1_DEBUTANT"), Bras(bot="B2_FAMILIAL"), max_pairs=24, workers=1)["cellules"]
    assert cell["bot"] == "B1_DEBUTANT -> B2_FAMILIAL"


def test_comparer_se_restreint_aux_tables_avec_ou_sans_une_tuile() -> None:
    """Isoler une règle des cartes qui l'accompagnent : tables où une tuile siège, ou ne siège pas."""
    kw: dict[str, Any] = {"bots": ("B2_FAMILIAL",), "max_pairs": 24, "workers": 1}
    partout = compare(Bras(), Bras(), **kw)
    assert partout["tables_eligibles"] == 197 and "tables" not in partout
    sans = compare(Bras(), Bras(), sans_tuiles=("#16", "#07"), **kw)
    assert sans["tables_eligibles"] == 85
    assert sans["tables"] == {"avec": [], "sans": ["#07", "#16"]}
    assert "Tables : sans #07, #16 (85 tables)" in render_text(sans)
    avec = compare(Bras(), Bras(), avec_tuiles=("#07",), **kw)
    assert avec["tables_eligibles"] == 64 and avec["tables"] == {"avec": ["#07"], "sans": []}
    les_deux = compare(Bras(), Bras(), avec_tuiles=("#07",), sans_tuiles=("#16",), **kw)
    assert les_deux["tables_eligibles"] == 48
    with pytest.raises(ValueError, match="demandée et exclue"):
        compare(Bras(), Bras(), avec_tuiles=("#07",), sans_tuiles=("#07",), **kw)
    with pytest.raises(ValueError, match="Tuile inconnue"):
        compare(Bras(), Bras(), sans_tuiles=("#31",), **kw)


def test_le_constat_dit_par_quelle_voie_les_parties_finissent() -> None:
    (cell,) = compare(Bras(), Bras(), bots=("B3_ATTENTIF",), max_pairs=48, workers=1)["cellules"]
    voies = cell["fins_par_voie_pct"]
    assert set(voies) == {"eveil", "sommeil", "double"}
    for bras in ("reference", "variante"):
        total = sum(voies[v][bras] for v in voies)
        assert total == pytest.approx(cell["fins_anticipees_pct"]["reference"], abs=0.02)
    assert voies["sommeil"]["reference"] > 0.0  # le Sommeil du Patron arrive dans ce petit plan
    res = compare(Bras(), Bras(), bots=("B3_ATTENTIF",), max_pairs=24, workers=1)
    assert "Éveil" in render_text(res) and "Sommeil" in render_text(res)
