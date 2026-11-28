# GEMINI.md — Boussole Globale `amazonia-sim-lab`

## Références principales
- Architecture & cible éditoriale : `docs/PROJECT_CHARTER_V1.md`
- Cadrage actif `v6.5` : `docs/cadrage_v6_5.md`
- Référentiel Amazonia Doc Studio : `docs/AMAZONIA_STUDIO_CONTEXT.md` (application statique `docs/index.html`)
- Journal d'avancement : `STATUS.md`
- Contrat API du noyau : `contracts/core_state_api.md`

## Phase active : `SOCLE_V6_5_FIGE` (Option C1 — Grammaire atomique scellée & Canon 30 tuiles `ACTIVE_VERIFIED`)
- **Socle figé `v6.5` (`schema_version = 6.5.0`)** : cœur déterministe PyPy scellé dans `contracts/kernel_locks.sha256` et `contracts/v6_5_socle_locks.sha256` :
  - **Châssis canonique `P5_12233`** : 5 parcelles par rayon `1-2-2-3-3` (`p1 = 1 Arbre debout`, Seuil gravé `1`, dotation finie `11 × N` pions recto-verso Arbre/Souche), départ décalé **`BULLDOZER_P2_ABATTEUSE_P3`** (Bulldozer sur `p=2`, Abatteuse sur `p=3`).
  - **Grammaire atomique « 1 activation = 1 cible = 1 parade »** : Réglette fixe `1/4 Devant (+ avancée) · 2/5 Sur place · 3/6 Derrière`, bandelette d'Acte réversible (`Acte I` Charge 1–3 / Assaut 4–6 ; `Acte II` Assaut 1–3 / Charge 4–6), Seuil sans modificateur de rang (`mod_seuil = 0`), Charge unifié (`+1` Rouge si l'unique frappe réelle non-Route n'est ni parée ni piégée), frappes dans le vide (`0` dégât, `0` Rouge, `0` avancée), saut radial standard des Routes Forestières (y compris nouvellement créée).
  - **Corollaires mécaniques v6.5** : Duel (`M`, `INV-20`) *Territoire tenu* interdit entrée et sortie pour avancer ; `G7` Le Tapir annule la 1re machine franchissant le Bourbier (`Devant`, `Derrière` ou avancée) ; `R7` Le Curupira (`Devant` → `Derrière + Reculer d'1 parcelle`, `Derrière` immobile, `Sur place` `0` Rouge) ; Oiseau 2 dés + choix `D1`/`D2` + Perchoir de Vigie ; Essaim sans Migration `4.3` (déploiement direct `4.2`, amorçage & déménagement natifs, bonus 3J étendu aux Nids) ; Enracinement 100 % Rive Sabotage (Sentinelle + décompte final) ; Piste des Gardiens directe + Résonance au dernier pari + Éveil cumulatif `A+1` Face 2 à `0` pari perdu ; 6 Verbes du Cœur (`Étouffer`, `Refroidir`, `Reculer`, `Altérer`, `Semer`, `Happer`).
- **Catalogue actif Mode 4 (`engine/effects/{gardiens,reves,nids}_v6_5.py`)** : 30 emplacements `ACTIVE_VERIFIED` (`G1..G15`, `R1..R10`, `M1..M5`), `54/54` témoins exécutables (`tests/test_canon_v6_5_witnesses.py`), `22/22` invariants miroirs (`tests/test_v6_5_invariants.py`), audit `197` assises `0` erreur.
- **Archives sanctuarisées** : `v6.4.0` (`archive/v6.4.0-socle-final`, `archive/effects_v6_4/`, `contracts/v6_4_socle_locks.sha256`), `v6.3.2` (`archive/v6.3.2-panel-passe1`), `v6.2.0` (`archive/v6.2.0-socle-canon0`, `contracts/v6_2_socle_locks.sha256`).

## Arborescence du dépôt
- `docs/` : Amazonia Doc Studio intégré (`index.html` compatible `file://`/HTTPS, `AMAZONIA_STUDIO_CONTEXT.md`, `cadrage_v6_5.md`, `panel_canon_v6_5.md`, `data/*_v6_5.*`, `data/livret_v6_0.js`, `data/amazonia_data_v6_0.js`, `explorer_v6_3.js`, `human_logger.html`)
- `engine/` : noyau déterministe scellé (`state.py`, `rng.py`, `primitives.py`, `core_engine.py`, `telemetry.py`)
- `engine/effects/` : catalogue stateless `@register_tile` actif (`gardiens_v6_5.py`, `reves_v6_5.py`, `nids_v6_5.py`)
- `bots/` : agents `B0`, `B1`, `B2`, `B3` (zéro fuite sous paravent, zéro biais « Tuiles à blanc », graphe `economie_bot`)
- `campaigns/` : `worker_main.py`, `digest_builder.py`, `modular_studies.py`, `designs.py`, `ockham_and_traces.py` et manifestes `campaigns/manifests/` (dont `audit_equilibrage_v6_5.json`)
- `contracts/` : SSOT `v6.5` (`rules_canon_v6_5.json`, `physical_and_edge_invariants_v6_5.json`, `tiles_canon_v6_5.json`, `tiles_canon_v6_5.schema.json`), empreintes scellées (`kernel_locks.sha256`, `v6_5_socle_locks.sha256`, archives `v6_4`/`v6_2`), `studio_rules_guards.json` et `core_state_api.md`
- `scripts_cloud/` : orchestration locale Cloud Build / Cloud Run Jobs / Cloud Batch / DuckDB
- `archive/` : archives `effects_v6_4/`, `effects_v6_2/` et stock historique hors-exécution

## Architecture duale stricte
- **Runtime Simulation & Cloud (`engine/`, `bots/`, `campaigns/worker_main.py`)** :
  **PyPy 3.11 stdlib pure uniquement** — zéro dépendance tierce C++, zéro `numpy`/`scipy`.
- **Runtime Local & Analyse (`scripts/`, `scripts_cloud/`, `verify_lot.py`, `tests/`)** :
  **CPython 3.12 + DuckDB** via `uv run`.

## Loi martiale
1. **Mémoire de session** : Lire `STATUS.md` en début de session et le mettre à jour en fin de session.
2. **Scellement du noyau** : Le socle `v6.5` est scellé dans `contracts/kernel_locks.sha256` et `contracts/v6_5_socle_locks.sha256`. Interdiction absolue de modifier un fichier listé dans ces lockfiles sans approbation explicite de l'auteur.
3. **Porte de validation** : Exécuter `uv run python verify_lot.py` et obtenir **100 % vert** (`10/10` portes : SHA-256, AST, garde Zéro-API-LLM, cohérence SSOT Studio `docs/data/` ↔ simulateur, `tiles_canon_v6_5` + `audit_197`, scanner global anti-vestiges, `ruff`, `pyright`, `pytest`, fuzzer PyPy Modes 1, 2 & 4) avant de conclure toute tâche.
4. **Verrouillage Zéro Facturation API Gemini** : Interdiction stricte d'installer `google-genai` / `google-generativeai` / `vertexai`, de lire `GEMINI_API_KEY` ou d'effectuer le moindre appel HTTP vers une API LLM payante depuis un script Python. Toute interprétation passe exclusivement par Antigravity en local et par le dépôt manuel des fichiers `digest_*.json` dans Gemini web.
5. **Maintenance Amazonia Doc Studio (`docs/`)** : Maintenir la synchronisation stricte des artefacts dérivés `v6.5` (`scripts/build_studio_artifacts.py`, `livret_v6_0.js` `6.5.0`, `amazonia_data_v6_0.js`, `canon_v6_5_data.js`, `catalog_v6_5.json`, `spec_formelle_v6_5.json` + `studio_rules_guards.json`) via Node `vm` + `JSON.stringify` validé par `new vm.Script()`, en **UTF-8 sans BOM** (`\n`) et compatibilité statique `file://` / HTTPS, zéro jargon interne dans le livret joueur et conservation des `22` balises `data-inv="INV-01".."INV-22"`.
6. **Hygiène Git obligatoire** : Toujours démarrer chaque session par `git pull --ff-only origin main` avant toute lecture, édition ou exécution, et toujours terminer par un `git status` propre + `git push origin main` (après passage de `uv run python verify_lot.py` 100 % vert si du code ou le Studio a été modifié).
7. **Lancement de campagne en langage naturel** : Lorsque l'utilisateur décrit une hypothèse de tir en français, traduire son intention en manifeste `campaigns/<nom>.json` conforme au schéma de `campaigns/worker_main.py`, le sauvegarder, puis exécuter `uv run python run_campaign.py campaigns/<nom>.json`.
