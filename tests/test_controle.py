"""Contrôle des bots, journal des essais (exigences D1 à D4)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from campaigns import controle
from scripts.labo import main as labo_main

ROOT = Path(__file__).resolve().parent.parent
ANCIEN = ROOT / "data" / "digests" / "banc_feat-simulation-research.json"
ACTUEL = ROOT / "data" / "digests" / "banc_fusion_rc5.json"


def _etats(chemin: Path, page: Path = controle.PAGE) -> dict[str, str]:
    banc = json.loads(chemin.read_text(encoding="utf-8"))
    return {ligne["code"]: ligne["etat"] for ligne in controle.controler(banc, page)}


def test_alerte_sur_l_ancien_bot_attentif_et_feu_vert_sur_l_actuel() -> None:
    assert set(_etats(ANCIEN).values()) == {"ALERTE"}
    assert set(_etats(ACTUEL).values()) == {"feu vert"}
    assert set(_etats(ACTUEL)) == {
        "attentif_moins_familial",
        "ecart_attentif_expert",
        "tuile_la_moins_batie",
        "regret_attentif_moins_hasard",
    }


def test_les_valeurs_du_controle_sont_celles_du_banc() -> None:
    banc = json.loads(ACTUEL.read_text(encoding="utf-8"))
    vues = controle.mesures_du_banc(banc)
    echelle = banc["echelle"]
    attendu = echelle["B3_ATTENTIF"]["score_arbres"]["moyenne"] - echelle["B2_FAMILIAL"]["score_arbres"]["moyenne"]
    valeur, ic, _ = vues["attentif_moins_familial"]
    assert valeur == pytest.approx(attendu, abs=0.01)
    assert ic is not None and ic[0] < valeur < ic[1], "l'écart est apparié : il vient avec son intervalle"
    moins_batie, _, tuile = vues["tuile_la_moins_batie"]
    b3, b4 = echelle["B3_ATTENTIF"]["tuile_batie_pct"], echelle["B4_EXPERT"]["tuile_batie_pct"]
    assert moins_batie == min(max(b3[t], b4[t]) for t in b3) and tuile.startswith("tuile #")


def test_changer_un_seuil_ne_demande_aucune_ligne_de_code(tmp_path: Path) -> None:
    page = tmp_path / "CONTROLE.md"
    texte = controle.PAGE.read_text(encoding="utf-8")
    assert "| moins de | 8 arbres | `attentif_moins_familial` |" in texte
    page.write_text(texte.replace("| moins de | 8 arbres |", "| moins de | 20 arbres |"), encoding="utf-8")
    assert _etats(ACTUEL, page)["attentif_moins_familial"] == "ALERTE"
    assert controle.seuils(page)["attentif_moins_familial"][2] == 20.0


def test_un_banc_incomplet_dit_ce_qu_il_ne_mesure_pas() -> None:
    lignes = controle.controler({"echelle": {"B3_ATTENTIF": {"score_arbres": {"moyenne": 35.0}}}})
    assert {ligne["etat"] for ligne in lignes} == {"non mesuré"}
    assert "non mesurée" in controle.rendre_controle({}, lignes, source="essai")


def test_la_commande_rend_un_code_d_alerte(capsys: pytest.CaptureFixture[str]) -> None:
    assert labo_main(["controle", "--fichier", str(ACTUEL)]) == 0
    assert "feu vert sur les 4 épreuves" in capsys.readouterr().out
    assert labo_main(["controle", "--fichier", str(ANCIEN)]) == 1
    affiche = capsys.readouterr().out
    assert "4 alerte(s)" in affiche and affiche.count("[ALERTE]") == 4


def test_le_banc_d_un_pre_tir_se_controle_aussi(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Le pré-tir range son banc parmi ses étapes : le contrôle va l'y chercher."""
    banc = json.loads(ACTUEL.read_text(encoding="utf-8"))
    pre_tir = {"schema": "pre-tir-v1", "taille": "full", "etapes": {"banc": {"etape": "banc", "resultat": banc}}}
    fichier = tmp_path / "pre_tir.json"
    fichier.write_text(json.dumps(pre_tir), encoding="utf-8")
    assert labo_main(["controle", "--fichier", str(fichier)]) == 0
    assert "feu vert sur les 4 épreuves" in capsys.readouterr().out
    fichier.write_text(json.dumps({"schema": "pre-tir-v1", "etapes": {}}), encoding="utf-8")
    assert labo_main(["controle", "--fichier", str(fichier)]) == 2
    assert "Aucun banc commun" in capsys.readouterr().err


def test_le_journal_garde_les_huit_premiers_essais_reussis_ou_non() -> None:
    journal = (ROOT / "docs" / "JOURNAL_DES_BOTS.md").read_text(encoding="utf-8")
    essais = [ligne for ligne in journal.splitlines() if ligne.startswith("### ")]
    assert len(essais) >= 8
    assert journal.count("**Décision :**") >= 8
    assert "abandonné" in journal and "gardé" in journal
