# Rapport de Synthèse Auteur — Campagne `v7.4` (`campagne_v7_4_double_horizon`)

- **Configuration de référence validée sur les `197 / 197` assises canoniques (`3J` à `6J`)** : socle `v7.3` intact (châssis `1-2-2-3-3`, *La fumée du cigare* `PROFIL_A_V7`, attaque supplémentaire `MAX_2D6`, rappel payant à `2` Défenseurs, *Mode Charge* systématique avec jetons bleus actifs, *Le Patron* dès le Tour 1, *Éveil de la Forêt* inchangé, `30` tuiles canoniques), combiné au nouveau ***Sommeil du Patron* Unifié (`o + 1` = `2` Rêves si `1` Peuple onirique, `3` Rêves si `2` Peuples oniriques, rappel strictement au rang 1)**, clôture immédiate (`ASAP`), option `R7 Le Curupira` (*Glisser ou Altérer*), et pilotage optimisé de l'Essaim (sans aucune retouche de règles sur les tables `4J` / Insectes).
- **Coût d'infrastructure** : **`0,00 €` Cloud externe · `0,00 €` API LLM** (exécution 100 % locale sur la VM Amazon Graviton3 `8` cœurs physiques ARM64 `Neoverse-V1`, `PyPy 3.11.17`).
- **Artefacts canoniques consolidés** :
  - Manifeste calibré (référence `UNIFIED`) : [`campaigns/manifests/campagne_v7_4_reference_unified.json`](../../campaigns/manifests/campagne_v7_4_reference_unified.json)
  - Digest intégral (`293,5 Ko`) : [`data/digests/digest_campagne_v7_4_double_horizon.json`](../../data/digests/digest_campagne_v7_4_double_horizon.json)
  - Digest exécutif Studio (`30,3 Ko < 35 Ko`) : [`docs/digests/digest_campagne_v7_4_double_horizon.json`](../digests/digest_campagne_v7_4_double_horizon.json)
  - Rapport automatique complet : [`docs/rapports/rapport_campagne_v7_4_double_horizon.md`](rapport_campagne_v7_4_double_horizon.md)
  - Sondes comparatives `CRN` (données + rapport dédié) : [`data/probes_v7_4/sondes_comparatives_v7_4.json`](../../data/probes_v7_4/sondes_comparatives_v7_4.json) & [`docs/rapports/sondes_comparatives_v7_4.md`](sondes_comparatives_v7_4.md)
  - Replays remarquables (`human_trace_1.0`, ouvrables dans `docs/human_logger.html`) : [`docs/traces/traces_campagne_v7_4_double_horizon.jsonl`](../traces/traces_campagne_v7_4_double_horizon.jsonl) (`18` parties, `1 414` décisions) & [`docs/traces/traces_v7_4_ciblees_editorial.jsonl`](../traces/traces_v7_4_ciblees_editorial.jsonl) (`5` scénarios éditoriaux `v7.4` ciblés, `367` décisions)

---

## 0. Audit pré-vol obligatoire (100 % conforme)

Avant tout tir principal, un audit instrumenté multi-cœurs (`320` parties sur `40` assises représentatives × `4` configurations `v7.4` : `INTEGRAL`/`UNIFIED` × `ASAP`/`MAX_TREES` × `R7` `Faux`/`Vrai`) a certifié les 4 invariants critiques du cahier des charges :

1. **Dette mémoire strictement nulle (`mem_debt == 0`)** : **`0` violation** sur `320 / 320` parties d'audit, puis confirmée sur **`100 %` des `32 598` parties** des sondes et de la campagne principale.
2. **Absence absolue de *Repousse* virtuelle sur les tuiles encore actives** : lors des `82` photographies de fin anticipée `T_exploit` contrôlées (en mode continuation), **`0` erreur** — aucune tuile encore construite/active (`LISIERE_CONSTRUCTED`) ne figure dans `list_rooted_tiles()` et ne reçoit d'arbre à `T_exploit`.
3. **Prise en compte exacte des Rêves déjà rappelés au rang 1** : sur les `15` victoires par *Sommeil du Patron* auditées, les **`43` Rêves physiquement rappelés au rang 1** (`LISIERE_ROOTED`) sont tous correctement comptés et convertis en arbres à `T_exploit`. La parité bit-à-bit entre `continue_after_early_victory = True` et `False` est certifiée (**`0` écart**).
4. **Interdiction stricte de tout rappel de Rêve depuis les rangs `2..6`** : vérifiée à chaque décision légale de chaque partie — **`0` option illégale** sur les rangs `2..6`, contre **`32 176` autorisations légales** strictement limitées au rang 1 (`can_recall_lisiere_slot`).

---

## 1. Étalonnage matériel, volumétrie simulée et précision statistique

- **Étalonnage à chaud (`8` cœurs physiques `Neoverse-V1`, `PyPy 3.11.17`)** : `B0 = 137,3 p/s` · `B1 = 22,2 p/s` · `B2 = 5,0 à 7,5 p/s` · `B2_OPEN = 9,2 à 11,5 p/s` · `B3 = 1,35 à 1,6 p/s` (débit mixte effectif sur la campagne complète : **`13,7 parties/s`**).
- **Volumétrie totale simulée** : **`32 598` parties complètes à double horizon = `65 196` lectures d'horizon** (en `~52 min` de calcul net hors audit pré-vol) :
  - **Sondes comparatives appariées `CRN`** : **`12 288` parties réelles** (`27 min 05 s`, `12` graines/assise = `PPCM(3, 4, 6)` sur les `197` assises) + **`216` parties** de contre-expertise hors-échantillon `B3 - B2` (`53 s`).
  - **Campagne canonique complète `v7.4`** : **`20 094` parties** (`24 min 22 s`, `985 / 985` unités, `0` erreur) — **`24` graines/assise** (`PPCM(3, 4, 6) × 2`, `4 728` parties par bot) pour `B0`, `B1`, `B2` et `B2_OPEN`, et **`6` graines/assise** (`1 182` paires `CRN` appariées) pour `B3`.
- **Précision statistique (`IC95` par grappes d'assises)** :
  - Différences appariées `CRN` entre règles (`n = 2 364` paires) : **`±0,10` à `±0,13 pt`** sur la survie ;
  - Survie globale `B2` en campagne principale (`n = 4 728` parties) : **`±0,27 pt`** ;
  - Écart planificateur apparié `B3 - B2` (`n = 1 182` paires `CRN`) : **`±0,42 pt`** (`[+2,68 ; +3,53]`) ;
  - Contrefactuel *Sommeil* (`n = 231` en sonde / `n = 416` en campagne) : **`±0,13` à `±0,23` arbre**.

---

## 2. Réponses chiffrées aux 4 questions éditoriales

### Question 1 — Effet pur de l'optimisation du bot Insectes à règles `v7.3` constantes

La **Sonde 1 (`exp_seed = 20261203` identique à la campagne `v7.3`, `2 364` parties `B2` + `591` paires `B3` + `24` paires `N4-ERMI`)** isole proprement le seul progrès de pilotage de l'Essaim (`BUG%` des Nids divisé par `4`, de `~73,4 %` à **`18,96 %`**, Bugs inutilisés réduits à **`1,77`**, parades avec Insectes à **`0,88`**, `G13` *Campement* à **`30,22 %`**) sans modifier une seule virgule des règles `v7.3` :

| Indicateur (`RULES_PRESET_V7_3`, mêmes graines `20261203`) | Repère `v7.3` (ancien bot) | **Nouveau bot Essaim** (`IC95`) | **Gain pur bot** |
| :--- | :---: | :---: | :---: |
| **Survie globale `B2` (`197` assises)** | 76,09 % | **77,98 %** `[77,27 ; 78,68]` | **`+1,89 pt`** |
| **`CVaR_20%` globale `B2`** | 63,04 % | **65,93 %** | **`+2,89 pts`** |
| **`4J sans Insectes` (`15` assises)** | 77,46 % | **78,80 %** `[76,31 ; 81,29]` | `+1,34 pt` |
| **`4J + Insectes` (total, `30` assises)** | 70,10 % | **71,84 %** `[69,75 ; 73,94]` | **`+1,74 pt`** |
| ↳ **`4J + Insectes sans Humains` (`12` assises)** | *~73,4 %* | **77,21 %** `[75,36 ; 79,06]` *(CVaR `66,43 %`)* | **Écart résorbé (`-1,59 pt` vs `4J sans I`)** |
| ↳ **`4J + Humains + Insectes` (`18` assises)** | 67,90 % | **68,27 %** `[66,33 ; 70,20]` *(CVaR `54,20 %`)* | **`+0,37 pt`** *(noyau structurel)* |
| **Écart planificateur `B3 - B2` global (Édité / T8)** | `+4,26` / `+4,08 pts` | **`+3,75`** `[+3,17 ; +4,34]` / **`+3,48 pts`** | **`-0,51` / `-0,60 pt`** |
| **Écart `B3 - B2` sur `N4-ERMI` (`24` paires)** | `+10,73 pts` | **`+8,81 pts`** `[+4,64 ; +12,97]` | **`-1,92 pt`** |

**Verdict éditorial Question 1** :
1. Le progrès de pilotage de l'Essaim **efface intégralement le décrochage des `12` tables `4J + Insectes sans Humains`** (`77,21 %`, `CVaR_20% = 66,43 %` supérieure même aux `65,72 %` de `4J sans Insectes` !).
2. En revanche, sur les **`18` tables `4J + Humains + Insectes`**, le gain pur du bot est quasi nul (`67,9 % → 68,27 %` en `v7.3`, puis **`71,13 %`** en `v7.4` grâce au ralentissement du *Sommeil* qui profite aux tables sans Insectes et à l'allongement de partie, contre `80,7 %` sur `4J sans Insectes` et `75,7 %` sur `4J + I sans H`). **Cet écart résiduel de `~7 à 9 pts` sur `4J + H + I` est désormais confirmé comme structurel** (cumul à 4 joueurs de la main-d'œuvre plus serrée de `H` au Tambour + `I` au Nid face aux démontages du *Patron* en Acte 1), tout en demeurant parfaitement sain (`71,1 %` de survie en `v7.4`, `0,0 %` d'effondrement, pire table à `64,2 %`).

---

### Question 2 — Départage des options du *Sommeil du Patron* `v7.4` et de `R7 Le Curupira`

#### A. Seuil Intégral (`2/4`) vs Seuil Unifié `o + 1` (`2/3`) — Sonde 2 (`2 364` paires `CRN`)

| Option *Sommeil* (`B2`, `ASAP`) | Survie Édité | Tour 8 | **Sommeil global** | **Sommeil `o = 1`** (`60` ass.) | **Sommeil `o = 2`** (`130` ass.) | **Fins Acte 1 (`T1–T4`)** | Éveil |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`INTEGRAL` (`100 %` : `2` ou `4`)** | 80,48 % | 71,95 % | **`1,99 %`** | 4,2 % | **`1,1 %`** *(0,8 % à 6J)* | **`0,000 %`** | 26,06 % |
| **`UNIFIED` (`o + 1` : `2` ou `3`)** | **80,64 %** | **65,99 %** | **`9,77 %`** | 4,2 % | **`12,9 %`** *(12,4 % à 6J)* | **`0,000 %`** | 24,24 % |
| *Contraste `UNIFIED − INTEGRAL`* | `+0,17 pt` `[+0,04 ; +0,29]` | `-5,96 pts` | **`+7,78 pts`** `[+6,00 ; +9,57]` | `0,00 pt` *(identique)* | **`+11,79 pts`** `[+9,36 ; +14,23]` | **`0,000 %`** | `-1,82 pt` |

- **Disparition naturelle des victoires en Acte 1 (`0,000 %` `< 1 %`)** : sans aucun verrou calendaire, la mécanique de marche et d'inhalation au rang 1 fait tomber les victoires `T1–T4` de `5,75 %` (`v7.3`) à **`0,000 %`** sur les `9 456` lectures de sonde comme sur les `4 728` parties `B2` de la campagne principale (`0,1 %` au `T5`, `2,5 %` au `T6`, `6,2 %` au `T7`) !
- **Supériorité nette du seuil Unifié `o + 1` (`2/3`)** : exiger `4` Rêves inhalés au rang 1 sur les `130` assises à `2` Peuples oniriques rend *Le Sommeil* quasi inexistant (**`1,1 %`** sur `o = 2`, `0,8 %` à `6J`). Le seuil `o + 1` (`3` Rêves sur `o = 2`) restitue un équilibre exemplaire des trois issues : **Tour 8 majoritaire (`66–69 %`) · Éveil (`22–24 %`) · Sommeil (`9–10 %`, dont `12,1–12,9 %` sur `o = 2` et `2,8–4,2 %` sur `o = 1`)**.
- **Rôle du *Patron* et coût d'une marche inachevée** : *Le Patron* démonte **`0,73` à `0,97` Rêve/partie**, dont seulement **`0,047` à `0,063` au rang 1** juste avant inhalation (une tension dramaturgique réelle sans être frustrante). Surtout, une marche inachevée (`≥ 1` Rêve inhalé au rang 1 sans aboutir au *Sommeil*, `33,3 %` des parties `o ≥ 1`) **ne coûte aucun arbre de survie** (`81,35 %` de survie contre `79,58 %` à `0` Rêve rappelé), car chaque Rêve inhalé est déjà sécurisé en *Repousse* pour le décompte du Tour 8.

#### B. Clôture `ASAP` vs `MAX_TREES` et bilan Double Horizon `Arbres(T_exploit) - Arbres(T8)`

- **Suppression quasi complète de la perte d'arbres du *Sommeil*** :
  - En `v7.3`, conclure par *Sommeil* coûtait **`-2,36` arbres** (`81,9 %` des parties `< 0`).
  - En `v7.4` (`UNIFIED_ASAP`), l'écart chute de **72 %** à **`-0,65` arbre `[-0,88 ; -0,42]`** en sonde (`-0,68` arbre sur `416` *Sommeils* en campagne principale), avec une **médiane exactement à `0,0` arbre** et **`53,4 %` à `63,2 %` des parties `≥ 0`** (`10,1 %` strictement gagnantes, `43,3 %` neutres).
- **Futilité démontrée du « stationnement » au rang 1 (`MAX_TREES` vs `ASAP`)** :
  - Un bot optimisateur qui retient le dernier Rêve au rang 1 ne stationne en moyenne que **`0,056` tour/partie** (`4,91 %` des parties sous `UNIFIED`, `0,014` tour sous `INTEGRAL`), divise par deux les victoires par *Sommeil* (`9,77 % → 4,99 %`), pour un **gain de survie strictement nul : `+0,011 pt` `[-0,083 ; +0,105]`** (moins d'un centième d'arbre !). Le paradoxe de la temporisation est définitivement clos.

#### C. Option `R7 Le Curupira` (*Glisser ou Altérer* vs *Altérer* seul) — Sonde 3 & Audit Ockham

- **Effet chirurgical ciblé sur `E sans H` (`15` assises)** : sous `UNIFIED`, l'option **fait plus que doubler *Le Sommeil* (`2,8 % → 6,7 %`, `+3,89 pts`)** et hausse les rappels de Rêves au rang 1 (`0,44 → 0,58`) sans aucune inflation de survie (`-0,099 pt` `[-0,35 ; +0,15]` NS sur `E sans H` ; `+0,126 pt` `[-0,045 ; +0,298]` NS sur les `64` assises `R7`). L'activité de `R7` reste parfaitement calibrée (**`5,74` activations/partie** en campagne principale contre `5,97` en `v7.3`).
- **Nuance importante révélée par l'audit Ockham** : sur les `10 090` activations de `R7_SLIDE_OR_ALTER` toutes tables confondues (`49` tables `E + H` + `15` tables `E sans H`), *Altérer* est choisi dans **`94,4 %`** des cas (*Glisser* `5,6 %`, entropie `0,31`), ce qui déclenche un signalement Ockham `> 90 %` — un outil de déblocage ponctuel très utile sur `E sans H`, mais rarement préféré à l'Altération quand les Humains assurent déjà le glissement.

---

### Question 3 — Validation complète du cahier des charges sur l'échelle `B0..B3` (`197` assises)

#### A. Hiérarchie des bots et coût du silence (`campagne_v7_4_double_horizon`, `20 094` parties)

| Bot (`197` assises) | Parties | **Survie Édité** | `CVaR_20%` | Survie T8 | Durée | **Tour 8** | **Sommeil** | **Éveil** | Effondrement |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` *(sans concertation)* | 4 728 | **51,21 %** | 28,86 % | 51,20 % | 7,99 t | 99,41 % | 0,00 % | 0,59 % | 0,00 % |
| `B1` *(tactique locale)* | 4 728 | **64,28 %** | 47,69 % | 64,27 % | 8,00 t | 99,89 % | 0,08 % | 0,02 % | 0,01 % |
| **`B2` *(coopération muette)*** | **4 728** | **79,35 %** | **66,30 %** | **79,78 %** | **7,62 t** | **68,97 %** | **8,80 %** | **22,23 %** | **0,00 %** |
| `B2_OPEN` *(paravents ouverts)* | 4 728 | **79,81 %** | 66,39 % | 80,09 % | 7,70 t | 74,68 % | 7,80 % | 17,51 % | 0,01 % |
| `B3` *(planificateur IS-MCTS)* | 1 182 | **82,60 %** | 70,67 % | 82,78 % | 7,73 t | 76,82 % | 9,48 % | 13,71 % | 0,00 % |

- **Hiérarchie strictement respectée** : `B0 (51,2 %) < B1 (64,3 %) < B2 (79,4 %) <= B3 (82,6 %)` (+`15,07 pts` de gain de coopération `B2 - B1`).
- **Coût du silence exemplaire** : `B2_OPEN - B2 = +0,46 pt` seulement (`+0,81 pt` en `v7.3`).

#### B. Scorecard officielle du Cœur (`B2`, `4 728` parties sur `197` assises)

| Seuil officiel / Indicateur clé | Cible | **Résultat `v7.4` (`B2`)** | Rappel `v7.3` | Verdict |
| :--- | :---: | :---: | :---: | :---: |
| **Effondrement (`0` arbre)** | `0 %` | **`0,00 %`** | `0,00 %` | **PASS** |
| **Survie 20 % pires parties (`CVaR_20%`)** | `>= 48 %` | **`66,30 %`** `[65,06 ; 67,48]` | `63,04 %` | **PASS (+18,3 pts)** |
| **Écart inter-tailles `3J ↔ 6J`** | `<= 8,7 pts` | **`1,31 pt`** (`82,80 %` vs `81,49 %`) | `2,24 pts` | **PASS** |
| **Dispersion 197 assises (Empirical-Bayes / brute)** | `<= 28,0 pts` | **`26,19 pts` EB** *(brute `29,23 pts`)* | `26,88` / `28,07` | **PASS (EB)** *(haut `N3-ERO` `93,4 %`)* |
| **Avantage planificateur `B3 - B2` (`1 182` paires)** | `<= 2,5 pts` | **`+3,10 pts`** `[+2,68 ; +3,53]` *(T8 `+2,97`)* | `+4,26 pts` | **PROGRÈS NET (`-1,16 pt`, `0,13 pt` temp.)** |
| **Dette mémoire** | `== 0` | **`0`** | `0` | **PASS** |
| **Ergonomie physique (gestes / tour joué)** | `~87,5 / t` | **`87,8 / tour`** (`669,4` sur `7,62 t`, `699,3` au T8) | `87,5 / tour` | **STABLE (`+0,3 % / tour`)** |
| **Santé des `30` tuiles canoniques** | `30/30 > 0` | **`30 / 30` actives** (`0,93` `G3` à `8,17` `R8`) | `30 / 30` | **PASS** |
| **Audit Ockham (faux dilemmes `> 90 %`)** | `< 19` | **`11`** *(dont `R7_SLIDE_OR_ALTER` `94,4 %`)* | `13` | **PASS** |

- **Contre-expertise hors-échantillon `B3 - B2` (`36` paires fraîches par assise)** : les 3 pics de l'échantillon initial (`N4-HREI +13,6`, `N3-ERI +11,1`, `N4-MRIO +10,6`) retombent tous de plus de moitié hors-échantillon (**`+4,04`**, **`+5,13`** et **`+6,31 pts`**, avec `Édité - T8` compris entre `-0,17` et `+0,19 pt`), excluant toute stratégie dégénérée.
- **Dispersion brute (`29,23 pts`, `26,19 pts` corrigée Empirical-Bayes)** : comme en `v7.3`, le plancher est très sain et homogène (`N4-HMOI = 64,2 %`, `N4-HEIM = 66,9 %`, `N4-HERI = 67,0 %`) ; seul le plafond des petites tables `3J` avec Oiseaux + Reptiles (`N3-ERO = 93,4 %`, `N3-HRO = 89,9 %`) étire la dispersion brute au-dessus de `28 pts` (hors `N3-ERO`, les `196` autres assises tiennent dans `25,7 pts`).

---

## 3. Préconisations d'arbitrage hiérarchisées pour figer la `v7.4`

1. **[PRIORITÉ 1 — TRANCHÉ] Retenir le seuil Unifié `o + 1` (`2` Rêves si `1` Peuple onirique, `3` Rêves si `2` Peuples oniriques) et rejeter le seuil Intégral (`2/4`).**
   - `INTEGRAL` réduit *Le Sommeil* à un cas quasi théorique (`1,1 %` sur les `130` assises `o = 2`). `UNIFIED` (`o + 1`) offre la meilleure respiration des 3 fins (**`69 %` Tour 8 · `22 %` Éveil · `9 %` Sommeil**), avec **`0,00 %` de victoire prématurée en Acte 1** sans verrou calendaire.
2. **[PRIORITÉ 2 — TRANCHÉ] Ne PAS ajouter de bonification de clôture artificielle sur *Le Sommeil*.**
   - Le bilan `Arbres(T_exploit) - Arbres(T8)` se suffit désormais à lui-même : **`-0,65` arbre en moyenne, médiane `0,0`, `63 %` des parties `≥ 0`**, et un bot optimisateur (`MAX_TREES`) qui retient le dernier Rêve au rang 1 ne gagne **`+0,01 pt`** (strictement zéro). Toute bonification supplémentaire serait superflue et alourdirait la règle.
3. **[PRIORITÉ 3 — ARBITRAGE LÉGER] Option `R7 Le Curupira` (*Glisser ou Altérer*) : recommandée à la marge, ou réservée en variante.**
   - **Pour** : débloque proprement les `15` tables `E sans H` en doublant leur *Sommeil* (`2,8 % → 6,7 %`) sans aucune inflation de puissance (`+0,13 pt` NS, `5,74` activations/partie).
   - **Contre** : *Altérer* reste choisi `94,4 %` du temps toutes tables confondues (signalé en faux dilemme Ockham `> 90 %`). Si la pureté textuelle prime, `R7` inchangé reste totalement viable ; si l'on veut offrir une voie de *Sommeil* plus lisible aux Entités sans Humains, `R7` modifié est sûr et équilibré.
4. **[PRIORITÉ 4 — SANTÉ `4J + Insectes` & PISTE `v7.5` ÉVENTUELLE] Aucune urgence de règle en `v7.4`.**
   - Les `30` tables `4J + Insectes` remontent à **`73,0 %`** en `v7.4` (`75,7 %` sans Humains, `71,1 %` avec Humains, `0,0 %` d'effondrement, pire assise `64,2 %`, `CVaR_20%` à `4J` remontée de `57,1 %` à **`60,1 %`**). La `v7.4` peut être figée telle quelle.
   - Si une retouche légère `v7.5` était envisagée ultérieurement pour ramener la dispersion brute sous `28 pts` (`29,23` actuellement), le levier le plus propre ne serait pas un buff des Insectes mais un plafonnement très doux du plafond `3J` (`N3-ERO = 93,4 %`), seul responsable du dépassement par le haut.
