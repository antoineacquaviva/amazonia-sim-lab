# `amazonia-sim-lab` — Laboratoire de simulation *Amazonia : Dernier Rempart*

Laboratoire déterministe (100 % bibliothèque standard Python / PyPy 3.11, zéro appel API LLM) adossé aux deux documents scellés à l'**Étape 4** (15 décembre 2026) et au contrat d'exécution de la **Passe 4B** :

- **Livret de règles humain (Sections 1 à 7 + 5 principes *Board Game Arena*) :** `docs/sources_v9/livret_regles_coeur.md`
- **Contrat moteur formel :** `docs/sources_v9/contrat_moteur_coeur.md`
- **Fichier-Pont Passe 4B :** `docs/sources_v9/fichier_pont_temps_4b_selection_catalogues.md`

## Architecture épurée

- `engine/` : noyau déterministe scellé (`rng.py`, `assises.py`, `regles.py`, `tiles.py`, `effects_v9.py`, `state.py`, `core.py`) couvrant les **394 assises orientées** (3 à 6 joueurs), les **4 niveaux de difficulté matériels** (*Découverte, Normal, Tendu, Expert*), *La Piste des Gardiens* à **6 cases**, le pilote modulaire par phases, l'appariement CRN par jeton, l'ensemble des **30 tuiles / 74 profils candidats** (SSOT `9.4b`) et l'audit systématique des invariants physiques.
- `bots/` : équipes simulées étanches (`B0_HASARD`, `B1_MYOPE`, `B1_5_INTERMEDIAIRE`, `B2_BONNE_MUET`, `B3_EXCELLENTE_MUET`, `B4_EXCELLENTE_OUVERT`, régimes `C1/C2/C4` et doctrines `S0..S6`) avec évaluateur recalé aux 3 étages et invariance stricte hors table.
- `campaigns/` : `stats.py`, Référentiel à **10 portes** sur 197 grappes chirales (`referentiel.py`), Scanner 74 profils & 92 paires (`scanner_temps_3b.py`), Vrais Catalogues Complets & 4 Piliers (`experience_joueur_3ter.py`), Banc de Bifurcations VLP (`bifurcations.py`) et sélection exacte des 768 catalogues / 3 finalistes (`passe_4b.py`).
- `docs/` & `scripts/build_studio_v9.py` : Studio V9.4b hors ligne avec Comparateur des 3 Catalogues Complets.
- `tests/` & `verify_lot.py` : portique de validation automatique en **7 portes**.
