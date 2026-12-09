# Rapport d'analyse — `smoke_v8_1_coeur_blanc`

- **Campagne** : `smoke_v8_1_coeur_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T00:24:06Z` | **Mode** : `4` | **Parties simulées** : `192`
- **Tables** : `BALANCED_CIRCLES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_smoke_v8_1_coeur_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_smoke_v8_1_coeur_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (19.6 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 2.4 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (16.9 pts : 3J=10.4% vs 6J=27.3%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HEM à 4.5 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (33.3 pts : N3-HEM=4.5% vs N6-HEMROI=37.9%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (5.13 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 19.6 % |
| Queue basse CVaR20 | 2.4 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 19.6 % | 19.6 % | +0.00 pts (`IC95 [+0.00, +0.00] pts`) |
| Queue basse CVaR20 | 2.4 % | 2.4 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 5.7 % | 5.73 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 656.6 | 656.6 | +0.0 |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 36.78 (74.3 %) / 36.78 | 0.0 % | 1.59 / 1.59 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.15` · Rêves `0.02` · Nids `0.21`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`3` assises, `6` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `14.6 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 2 | 29.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 12 | 21.4 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 18 | 24.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 6 | 14.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 12 | 21.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 14 | 28.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.75` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.97` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.28` · *La fumée du cigare (Rêves)* `0.34` · *Nids* `0.34` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.00` (survie `21.6 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.50` (survie `18.2 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 32 | 6.2 % | 1.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B1` | 32 | 13.7 % | 2.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 32 | 23.4 % | 7.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2_OPEN` | 32 | 31.6 % | 7.9 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_COURSE` | 32 | 17.6 % | 1.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_PREPA` | 32 | 25.1 % | 4.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 48 | 10.4 % | 0.2 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 4J | 48 | 17.8 % | 3.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 48 | 22.9 % | 3.9 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 48 | 27.3 % | 9.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (16 assises / 13 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HEM` | `N3-HEM` | 2 | 4.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMRI` | `N4-HMRI` | 2 | 11.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-ERI` | `N3-ERI` | 2 | 16.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 2 | 16.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HRIMEO` | `N6-HEMROI` | 2 | 17.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HREO` | `N4-HERO` | 2 | 18.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMERO` | `N5-HEMRO` | 2 | 20.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOI` | `N3-HOI` | 2 | 22.7 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HEMROI` | `N6-HEMROI` | 2 | 37.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMOEI` | `N5-HEMOI` | 2 | 37.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EMOIR` | `N5-EMROI` | 2 | 37.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMOREI` | `N6-HEMROI` | 2 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-MROI` | `N4-MROI` | 2 | 29.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEIRMO` | `N6-HEMROI` | 2 | 25.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-EMOI` | `N4-EMOI` | 2 | 23.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEIMR` | `N5-HEMRI` | 2 | 22.7 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 960 | `POSER_CROC` | 28.5 % | 0.93 | OK |
| `choix_case_gardien_3_1` | 100 | `CASE_3` | 41.0 % | 0.83 | OK |
| `eclosion_nid_4_3a` | 1950 | `ADJACENT` | 83.3 % | 0.52 | OK |
| `mammifere_duel_2` | 1637 | `PASSER` | 71.5 % | 0.86 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 440 | `ANCRAGE_346` | 70.0 % | 0.88 | OK |
| `oiseau_vigie_1_3` | 1047 | `RAYON_ALLIE` | 76.5 % | 0.79 | OK |
| `sabotage_cible_4_2` | 275 | `ABATTEUSE` | 58.9 % | 0.98 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_smoke_v8_1_coeur_blanc.jsonl` (6 parties, 471 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N4-HMRI` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 64 |
| `best_score` | `B2_OPEN` | `BASE` | `N5-HMERO` | `TOUR_8_ATTEINT` | 8 | 58.2 % | 82 |
| `tour8_clutch` | `B_PREPA` | `BASE` | `N5-HMOEI` | `TOUR_8_ATTEINT` | 8 | 50.9 % | 80 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 28.8 % | 107 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-EMOIR` | `TOUR_8_ATTEINT` | 8 | 38.2 % | 86 |
| `collapse_worst` | `B_COURSE` | `BASE` | `N3-HOI` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 52 |

## Référentiel d'Évaluation V8.1 (`V8.1-Blanc` — Cible 50 % Double Horizon T8)

- **Couverture** : `32` assises orientées · `32` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8.1 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 480 (V8.1-Blanc) | **647.22** | `[599.38 ; 695.06]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 62 | **80.90** | `[74.92 ; 86.88]` | **REJECTED** |
| `C1_3_INTERRUPTS_ETAPE5` | `AXE_1` | Zéro interruption de choix en Étape 5 (0 Défenseur couché) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_5_ZERO_FRAPPE_BLANC` | `AXE_1` | Zéro Frappe à blanc (blank_strikes_pct == 0.0 %) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_6_ZERO_SOMMEIL_BLANC` | `AXE_1` | 0.0 % de Sommeil du Patron sur le Cœur V8.1 à blanc | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %) | **23.47** | `[19.14 ; 27.79]` | **REJECTED** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des 20 % pires parties CVaR 20 % dans [25.0 %, 40.0 %] | **7.42** | `[4.83 ; 13.02]` | **REJECTED** |
| `C2_3_EFFONDREMENT_ZERO` | `AXE_2` | Effondrement total (0 arbre debout) <= 6.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_4_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **10.80** | `[6.48 ; 15.11]` | **REJECTED** |
| `C2_5_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 5.0 pts | **14.77** | `[3.38 ; 26.16]` | **INCONCLUSIVE** |
| `C2_6_ECART_PEUPLES_M4_1` | `AXE_2` | Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts | **11.11** | `[11.11 ; 11.11]` | **REJECTED** |
| `C2_7_COMPETENCE_B2_B1` | `AXE_2` | Gain de coopération B2 - B1 >= +12.0 pts | **13.22** | `[8.56 ; 17.88]` | **INCONCLUSIVE** |
| `C2_8_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **7.28** | `[3.67 ; 10.88]` | **REJECTED** |
| `C3_1_TOUR8_ARRIVEE` | `AXE_3` | Parties arrivant au Tour 8 dans [80.0 %, 95.0 %] | **100.00** | `[100.00 ; 100.00]` | **REJECTED** |
| `C3_2_ECLAIRS_T1_T4_B2` | `AXE_3` | Victoires éclairs T1–T4 sous B2 <= 1.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_3_ECLAIRS_T1_T4_COURSE` | `AXE_3` | Victoires éclairs T1–T4 sous B_Course <= 5.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_4_MACHINES_P4_T5` | `AXE_3` | Machines survivantes en p >= 4 fin Tour 5 >= 50.0 % | **57.64** | `[57.64 ; 57.64]` | **VALIDATED** |
| `C3_5_PERTES_ACTE3` | `AXE_3` | Part des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **43.66** | `[41.01 ; 45.54]` | **REJECTED** |
| `C3_6_SAUT_ATTAQUES_T6` | `AXE_3` | Saut d'attaques effectives (T2–5 -> T6–8) >= +0.70 frappe/tour | **0.62** | `[0.62 ; 0.62]` | **REJECTED** |
| `C3_7_PARADOXE_EVEIL` | `AXE_3` | Gain Double Horizon Éveil E[Clôture - T8] >= +3.5 pts | **0.00** | `[0.00 ; 0.00]` | **REJECTED** |
| `C3_8_RENDEMENT_SOUCHES_M7_2` | `AXE_3` | Rendement final des Souches M7.2 >= 55.0 % | **27.08** | `[27.08 ; 27.08]` | **REJECTED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Dilemmes du Cœur

- **Gestes/partie** : **647.2** (`[599.4 ; 695.1]`, soit **-3.3 %** vs V7.4 `669`).
- **Gestes/tour** : **80.9** · **Gestes/décision** : **4.91** · **Interruptions Étape 5** : **0** · **Violations M11.1** : **0** · **Frappes à blanc** : `0.0 %`.
- **Dilemmes natifs** : Oiseau Marche `32.5 %` · Vigie hors O `77.2 %` · Accalmie Acte 2 Piège `88.2 %` vs Enraciner `11.8 %` · Éclosion sur Nid `32.4 %` · Maintien Rêve col. 1 Acte 2 `0.0 %`.
- **Modes des Rêves (2 places)** : Mode Dérive **`51.8 %`** (dont fallback 2 pions `15.5 %`) vs Mode Étouffement **`48.2 %`** · Auto-Repousse col. 1 `0.03/partie`.
- **Marche arrière (`E`)** : `2.21` Envoûtements/partie avec `E` (`53` total) · Parés/Piégés `67.9 %` · Percées arrière `26.4 %` · Reculs effectifs `88.7 %` · Sur place `9.4 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **23.47 %** (`[19.14 ; 27.79]`) · **CVaR 20 %** : **7.42 %** · **Effondrement 0 arbre** : **0.00 %** · **Dispersion brute** : `50.00 pts` (`0.00 pts` EB).
- **Échelle de compétence** : `B0 = 6.22` % · `B1 = 10.25` % · **`B2 − B1 = +13.22 pts`** (`[8.56 ; 17.88]`) · **`B3 − B2 = +7.28 pts`**.
- **Chiralité (`16` paires Direct/Miroir)** : écart moyen **10.80 pt** (max `24.24 pts`) · Débordements `col. 2 ↻` = `66` vs `col. 5 ↺` = `65`.
- **Shapley M4.1 à blanc (écart `11.11 pts`)** : `M`: **-1.77 pt** · `R`: **+0.74 pt** · `H`: **-5.90 pt** · `E`: **-2.84 pt** · `I`: **+4.55 pt** · `O`: **+5.21 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Dynamique T1–T7

- **Acte 3** : `57.6 %` machines `p >= 4` fin T5 (`65.3 %` sur/à 1 du Dernier Rempart) · **43.7 %** des pertes en T6–T8 (`x1.29`) · saut `T2–5 -> T6–8` **`+0.62`** att. eff./tour · rendement Souches `27.1 %`.
- **Fins B2** : Tour 8 `100.0 %` · Sommeil `0.0 %` · Éveil `0.0 %` · **Gain Double Horizon M9.2** : **+0.00 pts** (Sommeil `+0.00`, Éveil `+0.00`).
- **Horloge des Rêves (calibrage F2 Sommeil)** : Fin T6 rang moyen **5.22** (`1.41` actifs, `0.00` enracinés) · Fin T7 rang moyen **5.08** (`1.50` actifs, `0.00` enracinés).
- **Postures** : `B_Course` fins anticipées `0.0 %` (réussie `0.0 %`, échouée T8 `17.5 %`) vs `B_Prepa` `25.1 %` (anticipées `0.0 %`).

| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |
| :--- | :---: | :---: | :---: | :--- |
| `A1_AVEC_I` | `4` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `A1_SANS_I` | `2` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `H_E_I` | `12` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `AUTRES` | `14` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `GLOBAL` | `32` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |

### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)

| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |
| :--- | :---: | :---: | :---: | :---: |
| **SABOTAGE** | `1.12` | `0.09` | `0.03` | **33.3 %** |
| **REVE** | `3.44` | `0.78` | `0.09` | **12.0 %** |
| **INSECTE** | `15.44` | `1.81` | `0.34` | **19.0 %** |
| **PIEGEAGE** | `3.44` | `0.44` | `0.16` | **35.7 %** |
| **PARADE** | `13.75` | `2.16` | `0.44` | **20.3 %** |
| **ALERTE** | `27.47` | `0.66` | `0.12` | **19.0 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **83.3 %** | **66.7 %** | `20.0 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **25.0 %** | **8.3 %** | `0.0 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **70.0 %** | **40.0 %** | `0.0 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **0.0 %** | **0.0 %** | `0.0 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **0.0 %** | **0.0 %** | `0.0 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **87.5 %** | **62.5 %** | `0.0 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **50.0 %** | **33.3 %** | `0.0 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **41.7 %** | **16.7 %** | `0.0 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **62.5 %** | **0.0 %** | `40.0 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **40.0 %** | **10.0 %** | `25.0 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **20.0 %** | **10.0 %** | `0.0 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **16.7 %** | **0.0 %** | `100.0 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **33.3 %** | **33.3 %** | `0.0 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **80.0 %** | **60.0 %** | `12.5 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **80.0 %** | **40.0 %** | `0.0 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **87.5 %** | **0.0 %** | `71.4 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **0.0 %** | **0.0 %** | `0.0 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **75.0 %** | **0.0 %** | `11.1 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **62.5 %** | **0.0 %** | `0.0 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **40.0 %** | **0.0 %** | `0.0 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **70.0 %** | **0.0 %** | `28.6 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **50.0 %** | **8.3 %** | `0.0 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **60.0 %** | **0.0 %** | `0.0 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **33.3 %** | **0.0 %** | `0.0 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **33.3 %** | **0.0 %** | `75.0 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **33.3 %** | `0.0 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **0.0 %** | `60.0 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **10.0 %** | `40.0 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **30.0 %** | `0.0 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **16.7 %** | `0.0 %` |
