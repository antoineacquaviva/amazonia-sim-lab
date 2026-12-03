# Rapport d'analyse — `campagne_v7_4_double_horizon`

- **Campagne** : `campagne_v7_4_double_horizon` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-03T14:37:38Z` | **Mode** : `4` | **Parties simulées** : `20 094`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v7_4_double_horizon.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v7_4_double_horizon.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (9.2 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (29.2 pts : N4-HMOI=64.2% vs N3-ERO=93.4%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.09 > 1.8).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1`) : Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.0 % (n=37394).
- **🟠 VIGILANCE** (`FAUX_DILEMME_OISEAU_CHOIX_PATRON_1_1`) : Faux dilemme v6.4 `oiseau_choix_patron_1_1` : REMET_PATRON_AU_SAC choisi 91.9 % (n=19889).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G11_PICK_DEF`) : Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 93.6 % (n=15006).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G1_CROC_RAY`) : Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 97.2 % (n=3867).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G3_MOVE_DEF`) : Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 99.5 % (n=5710).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_DUEL_MOVE`) : Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 98.5 % (n=13804).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_G7_GUARD_ROUTE`) : Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 98.9 % (n=18432).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M1_FLIP_DUEL`) : Faux dilemme d'effet `M1_FLIP_DUEL` : RETOURNER_TERRITOIRE choisi 92.3 % (n=5046).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_M3_MOVE_NID`) : Faux dilemme d'effet `M3_MOVE_NID` : CIBLE_PARCELLE_OU_MACHINE choisi 96.0 % (n=31159).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R6_DISCARD_ETOUFFE`) : Faux dilemme d'effet `R6_DISCARD_ETOUFFE` : TUPLE_2 choisi 92.8 % (n=2326).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R7_SLIDE_OR_ALTER`) : Faux dilemme d'effet `R7_SLIDE_OR_ALTER` : ALTERER choisi 94.4 % (n=10090).
- **🟠 VIGILANCE** (`FAUX_DILEMME_EFFET_R8_ECAILLE_OR_ALTER`) : Faux dilemme d'effet `R8_ECAILLE_OR_ALTER` : ALTERER choisi 95.9 % (n=15020).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 69.5 % |
| Queue basse CVaR20 | 43.2 % |
| Fin Tour 8 | 85.2 % |
| Fin Sommeil (Rêves rang 1) | 4.5 % |
| Fin Éveil (Gardiens A+1) | 10.3 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.82 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 69.5 % | 69.7 % | +0.18 pts (`IC95 [+0.16, +0.21] pts`) |
| Queue basse CVaR20 | 43.2 % | 43.2 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | -0.00 pts |
| Durée moyenne | 7.82 tours | 8.00 tours | +0.18 tours |
| Gestes physiques / partie | 658.5 | 672.3 | +13.8 |

- **Sous-ensemble à fin anticipée poursuivie** : `2971` parties (`14.8 %` du total) — survie à la clôture `82.2 %` → survie au Tour 8 `83.5 %` (usure post-victoire `+1.23 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.21 → 6.74 (T8 `6.60`) | 2.08 → 5.71 (T8 `6.05`) | 1.34 (2.5 %) / 1.41 | 0.4 % | 3.24 / 3.47 | 0.40 / 0.44 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.02 · T4: 0.12 · T5: 0.29 · T6: 0.42 · T7: 0.76 · T8: 0.39
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.02 · T5: 0.05 · T6: 0.07 · T7: 0.17 · T8: 0.13
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.45` · Rêves `0.37` · Nids `0.18`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 197 | +3.10 pts | +2.97 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`8.8 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.1 % · T6: 2.5 % · T7: 6.2 %
- **Éveil de la Forêt (`22.2 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 3.6 % · T7: 18.4 %
- **Fin normale Tour 8** : `69.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `432` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `22.7 %` · Survie moyenne = `76.2 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 168 | 79.7 % | 81.5 % | 0.0 % | 18.4 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 1440 | 78.1 % | 74.3 % | 2.8 % | 22.9 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 3120 | 79.9 % | 65.8 % | 12.1 % | 22.1 % | 0.00 % |
| Animaux sauvages `a=0` | 24 | 75.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 432 | 76.2 % | 72.0 % | 5.3 % | 22.7 % | 0.00 % |
| Animaux sauvages `a=2` | 1728 | 78.0 % | 69.8 % | 8.6 % | 21.6 % | 0.00 % |
| Animaux sauvages `a=3` | 2544 | 80.8 % | 67.6 % | 9.6 % | 22.8 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 1467 | `-0.76` | `+0.0` | 1.32 | 2.00 | 8.7 % | 42.3 % | 48.9 % |
| Sommeil du Patron | 416 | `-0.68` | `+0.0` | 1.33 | 1.00 | 10.1 % | 43.3 % | 46.6 % |
| Éveil de la Forêt | 1051 | `-0.79` | `+0.0` | 1.31 | 2.00 | 8.2 % | 42.0 % | 49.9 % |
| Déclenchée au `T5` | 19 | `-0.63` | `+0.0` | 2.17 | 1.50 | 21.1 % | 42.1 % | 36.8 % |
| Déclenchée au `T6` | 287 | `-0.92` | `-1.0` | 1.58 | 2.00 | 12.5 % | 28.6 % | 58.9 % |
| Déclenchée au `T7` | 1161 | `-0.72` | `+0.0` | 1.23 | 2.00 | 7.6 % | 45.7 % | 46.7 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `82.8 %` des cas · intacte jusqu'au T8 `80.7 %` · brisée au moins une fois `19.3 %` · réapparue après rupture `2.2 %`.
- **Réorientation en mode continuation** : `0.74` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.27` / partie (`0` extraite : `7.8 %` · `1` extraite : `44.6 %` · `2` extraites : `47.7 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.61` / partie.
- **Privilège des Oiseaux face au Patron** (`4151` tirages vus) : gardé `10.2 %` vs remis au sac `89.8 %`.
- **Tuiles actives démontées (Jeu édité)** : `2.08` / partie (dont Acte 1 : `1.85`) — *La Piste des Gardiens* `0.79` · *La fumée du cigare (Rêves)* `0.97` · *Nids* `0.33` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.12` / total `2.48` (survie `73.0 %`) vs `4J sans I` : Acte 1 = `1.55` / total `1.72` (survie `80.7 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 168 | 79.7 % | 79.8 % | 81.5 % | 0.0 % (`0.0` / `0.0`) | 18.4 % (`0.0` / `18.4`) |
| `o_1` | 60 | 1440 | 78.1 % | 78.4 % | 74.3 % | 2.8 % (`0.0` / `2.8`) | 22.9 % (`0.0` / `22.9`) |
| `o_2` | 130 | 3120 | 79.9 % | 80.4 % | 65.8 % | 12.1 % (`0.0` / `12.1`) | 22.1 % (`0.0` / `22.1`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.62` / partie (`0.64` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.966` / partie (dont au **rang 1** : `0.063` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`3840` parties)** : Déploiement Nids = `18.2 %` *La fumée du cigare* (`BUG`) / `81.8 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.84` *fumée* / `13.07` *forêt* · Parades avec Insectes = `1.01` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `28.8 %` (`2195` *Campement* vs `5417` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 360 | 80.7 % | 81.0 % | 65.0 % | 16.7 % | 18.3 % | — | — |
| `4J + Insectes sans Humains` | 12 | 288 | 75.7 % | 76.1 % | 82.6 % | 1.7 % | 15.6 % | 18.2 % | 1.73 |
| `4J + Humains + Insectes` | 18 | 432 | 71.1 % | 71.4 % | 83.1 % | 2.1 % | 14.8 % | 17.8 % | 1.48 |
| `4J + Insectes (total)` | 30 | 720 | 73.0 % | 73.3 % | 82.9 % | 1.9 % | 15.1 % | 18.0 % | 1.58 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 4728 | 51.2 % | 28.9 % | 99.4 % | 0.0 % | 0.6 % | 0.0 % |
| `B1` | 4728 | 64.3 % | 47.7 % | 99.9 % | 0.1 % | 0.0 % | 0.0 % |
| `B2` | 4728 | 79.3 % | 66.3 % | 69.0 % | 8.8 % | 22.2 % | 0.0 % |
| `B2_OPEN` | 4728 | 79.8 % | 66.4 % | 74.7 % | 7.8 % | 17.5 % | 0.0 % |
| `B3` | 1182 | 82.6 % | 70.7 % | 76.8 % | 9.5 % | 13.7 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +3.10 pts (sur 197 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +7.8 pts, sommeil: +0.7 pts, eveil: -8.5 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-HREI` : B3=78.8 % vs B2=65.1 % (`+13.6 pts`)
  - `N3-ERI` : B3=83.8 % vs B2=72.7 % (`+11.1 pts`)
  - `N4-MRIO` : B3=76.1 % vs B2=65.5 % (`+10.6 pts`)
  - `N4-HOEI` : B3=80.3 % vs B2=70.1 % (`+10.2 pts`)
  - `N5-HEOMR` : B3=81.8 % vs B2=71.8 % (`+10.0 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 2040 | 74.0 % | 45.7 % | 82.0 % | 1.9 % | 16.2 % | 0.0 % |
| 4J | 4590 | 64.7 % | 36.8 % | 88.3 % | 3.6 % | 8.1 % | 0.0 % |
| 5J | 7344 | 68.8 % | 42.9 % | 85.4 % | 4.7 % | 9.9 % | 0.0 % |
| 6J | 6120 | 72.4 % | 49.4 % | 83.8 % | 5.8 % | 10.4 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMOI` | `N4-HMOI` | 24 | 64.2 % | 0.0 % | 16.7 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 24 | 66.9 % | 0.0 % | 20.8 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 24 | 67.0 % | 0.0 % | 4.2 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 24 | 68.8 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 24 | 69.3 % | 0.0 % | 16.7 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 24 | 69.6 % | 0.0 % | 8.3 % | 0.0 % |
| `N4-HMRI` | `N4-HMRI` | 24 | 69.6 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-MRIO` | `N4-MROI` | 24 | 69.6 % | 0.0 % | 12.5 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 24 | 93.4 % | 0.0 % | 45.8 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 24 | 89.9 % | 12.5 % | 45.8 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 24 | 87.6 % | 0.0 % | 58.3 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 24 | 86.2 % | 0.0 % | 20.8 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 24 | 86.2 % | 0.0 % | 20.8 % | 0.0 % |
| `N3-EOI` | `N3-EOI` | 24 | 86.1 % | 8.3 % | 16.7 % | 0.0 % |
| `N5-HMOER` | `N5-HEMRO` | 24 | 85.8 % | 50.0 % | 4.2 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 24 | 85.8 % | 4.2 % | 16.7 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `chaman_2_1` | 130560 | `TAMBOUR` | 81.5 % | 0.69 | OK |
| `choix_case_gardien_3_1` | 15812 | `CASE_3` | 48.5 % | 0.64 | OK |
| `deploiement_nid_4_2` | 115572 | `BUG` | 56.4 % | 0.99 | OK |
| `liberation_depot_3_1` | 2111 | `P2` | 28.9 % | 0.95 | OK |
| `mammifere_duel_2` | 124847 | `PASSER` | 58.6 % | 0.98 | OK |
| `oiseau_choix_jeton_1_1` | 37394 | `GARDE_SABOTAGE_ECAILLE` | 99.0 % | 0.08 | ⚠️ FAUX DILEMME |
| `oiseau_choix_patron_1_1` | 19889 | `REMET_PATRON_AU_SAC` | 91.9 % | 0.40 | ⚠️ FAUX DILEMME |
| `oiseau_de_1_3` | 67699 | `D1_PREMIER` | 51.6 % | 1.00 | OK |
| `oiseau_de_min_vs_max` | 67699 | `MAX_DE` | 58.4 % | 0.98 | OK |
| `oiseau_vigie_2` | 269531 | `PASSER` | 53.4 % | 0.88 | OK |
| `piege_accalmie_5_2` | 997 | `P4` | 57.6 % | 0.74 | OK |
| `sabotage_cible_3_2` | 81579 | `REFROIDIR_ROUGE` | 67.1 % | 0.91 | OK |
| `effet:BUG_DEVIATION_SYNAPTIQUE_3_2` | 47292 | `PASSER` | 48.0 % | 0.96 | OK |
| `effet:G11_PICK_DEF` | 15006 | `CIBLE_PARCELLE_OU_MACHINE` | 93.6 % | 0.34 | ⚠️ FAUX DILEMME |
| `effet:G11_PICK_DST` | 713 | `REVE` | 56.4 % | 0.99 | OK |
| `effet:G12_MOVE_TO_DISCARDED` | 11616 | `PASSER` | 28.1 % | 0.94 | OK |
| `effet:G13_DEPOT_OR_PARCEL` | 14392 | `DEPOT` | 55.2 % | 0.99 | OK |
| `effet:G15_PICK_SRC` | 30388 | `PARCEL` | 55.2 % | 0.78 | OK |
| `effet:G1_CROC_RAY` | 3867 | `CROC` | 97.2 % | 0.19 | ⚠️ FAUX DILEMME |
| `effet:G3_MOVE_DEF` | 5710 | `TUPLE_5` | 99.5 % | 0.04 | ⚠️ FAUX DILEMME |
| `effet:G4_CHOOSE_MODE` | 16877 | `REDRESSER` | 52.8 % | 0.91 | OK |
| `effet:G4_REDRESSER` | 7741 | `VAL_2` | 47.7 % | 0.83 | OK |
| `effet:G6_COOL_OR_BACK` | 12183 | `REFROIDIR` | 74.6 % | 0.82 | OK |
| `effet:G7_DUEL_MOVE` | 13804 | `CIBLE_PARCELLE_OU_MACHINE` | 98.5 % | 0.11 | ⚠️ FAUX DILEMME |
| `effet:G7_GUARD_ROUTE` | 18432 | `TUPLE_5` | 98.9 % | 0.09 | ⚠️ FAUX DILEMME |
| `effet:G8_SLIDE_REVE` | 7279 | `VAL_1` | 40.8 % | 0.81 | OK |
| `effet:M1_FLIP_DUEL` | 5046 | `RETOURNER_TERRITOIRE` | 92.3 % | 0.39 | ⚠️ FAUX DILEMME |
| `effet:M3_MOVE_NID` | 31159 | `CIBLE_PARCELLE_OU_MACHINE` | 96.0 % | 0.24 | ⚠️ FAUX DILEMME |
| `effet:M4_RELEVER_DEF` | 25956 | `TUPLE_4` | 72.4 % | 0.85 | OK |
| `effet:R10_JUMP_BUG_RANK` | 494 | `VAL_0` | 31.4 % | 0.91 | OK |
| `effet:R2_SLIDE_REVE` | 5220 | `VAL_1` | 47.5 % | 0.75 | OK |
| `effet:R4_POUSSEE_OR_REMONTEE` | 662 | `POUSSEE` | 78.5 % | 0.75 | OK |
| `effet:R5_CHANT_DEPART_ETOUFFE` | 758 | `VAL_0` | 33.0 % | 0.88 | OK |
| `effet:R5_JUMP_RANK` | 13598 | `VAL_0` | 25.2 % | 0.93 | OK |
| `effet:R6_DISCARD_ETOUFFE` | 2326 | `TUPLE_2` | 92.8 % | 0.37 | ⚠️ FAUX DILEMME |
| `effet:R7_SLIDE_OR_ALTER` | 10090 | `ALTERER` | 94.4 % | 0.31 | ⚠️ FAUX DILEMME |
| `effet:R8_ECAILLE_OR_ALTER` | 15020 | `ALTERER` | 95.9 % | 0.25 | ⚠️ FAUX DILEMME |
| `effet:R8_SLIDE_REVE` | 6858 | `VAL_1` | 39.6 % | 0.79 | OK |
| `effet:R9_PRE_SLIDE` | 3473 | `VAL_0` | 37.0 % | 0.74 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v7_4_double_horizon.jsonl` (18 parties, 1414 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B0` | `BASE` | `N4-HORI` | `TOUR_8_ATTEINT` | 8 | 2.3 % | 64 |
| `best_score` | `B2` | `BASE` | `N3-HEO` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 48 |
| `early_sommeil` | `B2_OPEN` | `BASE` | `N6-HEMIOR` | `TOUR_8_ATTEINT` | 8 | 92.4 % | 107 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-HRO` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 50 |
| `tour8_clutch` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 85 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-HREI` | `REVE_RANG_1` | 5 | 72.7 % | 42 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HRMOI` | `TOUR_8_ATTEINT` | 8 | 52.7 % | 90 |
| `v65_curupira_rank1` | `B2` | `BASE` | `N6-HOMERI` | `TOUR_8_ATTEINT` | 8 | 80.3 % | 101 |
| `v65_duel_lock_enter_leave` | `B3` | `BASE` | `N3-MRI` | `TOUR_8_ATTEINT` | 8 | 78.8 % | 50 |
| `v65_tapir_bourbier` | `B3` | `BASE` | `N4-HMIO` | `TOUR_8_ATTEINT` | 8 | 65.9 % | 85 |
| `v65_ratissage_rush` | `B2` | `BASE` | `N5-HOMEI` | `TOUR_8_ATTEINT` | 8 | 52.7 % | 89 |
| `v65_void_strikes_p1` | `B2` | `BASE` | `N6-HRMOEI` | `TOUR_8_ATTEINT` | 8 | 81.8 % | 122 |
| `collapse_worst` | `B0` | `BASE` | `N4-ERMI` | `TOUR_8_ATTEINT` | 8 | 2.3 % | 64 |
| `best_score` | `B2` | `BASE` | `N3-HEO` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 61 |
| `early_sommeil` | `B2_OPEN` | `BASE` | `N5-HMOER` | `TOUR_8_ATTEINT` | 8 | 90.9 % | 96 |
| `eveil_success` | `B2` | `BASE` | `N3-ROI` | `TOUR_8_ATTEINT` | 8 | 100.0 % | 53 |
| `tour8_clutch` | `B0` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 96 |
| `v73_patron_dismantle` | `B3` | `BASE` | `N6-HEMOIR` | `TOUR_8_ATTEINT` | 8 | 77.3 % | 111 |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.35 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 66.30 % (PASS) |
| Dispersion inter-assises brute (`<= 28 pts`) | 29.23 pts (FAIL) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 1.31 pts (PASS) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | +3.10 pts (FAIL) |
| Dette mémoire (`== 0`) | 0 (PASS) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 73.67 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 26.19 pts [25.51; 33.84] |
| Gain `B2 - B1` / `B2_OPEN - B2` | +15.07 pts / +0.46 pts |
| 30 assises Humains sans Entités (survie / Sommeil) | 75.35 % / 3.19 % |
| Focus `M—H—I` (survie / Sommeil) | 74.24 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 22.23 % / 0.40 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 20.83 % / 0.00 % / 86.24 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.81 % (10.68% + 7.13%) |
| Taux de Ratissage (parties / tour moyen) | 20.73 % (T3.43) |
| Manipulations physiques (repère `< 537`) | 669.39 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.67 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | 11 (PASS) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 30.62% / 1.46% / 82.80% |
| `4J` | 16.20% / 0.28% / 75.55% |
| `5J` | 21.93% / 0.17% / 78.99% |
| `6J` | 24.31% / 0.42% / 81.49% |
| `A=0` | 0.00% / 0.00% / 75.76% |
| `A=1` | 22.69% / 0.46% / 76.19% |
| `A=2` | 21.64% / 0.41% / 78.02% |
| `A=3` | 22.76% / 0.39% / 80.82% |
