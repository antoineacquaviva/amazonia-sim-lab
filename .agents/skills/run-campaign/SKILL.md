---
name: run-campaign
description: >-
  Lance des simulations de parties et répond aux questions d'équilibrage et de profondeur stratégique
  en français courant : utiliser dès que l'auteur demande de tester une idée, simuler des parties,
  comparer les 3 profils de Réglette v7.0, mesurer la palette de choix et l'agentivité stratégique
  d'un joueur ou d'un Peuple (parties jumelles à dés et partenaires constants), mener une étude
  Tuiles à blanc (solo, retrait LOO, carrés 2x2, moteurs), couvrir les 197 assises, comparer B0..B3,
  auditer les faux dilemmes Ockham ou extraire des parties remarquables.
---

# Skill `run-campaign` — Campagnes Modulaires, Agentivité Stratégique, Comparatif Réglette CRN & Cloud Batch Spot (`v7.0`)

## 1. Traduction d'une Demande en Français Naturel vers un Manifeste `v7.0`

Traduire directement l'intention de l'auteur en un manifeste JSON dans `campaigns/<nom>.json` (schéma `7.0`, `manifest_type: "campaign_plan"` ou `"campaign_suite"`), en mobilisant à la carte :

### A. Comparatif CRN des 3 profils de Réglette & Études modulaires « Tuiles à blanc » (`tile_study`)
- **Profils de Réglette commutables (`reglette_profiles`)** : `["PROFIL_A_V7", "PROFIL_B_MEDIAN", "PROFIL_C_V65"]` comparés à graines strictement appariées (`exp_seed`, `rep_start`) sur les 197 assises.
- **Études « Tuiles à blanc »** : toute tuile placée à `"NEUTRE"` conserve 100 % de sa physique (construction, lisière, coût, icône, Repousse, présence autour de la table) sans son pouvoir texte ; tous les bots (`B0`, `B1`, `B2`, `B2_OPEN`, `B3`) s'adaptent dynamiquement aux emplacements neutres.
  - **`SUBSET`** (ou raccourcis top-level `active_slots` / `neutral_slots`) : activer exactement un sous-ensemble ciblé parmi les 30 tuiles (`"ALL"`, `"G"`, `"R"`, `"M"`, `"EDGE:M_R"`, `"MOTOR:SOMMEIL_REVES"` ou liste explicite), toutes les autres à `"NEUTRE"`.
  - **`SOLO_ISOLATED`** : 1 tuile active à la fois contre `ALL_NEUTRE` (plancher solo en paires CRN).
  - **`LEAVE_ONE_OUT`** : 29 tuiles actives contre `ALL_ACTIVE` (perte en écosystème `Δ_éco`).
  - **`SOLO_AND_ECOSYSTEM`** : combinaison dédupliquée (`62` variantes pour `30` tuiles) mesurant `Δ_solo`, `Δ_éco` et le levier synergique `L_syn = Δ_éco − Δ_solo` avec IC 95 % groupés par table (`CR1`) et correction de Holm-Bonferroni.
  - **`EDGE_2X2`** : carrés factoriels `2×2` (`00`, `10`, `01`, `11`) des `15` lisières de `MATRICE_PAIRES` (`46` variantes dédupliquées sur fond `ALL_NEUTRE` ou `ALL_ACTIVE`), mesurant l'interaction pure `I_2x2 = Y11 − Y10 − Y01 + Y00`.
  - **`MOTORS_SOLO` / `MOTORS_ABLATION` / `MOTORS_BOTH`** : moteurs du jeu dérivés automatiquement de `contracts/tiles_canon_v7_0.json` — `motor_family`: `"DISJOINT"`, `"PIVOT"`, `"ROLE"` ou `"ALL"`.
  - **`CUSTOM_VARIANTS`** : liste libre de variantes nommées `{variant_id, active_slots}`.

### B. Arsenal analytique mobilisable à la carte
- **Étude d'Agentivité & de Palette Stratégique par Joueur (`campaign_kind: "AGENCY"` ou `"agency_study": {...}`)** :
  - Mesure conjointement **(1) la largeur de la palette dans l'instant** (nombre moyen de familles d'intention simultanément crédibles en centi-arbres, taux de moments sur rail unique, dilemmes riches `≥ 2` familles, choix cosmétiques + rollouts appariés de vérification) et **(2) le pouvoir d'orientation sur parties jumelles** (table, dés et partenaires coopératifs `B2` fixés, en faisant varier le seul siège étudié sur 7 boussoles compétentes : `TEMOIN`, `PARADE_TERRAIN`, `PIEGES_EMBUSCADE`, `SABOTAGE_REFROIDISSEMENT`, `REVES_SOMMEIL`, `GARDIENS_EVEIL`, `REPOUSSE_ESSAIM` + référence passive `PASSIF_B0`).
  - Options configurables : `"focus_peuples": "ALL"` (ou ex. `["M", "H"]`), `"compasses": "ALL_7"`, `"include_passive_baseline": true`, `"viability_drop_tol": 0.03`, `"viability_band_centitrees": 35.0`, `"palette_rollout_checks_per_game": 1`, `"max_seats_per_rep": 2` (`0` = tous les sièges ciblés de la table). Modèles prêts à l'emploi : `campaigns/manifests/audit_agentivite_v7_0.json` et `campaigns/manifests/smoke_agentivite_v7_0.json`.
- **Étude pure de Coordination sous Paravent (`campaign_kind: "PARAVENT_COORDINATION"` ou `"coordination_study": {...}`)** :
  - Compare à compétence tactique `B2` strictement constante et sur tirages aléatoires `CRN` strictement appariés 5 régimes d'information et de coordination : `A` (aveugle complet sur tous les paravents y compris le sien), `C1_SILO` (chacun son paravent en bulle fermée, `0` révision), `C1_PUBLIC` (chacun son paravent + déconfliction publique seule, zéro signal privé émis ni déduit), `C2` (référence muette coordonnée identique bit-à-bit à `play_game_b2`), et `B` (plafond paravents ouverts audité dès la 1re pose). Produit l'entonnoir d'écarts appariés (`B - A`, `C1-Public - A`, `C1-Public - C1-Silo`, `C2 - C1-Public`, `B - C2`, taux de résolution silencieuse avec garde-fou dénominateur), la séparation stricte inter-cercles (`CR1`) vs intra-cercle (`1` assise ex. `6J`), les 3 observables causaux plateau et les replays jumeaux `human_trace_1.0`. Modèles prêts à l'emploi : `campaigns/manifests/etude_coordination_paravent_v7_4.json` et `campaigns/manifests/smoke_coordination_paravent_v7_4.json`.
- **Couverture exhaustive des `197` assises** : `"table_selection": "ALL_197_ASSISES"` (avec `"reps_per_assise": K`) ou `"BENCHMARK_ASSISES"` (assises repères rapides) ou `"BALANCED_CIRCLES"` (cercles miroirs équilibrés `3..6` joueurs).
- **Spectre complet des bots (`B0` → `B3`)** : `"bots": ["B0", "B1", "B2", "B2_OPEN", "B3"]`. Pour contenir le coût de `B3` (IS-MCTS) tout en gardant un appariement CRN strict face à `B2` pour mesurer l'avantage planificateur `B3 - B2 <= 2,5 pts`, configurer `"b3_config": {"reps_cap_per_table": 16, "n_determinizations": 2, "max_candidates": 4, "horizon_turns": 2}`.
- **Audit Ockham (`delta == 0`)** : `"include_v64_ockham_audit": true` enregistre sans altérer la partie tous les choix internes et embranchements d'effets de tuiles pour signaler tout faux dilemme (`> 90 %`).
- **Extraction automatique de parties remarquables (`human_trace_1.0`)** : `"extract_remarkable_traces": {"enabled": true, "max_games": 8}` sélectionne et rejoue les parties les plus instructives (ou les paires de parties jumelles contrastées lorsque `agency_study` est actif) dans `docs/traces/traces_<nom>.jsonl`, directement ouvrable hors-ligne dans `docs/human_logger.html`.
- **Suite orchestrée multi-étapes (`campaign_suite`)** : chaîner plusieurs études complémentaires dans un seul manifeste (`"manifest_type": "campaign_suite"`, `"stages": [...]`), avec reprise par étape et rapport maître consolidé. Modèles prêts à l'emploi : `campaigns/manifests/comparatif_reglette_v7_0.json`, `campaigns/manifests/smoke_comparatif_reglette_v7_0.json`, `campaigns/manifests/audit_agentivite_v7_0.json` et `campaigns/manifests/smoke_agentivite_v7_0.json`.

---

## 2. Pré-Vérification Silencieuse & Devis Obligatoire en 5 Lignes

1. **Pré-vérification (silencieuse)** :
   - Vérifier la validité du manifeste et afficher le devis exact sans rien lancer :
     ```bash
     uv run python run_campaign.py campaigns/<nom>.json --quote-only
     ```
   - Optionnel en cas de nouveau schéma complexe : micro-validation locale rapide (`0 €`, aucun appel GCP) via `--backend local --skip-git-push` sur un extrait minimal.
   - **Zéro appel API LLM payant (`0,00 €`)** : interdiction absolue d'appeler une API Gemini/Vertex depuis Python.
2. **Devis auteur en 5 lignes (toujours présenté en français clair avant un tir Cloud)** :
   1. **Objectif** : question de design / hypothèse testée.
   2. **Étude** : variantes comparées (Tuiles à blanc, moteurs, micro-forks, audit Ockham, traces).
   3. **Tables & bots** : tailles `3..6` joueurs (`197` assises ou cercles miroirs) et bots mobilisés.
   4. **Volume & durée** : nombre total de parties simulées et durée murale estimée.
   5. **Infra & coût** : backend (`Cloud Run Jobs` gratuit ou `Cloud Batch Spot` avec reprise auto), coût Cloud estimé en euros et **`API LLM 0,00 €`**.

---

## 3. Pilotage Fluide des Longs Tirs Cloud Batch Spot (depuis `CLI Project`)

Lancer la commande unique bout-en-bout :
```bash
uv run python run_campaign.py campaigns/<nom>.json
```
- **Routage automatique (`europe-west9`)** : `<= 50 000` parties → Cloud Run Jobs ; `> 50 000` parties (ou `--backend batch`) → **Cloud Batch Spot** (`c3d-highcpu-4` ou `c3-standard-8`, auto-détection SHA-256 de l'image Docker `worker-pypy`).
- **Résilience Spot autonome** :
  - Chaque worker gère `SIGTERM` (préemption Spot code `50001` / `143`), écrit des checkpoints incrémentaux sur GCS (`--checkpoint-every=20`) et saute les shards déjà complétés (`--skip-existing-shards`).
  - L'orchestrateur relance automatiquement jusqu'à `--max-spot-waves 4` vagues ne ciblant que les shards manquants (`--task-indices`), en journalisant l'état dans `.tmp_runs/campaigns/<nom>/<run_id>/run_state.json` (et `suite_state.json` pour une suite).
  - En cas d'interruption manuelle ou de reprise ultérieure, relancer exactement au point d'arrêt sans recalculer les shards ni les étapes déjà terminés :
    ```bash
    uv run python run_campaign.py campaigns/<nom>.json --backend batch --resume-run-id <run_id>
    ```

---

## 4. Publication Automatique Double & Restitution Auteur

À l'issue de l'agrégation DuckDB + archivage `.tmp_runs/.../cells.parquet` (ZSTD), `run_campaign.py` publie automatiquement (UTF-8 sans BOM, LF) :
1. **Digest exécutif léger (`< 35 Ko`) dans `docs/digests/digest_<nom>.json`** (+ mise à jour de `docs/digests/index.json` avec `verdict`, compteurs d'alertes `danger`/`warn` et liens vers le rapport et les traces) — prêt pour copie en 1 tap dans *Amazonia Doc Studio* et dépôt dans Gemini web.
2. **Rapport Markdown lisible complet dans `docs/rapports/rapport_<nom>.md`** — alertes automatiques d'équilibrage, synthèse globale, spectre `B0..B3` + audit anti-stratégies dégénérées `B3`, ventilation `3J–6J` & `197` assises, tableaux complets Solo / LOO / Levier Synergique `L_syn` / Carrés `2×2` / Moteurs, micro-forks `v6.4`, audit Ockham et index des parties remarquables.
3. **Digest complet non tronqué & dossier Gemini** dans `data/digests/digest_<nom>.json` et `data/digests/PROMPT_GEMINI_<nom>.md`.
4. **Traces remarquables (`human_trace_1.0`)** dans `docs/traces/traces_<nom>.jsonl` (si activées), inspectables en 1 clic via **Importer JSONL** dans `docs/human_logger.html`.
5. **Commit & push GitHub Pages** (`origin main`), désactivable via `--skip-git-push` lors d'une validation locale (`--backend local`).
