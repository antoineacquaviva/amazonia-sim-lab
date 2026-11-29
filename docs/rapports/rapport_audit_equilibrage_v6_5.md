# Rapport d'analyse — `audit_equilibrage_v6_5`

- **Campagne** : `audit_equilibrage_v6_5` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-29T01:30:22Z` | **Mode** : `4` | **Parties simulées** : `334 640`
- **Tables** : `SUITE_MULTI_ETAPES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_equilibrage_v6_5__01_assises_197_b0_b3.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_v6_5.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : [01_assises_197_b0_b3] Écart inter-tailles modéré (8.7 pts : 3J vs 6J).
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : [01_assises_197_b0_b3] B3 MCTS décale fortement la fin `tour_8` (+17.7 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : [01_assises_197_b0_b3] Dispersion forte sur les assises (28.0 pts : N3-HMI=51.3% vs N4-MRIO=79.4%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : [01_assises_197_b0_b3] Ratio manipulation/décision élevé (2.56 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_BOUCLIER_LISIERE_5_3`) : [01_assises_197_b0_b3] Faux dilemme v6.4 `bouclier_lisiere_5_3` : UTILISER_BOUCLIER choisi 99.9 % (n=6344).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_PERCHOIR_1_1`) : [01_assises_197_b0_b3] Faux dilemme v6.4 `oiseau_perchoir_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.2 % (n=70346).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_HARPIE`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G11_HARPIE` : FONDRE choisi 99.2 % (n=10242).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G12_F2_SLIDE_REVE`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G12_F2_SLIDE_REVE` : GLISSER choisi 100.0 % (n=171).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G15_COLIBRI_DST`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G15_COLIBRI_DST` : FORET choisi 100.0 % (n=445).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G2_ANACONDA`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G2_ANACONDA` : EXIT_RATISSAGE choisi 96.2 % (n=52).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_ATELE`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G3_ATELE` : TUPLE_5 choisi 99.2 % (n=5351).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F1_DRINK_BLUE_CROC`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G5_F1_DRINK_BLUE_CROC` : TUPLE_4 choisi 98.7 % (n=740).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G5_F2_DRINK_BLUE_PIEGE`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G5_F2_DRINK_BLUE_PIEGE` : TUPLE_4 choisi 99.5 % (n=1454).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G8_BOTO`) : [01_assises_197_b0_b3] Faux dilemme d'effet `G8_BOTO` : SLIDE choisi 98.1 % (n=6082).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_EMBARQUER`) : [01_assises_197_b0_b3] Faux dilemme d'effet `M1_EMBARQUER` : TUPLE_3 choisi 99.3 % (n=29313).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_BIVOUAC_MARCHE`) : [01_assises_197_b0_b3] Faux dilemme d'effet `M3_BIVOUAC_MARCHE` : CIBLE_PARCELLE_OU_MACHINE choisi 94.7 % (n=54686).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_MELIPONES_RELEVER`) : [01_assises_197_b0_b3] Faux dilemme d'effet `M4_MELIPONES_RELEVER` : TUPLE_4 choisi 98.1 % (n=28580).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M5_FILAMENTS_ONIRIQUES`) : [01_assises_197_b0_b3] Faux dilemme d'effet `M5_FILAMENTS_ONIRIQUES` : ALTERER choisi 95.3 % (n=70368).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R10_SPECTRAL_ALTER`) : [01_assises_197_b0_b3] Faux dilemme d'effet `R10_SPECTRAL_ALTER` : ALTERER choisi 97.9 % (n=13917).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R1_ECHO_TAMBOUR`) : [01_assises_197_b0_b3] Faux dilemme d'effet `R1_ECHO_TAMBOUR` : PASSER_TAMBOUR choisi 94.5 % (n=813).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R2_FLEUVE_CHOICE`) : [01_assises_197_b0_b3] Faux dilemme d'effet `R2_FLEUVE_CHOICE` : ALTERER choisi 97.9 % (n=32417).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R3_CHAMANE_JAGUAR_BOND`) : [01_assises_197_b0_b3] Faux dilemme d'effet `R3_CHAMANE_JAGUAR_BOND` : JUMP choisi 95.2 % (n=52900).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R9_MAUDIRE_OU_SIFFLER`) : [01_assises_197_b0_b3] Faux dilemme d'effet `R9_MAUDIRE_OU_SIFFLER` : MAUDIRE choisi 93.1 % (n=43517).
- **🟠 VIGILANCE** (`ANTISYNERGIE_G10`) : [02_solo_et_loo_30_tuiles] Anti-synergie sur G10 : levier synergique L_syn = -6.0 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_R4`) : [02_solo_et_loo_30_tuiles] Anti-synergie sur R4 : levier synergique L_syn = -4.1 pts.
- **🟠 VIGILANCE** (`SOLO_FORT_M2`) : [02_solo_et_loo_30_tuiles] Tuile M2 très dominante en solo (+11.4 pts vs ALL_NEUTRE).
- **🟠 VIGILANCE** (`ANTISYNERGIE_M2`) : [02_solo_et_loo_30_tuiles] Anti-synergie sur M2 : levier synergique L_syn = -5.9 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_M5`) : [02_solo_et_loo_30_tuiles] Anti-synergie sur M5 : levier synergique L_syn = -5.8 pts.
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M2_PROD_REPTILE`) : [02_solo_et_loo_30_tuiles] Faux dilemme d'effet `M2_PROD_REPTILE` : SEMER_ECAILLE choisi 99.6 % (n=55834).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M2_SOLDATS_A_GLU`) : [02_solo_et_loo_30_tuiles] Faux dilemme d'effet `M2_SOLDATS_A_GLU` : SOLDATS_A_GLU choisi 100.0 % (n=166).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_FRONT_DE_RAID`) : [02_solo_et_loo_30_tuiles] Faux dilemme d'effet `M3_FRONT_DE_RAID` : TUPLE_3 choisi 92.0 % (n=14831).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R9_SIFFLER_SECOND`) : [02_solo_et_loo_30_tuiles] Faux dilemme d'effet `R9_SIFFLER_SECOND` : SIFFLER choisi 100.0 % (n=90).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 66.1 % |
| Queue basse CVaR20 | 48.1 % |
| Fin Tour 8 | 80.2 % |
| Fin Sommeil (Rêves rang 1) | 5.8 % |
| Fin Éveil (Gardiens A+1) | 14.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.46 tours |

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

## 5. Étude modulaire « Tuiles à blanc » (`SUITE_MULTI_ETAPES`)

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

### Carrés factoriels `2×2` des lisières (`I_2x2 = Y11 - Y10 - Y01 + Y00`)

| Lisière | Paire | Fond | Y00 | Y10 (A) | Y01 (B) | Y11 (A+B) | Interaction `I_2x2` | IC95 `I_2x2` |
|---|---|---|---:|---:|---:|---:|---:|---|
| `R_I` | `G14`+`M2` | `ALL_NEUTRE` | 60.4 % | 62.3 % | 71.8 % | 71.3 % | -2.38 pts | [-3.1, -1.7] |
| `R_E` | `G10`+`R8` | `ALL_NEUTRE` | 60.4 % | 67.0 % | 64.3 % | 68.6 % | -2.33 pts | [-3.0, -1.7] |
| `O_E` | `G12`+`R9` | `ALL_NEUTRE` | 62.5 % | 65.7 % | 66.6 % | 67.6 % | -2.22 pts | [-2.6, -1.8] |
| `M_I` | `G13`+`M1` | `ALL_NEUTRE` | 60.9 % | 63.2 % | 61.9 % | 62.1 % | -2.11 pts | [-2.5, -1.7] |
| `M_O` | `G3`+`G4` | `ALL_NEUTRE` | 61.7 % | 63.5 % | 63.9 % | 63.6 % | -2.06 pts | [-2.5, -1.7] |
| `M_E` | `G8`+`R7` | `ALL_NEUTRE` | 60.9 % | 62.9 % | 64.7 % | 64.6 % | -2.02 pts | [-2.4, -1.6] |
| `O_H` | `G11`+`R5` | `ALL_NEUTRE` | 62.6 % | 63.6 % | 64.9 % | 64.0 % | -1.86 pts | [-2.4, -1.3] |
| `M_R` | `G1`+`G2` | `ALL_NEUTRE` | 60.4 % | 62.4 % | 62.0 % | 62.2 % | -1.81 pts | [-2.5, -1.1] |
| `O_I` | `G15`+`M3` | `ALL_NEUTRE` | 62.5 % | 65.8 % | 64.3 % | 66.0 % | -1.63 pts | [-2.3, -1.0] |
| `H_E` | `R1`+`R2` | `ALL_NEUTRE` | 60.1 % | 63.7 % | 64.9 % | 67.0 % | -1.60 pts | [-2.1, -1.1] |
| `R_H` | `G9`+`R4` | `ALL_NEUTRE` | 61.5 % | 62.8 % | 68.7 % | 68.5 % | -1.47 pts | [-2.1, -0.8] |
| `E_I` | `R10`+`M5` | `ALL_NEUTRE` | 60.6 % | 65.1 % | 67.6 % | 70.7 % | -1.44 pts | [-2.0, -0.8] |
| `R_O` | `G5`+`G6` | `ALL_NEUTRE` | 62.0 % | 64.0 % | 64.0 % | 64.7 % | -1.37 pts | [-2.0, -0.7] |
| `M_H` | `G7`+`R3` | `ALL_NEUTRE` | 61.3 % | 62.0 % | 64.2 % | 63.5 % | -1.36 pts | [-1.9, -0.8] |
| `H_I` | `R6`+`M4` | `ALL_NEUTRE` | 61.1 % | 62.5 % | 60.5 % | 60.9 % | -1.10 pts | [-1.4, -0.8] |

### Moteurs du jeu (testés seuls vs par ablation)

| Moteur | Tuiles | Δ Solo (vs ALL_NEUTRE) | Δ Ablation (ALL_ACTIVE - sans moteur) | Synergie inter-moteurs |
|---|---|---:|---:|---:|
| `ALTERATION_LOIS` | `G10,R2,R7,R8,R10` | +6.51 pts | +2.94 pts | -3.57 pts |
| `DUEL_TERRAIN_THERMIQUE` | `G1,G2,G5,G7,G9,R3` | +1.55 pts | -0.76 pts | -2.31 pts |
| `ESSAIM_NIDS` | `G13,G14,G15,M1,M2,M3,M4,M5` | +6.06 pts | +2.21 pts | -3.85 pts |
| `MOTEUR_ALTERATION` | `G8,G10,R2,R7,R8,R9,R10,M5` | +8.03 pts | +4.88 pts | -3.15 pts |
| `MOTEUR_CHAMANES_ANNULATION` | `G2,G7,G8,G9,G11,G12,R1,R2,R3,R5,R6,M4` | +2.28 pts | -0.30 pts | -2.58 pts |
| `MOTEUR_DUEL_TERRAIN` | `G1,G2,G4,G7,G13,R3,R7,M1` | +2.06 pts | -0.01 pts | -2.07 pts |
| `MOTEUR_ESSAIM_NIDS` | `G13,G14,G15,R6,R10,M1,M2,M3,M4,M5` | +6.81 pts | +3.14 pts | -3.67 pts |
| `MOTEUR_PERCHOIR_REDEPLOIEMENT` | `G3,G4,G5,G6,G11,G15,R2,R3,R5,R9,M3,M4` | +3.29 pts | +0.72 pts | -2.57 pts |
| `MOTEUR_SOMMEIL_REGLETTE` | `G8,G11,G12,R1,R2,R3,R4,R7,R8,R9,R10,M5` | +9.43 pts | +5.25 pts | -4.18 pts |
| `MOTEUR_THERMIQUE_PIEGE_CROC` | `G1,G2,G5,G6,G7,G9,G10,G12,G14,R4,R5,R8,R9,R10,M2` | +8.63 pts | +5.40 pts | -3.22 pts |
| `REDEPLOIEMENT_PERCHOIR_RELAIS` | `G3,G4,G6,G11,R5` | +1.15 pts | -0.54 pts | -1.69 pts |
| `ROLE_AUTONOMIE_A0` | `R1,R2,R6,R10,M4,M5` | +4.68 pts | +2.33 pts | -2.35 pts |
| `ROLE_CATALYSEURS_EVEIL` | `G1,G3,G4,G5,G6,G8,G9,G10,G11,G12,G13,G14,G15` | +3.44 pts | -0.21 pts | -3.65 pts |
| `ROLE_LEVIERS_REVE` | `G8,R1,R4,R8,R9,R10` | +6.86 pts | +3.28 pts | -3.58 pts |
| `ROLE_LOIS_PASSIVES` | `R7,R8,M5` | +4.21 pts | +1.87 pts | -2.33 pts |
| `ROLE_SYNERGIES_ENRACINEMENT` | `G7,G15,R1,R2` | +2.80 pts | +0.93 pts | -1.86 pts |
| `ROLE_TWISTS_2K3` | `G2,G7,G12,R4,R10,M3` | +4.57 pts | +0.76 pts | -3.82 pts |
| `SOMMEIL_REVES` | `G8,G12,R1,R4,R6,R9` | +5.19 pts | +2.03 pts | -3.16 pts |

- **Synergie holistique (5 moteurs disjoints)** : gain total `ALL_ACTIVE - ALL_NEUTRE` = +10.56 pts | somme des 5 solos = +20.45 pts | interaction holistique = **-9.89 pts**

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

## 9. Récapitulatif de la suite orchestrée

| Étape | Parties | Survie | Alertes critiques | Alertes vigilance | Rapport |
|---|---:|---:|---:|---:|---|
| `01_assises_197_b0_b3` | 66192 | 62.8 % | 0 | 24 | `docs/rapports/rapport_audit_equilibrage_v6_5__01_assises_197_b0_b3.md` |
| `02_solo_et_loo_30_tuiles` | 101616 | 67.8 % | 0 | 31 | `docs/rapports/rapport_audit_equilibrage_v6_5__02_solo_et_loo_30_tuiles.md` |
| `03_carres_2x2_15_lisieres` | 73848 | 64.5 % | 0 | 3 | `docs/rapports/rapport_audit_equilibrage_v6_5__03_carres_2x2_15_lisieres.md` |
| `04_moteurs_disjoints_et_pivots` | 89832 | 67.8 % | 0 | 3 | `docs/rapports/rapport_audit_equilibrage_v6_5__04_moteurs_disjoints_et_pivots.md` |
| `05_micro_forks_causaux_v6_5` | 3152 | 71.8 % | 0 | 23 | `docs/rapports/rapport_audit_equilibrage_v6_5__05_micro_forks_causaux_v6_5.md` |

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

- **Synergie holistique (5 moteurs disjoints)** : gain total `ALL_ACTIVE - ALL_NEUTRE` = `+16.25 pts` (v6.4) → **`+10.56 pts` (v6.5)** | somme des 5 solos = `+27.39 pts` → `+20.45 pts` | interaction holistique = `-11.14 pts` → **`-9.89 pts`**.

| Lisière `2×2` | Paire | `I_2x2` v6.4 | `I_2x2` v6.5 | Écart `v6.5 - v6.4` |
|---|---|---:|---:|---:|
| `E_I` | `R10`+`M5` | -4.25 pts | -1.44 pts | +2.81 pts |
| `R_I` | `G14`+`M2` | -4.29 pts | -2.38 pts | +1.91 pts |
| `M_I` | `G13`+`M1` | -0.41 pts | -2.11 pts | -1.70 pts |
| `M_E` | `G8`+`R7` | -0.61 pts | -2.02 pts | -1.41 pts |
| `M_O` | `G3`+`G4` | -0.98 pts | -2.06 pts | -1.08 pts |
| `O_H` | `G11`+`R5` | -0.89 pts | -1.86 pts | -0.97 pts |
| `O_E` | `G12`+`R9` | -1.30 pts | -2.22 pts | -0.91 pts |
| `R_O` | `G5`+`G6` | -0.52 pts | -1.37 pts | -0.84 pts |
| `M_H` | `G7`+`R3` | -2.05 pts | -1.36 pts | +0.69 pts |
| `R_H` | `G9`+`R4` | -0.77 pts | -1.47 pts | -0.69 pts |
| `M_R` | `G1`+`G2` | -1.29 pts | -1.81 pts | -0.52 pts |
| `R_E` | `G10`+`R8` | -2.80 pts | -2.33 pts | +0.47 pts |
| `H_E` | `R1`+`R2` | -1.15 pts | -1.60 pts | -0.46 pts |
| `O_I` | `G15`+`M3` | -1.70 pts | -1.63 pts | +0.07 pts |
| `H_I` | `R6`+`M4` | -1.12 pts | -1.10 pts | +0.02 pts |

| Moteur / Rôle | Δ Solo v6.4 → v6.5 | Δ Ablation v6.4 → v6.5 | Écart Ablation |
|---|---:|---:|---:|
| `ALTERATION_LOIS` | +9.17 pts → +6.51 pts | +3.97 pts → +2.94 pts | -1.03 pts |
| `DUEL_TERRAIN_THERMIQUE` | +2.25 pts → +1.55 pts | -0.69 pts → -0.76 pts | -0.06 pts |
| `ESSAIM_NIDS` | +8.83 pts → +6.06 pts | +2.31 pts → +2.21 pts | -0.10 pts |
| `MOTEUR_ALTERATION` | +11.59 pts → +8.03 pts | +6.40 pts → +4.88 pts | -1.52 pts |
| `MOTEUR_CHAMANES_ANNULATION` | +2.81 pts → +2.28 pts | -0.33 pts → -0.30 pts | +0.04 pts |
| `MOTEUR_DUEL_TERRAIN` | +3.22 pts → +2.06 pts | +0.42 pts → -0.01 pts | -0.43 pts |
| `MOTEUR_ESSAIM_NIDS` | +9.93 pts → +6.81 pts | +3.93 pts → +3.14 pts | -0.79 pts |
| `MOTEUR_PERCHOIR_REDEPLOIEMENT` | +5.73 pts → +3.29 pts | +2.06 pts → +0.72 pts | -1.34 pts |
| `MOTEUR_SOMMEIL_REGLETTE` | +14.40 pts → +9.43 pts | +7.36 pts → +5.25 pts | -2.12 pts |
| `MOTEUR_THERMIQUE_PIEGE_CROC` | +13.14 pts → +8.63 pts | +8.52 pts → +5.40 pts | -3.11 pts |
| `REDEPLOIEMENT_PERCHOIR_RELAIS` | +1.10 pts → +1.15 pts | -0.66 pts → -0.54 pts | +0.12 pts |
| `ROLE_AUTONOMIE_A0` | +5.52 pts → +4.68 pts | +2.46 pts → +2.33 pts | -0.13 pts |
| `ROLE_CATALYSEURS_EVEIL` | +5.19 pts → +3.44 pts | -0.61 pts → -0.21 pts | +0.40 pts |
| `ROLE_LEVIERS_REVE` | +10.06 pts → +6.86 pts | +4.66 pts → +3.28 pts | -1.38 pts |
| `ROLE_LOIS_PASSIVES` | +5.65 pts → +4.21 pts | +1.83 pts → +1.87 pts | +0.04 pts |
| `ROLE_SYNERGIES_ENRACINEMENT` | +3.45 pts → +2.80 pts | +1.19 pts → +0.93 pts | -0.25 pts |
| `ROLE_TWISTS_2K3` | +6.76 pts → +4.57 pts | +1.63 pts → +0.76 pts | -0.88 pts |
| `SOMMEIL_REVES` | +6.04 pts → +5.19 pts | +2.44 pts → +2.03 pts | -0.41 pts |
