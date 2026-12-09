#!/usr/bin/env bash
# Lanceur Campagne #1 — Suite d'Évaluation Globale Multicritère V8.1-Blanc (AWS c6g.8xlarge 32 vCPUs)
#
# Usage :
#   ./scripts/lancer_campagne_1_globale_v8_1_aws.sh                    # Tous les cœurs CPU ($(nproc))
#   ./scripts/lancer_campagne_1_globale_v8_1_aws.sh 32                 # Forcer 32 workers PyPy
#   ./scripts/lancer_campagne_1_globale_v8_1_aws.sh --quote-only       # Devis 5 lignes uniquement
#   ./scripts/lancer_campagne_1_globale_v8_1_aws.sh --resume <RUN_ID>  # Reprendre une suite interrompue

set -euo pipefail

export PATH="${HOME}/.local/bin:${PATH}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MANIFEST="${REPO_ROOT}/campaigns/manifests/suite_v8_1_evaluation_globale_multicritere.json"

cd "${REPO_ROOT}"

QUOTE_ONLY=0
RESUME_ID=""
WORKERS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --quote-only|--dry-run)
      QUOTE_ONLY=1
      shift
      ;;
    --resume|--resume-run-id)
      RESUME_ID="${2:-}"
      shift 2
      ;;
    *)
      if [[ "$1" =~ ^[0-9]+$ ]]; then
        WORKERS="$1"
      fi
      shift
      ;;
  esac
done

WORKERS="${WORKERS:-$(nproc)}"

if [[ "${QUOTE_ONLY}" -eq 1 ]]; then
  uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --tasks 4 --quote-only
  exit 0
fi

if ! command -v pypy3 >/dev/null 2>&1 && ! command -v pypy3.11 >/dev/null 2>&1; then
  echo "=== Installation de PyPy 3.11 via uv ==="
  uv python install pypy@3.11
fi

echo "=== Synchronisation Git & Devis Campagne #1 (AWS ${WORKERS} workers PyPy 3.11) ==="
git pull --rebase --autostash origin main
uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --tasks 4 --quote-only

EXTRA_ARGS=()
if [[ -n "${RESUME_ID}" ]]; then
  EXTRA_ARGS+=(--resume-run-id "${RESUME_ID}")
fi

echo ""
echo "=== Démarrage Suite Multicritère V8.1 sur ${WORKERS} workers PyPy 3.11 ==="
uv run python run_campaign.py "${MANIFEST}" \
  --backend local \
  --local-pypy \
  --tasks 4 \
  --workers "${WORKERS}" \
  "${EXTRA_ARGS[@]}"

echo ""
echo "=== Dossier IA prêt (Campagne #1) ==="
echo "- exports_ia/DOSSIER_IA_suite_v8_1_evaluation_globale_multicritere.md"
echo "- exports_ia/DONNEES_COMPLETES_suite_v8_1_evaluation_globale_multicritere.json"
