"""Pré-tir : le programme qui enchaîne la campagne d'origine et les mesures du labo."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from campaigns.labo import parse_overrides
from campaigns.programme import ETAPES, NOMS, REGLAGES, SCHEMA, pre_tir
from engine.state import GameConfig
from scripts.pre_tir import main as pre_tir_main


def test_les_reglages_du_programme_sont_des_options_que_le_moteur_accepte() -> None:
    noms = [nom for nom, _, _, _ in REGLAGES]
    assert len(set(noms)) == len(noms) >= 20
    for nom, libelle, reference, variante in REGLAGES:
        assert libelle and variante, nom
        for options in (reference, variante):
            kw = dict(parse_overrides(options))
            GameConfig(peuples=("M", "R", "O", "H"), **kw)  # lève une erreur si l'option est refusée
        assert parse_overrides(reference) != parse_overrides(variante), nom


def test_programme_complet_a_la_plus_petite_taille(tmp_path: Path) -> None:
    """Les onze étapes tournent, le rapport est écrit, et une reprise ne rejoue rien."""
    lignes: list[str] = []
    rapport = pre_tir(taille="smoke", workers=2, dossier=tmp_path, etiquette="essai", journal=lignes.append)
    assert rapport["schema"] == SCHEMA and rapport["taille"] == "smoke"
    assert list(rapport["etapes"]) == list(NOMS) and len(NOMS) == len(ETAPES) == 11
    for nom, fiche in rapport["etapes"].items():
        assert fiche["texte"].strip() and fiche["resultat"], nom
        assert json.loads((tmp_path / "etapes_smoke" / f"{nom}.json").read_text(encoding="utf-8"))["texte"] == fiche["texte"]
    md = (tmp_path / "pre_tir_essai_smoke.md").read_text(encoding="utf-8")
    for etape in ETAPES:
        assert f"## {etape.titre}" in md
    for attendu in ("Part de la chance", "Synergies entre tuiles", "sur 100 arbres au départ", "Regret de B3_ATTENTIF"):
        assert attendu in md, attendu
    assert json.loads((tmp_path / "pre_tir_essai_smoke.json").read_text(encoding="utf-8"))["etapes"].keys() == rapport["etapes"].keys()
    assert sum("en cours" in ligne for ligne in lignes) == 11

    # Reprise : tout est relu, rien n'est rejoué, et les constats sont les mêmes
    lignes.clear()
    repris = pre_tir(taille="smoke", workers=2, dossier=tmp_path, etiquette="essai", reprendre=True, journal=lignes.append)
    assert not any("en cours" in ligne for ligne in lignes) and sum("reprise" in ligne for ligne in lignes) == 11
    assert {n: f["texte"] for n, f in repris["etapes"].items()} == {n: f["texte"] for n, f in rapport["etapes"].items()}


def test_etapes_choisies_garde_fous_et_commande(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    partiel = pre_tir(taille="smoke", workers=1, etapes=("causes", "chance"), dossier=tmp_path)
    assert list(partiel["etapes"]) == ["chance", "causes"]  # dans l'ordre du programme
    with pytest.raises(ValueError):
        pre_tir(taille="immense", dossier=tmp_path)
    with pytest.raises(ValueError):
        pre_tir(taille="smoke", etapes=("inconnue",), dossier=tmp_path)
    # Hors VM, seule la plus petite taille est permise
    assert pre_tir_main(["--agile"]) == 2 and pre_tir_main(["--full", "--workers", "8"]) == 2
    assert "refusé hors VM" in capsys.readouterr().err
    assert pre_tir_main(["--smoke", "--etapes", "causes", "--sortie", str(tmp_path / "cli"), "--workers", "1"]) == 0
    sortie = capsys.readouterr().out
    assert "Cause des défaites : finie" in sortie and "Rapport :" in sortie
    assert pre_tir_main(["--smoke", "--etapes", "inconnue"]) == 2
