---
trigger: glob
description: Règles de maintenance d'Amazonia Doc Studio intégré dans docs/ (SSOT v7.0)
globs: "docs/**/*"
---

# Règles de Maintenance — Amazonia Doc Studio (`docs/`, SSOT `v7.0`)

Référentiel complet : `docs/AMAZONIA_STUDIO_CONTEXT.md`.

## 1. Source Unique de Vérité (`docs/sources_v7/` & `contracts/`) & Compilateur Dérivé Unique
- Le socle actif **`v7.0`** (`docs/sources_v7/regles_v7.md`, `docs/sources_v7/tuiles_v7.md`, `contracts/rules_canon_v7_0.json`, `contracts/physical_and_edge_invariants_v7_0.json` `INV-01..INV-18`, `contracts/tiles_canon_v7_0.json` validé par `contracts/tiles_canon_v7_0.schema.json`) est scellé dans `contracts/v7_0_socle_locks.sha256`.
- Les archives `v6.2`, `v6.4` et `v6.5` sont **sanctuarisées par empreinte SHA-256** (`v6_2_socle_locks.sha256`, `v6_4_socle_locks.sha256`, `v6_5_socle_locks.sha256`) et consultables en lecture seule dans l'Explorateur du Studio.
- **Interdiction absolue** d'éditer à la main les fichiers dérivés (`docs/data/amazonia_data_v6_0.js`, `docs/data/canon_v7_0_data.js`, `docs/data/catalog_v7_0.json`, `docs/data/spec_formelle_v7_0.json`, `data/spec_bundle_v6_0.json`, `data/studio_lock.json`).
- Après toute modification dans `docs/sources_v7/`, `contracts/` ou `docs/data/livret_v6_0.js`, exécuter impérativement :
  1. `uv run python scripts/build_canon_v7_0.py` (si `tuiles_v7.md` a changé)
  2. `uv run python scripts/build_studio_artifacts.py`
  3. `uv run python verify_lot.py` **100 % au vert**.

## 2. Sécurité JS & Encodage (`file://` et HTTPS)
- Le compilateur valide systématiquement tout fichier JS généré via Node `new vm.Script()` + exécution dans un contexte `vm` isolé.
- Écrire tous les fichiers en **UTF-8 sans BOM** avec fins de ligne `\n` (LF).
- Préserver le fonctionnement **SPA statique sans bundler** de `docs/index.html` (chemins relatifs `data/...`, compatible `file://` et HTTPS, ouverture par défaut sur `Canon v7.0`).
- Ne **jamais** laisser d'axe mort de châssis ou d'écart par défaut à l'ouverture (`0 écart` à l'ouverture, `Placement_Initial_Machines.defaultVal = "BULLDOZER_P2_ABATTEUSE_P3"` sur `P5_12233`).

## 3. Contraintes éditoriales du Livret Modulaire & Conservation des `INV-01..INV-18`
- **Interdiction absolue** de condenser ou réécrire le livret joueur (`docs/data/livret_v6_0.js`) sans conserver intégralement les 18 invariants `INV-01..INV-18` de `contracts/physical_and_edge_invariants_v7_0.json`.
- `tests/test_studio_render_and_guards.py` exige en mode bloquant la présence de chaque attribut HTML `data-inv="INV-01".."INV-18"` et de ses `assertions_livret` dans `#rulebook-article`.
- Zéro jargon technique, zéro code numérique d'étape et zéro vocabulaire retiré dans le livret joueur.

## 4. Audit 197 Assises & Scanner Global Anti-Vestiges (`verify_lot.py` + `scripts/audit_197.py`)
- Chaque tuile des 30 emplacements `v7.0` (`15G / 10R / 5N`, `28` pictogrammes, versos de **Repousse** sans texte `[1, 1, 1+1, 1+1, 2]` par Peuple) est vérifiée sur les **197 assises** :
  - étanchéité stricte des Insectes aux 10 tuiles touchant `I` (`G13..G15, R6, R10, M1..M5`),
  - autonomie `A = 0` sur `{H, E, I}` (`R1, R2, R6, R10, M4, M5`),
  - `>= 2` Twists sur `197/197` (`6` Forts `2K3` + `6` Légers `C6`) et `<= 2` Lois passives (`R7, R8`),
  - `>= A + 1` icônes de Gardiens constructibles distinctes sur `196/196` tables animales et `>= 2` leviers de Rêve dès qu'un Peuple onirique joue,
  - `mem_debt == 0`, `0` code numérique d'étape, `0` terme retiré dans `contracts/studio_rules_guards.json`.
