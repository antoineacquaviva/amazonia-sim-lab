# Contrat API Publique du Noyau Scellé (`core_state_api.md`)

Ce document est généré automatiquement par `scripts_cloud/export_api_doc.py` via inspection AST.
Les modules d'effets stateless dans `engine/effects/*.py` doivent utiliser **exclusivement**
les constantes, structures, accesseurs et primitives listés ci-dessous (zéro accès à `_buf`,
zéro `import random`, zéro état global mutable).

---

## État de jeu (`engine.state`)

*Source : `engine/state.py`*

> État de jeu déterministe scellé sur bytearray(384) et vue isolée PlayerObservation (v7.0).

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
- `DECK_SLOTS_CAPACITY: int = 64`
- `PROFIL_PISTE_P5_12233: str = 'P5_12233'`
- `PROFIL_PISTE_P5_12223: str = 'P5_12223'`
- `PROFIL_PISTE_P4_1233: str = 'P4_1233'`
- `PROFIL_PISTE_SPECS: dict[str, tuple[int, ...]] = ...`
- `CANONICAL_PROFIL_PISTE: str = PROFIL_PISTE_P5_12233`
- `CANONICAL_P_MAX: int = 5`
- `CANONICAL_DOTATION: tuple[int, ...] = (1, 2, 2, 3, 3)`
- `CANONICAL_ARBRES_PAR_RAYON: int = 11`
- `BULLDOZER_INIT_PARCEL: int = 2`
- `ABATTEUSE_INIT_PARCEL: int = 3`
- `BONUS_DRAW_NONE: str = 'NONE'`
- `BONUS_DRAW_1D6: str = '1D6'`
- `BONUS_DRAW_MAX_2D6: str = 'MAX_2D6'`
- `BONUS_DRAW_MODES: tuple[str, ...] = (BONUS_DRAW_NONE, BONUS_DRAW_1D6, BONUS_DRAW_MAX_2D6)`
- `BONUS_SEAT: int = MAX_N`
- `BONUS_DICE_ENTITY_ID: int = MAX_N`
- `PATRON_EXTRA_SEAT: int = MAX_N + 1`
- `REPOUSSE_MODE_FREE_6_1: str = 'FREE_6_1'`
- `REPOUSSE_MODE_PAID_2DEF: str = 'PAID_2DEF'`
- `REPOUSSE_MODES: tuple[str, ...] = (REPOUSSE_MODE_FREE_6_1, REPOUSSE_MODE_PAID_2DEF)`
- `CHARGE_MODE_V7_0: str = 'CHARGE_V7_0'`
- `CHARGE_MODE_SYSTEMATIC: str = 'CHARGE_SYSTEMATIC'`
- `CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED: str = 'CHARGE_SYSTEMATIC_PURE_ENGRAVED'`
- `CHARGE_MODES: tuple[str, ...] = ...`
- `EARLY_END_V7_0: str = 'V7_0'`
- `EARLY_END_V7_3: str = 'V7_3'`
- `EARLY_END_V7_4_INTEGRAL: str = 'V7_4_INTEGRAL'`
- `EARLY_END_V7_4_UNIFIED: str = 'V7_4_UNIFIED'`
- `EARLY_END_MODES: tuple[str, ...] = ...`
- `RULES_PRESET_NONE: str = 'NONE'`
- `RULES_PRESET_V7_3: str = 'V7_3'`
- `RULES_PRESET_V7_4: str = 'V7_4'`
- `RULES_PRESET_V7_4_INTEGRAL: str = 'V7_4_INTEGRAL'`
- `RULES_PRESET_V7_4_UNIFIED: str = 'V7_4_UNIFIED'`
- `RULES_PRESETS: tuple[str, ...] = ...`
- `SOMMEIL_CLOSING_ASAP: str = 'ASAP'`
- `SOMMEIL_CLOSING_MAX_TREES: str = 'MAX_TREES'`
- `SOMMEIL_CLOSING_POLICIES: tuple[str, ...] = (SOMMEIL_CLOSING_ASAP, SOMMEIL_CLOSING_MAX_TREES)`
- `PATRON_CASE_NONE: int = 0`
- `PATRON_CASE_TARGETED: int = 1`
- `PATRON_CASE_GENERAL: int = 2`
- `EARLY_CLOSURE_NONE: int = 0`
- `EARLY_CLOSURE_SOMMEIL: int = 1`
- `EARLY_CLOSURE_EVEIL: int = 2`
- `MAX_SABOTAGES_FINIS: int = 4`
- `DEPOT_CAP: int = 2`
- `MAX_ECAILLES: int = 4`
- `TRIG_SABOTAGE: int = 1`
- `TRIG_REVE: int = 2`
- `TRIG_INSECTE: int = 3`
- `TRIG_PIEGEAGE: int = 4`
- `TRIG_PARADE: int = 5`
- `TRIG_ALERTE: int = 6`
- `GUARDIAN_ICONS_ORDER: tuple[str, ...] = ('SABOTAGE', 'REVE', 'INSECTE', 'PIEGEAGE', 'PARADE', 'ALERTE')`
- `GARDIEN_ALLOWED_ICONS: dict[str, tuple[int, ...]] = ...`
- `TILE_REPOUSSE_SPEC: dict[str, tuple[str, str, str]] = ...`
- `PFLAG_SANCTUAIRE_SOUCHE: int = 1 << 0`
- `PFLAG_MATAMATA_MARK: int = 1 << 1`
- `PFLAG_AUTO_PARADE_ONCE: int = 1 << 2`
- `MACHINE_ABATTEUSE: int = 0`
- `MACHINE_BULLDOZER: int = 1`
- `MACHINE_STATUS_NORMAL: int = 0`
- `MACHINE_STATUS_RATISSAGE: int = 1`
- `MACHINE_STATUS_RETIRED: int = 2`
- `PIEGE_AUCUN: int = 0`
- `PIEGE_ACTIF: int = 1`
- `FACE_VIDE: int = 0`
- `FACE_REFLEXION: int = 1`
- `FACE_DEFINITIF: int = 2`
- `CHAMAN_NONE: int = 0`
- `CHAMAN_TAMBOUR: int = 1`
- `CHAMAN_CHANT: int = 2`
- `DUEL_NONE: int = 0`
- `DUEL_DEFI: int = 1`
- `DUEL_TERRITOIRE_TENU: int = 2`
- `VIGIE_KIND_RAY: int = 0`
- `VIGIE_KIND_RANK: int = 1`
- `LISIERE_ABSENT: int = 0`
- `LISIERE_UNCONSTRUCTED: int = 1`
- `LISIERE_CONSTRUCTED: int = 2`
- `LISIERE_ROOTED: int = 3`
- `FAMILLE_GARDIEN: str = 'GARDIEN'`
- `FAMILLE_REVE: str = 'REVE'`
- `FAMILLE_CROISSANCE: str = 'CROISSANCE'`
- `CARD_NONE: int = 0`
- `CARD_SABOTAGE: int = 13`
- `CARD_ECAILLE: int = 14`
- `CARD_PATRON: int = 15`
- `TILE_R_BASE: int = 100`
- `STEP_1_2_DEAL: int = 12`
- `STEP_1_3_DICE: int = 13`
- `STEP_2_1_DEF1: int = 21`
- `STEP_2_2_DEF2: int = 22`
- `STEP_3_1_CONSTRUCT: int = 31`
- `STEP_3_2_REVEAL: int = 32`
- `STEP_4_2_NIDS: int = 42`
- `STEP_5_1_TACTIQUES: int = 51`
- `STEP_5_2_RATISSAGE: int = 52`
- `STEP_5_3_END_CHECK: int = 53`
- `STEP_6_1_ENRACINEMENT: int = 61`
- `STEP_6_2_EVOLUTION: int = 62`
- `STEP_6_3_END_TURN: int = 63`
- `STEP_GAME_OVER: int = 99`
- `PEUPLES_ORDER: tuple[str, ...] = ('M', 'R', 'O', 'H', 'E', 'I')`
- `ANIMAUX_SAUVAGES: frozenset[str] = frozenset(('M', 'R', 'O'))`
- `PEUPLES_ONIRIQUES: frozenset[str] = frozenset(('H', 'E'))`
- `PEUPLE_TO_ID: dict[str, int] = {code: idx for idx, code in enumerate(PEUPLES_ORDER)}`
- `PEUPLE_DRAW_PRIORITY: dict[str, int] = {'M': 0, 'R': 1, 'H': 2, 'E': 3, 'I': 4, 'O': 5}`
- `MATRICE_PAIRES: dict[str, tuple[str, str]] = ...`
- `SYNERGY_META: dict[str, tuple[str, str, int]] = ...`
- `PROFIL_A_V7: str = 'PROFIL_A_V7'`
- `PROFIL_B_MEDIAN: str = 'PROFIL_B_MEDIAN'`
- `PROFIL_C_V65: str = 'PROFIL_C_V65'`
- `CANONICAL_REGLETTE_PROFILE: str = PROFIL_A_V7`
- `REGLETTE_PROFILES: dict[str, dict[int, TactiqueSpec]] = ...`
- `TACTIQUES_SPEC: dict[int, TactiqueSpec] = REGLETTE_PROFILES[CANONICAL_REGLETTE_PROFILE]`
- `RATISSAGE_TACTIQUE_SPEC: TactiqueSpec = TactiqueSpec(0, 'RATISSAGE', ('SUR_PLACE',), 0, 0, 0, True)`

### Fonctions publiques

- `is_act2_tour(tour: int) -> bool` — Retourne True à partir du Tour 5 (Acte 2, Face B de la bandelette d'Acte).
- `is_tactique_charge(rank_1_6: int, tour: int) -> bool` — Retourne True si la case `1..6` est en mode CHARGE au tour donné (bandelette d'Acte). - Acte 1 (Tours 1–4, Face A) : cases 1, 2, 3 = CHARGE ; cases 4, 5, 6 = ASSAUT. - Acte 2 (Tours 5–8, Face B) : cases 1, 2, 3 = ASSAUT ; cases 4, 5, 6 = CHARGE.
- `tactique_mode_for_rank(rank_1_6: int, tour: int) -> str` — Retourne 'CHARGE' ou 'ASSAUT' pour la case `1..6` au tour donné.
- `is_systematic_charge_mode(charge_mode: str) -> bool` — Vrai si toute frappe réelle en Mode Charge octroie +1 Rouge même parée ou piégée (v7.2).
- `ignores_blue_in_charge_mode(charge_mode: str) -> bool` — Vrai si les jetons Bleus sont ignorés en Mode Charge (Seuil = chiffre gravé pur, v7.2).
- `is_v7_4_early_end_mode(early_end_mode: str) -> bool` — Vrai si le régime de Sommeil v7.4 (inhalation en Repousse au rang 1) est actif.
- `is_eveil_rooted_mode(early_end_mode: str) -> bool` — Vrai si l'Éveil de la Forêt compte les Gardiens en Repousse (`v7.3` et `v7.4`).
- `is_tactique_code(code: int) -> bool`
- `is_reve_code(code: int) -> bool`
- `code_to_tile_id(code: int) -> str`
- `tile_id_to_code(tile_id: str) -> int`
- `machine_card_code(ray: int, m_type: int) -> int`
- `unpack_machine_card(card_code: int) -> tuple[int, int]`
- `machine_threat_key_3_2(seat: int, pos: int, status: int, eff_red: int) -> tuple[int, int, int, int, int]` — Clé canonique partagée (moteur & bots) de priorité décroissante de menace sur un Rêve en 3.2.
- `resolve_reve_rank_cancellations(entries: Sequence[tuple[int, int, int, int]], n_defenders: int) -> frozenset[int]` — Résout quels sièges sont annulés par `n_defenders` sur un rang portant un Rêve.
- `slot_id_to_once_index(slot_id: str) -> int` — Convertit un identifiant d'emplacement (G1..G15, R1..R10, M1..M5, Bug) en index 0..63.
- `get_layout_report() -> dict[str, Any]` — Retourne le bilan détaillé d'allocation mémoire sur les 384 octets (6 cache lines).

### Classe `TactiqueSpec`

Profil structurel immuable d'une case Tactique T1..T6.

**Champs :**
- `code: int`
- `tile_id: str`
- `cibles: tuple[str, ...]`
- `avancee: int`
- `gain_rouge: int`
- `mod_seuil: int`
- `est_ratissage_profil: bool`

### Classe `GameConfig`

Configuration immuable d'une partie (socle canonique v7.0 P5_12233 & extensions v7.1..v7.3, Mode 1..4).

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
- `reglette_profile: str`
- `bonus_draw_mode: str`
- `continue_after_early_victory: bool`
- `repousse_mode: str`
- `charge_mode: str`
- `patron_enabled: bool`
- `early_end_mode: str`
- `rules_preset: str`
- `reve_recall_rank1_only: bool`
- `r7_choice_slide_or_alter: bool`
- `sommeil_closing_policy: str`
- `p_max: int`
- `dotation_arbres: tuple[int, ...]`
- `lisiere_slots: tuple[str, ...]`
- `total_gardiens_partie: int`
- `total_reves_partie: int`
- `nb_animaux_sauvages: int`
- `nb_peuples_oniriques: int`

**Propriétés :**
- `init_trees_per_ray: int` — Nombre d'Arbres debout initiaux par rayon (`11` en P5_12233, `9` en P4_1233).
- `common_4_parcels: tuple[int, ...]` — Indices des parcelles intérieures hors bordure (`p=2..p_max`).
- `common_4_init_trees_per_ray: int` — Nombre d'Arbres debout initiaux par rayon sur les parcelles intérieures (`p=2..p_max`).
- `has_insectes_peuple: bool` — Vrai uniquement si le Peuple Insectes ('I') siège autour de la table (INV-17).
- `accessories_enabled: bool` — Vrai si les accessoires 3+3 épurés sont actifs (Mode >= 2 sauf symmetric_core_only).
- `enracinement_enabled: bool` — Vrai si la Repousse volontaire en frontière est active (Mode >= 2 sauf symmetric_core_only).
- `is_reve_recall_rank1_only: bool` — Vrai si le rappel payant en Repousse d'un Rêve construit est restreint au rang 1 (v7.4).

**Méthodes :**
- `tactique_spec(self, code: int) -> TactiqueSpec` — Retourne le `TactiqueSpec` du rang `1..6` selon `self.reglette_profile`.
- `seuil_base_parcel(self, p: int) -> int` — Retourne le Seuil de Parade gravé de la parcelle `p` selon `self.dotation_arbres`.
- `parcel_token_cap(self, p: int) -> int` — Retourne le plafond physique Arbres+Souches de la parcelle `p` selon `self.dotation_arbres`.
- `sommeil_required_reves(self) -> int` — Nombre de Rêves requis pour le Sommeil (`0` si 0 Onirique ; `2/4` en v7.3/v7.4 Intégral, `2/3` en v7.0/v7.4 Unifié).
- `early_end_min_tour(self) -> int` — Premier tour autorisant la vérification des fins anticipées (`1` en v7.3/v7.4, `5` en v7.0).
- `can_place_defender_on_lisiere_status(self, status: int) -> bool` — Vrai si un Défenseur peut être posé sur une case frontière de statut `status` (construction ou rappel v7.2).
- `seat_of_peuple(self, peuple_code: str) -> int | None` — Retourne le siège contrôlant ce Peuple, ou None s'il est absent de la table.
- `profile_for_slot(self, slot_id: str) -> str | None` — Retourne le profil actif d'un emplacement (SLOT_BUG_CERVEAU=B ; Mode 3/4 : A ou NEUTRE).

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

### Classe `HandObs`

Main observée d'un siège : None sur les champs secrets si paravents fermés pour autrui.

**Champs :**
- `has_card: bool`
- `card: int | None`
- `d1: int | None`
- `d2: int | None`
- `lecture_m: int | None`
- `bound_tactique: int | None`

### Classe `PlayerObservation`

Vue immuable strictement isolée sur snapshot 384 octets assaini (zéro fuite sac/mains).

**Propriétés :**
- `n_players: int`
- `mode: int`
- `reglette_profile: str`
- `bonus_draw_mode: str`
- `repousse_mode: str`
- `charge_mode: str`
- `patron_enabled: bool`
- `early_end_mode: str`
- `rules_preset: str`
- `reve_recall_rank1_only: bool`
- `r7_choice_slide_or_alter: bool`
- `sommeil_closing_policy: str`
- `tour: int`
- `step: int`
- `paravents_ouverts: bool`
- `repousse_finale_applied: bool`
- `post_early_victory: bool` — Vrai uniquement après franchissement d'une victoire anticipée en mode poursuite Tour 8.
- `nb_peuples_oniriques: int`
- `nb_animaux_sauvages: int`
- `triggers_lit: int`
- `tour_marker_tilted: bool` — Vrai si le marqueur de Tour est incliné à 90° (≥ 1 frappe réelle percée ce tour, INV-11).
- `patron_case_this_turn: int` — Cas d'inspection du Patron révélé ce tour (`PATRON_CASE_NONE/TARGETED/GENERAL`).
- `inspected_rays_mask: int` — Masque 6 bits des rayons actuellement sous l'inspection du Patron ce tour.
- `patron_drawer_seat: int | None` — Siège ayant révélé Le Patron sous son paravent (Cas A), ou `None`.
- `patron_extracted_count: int` — Nombre d'engins extraits du sac lors d'une Visite ciblée Cas A (`0..2`).
- `deck_remaining_count: int`
- `sabotage_deck_count: int`
- `sabotage_pending_count: int`
- `reshuffle_count: int`
- `depot_sabotage_stock: int` — Nombre de jetons Sabotage restants sur le Dépôt (0..4, INV-04).
- `depot_insects: int` — Nombre d'Insectes G13 occupant le Dépôt (0..2).
- `depot_defenders_count: int` — Nombre de Défenseurs actuellement posés au Dépôt de Sabotage (0..2).
- `depot_total_occupancy: int` — Occupation totale du Dépôt (Défenseurs + Insectes G13, 0..2).
- `bonus_hand: HandObs` — Vue observée du jeton d'attaque bonus (`BONUS_SEAT`), masquée avant l'ouverture 3.2.
- `patron_extra_hand: HandObs` — Vue observée du 2e engin extrait par Le Patron (`PATRON_EXTRA_SEAT`).
- `hands: tuple[HandObs, ...]`
- `foret: tuple[tuple[ParcelObs, ...], ...]`
- `lisieres: tuple[LisiereTileObs, ...]`
- `piste_gardiens: tuple[GardienSlotObs, ...]`
- `piste_tactiques: tuple[TactiqueSlotObs, ...]`
- `machines: tuple[MachineObs, ...]`
- `has_insectes_peuple: bool`
- `accessories_enabled: bool`
- `enracinement_enabled: bool`
- `ecaille_deck_count: int`
- `ecaille_pending_count: int`
- `croc_parcel: tuple[int, int] | None`
- `duel_state: tuple[int, int, int]`
- `oiseau_chose_d2: bool`
- `vigie_signal: tuple[bool, int, int, bool]` — Retourne `(active, kind, idx, locked)` de la Vigie sans polarité (INV-16).
- `rooted_tiles: tuple[tuple[int, str, str, str, str], ...]`

**Méthodes :**
- `is_ray_under_patron_inspection(self, ray: int) -> bool` — Vrai si le rayon `ray` est placé sous l'inspection du Patron ce tour (Cas A ou Cas B).
- `depot_def1_count(self) -> int` — Nombre de 1ers Défenseurs (2.1, fixes) posés au Dépôt.
- `depot_defenders_split(self) -> tuple[int, int]` — Retourne `(nb_reflexion, nb_definitif)` des Défenseurs au Dépôt.
- `player_def1_on_depot(self, seat: int) -> bool`
- `player_def2_on_depot(self, seat: int) -> bool`
- `hand_of(self, seat: int) -> HandObs` — Accès direct O(1) à la main observée d'un siège ou d'un slot virtuel (masquée si paravent fermé).
- `iter_hand_seats(self) -> tuple[int, ...]` — Indices des mains susceptibles de porter un jeton ce tour (`0..N-1` + slots virtuels actifs).
- `is_route(self, r: int, p: int) -> bool`
- `parcel_arbres(self, r: int, p: int) -> int`
- `parcel_souches(self, r: int, p: int) -> int`
- `parcel_insectes(self, r: int, p: int) -> int`
- `parcel_piege(self, r: int, p: int) -> int`
- `ray_has_personal_trap(self, ray: int) -> bool` — Vrai si l'unique Piège personnel du rayon `ray` est déjà posé sur le plateau.
- `parcel_defenseurs(self, r: int, p: int) -> int`
- `is_defender_couche(self, seat: int, def_idx: int) -> bool`
- `parcel_standing_defenseurs(self, r: int, p: int) -> int` — Nombre de Défenseurs encore DEBOUT sur la parcelle `(r, p)` (Piège d'accalmie).
- `parcel_def1_count(self, r: int, p: int) -> int`
- `parcel_has_nid(self, r: int, p: int) -> bool`
- `parcel_nid_num(self, r: int, p: int) -> int`
- `lisiere_tile_info(self, slot_idx: int) -> tuple[str, int, int]`
- `player_def1_lisiere_slot(self, seat: int) -> int | None`
- `player_def2_lisiere_slot(self, seat: int) -> int | None`
- `machine_pos_status(self, r: int, m_type: int) -> tuple[int, int]`
- `machine_effective_rouges(self, r: int, m_type: int) -> int`
- `machine_bleus(self, r: int, m_type: int) -> int`
- `is_sommeil_pattern_met(self) -> bool` — Vrai si la condition du Sommeil est réunie (v7.0/v7.3 : tête de piste ; v7.4 : Rêves en Repousse).
- `is_sommeil_victory(self) -> bool` — Sommeil du Patron/Contremaître (v7.0 : Tours 5–7 ; v7.3/v7.4 : Tours 1–7).
- `can_recall_lisiere_slot(self, slot_idx: int) -> bool` — Vrai si la tuile construite `slot_idx` est une cible légale de rappel payant en Repousse.
- `count_gardiens_on_track(self) -> int` — Nombre total de Gardiens actuellement présents sur la Piste des Gardiens (droits ou inclinés).
- `count_rooted_gardiens(self) -> int` — Nombre total de tuiles Gardien retournées sur leur face Repousse autour de la table.
- `count_rooted_reves(self) -> int` — Nombre total de tuiles Rêve retournées sur leur face Repousse autour de la table.
- `is_eveil_gardiens_pattern_met(self) -> bool` — Vrai si la condition plateau + 0 percée de l'Éveil de la Forêt est réunie à cet instant.
- `is_eveil_gardiens_victory(self) -> bool` — Éveil de la Forêt (v7.0 : Tours 5–7 en piste ; v7.3 : Tours 1–7 en Repousse + 0 percée).
- `gardien_present_at_case(self, case_1_6: int) -> bool`
- `gardien_tilted_at_case(self, case_1_6: int) -> bool`
- `gardien_upright_at_case(self, case_1_6: int) -> bool`
- `reve_at_case(self, case_1_6: int) -> int`
- `reve_activation_defenders(self, case_1_6: int) -> int`
- `reve_def1_count(self, case_1_6: int) -> int`
- `reve_activation_consumed(self, case_1_6: int) -> int`
- `total_reve_activation_defenders(self) -> int`
- `reve_activation_defenders_split(self, case_1_6: int) -> tuple[int, int]`
- `player_def1_reve_case(self, seat: int) -> int`
- `player_def2_reve_case(self, seat: int) -> int`
- `player_def_loc_public(self, seat: int, def_idx: int) -> tuple[str, int, int, bool]` — Localisation publique `(kind, a, b, couche)` du Défenseur `(seat, def_idx)`.
- `tactique_code_bugs(self, rank_0_5: int) -> tuple[int, int]`
- `is_trigger_lit(self, case_num: int) -> bool`
- `machine_has_alteration(self, r: int, m_type: int) -> bool`
- `machine_is_etouffee(self, r: int, m_type: int) -> bool`
- `machine_attacked_this_turn(self, r: int, m_type: int) -> bool`
- `humain_chaman_archetype(self, def_idx: int) -> int`
- `discarded_die_of(self, seat: int) -> int | None` — Dé écarté (1..6) devant `seat`, ou None si masqué/non lancé/consommé par 2 extractions Patron.
- `is_slot_rooted(self, slot_idx: int) -> bool`
- `list_rooted_tiles(self) -> list[tuple[int, str, str, str, str]]` — Liste les tuiles retournées face Repousse en frontière : `(slot_idx, tile_id, motif, orig, vois)`.
- `waiting_defenders_count(self, seat: int) -> int`

### Classe `GameState`

État complet d'une partie v7.0, intégralement contenu dans bytearray(384) + _continuation.

**Propriétés :**
- `tour: int`
- `step: int`
- `coordonnateur: int` — Toujours 0 en v7.0 (retrait du Coordonnateur ; conservé pour compatibilité d'API).
- `paravents_ouverts: bool`
- `step2_locked: bool`
- `repousse_finale_applied: bool`
- `post_early_victory: bool` — Vrai uniquement après franchissement d'une victoire anticipée en mode poursuite Tour 8.
- `tour_marker_tilted: bool` — Vrai si le marqueur de Tour est incliné à 90° (≥ 1 frappe réelle percée ce tour, INV-11).
- `triggers_lit: int`
- `depot_sabotage_stock: int`
- `depot_insects: int`
- `deck_len: int`
- `deck_cursor: int`
- `sabotage_deck_count: int`
- `sabotage_pending_count: int`
- `ecaille_deck_count: int`
- `ecaille_pending_count: int`
- `reshuffle_count: int`
- `patron_case_this_turn: int`
- `inspected_rays_mask: int`
- `patron_drawer_seat: int | None`
- `patron_extracted_count: int`

**Méthodes :**
- `clone(self) -> GameState` — Copie rapide et strictement indépendante à l'octet près (compatible IS-MCTS / Forks).
- `raw_used_bytes(self) -> bytes`
- `record_early_closure_snapshot(self, *, tour_fin: int, cause_code: int, score_arbres: int, arbres_communs: int, arbres_repousse: int) -> None` — Enregistre sans muter le plateau l'instantané exact du jeu édité lors de la 1re victoire anticipée.
- `get_early_closure_snapshot(self) -> tuple[int, int, int, int, int] | None` — Retourne `(tour_fin, cause_code, score_arbres, arbres_communs, arbres_repousse)` ou `None`.
- `set_tour_marker_tilted(self, tilted: bool) -> None`
- `light_trigger(self, case_num: int) -> None` — Allume l'icône de la Piste-horloge `1..6` (INV-10).
- `is_trigger_lit(self, case_num: int) -> bool`
- `clear_trigger(self, case_num: int) -> None`
- `list_defenders_on_depot(self) -> list[tuple[int, int]]` — Retourne les `(seat, def_idx)` actuellement posés sur le Dépôt de Sabotage.
- `count_depot_defenders(self) -> int`
- `get_depot_total_occupancy(self) -> int`
- `get_depot_last_placer(self) -> tuple[int, int] | None`
- `set_depot_last_placer(self, seat: int, def_idx: int) -> None`
- `clear_depot_last_placer(self) -> None`
- `place_defender_depot(self, seat: int, def_idx: int, face: int) -> None` — Pose un Défenseur sur une place libre du Dépôt de Sabotage (INV-04 / INV-15).
- `get_parcel_arbres(self, r: int, p: int) -> int`
- `get_parcel_souches(self, r: int, p: int) -> int`
- `set_parcel_arbres_souches(self, r: int, p: int, arbres: int, souches: int) -> None`
- `is_route_forestiere(self, r: int, p: int) -> bool`
- `get_parcel_insectes(self, r: int, p: int) -> int`
- `set_parcel_insectes(self, r: int, p: int, count: int) -> None`
- `get_parcel_piege(self, r: int, p: int) -> int`
- `set_parcel_piege(self, r: int, p: int, state_val: int) -> None`
- `ray_has_personal_trap(self, ray: int) -> bool` — Vrai si l'unique Piège personnel du rayon `ray` est actuellement posé en forêt (INV-09).
- `get_parcel_defenseurs(self, r: int, p: int) -> int`
- `set_parcel_defenseurs(self, r: int, p: int, count: int) -> None`
- `get_parcel_nid(self, r: int, p: int) -> tuple[int, bool]`
- `get_parcel_nid_encoded(self, r: int, p: int) -> int`
- `set_parcel_nid(self, r: int, p: int, m_num: int, active_ce_tour: bool=False) -> None`
- `clear_nid(self, m_num: int) -> None`
- `set_nid_activated(self, m_num: int, active_ce_tour: bool) -> None`
- `get_nid_position(self, m_num: int) -> tuple[int, int, bool] | None`
- `count_total_insects_on_board(self) -> int` — Total physique d'Insectes en jeu (parcelles + rangs 1–6 + Dépôt G13, INV-17).
- `next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None`
- `next_non_razed_towards_border(self, r: int, from_p: int) -> int | None`
- `first_non_razed_from_border(self, r: int) -> int | None`
- `last_non_razed_parcel(self, r: int) -> int | None`
- `total_arbres_rayon(self, r: int) -> int`
- `total_arbres_plateau(self) -> int`
- `total_arbres_communs_plateau(self) -> int`
- `total_power_tokens_plateau(self) -> int`
- `total_blue_tokens_plateau(self) -> int`
- `get_player_def_loc_raw(self, seat: int, def_idx: int) -> int`
- `set_player_def_loc_raw(self, seat: int, def_idx: int, raw_loc: int) -> None`
- `is_player_def2_definitif(self, seat: int) -> bool`
- `set_player_def2_definitif(self, seat: int, is_definitif: bool) -> None`
- `is_defender_couche(self, seat: int, def_idx: int) -> bool` — Vrai si le Défenseur `(seat, def_idx)` est couché à plat (FORET, ROUTE, REVE résolu ou WAITING).
- `set_defender_couche(self, seat: int, def_idx: int, couche: bool) -> None` — Définit le bit de posture (0=DEBOUT, 1=COUCHE) pour `(seat, def_idx)`.
- `set_parcel_defenders_posture(self, ray: int, p: int, *, couche: bool) -> int` — Met tous les Défenseurs suivis de `(ray, p)` dans la posture demandée. Retourne le nombre changé.
- `count_standing_defenders_on_parcel(self, ray: int, p: int) -> int` — Nombre de Défenseurs encore DEBOUT sur `(ray, p)` (Piège d'accalmie, INV-09).
- `decode_def_loc(self, raw_loc: int) -> tuple[str, int, int, int]` — Décode une localisation brute en (kind, a, b, c).
- `mark_defender_waiting(self, seat: int, def_idx: int) -> None` — Couche le Défenseur `(seat, def_idx)` « en attente » devant son propriétaire (INV-15).
- `list_waiting_defenders(self) -> list[tuple[int, int]]`
- `list_couche_defenders(self, *, include_foret: bool=True, include_reve: bool=True, include_waiting: bool=True, include_route: bool=True) -> list[tuple[int, int]]` — Retourne tous les `(seat, def_idx)` actuellement couchés selon les zones filtrées.
- `list_defenders_on_reve_case(self, case_1_6: int, *, standing_only: bool=False) -> list[tuple[int, int]]`
- `list_defenders_on_parcel(self, ray: int, p: int) -> list[tuple[int, int]]`
- `list_standing_defenders_on_route(self, ray: int, p: int) -> list[tuple[int, int]]` — Retourne les `(seat, def_idx)` DEBOUT sur la Route Forestière `(ray, p)` (G7 Le Tapir).
- `remove_player_defender(self, seat: int, def_idx: int) -> None` — Retire proprement le Défenseur `(seat, def_idx)` de sa position actuelle vers la main.
- `place_defender_foret(self, seat: int, def_idx: int, r: int, p: int, face: int, *, couche: bool=False) -> None`
- `place_defender_route_standing(self, seat: int, def_idx: int, r: int, p: int) -> None` — Pose un Défenseur DEBOUT sur la Route Forestière `(r, p)` (G7 Le Tapir v7.0).
- `flip_defender2_to_definitif_in_place(self, seat: int) -> None`
- `can_recall_lisiere_slot(self, slot_idx: int) -> bool` — Vrai si la tuile construite `slot_idx` est une cible légale de rappel payant en Repousse.
- `place_defender_lisiere_tile(self, seat: int, def_idx: int, lisiere_slot_idx: int, face: int) -> None`
- `count_reve_activation_defenders_at_case(self, case_1_6: int) -> int`
- `count_reve_activation_consumed_at_case(self, case_1_6: int) -> int`
- `lay_down_all_defenders_on_reve(self, case_1_6: int) -> int` — Couche à plat tous les Défenseurs encore debout sur le Rêve `case_1_6` (INV-13).
- `place_defender_reve_standing(self, seat: int, def_idx: int, case_1_6: int) -> None` — Pose ou transfère un Défenseur DEBOUT sur le Rêve `case_1_6` (R1 / G11).
- `place_defender_reve_activation(self, seat: int, case_1_6: int, face: int, *, def_idx: int=1) -> None`
- `mark_defender_impasse(self, seat: int, def_idx: int, face: int) -> None`
- `get_lisiere_tile_state(self, slot_idx: int) -> tuple[int, int]`
- `set_lisiere_tile_state(self, slot_idx: int, status: int, constructors: int) -> None`
- `find_lisiere_slot_by_tile_id(self, tile_id: str) -> int | None`
- `get_gardien_at_case(self, case_1_6: int) -> tuple[int, bool]` — Retourne `(g_num 0..15, tilted_90: bool)` sur l'icône `1..6`.
- `set_gardien_at_case(self, case_1_6: int, g_num: int, tilted: bool=False) -> None`
- `is_gardien_tilted(self, case_1_6: int) -> bool`
- `set_gardien_tilted(self, case_1_6: int, tilted: bool) -> None`
- `count_gardiens_on_track(self) -> int` — Nombre total de Gardiens en piste (droits ou inclinés, INV-11).
- `count_rooted_gardiens(self) -> int` — Nombre total de tuiles Gardien retournées sur leur face Repousse autour de la table.
- `count_rooted_reves(self) -> int` — Nombre total de tuiles Rêve retournées sur leur face Repousse autour de la table.
- `is_eveil_attempt_eligible(self) -> bool` — Vrai aux tours autorisés (`5..7` en v7.0, `1..7` en v7.3) si Mode >= 2, A >= 1 et hors post-clôture.
- `is_eveil_gardiens_pattern_met(self) -> bool` — Vrai si la condition plateau + 0 percée de l'Éveil de la Forêt est réunie à cet instant.
- `is_eveil_gardiens_victory(self) -> bool` — Éveil de la Forêt (v7.0 : Tours 5–7 en piste ; v7.3 : Tours 1–7 en Repousse + 0 percée).
- `get_tactique_at_rank(self, rank_0_5: int) -> int`
- `set_tactique_at_rank(self, rank_0_5: int, code: int) -> None`
- `find_tactique_rank(self, code: int) -> int | None`
- `get_bugs_at_case(self, case_1_6: int) -> int`
- `set_bugs_at_case(self, case_1_6: int, count: int) -> None`
- `get_machine_pos_status(self, ray: int, m_type: int) -> tuple[int, int, bool]`
- `set_machine_pos_status(self, ray: int, m_type: int, pos: int, status: int, pending_ratissage: bool=False) -> None`
- `get_machine_tokens(self, ray: int, m_type: int) -> tuple[int, int]`
- `get_machine_effective_rouges(self, ray: int, m_type: int) -> int`
- `set_machine_tokens(self, ray: int, m_type: int, rouges: int, bleus: int) -> None`
- `machines_on_parcel(self, ray: int, p: int) -> list[int]`
- `count_ratissage_on_ray(self, ray: int) -> int`
- `is_sommeil_pattern_met(self) -> bool` — Vrai si la condition du Sommeil est réunie (v7.0/v7.3 : tête de piste ; v7.4 : Rêves en Repousse).
- `is_sommeil_victory(self) -> bool` — Sommeil du Patron/Contremaître hors phase post-clôture (`5..7` en v7.0, `1..7` en v7.3/v7.4).
- `count_total_ecailles_in_play(self) -> int` — Total physique d'Écailles sorties de la réserve Reptile (sac + attente <= 4).
- `add_ecaille_to_bag(self, count: int=1) -> int`
- `add_permanent_sabotage(self, count: int=1, *, from_depot: bool=True) -> int` — Glisse jusqu'à `count` jetons Sabotage du Dépôt dans le sac (pile finie de 4, INV-04).
- `rebuild_and_shuffle_machine_deck(self, *, increment_reshuffle: bool) -> None` — Reconstitue le sac opaque hors Ratissages/retirées + Sabotages + Écailles (+ Le Patron en v7.3).
- `draw_next_machine_card(self) -> int`
- `draw_random_remaining_card(self, *, tour: int, entity_id: int, salt: int) -> int` — Pioche uniformément 1 jeton parmi ceux restant physiquement dans le sac opaque.
- `return_card_to_deck(self, card_code: int) -> None` — Remet le 2e jeton regardé par l'Oiseau dans le sac opaque (INV-04).
- `remove_machine_card_from_deck_if_present(self, card_code: int) -> bool` — Retire 1 occurrence de `card_code` de la partie restante du sac (déterminisation/Patron).
- `iter_hand_seats(self) -> tuple[int, ...]` — Indices des mains susceptibles de porter un jeton ce tour (`0..N-1` + slots virtuels actifs).
- `get_player_hand(self, seat: int) -> tuple[int, int, int, int, int]`
- `set_player_hand(self, seat: int, card: int, d1: int=0, d2: int=0, lecture_m: int=0, bound_tactique: int=0) -> None`
- `get_machine_turn_stats(self, ray: int, m_type: int) -> tuple[int, bool, bool]`
- `set_machine_turn_stats(self, ray: int, m_type: int, damaged_count: int, gained_red: bool, attacked: bool) -> None`
- `has_reve_opened_this_turn(self, r_num: int) -> bool`
- `mark_reve_opened_this_turn(self, r_num: int) -> None`
- `was_seat_cancelled_by_reve_this_turn(self, seat: int) -> bool`
- `mark_seat_cancelled_by_reve_this_turn(self, seat: int) -> None`
- `get_step2_pass_state(self) -> tuple[int, bool]`
- `set_step2_pass_state(self, pass_idx: int, moved_in_pass: bool) -> None`
- `get_global_mod_seuil_turn(self) -> int`
- `add_global_mod_seuil_turn(self, delta: int) -> None`
- `get_machine_seuil_mod_turn(self, ray: int, m_type: int) -> int`
- `add_machine_seuil_mod_turn(self, ray: int, m_type: int, delta: int) -> None`
- `get_parcel_seuil_mod_turn(self, r: int, p: int) -> int`
- `add_parcel_seuil_mod_turn(self, r: int, p: int, delta: int) -> None`
- `get_parcel_flags_turn(self, r: int, p: int) -> int`
- `has_parcel_flag_turn(self, r: int, p: int, flag_mask: int) -> bool`
- `set_parcel_flag_turn(self, r: int, p: int, flag_mask: int, active: bool=True) -> None`
- `has_used_once_per_turn(self, lock_idx: int) -> bool`
- `mark_used_once_per_turn(self, lock_idx: int) -> None`
- `has_slot_used_once_per_turn(self, slot_id: str) -> bool`
- `mark_slot_used_once_per_turn(self, slot_id: str) -> None`
- `has_gardien_opened_this_turn(self, case_1_6: int) -> bool`
- `mark_gardien_opened_this_turn(self, case_1_6: int) -> None`
- `was_seat_deviated_by_bug_this_turn(self, seat: int) -> bool`
- `mark_seat_deviated_by_bug_this_turn(self, seat: int) -> None`
- `move_reve_to_free_rank(self, src_rank_0_5: int, dst_rank_0_5: int) -> bool` — Glisse le Rêve de `src_rank_0_5` vers le rang libre (non-Rêve) `dst_rank_0_5`.
- `slide_reve_1_free_left(self, rank_0_5: int) -> int | None` — Glisse le Rêve en `rank_0_5` vers `rank_0_5 - 1` UNIQUEMENT si ce rang est libre de Rêve.
- `swap_tactique_ranks(self, rank_a: int, rank_b: int) -> None` — Échange les Rêves aux rangs `rank_a` et `rank_b` avec leurs Défenseurs (postures conservées).
- `get_croc_parcel(self) -> tuple[int, int] | None`
- `set_croc_parcel(self, ray: int, p: int) -> None`
- `clear_croc(self) -> None`
- `has_machine_alteration(self, ray: int, m_type: int) -> bool`
- `set_machine_alteration(self, ray: int, m_type: int, active: bool) -> None`
- `is_machine_etouffee_this_turn(self, ray: int, m_type: int) -> bool`
- `mark_machine_etouffee_this_turn(self, ray: int, m_type: int) -> None`
- `was_seat_altered_this_turn(self, seat: int) -> bool`
- `mark_seat_altered_this_turn(self, seat: int) -> None`
- `is_ray_under_patron_inspection(self, ray: int) -> bool`
- `set_patron_targeted_visit(self, seat_p: int, *, extracted_count: int, has_min_discarded_die: bool) -> None`
- `set_patron_general_inspection(self) -> None`
- `get_duel_state(self) -> tuple[int, int, int]`
- `set_duel_defi(self, ray: int, p: int) -> None`
- `set_duel_state_at(self, ray: int, p: int, face: int) -> None`
- `flip_duel_to_territoire_tenu(self) -> bool`
- `flip_duel_to_defi(self) -> bool`
- `clear_duel(self) -> None`
- `is_duel_territoire_tenu_at(self, ray: int, p: int) -> bool`
- `get_humain_chaman_archetype(self, def_idx: int) -> int`
- `set_humain_chaman_archetype(self, def_idx: int, archetype: int) -> None`
- `is_chant_on_reve_case(self, case_1_6: int, *, standing_only: bool=False) -> bool`
- `is_tambour_on_reve_case(self, case_1_6: int, *, standing_only: bool=False) -> bool`
- `get_humain_chamane_def_idx(self, archetype: int) -> int | None` — Retourne l'indice `0` ou `1` du pion Chamane `TAMBOUR` ou `CHANT` de `H`.
- `list_chamane_forest_rays(self) -> tuple[int, ...]` — Rayons portant actuellement au moins un Chamane (`H`) en forêt.
- `get_humain_tambour_parcel(self) -> tuple[int, int] | None`
- `get_oiseau_chose_d2(self) -> bool`
- `set_oiseau_chose_d2(self, chose_d2: bool) -> None`
- `get_player_discarded_die(self, seat: int) -> int` — Retourne le dé écarté (1..6, ou 0 si aucun dé lancé / consommé par 2 extractions Patron).
- `get_vigie_signal(self) -> tuple[bool, int, int, bool]` — Retourne `(active, kind, idx, locked)` de la Vigie sans polarité.
- `set_vigie_signal(self, active: bool, kind: int=VIGIE_KIND_RAY, idx: int=0, *, locked: bool=False) -> None`
- `lock_vigie_signal(self) -> None` — Fige la Vigie lorsque O retourne son 2e pion sur Définitif (INV-03 / INV-16).
- `is_slot_rooted(self, slot_idx: int) -> bool`
- `is_tile_id_rooted(self, tile_id: str) -> bool`
- `root_tile_on_frontier(self, slot_idx: int) -> None` — Retourne irréversiblement la tuile `slot_idx` sur sa frontière d'origine, face Repousse (INV-12).
- `list_rooted_tiles(self) -> list[tuple[int, str, str, str, str]]` — Liste toutes les tuiles en Repousse : `(slot_idx, tile_id, motif, orig_peuple, vois_peuple)`.
- `reset_transient_modifiers(self) -> None`
- `cleanup_end_of_turn_6_2(self) -> None` — Ménage rapide de fin de tour 6.2 (INV-10 / INV-11) : - Retour en main des Défenseurs - Redressement droit des Gardiens en piste (inclinaison 90° effacée) - Effacement des modificateurs transitoires (redresse aussi les Ratissages Étouffés et le marqueur de Tour) - Préservation des Insectes (forêt, rangs 1..6, Dépôt 1/2), Pièges, Croc, Duel, Vigie (déverrouillée), Altérations et Repousses.
- `get_observation(self, seat_id: int) -> PlayerObservation` — Construit une vue immuable strictement isolée sur snapshot 384B assaini en O(1).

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

> Bus des 7 Primitives Formelles, 8 Verbes du Cœur v7.0, Vigie factorisée et registre de hooks.

### Constantes publiques

- `CAUSE_TOUR_8: str = 'TOUR_8_ATTEINT'`
- `CAUSE_REVE_RANG_1: str = 'REVE_RANG_1'`
- `CAUSE_REVEIL_GARDIENS: str = 'REVEIL_GARDIENS'`
- `DEC_EFFET_TUILE: str = 'EFFET_TUILE'`
- `PRIM_MOD_SEUIL: str = 'MOD_SEUIL'`
- `PRIM_CREATION_ENTITE: str = 'CREATION_ENTITE'`
- `PRIM_DEPLACEMENT: str = 'DEPLACEMENT'`
- `PRIM_MOD_PUISSANCE: str = 'MOD_PUISSANCE'`
- `PRIM_PERMUTATION_PISTE: str = 'PERMUTATION_PISTE'`
- `PRIM_PARTAGE_INFO_ETAT_GARDIEN: str = 'PARTAGE_INFO_ETAT_GARDIEN'`
- `PRIM_MOD_LOI_DU_COEUR: str = 'MOD_LOI_DU_COEUR'`
- `ALL_PRIMITIVES: tuple[str, ...] = ...`
- `HOOK_1_3_LECTURE_DE: str = 'HOOK_1_3_LECTURE_DE'`
- `HOOK_2_1_DEBUT: str = 'HOOK_2_1_DEBUT'`
- `HOOK_2_1_PORTEE_DEF1: str = 'HOOK_2_1_PORTEE_DEF1'`
- `HOOK_3_1_CONSTRUCTION: str = 'HOOK_3_1_CONSTRUCTION'`
- `HOOK_3_2_REVELATION: str = 'HOOK_3_2_REVELATION'`
- `HOOK_3_2_ECAILLE_REVELEE: str = 'HOOK_3_2_ECAILLE_REVELEE'`
- `HOOK_3_2_APRES_DEVIATION: str = 'HOOK_3_2_APRES_DEVIATION'`
- `HOOK_3_2_OUVERTURE_REVE: str = 'HOOK_3_2_OUVERTURE_REVE'`
- `HOOK_3_2_APRES_REVELATION: str = 'HOOK_3_2_APRES_REVELATION'`
- `HOOK_GARDIEN_OUVERTURE: str = 'HOOK_GARDIEN_OUVERTURE'`
- `HOOK_4_2_NID_AVANT_PROD: str = 'HOOK_4_2_NID_AVANT_PROD'`
- `HOOK_4_2_NID_APRES_PROD: str = 'HOOK_4_2_NID_APRES_PROD'`
- `HOOK_5_DEBUT: str = 'HOOK_5_DEBUT'`
- `HOOK_5_ORDRE_RAYON: str = 'HOOK_5_ORDRE_RAYON'`
- `HOOK_5_CIBLAGE_MACHINE: str = 'HOOK_5_CIBLAGE_MACHINE'`
- `HOOK_5_LAW_QUERY: str = 'HOOK_5_LAW_QUERY'`
- `HOOK_5_SEUIL_PARADE: str = 'HOOK_5_SEUIL_PARADE'`
- `HOOK_5_DEFENSE_PARCELLE: str = 'HOOK_5_DEFENSE_PARCELLE'`
- `HOOK_5_APRES_PARADE_PIEGE: str = 'HOOK_5_APRES_PARADE_PIEGE'`
- `HOOK_5_PARADE_CLASSIQUE: str = 'HOOK_5_PARADE_CLASSIQUE'`
- `HOOK_5_TERRASSEMENT: str = 'HOOK_5_TERRASSEMENT'`
- `HOOK_5_FIN_ATTAQUE_MACHINE: str = 'HOOK_5_FIN_ATTAQUE_MACHINE'`
- `HOOK_5_3_PRE_RETRAIT: str = 'HOOK_5_3_PRE_RETRAIT'`
- `HOOK_MACHINE_RECUL: str = 'HOOK_MACHINE_RECUL'`
- `HOOK_ENRACINEMENT: str = 'HOOK_ENRACINEMENT'`
- `HOOK_EFFECT_RESUME: str = 'HOOK_EFFECT_RESUME'`
- `EffectHandler = Callable[[GameState, str, dict[str, Any]], Any]`

### Fonctions publiques

- `register_tile(slot_id: str, profile: str, hooks: Sequence[str]=()) -> Callable[[EffectHandler], EffectHandler]` — Décorateur d'enregistrement d'un profil stateless (slot_id, profile).
- `get_tile_registration(slot_id: str, profile: str) -> TileRegistration | None`
- `list_registered_tiles() -> tuple[tuple[str, str], ...]`
- `clear_tile_registry() -> None`
- `has_pending_decision(state: GameState) -> bool`
- `push_continuation_sequence(state: GameState, frames: Sequence[tuple[Any, ...]]) -> None`
- `push_effect_decision(state: GameState, decideur: int, options: Sequence[Any], context: dict[str, Any], *, slot_id: str, profile: str, resume_tag: str='RESUME', resume_payload: tuple[Any, ...]=(), decision_type: str=DEC_EFFET_TUILE) -> DecisionRequest` — Suspend proprement un effet de tuile sur une DecisionRequest gouvernée par `decideur`.
- `dispatch_hook(state: GameState, hook_name: str, ctx: dict[str, Any] | None=None) -> list[Any]` — Exécute le bus de hooks pour les tuiles en jeu ayant un profil actif.
- `is_curupira_rank(state: GameState, rank_1_6: int) -> bool` — Vrai si R7 (Le Curupira) siège activement au rang `rank_1_6` (Recul 1 avant frappe + 0 avancée).
- `is_boiuna_charge_rank(state: GameState, rank_1_6: int) -> bool` — Vrai si R8 (La Boiúna) siège sur `rank_1_6` ou un rang adjacent ±1 (Assaut -> Charge).
- `list_active_mobile_entries(state: GameState, *, rank_1_6: int | None=None) -> list[tuple[int, int, int, int]]` — Retourne les `(seat, ray, m_type, active_rank_1_6)` des machines mobiles actives non résolues.
- `get_vigie_designated(state: GameState) -> dict[str, tuple[Any, ...]]` — Définition unique de « désigné par la Vigie » (INV-16) : - Si la Vigie pointe un rayon : ce rayon, ses parcelles non-Route et ses machines non retirées. - Si la Vigie pointe un rang 1..6 : ce rang, toute machine mobile active sur ce rang, son rayon et la parcelle réelle qu'elle vise.
- `prim_mod_seuil(state: GameState, delta: int, *, ray: int | None=None, p: int | None=None, m_type: int | None=None) -> None`
- `prim_creation_entite(state: GameState, entity_type: str, *, ray: int=0, p: int=1, m_type: int=0, count: int=1, light_trigger: bool=True) -> None` — Primitive 2 : CREATION_ENTITE — Insecte, Piège, Croc, Sabotage, Écaille, Altération, Bug, Arbre.
- `prim_resolve_depot_non_3j(state: GameState) -> bool` — Résout immédiatement le Dépôt plein (2/2) lorsqu'il inclut un Insecte G13 (hors bonus 3J 2 Défenseurs).
- `record_g13_choice(*, is_depot: bool) -> None` — Enregistre le choix de G13 Le Singe-Capucin (Campement vs parcelle) sans effet sur l'état.
- `apply_machine_nid_contact(state: GameState, ray: int, p: int) -> bool` — INV-14 : zéro écrasement au contact hors Route Forestière.
- `prim_deplacement(state: GameState, entity_type: str, *, src_ray: int=0, src_p: int=1, dst_ray: int=0, dst_p: int=1, src_lisiere_slot: int | None=None, from_waiting: bool=False, src_seat: int | None=None, src_def_idx: int | None=None, preserve_posture: bool=False, m_type: int=0, allow_ratissage: bool=False, global_track: str | None=None, global_case: int=1, count: int=1) -> bool` — Primitive 3 : DEPLACEMENT — déplace Insecte, Machine, Piège ou Défenseur.
- `prim_mod_puissance(state: GameState, ray: int, m_type: int, *, delta_rouges: int=0, delta_bleus: int=0, flip_rouge_to_bleu: int=0) -> None` — Primitive 4 : MOD_PUISSANCE — ajuste les jetons Puissance rouges et bleus Surchauffe.
- `prim_permutation_piste(state: GameState, action: str, *, rank_a: int=0, rank_b: int=0, seat: int=0, seat_a: int=0, seat_b: int=0, delta_m: int=0, rebind_tactique: bool=False) -> bool` — Primitive 5 : PERMUTATION_PISTE — glissement libre Rêve, échange ou décalage dé M.
- `prim_partage_info_etat_gardien(state: GameState, action: str, *, case_1_6: int=1, event_ctx: dict[str, Any] | None=None) -> bool` — Primitive 7 : PARTAGE_INFO_ETAT_GARDIEN — Piste-horloge directe à 90° & paravents (INV-10).
- `prim_mod_loi_du_coeur(state: GameState, law_id: str, *, active: bool=True) -> bool`
- `verb_refroidir(state: GameState, ray: int, m_type: int, count: int=1) -> int` — Verbe 1 (Refroidir) : retourne jusqu'à `count` Rouges existants en Bleus Surchauffe (−1).
- `verb_alterer(state: GameState, ray: int, m_type: int) -> bool` — Verbe 2 (Altérer) : pose 1 Altération sur une machine mobile qui n'en porte pas (jamais Ratissage).
- `verb_reculer(state: GameState, ray: int, m_type: int, *, allow_ratissage: bool=False) -> bool` — Verbe 3 (Reculer) : déplace une machine d'1 parcelle vers la bordure en sautant les Routes. Sans effet en Ratissage sauf `allow_ratissage=True` (Twist Fort G2 L'Anaconda vert : remet aussi le jeton Machine au sac via MACHINE_STATUS_NORMAL). Déclenche `HOOK_MACHINE_RECUL` (R7).
- `verb_etouffer(state: GameState, ray: int, m_type: int, *, seat: int | None=None) -> bool` — Verbe 4 (Étouffer) : neutralise toute l'activation restante de la machine à ce tour (90° + dé retiré).
- `verb_semer_au_sac(state: GameState, token_type: str='SABOTAGE', count: int=1) -> int` — Verbe 5 (Semer au sac) : glisse `count` jetons disponibles (SABOTAGE du Dépôt ou ECAILLE) sans icône.
- `verb_glisser_reve(state: GameState, rank_0_5: int, *, dst_rank_0_5: int | None=None) -> int | None` — Verbe 6 (Glisser un Rêve) : déplace un Rêve vers un rang libre avec ses Défenseurs (sans Insectes).
- `verb_relever(state: GameState, seat: int, def_idx: int, *, dst_ray: int | None=None, dst_p: int | None=None) -> bool` — Verbe 7 (Relever) : remet DEBOUT un Défenseur couché (en place ou sur `(dst_ray, dst_p)`).
- `verb_redresser(state: GameState, case_1_6: int) -> bool` — Verbe 8 (Redresser) : remet droit un Gardien incliné à 90° sur la Piste-horloge (G4).
- `prim_deplacement_nid(state: GameState, m_num: int, dst_ray: int, dst_p: int) -> bool` — Déménagement unifié d'un Nid (INV-17) : emporte tous ses Insectes et Défenseurs (postures gardées).
- `prim_insecte_take_with_priming(state: GameState, src: tuple[Any, ...]) -> bool` — Prélève 1 Insecte depuis `src` (ou réserve si 0 Insecte en jeu — Amorçage natif INV-17).
- `list_targeted_parcels(state: GameState) -> tuple[tuple[int, int], ...]` — Retourne toutes les « parcelles ciblées » actuelles (mobiles non Étouffées + Ratissages, avec R7).
- `list_machines_targeting_parcel(state: GameState, ray: int, p: int, *, mobile_only: bool=False) -> tuple[tuple[int, int], ...]` — Retourne les machines `(ray, m_type)` non Étouffées n'ayant pas encore frappé qui visent `(ray, p)`.

### Classe `DecisionRequest`

Suspension déterministe de la machine à états demandant un choix légal à un siège.

**Champs :**
- `decideur: int`
- `decision_type: str`
- `options: tuple[Any, ...]`
- `context: dict[str, Any]`

### Classe `GameOver`

Résultat final d'une partie après Repousse Finale.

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
