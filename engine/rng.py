"""PRNG deterministe adressable par evenement (62 bits sans allocation bignum sous PyPy 3.11)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")

_M31: int = 0x7FFFFFFF
_M62: int = 0x3FFFFFFFFFFFFFFF
MASK64: int = _M62

SRC_DICE: int = 1
SRC_MACHINE_SHUFFLE: int = 2
SRC_PIOCHE: int = 3
SRC_BOT_TIEBREAK: int = 4

_C0: int = 0x3E3779B9
_C1: int = 0x2F58476D
_C2: int = 0x34D049BB
_C3: int = 0x26E8FEB9
_C4: int = 0x30761D65
_C5: int = 0x27037ED1
_C6: int = 0x29F1A3B7
_C7: int = 0x3B9D412F


def _mul62(a: int, c_lt_2p30: int) -> int:
    a62 = a & _M62
    return ((a62 & _M31) * c_lt_2p30 + ((((a62 >> 31) * c_lt_2p30) & _M31) << 31)) & _M62


def _mix62(z: int) -> int:
    z = _mul62(z ^ (z >> 31), _C6)
    z = _mul62(z ^ (z >> 28), _C7)
    z = _mul62(z ^ (z >> 31), _C1)
    return (z ^ (z >> 30)) & _M62


def rand_u64(
    exp_seed: int,
    rep_id: int,
    source_type: int,
    tour: int,
    entity_id: int,
    draw_idx: int,
) -> int:
    h = (
        _mul62(exp_seed, _C0)
        ^ _mul62(rep_id + 1, _C3)
        ^ _mul62(source_type + 1, _C4)
        ^ _mul62(tour + 1, _C5)
        ^ _mul62(entity_id + 1, _C1)
        ^ _mul62(draw_idx + 1, _C2)
    ) & _M62
    return _mix62(h)


def rand_below(
    upper: int,
    exp_seed: int,
    rep_id: int,
    source_type: int,
    tour: int,
    entity_id: int,
    draw_idx: int,
) -> int:
    assert 0 < upper <= _M31
    u = rand_u64(exp_seed, rep_id, source_type, tour, entity_id, draw_idx)
    return (((u >> 31) & _M31) * upper) >> 31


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
