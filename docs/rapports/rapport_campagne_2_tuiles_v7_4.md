# Rapport d'analyse — `campagne_2_tuiles_v7_4`

- **Campagne** : `campagne_2_tuiles_v7_4` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T10:15:20Z` | **Mode** : `4` | **Parties simulées** : `197 240`
- **Tables** : `SUITE_MULTI_ETAPES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_2_tuiles_v7_4.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : [01_solo_loo_30_tuiles] Écart inter-tailles modéré (7.8 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : [01_solo_loo_30_tuiles] Dispersion forte sur les assises (28.1 pts : N4-HEIM=64.5% vs N3-ERO=92.6%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : [01_solo_loo_30_tuiles] Ratio manipulation/décision élevé (2.98 > 1.8).
- **🟠 VIGILANCE** (`ANTISYNERGIE_G5`) : [01_solo_loo_30_tuiles] Anti-synergie sur G5 : levier synergique L_syn = -4.6 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_G10`) : [01_solo_loo_30_tuiles] Anti-synergie sur G10 : levier synergique L_syn = -5.1 pts.
- **🟠 VIGILANCE** (`ANTISYNERGIE_M2`) : [01_solo_loo_30_tuiles] Anti-synergie sur M2 : levier synergique L_syn = -4.0 pts.
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : [01_solo_loo_30_tuiles] Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=209317).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : [01_solo_loo_30_tuiles] Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 92.6 % (n=87366).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 97.4 % (n=38695).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=8238).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=12719).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=35539).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=55034).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=13914).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=86510).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 100.0 % (n=8397).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.9 % (n=38834).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : [01_solo_loo_30_tuiles] Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 100.0 % (n=59980).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 76.2 % |
| Queue basse CVaR20 | 62.5 % |
| Fin Tour 8 | 66.4 % |
| Fin Sommeil (Rêves rang 1) | 4.0 % |
| Fin Éveil (Gardiens A+1) | 29.5 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.53 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 93148 | 76.1 % | 62.2 % | 67.7 % | 4.1 % | 28.2 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 320 | 82.6 % | 67.0 % | 64.1 % | 7.5 % | 28.4 % | 0.0 % |
| 4J | 720 | 75.7 % | 60.1 % | 76.4 % | 7.1 % | 16.5 % | 0.0 % |
| 5J | 1152 | 79.7 % | 68.5 % | 68.5 % | 10.4 % | 21.1 % | 0.0 % |
| 6J | 960 | 82.0 % | 73.2 % | 62.5 % | 11.2 % | 26.2 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMIR` | `N4-HMRI` | 16 | 65.1 % | 0.0 % | 6.2 % | 0.0 % |
| `N4-HMRI` | `N4-HMRI` | 16 | 65.5 % | 0.0 % | 37.5 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 16 | 65.8 % | 6.2 % | 6.2 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 16 | 66.6 % | 0.0 % | 6.2 % | 0.0 % |
| `N4-HMEI` | `N4-HEMI` | 16 | 67.5 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HMOI` | `N4-HMOI` | 16 | 68.0 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 16 | 68.8 % | 12.5 % | 18.8 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 16 | 69.7 % | 0.0 % | 6.2 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 16 | 92.8 % | 0.0 % | 25.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 16 | 89.4 % | 25.0 % | 25.0 % | 0.0 % |
| `N3-HER` | `N3-HER` | 16 | 88.4 % | 50.0 % | 31.2 % | 0.0 % |
| `N5-HEROI` | `N5-HEROI` | 16 | 87.5 % | 6.2 % | 6.2 % | 0.0 % |
| `N6-HREMOI` | `N6-HEMROI` | 16 | 87.4 % | 12.5 % | 12.5 % | 0.0 % |
| `N3-ROI` | `N3-ROI` | 16 | 87.3 % | 0.0 % | 43.8 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 16 | 87.2 % | 12.5 % | 12.5 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 16 | 87.1 % | 12.5 % | 18.8 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`SUITE_MULTI_ETAPES`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `G10` | +7.97 pts | [+7.1, +8.9] | +3.07 pts | [+2.4, +3.8] | -5.06 pts | 0.0000 |
| `R7` | +5.08 pts | [+4.4, +5.8] | +2.00 pts | [+1.3, +2.7] | -2.45 pts | 0.0000 |
| `G14` | +1.41 pts | [+0.9, +2.0] | -1.68 pts | [-2.3, -1.1] | -3.80 pts | 0.0000 |
| `G5` | +6.18 pts | [+5.5, +6.9] | +1.64 pts | [+0.8, +2.5] | -4.58 pts | 0.0047 |
| `R8` | +3.21 pts | [+2.5, +3.9] | +1.33 pts | [+0.7, +1.9] | -1.91 pts | 0.0008 |
| `R2` | +3.56 pts | [+3.0, +4.1] | +1.02 pts | [+0.5, +1.5] | -2.75 pts | 0.0030 |
| `G7` | +0.40 pts | [-0.2, +1.0] | -0.86 pts | [-1.2, -0.5] | -0.81 pts | 0.0002 |
| `R9` | +3.41 pts | [+2.9, +3.9] | +0.78 pts | [+0.1, +1.4] | -2.66 pts | 0.3255 |
| `G13` | +1.21 pts | [+0.7, +1.7] | -0.58 pts | [-1.2, +0.0] | -1.81 pts | 0.8672 |
| `G3` | +0.13 pts | [-0.4, +0.7] | -0.54 pts | [-0.9, -0.2] | -0.78 pts | 0.1080 |
| `R5` | -0.66 pts | [-1.2, -0.1] | -0.52 pts | [-1.0, -0.0] | -0.19 pts | 0.6274 |
| `G1` | +0.77 pts | [+0.2, +1.3] | -0.51 pts | [-0.9, -0.1] | -0.84 pts | 0.2475 |
| `R10` | +1.06 pts | [+0.6, +1.5] | -0.49 pts | [-1.0, +0.1] | -1.15 pts | 1.0000 |
| `M4` | -0.09 pts | [-0.8, +0.6] | -0.49 pts | [-1.0, +0.0] | -1.11 pts | 1.0000 |
| `G8` | +2.14 pts | [+1.4, +2.9] | +0.46 pts | [-0.0, +0.9] | -2.02 pts | 0.8819 |
| `G15` | +1.19 pts | [+0.6, +1.8] | +0.45 pts | [+0.2, +0.7] | -1.02 pts | 0.0730 |
| `G2` | +0.06 pts | [-0.5, +0.6] | -0.45 pts | [-0.8, -0.1] | -0.09 pts | 0.4722 |
| `R3` | +1.14 pts | [+0.7, +1.6] | +0.43 pts | [-0.1, +1.0] | -0.29 pts | 1.0000 |
| `M3` | +1.64 pts | [+1.1, +2.1] | -0.33 pts | [-0.7, +0.0] | -2.32 pts | 1.0000 |
| `M2` | +3.35 pts | [+2.7, +4.0] | -0.33 pts | [-1.0, +0.3] | -4.01 pts | 1.0000 |
| `M1` | +2.05 pts | [+1.5, +2.6] | -0.33 pts | [-0.8, +0.1] | -1.92 pts | 1.0000 |
| `G4` | +1.14 pts | [+0.6, +1.6] | -0.27 pts | [-0.6, +0.1] | -1.52 pts | 1.0000 |
| `R4` | +3.90 pts | [+3.2, +4.6] | +0.24 pts | [-0.4, +0.9] | -2.52 pts | 1.0000 |
| `G9` | +2.94 pts | [+2.4, +3.5] | -0.20 pts | [-0.8, +0.4] | -2.86 pts | 1.0000 |
| `R1` | +1.94 pts | [+1.4, +2.5] | +0.18 pts | [-0.4, +0.8] | -2.46 pts | 1.0000 |
| `G12` | +2.93 pts | [+2.3, +3.5] | -0.17 pts | [-0.5, +0.2] | -2.70 pts | 1.0000 |
| `G11` | +0.13 pts | [-0.4, +0.6] | +0.17 pts | [-0.2, +0.5] | -0.63 pts | 1.0000 |
| `R6` | +1.02 pts | [+0.6, +1.5] | +0.09 pts | [-0.4, +0.6] | -1.63 pts | 1.0000 |
| `M5` | +4.15 pts | [+3.4, +4.9] | -0.06 pts | [-0.5, +0.3] | -3.41 pts | 1.0000 |
| `G6` | +2.69 pts | [+2.1, +3.3] | -0.03 pts | [-0.4, +0.4] | -2.57 pts | 1.0000 |

### Carrés factoriels `2×2` des lisières (`I_2x2 = Y11 - Y10 - Y01 + Y00`)

| Lisière | Paire | Fond | Y00 | Y10 (A) | Y01 (B) | Y11 (A+B) | Interaction `I_2x2` | IC95 `I_2x2` |
|---|---|---|---:|---:|---:|---:|---:|---|
| `H_E` | `R1`+`R2` | `ALL_ACTIVE` | 77.3 % | 78.3 % | 79.2 % | 79.3 % | -0.85 pts | [-1.6, -0.1] |
| `R_H` | `G9`+`R4` | `ALL_ACTIVE` | 78.6 % | 79.2 % | 79.6 % | 79.4 % | -0.84 pts | [-1.6, -0.1] |
| `R_I` | `G14`+`M2` | `ALL_ACTIVE` | 79.2 % | 78.2 % | 79.5 % | 77.9 % | -0.66 pts | [-1.4, +0.1] |
| `R_E` | `G10`+`R8` | `ALL_ACTIVE` | 76.8 % | 80.5 % | 78.7 % | 81.8 % | -0.60 pts | [-1.3, +0.1] |
| `E_I` | `R10`+`M5` | `ALL_ACTIVE` | 78.8 % | 78.9 % | 79.3 % | 78.8 % | -0.60 pts | [-1.1, -0.1] |
| `M_E` | `G8`+`R7` | `ALL_ACTIVE` | 77.8 % | 78.7 % | 80.2 % | 80.7 % | -0.48 pts | [-1.1, +0.2] |
| `M_I` | `G13`+`M1` | `ALL_ACTIVE` | 78.6 % | 78.4 % | 78.7 % | 78.1 % | -0.44 pts | [-1.0, +0.1] |
| `M_O` | `G3`+`G4` | `ALL_ACTIVE` | 80.7 % | 79.7 % | 80.0 % | 79.4 % | +0.41 pts | [-0.1, +0.9] |
| `R_O` | `G5`+`G6` | `ALL_ACTIVE` | 79.9 % | 81.8 % | 80.2 % | 81.8 % | -0.33 pts | [-1.0, +0.3] |
| `M_R` | `G1`+`G2` | `ALL_ACTIVE` | 80.1 % | 79.8 % | 79.9 % | 79.4 % | -0.27 pts | [-0.7, +0.2] |
| `M_H` | `G7`+`R3` | `ALL_ACTIVE` | 79.0 % | 78.3 % | 79.6 % | 78.8 % | -0.21 pts | [-0.8, +0.4] |
| `O_I` | `G15`+`M3` | `ALL_ACTIVE` | 80.3 % | 80.9 % | 80.1 % | 80.6 % | -0.19 pts | [-0.6, +0.2] |
| `H_I` | `R6`+`M4` | `ALL_ACTIVE` | 79.0 % | 79.2 % | 78.6 % | 78.7 % | -0.13 pts | [-0.7, +0.5] |
| `O_E` | `G12`+`R9` | `ALL_ACTIVE` | 79.1 % | 78.9 % | 79.9 % | 79.7 % | -0.06 pts | [-0.6, +0.5] |
| `O_H` | `G11`+`R5` | `ALL_ACTIVE` | 80.3 % | 80.5 % | 79.8 % | 79.9 % | +0.05 pts | [-0.4, +0.5] |

### Moteurs du jeu (testés seuls vs par ablation)

| Moteur | Tuiles | Δ Solo (vs ALL_NEUTRE) | Δ Ablation (ALL_ACTIVE - sans moteur) | Synergie inter-moteurs |
|---|---|---:|---:|---:|
| `ALTERATION_LOIS` | `G10,G12,R7,R8` | +6.02 pts | +2.57 pts | -3.45 pts |
| `DUEL_TERRAIN_THERMIQUE` | `G1,G2,G5,G6,G9` | +3.36 pts | +0.28 pts | -3.09 pts |
| `ESSAIM_NIDS` | `G13,G14,G15,M1,M2,M3,M4,M5` | +3.82 pts | -0.78 pts | -4.60 pts |
| `MOTEUR_ALTERATION` | `G8,G10,G12,R1,R2,R7,R8,R9,R10,M5` | +8.82 pts | +4.32 pts | -4.50 pts |
| `MOTEUR_CHAMANES` | `G9,G11,R1,R2,R3,R4,R5,R6,M4` | +4.28 pts | +0.77 pts | -3.50 pts |
| `MOTEUR_DUEL_TERRAIN` | `G1,G2,G3,G4,G6,G7,G8,G9,G13,R3,R7,M1` | +4.30 pts | -0.19 pts | -4.50 pts |
| `MOTEUR_ESSAIM_NIDS` | `G13,G14,G15,R6,R10,M1,M2,M3,M4,M5` | +4.27 pts | -0.64 pts | -4.91 pts |
| `MOTEUR_SOMMEIL_REGLETTE` | `G8,G12,R1,R2,R3,R4,R5,R8,R9,R10,M4,M5` | +6.69 pts | +3.14 pts | -3.55 pts |
| `MOTEUR_THERMIQUE_PIEGE_CROC` | `G1,G2,G3,G5,G6,G9,G10,G11,G13,G14,R2,R4,R5,R6,R8,M2` | +7.67 pts | +2.91 pts | -4.76 pts |
| `MOTEUR_VIGIE_POSTURE` | `G1,G3,G4,G5,G6,G7,G10,G11,G15,R3,R5,R9,M3,M4` | +5.46 pts | +1.34 pts | -4.12 pts |
| `POSTURE_VIGIE_REDEPLOIEMENT` | `G3,G4,G7,G11` | +0.92 pts | -0.55 pts | -1.47 pts |
| `ROLE_ALLIANCES_3K2` | `G5,G6,G8,R6,R7,M4` | +5.15 pts | +1.48 pts | -3.66 pts |
| `ROLE_AUTONOMIE_A0` | `R1,R2,R6,R10,M4,M5` | +3.75 pts | +0.77 pts | -2.98 pts |
| `ROLE_LEVIERS_REVE` | `G8,R1,R2,R3,R4,R5,R8,R9,R10` | +5.63 pts | +3.14 pts | -2.49 pts |
| `ROLE_LOIS_PASSIVES` | `R7,R8` | +2.68 pts | +0.98 pts | -1.70 pts |
| `ROLE_PASSERELLES_HORLOGE` | `G9,G10,G13,G15` | +4.31 pts | +1.24 pts | -3.08 pts |
| `ROLE_TWISTS_FORTS_2K3` | `G2,G7,G12,R4,R10,M3` | +3.18 pts | -0.15 pts | -3.33 pts |
| `ROLE_TWISTS_LEGERS_C6` | `G4,G10,G13,R2,R5,M2` | +4.89 pts | +0.91 pts | -3.98 pts |
| `SOMMEIL_REVES` | `G8,R1,R2,R3,R4,R5,R6,R9,R10` | +5.13 pts | +2.50 pts | -2.64 pts |

- **Synergie holistique (5 moteurs disjoints)** : gain total `ALL_ACTIVE - ALL_NEUTRE` = +9.42 pts | somme des 5 solos = +19.26 pts | interaction holistique = **-9.84 pts**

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

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles.jsonl` (12 parties, 980 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B2` | `BASE` | `N4-HMEI` | `TOUR_8_ATTEINT` | 8 | 36.4 % | 78 |
| `best_score` | `B2` | `BASE` | `N3-HER` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 56 |
| `early_sommeil` | `B2` | `BASE` | `N4-HMER` | `TOUR_8_ATTEINT` | 8 | 88.6 % | 66 |
| `eveil_success` | `B2` | `BASE` | `N3-ROI` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 53 |
| `tour8_clutch` | `B2` | `BASE` | `N4-HMEI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 77 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HMRIEO` | `TOUR_8_ATTEINT` | 8 | 51.5 % | 122 |
| `v65_curupira_rank1` | `B2` | `BASE` | `N6-HREMIO` | `TOUR_8_ATTEINT` | 8 | 86.4 % | 102 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N4-HEMI` | `TOUR_8_ATTEINT` | 8 | 63.6 % | 66 |
| `v65_tapir_bourbier` | `B2` | `BASE` | `N5-HMRIO` | `TOUR_8_ATTEINT` | 8 | 80.0 % | 86 |
| `v65_ratissage_rush` | `B2` | `BASE` | `N5-HEROM` | `TOUR_8_ATTEINT` | 8 | 67.3 % | 91 |
| `v65_void_strikes_p1` | `B2` | `BASE` | `N6-HMEORI` | `TOUR_8_ATTEINT` | 8 | 77.3 % | 108 |
| `collapse_worst` | `B2` | `BASE` | `N4-HMOI` | `TOUR_8_ATTEINT` | 8 | 36.4 % | 75 |

## 9. Récapitulatif de la suite orchestrée

| Étape | Parties | Survie | Alertes critiques | Alertes vigilance | Rapport |
|---|---:|---:|---:|---:|---|
| `01_solo_loo_30_tuiles` | 93148 | 76.1 % | 0 | 18 | `docs/rapports/rapport_campagne_2_tuiles_v7_4__01_solo_loo_30_tuiles.md` |
| `02_carres_2x2_fond_neutre` | 30770 | 73.0 % | 0 | 3 | `docs/rapports/rapport_campagne_2_tuiles_v7_4__02_carres_2x2_fond_neutre.md` |
| `03_carres_2x2_fond_actif` | 30770 | 79.3 % | 0 | 3 | `docs/rapports/rapport_campagne_2_tuiles_v7_4__03_carres_2x2_fond_actif.md` |
| `04_moteurs` | 39400 | 76.4 % | 0 | 3 | `docs/rapports/rapport_campagne_2_tuiles_v7_4__04_moteurs.md` |
| `05_cycle_de_vie_tuiles` | 3152 | 79.8 % | 0 | 14 | `docs/rapports/rapport_campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles.md` |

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
