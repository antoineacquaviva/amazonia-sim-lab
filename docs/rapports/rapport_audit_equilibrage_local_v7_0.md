# Rapport d'analyse — `audit_equilibrage_local_v7_0`

- **Campagne** : `audit_equilibrage_local_v7_0` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-30T19:41:53Z` | **Mode** : `4` | **Parties simulées** : `37 918`
- **Tables** : `SUITE_MULTI_ETAPES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_equilibrage_local_v7_0__01_comparatif_reglettes_197_b0_b3.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_local_v7_0.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : [01_comparatif_reglettes_197_b0_b3] Écart inter-tailles modéré (7.4 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : [01_comparatif_reglettes_197_b0_b3] B3 MCTS décale fortement la fin `tour_8` (+23.6 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : [01_comparatif_reglettes_197_b0_b3] Ratio manipulation/décision élevé (2.42 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.0 % (n=35716).
- **🟠 VIGILANCE** (`FAUX_DILEMME_REPOUSSE_6_1`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme v6.4 `repousse_6_1` : PASSER choisi 93.6 % (n=505803).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 92.0 % (n=15843).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G13_DEPOT_OR_PARCEL`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `G13_DEPOT_OR_PARCEL` : PARCEL choisi 98.5 % (n=17858).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 96.6 % (n=4850).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 99.0 % (n=3420).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 98.0 % (n=13836).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 98.3 % (n=17345).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 94.1 % (n=24326).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_RELEVER_DEF`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `M4_RELEVER_DEF` : TUPLE_4 choisi 99.5 % (n=10095).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 90.8 % (n=1244).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : [01_comparatif_reglettes_197_b0_b3] Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 94.6 % (n=13692).
- **🟠 VIGILANCE** (`EVEIL_DOMINANT`) : [02_solo_et_loo_30_tuiles] Fin par Éveil dominante (68.9 % > 65 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : [02_solo_et_loo_30_tuiles] Dispersion forte sur les assises (27.5 pts : N4-HMOI=70.5% vs N3-ERO=98.0%).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : [02_solo_et_loo_30_tuiles] Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=1120).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R4_POUSSEE_OR_REMONTEE`) : [02_solo_et_loo_30_tuiles] Faux dilemme d'effet `R4_POUSSEE_OR_REMONTEE` : POUSSEE choisi 100.0 % (n=202).
- **🟠 VIGILANCE** (`FAUX_DILEMME_PIEGE_ACCALMIE_5_2`) : [03_agentivite_et_palette] Faux dilemme v6.4 `piege_accalmie_5_2` : P5 choisi 95.0 % (n=20).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : [03_agentivite_et_palette] Moments sur rail unique fréquents (56.4 % > 55 %, 1.66 familles crédibles/décision).
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_R`) : [03_agentivite_et_palette] Peuple Rivières (R) : enfermé sur une seule voie dans 36.9 % des donnes.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.3 % |
| Queue basse CVaR20 | 66.5 % |
| Fin Tour 8 | 20.8 % |
| Fin Sommeil (Rêves rang 1) | 22.9 % |
| Fin Éveil (Gardiens A+1) | 56.3 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 6.08 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 5910 | 71.0 % | 51.4 % | 63.8 % | 13.3 % | 22.9 % | 0.0 % |
| `B1` | 5910 | 76.7 % | 65.9 % | 23.9 % | 15.5 % | 60.6 % | 0.0 % |
| `B2` | 5910 | 80.0 % | 70.1 % | 3.9 % | 37.7 % | 58.5 % | 0.0 % |
| `B2_OPEN` | 5910 | 83.8 % | 74.5 % | 7.2 % | 32.2 % | 60.6 % | 0.0 % |
| `B3` | 1182 | 87.4 % | 78.6 % | 27.5 % | 38.8 % | 33.8 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +7.65 pts (sur 591 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +23.6 pts, sommeil: +1.1 pts, eveil: -24.7 pts, effondrement: -0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N3-ERI` : B3=92.4 % vs B2=69.7 % (`+22.7 pts`)
  - `N3-EMI` : B3=84.9 % vs B2=62.1 % (`+22.7 pts`)
  - `N3-HMI` : B3=95.5 % vs B2=72.7 % (`+22.7 pts`)
  - `N5-ERMIO` : B3=88.2 % vs B2=68.2 % (`+20.0 pts`)
  - `N4-ERMI` : B3=84.1 % vs B2=64.8 % (`+19.3 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 2520 | 84.3 % | 69.8 % | 17.7 % | 6.5 % | 75.8 % | 0.0 % |
| 4J | 5670 | 76.9 % | 61.0 % | 27.4 % | 13.7 % | 58.8 % | 0.0 % |
| 5J | 9072 | 77.6 % | 62.7 % | 27.4 % | 24.8 % | 47.8 % | 0.0 % |
| 6J | 7560 | 78.3 % | 64.6 % | 22.2 % | 41.0 % | 36.8 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-MRIO` | `N4-MROI` | 10 | 74.6 % | 0.0 % | 80.0 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 10 | 74.8 % | 60.0 % | 40.0 % | 0.0 % |
| `N5-EOMRI` | `N5-EMROI` | 10 | 74.9 % | 30.0 % | 70.0 % | 0.0 % |
| `N5-HEIMR` | `N5-HEMRI` | 10 | 75.1 % | 100.0 % | 0.0 % | 0.0 % |
| `N4-EORI` | `N4-EROI` | 10 | 75.2 % | 10.0 % | 80.0 % | 0.0 % |
| `N6-HEIROM` | `N6-HEMROI` | 10 | 75.4 % | 50.0 % | 50.0 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 10 | 75.9 % | 30.0 % | 70.0 % | 0.0 % |
| `N5-HEMRI` | `N5-HEMRI` | 10 | 76.0 % | 80.0 % | 20.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HEO` | `N3-HEO` | 10 | 93.3 % | 20.0 % | 80.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 10 | 93.0 % | 10.0 % | 0.0 % | 0.0 % |
| `N3-ERO` | `N3-ERO` | 10 | 91.5 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 10 | 91.2 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 10 | 90.0 % | 0.0 % | 90.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 10 | 89.7 % | 30.0 % | 70.0 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 10 | 89.4 % | 10.0 % | 90.0 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 10 | 86.8 % | 70.0 % | 30.0 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`SUITE_MULTI_ETAPES`)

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
| `chaman_2_1` | 124868 | `TAMBOUR` | 82.0 % | 0.68 | OK |
| `choix_case_gardien_3_1` | 17311 | `CASE_3` | 44.6 % | 0.66 | OK |
| `deploiement_nid_4_2` | 151129 | `BUG` | 70.8 % | 0.87 | OK |
| `liberation_depot_3_1` | 3281 | `P2` | 31.4 % | 0.95 | OK |
| `mammifere_duel_2` | 134273 | `PASSER` | 57.0 % | 0.99 | OK |
| `oiseau_choix_jeton_1_1` | 35716 | `GARDE_SABOTAGE_ECAILLE` | 99.0 % | 0.08 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 70883 | `D1_PREMIER` | 50.3 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 70883 | `MAX_DE` | 66.0 % | 0.93 | OK |
| `oiseau_vigie_2` | 263197 | `PASSER` | 55.0 % | 0.87 | OK |
| `piege_accalmie_5_2` | 906 | `P5` | 67.0 % | 0.62 | OK |
| `repousse_6_1` | 505803 | `PASSER` | 93.6 % | 0.34 | ⚠️ FAUX DILEMME |
| `sabotage_cible_3_2` | 72877 | `REFROIDIR_ROUGE` | 58.9 % | 0.98 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 56026 | `PASSER` | 42.5 % | 0.97 | OK |
| `effet:G11_PICK_DEF` | 15843 | `CIBLE_PARCELLE_OU_MACHINE` | 92.0 % | 0.40 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 381 | `REVE` | 62.2 % | 0.96 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 11542 | `PASSER` | 24.6 % | 0.96 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 17858 | `PARCEL` | 98.5 % | 0.11 | ⚠️ FAUX DILEMME |
| `effet:G15_PICK_SRC` | 27418 | `PARCEL` | 62.2 % | 0.62 | OK |
| `effet:G1_CROC_RAY` | 4850 | `CROC` | 96.6 % | 0.21 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 3420 | `TUPLE_5` | 99.0 % | 0.08 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 16823 | `REDRESSER` | 48.7 % | 0.93 | OK |
| `effet:G4_REDRESSER` | 7820 | `VAL_2` | 46.3 % | 0.82 | OK |
| `effet:G6_COOL_OR_BACK` | 8487 | `REFROIDIR` | 63.8 % | 0.94 | OK |
| `effet:G7_DUEL_MOVE` | 13836 | `CIBLE_PARCELLE_OU_MACHINE` | 98.0 % | 0.14 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 17345 | `TUPLE_5` | 98.3 % | 0.12 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 7817 | `VAL_1` | 36.9 % | 0.85 | OK |
| `effet:M1_FLIP_DUEL` | 4621 | `RETOURNER_TERRITOIRE` | 87.4 % | 0.55 | OK |
| `effet:M3_MOVE_NID` | 24326 | `CIBLE_PARCELLE_OU_MACHINE` | 94.1 % | 0.32 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 10095 | `TUPLE_4` | 99.5 % | 0.05 | ⚠️ FAUX DILEMME |
| `effet:R10_JUMP_BUG_RANK` | 897 | `VAL_0` | 33.3 % | 0.88 | OK |
| `effet:R2_SLIDE_REVE` | 5086 | `VAL_1` | 44.1 % | 0.81 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 799 | `POUSSEE` | 78.2 % | 0.76 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 859 | `VAL_0` | 36.2 % | 0.90 | OK |
| `effet:R5_JUMP_RANK` | 11558 | `VAL_1` | 27.2 % | 0.90 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 1244 | `TUPLE_2` | 90.8 % | 0.44 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 13692 | `ALTERER` | 94.6 % | 0.30 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 6147 | `VAL_1` | 35.4 % | 0.85 | OK |
| `effet:R9_PRE_SLIDE` | 3611 | `VAL_1` | 38.2 % | 0.74 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_audit_equilibrage_local_v7_0__01_comparatif_reglettes_197_b0_b3.jsonl` (12 parties, 737 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `PROFIL_C_V65` | `N5-HRMOI` | `TOUR_8_ATTEINT` | 8 | 10.9 % | 80 |
| `best_score` | `B1` | `PROFIL_B_MEDIAN` | `N3-HEM` | `REVEIL_GARDIENS` | 5 | 100.0 % | 37 |
| `early_sommeil` | `B2_OPEN` | `PROFIL_B_MEDIAN` | `N3-HEM` | `REVE_RANG_1` | 5 | 100.0 % | 32 |
| `eveil_success` | `B0` | `PROFIL_A_V7` | `N3-HEO` | `REVEIL_GARDIENS` | 5 | 100.0 % | 30 |
| `tour8_clutch` | `B0` | `PROFIL_B_MEDIAN` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `b3_vs_b2_outlier` | `B3` | `PROFIL_A_V7` | `N3-ERI` | `REVEIL_GARDIENS` | 6 | 87.9 % | 42 |
| `v65_curupira_rank1` | `B2` | `PROFIL_B_MEDIAN` | `N6-HOMERI` | `REVE_RANG_1` | 5 | 77.3 % | 61 |
| `v65_duel_lock_enter_leave` | `B3` | `PROFIL_B_MEDIAN` | `N4-HMOR` | `TOUR_8_ATTEINT` | 8 | 75.0 % | 69 |
| `v65_tapir_bourbier` | `B2` | `PROFIL_A_V7` | `N4-HMIR` | `REVEIL_GARDIENS` | 6 | 79.5 % | 52 |
| `v65_ratissage_rush` | `B2` | `PROFIL_C_V65` | `N5-HRMOI` | `TOUR_8_ATTEINT` | 8 | 60.0 % | 84 |
| `v65_void_strikes_p1` | `B3` | `PROFIL_A_V7` | `N6-HRMEOI` | `TOUR_8_ATTEINT` | 8 | 90.9 % | 106 |
| `collapse_worst` | `B0` | `PROFIL_C_V65` | `N5-HROMI` | `TOUR_8_ATTEINT` | 8 | 12.7 % | 80 |

## 9. Récapitulatif de la suite orchestrée

| Étape | Parties | Survie | Alertes critiques | Alertes vigilance | Rapport |
|---|---:|---:|---:|---:|---|
| `01_comparatif_reglettes_197_b0_b3` | 24822 | 78.3 % | 0 | 16 | `docs/rapports/rapport_audit_equilibrage_local_v7_0__01_comparatif_reglettes_197_b0_b3.md` |
| `02_solo_et_loo_30_tuiles` | 12702 | 81.2 % | 0 | 18 | `docs/rapports/rapport_audit_equilibrage_local_v7_0__02_solo_et_loo_30_tuiles.md` |
| `03_agentivite_et_palette` | 394 | 81.5 % | 0 | 19 | `docs/rapports/rapport_audit_equilibrage_local_v7_0__03_agentivite_et_palette.md` |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` | `PROFIL_B_MEDIAN` | `PROFIL_C_V65` |
|---|---:|---:|---:|
| Survie moyenne finale | 81.55 % | 79.88 % | 78.58 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 72.81 % (PASS) | 70.38 % (PASS) | 67.79 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 18.79 pts (PASS) | 22.05 pts (PASS) | 24.39 pts (PASS) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 4.50 pts (PASS) | 4.63 pts (PASS) | 5.22 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | +7.96 pts (FAIL) | +7.41 pts (FAIL) | +7.58 pts (FAIL) |
| Dette mémoire (`== 0`) | 0 (PASS) | 0 (PASS) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` | `PROFIL_B_MEDIAN` | `PROFIL_C_V65` |
|---|---:|---:|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 81.75 % | 80.10 % | 78.73 % |
| Quantile `P20` (20e centile) | 76.36 % | 74.55 % | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 13.80 pts [19.25; 26.74] | 16.20 pts [21.39; 30.18] | 18.94 pts [24.24; 32.12] |
| Gain `B2 - B1` / `B2_OPEN - B2` | +2.57 pts / +4.07 pts | +3.48 pts / +3.80 pts | +3.85 pts / +3.55 pts |
| 30 assises Humains sans Entités (survie / Sommeil) | 81.26 % / 8.33 % | 79.36 % / 6.00 % | 77.33 % / 10.67 % |
| Focus `M—H—I` (survie / Sommeil) | 86.06 % / 0.00 % | 81.21 % / 0.00 % | 77.88 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 60.41 % / 71.22 % | 58.98 % / 69.09 % | 55.99 % / 67.21 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 90.00 % / 80.00 % / 90.00 % | 100.00 % / 90.00 % / 90.61 % | 100.00 % / 80.00 % / 87.58 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 13.04 % (8.14% + 4.91%) | 10.72 % (4.98% + 5.74%) | 10.71 % (4.48% + 6.23%) |
| Taux de Ratissage (parties / tour moyen) | 4.72 % (T3.08) | 12.18 % (T2.93) | 20.76 % (T2.84) |
| Manipulations physiques (repère `< 537`) | 421.28 (PASS) | 429.92 (PASS) | 436.77 (PASS) |
| Ratio gestes / décision (repère `< 2,56`) | 2.19 (PASS) | 2.21 (PASS) | 2.22 (PASS) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 15 (PASS) | 14 (PASS) | 14 (PASS) |

### Écarts appariés CRN entre profils de Réglette

| Paire CRN | Δ Survie (IC 95 %) | Δ Acte 1 | Δ CVaR20 | Δ Éveil | Δ Sommeil | Δ Fins T5 | Δ Blancs | Δ Ratissage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `PROFIL_A_V7_minus_PROFIL_C_V65` | +2.97 pts [+2.61; +3.33] | +3.02 pts | +5.02 pts | +4.42 pts | -3.04 pts | +4.01 pts | +2.33 pts | -16.04 pts |
| `PROFIL_B_MEDIAN_minus_PROFIL_C_V65` | +1.30 pts [+0.97; +1.64] | +1.37 pts | +2.59 pts | +2.99 pts | -2.43 pts | +1.88 pts | +0.01 pts | -8.58 pts |
| `PROFIL_A_V7_minus_PROFIL_B_MEDIAN` | +1.67 pts [+1.35; +1.99] | +1.65 pts | +2.43 pts | +1.43 pts | -0.61 pts | +2.13 pts | +2.32 pts | -7.46 pts |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) | `PROFIL_B_MEDIAN` (Éveil / T5 / Survie) | `PROFIL_C_V65` (Éveil / T5 / Survie) |
|---|---:|---:|---:|
| `3J` | 81.00% / 75.00% / 86.23% | 81.00% / 74.50% / 84.79% | 79.00% / 67.50% / 84.14% |
| `4J` | 75.11% / 63.33% / 80.28% | 71.56% / 60.00% / 78.01% | 69.33% / 56.44% / 76.43% |
| `5J` | 59.86% / 69.86% / 80.89% | 58.33% / 68.06% / 79.46% | 54.58% / 67.50% / 78.09% |
| `6J` | 43.17% / 77.50% / 81.73% | 43.00% / 75.33% / 80.16% | 40.00% / 74.83% / 78.92% |
| `A=0` | 0.00% / 0.00% / 93.03% | 0.00% / 10.00% / 91.82% | 0.00% / 0.00% / 92.12% |
| `A=1` | 68.89% / 71.11% / 81.46% | 66.11% / 67.22% / 79.87% | 63.33% / 66.11% / 78.49% |
| `A=2` | 65.00% / 70.00% / 81.17% | 62.36% / 68.61% / 79.13% | 60.42% / 66.94% / 77.91% |
| `A=3` | 56.42% / 72.74% / 81.72% | 56.04% / 70.28% / 80.28% | 52.26% / 68.21% / 78.92% |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `394` sur `197` assises (`3152` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.66** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **40.9 %** | Moments sur rail unique : **56.4 %** | Choix cosmétiques : **3.2 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **2.82** orientations viables (`±0.19` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **48.0 %** | Sièges monorail (`1` voie) : **31.7 %** | Renouvellement des tuiles (Jaccard) : **8.1 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **66.2 %** des donnes (`±5.31 pts` IC95 ; vers Sommeil : **58.9 %**, vers Éveil : **65.5 %**) | Amplitude de bascule des canaux défensifs : **31.2 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+5.84 pts** (`±0.55 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **2.20 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 606 | 2.00 | 1.92 | **1.38** | 37.6 % | 59.1 % |
| Étape 2.1 — Pose du 1er Défenseur | 2447 | 11.02 | 3.51 | **1.46** | 38.8 % | 61.0 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 4053 | 23.37 | 3.92 | **2.03** | 56.2 % | 43.7 % |
| Étape 3.1 — Construction & Dépôt | 405 | 6.67 | 1.52 | **1.08** | 8.4 % | 83.9 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 1997 | 7.01 | 2.53 | **1.73** | 38.2 % | 51.1 % |
| Étape 4 — Nids & déploiement d'Insectes | 1098 | 8.65 | 2.87 | **1.79** | 59.1 % | 39.2 % |
| Étape 5 — Attaques & Piège d'accalmie | 417 | 17.14 | 2.46 | **1.75** | 47.0 % | 46.3 % |
| Étape 6 — Ménage & Repousse | 1487 | 2.67 | 2.00 | **1.01** | 1.0 % | 99.0 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 56 | 1.28 | **2.75** | 30.4 % | 8.8 % | 30.6 pts | 69.6 % | +6.14 pts |
| **Rivières** (`R`) | 65 | 1.62 | **2.88** | 36.9 % | 8.8 % | 32.5 pts | 66.2 % | +8.05 pts |
| **Oiseau** (`O`) | 78 | 2.08 | **2.63** | 34.6 % | 7.9 % | 31.7 pts | 64.1 % | +6.75 pts |
| **Humains** (`H`) | 63 | 1.48 | **2.86** | 31.8 % | 8.5 % | 30.6 pts | 82.5 % | +3.55 pts |
| **Entités** (`E`) | 68 | 1.54 | **2.97** | 27.9 % | 8.6 % | 30.3 pts | 67.7 % | +5.25 pts |
| **Insectes** (`I`) | 64 | 1.52 | **2.86** | 28.1 % | 6.1 % | 31.6 pts | 48.4 % | +5.12 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **81.2 %** | 39.1 % | 2.5 % | 48.2 % | 49.2 % | 22.9 % | 3.7 % | 37.5 % | 29.4 % | 1.9 % | 4.5 % | 4.0/6.5/1.6 |
| Parade & tenue de terrain | **80.7 %** | 31.7 % | 2.3 % | 41.9 % | 55.8 % | 26.2 % | 3.5 % | 36.2 % | 27.8 % | 1.7 % | 4.5 % | 4.0/6.5/1.6 |
| Pièges & embuscade | **81.0 %** | 33.5 % | 1.5 % | 44.9 % | 53.5 % | 24.2 % | 3.9 % | 37.7 % | 28.6 % | 1.7 % | 3.9 % | 4.0/6.5/1.6 |
| Sabotage & refroidissement | **80.8 %** | 34.8 % | 1.0 % | 45.2 % | 53.8 % | 22.3 % | 3.8 % | 42.2 % | 26.8 % | 1.4 % | 3.4 % | 4.0/6.5/1.6 |
| Rêves & Sommeil | **81.4 %** | 42.1 % | 0.2 % | 52.0 % | 47.7 % | 19.4 % | 3.4 % | 36.3 % | 35.3 % | 1.0 % | 4.5 % | 4.0/6.5/1.6 |
| Gardiens & Éveil | **80.6 %** | 33.5 % | 1.8 % | 45.4 % | 52.8 % | 23.8 % | 4.2 % | 37.8 % | 28.0 % | 1.3 % | 4.8 % | 4.0/6.5/1.6 |
| Repousse & Essaim | **83.7 %** | 67.3 % | 11.2 % | 37.3 % | 51.5 % | 19.8 % | 3.5 % | 35.5 % | 25.6 % | 10.2 % | 5.3 % | 4.2/5.9/1.6 |
| Référence passive (sans anticipation) | **80.1 %** | — | 5.6 % | 41.6 % | 52.8 % | 26.7 % | 3.1 % | 34.2 % | 28.5 % | 2.4 % | 5.0 % | 4.1/6.4/1.6 |
