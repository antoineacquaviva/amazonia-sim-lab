# Rapport Marche 3bis — Double épreuve des 6 routines automatiques (`A1..A6`)

Étalon unique prioritaire : Mode unique v1.0 (Départ 2-2 à 1 Insecte, 197 tables / 579 départs Présage).
Exécution PyPy 3.11 (`EXPLORATION_M2_M3`, `holdout_violations = 0`, `dnr = 0`, `M0.1 = {'contrat': 0, 'comptables': 0, 'details': 0}`).
Volume total des 14 tirs : **23016** parties (Volet A + Volet B : `9 312` parties homogènes `A1..A6` et `5 760` parties mixtes passager clandestin).

## 1. Cadran 2D « Degré de sophistication × Valeur apportée »

Les colonnes `3J`, `4J`, `5J` et `6J` restent séparées et aucune note composite n'est calculée.

| Profil | Niveau | Principe | 3J | 4J | 5J | 6J | Amp. | Global | Écart vs B1 | Écart vs B6 x1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0_UNIFORME` | Repère | Aléatoire légal uniforme | 33.8 % | 32.6 % | 31.7 % | 30.8 % | 3.0 % | 31.8 % | -21.8 pts | -37.5 pts |
| `B1_DEBUTANT` | Repère | Débutant myope | 55.3 % | 53.5 % | 54.0 % | 52.7 % | 2.6 % | 53.6 % | +0.0 pts | -15.8 pts |
| `B3_ATTENTIF` | Repère | Attentif heuristique | 63.0 % | 62.3 % | 61.3 % | 60.8 % | 2.2 % | 61.5 % | +7.9 pts | -7.9 pts |
| `B4_EXPERT` | Repère | Expert recherche | 62.8 % | 62.6 % | 62.7 % | 64.2 % | 1.6 % | 63.1 % | +9.5 pts | -6.3 pts |
| `B6_ROLLOUT` | Repère | Déroulement x1 | 68.1 % | 68.7 % | 69.7 % | 70.0 % | 1.9 % | 69.4 % | +15.8 pts | +0.0 pts |
| `B6_ROLLOUT_X2` | Repère | Déroulement x2 | 71.9 % | 71.5 % | 74.1 % | 73.1 % | 2.6 % | 73.0 % | +19.3 pts | +3.6 pts |
| `B6_ROLLOUT_X4` | Repère | Déroulement x4 | 77.2 % | 78.3 % | 78.6 % | 78.9 % | 1.7 % | 78.5 % | +24.8 pts | +9.1 pts |
| `A1_GARDIEN_COEUR` | Palier 1 | Réflexe aveugle défensif | 33.0 % | 31.4 % | 30.0 % | 31.1 % | 3.1 % | 31.0 % | -22.7 pts | -38.4 pts |
| `A2_BLOQUEUR_CONTACT` | Palier 1 | Réflexe aveugle au contact | 37.9 % | 36.7 % | 36.4 % | 35.6 % | 2.3 % | 36.4 % | -17.3 pts | -33.0 pts |
| `A3_SENTINELLE_SECRET` | Palier 2 | Un seul signal : tirage secret | 57.4 % | 55.5 % | 55.0 % | 57.5 % | 2.6 % | 56.1 % | +2.5 pts | -13.3 pts |
| `A4_BATISSEUR_MECANIQUE` | Palier 2 | Un seul signal : bâtir / enraciner | 43.7 % | 42.3 % | 40.5 % | 39.9 % | 3.8 % | 41.1 % | -12.6 pts | -28.3 pts |
| `A5_OBSEDE_REVES` | Palier 2 | Un seul signal : tout sur les Rêves | 40.7 % | 41.5 % | 42.5 % | 45.3 % | 4.6 % | 42.9 % | -10.7 pts | -26.5 pts |
| `A6_COIN_DE_NAPPE` | Palier 3 | Micro-recette collective + 2 faces V2 | 54.2 % | 54.4 % | 54.1 % | 54.5 % | 0.4 % | 54.3 % | +0.6 pts | -15.1 pts |

## 2. Épreuve 1 — Recette collective (tables homogènes `A1..A6`)

### 2.1. Répartition des fins de partie et extrêmes par taille (`3J / 4J / 5J / 6J`)

| Routine | Parties | T1-T3 | T4 | T5-T6 | T7 | <15 % | >95 % | Tables >75 % (sur 197) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A1_GARDIEN_COEUR` | 1552 | 2 | 15 | 145 | 1390 | 7 | 0 | 0 |
| `A2_BLOQUEUR_CONTACT` | 1552 | 0 | 0 | 120 | 1432 | 0 | 0 | 0 |
| `A3_SENTINELLE_SECRET` | 1552 | 84 | 325 | 513 | 630 | 0 | 10 | 9 |
| `A4_BATISSEUR_MECANIQUE` | 1552 | 0 | 4 | 84 | 1464 | 0 | 0 | 0 |
| `A5_OBSEDE_REVES` | 1552 | 1 | 20 | 180 | 1351 | 2 | 0 | 0 |
| `A6_COIN_DE_NAPPE` | 1552 | 7 | 43 | 192 | 1310 | 0 | 3 | 1 |

### 2.2. Pires et meilleures tables naturelles (parmi les 197 cercles)

- **`A1_GARDIEN_COEUR`** — Pires : C125 (5J M-E-H-O-I : 16.4 %) ; C85 (5J M-O-R-I-H : 18.2 %) ; C14 (3J R-H-E : 19.7 %) | Meilleures : C15 (3J R-H-I : 57.6 %) ; C37 (4J M-R-I-E : 48.9 %) ; C6 (3J M-O-E : 48.5 %)
- **`A2_BLOQUEUR_CONTACT`** — Pires : C18 (3J O-H-I : 16.7 %) ; C64 (4J O-H-I-E : 22.7 %) ; C137 (5J R-E-H-O-I : 22.7 %) | Meilleures : C16 (3J R-E-I : 57.6 %) ; C2 (3J M-R-H : 56.1 %) ; C56 (4J R-H-O-I : 54.5 %)
- **`A3_SENTINELLE_SECRET`** — Pires : C69 (5J M-R-H-E-O : 33.6 %) ; C95 (5J M-R-I-E-O : 35.5 %) ; C137 (5J R-E-H-O-I : 35.5 %) | Meilleures : C183 (6J M-H-R-I-O-E : 84.1 %) ; C75 (5J M-O-E-R-H : 82.7 %) ; C11 (3J R-O-H : 81.8 %)
- **`A4_BATISSEUR_MECANIQUE`** — Pires : C71 (5J M-R-E-H-O : 24.5 %) ; C13 (3J R-O-I : 25.8 %) ; C80 (5J M-R-H-O-I : 26.4 %) | Meilleures : C65 (4J O-E-H-I : 62.5 %) ; C118 (5J M-O-I-H-E : 61.8 %) ; C159 (6J M-R-I-H-E-O : 60.6 %)
- **`A5_OBSEDE_REVES`** — Pires : C4 (3J M-R-I : 19.7 %) ; C92 (5J M-R-E-O-I : 20.9 %) ; C7 (3J M-O-I : 21.2 %) | Meilleures : C67 (5J M-R-O-E-H : 71.8 %) ; C14 (3J R-H-E : 68.2 %) ; C32 (4J M-H-R-E : 65.9 %)
- **`A6_COIN_DE_NAPPE`** — Pires : C9 (3J M-H-I : 30.3 %) ; C19 (3J O-E-I : 33.3 %) ; C115 (5J M-O-H-I-E : 35.5 %) | Meilleures : C11 (3J R-O-H : 75.8 %) ; C164 (6J M-O-R-E-H-I : 75.0 %) ; C56 (4J R-H-O-I : 73.9 %)

### 2.3. Comportement face aux 9 Présages (part d'arrêts anticipés `T1–T6`)

| Routine | #01 | #03 | #05 | #13 | #14 | #15 | #19 | #20 | #29 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A1_GARDIEN_COEUR` | 1.8 % | 31.8 % | 37.3 % | 9.4 % | 15.3 % | 0.0 % | 0.0 % | 0.0 % | 0.0 % |
| `A2_BLOQUEUR_CONTACT` | 14.6 % | 17.6 % | 12.0 % | 8.8 % | 14.7 % | 2.3 % | 0.0 % | 0.0 % | 0.0 % |
| `A3_SENTINELLE_SECRET` | 78.9 % | 92.9 % | 92.8 % | 89.5 % | 93.2 % | 89.2 % | 0.0 % | 0.0 % | 0.0 % |
| `A4_BATISSEUR_MECANIQUE` | 0.0 % | 0.0 % | 0.0 % | 0.0 % | 0.0 % | 0.0 % | 10.9 % | 17.9 % | 22.8 % |
| `A5_OBSEDE_REVES` | 0.0 % | 0.0 % | 0.0 % | 0.0 % | 0.0 % | 0.0 % | 14.5 % | 43.4 % | 59.6 % |
| `A6_COIN_DE_NAPPE` | 6.4 % | 28.8 % | 26.5 % | 20.5 % | 25.4 % | 33.0 % | 0.0 % | 0.0 % | 0.0 % |

## 3. Épreuve 2 — Passager clandestin (`1` automate + `N-1` `B6_ROLLOUT`)

Écart apparié par graine contre la table pure `N × B6_ROLLOUT` sur les `197` cercles naturels (`960` parties par routine, `160` paires par Peuple).

### 3.1. Perte collective d'Arbres par taille (`3J / 4J / 5J / 6J`) et survie des secteurs

| Routine | Global (Arbres) | Global (pts) | 3J | 4J | 5J | 6J | Secteur automate | Secteurs partenaires | Écart auto − part. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A1_GARDIEN_COEUR` | -3.95 | -7.4 pts | -4.13 | -4.18 | -4.07 | -3.69 | 6.78 | 5.97 | +0.81 |
| `A2_BLOQUEUR_CONTACT` | -3.79 | -7.1 pts | -4.00 | -3.62 | -3.68 | -3.95 | 6.69 | 6.01 | +0.68 |
| `A3_SENTINELLE_SECRET` | -2.67 | -4.9 pts | -2.35 | -2.49 | -2.76 | -2.71 | 7.36 | 6.20 | +1.16 |
| `A4_BATISSEUR_MECANIQUE` | -3.27 | -6.1 pts | -2.80 | -3.44 | -3.39 | -3.14 | 5.67 | 6.30 | -0.63 |
| `A5_OBSEDE_REVES` | -2.81 | -5.4 pts | -2.95 | -3.39 | -2.93 | -2.39 | 5.70 | 6.41 | -0.71 |
| `A6_COIN_DE_NAPPE` | -1.99 | -3.7 pts | -1.30 | -2.54 | -1.92 | -1.90 | 7.02 | 6.40 | +0.62 |

### 3.2. Perte collective d'Arbres par Peuple occupé par l'automate (`160` paires par cellule)

| Routine | M | R | O | H | E | I | Amplitude M..I |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `A1_GARDIEN_COEUR` | -3.24 | -4.83 | -3.46 | -4.04 | -3.50 | -4.62 | 1.59 |
| `A2_BLOQUEUR_CONTACT` | -4.44 | -2.46 | -3.07 | -4.84 | -3.39 | -4.53 | 2.38 |
| `A3_SENTINELLE_SECRET` | -2.98 | -3.37 | -1.56 | -3.21 | -2.38 | -2.49 | 1.81 |
| `A4_BATISSEUR_MECANIQUE` | -3.46 | -4.02 | -3.62 | -2.29 | -1.85 | -4.37 | 2.52 |
| `A5_OBSEDE_REVES` | -3.58 | -3.71 | -1.91 | -0.76 | -2.89 | -4.04 | 3.29 |
| `A6_COIN_DE_NAPPE` | -1.34 | -1.09 | -2.04 | -2.93 | -2.08 | -2.45 | 1.84 |

## 4. Contrôle factuel des 3 signaux d'alerte (`C.7`)

### Alerte 1 — Plafond trop bas
- Routine la plus élevée : `A3_SENTINELLE_SECRET` à 56.1 % (contre `B6_ROLLOUT` à 69.4 %, écart +13.3 pts ; et `B6_ROLLOUT_X4` à 78.5 %, écart +22.4 pts).

### Alerte 2 — Faille locale (> 75 %) ou déclenchement massif d'un Présage (> 50 % T1–T6)
- `A1_GARDIEN_COEUR` : 0 table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : aucun.
- `A2_BLOQUEUR_CONTACT` : 0 table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : aucun.
- `A3_SENTINELLE_SECRET` : 9 table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : #01, #03, #05, #13, #14, #15.
- `A4_BATISSEUR_MECANIQUE` : 0 table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : aucun.
- `A5_OBSEDE_REVES` : 0 table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : #29.
- `A6_COIN_DE_NAPPE` : 1 table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : aucun.

### Alerte 3 — Siège ou Peuple en roue libre
- `A1_GARDIEN_COEUR` : perte la plus marquée sur REPTILES (-4.83 Arbres), la moins marquée sur MAMMIFERES (-3.24 Arbres), amplitude 1.59 Arbres.
- `A2_BLOQUEUR_CONTACT` : perte la plus marquée sur HUMAINS (-4.84 Arbres), la moins marquée sur REPTILES (-2.46 Arbres), amplitude 2.38 Arbres.
- `A3_SENTINELLE_SECRET` : perte la plus marquée sur REPTILES (-3.37 Arbres), la moins marquée sur OISEAUX (-1.56 Arbres), amplitude 1.81 Arbres.
- `A4_BATISSEUR_MECANIQUE` : perte la plus marquée sur INSECTES (-4.37 Arbres), la moins marquée sur ENTITES (-1.85 Arbres), amplitude 2.52 Arbres.
- `A5_OBSEDE_REVES` : perte la plus marquée sur INSECTES (-4.04 Arbres), la moins marquée sur HUMAINS (-0.76 Arbres), amplitude 3.29 Arbres.
- `A6_COIN_DE_NAPPE` : perte la plus marquée sur HUMAINS (-2.93 Arbres), la moins marquée sur REPTILES (-1.09 Arbres), amplitude 1.84 Arbres.

## 5. Annexe Volet A — Détail `3J / 4J / 5J / 6J` des 9 Présages scellés (`B3`, `B4`, `B6`)

Part d'arrêts anticipés `T1–T6` (et effectif `k/n`) sur les `5 432` parties compétentes du Volet A :

| Présage | 3J (T1–T6) | 4J (T1–T6) | 5J (T1–T6) | 6J (T1–T6) | Atteint T7 (3J/4J/5J/6J) |
| --- | --- | --- | --- | --- | --- |
| `#01` | 20.4 % (11/54) | 19.1 % (22/115) | 12.9 % (28/217) | 8.6 % (19/220) | 7/43 / 8/93 / 21/189 / 11/201 |
| `#03` | 21.6 % (11/51) | 21.1 % (23/109) | 9.8 % (22/224) | 16.8 % (36/214) | 7/40 / 3/86 / 14/202 / 11/178 |
| `#05` | 31.0 % (13/42) | 19.7 % (24/122) | 17.7 % (40/226) | 12.2 % (23/188) | 4/29 / 6/98 / 13/186 / 11/165 |
| `#13` | 25.0 % (8/32) | 8.7 % (11/126) | 12.8 % (28/219) | 18.7 % (40/214) | 2/24 / 8/115 / 15/191 / 18/174 |
| `#14` | 33.3 % (10/30) | 27.4 % (34/124) | 13.3 % (30/225) | 16.9 % (41/242) | 3/20 / 14/90 / 19/195 / 18/201 |
| `#15` | 11.9 % (5/42) | 13.3 % (14/105) | 12.9 % (32/249) | 17.9 % (40/223) | 1/37 / 5/91 / 12/217 / 13/183 |
| `#19` | 27.5 % (11/40) | 21.0 % (21/100) | 24.4 % (54/221) | 26.0 % (56/215) | 3/29 / 8/79 / 19/167 / 16/159 |
| `#20` | 16.0 % (8/50) | 16.7 % (18/108) | 24.1 % (57/237) | 26.8 % (56/209) | 0/42 / 6/90 / 7/180 / 18/153 |
| `#29` | 9.8 % (5/51) | 21.3 % (30/141) | 29.8 % (59/198) | 30.9 % (64/207) | 1/46 / 14/111 / 13/139 / 13/143 |
