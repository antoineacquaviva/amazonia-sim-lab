# Referentiel d'evaluation complet — Coeur V9 scelle (Certification pré-Etape 5)

- **Volume certifie** : **17,336 parties** appariees par paires chirales (`197` paires miroirs = `394` tables, 3 a 6 joueurs) en **650.5 s** (7 coeurs), **0 violation d'invariant**, **10/10 portes au vert**.

## 1. Verdict des 10 Portes du Referentiel

| Porte | Statut | Mesure observee |
| :--- | :---: | :--- |
| **1. Invariants physiques & conservation fermee** | **OK** | 0 violation sur 100 % des parties |
| **2. Zero pause avant silence & zero interruption de combat** | **OK** | avant_silence=0.00, plein_combat=0.00 |
| **3. Budget gestuel (<= 450 a blanc, <= 520 en etalon)** | **OK** | max_blanc=416.1, max_etalon=426.4 |
| **4. Budget d'arrets BGA (<= 3.0/t a blanc, <= 5.0/t en etalon)** | **OK** | max_blanc=2.25/t, max_etalon=3.79/t (dual15=3.79/t) |
| **5. Cible Normal Etalon (58 % - 66 %) & oxygene T1-T3 (>= 6.5 tuiles)** | **OK** | survie=58.63 %, tuiles_T1_3=7.76 |
| **6. Symetrie chirale 197 paires miroirs (|ecart| <= 0.50 pt)** | **OK** | Normal_Blanc=+0.000 pt, Normal_Etalon=+0.000 pt |
| **7. Equite d'equipe des 6 Peuples (amplitude <= 1.50 pt en Normal Etalon)** | **OK** | Normal_Etalon=0.54 pt, Dual15=0.83 pt |
| **8. Regularite locale des Gardiens (0.55-1.40/t & ratio 6J/3J dans 0.80-1.25)** | **OK** | cadence=0.629/t (dual15=0.603/t), ratio_6J_3J=0.91 |
| **9. Echelle de maitrise monotone & gain de coordination muette a 3J** | **OK** | 32.4 < 54.2 < 58.6 < 58.7 < 66.2 % | gain_3J=+4.85 pts |
| **10. Anti-hegemonie (sanction Tout-en-foret <= -5 pt) & 0 % Sommeil blanc sans H** | **OK** | Tout_en_foret=-5.27 pts, Sommeil_blanc_sans_H=0.00 % |

## 2. Les 4 niveaux de difficulte & Double Horizon (30 tuiles etalons + 15 doubles declencheurs)

| Bras | Jeu edite (20% pires) | Horizon T7 complet (usure evitee) | 3J -> 6J | Eveil / Sommeil | Gestes (E1..E5) | BGA/t | Symetrie 197p | Gardiens (6J/3J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decouverte (Face 1, pos. 1-2) - 30 tuiles etalons** | **62.90 %** (53.0 %) | 62.46 % (+5.5 pt) | 58.9 -> 63.3 % | 5.8 / 2.28 % | 419.5 (73/67/37/212/31) | **2.95** | +0.00 pt | 0.620 (0.91) |
| **Normal (Face 1, pos. 2-3) - 30 tuiles etalons** | **58.63 %** (48.1 %) | 58.38 % (+4.9 pt) | 54.3 -> 59.8 % | 3.0 / 2.03 % | 426.4 (74/67/38/215/32) | **3.25** | +0.00 pt | 0.629 (0.91) |
| **Tendu (Face 2, pos. 1-2) - 30 tuiles etalons** | **59.47 %** (45.6 %) | 59.18 % (+5.2 pt) | 56.3 -> 60.7 % | 4.8 / 0.76 % | 423.6 (74/68/36/214/32) | **2.71** | +0.00 pt | 0.627 (0.94) |
| **Expert (Face 2, pos. 2-3) - 30 tuiles etalons** | **54.21 %** (40.1 %) | 53.83 % (+6.5 pt) | 49.9 -> 56.0 % | 3.3 / 2.54 % | 426.3 (73/67/38/216/32) | **3.05** | +0.00 pt | 0.622 (1.01) |
| **Normal Etalon - 15 Gardiens a double declencheur (6 cases)** | **58.27 %** (47.2 %) | 58.05 % (+5.1 pt) | 54.3 -> 59.6 % | 2.5 / 1.78 % | 425.5 (74/67/38/215/32) | **3.79** | +0.00 pt | 0.603 (0.92) |

## 3. Les 4 niveaux de difficulte — Coeur a blanc (Double Horizon)

| Bras | Jeu edite (20% pires) | Horizon T7 complet | 3J -> 6J | Eveil / Sommeil (sans H) | Gestes | BGA/t | Symetrie 197p | Pertes T5-T7 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decouverte (Face 1, pos. 1-2) - Coeur a blanc** | **61.67 %** (50.6 %) | 61.28 % | 56.0 -> 63.0 % | 6.1 / 0.00 % (0.00 %) | 407.7 | **2.25** | +0.00 pt | 32.3 % |
| **Normal (Face 1, pos. 2-3) - Coeur a blanc** | **54.66 %** (42.0 %) | 54.51 % | 49.6 -> 56.8 % | 2.5 / 0.00 % (0.00 %) | 413.5 | **2.12** | +0.00 pt | 32.7 % |
| **Tendu (Face 2, pos. 1-2) - Coeur a blanc** | **56.70 %** (43.2 %) | 56.41 % | 53.2 -> 58.7 % | 3.8 / 0.00 % (0.00 %) | 414.4 | **2.16** | +0.00 pt | 32.5 % |
| **Expert (Face 2, pos. 2-3) - Coeur a blanc** | **47.77 %** (33.2 %) | 47.62 % | 42.0 -> 50.3 % | 2.0 / 0.00 % (0.00 %) | 416.1 | **2.22** | +0.00 pt | 30.2 % |

## 4. Echelle de maitrise (6 echelons en Normal Etalon)

| Echelon | Survie 394 | 20% pires parties | 3J -> 6J | Eveil / Sommeil | Tuiles tot. | Arrets BGA/t |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Coups legaux au hasard** | **33.35 %** | 21.0 % | 31.4 -> 34.8 % | 0.0 / 0.00 % | 2.82 | **1.97** |
| **2. Debutants reactifs sans construction** | **32.41 %** | 21.1 % | 31.0 -> 33.4 % | 0.0 / 0.00 % | 0.00 | **0.86** |
| **3. Joueurs occasionnels** | **54.20 %** | 42.1 % | 50.1 -> 55.5 % | 2.0 / 3.81 % | 10.53 | **3.06** |
| **4. Bonne equipe attentive muette** | **58.63 %** | 48.1 % | 54.3 -> 59.8 % | 3.0 / 2.03 % | 10.62 | **3.25** |
| **5. Excellente equipe muette (anticipation 1 tour)** | **58.73 %** | 47.4 % | 54.2 -> 59.9 % | 3.6 / 4.06 % | 10.70 | **3.29** |
| **6. Excellente equipe paravents ouverts** | **66.20 %** | 56.9 % | 62.9 -> 66.9 % | 2.0 / 4.06 % | 10.44 | **3.28** |

## 5. Les 5 regimes de coordination sous paravent (Normal Etalon)

| Regime | Survie 394 | 3 joueurs | 6 joueurs | Tuiles tot. |
| :--- | :---: | :---: | :---: | :---: |
| **1. Hasard legal** | **33.35 %** | 31.44 % | 34.75 % | 2.82 |
| **2. Bulle aveugle (plateau commun seul)** | **53.21 %** | 49.47 % | 55.51 % | 10.55 |
| **3. Paravent prive en pose simultanee pure** | **56.65 %** | 51.36 % | 58.19 % | 10.57 |
| **4. Bonne equipe attentive muette** | **58.63 %** | 54.32 % | 59.75 % | 10.62 |
| **5. Bonne equipe paravents ouverts** | **65.51 %** | 62.88 % | 66.46 % | 10.50 |

## 6. Audit de pluralite et d'anti-hegemonie (7 orientations en Normal Etalon)

| Orientation | Survie 394 (ecart Equilibre) | Eveil | Sommeil (tables avec H) | Infiltrations/partie | Tuiles tot. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **0. Equilibre polyvalent** | **58.63 %** (+0.00 pt) | 3.0 % | 2.03 % (2.50 %) | 3.68 | 10.62 |
| **1. Tout en foret (refus de batir)** | **53.36 %** (-5.27 pt) | 0.0 % | 0.00 % (0.00 %) | 7.00 | 0.00 |
| **2. Priorite Gardiens & Eveil** | **59.18 %** (+0.55 pt) | 2.3 % | 1.78 % (2.19 %) | 3.87 | 9.84 |
| **3. Priorite Reves & Sommeil** | **59.14 %** (+0.51 pt) | 2.5 % | 12.94 % (11.88 %) | 3.28 | 10.52 |
| **4. Priorite Nids & Essaim** | **57.50 %** (-1.13 pt) | 3.3 % | 0.00 % (0.00 %) | 3.57 | 10.72 |
| **5. Infiltrations intensives** | **57.59 %** (-1.04 pt) | 0.8 % | 2.03 % (2.50 %) | 6.43 | 10.30 |
| **6. Controle Pieges & Alterations** | **58.78 %** (+0.15 pt) | 3.6 % | 11.68 % (11.56 %) | 3.49 | 10.58 |
