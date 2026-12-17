# État d'avancement — `amazonia-sim-lab`

- **Statut courant :** `ETAPE5_PASSE_4A_STUDIO_TRANCHER_PRET`
- **Date :** 17 décembre 2026
- **Branche :** `main`

## Jalons scellés
1. **Étapes 1 à 4 — Cœur V9 scellé :** `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` intangibles (`git diff` vide).
2. **Passe 3ter — Tir complet VM PyPy 3.11 (`61f5f86`, préservé intégralement) :**
   - Catalogue SSOT `9.3ter` (`contracts/tiles_candidates_v9.json`) : **30 tuiles, 74 profils**, **92 paires 2×2**, **13 profils continus** et clarifications scellées (`1B` à `8.7`).
   - Référentiel **10/10 portes**, Scanner 74/92, Vrais Catalogues Complets & 4 Piliers, Banc de Bifurcations VLP (`data/studio_metrics_v9.json`, digests et rapports préservés à l'octet près).
3. **Passe 4A — Refonte ergonomique du Studio V9 (`docs/`, `scripts/build_studio_v9.py`) :**
   - Contrat `docs/sources_v9/fichier_pont_temps_4a_studio_trancher.md`.
   - Nouvel onglet d'ouverture **`1. Trancher les 30 Tuiles`** (« Une tuile à la fois », 30 questions éditoriales, **Boussole d'Auteur** à 3 repères + 5 verdicts + 4 piles de facilité de choix, 4 états d'arbitrage `open`/`locked`/`rework`/`discarded`, carte cliquable des 30 tuiles, tableau de bord & export Markdown Gemini pour la Passe 4B).
   - Onglet 2 (*Explorateur des 15 Frontières*) épuré avec Boussole d'Auteur et matrices repliées par défaut ; Onglet 3 (*Simulateur de Table & Planche A4*) avec bloc `(f)` en français simple sans sigles bruts.
   - Bundle `docs/data/studio_bundle_v9.js` compilé avec `data/studio_metrics_v9.json` (`metrics_loaded: true`) et validé par `verify_lot.py` (`7/7` portes vertes).

## Commande de tir complet sur `amazonia-vm` (PyPy 3.11)
```bash
git pull --ff-only origin main && ./scripts/run_passe_3ter_vm.sh
```
