# Rapport d'analyse — `audit_equilibrage_v6_5__04_moteurs_disjoints_et_pivots`

- **Campagne** : `audit_equilibrage_v6_5__04_moteurs_disjoints_et_pivots` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-29T01:16:32Z` | **Mode** : `4` | **Parties simulées** : `89 832`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_v6_5__04_moteurs_disjoints_et_pivots.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.4 pts : 3J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (32.8 pts : N3-HMI=49.5% vs N3-ROI=82.3%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.48 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 67.8 % |
| Queue basse CVaR20 | 51.7 % |
| Fin Tour 8 | 78.2 % |
| Fin Sommeil (Rêves rang 1) | 5.9 % |
| Fin Éveil (Gardiens A+1) | 15.9 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.40 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 89832 | 67.8 % | 51.7 % | 78.2 % | 5.9 % | 15.9 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 9120 | 63.0 % | 44.1 % | 93.2 % | 1.2 % | 5.6 % | 0.0 % |
| 4J | 20520 | 66.1 % | 49.1 % | 89.5 % | 2.6 % | 7.9 % | 0.0 % |
| 5J | 32832 | 68.0 % | 52.9 % | 77.1 % | 5.8 % | 17.1 % | 0.0 % |
| 6J | 27360 | 70.4 % | 57.3 % | 66.0 % | 9.9 % | 24.1 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMI` | `N3-HMI` | 12 | 49.5 % | 0.0 % | 16.7 % | 0.0 % |
| `N5-HORMI` | `N5-HMROI` | 12 | 58.2 % | 0.0 % | 33.3 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 12 | 58.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMRO` | `N4-HMRO` | 12 | 59.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 12 | 59.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEMI` | `N4-HEMI` | 12 | 59.5 % | 0.0 % | 8.3 % | 0.0 % |
| `N3-EMI` | `N3-EMI` | 12 | 59.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 12 | 59.7 % | 0.0 % | 8.3 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ROI` | `N3-ROI` | 12 | 82.3 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-ERIO` | `N4-EROI` | 12 | 79.9 % | 50.0 % | 0.0 % | 0.0 % |
| `N6-HEMOIR` | `N6-HEMROI` | 12 | 79.8 % | 16.7 % | 0.0 % | 0.0 % |
| `N6-HEMIRO` | `N6-HEMROI` | 12 | 79.0 % | 8.3 % | 16.7 % | 0.0 % |
| `N4-HEIO` | `N4-HEOI` | 12 | 79.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EMORI` | `N5-EMROI` | 12 | 78.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HRMEOI` | `N6-HEMROI` | 12 | 78.9 % | 25.0 % | 16.7 % | 0.0 % |
| `N6-HEMRIO` | `N6-HEMROI` | 12 | 78.9 % | 8.3 % | 8.3 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`MOTORS_BOTH`)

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

## 10. Mise en regard systématique `v6.5` vs référence archivée `v6.4`

### 10.1 Échelle des bots (`B0` → `B3`) : Survie globale, 4 parcelles intérieures (`2-2-3-3`), CVaR20 & Fins

| Bot | v6.4 Survie | v6.5 Globale (5p) | v6.5 4 Parc. Int. | Δ 4p vs v6.4 | CVaR20 v6.4 → v6.5 (4p) | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 67.5 % | 67.8 % | 69.6 % | +2.03 pts | 51.5 % → 51.7 % (53.6 %) | 18.1 % → 5.9 % | 2.8 % → 15.9 % |

### 10.2 Écart `3J–6J` & Dispersion sur les 197 assises (`v6.5` vs `v6.4`)

| Table | v6.4 Survie | v6.5 Globale | v6.5 4p (tous bots) | v6.5 4p (B2) | CVaR20 v6.4 → v6.5 | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 55.2 % | 63.0 % | 63.3 % | 63.3 % | 26.5 % → 44.1 % | 0.9 % → 1.2 % | 0.8 % → 5.6 % |
| 4J | 55.9 % | 66.1 % | 67.7 % | 67.7 % | 28.5 % → 49.1 % | 2.8 % → 2.6 % | 0.9 % → 7.9 % |
| 5J | 59.3 % | 68.0 % | 70.1 % | 70.1 % | 33.3 % → 52.9 % | 6.9 % → 5.8 % | 1.1 % → 17.1 % |
| 6J | 62.5 % | 70.4 % | 72.4 % | 72.4 % | 39.0 % → 57.3 % | 12.3 % → 9.9 % | 1.9 % → 24.1 % |

- **Écart `6J - 3J`** : v6.4 = `+7.29 pts` → v6.5 globale = **`+7.44 pts`** (4 parcelles intérieures tous bots = `+9.07 pts`, `B2` 4 parcelles = `+9.07 pts`).

- **Dispersion 197 assises (`B2`)** : v6.4 = **31.31 pts** (`N3-HMI` 46.9 % → `N6-HMEOIR` 78.2 %) vs v6.5 = **32.83 pts** (`N3-HMI` 49.5 % → `N3-ROI` 82.3 %).

### 10.3 Manipulations physiques / décisions, Ratissage & Économie des jetons Rouges fin Acte 1

| Indicateur | Référence `v6.4` | Audit `v6.5` | Écart |
|---|---:|---:|---:|
| Ratio manipulations / décisions (`fiddliness_ratio`) | 2.573 | 2.476 | -0.097 |
| Ratio global `ops_physiques / décisions` | 2.409 | 2.386 | -0.023 |
| Manipulations physiques / partie | 537.8 | 523.0 | -14.8 |
| Fréquence d'entrée en Ratissage (`B2`, % parties) | 25.52 % | 63.75 % | +38.23 pts |
| Entrées en Ratissage / partie (`B2`) | 0.357 | 1.062 | 0.705 |
| Tour moyen de 1re entrée en Ratissage (`B2`) | 4.21 (banc CRN) | 3.35 | -0.86 |
| Jetons Rouges plateau fin Acte 1 (`B2`) | 7.22 | 7.40 | 0.19 |
| Jetons Rouges / machine fin Acte 1 (`B2`) | 0.740 | 0.760 | 0.020 |
| Jetons Bleus Surchauffe plateau fin Acte 1 (`B2`) | 1.47 (banc CRN) | 0.88 | — |

### 10.4 Capteurs de terrain `v6.5` (`B2` : Curupira rang 1, Tapir, Duel entrée/sortie, Oiseau & anti-Ratissage)

| Périmètre (`B2`) | Parties | Survie 5p | Survie 4p | Ratissage % (T1er) | Marqueurs spécifiques `v6.5` |
|---|---:|---:|---:|---:|---|
| Tables avec `R7` Le Curupira (64 assises) | 768 | 72.8 % | 70.9 % | 61.7 % (T3.37) | rang 1: 12.5% parties (0.24 t/p), renversements rang 1: 0.05/p (4.2%) |
| Tables avec `G7` Le Tapir (64 assises) | 768 | 70.8 % | 68.5 % | 68.4 % (T3.33) | Bourbier blocages: 0.012/p (1.0% parties) |
| Tables avec `G12` L'Ibijau (64 assises) | 768 | 74.0 % | 72.0 % | 56.1 % (T3.29) | vide=0.49/p, Sommeil=19.8%, Éveil=7.9% |
| Tables avec `G2` L'Anaconda vert (anti-Ratissage) | 768 | 70.3 % | 68.2 % | 69.8 % (T3.46) | vide=0.55/p, Sommeil=11.7%, Éveil=12.9% |
| Tables avec `G9` Le Caïman noir (anti-Ratissage) | 768 | 72.3 % | 70.2 % | 62.5 % (T3.18) | vide=0.39/p, Sommeil=32.4%, Éveil=7.3% |
| Tables avec `M` Mammifères (Duel) | 1920 | 71.4 % | 69.3 % | 65.7 % (T3.35) | Duel blocages entrée=0.268/p (21.7%), sortie=0.124/p |
| Tables AVEC Peuple Oiseau `O` | 1920 | 72.9 % | 71.0 % | 61.0 % (T3.35) | vide=0.53/p, Sommeil=20.3%, Éveil=8.4% |
| Tables SANS Peuple Oiseau `O` | 444 | 66.3 % | 63.6 % | 75.5 % (T3.34) | vide=0.29/p, Sommeil=9.2%, Éveil=7.7% |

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

### 10.7 Crible d'Ockham différentiel (> 90 %) : 19 résorbé(s) · 0 apparu(s) · 0 persistant(s)

**✅ Faux dilemmes `v6.4` résorbés en `v6.5` (repassés < 90 %)** :

| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |
|---|---|---|---:|
| `bouclier_lisiere_5_3` | `UTILISER_BOUCLIER` (99.9 %, n=3968) | — | — |
| `effet:G11_HARPIE` | `FONDRE` (99.0 %, n=5948) | — | — |
| `effet:G12_F2_SLIDE_REVE` | `GLISSER` (100.0 %, n=77) | — | — |
| `effet:G15_COLIBRI_DST` | `FORET` (100.0 %, n=249) | — | — |
| `effet:G3_ATELE` | `TUPLE_5` (98.8 %, n=3144) | — | — |
| `effet:G5_F1_DRINK_BLUE_CROC` | `TUPLE_4` (99.5 %, n=412) | — | — |
| `effet:G5_F2_DRINK_BLUE_PIEGE` | `TUPLE_4` (99.0 %, n=776) | — | — |
| `effet:G8_BOTO` | `SLIDE` (99.0 %, n=3828) | — | — |
| `effet:M1_EMBARQUER` | `TUPLE_3` (99.2 %, n=18012) | — | — |
| `effet:M2_SOLDATS_A_GLU` | `SOLDATS_A_GLU` (92.8 %, n=97) | — | — |
| `effet:M3_BIVOUAC_MARCHE` | `CIBLE_PARCELLE_OU_MACHINE` (94.3 %, n=38540) | — | — |
| `effet:M4_MELIPONES_RELEVER` | `TUPLE_4` (98.4 %, n=18377) | — | — |
| `effet:M5_FILAMENTS_ONIRIQUES` | `ALTERER` (95.7 %, n=50055) | — | — |
| `effet:R10_SPECTRAL_ALTER` | `ALTERER` (98.1 %, n=11042) | — | — |
| `effet:R1_ECHO_TAMBOUR` | `PASSER_TAMBOUR` (96.1 %, n=542) | — | — |
| `effet:R2_FLEUVE_CHOICE` | `ALTERER` (98.0 %, n=25165) | — | — |
| `effet:R3_CHAMANE_JAGUAR_BOND` | `JUMP` (94.5 %, n=44534) | — | — |
| `effet:R9_MAUDIRE_OU_SIFFLER` | `MAUDIRE` (92.6 %, n=33343) | — | — |
| `sabotage_cible_3_2` | `REFROIDIR_ROUGE` (93.7 %, n=85307) | — | — |

### 10.8 Duos de lisière (`2×2`) & Moteurs / Rôles (`v6.4` → `v6.5`)

- **Synergie holistique (5 moteurs disjoints)** : gain total `ALL_ACTIVE - ALL_NEUTRE` = `+16.25 pts` (v6.4) → **`+10.56 pts` (v6.5)** | somme des 5 solos = `+27.39 pts` → `+20.45 pts` | interaction holistique = `-11.14 pts` → **`-9.89 pts`**.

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
