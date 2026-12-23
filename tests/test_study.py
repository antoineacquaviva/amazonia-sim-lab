"""Contrat du format compact et du rejeu local."""

import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from bots import make_agent
from campaigns.study import Study, fingerprint, run_study
from engine import GameConfig, GameScenario, GameState, core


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


def test_plans_ignore_partner_choice_and_keep_precommitted_fallback() -> None:
    seen = []
    for occupy in (False, True):
        st = GameState(
            GameConfig(
                peuples=("M", "R", "H"), preplan_wave2=True, wave2_confirm_pass=False
            )
        )
        st.tiles["#02"].status = core.STATUS_EN_REPOUSSE

        def decide(obs, legal, *, wave, take=occupy):
            seat = obs.observer_seat
            if wave == 1 and seat == 0 and take:
                return ("TUILE", "#02", False)
            if seat == 2 and wave == 2:
                seen.append((obs, legal))
                return ("TUILE", "#02", False)
            return ("FORET", seat, 1, False)

        agent = make_agent("B3_ATTENTIF", bot_seed=11)
        with patch.object(agent, "choose_wave_action", side_effect=decide):
            core.run_step2_pose_et_revelation(st, agent)
        assert st.metrics.preplanned_moves == 3
        assert st.metrics.fallback_moves == int(occupy)
        assert st.tiles["#02"].occupants == ([0] if occupy else [2])
        assert st.metrics.w2_revision_rounds == 0
    assert len(seen) == 2 and seen[0] == seen[1]


def test_die_timing_independent_of_preplanning() -> None:
    for prepare in (False, True):
        for early in (False, True):
            cfg = GameConfig(
                peuples=("M", "R", "O"),
                preplan_wave2=prepare,
                wave2_confirm_pass=False,
                early_oiseaux_die=early,
            )
            st = GameState(cfg)
            core.run_step1_ecoute(st, GameScenario.generate(410000))
            agent = make_agent("B3_ATTENTIF", bot_seed=9)
            with patch.object(agent, "choose_oiseaux_die", return_value=0) as pick:
                core.run_step2_pose_et_revelation(st, agent)
            pick.assert_called_once()
            view = pick.call_args.args[0]
            assert bool(view.tentative_wave2) == (not early)
            assert st.metrics.early_dice == int(early)
            assert not core.audit_invariants(st)


def test_tisseur_requires_an_eligible_circle(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        Study("information-sans-tisseur", "N4-MROH").validate()
    with pytest.raises(ValueError):
        Study("de-oiseaux", "N3-MRH").validate()
    with pytest.raises(ValueError):
        GameConfig(peuples=("M", "R", "O"), preplan_wave2=True)
    spec = Study("information-sans-tisseur", "N4-MOEI", pairs=1)
    report = run_study(spec, cache_dir=tmp_path)
    assert report["variant"]["prepared"] > 0
    assert report["reference"]["prepared"] == 0
    assert report["reference"]["w2_revisions"] == report["variant"]["w2_revisions"] == 0
