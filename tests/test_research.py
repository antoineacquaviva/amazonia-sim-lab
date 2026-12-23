"""Cas reproductibles de la révision 36d6d931, sans dépendance de simulation."""

from dataclasses import replace
from unittest.mock import patch

import pytest

from bots import make_agent
from campaigns import metrics_s3 as s3
from campaigns import metrics_s4 as s4
from engine import ALL_197_CIRCLES, GameConfig, GameScenario, GameState, core


def _last_accalmie() -> GameState:
    circle = next(c for c in ALL_197_CIRCLES if c.key == "N5-MROEI")
    st = GameState(GameConfig(peuples=circle.peuples))
    ag = make_agent("B3_ATTENTIF", bot_seed=81)
    scenario = GameScenario.generate(108)
    for turn in range(1, 8):
        core.run_step1_ecoute(st, scenario)
        core.run_step2_pose_et_revelation(st, ag)
        core.run_step3_constructions(st, ag)
        core.run_step4a_engagement(st, ag)
        core.run_step4b_assaut(st)
        assert not core.audit_invariants(st)
        if turn == 7:
            return st
        assert core.run_step5a_accalmie(st, ag) is None
        assert core.run_step5b_menage_ou_decompte(st) is None
    raise AssertionError("Tour 7 manquant")


def test_cursor_matches_standard_at_t7() -> None:
    base = _last_accalmie()
    for action, score in [
        (("PASSER",), 35),
        (("INFILTRER", 4, 2), 33),
        (("ENRACINER", "#16", "FORET", 4, 2), 35),
    ]:
        standard, replay = base.clone(), base.clone()
        pilot = make_agent("B3_ATTENTIF", bot_seed=81)
        with patch.object(
            pilot,
            "choose_accalmie_action",
            side_effect=lambda obs, legal, action=action: (
                action if obs.observer_peuple == "INSECTES" else ("PASSER",)
            ),
        ):
            core.run_step5a_accalmie(standard, pilot)
        core.init_concertation_stepper(replay, "5A_ACCALMIE")
        dec = core.query_concertation_decision(replay)
        while dec:
            act = action if dec.seat == 4 else ("PASSER",)
            dec = core.apply_concertation_choice(replay, act)
        assert core.query_concertation_decision(replay) is None
        expected = core.run_step5b_menage_ou_decompte(standard)
        assert expected and expected.score_final == score
        assert core.run_step5b_menage_ou_decompte(replay) == expected
        assert replay.tiles == standard.tiles
        assert replay.hands == standard.hands
        assert (
            replay.metrics.automatic_roots
            == standard.metrics.automatic_roots
            == int(action == ("PASSER",))
        )
        assert (
            sum(replay.metrics.accalmie_counts.values())
            - sum(base.metrics.accalmie_counts.values())
            == 5
        )
        assert not core.audit_invariants(replay)


def test_s4_reveals_only_after_die_choice() -> None:
    observed = []
    original = core._reveal_and_apply_toucan

    def observe(st: GameState) -> None:
        for draw in st.seat_draws:
            if len(draw.dice) == 2:
                observed.append((st._fast_sim, draw.kept_die, draw.dice))
        original(st)

    with patch.object(core, "_reveal_and_apply_toucan", observe):
        s4.run_decision_flavor_probe(
            [ALL_197_CIRCLES[0]],
            difficulties=["NORMAL"],
            n_worlds=1,
            max_wave_cands=3,
            samples_per_game_cap=3,
        )
    assert {fast for fast, _, _ in observed} == {True, False}
    assert all(kept in dice for _, kept, dice in observed)


@pytest.mark.xfail(strict=True, reason="Lot 3, variance non estimable")
def test_single_pair_has_no_inference() -> None:
    assert s3._paired_n_stratified_delta({4: {21: [4.0]}}) == (
        4.0,
        None,
        None,
        None,
        None,
    )


@pytest.mark.xfail(
    strict=True, reason="Lot 3, même pondération pour chaque ventilation"
)
def test_weighted_totals_agree_with_breakdowns() -> None:
    sample = s3.simulate_game_sample(
        ALL_197_CIRCLES[0],
        "NORMAL",
        lambda seed: make_agent("B3_ATTENTIF", bot_seed=seed),
        scenario_seed=100000,
        bot_seed=200000,
    )
    rows = [
        replace(
            sample,
            n_players=n,
            circle_id=cid,
            is_triomphe=win,
            official_outcome=core.OUTCOME_TRIOMPHE_EVEIL if win else "DECOMPTE_FINAL",
            official_tour_fin=5 if win else 7,
            strict_trees_saved_pct=80.0 if win else 30.0,
        )
        for n, cid, win in [(3, 1, True), (4, 21, False), (4, 22, False)]
    ]
    report = s3.aggregate_double_horizon_block(rows)
    assert (
        report["triomphe_rate_pct"]["mean"]
        == report["triomphe_by_way_pct"]["EVEIL"]
        == 50.0
    )
    assert report["triomphe_by_turn_pct"]["T5"]["TOTAL"] == 50.0
    assert (
        report["strict_trees_saved_65_pct"]["mean"]
        == report["success_curve"]["strict_trees_saved_x_pct"]["65"]
        == 50.0
    )


@pytest.mark.parametrize("continue_game", [False, True])
def test_cursor_records_official_victory_before_building(continue_game: bool) -> None:
    st = GameState(
        GameConfig(peuples=("M", "R", "H"), continue_after_triomphe=continue_game)
    )
    for seat, tid in enumerate(("#01", "#02")):
        st.tiles[tid].status = core.STATUS_EN_REPOUSSE
        st.tiles[tid].occupants = [seat]
        st.hands[seat] -= 1
    st.tour = 2
    expected = st.clone()
    core.run_step5a_accalmie(expected, make_agent("B3_ATTENTIF", bot_seed=1))
    core.init_concertation_stepper(st, "5A_ACCALMIE")
    decision = core.query_concertation_decision(st)
    while decision:
        decision = core.apply_concertation_choice(st, ("PASSER",))
    assert st.triomphe_snapshot == expected.triomphe_snapshot is not None
    assert st.result == expected.result
    assert (st.result is None) == continue_game
    assert (
        st.potential_repousse_score_at_triomphe
        == expected.potential_repousse_score_at_triomphe
    )
