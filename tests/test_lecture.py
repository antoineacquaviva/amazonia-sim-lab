"""Lecture des résultats : chaque rubrique est expliquée, avec son unité (exigences B5 et B6)."""

from __future__ import annotations

from pathlib import Path

import pytest

from campaigns import lecture


def test_la_page_se_lit_et_chaque_rubrique_a_une_unite_et_un_sens() -> None:
    sections = lecture.sections()
    assert len(sections) >= 10
    assert sum(len(table) for _, table in sections) >= 500
    for _, table in sections:
        for cle, (unite, sens) in table.items():
            assert unite and len(sens) >= 8, cle
    assert lecture.rubrique("official_score_pt", "campagne") == ("points de forêt", "Écart de score officiel")
    assert (lecture.rubrique("score_officiel_arbres", "comparer") or ("",))[0] == "arbres"
    # La même rubrique peut avoir deux sens : celui de l'instrument l'emporte
    assert (lecture.rubrique("tuiles", "causes") or ("",))[0] == "par partie"
    assert (lecture.rubrique("tuiles", "synergies") or ("",))[0] == "liste"


def test_toutes_les_rubriques_de_la_campagne_sont_expliquees(tmp_path: Path) -> None:
    from campaigns.runner_s5 import run_campaign

    digest = run_campaign("smoke", workers=1, output_path=tmp_path / "smoke.json")
    assert lecture.rubriques_inconnues(digest) == []


def test_une_rubrique_absente_de_la_page_est_refusee() -> None:
    fichier = {
        "schema": "labo-v1",
        "cellules": [{"bot": "B3_ATTENTIF", "nouvelle_mesure_pct": 3.0, "score_officiel_arbres": {"ecart": 1.0, "ic95": [0, 2]}}],
        "tracabilite": {"commit": "abc", "chrono_ms": 12},
    }
    assert lecture.rubriques_inconnues(fichier) == ["chrono_ms", "nouvelle_mesure_pct"]
    # Les clés qui sont des données (bots, tuiles, Peuples, tours) ne sont pas des rubriques
    donnees = {"schema": "usages-v1", "par_usage": {"usage_inedit": {"perte_arbres": {"valeur": 1.0, "ic95": [0, 2]}}}}
    assert lecture.rubriques_inconnues(donnees) == []
    assert lecture.rubriques_inconnues({"B3_ATTENTIF": {"#17": {"MAMMIFERES": 1}}, "N4-MROH": 2, "3": 1}) == []


def test_le_detail_rend_chaque_chiffre_avec_son_unite_son_sens_et_sa_marge() -> None:
    fichier = {
        "schema_version": "1.0-rc5-pre-v1-validation-json-v2",
        "portraits_30_tuiles": {
            "#21": {
                "famille": "REVE",
                "delta_text_vs_neutral_pt": 1.5,
                "delta_text_vs_neutral_ci95": [0.4, 2.6],
                "built_rate_pct": 98.0,
            }
        },
        "paired_contrasts": {
            "P4_FORBID_INFILTRER": {"official_score_pt": {"mean": -3.4, "ci95_low": -4.6, "ci95_high": -2.2}}
        },
        "echelle_ecarts_apparies": {
            "steps": [{"from": "B3_ATTENTIF", "to": "B4_EXPERT", "delta_arbres": 0.4, "ci95_arbres": [-0.2, 1.0]}]
        },
    }
    assert lecture.rubriques_inconnues(fichier) == []
    lignes = lecture.detail(fichier, ["guerriere"]).splitlines()
    assert lignes[0].startswith("portraits_30_tuiles/#21/delta_text_vs_neutral_pt = 1.5 [0.4 ; 2.6] points de forêt — ")
    assert "Tour 7" in lignes[0]
    assert lignes[1].startswith("portraits_30_tuiles/#21/built_rate_pct = 98 % — ")
    assert len(lignes) == 2, "l'intervalle accompagne sa valeur, il ne fait pas une ligne à part"
    (sonde,) = lecture.detail(fichier, ["infiltrer"]).splitlines()
    assert sonde.startswith("paired_contrasts/P4_FORBID_INFILTRER/official_score_pt = -3.4 [-4.6 ; -2.2] points de forêt")
    (barreau,) = lecture.detail(fichier, ["steps"]).splitlines()
    assert "(B3_ATTENTIF B4_EXPERT) = 0.4 [-0.2 ; 1] arbres" in barreau
    assert lecture.detail(fichier, ["tambour"]).startswith("Aucun chiffre")


def test_l_unite_d_un_ensemble_l_emporte_sur_le_nom_de_ses_cles() -> None:
    """« alteree » est décrite en % chez `causes` : sous un compte par partie, elle reste un compte par partie."""
    fichier = {
        "schema_version": "1.0-rc5-pre-v1-validation-json-v2",
        "paired_contrasts": {},
        "portraits_30_tuiles": {"#21": {"b4_n_paired": 128, "b4_built_rate_pct": 99.2}},
        "baseline_double_horizon": {"B3_ATTENTIF": {"bga_pauses_per_turn_by_n": {"3": 4.3}}},
        "s3_entonnoir_et_credit_contrefactuel": {
            "funnel_and_ledger": {
                "machine_fates_per_game": {"alteree": 1.7, "etouffe_toucan": 0.2},
                "machine_fates_share_pct": {"alteree": 6.0, "etouffe_toucan": 0.9},
            }
        },
    }
    assert lecture.rubriques_inconnues(fichier) == []
    par_partie, part = lecture.detail(fichier, ["alteree"]).splitlines()
    assert "machine_fates_per_game/alteree = 1.7 par partie — " in par_partie
    assert "machine_fates_share_pct/alteree = 6 % — " in part
    assert "machine_fates_share_pct/etouffe_toucan = 0.9 % — " in lecture.detail(fichier, ["share", "toucan"])
    assert "bga_pauses_per_turn_by_n/3 = 4.3 par tour — " in lecture.detail(fichier, ["pauses"])
    nombre, taux = lecture.detail(fichier, ["b4_"]).splitlines()
    assert "b4_n_paired = 128 nombre — " in nombre and "b4_built_rate_pct = 99.2 % — " in taux


def test_la_reference_d_un_ecart_est_un_niveau_dans_l_unite_de_l_ecart() -> None:
    comparaison = {
        "schema": "labo-comparaison-v1",
        "cellules": [
            {
                "score_officiel_arbres": {"ecart": 0.5, "ic95": [0.1, 0.9], "reference": 32.0},
                "score_officiel_pct_foret": {"ecart": 1.0, "ic95": [0.2, 1.8], "reference": 62.0},
            }
        ],
    }
    lignes = lecture.detail(comparaison, ["reference"]).splitlines()
    assert any("score_officiel_arbres/reference = 32 arbres" in ligne for ligne in lignes), lignes
    assert any("score_officiel_pct_foret/reference = 62 % de forêt" in ligne for ligne in lignes), lignes


def test_une_rubrique_decrite_deux_fois_dans_la_meme_section_est_une_erreur(tmp_path: Path) -> None:
    page = tmp_path / "page.md"
    page.write_text(
        "## `causes`\n\n| Rubrique | Unité | Sens |\n| --- | --- | --- |\n| `x_pct` | % | Une part |\n| `x_pct` | % | Autre chose |\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="deux fois"):
        lecture.sections(page)
