# Rapport d'analyse — `audit_equilibrage_v6_5__01_assises_197_b0_b3`

- **Campagne** : `audit_equilibrage_v6_5__01_assises_197_b0_b3` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-29T00:43:57Z` | **Mode** : `4` | **Parties simulées** : `66 192`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_equilibrage_v6_5__01_assises_197_b0_b3.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_v6_5__01_assises_197_b0_b3.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (8.7 pts : 3J vs 6J).
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `tour_8` (+17.7 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `sommeil` (-16.3 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (28.0 pts : N3-HMI=51.3% vs N4-MRIO=79.4%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.56 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_BOUCLIER_LISIERE_5_3`) : Faux dilemme v6.4 `bouclier_lisiere_5_3` : UTILISER_BOUCLIER choisi 99.9 % (n=6344).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_PERCHOIR_1_1`) : Faux dilemme v6.4 `oiseau_perchoir_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.2 % (n=70346).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_HARPIE`) : Faux dilemme d'effet `G11_HARPIE` : FONDRE choisi 99.2 % (n=10242).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G12_F2_SLIDE_REVE`) : Faux dilemme d'effet `G12_F2_SLIDE_REVE` : GLISSER choisi 100.0 % (n=171).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G15_COLIBRI_DST`) : Faux dilemme d'effet `G15_COLIBRI_DST` : FORET choisi 100.0 % (n=445).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G2_ANACONDA`) : Faux dilemme d'effet `G2_ANACONDA` : EXIT_RATISSAGE choisi 96.2 % (n=52).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_ATELE`) : Faux dilemme d'effet `G3_ATELE` : TUPLE_5 choisi 99.2 % (n=5351).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F1_DRINK_BLUE_CROC`) : Faux dilemme d'effet `G5_F1_DRINK_BLUE_CROC` : TUPLE_4 choisi 98.7 % (n=740).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F2_DRINK_BLUE_PIEGE`) : Faux dilemme d'effet `G5_F2_DRINK_BLUE_PIEGE` : TUPLE_4 choisi 99.5 % (n=1454).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G8_BOTO`) : Faux dilemme d'effet `G8_BOTO` : SLIDE choisi 98.1 % (n=6082).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_EMBARQUER`) : Faux dilemme d'effet `M1_EMBARQUER` : TUPLE_3 choisi 99.3 % (n=29313).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_BIVOUAC_MARCHE`) : Faux dilemme d'effet `M3_BIVOUAC_MARCHE` : CIBLE_PARCELLE_OU_MACHINE choisi 94.7 % (n=54686).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_MELIPONES_RELEVER`) : Faux dilemme d'effet `M4_MELIPONES_RELEVER` : TUPLE_4 choisi 98.1 % (n=28580).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M5_FILAMENTS_ONIRIQUES`) : Faux dilemme d'effet `M5_FILAMENTS_ONIRIQUES` : ALTERER choisi 95.3 % (n=70368).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R10_SPECTRAL_ALTER`) : Faux dilemme d'effet `R10_SPECTRAL_ALTER` : ALTERER choisi 97.9 % (n=13917).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R1_ECHO_TAMBOUR`) : Faux dilemme d'effet `R1_ECHO_TAMBOUR` : PASSER_TAMBOUR choisi 94.5 % (n=813).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R2_FLEUVE_CHOICE`) : Faux dilemme d'effet `R2_FLEUVE_CHOICE` : ALTERER choisi 97.9 % (n=32417).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R3_CHAMANE_JAGUAR_BOND`) : Faux dilemme d'effet `R3_CHAMANE_JAGUAR_BOND` : JUMP choisi 95.2 % (n=52900).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R9_MAUDIRE_OU_SIFFLER`) : Faux dilemme d'effet `R9_MAUDIRE_OU_SIFFLER` : MAUDIRE choisi 93.1 % (n=43517).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 62.8 % |
| Queue basse CVaR20 | 35.4 % |
| Fin Tour 8 | 88.4 % |
| Fin Sommeil (Rêves rang 1) | 7.4 % |
| Fin Éveil (Gardiens A+1) | 4.2 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.75 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 15760 | 43.2 % | 21.0 % | 96.7 % | 3.3 % | 0.0 % | 0.0 % |
| `B1` | 15760 | 61.2 % | 43.5 % | 90.1 % | 3.0 % | 6.8 % | 0.0 % |
| `B2` | 15760 | 71.7 % | 56.9 % | 73.9 % | 18.3 % | 7.8 % | 0.0 % |
| `B2_OPEN` | 15760 | 72.8 % | 57.0 % | 92.4 % | 6.0 % | 1.6 % | 0.0 % |
| `B3` | 3152 | 74.3 % | 56.0 % | 91.6 % | 2.0 % | 6.4 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +2.54 pts (sur 197 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +17.7 pts, sommeil: -16.3 pts, eveil: -1.4 pts, effondrement: -0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N3-ERI` : B3=81.4 % vs B2=67.0 % (`+14.4 pts`)
  - `N3-HRI` : B3=78.0 % vs B2=65.1 % (`+12.9 pts`)
  - `N4-HMIO` : B3=75.7 % vs B2=62.9 % (`+12.8 pts`)
  - `N3-EOI` : B3=83.7 % vs B2=72.4 % (`+11.4 pts`)
  - `N3-HOI` : B3=73.9 % vs B2=62.7 % (`+11.2 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 6720 | 57.3 % | 27.1 % | 97.3 % | 0.9 % | 1.7 % | 0.0 % |
| 4J | 15120 | 60.4 % | 31.7 % | 95.2 % | 2.8 % | 2.0 % | 0.0 % |
| 5J | 24192 | 63.2 % | 36.6 % | 88.8 % | 7.2 % | 3.9 % | 0.0 % |
| 6J | 20160 | 66.0 % | 41.6 % | 80.0 % | 13.1 % | 7.0 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMI` | `N3-HMI` | 80 | 51.3 % | 0.0 % | 13.8 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 80 | 55.7 % | 3.8 % | 18.8 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 80 | 56.8 % | 0.0 % | 10.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 80 | 59.2 % | 10.0 % | 8.8 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 80 | 59.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOI` | `N3-HOI` | 80 | 60.7 % | 0.0 % | 5.0 % | 0.0 % |
| `N4-HEMI` | `N4-HEMI` | 80 | 61.0 % | 0.0 % | 21.2 % | 0.0 % |
| `N5-HORMI` | `N5-HMROI` | 80 | 61.7 % | 0.0 % | 25.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-MRIO` | `N4-MROI` | 80 | 79.4 % | 0.0 % | 1.2 % | 0.0 % |
| `N5-HEOIR` | `N5-HEROI` | 80 | 79.3 % | 12.5 % | 1.2 % | 0.0 % |
| `N4-ERIO` | `N4-EROI` | 80 | 78.5 % | 27.5 % | 1.2 % | 0.0 % |
| `N3-ROI` | `N3-ROI` | 80 | 78.5 % | 0.0 % | 3.8 % | 0.0 % |
| `N6-HEOMIR` | `N6-HEMROI` | 80 | 78.4 % | 23.8 % | 2.5 % | 0.0 % |
| `N6-HMERIO` | `N6-HEMROI` | 80 | 77.9 % | 71.2 % | 6.2 % | 0.0 % |
| `N6-HEORIM` | `N6-HEMROI` | 80 | 77.9 % | 3.8 % | 12.5 % | 0.0 % |
| `N6-HMEOIR` | `N6-HEMROI` | 80 | 77.9 % | 26.2 % | 12.5 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `bouclier_lisiere_5_3` | 6344 | `UTILISER_BOUCLIER` | 99.9 % | 0.01 | ⚠️ FAUX DILEMME |
| `chaman_2_1` | 414468 | `TAMBOUR` | 84.9 % | 0.61 | OK |
| `choix_case_gardien_3_1` | 266466 | `CASE_1` | 24.1 % | 0.96 | OK |
| `deploiement_nid_4_2` | 298597 | `BUG` | 55.9 % | 0.81 | OK |
| `enracinement_6_1` | 1596445 | `PASSER` | 80.4 % | 0.71 | OK |
| `mammifere_duel_2` | 268433 | `POSER_DUEL_DEFI` | 72.8 % | 0.84 | OK |
| `oiseau_de_1_3` | 280239 | `D1_PREMIER` | 51.7 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 280239 | `MAX_DE` | 72.0 % | 0.85 | OK |
| `oiseau_perchoir_1_1` | 70346 | `GARDE_SABOTAGE_ECAILLE` | 99.2 % | 0.07 | ⚠️ FAUX DILEMME |
| `oiseau_plume_2` | 859085 | `CHAUD` | 81.0 % | 0.70 | OK |
| `sabotage_cible_3_2` | 148022 | `REFROIDIR_ROUGE` | 61.5 % | 0.96 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 162366 | `M_PLUS_1` | 43.9 % | 0.95 | OK |
| `effet:G10_F1_MATAMATA` | 7707 | `ENVOUTER` | 68.9 % | 0.89 | OK |
| `effet:G11_HARPIE` | 10242 | `FONDRE` | 99.2 % | 0.07 | ⚠️ FAUX DILEMME |
| `effet:G12_F2_SLIDE_REVE` | 171 | `GLISSER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G12_IBIJAU` | 6599 | `CIBLE_PARCELLE_OU_MACHINE` | 62.8 % | 0.95 | OK |
| `effet:G14_POSE_PONTE` | 4218 | `VAL_2` | 48.8 % | 0.87 | OK |
| `effet:G15_COLIBRI_DST` | 445 | `FORET` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G15_COLIBRI_SRC` | 4697 | `PARCEL` | 59.0 % | 0.55 | OK |
| `effet:G1_F2_CROC_DUEL` | 2101 | `CROC_ONLY` | 50.6 % | 1.00 | OK |
| `effet:G2_ANACONDA` | 52 | `EXIT_RATISSAGE` | 96.2 % | 0.24 | ⚠️ FAUX DILEMME |
| `effet:G3_ATELE` | 5351 | `TUPLE_5` | 99.2 % | 0.07 | ⚠️ FAUX DILEMME |
| `effet:G4_FIRST_CRI` | 198 | `VAL_6` | 26.8 % | 0.91 | OK |
| `effet:G4_SECOND_CRI` | 196 | `FREE` | 70.4 % | 0.61 | OK |
| `effet:G5_F1_DRINK_BLUE_CROC` | 740 | `TUPLE_4` | 98.7 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | 1454 | `TUPLE_4` | 99.5 % | 0.04 | ⚠️ FAUX DILEMME |
| `effet:G6_CRI_DE_VAPEUR` | 4791 | `VAL_4` | 37.7 % | 0.92 | OK |
| `effet:G7_TAPIR` | 3970 | `FRAYER` | 81.1 % | 0.46 | OK |
| `effet:G8_BOTO` | 6082 | `SLIDE` | 98.1 % | 0.14 | ⚠️ FAUX DILEMME |
| `effet:M1_EMBARQUER` | 29313 | `TUPLE_3` | 99.3 % | 0.06 | ⚠️ FAUX DILEMME |
| `effet:M2_PROD_REPTILE` | 68427 | `SEMER_ECAILLE` | 85.0 % | 0.40 | OK |
| `effet:M2_SOLDATS_A_GLU` | 300 | `SOLDATS_A_GLU` | 82.7 % | 0.67 | OK |
| `effet:M3_BIVOUAC_MARCHE` | 54686 | `CIBLE_PARCELLE_OU_MACHINE` | 94.7 % | 0.30 | ⚠️ FAUX DILEMME |
| `effet:M3_FRONT_DE_RAID` | 15661 | `TUPLE_3` | 82.7 % | 0.67 | OK |
| `effet:M4_MELIPONES_RELEVER` | 28580 | `TUPLE_4` | 98.1 % | 0.13 | ⚠️ FAUX DILEMME |
| `effet:M5_FILAMENTS_ONIRIQUES` | 70368 | `ALTERER` | 95.3 % | 0.20 | ⚠️ FAUX DILEMME |
| `effet:R10_BRANCH` | 36707 | `ENVOL` | 61.4 % | 0.60 | OK |
| `effet:R10_ENVOL_BONUS` | 21638 | `ALTERER` | 83.6 % | 0.50 | OK |
| `effet:R10_SLIDE_REVE` | 16690 | `VAL_6` | 32.9 % | 0.88 | OK |
| `effet:R10_SPECTRAL_ALTER` | 13917 | `ALTERER` | 97.9 % | 0.14 | ⚠️ FAUX DILEMME |
| `effet:R1_ECHO_TAMBOUR` | 813 | `PASSER_TAMBOUR` | 94.5 % | 0.31 | ⚠️ FAUX DILEMME |
| `effet:R1_EXTRA_ETOUFFER` | 17 | `VAL_3` | 41.2 % | 0.89 | OK |
| `effet:R1_PULL_ENTITY` | 14063 | `VAL_9` | 30.4 % | 0.95 | OK |
| `effet:R2_FLEUVE_CHOICE` | 32417 | `ALTERER` | 97.9 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:R3_CHAMANE_JAGUAR_BOND` | 52900 | `JUMP` | 95.2 % | 0.20 | ⚠️ FAUX DILEMME |
| `effet:R4_PIROGUE` | 26850 | `RETOUR` | 51.4 % | 0.86 | OK |
| `effet:R5_CIEL_EAUX` | 23765 | `SWAP` | 64.1 % | 0.77 | OK |
| `effet:R6_CUEILLIR` | 6576 | `RESERVE` | 42.3 % | 0.97 | OK |
| `effet:R6_PIQURES` | 1615 | `VAL_2` | 20.7 % | 0.95 | OK |
| `effet:R8_ALTER_OR_COOL` | 75056 | `REFROIDIR` | 68.4 % | 0.61 | OK |
| `effet:R8_SLIDE_REVE` | 31640 | `VAL_5` | 32.5 % | 0.87 | OK |
| `effet:R9_MAUDIRE_OU_SIFFLER` | 43517 | `MAUDIRE` | 93.1 % | 0.27 | ⚠️ FAUX DILEMME |
| `effet:R9_SIFFLER_SECOND` | 445 | `SIFFLER` | 71.7 % | 0.86 | OK |
| `effet:R9_SIFFLER_SLIDE` | 565 | `VAL_5` | 26.2 % | 0.97 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_audit_equilibrage_v6_5__01_assises_197_b0_b3.jsonl` (20 parties, 1471 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N4-HEIM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 64 |
| `best_score` | `B1` | `BASE` | `N3-MRI` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 60 |
| `early_sommeil` | `B2` | `BASE` | `N6-HEOIMR` | `REVE_RANG_1` | 2 | 89.4 % | 27 |
| `eveil_success` | `B3` | `BASE` | `N5-HREOI` | `REVEIL_GARDIENS` | 5 | 90.9 % | 55 |
| `tour8_clutch` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 91 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N3-ERI` | `TOUR_8_ATTEINT` | 8 | 87.9 % | 50 |
| `v65_curupira_rank1` | `B1` | `BASE` | `N4-HMER` | `TOUR_8_ATTEINT` | 8 | 65.9 % | 89 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N4-HMRO` | `TOUR_8_ATTEINT` | 8 | 70.5 % | 73 |
| `v65_tapir_bourbier` | `B3` | `BASE` | `N5-HMIER` | `TOUR_8_ATTEINT` | 8 | 50.9 % | 81 |
| `v65_ratissage_rush` | `B2` | `BASE` | `N5-HMIER` | `TOUR_8_ATTEINT` | 8 | 43.6 % | 104 |
| `v65_void_strikes_p1` | `B2` | `BASE` | `N6-HOREMI` | `TOUR_8_ATTEINT` | 8 | 83.3 % | 117 |
| `collapse_worst` | `B0` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 3.0 % | 48 |
| `best_score` | `B3` | `BASE` | `N4-HORI` | `TOUR_8_ATTEINT` | 8 | 97.7 % | 83 |
| `early_sommeil` | `B0` | `BASE` | `N6-HRMEIO` | `REVE_RANG_1` | 2 | 84.9 % | 24 |
| `eveil_success` | `B3` | `BASE` | `N6-HRMEOI` | `REVEIL_GARDIENS` | 4 | 87.9 % | 55 |
| `tour8_clutch` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 88 |
| `v65_curupira_rank1` | `B2` | `BASE` | `N5-HREMO` | `TOUR_8_ATTEINT` | 8 | 78.2 % | 88 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N4-HRMO` | `TOUR_8_ATTEINT` | 8 | 61.4 % | 74 |
| `v65_tapir_bourbier` | `B2` | `BASE` | `N5-HMORI` | `TOUR_8_ATTEINT` | 8 | 80.0 % | 95 |
| `v65_ratissage_rush` | `B3` | `BASE` | `N6-HREIMO` | `TOUR_8_ATTEINT` | 8 | 59.1 % | 105 |

## 10. Mise en regard systématique `v6.5` vs référence archivée `v6.4`

### 10.1 Échelle des bots (`B0` → `B3`) : Survie globale, 4 parcelles intérieures (`2-2-3-3`), CVaR20 & Fins

| Bot | v6.4 Survie | v6.5 Globale (5p) | v6.5 4 Parc. Int. | Δ 4p vs v6.4 | CVaR20 v6.4 → v6.5 (4p) | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 40.9 % | 43.2 % | 39.9 % | -0.98 pts | 18.6 % → 21.0 % (16.6 %) | 3.0 % → 3.3 % | 0.0 % → 0.0 % |
| `B1` | 56.0 % | 61.2 % | 58.6 % | +2.59 pts | 37.8 % → 43.5 % (39.2 %) | 2.7 % → 3.0 % | 1.1 % → 6.8 % |
| `B2` | 67.5 % | 71.7 % | 69.5 % | +2.00 pts | 51.5 % → 56.9 % (53.3 %) | 18.1 % → 18.3 % | 2.8 % → 7.8 % |
| `B2_OPEN` | 69.8 % | 72.8 % | 70.5 % | +0.76 pts | 53.9 % → 57.0 % (53.1 %) | 5.3 % → 6.0 % | 0.3 % → 1.6 % |
| `B3` | 69.8 % | 74.3 % | 72.2 % | +2.38 pts | 50.3 % → 56.0 % (52.2 %) | 1.8 % → 2.0 % | 5.8 % → 6.4 % |

- **Audit `B3 vs B2` comparé** : écart `B3 - B2` = `+2.05 pts` (v6.4) → **`+2.54 pts` (v6.5)** | bascule Sommeil `B3 - B2` = `-16.25 pts` (v6.4) → **`-16.27 pts` (v6.5)** | bascule Éveil = `+3.05 pts` → **`-1.41 pts`**.

### 10.2 Écart `3J–6J` & Dispersion sur les 197 assises (`v6.5` vs `v6.4`)

| Table | v6.4 Survie | v6.5 Globale | v6.5 4p (tous bots) | v6.5 4p (B2) | CVaR20 v6.4 → v6.5 | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 55.2 % | 57.3 % | 54.1 % | 63.5 % | 26.5 % → 27.1 % | 0.9 % → 0.9 % | 0.8 % → 1.7 % |
| 4J | 55.9 % | 60.4 % | 57.6 % | 67.5 % | 28.5 % → 31.7 % | 2.8 % → 2.8 % | 0.9 % → 2.0 % |
| 5J | 59.3 % | 63.2 % | 60.7 % | 70.2 % | 33.3 % → 36.6 % | 6.9 % → 7.2 % | 1.1 % → 3.9 % |
| 6J | 62.5 % | 66.0 % | 63.7 % | 72.4 % | 39.0 % → 41.6 % | 12.3 % → 13.1 % | 1.9 % → 7.0 % |

- **Écart `6J - 3J`** : v6.4 = `+7.29 pts` → v6.5 globale = **`+8.72 pts`** (4 parcelles intérieures tous bots = `+9.65 pts`, `B2` 4 parcelles = `+8.83 pts`).

- **Dispersion 197 assises (`B2`)** : v6.4 = **31.31 pts** (`N3-HMI` 46.9 % → `N6-HMEOIR` 78.2 %) vs v6.5 = **28.04 pts** (`N3-HMI` 51.3 % → `N4-MRIO` 79.4 %).

### 10.3 Manipulations physiques / décisions, Ratissage & Économie des jetons Rouges fin Acte 1

| Indicateur | Référence `v6.4` | Audit `v6.5` | Écart |
|---|---:|---:|---:|
| Ratio manipulations / décisions (`fiddliness_ratio`) | 2.573 | 2.558 | -0.015 |
| Ratio global `ops_physiques / décisions` | 2.409 | 2.411 | 0.002 |
| Manipulations physiques / partie | 537.8 | 537.3 | -0.5 |
| Fréquence d'entrée en Ratissage (`B2`, % parties) | 25.52 % | 63.45 % | +37.93 pts |
| Entrées en Ratissage / partie (`B2`) | 0.357 | 1.071 | 0.714 |
| Tour moyen de 1re entrée en Ratissage (`B2`) | 4.21 (banc CRN) | 3.42 | -0.79 |
| Jetons Rouges plateau fin Acte 1 (`B2`) | 7.22 | 7.36 | 0.14 |
| Jetons Rouges / machine fin Acte 1 (`B2`) | 0.740 | 0.755 | 0.015 |
| Jetons Bleus Surchauffe plateau fin Acte 1 (`B2`) | 1.47 (banc CRN) | 0.86 | — |

### 10.4 Capteurs de terrain `v6.5` (`B2` : Curupira rang 1, Tapir, Duel entrée/sortie, Oiseau & anti-Ratissage)

| Périmètre (`B2`) | Parties | Survie 5p | Survie 4p | Ratissage % (T1er) | Marqueurs spécifiques `v6.5` |
|---|---:|---:|---:|---:|---|
| Tables avec `R7` Le Curupira (64 assises) | 5120 | 72.3 % | 70.3 % | 64.1 % (T3.40) | rang 1: 10.5% parties (0.20 t/p), renversements rang 1: 0.04/p (3.3%) |
| Tables avec `G7` Le Tapir (64 assises) | 5120 | 71.3 % | 69.1 % | 67.2 % (T3.40) | Bourbier blocages: 0.014/p (1.4% parties) |
| Tables avec `G12` L'Ibijau (64 assises) | 5120 | 73.9 % | 72.0 % | 58.4 % (T3.41) | vide=0.53/p, Sommeil=16.3%, Éveil=6.7% |
| Tables avec `G2` L'Anaconda vert (anti-Ratissage) | 5120 | 70.5 % | 68.3 % | 68.8 % (T3.43) | vide=0.54/p, Sommeil=12.8%, Éveil=11.6% |
| Tables avec `G9` Le Caïman noir (anti-Ratissage) | 5120 | 72.3 % | 70.1 % | 61.9 % (T3.35) | vide=0.36/p, Sommeil=31.0%, Éveil=7.6% |
| Tables avec `M` Mammifères (Duel) | 12800 | 71.4 % | 69.3 % | 65.6 % (T3.42) | Duel blocages entrée=0.278/p (22.0%), sortie=0.151/p |
| Tables AVEC Peuple Oiseau `O` | 12800 | 72.9 % | 70.9 % | 61.4 % (T3.46) | vide=0.55/p, Sommeil=19.9%, Éveil=8.1% |
| Tables SANS Peuple Oiseau `O` | 2960 | 66.4 % | 63.6 % | 72.4 % (T3.30) | vide=0.28/p, Sommeil=11.2%, Éveil=6.9% |

### 10.5 Vigilance Tuiles clés (`v6.5` vs `v6.4`) : Curupira, Tapir, Ibijau, Oiseau & Anti-Ratissage

| Groupe / Tuile | Δ Solo v6.4 → v6.5 | ΔΔ Solo | Δ Éco (LOO) v6.4 → v6.5 | ΔΔ Éco | `L_syn` v6.4 → v6.5 | p-Holm Éco v6.5 |
|---|---:|---:|---:|---:|---:|---:|
| `R7` | +5.10 pts → — | — | +3.53 pts → — | — | -1.57 pts → — | — |
| `G7` | +1.35 pts → — | — | -1.79 pts → — | — | -3.14 pts → — | — |
| `G12` | +0.59 pts → — | — | -0.33 pts → — | — | -0.92 pts → — | — |
| `G3` | +0.95 pts → — | — | -0.35 pts → — | — | -1.30 pts → — | — |
| `G4` | +0.78 pts → — | — | -0.30 pts → — | — | -1.09 pts → — | — |
| `G5` | +1.34 pts → — | — | -0.19 pts → — | — | -1.54 pts → — | — |
| `G6` | +2.22 pts → — | — | -0.39 pts → — | — | -2.61 pts → — | — |
| `G11` | +0.44 pts → — | — | -0.47 pts → — | — | -0.91 pts → — | — |
| `G15` | +4.74 pts → — | — | +1.41 pts → — | — | -3.33 pts → — | — |
| `R5` | +1.36 pts → — | — | -0.02 pts → — | — | -1.38 pts → — | — |
| `R9` | +5.38 pts → — | — | +2.57 pts → — | — | -2.80 pts → — | — |
| `M3` | +3.02 pts → — | — | +0.82 pts → — | — | -2.20 pts → — | — |
| `G2` | +0.71 pts → — | — | -0.46 pts → — | — | -1.17 pts → — | — |
| `G9` | +0.88 pts → — | — | -0.70 pts → — | — | -1.58 pts → — | — |

### 10.6 Micro-forks causaux comparés (`v6.4` → `v6.5`) & Nouveaux arbitrages atomiques `v6.5`

| Mécanique / Arbitrage | Ancres v6.5 | ΔV `v6.4` | ΔV `v6.5` (± IC95) | Écart `v6.5 - v6.4` |
|---|---:|---:|---:|---:|
| `2_1_b2_vs_b0` | 0 | -0.32 pts | — | — |
| `2_1_chaman_chosen_vs_alt` | 0 | +0.09 pts | — | — |
| `2_1_chaman_tambour_minus_chant` | 0 | +0.09 pts | — | — |
| `2_1_reve` | 0 | +0.22 pts | — | — |
| `2_2_gardien_pari` | 0 | -0.02 pts | — | — |
| `2_2_negociation` | 0 | +0.24 pts | — | — |
| `3_1_gardien_icone` | 0 | +0.31 pts | — | — |
| `4_1_pose_piege` | 0 | +1.09 pts | — | — |
| `6_1_enracinement` | 0 | +2.38 pts | — | — |
| `alteration` | 0 | +1.07 pts | — | — |
| `eveil_a_plus_1` | 0 | -2.65 pts | — | — |
| `furt_rive_piege` | 0 | +0.62 pts | — | — |
| `furt_rive_sabotage` | 0 | -0.89 pts | — | — |
| `furt_sentinelle` | 0 | -0.10 pts | — | — |

### 10.7 Crible d'Ockham différentiel (> 90 %) : 2 résorbé(s) · 2 apparu(s) · 17 persistant(s)

**✅ Faux dilemmes `v6.4` résorbés en `v6.5` (repassés < 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `effet:M2_SOLDATS_A_GLU` | `SOLDATS_A_GLU` (92.8 %, n=97) | `SOLDATS_A_GLU` (82.7 %, n=300) | -10.11 pts |
| `sabotage_cible_3_2` | `REFROIDIR_ROUGE` (93.7 %, n=85307) | `REFROIDIR_ROUGE` (61.5 %, n=148022) | -32.19 pts |

**🆕 Nouveaux faux dilemmes apparus en `v6.5` (≥ 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `effet:G2_ANACONDA` | `ETOUFFER_RECULER` (58.3 %, n=12) | `EXIT_RATISSAGE` (96.2 %, n=52) | +37.82 pts |
| `oiseau_perchoir_1_1` | — | `GARDE_SABOTAGE_ECAILLE` (99.2 %, n=70346) | — |

**🟠 Faux dilemmes persistants (`v6.4` & `v6.5` ≥ 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `bouclier_lisiere_5_3` | `UTILISER_BOUCLIER` (99.9 %, n=3968) | `UTILISER_BOUCLIER` (99.9 %, n=6344) | +0.02 pts |
| `effet:G11_HARPIE` | `FONDRE` (99.0 %, n=5948) | `FONDRE` (99.2 %, n=10242) | +0.12 pts |
| `effet:G12_F2_SLIDE_REVE` | `GLISSER` (100.0 %, n=77) | `GLISSER` (100.0 %, n=171) | +0.00 pts |
| `effet:G15_COLIBRI_DST` | `FORET` (100.0 %, n=249) | `FORET` (100.0 %, n=445) | +0.00 pts |
| `effet:G3_ATELE` | `TUPLE_5` (98.8 %, n=3144) | `TUPLE_5` (99.2 %, n=5351) | +0.39 pts |
| `effet:G5_F1_DRINK_BLUE_CROC` | `TUPLE_4` (99.5 %, n=412) | `TUPLE_4` (98.7 %, n=740) | -0.86 pts |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | `TUPLE_4` (99.0 %, n=776) | `TUPLE_4` (99.5 %, n=1454) | +0.55 pts |
| `effet:G8_BOTO` | `SLIDE` (99.0 %, n=3828) | `SLIDE` (98.1 %, n=6082) | -0.95 pts |
| `effet:M1_EMBARQUER` | `TUPLE_3` (99.2 %, n=18012) | `TUPLE_3` (99.3 %, n=29313) | +0.11 pts |
| `effet:M3_BIVOUAC_MARCHE` | `CIBLE_PARCELLE_OU_MACHINE` (94.3 %, n=38540) | `CIBLE_PARCELLE_OU_MACHINE` (94.7 %, n=54686) | +0.40 pts |
| `effet:M4_MELIPONES_RELEVER` | `TUPLE_4` (98.4 %, n=18377) | `TUPLE_4` (98.1 %, n=28580) | -0.23 pts |
| `effet:M5_FILAMENTS_ONIRIQUES` | `ALTERER` (95.7 %, n=50055) | `ALTERER` (95.3 %, n=70368) | -0.41 pts |
| `effet:R10_SPECTRAL_ALTER` | `ALTERER` (98.1 %, n=11042) | `ALTERER` (97.9 %, n=13917) | -0.16 pts |
| `effet:R1_ECHO_TAMBOUR` | `PASSER_TAMBOUR` (96.1 %, n=542) | `PASSER_TAMBOUR` (94.5 %, n=813) | -1.67 pts |
| `effet:R2_FLEUVE_CHOICE` | `ALTERER` (98.0 %, n=25165) | `ALTERER` (97.9 %, n=32417) | -0.06 pts |
| `effet:R3_CHAMANE_JAGUAR_BOND` | `JUMP` (94.5 %, n=44534) | `JUMP` (95.2 %, n=52900) | +0.69 pts |
| `effet:R9_MAUDIRE_OU_SIFFLER` | `MAUDIRE` (92.6 %, n=33343) | `MAUDIRE` (93.1 %, n=43517) | +0.52 pts |

### 10.8 Duos de lisière (`2×2`) & Moteurs / Rôles (`v6.4` → `v6.5`)

| Lisière `2×2` | Paire | `I_2x2` v6.4 | `I_2x2` v6.5 | Écart `v6.5 - v6.4` |
|---|---|---:|---:|---:|
| `E_I` | `R10`+`M5` | -4.25 pts | — | — |
| `H_E` | `R1`+`R2` | -1.15 pts | — | — |
| `H_I` | `R6`+`M4` | -1.12 pts | — | — |
| `M_E` | `G8`+`R7` | -0.61 pts | — | — |
| `M_H` | `G7`+`R3` | -2.05 pts | — | — |
| `M_I` | `G13`+`M1` | -0.41 pts | — | — |
| `M_O` | `G3`+`G4` | -0.98 pts | — | — |
| `M_R` | `G1`+`G2` | -1.29 pts | — | — |
| `O_E` | `G12`+`R9` | -1.30 pts | — | — |
| `O_H` | `G11`+`R5` | -0.89 pts | — | — |
| `O_I` | `G15`+`M3` | -1.70 pts | — | — |
| `R_E` | `G10`+`R8` | -2.80 pts | — | — |
| `R_H` | `G9`+`R4` | -0.77 pts | — | — |
| `R_I` | `G14`+`M2` | -4.29 pts | — | — |
| `R_O` | `G5`+`G6` | -0.52 pts | — | — |

| Moteur / Rôle | Δ Solo v6.4 → v6.5 | Δ Ablation v6.4 → v6.5 | Écart Ablation |
|---|---:|---:|---:|
| `ALTERATION_LOIS` | +9.17 pts → — | +3.97 pts → — | — |
| `DUEL_TERRAIN_THERMIQUE` | +2.25 pts → — | -0.69 pts → — | — |
| `ESSAIM_NIDS` | +8.83 pts → — | +2.31 pts → — | — |
| `MOTEUR_ALTERATION` | +11.59 pts → — | +6.40 pts → — | — |
| `MOTEUR_CHAMANES_ANNULATION` | +2.81 pts → — | -0.33 pts → — | — |
| `MOTEUR_DUEL_TERRAIN` | +3.22 pts → — | +0.42 pts → — | — |
| `MOTEUR_ESSAIM_NIDS` | +9.93 pts → — | +3.93 pts → — | — |
| `MOTEUR_PERCHOIR_REDEPLOIEMENT` | +5.73 pts → — | +2.06 pts → — | — |
| `MOTEUR_SOMMEIL_REGLETTE` | +14.40 pts → — | +7.36 pts → — | — |
| `MOTEUR_THERMIQUE_PIEGE_CROC` | +13.14 pts → — | +8.52 pts → — | — |
| `REDEPLOIEMENT_PERCHOIR_RELAIS` | +1.10 pts → — | -0.66 pts → — | — |
| `ROLE_AUTONOMIE_A0` | +5.52 pts → — | +2.46 pts → — | — |
| `ROLE_CATALYSEURS_EVEIL` | +5.19 pts → — | -0.61 pts → — | — |
| `ROLE_LEVIERS_REVE` | +10.06 pts → — | +4.66 pts → — | — |
| `ROLE_LOIS_PASSIVES` | +5.65 pts → — | +1.83 pts → — | — |
| `ROLE_SYNERGIES_ENRACINEMENT` | +3.45 pts → — | +1.19 pts → — | — |
| `ROLE_TWISTS_2K3` | +6.76 pts → — | +1.63 pts → — | — |
| `SOMMEIL_REVES` | +6.04 pts → — | +2.44 pts → — | — |
