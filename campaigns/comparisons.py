"""Contrastes à tirages couplés. La première série sert de référence."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from campaigns.metrics_s3 import GameSample, _round_ci, stratified_cluster_stats

PairKey = tuple[int, int, int, int]


def _key(row: GameSample) -> PairKey:
    if row.scenario_seed is None or row.bot_seed is None:
        raise ValueError("Graines de scénario et de bot requises pour l’appariement")
    return (row.circle_id, row.rep_idx, row.scenario_seed, row.bot_seed)


def _index(rows: Sequence[GameSample]) -> dict[PairKey, GameSample]:
    out: dict[PairKey, GameSample] = {}
    scenarios: set[tuple[int, int]] = set()
    for row in rows:
        key = _key(row)
        scenario = (key[0], key[2])
        if key in out or scenario in scenarios:
            raise ValueError(f"Paire ambiguë {key}")
        scenarios.add(scenario)
        out[key] = row
    return out


def paired_effects(
    reference: Sequence[GameSample],
    variant: Sequence[GameSample],
    *,
    cross_difficulty: bool = False,
) -> dict[str, Any]:
    """Différence variante moins référence. Refuser toute perte silencieuse de paire."""
    left, right = _index(reference), _index(variant)
    if not left or left.keys() != right.keys():
        raise ValueError("Séries vides ou tirages non appariés")
    for key, row in left.items():
        other = right[key]
        if row.peuples != other.peuples or (
            not cross_difficulty and row.difficulty != other.difficulty
        ):
            raise ValueError("Population ou difficulté incompatible")

    def effect(fn: Callable[[GameSample], float]) -> dict[str, float | None]:
        return _round_ci(
            *stratified_cluster_stats(
                reference,
                lambda s: fn(right[_key(s)]) - fn(s),
                by_keys=lambda s: (s.n_players, s.difficulty),
            )
        )

    cells = {(s.circle_id, s.difficulty) for s in reference}
    return {
        "n_pairs": len(left),
        "n_circles": len({s.circle_id for s in reference}),
        "n_strata": len({(s.n_players, s.difficulty) for s in reference}),
        "n_cells": len(cells),
        "official_score_pt": effect(lambda s: s.strict_trees_saved_pct),
        "t7_score_pt": effect(lambda s: s.t7_score_pct),
        "triomphe_pt": effect(lambda s: 100.0 * s.is_triomphe),
        "strict65_pt": effect(lambda s: 100.0 * (s.strict_trees_saved_pct >= 65.0)),
        "pauses_per_turn": effect(lambda s: s.bga_pauses_per_turn),
        "w2_collisions": effect(lambda s: s.wave_tile_collisions[1]),
    }
