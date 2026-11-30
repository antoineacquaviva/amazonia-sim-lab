---
trigger: glob
description: Règles d'usinage stateless des effets de tuiles v7.0 et tests témoins
globs: "engine/effects/**/*.py, tests/test_canon_v7_0_witnesses.py"
---

# Règles des Effets (`engine/effects/*_v7_0.py`) & Témoins (`tests/test_canon_v7_0_witnesses.py`)

## 1. Catalogue actif Mode 4 (`v7.0`)
- Les 30 emplacements `v7.0` (`G1..G15`, `R1..R10`, `M1..M5`) sont enregistrés via `@register_tile(slot_id, profile, hooks=(...))` dans `gardiens_v7_0.py`, `reves_v7_0.py` et `nids_v7_0.py`.
- Utiliser **exclusivement** les méthodes publiques documentées dans `contracts/core_state_api.md`.

## 2. Interdictions strictes (vérifiées par AST dans `verify_lot.py`)
- Interdiction d'accéder à l'attribut `_buf` de `GameState`.
- Interdiction d'importer `random`.
- Interdiction de créer des variables globales mutables (hors constantes `UPPER_CASE` immuables et décorateurs `@register_tile`).

## 3. Contraintes métier des effets `v7.0`
- **Gouvernance unitaire** par `peuple_origine` : toujours inclure l'option `PASSER` dès qu'un effet est facultatif (*« vous pouvez »*).
- **Verso Repousse universel sans texte** : une tuile retournée en **Repousse** au ménage (Tours `1–7`) devient inerte en frontière (`is_repousse_tile`) et régénère ses `[1]`, `[2]` ou `[1+1]` Souches au décompte final sans bloquer le Sommeil.
- **Atomicité & Piste-horloge** : exécuter complètement l'effet avant d'émettre les signaux de la Piste-horloge (`Sabotage · Rêve · Insecte | Piégeage · Parade · Alerte`).
- **Escalade obligatoire** : si un hook du noyau manque, lever immédiatement :
  `raise NotImplementedError("NEEDS_KERNEL_HOOK: <détail>")`

## 4. Tests unitaires témoins
- Chaque tuile `v7.0` possède son test témoin déterministe dans `tests/test_canon_v7_0_witnesses.py` (en respectant strictement `GARDIEN_ALLOWED_ICONS` et les cas limites consolidés).
