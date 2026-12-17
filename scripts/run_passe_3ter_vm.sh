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
DEFAULT_WORKERS=$(( CORES > 1 ? CORES - 1 : 1 ))
WORKERS="${AMAZONIA_WORKERS:-$DEFAULT_WORKERS}"

echo "======================================================================"
echo "Amazonia : Dernier Rempart — Passe 3ter complete (VM / PyPy 3.11)"
echo "Racine      : $ROOT_DIR"
echo "Interpreteur: ${RUNNER[*]}"
"${RUNNER[@]}" --version
echo "Coeurs CPU  : $CORES (workers=$WORKERS)"
echo "======================================================================"

"${RUNNER[@]}" -m campaigns.passe_3ter --workers "$WORKERS" "$@"

echo "======================================================================"
echo "Passe 3ter terminee avec succes."
echo "Livrables :"
echo "  - data/digests_executifs/digest_referentiel_coeur_scelle.json"
echo "  - data/digests_executifs/digest_passe_3ter.json"
echo "  - data/rapports/rapport_passe_3ter.md"
echo "  - data/studio_metrics_v9.json"
echo "  - docs/data/studio_bundle_v9.js"
echo "======================================================================"
