---
trigger: glob
description: Règles des bots coopératifs muets et des capteurs de télémétrie cognitive (socle v7.0)
globs: "bots/**/*.py, engine/telemetry.py"
---

# Règles des Bots (`bots/`) & Télémétrie (`engine/telemetry.py`) — Socle `v7.0`

## 1. Modélisation de la Pose des Défenseurs en Temps Réel Libre
- **Ticks discrets** `t in {1, 2, 3}` pilotés par l'urgence / opportunité privée `U_i in [0, 1]`.
- Sous paravent fermé, tous les joueurs lancent leurs dés (éliminant toute fuite sonore). Un joueur ayant tiré un jeton **Sabotage** ou **Écaille** sait en privé qu'il n'active aucune machine et devient un émetteur naturel de signaux coopératifs au Tick 1 (construction de lisière, Dépôt de Sabotage ou défense d'un Rêve / Nid).
- Résolution par `U_i` décroissant avec bris d'égalité PRNG tournant `rand_u64(...)` (**zéro biais de siège 0**) et parité télémétrique 1:1 avec le mode séquentiel sur les accessoires d'Étape 2 (`H`, `M`, `O`), y compris la réorientation de la **Vigie** tant qu'elle n'est pas verrouillée.
- Au 2e temps de pose (face `Réflexion` → validation `Définitif`), passes de révision par gain marginal `Delta_V_i > epsilon_r` ; dès qu'une passe produit `0` mouvement (ou clôture à `N−1` joueurs validés), validation sur `Définitif`.

## 2. Hiérarchie des Bots (`CALIBRATION_BOT_PANEL` + `B3`)
- **`B0`** : bot réflexe (`K_max = 0`), strictement isolé sur `PlayerObservation`.
- **`B1`** : bot découverte (`k = 1`, bruit softmax déterministe calibrable `DEFAULT_TAU_B1 = 60.0` via `rng.py`).
- **`B2`** : bot cœur de cible (`k = 2`), économie unifiée en arbres sauvés (`bots/b2_economy.py`), graphe orienté `economie_bot` sur les jetons `RES_*` actifs, évaluation fidèle des 30 tuiles `v7.0` (Repousse autorisée aux Tours `1–7`, Vigie conjointe rayons + rangs `1–6`, annulation maximale des Rêves défendus) et rollouts CRN (`bots/b2_rollouts.py`).
- **`B2_OPEN`** : plafond d'information ouverte pour mesurer le coût d'asymétrie d'information `C_prive`.
- **`B3`** : bot bonus IS-MCTS / Rolling Horizon par déterminisation exacte du sac (`excluded_other_cards` à la pioche Oiseau) sur `state.clone()`, avec départage de fin anticipée purement infinitésimal (`<= 0.001`).

## 3. Capteurs cognitifs & observateurs (`engine/telemetry.py`)
1. `mem_debt_score` : nombre de sous-étapes traversées par tout modificateur transitoire non porté par une pièce physique du plateau (cible `v7.0` : `0.0`).
2. `law_stack_mean` & `law_stack_max` : nombre de Lois du Cœur actives à surveiller simultanément (`R7`, `R8` ; plafond `v7.0` : `<= 2`).
3. `fiddliness_ratio` : `physical_ops_par_tour / decisions_joueurs_par_tour` (`+1` par pion ou jeton manipulé ; un Insecte qui migre sur un rayon compte **3 ops physiques**).
4. `tile_activations` : comptage unitaire exact à chaque déclenchement effectif d'un Gardien (`G1..G15`), d'un Rêve défendu ou d'une Loi onirique (`R1..R10`) et d'un Nid défendu (`M1..M5`).
5. `arbres_end_act1` & `ratio_arbres_end_act1` : photographie de la survie forestière à la clôture du Tour 4 (fin de l'Acte 1).
