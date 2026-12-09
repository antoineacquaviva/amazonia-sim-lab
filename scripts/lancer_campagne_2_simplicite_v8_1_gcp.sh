#!/usr/bin/env bash
# Lanceur Campagne #2 — Audit Simplicité & Légèreté V8.1 (VM Google Cloud / Cloud Batch optionnel)
#
# Usage :
#   ./scripts/lancer_campagne_2_simplicite_v8_1_gcp.sh                    # Tous les cœurs CPU de la VM GCP
#   ./scripts/lancer_campagne_2_simplicite_v8_1_gcp.sh 16                 # Forcer 16 workers PyPy
#   ./scripts/lancer_campagne_2_simplicite_v8_1_gcp.sh --cloud-batch      # Déléguer à GCP Cloud Batch
#   ./scripts/lancer_campagne_2_simplicite_v8_1_gcp.sh --quote-only       # Devis 5 lignes uniquement
#   ./scripts/lancer_campagne_2_simplicite_v8_1_gcp.sh --resume <RUN_ID>  # Reprendre un run interrompu

set -euo pipefail

export PATH="${HOME}/.local/bin:${PATH}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MANIFEST="${REPO_ROOT}/campaigns/manifests/campagne_v8_1_audit_simplicite_legerete.json"

cd "${REPO_ROOT}"

QUOTE_ONLY=0
USE_BATCH=0
RESUME_ID=""
WORKERS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --quote-only|--dry-run)
      QUOTE_ONLY=1
      shift
      ;;
    --cloud-batch)
      USE_BATCH=1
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
  if [[ "${USE_BATCH}" -eq 1 ]]; then
    uv run python run_campaign.py "${MANIFEST}" --backend batch --quote-only
  else
    uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --tasks 4 --quote-only
  fi
  exit 0
fi

echo "=== Synchronisation Git & Devis Campagne #2 (Audit Simplicité & Légèreté V8.1) ==="
git pull --rebase --autostash origin main

EXTRA_ARGS=()
if [[ -n "${RESUME_ID}" ]]; then
  EXTRA_ARGS+=(--resume-run-id "${RESUME_ID}")
fi

if [[ "${USE_BATCH}" -eq 1 ]]; then
  uv run python run_campaign.py "${MANIFEST}" --backend batch --quote-only
  echo ""
  echo "=== Démarrage sur GCP Cloud Batch ==="
  uv run python run_campaign.py "${MANIFEST}" --backend batch "${EXTRA_ARGS[@]}"
else
  if ! command -v pypy3 >/dev/null 2>&1 && ! command -v pypy3.11 >/dev/null 2>&1; then
    echo "=== Installation de PyPy 3.11 via uv ==="
    uv python install pypy@3.11
  fi
  uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --tasks 4 --quote-only
  echo ""
  echo "=== Démarrage local PyPy 3.11 sur ${WORKERS} workers ==="
  uv run python run_campaign.py "${MANIFEST}" \
    --backend local \
    --local-pypy \
    --tasks 4 \
    --workers "${WORKERS}" \
    "${EXTRA_ARGS[@]}"
fi

echo ""
echo "=== Dossier IA prêt (Campagne #2) ==="
echo "- exports_ia/DOSSIER_IA_campagne_v8_1_audit_simplicite_legerete.md"
echo "- exports_ia/DONNEES_COMPLETES_campagne_v8_1_audit_simplicite_legerete.json"
