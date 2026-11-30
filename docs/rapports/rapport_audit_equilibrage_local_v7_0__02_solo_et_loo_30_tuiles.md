# Rapport d'analyse — `audit_equilibrage_local_v7_0__02_solo_et_loo_30_tuiles`

- **Campagne** : `audit_equilibrage_local_v7_0__02_solo_et_loo_30_tuiles` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-30T19:31:57Z` | **Mode** : `4` | **Parties simulées** : `12 702`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_local_v7_0__02_solo_et_loo_30_tuiles.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`EVEIL_DOMINANT`) : Fin par Éveil dominante (68.9 % > 65 %).
- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.5 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (27.5 pts : N4-HMOI=70.5% vs N3-ERO=98.0%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.39 > 1.8).
- **🟢 INFO** (`TUILE_DISCRETE_G1`) : Tuile G1 quasi neutre en solo (+0.16 pts) et en écosystème (+0.11 pts).
- **🟢 INFO** (`TUILE_DISCRETE_G2`) : Tuile G2 quasi neutre en solo (-0.29 pts) et en écosystème (+0.18 pts).
- **🟢 INFO** (`TUILE_DISCRETE_G3`) : Tuile G3 quasi neutre en solo (-0.10 pts) et en écosystème (+0.30 pts).
- **🟢 INFO** (`TUILE_DISCRETE_G11`) : Tuile G11 quasi neutre en solo (+0.00 pts) et en écosystème (+0.07 pts).
- **🟢 INFO** (`TUILE_DISCRETE_G12`) : Tuile G12 quasi neutre en solo (-0.04 pts) et en écosystème (-0.04 pts).
- **🟢 INFO** (`TUILE_DISCRETE_G13`) : Tuile G13 quasi neutre en solo (+0.12 pts) et en écosystème (-0.12 pts).
- **🟢 INFO** (`TUILE_DISCRETE_R1`) : Tuile R1 quasi neutre en solo (+0.01 pts) et en écosystème (-0.25 pts).
- **🟢 INFO** (`TUILE_DISCRETE_R9`) : Tuile R9 quasi neutre en solo (+0.38 pts) et en écosystème (+0.37 pts).
- **🟢 INFO** (`TUILE_DISCRETE_M5`) : Tuile M5 quasi neutre en solo (-0.37 pts) et en écosystème (-0.33 pts).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=20934).
- **🟠 VIGILANCE** (`FAUX_DILEMME_REPOUSSE_6_1`) : Faux dilemme v6.4 `repousse_6_1` : PASSER choisi 95.6 % (n=257490).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 95.6 % (n=5241).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G13_DEPOT_OR_PARCEL`) : Faux dilemme d'effet `G13_DEPOT_OR_PARCEL` : PARCEL choisi 99.9 % (n=3148).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=1084).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=854).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=3640).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=4929).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=1120).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=5980).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_RELEVER_DEF`) : Faux dilemme d'effet `M4_RELEVER_DEF` : TUPLE_4 choisi 100.0 % (n=4599).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R4_POUSSEE_OR_REMONTEE`) : Faux dilemme d'effet `R4_POUSSEE_OR_REMONTEE` : POUSSEE choisi 100.0 % (n=202).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 100.0 % (n=331).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 100.0 % (n=5468).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 81.2 % |
| Queue basse CVaR20 | 72.6 % |
| Fin Tour 8 | 13.3 % |
| Fin Sommeil (Rêves rang 1) | 17.8 % |
| Fin Éveil (Gardiens A+1) | 68.9 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 5.88 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 12702 | 81.2 % | 72.6 % | 13.3 % | 17.8 % | 68.9 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 840 | 87.3 % | 77.7 % | 8.2 % | 4.6 % | 87.1 % | 0.0 % |
| 4J | 2430 | 79.8 % | 70.3 % | 11.3 % | 8.6 % | 80.1 % | 0.0 % |
| 5J | 4752 | 80.5 % | 72.4 % | 12.7 % | 17.6 % | 69.7 % | 0.0 % |
| 6J | 4680 | 81.5 % | 74.0 % | 15.9 % | 25.0 % | 59.1 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMOI` | `N4-HMOI` | 3 | 70.5 % | 0.0 % | 66.7 % | 0.0 % |
| `N5-HMIRO` | `N5-HMROI` | 3 | 72.1 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-HEIO` | `N4-HEOI` | 3 | 72.7 % | 33.3 % | 66.7 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 3 | 72.7 % | 0.0 % | 66.7 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 3 | 73.5 % | 0.0 % | 66.7 % | 0.0 % |
| `N5-HOERI` | `N5-HEROI` | 3 | 73.9 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-EMIO` | `N4-EMOI` | 3 | 74.2 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-ERMI` | `N4-EMRI` | 3 | 74.2 % | 0.0 % | 100.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 3 | 98.0 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 3 | 95.0 % | 0.0 % | 100.0 % | 0.0 % |
| `N5-HMROI` | `N5-HMROI` | 3 | 91.5 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-HEO` | `N3-HEO` | 3 | 90.9 % | 66.7 % | 33.3 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 3 | 90.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOI` | `N3-EOI` | 3 | 90.9 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-HREO` | `N4-HERO` | 3 | 90.1 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 3 | 89.9 % | 0.0 % | 100.0 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`SOLO_AND_ECOSYSTEM`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `R7` | +0.93 pts | [+0.1, +1.8] | +1.65 pts | [+0.9, +2.4] | +0.72 pts | 0.0012 |
| `G10` | +2.66 pts | [+1.8, +3.5] | +1.51 pts | [+0.8, +2.2] | -1.15 pts | 0.0013 |
| `G5` | +2.52 pts | [+1.8, +3.2] | +1.39 pts | [+0.4, +2.3] | -1.13 pts | 0.1209 |
| `G14` | -0.48 pts | [-1.2, +0.3] | -1.09 pts | [-1.8, -0.3] | -0.61 pts | 0.1293 |
| `R3` | +1.16 pts | [+0.5, +1.8] | +0.85 pts | [+0.1, +1.6] | -0.31 pts | 0.4588 |
| `R10` | +0.59 pts | [-0.0, +1.2] | +0.84 pts | [+0.3, +1.4] | +0.25 pts | 0.0544 |
| `M4` | -0.00 pts | [-0.8, +0.8] | -0.80 pts | [-1.3, -0.3] | -0.80 pts | 0.0965 |
| `M1` | -0.19 pts | [-1.0, +0.6] | -0.70 pts | [-1.1, -0.3] | -0.50 pts | 0.0351 |
| `M3` | -0.10 pts | [-0.8, +0.6] | -0.69 pts | [-1.2, -0.2] | -0.60 pts | 0.1587 |
| `R5` | -0.22 pts | [-1.0, +0.5] | -0.67 pts | [-1.3, -0.0] | -0.45 pts | 0.7723 |
| `R6` | +0.79 pts | [+0.2, +1.4] | +0.66 pts | [+0.1, +1.2] | -0.13 pts | 0.4233 |
| `G7` | +0.10 pts | [-0.7, +0.9] | -0.51 pts | [-1.0, -0.0] | -0.60 pts | 0.7303 |
| `G4` | +1.15 pts | [+0.3, +2.0] | +0.49 pts | [+0.0, +1.0] | -0.66 pts | 0.7496 |
| `G9` | +1.01 pts | [+0.2, +1.8] | -0.48 pts | [-1.2, +0.2] | -1.49 pts | 1.0000 |
| `R4` | +0.27 pts | [-0.5, +1.0] | +0.45 pts | [-0.3, +1.2] | +0.18 pts | 1.0000 |
| `M2` | -0.04 pts | [-0.9, +0.8] | -0.40 pts | [-1.1, +0.3] | -0.36 pts | 1.0000 |
| `G6` | +1.48 pts | [+0.7, +2.3] | +0.39 pts | [-0.3, +1.1] | -1.09 pts | 1.0000 |
| `R9` | +0.38 pts | [-0.4, +1.1] | +0.37 pts | [-0.3, +1.0] | -0.01 pts | 1.0000 |
| `M5` | -0.37 pts | [-1.2, +0.4] | -0.33 pts | [-0.7, +0.1] | +0.05 pts | 1.0000 |
| `G3` | -0.10 pts | [-0.6, +0.4] | +0.30 pts | [-0.2, +0.8] | +0.41 pts | 1.0000 |
| `R8` | +0.91 pts | [+0.1, +1.7] | +0.27 pts | [-0.4, +0.9] | -0.65 pts | 1.0000 |
| `R1` | +0.01 pts | [-0.7, +0.7] | -0.25 pts | [-0.8, +0.3] | -0.26 pts | 1.0000 |
| `G2` | -0.29 pts | [-1.0, +0.4] | +0.18 pts | [-0.4, +0.7] | +0.47 pts | 1.0000 |
| `G13` | +0.12 pts | [-0.7, +0.9] | -0.12 pts | [-0.8, +0.6] | -0.24 pts | 1.0000 |
| `G1` | +0.16 pts | [-0.6, +0.9] | +0.11 pts | [-0.4, +0.7] | -0.05 pts | 1.0000 |
| `G11` | +0.00 pts | [-0.7, +0.7] | +0.07 pts | [-0.4, +0.5] | +0.07 pts | 1.0000 |
| `G15` | +0.47 pts | [-0.3, +1.3] | +0.04 pts | [-0.4, +0.5] | -0.43 pts | 1.0000 |
| `G8` | +0.64 pts | [-0.3, +1.6] | -0.04 pts | [-0.7, +0.6] | -0.68 pts | 1.0000 |
| `G12` | -0.04 pts | [-0.8, +0.7] | -0.04 pts | [-0.4, +0.3] | +0.00 pts | 1.0000 |
| `R2` | +1.11 pts | [+0.4, +1.8] | -0.01 pts | [-0.5, +0.5] | -1.12 pts | 1.0000 |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 62959 | `TAMBOUR` | 79.7 % | 0.73 | OK |
| `choix_case_gardien_3_1` | 9367 | `CASE_3` | 42.4 % | 0.74 | OK |
| `deploiement_nid_4_2` | 74168 | `BUG` | 54.4 % | 0.99 | OK |
| `liberation_depot_3_1` | 1679 | `P2` | 51.0 % | 0.79 | OK |
| `mammifere_duel_2` | 54728 | `PASSER` | 57.0 % | 0.99 | OK |
| `oiseau_choix_jeton_1_1` | 20934 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 32410 | `D2_SECOND` | 50.1 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 32410 | `MAX_DE` | 63.9 % | 0.94 | OK |
| `oiseau_vigie_2` | 138153 | `PASSER` | 56.5 % | 0.84 | OK |
| `piege_accalmie_5_2` | 590 | `P5` | 87.3 % | 0.31 | OK |
| `repousse_6_1` | 257490 | `PASSER` | 95.6 % | 0.26 | ⚠️ FAUX DILEMME |
| `sabotage_cible_3_2` | 61165 | `RECULER_MOBILE` | 58.4 % | 0.98 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 12816 | `M_MOINS_1` | 39.6 % | 0.98 | OK |
| `effet:G11_PICK_DEF` | 5241 | `CIBLE_PARCELLE_OU_MACHINE` | 95.6 % | 0.26 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 57 | `FORET` | 66.7 % | 0.92 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 3321 | `PASSER` | 28.2 % | 0.95 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 3148 | `PARCEL` | 99.9 % | 0.01 | ⚠️ FAUX DILEMME |
| `effet:G15_PICK_SRC` | 7565 | `PARCEL` | 65.3 % | 0.63 | OK |
| `effet:G1_CROC_RAY` | 1084 | `CROC` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 854 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 4544 | `REDRESSER` | 66.0 % | 0.71 | OK |
| `effet:G4_REDRESSER` | 2584 | `VAL_2` | 57.4 % | 0.72 | OK |
| `effet:G6_COOL_OR_BACK` | 2282 | `REFROIDIR` | 79.6 % | 0.73 | OK |
| `effet:G7_DUEL_MOVE` | 3640 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 4929 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 2771 | `VAL_2` | 41.9 % | 0.97 | OK |
| `effet:M1_FLIP_DUEL` | 1120 | `RETOURNER_TERRITOIRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 5980 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 4599 | `TUPLE_4` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R10_JUMP_BUG_RANK` | 109 | `VAL_1` | 36.7 % | 0.82 | OK |
| `effet:R2_SLIDE_REVE` | 2232 | `VAL_1` | 43.4 % | 0.93 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 202 | `POUSSEE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 360 | `VAL_0` | 30.3 % | 0.93 | OK |
| `effet:R5_JUMP_RANK` | 4866 | `VAL_1` | 28.7 % | 0.90 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 331 | `TUPLE_2` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 5468 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 2614 | `VAL_2` | 44.0 % | 0.97 | OK |
| `effet:R9_PRE_SLIDE` | 1902 | `VAL_1` | 44.0 % | 0.72 | OK |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 81.20 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 72.57 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 21.81 pts (PASS) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 5.86 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 81.05 % |
| Quantile `P20` (20e centile) | 76.36 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 20.75 pts [20.64; 24.19] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 80.58 % / 5.50 % |
| Focus `M—H—I` (survie / Sommeil) | 85.06 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 68.94 % / 51.04 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 100.00 % / 92.86 % / 90.69 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 15.26 % (9.22% + 6.05%) |
| Taux de Ratissage (parties / tour moyen) | 7.75 % (T3.60) |
| Manipulations physiques (repère `< 537`) | 453.07 (PASS) |
| Ratio gestes / décision (repère `< 2,56`) | 2.33 (PASS) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 14 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 87.14% / 65.12% / 87.34% |
| `4J` | 80.08% / 50.95% / 79.81% |
| `5J` | 69.68% / 49.10% / 80.55% |
| `6J` | 59.15% / 50.53% / 81.48% |
| `A=0` | 0.00% / 0.00% / 90.91% |
| `A=1` | 82.87% / 61.46% / 82.35% |
| `A=2` | 74.05% / 51.28% / 80.65% |
| `A=3` | 64.90% / 50.00% / 81.32% |
