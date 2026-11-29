# Rapport d'analyse — `audit_equilibrage_v6_5__05_micro_forks_causaux_v6_5`

- **Campagne** : `audit_equilibrage_v6_5__05_micro_forks_causaux_v6_5` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-29T01:30:20Z` | **Mode** : `4` | **Parties simulées** : `3 152`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_v6_5__05_micro_forks_causaux_v6_5.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.0 pts : 3J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (29.0 pts : N3-HMI=52.3% vs N4-ERIO=81.2%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.41 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_BOUCLIER_LISIERE_5_3`) : Faux dilemme v6.4 `bouclier_lisiere_5_3` : UTILISER_BOUCLIER choisi 100.0 % (n=730).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_PERCHOIR_1_1`) : Faux dilemme v6.4 `oiseau_perchoir_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=4113).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_HARPIE`) : Faux dilemme d'effet `G11_HARPIE` : FONDRE choisi 100.0 % (n=825).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G12_F2_SLIDE_REVE`) : Faux dilemme d'effet `G12_F2_SLIDE_REVE` : GLISSER choisi 100.0 % (n=29).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G15_COLIBRI_DST`) : Faux dilemme d'effet `G15_COLIBRI_DST` : FORET choisi 100.0 % (n=20).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_ATELE`) : Faux dilemme d'effet `G3_ATELE` : TUPLE_5 choisi 100.0 % (n=400).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F1_DRINK_BLUE_CROC`) : Faux dilemme d'effet `G5_F1_DRINK_BLUE_CROC` : TUPLE_4 choisi 100.0 % (n=58).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F2_DRINK_BLUE_PIEGE`) : Faux dilemme d'effet `G5_F2_DRINK_BLUE_PIEGE` : TUPLE_4 choisi 100.0 % (n=193).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G8_BOTO`) : Faux dilemme d'effet `G8_BOTO` : SLIDE choisi 100.0 % (n=597).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_EMBARQUER`) : Faux dilemme d'effet `M1_EMBARQUER` : TUPLE_3 choisi 100.0 % (n=2811).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M2_PROD_REPTILE`) : Faux dilemme d'effet `M2_PROD_REPTILE` : SEMER_ECAILLE choisi 99.6 % (n=3234).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_BIVOUAC_MARCHE`) : Faux dilemme d'effet `M3_BIVOUAC_MARCHE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=2479).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_FRONT_DE_RAID`) : Faux dilemme d'effet `M3_FRONT_DE_RAID` : TUPLE_3 choisi 93.1 % (n=708).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_MELIPONES_RELEVER`) : Faux dilemme d'effet `M4_MELIPONES_RELEVER` : TUPLE_4 choisi 99.1 % (n=2977).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M5_FILAMENTS_ONIRIQUES`) : Faux dilemme d'effet `M5_FILAMENTS_ONIRIQUES` : ALTERER choisi 99.8 % (n=4495).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R10_SPECTRAL_ALTER`) : Faux dilemme d'effet `R10_SPECTRAL_ALTER` : ALTERER choisi 100.0 % (n=808).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R1_ECHO_TAMBOUR`) : Faux dilemme d'effet `R1_ECHO_TAMBOUR` : PASSER_TAMBOUR choisi 100.0 % (n=95).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R2_FLEUVE_CHOICE`) : Faux dilemme d'effet `R2_FLEUVE_CHOICE` : ALTERER choisi 100.0 % (n=2275).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R3_CHAMANE_JAGUAR_BOND`) : Faux dilemme d'effet `R3_CHAMANE_JAGUAR_BOND` : JUMP choisi 96.4 % (n=4910).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R9_MAUDIRE_OU_SIFFLER`) : Faux dilemme d'effet `R9_MAUDIRE_OU_SIFFLER` : MAUDIRE choisi 99.7 % (n=3349).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 71.8 % |
| Queue basse CVaR20 | 56.9 % |
| Fin Tour 8 | 73.2 % |
| Fin Sommeil (Rêves rang 1) | 18.3 % |
| Fin Éveil (Gardiens A+1) | 8.5 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.39 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 3152 | 71.8 % | 56.9 % | 73.2 % | 18.3 % | 8.5 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 320 | 67.0 % | 46.4 % | 93.8 % | 3.4 % | 2.8 % | 0.0 % |
| 4J | 720 | 69.7 % | 54.2 % | 87.8 % | 6.9 % | 5.3 % | 0.0 % |
| 5J | 1152 | 72.5 % | 59.2 % | 72.5 % | 18.9 % | 8.6 % | 0.0 % |
| 6J | 960 | 74.0 % | 62.4 % | 56.4 % | 31.0 % | 12.6 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMI` | `N3-HMI` | 16 | 52.3 % | 0.0 % | 12.5 % | 0.0 % |
| `N3-HOI` | `N3-HOI` | 16 | 56.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 16 | 58.5 % | 0.0 % | 6.2 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 16 | 59.1 % | 0.0 % | 12.5 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 16 | 59.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 16 | 60.0 % | 6.2 % | 6.2 % | 0.0 % |
| `N4-HEMI` | `N4-HEMI` | 16 | 60.2 % | 6.2 % | 6.2 % | 0.0 % |
| `N3-EMI` | `N3-EMI` | 16 | 60.8 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-ERIO` | `N4-EROI` | 16 | 81.2 % | 25.0 % | 6.2 % | 0.0 % |
| `N3-ROI` | `N3-ROI` | 16 | 80.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-MRIO` | `N4-MROI` | 16 | 79.8 % | 0.0 % | 6.2 % | 0.0 % |
| `N6-HMEORI` | `N6-HEMROI` | 16 | 79.6 % | 6.2 % | 12.5 % | 0.0 % |
| `N6-HMERIO` | `N6-HEMROI` | 16 | 79.5 % | 56.2 % | 0.0 % | 0.0 % |
| `N4-MORI` | `N4-MROI` | 16 | 79.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMEOIR` | `N6-HEMROI` | 16 | 79.4 % | 37.5 % | 0.0 % | 0.0 % |
| `N6-HEMRIO` | `N6-HEMROI` | 16 | 78.9 % | 0.0 % | 12.5 % | 0.0 % |

## 6. Micro-forks causaux `v6.4 / v6.5` (appariés CRN)

| Mécanique / Décision | Ancres | ΔV moyen (survie) | ±IC95 | Écart-type |
|---|---:|---:|---:|---:|
| `2_1_b2_vs_b0` | 3152 | -0.10 pts | ±0.12 pts | 3.3 % |
| `2_1_reve` | 2880 | +0.34 pts | ±0.09 pts | 2.5 % |
| `2_2_negociation` | 3152 | +0.31 pts | ±0.07 pts | 2.0 % |
| `furt_rive_piege` | 1852 | +0.65 pts | ±0.16 pts | 3.5 % |
| `furt_rive_sabotage` | 3152 | -0.58 pts | ±0.14 pts | 4.1 % |
| `furt_sentinelle` | 443 | -0.10 pts | ±0.11 pts | 1.2 % |
| `4_1_pose_piege` | 1838 | +1.54 pts | ±0.14 pts | 3.0 % |
| `6_1_enracinement` | 1562 | +1.84 pts | ±0.12 pts | 2.4 % |
| `eveil_a_plus_1` | 1684 | -1.71 pts | ±0.20 pts | 4.1 % |
| `2_2_gardien_pari` | 3088 | +0.00 pts | ±0.12 pts | 3.3 % |
| `2_1_chaman_chosen_vs_alt` | 2431 | +0.14 pts | ±0.07 pts | 1.9 % |
| `2_1_chaman_tambour_minus_chant` | 2431 | +0.13 pts | ±0.07 pts | 1.9 % |
| `alteration` | 2505 | +1.10 pts | ±0.06 pts | 1.5 % |
| `3_1_gardien_icone` | 3136 | +0.12 pts | ±0.09 pts | 2.5 % |
| `v65_parade_derriere_charge_parry_minus_concede` | 2934 | +0.75 pts | ±0.14 pts | 3.9 % |
| `v65_parade_derriere_charge_chosen_vs_alt` | 2934 | +0.56 pts | ±0.14 pts | 3.9 % |
| `v65_sabotage_chosen_vs_alt` | 2366 | +0.12 pts | ±0.09 pts | 2.2 % |
| `v65_sabotage_refroidir_minus_reculer` | 2366 | -0.10 pts | ±0.09 pts | 2.2 % |
| `v65_oiseau_de_chosen_vs_alt` | 2558 | +0.35 pts | ±0.13 pts | 3.4 % |
| `v65_oiseau_de_libre_vs_min` | 2504 | +0.89 pts | ±0.14 pts | 3.5 % |
| `v65_oiseau_perchoir_vs_none` | 2560 | +0.00 pts | ±0.00 pts | 0.0 % |
| `v65_bug_devant_deviate_minus_pass` | 1634 | +0.19 pts | ±0.17 pts | 3.5 % |
| `v65_bug_devant_chosen_vs_alt` | 1634 | +0.34 pts | ±0.17 pts | 3.4 % |
| `v65_bug_any_vs_pass` | 1892 | +0.14 pts | ±0.15 pts | 3.3 % |
| `v65_duel_pose_defi` | 2257 | +0.14 pts | ±0.05 pts | 1.2 % |
| `v65_duel_territoire_tenu` | 1541 | -0.03 pts | ±0.05 pts | 1.0 % |
| `v65_reve_rang1_defend` | 602 | +1.08 pts | ±0.22 pts | 2.7 % |
| `v65_sommeil_marche_step2` | 2887 | +2.95 pts | ±0.15 pts | 4.1 % |
| `v65_sommeil_marche_delta_sommeil_prob` | 2887 | +5.49 pts | ±0.74 pts | 20.2 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `bouclier_lisiere_5_3` | 730 | `UTILISER_BOUCLIER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `chaman_2_1` | 18635 | `TAMBOUR` | 77.1 % | 0.78 | OK |
| `choix_case_gardien_3_1` | 14655 | `CASE_3` | 21.7 % | 0.97 | OK |
| `deploiement_nid_4_2` | 18795 | `FORET` | 53.0 % | 0.84 | OK |
| `enracinement_6_1` | 82058 | `PASSER` | 82.2 % | 0.68 | OK |
| `mammifere_duel_2` | 7958 | `POSER_DUEL_DEFI` | 86.2 % | 0.58 | OK |
| `oiseau_de_1_3` | 11894 | `D1_PREMIER` | 50.9 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 11894 | `MAX_DE` | 69.0 % | 0.89 | OK |
| `oiseau_perchoir_1_1` | 4113 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_plume_2` | 42158 | `CHAUD` | 77.6 % | 0.77 | OK |
| `sabotage_cible_3_2` | 8154 | `REFROIDIR_ROUGE` | 60.7 % | 0.97 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 5081 | `M_PLUS_1` | 48.0 % | 0.96 | OK |
| `effet:G10_F1_MATAMATA` | 587 | `ENVOUTER` | 66.8 % | 0.92 | OK |
| `effet:G11_HARPIE` | 825 | `FONDRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G12_F2_SLIDE_REVE` | 29 | `GLISSER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G12_IBIJAU` | 703 | `CIBLE_PARCELLE_OU_MACHINE` | 61.9 % | 0.96 | OK |
| `effet:G14_POSE_PONTE` | 365 | `VAL_2` | 49.0 % | 0.86 | OK |
| `effet:G15_COLIBRI_DST` | 20 | `FORET` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G15_COLIBRI_SRC` | 424 | `PARCEL` | 59.2 % | 0.57 | OK |
| `effet:G1_F2_CROC_DUEL` | 56 | `CROC_AND_DUEL` | 57.1 % | 0.99 | OK |
| `effet:G2_ANACONDA` | 10 | `EXIT_RATISSAGE` | 100.0 % | 0.00 | OK |
| `effet:G3_ATELE` | 400 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_FIRST_CRI` | 21 | `VAL_5` | 28.6 % | 0.93 | OK |
| `effet:G4_SECOND_CRI` | 17 | `FREE` | 70.6 % | 0.87 | OK |
| `effet:G5_F1_DRINK_BLUE_CROC` | 58 | `TUPLE_4` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | 193 | `TUPLE_4` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G6_CRI_DE_VAPEUR` | 323 | `VAL_5` | 38.4 % | 0.91 | OK |
| `effet:G7_TAPIR` | 280 | `FRAYER` | 77.9 % | 0.76 | OK |
| `effet:G8_BOTO` | 597 | `SLIDE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M1_EMBARQUER` | 2811 | `TUPLE_3` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M2_PROD_REPTILE` | 3234 | `SEMER_ECAILLE` | 99.6 % | 0.04 | ⚠️ FAUX DILEMME |
| `effet:M2_SOLDATS_A_GLU` | 17 | `SOLDATS_A_GLU` | 100.0 % | 0.00 | OK |
| `effet:M3_BIVOUAC_MARCHE` | 2479 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_FRONT_DE_RAID` | 708 | `TUPLE_3` | 93.1 % | 0.36 | ⚠️ FAUX DILEMME |
| `effet:M4_MELIPONES_RELEVER` | 2977 | `TUPLE_4` | 99.1 % | 0.07 | ⚠️ FAUX DILEMME |
| `effet:M5_FILAMENTS_ONIRIQUES` | 4495 | `ALTERER` | 99.8 % | 0.02 | ⚠️ FAUX DILEMME |
| `effet:R10_BRANCH` | 2750 | `ENVOL` | 70.4 % | 0.88 | OK |
| `effet:R10_ENVOL_BONUS` | 1832 | `ALTERER` | 87.3 % | 0.55 | OK |
| `effet:R10_SLIDE_REVE` | 1285 | `VAL_5` | 38.8 % | 0.98 | OK |
| `effet:R10_SPECTRAL_ALTER` | 808 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R1_ECHO_TAMBOUR` | 95 | `PASSER_TAMBOUR` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R1_EXTRA_ETOUFFER` | 1 | `VAL_1` | 100.0 % | 0.00 | OK |
| `effet:R1_PULL_ENTITY` | 1487 | `VAL_9` | 34.9 % | 0.94 | OK |
| `effet:R2_FLEUVE_CHOICE` | 2275 | `ALTERER` | 100.0 % | 0.01 | ⚠️ FAUX DILEMME |
| `effet:R3_CHAMANE_JAGUAR_BOND` | 4910 | `JUMP` | 96.4 % | 0.22 | ⚠️ FAUX DILEMME |
| `effet:R4_PIROGUE` | 1695 | `RETOUR` | 50.2 % | 1.00 | OK |
| `effet:R5_CIEL_EAUX` | 1779 | `SWAP` | 63.2 % | 0.95 | OK |
| `effet:R6_CUEILLIR` | 273 | `PARCEL` | 86.8 % | 0.56 | OK |
| `effet:R6_PIQURES` | 85 | `VAL_1` | 23.5 % | 0.96 | OK |
| `effet:R8_ALTER_OR_COOL` | 5029 | `REFROIDIR` | 75.0 % | 0.81 | OK |
| `effet:R8_SLIDE_REVE` | 1934 | `VAL_5` | 39.1 % | 0.98 | OK |
| `effet:R9_MAUDIRE_OU_SIFFLER` | 3349 | `MAUDIRE` | 99.7 % | 0.03 | ⚠️ FAUX DILEMME |
| `effet:R9_SIFFLER_SECOND` | 11 | `SIFFLER` | 100.0 % | 0.00 | OK |
| `effet:R9_SIFFLER_SLIDE` | 3 | `VAL_6` | 66.7 % | 0.92 | OK |

## 10. Mise en regard systématique `v6.5` vs référence archivée `v6.4`

### 10.1 Échelle des bots (`B0` → `B3`) : Survie globale, 4 parcelles intérieures (`2-2-3-3`), CVaR20 & Fins

| Bot | v6.4 Survie | v6.5 Globale (5p) | v6.5 4 Parc. Int. | Δ 4p vs v6.4 | CVaR20 v6.4 → v6.5 (4p) | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 67.5 % | 71.8 % | 69.7 % | +2.12 pts | 51.5 % → 56.9 % (53.3 %) | 18.1 % → 18.3 % | 2.8 % → 8.5 % |

### 10.2 Écart `3J–6J` & Dispersion sur les 197 assises (`v6.5` vs `v6.4`)

| Table | v6.4 Survie | v6.5 Globale | v6.5 4p (tous bots) | v6.5 4p (B2) | CVaR20 v6.4 → v6.5 | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 55.2 % | 67.0 % | 64.4 % | 64.4 % | 26.5 % → 46.4 % | 0.9 % → 3.4 % | 0.8 % → 2.8 % |
| 4J | 55.9 % | 69.7 % | 67.4 % | 67.4 % | 28.5 % → 54.2 % | 2.8 % → 6.9 % | 0.9 % → 5.3 % |
| 5J | 59.3 % | 72.5 % | 70.4 % | 70.4 % | 33.3 % → 59.2 % | 6.9 % → 18.9 % | 1.1 % → 8.6 % |
| 6J | 62.5 % | 74.0 % | 72.2 % | 72.2 % | 39.0 % → 62.4 % | 12.3 % → 31.0 % | 1.9 % → 12.6 % |

- **Écart `6J - 3J`** : v6.4 = `+7.29 pts` → v6.5 globale = **`+7.00 pts`** (4 parcelles intérieures tous bots = `+7.79 pts`, `B2` 4 parcelles = `+7.79 pts`).

- **Dispersion 197 assises (`B2`)** : v6.4 = **31.31 pts** (`N3-HMI` 46.9 % → `N6-HMEOIR` 78.2 %) vs v6.5 = **28.98 pts** (`N3-HMI` 52.3 % → `N4-ERIO` 81.2 %).

### 10.3 Manipulations physiques / décisions, Ratissage & Économie des jetons Rouges fin Acte 1

| Indicateur | Référence `v6.4` | Audit `v6.5` | Écart |
|---|---:|---:|---:|
| Ratio manipulations / décisions (`fiddliness_ratio`) | 2.573 | 2.408 | -0.165 |
| Ratio global `ops_physiques / décisions` | 2.409 | 2.321 | -0.088 |
| Manipulations physiques / partie | 537.8 | 533.7 | -4.1 |
| Fréquence d'entrée en Ratissage (`B2`, % parties) | 25.52 % | 63.55 % | +38.03 pts |
| Entrées en Ratissage / partie (`B2`) | 0.357 | 1.047 | 0.690 |
| Tour moyen de 1re entrée en Ratissage (`B2`) | 4.21 (banc CRN) | 3.42 | -0.79 |
| Jetons Rouges plateau fin Acte 1 (`B2`) | 7.22 | 7.37 | 0.15 |
| Jetons Rouges / machine fin Acte 1 (`B2`) | 0.740 | 0.756 | 0.015 |
| Jetons Bleus Surchauffe plateau fin Acte 1 (`B2`) | 1.47 (banc CRN) | 0.88 | — |

### 10.4 Capteurs de terrain `v6.5` (`B2` : Curupira rang 1, Tapir, Duel entrée/sortie, Oiseau & anti-Ratissage)

| Périmètre (`B2`) | Parties | Survie 5p | Survie 4p | Ratissage % (T1er) | Marqueurs spécifiques `v6.5` |
|---|---:|---:|---:|---:|---|
| Tables avec `R7` Le Curupira (64 assises) | 1024 | 72.3 % | 70.4 % | 64.4 % (T3.46) | rang 1: 9.7% parties (0.17 t/p), renversements rang 1: 0.03/p (2.6%) |
| Tables avec `G7` Le Tapir (64 assises) | 1024 | 71.3 % | 69.1 % | 67.8 % (T3.45) | Bourbier blocages: 0.015/p (1.3% parties) |
| Tables avec `G12` L'Ibijau (64 assises) | 1024 | 74.0 % | 72.2 % | 55.6 % (T3.38) | vide=0.52/p, Sommeil=17.9%, Éveil=7.0% |
| Tables avec `G2` L'Anaconda vert (anti-Ratissage) | 1024 | 70.8 % | 68.6 % | 68.4 % (T3.46) | vide=0.53/p, Sommeil=12.1%, Éveil=12.2% |
| Tables avec `G9` Le Caïman noir (anti-Ratissage) | 1024 | 72.0 % | 69.9 % | 62.6 % (T3.32) | vide=0.37/p, Sommeil=32.4%, Éveil=8.5% |
| Tables avec `M` Mammifères (Duel) | 2560 | 71.5 % | 69.5 % | 66.0 % (T3.44) | Duel blocages entrée=0.284/p (22.4%), sortie=0.157/p |
| Tables AVEC Peuple Oiseau `O` | 2560 | 73.0 % | 71.0 % | 61.4 % (T3.44) | vide=0.54/p, Sommeil=19.7%, Éveil=8.8% |
| Tables SANS Peuple Oiseau `O` | 592 | 66.5 % | 63.7 % | 73.0 % (T3.35) | vide=0.27/p, Sommeil=12.3%, Éveil=7.1% |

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
| `2_1_b2_vs_b0` | 3152 | -0.32 pts | -0.10 pts (±0.12) | +0.22 pts |
| `2_1_chaman_chosen_vs_alt` | 2431 | +0.09 pts | +0.14 pts (±0.07) | +0.05 pts |
| `2_1_chaman_tambour_minus_chant` | 2431 | +0.09 pts | +0.13 pts (±0.07) | +0.04 pts |
| `2_1_reve` | 2880 | +0.22 pts | +0.34 pts (±0.09) | +0.12 pts |
| `2_2_gardien_pari` | 3088 | -0.02 pts | +0.00 pts (±0.12) | +0.02 pts |
| `2_2_negociation` | 3152 | +0.24 pts | +0.31 pts (±0.07) | +0.07 pts |
| `3_1_gardien_icone` | 3136 | +0.31 pts | +0.12 pts (±0.09) | -0.18 pts |
| `4_1_pose_piege` | 1838 | +1.09 pts | +1.54 pts (±0.14) | +0.45 pts |
| `6_1_enracinement` | 1562 | +2.38 pts | +1.84 pts (±0.12) | -0.53 pts |
| `alteration` | 2505 | +1.07 pts | +1.10 pts (±0.06) | +0.02 pts |
| `eveil_a_plus_1` | 1684 | -2.65 pts | -1.71 pts (±0.20) | +0.95 pts |
| `furt_rive_piege` | 1852 | +0.62 pts | +0.65 pts (±0.16) | +0.03 pts |
| `furt_rive_sabotage` | 3152 | -0.89 pts | -0.58 pts (±0.14) | +0.31 pts |
| `furt_sentinelle` | 443 | -0.10 pts | -0.10 pts (±0.11) | -0.00 pts |
| 🆕 `v65_bug_any_vs_pass` | 1892 | — | +0.14 pts (±0.15) | — |
| 🆕 `v65_bug_devant_chosen_vs_alt` | 1634 | — | +0.34 pts (±0.17) | — |
| 🆕 `v65_bug_devant_deviate_minus_pass` | 1634 | — | +0.19 pts (±0.17) | — |
| 🆕 `v65_duel_pose_defi` | 2257 | — | +0.14 pts (±0.05) | — |
| 🆕 `v65_duel_territoire_tenu` | 1541 | — | -0.03 pts (±0.05) | — |
| 🆕 `v65_oiseau_de_chosen_vs_alt` | 2558 | — | +0.35 pts (±0.13) | — |
| 🆕 `v65_oiseau_de_libre_vs_min` | 2504 | — | +0.89 pts (±0.14) | — |
| 🆕 `v65_oiseau_perchoir_vs_none` | 2560 | — | +0.00 pts (±0.00) | — |
| 🆕 `v65_parade_derriere_charge_chosen_vs_alt` | 2934 | — | +0.56 pts (±0.14) | — |
| 🆕 `v65_parade_derriere_charge_parry_minus_concede` | 2934 | — | +0.75 pts (±0.14) | — |
| 🆕 `v65_reve_rang1_defend` | 602 | — | +1.08 pts (±0.22) | — |
| 🆕 `v65_sabotage_chosen_vs_alt` | 2366 | — | +0.12 pts (±0.09) | — |
| 🆕 `v65_sabotage_refroidir_minus_reculer` | 2366 | — | -0.10 pts (±0.09) | — |
| 🆕 `v65_sommeil_marche_delta_sommeil_prob` | 2887 | — | +5.49 pts (±0.74) | — |
| 🆕 `v65_sommeil_marche_step2` | 2887 | — | +2.95 pts (±0.15) | — |

> **Diagnostic Perchoir (`CHAUD`/`CALME`)** : en simulation `B2`, le signal de polarité du Perchoir produit `ΔV = +0.00 pts` (`SD = 0.0 %`) car les coéquipiers bots (`bots/belief_and_ticks.py`) n'ingèrent pas encore `obs.oiseau_plume` dans leur mise à jour de croyances en Étape 2.2 et les tuiles Oiseau testent la présence sur le rayon plutôt que la polarité `CHAUD`/`CALME`. À l'inverse, le **choix libre du dé** (`v65_oiseau_de_libre_vs_min`) est un levier causal massif et très précis (`+0.89 pts ± 0.14`, `n = 2 504`).

### 10.7 Crible d'Ockham différentiel (> 90 %) : 2 résorbé(s) · 3 apparu(s) · 17 persistant(s)

**✅ Faux dilemmes `v6.4` résorbés en `v6.5` (repassés < 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `effet:M2_SOLDATS_A_GLU` | `SOLDATS_A_GLU` (92.8 %, n=97) | `SOLDATS_A_GLU` (100.0 %, n=17) | +7.22 pts |
| `sabotage_cible_3_2` | `REFROIDIR_ROUGE` (93.7 %, n=85307) | `REFROIDIR_ROUGE` (60.7 %, n=8154) | -33.00 pts |

**🆕 Nouveaux faux dilemmes apparus en `v6.5` (≥ 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `effet:M2_PROD_REPTILE` | `SEMER_ECAILLE` (85.2 %, n=49436) | `SEMER_ECAILLE` (99.6 %, n=3234) | +14.38 pts |
| `effet:M3_FRONT_DE_RAID` | `TUPLE_3` (86.2 %, n=13270) | `TUPLE_3` (93.1 %, n=708) | +6.83 pts |
| `oiseau_perchoir_1_1` | — | `GARDE_SABOTAGE_ECAILLE` (100.0 %, n=4113) | — |

**🟠 Faux dilemmes persistants (`v6.4` & `v6.5` ≥ 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `bouclier_lisiere_5_3` | `UTILISER_BOUCLIER` (99.9 %, n=3968) | `UTILISER_BOUCLIER` (100.0 %, n=730) | +0.08 pts |
| `effet:G11_HARPIE` | `FONDRE` (99.0 %, n=5948) | `FONDRE` (100.0 %, n=825) | +0.96 pts |
| `effet:G12_F2_SLIDE_REVE` | `GLISSER` (100.0 %, n=77) | `GLISSER` (100.0 %, n=29) | +0.00 pts |
| `effet:G15_COLIBRI_DST` | `FORET` (100.0 %, n=249) | `FORET` (100.0 %, n=20) | +0.00 pts |
| `effet:G3_ATELE` | `TUPLE_5` (98.8 %, n=3144) | `TUPLE_5` (100.0 %, n=400) | +1.21 pts |
| `effet:G5_F1_DRINK_BLUE_CROC` | `TUPLE_4` (99.5 %, n=412) | `TUPLE_4` (100.0 %, n=58) | +0.49 pts |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | `TUPLE_4` (99.0 %, n=776) | `TUPLE_4` (100.0 %, n=193) | +1.03 pts |
| `effet:G8_BOTO` | `SLIDE` (99.0 %, n=3828) | `SLIDE` (100.0 %, n=597) | +0.99 pts |
| `effet:M1_EMBARQUER` | `TUPLE_3` (99.2 %, n=18012) | `TUPLE_3` (100.0 %, n=2811) | +0.80 pts |
| `effet:M3_BIVOUAC_MARCHE` | `CIBLE_PARCELLE_OU_MACHINE` (94.3 %, n=38540) | `CIBLE_PARCELLE_OU_MACHINE` (100.0 %, n=2479) | +5.67 pts |
| `effet:M4_MELIPONES_RELEVER` | `TUPLE_4` (98.4 %, n=18377) | `TUPLE_4` (99.1 %, n=2977) | +0.76 pts |
| `effet:M5_FILAMENTS_ONIRIQUES` | `ALTERER` (95.7 %, n=50055) | `ALTERER` (99.8 %, n=4495) | +4.06 pts |
| `effet:R10_SPECTRAL_ALTER` | `ALTERER` (98.1 %, n=11042) | `ALTERER` (100.0 %, n=808) | +1.90 pts |
| `effet:R1_ECHO_TAMBOUR` | `PASSER_TAMBOUR` (96.1 %, n=542) | `PASSER_TAMBOUR` (100.0 %, n=95) | +3.87 pts |
| `effet:R2_FLEUVE_CHOICE` | `ALTERER` (98.0 %, n=25165) | `ALTERER` (100.0 %, n=2275) | +1.99 pts |
| `effet:R3_CHAMANE_JAGUAR_BOND` | `JUMP` (94.5 %, n=44534) | `JUMP` (96.4 %, n=4910) | +1.86 pts |
| `effet:R9_MAUDIRE_OU_SIFFLER` | `MAUDIRE` (92.6 %, n=33343) | `MAUDIRE` (99.7 %, n=3349) | +7.11 pts |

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
