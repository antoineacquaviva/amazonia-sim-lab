# Fichier-Pont — Passe 4B : Retouches scellées, Scan exact des 768 catalogues & Comparateur Studio

**Date :** 17 décembre 2026
**Statut :** Contrat fonctionnel d'exécution de la **Passe 4B** (`amazonia-sim-lab`, branche `main`, SSOT `9.4b`).

---

## 1. Garde-fous absolus & intangibilité du Cœur V9

1. **Intangibilité stricte du Cœur V9 scellé et de l'archive d'audit (`git diff` vide) :**
   - `docs/sources_v9/livret_regles_coeur.md`
   - `docs/sources_v9/contrat_moteur_coeur.md`
   - `docs/sources_v9/audit_simulateur_temps_3ter.md`
2. **Invariance du socle :** identité bit-pour-bit préservée sur `BLANC`, `ETALON` et `ETALON_DUAL15` (10/10 portes au Référentiel), symétrie chirale exacte (`0.000 pt`) sur les paires miroirs.
3. **Contraintes techniques :** 100 % bibliothèque standard Python (`dependencies = []`) compatible **PyPy 3.11** et **CPython 3.12+**, zéro appel API LLM, zéro commentaire `# AUDIT` dans les fichiers `.py`, encodage UTF-8 sans BOM et fins de ligne LF (`\n`) partout.
4. **Contraintes Web Studio (`docs/`) :** HTML5 / CSS3 / ES6+ vanilla pur hors ligne, **interdiction stricte de toute chaîne `http://` ou `https://`**.

---

## 2. Les 6 retouches de variantes scellées dans le SSOT `9.4b`

`contracts/tiles_candidates_v9.json` passe en `schema_version: "9.4b"` (`updated_at: "2026-12-17"`), en conservant les **30 tuiles**, **74 profils**, **92 paires 2×2** et `metrics: null`. Le nombre de profils continus passe de `13` à **`12`** (`R1:C` devenant ponctuel sur glissement par Tambour) :

1. **`G10:A` (*La Matamata* — *L'Anneau sous les feuilles*) :** plafond d'au plus **1 anneau d'Altération au sol entretenu simultanément par emplacement hôte** (s'applique aussi à une copie par `G11:A` sur son propre emplacement) ; l'anneau encore au sol retourne en réserve si la Matamata quitte *La Piste des Gardiens*.
2. **`R8:B` (*La Mère des Eaux Noires* — *Somnolence des eaux stagnantes*) :** promu **`TWIST`**, fenêtre **`MENAGE`**. À chaque Ménage, tant que ce Rêve est actif et que *Le Patron* surveille un rayon de la table, possibilité de placer ou laisser *Le Patron* devant le rayon `E` ou `R` pour faire Glisser ce Rêve d'1 case vers la gauche (avec saut par-dessus toute case occupée).
3. **`R9:A` (*Le Siffleur des Brumes* — *Il siffle, un Gardien répond*) :** promu **`TWIST`**. À sa construction, pose libre sur **n'importe quelle case libre (`1..6`)** de *La Piste des Tactiques* ; à sa résolution, déclenche aussitôt 1 Gardien actif au choix.
4. **`R1:C` (*Le Rêve du Chamane* — *Résonance des trois anneaux*) :** `is_continuous: false`, fenêtre **`REVE_RESOLUTION`**. Se déclenche uniquement lorsque le pion Tambour fait Glisser **ce Rêve** (y compris lors de la sortie en `REPOUSSE` depuis la case 1, ou via la mémoire `R2:A`), pour Altérer 1 machine sur le rayon `H` ou `E`.
5. **`M1:C` (*La Termitière-Cathédrale* — *Rempart d'argile rouge*) :** lors de toute Parade sur **l'un des 2 rayons de sa frontière**, les Insectes présents comptent normalement en défense mais aucun Insecte n'est dépensé vers la réserve.
6. **`R6:A` (*Le Rêve de la Petite Fille* — *Les Petites Mains*) :** au Décompte final, dès que ce Rêve est **Actif ou en Repousse**, chaque Insecte encore présent en forêt retourne 1 Souche **de son rayon** en Arbre debout (en plus des flèches de Repousse).

---

## 3. Câblage moteur (`engine/`), bots (`bots/agents.py`) & invariance locale hors table

- Mise en conformité complète de `engine/core.py`, `engine/effects_v9.py`, `engine/regles.py` et `bots/agents.py` avec les 6 retouches ci-dessus.
- **Correctif d'invariance stricte de localité hors table :** dans `bots/agents.py`, toute lecture de tuile hors frontières actives de la table (`R6`, `M4`, `G2`, etc.) est protégée par `obs.cfg.slot_of_tile(...) is not None` (et correction du nom `"R10_A_FIL_DE_FEUX_FOLLETS"` dans `_score_reve`), garantissant qu'aucune tuile absente de `cfg.frontier_slots` n'influence une partie à 3, 4 ou 5 joueurs.

---

## 4. Pipeline Passe 4B (`campaigns/passe_4b.py` & `scripts/run_passe_4b_vm.sh`)

### 4.1. Cadre combinatoire des 768 catalogues (21 verrouillées + 9 réouvertes)
- **21 tuiles verrouillées :** `G1:B, G2:A, G3:A, G4:A, G6:A, G7:B, R3:A, G8:B, R7:C, G9:B, R8:B, G11:A, G12:C, R9:A, R1:C, R2:B, G13:A, M2:A, G15:A, R6:A, M5:B`.
- **Cercle 1 (48 combinaisons) :** `R10 ∈ {A,B,C}`, `M3 ∈ {B,C}`, `M4 ∈ {A,B}`, `M1 ∈ {B,C}`, `R4 ∈ {A,B}`.
- **Cercle 2 (16 combinaisons) :** `G5 ∈ {A,B}`, `G10 ∈ {A,B}`, `G14 ∈ {B,C}`, `R5 ∈ {A,B}`.
- **Panel initial de référence (`AUTHOR_INITIAL_9`) :** `R10:A, M3:B, M4:A, M1:C, R4:B, G5:A, G10:B, G14:C, R5:A`.

### 4.2. Déroulement en 4 étapes sur un `multiprocessing.Pool` unique
1. **Étape 1 — Référentiel Cœur & Rafraîchissement ciblé des 6 profils retouchés :** vérification 10/10 portes du Référentiel, réévaluation CRN Volet 1 (baseline `S00`, 6 retouchés et 13 duels impactés sur les frontières `7, 9, 10, 11, 14`), Volet 2 (36 catalogues équilibrés avec agentivité silencieuse ciblée sur les 6 retouchés) et Volet 3 (60 décisions × 6 avenirs sur `G10:A, R8:B, R9:A, R1:C`), puis fusion avec les 68 profils non modifiés de `data/studio_metrics_v9.json`.
2. **Étape 2 — Scan exact des 768 catalogues par déduplication locale :** évaluation de toutes les paires `(a_idx, local_key)` uniques sur les 197 tables `DIRECT` (`reps=4` ; `--fast`: 24 tables stratifiées × `reps=1`), reconstruction exacte des 768 catalogues et des effets marginaux des 9 tuiles réouvertes.
3. **Étape 3 — Objectif `J(cat)` sur 100 & 3 Finalistes contrastés :**
   - `score_twist` (/30) + `score_moteurs` (/25) + `score_equite` (/20) + `score_fins` (/15) + `score_agentivite` (/10) − `penalites`.
   - `CAT_1_PANEL_INITIAL` (*Panel 25 + 5 Retouché*, 0 échange) · `CAT_2_CERCLE_1` (optimum Cercle 1 à ≥ 2 écarts de `CAT_1`) · `CAT_3_OPTIMUM_COMPLET` (optimum global à ≥ 2 écarts Cercle 2 vs `CAT_2` et distance totale ≥ 3 vs `CAT_1`).
4. **Étape 4 — Certification multi-doctrines & 4 difficultés :** `NORMAL` (`B2_BONNE_MUET`, 197 tables × 8 reps + contrôle chiral 16 paires miroirs à `0.000 pt`) et 6 bras de robustesse sur 40 tables stratifiées × 2 reps (`B3_EXCELLENTE_MUET`, `S2_RUSH_EVEIL`, `S3_RUSH_SOMMEIL`, `DECOUVERTE`, `TENDU`, `EXPERT`).

---

## 5. Studio V9 : Comparateur des 3 Catalogues Complets & Cadre 4B

- Mise à jour de `TILE_QUESTIONS` (`R1, R6, R8, R9, M1`) et du détail de fin de partie de `R6:A` dans `scripts/build_studio_v9.py`, avec exposition de `catalogs_4b` (`null` si absent).
- Ajout dans `docs/index.html` / `docs/studio_v9.js` / `docs/studio_v9.css` :
  - `MENAGE: "Ménage (fin de tour)"` dans `WINDOW_LABELS` ;
  - section **Comparateur des 3 Catalogues Complets (Passe 4B)** dans l'Onglet 1 (entre Zone B et Zone C, affichée dès que `DATA.catalogs_4b` est peuplé), rédigée en français clair sans sigle technique brut, avec pastilles cliquables ouvrant la tuile en Zone A et boutons **`Tester sur la Roue (Onglet 3)`** et **`Retenir ces 30 tuiles (★)`** ;
  - bouton secondaire **`Charger le cadre 4B (21 ★ + 9 ouvertes)`** dans la Zone C.

---

## 6. Validation & Tir complet sur `amazonia-vm`

1. En Sandbox : `uv run python -m campaigns.referentiel --fast --assert-gates`, `uv run python -m campaigns.passe_4b --fast` (`< 35 s`, sorties isolées sous `.tmp_runs/passe_4b_fast/`), `uv run python scripts/build_studio_v9.py` et `uv run python verify_lot.py` (**7/7 portes vertes**).
2. Sur `amazonia-vm` (PyPy 3.11) :
   ```bash
   git pull --ff-only origin main && ./scripts/run_passe_4b_vm.sh
   ```
   Produit `data/studio_metrics_v9.json` (`schema_version: "9.4b"`, `fast_mode: false`, `"catalogs_4b"`), `data/rapports/rapport_passe_4b.md`, `data/digests_executifs/digest_passe_4b.json` (`< 32 768` octets) et recompile `docs/data/studio_bundle_v9.js` avant de valider `verify_lot.py` (7/7 portes).
