#!/usr/bin/env bash
# Lanceur Campagne #3 — Audit Difficulté, Coupes d'Arbres & Le Patron V8.1 (Sandbox Antigravity)
#
# Usage :
#   ./scripts/lancer_campagne_3_difficulte_v8_1_sandbox.sh                    # Auto $(nproc) workers PyPy, 4 shards
#   ./scripts/lancer_campagne_3_difficulte_v8_1_sandbox.sh 2                  # Forcer 2 workers PyPy
#   ./scripts/lancer_campagne_3_difficulte_v8_1_sandbox.sh --quote-only       # Devis 5 lignes uniquement
#   ./scripts/lancer_campagne_3_difficulte_v8_1_sandbox.sh --resume <RUN_ID>  # Reprendre via checkpoints shards

set -euo pipefail

export PATH="${HOME}/.local/bin:${PATH}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MANIFEST="${REPO_ROOT}/campaigns/manifests/campagne_v8_1_audit_difficulte_coupes.json"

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

echo "=== Synchronisation Git & Devis Campagne #3 (Audit Difficulté & Coupes V8.1, Sandbox ${WORKERS} vCPUs) ==="
git pull --rebase --autostash origin main
uv run python run_campaign.py "${MANIFEST}" --backend local --workers "${WORKERS}" --tasks 4 --quote-only

EXTRA_ARGS=()
if [[ -n "${RESUME_ID}" ]]; then
  EXTRA_ARGS+=(--resume-run-id "${RESUME_ID}")
fi

echo ""
echo "=== Démarrage local PyPy 3.11 (4 shards checkpointés sur ${WORKERS} workers) ==="
uv run python run_campaign.py "${MANIFEST}" \
  --backend local \
  --local-pypy \
  --tasks 4 \
  --workers "${WORKERS}" \
  "${EXTRA_ARGS[@]}"

echo ""
echo "=== Dossier IA prêt (Campagne #3) ==="
echo "- exports_ia/DOSSIER_IA_campagne_v8_1_audit_difficulte_coupes.md"
echo "- exports_ia/DONNEES_COMPLETES_campagne_v8_1_audit_difficulte_coupes.json"
