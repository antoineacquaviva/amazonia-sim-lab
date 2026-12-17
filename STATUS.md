# État d'avancement — `amazonia-sim-lab`

- **Statut courant :** `ETAPE5_PASSE_4B_PRET_POUR_TIR_VM`
- **Date :** 17 décembre 2026
- **Branche :** `main`

## Jalons scellés
1. **Étapes 1 à 4 — Cœur V9 scellé :** `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` intangibles (`git diff` vide).
2. **Passe 3ter — Tir complet VM PyPy 3.11 (`61f5f86`, préservé sur disque avant le tir 4B) :**
   - Référentiel **10/10 portes**, Scanner 74/92, Vrais Catalogues Complets & 4 Piliers, Banc de Bifurcations VLP (`data/studio_metrics_v9.json`).
3. **Passe 4A — Studio V9 « Trancher les 30 Tuiles » (`docs/`, `scripts/build_studio_v9.py`) :**
   - Onglet d'ouverture **Boussole d'Auteur** à 3 repères + 5 verdicts + 4 piles, 4 états d'arbitrage et export Markdown Gemini.
4. **Passe 4B — Retouches scellées, scan exact 768 catalogues & Comparateur 4B (`9.4b`) :**
   - Fichier-Pont `docs/sources_v9/fichier_pont_temps_4b_selection_catalogues.md` & SSOT `9.4b` (`contracts/tiles_candidates_v9.json` : 74 profils, **12 profils continus** sans `R1:C`, retouches `G10:A`, `R8:B`, `R9:A`, `R1:C`, `M1:C`, `R6:A`).
   - Correctif d'invariance stricte de localité hors table sur 3J/4J/5J dans `bots/agents.py`.
   - Pipeline `campaigns/passe_4b.py` + `./scripts/run_passe_4b_vm.sh` (scan dédupliqué exact des **768 catalogues** du panel réouvert 21 + 9, sélection par `J` des **3 catalogues finalistes contrastés** et certification multi-doctrines / 4 difficultés).
   - Comparateur des 3 Catalogues Complets intégré dans l'Onglet 1 du Studio (`docs/` + `scripts/build_studio_v9.py`) avec bouton `Charger le cadre 4B (21 ★ + 9 ouvertes)`.

## Commande de tir complet sur `amazonia-vm` (PyPy 3.11)
```bash
git pull --ff-only origin main && ./scripts/run_passe_4b_vm.sh
```

