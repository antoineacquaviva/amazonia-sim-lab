"""Tests d'intégrité du catalogue SSOT v1.0-rc1 (30 tuiles / 15 frontières / 197 cercles)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from engine import (
    ALL_197_CIRCLES,
    ALL_TILE_IDS,
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
    FRONTIER_DEFS,
    FRONTIER_TILES,
    MODE_REFLEXE,
    MODE_VOLONTAIRE,
    UNIVERSAL_ORDER,
)

ROOT = Path(__file__).resolve().parent.parent


def test_v1_0_rc1_ssot_catalog_integrity() -> None:
    cat_path = ROOT / "contracts" / "tiles_v1_0_rc1.json"
    raw = cat_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw
    obj = json.loads(raw.decode("utf-8"))
    assert obj["schema_version"] == "1.0-rc1-s1"
    assert tuple(obj["universal_order"]) == UNIVERSAL_ORDER
    assert len(FRONTIER_DEFS) == 15
    assert len(FRONTIER_TILES) == 30
    assert len(CATALOG_30_TILES) == 30
    assert set(CATALOG_30_TILES.keys()) == set(ALL_TILE_IDS)

    fam_counts = Counter(td.famille for td in CATALOG_30_TILES.values())
    assert fam_counts == {
        FAMILLE_GARDIEN: 15,
        FAMILLE_REVE: 10,
        FAMILLE_NID: 5,
    }
    mode_g = Counter(
        td.mode for td in CATALOG_30_TILES.values() if td.famille == FAMILLE_GARDIEN
    )
    assert mode_g == {MODE_REFLEXE: 3, MODE_VOLONTAIRE: 12}

    tile_freq = Counter(tid for c in ALL_197_CIRCLES for tid in c.active_tiles)
    for tid in ALL_TILE_IDS:
        assert tile_freq[tid] == 64, (tid, tile_freq[tid])
