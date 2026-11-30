# Rapport d'analyse — `audit_equilibrage_local_v7_0__03_agentivite_et_palette`

- **Campagne** : `audit_equilibrage_local_v7_0__03_agentivite_et_palette` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-11-30T19:41:49Z` | **Mode** : `4` | **Parties simulées** : `394`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_equilibrage_local_v7_0__03_agentivite_et_palette.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_equilibrage_local_v7_0__03_agentivite_et_palette.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.9 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (31.4 pts : N4-EROI=67.0% vs N3-ERO=98.5%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.26 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=559).
- **🟠 VIGILANCE** (`FAUX_DILEMME_PIEGE_ACCALMIE_5_2`) : Faux dilemme v6.4 `piege_accalmie_5_2` : P5 choisi 95.0 % (n=20).
- **🟠 VIGILANCE** (`FAUX_DILEMME_REPOUSSE_6_1`) : Faux dilemme v6.4 `repousse_6_1` : PASSER choisi 98.5 % (n=7341).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 96.9 % (n=257).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G13_DEPOT_OR_PARCEL`) : Faux dilemme d'effet `G13_DEPOT_OR_PARCEL` : PARCEL choisi 100.0 % (n=227).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=69).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=49).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=179).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=245).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=65).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=301).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_RELEVER_DEF`) : Faux dilemme d'effet `M4_RELEVER_DEF` : TUPLE_4 choisi 100.0 % (n=268).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 100.0 % (n=23).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 100.0 % (n=287).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : Moments sur rail unique fréquents (56.4 % > 55 %, 1.66 familles crédibles/décision).
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_R`) : Peuple Rivières (R) : enfermé sur une seule voie dans 36.9 % des donnes.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 81.5 % |
| Queue basse CVaR20 | 72.0 % |
| Fin Tour 8 | 2.8 % |
| Fin Sommeil (Rêves rang 1) | 39.1 % |
| Fin Éveil (Gardiens A+1) | 58.1 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 5.43 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 394 | 81.5 % | 72.0 % | 2.8 % | 39.1 % | 58.1 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 40 | 86.9 % | 78.0 % | 5.0 % | 10.0 % | 85.0 % | 0.0 % |
| 4J | 90 | 80.0 % | 70.2 % | 4.4 % | 27.8 % | 67.8 % | 0.0 % |
| 5J | 144 | 81.0 % | 71.4 % | 3.5 % | 38.9 % | 57.6 % | 0.0 % |
| 6J | 120 | 81.4 % | 73.2 % | 0.0 % | 57.5 % | 42.5 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-EROI` | `N4-EROI` | 2 | 67.0 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 2 | 68.2 % | 100.0 % | 0.0 % | 0.0 % |
| `N5-EMROI` | `N5-EMROI` | 2 | 70.0 % | 0.0 % | 100.0 % | 0.0 % |
| `N5-HEIMR` | `N5-HEMRI` | 2 | 70.0 % | 100.0 % | 0.0 % | 0.0 % |
| `N5-HEOIR` | `N5-HEROI` | 2 | 70.0 % | 50.0 % | 50.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 2 | 70.5 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 2 | 70.5 % | 50.0 % | 50.0 % | 0.0 % |
| `N5-HMIOR` | `N5-HMROI` | 2 | 70.9 % | 0.0 % | 100.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 2 | 98.5 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 2 | 95.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMI` | `N3-HMI` | 2 | 92.4 % | 0.0 % | 100.0 % | 0.0 % |
| `N5-HMREO` | `N5-HEMRO` | 2 | 91.8 % | 50.0 % | 50.0 % | 0.0 % |
| `N5-HEROI` | `N5-HEROI` | 2 | 90.9 % | 50.0 % | 50.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 2 | 90.9 % | 0.0 % | 100.0 % | 0.0 % |
| `N5-HMREI` | `N5-HEMRI` | 2 | 90.0 % | 50.0 % | 50.0 % | 0.0 % |
| `N4-HEOR` | `N4-HERO` | 2 | 89.8 % | 100.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 1739 | `TAMBOUR` | 74.8 % | 0.82 | OK |
| `choix_case_gardien_3_1` | 323 | `CASE_2` | 52.9 % | 1.00 | OK |
| `deploiement_nid_4_2` | 2399 | `BUG` | 59.4 % | 0.97 | OK |
| `liberation_depot_3_1` | 80 | `P2` | 45.0 % | 0.93 | OK |
| `mammifere_duel_2` | 1153 | `PASSER` | 52.4 % | 1.00 | OK |
| `oiseau_choix_jeton_1_1` | 559 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 893 | `D2_SECOND` | 51.2 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 893 | `MAX_DE` | 59.0 % | 0.98 | OK |
| `oiseau_vigie_2` | 4106 | `PASSER` | 59.6 % | 0.87 | OK |
| `piege_accalmie_5_2` | 20 | `P5` | 95.0 % | 0.29 | ⚠️ FAUX DILEMME |
| `repousse_6_1` | 7341 | `PASSER` | 98.5 % | 0.11 | ⚠️ FAUX DILEMME |
| `sabotage_cible_3_2` | 1209 | `RECULER_MOBILE` | 59.1 % | 0.98 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 300 | `M_MOINS_1` | 47.0 % | 0.96 | OK |
| `effet:G11_PICK_DEF` | 257 | `CIBLE_PARCELLE_OU_MACHINE` | 96.9 % | 0.20 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 3 | `FORET` | 66.7 % | 0.92 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 136 | `PASSER` | 21.3 % | 0.96 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 227 | `PARCEL` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G15_PICK_SRC` | 372 | `PARCEL` | 62.6 % | 0.66 | OK |
| `effet:G1_CROC_RAY` | 69 | `CROC` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 49 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 237 | `REDRESSER` | 66.2 % | 0.65 | OK |
| `effet:G4_REDRESSER` | 141 | `VAL_2` | 57.5 % | 0.71 | OK |
| `effet:G6_COOL_OR_BACK` | 118 | `REFROIDIR` | 77.1 % | 0.78 | OK |
| `effet:G7_DUEL_MOVE` | 179 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 245 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 148 | `VAL_2` | 37.8 % | 0.99 | OK |
| `effet:M1_FLIP_DUEL` | 65 | `RETOURNER_TERRITOIRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 301 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 268 | `TUPLE_4` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R10_JUMP_BUG_RANK` | 8 | `VAL_2` | 37.5 % | 0.95 | OK |
| `effet:R2_SLIDE_REVE` | 112 | `VAL_1` | 47.3 % | 0.90 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 8 | `POUSSEE` | 100.0 % | 0.00 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 13 | `VAL_3` | 30.8 % | 0.93 | OK |
| `effet:R5_JUMP_RANK` | 253 | `VAL_1` | 26.9 % | 0.93 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 23 | `TUPLE_2` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 287 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 135 | `VAL_2` | 43.0 % | 0.97 | OK |
| `effet:R9_PRE_SLIDE` | 109 | `VAL_1` | 35.8 % | 0.83 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_audit_equilibrage_local_v7_0__03_agentivite_et_palette.jsonl` (6 parties, 325 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N4-HMOR` | `EVEIL` | 5 | 86.4 % | 53 |
| `twin_O_gardiens_eveil` | `B2+GARDIENS_EVEIL` | `BASE` | `N4-HMOR` | `SOMMEIL` | 6 | 86.4 % | 57 |
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N4-HEOR` | `SOMMEIL` | 5 | 88.6 % | 48 |
| `twin_E_repousse_essaim` | `B2+REPOUSSE_ESSAIM` | `BASE` | `N4-HEOR` | `EVEIL` | 5 | 90.9 % | 46 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N4-HORI` | `EVEIL` | 5 | 75.0 % | 50 |
| `twin_O_repousse_essaim` | `B2+REPOUSSE_ESSAIM` | `BASE` | `N4-HORI` | `TOUR_8` | 8 | 84.1 % | 71 |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 81.51 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 71.98 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 31.44 pts (FAIL) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 5.45 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 81.57 % |
| Quantile `P20` (20e centile) | 75.76 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 15.80 pts [29.93; 40.91] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 80.85 % / 13.33 % |
| Focus `M—H—I` (survie / Sommeil) | 92.42 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 58.12 % / 69.54 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 100.00 % / 100.00 % / 86.36 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 13.91 % (8.83% + 5.08%) |
| Taux de Ratissage (parties / tour moyen) | 5.33 % (T3.10) |
| Manipulations physiques (repère `< 537`) | 424.12 (PASS) |
| Ratio gestes / décision (repère `< 2,56`) | 2.19 (PASS) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 14 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 85.00% / 80.00% / 86.89% |
| `4J` | 67.78% / 62.22% / 79.95% |
| `5J` | 57.64% / 64.58% / 81.04% |
| `6J` | 42.50% / 77.50% / 81.44% |
| `A=0` | 0.00% / 0.00% / 95.45% |
| `A=1` | 63.89% / 58.33% / 81.06% |
| `A=2` | 63.89% / 70.14% / 81.34% |
| `A=3` | 53.77% / 71.70% / 81.56% |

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
