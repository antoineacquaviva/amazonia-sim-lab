# Contrat API Publique du Noyau Scellé (`core_state_api.md`)

Ce document est généré automatiquement par `scripts_cloud/export_api_doc.py` via inspection AST.
Les modules d'effets stateless dans `engine/effects/*.py` doivent utiliser **exclusivement**
les constantes, structures, accesseurs et primitives listés ci-dessous (zéro accès à `_buf`,
zéro `import random`, zéro état global mutable).

---

## État de jeu (`engine.state`)

*Source : `engine/state.py`*

> État de jeu déterministe scellé sur bytearray(384) et vue isolée PlayerObservation (Cœur V9.0 actif / V8.1 & V8.0 préservés).

### Constantes publiques

- `STATE_BUF_SIZE: int = 384`
- `BUF_CAPACITY: int = STATE_BUF_SIZE`
- `MIN_FREE_RESERVE_BYTES: int = 32`
- `MAX_N: int = 6`
- `MAX_P: int = 5`
- `NUM_PARCELS: int = MAX_N * MAX_P`
- `NUM_SYNERGY_SLOTS: int = 2 * MAX_N`
- `NUM_MACHINES: int = 2 * MAX_N`
- `NUM_NIDS: int = 5`
- `TRACK_LEN: int = 6`
- `BAG_CAPACITY: int = 24`
- `DISCARD_CAPACITY: int = 24`
- `PROFIL_PISTE_P5_12233: str = 'P5_12233'`
- `PROFIL_PISTE_SPECS: dict[str, tuple[int, ...]] = {PROFIL_PISTE_P5_12233: (1, 2, 2, 3, 3)}`
- `CANONICAL_PROFIL_PISTE: str = PROFIL_PISTE_P5_12233`
- `CANONICAL_P_MAX: int = 5`
- `CANONICAL_DOTATION: tuple[int, ...] = PROFIL_PISTE_SPECS[CANONICAL_PROFIL_PISTE]`
- `CANONICAL_ARBRES_PAR_RAYON: int = sum(CANONICAL_DOTATION)`
- `BULLDOZER_INIT_PARCEL: int = 2`
- `ABATTEUSE_INIT_PARCEL: int = 3`
- `DEFAULT_ALTERATIONS_CAP: int = 3`
- `DEFAULT_ESSAIM_CAP: int = 5`
- `CAMPEMENT_CAP: int = 2`
- `DEPOT_CAP: int = CAMPEMENT_CAP`
- `PEUPLES_ORDER: tuple[str, ...] = ('M', 'R', 'H', 'E', 'I', 'O')`
- `PEUPLE_DRAW_PRIORITY: dict[str, int] = {'M': 0, 'R': 1, 'H': 2, 'E': 3, 'I': 4, 'O': 5}`
- `PEUPLE_TO_ID: dict[str, int] = {'M': 0, 'R': 1, 'O': 2, 'H': 3, 'E': 4, 'I': 5}`
- `BONUS_DICE_ENTITY_ID: int = 6`
- `ANIMAUX_SAUVAGES: frozenset[str] = frozenset(('M', 'R', 'O'))`
- `PEUPLES_ONIRIQUES: frozenset[str] = frozenset(('H', 'E'))`
- `FAMILLE_GARDIEN: str = 'GARDIEN'`
- `FAMILLE_REVE: str = 'REVE'`
- `FAMILLE_CROISSANCE: str = 'CROISSANCE'`
- `TRIG_SABOTAGE: int = 1`
- `TRIG_REVE: int = 2`
- `TRIG_INSECTE: int = 3`
- `TRIG_PIEGEAGE: int = 4`
- `TRIG_PARADE: int = 5`
- `TRIG_ALERTE: int = 6`
- `GUARDIAN_ICONS_ORDER: tuple[str, ...] = ('SABOTAGE', 'REVE', 'INSECTE', 'PIEGEAGE', 'PARADE', 'ALERTE')`
- `GARDIEN_ALLOWED_ICONS: dict[str, tuple[int, ...]] = ...`
- `V9_TRIG_PARADE: int = 1`
- `V9_TRIG_FURTIVITE: int = 2`
- `V9_TRIG_ENTRAIDE: int = 3`
- `V9_TRIG_TO_CASES: dict[int, tuple[int, int]] = ...`
- `V9_CASE_TO_TRIG: dict[int, int] = ...`
- `MATRICE_PAIRES: dict[str, tuple[str, str]] = ...`
- `SYNERGY_META: dict[str, tuple[str, str, int]] = ...`
- `TILE_REPOUSSE_SPEC: dict[str, tuple[str, str, str]] = ...`
- `FUMEE_CIGARE_V8_FIXE: str = 'FUMEE_CIGARE_V8_FIXE'`
- `TACTIQUES_SPEC: dict[int, TactiqueSpec] = ...`
- `FUMEE_CIGARE_V9_EVOLUTIVE: str = 'FUMEE_CIGARE_V9_EVOLUTIVE'`
- `V9_TACTIC_ENFONCEMENT: str = 'ENFONCEMENT'`
- `V9_TACTIC_INCURSION: str = 'INCURSION'`
- `V9_TACTIC_PILONNAGE: str = 'PILONNAGE'`
- `V9_TACTIC_REVERS: str = 'REVERS'`
- `V9_COL_EVOLUTION: dict[int, tuple[str, str]] = ...`
- `V9_COL_EVOLUTION_3_TACTIQUES: dict[int, tuple[str, str]] = ...`
- `V9_GARDIEN_TRIGGER: dict[str, int] = ...`
- `TILE_R_BASE: int = 100`
- `MACHINE_ABATTEUSE: int = 0`
- `MACHINE_BULLDOZER: int = 1`
- `MACHINE_STATUS_NORMAL: int = 0`
- `MACHINE_STATUS_RATISSAGE: int = 1`
- `MACHINE_STATUS_RETIRED: int = 2`
- `MARKER_NONE: int = 0`
- `MARKER_MACHINE_TOKEN: int = 1`
- `MARKER_PATRON_TOKEN: int = 2`
- `MARKER_PATRON_DIE: int = 3`
- `PIEGE_AUCUN: int = 0`
- `PIEGE_ACTIF: int = 1`
- `FACE_VIDE: int = 0`
- `FACE_REFLEXION: int = 1`
- `FACE_DEFINITIF: int = 2`
- `CHAMAN_NONE: int = 0`
- `CHAMAN_TAMBOUR: int = 1`
- `CHAMAN_CHANT: int = 2`
- `DUEL_NONE: int = 0`
- `DUEL_ACTIF: int = 1`
- `DUEL_DEFI: int = DUEL_ACTIF`
- `DUEL_TERRITOIRE_TENU: int = DUEL_ACTIF`
- `VIGIE_KIND_RAY: int = 0`
- `LISIERE_ABSENT: int = 0`
- `LISIERE_UNCONSTRUCTED: int = 1`
- `LISIERE_CONSTRUCTED: int = 2`
- `LISIERE_ROOTED: int = 3`
- `CARD_NONE: int = 0`
- `CARD_SABOTAGE: int = 13`
- `CARD_ECAILLE: int = 14`
- `CARD_PATRON: int = 15`
- `CARD_SABOTEUR_BASE: int = 20`
- `DEF_LOC_SABOTEUR_SAC: int = 50`
- `DEF_LOC_SABOTEUR_PARAVENT: int = 51`
- `PATRON_CASE_NONE: int = 0`
- `PATRON_CASE_TARGETED: int = 1`
- `PATRON_CASE_GENERAL: int = 2`
- `EARLY_CLOSURE_NONE: int = 0`
- `EARLY_CLOSURE_SOMMEIL: int = 1`
- `EARLY_CLOSURE_EVEIL: int = 2`
- `EARLY_CLOSURE_SOMMEIL_AND_EVEIL: int = 3`
- `RULES_PRESET_V9_0: str = 'V9_0'`
- `RULES_PRESET_V8_1: str = 'V8_1'`
- `RULES_PRESET_V8_0: str = 'V8_0'`
- `RULES_PRESETS: tuple[str, ...] = (RULES_PRESET_V9_0, RULES_PRESET_V8_1, RULES_PRESET_V8_0, 'NONE')`
- `STEP_0_SETUP: int = 10`
- `STEP_1_2_DEAL: int = 12`
- `STEP_1_3_DICE: int = 13`
- `STEP_1_4_VIGIE: int = 14`
- `STEP_2_1_DEF1: int = 21`
- `STEP_2_2_DEF2: int = 22`
- `STEP_3_1_CONSTRUCT: int = 31`
- `STEP_4_1_ENGAGEMENT: int = 41`
- `STEP_4_2_SABOTAGES: int = 42`
- `STEP_4_3_ESSAIM: int = 43`
- `STEP_4_4_REVES: int = 44`
- `STEP_5_1_ATTACKS: int = 51`
- `STEP_6_1_ACCALMIE: int = 61`
- `STEP_6_2_BILAN: int = 62`
- `STEP_6_3_MENAGE: int = 63`
- `STEP_GAME_OVER: int = 99`
- `STEP_3_2_REVEAL: int = STEP_4_1_ENGAGEMENT`
- `STEP_4_2_NIDS: int = STEP_4_3_ESSAIM`
- `STEP_5_1_TACTIQUES: int = STEP_5_1_ATTACKS`
- `STEP_5_3_END_CHECK: int = STEP_6_2_BILAN`
- `STEP_6_1_ENRACINEMENT: int = STEP_6_1_ACCALMIE`
- `STEP_6_2_EVOLUTION: int = STEP_6_2_BILAN`
- `STEP_6_3_END_TURN: int = STEP_6_3_MENAGE`

### Fonctions publiques

- `col_has_seuil_plus_one(col_1_6: int) -> bool` — Vrai en colonnes 3, 4 et 6 (Revers, Pilonnages : +1 au Seuil, § 4.3).
- `col_advances_towards_heart(col_1_6: int) -> bool` — Vrai en colonnes 1, 2 et 5 (Enfoncement, Incursions : avancée +1 hors Dernier Rempart initial, § 4.2).
- `v9_gardien_trigger_of_tile(tile_id: str) -> int`
- `v9_col_tactic_at(col_1_6: int, is_flipped: bool, *, three_tactics: bool=False) -> str`
- `v9_tactic_has_seuil_plus_one(tactic: str) -> bool`
- `v9_tactic_advances_towards_heart(tactic: str) -> bool`
- `v9_col_has_seuil_plus_one(col_1_6: int, is_flipped: bool=False, *, three_tactics: bool=False) -> bool`
- `v9_col_advances_towards_heart(col_1_6: int, is_flipped: bool=False, *, three_tactics: bool=False) -> bool`
- `act_of_tour(tour: int) -> int` — Retourne l'Acte V8 (1 = Confrontation T1 ; 2 = Le Patron T2–5 ; 3 = L'Assaut T6–8, § 5.3).
- `bonus_draws_for_tour(tour: int) -> int` — Nombre de tirages bonus au Temps 1b : 1 aux Tours 1–5, 2 aux Tours 6–8 (§ 5.3).
- `is_tactique_code(code: int) -> bool`
- `is_reve_code(code: int) -> bool`
- `code_to_tile_id(code: int) -> str`
- `tile_id_to_code(tile_id: str) -> int`
- `slot_id_to_once_index(slot_id: str) -> int`
- `machine_card_code(ray: int, m_type: int) -> int`
- `unpack_machine_card(card: int) -> tuple[int, int]`
- `saboteur_card_code(seat: int, def_idx: int) -> int`
- `is_saboteur_card(card: int) -> bool`
- `unpack_saboteur_card(card: int) -> tuple[int, int]`
- `get_layout_report() -> dict[str, Any]` — Retourne le bilan détaillé d'allocation mémoire sur les 384 octets.

### Classe `TactiqueSpec`

Spécification immuable d'une colonne de La fumée du cigare (1..6, § 4.2).

**Champs :**
- `code: int`
- `tile_id: str`
- `nom_officiel: str`
- `cibles: tuple[str, ...]`
- `avancee: int`
- `gain_rouge: int`
- `mod_seuil: int`
- `debordement: str`
- `est_ratissage_profil: bool`

### Classe `GameConfig`

Configuration immuable d'une partie d'Amazonia V9.0 (rétro-compatible V8.1 & V8.0 scellés).

**Champs :**
- `n_players: int`
- `mode: int`
- `peuples: tuple[str, ...]`
- `exp_seed: int`
- `rep_id: int`
- `coordonnateur_initial: int`
- `max_revision_passes: int`
- `tile_profiles: tuple[tuple[str, str], ...]`
- `symmetric_core_only: bool`
- `profil_piste: str`
- `rules_preset: str`
- `continue_after_early_victory: bool`
- `probe_duel_entry_only: bool`
- `probe_croc_2def: bool`
- `probe_no_ralliement: bool`
- `v90_piste_3_tactiques: bool`
- `v90_reptiles_3_pieges: bool`
- `v90_disable_sabotage_sac: bool`
- `v90_patron_no_coupe_rase: bool`
- `v81_min_early_victory_turn: int`
- `v81_reve_entry_cols_4_6: bool`
- `v81_nid_joker_min_threshold_3: bool`
- `v81_machines_start_p1_p2: bool`
- `v81_machines_start_p3_p4: bool`
- `v81_abatteuse_soft_stump_first: bool`
- `v81_croc_neighbors_only: bool`
- `v81_alterations_cap: int`
- `v81_essaim_cap: int`
- `v81_vigie_opens_frontiers: bool`
- `v81_ordinary_drift_jumps_reves: bool`
- `v81_auto_inhale_col1: bool`
- `p_max: int`
- `dotation_arbres: tuple[int, ...]`
- `lisiere_slots: tuple[str, ...]`
- `total_gardiens_partie: int`
- `total_reves_partie: int`
- `total_nids_partie: int`
- `nb_animaux_sauvages: int`
- `nb_peuples_oniriques: int`

**Propriétés :**
- `is_v90: bool`
- `is_v81: bool`
- `is_v81_or_v90: bool`
- `max_turns: int`
- `r_traps_cap: int`
- `bulldozer_init_parcel: int`
- `abatteuse_init_parcel: int`
- `init_trees_per_ray: int`
- `common_4_parcels: tuple[int, ...]`
- `common_4_init_trees_per_ray: int`
- `has_insectes_peuple: bool`
- `has_entites_peuple: bool`
- `accessories_enabled: bool`
- `enracinement_enabled: bool`
- `reglette_profile: str`
- `bonus_draw_mode: str`
- `repousse_mode: str`
- `charge_mode: str`
- `patron_enabled: bool`
- `early_end_mode: str`

**Méthodes :**
- `tactique_spec(self, code: int) -> TactiqueSpec`
- `seuil_base_parcel(self, p: int) -> int`
- `parcel_token_cap(self, p: int) -> int`
- `seat_of_peuple(self, peuple_code: str) -> int | None`
- `profile_for_slot(self, slot_id: str) -> str | None`
- `sommeil_required_threshold(self) -> int`
- `eveil_required_threshold(self) -> int`
- `sommeil_required_reves(self) -> int`
- `early_end_min_tour(self) -> int`
- `can_place_defender_on_lisiere_status(self, status: int) -> bool`

### Classe `ParcelObs`

**Champs :**
- `arbres: int`
- `souches: int`
- `insectes: int`
- `piege: int`
- `defenseurs: int`
- `nid_id: int`
- `nid_active_ce_tour: bool`
- `est_route: bool`

### Classe `LisiereTileObs`

**Champs :**
- `tile_id: str`
- `status: int`
- `constructors: int`

### Classe `GardienSlotObs`

**Champs :**
- `gardien_num: int`
- `tile_id: str | None`
- `tilted: bool`

### Classe `TactiqueSlotObs`

**Champs :**
- `code: int`
- `tile_id: str`
- `bugs: int`

### Classe `MachineObs`

**Champs :**
- `ray: int`
- `m_type: int`
- `position: int`
- `status: int`
- `rouges: int`
- `bleus: int`
- `engaged_col: int`
- `marker_kind: int`
- `altered: bool`

### Classe `HandObs`

**Champs :**
- `has_card: bool`
- `card: int | None`
- `d1: int | None`
- `d2: int | None`
- `lecture_m: int | None`
- `bound_tactique: int | None`

### Classe `PlayerObservation`

Vue immuable strictement filtrée pour un siège donné (zéro fuite du sac ni des paravents fermés).

**Propriétés :**
- `n_players: int`
- `mode: int`
- `tour: int`
- `acte: int`
- `step: int`
- `paravents_ouverts: bool`
- `step2_locked: bool`
- `repousse_finale_applied: bool`
- `post_early_victory: bool`
- `patron_in_game: bool`
- `act3_second_die_boxed: bool`
- `campement_sabotage_stock: int`
- `depot_sabotage_stock: int`
- `depot_insects: int`
- `alteration_reserve: int`
- `essaim_reserve: int`
- `sabotages_total_in_game: int`
- `sabotage_in_circulation: int`
- `sabotage_deck_count: int`
- `ecaille_deck_count: int`
- `deck_remaining_count: int`
- `reshuffle_count: int`
- `turn_discard_cards: tuple[int, ...]`
- `boxed_machine_mask: int`
- `patron_figurine_raw: int`
- `patron_figurine_ray: int | None`
- `patron_figurine_screen_seat: int | None`
- `patron_drawer_seat: int | None`
- `triggers_lit: int`
- `tour_marker_tilted: bool`
- `nb_peuples_oniriques: int`
- `nb_animaux_sauvages: int`
- `has_insectes_peuple: bool`
- `accessories_enabled: bool`
- `enracinement_enabled: bool`
- `vigie_ray: int | None`
- `vigie_signal: tuple[bool, int, int, bool]`
- `croc_parcel: tuple[int, int] | None`
- `duel_parcel: tuple[int, int] | None`
- `duel_state: tuple[int, int, int]`
- `hands: tuple[HandObs, ...]`
- `rooted_tiles: tuple[tuple[int, str, str, str, str], ...]`
- `is_v90: bool`
- `is_v81: bool`
- `is_v81_or_v90: bool`
- `v9_col_flipped_mask: int`
- `r_trap_reserve: int`
- `depot_total_occupancy: int`
- `foret: tuple[tuple[ParcelObs, ...], ...]`
- `lisieres: tuple[LisiereTileObs, ...]`
- `piste_gardiens: tuple[GardienSlotObs, ...]`
- `piste_tactiques: tuple[TactiqueSlotObs, ...]`
- `machines: tuple[MachineObs, ...]`

**Méthodes :**
- `iter_hand_seats(self) -> tuple[int, ...]`
- `is_machine_token_boxed(self, ray: int, m_type: int) -> bool`
- `is_ray_under_patron_inspection(self, ray: int) -> bool`
- `is_trigger_lit(self, case_num: int) -> bool`
- `parcel_arbres(self, r: int, p: int) -> int`
- `parcel_souches(self, r: int, p: int) -> int`
- `is_route(self, r: int, p: int) -> bool`
- `is_ray_razed(self, r: int) -> bool`
- `dernier_rempart_of_ray(self, r: int) -> int | None`
- `is_dernier_rempart(self, r: int, p: int) -> bool`
- `next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None`
- `next_non_razed_towards_border(self, r: int, from_p: int) -> int | None`
- `parcel_insectes(self, r: int, p: int) -> int`
- `parcel_has_personal_trap(self, r: int, p: int) -> bool`
- `parcel_piege(self, r: int, p: int) -> int`
- `ray_has_personal_trap_in_reserve(self, ray: int) -> bool`
- `ray_has_personal_trap(self, ray: int) -> bool`
- `parcel_defenseurs(self, r: int, p: int) -> int`
- `is_defender_couche(self, seat: int, def_idx: int) -> bool`
- `parcel_standing_defenseurs(self, r: int, p: int) -> int`
- `parcel_def1_count(self, r: int, p: int) -> int`
- `parcel_has_nid(self, r: int, p: int) -> bool`
- `parcel_nid_num(self, r: int, p: int) -> int`
- `machine_pos_status(self, r: int, m_type: int) -> tuple[int, int]`
- `machine_effective_rouges(self, _r: int, _m_type: int) -> int`
- `machine_bleus(self, _r: int, _m_type: int) -> int`
- `machine_has_alteration(self, r: int, m_type: int) -> bool`
- `machine_engaged_col(self, r: int, m_type: int) -> int`
- `machine_marker_kind(self, r: int, m_type: int) -> int`
- `machine_is_harcelee(self, r: int, m_type: int) -> bool`
- `machine_is_etouffee(self, r: int, m_type: int) -> bool`
- `machine_attacked_this_turn(self, r: int, m_type: int) -> bool`
- `markers_on_column(self, col_1_6: int) -> tuple[tuple[int, int, int], ...]`
- `count_markers_on_column(self, col_1_6: int) -> int`
- `hand_of(self, seat: int) -> HandObs`
- `discarded_die_of(self, _seat: int) -> int | None`
- `lisiere_tile_info(self, slot_idx: int) -> tuple[str, int, int]`
- `is_slot_rooted(self, slot_idx: int) -> bool`
- `list_rooted_tiles(self) -> tuple[tuple[int, str, str, str, str], ...]`
- `count_rooted_by_family(self) -> tuple[int, int, int]`
- `count_rooted_gardiens(self) -> int`
- `count_rooted_reves(self) -> int`
- `count_rooted_nids(self) -> int`
- `is_col_flipped(self, col_1_6: int) -> bool`
- `v9_active_col_tactic(self, col_1_6: int) -> str`
- `count_r_traps_on_board(self) -> int`
- `public_saboteurs_in_cycle_count(self) -> int`
- `player_has_defender_in_sabotage_cycle(self, seat: int) -> bool`
- `hand_defenders_indices(self, seat: int) -> tuple[int, ...]`
- `is_sommeil_pattern_met(self) -> bool`
- `is_sommeil_victory(self) -> bool`
- `is_eveil_gardiens_pattern_met(self) -> bool`
- `is_eveil_gardiens_victory(self) -> bool`
- `gardien_present_at_case(self, case_1_6: int) -> int`
- `gardien_tilted_at_case(self, case_1_6: int) -> bool`
- `gardien_upright_at_case(self, case_1_6: int) -> bool`
- `count_gardiens_on_track(self) -> int`
- `reve_at_case(self, case_1_6: int) -> int`
- `reve_tile_id_at_case(self, case_1_6: int) -> str | None`
- `tactique_code_bugs(self, rank_0_5: int) -> tuple[int, int]`
- `reve_activation_defenders(self, case_1_6: int) -> int`
- `reve_def1_count(self, case_1_6: int) -> int`
- `reve_choke_capacity(self, case_1_6: int) -> int`
- `depot_defenders_count(self) -> int`
- `depot_def1_count(self) -> int`
- `player_def_loc_public(self, seat: int, def_idx: int) -> tuple[str, int, int, bool]`
- `player_def1_lisiere_slot(self, seat: int) -> int | None`
- `player_def2_lisiere_slot(self, seat: int) -> int | None`
- `player_def1_reve_case(self, seat: int) -> int | None`
- `player_def2_reve_case(self, seat: int) -> int | None`
- `player_def1_on_depot(self, seat: int) -> bool`
- `player_def2_on_depot(self, seat: int) -> bool`
- `humain_chaman_archetype(self, def_idx: int) -> int`
- `waiting_defenders_count(self, _seat: int) -> int`

### Classe `GameState`

État de jeu déterministe du Cœur V8 scellé sur bytearray(384).

**Propriétés :**
- `tour: int`
- `acte: int`
- `step: int`
- `coordonnateur: int`
- `paravents_ouverts: bool`
- `step2_locked: bool`
- `repousse_finale_applied: bool`
- `post_early_victory: bool`
- `patron_in_game: bool`
- `act3_second_die_boxed: bool`
- `setup_done: bool`
- `campement_sabotage_stock: int`
- `depot_sabotage_stock: int`
- `depot_insects: int`
- `alteration_reserve: int`
- `essaim_reserve: int`
- `v9_col_flipped_mask: int`
- `r_trap_reserve: int`
- `sabotages_total_in_game: int`
- `reshuffle_count: int`
- `early_closure_arbres: int`
- `vigie_ray: int | None`
- `deck_len: int`
- `deck_cursor: int`
- `deck_remaining_count: int`
- `patron_figurine_ray: int | None`
- `patron_figurine_screen_seat: int | None`
- `patron_drawer_seat: int | None`
- `patron_dismantled_this_turn: int`
- `triggers_lit: int`
- `tour_marker_tilted: bool`

**Méthodes :**
- `clone(self) -> GameState`
- `raw_used_bytes(self) -> bytes`
- `get_observation(self, seat_id: int) -> PlayerObservation`
- `is_col_flipped(self, col_1_6: int) -> bool`
- `set_col_flipped(self, col_1_6: int, flipped: bool) -> None`
- `flip_leftmost_unflipped_col(self) -> int | None`
- `all_cols_flipped(self) -> bool`
- `v9_active_col_tactic(self, col_1_6: int) -> str`
- `count_r_traps_on_board(self) -> int`
- `list_r_traps_on_board(self) -> list[tuple[int, int]]`
- `record_early_closure_snapshot(self, *, tour: int, cause_code: int, arbres: int, repousse_trees: int) -> None`
- `get_early_closure_snapshot(self) -> tuple[int, int, int, int, int] | None`
- `get_parcel_arbres(self, r: int, p: int) -> int`
- `get_parcel_souches(self, r: int, p: int) -> int`
- `set_parcel_arbres_souches(self, r: int, p: int, arbres: int, souches: int) -> None`
- `is_route_forestiere(self, r: int, p: int) -> bool`
- `is_ray_razed(self, r: int) -> bool`
- `dernier_rempart_of_ray(self, r: int) -> int | None`
- `last_non_razed_parcel(self, r: int) -> int | None`
- `first_non_razed_from_border(self, r: int) -> int | None`
- `is_dernier_rempart(self, r: int, p: int) -> bool`
- `next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None`
- `next_non_razed_towards_border(self, r: int, from_p: int) -> int | None`
- `total_arbres_rayon(self, r: int) -> int`
- `total_souches_rayon(self, r: int) -> int`
- `total_arbres_plateau(self) -> int`
- `total_souches_plateau(self) -> int`
- `total_arbres_communs_plateau(self) -> int`
- `total_power_tokens_plateau(self) -> int`
- `total_blue_tokens_plateau(self) -> int`
- `get_parcel_insectes(self, r: int, p: int) -> int`
- `set_parcel_insectes(self, r: int, p: int, count: int) -> None`
- `count_total_insects_on_board(self) -> int`
- `get_parcel_personal_trap(self, r: int, p: int) -> int`
- `set_parcel_personal_trap(self, r: int, p: int, val: int) -> None`
- `ray_has_personal_trap_in_reserve(self, ray: int) -> bool`
- `set_ray_personal_trap_in_reserve(self, ray: int, in_reserve: bool) -> None`
- `ray_has_personal_trap(self, ray: int) -> bool`
- `get_croc_parcel(self) -> tuple[int, int] | None`
- `set_croc_parcel(self, ray: int, p: int) -> None`
- `clear_croc(self) -> None`
- `get_parcel_piege(self, r: int, p: int) -> int`
- `set_parcel_piege(self, r: int, p: int, val: int) -> None`
- `place_r_trap(self, r: int, p: int) -> None`
- `remove_r_trap_to_reserve(self, r: int, p: int) -> bool`
- `move_r_trap(self, src_r: int, src_p: int, dst_r: int, dst_p: int) -> None`
- `get_parcel_nid(self, r: int, p: int) -> tuple[int, bool]`
- `set_parcel_nid(self, r: int, p: int, m_num: int, eclos_ce_tour: bool=False) -> None`
- `get_nid_position(self, m_num: int) -> tuple[int, int, bool] | None`
- `clear_nid(self, m_num: int) -> None`
- `set_nid_activated(self, m_num: int, eclos_ce_tour: bool) -> None`
- `get_duel_parcel(self) -> tuple[int, int] | None`
- `get_duel_state(self) -> tuple[int, int, int]`
- `set_duel_parcel(self, ray: int, p: int) -> None`
- `clear_duel(self) -> None`
- `set_vigie_ray(self, ray: int | None) -> None`
- `get_vigie_signal(self) -> tuple[bool, int, int, bool]`
- `get_machine_pos_status(self, ray: int, m_type: int) -> tuple[int, int, bool]`
- `set_machine_pos_status(self, ray: int, m_type: int, pos: int, status: int, _pending: bool=False) -> None`
- `get_machine_tokens(self, _ray: int, _m_type: int) -> tuple[int, int]`
- `machines_on_parcel(self, ray: int, p: int) -> tuple[int, ...]`
- `count_ratissage_on_ray(self, _ray: int) -> int`
- `has_machine_alteration(self, ray: int, m_type: int) -> bool`
- `set_machine_alteration(self, ray: int, m_type: int, active: bool) -> None`
- `count_alterations_on_machines(self) -> int`
- `get_machine_engaged_col(self, ray: int, m_type: int) -> int`
- `get_machine_marker_kind(self, ray: int, m_type: int) -> int`
- `engage_machine_on_column(self, ray: int, m_type: int, col_1_6: int, marker_kind: int) -> None`
- `move_machine_marker_column(self, ray: int, m_type: int, dst_col_1_6: int) -> None`
- `release_machine_marker_to_discard(self, ray: int, m_type: int) -> int` — Retire le marqueur de la piste : jeton vers Défausse du tour (V8) ou directement au sac (V9).
- `release_machine_marker_code(self, ray: int, m_type: int) -> int` — Retire le marqueur de la piste sans toucher ni au sac ni à la défausse ; retourne le code carte.
- `count_markers_on_column(self, col_1_6: int) -> int`
- `remaining_bag_cards(self) -> tuple[int, ...]`
- `set_bag_cards(self, cards: Sequence[int]) -> None`
- `push_turn_discard(self, card_code: int) -> None`
- `turn_discard_cards(self) -> tuple[int, ...]`
- `mark_machine_token_boxed(self, ray: int, m_type: int) -> None`
- `is_machine_token_boxed(self, ray: int, m_type: int) -> bool`
- `draw_from_bag_skipping_razed(self) -> tuple[int, int]` — Pioche 1 jeton sans fouille ; écarte dans la boîte et repioche si machine d'un rayon déjà rasé (§ 5.1). Retourne `(card_code, boxed_razed_count)`.
- `seed_sabotage_from_campement_into_bag(self, *, salt: int=0) -> bool` — Verbe officiel 'Semer au sac' : glisse 1 Sabotage disponible du Campement dans le sac opaque.
- `return_cards_directly_to_bag(self, cards: Sequence[int]) -> int` — Remet directement un ou plusieurs jetons dans le sac opaque (V9.0, 0 défausse) et mélange.
- `return_turn_discard_and_shuffle_bag_6_3(self, *, inject_patron: bool=False) -> int` — Remet toute la Défausse du tour dans le sac en un seul geste (+ jeton Patron fin T1) et mélange.
- `get_player_hand(self, seat: int) -> tuple[int, int, int, int, int]`
- `set_player_hand(self, seat: int, card: int, d1: int=0, d2: int=0, _lec: int=0, _bound: int=0) -> None`
- `clear_player_dice(self, seat: int) -> None`
- `set_patron_figurine_at_ray(self, ray: int) -> None`
- `move_patron_figurine_to_screen(self, seat: int) -> None`
- `clear_patron_figurine(self) -> None`
- `is_ray_under_patron_inspection(self, ray: int) -> bool`
- `set_patron_drawer_seat(self, seat: int | None) -> None`
- `increment_patron_dismantled_this_turn(self) -> None`
- `get_player_def_loc_raw(self, seat: int, def_idx: int) -> int`
- `decode_def_loc(self, raw_loc: int) -> tuple[str, int, int]`
- `hand_defenders_indices(self, seat: int) -> tuple[int, ...]`
- `next_hand_defender_idx(self, seat: int) -> int | None`
- `player_has_defender_in_sabotage_cycle(self, seat: int) -> bool`
- `public_saboteurs_in_cycle_count(self) -> int`
- `infiltrate_defender_to_bag(self, seat: int, def_idx: int) -> bool` — V9 Accalmie : glisse un Défenseur présent en forêt dans le sac opaque (max 1 par joueur).
- `set_saboteur_drawn_to_paravent(self, owner_seat: int, def_idx: int) -> None`
- `reset_saboteur_paravent_to_sac(self) -> None` — Remet en état `SAC` (50) tout saboteur actuellement masqué sous paravent (`51`).
- `restore_defender_saboteur_cycle(self, owner_seat: int, def_idx: int, *, in_paravent: bool=False) -> None` — Restaure directement un Défenseur dans le cycle Sabotage (`SAC` 50 ou `PARAVENT` 51).
- `return_saboteur_to_owner_hand(self, owner_seat: int, def_idx: int) -> None`
- `return_one_defender_from_parcel_of_seat(self, ray: int, p: int, owner_seat: int) -> int | None`
- `is_player_def2_definitif(self, seat: int) -> bool`
- `set_player_def2_definitif(self, seat: int, is_definitif: bool) -> None`
- `flip_defender2_to_definitif_in_place(self, seat: int) -> None`
- `is_defender_couche(self, seat: int, def_idx: int) -> bool`
- `set_defender_couche(self, seat: int, def_idx: int, couche: bool) -> None`
- `get_parcel_defenseurs(self, r: int, p: int) -> int`
- `count_standing_defenders_on_parcel(self, ray: int, p: int) -> int`
- `list_defenders_on_parcel(self, ray: int, p: int) -> list[tuple[int, int]]`
- `set_parcel_defenders_posture(self, ray: int, p: int, *, couche: bool) -> int`
- `return_all_parcel_defenders_to_hand(self, ray: int, p: int) -> int` — Retourne immédiatement en main tous les Défenseurs présents sur `(ray, p)` (§ 5.6 / § 8.6 pt 3).
- `remove_player_defender(self, seat: int, def_idx: int) -> None`
- `return_one_standing_defender_from_parcel(self, ray: int, p: int) -> tuple[int, int] | None`
- `place_defender_foret(self, seat: int, def_idx: int, r: int, p: int, face: int, *, couche: bool=False) -> None`
- `place_defender_lisiere_tile(self, seat: int, def_idx: int, slot_idx: int, face: int) -> None`
- `place_defender_reve(self, seat: int, def_idx: int, col_1_6: int, face: int) -> None`
- `place_defender_depot(self, seat: int, def_idx: int, face: int) -> None`
- `list_defenders_on_depot(self) -> list[tuple[int, int]]`
- `count_depot_defenders(self) -> int`
- `get_depot_total_occupancy(self) -> int`
- `list_defenders_on_lisiere(self, slot_idx: int) -> list[tuple[int, int]]`
- `list_defenders_on_reve_case(self, case_1_6: int, *, standing_only: bool=False) -> list[tuple[int, int]]`
- `get_humain_chaman_archetype(self, def_idx: int) -> int`
- `set_humain_chaman_archetype(self, def_idx: int, archetype: int) -> None`
- `is_chant_on_reve_case(self, case_1_6: int) -> bool`
- `is_tambour_on_reve_case(self, case_1_6: int) -> bool`
- `list_chamane_forest_rays(self) -> tuple[int, ...]`
- `get_lisiere_tile_state(self, slot_idx: int) -> tuple[int, int]`
- `set_lisiere_tile_state(self, slot_idx: int, status: int, constructors: int) -> None`
- `find_lisiere_slot_by_tile_id(self, tile_id: str) -> int | None`
- `is_slot_rooted(self, slot_idx: int) -> bool`
- `is_tile_id_rooted(self, tile_id: str) -> bool`
- `root_tile_on_frontier(self, slot_idx: int) -> None` — Passe définitivement une tuile active (Gardien, Rêve ou Nid) sur son verso Repousse (§ 6.3).
- `dismantle_active_tile_to_recto(self, slot_idx: int) -> None` — Démonte une tuile active vers sa frontière face Recto (Le Patron § 9 ou Route sur Nid § 3.2).
- `list_rooted_tiles(self) -> tuple[tuple[int, str, str, str, str], ...]`
- `count_rooted_by_family(self) -> tuple[int, int, int]`
- `count_rooted_gardiens(self) -> int`
- `count_rooted_reves(self) -> int`
- `count_rooted_nids(self) -> int`
- `get_gardien_at_case(self, case_1_6: int) -> tuple[int, bool]`
- `set_gardien_at_case(self, case_1_6: int, g_num: int, tilted: bool=False) -> None`
- `is_gardien_tilted(self, case_1_6: int) -> bool`
- `set_gardien_tilted(self, case_1_6: int, tilted: bool) -> None`
- `count_gardiens_on_track(self) -> int`
- `get_reve_num_at_col(self, col_1_6: int) -> int`
- `set_reve_num_at_col(self, col_1_6: int, r_num: int) -> None`
- `get_tactique_at_rank(self, rank_0_5: int) -> int`
- `find_reve_column(self, r_num: int) -> int | None`
- `move_reve_to_free_col(self, src_col_1_6: int, dst_col_1_6: int) -> bool` — Verbe officiel 'Glisser un Rêve' : déplace le Rêve et tous ses Défenseurs vers une colonne libre.
- `is_sommeil_pattern_met(self) -> bool`
- `is_sommeil_victory(self) -> bool`
- `is_eveil_gardiens_pattern_met(self) -> bool`
- `is_eveil_gardiens_victory(self) -> bool`
- `light_trigger(self, case_num: int) -> None`
- `is_trigger_lit(self, case_num: int) -> bool`
- `set_tour_marker_tilted(self, tilted: bool) -> None`
- `is_machine_harcelee_this_turn(self, ray: int, m_type: int) -> bool`
- `mark_machine_harcelee_this_turn(self, ray: int, m_type: int) -> None`
- `has_machine_attacked_this_turn(self, ray: int, m_type: int) -> bool`
- `mark_machine_attacked_this_turn(self, ray: int, m_type: int) -> None`
- `is_machine_etouffee_this_turn(self, ray: int, m_type: int) -> bool`
- `mark_machine_etouffee_this_turn(self, ray: int, m_type: int) -> None`
- `was_machine_altered_intercepted_this_turn(self, ray: int, m_type: int) -> bool`
- `mark_machine_altered_intercepted_this_turn(self, ray: int, m_type: int) -> None`
- `has_seat_acted_accalmie(self, seat: int) -> bool`
- `mark_seat_acted_accalmie(self, seat: int) -> None`
- `mark_machine_duel_blocked_this_turn(self, ray: int, m_type: int) -> int` — Marque une avancée bloquée par le Duel ce tour et retourne le compteur de tours consécutifs.
- `finalize_duel_consecutive_blocks_end_of_step5(self) -> None` — Réinitialise le compteur de tours consécutifs des machines non bloquées par le Duel ce tour.
- `get_machine_consecutive_duel_blocked_turns(self, ray: int, m_type: int) -> int`
- `get_step2_pass_state(self) -> int`
- `set_step2_pass_state(self, val: int) -> None`
- `record_bonus_draw_info(self, b_idx: int, card: int, col: int) -> None`
- `get_bonus_draws_info(self) -> tuple[tuple[int, int], tuple[int, int]]`
- `reset_transient_modifiers(self) -> None`

## PRNG adressable par événement (`engine.rng`)

*Source : `engine/rng.py`*

> PRNG déterministe adressable par événement (CRN & Forks, 100 % stdlib PyPy 3.11).

### Constantes publiques

- `T = TypeVar('T')`
- `MASK64: int = 18446744073709551615`
- `SRC_DICE: int = 1`
- `SRC_MACHINE_SHUFFLE: int = 2`
- `SRC_TACTICS_SETUP: int = 3`
- `SRC_BOT_TIEBREAK: int = 4`
- `rand_event = rand_u64`

### Fonctions publiques

- `rand_u64(exp_seed: int, rep_id: int, source_type: int, tour: int, entity_id: int, draw_idx: int) -> int` — Génère un entier 64 bits déterministe pur à partir du tuple d'adresse à 6 clés. Conçu sans état global ni hashlib pour tourner à pleine vitesse sous le JIT de PyPy 3.11 tout en garantissant l'indépendance CRN stricte entre sources, tours et entités.
- `rand_below(upper: int, exp_seed: int, rep_id: int, source_type: int, tour: int, entity_id: int, draw_idx: int) -> int` — Retourne un entier uniforme dans [0, upper) par réduction entière 128 bits.
- `roll_d6(exp_seed: int, rep_id: int, source_type: int, tour: int, entity_id: int, draw_idx: int) -> int` — Lance un dé à 6 faces déterministe retournant une valeur dans 1..6.
- `shuffle_deterministic(items: Sequence[T], exp_seed: int, rep_id: int, source_type: int, tour: int, entity_id: int=0) -> list[T]` — Retourne une copie mélangée par Fisher-Yates adressé par idx décroissant.

## Bus des 7 Primitives & Hooks Mode 4 (`engine.primitives`)

*Source : `engine/primitives.py`*

> Primitives formelles, 4 Fenêtres exclusives et 6 Verbes officiels du Cœur V8 scellé (100 % stdlib PyPy 3.11).

### Constantes publiques

- `CAUSE_TOUR_7: str = 'TOUR_7_ATTEINT'`
- `CAUSE_TOUR_8: str = 'TOUR_8_ATTEINT'`
- `CAUSE_SOMMEIL_PATRON: str = 'SOMMEIL_PATRON'`
- `CAUSE_EVEIL_FORET: str = 'EVEIL_FORET'`
- `CAUSE_SOMMEIL_AND_EVEIL: str = 'SOMMEIL_AND_EVEIL'`
- `CAUSE_REVE_RANG_1: str = CAUSE_SOMMEIL_PATRON`
- `CAUSE_REVEIL_GARDIENS: str = CAUSE_EVEIL_FORET`
- `DEC_EFFET_TUILE: str = 'EFFET_TUILE'`
- `HOOK_ICONE: str = 'WINDOW_ICONE'`
- `HOOK_ECLOSION: str = 'WINDOW_ECLOSION'`
- `HOOK_REVE_PT1: str = 'WINDOW_REVE_PT1'`
- `HOOK_REVE_PT2: str = 'WINDOW_REVE_PT2'`
- `HOOK_REVE_PT3: str = 'WINDOW_REVE_PT3'`
- `HOOK_LOI_PASSIVE: str = 'WINDOW_LOI_PASSIVE'`
- `HOOK_EFFECT_RESUME: str = 'WINDOW_EFFECT_RESUME'`
- `ALL_TILE_WINDOWS_V8: frozenset[str] = ...`
- `EffectHandler = Callable[[GameState, str, dict[str, Any]], Any]`

### Fonctions publiques

- `register_tile(slot_id: str, profile: str, hooks: Sequence[str]=()) -> Callable[[EffectHandler], EffectHandler]` — Décorateur d'enregistrement stateless d'une tuile sur sa fenêtre V8.
- `get_tile_registration(slot_id: str, profile: str) -> TileRegistration | None`
- `list_registered_tiles() -> tuple[tuple[str, str], ...]`
- `clear_tile_registry() -> None`
- `push_effect_decision(state: GameState, decideur: int, options: Sequence[Any], context: dict[str, Any], *, slot_id: str, profile: str, resume_tag: str='RESUME', resume_payload: tuple[Any, ...]=(), decision_type: str=DEC_EFFET_TUILE) -> DecisionRequest`
- `dispatch_hook(state: GameState, hook_name: str, ctx: dict[str, Any] | None=None) -> list[Any]` — Dispatche une fenêtre V8 vers la ou les tuiles actives concernées.
- `verb_reculer(state: GameState, ray: int, m_type: int, *, telemetry: Any | None=None) -> bool` — Reculer : déplacer 1 machine d'1 parcelle survivante vers la bordure (Routes sautées).
- `verb_etouffer(state: GameState, ray: int, m_type: int, *, telemetry: Any | None=None) -> bool` — Étouffer : retirer le marqueur d'engagement d'1 machine active de La fumée du cigare.
- `verb_alterer(state: GameState, ray: int, m_type: int, *, telemetry: Any | None=None) -> bool` — Altérer : poser 1 jeton de la Réserve d'Altération sur 1 machine en forêt sans Altération.
- `verb_semer_au_sac(state: GameState, count: int=1, *, salt: int=0, telemetry: Any | None=None) -> int` — Semer au sac : glisser dans le sac opaque jusqu'à `count` Sabotages du Campement (sans icône).
- `verb_glisser_reve(state: GameState, src_col_1_6: int, dst_col_1_6: int, *, telemetry: Any | None=None) -> bool` — Glisser un Rêve : déplacer une tuile Rêve (et ses Défenseurs) vers une colonne libre.
- `verb_pondre_k(state: GameState, ray: int, p: int, k: int=1, *, fallback_sources: Sequence[tuple[int, int]]=(), telemetry: Any | None=None) -> int` — Pondre k : placer jusqu'à k Insectes de la réserve (ou prélevés ailleurs si réserve vide, § 11.2).

### Classe `DecisionRequest`

Requête atomique de décision adressée à un unique joueur décideur.

**Champs :**
- `decideur: int`
- `decision_type: str`
- `options: tuple[Any, ...]`
- `context: dict[str, Any]`

### Classe `GameOver`

Résultat final immuable d'une partie.

**Champs :**
- `tour_fin: int`
- `cause_fin: str`
- `score_arbres: int`
- `ratio_arbres: float`

### Classe `TileRegistration`

**Champs :**
- `slot_id: str`
- `profile: str`
- `hooks: tuple[str, ...]`
- `handler: EffectHandler`

## Registre stateless des tuiles (`engine.effects.registry`)

*Source : `engine/effects/registry.py`*

> Registre stateless des effets de tuiles (conforme au garde-fou AST verify_lot.py).
