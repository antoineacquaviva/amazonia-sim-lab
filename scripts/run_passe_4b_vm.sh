#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

if command -v pypy3 >/dev/null 2>&1; then
  RUNNER=("pypy3")
elif command -v uv >/dev/null 2>&1; then
  RUNNER=("uv" "run" "python")
else
  RUNNER=("python3")
fi

CORES="$(nproc 2>/dev/null || getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)"
DEFAULT_WORKERS=$(( CORES > 0 ? CORES : 1 ))
WORKERS="${AMAZONIA_WORKERS:-$DEFAULT_WORKERS}"

echo "======================================================================"
echo "Amazonia : Dernier Rempart — Passe 4B complete (VM / PyPy 3.11)"
echo "Racine      : $ROOT_DIR"
echo "Interpreteur: ${RUNNER[*]}"
"${RUNNER[@]}" --version
echo "Coeurs CPU  : $CORES (workers=$WORKERS)"
echo "======================================================================"

IS_FAST=0
for arg in "$@"; do
  if [ "$arg" = "--fast" ]; then
    IS_FAST=1
  fi
done

"${RUNNER[@]}" -m campaigns.passe_4b --workers "$WORKERS" "$@"

echo "======================================================================"
echo "Passe 4B terminee avec succes."
echo "Livrables :"
if [ "$IS_FAST" -eq 1 ]; then
  echo "  - .tmp_runs/passe_4b_fast/digest_passe_4b.json"
  echo "  - .tmp_runs/passe_4b_fast/rapport_passe_4b.md"
  echo "  - .tmp_runs/passe_4b_fast/studio_metrics_v9.json"
else
  echo "  - data/digests_executifs/digest_passe_4b.json"
  echo "  - data/rapports/rapport_passe_4b.md"
  echo "  - data/studio_metrics_v9.json"
  echo "  - docs/data/studio_bundle_v9.js"
fi
echo "======================================================================"
