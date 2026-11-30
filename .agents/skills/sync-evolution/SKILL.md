---
name: sync-evolution
description: >-
  Synchronise et met à jour le simulateur et Amazonia Doc Studio après une évolution d'auteur
  sur la SSOT v7.0 : utiliser dès que l'auteur modifie des règles, des invariants ou des textes
  de tuiles, ou demande de resynchroniser Studio et simulateur.
---

# Skill `sync-evolution` — Synchronisation SSOT `v7.0` (`docs/sources_v7/` & `contracts/` → Studio → Simulateur)

## 1. Mise à Jour de la Source Unique de Vérité (`docs/sources_v7/` & `contracts/`)
1. Mettre à jour exclusivement la source active `v7.0` concernée (les archives `v6.2`, `v6.4` et `v6.5` restent strictement sanctuarisées) :
   - Règles & constantes : `docs/sources_v7/regles_v7.md` et `contracts/rules_canon_v7_0.json` ;
   - Invariants matériels, cas limites et gouvernance : `contracts/physical_and_edge_invariants_v7_0.json` (`INV-01..INV-18`) ;
   - Catalogue des 30 tuiles `v7.0` : `docs/sources_v7/tuiles_v7.md`, puis régénérer `contracts/tiles_canon_v7_0.json` via `uv run python scripts/build_canon_v7_0.py`.
2. Recompiler **tous** les artefacts dérivés Studio en une seule commande :
   ```bash
   uv run python scripts/build_studio_artifacts.py
   ```
   Cette commande régénère automatiquement `docs/data/amazonia_data_v6_0.js`, `docs/data/canon_v7_0_data.js` (validés par Node `new vm.Script()`), `docs/data/catalog_v7_0.json`, `docs/data/spec_formelle_v7_0.json`, `data/spec_bundle_v6_0.json` et `data/studio_lock.json`.

## 2. Diagnostic des Écarts & Respect des Verrous SHA-256
1. Examiner `git diff contracts/ data/spec_bundle_v6_0.json` et résumer en français clair les règles ou tuiles modifiées.
2. **Verrous SHA-256 (`contracts/kernel_locks.sha256` & `contracts/v7_0_socle_locks.sha256`)** :
   - **Interdiction absolue** de modifier un fichier scellé sans accord explicite de l'auteur.
   - Si l'auteur approuve explicitement l'évolution du socle `v7.0`, resceller uniquement `kernel_locks.sha256` et/ou `v7_0_socle_locks.sha256` sans jamais toucher aux archives `v6_2`/`v6_4`/`v6_5`.
3. Si le livret joueur (`docs/data/livret_v6_0.js`) est modifié, vérifier le maintien intégral des 18 attributs `data-inv="INV-01".."INV-18"` et de leurs `assertions_livret`.

## 3. Validation & Journal
1. Exécuter `uv run python verify_lot.py` et obtenir **100 % au vert** (`10/10` portes).
2. Consigner la synchronisation dans `STATUS.md`.
