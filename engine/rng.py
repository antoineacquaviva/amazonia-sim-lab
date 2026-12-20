"""Scénarios de tirages communs couplés (CRN) et PRNG interne indépendant des bots (stdlib PyPy/CPython)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TypeVar

from engine.assises import UNIVERSAL_ORDER, normalize_peuple

T = TypeVar("T")

_MASK64: int = 0xFFFFFFFFFFFFFFFF
_INV_2P53: float = 1.0 / float(1 << 53)

PIECE_KIND_MACHINE: str = "MACHINE"
PIECE_KIND_PATRON: str = "PATRON"
PIECE_KIND_INFILTRE: str = "INFILTRE"
PIECE_KIND_MINI_TUILE: str = "MINI_TUILE"

MACHINE_ABATTEUSE: str = "ABATTEUSE"
MACHINE_BULLDOZER: str = "BULLDOZER"
MACHINE_TYPES: tuple[str, str] = (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)

MINI_TUILE_JAGUAR: str = "TUILES_SAC_JAGUAR"
MINI_TUILE_BOTO: str = "TUILES_SAC_BOTO"

NUM_TOURS_SCENARIO: int = 7


@dataclass(frozen=True, slots=True)
class BagPiece:
    """Identifiant canonique immuable d'une pièce physique pouvant entrer dans le sac."""

    kind: str
    peuple: str | None = None
    subtype: str | None = None
    piece_id: int = field(default=-1, compare=False)

    def label(self) -> str:
        if self.kind == PIECE_KIND_PATRON:
            return "PATRON"
        if self.kind == PIECE_KIND_MINI_TUILE:
            assert self.subtype is not None
            return self.subtype
        if self.kind == PIECE_KIND_INFILTRE:
            return f"({self.peuple}, INFILTRE)"
        return f"({self.peuple}, {self.subtype})"


PATRON_PIECE: BagPiece = BagPiece(kind=PIECE_KIND_PATRON, piece_id=12)
JAGUAR_BAG_PIECE: BagPiece = BagPiece(
    kind=PIECE_KIND_MINI_TUILE,
    peuple="MAMMIFERES",
    subtype=MINI_TUILE_JAGUAR,
    piece_id=19,
)
BOTO_BAG_PIECE: BagPiece = BagPiece(
    kind=PIECE_KIND_MINI_TUILE,
    peuple="MAMMIFERES",
    subtype=MINI_TUILE_BOTO,
    piece_id=20,
)


_MACHINE_PIECES: dict[tuple[str, str], BagPiece] = {}
_INFILTRE_PIECES: dict[str, BagPiece] = {}
_next_machine_id = 0
for _idx, _p in enumerate(UNIVERSAL_ORDER):
    _short = _p[0]
    for _mt in MACHINE_TYPES:
        _mp = BagPiece(
            kind=PIECE_KIND_MACHINE,
            peuple=_p,
            subtype=_mt,
            piece_id=_next_machine_id,
        )
        _next_machine_id += 1
        _MACHINE_PIECES[(_p, _mt)] = _mp
        _MACHINE_PIECES[(_short, _mt)] = _mp
    _ip = BagPiece(
        kind=PIECE_KIND_INFILTRE,
        peuple=_p,
        subtype="INFILTRE",
        piece_id=13 + _idx,
    )
    _INFILTRE_PIECES[_p] = _ip
    _INFILTRE_PIECES[_short] = _ip


def machine_piece(peuple: str, mtype: str) -> BagPiece:
    res = _MACHINE_PIECES.get((peuple, mtype))
    if res is not None:
        return res
    p = normalize_peuple(peuple)
    if mtype not in MACHINE_TYPES:
        raise ValueError(f"Type de machine invalide : {mtype!r}")
    return _MACHINE_PIECES[(p, mtype)]


def infiltre_piece(peuple: str) -> BagPiece:
    res = _INFILTRE_PIECES.get(peuple)
    if res is not None:
        return res
    return _INFILTRE_PIECES[normalize_peuple(peuple)]


def _build_canonical_21_pieces() -> tuple[BagPiece, ...]:
    pieces: list[BagPiece] = []
    for p in UNIVERSAL_ORDER:
        pieces.append(machine_piece(p, MACHINE_ABATTEUSE))
        pieces.append(machine_piece(p, MACHINE_BULLDOZER))
    pieces.append(PATRON_PIECE)
    for p in UNIVERSAL_ORDER:
        pieces.append(infiltre_piece(p))
    pieces.append(JAGUAR_BAG_PIECE)
    pieces.append(BOTO_BAG_PIECE)
    assert len(pieces) == 21
    assert all(p.piece_id == idx for idx, p in enumerate(pieces))
    return tuple(pieces)


CANONICAL_21_BAG_PIECES: tuple[BagPiece, ...] = _build_canonical_21_pieces()


class _SplitMix64:
    """PRNG 64 bits pur Python, rapide et reproductible bit-à-bit entre CPython et PyPy."""

    __slots__ = ("_state",)

    def __init__(self, seed: int) -> None:
        self._state = seed & _MASK64

    def next_u64(self) -> int:
        self._state = (self._state + 0x9E3779B97F4A7C15) & _MASK64
        z = self._state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
        return (z ^ (z >> 31)) & _MASK64

    def randbelow(self, upper: int) -> int:
        if upper <= 0:
            raise ValueError(f"upper doit être > 0, reçu {upper}")
        threshold = (1 << 64) % upper
        while True:
            r = self.next_u64()
            if r >= threshold:
                return r % upper

    def shuffle(self, items: Sequence[T]) -> list[T]:
        out = list(items)
        for i in range(len(out) - 1, 0, -1):
            j = self.randbelow(i + 1)
            out[i], out[j] = out[j], out[i]
        return out


def _mix64(z: int) -> int:
    z &= _MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (z ^ (z >> 31)) & _MASK64


def _derive_seed(base_seed: int, tour: int, stream_id: int, sub_id: int = 0) -> int:
    a = _mix64((base_seed & _MASK64) + 0x9E3779B97F4A7C15)
    b = ((tour + 1) * 0xD1B54A32D192ED03) & _MASK64
    c = ((stream_id + 1) * 0x94D049BB133111EB) & _MASK64
    d = ((sub_id + 1) * 0xBF58476D1CE4E5B9) & _MASK64
    return _mix64(a ^ b ^ c ^ d + 0x9E3779B97F4A7C15)


@dataclass(frozen=True, slots=True)
class GameScenario:
    """Aléa intégral du moteur sur 7 tours (CRN), strictement isolé des agents."""

    scenario_seed: int
    bag_priorities: MappingProxyType[int, MappingProxyType[BagPiece, float]]
    draw_seat_order: MappingProxyType[int, tuple[str, ...]]
    dice_rolls: MappingProxyType[int, MappingProxyType[str, tuple[int, int]]]

    @classmethod
    def generate(cls, scenario_seed: int, *, _max_tour: int = NUM_TOURS_SCENARIO) -> GameScenario:
        bag_p: dict[int, MappingProxyType[BagPiece, float]] = {}
        seat_ord: dict[int, tuple[str, ...]] = {}
        dice: dict[int, MappingProxyType[str, tuple[int, int]]] = {}
        base_a = _mix64((scenario_seed & _MASK64) + 0x9E3779B97F4A7C15)
        inv_21 = 1.0 / 21.0
        pieces_base = CANONICAL_21_BAG_PIECES
        order_base = UNIVERSAL_ORDER

        for tour in range(1, _max_tour + 1):
            t_mix = ((tour + 1) * 0xD1B54A32D192ED03) & _MASK64
            # 1) Permutation uniforme des 21 pièces -> 21 clés flottantes distinctes dans (0, 1)
            s_bag = _mix64((base_a ^ t_mix ^ 0x29A14F7A2E3B1123) + 0x9E3779B97F4A7C15)
            perm_pieces = list(pieces_base)
            for i in range(20, 0, -1):
                s_bag = (s_bag + 0x9E3779B97F4A7C15) & _MASK64
                r = _mix64(s_bag)
                j = r % (i + 1)
                perm_pieces[i], perm_pieces[j] = perm_pieces[j], perm_pieces[i]
            bag_p[tour] = MappingProxyType(
                {piece: (rank + 0.5) * inv_21 for rank, piece in enumerate(perm_pieces)}
            )

            # 2) Ordre uniforme de main dans le sac parmi les 6 Peuples
            s_ord = _mix64((base_a ^ t_mix ^ 0x5E7B2C1D9A8F4451) + 0x9E3779B97F4A7C15)
            perm_ord = list(order_base)
            for i in range(5, 0, -1):
                s_ord = (s_ord + 0x9E3779B97F4A7C15) & _MASK64
                r = _mix64(s_ord)
                j = r % (i + 1)
                perm_ord[i], perm_ord[j] = perm_ord[j], perm_ord[i]
            seat_ord[tour] = tuple(perm_ord)

            # 3) Couple de dés indépendants (d1, d2) pour chacun des 6 Peuples
            tour_dice: dict[str, tuple[int, int]] = {}
            s_d = _mix64((base_a ^ t_mix ^ 0x7C3D91E2A4B56789) + 0x9E3779B97F4A7C15)
            lim6 = (1 << 64) % 6
            for peuple in order_base:
                while True:
                    s_d = (s_d + 0x9E3779B97F4A7C15) & _MASK64
                    r1 = _mix64(s_d)
                    if r1 >= lim6:
                        d1 = (r1 % 6) + 1
                        break
                while True:
                    s_d = (s_d + 0x9E3779B97F4A7C15) & _MASK64
                    r2 = _mix64(s_d)
                    if r2 >= lim6:
                        d2 = (r2 % 6) + 1
                        break
                tour_dice[peuple] = (d1, d2)
            dice[tour] = MappingProxyType(tour_dice)

        return cls(
            scenario_seed=int(scenario_seed),
            bag_priorities=MappingProxyType(bag_p),
            draw_seat_order=MappingProxyType(seat_ord),
            dice_rolls=MappingProxyType(dice),
        )

    @classmethod
    def generate_turn1(cls, scenario_seed: int) -> GameScenario:
        """Génère uniquement le Tour 1 (identique au Tour 1 de generate) pour les tests d'Écoute."""
        return cls.generate(scenario_seed, _max_tour=1)


class BotRng:
    """PRNG interne des bots, 100 % séparé de GameScenario, avec flux indépendant par Peuple."""

    __slots__ = ("_streams", "bot_seed")

    def __init__(self, bot_seed: int) -> None:
        self.bot_seed = int(bot_seed)
        self._streams: dict[str, _SplitMix64] = {
            p: _SplitMix64(_derive_seed(self.bot_seed, 0, stream_id=99, sub_id=idx))
            for idx, p in enumerate(UNIVERSAL_ORDER)
        }

    def _stream(self, peuple: str) -> _SplitMix64:
        return self._streams[normalize_peuple(peuple)]

    def randbelow(self, peuple: str, upper: int) -> int:
        return self._stream(peuple).randbelow(upper)

    def random(self, peuple: str) -> float:
        return (self._stream(peuple).next_u64() >> 11) * _INV_2P53

    def choice(self, peuple: str, seq: Sequence[T]) -> T:
        if not seq:
            raise ValueError("Séquence vide dans BotRng.choice")
        return seq[self.randbelow(peuple, len(seq))]

    def clone(self) -> BotRng:
        out = BotRng.__new__(BotRng)
        out.bot_seed = self.bot_seed
        out._streams = {}
        for p, sm in self._streams.items():
            c = _SplitMix64(0)
            c._state = sm._state
            out._streams[p] = c
        return out
