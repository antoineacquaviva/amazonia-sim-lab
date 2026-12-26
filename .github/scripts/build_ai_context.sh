#!/usr/bin/env bash
# Génère le contexte IA du dépôt en 4 fichiers Repomix, chacun < 1,2 Mo
# et < 300 000 tokens, pour tenir dans la fenêtre de contexte de tout agent ou modèle IA,
# plus un 5e fichier : le sommaire du registre des mesures (branche `registre`), pour une IA
# qui ne peut pas lancer `scripts/labo.py consulter`.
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
  "repo-context.txt|Guide IA, historique post-v9.0, Cœur v1.0-rc5, sources normatives, contrat SSOT et verify_lot|AGENTS.md,CLAUDE.md,GEMINI.md,README.md,USAGE.md,STATUS.md,docs/HISTORIQUE_DEPUIS_V9_0.md,docs/REGLES_RC5_MOTEUR.md,docs/REFERENCE_RC5.md,docs/METHODE_LABO.md,docs/BANC_COMMUN.md,docs/PLAN_LABO_MESURE.md,docs/RAPPORT_FUSION_RC5.md,docs/sources_v9/**,contracts/**,engine/**,verify_lot.py,pyproject.toml"
  "repo-context-2-bots-tests.txt|Bots coopératifs étanches et suite de tests|bots/**,tests/**"
  "repo-context-3-campaigns-core.txt|Utilitaires statistiques et campagnes actives S3-S4-S5|campaigns/**"
  "repo-context-4-runner-scripts-rest.txt|Scripts de campagne VM et fichiers restants|"
  "repo-context-5-registre.txt|Registre des mesures : tous les résultats du simulateur, avec leur état|@registre"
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

  if [[ "${INCLUDES}" == "@registre" ]]; then
    # Pas du code : le sommaire du registre, état recalculé sur ce commit. Rien n'est poussé.
    echo "== Partie ${INDEX}/${TOTAL} : ${NAME}"
    if ! python3 scripts/registre.py sommaire --vers "${TARGET}.raw"; then
      echo "Registre des mesures indisponible au moment de cet instantané." > "${TARGET}.raw"
    fi
    INCLUDES=""
  else
  ARGS=(-o "${TARGET}.raw")
  # Les parties précédentes sont exclues : chaque fichier n'apparaît qu'une fois.
  if [[ -n "${PREVIOUS_INCLUDES}" ]]; then ARGS+=(--ignore "${PREVIOUS_INCLUDES}"); fi
  if [[ -n "${INCLUDES}" ]]; then ARGS+=(--include "${INCLUDES}"); fi
  echo "== Partie ${INDEX}/${TOTAL} : ${NAME}"
  npx -y repomix "${ARGS[@]}" > "${TARGET}.log" 2>&1 || { cat "${TARGET}.log"; exit 1; }
  grep -E "Total (Files|Tokens|Chars)|Suspicious" "${TARGET}.log" || true
  rm -f "${TARGET}.log"
  if [[ -n "${INCLUDES}" ]]; then PREVIOUS_INCLUDES="${PREVIOUS_INCLUDES:+${PREVIOUS_INCLUDES},}${INCLUDES}"; fi
  fi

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
