"""Tests d'integrite du catalogue SSOT des 71 profils V9 et du bundle Studio."""

from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from bots import evaluate_post_turn_state
from engine import (
    ALL_394_ORIENTED_ASSISES,
    FAMILLE_GARDIEN,
    LOCKED_GARDIEN_CASTING,
    LOCKED_GARDIEN_TRIGGERS,
    LOCKED_TILE_NAMES,
    MATRICE_PAIRES,
    NATURAL_TRIGGER_BY_PEUPLE,
    ORDER_FAMILIES,
    STATUS_REPOUSSE,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
    CoreConfig,
    CoreState,
    TileSpec,
    apply_final_repousse,
    build_catalog,
)
from scripts.build_studio_v9 import build_studio_bundle_js

ROOT = Path(__file__).resolve().parent.parent

BANNED_LEXICON_RE = re.compile(
    r"route\s+foresti[eè]re|balancier|fum[eé]e\s+du\s+cigare|colonne|vigie|saboteur|r[eé]g[eé]n[eé]r",
    re.IGNORECASE,
)

TRIG_NAME_TO_ID = {
    "PARADE": TRIG_PARADE,
    "FURTIVITE": TRIG_FURTIVITE,
    "ENTRAIDE": TRIG_ENTRAIDE,
}


def _can_place_all_gardiens(tile_ids: tuple[str, ...]) -> bool:
    g_list = [tid for tid in tile_ids if SYNERGY_META[tid][0] == FAMILLE_GARDIEN]
    caps = {TRIG_PARADE: 2, TRIG_FURTIVITE: 2, TRIG_ENTRAIDE: 2}

    def _dfs(idx: int) -> bool:
        if idx == len(g_list):
            return True
        for trig in LOCKED_GARDIEN_TRIGGERS[g_list[idx]]:
            if caps[trig] > 0:
                caps[trig] -= 1
                if _dfs(idx + 1):
                    return True
                caps[trig] += 1
        return False

    return _dfs(0)


def test_ssot_catalog_integrity_and_engine_alignment() -> None:
    cat_path = ROOT / "contracts" / "tiles_candidates_v9.json"
    raw_bytes = cat_path.read_bytes()
    assert not raw_bytes.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw_bytes

    data = json.loads(raw_bytes.decode("utf-8"))
    assert data["schema_version"] == "9.3a"
    assert data["scanner_protocol"] == {
        "solo_background": "ETALON_DUAL15",
        "frontier_pairs_count": 85,
    }
    assert len(data["lots"]) == 4
    assert len(data["frontiers"]) == 15
    assert len(data["tiles"]) == 30

    tiles_by_id = {t["tile_id"]: t for t in data["tiles"]}
    assert set(tiles_by_id.keys()) == set(SYNERGY_META.keys())

    # Alignement exact des frontieres et somme des 85 paires 2x2
    pair_sum = 0
    for fr in data["frontiers"]:
        p0, p1 = fr["peuples"]
        assert fr["pair_key"] == f"{p0}_{p1}"
        assert MATRICE_PAIRES[fr["pair_key"]] == tuple(fr["tile_ids"])
        t0, t1 = fr["tile_ids"]
        pair_sum += len(tiles_by_id[t0]["profiles"]) * len(tiles_by_id[t1]["profiles"])
    assert pair_sum == 85

    # 71 profils, drapeaux exacts, mini_summary <= 45, zero vestige lexical banni
    all_profiles: list[tuple[str, dict[str, object]]] = []
    repousse_by_gov: dict[str, list[str]] = {p: [] for p in ORDER_FAMILIES}
    trig_counts: Counter[int] = Counter()

    for tid, tile in tiles_by_id.items():
        fam, gov, _num = SYNERGY_META[tid]
        motif, g_spec, vois = TILE_REPOUSSE_SPEC[tid]
        assert tile["famille"] == fam
        assert tile["gouverneur"] == gov == g_spec
        assert tile["voisin"] == vois
        assert tile["repousse_motif"] == motif
        assert tile["name"] == LOCKED_TILE_NAMES[tid]
        repousse_by_gov[gov].append(motif)

        if fam == FAMILLE_GARDIEN:
            assert tile["name"] == LOCKED_GARDIEN_CASTING[tid]
            tr_ids = tuple(TRIG_NAME_TO_ID[tr] for tr in tile["triggers"])
            assert len(tr_ids) == 2 and tr_ids[0] != tr_ids[1]
            assert tr_ids[0] == NATURAL_TRIGGER_BY_PEUPLE[gov]
            assert tr_ids == LOCKED_GARDIEN_TRIGGERS[tid]
            for tr in tr_ids:
                trig_counts[tr] += 1
        else:
            assert tile["triggers"] == []

        seen_pids: list[str] = []
        for prof in tile["profiles"]:
            pid = str(prof["profile_id"])
            seen_pids.append(pid)
            all_profiles.append((f"{tid}:{pid}", prof))
            assert str(prof["effect_key"]).startswith(f"{tid}_{pid}_")
            assert prof["nature"] in ("BRIQUE", "TWIST")
            assert len(str(prof["mini_summary"])) <= 45
            assert prof["metrics"] is None
            for txt_field in ("title", "mini_summary", "rule_text"):
                val = str(prof[txt_field])
                assert not BANNED_LEXICON_RE.search(val), (
                    f"Terme banni dans {tid}:{pid}.{txt_field}"
                )
                assert "*" not in val, f"Asterisque residuel dans {tid}:{pid}.{txt_field}"
        assert seen_pids == ["A", "B", "C"][: len(seen_pids)]

    assert len(all_profiles) == 71
    assert len({str(p["effect_key"]) for _, p in all_profiles}) == 71

    for gov, motifs in repousse_by_gov.items():
        assert Counter(motifs) == {"[1]": 2, "[1+1]": 2, "[2]": 1}, (gov, motifs)

    assert trig_counts[TRIG_PARADE] == 10
    assert trig_counts[TRIG_FURTIVITE] == 9
    assert trig_counts[TRIG_ENTRAIDE] == 11

    assert {k for k, p in all_profiles if p["is_continuous"]} == {
        "R7:A",
        "R4:B",
        "R8:A",
        "R1:C",
        "R2:B",
        "R2:C",
        "M1:A",
        "M1:B",
        "M1:C",
        "M2:A",
    }
    assert {k for k, p in all_profiles if p["bag_compatible"]} == {"G1:B", "G8:B"}
    assert {k for k, p in all_profiles if p["active_in_repousse"]} == {
        "G12:B",
        "R6:A",
        "M4:B",
    }

    # Placement simultane sans collision des Gardiens sur les 394 assises (197 paires)
    for assise in ALL_394_ORIENTED_ASSISES:
        cfg = CoreConfig(n_players=assise.n_players, peuples=assise.peuples)
        assert _can_place_all_gardiens(cfg.frontier_slots), assise.key


def test_custom_catalog_repousse_respects_tilespec() -> None:
    cat = build_catalog("ETALON", dual_gardiens=True)
    # Remplacer G1 ("[1]") par "[2]" et G2 ("[1]") par "[1+1]" uniquement dans custom_catalog
    g1 = cat["G1"]
    g2 = cat["G2"]
    cat["G1"] = TileSpec(
        g1.tile_id,
        g1.famille,
        g1.gouverneur,
        g1.voisin,
        "[2]",
        g1.triggers,
        g1.effect_kind,
    )
    cat["G2"] = TileSpec(
        g2.tile_id,
        g2.famille,
        g2.gouverneur,
        g2.voisin,
        "[1+1]",
        g2.triggers,
        g2.effect_kind,
    )
    cfg = CoreConfig(
        n_players=3,
        peuples=("M", "R", "O"),
        difficulty="DECOUVERTE",
        etalon=True,
        custom_catalog=cat,
    )
    st = CoreState(cfg)
    for r in range(3):
        st.arbres[r] = [0, 0, 0, 0, 1]
        st.souches[r] = [2, 2, 2, 2, 2]
    sl_g1 = st.slot_of_tile("G1")
    sl_g2 = st.slot_of_tile("G2")
    assert sl_g1 is not None and sl_g2 is not None
    st.slot_status[sl_g1] = STATUS_REPOUSSE
    st.slot_status[sl_g2] = STATUS_REPOUSSE

    # G1=[2] -> +2 sur M (ray 0) ; G2=[1+1] -> +1 sur R (ray 1) et +1 sur M (ray 0) => +3 M, +1 R
    val_eval = evaluate_post_turn_state(st.clone())
    go = apply_final_repousse(st)
    # Initial trees = 3 (1 per ray) + 3 on M + 1 on R = 7 trees
    assert go.score_arbres == 7
    assert val_eval > 0.0


def test_studio_bundle_determinism_utf8_and_zero_cdn() -> None:
    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    raw = bundle_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw
    expected = build_studio_bundle_js(ROOT)
    assert raw.decode("utf-8") == expected

    # Verifier la validite syntaxique JS de la sortie compilee
    # AUDIT [TEST-07 | TEST | MINEUR] : Node.js exigé sans garde, alors que verify_lot.py le rend facultatif
    # (shutil.which) : échec sur une VM sans Node. Piste : pytest.mark.skipif(shutil.which("node") is None).
    subprocess.run(
        ["node", "--check", str(bundle_path)],
        cwd=ROOT,
        check=True,
    )
    subprocess.run(
        ["node", "--check", str(ROOT / "docs" / "studio_v9.js")],
        cwd=ROOT,
        check=True,
    )

    for rel in (
        "docs/index.html",
        "docs/studio_v9.css",
        "docs/studio_v9.js",
        "docs/sources_v9/fichier_pont_temps_3a_studio.md",
    ):
        b = (ROOT / rel).read_bytes()
        assert not b.startswith(b"\xef\xbb\xbf"), f"BOM UTF-8 interdit : {rel}"
        assert b"\r" not in b, f"CRLF interdit : {rel}"

    for rel_web in ("docs/index.html", "docs/studio_v9.css", "docs/studio_v9.js"):
        txt = (ROOT / rel_web).read_text(encoding="utf-8")
        assert "http://" not in txt and "https://" not in txt, (
            f"URL externe interdite dans {rel_web}"
        )
