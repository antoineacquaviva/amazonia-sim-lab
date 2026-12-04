# Rapport d'analyse — `campagne_2_tuiles_v7_4__01_solo_loo_30_tuiles`

- **Campagne** : `campagne_2_tuiles_v7_4__01_solo_loo_30_tuiles` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T07:26:16Z` | **Mode** : `4` | **Parties simulées** : `93 148`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_campagne_2_tuiles_v7_4__01_solo_loo_30_tuiles.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.8 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (28.1 pts : N4-HEIM=64.5% vs N3-ERO=92.6%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.98 > 1.8).
- **🟢 INFO** (`TUILE_DISCRETE_G2`) : Tuile G2 quasi neutre en solo (-0.15 pts) et en écosystème (-0.25 pts).
- **🟠 VIGILANCE** (`ANTISYNERGIE_G5`) : Anti-synergie sur G5 : levier synergique L_syn = -4.6 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_G10`) : Anti-synergie sur G10 : levier synergique L_syn = -5.1 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_M2`) : Anti-synergie sur M2 : levier synergique L_syn = -4.0 pts.
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=209317).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 92.6 % (n=87366).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 97.4 % (n=38695).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=8238).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=12719).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=35539).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=55034).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=13914).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=86510).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 100.0 % (n=8397).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.9 % (n=38834).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 100.0 % (n=59980).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 76.1 % |
| Queue basse CVaR20 | 62.2 % |
| Fin Tour 8 | 67.7 % |
| Fin Sommeil (Rêves rang 1) | 4.1 % |
| Fin Éveil (Gardiens A+1) | 28.2 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.55 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 76.1 % | 76.2 % | +0.14 pts (`IC95 [+0.10, +0.17] pts`) |
| Queue basse CVaR20 | 62.2 % | 62.1 % | -0.05 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.55 tours | 8.00 tours | +0.45 tours |
| Gestes physiques / partie | 653.5 | 688.3 | +34.8 |

- **Sous-ensemble à fin anticipée poursuivie** : `30099` parties (`32.3 %` du total) — survie à la clôture `79.6 %` → survie au Tour 8 `80.1 %` (usure post-victoire `+0.42 pts`).

| Variante | Parties | Survie Jeu édité | CVaR20 Édité | Survie Tour 8 | CVaR20 T8 | Écart `T8 - Édité` |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_ACTIVE` | 4334 | 79.7 % | 66.8 % | 80.1 % | 67.0 % | +0.43 pts |
| `ALL_NEUTRE` | 4334 | 70.5 % | 56.7 % | 70.1 % | 56.6 % | -0.37 pts |
| `LOO:G1` | 1408 | 79.8 % | 67.0 % | 80.2 % | 67.2 % | +0.42 pts |
| `LOO:G10` | 1408 | 79.4 % | 67.3 % | 79.8 % | 67.5 % | +0.39 pts |
| `LOO:G11` | 1408 | 80.0 % | 67.7 % | 80.4 % | 68.1 % | +0.44 pts |
| `LOO:G12` | 1408 | 79.8 % | 67.0 % | 80.3 % | 67.4 % | +0.51 pts |
| `LOO:G13` | 1408 | 78.9 % | 65.6 % | 79.4 % | 65.9 % | +0.51 pts |
| `LOO:G14` | 1408 | 79.8 % | 67.8 % | 80.2 % | 68.0 % | +0.39 pts |
| `LOO:G15` | 1408 | 80.0 % | 67.7 % | 80.4 % | 68.0 % | +0.39 pts |
| `LOO:G2` | 1408 | 79.7 % | 67.1 % | 80.2 % | 67.4 % | +0.47 pts |
| `LOO:G3` | 1408 | 80.4 % | 68.5 % | 80.8 % | 68.7 % | +0.34 pts |
| `LOO:G4` | 1408 | 80.2 % | 68.0 % | 80.6 % | 68.3 % | +0.45 pts |
| `LOO:G5` | 1408 | 80.3 % | 67.7 % | 80.6 % | 67.8 % | +0.31 pts |
| `LOO:G6` | 1408 | 82.1 % | 70.6 % | 82.6 % | 71.0 % | +0.55 pts |
| `LOO:G7` | 1408 | 79.8 % | 66.6 % | 80.3 % | 67.0 % | +0.46 pts |
| `LOO:G8` | 1408 | 80.9 % | 69.6 % | 81.5 % | 70.0 % | +0.56 pts |
| `LOO:G9` | 1408 | 80.0 % | 67.2 % | 80.5 % | 67.4 % | +0.52 pts |
| `LOO:M1` | 1408 | 78.8 % | 65.7 % | 79.3 % | 66.0 % | +0.48 pts |
| `LOO:M2` | 1408 | 78.3 % | 65.3 % | 78.7 % | 65.5 % | +0.40 pts |
| `LOO:M3` | 1408 | 81.0 % | 68.9 % | 81.5 % | 69.1 % | +0.47 pts |
| `LOO:M4` | 1408 | 79.3 % | 65.4 % | 79.7 % | 65.6 % | +0.40 pts |
| `LOO:M5` | 1408 | 78.6 % | 65.1 % | 79.1 % | 65.4 % | +0.48 pts |
| `LOO:R1` | 1408 | 79.2 % | 67.5 % | 79.7 % | 68.0 % | +0.51 pts |
| `LOO:R10` | 1408 | 79.2 % | 67.1 % | 79.9 % | 67.6 % | +0.72 pts |
| `LOO:R2` | 1408 | 78.1 % | 65.8 % | 78.5 % | 66.1 % | +0.38 pts |
| `LOO:R3` | 1408 | 78.5 % | 65.5 % | 79.0 % | 65.8 % | +0.40 pts |
| `LOO:R4` | 1408 | 78.8 % | 66.5 % | 79.1 % | 66.6 % | +0.37 pts |
| `LOO:R5` | 1408 | 80.6 % | 68.6 % | 81.1 % | 68.9 % | +0.53 pts |
| `LOO:R6` | 1408 | 78.8 % | 65.4 % | 79.4 % | 65.7 % | +0.53 pts |
| `LOO:R7` | 1408 | 79.0 % | 67.2 % | 79.5 % | 67.5 % | +0.44 pts |
| `LOO:R8` | 1408 | 80.9 % | 69.3 % | 81.1 % | 69.5 % | +0.21 pts |
| `LOO:R9` | 1408 | 78.9 % | 67.3 % | 79.1 % | 67.5 % | +0.23 pts |
| `SOLO:G1` | 1408 | 70.1 % | 56.7 % | 69.9 % | 56.7 % | -0.18 pts |
| `SOLO:G10` | 1408 | 78.3 % | 65.2 % | 78.2 % | 65.1 % | -0.10 pts |
| `SOLO:G11` | 1408 | 72.5 % | 60.6 % | 72.1 % | 60.4 % | -0.37 pts |
| `SOLO:G12` | 1408 | 73.9 % | 62.5 % | 73.7 % | 62.2 % | -0.16 pts |
| `SOLO:G13` | 1408 | 70.8 % | 57.7 % | 70.8 % | 57.6 % | -0.02 pts |
| `SOLO:G14` | 1408 | 71.5 % | 59.1 % | 71.4 % | 58.9 % | -0.17 pts |
| `SOLO:G15` | 1408 | 72.0 % | 59.5 % | 71.9 % | 59.5 % | -0.18 pts |
| `SOLO:G2` | 1408 | 69.5 % | 56.2 % | 69.2 % | 56.2 % | -0.25 pts |
| `SOLO:G3` | 1408 | 71.4 % | 58.5 % | 71.2 % | 58.4 % | -0.21 pts |
| `SOLO:G4` | 1408 | 72.4 % | 59.9 % | 72.1 % | 59.9 % | -0.29 pts |
| `SOLO:G5` | 1408 | 78.0 % | 66.4 % | 77.7 % | 66.2 % | -0.26 pts |
| `SOLO:G6` | 1408 | 74.2 % | 62.9 % | 74.0 % | 62.9 % | -0.12 pts |
| `SOLO:G7` | 1408 | 70.6 % | 57.0 % | 70.3 % | 56.9 % | -0.27 pts |
| `SOLO:G8` | 1408 | 73.5 % | 60.6 % | 73.4 % | 60.6 % | -0.09 pts |
| `SOLO:G9` | 1408 | 73.4 % | 60.7 % | 73.3 % | 60.7 % | -0.10 pts |
| `SOLO:M1` | 1408 | 71.0 % | 58.6 % | 70.9 % | 58.5 % | -0.12 pts |
| `SOLO:M2` | 1408 | 73.2 % | 61.1 % | 73.0 % | 60.8 % | -0.19 pts |
| `SOLO:M3` | 1408 | 72.4 % | 59.3 % | 72.2 % | 59.2 % | -0.21 pts |
| `SOLO:M4` | 1408 | 70.5 % | 57.1 % | 70.4 % | 57.2 % | -0.14 pts |
| `SOLO:M5` | 1408 | 74.4 % | 63.2 % | 74.6 % | 63.3 % | +0.17 pts |
| `SOLO:R1` | 1408 | 72.4 % | 60.0 % | 72.2 % | 59.8 % | -0.14 pts |
| `SOLO:R10` | 1408 | 71.5 % | 58.2 % | 71.4 % | 58.1 % | -0.19 pts |
| `SOLO:R2` | 1408 | 73.8 % | 61.3 % | 73.9 % | 61.3 % | +0.07 pts |
| `SOLO:R3` | 1408 | 71.3 % | 57.5 % | 71.0 % | 57.3 % | -0.28 pts |
| `SOLO:R4` | 1408 | 74.3 % | 60.2 % | 74.3 % | 60.2 % | -0.06 pts |
| `SOLO:R5` | 1408 | 71.5 % | 58.4 % | 71.3 % | 58.3 % | -0.23 pts |
| `SOLO:R6` | 1408 | 71.5 % | 57.9 % | 71.3 % | 57.9 % | -0.23 pts |
| `SOLO:R7` | 1408 | 75.8 % | 63.6 % | 75.7 % | 63.5 % | -0.10 pts |
| `SOLO:R8` | 1408 | 73.6 % | 60.8 % | 73.7 % | 60.9 % | +0.02 pts |
| `SOLO:R9` | 1408 | 74.7 % | 63.0 % | 74.6 % | 62.9 % | -0.12 pts |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_ACTIVE` | 8.09 → 6.59 (T8 `6.43`) | 2.14 → 5.78 (T8 `6.12`) | 1.33 (2.5 %) / 1.40 | 0.6 % | 3.23 / 3.47 | 0.41 / 0.47 |
| `ALL_NEUTRE` | 8.19 → 7.09 (T8 `7.01`) | 1.91 → 5.86 (T8 `6.25`) | 4.96 (9.2 %) / 5.31 | 2.8 % | 3.94 / 4.08 | 0.34 / 0.35 |
| `LOO:G1` | 8.10 → 6.71 (T8 `6.53`) | 2.10 → 5.70 (T8 `6.08`) | 1.32 (2.4 %) / 1.42 | 0.6 % | 3.61 / 3.87 | 0.40 / 0.45 |
| `LOO:G10` | 9.93 → 8.72 (T8 `8.57`) | 1.63 → 5.21 (T8 `5.64`) | 1.49 (2.7 %) / 1.59 | 0.6 % | 3.57 / 3.82 | 0.38 / 0.43 |
| `LOO:G11` | 8.13 → 6.77 (T8 `6.60`) | 2.19 → 5.72 (T8 `6.12`) | 1.52 (2.7 %) / 1.61 | 0.7 % | 3.57 / 3.83 | 0.40 / 0.45 |
| `LOO:G12` | 7.95 → 6.42 (T8 `6.25`) | 1.96 → 5.46 (T8 `5.90`) | 1.38 (2.5 %) / 1.49 | 0.8 % | 3.52 / 3.81 | 0.36 / 0.43 |
| `LOO:G13` | 8.23 → 6.78 (T8 `6.65`) | 2.31 → 6.02 (T8 `6.39`) | 1.56 (2.8 %) / 1.68 | 0.5 % | 3.43 / 3.70 | 0.42 / 0.47 |
| `LOO:G14` | 8.30 → 7.19 (T8 `7.10`) | 1.95 → 5.20 (T8 `5.54`) | 1.53 (2.8 %) / 1.62 | 0.2 % | 3.50 / 3.74 | 0.37 / 0.45 |
| `LOO:G15` | 7.93 → 6.54 (T8 `6.38`) | 2.15 → 5.95 (T8 `6.36`) | 1.41 (2.5 %) / 1.51 | 0.6 % | 3.29 / 3.54 | 0.33 / 0.43 |
| `LOO:G2` | 8.40 → 7.17 (T8 `7.01`) | 1.94 → 5.48 (T8 `5.86`) | 1.48 (2.7 %) / 1.57 | 0.6 % | 3.62 / 3.89 | 0.39 / 0.43 |
| `LOO:G3` | 8.21 → 6.84 (T8 `6.67`) | 2.27 → 5.90 (T8 `6.30`) | 1.41 (2.5 %) / 1.53 | 0.9 % | 3.69 / 3.95 | 0.35 / 0.40 |
| `LOO:G4` | 8.26 → 6.87 (T8 `6.69`) | 2.26 → 5.91 (T8 `6.36`) | 1.38 (2.5 %) / 1.49 | 1.0 % | 3.70 / 3.98 | 0.45 / 0.50 |
| `LOO:G5` | 7.61 → 5.63 (T8 `5.53`) | 2.59 → 6.74 (T8 `7.02`) | 1.55 (2.8 %) / 1.60 | 0.4 % | 3.46 / 3.64 | 0.40 / 0.44 |
| `LOO:G6` | 8.08 → 6.75 (T8 `6.53`) | 1.78 → 4.95 (T8 `5.42`) | 1.24 (2.2 %) / 1.34 | 1.2 % | 3.78 / 4.10 | 0.39 / 0.45 |
| `LOO:G7` | 8.41 → 7.12 (T8 `6.96`) | 2.24 → 5.80 (T8 `6.21`) | 1.40 (2.5 %) / 1.49 | 0.6 % | 3.43 / 3.69 | 0.37 / 0.42 |
| `LOO:G8` | 7.73 → 5.86 (T8 `5.68`) | 2.08 → 5.50 (T8 `5.91`) | 1.10 (2.0 %) / 1.17 | 1.2 % | 3.41 / 3.69 | 0.34 / 0.40 |
| `LOO:G9` | 7.87 → 6.99 (T8 `6.93`) | 1.80 → 4.83 (T8 `5.25`) | 1.44 (2.6 %) / 1.57 | 0.8 % | 3.47 / 3.79 | 0.33 / 0.39 |
| `LOO:M1` | 8.66 → 7.06 (T8 `6.97`) | 2.36 → 6.38 (T8 `6.67`) | 1.54 (2.8 %) / 1.63 | 0.4 % | 3.24 / 3.49 | 0.45 / 0.49 |
| `LOO:M2` | 8.20 → 6.87 (T8 `6.78`) | 1.97 → 5.42 (T8 `5.76`) | 1.68 (3.0 %) / 1.79 | 0.4 % | 3.57 / 3.84 | 0.41 / 0.45 |
| `LOO:M3` | 7.80 → 6.33 (T8 `6.15`) | 2.17 → 5.88 (T8 `6.29`) | 1.27 (2.3 %) / 1.36 | 0.8 % | 3.27 / 3.56 | 0.34 / 0.38 |
| `LOO:M4` | 8.58 → 6.77 (T8 `6.64`) | 2.25 → 6.15 (T8 `6.42`) | 1.42 (2.5 %) / 1.48 | 0.2 % | 3.18 / 3.38 | 0.43 / 0.46 |
| `LOO:M5` | 8.16 → 6.84 (T8 `6.74`) | 2.06 → 5.80 (T8 `6.14`) | 1.65 (3.0 %) / 1.75 | 0.4 % | 3.24 / 3.51 | 0.42 / 0.46 |
| `LOO:R1` | 8.36 → 6.73 (T8 `6.55`) | 2.04 → 5.53 (T8 `5.91`) | 1.14 (2.0 %) / 1.22 | 1.3 % | 3.23 / 3.52 | 0.33 / 0.39 |
| `LOO:R10` | 8.35 → 6.46 (T8 `6.24`) | 2.08 → 5.78 (T8 `6.19`) | 1.24 (2.2 %) / 1.34 | 0.4 % | 3.33 / 3.65 | 0.36 / 0.41 |
| `LOO:R2` | 8.45 → 7.19 (T8 `7.07`) | 2.07 → 5.72 (T8 `6.08`) | 1.57 (2.8 %) / 1.67 | 0.9 % | 3.21 / 3.44 | 0.32 / 0.37 |
| `LOO:R3` | 9.24 → 7.91 (T8 `7.78`) | 2.22 → 6.05 (T8 `6.37`) | 1.60 (2.9 %) / 1.68 | 0.4 % | 3.44 / 3.67 | 0.35 / 0.40 |
| `LOO:R4` | 8.67 → 6.35 (T8 `6.18`) | 2.45 → 6.85 (T8 `7.18`) | 1.47 (2.6 %) / 1.54 | 0.7 % | 3.15 / 3.36 | 0.34 / 0.37 |
| `LOO:R5` | 8.91 → 7.53 (T8 `7.26`) | 2.33 → 6.02 (T8 `6.55`) | 1.36 (2.4 %) / 1.47 | 1.9 % | 3.62 / 3.94 | 0.36 / 0.41 |
| `LOO:R6` | 9.22 → 7.74 (T8 `7.59`) | 2.34 → 6.28 (T8 `6.62`) | 1.47 (2.6 %) / 1.56 | 0.4 % | 3.30 / 3.56 | 0.40 / 0.46 |
| `LOO:R7` | 8.42 → 6.96 (T8 `6.82`) | 2.13 → 5.68 (T8 `6.09`) | 1.56 (2.8 %) / 1.68 | 1.0 % | 3.61 / 3.90 | 0.41 / 0.46 |
| `LOO:R8` | 8.11 → 6.32 (T8 `6.21`) | 3.39 → 7.75 (T8 `8.01`) | 1.02 (1.8 %) / 1.09 | 0.4 % | 2.97 / 3.11 | 0.31 / 0.34 |
| `LOO:R9` | 8.26 → 6.78 (T8 `6.69`) | 2.01 → 5.75 (T8 `5.99`) | 1.51 (2.7 %) / 1.60 | 0.5 % | 3.23 / 3.40 | 0.32 / 0.35 |
| `SOLO:G1` | 8.91 → 7.79 (T8 `7.75`) | 1.97 → 6.22 (T8 `6.45`) | 5.57 (10.0 %) / 5.78 | 1.1 % | 4.00 / 4.09 | 0.29 / 0.30 |
| `SOLO:G10` | 8.47 → 6.57 (T8 `6.35`) | 3.48 → 7.99 (T8 `8.52`) | 2.35 (4.2 %) / 2.60 | 2.6 % | 3.40 / 3.55 | 0.23 / 0.24 |
| `SOLO:G11` | 8.27 → 6.94 (T8 `6.79`) | 1.97 → 5.83 (T8 `6.35`) | 4.76 (8.6 %) / 5.19 | 4.9 % | 4.16 / 4.35 | 0.22 / 0.23 |
| `SOLO:G12` | 6.92 → 5.70 (T8 `5.57`) | 1.81 → 5.31 (T8 `5.69`) | 3.48 (6.2 %) / 3.77 | 3.3 % | 3.70 / 3.85 | 0.19 / 0.20 |
| `SOLO:G13` | 8.83 → 7.53 (T8 `7.49`) | 1.95 → 6.08 (T8 `6.38`) | 4.55 (8.2 %) / 4.78 | 0.9 % | 4.01 / 4.17 | 0.31 / 0.33 |
| `SOLO:G14` | 8.72 → 7.79 (T8 `7.71`) | 1.96 → 5.48 (T8 `5.83`) | 4.37 (7.8 %) / 4.64 | 2.5 % | 4.06 / 4.23 | 0.31 / 0.33 |
| `SOLO:G15` | 8.41 → 7.10 (T8 `6.97`) | 1.98 → 6.08 (T8 `6.54`) | 4.42 (7.9 %) / 4.74 | 2.6 % | 3.90 / 4.05 | 0.29 / 0.31 |
| `SOLO:G2` | 8.84 → 7.68 (T8 `7.60`) | 1.98 → 6.18 (T8 `6.48`) | 5.37 (9.6 %) / 5.63 | 2.6 % | 4.22 / 4.34 | 0.32 / 0.32 |
| `SOLO:G3` | 8.43 → 7.13 (T8 `7.07`) | 1.98 → 6.15 (T8 `6.47`) | 4.86 (8.7 %) / 5.11 | 2.3 % | 4.26 / 4.39 | 0.33 / 0.34 |
| `SOLO:G4` | 8.42 → 7.19 (T8 `7.13`) | 1.98 → 6.07 (T8 `6.43`) | 4.99 (9.0 %) / 5.25 | 2.4 % | 4.35 / 4.45 | 0.21 / 0.22 |
| `SOLO:G5` | 8.21 → 7.49 (T8 `7.39`) | 1.69 → 4.49 (T8 `5.01`) | 3.52 (6.3 %) / 3.99 | 4.3 % | 4.37 / 4.62 | 0.27 / 0.29 |
| `SOLO:G6` | 7.12 → 5.39 (T8 `5.35`) | 3.23 → 7.74 (T8 `8.01`) | 4.30 (7.7 %) / 4.53 | 1.6 % | 3.92 / 4.05 | 0.29 / 0.30 |
| `SOLO:G7` | 8.53 → 7.14 (T8 `7.07`) | 1.97 → 5.89 (T8 `6.28`) | 4.89 (8.8 %) / 5.23 | 2.7 % | 4.06 / 4.22 | 0.22 / 0.23 |
| `SOLO:G8` | 7.87 → 6.84 (T8 `6.75`) | 1.92 → 5.75 (T8 `6.19`) | 4.14 (7.4 %) / 4.44 | 2.9 % | 4.35 / 4.55 | 0.21 / 0.23 |
| `SOLO:G9` | 8.08 → 5.79 (T8 `5.64`) | 2.35 → 6.79 (T8 `7.16`) | 3.70 (6.6 %) / 3.90 | 1.7 % | 3.72 / 3.84 | 0.23 / 0.23 |
| `SOLO:M1` | 8.50 → 7.30 (T8 `7.19`) | 1.95 → 5.90 (T8 `6.30`) | 4.24 (7.6 %) / 4.52 | 1.9 % | 3.99 / 4.14 | 0.28 / 0.32 |
| `SOLO:M2` | 8.78 → 7.96 (T8 `7.88`) | 1.94 → 5.32 (T8 `5.75`) | 4.11 (7.4 %) / 4.47 | 3.0 % | 3.95 / 4.14 | 0.32 / 0.35 |
| `SOLO:M3` | 8.46 → 7.19 (T8 `7.05`) | 1.96 → 6.04 (T8 `6.50`) | 4.30 (7.7 %) / 4.60 | 2.0 % | 3.85 / 3.98 | 0.38 / 0.44 |
| `SOLO:M4` | 8.79 → 7.58 (T8 `7.49`) | 2.00 → 6.06 (T8 `6.43`) | 4.91 (8.8 %) / 5.26 | 2.1 % | 3.98 / 4.15 | 0.25 / 0.28 |
| `SOLO:M5` | 8.36 → 6.57 (T8 `6.20`) | 1.88 → 5.28 (T8 `5.95`) | 3.18 (5.7 %) / 3.51 | 3.5 % | 3.86 / 4.13 | 0.25 / 0.30 |
| `SOLO:R1` | 8.29 → 6.76 (T8 `6.54`) | 1.94 → 5.44 (T8 `6.00`) | 3.74 (6.7 %) / 4.11 | 4.9 % | 3.71 / 3.94 | 0.23 / 0.24 |
| `SOLO:R10` | 8.42 → 7.28 (T8 `7.23`) | 1.91 → 5.86 (T8 `6.24`) | 4.81 (8.6 %) / 5.14 | 2.1 % | 3.94 / 4.10 | 0.24 / 0.25 |
| `SOLO:R2` | 7.67 → 6.62 (T8 `6.43`) | 1.87 → 5.08 (T8 `5.73`) | 3.32 (6.0 %) / 3.76 | 6.2 % | 3.99 / 4.36 | 0.23 / 0.25 |
| `SOLO:R3` | 8.45 → 7.01 (T8 `6.89`) | 1.94 → 5.79 (T8 `6.18`) | 4.75 (8.5 %) / 5.06 | 3.0 % | 3.98 / 4.12 | 0.24 / 0.25 |
| `SOLO:R4` | 8.22 → 7.85 (T8 `7.89`) | 1.80 → 4.89 (T8 `5.49`) | 3.60 (6.5 %) / 4.12 | 3.5 % | 4.46 / 4.82 | 0.23 / 0.26 |
| `SOLO:R5` | 6.80 → 6.02 (T8 `5.96`) | 1.81 → 5.51 (T8 `5.90`) | 5.21 (9.4 %) / 5.57 | 3.5 % | 4.27 / 4.47 | 0.25 / 0.27 |
| `SOLO:R6` | 8.62 → 7.08 (T8 `6.97`) | 1.95 → 5.90 (T8 `6.26`) | 4.79 (8.6 %) / 5.13 | 2.6 % | 3.96 / 4.11 | 0.26 / 0.28 |
| `SOLO:R7` | 8.03 → 6.49 (T8 `6.17`) | 1.88 → 5.20 (T8 `5.94`) | 3.29 (5.9 %) / 3.67 | 5.8 % | 4.00 / 4.27 | 0.20 / 0.22 |
| `SOLO:R8` | 10.63 → 10.23 (T8 `10.21`) | 2.18 → 6.24 (T8 `6.87`) | 3.77 (6.8 %) / 4.11 | 3.6 % | 4.15 / 4.42 | 0.27 / 0.28 |
| `SOLO:R9` | 7.70 → 5.99 (T8 `5.75`) | 1.85 → 5.44 (T8 `5.98`) | 3.28 (5.9 %) / 3.60 | 2.9 % | 3.87 / 4.05 | 0.26 / 0.27 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.01 · T3: 0.17 · T4: 0.46 · T5: 0.79 · T6: 0.94 · T7: 0.99 · T8: 0.35
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.05 · T6: 0.07 · T7: 0.11 · T8: 0.05
- **Répartition par famille rappelée (`2/2`)** : Gardiens `3.04` · Rêves `0.35` · Nids `0.31`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`4.1 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.1 % · T6: 1.1 % · T7: 2.9 %
- **Éveil de la Forêt (`28.2 %`, Acte 1 `0.2 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.2 % · T5: 1.7 % · T6: 7.7 % · T7: 18.7 %
- **Fin normale Tour 8** : `67.7 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `6336` parties)** : Éveil Acte 1 (`T1–T4`) = `0.60 %` · Éveil total = `35.2 %` · Survie moyenne = `73.1 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 2420 | 77.4 % | 69.5 % | 0.0 % | 30.5 % | 0.08 % |
| `1` Peuple(s) onirique(s) | 24816 | 74.4 % | 71.8 % | 1.8 % | 26.4 % | 0.17 % |
| `2` Peuple(s) onirique(s) | 65912 | 76.7 % | 66.1 % | 5.1 % | 28.9 % | 0.18 % |
| Animaux sauvages `a=0` | 308 | 73.3 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 6336 | 73.1 % | 62.8 % | 2.0 % | 35.2 % | 0.60 % |
| Animaux sauvages `a=2` | 30888 | 75.0 % | 66.5 % | 3.7 % | 29.8 % | 0.27 % |
| Animaux sauvages `a=3` | 55616 | 77.1 % | 68.7 % | 4.5 % | 26.8 % | 0.07 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 30099 | `-0.26` | `+0.0` | 1.57 | 1.00 | 22.1 % | 40.6 % | 37.4 % |
| Sommeil du Patron | 3795 | `-0.61` | `+0.0` | 1.49 | 1.00 | 14.5 % | 42.9 % | 42.6 % |
| Éveil de la Forêt | 26304 | `-0.21` | `+0.0` | 1.58 | 1.00 | 23.1 % | 40.2 % | 36.6 % |
| Déclenchée au `T3` | 1 | `-1.00` | `-1.0` | 0.00 | 0.00 | 0.0 % | 0.0 % | 100.0 % |
| Déclenchée au `T4` | 161 | `+1.89` | `+1.0` | 2.54 | 3.00 | 65.8 % | 20.5 % | 13.7 % |
| Déclenchée au `T5` | 1695 | `+0.53` | `+0.0` | 2.18 | 3.00 | 44.9 % | 25.1 % | 30.0 % |
| Déclenchée au `T6` | 8117 | `-0.23` | `+0.0` | 1.84 | 2.00 | 28.5 % | 29.4 % | 42.2 % |
| Déclenchée au `T7` | 20125 | `-0.35` | `+0.0` | 1.33 | 1.00 | 17.2 % | 46.6 % | 36.3 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `59.5 %` des cas · intacte jusqu'au T8 `54.1 %` · brisée au moins une fois `45.9 %` · réapparue après rupture `7.1 %`.
- **Réorientation en mode continuation** : `0.67` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.25` / partie (`0` extraite : `8.7 %` · `1` extraite : `45.2 %` · `2` extraites : `46.1 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.58` / partie.
- **Privilège des Oiseaux face au Patron** (`82620` tirages vus) : gardé `7.2 %` vs remis au sac `92.8 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.91` / partie (dont Acte 1 : `1.52`) — *La Piste des Gardiens* `0.64` · *La fumée du cigare (Rêves)* `0.96` · *Nids* `0.32` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `1.79` / total `2.34` (survie `70.5 %`) vs `4J sans I` : Acte 1 = `1.43` / total `1.78` (survie `76.0 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 2420 | 77.4 % | 77.4 % | 69.5 % | 0.0 % (`0.0` / `0.0`) | 30.5 % (`0.1` / `30.4`) |
| `o_1` | 60 | 24816 | 74.4 % | 74.4 % | 71.8 % | 1.8 % (`0.0` / `1.8`) | 26.4 % (`0.2` / `26.2`) |
| `o_2` | 130 | 65912 | 76.7 % | 76.9 % | 66.1 % | 5.1 % (`0.0` / `5.1`) | 28.9 % (`0.2` / `28.7`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.35` / partie (`0.36` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.962` / partie (dont au **rang 1** : `0.040` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`78320` parties)** : Déploiement Nids = `17.6 %` *La fumée du cigare* (`BUG`) / `82.5 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.30` *fumée* / `10.22` *forêt* · Parades avec Insectes = `0.81` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `25.7 %` (`19044` *Campement* vs `55156` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 5940 | 76.0 % | 76.0 % | 63.5 % | 5.3 % | 31.2 % | — | — |
| `4J + Insectes sans Humains` | 12 | 4752 | 72.9 % | 73.0 % | 75.2 % | 0.7 % | 24.1 % | 18.8 % | 1.51 |
| `4J + Humains + Insectes` | 18 | 7128 | 69.0 % | 69.1 % | 75.0 % | 1.4 % | 23.7 % | 16.7 % | 1.31 |
| `4J + Insectes (total)` | 30 | 11880 | 70.5 % | 70.7 % | 75.0 % | 1.1 % | 23.9 % | 17.6 % | 1.40 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 93148 | 76.1 % | 62.2 % | 67.7 % | 4.1 % | 28.2 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 6160 | 80.1 % | 64.4 % | 54.1 % | 2.1 % | 43.9 % | 0.0 % |
| 4J | 17820 | 72.4 % | 56.2 % | 71.2 % | 2.5 % | 26.3 % | 0.0 % |
| 5J | 34848 | 75.6 % | 62.3 % | 68.6 % | 4.2 % | 27.1 % | 0.0 % |
| 6J | 34320 | 77.9 % | 66.4 % | 67.4 % | 5.1 % | 27.6 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HEIM` | `N4-HEMI` | 22 | 64.5 % | 0.0 % | 13.6 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 22 | 66.7 % | 0.0 % | 4.5 % | 0.0 % |
| `N4-HMRI` | `N4-HMRI` | 22 | 67.6 % | 0.0 % | 18.2 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 22 | 67.9 % | 9.1 % | 4.5 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 22 | 68.2 % | 0.0 % | 27.3 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 22 | 69.1 % | 0.0 % | 13.6 % | 0.0 % |
| `N4-HOEI` | `N4-HEOI` | 22 | 69.3 % | 0.0 % | 13.6 % | 0.0 % |
| `N4-ERMI` | `N4-EMRI` | 22 | 69.8 % | 0.0 % | 18.2 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 22 | 92.6 % | 0.0 % | 45.5 % | 0.0 % |
| `N3-ROI` | `N3-ROI` | 22 | 89.8 % | 0.0 % | 54.5 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 22 | 89.7 % | 22.7 % | 13.6 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 22 | 89.5 % | 18.2 % | 40.9 % | 0.0 % |
| `N6-HMOREI` | `N6-HEMROI` | 22 | 87.9 % | 0.0 % | 31.8 % | 0.0 % |
| `N5-HMERO` | `N5-HEMRO` | 22 | 87.8 % | 9.1 % | 27.3 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 22 | 87.6 % | 9.1 % | 18.2 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 22 | 87.3 % | 9.1 % | 18.2 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`SOLO_AND_ECOSYSTEM`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `G10` | +7.99 pts | [+7.4, +8.6] | +2.93 pts | [+2.3, +3.6] | -5.06 pts | 0.0000 |
| `R7` | +4.99 pts | [+4.6, +5.4] | +2.54 pts | [+2.0, +3.1] | -2.45 pts | 0.0000 |
| `G14` | +1.84 pts | [+1.4, +2.3] | -1.96 pts | [-2.5, -1.4] | -3.80 pts | 0.0000 |
| `G5` | +6.44 pts | [+5.9, +7.0] | +1.86 pts | [+1.2, +2.5] | -4.58 pts | 0.0000 |
| `R8` | +3.35 pts | [+2.9, +3.8] | +1.44 pts | [+1.0, +1.9] | -1.91 pts | 0.0000 |
| `R4` | +3.76 pts | [+3.3, +4.2] | +1.24 pts | [+0.8, +1.7] | -2.52 pts | 0.0001 |
| `R2` | +3.82 pts | [+3.4, +4.3] | +1.07 pts | [+0.7, +1.5] | -2.75 pts | 0.0000 |
| `R9` | +3.68 pts | [+3.3, +4.1] | +1.02 pts | [+0.6, +1.4] | -2.66 pts | 0.0000 |
| `R3` | +1.09 pts | [+0.7, +1.5] | +0.81 pts | [+0.3, +1.3] | -0.29 pts | 0.0246 |
| `G3` | +0.09 pts | [-0.3, +0.4] | -0.69 pts | [-1.0, -0.4] | -0.78 pts | 0.0002 |
| `M4` | +0.45 pts | [-0.0, +0.9] | -0.66 pts | [-0.9, -0.4] | -1.11 pts | 0.0003 |
| `G8` | +2.66 pts | [+2.2, +3.1] | +0.64 pts | [+0.4, +0.9] | -2.02 pts | 0.0008 |
| `M3` | +1.75 pts | [+1.4, +2.1] | -0.56 pts | [-0.8, -0.3] | -2.32 pts | 0.0037 |
| `M2` | +3.51 pts | [+3.0, +4.0] | -0.49 pts | [-1.0, -0.0] | -4.01 pts | 0.4242 |
| `R5` | -0.29 pts | [-0.7, +0.1] | -0.48 pts | [-0.8, -0.1] | -0.19 pts | 0.0925 |
| `G7` | +0.36 pts | [-0.0, +0.8] | -0.45 pts | [-0.8, -0.2] | -0.81 pts | 0.0518 |
| `G4` | +1.08 pts | [+0.7, +1.5] | -0.44 pts | [-0.7, -0.2] | -1.52 pts | 0.0518 |
| `M5` | +3.82 pts | [+3.3, +4.3] | +0.40 pts | [+0.1, +0.7] | -3.41 pts | 0.0925 |
| `G15` | +1.43 pts | [+1.0, +1.8] | +0.40 pts | [+0.2, +0.6] | -1.02 pts | 0.0138 |
| `G13` | +1.43 pts | [+1.0, +1.8] | -0.38 pts | [-0.8, +0.0] | -1.81 pts | 0.5876 |
| `G1` | +0.49 pts | [+0.1, +0.9] | -0.34 pts | [-0.6, -0.1] | -0.84 pts | 0.0776 |
| `M1` | +1.61 pts | [+1.2, +2.0] | -0.31 pts | [-0.5, -0.1] | -1.92 pts | 0.0924 |
| `G2` | -0.15 pts | [-0.5, +0.2] | -0.25 pts | [-0.5, +0.0] | -0.09 pts | 0.5876 |
| `R6` | +1.44 pts | [+1.1, +1.8] | -0.19 pts | [-0.5, +0.1] | -1.63 pts | 1.0000 |
| `R10` | +0.97 pts | [+0.6, +1.3] | -0.18 pts | [-0.7, +0.3] | -1.15 pts | 1.0000 |
| `G12` | +2.85 pts | [+2.4, +3.3] | +0.15 pts | [-0.2, +0.5] | -2.70 pts | 1.0000 |
| `G11` | +0.71 pts | [+0.3, +1.2] | +0.08 pts | [-0.1, +0.3] | -0.63 pts | 1.0000 |
| `G6` | +2.64 pts | [+2.3, +3.0] | +0.07 pts | [-0.2, +0.4] | -2.57 pts | 1.0000 |
| `R1` | +2.41 pts | [+2.0, +2.8] | -0.05 pts | [-0.5, +0.4] | -2.46 pts | 1.0000 |
| `G9` | +2.85 pts | [+2.4, +3.3] | -0.01 pts | [-0.5, +0.4] | -2.86 pts | 1.0000 |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 626560 | `TAMBOUR` | 74.0 % | 0.83 | OK |
| `choix_case_gardien_3_1` | 85527 | `CASE_3` | 43.2 % | 0.75 | OK |
| `deploiement_nid_4_2` | 474894 | `FORET` | 59.3 % | 0.97 | OK |
| `liberation_depot_3_1` | 11518 | `P1` | 34.1 % | 0.89 | OK |
| `mammifere_duel_2` | 417470 | `PASSER` | 57.2 % | 0.98 | OK |
| `oiseau_choix_jeton_1_1` | 209317 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 87366 | `REMET_PATRON_AU_SAC` | 92.6 % | 0.38 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 290868 | `D2_SECOND` | 50.0 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 290868 | `MAX_DE` | 60.5 % | 0.97 | OK |
| `oiseau_vigie_2` | 1363310 | `PASSER` | 57.4 % | 0.83 | OK |
| `piege_accalmie_5_2` | 4195 | `P4` | 67.9 % | 0.61 | OK |
| `sabotage_cible_3_2` | 662765 | `REFROIDIR_ROUGE` | 59.5 % | 0.97 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 127756 | `PASSER` | 39.2 % | 0.99 | OK |
| `effet:G11_PICK_DEF` | 38695 | `CIBLE_PARCELLE_OU_MACHINE` | 97.4 % | 0.18 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 1379 | `FORET` | 54.2 % | 0.99 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 35671 | `PASSER` | 26.4 % | 0.95 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 24017 | `DEPOT` | 79.3 % | 0.74 | OK |
| `effet:G15_PICK_SRC` | 67298 | `PARCEL` | 48.8 % | 0.83 | OK |
| `effet:G1_CROC_RAY` | 8238 | `CROC` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 12719 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 40631 | `REDRESSER` | 68.5 % | 0.71 | OK |
| `effet:G4_REDRESSER` | 20339 | `VAL_2` | 61.5 % | 0.70 | OK |
| `effet:G6_COOL_OR_BACK` | 27210 | `REFROIDIR` | 83.7 % | 0.64 | OK |
| `effet:G7_DUEL_MOVE` | 35539 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 55034 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 22497 | `VAL_2` | 41.0 % | 0.96 | OK |
| `effet:M1_FLIP_DUEL` | 13914 | `RETOURNER_TERRITOIRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 86510 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 98454 | `TUPLE_4` | 67.5 % | 0.91 | OK |
| `effet:R10_JUMP_BUG_RANK` | 779 | `VAL_0` | 34.8 % | 0.88 | OK |
| `effet:R2_SLIDE_REVE` | 20733 | `VAL_1` | 47.3 % | 0.89 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 1852 | `POUSSEE` | 86.1 % | 0.58 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 3527 | `VAL_0` | 31.7 % | 0.90 | OK |
| `effet:R5_JUMP_RANK` | 55037 | `VAL_0` | 26.9 % | 0.94 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 8397 | `TUPLE_2` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R7_SLIDE_OR_ALTER` | 38834 | `ALTERER` | 94.9 % | 0.29 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 59980 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 27808 | `VAL_1` | 41.0 % | 0.95 | OK |
| `effet:R9_PRE_SLIDE` | 13060 | `VAL_0` | 35.3 % | 0.74 | OK |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 76.11 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 62.18 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 23.60 pts (PASS · VALIDATED) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 2.26 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 72.83 % |
| Quantile `P20` (20e centile) | 69.09 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 23.28 pts [22.72; 25.03] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 72.95 % / 2.30 % |
| Focus `M—H—I` (survie / Sommeil) | 72.77 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 28.24 % / 1.82 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 41.88 % / 8.12 % / 81.48 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 19.06 % (9.72% + 9.34%) |
| Taux de Ratissage (parties / tour moyen) | 29.65 % (T3.94) |
| Manipulations physiques (repère `< 537`) | 653.45 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.85 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 12 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 43.85% / 8.10% / 80.13% |
| `4J` | 26.29% / 1.32% / 72.37% |
| `5J` | 27.14% / 1.60% / 75.58% |
| `6J` | 27.56% / 1.18% / 77.87% |
| `A=0` | 0.00% / 0.00% / 73.29% |
| `A=1` | 35.21% / 4.62% / 73.12% |
| `A=2` | 29.76% / 2.19% / 74.99% |
| `A=3` | 26.76% / 1.31% / 77.09% |
