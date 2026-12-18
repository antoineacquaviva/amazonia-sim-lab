# Fichier-Pont — Passe 4C : Vérification Complète du Catalogue Scellé V9 & Horlogerie pré-Temps 5

**Date :** 18 décembre 2026
**Statut :** Contrat officiel d'exécution de la vérification du **Catalogue Scellé V9** (`amazonia-sim-lab`, branche `main`, schéma `9.4c-scelle`).

---

## 1. Périmètre & garde-fous absolus (intangibilité du Cœur V9)

1. **Intangibilité stricte (`git diff` strictement vide) :**
   - `docs/sources_v9/livret_regles_coeur.md`
   - `docs/sources_v9/contrat_moteur_coeur.md`
   - `docs/sources_v9/audit_simulateur_temps_3ter.md`
   - `engine/` (tous les fichiers)
   - `bots/` (tous les fichiers)
   - `contracts/tiles_candidates_v9.json` (`schema_version: "9.4b"`, 74 profils / 12 continus / 92 paires)
2. **Empreinte moteur/bots préservée :** `compute_engine_bots_sha256()` demeure strictement égale à celle certifiée en Passe 4B (`c64deeaf76c9a3de812b8945787d3bc2585120dbd30479e2a0f7c1ee4ff566c5`), préservant la validité de l'ensemble des métriques existantes dans `data/studio_metrics_v9.json`.
3. **Contraintes techniques :** 100 % bibliothèque standard Python (`dependencies = []`) compatible **PyPy 3.11** et **CPython 3.12+**, zéro appel API LLM, zéro commentaire `# AUDIT`, encodage UTF-8 sans BOM et fins de ligne LF (`\n`) partout.
4. **Contraintes Web Studio (`docs/`) :** HTML5 / CSS3 / ES6+ vanilla pur hors ligne, **interdiction stricte de toute sous-chaîne `http://` ou `https://`** (même en commentaire).

---

## 2. Définition officielle du Catalogue Scellé V9 (`contracts/catalog_scelle_v9.json`)

Le fichier `contracts/catalog_scelle_v9.json` (`schema_version: "9.4c-scelle"`, `sealed_at: "2026-12-18"`) consigne la sélection officielle des **30 tuiles** issue de l'Optimum Complet de la Passe 4B et des deux arbitrages d'auteur finaux (**`M1:C`** *Rempart d'argile rouge* et **`M4:A`** *Elles portent les songes*) :

- **Décompte global :** **30 tuiles** — **14 Twists** (`TWIST`), **16 Briques** (`BRIQUE`), **5 lois continues** (`R2:B`, `M1:C`, `M2:A`, `M3:C`, `R10:C`).

| Tuile | Choix | Nom de la tuile | Variante retenue | Famille | Nature | Continu |
|---|---|---|---|---|---|---|
| `G1` | `B` | Le Jaguar | Rôdeur invisible dans les fourrés | `GARDIEN` | `TWIST` | Non |
| `G2` | `A` | Le Caïman noir | La Mâchoire des eaux noires | `GARDIEN` | `TWIST` | Non |
| `G3` | `A` | L'Atèle | De cime en cime | `GARDIEN` | `BRIQUE` | Non |
| `G4` | `A` | La Harpie féroce | La Serre du second dé | `GARDIEN` | `BRIQUE` | Non |
| `G5` | `A` | L'Iguane vert | Le Perchoir | `GARDIEN` | `TWIST` | Non |
| `G6` | `A` | Le Toucan toco | La Menace annoncée | `GARDIEN` | `TWIST` | Non |
| `G7` | `B` | Le Tapir | Couché sur la souche | `GARDIEN` | `TWIST` | Non |
| `G8` | `B` | Le Boto | Le Faux Jeton | `GARDIEN` | `TWIST` | Non |
| `G9` | `B` | L'Anaconda vert | Le Serpent sous le songe | `GARDIEN` | `BRIQUE` | Non |
| `G10` | `B` | La Matamata | Un tas de feuilles mortes | `GARDIEN` | `TWIST` | Non |
| `G11` | `A` | L'Ara rouge | Voix aux cent visages | `GARDIEN` | `TWIST` | Non |
| `G12` | `C` | L'Ibijau | Complainte de la lune pâle | `GARDIEN` | `BRIQUE` | Non |
| `G13` | `A` | Le Tamanoir | Un coup de langue | `GARDIEN` | `BRIQUE` | Non |
| `G14` | `B` | Le Téju | Nidification dans les terriers | `GARDIEN` | `BRIQUE` | Non |
| `G15` | `A` | Le Colibri | Le Pollen | `GARDIEN` | `BRIQUE` | Non |
| `R1` | `C` | Le Rêve du Chamane | Résonance des trois anneaux | `REVE` | `BRIQUE` | Non |
| `R2` | `B` | L'Aïeule d'Écorce | Les Carcasses envoûtées | `REVE` | `BRIQUE` | Oui |
| `R3` | `A` | Le Rêve de la Guerrière | Elle fait face | `REVE` | `TWIST` | Non |
| `R4` | `A` | Le Rêve de l'Activiste | L'Alerte publique | `REVE` | `TWIST` | Non |
| `R5` | `B` | Le Rêve de la Cheffe | Elle voit toutes les frontières | `REVE` | `BRIQUE` | Non |
| `R6` | `A` | Le Rêve de la Petite Fille | Les Petites Mains | `REVE` | `BRIQUE` | Non |
| `R7` | `C` | Le Gardien aux Pas Inversés | Sillage des machines envoûtées | `REVE` | `BRIQUE` | Non |
| `R8` | `B` | La Mère des Eaux Noires | Somnolence des eaux stagnantes | `REVE` | `TWIST` | Non |
| `R9` | `A` | Le Siffleur des Brumes | Il siffle, un Gardien répond | `REVE` | `TWIST` | Non |
| `R10` | `C` | Le Tisseur de Lucioles | Clairvoyance bioluminescente | `REVE` | `TWIST` | Oui |
| `M1` | `C` | La Termitière-Cathédrale | Rempart d'argile rouge | `CROISSANCE` | `BRIQUE` | Oui |
| `M2` | `A` | Le Bivouac des Légionnaires | La Fosse grouillante | `CROISSANCE` | `BRIQUE` | Oui |
| `M3` | `C` | Le Guêpier des Hautes Cimes | Les Sentinelles des cimes | `CROISSANCE` | `TWIST` | Oui |
| `M4` | `A` | La Ruche des Mélipones | Elles portent les songes | `CROISSANCE` | `BRIQUE` | Non |
| `M5` | `B` | Les Jardins des Coupe-Feuilles | Mycélium des songes | `CROISSANCE` | `BRIQUE` | Non |

---

## 3. Campagne de vérification complète (`campaigns/verif_catalogue_scelle.py`)

Exécution déterministe sous un unique `multiprocessing.Pool` persistant avec `EXP_SEED_VERIF = 20261218` et appariement CRN `rep_id = assise.pair_id * 100 + rep_l` sur les 30 choix chargés depuis `contracts/catalog_scelle_v9.json` via `build_candidate_catalog(sealed_map)`.

Un pilote local par étapes publiques du moteur (`play_game_stepwise`) enchaîne `run_step1_menace`, `run_step2_wave`, `run_step3_constructions`, `run_step4_assaut`, `run_step5_bilan_menage` sans aucune modification de `engine/`, pour relever en lecture seule :
- le nombre maximal de lois continues actives simultanément après l'étape 3 ;
- le bilan exact Souches / Flèches de Repousse juste à la vraie fin de partie (`ED`), après `R6:A` et avant application des flèches de `quotas_repousse`, vérifié par identité exacte avec les arbres finaux.

### 3.1. Les 4 Volets (mode complet sous PyPy 3.11)
1. **Volet 1 — Étalonnage des 4 difficultés, Double Horizon & Diagnostic des 197 tables (`B2_BONNE_MUET`, `continue_after_early_victory=True`) :**
   - `NORMAL` : `197` tables `DIRECT` × `12` répétitions (`2 364` parties) + contrôle chiral sur `32` tables `MIROIR` × `2` répétitions (`chiral_max_diff == 0.0`). Instrumentation complète `_ExperienceInstrumentedAgent` avec boucle contrefactuelle d'agentivité silencieuse activée sur `rep_l == 0` (`197` parties). Cache mémoire des répétitions `rep_l in 0..5` réutilisé aux Volets 2 et 4.
   - `DECOUVERTE`, `TENDU`, `EXPERT` : `197` tables `DIRECT` × `6` répétitions chacune (`3 546` parties) avec `AttentiveCoreAgent`.
   - Sorties : moyennes & IC95 sur 197 grappes, CVaR20 (parties & tables), effondrements à 0, Double Horizon (`T7`, `delta_t7_minus_ed_pt`, `early_usure_evitee_pt`), causes de fin (`Tour 7`, `Éveil`, `Sommeil`, `Sommeil` avec/sans `H`, `Éveil` par `nb_animaux`), formats `3J..6J`, équité des 6 Peuples (`team` & `ray`), sobriété (`ops`, `ops_per_turn`, `bga_pt`, `bga_6j_p95`, `bga_pre_silence_max == 0`, `bga_mid_strike_max == 0`, `invariant_violations == 0`), tableau des 20 compositions à 3 joueurs et tops/flops des 10 tables extrêmes.
2. **Volet 2 — Échelle de maîtrise, coordination muette & anti-hégémonie (`NORMAL`, `continue_after_early_victory=False`) :**
   - Sur les `197` tables `DIRECT` × `3` répétitions (`rep_l in 0..2`) : `B0_HASARD`, `B1_MYOPE`, `B1_5_OCCASIONNEL`, `C1_SILO_AVEUGLE`, `C2_SILO_PRIVE`, `C4_ATTENTIF_OUVERT` et les 6 doctrines `S1..S6`.
   - Sur `60` tables stratifiées (`20`×3J + `15`×4J + `15`×5J + `10`×6J) × `2` répétitions (`rep_l in 0..1`) : `B3_EXCELLENTE_MUET` et `B4_EXCELLENTE_OUVERT`.
   - Mesure appariée vs `B2_BONNE_MUET`, gain de coordination muette à 3J (`B2 - C1`, `B2 - C2`) et absence de doctrine hégémonique.
3. **Volet 3 — Horlogerie Temps 5 (2 364 parties `NORMAL` du Volet 1) :**
   - Bilan Souches / Flèches de Repousse par Peuple (`M, R, O, H, E, I`) et par format (`3J..6J`) : `r6a_convertis`, `souches_dispo`, `fleches_quota`, `arbres_convertis`, `fleches_perdues`, `souches_orphelines`.
   - Fiche des 30 tuiles (`built_pct`, `mean_build_turn`, `mat_acts_pg`, `rooted_pct`, `active_end_pct`, `bandeau_split_pct` des 15 Gardiens, `silent_agency_pct`, `dom_pct`, `tie_pct`, `tve_profile_pct` des 14 Twists) et 4 Piliers globaux.
4. **Volet 4 — Ablation Leave-One-Out appariée CRN sur chacune des 30 tuiles (`NORMAL`, `reps = 6`) :**
   - Comparaison appariée sur les ~64 tables `DIRECT` de présence de chaque tuile `tid` (`rep_l in 0..5`) contre `LOO_NEUTRE(tid)` et `LOO_ETALON(tid)` pour mesurer le gain propre du texte recto, l'apport en écosystème réel et l'impact en arrêts BGA/tour.

### 3.2. Livrables générés
- `data/rapports/rapport_verif_catalogue_scelle.md` (rapport en 5 sections) ;
- `data/digests_executifs/digest_verif_catalogue_scelle.json` (`< 32 768` octets, vérifié par assertion) ;
- Mise à jour non destructive de `data/studio_metrics_v9.json` (ajout/rafraîchissement de la clé racine `"verif_catalogue_scelle"` en conservant toutes les clés Passe 3ter/4B), suivie de `scripts/build_studio_v9.py` et `verify_lot.py`.
- En mode `--fast` (Sandbox) : 16 tables `DIRECT` (`8`×3J dont `N3-HEI`, `N3-MOI`, `N3-EOI`, `N3-HMO`, + `3`×4J + `3`×5J + `2`×6J) + 6 `MIROIR`, `reps = 1`, Volet 4 sur 4 tables de présence par tuile × 1 rep, sorties isolées dans `.tmp_runs/verif_scelle_fast/` en `< 20 s` sans modifier `data/`.

---

## 4. Mise à jour légère du Studio V9 & validation

- `scripts/build_studio_v9.py` expose `"sealed_catalog_v9"` (depuis `contracts/catalog_scelle_v9.json`, `None` si absent) et `"verif_catalogue_scelle"` (depuis `data/studio_metrics_v9.json`, `None` si absent).
- `docs/index.html`, `docs/studio_v9.js`, `docs/studio_v9.css` : ajout du bouton **`Charger le Catalogue Scellé V9 (30 ★)`** dans les Onglets 1 et 3, et de l'encart vert forêt **`Catalogue Scellé V9 — Bilan de Vérification Complet`** en tête du comparateur de l'Onglet 1 lorsque `DATA.verif_catalogue_scelle` est peuplé.
- Commande VM (PyPy 3.11) :
  ```bash
  git pull --ff-only origin main && ./scripts/run_verif_catalogue_vm.sh
  ```
