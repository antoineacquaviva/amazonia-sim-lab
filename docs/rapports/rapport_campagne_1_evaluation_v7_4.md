# Rapport d'analyse — `campagne_1_evaluation_v7_4`

- **Campagne** : `campagne_1_evaluation_v7_4` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T12:22:11Z` | **Mode** : `4` | **Parties simulées** : `12 214`
- **Tables** : `SUITE_MULTI_ETAPES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_1_evaluation_v7_4.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : [01_referentiel_v74] Écart inter-tailles modéré (6.9 pts : 4J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : [01_referentiel_v74] Dispersion forte sur les assises (34.8 pts : N4-HEIM=61.4% vs N3-ERO=96.2%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : [01_referentiel_v74] Ratio manipulation/décision élevé (2.81 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : [02_echelle_b0_b3_double_horizon] Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 98.8 % (n=18654).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : [02_echelle_b0_b3_double_horizon] Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 91.4 % (n=10256).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 93.7 % (n=7388).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 97.4 % (n=2058).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 99.7 % (n=2831).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 98.2 % (n=6889).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 98.7 % (n=9014).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 91.1 % (n=2546).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 96.0 % (n=15954).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 93.0 % (n=1186).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.2 % (n=5246).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : [02_echelle_b0_b3_double_horizon] Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 98.7 % (n=7949).
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_I`) : [03_agentivite_7_boussoles] Peuple Insectes (I) : enfermé sur une seule voie dans 37.3 % des donnes.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 72.2 % |
| Queue basse CVaR20 | 47.4 % |
| Fin Tour 8 | 81.4 % |
| Fin Sommeil (Rêves rang 1) | 4.8 % |
| Fin Éveil (Gardiens A+1) | 13.7 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.78 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 2364 | 51.7 % | 29.0 % | 99.3 % | 0.0 % | 0.7 % | 0.0 % |
| `B1` | 2364 | 64.8 % | 48.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 2364 | 79.7 % | 66.4 % | 69.2 % | 8.6 % | 22.2 % | 0.0 % |
| `B2_OPEN` | 2364 | 82.8 % | 70.1 % | 69.3 % | 4.9 % | 25.9 % | 0.0 % |
| `B3` | 788 | 83.4 % | 71.5 % | 73.7 % | 11.0 % | 15.2 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +3.75 pts (sur 197 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +4.5 pts, sommeil: +2.5 pts, eveil: -7.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N3-HEI` : B3=81.1 % vs B2=65.1 % (`+15.9 pts`)
  - `N4-ERIO` : B3=83.0 % vs B2=68.8 % (`+14.2 pts`)
  - `N4-HMOI` : B3=77.3 % vs B2=65.9 % (`+11.4 pts`)
  - `N5-HMRIO` : B3=78.6 % vs B2=67.3 % (`+11.4 pts`)
  - `N6-HRMIEO` : B3=82.6 % vs B2=71.6 % (`+11.0 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 1040 | 75.4 % | 46.3 % | 82.3 % | 3.0 % | 14.7 % | 0.0 % |
| 4J | 2340 | 66.0 % | 37.5 % | 86.1 % | 3.0 % | 10.8 % | 0.0 % |
| 5J | 3744 | 70.3 % | 44.2 % | 83.3 % | 4.6 % | 12.1 % | 0.0 % |
| 6J | 3120 | 73.5 % | 49.5 % | 82.5 % | 4.2 % | 13.3 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMRI` | `N4-HMRI` | 12 | 64.4 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 12 | 65.1 % | 16.7 % | 0.0 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 12 | 66.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 12 | 66.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 12 | 68.0 % | 8.3 % | 16.7 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 12 | 68.4 % | 0.0 % | 33.3 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 12 | 68.8 % | 8.3 % | 0.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 12 | 68.9 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 12 | 94.2 % | 0.0 % | 75.0 % | 0.0 % |
| `N4-HERO` | `N4-HERO` | 12 | 90.7 % | 0.0 % | 16.7 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 12 | 89.7 % | 0.0 % | 33.3 % | 0.0 % |
| `N6-HMREIO` | `N6-HEMROI` | 12 | 89.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HOREI` | `N5-HEROI` | 12 | 87.9 % | 8.3 % | 16.7 % | 0.0 % |
| `N5-HREMO` | `N5-HEMRO` | 12 | 87.3 % | 41.7 % | 41.7 % | 0.0 % |
| `N6-HEROIM` | `N6-HEMROI` | 12 | 87.2 % | 8.3 % | 0.0 % | 0.0 % |
| `N6-HEROMI` | `N6-HEMROI` | 12 | 87.0 % | 0.0 % | 25.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 66560 | `TAMBOUR` | 80.0 % | 0.72 | OK |
| `choix_case_gardien_3_1` | 7875 | `CASE_3` | 48.5 % | 0.66 | OK |
| `deploiement_nid_4_2` | 58571 | `BUG` | 56.7 % | 0.99 | OK |
| `liberation_depot_3_1` | 1097 | `P2` | 32.0 % | 0.90 | OK |
| `mammifere_duel_2` | 64411 | `PASSER` | 59.5 % | 0.97 | OK |
| `oiseau_choix_jeton_1_1` | 18654 | `GARDE_SABOTAGE_ECAILLE` | 98.8 % | 0.09 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 10256 | `REMET_PATRON_AU_SAC` | 91.4 % | 0.42 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 34509 | `D1_PREMIER` | 51.9 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 34509 | `MAX_DE` | 58.3 % | 0.98 | OK |
| `oiseau_vigie_2` | 134822 | `PASSER` | 53.5 % | 0.89 | OK |
| `piege_accalmie_5_2` | 503 | `P4` | 56.3 % | 0.76 | OK |
| `sabotage_cible_3_2` | 41605 | `REFROIDIR_ROUGE` | 66.8 % | 0.92 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 23811 | `PASSER` | 49.3 % | 0.95 | OK |
| `effet:G11_PICK_DEF` | 7388 | `CIBLE_PARCELLE_OU_MACHINE` | 93.7 % | 0.34 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 300 | `REVE` | 59.0 % | 0.98 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 6068 | `PASSER` | 27.0 % | 0.95 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 7297 | `DEPOT` | 54.7 % | 0.99 | OK |
| `effet:G15_PICK_SRC` | 15530 | `PARCEL` | 56.5 % | 0.76 | OK |
| `effet:G1_CROC_RAY` | 2058 | `CROC` | 97.4 % | 0.17 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 2831 | `TUPLE_5` | 99.7 % | 0.03 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 8305 | `REDRESSER` | 50.2 % | 0.93 | OK |
| `effet:G4_REDRESSER` | 3800 | `VAL_2` | 45.6 % | 0.84 | OK |
| `effet:G6_COOL_OR_BACK` | 6225 | `REFROIDIR` | 75.9 % | 0.80 | OK |
| `effet:G7_DUEL_MOVE` | 6889 | `CIBLE_PARCELLE_OU_MACHINE` | 98.2 % | 0.13 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 9014 | `TUPLE_5` | 98.7 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 3817 | `VAL_1` | 38.6 % | 0.82 | OK |
| `effet:M1_FLIP_DUEL` | 2546 | `RETOURNER_TERRITOIRE` | 91.1 % | 0.43 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 15954 | `CIBLE_PARCELLE_OU_MACHINE` | 96.0 % | 0.24 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 13390 | `TUPLE_4` | 72.5 % | 0.85 | OK |
| `effet:R10_JUMP_BUG_RANK` | 246 | `VAL_0` | 38.6 % | 0.88 | OK |
| `effet:R2_SLIDE_REVE` | 2519 | `VAL_1` | 48.2 % | 0.75 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 395 | `POUSSEE` | 79.0 % | 0.74 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 409 | `VAL_0` | 27.6 % | 0.90 | OK |
| `effet:R5_JUMP_RANK` | 7154 | `VAL_0` | 23.5 % | 0.94 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 1186 | `TUPLE_2` | 93.0 % | 0.37 | ⚠️ FAUX DILEMME |
| `effet:R7_SLIDE_OR_ALTER` | 5246 | `ALTERER` | 94.2 % | 0.32 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 7949 | `ALTERER` | 98.7 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 3569 | `VAL_1` | 39.8 % | 0.78 | OK |
| `effet:R9_PRE_SLIDE` | 1747 | `VAL_0` | 36.0 % | 0.75 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.jsonl` (16 parties, 1104 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N3-HMI` | `TOUR_8_ATTEINT` | 8 | 3.0 % | 48 |
| `best_score` | `B2_OPEN` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 49 |
| `early_sommeil` | `B3` | `BASE` | `N3-HMO` | `TOUR_8_ATTEINT` | 8 | 87.9 % | 54 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-HEO` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 48 |
| `tour8_clutch` | `B0` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N3-HEI` | `REVE_RANG_1` | 7 | 78.8 % | 45 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HMOIR` | `TOUR_8_ATTEINT` | 8 | 45.5 % | 92 |
| `v65_curupira_rank1` | `B2` | `BASE` | `N6-HMERIO` | `TOUR_8_ATTEINT` | 8 | 83.3 % | 99 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N3-HMO` | `TOUR_8_ATTEINT` | 8 | 84.9 % | 52 |
| `v65_tapir_bourbier` | `B3` | `BASE` | `N4-HMIR` | `TOUR_8_ATTEINT` | 8 | 77.3 % | 70 |
| `v65_ratissage_rush` | `B2` | `BASE` | `N5-HMERI` | `TOUR_8_ATTEINT` | 8 | 52.7 % | 85 |
| `v65_void_strikes_p1` | `B2` | `BASE` | `N6-HMEORI` | `TOUR_8_ATTEINT` | 8 | 89.4 % | 118 |
| `collapse_worst` | `B0` | `BASE` | `N4-HROI` | `TOUR_8_ATTEINT` | 8 | 4.5 % | 64 |
| `best_score` | `B2_OPEN` | `BASE` | `N3-HER` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 58 |
| `early_sommeil` | `B2` | `BASE` | `N6-HMEIOR` | `TOUR_8_ATTEINT` | 8 | 93.9 % | 107 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-EOI` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 51 |

## 9. Récapitulatif de la suite orchestrée

| Étape | Parties | Survie | Alertes critiques | Alertes vigilance | Rapport |
|---|---:|---:|---:|---:|---|
| `01_referentiel_v74` | 1576 | 79.5 % | 0 | 3 | `docs/rapports/rapport_campagne_1_evaluation_v7_4__01_referentiel_v74.md` |
| `02_echelle_b0_b3_double_horizon` | 10244 | 70.8 % | 0 | 15 | `docs/rapports/rapport_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.md` |
| `03_agentivite_7_boussoles` | 394 | 79.8 % | 0 | 4 | `docs/rapports/rapport_campagne_1_evaluation_v7_4__03_agentivite_7_boussoles.md` |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.49 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 65.90 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 34.85 pts (FAIL · REJECTED) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 0.31 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 74.13 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 26.23 pts [32.95; 47.35] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 75.30 % / 6.67 % |
| Focus `M—H—I` (survie / Sommeil) | 72.73 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 20.62 % / 0.44 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 12.50 % / 0.00 % / 81.82 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.37 % (10.56% + 6.80%) |
| Taux de Ratissage (parties / tour moyen) | 20.05 % (T3.56) |
| Manipulations physiques (repère `< 537`) | 669.19 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.69 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | — (NA) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 28.12% / 0.62% / 81.86% |
| `4J` | 17.50% / 0.00% / 75.31% |
| `5J` | 17.88% / 0.35% / 79.22% |
| `6J` | 23.75% / 0.83% / 82.17% |
| `A=0` | 0.00% / 0.00% / 74.62% |
| `A=1` | 24.31% / 0.69% / 75.17% |
| `A=2` | 20.14% / 0.17% / 77.80% |
| `A=3` | 20.52% / 0.59% / 81.42% |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `394` sur `197` assises (`3152` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.65** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **42.2 %** | Moments sur rail unique : **54.3 %** | Choix cosmétiques : **4.1 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **2.79** orientations viables (`±0.16` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **47.7 %** | Sièges monorail (`1` voie) : **29.9 %** | Renouvellement des tuiles (Jaccard) : **8.3 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **65.5 %** des donnes (`±4.94 pts` IC95 ; vers Sommeil : **27.9 %**, vers Éveil : **53.8 %**) | Amplitude de bascule des canaux défensifs : **25.1 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+8.96 pts** (`±0.97 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **2.01 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 666 | 2.00 | 1.93 | **1.29** | 29.3 % | 68.5 % |
| Étape 2.1 — Pose du 1er Défenseur | 3517 | 11.82 | 3.83 | **1.42** | 35.1 % | 64.9 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 5119 | 25.16 | 4.22 | **1.88** | 50.4 % | 49.6 % |
| Étape 3.1 — Construction & Dépôt | 619 | 6.85 | 1.49 | **1.07** | 7.4 % | 84.9 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 2983 | 6.97 | 2.52 | **1.65** | 31.2 % | 58.9 % |
| Étape 4 — Nids & déploiement d'Insectes | 2240 | 6.84 | 2.51 | **1.81** | 64.2 % | 34.0 % |
| Étape 5 — Attaques & Piège d'accalmie | 418 | 15.36 | 2.35 | **1.45** | 34.7 % | 61.4 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 69 | 1.30 | **2.72** | 29.0 % | 9.4 % | 25.7 pts | 78.3 % | +8.79 pts |
| **Rivières** (`R`) | 60 | 1.75 | **3.22** | 33.3 % | 8.1 % | 22.6 pts | 60.0 % | +9.83 pts |
| **Oiseau** (`O`) | 63 | 2.01 | **2.73** | 22.2 % | 8.9 % | 25.7 pts | 65.1 % | +7.76 pts |
| **Humains** (`H`) | 67 | 1.51 | **2.61** | 31.3 % | 7.1 % | 24.8 pts | 61.2 % | +7.93 pts |
| **Entités** (`E`) | 68 | 1.48 | **2.81** | 26.5 % | 8.8 % | 24.8 pts | 66.2 % | +8.84 pts |
| **Insectes** (`I`) | 67 | 1.66 | **2.67** | 37.3 % | 7.5 % | 26.9 pts | 61.2 % | +10.64 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **79.3 %** | 43.9 % | 68.8 % | 10.7 % | 20.6 % | 11.9 % | 5.6 % | 36.4 % | 25.3 % | 15.2 % | 5.5 % | 4.3/5.8/1.6 |
| Parade & tenue de terrain | **78.4 %** | 35.0 % | 75.6 % | 8.6 % | 15.7 % | 14.1 % | 5.6 % | 35.8 % | 24.4 % | 14.5 % | 5.6 % | 4.4/5.9/1.6 |
| Pièges & embuscade | **79.0 %** | 38.3 % | 71.3 % | 11.4 % | 17.3 % | 12.8 % | 5.6 % | 36.5 % | 24.7 % | 15.3 % | 5.0 % | 4.3/5.8/1.6 |
| Sabotage & refroidissement | **79.9 %** | 45.7 % | 66.0 % | 9.4 % | 24.6 % | 11.4 % | 5.5 % | 38.7 % | 23.9 % | 15.4 % | 5.1 % | 4.4/5.8/1.6 |
| Rêves & Sommeil | **79.2 %** | 40.1 % | 77.2 % | 6.3 % | 16.5 % | 9.7 % | 5.2 % | 36.6 % | 29.2 % | 13.7 % | 5.7 % | 4.3/6.0/1.6 |
| Gardiens & Éveil | **78.4 %** | 36.0 % | 75.6 % | 9.1 % | 15.2 % | 12.7 % | 5.7 % | 37.2 % | 24.0 % | 14.9 % | 5.6 % | 4.3/5.8/1.6 |
| Repousse & Essaim | **79.3 %** | 39.6 % | 62.9 % | 9.9 % | 27.2 % | 11.7 % | 6.2 % | 35.9 % | 23.7 % | 16.6 % | 5.9 % | 4.4/5.7/1.6 |
| Référence passive (sans anticipation) | **75.3 %** | — | 80.7 % | 7.9 % | 11.4 % | 16.1 % | 5.6 % | 34.5 % | 23.0 % | 14.0 % | 6.8 % | 4.3/5.8/1.6 |
