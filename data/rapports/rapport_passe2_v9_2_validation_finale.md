# Rapport Etape 3 / Passe 2 - Validation finale du Coeur V9 allegue

- **Configuration scellee (Niveau 1)** : Palier 3 + **3 tactiques au contact** (*Au loin*, *Devant*, *Sur place*, pivots col. 2 & 5) + **rayon 5 cases `1-2-2-3-3`** + **depart Standard `(1, 2)`** (et sonde **Mode Difficile `(2, 3)`**).
- **Volume execute** : **43,480 parties** appariees (graine `20261213`) sur les **394 configurations orientees** (3 a 6 joueurs) en **494.7 s** sur 7 workers PyPy, **0 violation d'invariant**.

---

## 1. Echelle de maitrise des equipes (Mode Standard 1-2 & Mode Difficile 2-3)

| Banc & Niveau d'equipe | Survie 394 (Equi) | 3J | 4J | 5J | 6J | Tuiles T1-3 / Tot | Eveil / Sommeil | Gestes | Pauses BGA/t |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Blanc (1,2) - B0 Hasard legal** | **36.53 %** (36.05 %) | 34.1 % | 35.5 % | 36.9 % | 37.7 % | 1.23 / 2.88 | 0.0 % / 0.0 % | 374.9 | 3.67 |
| **Blanc (1,2) - B1 Debutants myopes** | **27.80 %** (27.39 %) | 26.0 % | 26.7 % | 28.7 % | 28.2 % | 0.00 / 0.00 | 0.0 % / 0.0 % | 405.5 | 4.04 |
| **Blanc (1,2) - B2 Bonne equipe muette** | **55.72 %** (55.05 %) | 52.1 % | 54.9 % | 56.2 % | 57.0 % | 7.40 / 9.88 | 6.4 % / 0.0 % | 411.2 | 3.54 |
| **Blanc (1,2) - B3 Excellente equipe muette** | **59.94 %** (58.88 %) | 54.9 % | 57.0 % | 60.5 % | 63.1 % | 8.34 / 10.12 | 2.2 % / 0.2 % | 412.6 | 3.50 |
| **Blanc (1,2) - B4 Plafond ouvert (anticipation)** | **71.45 %** (70.32 %) | 65.6 % | 69.9 % | 72.7 % | 73.1 % | 8.08 / 9.79 | 1.9 % / 0.0 % | 407.5 | 2.91 |
| **Etalon (1,2) - B0 Hasard legal** | **37.27 %** (36.81 %) | 35.1 % | 36.0 % | 37.8 % | 38.3 % | 1.24 / 2.86 | 0.1 % / 0.0 % | 376.5 | 3.72 |
| **Etalon (1,2) - B1 Debutants myopes** | **27.80 %** (27.39 %) | 26.0 % | 26.7 % | 28.7 % | 28.2 % | 0.00 / 0.00 | 0.0 % / 0.0 % | 405.5 | 4.04 |
| **Etalon (1,2) - B2 Bonne equipe muette** | **59.34 %** (58.72 %) | 56.1 % | 58.2 % | 59.6 % | 60.9 % | 8.15 / 10.49 | 6.4 % / 3.4 % | 424.5 | 4.20 |
| **Etalon (1,2) - B3 Excellente equipe muette** | **63.53 %** (62.86 %) | 59.5 % | 63.4 % | 63.4 % | 65.2 % | 8.44 / 10.56 | 2.3 % / 8.2 % | 422.9 | 4.21 |
| **Etalon (1,2) - B4 Plafond ouvert (anticipation)** | **75.09 %** (74.41 %) | 71.2 % | 74.9 % | 75.5 % | 76.1 % | 8.15 / 10.13 | 1.3 % / 4.9 % | 422.0 | 3.91 |
| **Difficile (2,3) Blanc - B2 Bonne equipe** | **49.48 %** (48.60 %) | 45.2 % | 47.5 % | 50.6 % | 51.1 % | 7.09 / 9.74 | 3.9 % / 0.0 % | 412.8 | 3.50 |
| **Difficile (2,3) Blanc - B3 Excellente equipe** | **54.74 %** (53.35 %) | 47.8 % | 51.8 % | 55.7 % | 58.1 % | 8.19 / 10.14 | 3.1 % / 0.0 % | 413.0 | 3.50 |
| **Difficile (2,3) Etalon - B2 Bonne equipe** | **54.92 %** (53.90 %) | 49.1 % | 54.7 % | 55.8 % | 56.0 % | 8.07 / 10.51 | 5.5 % / 4.9 % | 427.3 | 4.49 |
| **Difficile (2,3) Etalon - B3 Excellente equipe** | **59.21 %** (57.99 %) | 52.6 % | 58.1 % | 60.2 % | 61.0 % | 8.36 / 10.64 | 1.9 % / 7.5 % | 426.6 | 4.56 |

---

## 2. Etude de coordination silencieuse sous paravents en 5 regimes (depart 1, 2)

| Banc & Regime d'information | Survie 394 (Equi) | 3J | 4J | 5J | 6J | Gain vs precedent (394 / 3J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Coeur a blanc — C0 - Hasard legal** | **36.53 %** (36.05 %) | 34.1 % | 35.5 % | 36.9 % | 37.7 % | - |
| **Coeur a blanc — C1 - Bulle aveugle (sans son paravent)** | **51.92 %** (50.64 %) | 45.2 % | 50.0 % | 52.9 % | 54.5 % | +15.39 pt (+11.10 pt a 3J) |
| **Coeur a blanc — C2 - Paravent prive en pose simultanee pure** | **54.86 %** (53.82 %) | 49.3 % | 53.4 % | 55.3 % | 57.3 % | +2.94 pt (+4.01 pt a 3J) |
| **Coeur a blanc — C3 - Equipe attentive muette (jeu reel)** | **55.72 %** (55.05 %) | 52.1 % | 54.9 % | 56.2 % | 57.0 % | +0.86 pt (+2.89 pt a 3J) |
| **Coeur a blanc — C4 - Paravents ouverts (sans silence)** | **63.08 %** (62.42 %) | 59.5 % | 62.3 % | 63.5 % | 64.4 % | +7.36 pt (+7.39 pt a 3J) |
| **30 tuiles etalons — C0 - Hasard legal** | **37.27 %** (36.81 %) | 35.1 % | 36.0 % | 37.8 % | 38.3 % | - |
| **30 tuiles etalons — C1 - Bulle aveugle (sans son paravent)** | **55.80 %** (54.70 %) | 49.8 % | 54.8 % | 56.3 % | 58.0 % | +18.53 pt (+14.64 pt a 3J) |
| **30 tuiles etalons — C2 - Paravent prive en pose simultanee pure** | **58.91 %** (58.07 %) | 54.1 % | 58.4 % | 59.1 % | 60.8 % | +3.11 pt (+4.35 pt a 3J) |
| **30 tuiles etalons — C3 - Equipe attentive muette (jeu reel)** | **59.34 %** (58.72 %) | 56.1 % | 58.2 % | 59.6 % | 60.9 % | +0.43 pt (+2.03 pt a 3J) |
| **30 tuiles etalons — C4 - Paravents ouverts (sans silence)** | **67.86 %** (67.19 %) | 64.3 % | 67.2 % | 68.6 % | 68.6 % | +8.52 pt (+8.20 pt a 3J) |

---

## 3. Audit de pluralite et d'anti-hegemonie sur les 7 voies strategiques (depart 1, 2)

| Banc & Doctrine d'equipe | Survie 394 (ecart S0) | 3J -> 6J | Tuiles tot. | Eveil / Sommeil | Sabotages | Pieges / Etouff. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Blanc — S0 - Equilibre polyvalent (ref.)** | **55.72 %** (+0.00) | 52.1 % -> 57.0 % | 9.88 | 6.4 % / 0.0 % | 1.26 | 1.27 / 6.07 |
| **Blanc — S1 - Tout en foret (0 construction)** | **51.53 %** (-4.19) | 49.4 % -> 52.8 % | 0.00 | 0.0 % / 0.0 % | 4.45 | 1.50 / 0.00 |
| **Blanc — S2 - Priorite Gardiens & Eveil** | **59.08 %** (+3.36) | 55.9 % -> 60.9 % | 9.10 | 7.7 % / 0.0 % | 1.64 | 1.45 / 5.11 |
| **Blanc — S3 - Priorite Reves & Sommeil** | **55.34 %** (-0.38) | 52.8 % -> 57.0 % | 9.59 | 2.7 % / 0.1 % | 1.21 | 1.27 / 6.35 |
| **Blanc — S4 - Priorite Nids & Essaim** | **57.36 %** (+1.64) | 52.7 % -> 59.7 % | 10.00 | 5.1 % / 0.0 % | 1.57 | 1.30 / 5.93 |
| **Blanc — S5 - Guerilla Sabotage intensif** | **55.71 %** (-0.01) | 53.4 % -> 57.1 % | 9.63 | 2.2 % / 0.0 % | 2.97 | 1.08 / 5.69 |
| **Blanc — S6 - Controle Pieges & Alterations** | **54.77 %** (-0.95) | 51.8 % -> 55.8 % | 9.94 | 2.6 % / 0.0 % | 1.10 | 1.26 / 6.45 |
| **Etalon — S0 - Equilibre polyvalent (ref.)** | **59.34 %** (+0.00) | 56.1 % -> 60.9 % | 10.49 | 6.4 % / 3.4 % | 1.29 | 1.40 / 5.04 |
| **Etalon — S1 - Tout en foret (0 construction)** | **51.53 %** (-7.81) | 49.4 % -> 52.8 % | 0.00 | 0.0 % / 0.0 % | 4.45 | 1.50 / 0.00 |
| **Etalon — S2 - Priorite Gardiens & Eveil** | **63.76 %** (+4.42) | 61.2 % -> 65.7 % | 9.85 | 7.9 % / 1.6 % | 1.49 | 1.60 / 4.71 |
| **Etalon — S3 - Priorite Reves & Sommeil** | **60.02 %** (+0.68) | 58.6 % -> 61.2 % | 10.40 | 3.5 % / 22.0 % | 0.97 | 1.28 / 5.94 |
| **Etalon — S4 - Priorite Nids & Essaim** | **59.89 %** (+0.55) | 56.3 % -> 61.6 % | 10.55 | 5.2 % / 1.5 % | 1.55 | 1.43 / 4.89 |
| **Etalon — S5 - Guerilla Sabotage intensif** | **59.11 %** (-0.23) | 56.5 % -> 60.7 % | 10.24 | 2.0 % / 4.7 % | 3.15 | 1.19 / 4.53 |
| **Etalon — S6 - Controle Pieges & Alterations** | **58.97 %** (-0.37) | 55.8 % -> 59.9 % | 10.62 | 2.2 % / 13.4 % | 0.92 | 1.30 / 5.68 |

---

## 4. Controle final des invariants d'equite, de symetrie et de sobriete

| Bras de reference | Symetrie Hor.-Antihor. | Amplitude 6 Peuples | Gardiens (act./t, 6J/3J) | Sommeil sans H / avec H | 2 des Oiseaux distincts | Au loin bride DR | Pauses pre-silence |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ECH_BLANC_12_B2_BONNE_MUET` | +0.34 pt | **0.90 pt** | 0.54 (ratio 0.81) | 0.00 % / 0.00 % | **65.4 %** | 4.6 % | **0.00** |
| `ECH_ETALON_12_B2_BONNE_MUET` | -0.12 pt | **0.56 pt** | 0.52 (ratio 0.84) | 0.00 % / 4.38 % | **65.4 %** | 2.2 % | **0.00** |
| `ECH_BLANC_12_B3_EXCELLENTE_MUET` | +0.80 pt | **1.54 pt** | 0.54 (ratio 0.84) | 0.00 % / 0.29 % | **65.4 %** | 4.7 % | **0.00** |
| `ECH_ETALON_12_B3_EXCELLENTE_MUET` | -0.34 pt | **0.58 pt** | 0.56 (ratio 0.89) | 0.00 % / 9.85 % | **65.6 %** | 2.1 % | **0.00** |
| `DIFF_BLANC_23_B2_BONNE_MUET` | +0.35 pt | **1.20 pt** | 0.54 (ratio 0.86) | 0.00 % / 0.00 % | **65.4 %** | 13.2 % | **0.00** |
| `DIFF_ETALON_23_B2_BONNE_MUET` | +0.22 pt | **0.85 pt** | 0.51 (ratio 0.82) | 0.00 % / 6.16 % | **65.4 %** | 8.3 % | **0.00** |
