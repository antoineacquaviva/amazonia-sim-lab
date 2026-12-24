"""Banc commun aux branches : portabilité, tables, statistiques et comparaison."""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path

import pytest

from campaigns.banc_commun import (
    SCHEMA,
    TAILLES,
    comparer,
    departs,
    echelle,
    rendre,
    rendre_comparaison,
    t975,
    tirer,
)
from engine.assises import ALL_197_CIRCLES
from scripts.banc import main as banc_main

ROOT = Path(__file__).resolve().parent.parent
FICHIERS_DU_BANC = ("campaigns/banc_commun.py", "campaigns/competence.py", "campaigns/temoins.py", "scripts/banc.py")


def test_le_banc_ne_depend_que_du_moteur_des_bots_et_de_lui_meme() -> None:
    """Copié sur une autre branche, le banc ne doit rien demander à ses modules de campagne."""
    permis = {"campaigns.banc_commun", "campaigns.competence", "campaigns.temoins"}
    for rel in FICHIERS_DU_BANC:
        for node in ast.walk(ast.parse((ROOT / rel).read_text(encoding="utf-8"))):
            modules: list[str] = []
            if isinstance(node, ast.ImportFrom) and node.module:
                modules.append(node.module)
            elif isinstance(node, ast.Import):
                modules.extend(a.name for a in node.names)
            for mod in modules:
                if mod.split(".")[0] in ("campaigns", "scripts"):
                    assert mod in permis, f"{rel} importe {mod}"


def test_quantile_de_student_du_banc() -> None:
    for df, vrai in ((1, 12.706), (4, 2.776), (5, 2.571), (10, 2.228), (30, 2.042), (100, 1.984), (1000, 1.962)):
        assert abs(t975(df) - vrai) < 0.012, df
    assert t975(0) == 0.0


def test_departs_complets_et_equilibres() -> None:
    starts = departs()
    assert len(starts) == 394 and len({(c.circle_id, d) for c, d in starts}) == 394
    assert [c.n_players for c, _ in starts[:8]] == [3, 4, 5, 6, 3, 4, 5, 6]
    assert {c.circle_id for c, _ in starts[:197]} == {c.circle_id for c in ALL_197_CIRCLES}
    for n in (8, 24, 96, 197):
        assert abs(sum(d == "NORMAL" for _, d in starts[:n]) - n / 2) <= 1
        # Dans chaque taille de table aussi, tout début mêle les deux difficultés
        for taille in (3, 4, 5, 6):
            diffs = [d for c, d in starts[:n] if c.n_players == taille]
            assert abs(sum(d == "NORMAL" for d in diffs) - len(diffs) / 2) <= 1, (n, taille)
    # Le second passage reprend chaque table avec l'autre difficulté
    premier = {c.circle_id: d for c, d in starts[:197]}
    assert all(premier[c.circle_id] != d for c, d in starts[197:])
    avec = departs(("#17",))
    assert len(avec) == 128 and all("#17" in c.active_tiles for c, _ in avec)
    assert departs(("#17", "#02")) != avec


def test_echelle_identique_quel_que_soit_le_nombre_de_processus() -> None:
    def sans_debit(res: dict[str, object]) -> dict[str, object]:
        out = copy.deepcopy(res)
        for e in out.values():
            assert isinstance(e, dict)
            e.pop("parties_par_seconde_et_par_coeur", None)
        return out

    un = echelle(("B3_ATTENTIF", "B9_ABSENT"), 8, workers=1, graine=7)
    deux = echelle(("B3_ATTENTIF", "B9_ABSENT"), 8, workers=2, graine=7)
    assert sans_debit(un) == sans_debit(deux)
    assert un["B9_ABSENT"] == {"absent": True}
    b3 = un["B3_ATTENTIF"]
    assert len(b3["scores"]) == 8 and all(0 <= s <= 66 for s in b3["scores"])
    assert set(b3["tuile_batie_pct"]) <= {f"#{i:02d}" for i in range(1, 31)}


def test_banc_complet_en_petit_puis_comparaison(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    a = tirer(taille="essai", niveaux=("B1_DEBUTANT", "B3_ATTENTIF"), candidats=("B3_ATTENTIF",), workers=2, etiquette="A")
    assert a["schema"] == SCHEMA and a["temoins"]["meme_jeu"] is True
    assert a["temoins"]["moteur"] == {"parties": 591, "differentes": 0, "absentes": 0}
    assert a["temoins"]["bots"]["differentes"] == 0 and a["temoins"]["bots"]["absentes"] == 0
    assert a["echelle"]["B3_ATTENTIF"]["parties"] == TAILLES["essai"][0]
    # L'épreuve joue toutes ses positions : aucun arrêt au temps, qui dépendrait de la machine
    assert a["epreuve"]["positions_jouees"] == a["epreuve"]["positions_demandees"] == TAILLES["essai"][1]
    assert "même jeu" in rendre(a) and "regret de B3_ATTENTIF : entre" in rendre(a)
    assert a["epreuve"]["sieges_a_etudier"] >= a["epreuve"]["cas"]

    meme = comparer(a, a)
    assert all(
        e["ecart_arbres"]["moyenne"] == 0.0 and e["parties_au_score_change_pct"] == 0.0 for e in meme["echelle"].values()
    )
    assert meme["niveaux_absents_d_un_cote"] == [] and meme["cas_de_l_epreuve"][0] == meme["cas_de_l_epreuve"][1]

    b = copy.deepcopy(a)
    b["etiquette"] = "B"
    b["echelle"]["B3_ATTENTIF"]["scores"] = [s + 2 for s in a["echelle"]["B3_ATTENTIF"]["scores"]]
    b["echelle"]["B3_ATTENTIF"]["score_arbres"]["moyenne"] += 2.0
    cmp = comparer(a, b)
    assert cmp["echelle"]["B3_ATTENTIF"]["ecart_arbres"] == {"moyenne": 2.0, "ic95": [2.0, 2.0]}
    assert cmp["echelle"]["B1_DEBUTANT"]["ecart_arbres"]["moyenne"] == 0.0
    assert "B3_ATTENTIF" in rendre_comparaison(cmp)

    # Un niveau présent d'un seul côté est signalé, pas passé sous silence
    sans_b1 = copy.deepcopy(a)
    del sans_b1["echelle"]["B1_DEBUTANT"]
    manque = comparer(a, sans_b1)
    assert manque["niveaux_absents_d_un_cote"] == ["B1_DEBUTANT"] and "B1_DEBUTANT" not in manque["echelle"]
    assert "Niveaux absents d'un côté" in rendre_comparaison(manque)
    # Deux épreuves aux réglages différents ne se comparent pas
    autre_suite = copy.deepcopy(a)
    autre_suite["epreuve"]["suite_jouee_par"] = "B4_EXPERT"
    with pytest.raises(ValueError, match="mêmes réglages"):
        comparer(a, autre_suite)
    # Des cas différents sont signalés dans le constat
    moins_de_cas = copy.deepcopy(a)
    moins_de_cas["epreuve"]["cas"] += 1
    assert "ne se comparent pas un à un" in rendre_comparaison(comparer(a, moins_de_cas))

    autre = copy.deepcopy(a)
    autre["graine"] += 1
    with pytest.raises(ValueError, match="même taille"):
        comparer(a, autre)
    with pytest.raises(ValueError):
        comparer(a, {"schema": "autre"})
    with pytest.raises(ValueError, match="banc commun"):
        comparer(a, {**a, "schema": "banc-commun-v1"})  # une version antérieure du banc ne se compare pas
    with pytest.raises(ValueError):
        tirer(taille="immense")
    with pytest.raises(ValueError, match="suite"):
        tirer(taille="essai", suite="B9_ABSENT")  # refusé avant de jouer quoi que ce soit

    fa, fb = tmp_path / "a.json", tmp_path / "b.json"
    fa.write_text(json.dumps(a), encoding="utf-8")
    fb.write_text(json.dumps(b), encoding="utf-8")
    assert banc_main(["comparer", str(fa), str(fb)]) == 0
    assert "A = A ; B = B" in capsys.readouterr().out
    assert banc_main(["comparer", str(fa), str(tmp_path / "absent.json")]) == 2
    # Un fichier tronqué donne une erreur lisible, pas une trace
    tronque = tmp_path / "tronque.json"
    tronque.write_text(json.dumps({k: v for k, v in a.items() if k != "epreuve"}), encoding="utf-8")
    capsys.readouterr()
    assert banc_main(["comparer", str(fa), str(tronque)]) == 2
    assert "résultat complet du banc commun" in capsys.readouterr().err


def test_le_banc_ne_borne_pas_l_epreuve_dans_le_temps(monkeypatch: pytest.MonkeyPatch) -> None:
    from campaigns import competence

    recu: dict[str, object] = {}
    origine = competence.epreuve_premiere_pose

    def _espion(**kw: object) -> dict[str, object]:
        recu.update(kw)
        return origine(**{**kw, "positions": 1, "mondes": 4, "max_essais": 50})  # type: ignore[arg-type]

    monkeypatch.setattr(competence, "epreuve_premiere_pose", _espion)
    monkeypatch.setattr("campaigns.banc_commun.temoins", lambda: {"reference_absente": True})
    tirer(taille="essai", niveaux=("B1_DEBUTANT",), candidats=("B3_ATTENTIF",), workers=1)
    assert recu["budget_s"] == float("inf")
    assert (recu["positions"], recu["mondes"], recu["max_essais"]) == TAILLES["essai"][1:]


def test_temoins_d_un_bot_absent_de_la_branche_ne_comptent_pas_comme_differents(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sur une branche qui n'a pas un bot de la référence, ses parties sont « non rejouées », pas différentes."""
    from campaigns import banc_commun
    from campaigns.temoins import load_temoins

    reference = load_temoins()
    sans_sondes = {
        "moteur": dict(reference["moteur"]),
        "bots": {k: v for k, v in reference["bots"].items() if "SANS_APPARIEMENT" not in k},
    }
    assert len(sans_sondes["bots"]) == len(reference["bots"]) - 2
    monkeypatch.setattr("campaigns.temoins.compute_temoins", lambda: sans_sondes)
    tm = banc_commun.temoins()
    assert tm["meme_jeu"] is True
    assert tm["bots"] == {"parties": len(reference["bots"]), "differentes": 0, "absentes": 2}
    texte = rendre(
        {
            "etiquette": "x",
            "taille": "essai",
            "temoins": tm,
            "echelle": {},
            "epreuve": {
                "cas": 0,
                "positions_jouees": 0,
                "suite_jouee_par": "B3_ATTENTIF",
                "bots": {},
                "sieges_a_etudier": 0,
                "sieges_retenus_par_taille": {},
            },
            "tracabilite": {"commit": "x", "empreinte_moteur_et_bots": "x", "python": "x", "secondes": 0.0},
        }
    )
    assert "2 non rejouée(s)" in texte and f"sur {len(reference['bots']) - 2}" in texte


def test_les_deux_bornes_jouent_avec_leur_reglage_et_l_empreinte_couvre_le_catalogue(tmp_path: Path) -> None:
    from campaigns.banc_commun import empreinte_du_code

    res = echelle(("B0_UNIFORME", "B0_FORET_SANS_DEFENSE"), 8, workers=1, graine=7)
    # Sans défenseurs, la forêt tombe : ce n'est pas le bot uniforme sous un autre nom
    assert res["B0_FORET_SANS_DEFENSE"]["scores"] != res["B0_UNIFORME"]["scores"]
    assert sum(res["B0_FORET_SANS_DEFENSE"]["scores"]) < sum(res["B0_UNIFORME"]["scores"])
    assert res["B0_FORET_SANS_DEFENSE"]["tuiles_baties_par_partie"] == 0.0

    for dossier in ("engine", "bots", "contracts"):
        (tmp_path / dossier).mkdir()
    (tmp_path / "engine" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "contracts" / "tuiles.json").write_text("{}\n", encoding="utf-8")
    avant = empreinte_du_code(tmp_path)
    (tmp_path / "contracts" / "tuiles.json").write_text('{"#01": 1}\n', encoding="utf-8")
    assert empreinte_du_code(tmp_path) != avant
