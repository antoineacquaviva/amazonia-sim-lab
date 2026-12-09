# Rapport d'analyse — `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes`

- **Campagne** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:21:37Z` | **Mode** : `4` | **Parties simulées** : `7 880`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.1 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 10.8 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (14.8 pts : 3J=15.7% vs 6J=30.5%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HRM à 10.9 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (26.4 pts : N3-HRM=10.9% vs N6-HEIMOR=37.3%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.74 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 25.1 % |
| Queue basse CVaR20 | 10.8 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 25.1 % | 25.1 % | -0.00 pts (`IC95 [-0.00, +0.00] pts`) |
| Queue basse CVaR20 | 10.8 % | 10.8 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.8 % | 0.75 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 692.5 | 692.5 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `2` parties (`0.0 %` du total) — survie à la clôture `18.2 %` → survie au Tour 8 `15.2 %` (usure post-victoire `-3.03 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.81 (74.3 %) / 39.81 | 0.0 % | 1.59 / 1.59 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.35` · Rêves `0.00` · Nids `0.24`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.8 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `720` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.1 %` · Survie moyenne = `18.2 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 280 | 21.2 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 2400 | 22.1 % | 99.9 % | 0.0 % | 0.1 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 5200 | 26.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 40 | 17.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 720 | 18.2 % | 99.9 % | 0.0 % | 0.1 % | 0.00 % |
| Animaux sauvages `a=2` | 2880 | 22.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 4240 | 28.2 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 2 | `+1.00` | `+1.0` | 1.41 | 1.00 | 50.0 % | 50.0 % | 0.0 % |
| Éveil de la Forêt | 2 | `+1.00` | `+1.0` | 1.41 | 1.00 | 50.0 % | 50.0 % | 0.0 % |
| Déclenchée au `T7` | 2 | `+1.00` | `+1.0` | 1.41 | 1.00 | 50.0 % | 50.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `3.00` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.05` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.06` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.33` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.13` (survie `20.8 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.84` (survie `19.6 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 7880 | 25.1 % | 10.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 800 | 15.7 % | 2.8 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| 4J | 1800 | 20.4 % | 8.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 2880 | 26.3 % | 14.2 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 2400 | 30.5 % | 19.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HRM` | `N3-HMR` | 20 | 10.9 % | 0.0 % | 5.0 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 20 | 11.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 20 | 11.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOI` | `N3-HOI` | 20 | 11.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 20 | 11.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 20 | 11.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 20 | 12.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRE` | `N3-HER` | 20 | 12.0 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HEIMOR` | `N6-HEMROI` | 20 | 37.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMROIE` | `N6-HEMROI` | 20 | 36.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEOMR` | `N6-HEMROI` | 20 | 36.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEOMRI` | `N6-HEMROI` | 20 | 34.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HROMEI` | `N6-HEMROI` | 20 | 34.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEROMI` | `N6-HEMROI` | 20 | 34.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEIORM` | `N6-HEMROI` | 20 | 34.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMREI` | `N6-HEMROI` | 20 | 34.2 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 46468 | `POSER_CROC` | 32.6 % | 0.91 | OK |
| `choix_case_gardien_3_1` | 4270 | `CASE_3` | 55.1 % | 0.73 | OK |
| `eclosion_nid_4_3a` | 94487 | `ADJACENT` | 82.8 % | 0.53 | OK |
| `mammifere_duel_2` | 77578 | `PASSER` | 72.2 % | 0.85 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 23168 | `ANCRAGE_346` | 59.7 % | 0.97 | OK |
| `oiseau_vigie_1_3` | 51136 | `RAYON_ALLIE` | 80.0 % | 0.72 | OK |
| `sabotage_cible_4_2` | 6987 | `ABATTEUSE` | 58.4 % | 0.98 | OK |

## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)

- **Cercles couverts** : `394` | **Quintuplés appariés (`CRN`)** : `7880` (`39400` parties dédiées)
- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `CONFORME`
- **Contrôles d'intégrité scientifique** : Alignement `C2` vs référence `v7.4` (`79.35 %`) = `24.55 %` (-54.80 pts, `ÉCART`) · Plafond `B >= C2` sur toutes les strates `3J–6J` = `OK` · Équilibrage `197` cercles sans donnée manquante = `OK`

### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)

| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` (IC 95 %) | Effondrement | `< 50 %` arbres | Fin Tour 8 | Fin Éveil | Fin Sommeil |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `A` | 20.17 % | [19.71, 20.63] % | `INTER_CIRCLE_CR1` | 7.08 % ([6.59, 7.69] %) | 1.85 % | 99.80 % | 99.7 % | 0.3 % | 0.0 % |
| `C1-Silo` | 14.82 % | [14.46, 15.19] % | `INTER_CIRCLE_CR1` | 3.85 % ([3.46, 4.19] %) | 3.12 % | 100.00 % | 100.0 % | 0.0 % | 0.0 % |
| `C1-Public` | 23.22 % | [22.68, 23.76] % | `INTER_CIRCLE_CR1` | 9.07 % ([8.34, 9.80] %) | 0.96 % | 99.68 % | 100.0 % | 0.0 % | 0.0 % |
| `C2` | 24.55 % | [24.01, 25.10] % | `INTER_CIRCLE_CR1` | 10.37 % ([9.62, 11.10] %) | 0.72 % | 99.52 % | 100.0 % | 0.0 % | 0.0 % |
| `B` | 34.98 % | [34.23, 35.74] % | `INTER_CIRCLE_CR1` | 17.96 % ([16.53, 19.21] %) | 0.23 % | 91.05 % | 100.0 % | 0.0 % | 0.0 % |

### B. Écarts appariés clés, Queue basse (`CVaR 20 %`) & Taux de résolution silencieuse

| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` (IC 95 %) |
|---|---:|---:|---:|---:|
| Poids total de l'information cachée sous paravent (B - A) | **+14.81 pts** | [+14.32, +15.31] pts | [+14.56, +15.06] pts | +10.88 pts ([+9.77, +11.77] pts) |
| Part résolue par simple autosuffisance individuelle (C1-Public - A) | **+3.05 pts** | [+2.74, +3.37] pts | [+2.81, +3.30] pts | +2.00 pts ([+1.60, +2.46] pts) |
| Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo) | **+8.40 pts** | [+8.06, +8.73] pts | [+8.18, +8.62] pts | +5.22 pts ([+4.81, +5.71] pts) |
| Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public) | **+1.33 pts** | [+1.10, +1.56] pts | [+1.10, +1.56] pts | +1.30 pts ([+0.95, +1.64] pts) |
| Gain global de coordination autour de la table (C2 - C1-Silo) | **+9.73 pts** | [+9.38, +10.08] pts | [+9.51, +9.95] pts | +6.52 pts ([+6.05, +7.00] pts) |
| Friction résiduelle incompressible liée au silence (B - C2) | **+10.43 pts** | [+10.07, +10.79] pts | [+10.19, +10.67] pts | +7.59 pts ([+6.84, +8.24] pts) |

- **(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler** : **`11.3 %`** (`IC 95 % [9.5 %, 13.0 %]`) (`statut = ESTIMABLE`).
- **(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet** : **`29.6 %`** (`IC 95 % [27.9 %, 31.2 %]`) (`statut = ESTIMABLE`).

### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)

| Taille | Cercles | Quintuplés | `A` | `C1-Silo` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` (IC 95 % Inter) | `C2 - C1-Silo` | `B - C2` | `Δ CVaR 20 %` (`C2 - C1-Pub`) | Résol. silencieuse pure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `3J` | 40 | 800 | 14.62 % | 9.68 % | 14.09 % | 15.17 % | 19.20 % | **+1.08 pts** ([+0.31, +1.84] pts) | +5.49 pts | +4.03 pts | +0.66 pts | 21.1 % |
| `4J` | 90 | 1800 | 15.73 % | 12.31 % | 18.65 % | 19.82 % | 29.06 % | **+1.17 pts** ([+0.68, +1.65] pts) | +7.51 pts | +9.24 pts | +1.25 pts | 11.2 % |
| `5J` | 144 | 2880 | 20.88 % | 15.74 % | 24.38 % | 25.67 % | 36.85 % | **+1.29 pts** ([+0.89, +1.69] pts) | +9.92 pts | +11.18 pts | +1.28 pts | 10.3 % |
| `6J` | 120 | 2400 | 24.49 % | 17.32 % | 28.31 % | 29.90 % | 42.45 % | **+1.60 pts** ([+1.20, +1.99] pts) | +12.58 pts | +12.55 pts | +1.60 pts | 11.3 % |

### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` (`CVaR 20 %`) | Poids `B - A` | Autosuff. `C1-Pub - A` | Coord. pure `C2 - C1-Pub` (IC 95 %) | Coord. totale `C2 - C1-Silo` | Friction `B - C2` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M` | 320 | 25.86 % (12.09 %) | +16.00 pts | +3.60 pts | **+1.43 pts** ([+1.18, +1.69] pts) | +10.17 pts | +10.97 pts | +0.53 pts |
| `R` | 320 | 25.24 % (11.44 %) | +15.48 pts | +3.35 pts | **+1.29 pts** ([+1.04, +1.55] pts) | +9.78 pts | +10.84 pts | -0.53 pts |
| `H` | 320 | 25.04 % (11.01 %) | +15.45 pts | +3.21 pts | **+1.39 pts** ([+1.14, +1.65] pts) | +10.06 pts | +10.85 pts | +0.08 pts |
| `E` | 320 | 25.52 % (11.48 %) | +15.80 pts | +3.07 pts | **+1.55 pts** ([+1.30, +1.80] pts) | +10.43 pts | +11.18 pts | +1.00 pts |
| `I` | 320 | 25.89 % (12.50 %) | +14.94 pts | +3.01 pts | **+1.26 pts** ([+1.01, +1.51] pts) | +10.51 pts | +10.67 pts | -0.64 pts |
| `O` | 320 | 25.46 % (11.69 %) | +15.38 pts | +3.29 pts | **+1.28 pts** ([+1.03, +1.53] pts) | +10.18 pts | +10.81 pts | -0.44 pts |

### E. Classement des cercles : Interdépendance vs Autosuffisance (IC 95 % intra-cercle)

#### 1. Cercles à plus forte valeur ajoutée de coordination muette (`C2 - C1-Public`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle | Urgence asym. `/tour` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N4-HMEO` | 4 | 13.18 % | 16.14 % | 23.98 % | 29.54 % | **+7.84 pts** | [+3.47, +12.21] pts | 96.9 % |
| `#2` | `N4-HIEO` | 4 | 17.27 % | 18.64 % | 26.36 % | 30.45 % | **+7.73 pts** | [+2.50, +12.95] pts | 95.6 % |
| `#3` | `N5-HRMEI` | 5 | 18.45 % | 22.18 % | 29.91 % | 37.27 % | **+7.73 pts** | [+2.07, +13.38] pts | 99.4 % |
| `#4` | `N5-HEMOR` | 5 | 18.45 % | 20.09 % | 27.36 % | 38.09 % | **+7.27 pts** | [+1.89, +12.65] pts | 98.8 % |
| `#5` | `N5-HROIE` | 5 | 20.36 % | 20.27 % | 27.18 % | 36.45 % | **+6.91 pts** | [+2.71, +11.11] pts | 98.1 % |

#### 2. Cercles les plus interdépendants au total (`B - C1-Public` : besoin global d'entraide inter-paravents)

| Rang | Assise | `N` | `C1-Public` | `C2` | `B` | `B - C1-Public` | `C2 - C1-Public` | `B - C2` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N5-HEMRI` | 5 | 19.82 % | 24.73 % | 40.64 % | **+20.82 pts** | +4.91 pts | +15.91 pts |
| `#2` | `N6-HIRMEO` | 6 | 25.68 % | 28.79 % | 44.77 % | **+19.09 pts** | +3.11 pts | +15.98 pts |
| `#3` | `N6-HOIEMR` | 6 | 24.32 % | 26.14 % | 43.26 % | **+18.94 pts** | +1.82 pts | +17.12 pts |
| `#4` | `N5-HERIM` | 5 | 20.54 % | 26.18 % | 39.27 % | **+18.73 pts** | +5.64 pts | +13.09 pts |
| `#5` | `N6-HORIME` | 6 | 26.36 % | 25.45 % | 44.92 % | **+18.56 pts** | -0.91 pts | +19.47 pts |

#### 3. Cercles les plus autosuffisants (`C1-Public - A` absorbe déjà l'essentiel de `B - A`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | `C1-Public - A` | Part autosuffisante |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-MIO` | 3 | 12.73 % | 23.79 % | 20.76 % | 22.27 % | +9.54 pts | **+11.06 pts** | 115.9 % |
| `#2` | `N3-ERM` | 3 | 7.58 % | 14.24 % | 13.18 % | 16.36 % | +8.79 pts | **+6.67 pts** | 75.9 % |
| `#3` | `N3-MIR` | 3 | 16.67 % | 21.67 % | 23.18 % | 23.33 % | +6.67 pts | **+5.00 pts** | 75.0 % |
| `#4` | `N3-HRE` | 3 | 10.15 % | 14.54 % | 11.82 % | 17.12 % | +6.97 pts | **+4.39 pts** | 63.0 % |
| `#5` | `N5-HORMI` | 5 | 20.64 % | 28.09 % | 28.64 % | 32.73 % | +12.09 pts | **+7.46 pts** | 61.7 % |

#### 4. Cercles à plus faible emprise pré-révélation des paravents (`B - A` minimal)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | IC 95 % intra (`B - A`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-EIO` | 3 | 22.88 % | 16.52 % | 17.42 % | 19.85 % | **-3.03 pts** | [-11.50, +5.44] pts |
| `#2` | `N3-HOI` | 3 | 17.88 % | 8.94 % | 13.03 % | 15.30 % | **-2.58 pts** | [-10.98, +5.82] pts |
| `#3` | `N3-HIE` | 3 | 19.70 % | 17.12 % | 15.76 % | 17.88 % | **-1.82 pts** | [-7.52, +3.88] pts |
| `#4` | `N3-EIR` | 3 | 20.76 % | 17.27 % | 18.33 % | 19.09 % | **-1.67 pts** | [-10.08, +6.75] pts |
| `#5` | `N3-HRI` | 3 | 16.97 % | 14.85 % | 13.03 % | 15.30 % | **-1.67 pts** | [-8.02, +4.68] pts |

### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)

| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 97.1 % | **26.0 %** | 20.6 % | 28.8 % | 7.8 % | 50.31 | 1.53 | -4.23 |
| `C1-Silo` | 97.4 % | **22.4 %** | 11.1 % | 24.7 % | 0.0 % | 52.97 | 0.92 | +0.00 |
| `C1-Public` | 97.2 % | **31.8 %** | 26.2 % | 33.8 % | 13.4 % | 48.02 | 1.10 | -8.70 |
| `C2` | 97.6 % | **33.7 %** | 28.7 % | 35.6 % | 15.4 % | 47.04 | 1.07 | -9.61 |
| `B` | 97.8 % | **59.9 %** | 54.1 % | 60.9 % | 6.7 % | 39.68 | 0.94 | -6.40 |

### G. Rejeu comparatif des parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)

- **Fichier JSONL `human_trace_1.0`** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes.jsonl` (`2033` décisions exportées)
- **Dossier complet pas à pas (Tour 1 à Clôture)** : `docs/rapports/dossier_parties_temoins_suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes.md`

#### Cas 1 — Réussite emblématique de la coordination muette — `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin01_N4-HMEO_r115` (`N4-HMEO`, `rep=115`)
- **Survie finale sur ce même tirage** : `A` = 18.18 % (`8 arbres`) · `C1-Public` = 6.82 % (`3 arbres`) · `C2` = 15.91 % (`7 arbres`) · `B` = 29.55 % (`13 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Le Patron (4,4) ; J2(M): Abatteuse(O:r4.p3) dés=(6,1)->col. 1 ; J3(E): Abatteuse(M:r2.p3) dés=(1,4)->col. 1 ; J4(O): Bulldozer(E:r3.p3) dés=(1,3)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Campement, J2(M): Campement, J3(E): Lisière(G12#5), J4(O): Lisière(G12#5) | J1(H): Lisière(G8#2), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Lisière(G8#2) | J1(H): Lisière(G8#2), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Lisière(G8#2) | 8 | 1 |
| `C1-Public` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(E:r3.p2), J3(E): Rêve(col. 6), J4(O): Forêt(E:r3.p2) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r4.p3), J3(E): Forêt(M:r2.p3), J4(O): Forêt(E:r3.p2) | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 6), J3(E): Forêt(M:r2.p3), J4(O): Forêt(E:r3.p2) | 6 | 1 |
| `C2` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r4.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(E:r3.p2) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r4.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(E:r3.p2) | 4 | 1 |
| `B` | J1(H): Forêt(O:r4.p3), J2(M): Forêt(M:r2.p3), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(H:r1.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(H:r1.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p3) | 3 | 1 |

#### Cas 2 — Limite du silence (friction incompressible) — `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin02_N4-EOIM_r757` (`N4-EOIM`, `rep=757`)
- **Survie finale sur ce même tirage** : `A` = 4.55 % (`2 arbres`) · `C1-Public` = 6.82 % (`3 arbres`) · `C2` = 15.91 % (`7 arbres`) · `B` = 50.00 % (`22 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(E): Bulldozer(O:r2.p2) dés=(4,6)->col. 4 ; J2(O): Bulldozer(I:r3.p2) dés=(3,6)->col. 3 ; J3(I): Abatteuse(M:r4.p3) dés=(6,1)->col. 1 ; J4(M): Bulldozer(E:r1.p2) dés=(3,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(O): Lisière(R9#0), J3(I): Lisière(M3#3), J4(M): Lisière(R9#0) | J1(E): Lisière(R7#7), J2(O): Lisière(R9#0), J3(I): Lisière(M3#3), J4(M): Lisière(R9#0) | 6 | 0 |
| `C1-Public` | J1(E): Lisière(R7#7), J2(O): Forêt(I:r3.p1), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R9#0), J2(O): Lisière(M3#3), J3(I): Lisière(R7#7), J4(M): Lisière(M3#3) | J1(E): Forêt(E:r1.p2), J2(O): Lisière(M3#3), J3(I): Lisière(R7#7), J4(M): Lisière(M3#3) | 6 | 0 |
| `C2` | J1(E): Lisière(R7#7), J2(O): Forêt(I:r3.p1), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(M3#3), J2(O): Lisière(R7#7), J3(I): Forêt(I:r3.p1), J4(M): Lisière(M3#3) | J1(E): Lisière(M3#3), J2(O): Lisière(R7#7), J3(I): Forêt(I:r3.p1), J4(M): Lisière(M3#3) | 5 | 0 |
| `B` | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p3) | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p3) | 4 | 0 |

#### Cas 3 — Autosuffisance individuelle — `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin03_N6-HMEORI_r526` (`N6-HMEORI`, `rep=526`)
- **Survie finale sur ce même tirage** : `A` = 13.64 % (`9 arbres`) · `C1-Public` = 40.91 % (`27 arbres`) · `C2` = 36.36 % (`24 arbres`) · `B` = 42.42 % (`28 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Bulldozer(M:r2.p3) dés=(4,4)->col. 4 ; J2(M): Abatteuse(E:r3.p2) dés=(4,5)->col. 4 ; J3(E): Le Patron (4,2) ; J4(O): Abatteuse(H:r1.p3) dés=(2,6)->col. 2 ; J5(R): Abatteuse(O:r4.p4) dés=(4,1)->col. 1 ; J6(I): Bulldozer(R:r5.p2) dés=(2,4)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(G14#8), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p3), J4(O): Lisière(G6#6), J5(R): Lisière(G14#8), J6(I): Forêt(I:r6.p3) | J1(H): Lisière(G6#6), J2(M): Forêt(E:r3.p3), J3(E): Forêt(M:r2.p5), J4(O): Campement, J5(R): Forêt(M:r2.p5), J6(I): Campement | J1(H): Lisière(G6#6), J2(M): Forêt(E:r3.p3), J3(E): Forêt(M:r2.p5), J4(O): Campement, J5(R): Forêt(M:r2.p5), J6(I): Campement | 8 | 0 |
| `C1-Public` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(I:r6.p3) | J1(H): Forêt(E:r3.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(R:r5.p3) | J1(H): Forêt(R:r5.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(R:r5.p3) | 5 | 0 |
| `C2` | J1(H): Forêt(E:r3.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(H:r1.p3) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(R:r5.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p5), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(R:r5.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p5), J6(I): Forêt(M:r2.p5) | 5 | 0 |
| `B` | J1(H): Forêt(E:r3.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Rêve(col. 6), J5(R): Forêt(R:r5.p3), J6(I): Forêt(E:r3.p4) | J1(H): Forêt(H:r1.p3), J2(M): Campement, J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p5), J5(R): Forêt(M:r2.p5), J6(I): Campement | J1(H): Rêve(col. 6), J2(M): Campement, J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p5), J5(R): Forêt(M:r2.p5), J6(I): Campement | 6 | 0 |

#### Cas 2 — Limite du silence (friction incompressible) — `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin04_N5-HEMRI_r248` (`N5-HEMRI`, `rep=248`)
- **Survie finale sur ce même tirage** : `A` = 3.64 % (`2 arbres`) · `C1-Public` = 36.36 % (`20 arbres`) · `C2` = 25.45 % (`14 arbres`) · `B` = 52.73 % (`29 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Bulldozer(R:r4.p2) dés=(2,4)->col. 2 ; J2(E): Abatteuse(M:r3.p3) dés=(2,3)->col. 2 ; J3(M): Abatteuse(I:r5.p3) dés=(4,3)->col. 3 ; J4(R): Bulldozer(M:r3.p2) dés=(6,3)->col. 3 ; J5(I): Le Patron (1,1)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(G1#4), J2(E): Campement, J3(M): Lisière(G1#4), J4(R): Lisière(G14#6), J5(I): Lisière(G14#6) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(G8#3), J3(M): Forêt(H:r1.p3), J4(R): Campement, J5(I): Lisière(G8#3) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(G8#3), J3(M): Forêt(H:r1.p3), J4(R): Campement, J5(I): Lisière(G8#3) | 7 | 1 |
| `C1-Public` | J1(H): Forêt(M:r3.p4), J2(E): Rêve(col. 6), J3(M): Forêt(M:r3.p4), J4(R): Forêt(R:r4.p3), J5(I): Forêt(I:r5.p2) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Lisière(G14#6), J4(R): Forêt(I:r5.p2), J5(I): Forêt(I:r5.p3) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Lisière(G14#6), J4(R): Rêve(col. 6), J5(I): Forêt(I:r5.p3) | 2 | 0 |
| `C2` | J1(H): Forêt(R:r4.p3), J2(E): Rêve(col. 6), J3(M): Campement, J4(R): Campement, J5(I): Forêt(I:r5.p2) | J1(H): Forêt(M:r3.p4), J2(E): Forêt(M:r3.p4), J3(M): Forêt(I:r5.p2), J4(R): Forêt(I:r5.p3), J5(I): Forêt(I:r5.p3) | J1(H): Rêve(col. 6), J2(E): Forêt(M:r3.p4), J3(M): Forêt(I:r5.p2), J4(R): Forêt(I:r5.p3), J5(I): Forêt(I:r5.p3) | 6 | 1 |
| `B` | J1(H): Forêt(M:r3.p1), J2(E): Forêt(E:r2.p5), J3(M): Forêt(M:r3.p1), J4(R): Forêt(R:r4.p3), J5(I): Forêt(I:r5.p2) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Forêt(M:r3.p4), J4(R): Lisière(G14#6), J5(I): Forêt(M:r3.p4) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Forêt(M:r3.p4), J4(R): Lisière(G14#6), J5(I): Forêt(M:r3.p4) | 2 | 0 |
