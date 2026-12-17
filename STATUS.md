# État d'avancement — `amazonia-sim-lab`

- **Statut courant :** `ETAPE5_PASSE_3TER_AUDIT_EXPERIENCE_PRET`
- **Date :** 17 décembre 2026
- **Branche :** `main`

## Jalons scellés
1. **Étapes 1 à 4 — Cœur V9 scellé :** `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` intangibles (`git diff` vide).
2. **Passe 3ter prête pour tir VM PyPy 3.11 :**
   - Catalogue SSOT `9.3ter` (`contracts/tiles_candidates_v9.json`) : **30 tuiles, 74 profils** (dont `M3:C`, `R10:C`, `M5:C` à 0 clic BGA), **92 paires 2×2**, **13 profils continus** et clarifications scellées (`1B` à `8.7`).
   - Correctifs moteur/fidélité/invariants/chiralité/rotation traités et vérifiés (`0` commentaire `# AUDIT` dans le code Python).
   - Factorisation (`engine/regles.py`, `campaigns/stats.py`), pilote modulaire par phases reprenables, appariement CRN par jeton (`cle_jeton`) et optimisations JIT PyPy.
   - Recalage des bots aux 3 étages (`bots/agents.py`) et Référentiel à **10 portes** sur 197 grappes chirales (`campaigns/referentiel.py`, `10/10` en `--fast`).
   - Chaîne unifiée `campaigns/passe_3ter.py` : Référentiel 10/10 + Volet 1 Scanner 74/92 (`scanner_temps_3b.py`) + Volet 2 Catalogues Complets & 4 Piliers Expérience Joueur (`experience_joueur_3ter.py`) + Volet 3 Banc de Bifurcations VLP (`bifurcations.py`) + compilation Studio V9.3ter (`docs/`).
   - Portique `verify_lot.py` à **7/7 portes vertes** (avec et sans `data/studio_metrics_v9.json`).

## Commande de tir complet sur `amazonia-vm` (PyPy 3.11)
```bash
git pull --ff-only origin main && ./scripts/run_passe_3ter_vm.sh
```
