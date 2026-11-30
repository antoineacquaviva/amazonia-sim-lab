#!/usr/bin/env bash
# Prépare sur le poste Ubuntu un répertoire complet, propre et auto-portant contenant
# toutes les règles, les 30 tuiles et l'intégralité des résultats de simulation de la v7.0,
# prêt à être fourni à une IA externe (Gemini, Claude, ChatGPT, NotebookLM).
#
# Usage :
#   ./scripts/prepare_dossier_ia_v7_0.sh
#   ./scripts/prepare_dossier_ia_v7_0.sh /chemin/personnalise/dossier_ia_v7_0

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
OUT_DIR="${1:-${REPO_ROOT}/dossier_ia_v7_0}"
OUT_DIR="$(python3 -c 'import os, sys; print(os.path.abspath(sys.argv[1]))' "${OUT_DIR}")"

# Garde-fou de sécurité avant nettoyage du dossier cible
if [[ -z "${OUT_DIR}" || "${OUT_DIR}" == "/" || "${OUT_DIR}" == "${HOME}" || "${OUT_DIR}" == "${REPO_ROOT}" ]]; then
  echo "ERREUR : chemin cible refusé par sécurité (${OUT_DIR}). Choisissez un sous-dossier dédié." >&2
  exit 1
fi

echo "Préparation du dossier d'analyse IA v7.0 dans : ${OUT_DIR}"
rm -rf "${OUT_DIR}"
mkdir -p \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/04_contrats_formels_json" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0" \
  "${OUT_DIR}/03_donnees_completes_et_replays/bilans_compacts_35ko" \
  "${OUT_DIR}/03_donnees_completes_et_replays/bilans_integraux_bruts" \
  "${OUT_DIR}/03_donnees_completes_et_replays/replays_parties_remarquables"

# 1. Règles du Cœur, 30 Tuiles bi-composant, Arbitrages & Contrats SSOT v7.0
cp "${REPO_ROOT}/docs/sources_v7/regles_v7.md" \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/01_regles_coeur_et_18_invariants_v7_0.md"
cp "${REPO_ROOT}/docs/sources_v7/tuiles_v7.md" \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/02_catalogue_30_tuiles_v7_0.md"
cp "${REPO_ROOT}/docs/ARBITRAGES_CONSOLIDATION_V7_0.md" \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/03_arbitrages_consolidation_v7_0.md"

cp "${REPO_ROOT}/contracts/rules_canon_v7_0.json" \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/04_contrats_formels_json/"
cp "${REPO_ROOT}/contracts/physical_and_edge_invariants_v7_0.json" \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/04_contrats_formels_json/"
cp "${REPO_ROOT}/contracts/tiles_canon_v7_0.json" \
  "${OUT_DIR}/01_regles_et_tuiles_v7_0/04_contrats_formels_json/"

# 2. Synthèse éditoriale sans jargon, rapports chiffrés des 3 volets v7.0 & référence v6.5
cp "${REPO_ROOT}/docs/rapports/synthese_auteur_v7_0.md" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/01_synthese_editoriale_sans_jargon_v7_0.md"
cp "${REPO_ROOT}/docs/rapports/rapport_audit_equilibrage_local_v7_0.md" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/02_rapport_maitre_chiffre_v7_0.md"
cp "${REPO_ROOT}/docs/rapports/rapport_audit_equilibrage_local_v7_0__01_comparatif_reglettes_197_b0_b3.md" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/03_rapport_volet1_comparatif_3_reglettes_197_tables.md"
cp "${REPO_ROOT}/docs/rapports/rapport_audit_equilibrage_local_v7_0__02_solo_et_loo_30_tuiles.md" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/04_rapport_volet2_solo_et_retrait_30_tuiles.md"
cp "${REPO_ROOT}/docs/rapports/rapport_audit_equilibrage_local_v7_0__03_agentivite_et_palette.md" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/05_rapport_volet3_palette_choix_et_parties_jumelles.md"
cp "${REPO_ROOT}/docs/rapports/rapport_audit_equilibrage_v6_5.md" \
  "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/06_reference_comparative_rapport_v6_5.md"

# 3. Protocole, bilans JSON (compacts < 35 Ko et intégraux non tronqués), prompts Gemini & replays
cp "${REPO_ROOT}/campaigns/manifests/audit_equilibrage_local_v7_0.json" \
  "${OUT_DIR}/03_donnees_completes_et_replays/protocole_campagne_v7_0.json"

cp "${REPO_ROOT}"/docs/digests/digest_audit_equilibrage_local_v7_0*.json \
  "${OUT_DIR}/03_donnees_completes_et_replays/bilans_compacts_35ko/"
cp "${REPO_ROOT}/docs/digests/digest_audit_equilibrage_v6_5.json" \
  "${OUT_DIR}/03_donnees_completes_et_replays/bilans_compacts_35ko/"

cp "${REPO_ROOT}"/data/digests/digest_audit_equilibrage_local_v7_0*.json \
  "${OUT_DIR}/03_donnees_completes_et_replays/bilans_integraux_bruts/"
cp "${REPO_ROOT}"/data/digests/PROMPT_GEMINI_audit_equilibrage_local_v7_0*.md \
  "${OUT_DIR}/03_donnees_completes_et_replays/bilans_integraux_bruts/"

cp "${REPO_ROOT}"/docs/traces/traces_audit_equilibrage_local_v7_0__*.jsonl \
  "${OUT_DIR}/03_donnees_completes_et_replays/replays_parties_remarquables/"

# 4. Guide d'emploi & amorce prête à copier-coller
cat > "${OUT_DIR}/00_LISEZMOI_MODE_EMPLOI_IA.md" <<'EOF'
# Dossier d’analyse IA — *Amazonia : Dernier Rempart* (Version 7.0)

Ce répertoire rassemble l’intégralité des documents nécessaires pour confier à une IA (Gemini, Claude, ChatGPT ou NotebookLM) une analyse approfondie de la **version 7.0** du jeu et de sa campagne complète de simulation (**41 070 parties et trajectoires jumelles** sur les **197 configurations de table** de 3 à 6 joueurs).

---

## Quels fichiers déposer dans l’IA ?

### Option A — Dépôt ultra-rapide en un seul fichier (toutes interfaces de chat)
Glissez simplement le fichier unique :
- **`PACK_UNIQUE_TOUT_EN_UN_IA_V7_0.md`** *(à la racine de ce dossier, ~230 Ko)* : il réunit dans un seul document structuré l’amorce d’analyse, les règles complètes v7.0, le catalogue des 30 tuiles, les 10 arbitrages consolidés, la synthèse éditoriale, les 4 rapports chiffrés des 3 volets de simulation et le bilan statistique exécutif.

### Option B — Projet multi-fichiers (Projet Claude, Gem Gemini, NotebookLM, ChatGPT)
Importez les deux premiers sous-dossiers (9 fichiers Markdown lisibles, ~185 Ko au total) :
1. **`01_regles_et_tuiles_v7_0/`** :
   - `01_regles_coeur_et_18_invariants_v7_0.md` : règles complètes du Cœur v7.0, 8 Verbes et 18 invariants.
   - `02_catalogue_30_tuiles_v7_0.md` : texte intégral, rôles, icônes, versos Repousse et témoins des 30 tuiles (`G1..G15`, `R1..R10`, `M1..M5`).
   - `03_arbitrages_consolidation_v7_0.md` : explication des 10 arbitrages mécaniques et éditoriaux retenus.
2. **`02_rapports_et_syntheses_tests_v7_0/`** :
   - `01_synthese_editoriale_sans_jargon_v7_0.md` : synthèse d’ensemble en français courant.
   - `02_rapport_maitre_chiffre_v7_0.md` : rapport chiffré maître consolidant toute la campagne.
   - `03_rapport_volet1_comparatif_3_reglettes_197_tables.md` : duel des 3 profils de Réglette (`24 822` parties).
   - `04_rapport_volet2_solo_et_retrait_30_tuiles.md` : apport individuel et perte au retrait des 30 tuiles (`12 702` parties).
   - `05_rapport_volet3_palette_choix_et_parties_jumelles.md` : largeur des choix par étape et 7 boussoles stratégiques (`394` parties + `3 152` jumelles).
   - `06_reference_comparative_rapport_v6_5.md` : rapport de la version 6.5 (`334 640` parties) pour mesurer les évolutions sans régression.

### Option C — Exploration statistique granulaire (table par table ou partie par partie)
Si l’IA dispose d’un interpréteur Python ou si vous souhaitez inspecter l’une des 197 tables en particulier, ajoutez les fichiers JSON non tronqués situés dans :
- **`03_donnees_completes_et_replays/bilans_integraux_bruts/`** (notamment `digest_audit_equilibrage_local_v7_0.json` qui détaille les 197 tables individuellement) et les 18 parties complètes enregistrées coup par coup dans **`replays_parties_remarquables/`**.

---

## Amorce prête à copier-coller pour lancer la discussion avec l’IA

> Tu es mon consultant éditorial et mécanique sur mon jeu de société coopératif à communication limitée *Amazonia : Dernier Rempart* (3 à 6 joueurs, 8 tours en 2 Actes).
> Je te fournis les règles complètes de la version 7.0, le catalogue des 30 tuiles bi-composant et les résultats complets de la campagne de simulation (41 070 parties et trajectoires jumelles couvrant les 197 tables possibles).
>
> En t’appuyant exclusivement sur ces documents et en me répondant en français courant sans aucun jargon informatique ni statistique :
> 1. Évalue mes trois priorités de conception : légèreté des manipulations et des choix, maintien de l’équilibre de 3 à 6 joueurs sans régression par rapport à la version 6.5, et richesse des synergies entre les 30 tuiles et les accessoires.
> 2. Analyse le rythme des machines sur les 3 profils de Réglette testés, l’accès réel aux trois fins de partie (Tour 8, Sommeil et nouvel Éveil « La Forêt tient »), ainsi que l’écart créé par l’usage prolongé de la Repousse aux Tours 5 à 7.
> 3. Signale les angles morts par configuration de table et par tuile, puis propose-moi des pistes d’ajustement chirurgicales, fidèles à la philosophie d’épure physique de la version 7.0.
EOF

# 5. Génération du fichier tout-en-un PACK_UNIQUE_TOUT_EN_UN_IA_V7_0.md
PACK_FILE="${OUT_DIR}/PACK_UNIQUE_TOUT_EN_UN_IA_V7_0.md"
{
  cat "${OUT_DIR}/00_LISEZMOI_MODE_EMPLOI_IA.md"
  printf "\n\n================================================================================\n"
  printf "# PARTIE 1 — RÈGLES DU CŒUR & 18 INVARIANTS (VERSION 7.0)\n"
  printf "================================================================================\n\n"
  cat "${OUT_DIR}/01_regles_et_tuiles_v7_0/01_regles_coeur_et_18_invariants_v7_0.md"
  printf "\n\n================================================================================\n"
  printf "# PARTIE 2 — CATALOGUE COMPLET DES 30 TUILES BI-COMPOSANT (VERSION 7.0)\n"
  printf "================================================================================\n\n"
  cat "${OUT_DIR}/01_regles_et_tuiles_v7_0/02_catalogue_30_tuiles_v7_0.md"
  printf "\n\n================================================================================\n"
  printf "# PARTIE 3 — ARBITRAGES DE CONSOLIDATION (VERSION 7.0)\n"
  printf "================================================================================\n\n"
  cat "${OUT_DIR}/01_regles_et_tuiles_v7_0/03_arbitrages_consolidation_v7_0.md"
  printf "\n\n================================================================================\n"
  printf "# PARTIE 4 — SYNTHÈSE ÉDITORIALE DES RÉSULTATS DE SIMULATION V7.0\n"
  printf "================================================================================\n\n"
  cat "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/01_synthese_editoriale_sans_jargon_v7_0.md"
  printf "\n\n================================================================================\n"
  printf "# PARTIE 5 — RAPPORT CHIFFRÉ MAÎTRE CONSOLIDÉ (3 VOLETS, 41 070 TRAJECTOIRES)\n"
  printf "================================================================================\n\n"
  cat "${OUT_DIR}/02_rapports_et_syntheses_tests_v7_0/02_rapport_maitre_chiffre_v7_0.md"
  printf "\n\n================================================================================\n"
  printf "# PARTIE 6 — BILAN EXÉCUTIF STRUCTURÉ (JSON COMPACT V7.0)\n"
  printf "================================================================================\n\n\`\`\`json\n"
  cat "${REPO_ROOT}/docs/digests/digest_audit_equilibrage_local_v7_0.json"
  printf "\n\`\`\`\n"
} > "${PACK_FILE}"

# 6. Création d'une archive .zip prête à partager à côté du dossier
ZIP_FILE="${OUT_DIR%/}.zip"
rm -f "${ZIP_FILE}"
python3 - "${OUT_DIR}" "${ZIP_FILE}" <<'PY'
import os
import sys
import zipfile
from pathlib import Path

src_dir = Path(sys.argv[1]).resolve()
zip_path = Path(sys.argv[2]).resolve()
root_name = src_dir.name

with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(src_dir.rglob("*")):
        if p.is_file():
            arcname = f"{root_name}/{p.relative_to(src_dir).as_posix()}"
            zf.write(p, arcname=arcname)
PY

echo ""
echo "✅ Dossier IA v7.0 prêt :"
echo "   - Répertoire : ${OUT_DIR}"
echo "   - Pack 1 fichier : ${PACK_FILE} ($(du -h "${PACK_FILE}" | cut -f1))"
echo "   - Archive ZIP    : ${ZIP_FILE} ($(du -h "${ZIP_FILE}" | cut -f1))"
