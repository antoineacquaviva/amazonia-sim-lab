# Rapport d'analyse — `campagne_1_evaluation_v7_4__01_referentiel_v74`

- **Campagne** : `campagne_1_evaluation_v7_4__01_referentiel_v74` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T06:05:21Z` | **Mode** : `4` | **Parties simulées** : `1 576`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_campagne_1_evaluation_v7_4__01_referentiel_v74.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.9 pts : 4J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (34.8 pts : N4-HEIM=61.4% vs N3-ERO=96.2%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.81 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.5 % |
| Queue basse CVaR20 | 65.9 % |
| Fin Tour 8 | 70.0 % |
| Fin Sommeil (Rêves rang 1) | 9.4 % |
| Fin Éveil (Gardiens A+1) | 20.6 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.63 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 79.5 % | 79.9 % | +0.42 pts (`IC95 [+0.34, +0.50] pts`) |
| Queue basse CVaR20 | 65.9 % | 66.1 % | +0.16 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | -0.00 pts |
| Durée moyenne | 7.63 tours | 8.00 tours | +0.37 tours |
| Gestes physiques / partie | 669.2 | 697.8 | +28.6 |

- **Sous-ensemble à fin anticipée poursuivie** : `473` parties (`30.0 %` du total) — survie à la clôture `81.6 %` → survie au Tour 8 `83.0 %` (usure post-victoire `+1.40 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 8.11 → 6.65 (T8 `6.54`) | 2.02 → 5.68 (T8 `6.01`) | 1.39 (2.6 %) / 1.46 | 0.4 % | 3.20 / 3.42 | 0.40 / 0.45 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.04 · T4: 0.24 · T5: 0.55 · T6: 0.77 · T7: 1.16 · T8: 0.45
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.03 · T5: 0.05 · T6: 0.08 · T7: 0.14 · T8: 0.10
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.31` · Rêves `0.66` · Nids `0.23`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`9.4 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 3.0 % · T7: 6.1 %
- **Éveil de la Forêt (`20.6 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 2.8 % · T7: 17.6 %
- **Fin normale Tour 8** : `70.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `144` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `24.3 %` · Survie moyenne = `75.2 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 56 | 79.5 % | 83.9 % | 0.0 % | 16.1 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 480 | 78.3 % | 73.5 % | 5.6 % | 20.8 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 1040 | 80.0 % | 67.6 % | 11.6 % | 20.8 % | 0.00 % |
| Animaux sauvages `a=0` | 8 | 74.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 144 | 75.2 % | 69.4 % | 6.2 % | 24.3 % | 0.00 % |
| Animaux sauvages `a=2` | 576 | 77.8 % | 69.4 % | 10.4 % | 20.1 % | 0.00 % |
| Animaux sauvages `a=3` | 848 | 81.4 % | 70.2 % | 9.3 % | 20.5 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 473 | `-0.77` | `+0.0` | 1.28 | 2.00 | 8.2 % | 44.0 % | 47.8 % |
| Sommeil du Patron | 148 | `-0.67` | `+0.0` | 1.45 | 2.00 | 12.8 % | 43.2 % | 43.9 % |
| Éveil de la Forêt | 325 | `-0.81` | `+0.0` | 1.20 | 2.00 | 6.2 % | 44.3 % | 49.5 % |
| Déclenchée au `T5` | 7 | `-0.43` | `+0.0` | 1.27 | 2.00 | 28.6 % | 28.6 % | 42.9 % |
| Déclenchée au `T6` | 92 | `-0.90` | `-1.0` | 1.58 | 2.00 | 12.0 % | 30.4 % | 57.6 % |
| Déclenchée au `T7` | 374 | `-0.74` | `+0.0` | 1.20 | 2.00 | 7.0 % | 47.6 % | 45.5 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `84.8 %` des cas · intacte jusqu'au T8 `83.9 %` · brisée au moins une fois `16.1 %` · réapparue après rupture `1.7 %`.
- **Réorientation en mode continuation** : `0.75` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.31` / partie (`0` extraite : `7.3 %` · `1` extraite : `45.0 %` · `2` extraites : `47.7 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.61` / partie.
- **Privilège des Oiseaux face au Patron** (`1433` tirages vus) : gardé `9.4 %` vs remis au sac `90.6 %`.
- **Tuiles actives démontées (Jeu édité)** : `2.12` / partie (dont Acte 1 : `1.90`) — *La Piste des Gardiens* `0.79` · *La fumée du cigare (Rêves)* `0.98` · *Nids* `0.34` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `2.18` / total `2.68` (survie `72.9 %`) vs `4J sans I` : Acte 1 = `1.78` / total `1.93` (survie `80.2 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 56 | 79.5 % | 79.4 % | 83.9 % | 0.0 % (`0.0` / `0.0`) | 16.1 % (`0.0` / `16.1`) |
| `o_1` | 60 | 480 | 78.3 % | 78.7 % | 73.5 % | 5.6 % (`0.0` / `5.6`) | 20.8 % (`0.0` / `20.8`) |
| `o_2` | 130 | 1040 | 80.0 % | 80.5 % | 67.6 % | 11.6 % (`0.0` / `11.6`) | 20.8 % (`0.0` / `20.8`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.66` / partie (`0.68` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.985` / partie (dont au **rang 1** : `0.072` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`1280` parties)** : Déploiement Nids = `18.0 %` *La fumée du cigare* (`BUG`) / `82.0 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.81` *fumée* / `13.09` *forêt* · Parades avec Insectes = `0.98` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `28.8 %` (`733` *Campement* vs `1815` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 120 | 80.2 % | 80.7 % | 62.5 % | 19.2 % | 18.3 % | — | — |
| `4J + Insectes sans Humains` | 12 | 96 | 77.2 % | 77.4 % | 76.0 % | 5.2 % | 18.8 % | 16.9 % | 1.71 |
| `4J + Humains + Insectes` | 18 | 144 | 70.0 % | 70.3 % | 79.2 % | 4.9 % | 16.0 % | 17.7 % | 1.44 |
| `4J + Insectes (total)` | 30 | 240 | 72.9 % | 73.2 % | 77.9 % | 5.0 % | 17.1 % | 17.4 % | 1.55 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 1576 | 79.5 % | 65.9 % | 70.0 % | 9.4 % | 20.6 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 160 | 81.9 % | 65.7 % | 66.2 % | 5.6 % | 28.1 % | 0.0 % |
| 4J | 360 | 75.3 % | 57.7 % | 72.8 % | 9.7 % | 17.5 % | 0.0 % |
| 5J | 576 | 79.2 % | 67.6 % | 71.9 % | 10.2 % | 17.9 % | 0.0 % |
| 6J | 480 | 82.2 % | 73.1 % | 66.9 % | 9.4 % | 23.8 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HEIM` | `N4-HEMI` | 8 | 61.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMOI` | `N4-HMOI` | 8 | 61.7 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HOEI` | `N4-HEOI` | 8 | 61.9 % | 12.5 % | 25.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 8 | 65.9 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 8 | 67.0 % | 0.0 % | 25.0 % | 0.0 % |
| `N4-HMEI` | `N4-HEMI` | 8 | 67.0 % | 0.0 % | 25.0 % | 0.0 % |
| `N5-HOMRI` | `N5-HMROI` | 8 | 67.0 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HEMI` | `N4-HEMI` | 8 | 67.6 % | 25.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 8 | 96.2 % | 0.0 % | 62.5 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 8 | 90.5 % | 0.0 % | 25.0 % | 0.0 % |
| `N5-HEROI` | `N5-HEROI` | 8 | 88.4 % | 0.0 % | 12.5 % | 0.0 % |
| `N5-HERMO` | `N5-HEMRO` | 8 | 87.9 % | 12.5 % | 12.5 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 8 | 87.9 % | 25.0 % | 0.0 % | 0.0 % |
| `N5-EROMI` | `N5-EMROI` | 8 | 87.7 % | 0.0 % | 12.5 % | 0.0 % |
| `N6-HEMROI` | `N6-HEMROI` | 8 | 87.3 % | 25.0 % | 12.5 % | 0.0 % |
| `N6-HMIERO` | `N6-HEMROI` | 8 | 87.1 % | 0.0 % | 0.0 % | 0.0 % |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.49 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 65.90 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 34.85 pts (FAIL · REJECTED) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 0.31 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 74.13 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 26.23 pts [32.95; 47.35] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 75.30 % / 6.67 % |
| Focus `M—H—I` (survie / Sommeil) | 72.73 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 20.62 % / 0.44 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 12.50 % / 0.00 % / 81.82 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.37 % (10.56% + 6.80%) |
| Taux de Ratissage (parties / tour moyen) | 20.05 % (T3.56) |
| Manipulations physiques (repère `< 537`) | 669.19 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.69 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | — (NA) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 28.12% / 0.62% / 81.86% |
| `4J` | 17.50% / 0.00% / 75.31% |
| `5J` | 17.88% / 0.35% / 79.22% |
| `6J` | 23.75% / 0.83% / 82.17% |
| `A=0` | 0.00% / 0.00% / 74.62% |
| `A=1` | 24.31% / 0.69% / 75.17% |
| `A=2` | 20.14% / 0.17% / 77.80% |
| `A=3` | 20.52% / 0.59% / 81.42% |

## Tableau de bord consolidé — Référentiel d'intentions v7.4 (`I1..I11`)

- **Échantillon** : `1576` parties de base + `591` réplications chirurgicales CRN sur `197` assises
- **Indice global de réalisation `r̄`** : **`0.739`** | **`min(r)`** : `0.000` | **Non-compensation** : NON (bloqueurs : ['M8.1', 'M11.2'])

### Synthèse par intention (`I1..I11`)

| Code | Intention ludique | `r̄` | `min(r)` | Point dur |
| :--- | :--- | :---: | :---: | :---: |
| `I1` | Coopération silencieuse & tension informationnelle sous paravent | `1.00` | `1.00` | OK |
| `I2` | Interdépendance réelle & solidarité inter-rayons | `1.00` | `1.00` | OK |
| `I3` | Construction collective d'un écosystème modulaire de 30 tuiles | `1.00` | `1.00` | OK |
| `I4` | Asymétrie lisible et équitable des 6 Peuples | `0.84` | `0.69` | OK |
| `I5` | Gestion du risque face au sac opaque & arbitrage parade / investissement | `0.72` | `0.45` | OK |
| `I6` | Profondeur décisionnelle réelle & absence de pilote automatique | `0.58` | `0.16` | OK |
| `I7` | Écologie vivante des ressources & circularité construction -> effet -> Repousse | `0.92` | `0.83` | OK |
| `I8` | Arc dramatique tendu en 2 Actes, sans snowball ni victoire acquise | `0.50` | `0.00` | BLOQUANT |
| `I9` | Trois voies de fin saines, désirables et non paradoxales | `0.47` | `0.03` | OK |
| `I10` | Passage à l'échelle 3–6 joueurs & rejouabilité des 197 assises | `0.60` | `0.21` | OK |
| `I11` | Sobriété cognitive & fidélité physique (« le plateau est la mémoire ») | `0.50` | `0.00` | BLOQUANT |

### Les 22 critères directeurs (★)

| Critère | Mesure | Cible `[L, U]` | `r(x)` | Verdict IC95 | Détail |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `M1.1` Valeur du secret sous paravent S(B2) - S(Aveugle) | `11.722 pp` | `[4.0, 12.0]` | `1.00` | `INCONCLUSIVE` (`PASS`) | eta_signal=0.21, kappa_silence=+2.83 pp |
| `M1.2` Utilité réelle de la révision 2.2 S(B2) - S(Figé) | `1.52 pp` | `[1.5, 8.0]` | `1.00` | `INCONCLUSIVE` (`PASS`) | Orphelins 1/2 fin 2.2 = 1.09/partie |
| `M2.1` Prime causale de solidarité S(B2) - S(Silo) | `9.095 pp` | `[6.0, 18.0]` | `1.00` | `VALIDATED` (`PASS`) | Def2 international = 72.2% (Forêt hors propre rayon = 65.2%) |
| `M2.2` Part des opérations 2/2 partagées en binôme 1+1 | `93.8451 %` | `[60.0, 95.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Parades multi-Peuples = 19.3% |
| `M3.1` Équilibre d'attractivité de construction des tuiles (Gini) | `0.0787 gini` | `[0.0, 0.3]` | `1.00` | `POINT_ONLY` (`PASS`) | Taux min construction = 58.0% |
| `M3.2` Amplitude maximale d'impact LOO d'une tuile |ΔS(T)| | `3.179 pp` | `[0.5, 5.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Tuiles testées LOO = 30/30 (FDR q<=0.10 : 1) |
| `M4.1` Équité de contribution causale inter-Peuples max(CPA)-min(CPA) | `3.777 pp` | `[0.0, 3.0]` | `0.69` | `POINT_ONLY` (`FAIL`) | CPA_P (pp) = {'M': 2.644, 'R': 4.956, 'O': 2.763, 'H': 1.628, 'E': 2.198, 'I': 5.405} |
| `M4.2` Distinctivité comportementale inter-Peuples D_JS moyenne | `0.2039 D_JS` | `[0.12, 0.65]` | `1.00` | `POINT_ONLY` (`PASS`) | 15 paires de Peuples comparées sur 9 familles d'action |
| `M5.1` Concavité de la courbe parade vs investissement S(pic) - max(S(0), S(1)) | `0.89 pp` | `[2.0, 18.0]` | `0.45` | `POINT_ONLY` (`FAIL`) | S(alpha) % = {'0.00': 47.56, '0.25': 80.42, '0.50': 80.54, '0.75': 79.78, '1.00': 79.65} |
| `M5.2` Diversification du portefeuille défensif (part max d'un canal) | `37.05 %` | `[20.0, 55.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Parts canaux (%) = {'parade': 11.22, 'piege': 5.87, 'insectes': 2.65, 'reve': 26.21, 'sabotage': 37.05, 'bug': 2.62, 'repousse': 14.4} |
| `M6.1` Part des décisions à impact réel (ΔS >= 0,5 arbre) | `33.8832 %` | `[55.0, 95.0]` | `0.16` | `POINT_ONLY` (`FAIL`) | Échelle B0..B3 (%) = {'B0': 53.11, 'B1': 65.54, 'B2': 80.54, 'B3': 83.13} | B2-B0=+27.43 pp, B3-B2=+2.59 pp |
| `M6.2` Taux de vrais dilemmes non triviaux (ΔS >= 0,5 et |top1-top2| <= 1,0 arbre) | `27.7496 %` | `[25.0, 75.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Rails évidents (>2 arbres) = 1.5%, choix cosmétiques (<0.25) = 51.6% |
| `M7.1` Bipolarité du cycle de rappel min(S(B2)-S(Sans rappel), S(B2)-S(Rappel imm.)) | `1.161 pp` | `[1.5, 15.0]` | `0.83` | `POINT_ONLY` (`FAIL`) | Δ_sans_rappel=+7.42 pp, Δ_rappel_imm=+1.16 pp |
| `M7.2` Rendement effectif des Souches sur versos Repousse ρ_souches | `77.335 %` | `[65.0, 92.0]` | `1.00` | `POINT_ONLY` (`PASS`) | 6831 arbres repoussés / 8833 capacité imprimée |
| `M8.1` Indice d'escalade sans biais Acte 2 / Acte 1 (IE_Acte) | `0.2484 ratio` | `[1.08, 1.6]` | `0.00` | `POINT_ONLY` (`FAIL`) | Seuil moyen frappes : Acte 1 = 1.98, Acte 2 = 1.89 |
| `M8.2` Résilience de queue CVaR_20% en survie d'arbres | `65.85 %` | `[55.0, 85.0]` | `1.00` | `POINT_ONLY` (`PASS`) | Survie moy = 79.47% | Remontada P(S>=75% | S_T4<70%) = 31.0% |
| `M9.1` Part minimale des deux victoires anticipées min(Sommeil, Éveil) | `9.3274 %` | `[10.0, 35.0]` | `0.90` | `POINT_ONLY` (`FAIL`) | T8=69.6%, Sommeil=9.3%, Éveil=21.1%, Rush T<=3=0.0% |
| `M9.2` Absence de paradoxe d'arrêt anticipé E[S_exploit - S_T8] | `-1.436 pp` | `[0.5, 15.0]` | `0.03` | `REJECTED` (`FAIL`) | P(S_exploit >= 75%) = 81.6% (anti-terre brûlée) |
| `M10.1` Écart maximal de survie entre configurations 3J..6J (Δ_N) | `6.78 pp` | `[0.0, 4.0]` | `0.21` | `POINT_ONLY` (`FAIL`) | Par N (%) = {'3J': 81.86, '4J': 75.3, '5J': 79.25, '6J': 82.08} | P90-P10 assises = 12.57 pp, eta²=0.360 |
| `M10.2` Étanchéité modulaire stricte (activations de tuiles neutres/absentes) | `0.0 count` | `[0.0, 0.0]` | `1.00` | `POINT_ONLY` (`PASS`) | 0 activation illégale sur 1576 parties |
| `M11.1` Fidélité physique totale (dette mémoire + violations audit table) | `0.0 count` | `[0.0, 0.0]` | `1.00` | `POINT_ONLY` (`PASS`) | 23640 audits physiques table vérifiés, law_stack_max=2 |
| `M11.2` Fluidité matérielle par tour (médiane P50 manipulations physiques) | `90.0 ops/tour` | `[3.0, 14.0]` | `0.00` | `POINT_ONLY` (`FAIL`) | P95 = 116.0 ops/tour | fiddliness = 2.81 ops/décision |
