# Rapport d'analyse — `campagne_1_evaluation_v7_4__03_agentivite_7_boussoles`

- **Campagne** : `campagne_1_evaluation_v7_4__03_agentivite_7_boussoles` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T12:22:09Z` | **Mode** : `4` | **Parties simulées** : `394`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_1_evaluation_v7_4__03_agentivite_7_boussoles.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_1_evaluation_v7_4__03_agentivite_7_boussoles.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.9 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (37.5 pts : N4-HMIR=60.2% vs N4-HERO=97.7%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.80 > 1.8).
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_I`) : Peuple Insectes (I) : enfermé sur une seule voie dans 37.3 % des donnes.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.8 % |
| Queue basse CVaR20 | 65.5 % |
| Fin Tour 8 | 69.8 % |
| Fin Sommeil (Rêves rang 1) | 9.9 % |
| Fin Éveil (Gardiens A+1) | 20.3 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.62 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 79.8 % | 80.2 % | +0.39 pts (`IC95 [+0.25, +0.52] pts`) |
| Queue basse CVaR20 | 65.5 % | 65.7 % | +0.14 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | -0.00 pts |
| Durée moyenne | 7.62 tours | 8.00 tours | +0.38 tours |
| Gestes physiques / partie | 668.2 | 698.3 | +30.1 |

- **Sous-ensemble à fin anticipée poursuivie** : `119` parties (`30.2 %` du total) — survie à la clôture `83.2 %` → survie au Tour 8 `84.5 %` (usure post-victoire `+1.29 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.01 → 6.60 (T8 `6.50`) | 2.11 → 5.66 (T8 `5.99`) | 1.28 (2.4 %) / 1.34 | 0.0 % | 3.26 / 3.46 | 0.45 / 0.49 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.05 · T4: 0.26 · T5: 0.52 · T6: 0.83 · T7: 1.13 · T8: 0.47
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.04 · T5: 0.06 · T6: 0.07 · T7: 0.16 · T8: 0.12
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.35` · Rêves `0.68` · Nids `0.23`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`9.9 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 3.0 % · T7: 6.8 %
- **Éveil de la Forêt (`20.3 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 5.1 % · T7: 15.2 %
- **Fin normale Tour 8** : `69.8 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `36` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `27.8 %` · Survie moyenne = `76.3 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 14 | 80.7 % | 85.7 % | 0.0 % | 14.3 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 120 | 78.5 % | 77.5 % | 2.5 % | 20.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 260 | 80.4 % | 65.4 % | 13.8 % | 20.8 % | 0.00 % |
| Animaux sauvages `a=0` | 2 | 60.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 36 | 76.3 % | 63.9 % | 8.3 % | 27.8 % | 0.00 % |
| Animaux sauvages `a=2` | 144 | 77.8 % | 72.2 % | 10.4 % | 17.4 % | 0.00 % |
| Animaux sauvages `a=3` | 212 | 82.0 % | 68.9 % | 9.9 % | 21.2 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 119 | `-0.71` | `+0.0` | 1.22 | 2.00 | 7.6 % | 48.7 % | 43.7 % |
| Sommeil du Patron | 39 | `-0.51` | `+0.0` | 1.12 | 1.00 | 5.1 % | 64.1 % | 30.8 % |
| Éveil de la Forêt | 80 | `-0.81` | `-0.5` | 1.26 | 2.00 | 8.8 % | 41.2 % | 50.0 % |
| Déclenchée au `T6` | 32 | `-0.91` | `-1.0` | 1.38 | 2.00 | 9.4 % | 34.4 % | 56.2 % |
| Déclenchée au `T7` | 87 | `-0.64` | `+0.0` | 1.16 | 1.00 | 6.9 % | 54.0 % | 39.1 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `84.9 %` des cas · intacte jusqu'au T8 `82.3 %` · brisée au moins une fois `17.6 %` · réapparue après rupture `0.8 %`.
- **Réorientation en mode continuation** : `0.67` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.44` / partie (`0` extraite : `6.0 %` · `1` extraite : `45.6 %` · `2` extraites : `48.3 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.55` / partie.
- **Privilège des Oiseaux face au Patron** (`352` tirages vus) : gardé `14.2 %` vs remis au sac `85.8 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.89` / partie (dont Acte 1 : `1.68`) — *La Piste des Gardiens* `0.69` · *La fumée du cigare (Rêves)* `0.84` · *Nids* `0.35` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.38` / total `2.62` (survie `71.5 %`) vs `4J sans I` : Acte 1 = `1.07` / total `1.27` (survie `84.6 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 14 | 80.7 % | 80.7 % | 85.7 % | 0.0 % (`0.0` / `0.0`) | 14.3 % (`0.0` / `14.3`) |
| `o_1` | 60 | 120 | 78.5 % | 78.7 % | 77.5 % | 2.5 % (`0.0` / `2.5`) | 20.0 % (`0.0` / `20.0`) |
| `o_2` | 130 | 260 | 80.4 % | 80.8 % | 65.4 % | 13.8 % (`0.0` / `13.8`) | 20.8 % (`0.0` / `20.8`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.68` / partie (`0.70` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.843` / partie (dont au **rang 1** : `0.043` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`320` parties)** : Déploiement Nids = `18.6 %` *La fumée du cigare* (`BUG`) / `81.4 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.87` *fumée* / `13.18` *forêt* · Parades avec Insectes = `0.99` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `28.6 %` (`177` *Campement* vs `443` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 30 | 84.6 % | 84.8 % | 53.3 % | 26.7 % | 20.0 % | — | — |
| `4J + Insectes sans Humains` | 12 | 24 | 74.9 % | 75.3 % | 83.3 % | 0.0 % | 16.7 % | 19.5 % | 1.54 |
| `4J + Humains + Insectes` | 18 | 36 | 69.3 % | 69.7 % | 83.3 % | 0.0 % | 16.7 % | 19.2 % | 1.56 |
| `4J + Insectes (total)` | 30 | 60 | 71.5 % | 71.9 % | 83.3 % | 0.0 % | 16.7 % | 19.3 % | 1.55 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 394 | 79.8 % | 65.5 % | 69.8 % | 9.9 % | 20.3 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 40 | 82.8 % | 66.3 % | 70.0 % | 7.5 % | 22.5 % | 0.0 % |
| 4J | 90 | 75.9 % | 58.1 % | 73.3 % | 8.9 % | 17.8 % | 0.0 % |
| 5J | 144 | 79.7 % | 66.7 % | 68.1 % | 9.7 % | 22.2 % | 0.0 % |
| 6J | 120 | 81.8 % | 72.1 % | 69.2 % | 11.7 % | 19.2 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HMIR` | `N4-HMRI` | 2 | 60.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEI` | `N3-HEI` | 2 | 60.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEIO` | `N4-HEOI` | 2 | 61.4 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-HRMO` | `N4-HMRO` | 2 | 62.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EOMRI` | `N5-EMROI` | 2 | 62.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 2 | 62.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEIMR` | `N5-HEMRI` | 2 | 62.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-ERMI` | `N4-EMRI` | 2 | 63.6 % | 0.0 % | 50.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HERO` | `N4-HERO` | 2 | 97.7 % | 0.0 % | 50.0 % | 0.0 % |
| `N3-MOI` | `N3-MOI` | 2 | 93.9 % | 0.0 % | 50.0 % | 0.0 % |
| `N5-HEMOR` | `N5-HEMRO` | 2 | 93.6 % | 0.0 % | 100.0 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 2 | 92.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EROMI` | `N5-EMROI` | 2 | 91.8 % | 0.0 % | 50.0 % | 0.0 % |
| `N5-HMREO` | `N5-HEMRO` | 2 | 90.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMERO` | `N5-HEMRO` | 2 | 90.9 % | 0.0 % | 50.0 % | 0.0 % |
| `N4-HEMO` | `N4-HEMO` | 2 | 90.9 % | 0.0 % | 50.0 % | 0.0 % |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_1_evaluation_v7_4__03_agentivite_7_boussoles.jsonl` (6 parties, 437 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N4-HEOR` | `TOUR_8` | 8 | 72.7 % | 67 |
| `twin_E_gardiens_eveil` | `B2+GARDIENS_EVEIL` | `BASE` | `N4-HEOR` | `SOMMEIL` | 7 | 81.8 % | 60 |
| `twin_M_temoin` | `B2_TEMOIN` | `BASE` | `N4-HEMO` | `TOUR_8` | 8 | 90.9 % | 82 |
| `twin_M_repousse_essaim` | `B2+REPOUSSE_ESSAIM` | `BASE` | `N4-HEMO` | `TOUR_8` | 8 | 88.6 % | 84 |
| `twin_I_temoin` | `B2_TEMOIN` | `BASE` | `N4-HEMI` | `TOUR_8` | 8 | 75.0 % | 80 |
| `twin_I_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N4-HEMI` | `EVEIL` | 7 | 77.3 % | 64 |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.81 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 65.55 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 37.50 pts (FAIL · REJECTED) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 0.96 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 74.28 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 18.86 pts [40.90; 61.36] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 76.49 % / 1.67 % |
| Focus `M—H—I` (survie / Sommeil) | 69.70 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 20.30 % / 0.00 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 0.00 % / 0.00 % / 86.36 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.63 % (11.14% + 6.48%) |
| Taux de Ratissage (parties / tour moyen) | 22.34 % (T3.38) |
| Manipulations physiques (repère `< 537`) | 668.22 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.68 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | — (NA) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 22.50% / 0.00% / 82.80% |
| `4J` | 17.78% / 0.00% / 75.91% |
| `5J` | 22.22% / 0.00% / 79.73% |
| `6J` | 19.17% / 0.00% / 81.84% |
| `A=0` | 0.00% / 0.00% / 60.61% |
| `A=1` | 27.78% / 0.00% / 76.26% |
| `A=2` | 17.36% / 0.00% / 77.81% |
| `A=3` | 21.23% / 0.00% / 81.96% |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `394` sur `197` assises (`3152` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.65** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **42.2 %** | Moments sur rail unique : **54.3 %** | Choix cosmétiques : **4.1 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **2.79** orientations viables (`±0.16` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **47.7 %** | Sièges monorail (`1` voie) : **29.9 %** | Renouvellement des tuiles (Jaccard) : **8.3 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **65.5 %** des donnes (`±4.94 pts` IC95 ; vers Sommeil : **27.9 %**, vers Éveil : **53.8 %**) | Amplitude de bascule des canaux défensifs : **25.1 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+8.96 pts** (`±0.97 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **2.01 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 666 | 2.00 | 1.93 | **1.29** | 29.3 % | 68.5 % |
| Étape 2.1 — Pose du 1er Défenseur | 3517 | 11.82 | 3.83 | **1.42** | 35.1 % | 64.9 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 5119 | 25.16 | 4.22 | **1.88** | 50.4 % | 49.6 % |
| Étape 3.1 — Construction & Dépôt | 619 | 6.85 | 1.49 | **1.07** | 7.4 % | 84.9 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 2983 | 6.97 | 2.52 | **1.65** | 31.2 % | 58.9 % |
| Étape 4 — Nids & déploiement d'Insectes | 2240 | 6.84 | 2.51 | **1.81** | 64.2 % | 34.0 % |
| Étape 5 — Attaques & Piège d'accalmie | 418 | 15.36 | 2.35 | **1.45** | 34.7 % | 61.4 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 69 | 1.30 | **2.72** | 29.0 % | 9.4 % | 25.7 pts | 78.3 % | +8.79 pts |
| **Rivières** (`R`) | 60 | 1.75 | **3.22** | 33.3 % | 8.1 % | 22.6 pts | 60.0 % | +9.83 pts |
| **Oiseau** (`O`) | 63 | 2.01 | **2.73** | 22.2 % | 8.9 % | 25.7 pts | 65.1 % | +7.76 pts |
| **Humains** (`H`) | 67 | 1.51 | **2.61** | 31.3 % | 7.1 % | 24.8 pts | 61.2 % | +7.93 pts |
| **Entités** (`E`) | 68 | 1.48 | **2.81** | 26.5 % | 8.8 % | 24.8 pts | 66.2 % | +8.84 pts |
| **Insectes** (`I`) | 67 | 1.66 | **2.67** | 37.3 % | 7.5 % | 26.9 pts | 61.2 % | +10.64 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **79.3 %** | 43.9 % | 68.8 % | 10.7 % | 20.6 % | 11.9 % | 5.6 % | 36.4 % | 25.3 % | 15.2 % | 5.5 % | 4.3/5.8/1.6 |
| Parade & tenue de terrain | **78.4 %** | 35.0 % | 75.6 % | 8.6 % | 15.7 % | 14.1 % | 5.6 % | 35.8 % | 24.4 % | 14.5 % | 5.6 % | 4.4/5.9/1.6 |
| Pièges & embuscade | **79.0 %** | 38.3 % | 71.3 % | 11.4 % | 17.3 % | 12.8 % | 5.6 % | 36.5 % | 24.7 % | 15.3 % | 5.0 % | 4.3/5.8/1.6 |
| Sabotage & refroidissement | **79.9 %** | 45.7 % | 66.0 % | 9.4 % | 24.6 % | 11.4 % | 5.5 % | 38.7 % | 23.9 % | 15.4 % | 5.1 % | 4.4/5.8/1.6 |
| Rêves & Sommeil | **79.2 %** | 40.1 % | 77.2 % | 6.3 % | 16.5 % | 9.7 % | 5.2 % | 36.6 % | 29.2 % | 13.7 % | 5.7 % | 4.3/6.0/1.6 |
| Gardiens & Éveil | **78.4 %** | 36.0 % | 75.6 % | 9.1 % | 15.2 % | 12.7 % | 5.7 % | 37.2 % | 24.0 % | 14.9 % | 5.6 % | 4.3/5.8/1.6 |
| Repousse & Essaim | **79.3 %** | 39.6 % | 62.9 % | 9.9 % | 27.2 % | 11.7 % | 6.2 % | 35.9 % | 23.7 % | 16.6 % | 5.9 % | 4.4/5.7/1.6 |
| Référence passive (sans anticipation) | **75.3 %** | — | 80.7 % | 7.9 % | 11.4 % | 16.1 % | 5.6 % | 34.5 % | 23.0 % | 14.0 % | 6.8 % | 4.3/5.8/1.6 |
