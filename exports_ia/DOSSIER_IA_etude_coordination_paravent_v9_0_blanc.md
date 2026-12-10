# Dossier d'Analyse IA — Campagne `etude_coordination_paravent_v9_0_blanc` (`V9_0`)

## Pièces jointes recommandées pour l'IA analyste
- **`docs/sources_v9/regles_coeur_v9_0.md`** (règles complètes du Cœur V9_0)
- **`docs/sources_v9/referentiel_evaluation_v9_0.md`** (critères d'évaluation & cibles V9_0)
- **`DONNEES_COMPLETES_etude_coordination_paravent_v9_0_blanc.json`** (100 % des données brutes agrégées non tronquées de cette campagne)

## 1. Objectif & Protocole de la campagne
- **Identifiant** : `etude_coordination_paravent_v9_0_blanc`
- **Description** : Mesure pure du défi de coordination coopérative sous paravent sur le Cœur V9.0 scellé à Tuiles Neutres (V9.0-Blanc, 394 assises orientées 3J-6J) en 2 vagues simultanées définitives avec visibilité préalable du Patron : entonnoir 5 régimes A / C1-Silo / C1-Public / C2 / B, observables causaux et replays jumeaux.
- **Généré (UTC)** : `2026-12-10T07:48:25Z`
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

# Rapport d'analyse — `etude_coordination_paravent_v9_0_blanc`

- **Campagne** : `etude_coordination_paravent_v9_0_blanc` | **Verdict** : `ACTION_REQUISE`
- **Généré (UTC)** : `2026-12-10T07:48:25Z` | **Mode** : `4` | **Parties simulées** : `788`
- **Tables** : `ALL_394_ORIENTED_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v9_0_blanc.jsonl` (ouvrable dans `docs/human_logger.html`)
- **Digest complet (données brutes)** : `data/digests/digest_etude_coordination_paravent_v9_0_blanc.json`

## 1. Alertes automatiques d'équilibrage

- **🟢 INFO** (`FIN_T8_EXCLUSIVE`) : Fins anticipées quasi absentes (Sommeil 0.0 %, Éveil 0.8 %).
- **🔴 CRITIQUE** (`ECART_3J_6J`) : Écart inter-tailles fort (11.8 pts : 3J=43.0% vs 6J=54.8%).
- **🔴 CRITIQUE** (`ASSISE_CRITIQUE`) : Assise en souffrance : N3-EIM à 24.2 % de survie (< 40 %).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (42.4 pts : N3-EIM=24.2% vs N3-RIO=66.7%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.69 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 52.3 % |
| Queue basse CVaR20 | 39.9 % |
| Fin Tour 8 | 99.2 % |
| Fin Sommeil (Rêves rang 1) | 0.0 % |
| Fin Éveil (Gardiens A+1) | 0.8 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 6.99 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 52.3 % | 52.3 % | -0.07 pts (`IC95 [-0.12, -0.01] pts`) |
| Queue basse CVaR20 | 39.9 % | 39.8 % | -0.08 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 6.99 tours | 7.00 tours | +0.01 tours |
| Gestes physiques / partie | 405.0 | 405.0 | +0.0 |

- **Sous-ensemble à fin anticipée poursuivie** : `6` parties (`0.8 %` du total) — survie à la clôture `61.1 %` → survie au Tour 8 `52.5 %` (usure post-victoire `-8.56 pts`).

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | 0.00 → 0.00 (T8 `0.00`) | 0.00 → 0.00 (T8 `0.00`) | 24.86 (46.4 %) / 24.90 | 0.2 % | 2.85 / 2.88 | 0.00 / 0.00 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.00 · T4: 0.00 · T5: 0.00 · T6: 0.00 · T7: 0.00 · T8: 0.00
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.26` · Rêves `0.00` · Nids `0.59`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.0 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.0 % · T7: 0.0 %
- **Éveil de la Forêt (`0.8 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 0.5 % · T7: 0.0 %
- **Fin normale Tour 8** : `99.2 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`36` assises, `72` parties)** : Éveil Acte 1 (`T1–T4`) = `0.00 %` · Éveil total = `2.8 %` · Survie moyenne = `45.8 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 28 | 53.2 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 240 | 51.2 % | 97.9 % | 0.0 % | 2.1 % | 0.00 % |
| `2` Peuple(s) onirique(s) | 520 | 52.8 % | 99.8 % | 0.0 % | 0.2 % | 0.00 % |
| Animaux sauvages `a=0` | 4 | 40.2 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 72 | 45.8 % | 97.2 % | 0.0 % | 2.8 % | 0.00 % |
| Animaux sauvages `a=2` | 288 | 51.5 % | 99.7 % | 0.0 % | 0.3 % | 0.00 % |
| Animaux sauvages `a=3` | 424 | 54.1 % | 99.3 % | 0.0 % | 0.7 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 6 | `+3.67` | `+3.5` | 1.21 | 1.75 | 100.0 % | 0.0 % | 0.0 % |
| Éveil de la Forêt | 6 | `+3.67` | `+3.5` | 1.21 | 1.75 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T5` | 2 | `+4.00` | `+4.0` | 1.41 | 1.00 | 100.0 % | 0.0 % | 0.0 % |
| Déclenchée au `T6` | 4 | `+3.50` | `+3.5` | 1.29 | 1.50 | 100.0 % | 0.0 % | 0.0 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `0.0 %` des cas · intacte jusqu'au T8 `0.0 %` · brisée au moins une fois `0.0 %` · réapparue après rupture `0.0 %`.
- **Réorientation en mode continuation** : `3.67` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `1.80` / partie (`0` extraite : `0.0 %` · `1` extraite : `0.0 %` · `2` extraites : `0.0 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.00` / partie.
- **Tuiles actives démontées (Jeu édité)** : `0.82` / partie (dont Acte 1 : `0.00`) — *La Piste des Gardiens* `0.33` · *La fumée du cigare (Rêves)* `0.29` · *Nids* `0.19` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `0.00` / total `0.87` (survie `53.5 %`) vs `4J sans I` : Acte 1 = `0.00` / total `0.73` (survie `48.0 %`).

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 788 | 52.3 % | 39.9 % | 99.2 % | 0.0 % | 0.8 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 80 | 43.0 % | 27.8 % | 97.5 % | 0.0 % | 2.5 % | 0.0 % |
| 4J | 180 | 51.7 % | 39.1 % | 99.4 % | 0.0 % | 0.6 % | 0.0 % |
| 5J | 288 | 53.3 % | 43.2 % | 99.3 % | 0.0 % | 0.7 % | 0.0 % |
| 6J | 240 | 54.8 % | 46.3 % | 99.6 % | 0.0 % | 0.4 % | 0.0 % |

### Couverture des assises canoniques (394 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-EIM` | `N3-EMI` | 2 | 24.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HEM` | `N3-HEM` | 2 | 30.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HME` | `N3-HEM` | 2 | 30.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HIM` | `N3-HMI` | 2 | 31.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MRI` | `N3-MRI` | 2 | 31.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEMR` | `N4-HEMR` | 2 | 31.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-ERM` | `N3-EMR` | 2 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 2 | 33.3 % | 0.0 % | 0.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-RIO` | `N3-ROI` | 2 | 66.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HOIMRE` | `N6-HEMROI` | 2 | 65.9 % | 0.0 % | 50.0 % | 0.0 % |
| `N4-EROI` | `N4-EROI` | 2 | 65.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HRMEIO` | `N6-HEMROI` | 2 | 65.1 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-ERIO` | `N4-EROI` | 2 | 64.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-EIOR` | `N4-EROI` | 2 | 64.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N6-HIROME` | `N6-HEMROI` | 2 | 64.4 % | 0.0 % | 0.0 % | 0.0 % |
| `N5-HRMEI` | `N5-HEMRI` | 2 | 63.6 % | 0.0 % | 0.0 % | 0.0 % |

## 7. Audit Ockham — Choix internes `v6.4` et faux dilemmes (> 90 %)

| Dilemme | Décisions | Choix dominant | Part dominante | Entropie norm. | Verdict |
|---|---:|---|---:|---:|---|
| `accalmie_6_1` | 8892 | `INFILTRER_SABOTAGE` | 35.8 % | 0.86 | OK |
| `eclosion_nid_4_3a` | 8187 | `ADJACENT` | 55.9 % | 0.88 | OK |
| `mammifere_duel_2` | 4510 | `PASSER` | 68.2 % | 0.90 | OK |
| `oiseau_de_4_1_marche_vs_ancrage` | 1908 | `ANCRAGE_346` | 53.0 % | 1.00 | OK |
| `oiseau_vigie_1_3` | 4480 | `RAYON_ALLIE` | 80.2 % | 0.72 | OK |
| `sabotage_cible_4_2` | 2694 | `ABATTEUSE` | 56.0 % | 0.99 | OK |

## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)

- **Cercles couverts** : `394` | **Quintuplés appariés (`CRN`)** : `788` (`3940` parties dédiées)
- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `CONFORME`
- **Contrôles d'intégrité scientifique** : Alignement `C2` vs référence `v7.4` (`79.35 %`) = `52.33 %` (-27.02 pts, `ÉCART`) · Plafond `B >= C2` sur toutes les strates `3J–6J` = `OK` · Équilibrage `197` cercles sans donnée manquante = `OK`

### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)

| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` (IC 95 %) | Effondrement | `< 50 %` arbres | Fin Tour 8 | Fin Éveil | Fin Sommeil |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `A` | 45.44 % | [44.82, 46.06] % | `INTER_CIRCLE_CR1` | 33.72 % ([32.64, 34.88] %) | 0.00 % | 68.53 % | 98.6 % | 1.4 % | 0.0 % |
| `C1-Silo` | 47.88 % | [47.22, 48.54] % | `INTER_CIRCLE_CR1` | 34.77 % ([33.64, 35.99] %) | 0.00 % | 54.82 % | 99.9 % | 0.1 % | 0.0 % |
| `C1-Public` | 50.87 % | [50.24, 51.50] % | `INTER_CIRCLE_CR1` | 38.52 % ([37.33, 39.82] %) | 0.00 % | 40.61 % | 99.4 % | 0.6 % | 0.0 % |
| `C2` | 52.33 % | [51.65, 53.00] % | `INTER_CIRCLE_CR1` | 39.85 % ([38.37, 41.12] %) | 0.00 % | 33.25 % | 99.2 % | 0.8 % | 0.0 % |
| `B` | 63.83 % | [63.12, 64.55] % | `INTER_CIRCLE_CR1` | 50.69 % ([48.33, 52.75] %) | 0.00 % | 6.35 % | 99.9 % | 0.1 % | 0.0 % |

### B. Écarts appariés clés, Queue basse (`CVaR 20 %`) & Taux de résolution silencieuse

| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` (IC 95 %) |
|---|---:|---:|---:|---:|
| Poids total de l'information cachée sous paravent (B - A) | **+18.39 pts** | [+17.63, +19.15] pts | [+17.75, +19.02] pts | +16.97 pts ([+15.02, +18.79] pts) |
| Part résolue par simple autosuffisance individuelle (C1-Public - A) | **+5.43 pts** | [+4.77, +6.09] pts | [+4.73, +6.13] pts | +4.79 pts ([+3.50, +6.06] pts) |
| Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo) | **+2.99 pts** | [+2.35, +3.63] pts | [+2.31, +3.68] pts | +3.75 pts ([+2.57, +4.76] pts) |
| Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public) | **+1.46 pts** | [+0.80, +2.11] pts | [+0.82, +2.10] pts | +1.33 pts ([-0.14, +2.45] pts) |
| Gain global de coordination autour de la table (C2 - C1-Silo) | **+4.45 pts** | [+3.74, +5.16] pts | [+3.80, +5.10] pts | +5.08 pts ([+3.75, +6.16] pts) |
| Friction résiduelle incompressible liée au silence (B - C2) | **+11.50 pts** | [+10.81, +12.20] pts | [+10.89, +12.12] pts | +10.84 pts ([+9.03, +12.62] pts) |

- **(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler** : **`11.2 %`** (`IC 95 % [6.6 %, 16.0 %]`) (`statut = ESTIMABLE`).
- **(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet** : **`37.4 %`** (`IC 95 % [34.4 %, 40.3 %]`) (`statut = ESTIMABLE`).

### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)

| Taille | Cercles | Quintuplés | `A` | `C1-Silo` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` (IC 95 % Inter) | `C2 - C1-Silo` | `B - C2` | `Δ CVaR 20 %` (`C2 - C1-Pub`) | Résol. silencieuse pure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `3J` | 40 | 80 | 40.83 % | 43.18 % | 44.77 % | 42.95 % | 48.18 % | **-1.82 pts** ([-4.50, +0.87] pts) | -0.23 pts | +5.23 pts | +0.38 pts | -53.3 % |
| `4J` | 90 | 180 | 45.33 % | 47.13 % | 49.09 % | 51.69 % | 64.43 % | **+2.60 pts** ([+1.00, +4.20] pts) | +4.56 pts | +12.74 pts | +2.34 pts | 16.9 % |
| `5J` | 144 | 288 | 46.02 % | 48.50 % | 51.78 % | 53.31 % | 65.06 % | **+1.53 pts** ([+0.51, +2.54] pts) | +4.81 pts | +11.75 pts | +1.79 pts | 11.5 % |
| `6J` | 120 | 240 | 46.38 % | 49.26 % | 53.14 % | 54.75 % | 67.13 % | **+1.61 pts** ([+0.64, +2.58] pts) | +5.49 pts | +12.37 pts | +1.36 pts | 11.5 % |

### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` (`CVaR 20 %`) | Poids `B - A` | Autosuff. `C1-Pub - A` | Coord. pure `C2 - C1-Pub` (IC 95 %) | Coord. totale `C2 - C1-Silo` | Friction `B - C2` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M` | 320 | 52.18 % (40.01 %) | +19.25 pts | +5.66 pts | **+1.57 pts** ([+0.88, +2.27] pts) | +4.62 pts | +12.02 pts | +0.38 pts |
| `R` | 320 | 53.60 % (42.60 %) | +18.41 pts | +5.30 pts | **+1.45 pts** ([+0.73, +2.16] pts) | +4.43 pts | +11.66 pts | -0.70 pts |
| `H` | 320 | 52.39 % (40.79 %) | +18.99 pts | +5.78 pts | **+1.32 pts** ([+0.64, +2.01] pts) | +4.53 pts | +11.89 pts | -1.73 pts |
| `E` | 320 | 52.60 % (40.62 %) | +19.39 pts | +5.65 pts | **+1.67 pts** ([+0.97, +2.37] pts) | +4.89 pts | +12.07 pts | +1.23 pts |
| `I` | 320 | 53.37 % (41.60 %) | +18.95 pts | +5.89 pts | **+1.40 pts** ([+0.68, +2.12] pts) | +4.36 pts | +11.66 pts | -2.00 pts |
| `O` | 320 | 53.26 % (42.27 %) | +18.79 pts | +5.62 pts | **+1.89 pts** ([+1.19, +2.59] pts) | +5.39 pts | +11.28 pts | +2.82 pts |

### E. Classement des cercles : Interdépendance vs Autosuffisance (IC 95 % intra-cercle)

#### 1. Cercles à plus forte valeur ajoutée de coordination muette (`C2 - C1-Public`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle | Urgence asym. `/tour` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N4-MORI` | 4 | 53.41 % | 37.50 % | 57.95 % | 68.18 % | **+20.46 pts** | [+20.45, +20.46] pts | 100.0 % |
| `#2` | `N4-EIOR` | 4 | 52.27 % | 45.45 % | 64.77 % | 70.45 % | **+19.32 pts** | [-52.88, +91.51] pts | 100.0 % |
| `#3` | `N5-HORME` | 5 | 37.27 % | 43.64 % | 60.91 % | 63.64 % | **+17.27 pts** | [-17.38, +51.93] pts | 100.0 % |
| `#4` | `N3-EIO` | 3 | 25.76 % | 28.79 % | 45.45 % | 50.00 % | **+16.67 pts** | [-41.09, +74.42] pts | 85.7 % |
| `#5` | `N5-HIMRE` | 5 | 52.73 % | 40.91 % | 56.36 % | 72.73 % | **+15.46 pts** | [-19.20, +50.11] pts | 92.9 % |

#### 2. Cercles les plus interdépendants au total (`B - C1-Public` : besoin global d'entraide inter-paravents)

| Rang | Assise | `N` | `C1-Public` | `C2` | `B` | `B - C1-Public` | `C2 - C1-Public` | `B - C2` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N5-HRIEO` | 5 | 44.55 % | 50.91 % | 77.27 % | **+32.73 pts** | +6.36 pts | +26.36 pts |
| `#2` | `N4-HEIO` | 4 | 42.05 % | 54.55 % | 73.86 % | **+31.82 pts** | +12.50 pts | +19.32 pts |
| `#3` | `N5-HIMRE` | 5 | 40.91 % | 56.36 % | 72.73 % | **+31.82 pts** | +15.46 pts | +16.36 pts |
| `#4` | `N4-MORI` | 4 | 37.50 % | 57.95 % | 68.18 % | **+30.68 pts** | +20.46 pts | +10.23 pts |
| `#5` | `N5-HIERM` | 5 | 39.09 % | 50.00 % | 68.18 % | **+29.09 pts** | +10.91 pts | +18.18 pts |

#### 3. Cercles les plus autosuffisants (`C1-Public - A` absorbe déjà l'essentiel de `B - A`)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | `C1-Public - A` | Part autosuffisante |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-HIE` | 3 | 42.42 % | 56.06 % | 36.36 % | 48.48 % | +6.06 pts | **+13.64 pts** | 225.0 % |
| `#2` | `N3-HRO` | 3 | 40.91 % | 53.03 % | 46.97 % | 46.97 % | +6.06 pts | **+12.12 pts** | 200.0 % |
| `#3` | `N5-EOIMR` | 5 | 49.09 % | 65.45 % | 56.36 % | 60.00 % | +10.91 pts | **+16.36 pts** | 150.0 % |
| `#4` | `N5-HERIO` | 5 | 45.45 % | 57.27 % | 51.82 % | 53.64 % | +8.18 pts | **+11.82 pts** | 144.4 % |
| `#5` | `N3-HMI` | 3 | 31.82 % | 43.94 % | 36.36 % | 40.91 % | +9.09 pts | **+12.12 pts** | 133.3 % |

#### 4. Cercles à plus faible emprise pré-révélation des paravents (`B - A` minimal)

| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `B - A` | IC 95 % intra (`B - A`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` | `N3-HRE` | 3 | 50.00 % | 54.55 % | 51.52 % | 36.36 % | **-13.64 pts** | [-32.89, +5.62] pts |
| `#2` | `N3-MRO` | 3 | 50.00 % | 30.30 % | 40.91 % | 40.91 % | **-9.09 pts** | [-240.11, +221.93] pts |
| `#3` | `N3-EOR` | 3 | 53.03 % | 48.48 % | 59.09 % | 46.97 % | **-6.06 pts** | [-121.57, +109.45] pts |
| `#4` | `N3-HOR` | 3 | 54.55 % | 48.48 % | 36.36 % | 48.48 % | **-6.06 pts** | [-6.06, -6.06] pts |
| `#5` | `N3-EMO` | 3 | 39.39 % | 36.36 % | 40.91 % | 34.85 % | **-4.54 pts** | [-62.30, +53.21] pts |

### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)

| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 96.5 % | **21.7 %** | 15.8 % | 27.4 % | 0.0 % | 35.37 | 1.07 | +0.00 |
| `C1-Silo` | 97.6 % | **18.6 %** | 9.7 % | 25.8 % | 0.0 % | 33.17 | 0.76 | +0.00 |
| `C1-Public` | 97.0 % | **24.1 %** | 18.9 % | 30.0 % | 0.0 % | 31.81 | 0.88 | +0.00 |
| `C2` | 97.2 % | **27.1 %** | 22.3 % | 33.5 % | 0.0 % | 30.70 | 0.82 | +0.00 |
| `B` | 98.2 % | **59.9 %** | 53.8 % | 60.9 % | 0.0 % | 22.15 | 0.60 | +0.00 |

### G. Rejeu comparatif des parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)

- **Fichier JSONL `human_trace_1.0`** : `docs/traces/traces_etude_coordination_paravent_v9_0_blanc.jsonl` (`1014` décisions exportées)
- **Dossier complet pas à pas (Tour 1 à Clôture)** : `docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v9_0_blanc.md`

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v9_0_blanc__twin01_N4-HROE_r21` (`N4-HROE`, `rep=21`)
- **Survie finale sur ce même tirage** : `A` = 36.36 % (`16 arbres`) · `C1-Public` = 43.18 % (`19 arbres`) · `C2` = 43.18 % (`19 arbres`) · `B` = 75.00 % (`33 arbres`)
- **Tour charnière `T3` — Paravents par régime à l'entrée de `2.1` *(après divergence antérieure)*** :
  - `A` : J1(H): Bulldozer(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(O:r3.p4) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p2) dés=(6,2)->col. 0 ; J4(E): Abatteuse(H:r1.p2) dés=(1,0)->col. 1
  - `C1-Public` : J1(H): Bulldozer(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Bulldozer(E:r4.p3) dés=(3,0)->col. 3 ; J3(O): Bulldozer(R:r2.p2) dés=(6,2)->col. 0 ; J4(E): Abatteuse(O:r3.p4) dés=(1,0)->col. 1
  - `C2` : J1(H): Bulldozer(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(O:r3.p4) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p2) dés=(6,2)->col. 0 ; J4(E): Abatteuse(H:r1.p2) dés=(1,0)->col. 1
  - `B` : J1(H): Bulldozer(R:r2.p2) dés=(4,0)->col. 4 ; J2(R): Bulldozer(O:r3.p2) dés=(3,0)->col. 3 ; J3(O): Abatteuse(R:r2.p3) dés=(6,2)->col. 0 ; J4(E): Abatteuse(E:r4.p2) dés=(1,0)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Forêt(E:r4.p3), J2(R): Lisière(G6#3), J3(O): Lisière(G6#3), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(O:r3.p5), J2(R): Lisière(G12#4), J3(O): Lisière(G12#4), J4(E): Rêve(col. 6) | J1(H): Forêt(O:r3.p5), J2(R): Lisière(G12#4), J3(O): Lisière(G12#4), J4(E): Rêve(col. 6) | 11 | 0 |
| `C1-Public` | J1(H): Lisière(G9#1), J2(R): Lisière(G5#2), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(G5#2), J2(R): Forêt(E:r4.p4), J3(O): Forêt(R:r2.p1), J4(E): Lisière(G9#1) | J1(H): Lisière(G5#2), J2(R): Forêt(E:r4.p4), J3(O): Forêt(R:r2.p1), J4(E): Lisière(G9#1) | 8 | 0 |
| `C2` | J1(H): Forêt(E:r4.p3), J2(R): Lisière(G6#3), J3(O): Rêve(col. 6), J4(E): Forêt(E:r4.p3) | J1(H): Lisière(G6#3), J2(R): Forêt(O:r3.p5), J3(O): Forêt(H:r1.p1), J4(E): Forêt(O:r3.p5) | J1(H): Lisière(G6#3), J2(R): Forêt(O:r3.p5), J3(O): Forêt(H:r1.p1), J4(E): Forêt(O:r3.p5) | 11 | 0 |
| `B` | J1(H): Forêt(E:r4.p3), J2(R): Forêt(R:r2.p3), J3(O): Forêt(O:r3.p3), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(R:r2.p3), J2(R): Forêt(O:r3.p3), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | J1(H): Forêt(R:r2.p3), J2(R): Forêt(O:r3.p3), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | 0 | 0 |

#### Cas 3 — Autosuffisance individuelle — `etude_coordination_paravent_v9_0_blanc__twin02_N5-HEIOR_r82` (`N5-HEIOR`, `rep=82`)
- **Survie finale sur ce même tirage** : `A` = 29.09 % (`16 arbres`) · `C1-Public` = 54.55 % (`30 arbres`) · `C2` = 56.36 % (`31 arbres`) · `B` = 63.64 % (`35 arbres`)
- **Tour charnière `T1` — Paravents communs à l'entrée de `2.1`** : J1(H): Abatteuse(H:r1.p3) dés=(3,0)->col. 3 ; J2(E): Bulldozer(H:r1.p2) dés=(3,0)->col. 3 ; J3(I): Abatteuse(I:r3.p3) dés=(3,0)->col. 3 ; J4(O): Bulldozer(E:r2.p2) dés=(4,4)->col. 4 ; J5(R): Abatteuse(R:r5.p3) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(M5#3), J2(E): Lisière(M5#3), J3(I): Lisière(M3#4), J4(O): Lisière(M3#4), J5(R): Lisière(R4#9) | J1(H): Lisière(R2#1), J2(E): Lisière(R1#0), J3(I): Lisière(R1#0), J4(O): Lisière(R4#9), J5(R): Lisière(R2#1) | J1(H): Lisière(R2#1), J2(E): Lisière(R1#0), J3(I): Lisière(R1#0), J4(O): Lisière(R4#9), J5(R): Lisière(R2#1) | 10 | 0 |
| `C1-Public` | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(I): Lisière(M5#3), J4(O): Lisière(M5#3), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(H:r1.p4), J2(E): Lisière(M3#4), J3(I): Lisière(M3#4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(O:r4.p3) | J1(H): Forêt(H:r1.p4), J2(E): Lisière(M3#4), J3(I): Lisière(M3#4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(O:r4.p3) | 10 | 0 |
| `C2` | J1(H): Lisière(M3#4), J2(E): Lisière(M5#3), J3(I): Lisière(M3#4), J4(O): Lisière(M5#3), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(H:r1.p4), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(H:r1.p4), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(R:r5.p3) | 8 | 0 |
| `B` | J1(H): Lisière(M5#3), J2(E): Lisière(M5#3), J3(I): Lisière(M3#4), J4(O): Lisière(M3#4), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(I:r3.p4), J2(E): Forêt(R:r5.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(I:r3.p4), J5(R): Lisière(R1#0) | J1(H): Forêt(I:r3.p4), J2(E): Forêt(R:r5.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(I:r3.p4), J5(R): Lisière(R1#0) | 5 | 0 |

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v9_0_blanc__twin03_N5-HREMI_r44` (`N5-HREMI`, `rep=44`)
- **Survie finale sur ce même tirage** : `A` = 34.55 % (`19 arbres`) · `C1-Public` = 49.09 % (`27 arbres`) · `C2` = 43.64 % (`24 arbres`) · `B` = 67.27 % (`37 arbres`)
- **Tour charnière `T2` — Paravents par régime à l'entrée de `2.1` *(après divergence antérieure)*** :
  - `A` : J1(H): Abatteuse(I:r5.p4) dés=(4,0)->col. 4 ; J2(R): Bulldozer(I:r5.p2) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Bulldozer(R:r2.p2) dés=(1,0)->col. 1 ; J5(I): Abatteuse(R:r2.p4) dés=(1,0)->col. 1
  - `C1-Public` : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J5(I): Bulldozer(R:r2.p2) dés=(1,0)->col. 1
  - `C2` : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J5(I): Bulldozer(R:r2.p2) dés=(1,0)->col. 1
  - `B` : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J5(I): Bulldozer(R:r2.p2) dés=(1,0)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(G9#1), J2(R): Lisière(G9#1), J3(E): Lisière(G8#5), J4(M): Lisière(G8#5), J5(I): Lisière(G13#6) | J1(H): Lisière(G10#2), J2(R): Rêve(col. 6), J3(E): Lisière(G13#6), J4(M): Lisière(G10#2), J5(I): Forêt(I:r5.p5) | J1(H): Lisière(G10#2), J2(R): Rêve(col. 6), J3(E): Lisière(G13#6), J4(M): Lisière(G10#2), J5(I): Forêt(I:r5.p5) | 8 | 0 |
| `C1-Public` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Forêt(E:r3.p3), J4(M): Rêve(col. 6), J5(I): Lisière(G13#6) | J1(H): Forêt(H:r1.p4), J2(R): Forêt(I:r5.p5), J3(E): Lisière(G13#6), J4(M): Lisière(G8#5), J5(I): Lisière(G8#5) | J1(H): Forêt(H:r1.p4), J2(R): Forêt(I:r5.p5), J3(E): Lisière(G13#6), J4(M): Lisière(G8#5), J5(I): Lisière(G8#5) | 10 | 0 |
| `C2` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Rêve(col. 6), J4(M): Forêt(M:r4.p5), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(I:r5.p5), J2(R): Forêt(I:r5.p5), J3(E): Forêt(M:r4.p3), J4(M): Forêt(R:r2.p5), J5(I): Lisière(G8#5) | J1(H): Forêt(I:r5.p5), J2(R): Forêt(I:r5.p5), J3(E): Forêt(M:r4.p3), J4(M): Forêt(R:r2.p5), J5(I): Lisière(G8#5) | 6 | 0 |
| `B` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Lisière(R7#4), J4(M): Lisière(R7#4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(R:r2.p5), J2(R): Forêt(R:r2.p5), J3(E): Forêt(I:r5.p5), J4(M): Forêt(I:r5.p5), J5(I): Forêt(R:r2.p5) | J1(H): Forêt(R:r2.p5), J2(R): Forêt(R:r2.p5), J3(E): Forêt(I:r5.p5), J4(M): Forêt(I:r5.p5), J5(I): Forêt(R:r2.p5) | 3 | 0 |

#### Cas 2 — Limite du silence (friction incompressible) — `etude_coordination_paravent_v9_0_blanc__twin04_N6-HOIEMR_r95` (`N6-HOIEMR`, `rep=95`)
- **Survie finale sur ce même tirage** : `A` = 34.85 % (`23 arbres`) · `C1-Public` = 46.97 % (`31 arbres`) · `C2` = 57.58 % (`38 arbres`) · `B` = 69.70 % (`46 arbres`)
- **Tour charnière `T2` — Paravents communs à l'entrée de `2.1`** : J1(H): Abatteuse(R:r6.p3) dés=(6,0)->col. 6 ; J2(O): Bulldozer(R:r6.p2) dés=(6,1)->col. 0 ; J3(I): Bulldozer(M:r5.p2) dés=(6,0)->col. 6 ; J4(E): Abatteuse(I:r3.p3) dés=(3,0)->col. 3 ; J5(M): Abatteuse(M:r5.p3) dés=(5,0)->col. 5 ; J6(R): Bulldozer(H:r1.p2) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |
|---|---|---|---|---:|---:|
| `A` | J1(H): Lisière(G8#7), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2), J4(E): Lisière(G8#7), J5(M): Lisière(G11#1), J6(R): Lisière(G11#1) | J1(H): Lisière(G1#8), J2(O): Lisière(G9#10), J3(I): Lisière(G9#10), J4(E): Rêve(col. 6), J5(M): Forêt(E:r4.p3), J6(R): Lisière(G1#8) | J1(H): Lisière(G1#8), J2(O): Lisière(G9#10), J3(I): Lisière(G9#10), J4(E): Rêve(col. 6), J5(M): Forêt(E:r4.p3), J6(R): Lisière(G1#8) | 9 | 1 |
| `C1-Public` | J1(H): Lisière(G8#7), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G15#2), J4(E): Forêt(E:r4.p3), J5(M): Lisière(G8#7), J6(R): Rêve(col. 6) | J1(H): Forêt(R:r6.p2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G1#8), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G15#2) | J1(H): Forêt(R:r6.p2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G1#8), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G15#2) | 9 | 0 |
| `C2` | J1(H): Forêt(R:r6.p2), J2(O): Forêt(R:r6.p1), J3(I): Forêt(R:r6.p2), J4(E): Forêt(E:r4.p3), J5(M): Rêve(col. 6), J6(R): Forêt(R:r6.p2) | J1(H): Lisière(G15#2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G8#7), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G8#7) | J1(H): Lisière(G15#2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G8#7), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G8#7) | 7 | 0 |
| `B` | J1(H): Forêt(R:r6.p1), J2(O): Forêt(R:r6.p1), J3(I): Forêt(R:r6.p2), J4(E): Rêve(col. 6), J5(M): Forêt(R:r6.p2), J6(R): Forêt(R:r6.p2) | J1(H): Lisière(G8#7), J2(O): Forêt(I:r3.p4), J3(I): Forêt(M:r5.p1), J4(E): Forêt(I:r3.p4), J5(M): Forêt(I:r3.p4), J6(R): Forêt(M:r5.p1) | J1(H): Lisière(G8#7), J2(O): Forêt(I:r3.p4), J3(I): Forêt(M:r5.p1), J4(E): Forêt(I:r3.p4), J5(M): Forêt(I:r3.p4), J6(R): Forêt(M:r5.p1) | 3 | 0 |
