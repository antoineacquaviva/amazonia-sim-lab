#!/usr/bin/env bash
# Lanceur local multi-cœurs PyPy 3.11 sur Ubuntu Linux pour la campagne intégrale V8.1 Cœur Blanc
# (V8-C6-Blanc : 30 tuiles neutres sans texte recto, 394 assises orientées = 197 paires chirales 3J-6J,
#  Double Horizon T8, postures B2 / B_COURSE / B_PREPA, échelle B0..B3, 3 sondes §5 & Pré-Chantier Tuiles,
#  0 € Cloud, 0 € API LLM).
#
# Usage :
#   ./scripts/lancer_campagne_v8_1_blanc_ubuntu.sh                 # Tous les cœurs CPU détectés ($(nproc))
#   ./scripts/lancer_campagne_v8_1_blanc_ubuntu.sh 2               # Forcer 2 workers PyPy
#   ./scripts/lancer_campagne_v8_1_blanc_ubuntu.sh --quote-only    # Devis 5 lignes uniquement

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MANIFEST="${REPO_ROOT}/campaigns/manifests/campagne_v8_1_coeur_blanc.json"

cd "${REPO_ROOT}"

if [[ "${1:-}" == "--quote-only" || "${1:-}" == "--dry-run" ]]; then
  uv run python run_campaign.py "${MANIFEST}" --backend local --workers "$(nproc)" --quote-only
  exit 0
fi

WORKERS="${1:-$(nproc)}"

echo "=== Synchronisation Git & Devis pré-tir V8.1 Cœur Blanc (394 assises orientées) ==="
git pull --ff-only origin main
uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --quote-only

echo ""
echo "=== Démarrage local PyPy 3.11 sur ${WORKERS} workers ==="
uv run python run_campaign.py "${MANIFEST}" \
  --backend local \
  --local-pypy \
  --tasks 6 \
  --workers "${WORKERS}"
