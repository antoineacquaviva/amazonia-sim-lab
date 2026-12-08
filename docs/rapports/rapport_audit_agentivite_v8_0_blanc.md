# Rapport d'analyse — `audit_agentivite_v8_0_blanc`

- **Campagne** : `audit_agentivite_v8_0_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-08T19:00:13Z` | **Mode** : `4` | **Parties simulées** : `788`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_agentivite_v8_0_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_agentivite_v8_0_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.9 pts : 4J vs 6J).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N4-HORM à 38.6 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (52.3 pts : N4-HORM=38.6% vs N3-HIE=90.9%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.84 > 1.8).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : Moments sur rail unique fréquents (64.1 % > 55 %, 1.39 familles crédibles/décision).
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_M`) : Peuple Montagnes (M) : seulement 2.09 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_R`) : Peuple Rivières (R) : enfermé sur une seule voie dans 39.7 % des donnes.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_H`) : Peuple Humains (H) : seulement 2.18 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_E`) : Peuple Entités (E) : enfermé sur une seule voie dans 36.6 % des donnes.
- **🟠 VIGILANCE** (`PEUPLE_MONORAIL_I`) : Peuple Insectes (I) : enfermé sur une seule voie dans 38.1 % des donnes.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_O`) : Peuple Oiseau (O) : seulement 2.06 boussoles viables sur 7.
- **🟠 VIGILANCE** (`V73_EVEIL_ACTE1_A1`) : Assises à 1 Animal sauvage (a=1) : 5.6 % d'Éveil de la Forêt dès l'Acte 1 (Tours 1–4).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 75.5 % |
| Queue basse CVaR20 | 61.0 % |
| Fin Tour 8 | 25.5 % |
| Fin Sommeil (Rêves rang 1) | 54.2 % |
| Fin Éveil (Gardiens A+1) | 20.3 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 6.72 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 75.5 % | 72.4 % | -3.07 pts (`IC95 [-3.40, -2.74] pts`) |
| Queue basse CVaR20 | 61.0 % | 58.0 % | -2.93 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 6.72 tours | 8.00 tours | +1.28 tours |
| Gestes physiques / partie | 547.2 | 547.2 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `587` parties (`74.5 %` du total) — survie à la clôture `78.0 %` → survie au Tour 8 `73.9 %` (usure post-victoire `-4.12 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 11.48 (21.4 %) / 17.19 | 10.5 % | 1.23 / 6.49 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `0.69` · Rêves `0.46` · Nids `0.08`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`54.2 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 2.9 % · T6: 20.1 % · T7: 31.2 %
- **Éveil de la Forêt (`20.3 %`, Acte 1 `1.6 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 1.6 % · T5: 7.6 % · T6: 7.7 % · T7: 3.3 %
- **Fin normale Tour 8** : `25.5 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `72` parties)** : Éveil Acte 1 (`T1–T4`) = `5.56 %` · Éveil total = `50.0 %` · Survie moyenne = `77.5 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 28 | 69.4 % | 75.0 % | 0.0 % | 25.0 % | 3.57 % |
| `1` Peuple(s) onirique(s) | 240 | 71.8 % | 23.3 % | 61.2 % | 15.4 % | 1.67 % |
| `2` Peuple(s) onirique(s) | 520 | 77.6 % | 23.9 % | 53.9 % | 22.3 % | 1.54 % |
| Animaux sauvages `a=0` | 4 | 88.6 % | 75.0 % | 25.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 72 | 77.5 % | 30.6 % | 19.4 % | 50.0 % | 5.56 % |
| Animaux sauvages `a=2` | 288 | 74.9 % | 26.0 % | 50.4 % | 23.6 % | 2.08 % |
| Animaux sauvages `a=3` | 424 | 75.5 % | 23.8 % | 63.0 % | 13.2 % | 0.71 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 587 | `+2.23` | `+2.0` | 2.50 | 4.00 | 73.2 % | 18.1 % | 8.7 % |
| Sommeil du Patron | 427 | `+2.43` | `+2.0` | 2.48 | 3.00 | 76.1 % | 18.0 % | 5.8 % |
| Éveil de la Forêt | 160 | `+1.68` | `+1.0` | 2.49 | 3.00 | 65.6 % | 18.1 % | 16.2 % |
| Déclenchée au `T4` | 13 | `+3.77` | `+3.0` | 3.37 | 5.00 | 92.3 % | 7.7 % | 0.0 % |
| Déclenchée au `T5` | 83 | `+2.82` | `+3.0` | 2.91 | 4.00 | 75.9 % | 10.8 % | 13.2 % |
| Déclenchée au `T6` | 219 | `+2.92` | `+3.0` | 2.80 | 4.00 | 79.9 % | 11.0 % | 9.1 % |
| Déclenchée au `T7` | 272 | `+1.42` | `+1.0` | 1.71 | 2.00 | 66.2 % | 26.5 % | 7.3 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `7.07` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.33` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.63` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.28` · *La fumée du cigare (Rêves)* `0.26` · *Nids* `0.09` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `0.62` (survie `74.2 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.70` (survie `66.0 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 788 | 75.5 % | 61.0 % | 25.5 % | 54.2 % | 20.3 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 80 | 73.8 % | 54.0 % | 46.2 % | 20.0 % | 33.8 % | 0.0 % |
| 4J | 180 | 71.4 % | 54.0 % | 37.8 % | 42.2 % | 20.0 % | 0.0 % |
| 5J | 288 | 75.4 % | 63.2 % | 21.5 % | 61.1 % | 17.4 % | 0.0 % |
| 6J | 240 | 79.3 % | 70.5 % | 14.2 % | 66.2 % | 19.6 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HORM` | `N4-HMRO` | 2 | 38.6 % | 50.0 % | 0.0 % | 0.0 % |
| `N4-HROM` | `N4-HMRO` | 2 | 44.3 % | 50.0 % | 0.0 % | 0.0 % |
| `N4-HMOR` | `N4-HMRO` | 2 | 47.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 2 | 51.5 % | 0.0 % | 50.0 % | 0.0 % |
| `N4-MIRO` | `N4-MROI` | 2 | 55.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOR` | `N3-ERO` | 2 | 56.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EORMI` | `N5-EMROI` | 2 | 56.4 % | 100.0 % | 0.0 % | 0.0 % |
| `N4-HOMR` | `N4-HMRO` | 2 | 56.8 % | 50.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HIE` | `N3-HEI` | 2 | 90.9 % | 50.0 % | 0.0 % | 0.0 % |
| `N5-HIMOE` | `N5-HEMOI` | 2 | 89.1 % | 100.0 % | 0.0 % | 0.0 % |
| `N6-HOREMI` | `N6-HEMROI` | 2 | 87.9 % | 100.0 % | 0.0 % | 0.0 % |
| `N6-HIRMEO` | `N6-HEMROI` | 2 | 87.9 % | 100.0 % | 0.0 % | 0.0 % |
| `N6-HIREMO` | `N6-HEMROI` | 2 | 87.9 % | 50.0 % | 50.0 % | 0.0 % |
| `N5-HIROE` | `N5-HEROI` | 2 | 87.3 % | 0.0 % | 100.0 % | 0.0 % |
| `N6-HRMEOI` | `N6-HEMROI` | 2 | 87.1 % | 0.0 % | 100.0 % | 0.0 % |
| `N6-HMRIEO` | `N6-HEMROI` | 2 | 87.1 % | 100.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 8128 | `ENRACINER_GARDIEN` | 31.2 % | 0.94 | OK |
| `chaman_2_1` | 5120 | `CHANT` | 50.1 % | 1.00 | OK |
| `choix_case_gardien_3_1` | 614 | `CASE_3` | 47.9 % | 0.78 | OK |
| `eclosion_nid_4_3a` | 8985 | `ADJACENT` | 68.5 % | 0.75 | OK |
| `mammifere_duel_2` | 5040 | `PASSER` | 65.0 % | 0.93 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 2181 | `ANCRAGE_346` | 62.5 % | 0.95 | OK |
| `oiseau_vigie_1_3` | 5120 | `RAYON_ALLIE` | 81.7 % | 0.69 | OK |
| `reve_inhalation_4_4` | 3541 | `INHALER` | 53.0 % | 1.00 | OK |
| `sabotage_cible_4_2` | 2926 | `ABATTEUSE` | 52.5 % | 1.00 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_audit_agentivite_v8_0_blanc.jsonl` (10 parties, 715 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `twin_R_temoin` | `B2_TEMOIN` | `BASE` | `N5-HMOER` | `SOMMEIL` | 7 | 74.6 % | 78 |
| `twin_R_reves_sommeil` | `B2+REVES_SOMMEIL` | `BASE` | `N5-HMOER` | `TOUR_8` | 8 | 65.5 % | 85 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N5-HIEOM` | `SOMMEIL` | 7 | 78.2 % | 72 |
| `twin_O_parade_terrain` | `B2+PARADE_TERRAIN` | `BASE` | `N5-HIEOM` | `EVEIL` | 5 | 78.2 % | 53 |
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N5-ERMOI` | `SOMMEIL` | 7 | 65.5 % | 72 |
| `twin_E_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N5-ERMOI` | `TOUR_8` | 7 | 72.7 % | 72 |
| `twin_I_temoin` | `B2_TEMOIN` | `BASE` | `N5-EIOMR` | `TOUR_8` | 8 | 67.3 % | 83 |
| `twin_I_parade_terrain` | `B2+PARADE_TERRAIN` | `BASE` | `N5-EIOMR` | `SOMMEIL` | 7 | 74.6 % | 73 |
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N4-HOEM` | `SOMMEIL` | 7 | 84.1 % | 57 |
| `twin_E_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N4-HOEM` | `TOUR_8` | 8 | 81.8 % | 70 |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `1576` sur `394` assises (`11820` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.39** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **30.4 %** | Moments sur rail unique : **64.1 %** | Choix cosmétiques : **2.5 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **2.22** orientations viables (`±0.08` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **33.5 %** | Sièges monorail (`1` voie) : **40.4 %** | Renouvellement des tuiles (Jaccard) : **10.5 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **86.6 %** des donnes (`±2.06 pts` IC95 ; vers Sommeil : **74.2 %**, vers Éveil : **61.5 %**) | Amplitude de bascule des canaux défensifs : **27.5 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+9.31 pts** (`±0.54 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **3.00 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 2064 | 4.12 | 3.98 | **1.49** | 35.4 % | 58.8 % |
| Étape 2.1 — Pose du 1er Défenseur | 12414 | 13.35 | 3.79 | **1.43** | 31.9 % | 68.1 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 15726 | 22.86 | 3.56 | **1.41** | 27.9 % | 64.2 % |
| Étape 3.1 — Construction & Dépôt | 1609 | 3.34 | 2.00 | **1.62** | 61.6 % | 38.4 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 4104 | 3.36 | 2.14 | **1.23** | 21.7 % | 70.1 % |
| Étape 4 — Nids & déploiement d'Insectes | 8772 | 4.17 | 2.15 | **1.37** | 35.9 % | 50.7 % |
| Étape 5 — Attaques & Piège d'accalmie | 139 | 2.01 | 2.01 | **1.50** | 49.6 % | 50.4 % |
| Étape 6 — Ménage & Repousse | 3075 | 2.65 | 2.22 | **1.13** | 13.5 % | 86.5 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 277 | 1.33 | **2.09** | 43.3 % | 10.6 % | 28.3 pts | 82.7 % | +8.90 pts |
| **Rivières** (`R`) | 277 | 1.53 | **2.25** | 39.7 % | 10.8 % | 28.6 pts | 85.2 % | +9.99 pts |
| **Humains** (`H`) | 236 | 1.31 | **2.18** | 36.0 % | 10.9 % | 26.0 pts | 85.2 % | +9.19 pts |
| **Entités** (`E`) | 257 | 1.42 | **2.40** | 36.6 % | 8.6 % | 26.1 pts | 86.4 % | +8.74 pts |
| **Insectes** (`I`) | 273 | 1.42 | **2.30** | 38.1 % | 10.0 % | 26.8 pts | 91.2 % | +9.51 pts |
| **Oiseau** (`O`) | 256 | 1.31 | **2.06** | 48.0 % | 12.0 % | 28.9 pts | 89.1 % | +9.47 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **74.8 %** | 30.4 % | 34.5 % | 45.7 % | 19.8 % | 15.1 % | 4.9 % | 11.3 % | 37.0 % | 15.0 % | 16.7 % | 4.4/4.9/1.6 |
| Parade & tenue de terrain | **74.3 %** | 29.5 % | 38.1 % | 41.4 % | 20.6 % | 17.5 % | 5.1 % | 10.9 % | 35.3 % | 14.3 % | 16.9 % | 4.2/4.9/1.6 |
| Pièges & embuscade | **74.7 %** | 29.8 % | 36.5 % | 43.4 % | 20.1 % | 15.9 % | 5.0 % | 11.0 % | 36.1 % | 14.9 % | 17.0 % | 4.3/4.9/1.6 |
| Sabotage & refroidissement | **76.8 %** | 46.1 % | 39.6 % | 39.3 % | 21.1 % | 13.4 % | 3.5 % | 23.3 % | 30.4 % | 15.1 % | 14.3 % | 4.5/4.9/1.6 |
| Rêves & Sommeil | **74.9 %** | 31.5 % | 34.3 % | 46.4 % | 19.3 % | 14.9 % | 4.7 % | 11.4 % | 37.2 % | 15.2 % | 16.6 % | 4.4/4.8/1.6 |
| Gardiens & Éveil | **73.6 %** | 25.9 % | 35.9 % | 38.1 % | 26.0 % | 15.2 % | 4.9 % | 11.4 % | 35.4 % | 15.8 % | 17.3 % | 4.5/5.0/1.6 |
| Repousse & Essaim | **74.3 %** | 28.2 % | 33.4 % | 42.3 % | 24.4 % | 14.7 % | 4.9 % | 11.2 % | 36.3 % | 15.7 % | 17.2 % | 4.5/5.0/1.6 |
| Référence passive (sans anticipation) | **72.6 %** | — | 36.7 % | 48.3 % | 15.0 % | 17.3 % | 4.1 % | 11.2 % | 35.5 % | 15.5 % | 16.4 % | 4.3/4.9/1.6 |
