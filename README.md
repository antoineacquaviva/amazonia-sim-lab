# `amazonia-sim-lab` — Laboratoire de simulation *Amazonia : Dernier Rempart*

> **Agents IA & contributeurs :** commencez par lire [**`AGENTS.md`**](AGENTS.md) (architecture en 3 niveaux, garde-fous, règles de sobriété et table de routage) ainsi que [**`docs/HISTORIQUE_DEPUIS_V9_0.md`**](docs/HISTORIQUE_DEPUIS_V9_0.md).

Laboratoire déterministe (100 % bibliothèque standard Python / PyPy 3.11, zéro appel API LLM) adossé aux deux documents scellés à l'**Étape 4** (15 décembre 2026) et à la base **pré-v1.0 (`v1.0-rc5`)** :

- **Livret de règles humain (Sections 1 à 7 + 5 principes *Board Game Arena*) :** `docs/sources_v9/livret_regles_coeur.md`
- **Contrat moteur formel :** `docs/sources_v9/contrat_moteur_coeur.md`
- **Historique synthétique post-v9.0 :** `docs/HISTORIQUE_DEPUIS_V9_0.md`

## Architecture épurée

- `contracts/` : source unique canonique `tiles_v1_0_rc1.json` (**30 tuiles**, **15 frontières**, ordre universel des 6 Peuples).
- `engine/` : noyau déterministe `v1.0-rc5` (`assises.py`, `catalog.py`, `core.py`, `regles.py`, `rng.py`, `state.py`) couvrant les **197 cercles / 394 départs** (3 à 6 joueurs), les **2 niveaux de difficulté** (`NORMAL`, `DIFFICILE`), le Duo de construction par défaut, les fins anticipées (*Veillée des Racines* à cartouche unique & *Sommeil du Patron*), l'ordre automatique croissant, l'appariement CRN par jeton et l'audit systématique des invariants physiques.
- `bots/` : agents simulés étanches sans code par tuile (`beliefs.py`, `valuation.py`, `agents.py`, `search.py`, `panel.py`) exposant les profils canoniques `B0..B5`, bornes `C1`/`H1` et styles `STYLE_*` avec invariance chirale et rotationnelle stricte.
- `campaigns/` & `scripts/` : utilitaires statistiques (`stats.py`), capteurs causaux (`metrics_s3.py`), sondes pluri-tours et anatomie du Silence (`metrics_s4.py`), orchestrateur déterministe multi-workers (`runner_s5.py`) et lanceurs CLI/VM (`scripts/run_campagne_v1_0_rc1.py`, `scripts/run_campagne_v1_0_rc1_vm.sh`).
- `tests/` & `verify_lot.py` : portique de validation automatique en **7 portes**.
