# Rapport d'analyse — `campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles`

- **Campagne** : `campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T10:15:01Z` | **Mode** : `4` | **Parties simulées** : `3 152`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_2_tuiles_v7_4__05_cycle_de_vie_tuiles.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.9 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (27.7 pts : N4-HMIR=65.1% vs N3-ERO=92.8%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.80 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=6844).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 98.4 % (n=2332).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=436).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=769).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=2007).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=3054).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=957).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=5381).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 100.0 % (n=536).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.0 % (n=2473).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 100.0 % (n=3641).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.8 % |
| Queue basse CVaR20 | 66.9 % |
| Fin Tour 8 | 68.0 % |
| Fin Sommeil (Rêves rang 1) | 9.6 % |
| Fin Éveil (Gardiens A+1) | 22.4 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.61 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 79.8 % | 80.2 % | +0.43 pts (`IC95 [+0.36, +0.50] pts`) |
| Queue basse CVaR20 | 66.9 % | 67.2 % | +0.24 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.61 tours | 8.00 tours | +0.39 tours |
| Gestes physiques / partie | 667.0 | 697.4 | +30.3 |

- **Sous-ensemble à fin anticipée poursuivie** : `1008` parties (`32.0 %` du total) — survie à la clôture `82.0 %` → survie au Tour 8 `83.4 %` (usure post-victoire `+1.33 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.06 → 6.54 (T8 `6.40`) | 2.08 → 5.73 (T8 `6.07`) | 1.30 (2.4 %) / 1.38 | 0.5 % | 3.25 / 3.49 | 0.43 / 0.48 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.04 · T4: 0.25 · T5: 0.55 · T6: 0.80 · T7: 1.17 · T8: 0.45
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.06 · T6: 0.08 · T7: 0.16 · T8: 0.10
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.39` · Rêves `0.65` · Nids `0.21`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`9.6 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.3 % · T6: 2.1 % · T7: 7.2 %
- **Éveil de la Forêt (`22.4 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 3.4 % · T7: 18.8 %
- **Fin normale Tour 8** : `68.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `288` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `22.6 %` · Survie moyenne = `76.3 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 112 | 80.0 % | 80.4 % | 0.0 % | 19.6 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 960 | 78.3 % | 74.2 % | 4.2 % | 21.7 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 2080 | 80.4 % | 64.5 % | 12.6 % | 22.8 % | 0.00 % |
| Animaux sauvages `a=0` | 16 | 76.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 288 | 76.3 % | 69.4 % | 8.0 % | 22.6 % | 0.00 % |
| Animaux sauvages `a=2` | 1152 | 78.4 % | 69.4 % | 9.6 % | 21.1 % | 0.00 % |
| Animaux sauvages `a=3` | 1696 | 81.3 % | 66.6 % | 10.0 % | 23.4 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 1008 | `-0.76` | `+0.0` | 1.31 | 2.00 | 8.4 % | 44.5 % | 47.0 % |
| Sommeil du Patron | 303 | `-0.63` | `+0.0` | 1.36 | 1.00 | 10.9 % | 47.5 % | 41.6 % |
| Éveil de la Forêt | 705 | `-0.81` | `+0.0` | 1.28 | 2.00 | 7.4 % | 43.3 % | 49.4 % |
| Déclenchée au `T5` | 17 | `-0.29` | `+0.0` | 2.02 | 2.00 | 29.4 % | 29.4 % | 41.2 % |
| Déclenchée au `T6` | 174 | `-0.97` | `-1.0` | 1.46 | 2.00 | 13.8 % | 26.4 % | 59.8 % |
| Déclenchée au `T7` | 817 | `-0.72` | `+0.0` | 1.25 | 2.00 | 6.8 % | 48.7 % | 44.4 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `82.1 %` des cas · intacte jusqu'au T8 `80.8 %` · brisée au moins une fois `19.1 %` · réapparue après rupture `2.0 %`.
- **Réorientation en mode continuation** : `0.74` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.25` / partie (`0` extraite : `7.6 %` · `1` extraite : `45.1 %` · `2` extraites : `47.4 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.59` / partie.
- **Privilège des Oiseaux face au Patron** (`2680` tirages vus) : gardé `11.1 %` vs remis au sac `88.9 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.90` / partie (dont Acte 1 : `1.68`) — *La Piste des Gardiens* `0.69` · *La fumée du cigare (Rêves)* `0.89` · *Nids* `0.32` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.00` / total `2.43` (survie `73.2 %`) vs `4J sans I` : Acte 1 = `1.45` / total `1.60` (survie `80.7 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 112 | 80.0 % | 79.9 % | 80.4 % | 0.0 % (`0.0` / `0.0`) | 19.6 % (`0.0` / `19.6`) |
| `o_1` | 60 | 960 | 78.3 % | 78.5 % | 74.2 % | 4.2 % (`0.0` / `4.2`) | 21.7 % (`0.0` / `21.7`) |
| `o_2` | 130 | 2080 | 80.4 % | 81.0 % | 64.5 % | 12.6 % (`0.0` / `12.6`) | 22.8 % (`0.0` / `22.8`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.65` / partie (`0.67` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.891` / partie (dont au **rang 1** : `0.056` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`2560` parties)** : Déploiement Nids = `18.2 %` *La fumée du cigare* (`BUG`) / `81.8 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.83` *fumée* / `13.19` *forêt* · Parades avec Insectes = `0.95` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `28.4 %` (`1449` *Campement* vs `3657` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 240 | 80.7 % | 81.0 % | 66.2 % | 15.8 % | 17.9 % | — | — |
| `4J + Insectes sans Humains` | 12 | 192 | 76.4 % | 76.7 % | 78.7 % | 2.1 % | 19.3 % | 18.4 % | 1.56 |
| `4J + Humains + Insectes` | 18 | 288 | 71.0 % | 71.2 % | 83.3 % | 3.1 % | 13.5 % | 17.4 % | 1.49 |
| `4J + Insectes (total)` | 30 | 480 | 73.2 % | 73.4 % | 81.5 % | 2.7 % | 15.8 % | 17.8 % | 1.52 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 3152 | 79.8 % | 66.9 % | 68.0 % | 9.6 % | 22.4 % | 0.0 % |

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

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 20480 | `TAMBOUR` | 73.0 % | 0.84 | OK |
| `choix_case_gardien_3_1` | 3051 | `CASE_3` | 50.6 % | 1.00 | OK |
| `deploiement_nid_4_2` | 18256 | `FORET` | 55.4 % | 0.99 | OK |
| `liberation_depot_3_1` | 536 | `P3` | 31.3 % | 0.87 | OK |
| `mammifere_duel_2` | 12179 | `PASSER` | 60.0 % | 0.97 | OK |
| `oiseau_choix_jeton_1_1` | 6844 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 2791 | `REMET_PATRON_AU_SAC` | 88.8 % | 0.51 | OK |
| `oiseau_de_1_3` | 9259 | `D2_SECOND` | 50.0 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 9259 | `MAX_DE` | 55.9 % | 0.99 | OK |
| `oiseau_vigie_2` | 46599 | `PASSER` | 57.9 % | 0.88 | OK |
| `piege_accalmie_5_2` | 192 | `P4` | 59.4 % | 0.69 | OK |
| `sabotage_cible_3_2` | 16553 | `REFROIDIR_ROUGE` | 56.8 % | 0.99 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 4685 | `PASSER` | 47.8 % | 0.94 | OK |
| `effet:G11_PICK_DEF` | 2332 | `CIBLE_PARCELLE_OU_MACHINE` | 98.4 % | 0.12 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 34 | `FORET` | 55.9 % | 0.99 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 1844 | `PASSER` | 32.4 % | 0.92 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 1893 | `DEPOT` | 76.5 % | 0.79 | OK |
| `effet:G15_PICK_SRC` | 4206 | `PARCEL` | 52.8 % | 0.81 | OK |
| `effet:G1_CROC_RAY` | 436 | `CROC` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 769 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 2531 | `REDRESSER` | 70.0 % | 0.67 | OK |
| `effet:G4_REDRESSER` | 1399 | `VAL_2` | 63.5 % | 0.68 | OK |
| `effet:G6_COOL_OR_BACK` | 1547 | `REFROIDIR` | 82.9 % | 0.66 | OK |
| `effet:G7_DUEL_MOVE` | 2007 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 3054 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 1452 | `VAL_1` | 40.8 % | 0.96 | OK |
| `effet:M1_FLIP_DUEL` | 957 | `RETOURNER_TERRITOIRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 5381 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 6378 | `TUPLE_4` | 68.7 % | 0.90 | OK |
| `effet:R10_JUMP_BUG_RANK` | 62 | `VAL_2` | 32.3 % | 0.86 | OK |
| `effet:R2_SLIDE_REVE` | 1041 | `VAL_1` | 51.7 % | 0.85 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 109 | `POUSSEE` | 85.3 % | 0.60 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 183 | `VAL_0` | 38.2 % | 0.85 | OK |
| `effet:R5_JUMP_RANK` | 3132 | `VAL_1` | 24.1 % | 0.96 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 536 | `TUPLE_2` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R7_SLIDE_OR_ALTER` | 2473 | `ALTERER` | 94.0 % | 0.33 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 3641 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 1609 | `VAL_1` | 41.9 % | 0.96 | OK |
| `effet:R9_PRE_SLIDE` | 922 | `VAL_0` | 38.2 % | 0.82 | OK |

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

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.76 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 66.92 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 27.75 pts (PASS · IC95 incertain) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 0.59 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 74.10 % |
| Quantile `P20` (20e centile) | 74.24 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 23.73 pts [26.09; 34.57] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 75.72 % / 5.21 % |
| Focus `M—H—I` (survie / Sommeil) | 73.48 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 22.37 % / 0.54 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 18.75 % / 0.00 % / 84.47 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.63 % (10.60% + 7.03%) |
| Taux de Ratissage (parties / tour moyen) | 20.34 % (T3.48) |
| Manipulations physiques (repère `< 537`) | 667.05 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.68 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 11 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 28.44% / 1.88% / 82.57% |
| `4J` | 16.53% / 0.28% / 75.68% |
| `5J` | 21.09% / 0.43% / 79.67% |
| `6J` | 26.25% / 0.42% / 81.98% |
| `A=0` | 0.00% / 0.00% / 76.52% |
| `A=1` | 22.57% / 0.35% / 76.27% |
| `A=2` | 21.09% / 0.52% / 78.43% |
| `A=3` | 23.41% / 0.59% / 81.28% |

## Tableau de bord consolidé — Référentiel d'intentions v7.4 (`I1..I11`)

- **Échantillon** : `3152` parties de base + `394` réplications chirurgicales CRN sur `197` assises
- **Indice global de réalisation `r̄`** : **`0.474`** | **`min(r)`** : `0.000` | **Non-compensation** : NON (bloqueurs : ['M1.1', 'M1.2', 'M2.1', 'M4.2', 'M5.1', 'M6.1', 'M6.2', 'M8.1', 'M11.2'])

### Synthèse par intention (`I1..I11`)

| Code | Intention ludique | `r̄` | `min(r)` | Point dur |
| :--- | :--- | :---: | :---: | :---: |
| `I1` | Coopération silencieuse & tension informationnelle sous paravent | `0.00` | `0.00` | BLOQUANT |
| `I2` | Interdépendance réelle & solidarité inter-rayons | `0.50` | `0.00` | BLOQUANT |
| `I3` | Construction collective d'un écosystème modulaire de 30 tuiles | `1.00` | `1.00` | OK |
| `I4` | Asymétrie lisible et équitable des 6 Peuples | `0.50` | `0.00` | BLOQUANT |
| `I5` | Gestion du risque face au sac opaque & arbitrage parade / investissement | `0.50` | `0.00` | BLOQUANT |
| `I6` | Profondeur décisionnelle réelle & absence de pilote automatique | `0.00` | `0.00` | BLOQUANT |
| `I7` | Écologie vivante des ressources & circularité construction -> effet -> Repousse | `0.62` | `0.25` | OK |
| `I8` | Arc dramatique tendu en 2 Actes, sans snowball ni victoire acquise | `0.50` | `0.00` | BLOQUANT |
| `I9` | Trois voies de fin saines, désirables et non paradoxales | `0.50` | `0.09` | OK |
| `I10` | Passage à l'échelle 3–6 joueurs & rejouabilité des 197 assises | `0.58` | `0.16` | OK |
| `I11` | Sobriété cognitive & fidélité physique (« le plateau est la mémoire ») | `0.50` | `0.00` | BLOQUANT |

### Les 22 critères directeurs (★)

| Critère | Mesure | Cible `[L, U]` | `r(x)` | Verdict IC95 | Détail |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `M1.1` Valeur du secret sous paravent S(B2) - S(Aveugle) | `0.0 pp` | `[4.0, 12.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | eta_signal=0.00, kappa_silence=+0.00 pp |
| `M1.2` Utilité réelle de la révision 2.2 S(B2) - S(Figé) | `0.0 pp` | `[1.5, 8.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | Orphelins 1/2 fin 2.2 = 1.12/partie |
| `M2.1` Prime causale de solidarité S(B2) - S(Silo) | `0.0 pp` | `[6.0, 18.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | Def2 international = 72.7% (Forêt hors propre rayon = 66.3%) |
| `M2.2` Part des opérations 2/2 partagées en binôme 1+1 | `93.9849 %` | `[60.0, 95.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Parades multi-Peuples = 19.3% |
| `M3.1` Équilibre d'attractivité de construction des tuiles (Gini) | `0.0766 gini` | `[0.0, 0.3]` | `1.00` | `POINT_ONLY` (`PASS`) | Taux min construction = 57.6% |
| `M3.2` Amplitude maximale d'impact LOO d'une tuile |ΔS(T)| | `2.0 pp` | `[0.5, 5.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Tuiles testées LOO = 0/30 (FDR q<=0.10 : 0) |
| `M4.1` Équité de contribution causale inter-Peuples max(CPA)-min(CPA) | `0.0 pp` | `[0.0, 3.0]` | `1.00` | `POINT_ONLY` (`PASS`) | CPA_P (pp) = {} |
| `M4.2` Distinctivité comportementale inter-Peuples D_JS moyenne | `0.0 D_JS` | `[0.12, 0.65]` | `0.00` | `POINT_ONLY` (`FAIL`) | 0 paires de Peuples comparées sur 9 familles d'action |
| `M5.1` Concavité de la courbe parade vs investissement S(pic) - max(S(0), S(1)) | `0.0 pp` | `[2.0, 18.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | S(alpha) % = {} |
| `M5.2` Diversification du portefeuille défensif (part max d'un canal) | `36.73 %` | `[20.0, 55.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Parts canaux (%) = {'parade': 11.7, 'piege': 5.63, 'insectes': 2.61, 'reve': 26.12, 'sabotage': 36.73, 'bug': 2.6, 'repousse': 14.6} |
| `M6.1` Part des décisions à impact réel (ΔS >= 0,5 arbre) | `0.0 %` | `[55.0, 95.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | Échelle B0..B3 (%) = {} | B2-B0=+0.00 pp, B3-B2=+0.00 pp |
| `M6.2` Taux de vrais dilemmes non triviaux (ΔS >= 0,5 et |top1-top2| <= 1,0 arbre) | `0.0 %` | `[25.0, 75.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | Rails évidents (>2 arbres) = 0.0%, choix cosmétiques (<0.25) = 0.0% |
| `M7.1` Bipolarité du cycle de rappel min(S(B2)-S(Sans rappel), S(B2)-S(Rappel imm.)) | `0.0 pp` | `[1.5, 15.0]` | `0.25` | `POINT_ONLY` (`FAIL`) | Δ_sans_rappel=+0.00 pp, Δ_rappel_imm=+0.00 pp |
| `M7.2` Rendement effectif des Souches sur versos Repousse ρ_souches | `77.5915 %` | `[65.0, 92.0]` | `1.00` | `POINT_ONLY` (`PASS`) | 13885 arbres repoussés / 17895 capacité imprimée |
| `M8.1` Indice d'escalade sans biais Acte 2 / Acte 1 (IE_Acte) | `0.2521 ratio` | `[1.08, 1.6]` | `0.00` | `POINT_ONLY` (`FAIL`) | Seuil moyen frappes : Acte 1 = 1.98, Acte 2 = 1.86 |
| `M8.2` Résilience de queue CVaR_20% en survie d'arbres | `66.7027 %` | `[55.0, 85.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Survie moy = 79.63% | Remontada P(S>=75% | S_T4<70%) = 32.1% |
| `M9.1` Part minimale des deux victoires anticipées min(Sommeil, Éveil) | `9.4226 %` | `[10.0, 35.0]` | `0.92` | `POINT_ONLY` (`FAIL`) | T8=67.9%, Sommeil=9.4%, Éveil=22.7%, Rush T<=3=0.0% |
| `M9.2` Absence de paradoxe d'arrêt anticipé E[S_exploit - S_T8] | `-1.322 pp` | `[0.5, 15.0]` | `0.09` | `REJECTED` (`FAIL`) | P(S_exploit >= 75%) = 86.5% (anti-terre brûlée) |
| `M10.1` Écart maximal de survie entre configurations 3J..6J (Δ_N) | `6.93 pp` | `[0.0, 4.0]` | `0.16` | `POINT_ONLY` (`FAIL`) | Par N (%) = {'3J': 82.45, '4J': 75.52, '5J': 79.51, '6J': 81.9} | P90-P10 assises = 11.19 pp, eta²=0.319 |
| `M10.2` Étanchéité modulaire stricte (activations de tuiles neutres/absentes) | `0.0 count` | `[0.0, 0.0]` | `1.00` | `POINT_ONLY` (`PASS`) | 0 activation illégale sur 3152 parties |
| `M11.1` Fidélité physique totale (dette mémoire + violations audit table) | `0.0 count` | `[0.0, 0.0]` | `1.00` | `POINT_ONLY` (`PASS`) | 47280 audits physiques table vérifiés, law_stack_max=2 |
| `M11.2` Fluidité matérielle par tour (médiane P50 manipulations physiques) | `90.0 ops/tour` | `[3.0, 14.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | P95 = 116.0 ops/tour | fiddliness = 2.81 ops/décision |
