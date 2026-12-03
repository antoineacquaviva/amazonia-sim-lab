# GEMINI.md — Boussole Globale `amazonia-sim-lab`

## Références principales
- Architecture & cible éditoriale : `docs/PROJECT_CHARTER_V1.md`
- Source Unique de Vérité active `v7.0` : `docs/sources_v7/regles_v7.md` & `docs/sources_v7/tuiles_v7.md`
- Référentiel Amazonia Doc Studio : `docs/AMAZONIA_STUDIO_CONTEXT.md` (application statique `docs/index.html`)
- Journal d'avancement : `STATUS.md`
- Contrat API du noyau : `contracts/core_state_api.md`

## Phase active : `SOCLE_V7_0_FIGE` (Canon `v7.0.0` scellé, Réglette commutable 3 profils & 30 tuiles `ACTIVE_VERIFIED`)
- **Socle figé `v7.0` (`schema_version = 7.0.0`)** : cœur déterministe PyPy scellé dans `contracts/kernel_locks.sha256` et `contracts/v7_0_socle_locks.sha256` :
  - **Châssis canonique `P5_12233`** : 5 parcelles par rayon `1-2-2-3-3` (`p1 = 1 Arbre debout`, Seuil gravé `1`, dotation finie `11 × N` pions recto-verso Arbre/Souche), départ décalé **`BULLDOZER_P2_ABATTEUSE_P3`** (Bulldozer sur `p=2`, Abatteuse sur `p=3`).
  - **Réglette commutable 3 profils (`GameConfig.reglette_profile`)** :
    - `PROFIL_A_V7` (défaut) : `1/4 Sur place · 2/5 Derrière · 3/6 Devant (+ avancée)`
    - `PROFIL_B_MEDIAN` : `1/4 Sur place · 2/5 Devant (+ avancée) · 3/6 Derrière`
    - `PROFIL_C_V65` : `1/4 Devant (+ avancée) · 2/5 Sur place · 3/6 Derrière`
    - Bandelette d'Acte réversible (`Acte 1` Charge 1–3 / Assaut 4–6 ; `Acte 2` Assaut 1–3 / Charge 4–6), Seuil sans modificateur de rang (`mod_seuil = 0`), Charge unifié (`+1` Rouge uniquement sur frappe réelle ni parée ni piégée), frappes dans le vide (`0` dégât, `0` Rouge, `0` avancée, marqueur de Tour laissé droit), Ratissage sur la **dernière parcelle survivante** du rayon.
  - **Corollaires mécaniques v7.0** : Posture Debout/Couché (Parade classique couchant sur place des Défenseurs qui tiennent contre une 2e frappe ce tour), `1` Piège personnel par rayon & **Piège d'accalmie** en fin d'attaques (`0` machine + `≥ 2` Défenseurs debout, Insectes comptés sur `M2`) ; **Dépôt de Sabotage** fini de `4` Sabotages (`2` au sac à 3J, `1` à 4–6J), bonus 3 joueurs libérant `1` pion debout en forêt ; Oiseau servi en dernier (`2` jetons vus, `1` gardé, `1` remis au sac), **Vigie** sans polarité, dé écarté visible jusqu'au ménage (`G12`), départage déterministe en pénurie sans Coordonnateur ; **Piste-horloge** directe (`Sabotage · Rêve · Insecte | Piégeage · Parade · Alerte`), `0` pari, inclinaison à `90°` (`1` max/tour sauf `G4`), `Rêve` allumé à chaque Rêve défendu résolu, `Insecte` allumé aussi à chaque Production d'un Nid défendu ; pion **Chant** (`H`) glissant son Rêve dès qu'il ne reste aucune mobile active sur son rang ; **Repousse** au ménage (Tours 1–7) en frontière sur verso visuel sans texte (`[1]`, `[2]`, `[1+1]`, symétrie `[1, 1, 1+1, 1+1, 2]` par Peuple) sans bloquer le Sommeil ; fins anticipées Acte 2 **Sommeil** (`1–2` / `1–2–3`) et **Éveil « La Forêt tient »** (Tours 5–7 : `≥ A + 1` Gardiens en piste ET marqueur de Tour resté droit) ; **8 Verbes du Cœur** (`Refroidir`, `Altérer`, `Reculer`, `Étouffer`, `Semer au sac`, `Glisser un Rêve`, `Relever`, `Redresser`).
- **Catalogue actif Mode 4 (`engine/effects/{gardiens,reves,nids}_v7_0.py`)** : 30 emplacements `ACTIVE_VERIFIED` (`G1..G15`, `R1..R10`, `M1..M5`), `30/30` témoins exécutables (`tests/test_canon_v7_0_witnesses.py`), `18/18` invariants miroirs (`tests/test_v7_0_invariants.py`), audit `197` assises `0` erreur (`12` Twists `6` Forts `2K3` + `6` Légers `C6`, `2` Lois `R7/R8`).
- **Archives sanctuarisées** : `v6.5.0` (`contracts/v6_5_socle_locks.sha256`, consultable en lecture seule dans le Studio), `v6.4.0` (`archive/v6.4.0-socle-final`, `archive/effects_v6_4/`, `contracts/v6_4_socle_locks.sha256`), `v6.3.2` (`archive/v6.3.2-panel-passe1`), `v6.2.0` (`archive/v6.2.0-socle-canon0`, `contracts/v6_2_socle_locks.sha256`).

## Arborescence du dépôt
- `README.md` : vue d'ensemble de l'architecture duale, démarrage rapide et cartographie du laboratoire
- `docs/` : Amazonia Doc Studio intégré (`index.html` compatible `file://`/HTTPS, `AMAZONIA_STUDIO_CONTEXT.md`, `sources_v7/{regles_v7.md,tuiles_v7.md}`, `data/*_v7_0.*`, `data/livret_v6_0.js`, `data/amazonia_data_v6_0.js`, `explorer_v6_3.js`, `human_logger.html`)
- `engine/` : noyau déterministe scellé (`state.py`, `rng.py`, `primitives.py`, `core_engine.py`) et instrumentation télémétrique (`telemetry.py` : `TelemetryProtocol`, `TelemetrySummary`, `V74TelemetrySummary`, `audit_physical_table_state`)
- `engine/effects/` : catalogue stateless `@register_tile` actif (`gardiens_v7_0.py`, `reves_v7_0.py`, `nids_v7_0.py`)
- `bots/` : agents `B0`, `B1`, `B2`, `B3` calibrés (`b2_rollouts.py`, `bot_b3_rh.py`, mémoïsation déterministe `belief_and_ticks.py`, zéro fuite sous paravent, zéro biais « Tuiles à blanc ») et interrupteurs chirurgicaux `v7.4` (`surgical_switches.py`)
- `campaigns/` : `worker_main.py`, `stats_tools.py`, `digest_builder.py`, `reporting.py`, `referentiel_v74.py` (`I1..I11`, `22` ★), `paravent_coordination.py`, `strategic_agency.py`, `v70_reglette_comparison.py`, `modular_studies.py`, `designs.py`, `ockham_and_traces.py` et manifestes `campaigns/manifests/`
- `contracts/` : SSOT `v7.0` (`rules_canon_v7_0.json`, `physical_and_edge_invariants_v7_0.json`, `tiles_canon_v7_0.json`, `tiles_canon_v7_0.schema.json`), empreintes scellées (`kernel_locks.sha256`, `v7_0_socle_locks.sha256`, archives intactes `v6_5`/`v6_4`/`v6_2`), trajectoires gelées bit-à-bit (`reference_trajectories_v7.json`), `studio_rules_guards.json` et `core_state_api.md`
- `scripts_cloud/` : orchestration locale Cloud Build / Cloud Run Jobs / Cloud Batch / DuckDB et fuzzer PyPy (`fuzz_invariants.py`)
- `archive/` : archives `effects_v6_5/`, `effects_v6_4/`, `effects_v6_2/` et stock historique hors-exécution

## Architecture duale stricte
- **Runtime Simulation & Cloud (`engine/`, `bots/`, `campaigns/worker_main.py`)** :
  **PyPy 3.11 stdlib pure uniquement** — zéro dépendance tierce C++, zéro `numpy`/`scipy`.
- **Runtime Local & Analyse (`scripts/`, `scripts_cloud/`, `verify_lot.py`, `tests/`)** :
  **CPython 3.12 + DuckDB** via `uv run`.

## Loi martiale
1. **Mémoire de session** : Lire `STATUS.md` en début de session et le mettre à jour en fin de session.
2. **Scellement du noyau** : Le socle `v7.0` est scellé dans `contracts/kernel_locks.sha256` et `contracts/v7_0_socle_locks.sha256` (et les archives `v6_5`/`v6_4`/`v6_2` restent sanctuarisées). Interdiction absolue de modifier un fichier listé dans ces lockfiles sans approbation explicite de l'auteur.
3. **Porte de validation** : Exécuter `uv run python verify_lot.py` et obtenir **100 % vert** (`10/10` portes : SHA-256, AST, garde Zéro-API-LLM, cohérence SSOT Studio `docs/data/` ↔ simulateur, `tiles_canon_v7_0` + `audit_197`, scanner global anti-vestiges, `ruff`, `pyright`, `pytest`, fuzzer PyPy Modes 1, 2 & 4) avant de conclure toute tâche.
4. **Verrouillage Zéro Facturation API Gemini** : Interdiction stricte d'installer `google-genai` / `google-generativeai` / `vertexai`, de lire `GEMINI_API_KEY` ou d'effectuer le moindre appel HTTP vers une API LLM payante depuis un script Python. Toute interprétation passe exclusivement par Antigravity en local et par le dépôt manuel des fichiers `digest_*.json` dans Gemini web.
5. **Maintenance Amazonia Doc Studio (`docs/`)** : Maintenir la synchronisation stricte des artefacts dérivés `v7.0` (`scripts/build_studio_artifacts.py`, `livret_v6_0.js` `7.0.0`, `amazonia_data_v6_0.js`, `canon_v7_0_data.js`, `catalog_v7_0.json`, `spec_formelle_v7_0.json` + `studio_rules_guards.json`) via Node `vm` + `JSON.stringify` validé par `new vm.Script()`, en **UTF-8 sans BOM** (`\n`) et compatibilité statique `file://` / HTTPS, zéro jargon interne dans le livret joueur et conservation des `18` balises `data-inv="INV-01".."INV-18"`.
6. **Hygiène Git obligatoire** : Toujours démarrer chaque session par `git pull --ff-only origin main` avant toute lecture, édition ou exécution, et toujours terminer par un `git status` propre + `git push origin main` (après passage de `uv run python verify_lot.py` 100 % vert si du code ou le Studio a été modifié).
7. **Lancement de campagne en langage naturel** : Lorsque l'utilisateur décrit une hypothèse de tir en français, traduire son intention en manifeste `campaigns/<nom>.json` conforme au schéma de `campaigns/worker_main.py`, le sauvegarder, puis exécuter `uv run python run_campaign.py campaigns/<nom>.json`.
