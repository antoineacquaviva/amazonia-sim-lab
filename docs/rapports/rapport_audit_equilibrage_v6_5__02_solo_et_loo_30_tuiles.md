# Rapport d'analyse — `audit_equilibrage_v6_5__02_solo_et_loo_30_tuiles`

- **Campagne** : `audit_equilibrage_v6_5__02_solo_et_loo_30_tuiles` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-29T00:57:40Z` | **Mode** : `4` | **Parties simulées** : `101 616`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_v6_5__02_solo_et_loo_30_tuiles.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.6 pts : 3J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (29.8 pts : N3-HMI=52.3% vs N3-ROI=82.1%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.47 > 1.8).
- **🟠 VIGILANCE** (`ANTISYNERGIE_G10`) : Anti-synergie sur G10 : levier synergique L_syn = -6.0 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_R4`) : Anti-synergie sur R4 : levier synergique L_syn = -4.1 pts.
- **🟠 VIGILANCE** (`SOLO_FORT_M2`) : Tuile M2 très dominante en solo (+11.4 pts vs ALL_NEUTRE).
- **🟠 VIGILANCE** (`ANTISYNERGIE_M2`) : Anti-synergie sur M2 : levier synergique L_syn = -5.9 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_M5`) : Anti-synergie sur M5 : levier synergique L_syn = -5.8 pts.
- **🟠 VIGILANCE** (`FAUX_DILEMME_BOUCLIER_LISIERE_5_3`) : Faux dilemme v6.4 `bouclier_lisiere_5_3` : UTILISER_BOUCLIER choisi 100.0 % (n=17558).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_PERCHOIR_1_1`) : Faux dilemme v6.4 `oiseau_perchoir_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=118243).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_HARPIE`) : Faux dilemme d'effet `G11_HARPIE` : FONDRE choisi 100.0 % (n=13151).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G12_F2_SLIDE_REVE`) : Faux dilemme d'effet `G12_F2_SLIDE_REVE` : GLISSER choisi 100.0 % (n=753).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G15_COLIBRI_DST`) : Faux dilemme d'effet `G15_COLIBRI_DST` : FORET choisi 100.0 % (n=425).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G2_ANACONDA`) : Faux dilemme d'effet `G2_ANACONDA` : EXIT_RATISSAGE choisi 100.0 % (n=105).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_ATELE`) : Faux dilemme d'effet `G3_ATELE` : TUPLE_5 choisi 100.0 % (n=6978).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F1_DRINK_BLUE_CROC`) : Faux dilemme d'effet `G5_F1_DRINK_BLUE_CROC` : TUPLE_4 choisi 99.7 % (n=1012).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F2_DRINK_BLUE_PIEGE`) : Faux dilemme d'effet `G5_F2_DRINK_BLUE_PIEGE` : TUPLE_4 choisi 100.0 % (n=3611).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G8_BOTO`) : Faux dilemme d'effet `G8_BOTO` : SLIDE choisi 100.0 % (n=10618).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_EMBARQUER`) : Faux dilemme d'effet `M1_EMBARQUER` : TUPLE_3 choisi 100.0 % (n=47875).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M2_PROD_REPTILE`) : Faux dilemme d'effet `M2_PROD_REPTILE` : SEMER_ECAILLE choisi 99.6 % (n=55834).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M2_SOLDATS_A_GLU`) : Faux dilemme d'effet `M2_SOLDATS_A_GLU` : SOLDATS_A_GLU choisi 100.0 % (n=166).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_BIVOUAC_MARCHE`) : Faux dilemme d'effet `M3_BIVOUAC_MARCHE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=49502).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_FRONT_DE_RAID`) : Faux dilemme d'effet `M3_FRONT_DE_RAID` : TUPLE_3 choisi 92.0 % (n=14831).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_MELIPONES_RELEVER`) : Faux dilemme d'effet `M4_MELIPONES_RELEVER` : TUPLE_4 choisi 99.1 % (n=52536).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M5_FILAMENTS_ONIRIQUES`) : Faux dilemme d'effet `M5_FILAMENTS_ONIRIQUES` : ALTERER choisi 100.0 % (n=77135).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R10_SPECTRAL_ALTER`) : Faux dilemme d'effet `R10_SPECTRAL_ALTER` : ALTERER choisi 100.0 % (n=14013).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R1_ECHO_TAMBOUR`) : Faux dilemme d'effet `R1_ECHO_TAMBOUR` : PASSER_TAMBOUR choisi 100.0 % (n=1552).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R2_FLEUVE_CHOICE`) : Faux dilemme d'effet `R2_FLEUVE_CHOICE` : ALTERER choisi 99.9 % (n=39062).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R3_CHAMANE_JAGUAR_BOND`) : Faux dilemme d'effet `R3_CHAMANE_JAGUAR_BOND` : JUMP choisi 96.8 % (n=77141).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R9_MAUDIRE_OU_SIFFLER`) : Faux dilemme d'effet `R9_MAUDIRE_OU_SIFFLER` : MAUDIRE choisi 99.8 % (n=54096).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R9_SIFFLER_SECOND`) : Faux dilemme d'effet `R9_SIFFLER_SECOND` : SIFFLER choisi 100.0 % (n=90).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 67.8 % |
| Queue basse CVaR20 | 51.8 % |
| Fin Tour 8 | 76.8 % |
| Fin Sommeil (Rêves rang 1) | 8.1 % |
| Fin Éveil (Gardiens A+1) | 15.2 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.38 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 101616 | 67.8 % | 51.8 % | 76.8 % | 8.1 % | 15.2 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 6720 | 63.2 % | 42.7 % | 94.5 % | 0.9 % | 4.6 % | 0.0 % |
| 4J | 19440 | 65.8 % | 48.3 % | 90.2 % | 2.7 % | 7.1 % | 0.0 % |
| 5J | 38016 | 67.8 % | 52.4 % | 78.0 % | 7.1 % | 14.9 % | 0.0 % |
| 6J | 37440 | 69.8 % | 56.2 % | 65.4 % | 13.1 % | 21.5 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMI` | `N3-HMI` | 24 | 52.3 % | 0.0 % | 20.8 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 24 | 53.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 24 | 54.8 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HEMI` | `N4-HEMI` | 24 | 58.9 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 24 | 59.1 % | 0.0 % | 16.7 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 24 | 59.3 % | 8.3 % | 4.2 % | 0.0 % |
| `N5-HERMI` | `N5-HEMRI` | 24 | 59.7 % | 4.2 % | 16.7 % | 0.0 % |
| `N5-HORMI` | `N5-HMROI` | 24 | 60.2 % | 0.0 % | 29.2 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ROI` | `N3-ROI` | 24 | 82.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-MRIO` | `N4-MROI` | 24 | 81.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMEOIR` | `N6-HEMROI` | 24 | 81.1 % | 25.0 % | 8.3 % | 0.0 % |
| `N5-HMEOR` | `N5-HEMRO` | 24 | 79.6 % | 29.2 % | 0.0 % | 0.0 % |
| `N6-HEOMIR` | `N6-HEMROI` | 24 | 79.5 % | 20.8 % | 0.0 % | 0.0 % |
| `N5-HEORI` | `N5-HEROI` | 24 | 78.9 % | 0.0 % | 12.5 % | 0.0 % |
| `N6-HMEIRO` | `N6-HEMROI` | 24 | 78.7 % | 20.8 % | 4.2 % | 0.0 % |
| `N5-HEOIR` | `N5-HEROI` | 24 | 78.3 % | 25.0 % | 0.0 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`SOLO_AND_ECOSYSTEM`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `M2` | +11.37 pts | [+10.6, +12.2] | +5.47 pts | [+4.7, +6.2] | -5.90 pts | 0.0000 |
| `R4` | +7.17 pts | [+6.4, +7.9] | +3.04 pts | [+2.4, +3.7] | -4.13 pts | 0.0000 |
| `R9` | +4.05 pts | [+3.6, +4.5] | +2.74 pts | [+2.2, +3.3] | -1.32 pts | 0.0000 |
| `R7` | +3.74 pts | [+3.3, +4.2] | +2.69 pts | [+2.1, +3.2] | -1.05 pts | 0.0000 |
| `R5` | +2.26 pts | [+1.9, +2.6] | -0.00 pts | [-0.5, +0.5] | -2.26 pts | 0.9983 |
| `G7` | +0.66 pts | [+0.1, +1.2] | -1.39 pts | [-1.8, -1.0] | -2.06 pts | 0.0000 |
| `M5` | +6.99 pts | [+6.4, +7.6] | +1.16 pts | [+0.7, +1.6] | -5.83 pts | 0.0001 |
| `R2` | +4.88 pts | [+4.4, +5.4] | +1.09 pts | [+0.6, +1.6] | -3.79 pts | 0.0020 |
| `G15` | +3.25 pts | [+2.6, +3.9] | +1.01 pts | [+0.7, +1.4] | -2.24 pts | 0.0000 |
| `R8` | +3.92 pts | [+3.4, +4.4] | +0.97 pts | [+0.3, +1.6] | -2.95 pts | 0.0609 |
| `R1` | +3.68 pts | [+3.3, +4.1] | +0.86 pts | [+0.4, +1.3] | -2.82 pts | 0.0086 |
| `G11` | +1.00 pts | [+0.5, +1.5] | -0.79 pts | [-1.1, -0.5] | -1.79 pts | 0.0000 |
| `M4` | -0.55 pts | [-1.1, -0.0] | -0.79 pts | [-1.1, -0.5] | -0.24 pts | 0.0001 |
| `G9` | +1.33 pts | [+0.8, +1.8] | -0.79 pts | [-1.1, -0.5] | -2.12 pts | 0.0000 |
| `R10` | +4.53 pts | [+4.0, +5.0] | +0.73 pts | [+0.3, +1.2] | -3.80 pts | 0.0424 |
| `G10` | +6.64 pts | [+5.9, +7.4] | +0.63 pts | [+0.2, +1.1] | -6.01 pts | 0.0566 |
| `R3` | +2.83 pts | [+2.5, +3.2] | +0.51 pts | [+0.1, +0.9] | -2.31 pts | 0.1689 |
| `M3` | +1.85 pts | [+1.3, +2.4] | +0.48 pts | [+0.2, +0.8] | -1.37 pts | 0.0164 |
| `G14` | +1.94 pts | [+1.4, +2.5] | -0.41 pts | [-0.6, -0.2] | -2.35 pts | 0.0236 |
| `G1` | +1.96 pts | [+1.4, +2.6] | -0.36 pts | [-0.7, +0.0] | -2.31 pts | 0.5949 |
| `G2` | +1.59 pts | [+1.0, +2.2] | -0.30 pts | [-0.6, -0.0] | -1.90 pts | 0.3507 |
| `G8` | +1.99 pts | [+1.5, +2.4] | -0.27 pts | [-0.5, -0.0] | -2.26 pts | 0.2289 |
| `G4` | +2.13 pts | [+1.8, +2.5] | -0.25 pts | [-0.5, -0.0] | -2.38 pts | 0.2338 |
| `R6` | +1.46 pts | [+1.2, +1.7] | -0.21 pts | [-0.5, +0.1] | -1.67 pts | 0.8197 |
| `M1` | +0.99 pts | [+0.5, +1.5] | +0.20 pts | [-0.2, +0.6] | -0.79 pts | 0.9648 |
| `G12` | +3.21 pts | [+2.9, +3.6] | -0.20 pts | [-0.4, +0.0] | -3.41 pts | 0.4955 |
| `G13` | +2.34 pts | [+2.0, +2.7] | -0.18 pts | [-0.4, +0.1] | -2.52 pts | 0.9648 |
| `G5` | +2.01 pts | [+1.4, +2.6] | +0.16 pts | [-0.1, +0.4] | -1.85 pts | 0.9648 |
| `G6` | +1.99 pts | [+1.4, +2.5] | -0.16 pts | [-0.4, +0.1] | -2.15 pts | 0.9648 |
| `G3` | +1.77 pts | [+1.3, +2.3] | -0.15 pts | [-0.4, +0.1] | -1.92 pts | 0.9648 |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `bouclier_lisiere_5_3` | 17558 | `UTILISER_BOUCLIER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `chaman_2_1` | 623985 | `TAMBOUR` | 80.8 % | 0.70 | OK |
| `choix_case_gardien_3_1` | 483018 | `CASE_1` | 23.0 % | 0.98 | OK |
| `deploiement_nid_4_2` | 716344 | `FORET` | 50.6 % | 0.83 | OK |
| `enracinement_6_1` | 2649931 | `PASSER` | 80.4 % | 0.71 | OK |
| `mammifere_duel_2` | 290423 | `POSER_DUEL_DEFI` | 89.4 % | 0.49 | OK |
| `oiseau_de_1_3` | 417838 | `D1_PREMIER` | 50.3 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 417838 | `MAX_DE` | 71.1 % | 0.87 | OK |
| `oiseau_perchoir_1_1` | 118243 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_plume_2` | 1362078 | `CHAUD` | 80.7 % | 0.71 | OK |
| `sabotage_cible_3_2` | 292701 | `REFROIDIR_ROUGE` | 66.1 % | 0.92 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 239517 | `M_PLUS_1` | 57.0 % | 0.89 | OK |
| `effet:G10_F1_MATAMATA` | 10903 | `ENVOUTER` | 72.1 % | 0.85 | OK |
| `effet:G11_HARPIE` | 13151 | `FONDRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G12_F2_SLIDE_REVE` | 753 | `GLISSER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G12_IBIJAU` | 16857 | `CIBLE_PARCELLE_OU_MACHINE` | 68.3 % | 0.90 | OK |
| `effet:G14_POSE_PONTE` | 6277 | `VAL_2` | 51.1 % | 0.85 | OK |
| `effet:G15_COLIBRI_DST` | 425 | `FORET` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G15_COLIBRI_SRC` | 7190 | `PARCEL` | 62.4 % | 0.57 | OK |
| `effet:G1_F2_CROC_DUEL` | 1085 | `CROC_ONLY` | 52.4 % | 1.00 | OK |
| `effet:G2_ANACONDA` | 105 | `EXIT_RATISSAGE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_ATELE` | 6978 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_FIRST_CRI` | 381 | `VAL_4` | 25.5 % | 0.92 | OK |
| `effet:G4_SECOND_CRI` | 376 | `FREE` | 83.0 % | 0.66 | OK |
| `effet:G5_F1_DRINK_BLUE_CROC` | 1012 | `TUPLE_4` | 99.7 % | 0.03 | ⚠️ FAUX DILEMME |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | 3611 | `TUPLE_4` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G6_CRI_DE_VAPEUR` | 6345 | `VAL_4` | 34.0 % | 0.95 | OK |
| `effet:G7_TAPIR` | 5390 | `FRAYER` | 80.9 % | 0.70 | OK |
| `effet:G8_BOTO` | 10618 | `SLIDE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M1_EMBARQUER` | 47875 | `TUPLE_3` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M2_PROD_REPTILE` | 55834 | `SEMER_ECAILLE` | 99.6 % | 0.04 | ⚠️ FAUX DILEMME |
| `effet:M2_SOLDATS_A_GLU` | 166 | `SOLDATS_A_GLU` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_BIVOUAC_MARCHE` | 49502 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_FRONT_DE_RAID` | 14831 | `TUPLE_3` | 92.0 % | 0.40 | ⚠️ FAUX DILEMME |
| `effet:M4_MELIPONES_RELEVER` | 52536 | `TUPLE_4` | 99.1 % | 0.07 | ⚠️ FAUX DILEMME |
| `effet:M5_FILAMENTS_ONIRIQUES` | 77135 | `ALTERER` | 100.0 % | 0.01 | ⚠️ FAUX DILEMME |
| `effet:R10_BRANCH` | 48441 | `ENVOL` | 71.0 % | 0.87 | OK |
| `effet:R10_ENVOL_BONUS` | 33175 | `ALTERER` | 88.2 % | 0.52 | OK |
| `effet:R10_SLIDE_REVE` | 22563 | `VAL_5` | 39.8 % | 0.97 | OK |
| `effet:R10_SPECTRAL_ALTER` | 14013 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R1_ECHO_TAMBOUR` | 1552 | `PASSER_TAMBOUR` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R1_EXTRA_ETOUFFER` | 3 | `VAL_1` | 66.7 % | 0.92 | OK |
| `effet:R1_PULL_ENTITY` | 20478 | `VAL_9` | 34.1 % | 0.96 | OK |
| `effet:R2_FLEUVE_CHOICE` | 39062 | `ALTERER` | 99.9 % | 0.01 | ⚠️ FAUX DILEMME |
| `effet:R3_CHAMANE_JAGUAR_BOND` | 77141 | `JUMP` | 96.8 % | 0.21 | ⚠️ FAUX DILEMME |
| `effet:R4_PIROGUE` | 29244 | `POUSSEE` | 53.1 % | 1.00 | OK |
| `effet:R5_CIEL_EAUX` | 29793 | `SWAP` | 66.5 % | 0.92 | OK |
| `effet:R6_CUEILLIR` | 6246 | `PARCEL` | 80.0 % | 0.72 | OK |
| `effet:R6_PIQURES` | 1394 | `VAL_1` | 19.0 % | 0.99 | OK |
| `effet:R8_ALTER_OR_COOL` | 79766 | `REFROIDIR` | 75.8 % | 0.80 | OK |
| `effet:R8_SLIDE_REVE` | 30599 | `VAL_5` | 39.5 % | 0.98 | OK |
| `effet:R9_MAUDIRE_OU_SIFFLER` | 54096 | `MAUDIRE` | 99.8 % | 0.02 | ⚠️ FAUX DILEMME |
| `effet:R9_SIFFLER_SECOND` | 90 | `SIFFLER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R9_SIFFLER_SLIDE` | 14 | `VAL_5` | 42.9 % | 0.98 | OK |

## 10. Mise en regard systématique `v6.5` vs référence archivée `v6.4`

### 10.1 Échelle des bots (`B0` → `B3`) : Survie globale, 4 parcelles intérieures (`2-2-3-3`), CVaR20 & Fins

| Bot | v6.4 Survie | v6.5 Globale (5p) | v6.5 4 Parc. Int. | Δ 4p vs v6.4 | CVaR20 v6.4 → v6.5 (4p) | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 67.5 % | 67.8 % | 69.5 % | +1.95 pts | 51.5 % → 51.8 % (52.7 %) | 18.1 % → 8.1 % | 2.8 % → 15.2 % |

### 10.2 Écart `3J–6J` & Dispersion sur les 197 assises (`v6.5` vs `v6.4`)

| Table | v6.4 Survie | v6.5 Globale | v6.5 4p (tous bots) | v6.5 4p (B2) | CVaR20 v6.4 → v6.5 | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 55.2 % | 63.2 % | 63.5 % | 63.5 % | 26.5 % → 42.7 % | 0.9 % → 0.9 % | 0.8 % → 4.6 % |
| 4J | 55.9 % | 65.8 % | 67.4 % | 67.4 % | 28.5 % → 48.3 % | 2.8 % → 2.7 % | 0.9 % → 7.1 % |
| 5J | 59.3 % | 67.8 % | 70.1 % | 70.1 % | 33.3 % → 52.4 % | 6.9 % → 7.1 % | 1.1 % → 14.9 % |
| 6J | 62.5 % | 69.8 % | 72.3 % | 72.3 % | 39.0 % → 56.2 % | 12.3 % → 13.1 % | 1.9 % → 21.5 % |

- **Écart `6J - 3J`** : v6.4 = `+7.29 pts` → v6.5 globale = **`+6.58 pts`** (4 parcelles intérieures tous bots = `+8.76 pts`, `B2` 4 parcelles = `+8.76 pts`).

- **Dispersion 197 assises (`B2`)** : v6.4 = **31.31 pts** (`N3-HMI` 46.9 % → `N6-HMEOIR` 78.2 %) vs v6.5 = **29.8 pts** (`N3-HMI` 52.3 % → `N3-ROI` 82.1 %).

### 10.3 Manipulations physiques / décisions, Ratissage & Économie des jetons Rouges fin Acte 1

| Indicateur | Référence `v6.4` | Audit `v6.5` | Écart |
|---|---:|---:|---:|
| Ratio manipulations / décisions (`fiddliness_ratio`) | 2.573 | 2.467 | -0.106 |
| Ratio global `ops_physiques / décisions` | 2.409 | 2.377 | -0.032 |
| Manipulations physiques / partie | 537.8 | 541.7 | 3.9 |
| Fréquence d'entrée en Ratissage (`B2`, % parties) | 25.52 % | 61.74 % | +36.22 pts |
| Entrées en Ratissage / partie (`B2`) | 0.357 | 1.029 | 0.671 |
| Tour moyen de 1re entrée en Ratissage (`B2`) | 4.21 (banc CRN) | 3.42 | -0.79 |
| Jetons Rouges plateau fin Acte 1 (`B2`) | 7.22 | 7.39 | 0.17 |
| Jetons Rouges / machine fin Acte 1 (`B2`) | 0.740 | 0.758 | 0.018 |
| Jetons Bleus Surchauffe plateau fin Acte 1 (`B2`) | 1.47 (banc CRN) | 0.87 | — |

### 10.4 Capteurs de terrain `v6.5` (`B2` : Curupira rang 1, Tapir, Duel entrée/sortie, Oiseau & anti-Ratissage)

| Périmètre (`B2`) | Parties | Survie 5p | Survie 4p | Ratissage % (T1er) | Marqueurs spécifiques `v6.5` |
|---|---:|---:|---:|---:|---|
| Tables avec `R7` Le Curupira (64 assises) | 1536 | 72.2 % | 70.2 % | 61.2 % (T3.40) | rang 1: 10.8% parties (0.20 t/p), renversements rang 1: 0.04/p (2.9%) |
| Tables avec `G7` Le Tapir (64 assises) | 1536 | 71.1 % | 68.8 % | 66.1 % (T3.40) | Bourbier blocages: 0.015/p (1.4% parties) |
| Tables avec `G12` L'Ibijau (64 assises) | 1536 | 73.8 % | 71.9 % | 56.2 % (T3.35) | vide=0.51/p, Sommeil=18.2%, Éveil=6.5% |
| Tables avec `G2` L'Anaconda vert (anti-Ratissage) | 1536 | 70.5 % | 68.2 % | 66.7 % (T3.55) | vide=0.51/p, Sommeil=12.2%, Éveil=11.5% |
| Tables avec `G9` Le Caïman noir (anti-Ratissage) | 1536 | 72.5 % | 70.3 % | 59.6 % (T3.40) | vide=0.36/p, Sommeil=31.6%, Éveil=6.9% |
| Tables avec `M` Mammifères (Duel) | 3840 | 71.4 % | 69.3 % | 63.5 % (T3.43) | Duel blocages entrée=0.282/p (22.2%), sortie=0.153/p |
| Tables AVEC Peuple Oiseau `O` | 3840 | 73.0 % | 71.0 % | 59.6 % (T3.44) | vide=0.53/p, Sommeil=21.0%, Éveil=8.0% |
| Tables SANS Peuple Oiseau `O` | 888 | 65.8 % | 62.9 % | 71.1 % (T3.35) | vide=0.28/p, Sommeil=9.6%, Éveil=7.9% |

### 10.5 Vigilance Tuiles clés (`v6.5` vs `v6.4`) : Curupira, Tapir, Ibijau, Oiseau & Anti-Ratissage

| Groupe / Tuile | Δ Solo v6.4 → v6.5 | ΔΔ Solo | Δ Éco (LOO) v6.4 → v6.5 | ΔΔ Éco | `L_syn` v6.4 → v6.5 | p-Holm Éco v6.5 |
|---|---:|---:|---:|---:|---:|---:|
| `R7` | +5.10 pts → +3.74 pts | -1.35 pts | +3.53 pts → +2.69 pts | -0.83 pts | -1.57 pts → -1.05 pts | 0.0000 |
| `G7` | +1.35 pts → +0.66 pts | -0.69 pts | -1.79 pts → -1.39 pts | +0.40 pts | -3.14 pts → -2.06 pts | 0.0000 |
| `G12` | +0.59 pts → +3.21 pts | +2.62 pts | -0.33 pts → -0.20 pts | +0.13 pts | -0.92 pts → -3.41 pts | 0.4955 |
| `G3` | +0.95 pts → +1.77 pts | +0.82 pts | -0.35 pts → -0.15 pts | +0.20 pts | -1.30 pts → -1.92 pts | 0.9648 |
| `G4` | +0.78 pts → +2.13 pts | +1.35 pts | -0.30 pts → -0.25 pts | +0.05 pts | -1.09 pts → -2.38 pts | 0.2338 |
| `G5` | +1.34 pts → +2.01 pts | +0.67 pts | -0.19 pts → +0.16 pts | +0.36 pts | -1.54 pts → -1.85 pts | 0.9648 |
| `G6` | +2.22 pts → +1.99 pts | -0.24 pts | -0.39 pts → -0.16 pts | +0.22 pts | -2.61 pts → -2.15 pts | 0.9648 |
| `G11` | +0.44 pts → +1.00 pts | +0.55 pts | -0.47 pts → -0.79 pts | -0.32 pts | -0.91 pts → -1.79 pts | 0.0000 |
| `G15` | +4.74 pts → +3.25 pts | -1.49 pts | +1.41 pts → +1.01 pts | -0.39 pts | -3.33 pts → -2.24 pts | 0.0000 |
| `R5` | +1.36 pts → +2.26 pts | +0.90 pts | -0.02 pts → -0.00 pts | +0.02 pts | -1.38 pts → -2.26 pts | 0.9983 |
| `R9` | +5.38 pts → +4.05 pts | -1.32 pts | +2.57 pts → +2.74 pts | +0.17 pts | -2.80 pts → -1.32 pts | 0.0000 |
| `M3` | +3.02 pts → +1.85 pts | -1.17 pts | +0.82 pts → +0.48 pts | -0.34 pts | -2.20 pts → -1.37 pts | 0.0164 |
| `G2` | +0.71 pts → +1.59 pts | +0.89 pts | -0.46 pts → -0.30 pts | +0.16 pts | -1.17 pts → -1.90 pts | 0.3507 |
| `G9` | +0.88 pts → +1.33 pts | +0.45 pts | -0.70 pts → -0.79 pts | -0.09 pts | -1.58 pts → -2.12 pts | 0.0000 |

#### Principaux mouvements `Δ Éco (LOO)` entre `v6.4` et `v6.5` (30 tuiles)

| Tuile | Δ Solo v6.4 → v6.5 | Δ Éco v6.4 → v6.5 | Écart `ΔΔ Éco` | `L_syn` v6.4 → v6.5 |
|---|---:|---:|---:|---:|
| `M5` | +9.13 pts → +6.99 pts | -0.24 pts → +1.16 pts | **+1.40 pts** | -9.37 pts → -5.83 pts |
| `M1` | +1.07 pts → +0.99 pts | -0.77 pts → +0.20 pts | **+0.97 pts** | -1.84 pts → -0.79 pts |
| `R7` | +5.10 pts → +3.74 pts | +3.53 pts → +2.69 pts | **-0.83 pts** | -1.57 pts → -1.05 pts |
| `R10` | +7.80 pts → +4.53 pts | +1.34 pts → +0.73 pts | **-0.61 pts** | -6.46 pts → -3.80 pts |
| `R4` | +9.73 pts → +7.17 pts | +3.60 pts → +3.04 pts | **-0.56 pts** | -6.13 pts → -4.13 pts |
| `G14` | +3.90 pts → +1.94 pts | -0.95 pts → -0.41 pts | **+0.55 pts** | -4.85 pts → -2.35 pts |
| `G1` | +3.54 pts → +1.96 pts | -0.78 pts → -0.36 pts | **+0.43 pts** | -4.32 pts → -2.31 pts |
| `G7` | +1.35 pts → +0.66 pts | -1.79 pts → -1.39 pts | **+0.40 pts** | -3.14 pts → -2.06 pts |
| `G15` | +4.74 pts → +3.25 pts | +1.41 pts → +1.01 pts | **-0.39 pts** | -3.33 pts → -2.24 pts |
| `G13` | +0.82 pts → +2.34 pts | -0.56 pts → -0.18 pts | **+0.38 pts** | -1.37 pts → -2.52 pts |
| `G5` | +1.34 pts → +2.01 pts | -0.19 pts → +0.16 pts | **+0.36 pts** | -1.54 pts → -1.85 pts |
| `M2` | +16.94 pts → +11.37 pts | +5.83 pts → +5.47 pts | **-0.36 pts** | -11.11 pts → -5.90 pts |
| `M3` | +3.02 pts → +1.85 pts | +0.82 pts → +0.48 pts | **-0.34 pts** | -2.20 pts → -1.37 pts |
| `R2` | +4.21 pts → +4.88 pts | +1.42 pts → +1.09 pts | **-0.33 pts** | -2.79 pts → -3.79 pts |
| `G11` | +0.44 pts → +1.00 pts | -0.47 pts → -0.79 pts | **-0.32 pts** | -0.91 pts → -1.79 pts |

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

### 10.7 Crible d'Ockham différentiel (> 90 %) : 1 résorbé(s) · 5 apparu(s) · 18 persistant(s)

**✅ Faux dilemmes `v6.4` résorbés en `v6.5` (repassés < 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `sabotage_cible_3_2` | `REFROIDIR_ROUGE` (93.7 %, n=85307) | `REFROIDIR_ROUGE` (66.1 %, n=292701) | -27.59 pts |

**🆕 Nouveaux faux dilemmes apparus en `v6.5` (≥ 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `effet:G2_ANACONDA` | `ETOUFFER_RECULER` (58.3 %, n=12) | `EXIT_RATISSAGE` (100.0 %, n=105) | +41.67 pts |
| `effet:M2_PROD_REPTILE` | `SEMER_ECAILLE` (85.2 %, n=49436) | `SEMER_ECAILLE` (99.6 %, n=55834) | +14.44 pts |
| `effet:M3_FRONT_DE_RAID` | `TUPLE_3` (86.2 %, n=13270) | `TUPLE_3` (92.0 %, n=14831) | +5.74 pts |
| `effet:R9_SIFFLER_SECOND` | `SIFFLER` (67.4 %, n=423) | `SIFFLER` (100.0 %, n=90) | +32.62 pts |
| `oiseau_perchoir_1_1` | — | `GARDE_SABOTAGE_ECAILLE` (100.0 %, n=118243) | — |

**🟠 Faux dilemmes persistants (`v6.4` & `v6.5` ≥ 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `bouclier_lisiere_5_3` | `UTILISER_BOUCLIER` (99.9 %, n=3968) | `UTILISER_BOUCLIER` (100.0 %, n=17558) | +0.08 pts |
| `effet:G11_HARPIE` | `FONDRE` (99.0 %, n=5948) | `FONDRE` (100.0 %, n=13151) | +0.96 pts |
| `effet:G12_F2_SLIDE_REVE` | `GLISSER` (100.0 %, n=77) | `GLISSER` (100.0 %, n=753) | +0.00 pts |
| `effet:G15_COLIBRI_DST` | `FORET` (100.0 %, n=249) | `FORET` (100.0 %, n=425) | +0.00 pts |
| `effet:G3_ATELE` | `TUPLE_5` (98.8 %, n=3144) | `TUPLE_5` (100.0 %, n=6978) | +1.21 pts |
| `effet:G5_F1_DRINK_BLUE_CROC` | `TUPLE_4` (99.5 %, n=412) | `TUPLE_4` (99.7 %, n=1012) | +0.19 pts |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | `TUPLE_4` (99.0 %, n=776) | `TUPLE_4` (100.0 %, n=3611) | +1.03 pts |
| `effet:G8_BOTO` | `SLIDE` (99.0 %, n=3828) | `SLIDE` (100.0 %, n=10618) | +0.99 pts |
| `effet:M1_EMBARQUER` | `TUPLE_3` (99.2 %, n=18012) | `TUPLE_3` (100.0 %, n=47875) | +0.80 pts |
| `effet:M2_SOLDATS_A_GLU` | `SOLDATS_A_GLU` (92.8 %, n=97) | `SOLDATS_A_GLU` (100.0 %, n=166) | +7.22 pts |
| `effet:M3_BIVOUAC_MARCHE` | `CIBLE_PARCELLE_OU_MACHINE` (94.3 %, n=38540) | `CIBLE_PARCELLE_OU_MACHINE` (100.0 %, n=49502) | +5.67 pts |
| `effet:M4_MELIPONES_RELEVER` | `TUPLE_4` (98.4 %, n=18377) | `TUPLE_4` (99.1 %, n=52536) | +0.72 pts |
| `effet:M5_FILAMENTS_ONIRIQUES` | `ALTERER` (95.7 %, n=50055) | `ALTERER` (100.0 %, n=77135) | +4.22 pts |
| `effet:R10_SPECTRAL_ALTER` | `ALTERER` (98.1 %, n=11042) | `ALTERER` (100.0 %, n=14013) | +1.90 pts |
| `effet:R1_ECHO_TAMBOUR` | `PASSER_TAMBOUR` (96.1 %, n=542) | `PASSER_TAMBOUR` (100.0 %, n=1552) | +3.87 pts |
| `effet:R2_FLEUVE_CHOICE` | `ALTERER` (98.0 %, n=25165) | `ALTERER` (99.9 %, n=39062) | +1.95 pts |
| `effet:R3_CHAMANE_JAGUAR_BOND` | `JUMP` (94.5 %, n=44534) | `JUMP` (96.8 %, n=77141) | +2.27 pts |
| `effet:R9_MAUDIRE_OU_SIFFLER` | `MAUDIRE` (92.6 %, n=33343) | `MAUDIRE` (99.8 %, n=54096) | +7.27 pts |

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
