"""Lot 3 : épreuve de la première pose (campaigns/competence.py)."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from campaigns.competence import (
    _PoseForcee,
    avantage_croise,
    epreuve_premiere_pose,
    render_epreuve,
    verdict_de_pose,
)
from engine import GameConfig, GameScenario, GameState, play_game
from scripts.labo import main as labo_main


def test_avantage_croise_sans_biais_de_selection() -> None:
    # Action 0 vaut toujours 2 de plus que l'action 1
    assert avantage_croise([[5.0, 7.0, 5.0, 7.0], [3.0, 5.0, 3.0, 5.0]], [0], [1]) == 2.0
    assert avantage_croise([[5.0, 7.0, 5.0, 7.0], [3.0, 5.0, 3.0, 5.0]], [1], [0]) == -2.0
    # Quatre actions de même valeur moyenne, bruitées : choisir « la meilleure » sur les mondes où
    # on mesure donnerait un avantage positif à tort ; choisir sur l'autre moitié donne 0 ici
    bruit = [[1.0, -1.0, -1.0, 1.0], [-1.0, 1.0, 1.0, -1.0], [1.0, 1.0, -1.0, -1.0], [-1.0, -1.0, 1.0, 1.0]]
    naif = max(sum(v) for v in bruit[1:]) / 4.0 - sum(bruit[0]) / 4.0
    assert naif == 0.0 and avantage_croise(bruit, [0], [1, 2, 3]) == pytest.approx(0.0)
    biaise = [[0.0, 0.0, 0.0, 0.0], [3.0, -3.0, 3.0, -3.0], [-3.0, 3.0, -3.0, 3.0]]
    assert avantage_croise(biaise, [0], [1, 2]) == pytest.approx(3.0)  # le « meilleur » d'une moitié perd sur l'autre


def test_verdict_de_pose() -> None:
    assert verdict_de_pose(5, {"moyenne": 2.0, "ic95": [1.0, 3.0]}, 80.0) == "TROP_PEU_DE_CAS"
    assert verdict_de_pose(20, {"moyenne": 1.0, "ic95": [0.2, 1.8]}, 70.0) == "SOUVENT_LA_MEILLEURE_POSE"
    assert verdict_de_pose(20, {"moyenne": -1.0, "ic95": [-1.8, -0.2]}, 10.0) == "RAREMENT_LA_MEILLEURE_POSE"
    assert verdict_de_pose(20, {"moyenne": -1.0, "ic95": [-1.8, -0.2]}, 40.0) == "PARTAGE"
    assert verdict_de_pose(20, {"moyenne": 0.1, "ic95": [-0.5, 0.7]}, 30.0) == "PARTAGE"


def test_pose_forcee_ne_change_que_la_premiere_pose_du_siege() -> None:
    def partie(kind: str, graine: int, enveloppe: bool, forcee: bool = False) -> tuple[int, _PoseForcee | None]:
        st = GameState(GameConfig(peuples=("M", "R", "O", "H")))
        base = make_agent(kind, bot_seed=graine)
        sonde = _PoseForcee(base, 1, ("FORET", 1, 5, False) if forcee else None) if enveloppe else None
        res = play_game(st, GameScenario.generate(graine), sonde or base, check_invariants=False)
        return (res.score_final, sonde)

    # Relever sans imposer ne change rien, y compris pour la confirmation de 2e vague
    # (crochet facultatif choose_wave2_lock, que l'enveloppe doit relayer)
    for kind, graines in (("B3_ATTENTIF", range(11, 23)), ("B2_FAMILIAL", range(11, 17)), ("B4_EXPERT", (11, 12))):
        for graine in graines:
            libre, sonde = partie(kind, graine, True)
            assert libre == partie(kind, graine, False)[0], (kind, graine)
            assert sonde is not None and sonde.legal is not None and sonde.obs is not None
            assert sonde.obs.observer_seat == 1
    _, sonde = partie("B3_ATTENTIF", 11, True)
    assert sonde is not None and sonde.legal is not None and ("FORET", 1, 5, False) in sonde.legal
    force, _ = partie("B3_ATTENTIF", 11, True, forcee=True)
    assert 0 <= force <= 44


def test_epreuve_deterministe_et_bien_formee() -> None:
    kw: dict[str, Any] = {"candidats": ("B3_ATTENTIF", "B0_UNIFORME"), "positions": 4, "mondes": 4, "max_essais": 1500}
    r1 = epreuve_premiere_pose(workers=1, **kw)
    r2 = epreuve_premiere_pose(workers=2, **kw)
    texte = render_epreuve(r1)
    for r in (r1, r2):
        r["tracabilite"].pop("secondes")
        r["tracabilite"].pop("workers")
    assert r1 == r2
    assert r1["positions_jouees"] == 4 and r1["cas"] >= 1
    assert set(r1["bots"]) == {"B3_ATTENTIF", "B0_UNIFORME"}
    assert all(b["n_cas"] == r1["cas"] for b in r1["bots"].values())
    for ligne in r1["tuiles"]:
        assert 1 <= ligne["n_cas"] <= r1["cas"] and 0.0 <= ligne["meilleure_pose_pct"] <= 100.0
        assert set(ligne["choisie_pct"]) == {"B3_ATTENTIF", "B0_UNIFORME"}
    assert "Regret de B3_ATTENTIF" in texte


def test_epreuve_arguments_refuses(capsys: pytest.CaptureFixture[str]) -> None:
    for bad in (
        {"candidats": ("B9",)},
        {"suite": "B9"},
        {"positions_par": "B9"},
        {"tuiles": ("#99",)},
        {"mondes": 5},
        {"mondes": 2},
        {"tours": (1,)},
        {"positions": 0},
    ):
        with pytest.raises(ValueError):
            epreuve_premiere_pose(workers=1, **bad)  # type: ignore[arg-type]
    assert labo_main(["epreuve", "--budget-s", "999"]) == 2
    assert labo_main(["epreuve", "--candidats", "B9"]) == 2
    assert "Erreur" in capsys.readouterr().err


def test_positions_produites_par_un_bot_du_panel() -> None:
    res = epreuve_premiere_pose(
        candidats=("B3_ATTENTIF",), positions_par="B3_ATTENTIF", positions=4, mondes=4, max_essais=1500, workers=1
    )
    assert res["positions_produites_par"] == "B3_ATTENTIF" and res["positions_jouees"] == 4
    assert "positions de B3_ATTENTIF" in render_epreuve(res)
