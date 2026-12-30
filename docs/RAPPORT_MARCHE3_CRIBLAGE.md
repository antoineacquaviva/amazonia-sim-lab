# Marche 3 — Criblage matériel `C0..C9`, étalonnage actif des 9 Présages & comparaison `F1` vs `F2`

- Périmètre d'exploration : mode `EXPLORATION_M2_M3` (`holdout_violations = 0`, `decisions_non_retrouvees = 0` sur tous les tirs).
- Temps 2 (criblage en 7 tours pleins sans arrêt Présage) : `10` réglages × `1 773` parties sur les `197` tables naturelles = **`17730` parties**.
- Finaliste Groupe 1 (plateau `1-1-2-3-4` et horloge `H0` conservés) : **`C3_POS_22_INS1`** ((2,2) / P=3 / I=(3,)).
- Finaliste Groupe 2 (levier forêt et/ou horloge activé) : **`C6_FORET_12233_D23`** (1-2-2-3-3 (11), H0, (2,3) / P=4 / I=(3,4)).

## 1. Criblage parallèle en 7 tours pleins des 10 réglages `C0..C9` (`sans_arret_presage=True`)

### 1.1 Vue d'ensemble par famille de joueurs simulés et critères de sélection (`1 773` parties par réglage)

| Réglage | Forêt (total) | Horloge | Mise en place | `< 15 %` (comp.) | `> 95 %` (comp.) | Cœur rasé T1 | Cœur rasé 7T | `B1` | `B3` | `B4` | `B6 x1` | `B6 x4` | Amp. `3J–6J` (`B6`) | Écart `B6 x4 − B1` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_TEMOIN_M2` | 1-1-2-3-4 (11) | `H0` | `(1,2) / P=3 / I=(2,3)` | 0,00 % | 2,18 % | 0,00 % | 84,0 % | 55,6 % | 67,3 % | 68,9 % | 74,1 % | 82,3 % | 1,2 % | +26,7 pt |
| `C1_POS_22` | 1-1-2-3-4 (11) | `H0` | `(2,2) / P=3 / I=(3,4)` | 0,00 % | 0,80 % | 0,00 % | 92,7 % | 51,4 % | 62,6 % | 62,7 % | 69,3 % | 78,0 % | 1,5 % | +26,7 pt |
| `C2_POS_23` | 1-1-2-3-4 (11) | `H0` | `(2,3) / P=4 / I=(3,4)` | 0,00 % | 0,44 % | 42,28 % | 97,3 % | 46,0 % | 57,0 % | 57,7 % | 63,3 % | 71,0 % | 1,7 % | +25,0 pt |
| `C3_POS_22_INS1` | 1-1-2-3-4 (11) | `H0` | `(2,2) / P=3 / I=(3,)` | 0,00 % | 0,87 % | 0,00 % | 92,4 % | 50,4 % | 61,9 % | 61,9 % | 68,5 % | 77,6 % | 3,2 % | +27,1 pt |
| `C4_FORET_11233_D22` | 1-1-2-3-3 (10) | `H0` | `(2,2) / P=3 / I=(3,4)` | 0,00 % | 0,58 % | 0,00 % | 89,6 % | 57,4 % | 67,6 % | 65,8 % | 72,4 % | 79,9 % | 0,8 % | +22,5 pt |
| `C5_FORET_12224_D12` | 1-2-2-2-4 (11) | `H0` | `(1,2) / P=3 / I=(2,3)` | 0,00 % | 1,38 % | 0,00 % | 83,0 % | 60,2 % | 69,5 % | 70,3 % | 76,1 % | 82,6 % | 1,1 % | +22,4 pt |
| `C6_FORET_12233_D23` | 1-2-2-3-3 (11) | `H0` | `(2,3) / P=4 / I=(3,4)` | 0,00 % | 0,07 % | 34,37 % | 95,5 % | 55,3 % | 65,2 % | 65,0 % | 69,9 % | 76,5 % | 0,5 % | +21,2 pt |
| `C7_FORET_12234_D22` | 1-2-2-3-4 (12) | `H0` | `(2,2) / P=3 / I=(3,4)` | 0,00 % | 0,36 % | 0,00 % | 91,6 % | 52,6 % | 63,5 % | 64,1 % | 71,1 % | 78,6 % | 2,9 % | +26,0 pt |
| `C8_HORLOGE_H1_D22` | 1-1-2-3-4 (11) | `H1_ALTERNEE` | `(2,2) / P=3 / I=(3,4)` | 0,00 % | 0,65 % | 1,02 % | 87,3 % | 53,0 % | 64,9 % | 64,5 % | 71,9 % | 79,4 % | 2,2 % | +26,4 pt |
| `C9_CROISE_12234_H2_D22` | 1-2-2-3-4 (12) | `H2_EQUILIBREE_222` | `(2,2) / P=3 / I=(3,4)` | 0,00 % | 0,00 % | 1,89 % | 83,8 % | 53,8 % | 65,7 % | 64,8 % | 72,2 % | 80,4 % | 3,8 % | +26,7 pt |

### 1.2 Tenue par taille de table (`3J / 4J / 5J / 6J`) séparément par famille (`B3`, `B4`, `B6 x1`)

| Réglage | Famille | 3J | 4J | 5J | 6J | Global famille | Avant Repousse | Apport Repousse |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_TEMOIN_M2` | `B3` | 69,1 % | 67,1 % | 67,1 % | 67,3 % | 67,3 % | 61,4 % | +5,9 pt |
| `C0_TEMOIN_M2` | `B4` | 68,3 % | 68,4 % | 69,1 % | 69,1 % | 68,9 % | 63,7 % | +5,2 pt |
| `C0_TEMOIN_M2` | `B6 x1` | 73,4 % | 74,6 % | 73,7 % | 74,4 % | 74,1 % | 65,8 % | +8,3 pt |
| `C1_POS_22` | `B3` | 58,9 % | 62,6 % | 63,5 % | 62,7 % | 62,6 % | 57,3 % | +5,3 pt |
| `C1_POS_22` | `B4` | 58,8 % | 62,9 % | 62,3 % | 64,3 % | 62,7 % | 57,8 % | +4,9 pt |
| `C1_POS_22` | `B6 x1` | 68,3 % | 69,1 % | 69,9 % | 69,1 % | 69,3 % | 61,7 % | +7,6 pt |
| `C2_POS_23` | `B3` | 57,8 % | 57,4 % | 56,8 % | 56,7 % | 57,0 % | 51,9 % | +5,1 pt |
| `C2_POS_23` | `B4` | 55,5 % | 58,4 % | 57,6 % | 58,2 % | 57,7 % | 53,0 % | +4,7 pt |
| `C2_POS_23` | `B6 x1` | 62,5 % | 64,2 % | 63,6 % | 62,6 % | 63,3 % | 55,5 % | +7,8 pt |
| `C3_POS_22_INS1` | `B3` | 58,2 % | 61,6 % | 62,7 % | 62,3 % | 61,9 % | 56,5 % | +5,4 pt |
| `C3_POS_22_INS1` | `B4` | 59,2 % | 61,3 % | 62,2 % | 63,1 % | 61,9 % | 57,3 % | +4,7 pt |
| `C3_POS_22_INS1` | `B6 x1` | 65,8 % | 68,3 % | 69,0 % | 68,9 % | 68,5 % | 60,6 % | +7,9 pt |
| `C4_FORET_11233_D22` | `B3` | 65,2 % | 67,9 % | 67,9 % | 67,7 % | 67,6 % | 61,7 % | +5,8 pt |
| `C4_FORET_11233_D22` | `B4` | 63,8 % | 64,8 % | 66,8 % | 66,2 % | 65,8 % | 60,8 % | +5,0 pt |
| `C4_FORET_11233_D22` | `B6 x1` | 72,0 % | 72,2 % | 72,8 % | 72,3 % | 72,4 % | 63,9 % | +8,5 pt |
| `C5_FORET_12224_D12` | `B3` | 70,6 % | 68,5 % | 69,8 % | 69,7 % | 69,5 % | 64,0 % | +5,5 pt |
| `C5_FORET_12224_D12` | `B4` | 69,7 % | 71,5 % | 70,3 % | 69,6 % | 70,3 % | 65,6 % | +4,8 pt |
| `C5_FORET_12224_D12` | `B6 x1` | 76,8 % | 75,7 % | 75,7 % | 76,5 % | 76,1 % | 68,1 % | +8,0 pt |
| `C6_FORET_12233_D23` | `B3` | 67,5 % | 66,4 % | 64,7 % | 64,1 % | 65,2 % | 59,9 % | +5,3 pt |
| `C6_FORET_12233_D23` | `B4` | 65,0 % | 67,1 % | 64,3 % | 64,3 % | 65,0 % | 60,1 % | +4,9 pt |
| `C6_FORET_12233_D23` | `B6 x1` | 69,6 % | 69,8 % | 69,7 % | 70,1 % | 69,9 % | 62,0 % | +7,9 pt |
| `C7_FORET_12234_D22` | `B3` | 63,7 % | 63,0 % | 64,0 % | 63,2 % | 63,5 % | 58,6 % | +4,9 pt |
| `C7_FORET_12234_D22` | `B4` | 61,9 % | 64,6 % | 63,8 % | 64,9 % | 64,1 % | 59,2 % | +5,0 pt |
| `C7_FORET_12234_D22` | `B6 x1` | 69,2 % | 70,0 % | 71,3 % | 72,2 % | 71,1 % | 63,0 % | +8,0 pt |
| `C8_HORLOGE_H1_D22` | `B3` | 65,5 % | 66,2 % | 63,9 % | 64,8 % | 64,9 % | 59,6 % | +5,3 pt |
| `C8_HORLOGE_H1_D22` | `B4` | 61,1 % | 63,8 % | 64,4 % | 66,3 % | 64,5 % | 59,6 % | +4,9 pt |
| `C8_HORLOGE_H1_D22` | `B6 x1` | 70,5 % | 72,8 % | 72,1 % | 71,5 % | 71,9 % | 64,6 % | +7,3 pt |
| `C9_CROISE_12234_H2_D22` | `B3` | 64,7 % | 66,2 % | 65,4 % | 66,1 % | 65,7 % | 60,5 % | +5,2 pt |
| `C9_CROISE_12234_H2_D22` | `B4` | 64,0 % | 65,0 % | 64,0 % | 66,0 % | 64,8 % | 59,8 % | +5,0 pt |
| `C9_CROISE_12234_H2_D22` | `B6 x1` | 70,0 % | 71,7 % | 71,7 % | 73,8 % | 72,2 % | 64,5 % | +7,6 pt |

## 2. Trace déterministe de sélection des deux finalistes `F1` et `F2` (zéro note composite)

### 2.1 Sélection de `F1` — Groupe 1 (plateau 1-1-2-3-4 et H0)

- Candidats du groupe : `C1_POS_22`, `C2_POS_23`, `C3_POS_22_INS1`.
- **Filtre 1 (`LR-O1` : `< 15 % <= 0,2 %` et `> 95 % <= 2,0 %`)** : qualification directe (part < 15 % <= 0,2 % et part > 95 % <= 2,0 %) → `C1_POS_22`, `C2_POS_23`, `C3_POS_22_INS1`.
- **Filtre 2 (zone Mode Normal `[55,0 % ; 70,0 %]` et amplitude `3J–6J <= 4,5 pts` sur `B6 x1`)** : qualification directe (B6 dans [55,0 % ; 70,0 %] et amplitude 3J-6J <= 4,5 pts) → `C1_POS_22`, `C2_POS_23`, `C3_POS_22_INS1`.
- **Filtre 3 (écart stratégique `B6 x4 − B1`)** : maximum de (B6 x4 - B1) → finaliste retenu **`C3_POS_22_INS1`**.

### 2.2 Sélection de `F2` — Groupe 2 (levier forêt et/ou horloge)

- Candidats du groupe : `C4_FORET_11233_D22`, `C5_FORET_12224_D12`, `C6_FORET_12233_D23`, `C7_FORET_12234_D22`, `C8_HORLOGE_H1_D22`, `C9_CROISE_12234_H2_D22`.
- **Filtre 1 (`LR-O1` : `< 15 % <= 0,2 %` et `> 95 % <= 2,0 %`)** : qualification directe (part < 15 % <= 0,2 % et part > 95 % <= 2,0 %) → `C4_FORET_11233_D22`, `C5_FORET_12224_D12`, `C6_FORET_12233_D23`, `C7_FORET_12234_D22`, `C8_HORLOGE_H1_D22`, `C9_CROISE_12234_H2_D22`.
- **Filtre 2 (zone Mode Normal `[55,0 % ; 70,0 %]` et amplitude `3J–6J <= 4,5 pts` sur `B6 x1`)** : qualification directe (B6 dans [55,0 % ; 70,0 %] et amplitude 3J-6J <= 4,5 pts) → `C6_FORET_12233_D23`.
- **Filtre 3 (écart stratégique `B6 x4 − B1`)** : maximum de (B6 x4 - B1) → finaliste retenu **`C6_FORET_12233_D23`**.

## 3. Étalonnage actif en boucle fermée des 9 Présages (`S_0` → `S_final` → Temps 3)

### 3.1 Grilles `S_0` et `S_final` pour `F1` (`C3_POS_22_INS1`)

| Présage | Nom | Famille | `S_0` `[3J,4J,5J,6J]` | `S_final` `[3J,4J,5J,6J]` | Passe A T6 (`S_0`) | Passe B `T1–T3` | Passe B `T1–T6` (`S_0`) | Temps 3 `T1–T3` (`S_final`) | Temps 3 `T1–T6` (`S_final`) | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `#01` | Le Caïman noir | Éveil | `[8, 11, 12, 13]` | `[8, 11, 12, 14]` | 8,2 % | 1 / 256 | 15,6 % | 3 / 616 | 18,8 % | 23,2 % | 10,1 % | 25,3 % | 16,1 % |
| `#03` | L'Atèle | Éveil | `[11, 11, 14, 14]` | `[11, 13, 15, 15]` | 9,0 % | 5 / 256 | 19,5 % | 0 / 602 | 15,3 % | 24,5 % | 21,0 % | 10,3 % | 15,6 % |
| `#05` | Le Toucan toco | Éveil | `[8, 10, 14, 14]` | `[8, 10, 13, 15]` | 8,2 % | 1 / 256 | 17,2 % | 1 / 574 | 18,8 % | 9,5 % | 31,7 % | 16,1 % | 15,4 % |
| `#13` | Le Tamanoir | Éveil | `[11, 14, 14, 17]` | `[13, 16, 16, 16]` | 4,7 % | 3 / 256 | 19,1 % | 1 / 581 | 15,0 % | 7,1 % | 7,1 % | 17,1 % | 18,6 % |
| `#14` | Le Téju | Éveil | `[8, 10, 14, 16]` | `[9, 12, 14, 17]` | 10,2 % | 2 / 256 | 22,7 % | 2 / 623 | 20,2 % | 7,1 % | 13,5 % | 31,6 % | 14,3 % |
| `#15` | Le Colibri | Éveil | `[12, 12, 14, 18]` | `[11, 14, 15, 17]` | 7,4 % | 2 / 256 | 11,7 % | 6 / 623 | 16,1 % | 23,8 % | 8,6 % | 22,4 % | 11,3 % |
| `#19` | La Ruche des Mélipones | Sommeil | `[6, 6, 8, 9]` | `[8, 8, 10, 11]` | 19,9 % | 6 / 256 | 55,1 % | 0 / 574 | 40,1 % | 40,5 % | 43,9 % | 36,4 % | 41,9 % |
| `#20` | Les Jardins des Coupe-Feuilles | Sommeil | `[4, 6, 8, 10]` | `[4, 8, 9, 11]` | 20,3 % | 2 / 256 | 32,4 % | 6 / 602 | 27,9 % | 33,9 % | 18,4 % | 30,2 % | 28,1 % |
| `#29` | L'Aïeule d'Écorce | Sommeil | `[5, 7, 9, 11]` | `[7, 7, 11, 12]` | 22,3 % | 2 / 256 | 43,4 % | 1 / 595 | 31,4 % | 12,2 % | 34,7 % | 26,5 % | 38,4 % |

### 3.2 Grilles `S_0` et `S_final` pour `F2` (`C6_FORET_12233_D23`)

| Présage | Nom | Famille | `S_0` `[3J,4J,5J,6J]` | `S_final` `[3J,4J,5J,6J]` | Passe A T6 (`S_0`) | Passe B `T1–T3` | Passe B `T1–T6` (`S_0`) | Temps 3 `T1–T3` (`S_final`) | Temps 3 `T1–T6` (`S_final`) | 3J | 4J | 5J | 6J |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `#01` | Le Caïman noir | Éveil | `[7, 9, 11, 11]` | `[8, 9, 11, 11]` | 9,0 % | 0 / 256 | 18,4 % | 1 / 616 | 20,5 % | 25,0 % | 21,0 % | 15,2 % | 24,1 % |
| `#03` | L'Atèle | Éveil | `[14, 14, 16, 18]` | `[14, 14, 15, 17]` | 6,6 % | 0 / 256 | 15,6 % | 3 / 602 | 25,2 % | 28,6 % | 34,3 % | 22,3 % | 23,2 % |
| `#05` | Le Toucan toco | Éveil | `[9, 11, 13, 14]` | `[9, 13, 13, 14]` | 9,4 % | 1 / 256 | 18,4 % | 1 / 574 | 16,0 % | 14,3 % | 7,1 % | 14,7 % | 24,2 % |
| `#13` | Le Tamanoir | Éveil | `[11, 12, 15, 18]` | `[13, 14, 16, 17]` | 9,8 % | 2 / 256 | 19,5 % | 2 / 581 | 14,1 % | 39,3 % | 22,2 % | 11,5 % | 8,6 % |
| `#14` | Le Téju | Éveil | `[8, 11, 15, 20]` | `[8, 13, 14, 19]` | 5,5 % | 1 / 256 | 12,1 % | 1 / 623 | 12,5 % | 17,9 % | 15,9 % | 18,6 % | 4,2 % |
| `#15` | Le Colibri | Éveil | `[10, 15, 15, 15]` | `[11, 14, 16, 16]` | 5,1 % | 2 / 256 | 12,1 % | 0 / 623 | 11,4 % | 14,3 % | 11,4 % | 13,1 % | 9,1 % |
| `#19` | La Ruche des Mélipones | Sommeil | `[3, 6, 7, 9]` | `[5, 8, 9, 11]` | 22,3 % | 13 / 256 | 52,3 % | 8 / 574 | 40,4 % | 59,5 % | 50,0 % | 36,4 % | 36,4 % |
| `#20` | Les Jardins des Coupe-Feuilles | Sommeil | `[6, 7, 9, 11]` | `[5, 7, 10, 11]` | 11,7 % | 1 / 256 | 30,9 % | 1 / 602 | 25,1 % | 19,6 % | 30,6 % | 23,3 % | 26,1 % |
| `#29` | L'Aïeule d'Écorce | Sommeil | `[4, 8, 10, 12]` | `[6, 8, 11, 13]` | 20,7 % | 2 / 256 | 35,9 % | 2 / 595 | 27,1 % | 14,3 % | 28,6 % | 28,6 % | 27,6 % |

## 4. Comparaison directe Marche 2 (`C0`) vs Finaliste `F1` vs Finaliste `F2` (Mode Normal & Sonde Mode Difficile)

### 4.1 Repères globaux sur les `5 432` parties compétentes du Mode Normal (Présages actifs)

| Indicateur | Marche 2 (`C0`, départ `1–2`) | Finaliste `F1` (`C3_POS_22_INS1`) | Finaliste `F2` (`C6_FORET_12233_D23`) |
| --- | ---: | ---: | ---: |
| Parties compétentes Mode Normal | `5432` | `5432` | `5432` |
| Arrêts `T1–T3` (`LR-O1`) | 2,96 % | 0,37 % | 0,35 % |
| Arrêts `T4` | 9,41 % | 4,60 % | 4,68 % |
| Arrêts `T5–T6` | 27,4 % | 17,4 % | 16,1 % |
| Parties allant au `Tour 7` | 60,3 % | 77,7 % | 78,9 % |
| Part `< 15 %` après Repousse | 0,00 % | 0,00 % | 0,00 % |
| Part `> 95 %` après Repousse | 3,77 % | 1,09 % | 0,31 % |
| Parties avec Coupe rase d'un Cœur dès `T1` | 0,00 % | 0,18 % | 33,52 % |
| Parties avec Coupe rase d'un Cœur (toute la partie) | 79,1 % | 90,9 % | 94,8 % |
| Couple de scènes (Lecteur 3 : témoin / contre-scène) | `N4-MORI` (T3, 100,0 %) / `N4-MOEI` (T7, 29,5 %) | `N4-MORH` (T4, 100,0 %) / `N5-MHOEI` (T7, 29,1 %) | `N3-MOI` (T7, 100,0 %) / `N3-MOI` (T7, 30,3 %) |
| Arbre en 5 tests (Lecteur 2) | tient probablement au joueur simulé | tient probablement au joueur simulé | tient probablement au joueur simulé |

### 4.2 Ratios d'Arbres sauvés par profil et par taille (`3J / 4J / 5J / 6J`) — Mode Normal vs Sonde Mode Difficile

- Sonde Mode Difficile `F1` (`985` parties, même forêt, même horloge et même grille `S_final(F1)`) : machines `(2, 3)`, Piège `4`, Insectes `(4,)`.
- Sonde Mode Difficile `F2` (`985` parties, même forêt, même horloge et même grille `S_final(F2)`) : machines `(3, 3)`, Piège `4`, Insectes `(4,)`.

| Campagne | Mode | Profil | 3J | 4J | 5J | 6J | Global profil |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Marche 2 (`C0`) | Normal | `B1_DEBUTANT` | 64,8 % | 61,7 % | 61,8 % | 64,0 % | 62,8 % |
| Marche 2 (`C0`) | Normal | `B3_ATTENTIF` | 73,4 % | 69,3 % | 70,3 % | 68,4 % | 69,8 % |
| Marche 2 (`C0`) | Normal | `B4_EXPERT` | 69,0 % | 69,8 % | 70,3 % | 70,5 % | 70,1 % |
| Marche 2 (`C0`) | Normal | `B6_ROLLOUT` | 75,2 % | 76,0 % | 75,9 % | 75,8 % | 75,8 % |
| Marche 2 (`C0`) | Normal | `B6_ROLLOUT_X4` | 82,9 % | 82,8 % | 83,6 % | 83,5 % | 83,3 % |
| Marche 2 (`C0`) | Difficile | `B1_DEBUTANT` | 50,3 % | 50,6 % | 46,3 % | 46,3 % | 47,7 % |
| Marche 2 (`C0`) | Difficile | `B4_EXPERT` | 57,9 % | 60,5 % | 56,5 % | 58,0 % | 58,0 % |
| Marche 2 (`C0`) | Difficile | `B6_ROLLOUT` | 61,8 % | 67,4 % | 63,7 % | 63,2 % | 64,2 % |
| Marche 2 (`C0`) | Difficile | `B6_ROLLOUT_X4` | 73,5 % | 72,3 % | 72,7 % | 72,5 % | 72,6 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Normal | `B1_DEBUTANT` | 55,2 % | 53,6 % | 54,6 % | 51,9 % | 53,6 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Normal | `B3_ATTENTIF` | 63,3 % | 61,6 % | 62,0 % | 60,9 % | 61,7 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Normal | `B4_EXPERT` | 62,7 % | 62,5 % | 63,5 % | 63,7 % | 63,2 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Normal | `B6_ROLLOUT` | 69,0 % | 68,8 % | 69,8 % | 70,3 % | 69,7 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Normal | `B6_ROLLOUT_X4` | 76,2 % | 78,4 % | 78,8 % | 78,2 % | 78,3 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Difficile | `B1_DEBUTANT` | 48,6 % | 49,0 % | 46,2 % | 44,7 % | 46,6 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Difficile | `B4_EXPERT` | 56,2 % | 58,0 % | 55,3 % | 57,2 % | 56,6 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Difficile | `B6_ROLLOUT` | 61,5 % | 66,7 % | 63,7 % | 63,5 % | 64,1 % |
| Finaliste `F1` (`C3_POS_22_INS1`) | Difficile | `B6_ROLLOUT_X4` | 70,2 % | 72,9 % | 71,3 % | 72,0 % | 71,8 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Normal | `B1_DEBUTANT` | 60,1 % | 57,7 % | 56,8 % | 56,9 % | 57,3 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Normal | `B3_ATTENTIF` | 67,2 % | 64,1 % | 63,0 % | 63,1 % | 63,7 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Normal | `B4_EXPERT` | 66,4 % | 65,0 % | 64,3 % | 64,1 % | 64,6 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Normal | `B6_ROLLOUT` | 70,6 % | 70,8 % | 70,6 % | 70,3 % | 70,5 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Normal | `B6_ROLLOUT_X4` | 77,1 % | 76,8 % | 77,5 % | 76,7 % | 77,1 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Difficile | `B1_DEBUTANT` | 58,3 % | 56,7 % | 57,0 % | 54,7 % | 56,4 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Difficile | `B4_EXPERT` | 65,6 % | 66,2 % | 63,7 % | 63,6 % | 64,5 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Difficile | `B6_ROLLOUT` | 64,1 % | 66,5 % | 68,0 % | 67,8 % | 67,2 % |
| Finaliste `F2` (`C6_FORET_12233_D23`) | Difficile | `B6_ROLLOUT_X4` | 74,8 % | 75,9 % | 75,6 % | 75,0 % | 75,4 % |
