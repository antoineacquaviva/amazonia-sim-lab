# Rapport d'analyse — `campagne_v8_1_coeur_blanc`

- **Campagne** : `campagne_v8_1_coeur_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T01:17:09Z` | **Mode** : `4` | **Parties simulées** : `9 850`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v8_1_coeur_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v8_1_coeur_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (22.4 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 5.2 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (15.3 pts : 3J=12.4% vs 6J=27.7%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HRE à 6.8 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (37.1 pts : N3-HRE=6.8% vs N6-HIEROM=43.9%).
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
| Survie moyenne (ratio arbres) | 22.4 % | 22.4 % | -0.01 pts (`IC95 [-0.02, +0.00] pts`) |
| Queue basse CVaR20 | 5.2 % | 5.2 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 3.2 % | 3.21 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 698.9 | 698.9 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `2` parties (`0.0 %` du total) — survie à la clôture `54.2 %` → survie au Tour 8 `16.3 %` (usure post-victoire `-37.88 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.78 (74.2 %) / 39.78 | 0.0 % | 1.57 / 1.57 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.14` · Rêves `0.01` · Nids `0.26`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 394 | +5.66 pts | +5.66 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.4 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `144` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `17.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 56 | 19.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 480 | 22.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 1040 | 26.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 8 | 20.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 144 | 17.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 576 | 22.2 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 848 | 28.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.08` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.06` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.32` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.10` (survie `20.4 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.89` (survie `17.9 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 1576 | 9.1 % | 1.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B1` | 1576 | 15.3 % | 3.8 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |
| `B2` | 1576 | 25.0 % | 10.7 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2_OPEN` | 1576 | 35.4 % | 18.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B3` | 394 | 30.6 % | 15.9 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_COURSE` | 1576 | 21.2 % | 6.5 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |
| `B_PREPA` | 1576 | 26.6 % | 9.7 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +5.66 pts (sur 394 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +0.0 pts, sommeil: +0.0 pts, eveil: +0.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-HORM` : B3=40.9 % vs B2=4.5 % (`+36.4 pts`)
  - `N5-HERIM` : B3=40.0 % vs B2=3.6 % (`+36.4 pts`)
  - `N4-EIOM` : B3=59.1 % vs B2=25.0 % (`+34.1 pts`)
  - `N4-HORI` : B3=47.7 % vs B2=15.9 % (`+31.8 pts`)
  - `N5-EIROM` : B3=43.6 % vs B2=12.7 % (`+30.9 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 1000 | 12.4 % | 0.4 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |
| 4J | 2250 | 17.9 % | 3.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 3600 | 23.6 % | 7.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 3000 | 27.7 % | 10.7 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HRE` | `N3-HER` | 4 | 6.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MRI` | `N3-MRI` | 4 | 6.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 4 | 7.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 4 | 7.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HIR` | `N3-HRI` | 4 | 8.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HORE` | `N4-HERO` | 4 | 9.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HROE` | `N4-HERO` | 4 | 9.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 4 | 9.8 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HIEROM` | `N6-HEMROI` | 4 | 43.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEIOMR` | `N6-HEMROI` | 4 | 43.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIERMO` | `N6-HEMROI` | 4 | 39.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEMOI` | `N5-HEMOI` | 4 | 38.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEMRO` | `N6-HEMROI` | 4 | 38.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HRMOIE` | `N6-HEMROI` | 4 | 37.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMRIOE` | `N6-HEMROI` | 4 | 37.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 4 | 37.3 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 53154 | `POSER_CROC` | 29.6 % | 0.93 | OK |
| `choix_case_gardien_3_1` | 5952 | `CASE_3` | 43.4 % | 0.82 | OK |
| `eclosion_nid_4_3a` | 107924 | `ADJACENT` | 80.9 % | 0.57 | OK |
| `mammifere_duel_2` | 85858 | `PASSER` | 69.4 % | 0.89 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 28761 | `ANCRAGE_346` | 60.8 % | 0.97 | OK |
| `oiseau_vigie_1_3` | 63747 | `RAYON_ALLIE` | 78.6 % | 0.75 | OK |
| `sabotage_cible_4_2` | 14357 | `ABATTEUSE` | 56.1 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v8_1_coeur_blanc.jsonl` (18 parties, 1462 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 48 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HEIMOR` | `TOUR_8_ATTEINT` | 8 | 65.1 % | 106 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-RIO` | `TOUR_8_ATTEINT` | 8 | 21.2 % | 53 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 66 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-HORM` | `TOUR_8_ATTEINT` | 8 | 40.9 % | 69 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HMEOI` | `TOUR_8_ATTEINT` | 8 | 16.4 % | 85 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-HMERO` | `TOUR_8_ATTEINT` | 8 | 32.7 % | 89 |
| `collapse_worst` | `B_COURSE` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 49 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HIEMOR` | `TOUR_8_ATTEINT` | 8 | 63.6 % | 106 |
| `eveil_success` | `B1` | `BASE` | `N4-HMIE` | `TOUR_8_ATTEINT` | 8 | 13.6 % | 75 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N6-HIROME` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 102 |
| `v73_patron_dismantle` | `B3` | `BASE` | `N6-HROIME` | `TOUR_8_ATTEINT` | 8 | 45.5 % | 103 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N4-EOIM` | `TOUR_8_ATTEINT` | 8 | 27.3 % | 70 |
| `collapse_worst` | `B3` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 55 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HMIROE` | `TOUR_8_ATTEINT` | 8 | 62.1 % | 106 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N4-HOME` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 73 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HIEROM` | `TOUR_8_ATTEINT` | 8 | 45.5 % | 102 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N6-HORIEM` | `TOUR_8_ATTEINT` | 8 | 28.8 % | 105 |

## Référentiel d'Évaluation V8.1 (`V8.1-Blanc` — Cible 50 % Double Horizon T8)

- **Couverture** : `394` assises orientées · `1576` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8.1 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 480 (V8.1-Blanc) | **689.86** | `[679.06 ; 700.66]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 62 | **86.23** | `[84.88 ; 87.58]` | **REJECTED** |
| `C1_3_INTERRUPTS_ETAPE5` | `AXE_1` | Zéro interruption de choix en Étape 5 (0 Défenseur couché) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_5_ZERO_FRAPPE_BLANC` | `AXE_1` | Zéro Frappe à blanc (blank_strikes_pct == 0.0 %) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_6_ZERO_SOMMEIL_BLANC` | `AXE_1` | 0.0 % de Sommeil du Patron sur le Cœur V8.1 à blanc | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %) | **24.38** | `[23.72 ; 25.05]` | **REJECTED** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des 20 % pires parties CVaR 20 % dans [25.0 %, 40.0 %] | **9.95** | `[8.97 ; 10.95]` | **REJECTED** |
| `C2_3_EFFONDREMENT_ZERO` | `AXE_2` | Effondrement total (0 arbre debout) <= 6.0 % | **0.57** | `[0.57 ; 0.57]` | **VALIDATED** |
| `C2_4_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **4.41** | `[3.97 ; 4.85]` | **REJECTED** |
| `C2_5_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 5.0 pts | **14.92** | `[13.30 ; 16.55]` | **REJECTED** |
| `C2_6_ECART_PEUPLES_M4_1` | `AXE_2` | Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts | **4.63** | `[4.63 ; 4.63]` | **REJECTED** |
| `C2_7_COMPETENCE_B2_B1` | `AXE_2` | Gain de coopération B2 - B1 >= +12.0 pts | **11.11** | `[9.95 ; 12.27]` | **INCONCLUSIVE** |
| `C2_8_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **6.97** | `[5.89 ; 8.04]` | **REJECTED** |
| `C3_1_TOUR8_ARRIVEE` | `AXE_3` | Parties arrivant au Tour 8 dans [80.0 %, 95.0 %] | **100.00** | `[100.00 ; 100.00]` | **REJECTED** |
| `C3_2_ECLAIRS_T1_T4_B2` | `AXE_3` | Victoires éclairs T1–T4 sous B2 <= 1.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_3_ECLAIRS_T1_T4_COURSE` | `AXE_3` | Victoires éclairs T1–T4 sous B_Course <= 5.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_4_MACHINES_P4_T5` | `AXE_3` | Machines survivantes en p >= 4 fin Tour 5 >= 50.0 % | **56.30** | `[56.30 ; 56.30]` | **VALIDATED** |
| `C3_5_PERTES_ACTE3` | `AXE_3` | Part des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **41.38** | `[40.94 ; 41.68]` | **REJECTED** |
| `C3_6_SAUT_ATTAQUES_T6` | `AXE_3` | Saut d'attaques effectives (T2–5 -> T6–8) >= +0.70 frappe/tour | **0.59** | `[0.59 ; 0.59]` | **REJECTED** |
| `C3_7_PARADOXE_EVEIL` | `AXE_3` | Gain Double Horizon Éveil E[Clôture - T8] >= +3.5 pts | **0.00** | `[0.00 ; 0.00]` | **REJECTED** |
| `C3_8_RENDEMENT_SOUCHES_M7_2` | `AXE_3` | Rendement final des Souches M7.2 >= 55.0 % | **36.69** | `[36.69 ; 36.69]` | **REJECTED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Dilemmes du Cœur

- **Gestes/partie** : **689.9** (`[679.1 ; 700.7]`, soit **+3.1 %** vs V7.4 `669`).
- **Gestes/tour** : **86.2** · **Gestes/décision** : **4.73** · **Interruptions Étape 5** : **0** · **Violations M11.1** : **0** · **Frappes à blanc** : `0.0 %`.
- **Dilemmes natifs** : Oiseau Marche `40.2 %` · Vigie hors O `78.9 %` · Accalmie Acte 2 Piège `71.7 %` vs Enraciner `28.3 %` · Éclosion sur Nid `32.0 %` · Maintien Rêve col. 1 Acte 2 `0.0 %`.
- **Modes des Rêves (2 places)** : Mode Dérive **`58.9 %`** (dont fallback 2 pions `11.1 %`) vs Mode Étouffement **`41.1 %`** · Auto-Repousse col. 1 `0.01/partie`.
- **Marche arrière (`E`)** : `1.95` Envoûtements/partie avec `E` (`2495` total) · Parés/Piégés `55.4 %` · Percées arrière `39.0 %` · Reculs effectifs `82.2 %` · Sur place `14.2 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **24.38 %** (`[23.72 ; 25.05]`) · **CVaR 20 %** : **9.95 %** · **Effondrement 0 arbre** : **0.57 %** · **Dispersion brute** : `37.50 pts` (`11.75 pts` EB).
- **Échelle de compétence** : `B0 = 9.34` % · `B1 = 13.11` % · **`B2 − B1 = +11.11 pts`** (`[9.95 ; 12.27]`) · **`B3 − B2 = +6.97 pts`**.
- **Chiralité (`197` paires Direct/Miroir)** : écart moyen **4.41 pt** (max `18.18 pts`) · Débordements `col. 2 ↻` = `2910` vs `col. 5 ↺` = `3104`.
- **Shapley M4.1 à blanc (écart `4.63 pts`)** : `M`: **+2.12 pt** · `R`: **-2.09 pt** · `H`: **-2.30 pt** · `E`: **-0.15 pt** · `I`: **+2.33 pt** · `O`: **+0.09 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Dynamique T1–T7

- **Acte 3** : `56.3 %` machines `p >= 4` fin T5 (`68.3 %` sur/à 1 du Dernier Rempart) · **41.4 %** des pertes en T6–T8 (`x1.18`) · saut `T2–5 -> T6–8` **`+0.59`** att. eff./tour · rendement Souches `36.7 %`.
- **Fins B2** : Tour 8 `100.0 %` · Sommeil `0.0 %` · Éveil `0.0 %` · **Gain Double Horizon M9.2** : **+0.00 pts** (Sommeil `+0.00`, Éveil `+0.00`).
- **Horloge des Rêves (calibrage F2 Sommeil)** : Fin T6 rang moyen **5.22** (`1.32` actifs, `0.00` enracinés) · Fin T7 rang moyen **5.02** (`1.34` actifs, `0.00` enracinés).
- **Postures** : `B_Course` fins anticipées `0.0 %` (réussie `0.0 %`, échouée T8 `21.0 %`) vs `B_Prepa` `25.9 %` (anticipées `0.0 %`).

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
| **SABOTAGE** | `0.90` | `0.05` | `0.01` | **16.9 %** |
| **REVE** | `3.23` | `0.50` | `0.12` | **23.3 %** |
| **INSECTE** | `16.59` | `1.64` | `0.49` | **29.9 %** |
| **PIEGEAGE** | `3.31` | `0.47` | `0.12` | **24.7 %** |
| **PARADE** | `14.46` | `1.79` | `0.47` | **26.4 %** |
| **ALERTE** | `30.16` | `0.45` | `0.08` | **17.0 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **71.5 %** | **51.8 %** | `14.2 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **21.7 %** | **6.1 %** | `16.2 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **59.4 %** | **27.7 %** | `15.8 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **15.0 %** | **8.8 %** | `13.0 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **5.7 %** | **1.8 %** | `17.2 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **78.1 %** | **60.9 %** | `14.0 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **17.2 %** | **7.8 %** | `9.1 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **43.2 %** | **24.2 %** | `11.3 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **53.1 %** | **30.5 %** | `19.9 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **20.9 %** | **8.0 %** | `14.0 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **5.7 %** | **1.0 %** | `17.2 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **13.1 %** | **6.8 %** | `10.4 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **43.0 %** | **32.2 %** | `7.7 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **85.4 %** | **66.0 %** | `16.2 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **70.3 %** | **59.4 %** | `12.8 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **85.5 %** | **0.0 %** | `26.5 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **2.5 %** | **0.0 %** | `23.1 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **82.6 %** | **0.6 %** | `28.1 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **39.1 %** | **0.6 %** | `27.5 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **42.0 %** | **0.0 %** | `23.3 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **80.7 %** | **0.0 %** | `27.6 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **52.0 %** | **0.4 %** | `36.8 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **47.7 %** | **0.4 %** | `33.6 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **40.0 %** | **0.2 %** | `37.1 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **13.9 %** | **0.0 %** | `22.5 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **21.9 %** | `9.6 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **9.6 %** | `26.8 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **11.5 %** | `33.8 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **19.9 %** | `8.2 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **15.2 %** | `18.8 %` |
