# GEMINI.md — Boussole Globale `amazonia-sim-lab`

> Mission de nettoyage v9 en cours : la règle `.agents/rules/00-mission-nettoyage-v9.md` prime sur ce fichier jusqu'à sa suppression en phase 7.

## Références principales
- Vue d'ensemble & aide-mémoire : `README.md` & `USAGE.md`
- Source Unique de Vérité active `v9.0` : `docs/sources_v9/regles_coeur_v9_0.md` & `docs/sources_v9/referentiel_evaluation_v9_0.md`
- Contrats SSOT `v9.0` : `contracts/rules_canon_v9_0.json`, `contracts/physical_and_edge_invariants_v9_0.json`, `contracts/tiles_canon_v9_0.json`
- Contrat API du noyau : `contracts/core_state_api.md`
- Journal d'avancement : `STATUS.md`

## Phase active : `SOCLE_V9_0_COEUR_BLANC_FIGE` (Cœur `v9.0.0` scellé, cible `50 %` à blanc, `394` assises orientées & `30` tuiles neutres)
- **Socle figé `v9.0` (`schema_version = 9.0.0`, défaut `RULES_PRESET_V9_0 = "V9_0"`)** : cœur déterministe PyPy (`350/384` octets alloués, `34 >= 32` octets de réserve libre, `mem_debt == 0`, `0` violation `M11.1`, `0` fouille du sac, `0` interruption de combat) scellé dans `contracts/kernel_locks.sha256` et `contracts/v9_0_socle_locks.sha256` :
  - **Châssis canonique `P5_12233` & Sac dynamique** : 5 parcelles par rayon `1-2-2-3-3` (`p1 = 1 Arbre debout`, Seuils gravés `1-2-2-3-3`, `11 × N` Arbres/Souches), départ **`BULLDOZER_P2_ABATTEUSE_P3`** (leviers `V9_S1` `p3/p4` et `V9_S2` `p1/p2`), **Dernier Rempart** dynamique à *Coupe rase* et dégâts hors Dernier Rempart en un seul geste (Abatteuse retire `1` Souche si `0` Arbre debout) ; `1` dé permanent (`2` pour `O`), `0` tirage bonus ; sac opaque à `2N` machines + *Le Patron* présent dès le Tour 1 + Défenseurs saboteurs infiltrés à l'Accalmie (`CARD_SABOTEUR_BASE = 20..31`), retour direct groupé au sac par colonne sans défausse externe.
  - **Horloge `7` tours sur `6` tuiles Colonne évolutives (*La fumée du cigare*)** : `1..2` *Enfoncement → Incursion* · `3..4` *Incursion → Pilonnage* · `5` *Pilonnage → Revers* · `6` *Revers → Pilonnage*, bascule de la tuile la plus à gauche non retournée en fin de tour (`T1..T6`), entrée unique des Rêves en colonne `6` (`2` places : *Dérive* `1` vs *Étouffement* `2`).
  - **Séquence en `5` Étapes & Asymétrie des `6` Peuples (`394` assises orientées = `197` paires chirales)** :
    - **Étape 1** (`M, R, H, E, I, O` ; `O` lance `2` dés et en choisit `1` à l'Engagement, `M` lit son dé, *Le Patron* persistant posé à découvert dès la pioche avec repioche, `O` place/déplace la *Vigie* ouvrant rayon + `2` frontières dès `2.1`).
    - **Étape 2** (`2` vagues simultanées définitives, `0` révision, `M` pose son *Duel* mono-face d'entrée seule, *Chamanes* `H` à accès universel dès la 1re vague).
    - **Étape 3** : Constructions à `2` Défenseurs (`+` allumage *Entraide* en co-construction).
    - **Étape 4** : Engagement des jetons Machine, Défenseurs saboteurs (`Reculer` `1` parcelle + *Furtivité*), Éclosion des Nids (`I`, *Pondre 1*), puis **passage unique `1 → 6`** (Rêves sur `c` avant les machines de `c`, *Marche arrière* d'une machine altérée à Seuil `+0` puis recul + retour réserve, *Parade* / *Furtivité* / *Entraide* sur ***La Piste des Gardiens* `3 × 2`** + *Témoin d'Éveil*) et retour groupé des jetons au sac.
    - **Étape 5** : Fin directe fin Tour `7` sur les seules tuiles déjà en *Repousse* ; aux Tours `1..6`, Accalmie (`≤ 1` action/Peuple : infiltration `1` Défenseur au sac, pose/déplacement des `2` *Pièges* exclusifs de `R`, Enraciner `1` Gardien incliné ou `1` Nid actif), Bilan (*Sommeil du Patron* `R_rep >= o + 1` > *Éveil de la Forêt* `G_rep >= A + 1` et `0` Percée, sans Nid), Ménage (retour des Défenseurs en main, redressement groupé Gardiens + *Témoin d'Éveil*) et retournement de la colonne la plus à gauche.
  - **Architecture d'accueil du Chantier Tuiles (`V9.0`)** : **4 Fenêtres** (*Déclencheur*, *Rêve*, *Loi passive*, *Éclosion*) et **5 Verbes du Cœur** (*Reculer*, *Étouffer*, *Altérer*, *Glisser un Rêve*, *Pondre k*), plus les `6` sondes CRN `V9_S1..V9_S6` du Référentiel V9.
- **Catalogue actif Mode 4 (`engine/effects/{gardiens,reves,nids}_v9_0.py`)** : `30` emplacements neutres `COEUR_BLANC_V9_0` / `ACTIVE_VERIFIED` (`G1..G15`, `R1..R10`, `M1..M5` : déclencheurs et versos de Repousse `[1, 1, 1+1, 1+1, 2]` actifs, `0` texte recto), invariants `tests/test_v9_0_invariants.py`, `32/32` trajectoires figées (`contracts/reference_trajectories_v9_0.json` + `tests/test_v9_0_reference_fingerprints.py`), audit des **`394` assises orientées** `0` erreur (`scripts/audit_394.py`).

## Arborescence du dépôt
- `README.md` & `USAGE.md` : vue d'ensemble de l'architecture duale, démarrage rapide et commandes courantes
- `docs/` : page statique GitHub Pages `index.html` (2 onglets : *Livret de règles*, *Explorateur de tuiles*), `panel_canon_v9_0.md` et `sources_v9/{regles_coeur_v9_0.md,referentiel_evaluation_v9_0.md}`
- `engine/` : noyau déterministe scellé (`state.py`, `rng.py`, `primitives.py`, `core_engine.py`) et instrumentation télémétrique (`telemetry.py` : `TelemetryProtocol`, `TelemetrySummary`, `V90TelemetrySummary`, `audit_physical_table_state`)
- `engine/effects/` : catalogue stateless `@register_tile` actif `V9.0-Blanc` (`gardiens_v9_0.py`, `reves_v9_0.py`, `nids_v9_0.py`, `registry.py`)
- `bots/` : agents `B0`, `B1`, `B2`, `B_COURSE`, `B_PREPA`, `B2_OPEN`, `B3` calibrés sur le Cœur V9.0 (`belief_and_ticks.py`, `b2_economy.py`, `b2_rollouts.py`, `heuristic_engine.py`, `bot_b3_rh.py`, `human_eval.py`, `surgical_switches.py`)
- `campaigns/` : `worker_main.py`, `stats_tools.py`, `digest_builder.py`, `reporting.py`, `ai_bundle.py`, `referentiel_v90.py`, `paravent_coordination.py`, `strategic_agency.py`, `modular_studies.py`, `modular_analytics.py`, `designs.py`, `ockham_and_traces.py` et manifestes `campaigns/manifests/` (`campagne_v9_0_coeur_blanc.json`, `etude_coordination_paravent_v9_0_blanc.json`, `audit_agentivite_v9_0_blanc.json`, `smoke_v9_0_coeur_blanc.json`)
- `contracts/` : SSOT `v9.0` (`rules_canon_v9_0.json`, `physical_and_edge_invariants_v9_0.json`, `tiles_canon_v9_0.json`, `tiles_canon_v9_0.schema.json`), empreintes scellées (`kernel_locks.sha256`, `v9_0_socle_locks.sha256`), trajectoires gelées (`reference_trajectories_v9_0.json`), `termes_retires.json` et `core_state_api.md`
- `data/` & `exports_ia/` : bundle d'exécution `data/spec_bundle_v9_0.json`, bilans `data/digests/`, `data/digests_executifs/`, rapports `data/rapports/`, traces `data/traces/` et dossiers `exports_ia/`
- `scripts/` & `scripts_cloud/` : compilateurs SSOT (`build_canon_v9_0.py`, `build_runtime_bundle.py`, `tiles_schema.py`, `audit_394.py`, `generate_reference_trajectories_v9_0.py`), lanceur local PyPy (`lancer_campagne_v9_0_blanc_ubuntu.sh`), orchestration Cloud / DuckDB et fuzzer PyPy (`fuzz_invariants.py`)

## Architecture duale stricte
- **Runtime Simulation & Cloud (`engine/`, `bots/`, `campaigns/worker_main.py`)** :
  **PyPy 3.11 stdlib pure uniquement** — zéro dépendance tierce C++, zéro `numpy`/`scipy`.
- **Runtime Local & Analyse (`run_campaign.py`, `scripts/`, `scripts_cloud/`, `verify_lot.py`, `tests/`)** :
  **CPython 3.12 + DuckDB** via `uv run`.

## Loi martiale
1. **Mémoire de session** : Lire `STATUS.md` en début de session et le mettre à jour en fin de session.
2. **Scellement du noyau** : Le socle `v9.0` est scellé dans `contracts/kernel_locks.sha256` et `contracts/v9_0_socle_locks.sha256`. Interdiction absolue de modifier un fichier listé dans ces lockfiles sans approbation explicite de l'auteur.
3. **Porte de validation** : Exécuter `uv run python verify_lot.py` et obtenir **100 % vert** (`10/10` portes : SHA-256, AST, garde Zéro-API-LLM, cohérence bundle `data/spec_bundle_v9_0.json`, `tiles_canon_v9_0` + `audit_394`, scanner global anti-vestiges, `ruff`, `pyright`, `pytest`, fuzzer PyPy) avant de conclure toute tâche.
4. **Verrouillage Zéro Facturation API Gemini** : Interdiction stricte d'installer `google-genai` / `google-generativeai` / `vertexai`, de lire `GEMINI_API_KEY` ou d'effectuer le moindre appel HTTP vers une API LLM payante depuis un script Python.
5. **Synchronisation SSOT `v9.0`** : Maintenir la cohérence stricte entre `contracts/*_v9_0.json` et `data/spec_bundle_v9_0.json` (`scripts/build_canon_v9_0.py` + `scripts/build_runtime_bundle.py`), en **UTF-8 sans BOM** (`\n`).
6. **Hygiène Git obligatoire** : Toujours démarrer chaque session par `git pull --ff-only origin main` avant toute lecture, édition ou exécution, et toujours terminer par un `git status` propre + `git push origin main` après validation de `verify_lot.py`.
7. **Lancement de campagne en langage naturel** : Lorsque l'auteur décrit une hypothèse de tir en français, traduire son intention en manifeste JSON conforme au schéma de `campaigns/worker_main.py`, afficher le devis en 5 lignes (`--quote-only`), puis exécuter `uv run python run_campaign.py <manifest>`.
