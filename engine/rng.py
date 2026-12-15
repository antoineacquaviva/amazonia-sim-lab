"""PRNG deterministe adressable par evenement (SplitMix64, CRN strict, 100 % stdlib PyPy 3.11)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")

MASK64: int = 0xFFFFFFFFFFFFFFFF
SRC_DICE: int = 1
SRC_MACHINE_SHUFFLE: int = 2
SRC_TACTICS_SETUP: int = 3
SRC_BOT_TIEBREAK: int = 4

_K0: int = 0x9E3779B97F4A7C15
_K1: int = 0xBF58476D1CE4E5B9
_K2: int = 0x94D049BB133111EB
_K3: int = 0xD6E8FEB86659FD93
_K4: int = 0xA0761D6478BD642F
_K5: int = 0xE7037ED1A0B428DB


def _mix64(z: int) -> int:
    z = ((z ^ (z >> 30)) * _K1) & MASK64
    z = ((z ^ (z >> 27)) * _K2) & MASK64
    return (z ^ (z >> 31)) & MASK64


def rand_u64(
    exp_seed: int,
    rep_id: int,
    source_type: int,
    tour: int,
    entity_id: int,
    draw_idx: int,
) -> int:
    h = (
        ((exp_seed & MASK64) * _K0)
        ^ (((rep_id + 1) & MASK64) * _K3)
        ^ (((source_type + 1) * _K4) & MASK64)
        ^ (((tour + 1) * _K5) & MASK64)
        ^ (((entity_id + 1) * _K1) & MASK64)
        ^ (((draw_idx + 1) * _K2) & MASK64)
    ) & MASK64
    return _mix64(h)


rand_event = rand_u64


def rand_below(
    upper: int,
    exp_seed: int,
    rep_id: int,
    source_type: int,
    tour: int,
    entity_id: int,
    draw_idx: int,
) -> int:
    assert upper > 0
    u = rand_u64(exp_seed, rep_id, source_type, tour, entity_id, draw_idx)
    return (u * upper) >> 64


def roll_d6(
    exp_seed: int,
    rep_id: int,
    source_type: int,
    tour: int,
    entity_id: int,
    draw_idx: int,
) -> int:
    return rand_below(6, exp_seed, rep_id, source_type, tour, entity_id, draw_idx) + 1


def shuffle_deterministic(
    items: Sequence[T],
    exp_seed: int,
    rep_id: int,
    source_type: int,
    tour: int,
    entity_id: int = 0,
) -> list[T]:
    out: list[T] = list(items)
    for idx in range(len(out) - 1, 0, -1):
        j = rand_below(idx + 1, exp_seed, rep_id, source_type, tour, entity_id, idx)
        out[idx], out[j] = out[j], out[idx]
    return out
