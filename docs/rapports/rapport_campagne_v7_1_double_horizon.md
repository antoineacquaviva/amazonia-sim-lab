# Rapport Chiffré Maître — `campagne_v7_1_double_horizon`

- **Campagne** : `campagne_v7_1_double_horizon` (Sandbox `v7.1` sur socle canonique `v7.0.0` intact)
- **Volume exécuté** : **`24 822` parties complètes à double horizon** (`5 910` cellules  **`49 644` lectures d'horizon** : arrêt anticipé exact + poursuite jusqu'au Tour 8)
- **Couverture plateau** : **197 assises canoniques** (`3J` à `6J`), catalogue des **30 tuiles `v7.0` inchangé** (`Mode 4`), Réglette nominale `PROFIL_A_V7` (`1/4 Sur place · 2/5 Derrière · 3/6 Devant+`)
- **Plan factoriel `2 × 3` apparié `CRN` (`seed = 20261130`)** : `P5_12233` (`1-2-2-3-3`, `11` arbres/J) vs `P4_1233` (`1-2-3-3`, `9` arbres/J) × `NONE` vs `1D6` vs `MAX_2D6`
- **Échelle des bots** : `B0, B1, B2, B2_OPEN` (`5` graines/assise = `985` parties/variante/bot) et `B3` MCTS (`1` graine/assise = `197` paires CRN/variante)
- **Livrables liés** : Digest intégral `data/digests/digest_campagne_v7_1_double_horizon.json` · Résumé exécutif `< 35 Ko` `docs/digests/digest_campagne_v7_1_double_horizon.json` · Traces de bascule `docs/traces/traces_campagne_v7_1_double_horizon.jsonl` · Synthèse auteur `docs/rapports/synthese_auteur_v7_1_double_horizon.md`

---

## 0. Choix méthodologiques d'autonomie locale & Vérification d'intégrité

### 0.1 Étalonnage CPU local & calibrage statistique
- **Poste local** : `Intel Core i3-6100U @ 2,30 GHz` (`2` cœurs physiques / `4` threads logiques, `3 Mio` de cache L3, `14 Gio` RAM) sous **PyPy 3.11.17 (`JIT 8.0.1`)** (`0,00 €` Cloud, `0,00 €` API LLM).
- **Étalonnage empirique du parallélisme** : en mode double horizon (`8` tours complets systématiques + audit Ockham), le banc de mise à l'échelle sur `B2` a mesuré `1,62 partie/s` à `workers = 2`, `1,61 partie/s` à `workers = 3` et un léger recul à `1,55 partie/s` à `workers = 4` (contention Hyper-Threading sur le cache L3 de `3 Mio`). Le réglage **`workers = 3`, `tasks = 1`** (pool PyPy unique à JIT chaud d'un bout à l'autre, ordonnancement LPT plaçant `B3` en tête, points de reprise atomiques toutes les `25` unités) a été retenu : l'intégralité des `24 822` trajectoires s'est exécutée en une seule traite en **`7 917 s` (`2 h 12 min`, débit global effectif `3,1 parties/s`)**.
- **Calibrage du volume de graines `CRN`** : une vérification préalable sur l'archive `v7.0` a montré qu'à `5` graines/assise sur `B2` (`985` parties/variante réparties sur les `197` assises), l'estimation globale égale `v7.0` au centième près et offre une demi-largeur d'IC95 apparié `CRN` de **`±0,42` à `±0,57 pt`** entre variantes (ainsi que `788` degrés de liberté intra-assise pour le rétrécissement Empirical-Bayes), tandis qu'à `1` graine/assise sur `B3` (`197` paires `CRN` exactes couvrant 100 % des `197` assises avec les mêmes hyperparamètres MCTS qu'en `v7.0` : `n_determinizations=2, max_determinizations=4, max_candidates=4, horizon_turns=1`), l'écart `B3 - B2` est estimé à **`±0,81 pt`** sans aucun biais de paramétrage.

### 0.2 Contrôles d'intégrité et cohérence de la variante témoin avec la `v7.0`
- **Intégrité d'exécution** : `5910 / 5910` cellules complétées (**`0` crash**), `5910 / 5910` cellules à double horizon actif, et **`mem_debt == 0`** (`0` dette mémoire sur les `24 822` parties, tant à l'arrêt anticipé qu'au Tour 8).
- **Invariance pré-clôture bit-à-bit face à l'archive `v7.0`** : sur les `84` trajectoires partageant exactement le même quintuplet `(bot, N, assise, exp_seed=20261130, rep_id)` avec `audit_equilibrage_local_v7_0`, on observe **`0` divergence (`0,0000` pt d'écart)**.
- **Cohérence statistique sur les 197 assises entre le témoin `P5_12233__BONUS_NONE` (horizon Jeu Édité) et `v7.0` (`PROFIL_A_V7`)** :

| Bot | Témoin `v7.1` (`5P · Aucune`, horizon édité) | Référence `v7.0` (`PROFIL_A_V7`) | Écart d'échantillonnage | Effectifs (`v7.1` / `v7.0`) |
| :--- | :---: | :---: | :---: | :---: |
| `B0` | 76,64 % | 76,55 % | +0,10 pt | `985` / `1970` |
| `B1` | 79,27 % | 78,98 % | +0,29 pt | `985` / `1970` |
| `B2` | 81,81 % | 81,55 % | +0,26 pt | `985` / `1970` |
| `B2_OPEN` | 85,86 % | 85,62 % | +0,24 pt | `985` / `1970` |
| `B3` | 88,86 % | 89,29 % | -0,43 pt | `197` / `394` |

---

## 1. Volet 1 — Lecture « Jeu Édité » (arrêt effectif sur Sommeil ou Éveil)

### 1.1 Tableau maître des 6 variantes en Jeu Édité (`B2`, `985` parties/variante sur `197` assises)

| Indicateur (`B2` sauf mention) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Survie fin Acte 1 (soir Tour 4)** | 81,94 % | 75,35 % | 74,96 % | 73,82 % | 64,71 % | 65,06 % |
| **Survie finale (Jeu Édité)** | **81,81 %** | **75,32 %** | **74,91 %** | **74,16 %** | **65,47 %** | **65,65 %** |
| Arbres debout moyens en fin de partie | 43,81 | 40,44 | 40,22 | 32,53 | 28,80 | 28,91 |
| **`CVaR_20%` (seuil cible `>= 48 %`)** | **72,65 %** `[`71,8`; `73,5`]` | **64,87 %** `[`63,4`; `66,0`]` | **64,06 %** `[`63,1`; `64,9`]` | **61,35 %** `[`60,2`; `62,5`]` | **51,02 %** `[`49,5`; `52,3`]` | **51,41 %** `[`49,8`; `52,7`]` |
| Quantile `P20` (20e centile) | 76,81 % | 69,70 % | 68,18 % | 66,67 % | 57,59 % | 57,78 % |
| Taux d'effondrement (`0` arbre) | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % |
| **Dispersion brute 197 assises (`<= 28 pts`)** | **21,21 pts** | **31,52 pts** | **24,36 pts** | **28,52 pts** | **32,96 pts** | **32,96 pts** |
| Dispersion corrigée Empirical-Bayes (`τ` vrai) | 12,23 pts *(2,89)* | 18,46 pts *(3,40)* | 13,72 pts *(3,27)* | 14,93 pts *(3,78)* | 15,70 pts *(3,89)* | 16,70 pts *(4,09)* |
| **Écart `|6J - 3J|` (`<= 8,7 pts`)** | **3,46 pts** *(-3,46)* | **0,75 pts** *(-0,75)* | **0,55 pts** *(-0,55)* | **3,08 pts** *(-3,08)* | **0,25 pts** *(-0,25)* | **0,66 pts** *(+0,66)* |
| Amplitude max inter-tailles (`max N - min N`) | 4,87 pts | 4,70 pts | 4,26 pts | 6,73 pts | 6,07 pts | 6,18 pts |
| Durée moyenne (tours) | 5,35 | 5,58 | 5,63 | 5,60 | 5,86 | 5,90 |
| Arbres replantés par Repousse (clôture) | 0,37 | 0,77 | 0,83 | 0,76 | 1,28 | 1,30 |
| Gestes physiques / partie (`< 537`) | 417,0 | 470,3 | 480,4 | 449,2 | 508,6 | 517,0 |
| Ratio gestes / décision (`< 2,56`) | 2,19 | 2,34 | 2,36 | 2,20 | 2,37 | 2,39 |
| Faux dilemmes Ockham `> 90 %` (`< 19`) | 13 | 13 | 13 | 13 | 13 | 13 |
| Dette mémoire cumulée (`== 0`) | 0 | 0 | 0 | 0 | 0 | 0 |
| **Écart `B3 - B2` en Jeu Édité (`<= 2,5 pts`)** | **+7,39 pts** | **+9,33 pts** | **+8,70 pts** | **+9,57 pts** | **+11,67 pts** | **+10,18 pts** |

### 1.2 Équilibre `3J–6J`, pires assises et zoom dédié `4J` avec Insectes (`I`)

| Indicateur (`B2` sauf mention) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Survie `3J` (`CVaR_20%`) | 85,36 % *(75,5 %)* | 77,39 % *(64,2 %)* | 76,67 % *(64,4 %)* | 78,26 % *(62,8 %)* | 68,00 % *(50,9 %)* | 67,19 % *(51,3 %)* |
| Survie `4J` (`CVaR_20%`) | **80,49 %** *(69,8 %)* | **72,69 %** *(61,1 %)* | **72,41 %** *(61,4 %)* | **71,53 %** *(57,6 %)* | **61,93 %** *(45,0 %)* | **61,67 %** *(45,8 %)* |
| Survie `5J` (`CVaR_20%`) | 81,58 % *(72,8 %)* | 75,28 % *(65,5 %)* | 74,98 % *(64,2 %)* | 73,81 % *(61,7 %)* | 65,08 % *(52,8 %)* | 65,89 % *(52,8 %)* |
| Survie `6J` (`CVaR_20%`) | 81,90 % *(74,5 %)* | 76,64 % *(68,6 %)* | 76,12 % *(67,3 %)* | 75,18 % *(64,6 %)* | 67,75 % *(55,7 %)* | 67,85 % *(56,1 %)* |
| **Zoom `4J` AVEC Insectes `I`** (`30` assises) | **78,89 %** *(CVaR 68,5 %)* | **71,12 %** *(CVaR 59,6 %)* | **70,74 %** *(CVaR 60,5 %)* | **69,09 %** *(CVaR 56,1 %)* | **59,67 %** *(CVaR 43,2 %)* | **59,24 %** *(CVaR 43,3 %)* |
| Zoom `4J` SANS Insectes `I` (`15` assises) | 83,70 % *(CVaR 74,1 %)* | 75,82 % *(CVaR 64,7 %)* | 75,76 % *(CVaR 64,5 %)* | 76,41 % *(CVaR 63,3 %)* | 66,44 % *(CVaR 50,0 %)* | 66,52 % *(CVaR 52,6 %)* |
| Écart `4J avec I - 4J sans I` | -4,81 pts | -4,70 pts | -5,02 pts | -7,32 pts | -6,77 pts | -7,28 pts |
| 1re pire assise (sur 197) | `N4-HERI` (70,91 %) | `N4-MRIO` (54,55 %) | `N4-MRIO` (60,00 %) | `N4-HEMI` (61,11 %) | `N4-MRIO` (47,78 %) | `N4-MRIO` (47,78 %) |
| 2e pire assise (sur 197) | `N4-MRIO` (71,82 %) | `N4-HMRI` (63,64 %) | `N5-HEIOM` (62,91 %) | `N4-MRIO` (61,67 %) | `N4-HERI` (51,67 %) | `N4-HEOI` (51,11 %) |
| 3e pire assise (sur 197) | `N4-HEMI` (72,73 %) | `N4-HEIM` (65,91 %) | `N4-HRIO` (63,64 %) | `N4-HMRI` (62,22 %) | `N4-HEOI` (52,78 %) | `N4-HMIO` (51,11 %) |
| Meilleure assise (sur 197) | `N3-HRO` (92,12 %) | `N3-HEI` (86,06 %) | `N5-HREMO` (84,36 %) | `N3-ERO` (89,63 %) | `N3-ERO` (80,74 %) | `N3-ERO` (80,74 %) |

- **Enseignement structurel `3J–6J`** : l'ajout d'une pioche machine supplémentaire gomme presque intégralement l'avantage relatif des tables à `3J` vis-à-vis de `6J` (`|6J - 3J|` passe de `3,46 pts` à **`0,25`–`0,75 pt`** sous pioche bonus, car `+1` pioche représente `+33 %` d'activations potentielles à `3J` contre `+17 %` à `6J`). En revanche, **le creux à `4J` avec Insectes (`I`) s'accentue fortement** : sous `4 parcelles + pioche bonus`, `4J` descend à `61,7–61,9 %` (`CVaR_20% = 45,0–45,8 %`, sous le plancher officiel de `48 %`), tiré vers le bas par les `30` assises `4J + I` (`59,2–59,7 %`, et jusqu'à **`47,78 %` sur `N4-MRIO`**).

### 1.3 Répartition des fins par tour (`T5..T8`), par nature et zooms tables oniriques / `{H, E, I}`

| Indicateur (`B2` sauf mention) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fin par Éveil (« La Forêt tient »)** | **60,30 %** | **53,40 %** | **51,07 %** | **47,72 %** | **38,98 %** | **37,26 %** |
| **Fin par Sommeil du Contremaître** | **36,85 %** | **40,41 %** | **42,44 %** | **45,08 %** | **49,04 %** | **48,93 %** |
| **Fin au Tour 8** | **2,84 %** | **6,19 %** | **6,50 %** | **7,21 %** | **11,98 %** | **13,81 %** |
| Clôture au **Tour 5** *(Éveil T5 + Sommeil T5)* | **74,01 %** *(44,7 + 29,3)* | **62,34 %** *(34,3 + 28,0)* | **60,00 %** *(31,4 + 28,6)* | **62,64 %** *(32,2 + 30,5)* | **50,25 %** *(21,3 + 28,9)* | **49,85 %** *(19,6 + 30,2)* |
| Clôture au **Tour 6** *(Éveil T6 + Sommeil T6)* | 19,70 % *(13,2 + 6,5)* | 23,25 % *(13,8 + 9,4)* | 23,76 % *(14,0 + 9,8)* | 21,62 % *(11,3 + 10,4)* | 25,69 % *(12,4 + 13,3)* | 24,47 % *(10,9 + 13,6)* |
| Clôture au **Tour 7** *(Éveil T7 + Sommeil T7)* | 3,45 % *(2,4 + 1,0)* | 8,22 % *(5,3 + 2,9)* | 9,75 % *(5,7 + 4,1)* | 8,53 % *(4,3 + 4,3)* | 12,08 % *(5,3 + 6,8)* | 11,88 % *(6,8 + 5,1)* |
| Clôture au **Tour 8** | 2,84 % | 6,19 % | 6,50 % | 7,21 % | 11,98 % | 13,81 % |
| **60 assises à `1` seul Peuple onirique** *(Survie / Sommeil / T8)* | 81,5 % / **9,0 %** / 5,7 % | 74,5 % / **8,7 %** / 11,7 % | 74,2 % / **12,7 %** / 13,0 % | 73,2 % / **11,3 %** / 12,0 % | 64,0 % / **15,0 %** / 21,0 % | 64,5 % / **15,3 %** / 23,7 % |
| ↳ dont `30` assises **Humains sans Entités** *(Survie / Sommeil)* | 81,6 % / 13,3 % | 73,5 % / 14,0 % | 73,2 % / 18,0 % | 73,5 % / 16,0 % | 62,9 % / 19,3 % | 62,8 % / 18,0 % |
| ↳ dont `30` assises **Entités sans Humains** *(Survie / Sommeil)* | 81,4 % / 4,7 % | 75,4 % / 3,3 % | 75,1 % / 7,3 % | 72,9 % / 6,7 % | 65,1 % / 10,7 % | 66,3 % / 12,7 % |
| ↳ dont focus `N3-HMI` *(Survie / Sommeil / Éveil)* | 82,4 % / 0,0 % / 60,0 % | 76,4 % / 0,0 % / 80,0 % | 75,2 % / 0,0 % / 80,0 % | 77,0 % / 0,0 % / 100,0 % | 67,4 % / 0,0 % / 80,0 % | 64,4 % / 0,0 % / 100,0 % |
| `130` assises à `2` Peuples oniriques `H+E` *(Survie / Sommeil)* | 81,9 % / 51,7 % | 75,9 % / 57,2 % | 75,5 % / 58,5 % | 74,5 % / 63,1 % | 66,3 % / 67,4 % | 66,4 % / 67,1 % |
| **Zoom `{H, E, I}` (`N3-HEI`, `0` Animal)** *(Survie / Tours / Sommeil / T8)* | **91,5 %** / 7,6 t / 20 % / 80 % | **86,1 %** / 7,6 t / 20 % / 80 % | **81,2 %** / 7,6 t / 20 % / 80 % | **83,0 %** / 7,2 t / 40 % / 60 % | **74,1 %** / 7,6 t / 20 % / 80 % | **74,8 %** / 8,0 t / 0 % / 100 % |

- **Bascule Éveil → Sommeil & étalement des tours** : durcir la pression réduit la part des fins au Tour 5 de **`74,0 %`** (`5P · Aucune`) à **`60,0–62,6 %`** sur les variantes intermédiaires et **`49,9–50,3 %`** sur `4P + bonus` (où le Tour 8 remonte à `12,0–13,8 %`). L'Éveil exigeant un tour sans aucune frappe non parée, il recule de `60,3 %` à `37,3 %` au profit du **Sommeil (`48,9 %`)** ; même sur les `60` assises à `1` seul Peuple onirique, le Sommeil progresse de `9,0 %` à `15,3 %` (`12,7 %` sur `E sans H`, contre `4,7 %` sur le témoin).

### 1.4 Spectre complet `B0 → B3` et diagnostic causal de l'écart `B3 - B2`

| Indicateur (`B2` sauf mention) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` (sans concertation) — Jeu Édité | 76,64 % | 64,28 % | 62,14 % | 53,02 % | 33,35 % | 31,77 % |
| `B1` (tactique locale) — Jeu Édité | 79,27 % | 71,86 % | 70,91 % | 70,56 % | 59,51 % | 59,09 % |
| `B2` (coopération muette) — Jeu Édité | **81,81 %** | **75,32 %** | **74,91 %** | **74,16 %** | **65,47 %** | **65,65 %** |
| `B2_OPEN` (paravents ouverts) — Jeu Édité | 85,86 % | 78,08 % | 77,80 % | 77,73 % | 68,00 % | 68,12 % |
| `B3` (planificateur MCTS) — Jeu Édité | **88,86 %** | **84,40 %** | **83,47 %** | **83,60 %** | **76,32 %** | **75,81 %** |
| **Écart `B3 - B2` en Jeu Édité** *(IC95 CRN)* | **+7,39 pts** `[`+6,6`; `+8,1`]` | **+9,33 pts** `[`+8,4`; `+10,3`]` | **+8,70 pts** `[`+7,8`; `+9,6`]` | **+9,57 pts** `[`+8,5`; `+10,6`]` | **+11,67 pts** `[`+10,3`; `+13,0`]` | **+10,18 pts** `[`+8,8`; `+11,6`]` |
| Décalage vers `Tour 8` (`% T8 B3 - % T8 B2`) | +22,5 pts | +34,9 pts | +31,6 pts | +25,8 pts | +33,2 pts | +26,8 pts |
| Surplus d'arbres replantés `B3 - B2` (Jeu Édité) | +3,19 arb, | +4,34 arb, | +3,81 arb, | +3,23 arb, | +3,96 arb, | +3,71 arb, |
| **Écart `B3 - B2` au Tour 8 complet** *(IC95 CRN)* | **+0,60 pts** `[`-0,0`; `+1,2`]` | **+0,79 pts** `[`-0,1`; `+1,7`]` | **+0,11 pts** `[`-0,8`; `+1,0`]` | **+1,36 pts** `[`+0,3`; `+2,4`]` | **+1,73 pts** `[`+0,4`; `+3,1`]` | **+1,14 pts** `[`-0,2`; `+2,5`]` |

> **Enseignement majeur sur `B3 - B2` (preuve directe par le double horizon)** :
> 1. **En Jeu Édité**, ni le passage à `4 parcelles` ni la `pioche bonus` ne résorbent l'exploit de temporisation/Repousse observé en `v7.0` : au contraire, **`B3 - B2` s'amplifie de `+7,39 pts` (`5P · Aucune`) à `+8,70 / +9,33 pts` (`5P + bonus`), `+9,57 pts` (`4P · Aucune`) et `+10,18 / +11,67 pts` (`4P + bonus`)**.
> 2. **En Poursuite jusqu'au Tour 8**, ce même écart **`B3 - B2` s'effondre immédiatement entre `+0,11 pt` et `+1,73 pt` sur les 6 variantes** (conforme partout au seuil cible `<= 2,5 pts` !).
> 3. **Mécanisme causal prouvé** : durcir la pression multiplie les **Souches** créées durant l'Acte 1 (`25 %` à `35 %` de la forêt coupée au soir du Tour 4), mais au Second Acte une équipe coopérative `B2` verrouille quand même les machines (Sabotages, Écailles, Altérations, Rêves, Pièges d'accalmie). `B2` déclenche la victoire anticipée dès T5–T6 en laissant ces Souches en friche (`0,37` à `1,30` arbre replanté), tandis que `B3` retarde délibérément la clôture (`+22,5` à `+34,9 pts` de parties poussées au Tour 8) pour retourner ses tuiles en Repousse (`+3,19` à `+4,34` arbres supplémentaires, chacun pesant `1/(9N)` au lieu de `1/(11N)` sur `4 parcelles`). **L'exploit `B3 - B2` ne provient donc pas d'un manque de pression des machines, mais de l'arbitrage entre arrêt anticipé sans Repousse et récolte des versos Repousse aux Tours 5–7.**

---

## 2. Volet 2 — Lecture « Poursuite Artificielle jusqu'au Tour 8 »

### 2.1 Survie au Tour 8 et bilan net d'arbres entre la fin anticipée et le Tour 8 (`B2`)

| Indicateur (`B2` sauf mention) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Survie en Jeu Édité *(rappel)* | 81,81 % | 75,32 % | 74,91 % | 74,16 % | 65,47 % | 65,65 % |
| **Survie au Tour 8 complet** | **90,66 %** | **85,63 %** | **85,28 %** | **85,07 %** | **77,86 %** | **77,68 %** |
| **Gain / perte net `Tour 8 - Jeu Édité`** *(IC95)* | **+8,85 pts** `[`+8,49`; `+9,21`]` | **+10,31 pts** `[`+9,88`; `+10,74`]` | **+10,36 pts** `[`+9,93`; `+10,79`]` | **+10,92 pts** `[`+10,42`; `+11,41`]` | **+12,39 pts** `[`+11,77`; `+13,01`]` | **+12,03 pts** `[`+11,38`; `+12,68`]` |
| **Gain / perte net d'arbres / partie (toutes parties)** | **+4,79 arb,** | **+5,57 arb,** | **+5,59 arb,** | **+4,81 arb,** | **+5,49 arb,** | **+5,32 arb,** |
| Parties à victoire anticipée poursuivie (`%`) | `957` (97,2 %) | `924` (93,8 %) | `921` (93,5 %) | `914` (92,8 %) | `867` (88,0 %) | `849` (86,2 %) |
| ↳ Gain / perte sur les seules parties poursuivies | **+9,11 pts** (+4,93 arb,) | **+10,99 pts** (+5,94 arb,) | **+11,08 pts** (+5,98 arb,) | **+11,76 pts** (+5,18 arb,) | **+14,08 pts** (+6,23 arb,) | **+13,96 pts** (+6,17 arb,) |
| Issues `T8 vs Édité` : **Gain / Stable / Perte** | **93,6%** / 5,5% / 0,9% | **92,0%** / 7,3% / 0,7% | **91,4%** / 8,0% / 0,6% | **89,0%** / 10,2% / 0,8% | **86,2%** / 13,0% / 0,8% | **84,5%** / 15,2% / 0,3% |
| **`CVaR_20%` au Tour 8** | **83,23 %** | **75,13 %** | **74,54 %** | **72,96 %** | **61,50 %** | **61,05 %** |
| Quantile `P20` au Tour 8 | 86,36 % | 81,82 % | 80,00 % | 79,63 % | 69,44 % | 68,89 % |
| Effondrement (`0` arbre) au Tour 8 | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % |
| Dispersion 197 assises au Tour 8 *(brute / EB)* | 21,52 / 14,72 pts | 35,91 / 25,01 pts | 30,36 / 21,66 pts | 26,67 / 16,63 pts | 41,67 / 27,43 pts | 41,85 / 28,18 pts |
| Survie Tour 8 par table `3J / 4J / 5J / 6J` | 92,5 / 89,5 / 90,5 / 91,2 % | 86,1 / 83,1 / 85,6 / 87,4 % | 86,3 / 82,7 / 85,2 / 86,9 % | 88,1 / 82,7 / 84,7 / 86,2 % | 79,4 / 73,7 / 77,5 / 80,9 % | 78,6 / 73,3 / 77,5 / 80,8 % |
| Écart `|6J - 3J|` au Tour 8 | 1,38 pts | 1,30 pts | 0,61 pts | 1,84 pts | 1,51 pts | 2,24 pts |

- **Résultat fondamental** : sur **les 6 variantes sans exception**, poursuivre artificiellement une partie gagnée aux Tours 5–7 jusqu'au Tour 8 se traduit pour `B2` par un **gain net massif de `+8,85 pts` à `+12,39 pts` (`+4,79` à `+5,59` arbres nets gagnés par partie, et `+4,93` à `+6,23` arbres par partie poursuivie)** ! Dans **`84,5 %` à `93,6 %`** des parties, la forêt compte davantage d'arbres debout au soir du Tour 8 qu'à l'instant de sa victoire anticipée, contre **moins de `1 %` de parties perdant net des arbres** (`0,30 %` à `0,91 %`). *(À l'inverse, chez un groupe sans concertation `B0` qui ne verrouille pas les machines, le score stagne à `31,8 % → 32,3 %` sous `4P + max(2d6)`.)*

### 2.2 Effets principaux et d'interaction du plan factoriel `2 × 3` (`CRN`, `197` assises, `985` paires)

| Contraste factoriel apparié `CRN` (`B2`) | Horizon Jeu Édité *(IC95)* | Horizon Tour 8 complet *(IC95)* | Lecture mécanique |
| :--- | :---: | :---: | :--- |
| Effet principal moyen 4 parcelles vs 5 parcelles | **-8,92 pts** `[`-9,34`; `-8,51`]` | **-6,98 pts** `[`-7,44`; `-6,52`]` | Effet propre moyen du passage de 5 à 4 parcelles (`9` vs `11` arbres/J) |
| Effet 4 vs 5 parcelles (sans pioche bonus) | **-7,65 pts** `[`-8,13`; `-7,18`]` | **-5,58 pts** `[`-6,04`; `-5,13`]` | Coût du rayon court sans attaque supplémentaire |
| Effet 4 vs 5 parcelles (sous pioche +1d6) | **-9,85 pts** `[`-10,40`; `-9,30`]` | **-7,76 pts** `[`-8,36`; `-7,17`]` | Coût du rayon court amplifié par la pioche `+1d6` |
| Effet 4 vs 5 parcelles (sous pioche +max(2d6)) | **-9,26 pts** `[`-9,82`; `-8,71`]` | **-7,59 pts** `[`-8,20`; `-6,98`]` | Coût du rayon court amplifié par la pioche `+max(2d6)` |
| Effet principal moyen pioche +1d6 vs aucune | **-7,59 pts** `[`-8,00`; `-7,18`]` | **-6,12 pts** `[`-6,55`; `-5,70`]` | Effet propre moyen d'une attaque bonus `+1d6` |
| Effet principal moyen pioche +max(2d6) vs aucune | **-7,70 pts** `[`-8,15`; `-7,25`]` | **-6,39 pts** `[`-6,84`; `-5,93`]` | Effet propre moyen d'une attaque bonus `+max(2d6)` |
| Effet principal moyen max(2d6) vs 1d6 | **-0,11 pts** `[`-0,39`; `+0,17`]` | **-0,27 pts** `[`-0,53`; `+0,00`]` | **Quasi-équivalence `max(2d6)` vs `1d6`** (non significatif en Jeu Édité, `p = 0,45`) |
| Effet pioche +1d6 vs aucune (sur 5 parcelles) | **-6,49 pts** `[`-6,93`; `-6,06`]` | **-5,03 pts** `[`-5,45`; `-4,62`]` | Impact de `+1d6` sur le châssis nominal 5 parcelles |
| Effet pioche +max(2d6) vs aucune (sur 5 parcelles) | **-6,90 pts** `[`-7,35`; `-6,44`]` | **-5,38 pts** `[`-5,80`; `-4,97`]` | Impact de `+max(2d6)` sur le châssis nominal 5 parcelles |
| Surcoût max(2d6) vs 1d6 (sur 5 parcelles) | **-0,40 pts** `[`-0,73`; `-0,07`]` | **-0,35 pts** `[`-0,64`; `-0,06`]` | Léger surcoût de `max(2d6)` sur 5 parcelles (`p = 0,017`) |
| Effet pioche +1d6 vs aucune (sur 4 parcelles) | **-8,69 pts** `[`-9,26`; `-8,12`]` | **-7,21 pts** `[`-7,81`; `-6,61`]` | Impact de `+1d6` sur rayon court 4 parcelles |
| Effet pioche +max(2d6) vs aucune (sur 4 parcelles) | **-8,51 pts** `[`-9,13`; `-7,88`]` | **-7,39 pts** `[`-8,04`; `-6,75`]` | Impact de `+max(2d6)` sur rayon court 4 parcelles |
| Surcoût max(2d6) vs 1d6 (sur 4 parcelles) | **+0,18 pts** `[`-0,23`; `+0,60`]` | **-0,18 pts** `[`-0,60`; `+0,24`]` | Écart nul sur 4 parcelles (`p = 0,39`, Ratissage dominant + `G12`) |
| Interaction (4 vs 5 parcelles) × (+1d6 vs aucune) | **-2,19 pts** `[`-2,80`; `-1,59`]` | **-2,18 pts** `[`-2,75`; `-1,61`]` | **Synergie punitive significative** rayon court × pioche `+1d6` (`p < 10⁻⁶`) |
| Interaction (4 vs 5 parcelles) × (+max(2d6) vs aucune) | **-1,61 pts** `[`-2,22`; `-1,00`]` | **-2,01 pts** `[`-2,60`; `-1,42`]` | **Synergie punitive significative** rayon court × pioche `+max(2d6)` (`p ≤ 10⁻⁶`) |

- **Pourquoi `max(2d6)` produit-il quasiment le même impact que `1d6` (`-0,11 pt` en Jeu Édité, `-0,27 pt` au Tour 8) ?** Trois mécanismes du socle `v7.0` convergent :
  1. Sur la Réglette nominale `PROFIL_A_V7` (`1/4 Sur place · 2/5 Derrière · 3/6 Devant+`), `1d6` déclenche déjà `Devant+` (`3` ou `6`) dans `33,3 %` des jets contre `44,4 %` sous `max(2d6)` (`+11,1 pts` seulement, tandis que `5 Derrière` monte à `25,0 %`).
  2. À l'Acte 1 (`Charge 1–3 / Assaut 4–6`), tirer des valeurs hautes sous `max(2d6)` fait tomber la machine bonus en **Assaut (`4–6`, `0` Rouge gagné) dans `75 %` des jets** contre `50 %` sous `1d6` : la machine bonus avance un peu plus souvent mais accumule **deux fois moins de jetons Rouge** en Acte 1 !
  3. Sur `4 parcelles`, dès qu'une machine entre en Ratissage (`78–80 %` des parties dès `T1,7–1,8`), elle exécute `Sur place` quel que soit son dé ; en outre, `max(2d6)` laisse un dé écarté `min(2d6)` exploitable par `G12 L'Ibijau`.

### 2.3 Dynamique mécanique complète sur 8 tours (`Ratissage`, `Routes`, `Frappes dans le vide`, `Repousse`)

| Indicateur (`B2` sauf mention) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Parties avec ≥ 1 Ratissage** *(rappel v7.0 arrêté : `4,72 %`)* | **4,57 %** | **15,13 %** | **19,59 %** | **59,09 %** | **77,87 %** | **79,90 %** |
| Tour moyen du 1er Ratissage | T3,24 | T3,31 | T3,41 | T1,88 | T1,79 | T1,71 |
| Entrées / Activations en Ratissage par partie | 0,05 / 0,22 | 0,18 / 0,76 | 0,24 / 0,97 | 0,92 / 4,91 | 1,65 / 8,57 | 1,75 / 9,18 |
| **Routes percées par partie** *(parties concernées)* | **1,07** *(63,5 %)* | **1,92** *(85,2 %)* | **1,88** *(85,2 %)* | **1,31** *(71,7 %)* | **2,33** *(89,6 %)* | **2,36** *(90,7 %)* |
| Sauts radiaux de pont routier / partie | 0,40 | 1,03 | 1,09 | 0,50 | 1,19 | 1,19 |
| Activations totales de machines / partie (8 tours) | 15,10 | 20,58 | 20,81 | 18,92 | 27,00 | 27,63 |
| **Frappes dans le vide / partie** *(% des tentatives)* | **1,71** *(11,33 %)* | **2,43** *(11,84 %)* | **2,36** *(11,37 %)* | **1,31** *(6,91 %)* | **1,94** *(7,19 %)* | **1,99** *(7,21 %)* |
| Coupes d'Abatteuse sur `0` arbre / partie | 0,70 | 1,45 | 1,45 | 2,54 | 4,44 | 4,71 |
| Total frappes à blanc *(% vide + Abatteuse `0` arbre)* | 15,94 % | 18,88 % | 18,34 % | 20,36 % | 23,66 % | 24,27 % |
| Arbres replantés en Repousse — **Jeu Édité** | 0,37 | 0,77 | 0,83 | 0,76 | 1,28 | 1,30 |
| Arbres replantés en Repousse — **Tour 8 complet** | **5,43** | **6,80** | **6,86** | **5,77** | **7,09** | **6,98** |
| **Gain réel de Repousse post-clôture** *(par partie poursuivie)* | **+5,07** *(+5,21)* | **+6,03** *(+6,43)* | **+6,03** *(+6,45)* | **+5,01** *(+5,40)* | **+5,82** *(+6,61)* | **+5,68** *(+6,59)* |
| Tuiles retournées en Repousse à `6.1` / partie *(% choix)* | 5,14 *(16,8 %)* | 6,02 *(19,7 %)* | 6,00 *(19,7 %)* | 4,96 *(16,0 %)* | 5,82 *(18,8 %)* | 5,74 *(18,6 %)* |
| Gestes physiques / Décisions sur 8 tours complets | 623,2 / 282,4 | 672,6 / 284,9 | 679,6 / 285,5 | 637,2 / 286,6 | 690,0 / 288,1 | 696,8 / 288,8 |

- **Diagnostic du Ratissage sur `4 parcelles` vs `5 parcelles`** : sur `P4_1233`, l'Abatteuse démarre en `p=3`, soit à **une seule case de la dernière parcelle `p=4`**. Dès le Tour 1 ou 2, un simple `Devant+` (`3` ou `6`) la bascule en Ratissage (`T1,71` à `T1,88` en moyenne !), faisant bondir le Ratissage à **`59,1 %`** sans bonus et **`77,9–79,9 %`** avec bonus (au-delà même de l'embouteillage `v6.5` à `63,5 %`, avec `4,4` à `4,7` frappes d'Abatteuse sur `0` arbre par partie). À l'inverse, **`5 parcelles + pioche bonus` (`15,1 %` en `+1d6`, `19,6 %` en `+max(2d6)`) place le Ratissage et les Routes (`1,9` Route/partie) exactement dans une zone vivante mais respirable**.

### 2.4 Fréquences d'activation sur 8 tours des Nids `M1..M5` et des Gardiens cibles `G2, G3, G12, G14`

Activations moyennes **par partie où la lisière est présente à la table** (`64` assises sur `197` par tuile, bot `B2`), mises en regard de la référence `v7.0` arrêtée (`5,40` tours moy.) :

| Tuile | Nom | Rappel `v7.0` arrêté (`5,4 t`) | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `M1` | La Castanheira | 2,22 | **3,83** | **3,47** | **3,46** | **3,95** | **3,66** | **3,59** |
| `M2` | L’Entonnoir des Fourmis-lions | 3,91 | **5,88** | **5,76** | **5,69** | **6,07** | **5,97** | **5,98** |
| `M3` | Le Bivouac des Légionnaires | 2,30 | **4,47** | **4,34** | **4,40** | **4,67** | **4,42** | **4,39** |
| `M4` | Le Rucher des Mélipones | 2,78 | **4,35** | **4,16** | **4,08** | **4,49** | **4,28** | **4,29** |
| `M5` | La Souche-lanterne | 2,27 | **3,88** | **3,71** | **3,62** | **4,07** | **3,74** | **3,73** |
| `G2` | L’Anaconda vert | 0,52 | **0,74** | **1,02** | **1,12** | **1,12** | **1,46** | **1,62** |
| `G3` | L’Atèle | 0,42 | **0,47** | **0,74** | **0,82** | **0,79** | **1,24** | **1,27** |
| `G12` | L’Ibijau | 1,31 | **2,47** | **2,42** | **2,59** | **2,62** | **2,61** | **2,61** |
| `G14` | Le Téju | 3,01 | **4,10** | **3,85** | **3,82** | **4,33** | **4,15** | **4,16** |

- **Réveil spectaculaire des moteurs lents et des Gardiens sous-déclenchés** :
  - **Les 5 Nids (`M1..M5`)** gagnent **`+50 %` à `+100 %` d'activations** dès que la partie va à son terme de 8 tours (`M1 : 2,22 → 3,83`, `M2 : 3,91 → 5,88`, `M3 : 2,30 → 4,47`, `M4 : 2,78 → 4,35`, `M5 : 2,27 → 3,88`), confirmant que leur léger déficit apparent en `v7.0` tenait uniquement à la coupure prématurée du Tour 5.
  - **`G2 L'Anaconda vert`** triple ses déclenchements (`0,52` en `v7.0` arrêté → `0,74` sur `5P` 8 tours → `1,02 / 1,12` sur `5P + bonus` → **`1,46 / 1,62`** sur `4P + bonus`) au rythme exact du retour du Ratissage.
  - **`G3 L'Atèle`** triple également ses interventions (`0,42` → `0,74 / 0,82` sur `5P + bonus` → **`1,24 / 1,27`** sur `4P + bonus`).
  - **`G12 L'Ibijau`** double presque sur 8 tours (`1,31` → `2,47`), et illustre finement la différence entre `1d6` (`2,42`, aucun dé écarté sur la pioche bonus) et **`max(2d6)` (`2,59` sur `5P`, `2,61` sur `4P`)** où le dé `min(2d6)` écarté par la machine bonus offre une cible supplémentaire à l'Ibijau.
  - **`G14 Le Téju`** passe de `3,01` à **`3,82–4,33` activations par partie présente**.

#### Annexe — Activations sur 8 tours complets de l'ensemble des 30 tuiles (`B2`, par partie présente)

| Slot | Tuile | `v7.0` arrêté | `5P · Aucune` *(Témoin v7.0)* | `5P · +1d6` | `5P · +max(2d6)` | `4P · Aucune` | `4P · +1d6` | `4P · +max(2d6)` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | Le Jaguar | 1,69 | 2,11 | 2,17 | 2,23 | 2,31 | 2,42 | 2,50 |
| `G2` | L’Anaconda vert | 0,52 | 0,74 | 1,02 | 1,12 | 1,12 | 1,46 | 1,62 |
| `G3` | L’Atèle | 0,42 | 0,47 | 0,74 | 0,82 | 0,79 | 1,24 | 1,27 |
| `G4` | L’Ara rouge | 2,02 | 2,23 | 2,80 | 2,89 | 3,04 | 3,78 | 3,94 |
| `G5` | L’Iguane vert | 4,19 | 5,81 | 5,51 | 5,53 | 5,96 | 5,70 | 5,65 |
| `G6` | Le Toucan toco | 1,70 | 2,08 | 2,30 | 2,28 | 2,80 | 2,99 | 3,06 |
| `G7` | Le Tapir | 1,80 | 2,07 | 2,92 | 2,92 | 2,85 | 3,67 | 3,56 |
| `G8` | Le Boto | 2,80 | 4,14 | 4,07 | 3,96 | 4,06 | 3,91 | 3,93 |
| `G9` | Le Caïman noir | 2,95 | 3,78 | 3,83 | 3,98 | 4,15 | 4,24 | 4,43 |
| `G10` | Le Serpent Corail | 3,30 | 5,09 | 5,21 | 5,33 | 5,38 | 5,53 | 5,59 |
| `G11` | Le Martin-pêcheur | 2,04 | 3,22 | 3,11 | 3,15 | 3,53 | 3,36 | 3,42 |
| `G12` | L’Ibijau | 1,31 | 2,47 | 2,42 | 2,59 | 2,62 | 2,61 | 2,61 |
| `G13` | Le Singe-Capucin | 3,13 | 5,23 | 5,14 | 5,01 | 5,39 | 5,34 | 5,28 |
| `G14` | Le Téju | 3,01 | 4,10 | 3,85 | 3,82 | 4,33 | 4,15 | 4,16 |
| `G15` | Le Colibri | 1,32 | 2,22 | 2,16 | 2,18 | 2,56 | 2,48 | 2,46 |
| `R1` | La Liane des Esprits | 1,80 | 2,72 | 2,50 | 2,45 | 3,02 | 2,65 | 2,67 |
| `R2` | Les Contreforts de la Samaúma | 2,45 | 4,46 | 4,36 | 4,24 | 4,48 | 4,50 | 4,47 |
| `R3` | La Vision du Chamane-Jaguar | 1,95 | 2,81 | 2,85 | 2,90 | 3,07 | 2,98 | 2,92 |
| `R4` | La Pirogue-Anaconda des ancêtres | 1,97 | 3,83 | 3,78 | 3,77 | 3,93 | 3,76 | 3,76 |
| `R5` | Le Ciel à deux eaux | 2,16 | 4,10 | 4,08 | 4,02 | 4,33 | 4,27 | 4,22 |
| `R6` | Le Rite de la Tucandeira | 1,65 | 2,85 | 2,62 | 2,53 | 3,03 | 2,83 | 2,81 |
| `R7` | Le Curupira | 4,12 | 5,78 | 6,34 | 6,60 | 5,95 | 6,51 | 6,73 |
| `R8` | La Boiúna | 4,72 | 6,31 | 7,42 | 7,97 | 6,51 | 7,47 | 8,00 |
| `R9` | La Matinta Pereira | 3,21 | 4,56 | 4,52 | 4,64 | 4,83 | 4,84 | 4,82 |
| `R10` | La Rivière des lucioles | 2,81 | 4,87 | 4,90 | 5,00 | 5,03 | 5,03 | 5,12 |
| `M1` | La Castanheira | 2,22 | 3,83 | 3,47 | 3,46 | 3,95 | 3,66 | 3,59 |
| `M2` | L’Entonnoir des Fourmis-lions | 3,91 | 5,88 | 5,76 | 5,69 | 6,07 | 5,97 | 5,98 |
| `M3` | Le Bivouac des Légionnaires | 2,30 | 4,47 | 4,34 | 4,40 | 4,67 | 4,42 | 4,39 |
| `M4` | Le Rucher des Mélipones | 2,78 | 4,35 | 4,16 | 4,08 | 4,49 | 4,28 | 4,29 |
| `M5` | La Souche-lanterne | 2,27 | 3,88 | 3,71 | 3,62 | 4,07 | 3,74 | 3,73 |

---

## 3. Sélection de 13 traces remarquables illustrant la bascule (`human_trace_1.0`)

Fichier validé aller-retour : `docs/traces/traces_campagne_v7_1_double_horizon.jsonl` (`13` trajectoires complètes 8 tours, `931` décisions exportées, directement ouvrables dans `docs/human_logger.html`).

| # | Catégorie | Bot | Variante | Assise (`rep_id`) | Clôture Jeu Édité | Issue Tour 8 | Bascule `T8 - Édité` | Repousse `Éd. → T8` |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `sextuple_crn_1_p5_12233__bonus_none` | `B2` | `P5_12233__BONUS_NONE` | `N4-HERI` (`r63`) | `REVEIL_GARDIENS` T5 (35 arb., 79,5%) | 39 arb. (88,6%) | **+4 arb.** (+9,1 pts) | 0 → 4 |
| 2 | `sextuple_crn_2_p5_12233__bonus_1d6` | `B2` | `P5_12233__BONUS_1D6` | `N4-HERI` (`r63`) | `REVE_RANG_1` T5 (29 arb., 65,9%) | 37 arb. (84,1%) | **+8 arb.** (+18,2 pts) | 0 → 8 |
| 3 | `sextuple_crn_3_p5_12233__bonus_max_2d6` | `B2` | `P5_12233__BONUS_MAX_2D6` | `N4-HERI` (`r63`) | `REVEIL_GARDIENS` T5 (31 arb., 70,5%) | 37 arb. (84,1%) | **+6 arb.** (+13,6 pts) | 0 → 6 |
| 4 | `sextuple_crn_4_p4_1233__bonus_none` | `B2` | `P4_1233__BONUS_NONE` | `N4-HERI` (`r63`) | `REVEIL_GARDIENS` T5 (25 arb., 69,4%) | 27 arb. (75,0%) | **+2 arb.** (+5,6 pts) | 0 → 2 |
| 5 | `sextuple_crn_5_p4_1233__bonus_1d6` | `B2` | `P4_1233__BONUS_1D6` | `N4-HERI` (`r63`) | `REVEIL_GARDIENS` T5 (21 arb., 58,3%) | 25 arb. (69,4%) | **+4 arb.** (+11,1 pts) | 0 → 4 |
| 6 | `sextuple_crn_6_p4_1233__bonus_max_2d6` | `B2` | `P4_1233__BONUS_MAX_2D6` | `N4-HERI` (`r63`) | `REVE_RANG_1` T6 (13 arb., 36,1%) | 25 arb. (69,4%) | **+12 arb.** (+33,3 pts) | 0 → 12 |
| 7 | `bascule_b2_gain_repousse_record` | `B2` | `P4_1233__BONUS_1D6` | `N4-HEOI` (`r79`) | `REVE_RANG_1` T6 (15 arb., 41,7%) | 28 arb. (77,8%) | **+13 arb.** (+36,1 pts) | 0 → 13 |
| 8 | `bascule_b2_erosion_post_cloture_record` | `B2` | `P5_12233__BONUS_1D6` | `N5-HOEMI` (`r174`) | `REVEIL_GARDIENS` T5 (42 arb., 76,4%) | 35 arb. (63,6%) | **-7 arb.** (-12,7 pts) | 0 → 3 |
| 9 | `bascule_b1_chute_post_victoire_record` | `B1` | `P5_12233__BONUS_MAX_2D6` | `N4-HMIO` (`r126`) | `REVEIL_GARDIENS` T6 (29 arb., 65,9%) | 22 arb. (50,0%) | **-7 arb.** (-15,9 pts) | 0 → 2 |
| 10 | `zoom_hei_sans_animaux_4p_max2d6` | `B2` | `P4_1233__BONUS_MAX_2D6` | `N3-HEI` (`r15`) | `TOUR_8_ATTEINT` T8 (25 arb., 92,6%) | 25 arb. (92,6%) | **+0 arb.** (+0,0 pts) | 5 → 5 |
| 11 | `zoom_4j_insectes_n4_mrio_4p_max2d6` | `B2` | `P4_1233__BONUS_MAX_2D6` | `N4-MRIO` (`r215`) | `TOUR_8_ATTEINT` T8 (15 arb., 41,7%) | 15 arb. (41,7%) | **+0 arb.** (+0,0 pts) | 5 → 5 |
| 12 | `b3_temporisation_temoin_5p_none` | `B3` | `P5_12233__BONUS_NONE` | `N3-ERI` (`r70`) | `REVEIL_GARDIENS` T6 (29 arb., 87,9%) | 31 arb. (93,9%) | **+2 arb.** (+6,1 pts) | 0 → 2 |
| 13 | `b3_temporisation_4p_max2d6` | `B3` | `P4_1233__BONUS_MAX_2D6` | `N3-ERI` (`r70`) | `REVEIL_GARDIENS` T7 (21 arb., 77,8%) | 23 arb. (85,2%) | **+2 arb.** (+7,4 pts) | 0 → 2 |
