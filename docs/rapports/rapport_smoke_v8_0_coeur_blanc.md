# Rapport d'analyse — `smoke_v8_0_coeur_blanc`

- **Campagne** : `smoke_v8_0_coeur_blanc` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-08T17:07:32Z` | **Mode** : `4` | **Parties simulées** : `192`
- **Tables** : `BALANCED_CIRCLES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_smoke_v8_0_coeur_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_smoke_v8_0_coeur_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.1 pts : 4J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (24.2 pts : N3-HRI=60.6% vs N3-EMI=84.9%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.15 > 1.8).
- **🟠 VIGILANCE** (`V73_VICTOIRES_ACTE1`) : Victoires anticipées dès l'Acte 1 (Tours 1–4) : 6.2 % sur le périmètre focal (B2).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 66.2 % |
| Queue basse CVaR20 | 42.4 % |
| Fin Tour 8 | 57.3 % |
| Fin Sommeil (Rêves rang 1) | 24.0 % |
| Fin Éveil (Gardiens A+1) | 18.8 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.13 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 66.2 % | 63.8 % | -2.43 pts (`IC95 [-3.08, -1.78] pts`) |
| Queue basse CVaR20 | 42.4 % | 40.8 % | -1.65 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | -0.00 pts |
| Durée moyenne | 7.13 tours | 8.00 tours | +0.86 tours |
| Gestes physiques / partie | 542.8 | 542.8 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `82` parties (`42.7 %` du total) — survie à la clôture `75.8 %` → survie au Tour 8 `70.1 %` (usure post-victoire `-5.69 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 11.22 (22.7 %) / 15.59 | 9.4 % | 2.09 / 5.88 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `0.99` · Rêves `0.74` · Nids `0.17`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`31.2 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 3.1 % · T6: 9.4 % · T7: 18.8 %
- **Éveil de la Forêt (`28.1 %`, Acte 1 `6.2 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 6.2 % · T5: 6.2 % · T6: 3.1 % · T7: 12.5 %
- **Fin normale Tour 8** : `40.6 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`4` assises, `8` parties)** : Éveil Acte 1 (`T1–T4`) = `25.00 %` · Éveil total = `50.0 %` · Survie moyenne = `74.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `1` Peuple(s) onirique(s) | 14 | 72.8 % | 28.6 % | 35.7 % | 35.7 % | 14.29 % |
| `2` Peuple(s) onirique(s) | 18 | 77.8 % | 50.0 % | 27.8 % | 22.2 % | 0.00 % |
| Animaux sauvages `a=1` | 8 | 74.7 % | 37.5 % | 12.5 % | 50.0 % | 25.00 % |
| Animaux sauvages `a=2` | 8 | 75.5 % | 75.0 % | 0.0 % | 25.0 % | 0.00 % |
| Animaux sauvages `a=3` | 16 | 76.2 % | 25.0 % | 56.2 % | 18.8 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 19 | `+1.95` | `+2.0` | 1.39 | 2.00 | 84.2 % | 15.8 % | 0.0 % |
| Sommeil du Patron | 10 | `+2.40` | `+3.0` | 1.51 | 2.75 | 90.0 % | 10.0 % | 0.0 % |
| Éveil de la Forêt | 9 | `+1.44` | `+1.0` | 1.13 | 1.00 | 77.8 % | 22.2 % | 0.0 % |
| Déclenchée au `T4` | 2 | `+2.50` | `+2.5` | 0.71 | 0.50 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T5` | 3 | `+1.67` | `+1.0` | 2.08 | 2.00 | 66.7 % | 33.3 % | 0.0 % |
| Déclenchée au `T6` | 4 | `+2.75` | `+3.0` | 1.26 | 0.75 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T7` | 10 | `+1.60` | `+1.0` | 1.35 | 1.75 | 80.0 % | 20.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `6.37` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.12` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.59` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.16` · *La fumée du cigare (Rêves)* `0.31` · *Nids* `0.12` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.25` (survie `70.5 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.75` (survie `73.9 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 32 | 49.8 % | 24.6 % | 87.5 % | 0.0 % | 12.5 % | 0.0 % |
| `B1` | 32 | 58.0 % | 40.7 % | 71.9 % | 15.6 % | 12.5 % | 0.0 % |
| `B2` | 32 | 75.6 % | 63.4 % | 40.6 % | 31.2 % | 28.1 % | 0.0 % |
| `B2_OPEN` | 32 | 79.3 % | 65.5 % | 34.4 % | 28.1 % | 37.5 % | 0.0 % |
| `B_COURSE` | 32 | 72.4 % | 56.1 % | 9.4 % | 68.8 % | 21.9 % | 0.0 % |
| `B_PREPA` | 32 | 62.1 % | 46.2 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 48 | 65.8 % | 43.2 % | 60.4 % | 8.3 % | 31.2 % | 0.0 % |
| 4J | 48 | 63.6 % | 38.4 % | 62.5 % | 25.0 % | 12.5 % | 0.0 % |
| 5J | 48 | 65.7 % | 41.4 % | 58.3 % | 27.1 % | 14.6 % | 0.0 % |
| 6J | 48 | 69.7 % | 47.7 % | 47.9 % | 35.4 % | 16.7 % | 0.0 % |

### Couverture des assises canoniques (16 assises / 13 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HRI` | `N3-HRI` | 2 | 60.6 % | 50.0 % | 50.0 % | 0.0 % |
| `N4-HRMO` | `N4-HMRO` | 2 | 68.2 % | 50.0 % | 0.0 % | 0.0 % |
| `N4-ERIO` | `N4-EROI` | 2 | 69.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-ERO` | `N3-ERO` | 2 | 71.2 % | 0.0 % | 50.0 % | 0.0 % |
| `N6-HMEIOR` | `N6-HEMROI` | 2 | 71.2 % | 100.0 % | 0.0 % | 0.0 % |
| `N4-HMEI` | `N4-HEMI` | 2 | 71.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EMIRO` | `N5-EMROI` | 2 | 74.6 % | 50.0 % | 50.0 % | 0.0 % |
| `N5-HEORM` | `N5-HEMRO` | 2 | 74.6 % | 0.0 % | 50.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EMI` | `N3-EMI` | 2 | 84.9 % | 0.0 % | 100.0 % | 0.0 % |
| `N6-HOREMI` | `N6-HEMROI` | 2 | 81.8 % | 100.0 % | 0.0 % | 0.0 % |
| `N5-HREIO` | `N5-HEROI` | 2 | 81.8 % | 0.0 % | 50.0 % | 0.0 % |
| `N3-HEO` | `N3-HEO` | 2 | 81.8 % | 0.0 % | 50.0 % | 0.0 % |
| `N5-HOMRI` | `N5-HMROI` | 2 | 80.9 % | 100.0 % | 0.0 % | 0.0 % |
| `N6-HEOMRI` | `N6-HEMROI` | 2 | 79.5 % | 0.0 % | 50.0 % | 0.0 % |
| `N4-HEOR` | `N4-HERO` | 2 | 79.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMRIEO` | `N6-HEMROI` | 2 | 78.8 % | 50.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 1650 | `ENRACINER_GARDIEN` | 27.6 % | 0.96 | OK |
| `chaman_2_1` | 1152 | `TAMBOUR` | 53.6 % | 1.00 | OK |
| `choix_case_gardien_3_1` | 119 | `CASE_5` | 39.5 % | 0.75 | OK |
| `eclosion_nid_4_3a` | 1669 | `ADJACENT` | 65.4 % | 0.80 | OK |
| `mammifere_duel_2` | 1022 | `PASSER` | 67.4 % | 0.91 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 487 | `ANCRAGE_346` | 63.7 % | 0.95 | OK |
| `oiseau_vigie_1_3` | 1248 | `RAYON_ALLIE` | 78.8 % | 0.75 | OK |
| `reve_inhalation_4_4` | 544 | `INHALER` | 57.5 % | 0.98 | OK |
| `sabotage_cible_4_2` | 937 | `ABATTEUSE` | 54.5 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_smoke_v8_0_coeur_blanc.jsonl` (6 parties, 495 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N6-HMEIOR` | `TOUR_8_ATTEINT` | 8 | 21.2 % | 96 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HMEIOR` | `TOUR_8_ATTEINT` | 8 | 89.4 % | 100 |
| `early_sommeil` | `B_COURSE` | `BASE` | `N6-HEOMRI` | `TOUR_8_ATTEINT` | 8 | 83.3 % | 97 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N5-HREIO` | `TOUR_8_ATTEINT` | 8 | 87.3 % | 85 |
| `tour8_clutch` | `B0` | `BASE` | `N4-HMEI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N3-ERO` | `TOUR_8_ATTEINT` | 8 | 66.7 % | 53 |

## Référentiel d'Évaluation V8.0 (`V8-C6-Blanc` — Double Horizon T8)

- **Couverture** : `32` assises orientées · `32` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 440 (vs 669 V7.4) | **516.97** | `[465.05 ; 568.88]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 55 | **75.91** | `[69.70 ; 82.12]` | **REJECTED** |
| `C1_3_FIDDLINESS` | `AXE_1` | Ratio gestes / décision réelle <= 2.10 (vs 2.80 V7.4) | **3.94** | `[3.81 ; 4.08]` | **REJECTED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne de la forêt B2 in [70.0 %, 76.0 %] | **74.90** | `[71.82 ; 77.97]` | **INCONCLUSIVE** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des pires parties CVaR 20 % >= 55.0 % | **62.52** | `[55.21 ; 67.85]` | **VALIDATED** |
| `C2_3_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **7.52** | `[3.78 ; 11.26]` | **REJECTED** |
| `C2_4_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 4.0 pts | **5.49** | `[0.00 ; 15.71]` | **INCONCLUSIVE** |
| `C2_5_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **-2.44** | `[-5.70 ; 0.82]` | **VALIDATED** |
| `C3_1_PERTES_ACTE3` | `AXE_3` | Concentration des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **29.94** | `[25.08 ; 32.58]` | **REJECTED** |
| `C3_2_PARADOXE_M9_2` | `AXE_3` | Gain Double Horizon E[Score_clôture - Score_T8] >= +2.5 pts | **3.73** | `[2.11 ; 5.35]` | **INCONCLUSIVE** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & 5 Dilemmes du Cœur

- **Gestes/partie** : **517.0** (`[465.1 ; 568.9]`, soit **-22.7 %** vs V7.4 `669`).
- **Gestes/tour** : **75.9** · **Gestes/décision** : **3.94** · **Violations M11.1** : **0** · **Frappes à blanc** : `12.8 %`.
- **5 Dilemmes natifs** : Oiseau Marche `37.1 %` · Vigie hors O `81.8 %` · Accalmie Acte 2 Piège `50.0 %` vs Enraciner `50.0 %` · Éclosion sur Nid `20.3 %` · Maintien Rêve col. 1 Acte 2 `91.8 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **74.90 %** (`[71.82 ; 77.97]`) · **CVaR 20 %** : **62.52 %** · **Dispersion brute** : `39.39 pts` (`0.00 pts` EB).
- **Chiralité (`16` paires Direct/Miroir)** : écart moyen **7.52 pt** (max `24.24 pts`) · Débordements `col. 2 ↻` = `3` vs `col. 5 ↺` = `7`.
- **Shapley M4.1 à blanc (écart `7.27 pts`)** : `M`: **-1.58 pt** · `R`: **-4.10 pt** · `H`: **+3.17 pt** · `E`: **+1.99 pt** · `I`: **+0.45 pt** · `O`: **+0.06 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Tableau T1–T4 pour `V8.1`

- **Acte 3** : `30.2 %` machines `p >= 4` fin T5 · **29.9 %** des pertes en T6–T8 (`x0.71`) · saut `-0.32` att. eff./tour · rendement Souches `70.5 %`.
- **Fins B2** : Tour 8 `40.6 %` · Sommeil `31.2 %` · Éveil `34.4 %` · **Gain Double Horizon M9.2** : **+3.73 pts** (Sommeil `+3.88`, Éveil `+3.61`).
- **Postures** : `B_Course` fins anticipées `90.6 %` (réussie `74.1 %`, échouée T8 `54.5 %`) vs `B_Prepa` `62.1 %` (anticipées `0.0 %`).

| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |
| :--- | :---: | :---: | :---: | :--- |
| `A1_AVEC_I` | `6` | **33.33 %** | **16.67 %** | `T1:0.0, T2:0.0, T3:0.0, T4:33.3, T5:0.0, T6:16.7, T7:16.7` |
| `A1_SANS_I` | `2` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:50.0, T7:50.0` |
| `H_E_I` | `10` | **0.00 %** | **40.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:40.0, T6:10.0, T7:30.0` |
| `AUTRES` | `14` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:14.3, T7:21.4` |
| `GLOBAL` | `32` | **6.25 %** | **15.62 %** | `T1:0.0, T2:0.0, T3:0.0, T4:6.2, T5:12.5, T6:15.6, T7:25.0` |

### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)

| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |
| :--- | :---: | :---: | :---: | :---: |
| **SABOTAGE** | `4.47` | `1.12` | `0.47` | **41.7 %** |
| **REVE** | `16.41` | `2.34` | `0.88` | **37.3 %** |
| **INSECTE** | `13.41` | `1.81` | `0.69` | **37.9 %** |
| **PIEGEAGE** | `1.78` | `0.62` | `0.12` | **20.0 %** |
| **PARADE** | `5.03` | `1.66` | `0.53` | **32.1 %** |
| **ALERTE** | `14.62` | `1.31` | `0.41` | **31.0 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **90.0 %** | **70.0 %** | `0.0 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **50.0 %** | **10.0 %** | `0.0 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **100.0 %** | **50.0 %** | `0.0 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **100.0 %** | **50.0 %** | `33.3 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **83.3 %** | **58.3 %** | `0.0 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **66.7 %** | **41.7 %** | `0.0 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **100.0 %** | **87.5 %** | `0.0 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **100.0 %** | **100.0 %** | `0.0 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **100.0 %** | **50.0 %** | `20.0 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **87.5 %** | **87.5 %** | `0.0 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **91.7 %** | **66.7 %** | `9.1 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **81.2 %** | **81.2 %** | `0.0 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **100.0 %** | **83.3 %** | `0.0 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **100.0 %** | **100.0 %** | `0.0 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **100.0 %** | **100.0 %** | `0.0 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **100.0 %** | **50.0 %** | `12.5 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **100.0 %** | **87.5 %** | `0.0 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **100.0 %** | **12.5 %** | `12.5 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **100.0 %** | **80.0 %** | `20.0 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **100.0 %** | **83.3 %** | `0.0 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **100.0 %** | **40.0 %** | `10.0 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **100.0 %** | **80.0 %** | `0.0 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **100.0 %** | **62.5 %** | `25.0 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **100.0 %** | **87.5 %** | `18.8 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **100.0 %** | **90.0 %** | `10.0 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **83.3 %** | `0.0 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **16.7 %** | `16.7 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **50.0 %** | `33.3 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **80.0 %** | `0.0 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **40.0 %** | `0.0 %` |
