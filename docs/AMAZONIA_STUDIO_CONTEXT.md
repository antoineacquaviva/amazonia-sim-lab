# AMAZONIA DOC STUDIO — Référentiel Fonctionnel & Technique (`v8.0` SSOT)

> **Usage IA (Pièce Jointe de Prompt)** : Ce document décrit l'architecture SSOT `v8.0` (Cœur V8 scellé — Chantiers 1 à 6 : piste `P5_12233` à Dernier Rempart dynamique et Coupe rase, piste fixe *La fumée du cigare* à 6 colonnes orientant `394` assises / `197` paires chirales, Piste des Tours en `3` Actes à `2` bascules matérielles, Le Patron plafonné à `max 1` tuile démontée/tour avec figurine posée devant le paravent, Défausse du tour et zéro fouille du sac, Le Campement `N − 1` Sabotages, `6` Peuples actifs dès le Tour 1, `6` Verbes officiels, `4` Fenêtres, `18` invariants `INV-01..18` et `30` tuiles neutres `V8-C6-Blanc`). Toute modification proposée par une IA doit éditer les contrats de `contracts/`, exécuter `uv run python scripts/build_studio_artifacts.py` et passer `uv run python verify_lot.py` à 100 % au vert.

---

## 1. Identité & Rôle dans l'Écosystème

- **Projet** : *Amazonia : Dernier Rempart* — Jeu de société coopératif asymétrique à communication muette (`3` à `6` joueurs, `8` tours max en `3` Actes).
- **Socle éditorial, noyau PyPy & tuiles actif** : **`v8.0` (`schema_version: "8.0.0"`)** — *Source Unique de Vérité `docs/sources_v8/regles_coeur_v8.md` & `docs/sources_v8/referentiel_evaluation_v8.md` sur châssis unique `P5_12233` (`11 × N`, Bulldozer sur la parcelle 2 / Abatteuse sur la parcelle 3) et `30` tuiles neutres `V8-C6-Blanc`*.
- **Archives sanctuarisées** :
  - Archives historiques intactes et vérifiées par SHA-256 : `contracts/v7_0_socle_locks.sha256` (`rules_canon_v7_0.json`, `physical_and_edge_invariants_v7_0.json`, `tiles_canon_v7_0.json`, `archive/effects_v7_0/`), `contracts/v6_5_socle_locks.sha256`, `contracts/v6_4_socle_locks.sha256`, `contracts/v6_2_socle_locks.sha256`, `contracts/tiles_canon_v6_3.json`, `contracts/panels/panel_{1,2,3}.json`.
  - L'archive `v7.0` et l'archive `v6.5` restent consultables en lecture seule dans l'Explorateur.
- **Dépôt & Hébergement** :
  - GitHub : `https://github.com/antoineacquaviva/amazonia-sim-lab` (`docs/`)
  - Production (GitHub Pages) : `https://antoineacquaviva.github.io/amazonia-sim-lab/`
- **Architecture Source Unique de Vérité (SSOT `v8.0`)** :
  1. `contracts/rules_canon_v8_0.json` : contrat formel typé du Cœur `v8.0` (châssis `P5_12233` départ décalé `BULLDOZER_P2_ABATTEUSE_P3`, piste fixe *La fumée du cigare* `1 Enfoncement · 2 Incursion ↻ · 3 Revers +1 · 4 Pilonnage +1 · 5 Incursion ↺ · 6 Pilonnage +1`, Dernier Rempart dynamique à Coupe rase, Frappe à blanc, Piste des Tours en 3 Actes, Le Patron plafonné avec figurine devant le paravent, Défausse du tour et zéro fouille du sac, Le Campement `N − 1` Sabotages, 6 Peuples actifs dès le Tour 1, Inhalation en colonne 1 et Enracinement à l'Accalmie avec joker Nid `min(1, N_rep)`, **6 Verbes officiels** et **4 Fenêtres**).
  2. `contracts/physical_and_edge_invariants_v8_0.json` : registre permanent des **18 invariants** (`INV-01` à `INV-18`, catégories `MATERIEL`, `CAS_LIMITE`, `GOUVERNANCE`) avec assertions vérifiables dans le livret joueur (`data-inv="INV-XX"`).
  3. `contracts/tiles_canon_v8_0.json` & `contracts/tiles_canon_v8_0.schema.json` : catalogue `V8-C6-Blanc` (`30` emplacements neutres conservant icônes d'accueil et versos Repousse `[1, 1, 1+1, 1+1, 2]`, `22` pictogrammes V8, `30/30` `NEUTRAL_V8_0_BLANC`, `0` erreur de schéma et `394/394` assises orientées `OK` sous `scripts/audit_394_v8.py`).
  4. **Compilateur dérivé unique** (`scripts/build_studio_artifacts.py`) : génère les fichiers dérivés `v8.0` (`docs/data/canon_v8_0_data.js`, `docs/data/catalog_v8_0.json`, `docs/data/spec_formelle_v8_0.json`, `data/spec_bundle_v6_0.json`, `data/studio_lock.json`) ainsi que toutes les couches archives (`docs/data/*_v7_0.*`, `docs/data/*_v6_5.*`, `docs/data/*_v6_4.*`, `docs/data/*_v6_0.*`, `docs/data/panels_v6_3_data.js`).

---

## 2. Le Socle `v8.0` & les 18 Invariants (`INV-01` à `INV-18`)

### 2.1. Forêt finie, Piste fixe chirale & Sac opaque sans fouille
- **Forêt finie & Dernier Rempart (`INV-01`)** : dotation finie exacte de `11 × N` pions uniques recto-verso (`Arbre debout` / `Souche`) sur `5` parcelles `1 - 2 - 2 - 3 - 3` (Bulldozer en `p=2`, Abatteuse en `p=3`). Sur chaque rayon non rasé, la parcelle survivante la plus proche du cœur est son unique **Dernier Rempart** (Coupe rase sur toute Percée).
- **La fumée du cigare & Seuil unique (`INV-02`, `INV-03`)** : 6 colonnes fixes (`1 Enfoncement`, `2 Incursion ↻`, `3 Revers +1`, `4 Pilonnage +1`, `5 Incursion ↺`, `6 Pilonnage +1`) orientant `394` assises (`197` paires chirales). `Seuil = chiffre gravé + 1_{col ∈ {3, 4, 6}}` (`max 4`). Débordement sans bouger à Seuil `+0` sur le Dernier Rempart voisin en `2`/`5`, rabattement Sur place si impossible, et **Frappe à blanc** d'une Abatteuse à `0` Arbre hors Dernier Rempart.
- **Sac opaque, Défausse du tour & Le Campement (`INV-04`, `INV-05`)** : `0` fouille du sac ; jeton d'un rayon rasé écarté définitivement dans la boîte avec repioche immédiate ; Défausse du tour ouverte remise au sac en un seul geste au Ménage ; Le Campement à `2` places (`N − 1` Sabotages au départ).

### 2.2. Trois Actes, Le Patron, Défenseurs & Six Peuples actifs dès le Tour 1
- **Trois Actes & Le Patron (`INV-06`, `INV-17`)** : Acte 1 *La Confrontation* (T1 sans Patron), Acte 2 *Le Patron* (T2–5, bascule Case 2, `2` dés cachés sous paravent), Acte 3 *L'Assaut* (T6–8, bascule Case 6 : `1` seul dé hors Oiseaux, frappe jumelée du Patron et `2` tirages bonus au `max(2d6)`). Sanction du Patron plafonnée à `max 1` tuile active démontée au 1er Arbre debout abattu, figurine aussitôt posée **devant le paravent**.
- **Séjour unique des Défenseurs & Pièges (`INV-08`, `INV-09`)** : retour immédiat en main hors forêt ; en forêt, une Parade classique couche les Défenseurs debout qui continuent de compter au Seuil ce tour. Unicité stricte `≤ 1` Piège par parcelle.
- **Six Peuples actifs dès le Tour 1 (`INV-11` à `INV-16`)** : **Duel** mono-face bloquant entrée et sortie (`M`), **Croc fondateur** agile à `≥ 1` Défenseur debout sur tout rayon (`R`), `2` dés T1–T8 + **Vigie** en fin d'Étape 1 ouvrant le **Ralliement** du 1er Défenseur (`O`), Chamanes universels dès le 1er pion avec **Tambour** (`2` Étouffements) et **Chant** (**Dérive Passe-Muraille**) (`H`), `3` Altérations en circuit fermé avec fondatrice et **Envoûtement** (`E`), `5` Insectes en circuit fermé avec fondateurs, **Éclosion** (`Pondre 1`) et **Harcèlement** libre (`I`).
- **Accalmie, Victoires anticipées & 6 Verbes (`INV-07`, `INV-10`, `INV-18`)** : Accalmie aux Tours 1–7 (`≤ 1` action/Peuple), **Inhalation** en colonne 1 et **Enracinement** à l'Accalmie (Gardien incliné ou Nid actif), joker Nid `min(1, N_rep)` commun à *Le Sommeil du Patron* (`o + 1`) et à *L'Éveil de la Forêt* (`A + 1` et `0` Percée). **6 Verbes officiels** : **Reculer**, **Étouffer**, **Altérer**, **Semer au sac**, **Glisser un Rêve**, **Pondre k**.

---

## 3. Règles d'Or de Maintenance
1. **SSOT d'abord** : modifier `contracts/*_v8_0.json` puis exécuter `uv run python scripts/build_studio_artifacts.py`.
2. **Tableau de conservation `INV-01..INV-18`** : obligatoire sur le livret (`data-inv="INV-XX"`).
3. **Porte de validation** : `uv run python verify_lot.py` doit passer à **`10/10` portes vertes** (SHA-256 noyau/socle `v6.2`/`v6.4`/`v6.5`/`v7.0`/`v8.0`, AST, zéro API LLM, cohérence Studio `v8.0`, linter & audit `394` assises `v8.0` + archives `197` assises, scanner anti-vestiges & termes retirés, `ruff`, `pyright`, `pytest`, fuzzer PyPy `mem_debt == 0` et `0` violation `M11.1`).
