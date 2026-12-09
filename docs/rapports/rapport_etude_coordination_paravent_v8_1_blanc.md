# Rapport d'analyse — `etude_coordination_paravent_v8_1_blanc`

- **Campagne** : `etude_coordination_paravent_v8_1_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T01:25:53Z` | **Mode** : `4` | **Parties simulées** : `788`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v8_1_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_etude_coordination_paravent_v8_1_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.3 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 11.3 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.1 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (14.1 pts : 3J=16.1% vs 6J=30.2%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HMO à 3.0 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (45.1 pts : N3-HMO=3.0% vs N5-HOEIM=48.2%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.74 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 25.3 % |
| Queue basse CVaR20 | 11.3 % |
| Fin Tour 8 | 99.9 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.1 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 25.3 % | 25.2 % | -0.07 pts (`IC95 [-0.22, +0.07] pts`) |
| Queue basse CVaR20 | 11.3 % | 11.2 % | -0.04 pts |
| Effondrement (0 arbre) | 0.0 % | 0.5 % | 0.51 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 691.8 | 691.8 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `1` parties (`0.1 %` du total) — survie à la clôture `66.7 %` → survie au Tour 8 `9.1 %` (usure post-victoire `-57.58 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.76 (74.2 %) / 39.78 | 0.1 % | 1.55 / 1.55 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.31` · Rêves `0.00` · Nids `0.24`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.1 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.1 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `99.9 %` | **Effondrement (`0` arbre)** : `0.5 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `72` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `19.3 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 28 | 21.6 % | 96.4 % | 0.0 % | 3.6 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 240 | 21.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 520 | 27.0 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 4 | 16.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 72 | 19.3 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 288 | 22.9 % | 99.7 % | 0.0 % | 0.3 % | 0.00 % |
| Animaux sauvages `a=3` | 424 | 28.0 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 1 | `+19.00` | `+19.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Éveil de la Forêt | 1 | `+19.00` | `+19.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T5` | 1 | `+19.00` | `+19.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `5.00` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.05` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.05` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.32` · *La fumée du cigare (Rêves)* `0.43` · *Nids* `0.30` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.03` (survie `21.9 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.78` (survie `17.8 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 788 | 25.3 % | 11.3 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 80 | 16.1 % | 3.2 % | 98.8 % | 0.0 % | 1.2 % | 0.0 % |
| 4J | 180 | 20.6 % | 9.6 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 288 | 26.7 % | 14.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 240 | 30.2 % | 18.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMO` | `N3-HMO` | 2 | 3.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 2 | 4.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EIR` | `N3-ERI` | 2 | 6.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOR` | `N3-ERO` | 2 | 6.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HIO` | `N3-HOI` | 2 | 7.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 2 | 7.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 2 | 7.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEOI` | `N4-HEOI` | 2 | 8.0 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N5-HOEIM` | `N5-HEMOI` | 2 | 48.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 2 | 45.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMEOI` | `N5-HEMOI` | 2 | 43.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HORMIE` | `N6-HEMROI` | 2 | 42.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEMI` | `N4-HEMI` | 2 | 42.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMREO` | `N5-HEMRO` | 2 | 41.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HIMER` | `N5-HEMRI` | 2 | 41.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIMROE` | `N6-HEMROI` | 2 | 40.2 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 4583 | `POSER_CROC` | 32.3 % | 0.91 | OK |
| `choix_case_gardien_3_1` | 420 | `CASE_3` | 57.9 % | 0.71 | OK |
| `eclosion_nid_4_3a` | 9474 | `ADJACENT` | 81.8 % | 0.55 | OK |
| `mammifere_duel_2` | 7736 | `PASSER` | 71.8 % | 0.86 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 2386 | `ANCRAGE_346` | 60.9 % | 0.97 | OK |
| `oiseau_vigie_1_3` | 5109 | `RAYON_ALLIE` | 81.0 % | 0.70 | OK |
| `sabotage_cible_4_2` | 655 | `ABATTEUSE` | 57.1 % | 0.99 | OK |

## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)

- **Cercles couverts** : `394` | **Quintuplés appariés (`CRN`)** : `788` (`3940` parties dédiées)
- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `CONFORME`
- **Contrôles d'intégrité scientifique** : Alignement `C2` vs référence `v7.4` (`79.35 %`) = `24.77 %` (-54.58 pts, `ÉCART`) · Plafond `B >= C2` sur toutes les strates `3J–6J` = `OK` · Équilibrage `197` cercles sans donnée manquante = `OK`

### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)

| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` (IC 95 %) | Effondrement | `< 50 %` arbres | Fin Tour 8 | Fin Éveil | Fin Sommeil |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `A` | 20.25 % | [19.55, 20.95] % | `INTER_CIRCLE_CR1` | 7.22 % ([6.38, 8.06] %) | 1.14 % | 99.87 % | 99.9 % | 0.1 % | 0.0 % |
| `C1-Silo` | 14.77 % | [14.15, 15.40] % | `INTER_CIRCLE_CR1` | 3.99 % ([3.48, 4.54] %) | 3.05 % | 100.00 % | 100.0 % | 0.0 % | 0.0 % |
| `C1-Public` | 23.30 % | [22.51, 24.10] % | `INTER_CIRCLE_CR1` | 9.39 % ([8.40, 10.30] %) | 0.76 % | 99.49 % | 100.0 % | 0.0 % | 0.0 % |
| `C2` | 24.77 % | [23.98, 25.57] % | `INTER_CIRCLE_CR1` | 11.05 % ([10.04, 11.94] %) | 0.51 % | 99.49 % | 99.9 % | 0.1 % | 0.0 % |
| `B` | 35.02 % | [34.06, 35.97] % | `INTER_CIRCLE_CR1` | 17.85 % ([15.99, 19.62] %) | 0.25 % | 90.61 % | 100.0 % | 0.0 % | 0.0 % |

### B. Écarts appariés clés, Queue basse (`CVaR 20 %`) & Taux de résolution silencieuse

| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` (IC 95 %) |
|---|---:|---:|---:|---:|
| Poids total de l'information cachée sous paravent (B - A) | **+14.77 pts** | [+13.89, +15.64] pts | [+13.96, +15.57] pts | +10.64 pts ([+9.08, +12.14] pts) |
| Part résolue par simple autosuffisance individuelle (C1-Public - A) | **+3.05 pts** | [+2.29, +3.81] pts | [+2.23, +3.87] pts | +2.18 pts ([+1.27, +3.10] pts) |
| Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo) | **+8.53 pts** | [+7.83, +9.23] pts | [+7.80, +9.27] pts | +5.41 pts ([+4.43, +6.18] pts) |
| Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public) | **+1.47 pts** | [+0.76, +2.17] pts | [+0.70, +2.23] pts | +1.66 pts ([+0.73, +2.59] pts) |
| Gain global de coordination autour de la table (C2 - C1-Silo) | **+10.00 pts** | [+9.24, +10.76] pts | [+9.31, +10.69] pts | +7.07 pts ([+6.19, +7.87] pts) |
| Friction résiduelle incompressible liée au silence (B - C2) | **+10.24 pts** | [+9.42, +11.07] pts | [+9.47, +11.02] pts | +6.80 pts ([+5.41, +8.03] pts) |

- **(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler** : **`12.5 %`** (`IC 95 % [6.7 %, 18.1 %]`) (`statut = ESTIMABLE`).
- **(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet** : **`30.6 %`** (`IC 95 % [25.8 %, 35.3 %]`) (`statut = ESTIMABLE`).

### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)

| Taille | Cercles | Quintuplés | `A` | `C1-Silo` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` (IC 95 % Inter) | `C2 - C1-Silo` | `B - C2` | `Δ CVaR 20 %` (`C2 - C1-Pub`) | Résol. silencieuse pure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `3J` | 40 | 80 | 13.52 % | 8.86 % | 14.17 % | 15.79 % | 19.28 % | **+1.63 pts** ([-1.12, +4.38] pts) | +6.93 pts | +3.48 pts | +1.70 pts | 31.9 % |
| `4J` | 90 | 180 | 16.20 % | 12.50 % | 17.88 % | 19.73 % | 29.18 % | **+1.86 pts** ([+0.52, +3.20] pts) | +7.23 pts | +9.44 pts | +2.15 pts | 16.4 % |
| `5J` | 144 | 288 | 21.28 % | 15.50 % | 24.86 % | 26.26 % | 36.82 % | **+1.41 pts** ([+0.27, +2.55] pts) | +10.76 pts | +10.56 pts | +0.84 pts | 11.8 % |
| `6J` | 120 | 240 | 24.30 % | 17.56 % | 28.56 % | 29.75 % | 42.48 % | **+1.19 pts** ([-0.14, +2.53] pts) | +12.19 pts | +12.73 pts | +0.44 pts | 8.6 % |

### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` (`CVaR 20 %`) | Poids `B - A` | Autosuff. `C1-Pub - A` | Coord. pure `C2 - C1-Pub` (IC 95 %) | Coord. totale `C2 - C1-Silo` | Friction `B - C2` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M` | 320 | 26.05 % (12.50 %) | +15.76 pts | +3.57 pts | **+1.68 pts** ([+0.89, +2.47] pts) | +10.67 pts | +10.51 pts | +2.07 pts |
| `R` | 320 | 25.25 % (11.87 %) | +15.50 pts | +3.30 pts | **+1.10 pts** ([+0.32, +1.88] pts) | +9.70 pts | +11.10 pts | -1.91 pts |
| `H` | 320 | 25.38 % (11.71 %) | +15.46 pts | +3.33 pts | **+1.47 pts** ([+0.71, +2.24] pts) | +10.40 pts | +10.66 pts | -0.06 pts |
| `E` | 320 | 25.73 % (12.02 %) | +15.53 pts | +3.03 pts | **+1.48 pts** ([+0.70, +2.26] pts) | +10.73 pts | +11.02 pts | -0.53 pts |
| `I` | 320 | 26.09 % (12.74 %) | +15.09 pts | +3.04 pts | **+1.50 pts** ([+0.69, +2.31] pts) | +10.61 pts | +10.55 pts | +0.76 pts |
| `O` | 320 | 25.65 % (12.36 %) | +15.29 pts | +3.49 pts | **+1.32 pts** ([+0.57, +2.08] pts) | +10.26 pts | +10.47 pts | -0.34 pts |

### E. Classement des cercles : Interdépendance vs Autosuffisance (IC 95 % intra-cercle)

#### 1. Cercles à plus forte valeur ajoutée de coordination muette (`C2 - C1-Public`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle | Urgence asym. `/tour` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-MIR` | 3 | 16.67 % | 10.61 % | 39.39 % | 21.21 % | **+28.79 pts** | [-298.49, +356.07] pts | 100.0 % |
| `#2` | `N6-HMEROI` | 6 | 34.85 % | 19.70 % | 45.45 % | 49.24 % | **+25.76 pts** | [-32.00, +83.51] pts | 100.0 % |
| `#3` | `N5-HEORI` | 5 | 30.00 % | 15.46 % | 37.27 % | 38.18 % | **+21.82 pts** | [-1.28, +44.92] pts | 100.0 % |
| `#4` | `N4-EOIM` | 4 | 17.04 % | 12.50 % | 32.95 % | 27.27 % | **+20.46 pts** | [-66.18, +107.09] pts | 100.0 % |
| `#5` | `N4-HIEM` | 4 | 22.73 % | 10.23 % | 26.14 % | 42.05 % | **+15.91 pts** | [-12.97, +44.79] pts | 93.8 % |

#### 2. Cercles les plus interdépendants au total (`B - C1-Public` : besoin global d'entraide inter-paravents)

| Rang | Assise | `N` | `C1-Public` | `C2` | `B` | `B - C1-Public` | `C2 - C1-Public` | `B - C2` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N4-HEMR` | 4 | 7.95 % | 15.91 % | 42.05 % | **+34.09 pts** | +7.95 pts | +26.14 pts |
| `#2` | `N5-HMEIR` | 5 | 17.27 % | 13.64 % | 50.00 % | **+32.73 pts** | -3.64 pts | +36.36 pts |
| `#3` | `N3-MIO` | 3 | 1.52 % | 10.61 % | 33.33 % | **+31.82 pts** | +9.09 pts | +22.73 pts |
| `#4` | `N4-HIEM` | 4 | 10.23 % | 26.14 % | 42.05 % | **+31.82 pts** | +15.91 pts | +15.91 pts |
| `#5` | `N4-MIOR` | 4 | 15.91 % | 27.27 % | 47.73 % | **+31.82 pts** | +11.36 pts | +20.46 pts |

#### 3. Cercles les plus autosuffisants (`C1-Public - A` absorbe déjà l'essentiel de `B - A`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | `C1-Public - A` | Part autosuffisante |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N4-EORI` | 4 | 17.04 % | 29.54 % | 21.59 % | 22.73 % | +5.68 pts | **+12.50 pts** | 220.0 % |
| `#2` | `N5-HOMIR` | 5 | 24.55 % | 38.18 % | 34.54 % | 30.91 % | +6.36 pts | **+13.64 pts** | 214.3 % |
| `#3` | `N3-HME` | 3 | 1.52 % | 13.64 % | 9.09 % | 7.58 % | +6.06 pts | **+12.12 pts** | 200.0 % |
| `#4` | `N5-HOEIM` | 5 | 30.00 % | 41.82 % | 48.18 % | 36.36 % | +6.36 pts | **+11.82 pts** | 185.7 % |
| `#5` | `N5-EMROI` | 5 | 23.64 % | 34.55 % | 30.00 % | 30.00 % | +6.36 pts | **+10.91 pts** | 171.4 % |

#### 4. Cercles à plus faible emprise pré-révélation des paravents (`B - A` minimal)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | IC 95 % intra (`B - A`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-ROI` | 3 | 22.73 % | 18.18 % | 19.70 % | 12.12 % | **-10.61 pts** | [-106.87, +85.65] pts |
| `#2` | `N3-MRI` | 3 | 22.73 % | 15.15 % | 13.64 % | 13.64 % | **-9.09 pts** | [-9.09, -9.09] pts |
| `#3` | `N6-HORMEI` | 6 | 46.21 % | 40.91 % | 39.39 % | 37.12 % | **-9.09 pts** | [-28.34, +10.16] pts |
| `#4` | `N3-EOI` | 3 | 24.24 % | 16.67 % | 25.76 % | 16.67 % | **-7.58 pts** | [-142.34, +127.19] pts |
| `#5` | `N4-HEOI` | 4 | 15.91 % | 12.50 % | 7.95 % | 10.23 % | **-5.68 pts** | [-193.39, +182.02] pts |

### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)

| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 96.9 % | **25.6 %** | 20.4 % | 28.5 % | 7.5 % | 50.36 | 1.54 | -4.11 |
| `C1-Silo` | 97.6 % | **22.6 %** | 11.5 % | 25.0 % | 0.0 % | 53.13 | 0.95 | +0.00 |
| `C1-Public` | 97.4 % | **31.6 %** | 25.9 % | 33.6 % | 13.5 % | 47.99 | 1.03 | -8.84 |
| `C2` | 97.7 % | **33.5 %** | 28.4 % | 35.3 % | 15.3 % | 46.94 | 1.04 | -9.66 |
| `B` | 97.7 % | **60.1 %** | 54.2 % | 61.1 % | 6.6 % | 39.71 | 0.94 | -6.49 |

### G. Rejeu comparatif des parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)

- **Fichier JSONL `human_trace_1.0`** : `docs/traces/traces_etude_coordination_paravent_v8_1_blanc.jsonl` (`1644` décisions exportées)
- **Dossier complet pas à pas (Tour 1 à Clôture)** : `docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v8_1_blanc.md`

#### Cas 1 — Réussite emblématique de la coordination muette — `etude_coordination_paravent_v8_1_blanc__twin01_N5-HMREO_r16` (`N5-HMREO`, `rep=16`)
- **Survie finale sur ce même tirage** : `A` = 10.91 % (`6 arbres`) · `C1-Public` = 27.27 % (`15 arbres`) · `C2` = 27.27 % (`15 arbres`) · `B` = 49.09 % (`27 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Le Patron (1,3) ; J2(M): Abatteuse(M:r2.p3) dés=(6,1)->col. 1 ; J3(R): Bulldozer(R:r3.p2) dés=(1,5)->col. 1 ; J4(E): Bulldozer(E:r4.p2) dés=(2,5)->col. 2 ; J5(O): Abatteuse(R:r3.p3) dés=(6,5)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Campement, J2(M): Forêt(H:r1.p5), J3(R): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5), J5(O): Campement | J1(H): Lisière(G2#3), J2(M): Lisière(G10#4), J3(R): Lisière(G7#1), J4(E): Lisière(G10#4), J5(O): Lisière(G7#1) | J1(H): Forêt(H:r1.p2), J2(M): Lisière(G10#4), J3(R): Lisière(G7#1), J4(E): Lisière(G10#4), J5(O): Lisière(G7#1) | 7 | 1 |
| `C1-Public` | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Forêt(R:r3.p2), J4(E): Forêt(E:r4.p3), J5(O): Campement | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Forêt(R:r3.p2), J4(E): Campement, J5(O): Lisière(G1#2) | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Forêt(R:r3.p2), J4(E): Campement, J5(O): Forêt(H:r1.p5) | 3 | 0 |
| `C2` | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Forêt(R:r3.p2), J4(E): Forêt(E:r4.p3), J5(O): Campement | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Campement, J4(E): Forêt(E:r4.p3), J5(O): Lisière(G1#2) | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Campement, J4(E): Forêt(E:r4.p3), J5(O): Forêt(H:r1.p5) | 3 | 0 |
| `B` | J1(H): Forêt(H:r1.p2), J2(M): Forêt(M:r2.p3), J3(R): Forêt(R:r3.p2), J4(E): Forêt(R:r3.p2), J5(O): Campement | J1(H): Forêt(M:r2.p3), J2(M): Lisière(G1#2), J3(R): Campement, J4(E): Forêt(H:r1.p2), J5(O): Lisière(G1#2) | J1(H): Forêt(M:r2.p3), J2(M): Lisière(G1#2), J3(R): Campement, J4(E): Forêt(H:r1.p2), J5(O): Lisière(G1#2) | 3 | 1 |

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v8_1_blanc__twin02_N6-HMROEI_r64` (`N6-HMROEI`, `rep=64`)
- **Survie finale sur ce même tirage** : `A` = 9.09 % (`6 arbres`) · `C1-Public` = 21.21 % (`14 arbres`) · `C2` = 22.73 % (`15 arbres`) · `B` = 50.00 % (`33 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(H): Abatteuse(I:r6.p3) dés=(5,1)->col. 1 ; J2(M): Abatteuse(E:r5.p3) dés=(1,2)->col. 1 [Altérée] ; J3(R): Bulldozer(H:r1.p2) dés=(4,3)->col. 3 ; J4(O): Bulldozer(E:r5.p2) dés=(3,1)->col. 1 ; J5(E): Abatteuse(R:r3.p3) dés=(1,2)->col. 1 ; J6(I): Abatteuse(M:r2.p3) dés=(4,6)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(M5#9), J2(M): Lisière(G1#2), J3(R): Lisière(G1#2), J4(O): Lisière(R9#7), J5(E): Lisière(M5#9), J6(I): Lisière(M4#10) | J1(H): Lisière(R3#0), J2(M): Lisière(R6#11), J3(R): Lisière(M4#10), J4(O): Lisière(R6#11), J5(E): Lisière(R3#0), J6(I): Lisière(R9#7) | J1(H): Lisière(R3#0), J2(M): Lisière(R6#11), J3(R): Lisière(M4#10), J4(O): Lisière(R6#11), J5(E): Lisière(R3#0), J6(I): Lisière(R9#7) | 11 | 0 |
| `C1-Public` | J1(H): Lisière(M5#9), J2(M): Forêt(E:r5.p2), J3(R): Forêt(E:r5.p2), J4(O): Forêt(E:r5.p1), J5(E): Lisière(M5#9), J6(I): Lisière(M4#10) | J1(H): Forêt(I:r6.p3), J2(M): Lisière(R6#11), J3(R): Lisière(M4#10), J4(O): Forêt(E:r5.p1), J5(E): Lisière(R6#11), J6(I): Lisière(R3#0) | J1(H): Lisière(R3#0), J2(M): Lisière(R6#11), J3(R): Lisière(M4#10), J4(O): Forêt(E:r5.p1), J5(E): Lisière(R6#11), J6(I): Lisière(R3#0) | 8 | 0 |
| `C2` | J1(H): Lisière(M4#10), J2(M): Forêt(E:r5.p2), J3(R): Forêt(E:r5.p2), J4(O): Forêt(E:r5.p1), J5(E): Lisière(M5#9), J6(I): Lisière(M4#10) | J1(H): Forêt(I:r6.p3), J2(M): Lisière(R6#11), J3(R): Lisière(M5#9), J4(O): Lisière(R6#11), J5(E): Lisière(R9#7), J6(I): Lisière(R9#7) | J1(H): Forêt(I:r6.p3), J2(M): Lisière(R6#11), J3(R): Lisière(M5#9), J4(O): Lisière(R6#11), J5(E): Lisière(R9#7), J6(I): Lisière(R9#7) | 7 | 0 |
| `B` | J1(H): Lisière(M4#10), J2(M): Forêt(E:r5.p2), J3(R): Forêt(E:r5.p1), J4(O): Forêt(E:r5.p1), J5(E): Forêt(E:r5.p2), J6(I): Forêt(I:r6.p3) | J1(H): Lisière(R9#7), J2(M): Lisière(M5#9), J3(R): Lisière(M4#10), J4(O): Lisière(M5#9), J5(E): Forêt(H:r1.p1), J6(I): Forêt(H:r1.p1) | J1(H): Lisière(R9#7), J2(M): Lisière(M5#9), J3(R): Lisière(M4#10), J4(O): Lisière(M5#9), J5(E): Forêt(H:r1.p1), J6(I): Forêt(H:r1.p1) | 5 | 0 |

#### Cas 3 — Autosuffisance individuelle — `etude_coordination_paravent_v8_1_blanc__twin03_N6-HIREOM_r69` (`N6-HIREOM`, `rep=69`)
- **Survie finale sur ce même tirage** : `A` = 12.12 % (`8 arbres`) · `C1-Public` = 34.85 % (`23 arbres`) · `C2` = 36.36 % (`24 arbres`) · `B` = 37.88 % (`25 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(H): Abatteuse(E:r4.p3) dés=(4,1)->col. 1 [Altérée] ; J2(I): Abatteuse(R:r3.p3) dés=(3,3)->col. 3 ; J3(R): Bulldozer(R:r3.p2) dés=(5,4)->col. 4 ; J4(E): Bulldozer(H:r1.p2) dés=(5,1)->col. 1 ; J5(O): Abatteuse(I:r2.p3) dés=(1,6)->col. 1 ; J6(M): Bulldozer(E:r4.p2) dés=(3,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(R8#5), J2(I): Lisière(M2#2), J3(R): Lisière(M2#2), J4(E): Lisière(R8#5), J5(O): Lisière(R9#6), J6(M): Lisière(R3#11) | J1(H): Lisière(R6#0), J2(I): Lisière(R3#11), J3(R): Lisière(R6#0), J4(E): Lisière(M4#1), J5(O): Lisière(R9#6), J6(M): Lisière(M4#1) | J1(H): Lisière(R6#0), J2(I): Lisière(R3#11), J3(R): Lisière(R6#0), J4(E): Lisière(M4#1), J5(O): Lisière(R9#6), J6(M): Lisière(M4#1) | 10 | 0 |
| `C1-Public` | J1(H): Lisière(R8#5), J2(I): Lisière(M2#2), J3(R): Lisière(M2#2), J4(E): Lisière(R8#5), J5(O): Lisière(R9#6), J6(M): Lisière(R3#11) | J1(H): Lisière(R6#0), J2(I): Lisière(R3#11), J3(R): Lisière(R6#0), J4(E): Lisière(M4#1), J5(O): Lisière(R9#6), J6(M): Lisière(M4#1) | J1(H): Lisière(R6#0), J2(I): Lisière(R3#11), J3(R): Lisière(R6#0), J4(E): Lisière(M4#1), J5(O): Lisière(R9#6), J6(M): Lisière(M4#1) | 10 | 0 |
| `C2` | J1(H): Lisière(M2#2), J2(I): Lisière(M4#1), J3(R): Lisière(M2#2), J4(E): Lisière(R8#5), J5(O): Lisière(R9#6), J6(M): Lisière(R3#11) | J1(H): Lisière(R6#0), J2(I): Lisière(R6#0), J3(R): Lisière(R3#11), J4(E): Lisière(R8#5), J5(O): Lisière(R9#6), J6(M): Lisière(M4#1) | J1(H): Lisière(R6#0), J2(I): Lisière(R6#0), J3(R): Lisière(R3#11), J4(E): Lisière(R8#5), J5(O): Lisière(R9#6), J6(M): Lisière(M4#1) | 10 | 0 |
| `B` | J1(H): Lisière(R3#11), J2(I): Lisière(M2#2), J3(R): Lisière(M2#2), J4(E): Forêt(E:r4.p2), J5(O): Lisière(R9#6), J6(M): Lisière(R3#11) | J1(H): Forêt(I:r2.p3), J2(I): Forêt(I:r2.p3), J3(R): Lisière(M4#1), J4(E): Forêt(E:r4.p2), J5(O): Lisière(M4#1), J6(M): Lisière(R9#6) | J1(H): Forêt(I:r2.p3), J2(I): Forêt(I:r2.p3), J3(R): Lisière(M4#1), J4(E): Forêt(E:r4.p2), J5(O): Lisière(M4#1), J6(M): Lisière(R9#6) | 6 | 0 |

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v8_1_blanc__twin04_N6-HOIEMR_r95` (`N6-HOIEMR`, `rep=95`)
- **Survie finale sur ce même tirage** : `A` = 12.12 % (`8 arbres`) · `C1-Public` = 16.67 % (`11 arbres`) · `C2` = 31.82 % (`21 arbres`) · `B` = 57.58 % (`38 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(H): Bulldozer(M:r5.p2) dés=(6,5)->col. 5 ; J2(O): Bulldozer(E:r4.p2) dés=(6,5)->col. 5 ; J3(I): Abatteuse(H:r1.p3) dés=(3,4)->col. 3 ; J4(E): Bulldozer(R:r6.p2) dés=(4,3)->col. 3 ; J5(M): Bulldozer(O:r2.p2) dés=(1,4)->col. 1 ; J6(R): Bulldozer(H:r1.p2) dés=(4,4)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(M5#4), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3), J4(E): Lisière(M5#4), J5(M): Lisière(R7#6), J6(R): Lisière(R4#11) | J1(H): Lisière(R10#5), J2(O): Lisière(R5#0), J3(I): Lisière(R10#5), J4(E): Lisière(R5#0), J5(M): Lisière(R7#6), J6(R): Lisière(R4#11) | J1(H): Lisière(R10#5), J2(O): Lisière(R5#0), J3(I): Lisière(R10#5), J4(E): Lisière(R5#0), J5(M): Lisière(R7#6), J6(R): Lisière(R4#11) | 9 | 0 |
| `C1-Public` | J1(H): Lisière(M5#4), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3), J4(E): Lisière(M5#4), J5(M): Lisière(R7#6), J6(R): Lisière(R4#11) | J1(H): Lisière(R10#5), J2(O): Lisière(R5#0), J3(I): Lisière(R10#5), J4(E): Lisière(R5#0), J5(M): Lisière(R7#6), J6(R): Lisière(R4#11) | J1(H): Lisière(R10#5), J2(O): Lisière(R5#0), J3(I): Lisière(R10#5), J4(E): Lisière(R5#0), J5(M): Lisière(R7#6), J6(R): Lisière(R4#11) | 9 | 0 |
| `C2` | J1(H): Lisière(M3#3), J2(O): Lisière(M3#3), J3(I): Lisière(M5#4), J4(E): Lisière(M5#4), J5(M): Forêt(E:r4.p2), J6(R): Forêt(E:r4.p2) | J1(H): Lisière(R4#11), J2(O): Forêt(E:r4.p2), J3(I): Lisière(R10#5), J4(E): Lisière(R4#11), J5(M): Lisière(R7#6), J6(R): Lisière(R7#6) | J1(H): Lisière(R4#11), J2(O): Lisière(R10#5), J3(I): Lisière(R10#5), J4(E): Lisière(R4#11), J5(M): Lisière(R7#6), J6(R): Lisière(R7#6) | 9 | 0 |
| `B` | J1(H): Lisière(M3#3), J2(O): Lisière(M3#3), J3(I): Lisière(M5#4), J4(E): Lisière(M5#4), J5(M): Forêt(M:r5.p3), J6(R): Forêt(R:r6.p1) | J1(H): Lisière(R7#6), J2(O): Forêt(O:r2.p2), J3(I): Forêt(O:r2.p2), J4(E): Lisière(R7#6), J5(M): Forêt(R:r6.p1), J6(R): Forêt(M:r5.p3) | J1(H): Lisière(R7#6), J2(O): Forêt(O:r2.p2), J3(I): Forêt(O:r2.p2), J4(E): Lisière(R7#6), J5(M): Forêt(R:r6.p1), J6(R): Forêt(M:r5.p3) | 6 | 0 |
