# STATUS.md — État d'Avancement `amazonia-sim-lab`

## Statut courant : `SOCLE_V9_0_COEUR_BLANC_FIGE` (Dépôt `V9.0` pur)

- **Version active unique** : Cœur `v9.0.0` (`RULES_PRESET_V9_0 = "V9_0"`), `3` à `6` joueurs, `394` assises orientées (`197` paires chirales), `7` tours et `5` étapes.
- **Noyau & Contrats SSOT scellés** :
  - `contracts/kernel_locks.sha256` : `engine/rng.py`, `engine/state.py` (`350/384` octets utilisés, `34 >= 32` octets libres, `mem_debt == 0`), `engine/primitives.py`, `engine/core_engine.py`.
  - `contracts/v9_0_socle_locks.sha256` : `contracts/rules_canon_v9_0.json`, `contracts/physical_and_edge_invariants_v9_0.json` (`18` invariants `INV-01..INV-18`), `contracts/tiles_canon_v9_0.json` (`30` emplacements neutres `COEUR_BLANC_V9_0`), `contracts/tiles_canon_v9_0.schema.json`.
  - `contracts/reference_trajectories_v9_0.json` : `32` trajectoires témoins figées bit-à-bit (`0` violation `M11.1`).
  - `data/spec_bundle_v9_0.json` : bundle d'exécution PyPy synchronisé octet pour octet avec les `3` contrats `v9.0`.
- **Validation qualité (`verify_lot.py`)** : `10/10` portes vertes (verrous SHA-256, AST stateless `engine/effects/`, garde Zéro-API-LLM, cohérence bundle `v9.0`, linter `30` tuiles + audit combinatoire `394` assises, garde lexicale `contracts/termes_retires.json`, `ruff`, `pyright`, `pytest`, fuzzer PyPy `1 000` parties).

## Capacités d'évaluation actives (`campaigns/` & `run_campaign.py`)
- **Référentiel d'Évaluation V9.0 (`campaigns/referentiel_v90.py`)** : Double Horizon T7 systématique, échelle `B0 < B1 < B2 <= B3`, postures `B_COURSE` et `B_PREPA`, `5` ablations chirurgicales CRN, `6` sondes causales `V9_S1..V9_S6` et dossier Pré-Chantier Tuiles (`3` déclencheurs *Parade* / *Furtivité* / *Entraide* × `2` places + bilan des `30` frontières `G1..M5`).
- **Coordination sous paravent (`campaigns/paravent_coordination.py`)** : comparatif apparié CRN des `5` régimes (`A`, `C1_SILO`, `C1_PUBLIC`, `C2`, `B`) et dossiers de parties-témoins jumelles.
- **Agentivité & Palette (`campaigns/strategic_agency.py`)** : scanner de palette dans l'instant (`delta == 0`) et clusters jumeaux à `7` boussoles stratégiques par siège.
- **Outillage modulaire Pré-Chantier Tuiles (`campaigns/modular_studies.py` & `modular_analytics.py`)** : protocoles CRN `SOLO_ISOLATED`, `LEAVE_ONE_OUT`, `SOLO_AND_ECOSYSTEM`, `EDGE_2X2`, `SUBSET` et `CUSTOM_VARIANTS` sur les `30` emplacements et `15` frontières.
- **Site statique (`docs/index.html`)** : coquille légère à deux onglets (*Livret de règles* et *Explorateur de tuiles*).

## Prochaines étapes
1. Finaliser la fusion de la branche `nettoyage/v9-only` sur `main` (Phase 7).
2. Exploiter les bilans `V9.0-Blanc` sur les `394` assises orientées pour calibrer et ouvrir le **Chantier des 30 Tuiles V9.0**.
