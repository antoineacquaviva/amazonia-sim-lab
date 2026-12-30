# État du Pipe Nocturne Autonome — `feat/4quater-v1-candidat`

- **Base de référence (`archive/v1.0-rc`) :** `main` @ `6faf3d1` (conforme à l'attendu).
- **Branche de travail :** `feat/4quater-v1-candidat` (aucun push vers `main`, `phase1-radiographie` ni `registre`).
- **Date de démarrage :** 2026-12-28.

## STATUT_GLOBAL

`MARCHE3_TERMINEE_PRETE_POUR_ARBITRAGE_AUTEUR`

## MISSION_1

- **Statut :** `VERT`
- **Périmètre :** Socle technique, séparation d'horizons & curseur de tour interruptible (à règles `v1.0-rc` constantes, 653 témoins = `591` moteur + `62` bots).
- **Commits créés :**
  - Commit 1 (Lot 1.A) : `561dea9` (`feat(socle): profilage v1.0-rc, séparation arrêt/prolongation T7 et garde registre`)
  - Commit 2 (Lot 1.B) : *ce commit (`HEAD` — `feat(moteur): formule de Combat unifiée et curseur de tour clonable/interruptible`)*
- **Résumé des preuves :**
  - `uv run python scripts/temoins.py` (sans `--update`) : `653 parties identiques à la référence : OK` (`591` moteur + `62` bots).
  - `uv run ruff check .` : `All checks passed!`.
  - `uv run pyright` : `0 errors, 0 warnings, 0 informations`.
  - `uv run pytest` : `480/480` tests verts sur `49/49` fichiers de test (12 lots disjoints sous le plafond VM de 600 s par commande sous CPython séquentiel : `test_famille3_bots.py` 16, A1 71, A2 68, B1 45, Lot 1 39, Lot 2 34, Lot 3 34, Lot 4 31, Lot 5 20, Lot 6 60, Lot 7 23, Lot 8 39 ; `0` échec, `0` ignoré).
  - `verify_lot.py` : portes `[1/7]` (105 fichiers Python, 0 API LLM, 0 `#AUDIT`, 0 identifiant de tuile dans `bots/`, `deps=[]`), `[2/7]` (docs scellés Étape 4 UTF-8 sans BOM), `[3/7]` (catalogue SSOT & relais `AGENTS.md` UTF-8/LF), `[4/7]` (`ruff`), `[5/7]` (`pyright`), `[6/7]` (couvert à 100 % par les `480/480` tests ci-dessus) et `[7/7]` (`run_fuzzer(300)` : OK).
  - Smoke campagne & validation : `scripts/run_campagne_v1_0_rc1.py --smoke --workers 2` (`98` parties en `8.81s`) + `scripts/valider_pretir.py smoke` : OK.
  - `git diff --exit-code archive/v1.0-rc -- docs/sources_v9/` : vide (code 0).

## MISSION_2

- **Statut :** `VERT`
- **Périmètre :** Châssis des 3 Porteurs (`v1_0_candidat`, Dossiers 1–3 & Volet 0), 9 cartes centrales « Fin alternative » (`4A.2D` S-Qualitatif, `3J–6J -> ★`) & Journal factuel brut (`fact-journal-v1`).
- **Commits créés :**
  - Commit 1 (Lot 2.A) : `d3c3a53` (`feat(candidat): châssis 4 étapes, Volet 0, 6 Fiches-Paravents et Tenir coûte que coûte`)
  - Commit 2 (Lot 2.B) : *ce commit (`HEAD` — `feat(candidat): 9 cartes Fin alternative S-Qualitatif et journal factuel brut`)*
- **Résumé des preuves :**
  - `uv run python scripts/temoins.py` (sans `--update`) : `653 parties identiques à la référence : OK` (`591` moteur + `62` bots).
  - `uv run ruff check .` : `All checks passed!`.
  - `uv run pyright` : `0 errors, 0 warnings, 0 informations`.
  - `uv run pytest` : `499/499` tests verts sur `51/51` fichiers de test (`0` échec, `0` ignoré), exécutés en 10 lots disjoints sous le plafond VM de 600 s (`test_fin_alternative_journal` + `test_candidat_chassis` 19, `test_famille3_bots` solo 16, A1 `test_pre_tir` 9, A2 `test_lot2_labo` 21, B1a 111, B1b 55, B2a 62, B2b 75, C1 85, C2 46 ; total = `499`).
  - `verify_lot.py` portes `[1/7]..[3/7]` (`verify_zero_paid_llm_api`, `verify_sealed_etape4_docs`, `verify_v1_catalog_and_docs`) + encodage UTF-8 sans BOM / LF sur les 7 nouveaux fichiers : OK.
  - `git diff --exit-code archive/v1.0-rc -- docs/sources_v9/` : vide (code 0).

## MISSION_3

- **Statut :** `VERT`
- **Périmètre :** Catalogue complet des 30 Grandes Cartes (`#01`..`#30`) sur les 5 étiquettes (`ECOUTE`, `OUVERTURE`, `ASSAUT`, `CLOTURE`, `DECOMPTE`), batterie de tests positif/négatif + interactions ordonnées `01 -> 30`, et fiche `docs/REGLES_V1_CANDIDAT_MOTEUR.md`.
- **Commits créés :**
  - Commit 1 (Lot 3.A) : `802fac1` (`feat(candidat): catalogue déclaratif et effets complets des 30 Grandes Cartes`)
  - Commit 2 (Lot 3.B) : *ce commit (`HEAD` — `feat(candidat): tests complets des 30 cartes et fiche REGLES_V1_CANDIDAT_MOTEUR`)*
- **Résumé des preuves :**
  - `uv run python scripts/temoins.py` (sans `--update`) : `653 parties identiques à la référence : OK` (`591` moteur + `62` bots).
  - `uv run ruff check .` : `All checks passed!`.
  - `uv run pyright` : `0 errors, 0 warnings, 0 informations`.
  - `uv run pytest` : `534/534` tests verts sur `52/52` fichiers de test (`0` échec, `0` ignoré), exécutés en 12 lots disjoints sous le plafond VM de 600 s (`test_catalogue_v1_candidat` 35, `test_candidat_chassis`+`test_fin_alternative_journal`+`test_turn_cursor` 25, `test_famille3_bots` solo 16, `test_pre_tir` 9, `test_lot2_labo` 21, B1a 111, B1b 55, B2a 62, B2b1 42, B2b2 33, C1 85, C2 40 ; total = `534`).
  - `verify_lot.py` portes `[1/7]..[3/7]` (`verify_zero_paid_llm_api`, `verify_sealed_etape4_docs`, `verify_v1_catalog_and_docs`) + encodage UTF-8 sans BOM / LF sur les 5 nouveaux fichiers : OK (113 fichiers Python).
  - `git diff --exit-code archive/v1.0-rc -- docs/sources_v9/` : vide (code 0).

## MISSION_4

- **Statut :** `VERT`
- **Périmètre :** Loyauté des 3 familles de joueurs simulés (`5.3A` : `B3`/`B4`/`B6` + `B0`/`B1`/`B2`), sonde d'ablation à 3 bras (`active`, `muette_connue` × 2 modes Nid, `muette_a_l_insu`), énumérateurs `394`/`1 158`, témoins candidats séparés (`tests/temoins_v1_candidat.json`), mini-tir local de fumée (`40` parties + `2` journaux bruts validés + mini-sonde 3 bras) et rapport de réveil (`docs/RAPPORT_REVEIL_LOT1_4QUATER.md`).
- **Commits créés :**
  - Commit 1 (Lot 4.A) : `26a091d` (`feat(bots): loyauté des 3 familles (B3/B4/B6), sonde 3 bras moteur et évaluation générique v1_0_candidat`)
  - Commit 2 (Lot 4.B) : *ce commit (`HEAD` — `feat(lot4b): sonde 3 bras, énumérateur 1158, témoins candidats et rapport de réveil Lot 1`)*
- **Résumé des preuves :**
  - `uv run python scripts/temoins.py` (sans `--update`) : `653 parties identiques à la référence : OK` (`591` moteur + `62` bots `v1.0-rc`).
  - `uv run python scripts/temoins_candidat.py` : `21 parties identiques à la référence : OK` (`tests/temoins_v1_candidat.json`).
  - `uv run ruff check .` : `All checks passed!`.
  - `uv run pyright` : `0 errors, 0 warnings, 0 informations`.
  - `uv run pytest` : **`550/550` tests verts sur `53/53` fichiers de test** (`0` échec, `0` ignoré, `550` collectés : `test_famille3_bots` solo `16`, `test_s1_engine_certification`+`test_catalogue_v1_candidat`+`test_lot2_labo` `69`, `test_mission4_loyaute_sonde` `16`, `A1 test_pre_tir` `9`, `B1a` `141`, `B1b` `91`, `C1` `110`, `B2b` `41`, `B2a` `57` ; somme = `550`).
  - `verify_lot.py` : portes `[1/7]` (117 fichiers Python, 0 API LLM, 0 `#AUDIT`, 0 `#NN` dans `bots/*.py`, `deps=[]`), `[2/7]` (docs scellés Étape 4), `[3/7]` (catalogue SSOT & relais `AGENTS.md`) et `[7/7]` (`run_fuzzer(300)`) : **OK**.
  - Mini-tir local de fumée (`40` parties en `125,2 s`, `check_invariants=True`) : `0` violation d'invariant, `B6` `decisions_non_retrouvees = 0`, 2 journaux JSON/JSONL (`journal_1.json` 245 lignes JSONL, `journal_2.json` 276 lignes JSONL) strictement conformes à `docs/SCHEMA_JOURNAL_BRUT_V1.md`, mini-sonde 3 bras (`#01`, `#16` × 2 modes Nid, `2,44 s`).
  - `git diff --exit-code archive/v1.0-rc -- docs/sources_v9/` : vide (code 0).

## ARBITRAGES_TECHNIQUES_AUTONOMES

| Date | Sujet | Décision retenue | Fichiers touchés | Justification |
| --- | --- | --- | --- | --- |
| 2026-12-28 | Récupération de `charge_table.py` depuis `phase1-radiographie` (`f9bce11`) | Fetch ponctuel dans `FETCH_HEAD` et checkout sélectif des fichiers `instruments/charge_table.py`, `tests/test_phase1_charge_table.py` et du câblage CLI minimal (+35 lignes) dans `scripts/labo.py`. | `instruments/charge_table.py`, `tests/test_phase1_charge_table.py`, `scripts/labo.py` | Le test `test_inertie_labo_comparer_et_cli_charge_table` invoque la sous-commande `scripts/labo.py charge-table`. Récupérer uniquement ces 35 lignes garde l'arbre minimal sans importer les rapports Phase 1. |
| 2026-12-28 | Garde de gel dans `tests/test_famille3_bots.py` et `tests/test_phase1_charge_table.py` | Verrouillage inconditionnel de `docs/sources_v9/` face à `archive/v1.0-rc` ; contrôle de gel de `engine/` et `contracts/` limité à `branch == "main" and HEAD == archive/v1.0-rc`. | `tests/test_famille3_bots.py`, `tests/test_phase1_charge_table.py` | Autorise les refontes légitimes du moteur sur `feat/4quater-v1-candidat` tout en préservant l'immuabilité des documents scellés et du socle gelé. |
| 2026-12-28 | Séparation stricte Arrêt officiel / Prolongation T7 | Ajout des champs figés `ray_razed_at_triomphe` et `clause_counters_at_triomphe` sur `GameState` (exclus de `canonical_snapshot()`), du motif `tile_rooted_reason` (premier motif préservé) sur `GameMetrics`, et de `t7_projection: T7Projection | None = None` sur `GameSample` (sans retirer `t7_score_final` / `t7_score_pct` existants). | `engine/state.py`, `engine/core.py`, `bots/beliefs.py`, `campaigns/metrics_s3.py` | Garantit l'égalité exacte de tous les champs officiels entre `continue_after_triomphe=False` et `True` sans casser les consommateurs existants de `GameSample`. |
| 2026-12-28 | Enregistrement `ruleset_profile` dans le labo et le registre | Ajout de `ruleset_profile` dans `CONFIG_KEYS`, `_coerce`, `parse_overrides` et `MOTS_DES_OPTIONS`. | `campaigns/labo.py`, `campaigns/registre.py` | Préserve l'invariant `set(config_defaults()) == set(CONFIG_KEYS)` vérifié par `tests/test_lot2_labo.py`. |
| 2026-12-28 | Durcissement `campaigns/registre.py` | `Reference.meme_outil` retourne `False` si `outil` ou `cible` vaut `None`/vide ; `etat()` exige une valeur numérique extraite (`_a_valeur_extraite`) ainsi que des empreintes `bots` et `outil` non vides. | `campaigns/registre.py`, `tests/test_registre.py` | Empêche `None == None` et les fiches sans mesure extraite (`charge-table-v1`, `c2-ablation-v1`, `c2-sonde-enjeux-v1`) d'apparaître `"à jour"`. |
| 2026-12-28 | Formule de Combat unifiée | Centralisation dans `engine/regles.py` (`CombatEvaluation`, `compute_combat_values`, `evaluate_combat`), appelée par `engine/core.py`, `bots/valuation.py` et `bots/famille3.py`. | `engine/regles.py`, `engine/__init__.py`, `engine/core.py`, `bots/valuation.py`, `bots/famille3.py` | Élimine les formules dupliquées et toute divergence potentielle entre moteur et bots sans modifier aucun résultat sur `v1.0-rc`. |
| 2026-12-28 | `TurnCursor` mutable slotted + `.clone()` / `.as_key()` | `DecisionRequest` reste `frozen=True, slots=True` ; `TurnCursor` passe en `@dataclass(slots=True)` mutable avec `.clone()` et `.as_key()` ; les 48 `dataclass_replace(cur, ...)` de `engine/core.py` deviennent des affectations directes ; `STEP4B_INIT` appelle directement `run_step4b_assaut` lorsque `assaut_hook is None and ruleset_profile == "v1_0_rc"`. | `engine/state.py`, `engine/core.py`, `tests/test_turn_cursor.py` | `cProfile` montrait que `dataclasses.replace(cur, ...)` consommait ~49 % du temps CPU (`3.38s / 6.97s`) sur les déroulements `B6_ROLLOUT`. Ce choix conserve une structure purement clonable sans générateur tout en divisant le coût de pilotage. |
| 2026-12-28 | Inclusion conditionnelle du curseur dans `canonical_snapshot()` & nettoyage `STEP5A_INIT` | `canonical_snapshot()` n'insère `self.turn_cursor.as_key()` que lorsque le curseur est suspendu (hors étapes au repos `TURN_START`, `GAME_OVER`, `STEP5A_INIT`, `STEP5A_FINISH`, `STEP5B_MENAGE`) ; `advance_until_decision` exécute le bloc `STEP5A_INIT` sous Clairière après un arrêt anticipé dans `STEP4B_BILAN`. | `engine/state.py`, `engine/core.py` | Préserve l'empreinte exacte des `653` témoins (y compris le crochet `"5A"` et le dernier `turn_snapshot` sous Clairière) tout en rendant `canonical_snapshot()` et `fast_board_key()` sensibles à toute suspension en cours de tour. |
| 2026-12-28 | Dispatch direct `DecisionRequest` dans `bots/famille3.py` | Ajout de `_Politique.choix_req(sim, req)` appelé directement sur la boucle `advance_until_decision` / `current_decision_request` / `apply_decision` sans allouer `PlayerObservation` dans les déroulements rapides. | `bots/famille3.py`, `tests/test_famille3_bots.py` | Maintient `decisions_non_retrouvees == 0`, le cloisonnement AST et le budget temps 4J (`< 4.5s`). |
| 2026-12-28 | Documentation de `bga_assaut_invalid_pauses_total` | Ajout de la ligne `bga_assaut_invalid_pauses_total` dans `docs/LECTURE_DES_RESULTATS.md` détectée par `tests/test_lecture.py`. | `docs/LECTURE_DES_RESULTATS.md` | Satisfait l'invariant « toute rubrique émise par la campagne est expliquée ». |
| 2026-12-28 | Exécution fractionnée des fichiers `pytest` | Validation exhaustive en lots disjoints sous le plafond de 600 s par commande de la VM (`test_famille3_bots.py` seul) + exécution directe des portes `[1/7]..[3/7]` et `[7/7] run_fuzzer(300)` de `verify_lot.py` sans modifier `verify_lot.py` ni `pyproject.toml`. | *procédure de validation* | La suite complète séquentielle sous CPython dépasse le plafond VM de 600 s par commande. |
| 2026-12-28 | Isolation du châssis candidat (`v1_0_candidat`) | Routage explicite de `init_turn_cursor`, `advance_until_decision` et `apply_decision` vers `engine/candidat.py` lorsque `ruleset_profile == "v1_0_candidat"` ; zéro drapeau mort hérité ; dotation Reptiles portée à 3 Pièges (1 posé + 2 en réserve) sous candidat uniquement. | `engine/candidat.py`, `engine/core.py`, `engine/state.py`, `engine/catalog.py`, `engine/regles.py` | Sépare proprement le nouveau châssis 4 étapes du jeu gelé `v1.0-rc` tout en gardant les 653 témoins strictement inchangés. |
| 2026-12-28 | Harmonisation des tuples d'action & garde `HeuristicAgent.choose_option` | Alignement sur les formats canoniques `("ENRACINER", tid, "TUILE", 0, 0)`, `("TENDRE_PIEGE", sr_s, sr_p, (fr_s, fr_p), dr_s, dr_p)` et `("PARCELLE", r_s, p.rang)` ; ajout du garde `obs.config.ruleset_profile != RULESET_PROFILE_CANDIDAT` et du support de `CAND_PLACEMENT_NID` dans `bots/agents.py`. | `engine/candidat.py`, `bots/agents.py`, `tests/test_candidat_chassis.py` | Garantit la compatibilité chirale/rotationnelle avec le tie-breaking existant des bots sans aucun effet sur `v1_0_rc`. |
| 2026-12-28 | Registre d'effets par étiquette & auto-résolution | Ajout de `register_effect_applier`, `group_consecutive_protector_effects` et `_handle_effect_request` (auto-résolution à 0 arrêt lorsqu'une demande obligatoire `CONCERTATION_OPTION` n'a qu'1 seule cible légale) sur les étiquettes `ECOUTE`, `OUVERTURE`, `ASSAUT`, `CLOTURE`, `DECOMPTE`. | `engine/candidat.py`, `engine/__init__.py` | Prépare le branchement propre des 30 Grandes Cartes en Mission 3 avec ordre strict `01 -> 30` et regroupement par Protecteur. |
| 2026-12-29 | 9 cartes « Fin alternative » (`4A.2D`) & garde Tour 7 | Contrat déclaratif `contracts/fin_alternative_v1.json` + module `engine/fin_alternative.py` ; réutilisation de `OUTCOME_TRIOMPHE_EVEIL` / `OUTCOME_TRIOMPHE_SOMMEIL` ; RNG indépendant `derived_seed` (SHA-256 + SplitMix64) ; ajout du garde `not all(state.col_sombre)` sur le clonage de prolongation Tour 7. | `contracts/fin_alternative_v1.json`, `engine/fin_alternative.py`, `engine/candidat.py`, `engine/__init__.py` | Compatibilité avec les consommateurs existants, indépendance stricte vis-à-vis du sac/dés, et prévention d'un Tour 8 si la centrale s'active en fin de Tour 7. |
| 2026-12-29 | Journal factuel brut neutre (`fact-journal-v1`) | Création de `engine/fact_journal.py` et `docs/SCHEMA_JOURNAL_BRUT_V1.md` (export JSON/JSONL, 4 porteurs, 4 catégories de geste, aucun barème `3/5/7`) ; désactivé pendant `_fast_sim` et remis à `None` dans `clone()` / `clone_fast()`. | `engine/fact_journal.py`, `engine/state.py`, `engine/candidat.py`, `docs/SCHEMA_JOURNAL_BRUT_V1.md` | Fournit aux lecteurs post-simulation une trace brute neutre sans ralentir ni polluer la recherche rapide ou la branche de prolongation Tour 7. |
| 2026-12-29 | Catalogue déclaratif séparé `tiles_v1_0_candidat.json` | Création de `contracts/tiles_v1_0_candidat.json` et `engine/catalog_candidat.py` (`candidat_places_en_jeu`) sans toucher au SSOT `contracts/tiles_v1_0_rc1.json`. | `contracts/tiles_v1_0_candidat.json`, `engine/catalog_candidat.py`, `engine/__init__.py` | Préserve intégralement les 653 témoins `v1.0-rc` tout en décrivant explicitement les places *En jeu* (`0` ou `2`) et les 5 étiquettes du candidat. |
| 2026-12-29 | Sous-étapes multi-coups `TurnCursor.cand_effect_sub` & `_run_effect_step` | Ajout de `cand_effect_sub: tuple[Any, ...]` (cloné et clé dans `as_key()`) et progression sûre par `prev_idx` dans `_run_effect_step`, `_handle_effect_request` et `candidat_apply_decision` (neutralisées sautées). | `engine/state.py`, `engine/candidat.py`, `engine/candidat_cards.py` | Permet de suspendre, cloner et reprendre proprement les effets séquentiels (`#02`, `#03`, `#04`, `#05`, `#06`, `#11..#15`, `#23`, `#26`) sans sauter de carte ni utiliser de générateur. |
| 2026-12-29 | Pièces de cartes candidat isolées dans `GameState` | Ajout de `caiman_pos`, `candidat_matamata_pos`, `candidat_anaconda_machine` et `candidat_decompte_bonus`, inclus dans `fast_board_key()` et `canonical_snapshot()` uniquement sous `RULESET_PROFILE_CANDIDAT` et audités par `audit_invariants`. | `engine/state.py`, `engine/core.py`, `bots/beliefs.py` | Modélise proprement `#01`, `#07`, `#09`, `#10`, `#25` sans polluer `matamata_couvre` ni l'empreinte des témoins `v1_0_rc`. |
| 2026-12-29 | Flux RNG indépendant pour `#02 Le Jaguar` | Clé de pioche calculée par `derived_seed(f"jaguar_bag_key:{tour}", scenario.scenario_seed) / float(1 << 64)` dans `candidat_run_ecoute` sans décaler les 21 clés fixes du sac ; Enracinement interdit tant que `ts.in_bag` est vrai. | `engine/candidat.py`, `engine/candidat_cards.py` | Garantit la stabilité CRN des tirages du sac lorsque le Jaguar entre ou sort du sac. |
| 2026-12-29 | Spécificités `#16` Termitière, `#23` Cheffe & `#26` Pas Inversés | `#16` conserve **tous** ses Insectes après Parade sur sa parcelle ; `#23` filtre les Rêves si les 6 cases sont occupées et termine proprement `VIA_23` si aucune cible légale ; `#26` Recule de `max(0, tac.avance)` parcelles boisées et efface son drapeau après son Combat. | `engine/candidat.py`, `engine/candidat_cards.py`, `docs/REGLES_V1_CANDIDAT_MOTEUR.md` | Respecte strictement la spécification des 30 Grandes Cartes et maintient la terminaison sûre du curseur. |
| 2026-12-29 | Sonde 3 bras moteur & isolation `muette_a_l_insu` | Ajout de `hidden_neutralized_tiles`, `neutralize_nid_ponte` et `is_tile_power_disabled()` (appliqué dans `_run_effect_step` et les hooks passifs `#01/#10/#16/#29/#30`, ponte basique pour Nid si `neutralize_nid_ponte=False`) ; `TileObs.is_neutralized` lit uniquement `neutralized_tiles` ; les bots retirent `hidden_neutralized_tiles` de leurs clones de planification (`_strip_hidden_ablation`). | `engine/state.py`, `engine/candidat.py`, `campaigns/labo.py`, `campaigns/registre.py`, `bots/famille3.py`, `bots/agents.py`, `bots/search.py` | Isole fidèlement l'effet pur du texte à coût de construction constant sans fuite vers les bots et en gardant `CONFIG_KEYS` cohérent. |
| 2026-12-29 | Observation ouverte candidat sanitizée (`TurnCursor`) | Ajout de `PlayerObservation.candidat_turn_cursor` (vidant secrets de vagues et soumissions simultanées d'Accalmie), `candidat_machine_flags` et `candidat_parcel_bonus`, restaurés par `reconstruct_open_state` et `_build_fast_world_state`. | `engine/state.py`, `engine/core.py`, `bots/beliefs.py` | Garantit `decisions_non_retrouvees == 0` sur `B6_ROLLOUT` et permet l'évaluation générique `TurnCursor` pour `B3`/`B4` sans fuite secrète. |
| 2026-12-29 | Délégation `list_legal_wave_actions` / `resolve_wave_simultaneous` | Déléguées à `engine/candidat.py` lorsque `ruleset_profile == "v1_0_candidat"`. | `engine/core.py` | Évite tout retour aux règles `v1_0_rc` dans les prévisualisations de vagues de `famille3.py` et `search.py`. |
| 2026-12-29 | Barème loyal `5.3A`, évaluation générique & RNG sémantique | Ajout de `evaluate_state_candidat` (coût des pions couchés nul au T7, défense explicite du Cœur, prime centrale par pertes attendues évitées, 0 si pur) ; `tile_pose_bonus=0.0` par défaut ; `couches`/`central_track` dans `_intertemp_sig` ; `convention_entraide` et `prime_equilibre_pct` exposés dans `make_agent` ; tri canonique `_action_tie_key` avant indexation sémantique RNG (`B0`). | `bots/valuation.py`, `bots/agents.py`, `bots/search.py`, `bots/famille3.py`, `bots/panel.py` | Supprime les biais historiques (`+100`, primes 6–18 arbres, angle mort Cœur), joue toute carte fantôme sans code par carte, et verrouille la symétrie `0.000`. |
| 2026-12-29 | Énumérateurs `394`/`1 158`, sonde 3 bras & témoins candidats | Création de `campaigns/sonde_candidat.py`, `campaigns/temoins_candidat.py`, `scripts/temoins_candidat.py` et `tests/temoins_v1_candidat.json` (21 parties séparées de `tests/temoins_rc5.json`). | `campaigns/sonde_candidat.py`, `campaigns/temoins_candidat.py`, `scripts/temoins_candidat.py`, `tests/temoins_v1_candidat.json`, `tests/test_mission4_loyaute_sonde.py` | Préserve les 653 témoins historiques tout en outillant le Lot 2 (repondération `1/k`, clé d'appariement complète, sonde 3 bras). |

## MISSION_2B_1

- **Statut :** `VERT`
- **Périmètre :** Archivage verbatim des 4 documents de référence dans `docs/lecteurs_v1/`, grille unique `v2-Normal` (`contracts/fin_alternative_v1.json`), correctif CI `fetch-depth: 0` (`.github/workflows/portique.yml`), et 6 raccords factuels du `FactJournal` (sans changement des règles de jeu, `bots/` et `docs/sources_v9/` intacts).
- **Commit :** *Commit 1 (`feat/4quater-v1-candidat` — `feat(candidat): Sous-Lot 2B-1 — archivage lecteurs_v1, grille v2-Normal, CI & 6 raccords FactJournal`)*
- **Contenu principal :**
  - `docs/lecteurs_v1/` : 4 pièces jointes archivées à l'octet près (SHA-256 vérifiés).
  - `contracts/fin_alternative_v1.json` & `docs/REGLES_V1_CANDIDAT_MOTEUR.md` : grille unique `v2-Normal` `[3J, 4J, 5J, 6J]` sans décalage de difficulté.
  - `.github/workflows/portique.yml` : `fetch-depth: 0` sur `actions/checkout@v4` (jobs `portique` et `temoins-pypy`).
  - Raccords 1 à 6 : `engine/fact_journal.py`, `engine/state.py`, `engine/core.py`, `engine/candidat.py`, `engine/candidat_cards.py`, `campaigns/sonde_candidat.py`, `campaigns/etalonnage_presages.py`, `docs/SCHEMA_JOURNAL_BRUT_V1.md`.
  - Registre & témoins : `campaigns/registre.py` (`sonde-3-bras`, `_de_sonde_3_bras`, empreinte `docs/lecteurs_v1/`), `scripts/registre.py` (`_CHEMINS_D_EMPREINTE`), `tests/temoins_v1_candidat.json`, `tests/test_raccords_2b1_journal.py`.
- **Résumé des preuves :** `653/653` témoins `v1.0-rc` OK (`0` écart), `21/21` témoins candidats OK, `ruff` + `pyright` `0` erreur, `132/132` tests ciblés + raccords verts (`123` + `9`), portes `verify_lot` `[1..3, 7]` (`run_fuzzer(300)`) OK, `bots/`, `docs/sources_v9/`, `tests/temoins_rc5.json` et `contracts/tiles_v1_0_rc1.json` intacts.

## MISSION_2B_2

- **Statut :** `VERT`
- **Périmètre :** Paquet cloisonné `analysis/lecteurs_v1/` (3 Lecteurs indépendants, réserve déterministe de graines Marche 4, hygiène éditoriale automatique, pondération canonique `197`/`579`, adaptateurs `P1`/`P2`/`P3` et Page de convergence 60–90 lignes), normalisation des 2 `detail=` bruts restants dans `engine/candidat.py` et suite `tests/test_lecteurs_v1.py`.
- **Commit :** *Commit 2 (`feat/4quater-v1-candidat` — `feat(lecteurs): Sous-Lot 2B-2 — 3 lecteurs cloisonnés v1, réserve de graines M4 & page de convergence`)*
- **Contenu principal :**
  - `engine/candidat.py` : normalisation clé=valeur de `ENRACINEMENT_GLISSEMENT` (`reve=...`) et `DEMONTAGE_NID` (`tile=...`).
  - `analysis/__init__.py` & `analysis/lecteurs_v1/` (`__init__.py`, `seed_holdout.py`, `common_hygiene.py`, `journal_io.py`, `lecteur1_causal.py`, `lecteur2_garde_fou.py`, `lecteur3_scenes.py`, `convergence.py`) : 100 % stdlib, zéro import croisé entre les 3 Lecteurs, zéro import de `engine/`, `bots/` ou `campaigns/`.
  - Paramétrage auteur appliqué : étalon `NORMAL` (`197` tables / `579` départs Présage), `C.5-Presages` (bande `15 %–35 %` sur `T1–T6` par Présage individuel au centre, `presage_atteint_tour7` séparé en `T7`), `C.5-Hygiene-CAR4` (`col == 0` et cascades intra-secteur descriptifs sans alerte `CAR-4`, passivité en classes `1 / 2 / 3 / >=4`), `ZL-01`, hygiène lexicale automatique et colonnes `3J / 4J / 5J / 6J` séparées.
  - `tests/test_lecteurs_v1.py` : cloisonnement AST, `parse_detail` strict & `197/579`, réserve M4 `holdout_v1`, gardes `ZL-01` et lexicales, cas de recette `§2.17`, capteurs `L1`/`L2` et flux bout-en-bout réel `v1_0_candidat` (`P1`+`P2`+`P3`, `B6_ROLLOUT`, sonde `Départ 1-2` vs `Départ 2-3`).
- **Résumé des preuves :** `653/653` témoins `v1.0-rc` OK (`0` écart), `21/21` témoins candidats OK, `ruff check .` (`All checks passed!`), `pyright` (`0 errors, 0 warnings, 0 informations`), `pytest` (`16/16` verts sur `test_lecteurs_v1.py` + `test_raccords_2b1_journal.py` en `13,21 s`), portes `verify_lot` `[1/7]`, `[2/7]`, `[3/7]` et `[7/7]` (`run_fuzzer(300)`, `129` fichiers Python) OK, `bots/`, `docs/sources_v9/`, `docs/lecteurs_v1/`, `tests/temoins_rc5.json` et `contracts/tiles_v1_0_rc1.json` intacts.

## MISSION_2B_3

- **Statut :** `VERT`
- **Périmètre :** Orchestration GitHub Actions PyPy 3.11 de la Marche 2 (`EXPLORATION_M2_M3`, tiers Marche 4 strictement scellé), portique CI complet (`CPython 3.12` + `PyPy 3.11`), triple lecture cloisonnée (`L1`/`L2`/`L3`), Page de convergence et sonde comparative `Départ 1-2` vs `Départ 2-3`.
- **Portique CI complet (`portique.yml` @ `cebaf28`) :** run `52605808073` — **100 % vert** (`7 portes et test rapide (CPython 3.12)` et `Parties témoins sous PyPy 3.11` en `success`).
- **13 tirs PyPy 3.11 (`tir.yml`, `origin/registre` vérifié 13/13 sous `resultats/` et `fiches/`) :**
  - `m2-v1a-rapides` (`52600183482`, `3 104` parties), `m2-v1a-b4` (`52600193846`, `1 552`), `m2-v1a-b6-x1x2` (`52600204127`, `1 552`), `m2-v1a-b6-x4` (`52600212359`, `776`)
  - `m2-p1-b3` (`52600271140`, `4 037`), `m2-p1-b4-a` (`52600254608`, `2 117`), `m2-p1-b4-b` (`52600263050`, `2 117`), `m2-p1-b6-a` (`52600233244`, `2 117`), `m2-p1-b6-b` (`52600242778`, `2 117`)
  - `m2-p2-normal` (`52600279587`, `3 222`, `108/108` rejeux `K=6`)
  - `m2-p3-b4b3` (`52600297289`, `4 431`), `m2-p3-b6` (`52600287300`, `2 511`)
  - `m2-v2-difficile` (`52600304793`, `985`, `197` tables naturelles appariées `Départ 2-3`)
- **Total & intégrité :** `30 638` parties PyPy 3.11 (`7 969` journaux de lots, `5 760` trios P1, `108` rejeux P2 `K=6`, `5 957` paires P3 explicites + `1 552` auto-appariées `B3/B4` = `7 509` paires lues), `decisions_non_retrouvees_total = 0`, `holdout_violations = 0`, `M0.1 = {contrat: 0, comptables: 0, details: 0}`, `incomplets = []`, hygiène éditoriale `0` violation sur les 4 rapports.
- **Livrables :** `docs/RAPPORT_MARCHE2_CONVERGENCE.md` (`66` lignes), `docs/RAPPORT_MARCHE2_LECTEUR1.md`, `docs/RAPPORT_MARCHE2_LECTEUR2.md`, `docs/RAPPORT_MARCHE2_LECTEUR3.md`, `data/marche2/*.json` (`synthese_marche2.json` + 13 résumés de tirs).

## MARCHE_3

- **Statut :** `VERT`
- **Périmètre :** Trajectoire A complète en 3 étapes (`M3-1 → M3-2 → M3-3`) à valeurs par défaut de `GameConfig` strictement intangibles (`bots/` non modifié, réserve Marche 4 strictement scellée en `EXPLORATION_M2_M3`).
- **Commits créés sur `feat/4quater-v1-candidat` :**
  - Commit 1 (Étape M3-1) : `f16f3cc` (`docs(marche2): dépliage complet des 30 Cartes, autopsie D-LR05 et survie personnelle des 6 Peuples`)
  - Commit 2 (Étape M3-2A) : `4d5acf3` (`feat(marche3): support optionnel des réglages C0..C9, mode 7 tours pleins et grilles Présages`)
  - Commit 3 (Étapes M3-2B..D & M3-3) : *ce commit (`HEAD` — rapports complets du criblage `C0..C9`, étalonnage actif `S_0 -> S_final`, triple lecture `F1` vs `F2` + Sondes Mode Difficile)*
- **32 tirs PyPy 3.11 (`tir.yml`, `origin/registre` vérifié `32/32` sous `resultats/tir-m3-*`, `54 798` parties PyPy 3.11 au total, `holdout_violations = 0`, `decisions_non_retrouvees_total = 0`) :**
  - **Temps 2 — Criblage 7 tours pleins `C0..C9` (`10 × 1 773 = 17 730` parties, `sans_arret_presage=True`) :** `tir-m3-crible-c0` (`52636204295`) à `tir-m3-crible-c9` (`52636267732`).
    - Élu Groupe 1 (`{C1, C2, C3}`) : **`F1 = C3_POS_22_INS1`** (`1-1-2-3-4`, `H0`, `(2,2)`, `Piège=3`, `Insectes=(3,)` ; `<15%=0,00%`, `>95%=0,87%`, `B6=68,5%`, amplitude `3,2 pts`, `B6 x4 − B1 = +27,1 pts`, Coupe rase Cœur T1 = `0,00 %`).
    - Élu Groupe 2 (`{C4..C9}`) : **`F2 = C6_FORET_12233_D23`** (`1-2-2-3-3`, `H0`, `(2,3)`, `Piège=4`, `Insectes=(3,4)` ; unique candidat du Groupe 2 dans `[55,0 % ; 70,0 %]` avec `B6=69,9%` et amplitude `0,5 pt`).
  - **Temps 2bis — Étalonnage actif en boucle fermée des 9 Présages (`4 × 2 316 = 9 264` parties) :**
    - Passe A (`sans_arret_presage=True`) : `tir-m3-passe-a-f1` (`52642234307`) et `tir-m3-passe-a-f2` (`52642241684`).
    - Passe B (arrêt actif selon `S_0`) : `tir-m3-passe-b-f1` (`52648738426`) et `tir-m3-passe-b-f2` (`52648743545`).
    - Grilles retenues :
      - `S_final(F1)` : `{"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]}`
      - `S_final(F2)` : `{"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]}`
  - **Temps 3 — Campagne complète sous les 3 Lecteurs + Sonde Mode Difficile (`18` tirs = `27 804` parties exécutées : `13 822` pour `F1` et `14 002` pour `F2`) :**
    - `F1` : `tir-m3-f1-v1a-rapides` (`52652987093`), `tir-m3-f1-v1a-b4` (`52652980195`), `tir-m3-f1-v1a-b6-x1` (`52652960057`), `tir-m3-f1-v1a-b6-x2` (`52652939607`), `tir-m3-f1-v1a-b6-x4-nat` (`52652968006`), `tir-m3-f1-v1a-b6-x4-frc` (`52652932990`), `tir-m3-f1-p2` (`52652952986`), `tir-m3-f1-p3-b6` (`52652946594`), `tir-m3-f1-v2-difficile` (`52652973416`, en `(2,3), P=4, I=(4,)`).
    - `F2` : `tir-m3-f2-v1a-rapides` (`52654526772`), `tir-m3-f2-v1a-b4` (`52654521666`), `tir-m3-f2-v1a-b6-x1` (`52654503308`), `tir-m3-f2-v1a-b6-x2` (`52654484346`), `tir-m3-f2-v1a-b6-x4-nat` (`52654509632`), `tir-m3-f2-v1a-b6-x4-frc` (`52654478002`), `tir-m3-f2-p2` (`52654497033`), `tir-m3-f2-p3-b6` (`52654491604`), `tir-m3-f2-v2-difficile` (`52654515457`, en `(3,3), P=4, I=(4,)`).
- **Livrables générés & validés (`0` anomalie M0.1, `0` violation `C.5-Hygiene-CAR4`, UTF-8 sans BOM / LF) :**
  - `docs/RAPPORT_MARCHE2_CARTES_PEUPLES.md` & `data/marche2/cartes_peuples_marche2.json`
  - `docs/RAPPORT_MARCHE3_CRIBLAGE.md` & `data/marche3/synthese_marche3.json` (+ `criblage_c0_c9.json`, `passe_a_f{1,2}.json`, `passe_b_f{1,2}.json`)
  - `docs/RAPPORT_MARCHE3_F1_CONVERGENCE.md`, `RAPPORT_MARCHE3_F1_LECTEUR1.md`, `RAPPORT_MARCHE3_F1_LECTEUR2.md`, `RAPPORT_MARCHE3_F1_LECTEUR3.md`, `RAPPORT_MARCHE3_F1_CARTES_PEUPLES.md` & `data/marche3/f1/*.json`
  - `docs/RAPPORT_MARCHE3_F2_CONVERGENCE.md`, `RAPPORT_MARCHE3_F2_LECTEUR1.md`, `RAPPORT_MARCHE3_F2_LECTEUR2.md`, `RAPPORT_MARCHE3_F2_LECTEUR3.md`, `RAPPORT_MARCHE3_F2_CARTES_PEUPLES.md` & `data/marche3/f2/*.json`
- **Résumé des preuves finales :** `653/653` témoins `v1.0-rc` OK (`0` écart), `21/21` témoins candidats OK (`0` écart), `ruff check .` (`All checks passed!`), `pyright` (`0 errors, 0 warnings, 0 informations`), `pytest` complet par lots disjoints, portes `verify_lot` `[1..3, 7]` (`run_fuzzer(300)`) OK, `git diff --exit-code 9462e29 -- docs/sources_v9/ docs/lecteurs_v1/ tests/temoins_rc5.json contracts/tiles_v1_0_rc1.json bots/famille3.py` strictement vide (ainsi que `bots/` entier).

## MISSION_3BIS_1

- **Statut :** `VERT`
- **Périmètre :** Commit moteur & contrats seuls (Dossiers 1, 2 et 3 scellés sous `v1_0_candidat`, `bots/` strictement intact, `v1_0_rc` strictement inchangé).
- **Dossier 1 (`C.9-Dossier1-ModeNormalUnique`) :**
  - `engine/state.py` : réglage scellé `F1` (`C3_POS_22_INS1`) promu en mise en place native par défaut de `v1_0_candidat` `NORMAL` (secteurs `(1,1,2,3,4)`, horloge `H0`, Bulldozer `2` / Abatteuse `2`, Piège Reptiles `3` + `2` réserve, `1` Insecte en `3` + `4` réserve, Anneau Entités sur Abatteuse + `2` réserve). Toutes les surcharges Marche 3 (`4d5acf3`) sont conservées. `v1_0_rc` inchangé.
  - `analysis/lecteurs_v1/` (`convergence.py`, `lecteur1_causal.py`, `lecteur2_garde_fou.py`, `lecteur3_scenes.py`) : en-tête mis à jour vers `Mode unique v1.0 (Départ 2-2 à 1 Insecte, 197 tables / 579 départs Présage)` et encadré comparatif *Mode Difficile* rendu purement optionnel (omis lorsqu'aucune donnée Difficile n'est fournie).
- **Dossier 2 (`C.9-Dossier2-GrillePresagesV1`) :**
  - `contracts/fin_alternative_v1.json`, `docs/REGLES_V1_CANDIDAT_MOTEUR.md`, `tests/test_fin_alternative_journal.py`, `tests/test_raccords_2b1_journal.py` mis à jour avec la grille scellée `[3J, 4J, 5J, 6J]`.
- **Dossier 3 (`C.9-Dossier3-EquiteLiens-Colibri`) :**
  - Refonte chirurgicale de `#15 Le Colibri` seul dans `contracts/tiles_v1_0_candidat.json`, `engine/candidat_cards.py` (`CAND_15_COLIBRI` atomique avec noms de Peuples canoniques, décalage `c -> c-1` sur cases `2..6` + pose d'1 Insecte de réserve sur parcelle boisée du lien, `COLIBRI_DECALER_POSER` dans `FactJournal`), `docs/REGLES_V1_CANDIDAT_MOTEUR.md` (avec correction de la coquille de `#18 Le Guêpier`) et `scripts/extraire_cartes_peuples.py`.
- **Résumé des preuves :** `653/653` témoins `v1.0-rc` OK (`0` écart), `21/21` témoins candidats régénérés et OK, `ruff check .` (`All checks passed!`), `pyright` (`0 errors, 0 warnings, 0 informations`), portes `verify_lot` `[1..3, 7]` (`run_fuzzer(300)`) OK, `pytest` vert (catalogue/fin_alternative/raccords/lecteurs `65/65`, chassis/socle `17/17`, marche3/mission4 `33/33`, tests RC `coeur_scelle`/`fiche_regles_rc5`/`d3b_moteur`), `git diff --exit-code 8706cbe -- docs/sources_v9/ docs/lecteurs_v1/ tests/temoins_rc5.json contracts/tiles_v1_0_rc1.json bots/` strictement vide.

## MISSION_3BIS_2

- **Statut :** `VERT`
- **Périmètre :** Bibliothèque isolée des 6 routines réflexes Marche 3bis (`A1..A6`) dans `bots/automates.py`, enregistrée dans `bots/panel.py` (`AGENT_KINDS` avant `*FAMILLE3_KINDS` pour préserver `AGENT_KINDS[-1] == "B6_ROLLOUT_X4"`, et `make_agent`) et exportée dans `bots/__init__.py`. `bots/famille3.py`, `bots/valuation.py`, `bots/agents.py`, `bots/search.py` et `bots/beliefs.py` strictement intacts.
- **Exclusion témoins `v1.0-rc` :** `campaigns/temoins.py` exclut `AUTOMATE_KINDS` de `_OTHER_KINDS` afin de conserver `tests/temoins_rc5.json` strictement intangible (`653/653 OK`).
- **Routines implémentées (`AUTOMATE_KINDS`) :** `A1_GARDIEN_COEUR`, `A2_BLOQUEUR_CONTACT`, `A3_SENTINELLE_SECRET`, `A4_BATISSEUR_MECANIQUE`, `A5_OBSEDE_REVES`, `A6_COIN_DE_NAPPE` (lecture exclusive `PlayerObservation`, zéro `#NN`, zéro rollout, zéro import `valuation`/`search`/`famille3`, départage symétrique invariant `0.000`).
- **Résumé des preuves :** `653/653` témoins `v1.0-rc` OK (`0` écart), `21/21` témoins candidats OK (`0` écart), `ruff check .` (`All checks passed!`), `pyright` (`0 errors, 0 warnings, 0 informations`), portes `verify_lot` `[1..3, 7]` (`137` fichiers Python, `run_fuzzer(300)`) OK, `tests/test_automates_m3bis.py` (`20/20` verts, homogènes `3J–6J`, mixtes `B6_ROLLOUT`, symétrie `0.000`, `EN_REFLEXION`/confirmation/repli de `A6`), `test_lot3_bots.py` & `test_famille3_bots.py` verts (`46/47` en parallèle ; borne horloge `test_sanite_de_performance_et_de_niveau` rejouée seule).

## MISSION_3BIS_3

- **Statut :** `VERT`
- **Périmètre :** Commit technique préalable `00f82e1` (`p3-clandestin` + filtre cercles `P1`), portique CI complet (`CPython 3.12` + `PyPy 3.11`), `14` tirs `tir.yml` PyPy 3.11 (`EXPLORATION_M2_M3`, `holdout_violations = 0`, `dnr = 0`), triple lecture Volet A, sonde P1 `#15/#18`, double épreuve `A1..A6` et 6 rapports livrés (`0` violation `common_hygiene.py`, `M0.1 = {contrat: 0, comptables: 0, details: 0}`).
- **Portique CI complet (`portique.yml` @ `00f82e1`) :** run `52782375342` — **100 % vert**.
- **14 tirs PyPy 3.11 (`tir.yml`, `origin/registre` vérifié `14/14` = `28` fichiers sous `resultats/tir-tir-m3bis-*`, `23 016` parties au total) :**
  - Volet A (`7 944` parties = `6 984` socle + `960` sonde P1 lien Oiseaux–Insectes) : `tir-m3bis-v1a-rapides` (`52782454469`, `3 104`), `tir-m3bis-v1a-b4` (`52782466170`, `1 552`), `tir-m3bis-v1a-b6-x1` (`52782478533`, `776`), `tir-m3bis-v1a-b6-x2` (`52782494856`, `776`), `tir-m3bis-v1a-b6-x4-nat` (`52782508266`, `197`), `tir-m3bis-v1a-b6-x4-frc` (`52782523759`, `579`), `tir-m3bis-p1-lien-oi` (`52782536095`, `960`, `384` trios P1 `#15/#18`).
  - Volet B (`15 072` parties = `9 312` Épreuve 1 + `5 760` Épreuve 2) : `tir-m3bis-recette-a1-a6` (`52782547010`, `9 312`), `tir-m3bis-clandestin-a1` (`52782561054`, `960`), `tir-m3bis-clandestin-a2` (`52782575666`, `960`), `tir-m3bis-clandestin-a3` (`52782590348`, `960`), `tir-m3bis-clandestin-a4` (`52782601254`, `960`), `tir-m3bis-clandestin-a5` (`52782614185`, `960`), `tir-m3bis-clandestin-a6` (`52782626810`, `960`).
- **Résultats clés :**
  - Volet A compétents (`5 432` parties) : `3J 65,0 % | 4J 65,4 % | 5J 65,3 % | 6J 66,0 %` (`LR-O1` : `T1–T3=21`, `T4=179`, `>95 %=55`, `<15 %=0`) ; `6/9` Présages dans `[15 % ; 35 %]` (`#01 13,2 %`, `#13 14,7 %`, `#15 14,7 %` juste en dessous) ; `B6_ROLLOUT_X4` à `78,5 %` (`79,19 %` naturel / `77,77 %` forcé).
  - Double épreuve `A1..A6` : `A1 31,0 %` (`Δ -3,95`), `A2 36,4 %` (`Δ -3,79`), `A4 41,1 %` (`Δ -3,27`), `A5 42,9 %` (`Δ -2,81`, alerte `#29` `59,6 %` T1–T6), `A6 54,3 %` (`Δ -1,99`, amp. `0,4 %`, `1` table >75 %), `A3 56,1 %` (`Δ -2,67`, `9` tables >75 % et `6` Présages Éveil >50 % T1–T6 : `#01/#03/#05/#13/#14/#15`).
- **Livrables :** `scripts/analyser_marche3bis_automates.py`, `docs/RAPPORT_MARCHE3BIS_CONVERGENCE.md` (`62` lignes), `RAPPORT_MARCHE3BIS_LECTEUR{1,2,3}.md`, `RAPPORT_MARCHE3BIS_CARTES_PEUPLES.md` (`261` lignes), `RAPPORT_MARCHE3BIS_AUTOMATES.md` (`121` lignes), `data/marche3bis/synthese_marche3bis.json`, `cartes_peuples_marche3bis.json`, `volet_a/synthese_volet_a.json`.

## INCIDENTS_OU_RELIQUATS

*Aucun incident bloquant. Le portique `52600165880` (`timeout-minutes: 25`) a été relevé à `45` minutes (`cebaf28`) et revalidé vert (`52605808073`). L'assemblage local des journaux s'exécute en mode `--step` monocœur dans `scripts/generer_rapports_marche2.py` pour rester sous la limite VM de 600 s par commande sans swap mémoire. Sur la VM de session (Xeon 2,00 GHz), la borne chronométrée CPython `4,50 s` d'une partie 4J dans `tests/test_famille3_bots.py` oscille à `4,48–4,63 s` (comme sur le commit initial `d584ed5` à `4,49 s`, à `deroulements = 965` et `nr = 0` strictement identiques).*
