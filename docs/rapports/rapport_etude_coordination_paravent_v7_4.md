# Rapport d'analyse — `etude_coordination_paravent_v7_4`

- **Campagne** : `etude_coordination_paravent_v7_4` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-03T21:31:37Z` | **Mode** : `4` | **Parties simulées** : `7 092`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v7_4.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_etude_coordination_paravent_v7_4.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.1 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (29.0 pts : N4-HMOI=64.3% vs N3-ERO=93.3%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.80 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 100.0 % (n=15427).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 97.2 % (n=5431).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 100.0 % (n=983).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 100.0 % (n=1825).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=4619).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 100.0 % (n=6956).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 100.0 % (n=2088).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 100.0 % (n=12168).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 100.0 % (n=1094).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.4 % (n=5473).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 100.0 % (n=7985).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.4 % |
| Queue basse CVaR20 | 66.2 % |
| Fin Tour 8 | 69.0 % |
| Fin Sommeil (Rêves rang 1) | 8.7 % |
| Fin Éveil (Gardiens A+1) | 22.3 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.62 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 79.4 % | 79.8 % | +0.40 pts (`IC95 [+0.34, +0.45] pts`) |
| Queue basse CVaR20 | 66.2 % | 66.4 % | +0.23 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.62 tours | 8.00 tours | +0.38 tours |
| Gestes physiques / partie | 668.5 | 698.7 | +30.2 |

- **Sous-ensemble à fin anticipée poursuivie** : `2197` parties (`31.0 %` du total) — survie à la clôture `81.9 %` → survie au Tour 8 `83.2 %` (usure post-victoire `+1.28 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.11 → 6.61 (T8 `6.48`) | 2.07 → 5.69 (T8 `6.02`) | 1.33 (2.5 %) / 1.41 | 0.6 % | 3.21 / 3.44 | 0.38 / 0.43 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.04 · T4: 0.24 · T5: 0.56 · T6: 0.75 · T7: 1.17 · T8: 0.47
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.05 · T6: 0.06 · T7: 0.15 · T8: 0.10
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.39` · Rêves `0.60` · Nids `0.22`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`8.7 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 2.4 % · T7: 6.1 %
- **Éveil de la Forêt (`22.3 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.3 % · T6: 3.7 % · T7: 18.3 %
- **Fin normale Tour 8** : `69.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `648` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `21.8 %` · Survie moyenne = `75.9 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 252 | 80.1 % | 79.8 % | 0.0 % | 20.2 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 2160 | 78.0 % | 74.2 % | 4.1 % | 21.7 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 4680 | 80.0 % | 66.0 % | 11.3 % | 22.7 % | 0.00 % |
| Animaux sauvages `a=0` | 36 | 76.0 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 648 | 75.9 % | 72.8 % | 5.4 % | 21.8 % | 0.00 % |
| Animaux sauvages `a=2` | 2592 | 77.8 % | 70.1 % | 8.3 % | 21.6 % | 0.00 % |
| Animaux sauvages `a=3` | 3816 | 81.1 % | 67.3 % | 9.6 % | 23.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 2197 | `-0.73` | `+0.0` | 1.29 | 2.00 | 9.0 % | 43.1 % | 47.8 % |
| Sommeil du Patron | 616 | `-0.63` | `+0.0` | 1.37 | 1.00 | 12.2 % | 43.5 % | 44.3 % |
| Éveil de la Forêt | 1581 | `-0.77` | `+0.0` | 1.26 | 2.00 | 7.8 % | 43.0 % | 49.2 % |
| Déclenchée au `T5` | 42 | `-0.67` | `-0.5` | 1.66 | 2.00 | 21.4 % | 28.6 % | 50.0 % |
| Déclenchée au `T6` | 429 | `-0.82` | `-1.0` | 1.47 | 2.00 | 10.3 % | 35.0 % | 54.8 % |
| Déclenchée au `T7` | 1726 | `-0.71` | `+0.0` | 1.24 | 2.00 | 8.4 % | 45.5 % | 46.1 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `82.2 %` des cas · intacte jusqu'au T8 `80.2 %` · brisée au moins une fois `19.8 %` · réapparue après rupture `2.2 %`.
- **Réorientation en mode continuation** : `0.73` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.25` / partie (`0` extraite : `8.0 %` · `1` extraite : `45.2 %` · `2` extraites : `46.8 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.61` / partie.
- **Privilège des Oiseaux face au Patron** (`6178` tirages vus) : gardé `9.9 %` vs remis au sac `90.0 %`.
- **Tuiles actives démontées (Jeu édité)** : `2.04` / partie (dont Acte 1 : `1.80`) — *La Piste des Gardiens* `0.76` · *La fumée du cigare (Rêves)* `0.93` · *Nids* `0.35` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.09` / total `2.54` (survie `72.7 %`) vs `4J sans I` : Acte 1 = `1.70` / total `1.89` (survie `80.6 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 252 | 80.1 % | 80.2 % | 79.8 % | 0.0 % (`0.0` / `0.0`) | 20.2 % (`0.0` / `20.2`) |
| `o_1` | 60 | 2160 | 78.0 % | 78.2 % | 74.2 % | 4.1 % (`0.0` / `4.1`) | 21.7 % (`0.0` / `21.7`) |
| `o_2` | 130 | 4680 | 80.0 % | 80.5 % | 66.0 % | 11.3 % (`0.0` / `11.3`) | 22.7 % (`0.0` / `22.7`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.60` / partie (`0.62` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.932` / partie (dont au **rang 1** : `0.060` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`5760` parties)** : Déploiement Nids = `18.3 %` *La fumée du cigare* (`BUG`) / `81.7 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.82` *fumée* / `13.05` *forêt* · Parades avec Insectes = `0.97` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `29.2 %` (`3334` *Campement* vs `8084` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 540 | 80.6 % | 80.9 % | 67.2 % | 16.1 % | 16.7 % | — | — |
| `4J + Insectes sans Humains` | 12 | 432 | 75.5 % | 75.9 % | 81.0 % | 2.3 % | 16.7 % | 18.6 % | 1.60 |
| `4J + Humains + Insectes` | 18 | 648 | 70.9 % | 71.2 % | 82.2 % | 2.2 % | 15.6 % | 17.7 % | 1.49 |
| `4J + Insectes (total)` | 30 | 1080 | 72.7 % | 73.1 % | 81.8 % | 2.2 % | 16.0 % | 18.1 % | 1.53 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 7092 | 79.4 % | 66.2 % | 69.0 % | 8.7 % | 22.3 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 720 | 82.5 % | 66.6 % | 65.4 % | 4.9 % | 29.7 % | 0.0 % |
| 4J | 1620 | 75.4 % | 59.7 % | 76.9 % | 6.8 % | 16.2 % | 0.0 % |
| 5J | 2592 | 79.1 % | 67.1 % | 69.3 % | 9.3 % | 21.4 % | 0.0 % |
| 6J | 2160 | 81.8 % | 73.0 % | 64.0 % | 10.7 % | 25.4 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMOI` | `N4-HMOI` | 36 | 64.3 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 36 | 65.7 % | 8.3 % | 11.1 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 36 | 66.5 % | 2.8 % | 11.1 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 36 | 67.4 % | 0.0 % | 5.6 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 36 | 68.8 % | 2.8 % | 11.1 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 36 | 69.1 % | 0.0 % | 11.1 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 36 | 69.3 % | 8.3 % | 22.2 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 36 | 69.3 % | 2.8 % | 22.2 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 36 | 93.3 % | 0.0 % | 52.8 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 36 | 90.1 % | 16.7 % | 36.1 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 36 | 88.1 % | 0.0 % | 5.6 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 36 | 88.1 % | 8.3 % | 63.9 % | 0.0 % |
| `N5-HREMO` | `N5-HEMRO` | 36 | 87.8 % | 27.8 % | 27.8 % | 0.0 % |
| `N3-ROI` | `N3-ROI` | 36 | 86.2 % | 0.0 % | 58.3 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 36 | 85.9 % | 5.6 % | 36.1 % | 0.0 % |
| `N6-HMERIO` | `N6-HEMROI` | 36 | 85.9 % | 38.9 % | 27.8 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 46080 | `TAMBOUR` | 73.0 % | 0.84 | OK |
| `choix_case_gardien_3_1` | 6975 | `CASE_3` | 51.5 % | 1.00 | OK |
| `deploiement_nid_4_2` | 41441 | `FORET` | 55.5 % | 0.99 | OK |
| `liberation_depot_3_1` | 1201 | `P3` | 32.0 % | 0.88 | OK |
| `mammifere_duel_2` | 26927 | `PASSER` | 59.9 % | 0.97 | OK |
| `oiseau_choix_jeton_1_1` | 15427 | `GARDE_SABOTAGE_ECAILLE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 6451 | `REMET_PATRON_AU_SAC` | 89.8 % | 0.48 | OK |
| `oiseau_de_1_3` | 20777 | `D1_PREMIER` | 50.1 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 20777 | `MAX_DE` | 56.0 % | 0.99 | OK |
| `oiseau_vigie_2` | 105274 | `PASSER` | 57.8 % | 0.88 | OK |
| `piege_accalmie_5_2` | 408 | `P4` | 66.2 % | 0.66 | OK |
| `sabotage_cible_3_2` | 37008 | `REFROIDIR_ROUGE` | 57.2 % | 0.98 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 10626 | `PASSER` | 48.3 % | 0.94 | OK |
| `effet:G11_PICK_DEF` | 5431 | `CIBLE_PARCELLE_OU_MACHINE` | 97.2 % | 0.19 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 79 | `REVE` | 50.6 % | 1.00 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 4149 | `PASSER` | 31.8 % | 0.92 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 4197 | `DEPOT` | 79.4 % | 0.73 | OK |
| `effet:G15_PICK_SRC` | 9405 | `PARCEL` | 51.5 % | 0.81 | OK |
| `effet:G1_CROC_RAY` | 983 | `CROC` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 1825 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 5549 | `REDRESSER` | 69.9 % | 0.67 | OK |
| `effet:G4_REDRESSER` | 3111 | `VAL_2` | 61.7 % | 0.69 | OK |
| `effet:G6_COOL_OR_BACK` | 3474 | `REFROIDIR` | 83.8 % | 0.64 | OK |
| `effet:G7_DUEL_MOVE` | 4619 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 6956 | `TUPLE_5` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 3196 | `VAL_1` | 41.5 % | 0.96 | OK |
| `effet:M1_FLIP_DUEL` | 2088 | `RETOURNER_TERRITOIRE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 12168 | `CIBLE_PARCELLE_OU_MACHINE` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 14253 | `TUPLE_4` | 68.6 % | 0.90 | OK |
| `effet:R10_JUMP_BUG_RANK` | 139 | `VAL_0` | 37.4 % | 0.85 | OK |
| `effet:R2_SLIDE_REVE` | 2542 | `VAL_1` | 49.7 % | 0.87 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 244 | `POUSSEE` | 86.9 % | 0.56 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 418 | `VAL_0` | 36.1 % | 0.88 | OK |
| `effet:R5_JUMP_RANK` | 7115 | `VAL_1` | 23.7 % | 0.96 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 1094 | `TUPLE_2` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R7_SLIDE_OR_ALTER` | 5473 | `ALTERER` | 94.4 % | 0.31 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 7985 | `ALTERER` | 100.0 % | 0.00 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 3680 | `VAL_1` | 41.6 % | 0.95 | OK |
| `effet:R9_PRE_SLIDE` | 2044 | `VAL_0` | 37.2 % | 0.74 | OK |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.41 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 66.17 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 29.00 pts (FAIL) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 0.65 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 73.79 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 27.04 pts [26.83; 33.19] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 75.34 % / 5.65 % |
| Focus `M—H—I` (survie / Sommeil) | 73.91 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 22.29 % / 0.59 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 30.56 % / 0.00 % / 84.43 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.74 % (10.73% + 7.02%) |
| Taux de Ratissage (parties / tour moyen) | 21.60 % (T3.42) |
| Manipulations physiques (repère `< 537`) | 668.50 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.67 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 11 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 29.72% / 1.53% / 82.48% |
| `4J` | 16.23% / 0.12% / 75.36% |
| `5J` | 21.45% / 0.50% / 79.09% |
| `6J` | 25.37% / 0.74% / 81.83% |
| `A=0` | 0.00% / 0.00% / 76.01% |
| `A=1` | 21.76% / 0.31% / 75.94% |
| `A=2` | 21.64% / 0.62% / 77.85% |
| `A=3` | 23.03% / 0.63% / 81.10% |

## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)

- **Cercles couverts** : `197` | **Quintuplés appariés (`CRN`)** : `7092` (`35460` parties dédiées)
- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `CONFORME`
- **Contrôles d'intégrité scientifique** : Alignement `C2` vs référence `v7.4` (`79.35 %`) = `79.41 %` (+0.06 pts, `OK`) · Plafond `B >= C2` sur toutes les strates `3J–6J` = `OK` · Équilibrage `197` cercles sans donnée manquante = `OK`

### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)

| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` (IC 95 %) | Effondrement | `< 50 %` arbres | Fin Tour 8 | Fin Éveil | Fin Sommeil |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `A` | 68.10 % | [67.45, 68.76] % | `INTER_CIRCLE_CR1` | 53.25 % ([52.23, 54.30] %) | 0.00 % | 4.26 % | 93.7 % | 6.3 % | 0.0 % |
| `C1-Silo` | 68.59 % | [67.50, 69.67] % | `INTER_CIRCLE_CR1` | 51.02 % ([49.76, 52.44] %) | 0.00 % | 6.68 % | 93.0 % | 0.3 % | 6.8 % |
| `C1-Public` | 78.86 % | [78.20, 79.53] % | `INTER_CIRCLE_CR1` | 65.65 % ([64.46, 66.89] %) | 0.00 % | 0.64 % | 67.5 % | 25.2 % | 7.4 % |
| `C2` | 79.41 % | [78.75, 80.07] % | `INTER_CIRCLE_CR1` | 66.17 % ([64.95, 67.34] %) | 0.00 % | 0.55 % | 69.0 % | 22.3 % | 8.7 % |
| `B` | 82.34 % | [81.71, 82.98] % | `INTER_CIRCLE_CR1` | 70.00 % ([68.90, 71.24] %) | 0.00 % | 0.20 % | 70.2 % | 24.4 % | 5.4 % |

### B. Écarts appariés clés, Queue basse (`CVaR 20 %`) & Taux de résolution silencieuse

| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` (IC 95 %) |
|---|---:|---:|---:|---:|
| Poids total de l'information cachée sous paravent (B - A) | **+14.24 pts** | [+13.70, +14.78] pts | [+14.04, +14.44] pts | +16.74 pts ([+15.75, +17.84] pts) |
| Part résolue par simple autosuffisance individuelle (C1-Public - A) | **+10.76 pts** | [+10.22, +11.30] pts | [+10.57, +10.95] pts | +12.40 pts ([+11.49, +13.27] pts) |
| Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo) | **+10.28 pts** | [+9.73, +10.83] pts | [+10.10, +10.45] pts | +14.64 pts ([+13.94, +15.25] pts) |
| Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public) | **+0.55 pts** | [+0.39, +0.71] pts | [+0.41, +0.69] pts | +0.52 pts ([+0.10, +0.91] pts) |
| Gain global de coordination autour de la table (C2 - C1-Silo) | **+10.83 pts** | [+10.27, +11.39] pts | [+10.65, +11.00] pts | +15.16 pts ([+14.29, +15.77] pts) |
| Friction résiduelle incompressible liée au silence (B - C2) | **+2.93 pts** | [+2.72, +3.14] pts | [+2.77, +3.09] pts | +3.83 pts ([+3.38, +4.33] pts) |

- **(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler** : **`15.8 %`** (`IC 95 % [11.3 %, 20.5 %]`) (`statut = ESTIMABLE`).
- **(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet** : **`79.4 %`** (`IC 95 % [78.1 %, 81.0 %]`) (`statut = ESTIMABLE`).

### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)

| Taille | Cercles | Quintuplés | `A` | `C1-Silo` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` (IC 95 % Inter) | `C2 - C1-Silo` | `B - C2` | `Δ CVaR 20 %` (`C2 - C1-Pub`) | Résol. silencieuse pure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `3J` | 20 | 720 | 72.61 % | 74.14 % | 80.93 % | 82.48 % | 85.34 % | **+1.55 pts** ([+0.86, +2.23] pts) | +8.34 pts | +2.86 pts | +1.87 pts | 35.1 % |
| `4J` | 45 | 1620 | 64.17 % | 64.30 % | 74.81 % | 75.36 % | 78.51 % | **+0.55 pts** ([+0.11, +0.99] pts) | +11.06 pts | +3.15 pts | +0.56 pts | 15.0 % |
| `5J` | 72 | 2592 | 67.57 % | 67.74 % | 78.76 % | 79.09 % | 82.07 % | **+0.33 pts** ([+0.10, +0.56] pts) | +11.34 pts | +2.99 pts | -0.11 pts | 9.9 % |
| `6J` | 60 | 2160 | 70.18 % | 70.97 % | 81.35 % | 81.82 % | 84.55 % | **+0.48 pts** ([+0.28, +0.67] pts) | +10.86 pts | +2.72 pts | +0.68 pts | 14.9 % |

### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` (`CVaR 20 %`) | Poids `B - A` | Autosuff. `C1-Pub - A` | Coord. pure `C2 - C1-Pub` (IC 95 %) | Coord. totale `C2 - C1-Silo` | Friction `B - C2` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M` | 160 | 79.46 % (66.57 %) | +14.45 pts | +10.97 pts | **+0.54 pts** ([+0.37, +0.71] pts) | +10.81 pts | +2.95 pts | +0.15 pts |
| `R` | 160 | 80.07 % (67.57 %) | +14.53 pts | +11.05 pts | **+0.53 pts** ([+0.37, +0.69] pts) | +10.86 pts | +2.94 pts | +0.13 pts |
| `H` | 160 | 79.16 % (66.20 %) | +14.53 pts | +11.09 pts | **+0.51 pts** ([+0.33, +0.69] pts) | +10.73 pts | +2.94 pts | +0.15 pts |
| `E` | 160 | 80.14 % (67.80 %) | +14.67 pts | +11.31 pts | **+0.45 pts** ([+0.29, +0.61] pts) | +10.54 pts | +2.91 pts | -0.36 pts |
| `I` | 160 | 78.66 % (65.59 %) | +13.41 pts | +9.95 pts | **+0.51 pts** ([+0.33, +0.69] pts) | +12.11 pts | +2.96 pts | +0.12 pts |
| `O` | 160 | 80.26 % (67.96 %) | +14.25 pts | +11.00 pts | **+0.49 pts** ([+0.34, +0.65] pts) | +10.48 pts | +2.76 pts | -0.21 pts |

### E. Classement des cercles : Interdépendance vs Autosuffisance (IC 95 % intra-cercle)

#### 1. Cercles à plus forte valeur ajoutée de coordination muette (`C2 - C1-Public`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle | Urgence asym. `/tour` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-HMI` | 3 | 66.75 % | 68.94 % | 73.91 % | 77.19 % | **+4.97 pts** | [+1.55, +8.38] pts | 61.5 % |
| `#2` | `N3-HRI` | 3 | 74.83 % | 75.25 % | 79.12 % | 80.22 % | **+3.87 pts** | [+1.22, +6.52] pts | 49.6 % |
| `#3` | `N3-HER` | 3 | 71.04 % | 80.22 % | 84.01 % | 85.44 % | **+3.79 pts** | [+1.38, +6.20] pts | 39.6 % |
| `#4` | `N4-HMRI` | 4 | 60.92 % | 67.17 % | 70.96 % | 72.41 % | **+3.79 pts** | [+1.72, +5.85] pts | 73.0 % |
| `#5` | `N4-HEIM` | 4 | 59.47 % | 66.35 % | 69.07 % | 70.52 % | **+2.71 pts** | [+0.53, +4.90] pts | 56.0 % |

#### 2. Cercles les plus interdépendants au total (`B - C1-Public` : besoin global d'entraide inter-paravents)

| Rang | Assise | `N` | `C1-Public` | `C2` | `B` | `B - C1-Public` | `C2 - C1-Public` | `B - C2` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-HMI` | 3 | 68.94 % | 73.91 % | 77.19 % | **+8.25 pts** | +4.97 pts | +3.28 pts |
| `#2` | `N5-HMROI` | 5 | 75.25 % | 75.46 % | 83.38 % | **+8.13 pts** | +0.20 pts | +7.93 pts |
| `#3` | `N3-HMR` | 3 | 77.69 % | 80.30 % | 85.35 % | **+7.66 pts** | +2.61 pts | +5.05 pts |
| `#4` | `N3-HEI` | 3 | 74.16 % | 76.01 % | 81.73 % | **+7.58 pts** | +1.85 pts | +5.72 pts |
| `#5` | `N5-HMORI` | 5 | 76.21 % | 77.83 % | 83.53 % | **+7.32 pts** | +1.62 pts | +5.71 pts |

#### 3. Cercles les plus autosuffisants (`C1-Public - A` absorbe déjà l'essentiel de `B - A`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | `C1-Public - A` | Part autosuffisante |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N5-ERMIO` | 5 | 70.66 % | 82.88 % | 82.68 % | 82.93 % | +12.27 pts | **+12.22 pts** | 99.6 % |
| `#2` | `N5-HREMO` | 5 | 76.16 % | 88.28 % | 87.78 % | 88.38 % | +12.22 pts | **+12.12 pts** | 99.2 % |
| `#3` | `N5-ERIMO` | 5 | 71.36 % | 81.36 % | 82.58 % | 81.47 % | +10.10 pts | **+10.00 pts** | 99.0 % |
| `#4` | `N4-HREO` | 4 | 68.50 % | 83.90 % | 84.22 % | 84.22 % | +15.72 pts | **+15.40 pts** | 98.0 % |
| `#5` | `N4-ERMO` | 4 | 56.25 % | 82.26 % | 83.52 % | 83.46 % | +27.21 pts | **+26.01 pts** | 95.6 % |

#### 4. Cercles à plus faible emprise pré-révélation des paravents (`B - A` minimal)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | IC 95 % intra (`B - A`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-MOI` | 3 | 80.64 % | 81.82 % | 84.26 % | 84.34 % | **+3.70 pts** | [+0.69, +6.72] pts |
| `#2` | `N4-HOMI` | 4 | 64.46 % | 67.68 % | 69.32 % | 68.50 % | **+4.04 pts** | [+0.01, +8.08] pts |
| `#3` | `N3-MRI` | 3 | 76.77 % | 78.11 % | 79.21 % | 81.82 % | **+5.05 pts** | [+2.03, +8.08] pts |
| `#4` | `N3-HRI` | 3 | 74.83 % | 75.25 % | 79.12 % | 80.22 % | **+5.39 pts** | [+2.48, +8.29] pts |
| `#5` | `N3-EOI` | 3 | 80.22 % | 83.08 % | 84.34 % | 86.28 % | **+6.06 pts** | [+3.26, +8.86] pts |

### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)

| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 66.0 % | **19.8 %** | 13.5 % | 35.0 % | 15.0 % | 3.28 | 3.17 | +0.55 |
| `C1-Silo` | 61.3 % | **19.2 %** | 3.3 % | 34.3 % | 0.0 % | 2.98 | 2.36 | +0.00 |
| `C1-Public` | 54.3 % | **21.2 %** | 6.3 % | 36.0 % | 11.5 % | 2.37 | 2.08 | -0.04 |
| `C2` | 54.7 % | **22.5 %** | 7.0 % | 37.1 % | 12.4 % | 2.26 | 2.04 | -0.08 |
| `B` | 57.5 % | **55.6 %** | 47.7 % | 62.5 % | 7.9 % | 2.07 | 1.49 | +0.10 |

### G. Rejeu comparatif des parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)

- **Fichier JSONL `human_trace_1.0`** : `docs/traces/traces_etude_coordination_paravent_v7_4.jsonl` (`1242` décisions exportées)
- **Dossier complet pas à pas (Tour 1 à Clôture)** : `docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v7_4.md`

#### Cas 1 — Réussite emblématique de la coordination muette — `etude_coordination_paravent_v7_4__twin01_N6-HOMREI_r2083` (`N6-HOMREI`, `rep=2083`)
- **Survie finale sur ce même tirage** : `A` = 57.58 % (`38 arbres`) · `C1-Public` = 69.70 % (`46 arbres`) · `C2` = 86.36 % (`57 arbres`) · `B` = 89.39 % (`59 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(H): Bulldozer(E:r5.p2) dés=(4,5)->rang 4 ; J2(O): Bulldozer(M:r3.p2) dés=(2,5)->rang 5 ; J3(M): Abatteuse(R:r4.p3) dés=(1,1)->rang 1 ; J4(R): Abatteuse(E:r5.p3) dés=(5,1)->rang 1 ; J5(E): Bulldozer(O:r2.p2) dés=(1,6)->rang 1 ; J6(I): Bulldozer(H:r1.p2) dés=(5,2)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(R5#0), J2(O): Lisière(R5#0), J3(M): Lisière(G1#4), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R10#8) | J1(H): Lisière(R6#11), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | J1(H): Lisière(R6#11), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | 9 | 0 |
| `C1-Public` | J1(H): Lisière(R5#0), J2(O): Lisière(R5#0), J3(M): Lisière(G1#4), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R10#8) | J1(H): Lisière(R6#11), J2(O): Forêt(M:r3.p1), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | J1(H): Lisière(R6#11), J2(O): Forêt(M:r3.p1), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | 8 | 0 |
| `C2` | J1(H): Lisière(R6#11), J2(O): Lisière(R5#0), J3(M): Lisière(G1#4), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R6#11) | J1(H): Lisière(R10#8), J2(O): Forêt(M:r3.p1), J3(M): Lisière(G10#6), J4(R): Lisière(R10#8), J5(E): Lisière(R5#0), J6(I): Lisière(G1#4) | J1(H): Lisière(R10#8), J2(O): Lisière(G2#5), J3(M): Lisière(G2#5), J4(R): Lisière(R10#8), J5(E): Lisière(R5#0), J6(I): Lisière(G1#4) | 9 | 0 |
| `B` | J1(H): Lisière(R5#0), J2(O): Lisière(R5#0), J3(M): Forêt(M:r3.p1), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R10#8) | J1(H): Forêt(H:r1.p1), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(R10#8), J5(E): Lisière(G10#6), J6(I): Lisière(R6#11) | J1(H): Forêt(H:r1.p1), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(R10#8), J5(E): Lisière(G10#6), J6(I): Lisière(R6#11) | 7 | 0 |

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v7_4__twin02_N4-EMIR_r1229` (`N4-EMIR`, `rep=1229`)
- **Survie finale sur ce même tirage** : `A` = 31.82 % (`14 arbres`) · `C1-Public` = 31.82 % (`14 arbres`) · `C2` = 45.45 % (`20 arbres`) · `B` = 68.18 % (`30 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(E): Bulldozer(I:r3.p2) dés=(4,1)->rang 1 ; J2(M): Abatteuse(M:r2.p3) dés=(1,3)->rang 1 ; J3(I): Abatteuse(I:r3.p3) dés=(3,5)->rang 3 ; J4(R): Abatteuse(R:r4.p3) dés=(2,1)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | 6 | 2 |
| `C1-Public` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | 6 | 2 |
| `C2` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(R7#0), J2(M): Lisière(G10#6), J3(I): Lisière(G10#6), J4(R): Lisière(M2#4) | J1(E): Lisière(R7#0), J2(M): Lisière(G10#6), J3(I): Lisière(G10#6), J4(R): Lisière(M2#4) | 6 | 2 |
| `B` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(M2#4) | J1(E): Forêt(M:r2.p3), J2(M): Forêt(M:r2.p3), J3(I): Lisière(R7#0), J4(R): Lisière(R8#7) | J1(E): Forêt(M:r2.p3), J2(M): Forêt(M:r2.p3), J3(I): Lisière(R7#0), J4(R): Lisière(R8#7) | 4 | 1 |

#### Cas 3 — Autosuffisance individuelle — `etude_coordination_paravent_v7_4__twin03_N3-ERO_r476` (`N3-ERO`, `rep=476`)
- **Survie finale sur ce même tirage** : `A` = 42.42 % (`14 arbres`) · `C1-Public` = 90.91 % (`30 arbres`) · `C2` = 90.91 % (`30 arbres`) · `B` = 90.91 % (`30 arbres`)
- **Tour charnière `T5` — Paravents communs à l'entrée de `2.1`** : J1(E): Sabotage (5,6) ; J2(R): Écaille Sabotage (6,6) ; J3(O): Sabotage (1,3)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(E): Dépôt, J2(R): Dépôt, J3(O): Lisière(G5#2) | J1(E): Forêt(E:r1.p2), J2(R): Lisière(G5#2), J3(O): Forêt(E:r1.p2) | J1(E): Forêt(E:r1.p2), J2(R): Lisière(G5#2), J3(O): Forêt(E:r1.p2) | 3 | 0 |
| `C1-Public` | J1(E): Lisière(R9#5), J2(R): Rêve(case 5), J3(O): Lisière(R9#5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | 0 | 0 |
| `C2` | J1(E): Lisière(R9#5), J2(R): Rêve(case 5), J3(O): Lisière(R9#5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | 0 | 0 |
| `B` | J1(E): Rêve(case 6), J2(R): Rêve(case 2), J3(O): Forêt(O:r3.p5) | J1(E): Forêt(E:r1.p1), J2(R): Forêt(O:r3.p5), J3(O): Forêt(E:r1.p1) | J1(E): Forêt(E:r1.p1), J2(R): Forêt(O:r3.p5), J3(O): Forêt(E:r1.p1) | 0 | 0 |

#### Cas 4 — Faible emprise des paravents — `etude_coordination_paravent_v7_4__twin04_N5-HEMIO_r909` (`N5-HEMIO`, `rep=909`)
- **Survie finale sur ce même tirage** : `A` = 74.55 % (`41 arbres`) · `C1-Public` = 74.55 % (`41 arbres`) · `C2` = 74.55 % (`41 arbres`) · `B` = 74.55 % (`41 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(H): Abatteuse(E:r2.p3) dés=(5,2)->rang 2 ; J2(E): Bulldozer(M:r3.p2) dés=(1,3)->rang 1 ; J3(M): Le Patron (1,4) ; J4(I): Bulldozer(O:r5.p2) dés=(3,6)->rang 3 ; J5(O): Abatteuse(H:r1.p3) dés=(2,3)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | 8 | 1 |
| `C1-Public` | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | 8 | 1 |
| `C2` | J1(H): Lisière(R2#1), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(R1#0), J2(E): Lisière(R5#9), J3(M): Lisière(G13#4), J4(I): Lisière(R2#1), J5(O): Lisière(R1#0) | J1(H): Lisière(R1#0), J2(E): Lisière(R5#9), J3(M): Lisière(G13#4), J4(I): Lisière(R2#1), J5(O): Lisière(R1#0) | 8 | 1 |
| `B` | J1(H): Lisière(R2#1), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(G13#4), J2(E): Lisière(R1#0), J3(M): Lisière(R2#1), J4(I): Lisière(R1#0), J5(O): Lisière(R5#9) | J1(H): Lisière(G13#4), J2(E): Lisière(R1#0), J3(M): Lisière(R2#1), J4(I): Lisière(R1#0), J5(O): Lisière(R5#9) | 8 | 1 |
