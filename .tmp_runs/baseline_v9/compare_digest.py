"""Comparateur récursif de deux digests JSON (garde-fou G3 de la mission nettoyage v9).

Usage :
    uv run python .tmp_runs/baseline_v9/compare_digest.py REFERENCE.json CANDIDAT.json [--renames TABLE.json]

- Liste les chemins de clés ajoutés, supprimés ou de valeur différente.
- `--renames` : fichier JSON `{"ancien.chemin": "nouveau.chemin", ...}` ; un chemin de la
  référence (ou un de ses préfixes) est réécrit avant comparaison.
- Ignore les champs volatils (durées, débits, run_id, horodatage, archive Parquet).
- Code de sortie 0 seulement s'il n'y a aucune différence (1 sinon, 2 en cas d'erreur d'usage).

Stdlib pure (compatible Windows / Ubuntu).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

IGNORED_PATHS: frozenset[str] = frozenset(
    {
        "execution.job_wall_sec",
        "execution.max_worker_compute_sec",
        "execution.sum_worker_games_per_sec",
        "execution.effective_cluster_games_per_sec",
        "execution.run_id",
        "generated_at_utc",
        "totals.parquet_archive",
    }
)

_MISSING = object()


def _join(prefix: str, key: str) -> str:
    return f"{prefix}.{key}" if prefix else key


def flatten(node: Any, prefix: str = "") -> dict[str, Any]:
    """Aplatit un document JSON en {chemin: valeur feuille}. Listes indexées `[i]`."""
    out: dict[str, Any] = {}
    if isinstance(node, dict):
        if not node and prefix:
            out[prefix] = {}
        for key, value in node.items():
            out.update(flatten(value, _join(prefix, str(key))))
    elif isinstance(node, list):
        if not node and prefix:
            out[prefix] = []
        for idx, value in enumerate(node):
            out.update(flatten(value, f"{prefix}[{idx}]"))
    else:
        out[prefix] = node
    return out


def _is_ignored(path: str) -> bool:
    for ignored in IGNORED_PATHS:
        if path == ignored or path.startswith(ignored + ".") or path.startswith(ignored + "["):
            return True
    return False


def apply_renames(flat: dict[str, Any], renames: dict[str, str]) -> dict[str, Any]:
    """Réécrit les chemins de la référence selon la table (préfixe le plus long d'abord)."""
    if not renames:
        return flat
    ordered = sorted(renames.items(), key=lambda kv: len(kv[0]), reverse=True)
    out: dict[str, Any] = {}
    for path, value in flat.items():
        new_path = path
        for old, new in ordered:
            if path == old or path.startswith(old + ".") or path.startswith(old + "["):
                new_path = new + path[len(old):]
                break
        out[new_path] = value
    return out


def _same(a: Any, b: Any) -> bool:
    # Distingue bool / int (True != 1 pour un digest) et compare le reste strictement.
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


def compare(reference: Any, candidate: Any, renames: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    ref = {k: v for k, v in apply_renames(flatten(reference), renames).items() if not _is_ignored(k)}
    cand = {k: v for k, v in flatten(candidate).items() if not _is_ignored(k)}
    added = sorted(k for k in cand if k not in ref)
    removed = sorted(k for k in ref if k not in cand)
    changed = sorted(k for k in ref if k in cand and not _same(ref[k], cand[k]))
    return added, removed, changed


def _short(value: Any, limit: int = 120) -> str:
    txt = json.dumps(value, ensure_ascii=False)
    return txt if len(txt) <= limit else txt[: limit - 3] + "..."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare récursivement deux digests JSON.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--renames", type=Path, default=None, help="Table JSON ancien chemin -> nouveau chemin.")
    args = parser.parse_args(argv)

    try:
        reference = json.loads(args.reference.read_text(encoding="utf-8"))
        candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
        renames: dict[str, str] = {}
        if args.renames is not None:
            renames = json.loads(args.renames.read_text(encoding="utf-8"))
            if not isinstance(renames, dict):
                raise ValueError("--renames doit contenir un objet JSON {ancien: nouveau}")
    except (OSError, ValueError) as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        return 2

    added, removed, changed = compare(reference, candidate, renames)
    ref_flat = apply_renames(flatten(reference), renames)
    cand_flat = flatten(candidate)
    for path in added:
        print(f"+ AJOUTÉ    {path} = {_short(cand_flat[path])}")
    for path in removed:
        print(f"- SUPPRIMÉ  {path} = {_short(ref_flat[path])}")
    for path in changed:
        print(f"~ MODIFIÉ   {path} : {_short(ref_flat[path])} -> {_short(cand_flat[path])}")

    total = len(added) + len(removed) + len(changed)
    if total == 0:
        print("IDENTIQUES (hors champs volatils ignorés).")
        return 0
    print(f"{total} différence(s) : {len(added)} ajout(s), {len(removed)} suppression(s), {len(changed)} modification(s).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
