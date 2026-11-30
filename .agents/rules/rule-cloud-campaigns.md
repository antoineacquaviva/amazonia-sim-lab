---
trigger: glob
description: Règles des workers Cloud PyPy, plans d'expérience et protocole statistique CRN (socle v7.0)
globs: "campaigns/**/*.py, scripts_cloud/**/*.py, run_campaign.py, Dockerfile*"
---

# Règles Cloud & Campagnes (`campaigns/`, `scripts_cloud/`) — Socle `v7.0`

## 1. Runtime Worker Cloud (`Dockerfile.worker`)
- Base `pypy:3.11-slim`, **zéro `pip install` C++** (stdlib PyPy pure uniquement).
- Upload GCS via `urllib.request` et jeton OAuth2 récupéré depuis le serveur de métadonnées GCP (`http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token`).
- Pré-agrégation en RAM par `(variante, table)` écrite en shards `jsonl.gz` sur `gs://amazonia-sim-runs`.

## 2. Châssis `P5_12233`, 3 Profils de Réglette & Protocole Statistique CRN
- Couverture exhaustive des **197 assises** (`ALL_197_ASSISES`) ou cercles miroirs équilibrés (`balanced_neighbor_mirror_tables`) pour `N=3..6`, sur le **châssis canonique unique `P5_12233`** (`1-2-2-3-3`, départ décalé `BULLDOZER_P2_ABATTEUSE_P3`) et les 3 profils de Réglette commutables (`PROFIL_A_V7`, `PROFIL_B_MEDIAN`, `PROFIL_C_V65`).
- Intervalles de confiance à `95 %` groupés par assise (`CR1`), `CVaR_20%` continue exacte depuis l'histogramme poolé + quantile `P20`, dispersion inter-assises brute et rétrécie Empirical-Bayes (James-Stein) + IC 95 % bootstrap, séparation stricte entre **seuils officiels du Cœur `v7.0`** et **indicateurs diagnostiques d'ergonomie**, et avantage planificateur mesuré exclusivement sur `B3 - B2`.

## 3. Mode 4 : Évaluation A/B des 30 Tuiles (`G1..G15`, `R1..R10`, `M1..M5`)
- Protocole apparié strict `ACTIVE_VS_NEUTRE` (suivi exact par emplacement `tile_activations`, masquage des tuiles sous `< 1` activation/partie).
- **Interdiction absolue** d'optimiser la moyenne brute sans garde-fou : évaluer simultanément la **`CVaR_20%`**, la survie à la fin de l'Acte 1, la charge cognitive (`mem_debt == 0`, `law_stack <= 2`) et l'équilibre des 3 fins (*Tour 8*, *Sommeil*, *Éveil*).

## 4. Micro-Forks Causaux & Agentivité Stratégique par Joueur (`strategic_agency.py`)
- Ablations causales sans biais placebo via `TargetFilter`, séparation stricte entre lot de sélection et lot d'évaluation apparié (`C_prive`, `Delta_V`, corrélation CRN `rho_delta`).
- Étude d'Agentivité & de Palette Stratégique (`agency_study`) : scanner de palette dans l'instant (familles d'intention crédibles en centi-arbres, rails uniques, choix cosmétiques) et parties jumelles à table, tirages de dés et partenaires `B2` strictement constants faisant varier le seul siège étudié sur les 7 boussoles stratégiques (`TEMOIN`, `PARADE_TERRAIN`, `PIEGES_EMBUSCADE`, `SABOTAGE_REFROIDISSEMENT`, `REVES_SOMMEIL`, `GARDIENS_EVEIL`, `REPOUSSE_ESSAIM` + référence passive `PASSIF_B0`).

## 5. Verrouillage Zéro Facturation API Gemini / LLM
- **Interdiction absolue** d'installer `google-genai`, `google-generativeai` ou `vertexai`, de lire une variable `GEMINI_API_KEY`, ou d'effectuer le moindre appel HTTP vers une API LLM payante depuis un script Python (`scripts_cloud/`, `campaigns/`, etc.).
- Toute analyse éditoriale passe exclusivement par Antigravity en local et par le dépôt manuel des synthèses `digest_*.json` dans l'interface Gemini web (`< 35 Ko` garantis par compaction automatique).

## 6. Lancement de campagne en langage naturel & Auto-build Cloud
- Lorsque l'utilisateur décrit une hypothèse de tir en français, traduire son intention en manifeste `campaigns/<nom>.json` conforme au schéma de `campaigns/worker_main.py`, le sauvegarder, puis exécuter `uv run python run_campaign.py campaigns/<nom>.json`.
- `run_campaign.py` compare automatiquement l'empreinte SHA-256 locale des sources embarquées par `Dockerfile.worker` à `gs://amazonia-sim-runs/meta/worker_image_hash.txt` et ne déclenche Cloud Build qu'en cas de changement (sauf `--build` ou `--no-build`).
