# Rapport d'analyse — `smoke_campagne_v7_4_double_horizon`

- **Campagne** : `smoke_campagne_v7_4_double_horizon` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-03T12:28:03Z` | **Mode** : `4` | **Parties simulées** : `396`
- **Tables** : `BENCHMARK_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_smoke_campagne_v7_4_double_horizon.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_smoke_campagne_v7_4_double_horizon.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (9.7 pts : 4J vs 6J).
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `tour_8` (+18.2 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`B3_BASCULE_FIN`) : B3 MCTS décale fortement la fin `eveil` (-18.2 pts vs B2) — exploit possible.
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.10 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 98.4 % (n=740).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 91.5 % (n=212).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=32).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=48).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=60).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=56).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=88).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 97.1 % (n=140).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 93.7 % (n=444).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 73.3 % |
| Queue basse CVaR20 | 47.9 % |
| Fin Tour 8 | 88.1 % |
| Fin Sommeil (Rêves rang 1) | 2.8 % |
| Fin Éveil (Gardiens A+1) | 9.1 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.83 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 73.3 % | 73.5 % | +0.20 pts (`IC95 [-0.10, +0.50] pts`) |
| Queue basse CVaR20 | 47.9 % | 47.9 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.83 tours | 8.00 tours | +0.17 tours |
| Gestes physiques / partie | 522.0 | 531.9 | +9.9 |

- **Sous-ensemble à fin anticipée poursuivie** : `47` parties (`11.9 %` du total) — survie à la clôture `83.4 %` → survie au Tour 8 `85.0 %` (usure post-victoire `+1.66 pts`).

| Variante | Parties | Survie Jeu édité | CVaR20 Édité | Survie Tour 8 | CVaR20 T8 | Écart `T8 - Édité` |
|---|---:|---:|---:|---:|---:|---:|
| `FINS_V7_4_INTEGRAL__CLOS_ASAP` | 99 | 73.4 % | 47.9 % | 73.6 % | 47.9 % | +0.24 pts |
| `FINS_V7_4_INTEGRAL__CLOS_MAX_TREES` | 99 | 73.4 % | 47.9 % | 73.6 % | 47.9 % | +0.22 pts |
| `FINS_V7_4_UNIFIED__CLOS_ASAP` | 99 | 73.2 % | 47.9 % | 73.3 % | 47.9 % | +0.17 pts |
| `FINS_V7_4_UNIFIED__CLOS_MAX_TREES` | 99 | 73.2 % | 47.9 % | 73.4 % | 47.9 % | +0.15 pts |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `FINS_V7_4_INTEGRAL__CLOS_ASAP` | 5.36 → 4.04 (T8 `4.00`) | 1.73 → 4.54 (T8 `4.68`) | 0.95 (2.3 %) / 0.95 | 0.0 % | 2.50 / 2.59 | 0.50 / 0.50 |
| `FINS_V7_4_INTEGRAL__CLOS_MAX_TREES` | 5.36 → 4.04 (T8 `4.00`) | 1.73 → 4.54 (T8 `4.68`) | 0.95 (2.3 %) / 0.95 | 0.0 % | 2.50 / 2.59 | 0.50 / 0.50 |
| `FINS_V7_4_UNIFIED__CLOS_ASAP` | 5.23 → 4.09 (T8 `4.00`) | 1.77 → 4.41 (T8 `4.59`) | 1.09 (2.6 %) / 1.09 | 0.0 % | 2.50 / 2.54 | 0.36 / 0.36 |
| `FINS_V7_4_UNIFIED__CLOS_MAX_TREES` | 5.23 → 4.09 (T8 `4.00`) | 1.77 → 4.41 (T8 `4.59`) | 1.09 (2.6 %) / 1.09 | 0.0 % | 2.50 / 2.54 | 0.36 / 0.36 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.06 · T4: 0.14 · T5: 0.20 · T6: 0.30 · T7: 0.58 · T8: 0.32
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.03 · T4: 0.04 · T5: 0.03 · T6: 0.04 · T7: 0.09 · T8: 0.21
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.15` · Rêves `0.23` · Nids `0.21`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `FINS_V7_4_INTEGRAL__CLOS_ASAP` | 11 | +2.05 pts | +2.05 pts |
| `FINS_V7_4_INTEGRAL__CLOS_MAX_TREES` | 11 | +2.05 pts | +2.05 pts |
| `FINS_V7_4_UNIFIED__CLOS_ASAP` | 11 | +3.57 pts | +3.57 pts |
| `FINS_V7_4_UNIFIED__CLOS_MAX_TREES` | 11 | +3.57 pts | +3.57 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`4.5 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 2.3 % · T7: 2.3 %
- **Éveil de la Forêt (`18.2 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 2.3 % · T7: 15.9 %
- **Fin normale Tour 8** : `77.3 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`3` assises, `24` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `81.1 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 24 | 83.1 % | 83.3 % | 0.0 % | 16.7 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 24 | 79.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 40 | 81.9 % | 60.0 % | 10.0 % | 30.0 % | 0.00 % |
| Animaux sauvages `a=0` | 8 | 78.0 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 24 | 81.1 % | 91.7 % | 8.3 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 16 | 82.6 % | 75.0 % | 12.5 % | 12.5 % | 0.00 % |
| Animaux sauvages `a=3` | 40 | 82.4 % | 65.0 % | 0.0 % | 35.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 20 | `-0.50` | `+0.0` | 0.83 | 1.00 | 0.0 % | 70.0 % | 30.0 % |
| Sommeil du Patron | 4 | `+0.00` | `+0.0` | 0.00 | 0.00 | 0.0 % | 100.0 % | 0.0 % |
| Éveil de la Forêt | 16 | `-0.62` | `+0.0` | 0.89 | 1.25 | 0.0 % | 62.5 % | 37.5 % |
| Déclenchée au `T6` | 4 | `-0.50` | `-0.5` | 0.58 | 1.00 | 0.0 % | 50.0 % | 50.0 % |
| Déclenchée au `T7` | 16 | `-0.50` | `+0.0` | 0.89 | 0.50 | 0.0 % | 75.0 % | 25.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `100.0 %` des cas · intacte jusqu'au T8 `100.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `0.30` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `1.21` / partie (`0` extraite : `0.0 %` · `1` extraite : `47.2 %` · `2` extraites : `52.8 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.55` / partie.
- **Privilège des Oiseaux face au Patron** (`36` tirages vus) : gardé `11.1 %` vs remis au sac `88.9 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.32` / partie (dont Acte 1 : `0.91`) — *La Piste des Gardiens* `0.68` · *La fumée du cigare (Rêves)* `0.36` · *Nids* `0.27` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `1.00` / total `1.00` (survie `75.0 %`) vs `4J sans I` : Acte 1 = `1.50` / total `2.00` (survie `77.3 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 3 | 24 | 83.1 % | 83.1 % | 83.3 % | 0.0 % (`0.0` / `0.0`) | 16.7 % (`0.0` / `16.7`) |
| `o_1` | 3 | 24 | 79.9 % | 79.9 % | 100.0 % | 0.0 % (`0.0` / `0.0`) | 0.0 % (`0.0` / `0.0`) |
| `o_2` | 5 | 40 | 81.9 % | 82.3 % | 60.0 % | 10.0 % (`0.0` / `10.0`) | 30.0 % (`0.0` / `30.0`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.36` / partie (`0.50` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.364` / partie (dont au **rang 1** : `0.045` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`56` parties)** : Déploiement Nids = `16.1 %` *La fumée du cigare* (`BUG`) / `83.9 %` *Forêt* · Inutilisés fin de partie (Édité) = `2.50` *fumée* / `17.86` *forêt* · Parades avec Insectes = `1.00` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `28.3 %` (`52` *Campement* vs `132` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 1 | 8 | 77.3 % | 77.8 % | 50.0 % | 25.0 % | 25.0 % | — | — |
| `4J + Insectes sans Humains` | 1 | 8 | 75.0 % | 75.0 % | 100.0 % | 0.0 % | 0.0 % | 14.0 % | 0.00 |
| `4J + Insectes (total)` | 1 | 8 | 75.0 % | 75.0 % | 100.0 % | 0.0 % | 0.0 % | 14.0 % | 0.00 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 88 | 52.7 % | 31.1 % | 90.9 % | 0.0 % | 9.1 % | 0.0 % |
| `B1` | 88 | 72.4 % | 59.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 88 | 81.7 % | 73.5 % | 77.3 % | 4.5 % | 18.2 % | 0.0 % |
| `B2_OPEN` | 88 | 81.3 % | 70.1 % | 80.7 % | 5.7 % | 13.6 % | 0.0 % |
| `B3` | 44 | 83.4 % | 69.8 % | 95.5 % | 4.5 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +2.81 pts (sur 44 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +18.2 pts, sommeil: +0.0 pts, eveil: -18.2 pts, effondrement: -0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N3-HEI` : B3=87.9 % vs B2=72.7 % (`+15.2 pts`)
  - `N3-HEI` : B3=87.9 % vs B2=72.7 % (`+15.2 pts`)
  - `N3-MRO` : B3=90.9 % vs B2=78.8 % (`+12.1 pts`)
  - `N3-MRO` : B3=90.9 % vs B2=78.8 % (`+12.1 pts`)
  - `N3-MRO` : B3=90.9 % vs B2=78.8 % (`+12.1 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 216 | 75.0 % | 49.9 % | 88.9 % | 1.9 % | 9.3 % | 0.0 % |
| 4J | 72 | 67.4 % | 46.0 % | 90.3 % | 6.9 % | 2.8 % | 0.0 % |
| 5J | 72 | 72.2 % | 42.6 % | 91.7 % | 2.8 % | 5.6 % | 0.0 % |
| 6J | 36 | 77.1 % | 55.5 % | 72.2 % | 0.0 % | 27.8 % | 0.0 % |

### Couverture des assises canoniques (11 assises / 11 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-MORI` | `N4-MROI` | 2 | 75.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-ERI` | `N3-ERI` | 2 | 77.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEMR` | `N4-HEMR` | 2 | 77.3 % | 0.0 % | 50.0 % | 0.0 % |
| `N3-HMI` | `N3-HMI` | 2 | 78.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 2 | 80.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 2 | 82.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 2 | 83.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEMROI` | `N6-HEMROI` | 2 | 84.9 % | 0.0 % | 100.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-MOI` | `N3-MOI` | 2 | 87.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 2 | 86.4 % | 0.0 % | 50.0 % | 0.0 % |
| `N3-HER` | `N3-HER` | 2 | 86.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEMROI` | `N6-HEMROI` | 2 | 84.9 % | 0.0 % | 100.0 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 2 | 83.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 2 | 82.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 2 | 80.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMI` | `N3-HMI` | 2 | 78.8 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 1728 | `TAMBOUR` | 79.9 % | 0.72 | OK |
| `choix_case_gardien_3_1` | 244 | `CASE_3` | 52.5 % | 0.68 | OK |
| `deploiement_nid_4_2` | 2406 | `BUG` | 52.2 % | 1.00 | OK |
| `liberation_depot_3_1` | 220 | `P2` | 31.8 % | 0.95 | OK |
| `mammifere_duel_2` | 2558 | `PASSER` | 68.9 % | 0.89 | OK |
| `oiseau_choix_jeton_1_1` | 740 | `GARDE_SABOTAGE_ECAILLE` | 98.4 % | 0.12 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 212 | `REMET_PATRON_AU_SAC` | 91.5 % | 0.42 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 612 | `D2_SECOND` | 57.2 % | 0.98 | OK |
| `oiseau_de_min_vs_max` | 612 | `MAX_DE` | 50.0 % | 1.00 | OK |
| `oiseau_vigie_2` | 3536 | `PASSER` | 55.6 % | 0.82 | OK |
| `piege_accalmie_5_2` | 12 | `P3` | 33.3 % | 1.00 | OK |
| `sabotage_cible_3_2` | 1888 | `REFROIDIR_ROUGE` | 65.2 % | 0.93 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 694 | `PASSER` | 49.6 % | 0.95 | OK |
| `effet:G11_PICK_DEF` | 32 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 8 | `REVE` | 100.0 % | 0.00 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 98 | `PASSER` | 38.8 % | 0.87 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 308 | `DEPOT` | 61.0 % | 0.96 | OK |
| `effet:G15_PICK_SRC` | 506 | `PARCEL` | 67.2 % | 0.66 | OK |
| `effet:G1_CROC_RAY` | 48 | `CROC` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 60 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 252 | `REDRESSER` | 50.8 % | 0.92 | OK |
| `effet:G4_REDRESSER` | 96 | `VAL_1` | 75.0 % | 0.66 | OK |
| `effet:G6_COOL_OR_BACK` | 198 | `REFROIDIR` | 77.8 % | 0.76 | OK |
| `effet:G7_DUEL_MOVE` | 56 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 88 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 140 | `VAL_1` | 37.1 % | 0.81 | OK |
| `effet:M1_FLIP_DUEL` | 140 | `RETOURNER_TERRITOIRE` | 97.1 % | 0.19 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 444 | `CIBLE_PARCELLE_OU_MACHINE` | 93.7 % | 0.34 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 478 | `TUPLE_4` | 74.1 % | 0.83 | OK |
| `effet:R10_JUMP_BUG_RANK` | 16 | `VAL_0` | 50.0 % | 0.95 | OK |
| `effet:R2_SLIDE_REVE` | 120 | `VAL_1` | 51.7 % | 0.75 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 16 | `POUSSEE` | 62.5 % | 0.95 | OK |
| `effet:R5_JUMP_RANK` | 68 | `VAL_4` | 32.4 % | 0.93 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 18 | `TUPLE_2` | 100.0 % | 0.00 | OK |
| `effet:R8_ECAILLE_OR_ALTER` | 72 | `ALTERER` | 88.9 % | 0.50 | OK |
| `effet:R8_SLIDE_REVE` | 50 | `VAL_1` | 44.0 % | 0.90 | OK |
| `effet:R9_PRE_SLIDE` | 52 | `VAL_2` | 46.1 % | 0.86 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_smoke_campagne_v7_4_double_horizon.jsonl` (6 parties, 333 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `FINS_V7_4_INTEGRAL__CLOS_ASAP` | `N3-ERI` | `TOUR_8_ATTEINT` | 8 | 12.1 % | 48 |
| `best_score` | `B3` | `FINS_V7_4_INTEGRAL__CLOS_ASAP` | `N3-MOI` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 58 |
| `early_sommeil` | `B2_OPEN` | `FINS_V7_4_UNIFIED__CLOS_ASAP` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 81.8 % | 70 |
| `eveil_success` | `B2_OPEN` | `FINS_V7_4_INTEGRAL__CLOS_ASAP` | `N3-MRO` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 49 |
| `tour8_clutch` | `B0` | `FINS_V7_4_INTEGRAL__CLOS_ASAP` | `N4-MORI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `b3_vs_b2_outlier` | `B3` | `FINS_V7_4_UNIFIED__CLOS_ASAP` | `N3-HEI` | `REVE_RANG_1` | 7 | 60.6 % | 44 |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 81.68 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 73.52 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 12.88 pts (PASS) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 2.27 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | +3.57 pts (FAIL) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 76.19 % |
| Quantile `P20` (20e centile) | 75.76 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 11.28 pts [9.85; 20.46] |
| Gain `B2 - B1` / `B2_OPEN - B2` | +9.05 pts / -0.65 pts |
| 30 assises Humains sans Entités (survie / Sommeil) | 78.79 % / 0.00 % |
| Focus `M—H—I` (survie / Sommeil) | 78.79 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 18.18 % / 0.00 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 50.00 % / 0.00 % / 86.36 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 15.33 % (9.67% + 5.66%) |
| Taux de Ratissage (parties / tour moyen) | 18.18 % (T2.00) |
| Manipulations physiques (repère `< 537`) | 533.41 (PASS) |
| Ratio gestes / décision (repère `< 2,56`) | 2.62 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 6 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 8.33% / 0.00% / 82.58% |
| `4J` | 12.50% / 0.00% / 76.14% |
| `5J` | 12.50% / 0.00% / 82.95% |
| `6J` | 100.00% / 0.00% / 84.85% |
| `A=0` | 0.00% / 0.00% / 78.03% |
| `A=1` | 0.00% / 0.00% / 81.06% |
| `A=2` | 12.50% / 0.00% / 82.58% |
| `A=3` | 35.00% / 0.00% / 82.42% |
