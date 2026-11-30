---
name: code-lot
description: >-
  Code et valide un lot de tuiles du Canon v7.0 (30 emplacements) avec ses tests témoins :
  utiliser dès que l'auteur demande de coder ou d'ajuster des tuiles (Gardiens, Rêves, Nids).
---

# Skill `code-lot` — Usinage Stateless des Tuiles Canon `v7.0`

## Règle d'Économie de Contexte (Anti-Dérive)
Pour préserver une fenêtre de contexte chirurgicale, **ne lire que** :
1. `STATUS.md`, `.agents/rules/rule-effects.md` et `contracts/core_state_api.md`,
2. Les fiches JSON exactes des seuls emplacements du lot ciblé extraites de `contracts/tiles_canon_v7_0.json` (et `docs/sources_v7/tuiles_v7.md`).

Commande type d'extraction ciblée :
```bash
uv run python -c "import json; ct=json.load(open('contracts/tiles_canon_v7_0.json', encoding='utf-8'))['tuiles_ciblees']; slots=['G1','G2']; print(json.dumps({s: ct[s] for s in slots}, ensure_ascii=False, indent=2))"
```

---

## Protocole d'Exécution en 5 Étapes

### 1. Audit des Hooks & Respect du Noyau Scellé
- Vérifier pour chaque fiche que les hooks `HOOK_*` et primitives `prim_*` documentés dans `contracts/core_state_api.md` suffisent.
- **INTERDICTION ABSOLUE** de modifier un fichier listé dans `contracts/kernel_locks.sha256` sans accord explicite de l'auteur.
- Si un point d'accroche moteur manque réellement, lever explicitement :
  ```python
  raise NotImplementedError("NEEDS_KERNEL_HOOK: <slot_id>:<profile> requiert <détail exact>")
  ```

### 2. Implémentation Stateless (`engine/effects/*_v7_0.py`)
- Décorer chaque profil avec `@register_tile(slot_id, profile, hooks=(...))` (100 % stdlib PyPy 3.11, UTF-8 sans BOM, LF).
- **Zéro accès à `._buf`**, **zéro `import random`**, **zéro variable globale mutable** (vérifié par AST dans `verify_lot.py`).
- **Gouvernance unitaire** par `peuple_origine` (`state.cfg.seat_of_peuple(peuple_origine)`), avec option `"PASSER"` dès que l'effet est facultatif.
- **Zéro dette mémorielle (`mem_debt == 0`)** et **atomicité** : terminer l'effet avant d'émettre les signaux de la Piste-horloge.

### 3. Tests Unitaires Témoins (`tests/test_canon_v7_0_witnesses.py`)
- Vérifier chaque témoin des 30 tuiles `v7.0` (`G1..G15`, `R1..R10`, `M1..M5`) avec l'état avant/après, le respect strict de `GARDIEN_ALLOWED_ICONS` et le statut `"engine_sync_status": "ACTIVE_VERIFIED"`.

### 4. Fuzzer PyPy & Audit 197 Assises
- Vérifier l'exécution sans erreur dans `scripts_cloud/fuzz_invariants.py` (couvrant les 197 assises et les 3 profils de Réglette) et `scripts/audit_197.py`.

### 5. Porte de Validation, `STATUS.md` & Commit
1. Exécuter `uv run python verify_lot.py` et obtenir **100 % VERT**.
2. Consigner l'avancement dans `STATUS.md` puis créer un commit atomique.
