"""Ordre universel des 6 Peuples, matrice des 30 tuiles et 394 assises orientees (197 paires chirales)."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, permutations

ORDER_FAMILIES: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
PRIO_FAMILIES: dict[str, int] = {p: idx for idx, p in enumerate(ORDER_FAMILIES)}
PEUPLE_TO_ID: dict[str, int] = {"M": 0, "R": 1, "O": 2, "H": 3, "E": 4, "I": 5}

ANIMAUX_SAUVAGES: frozenset[str] = frozenset(("M", "R", "O"))
PEUPLES_ONIRIQUES: frozenset[str] = frozenset(("H", "E"))

FAMILLE_GARDIEN: str = "GARDIEN"
FAMILLE_REVE: str = "REVE"
FAMILLE_CROISSANCE: str = "CROISSANCE"

TRIG_PARADE: int = 1
TRIG_FURTIVITE: int = 2
TRIG_ENTRAIDE: int = 3
NATURAL_TRIGGER_BY_PEUPLE: dict[str, int] = {
    "M": TRIG_PARADE,
    "R": TRIG_FURTIVITE,
    "O": TRIG_ENTRAIDE,
}

MATRICE_PAIRES: dict[str, tuple[str, str]] = {
    "M_R": ("G1", "G2"),
    "R_M": ("G2", "G1"),
    "M_O": ("G3", "G4"),
    "O_M": ("G4", "G3"),
    "R_O": ("G5", "G6"),
    "O_R": ("G6", "G5"),
    "M_H": ("G7", "R3"),
    "H_M": ("R3", "G7"),
    "M_E": ("G8", "R7"),
    "E_M": ("R7", "G8"),
    "R_H": ("G9", "R4"),
    "H_R": ("R4", "G9"),
    "R_E": ("G10", "R8"),
    "E_R": ("R8", "G10"),
    "O_H": ("G11", "R5"),
    "H_O": ("R5", "G11"),
    "O_E": ("G12", "R9"),
    "E_O": ("R9", "G12"),
    "M_I": ("G13", "M1"),
    "I_M": ("M1", "G13"),
    "R_I": ("G14", "M2"),
    "I_R": ("M2", "G14"),
    "O_I": ("G15", "M3"),
    "I_O": ("M3", "G15"),
    "H_E": ("R1", "R2"),
    "E_H": ("R2", "R1"),
    "H_I": ("R6", "M4"),
    "I_H": ("M4", "R6"),
    "E_I": ("R10", "M5"),
    "I_E": ("M5", "R10"),
}

SYNERGY_META: dict[str, tuple[str, str, int]] = {
    "G1": (FAMILLE_GARDIEN, "M", 1),
    "G2": (FAMILLE_GARDIEN, "R", 2),
    "G3": (FAMILLE_GARDIEN, "M", 3),
    "G4": (FAMILLE_GARDIEN, "O", 4),
    "G5": (FAMILLE_GARDIEN, "R", 5),
    "G6": (FAMILLE_GARDIEN, "O", 6),
    "G7": (FAMILLE_GARDIEN, "M", 7),
    "G8": (FAMILLE_GARDIEN, "M", 8),
    "G9": (FAMILLE_GARDIEN, "R", 9),
    "G10": (FAMILLE_GARDIEN, "R", 10),
    "G11": (FAMILLE_GARDIEN, "O", 11),
    "G12": (FAMILLE_GARDIEN, "O", 12),
    "G13": (FAMILLE_GARDIEN, "M", 13),
    "G14": (FAMILLE_GARDIEN, "R", 14),
    "G15": (FAMILLE_GARDIEN, "O", 15),
    "R1": (FAMILLE_REVE, "H", 1),
    "R2": (FAMILLE_REVE, "E", 2),
    "R3": (FAMILLE_REVE, "H", 3),
    "R4": (FAMILLE_REVE, "H", 4),
    "R5": (FAMILLE_REVE, "H", 5),
    "R6": (FAMILLE_REVE, "H", 6),
    "R7": (FAMILLE_REVE, "E", 7),
    "R8": (FAMILLE_REVE, "E", 8),
    "R9": (FAMILLE_REVE, "E", 9),
    "R10": (FAMILLE_REVE, "E", 10),
    "M1": (FAMILLE_CROISSANCE, "I", 1),
    "M2": (FAMILLE_CROISSANCE, "I", 2),
    "M3": (FAMILLE_CROISSANCE, "I", 3),
    "M4": (FAMILLE_CROISSANCE, "I", 4),
    "M5": (FAMILLE_CROISSANCE, "I", 5),
}

TILE_REPOUSSE_SPEC: dict[str, tuple[str, str, str]] = {
    "G1": ("[1]", "M", "R"),
    "G2": ("[1]", "R", "M"),
    "G3": ("[1+1]", "M", "O"),
    "G4": ("[1]", "O", "M"),
    "G5": ("[1+1]", "R", "O"),
    "G6": ("[1+1]", "O", "R"),
    "G7": ("[2]", "M", "H"),
    "G8": ("[1]", "M", "E"),
    "G9": ("[1+1]", "R", "H"),
    "G10": ("[2]", "R", "E"),
    "G11": ("[1+1]", "O", "H"),
    "G12": ("[2]", "O", "E"),
    "G13": ("[1+1]", "M", "I"),
    "G14": ("[1]", "R", "I"),
    "G15": ("[1]", "O", "I"),
    "R1": ("[1]", "H", "E"),
    "R2": ("[2]", "E", "H"),
    "R3": ("[1]", "H", "M"),
    "R4": ("[1+1]", "H", "R"),
    "R5": ("[1+1]", "H", "O"),
    "R6": ("[2]", "H", "I"),
    "R7": ("[1]", "E", "M"),
    "R8": ("[1+1]", "E", "R"),
    "R9": ("[1]", "E", "O"),
    "R10": ("[1+1]", "E", "I"),
    "M1": ("[1+1]", "I", "M"),
    "M2": ("[1]", "I", "R"),
    "M3": ("[1]", "I", "O"),
    "M4": ("[2]", "I", "H"),
    "M5": ("[1+1]", "I", "E"),
}

LOCKED_GARDIEN_CASTING: dict[str, str] = {
    "G1": "Le Jaguar",
    "G2": "Le Caïman noir",
    "G3": "L'Atèle",
    "G4": "La Harpie féroce",
    "G5": "L'Iguane vert",
    "G6": "Le Toucan toco",
    "G7": "Le Tapir",
    "G8": "Le Boto",
    "G9": "L'Anaconda vert",
    "G10": "La Matamata",
    "G11": "L'Ara rouge",
    "G12": "L'Ibijau",
    "G13": "Le Tamanoir",
    "G14": "Le Téju",
    "G15": "Le Colibri",
}

LOCKED_TILE_NAMES: dict[str, str] = {
    **LOCKED_GARDIEN_CASTING,
    "R1": "Le Rêve du Chamane",
    "R2": "L'Aïeule d'Écorce",
    "R3": "Le Rêve de la Guerrière",
    "R4": "Le Rêve de l'Activiste",
    "R5": "Le Rêve de la Cheffe",
    "R6": "Le Rêve de la Petite Fille",
    "R7": "Le Gardien aux Pas Inversés",
    "R8": "La Mère des Eaux Noires",
    "R9": "Le Siffleur des Brumes",
    "R10": "Le Tisseur de Lucioles",
    "M1": "La Termitière-Cathédrale",
    "M2": "Le Bivouac des Légionnaires",
    "M3": "Le Guêpier des Hautes Cimes",
    "M4": "La Ruche des Mélipones",
    "M5": "Les Jardins des Coupe-Feuilles",
}

LOCKED_GARDIEN_TRIGGERS: dict[str, tuple[int, int]] = {
    "G1": (TRIG_PARADE, TRIG_FURTIVITE),
    "G2": (TRIG_FURTIVITE, TRIG_PARADE),
    "G3": (TRIG_PARADE, TRIG_ENTRAIDE),
    "G4": (TRIG_ENTRAIDE, TRIG_PARADE),
    "G5": (TRIG_FURTIVITE, TRIG_ENTRAIDE),
    "G6": (TRIG_ENTRAIDE, TRIG_FURTIVITE),
    "G7": (TRIG_PARADE, TRIG_ENTRAIDE),
    "G8": (TRIG_PARADE, TRIG_FURTIVITE),
    "G9": (TRIG_FURTIVITE, TRIG_ENTRAIDE),
    "G10": (TRIG_FURTIVITE, TRIG_PARADE),
    "G11": (TRIG_ENTRAIDE, TRIG_PARADE),
    "G12": (TRIG_ENTRAIDE, TRIG_FURTIVITE),
    "G13": (TRIG_PARADE, TRIG_ENTRAIDE),
    "G14": (TRIG_FURTIVITE, TRIG_ENTRAIDE),
    "G15": (TRIG_ENTRAIDE, TRIG_PARADE),
}

_CANON_ORDER_197: tuple[str, ...] = ("H", "E", "M", "R", "O", "I")
_CANON_RANK_197: dict[str, int] = {p: idx for idx, p in enumerate(_CANON_ORDER_197)}


@dataclass(frozen=True, slots=True)
class CanonicalAssise:
    index: int
    n_players: int
    key: str
    composition_key: str
    peuples: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class OrientedAssise:
    index: int
    pair_id: int
    orientation: str
    n_players: int
    key: str
    mirror_key: str
    dihedral_key: str
    composition_key: str
    peuples: tuple[str, ...]
    nb_animaux: int
    nb_oniriques: int
    has_insectes: bool


def _canon_dihedral(peuples: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
    n = len(peuples)
    best: tuple[str, ...] | None = None
    best_rk: tuple[int, ...] | None = None
    for seq in (peuples, tuple(reversed(peuples))):
        for shift in range(n):
            rot = seq[shift:] + seq[:shift]
            rk = tuple(_CANON_RANK_197[p] for p in rot)
            if best_rk is None or rk < best_rk:
                best_rk, best = rk, rot
    assert best is not None
    return f"N{n}-{''.join(best)}", best


def _canon_cyclic(peuples: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
    n = len(peuples)
    best: tuple[str, ...] | None = None
    best_rk: tuple[int, ...] | None = None
    for shift in range(n):
        rot = peuples[shift:] + peuples[:shift]
        rk = tuple(_CANON_RANK_197[p] for p in rot)
        if best_rk is None or rk < best_rk:
            best_rk, best = rk, rot
    assert best is not None
    return f"N{n}-{''.join(best)}", best


def enumerate_197_canonical_assises() -> tuple[CanonicalAssise, ...]:
    out: list[CanonicalAssise] = []
    idx = 1
    for n in (3, 4, 5, 6):
        seen: set[str] = set()
        for subset in combinations(_CANON_ORDER_197, n):
            comp_key = f"N{n}-{''.join(subset)}"
            first = subset[0]
            for tail in permutations(subset[1:]):
                key, seq = _canon_dihedral((first, *tail))
                if key not in seen:
                    seen.add(key)
                    out.append(CanonicalAssise(idx, n, key, comp_key, seq))
                    idx += 1
    assert len(out) == 197
    return tuple(out)


def enumerate_394_oriented_assises() -> tuple[OrientedAssise, ...]:
    out: list[OrientedAssise] = []
    idx = 1
    for base in enumerate_197_canonical_assises():
        dk, ds = _canon_cyclic(base.peuples)
        mk, ms = _canon_cyclic(tuple(reversed(base.peuples)))
        nb_a = sum(1 for p in ds if p in ANIMAUX_SAUVAGES)
        nb_o = sum(1 for p in ds if p in PEUPLES_ONIRIQUES)
        has_i = "I" in ds
        out.append(
            OrientedAssise(
                idx,
                base.index,
                "DIRECT",
                base.n_players,
                dk,
                mk,
                base.key,
                base.composition_key,
                ds,
                nb_a,
                nb_o,
                has_i,
            )
        )
        out.append(
            OrientedAssise(
                idx + 1,
                base.index,
                "MIROIR",
                base.n_players,
                mk,
                dk,
                base.key,
                base.composition_key,
                ms,
                nb_a,
                nb_o,
                has_i,
            )
        )
        idx += 2
    assert len(out) == 394
    return tuple(out)


def is_horaire_assise(peuples: tuple[str, ...]) -> bool:
    n = len(peuples)
    i_min = min(range(n), key=lambda i: PRIO_FAMILIES[peuples[i]])
    return (
        PRIO_FAMILIES[peuples[(i_min + 1) % n]]
        < PRIO_FAMILIES[peuples[(i_min - 1) % n]]
    )


def frontier_slots_of_assise(peuples: tuple[str, ...]) -> tuple[str, ...]:
    n = len(peuples)
    slots: list[str] = []
    for s in range(n):
        t0, t1 = MATRICE_PAIRES[f"{peuples[s]}_{peuples[(s + 1) % n]}"]
        slots.extend((t0, t1))
    return tuple(slots)


ALL_394_ORIENTED_ASSISES: tuple[OrientedAssise, ...] = enumerate_394_oriented_assises()
