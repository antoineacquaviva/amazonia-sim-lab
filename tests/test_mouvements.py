"""Rapport « ce qui a bougé » (exigence E4) : vide entre deux versions identiques, non vide après un vrai changement."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pytest

from campaigns import mouvements
from campaigns import registre as reg
from scripts import verbes
from scripts.labo import main as labo_main

ROOT = Path(__file__).resolve().parent.parent


def _fiche(
    libelle: str, valeur: float, marge: float | None = 0.5, *, bots: tuple[str, ...] = ("B3_ATTENTIF",), source: str = "a"
) -> dict[str, Any]:
    resultat: dict[str, Any] = {"valeur": valeur, "unite": "arbres"}
    if marge is not None:
        resultat["ic95"] = [valeur - marge, valeur + marge]
    return {
        "id": f"{source}/{libelle}",
        "instrument": "usages",
        "libelle": libelle,
        "bots": list(bots),
        "resultat": resultat,
        "taille": {"blocs": 16},
        "source": {"nom": source},
    }


def test_le_rapport_est_vide_entre_deux_versions_identiques() -> None:
    fiches = [_fiche("sans le Tambour", 4.7), _fiche("sans les Rêves", 0.2), _fiche("parties jouées", 96.0, None)]
    bilan = mouvements.comparer(fiches, [dict(f) for f in fiches])
    assert bilan.vide and bilan.comparees == 3 and bilan.identiques == 3
    assert mouvements.rendre(bilan, "A", "B") == "Rien n'a bougé de A à B : 3 mesures comparées, toutes identiques."


def test_le_rapport_liste_les_ecarts_qui_depassent_leur_marge() -> None:
    avant = [
        _fiche("sans le Tambour", 4.7),
        _fiche("sans les Rêves", 0.2),
        _fiche("sans sanctuaire", 0.0),
        _fiche("parties jouées", 96.0, None),
        _fiche("mesure retirée", 1.0),
    ]
    apres = [
        _fiche("sans le Tambour", 2.1),  # −2,6 pour une marge de 0,71 : a bougé
        _fiche("sans les Rêves", 0.5),  # +0,3 pour une marge de 0,71 : a changé, sous sa marge
        _fiche("sans sanctuaire", 0.0),  # identique
        _fiche("parties jouées", 192.0, None),  # sans marge pour en juger
        _fiche("mesure nouvelle", 3.0),
    ]
    bilan = mouvements.comparer(avant, apres)
    assert not bilan.vide and bilan.comparees == 4 and bilan.identiques == 1
    assert [m.libelle for m in bilan.depassent] == ["sans le Tambour"]
    assert bilan.depassent[0].marge == pytest.approx(0.5 * 2**0.5)
    assert [m.libelle for m in bilan.sous_la_marge] == ["sans les Rêves"]
    assert [m.libelle for m in bilan.sans_marge] == ["parties jouées"]
    assert (bilan.seulement_avant, bilan.seulement_apres) == (1, 1)
    texte = mouvements.rendre(bilan, "A", "B")
    assert "4 mesures comparées, 1 dépassent leur marge." in texte.splitlines()[0]
    assert "- sans le Tambour · B3_ATTENTIF : 4.70 → 2.10 arbres (écart -2.60, marge ±0.71)" in texte
    assert "1 ont changé sans dépasser leur marge" in texte and "1 seulement dans A" in texte
    assert "sans les Rêves" not in texte, "sous sa marge : comptée, pas listée"
    assert "sans les Rêves" in mouvements.rendre(bilan, "A", "B", limite=None)


def test_une_mesure_se_reconnait_a_son_instrument_son_libelle_ses_bots_et_son_unite() -> None:
    avant = [_fiche("sans le Tambour", 4.7, bots=("B3_ATTENTIF",)), _fiche("sans le Tambour", 3.0, bots=("B4_EXPERT",))]
    apres = [_fiche("sans le Tambour", 4.7, bots=("B3_ATTENTIF",)), _fiche("sans le Tambour", 1.0, bots=("B4_EXPERT",))]
    bilan = mouvements.comparer(avant, apres)
    assert bilan.identiques == 1 and [m.bots for m in bilan.depassent] == [("B4_EXPERT",)]
    # Une mesure recopiée à l'identique compte une fois ; deux valeurs sous le même libellé ne se comparent pas
    copies = [*avant, dict(avant[0])]
    assert mouvements.comparer(copies, apres).comparees == 2
    doubles = [*avant, _fiche("sans le Tambour", 9.9, bots=("B3_ATTENTIF",))]
    bilan = mouvements.comparer(doubles, apres)
    assert bilan.ambigues == 1 and bilan.comparees == 1


def test_les_plus_surs_viennent_en_tete_et_la_liste_est_bornee() -> None:
    avant = [_fiche(f"mesure {i:02d}", 0.0) for i in range(20)]
    apres = [_fiche(f"mesure {i:02d}", 1.0 + i) for i in range(20)]
    bilan = mouvements.comparer(avant, apres)
    assert [m.libelle for m in bilan.depassent[:2]] == ["mesure 19", "mesure 18"]
    texte = mouvements.rendre(bilan, "A", "B", limite=5)
    assert texte.count("\n- ") == 5 and "… et 15 autres (--tout)." in texte


def test_le_catalogue_rejoue_deux_fois_sur_le_meme_code_ne_bouge_pas(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Le chemin de « bouge --depuis » : mêmes essais, mêmes tirages, donc mêmes fiches si le code est le même."""
    from campaigns import catalogue

    une = [e for e in catalogue.entrees() if e.essai[0] == "causes"][:1]
    assert une, "le catalogue a une question jouée par « causes »"
    monkeypatch.setattr(catalogue, "entrees", lambda *a, **k: une)
    avant, manques_avant = verbes.jouer_les_essais(ROOT, tmp_path, "avant")
    apres, manques_apres = verbes.jouer_les_essais(ROOT, tmp_path, "apres")
    assert not manques_avant and not manques_apres and avant
    bilan = mouvements.comparer(avant, apres)
    assert bilan.vide and bilan.comparees == len(reg.sans_repetitions(avant)) > 0


def test_la_commande_bouge_lit_deux_calculs_du_registre(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from scripts import registre as depot

    fiches = [
        _fiche("sans le Tambour", 4.7, source="avant-regle"),
        _fiche("sans le Tambour", 2.1, source="apres-regle"),
        _fiche("sans les Rêves", 0.2, source="avant-regle"),
        _fiche("sans les Rêves", 0.2, source="apres-regle"),
    ]
    monkeypatch.setattr(depot, "lire_registre", lambda **_k: fiches)
    assert labo_main(["bouge", "--avant", "avant-regle", "--apres", "apres-regle", "--hors-ligne"]) == 0
    sortie = capsys.readouterr().out
    assert "Ce qui a bougé de avant-regle à apres-regle : 2 mesures comparées, 1 dépassent leur marge." in sortie
    assert labo_main(["bouge", "--avant", "avant-regle", "--apres", "avant-regle", "--hors-ligne"]) == 0
    assert "Rien n'a bougé" in capsys.readouterr().out
    assert labo_main(["bouge", "--avant", "inconnu", "--apres", "apres-regle", "--hors-ligne"]) == 2
    assert "Calcul inconnu du registre : inconnu" in capsys.readouterr().err
    with pytest.raises(ValueError, match="--avant et --apres"):
        verbes.bouge(argparse.Namespace(avant=None, apres=None, depuis=None, tout=False, hors_ligne=True))


def test_aucun_instrument_n_importe_le_rapport() -> None:
    """Les modules d'après fusion ne doivent changer l'empreinte d'aucune mesure."""
    hors_mesure = {"registre", "catalogue", "lecture", "controle", "mouvements"}
    for commande, entree in reg.INSTRUMENTS.items():
        assert not (hors_mesure & set(reg.modules_de_mesure(ROOT, entree))), commande
