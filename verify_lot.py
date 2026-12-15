"""Portique local de qualite d'amazonia-sim-lab (Coeur V9 scelle Etape 4)."""

from __future__ import annotations

import ast
import os
import subprocess
import sys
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
    print(f"[1/6] Garde Zero-API-LLM ({scanned} fichiers Python) : OK")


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
        "[2/6] Documents scelles Etape 4 (Livret humain & Contrat moteur, UTF-8 sans BOM) : OK"
    )


def run_tool(label: str, cmd: list[str]) -> None:
    print(f"{label} -> {' '.join(cmd)}", flush=True)
    env = dict(os.environ)
    py_dir = str(Path(sys.executable).resolve().parent)
    env["PATH"] = py_dir + os.pathsep + env.get("PATH", "")
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def run_fuzzer(n_games: int = 500) -> None:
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
    print(
        f"[6/6] Fuzzer d'invariants ({n_games} parties, 4 difficultes, simple & double declencheur) : OK"
    )


def main() -> int:
    verify_zero_paid_llm_api()
    verify_sealed_etape4_docs()
    run_tool("[3/6] ruff", [sys.executable, "-m", "ruff", "check", "."])
    run_tool("[4/6] pyright", [sys.executable, "-m", "pyright"])
    run_tool("[5/6] pytest", [sys.executable, "-m", "pytest", "-q"])
    run_fuzzer(500)
    print("verify_lot.py : 6/6 PORTES 100% VERT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
