"""Catalogue des questions et interface commune (exigences B1 à B6, C1 à C4)."""

from __future__ import annotations

import json
import platform
from pathlib import Path

import pytest

from campaigns import catalogue, lecture
from campaigns import registre as reg
from campaigns.study import MODULES_DE_L_ETUDE, Study, fingerprint
from scripts import verbes
from scripts.labo import build_parser
from scripts.labo import main as labo_main

ROOT = Path(__file__).resolve().parent.parent
ENTREES = catalogue.entrees()


def test_les_douze_questions_du_guide_y_sont_completes() -> None:
    assert len(ENTREES) == 12
    assert len({e.question for e in ENTREES}) == 12
    for e in ENTREES:
        assert e.question.endswith("?"), e.question
        assert e.commande and e.essai and e.niveau and e.duree and e.unite and e.lire and e.ne_dit_pas and e.mots
        # La commande d'essai est bien la commande de l'entrée, à sa plus petite taille
        assert e.essai[0] == e.instrument or e.essai[0] in e.commandes, e.question


@pytest.mark.parametrize("entree", ENTREES, ids=[e.question for e in ENTREES])
def test_chaque_entree_se_joue_et_son_resultat_se_lit(
    entree: catalogue.Entree, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Une commande cassée, une rubrique non expliquée ou un constat trop long font échouer ce test."""
    sortie = tmp_path / "resultat.json"
    assert labo_main([*entree.essai, "--sortie", str(sortie)]) == 0
    affiche = capsys.readouterr().out
    resultat = json.loads(sortie.read_text(encoding="utf-8"))
    if "--json" not in entree.essai:
        assert len(affiche.rstrip().splitlines()) <= verbes.LIGNES_MAX, affiche
    if entree.essai[0] == "explorer":
        assert "--json" in entree.essai or verbes.PISTE in affiche
        return
    assert lecture.rubriques_inconnues(resultat) == []
    assert "Niveau 1" in affiche and "Réserve : joueurs simulés" in affiche and "Rejeu : labo.py " in affiche
    fiches = reg.construire_fiches(resultat, source="essai", date="2026-12-24", commande=list(entree.essai), versions=lambda i: {})
    assert fiches[0]["resultat"] is not None, "le registre sait extraire au moins une mesure de cet instrument"


def test_ce_que_le_simulateur_ne_sait_pas_mesurer_est_dit_avec_sa_raison() -> None:
    for mot in ("plaisir", "clarté", "frustration", "durée ressentie", "durée"):
        (avertissement,) = catalogue.avertissements([mot])
        assert avertissement.startswith("Non mesurable : "), mot
    assert catalogue.avertissements(["passe", "de", "confirmation", "agréable"])[0].startswith("Non mesurable")
    for mot in ("Tambour", "plonger", "prolonger", "allonger", "éclaircie"):
        assert catalogue.avertissements([mot]) == [], mot
    assert not any(a.startswith("Non mesurable") for a in catalogue.avertissements(["clairière"]))


def test_un_angle_mort_des_bots_est_rappele_avant_tout_chiffre() -> None:
    lignes = catalogue.angles_morts()
    assert len(lignes) >= 6
    for mots, quoi, mesure, commande in lignes:
        assert mots and quoi and commande, quoi
        assert any(c.isdigit() for c in mesure), f"chaque angle mort a son chiffre : {quoi}"
        build_parser().parse_args(__import__("shlex").split(commande))
    (veillee,) = catalogue.avertissements(["Veillée", "des", "Racines"])
    assert veillee.startswith("Angle mort des bots : ") and "sanctuaire" in veillee
    assert catalogue.avertissements(["coeur"])[0].startswith("Angle mort des bots")
    assert catalogue.avertissements(["cœurs"])[0].startswith("Angle mort des bots")
    assert catalogue.avertissements(["sanctuaires"])[0].startswith("Angle mort des bots")
    assert catalogue.avertissements(["clairière"])[0].startswith("Angle mort des bots")


def test_le_catalogue_n_existe_qu_une_fois() -> None:
    """Aucune autre page ne recopie la liste : les guides renvoient à la commande."""
    autres = [p for p in (ROOT / "docs").glob("*.md") if p.name != "CATALOGUE_DES_QUESTIONS.md"]
    autres += [ROOT / "AGENTS.md", ROOT / ".claude" / "skills" / "labo-amazonia" / "SKILL.md"]
    questions = [e.question for e in ENTREES]
    for page in autres:
        texte = page.read_text(encoding="utf-8")
        recopiees = [q for q in questions if q in texte]
        assert len(recopiees) <= 2, f"{page.name} recopie le catalogue : {recopiees}"


def test_six_verbes_un_seul_point_d_entree() -> None:
    parser = build_parser()
    commandes = parser._subparsers._group_actions[0].choices  # type: ignore[union-attr]
    for verbe in ("consulter", "explorer", "comparer", "rejouer", "approfondir", "suivre"):
        assert verbe in commandes, verbe
    # Les commandes d'avant restent valables
    for ancienne in ("etude", "tuile", "examen", "epreuve", "banc", "chance", "synergies", "apport", "enjeux", "usages", "causes"):
        assert ancienne in commandes, ancienne
    args = parser.parse_args(["approfondir", "mon-tir", "--", "comparer", "--variante", "forbid_infiltrer=true"])
    assert args.nom == "mon-tir" and args.reste[-3:] == ["comparer", "--variante", "forbid_infiltrer=true"]


def test_explorer_accepte_les_alias_francais_de_comparer(tmp_path: Path) -> None:
    sortie_en = tmp_path / "en.json"
    sortie_fr = tmp_path / "fr.json"
    assert labo_main(["explorer", "infiltration", "--bot", "B3", "--pairs", "2", "--seed", "100000", "--difficulty", "NORMAL", "--json", "--sortie", str(sortie_en)]) == 0
    assert labo_main(["explorer", "infiltration", "--bots", "B3_ATTENTIF", "--paires", "2", "--graine", "100000", "--difficulte", "NORMAL", "--json", "--sortie", str(sortie_fr)]) == 0
    assert json.loads(sortie_en.read_text(encoding="utf-8"))["replay"] == json.loads(sortie_fr.read_text(encoding="utf-8"))["replay"]


def test_consulter_detail_absent_propose_la_commande(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    fichier = tmp_path / "vide.json"
    fichier.write_text(json.dumps({"schema": "labo-v1", "cellules": []}), encoding="utf-8")
    assert labo_main(["consulter", "--detail", str(fichier), "--hors-ligne", "chance"]) == 0
    sortie = capsys.readouterr().out
    assert "Aucun chiffre pour « chance »" in sortie
    assert "Pour le mesurer : labo.py chance" in sortie


def test_un_constat_long_est_ramene_a_vingt_lignes() -> None:
    long_constat = "\n".join(["en-tête", *[f"ligne {i}" for i in range(40)], "Traçabilité : commit abc"])
    court = verbes.raccourcir("comparer", long_constat, verbes.LIGNES_MAX - 1).splitlines()
    assert len(court) == verbes.LIGNES_MAX - 1
    assert court[0] == "en-tête" and court[-1] == "Traçabilité : commit abc" and "--tout" in court[-2]
    assert verbes.raccourcir("comparer", "une\ndeux", 19) == "une\ndeux"


def test_une_exploration_ne_conclut_jamais(capsys: pytest.CaptureFixture[str]) -> None:
    assert labo_main(["explorer", "infiltration", "--pairs", "2"]) == 0
    affiche = capsys.readouterr().out
    assert "Piste, pas une mesure" in affiche
    bas = affiche.lower()
    assert "établi" not in bas and "négligeable" not in bas


def test_un_code_de_rejeu_passe_d_une_machine_a_l_autre(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # La liste des modules de l'étude suit ses imports
    assert tuple(reg.modules_de_mesure(ROOT, "study")) == MODULES_DE_L_ETUDE
    empreinte = fingerprint()
    jeton = Study("infiltration", pairs=2).token(empreinte)
    # Un autre interpréteur ne change pas l'empreinte : le code reste valable
    monkeypatch.setattr(platform, "python_version", lambda: "3.11.99")
    monkeypatch.setattr(platform, "python_implementation", lambda: "PyPy")
    assert fingerprint() == empreinte
    assert Study.parse(jeton, fingerprint()) == Study("infiltration", pairs=2)
    # Un fichier de mesure sans rapport non plus ; un module de l'étude, si
    copie = tmp_path / "copie"
    for dossier in ("engine", "bots", "campaigns", "contracts"):
        (copie / dossier).mkdir(parents=True)
        for fichier in (ROOT / dossier).glob("*.*"):
            (copie / dossier / fichier.name).write_bytes(fichier.read_bytes())
    assert fingerprint(copie) == empreinte
    (copie / "campaigns" / "registre.py").write_text("# sans rapport\n", encoding="utf-8")
    (copie / "campaigns" / "usages.py").write_text("# sans rapport\n", encoding="utf-8")
    assert fingerprint(copie) == empreinte
    (copie / "campaigns" / "stats.py").write_text("# changé\n", encoding="utf-8")
    assert fingerprint(copie) != empreinte
