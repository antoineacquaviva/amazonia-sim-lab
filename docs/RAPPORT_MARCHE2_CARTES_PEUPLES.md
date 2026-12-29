# Marche 2 — Dépliage des 30 Grandes Cartes, autopsie D-LR05 et survie personnelle des 6 Peuples

Étalon : Mode `NORMAL` (`6984` parties lues dont `5432` parties compétentes `B3` / `B4` / `B6`, `5760` trios P1, réserve Marche 4 intacte : `holdout_violations = 0`, `decisions_non_retrouvees_total = 0`). Les familles de joueurs simulés sont présentées côte à côte sans moyenne inter-familles ni indice composite.

## 1. Dépliage ligne par ligne des 30 Grandes Cartes (`#01` à `#30`)

### 1.A. Présence, entrée *En jeu*, Enracinement et déclenchements sur le Volet Socle Mode Normal

Pour chacun des trois profils canoniques (`B3_ATTENTIF`, `B4_EXPERT`, `B6_ROLLOUT`, `776` parties chacun : `197` tables naturelles + `579` départs Présage pondérés `1/K_elig`), le tableau indique : `Prés.` (nombre de parties où la Carte siège sur un lien actif), `Ord.` (taux de construction ordinaire à 2 bâtisseurs), `#23` (taux de mise *En jeu* par *Le Rêve de la Cheffe*), `Enrac. (cours + DA)` (taux total d'Enracinement décomposé en cours de partie + Dernière Accalmie), et `Décl. /prés. (/jeu)` (nombre moyen d'utilisations du pouvoir par partie où la Carte est présente, puis entre parenthèses par partie où elle entre *En jeu*).

| Carte | Lien | Prés. B3/B4/B6 | Ord. B3 | `#23` B3 | Enrac. B3 (cours+DA) | Décl. B3 /prés. (/jeu) | Ord. B4 | `#23` B4 | Enrac. B4 (cours+DA) | Décl. B4 /prés. (/jeu) | Ord. B6 | `#23` B6 | Enrac. B6 (cours+DA) | Décl. B6 /prés. (/jeu) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `#01` Le Caïman noir | `R->M` | 280/280/280 | 29,3 % | 2,9 % | 27,1 % (20,9 %+6,2 %) | 1,00 (3,09) | 7,6 % | 11,6 % | 18,6 % (15,3 %+3,3 %) | 0,57 (2,97) | 40,9 % | 8,0 % | 41,1 % (9,2 %+31,8 %) | 1,76 (3,59) |
| `#02` Le Jaguar | `M->R` | 280/280/280 | 2,6 % | 2,8 % | 4,9 % (2,7 %+2,2 %) | 0,00 (0,00) | 0,0 % | 4,0 % | 4,0 % (2,7 %+1,2 %) | 0,00 (0,00) | 32,4 % | 10,9 % | 21,3 % (10,6 %+10,8 %) | 0,76 (1,75) |
| `#03` L'Atèle | `M->O` | 280/280/280 | 25,1 % | 1,4 % | 24,3 % (22,3 %+2,0 %) | 0,00 (0,01) | 3,0 % | 3,3 % | 6,0 % (5,2 %+0,8 %) | 0,03 (0,41) | 24,3 % | 3,6 % | 26,3 % (14,1 %+12,1 %) | 0,54 (1,93) |
| `#04` La Harpie féroce | `O->M` | 280/280/280 | 1,8 % | 2,4 % | 3,3 % (2,5 %+0,8 %) | 0,00 (0,00) | 0,0 % | 0,0 % | 0,0 % (0,0 %+0,0 %) | 0,00 (—) | 49,3 % | 6,6 % | 49,3 % (16,5 %+32,8 %) | 1,72 (3,07) |
| `#05` Le Toucan toco | `O->R` | 280/280/280 | 23,3 % | 0,8 % | 20,6 % (18,4 %+2,2 %) | 0,01 (0,04) | 6,9 % | 4,2 % | 10,1 % (8,7 %+1,4 %) | 0,08 (0,69) | 29,9 % | 4,5 % | 30,6 % (23,9 %+6,7 %) | 0,58 (1,69) |
| `#06` L'Iguane vert | `R->O` | 280/280/280 | 3,6 % | 3,4 % | 6,2 % (3,8 %+2,5 %) | 0,00 (0,00) | 0,0 % | 1,8 % | 1,0 % (0,8 %+0,3 %) | 0,05 (2,57) | 49,4 % | 4,7 % | 37,8 % (6,4 %+31,4 %) | 2,42 (4,48) |
| `#07` Le Tapir | `M->H` | 234/234/234 | 3,8 % | 3,3 % | 6,4 % (3,8 %+2,6 %) | 0,04 (0,57) | 0,0 % | 2,7 % | 1,2 % (0,0 %+1,2 %) | 0,02 (0,57) | 46,1 % | 4,0 % | 42,4 % (25,2 %+17,2 %) | 0,45 (0,90) |
| `#08` Le Boto | `M->E` | 234/234/234 | 5,1 % | 0,3 % | 1,8 % (1,6 %+0,3 %) | 0,09 (1,67) | 0,0 % | 1,8 % | 0,3 % (0,3 %+0,0 %) | 0,00 (0,00) | 46,0 % | 7,4 % | 11,4 % (5,5 %+5,9 %) | 1,11 (2,08) |
| `#09` L'Anaconda vert | `R->H` | 234/234/234 | 4,4 % | 2,3 % | 4,2 % (3,4 %+0,8 %) | 0,01 (0,12) | 0,0 % | 0,4 % | 0,4 % (0,4 %+0,0 %) | 0,00 (1,00) | 45,6 % | 4,0 % | 33,7 % (6,1 %+27,6 %) | 1,04 (2,10) |
| `#10` La Matamata | `R->E` | 234/234/234 | 3,9 % | 6,2 % | 6,5 % (5,7 %+0,8 %) | 0,13 (1,28) | 0,2 % | 9,6 % | 6,1 % (3,7 %+2,3 %) | 0,17 (1,78) | 40,7 % | 5,7 % | 19,3 % (1,5 %+17,8 %) | 0,60 (1,29) |
| `#11` L'Ara rouge | `O->H` | 234/234/234 | 4,3 % | 4,8 % | 4,6 % (4,3 %+0,3 %) | 0,00 (0,00) | 0,0 % | 3,5 % | 2,7 % (2,7 %+0,0 %) | 0,00 (0,00) | 25,2 % | 21,6 % | 35,0 % (22,2 %+12,8 %) | 0,90 (1,93) |
| `#12` L'Ibijau | `O->E` | 234/234/234 | 4,7 % | 0,8 % | 4,7 % (4,7 %+0,0 %) | 0,05 (1,00) | 1,2 % | 0,0 % | 1,2 % (1,2 %+0,0 %) | 0,01 (1,00) | 33,1 % | 4,0 % | 25,4 % (15,4 %+10,0 %) | 0,57 (1,55) |
| `#13` Le Tamanoir | `M->I` | 268/268/268 | 20,6 % | 0,0 % | 19,0 % (17,8 %+1,2 %) | 0,20 (0,98) | 6,3 % | 0,0 % | 5,9 % (5,9 %+0,0 %) | 0,05 (0,83) | 29,1 % | 5,5 % | 25,5 % (19,7 %+5,8 %) | 0,56 (1,61) |
| `#14` Le Téju | `R->I` | 268/268/268 | 25,2 % | 0,3 % | 22,7 % (19,6 %+3,1 %) | 0,02 (0,09) | 7,3 % | 0,0 % | 6,5 % (4,3 %+2,1 %) | 0,05 (0,64) | 32,9 % | 5,8 % | 20,2 % (2,0 %+18,2 %) | 0,71 (1,82) |
| `#15` Le Colibri | `O->I` | 268/268/268 | 21,3 % | 0,0 % | 18,7 % (17,5 %+1,1 %) | 0,07 (0,34) | 5,5 % | 0,0 % | 5,5 % (5,5 %+0,0 %) | 0,02 (0,31) | 33,0 % | 4,8 % | 28,4 % (16,1 %+12,3 %) | 0,64 (1,71) |
| `#16` La Termitière-Cathédrale | `I->M` | 268/268/268 | 13,6 % | 8,4 % | 17,6 % (14,6 %+3,0 %) | 0,30 (1,38) | 0,8 % | 15,9 % | 15,8 % (13,3 %+2,5 %) | 0,14 (0,85) | 39,7 % | 8,0 % | 39,0 % (20,2 %+18,8 %) | 1,22 (2,56) |
| `#17` Le Bivouac des Légionnaires | `I->R` | 268/268/268 | 20,7 % | 5,5 % | 20,9 % (16,7 %+4,2 %) | 0,59 (2,24) | 1,3 % | 16,8 % | 16,2 % (15,5 %+0,7 %) | 0,26 (1,46) | 60,8 % | 7,3 % | 51,5 % (20,6 %+30,9 %) | 2,79 (4,10) |
| `#18` Le Guêpier des Hautes Cimes | `I->O` | 268/268/268 | 9,9 % | 1,7 % | 9,4 % (9,4 %+0,0 %) | 0,20 (1,73) | 1,4 % | 12,3 % | 11,5 % (9,9 %+1,6 %) | 0,16 (1,15) | 40,1 % | 7,1 % | 34,7 % (19,7 %+15,0 %) | 0,98 (2,08) |
| `#19` La Ruche des Mélipones | `I->H` | 274/274/274 | 39,1 % | 2,7 % | 36,1 % (33,7 %+2,5 %) | 1,36 (3,26) | 11,0 % | 13,3 % | 21,9 % (18,6 %+3,3 %) | 0,65 (2,66) | 66,6 % | 6,6 % | 42,9 % (15,2 %+27,8 %) | 3,35 (4,57) |
| `#20` Les Jardins des Coupe-Feuilles | `I->E` | 274/274/274 | 34,1 % | 1,0 % | 28,8 % (28,2 %+0,7 %) | 1,16 (3,30) | 12,6 % | 10,4 % | 23,0 % (22,1 %+0,9 %) | 0,67 (2,90) | 54,1 % | 4,8 % | 35,8 % (17,4 %+18,5 %) | 2,54 (4,31) |
| `#21` Le Rêve de la Guerrière | `H->M` | 234/234/234 | 54,5 % | 1,3 % | 1,6 % (1,6 %+0,0 %) | 0,56 (1,00) | 56,1 % | 2,1 % | 1,0 % (1,0 %+0,0 %) | 0,17 (0,30) | 95,6 % | 0,0 % | 18,5 % (18,5 %+0,0 %) | 3,47 (3,63) |
| `#22` Le Rêve de l'Activiste | `H->R` | 234/234/234 | 54,8 % | 4,3 % | 22,0 % (22,0 %+0,0 %) | 0,70 (1,18) | 54,8 % | 2,3 % | 21,9 % (21,9 %+0,0 %) | 0,92 (1,60) | 90,6 % | 1,6 % | 77,0 % (77,0 %+0,0 %) | 2,19 (2,38) |
| `#23` Le Rêve de la Cheffe | `H->O` | 234/234/234 | 55,1 % | 0,0 % | 25,6 % (25,6 %+0,0 %) | 0,71 (1,30) | 62,6 % | 0,0 % | 40,1 % (40,1 %+0,0 %) | 1,32 (2,11) | 90,8 % | 0,0 % | 67,9 % (67,9 %+0,0 %) | 1,78 (1,96) |
| `#24` Le Rêve du Chamane | `H->E` | 292/292/292 | 46,0 % | 3,5 % | 22,3 % (22,3 %+0,0 %) | 0,71 (1,43) | 52,7 % | 4,9 % | 39,8 % (39,8 %+0,0 %) | 1,46 (2,54) | 89,7 % | 5,5 % | 69,5 % (69,5 %+0,0 %) | 2,13 (2,24) |
| `#25` Le Rêve de la Petite Fille | `H->I` | 274/274/274 | 58,3 % | 2,3 % | 23,9 % (23,9 %+0,0 %) | 0,45 (0,74) | 58,8 % | 1,2 % | 35,6 % (35,6 %+0,0 %) | 0,40 (0,66) | 82,5 % | 4,8 % | 54,6 % (54,6 %+0,0 %) | 0,78 (0,89) |
| `#26` L'Esprit aux Pas Inversés | `E->M` | 234/234/234 | 35,5 % | 4,3 % | 17,0 % (17,0 %+0,0 %) | 0,77 (1,93) | 35,8 % | 2,6 % | 24,2 % (24,2 %+0,0 %) | 1,71 (4,47) | 72,3 % | 5,9 % | 41,6 % (41,6 %+0,0 %) | 1,85 (2,37) |
| `#27` La Mère des Eaux Noires | `E->R` | 234/234/234 | 40,6 % | 1,0 % | 21,6 % (21,6 %+0,0 %) | 0,29 (0,69) | 42,7 % | 0,2 % | 19,8 % (19,8 %+0,0 %) | 0,64 (1,50) | 68,7 % | 3,4 % | 32,6 % (32,6 %+0,0 %) | 0,82 (1,13) |
| `#28` Le Siffleur des Brumes | `E->O` | 234/234/234 | 39,5 % | 1,0 % | 23,9 % (23,9 %+0,0 %) | 0,23 (0,57) | 39,4 % | 1,6 % | 34,9 % (34,9 %+0,0 %) | 0,44 (1,07) | 59,8 % | 6,1 % | 44,4 % (44,4 %+0,0 %) | 0,55 (0,83) |
| `#29` L'Aïeule d'Écorce | `E->H` | 292/292/292 | 67,2 % | 1,0 % | 6,4 % (6,4 %+0,0 %) | 0,81 (1,19) | 46,4 % | 0,2 % | 3,6 % (3,6 %+0,0 %) | 1,14 (2,44) | 61,8 % | 6,2 % | 3,5 % (3,5 %+0,0 %) | 0,74 (1,08) |
| `#30` Le Tisseur de Lucioles | `E->I` | 274/274/274 | 38,9 % | 1,4 % | 14,3 % (14,3 %+0,0 %) | 1,49 (3,69) | 42,2 % | 2,4 % | 25,2 % (25,2 %+0,0 %) | 1,36 (3,06) | 56,7 % | 6,1 % | 13,5 % (13,5 %+0,0 %) | 1,97 (3,14) |

### 1.B. Protocole P1 (`Active − Muette connue`) — écart brut, écart resserré et décomposition Avant Repousse / Repousse

Chaque cellule porte sur les trios appariés où la Carte siège sur un lien actif (`64` tables naturelles par Carte et par profil). Le resserrement empirique (`force_prior = 4`) est calculé à l'intérieur de chaque profil séparément. La somme `Avant Rep.` + `Repousse` reconstitue exactement l'écart brut en Arbres.

| Carte | `n` | B3 Brut (ratio / arb.) | B3 Resserré (ratio / arb.) | B3 Avant / Repousse | B4 Brut (ratio / arb.) | B4 Resserré (ratio / arb.) | B4 Avant / Repousse | B6 Brut (ratio / arb.) | B6 Resserré (ratio / arb.) | B6 Avant / Repousse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `#01` Le Caïman noir | 64 | +0,35 pt / +0,19 | +0,31 pt / +0,17 | +0,75 / -0,56 | -0,88 pt / -0,36 | -0,81 pt / -0,33 | -0,16 / -0,20 | -0,83 pt / -0,53 | -0,73 pt / -0,47 | -0,59 / +0,06 |
| `#02` Le Jaguar | 64 | +0,12 pt / +0,05 | +0,10 pt / +0,04 | +0,05 / 0,00 | +0,16 pt / +0,14 | +0,17 pt / +0,14 | +0,12 / +0,02 | -1,35 pt / -0,97 | -1,21 pt / -0,89 | -1,28 / +0,31 |
| `#03` L'Atèle | 64 | -1,12 pt / -0,75 | -1,07 pt / -0,71 | -0,47 / -0,28 | -0,27 pt / -0,14 | -0,23 pt / -0,12 | -0,09 / -0,05 | -0,54 pt / -0,33 | -0,46 pt / -0,28 | -0,27 / -0,06 |
| `#04` La Harpie féroce | 64 | +0,04 pt / +0,02 | +0,02 pt / +0,01 | +0,02 / 0,00 | -0,20 pt / -0,14 | -0,17 pt / -0,12 | -0,06 / -0,08 | +2,23 pt / +1,44 | +2,16 pt / +1,38 | +1,62 / -0,19 |
| `#05` Le Toucan toco | 64 | -1,13 pt / -0,62 | -1,07 pt / -0,60 | -0,41 / -0,22 | +0,82 pt / +0,39 | +0,80 pt / +0,38 | +0,66 / -0,27 | +1,56 pt / +0,70 | +1,52 pt / +0,69 | +0,39 / +0,31 |
| `#06` L'Iguane vert | 64 | -0,06 pt / -0,03 | -0,07 pt / -0,04 | -0,05 / +0,02 | +0,67 pt / +0,33 | +0,66 pt / +0,32 | +0,23 / +0,09 | +6,13 pt / +3,12 | +5,82 pt / +2,97 | +3,27 / -0,14 |
| `#07` Le Tapir | 64 | +0,03 pt / +0,02 | +0,01 pt / +0,01 | 0,00 / +0,02 | -0,28 pt / -0,23 | -0,24 pt / -0,21 | -0,09 / -0,14 | +0,82 pt / +0,55 | +0,83 pt / +0,54 | -0,30 / +0,84 |
| `#08` Le Boto | 64 | +0,77 pt / +0,33 | +0,71 pt / +0,30 | +0,39 / -0,06 | +0,87 pt / +0,44 | +0,84 pt / +0,42 | +0,47 / -0,03 | +0,91 pt / +0,52 | +0,91 pt / +0,51 | +0,41 / +0,11 |
| `#09` L'Anaconda vert | 64 | -0,04 pt / -0,02 | -0,05 pt / -0,02 | +0,02 / -0,03 | -0,57 pt / -0,31 | -0,51 pt / -0,28 | -0,38 / +0,06 | +3,56 pt / +1,92 | +3,40 pt / +1,84 | +1,69 / +0,23 |
| `#10` La Matamata | 64 | +0,01 pt / +0,02 | -0,00 pt / +0,01 | +0,03 / -0,02 | +0,86 pt / +0,42 | +0,83 pt / +0,41 | +0,52 / -0,09 | +1,19 pt / +0,39 | +1,18 pt / +0,39 | +0,53 / -0,14 |
| `#11` L'Ara rouge | 64 | -0,14 pt / -0,06 | -0,15 pt / -0,07 | 0,00 / -0,06 | +0,27 pt / +0,09 | +0,27 pt / +0,10 | +0,12 / -0,03 | +0,65 pt / +0,48 | +0,67 pt / +0,48 | +0,47 / +0,02 |
| `#12` L'Ibijau | 64 | -0,21 pt / -0,06 | -0,21 pt / -0,07 | -0,08 / +0,02 | +0,12 pt / +0,06 | +0,13 pt / +0,07 | +0,14 / -0,08 | -0,04 pt / -0,20 | +0,02 pt / -0,16 | -0,44 / +0,23 |
| `#13` Le Tamanoir | 64 | -1,52 pt / -0,86 | -1,45 pt / -0,82 | -0,45 / -0,41 | -0,09 pt / -0,06 | -0,06 pt / -0,05 | +0,12 / -0,19 | -0,63 pt / -0,22 | -0,54 pt / -0,18 | -0,59 / +0,38 |
| `#14` Le Téju | 64 | -2,34 pt / -1,30 | -2,22 pt / -1,23 | -0,86 / -0,44 | +0,85 pt / +0,48 | +0,82 pt / +0,47 | +1,08 / -0,59 | +1,21 pt / +0,48 | +1,19 pt / +0,48 | +0,16 / +0,33 |
| `#15` Le Colibri | 64 | -0,69 pt / -0,30 | -0,66 pt / -0,29 | +0,41 / -0,70 | +0,50 pt / +0,31 | +0,49 pt / +0,31 | +0,41 / -0,09 | -0,12 pt / -0,09 | -0,06 pt / -0,06 | +0,12 / -0,22 |
| `#16` La Termitière-Cathédrale | 64 | +0,33 pt / +0,22 | +0,30 pt / +0,20 | +0,06 / +0,16 | +0,42 pt / +0,20 | +0,42 pt / +0,20 | +0,06 / +0,14 | +1,53 pt / +0,92 | +1,49 pt / +0,89 | +0,36 / +0,56 |
| `#17` Le Bivouac des Légionnaires | 64 | +0,89 pt / +0,47 | +0,83 pt / +0,43 | +0,14 / +0,33 | +0,57 pt / +0,27 | +0,56 pt / +0,26 | +0,05 / +0,22 | +3,88 pt / +2,17 | +3,71 pt / +2,07 | +1,89 / +0,28 |
| `#18` Le Guêpier des Hautes Cimes | 64 | +0,27 pt / +0,16 | +0,24 pt / +0,14 | +0,08 / +0,08 | +0,37 pt / +0,14 | +0,37 pt / +0,14 | +0,11 / +0,03 | -1,65 pt / -0,91 | -1,50 pt / -0,83 | -1,02 / +0,11 |
| `#19` La Ruche des Mélipones | 64 | +1,73 pt / +1,00 | +1,62 pt / +0,93 | +0,84 / +0,16 | +0,73 pt / +0,31 | +0,71 pt / +0,31 | +0,22 / +0,09 | +4,31 pt / +2,28 | +4,11 pt / +2,17 | +1,44 / +0,84 |
| `#20` Les Jardins des Coupe-Feuilles | 64 | +0,89 pt / +0,41 | +0,82 pt / +0,37 | +0,30 / +0,11 | -0,66 pt / -0,58 | -0,60 pt / -0,53 | -0,75 / +0,17 | +0,38 pt / +0,27 | +0,41 pt / +0,28 | -0,16 / +0,42 |
| `#21` Le Rêve de la Guerrière | 64 | -0,22 pt / -0,14 | -0,22 pt / -0,14 | 0,00 / -0,14 | -0,37 pt / -0,33 | -0,33 pt / -0,30 | +0,22 / -0,55 | -2,20 pt / -1,34 | -2,02 pt / -1,24 | -0,72 / -0,62 |
| `#22` Le Rêve de l'Activiste | 64 | -0,23 pt / -0,17 | -0,23 pt / -0,17 | -0,02 / -0,16 | +0,11 pt / -0,02 | +0,13 pt / -0,00 | +0,30 / -0,31 | -0,75 pt / -0,55 | -0,66 pt / -0,49 | -0,89 / +0,34 |
| `#23` Le Rêve de la Cheffe | 64 | -0,33 pt / -0,08 | -0,32 pt / -0,08 | -0,58 / +0,50 | +2,95 pt / +1,53 | +2,80 pt / +1,45 | -0,06 / +1,59 | +2,44 pt / +1,44 | +2,35 pt / +1,38 | +0,48 / +0,95 |
| `#24` Le Rêve du Chamane | 64 | +1,63 pt / +0,83 | +1,52 pt / +0,77 | +0,86 / -0,03 | +4,01 pt / +2,27 | +3,80 pt / +2,14 | +2,05 / +0,22 | +5,66 pt / +3,06 | +5,38 pt / +2,91 | +3,06 / 0,00 |
| `#25` Le Rêve de la Petite Fille | 64 | -2,01 pt / -0,97 | -1,90 pt / -0,92 | -1,36 / +0,39 | -0,24 pt / +0,02 | -0,21 pt / +0,03 | -0,41 / +0,42 | -0,35 pt / -0,25 | -0,28 pt / -0,21 | -1,02 / +0,77 |
| `#26` L'Esprit aux Pas Inversés | 64 | -0,36 pt / -0,20 | -0,35 pt / -0,20 | -0,12 / -0,08 | +0,27 pt / +0,23 | +0,28 pt / +0,23 | +0,27 / -0,03 | +0,15 pt / +0,05 | +0,20 pt / +0,07 | -0,09 / +0,14 |
| `#27` La Mère des Eaux Noires | 64 | -0,36 pt / -0,23 | -0,35 pt / -0,23 | -0,11 / -0,12 | +1,97 pt / +1,03 | +1,88 pt / +0,98 | +1,09 / -0,06 | +0,06 pt / 0,00 | +0,11 pt / +0,03 | +0,41 / -0,41 |
| `#28` Le Siffleur des Brumes | 64 | -1,03 pt / -0,52 | -0,98 pt / -0,49 | -0,59 / +0,08 | +0,63 pt / +0,48 | +0,61 pt / +0,47 | +0,41 / +0,08 | -0,83 pt / -0,67 | -0,72 pt / -0,61 | -1,11 / +0,44 |
| `#29` L'Aïeule d'Écorce | 64 | -1,72 pt / -1,00 | -1,64 pt / -0,95 | -0,33 / -0,67 | -1,06 pt / -0,62 | -0,97 pt / -0,58 | -0,31 / -0,31 | -1,28 pt / -0,75 | -1,15 pt / -0,68 | -0,31 / -0,44 |
| `#30` Le Tisseur de Lucioles | 64 | -0,51 pt / -0,19 | -0,49 pt / -0,18 | 0,00 / -0,19 | -1,29 pt / -0,69 | -1,20 pt / -0,64 | -0,47 / -0,22 | +0,83 pt / +0,48 | +0,83 pt / +0,48 | +0,30 / +0,19 |

### 1.C. Protocole P1 (`Active − Muette à l'insu`) — effet pur du texte à décisions d'investissement identiques avant révélation

| Carte | `n` | B3 Brut (ratio / arb.) | B3 Resserré (ratio / arb.) | B3 Avant / Repousse | B4 Brut (ratio / arb.) | B4 Resserré (ratio / arb.) | B4 Avant / Repousse | B6 Brut (ratio / arb.) | B6 Resserré (ratio / arb.) | B6 Avant / Repousse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `#01` Le Caïman noir | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | +0,03 / -0,03 | +0,27 pt / +0,14 | +0,30 pt / +0,16 | +0,06 / +0,08 | +0,51 pt / +0,22 | +0,58 pt / +0,26 | +0,23 / -0,02 |
| `#02` Le Jaguar | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +1,95 pt / +1,17 | +1,93 pt / +1,15 | +0,78 / +0,39 |
| `#03` L'Atèle | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +0,45 pt / +0,22 | +0,52 pt / +0,26 | +0,30 / -0,08 |
| `#04` La Harpie féroce | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +3,35 pt / +1,80 | +3,24 pt / +1,74 | +2,20 / -0,41 |
| `#05` Le Toucan toco | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | +0,74 pt / +0,38 | +0,74 pt / +0,38 | +0,39 / -0,02 | +0,35 pt / +0,17 | +0,42 pt / +0,21 | +0,06 / +0,11 |
| `#06` L'Iguane vert | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | +0,14 pt / +0,06 | +0,18 pt / +0,08 | +0,05 / +0,02 | +1,89 pt / +0,98 | +1,87 pt / +0,98 | +1,06 / -0,08 |
| `#07` Le Tapir | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | +0,09 pt / +0,05 | +0,12 pt / +0,07 | 0,00 / +0,05 | +1,18 pt / +0,69 | +1,20 pt / +0,70 | 0,00 / +0,69 |
| `#08` Le Boto | 64 | +0,72 pt / +0,31 | +0,71 pt / +0,31 | +0,33 / -0,02 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +1,88 pt / +1,00 | +1,86 pt / +0,99 | +0,89 / +0,11 |
| `#09` L'Anaconda vert | 64 | +0,11 pt / +0,05 | +0,13 pt / +0,06 | +0,06 / -0,02 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +3,07 pt / +1,47 | +2,98 pt / +1,43 | +1,50 / -0,03 |
| `#10` La Matamata | 64 | +0,14 pt / +0,08 | +0,16 pt / +0,09 | +0,08 / 0,00 | +0,29 pt / +0,14 | +0,32 pt / +0,16 | +0,19 / -0,05 | -0,10 pt / -0,12 | +0,00 pt / -0,07 | -0,03 / -0,09 |
| `#11` L'Ara rouge | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +0,38 pt / +0,20 | +0,46 pt / +0,24 | +0,27 / -0,06 |
| `#12` L'Ibijau | 64 | -0,26 pt / -0,08 | -0,21 pt / -0,06 | -0,12 / +0,05 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | +0,68 pt / +0,38 | +0,74 pt / +0,40 | +0,44 / -0,06 |
| `#13` Le Tamanoir | 64 | -0,29 pt / -0,16 | -0,25 pt / -0,13 | -0,09 / -0,06 | +0,72 pt / +0,36 | +0,73 pt / +0,36 | +0,39 / -0,03 | -0,13 pt / 0,00 | -0,03 pt / +0,05 | +0,11 / -0,11 |
| `#14` Le Téju | 64 | +0,06 pt / +0,03 | +0,08 pt / +0,04 | +0,03 / 0,00 | +0,41 pt / +0,19 | +0,43 pt / +0,20 | +0,20 / -0,02 | +0,47 pt / +0,25 | +0,54 pt / +0,28 | 0,00 / +0,25 |
| `#15` Le Colibri | 64 | +0,43 pt / +0,17 | +0,43 pt / +0,18 | +0,19 / -0,02 | 0,00 pt / 0,00 | +0,04 pt / +0,02 | 0,00 / 0,00 | -0,06 pt / -0,06 | +0,03 pt / -0,01 | -0,09 / +0,03 |
| `#16` La Termitière-Cathédrale | 64 | -0,07 pt / -0,03 | -0,04 pt / -0,02 | 0,00 / -0,03 | +0,02 pt / +0,02 | +0,06 pt / +0,04 | -0,06 / +0,08 | +1,63 pt / +0,70 | +1,63 pt / +0,71 | +0,58 / +0,12 |
| `#17` Le Bivouac des Légionnaires | 64 | +0,71 pt / +0,36 | +0,69 pt / +0,35 | +0,33 / +0,03 | +0,34 pt / +0,17 | +0,37 pt / +0,19 | +0,17 / 0,00 | +3,47 pt / +1,80 | +3,36 pt / +1,74 | +1,78 / +0,02 |
| `#18` Le Guêpier des Hautes Cimes | 64 | 0,00 pt / 0,00 | +0,03 pt / +0,01 | 0,00 / 0,00 | +0,05 pt / +0,02 | +0,09 pt / +0,04 | 0,00 / +0,02 | -0,15 pt / -0,08 | -0,05 pt / -0,02 | +0,06 / -0,14 |
| `#19` La Ruche des Mélipones | 64 | +2,36 pt / +1,41 | +2,25 pt / +1,34 | +1,41 / 0,00 | +1,57 pt / +0,77 | +1,53 pt / +0,74 | +0,58 / +0,19 | +4,28 pt / +2,27 | +4,12 pt / +2,18 | +1,97 / +0,30 |
| `#20` Les Jardins des Coupe-Feuilles | 64 | +1,05 pt / +0,48 | +1,02 pt / +0,47 | +0,53 / -0,05 | +1,15 pt / +0,64 | +1,12 pt / +0,63 | +0,61 / +0,03 | +2,08 pt / +1,05 | +2,05 pt / +1,03 | +1,11 / -0,06 |
| `#21` Le Rêve de la Guerrière | 64 | +1,36 pt / +0,77 | +1,31 pt / +0,73 | +0,95 / -0,19 | +0,19 pt / +0,09 | +0,22 pt / +0,11 | +0,11 / -0,02 | -0,33 pt / -0,28 | -0,22 pt / -0,21 | +0,78 / -1,06 |
| `#22` Le Rêve de l'Activiste | 64 | +0,60 pt / +0,31 | +0,59 pt / +0,31 | +0,31 / 0,00 | +1,53 pt / +0,80 | +1,48 pt / +0,77 | +0,78 / +0,02 | +1,45 pt / +0,78 | +1,46 pt / +0,79 | +0,55 / +0,23 |
| `#23` Le Rêve de la Cheffe | 64 | +0,96 pt / +0,55 | +0,93 pt / +0,53 | +0,03 / +0,52 | +4,42 pt / +2,38 | +4,21 pt / +2,26 | +0,62 / +1,75 | +5,04 pt / +2,72 | +4,84 pt / +2,61 | +1,69 / +1,03 |
| `#24` Le Rêve du Chamane | 64 | +2,40 pt / +1,25 | +2,28 pt / +1,19 | +1,36 / -0,11 | +4,96 pt / +2,77 | +4,71 pt / +2,63 | +2,72 / +0,05 | +6,79 pt / +3,66 | +6,48 pt / +3,49 | +3,70 / -0,05 |
| `#25` Le Rêve de la Petite Fille | 64 | +0,75 pt / +0,42 | +0,73 pt / +0,41 | 0,00 / +0,42 | +1,02 pt / +0,53 | +1,01 pt / +0,52 | 0,00 / +0,53 | +1,79 pt / +1,06 | +1,78 pt / +1,05 | 0,00 / +1,06 |
| `#26` L'Esprit aux Pas Inversés | 64 | +0,69 pt / +0,34 | +0,67 pt / +0,34 | +0,28 / +0,06 | +1,43 pt / +0,86 | +1,39 pt / +0,83 | +0,88 / -0,02 | +3,43 pt / +1,88 | +3,32 pt / +1,81 | +2,02 / -0,14 |
| `#27` La Mère des Eaux Noires | 64 | +0,73 pt / +0,39 | +0,71 pt / +0,38 | +0,41 / -0,02 | +2,20 pt / +1,23 | +2,12 pt / +1,19 | +1,34 / -0,11 | +0,66 pt / +0,39 | +0,71 pt / +0,42 | +0,47 / -0,08 |
| `#28` Le Siffleur des Brumes | 64 | +0,58 pt / +0,34 | +0,57 pt / +0,34 | +0,19 / +0,16 | +0,54 pt / +0,34 | +0,55 pt / +0,35 | +0,39 / -0,05 | +1,15 pt / +0,55 | +1,18 pt / +0,56 | +0,44 / +0,11 |
| `#29` L'Aïeule d'Écorce | 64 | -0,02 pt / -0,05 | +0,01 pt / -0,03 | +0,08 / -0,12 | +1,20 pt / +0,70 | +1,18 pt / +0,69 | +0,84 / -0,14 | +0,08 pt / +0,02 | +0,17 pt / +0,06 | +0,03 / -0,02 |
| `#30` Le Tisseur de Lucioles | 64 | +0,33 pt / +0,25 | +0,33 pt / +0,25 | +0,33 / -0,08 | -0,62 pt / -0,20 | -0,54 pt / -0,17 | -0,12 / -0,08 | +0,83 pt / +0,48 | +0,88 pt / +0,51 | +0,30 / +0,19 |

## 2. Autopsie exacte des `245` occurrences `D-LR05` du Lecteur 2

### 2.A. Condition exacte évaluée par `D-LR05` et ventilation par tour d'arrêt, famille et taille

- **Condition exacte dans `analysis/lecteurs_v1/lecteur2_garde_fou.py` (`_analyser_familles_capteurs`, lignes 511–515) :** `D-LR05` est un compteur **par partie** (et non par Carte). Sur chacune des `5432` parties compétentes Mode Normal (`B3`, `B4`, `B6`), il s'incrémente de `1` lorsque le journal de la partie ne contient aucune opération `ENTREE_EN_JEU_CONSTRUCTION` avec `mode=ORDINAIRE` (c'est-à-dire zéro chantier ordinaire achevé au cours de la partie).
- **Vérification globale sur les 30 Cartes :** **aucune des 30 Cartes n'est tombée à `0` construction globale** sur les `5432` parties compétentes (le minimum global d'entrées *En jeu* toutes familles compétentes confondues est `#12` avec **`250` entrées *En jeu***). Les `245` cas `D-LR05` désignent exclusivement des parties individuelles achevées sans chantier ordinaire (dont `117` parties arrêtées avant le Tour 7 par un Présage et `128` parties allées au Tour 7 ; mises *En jeu* via `#23` dans ces parties : `0`, car `#23` requiert elle-même une construction ordinaire préalable).

| Ventilation `D-LR05` par taille | 3J | 4J | 5J | 6J | Total |
| --- | --- | --- | --- | --- | --- |
| Arrêt `T1–T3` | 4 | 6 | 3 | 3 | 16 |
| Arrêt `T4` | 3 | 8 | 8 | 10 | 29 |
| Arrêt `T5–T6` | 10 | 17 | 39 | 6 | 72 |
| Terme `T7` | 23 | 42 | 53 | 10 | 128 |
| **Total `D-LR05`** | **40** | **73** | **103** | **29** | **245** |

| Ventilation `D-LR05` par famille | `T1–T3` | `T4` | `T5–T6` | `T7` | Total |
| --- | --- | --- | --- | --- | --- |
| Famille `B3` (`B3_ATTENTIF` + `B3_SANS_APPARIEMENT`) | 2 | 6 | 17 | 33 | 58 |
| Famille `B4` (`B4_EXPERT` + `B4_SANS_APPARIEMENT`) | 12 | 20 | 51 | 94 | 177 |
| Famille `B6` (`B6_ROLLOUT` x1 / x2 / x4) | 2 | 3 | 4 | 1 | 10 |

### 2.B. Ventilation par Carte (`#01..#30`) : présence dans les cas `D-LR05` vs constructions globales sur les `5432` parties compétentes

| Carte | Présences sur `5432` parties comp. | Construite Ord. (comp.) | Mise En jeu `#23` (comp.) | Total entrées *En jeu* (`B3` / `B4` / `B6`) | Cas `D-LR05` où la Carte était sur la table (`T1–T3` / `T4` / `T5–T6` / `T7` = Total) |
| --- | --- | --- | --- | --- | --- |
| `#01` Le Caïman noir | 1960 | 548 | 153 | 701 (179 / 147 / 375) | 3 / 5 / 30 / 55 = **93** |
| `#02` Le Jaguar | 1960 | 296 | 108 | 404 (19 / 32 / 353) | 3 / 5 / 30 / 55 = **93** |
| `#03` L'Atèle | 1960 | 402 | 55 | 457 (156 / 97 / 204) | 12 / 14 / 36 / 52 = **114** |
| `#04` La Harpie féroce | 1960 | 482 | 71 | 553 (12 / 7 / 534) | 12 / 14 / 36 / 52 = **114** |
| `#05` Le Toucan toco | 1960 | 426 | 60 | 486 (147 / 106 / 233) | 9 / 14 / 26 / 63 = **112** |
| `#06` L'Iguane vert | 1960 | 434 | 73 | 507 (22 / 16 / 469) | 9 / 14 / 26 / 63 = **112** |
| `#07` Le Tapir | 1638 | 361 | 58 | 419 (20 / 12 / 387) | 3 / 8 / 6 / 6 = **23** |
| `#08` Le Boto | 1638 | 349 | 70 | 419 (13 / 13 / 393) | 3 / 14 / 29 / 46 = **92** |
| `#09` L'Anaconda vert | 1638 | 375 | 43 | 418 (16 / 10 / 392) | 0 / 5 / 5 / 6 = **16** |
| `#10` La Matamata | 1638 | 296 | 126 | 422 (33 / 64 / 325) | 4 / 9 / 27 / 42 = **82** |
| `#11` L'Ara rouge | 1638 | 178 | 171 | 349 (21 / 23 / 305) | 4 / 12 / 7 / 12 = **35** |
| `#12` L'Ibijau | 1638 | 217 | 33 | 250 (10 / 10 / 230) | 2 / 3 / 23 / 48 = **76** |
| `#13` Le Tamanoir | 1876 | 448 | 62 | 510 (133 / 76 / 301) | 9 / 11 / 31 / 57 = **108** |
| `#14` Le Téju | 1876 | 440 | 48 | 488 (149 / 98 / 241) | 8 / 13 / 38 / 46 = **105** |
| `#15` Le Colibri | 1876 | 460 | 35 | 495 (147 / 92 / 256) | 5 / 11 / 30 / 57 = **103** |
| `#16` La Termitière-Cathédrale | 1876 | 525 | 173 | 698 (132 / 120 / 446) | 9 / 11 / 31 / 57 = **108** |
| `#17` Le Bivouac des Légionnaires | 1876 | 709 | 144 | 853 (164 / 110 / 579) | 8 / 13 / 38 / 46 = **105** |
| `#18` Le Guêpier des Hautes Cimes | 1876 | 504 | 92 | 596 (99 / 101 / 396) | 5 / 11 / 30 / 57 = **103** |
| `#19` La Ruche des Mélipones | 1918 | 962 | 109 | 1071 (240 / 185 / 646) | 2 / 4 / 4 / 8 = **18** |
| `#20` Les Jardins des Coupe-Feuilles | 1918 | 830 | 92 | 922 (237 / 170 / 515) | 4 / 15 / 31 / 52 = **102** |
| `#21` Le Rêve de la Guerrière | 1638 | 1132 | 20 | 1152 (267 / 256 / 629) | 3 / 8 / 6 / 6 = **23** |
| `#22` Le Rêve de l'Activiste | 1638 | 1137 | 26 | 1163 (260 / 251 / 652) | 0 / 5 / 5 / 6 = **16** |
| `#23` Le Rêve de la Cheffe | 1638 | 1176 | 0 | 1176 (260 / 263 / 653) | 4 / 12 / 7 / 12 = **35** |
| `#24` Le Rêve du Chamane | 2044 | 1354 | 89 | 1443 (288 / 310 / 845) | 1 / 3 / 6 / 12 = **22** |
| `#25` Le Rêve de la Petite Fille | 1918 | 1323 | 61 | 1384 (319 / 324 / 741) | 2 / 4 / 4 / 8 = **18** |
| `#26` L'Esprit aux Pas Inversés | 1638 | 859 | 59 | 918 (189 / 173 / 556) | 3 / 14 / 29 / 46 = **92** |
| `#27` La Mère des Eaux Noires | 1638 | 842 | 40 | 882 (184 / 186 / 512) | 4 / 9 / 27 / 42 = **82** |
| `#28` Le Siffleur des Brumes | 1638 | 792 | 34 | 826 (185 / 182 / 459) | 2 / 3 / 23 / 48 = **76** |
| `#29` L'Aïeule d'Écorce | 2044 | 1246 | 50 | 1296 (391 / 304 / 601) | 1 / 3 / 6 / 12 = **22** |
| `#30` Le Tisseur de Lucioles | 1918 | 878 | 74 | 952 (227 / 234 / 491) | 4 / 15 / 31 / 52 = **102** |

## 3. Bilan détaillé des 6 Peuples par taille (`3J / 4J / 5J / 6J`) et par famille (`B3`, `B4`, `B6`)

Pour chaque Peuple lorsqu'il est assis à la table, les tableaux présentent séparément par famille (`B3`, `B4`, `B6`) et par taille (`3J`, `4J`, `5J`, `6J`) : le **ratio collectif moyen** de la table, la **survie moyenne de son propre secteur** sur `11` Arbres initiaux (en Arbres et en `%`, **avant Repousse** puis **après Repousse** en répartissant les conversions effectives au prorata des Souches survivantes de chaque secteur, sans artefact d'ordre universel), ainsi que la **fréquence de Coupe rase de son Cœur** (`action = COUPE_RASE` sur la parcelle `5` de son secteur, isolée des Coupes rases du Patron sur les parcelles `1..4`) dès le **Tour 1** d'une part et sur **toute la partie** d'autre part.

### 3.B3. Famille `B3` (`B3_ATTENTIF` & `B3_SANS_APPARIEMENT`)

| Peuple & indicateur | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- |
| **Mammifères** — Ratio collectif table | 71,8 % (n=56) | 72,6 % (n=208) | 71,2 % (n=480) | 70,6 % (n=552) |
| Mammifères — Secteur avant Repousse | 7,54/11 (68,6 %) | 7,60/11 (69,1 %) | 8,11/11 (73,8 %) | 8,55/11 (77,8 %) |
| Mammifères — Secteur après Repousse | 7,82/11 (71,1 %) | 8,08/11 (73,5 %) | 8,51/11 (77,3 %) | 8,87/11 (80,7 %) |
| Mammifères — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 37,5 % | T1 : 0,0 % · Partie : 31,4 % | T1 : 0,0 % · Partie : 25,3 % | T1 : 0,0 % · Partie : 16,4 % |
| **Reptiles** — Ratio collectif table | 78,1 % (n=56) | 72,2 % (n=208) | 71,2 % (n=480) | 70,6 % (n=552) |
| Reptiles — Secteur avant Repousse | 8,79/11 (79,9 %) | 8,18/11 (74,4 %) | 8,16/11 (74,1 %) | 7,83/11 (71,2 %) |
| Reptiles — Secteur après Repousse | 8,98/11 (81,7 %) | 8,57/11 (77,9 %) | 8,53/11 (77,5 %) | 8,19/11 (74,5 %) |
| Reptiles — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 20,8 % | T1 : 0,0 % · Partie : 24,7 % | T1 : 0,0 % · Partie : 21,9 % | T1 : 0,0 % · Partie : 22,2 % |
| **Oiseaux** — Ratio collectif table | 76,1 % (n=56) | 70,2 % (n=208) | 71,4 % (n=480) | 70,6 % (n=552) |
| Oiseaux — Secteur avant Repousse | 7,17/11 (65,2 %) | 6,74/11 (61,3 %) | 6,84/11 (62,2 %) | 6,73/11 (61,2 %) |
| Oiseaux — Secteur après Repousse | 7,70/11 (70,0 %) | 7,25/11 (65,9 %) | 7,31/11 (66,5 %) | 7,10/11 (64,6 %) |
| Oiseaux — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 33,3 % | T1 : 0,0 % · Partie : 38,5 % | T1 : 0,0 % · Partie : 38,5 % | T1 : 0,0 % · Partie : 39,6 % |
| **Humains** — Ratio collectif table | 71,1 % (n=50) | 70,3 % (n=198) | 71,3 % (n=468) | 70,6 % (n=552) |
| Humains — Secteur avant Repousse | 6,30/11 (57,3 %) | 6,47/11 (58,8 %) | 6,68/11 (60,8 %) | 6,52/11 (59,3 %) |
| Humains — Secteur après Repousse | 7,22/11 (65,6 %) | 7,24/11 (65,8 %) | 7,16/11 (65,1 %) | 7,00/11 (63,6 %) |
| Humains — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 41,7 % | T1 : 0,0 % · Partie : 39,9 % | T1 : 0,0 % · Partie : 40,4 % | T1 : 0,0 % · Partie : 41,0 % |
| **Entités** — Ratio collectif table | 76,6 % (n=50) | 69,6 % (n=198) | 70,9 % (n=468) | 70,6 % (n=552) |
| Entités — Secteur avant Repousse | 8,92/11 (81,1 %) | 7,91/11 (71,9 %) | 7,80/11 (70,9 %) | 7,73/11 (70,3 %) |
| Entités — Secteur après Repousse | 9,24/11 (84,0 %) | 8,19/11 (74,4 %) | 8,13/11 (73,9 %) | 7,97/11 (72,4 %) |
| Entités — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 15,0 % | T1 : 0,0 % · Partie : 29,0 % | T1 : 0,0 % · Partie : 31,3 % | T1 : 0,0 % · Partie : 29,6 % |
| **Insectes** — Ratio collectif table | 76,6 % (n=68) | 70,7 % (n=228) | 71,0 % (n=504) | 70,6 % (n=552) |
| Insectes — Secteur avant Repousse | 8,14/11 (74,0 %) | 7,05/11 (64,1 %) | 7,02/11 (63,8 %) | 7,11/11 (64,6 %) |
| Insectes — Secteur après Repousse | 8,57/11 (77,9 %) | 7,53/11 (68,4 %) | 7,36/11 (66,9 %) | 7,45/11 (67,7 %) |
| Insectes — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 33,3 % | T1 : 0,0 % · Partie : 37,2 % | T1 : 0,0 % · Partie : 40,8 % | T1 : 0,0 % · Partie : 40,0 % |

### 3.B4. Famille `B4` (`B4_EXPERT` & `B4_SANS_APPARIEMENT`)

| Peuple & indicateur | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- |
| **Mammifères** — Ratio collectif table | 72,1 % (n=56) | 70,4 % (n=208) | 71,2 % (n=480) | 72,1 % (n=552) |
| Mammifères — Secteur avant Repousse | 8,15/11 (74,1 %) | 7,76/11 (70,6 %) | 8,32/11 (75,6 %) | 8,49/11 (77,2 %) |
| Mammifères — Secteur après Repousse | 8,29/11 (75,4 %) | 8,21/11 (74,7 %) | 8,67/11 (78,8 %) | 8,83/11 (80,2 %) |
| Mammifères — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 29,2 % | T1 : 0,0 % · Partie : 27,7 % | T1 : 0,0 % · Partie : 22,9 % | T1 : 0,0 % · Partie : 17,6 % |
| **Reptiles** — Ratio collectif table | 74,2 % (n=56) | 71,8 % (n=208) | 71,2 % (n=480) | 72,1 % (n=552) |
| Reptiles — Secteur avant Repousse | 8,89/11 (80,8 %) | 8,41/11 (76,5 %) | 7,96/11 (72,4 %) | 8,09/11 (73,6 %) |
| Reptiles — Secteur après Repousse | 9,13/11 (83,0 %) | 8,72/11 (79,3 %) | 8,38/11 (76,2 %) | 8,46/11 (76,9 %) |
| Reptiles — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 18,1 % | T1 : 0,0 % · Partie : 22,3 % | T1 : 0,0 % · Partie : 24,7 % | T1 : 0,0 % · Partie : 21,9 % |
| **Oiseaux** — Ratio collectif table | 71,8 % (n=56) | 69,3 % (n=208) | 70,9 % (n=480) | 72,1 % (n=552) |
| Oiseaux — Secteur avant Repousse | 6,44/11 (58,6 %) | 6,64/11 (60,4 %) | 6,61/11 (60,1 %) | 6,48/11 (59,0 %) |
| Oiseaux — Secteur après Repousse | 6,85/11 (62,3 %) | 7,11/11 (64,7 %) | 7,13/11 (64,8 %) | 6,89/11 (62,7 %) |
| Oiseaux — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 45,8 % | T1 : 0,0 % · Partie : 43,9 % | T1 : 0,0 % · Partie : 43,1 % | T1 : 0,0 % · Partie : 45,1 % |
| **Humains** — Ratio collectif table | 72,9 % (n=50) | 71,8 % (n=198) | 71,6 % (n=468) | 72,1 % (n=552) |
| Humains — Secteur avant Repousse | 7,00/11 (63,6 %) | 7,02/11 (63,8 %) | 6,50/11 (59,1 %) | 6,63/11 (60,3 %) |
| Humains — Secteur après Repousse | 7,45/11 (67,7 %) | 7,57/11 (68,8 %) | 7,02/11 (63,8 %) | 7,12/11 (64,7 %) |
| Humains — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 40,0 % | T1 : 0,0 % · Partie : 35,9 % | T1 : 0,0 % · Partie : 43,5 % | T1 : 0,0 % · Partie : 39,6 % |
| **Entités** — Ratio collectif table | 73,9 % (n=50) | 69,5 % (n=198) | 71,4 % (n=468) | 72,1 % (n=552) |
| Entités — Secteur avant Repousse | 8,35/11 (75,9 %) | 7,92/11 (72,0 %) | 8,18/11 (74,4 %) | 8,35/11 (75,9 %) |
| Entités — Secteur après Repousse | 8,50/11 (77,3 %) | 8,10/11 (73,6 %) | 8,48/11 (77,1 %) | 8,62/11 (78,4 %) |
| Entités — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 18,3 % | T1 : 0,0 % · Partie : 29,0 % | T1 : 0,0 % · Partie : 23,6 % | T1 : 0,0 % · Partie : 19,8 % |
| **Insectes** — Ratio collectif table | 71,5 % (n=68) | 70,8 % (n=228) | 70,3 % (n=504) | 72,1 % (n=552) |
| Insectes — Secteur avant Repousse | 7,08/11 (64,4 %) | 6,56/11 (59,6 %) | 6,87/11 (62,5 %) | 7,35/11 (66,9 %) |
| Insectes — Secteur après Repousse | 7,79/11 (70,8 %) | 6,99/11 (63,6 %) | 7,28/11 (66,2 %) | 7,70/11 (70,0 %) |
| Insectes — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 39,6 % | T1 : 0,0 % · Partie : 46,7 % | T1 : 0,0 % · Partie : 43,6 % | T1 : 0,0 % · Partie : 36,2 % |

### 3.B6. Famille `B6` (`B6_ROLLOUT` x1, x2 & x4)

| Peuple & indicateur | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- |
| **Mammifères** — Ratio collectif table | 76,6 % (n=84) | 78,3 % (n=312) | 79,6 % (n=720) | 80,2 % (n=828) |
| Mammifères — Secteur avant Repousse | 6,83/11 (62,1 %) | 7,45/11 (67,8 %) | 7,43/11 (67,6 %) | 7,52/11 (68,4 %) |
| Mammifères — Secteur après Repousse | 7,76/11 (70,6 %) | 8,35/11 (75,9 %) | 8,43/11 (76,7 %) | 8,64/11 (78,6 %) |
| Mammifères — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 40,7 % | T1 : 0,0 % · Partie : 30,2 % | T1 : 0,0 % · Partie : 29,1 % | T1 : 0,0 % · Partie : 24,8 % |
| **Reptiles** — Ratio collectif table | 81,9 % (n=84) | 79,6 % (n=312) | 80,3 % (n=720) | 80,2 % (n=828) |
| Reptiles — Secteur avant Repousse | 8,77/11 (79,7 %) | 8,06/11 (73,3 %) | 8,39/11 (76,3 %) | 8,43/11 (76,7 %) |
| Reptiles — Secteur après Repousse | 9,38/11 (85,3 %) | 8,79/11 (79,9 %) | 9,21/11 (83,7 %) | 9,30/11 (84,5 %) |
| Reptiles — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 16,7 % | T1 : 0,0 % · Partie : 23,6 % | T1 : 0,0 % · Partie : 17,9 % | T1 : 0,0 % · Partie : 16,2 % |
| **Oiseaux** — Ratio collectif table | 78,6 % (n=84) | 78,4 % (n=312) | 79,9 % (n=720) | 80,2 % (n=828) |
| Oiseaux — Secteur avant Repousse | 7,26/11 (66,0 %) | 7,50/11 (68,2 %) | 7,49/11 (68,1 %) | 7,28/11 (66,2 %) |
| Oiseaux — Secteur après Repousse | 8,15/11 (74,1 %) | 8,47/11 (77,0 %) | 8,42/11 (76,5 %) | 8,31/11 (75,5 %) |
| Oiseaux — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 31,5 % | T1 : 0,0 % · Partie : 27,0 % | T1 : 0,0 % · Partie : 27,3 % | T1 : 0,0 % · Partie : 30,8 % |
| **Humains** — Ratio collectif table | 80,0 % (n=75) | 79,4 % (n=297) | 80,2 % (n=702) | 80,2 % (n=828) |
| Humains — Secteur avant Repousse | 8,19/11 (74,4 %) | 7,81/11 (71,0 %) | 7,51/11 (68,3 %) | 7,61/11 (69,2 %) |
| Humains — Secteur après Repousse | 8,92/11 (81,1 %) | 8,68/11 (78,9 %) | 8,52/11 (77,4 %) | 8,63/11 (78,5 %) |
| Humains — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 23,3 % | T1 : 0,0 % · Partie : 25,6 % | T1 : 0,0 % · Partie : 26,0 % | T1 : 0,0 % · Partie : 24,2 % |
| **Entités** — Ratio collectif table | 83,1 % (n=75) | 79,2 % (n=297) | 80,6 % (n=702) | 80,2 % (n=828) |
| Entités — Secteur avant Repousse | 9,20/11 (83,6 %) | 8,76/11 (79,6 %) | 8,89/11 (80,9 %) | 8,78/11 (79,8 %) |
| Entités — Secteur après Repousse | 9,56/11 (86,9 %) | 9,27/11 (84,3 %) | 9,39/11 (85,3 %) | 9,27/11 (84,3 %) |
| Entités — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 11,1 % | T1 : 0,0 % · Partie : 15,0 % | T1 : 0,0 % · Partie : 12,8 % | T1 : 0,0 % · Partie : 14,0 % |
| **Insectes** — Ratio collectif table | 81,6 % (n=102) | 79,4 % (n=342) | 80,1 % (n=756) | 80,2 % (n=828) |
| Insectes — Secteur avant Repousse | 8,55/11 (77,7 %) | 7,84/11 (71,3 %) | 8,10/11 (73,7 %) | 7,83/11 (71,2 %) |
| Insectes — Secteur après Repousse | 9,23/11 (83,9 %) | 8,67/11 (78,8 %) | 8,93/11 (81,1 %) | 8,81/11 (80,1 %) |
| Insectes — Coupe rase du Cœur (T1 / Partie) | T1 : 0,0 % · Partie : 25,0 % | T1 : 0,0 % · Partie : 29,4 % | T1 : 0,0 % · Partie : 23,7 % | T1 : 0,0 % · Partie : 28,7 % |
