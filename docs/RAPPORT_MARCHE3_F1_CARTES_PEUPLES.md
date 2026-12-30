# Marche 3 — Finaliste F1 (C3_POS_22_INS1) : Dépliage des 30 Grandes Cartes, autopsie D-LR05 et 6 Peuples

Étalon : Mode `NORMAL` (`6984` parties lues dont `5432` parties compétentes `B3` / `B4` / `B6`, `0` trios P1, réserve Marche 4 intacte : `holdout_violations = 0`, `decisions_non_retrouvees_total = 0`). Les familles de joueurs simulés sont présentées côte à côte sans moyenne inter-familles ni indice composite.

## 1. Dépliage ligne par ligne des 30 Grandes Cartes (`#01` à `#30`)

### 1.A. Présence, entrée *En jeu*, Enracinement et déclenchements sur le Volet Socle Mode Normal

Pour chacun des trois profils canoniques (`B3_ATTENTIF`, `B4_EXPERT`, `B6_ROLLOUT`, `776` parties chacun : `197` tables naturelles + `579` départs Présage pondérés `1/K_elig`), le tableau indique : `Prés.` (nombre de parties où la Carte siège sur un lien actif), `Ord.` (taux de construction ordinaire à 2 bâtisseurs), `#23` (taux de mise *En jeu* par *Le Rêve de la Cheffe*), `Enrac. (cours + DA)` (taux total d'Enracinement décomposé en cours de partie + Dernière Accalmie), et `Décl. /prés. (/jeu)` (nombre moyen d'utilisations du pouvoir par partie où la Carte est présente, puis entre parenthèses par partie où elle entre *En jeu*).

| Carte | Lien | Prés. B3/B4/B6 | Ord. B3 | `#23` B3 | Enrac. B3 (cours+DA) | Décl. B3 /prés. (/jeu) | Ord. B4 | `#23` B4 | Enrac. B4 (cours+DA) | Décl. B4 /prés. (/jeu) | Ord. B6 | `#23` B6 | Enrac. B6 (cours+DA) | Décl. B6 /prés. (/jeu) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `#01` Le Caïman noir | `R->M` | 280/280/280 | 27,5 % | 5,6 % | 30,1 % (27,8 %+2,3 %) | 1,16 (3,50) | 4,7 % | 12,5 % | 13,1 % (9,3 %+3,8 %) | 0,44 (2,59) | 39,3 % | 6,5 % | 33,9 % (5,0 %+28,8 %) | 1,62 (3,54) |
| `#02` Le Jaguar | `M->R` | 280/280/280 | 0,3 % | 2,2 % | 1,7 % (1,3 %+0,4 %) | 0,00 (0,00) | 0,0 % | 1,8 % | 1,8 % (1,6 %+0,3 %) | 0,00 (0,00) | 37,9 % | 6,4 % | 19,7 % (7,3 %+12,4 %) | 0,91 (2,06) |
| `#03` L'Atèle | `M->O` | 280/280/280 | 24,1 % | 0,9 % | 24,7 % (24,0 %+0,8 %) | 0,02 (0,07) | 3,3 % | 4,3 % | 6,4 % (6,4 %+0,0 %) | 0,02 (0,33) | 25,5 % | 4,8 % | 24,8 % (15,6 %+9,2 %) | 0,49 (1,62) |
| `#04` La Harpie féroce | `O->M` | 280/280/280 | 0,3 % | 3,6 % | 2,9 % (1,7 %+1,2 %) | 0,00 (0,00) | 0,0 % | 1,4 % | 0,8 % (0,8 %+0,0 %) | 0,00 (0,00) | 54,3 % | 7,4 % | 53,8 % (19,6 %+34,2 %) | 2,20 (3,57) |
| `#05` Le Toucan toco | `O->R` | 280/280/280 | 24,8 % | 0,8 % | 24,4 % (24,1 %+0,3 %) | 0,01 (0,02) | 4,4 % | 6,4 % | 9,2 % (6,6 %+2,5 %) | 0,05 (0,43) | 22,5 % | 7,4 % | 24,2 % (14,3 %+9,9 %) | 0,50 (1,68) |
| `#06` L'Iguane vert | `R->O` | 280/280/280 | 2,2 % | 2,6 % | 3,5 % (3,5 %+0,0 %) | 0,00 (0,00) | 0,0 % | 0,8 % | 0,0 % (0,0 %+0,0 %) | 0,02 (3,00) | 59,2 % | 5,4 % | 50,1 % (11,2 %+38,9 %) | 3,14 (4,87) |
| `#07` Le Tapir | `M->H` | 234/234/234 | 4,6 % | 1,8 % | 5,2 % (4,6 %+0,7 %) | 0,03 (0,51) | 0,0 % | 2,1 % | 1,3 % (0,8 %+0,5 %) | 0,01 (0,62) | 46,0 % | 6,8 % | 43,0 % (24,7 %+18,4 %) | 0,41 (0,79) |
| `#08` Le Boto | `M->E` | 234/234/234 | 4,6 % | 1,4 % | 2,9 % (1,0 %+1,8 %) | 0,10 (1,65) | 0,8 % | 1,0 % | 0,3 % (0,3 %+0,0 %) | 0,03 (1,71) | 54,0 % | 8,9 % | 13,4 % (6,0 %+7,4 %) | 1,25 (1,98) |
| `#09` L'Anaconda vert | `R->H` | 234/234/234 | 0,8 % | 2,0 % | 2,3 % (0,8 %+1,6 %) | 0,01 (0,29) | 0,8 % | 1,6 % | 1,2 % (0,4 %+0,8 %) | 0,06 (2,50) | 45,4 % | 4,0 % | 26,9 % (5,2 %+21,8 %) | 1,12 (2,27) |
| `#10` La Matamata | `R->E` | 234/234/234 | 2,3 % | 4,2 % | 3,9 % (3,9 %+0,0 %) | 0,09 (1,35) | 2,3 % | 14,9 % | 9,2 % (4,2 %+5,1 %) | 0,28 (1,60) | 44,2 % | 4,8 % | 16,3 % (4,0 %+12,3 %) | 0,67 (1,36) |
| `#11` L'Ara rouge | `O->H` | 234/234/234 | 1,3 % | 3,5 % | 3,0 % (2,2 %+0,8 %) | 0,00 (0,00) | 0,8 % | 4,2 % | 4,2 % (4,2 %+0,0 %) | 0,00 (0,00) | 27,2 % | 21,3 % | 35,8 % (20,7 %+15,1 %) | 0,86 (1,77) |
| `#12` L'Ibijau | `O->E` | 234/234/234 | 3,9 % | 0,8 % | 3,9 % (2,3 %+1,6 %) | 0,10 (2,17) | 0,8 % | 0,8 % | 1,6 % (1,6 %+0,0 %) | 0,03 (2,00) | 37,1 % | 6,1 % | 27,7 % (19,1 %+8,6 %) | 0,58 (1,35) |
| `#13` Le Tamanoir | `M->I` | 268/268/268 | 19,1 % | 0,0 % | 18,2 % (17,8 %+0,4 %) | 0,13 (0,67) | 6,3 % | 0,0 % | 6,3 % (6,3 %+0,0 %) | 0,04 (0,64) | 34,8 % | 9,0 % | 29,8 % (16,2 %+13,6 %) | 0,60 (1,37) |
| `#14` Le Téju | `R->I` | 268/268/268 | 23,0 % | 0,0 % | 19,9 % (18,3 %+1,6 %) | 0,01 (0,03) | 5,1 % | 0,0 % | 3,3 % (3,1 %+0,3 %) | 0,02 (0,33) | 21,7 % | 5,1 % | 15,8 % (3,8 %+12,0 %) | 0,43 (1,62) |
| `#15` Le Colibri | `O->I` | 268/268/268 | 22,5 % | 0,0 % | 19,7 % (19,7 %+0,0 %) | 0,03 (0,12) | 7,2 % | 0,0 % | 7,2 % (7,2 %+0,0 %) | 0,02 (0,35) | 27,1 % | 6,1 % | 26,7 % (20,4 %+6,3 %) | 0,41 (1,24) |
| `#16` La Termitière-Cathédrale | `I->M` | 268/268/268 | 9,1 % | 10,4 % | 17,0 % (14,5 %+2,5 %) | 0,27 (1,38) | 1,3 % | 22,2 % | 20,7 % (18,1 %+2,6 %) | 0,27 (1,14) | 53,0 % | 8,9 % | 49,2 % (28,6 %+20,6 %) | 1,67 (2,70) |
| `#17` Le Bivouac des Légionnaires | `I->R` | 268/268/268 | 6,5 % | 6,0 % | 8,0 % (6,6 %+1,4 %) | 0,28 (2,21) | 1,3 % | 17,1 % | 15,8 % (12,5 %+3,3 %) | 0,30 (1,60) | 65,0 % | 8,3 % | 57,9 % (21,1 %+36,8 %) | 3,09 (4,21) |
| `#18` Le Guêpier des Hautes Cimes | `I->O` | 268/268/268 | 6,1 % | 5,1 % | 7,5 % (5,6 %+2,0 %) | 0,19 (1,73) | 0,0 % | 12,3 % | 11,3 % (8,1 %+3,1 %) | 0,14 (1,10) | 45,8 % | 2,6 % | 33,0 % (19,1 %+13,9 %) | 1,01 (2,08) |
| `#19` La Ruche des Mélipones | `I->H` | 274/274/274 | 33,5 % | 2,8 % | 28,8 % (28,4 %+0,4 %) | 1,28 (3,52) | 7,2 % | 13,3 % | 15,8 % (12,6 %+3,2 %) | 0,61 (2,98) | 64,9 % | 10,1 % | 41,1 % (14,0 %+27,0 %) | 3,78 (5,05) |
| `#20` Les Jardins des Coupe-Feuilles | `I->E` | 274/274/274 | 33,8 % | 1,2 % | 30,7 % (29,1 %+1,6 %) | 1,14 (3,27) | 5,0 % | 8,4 % | 10,8 % (10,4 %+0,5 %) | 0,46 (3,45) | 54,5 % | 8,9 % | 35,5 % (17,8 %+17,7 %) | 2,37 (3,74) |
| `#21` Le Rêve de la Guerrière | `H->M` | 234/234/234 | 58,9 % | 1,2 % | 0,8 % (0,8 %+0,0 %) | 0,67 (1,11) | 66,3 % | 4,0 % | 0,0 % (0,0 %+0,0 %) | 0,14 (0,20) | 93,0 % | 0,0 % | 24,1 % (24,1 %+0,0 %) | 3,47 (3,73) |
| `#22` Le Rêve de l'Activiste | `H->R` | 234/234/234 | 57,4 % | 1,8 % | 25,2 % (25,2 %+0,0 %) | 0,76 (1,29) | 67,5 % | 1,6 % | 22,1 % (22,1 %+0,0 %) | 0,94 (1,36) | 94,7 % | 0,0 % | 80,7 % (80,7 %+0,0 %) | 2,14 (2,26) |
| `#23` Le Rêve de la Cheffe | `H->O` | 234/234/234 | 55,3 % | 0,0 % | 23,2 % (23,2 %+0,0 %) | 0,67 (1,21) | 69,4 % | 0,0 % | 49,1 % (49,1 %+0,0 %) | 1,51 (2,18) | 91,9 % | 0,0 % | 77,8 % (77,8 %+0,0 %) | 1,94 (2,11) |
| `#24` Le Rêve du Chamane | `H->E` | 292/292/292 | 49,8 % | 2,0 % | 24,4 % (24,4 %+0,0 %) | 0,82 (1,59) | 63,6 % | 5,7 % | 47,9 % (47,9 %+0,0 %) | 1,72 (2,48) | 88,9 % | 6,8 % | 77,1 % (77,1 %+0,0 %) | 2,23 (2,33) |
| `#25` Le Rêve de la Petite Fille | `H->I` | 274/274/274 | 61,8 % | 0,7 % | 30,6 % (30,6 %+0,0 %) | 0,27 (0,43) | 73,4 % | 1,4 % | 51,0 % (51,0 %+0,0 %) | 0,33 (0,44) | 87,4 % | 3,4 % | 53,7 % (53,7 %+0,0 %) | 0,76 (0,84) |
| `#26` L'Esprit aux Pas Inversés | `E->M` | 234/234/234 | 39,5 % | 1,6 % | 18,7 % (18,7 %+0,0 %) | 0,81 (1,97) | 47,0 % | 4,6 % | 41,1 % (41,1 %+0,0 %) | 2,51 (4,86) | 78,8 % | 5,9 % | 41,6 % (41,6 %+0,0 %) | 2,03 (2,40) |
| `#27` La Mère des Eaux Noires | `E->R` | 234/234/234 | 41,2 % | 1,8 % | 18,2 % (18,2 %+0,0 %) | 0,34 (0,79) | 46,1 % | 1,0 % | 33,5 % (33,5 %+0,0 %) | 0,68 (1,44) | 70,3 % | 5,4 % | 36,1 % (36,1 %+0,0 %) | 0,94 (1,25) |
| `#28` Le Siffleur des Brumes | `E->O` | 234/234/234 | 38,6 % | 0,5 % | 23,9 % (23,9 %+0,0 %) | 0,25 (0,65) | 46,9 % | 3,5 % | 45,4 % (45,4 %+0,0 %) | 0,52 (1,04) | 63,0 % | 3,9 % | 46,2 % (46,2 %+0,0 %) | 0,53 (0,78) |
| `#29` L'Aïeule d'Écorce | `E->H` | 292/292/292 | 62,2 % | 0,8 % | 8,3 % (8,3 %+0,0 %) | 0,91 (1,44) | 60,3 % | 0,7 % | 5,7 % (5,7 %+0,0 %) | 1,46 (2,40) | 64,1 % | 10,2 % | 3,3 % (3,3 %+0,0 %) | 0,95 (1,28) |
| `#30` Le Tisseur de Lucioles | `E->I` | 274/274/274 | 35,9 % | 1,6 % | 14,2 % (14,2 %+0,0 %) | 1,50 (4,00) | 47,8 % | 0,8 % | 35,0 % (35,0 %+0,0 %) | 1,55 (3,19) | 56,3 % | 8,4 % | 20,0 % (20,0 %+0,0 %) | 2,08 (3,21) |

### 1.B. Protocole P1

- Aucun trio P1 dédié dans ce lot : la lecture des 30 Cartes s'appuie sur les taux complets de construction, d'Enracinement et d'utilisation de la Section 1.A et de la Section 2.

## 2. Autopsie exacte des `270` occurrences `D-LR05` du Lecteur 2

### 2.A. Condition exacte évaluée par `D-LR05` et ventilation par tour d'arrêt, famille et taille

- **Condition exacte dans `analysis/lecteurs_v1/lecteur2_garde_fou.py` (`_analyser_familles_capteurs`, lignes 511–515) :** `D-LR05` est un compteur **par partie** (et non par Carte). Sur chacune des `5432` parties compétentes Mode Normal (`B3`, `B4`, `B6`), il s'incrémente de `1` lorsque le journal de la partie ne contient aucune opération `ENTREE_EN_JEU_CONSTRUCTION` avec `mode=ORDINAIRE` (c'est-à-dire zéro chantier ordinaire achevé au cours de la partie).
- **Vérification globale sur les 30 Cartes :** **aucune des 30 Cartes n'est tombée à `0` construction globale** sur les `5432` parties compétentes (le minimum global d'entrées *En jeu* toutes familles compétentes confondues est `#12` avec **`253` entrées *En jeu***). Les `270` cas `D-LR05` désignent exclusivement des parties individuelles achevées sans chantier ordinaire (dont `61` parties arrêtées avant le Tour 7 par un Présage et `209` parties allées au Tour 7 ; mises *En jeu* via `#23` dans ces parties : `0`, car `#23` requiert elle-même une construction ordinaire préalable).

| Ventilation `D-LR05` par taille | 3J | 4J | 5J | 6J | Total |
| --- | --- | --- | --- | --- | --- |
| Arrêt `T1–T3` | 0 | 2 | 0 | 0 | 2 |
| Arrêt `T4` | 1 | 5 | 3 | 5 | 14 |
| Arrêt `T5–T6` | 7 | 18 | 16 | 4 | 45 |
| Terme `T7` | 41 | 57 | 94 | 17 | 209 |
| **Total `D-LR05`** | **49** | **82** | **113** | **26** | **270** |

| Ventilation `D-LR05` par famille | `T1–T3` | `T4` | `T5–T6` | `T7` | Total |
| --- | --- | --- | --- | --- | --- |
| Famille `B3` (`B3_ATTENTIF` + `B3_SANS_APPARIEMENT`) | 0 | 3 | 12 | 51 | 66 |
| Famille `B4` (`B4_EXPERT` + `B4_SANS_APPARIEMENT`) | 1 | 10 | 33 | 154 | 198 |
| Famille `B6` (`B6_ROLLOUT` x1 / x2 / x4) | 1 | 1 | 0 | 4 | 6 |

### 2.B. Ventilation par Carte (`#01..#30`) : présence dans les cas `D-LR05` vs constructions globales sur les `5432` parties compétentes

| Carte | Présences sur `5432` parties comp. | Construite Ord. (comp.) | Mise En jeu `#23` (comp.) | Total entrées *En jeu* (`B3` / `B4` / `B6`) | Cas `D-LR05` où la Carte était sur la table (`T1–T3` / `T4` / `T5–T6` / `T7` = Total) |
| --- | --- | --- | --- | --- | --- |
| `#01` Le Caïman noir | 1960 | 517 | 132 | 649 (175 / 130 / 344) | 0 / 4 / 15 / 83 = **102** |
| `#02` Le Jaguar | 1960 | 330 | 106 | 436 (14 / 26 / 396) | 0 / 4 / 15 / 83 = **102** |
| `#03` L'Atèle | 1960 | 388 | 63 | 451 (145 / 87 / 219) | 2 / 9 / 26 / 90 = **127** |
| `#04` La Harpie féroce | 1960 | 532 | 75 | 607 (15 / 9 / 583) | 2 / 9 / 26 / 90 = **127** |
| `#05` Le Toucan toco | 1960 | 395 | 63 | 458 (145 / 98 / 215) | 0 / 7 / 21 / 89 = **117** |
| `#06` L'Iguane vert | 1960 | 490 | 57 | 547 (15 / 12 / 520) | 0 / 7 / 21 / 89 = **117** |
| `#07` Le Tapir | 1638 | 366 | 51 | 417 (17 / 12 / 388) | 0 / 6 / 2 / 15 = **23** |
| `#08` Le Boto | 1638 | 395 | 88 | 483 (13 / 13 / 457) | 2 / 3 / 15 / 63 = **83** |
| `#09` L'Anaconda vert | 1638 | 380 | 36 | 416 (5 / 11 / 400) | 0 / 4 / 2 / 19 = **25** |
| `#10` La Matamata | 1638 | 310 | 132 | 442 (27 / 75 / 340) | 0 / 1 / 14 / 80 = **95** |
| `#11` L'Ara rouge | 1638 | 198 | 172 | 370 (11 / 27 / 332) | 0 / 3 / 7 / 22 = **32** |
| `#12` L'Ibijau | 1638 | 219 | 34 | 253 (10 / 7 / 236) | 0 / 3 / 8 / 79 = **90** |
| `#13` Le Tamanoir | 1876 | 445 | 71 | 516 (130 / 75 / 311) | 0 / 4 / 22 / 99 = **125** |
| `#14` Le Téju | 1876 | 376 | 62 | 438 (146 / 77 / 215) | 0 / 12 / 24 / 75 = **111** |
| `#15` Le Colibri | 1876 | 428 | 45 | 473 (142 / 90 / 241) | 2 / 6 / 16 / 90 = **114** |
| `#16` La Termitière-Cathédrale | 1876 | 499 | 201 | 700 (94 / 112 / 494) | 0 / 4 / 22 / 99 = **125** |
| `#17` Le Bivouac des Légionnaires | 1876 | 617 | 179 | 796 (85 / 112 / 599) | 0 / 12 / 24 / 75 = **111** |
| `#18` Le Guêpier des Hautes Cimes | 1876 | 417 | 109 | 526 (57 / 74 / 395) | 2 / 6 / 16 / 90 = **114** |
| `#19` La Ruche des Mélipones | 1918 | 888 | 127 | 1015 (196 / 156 / 663) | 0 / 1 / 4 / 17 = **22** |
| `#20` Les Jardins des Coupe-Feuilles | 1918 | 776 | 87 | 863 (189 / 138 / 536) | 2 / 3 / 20 / 81 = **106** |
| `#21` Le Rêve de la Guerrière | 1638 | 1187 | 18 | 1205 (274 / 294 / 637) | 0 / 6 / 2 / 15 = **23** |
| `#22` Le Rêve de l'Activiste | 1638 | 1189 | 14 | 1203 (268 / 279 / 656) | 0 / 4 / 2 / 19 = **25** |
| `#23` Le Rêve de la Cheffe | 1638 | 1193 | 0 | 1193 (245 / 288 / 660) | 0 / 3 / 7 / 22 = **32** |
| `#24` Le Rêve du Chamane | 2044 | 1414 | 82 | 1496 (288 / 356 / 852) | 0 / 2 / 1 / 21 = **24** |
| `#25` Le Rêve de la Petite Fille | 1918 | 1384 | 52 | 1436 (313 / 374 / 749) | 0 / 1 / 4 / 17 = **22** |
| `#26` L'Esprit aux Pas Inversés | 1638 | 956 | 67 | 1023 (189 / 236 / 598) | 2 / 3 / 15 / 63 = **83** |
| `#27` La Mère des Eaux Noires | 1638 | 879 | 53 | 932 (186 / 213 / 533) | 0 / 1 / 14 / 80 = **95** |
| `#28` Le Siffleur des Brumes | 1638 | 852 | 35 | 887 (183 / 220 / 484) | 0 / 3 / 8 / 79 = **90** |
| `#29` L'Aïeule d'Écorce | 2044 | 1284 | 69 | 1353 (357 / 335 / 661) | 0 / 2 / 1 / 21 = **24** |
| `#30` Le Tisseur de Lucioles | 1918 | 924 | 72 | 996 (208 / 258 / 530) | 2 / 3 / 20 / 81 = **106** |

## 3. Bilan détaillé des 6 Peuples par taille (`3J / 4J / 5J / 6J`) et par famille (`B3`, `B4`, `B6`)

Pour chaque Peuple lorsqu'il est assis à la table, les tableaux présentent séparément par famille (`B3`, `B4`, `B6`) et par taille (`3J`, `4J`, `5J`, `6J`) : le **ratio collectif moyen** de la table, la **survie moyenne de son propre secteur** sur `11` Arbres initiaux (en Arbres et en `%`, **avant Repousse** puis **après Repousse** en répartissant les conversions effectives au prorata des Souches survivantes de chaque secteur, sans artefact d'ordre universel), ainsi que la **fréquence de Coupe rase de son Cœur** (`action = COUPE_RASE` sur la parcelle `5` de son secteur, isolée des Coupes rases du Patron sur les parcelles `1..4`) dès le **Tour 1** d'une part et sur **toute la partie** d'autre part.

### 3.B3. Famille `B3` (`B3_ATTENTIF` & `B3_SANS_APPARIEMENT`)

| Peuple & indicateur | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- |
| **Mammifères** — Ratio collectif table | 62,6 % (n=56) | 60,8 % (n=208) | 62,0 % (n=480) | 61,7 % (n=552) |
| Mammifères — Secteur avant Repousse | 6,86/11 (62,4 %) | 6,95/11 (63,2 %) | 7,56/11 (68,8 %) | 8,15/11 (74,1 %) |
| Mammifères — Secteur après Repousse | 7,13/11 (64,8 %) | 7,29/11 (66,2 %) | 7,87/11 (71,6 %) | 8,46/11 (76,9 %) |
| Mammifères — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 51,4 % | T1 : 0,0 % · Partie : 38,2 % | T1 : 0,0 % · Partie : 31,8 % | T1 : 0,0 % · Partie : 20,0 % |
| **Reptiles** — Ratio collectif table | 65,4 % (n=56) | 61,8 % (n=208) | 62,2 % (n=480) | 61,7 % (n=552) |
| Reptiles — Secteur avant Repousse | 7,61/11 (69,2 %) | 7,43/11 (67,5 %) | 7,44/11 (67,6 %) | 7,02/11 (63,8 %) |
| Reptiles — Secteur après Repousse | 7,88/11 (71,6 %) | 7,77/11 (70,7 %) | 7,77/11 (70,7 %) | 7,33/11 (66,6 %) |
| Reptiles — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 36,1 % | T1 : 0,0 % · Partie : 33,4 % | T1 : 0,0 % · Partie : 32,8 % | T1 : 0,0 % · Partie : 35,0 % |
| **Oiseaux** — Ratio collectif table | 61,0 % (n=56) | 59,8 % (n=208) | 61,4 % (n=480) | 61,7 % (n=552) |
| Oiseaux — Secteur avant Repousse | 6,07/11 (55,2 %) | 5,47/11 (49,7 %) | 5,81/11 (52,8 %) | 5,77/11 (52,5 %) |
| Oiseaux — Secteur après Repousse | 6,45/11 (58,6 %) | 5,86/11 (53,3 %) | 6,20/11 (56,3 %) | 6,16/11 (56,0 %) |
| Oiseaux — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 55,6 % | T1 : 0,0 % · Partie : 58,4 % | T1 : 0,0 % · Partie : 54,9 % | T1 : 0,1 % · Partie : 55,2 % |
| **Humains** — Ratio collectif table | 61,3 % (n=50) | 60,9 % (n=198) | 61,7 % (n=468) | 61,7 % (n=552) |
| Humains — Secteur avant Repousse | 5,50/11 (50,0 %) | 5,90/11 (53,7 %) | 5,63/11 (51,1 %) | 5,46/11 (49,7 %) |
| Humains — Secteur après Repousse | 6,04/11 (54,9 %) | 6,26/11 (57,0 %) | 5,99/11 (54,4 %) | 5,83/11 (53,0 %) |
| Humains — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 60,0 % | T1 : 0,0 % · Partie : 51,4 % | T1 : 0,0 % · Partie : 58,3 % | T1 : 0,0 % · Partie : 57,8 % |
| **Entités** — Ratio collectif table | 63,9 % (n=50) | 60,8 % (n=198) | 61,0 % (n=468) | 61,7 % (n=552) |
| Entités — Secteur avant Repousse | 7,33/11 (66,7 %) | 6,59/11 (59,9 %) | 6,65/11 (60,4 %) | 6,64/11 (60,4 %) |
| Entités — Secteur après Repousse | 7,80/11 (70,9 %) | 6,94/11 (63,1 %) | 6,96/11 (63,3 %) | 6,85/11 (62,3 %) |
| Entités — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 38,3 % | T1 : 0,0 % · Partie : 46,7 % | T1 : 0,0 % · Partie : 48,4 % | T1 : 0,0 % · Partie : 45,9 % |
| **Insectes** — Ratio collectif table | 62,9 % (n=68) | 59,7 % (n=228) | 61,5 % (n=504) | 61,7 % (n=552) |
| Insectes — Secteur avant Repousse | 5,97/11 (54,3 %) | 5,45/11 (49,5 %) | 5,54/11 (50,4 %) | 5,82/11 (52,9 %) |
| Insectes — Secteur après Repousse | 6,38/11 (58,0 %) | 5,96/11 (54,2 %) | 5,92/11 (53,8 %) | 6,10/11 (55,5 %) |
| Insectes — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 64,6 % | T1 : 1,2 % · Partie : 61,0 % | T1 : 0,0 % · Partie : 59,0 % | T1 : 0,0 % · Partie : 60,5 % |

### 3.B4. Famille `B4` (`B4_EXPERT` & `B4_SANS_APPARIEMENT`)

| Peuple & indicateur | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- |
| **Mammifères** — Ratio collectif table | 61,7 % (n=56) | 61,4 % (n=208) | 63,7 % (n=480) | 65,0 % (n=552) |
| Mammifères — Secteur avant Repousse | 6,96/11 (63,3 %) | 7,49/11 (68,1 %) | 7,91/11 (71,9 %) | 8,19/11 (74,5 %) |
| Mammifères — Secteur après Repousse | 7,19/11 (65,4 %) | 7,90/11 (71,8 %) | 8,26/11 (75,1 %) | 8,59/11 (78,1 %) |
| Mammifères — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 52,8 % | T1 : 0,0 % · Partie : 32,8 % | T1 : 0,0 % · Partie : 25,4 % | T1 : 0,0 % · Partie : 21,5 % |
| **Reptiles** — Ratio collectif table | 69,7 % (n=56) | 64,1 % (n=208) | 64,0 % (n=480) | 65,0 % (n=552) |
| Reptiles — Secteur avant Repousse | 8,76/11 (79,7 %) | 7,66/11 (69,7 %) | 7,62/11 (69,2 %) | 7,56/11 (68,8 %) |
| Reptiles — Secteur après Repousse | 8,95/11 (81,3 %) | 7,97/11 (72,5 %) | 7,92/11 (72,0 %) | 7,95/11 (72,2 %) |
| Reptiles — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 19,4 % | T1 : 0,0 % · Partie : 32,8 % | T1 : 0,0 % · Partie : 33,6 % | T1 : 0,0 % · Partie : 31,6 % |
| **Oiseaux** — Ratio collectif table | 61,9 % (n=56) | 61,9 % (n=208) | 62,8 % (n=480) | 65,0 % (n=552) |
| Oiseaux — Secteur avant Repousse | 5,64/11 (51,3 %) | 5,70/11 (51,8 %) | 6,01/11 (54,6 %) | 5,79/11 (52,6 %) |
| Oiseaux — Secteur après Repousse | 6,16/11 (56,0 %) | 6,02/11 (54,7 %) | 6,45/11 (58,6 %) | 6,24/11 (56,8 %) |
| Oiseaux — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 55,6 % | T1 : 0,0 % · Partie : 58,4 % | T1 : 0,0 % · Partie : 52,1 % | T1 : 0,0 % · Partie : 55,8 % |
| **Humains** — Ratio collectif table | 66,0 % (n=50) | 63,9 % (n=198) | 64,3 % (n=468) | 65,0 % (n=552) |
| Humains — Secteur avant Repousse | 6,32/11 (57,4 %) | 5,86/11 (53,3 %) | 5,64/11 (51,3 %) | 5,67/11 (51,5 %) |
| Humains — Secteur après Repousse | 6,96/11 (63,3 %) | 6,42/11 (58,4 %) | 6,07/11 (55,2 %) | 6,13/11 (55,8 %) |
| Humains — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 43,3 % | T1 : 0,0 % · Partie : 51,8 % | T1 : 0,0 % · Partie : 59,5 % | T1 : 0,0 % · Partie : 54,7 % |
| **Entités** — Ratio collectif table | 64,1 % (n=50) | 62,5 % (n=198) | 62,8 % (n=468) | 65,0 % (n=552) |
| Entités — Secteur avant Repousse | 7,25/11 (65,9 %) | 6,67/11 (60,6 %) | 6,86/11 (62,4 %) | 7,11/11 (64,7 %) |
| Entités — Secteur après Repousse | 7,51/11 (68,3 %) | 6,94/11 (63,1 %) | 7,11/11 (64,6 %) | 7,41/11 (67,4 %) |
| Entités — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 48,3 % | T1 : 0,0 % · Partie : 46,7 % | T1 : 0,0 % · Partie : 44,3 % | T1 : 0,0 % · Partie : 34,7 % |
| **Insectes** — Ratio collectif table | 63,8 % (n=68) | 62,0 % (n=228) | 63,0 % (n=504) | 65,0 % (n=552) |
| Insectes — Secteur avant Repousse | 5,54/11 (50,4 %) | 5,74/11 (52,1 %) | 5,75/11 (52,3 %) | 6,12/11 (55,7 %) |
| Insectes — Secteur après Repousse | 6,13/11 (55,8 %) | 6,14/11 (55,8 %) | 6,09/11 (55,3 %) | 6,55/11 (59,5 %) |
| Insectes — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 66,7 % | T1 : 1,2 % · Partie : 61,3 % | T1 : 0,0 % · Partie : 59,4 % | T1 : 0,0 % · Partie : 54,4 % |

### 3.B6. Famille `B6` (`B6_ROLLOUT` x1, x2 & x4)

| Peuple & indicateur | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- |
| **Mammifères** — Ratio collectif table | 74,2 % (n=84) | 72,5 % (n=312) | 73,7 % (n=720) | 75,1 % (n=828) |
| Mammifères — Secteur avant Repousse | 6,83/11 (62,1 %) | 6,71/11 (61,0 %) | 6,74/11 (61,3 %) | 6,97/11 (63,3 %) |
| Mammifères — Secteur après Repousse | 7,55/11 (68,6 %) | 7,71/11 (70,1 %) | 7,77/11 (70,7 %) | 8,10/11 (73,6 %) |
| Mammifères — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 43,5 % | T1 : 0,0 % · Partie : 38,3 % | T1 : 0,0 % · Partie : 38,4 % | T1 : 0,0 % · Partie : 32,9 % |
| **Reptiles** — Ratio collectif table | 76,4 % (n=84) | 72,9 % (n=312) | 74,6 % (n=720) | 75,1 % (n=828) |
| Reptiles — Secteur avant Repousse | 8,55/11 (77,7 %) | 7,55/11 (68,6 %) | 8,06/11 (73,3 %) | 8,13/11 (73,9 %) |
| Reptiles — Secteur après Repousse | 8,91/11 (81,0 %) | 8,27/11 (75,2 %) | 8,82/11 (80,2 %) | 8,98/11 (81,7 %) |
| Reptiles — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 19,4 % | T1 : 0,0 % · Partie : 29,3 % | T1 : 0,0 % · Partie : 23,7 % | T1 : 0,0 % · Partie : 21,9 % |
| **Oiseaux** — Ratio collectif table | 73,3 % (n=84) | 71,9 % (n=312) | 73,8 % (n=720) | 75,1 % (n=828) |
| Oiseaux — Secteur avant Repousse | 6,94/11 (63,1 %) | 6,94/11 (63,1 %) | 6,99/11 (63,6 %) | 6,81/11 (61,9 %) |
| Oiseaux — Secteur après Repousse | 7,87/11 (71,5 %) | 7,63/11 (69,3 %) | 7,85/11 (71,3 %) | 7,78/11 (70,7 %) |
| Oiseaux — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 32,4 % | T1 : 0,0 % · Partie : 38,7 % | T1 : 0,0 % · Partie : 34,6 % | T1 : 0,2 % · Partie : 36,7 % |
| **Humains** — Ratio collectif table | 72,2 % (n=75) | 72,5 % (n=297) | 74,4 % (n=702) | 75,1 % (n=828) |
| Humains — Secteur avant Repousse | 7,54/11 (68,6 %) | 6,98/11 (63,5 %) | 6,96/11 (63,3 %) | 6,86/11 (62,4 %) |
| Humains — Secteur après Repousse | 7,85/11 (71,3 %) | 7,84/11 (71,3 %) | 7,94/11 (72,2 %) | 7,87/11 (71,6 %) |
| Humains — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 35,6 % | T1 : 0,0 % · Partie : 36,5 % | T1 : 0,0 % · Partie : 36,8 % | T1 : 0,0 % · Partie : 35,5 % |
| **Entités** — Ratio collectif table | 73,5 % (n=75) | 73,8 % (n=297) | 74,9 % (n=702) | 75,1 % (n=828) |
| Entités — Secteur avant Repousse | 8,18/11 (74,3 %) | 8,28/11 (75,3 %) | 8,23/11 (74,9 %) | 8,16/11 (74,2 %) |
| Entités — Secteur après Repousse | 8,48/11 (77,1 %) | 8,77/11 (79,8 %) | 8,77/11 (79,8 %) | 8,73/11 (79,3 %) |
| Entités — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 28,9 % | T1 : 0,0 % · Partie : 21,5 % | T1 : 0,0 % · Partie : 22,6 % | T1 : 0,0 % · Partie : 23,2 % |
| **Insectes** — Ratio collectif table | 74,6 % (n=102) | 72,6 % (n=342) | 74,1 % (n=756) | 75,1 % (n=828) |
| Insectes — Secteur avant Repousse | 7,69/11 (69,9 %) | 6,93/11 (63,0 %) | 7,10/11 (64,5 %) | 7,22/11 (65,6 %) |
| Insectes — Secteur après Repousse | 8,25/11 (75,0 %) | 7,82/11 (71,1 %) | 7,87/11 (71,6 %) | 8,09/11 (73,5 %) |
| Insectes — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 36,8 % | T1 : 0,8 % · Partie : 43,7 % | T1 : 0,0 % · Partie : 39,1 % | T1 : 0,0 % · Partie : 36,7 % |
