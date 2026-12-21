"""Portique local de qualité d'amazonia-sim-lab (v1.0-rc1 consolidé S1 — 7/7 portes)."""

from __future__ import annotations

import ast
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP_DIRS: frozenset[str] = frozenset(
    {".git", ".venv", ".tmp_runs", "__pycache__", ".pytest_cache", ".ruff_cache"}
)
FORBIDDEN_LLM_TOKENS: tuple[str, ...] = (
    "google.genai",
    "google.generativeai",
    "google_genai",
    "vertexai",
    "GEMINI_API_KEY",
    "google-genai",
    "google-generativeai",
    "google-cloud-aiplatform",
)


def verify_zero_paid_llm_api() -> None:
    import tomllib

    scanned = 0
    self_path = Path(__file__).resolve()
    audit_marker = "# " + "AUDIT"
    for py_file in sorted(ROOT.rglob("*.py")):
        if (
            any(part in SKIP_DIRS for part in py_file.parts)
            or py_file.resolve() == self_path
        ):
            continue
        scanned += 1
        src = py_file.read_text(encoding="utf-8")
        ast.parse(src, filename=py_file.as_posix())
        if audit_marker in src:
            raise RuntimeError(f"Commentaire {audit_marker} résiduel dans {py_file}")
        for tok in FORBIDDEN_LLM_TOKENS:
            if tok in src:
                raise RuntimeError(f"Token API LLM interdit ({tok}) dans {py_file}")
    pyproj_data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    deps = pyproj_data.get("project", {}).get("dependencies", [])
    if deps:
        raise RuntimeError(
            f"Dépendances externes interdites dans pyproject.toml : {deps}"
        )
    import re

    tile_id_re = re.compile(r"#\d\d")
    for bot_file in sorted((ROOT / "bots").glob("*.py")):
        bot_tree = ast.parse(
            bot_file.read_text(encoding="utf-8"), filename=bot_file.as_posix()
        )
        for node in ast.walk(bot_tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                m = tile_id_re.search(node.value)
                if m is not None:
                    raise RuntimeError(
                        f"Identifiant de tuile interdit ({m.group(0)!r}) dans {bot_file}:{node.lineno}"
                    )
    print(
        f"[1/7] Garde Zero-API-LLM, Zero-#AUDIT, Zero-tile-ID dans bots/ & deps=[] ({scanned} fichiers Python) : OK"
    )


def verify_sealed_etape4_docs() -> None:
    for rel in (
        "docs/sources_v9/livret_regles_coeur.md",
        "docs/sources_v9/contrat_moteur_coeur.md",
    ):
        p = ROOT / rel
        if not p.is_file():
            raise FileNotFoundError(f"Document scellé Étape 4 manquant : {rel}")
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise RuntimeError(f"BOM UTF-8 interdit dans {rel}")
        txt = raw.decode("utf-8")
        if len(txt.splitlines()) < 100:
            raise RuntimeError(f"Contenu incomplet dans {rel}")
    print(
        "[2/7] Documents scellés Étape 4 (Livret humain & Contrat moteur, UTF-8 sans BOM) : OK"
    )


def verify_v1_catalog_and_studio_bundle() -> None:
    from engine import (
        ALL_197_CIRCLES,
        ALL_394_STARTS,
        ALL_TILE_IDS,
        CATALOG_30_TILES,
        FRONTIER_DEFS,
        UNIVERSAL_ORDER,
    )
    from scripts.build_studio_v9 import build_studio_bundle_js

    cat_path = ROOT / "contracts" / "tiles_v1_0_rc1.json"
    cat_bytes = cat_path.read_bytes()
    if cat_bytes.startswith(b"\xef\xbb\xbf") or b"\r" in cat_bytes:
        raise RuntimeError(f"Encodage invalide (BOM ou CRLF) dans {cat_path}")
    cat = json.loads(cat_bytes.decode("utf-8"))
    if cat.get("schema_version") != "1.0-rc1-s1":
        raise RuntimeError(f"schema_version inattendue dans {cat_path}")
    if tuple(cat["universal_order"]) != UNIVERSAL_ORDER:
        raise RuntimeError("Ordre universel désaligné dans tiles_v1_0_rc1.json")
    if len(CATALOG_30_TILES) != 30 or len(FRONTIER_DEFS) != 15:
        raise RuntimeError("Attendu 30 tuiles et 15 frontières dans tiles_v1_0_rc1.json")
    if len(ALL_197_CIRCLES) != 197 or len(ALL_394_STARTS) != 394:
        raise RuntimeError("Attendu 197 cercles et 394 départs")
    freq = Counter(tid for c in ALL_197_CIRCLES for tid in c.active_tiles)
    if any(freq[tid] != 64 for tid in ALL_TILE_IDS):
        raise RuntimeError("Chaque tuile doit apparaître dans exactement 64 cercles")

    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    bundle_bytes = bundle_path.read_bytes()
    if bundle_bytes.startswith(b"\xef\xbb\xbf") or b"\r" in bundle_bytes:
        raise RuntimeError("BOM ou CRLF interdit dans docs/data/studio_bundle_v9.js")
    if bundle_bytes.decode("utf-8") != build_studio_bundle_js(ROOT):
        raise RuntimeError(
            "docs/data/studio_bundle_v9.js désynchronisé : relancez scripts/build_studio_v9.py"
        )

    for rel in (
        "AI_GUIDE.md",
        "docs/HISTORIQUE_DEPUIS_V9_0.md",
        "docs/index.html",
        "docs/studio_v9.css",
        "docs/studio_v9.js",
        ".github/scripts/build_ai_context.sh",
    ):
        b = (ROOT / rel).read_bytes()
        if b.startswith(b"\xef\xbb\xbf") or b"\r" in b:
            raise RuntimeError(f"BOM ou CRLF interdit dans {rel}")
    for rel_web in ("docs/index.html", "docs/studio_v9.css", "docs/studio_v9.js"):
        txt = (ROOT / rel_web).read_text(encoding="utf-8")
        if "http://" in txt or "https://" in txt:
            raise RuntimeError(f"CDN ou URL externe interdit dans {rel_web}")

    node_bin = shutil.which("node")
    if node_bin is not None:
        subprocess.run([node_bin, "--check", str(bundle_path)], cwd=ROOT, check=True)
        subprocess.run(
            [node_bin, "--check", str(ROOT / "docs" / "studio_v9.js")],
            cwd=ROOT,
            check=True,
        )
    print(
        "[3/7] Catalogue SSOT v1.0-rc1 (30 tuiles / 15 frontières / 197 cercles) & Bundle Studio : OK"
    )


def run_tool(label: str, cmd: list[str]) -> None:
    print(f"{label} -> {' '.join(cmd)}", flush=True)
    env = dict(os.environ)
    py_dir = str(Path(sys.executable).resolve().parent)
    env["PATH"] = py_dir + os.pathsep + env.get("PATH", "")
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def run_fuzzer(n_games: int = 300) -> None:
    from bots import (
        AttentiveCoreAgent,
        FamilyRandomAgent,
        UniformRandomAgent,
        make_agent,
    )
    from engine import (
        ALL_197_CIRCLES,
        DIFFICULTIES,
        GameConfig,
        GameScenario,
        GameState,
        play_game,
    )

    arch_combos = (
        (False, False),
        (False, True),
        (True, False),
        (True, True),
    )
    for idx in range(n_games):
        circle = ALL_197_CIRCLES[(idx * 11) % len(ALL_197_CIRCLES)]
        diff = DIFFICULTIES[idx % len(DIFFICULTIES)]
        sc = GameScenario.generate(20261220 + idx)
        neut = (
            frozenset({circle.active_tiles[0]}) if (idx % 10 == 0) else frozenset()
        )
        cont = idx % 15 == 0
        disable_tri = idx % 2 == 0
        if idx < 8:
            w2_only, eot_build = arch_combos[idx % 4]
        else:
            m5 = idx % 5
            w2_only, eot_build = (False, False) if m5 < 2 else arch_combos[m5 - 1]
        st = GameState(
            GameConfig(
                peuples=circle.peuples,
                difficulty=diff,
                neutralized_tiles=neut,
                continue_after_triomphe=cont,
                disable_triomphe=disable_tri,
                build_wave2_only=w2_only,
                build_end_of_turn=eot_build,
            )
        )
        if idx < 8:
            ag = make_agent("B4_EXPERT", bot_seed=400 + idx)
        else:
            mod = idx % 3
            if mod == 0:
                ag = AttentiveCoreAgent(bot_seed=100 + idx)
            elif mod == 1:
                ag = UniformRandomAgent(bot_seed=200 + idx)
            else:
                ag = FamilyRandomAgent(bot_seed=300 + idx)
        res = play_game(st, sc, ag, check_invariants=True)
        assert st.metrics.bga_assaut_pauses == 0
        assert 1 <= res.tour_fin <= 7 and 0.0 <= res.ratio_score <= 1.0
    print(
        f"[7/7] Fuzzer d'invariants v1.0-rc3 pas-à-pas ({n_games} parties, 3..6J, 4 archis construction, supports neutres, B3/B4) : OK"
    )


def main() -> int:
    verify_zero_paid_llm_api()
    verify_sealed_etape4_docs()
    verify_v1_catalog_and_studio_bundle()
    run_tool("[4/7] ruff", [sys.executable, "-m", "ruff", "check", "."])
    run_tool("[5/7] pyright", [sys.executable, "-m", "pyright"])
    run_tool("[6/7] pytest", [sys.executable, "-m", "pytest", "-q"])
    run_fuzzer(300)
    print("verify_lot.py : 7/7 PORTES 100% VERT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
