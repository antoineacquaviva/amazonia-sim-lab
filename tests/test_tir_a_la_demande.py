"""Tir à la demande : validation des demandes, exécution et aller-retour par une branche tir/NOM."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from scripts.tir import (
    DEMANDE,
    RESULTAT_JSON,
    RESULTAT_TXT,
    demander,
    executer,
    lire,
    menage,
    valider_commande,
    valider_nom,
)
from scripts.tir import main as tir_main

COURT: str = "comparer --bots B3_ATTENTIF --max-paires 24 --workers 1"


def _git(depot: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=depot, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def test_nom_et_commande_valides_seulement() -> None:
    assert valider_nom("examen-b4-2026") == "examen-b4-2026"
    for bad in ("", "Examen", "a b", "../x", "tir/x", "-x", "x" * 42):
        with pytest.raises(ValueError):
            valider_nom(bad)
    assert valider_commande(["examen", "--bots", "B4_EXPERT"]) == ["examen", "--bots", "B4_EXPERT"]
    assert valider_commande(COURT.split())[0] == "comparer"
    for bad in (
        [],
        ["options"],
        ["rm", "-rf", "/"],
        ["examen", "--vm"],
        ["examen", "--sortie=x.json"],
        ["comparer", "--json"],
        ["comparer", "--option-inconnue"],
        ["tuile"],
    ):
        with pytest.raises(ValueError):
            valider_commande(bad)


def test_executer_ecrit_le_constat(tmp_path: Path) -> None:
    assert executer(tmp_path, COURT) == 0
    texte = (tmp_path / RESULTAT_TXT).read_text(encoding="utf-8")
    assert texte.startswith("Tir : labo.py comparer") and "IDENTIQUE" in texte and "code 0" in texte
    assert json.loads((tmp_path / RESULTAT_JSON).read_text(encoding="utf-8"))["schema"] == "labo-v1"

    # Sans commande dans l'environnement, la demande vient du fichier de la branche
    autre = tmp_path / "autre"
    (autre / "tirs").mkdir(parents=True)
    (autre / DEMANDE).write_text(json.dumps({"commande": COURT.split()}), encoding="utf-8")
    assert executer(autre, "") == 0
    assert "IDENTIQUE" in (autre / RESULTAT_TXT).read_text(encoding="utf-8")

    # Une demande refusée laisse une trace lisible, sans rien lancer
    refus = tmp_path / "refus"
    assert executer(refus, "options") == 2
    assert "Erreur : Un tir joue une commande du labo" in (refus / RESULTAT_TXT).read_text(encoding="utf-8")
    assert executer(refus, "comparer --variante forbid_infiltrer=oui") == 2
    assert "Valeur illisible pour forbid_infiltrer" in (refus / RESULTAT_TXT).read_text(encoding="utf-8")


def test_aller_retour_par_une_branche_de_tir(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    distant = tmp_path / "distant.git"
    depot = tmp_path / "depot"
    _git(tmp_path, "init", "--quiet", "--bare", str(distant))
    _git(tmp_path, "init", "--quiet", str(depot))
    for cle, valeur in (("user.name", "Test"), ("user.email", "test@example.invalid")):
        _git(depot, "config", cle, valeur)
    (depot / "LISEZMOI").write_text("depot de test\n", encoding="utf-8")
    _git(depot, "add", "LISEZMOI")
    _git(depot, "commit", "--quiet", "-m", "base")
    _git(depot, "remote", "add", "origin", str(distant))

    assert demander("essai", COURT.split(), depot) == "tir/essai"
    demande = json.loads(_git(distant, "show", f"tir/essai:{DEMANDE}"))
    assert demande == {"commande": COURT.split()}
    assert _git(depot, "branch", "--list", "tir/essai") == ""  # rien ne reste en local
    assert _git(depot, "worktree", "list").count("\n") == 0
    assert not (depot / "tirs").exists()
    with pytest.raises(ValueError, match="existe déjà"):
        demander("essai", COURT.split(), depot)
    assert lire("essai", depot) is None

    # Le workflow verse le résultat sur la branche du tir
    robot = tmp_path / "robot"
    _git(tmp_path, "clone", "--quiet", "--branch", "tir/essai", str(distant), str(robot))
    for cle, valeur in (("user.name", "Robot"), ("user.email", "robot@example.invalid")):
        _git(robot, "config", cle, valeur)
    assert executer(robot, "") == 0
    _git(robot, "add", "-f", RESULTAT_TXT, RESULTAT_JSON)
    _git(robot, "commit", "--quiet", "-m", "tir: résultat")
    _git(robot, "push", "--quiet", "origin", "HEAD:tir/essai")
    constat = lire("essai", depot)
    assert constat is not None and "IDENTIQUE" in constat

    # Le ménage : rien tant que le résultat n'est pas au registre, ni tant que la branche est récente
    assert "0 branche(s) supprimée(s)" in menage(0, depot) and "sans résultat au registre : tir/essai" in menage(0, depot)
    registre = tmp_path / "registre"
    _git(tmp_path, "clone", "--quiet", str(distant), str(registre))
    for cle, valeur in (("user.name", "Robot"), ("user.email", "robot@example.invalid")):
        _git(registre, "config", cle, valeur)
    _git(registre, "checkout", "--quiet", "--orphan", "registre")
    (registre / "resultats").mkdir()
    (registre / "resultats" / "tir-essai.txt").write_text(constat + "\n", encoding="utf-8")
    _git(registre, "add", "resultats")
    _git(registre, "commit", "--quiet", "-m", "registre")
    _git(registre, "push", "--quiet", "origin", "registre")
    assert "1 gardée(s) (moins de 7 jour(s))" in menage(7, depot)
    assert _git(distant, "branch", "--list", "tir/essai") != ""
    # Ancienne et déjà au registre : supprimée, et le constat se lit toujours
    assert "- supprimée : tir/essai" in menage(0, depot)
    assert _git(distant, "branch", "--list", "tir/essai") == ""
    assert _git(distant, "branch", "--list", "registre") != ""
    assert lire("essai", depot) == constat
    assert lire("jamais-demande", depot) is None
    with pytest.raises(ValueError):
        menage(-1, depot)

    assert tir_main(["demander", "Mauvais Nom", "--", "examen"]) == 2
    assert tir_main(["demander", "ok", "--", "options"]) == 2
    assert "Erreur" in capsys.readouterr().err
