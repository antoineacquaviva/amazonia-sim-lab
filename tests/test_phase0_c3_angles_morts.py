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
