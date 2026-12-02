# Rapport d'analyse — `campagne_v7_3_double_horizon`

- **Campagne** : `campagne_v7_3_double_horizon` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-02T16:13:55Z` | **Mode** : `4` | **Parties simulées** : `49 644`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v7_3_double_horizon.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v7_3_double_horizon.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (9.4 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (28.1 pts : N4-HRMI=63.3% vs N3-ERO=91.4%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.10 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.1 % (n=92266).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 91.5 % (n=49177).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 93.1 % (n=37251).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G13_DEPOT_OR_PARCEL`) : Faux dilemme d'effet `G13_DEPOT_OR_PARCEL` : PARCEL choisi 98.8 % (n=37714).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 97.5 % (n=9195).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 99.5 % (n=9645).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 98.7 % (n=37729).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 99.1 % (n=50212).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 91.6 % (n=12483).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 96.5 % (n=75416).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M4_RELEVER_DEF`) : Faux dilemme d'effet `M4_RELEVER_DEF` : TUPLE_4 choisi 99.3 % (n=39552).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 93.1 % (n=5736).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 96.5 % (n=37273).
- **🟠 VIGILANCE** (`V73_VICTOIRES_ACTE1`) : Victoires anticipées dès l'Acte 1 (Tours 1–4) : 5.8 % sur le périmètre focal (B2).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 67.1 % |
| Queue basse CVaR20 | 42.3 % |
| Fin Tour 8 | 69.1 % |
| Fin Sommeil (Rêves rang 1) | 24.9 % |
| Fin Éveil (Gardiens A+1) | 6.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.39 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 67.1 % | 68.2 % | +1.14 pts (`IC95 [+1.03, +1.25] pts`) |
| Queue basse CVaR20 | 42.3 % | 42.3 % | +0.01 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.39 tours | 8.00 tours | +0.61 tours |
| Gestes physiques / partie | 619.3 | 673.6 | +54.3 |

- **Sous-ensemble à fin anticipée poursuivie** : `15334` parties (`30.9 %` du total) — survie à la clôture `76.6 %` → survie au Tour 8 `80.3 %` (usure post-victoire `+3.68 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.20 → 6.95 (T8 `6.21`) | 2.09 → 4.89 (T8 `6.05`) | 1.30 (2.4 %) / 1.49 | 11.8 % | 2.16 / 3.18 | 0.36 / 0.60 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.07 · T5: 0.17 · T6: 0.30 · T7: 0.54 · T8: 0.39
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.02 · T5: 0.05 · T6: 0.07 · T7: 0.15 · T8: 0.17
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.17` · Rêves `0.18` · Nids `0.13`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 197 | +4.26 pts | +4.08 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`47.6 %`, Acte 1 `5.8 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 1.5 % · T4: 4.2 % · T5: 11.3 % · T6: 16.1 % · T7: 14.4 %
- **Éveil de la Forêt (`12.5 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.4 % · T6: 2.8 % · T7: 9.2 %
- **Fin normale Tour 8** : `39.9 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `1080` parties)** : Éveil Acte 1 (`T1–T4`) = `0.09 %` · Éveil total = `20.8 %` · Survie moyenne = `72.6 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 420 | 78.1 % | 79.3 % | 0.0 % | 20.7 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 3600 | 75.8 % | 59.8 % | 21.0 % | 19.2 % | 0.31 % |
| `2` Peuple(s) onirique(s) | 7800 | 76.1 % | 28.6 % | 62.5 % | 8.9 % | 8.60 % |
| Animaux sauvages `a=0` | 60 | 76.3 % | 98.3 % | 1.7 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 1080 | 72.6 % | 44.6 % | 34.5 % | 20.8 % | 0.74 % |
| Animaux sauvages `a=2` | 4320 | 74.5 % | 43.5 % | 43.5 % | 13.0 % | 3.17 % |
| Animaux sauvages `a=3` | 6360 | 77.8 % | 36.1 % | 53.1 % | 10.8 % | 8.44 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 7106 | `-2.19` | `-2.0` | 1.98 | 2.00 | 3.7 % | 16.7 % | 79.6 % |
| Sommeil du Patron | 5630 | `-2.36` | `-2.0` | 2.02 | 3.00 | 3.0 % | 15.0 % | 81.9 % |
| Éveil de la Forêt | 1476 | `-1.57` | `-2.0` | 1.66 | 3.00 | 6.4 % | 23.1 % | 70.5 % |
| Déclenchée au `T2` | 1 | `-1.00` | `-1.0` | 0.00 | 0.00 | 0.0 % | 0.0 % | 100.0 % |
| Déclenchée au `T3` | 179 | `-2.91` | `-3.0` | 2.50 | 4.00 | 6.2 % | 8.9 % | 84.9 % |
| Déclenchée au `T4` | 502 | `-3.24` | `-3.0` | 2.37 | 3.00 | 4.8 % | 7.6 % | 87.7 % |
| Déclenchée au `T5` | 1393 | `-2.80` | `-2.0` | 2.23 | 3.00 | 3.1 % | 10.0 % | 86.9 % |
| Déclenchée au `T6` | 2239 | `-2.25` | `-2.0` | 1.94 | 2.00 | 3.3 % | 14.9 % | 81.8 % |
| Déclenchée au `T7` | 2792 | `-1.61` | `-2.0` | 1.52 | 3.00 | 4.0 % | 23.7 % | 72.3 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `68.2 %` des cas · intacte jusqu'au T8 `57.1 %` · brisée au moins une fois `42.9 %` · réapparue après rupture `6.5 %`.
- **Réorientation en mode continuation** : `1.69` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.07` / partie (`0` extraite : `8.0 %` · `1` extraite : `44.2 %` · `2` extraites : `47.8 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.55` / partie.
- **Privilège des Oiseaux face au Patron** (`9469` tirages vus) : gardé `9.8 %` vs remis au sac `90.2 %`.
- **Tuiles actives démontées (Jeu édité)** : `2.17` / partie (dont Acte 1 : `1.91`) — *La Piste des Gardiens* `0.82` · *La fumée du cigare (Rêves)* `1.00` · *Nids* `0.34` (alignements de Sommeil brisés : `0.007` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.23` / total `2.75` (survie `70.1 %`) vs `4J sans I` : Acte 1 = `1.66` / total `1.84` (survie `77.5 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 11820 | 51.9 % | 29.1 % | 96.4 % | 3.0 % | 0.6 % | 0.0 % |
| `B1` | 11820 | 60.9 % | 44.1 % | 94.8 % | 5.2 % | 0.0 % | 0.0 % |
| `B2` | 11820 | 76.1 % | 63.0 % | 39.9 % | 47.6 % | 12.5 % | 0.0 % |
| `B2_OPEN` | 11820 | 76.9 % | 63.7 % | 50.8 % | 38.5 % | 10.6 % | 0.0 % |
| `B3` | 2364 | 80.4 % | 68.4 % | 41.7 % | 50.8 % | 7.5 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +4.26 pts (sur 197 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +1.8 pts, sommeil: +3.1 pts, eveil: -5.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-ERMI` : B3=76.5 % vs B2=62.9 % (`+13.6 pts`)
  - `N3-HMR` : B3=85.6 % vs B2=73.5 % (`+12.1 pts`)
  - `N4-EMIR` : B3=78.2 % vs B2=67.2 % (`+11.0 pts`)
  - `N3-MOI` : B3=91.2 % vs B2=80.3 % (`+10.9 pts`)
  - `N4-HMIO` : B3=69.7 % vs B2=59.7 % (`+10.0 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 5040 | 72.1 % | 44.7 % | 75.9 % | 9.5 % | 14.7 % | 0.0 % |
| 4J | 11340 | 62.7 % | 36.0 % | 77.7 % | 15.8 % | 6.5 % | 0.0 % |
| 5J | 18144 | 66.4 % | 41.9 % | 69.2 % | 25.8 % | 5.0 % | 0.0 % |
| 6J | 15120 | 69.5 % | 48.5 % | 60.3 % | 35.7 % | 4.0 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HRMI` | `N4-HMRI` | 60 | 63.3 % | 26.7 % | 0.0 % | 0.0 % |
| `N4-HMOI` | `N4-HMOI` | 60 | 63.6 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 60 | 63.9 % | 71.7 % | 3.3 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 60 | 63.9 % | 0.0 % | 16.7 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 60 | 64.5 % | 51.7 % | 1.7 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 60 | 65.3 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 60 | 65.3 % | 31.7 % | 5.0 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 60 | 66.1 % | 18.3 % | 20.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 60 | 91.4 % | 6.7 % | 33.3 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 60 | 87.4 % | 53.3 % | 15.0 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 60 | 87.2 % | 5.0 % | 51.7 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 60 | 85.0 % | 0.0 % | 16.7 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 60 | 84.9 % | 41.7 % | 11.7 % | 0.0 % |
| `N4-EMRO` | `N4-EMRO` | 60 | 84.7 % | 0.0 % | 38.3 % | 0.0 % |
| `N4-EMOR` | `N4-EMRO` | 60 | 84.7 % | 10.0 % | 38.3 % | 0.0 % |
| `N5-HMERO` | `N5-HEMRO` | 60 | 84.2 % | 28.3 % | 20.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 322560 | `TAMBOUR` | 80.5 % | 0.71 | OK |
| `choix_case_gardien_3_1` | 40509 | `CASE_3` | 46.1 % | 0.64 | OK |
| `deploiement_nid_4_2` | 500669 | `BUG` | 73.4 % | 0.84 | OK |
| `liberation_depot_3_1` | 5918 | `P2` | 28.1 % | 0.97 | OK |
| `mammifere_duel_2` | 306015 | `PASSER` | 58.5 % | 0.98 | OK |
| `oiseau_choix_jeton_1_1` | 92266 | `GARDE_SABOTAGE_ECAILLE` | 99.1 % | 0.08 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 49177 | `REMET_PATRON_AU_SAC` | 91.5 % | 0.42 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 167196 | `D1_PREMIER` | 51.6 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 167196 | `MAX_DE` | 58.8 % | 0.98 | OK |
| `oiseau_vigie_2` | 666087 | `PASSER` | 53.6 % | 0.89 | OK |
| `piege_accalmie_5_2` | 1758 | `P5` | 63.5 % | 0.69 | OK |
| `sabotage_cible_3_2` | 199877 | `REFROIDIR_ROUGE` | 67.2 % | 0.91 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 192765 | `PASSER` | 40.8 % | 0.99 | OK |
| `effet:G11_PICK_DEF` | 37251 | `CIBLE_PARCELLE_OU_MACHINE` | 93.1 % | 0.36 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 1723 | `REVE` | 54.8 % | 0.99 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 28298 | `PASSER` | 28.1 % | 0.94 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 37714 | `PARCEL` | 98.8 % | 0.09 | ⚠️ FAUX DILEMME |
| `effet:G15_PICK_SRC` | 77854 | `PARCEL` | 64.1 % | 0.59 | OK |
| `effet:G1_CROC_RAY` | 9195 | `CROC` | 97.5 % | 0.17 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 9645 | `TUPLE_5` | 99.5 % | 0.05 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 43742 | `REDRESSER` | 53.0 % | 0.90 | OK |
| `effet:G4_REDRESSER` | 19911 | `VAL_2` | 48.8 % | 0.81 | OK |
| `effet:G6_COOL_OR_BACK` | 29031 | `REFROIDIR` | 73.1 % | 0.84 | OK |
| `effet:G7_DUEL_MOVE` | 37729 | `CIBLE_PARCELLE_OU_MACHINE` | 98.7 % | 0.10 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 50212 | `TUPLE_5` | 99.1 % | 0.07 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 15761 | `VAL_1` | 38.9 % | 0.85 | OK |
| `effet:M1_FLIP_DUEL` | 12483 | `RETOURNER_TERRITOIRE` | 91.6 % | 0.42 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 75416 | `CIBLE_PARCELLE_OU_MACHINE` | 96.5 % | 0.22 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 39552 | `TUPLE_4` | 99.3 % | 0.06 | ⚠️ FAUX DILEMME |
| `effet:R10_JUMP_BUG_RANK` | 2047 | `VAL_1` | 31.9 % | 0.87 | OK |
| `effet:R2_SLIDE_REVE` | 11561 | `VAL_1` | 44.8 % | 0.79 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 1651 | `POUSSEE` | 82.9 % | 0.66 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 2246 | `VAL_0` | 32.5 % | 0.89 | OK |
| `effet:R5_JUMP_RANK` | 35914 | `VAL_1` | 22.8 % | 0.95 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 5736 | `TUPLE_2` | 93.1 % | 0.36 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 37273 | `ALTERER` | 96.5 % | 0.22 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 14771 | `VAL_1` | 36.2 % | 0.82 | OK |
| `effet:R9_PRE_SLIDE` | 7549 | `VAL_1` | 36.7 % | 0.75 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v7_3_double_horizon.jsonl` (18 parties, 1289 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N5-HMIOR` | `TOUR_8_ATTEINT` | 8 | 3.6 % | 80 |
| `best_score` | `B2` | `BASE` | `N3-HER` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 49 |
| `early_sommeil` | `B2` | `BASE` | `N6-HEOIMR` | `TOUR_8_ATTEINT` | 8 | 75.8 % | 105 |
| `eveil_success` | `B2` | `BASE` | `N3-ERO` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 49 |
| `tour8_clutch` | `B0` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 64 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-ERMI` | `REVEIL_GARDIENS` | 5 | 81.8 % | 43 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N4-EOMI` | `TOUR_8_ATTEINT` | 8 | 27.3 % | 83 |
| `v65_curupira_rank1` | `B2` | `BASE` | `N5-HREMO` | `TOUR_8_ATTEINT` | 8 | 80.0 % | 92 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N4-ERMO` | `TOUR_8_ATTEINT` | 8 | 75.0 % | 74 |
| `v65_tapir_bourbier` | `B3` | `BASE` | `N5-HEIRM` | `TOUR_8_ATTEINT` | 8 | 76.4 % | 84 |
| `v65_ratissage_rush` | `B2` | `BASE` | `N3-MRO` | `TOUR_8_ATTEINT` | 8 | 51.5 % | 53 |
| `v65_void_strikes_p1` | `B2` | `BASE` | `N3-MOI` | `TOUR_8_ATTEINT` | 8 | 84.9 % | 53 |
| `collapse_worst` | `B0` | `BASE` | `N4-HEIR` | `TOUR_8_ATTEINT` | 8 | 4.5 % | 64 |
| `best_score` | `B3` | `BASE` | `N3-HEO` | `TOUR_8_ATTEINT` | 8 | 97.0 % | 55 |
| `early_sommeil` | `B2_OPEN` | `BASE` | `N6-HEOIMR` | `TOUR_8_ATTEINT` | 8 | 75.8 % | 104 |
| `eveil_success` | `B3` | `BASE` | `N3-HMR` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 50 |
| `tour8_clutch` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 91 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HEIOM` | `TOUR_8_ATTEINT` | 8 | 63.6 % | 96 |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 76.09 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 63.04 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 28.07 pts (FAIL) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 2.24 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | +4.26 pts (FAIL) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 72.44 % |
| Quantile `P20` (20e centile) | 69.70 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 26.88 pts [27.06; 31.83] |
| Gain `B2 - B1` / `B2_OPEN - B2` | +15.24 pts / +0.81 pts |
| 30 assises Humains sans Entités (survie / Sommeil) | 73.22 % / 24.06 % |
| Focus `M—H—I` (survie / Sommeil) | 72.47 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 12.49 % / 11.79 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 16.67 % / 0.00 % / 85.05 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 19.43 % (10.87% + 8.56%) |
| Taux de Ratissage (parties / tour moyen) | 20.78 % (T3.34) |
| Manipulations physiques (repère `< 537`) | 594.04 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.69 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 13 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 28.08% / 6.17% / 79.94% |
| `4J` | 13.15% / 6.41% / 72.55% |
| `5J` | 11.00% / 11.44% / 75.88% |
| `6J` | 8.58% / 18.11% / 77.70% |
| `A=0` | 0.00% / 0.00% / 76.31% |
| `A=1` | 20.83% / 6.39% / 72.64% |
| `A=2` | 13.01% / 10.37% / 74.47% |
| `A=3` | 10.83% / 13.77% / 77.77% |
