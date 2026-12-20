# État d'avancement — `amazonia-sim-lab`

- **Statut courant :** `ETAPE5_PASSE_4C_CATALOGUE_SCELLE_PRET_POUR_TIR_VM`
- **Date :** 18 décembre 2026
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
5. **Passe 4C — Catalogue Scellé V9 & Vérification Complète pré-Temps 5 (`9.4c-scelle`) :**
   - Contrat officiel `contracts/catalog_scelle_v9.json` (**30 tuiles**, **14 Twists**, **16 Briques**, **5 lois continues**, arbitrages d'auteur `M1:C` & `M4:A`) et Fichier-Pont `docs/sources_v9/fichier_pont_temps_4c_verif_catalogue_scelle.md`.
   - Campagne `campaigns/verif_catalogue_scelle.py` + `./scripts/run_verif_catalogue_vm.sh` (4 difficultés, 20 tables 3J, échelle B0..B4 / C1..C4 / doctrines S1..S6, horlogerie Temps 5 & bilan Souches/Flèches par Peuple, ablation Leave-One-Out des 30 tuiles).
   - Mise à jour Studio (`scripts/build_studio_v9.py`, `docs/`) : exposition de `sealed_catalog_v9` & `verif_catalogue_scelle`, boutons `Charger le Catalogue Scellé V9 (30 ★)` (Onglets 1 & 3) et encart vert forêt `Catalogue Scellé V9 — Bilan de Vérification Complet`.
6. **Lots 1 à 3 — Moteur v1.0-rc1 consolidé, Bots S2 & Campagne S3-S4-S5 :**
   - Micro-correctifs S2-E (`tile_bag_entries` vs `tile_activations`, `for_rooting`, pondération S2-E.2 Gardiens volontaires, `contracts/tiles_v1_0_rc1.json`).
   - Compteurs causaux exacts (`draws_*`, 10 issues Machine, grand livre palets, cycle de vie des projets, collisions/orphelins, `bga_pauses_by_tile`, `potential_repousse_score_at_triomphe`).
   - Sondes d'arbitrage `P1..P6`, pose révisable `revisable_wave2`, modules `campaigns/metrics_s3.py`, `campaigns/metrics_s4.py`, `campaigns/runner_s5.py` et runner VM `scripts/run_campagne_v1_0_rc1.py` (rapport brut JSON `< 200 Ko`, déterministe multi-workers).

## Commande de tir sur `amazonia-vm` (PyPy 3.11)
```bash
git pull --ff-only origin main && ./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
```

