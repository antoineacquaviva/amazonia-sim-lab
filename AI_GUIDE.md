# AI_GUIDE — Guide d'orientation & de sobriété IA (`amazonia-sim-lab`)

> **À lire en premier par tout agent IA.** Ce fichier évite toute exploration inutile du dépôt et fixe les règles de travail vers la **v1.0** d'*Amazonia : Dernier Rempart*.

## 1. Modèle d'architecture en 3 niveaux communicants (Cœur + 30 Tuiles)
Le projet sépare et synchronise trois couches sur l'ensemble du jeu :
- **Niveau 1 — Contrat moteur pur :** lois d'état, règles du Cœur, effets des 30 tuiles et équilibre mathématique (`engine/`, catalogue canonique des tuiles).
- **Niveau 2 — Procédure physique & BGA :** ergonomie matérielle sur table, fenêtres simultanées et automatismes à zéro clic sur *Board Game Arena* (compteurs de gestes et d'arrêts BGA dans `engine/`, interface du Studio GitHub Pages).
- **Niveau 3 — Formulation éditoriale :** Livret de règles humain et textes des 30 Grandes Cartes Joueur (`docs/sources_v9/` et textes du catalogue).

> **État actif du Cœur par défaut (`GameConfig`) :**
> - Le **Duo de construction** est activé par défaut (`build_wave2_only=True`, `build_end_of_turn=True`) : les tuiles `A_CONSTRUIRE` ne sont accessibles qu'en Vague 2 (hors `#23`) et s'achèvent en fin de tour après `5.A` aux Tours 1 à 6.
> - Tout arrêt anticipé applique le **Décompte final avec Repousse** (`build_triomphe_result` délègue à `compute_final_scoring`) ; `disable_triomphe=False` reste le défaut sur `GameConfig`, tandis que `campaigns/runner_s5.py` force `disable_triomphe=True` sur la campagne amont 7 tours (hors sonde de référence `P2`).
> - **Points d'entrée CRN (tirages couplés) :** condition d'arrêt dans `check_triomphe_outcome(state)` (`engine/regles.py`), catalogue/effets dans `contracts/tiles_v1_0_rc1.json` + `engine/core.py`, et exécution appariée via `simulate_game_sample` (`campaigns/metrics_s3.py`) — sans jamais introduire d'identifiant `#\d\d` dans `bots/`.

## 2. Règles strictes de gouvernance & de sobriété (Économie de jetons)
1. **Rôle de l'agent codeur = uniquement le « Comment » :** les décisions de game design (*Quoi & Pourquoi*) sont intégralement tranchées en amont avec l'auteur. Implémente exactement la spécification demandée sans inventer de règles ni de variantes non demandées.
2. **Zéro campagne massive dans la sandbox :** ne lance **jamais** de tir complet multi-milliers de parties dans l'environnement de développement (les campagnes PyPy tournent exclusivement sur la VM externe `amazonia-vm`). Pour valider ton travail, exécute uniquement :
   - `ruff check .` / `ruff format --check .` (et `pyright` si configuré)
   - `pytest`
   - `python3 verify_lot.py` (portique rapide de non-régression et d'invariants)
3. **Compatibilité stricte PyPy 3.11 :** le code de simulation (`engine/`, `bots/`, `campaigns/`) doit rester **100 % bibliothèque standard Python** (zéro dépendance externe C/NumPy).
4. **Invariance et symétrie miroir :** tout changement dans `bots/` doit préserver l'invariance stricte par Peuple (écart chiral/rotatif nul sur paires miroirs à graines appariées).

## 3. Table de routage rapide (Quoi lire / Quoi ignorer)

| Mission demandée | Fichiers à lire en priorité | Fichiers à IGNORER systématiquement |
| :--- | :--- | :--- |
| **Comprendre l'état actuel du jeu** | `AI_GUIDE.md`, `docs/HISTORIQUE_DEPUIS_V9_0.md`, specs actives dans `docs/sources_v9/` | `data/`, `**/studio_metrics*.json`, bundles compilés du Studio |
| **Modifier une règle du Cœur (Niveau 1/2)** | `engine/` (état, résolution d'un tour, invariants), `tests/`, `verify_lot.py` | Interface HTML/CSS du Studio, rapports `.md` dans `data/` |
| **Modifier une ou plusieurs des 30 Tuiles** | Source JSON/Python canonique du catalogue des 30 tuiles, handlers d'effets dans `engine/`, réflexes associés dans `bots/` | `**/studio_metrics*.json`, rapports historiques |
| **Faire évoluer les joueurs simulés / métriques** | `bots/`, capteurs dans `engine/`, script de campagne actif dans `campaigns/` | Assets front-end du Studio |
| **Mettre à jour le Studio visuel GitHub Pages** | Fichiers sources HTML/JS/CSS du Studio + script de synchronisation du catalogue | Moteur interne `bots/` et `data/rapports/` |

**Interdiction de lecture inutile :** Ne lis jamais `studio_metrics*.json`, les bundles de données générés ni les gros JSON de `data/` en entier dans ta fenêtre de contexte ; si tu dois vérifier leur schéma, inspecte uniquement le script Python qui les génère ou les 30 premières lignes.
