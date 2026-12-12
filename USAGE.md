# Aide-Mémoire Auteur — `amazonia-sim-lab` (`V9.0`)

## 1. Manifestes `V9.0` prêts à l'emploi & études modulaires
Quatre manifestes de référence sont disponibles dans `campaigns/manifests/` :
- **`smoke_v9_0_coeur_blanc.json`** : tir de fumée rapide du Cœur `V9.0-Blanc` (`3J–6J`, cercles miroirs équilibrés, Double Horizon T7, sondes `V9_S1..V9_S6`, Ockham et traces remarquables).
- **`campagne_v9_0_coeur_blanc.json`** : campagne maîtresse sur les **`394` assises orientées** (`197` paires chirales), échelle `B0..B3`, postures `B2` / `B_COURSE` / `B_PREPA`, Double Horizon T7, `6` sondes `V9_S1..V9_S6` et matrice Pré-Chantier Tuiles `3 × 2`.
- **`etude_coordination_paravent_v9_0_blanc.json`** : comparatif apparié CRN des `5` régimes d'information sous paravent (`A`, `C1_SILO`, `C1_PUBLIC`, `C2`, `B`).
- **`audit_agentivite_v9_0_blanc.json`** : largeur de palette dans l'instant et influence individuelle à `7` boussoles stratégiques sur parties jumelles.

Pour le futur **Chantier des 30 Tuiles V9.0**, le bloc `tile_study` des manifestes prend en charge les protocoles CRN `SOLO_ISOLATED`, `LEAVE_ONE_OUT`, `SOLO_AND_ECOSYSTEM`, `EDGE_2X2` (carrés factoriels sur les `15` frontières), `SUBSET` et `CUSTOM_VARIANTS`.

## 2. Commandes courantes (`run_campaign.py`)
- **Devis en 5 lignes sans rien lancer (`0,00 €`)** :
  ```bash
  uv run python run_campaign.py campaigns/manifests/campagne_v9_0_coeur_blanc.json --quote-only
  ```
- **Validation locale sous PyPy 3.11 (`0,00 €`, sans GCP)** :
  ```bash
  uv run python run_campaign.py campaigns/manifests/smoke_v9_0_coeur_blanc.json --backend local --local-pypy --skip-git-push
  ```
- **Suite locale multi-cœurs sur Ubuntu Linux** :
  ```bash
  ./scripts/lancer_campagne_v9_0_blanc_ubuntu.sh --quote-only
  ./scripts/lancer_campagne_v9_0_blanc_ubuntu.sh --all-suite
  ```
- **Grand tir Cloud Batch Spot (avec reprise automatique sur préemption)** :
  ```bash
  uv run python run_campaign.py campaigns/manifests/campagne_v9_0_coeur_blanc.json --backend batch --max-spot-waves 4
  ```
- **Reprendre un tir interrompu** :
  ```bash
  uv run python run_campaign.py campaigns/manifests/<nom>.json --backend batch --resume-run-id <run_id>
  ```

## 3. Lire les bilans, rapports Markdown, dossiers IA et traces
À l'issue de chaque campagne, le pipeline génère localement (zéro appel API LLM) :
- **Digest exécutif léger (`< 35 Ko`) + alertes automatiques** : `data/digests_executifs/digest_<nom>.json`.
- **Rapport Markdown complet** : `data/rapports/rapport_<nom>.md`.
- **Digest complet archivé & prompt prêt à coller** : `data/digests/digest_<nom>.json` et `data/digests/PROMPT_GEMINI_<nom>.md`.
- **Dossier d'analyse IA auto-portant** : `exports_ia/DOSSIER_IA_<nom>.md` et `exports_ia/DONNEES_COMPLETES_<nom>.json`.
- **Parties remarquables (`human_trace_1.0`)** : `data/traces/traces_<nom>.jsonl`, évaluables en ligne de commande :
  ```bash
  uv run python -m bots.human_eval evaluate data/traces/traces_<nom>.jsonl
  ```

## 4. Contrats SSOT `V9.0` & portes de qualité
- **Recompiler le catalogue `V9.0-Blanc` et le bundle d'exécution** après une mise à jour autorisée des contrats :
  ```bash
  uv run python scripts/build_canon_v9_0.py
  uv run python scripts/build_runtime_bundle.py
  ```
- **Exécuter les 10 portes de validation qualité** :
  ```bash
  uv run python verify_lot.py
  ```
