"""Tests de l'instrument Marche 2 (`campaigns/marche2_candidat.py`) et de l'assembleur de rapports."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from analysis.lecteurs_v1 import is_holdout_seed, valider_hygiene_markdown
from campaigns import registre as reg
from campaigns.marche2_candidat import (
    derive_exploration_seeds,
    executer_marche2,
    is_holdout_seed_m4,
    resolve_marche2_bot,
)
from scripts.generer_rapports_marche2 import assemble_and_read
from scripts.labo import main as labo_main


def test_derive_exploration_seeds_et_alias_bot() -> None:
    assert resolve_marche2_bot("B0_ALEATOIRE") == "B0_UNIFORME"
    assert resolve_marche2_bot("B3_ATTENTIF") == "B3_ATTENTIF"
    with pytest.raises(ValueError, match="inconnu"):
        resolve_marche2_bot("BOT_INEXISTANT")

    for cid in (1, 10, 42, 100, 197):
        sc1, bt1 = derive_exploration_seeds(20261229, cid, "NAT", 0)
        sc2, bt2 = derive_exploration_seeds(20261229, cid, "NAT", 0)
        assert (sc1, bt1) == (sc2, bt2)
        assert is_holdout_seed_m4(sc1) is False
        assert is_holdout_seed(sc1) is False


def test_dryrun_marche2_5_volets_et_assembleur(tmp_path: Path) -> None:
    art_dir = tmp_path / "artifacts"
    docs_dir = tmp_path / "docs"
    data_dir = tmp_path / "data"

    # 1) v1a-socle (2 cercles, B3_ATTENTIF + B0_ALEATOIRE)
    d_v1a = art_dir / "m2-v1a-dry"
    d_v1a.mkdir(parents=True)
    res_v1a = executer_marche2(
        volet="v1a-socle",
        profils=("B3_ATTENTIF", "B0_ALEATOIRE"),
        plans=("naturel", "force"),
        limite_cercles=2,
        journals_gz=d_v1a / "resultat.journals.jsonl.gz",
        workers=1,
        graine=20261229,
    )
    assert res_v1a["decisions_non_retrouvees_total"] == 0
    assert res_v1a["holdout_violations"] == 0
    (d_v1a / "resultat.json").write_text(json.dumps(res_v1a), encoding="utf-8")

    # Vérifie que registre extrait bien les mesures numériques de marche2-candidat
    fiches = reg.mesures_principales(res_v1a)
    assert fiches and all(inst == "marche2-candidat" for inst, _ in fiches)

    # 2) p1-ablation (1 tuile sur 2 cercles)
    d_p1 = art_dir / "m2-p1-dry"
    d_p1.mkdir(parents=True)
    res_p1 = executer_marche2(
        volet="p1-ablation",
        profils=("B3_ATTENTIF",),
        tuiles="#01",
        limite_cercles=2,
        journals_gz=d_p1 / "resultat.journals.jsonl.gz",
        workers=1,
        graine=20261229,
    )
    assert res_p1["decisions_non_retrouvees_total"] == 0
    assert res_p1["holdout_violations"] == 0
    assert res_p1["synthese"]["n_trios_total"] >= 1
    (d_p1 / "resultat.json").write_text(json.dumps(res_p1), encoding="utf-8")

    # 3) p2-rejeux (2 décisions, K=2 avenirs)
    d_p2 = art_dir / "m2-p2-dry"
    d_p2.mkdir(parents=True)
    res_p2 = executer_marche2(
        volet="p2-rejeux",
        profils=("B3_ATTENTIF",),
        decisions_par_profil=2,
        k_avenirs=2,
        max_options_p2=8,
        limite_cercles=2,
        journals_gz=d_p2 / "resultat.journals.jsonl.gz",
        workers=1,
        graine=20261229,
    )
    assert res_p2["decisions_non_retrouvees_total"] == 0
    assert res_p2["holdout_violations"] == 0
    assert res_p2["synthese"]["n_rejeux_ok"] >= 1
    (d_p2 / "resultat.json").write_text(json.dumps(res_p2), encoding="utf-8")

    # 4) p3-cooperation (2 cercles, B3_ATTENTIF)
    d_p3 = art_dir / "m2-p3-dry"
    d_p3.mkdir(parents=True)
    res_p3 = executer_marche2(
        volet="p3-cooperation",
        profils=("B3_ATTENTIF",),
        limite_cercles=2,
        journals_gz=d_p3 / "resultat.journals.jsonl.gz",
        workers=1,
        graine=20261229,
    )
    assert res_p3["decisions_non_retrouvees_total"] == 0
    assert res_p3["holdout_violations"] == 0
    assert res_p3["synthese"]["n_mixtes"] >= 6
    (d_p3 / "resultat.json").write_text(json.dumps(res_p3), encoding="utf-8")

    # 5) v2-difficile via CLI labo.py (2 cercles)
    d_v2 = art_dir / "m2-v2-dry"
    d_v2.mkdir(parents=True)
    code = labo_main(
        [
            "marche2-candidat",
            "--volet",
            "v2-difficile",
            "--profils",
            "B3_ATTENTIF,B1_DEBUTANT",
            "--limite-cercles",
            "2",
            "--workers",
            "1",
            "--sortie",
            str(d_v2 / "resultat.json"),
        ]
    )
    assert code == 0
    assert (d_v2 / "resultat.journals.jsonl.gz").is_file()

    # Assemblage complet + triple lecture + contrôle hygiène
    syn = assemble_and_read(art_dir, docs_dir=docs_dir, data_dir=data_dir)
    assert syn["decisions_non_retrouvees_total"] == 0
    assert syn["holdout_violations"] == 0
    assert syn["m0_integrite"] == {"contrat": 0, "comptables": 0, "details": 0}
    assert 60 <= syn["convergence_nb_lignes"] <= 90
    assert syn["nb_trios_p1"] >= 1
    assert syn["nb_rejeux_p2"] >= 1
    assert syn["nb_paires_p3"] >= 6
    for fname in (
        "RAPPORT_MARCHE2_CONVERGENCE.md",
        "RAPPORT_MARCHE2_LECTEUR1.md",
        "RAPPORT_MARCHE2_LECTEUR2.md",
        "RAPPORT_MARCHE2_LECTEUR3.md",
    ):
        md = (docs_dir / fname).read_text(encoding="utf-8")
        valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte=fname)
    assert (data_dir / "synthese_marche2.json").is_file()
