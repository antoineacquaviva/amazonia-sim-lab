"""Portique local de qualite d'amazonia-sim-lab (Coeur V9 scelle & Passe 3B Moteur/Studio)."""

from __future__ import annotations

import ast
import json
import os
import random
import re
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
BANNED_LEXICON_RE = re.compile(
    r"route\s+foresti[eè]re|balancier|fum[eé]e\s+du\s+cigare|colonne|vigie|saboteur|r[eé]g[eé]n[eé]r",
    re.IGNORECASE,
)


def verify_zero_paid_llm_api() -> None:
    scanned = 0
    self_path = Path(__file__).resolve()
    for py_file in sorted(ROOT.rglob("*.py")):
        if (
            any(part in SKIP_DIRS for part in py_file.parts)
            or py_file.resolve() == self_path
        ):
            continue
        scanned += 1
        src = py_file.read_text(encoding="utf-8")
        ast.parse(src, filename=py_file.as_posix())
        for tok in FORBIDDEN_LLM_TOKENS:
            if tok in src:
                raise RuntimeError(f"Token API LLM interdit ({tok}) dans {py_file}")
    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8").lower()
    for pkg in ("google-genai", "google-generativeai", "google-cloud-aiplatform"):
        if pkg in pyproj:
            raise RuntimeError(
                f"Dependance LLM payante interdite dans pyproject.toml : {pkg}"
            )
    print(f"[1/7] Garde Zero-API-LLM ({scanned} fichiers Python) : OK")


def verify_sealed_etape4_docs() -> None:
    for rel in (
        "docs/sources_v9/livret_regles_coeur.md",
        "docs/sources_v9/contrat_moteur_coeur.md",
    ):
        p = ROOT / rel
        if not p.is_file():
            raise FileNotFoundError(f"Document scelle Etape 4 manquant : {rel}")
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise RuntimeError(f"BOM UTF-8 interdit dans {rel}")
        txt = raw.decode("utf-8")
        if len(txt.splitlines()) < 100:
            raise RuntimeError(f"Contenu incomplet dans {rel}")
    print(
        "[2/7] Documents scelles Etape 4 (Livret humain & Contrat moteur, UTF-8 sans BOM) : OK"
    )


def verify_studio_catalog_and_bundle() -> None:
    from engine import (
        ALL_394_ORIENTED_ASSISES,
        FAMILLE_GARDIEN,
        LOCKED_GARDIEN_CASTING,
        LOCKED_GARDIEN_TRIGGERS,
        LOCKED_TILE_NAMES,
        MATRICE_PAIRES,
        NATURAL_TRIGGER_BY_PEUPLE,
        ORDER_FAMILIES,
        SYNERGY_META,
        TILE_REPOUSSE_SPEC,
        TRIG_ENTRAIDE,
        TRIG_FURTIVITE,
        TRIG_PARADE,
        CoreConfig,
        list_registered_effect_kinds,
        load_candidates_v9,
    )
    from scripts.build_studio_v9 import build_studio_bundle_js

    cat_path = ROOT / "contracts" / "tiles_candidates_v9.json"
    cat_bytes = cat_path.read_bytes()
    if cat_bytes.startswith(b"\xef\xbb\xbf") or b"\r" in cat_bytes:
        raise RuntimeError(f"Encodage invalide (BOM ou CRLF) dans {cat_path}")
    cat = json.loads(cat_bytes.decode("utf-8"))

    tiles = cat["tiles"]
    frontiers = cat["frontiers"]
    if len(tiles) != 30 or len(frontiers) != 15:
        raise RuntimeError("Attendu exactement 30 tuiles et 15 frontieres dans SSOT")

    tiles_by_id = {t["tile_id"]: t for t in tiles}
    pair_sum = sum(
        len(tiles_by_id[f["tile_ids"][0]]["profiles"])
        * len(tiles_by_id[f["tile_ids"][1]]["profiles"])
        for f in frontiers
    )
    if pair_sum != 85:
        raise RuntimeError(f"Somme paires 2x2 invalide : {pair_sum} != 85")

    trig_map = {"PARADE": TRIG_PARADE, "FURTIVITE": TRIG_FURTIVITE, "ENTRAIDE": TRIG_ENTRAIDE}
    repousse_by_gov: dict[str, list[str]] = {p: [] for p in ORDER_FAMILIES}
    trig_counts: Counter[int] = Counter()
    n_profiles = 0

    for f in frontiers:
        if MATRICE_PAIRES[f["pair_key"]] != tuple(f["tile_ids"]):
            raise RuntimeError(f"Desalignement MATRICE_PAIRES sur {f['pair_key']}")

    for tid, tile in tiles_by_id.items():
        fam, gov, _ = SYNERGY_META[tid]
        motif, _, vois = TILE_REPOUSSE_SPEC[tid]
        if (
            tile["famille"] != fam
            or tile["gouverneur"] != gov
            or tile["voisin"] != vois
            or tile["repousse_motif"] != motif
            or tile["name"] != LOCKED_TILE_NAMES[tid]
        ):
            raise RuntimeError(f"Desalignement moteur sur tuile {tid}")
        repousse_by_gov[gov].append(motif)
        if fam == FAMILLE_GARDIEN:
            if tile["name"] != LOCKED_GARDIEN_CASTING[tid]:
                raise RuntimeError(f"Nom Gardien desaligne sur {tid}")
            t_ids = tuple(trig_map[x] for x in tile["triggers"])
            if (
                len(t_ids) != 2
                or t_ids[0] == t_ids[1]
                or t_ids[0] != NATURAL_TRIGGER_BY_PEUPLE[gov]
                or t_ids != LOCKED_GARDIEN_TRIGGERS[tid]
            ):
                raise RuntimeError(f"Triggers Gardien invalides sur {tid}")
            for t in t_ids:
                trig_counts[t] += 1
        for pr in tile["profiles"]:
            n_profiles += 1
            if len(str(pr["mini_summary"])) > 45:
                raise RuntimeError(f"mini_summary > 45 sur {tid}:{pr['profile_id']}")
            for k_txt in ("title", "mini_summary", "rule_text"):
                val = str(pr[k_txt])
                if BANNED_LEXICON_RE.search(val) or "*" in val:
                    raise RuntimeError(f"Lexique interdit sur {tid}:{pr['profile_id']}")

    if n_profiles != 71:
        raise RuntimeError(f"Attendu 71 profils, trouve {n_profiles}")
    for gov, motifs in repousse_by_gov.items():
        if Counter(motifs) != {"[1]": 2, "[1+1]": 2, "[2]": 1}:
            raise RuntimeError(f"Motifs Repousse invalides pour {gov} : {motifs}")
    if (
        trig_counts[TRIG_PARADE] != 10
        or trig_counts[TRIG_FURTIVITE] != 9
        or trig_counts[TRIG_ENTRAIDE] != 11
    ):
        raise RuntimeError("Bilan global des triggers Gardiens invalide")

    for a in ALL_394_ORIENTED_ASSISES:
        cfg = CoreConfig(n_players=a.n_players, peuples=a.peuples)
        g_list = [tid for tid in cfg.frontier_slots if SYNERGY_META[tid][0] == FAMILLE_GARDIEN]
        caps = {TRIG_PARADE: 2, TRIG_FURTIVITE: 2, TRIG_ENTRAIDE: 2}

        def _ok(idx: int, gl: list[str] = g_list, c: dict[int, int] = caps) -> bool:
            if idx == len(gl):
                return True
            for tr in LOCKED_GARDIEN_TRIGGERS[gl[idx]]:
                if c[tr] > 0:
                    c[tr] -= 1
                    if _ok(idx + 1, gl, c):
                        return True
                    c[tr] += 1
            return False

        if not _ok(0):
            raise RuntimeError(f"Collision Gardiens sur assise {a.key}")

    bundle_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    bundle_bytes = bundle_path.read_bytes()
    if bundle_bytes.startswith(b"\xef\xbb\xbf") or b"\r" in bundle_bytes:
        raise RuntimeError("BOM ou CRLF interdit dans docs/data/studio_bundle_v9.js")
    if bundle_bytes.decode("utf-8") != build_studio_bundle_js(ROOT):
        raise RuntimeError(
            "docs/data/studio_bundle_v9.js desynchronise : relancez scripts/build_studio_v9.py"
        )
    cand_data = load_candidates_v9()
    expected_keys = {
        str(pr["effect_key"])
        for tile in cand_data["tiles"]
        for pr in tile["profiles"]
    }
    reg_keys = set(list_registered_effect_kinds())
    missing_keys = sorted(expected_keys - reg_keys)
    if missing_keys or len(expected_keys) != 71:
        raise RuntimeError(
            f"Enregistrement des 71 profils incomplet : total={len(expected_keys)}, manquants={missing_keys}"
        )
    vm_script = ROOT / "scripts/run_scanner_3b_vm.sh"
    if not vm_script.is_file() or not os.access(vm_script, os.X_OK):
        raise RuntimeError("scripts/run_scanner_3b_vm.sh absent ou non executable (+x)")
    for rel in (
        "docs/index.html",
        "docs/studio_v9.css",
        "docs/studio_v9.js",
        "docs/sources_v9/fichier_pont_temps_3a_studio.md",
        "docs/sources_v9/fichier_pont_temps_3b_moteur_scanner.md",
        "scripts/run_scanner_3b_vm.sh",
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
        "[3/7] Catalogue SSOT (30 tuiles / 71 profils / 85 paires) & Bundle Studio V9 : OK"
    )


def run_tool(label: str, cmd: list[str]) -> None:
    print(f"{label} -> {' '.join(cmd)}", flush=True)
    env = dict(os.environ)
    py_dir = str(Path(sys.executable).resolve().parent)
    env["PATH"] = py_dir + os.pathsep + env.get("PATH", "")
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def _run_candidate_fuzzer(n_candidate_games: int) -> None:
    if n_candidate_games <= 0:
        return
    from bots import AttentiveCoreAgent
    from engine import (
        ALL_394_ORIENTED_ASSISES,
        CoreAgent,
        CoreConfig,
        CoreState,
        RandomCoreAgent,
        build_candidate_catalog,
        load_candidates_v9,
        play_game,
    )

    by_tile = {
        str(t["tile_id"]): [str(p["profile_id"]) for p in t["profiles"]]
        for t in load_candidates_v9()["tiles"]
    }
    diffs = ("DECOUVERTE", "NORMAL", "TENDU", "EXPERT")
    rng = random.Random(20261216)
    for idx in range(n_candidate_games):
        a = ALL_394_ORIENTED_ASSISES[
            (idx * 53 + 11) % len(ALL_394_ORIENTED_ASSISES)
        ]
        diff = diffs[idx % len(diffs)]
        overrides = {
            tid: pids[rng.randrange(len(pids))] for tid, pids in by_tile.items()
        }
        cat = build_candidate_catalog(overrides)
        cfg = CoreConfig(
            n_players=a.n_players,
            peuples=a.peuples,
            exp_seed=20261216,
            rep_id=5000 + idx,
            difficulty=diff,
            etalon=True,
            continue_after_early_victory=(idx % 3 == 0),
            custom_catalog=cat,
        )
        st = CoreState(cfg)
        ag: CoreAgent = (
            RandomCoreAgent() if (idx % 2 == 0) else AttentiveCoreAgent()
        )
        go = play_game(st, ag, check_invariants=True)
        assert 1 <= go.tour_fin <= 7 and 0.0 <= go.ratio_arbres <= 1.0


def run_fuzzer(n_games: int = 500, n_candidate_games: int = 220) -> None:
    from bots import AttentiveCoreAgent
    from engine import (
        ALL_394_ORIENTED_ASSISES,
        DIFFICULTY_SPECS,
        CoreAgent,
        CoreConfig,
        CoreState,
        RandomCoreAgent,
        build_catalog,
        play_game,
    )

    diffs = tuple(DIFFICULTY_SPECS.keys())
    dual_blanc = build_catalog("BLANC", dual_gardiens=True)
    dual_etalon = build_catalog("ETALON", dual_gardiens=True)
    for idx in range(n_games):
        a = ALL_394_ORIENTED_ASSISES[idx % len(ALL_394_ORIENTED_ASSISES)]
        etal = (idx % 2) == 1
        use_dual = (idx % 3) == 0
        cat = (dual_etalon if etal else dual_blanc) if use_dual else None
        cfg = CoreConfig(
            n_players=a.n_players,
            peuples=a.peuples,
            exp_seed=20261215,
            rep_id=idx,
            difficulty=diffs[idx % 4],
            etalon=etal,
            custom_catalog=cat,
        )
        st = CoreState(cfg)
        ag: CoreAgent = RandomCoreAgent() if (idx % 4 != 0) else AttentiveCoreAgent()
        go = play_game(st, ag, check_invariants=True)
        assert 1 <= go.tour_fin <= 7 and 0.0 <= go.ratio_arbres <= 1.0
    _run_candidate_fuzzer(n_candidate_games)
    print(
        f"[7/7] Fuzzer d'invariants ({n_games + n_candidate_games} parties : {n_games} socle + {n_candidate_games} multi-profils V9, 4 difficultes) : OK"
    )


def main() -> int:
    verify_zero_paid_llm_api()
    verify_sealed_etape4_docs()
    verify_studio_catalog_and_bundle()
    run_tool("[4/7] ruff", [sys.executable, "-m", "ruff", "check", "."])
    run_tool("[5/7] pyright", [sys.executable, "-m", "pyright"])
    run_tool("[6/7] pytest", [sys.executable, "-m", "pytest", "-q"])
    run_fuzzer(500, 220)
    print("verify_lot.py : 7/7 PORTES 100% VERT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
