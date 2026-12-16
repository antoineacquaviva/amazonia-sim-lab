# Fichier-Pont — Passe 3A : Catalogue SSOT des 71 profils V9 & Studio visuel GitHub Pages

**Date :** 16 décembre 2026  
**Statut :** Contrat fonctionnel d'exécution de la **Passe 3A** (`amazonia-sim-lab`, branche `main`).

---

## 1. Périmètre strict et garde-fous

1. **Intangibilité du Cœur V9 scellé :** `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` ne sont jamais modifiés.
2. **Séparation Passe 3A / Passe 3B :**
   - La **Passe 3A** aligne le casting, les doubles bandeaux, les flèches de *Repousse*, fige la Source Unique de Vérité (SSOT) des **30 tuiles / 71 profils candidats**, produit le Studio visuel statique et renforce les portiques de contrôle.
   - Aucun des 71 handlers d'effets de tuiles n'est codé dans `engine/tiles.py` ni aucune nouvelle heuristique dans `bots/agents.py` (réservés à la **Passe 3B**).
3. **Zéro dépendance runtime & zéro API LLM payante :**
   - Côté Python (`engine/`, `bots/`, `campaigns/`, `scripts/`, `tests/`, `verify_lot.py`) : 100 % bibliothèque standard compatible **PyPy 3.11** et **CPython 3.12+**.
   - Côté Web (`docs/`) : HTML5 / CSS3 / ES6+ vanilla pur, sans framework ni CDN externe, fonctionnel à l'identique en `file://` local (via `docs/data/studio_bundle_v9.js`) et en `https://` sur GitHub Pages.
4. **Encodage :** UTF-8 sans BOM et fins de ligne LF (`\n`) sur l'ensemble des livrables.

---

## 2. Alignement officiel des 30 tuiles (`engine/` & `bots/`)

- **`MATRICE_PAIRES` et `SYNERGY_META`** (`G1..G15`, `R1..R10`, `M1..M5`) demeurent strictement inchangés.
- **`TILE_REPOUSSE_SPEC` :** chaque Peuple Gouverneur conserve exactement deux `"[1]"`, deux `"[1+1]"` et un `"[2]"` :
  - **Lot 1 :** `G1` `[1] M▸R`, `G2` `[1] R▸M`, `G3` `[1+1] M▸O`, `G4` `[1] O▸M`, `G5` `[1+1] R▸O`, `G6` `[1+1] O▸R`.
  - **Lot 2 :** `G7` `[2] M▸H`, `R3` `[1] H▸M`, `G8` `[1] M▸E`, `R7` `[1] E▸M`, `G9` `[1+1] R▸H`, `R4` `[1+1] H▸R`, `G10` `[2] R▸E`, `R8` `[1+1] E▸R`.
  - **Lot 3 :** `G11` `[1+1] O▸H`, `R5` `[1+1] H▸O`, `G12` `[2] O▸E`, `R9` `[1] E▸O`, `R1` `[1] H▸E`, `R2` `[2] E▸H`.
  - **Lot 4 :** `G13` `[1+1] M▸I`, `M1` `[1+1] I▸M`, `G14` `[1] R▸I`, `M2` `[1] I▸R`, `G15` `[1] O▸I`, `M3` `[1] I▸O`, `R6` `[2] H▸I`, `M4` `[2] I▸H`, `R10` `[1+1] E▸I`, `M5` `[1+1] I▸E`.
- **Noms officiels (`LOCKED_GARDIEN_CASTING` & `LOCKED_TILE_NAMES`) :** 15 Gardiens (`Le Jaguar`, `Le Caïman noir`, `L'Atèle`, `La Harpie féroce`, `L'Iguane vert`, `Le Toucan toco`, `Le Tapir`, `Le Boto`, `L'Anaconda vert`, `La Matamata`, `L'Ara rouge`, `L'Ibijau`, `Le Tamanoir`, `Le Téju`, `Le Colibri`), 10 Rêves (`R1..R10`) et 5 Nids (`M1..M5`).
- **Doubles bandeaux (`LOCKED_GARDIEN_TRIGGERS`) :** 1er bandeau = déclencheur naturel du Gouverneur, 2nd bandeau = déclencheur secondaire scellé (`10 PARADE`, `9 FURTIVITE`, `11 ENTRAIDE`), garanti sans collision d'accueil sur les 197 tables canoniques (394 tables orientées).
- **Cohérence `TileSpec` :** `engine/core.py` (`apply_final_repousse`) et `bots/agents.py` lisent le motif de Repousse via `cfg.tile_spec(tid).repousse_motif` et `engine/state.py` (`build_catalog(..., dual_gardiens=True)`) applique `LOCKED_GARDIEN_TRIGGERS[tid]`.

---

## 3. Catalogue SSOT (`contracts/tiles_candidates_v9.json`)

- **Version :** `schema_version: "9.3a"`, `updated_at: "2026-12-16"`, `scanner_protocol: { "solo_background": "ETALON_DUAL15", "frontier_pairs_count": 85 }`.
- **Structure :**
  - `lots` (1 à 4) et `frontiers` (1 à 15).
  - `tiles` : **30 tuiles**, **71 profils candidats** (`Lot 1` = 14, `Lot 2` = 18, `Lot 3` = 17, `Lot 4` = 22), tous dotés de `profile_id`, `effect_key`, `title`, `nature` (`BRIQUE` / `TWIST`), `window_tag`, `is_continuous` (10 profils `Tant que...`), `bag_compatible` (`G1:B`, `G8:B`), `active_in_repousse` (`G12:B`, `R6:A`, `M4:B`), `mini_summary` (≤ 45 caractères), `rule_text` intégral exact (zéro vestige lexical banni), et `metrics: null` (réservé au scanner de la Passe 3B).

---

## 4. Compilateur & Studio visuel (`scripts/build_studio_v9.py`, `docs/`)

- `scripts/build_studio_v9.py` compile déterministement `contracts/tiles_candidates_v9.json`, `docs/sources_v9/livret_regles_coeur.md`, les 394 `OrientedAssise` et un éventuel `data/studio_metrics_v9.json` vers `docs/data/studio_bundle_v9.js` (`window.AMAZONIA_STUDIO_V9`).
- L'application statique `docs/index.html`, `docs/studio_v9.css`, `docs/studio_v9.js` fournit 4 onglets :
  1. **Explorateur des 15 Frontières & Double Support** (filtres par Lot, Peuple / Portrait des 5 tuiles gouvernées, Famille, Nature, recherche plein texte, vue côte à côte, bascule Recto / Verso *Repousse* de la Mini-Tuile et Grande Carte Joueur).
  2. **Simulateur de Table (3 à 6 joueurs, 394 tables) & Planche d'Impression A4** (constructeur libre + table miroir, difficultés, Roue de la Forêt circulaire interactive, diagnostic structurel en 5 blocs, impression `@media print` A4 table active ou catalogue complet).
  3. **Établi d'Arbitrage d'Auteur** (`★ Coup de cœur verrouillé`, `✓ Candidat ouvert`, `✕ Écarté`, notes par tuile, sauvegarde `localStorage`, alerte si tous les profils d'une tuile sont écartés, Export/Import JSON, export Markdown presse-papiers pour Gemini).
  4. **Livret de règles du Cœur V9** (rendu structuré et navigable avec sommaire cliquable).

---

## 5. Portes de validation requises

- `uv run python scripts/build_studio_v9.py`
- `uv run python verify_lot.py` (incluant `tests/test_studio_catalog_v9.py` et la porte d'intégrité SSOT/Bundle)
- `uv run python -m campaigns.referentiel --fast --assert-gates`
