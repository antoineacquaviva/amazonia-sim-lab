"""Ordre universel des 6 Peuples, topologie circulaire et énumérateur des 197 cercles (394 départs)."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, permutations
from types import MappingProxyType

from engine.catalog import FRONTIER_TILES

PEUPLE_MAMMIFERES: str = "MAMMIFERES"
PEUPLE_REPTILES: str = "REPTILES"
PEUPLE_OISEAUX: str = "OISEAUX"
PEUPLE_HUMAINS: str = "HUMAINS"
PEUPLE_ENTITES: str = "ENTITES"
PEUPLE_INSECTES: str = "INSECTES"

UNIVERSAL_ORDER: tuple[str, ...] = (
    PEUPLE_MAMMIFERES,
    PEUPLE_REPTILES,
    PEUPLE_OISEAUX,
    PEUPLE_HUMAINS,
    PEUPLE_ENTITES,
    PEUPLE_INSECTES,
)

UNIVERSAL_RANK: MappingProxyType[str, int] = MappingProxyType(
    {p: idx for idx, p in enumerate(UNIVERSAL_ORDER)}
)

PEUPLE_FAMILY: MappingProxyType[str, str] = MappingProxyType(
    {
        PEUPLE_MAMMIFERES: "ANIMALE",
        PEUPLE_REPTILES: "ANIMALE",
        PEUPLE_OISEAUX: "ANIMALE",
        PEUPLE_HUMAINS: "ONIRIQUE",
        PEUPLE_ENTITES: "ONIRIQUE",
        PEUPLE_INSECTES: "ESSAIM",
    }
)

PEUPLES_ANIMAUX: frozenset[str] = frozenset(
    (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
)
PEUPLES_ONIRIQUES: frozenset[str] = frozenset((PEUPLE_HUMAINS, PEUPLE_ENTITES))

PEUPLE_SHORT_CODE: MappingProxyType[str, str] = MappingProxyType(
    {
        PEUPLE_MAMMIFERES: "M",
        PEUPLE_REPTILES: "R",
        PEUPLE_OISEAUX: "O",
        PEUPLE_HUMAINS: "H",
        PEUPLE_ENTITES: "E",
        PEUPLE_INSECTES: "I",
    }
)

_CODE_TO_PEUPLE: MappingProxyType[str, str] = MappingProxyType(
    {
        "M": PEUPLE_MAMMIFERES,
        "R": PEUPLE_REPTILES,
        "O": PEUPLE_OISEAUX,
        "H": PEUPLE_HUMAINS,
        "E": PEUPLE_ENTITES,
        "I": PEUPLE_INSECTES,
        **{p: p for p in UNIVERSAL_ORDER},
    }
)

DIFFICULTIES: tuple[str, ...] = ("NORMAL", "DIFFICILE")


def normalize_peuple(code_or_name: str) -> str:
    """Normalise un code court ('M'..'I') ou nom complet vers le nom canonique v1.0-rc1."""
    key = code_or_name.strip().upper()
    if key not in _CODE_TO_PEUPLE:
        raise ValueError(f"Peuple inconnu : {code_or_name!r}")
    return _CODE_TO_PEUPLE[key]


def active_tiles_for_circle(peuples: tuple[str, ...]) -> tuple[str, ...]:
    """Retourne les 2*N tuiles actives du cercle, triées canoniquement par identifiant (#01..#30)."""
    norm = tuple(normalize_peuple(p) for p in peuples)
    n = len(norm)
    out: list[str] = []
    for i in range(n):
        a = norm[i]
        b = norm[(i + 1) % n]
        out.append(FRONTIER_TILES[(a, b)])
        out.append(FRONTIER_TILES[(b, a)])
    return tuple(sorted(out))


def _canon_dihedral(peuples: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
    n = len(peuples)
    best_rk: tuple[int, ...] | None = None
    best_seq: tuple[str, ...] | None = None
    for seq in (peuples, tuple(reversed(peuples))):
        for shift in range(n):
            rot = seq[shift:] + seq[:shift]
            rk = tuple(UNIVERSAL_RANK[p] for p in rot)
            if best_rk is None or rk < best_rk:
                best_rk = rk
                best_seq = rot
    assert best_seq is not None
    short = "".join(PEUPLE_SHORT_CODE[p] for p in best_seq)
    return f"N{n}-{short}", best_seq


def _canon_cyclic(peuples: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
    n = len(peuples)
    best_rk: tuple[int, ...] | None = None
    best_seq: tuple[str, ...] | None = None
    for shift in range(n):
        rot = peuples[shift:] + peuples[:shift]
        rk = tuple(UNIVERSAL_RANK[p] for p in rot)
        if best_rk is None or rk < best_rk:
            best_rk = rk
            best_seq = rot
    assert best_seq is not None
    short = "".join(PEUPLE_SHORT_CODE[p] for p in best_seq)
    return f"N{n}-{short}", best_seq


def is_horaire_circle(peuples: tuple[str, ...]) -> bool:
    norm = tuple(normalize_peuple(p) for p in peuples)
    n = len(norm)
    i_min = min(range(n), key=lambda i: UNIVERSAL_RANK[norm[i]])
    return (
        UNIVERSAL_RANK[norm[(i_min + 1) % n]]
        < UNIVERSAL_RANK[norm[(i_min - 1) % n]]
    )


@dataclass(frozen=True, slots=True)
class CircleSpec:
    circle_id: int
    n_players: int
    key: str
    composition_key: str
    peuples: tuple[str, ...]
    active_tiles: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class StartCellSpec:
    cell_id: int
    circle: CircleSpec
    difficulty: str


@dataclass(frozen=True, slots=True)
class OrientedCircleSpec:
    index: int
    circle_id: int
    orientation: str
    n_players: int
    key: str
    mirror_key: str
    dihedral_key: str
    composition_key: str
    peuples: tuple[str, ...]
    short_peuples: tuple[str, ...]
    active_tiles: tuple[str, ...]
    nb_animaux: int
    nb_oniriques: int
    has_insectes: bool


def enumerate_197_circles() -> tuple[CircleSpec, ...]:
    """Énumère de façon canonique les 197 cercles non orientés distincts (20+45+72+60)."""
    out: list[CircleSpec] = []
    cid = 1
    for n in (3, 4, 5, 6):
        seen: set[str] = set()
        for subset in combinations(UNIVERSAL_ORDER, n):
            comp_key = f"N{n}-{''.join(PEUPLE_SHORT_CODE[p] for p in subset)}"
            first = subset[0]
            for tail in permutations(subset[1:]):
                key, seq = _canon_dihedral((first, *tail))
                if key not in seen:
                    seen.add(key)
                    out.append(
                        CircleSpec(
                            circle_id=cid,
                            n_players=n,
                            key=key,
                            composition_key=comp_key,
                            peuples=seq,
                            active_tiles=active_tiles_for_circle(seq),
                        )
                    )
                    cid += 1
    if len(out) != 197:
        raise AssertionError(f"Attendu 197 cercles canoniques, obtenu {len(out)}")
    return tuple(out)


def enumerate_394_starts() -> tuple[StartCellSpec, ...]:
    """Énumère les 394 départs (197 cercles x 2 niveaux de difficulté)."""
    out: list[StartCellSpec] = []
    cell_id = 1
    for circle in ALL_197_CIRCLES:
        for diff in DIFFICULTIES:
            out.append(StartCellSpec(cell_id=cell_id, circle=circle, difficulty=diff))
            cell_id += 1
    if len(out) != 394:
        raise AssertionError(f"Attendu 394 départs, obtenu {len(out)}")
    return tuple(out)


enumerate_591_starts = enumerate_394_starts


def enumerate_394_oriented_circles() -> tuple[OrientedCircleSpec, ...]:
    """Énumère les 394 dispositions orientées (197 paires direct/miroir)."""
    out: list[OrientedCircleSpec] = []
    idx = 1
    for base in ALL_197_CIRCLES:
        dk, ds = _canon_cyclic(base.peuples)
        mk, ms = _canon_cyclic(tuple(reversed(base.peuples)))
        nb_a = sum(1 for p in ds if p in PEUPLES_ANIMAUX)
        nb_o = sum(1 for p in ds if p in PEUPLES_ONIRIQUES)
        has_i = PEUPLE_INSECTES in ds
        out.append(
            OrientedCircleSpec(
                index=idx,
                circle_id=base.circle_id,
                orientation="DIRECT",
                n_players=base.n_players,
                key=dk,
                mirror_key=mk,
                dihedral_key=base.key,
                composition_key=base.composition_key,
                peuples=ds,
                short_peuples=tuple(PEUPLE_SHORT_CODE[p] for p in ds),
                active_tiles=active_tiles_for_circle(ds),
                nb_animaux=nb_a,
                nb_oniriques=nb_o,
                has_insectes=has_i,
            )
        )
        out.append(
            OrientedCircleSpec(
                index=idx + 1,
                circle_id=base.circle_id,
                orientation="MIROIR",
                n_players=base.n_players,
                key=mk,
                mirror_key=dk,
                dihedral_key=base.key,
                composition_key=base.composition_key,
                peuples=ms,
                short_peuples=tuple(PEUPLE_SHORT_CODE[p] for p in ms),
                active_tiles=active_tiles_for_circle(ms),
                nb_animaux=nb_a,
                nb_oniriques=nb_o,
                has_insectes=has_i,
            )
        )
        idx += 2
    if len(out) != 394:
        raise AssertionError(f"Attendu 394 assises orientées, obtenu {len(out)}")
    return tuple(out)


ALL_197_CIRCLES: tuple[CircleSpec, ...] = enumerate_197_circles()
ALL_394_STARTS: tuple[StartCellSpec, ...] = enumerate_394_starts()
ALL_591_STARTS: tuple[StartCellSpec, ...] = ALL_394_STARTS
ALL_394_ORIENTED_CIRCLES: tuple[OrientedCircleSpec, ...] = (
    enumerate_394_oriented_circles()
)
