# Rapport d'analyse — `etude_coordination_paravent_v8_0_blanc`

- **Campagne** : `etude_coordination_paravent_v8_0_blanc` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-08T18:56:41Z` | **Mode** : `4` | **Parties simulées** : `3 152`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v8_0_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_etude_coordination_paravent_v8_0_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (8.4 pts : 4J vs 6J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (33.5 pts : N4-MORI=51.7% vs N6-HIOREM=85.2%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.85 > 1.8).
- **🟠 VIGILANCE** (`V73_EVEIL_ACTE1_A1`) : Assises à 1 Animal sauvage (a=1) : 5.9 % d'Éveil de la Forêt dès l'Acte 1 (Tours 1–4).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 75.3 % |
| Queue basse CVaR20 | 60.8 % |
| Fin Tour 8 | 27.1 % |
| Fin Sommeil (Rêves rang 1) | 53.8 % |
| Fin Éveil (Gardiens A+1) | 19.2 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 6.79 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 75.3 % | 72.3 % | -2.96 pts (`IC95 [-3.19, -2.72] pts`) |
| Queue basse CVaR20 | 60.8 % | 57.2 % | -3.62 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | -0.00 pts |
| Durée moyenne | 6.79 tours | 8.00 tours | +1.21 tours |
| Gestes physiques / partie | 554.0 | 554.0 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `2299` parties (`72.9 %` du total) — survie à la clôture `77.8 %` → survie au Tour 8 `73.7 %` (usure post-victoire `-4.05 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 11.70 (21.8 %) / 17.07 | 9.2 % | 1.37 / 6.46 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `0.78` · Rêves `0.50` · Nids `0.09`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`53.8 %`, Acte 1 `0.1 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.1 % · T5: 2.5 % · T6: 17.0 % · T7: 34.2 %
- **Éveil de la Forêt (`19.2 %`, Acte 1 `1.6 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 1.5 % · T5: 6.7 % · T6: 7.5 % · T7: 3.4 %
- **Fin normale Tour 8** : `27.1 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `288` parties)** : Éveil Acte 1 (`T1–T4`) = `5.90 %` · Éveil total = `41.7 %` · Survie moyenne = `77.5 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 112 | 64.8 % | 76.8 % | 0.0 % | 23.2 % | 0.89 % |
| `1` Peuple(s) onirique(s) | 960 | 71.3 % | 24.4 % | 61.8 % | 13.8 % | 2.29 % |
| `2` Peuple(s) onirique(s) | 2080 | 77.7 % | 25.6 % | 53.0 % | 21.4 % | 1.35 % |
| Animaux sauvages `a=0` | 16 | 79.2 % | 62.5 % | 37.5 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 288 | 77.5 % | 28.5 % | 29.9 % | 41.7 % | 5.90 % |
| Animaux sauvages `a=2` | 1152 | 74.7 % | 30.6 % | 46.8 % | 22.6 % | 2.08 % |
| Animaux sauvages `a=3` | 1696 | 75.3 % | 24.1 % | 62.7 % | 13.2 % | 0.59 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 2299 | `+2.17` | `+2.0` | 2.58 | 3.00 | 73.1 % | 17.4 % | 9.4 % |
| Sommeil du Patron | 1695 | `+2.36` | `+2.0` | 2.55 | 3.00 | 76.9 % | 16.6 % | 6.5 % |
| Éveil de la Forêt | 604 | `+1.63` | `+1.0` | 2.56 | 3.00 | 62.6 % | 19.9 % | 17.6 % |
| Déclenchée au `T3` | 1 | `+7.00` | `+7.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T4` | 50 | `+3.12` | `+3.0` | 3.24 | 3.00 | 88.0 % | 2.0 % | 10.0 % |
| Déclenchée au `T5` | 289 | `+3.00` | `+3.0` | 3.28 | 4.00 | 76.8 % | 10.4 % | 12.8 % |
| Déclenchée au `T6` | 774 | `+2.83` | `+2.0` | 2.94 | 4.00 | 77.7 % | 11.5 % | 10.8 % |
| Déclenchée au `T7` | 1185 | `+1.49` | `+1.0` | 1.79 | 2.00 | 68.6 % | 23.7 % | 7.7 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `6.98` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.33` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.67` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.26` · *Nids* `0.12` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `0.68` (survie `72.4 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.75` (survie `68.3 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 3152 | 75.3 % | 60.8 % | 27.1 % | 53.8 % | 19.2 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 320 | 73.4 % | 54.0 % | 49.4 % | 25.9 % | 24.7 % | 0.0 % |
| 4J | 720 | 71.0 % | 53.6 % | 38.2 % | 40.8 % | 21.0 % | 0.0 % |
| 5J | 1152 | 75.1 % | 63.2 % | 24.6 % | 58.9 % | 16.6 % | 0.0 % |
| 6J | 960 | 79.3 % | 70.1 % | 14.3 % | 66.7 % | 19.1 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-MORI` | `N4-MROI` | 8 | 51.7 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-MIOR` | `N4-MROI` | 8 | 54.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 8 | 55.7 % | 37.5 % | 0.0 % | 0.0 % |
| `N4-HMOR` | `N4-HMRO` | 8 | 56.8 % | 12.5 % | 0.0 % | 0.0 % |
| `N4-MIRO` | `N4-MROI` | 8 | 56.8 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-HRMO` | `N4-HMRO` | 8 | 57.7 % | 25.0 % | 0.0 % | 0.0 % |
| `N4-MRIO` | `N4-MROI` | 8 | 57.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HOMR` | `N4-HMRO` | 8 | 58.8 % | 25.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HIOREM` | `N6-HEMROI` | 8 | 85.2 % | 100.0 % | 0.0 % | 0.0 % |
| `N5-HEMOI` | `N5-HEMOI` | 8 | 85.2 % | 87.5 % | 12.5 % | 0.0 % |
| `N6-HREOMI` | `N6-HEMROI` | 8 | 84.5 % | 62.5 % | 37.5 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 8 | 84.1 % | 100.0 % | 0.0 % | 0.0 % |
| `N6-HEROMI` | `N6-HEMROI` | 8 | 84.1 % | 75.0 % | 25.0 % | 0.0 % |
| `N6-HOIREM` | `N6-HEMROI` | 8 | 83.7 % | 87.5 % | 12.5 % | 0.0 % |
| `N6-HIMORE` | `N6-HEMROI` | 8 | 83.7 % | 62.5 % | 25.0 % | 0.0 % |
| `N4-EMIO` | `N4-EMOI` | 8 | 83.5 % | 37.5 % | 37.5 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 32095 | `ENRACINER_GARDIEN` | 31.6 % | 0.94 | OK |
| `chaman_2_1` | 20480 | `TAMBOUR` | 50.2 % | 1.00 | OK |
| `choix_case_gardien_3_1` | 2452 | `CASE_3` | 48.5 % | 0.78 | OK |
| `eclosion_nid_4_3a` | 36012 | `ADJACENT` | 69.8 % | 0.73 | OK |
| `mammifere_duel_2` | 20240 | `PASSER` | 65.8 % | 0.93 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 8591 | `ANCRAGE_346` | 62.5 % | 0.95 | OK |
| `oiseau_vigie_1_3` | 20480 | `RAYON_ALLIE` | 81.4 % | 0.69 | OK |
| `reve_inhalation_4_4` | 14061 | `INHALER` | 53.0 % | 1.00 | OK |
| `sabotage_cible_4_2` | 11986 | `ABATTEUSE` | 51.4 % | 1.00 | OK |

## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)

- **Cercles couverts** : `394` | **Quintuplés appariés (`CRN`)** : `3152` (`15760` parties dédiées)
- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `CONFORME`
- **Contrôles d'intégrité scientifique** : Alignement `C2` vs référence `v7.4` (`79.35 %`) = `74.88 %` (-4.47 pts, `ÉCART`) · Plafond `B >= C2` sur toutes les strates `3J–6J` = `OK` · Équilibrage `197` cercles sans donnée manquante = `OK`

### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)

| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` (IC 95 %) | Effondrement | `< 50 %` arbres | Fin Tour 8 | Fin Éveil | Fin Sommeil |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `A` | 71.46 % | [70.82, 72.10] % | `INTER_CIRCLE_CR1` | 55.67 % ([54.32, 57.17] %) | 0.00 % | 3.87 % | 24.5 % | 20.3 % | 55.2 % |
| `C1-Silo` | 66.79 % | [66.19, 67.38] % | `INTER_CIRCLE_CR1` | 50.27 % ([49.05, 51.45] %) | 0.00 % | 7.39 % | 54.3 % | 3.0 % | 42.8 % |
| `C1-Public` | 75.01 % | [74.46, 75.55] % | `INTER_CIRCLE_CR1` | 60.67 % ([59.41, 61.89] %) | 0.00 % | 1.43 % | 26.9 % | 20.2 % | 52.9 % |
| `C2` | 74.88 % | [74.32, 75.44] % | `INTER_CIRCLE_CR1` | 60.49 % ([59.24, 61.64] %) | 0.00 % | 1.81 % | 27.1 % | 20.1 % | 52.8 % |
| `B` | 80.12 % | [79.61, 80.64] % | `INTER_CIRCLE_CR1` | 67.04 % ([65.93, 68.02] %) | 0.00 % | 0.64 % | 49.2 % | 28.9 % | 21.9 % |

### B. Écarts appariés clés, Queue basse (`CVaR 20 %`) & Taux de résolution silencieuse

| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` (IC 95 %) |
|---|---:|---:|---:|---:|
| Poids total de l'information cachée sous paravent (B - A) | **+8.66 pts** | [+8.26, +9.06] pts | [+8.33, +8.99] pts | +11.37 pts ([+10.26, +12.36] pts) |
| Part résolue par simple autosuffisance individuelle (C1-Public - A) | **+3.55 pts** | [+3.18, +3.91] pts | [+3.21, +3.88] pts | +5.00 pts ([+3.97, +5.97] pts) |
| Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo) | **+8.22 pts** | [+7.78, +8.65] pts | [+7.87, +8.57] pts | +10.40 pts ([+9.36, +11.29] pts) |
| Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public) | **-0.12 pts** | [-0.41, +0.16] pts | [-0.42, +0.17] pts | -0.18 pts ([-0.97, +0.57] pts) |
| Gain global de coordination autour de la table (C2 - C1-Silo) | **+8.09 pts** | [+7.67, +8.51] pts | [+7.73, +8.46] pts | +10.22 pts ([+9.14, +11.16] pts) |
| Friction résiduelle incompressible liée au silence (B - C2) | **+5.24 pts** | [+4.90, +5.58] pts | [+4.93, +5.55] pts | +6.55 pts ([+5.70, +7.39] pts) |

- **(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler** : **`-2.4 %`** (`IC 95 % [-8.2 %, 3.3 %]`) (`statut = ESTIMABLE`).
- **(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet** : **`39.5 %`** (`IC 95 % [36.3 %, 42.5 %]`) (`statut = ESTIMABLE`).

### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)

| Taille | Cercles | Quintuplés | `A` | `C1-Silo` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` (IC 95 % Inter) | `C2 - C1-Silo` | `B - C2` | `Δ CVaR 20 %` (`C2 - C1-Pub`) | Résol. silencieuse pure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `3J` | 40 | 320 | 67.82 % | 67.91 % | 73.49 % | 73.17 % | 75.74 % | **-0.32 pts** ([-1.60, +0.95] pts) | +5.27 pts | +2.57 pts | -2.27 pts | -14.3 % |
| `4J` | 90 | 720 | 66.57 % | 63.79 % | 70.51 % | 70.55 % | 76.62 % | **+0.04 pts** ([-0.66, +0.75] pts) | +6.76 pts | +6.07 pts | -0.24 pts | 0.7 % |
| `5J` | 144 | 1152 | 71.69 % | 66.81 % | 74.88 % | 74.76 % | 80.52 % | **-0.12 pts** ([-0.56, +0.32] pts) | +7.95 pts | +5.75 pts | -0.15 pts | -2.2 % |
| `6J` | 120 | 960 | 76.06 % | 68.62 % | 79.03 % | 78.84 % | 83.75 % | **-0.19 pts** ([-0.61, +0.23] pts) | +10.21 pts | +4.91 pts | +0.10 pts | -4.0 % |

### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` (`CVaR 20 %`) | Poids `B - A` | Autosuff. `C1-Pub - A` | Coord. pure `C2 - C1-Pub` (IC 95 %) | Coord. totale `C2 - C1-Silo` | Friction `B - C2` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M` | 320 | 74.95 % (60.59 %) | +8.71 pts | +3.49 pts | **-0.02 pts** ([-0.33, +0.30] pts) | +8.68 pts | +5.23 pts | +0.74 pts |
| `R` | 320 | 74.35 % (59.72 %) | +8.94 pts | +3.62 pts | **-0.28 pts** ([-0.59, +0.03] pts) | +8.36 pts | +5.60 pts | -1.56 pts |
| `H` | 320 | 75.76 % (62.71 %) | +8.48 pts | +3.26 pts | **-0.02 pts** ([-0.33, +0.29] pts) | +8.82 pts | +5.25 pts | +0.69 pts |
| `E` | 320 | 76.36 % (63.91 %) | +8.65 pts | +3.36 pts | **-0.17 pts** ([-0.46, +0.13] pts) | +8.16 pts | +5.46 pts | +0.10 pts |
| `I` | 320 | 75.99 % (62.98 %) | +7.85 pts | +3.04 pts | **-0.09 pts** ([-0.39, +0.22] pts) | +8.13 pts | +4.90 pts | +0.45 pts |
| `O` | 320 | 75.01 % (60.68 %) | +8.78 pts | +3.64 pts | **-0.20 pts** ([-0.50, +0.10] pts) | +8.29 pts | +5.34 pts | -0.42 pts |

### E. Classement des cercles : Interdépendance vs Autosuffisance (IC 95 % intra-cercle)

#### 1. Cercles à plus forte valeur ajoutée de coordination muette (`C2 - C1-Public`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle | Urgence asym. `/tour` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N4-HIRM` | 4 | 63.64 % | 65.34 % | 75.85 % | 73.58 % | **+10.51 pts** | [+2.08, +18.94] pts | 90.5 % |
| `#2` | `N3-HME` | 3 | 65.91 % | 70.08 % | 76.89 % | 75.76 % | **+6.82 pts** | [-3.74, +17.37] pts | 46.7 % |
| `#3` | `N5-HIROE` | 5 | 75.91 % | 71.82 % | 78.41 % | 85.00 % | **+6.59 pts** | [-0.49, +13.67] pts | 78.0 % |
| `#4` | `N6-HEIMRO` | 6 | 76.52 % | 73.30 % | 79.55 % | 83.33 % | **+6.25 pts** | [-0.15, +12.65] pts | 61.1 % |
| `#5` | `N4-HMRI` | 4 | 59.94 % | 67.33 % | 73.30 % | 71.59 % | **+5.97 pts** | [-4.68, +16.61] pts | 90.4 % |

#### 2. Cercles les plus interdépendants au total (`B - C1-Public` : besoin global d'entraide inter-paravents)

| Rang | Assise | `N` | `C1-Public` | `C2` | `B` | `B - C1-Public` | `C2 - C1-Public` | `B - C2` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N4-HMOR` | 4 | 55.97 % | 55.11 % | 71.59 % | **+15.62 pts** | -0.85 pts | +16.48 pts |
| `#2` | `N5-HEROM` | 5 | 68.18 % | 71.36 % | 82.50 % | **+14.32 pts** | +3.18 pts | +11.14 pts |
| `#3` | `N4-EMRO` | 4 | 65.62 % | 65.62 % | 79.55 % | **+13.92 pts** | -0.00 pts | +13.92 pts |
| `#4` | `N5-HORME` | 5 | 67.73 % | 70.23 % | 81.14 % | **+13.41 pts** | +2.50 pts | +10.91 pts |
| `#5` | `N5-HRMOE` | 5 | 69.09 % | 72.73 % | 82.50 % | **+13.41 pts** | +3.64 pts | +9.77 pts |

#### 3. Cercles les plus autosuffisants (`C1-Public - A` absorbe déjà l'essentiel de `B - A`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | `C1-Public - A` | Part autosuffisante |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-MOR` | 3 | 57.58 % | 75.00 % | 69.32 % | 65.15 % | +7.58 pts | **+17.42 pts** | 230.0 % |
| `#2` | `N3-HRO` | 3 | 61.74 % | 72.35 % | 70.08 % | 67.05 % | +5.30 pts | **+10.61 pts** | 200.0 % |
| `#3` | `N3-HMR` | 3 | 53.79 % | 68.56 % | 60.61 % | 62.12 % | +8.33 pts | **+14.77 pts** | 177.3 % |
| `#4` | `N3-HOM` | 3 | 62.50 % | 72.35 % | 66.67 % | 68.94 % | +6.44 pts | **+9.85 pts** | 153.0 % |
| `#5` | `N3-EOR` | 3 | 56.82 % | 71.21 % | 64.77 % | 67.42 % | +10.61 pts | **+14.39 pts** | 135.7 % |

#### 4. Cercles à plus faible emprise pré-révélation des paravents (`B - A` minimal)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | IC 95 % intra (`B - A`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-HOR` | 3 | 67.05 % | 71.21 % | 65.15 % | 61.74 % | **-5.30 pts** | [-14.05, +3.45] pts |
| `#2` | `N4-HOMI` | 4 | 72.73 % | 66.76 % | 72.73 % | 69.32 % | **-3.41 pts** | [-13.41, +6.59] pts |
| `#3` | `N4-HRMI` | 4 | 76.42 % | 71.59 % | 71.02 % | 73.86 % | **-2.56 pts** | [-9.17, +4.06] pts |
| `#4` | `N3-HIM` | 3 | 71.59 % | 78.41 % | 78.41 % | 70.83 % | **-0.76 pts** | [-11.22, +9.71] pts |
| `#5` | `N4-EIOR` | 4 | 71.59 % | 78.41 % | 73.86 % | 71.88 % | **+0.28 pts** | [-9.43, +10.00] pts |

### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)

| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 75.1 % | **38.1 %** | 34.6 % | 43.3 % | 4.1 % | 23.21 | 1.00 | -1.81 |
| `C1-Silo` | 76.6 % | **31.0 %** | 9.7 % | 37.3 % | 0.0 % | 24.32 | 0.63 | +0.00 |
| `C1-Public` | 75.7 % | **37.4 %** | 26.1 % | 42.7 % | 7.5 % | 20.38 | 0.64 | -2.67 |
| `C2` | 75.6 % | **37.4 %** | 26.4 % | 42.6 % | 8.2 % | 20.40 | 0.66 | -2.94 |
| `B` | 78.9 % | **63.6 %** | 55.1 % | 66.7 % | 6.6 % | 15.70 | 0.33 | -2.16 |

### G. Rejeu comparatif des parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)

- **Fichier JSONL `human_trace_1.0`** : `docs/traces/traces_etude_coordination_paravent_v8_0_blanc.jsonl` (`950` décisions exportées)
- **Dossier complet pas à pas (Tour 1 à Clôture)** : `docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v8_0_blanc.md`

#### Cas 1 — Réussite emblématique de la coordination muette — `etude_coordination_paravent_v8_0_blanc__twin01_N3-MOI_r149` (`N3-MOI`, `rep=149`)
- **Survie finale sur ce même tirage** : `A` = 36.36 % (`12 arbres`) · `C1-Public` = 51.52 % (`17 arbres`) · `C2` = 72.73 % (`24 arbres`) · `B` = 72.73 % (`24 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(M): Bulldozer(I:r3.p2) dés=(5,6)->col. 5 ; J2(O): Le Patron (1,4) ; J3(I): Abatteuse(M:r1.p3) dés=(3,5)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(M): Lisière(G4#1), J2(O): Lisière(G4#1), J3(I): Lisière(G13#5) | J1(M): Lisière(G13#5), J2(O): Lisière(G3#0), J3(I): Lisière(G3#0) | J1(M): Lisière(G13#5), J2(O): Lisière(G3#0), J3(I): Lisière(G3#0) | 5 | 1 |
| `C1-Public` | J1(M): Lisière(G4#1), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G3#0), J2(O): Forêt(O:r2.p3), J3(I): Lisière(G4#1) | J1(M): Lisière(G3#0), J2(O): Forêt(O:r2.p3), J3(I): Lisière(G4#1) | 3 | 0 |
| `C2` | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G4#1), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G4#1), J2(O): Lisière(G4#1), J3(I): Forêt(I:r3.p3) | 3 | 0 |
| `B` | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G15#2), J2(O): Forêt(O:r2.p2), J3(I): Forêt(O:r2.p2) | J1(M): Lisière(G15#2), J2(O): Forêt(O:r2.p2), J3(I): Lisière(G15#2) | 4 | 1 |

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v8_0_blanc__twin02_N4-HMOR_r152` (`N4-HMOR`, `rep=152`)
- **Survie finale sur ce même tirage** : `A` = 27.27 % (`12 arbres`) · `C1-Public` = 29.55 % (`13 arbres`) · `C2` = 34.09 % (`15 arbres`) · `B` = 70.45 % (`31 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Bulldozer(H:r1.p3) dés=(5,1)->col. 1 ; J2(M): Bulldozer(O:r3.p2) dés=(1,1)->col. 1 ; J3(O): Sabotage (2,5) ; J4(R): Abatteuse(O:r3.p3) dés=(2,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(G3#2), J2(M): Rêve(col. 5), J3(O): Lisière(G3#2), J4(R): Lisière(G5#5) | J1(H): Lisière(G4#3), J2(M): Lisière(G5#5), J3(O): Lisière(G4#3), J4(R): Lisière(G7#1) | J1(H): Lisière(G4#3), J2(M): Lisière(G5#5), J3(O): Lisière(G4#3), J4(R): Rêve(col. 5) | 5 | 0 |
| `C1-Public` | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 5), J3(O): Lisière(G6#4), J4(R): Lisière(G6#4) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Forêt(O:r3.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Lisière(G9#6) | 4 | 0 |
| `C2` | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 5), J3(O): Lisière(G6#4), J4(R): Lisière(G6#4) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Lisière(G9#6) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Lisière(G9#6) | 4 | 0 |
| `B` | J1(H): Forêt(O:r3.p2), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p3), J4(R): Forêt(O:r3.p3) | J1(H): Forêt(H:r1.p3), J2(M): Lisière(G6#4), J3(O): Forêt(H:r1.p3), J4(R): Lisière(G6#4) | J1(H): Forêt(H:r1.p3), J2(M): Lisière(G6#4), J3(O): Forêt(H:r1.p3), J4(R): Lisière(G6#4) | 1 | 0 |

#### Cas 3 — Autosuffisance individuelle — `etude_coordination_paravent_v8_0_blanc__twin03_N5-HIOMR_r432` (`N5-HIOMR`, `rep=432`)
- **Survie finale sur ce même tirage** : `A` = 69.09 % (`38 arbres`) · `C1-Public` = 74.55 % (`41 arbres`) · `C2` = 72.73 % (`40 arbres`) · `B` = 69.09 % (`38 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Bulldozer(M:r4.p2) dés=(5,5)->col. 5 ; J2(I): Abatteuse(R:r5.p4) dés=(6,3)->col. 3 ; J3(O): Sabotage (6,5) ; J4(M): Le Patron (6,2) ; J5(R): Bulldozer(O:r3.p2) dés=(5,6)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(G15#3), J2(I): Forêt(I:r2.p3), J3(O): Lisière(G15#3), J4(M): Rêve(col. 5), J5(R): Lisière(G9#8) | J1(H): Lisière(G9#8), J2(I): Lisière(G4#4), J3(O): Lisière(G3#5), J4(M): Lisière(G3#5), J5(R): Lisière(G4#4) | J1(H): Lisière(G9#8), J2(I): Lisière(G4#4), J3(O): Lisière(G3#5), J4(M): Lisière(G3#5), J5(R): Lisière(G4#4) | 6 | 1 |
| `C1-Public` | J1(H): Lisière(G15#3), J2(I): Forêt(I:r2.p4), J3(O): Lisière(G15#3), J4(M): Forêt(M:r4.p3), J5(R): Rêve(col. 5) | J1(H): Lisière(G9#8), J2(I): Forêt(I:r2.p4), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Lisière(G3#5) | J1(H): Lisière(G9#8), J2(I): Lisière(G3#5), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Lisière(G3#5) | 4 | 1 |
| `C2` | J1(H): Lisière(G15#3), J2(I): Forêt(I:r2.p4), J3(O): Lisière(G15#3), J4(M): Forêt(M:r4.p3), J5(R): Rêve(col. 5) | J1(H): Lisière(G9#8), J2(I): Forêt(O:r3.p5), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Forêt(I:r2.p4) | J1(H): Lisière(G9#8), J2(I): Forêt(O:r3.p5), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Forêt(O:r3.p5) | 4 | 1 |
| `B` | J1(H): Forêt(M:r4.p3), J2(I): Rêve(col. 5), J3(O): Forêt(O:r3.p3), J4(M): Forêt(M:r4.p3), J5(R): Forêt(M:r4.p3) | J1(H): Rêve(col. 6), J2(I): Rêve(col. 5), J3(O): Lisière(G15#3), J4(M): Lisière(G15#3), J5(R): Lisière(G9#8) | J1(H): Rêve(col. 6), J2(I): Lisière(G9#8), J3(O): Lisière(G15#3), J4(M): Lisière(G15#3), J5(R): Lisière(G9#8) | 2 | 0 |

#### Cas 4 — Faible emprise des paravents — `etude_coordination_paravent_v8_0_blanc__twin04_N4-ERIM_r273` (`N4-ERIM`, `rep=273`)
- **Survie finale sur ce même tirage** : `A` = 79.55 % (`35 arbres`) · `C1-Public` = 79.55 % (`35 arbres`) · `C2` = 79.55 % (`35 arbres`) · `B` = 84.09 % (`37 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(E): Bulldozer(R:r2.p2) dés=(6,2)->col. 2 ; J2(R): Abatteuse(R:r2.p3) dés=(6,3)->col. 3 ; J3(I): Sabotage (3,2) ; J4(M): Bulldozer(M:r4.p2) dés=(4,4)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(E): Lisière(R8#0), J2(R): Lisière(M2#3), J3(I): Lisière(M2#3), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | 4 | 0 |
| `C1-Public` | J1(E): Lisière(R8#0), J2(R): Lisière(M2#3), J3(I): Lisière(M2#3), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | 4 | 0 |
| `C2` | J1(E): Lisière(R7#7), J2(R): Lisière(M2#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | 4 | 0 |
| `B` | J1(E): Lisière(R7#7), J2(R): Lisière(M2#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | 4 | 0 |
