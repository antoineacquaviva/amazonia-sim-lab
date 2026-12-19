# GEMINI.md — Boussole `amazonia-sim-lab` (Cœur V9 scellé — Prêt pour l'Étape 5)

## Sources d'autorité uniques
1. **Guide IA & sobriété :** `AI_GUIDE.md`
2. **Historique synthétique post-v9.0 :** `docs/HISTORIQUE_DEPUIS_V9_0.md`
3. **Livret humain scellé :** `docs/sources_v9/livret_regles_coeur.md`
4. **Contrat moteur scellé :** `docs/sources_v9/contrat_moteur_coeur.md`
5. **État d'avancement :** `STATUS.md`

## Garde-fous techniques
- **Noyau, Bots & Campagnes (`engine/`, `bots/`, `campaigns/`) :** 100 % bibliothèque standard compatible **PyPy 3.11** et **CPython 3.12+**.
- **Zéro facturation API LLM :** aucun SDK ou appel HTTP vers un modèle payant dans le code.
- **Validation obligatoire :** `uv run python verify_lot.py` (7/7 portes vertes) avant tout commit sur `main`.
- **Campagne pré-v1.0 active :** Temps 4bis (`scripts/run_campagne_temps_4bis.py`, `data/rapports/rapport_verif_temps_4bis_candidat.md`, `data/digests_executifs/digest_temps_4bis_candidat.json`).
- **Archives historiques Git :** `origin/archive/socle-v9-0`, `origin/archive/etape3-sim-v92`, `origin/archive/etape4-tir-controle`, `archive-pre-v1-menage`.
