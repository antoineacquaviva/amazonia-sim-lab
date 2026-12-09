# Rapport d'analyse — `suite_v8_1_evaluation_globale_multicritere__03_agentivite_7_boussoles_jumelles`

- **Campagne** : `suite_v8_1_evaluation_globale_multicritere__03_agentivite_7_boussoles_jumelles` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:38:06Z` | **Mode** : `4` | **Parties simulées** : `3 152`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__03_agentivite_7_boussoles_jumelles.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_suite_v8_1_evaluation_globale_multicritere__03_agentivite_7_boussoles_jumelles.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.2 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 10.4 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (13.9 pts : 3J=16.4% vs 6J=30.3%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HMO à 8.7 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (34.8 pts : N3-HMO=8.7% vs N6-HIEROM=43.6%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.74 > 1.8).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : Moments sur rail unique fréquents (67.5 % > 55 %, 1.37 familles crédibles/décision).
- **🟠 VIGILANCE** (`FINS_PEU_ORIENTABLES`) : Faible orientabilité individuelle des fins (0.2 % < 10 % à dés identiques).
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_M`) : Peuple Montagnes (M) : seulement 1.46 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_R`) : Peuple Rivières (R) : seulement 1.43 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_H`) : Peuple Humains (H) : seulement 1.64 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_E`) : Peuple Entités (E) : seulement 1.42 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_I`) : Peuple Insectes (I) : seulement 1.42 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_O`) : Peuple Oiseau (O) : seulement 1.41 boussoles viables sur 7.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 25.2 % |
| Queue basse CVaR20 | 10.4 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 25.2 % | 25.2 % | -0.01 pts (`IC95 [-0.02, +0.01] pts`) |
| Queue basse CVaR20 | 10.4 % | 10.4 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.5 % | 0.48 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 692.2 | 692.2 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `1` parties (`0.0 %` du total) — survie à la clôture `61.8 %` → survie au Tour 8 `38.2 %` (usure post-victoire `-23.64 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.79 (74.2 %) / 39.79 | 0.0 % | 1.62 / 1.62 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.36` · Rêves `0.00` · Nids `0.26`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.5 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `288` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `18.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 112 | 21.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 960 | 22.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 2080 | 26.8 % | 100.0 % | 0.0 % | 0.1 % | 0.00 % |
| Animaux sauvages `a=0` | 16 | 20.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 288 | 18.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 1152 | 22.6 % | 99.9 % | 0.0 % | 0.1 % | 0.00 % |
| Animaux sauvages `a=3` | 1696 | 28.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 1 | `+13.00` | `+13.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Éveil de la Forêt | 1 | `+13.00` | `+13.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T6` | 1 | `+13.00` | `+13.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `3.00` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.09` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.05` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.44` · *Nids* `0.33` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.14` (survie `20.5 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.84` (survie `19.1 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 3152 | 25.2 % | 10.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 320 | 16.4 % | 3.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 4J | 720 | 20.1 % | 7.6 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 1152 | 26.5 % | 14.0 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |
| 6J | 960 | 30.3 % | 19.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HMO` | `N3-HMO` | 8 | 8.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 8 | 9.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRE` | `N3-HER` | 8 | 10.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HROE` | `N4-HERO` | 8 | 10.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MOR` | `N3-MRO` | 8 | 11.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 8 | 11.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOI` | `N3-EOI` | 8 | 11.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEO` | `N3-HEO` | 8 | 12.1 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HIEROM` | `N6-HEMROI` | 8 | 43.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HROMEI` | `N6-HEMROI` | 8 | 37.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EROMI` | `N5-EMROI` | 8 | 36.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEIROM` | `N6-HEMROI` | 8 | 36.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIRMOE` | `N6-HEMROI` | 8 | 36.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HRMOIE` | `N6-HEMROI` | 8 | 36.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EMORI` | `N5-EMROI` | 8 | 36.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HREIOM` | `N6-HEMROI` | 8 | 35.8 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 18586 | `POSER_CROC` | 32.8 % | 0.91 | OK |
| `choix_case_gardien_3_1` | 1651 | `CASE_3` | 53.4 % | 0.75 | OK |
| `eclosion_nid_4_3a` | 37788 | `ADJACENT` | 82.7 % | 0.53 | OK |
| `mammifere_duel_2` | 30893 | `PASSER` | 72.3 % | 0.85 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 9170 | `ANCRAGE_346` | 58.9 % | 0.98 | OK |
| `oiseau_vigie_1_3` | 20445 | `RAYON_ALLIE` | 79.3 % | 0.73 | OK |
| `sabotage_cible_4_2` | 2825 | `ABATTEUSE` | 57.4 % | 0.98 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__03_agentivite_7_boussoles_jumelles.jsonl` (12 parties, 759 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `twin_M_temoin` | `B2_TEMOIN` | `BASE` | `N4-HIRM` | `TOUR_8` | 8 | 22.7 % | 81 |
| `twin_M_gardiens_eveil` | `B2+GARDIENS_EVEIL` | `BASE` | `N4-HIRM` | `EVEIL` | 6 | 43.2 % | 58 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N4-HMOR` | `TOUR_8` | 8 | 11.4 % | 83 |
| `twin_O_gardiens_eveil` | `B2+GARDIENS_EVEIL` | `BASE` | `N4-HMOR` | `EVEIL` | 7 | 50.0 % | 63 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N3-HOI` | `TOUR_8` | 8 | 9.1 % | 58 |
| `twin_O_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N3-HOI` | `EVEIL` | 6 | 51.5 % | 39 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N5-HMEOI` | `TOUR_8` | 8 | 43.6 % | 94 |
| `twin_O_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N5-HMEOI` | `EVEIL` | 7 | 56.4 % | 73 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N3-ROI` | `TOUR_8` | 8 | 6.1 % | 55 |
| `twin_O_gardiens_eveil` | `B2+GARDIENS_EVEIL` | `BASE` | `N3-ROI` | `EVEIL` | 5 | 66.7 % | 32 |
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N4-EIOR` | `TOUR_8` | 8 | 20.4 % | 68 |
| `twin_E_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N4-EIOR` | `EVEIL` | 6 | 68.2 % | 55 |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `15360` sur `394` assises (`110672` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.37** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **26.7 %** | Moments sur rail unique : **67.5 %** | Choix cosmétiques : **1.8 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **1.46** orientations viables (`±0.02` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **11.2 %** | Sièges monorail (`1` voie) : **71.5 %** | Renouvellement des tuiles (Jaccard) : **39.9 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **0.2 %** des donnes (`±0.13 pts` IC95 ; vers Sommeil : **0.0 %**, vers Éveil : **0.2 %**) | Amplitude de bascule des canaux défensifs : **30.0 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+17.03 pts** (`±0.26 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **7.91 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 23248 | 3.76 | 3.75 | **1.55** | 44.0 % | 55.5 % |
| Étape 2.1 — Pose du 1er Défenseur | 122866 | 13.49 | 4.49 | **1.52** | 32.3 % | 67.7 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 208333 | 20.31 | 3.83 | **1.29** | 19.2 % | 74.5 % |
| Étape 3.1 — Construction & Dépôt | 13235 | 3.63 | 1.99 | **1.52** | 52.0 % | 47.4 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 4654 | 3.67 | 1.46 | **1.08** | 8.0 % | 77.9 % |
| Étape 4 — Nids & déploiement d'Insectes | 86102 | 3.96 | 2.43 | **1.34** | 32.5 % | 49.0 % |
| Étape 5 — Attaques & Piège d'accalmie | 2021 | 2.61 | 2.61 | **1.31** | 31.3 % | 68.7 % |
| Étape 6 — Ménage & Repousse | 18428 | 2.32 | 2.12 | **1.11** | 10.7 % | 89.3 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 2560 | 1.27 | **1.46** | 70.3 % | 41.4 % | 31.5 pts | 0.2 % | +17.68 pts |
| **Rivières** (`R`) | 2560 | 1.50 | **1.43** | 73.2 % | 40.1 % | 31.5 pts | 0.2 % | +18.09 pts |
| **Humains** (`H`) | 2560 | 1.32 | **1.64** | 66.1 % | 36.1 % | 27.2 pts | 0.2 % | +13.97 pts |
| **Entités** (`E`) | 2560 | 1.50 | **1.42** | 73.1 % | 40.6 % | 30.4 pts | 0.2 % | +18.52 pts |
| **Insectes** (`I`) | 2560 | 1.36 | **1.42** | 72.9 % | 38.7 % | 27.9 pts | 0.3 % | +17.32 pts |
| **Oiseau** (`O`) | 2560 | 1.33 | **1.41** | 73.1 % | 42.3 % | 31.5 pts | 0.3 % | +16.57 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **25.6 %** | 15.0 % | 100.0 % | 0.0 % | 0.1 % | 51.3 % | 12.1 % | 3.5 % | 4.9 % | 1.7 % | 26.6 % | 1.9/2.6/1.1 |
| Parade & tenue de terrain | **25.1 %** | 13.6 % | 100.0 % | 0.0 % | 0.0 % | 53.3 % | 12.4 % | 2.6 % | 3.5 % | 1.6 % | 26.6 % | 1.5/2.4/1.1 |
| Pièges & embuscade | **25.3 %** | 13.8 % | 100.0 % | 0.0 % | 0.0 % | 52.0 % | 12.8 % | 2.8 % | 4.1 % | 1.6 % | 26.7 % | 1.7/2.5/1.1 |
| Sabotage & refroidissement | **36.4 %** | 72.3 % | 99.9 % | 0.0 % | 0.1 % | 39.4 % | 9.8 % | 21.0 % | 5.4 % | 2.4 % | 22.0 % | 2.8/2.8/1.4 |
| Rêves & Sommeil | **24.7 %** | 12.2 % | 100.0 % | 0.0 % | 0.0 % | 50.8 % | 12.3 % | 3.6 % | 4.7 % | 1.6 % | 26.9 % | 1.9/2.9/1.1 |
| Gardiens & Éveil | **23.4 %** | 10.3 % | 100.0 % | 0.0 % | 0.1 % | 51.2 % | 11.5 % | 3.0 % | 4.8 % | 2.1 % | 27.4 % | 3.5/2.6/1.1 |
| Repousse & Essaim | **23.2 %** | 9.1 % | 100.0 % | 0.0 % | 0.0 % | 51.0 % | 12.2 % | 3.1 % | 4.3 % | 2.0 % | 27.4 % | 2.6/2.8/1.1 |
| Référence passive (sans anticipation) | **22.2 %** | — | 100.0 % | 0.0 % | 0.0 % | 54.5 % | 11.4 % | 2.6 % | 3.1 % | 1.8 % | 26.5 % | 1.8/2.4/1.1 |
