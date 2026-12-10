# Contexte Maître — Amazonia Doc Studio (`v9.0`)

Ce répertoire héberge **Amazonia Doc Studio** (`docs/index.html`), une application **100 % statique** (vanilla HTML + Tailwind CDN + JavaScript, zéro serveur requis, exécutable directement en `file://` et via GitHub Pages).

## 1. Chaîne SSOT (`contracts/` → `docs/data/` + `data/`)

La Source Unique de Vérité réside exclusivement dans `contracts/` :

- **Socle Cœur `v9.0` actif (`schema_version = 9.0.0`, Cœur V9 à blanc)** :
  1. `contracts/rules_canon_v9_0.json` : Règles du Cœur `v9.0` (`docs/sources_v9/regles_coeur_v9_0.md`), horloge en 7 tours portée par 6 tuiles Colonne recto-verso (*La fumée du cigare*, 0 Débordement), 1 dé permanent (2 dés pour `O`), 0 tirage bonus, retour direct au sac opaque sans défausse externe, *Le Patron* persistant dès le Tour 1 à double sanction (*Coupe rase* + démontage), Pose muette en 2 vagues simultanées définitives (Duel d'entrée seule pour `M`, Vigie ouvrant rayon + 2 frontières pour `O`), Sabotage commun par infiltration d'1 Défenseur saboteur dans le sac à l'Accalmie, 2 Pièges répulsifs exclusifs à `R`, *La Piste des Gardiens* à 3 déclencheurs × 2 emplacements (`Parade`, `Furtivité`, `Entraide`) + pion *Témoin d'Éveil*, passage unique `1 → 6`, 5 Verbes officiels et 4 Fenêtres de tuiles.
  2. `contracts/physical_and_edge_invariants_v9_0.json` : Registre des **18 invariants bloquants** (`INV-01` .. `INV-18`), ancrés dans `docs/data/livret_v6_0.js` (`data-inv="INV-XX"`).
  3. `contracts/tiles_canon_v9_0.json` (+ `tiles_canon_v9_0.schema.json`) : Catalogue des **30 tuiles neutres `V9.0-Blanc`** (déclencheur franc imprimé et versos *Repousse* `[1, 1, 1+1, 1+1, 2]` conservés, `0` texte Recto), auditées sur les **394 assises orientées** (`197` paires chirales de `3` à `6` joueurs).
  4. **Compilateur dérivé unique** (`scripts/build_studio_artifacts.py`) : génère les fichiers dérivés `v9.0` (`docs/data/canon_v9_0_data.js`, `docs/data/catalog_v9_0.json`, `docs/data/spec_formelle_v9_0.json`, `data/spec_bundle_v6_0.json`, `data/studio_lock.json`) ainsi que toutes les couches archives (`docs/data/*_v8_1.*`, `docs/data/*_v8_0.*`, `docs/data/*_v7_0.*`, `docs/data/*_v6_5.*`, `docs/data/*_v6_4.*`, `docs/data/*_v6_0.*`, `docs/data/panels_v6_3_data.js`).
- **Archives sanctuarisées en lecture seule** : `v8.1`, `v8.0`, `v7.0`, `v6.5`, `v6.4`, `v6.3 Passe 1`, `v6.2`.

## 2. Le Socle `v9.0` & les 18 Invariants (`INV-01` à `INV-18`)

- **Châssis scellé `P5_12233` (`BULLDOZER_P2_ABATTEUSE_P3`)** : 5 parcelles `1-2-2-3-3` (`11 × N` Arbres debout/Souches), **Dernier Rempart** dynamique à *Coupe rase*, dégâts hors Dernier Rempart en un seul geste (`aucune frappe sans effet`), *La fumée du cigare* en 6 tuiles Colonne évolutives (`1..2 Enfoncement→Incursion · 3..4 Incursion→Pilonnage · 5 Pilonnage→Revers · 6 Revers→Pilonnage`).
- **Séquence en 5 Étapes & Passage unique `1 → 6`** : Pioche secrète + dé unique (`2` dés pour `O`) + Vigie (`Étape 1`) → Pose muette définitive en deux vagues simultanées (`Étape 2`) → Constructions à 2 Défenseurs (`Étape 3`) → Engagement unique (Machines, Défenseurs saboteurs, Éclosion des Nids par *Pondre 1*) puis passage unique des colonnes `1 → 6` avec retour direct au sac opaque (`Étape 4`) → Fin directe fin Tour 7 sur les seules tuiles en *Repousse*, ou Accalmie (`≤ 1` action/Peuple : Saboteur au sac, Piège `R`, Enraciner Gardien incliné ou Nid actif), Bilan (*Le Sommeil du Patron* `R_rep ≥ o + 1` puis *L'Éveil de la Forêt* `G_rep ≥ A + 1` et `0` Percée, sans Nid), Ménage et bascule de la tuile Colonne la plus à gauche (`Étape 5`).
- **5 Verbes & 4 Fenêtres** (`Déclencheur`, `Rêve`, `Loi passive`, `Éclosion` ; *Reculer*, *Étouffer*, *Altérer*, *Glisser un Rêve*, *Pondre k*), contrôlés par `contracts/studio_rules_guards.json`.

## 3. Règles strictes d'édition et de test

1. **SSOT d'abord** : modifier `contracts/*_v9_0.json` puis exécuter `uv run python scripts/build_studio_artifacts.py`.
2. **Hygiène** : UTF-8 sans BOM (`\n` LF), zéro code de développement dans les textes destinés aux joueurs, zéro jargon interne dans le livret.
3. **Porte de validation** : `uv run python verify_lot.py` doit passer à **`10/10` portes vertes** (SHA-256 noyau/socle `v6.2`/`v6.4`/`v6.5`/`v7.0`/`v8.0`/`v8.1`/`v9.0`, AST, zéro API LLM, cohérence Studio `v9.0`, linter & audit `394` assises `v9.0`/`v8.1`/`v8.0` + archives `197` assises, scanner anti-vestiges & termes retirés, `ruff`, `pyright`, `pytest`, fuzzer PyPy `mem_debt == 0` et `0` violation `M11.1`).
