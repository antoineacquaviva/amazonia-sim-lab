"""Source unique canonique des 30 tuiles et 15 frontières v1.0-rc1 consolidé S1."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any

FAMILLE_GARDIEN: str = "GARDIEN"
FAMILLE_REVE: str = "REVE"
FAMILLE_NID: str = "NID"

MODE_REFLEXE: str = "REFLEXE"
MODE_VOLONTAIRE: str = "VOLONTAIRE"

CATALOG_JSON_PATH: Path = (
    Path(__file__).resolve().parent.parent / "contracts" / "tiles_v1_0_rc1.json"
)


@dataclass(frozen=True, slots=True)
class TileDef:
    tile_id: str
    num: int
    name: str
    famille: str
    gouverneur: str
    voisin: str
    mode: str
    places: int
    bag_piece: str | None
    window: str
    summary: str

    @property
    def is_reflex_gardien(self) -> bool:
        return self.famille == FAMILLE_GARDIEN and self.mode == MODE_REFLEXE

    @property
    def is_voluntary_gardien(self) -> bool:
        return self.famille == FAMILLE_GARDIEN and self.mode == MODE_VOLONTAIRE


@dataclass(frozen=True, slots=True)
class FrontierDef:
    frontier_id: int
    peuple_a: str
    peuple_b: str
    tile_a_to_b: str
    tile_b_to_a: str


def _validate_and_index(
    raw: dict[str, Any],
) -> tuple[
    MappingProxyType[str, TileDef],
    MappingProxyType[tuple[str, str], str],
    tuple[FrontierDef, ...],
]:
    if raw.get("schema_version") != "1.0-rc1-s1":
        raise ValueError(f"schema_version inattendue : {raw.get('schema_version')!r}")

    raw_tiles = raw.get("tiles")
    raw_frontiers = raw.get("frontiers")
    if not isinstance(raw_tiles, list) or len(raw_tiles) != 30:
        raise ValueError("Attendu exactement 30 tuiles dans tiles_v1_0_rc1.json")
    if not isinstance(raw_frontiers, list) or len(raw_frontiers) != 15:
        raise ValueError("Attendu exactement 15 frontières dans tiles_v1_0_rc1.json")

    tiles_dict: dict[str, TileDef] = {}
    for entry in raw_tiles:
        td = TileDef(
            tile_id=str(entry["tile_id"]),
            num=int(entry["num"]),
            name=str(entry["name"]),
            famille=str(entry["famille"]),
            gouverneur=str(entry["gouverneur"]),
            voisin=str(entry["voisin"]),
            mode=str(entry["mode"]),
            places=int(entry["places"]),
            bag_piece=str(entry["bag_piece"]) if entry["bag_piece"] is not None else None,
            window=str(entry["window"]),
            summary=str(entry["summary"]),
        )
        if td.tile_id in tiles_dict:
            raise ValueError(f"Tuile dupliquée : {td.tile_id}")
        tiles_dict[td.tile_id] = td

    expected_ids = {f"#{i:02d}" for i in range(1, 31)}
    if set(tiles_dict.keys()) != expected_ids:
        raise ValueError("Les identifiants de tuiles doivent couvrir #01 à #30")

    frontier_map: dict[tuple[str, str], str] = {}
    frontier_defs: list[FrontierDef] = []
    for f_entry in raw_frontiers:
        pa, pb = str(f_entry["peuples"][0]), str(f_entry["peuples"][1])
        ta, tb = str(f_entry["tiles"][0]), str(f_entry["tiles"][1])
        tda, tdb = tiles_dict[ta], tiles_dict[tb]
        if tda.gouverneur != pa or tda.voisin != pb:
            raise ValueError(f"Désalignement frontière {ta} : attendu {pa}->{pb}")
        if tdb.gouverneur != pb or tdb.voisin != pa:
            raise ValueError(f"Désalignement frontière {tb} : attendu {pb}->{pa}")
        frontier_map[(pa, pb)] = ta
        frontier_map[(pb, pa)] = tb
        frontier_defs.append(
            FrontierDef(
                frontier_id=int(f_entry["frontier_id"]),
                peuple_a=pa,
                peuple_b=pb,
                tile_a_to_b=ta,
                tile_b_to_a=tb,
            )
        )

    if len(frontier_map) != 30:
        raise ValueError("La matrice orientée des frontières doit contenir 30 entrées")

    ordered_tiles = {
        f"#{i:02d}": tiles_dict[f"#{i:02d}"] for i in range(1, 31)
    }
    return (
        MappingProxyType(ordered_tiles),
        MappingProxyType(frontier_map),
        tuple(frontier_defs),
    )


def load_tiles_catalog_v1(
    path: Path | None = None,
) -> tuple[
    MappingProxyType[str, TileDef],
    MappingProxyType[tuple[str, str], str],
    tuple[FrontierDef, ...],
]:
    target = CATALOG_JSON_PATH if path is None else path
    raw_bytes = target.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf") or b"\r" in raw_bytes:
        raise ValueError(f"Encodage invalide (BOM ou CRLF) dans {target}")
    raw = json.loads(raw_bytes.decode("utf-8"))
    return _validate_and_index(raw)


CATALOG_30_TILES, FRONTIER_TILES, FRONTIER_DEFS = load_tiles_catalog_v1()
ALL_TILE_IDS: tuple[str, ...] = tuple(f"#{i:02d}" for i in range(1, 31))
VOLUNTARY_GARDIEN_IDS: frozenset[str] = frozenset(
    tid for tid, td in CATALOG_30_TILES.items() if td.is_voluntary_gardien
)
REFLEX_GARDIEN_IDS: frozenset[str] = frozenset(
    tid for tid, td in CATALOG_30_TILES.items() if td.is_reflex_gardien
)
GARDIEN_IDS: frozenset[str] = frozenset(
    tid for tid, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_GARDIEN
)
REVE_IDS: frozenset[str] = frozenset(
    tid for tid, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_REVE
)
NID_IDS: frozenset[str] = frozenset(
    tid for tid, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_NID
)
