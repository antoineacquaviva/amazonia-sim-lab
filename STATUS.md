# STATUS.md — État d'avancement `amazonia-sim-lab`

## Statut courant : `ETAPE5_PASSE_3B_MOTEUR_SCANNER_PRET` (16 décembre 2026)

- **Passe 3A livrée :**
  - **Alignement officiel (`engine/`, `bots/`) :** noms des 30 tuiles (`LOCKED_TILE_NAMES`), doubles bandeaux des 15 Gardiens (`LOCKED_GARDIEN_TRIGGERS`, bilan `10 PARADE / 9 FURTIVITE / 11 ENTRAIDE`, accueil sans collision sur les 197 tables), répartition des flèches de *Repousse* (`TILE_REPOUSSE_SPEC` : `2×[1], 2×[1+1], 1×[2]` par Gouverneur) et lecture dynamique via `TileSpec.repousse_motif`.
  - **Catalogue SSOT (`contracts/tiles_candidates_v9.json`, `schema_version: "9.3a"`) :** 4 Lots, 15 frontières, **30 tuiles et 71 profils candidats** (`85` paires 2×2), avec traçabilité dans `docs/sources_v9/fichier_pont_temps_3a_studio.md`.
  - **Compilateur & Studio visuel (`scripts/build_studio_v9.py`, `docs/`) :** bundle déterministe `docs/data/studio_bundle_v9.js` et application statique 4 onglets (Explorateur des 15 Frontières, Simulateur 394 tables & Planche A4, Établi d'Arbitrage d'Auteur `localStorage`, Livret Cœur V9), 100 % vanilla compatible `file://` et GitHub Pages.
  - **Portique (`verify_lot.py`, `tests/test_studio_catalog_v9.py`) :** 7/7 portes vertes.
- **Passe 3B livrée (`ETAPE5_PASSE_3B_MOTEUR_SCANNER_PRET`) :**
  - **Moteur & micro-règles (`engine/effects_v9.py`, `engine/core.py`, `engine/state.py`, `engine/tiles.py`) :** 71 `effect_key` V9 enregistrés et câblés, 3 micro-règles d'auteur scellées (`verb_glisser_saut`, pioche secrète `G1:B`, immunité Patron `G10:B`/`G14:C`), conservation fermée des 5 réserves, cloisonnement `PlayerObs` et `audit_invariants()`.
  - **Bots & croyances (`bots/agents.py`) :** `evaluate_mid_turn_state`, sélecteur universel `choose_tile_effect` sur clones, réflexes tactiques Étapes 2/3/4/5 et `reconstruct_belief_state` complets (parité stricte et symétrie `0.000 pt` préservées sur `BLANC`/`ETALON`).
  - **Scanner hybride & Studio (`campaigns/scanner_temps_3b.py`, `scripts/build_studio_v9.py`, `docs/studio_v9.js`, `scripts/run_scanner_3b_vm.sh`) :** mutualisation CRN exacte (71 profils + 85 duels / 15 frontières), rendu des métriques & matrices 2×2 dans le Studio, validation `--fast` Sandbox + lanceur PyPy VM prêt.
  - **Tests & portique (`tests/test_71_profiles_v9.py`, `verify_lot.py`) :** 71 témoins déterministes vérifiés, fuzzer élargi à 720 parties (500 socle + 220 multi-profils V9), `verify_lot.py` 7/7 vert et `referentiel --fast` 10/10 OK.
- **Prochaine étape :** exécuter `./scripts/run_scanner_3b_vm.sh` sous `pypy3` sur la VM dédiée (`amazonia-vm`) pour générer `data/studio_metrics_v9.json`, le digest et le rapport complet, puis préparer le Temps 4.

## Socle scellé Cœur V9 (15 décembre 2026)

- **Branche `main` refondue et épurée** sur le Cœur définitif d'*Amazonia : Dernier Rempart* (l'ancien socle V9.0 est intégralement archivé sur `origin/archive/socle-v9-0`).
- **Deux livrables normatifs scellés (intouchables) :**
  - `docs/sources_v9/livret_regles_coeur.md` (Sections 1 à 7 + 5 règles *Board Game Arena*, zéro sous-clause restrictive d'équilibrage).
  - `docs/sources_v9/contrat_moteur_coeur.md` (états, invariants, 8 verbes du Cœur + 2 verbes tuiles, automatismes `0 clic`).

## Repères étalons certifiés (10 416 parties, 394 tables, 0 défaut)
- **Découverte** (Face 1 `2-2-2-2-3`, pos. `1-2`) : **64,06 %** étalon (`60,15 %` blanc · `2,86` arrêts BGA/tour)
- **Normal** (Face 1 `2-2-2-2-3`, pos. `2-3`) : **59,06 %** étalon (`54,83 %` blanc · `3,05` arrêts BGA/tour)
- **Tendu** (Face 2 `1-1-3-3-3`, pos. `1-2`) : **61,23 %** étalon (`56,11 %` blanc · `2,65` arrêts BGA/tour)
- **Expert** (Face 2 `1-1-3-3-3`, pos. `2-3`) : **53,79 %** étalon (`47,50 %` blanc · `2,91` arrêts BGA/tour)
- **15 Gardiens à double déclencheur (6 cases, Normal Étalon)** : **58,74 %** (`10,41` tuiles bâties · `0,72 pt` amplitude Peuples · `3,64` arrêts BGA/tour)

## Consolidation pré-Étape 5 (15 décembre 2026)
- **Branches GitHub nettoyées** : branche unique `main` active + 5 étiquettes d'archive permanentes (`archive-*`).
- **Hooks modulaires Étape 5 (`engine/tiles.py`)** : 4 fenêtres (`GARDIEN_TRIGGER`, `REVE_ETOUFFE`, `REVE_GLISSE`, `NID_ECLOSION`), effets continus, choix forcés à `0 clic` et Double Horizon au Tour 7.
- **Bots optimisés (`bots/agents.py`)** : lecture locale des Gardiens, choix de cadence des doubles déclencheurs, accompagnement Rêves/Tambour (*Sommeil du Patron*), échelon `B1_5_OCCASIONNEL`, anticipation `B3/B4` normalisée par arbre et évaluateur universel d'options de tuiles, invariance stricte par Peuple (asymétrie chirale `0,000 pt`).
- **Référentiel complet 10/10 portes (`campaigns/referentiel.py`) & Banc modulaire A/B (`campaigns/modular_tiles.py`)** opérationnels sur `main`.
