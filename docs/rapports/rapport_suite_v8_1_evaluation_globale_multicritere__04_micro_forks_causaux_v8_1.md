# Rapport d'analyse — `suite_v8_1_evaluation_globale_multicritere__04_micro_forks_causaux_v8_1`

- **Campagne** : `suite_v8_1_evaluation_globale_multicritere__04_micro_forks_causaux_v8_1` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:46:11Z` | **Mode** : `4` | **Parties simulées** : `788`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_suite_v8_1_evaluation_globale_multicritere__04_micro_forks_causaux_v8_1.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.6 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 10.9 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (17.0 pts : 3J=14.1% vs 6J=31.2%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HOI à 0.0 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (50.9 pts : N3-HOI=0.0% vs N5-EIORM=50.9%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.74 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 25.6 % |
| Queue basse CVaR20 | 10.9 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 25.6 % | 25.6 % | +0.00 pts (`IC95 [+0.00, +0.00] pts`) |
| Queue basse CVaR20 | 10.9 % | 10.9 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.5 % | 0.51 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 693.1 | 693.1 | +0.0 |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.62 (73.9 %) / 39.62 | 0.0 % | 1.57 / 1.57 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.34` · Rêves `0.00` · Nids `0.23`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.5 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `72` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `18.5 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 28 | 21.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 240 | 21.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 520 | 27.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 4 | 22.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 72 | 18.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 288 | 23.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 424 | 28.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.19` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.10` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.32` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.34` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.27` (survie `22.1 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.78` (survie `21.2 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 788 | 25.6 % | 10.9 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 80 | 14.1 % | 2.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 4J | 180 | 21.8 % | 10.2 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 288 | 26.5 % | 12.9 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 240 | 31.2 % | 21.2 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HOI` | `N3-HOI` | 2 | 0.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOE` | `N3-HEO` | 2 | 4.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 2 | 4.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MOR` | `N3-MRO` | 2 | 4.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HROMI` | `N5-HMROI` | 2 | 5.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HIR` | `N3-HRI` | 2 | 6.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRI` | `N3-HRI` | 2 | 6.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MRO` | `N3-MRO` | 2 | 6.1 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N5-EIORM` | `N5-EMROI` | 2 | 50.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HERMIO` | `N6-HEMROI` | 2 | 49.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HOEIM` | `N5-HEMOI` | 2 | 48.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HROIEM` | `N6-HEMROI` | 2 | 45.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEORI` | `N5-HEROI` | 2 | 44.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIERMO` | `N6-HEMROI` | 2 | 43.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEIMO` | `N5-HEMOI` | 2 | 43.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMIORE` | `N6-HEMROI` | 2 | 43.2 % | 0.0 % | 0.0 % | 0.0 % |

## 6. Micro-forks causaux `v6.4` (appariés CRN)

| Mécanique / Décision | Ancres | ΔV moyen (survie) | ±IC95 | Écart-type |
|---|---:|---:|---:|---:|
| `2_1_b2_vs_b0` | 788 | +1.17 pts | ±0.24 pts | 3.5 % |
| `2_1_reve` | 705 | +0.29 pts | ±0.24 pts | 3.2 % |
| `2_2_negociation` | 788 | -0.01 pts | ±0.14 pts | 2.0 % |
| `alteration` | 640 | +1.41 pts | ±0.22 pts | 2.9 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 4570 | `POSER_CROC` | 34.0 % | 0.90 | OK |
| `choix_case_gardien_3_1` | 412 | `CASE_3` | 53.4 % | 0.75 | OK |
| `eclosion_nid_4_3a` | 9453 | `ADJACENT` | 83.3 % | 0.51 | OK |
| `mammifere_duel_2` | 7855 | `PASSER` | 71.7 % | 0.86 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 2252 | `ANCRAGE_346` | 60.8 % | 0.97 | OK |
| `oiseau_vigie_1_3` | 5112 | `RAYON_ALLIE` | 79.4 % | 0.73 | OK |
| `sabotage_cible_4_2` | 664 | `ABATTEUSE` | 57.2 % | 0.98 | OK |
