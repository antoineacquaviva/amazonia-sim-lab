"""Tests unitaires et contrôles de Phase 0 C3 (recalibrage C1 & 3 sondes d'angles morts)."""

from __future__ import annotations

from bots import make_agent
from engine.assises import ALL_197_CIRCLES
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState
from instruments.common import canonical_game_fingerprint


def _rotate(peuples: tuple[str, ...], k: int) -> tuple[str, ...]:
    n = len(peuples)
    return tuple(peuples[(i + k) % n] for i in range(n))


def test_commit1_b3_sans_tapir_et_symetrie() -> None:
    no_07 = [c for c in ALL_197_CIRCLES if "#07" not in c.active_tiles][:6]
    assert len(no_07) == 6
    for idx, c in enumerate(no_07):
        sc = GameScenario.generate(7100 + idx)
        # Symétrie rotationnelle exacte pour B3_ATTENTIF
        st_dir = GameState(GameConfig(peuples=c.peuples, difficulty="NORMAL", continue_after_triomphe=True))
        play_game(st_dir, sc, make_agent("B3_ATTENTIF", bot_seed=8100 + idx), check_invariants=True)
        fp_dir = st_dir.triomphe_snapshot if st_dir.triomphe_snapshot is not None else st_dir.result
        assert fp_dir is not None

        st_rot = GameState(GameConfig(peuples=_rotate(c.peuples, 1), difficulty="NORMAL", continue_after_triomphe=True))
        play_game(st_rot, sc, make_agent("B3_ATTENTIF", bot_seed=8100 + idx), check_invariants=False)
        fp_rot = st_rot.triomphe_snapshot if st_rot.triomphe_snapshot is not None else st_rot.result
        assert fp_rot is not None
        assert fp_dir.score_final == fp_rot.score_final
        assert fp_dir.outcome == fp_rot.outcome
        assert fp_dir.tour_fin == fp_rot.tour_fin


def test_commit1_style_clairiere_symetrie_chiralite() -> None:
    circles = [c for c in ALL_197_CIRCLES if c.n_players in (3, 4, 5, 6)][:4]
    for idx, c in enumerate(circles):
        sc = GameScenario.generate(7200 + idx)
        st_dir = GameState(GameConfig(peuples=c.peuples, difficulty="NORMAL", continue_after_triomphe=True))
        play_game(st_dir, sc, make_agent("STYLE_CLAIRIERE", bot_seed=8200 + idx), check_invariants=True)
        res_dir = st_dir.triomphe_snapshot if st_dir.triomphe_snapshot is not None else st_dir.result
        assert res_dir is not None

        st_mir = GameState(GameConfig(peuples=tuple(reversed(c.peuples)), difficulty="NORMAL", continue_after_triomphe=True))
        play_game(st_mir, sc, make_agent("STYLE_CLAIRIERE", bot_seed=8200 + idx), check_invariants=False)
        res_mir = st_mir.triomphe_snapshot if st_mir.triomphe_snapshot is not None else st_mir.result
        assert res_mir is not None
        assert res_dir.score_final == res_mir.score_final
        assert res_dir.outcome == res_mir.outcome
        assert canonical_game_fingerprint(st_dir) == canonical_game_fingerprint(st_mir) or (
            res_dir.score_final == res_mir.score_final
            and res_dir.tour_fin == res_mir.tour_fin
            and st_dir.metrics.bga_pauses == st_mir.metrics.bga_pauses
        )


def test_commit2_inertie_3_sondes_eteintes_b3_b4() -> None:
    """Les 3 sondes éteintes (défaut) donnent exactement 0.000 d'écart pour B3_ATTENTIF et B4_EXPERT."""
    by_n: dict[int, list] = {3: [], 4: [], 5: [], 6: []}
    for c in ALL_197_CIRCLES:
        if len(by_n[c.n_players]) < 3:
            by_n[c.n_players].append(c)
    selected = by_n[3] + by_n[4] + by_n[5] + by_n[6]
    assert len(selected) == 12
    for profile in ("B3_ATTENTIF", "B4_EXPERT"):
        for idx, c in enumerate(selected):
            for diff_i, diff in enumerate(("NORMAL", "DIFFICILE")):
                seed = 9100 + idx * 10 + diff_i
                sc = GameScenario.generate(seed)
                st_def = GameState(
                    GameConfig(peuples=c.peuples, difficulty=diff, continue_after_triomphe=True)
                )
                play_game(st_def, sc, make_agent(profile, bot_seed=seed + 1000), check_invariants=False)
                st_off = GameState(
                    GameConfig(peuples=c.peuples, difficulty=diff, continue_after_triomphe=True)
                )
                play_game(
                    st_off,
                    sc,
                    make_agent(
                        profile,
                        bot_seed=seed + 1000,
                        sonde_coeur_atele=False,
                        sonde_gardiens_v1=False,
                        sonde_clairiere_audace=False,
                    ),
                    check_invariants=False,
                )
                assert canonical_game_fingerprint(st_def) == canonical_game_fingerprint(st_off)


def test_commit2_3_sondes_actives_invariants_et_symetrie() -> None:
    """Chaque sonde activée respecte les invariants et l'invariance chirale/rotationnelle (0.000)."""
    circles = [
        next(c for c in ALL_197_CIRCLES if c.n_players == 3 and "#03" in c.active_tiles),
        next(c for c in ALL_197_CIRCLES if c.n_players == 4 and "#07" in c.active_tiles),
        next(c for c in ALL_197_CIRCLES if c.n_players == 5),
        next(c for c in ALL_197_CIRCLES if c.n_players == 6),
    ]
    probe_flags_list: tuple[tuple[bool, bool, bool], ...] = (
        (True, False, False),
        (False, True, False),
        (False, False, True),
    )
    for profile in ("B3_ATTENTIF", "B4_EXPERT"):
        for p_idx, (s_coeur, s_gard, s_clair) in enumerate(probe_flags_list):
            c = circles[p_idx % len(circles)]
            seed = 9500 + p_idx * 17
            sc = GameScenario.generate(seed)
            st_dir = GameState(
                GameConfig(peuples=c.peuples, difficulty="NORMAL", continue_after_triomphe=True)
            )
            play_game(
                st_dir,
                sc,
                make_agent(
                    profile,
                    bot_seed=seed + 500,
                    sonde_coeur_atele=s_coeur,
                    sonde_gardiens_v1=s_gard,
                    sonde_clairiere_audace=s_clair,
                ),
                check_invariants=True,
            )
            r_dir = st_dir.triomphe_snapshot if st_dir.triomphe_snapshot is not None else st_dir.result
            assert r_dir is not None

            alt_peuples = tuple(reversed(c.peuples)) if p_idx % 2 == 0 else _rotate(c.peuples, 1)
            st_alt = GameState(
                GameConfig(peuples=alt_peuples, difficulty="NORMAL", continue_after_triomphe=True)
            )
            play_game(
                st_alt,
                sc,
                make_agent(
                    profile,
                    bot_seed=seed + 500,
                    sonde_coeur_atele=s_coeur,
                    sonde_gardiens_v1=s_gard,
                    sonde_clairiere_audace=s_clair,
                ),
                check_invariants=False,
            )
            r_alt = st_alt.triomphe_snapshot if st_alt.triomphe_snapshot is not None else st_alt.result
            assert r_alt is not None
            assert r_dir.score_final == r_alt.score_final
            assert r_dir.outcome == r_alt.outcome
            assert r_dir.tour_fin == r_alt.tour_fin

