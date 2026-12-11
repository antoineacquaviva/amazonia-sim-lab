#!/usr/bin/env bash
# Génère le contexte IA du dépôt en plusieurs fichiers Repomix, chacun < 1,2 Mo
# et < 300 000 tokens, pour que Gemini puisse les lire en entier.
#
# - Le périmètre global (exclusions données/sorties) vient de repomix.config.json.
# - Chaque partie restreint ce périmètre avec --include.
# - La dernière partie (« reste ») prend tout ce qui ne correspond à aucune partie
#   précédente : un nouveau fichier de code ou de configuration est donc toujours
#   inclus quelque part, sans maintenance.
# - Chaque fichier commence par un en-tête de traçabilité (dépôt, branche, SHA,
#   horodatage UTC) suivi de l'index de toutes les parties.
#
# Usage : .github/scripts/build_ai_context.sh [dossier_sortie]
# Écrit repo-context*.txt et la liste des fichiers produits dans ai-context-files.txt.
set -euo pipefail

OUT_DIR="${1:-.}"
mkdir -p "${OUT_DIR}"

REPO="${GITHUB_REPOSITORY:-$(git config --get remote.origin.url | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##')}"
BRANCH="${GITHUB_REF_NAME:-$(git rev-parse --abbrev-ref HEAD)}"
SHA="${GITHUB_SHA:-$(git rev-parse HEAD)}"
TIMESTAMP_UTC="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
BASE_URL="https://github.com/${REPO}/releases/download/ai-context"

# nom_de_fichier|description|motifs --include (séparés par des virgules)
PARTS=(
  "repo-context.txt|Cœur V9 : moteur déterministe, règles et contrats V9, porte de validation|engine/**,docs/sources_v9/**,contracts/*v9_0*,contracts/core_state_api.md,contracts/*.sha256,verify_lot.py,README.md,GEMINI.md,USAGE.md,pyproject.toml,docs/PROJECT_CHARTER_V1.md,docs/AMAZONIA_STUDIO_CONTEXT.md"
  "repo-context-2-bots-tests.txt|Bots et suite de tests|bots/**,tests/**"
  "repo-context-3-campaigns-core.txt|Campagnes (cœur) et manifestes|campaigns/paravent_coordination.py,campaigns/worker_main.py,campaigns/referentiel_v80.py,campaigns/reporting.py,campaigns/strategic_agency.py,campaigns/designs.py,campaigns/manifests/**"
  "repo-context-4-campaigns-runner.txt|Campagnes (modules complémentaires) et lanceur run_campaign.py|campaigns/**,run_campaign.py"
  "repo-context-5-scripts.txt|Scripts de compilation SSOT/Studio et orchestration Cloud|scripts/**,scripts_cloud/**"
  "repo-context-6-contracts-tiles-archives.txt|Contrats archivés : référentiels de tuiles v6.2 à v7.0 (encore lus par verify_lot, build_studio_artifacts, bots et tests)|contracts/tiles_canon_v6_*.json,contracts/tiles_canon_v7_*.json"
  "repo-context-7-contracts-archives.txt|Contrats archivés : tuiles v8.0-v8.1, règles, invariants et schémas v6.2 à v8.1|contracts/**"
  "repo-context-8-studio.txt|Amazonia Doc Studio : interface statique, livret|docs/*.html,docs/*.js,docs/*.css,docs/data/**,docs/scripts/**"
  "repo-context-9-docs-rest.txt|Bundle de spécification data/, documentation historique, journal STATUS.md, règles agents et fichiers restants|"
)

NAMES=()
for part in "${PARTS[@]}"; do NAMES+=("${part%%|*}"); done
TOTAL="${#PARTS[@]}"

: > "${OUT_DIR}/ai-context-files.txt"
PREVIOUS_INCLUDES=""
INDEX=0
for part in "${PARTS[@]}"; do
  INDEX=$((INDEX + 1))
  NAME="${part%%|*}"
  REST="${part#*|}"
  LABEL="${REST%%|*}"
  INCLUDES="${REST#*|}"
  TARGET="${OUT_DIR}/${NAME}"

  ARGS=(-o "${TARGET}.raw")
  # Les parties précédentes sont exclues : chaque fichier n'apparaît qu'une fois.
  if [[ -n "${PREVIOUS_INCLUDES}" ]]; then ARGS+=(--ignore "${PREVIOUS_INCLUDES}"); fi
  if [[ -n "${INCLUDES}" ]]; then ARGS+=(--include "${INCLUDES}"); fi
  echo "== Partie ${INDEX}/${TOTAL} : ${NAME}"
  npx -y repomix "${ARGS[@]}" > "${TARGET}.log" 2>&1 || { cat "${TARGET}.log"; exit 1; }
  grep -E "Total (Files|Tokens|Chars)|Suspicious" "${TARGET}.log" || true
  rm -f "${TARGET}.log"
  if [[ -n "${INCLUDES}" ]]; then PREVIOUS_INCLUDES="${PREVIOUS_INCLUDES:+${PREVIOUS_INCLUDES},}${INCLUDES}"; fi

  {
    echo "<!--"
    echo "AI Context Snapshot — Traceability Header"
    echo "Repository : ${REPO}"
    echo "Branch     : ${BRANCH}"
    echo "Commit SHA : ${SHA}"
    echo "Generated  : ${TIMESTAMP_UTC}"
    echo "Part       : ${INDEX}/${TOTAL} — ${LABEL}"
    echo ""
    echo "Toutes les parties de ce snapshot (même commit) :"
    for i in "${!PARTS[@]}"; do
      p="${PARTS[$i]#*|}"
      echo "  $((i + 1))/${TOTAL} ${BASE_URL}/${NAMES[$i]} — ${p%%|*}"
    done
    echo "-->"
    echo ""
    cat "${TARGET}.raw"
  } > "${TARGET}"
  rm -f "${TARGET}.raw"
  echo "${NAME}" >> "${OUT_DIR}/ai-context-files.txt"
done
