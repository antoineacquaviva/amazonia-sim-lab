# `amazonia-sim-lab` — Laboratoire de simulation *Amazonia : Dernier Rempart*

Laboratoire déterministe (100 % bibliothèque standard Python / PyPy 3.11, zéro appel API LLM) adossé aux deux documents scellés à l'**Étape 4** (15 décembre 2026) :

- **Livret de règles humain (Sections 1 à 7 + 5 principes *Board Game Arena*) :** `docs/sources_v9/livret_regles_coeur.md`
- **Contrat moteur formel :** `docs/sources_v9/contrat_moteur_coeur.md`

## Architecture épurée

- `engine/` : noyau déterministe scellé (`rng.py`, `assises.py`, `state.py`, `core.py`) couvrant les **394 assises orientées** (3 à 6 joueurs), les **4 niveaux de difficulté matériels** (*Découverte, Normal, Tendu, Expert*), *La Piste des Gardiens* à **6 cases** (2 par déclencheur, simple ou double déclencheur avec rabattement automatique), les **8 verbes officiels du Cœur** + **2 verbes réservés aux futures tuiles** (*Régénérer*, *Piéger*), et l'audit systématique des invariants physiques.
- `bots/` : équipes simulées sans fuite d'information (`B0_HASARD`, `B1_MYOPE`, `B2_BONNE_MUET`, `B3_EXCELLENTE_MUET`, `B4_EXCELLENTE_OUVERT`, régimes de coordination `C1/C2/C4` et doctrines `S0..S6`).
- `campaigns/` : campagnes de référence et bilans exécutifs.
- `tests/` & `verify_lot.py` : portique de validation automatique en 6 portes.
