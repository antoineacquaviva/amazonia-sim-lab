"""Cas reproductibles de la révision 36d6d931, sans dépendance de simulation."""

from collections import Counter
from dataclasses import replace
from unittest.mock import patch

import pytest

from bots import make_agent
from bots.panel import MixedTeamAgent
from campaigns import metrics_s3 as s3
from campaigns import metrics_s4 as s4
from campaigns import runner_s5 as s5
from campaigns.comparisons import paired_effects
from engine import ALL_197_CIRCLES, GameConfig, GameScenario, GameState, core
from engine.state import (
    JEU_RC5,  # ces tests portent sur le jeu v1.0-rc5, d'avant la Clairière
)


def _last_accalmie() -> GameState:
    circle = next(c for c in ALL_197_CIRCLES if c.key == "N5-MROEI")
    st = GameState(
        GameConfig(
            **JEU_RC5,
            peuples=circle.peuples,
            parade_maintien=False,
            caiman_recul=False,
            atele_coeur=False,
            toucan_frein=False,
            permutation_16_19=False,
            guepier_sur_place=False,
            insectes_depart_2=False,
            oiseaux_prechoix_vague2=False,
        )
    )
    ag = make_agent("B3_PRUDENT", bot_seed=81)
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
        pilot = make_agent("B3_PRUDENT", bot_seed=81)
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


def test_single_pair_has_no_inference() -> None:
    assert s3._paired_n_stratified_delta({4: {21: [4.0]}}) == (
        4.0,
        None,
        None,
        None,
        None,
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
        GameConfig(**JEU_RC5, peuples=("M", "R", "H"), continue_after_triomphe=continue_game)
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


@pytest.mark.parametrize("count", [48, 96])
def test_mixed_teams_balanced_by_size_and_difficulty(count: int) -> None:
    plan = s5._ladder_plan(count)
    assert plan == s5._ladder_plan(count)
    assert len({(c.circle_id, d) for c, d, _ in plan}) == count
    assert {t for c, _, _ in plan for t in c.active_tiles} == set(s5.ALL_TILE_IDS)
    for n in range(3, 7):
        for difficulty in s5.DIFFICULTIES:
            roles = Counter(
                p for c, d, p in plan if c.n_players == n and d == difficulty
            )
            assert roles == {p: count // 48 for p in s5.UNIVERSAL_ORDER}
    for c, _, pilot in plan:
        assert pilot in c.peuples
    c, _, pilot = next(row for row in plan if row[2] != row[0].peuples[0])
    for role in ("LEADER", "WEAK_LINK"):
        team = s5._build_agent_for_tag(f"{role}@{pilot}", 8, c)
        assert isinstance(team, MixedTeamAgent)
        assert set(team._by_peuple) == {pilot}


def test_paired_inference_and_seed_guard() -> None:
    x = s3.simulate_game_sample(
        ALL_197_CIRCLES[0],
        "NORMAL",
        lambda seed: make_agent("B3_ATTENTIF", bot_seed=seed),
        scenario_seed=100000,
        bot_seed=200000,
    )
    left = [replace(x, rep_idx=i, scenario_seed=i) for i in range(3)]
    right = [
        replace(row, t7_score_pct=row.t7_score_pct + 2 * i)
        for i, row in enumerate(left)
    ]
    effects = paired_effects(left, right[::-1])
    assert effects["n_pairs"] == 3
    assert effects["t7_score_pt"]["mean"] == 2.0
    assert effects["t7_score_pt"]["se"] == pytest.approx(1.1547)
    assert effects["triomphe_pt"]["p_value"] is None
    assert paired_effects(left[:1], right[:1])["t7_score_pt"]["ci95_low"] is None
    with pytest.raises(ValueError):
        paired_effects(left, [replace(row, bot_seed=42) for row in right])
    with pytest.raises(ValueError):
        paired_effects(left, [*right, right[-1]])
    with pytest.raises(ValueError):
        paired_effects(left, right[:-1])
    with pytest.raises(ValueError):
        paired_effects(
            [*left, replace(left[0], rep_idx=99)],
            [*right, replace(right[0], rep_idx=99)],
        )


def test_fdr_excludes_unestimable_tiles() -> None:
    x = s3.simulate_game_sample(
        ALL_197_CIRCLES[0],
        "NORMAL",
        lambda seed: make_agent("B3_ATTENTIF", bot_seed=seed),
        scenario_seed=1,
        bot_seed=2,
    )
    a, b = ALL_197_CIRCLES[0].active_tiles[:2]
    base = {(x.circle_id, i): replace(x, rep_idx=i, scenario_seed=i) for i in (0, 1, 2)}
    neutral = {
        (a, cid, i): replace(y, t7_score_pct=40.0 + i) for (cid, i), y in base.items()
    }
    neutral[(b, x.circle_id, 0)] = replace(base[x.circle_id, 0], t7_score_pct=38.0)
    out = s3.aggregate_tile_portraits(base, neutral, {}, {})
    assert out[b]["delta_text_q_fdr"] is out[b]["delta_text_vs_neutral_ci95"] is None
    assert out[b]["delta_text_eb_pt"] is None
    assert out[a]["delta_text_p_raw"] == out[a]["delta_text_q_fdr"] is not None
