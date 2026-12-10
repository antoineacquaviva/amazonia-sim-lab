# Dossier d'Analyse IA — Campagne `audit_agentivite_v9_0_blanc` (`V9_0`)

## Pièces jointes recommandées pour l'IA analyste
- **`docs/sources_v9/regles_coeur_v9_0.md`** (règles complètes du Cœur V9_0)
- **`docs/sources_v9/referentiel_evaluation_v9_0.md`** (critères d'évaluation & cibles V9_0)
- **`DONNEES_COMPLETES_audit_agentivite_v9_0_blanc.json`** (100 % des données brutes agrégées non tronquées de cette campagne)

## 1. Objectif & Protocole de la campagne
- **Identifiant** : `audit_agentivite_v9_0_blanc`
- **Description** : Audit complet sur le Cœur V9.0 scellé à Tuiles Neutres (V9.0-Blanc, 394 assises orientées 3J-6J) de la Palette de Choix dans l'Instant et de l'Agentivité Stratégique par Joueur (7 boussoles compétentes sur parties jumelles à dés et partenaires B2 constants + témoin passif B0, vérification de fin de l'hégémonie Sabotage).
- **Généré (UTC)** : `2026-12-10T07:53:56Z`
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

# Rapport d'analyse — `audit_agentivite_v9_0_blanc`

- **Campagne** : `audit_agentivite_v9_0_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-10T07:53:56Z` | **Mode** : `4` | **Parties simulées** : `394`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_audit_agentivite_v9_0_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_audit_agentivite_v9_0_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.8 %).
- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (6.4 pts : 3J vs 6J).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N5-HERMO à 25.4 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (47.3 pts : N5-HERMO=25.4% vs N4-HIOE=72.7%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.70 > 1.8).
- **🟠 VIGILANCE** (`PALETTE_RAIL_ELEVE`) : Moments sur rail unique fréquents (59.0 % > 55 %, 1.42 familles crédibles/décision).
- **🟠 VIGILANCE** (`FINS_PEU_ORIENTABLES`) : Faible orientabilité individuelle des fins (4.4 % < 10 % à dés identiques).
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_M`) : Peuple Montagnes (M) : seulement 1.85 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_R`) : Peuple Rivières (R) : seulement 1.97 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_H`) : Peuple Humains (H) : seulement 2.05 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_E`) : Peuple Entités (E) : seulement 2.12 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_I`) : Peuple Insectes (I) : seulement 1.92 boussoles viables sur 7.
- **🟠 VIGILANCE** (`PEUPLE_ETROIT_O`) : Peuple Oiseau (O) : seulement 1.95 boussoles viables sur 7.

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 52.1 % |
| Queue basse CVaR20 | 40.2 % |
| Fin Tour 8 | 99.2 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.8 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 6.99 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 52.1 % | 52.1 % | -0.03 pts (`IC95 [-0.05, +0.00] pts`) |
| Queue basse CVaR20 | 40.2 % | 40.2 % | +0.00 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 6.99 tours | 7.00 tours | +0.01 tours |
| Gestes physiques / partie | 403.8 | 403.8 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `3` parties (`0.8 %` du total) — survie à la clôture `63.9 %` → survie au Tour 8 `60.6 %` (usure post-victoire `-3.28 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 25.10 (46.8 %) / 25.11 | 0.0 % | 2.68 / 2.70 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.12` · Rêves `0.00` · Nids `0.57`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.8 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.8 % · T7: 0.0 %
- **Fin normale Tour 8** : `99.2 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `36` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `8.3 %` · Survie moyenne = `50.4 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 14 | 55.4 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 120 | 51.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 260 | 52.1 % | 98.8 % | 0.0 % | 1.1 % | 0.00 % |
| Animaux sauvages `a=0` | 2 | 57.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 36 | 50.4 % | 91.7 % | 0.0 % | 8.3 % | 0.00 % |
| Animaux sauvages `a=2` | 144 | 50.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=3` | 212 | 53.5 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 3 | `+1.33` | `+1.0` | 0.58 | 0.50 | 100.0 % | 0.0 % | 0.0 % |
| Éveil de la Forêt | 3 | `+1.33` | `+1.0` | 0.58 | 0.50 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T6` | 3 | `+1.33` | `+1.0` | 0.58 | 0.50 | 100.0 % | 0.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `2.33` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `1.85` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.82` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.37` · *La fumée du cigare (Rêves)* `0.28` · *Nids* `0.17` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `0.75` (survie `54.4 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.90` (survie `47.7 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 394 | 52.1 % | 40.2 % | 99.2 % | 0.0 % | 0.8 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 40 | 47.6 % | 32.6 % | 97.5 % | 0.0 % | 2.5 % | 0.0 % |
| 4J | 90 | 52.2 % | 40.4 % | 97.8 % | 0.0 % | 2.2 % | 0.0 % |
| 5J | 144 | 51.8 % | 40.3 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |
| 6J | 120 | 54.0 % | 45.4 % | 100.0 % | 0.0 % | 0.0 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N5-HERMO` | `N5-HEMRO` | 1 | 25.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMERI` | `N5-HEMRI` | 1 | 25.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HIM` | `N3-HMI` | 1 | 27.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 1 | 27.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 1 | 30.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HOM` | `N3-HMO` | 1 | 30.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HEMIO` | `N5-HEMOI` | 1 | 34.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HOIME` | `N5-HEMOI` | 1 | 34.5 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HIOE` | `N4-HEOI` | 1 | 72.7 % | 0.0 % | 100.0 % | 0.0 % |
| `N4-MRIO` | `N4-MROI` | 1 | 70.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 1 | 70.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-EIRO` | `N4-EROI` | 1 | 68.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-EIMR` | `N4-EMRI` | 1 | 68.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HMIOR` | `N5-HMROI` | 1 | 67.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HORI` | `N4-HROI` | 1 | 65.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HIME` | `N4-HEMI` | 1 | 65.9 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 4411 | `INFILTRER_SABOTAGE` | 36.4 % | 0.86 | OK |
| `eclosion_nid_4_3a` | 4067 | `ADJACENT` | 55.5 % | 0.88 | OK |
| `mammifere_duel_2` | 2232 | `PASSER` | 69.0 % | 0.89 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 910 | `ANCRAGE_346` | 52.1 % | 1.00 | OK |
| `oiseau_vigie_1_3` | 2240 | `RAYON_ALLIE` | 81.4 % | 0.69 | OK |
| `sabotage_cible_4_2` | 1348 | `ABATTEUSE` | 56.8 % | 0.99 | OK |

## 8. Parties remarquables extraites (`human_trace_1.0`)

Fichier exporté : `docs/traces/traces_audit_agentivite_v9_0_blanc.jsonl` (10 parties, 645 décisions).

| Catégorie | Bot | Variante | Assise | Fin | Tour | Survie | Décisions |
|---|---|---|---|---|---:|---:|---:|
| `twin_I_temoin` | `B2_TEMOIN` | `BASE` | `N4-HMRI` | `TOUR_8` | 8 | 6.8 % | 69 |
| `twin_I_reves_sommeil` | `B2+REVES_SOMMEIL` | `BASE` | `N4-HMRI` | `TOUR_8` | 8 | 20.4 % | 66 |
| `twin_O_temoin` | `B2_TEMOIN` | `BASE` | `N3-MOR` | `TOUR_8` | 8 | 12.1 % | 53 |
| `twin_O_parade_terrain` | `B2+PARADE_TERRAIN` | `BASE` | `N3-MOR` | `TOUR_8` | 8 | 21.2 % | 55 |
| `twin_I_temoin` | `B2_TEMOIN` | `BASE` | `N5-HREIO` | `TOUR_8` | 8 | 16.4 % | 89 |
| `twin_I_sabotage_refroidissement` | `B2+SABOTAGE_REFROIDISSEMENT` | `BASE` | `N5-HREIO` | `TOUR_8` | 8 | 20.0 % | 92 |
| `twin_H_temoin` | `B2_TEMOIN` | `BASE` | `N3-HOR` | `TOUR_8` | 8 | 6.1 % | 60 |
| `twin_H_pieges_embuscade` | `B2+PIEGES_EMBUSCADE` | `BASE` | `N3-HOR` | `TOUR_8` | 8 | 3.0 % | 56 |
| `twin_E_temoin` | `B2_TEMOIN` | `BASE` | `N3-HRE` | `TOUR_8` | 8 | 0.0 % | 53 |
| `twin_E_gardiens_eveil` | `B2+GARDIENS_EVEIL` | `BASE` | `N3-HRE` | `TOUR_8` | 8 | 0.0 % | 52 |

## Étude d'Agentivité & de Palette Stratégique par Joueur

### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)

- **Grappes de sièges évaluées** : `788` sur `394` assises (`5910` parties jumelles simulées à dés et partenaires constants).
- **Palette instantanée** : **1.42** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **33.3 %** | Moments sur rail unique : **59.0 %** | Choix cosmétiques : **2.6 %**.
- **Diversité des moteurs viables (sur 7 boussoles)** : **1.98** orientations viables (`±0.09` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **26.4 %** | Sièges monorail (`1` voie) : **46.8 %** | Renouvellement des tuiles (Jaccard) : **25.9 %**.
- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **4.4 %** des donnes (`±1.57 pts` IC95 ; vers Sommeil : **0.0 %**, vers Éveil : **4.4 %**) | Amplitude de bascule des canaux défensifs : **31.3 pts**.
- **Influence individuelle sur le score final** : Levier compétence vs passif = **+9.04 pts** (`±0.60 pts` IC95) | Écart entre 1re et 2e meilleure orientation = **3.23 pts**.

### B. Largeur de la palette de choix par Étape du tour

| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |
|---|---:|---:|---:|---:|---:|---:|
| Étape 1 — Préparation (Oiseau) | 1093 | 3.97 | 3.96 | **1.62** | 49.9 % | 49.7 % |
| Étape 2.1 — Pose du 1er Défenseur | 5510 | 12.78 | 3.48 | **1.54** | 37.1 % | 62.7 % |
| Étape 2.2 — Pose & révision du 2e Défenseur | 5979 | 18.99 | 2.87 | **1.31** | 20.5 % | 69.8 % |
| Étape 3.1 — Construction & Dépôt | 625 | 3.86 | 1.98 | **1.51** | 51.2 % | 48.0 % |
| Étape 3.2 — Révélation, Rêves & Sabotage | 590 | 4.73 | 1.02 | **1.01** | 0.5 % | 75.0 % |
| Étape 4 — Nids & déploiement d'Insectes | 2615 | 5.87 | 1.65 | **1.51** | 50.7 % | 21.6 % |
| Étape 5 — Attaques & Piège d'accalmie | 271 | 2.08 | 2.08 | **1.66** | 66.0 % | 34.0 % |
| Étape 6 — Ménage & Repousse | 1806 | 2.74 | 2.32 | **1.30** | 28.5 % | 71.5 % |

### C. Agentivité et liberté stratégique par Peuple

| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Montagnes** (`M`) | 140 | 1.34 | **1.85** | 50.7 % | 26.4 % | 32.5 pts | 1.4 % | +8.68 pts |
| **Rivières** (`R`) | 128 | 1.51 | **1.97** | 46.1 % | 27.3 % | 30.9 pts | 3.9 % | +9.12 pts |
| **Humains** (`H`) | 100 | 1.36 | **2.05** | 51.0 % | 24.3 % | 30.7 pts | 4.0 % | +7.15 pts |
| **Entités** (`E`) | 154 | 1.56 | **2.12** | 45.5 % | 26.8 % | 32.5 pts | 5.2 % | +9.09 pts |
| **Insectes** (`I`) | 136 | 1.45 | **1.92** | 44.1 % | 24.2 % | 29.9 pts | 5.9 % | +10.05 pts |
| **Oiseau** (`O`) | 130 | 1.33 | **1.95** | 44.6 % | 25.7 % | 31.0 pts | 6.2 % | +9.67 pts |

### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)

| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Témoin équilibré | **52.1 %** | 26.3 % | 99.2 % | 0.0 % | 0.8 % | 46.9 % | 10.1 % | 19.9 % | 1.4 % | 7.7 % | 13.8 % | 3.8/2.5/1.4 |
| Parade & tenue de terrain | **53.8 %** | 36.7 % | 99.0 % | 0.0 % | 1.0 % | 46.5 % | 9.9 % | 21.5 % | 1.0 % | 7.4 % | 13.8 % | 3.6/2.2/1.4 |
| Pièges & embuscade | **54.0 %** | 34.4 % | 99.1 % | 0.0 % | 0.9 % | 44.4 % | 10.7 % | 21.9 % | 0.9 % | 7.9 % | 14.1 % | 3.7/2.3/1.5 |
| Sabotage & refroidissement | **53.7 %** | 35.4 % | 99.1 % | 0.0 % | 0.9 % | 43.3 % | 10.7 % | 22.7 % | 1.4 % | 8.2 % | 13.7 % | 3.9/2.5/1.5 |
| Rêves & Sommeil | **51.5 %** | 21.2 % | 99.2 % | 0.0 % | 0.8 % | 46.5 % | 10.6 % | 20.2 % | 1.4 % | 7.4 % | 13.9 % | 3.8/3.1/1.4 |
| Gardiens & Éveil | **51.6 %** | 24.4 % | 99.1 % | 0.0 % | 0.9 % | 46.3 % | 10.0 % | 19.8 % | 1.6 % | 8.7 % | 13.7 % | 4.5/2.4/1.4 |
| Repousse & Essaim | **51.0 %** | 19.3 % | 99.4 % | 0.0 % | 0.6 % | 45.6 % | 10.6 % | 19.6 % | 1.6 % | 8.8 % | 13.9 % | 4.2/2.8/1.5 |
| Référence passive (sans anticipation) | **51.3 %** | — | 99.6 % | 0.0 % | 0.4 % | 46.8 % | 9.7 % | 20.2 % | 1.1 % | 8.3 % | 13.9 % | 3.8/2.5/1.4 |
