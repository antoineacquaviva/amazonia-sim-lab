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
echo "Amazonia : Dernier Rempart — Verification Catalogue Scelle V9 (PyPy 3.11)"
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

"${RUNNER[@]}" -m campaigns.verif_catalogue_scelle --workers "$WORKERS" "$@"

echo "======================================================================"
echo "Verification du Catalogue Scelle V9 terminee avec succes."
echo "Livrables :"
if [ "$IS_FAST" -eq 1 ]; then
  echo "  - .tmp_runs/verif_scelle_fast/digest_verif_catalogue_scelle.json"
  echo "  - .tmp_runs/verif_scelle_fast/rapport_verif_catalogue_scelle.md"
  echo "  - .tmp_runs/verif_scelle_fast/verif_catalogue_scelle_summary.json"
else
  echo "  - data/digests_executifs/digest_verif_catalogue_scelle.json"
  echo "  - data/rapports/rapport_verif_catalogue_scelle.md"
  echo "  - data/studio_metrics_v9.json"
  echo "  - docs/data/studio_bundle_v9.js"
  echo ""
  echo "Commandes Git pretes a copier :"
  echo "  git add data/digests_executifs/digest_verif_catalogue_scelle.json \\"
  echo "          data/rapports/rapport_verif_catalogue_scelle.md \\"
  echo "          data/studio_metrics_v9.json docs/data/studio_bundle_v9.js"
  echo "  git commit -m \"Verif Catalogue Scelle V9 : tir complet PyPy 3.11 (4 volets & horlogerie T5)\""
  echo "  git push origin main"
fi
echo "======================================================================"
