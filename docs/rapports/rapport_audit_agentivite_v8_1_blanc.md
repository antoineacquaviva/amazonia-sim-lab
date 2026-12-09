# Rapport d'analyse — `audit_agentivite_v8_1_blanc`

- **Campagne** : `audit_agentivite_v8_1_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T01:36:16Z` | **Mode** : `4` | **Parties simulées** : `394`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_agentivite_v8_1_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_agentivite_v8_1_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.4 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 11.4 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (13.2 pts : 3J=17.5% vs 6J=30.7%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N4-HEMO à 2.3 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (50.8 pts : N4-HEMO=2.3% vs N6-HRMEOI=53.0%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.74 > 1.8).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : Moments sur rail unique fréquents (66.4 % > 55 %, 1.38 familles crédibles/décision).
- **🟠 VIGILANCE** (`FINS_PEU_ORIENTABLES`) : Faible orientabilité individuelle des fins (0.2 % < 10 % à dés identiques).
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_M`) : Peuple Montagnes (M) : seulement 1.45 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_R`) : Peuple Rivières (R) : seulement 1.37 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_H`) : Peuple Humains (H) : seulement 1.59 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_E`) : Peuple Entités (E) : seulement 1.31 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_I`) : Peuple Insectes (I) : seulement 1.47 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_O`) : Peuple Oiseau (O) : seulement 1.44 boussoles viables sur 7.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 25.4 % |
| Queue basse CVaR20 | 11.4 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 25.4 % | 25.4 % | +0.00 pts (`IC95 [+0.00, +0.00] pts`) |
| Queue basse CVaR20 | 11.4 % | 11.4 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 692.8 | 692.8 | +0.0 |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.57 (73.8 %) / 39.57 | 0.0 % | 1.58 / 1.58 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.36` · Rêves `0.00` · Nids `0.23`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `36` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `19.8 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 14 | 19.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 120 | 23.4 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 260 | 26.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 2 | 30.3 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 36 | 19.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 144 | 21.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 212 | 28.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.07` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.12` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.31` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.36` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.07` (survie `20.3 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.80` (survie `19.2 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 394 | 25.4 % | 11.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 40 | 17.5 % | 5.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 4J | 90 | 20.0 % | 8.6 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 144 | 26.6 % | 14.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 120 | 30.7 % | 20.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HEMO` | `N4-HEMO` | 1 | 2.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HOER` | `N4-HERO` | 1 | 2.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EIR` | `N3-ERI` | 1 | 3.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 1 | 3.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 1 | 3.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MRI` | `N3-MRI` | 1 | 3.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-EMIO` | `N4-EMOI` | 1 | 4.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HIEOR` | `N5-HEROI` | 1 | 5.5 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HRMEOI` | `N6-HEMROI` | 1 | 53.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEMOR` | `N6-HEMROI` | 1 | 51.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-ERMI` | `N4-EMRI` | 1 | 47.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEOMR` | `N6-HEMROI` | 1 | 47.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIMORE` | `N6-HEMROI` | 1 | 45.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEIOMR` | `N6-HEMROI` | 1 | 45.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EIOMR` | `N5-EMROI` | 1 | 45.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EIMRO` | `N5-EMROI` | 1 | 45.5 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 2321 | `POSER_CROC` | 32.4 % | 0.91 | OK |
| `choix_case_gardien_3_1` | 222 | `CASE_3` | 55.4 % | 0.73 | OK |
| `eclosion_nid_4_3a` | 4752 | `ADJACENT` | 83.0 % | 0.52 | OK |
| `mammifere_duel_2` | 3783 | `PASSER` | 72.6 % | 0.85 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 1216 | `ANCRAGE_346` | 61.0 % | 0.96 | OK |
| `oiseau_vigie_1_3` | 2559 | `RAYON_ALLIE` | 78.3 % | 0.75 | OK |
| `sabotage_cible_4_2` | 351 | `ABATTEUSE` | 59.8 % | 0.97 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_audit_agentivite_v8_1_blanc.jsonl` (10 parties, 643 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `twin_R_temoin` | `B2_TEMOIN` | `BASE` | `N4-EOMR` | `TOUR_8` | 8 | 22.7 % | 70 |
| `twin_R_repousse_essaim` | `B2+REPOUSSE_ESSAIM` | `BASE` | `N4-EOMR` | `TOUR_8` | 8 | 15.9 % | 68 |
| `twin_R_temoin` | `B2_TEMOIN` | `BASE` | `N4-EORM` | `TOUR_8` | 8 | 4.5 % | 71 |
| `twin_R_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N4-EORM` | `TOUR_8` | 8 | 15.9 % | 66 |
| `twin_M_temoin` | `B2_TEMOIN` | `BASE` | `N4-EIMR` | `TOUR_8` | 8 | 25.0 % | 69 |
| `twin_M_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N4-EIMR` | `EVEIL` | 7 | 56.8 % | 63 |
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N4-HMOE` | `TOUR_8` | 8 | 18.2 % | 71 |
| `twin_E_parade_terrain` | `B2+PARADE_TERRAIN` | `BASE` | `N4-HMOE` | `TOUR_8` | 8 | 22.7 % | 70 |
| `twin_H_temoin` | `B2_TEMOIN` | `BASE` | `N3-HOE` | `TOUR_8` | 8 | 15.2 % | 58 |
| `twin_H_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N3-HOE` | `EVEIL` | 6 | 60.6 % | 37 |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `788` sur `394` assises (`5910` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.38** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **27.5 %** | Moments sur rail unique : **66.4 %** | Choix cosmétiques : **1.7 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **1.44** orientations viables (`±0.06` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **11.3 %** | Sièges monorail (`1` voie) : **71.8 %** | Renouvellement des tuiles (Jaccard) : **40.1 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **0.2 %** des donnes (`±0.35 pts` IC95 ; vers Sommeil : **0.0 %**, vers Éveil : **0.2 %**) | Amplitude de bascule des canaux défensifs : **31.0 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+16.90 pts** (`±0.73 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **7.70 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 1308 | 3.62 | 3.61 | **1.54** | 43.6 % | 55.7 % |
| Étape 2.1 — Pose du 1er Défenseur | 6304 | 12.64 | 4.43 | **1.54** | 34.2 % | 65.8 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 10699 | 19.46 | 3.76 | **1.30** | 20.1 % | 73.2 % |
| Étape 3.1 — Construction & Dépôt | 684 | 3.64 | 1.99 | **1.51** | 50.9 % | 48.4 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 265 | 3.72 | 1.38 | **1.05** | 3.8 % | 87.0 % |
| Étape 4 — Nids & déploiement d'Insectes | 4476 | 3.97 | 2.47 | **1.34** | 32.6 % | 48.9 % |
| Étape 5 — Attaques & Piège d'accalmie | 129 | 2.66 | 2.66 | **1.30** | 30.2 % | 69.8 % |
| Étape 6 — Ménage & Repousse | 979 | 2.30 | 2.11 | **1.11** | 10.8 % | 89.2 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 130 | 1.30 | **1.45** | 71.5 % | 43.2 % | 31.8 pts | 0.8 % | +17.45 pts |
| **Rivières** (`R`) | 139 | 1.50 | **1.37** | 74.8 % | 40.5 % | 32.6 pts | 0.0 % | +18.14 pts |
| **Humains** (`H`) | 106 | 1.33 | **1.59** | 67.9 % | 36.1 % | 29.4 pts | 0.9 % | +13.78 pts |
| **Entités** (`E`) | 131 | 1.51 | **1.31** | 78.6 % | 41.6 % | 30.4 pts | 0.0 % | +18.72 pts |
| **Insectes** (`I`) | 131 | 1.36 | **1.47** | 67.9 % | 38.0 % | 28.9 pts | 0.0 % | +16.95 pts |
| **Oiseau** (`O`) | 151 | 1.35 | **1.44** | 69.5 % | 40.5 % | 32.2 pts | 0.0 % | +15.86 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **24.6 %** | 13.3 % | 100.0 % | 0.0 % | 0.0 % | 51.2 % | 11.8 % | 4.0 % | 4.8 % | 1.5 % | 26.7 % | 1.8/2.7/1.1 |
| Parade & tenue de terrain | **24.3 %** | 13.3 % | 100.0 % | 0.0 % | 0.0 % | 54.1 % | 11.8 % | 2.8 % | 3.3 % | 1.5 % | 26.5 % | 1.5/2.3/1.0 |
| Pièges & embuscade | **24.8 %** | 16.2 % | 100.0 % | 0.0 % | 0.0 % | 52.2 % | 12.6 % | 3.3 % | 4.1 % | 1.6 % | 26.3 % | 1.6/2.5/1.1 |
| Sabotage & refroidissement | **35.4 %** | 70.9 % | 99.8 % | 0.0 % | 0.2 % | 39.4 % | 9.6 % | 21.9 % | 5.1 % | 2.5 % | 21.6 % | 2.8/2.7/1.4 |
| Rêves & Sommeil | **24.0 %** | 12.1 % | 100.0 % | 0.0 % | 0.0 % | 51.4 % | 11.8 % | 4.0 % | 4.7 % | 1.6 % | 26.4 % | 1.9/2.8/1.0 |
| Gardiens & Éveil | **22.6 %** | 8.6 % | 100.0 % | 0.0 % | 0.0 % | 51.7 % | 11.2 % | 3.1 % | 5.1 % | 2.1 % | 26.9 % | 3.4/2.6/1.0 |
| Repousse & Essaim | **22.0 %** | 9.0 % | 100.0 % | 0.0 % | 0.0 % | 51.2 % | 11.8 % | 3.3 % | 4.4 % | 1.8 % | 27.5 % | 2.5/2.8/1.0 |
| Référence passive (sans anticipation) | **21.4 %** | — | 100.0 % | 0.0 % | 0.0 % | 55.1 % | 10.9 % | 3.1 % | 3.0 % | 1.8 % | 26.1 % | 1.8/2.3/1.0 |
