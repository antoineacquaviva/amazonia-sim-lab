# Dossier d'Analyse IA — Campagne `campagne_v8_1_audit_difficulte_coupes` (`V8.1`)

## Pièces jointes recommandées pour l'IA analyste
- **`docs/sources_v8/regles_coeur_v8_1.md`** (règles complètes du Cœur V8.1)
- **`docs/sources_v8/referentiel_evaluation_v8_1.md`** (critères d'évaluation & cibles V8.1)
- **`DONNEES_COMPLETES_campagne_v8_1_audit_difficulte_coupes.json`** (100 % des données brutes agrégées non tronquées de cette campagne)

## 1. Objectif & Protocole de la campagne
- **Identifiant** : `campagne_v8_1_audit_difficulte_coupes`
- **Description** : Campagne #3 (Sandbox Antigravity) — Audit Difficulté, Coupes d'Arbres & Le Patron V8.1 sur les 394 assises orientées : origine des machines, 6 causes racines, 7 boucliers défensifs, autopsie du Patron Acte 2 vs Acte 3, échelle B0→B3 et 5 leviers CRN.
- **Généré (UTC)** : `2026-12-09T09:53:11Z`
- **Socle de règles** : `V8_1` (`8.1.0`)
- **Châssis & Tuiles** : `P5_12233` (`1-2-2-3-3`, Bulldozer P2 / Abatteuse P3), `Mode 4 ALL_NEUTRE` (icônes et Repousses conservées, zéro texte recto).
- **Plan statistique** : `394` assises orientées (`197` paires chirales 3J–6J), Double Horizon (Édité vs Tour 8), appariement strict CRN et IC 95 % groupés par assise.

## 2. Questions d'analyse attendues
1. Dresse d'abord une synthèse décisionnelle en français naturel de jeu de société (avec intervalles de confiance à 95 % et distinction Horizon Édité vs Horizon Tour 8) en croisant ces résultats avec les règles V8.1 jointes.
2. Anatomie des pertes d'arbres : quelles origines de machines (`PARAVENT_JOUEUR`, `BONUS_MAX2D6`, `PATRON`) et quelles causes tactiques racines (`C1..C6`), colonnes (1→6), parcelles (p1→p5) et Actes (1/2/3) expliquent la majorité des coupes d'arbres et coupes rases ?
3. Protection des Défenseurs : quel est l'apport réel des 7 boucliers (Parades pures, Parades Essaim, Piège perso, Croc et % de 2es frappes sauvées, Étouffement Rêves, Sabotages, Repousse), qu'est-ce qui distingue les parties `SURVIE_HAUTE` des `EFFONDREMENT_0`, et quelle part de difficulté relève de la compétence/information (`B0 → B1 → B2 → B2_OPEN → B3`) ?
4. Autopsie du Patron & leviers § 6 : comment se compare l'efficacité du Patron entre Acte 2 et Acte 3 jumelé (combos cassés par Piège/Croc/Rêve, démontages), et quel calibrage parmi les 5 leviers CRN (`L1..L5`) rapproche le mieux la survie de la cible 50 % à blanc ?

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

# Rapport d'analyse — `campagne_v8_1_audit_difficulte_coupes`

- **Campagne** : `campagne_v8_1_audit_difficulte_coupes` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-09T09:53:11Z` | **Mode** : `4` | **Parties simulées** : `1 182`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v8_1_audit_difficulte_coupes.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v8_1_audit_difficulte_coupes.json`

## 1. Alertes automatiques d'équilibrage

- **🔴 CRITIQUE** (`SURVIE_BASSE`) : Survie globale très basse (25.2 % < 45 %).
- **🔴 CRITIQUE** (`CVAR20_CRITIQUE`) : Queue basse critique : CVaR20 = 10.8 % (< 22 %).
- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.1 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (13.7 pts : 3J=15.8% vs 6J=29.5%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-EMR à 1.0 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (42.6 pts : N3-EMR=1.0% vs N5-HOMIE=43.6%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (4.72 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 25.2 % |
| Queue basse CVaR20 | 10.8 % |
| Fin Tour 8 | 99.9 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.1 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 8.00 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 25.2 % | 25.1 % | -0.03 pts (`IC95 [-0.07, +0.02] pts`) |
| Queue basse CVaR20 | 10.8 % | 10.8 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.3 % | 0.34 pts |
| Durée moyenne | 8.00 tours | 8.00 tours | +0.00 tours |
| Gestes physiques / partie | 692.9 | 692.9 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `1` parties (`0.1 %` du total) — survie à la clôture `47.7 %` → survie au Tour 8 `18.2 %` (usure post-victoire `-29.55 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 39.78 (74.2 %) / 39.79 | 0.0 % | 1.64 / 1.64 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.38` · Rêves `0.00` · Nids `0.26`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.1 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.1 % · T7: 0.0 %
- **Fin normale Tour 8** : `99.9 %` | **Effondrement (`0` arbre)** : `0.3 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `108` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `0.9 %` · Survie moyenne = `19.5 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 42 | 21.8 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 360 | 21.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 780 | 26.8 % | 99.9 % | 0.0 % | 0.1 % | 0.00 % |
| Animaux sauvages `a=0` | 6 | 22.2 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 108 | 19.5 % | 99.1 % | 0.0 % | 0.9 % | 0.00 % |
| Animaux sauvages `a=2` | 432 | 22.3 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 636 | 28.1 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 1 | `+13.00` | `+13.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Éveil de la Forêt | 1 | `+13.00` | `+13.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T6` | 1 | `+13.00` | `+13.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `2.00` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `3.07` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `1.02` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.29` · *La fumée du cigare (Rêves)* `0.43` · *Nids* `0.30` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `1.18` (survie `21.2 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.74` (survie `18.3 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 1182 | 25.2 % | 10.8 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 120 | 15.8 % | 4.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 4J | 270 | 20.2 % | 7.9 % | 99.6 % | 0.0 % | 0.4 % | 0.0 % |
| 5J | 432 | 27.2 % | 14.2 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 360 | 29.5 % | 18.6 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EMR` | `N3-EMR` | 3 | 1.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 3 | 6.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-ERM` | `N3-EMR` | 3 | 7.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HIMR` | `N4-HMRI` | 3 | 7.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRM` | `N3-HMR` | 3 | 8.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EOM` | `N3-EMO` | 3 | 9.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-EMRI` | `N4-EMRI` | 3 | 9.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HIME` | `N4-HEMI` | 3 | 9.8 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N5-HOMIE` | `N5-HEMOI` | 3 | 43.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HIOMR` | `N5-HMROI` | 3 | 43.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEMOR` | `N6-HEMROI` | 3 | 41.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOMRIE` | `N6-HEMROI` | 3 | 39.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HOIMR` | `N5-HMROI` | 3 | 39.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HRMOIE` | `N6-HEMROI` | 3 | 38.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEORM` | `N6-HEMROI` | 3 | 38.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EOMRI` | `N5-EMROI` | 3 | 38.2 % | 0.0 % | 0.0 % | 0.0 % |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v8_1_audit_difficulte_coupes.jsonl` (10 parties, 819 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B2` | `BASE` | `N4-HIME` | `TOUR_8_ATTEINT` | 8 | 15.9 % | 77 |
| `best_score` | `B2` | `BASE` | `N5-HOMIE` | `TOUR_8_ATTEINT` | 8 | 52.7 % | 82 |
| `eveil_success` | `B2` | `BASE` | `N4-HRIE` | `TOUR_8_ATTEINT` | 8 | 18.2 % | 71 |
| `tour8_clutch` | `B2` | `BASE` | `N4-HOIE` | `TOUR_8_ATTEINT` | 8 | 47.7 % | 71 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N4-HIMO` | `TOUR_8_ATTEINT` | 8 | 20.4 % | 77 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N6-HOMEIR` | `TOUR_8_ATTEINT` | 8 | 24.2 % | 100 |
| `collapse_worst` | `B2` | `BASE` | `N3-EMR` | `TOUR_8_ATTEINT` | 8 | 0.0 % | 53 |
| `best_score` | `B2` | `BASE` | `N5-HIOMR` | `TOUR_8_ATTEINT` | 8 | 47.3 % | 90 |
| `tour8_clutch` | `B2` | `BASE` | `N5-HEMOI` | `TOUR_8_ATTEINT` | 8 | 50.9 % | 89 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N6-HMEORI` | `TOUR_8_ATTEINT` | 8 | 33.3 % | 109 |

## Audit de Difficulté, Coupes d'Arbres & Le Patron V8.1

- **Référence B2 V8.1-Blanc** (`1182` parties / `394` assises) : survie éditée `24.82 %` (`24.79 %` à T8), **taux d'effondrement 0 arbre** `0.51 %`.
- **Volume de dégâts** : `40.33` Arbres abattus/partie (`38.915` Pions retirés du plateau/p, `16.047` Routes créées/p, `5.833` Coupes rases/p soit `32.66 %` des Arbres).

### 1. Origine des machines & 6 causes racines des coupes d'arbres (partition à 100 %)
| Origine machine | Engagements/p | Étouffées Rêve (%) | Piégées (%) | Parées (%) | Arbres/p | Part des Arbres coupés |
|---|---:|---:|---:|---:|---:|---:|
| Paravent joueur (min 2d6) | 34.765 | 2.2 % | 6.8 % | 33.5 % | 26.736 | **66.29 %** |
| Tirages bonus 1b/1c (max 2d6) | 10.76 | 4.6 % | 7.2 % | 17.7 % | 10.744 | **26.64 %** |
| Le Patron (inspection & Acte 3 jumelé) | 3.643 | 2.9 % | 6.8 % | 34.9 % | 2.85 | **7.07 %** |

| Cause tactique racine | Percées/p | Part Percées (%) | Arbres/p | Part Arbres coupés |
|---|---:|---:|---:|---:|
| `C1_BALAYAGE_MULTI_FRAPPES` — 2e+ frappe après balayage des Défenseurs (sans Piège) | 2.486 | 8.27 % | 4.503 | **11.16 %** |
| `C2_SURCHARGE_SEUIL_PLUS_1` — Surcharge Seuil +1 (colonnes 3, 4 ou 6) | 1.344 | 4.47 % | 1.86 | **4.61 %** |
| `C3_DEBORDEMENT_VOISIN` — Débordement latéral (col. 2 ↻ ou col. 5 ↺) | 1.064 | 3.54 % | 2.369 | **5.87 %** |
| `C4_REVERS_OU_MARCHE_ARRIERE` — Frappe Derrière / Revers / Marche arrière / Rabattement | 5.581 | 18.57 % | 6.692 | **16.59 %** |
| `C5_SOUS_EFFECTIF_PARTIEL` — Sous-effectif partiel (0 < force < Seuil) | 3.253 | 10.82 % | 4.821 | **11.95 %** |
| `C6_PARCELLE_OUVERTE_0_DEF` — Parcelle ouverte non défendue (0 Défenseur/Insecte) | 16.327 | 54.32 % | 20.085 | **49.8 %** |

### 2. Colonnes 1→6, Parcelles p1→p5 & Boucliers des Défenseurs
| Colonne | Percées/p | Arbres/p | Part Arbres (%) |
|---:|---:|---:|---:|
| Colonne `1` | 4.785 | 5.665 | 14.05 % |
| Colonne `2` | 3.554 | 5.647 | 14.0 % |
| Colonne `3` | 5.883 | 6.725 | 16.68 % |
| Colonne `4` | 6.396 | 8.056 | 19.97 % |
| Colonne `5` | 4.1 | 7.456 | 18.49 % |
| Colonne `6` | 5.338 | 6.781 | 16.81 % |

- **Boucliers par partie** : Parades pures `10.895`, Parades Essaim `3.569`, Piège perso `1.32`, Croc `1.978` (**2es frappes sauvées grâce au Piège/Croc : `2.4 %`**, soit `0.08`/partie), Étouffements Rêve `1.35`, Sabotages actifs `0.892`, Blocs Duel `2.801`, Souches relevées en Repousse `0.519`.

### 3. Autopsie du Patron (Acte 2 vs Acte 3 jumelé)
- **Acte 2 (T2–T5)** : `1.779` inspections/p → étouffées Rêve `0.044`, piégées `0.13`, parées `0.742`, **1.608 Arbres coupés/p**, `0.657` démontages/p.
- **Acte 3 (T6–T8 jumelé)** : `1.296` visites/p (`0.404` doubles combos A+B) → étouffées Rêve `0.061`, piégées `0.11` (combo cassé par Piège : `0.005`/p), **1.242 Arbres coupés/p** (dont `0.288` Arbres via balayage Abatteuse + percée Bulldozer), `0.38` démontages/p.

### 3b. Profil contrasté : Parties survivantes (≥45 %) vs Effondrements (0 Arbre)
| Issue | Parties (%) | Survie éd. | Arbres Actes 1-2 | Pièges/p | Étouff. Rêve/p | Sabotages/p | Coupes rases/p | Démontages Patron/p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SURVIE_HAUTE` | 2.79 % | 47.44 | 21.06 | 3.73 | 2.55 | 2.64 | 0.79 | 0.61 |
| `ZONE_MEDIANE` | 96.7 % | 24.29 | 24.02 | 3.29 | 1.32 | 0.84 | 5.96 | 1.05 |
| `EFFONDREMENT_0` | 0.51 % | 0.0 | 23.33 | 1.5 | 1.0 | 1.0 | 9.0 | 1.17 |

### 4. Décomposition maîtrise / information (`B0 → B1 → B2 → B2_OPEN → B3`)
- `B0`: `9.07 %` | `B1`: `13.6 %` (`+4.53` pts tactique) | `B2`: `25.54 %` (`+11.94` pts coordination) | `B2_OPEN`: `34.92 %` (`+9.38` pts coût du paravent) | `B3` (40 assises): `28.59 %` (`+2.38` pts planification).

### 5. Leviers de difficulté appariés CRN (§ 6 & Pont V8.0)
| Levier | Assises | Δ Édité (pts) [IC 95 %] | Δ T8 (pts) | Δ Effondrement (%) |
|---|---:|---|---:|---:|
| `L1_ABATTEUSE_SOFT_OPT_A` — Option A §6 : Abatteuse retire 1 Souche si déjà présente | 394 | +6.63 [+5.53, +7.73] | +6.70 | -0.51 % |
| `L2_MACHINES_DEPART_P1_P2` — Option B §6 : Départ reculé des machines P1 / P2 | 394 | +5.23 [+4.06, +6.40] | +5.31 | +0.25 % |
| `L3_COMBO_P1P2_ABATTEUSE_SOFT` — Combo Option A + Option B (P1/P2 + Abatteuse douce) | 394 | +15.71 [+14.48, +16.95] | +15.79 | -0.51 % |
| `L4_SANS_CAMPEMENT_SABOTAGE` — Contrefactuel : sans Campement / Sabotages | 394 | -2.53 [-3.27, -1.79] | -2.53 | -0.25 % |
| `L5_TEMOIN_REGLES_V8_0` — Témoin historique : socle V8.0 scellé | 394 | +48.57 [+47.33, +49.81] | +45.89 | -0.51 % |
