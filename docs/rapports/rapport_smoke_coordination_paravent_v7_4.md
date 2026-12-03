# Rapport d'analyse — `smoke_coordination_paravent_v7_4`

- **Campagne** : `smoke_coordination_paravent_v7_4` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-03T18:34:28Z` | **Mode** : `4` | **Parties simulées** : `33`
- **Tables** : `BENCHMARK_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_smoke_coordination_paravent_v7_4.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_smoke_coordination_paravent_v7_4.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (27.3 pts : N3-HMI=62.6% vs N3-ERI=89.9%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.81 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=51).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 90.0 % (n=20).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=38).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.8 % |
| Queue basse CVaR20 | 65.7 % |
| Fin Tour 8 | 66.7 % |
| Fin Sommeil (Rêves rang 1) | 6.1 % |
| Fin Éveil (Gardiens A+1) | 27.3 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.58 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 79.8 % | 80.3 % | +0.44 pts (`IC95 [-0.02, +0.89] pts`) |
| Queue basse CVaR20 | 65.7 % | 66.1 % | +0.41 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.58 tours | 8.00 tours | +0.42 tours |
| Gestes physiques / partie | 530.7 | 556.4 | +25.7 |

- **Sous-ensemble à fin anticipée poursuivie** : `11` parties (`33.3 %` du total) — survie à la clôture `82.3 %` → survie au Tour 8 `83.6 %` (usure post-victoire `+1.31 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 5.64 → 4.42 (T8 `4.27`) | 1.88 → 4.94 (T8 `5.24`) | 1.46 (3.5 %) / 1.46 | 0.0 % | 2.79 / 2.91 | 0.42 / 0.42 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.03 · T4: 0.21 · T5: 0.36 · T6: 0.70 · T7: 0.91 · T8: 0.58
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.06 · T4: 0.03 · T5: 0.00 · T6: 0.09 · T7: 0.21 · T8: 0.03
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.09` · Rêves `0.33` · Nids `0.36`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`6.1 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 3.0 % · T7: 3.0 %
- **Éveil de la Forêt (`27.3 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 6.1 % · T7: 21.2 %
- **Fin normale Tour 8** : `66.7 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`3` assises, `9` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `22.2 %` · Survie moyenne = `79.1 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 9 | 81.0 % | 66.7 % | 0.0 % | 33.3 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 9 | 77.3 % | 77.8 % | 0.0 % | 22.2 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 15 | 80.7 % | 60.0 % | 13.3 % | 26.7 % | 0.00 % |
| Animaux sauvages `a=0` | 3 | 76.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 9 | 79.1 % | 66.7 % | 11.1 % | 22.2 % | 0.00 % |
| Animaux sauvages `a=2` | 6 | 75.0 % | 50.0 % | 16.7 % | 33.3 % | 0.00 % |
| Animaux sauvages `a=3` | 15 | 82.8 % | 66.7 % | 0.0 % | 33.3 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 11 | `-0.55` | `+0.0` | 0.82 | 1.00 | 0.0 % | 63.6 % | 36.4 % |
| Sommeil du Patron | 2 | `+0.00` | `+0.0` | 0.00 | 0.00 | 0.0 % | 100.0 % | 0.0 % |
| Éveil de la Forêt | 9 | `-0.67` | `+0.0` | 0.87 | 1.00 | 0.0 % | 55.6 % | 44.4 % |
| Déclenchée au `T6` | 3 | `-0.33` | `+0.0` | 0.58 | 0.50 | 0.0 % | 66.7 % | 33.3 % |
| Déclenchée au `T7` | 8 | `-0.62` | `+0.0` | 0.92 | 1.25 | 0.0 % | 62.5 % | 37.5 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `90.9 %` des cas · intacte jusqu'au T8 `90.9 %` · brisée au moins une fois `9.1 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `0.36` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `1.46` / partie (`0` extraite : `4.2 %` · `1` extraite : `43.8 %` · `2` extraites : `52.1 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.70` / partie.
- **Privilège des Oiseaux face au Patron** (`19` tirages vus) : gardé `10.5 %` vs remis au sac `89.5 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.61` / partie (dont Acte 1 : `1.27`) — *La Piste des Gardiens* `0.55` · *La fumée du cigare (Rêves)* `0.76` · *Nids* `0.30` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `1.00` / total `1.00` (survie `83.3 %`) vs `4J sans I` : Acte 1 = `1.33` / total `2.00` (survie `77.3 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 3 | 9 | 81.0 % | 82.0 % | 66.7 % | 0.0 % (`0.0` / `0.0`) | 33.3 % (`0.0` / `33.3`) |
| `o_1` | 3 | 9 | 77.3 % | 77.3 % | 77.8 % | 0.0 % (`0.0` / `0.0`) | 22.2 % (`0.0` / `22.2`) |
| `o_2` | 5 | 15 | 80.7 % | 81.0 % | 60.0 % | 13.3 % (`0.0` / `13.3`) | 26.7 % (`0.0` / `26.7`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.33` / partie (`0.46` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.758` / partie (dont au **rang 1** : `0.030` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`21` parties)** : Déploiement Nids = `17.9 %` *La fumée du cigare* (`BUG`) / `82.1 %` *Forêt* · Inutilisés fin de partie (Édité) = `2.38` *fumée* / `14.67` *forêt* · Parades avec Insectes = `2.33` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `31.8 %` (`21` *Campement* vs `45` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 1 | 3 | 77.3 % | 78.0 % | 33.3 % | 33.3 % | 33.3 % | — | — |
| `4J + Insectes sans Humains` | 1 | 3 | 83.3 % | 83.3 % | 66.7 % | 0.0 % | 33.3 % | 19.4 % | 1.67 |
| `4J + Insectes (total)` | 1 | 3 | 83.3 % | 83.3 % | 66.7 % | 0.0 % | 33.3 % | 19.4 % | 1.67 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 33 | 79.8 % | 65.7 % | 66.7 % | 6.1 % | 27.3 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 18 | 79.0 % | 61.3 % | 72.2 % | 5.6 % | 22.2 % | 0.0 % |
| 4J | 6 | 80.3 % | 75.0 % | 50.0 % | 16.7 % | 33.3 % | 0.0 % |
| 5J | 6 | 80.0 % | 68.8 % | 83.3 % | 0.0 % | 16.7 % | 0.0 % |
| 6J | 3 | 83.8 % | 81.8 % | 33.3 % | 0.0 % | 66.7 % | 0.0 % |

### Couverture des assises canoniques (11 assises / 11 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMI` | `N3-HMI` | 3 | 62.6 % | 0.0 % | 33.3 % | 0.0 % |
| `N3-MOI` | `N3-MOI` | 3 | 72.7 % | 0.0 % | 33.3 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 3 | 76.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEMR` | `N4-HEMR` | 3 | 77.3 % | 33.3 % | 33.3 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 3 | 79.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 3 | 80.6 % | 0.0 % | 33.3 % | 0.0 % |
| `N4-MORI` | `N4-MROI` | 3 | 83.3 % | 0.0 % | 33.3 % | 0.0 % |
| `N6-HEMROI` | `N6-HEMROI` | 3 | 83.8 % | 0.0 % | 66.7 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERI` | `N3-ERI` | 3 | 89.9 % | 0.0 % | 33.3 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 3 | 86.9 % | 0.0 % | 33.3 % | 0.0 % |
| `N3-HER` | `N3-HER` | 3 | 84.9 % | 33.3 % | 0.0 % | 0.0 % |
| `N6-HEMROI` | `N6-HEMROI` | 3 | 83.8 % | 0.0 % | 66.7 % | 0.0 % |
| `N4-MORI` | `N4-MROI` | 3 | 83.3 % | 0.0 % | 33.3 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 3 | 80.6 % | 0.0 % | 33.3 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 3 | 79.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEMR` | `N4-HEMR` | 3 | 77.3 % | 33.3 % | 33.3 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 144 | `TAMBOUR` | 68.8 % | 0.90 | OK |
| `choix_case_gardien_3_1` | 22 | `CASE_3` | 63.6 % | 0.95 | OK |
| `deploiement_nid_4_2` | 229 | `FORET` | 65.9 % | 0.93 | OK |
| `liberation_depot_3_1` | 25 | `P1` | 40.0 % | 0.94 | OK |
| `mammifere_duel_2` | 134 | `PASSER` | 62.7 % | 0.95 | OK |
| `oiseau_choix_jeton_1_1` | 51 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 20 | `REMET_PATRON_AU_SAC` | 90.0 % | 0.47 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 50 | `D1_PREMIER` | 50.0 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 50 | `MIN_DE` | 52.0 % | 1.00 | OK |
| `oiseau_vigie_2` | 332 | `PASSER` | 64.5 % | 0.79 | OK |
| `sabotage_cible_3_2` | 175 | `REFROIDIR_ROUGE` | 58.9 % | 0.98 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 48 | `PASSER` | 43.8 % | 0.98 | OK |
| `effet:G11_PICK_DEF` | 2 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 12 | `PASSER` | 58.3 % | 0.78 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 30 | `DEPOT` | 70.0 % | 0.88 | OK |
| `effet:G15_PICK_SRC` | 31 | `PARCEL` | 61.3 % | 0.74 | OK |
| `effet:G1_CROC_RAY` | 2 | `CROC` | 100.0 % | 0.00 | OK |
| `effet:G3_MOVE_DEF` | 3 | `TUPLE_5` | 100.0 % | 0.00 | OK |
| `effet:G4_CHOOSE_MODE` | 21 | `FLIP_DUEL_BOTH` | 47.6 % | 0.78 | OK |
| `effet:G4_REDRESSER` | 6 | `VAL_1` | 66.7 % | 0.92 | OK |
| `effet:G6_COOL_OR_BACK` | 17 | `REFROIDIR` | 82.3 % | 0.67 | OK |
| `effet:G7_DUEL_MOVE` | 8 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | OK |
| `effet:G7_GUARD_ROUTE` | 15 | `TUPLE_5` | 100.0 % | 0.00 | OK |
| `effet:G8_SLIDE_REVE` | 17 | `VAL_2` | 52.9 % | 0.93 | OK |
| `effet:M1_FLIP_DUEL` | 15 | `RETOURNER_TERRITOIRE` | 100.0 % | 0.00 | OK |
| `effet:M3_MOVE_NID` | 38 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 56 | `TUPLE_4` | 75.0 % | 0.81 | OK |
| `effet:R2_SLIDE_REVE` | 15 | `VAL_1` | 53.3 % | 0.80 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 3 | `POUSSEE` | 100.0 % | 0.00 | OK |
| `effet:R5_JUMP_RANK` | 4 | `VAL_4` | 75.0 % | 0.81 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 1 | `TUPLE_2` | 100.0 % | 0.00 | OK |
| `effet:R7_SLIDE_OR_ALTER` | 10 | `ALTERER` | 90.0 % | 0.47 | OK |
| `effet:R8_ECAILLE_OR_ALTER` | 12 | `ALTERER` | 100.0 % | 0.00 | OK |
| `effet:R8_SLIDE_REVE` | 7 | `VAL_1` | 42.9 % | 0.98 | OK |
| `effet:R9_PRE_SLIDE` | 5 | `VAL_3` | 40.0 % | 0.96 | OK |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.83 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 65.68 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 27.27 pts (PASS) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 4.88 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 74.68 % |
| Quantile `P20` (20e centile) | 75.00 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 20.30 pts [17.17; 37.37] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 62.63 % / 0.00 % |
| Focus `M—H—I` (survie / Sommeil) | 62.63 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 27.27 % / 0.00 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 33.33 % / 0.00 % / 86.87 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 16.25 % (8.79% + 7.46%) |
| Taux de Ratissage (parties / tour moyen) | 39.39 % (T2.92) |
| Manipulations physiques (repère `< 537`) | 530.70 (PASS) |
| Ratio gestes / décision (repère `< 2,56`) | 2.69 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 3 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 22.22% / 0.00% / 78.96% |
| `4J` | 33.33% / 0.00% / 80.30% |
| `5J` | 16.67% / 0.00% / 80.00% |
| `6J` | 66.67% / 0.00% / 83.84% |
| `A=0` | 0.00% / 0.00% / 76.77% |
| `A=1` | 22.22% / 0.00% / 79.12% |
| `A=2` | 33.33% / 0.00% / 75.00% |
| `A=3` | 33.33% / 0.00% / 82.81% |

## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)

- **Cercles couverts** : `11` | **Quintuplés appariés (`CRN`)** : `33` (`165` parties dédiées)
- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `CONFORME`

### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)

| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` | Effondrement | Fin Tour 8 | Fin Éveil | Fin Sommeil |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| `A` | 70.29 % | [64.87, 75.71] % | `INTER_CIRCLE_CR1` | 54.50 % | 0.00 % | 84.8 % | 15.2 % | 0.0 % |
| `C1-Silo` | 70.76 % | [63.63, 77.89] % | `INTER_CIRCLE_CR1` | 53.08 % | 0.00 % | 93.9 % | 3.0 % | 3.0 % |
| `C1-Public` | 79.56 % | [74.16, 84.97] % | `INTER_CIRCLE_CR1` | 64.74 % | 0.00 % | 69.7 % | 24.2 % | 6.1 % |
| `C2` | 79.83 % | [74.77, 84.90] % | `INTER_CIRCLE_CR1` | 65.68 % | 0.00 % | 66.7 % | 27.3 % | 6.1 % |
| `B` | 83.36 % | [78.11, 88.61] % | `INTER_CIRCLE_CR1` | 69.05 % | 0.00 % | 78.8 % | 18.2 % | 3.0 % |

### B. Écarts appariés clés & Taux de résolution silencieuse

| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` |
|---|---:|---:|---:|---:|
| Poids total de l'information cachée sous paravent (B - A) | **+13.07 pts** | [+8.63, +17.52] pts | [+9.14, +17.00] pts | +14.55 pts |
| Part résolue par simple autosuffisance individuelle (C1-Public - A) | **+9.28 pts** | [+5.03, +13.52] pts | [+5.59, +12.96] pts | +10.23 pts |
| Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo) | **+8.80 pts** | [+4.03, +13.58] pts | [+5.29, +12.31] pts | +11.66 pts |
| Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public) | **+0.27 pts** | [-2.18, +2.72] pts | [-2.33, +2.87] pts | +0.94 pts |
| Gain global de coordination autour de la table (C2 - C1-Silo) | **+9.07 pts** | [+5.97, +12.17] pts | [+5.89, +12.25] pts | +12.60 pts |
| Friction résiduelle incompressible liée au silence (B - C2) | **+3.53 pts** | [+1.95, +5.10] pts | [+0.84, +6.21] pts | +3.38 pts |

- **(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler** : **`7.1 %`** (`IC 95 % [-57.6 %, 46.2 %]`) (`statut = ESTIMABLE`).
- **(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet** : **`73.0 %`** (`IC 95 % [60.1 %, 81.6 %]`) (`statut = ESTIMABLE`).

### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)

| Taille | Cercles | Quintuplés | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % Inter (`CR1`) | IC 95 % Intra (graines) | Résol. silencieuse pure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `3J` | 6 | 18 | 71.72 % | 76.94 % | 78.96 % | 80.98 % | **+2.02 pts** | [-2.17, +6.21] pts | [-1.84, +5.88] pts | 50.0 % |
| `4J` | 2 | 6 | 67.05 % | 83.71 % | 80.30 % | 85.61 % | **-3.41 pts** | [-8.22, +1.40] pts | [-11.69, +4.87] pts | -180.0 % |
| `5J` | 2 | 6 | 68.79 % | 80.91 % | 80.00 % | 85.76 % | **-0.91 pts** | [-20.16, +18.34] pts | [-9.24, +7.42] pts | -18.8 % |
| `6J` | 1 | 3 | 71.21 % | 84.34 % | 83.84 % | 88.38 % | **-0.51 pts** | — | [-9.98, +8.97] pts | -12.5 % |

### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` | Poids total `B - A` | Autosuffisance `C1-Pub - A` | Coord. pure `C2 - C1-Pub` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|
| `M` | 8 | 78.33 % | +14.31 pts | +10.48 pts | **-0.89 pts** | -2.69 pts |
| `R` | 8 | 83.26 % | +15.95 pts | +11.74 pts | **+0.25 pts** | +3.37 pts |
| `H` | 6 | 77.66 % | +14.29 pts | +10.13 pts | **+1.07 pts** | +0.31 pts |
| `E` | 7 | 81.80 % | +15.17 pts | +11.40 pts | **+0.57 pts** | +0.97 pts |
| `I` | 7 | 78.37 % | +10.46 pts | +7.47 pts | **-0.27 pts** | -0.51 pts |
| `O` | 6 | 81.13 % | +13.44 pts | +9.43 pts | **-1.06 pts** | -1.52 pts |

### E. Cercles aux plus forts et plus faibles gains de coordination (`C2 - C1-Public`, IC 95 % intra-cercle)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `TOP #1` | `N3-HER` | 3 | 68.69 % | 76.77 % | 84.85 % | 84.85 % | **+8.08 pts** | [-3.42, +19.58] pts |
| `TOP #2` | `N3-HMI` | 3 | 56.57 % | 59.60 % | 62.63 % | 64.65 % | **+3.03 pts** | [-10.01, +16.07] pts |
| `TOP #3` | `N3-MRO` | 3 | 76.77 % | 83.84 % | 86.87 % | 90.91 % | **+3.03 pts** | [-36.80, +42.86] pts |
| `TOP #4` | `N3-HEI` | 3 | 72.73 % | 74.75 % | 76.77 % | 76.77 % | **+2.02 pts** | [-6.67, +10.71] pts |
| `TOP #5` | `N5-EORMI` | 5 | 64.85 % | 78.79 % | 79.39 % | 84.24 % | **+0.61 pts** | [-24.27, +25.48] pts |
| `FLOP #1` | `N3-MOI` | 3 | 73.74 % | 76.77 % | 72.73 % | 77.78 % | **-4.04 pts** | [-12.73, +4.65] pts |
| `FLOP #2` | `N4-HEMR` | 4 | 56.82 % | 81.06 % | 77.27 % | 82.58 % | **-3.79 pts** | [-18.00, +10.42] pts |
| `FLOP #3` | `N4-MORI` | 4 | 77.27 % | 86.36 % | 83.33 % | 88.64 % | **-3.03 pts** | [-24.40, +18.34] pts |
| `FLOP #4` | `N5-HEMRO` | 5 | 72.73 % | 83.03 % | 80.61 % | 87.27 % | **-2.42 pts** | [-9.32, +4.47] pts |
| `FLOP #5` | `N6-HEMROI` | 6 | 71.21 % | 84.34 % | 83.84 % | 88.38 % | **-0.51 pts** | [-9.98, +8.97] pts |

### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)

| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 56.2 % | **15.4 %** | 10.3 % | 31.7 % | 8.3 % | 1.88 | 2.21 | +0.21 |
| `C1-Silo` | 50.2 % | **9.8 %** | 2.0 % | 27.1 % | 0.0 % | 1.55 | 1.58 | +0.00 |
| `C1-Public` | 51.2 % | **11.6 %** | 4.7 % | 30.3 % | 10.5 % | 1.79 | 1.58 | +0.03 |
| `C2` | 48.4 % | **11.8 %** | 4.3 % | 29.9 % | 11.8 % | 1.55 | 1.61 | +0.03 |
| `B` | 48.8 % | **46.5 %** | 40.9 % | 56.7 % | 7.2 % | 1.52 | 1.33 | +0.09 |

### G. Rejeu comparatif de parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)

- **Fichier JSONL `human_trace_1.0`** : `docs/traces/traces_smoke_coordination_paravent_v7_4.jsonl` (`618` décisions exportées)

#### Tirage jumeau `smoke_coordination_paravent_v7_4__twin01_N3-MRO_r12` (`N3-MRO`, `rep=12`, catégorie `silent_rescue_c2_over_c1pub`)
- **Survie finale sur ce même tirage** : `A` = 75.76 % (`25 arbres`) · `C1-Public` = 60.61 % (`20 arbres`) · `C2` = 81.82 % (`27 arbres`) · `B` = 90.91 % (`30 arbres`)
- **Tour critique divergent `T2` — Paravents cachés identiques à l'entrée de `2.1`** : J1(M): Abatteuse(M:r1.p3) dés=(6,6)->rang 6 ; J2(R): Abatteuse(R:r2.p3) dés=(4,3)->rang 3 ; J3(O): Écaille Sabotage (4,4)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(M): Lisière(G2#1), J2(R): Dépôt, J3(O): Dépôt | J1(M): Lisière(G4#4), J2(R): Lisière(G4#4), J3(O): Lisière(G2#1) | J1(M): Lisière(G4#4), J2(R): Lisière(G4#4), J3(O): Lisière(G2#1) | 3 | 0 |
| `C1-Public` | J1(M): Lisière(G2#1), J2(R): Dépôt, J3(O): Dépôt | J1(M): Lisière(G4#4), J2(R): Lisière(G2#1), J3(O): Lisière(G4#4) | J1(M): Lisière(G4#4), J2(R): Lisière(G2#1), J3(O): Lisière(G4#4) | 3 | 0 |
| `C2` | J1(M): Dépôt, J2(R): Lisière(G2#1), J3(O): Dépôt | J1(M): Lisière(G3#5), J2(R): Lisière(G2#1), J3(O): Lisière(G3#5) | J1(M): Lisière(G3#5), J2(R): Lisière(G2#1), J3(O): Lisière(G3#5) | 0 | 0 |
| `B` | J1(M): Dépôt, J2(R): Dépôt, J3(O): Lisière(G4#4) | J1(M): Lisière(G4#4), J2(R): Lisière(G2#1), J3(O): Lisière(G2#1) | J1(M): Lisière(G4#4), J2(R): Lisière(G2#1), J3(O): Lisière(G2#1) | 3 | 0 |

#### Tirage jumeau `smoke_coordination_paravent_v7_4__twin02_N3-ERI_r9` (`N3-ERI`, `rep=9`, catégorie `full_ladder_a_lt_c1pub_lt_c2_le_b`)
- **Survie finale sur ce même tirage** : `A` = 72.73 % (`24 arbres`) · `C1-Public` = 90.91 % (`30 arbres`) · `C2` = 93.94 % (`31 arbres`) · `B` = 93.94 % (`31 arbres`)
- **Tour critique divergent `T6` — Paravents cachés identiques à l'entrée de `2.1`** : J1(E): Sabotage (3,3) ; J2(R): Sabotage (6,5) ; J3(I): Écaille Sabotage (2,1)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(E): Forêt(E:r1.p4), J2(R): Forêt(R:r2.p2), J3(I): Forêt(I:r3.p4) | J1(E): Forêt(I:r3.p1), J2(R): Forêt(R:r2.p2), J3(I): Forêt(E:r1.p1) | J1(E): Forêt(I:r3.p1), J2(R): Forêt(R:r2.p2), J3(I): Forêt(E:r1.p1) | 0 | 0 |
| `C1-Public` | J1(E): Forêt(E:r1.p4), J2(R): Forêt(R:r2.p4), J3(I): Lisière(R10#5) | J1(E): Rêve(case 6), J2(R): Lisière(R10#5), J3(I): Forêt(I:r3.p2) | J1(E): Rêve(case 6), J2(R): Lisière(R10#5), J3(I): Forêt(I:r3.p2) | 0 | 0 |
| `C2` | J1(E): Forêt(E:r1.p4), J2(R): Rêve(case 6), J3(I): Forêt(I:r3.p4) | J1(E): Lisière(G14#2), J2(R): Lisière(R10#5), J3(I): Lisière(R10#5) | J1(E): Forêt(E:r1.p4), J2(R): Lisière(R10#5), J3(I): Lisière(R10#5) | 0 | 0 |
| `B` | J1(E): Forêt(E:r1.p4), J2(R): Rêve(case 5), J3(I): Forêt(I:r3.p4) | J1(E): Forêt(R:r2.p2), J2(R): Forêt(I:r3.p1), J3(I): Forêt(R:r2.p2) | J1(E): Forêt(R:r2.p2), J2(R): Forêt(I:r3.p1), J3(I): Forêt(R:r2.p2) | 0 | 0 |

#### Tirage jumeau `smoke_coordination_paravent_v7_4__twin03_N3-HEI_r4` (`N3-HEI`, `rep=4`, catégorie `silence_friction_b_over_c2`)
- **Survie finale sur ce même tirage** : `A` = 69.70 % (`23 arbres`) · `C1-Public` = 69.70 % (`23 arbres`) · `C2` = 69.70 % (`23 arbres`) · `B` = 84.85 % (`28 arbres`)
- **Tour critique divergent `T3` — Paravents cachés identiques à l'entrée de `2.1`** : J1(H): Le Patron (4,3) ; J2(E): Sabotage (5,1) ; J3(I): Bulldozer(H:r1.p2) dés=(5,1)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(R1#0), J2(E): Forêt(E:r2.p4), J3(I): Forêt(I:r3.p4) | J1(H): Lisière(R6#5), J2(E): Lisière(R6#5), J3(I): Lisière(R1#0) | J1(H): Lisière(R6#5), J2(E): Lisière(R6#5), J3(I): Lisière(R1#0) | 0 | 2 |
| `C1-Public` | J1(H): Forêt(H:r1.p3), J2(E): Lisière(M5#3), J3(I): Lisière(M5#3) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(M4#4), J3(I): Lisière(M4#4) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(M4#4), J3(I): Lisière(M4#4) | 0 | 1 |
| `C2` | J1(H): Forêt(H:r1.p3), J2(E): Lisière(R2#1), J3(I): Lisière(R10#2) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(M5#3), J3(I): Lisière(R2#1) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(R10#2), J3(I): Lisière(R2#1) | 0 | 1 |
| `B` | J1(H): Forêt(E:r2.p1), J2(E): Rêve(case 5), J3(I): Lisière(M4#4) | J1(H): Lisière(M4#4), J2(E): Lisière(R1#0), J3(I): Lisière(R1#0) | J1(H): Lisière(M4#4), J2(E): Lisière(R1#0), J3(I): Lisière(R1#0) | 0 | 2 |
