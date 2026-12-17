# GEMINI.md — Boussole `amazonia-sim-lab` (Cœur V9 scellé — Prêt pour l'Étape 5)

## Sources d'autorité uniques
1. **Livret humain scellé :** `docs/sources_v9/livret_regles_coeur.md`
2. **Contrat moteur scellé :** `docs/sources_v9/contrat_moteur_coeur.md`
3. **État d'avancement :** `STATUS.md`

## Garde-fous techniques
- **Noyau, Bots & Campagnes (`engine/`, `bots/`, `campaigns/`) :** 100 % bibliothèque standard compatible **PyPy 3.11** et **CPython 3.12+**.
- **Zéro facturation API LLM :** aucun SDK ou appel HTTP vers un modèle payant dans le code.
- **Validation obligatoire :** `uv run python verify_lot.py` (7/7 portes vertes) avant tout commit sur `main`.
- **Passe active :** Passe 3ter (`contracts/tiles_candidates_v9.json` `9.3ter` : 74 profils / 92 paires, `campaigns/passe_3ter.py`, `./scripts/run_passe_3ter_vm.sh`).
- **Archives historiques Git :** `origin/archive/socle-v9-0`, `origin/archive/etape3-sim-v92`, `origin/archive/etape4-tir-controle`.
