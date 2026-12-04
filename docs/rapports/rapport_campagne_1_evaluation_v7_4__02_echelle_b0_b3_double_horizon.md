# Rapport d'analyse — `campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon`

- **Campagne** : `campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T06:18:13Z` | **Mode** : `4` | **Parties simulées** : `10 244`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (9.4 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (29.8 pts : N4-HMRI=64.4% vs N3-ERO=94.2%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.10 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 98.8 % (n=18654).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 91.4 % (n=10256).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 93.7 % (n=7388).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 97.4 % (n=2058).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 99.7 % (n=2831).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 98.2 % (n=6889).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 98.7 % (n=9014).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 91.1 % (n=2546).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 96.0 % (n=15954).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 93.0 % (n=1186).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.2 % (n=5246).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 98.7 % (n=7949).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 70.8 % |
| Queue basse CVaR20 | 43.9 % |
| Fin Tour 8 | 83.6 % |
| Fin Sommeil (Rêves rang 1) | 4.0 % |
| Fin Éveil (Gardiens A+1) | 12.4 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.81 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 70.8 % | 71.0 % | +0.20 pts (`IC95 [+0.17, +0.23] pts`) |
| Queue basse CVaR20 | 43.9 % | 43.9 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.81 tours | 8.00 tours | +0.19 tours |
| Gestes physiques / partie | 654.8 | 669.8 | +15.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `1679` parties (`16.4 %` du total) — survie à la clôture `83.4 %` → survie au Tour 8 `84.6 %` (usure post-victoire `+1.24 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.12 → 6.62 (T8 `6.47`) | 2.02 → 5.69 (T8 `6.01`) | 1.36 (2.5 %) / 1.43 | 0.6 % | 3.26 / 3.50 | 0.40 / 0.44 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.02 · T4: 0.12 · T5: 0.31 · T6: 0.45 · T7: 0.79 · T8: 0.39
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.05 · T6: 0.07 · T7: 0.16 · T8: 0.13
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.52` · Rêves `0.37` · Nids `0.19`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 197 | +3.75 pts | +3.53 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`8.6 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.4 % · T6: 1.9 % · T7: 6.3 %
- **Éveil de la Forêt (`22.2 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.1 % · T6: 3.1 % · T7: 19.0 %
- **Fin normale Tour 8** : `69.2 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `216` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `22.2 %` · Survie moyenne = `76.9 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 84 | 81.0 % | 82.1 % | 0.0 % | 17.9 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 720 | 78.3 % | 72.4 % | 4.0 % | 23.6 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 1560 | 80.3 % | 67.0 % | 11.2 % | 21.8 % | 0.00 % |
| Animaux sauvages `a=0` | 12 | 68.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 216 | 76.9 % | 71.3 % | 6.5 % | 22.2 % | 0.00 % |
| Animaux sauvages `a=2` | 864 | 78.2 % | 69.9 % | 8.0 % | 22.1 % | 0.00 % |
| Animaux sauvages `a=3` | 1272 | 81.3 % | 68.1 % | 9.4 % | 22.5 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 728 | `-0.80` | `+0.0` | 1.32 | 2.00 | 7.8 % | 42.6 % | 49.6 % |
| Sommeil du Patron | 203 | `-0.87` | `-1.0` | 1.54 | 2.00 | 7.9 % | 41.9 % | 50.2 % |
| Éveil de la Forêt | 525 | `-0.78` | `+0.0` | 1.22 | 2.00 | 7.8 % | 42.9 % | 49.3 % |
| Déclenchée au `T5` | 13 | `-2.69` | `-3.0` | 1.80 | 2.00 | 0.0 % | 15.4 % | 84.6 % |
| Déclenchée au `T6` | 117 | `-0.96` | `-1.0` | 1.52 | 2.00 | 14.5 % | 25.6 % | 59.8 % |
| Déclenchée au `T7` | 598 | `-0.73` | `+0.0` | 1.23 | 2.00 | 6.7 % | 46.5 % | 46.8 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `85.3 %` des cas · intacte jusqu'au T8 `83.2 %` · brisée au moins une fois `16.8 %` · réapparue après rupture `2.1 %`.
- **Réorientation en mode continuation** : `0.78` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.29` / partie (`0` extraite : `7.5 %` · `1` extraite : `43.4 %` · `2` extraites : `49.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.61` / partie.
- **Privilège des Oiseaux face au Patron** (`2077` tirages vus) : gardé `10.0 %` vs remis au sac `90.0 %`.
- **Tuiles actives démontées (Jeu édité)** : `2.06` / partie (dont Acte 1 : `1.82`) — *La Piste des Gardiens* `0.76` · *La fumée du cigare (Rêves)* `0.98` · *Nids* `0.32` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.29` / total `2.73` (survie `73.1 %`) vs `4J sans I` : Acte 1 = `1.61` / total `1.74` (survie `80.6 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 84 | 81.0 % | 81.0 % | 82.1 % | 0.0 % (`0.0` / `0.0`) | 17.9 % (`0.0` / `17.9`) |
| `o_1` | 60 | 720 | 78.3 % | 78.7 % | 72.4 % | 4.0 % (`0.0` / `4.0`) | 23.6 % (`0.0` / `23.6`) |
| `o_2` | 130 | 1560 | 80.3 % | 80.8 % | 67.0 % | 11.2 % (`0.0` / `11.2`) | 21.8 % (`0.0` / `21.8`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.62` / partie (`0.64` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.984` / partie (dont au **rang 1** : `0.060` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`1920` parties)** : Déploiement Nids = `17.9 %` *La fumée du cigare* (`BUG`) / `82.1 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.83` *fumée* / `13.20` *forêt* · Parades avec Insectes = `0.98` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `28.8 %` (`1083` *Campement* vs `2675` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 180 | 80.6 % | 80.7 % | 68.3 % | 15.0 % | 16.7 % | — | — |
| `4J + Insectes sans Humains` | 12 | 144 | 76.5 % | 77.1 % | 73.6 % | 1.4 % | 25.0 % | 17.4 % | 1.72 |
| `4J + Humains + Insectes` | 18 | 216 | 70.9 % | 71.5 % | 77.3 % | 4.2 % | 18.5 % | 17.6 % | 1.51 |
| `4J + Insectes (total)` | 30 | 360 | 73.1 % | 73.8 % | 75.8 % | 3.1 % | 21.1 % | 17.5 % | 1.59 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 2364 | 51.7 % | 29.0 % | 99.3 % | 0.0 % | 0.7 % | 0.0 % |
| `B1` | 2364 | 64.8 % | 48.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 2364 | 79.7 % | 66.4 % | 69.2 % | 8.6 % | 22.2 % | 0.0 % |
| `B2_OPEN` | 2364 | 82.8 % | 70.1 % | 69.3 % | 4.9 % | 25.9 % | 0.0 % |
| `B3` | 788 | 83.4 % | 71.5 % | 73.7 % | 11.0 % | 15.2 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +3.75 pts (sur 197 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +4.5 pts, sommeil: +2.5 pts, eveil: -7.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N3-HEI` : B3=81.1 % vs B2=65.1 % (`+15.9 pts`)
  - `N4-ERIO` : B3=83.0 % vs B2=68.8 % (`+14.2 pts`)
  - `N4-HMOI` : B3=77.3 % vs B2=65.9 % (`+11.4 pts`)
  - `N5-HMRIO` : B3=78.6 % vs B2=67.3 % (`+11.4 pts`)
  - `N6-HRMIEO` : B3=82.6 % vs B2=71.6 % (`+11.0 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 1040 | 75.4 % | 46.3 % | 82.3 % | 3.0 % | 14.7 % | 0.0 % |
| 4J | 2340 | 66.0 % | 37.5 % | 86.1 % | 3.0 % | 10.8 % | 0.0 % |
| 5J | 3744 | 70.3 % | 44.2 % | 83.3 % | 4.6 % | 12.1 % | 0.0 % |
| 6J | 3120 | 73.5 % | 49.5 % | 82.5 % | 4.2 % | 13.3 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMRI` | `N4-HMRI` | 12 | 64.4 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 12 | 65.1 % | 16.7 % | 0.0 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 12 | 66.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 12 | 66.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 12 | 68.0 % | 8.3 % | 16.7 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 12 | 68.4 % | 0.0 % | 33.3 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 12 | 68.8 % | 8.3 % | 0.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 12 | 68.9 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 12 | 94.2 % | 0.0 % | 75.0 % | 0.0 % |
| `N4-HERO` | `N4-HERO` | 12 | 90.7 % | 0.0 % | 16.7 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 12 | 89.7 % | 0.0 % | 33.3 % | 0.0 % |
| `N6-HMREIO` | `N6-HEMROI` | 12 | 89.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HOREI` | `N5-HEROI` | 12 | 87.9 % | 8.3 % | 16.7 % | 0.0 % |
| `N5-HREMO` | `N5-HEMRO` | 12 | 87.3 % | 41.7 % | 41.7 % | 0.0 % |
| `N6-HEROIM` | `N6-HEMROI` | 12 | 87.2 % | 8.3 % | 0.0 % | 0.0 % |
| `N6-HEROMI` | `N6-HEMROI` | 12 | 87.0 % | 0.0 % | 25.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 66560 | `TAMBOUR` | 80.0 % | 0.72 | OK |
| `choix_case_gardien_3_1` | 7875 | `CASE_3` | 48.5 % | 0.66 | OK |
| `deploiement_nid_4_2` | 58571 | `BUG` | 56.7 % | 0.99 | OK |
| `liberation_depot_3_1` | 1097 | `P2` | 32.0 % | 0.90 | OK |
| `mammifere_duel_2` | 64411 | `PASSER` | 59.5 % | 0.97 | OK |
| `oiseau_choix_jeton_1_1` | 18654 | `GARDE_SABOTAGE_ECAILLE` | 98.8 % | 0.09 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 10256 | `REMET_PATRON_AU_SAC` | 91.4 % | 0.42 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 34509 | `D1_PREMIER` | 51.9 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 34509 | `MAX_DE` | 58.3 % | 0.98 | OK |
| `oiseau_vigie_2` | 134822 | `PASSER` | 53.5 % | 0.89 | OK |
| `piege_accalmie_5_2` | 503 | `P4` | 56.3 % | 0.76 | OK |
| `sabotage_cible_3_2` | 41605 | `REFROIDIR_ROUGE` | 66.8 % | 0.92 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 23811 | `PASSER` | 49.3 % | 0.95 | OK |
| `effet:G11_PICK_DEF` | 7388 | `CIBLE_PARCELLE_OU_MACHINE` | 93.7 % | 0.34 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 300 | `REVE` | 59.0 % | 0.98 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 6068 | `PASSER` | 27.0 % | 0.95 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 7297 | `DEPOT` | 54.7 % | 0.99 | OK |
| `effet:G15_PICK_SRC` | 15530 | `PARCEL` | 56.5 % | 0.76 | OK |
| `effet:G1_CROC_RAY` | 2058 | `CROC` | 97.4 % | 0.17 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 2831 | `TUPLE_5` | 99.7 % | 0.03 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 8305 | `REDRESSER` | 50.2 % | 0.93 | OK |
| `effet:G4_REDRESSER` | 3800 | `VAL_2` | 45.6 % | 0.84 | OK |
| `effet:G6_COOL_OR_BACK` | 6225 | `REFROIDIR` | 75.9 % | 0.80 | OK |
| `effet:G7_DUEL_MOVE` | 6889 | `CIBLE_PARCELLE_OU_MACHINE` | 98.2 % | 0.13 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 9014 | `TUPLE_5` | 98.7 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 3817 | `VAL_1` | 38.6 % | 0.82 | OK |
| `effet:M1_FLIP_DUEL` | 2546 | `RETOURNER_TERRITOIRE` | 91.1 % | 0.43 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 15954 | `CIBLE_PARCELLE_OU_MACHINE` | 96.0 % | 0.24 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 13390 | `TUPLE_4` | 72.5 % | 0.85 | OK |
| `effet:R10_JUMP_BUG_RANK` | 246 | `VAL_0` | 38.6 % | 0.88 | OK |
| `effet:R2_SLIDE_REVE` | 2519 | `VAL_1` | 48.2 % | 0.75 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 395 | `POUSSEE` | 79.0 % | 0.74 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 409 | `VAL_0` | 27.6 % | 0.90 | OK |
| `effet:R5_JUMP_RANK` | 7154 | `VAL_0` | 23.5 % | 0.94 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 1186 | `TUPLE_2` | 93.0 % | 0.37 | ⚠️ FAUX DILEMME |
| `effet:R7_SLIDE_OR_ALTER` | 5246 | `ALTERER` | 94.2 % | 0.32 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 7949 | `ALTERER` | 98.7 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 3569 | `VAL_1` | 39.8 % | 0.78 | OK |
| `effet:R9_PRE_SLIDE` | 1747 | `VAL_0` | 36.0 % | 0.75 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.jsonl` (16 parties, 1104 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N3-HMI` | `TOUR_8_ATTEINT` | 8 | 3.0 % | 48 |
| `best_score` | `B2_OPEN` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 49 |
| `early_sommeil` | `B3` | `BASE` | `N3-HMO` | `TOUR_8_ATTEINT` | 8 | 87.9 % | 54 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-HEO` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 48 |
| `tour8_clutch` | `B0` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N3-HEI` | `REVE_RANG_1` | 7 | 78.8 % | 45 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HMOIR` | `TOUR_8_ATTEINT` | 8 | 45.5 % | 92 |
| `v65_curupira_rank1` | `B2` | `BASE` | `N6-HMERIO` | `TOUR_8_ATTEINT` | 8 | 83.3 % | 99 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N3-HMO` | `TOUR_8_ATTEINT` | 8 | 84.9 % | 52 |
| `v65_tapir_bourbier` | `B3` | `BASE` | `N4-HMIR` | `TOUR_8_ATTEINT` | 8 | 77.3 % | 70 |
| `v65_ratissage_rush` | `B2` | `BASE` | `N5-HMERI` | `TOUR_8_ATTEINT` | 8 | 52.7 % | 85 |
| `v65_void_strikes_p1` | `B2` | `BASE` | `N6-HMEORI` | `TOUR_8_ATTEINT` | 8 | 89.4 % | 118 |
| `collapse_worst` | `B0` | `BASE` | `N4-HROI` | `TOUR_8_ATTEINT` | 8 | 4.5 % | 64 |
| `best_score` | `B2_OPEN` | `BASE` | `N3-HER` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 58 |
| `early_sommeil` | `B2` | `BASE` | `N6-HMEIOR` | `TOUR_8_ATTEINT` | 8 | 93.9 % | 107 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-EOI` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 51 |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.72 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 66.42 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 29.80 pts (FAIL · IC95 incertain) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 0.79 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | +3.75 pts (FAIL · REJECTED) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 74.14 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 24.68 pts [27.27; 40.34] |
| Gain `B2 - B1` / `B2_OPEN - B2` | +14.87 pts / +3.08 pts |
| 30 assises Humains sans Entités (survie / Sommeil) | 75.40 % / 5.00 % |
| Focus `M—H—I` (survie / Sommeil) | 74.75 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 22.21 % / 0.55 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 16.67 % / 0.00 % / 84.85 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.73 % (10.81% + 6.92%) |
| Taux de Ratissage (parties / tour moyen) | 21.95 % (T3.50) |
| Manipulations physiques (repère `< 537`) | 669.04 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.68 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 11 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 25.00% / 1.25% / 82.75% |
| `4J` | 19.63% / 0.00% / 75.61% |
| `5J` | 22.57% / 0.35% / 79.58% |
| `6J` | 22.78% / 0.97% / 81.96% |
| `A=0` | 0.00% / 0.00% / 68.94% |
| `A=1` | 22.22% / 0.46% / 76.88% |
| `A=2` | 22.11% / 0.46% / 78.21% |
| `A=3` | 22.48% / 0.63% / 81.33% |
