# Dossier d'Analyse IA — Campagne `campagne_v8_1_audit_simplicite_legerete` (`V8.1`)

## Pièces jointes recommandées pour l'IA analyste
- **`docs/sources_v8/regles_coeur_v8_1.md`** (règles complètes du Cœur V8.1)
- **`docs/sources_v8/referentiel_evaluation_v8_1.md`** (critères d'évaluation & cibles V8.1)
- **`DONNEES_COMPLETES_campagne_v8_1_audit_simplicite_legerete.json`** (100 % des données brutes agrégées non tronquées de cette campagne)

## 1. Objectif & Protocole de la campagne
- **Identifiant** : `campagne_v8_1_audit_simplicite_legerete`
- **Description** : Campagne #2 (VM Google Cloud) — Audit Simplicité & Légèreté V8.1 sur les 394 assises orientées : charge par étape, matrice 18 règles (fréquence, gestes, entropie, dilemmes, rails, rollouts, 4 quadrants) et 16 ablations/simplifications causales appariées CRN.
- **Généré (UTC)** : `2026-12-09T10:07:10Z`
- **Socle de règles** : `V8_1` (`8.1.0`)
- **Châssis & Tuiles** : `P5_12233` (`1-2-2-3-3`, Bulldozer P2 / Abatteuse P3), `Mode 4 ALL_NEUTRE` (icônes et Repousses conservées, zéro texte recto).
- **Plan statistique** : `394` assises orientées (`197` paires chirales 3J–6J), Double Horizon (Édité vs Tour 8), appariement strict CRN et IC 95 % groupés par assise.

## 2. Questions d'analyse attendues
1. Dresse d'abord une synthèse décisionnelle en français naturel de jeu de société (avec intervalles de confiance à 95 % et distinction Horizon Édité vs Horizon Tour 8) en croisant ces résultats avec les règles V8.1 jointes.
2. Charge ergonomique par étape : quelles étapes (1 à 6) concentrent le plus de gestes physiques et de micro-décisions par partie ?
3. Arbitrage complexité vs richesse des 18 règles : identifie les règles situées en `Q2_CANDIDAT_SIMPLIFICATION` (fréquentes mais lourdes / à faible taux de vrais dilemmes ou faible enjeu rollout) à alléger en priorité, et les règles en `Q4_CANDIDAT_SUPPRESSION_OU_FUSION` (rares et peu structurantes) à supprimer ou fusionner.
4. Contrefactuels causaux CRN (`S01..S16`) : quelles ablations/simplifications économisent le plus de gestes physiques et de décisions tout en laissant intacts (ou en améliorant) la survie éditée, le pire quintile et l'équilibre des fins ?

## 3. Dictionnaire rapide des métriques & bots
### `horizons_de_partie`
- **`ratio_arbres / mean_ed_pct (Horizon Édité)`** : Pourcentage moyen d'Arbres survivants à la fin réelle de la partie (incluant les victoires anticipées T1–T7 par Sommeil du Patron ou Éveil de la Forêt).
- **`t8h / mean_t8_pct (Horizon Tour 8)`** : Pourcentage d'Arbres survivants en prolongeant la partie jusqu'au Tour 8 inclus (indicateur structurel continu sur la résistance mécanique de la piste).
- **`cvar20_ratio`** : Moyenne exacte des 20 % pires parties (Conditional Value at Risk 20 %) mesurant la robustesse dans les configurations défavorables.
- **`collapse_0_pct / pct_effondrement`** : Pourcentage de parties se terminant avec 0 Arbre debout (défaite totale de la table).
- **`fins_partie`** : Répartition entre fin au Bilan du Tour 8 (`pct_tour_8`), Sommeil du Patron (`pct_reve_rang_1` / victoires oniriques T1–T7) et Éveil de la Forêt (`pct_reveil_gardiens`).

### `protocole_statistique`
- **`394_assises_orientees`** : Ensemble exhaustif des 197 compositions chirales légales de 3 à 6 joueurs orientées selon les deux sens horaires/antihoraires d'influence de voisinage (M..O).
- **`CRN (Common Random Numbers)`** : Appariement strict : table, ordre des Peuples et tirages aléatoires de dés/sac sont figés à l'identique entre témoin et variante testée pour isoler l'effet causal pur.
- **`CR1 / IC 95 %`** : Intervalle de confiance à 95 % calculé sur les moyennes groupées par assise orientée.

### `bots_joueurs_virtuels`
- **`B0`** : Joueur légal aléatoire uniforme (plancher passif sans heuristique ni coordination).
- **`B1`** : Bot tactique local myope (optimise son propre rayon sans coordination sous paravent).
- **`B2`** : Référence coopérative muette sous paravent (signalisation silencieuse réglementaire + prédiction des intentions alliées).
- **`B_COURSE`** : Posture B2 orientée course rapide vers une victoire anticipée (Sommeil / Éveil).
- **`B_PREPA`** : Posture B2 orientée défense longue durée et préparation du Bilan au Tour 8.
- **`B2_OPEN`** : Plafond théorique à paravents ouverts : même compétence tactique que B2 mais avec information parfaite entre joueurs (mesure le coût pur du secret sous paravent).
- **`B3`** : Planificateur par recherche arborescente en information imparfaite (IS-MCTS / déterminisations) mesurant la profondeur stratégique exploitable.

### `audit_simplicite_legerete`
- **`mean_phys_per_game`** : Gestes physiques moyens par partie (pions, jetons, dés, cartes manipulés sur la table).
- **`mean_dec_per_game`** : Nombre moyen de décisions actives demandées aux joueurs sur la partie.
- **`trigger_rate_games_pct`** : Pourcentage de parties où la règle ou le mécanisme se déclenche au moins une fois.
- **`trigger_events_per_game`** : Fréquence moyenne de déclenchement du mécanisme par partie.
- **`norm_entropy`** : Entropie normalisée de Shannon [0..1] des choix légaux à ce point de décision (1 = choix équilibrés, 0 = choix figé).
- **`true_dilemma_pct`** : Part des décisions où ≥ 2 familles d'action crédibles restent à moins de 12 centi-arbres d'écart selon les rollouts.
- **`rail_pct`** : Part des décisions contraintes à 1 seule famille d'intention viable (« sur rail »).
- **`rollout_stakes_ct`** : Écart moyen d'espérance (en centi-arbres) entre la meilleure option et la suivante au point de décision.
- **`quadrant`** : Q1_COEUR_ESSENTIEL (fréquent & riche) ; Q2_CANDIDAT_SIMPLIFICATION (fréquent mais coûteux/faible dilemme) ; Q3_NICHE_A_JUSTIFIER (rare mais fort dilemme) ; Q4_CANDIDAT_SUPPRESSION_OU_FUSION (rare & faible enjeu).
- **`causal_ablations`** : Contrefactuels appariés CRN (S01..S16) mesurant Δ Survie éditée, Δ T8, Δ Gestes physiques et Δ Décisions lors du retrait ou de la fusion d'une règle.

### `audit_difficulte_patron`
- **`cut_conditions_conservation`** : Partition comptable exacte à 100 % des Arbres abattus : somme(by_origin) == trees_raw_total == somme(by_cause).
- **`by_origin`** : Origine exacte de la machine fautive : PARAVENT_JOUEUR (choisie au min 2d6), BONUS_MAX2D6 (tirage bonus garanti Temps 1b/1c), PATRON (inspection Acte 2 ou frappe jumelée Acte 3).
- **`by_cause`** : Cause tactique racine mutuellement exclusive : C1_BALAYAGE_MULTI_FRAPPES, C2_SURCHARGE_SEUIL_PLUS_1, C3_DEBORDEMENT_VOISIN, C4_REVERS_OU_MARCHE_ARRIERE, C5_SOUS_EFFECTIF_PARTIEL, C6_PARCELLE_OUVERTE_0_DEF.
- **`defensive_shields`** : Efficacité des 7 boucliers : Parades Défenseurs, Parades Essaim, Piège perso, Croc, 2es frappes sauvées grâce au Piège/Croc, Étouffement Rêves, Sabotages/Duels/Harcèlements et Repousse finale.
- **`patron_autopsy`** : Bilan comparé du Patron en Acte 2 (inspections T2–T5) vs Acte 3 (T6–T8 jumelé avec Abatteuse+Bulldozer sur la même colonne) : étouffements, pièges cassant les combos, percées, arbres et démontages.
- **`outcome_buckets`** : Profils contrastés entre parties à SURVIE_HAUTE (>= 45 % d'Arbres), ZONE_MEDIANE et EFFONDREMENT_0 (0 Arbre).

### `referentiel_multicritere`
- **`referentiel_v80`** : Audit complet des critères V8.1, postures B2/B_COURSE/B_PREPA, 5 ablations chirurgicales, 3 sondes §5 et Pré-Chantier Tuiles.
- **`paravent_coordination`** : Comparatif apparié CRN des 5 régimes d'information/coordination (A aveugle, C1_SILO, C1_PUBLIC, C2 référence muette, B paravents ouverts).
- **`strategic_agency`** : Largeur de palette dans l'instant et influence individuelle sur parties jumelles à 7 boussoles stratégiques sur les 6 sièges.
- **`forks`** : Micro-forks causaux sans biais placebo aux Tours 2 et 3 (`C_prive`, `Delta_V`, corrélation CRN `rho_delta`).

---

## 4. Rapport quantitatif complet

# Rapport d'analyse — `campagne_v8_1_audit_simplicite_legerete`

- **Campagne** : `campagne_v8_1_audit_simplicite_legerete` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:07:10Z` | **Mode** : `4` | **Parties simulées** : `6 304`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v8_1_audit_simplicite_legerete.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v8_1_audit_simplicite_legerete.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.1 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 10.8 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (14.2 pts : 3J=15.9% vs 6J=30.1%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HOI à 11.2 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (25.3 pts : N3-HOI=11.2% vs N6-HIEMRO=36.5%).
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
| Survie moyenne (ratio arbres) | 25.1 % | 25.1 % | +0.00 pts (`IC95 [+0.00, +0.00] pts`) |
| Queue basse CVaR20 | 10.8 % | 10.8 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.5 % | 0.49 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 692.6 | 692.6 | +0.0 |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.90 (74.4 %) / 39.90 | 0.0 % | 1.60 / 1.60 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.35` · Rêves `0.00` · Nids `0.24`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.5 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `576` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `18.0 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 224 | 20.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 1920 | 22.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 4160 | 26.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 32 | 18.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 576 | 18.0 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 2304 | 22.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 3392 | 27.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.06` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.07` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.30` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.32` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.17` (survie `20.9 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.88` (survie `18.9 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 6304 | 25.1 % | 10.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 640 | 15.9 % | 3.5 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 4J | 1440 | 20.3 % | 7.9 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 5J | 2304 | 26.4 % | 14.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 1920 | 30.1 % | 19.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HOI` | `N3-HOI` | 16 | 11.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 16 | 11.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HORI` | `N4-HROI` | 16 | 11.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEO` | `N3-HEO` | 16 | 12.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 16 | 12.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRI` | `N3-HRI` | 16 | 12.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HIR` | `N3-HRI` | 16 | 12.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMR` | `N3-HMR` | 16 | 12.5 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HIEMRO` | `N6-HEMROI` | 16 | 36.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIOMRE` | `N6-HEMROI` | 16 | 35.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEIRMO` | `N6-HEMROI` | 16 | 35.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HIMOE` | `N5-HEMOI` | 16 | 35.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIROME` | `N6-HEMROI` | 16 | 35.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMOEI` | `N5-HEMOI` | 16 | 34.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIRMOE` | `N6-HEMROI` | 16 | 34.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEROM` | `N6-HEMROI` | 16 | 34.7 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 37350 | `POSER_CROC` | 32.8 % | 0.91 | OK |
| `choix_case_gardien_3_1` | 3387 | `CASE_3` | 55.4 % | 0.64 | OK |
| `eclosion_nid_4_3a` | 75586 | `ADJACENT` | 82.4 % | 0.53 | OK |
| `mammifere_duel_2` | 61573 | `PASSER` | 72.4 % | 0.85 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 18981 | `ANCRAGE_346` | 58.9 % | 0.98 | OK |
| `oiseau_vigie_1_3` | 40907 | `RAYON_ALLIE` | 80.3 % | 0.72 | OK |
| `sabotage_cible_4_2` | 5657 | `ABATTEUSE` | 58.0 % | 0.98 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v8_1_audit_simplicite_legerete.jsonl` (10 parties, 883 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B2` | `BASE` | `N3-HME` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 60 |
| `best_score` | `B2` | `BASE` | `N5-HIMOE` | `TOUR_8_ATTEINT` | 8 | 58.2 % | 92 |
| `tour8_clutch` | `B2` | `BASE` | `N6-HOIRME` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 104 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HIROM` | `TOUR_8_ATTEINT` | 8 | 32.7 % | 82 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N6-HOEMRI` | `TOUR_8_ATTEINT` | 8 | 31.8 % | 106 |
| `collapse_worst` | `B2` | `BASE` | `N3-HME` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 52 |
| `best_score` | `B2` | `BASE` | `N5-HMOEI` | `TOUR_8_ATTEINT` | 8 | 58.2 % | 92 |
| `tour8_clutch` | `B2` | `BASE` | `N6-HEMIOR` | `TOUR_8_ATTEINT` | 8 | 51.5 % | 116 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N4-HIER` | `TOUR_8_ATTEINT` | 8 | 22.7 % | 74 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N6-HEMOIR` | `TOUR_8_ATTEINT` | 8 | 21.2 % | 105 |

## Audit de Simplicité & Légèreté V8.1

- **Volume analysé** : `6304` parties sur `394` assises orientées.
- **Charge physique** : `689.98` gestes/partie (`86.25` gestes/tour, fidélité `M11.2`: `4.718` gestes/décision, `149.63` décisions/partie).
- **Richesse décisionnelle globale** : `13.29` options moyennes, entropie normalisée `0.348`, **taux de vrais dilemmes** `29.0 %`, **taux de rails automatiques** `43.8 %`, enjeu moyen par rollout `0.694` arbres.

### 1. Charge physique & décisionnelle par Étape
| Étape | Gestes / partie | Part gestes | Décisions / partie | Part décisions |
|---|---:|---:|---:|---:|
| 1. Préparation, dés & Vigie | 105.37 | 15.27 % | 2.44 | 1.63 % |
| 2.1 Pose 1er Défenseur & Duel | 45.33 | 6.57 % | 49.54 | 33.11 % |
| 2.2 Pose 2e Défenseur & révision | 87.76 | 12.72 % | 53.17 | 35.53 % |
| 3. Constructions, Nids & Orphelins | 22.37 | 3.24 % | 4.17 | 2.79 % |
| 4.1 Ouverture paravents, dé O & bonus | 130.82 | 18.96 % | 5.02 | 3.36 % |
| 4.2 Sabotages au Campement | 1.97 | 0.29 % | 0.91 | 0.61 % |
| 4.3 Éclosion & Harcèlement Essaim | 21.72 | 3.15 % | 27.31 | 18.25 % |
| 4.4 Rêves 2 places, Envoûtement & Dérive | 9.65 | 1.4 % | 0.57 | 0.38 % |
| 5. Attaques colonnes 1→6 & Patron | 211.33 | 30.63 % | 0.66 | 0.44 % |
| 6. Accalmie, Bilan & Ménage | 53.66 | 7.78 % | 5.86 | 3.92 % |

### 2. Matrice des 18 règles : fréquence, poids, richesse & verdict 4 quadrants
| Règle | Peuple | Poids | Parties (%) | Décl./partie | Gestes/p | Dilemmes (%) | Rails (%) | Δ Survie ablation (pts) | Δ Gestes | Quadrant |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `R01_PARAVENT_REVISION_2_2` | TOUS | 4/5 | 0.0 % | 0.0 | 82.75 | 23.9 | 50.7 | 0.15 | -51.42 | `Q2_RARE_FAIBLE_GAIN` |
| `R02_PATRON_INSPECTION_DEMONTAGE` | TOUS | 4/5 | 98.1 % | 4.122 | 33.79 | 37.1 | 11.6 | None | None | `Q1_FREQUENT_LOURD_UTILE` |
| `R03_TIRAGES_BONUS_GARANTIS_1C` | TOUS | 2/5 | 100.0 % | 10.865 | 21.73 | None | None | None | None | `Q3_LEGER_OU_HAUTE_VALEUR` |
| `R04_DEBORDEMENTS_RABATTEMENT` | TOUS | 4/5 | 99.2 % | 5.775 | 0.0 | None | None | -1.39 | -48.7 | `Q1_FREQUENT_LOURD_UTILE` |
| `R05_CAMPEMENT_ET_SABOTAGES` | TOUS | 3/5 | 35.2 % | 1.341 | 2.69 | 34.2 | 42.9 | -2.11 | 0.15 | `Q1_FREQUENT_LOURD_UTILE` |
| `R06_ACCALMIE_PIEGE_PERSO` | TOUS | 2/5 | 80.0 % | 2.843 | 1.51 | 1.0 | 94.9 | None | None | `Q4_RAIL_AUTOMATIQUE` |
| `R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE` | TOUS | 3/5 | 81.7 % | 1.544 | 3.09 | 20.2 | 60.4 | None | None | `Q1_FREQUENT_LOURD_FAIBLE_GAIN` |
| `R08_CONSTRUCTIONS_FRONTIERES_3_1` | TOUS | 2/5 | 100.0 % | 5.735 | 12.38 | 86.0 | 1.7 | None | None | `Q3_LEGER_OU_HAUTE_VALEUR` |
| `R09_MAMMIFERE_DUEL_BIDIRECTIONNEL` | M | 3/5 | 97.8 % | 3.461 | 12.25 | 18.3 | 47.6 | -0.2 | -0.38 | `Q1_FREQUENT_LOURD_FAIBLE_GAIN` |
| `R10_REPTILE_CROC_1DEF_TABLE` | R | 3/5 | 99.9 % | 4.871 | 2.39 | 13.1 | 64.0 | 1.48 | 0.55 | `Q1_FREQUENT_LOURD_UTILE` |
| `R11_OISEAU_VIGIE_RALLIEMENT` | O | 4/5 | 100.0 % | 18.795 | 38.08 | 9.8 | 62.0 | 0.44 | 2.16 | `Q4_RAIL_AUTOMATIQUE` |
| `R12_OISEAU_CHOIX_DE_4_1` | O | 2/5 | 100.0 % | 6.185 | 125.39 | 28.7 | 53.2 | -1.71 | 2.38 | `Q3_LEGER_OU_HAUTE_VALEUR` |
| `R13_HUMAIN_1ER_PION_LIBRE` | H | 1/5 | 0.0 % | 0.0 | 17.79 | 22.0 | 50.9 | None | None | `Q2_RARE_FAIBLE_GAIN` |
| `R14_INSECTES_ECLOSION_PARADE` | I | 3/5 | 100.0 % | 17.756 | 27.72 | 60.2 | 16.6 | -1.35 | -2.65 | `Q1_FREQUENT_LOURD_UTILE` |
| `R15_INSECTES_HARCELEMENT_COLONNE` | I | 4/5 | 99.8 % | 5.64 | 11.32 | 15.5 | 54.8 | -0.86 | -9.33 | `Q1_FREQUENT_LOURD_UTILE` |
| `R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE` | E | 5/5 | 100.0 % | 3.306 | 0.0 | None | None | -2.66 | 0.0 | `Q1_FREQUENT_LOURD_UTILE` |
| `R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT` | ONIRIQUE | 4/5 | 92.5 % | 3.22 | 3.65 | 20.3 | 65.1 | 0.0 | 0.0 | `Q4_RAIL_AUTOMATIQUE` |
| `R18_REVES_INHALATION_COL1` | ONIRIQUE | 3/5 | 0.5 % | 0.009 | 0.0 | None | None | 0.0 | 0.0 | `Q2_RARE_FAIBLE_GAIN` |

### 3. 16 Simplifications & Ablations causales appariées CRN
| Ablation / Simplification | Peuple | Assises él. | Δ Édité él. (pts) [IC 95 %] | Δ T8 él. (pts) | Δ Gestes él. | Δ Édité global 394 |
|---|---|---:|---|---:|---:|---:|
| `S01_SYMMETRIC_CORE_ONLY` — Tronc symétrique seul (sans accessoires) | TOUS | 394 | -1.39 [-1.85, -0.93] | -1.39 | -48.70 | -1.39 |
| `S02_DUEL_ENTREE_SEULE` — Duel M en entrée seule | M | 320 | -0.20 [-0.44, +0.03] | -0.22 | -0.38 | -0.16 |
| `S03_CROC_2DEF_COMME_PIEGE` — Croc R aligné sur 2 Défenseurs | R | 320 | +1.48 [+1.12, +1.84] | +1.48 | +0.55 | +1.20 |
| `S04_CROC_VOISINS_SEULS` — Croc R restreint aux rayons voisins | R | 320 | +0.20 [+0.06, +0.35] | +0.20 | +0.12 | +0.17 |
| `S05_SANS_RALLIEMENT_VIGIE` — Oiseau : Vigie sans Ralliement 2.1 | O | 320 | +0.44 [+0.07, +0.81] | +0.44 | +2.16 | +0.36 |
| `S06_VIGIE_OUVRE_FRONTIERES` — Oiseau : Vigie ouvre aussi frontières | O | 320 | -0.17 [-0.45, +0.11] | -0.17 | +0.38 | -0.14 |
| `S07_OISEAU_SANS_CHOIX_DE` — Oiseau : dé fixe min(2d6) sans choix | O | 320 | -1.71 [-2.05, -1.37] | -1.71 | +2.38 | -1.39 |
| `S08_ESSAIM_CAP_3` — Insectes : réserve Essaim à 3 jetons | I | 320 | -1.35 [-1.67, -1.04] | -1.35 | -2.65 | -1.10 |
| `S09_ESSAIM_SANS_HARCELEMENT` — Insectes : sans phase Harcèlement 4.3b | I | 320 | -0.86 [-1.19, -0.54] | -0.87 | -9.33 | -0.70 |
| `S10_ALTERATIONS_CAP_2` — Entités : réserve d'Altérations à 2 | E | 320 | -0.03 [-0.07, +0.00] | -0.03 | +0.02 | -0.03 |
| `S11_SANS_MARCHE_ARRIERE_E` — Entités : sans Altération/Marche arrière | E | 320 | -2.66 [-3.00, -2.33] | -2.66 | +0.00 | -2.16 |
| `S12_REVE_AUTO_INHALE_COL1` — Rêves : Inhalation auto en col. 1 | ONIRIQUE | 392 | +0.00 [+0.00, +0.00] | +0.00 | +0.00 | +0.00 |
| `S13_DERIVE_SAUTE_REVES` — Rêves : Dérive saute les Rêves voisins | ONIRIQUE | 392 | +0.00 [+0.00, +0.00] | +0.00 | +0.00 | +0.00 |
| `S14_REVE_ENTREE_COLS_4_6` — Rêves : entrée autorisée colonnes 4–6 | ONIRIQUE | 392 | +0.00 [+0.00, +0.00] | +0.00 | +0.00 | +0.00 |
| `S15_SANS_REVISION_2_2` — Étape 2.2 : zéro passe de révision | TOUS | 394 | +0.15 [-0.10, +0.41] | +0.15 | -51.42 | +0.15 |
| `S16_SANS_CAMPEMENT` — Suppression du Campement / Sabotages | TOUS | 394 | -2.11 [-2.39, -1.84] | -2.11 | +0.15 | -2.11 |

### 4. Pistes d'allègement immédiates
- **Lourds & fréquents (Q1)** : `R02_PATRON_INSPECTION_DEMONTAGE, R04_DEBORDEMENTS_RABATTEMENT, R05_CAMPEMENT_ET_SABOTAGES, R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE, R09_MAMMIFERE_DUEL_BIDIRECTIONNEL, R10_REPTILE_CROC_1DEF_TABLE, R14_INSECTES_ECLOSION_PARADE, R15_INSECTES_HARCELEMENT_COLONNE, R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE`
- **Rares & faible gain (Q2 — candidats à la suppression/fusion)** : `R01_PARAVENT_REVISION_2_2, R13_HUMAIN_1ER_PION_LIBRE, R18_REVES_INHALATION_COL1`
- **Rails automatiques (Q4 — candidats à l'automatisation)** : `R06_ACCALMIE_PIEGE_PERSO, R11_OISEAU_VIGIE_RALLIEMENT, R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT`
- **Piliers légers / haute valeur (Q3 — à sanctuariser)** : `R03_TIRAGES_BONUS_GARANTIS_1C, R08_CONSTRUCTIONS_FRONTIERES_3_1, R12_OISEAU_CHOIX_DE_4_1`
