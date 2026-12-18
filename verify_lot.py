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
            raise RuntimeError(f"Commentaire {audit_marker} residuel dans {py_file}")
        for tok in FORBIDDEN_LLM_TOKENS:
            if tok in src:
                raise RuntimeError(f"Token API LLM interdit ({tok}) dans {py_file}")
    pyproj_data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    deps = pyproj_data.get("project", {}).get("dependencies", [])
    if deps:
        raise RuntimeError(
            f"Dependances externes interdites dans pyproject.toml : {deps}"
        )
    print(
        f"[1/7] Garde Zero-API-LLM, Zero-#AUDIT & deps=[] ({scanned} fichiers Python) : OK"
    )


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
    if pair_sum != 92:
        raise RuntimeError(f"Somme paires 2x2 invalide : {pair_sum} != 92")

    trig_map = {
        "PARADE": TRIG_PARADE,
        "FURTIVITE": TRIG_FURTIVITE,
        "ENTRAIDE": TRIG_ENTRAIDE,
    }
    repousse_by_gov: dict[str, list[str]] = {p: [] for p in ORDER_FAMILIES}
    trig_counts: Counter[int] = Counter()
    n_profiles = 0
    cont_keys: set[str] = set()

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
            if bool(pr["is_continuous"]):
                cont_keys.add(f"{tid}:{pr['profile_id']}")
            if len(str(pr["mini_summary"])) > 45:
                raise RuntimeError(f"mini_summary > 45 sur {tid}:{pr['profile_id']}")
            for k_txt in ("title", "mini_summary", "rule_text"):
                val = str(pr[k_txt])
                if BANNED_LEXICON_RE.search(val) or "*" in val:
                    raise RuntimeError(f"Lexique interdit sur {tid}:{pr['profile_id']}")

    if n_profiles != 74:
        raise RuntimeError(f"Attendu 74 profils, trouve {n_profiles}")
    if len(cont_keys) != 12 or not {"M3:C", "R10:C", "M5:C"}.issubset(cont_keys):
        raise RuntimeError(
            f"Profils continus invalides ({len(cont_keys)}): {sorted(cont_keys)}"
        )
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
        g_list = [
            tid for tid in cfg.frontier_slots if SYNERGY_META[tid][0] == FAMILLE_GARDIEN
        ]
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
    if missing_keys or len(expected_keys) != 74:
        raise RuntimeError(
            f"Enregistrement des 74 profils incomplet : total={len(expected_keys)}, manquants={missing_keys}"
        )
    sealed_path = ROOT / "contracts" / "catalog_scelle_v9.json"
    sealed_bytes = sealed_path.read_bytes()
    if sealed_bytes.startswith(b"\xef\xbb\xbf") or b"\r" in sealed_bytes:
        raise RuntimeError(f"Encodage invalide (BOM ou CRLF) dans {sealed_path}")
    sealed_obj = json.loads(sealed_bytes.decode("utf-8"))
    if sealed_obj.get("schema_version") != "9.4c-scelle":
        raise RuntimeError(f"schema_version invalide dans {sealed_path}")
    sealed_tiles = sealed_obj.get("tiles")
    if not isinstance(sealed_tiles, dict) or set(sealed_tiles.keys()) != set(
        tiles_by_id.keys()
    ):
        raise RuntimeError("Attendu exactement 30 tuiles SSOT dans catalog_scelle_v9.json")
    s_twists = 0
    s_briques = 0
    s_cont = 0
    for s_tid, s_pid in sealed_tiles.items():
        pr_match = [
            p for p in tiles_by_id[s_tid]["profiles"] if p["profile_id"] == s_pid
        ]
        if len(pr_match) != 1:
            raise RuntimeError(
                f"Profil invalide dans catalog_scelle_v9.json : {s_tid}:{s_pid}"
            )
        if pr_match[0]["nature"] == "TWIST":
            s_twists += 1
        else:
            s_briques += 1
        if bool(pr_match[0]["is_continuous"]):
            s_cont += 1
    if s_twists != 14 or s_briques != 16 or s_cont != 5:
        raise RuntimeError(
            f"Bilan catalog_scelle_v9 invalide : twists={s_twists}, briques={s_briques}, continus={s_cont}"
        )

    for vm_rel in (
        "scripts/run_scanner_3b_vm.sh",
        "scripts/run_passe_3ter_vm.sh",
        "scripts/run_passe_4b_vm.sh",
        "scripts/run_verif_catalogue_vm.sh",
    ):
        vm_script = ROOT / vm_rel
        if not vm_script.is_file() or not os.access(vm_script, os.X_OK):
            raise RuntimeError(f"{vm_rel} absent ou non executable (+x)")
    for rel in (
        "docs/index.html",
        "docs/studio_v9.css",
        "docs/studio_v9.js",
        "docs/sources_v9/fichier_pont_temps_3a_studio.md",
        "docs/sources_v9/fichier_pont_temps_3b_moteur_scanner.md",
        "docs/sources_v9/fichier_pont_temps_3ter_audit_experience.md",
        "docs/sources_v9/fichier_pont_temps_4a_studio_trancher.md",
        "docs/sources_v9/fichier_pont_temps_4b_selection_catalogues.md",
        "docs/sources_v9/fichier_pont_temps_4c_verif_catalogue_scelle.md",
        "scripts/run_scanner_3b_vm.sh",
        "scripts/run_passe_3ter_vm.sh",
        "scripts/run_passe_4b_vm.sh",
        "scripts/run_verif_catalogue_vm.sh",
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
        "[3/7] Catalogue SSOT (30 tuiles / 74 profils / 92 paires / 12 continus) & Bundle Studio V9 : OK"
    )


def run_tool(label: str, cmd: list[str]) -> None:
    print(f"{label} -> {' '.join(cmd)}", flush=True)
    env = dict(os.environ)
    py_dir = str(Path(sys.executable).resolve().parent)
    env["PATH"] = py_dir + os.pathsep + env.get("PATH", "")
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def _run_candidate_fuzzer(n_candidate_games: int, n_exploratory_games: int = 300) -> None:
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

    class _ExploratoryFuzzAgent(AttentiveCoreAgent):
        def __init__(self, seed: int) -> None:
            super().__init__()
            self._frng = random.Random(seed)

        def choose_gardien_bandeau(self, obs, slot_idx, triggers):
            return triggers[self._frng.randrange(len(triggers))]

        def choose_nid_parcel(self, obs, slot_idx, cells):
            return cells[self._frng.randrange(len(cells))]

        def choose_construction_order(self, obs, pairs):
            return pairs[self._frng.randrange(len(pairs))]

        def choose_tile_effect(self, obs, tile_id, window, options):
            return options[self._frng.randrange(len(options))] if options else ("PASSER",)

        def choose_accalmie(self, obs, options):
            return options[self._frng.randrange(len(options))] if options else ("PASSER",)

    by_tile = {
        str(t["tile_id"]): [str(p["profile_id"]) for p in t["profiles"]]
        for t in load_candidates_v9()["tiles"]
    }
    diffs = ("DECOUVERTE", "NORMAL", "TENDU", "EXPERT")
    rng = random.Random(20261217)
    for idx in range(n_candidate_games):
        a = ALL_394_ORIENTED_ASSISES[rng.randrange(len(ALL_394_ORIENTED_ASSISES))]
        diff = diffs[rng.randrange(len(diffs))]
        overrides = {
            tid: pids[rng.randrange(len(pids))] for tid, pids in by_tile.items()
        }
        cat = build_candidate_catalog(overrides)
        cfg = CoreConfig(
            n_players=a.n_players,
            peuples=a.peuples,
            exp_seed=20261216,
            rep_id=5000 + rng.randrange(100_000),
            difficulty=diff,
            etalon=True,
            continue_after_early_victory=bool(rng.randrange(3) == 0),
            custom_catalog=cat,
        )
        st = CoreState(cfg)
        ag: CoreAgent = (
            RandomCoreAgent() if (rng.randrange(2) == 0) else AttentiveCoreAgent()
        )
        go = play_game(st, ag, check_invariants=True)
        assert 1 <= go.tour_fin <= 7 and 0.0 <= go.ratio_arbres <= 1.0

    for idx in range(n_exploratory_games):
        a = ALL_394_ORIENTED_ASSISES[rng.randrange(len(ALL_394_ORIENTED_ASSISES))]
        diff = diffs[rng.randrange(len(diffs))]
        overrides = {
            tid: pids[rng.randrange(len(pids))] for tid, pids in by_tile.items()
        }
        cat = build_candidate_catalog(overrides)
        cfg = CoreConfig(
            n_players=a.n_players,
            peuples=a.peuples,
            exp_seed=20261217,
            rep_id=70000 + idx,
            difficulty=diff,
            etalon=True,
            continue_after_early_victory=bool(rng.randrange(2) == 0),
            custom_catalog=cat,
        )
        st = CoreState(cfg)
        go = play_game(st, _ExploratoryFuzzAgent(90000 + idx), check_invariants=True)
        assert 1 <= go.tour_fin <= 7 and 0.0 <= go.ratio_arbres <= 1.0


def run_fuzzer(
    n_games: int = 300, n_candidate_games: int = 120, n_exploratory_games: int = 300
) -> None:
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
    rng = random.Random(20261215)
    for idx in range(n_games):
        a = ALL_394_ORIENTED_ASSISES[rng.randrange(len(ALL_394_ORIENTED_ASSISES))]
        etal = bool(rng.randrange(2))
        use_dual = rng.randrange(3) == 0
        cat = (dual_etalon if etal else dual_blanc) if use_dual else None
        cfg = CoreConfig(
            n_players=a.n_players,
            peuples=a.peuples,
            exp_seed=20261215,
            rep_id=rng.randrange(100_000),
            difficulty=diffs[rng.randrange(4)],
            etalon=etal,
            custom_catalog=cat,
        )
        st = CoreState(cfg)
        ag: CoreAgent = (
            RandomCoreAgent() if (rng.randrange(4) != 0) else AttentiveCoreAgent()
        )
        go = play_game(st, ag, check_invariants=True)
        assert 1 <= go.tour_fin <= 7 and 0.0 <= go.ratio_arbres <= 1.0
    _run_candidate_fuzzer(n_candidate_games, n_exploratory_games)
    tot = n_games + n_candidate_games + n_exploratory_games
    print(
        f"[7/7] Fuzzer d'invariants ({tot} parties : {n_games} socle + {n_candidate_games} multi-profils + {n_exploratory_games} exploratoires, 4 difficultes) : OK"
    )


def main() -> int:
    verify_zero_paid_llm_api()
    verify_sealed_etape4_docs()
    verify_studio_catalog_and_bundle()
    run_tool("[4/7] ruff", [sys.executable, "-m", "ruff", "check", "."])
    run_tool("[5/7] pyright", [sys.executable, "-m", "pyright"])
    run_tool("[6/7] pytest", [sys.executable, "-m", "pytest", "-q"])
    run_fuzzer(300, 120, 300)
    print("verify_lot.py : 7/7 PORTES 100% VERT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
