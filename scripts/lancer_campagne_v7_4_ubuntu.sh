#!/usr/bin/env bash
# Lanceur local multi-cœurs PyPy 3.11 sur Ubuntu Linux pour la campagne complète v7.4
# (Marche des Rêves vers le rang 1, Sommeil Intégral vs Unifié, ASAP vs MAX_TREES,
#  pilotage Essaim/G13 optimisé & continuation sans biais au Tour 8 sur les 197 assises, 0 € Cloud, 0 € API LLM).
#
# Usage :
#   ./scripts/lancer_campagne_v7_4_ubuntu.sh                 # Tous les cœurs CPU détectés ($(nproc))
#   ./scripts/lancer_campagne_v7_4_ubuntu.sh 8               # Forcer 8 workers PyPy
#   ./scripts/lancer_campagne_v7_4_ubuntu.sh --quote-only    # Devis 5 lignes uniquement

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MANIFEST="${REPO_ROOT}/campaigns/manifests/campagne_v7_4_double_horizon.json"

cd "${REPO_ROOT}"

if [[ "${1:-}" == "--quote-only" || "${1:-}" == "--dry-run" ]]; then
  uv run python run_campaign.py "${MANIFEST}" --backend local --workers "$(nproc)" --quote-only
  exit 0
fi

WORKERS="${1:-$(nproc)}"

echo "=== Synchronisation Git & Devis pré-tir v7.4 ==="
git pull --ff-only origin main
uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --quote-only

echo ""
echo "=== Démarrage local PyPy 3.11 sur ${WORKERS} workers ==="
uv run python run_campaign.py "${MANIFEST}" \
  --backend local \
  --local-pypy \
  --tasks 1 \
  --workers "${WORKERS}"
