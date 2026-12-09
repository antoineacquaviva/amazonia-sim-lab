# Journal des Arbitrages d'Implémentation — Amazonia : Dernier Rempart `V8.1`

- **Objet** : Traçabilité exhaustive des **`6` arbitrages autonomes (`A1..A6`)** pris lors de l'implémentation de la norme scellée **`V8.1`** (*Cœur Ravageur & Épuré*, `schema_version = 8.1.0`), de sa validation qualité (`10/10` portes) et de l'exécution complète des campagnes sur les **`394` assises orientées (`197` paires chirales)**.
- **Sources de référence** : [`docs/sources_v8/regles_coeur_v8_1.md`](../sources_v8/regles_coeur_v8_1.md) & [`docs/sources_v8/referentiel_evaluation_v8_1.md`](../sources_v8/referentiel_evaluation_v8_1.md).
- **Rapport ludique pour l'auteur (zéro jargon technique)** : [`docs/rapports/synthese_auteur_v8_1_coeur_blanc.md`](synthese_auteur_v8_1_coeur_blanc.md).

---

## Récapitulatif synthétique

| ID | Décision retenue | Emplacement & preuves de vérification | Réversibilité |
| :--- | :--- | :--- | :--- |
| **`A1`** | `V8.1` devient le préréglage actif par défaut (`RULES_PRESET_V8_1 = "V8_1"`) ; l'archive `V8.0` reste **100 % préservée bit-à-bit** | `engine/state.py::GameConfig`, `contracts/*_v8_1.json`, `contracts/v8_1_socle_locks.sha256`, `contracts/v8_0_socle_locks.sha256`, `contracts/reference_trajectories_v8{,_1}.json` | Bascule en 1 paramètre (`rules_preset="V8_0"`) |
| **`A2`** | *Marche arrière* (`E`) : repli de l'Abatteuse vérifié côté bordure si parcelle survivante, recul + retour du jeton Altération en réserve au **point 5** (aucun recyclage intra-tour en Étape 4) | `engine/core_engine.py::resolve_single_machine_attack`, `tests/test_v8_1_invariants.py` | Isolé dans la branche `V8_1` de la résolution d'attaque |
| **`A3`** | Tirages bonus garantis Temps `1b`/`1c` : ignorer *Le Patron*, Sabotages et machines déjà en piste (écarter définitivement les rayons rasés) jusqu'à `1` (T1–T5) ou `2` (T6–T8) machines engagées à `max(2d6)`, ou sac vide | `engine/core_engine.py` (phase `1b`/`1c`), `tests/test_v8_1_invariants.py` | Paramétré par `rules_preset` |
| **`A4`** | Exécution 100 % locale `PyPy 3.11.17` découpée en shards avec checkpoints sur 2 vCPU (`0,00 €` Cloud, `0,00 €` API LLM), couvrant `394/394` assises + sondes § 6 | `campaigns/manifests/*_v8_1*.json`, `scripts/lancer_campagne_v8_1_blanc_ubuntu.sh`, `scripts/run_v8_1_contingency_probes.py` | Sans impact sur le code moteur |
| **`A5`** | Garde de terminaison sur impasse absolue d'Étape 2 (`100 %` des rayons rasés et toutes cases hors forêt `2/2` saturées) | `engine/core_engine.py` (`STEP_2_1_DEF1`, `STEP_2_2_DEF2`), `contracts/kernel_locks.sha256`, `tests/test_v8_1_invariants.py::test_v81_step2_impasse_all_rays_razed_terminates` | Vérifié par le fuzzer `1 000` parties PyPy |
| **`A6`** | Conservation de la priorité Pièges/Croc en Accalmie sous `V8.1` + garde Tour 8 sur Rêves neutres morts (`score_lisiere_marginal_trees`), avec les `5` adaptations § 5 des bots | `bots/b2_economy.py`, `bots/heuristic_engine.py`, `bots/belief_and_ticks.py`, `bots/b2_rollouts.py`, `bots/bot_b3_rh.py`, `bots/surgical_switches.py` | Réglage heuristique pur (n'altère pas les règles) |

---

## Détail des 6 arbitrages

### `A1` — Activation par défaut de `V8.1` (`8.1.0`) et sanctuarisation bit-à-bit de `V8.0`

- **Constat** : Les deux documents `V8.1` faisaient passer *Amazonia : Dernier Rempart* d'un Cœur à blanc clément (`75,4 %` en `V8.0`) à une épure cible à `50 %` (`7` coupes de règles, `0` Défenseur couché, Abatteuse `-1` Souche sans *Frappe à blanc*, Altération en *Marche arrière*, Rêves `2` places colonne `6`, suppression du *Nid joker*, Sabotages tous au *Campement*, tirages bonus continus à machines garanties).
- **Choix retenu** : Définir `RULES_PRESET_V8_1 = "V8_1"` comme `rules_preset` par défaut de [`GameConfig`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/engine/state.py), créer les contrats dédiés [`contracts/rules_canon_v8_1.json`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/contracts/rules_canon_v8_1.json), [`contracts/physical_and_edge_invariants_v8_1.json`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/contracts/physical_and_edge_invariants_v8_1.json) et [`contracts/tiles_canon_v8_1.json`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/contracts/tiles_canon_v8_1.json), scellés dans [`contracts/v8_1_socle_locks.sha256`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/contracts/v8_1_socle_locks.sha256) avec `32` trajectoires figées dans [`contracts/reference_trajectories_v8_1.json`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/contracts/reference_trajectories_v8_1.json), tout en conservant `V8_0` (`contracts/v8_0_socle_locks.sha256` et `contracts/reference_trajectories_v8.json`) ainsi que `v7.0`–`v6.2` strictement intacts.
- **Vérification** : `tests/test_v8_0_reference_fingerprints.py` (`32/32` trajectoires `V8.0` inchangées) + `tests/test_v8_1_reference_fingerprints.py` (`32/32` trajectoires `V8.1` gelées).

### `A2` — Séquence de la *Marche arrière* (`E`) et cycle de l'Altération

- **Constat** : En `V8.1`, un jeton d'Altération ne redirige plus la machine vers l'arrière pour *réduire* son jeton : il la fait attaquer **Derrière** à Seuil gravé normal (`+0`, ou *Sur place* à `+0` en bordure sans parcelle survivante derrière elle), recule la machine vers la bordure au point 5, et ne doit jamais être recyclé pendant l'Étape 4 pour envoûter une seconde machine dans le même tour.
- **Choix retenu** : Dans [`resolve_single_machine_attack`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/engine/core_engine.py), vérifier l'évacuation d'une parcelle survivante vers la bordure en cas de Percée non parée de l'Abatteuse, exécuter physiquement le recul (`verb_reculer`) au **point 5** (après résolution complète de l'attaque et après parade/piégeage éventuels), puis restituer le jeton d'Altération à `alteration_reserve` à la toute fin de l'attaque.
- **Vérification** : Cas ciblés de [`tests/test_v8_1_invariants.py`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/tests/test_v8_1_invariants.py) (`INV-01..INV-18` + télémétrie d'Étapes 4 et 5).

### `A3` — Tirages bonus garantis aux Temps `1b` / `1c`

- **Constat** : Aux Temps `1b` (Tours 1–5 : `1` machine bonus) et `1c` (Tours 6–8 : `2` machines bonus), l'auteur garantit l'engagement effectif de nouvelles machines en piste (au `max(2d6)`) tant que le sac contient encore des machines disponibles.
- **Choix retenu** : Dans [`engine/core_engine.py`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/engine/core_engine.py), itérer la pioche bonus en laissant de côté en défausse visible *Le Patron*, les Sabotages ou les machines déjà engagées sur le plateau, tout en écartant définitivement dans la boîte les jetons de rayons rasés tirés, jusqu'à engager effectivement `1` machine (T1–T5) ou `2` machines (T6–T8), ou jusqu'à épuisement complet des machines disponibles dans le sac. Un marqueur d'alerte télémétrique vérifie la stricte conformité sur `100 %` des tours.
- **Vérification** : Invariant `Temps 1b/1c exact` validé à `0` violation sur `100 %` des parties de la campagne et du fuzzer PyPy.

### `A4` — Orchestration locale multi-shards sur 2 vCPU (`0,00 €` Cloud · `0,00 €` API LLM)

- **Constat** : La VM disponible dispose de `2` cœurs physiques et d'un plafond dur de `600 s` par commande shell. Une exécution mono-commande complète sur `394` assises dépasse ce plafond pour la campagne maîtresse, l'étude paravents 5 régimes et la courbe de contingence à `6` sondes.
- **Choix retenu** : Découper chaque étude sur `PyPy 3.11.17` en shards indépendants (`--task-index / --task-count` avec `--checkpoint-every 30`) exécutés chacun sous `< 450 s`, puis fusionner en DuckDB (`--resume-run-id` ou `--merge-chunks`) à `0,00 €` de calcul Cloud et `0,00 €` d'API LLM.
- **Volume livré** : `4` campagnes complètes sur **`394/394` assises orientées (`197` paires chirales)** + tir de fumée préalable = **`45 876` parties complètes en Double Horizon (`> 46 800` avec le tir de fumée)**, toutes les synthèses Studio maintenues strictement `< 35 000` octets.

### `A5` — Terminaison garantie sur impasse extrême d'Étape 2

- **Constat** : Lors de l'audit du fuzzer PyPy `1 000` parties (`game_idx=12`, `3J`, `V8_1`, bot aléatoire `B0`), une table extrême atteignant le Tour 8 avec **`100 %` des `3` rayons rasés** et **`2/2` pions saturant le Campement** laissait le 3e joueur sans aucune case légale pour son 1er Défenseur en `STEP_2_1_DEF1` ; la boucle émettait un jeton `PASSER_IMPASSE` sans modifier l'état d'occupation du pion.
- **Choix retenu** : Court-circuiter immédiatement `if opts_1 == (("PASSER_IMPASSE",),): continue` en [`STEP_2_1_DEF1`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/engine/core_engine.py) et vérifier `not state.is_player_def2_definitif(s)` en [`STEP_2_2_DEF2`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/engine/core_engine.py), re-sceller [`contracts/kernel_locks.sha256`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/contracts/kernel_locks.sha256), ajouter le test de non-régression [`test_v81_step2_impasse_all_rays_razed_terminates`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/tests/test_v8_1_invariants.py) et revalider le fuzzer `1 000` parties à `0` non-terminaison.

### `A6` — Étalonnage mesuré des bots sur `V8.1-Blanc` (ablation négative rejetée)

- **Constat** : Les 5 adaptations heuristiques du § 5 du Référentiel V8.1 ont été implémentées dans [`bots/b2_economy.py`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/bots/b2_economy.py), [`bots/belief_and_ticks.py`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/bots/belief_and_ticks.py) et [`bots/heuristic_engine.py`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/bots/heuristic_engine.py). Au vu de la faible survie sur `V8.1-Blanc` (`~24–25 %`), nous avons testé si forcer l'Enracinement des Gardiens neutres avant les Pièges/Croc en Accalmie (ou pénaliser la construction des tuiles neutres) améliorait `B2`.
- **Constat d'ablation & décision** : Sous l'Abatteuse miroir `V8.1` (`-1` Souche par percée), presque aucune Souche ne survit jusqu'au Tour 8 (`1,34` par partie) ; forcer l'Enracinement de tuiles neutres en Accalmie a sacrifié `~5` parades de Piège/Croc par partie et fait chuter la survie `B2` de **`23,5 % → 16,86 %` (`-6,6 pts`)** tout en écrasant l'écart `B2 - B1`. Nous avons donc **rejeté cette sur-contrainte** et conservé la priorité naturelle Piège/Croc en Accalmie, en ne gardant que la protection triviale de Tour 8 dans [`score_lisiere_marginal_trees`](file:///home/antigravity/antoineacquaviva/amazonia-sim-lab/bots/b2_economy.py) (ne pas construire un Rêve neutre au Tour 8 alors qu'il entrera en colonne `6` après l'Étape 2 sans jamais pouvoir étouffer ni atteindre la colonne `1`).
- **Preuve** : `pytest` complet (`22/22` fichiers verts) + `B2 - B1 = +11,11 pts` sur `394` assises.
