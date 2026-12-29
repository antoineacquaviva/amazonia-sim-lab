"""Suite de tests complète des 3 Lecteurs cloisonnés v1.0, réserve M4 & Page de convergence."""

from __future__ import annotations

import ast
import json
import pathlib
import random
from fractions import Fraction

import pytest

from analysis.lecteurs_v1 import (
    CERCLES_197,
    MODE_CONFIRMATION_M4,
    MODE_EXPLORATION_M2_M3,
    POINTS_OUVERTS_4,
    THEMES_INTERDITS_ZL01,
    TOTAL_DEPARTS_PRESAGES_NORMAL,
    TOTAL_TABLES_NORMAL,
    Constat,
    DetailParseError,
    HoldoutBlockedError,
    HygieneLexicaleError,
    Preuve,
    Provenance,
    Repere,
    Statut,
    actives,
    adapt_p1_ablations,
    adapt_p2_rejeux,
    adapt_p3_equipes,
    analyser_lecteur1,
    analyser_lecteur2,
    analyser_lecteur3,
    arbre_5_tests_jeu_vs_bot,
    borne_si_zero,
    build_forced_starts_for_difficulty,
    canonical_weight,
    decomposer_decompte_2_4,
    detecter_violations_hygiene,
    enforce_seed_holdout,
    enumerer_cercles_2_3,
    evaluer_chx2_permutation,
    evaluer_expositions_2_11,
    evaluer_rejeu_2_9,
    evaluer_trio_2_12,
    executer_convergence_complete,
    faits_lr_o1,
    is_holdout_seed,
    load_intentions_statuts,
    mots_autorises,
    parse_detail,
    parse_detail_safe,
    partition_seeds,
    resserrer_vers_moyenne_30_cartes,
    valider_constat_convention_c,
    valider_hygiene_markdown,
    verifier_capteur,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.lecteur2_garde_fou import fourchette
from campaigns.sonde_candidat import run_candidat_journal_game, run_sonde_p1_trio
from engine.assises import ALL_197_CIRCLES

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "analysis" / "lecteurs_v1"
INTENTIONS_DOC = ROOT / "docs" / "lecteurs_v1" / "amazonia_intentions_reponses_2026-12-29_1106.md"


def _non_holdout_seed(start: int = 1) -> int:
    s = start
    while is_holdout_seed(s):
        s += 1
    return s


def _holdout_seed(start: int = 0) -> int:
    s = start
    while not is_holdout_seed(s):
        s += 1
    return s


def _synthetic_journal(
    *,
    peuples: tuple[str, ...] = ("MAMMIFERES", "REPTILES", "OISEAUX"),
    circle_id: int = 1,
    difficulty: str = "NORMAL",
    presage_id: str | None = "#01",
    presage_famille: str = "EVEIL",
    scenario_seed: int | None = None,
    bot_seed: int = 0,
    agent_kind: str = "B3_ATTENTIF",
    convention_entraide: bool | None = True,
    tour_fin: int = 7,
    outcome: str = "DECOMPTE_FINAL",
    arbres: list[int] | None = None,
    souches: list[int] | None = None,
    symboles: int = 2,
    conversions: int = 2,
    score_final: int | None = None,
    presage_atteint_tour7: bool = False,
    projected_t7: dict | None = None,
    operations: list[dict] | None = None,
    decisions: list[dict] | None = None,
) -> dict:
    n = len(peuples)
    if scenario_seed is None:
        scenario_seed = _non_holdout_seed(10)
    a_v = arbres if arbres is not None else [6] * n
    s_v = souches if souches is not None else [2] * n
    if score_final is None:
        score_final = sum(a_v) + conversions
    m = 11 * n
    acts = list(next(c for c in CERCLES_197 if c.circle_id == circle_id).active_tiles)
    turns = [
        {
            "tour": t,
            "arbres_par_secteur": list(a_v) if t == tour_fin else [11 - min(t, 3)] * n,
            "souches_par_secteur": list(s_v) if t == tour_fin else [min(t, 2)] * n,
            "secteurs_rases": [
                (a_v[i] == 0 and s_v[i] == 0) if t == tour_fin else False
                for i in range(n)
            ],
        }
        for t in range(1, tour_fin + 1)
    ]
    decs = (
        decisions
        if decisions is not None
        else [
            {"tour": t, "seat": s, "phase": "2_POSE", "context": "POSE", "source_id": "COEUR", "nb_options_legales": 2}
            for t in range(1, tour_fin + 1)
            for s in range(n)
        ]
    )
    ops = operations if operations is not None else []
    return {
        "meta": {
            "circle_id": circle_id,
            "n_players": n,
            "peuples": list(peuples),
            "difficulty": difficulty,
            "active_tiles": acts,
            "presage_id": presage_id,
            "presage_famille": presage_famille,
            "presage_seuil_initial": 9,
            "scenario_seed": scenario_seed,
            "bot_seed": bot_seed,
            "agent_kind": agent_kind,
            "convention_entraide": convention_entraide,
        },
        "peuples": list(peuples),
        "difficulty": difficulty,
        "decisions": decs,
        "operations": ops,
        "summaries": [],
        "turns": turns,
        "projected_t7": projected_t7,
        "result": {
            "tour_fin": tour_fin,
            "outcome": outcome,
            "arbres_avant_repousse_par_secteur": list(a_v),
            "souches_avant_repousse_par_secteur": list(s_v),
            "symboles_repousse": symboles,
            "conversions_effectives": conversions,
            "score_final": score_final,
            "ratio_score": score_final / m,
            "presage_atteint_tour7": presage_atteint_tour7,
        },
    }


# --- 1. Cloisonnement strict par AST ---


def test_ast_cloisonnement_strict_des_3_lecteurs() -> None:
    lecteurs = {
        "lecteur1_causal",
        "lecteur2_garde_fou",
        "lecteur3_scenes",
    }
    interdits_globaux = {"engine", "bots", "campaigns"}

    for py_file in sorted(PKG.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        imports: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module)

        for imp in imports:
            top = imp.split(".")[0]
            assert top not in interdits_globaux, f"{py_file.name} importe {imp}"
            if py_file.stem in lecteurs:
                assert "convergence" not in imp, f"{py_file.name} ne doit pas importer convergence"
                for other in lecteurs - {py_file.stem}:
                    assert other not in imp, f"Import croisé interdit : {py_file.name} -> {imp}"


# --- 2. parse_detail strict & pondération canonique 197 / 579 ---


def test_parse_detail_strict_et_ponderation_197_579() -> None:
    assert parse_detail("") == {}
    assert parse_detail("jeton=0:MAMMIFERES:ABATTEUSE;dice=2,5;public_sous_30=0") == {
        "jeton": "0:MAMMIFERES:ABATTEUSE",
        "dice": "2,5",
        "public_sous_30": "0",
    }
    for bad in ("sans_egal", "a=1;;b=2", "a=1;a=2", "=val", "cle espace=1"):
        with pytest.raises(DetailParseError):
            parse_detail(bad)

    parsed, errs = parse_detail_safe("a=1;a=2;sans_egal")
    assert parsed["a"] == "ND"
    assert len(errs) >= 2

    assert len(CERCLES_197) == TOTAL_TABLES_NORMAL == 197
    par_n = {n: sum(1 for c in CERCLES_197 if c.n_players == n) for n in (3, 4, 5, 6)}
    assert par_n == {3: 20, 4: 45, 5: 72, 6: 60}
    forced = build_forced_starts_for_difficulty("NORMAL")
    assert len(forced) == TOTAL_DEPARTS_PRESAGES_NORMAL == 579
    assert canonical_weight({"active_tiles": ["#01", "#03", "#05"]}, plan="force") == pytest.approx(1.0 / 3.0)
    assert canonical_weight({"active_tiles": ["#02", "#04"]}, plan="force") == pytest.approx(1.0)
    assert canonical_weight({"active_tiles": ["#01", "#03"]}, plan="naturel") == pytest.approx(1.0)


# --- 3. Réserve déterministe de graines Marche 4 ---


def test_seed_holdout_marche4() -> None:
    explo, sealed = partition_seeds(range(300))
    assert len(explo) + len(sealed) == 300
    assert 70 <= len(sealed) <= 130  # environ 1/3

    j_open = _synthetic_journal(scenario_seed=_non_holdout_seed(1))
    j_seal = _synthetic_journal(scenario_seed=_holdout_seed(1))

    with pytest.raises(HoldoutBlockedError):
        enforce_seed_holdout([j_open, j_seal], mode=MODE_EXPLORATION_M2_M3, policy="block")

    ret_f, aud_f = enforce_seed_holdout([j_open, j_seal], mode=MODE_EXPLORATION_M2_M3, policy="filter")
    assert len(ret_f) == 1
    assert aud_f.n_sealed_detected == 1
    assert not aud_f.unsealed_m4

    ret_m4, aud_m4 = enforce_seed_holdout([j_open, j_seal], mode=MODE_CONFIRMATION_M4, policy="block")
    assert len(ret_m4) == 2
    assert aud_m4.unsealed_m4

    with pytest.raises(HoldoutBlockedError):
        analyser_lecteur1([j_seal], holdout_mode=MODE_EXPLORATION_M2_M3, holdout_policy="block")
    with pytest.raises(HoldoutBlockedError):
        analyser_lecteur2([j_seal], holdout_mode=MODE_EXPLORATION_M2_M3, holdout_policy="block")
    with pytest.raises(HoldoutBlockedError):
        analyser_lecteur3([j_seal], holdout_mode=MODE_EXPLORATION_M2_M3, holdout_policy="block")


# --- 4. Garde ZL-01 & hygiène lexicale / éditoriale ---


def test_garde_zl01_et_hygiene_lexicale() -> None:
    statuts = load_intentions_statuts(INTENTIONS_DOC)
    assert statuts
    for oid in POINTS_OUVERTS_4:
        assert statuts[oid] is Statut.OUVERT

    for theme in THEMES_INTERDITS_ZL01:
        with pytest.raises(ValueError, match="ZL-01"):
            verifier_capteur("GC-TEST", {theme}, None, statuts)

    with pytest.raises(ValueError, match="verbatim"):
        verifier_capteur("ISS-T", {"score"}, Repere(0.5, Provenance.AUTEUR_CHIFFRE, "VER-1", ""), statuts)

    with pytest.raises(ValueError, match="DEC-1.e"):
        verifier_capteur(
            "DEC-T",
            {"choix"},
            Repere(0.5, Provenance.AUTEUR_QUALITATIF, "DEC-1.e", "citation"),
            statuts,
        )

    c_conv = Constat("X", ("VER-1",), {}, "B3", 0.5, None, 10, Preuve.SIGNAL, Repere(0.5, Provenance.CONVENTION))
    assert "au-dessus" not in mots_autorises(c_conv)
    assert valider_constat_convention_c("Le résultat est conforme et validé.") != []

    mauvais_md = "Victoire nette, p-value faible, conforme, sans colonnes."
    viols = detecter_violations_hygiene(mauvais_md, exiger_colonnes_tailles=True)
    assert any("mot_binaire_interdit:victoire" in v for v in viols)
    assert any("jargon_interdit:p-value" in v for v in viols)
    assert any("verdict_interdit:conforme" in v for v in viols)
    assert any("colonnes_tailles_manquantes" in v for v in viols)

    bon_md = (
        "Citation exacte : « Un degré de réussite ».\n\n"
        "| Repère | 3J | 4J | 5J | 6J |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Ratio | 50,0 % | 50,0 % | 50,0 % | 50,0 % |\n"
    )
    valider_hygiene_markdown(bon_md, exiger_colonnes_tailles=True)

    # Citation autorisée contenant un mot binaire tolérée uniquement entre guillemets verbatim
    cit_md = (
        "Rappel verbatim : « il n’y a pas de défaite il n’y a que des victoires plus ou moins réussies ».\n\n"
        "| Repère | 3J | 4J | 5J | 6J |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Ratio | 50,0 % | 50,0 % | 50,0 % | 50,0 % |\n"
    )
    valider_hygiene_markdown(cit_md, exiger_colonnes_tailles=True)

    with pytest.raises(HygieneLexicaleError):
        valider_hygiene_markdown("Hors cible sur 3J/4J/5J/6J", exiger_colonnes_tailles=False)


# --- 5. Tous les cas de recette §2.17 du Lecteur 3 ---


def test_lecteur3_cas_de_recette_2_17() -> None:
    attendu = {3: (4, 32), 4: (6, 42), 5: (8, 53), 6: (9, 63)}
    for n, (bas, haut) in attendu.items():
        for y in range(11 * n + 1):
            for t in range(1, 8):
                assert faits_lr_o1(n, t, y) == {
                    "avant_t5": t <= 4,
                    "sous_15": y <= bas,
                    "sur_95": y >= haut,
                }

    comb = enumerer_cercles_2_3()
    assert comb["nb_cercles"] == 197
    assert comb["nb_sans_presage"] == 3
    assert comb["nb_departs_avec_presage"] == 576
    assert comb["nb_paires_departs"] == 1158
    assert all(comb["couverture_par_tuile"][i] == 64 for i in range(1, 31))
    assert Fraction(comb["part_sommeil_exacte"]) == Fraction(314, 985)
    assert len(actives("MRO")) == 6

    # Ligne 1 : 4J, T4, A=39, S=3, B=5, C=3
    r1 = decomposer_decompte_2_4(4, 4, 39, 3, 5, 3, 42)
    assert r1["compte_juste"] is True
    assert r1["y_calcule"] == 42
    assert r1["avant_t5"] is True and r1["sur_95"] is True
    assert r1["motifs_dedupliques"] == ["avant_t5", "sur_95"]
    assert r1["symboles_non_convertis"] == 2
    assert r1["identite_ok"] is True

    # Ligne 2 : Y annoncé à 41 -> compte incohérent, T reste testable
    r2 = decomposer_decompte_2_4(4, 4, 39, 3, 5, 3, 41)
    assert r2["compte_juste"] is False
    assert r2["sous_15"] is None and r2["sur_95"] is None
    assert r2["avant_t5"] is True

    # Ligne 3 : T7 avec Présage atteint au terme
    j_t7 = _synthetic_journal(tour_fin=7, outcome="DECOMPTE_FINAL", presage_atteint_tour7=True)
    res_l3 = analyser_lecteur3([j_t7])
    assert res_l3["presages"]["#01"]["fins_t7"] == 1
    assert res_l3["presages"]["#01"]["presage_atteint_tour7"] == 1
    assert res_l3["presages"]["#01"]["t1_t3"] == 0

    # Ligne 4 : T6 projection absente -> fin officielle gardée
    j_t6 = _synthetic_journal(tour_fin=6, outcome="TRIOMPHE_EVEIL", projected_t7=None)
    res_t6 = analyser_lecteur3([j_t6])
    assert res_t6["presages"]["#01"]["t5_t6"] == 1

    # Ligne 5 : secteur rasé au dernier tour -> aucune élimination déduite
    j_rase = _synthetic_journal(arbres=[0, 6, 6], souches=[0, 2, 2], conversions=2, score_final=14)
    res_rase = analyser_lecteur3([j_rase])
    assert res_rase["decompositions_2_4"][0]["compte_juste"] is True

    # Ligne 6 : photos seules sans événement attribuable -> "inconnu", jamais 0/False
    ex = evaluer_expositions_2_11(
        mise_en_jeu_attestee=None,
        construction_ordinaire_attestee=None,
        origine_events=(),
    )
    assert ex["construction_ordinaire_attestee"] == "inconnu"
    assert ex["mise_en_jeu_attestee"] == "inconnu"

    # Ligne 7 : scores (25, 29) et (29, 25)
    rj7 = evaluer_rejeu_2_9({"a": [25, 29], "b": [29, 25]})
    assert rj7["diff_moyenne"] == 0.0
    assert rj7["diff_absolue_moyenne"] == 4.0
    assert rj7["inversion_selon_avenir"] is True

    # Ligne 8 : même score mais menu futur distinct
    rj8 = evaluer_rejeu_2_9(
        {"a": [25], "b": [25]},
        menus_futurs_par_option={
            "a": [frozenset({(2, 0, "POSE", "COEUR", 2)})],
            "b": [frozenset({(2, 0, "POSE", "COEUR", 3)})],
        },
    )
    assert rj8["ouverture_possibilites"] is True

    # Ligne 9 : Trio A=27, K=25, I=28 -> V=2, F=-1, R=3
    t9 = evaluer_trio_2_12(27, 25, 28, first_divergence_tour=3)
    assert (t9["V"], t9["F"], t9["R"]) == (2, -1, 3)
    assert t9["identite_ok"] is True

    # Ligne 10 : bras manquant / graine non alignée
    _, inc_p1 = adapt_p1_ablations([("#01", (j_t7, j_t6))])
    assert inc_p1 and inc_p1[0]["motif"] == "bras_manquant"
    s1 = _non_holdout_seed(1)
    s2 = _non_holdout_seed(s1 + 1)
    _, inc_p2 = adapt_p2_rejeux(
        [(j_t7, 0, {"0": [_synthetic_journal(scenario_seed=s1)], "1": [_synthetic_journal(scenario_seed=s2)]})]
    )
    assert inc_p2 and inc_p2[0]["motif"] == "graines_avenir_non_alignees"
    _, inc_p3 = adapt_p3_equipes(
        [("mixte", (_synthetic_journal(scenario_seed=s1), _synthetic_journal(scenario_seed=s2)))]
    )
    assert inc_p3 and inc_p3[0]["motif"] == "paire_p3_non_alignee"


# --- 6. Capteurs spécifiques Lecteur 1 & Lecteur 2 ---


def test_capteurs_specifiques_l1_et_l2() -> None:
    ops = [
        {
            "tour": 1,
            "col": 0,
            "phase": "2_POSE",
            "source_kind": "P1_COEUR",
            "action": "PIOCHE_MACHINE_SECRETE",
            "detail": "seat=0;jeton=0:MAMMIFERES:ABATTEUSE;dice=2,5;public_sous_30=0",
        },
        {
            "tour": 1,
            "col": 0,
            "phase": "2_POSE",
            "source_kind": "P1_COEUR",
            "action": "OISEAUX_DE_RETENU",
            "detail": "seat=2;jeton=0:MAMMIFERES:ABATTEUSE;die_kept=5",
        },
        {
            "tour": 1,
            "col": 0,
            "phase": "3_OUVERTURE_ASSAUT",
            "source_kind": "P3_CARTE",
            "action": "DEPLACEMENT_OUVERTURE",
            "detail": "jeton=0:MAMMIFERES:ABATTEUSE;decideur_seat=0;col_avant=1;col_apres=2",
        },
        {
            "tour": 1,
            "col": 2,
            "phase": "4_ASSAUT",
            "source_kind": "P1_COEUR",
            "action": "DEPLACEMENT_PARCELLE_VIDEE",
            "detail": "cause_jeton=0:MAMMIFERES:ABATTEUSE;jeton_deplace=0:MAMMIFERES:BULLDOZER;parcelle_avant=1;parcelle_apres=2",
        },
    ]
    j_sec = _synthetic_journal(operations=ops)
    r1 = analyser_lecteur1([j_sec])
    assert r1["modules"]["M3"]["alerte_car4_ouverture_ou_cascade"] is False
    assert r1["modules"]["M3"]["oiseaux_de_retenu_count"] == 1
    assert r1["modules"]["M3"]["cascades_intra_secteur_descriptif"] == 1
    assert r1["modules"]["M3"]["regimes_jetons_secrets"].get("A", 0) == 1
    assert set(r1["modules"]["M1"]["passivite_main_vide_pose"].keys()) == {"1", "2", "3", ">=4"}

    # Lecteur 2 : borne_si_zero, fourchette déterministe, resserrement, permutation, arbre 5 tests
    assert borne_si_zero(100) == pytest.approx(0.03)
    lot = {("d1",): {1: 0.4, 2: 0.6, 3: 0.5}}
    f1 = fourchette(lot, n_tirages=200, rng=random.Random(7))
    f2 = fourchette(lot, n_tirages=200, rng=random.Random(7))
    assert f1 == f2 and f1[0] <= f1[1]

    sh = resserrer_vers_moyenne_30_cartes({"#01": 10.0, "#02": 0.0})
    assert sh["#01"]["brut"] == 10.0 and sh["#01"]["resserre"] is not None
    assert sh["#01"]["resserre"] < 10.0

    # Rejeu synthétique pour evaluer_chx2_permutation
    s_a, s_b = _non_holdout_seed(10), _non_holdout_seed(20)
    j_orig = _synthetic_journal(scenario_seed=s_a)
    rejeux, _ = adapt_p2_rejeux(
        [
            (
                j_orig,
                0,
                {
                    "0": [_synthetic_journal(scenario_seed=s_a, arbres=[8, 8, 8], conversions=2, score_final=26),
                          _synthetic_journal(scenario_seed=s_b, arbres=[4, 4, 4], conversions=2, score_final=14)],
                    "1": [_synthetic_journal(scenario_seed=s_a, arbres=[4, 4, 4], conversions=2, score_final=14),
                          _synthetic_journal(scenario_seed=s_b, arbres=[8, 8, 8], conversions=2, score_final=26)],
                },
            )
        ]
    )
    perm = evaluer_chx2_permutation(rejeux[0], n_perm=100, seed=0)
    assert perm["plus_petit_ecart_decelable_arbres"] is not None
    assert perm["classe"] in {"Vraie décision", "Sans relief", "À option dominante", "Issue dépendant de la suite"}

    arb_jeu = arbre_5_tests_jeu_vs_bot(
        concordance_3_familles=True,
        pente_b6_stable=True,
        reperes_b0_b1_separes=True,
        regret_p2_faible=True,
        ablation_p1_et_var3_concordants=True,
    )
    assert arb_jeu["diagnostic"] == "tient probablement au jeu"
    arb_bot = arbre_5_tests_jeu_vs_bot(
        concordance_3_familles=False,
        pente_b6_stable=True,
        reperes_b0_b1_separes=True,
        regret_p2_faible=True,
        ablation_p1_et_var3_concordants=True,
    )
    assert arb_bot["diagnostic"] == "tient probablement au joueur simulé"
    arb_ind = arbre_5_tests_jeu_vs_bot(
        concordance_3_familles=True,
        pente_b6_stable=None,
        reperes_b0_b1_separes=True,
        regret_p2_faible=True,
        ablation_p1_et_var3_concordants=True,
    )
    assert arb_ind["diagnostic"] == "indéterminé, à porter sur table"


# --- 7. Flux complet bout-en-bout sur mini-lot réel v1_0_candidat ---


def test_flux_complet_reel_v1_0_candidat() -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3 and "#01" in c.active_tiles)
    pres = "#01"
    tile_p1 = circle.active_tiles[0]
    seed1 = _non_holdout_seed(1)
    seed2 = _non_holdout_seed(seed1 + 1)

    j_b3 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B3_ATTENTIF", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    j_b3_nc = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B3_SANS_APPARIEMENT", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    j_b4 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B4_EXPERT", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    j_b6 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B6_ROLLOUT", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    j_b1 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B1_DEBUTANT", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    j_b0 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B0_UNIFORME", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    j_dif = run_candidat_journal_game(
        circle.peuples, "DIFFICILE", kind="B3_ATTENTIF", centrale_id=pres, scenario_seed=seed1, bot_seed=0
    )
    trio_p1 = run_sonde_p1_trio(
        circle, "NORMAL", pres, tile_p1, kind="B3_ATTENTIF", scenario_seed=seed1, bot_seed=0
    )
    # Rejeu P2 aligné à graines communes sur deux variantes de décisions réelles
    j_b3_s2 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B3_ATTENTIF", centrale_id=pres, scenario_seed=seed2, bot_seed=0
    )
    j_b4_s2 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B4_EXPERT", centrale_id=pres, scenario_seed=seed2, bot_seed=0
    )
    p2_rejeu = {
        "journal": j_b3,
        "decision_idx": 0,
        "b1_choice": "0",
        "branches": {
            "0": [j_b3, j_b3_s2],
            "1": [j_b4, j_b4_s2],
        },
    }

    res = executer_convergence_complete(
        [j_b3, j_b3_nc, j_b4, j_b6, j_b1, j_b0, j_dif],
        ablations=[trio_p1],
        rejeux=[p2_rejeu],
        equipes=[("convention_vs_sans", (j_b3, j_b3_nc))],
        holdout_mode=MODE_EXPLORATION_M2_M3,
        holdout_policy="block",
        strict_details=True,
        titre_lot="Mini-lot réel v1_0_candidat",
    )

    m0 = res["lecteur1"]["modules"]["M0"]
    assert m0["m0_1_nb_anomalies_contrat"] == 0
    assert m0["m0_1_nb_anomalies_comptables"] == 0
    assert m0["m0_1_nb_anomalies_details"] == 0

    for nom_md, md in (
        ("L1", res["lecteur1"]["markdown"]),
        ("L2", res["lecteur2"]["markdown"]),
        ("L3", res["lecteur3"]["markdown"]),
        ("CV", res["convergence"]["markdown"]),
    ):
        valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte=nom_md)

    nb_lignes = res["convergence"]["nb_lignes"]
    assert 60 <= nb_lignes <= 90, f"Page de convergence hors [60, 90] lignes : {nb_lignes}"
    assert res["convergence"]["couple_scenes"]["temoin"] is not None
    assert res["convergence"]["couple_scenes"]["contre_scene"] is not None
    assert res["convergence"]["sonde_depart_12_vs_23"]["depart_12_normal"]["3J"] is not None
    assert res["convergence"]["sonde_depart_12_vs_23"]["depart_23_difficile"]["3J"] is not None

    # Vérifie sérialisation JSON stricte sans NaN / Inf
    verifier_sans_nan(res)
    payload = json.dumps(res, ensure_ascii=False, allow_nan=False)
    assert len(payload) > 1000


def test_adapt_p3_auto_pairing_canonical_names() -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3 and "#01" in c.active_tiles)
    seed = _non_holdout_seed(42)

    j_b3 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B3_ATTENTIF", centrale_id="#01", scenario_seed=seed, bot_seed=0
    )
    j_b3_nc = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B3_SANS_APPARIEMENT", centrale_id="#01", scenario_seed=seed, bot_seed=0
    )
    j_b4 = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B4_EXPERT", centrale_id="#01", scenario_seed=seed, bot_seed=0
    )
    j_b4_nc = run_candidat_journal_game(
        circle.peuples, "NORMAL", kind="B4_SANS_APPARIEMENT", centrale_id="#01", scenario_seed=seed, bot_seed=0
    )

    from analysis.lecteurs_v1.journal_io import load_typed_journal

    tjs = [
        load_typed_journal(j_b3, plan="naturel"),
        load_typed_journal(j_b3_nc, plan="naturel"),
        load_typed_journal(j_b4, plan="naturel"),
        load_typed_journal(j_b4_nc, plan="naturel"),
    ]
    # Also ensure a different plan does not cross-pair
    tj_b4_force = load_typed_journal(j_b4_nc, plan="force")
    tjs.append(tj_b4_force)

    paires, inc = adapt_p3_equipes((), auto_pair_journals=tjs)
    assert inc == []
    assert len(paires) == 2
    noms = sorted(p.nom_contraste for p in paires)
    assert noms == ["convention_vs_muet:B3", "convention_vs_muet:B4"]
    assert all(p.variante.plan == p.reference.plan == "naturel" for p in paires)

