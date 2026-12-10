#!/usr/bin/env bash
# Lanceur local multi-cœurs PyPy 3.11 sur Ubuntu Linux pour les campagnes V9.0 Cœur Blanc
# (V9.0-Blanc : 30 tuiles neutres sans texte recto, 7 tours sur 6 colonnes évolutives,
#  394 assises orientées = 197 paires chirales 3J-6J, Double Horizon T7, postures B2 / B_COURSE / B_PREPA,
#  échelle B0..B3, 6 sondes CRN V9_S1..V9_S6, matrice 3 déclencheurs Pré-Chantier Tuiles, 0 € Cloud, 0 € API LLM).
#
# Usage :
#   ./scripts/lancer_campagne_v9_0_blanc_ubuntu.sh                 # Campagne maîtresse sur $(nproc) workers PyPy
#   ./scripts/lancer_campagne_v9_0_blanc_ubuntu.sh 2               # Forcer 2 workers PyPy
#   ./scripts/lancer_campagne_v9_0_blanc_ubuntu.sh --all-suite     # Enchaîner Référentiel + Coordination + Agentivité
#   ./scripts/lancer_campagne_v9_0_blanc_ubuntu.sh --quote-only    # Devis 5 lignes uniquement

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MANIFEST_MAIN="${REPO_ROOT}/campaigns/manifests/campagne_v9_0_coeur_blanc.json"
MANIFEST_COORD="${REPO_ROOT}/campaigns/manifests/etude_coordination_paravent_v9_0_blanc.json"
MANIFEST_AGENCY="${REPO_ROOT}/campaigns/manifests/audit_agentivite_v9_0_blanc.json"

cd "${REPO_ROOT}"

ALL_SUITE=0
WORKERS=""
for arg in "$@"; do
  case "${arg}" in
    --quote-only|--dry-run)
      for mf in "${MANIFEST_MAIN}" "${MANIFEST_COORD}" "${MANIFEST_AGENCY}"; do
        uv run python run_campaign.py "${mf}" --backend local --workers "$(nproc)" --quote-only
      done
      exit 0
      ;;
    --all-suite)
      ALL_SUITE=1
      ;;
    *)
      WORKERS="${arg}"
      ;;
  esac
done

WORKERS="${WORKERS:-$(nproc)}"

echo "=== Synchronisation Git & Devis pré-tir V9.0 Cœur Blanc (394 assises orientées) ==="
git pull --ff-only origin main
uv run python run_campaign.py "${MANIFEST_MAIN}" --backend local --workers "${WORKERS}" --quote-only

echo ""
echo "=== Démarrage local PyPy 3.11 sur ${WORKERS} workers : campagne_v9_0_coeur_blanc ==="
uv run python run_campaign.py "${MANIFEST_MAIN}" \
  --backend local \
  --local-pypy \
  --tasks 1 \
  --workers "${WORKERS}"

if [[ "${ALL_SUITE}" -eq 1 ]]; then
  echo ""
  echo "=== Démarrage local PyPy 3.11 : etude_coordination_paravent_v9_0_blanc ==="
  uv run python run_campaign.py "${MANIFEST_COORD}" \
    --backend local \
    --local-pypy \
    --tasks 1 \
    --workers "${WORKERS}"

  echo ""
  echo "=== Démarrage local PyPy 3.11 : audit_agentivite_v9_0_blanc ==="
  uv run python run_campaign.py "${MANIFEST_AGENCY}" \
    --backend local \
    --local-pypy \
    --tasks 1 \
    --workers "${WORKERS}"
fi
