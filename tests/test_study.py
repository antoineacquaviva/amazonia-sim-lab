"""Contrat du format compact et du rejeu local."""

import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from campaigns.study import Study, fingerprint, run_study


def test_cache_compact_replay_and_case(tmp_path: Path) -> None:
    spec = Study("confirmation", pairs=3)
    first = run_study(spec, cache_dir=tmp_path)
    assert first["games_run"] == 6 and not first["cache_hit"]
    assert len(json.dumps(first, ensure_ascii=False).encode()) < 4096
    with patch("campaigns.study._play", side_effect=AssertionError("calcul superflu")):
        cached = run_study(spec, cache_dir=tmp_path)
    assert cached["games_run"] == 0 and cached["cache_hit"]
    assert first["effects"] == cached["effects"]
    token = first["replay"]
    restored = Study.parse(token, fingerprint())
    assert restored == spec
    again = run_study(restored, fresh=True, cache_dir=tmp_path)
    assert first["effects"] == again["effects"]
    assert first["example"] == again["example"]
    case = run_study(restored, case=first["example"]["case"], cache_dir=tmp_path)
    assert (
        case["effects"]["official_score_pt"]["mean"]
        == first["example"]["official_delta_pt"]
    )
    assert case["example"] == first["example"]
    assert case["effects"]["n_pairs"] == 1
    assert case["games_run"] == 2 and "detail" in case
    assert len(case["detail"]["reference"]["standing_by_turn_pct"]) == 7
    assert replace(spec, seed=10).token(fingerprint()) != token
    with pytest.raises(ValueError):
        Study.parse(token, "changed")
    with pytest.raises(ValueError):
        run_study(spec, case=0, cache_dir=tmp_path)


@pytest.mark.parametrize(
    "spec",
    [
        Study("tuile", tile=30),
        Study("confirmation", tile=2),
        Study("infiltration", pairs=0),
        Study("machines", circle="N4-XXXX"),
        Study("machines", bot="B9"),
    ],
)
def test_invalid_study(spec: Study) -> None:
    with pytest.raises(ValueError):
        spec.validate()
