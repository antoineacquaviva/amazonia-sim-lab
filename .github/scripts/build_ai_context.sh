#!/usr/bin/env bash
# Génère le contexte IA du dépôt en UN seul fichier, à joindre tel quel à une conversation
# avec une IA qui lit des fichiers mais ne lance aucune commande (Gemini, par exemple).
#
# Il contient ce qui sert à raisonner sur le jeu et à relire des mesures :
#   1. les guides, les règles et tous les documents (dont le livret scellé) ;
#   2. le catalogue des 30 tuiles et les équivalences d'outil déclarées ;
#   3. le registre des mesures : tous les résultats du simulateur, avec leur état.
#
# Il ne contient pas le code (moteur, bots, instruments, tests, scripts) : une IA qui peut
# lancer des commandes récupère le dépôt lui-même. Ce que joue le moteur est décrit dans
# docs/REGLES_RC5_MOTEUR.md, qui fait partie du fichier.
#
# - Les exclusions de données et de sorties viennent de repomix.config.json.
# - Le registre vient de la branche `registre`, état recalculé sur ce commit ; rien n'y est poussé.
#
# Usage : .github/scripts/build_ai_context.sh [dossier_sortie]
# Écrit repo-context.txt et la liste des fichiers produits dans ai-context-files.txt.
set -euo pipefail

OUT_DIR="${1:-.}"
mkdir -p "${OUT_DIR}"

REPO="${GITHUB_REPOSITORY:-$(git config --get remote.origin.url | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##')}"
BRANCH="${GITHUB_REF_NAME:-$(git rev-parse --abbrev-ref HEAD)}"
SHA="${GITHUB_SHA:-$(git rev-parse HEAD)}"
TIMESTAMP_UTC="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

NAME="repo-context.txt"
TARGET="${OUT_DIR}/${NAME}"
INCLUDES="AGENTS.md,README.md,USAGE.md,STATUS.md,docs/**,contracts/**"

echo "== Documents et catalogue"
npx -y repomix -o "${TARGET}.docs" --include "${INCLUDES}" > "${TARGET}.log" 2>&1 || { cat "${TARGET}.log"; exit 1; }
grep -E "Total (Files|Tokens|Chars)|Suspicious" "${TARGET}.log" || true
rm -f "${TARGET}.log"

echo "== Registre des mesures"
if ! python3 scripts/registre.py sommaire --vers "${TARGET}.registre"; then
  echo "Registre des mesures indisponible au moment de cet instantané." > "${TARGET}.registre"
fi

{
  echo "<!--"
  echo "AI Context Snapshot — Traceability Header"
  echo "Repository : ${REPO}"
  echo "Branch     : ${BRANCH}"
  echo "Commit SHA : ${SHA}"
  echo "Generated  : ${TIMESTAMP_UTC}"
  echo ""
  echo "Fichier unique, en deux parties :"
  echo "  PARTIE 1 — Documents du dépôt (guides, règles, livret scellé) et catalogue des 30 tuiles."
  echo "  PARTIE 2 — Registre des mesures : les résultats du simulateur, avec leur état."
  echo "Le code (moteur, bots, instruments, tests) n'est pas inclus : il est dans le dépôt."
  echo ""
  echo "Pour s'y retrouver :"
  echo "  - AGENTS.md et STATUS.md disent où en est le projet."
  echo "  - Le jeu tel qu'il se joue aujourd'hui est décrit dans docs/REGLES_RC5_MOTEUR.md. Le livret scellé"
  echo "    (docs/sources_v9/) est plus ancien : là où les deux diffèrent, c'est la fiche du moteur qui dit vrai."
  echo "  - docs/GUIDE_METHODOLOGIQUE.md et docs/LECTURE_DES_RESULTATS.md disent comment lire une mesure."
  echo "  - Dans le registre, seule une mesure « à jour » se cite. « Historique » : mesurée sur un jeu d'avant."
  echo "  - Ce fichier ne permet pas de lancer une mesure : pour une question sans réponse au registre, le dire."
  echo "-->"
  echo ""
  echo "# PARTIE 1 — Documents et catalogue"
  echo ""
  cat "${TARGET}.docs"
  echo ""
  echo "# PARTIE 2 — Registre des mesures"
  echo ""
  cat "${TARGET}.registre"
} > "${TARGET}"
rm -f "${TARGET}.docs" "${TARGET}.registre"
echo "${NAME}" > "${OUT_DIR}/ai-context-files.txt"
