# Rapport d'analyse — `suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite`

- **Campagne** : `suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:14:32Z` | **Mode** : `4` | **Parties simulées** : `115 836`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (22.4 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 5.2 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (15.3 pts : 3J=12.3% vs 6J=27.6%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-EMR à 10.7 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (24.9 pts : N3-EMR=10.7% vs N6-HORMEI=35.5%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.93 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 22.4 % |
| Queue basse CVaR20 | 5.2 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 22.4 % | 22.4 % | -0.01 pts (`IC95 [-0.01, -0.00] pts`) |
| Queue basse CVaR20 | 5.2 % | 5.2 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 3.3 % | 3.33 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 699.0 | 699.0 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `50` parties (`0.0 %` du total) — survie à la clôture `40.7 %` → survie au Tour 8 `25.3 %` (usure post-victoire `-15.42 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.80 (74.2 %) / 39.80 | 0.0 % | 1.59 / 1.59 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.16` · Rêves `0.01` · Nids `0.27`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 394 | +6.13 pts | +6.13 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.8 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `1728` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `18.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 672 | 19.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 5760 | 22.3 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 12480 | 26.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 96 | 17.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 1728 | 18.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 6912 | 22.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 10176 | 28.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.06` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.05` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.31` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.17` (survie `21.1 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.84` (survie `19.6 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 18912 | 9.3 % | 1.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B1` | 18912 | 15.6 % | 4.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 18912 | 25.2 % | 10.7 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2_OPEN` | 18912 | 35.1 % | 18.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B3` | 2364 | 31.3 % | 16.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_COURSE` | 18912 | 21.1 % | 6.3 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| `B_PREPA` | 18912 | 26.7 % | 9.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +6.13 pts (sur 394 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +0.0 pts, sommeil: +0.0 pts, eveil: +0.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-HOIE` : B3=38.6 % vs B2=18.2 % (`+20.5 pts`)
  - `N6-HEIMRO` : B3=44.2 % vs B2=25.8 % (`+18.4 pts`)
  - `N6-HMERIO` : B3=42.2 % vs B2=23.7 % (`+18.4 pts`)
  - `N4-MIRO` : B3=33.3 % vs B2=15.5 % (`+17.8 pts`)
  - `N3-MIR` : B3=33.8 % vs B2=16.2 % (`+17.7 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 11760 | 12.3 % | 0.0 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| 4J | 26460 | 17.8 % | 3.4 % | 100.0 % | 0.0 % | 0.1 % | 0.0 % |
| 5J | 42336 | 23.6 % | 7.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 35280 | 27.6 % | 10.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EMR` | `N3-EMR` | 48 | 10.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 48 | 11.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 48 | 11.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRE` | `N3-HER` | 48 | 11.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 48 | 12.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 48 | 12.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 48 | 12.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOR` | `N3-ERO` | 48 | 13.0 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HORMEI` | `N6-HEMROI` | 48 | 35.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HROMIE` | `N6-HEMROI` | 48 | 34.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HORMIE` | `N6-HEMROI` | 48 | 34.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEORMI` | `N6-HEMROI` | 48 | 33.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMRIE` | `N6-HEMROI` | 48 | 33.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMREI` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMROIE` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEROM` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 623825 | `POSER_CROC` | 29.7 % | 0.93 | OK |
| `choix_case_gardien_3_1` | 69948 | `CASE_3` | 43.2 % | 0.81 | OK |
| `eclosion_nid_4_3a` | 1268229 | `ADJACENT` | 81.3 % | 0.56 | OK |
| `mammifere_duel_2` | 1008990 | `PASSER` | 69.4 % | 0.89 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 337109 | `ANCRAGE_346` | 61.1 % | 0.96 | OK |
| `oiseau_vigie_1_3` | 749249 | `RAYON_ALLIE` | 79.1 % | 0.74 | OK |
| `sabotage_cible_4_2` | 170321 | `ABATTEUSE` | 56.0 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.jsonl` (18 parties, 1435 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B1` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 53 |
| `best_score` | `B_COURSE` | `BASE` | `N5-HEIRO` | `TOUR_8_ATTEINT` | 8 | 49.1 % | 86 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-EIM` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 51 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 67 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-HOIE` | `TOUR_8_ATTEINT` | 8 | 56.8 % | 71 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HEIOM` | `TOUR_8_ATTEINT` | 8 | 29.1 % | 93 |
| `v65_duel_lock_enter_leave` | `B3` | `BASE` | `N5-HIRMO` | `TOUR_8_ATTEINT` | 8 | 27.3 % | 87 |
| `collapse_worst` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 11.4 % | 75 |
| `best_score` | `B_COURSE` | `BASE` | `N4-HIOE` | `TOUR_8_ATTEINT` | 8 | 56.8 % | 71 |
| `eveil_success` | `B_COURSE` | `BASE` | `N5-EROIM` | `TOUR_8_ATTEINT` | 8 | 29.1 % | 83 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 109 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HEIRMO` | `TOUR_8_ATTEINT` | 8 | 36.4 % | 103 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-EIRMO` | `TOUR_8_ATTEINT` | 8 | 21.8 % | 94 |
| `collapse_worst` | `B1` | `BASE` | `N3-HME` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 57 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HMOERI` | `TOUR_8_ATTEINT` | 8 | 68.2 % | 100 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-EMI` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 53 |
| `tour8_clutch` | `B3` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 110 |
| `v73_patron_dismantle` | `B3` | `BASE` | `N4-HRIM` | `TOUR_8_ATTEINT` | 8 | 31.8 % | 72 |

## Référentiel d'Évaluation V8.1 (`V8.1-Blanc` — Cible 50 % Double Horizon T8)

- **Couverture** : `394` assises orientées · `18912` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8.1 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 480 (V8.1-Blanc) | **690.15** | `[679.35 ; 700.95]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 62 | **86.27** | `[84.92 ; 87.62]` | **REJECTED** |
| `C1_3_INTERRUPTS_ETAPE5` | `AXE_1` | Zéro interruption de choix en Étape 5 (0 Défenseur couché) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_5_ZERO_FRAPPE_BLANC` | `AXE_1` | Zéro Frappe à blanc (blank_strikes_pct == 0.0 %) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_6_ZERO_SOMMEIL_BLANC` | `AXE_1` | 0.0 % de Sommeil du Patron sur le Cœur V8.1 à blanc | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %) | **25.19** | `[24.66 ; 25.72]` | **REJECTED** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des 20 % pires parties CVaR 20 % dans [25.0 %, 40.0 %] | **10.68** | `[10.05 ; 11.38]` | **REJECTED** |
| `C2_3_EFFONDREMENT_ZERO` | `AXE_2` | Effondrement total (0 arbre debout) <= 6.0 % | **0.75** | `[0.75 ; 0.75]` | **VALIDATED** |
| `C2_4_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **1.39** | `[1.25 ; 1.53]` | **INCONCLUSIVE** |
| `C2_5_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 5.0 pts | **14.62** | `[13.73 ; 15.51]` | **REJECTED** |
| `C2_6_ECART_PEUPLES_M4_1` | `AXE_2` | Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts | **4.38** | `[4.38 ; 4.38]` | **VALIDATED** |
| `C2_7_COMPETENCE_B2_B1` | `AXE_2` | Gain de coopération B2 - B1 >= +12.0 pts | **10.76** | `[10.41 ; 11.11]` | **REJECTED** |
| `C2_8_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **5.88** | `[5.55 ; 6.22]` | **REJECTED** |
| `C3_1_TOUR8_ARRIVEE` | `AXE_3` | Parties arrivant au Tour 8 dans [80.0 %, 95.0 %] | **99.99** | `[99.99 ; 99.99]` | **REJECTED** |
| `C3_2_ECLAIRS_T1_T4_B2` | `AXE_3` | Victoires éclairs T1–T4 sous B2 <= 1.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_3_ECLAIRS_T1_T4_COURSE` | `AXE_3` | Victoires éclairs T1–T4 sous B_Course <= 5.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_4_MACHINES_P4_T5` | `AXE_3` | Machines survivantes en p >= 4 fin Tour 5 >= 50.0 % | **56.39** | `[56.39 ; 56.39]` | **VALIDATED** |
| `C3_5_PERTES_ACTE3` | `AXE_3` | Part des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **41.14** | `[40.86 ; 41.27]` | **REJECTED** |
| `C3_6_SAUT_ATTAQUES_T6` | `AXE_3` | Saut d'attaques effectives (T2–5 -> T6–8) >= +0.70 frappe/tour | **0.55** | `[0.55 ; 0.55]` | **REJECTED** |
| `C3_7_PARADOXE_EVEIL` | `AXE_3` | Gain Double Horizon Éveil E[Clôture - T8] >= +3.5 pts | **36.36** | `[36.36 ; 36.36]` | **VALIDATED** |
| `C3_8_RENDEMENT_SOUCHES_M7_2` | `AXE_3` | Rendement final des Souches M7.2 >= 55.0 % | **36.43** | `[36.43 ; 36.43]` | **REJECTED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Dilemmes du Cœur

- **Gestes/partie** : **690.1** (`[679.4 ; 701.0]`, soit **+3.2 %** vs V7.4 `669`).
- **Gestes/tour** : **86.3** · **Gestes/décision** : **4.71** · **Interruptions Étape 5** : **0** · **Violations M11.1** : **0** · **Frappes à blanc** : `0.0 %`.
- **Dilemmes natifs** : Oiseau Marche `39.9 %` · Vigie hors O `79.7 %` · Accalmie Acte 2 Piège `69.2 %` vs Enraciner `30.8 %` · Éclosion sur Nid `32.0 %` · Maintien Rêve col. 1 Acte 2 `0.0 %`.
- **Modes des Rêves (2 places)** : Mode Dérive **`51.3 %`** (dont fallback 2 pions `13.4 %`) vs Mode Étouffement **`48.7 %`** · Auto-Repousse col. 1 `0.00/partie`.
- **Marche arrière (`E`)** : `2.07` Envoûtements/partie avec `E` (`31824` total) · Parés/Piégés `56.1 %` · Percées arrière `39.1 %` · Reculs effectifs `81.6 %` · Sur place `15.3 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **25.19 %** (`[24.66 ; 25.72]`) · **CVaR 20 %** : **10.68 %** · **Effondrement 0 arbre** : **0.75 %** · **Dispersion brute** : `24.27 pts` (`22.77 pts` EB).
- **Échelle de compétence** : `B0 = 9.4` % · `B1 = 14.35` % · **`B2 − B1 = +10.76 pts`** (`[10.41 ; 11.11]`) · **`B3 − B2 = +5.88 pts`**.
- **Chiralité (`197` paires Direct/Miroir)** : écart moyen **1.39 pt** (max `4.61 pts`) · Débordements `col. 2 ↻` = `34320` vs `col. 5 ↺` = `36305`.
- **Shapley M4.1 à blanc (écart `4.38 pts`)** : `M`: **+1.81 pt** · `R`: **-2.49 pt** · `H`: **-2.42 pt** · `E`: **+0.73 pt** · `I`: **+1.89 pt** · `O`: **+0.47 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Dynamique T1–T7

- **Acte 3** : `56.4 %` machines `p >= 4` fin T5 (`67.9 %` sur/à 1 du Dernier Rempart) · **41.1 %** des pertes en T6–T8 (`x1.17`) · saut `T2–5 -> T6–8` **`+0.55`** att. eff./tour · rendement Souches `36.4 %`.
- **Fins B2** : Tour 8 `100.0 %` · Sommeil `0.0 %` · Éveil `0.0 %` · **Gain Double Horizon M9.2** : **+36.36 pts** (Sommeil `+0.00`, Éveil `+36.36`).
- **Horloge des Rêves (calibrage F2 Sommeil)** : Fin T6 rang moyen **5.30** (`1.29` actifs, `0.00` enracinés) · Fin T7 rang moyen **5.13** (`1.32` actifs, `0.00` enracinés).
- **Postures** : `B_Course` fins anticipées `0.2 %` (réussie `43.0 %`, échouée T8 `21.1 %`) vs `B_Prepa` `26.7 %` (anticipées `0.0 %`).

| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |
| :--- | :---: | :---: | :---: | :--- |
| `A1_AVEC_I` | `30` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `A1_SANS_I` | `6` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `H_E_I` | `194` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `AUTRES` | `164` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `GLOBAL` | `394` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |

### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)

| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |
| :--- | :---: | :---: | :---: | :---: |
| **SABOTAGE** | `0.94` | `0.06` | `0.01` | **18.2 %** |
| **REVE** | `3.21` | `0.52` | `0.11` | **21.0 %** |
| **INSECTE** | `16.71` | `1.69` | `0.51` | **30.3 %** |
| **PIEGEAGE** | `3.33` | `0.49` | `0.13` | **26.1 %** |
| **PARADE** | `14.38` | `1.86` | `0.50` | **26.8 %** |
| **ALERTE** | `30.02` | `0.49` | `0.09` | **18.7 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **73.9 %** | **52.8 %** | `16.1 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **21.4 %** | **6.1 %** | `17.3 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **62.7 %** | **31.5 %** | `15.5 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **17.0 %** | **9.9 %** | `12.3 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **6.2 %** | **1.5 %** | `12.1 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **78.3 %** | **62.1 %** | `13.0 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **16.9 %** | **9.0 %** | `11.4 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **42.0 %** | **21.8 %** | `14.3 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **60.6 %** | **33.8 %** | `17.9 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **24.2 %** | **11.3 %** | `11.5 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **5.2 %** | **1.7 %** | `17.2 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **13.2 %** | **6.3 %** | `10.8 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **46.2 %** | **33.9 %** | `10.2 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **87.4 %** | **68.2 %** | `16.1 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **74.9 %** | **63.7 %** | `11.1 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **86.1 %** | **0.2 %** | `29.0 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **2.0 %** | **0.0 %** | `20.0 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **85.8 %** | **0.1 %** | `29.8 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **42.1 %** | **0.1 %** | `25.6 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **40.0 %** | **0.0 %** | `25.7 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **76.6 %** | **0.2 %** | `28.7 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **47.0 %** | **0.0 %** | `30.1 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **46.4 %** | **0.1 %** | `31.3 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **37.2 %** | **0.0 %** | `32.1 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **14.2 %** | **0.0 %** | `27.9 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **20.8 %** | `10.1 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **9.1 %** | `29.4 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **11.0 %** | `30.2 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **18.3 %** | `8.9 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **15.2 %** | `16.8 %` |
