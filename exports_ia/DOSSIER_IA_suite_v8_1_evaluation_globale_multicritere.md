# Dossier d'Analyse IA — Campagne `suite_v8_1_evaluation_globale_multicritere` (`V8.1`)

## Pièces jointes recommandées pour l'IA analyste
- **`docs/sources_v8/regles_coeur_v8_1.md`** (règles complètes du Cœur V8.1)
- **`docs/sources_v8/referentiel_evaluation_v8_1.md`** (critères d'évaluation & cibles V8.1)
- **`DONNEES_COMPLETES_suite_v8_1_evaluation_globale_multicritere.json`** (100 % des données brutes agrégées non tronquées de cette campagne)

## 1. Objectif & Protocole de la campagne
- **Identifiant** : `suite_v8_1_evaluation_globale_multicritere`
- **Description** : Campagne #1 (AWS c6g.8xlarge 32 vCPUs) — Évaluation globale multicritère poussée du Cœur V8.1-Blanc : Étape 1 Référentiel haute densité 394 assises (48 rép., B0..B3, 3 postures, 5 ablations, 3 sondes §5, dilemmes) ; Étape 2 Coordination Paravent 5 régimes (20 rép.) ; Étape 3 Agentivité 7 boussoles jumelles (8 rép., 6 sièges/assise) ; Étape 4 Micro-forks causaux sans biais placebo (Tours 2 & 3).
- **Généré (UTC)** : `2026-12-09T10:46:12Z`
- **Socle de règles** : `V8_1` (`8.1.0`)
- **Châssis & Tuiles** : `P5_12233` (`1-2-2-3-3`, Bulldozer P2 / Abatteuse P3), `Mode 4 ALL_NEUTRE` (icônes et Repousses conservées, zéro texte recto).
- **Plan statistique** : `394` assises orientées (`197` paires chirales 3J–6J), Double Horizon (Édité vs Tour 8), appariement strict CRN et IC 95 % groupés par assise.

## 2. Questions d'analyse attendues
1. Dresse d'abord une synthèse décisionnelle en français naturel de jeu de société (avec intervalles de confiance à 95 % et distinction Horizon Édité vs Horizon Tour 8) en croisant ces résultats avec les règles V8.1 jointes.
2. Évaluation multicritère V8.1 : évalue la tenue des critères de référence (survie éditée, CVaR_20 %, équilibre Sommeil/Éveil/Tour 8, taux d'effondrement, charge mentale, équité chiralité/6 Peuples), l'impact des postures (`B2`/`B_COURSE`/`B_PREPA`), les 5 ablations chirurgicales, les 3 sondes § 5 et les marges de manœuvre du Pré-Chantier Tuiles.
3. Coordination sous paravent, agentivité & micro-forks : vérifie la hiérarchie des 5 régimes (`A < C1_SILO < C1_PUBLIC < C2 < B`), la valeur de la signalisation silencieuse pure, la largeur de palette et le pouvoir d'orientation des 7 boussoles par Peuple, ainsi que l'intérêt décisionnel net mesuré par les micro-forks causaux Tours 2–3 (`C_prive`, `Delta_V`, `rho_delta`).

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

# Rapport d'analyse — `suite_v8_1_evaluation_globale_multicritere`

- **Campagne** : `suite_v8_1_evaluation_globale_multicritere` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:46:12Z` | **Mode** : `4` | **Parties simulées** : `127 656`
- **Tables** : `SUITE_MULTI_ETAPES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B2_OPEN, B3, B_COURSE, B_PREPA`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_suite_v8_1_evaluation_globale_multicritere.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : [01_referentiel_v8_1_haute_densite] Survie globale très basse (22.4 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : [01_referentiel_v8_1_haute_densite] Queue basse critique : CVaR20 = 5.2 % (< 22 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : [01_referentiel_v8_1_haute_densite] Écart inter-tailles fort (15.3 pts : 3J=12.3% vs 6J=27.6%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : [01_referentiel_v8_1_haute_densite] Assise en souffrance : N3-EMR à 10.7 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : [01_referentiel_v8_1_haute_densite] Dispersion forte sur les assises (24.9 pts : N3-EMR=10.7% vs N6-HORMEI=35.5%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : [01_referentiel_v8_1_haute_densite] Ratio manipulation/décision élevé (4.93 > 1.8).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : [03_agentivite_7_boussoles_jumelles] Moments sur rail unique fréquents (67.5 % > 55 %, 1.37 familles crédibles/décision).
- **🟠 VIGILANCE** (`FINS_PEU_ORIENTABLES`) : [03_agentivite_7_boussoles_jumelles] Faible orientabilité individuelle des fins (0.2 % < 10 % à dés identiques).
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_M`) : [03_agentivite_7_boussoles_jumelles] Peuple Montagnes (M) : seulement 1.46 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_R`) : [03_agentivite_7_boussoles_jumelles] Peuple Rivières (R) : seulement 1.43 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_H`) : [03_agentivite_7_boussoles_jumelles] Peuple Humains (H) : seulement 1.64 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_E`) : [03_agentivite_7_boussoles_jumelles] Peuple Entités (E) : seulement 1.42 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_I`) : [03_agentivite_7_boussoles_jumelles] Peuple Insectes (I) : seulement 1.42 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_O`) : [03_agentivite_7_boussoles_jumelles] Peuple Oiseau (O) : seulement 1.41 boussoles viables sur 7.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 22.6 % |
| Queue basse CVaR20 | 5.7 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 18912 | 9.3 % | 1.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B1` | 18912 | 15.6 % | 4.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 18912 | 25.2 % | 10.7 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2_OPEN` | 18912 | 35.1 % | 18.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B3` | 2364 | 31.3 % | 16.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_COURSE` | 18912 | 21.1 % | 6.3 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| `B_PREPA` | 18912 | 26.7 % | 9.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +6.13 pts (sur 394 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +0.0 pts, sommeil: +0.0 pts, eveil: +0.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-HOIE` : B3=38.6 % vs B2=18.2 % (`+20.5 pts`)
  - `N6-HEIMRO` : B3=44.2 % vs B2=25.8 % (`+18.4 pts`)
  - `N6-HMERIO` : B3=42.2 % vs B2=23.7 % (`+18.4 pts`)
  - `N4-MIRO` : B3=33.3 % vs B2=15.5 % (`+17.8 pts`)
  - `N3-MIR` : B3=33.8 % vs B2=16.2 % (`+17.7 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 11760 | 12.3 % | 0.0 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| 4J | 26460 | 17.8 % | 3.4 % | 100.0 % | 0.0 % | 0.1 % | 0.0 % |
| 5J | 42336 | 23.6 % | 7.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 35280 | 27.6 % | 10.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EMR` | `N3-EMR` | 48 | 10.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 48 | 11.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 48 | 11.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRE` | `N3-HER` | 48 | 11.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 48 | 12.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 48 | 12.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 48 | 12.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOR` | `N3-ERO` | 48 | 13.0 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HORMEI` | `N6-HEMROI` | 48 | 35.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HROMIE` | `N6-HEMROI` | 48 | 34.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HORMIE` | `N6-HEMROI` | 48 | 34.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEORMI` | `N6-HEMROI` | 48 | 33.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMRIE` | `N6-HEMROI` | 48 | 33.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMREI` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMROIE` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEROM` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |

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
| `accalmie_6_1` | 623825 | `POSER_CROC` | 29.7 % | 0.93 | OK |
| `choix_case_gardien_3_1` | 69948 | `CASE_3` | 43.2 % | 0.81 | OK |
| `eclosion_nid_4_3a` | 1268229 | `ADJACENT` | 81.3 % | 0.56 | OK |
| `mammifere_duel_2` | 1008990 | `PASSER` | 69.4 % | 0.89 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 337109 | `ANCRAGE_346` | 61.1 % | 0.96 | OK |
| `oiseau_vigie_1_3` | 749249 | `RAYON_ALLIE` | 79.1 % | 0.74 | OK |
| `sabotage_cible_4_2` | 170321 | `ABATTEUSE` | 56.0 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.jsonl` (18 parties, 1435 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B1` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 53 |
| `best_score` | `B_COURSE` | `BASE` | `N5-HEIRO` | `TOUR_8_ATTEINT` | 8 | 49.1 % | 86 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-EIM` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 51 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 67 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-HOIE` | `TOUR_8_ATTEINT` | 8 | 56.8 % | 71 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HEIOM` | `TOUR_8_ATTEINT` | 8 | 29.1 % | 93 |
| `v65_duel_lock_enter_leave` | `B3` | `BASE` | `N5-HIRMO` | `TOUR_8_ATTEINT` | 8 | 27.3 % | 87 |
| `collapse_worst` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 11.4 % | 75 |
| `best_score` | `B_COURSE` | `BASE` | `N4-HIOE` | `TOUR_8_ATTEINT` | 8 | 56.8 % | 71 |
| `eveil_success` | `B_COURSE` | `BASE` | `N5-EROIM` | `TOUR_8_ATTEINT` | 8 | 29.1 % | 83 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 109 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HEIRMO` | `TOUR_8_ATTEINT` | 8 | 36.4 % | 103 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-EIRMO` | `TOUR_8_ATTEINT` | 8 | 21.8 % | 94 |
| `collapse_worst` | `B1` | `BASE` | `N3-HME` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 57 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HMOERI` | `TOUR_8_ATTEINT` | 8 | 68.2 % | 100 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-EMI` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 53 |
| `tour8_clutch` | `B3` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 110 |
| `v73_patron_dismantle` | `B3` | `BASE` | `N4-HRIM` | `TOUR_8_ATTEINT` | 8 | 31.8 % | 72 |

## 9. Récapitulatif de la suite orchestrée

| Étape | Parties | Survie | Alertes critiques | Alertes vigilance | Rapport |
|---|---:|---:|---:|---:|---|
| `01_referentiel_v8_1_haute_densite` | 115836 | 22.4 % | 4 | 2 | `docs/rapports/rapport_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.md` |
| `02_coordination_paravent_5_regimes` | 7880 | 25.1 % | 4 | 2 | `docs/rapports/rapport_suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes.md` |
| `03_agentivite_7_boussoles_jumelles` | 3152 | 25.2 % | 4 | 10 | `docs/rapports/rapport_suite_v8_1_evaluation_globale_multicritere__03_agentivite_7_boussoles_jumelles.md` |
| `04_micro_forks_causaux_v8_1` | 788 | 25.6 % | 4 | 2 | `docs/rapports/rapport_suite_v8_1_evaluation_globale_multicritere__04_micro_forks_causaux_v8_1.md` |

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

## Référentiel d'Évaluation V8.1 (`V8.1-Blanc` — Cible 50 % Double Horizon T8)

- **Couverture** : `394` assises orientées · `18912` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8.1 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 480 (V8.1-Blanc) | **690.15** | `[679.35 ; 700.95]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 62 | **86.27** | `[84.92 ; 87.62]` | **REJECTED** |
| `C1_3_INTERRUPTS_ETAPE5` | `AXE_1` | Zéro interruption de choix en Étape 5 (0 Défenseur couché) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_5_ZERO_FRAPPE_BLANC` | `AXE_1` | Zéro Frappe à blanc (blank_strikes_pct == 0.0 %) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_6_ZERO_SOMMEIL_BLANC` | `AXE_1` | 0.0 % de Sommeil du Patron sur le Cœur V8.1 à blanc | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %) | **25.19** | `[24.66 ; 25.72]` | **REJECTED** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des 20 % pires parties CVaR 20 % dans [25.0 %, 40.0 %] | **10.68** | `[10.05 ; 11.38]` | **REJECTED** |
| `C2_3_EFFONDREMENT_ZERO` | `AXE_2` | Effondrement total (0 arbre debout) <= 6.0 % | **0.75** | `[0.75 ; 0.75]` | **VALIDATED** |
| `C2_4_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **1.39** | `[1.25 ; 1.53]` | **INCONCLUSIVE** |
| `C2_5_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 5.0 pts | **14.62** | `[13.73 ; 15.51]` | **REJECTED** |
| `C2_6_ECART_PEUPLES_M4_1` | `AXE_2` | Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts | **4.38** | `[4.38 ; 4.38]` | **VALIDATED** |
| `C2_7_COMPETENCE_B2_B1` | `AXE_2` | Gain de coopération B2 - B1 >= +12.0 pts | **10.76** | `[10.41 ; 11.11]` | **REJECTED** |
| `C2_8_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **5.88** | `[5.55 ; 6.22]` | **REJECTED** |
| `C3_1_TOUR8_ARRIVEE` | `AXE_3` | Parties arrivant au Tour 8 dans [80.0 %, 95.0 %] | **99.99** | `[99.99 ; 99.99]` | **REJECTED** |
| `C3_2_ECLAIRS_T1_T4_B2` | `AXE_3` | Victoires éclairs T1–T4 sous B2 <= 1.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_3_ECLAIRS_T1_T4_COURSE` | `AXE_3` | Victoires éclairs T1–T4 sous B_Course <= 5.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_4_MACHINES_P4_T5` | `AXE_3` | Machines survivantes en p >= 4 fin Tour 5 >= 50.0 % | **56.39** | `[56.39 ; 56.39]` | **VALIDATED** |
| `C3_5_PERTES_ACTE3` | `AXE_3` | Part des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **41.14** | `[40.86 ; 41.27]` | **REJECTED** |
| `C3_6_SAUT_ATTAQUES_T6` | `AXE_3` | Saut d'attaques effectives (T2–5 -> T6–8) >= +0.70 frappe/tour | **0.55** | `[0.55 ; 0.55]` | **REJECTED** |
| `C3_7_PARADOXE_EVEIL` | `AXE_3` | Gain Double Horizon Éveil E[Clôture - T8] >= +3.5 pts | **36.36** | `[36.36 ; 36.36]` | **VALIDATED** |
| `C3_8_RENDEMENT_SOUCHES_M7_2` | `AXE_3` | Rendement final des Souches M7.2 >= 55.0 % | **36.43** | `[36.43 ; 36.43]` | **REJECTED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Dilemmes du Cœur

- **Gestes/partie** : **690.1** (`[679.4 ; 701.0]`, soit **+3.2 %** vs V7.4 `669`).
- **Gestes/tour** : **86.3** · **Gestes/décision** : **4.71** · **Interruptions Étape 5** : **0** · **Violations M11.1** : **0** · **Frappes à blanc** : `0.0 %`.
- **Dilemmes natifs** : Oiseau Marche `39.9 %` · Vigie hors O `79.7 %` · Accalmie Acte 2 Piège `69.2 %` vs Enraciner `30.8 %` · Éclosion sur Nid `32.0 %` · Maintien Rêve col. 1 Acte 2 `0.0 %`.
- **Modes des Rêves (2 places)** : Mode Dérive **`51.3 %`** (dont fallback 2 pions `13.4 %`) vs Mode Étouffement **`48.7 %`** · Auto-Repousse col. 1 `0.00/partie`.
- **Marche arrière (`E`)** : `2.07` Envoûtements/partie avec `E` (`31824` total) · Parés/Piégés `56.1 %` · Percées arrière `39.1 %` · Reculs effectifs `81.6 %` · Sur place `15.3 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **25.19 %** (`[24.66 ; 25.72]`) · **CVaR 20 %** : **10.68 %** · **Effondrement 0 arbre** : **0.75 %** · **Dispersion brute** : `24.27 pts` (`22.77 pts` EB).
- **Échelle de compétence** : `B0 = 9.4` % · `B1 = 14.35` % · **`B2 − B1 = +10.76 pts`** (`[10.41 ; 11.11]`) · **`B3 − B2 = +5.88 pts`**.
- **Chiralité (`197` paires Direct/Miroir)** : écart moyen **1.39 pt** (max `4.61 pts`) · Débordements `col. 2 ↻` = `34320` vs `col. 5 ↺` = `36305`.
- **Shapley M4.1 à blanc (écart `4.38 pts`)** : `M`: **+1.81 pt** · `R`: **-2.49 pt** · `H`: **-2.42 pt** · `E`: **+0.73 pt** · `I`: **+1.89 pt** · `O`: **+0.47 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Dynamique T1–T7

- **Acte 3** : `56.4 %` machines `p >= 4` fin T5 (`67.9 %` sur/à 1 du Dernier Rempart) · **41.1 %** des pertes en T6–T8 (`x1.17`) · saut `T2–5 -> T6–8` **`+0.55`** att. eff./tour · rendement Souches `36.4 %`.
- **Fins B2** : Tour 8 `100.0 %` · Sommeil `0.0 %` · Éveil `0.0 %` · **Gain Double Horizon M9.2** : **+36.36 pts** (Sommeil `+0.00`, Éveil `+36.36`).
- **Horloge des Rêves (calibrage F2 Sommeil)** : Fin T6 rang moyen **5.30** (`1.29` actifs, `0.00` enracinés) · Fin T7 rang moyen **5.13** (`1.32` actifs, `0.00` enracinés).
- **Postures** : `B_Course` fins anticipées `0.2 %` (réussie `43.0 %`, échouée T8 `21.1 %`) vs `B_Prepa` `26.7 %` (anticipées `0.0 %`).

| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |
| :--- | :---: | :---: | :---: | :--- |
| `A1_AVEC_I` | `30` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `A1_SANS_I` | `6` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `H_E_I` | `194` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `AUTRES` | `164` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `GLOBAL` | `394` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |

### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)

| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |
| :--- | :---: | :---: | :---: | :---: |
| **SABOTAGE** | `0.94` | `0.06` | `0.01` | **18.2 %** |
| **REVE** | `3.21` | `0.52` | `0.11` | **21.0 %** |
| **INSECTE** | `16.71` | `1.69` | `0.51` | **30.3 %** |
| **PIEGEAGE** | `3.33` | `0.49` | `0.13` | **26.1 %** |
| **PARADE** | `14.38` | `1.86` | `0.50` | **26.8 %** |
| **ALERTE** | `30.02` | `0.49` | `0.09` | **18.7 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **73.9 %** | **52.8 %** | `16.1 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **21.4 %** | **6.1 %** | `17.3 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **62.7 %** | **31.5 %** | `15.5 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **17.0 %** | **9.9 %** | `12.3 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **6.2 %** | **1.5 %** | `12.1 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **78.3 %** | **62.1 %** | `13.0 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **16.9 %** | **9.0 %** | `11.4 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **42.0 %** | **21.8 %** | `14.3 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **60.6 %** | **33.8 %** | `17.9 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **24.2 %** | **11.3 %** | `11.5 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **5.2 %** | **1.7 %** | `17.2 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **13.2 %** | **6.3 %** | `10.8 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **46.2 %** | **33.9 %** | `10.2 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **87.4 %** | **68.2 %** | `16.1 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **74.9 %** | **63.7 %** | `11.1 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **86.1 %** | **0.2 %** | `29.0 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **2.0 %** | **0.0 %** | `20.0 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **85.8 %** | **0.1 %** | `29.8 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **42.1 %** | **0.1 %** | `25.6 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **40.0 %** | **0.0 %** | `25.7 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **76.6 %** | **0.2 %** | `28.7 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **47.0 %** | **0.0 %** | `30.1 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **46.4 %** | **0.1 %** | `31.3 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **37.2 %** | **0.0 %** | `32.1 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **14.2 %** | **0.0 %** | `27.9 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **20.8 %** | `10.1 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **9.1 %** | `29.4 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **11.0 %** | `30.2 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **18.3 %** | `8.9 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **15.2 %** | `16.8 %` |

---

## 5. Détail complet par étape

### Étape — `01_referentiel_v8_1_haute_densite`

# Rapport d'analyse — `suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite`

- **Campagne** : `suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T10:14:32Z` | **Mode** : `4` | **Parties simulées** : `115 836`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (22.4 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 5.2 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.0 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (15.3 pts : 3J=12.3% vs 6J=27.6%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-EMR à 10.7 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (24.9 pts : N3-EMR=10.7% vs N6-HORMEI=35.5%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.93 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 22.4 % |
| Queue basse CVaR20 | 5.2 % |
| Fin Tour 8 | 100.0 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 22.4 % | 22.4 % | -0.01 pts (`IC95 [-0.01, -0.00] pts`) |
| Queue basse CVaR20 | 5.2 % | 5.2 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 3.3 % | 3.33 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 699.0 | 699.0 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `50` parties (`0.0 %` du total) — survie à la clôture `40.7 %` → survie au Tour 8 `25.3 %` (usure post-victoire `-15.42 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.80 (74.2 %) / 39.80 | 0.0 % | 1.59 / 1.59 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.16` · Rêves `0.01` · Nids `0.27`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 394 | +6.13 pts | +6.13 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Fin normale Tour 8** : `100.0 %` | **Effondrement (`0` arbre)** : `0.8 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `1728` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.0 %` · Survie moyenne = `18.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 672 | 19.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 5760 | 22.3 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 12480 | 26.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=0` | 96 | 17.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 1728 | 18.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=2` | 6912 | 22.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 10176 | 28.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.06` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.05` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.45` · *Nids* `0.31` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.17` (survie `21.1 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.84` (survie `19.6 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 18912 | 9.3 % | 1.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B1` | 18912 | 15.6 % | 4.0 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2` | 18912 | 25.2 % | 10.7 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B2_OPEN` | 18912 | 35.1 % | 18.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B3` | 2364 | 31.3 % | 16.1 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_COURSE` | 18912 | 21.1 % | 6.3 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| `B_PREPA` | 18912 | 26.7 % | 9.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +6.13 pts (sur 394 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +0.0 pts, sommeil: +0.0 pts, eveil: +0.0 pts, effondrement: +0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-HOIE` : B3=38.6 % vs B2=18.2 % (`+20.5 pts`)
  - `N6-HEIMRO` : B3=44.2 % vs B2=25.8 % (`+18.4 pts`)
  - `N6-HMERIO` : B3=42.2 % vs B2=23.7 % (`+18.4 pts`)
  - `N4-MIRO` : B3=33.3 % vs B2=15.5 % (`+17.8 pts`)
  - `N3-MIR` : B3=33.8 % vs B2=16.2 % (`+17.7 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 11760 | 12.3 % | 0.0 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |
| 4J | 26460 | 17.8 % | 3.4 % | 100.0 % | 0.0 % | 0.1 % | 0.0 % |
| 5J | 42336 | 23.6 % | 7.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 35280 | 27.6 % | 10.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EMR` | `N3-EMR` | 48 | 10.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 48 | 11.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 48 | 11.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRE` | `N3-HER` | 48 | 11.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 48 | 12.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 48 | 12.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 48 | 12.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOR` | `N3-ERO` | 48 | 13.0 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N6-HORMEI` | `N6-HEMROI` | 48 | 35.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HROMIE` | `N6-HEMROI` | 48 | 34.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HORMIE` | `N6-HEMROI` | 48 | 34.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HEORMI` | `N6-HEMROI` | 48 | 33.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMRIE` | `N6-HEMROI` | 48 | 33.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMREI` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMROIE` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEROM` | `N6-HEMROI` | 48 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 623825 | `POSER_CROC` | 29.7 % | 0.93 | OK |
| `choix_case_gardien_3_1` | 69948 | `CASE_3` | 43.2 % | 0.81 | OK |
| `eclosion_nid_4_3a` | 1268229 | `ADJACENT` | 81.3 % | 0.56 | OK |
| `mammifere_duel_2` | 1008990 | `PASSER` | 69.4 % | 0.89 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 337109 | `ANCRAGE_346` | 61.1 % | 0.96 | OK |
| `oiseau_vigie_1_3` | 749249 | `RAYON_ALLIE` | 79.1 % | 0.74 | OK |
| `sabotage_cible_4_2` | 170321 | `ABATTEUSE` | 56.0 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__01_referentiel_v8_1_haute_densite.jsonl` (18 parties, 1435 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B1` | `BASE` | `N3-HEM` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 53 |
| `best_score` | `B_COURSE` | `BASE` | `N5-HEIRO` | `TOUR_8_ATTEINT` | 8 | 49.1 % | 86 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-EIM` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 51 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 67 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-HOIE` | `TOUR_8_ATTEINT` | 8 | 56.8 % | 71 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HEIOM` | `TOUR_8_ATTEINT` | 8 | 29.1 % | 93 |
| `v65_duel_lock_enter_leave` | `B3` | `BASE` | `N5-HIRMO` | `TOUR_8_ATTEINT` | 8 | 27.3 % | 87 |
| `collapse_worst` | `B1` | `BASE` | `N4-HEMR` | `TOUR_8_ATTEINT` | 8 | 11.4 % | 75 |
| `best_score` | `B_COURSE` | `BASE` | `N4-HIOE` | `TOUR_8_ATTEINT` | 8 | 56.8 % | 71 |
| `eveil_success` | `B_COURSE` | `BASE` | `N5-EROIM` | `TOUR_8_ATTEINT` | 8 | 29.1 % | 83 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 109 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HEIRMO` | `TOUR_8_ATTEINT` | 8 | 36.4 % | 103 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-EIRMO` | `TOUR_8_ATTEINT` | 8 | 21.8 % | 94 |
| `collapse_worst` | `B1` | `BASE` | `N3-HME` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 57 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HMOERI` | `TOUR_8_ATTEINT` | 8 | 68.2 % | 100 |
| `eveil_success` | `B_COURSE` | `BASE` | `N3-EMI` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 53 |
| `tour8_clutch` | `B3` | `BASE` | `N6-HEMROI` | `TOUR_8_ATTEINT` | 8 | 50.0 % | 110 |
| `v73_patron_dismantle` | `B3` | `BASE` | `N4-HRIM` | `TOUR_8_ATTEINT` | 8 | 31.8 % | 72 |

## Référentiel d'Évaluation V8.1 (`V8.1-Blanc` — Cible 50 % Double Horizon T8)

- **Couverture** : `394` assises orientées · `18912` parties de base B2 en Double Horizon T8.

### 1. Synthèse des Critères Directeurs V8.1 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 480 (V8.1-Blanc) | **690.15** | `[679.35 ; 700.95]` | **REJECTED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 62 | **86.27** | `[84.92 ; 87.62]` | **REJECTED** |
| `C1_3_INTERRUPTS_ETAPE5` | `AXE_1` | Zéro interruption de choix en Étape 5 (0 Défenseur couché) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_5_ZERO_FRAPPE_BLANC` | `AXE_1` | Zéro Frappe à blanc (blank_strikes_pct == 0.0 %) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_6_ZERO_SOMMEIL_BLANC` | `AXE_1` | 0.0 % de Sommeil du Patron sur le Cœur V8.1 à blanc | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %) | **25.19** | `[24.66 ; 25.72]` | **REJECTED** |
| `C2_2_CVAR20` | `AXE_2` | Plancher des 20 % pires parties CVaR 20 % dans [25.0 %, 40.0 %] | **10.68** | `[10.05 ; 11.38]` | **REJECTED** |
| `C2_3_EFFONDREMENT_ZERO` | `AXE_2` | Effondrement total (0 arbre debout) <= 6.0 % | **0.75** | `[0.75 ; 0.75]` | **VALIDATED** |
| `C2_4_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **1.39** | `[1.25 ; 1.53]` | **INCONCLUSIVE** |
| `C2_5_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 5.0 pts | **14.62** | `[13.73 ; 15.51]` | **REJECTED** |
| `C2_6_ECART_PEUPLES_M4_1` | `AXE_2` | Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts | **4.38** | `[4.38 ; 4.38]` | **VALIDATED** |
| `C2_7_COMPETENCE_B2_B1` | `AXE_2` | Gain de coopération B2 - B1 >= +12.0 pts | **10.76** | `[10.41 ; 11.11]` | **REJECTED** |
| `C2_8_ALPHA_B3_B2` | `AXE_2` | Avantage du planificateur B3 - B2 <= +2.50 pts | **5.88** | `[5.55 ; 6.22]` | **REJECTED** |
| `C3_1_TOUR8_ARRIVEE` | `AXE_3` | Parties arrivant au Tour 8 dans [80.0 %, 95.0 %] | **99.99** | `[99.99 ; 99.99]` | **REJECTED** |
| `C3_2_ECLAIRS_T1_T4_B2` | `AXE_3` | Victoires éclairs T1–T4 sous B2 <= 1.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_3_ECLAIRS_T1_T4_COURSE` | `AXE_3` | Victoires éclairs T1–T4 sous B_Course <= 5.0 % | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C3_4_MACHINES_P4_T5` | `AXE_3` | Machines survivantes en p >= 4 fin Tour 5 >= 50.0 % | **56.39** | `[56.39 ; 56.39]` | **VALIDATED** |
| `C3_5_PERTES_ACTE3` | `AXE_3` | Part des pertes à l'Acte 3 (T6–T8) >= 50.0 % | **41.14** | `[40.86 ; 41.27]` | **REJECTED** |
| `C3_6_SAUT_ATTAQUES_T6` | `AXE_3` | Saut d'attaques effectives (T2–5 -> T6–8) >= +0.70 frappe/tour | **0.55** | `[0.55 ; 0.55]` | **REJECTED** |
| `C3_7_PARADOXE_EVEIL` | `AXE_3` | Gain Double Horizon Éveil E[Clôture - T8] >= +3.5 pts | **36.36** | `[36.36 ; 36.36]` | **VALIDATED** |
| `C3_8_RENDEMENT_SOUCHES_M7_2` | `AXE_3` | Rendement final des Souches M7.2 >= 55.0 % | **36.43** | `[36.43 ; 36.43]` | **REJECTED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Dilemmes du Cœur

- **Gestes/partie** : **690.1** (`[679.4 ; 701.0]`, soit **+3.2 %** vs V7.4 `669`).
- **Gestes/tour** : **86.3** · **Gestes/décision** : **4.71** · **Interruptions Étape 5** : **0** · **Violations M11.1** : **0** · **Frappes à blanc** : `0.0 %`.
- **Dilemmes natifs** : Oiseau Marche `39.9 %` · Vigie hors O `79.7 %` · Accalmie Acte 2 Piège `69.2 %` vs Enraciner `30.8 %` · Éclosion sur Nid `32.0 %` · Maintien Rêve col. 1 Acte 2 `0.0 %`.
- **Modes des Rêves (2 places)** : Mode Dérive **`51.3 %`** (dont fallback 2 pions `13.4 %`) vs Mode Étouffement **`48.7 %`** · Auto-Repousse col. 1 `0.00/partie`.
- **Marche arrière (`E`)** : `2.07` Envoûtements/partie avec `E` (`31824` total) · Parés/Piégés `56.1 %` · Percées arrière `39.1 %` · Reculs effectifs `81.6 %` · Sur place `15.3 %`.

### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **25.19 %** (`[24.66 ; 25.72]`) · **CVaR 20 %** : **10.68 %** · **Effondrement 0 arbre** : **0.75 %** · **Dispersion brute** : `24.27 pts` (`22.77 pts` EB).
- **Échelle de compétence** : `B0 = 9.4` % · `B1 = 14.35` % · **`B2 − B1 = +10.76 pts`** (`[10.41 ; 11.11]`) · **`B3 − B2 = +5.88 pts`**.
- **Chiralité (`197` paires Direct/Miroir)** : écart moyen **1.39 pt** (max `4.61 pts`) · Débordements `col. 2 ↻` = `34320` vs `col. 5 ↺` = `36305`.
- **Shapley M4.1 à blanc (écart `4.38 pts`)** : `M`: **+1.81 pt** · `R`: **-2.49 pt** · `H`: **-2.42 pt** · `E`: **+0.73 pt** · `I`: **+1.89 pt** · `O`: **+0.47 pt**

### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Dynamique T1–T7

- **Acte 3** : `56.4 %` machines `p >= 4` fin T5 (`67.9 %` sur/à 1 du Dernier Rempart) · **41.1 %** des pertes en T6–T8 (`x1.17`) · saut `T2–5 -> T6–8` **`+0.55`** att. eff./tour · rendement Souches `36.4 %`.
- **Fins B2** : Tour 8 `100.0 %` · Sommeil `0.0 %` · Éveil `0.0 %` · **Gain Double Horizon M9.2** : **+36.36 pts** (Sommeil `+0.00`, Éveil `+36.36`).
- **Horloge des Rêves (calibrage F2 Sommeil)** : Fin T6 rang moyen **5.30** (`1.29` actifs, `0.00` enracinés) · Fin T7 rang moyen **5.13** (`1.32` actifs, `0.00` enracinés).
- **Postures** : `B_Course` fins anticipées `0.2 %` (réussie `43.0 %`, échouée T8 `21.1 %`) vs `B_Prepa` `26.7 %` (anticipées `0.0 %`).

| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |
| :--- | :---: | :---: | :---: | :--- |
| `A1_AVEC_I` | `30` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `A1_SANS_I` | `6` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `H_E_I` | `194` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `AUTRES` | `164` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |
| `GLOBAL` | `394` | **0.00 %** | **0.00 %** | `T1:0.0, T2:0.0, T3:0.0, T4:0.0, T5:0.0, T6:0.0, T7:0.0` |

### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)

| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |
| :--- | :---: | :---: | :---: | :---: |
| **SABOTAGE** | `0.94` | `0.06` | `0.01` | **18.2 %** |
| **REVE** | `3.21` | `0.52` | `0.11` | **21.0 %** |
| **INSECTE** | `16.71` | `1.69` | `0.51` | **30.3 %** |
| **PIEGEAGE** | `3.33` | `0.49` | `0.13` | **26.1 %** |
| **PARADE** | `14.38` | `1.86` | `0.50` | **26.8 %** |
| **ALERTE** | `30.02` | `0.49` | `0.09` | **18.7 %** |

| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | `M>R` | `GARDIEN` | `[2]` | **73.9 %** | **52.8 %** | `16.1 %` |
| `G2` | `R>M` | `GARDIEN` | `[1]` | **21.4 %** | **6.1 %** | `17.3 %` |
| `G3` | `M>O` | `GARDIEN` | `[1+1]` | **62.7 %** | **31.5 %** | `15.5 %` |
| `G4` | `O>M` | `GARDIEN` | `[1]` | **17.0 %** | **9.9 %** | `12.3 %` |
| `G5` | `R>O` | `GARDIEN` | `[1+1]` | **6.2 %** | **1.5 %** | `12.1 %` |
| `G6` | `O>R` | `GARDIEN` | `[1+1]` | **78.3 %** | **62.1 %** | `13.0 %` |
| `G7` | `M>H` | `GARDIEN` | `[1]` | **16.9 %** | **9.0 %** | `11.4 %` |
| `G8` | `M>E` | `GARDIEN` | `[1+1]` | **42.0 %** | **21.8 %** | `14.3 %` |
| `G9` | `R>H` | `GARDIEN` | `[2]` | **60.6 %** | **33.8 %** | `17.9 %` |
| `G10` | `R>E` | `GARDIEN` | `[1]` | **24.2 %** | **11.3 %** | `11.5 %` |
| `G11` | `O>H` | `GARDIEN` | `[1+1]` | **5.2 %** | **1.7 %** | `17.2 %` |
| `G12` | `O>E` | `GARDIEN` | `[1]` | **13.2 %** | **6.3 %** | `10.8 %` |
| `G13` | `M>I` | `GARDIEN` | `[1]` | **46.2 %** | **33.9 %** | `10.2 %` |
| `G14` | `R>I` | `GARDIEN` | `[1+1]` | **87.4 %** | **68.2 %** | `16.1 %` |
| `G15` | `O>I` | `GARDIEN` | `[2]` | **74.9 %** | **63.7 %** | `11.1 %` |
| `R1` | `H>E` | `REVE` | `[1+1]` | **86.1 %** | **0.2 %** | `29.0 %` |
| `R2` | `E>H` | `REVE` | `[1]` | **2.0 %** | **0.0 %** | `20.0 %` |
| `R3` | `H>M` | `REVE` | `[2]` | **85.8 %** | **0.1 %** | `29.8 %` |
| `R4` | `H>R` | `REVE` | `[1]` | **42.1 %** | **0.1 %** | `25.6 %` |
| `R5` | `H>O` | `REVE` | `[1]` | **40.0 %** | **0.0 %** | `25.7 %` |
| `R6` | `H>I` | `REVE` | `[1+1]` | **76.6 %** | **0.2 %** | `28.7 %` |
| `R7` | `E>M` | `REVE` | `[1+1]` | **47.0 %** | **0.0 %** | `30.1 %` |
| `R8` | `E>R` | `REVE` | `[1+1]` | **46.4 %** | **0.1 %** | `31.3 %` |
| `R9` | `E>O` | `REVE` | `[2]` | **37.2 %** | **0.0 %** | `32.1 %` |
| `R10` | `E>I` | `REVE` | `[1]` | **14.2 %** | **0.0 %** | `27.9 %` |
| `M1` | `I>M` | `CROISSANCE` | `[1+1]` | **100.0 %** | **20.8 %** | `10.1 %` |
| `M2` | `I>R` | `CROISSANCE` | `[1]` | **100.0 %** | **9.1 %** | `29.4 %` |
| `M3` | `I>O` | `CROISSANCE` | `[1]` | **100.0 %** | **11.0 %** | `30.2 %` |
| `M4` | `I>H` | `CROISSANCE` | `[1+1]` | **100.0 %** | **18.3 %** | `8.9 %` |
| `M5` | `I>E` | `CROISSANCE` | `[2]` | **100.0 %** | **15.2 %** | `16.8 %` |

### Étape — `02_coordination_paravent_5_regimes`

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

### Étape — `03_agentivite_7_boussoles_jumelles`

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

### Étape — `04_micro_forks_causaux_v8_1`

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
