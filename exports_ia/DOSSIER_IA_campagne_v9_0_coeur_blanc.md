# Dossier d'Analyse IA — Campagne `campagne_v9_0_coeur_blanc` (`V9_0`)

## Pièces jointes recommandées pour l'IA analyste
- **`docs/sources_v9/regles_coeur_v9_0.md`** (règles complètes du Cœur V9_0)
- **`docs/sources_v9/referentiel_evaluation_v9_0.md`** (critères d'évaluation & cibles V9_0)
- **`DONNEES_COMPLETES_campagne_v9_0_coeur_blanc.json`** (100 % des données brutes agrégées non tronquées de cette campagne)

## 1. Objectif & Protocole de la campagne
- **Identifiant** : `campagne_v9_0_coeur_blanc`
- **Description** : Campagne intégrale du Cœur V9.0 scellé à Tuiles Neutres (V9.0-Blanc : 30 tuiles sans texte recto, 7 tours sur 6 tuiles Colonne évolutives, Patron dès T1, Défenseurs saboteurs au sac, 2 Pièges R, Piste des Gardiens 3×2 Parade/Furtivité/Entraide) sur les 394 assises orientées (197 paires chirales 3J-6J), Double Horizon T7, B0..B3, postures B2 / B_COURSE / B_PREPA, ablations CRN, 6 sondes V9_S1..V9_S6 et matrice Pré-Chantier Tuiles
- **Généré (UTC)** : `2026-12-10T07:44:11Z`
- **Socle de règles** : `V9_0` (`9.0.0`)
- **Châssis & Tuiles** : `P5_12233` (`1-2-2-3-3`, Bulldozer P2 / Abatteuse P3), `Mode 4 ALL_NEUTRE` (icônes et Repousses conservées, zéro texte recto).
- **Plan statistique** : `394` assises orientées (`197` paires chirales 3J–6J), Double Horizon (Édité vs Tour 7), appariement strict CRN et IC 95 % groupés par assise.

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

# Rapport d'analyse — `campagne_v9_0_coeur_blanc`

- **Campagne** : `campagne_v9_0_coeur_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-10T07:44:11Z` | **Mode** : `4` | **Parties simulées** : `19 306`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B0, B1, B2, B_COURSE, B_PREPA, B2_OPEN, B3`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_campagne_v9_0_coeur_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_campagne_v9_0_coeur_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.7 %).
- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (8.0 pts : 3J vs 6J).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-HOM à 32.6 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (28.2 pts : N3-HOM=32.6% vs N4-EIOR=60.8%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.73 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 48.9 % |
| Queue basse CVaR20 | 32.8 % |
| Fin Tour 8 | 99.3 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.7 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 6.99 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 48.9 % | 48.8 % | -0.06 pts (`IC95 [-0.08, -0.05] pts`) |
| Queue basse CVaR20 | 32.8 % | 32.8 % | -0.01 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.01 pts |
| Durée moyenne | 6.99 tours | 7.00 tours | +0.01 tours |
| Gestes physiques / partie | 411.2 | 411.2 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `137` parties (`0.7 %` du total) — survie à la clôture `63.5 %` → survie au Tour 8 `54.6 %` (usure post-victoire `-8.93 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 24.71 (46.1 %) / 24.73 | 0.2 % | 2.75 / 2.77 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `1.64` · Rêves `0.00` · Nids `0.38`

| Variante | Tables appariées | `B3 - B2` Jeu édité | `B3 - B2` Tour 8 |
|---|---:|---:|---:|
| `BASE` | 394 | +1.31 pts | +1.31 pts |

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.5 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 0.2 % · T7: 0.0 %
- **Fin normale Tour 8** : `99.5 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `288` parties)** : Éveil Acte 1 (`T1–T4`) = `0.35 %` · Éveil total = `2.8 %` · Survie moyenne = `48.8 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 112 | 51.7 % | 98.2 % | 0.0 % | 1.8 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 960 | 52.5 % | 99.6 % | 0.0 % | 0.4 % | 0.10 % |
| `2` Peuple(s) onirique(s) | 2080 | 52.6 % | 99.5 % | 0.0 % | 0.5 % | 0.00 % |
| Animaux sauvages `a=0` | 16 | 47.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 288 | 48.8 % | 97.2 % | 0.0 % | 2.8 % | 0.35 % |
| Animaux sauvages `a=2` | 1152 | 51.0 % | 99.5 % | 0.0 % | 0.5 % | 0.00 % |
| Animaux sauvages `a=3` | 1696 | 54.3 % | 99.8 % | 0.0 % | 0.2 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 17 | `+4.12` | `+4.0` | 2.67 | 3.00 | 88.2 % | 11.8 % | 0.0 % |
| Éveil de la Forêt | 17 | `+4.12` | `+4.0` | 2.67 | 3.00 | 88.2 % | 11.8 % | 0.0 % |
| Déclenchée au `T4` | 1 | `+5.00` | `+5.0` | 0.00 | 0.00 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T5` | 8 | `+5.00` | `+5.5` | 2.93 | 4.25 | 87.5 % | 12.5 % | 0.0 % |
| Déclenchée au `T6` | 8 | `+3.12` | `+3.0` | 2.36 | 4.25 | 87.5 % | 12.5 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `3.65` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `1.79` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.80` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.35` · *La fumée du cigare (Rêves)* `0.27` · *Nids* `0.17` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `0.83` (survie `52.8 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.74` (survie `50.8 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 3152 | 40.2 % | 27.4 % | 99.9 % | 0.0 % | 0.1 % | 0.0 % |
| `B1` | 3152 | 44.9 % | 33.1 % | 99.6 % | 0.0 % | 0.4 % | 0.0 % |
| `B2` | 3152 | 52.5 % | 40.7 % | 99.5 % | 0.0 % | 0.5 % | 0.0 % |
| `B2_OPEN` | 3152 | 64.3 % | 52.0 % | 99.5 % | 0.0 % | 0.5 % | 0.0 % |
| `B3` | 394 | 54.5 % | 41.6 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| `B_COURSE` | 3152 | 47.6 % | 34.6 % | 97.2 % | 0.0 % | 2.8 % | 0.0 % |
| `B_PREPA` | 3152 | 43.0 % | 28.8 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Audit anti-stratégies dégénérées (`B3 MCTS` vs `B2`)

- **Écart moyen `B3 - B2`** : +1.31 pts (sur 394 tables appariées CRN)
- **Décalage des fins (`B3 - B2`)** : tour_8: +0.5 pts, sommeil: +0.0 pts, eveil: -0.5 pts, effondrement: -0.0 pts
- **Assises où B3 exploite le plus l'écart** :
  - `N4-HIMO` : B3=63.6 % vs B2=27.3 % (`+36.4 pts`)
  - `N4-HMEI` : B3=56.8 % vs B2=29.5 % (`+27.3 pts`)
  - `N4-HOIR` : B3=56.8 % vs B2=29.5 % (`+27.3 pts`)
  - `N4-ERMI` : B3=70.5 % vs B2=45.5 % (`+25.0 pts`)
  - `N6-HEORMI` : B3=72.7 % vs B2=48.5 % (`+24.2 pts`)

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 1960 | 42.7 % | 24.8 % | 97.2 % | 0.0 % | 2.8 % | 0.0 % |
| 4J | 4410 | 47.8 % | 30.3 % | 99.1 % | 0.0 % | 0.9 % | 0.0 % |
| 5J | 7056 | 49.7 % | 34.5 % | 99.6 % | 0.0 % | 0.4 % | 0.0 % |
| 6J | 5880 | 50.7 % | 37.2 % | 99.8 % | 0.0 % | 0.2 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-HOM` | `N3-HMO` | 8 | 32.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 8 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 8 | 36.7 % | 0.0 % | 12.5 % | 0.0 % |
| `N3-EOM` | `N3-EMO` | 8 | 39.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 8 | 40.5 % | 0.0 % | 12.5 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 8 | 41.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-EMR` | `N3-EMR` | 8 | 42.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOR` | `N3-HRO` | 8 | 42.0 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-EIOR` | `N4-EROI` | 8 | 60.8 % | 0.0 % | 12.5 % | 0.0 % |
| `N4-EORI` | `N4-EROI` | 8 | 60.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EROIM` | `N5-EMROI` | 8 | 60.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HROEI` | `N5-HEROI` | 8 | 60.0 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HMRIOE` | `N6-HEMROI` | 8 | 59.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIEMOR` | `N6-HEMROI` | 8 | 59.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-EIRMO` | `N5-EMROI` | 8 | 58.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HORI` | `N4-HROI` | 8 | 58.8 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 191628 | `INFILTRER_SABOTAGE` | 34.3 % | 0.84 | OK |
| `eclosion_nid_4_3a` | 184147 | `ADJACENT` | 57.6 % | 0.89 | OK |
| `mammifere_duel_2` | 107192 | `PASSER` | 70.7 % | 0.87 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 48661 | `ANCRAGE_346` | 53.4 % | 1.00 | OK |
| `oiseau_vigie_1_3` | 109759 | `RAYON_ALLIE` | 78.5 % | 0.75 | OK |
| `sabotage_cible_4_2` | 53364 | `ABATTEUSE` | 57.2 % | 0.98 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_campagne_v9_0_coeur_blanc.jsonl` (18 parties, 946 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `collapse_worst` | `B_PREPA` | `BASE` | `N3-HRE` | `TOUR_7_ATTEINT` | 7 | 0.0 % | 42 |
| `best_score` | `B2_OPEN` | `BASE` | `N4-HIRE` | `TOUR_7_ATTEINT` | 7 | 84.1 % | 53 |
| `eveil_success` | `B_COURSE` | `BASE` | `N4-HEOI` | `TOUR_7_ATTEINT` | 7 | 61.4 % | 52 |
| `tour8_clutch` | `B_COURSE` | `BASE` | `N4-HEMR` | `TOUR_7_ATTEINT` | 7 | 50.0 % | 50 |
| `b3_vs_b2_outlier` | `B3` | `BASE` | `N4-HIMO` | `TOUR_8_ATTEINT` | 8 | 11.4 % | 69 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N3-HMO` | `TOUR_7_ATTEINT` | 7 | 24.2 % | 33 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N4-HRME` | `TOUR_7_ATTEINT` | 7 | 47.7 % | 50 |
| `collapse_worst` | `B_PREPA` | `BASE` | `N4-EOMI` | `TOUR_7_ATTEINT` | 7 | 2.3 % | 53 |
| `best_score` | `B2_OPEN` | `BASE` | `N4-ERIO` | `TOUR_7_ATTEINT` | 7 | 79.5 % | 54 |
| `eveil_success` | `B_COURSE` | `BASE` | `N5-HRIME` | `TOUR_7_ATTEINT` | 7 | 70.9 % | 59 |
| `tour8_clutch` | `B3` | `BASE` | `N4-HEMR` | `TOUR_7_ATTEINT` | 7 | 50.0 % | 47 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N3-MRI` | `TOUR_7_ATTEINT` | 7 | 60.6 % | 37 |
| `v65_duel_lock_enter_leave` | `B2` | `BASE` | `N5-HEIOM` | `TOUR_7_ATTEINT` | 7 | 65.5 % | 64 |
| `collapse_worst` | `B_COURSE` | `BASE` | `N3-HEM` | `TOUR_7_ATTEINT` | 7 | 9.1 % | 42 |
| `best_score` | `B2_OPEN` | `BASE` | `N6-HERIOM` | `TOUR_7_ATTEINT` | 7 | 81.8 % | 84 |
| `eveil_success` | `B2_OPEN` | `BASE` | `N3-EIO` | `TOUR_7_ATTEINT` | 7 | 75.8 % | 41 |
| `tour8_clutch` | `B2_OPEN` | `BASE` | `N4-HEMR` | `TOUR_7_ATTEINT` | 7 | 50.0 % | 56 |
| `v73_patron_dismantle` | `B2` | `BASE` | `N5-HREMI` | `TOUR_7_ATTEINT` | 7 | 50.9 % | 60 |

## Référentiel d'Évaluation V9.0 (`V9.0-Blanc` — 7 Tours, Cible <= 450 Gestes & Survie 45–55 %)

- **Couverture** : `394` assises orientées · `3152` parties de base B2 en Double Horizon.

### 1. Synthèse des Critères Directeurs V9.0 (avec IC95)

| ID | Axe | Critère | Observé | IC 95 % | Statut |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `C1_1_GESTES_PARTIE` | `AXE_1` | Gestes physiques par partie <= 450 (plafond strict 480, V9.0-Blanc) | **403.96** | `[396.72 ; 411.20]` | **VALIDATED** |
| `C1_2_GESTES_TOUR` | `AXE_1` | Gestes physiques par tour de table <= 64 | **57.77** | `[56.74 ; 58.80]` | **VALIDATED** |
| `C1_3_GESTES_JOUEUR_TOUR` | `AXE_1` | Gestes physiques par joueur et par tour <= 13 | **11.90** | `[11.87 ; 11.94]` | **VALIDATED** |
| `C1_4_PURETE_M11_1` | `AXE_1` | Zéro défaut d'invariant physique M11.1 & mem_debt == 0 | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_5_ZERO_FRAPPE_BLANC` | `AXE_1` | Zéro Frappe à blanc (blank_strikes_pct == 0.0 %) | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C1_6_ZERO_SOMMEIL_BLANC` | `AXE_1` | 0.0 % de Sommeil du Patron sur le Cœur V9 à blanc | **0.00** | `[0.00 ; 0.00]` | **VALIDATED** |
| `C2_1_SURVIE_B2` | `AXE_2` | Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %) | **52.55** | `[52.13 ; 52.98]` | **VALIDATED** |
| `C2_2_CVAR20` | `AXE_2` | Queue basse CVaR 20 % dans [25.0 %, 38.0 %] | **40.71** | `[39.65 ; 41.56]` | **REJECTED** |
| `C2_3_EFFONDREMENT_ZERO` | `AXE_2` | Effondrement total (0 arbre) dans [0.5 %, 5.0 %] | **0.00** | `[0.00 ; 0.00]` | **REJECTED** |
| `C2_4_CHIRALITE` | `AXE_2` | Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt | **3.05** | `[2.76 ; 3.33]` | **REJECTED** |
| `C2_5_AMPLITUDE_N` | `AXE_2` | Amplitude entre tailles 3J..6J (M10.1) <= 5.5 pts | **8.64** | `[6.97 ; 10.30]` | **REJECTED** |
| `C2_6_ECART_PEUPLES_M4_1` | `AXE_2` | Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts | **6.34** | `[6.34 ; 6.34]` | **REJECTED** |
| `C3_1_TOUR7_ARRIVEE` | `AXE_3` | Parties arrivant au Tour 7 dans [85.0 %, 97.0 %] | **99.46** | `[99.21 ; 99.71]` | **REJECTED** |
| `C3_2_EVEIL_TAUX` | `AXE_3` | Fins par Éveil de la Forêt dans [3.0 %, 15.0 %] | **0.54** | `[0.29 ; 0.79]` | **REJECTED** |
| `C3_3_ABATTUS_T5_T7` | `AXE_3` | Part des arbres abattus aux Tours 5 à 7 >= 48.0 % | **34.31** | `[33.92 ; 34.60]` | **REJECTED** |
| `C4_1_DECLENCHEURS_PRE_CHANTIER` | `AXE_3` | Min allumages/partie (Parade/Furtivité/Entraide, A>=1) >= 2.5 | **2.76** | `[2.76 ; 2.76]` | **VALIDATED** |

### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Gestes par Étape

- **Gestes/partie** : **404.0** (`[396.7 ; 411.2]`, soit **-39.6 %** vs V7.4 `669`) · **Gestes/tour** : **57.8** · **Gestes/joueur/tour** : **11.90**.
- **Ventilation des gestes par étape** : É1=`77.4` · É2=`65.2` · É3=`28.7` · É4=`203.4` · É5=`29.2` · **Gestes/décision** : **3.61** · **Violations M11.1** : **0** · **Frappes à blanc** : `0.0 %`.
- **Modes des Rêves (2 places)** : Mode Dérive **`77.0 %`** (dont fallback 2 pions `6.4 %`) vs Mode Étouffement **`23.0 %`** · Auto-Repousse col. 1 `0.00/partie`.
- **Marche arrière (`E`)** : `1.10` Envoûtements/partie avec `E` (`2807` total) · Parés/Piégés `45.5 %` · Percées arrière `51.8 %` · Reculs effectifs `94.4 %` · Sur place `3.1 %`.

### 3. Axe 2 — Équilibre sur les Assises Orientées, Chiralité & Shapley des 6 Peuples

- **Survie B2 (éditée)** : **52.55 %** (`[52.13 ; 52.98]`) · **CVaR 20 %** : **40.71 %** · **Effondrement 0 arbre** : **0.00 %** · **Dispersion brute** : `28.22 pts` (`0.00 pts` EB).
- **Échelle de compétence** : `B0 = 40.28` % · `B1 = 45.02` % · **`B2 − B1 = +8.14 pts`** (`[7.13 ; 9.15]`) · **`B3 − B2 = +2.02 pts`**.
- **Tailles (`3J..6J`)** : amplitude **8.64 pts** (`3J`: **45.69 %** · `4J`: **52.11 %** · `5J`: **53.25 %** · `6J`: **54.33 %**).
- **Chiralité (`197` paires Direct/Miroir)** : écart moyen **3.05 pt** (max `8.71 pts`).
- **Shapley M4.1 à blanc (écart `6.34 pts`)** : `M`: **-2.66 pt** · `R`: **+3.68 pt** · `H`: **-2.45 pt** · `E`: **-1.61 pt** · `I`: **+1.80 pt** · `O`: **+1.24 pt**

### 4. Axe 3 — Pacing 7 Tours, Patron dès T1, Saboteurs au Sac & Pièges Reptiles

- **Horizon Tour 7 & Double Horizon** : Tour 7 `99.5 %` · Sommeil `0.0 %` · Éveil `0.5 %` · Gain Double Horizon **+9.64 pts**.
- **Courbe des Arbres abattus (`T1..T7`, /partie)** : T1:`5.85` · T2:`4.24` · T3:`3.90` · T4:`3.56` · T5:`3.29` · T6:`3.01` · T7:`2.86` → Part **Tours 5–7** = **`34.3 %`** (édité `34.3 %`) · Machines sur Dernier Rempart fin T4 = `1.15`/partie.
- **Patron T1, Saboteurs & Pièges R** : Patron `1.79` tirages / `1.25` sanctions / `0.80` démontages · Saboteurs `4.11` infiltrations / `3.52` résolus · Pièges R (tables avec `R`) `2.40` poses, `0.22` déplacements, `2.17` déclenchements.
- **Postures** : `B_Course` fins anticipées `3.8 %` (`66.9 %`) vs `B_Prepa` `42.9 %`.

### 5. Audit Pré-Chantier Tuiles V9.0 — Matrice des 3 Déclencheurs (`Parade` / `Furtivité` / `Entraide`, `A ≥ 1`)

- **Plancher observé (toutes strates `A ≥ 1`)** : **`2.76`** allumages/partie sur `SANS_R:FURTIVITE` (cible `>= 2.5`).

| Strate (`A ≥ 1`) | Assises | Parade (allum./incl.) | Furtivité (allum./incl.) | Entraide (allum./incl.) |
| :--- | :---: | :---: | :---: | :---: |
| `GLOBAL_A_POS` | `392` | **8.37** / `3.02` | **5.29** / `2.81` | **14.68** / `3.13` |
| `3J` | `38` | **4.74** / `1.41` | **2.92** / `1.42` | **8.94** / `2.34` |
| `4J` | `90` | **7.26** / `2.42` | **4.06** / `1.96` | **11.93** / `2.54` |
| `5J` | `144` | **8.60** / `3.12` | **5.41** / `2.90` | **15.07** / `3.16` |
| `6J` | `120` | **10.09** / `3.86` | **6.81** / `3.80` | **18.10** / `3.79` |
| `AVEC_R` | `320` | **8.49** / `2.98` | **5.86** / `3.45` | **15.12** / `3.11` |
| `SANS_R` | `72` | **7.83** / `3.19` | **2.76** / `0.00` | **12.76** / `3.23` |
| `AVEC_O` | `320` | **8.84** / `3.12` | **5.42** / `2.83` | **15.39** / `3.83` |
| `SANS_O` | `72` | **6.28** / `2.58` | **4.69** / `2.73` | **11.54** / `0.00` |
| `AVEC_I` | `318` | **8.84** / `3.06` | **5.55** / `2.95` | **15.49** / `3.10` |
| `SANS_I` | `74` | **6.34** / `2.86` | **4.16** / `2.22` | **11.20** / `3.25` |

### 6. Sondes Causales `V9_S1..V9_S6` (CRN Apparié) & Grille de Décision § 5

| ID Sonde | Modification | Assises | Survie | Delta vs Base V9.0 (`IC95`) | Part `T5–T7` | `Éveil` | `0` Arbre |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `V9_S1_DEPART_AVANCE_P3_P4` | Départ avancé (Bulldozer p=3, Abatteuse p=4) | `394` | **43.56 %** | **-9.47 pts** `[-10.25 ; -8.69]` | `32.9 %` | `0.8 %` | `0.00 %` |
| `V9_S2_DEPART_RECULE_P1_P2` | Départ reculé (Bulldozer p=1, Abatteuse p=2) | `394` | **60.48 %** | **+7.44 pts** `[+6.82 ; +8.07]` | `38.7 %` | `0.1 %` | `0.00 %` |
| `V9_S3_PISTE_3_TACTIQUES` | Grille Option B à 3 tactiques (4 Incursions → 4 Pilonnages) | `394` | **55.39 %** | **+2.36 pts** `[+1.72 ; +3.01]` | `30.1 %` | `0.8 %` | `0.00 %` |
| `V9_S4_REPTILES_3_PIEGES` | Réserve de R portée à 3 Pièges (1 fondateur + 2 réserve) | `320` | **54.50 %** | **+0.31 pts** `[+0.11 ; +0.51]` | `33.1 %` | `0.6 %` | `0.00 %` |
| `V9_S5_SANS_SABOTAGE_SAC` | Sans infiltration de Défenseurs au sac à l'Accalmie | `394` | **49.07 %** | **-3.96 pts** `[-4.60 ; -3.33]` | `36.2 %` | `0.5 %` | `0.00 %` |
| `V9_S6_PATRON_SANS_COUPE_RASE` | Patron sans Coupe rase punitive (démontage maintenu) | `394` | **53.84 %** | **+0.81 pts** `[+0.23 ; +1.39]` | `32.8 %` | `0.5 %` | `0.00 %` |

- **Verdict Grille de Décision § 5** : `AJUSTEMENT_INTERMEDIAIRE_PAR_SONDES` · `Shapley(R) = 3.68 pts`.
