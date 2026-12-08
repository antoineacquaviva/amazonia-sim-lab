# Rapport d'analyse — `campagne_v8_0_coeur_blanc`

- **Campagne** : `campagne_v8_0_coeur_blanc` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-08T18:52:00Z` | **Mode** : `4` | **Parties simulées** : `78 012`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v8_0_coeur_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v8_0_coeur_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (8.5 pts : 4J vs 6J).
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `tour_8` (+61.6 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `sommeil` (-43.5 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `eveil` (-18.2 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (28.2 pts : N4-HMOR=55.1% vs N6-HMEORI=83.3%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.01 > 1.8).
- **🟠 VIGILANCE** (`V73_EVEIL_ACTE1_A1`) : Assises à 1 Animal sauvage (a=1) : 5.5 % d'Éveil de la Forêt dès l'Acte 1 (Tours 1–4).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 67.2 % |
| Queue basse CVaR20 | 43.1 % |
| Fin Tour 8 | 58.5 % |
| Fin Sommeil (Rêves rang 1) | 28.3 % |
| Fin Éveil (Gardiens A+1) | 13.2 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.13 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 67.2 % | 64.9 % | -2.30 pts (`IC95 [-2.37, -2.22] pts`) |
| Queue basse CVaR20 | 43.1 % | 42.3 % | -0.79 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.13 tours | 8.00 tours | +0.87 tours |
| Gestes physiques / partie | 580.3 | 580.3 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `32383` parties (`41.5 %` du total) — survie à la clôture `77.0 %` → survie au Tour 8 `71.5 %` (usure post-victoire `-5.53 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 11.64 (21.7 %) / 17.07 | 9.4 % | 1.39 / 6.47 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.04` · Rêves `0.71` · Nids `0.29`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 394 | -0.79 pts | +1.80 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`52.8 %`, Acte 1 `0.1 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.1 % · T5: 2.7 % · T6: 17.2 % · T7: 32.9 %
- **Éveil de la Forêt (`19.8 %`, Acte 1 `1.6 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.1 % · T4: 1.5 % · T5: 6.8 % · T6: 7.6 % · T7: 3.9 %
- **Fin normale Tour 8** : `27.4 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `1152` parties)** : Éveil Acte 1 (`T1–T4`) = `5.47 %` · Éveil total = `43.7 %` · Survie moyenne = `76.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 448 | 66.4 % | 72.8 % | 0.0 % | 27.2 % | 1.79 % |
| `1` Peuple(s) onirique(s) | 3840 | 71.3 % | 26.1 % | 58.9 % | 15.0 % | 1.80 % |
| `2` Peuple(s) onirique(s) | 8320 | 77.7 % | 25.5 % | 52.9 % | 21.6 % | 1.51 % |
| Animaux sauvages `a=0` | 64 | 80.3 % | 65.6 % | 34.4 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 1152 | 76.7 % | 25.4 % | 31.0 % | 43.7 % | 5.47 % |
| Animaux sauvages `a=2` | 4608 | 75.1 % | 29.9 % | 46.7 % | 23.4 % | 2.06 % |
| Animaux sauvages `a=3` | 6784 | 75.3 % | 25.6 % | 60.9 % | 13.5 % | 0.66 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 9155 | `+2.23` | `+2.0` | 2.58 | 4.00 | 72.4 % | 18.2 % | 9.3 % |
| Sommeil du Patron | 6661 | `+2.37` | `+2.0` | 2.56 | 4.00 | 74.8 % | 18.2 % | 7.0 % |
| Éveil de la Forêt | 2494 | `+1.85` | `+1.0` | 2.61 | 3.00 | 66.1 % | 18.3 % | 15.6 % |
| Déclenchée au `T3` | 11 | `+3.64` | `+4.0` | 3.04 | 4.50 | 81.8 % | 18.2 % | 0.0 % |
| Déclenchée au `T4` | 192 | `+3.10` | `+3.0` | 3.40 | 5.00 | 74.5 % | 14.1 % | 11.5 % |
| Déclenchée au `T5` | 1188 | `+3.31` | `+3.0` | 3.24 | 4.00 | 81.0 % | 9.4 % | 9.6 % |
| Déclenchée au `T6` | 3118 | `+2.90` | `+3.0` | 2.83 | 4.00 | 80.6 % | 9.6 % | 9.8 % |
| Déclenchée au `T7` | 4646 | `+1.46` | `+1.0` | 1.82 | 2.00 | 64.7 % | 26.4 % | 8.9 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `7.00` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.32` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.65` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.27` · *La fumée du cigare (Rêves)* `0.26` · *Nids* `0.11` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `0.71` (survie `72.4 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.68` (survie `67.9 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 12608 | 48.7 % | 28.9 % | 92.2 % | 2.0 % | 5.8 % | 0.0 % |
| `B1` | 12608 | 57.0 % | 38.9 % | 70.0 % | 19.2 % | 10.8 % | 0.0 % |
| `B2` | 12608 | 75.4 % | 61.1 % | 27.4 % | 52.8 % | 19.8 % | 0.0 % |
| `B2_OPEN` | 12608 | 80.2 % | 66.9 % | 48.5 % | 22.9 % | 28.6 % | 0.0 % |
| `B3` | 2364 | 74.8 % | 62.0 % | 89.0 % | 9.3 % | 1.6 % | 0.0 % |
| `B_COURSE` | 12608 | 75.3 % | 59.8 % | 7.7 % | 75.9 % | 16.4 % | 0.0 % |
| `B_PREPA` | 12608 | 65.4 % | 51.4 % | 99.4 % | 0.6 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : -0.79 pts (sur 394 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +61.6 pts, sommeil: -43.5 pts, eveil: -18.2 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N3-HRO` : B3=77.3 % vs B2=66.2 % (`+11.1 pts`)
  - `N4-MROI` : B3=66.7 % vs B2=56.1 % (`+10.6 pts`)
  - `N4-HMOR` : B3=58.7 % vs B2=49.2 % (`+9.5 pts`)
  - `N5-HIOME` : B3=79.7 % vs B2=70.6 % (`+9.1 pts`)
  - `N3-HOI` : B3=79.8 % vs B2=71.7 % (`+8.1 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 7920 | 66.1 % | 41.3 % | 65.6 % | 13.2 % | 21.2 % | 0.0 % |
| 4J | 17820 | 62.6 % | 36.9 % | 65.8 % | 20.0 % | 14.2 % | 0.0 % |
| 5J | 28512 | 67.2 % | 43.6 % | 57.6 % | 30.4 % | 12.0 % | 0.0 % |
| 6J | 23760 | 71.1 % | 49.5 % | 51.7 % | 37.1 % | 11.2 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMOR` | `N4-HMRO` | 32 | 55.1 % | 34.4 % | 0.0 % | 0.0 % |
| `N4-HMRO` | `N4-HMRO` | 32 | 56.4 % | 25.0 % | 0.0 % | 0.0 % |
| `N4-MORI` | `N4-MROI` | 32 | 56.8 % | 0.0 % | 3.1 % | 0.0 % |
| `N4-MIRO` | `N4-MROI` | 32 | 57.7 % | 0.0 % | 9.4 % | 0.0 % |
| `N4-HOMR` | `N4-HMRO` | 32 | 58.7 % | 25.0 % | 0.0 % | 0.0 % |
| `N4-MROI` | `N4-MROI` | 32 | 58.7 % | 0.0 % | 21.9 % | 0.0 % |
| `N4-HROM` | `N4-HMRO` | 32 | 59.0 % | 28.1 % | 9.4 % | 0.0 % |
| `N4-HRMO` | `N4-HMRO` | 32 | 60.2 % | 28.1 % | 3.1 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HMEORI` | `N6-HEMROI` | 32 | 83.3 % | 71.9 % | 18.8 % | 0.0 % |
| `N3-EIO` | `N3-EOI` | 32 | 82.6 % | 12.5 % | 71.9 % | 0.0 % |
| `N6-HIROEM` | `N6-HEMROI` | 32 | 82.0 % | 78.1 % | 18.8 % | 0.0 % |
| `N5-HIORE` | `N5-HEROI` | 32 | 82.0 % | 50.0 % | 34.4 % | 0.0 % |
| `N6-HORIME` | `N6-HEMROI` | 32 | 82.0 % | 68.8 % | 28.1 % | 0.0 % |
| `N6-HRIOEM` | `N6-HEMROI` | 32 | 81.8 % | 56.2 % | 25.0 % | 0.0 % |
| `N6-HIROME` | `N6-HEMROI` | 32 | 81.6 % | 81.2 % | 9.4 % | 0.0 % |
| `N6-HREMOI` | `N6-HEMROI` | 32 | 81.5 % | 90.6 % | 6.2 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 735301 | `ENRACINER_GARDIEN` | 26.0 % | 0.96 | OK |
| `chaman_2_1` | 506880 | `TAMBOUR` | 55.2 % | 0.99 | OK |
| `choix_case_gardien_3_1` | 59247 | `CASE_3` | 43.1 % | 0.77 | OK |
| `eclosion_nid_4_3a` | 811304 | `ADJACENT` | 67.4 % | 0.78 | OK |
| `mammifere_duel_2` | 525091 | `PASSER` | 67.7 % | 0.91 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 211126 | `ANCRAGE_346` | 62.9 % | 0.95 | OK |
| `oiseau_vigie_1_3` | 506880 | `RAYON_ALLIE` | 78.8 % | 0.75 | OK |
| `reve_inhalation_4_4` | 236868 | `INHALER` | 57.0 % | 0.99 | OK |
| `sabotage_cible_4_2` | 359013 | `ABATTEUSE` | 55.7 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v8_0_coeur_blanc.jsonl` (18 parties, 1207 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N4-HEOI` | `TOUR_8_ATTEINT` | 8 | 4.5 % | 64 |
| `best_score` | `B2` | `BASE` | `N3-EOI` | `TOUR_8_ATTEINT` | 8 | 84.9 % | 51 |
| `early_sommeil` | `B_COURSE` | `BASE` | `N6-HMRIEO` | `TOUR_8_ATTEINT` | 8 | 77.3 % | 101 |
| `eveil_success` | `B3` | `BASE` | `N3-EIR` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 52 |
| `tour8_clutch` | `B0` | `BASE` | `N4-HRME` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N3-HRO` | `TOUR_8_ATTEINT` | 8 | 75.8 % | 52 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HOIERM` | `TOUR_8_ATTEINT` | 8 | 68.2 % | 104 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-HMORI` | `TOUR_8_ATTEINT` | 8 | 69.1 % | 90 |
| `collapse_worst` | `B0` | `BASE` | `N3-HER` | `TOUR_8_ATTEINT` | 8 | 6.1 % | 48 |
| `best_score` | `B2_OPEN` | `BASE` | `N3-EOI` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 48 |
| `early_sommeil` | `B_COURSE` | `BASE` | `N4-HOIE` | `TOUR_8_ATTEINT` | 8 | 79.5 % | 68 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-RIO` | `TOUR_8_ATTEINT` | 8 | 87.9 % | 49 |
| `tour8_clutch` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 40.9 % | 73 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N3-HRO` | `TOUR_8_ATTEINT` | 8 | 57.6 % | 52 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-EIRMO` | `TOUR_8_ATTEINT` | 8 | 63.6 % | 86 |
| `collapse_worst` | `B1` | `BASE` | `N3-HOM` | `TOUR_8_ATTEINT` | 8 | 27.3 % | 60 |
| `best_score` | `B2_OPEN` | `BASE` | `N4-HEMO` | `TOUR_8_ATTEINT` | 8 | 97.7 % | 65 |
| `early_sommeil` | `B_COURSE` | `BASE` | `N5-HMERI` | `TOUR_8_ATTEINT` | 8 | 87.3 % | 80 |

## Référentiel d'Évaluation V8.0 (`V8-C6-Blanc` — Double Horizon T8)

- **Couverture** : `394` assises orientées · `12608` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 440 (vs 669 V7.4) | **552.57** | `[543.90 ; 561.25]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 55 | **81.70** | `[80.33 ; 83.06]` | **REJECTED** |
| `C1_3_FIDDLINESS` | `AXE_1` | Ratio gestes / décision réelle <= 2.10 (vs 2.80 V7.4) | **3.82** | `[3.79 ; 3.85]` | **REJECTED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne de la forêt B2 in [70.0 %, 76.0 %] | **75.35** | `[74.85 ; 75.85]` | **VALIDATED** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des pires parties CVaR 20 % >= 55.0 % | **60.98** | `[59.91 ; 62.01]` | **VALIDATED** |
| `C2_3_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **1.37** | `[1.21 ; 1.53]` | **INCONCLUSIVE** |
| `C2_4_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 4.0 pts | **8.43** | `[6.71 ; 10.15]` | **REJECTED** |
| `C2_5_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **-0.97** | `[-1.40 ; -0.54]` | **VALIDATED** |
| `C3_1_PERTES_ACTE3` | `AXE_3` | Concentration des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **31.68** | `[31.04 ; 31.81]` | **REJECTED** |
| `C3_2_PARADOXE_M9_2` | `AXE_3` | Gain Double Horizon E[Score_clôture - Score_T8] >= +2.5 pts | **4.14** | `[3.96 ; 4.39]` | **VALIDATED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & 5 Dilemmes du Cœur

- **Gestes/partie** : **552.6** (`[543.9 ; 561.2]`, soit **-17.4 %** vs V7.4 `669`).
- **Gestes/tour** : **81.7** · **Gestes/décision** : **3.82** · **Violations M11.1** : **0** · **Frappes à blanc** : `12.4 %`.
- **5 Dilemmes natifs** : Oiseau Marche `37.3 %` · Vigie hors O `81.0 %` · Accalmie Acte 2 Piège `55.2 %` vs Enraciner `44.8 %` · Éclosion sur Nid `24.5 %` · Maintien Rêve col. 1 Acte 2 `81.4 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **75.35 %** (`[74.85 ; 75.85]`) · **CVaR 20 %** : **60.98 %** · **Dispersion brute** : `28.27 pts` (`25.30 pts` EB).
- **Chiralité (`197` paires Direct/Miroir)** : écart moyen **1.37 pt** (max `6.68 pts`) · Débordements `col. 2 ↻` = `2048` vs `col. 5 ↺` = `3597`.
- **Shapley M4.1 à blanc (écart `9.87 pts`)** : `M`: **-3.68 pt** · `R`: **-4.26 pt** · `H`: **+1.32 pt** · `E`: **+5.61 pt** · `I`: **+2.73 pt** · `O`: **-1.73 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Tableau T1–T4 pour `V8.1`

- **Acte 3** : `27.4 %` machines `p >= 4` fin T5 · **31.7 %** des pertes en T6–T8 (`x0.77`) · saut `-0.04` att. eff./tour · rendement Souches `68.8 %`.
- **Fins B2** : Tour 8 `27.4 %` · Sommeil `52.9 %` · Éveil `26.8 %` · **Gain Double Horizon M9.2** : **+4.14 pts** (Sommeil `+4.32`, Éveil `+3.62`).
- **Postures** : `B_Course` fins anticipées `92.0 %` (réussie `76.7 %`, échouée T8 `59.3 %`) vs `B_Prepa` `65.2 %` (anticipées `0.4 %`).

| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |
| :--- | :---: | :---: | :---: | :--- |
| `A1_AVEC_I` | `30` | **6.25 %** | **43.33 %** | `T1:0.0, T2:0.0, T3:0.5, T4:5.7, T5:16.2, T6:28.6, T7:31.0` |
| `A1_SANS_I` | `6` | **1.04 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:1.0, T5:1.6, T6:11.5, T7:21.4` |
| `H_E_I` | `194` | **1.50 %** | **42.40 %** | `T1:0.0, T2:0.0, T3:0.1, T4:1.4, T5:12.1, T6:23.9, T7:45.1` |
| `AUTRES` | `164` | **0.82 %** | **3.20 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.8, T5:5.1, T6:25.5, T7:28.9` |
| `GLOBAL` | `394` | **1.57 %** | **25.51 %** | `T1:0.0, T2:0.0, T3:0.1, T4:1.5, T5:9.3, T6:24.7, T7:36.9` |

### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)

| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |
| :--- | :---: | :---: | :---: | :---: |
| **SABOTAGE** | `3.79` | `0.82` | `0.33` | **40.4 %** |
| **REVE** | `16.84` | `2.71` | `0.85` | **31.3 %** |
| **INSECTE** | `15.87` | `2.11` | `0.83` | **39.6 %** |
| **PIEGEAGE** | `1.93` | `0.73` | `0.21` | **29.1 %** |
| **PARADE** | `5.80` | `1.83` | `0.53` | **28.7 %** |
| **ALERTE** | `15.38` | `1.59` | `0.48` | **30.2 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **93.8 %** | **57.4 %** | `11.4 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **78.9 %** | **16.6 %** | `11.5 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **98.8 %** | **41.8 %** | `10.4 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **87.0 %** | **63.1 %** | `4.2 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **85.7 %** | **50.7 %** | `6.9 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **85.3 %** | **54.9 %** | `9.4 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **92.7 %** | **68.9 %** | `4.4 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **99.6 %** | **93.8 %** | `5.0 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **98.5 %** | **61.0 %** | `9.3 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **98.2 %** | **82.8 %** | `5.0 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **84.2 %** | **50.4 %** | `5.3 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **87.3 %** | **73.3 %** | `3.6 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **98.3 %** | **86.4 %** | `3.8 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **99.3 %** | **96.5 %** | `7.6 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **98.9 %** | **92.4 %** | `4.1 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **100.0 %** | **47.3 %** | `8.1 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **100.0 %** | **90.0 %** | `9.9 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **100.0 %** | **56.2 %** | `10.6 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **100.0 %** | **76.9 %** | `7.8 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **100.0 %** | **76.2 %** | `8.9 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **100.0 %** | **59.7 %** | `8.1 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **100.0 %** | **79.5 %** | `8.4 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **100.0 %** | **79.2 %** | `8.8 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **100.0 %** | **77.5 %** | `9.4 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **100.0 %** | **89.9 %** | `7.6 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **60.4 %** | `4.1 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **41.7 %** | `14.2 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **39.2 %** | `14.2 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **70.4 %** | `3.4 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **57.6 %** | `5.4 %` |
