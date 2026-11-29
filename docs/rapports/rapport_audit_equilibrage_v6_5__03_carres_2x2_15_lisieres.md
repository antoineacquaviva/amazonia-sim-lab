# Rapport d'analyse — `audit_equilibrage_v6_5__03_carres_2x2_15_lisieres`

- **Campagne** : `audit_equilibrage_v6_5__03_carres_2x2_15_lisieres` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-29T01:06:12Z` | **Mode** : `4` | **Parties simulées** : `73 848`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_v6_5__03_carres_2x2_15_lisieres.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (22.7 pts : N3-EMR=47.0% vs N6-HRMEOI=69.7%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.51 > 1.8).
- **🟠 VIGILANCE** (`SOLO_FORT_M2`) : Tuile M2 très dominante en solo (+11.4 pts vs ALL_NEUTRE).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 64.5 % |
| Queue basse CVaR20 | 49.4 % |
| Fin Tour 8 | 80.2 % |
| Fin Sommeil (Rêves rang 1) | 0.6 % |
| Fin Éveil (Gardiens A+1) | 19.2 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.41 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 73848 | 64.5 % | 49.4 % | 80.2 % | 0.6 % | 19.2 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 4800 | 61.2 % | 41.2 % | 94.9 % | 0.3 % | 4.8 % | 0.0 % |
| 4J | 14040 | 63.0 % | 45.9 % | 92.8 % | 0.4 % | 6.8 % | 0.0 % |
| 5J | 27648 | 64.2 % | 49.7 % | 80.3 % | 0.5 % | 19.2 % | 0.0 % |
| 6J | 27360 | 66.2 % | 53.5 % | 70.9 % | 0.9 % | 28.2 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EMR` | `N3-EMR` | 24 | 47.0 % | 0.0 % | 8.3 % | 0.0 % |
| `N3-ERI` | `N3-ERI` | 24 | 49.8 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-EMRI` | `N4-EMRI` | 24 | 50.2 % | 0.0 % | 4.2 % | 0.0 % |
| `N3-HRI` | `N3-HRI` | 24 | 50.2 % | 0.0 % | 4.2 % | 0.0 % |
| `N4-HERM` | `N4-HEMR` | 24 | 51.1 % | 0.0 % | 16.7 % | 0.0 % |
| `N4-HREI` | `N4-HERI` | 24 | 51.7 % | 0.0 % | 12.5 % | 0.0 % |
| `N3-EMI` | `N3-EMI` | 24 | 52.6 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-ERMI` | `N4-EMRI` | 24 | 52.8 % | 0.0 % | 8.3 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HRMEOI` | `N6-HEMROI` | 24 | 69.7 % | 0.0 % | 45.8 % | 0.0 % |
| `N6-HMIERO` | `N6-HEMROI` | 24 | 69.2 % | 0.0 % | 54.2 % | 0.0 % |
| `N6-HMREIO` | `N6-HEMROI` | 24 | 69.1 % | 0.0 % | 45.8 % | 0.0 % |
| `N6-HOREMI` | `N6-HEMROI` | 24 | 68.1 % | 4.2 % | 58.3 % | 0.0 % |
| `N6-HRMEIO` | `N6-HEMROI` | 24 | 67.5 % | 0.0 % | 45.8 % | 0.0 % |
| `N6-HMREOI` | `N6-HEMROI` | 24 | 67.3 % | 0.0 % | 58.3 % | 0.0 % |
| `N4-MRIO` | `N4-MROI` | 24 | 67.1 % | 0.0 % | 8.3 % | 0.0 % |
| `N6-HMOERI` | `N6-HEMROI` | 24 | 66.7 % | 0.0 % | 62.5 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`EDGE_2X2`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `M2` | +11.37 pts | [+10.6, +12.2] | — | — | — | 0.0000 |
| `R4` | +7.17 pts | [+6.4, +7.9] | — | — | — | 0.0000 |
| `M5` | +6.99 pts | [+6.4, +7.6] | — | — | — | 0.0000 |
| `G10` | +6.64 pts | [+5.9, +7.4] | — | — | — | 0.0000 |
| `R2` | +4.88 pts | [+4.4, +5.4] | — | — | — | 0.0000 |
| `R10` | +4.53 pts | [+4.0, +5.0] | — | — | — | 0.0000 |
| `R9` | +4.05 pts | [+3.6, +4.5] | — | — | — | 0.0000 |
| `R8` | +3.92 pts | [+3.4, +4.4] | — | — | — | 0.0000 |
| `R7` | +3.74 pts | [+3.3, +4.2] | — | — | — | 0.0000 |
| `R1` | +3.68 pts | [+3.3, +4.1] | — | — | — | 0.0000 |
| `G15` | +3.25 pts | [+2.6, +3.9] | — | — | — | 0.0000 |
| `G12` | +3.21 pts | [+2.9, +3.6] | — | — | — | 0.0000 |
| `R3` | +2.83 pts | [+2.5, +3.2] | — | — | — | 0.0000 |
| `G13` | +2.34 pts | [+2.0, +2.7] | — | — | — | 0.0000 |
| `R5` | +2.26 pts | [+1.9, +2.6] | — | — | — | 0.0000 |
| `G4` | +2.13 pts | [+1.8, +2.5] | — | — | — | 0.0000 |
| `G5` | +2.01 pts | [+1.4, +2.6] | — | — | — | 0.0000 |
| `G6` | +1.99 pts | [+1.4, +2.5] | — | — | — | 0.0000 |
| `G8` | +1.99 pts | [+1.5, +2.4] | — | — | — | 0.0000 |
| `G1` | +1.96 pts | [+1.4, +2.6] | — | — | — | 0.0000 |
| `G14` | +1.94 pts | [+1.4, +2.5] | — | — | — | 0.0000 |
| `M3` | +1.85 pts | [+1.3, +2.4] | — | — | — | 0.0000 |
| `G3` | +1.77 pts | [+1.3, +2.3] | — | — | — | 0.0000 |
| `G2` | +1.59 pts | [+1.0, +2.2] | — | — | — | 0.0000 |
| `R6` | +1.46 pts | [+1.2, +1.7] | — | — | — | 0.0000 |
| `G9` | +1.33 pts | [+0.8, +1.8] | — | — | — | 0.0000 |
| `G11` | +1.00 pts | [+0.5, +1.5] | — | — | — | 0.0009 |
| `M1` | +0.99 pts | [+0.5, +1.5] | — | — | — | 0.0009 |
| `G7` | +0.66 pts | [+0.1, +1.2] | — | — | — | 0.0353 |
| `M4` | -0.55 pts | [-1.1, -0.0] | — | — | — | 0.0353 |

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

## 10. Mise en regard systématique `v6.5` vs référence archivée `v6.4`

### 10.1 Échelle des bots (`B0` → `B3`) : Survie globale, 4 parcelles intérieures (`2-2-3-3`), CVaR20 & Fins

| Bot | v6.4 Survie | v6.5 Globale (5p) | v6.5 4 Parc. Int. | Δ 4p vs v6.4 | CVaR20 v6.4 → v6.5 (4p) | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 67.5 % | 64.5 % | 58.0 % | -9.54 pts | 51.5 % → 49.4 % (41.7 %) | 18.1 % → 0.6 % | 2.8 % → 19.2 % |

### 10.2 Écart `3J–6J` & Dispersion sur les 197 assises (`v6.5` vs `v6.4`)

| Table | v6.4 Survie | v6.5 Globale | v6.5 4p (tous bots) | v6.5 4p (B2) | CVaR20 v6.4 → v6.5 | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 55.2 % | 61.2 % | 55.0 % | 55.0 % | 26.5 % → 41.2 % | 0.9 % → 0.3 % | 0.8 % → 4.8 % |
| 4J | 55.9 % | 63.0 % | 56.8 % | 56.8 % | 28.5 % → 45.9 % | 2.8 % → 0.4 % | 0.9 % → 6.8 % |
| 5J | 59.3 % | 64.2 % | 57.6 % | 57.6 % | 33.3 % → 49.7 % | 6.9 % → 0.5 % | 1.1 % → 19.2 % |
| 6J | 62.5 % | 66.2 % | 60.5 % | 60.5 % | 39.0 % → 53.5 % | 12.3 % → 0.9 % | 1.9 % → 28.2 % |

- **Écart `6J - 3J`** : v6.4 = `+7.29 pts` → v6.5 globale = **`+5.07 pts`** (4 parcelles intérieures tous bots = `+5.45 pts`, `B2` 4 parcelles = `+5.45 pts`).

- **Dispersion 197 assises (`B2`)** : v6.4 = **31.31 pts** (`N3-HMI` 46.9 % → `N6-HMEOIR` 78.2 %) vs v6.5 = **22.73 pts** (`N3-EMR` 47.0 % → `N6-HRMEOI` 69.7 %).

### 10.3 Manipulations physiques / décisions, Ratissage & Économie des jetons Rouges fin Acte 1

| Indicateur | Référence `v6.4` | Audit `v6.5` | Écart |
|---|---:|---:|---:|
| Ratio manipulations / décisions (`fiddliness_ratio`) | 2.573 | 2.513 | -0.060 |
| Ratio global `ops_physiques / décisions` | 2.409 | 2.422 | 0.013 |
| Manipulations physiques / partie | 537.8 | 535.7 | -2.1 |
| Fréquence d'entrée en Ratissage (`B2`, % parties) | 25.52 % | 71.00 % | +45.48 pts |
| Entrées en Ratissage / partie (`B2`) | 0.357 | 1.363 | 1.006 |
| Tour moyen de 1re entrée en Ratissage (`B2`) | 4.21 (banc CRN) | 3.59 | -0.62 |
| Jetons Rouges plateau fin Acte 1 (`B2`) | 7.22 | 8.59 | 1.37 |
| Jetons Rouges / machine fin Acte 1 (`B2`) | 0.740 | 0.881 | 0.141 |
| Jetons Bleus Surchauffe plateau fin Acte 1 (`B2`) | 1.47 (banc CRN) | 0.60 | — |

### 10.4 Capteurs de terrain `v6.5` (`B2` : Curupira rang 1, Tapir, Duel entrée/sortie, Oiseau & anti-Ratissage)

| Périmètre (`B2`) | Parties | Survie 5p | Survie 4p | Ratissage % (T1er) | Marqueurs spécifiques `v6.5` |
|---|---:|---:|---:|---:|---|
| Tables avec `R7` Le Curupira (64 assises) | 1536 | 60.9 % | 57.9 % | 71.6 % (T3.58) | rang 1: 0.0% parties (0.00 t/p), renversements rang 1: 0.00/p (0.0%) |
| Tables avec `G7` Le Tapir (64 assises) | 1536 | 61.3 % | 58.3 % | 71.6 % (T3.54) | Bourbier blocages: 0.000/p (0.0% parties) |
| Tables avec `G12` L'Ibijau (64 assises) | 1536 | 62.5 % | 59.6 % | 68.8 % (T3.57) | vide=0.52/p, Sommeil=0.1%, Éveil=49.5% |
| Tables avec `G2` L'Anaconda vert (anti-Ratissage) | 1536 | 60.4 % | 57.5 % | 74.3 % (T3.60) | vide=0.53/p, Sommeil=0.0%, Éveil=47.5% |
| Tables avec `G9` Le Caïman noir (anti-Ratissage) | 1536 | 61.5 % | 58.5 % | 72.7 % (T3.62) | vide=0.45/p, Sommeil=0.1%, Éveil=46.7% |
| Tables avec `M` Mammifères (Duel) | 3840 | 61.1 % | 58.1 % | 71.7 % (T3.57) | Duel blocages entrée=0.303/p (23.7%), sortie=0.163/p |
| Tables AVEC Peuple Oiseau `O` | 3840 | 62.3 % | 59.5 % | 69.3 % (T3.61) | vide=0.59/p, Sommeil=0.1%, Éveil=47.8% |
| Tables SANS Peuple Oiseau `O` | 888 | 55.2 % | 51.7 % | 78.5 % (T3.52) | vide=0.35/p, Sommeil=0.1%, Éveil=28.3% |

### 10.5 Vigilance Tuiles clés (`v6.5` vs `v6.4`) : Curupira, Tapir, Ibijau, Oiseau & Anti-Ratissage

| Groupe / Tuile | Δ Solo v6.4 → v6.5 | ΔΔ Solo | Δ Éco (LOO) v6.4 → v6.5 | ΔΔ Éco | `L_syn` v6.4 → v6.5 | p-Holm Éco v6.5 |
|---|---:|---:|---:|---:|---:|---:|
| `R7` | +5.10 pts → +3.74 pts | -1.35 pts | +3.53 pts → — | — | -1.57 pts → — | — |
| `G7` | +1.35 pts → +0.66 pts | -0.69 pts | -1.79 pts → — | — | -3.14 pts → — | — |
| `G12` | +0.59 pts → +3.21 pts | +2.62 pts | -0.33 pts → — | — | -0.92 pts → — | — |
| `G3` | +0.95 pts → +1.77 pts | +0.82 pts | -0.35 pts → — | — | -1.30 pts → — | — |
| `G4` | +0.78 pts → +2.13 pts | +1.35 pts | -0.30 pts → — | — | -1.09 pts → — | — |
| `G5` | +1.34 pts → +2.01 pts | +0.67 pts | -0.19 pts → — | — | -1.54 pts → — | — |
| `G6` | +2.22 pts → +1.99 pts | -0.24 pts | -0.39 pts → — | — | -2.61 pts → — | — |
| `G11` | +0.44 pts → +1.00 pts | +0.55 pts | -0.47 pts → — | — | -0.91 pts → — | — |
| `G15` | +4.74 pts → +3.25 pts | -1.49 pts | +1.41 pts → — | — | -3.33 pts → — | — |
| `R5` | +1.36 pts → +2.26 pts | +0.90 pts | -0.02 pts → — | — | -1.38 pts → — | — |
| `R9` | +5.38 pts → +4.05 pts | -1.32 pts | +2.57 pts → — | — | -2.80 pts → — | — |
| `M3` | +3.02 pts → +1.85 pts | -1.17 pts | +0.82 pts → — | — | -2.20 pts → — | — |
| `G2` | +0.71 pts → +1.59 pts | +0.89 pts | -0.46 pts → — | — | -1.17 pts → — | — |
| `G9` | +0.88 pts → +1.33 pts | +0.45 pts | -0.70 pts → — | — | -1.58 pts → — | — |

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
