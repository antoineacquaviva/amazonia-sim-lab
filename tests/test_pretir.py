"""Vérification du contrôle indépendant des rapports de campagne."""

from pathlib import Path

import pytest

from campaigns.runner_s5 import run_campaign
from scripts.valider_pretir import validate


def test_controle_pretir_sur_rapport_reel(tmp_path: Path) -> None:
    report = run_campaign("smoke", output_path=tmp_path / "smoke.json")
    rev = report["traceability"]["commit_sha"]
    validate(report, "smoke", rev, 1)
    with pytest.raises(ValueError, match="révision"):
        validate(report, "smoke", "autre", 1)
    with pytest.raises(ValueError, match="mode"):
        validate(report, "full", rev, 1)
    with pytest.raises(ValueError, match="processus"):
        validate(report, "smoke", rev, 4)
    report["traceability"]["total_games_simulated"] -= 1
    with pytest.raises(ValueError, match="parties principales"):
        validate(report, "smoke", rev, 1)
    report["traceability"]["total_games_simulated"] += 1
    report["s4_decisions_pluritours_et_silence"]["flexibility_probe"]["n_events"] = 0
    with pytest.raises(ValueError, match="flexibilité"):
        validate(report, "smoke", rev, 1)
