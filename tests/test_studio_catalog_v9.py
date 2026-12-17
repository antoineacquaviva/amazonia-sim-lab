"""Tests d'integrite du catalogue SSOT des 74 profils V9 et du bundle Studio."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

import pytest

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
from scripts.build_studio_v9 import (
    TILE_QUESTIONS,
    VERDICT_META,
    build_studio_bundle_js,
    build_studio_payload,
)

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
    assert data["schema_version"] == "9.4b"
    assert data["scanner_protocol"] == {
        "solo_background": "ETALON_DUAL15",
        "frontier_pairs_count": 92,
        "ecosystem_catalogs": 300,
        "bifurcation_rollouts": 6,
    }
    assert len(data["lots"]) == 4
    assert len(data["frontiers"]) == 15
    assert len(data["tiles"]) == 30

    tiles_by_id = {t["tile_id"]: t for t in data["tiles"]}
    assert set(tiles_by_id.keys()) == set(SYNERGY_META.keys())

    # Alignement exact des frontieres et somme des 92 paires 2x2
    pair_sum = 0
    for fr in data["frontiers"]:
        p0, p1 = fr["peuples"]
        assert fr["pair_key"] == f"{p0}_{p1}"
        assert MATRICE_PAIRES[fr["pair_key"]] == tuple(fr["tile_ids"])
        t0, t1 = fr["tile_ids"]
        pair_sum += len(tiles_by_id[t0]["profiles"]) * len(tiles_by_id[t1]["profiles"])
    assert pair_sum == 92

    # 74 profils, drapeaux exacts, mini_summary <= 45, zero vestige lexical banni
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

    assert len(all_profiles) == 74
    assert len({str(p["effect_key"]) for _, p in all_profiles}) == 74

    for gov, motifs in repousse_by_gov.items():
        assert Counter(motifs) == {"[1]": 2, "[1+1]": 2, "[2]": 1}, (gov, motifs)

    assert trig_counts[TRIG_PARADE] == 10
    assert trig_counts[TRIG_FURTIVITE] == 9
    assert trig_counts[TRIG_ENTRAIDE] == 11

    assert {k for k, p in all_profiles if p["is_continuous"]} == {
        "R7:A",
        "R4:B",
        "R8:A",
        "R2:B",
        "R2:C",
        "R10:C",
        "M1:A",
        "M1:B",
        "M1:C",
        "M2:A",
        "M3:C",
        "M5:C",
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
    assert go.score_arbres == 7
    assert val_eval > 0.0


def test_boussole_auteur_questions_and_metrics_modes() -> None:
    assert set(TILE_QUESTIONS.keys()) == set(SYNERGY_META.keys())
    assert len(TILE_QUESTIONS) == 30
    for tid, q in TILE_QUESTIONS.items():
        assert isinstance(q, str) and q.endswith(" ?"), tid

    # 1. Sans studio_metrics_v9.json (repertoire temporaire isole)
    with tempfile.TemporaryDirectory() as td:
        tmp_root = Path(td)
        (tmp_root / "contracts").mkdir(parents=True)
        (tmp_root / "docs" / "sources_v9").mkdir(parents=True)
        (tmp_root / "contracts" / "tiles_candidates_v9.json").write_text(
            (ROOT / "contracts" / "tiles_candidates_v9.json").read_text(
                encoding="utf-8"
            ),
            encoding="utf-8",
        )
        (tmp_root / "docs" / "sources_v9" / "livret_regles_coeur.md").write_text(
            "# Livret\n", encoding="utf-8"
        )
        no_metrics = build_studio_payload(tmp_root)
        assert no_metrics["metrics_loaded"] is False
        assert len(no_metrics["tiles"]) == 30
        for tile in no_metrics["tiles"]:
            assert tile["question"] == TILE_QUESTIONS[tile["tile_id"]]
            assert tile["editorial_pile"] is None
            assert tile["internal_contrast_pt"] is None
            for pr in tile["profiles"]:
                assert pr["metrics"] is None
                assert pr["editorial"] is None

    # 2. Avec data/studio_metrics_v9.json (resultats VM PyPy 61f5f86)
    metrics_path = ROOT / "data" / "studio_metrics_v9.json"
    assert metrics_path.is_file()
    with_metrics = build_studio_payload(ROOT)
    assert with_metrics["metrics_loaded"] is True
    assert set(with_metrics["tile_questions"].keys()) == set(TILE_QUESTIONS.keys())

    valid_piles = {"clair", "gouts", "table_ou_bridee", "revoir"}
    valid_verdicts = set(VERDICT_META.keys())
    by_key: dict[str, dict[str, object]] = {}
    for tile in with_metrics["tiles"]:
        assert tile["question"] == TILE_QUESTIONS[tile["tile_id"]]
        assert tile["editorial_pile"] in valid_piles
        assert isinstance(tile["editorial_advice"], str) and tile["editorial_advice"]
        assert isinstance(tile["internal_contrast_pt"], float)
        for pr in tile["profiles"]:
            ed = pr["editorial"]
            assert isinstance(ed, dict)
            assert ed["verdict_key"] in valid_verdicts
            assert ed["presence_level"] in {0, 1, 2, 3}
            assert ed["think_level"] in {-1, 0, 1, 2, 3}
            assert 0.0 <= float(ed["balance_pos_pct"]) <= 100.0
            by_key[f"{tile['tile_id']}:{pr['profile_id']}"] = ed

    assert len(by_key) == 74
    # Controles cibles sur les cas de calibration du Fichier-Pont 4A
    assert by_key["G1:A"]["verdict_key"] == "avere"
    assert (
        by_key["G1:A"]["alliance_text"]
        == "Belle alliance avec : Le Rêve du Chamane (A · La Transe, +0,9 pt)"
    )
    assert by_key["G1:A"]["bga_warning"] is None
    assert by_key["G2:A"]["verdict_key"] == "table"
    assert by_key["G2:A"]["alliance_text"] is None
    assert by_key["G7:A"]["verdict_key"] == "bridee"
    assert by_key["G2:B"]["verdict_key"] == "bridee"
    assert by_key["R3:B"]["verdict_key"] == "bridee"
    assert by_key["R3:B"]["bga_warning"] is not None
    assert by_key["G3:C"]["verdict_key"] == "bridee"
    assert by_key["G3:C"]["bga_warning"] is not None
    assert by_key["R10:C"]["verdict_key"] == "table"
    assert by_key["R10:C"]["think_level"] == -1
    assert by_key["R6:A"]["verdict_key"] in {"retrait", "direct", "avere"}
    assert by_key["R6:B"]["verdict_key"] == "retrait"
    assert by_key["M4:B"]["verdict_key"] == "direct"
    assert by_key["M5:C"]["verdict_key"] == "bridee"

    # 3. Avec catalogs_4b charge depuis un studio_metrics_v9.json complet
    with tempfile.TemporaryDirectory() as td4:
        r4 = Path(td4)
        (r4 / "contracts").mkdir(parents=True)
        (r4 / "docs" / "sources_v9").mkdir(parents=True)
        (r4 / "data").mkdir(parents=True)
        (r4 / "contracts" / "tiles_candidates_v9.json").write_text(
            (ROOT / "contracts" / "tiles_candidates_v9.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        (r4 / "docs" / "sources_v9" / "livret_regles_coeur.md").write_text(
            "# Livret\n", encoding="utf-8"
        )
        sample_metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        sample_metrics["catalogs_4b"] = {
            "total_catalogs_scanned": 768,
            "finalists": [
                {"id": f"CAT_{i}", "rank": i, "title": f"Finaliste {i}", "tiles_30": {}}
                for i in (1, 2, 3)
            ],
        }
        (r4 / "data" / "studio_metrics_v9.json").write_text(
            json.dumps(sample_metrics, ensure_ascii=False), encoding="utf-8"
        )
        with_4b = build_studio_payload(r4)
        assert with_4b["catalogs_4b"] is not None
        assert with_4b["catalogs_4b"]["total_catalogs_scanned"] == 768
        assert len(with_4b["catalogs_4b"]["finalists"]) == 3


def test_studio_bundle_determinism_utf8_and_zero_cdn() -> None:
    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    raw = bundle_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw
    expected = build_studio_bundle_js(ROOT)
    assert raw.decode("utf-8") == expected

    for rel in (
        "docs/index.html",
        "docs/studio_v9.css",
        "docs/studio_v9.js",
        "docs/sources_v9/fichier_pont_temps_3a_studio.md",
        "docs/sources_v9/fichier_pont_temps_3ter_audit_experience.md",
        "docs/sources_v9/fichier_pont_temps_4a_studio_trancher.md",
        "docs/sources_v9/fichier_pont_temps_4b_selection_catalogues.md",
        "scripts/run_passe_4b_vm.sh",
    ):
        b = (ROOT / rel).read_bytes()
        assert not b.startswith(b"\xef\xbb\xbf"), f"BOM UTF-8 interdit : {rel}"
        assert b"\r" not in b, f"CRLF interdit : {rel}"

    import os

    assert os.access(ROOT / "scripts" / "run_passe_4b_vm.sh", os.X_OK)

    for rel_web in ("docs/index.html", "docs/studio_v9.css", "docs/studio_v9.js"):
        txt = (ROOT / rel_web).read_text(encoding="utf-8")
        assert "http://" not in txt and "https://" not in txt, (
            f"URL externe interdite dans {rel_web}"
        )

    idx_txt = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "trancher-catalogs-4b" in idx_txt
    assert "tr-load-4b-frame-btn" in idx_txt

    js_txt = (ROOT / "docs" / "studio_v9.js").read_text(encoding="utf-8")
    assert "MENAGE" in js_txt
    assert "renderTrancherCatalogs4B" in js_txt
    assert "applyPasse4BFrame" in js_txt
    m_cat = re.search(
        r"function renderTrancherCatalogs4B\(\).*?function renderTrancher\(\)",
        js_txt,
        re.DOTALL,
    )
    assert m_cat is not None
    comp_src = m_cat.group(0)
    for bad_acronym in ("TVE", "CVaR20", "VLP"):
        assert bad_acronym not in comp_src


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js non disponible")
def test_studio_bundle_js_syntax_with_node() -> None:
    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    subprocess.run(["node", "--check", str(bundle_path)], cwd=ROOT, check=True)
    subprocess.run(
        ["node", "--check", str(ROOT / "docs" / "studio_v9.js")],
        cwd=ROOT,
        check=True,
    )
