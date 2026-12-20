"""Tests d'intégrité du catalogue v1.0-rc1 S1 (30 tuiles / 15 frontières) et du bundle Studio."""

from __future__ import annotations

import json
import shutil
import subprocess
from collections import Counter
from pathlib import Path

import pytest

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
from scripts.build_studio_v9 import build_studio_bundle_js, build_studio_payload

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

    # Vérifier la présence dans exactement 64 cercles par tuile
    tile_freq = Counter(
        tid for c in ALL_197_CIRCLES for tid in c.active_tiles
    )
    for tid in ALL_TILE_IDS:
        assert tile_freq[tid] == 64, (tid, tile_freq[tid])


def test_studio_bundle_sync_and_v1_payload() -> None:
    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    raw = bundle_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw
    assert raw.decode("utf-8") == build_studio_bundle_js(ROOT)

    payload = build_studio_payload(ROOT)
    assert payload["catalog_v1_0_rc1"] is not None
    assert len(payload["catalog_v1_0_rc1"]["tiles"]) == 30
    assert [d["id"] for d in payload["difficulties"]] == [
        "DECOUVERTE",
        "NORMAL",
        "TENDU",
    ]
    assert len(payload["assises_394"]) == 394


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js non disponible")
def test_studio_js_syntax_with_node() -> None:
    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    subprocess.run(["node", "--check", str(bundle_path)], cwd=ROOT, check=True)
    subprocess.run(
        ["node", "--check", str(ROOT / "docs" / "studio_v9.js")],
        cwd=ROOT,
        check=True,
    )
