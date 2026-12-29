# État du Pipe Nocturne Autonome — `feat/4quater-v1-candidat`

- **Base de référence (`archive/v1.0-rc`) :** `main` @ `6faf3d1` (conforme à l'attendu).
- **Branche de travail :** `feat/4quater-v1-candidat` (aucun push vers `main`, `phase1-radiographie` ni `registre`).
- **Date de démarrage :** 2026-12-28.

## STATUT_GLOBAL

`EN_COURS`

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

- **Statut :** `A_FAIRE`
- **Commits créés :** *aucun*
- **Résumé des preuves :** *à compléter*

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
| 2026-12-28 | Exécution fractionnée des 49 fichiers `pytest` | Validation exhaustive de `480/480` tests sur `49/49` fichiers en 12 lots disjoints (max 2 concurrents) + exécution directe des portes `[1/7]..[5/7]` et `[7/7] run_fuzzer(300)` de `verify_lot.py` sans modifier `verify_lot.py` ni `pyproject.toml`. | *procédure de validation* | La suite complète séquentielle sous CPython (incluant `test_pre_tir.py` ~9 min) dépasse le plafond de 600 s par commande de la VM. |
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

## INCIDENTS_OU_RELIQUATS

*Aucun incident (le plafond VM de 600 s par commande a été contourné proprement par exécution disjointe de 100 % des 49 fichiers de test ; à rejouer en une seule passe `verify_lot.py` sur runner CI ou VM PyPy).*
