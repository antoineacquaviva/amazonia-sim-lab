# Referentiel d'evaluation complet — Coeur V9 scelle (Certification pré-Etape 5)

- **Volume certifie** : **9,126 parties** appariees par paires chirales (`197` paires miroirs = `394` tables, 3 a 6 joueurs) en **117.8 s** (7 coeurs), **0 violation d'invariant**, **10/10 portes au vert**.

## 1. Verdict des 10 Portes du Referentiel

| Porte | Statut | Mesure observee |
| :--- | :---: | :--- |
| **1. Invariants physiques & conservation fermee** | **OK** | 0 violation sur 100 % des parties |
| **2. Zero pause avant silence & zero interruption de combat** | **OK** | avant_silence=0.00, plein_combat=0.00 |
| **3. Budget gestuel (<= 450 a blanc, <= 520 en etalon)** | **OK** | max_blanc=404.4, max_etalon=419.3 |
| **4. Budget d'arrets BGA (<= 3.0/t a blanc, <= 5.0/t en etalon)** | **OK** | max_blanc=2.41/t, max_etalon=4.15/t (dual15=4.15/t) |
| **5. Cible Normal Etalon (58 % - 68 % IC95) & oxygene T1-T3 (>= 6.5 tuiles)** | **OK** | survie=58.92 % [58.07, 59.78], tuiles_T1_3=7.73 |
| **6. Symetrie chirale 197 paires miroirs (ecart exact 0.000 pt)** | **OK** | paires_mir=16, max_abs=0.000 pt, Normal_Blanc=+0.000 pt, Normal_Etalon=+0.000 pt |
| **7. Equite d'equipe des 6 Peuples (amplitude <= 1.50 pt en Normal Etalon)** | **OK** | Normal_Etalon=1.31 pt, Dual15=1.22 pt |
| **8. Regularite locale des Gardiens (0.55-1.40/t & ratio 6J/3J dans 0.80-1.25)** | **OK** | cadence=0.657/t (dual15=0.807/t), ratio_6J_3J=0.91 |
| **9. Echelle de maitrise monotone & gain de coordination muette a 3J** | **OK** | 32.6 < 55.1 < 58.9 < 62.3 < 64.8 % | gain_3J=+7.12 pts |
| **10. Anti-hegemonie (Tout-en-foret <= -5, max S1..S6 IC95 bas <= +1.5) & 0 % Sommeil blanc sans H** | **OK** | Tout_en_foret=-5.23 pt (IC95_bas=-6.26), max_IC95_bas_S1..S6=+0.88 pt, Sommeil_blanc_sans_H=0.00 % |

## 2. Les 4 niveaux de difficulte & Double Horizon (30 tuiles etalons + 15 doubles declencheurs)

| Bras | Jeu edite (20% pires) | Horizon T7 complet (usure evitee) | 3J -> 6J | Eveil / Sommeil | Gestes (E1..E5) | BGA/t | Symetrie 197p | Gardiens (6J/3J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decouverte (Face 1, pos. 1-2) - 30 tuiles etalons** | **62.55 %** (52.2 %) | 62.25 % (+5.1 pt) | 61.7 -> 62.8 % | 1.5 / 4.57 % | 413.2 (73/63/39/210/28) | **3.01** | +0.00 pt | 0.626 (0.85) |
| **Normal (Face 1, pos. 2-3) - 30 tuiles etalons** | **58.92 %** (47.8 %) | 58.54 % (+5.5 pt) | 58.3 -> 59.7 % | 1.8 / 5.33 % | 417.2 (73/63/40/212/28) | **3.42** | +0.00 pt | 0.657 (0.91) |
| **Tendu (Face 2, pos. 1-2) - 30 tuiles etalons** | **59.76 %** (46.5 %) | 59.25 % (+5.8 pt) | 56.7 -> 60.0 % | 3.6 / 5.08 % | 413.6 (73/64/38/211/28) | **2.90** | +0.00 pt | 0.610 (0.92) |
| **Expert (Face 2, pos. 2-3) - 30 tuiles etalons** | **54.37 %** (40.4 %) | 53.81 % (+7.1 pt) | 50.7 -> 55.5 % | 2.3 / 5.84 % | 417.9 (73/63/40/214/28) | **3.23** | +0.00 pt | 0.633 (0.95) |
| **Normal Etalon - 15 Gardiens a double declencheur (6 cases)** | **59.31 %** (48.1 %) | 59.08 % (+7.0 pt) | 58.3 -> 60.3 % | 1.5 / 1.78 % | 419.3 (73/63/42/213/28) | **4.15** | +0.00 pt | 0.807 (0.86) |

## 3. Les 4 niveaux de difficulte — Coeur a blanc (Double Horizon)

| Bras | Jeu edite (20% pires) | Horizon T7 complet | 3J -> 6J | Eveil / Sommeil (sans H) | Gestes | BGA/t | Symetrie 197p | Pertes T5-T7 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decouverte (Face 1, pos. 1-2) - Coeur a blanc** | **60.29 %** (49.7 %) | 60.26 % | 57.6 -> 60.2 % | 0.8 / 0.00 % (0.00 %) | 397.4 | **2.39** | +0.00 pt | 32.9 % |
| **Normal (Face 1, pos. 2-3) - Coeur a blanc** | **54.53 %** (43.9 %) | 54.27 % | 52.9 -> 55.0 % | 2.0 / 0.00 % (0.00 %) | 400.6 | **2.40** | +0.00 pt | 33.8 % |
| **Tendu (Face 2, pos. 1-2) - Coeur a blanc** | **54.07 %** (40.2 %) | 53.96 % | 48.1 -> 55.2 % | 1.3 / 0.00 % (0.00 %) | 403.1 | **2.36** | +0.00 pt | 34.0 % |
| **Expert (Face 2, pos. 2-3) - Coeur a blanc** | **46.13 %** (32.4 %) | 46.13 % | 40.7 -> 47.0 % | 0.0 / 0.00 % (0.00 %) | 404.4 | **2.41** | +0.00 pt | 30.1 % |

## 4. Echelle de maitrise (6 echelons en Normal Etalon)

| Echelon | Survie 394 | 20% pires parties | 3J -> 6J | Eveil / Sommeil | Tuiles tot. | Arrets BGA/t |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Coups legaux au hasard** | **32.92 %** | 20.7 % | 32.6 -> 33.9 % | 0.0 / 0.00 % | 2.73 | **1.98** |
| **2. Debutants reactifs sans construction** | **32.59 %** | 21.7 % | 31.6 -> 33.4 % | 0.0 / 0.00 % | 0.00 | **0.85** |
| **3. Joueurs occasionnels** | **55.06 %** | 43.2 % | 51.9 -> 56.7 % | 1.3 / 1.27 % | 11.06 | **3.34** |
| **4. Bonne equipe attentive muette** | **58.92 %** | 47.8 % | 58.3 -> 59.7 % | 1.8 / 5.33 % | 11.01 | **3.42** |
| **5. Excellente equipe muette (anticipation 1 tour)** | **62.29 %** | 51.9 % | 60.1 -> 63.1 % | 2.0 / 1.78 % | 10.88 | **3.51** |
| **6. Excellente equipe paravents ouverts** | **64.83 %** | 54.2 % | 61.4 -> 66.3 % | 0.3 / 3.05 % | 10.69 | **3.42** |

## 5. Les 5 regimes de coordination sous paravent (Normal Etalon)

| Regime | Survie 394 | 3 joueurs | 6 joueurs | Tuiles tot. |
| :--- | :---: | :---: | :---: | :---: |
| **1. Hasard legal** | **32.92 %** | 32.58 % | 33.94 % | 2.73 |
| **2. Bulle aveugle (plateau commun seul)** | **54.51 %** | 51.21 % | 55.54 % | 10.77 |
| **3. Paravent prive en pose simultanee pure** | **57.51 %** | 55.83 % | 58.17 % | 10.86 |
| **4. Bonne equipe attentive muette** | **58.92 %** | 58.33 % | 59.70 % | 11.01 |
| **5. Bonne equipe paravents ouverts** | **65.24 %** | 62.58 % | 66.34 % | 10.84 |

## 6. Audit de pluralite et d'anti-hegemonie (7 orientations en Normal Etalon)

| Orientation | Survie 394 (ecart Equilibre) | Eveil | Sommeil (tables avec H) | Infiltrations/partie | Tuiles tot. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **0. Equilibre polyvalent** | **58.92 %** (+0.00 pt) | 1.8 % | 5.33 % (6.25 %) | 4.19 | 11.01 |
| **1. Tout en foret (refus de batir)** | **53.69 %** (-5.23 pt) | 0.0 % | 0.00 % (0.00 %) | 7.26 | 0.00 |
| **2. Priorite Gardiens & Eveil** | **60.54 %** (+1.62 pt) | 4.6 % | 0.76 % (0.94 %) | 3.99 | 10.10 |
| **3. Priorite Reves & Sommeil** | **58.89 %** (-0.03 pt) | 1.8 % | 9.90 % (9.06 %) | 3.93 | 11.04 |
| **4. Priorite Nids & Essaim** | **59.04 %** (+0.12 pt) | 1.5 % | 2.54 % (3.12 %) | 4.21 | 11.05 |
| **5. Infiltrations intensives** | **58.14 %** (-0.78 pt) | 0.8 % | 5.58 % (6.56 %) | 5.97 | 10.83 |
| **6. Controle Pieges & Alterations** | **58.88 %** (-0.04 pt) | 1.0 % | 9.64 % (9.38 %) | 4.12 | 10.89 |
