"""Pré-tir : le programme qui enchaîne la campagne d'origine et les mesures du labo."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from campaigns.labo import parse_overrides
from campaigns.programme import ETAPES, NOMS, REGLAGES, SCHEMA, assembler, pre_tir
from engine.state import GameConfig
from scripts.labo import main as labo_main
from scripts.pre_tir import main as pre_tir_main
from scripts.tir import valider_commande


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
    """Les douze étapes tournent, le rapport est écrit, et une reprise ne rejoue rien."""
    lignes: list[str] = []
    rapport = pre_tir(taille="smoke", workers=2, dossier=tmp_path, etiquette="essai", journal=lignes.append)
    assert rapport["schema"] == SCHEMA and rapport["taille"] == "smoke"
    assert list(rapport["etapes"]) == list(NOMS) and len(NOMS) == len(ETAPES) == 12
    for nom, fiche in rapport["etapes"].items():
        assert fiche["texte"].strip() and fiche["resultat"], nom
        assert json.loads((tmp_path / "etapes_smoke" / f"{nom}.json").read_text(encoding="utf-8"))["texte"] == fiche["texte"]
    md = (tmp_path / "pre_tir_essai_smoke.md").read_text(encoding="utf-8")
    for etape in ETAPES:
        assert f"## {etape.titre}" in md
    for attendu in ("Part de la chance", "Synergies entre tuiles", "sur 100 arbres au départ", "Regret de B3_ATTENTIF"):
        assert attendu in md, attendu
    assert json.loads((tmp_path / "pre_tir_essai_smoke.json").read_text(encoding="utf-8"))["etapes"].keys() == rapport["etapes"].keys()
    assert sum("en cours" in ligne for ligne in lignes) == 12

    # Reprise : tout est relu, rien n'est rejoué, et les constats sont les mêmes
    lignes.clear()
    repris = pre_tir(taille="smoke", workers=2, dossier=tmp_path, etiquette="essai", reprendre=True, journal=lignes.append)
    assert not any("en cours" in ligne for ligne in lignes) and sum("reprise" in ligne for ligne in lignes) == 12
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


def test_une_etape_en_echec_n_arrete_pas_les_autres(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from campaigns import programme

    def casse(taille: str, workers: int) -> tuple[dict[str, object], str]:
        raise RuntimeError("panne simulée")

    etapes = tuple(programme.Etape(e.nom, e.titre, casse) if e.nom == "chance" else e for e in programme.ETAPES)
    monkeypatch.setattr(programme, "ETAPES", etapes)
    rapport = pre_tir(taille="smoke", workers=1, etapes=("chance", "causes"), dossier=tmp_path)
    assert rapport["echecs"] == ["chance"] and rapport["etapes"]["chance"]["echec"] is True
    # Le message, puis la fin de la trace : elle dit où chercher
    assert "panne simulée" in rapport["etapes"]["chance"]["texte"] and "in casse" in rapport["etapes"]["chance"]["texte"]
    assert rapport["etapes"]["causes"]["resultat"] and "echec" not in rapport["etapes"]["causes"]
    # L'étape en échec n'est pas écrite : une reprise la rejoue, sans rejouer l'autre
    assert not (tmp_path / "etapes_smoke" / "chance.json").exists() and (tmp_path / "etapes_smoke" / "causes.json").exists()
    assert "Étapes en échec" in (tmp_path / f"pre_tir_{rapport['etiquette']}_smoke.md").read_text(encoding="utf-8")
    monkeypatch.undo()
    lignes: list[str] = []
    repris = pre_tir(taille="smoke", workers=1, etapes=("chance", "causes"), dossier=tmp_path, reprendre=True, journal=lignes.append)
    assert repris["echecs"] == [] and repris["etapes"]["chance"]["resultat"]
    assert sum("en cours" in ligne for ligne in lignes) == 1 and sum("reprise" in ligne for ligne in lignes) == 1


def test_le_pre_tir_se_joue_en_tir_a_la_demande(capsys: pytest.CaptureFixture[str]) -> None:
    assert valider_commande(["pretir", "--taille", "agile", "--etiquette", "labo-mesure"])[0] == "pretir"
    # Le tir complet aussi, depuis l'accord de l'auteur du 24 déc. 2026 ; les options du tir restent réservées
    assert valider_commande(["pretir", "--taille", "full", "--etapes", "campagne,chance"])[0] == "pretir"
    with pytest.raises(ValueError, match="Options ajoutées par le tir"):
        valider_commande(["pretir", "--taille", "full", "--vm"])
    # Par le labo : la plus petite taille partout, les autres seulement avec --vm
    assert labo_main(["pretir", "--taille", "agile"]) == 2
    assert "refusé hors VM" in capsys.readouterr().err
    assert labo_main(["pretir", "--etapes", "causes", "--workers", "1"]) == 0
    sortie = capsys.readouterr().out
    assert sortie.startswith("# Pré-tir") and "## Cause des défaites" in sortie


def test_la_reprise_rejoue_une_etape_dont_le_code_de_mesure_a_change(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """La clé de la reprise couvre campaigns/ : une mesure corrigée ne passe pas pour déjà jouée."""
    from campaigns import programme

    assert programme.empreinte_de_mesure() != programme.compute_engine_bots_sha256()
    pre_tir(taille="smoke", workers=1, etapes=("causes",), dossier=tmp_path)
    lignes: list[str] = []
    pre_tir(taille="smoke", workers=1, etapes=("causes",), dossier=tmp_path, reprendre=True, journal=lignes.append)
    assert sum("reprise" in ligne for ligne in lignes) == 1
    monkeypatch.setattr(programme, "empreinte_de_mesure", lambda: "0" * 64)
    lignes.clear()
    rapport = pre_tir(taille="smoke", workers=1, etapes=("causes",), dossier=tmp_path, reprendre=True, journal=lignes.append)
    assert sum("en cours" in ligne for ligne in lignes) == 1 and not any("reprise" in ligne for ligne in lignes)
    assert rapport["tracabilite"]["code_de_mesure_sha256"] == "0" * 16


def test_l_empreinte_de_mesure_suit_les_fichiers_de_campagne(tmp_path: Path) -> None:
    from campaigns.programme import empreinte_de_mesure

    for dossier, fichier in (("engine", "a.py"), ("bots", "b.py"), ("campaigns", "c.py"), ("contracts", "t.json")):
        (tmp_path / dossier).mkdir()
        (tmp_path / dossier / fichier).write_text("x = 1\n", encoding="utf-8")
    avant = empreinte_de_mesure(tmp_path)
    assert avant == empreinte_de_mesure(tmp_path)
    for dossier, fichier in (("engine", "a.py"), ("bots", "b.py"), ("campaigns", "c.py"), ("contracts", "t.json")):
        (tmp_path / dossier / fichier).write_text("x = 2\n", encoding="utf-8")
        apres = empreinte_de_mesure(tmp_path)
        assert apres != avant, dossier
        avant = apres


def test_une_fiche_tronquee_est_rejouee_et_une_etape_seule_garde_les_autres(tmp_path: Path) -> None:
    pre_tir(taille="smoke", workers=1, etapes=("chance", "causes"), dossier=tmp_path, etiquette="essai")
    fichier = tmp_path / "etapes_smoke" / "chance.json"
    assert not list((tmp_path / "etapes_smoke").glob("*.tmp"))
    # Une seule étape rejouée : le rapport garde l'autre, lue sur le disque, dans l'ordre du programme
    rapport = pre_tir(taille="smoke", workers=1, etapes=("causes",), dossier=tmp_path, etiquette="essai")
    assert list(rapport["etapes"]) == ["chance", "causes"]
    markdown = (tmp_path / "pre_tir_essai_smoke.md").read_text(encoding="utf-8")
    assert "## Part de la chance" in markdown and "## Cause des défaites" in markdown
    # Une fiche coupée en cours d'écriture ne bloque pas la reprise : l'étape est rejouée
    fichier.write_text(fichier.read_text(encoding="utf-8")[:200], encoding="utf-8")
    lignes: list[str] = []
    repris = pre_tir(
        taille="smoke", workers=1, etapes=("chance", "causes"), dossier=tmp_path, etiquette="essai", reprendre=True, journal=lignes.append
    )
    assert repris["echecs"] == [] and repris["etapes"]["chance"]["resultat"]
    assert sum("en cours" in ligne for ligne in lignes) == 1 and sum("reprise" in ligne for ligne in lignes) == 1


def test_plusieurs_tirs_partiels_se_reunissent_en_un_rapport(tmp_path: Path) -> None:
    """Le tir complet se joue en plusieurs tirs à la fois : leurs rapports partiels n'en font qu'un."""
    un = pre_tir(taille="smoke", workers=1, etapes=("campagne", "causes"), dossier=tmp_path / "a", etiquette="a")
    deux = pre_tir(taille="smoke", workers=1, etapes=("chance",), dossier=tmp_path / "b", etiquette="b")
    # Le rapport complet de la campagne voyage dans l'étape, et s'écrit à part
    assert un["etapes"]["campagne"]["resultat"]["digest"]["traceability"]["total_games_simulated"] > 0
    ecrit = json.loads((tmp_path / "a" / "pre_tir_a_smoke.json").read_text(encoding="utf-8"))
    assert "digest" not in ecrit["etapes"]["campagne"]["resultat"]
    assert ecrit["etapes"]["campagne"]["resultat"]["rapport_complet"] == "campagne_a_smoke.json"
    assert (tmp_path / "a" / "campagne_a_smoke.json").stat().st_size > 10_000

    reuni = assembler([deux, un], etiquette="ensemble", dossier=tmp_path / "c")
    assert list(reuni["etapes"]) == ["campagne", "chance", "causes"]  # ordre du programme, pas celui des tirs
    assert reuni["echecs"] == [] and "banc" in reuni["etapes_manquantes"] and len(reuni["etapes_manquantes"]) == 9
    assert reuni["tracabilite"]["rapports_reunis"] == 2
    assert reuni["tracabilite"]["secondes_de_jeu"] == pytest.approx(
        un["tracabilite"]["secondes_de_jeu"] + deux["tracabilite"]["secondes_de_jeu"], abs=0.11
    )
    markdown = (tmp_path / "c" / "pre_tir_ensemble_smoke.md").read_text(encoding="utf-8")
    assert "Rapport réuni à partir de 2 tirs" in markdown and "Étapes absentes de ce rapport" in markdown
    assert (tmp_path / "c" / "campagne_ensemble_smoke.json").exists()

    with pytest.raises(ValueError, match="figure dans deux rapports"):
        assembler([un, un], dossier=tmp_path / "d")
    autre_code = {**deux, "tracabilite": {**deux["tracabilite"], "code_de_mesure_sha256": "0" * 16}}
    with pytest.raises(ValueError, match="même code de mesure"):
        assembler([un, autre_code], dossier=tmp_path / "d")
    with pytest.raises(ValueError, match="même taille"):
        assembler([un, {**deux, "taille": "agile"}], dossier=tmp_path / "d")
    with pytest.raises(ValueError, match="Aucun rapport"):
        assembler([], dossier=tmp_path / "d")
