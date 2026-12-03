"""Collecteur léger des capteurs cognitifs, d'attribution défensive, du Rasoir d'Ockham et du Référentiel v7.4 (100 % stdlib PyPy 3.11)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import NamedTuple, Protocol, runtime_checkable

from engine.primitives import GameOver
from engine.state import (
    CARD_ECAILLE,
    CARD_NONE,
    CARD_SABOTAGE,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    PATRON_CASE_GENERAL,
    PATRON_EXTRA_SEAT,
    PIEGE_ACTIF,
    STEP_1_2_DEAL,
    STEP_2_1_DEF1,
    STEP_3_2_REVEAL,
    STEP_5_1_TACTIQUES,
    STEP_5_3_END_CHECK,
    STEP_6_2_EVOLUTION,
    STEP_6_3_END_TURN,
    STEP_GAME_OVER,
    TILE_R_BASE,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_PARADE,
    GameConfig,
    GameState,
    ignores_blue_in_charge_mode,
    is_eveil_rooted_mode,
    is_reve_code,
    is_tactique_charge,
    is_tactique_code,
    unpack_machine_card,
)

__all__ = (
    "DEFENSE_ATTRIBUTION_FIELDS",
    "DILEMMA_CHOICE_FIELDS",
    "OCKHAM_COUNT_FIELDS",
    "REVEIL_ANATOMY_FIELDS",
    "V6_METRICS_FIELDS",
    "EditedHorizonSnapshot",
    "TelemetryProtocol",
    "TelemetrySummary",
    "TelemetryTracker",
    "V74TelemetrySummary",
    "audit_physical_table_state",
    "compute_physical_table_state_hash",
    "count_active_transient_modifiers",
)


@dataclass(frozen=True, slots=True)
class EditedHorizonSnapshot:
    """Instantané immuable de l'horizon du jeu édité (arrêt anticipé T1–7 ou fin T8)."""

    had_early_victory: bool
    tour_fin: int
    cause_fin: str
    score_arbres: int
    ratio_arbres: float
    arbres_communs: int
    ratio_arbres_communs: float
    arbres_repousse_finale: int
    total_physical_ops: int
    total_player_decisions: int
    fiddliness_ratio: float
    mem_debt_score: int
    power_tokens_end_game: int
    blue_tokens_end_game: int
    trees_cut_act1: int = 0
    trees_cut_act2: int = 0
    repousse_recall_completed: int = 0
    repousse_recall_orphans: int = 0
    repousse_recall_gardiens: int = 0
    repousse_recall_reves: int = 0
    repousse_recall_nids: int = 0
    repousse_recall_reve_collisions: int = 0
    repousse_recall_completed_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0)
    repousse_recall_orphans_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0)
    patron_case_a_total: int = 0
    patron_case_a_ext0: int = 0
    patron_case_a_ext1: int = 0
    patron_case_a_ext2: int = 0
    patron_case_a_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0)
    patron_case_b_total: int = 0
    patron_case_b_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0)
    patron_oiseau_seen: int = 0
    patron_oiseau_kept: int = 0
    patron_oiseau_returned: int = 0
    patron_dismantled_total: int = 0
    patron_dismantled_act1: int = 0
    patron_dismantled_act2: int = 0
    patron_dismantled_gardiens: int = 0
    patron_dismantled_reves: int = 0
    patron_dismantled_nids: int = 0
    patron_dismantled_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0)
    patron_sommeil_alignments_broken: int = 0
    patron_head_reves_dismantled: int = 0
    repousse_recall_reves_rank1: int = 0
    patron_rank1_reves_dismantled: int = 0
    sommeil_rank1_waiting_turns: int = 0
    g13_depot_uses: int = 0
    g13_parcel_uses: int = 0
    nid_deploy_bug: int = 0
    nid_deploy_foret: int = 0
    da_parade_avec_insectes: int = 0
    insectes_foret_unused_end: int = 0
    bugs_unused_end: int = 0

V6_METRICS_FIELDS: tuple[str, ...] = (
    "power_tokens_end_act1",
    "act1_reached",
    "power_tokens_end_game",
    "charge_gains",
    "charge_gains_act1",
    "charge_gains_act2",
    "furtivite_1_rive_turns",
)

DEFENSE_ATTRIBUTION_FIELDS: tuple[str, ...] = (
    "da_parade_classique",
    "da_piege",
    "da_parade_avec_insectes",
    "da_reve_annulation",
    "da_sabotage_revele",
    "da_insecte_bug_deviation",
    "da_arbres_repousse_finale",
)

OCKHAM_COUNT_FIELDS: tuple[str, ...] = (
    "ok_furt_rive_piege",
    "ok_furt_rive_sabotage",
    "ok_furt_rive_piege_lost",
    "ok_furt_rive_sabotage_lost",
    "ok_furt_orphan_pawns",
    "ok_furt_failed_binomes",
    "ok_furt_multi_rive_turns",
    "ok_pieges_placed",
    "ok_pieges_triggered",
    "ok_pieges_unused_end",
    "ok_pont_routier_jumps",
    "ok_routes_created",
    "ok_repli_bordure",
    "ok_repli_coeur_exception",
    "ok_retrait_definitif_machine",
    "ok_abatteuse_ratissage_0_arbre",
    "ok_contact_nid_renvois",
    "ok_contact_nid_insectes_perdus",
    "ok_penurie_cartes_machine",
    "ok_charge_activations",
    "ok_charge_zero_gain",
    "ok_charge_zero_gain_parried",
    "ok_charge_zero_gain_barren",
    "ok_ratissage_entries_6_3",
    "ok_ratissage_activations",
    "ok_sabotage_acquired",
    "ok_sabotage_unrevealed_end",
    "ok_mig_moves",
    "ok_mig_wasted_end",
    "ok_bugs_unused_end",
    "ok_colonie_unused_end",
    "ok_insectes_foret_unused_end",
    "ok_bouclier_saves",
    "ok_gardien_return_lisiere",
    "ok_gardien_face2_upgrades",
    "ok_cascade_case4_openings",
    "ok_cascade_second_pass_sweeps",
    "ok_tour8_blocked_sommeil",
    "ok_tour8_blocked_eveil",
    "ok_liberation_batisseur_3j",
    "ok_def1_global_fallback",
    "ok_impasse_totale",
)

DILEMMA_CHOICE_FIELDS: tuple[str, ...] = (
    "dil_bug_passer",
    "dil_bug_minus",
    "dil_bug_plus",
    "dil_mig_stay",
    "dil_mig_foret",
    "dil_mig_bug",
    "dil_mig_colonie",
    "dil_def1_foret",
    "dil_def1_lisiere",
    "dil_def1_furtivite",
    "dil_def1_reve",
    "dil_def2_foret",
    "dil_def2_lisiere",
    "dil_def2_furtivite",
    "dil_def2_reve",
    "dil_def2_gardien",
    "dil_step2_turns_with_move",
    "dil_step2_turns_zero_move",
    "dil_ordre_constr_3_1",
    "dil_ordre_nid_4_2",
    "dil_ordre_att_5_1",
    "dil_ordre_rat_5_2",
    "dil_gardien_c1",
    "dil_gardien_c2",
    "dil_gardien_c3",
    "dil_gardien_c4",
    "dil_gardien_c5",
    "dil_gardien_c6",
)

REVEIL_ANATOMY_FIELDS: tuple[str, ...] = (
    "rs_count",
    "rs_tour",
    "rs_ratio_arbres_bp",
    "rs_t1",
    "rs_t2",
    "rs_t3",
    "rs_t4",
    "rs_t5",
    "rs_t6",
    "rs_t7",
    "rs_t8",
    "rs_def_gardien",
    "rs_def_parade",
    "rs_def_resonance",
    "rs_def_other_cases",
    "rs_distinct_gardiens_bet",
    "rs_def_reve",
    "rs_def1_foret",
    "rs_def2_foret",
    "rs_def_furtivite",
    "rs_def_lisiere",
    "rs_cards_sabotage",
    "rs_cards_none",
    "rs_cards_machine",
    "rs_cancelled_reve",
    "rs_bound_tactique",
    "rs_ratissage_active",
    "rs_machines_retired",
    "rs_machines_attacked",
    "rs_reves_on_track",
    "rs_reves_opened",
    "rs_trig1_lit",
    "rs_trig2_lit",
    "rs_trig3_lit",
    "rs_trig4_lit",
    "rs_trig5_lit",
    "rs_trig6_lit",
    "rs_sabotage_in_deck",
    "rs_strikes",
    "rs_pre_insects",
    "rs_pre_pieges",
    "rs_insects_spent",
    "rs_pieges_triggered",
    "rs_cat_zero_strikes",
    "rs_cat_piege",
    "rs_cat_insects_no_piege",
    "rs_cat_pure_def_or_empty",
    "rf_count",
    "rf_tour",
    "rf_def_gardien",
    "rf_def_parade",
    "rf_def_resonance",
    "rf_def_other_cases",
    "rf_distinct_gardiens_bet",
    "rf_def_reve",
    "rf_def1_foret",
    "rf_def2_foret",
    "rf_cards_sabotage",
    "rf_cancelled_reve",
    "rf_bound_tactique",
    "rf_ratissage_active",
    "rf_machines_attacked",
    "rf_strikes",
    "rf_insects_spent",
    "rf_pieges_triggered",
    "rf_reves_on_track",
    "rf_reves_opened",
    "rf_trig1_lit",
    "rf_trig2_lit",
    "rf_trig3_lit",
    "rf_trig4_lit",
    "rf_trig5_lit",
    "rf_trig6_lit",
    "rf_sabotage_in_deck",
)


def _bit_count_u8(val: int) -> int:
    c = 0
    v = val & 0xFF
    while v:
        v &= v - 1
        c += 1
    return c


def count_active_transient_modifiers(state: GameState) -> int:
    """Compte les TransientModifier actifs non portés par un jeton physique du plateau."""
    n = state.cfg.n_players
    p_max = state.cfg.p_max
    active = 0

    if state.get_global_mod_seuil_turn() != 0:
        active += 1

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if state.get_machine_seuil_mod_turn(r, mt) != 0:
                active += 1
        for p in range(1, p_max + 1):
            if state.get_parcel_seuil_mod_turn(r, p) != 0:
                active += 1
            flags = state.get_parcel_flags_turn(r, p)
            if flags:
                active += _bit_count_u8(flags)

    # Verrous 1/tour et drapeaux transitoires d'effets mémorisés sans jeton physique (ex: G6 A avant 3.2)
    for lock_idx in range(64):
        if state.has_used_once_per_turn(lock_idx):
            active += 1

    return active


def compute_physical_table_state_hash(state: GameState) -> str:
    """Calcule l'empreinte SHA-256 canonique de l'état physique visible sur la table (`M11.1`).

    Ne lit exclusivement que des composantes matérialisées par un jeton, pion, dé, tuile ou marqueur
    physique du jeu édité (aucun tampon caché ni ordre du sac opaque).
    """
    cfg = state.cfg
    n = cfg.n_players
    p_max = cfg.p_max
    parts: list[str] = [
        (
            f"T{state.tour}:S{state.step}:C{state.coordonnateur}:PO{int(state.paravents_ouverts)}:"
            f"MT{int(state.tour_marker_tilted)}:PEV{int(state.post_early_victory)}"
        ),
        (
            f"BAG:{state.sabotage_deck_count}:{state.sabotage_pending_count}:"
            f"{state.ecaille_deck_count}:{state.ecaille_pending_count}:"
            f"DEP:{state.depot_sabotage_stock}:{state.depot_insects}:{state.get_depot_total_occupancy()}"
        ),
        (
            f"ACC:{state.get_croc_parcel()}:{state.get_duel_state()}:{state.get_vigie_signal()}:"
            f"{state.get_humain_chaman_archetype(0)}:{state.get_humain_chaman_archetype(1)}"
        ),
    ]
    for r in range(n):
        for p in range(1, p_max + 1):
            parts.append(
                f"F{r}.{p}:{state.get_parcel_arbres(r, p)}:{state.get_parcel_souches(r, p)}:"
                f"{state.get_parcel_insectes(r, p)}:{state.get_parcel_piege(r, p)}:"
                f"{state.get_parcel_defenseurs(r, p)}:{int(state.is_route_forestiere(r, p))}"
            )
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos_m, st_m, _ = state.get_machine_pos_status(r, mt)
            rg_m, bl_m = state.get_machine_tokens(r, mt)
            parts.append(
                f"M{r}.{mt}:{pos_m}:{st_m}:{rg_m}:{bl_m}:"
                f"{int(state.has_machine_alteration(r, mt))}:"
                f"{int(state.is_machine_etouffee_this_turn(r, mt))}"
            )
    if cfg.mode >= 2:
        for sl in range(2 * n):
            st_l, nb_l = state.get_lisiere_tile_state(sl)
            parts.append(f"L{sl}:{st_l}:{nb_l}:{int(state.is_slot_rooted(sl))}")
        for c_num in range(1, TRACK_LEN + 1):
            g_num, g_tilt = state.get_gardien_at_case(c_num)
            parts.append(
                f"K{c_num}:{g_num}:{int(g_tilt)}:{state.get_tactique_at_rank(c_num - 1)}:"
                f"{state.get_bugs_at_case(c_num)}"
            )
        for nid_num in range(1, 6):
            parts.append(f"N{nid_num}:{state.get_nid_position(nid_num)}")
    for s in range(n):
        parts.append(
            f"D{s}:{state.get_player_def_loc_raw(s, 0)}:{int(state.is_defender_couche(s, 0))}:"
            f"{state.get_player_def_loc_raw(s, 1)}:{int(state.is_defender_couche(s, 1))}:"
            f"{int(state.is_player_def2_definitif(s))}"
        )
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def audit_physical_table_state(state: GameState) -> int:
    """Vérifie à une frontière de tour (`2.1` ou `6.3`) l'absence totale d'état caché hors table (`M11.1`).

    Retourne le nombre d'anomalies détectées (`0` = conformité physique 100 %).
    """
    return count_active_transient_modifiers(state)


@dataclass(frozen=True, slots=True)
class V74TelemetrySummary:
    """Synthèse immuable des nouveaux capteurs du Référentiel consolidé v7.4 (`I1..I11`)."""

    table_audit_checks: int
    table_audit_violations: int
    phys_ops_by_turn: tuple[int, ...]
    op_duo_1p1: int
    op_solo_2p0: int
    parries_multi_peuple: int
    parries_parcel_total: int
    def2_international: int
    def2_foret_allied_ray: int
    def2_foret_total: int
    def2_total_placed: int
    orphan_1_2_total: int
    tile_constructions: tuple[tuple[str, int], ...]
    tile_rooted_counts: tuple[tuple[str, int], ...]
    tile_springboard_counts: tuple[tuple[str, int], ...]
    repousse_printed_cap_total: int
    clock_icon_turns_lit: tuple[int, ...]
    clock_turns_observed: int
    causal_combos: int
    blank_tile_activations: int
    active_turns_act1: int
    active_turns_act2: int
    raw_pressure_act1: float
    raw_pressure_act2: float
    strike_seuil_sum_act1: float
    strike_seuil_cnt_act1: int
    strike_seuil_sum_act2: float
    strike_seuil_cnt_act2: int
    razor_margin_strikes: int
    evaluated_parcel_strikes: int
    unpredictable_0b_cuts: int
    second_strike_couche_exposures: int
    routes_end_total: int
    routes_p5_end: int
    simultaneous_sommeil_eveil: int
    eveil_quota_turns: int
    eveil_zero_breach_given_quota_turns: int
    reve_slides_total: int
    reve_turns_on_track: int
    reves_reached_rank1_count: int
    trees_end_t4: int
    t4_observed: bool


@runtime_checkable
class TelemetryProtocol(Protocol):
    """Protocole structurel formel pour l'instrumentation télémétrique du noyau et des bots."""

    def record_physical_ops(self, state: GameState, count: int) -> None: ...
    def record_player_decision(self, state: GameState, seat: int) -> None: ...
    def record_tile_activation(self, slot_id: str, count: int = 1) -> None: ...
    def on_step_transition(self, state: GameState, prev_step: int, next_step: int) -> None: ...
    def on_step2_def1_placed(self, target_kind: str) -> None: ...
    def on_step2_revision_moved(self) -> None: ...
    def on_step2_locked_summary(self, state: GameState) -> None: ...
    def on_end_turn(self, state: GameState, *, game_over: bool) -> None: ...
    def on_game_over_ratio(self, state: GameState, *, cause: str, ratio_arbres: float) -> None: ...
    def summary(self) -> TelemetrySummary: ...


class TelemetrySummary(NamedTuple):
    """Synthèse par partie des capteurs cognitifs, d'attribution défensive et du Rasoir d'Ockham."""

    mem_debt_score: int
    law_stack_mean: float
    law_stack_max: int
    fiddliness_ratio: float
    cascade_sweeps: int
    mid_combat_interrupts: int
    gardiens_opened_total: int
    interrupt_windows_count: int
    gardiens_per_window_mean: float
    total_physical_ops: int
    total_player_decisions: int
    turns_measured: int
    reveil_attempts: int = 0
    reveil_failures: int = 0
    gardien_bets_won: int = 0
    gardien_bets_lost: int = 0
    bouclier_lisiere_saves: int = 0
    reves_activated: int = 0
    machines_cancelled_by_reve: int = 0
    machines_bypassed_inactive_reve: int = 0
    # Comptabilité d'attribution défensive (da_*)
    da_parade_classique: int = 0
    da_piege: int = 0
    da_parade_avec_insectes: int = 0
    da_reve_annulation: int = 0
    da_sabotage_revele: int = 0
    da_insecte_bug_deviation: int = 0
    da_arbres_repousse_finale: int = 0
    # Compteurs spécifiques cœur v6.1
    power_tokens_end_act1: int = 0
    act1_reached: int = 0
    power_tokens_end_game: int = 0
    charge_gains: int = 0
    charge_gains_act1: int = 0
    charge_gains_act2: int = 0
    furtivite_1_rive_turns: int = 0
    # Instrumentation Rasoir d'Ockham (ok_*)
    ok_furt_rive_piege: int = 0
    ok_furt_rive_sabotage: int = 0
    ok_furt_rive_piege_lost: int = 0
    ok_furt_rive_sabotage_lost: int = 0
    ok_furt_orphan_pawns: int = 0
    ok_furt_failed_binomes: int = 0
    ok_furt_multi_rive_turns: int = 0
    ok_pieges_placed: int = 0
    ok_pieges_triggered: int = 0
    ok_pieges_unused_end: int = 0
    ok_pont_routier_jumps: int = 0
    ok_routes_created: int = 0
    ok_repli_bordure: int = 0
    ok_repli_coeur_exception: int = 0
    ok_retrait_definitif_machine: int = 0
    ok_abatteuse_ratissage_0_arbre: int = 0
    ok_contact_nid_renvois: int = 0
    ok_contact_nid_insectes_perdus: int = 0
    ok_penurie_cartes_machine: int = 0
    ok_charge_activations: int = 0
    ok_charge_zero_gain: int = 0
    ok_charge_zero_gain_parried: int = 0
    ok_charge_zero_gain_barren: int = 0
    ok_ratissage_entries_6_3: int = 0
    ok_ratissage_activations: int = 0
    ok_sabotage_acquired: int = 0
    ok_sabotage_unrevealed_end: int = 0
    ok_mig_moves: int = 0
    ok_mig_wasted_end: int = 0
    ok_bugs_unused_end: int = 0
    ok_colonie_unused_end: int = 0
    ok_insectes_foret_unused_end: int = 0
    ok_bouclier_saves: int = 0
    ok_gardien_return_lisiere: int = 0
    ok_gardien_face2_upgrades: int = 0
    ok_cascade_case4_openings: int = 0
    ok_cascade_second_pass_sweeps: int = 0
    ok_tour8_blocked_sommeil: int = 0
    ok_tour8_blocked_eveil: int = 0
    ok_liberation_batisseur_3j: int = 0
    ok_def1_global_fallback: int = 0
    ok_impasse_totale: int = 0
    # Distributions de choix pour détection des faux dilemmes (dil_*)
    dil_bug_passer: int = 0
    dil_bug_minus: int = 0
    dil_bug_plus: int = 0
    dil_mig_stay: int = 0
    dil_mig_foret: int = 0
    dil_mig_bug: int = 0
    dil_mig_colonie: int = 0
    dil_def1_foret: int = 0
    dil_def1_lisiere: int = 0
    dil_def1_furtivite: int = 0
    dil_def1_reve: int = 0
    dil_def2_foret: int = 0
    dil_def2_lisiere: int = 0
    dil_def2_furtivite: int = 0
    dil_def2_reve: int = 0
    dil_def2_gardien: int = 0
    dil_step2_turns_with_move: int = 0
    dil_step2_turns_zero_move: int = 0
    dil_ordre_constr_3_1: int = 0
    dil_ordre_nid_4_2: int = 0
    dil_ordre_att_5_1: int = 0
    dil_ordre_rat_5_2: int = 0
    dil_gardien_c1: int = 0
    dil_gardien_c2: int = 0
    dil_gardien_c3: int = 0
    dil_gardien_c4: int = 0
    dil_gardien_c5: int = 0
    dil_gardien_c6: int = 0
    # Anatomie diagnostique des tours d'Éveil réussi (rs_*)
    rs_count: int = 0
    rs_tour: int = 0
    rs_ratio_arbres_bp: int = 0
    rs_t1: int = 0
    rs_t2: int = 0
    rs_t3: int = 0
    rs_t4: int = 0
    rs_t5: int = 0
    rs_t6: int = 0
    rs_t7: int = 0
    rs_t8: int = 0
    rs_def_gardien: int = 0
    rs_def_parade: int = 0
    rs_def_resonance: int = 0
    rs_def_other_cases: int = 0
    rs_distinct_gardiens_bet: int = 0
    rs_def_reve: int = 0
    rs_def1_foret: int = 0
    rs_def2_foret: int = 0
    rs_def_furtivite: int = 0
    rs_def_lisiere: int = 0
    rs_cards_sabotage: int = 0
    rs_cards_none: int = 0
    rs_cards_machine: int = 0
    rs_cancelled_reve: int = 0
    rs_bound_tactique: int = 0
    rs_ratissage_active: int = 0
    rs_machines_retired: int = 0
    rs_machines_attacked: int = 0
    rs_reves_on_track: int = 0
    rs_reves_opened: int = 0
    rs_trig1_lit: int = 0
    rs_trig2_lit: int = 0
    rs_trig3_lit: int = 0
    rs_trig4_lit: int = 0
    rs_trig5_lit: int = 0
    rs_trig6_lit: int = 0
    rs_sabotage_in_deck: int = 0
    rs_strikes: int = 0
    rs_pre_insects: int = 0
    rs_pre_pieges: int = 0
    rs_insects_spent: int = 0
    rs_pieges_triggered: int = 0
    rs_cat_zero_strikes: int = 0
    rs_cat_piege: int = 0
    rs_cat_insects_no_piege: int = 0
    rs_cat_pure_def_or_empty: int = 0
    # Anatomie comparative des tentatives d'Éveil échouées (rf_*)
    rf_count: int = 0
    rf_tour: int = 0
    rf_def_gardien: int = 0
    rf_def_parade: int = 0
    rf_def_resonance: int = 0
    rf_def_other_cases: int = 0
    rf_distinct_gardiens_bet: int = 0
    rf_def_reve: int = 0
    rf_def1_foret: int = 0
    rf_def2_foret: int = 0
    rf_cards_sabotage: int = 0
    rf_cancelled_reve: int = 0
    rf_bound_tactique: int = 0
    rf_ratissage_active: int = 0
    rf_machines_attacked: int = 0
    rf_strikes: int = 0
    rf_insects_spent: int = 0
    rf_pieges_triggered: int = 0
    rf_reves_on_track: int = 0
    rf_reves_opened: int = 0
    rf_trig1_lit: int = 0
    rf_trig2_lit: int = 0
    rf_trig3_lit: int = 0
    rf_trig4_lit: int = 0
    rf_trig5_lit: int = 0
    rf_trig6_lit: int = 0
    rf_sabotage_in_deck: int = 0
    tile_activations: tuple[tuple[str, int], ...] = ()


@dataclass(slots=True)
class TelemetryTracker:
    """Collecteur optionnel sans état global mutable mesurant la charge cognitive et le Rasoir d'Ockham."""

    mem_debt_score: int = 0
    strike_count: int = 0
    strike_law_sum: int = 0
    law_stack_max: int = 0
    turn_physical_ops: int = 0
    turn_player_decisions: int = 0
    total_physical_ops: int = 0
    total_player_decisions: int = 0
    sum_turn_fiddliness: float = 0.0
    turns_measured: int = 0
    cascade_sweeps: int = 0
    mid_combat_interrupts: int = 0
    gardiens_opened_total: int = 0
    interrupt_windows_count: int = 0
    reveil_attempts: int = 0
    reveil_failures: int = 0
    gardien_bets_won: int = 0
    gardien_bets_lost: int = 0
    bouclier_lisiere_saves: int = 0
    reves_activated: int = 0
    machines_cancelled_by_reve: int = 0
    machines_bypassed_inactive_reve: int = 0
    da_parade_classique: int = 0
    da_piege: int = 0
    da_parade_avec_insectes: int = 0
    da_reve_annulation: int = 0
    da_sabotage_revele: int = 0
    da_insecte_bug_deviation: int = 0
    da_arbres_repousse_finale: int = 0
    # Compteurs spécifiques cœur v6.1
    power_tokens_end_act1: int = 0
    act1_reached: int = 0
    power_tokens_end_game: int = 0
    charge_gains: int = 0
    charge_gains_act1: int = 0
    charge_gains_act2: int = 0
    furtivite_1_rive_turns: int = 0
    _turn_furt_total_rives_exec: int = 0
    _turn_step2_moved: bool = False
    _turn_closed: bool = False
    # Instrumentation Rasoir d'Ockham (ok_*)
    ok_furt_rive_piege: int = 0
    ok_furt_rive_sabotage: int = 0
    ok_furt_rive_piege_lost: int = 0
    ok_furt_rive_sabotage_lost: int = 0
    ok_furt_orphan_pawns: int = 0
    ok_furt_failed_binomes: int = 0
    ok_furt_multi_rive_turns: int = 0
    ok_pieges_placed: int = 0
    ok_pieges_triggered: int = 0
    ok_pieges_unused_end: int = 0
    ok_pont_routier_jumps: int = 0
    ok_routes_created: int = 0
    ok_repli_bordure: int = 0
    ok_repli_coeur_exception: int = 0
    ok_retrait_definitif_machine: int = 0
    ok_abatteuse_ratissage_0_arbre: int = 0
    ok_contact_nid_renvois: int = 0
    ok_contact_nid_insectes_perdus: int = 0
    ok_penurie_cartes_machine: int = 0
    ok_charge_activations: int = 0
    ok_charge_zero_gain: int = 0
    ok_charge_zero_gain_parried: int = 0
    ok_charge_zero_gain_barren: int = 0
    ok_ratissage_entries_6_3: int = 0
    ok_ratissage_activations: int = 0
    ok_sabotage_acquired: int = 0
    ok_sabotage_unrevealed_end: int = 0
    ok_mig_moves: int = 0
    ok_mig_wasted_end: int = 0
    ok_bugs_unused_end: int = 0
    ok_colonie_unused_end: int = 0
    ok_insectes_foret_unused_end: int = 0
    ok_bouclier_saves: int = 0
    ok_gardien_return_lisiere: int = 0
    ok_gardien_face2_upgrades: int = 0
    ok_cascade_case4_openings: int = 0
    ok_cascade_second_pass_sweeps: int = 0
    ok_tour8_blocked_sommeil: int = 0
    ok_tour8_blocked_eveil: int = 0
    ok_liberation_batisseur_3j: int = 0
    ok_def1_global_fallback: int = 0
    ok_impasse_totale: int = 0
    # Distributions de choix pour détection des faux dilemmes (dil_*)
    dil_bug_passer: int = 0
    dil_bug_minus: int = 0
    dil_bug_plus: int = 0
    dil_mig_stay: int = 0
    dil_mig_foret: int = 0
    dil_mig_bug: int = 0
    dil_mig_colonie: int = 0
    dil_def1_foret: int = 0
    dil_def1_lisiere: int = 0
    dil_def1_furtivite: int = 0
    dil_def1_reve: int = 0
    dil_def2_foret: int = 0
    dil_def2_lisiere: int = 0
    dil_def2_furtivite: int = 0
    dil_def2_reve: int = 0
    dil_def2_gardien: int = 0
    dil_step2_turns_with_move: int = 0
    dil_step2_turns_zero_move: int = 0
    dil_ordre_constr_3_1: int = 0
    dil_ordre_nid_4_2: int = 0
    dil_ordre_att_5_1: int = 0
    dil_ordre_rat_5_2: int = 0
    dil_gardien_c1: int = 0
    dil_gardien_c2: int = 0
    dil_gardien_c3: int = 0
    dil_gardien_c4: int = 0
    dil_gardien_c5: int = 0
    dil_gardien_c6: int = 0
    # État transitoire du tour courant pour l'anatomie de l'Éveil
    _turn_strikes: int = 0
    _turn_reves_opened: int = 0
    _turn_trig_lit_mask: int = 0
    _turn_reveil_active: bool = False
    _turn_def_snap: tuple[int, int, int, int, int, int, int, int, int, int, int] | None = None
    _turn_pre5_snap: tuple[int, ...] | None = None
    # Accumulateurs Éveils réussis (rs_*)
    rs_count: int = 0
    rs_tour: int = 0
    rs_ratio_arbres_bp: int = 0
    rs_t1: int = 0
    rs_t2: int = 0
    rs_t3: int = 0
    rs_t4: int = 0
    rs_t5: int = 0
    rs_t6: int = 0
    rs_t7: int = 0
    rs_t8: int = 0
    rs_def_gardien: int = 0
    rs_def_parade: int = 0
    rs_def_resonance: int = 0
    rs_def_other_cases: int = 0
    rs_distinct_gardiens_bet: int = 0
    rs_def_reve: int = 0
    rs_def1_foret: int = 0
    rs_def2_foret: int = 0
    rs_def_furtivite: int = 0
    rs_def_lisiere: int = 0
    rs_cards_sabotage: int = 0
    rs_cards_none: int = 0
    rs_cards_machine: int = 0
    rs_cancelled_reve: int = 0
    rs_bound_tactique: int = 0
    rs_ratissage_active: int = 0
    rs_machines_retired: int = 0
    rs_machines_attacked: int = 0
    rs_reves_on_track: int = 0
    rs_reves_opened: int = 0
    rs_trig1_lit: int = 0
    rs_trig2_lit: int = 0
    rs_trig3_lit: int = 0
    rs_trig4_lit: int = 0
    rs_trig5_lit: int = 0
    rs_trig6_lit: int = 0
    rs_sabotage_in_deck: int = 0
    rs_strikes: int = 0
    rs_pre_insects: int = 0
    rs_pre_pieges: int = 0
    rs_insects_spent: int = 0
    rs_pieges_triggered: int = 0
    rs_cat_zero_strikes: int = 0
    rs_cat_piege: int = 0
    rs_cat_insects_no_piege: int = 0
    rs_cat_pure_def_or_empty: int = 0
    # Accumulateurs tentatives d'Éveil échouées (rf_*)
    rf_count: int = 0
    rf_tour: int = 0
    rf_def_gardien: int = 0
    rf_def_parade: int = 0
    rf_def_resonance: int = 0
    rf_def_other_cases: int = 0
    rf_distinct_gardiens_bet: int = 0
    rf_def_reve: int = 0
    rf_def1_foret: int = 0
    rf_def2_foret: int = 0
    rf_cards_sabotage: int = 0
    rf_cancelled_reve: int = 0
    rf_bound_tactique: int = 0
    rf_ratissage_active: int = 0
    rf_machines_attacked: int = 0
    rf_strikes: int = 0
    rf_insects_spent: int = 0
    rf_pieges_triggered: int = 0
    rf_reves_on_track: int = 0
    rf_reves_opened: int = 0
    rf_trig1_lit: int = 0
    rf_trig2_lit: int = 0
    rf_trig3_lit: int = 0
    rf_trig4_lit: int = 0
    rf_trig5_lit: int = 0
    rf_trig6_lit: int = 0
    rf_sabotage_in_deck: int = 0
    # Compteurs exacts d'activations réelles par emplacement (32 slots Mode 4 / socle)
    tile_activations: dict[str, int] = field(default_factory=dict)
    _turn_gardiens_seen_mask: int = 0
    _turn_reves_seen_mask: int = 0
    # Diagnostics comparatifs v6.5 / v7.0 (lecture seule, sans effet sur TelemetrySummary)
    arbres_end_act1: int = 0
    ratio_arbres_end_act1: float = 0.0
    blue_tokens_end_act1: int = 0
    blue_tokens_end_game: int = 0
    arbres_communs_fin: int = 0
    ratio_arbres_communs: float = 0.0
    void_strikes: int = 0
    abatteuse_zero_tree_strikes: int = 0
    total_machine_activations: int = 0
    depot_activations: int = 0
    piege_accalmie_placed: int = 0
    route_guard_blocks: int = 0
    dil_def1_depot: int = 0
    dil_def2_depot: int = 0
    duel_blocks_leave: int = 0
    duel_blocks_enter: int = 0
    bourbier_blocks: int = 0
    r7_turns_at_rank1: int = 0
    r7_rank1_reversals: int = 0
    r7_other_reversals: int = 0
    first_ratissage_tour: int = 0
    edited_horizon: EditedHorizonSnapshot | None = None
    # Diagnostics v7.2 : rappels payants en Repousse (1/2 orphelins & 2/2 complétés par tour) et érosion brute Acte 2
    trees_cut_act1: int = 0
    trees_cut_act2: int = 0
    repousse_recall_completed: int = 0
    repousse_recall_orphans: int = 0
    repousse_recall_gardiens: int = 0
    repousse_recall_reves: int = 0
    repousse_recall_nids: int = 0
    repousse_recall_reve_collisions: int = 0
    repousse_recall_completed_by_turn: list[int] = field(default_factory=lambda: [0] * 8)
    repousse_recall_orphans_by_turn: list[int] = field(default_factory=lambda: [0] * 8)
    # Diagnostics v7.3 : Le Patron (Visite ciblée Cas A / Inspection générale Cas B / Oiseau / Démontages) & Fenêtres post-exploit
    patron_case_a_total: int = 0
    patron_case_a_ext0: int = 0
    patron_case_a_ext1: int = 0
    patron_case_a_ext2: int = 0
    patron_case_a_by_turn: list[int] = field(default_factory=lambda: [0] * 8)
    patron_case_b_total: int = 0
    patron_case_b_by_turn: list[int] = field(default_factory=lambda: [0] * 8)
    patron_oiseau_seen: int = 0
    patron_oiseau_kept: int = 0
    patron_oiseau_returned: int = 0
    patron_dismantled_total: int = 0
    patron_dismantled_act1: int = 0
    patron_dismantled_act2: int = 0
    patron_dismantled_gardiens: int = 0
    patron_dismantled_reves: int = 0
    patron_dismantled_nids: int = 0
    patron_dismantled_by_turn: list[int] = field(default_factory=lambda: [0] * 8)
    patron_sommeil_alignments_broken: int = 0
    patron_head_reves_dismantled: int = 0
    # Diagnostics v7.4 : marche des Rêves vers le rang 1, stationnement Sommeil & efficacité Essaim
    repousse_recall_reves_rank1: int = 0
    patron_rank1_reves_dismantled: int = 0
    sommeil_rank1_waiting_turns: int = 0
    g13_depot_uses: int = 0
    g13_parcel_uses: int = 0
    nid_deploy_bug: int = 0
    nid_deploy_foret: int = 0
    # Suivi passif des fenêtres sur T_exploit + 1 .. T8 en mode continuation sans biais
    post_exploit_turns_observed: int = 0
    post_exploit_sommeil_turns_held: int = 0
    post_exploit_eveil_turns_held: int = 0
    post_exploit_same_cause_turns_held: int = 0
    post_exploit_same_cause_held_next_turn: bool = False
    post_exploit_same_cause_unbroken_to_t8: bool = False
    post_exploit_same_cause_broke_once: bool = False
    post_exploit_same_cause_reappeared: bool = False
    post_exploit_any_window_broke_once: bool = False
    post_exploit_any_window_reappeared: bool = False
    # Capteurs consolidés du Référentiel v7.4 (I1..I11, 0 modification du noyau scellé)
    _active_cfg: GameConfig | None = None
    v74_table_audit_checks: int = 0
    v74_table_audit_violations: int = 0
    v74_phys_ops_by_turn: list[int] = field(default_factory=list)
    v74_op_duo_1p1: int = 0
    v74_op_solo_2p0: int = 0
    v74_parries_multi_peuple: int = 0
    v74_parries_parcel_total: int = 0
    v74_def2_international: int = 0
    v74_def2_foret_allied_ray: int = 0
    v74_def2_foret_total: int = 0
    v74_def2_total_placed: int = 0
    v74_orphan_1_2_total: int = 0
    tile_constructions: dict[str, int] = field(default_factory=dict)
    tile_rooted_counts: dict[str, int] = field(default_factory=dict)
    tile_springboard_counts: dict[str, int] = field(default_factory=dict)
    v74_repousse_printed_cap_total: int = 0
    v74_clock_icon_turns_lit: list[int] = field(default_factory=lambda: [0] * 6)
    v74_clock_turns_observed: int = 0
    v74_causal_combos: int = 0
    v74_blank_tile_activations: int = 0
    v74_active_turns_act1: int = 0
    v74_active_turns_act2: int = 0
    v74_raw_pressure_act1: float = 0.0
    v74_raw_pressure_act2: float = 0.0
    v74_strike_seuil_sum_act1: float = 0.0
    v74_strike_seuil_cnt_act1: int = 0
    v74_strike_seuil_sum_act2: float = 0.0
    v74_strike_seuil_cnt_act2: int = 0
    v74_razor_margin_strikes: int = 0
    v74_evaluated_parcel_strikes: int = 0
    v74_unpredictable_0b_cuts: int = 0
    v74_second_strike_couche_exposures: int = 0
    v74_routes_end_total: int = 0
    v74_routes_p5_end: int = 0
    v74_simultaneous_sommeil_eveil: int = 0
    v74_eveil_quota_turns: int = 0
    v74_eveil_zero_breach_given_quota_turns: int = 0
    v74_reve_slides_total: int = 0
    v74_reve_turns_on_track: int = 0
    v74_reves_reached_rank1_mask: int = 0
    v74_trees_end_t4: int = 0
    v74_t4_observed: bool = False
    _v74_rooted_seen_mask: int = 0
    _turn_pre31_lisiere: tuple[int, ...] = ()
    _turn_parcel_seat_masks: tuple[int, ...] = ()
    _turn_standing_defs_pre5: tuple[tuple[int, int, int, int], ...] = ()
    _turn_pre5_trees: int = 0
    _turn_reve_ranks_start: tuple[tuple[int, int], ...] = ()

    def _record_newly_rooted_tile(self, tid: str, slot_idx: int) -> None:
        bit = 1 << slot_idx
        if self._v74_rooted_seen_mask & bit:
            return
        self._v74_rooted_seen_mask |= bit
        self.tile_rooted_counts[tid] = self.tile_rooted_counts.get(tid, 0) + 1
        if self.tile_activations.get(tid, 0) == 0:
            self.tile_springboard_counts[tid] = self.tile_springboard_counts.get(tid, 0) + 1
        spec = TILE_REPOUSSE_SPEC.get(tid)
        if spec is not None:
            motif = spec[0]
            self.v74_repousse_printed_cap_total += 1 if motif == "[1]" else 2

    def on_patron_oiseau_choice(self, *, kept: bool, tour: int) -> None:
        """Enregistre le choix de l'Oiseau lorsqu'il consulte Le Patron parmi ses 2 jetons."""
        _ = tour
        self.patron_oiseau_seen += 1
        if kept:
            self.patron_oiseau_kept += 1
        else:
            self.patron_oiseau_returned += 1

    def on_patron_revealed_case_a(
        self, seat_p: int, *, extracted_count: int, tour: int
    ) -> None:
        """Enregistre une Visite ciblée du Patron (Cas A : 0, 1 ou 2 machines extraites du sac)."""
        _ = seat_p
        self.patron_case_a_total += 1
        if extracted_count <= 0:
            self.patron_case_a_ext0 += 1
        elif extracted_count == 1:
            self.patron_case_a_ext1 += 1
        else:
            self.patron_case_a_ext2 += 1
        if 1 <= tour <= 8:
            self.patron_case_a_by_turn[tour - 1] += 1

    def on_patron_revealed_case_b(self, *, tour: int) -> None:
        """Enregistre une Inspection générale surprise du Patron (Cas B sur pioche d'ouverture)."""
        self.patron_case_b_total += 1
        if 1 <= tour <= 8:
            self.patron_case_b_by_turn[tour - 1] += 1

    def on_patron_tile_dismantled(
        self,
        slot_id: str,
        famille: str,
        tour: int,
        *,
        broke_head_reve: bool = False,
        was_rank_1: bool = False,
    ) -> None:
        """Enregistre le démontage d'une tuile active par Le Patron."""
        _ = slot_id
        self.patron_dismantled_total += 1
        if tour <= 4:
            self.patron_dismantled_act1 += 1
        else:
            self.patron_dismantled_act2 += 1
        if 1 <= tour <= 8:
            self.patron_dismantled_by_turn[tour - 1] += 1
        if famille == "GARDIEN":
            self.patron_dismantled_gardiens += 1
        elif famille == "REVE":
            self.patron_dismantled_reves += 1
            if was_rank_1:
                self.patron_rank1_reves_dismantled += 1
        elif famille == "CROISSANCE":
            self.patron_dismantled_nids += 1
        if broke_head_reve:
            self.patron_head_reves_dismantled += 1

    def on_patron_sommeil_broken(self, tour: int) -> None:
        """Enregistre la rupture d'un alignement complet de Sommeil par démontage d'un Rêve."""
        _ = tour
        self.patron_sommeil_alignments_broken += 1

    def on_sommeil_rank1_waiting_turn(self, tour: int) -> None:
        """Enregistre un tour où un Rêve au rang 1 pouvait compléter le quota Sommeil mais n'a pas été rappelé."""
        _ = tour
        self.sommeil_rank1_waiting_turns += 1

    def on_g13_choice(self, *, is_depot: bool) -> None:
        """Enregistre un choix de G13 Le Singe-Capucin (Campement vs parcelle)."""
        if is_depot:
            self.g13_depot_uses += 1
        else:
            self.g13_parcel_uses += 1

    def on_nid_deploy(self, *, is_bug: bool) -> None:
        """Enregistre le déploiement d'un Insecte produit en 4.2 (La fumée du cigare vs forêt)."""
        if is_bug:
            self.nid_deploy_bug += 1
        else:
            self.nid_deploy_foret += 1

    def on_post_exploit_turn_end(
        self,
        _state: GameState,
        *,
        tour: int,
        som_met: bool,
        ev_met: bool,
    ) -> None:
        """Observe passivement en fin d'attaques des tours `T > T_exploit` si les fenêtres tiennent ou se rouvrent."""
        _ = tour
        if self.edited_horizon is None or not self.edited_horizon.had_early_victory:
            return
        if self.post_exploit_turns_observed == 0:
            self.post_exploit_same_cause_unbroken_to_t8 = True
        self.post_exploit_turns_observed += 1
        if som_met:
            self.post_exploit_sommeil_turns_held += 1
        if ev_met:
            self.post_exploit_eveil_turns_held += 1

        same_met = som_met if self.edited_horizon.cause_fin == "REVE_RANG_1" else ev_met
        any_met = som_met or ev_met
        if self.post_exploit_turns_observed == 1:
            self.post_exploit_same_cause_held_next_turn = same_met
        if same_met:
            self.post_exploit_same_cause_turns_held += 1
            if self.post_exploit_same_cause_broke_once:
                self.post_exploit_same_cause_reappeared = True
        else:
            self.post_exploit_same_cause_unbroken_to_t8 = False
            self.post_exploit_same_cause_broke_once = True

        if any_met:
            if self.post_exploit_any_window_broke_once:
                self.post_exploit_any_window_reappeared = True
        else:
            self.post_exploit_any_window_broke_once = True

    def on_trees_cut(self, count: int, *, tour: int) -> None:
        """Enregistre le nombre d'Arbres debout abattus hors Repousse en Acte 1 (T1–4) ou Acte 2 (T5–8)."""
        if count > 0:
            if tour <= 4:
                self.trees_cut_act1 += count
            else:
                self.trees_cut_act2 += count

    def on_repousse_recall_completed(
        self,
        *,
        tour: int,
        famille: str,
        reve_collisions: int = 0,
        was_rank_1: bool = False,
    ) -> None:
        """Enregistre un rappel payant de tuile en Repousse complété (2/2 Défenseurs en 3.1)."""
        self.repousse_recall_completed += 1
        if 1 <= tour <= 8:
            self.repousse_recall_completed_by_turn[tour - 1] += 1
        if famille == "GARDIEN":
            self.repousse_recall_gardiens += 1
        elif famille == "REVE":
            self.repousse_recall_reves += 1
            if was_rank_1:
                self.repousse_recall_reves_rank1 += 1
        elif famille == "CROISSANCE":
            self.repousse_recall_nids += 1
        if reve_collisions > 0:
            self.repousse_recall_reve_collisions += reve_collisions

    def on_repousse_recall_orphan(self, count: int, *, tour: int) -> None:
        """Enregistre les pions isolés (1/2) laissés sur un emplacement de rappel de tuile construite."""
        if count > 0:
            self.repousse_recall_orphans += count
            if 1 <= tour <= 8:
                self.repousse_recall_orphans_by_turn[tour - 1] += count

    def record_tile_activation(self, slot_id: str, count: int = 1) -> None:
        """Incrémente le compteur d'activations réelles pour l'emplacement `slot_id`."""
        if count > 0 and slot_id:
            self.tile_activations[slot_id] = self.tile_activations.get(slot_id, 0) + count
            if (
                slot_id != "SLOT_BUG_CERVEAU"
                and self._active_cfg is not None
                and self._active_cfg.mode >= 3
                and self._active_cfg.profile_for_slot(slot_id) is None
            ):
                self.v74_blank_tile_activations += count

    def _snapshot_pre_step5(self, state: GameState) -> None:
        n = state.cfg.n_players
        p_max = state.cfg.p_max
        cards_sab = 0
        cards_none = 0
        cards_mach = 0
        cancelled_reve = 0
        bound_tact = 0
        for s in state.iter_hand_seats():
            card, _d1, _d2, _lecture_m, bound_t = state.get_player_hand(s)
            if card in (CARD_SABOTAGE, CARD_ECAILLE):
                cards_sab += 1
            elif card == CARD_NONE:
                cards_none += 1
            elif 1 <= card <= 12:
                cards_mach += 1
                if bound_t > 0:
                    bound_tact += 1
                else:
                    cancelled_reve += 1

        ratissage_active = 0
        machines_retired = 0
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st, _ = state.get_machine_pos_status(r, mt)
                if st == MACHINE_STATUS_RATISSAGE and pos > 0:
                    ratissage_active += 1
                elif st == MACHINE_STATUS_RETIRED or pos == 0:
                    machines_retired += 1

        reves_on_track = 0
        for rk in range(TRACK_LEN):
            if is_reve_code(state.get_tactique_at_rank(rk)):
                reves_on_track += 1

        sab_in_deck = int(state.sabotage_deck_count)

        pre_insects = 0
        pre_pieges = 0
        for r in range(n):
            for p in range(1, p_max + 1):
                pre_insects += state.get_parcel_insectes(r, p)
                if state.get_parcel_piege(r, p) == PIEGE_ACTIF:
                    pre_pieges += 1

        self._turn_pre5_snap = (
            cards_sab,
            cards_none,
            cards_mach,
            cancelled_reve,
            bound_tact,
            ratissage_active,
            machines_retired,
            reves_on_track,
            sab_in_deck,
            pre_insects,
            pre_pieges,
        )

    def _finalize_reveil_turn(
        self,
        state: GameState,
        *,
        succeeded: bool,
        ratio_arbres: float | None = None,
    ) -> None:
        if not self._turn_reveil_active or self._turn_pre5_snap is None:
            return
        self._turn_reveil_active = False
        pre5 = self._turn_pre5_snap
        self._turn_pre5_snap = None
        def_snap = self._turn_def_snap or (state.tour, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        self._turn_def_snap = None

        (
            tour,
            def_gard,
            def_parade,
            def_res,
            def_other,
            distinct_g_bet,
            def_reve,
            def1_for,
            def2_for,
            def_furt,
            def_lis,
        ) = def_snap
        (
            cards_sab,
            cards_none,
            cards_mach,
            cancelled_reve,
            bound_tact,
            ratissage_active,
            machines_retired,
            reves_on_track,
            sab_in_deck,
            pre_insects,
            pre_pieges,
        ) = pre5

        n = state.cfg.n_players
        p_max = state.cfg.p_max
        post_insects = 0
        post_pieges = 0
        for r in range(n):
            for p in range(1, p_max + 1):
                post_insects += state.get_parcel_insectes(r, p)
                if state.get_parcel_piege(r, p) == PIEGE_ACTIF:
                    post_pieges += 1

        machines_attacked = 0
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                _, _, attacked = state.get_machine_turn_stats(r, mt)
                if attacked:
                    machines_attacked += 1

        insects_spent = max(0, pre_insects - post_insects)
        pieges_triggered = max(0, pre_pieges - post_pieges)
        strikes = self._turn_strikes
        reves_opened = self._turn_reves_opened
        t_mask = self._turn_trig_lit_mask
        trig1_lit = 1 if (t_mask & (1 << 0)) else 0
        trig2_lit = 1 if (t_mask & (1 << 1)) else 0
        trig3_lit = 1 if (t_mask & (1 << 2)) else 0
        trig4_lit = 1 if (t_mask & (1 << 3)) else 0
        trig5_lit = 1 if (t_mask & (1 << 4)) else 0
        trig6_lit = 1 if (t_mask & (1 << 5)) else 0

        if succeeded:
            if ratio_arbres is None:
                init_tot = n * sum(state.cfg.dotation_arbres)
                ratio_arbres = state.total_arbres_plateau() / init_tot if init_tot > 0 else 0.0
            self.rs_count += 1
            self.rs_tour += tour
            self.rs_ratio_arbres_bp += round(ratio_arbres * 10000.0)
            if tour == 1:
                self.rs_t1 += 1
            elif tour == 2:
                self.rs_t2 += 1
            elif tour == 3:
                self.rs_t3 += 1
            elif tour == 4:
                self.rs_t4 += 1
            elif tour == 5:
                self.rs_t5 += 1
            elif tour == 6:
                self.rs_t6 += 1
            elif tour == 7:
                self.rs_t7 += 1
            elif tour >= 8:
                self.rs_t8 += 1
            self.rs_def_gardien += def_gard
            self.rs_def_parade += def_parade
            self.rs_def_resonance += def_res
            self.rs_def_other_cases += def_other
            self.rs_distinct_gardiens_bet += distinct_g_bet
            self.rs_def_reve += def_reve
            self.rs_def1_foret += def1_for
            self.rs_def2_foret += def2_for
            self.rs_def_furtivite += def_furt
            self.rs_def_lisiere += def_lis
            self.rs_cards_sabotage += cards_sab
            self.rs_cards_none += cards_none
            self.rs_cards_machine += cards_mach
            self.rs_cancelled_reve += cancelled_reve
            self.rs_bound_tactique += bound_tact
            self.rs_ratissage_active += ratissage_active
            self.rs_machines_retired += machines_retired
            self.rs_machines_attacked += machines_attacked
            self.rs_reves_on_track += reves_on_track
            self.rs_reves_opened += reves_opened
            self.rs_trig1_lit += trig1_lit
            self.rs_trig2_lit += trig2_lit
            self.rs_trig3_lit += trig3_lit
            self.rs_trig4_lit += trig4_lit
            self.rs_trig5_lit += trig5_lit
            self.rs_trig6_lit += trig6_lit
            self.rs_sabotage_in_deck += sab_in_deck
            self.rs_strikes += strikes
            self.rs_pre_insects += pre_insects
            self.rs_pre_pieges += pre_pieges
            self.rs_insects_spent += insects_spent
            self.rs_pieges_triggered += pieges_triggered
            if strikes == 0:
                self.rs_cat_zero_strikes += 1
            elif pieges_triggered > 0:
                self.rs_cat_piege += 1
            elif insects_spent > 0:
                self.rs_cat_insects_no_piege += 1
            else:
                self.rs_cat_pure_def_or_empty += 1
        else:
            self.reveil_failures += 1
            self.rf_count += 1
            self.rf_tour += tour
            self.rf_def_gardien += def_gard
            self.rf_def_parade += def_parade
            self.rf_def_resonance += def_res
            self.rf_def_other_cases += def_other
            self.rf_distinct_gardiens_bet += distinct_g_bet
            self.rf_def_reve += def_reve
            self.rf_def1_foret += def1_for
            self.rf_def2_foret += def2_for
            self.rf_cards_sabotage += cards_sab
            self.rf_cancelled_reve += cancelled_reve
            self.rf_bound_tactique += bound_tact
            self.rf_ratissage_active += ratissage_active
            self.rf_machines_attacked += machines_attacked
            self.rf_strikes += strikes
            self.rf_insects_spent += insects_spent
            self.rf_pieges_triggered += pieges_triggered
            self.rf_reves_on_track += reves_on_track
            self.rf_reves_opened += reves_opened
            self.rf_trig1_lit += trig1_lit
            self.rf_trig2_lit += trig2_lit
            self.rf_trig3_lit += trig3_lit
            self.rf_trig4_lit += trig4_lit
            self.rf_trig5_lit += trig5_lit
            self.rf_trig6_lit += trig6_lit
            self.rf_sabotage_in_deck += sab_in_deck

    def on_furtivite_rive_executed(self, _cell_key: int, action_kind: str = "") -> None:
        """Enregistre l'exécution d'une rive Furtivité complète en 4.1."""
        self._turn_furt_total_rives_exec += 1
        if action_kind == "PIEGE":
            self.ok_furt_rive_piege += 1
        elif action_kind == "SABOTAGE":
            self.ok_furt_rive_sabotage += 1

    def on_furtivite_orphan_pawn(self, count: int = 1) -> None:
        """Enregistre un pion Défenseur resté seul (1/2) sur une rive en 4.1 (perdu à blanc)."""
        if count > 0:
            self.ok_furt_orphan_pawns += count

    def on_furtivite_failed_binome(self, count: int = 1, *, rive: str = "") -> None:
        """Enregistre un binôme 2/2 en 4.1 perdant son pari (Rive Piège hors m(r)==2 ou Rive Sabotage hors m(r)==0)."""
        if count > 0:
            self.ok_furt_failed_binomes += count
            if rive == "PIEGE":
                self.ok_furt_rive_piege_lost += count
            elif rive == "SABOTAGE":
                self.ok_furt_rive_sabotage_lost += count

    def on_furtivite_step_end(self) -> None:
        """Clôture le suivi des rives Furtivité résolues à l'Étape 4.1 pour le tour courant."""
        if self._turn_furt_total_rives_exec >= 1:
            self.furtivite_1_rive_turns += 1
        if self._turn_furt_total_rives_exec >= 2:
            self.ok_furt_multi_rive_turns += 1
        self._turn_furt_total_rives_exec = 0

    def on_charge_gain(self, count: int = 1, *, tour: int = 1) -> None:
        """Enregistre un gain de jeton Puissance issu du mode CHARGE."""
        if count > 0:
            self.charge_gains += count
            if tour <= 4:
                self.charge_gains_act1 += count
            else:
                self.charge_gains_act2 += count

    def on_charge_activation_resolved(
        self, *, gained_red: bool, all_parried: bool
    ) -> None:
        """Enregistre l'issue d'une activation de machine en mode CHARGE (gain ou 0 gain)."""
        self.ok_charge_activations += 1
        if not gained_red:
            self.ok_charge_zero_gain += 1
            if all_parried:
                self.ok_charge_zero_gain_parried += 1
            else:
                self.ok_charge_zero_gain_barren += 1

    def on_step2_def1_placed(self, target_kind: str) -> None:
        """Enregistre la famille de cible choisie en 2.1."""
        if target_kind == "FORET":
            self.dil_def1_foret += 1
        elif target_kind == "LISIERE":
            self.dil_def1_lisiere += 1
        elif target_kind == "DEPOT":
            self.dil_def1_depot += 1
            self.dil_def1_furtivite += 1
        elif target_kind == "REVE_ACTIVATION":
            self.dil_def1_reve += 1
        elif target_kind == "PASSER_IMPASSE":
            self.ok_impasse_totale += 1

    def on_step2_revision_moved(self) -> None:
        """Signale qu'au moins un 2e Défenseur s'est déplacé durant les passes de révision 2.2."""
        self._turn_step2_moved = True

    def on_step2_locked_summary(self, state: GameState) -> None:
        """Enregistre la distribution finale des 2es Défenseurs verrouillés à la sortie de 2.2."""
        self._active_cfg = state.cfg
        if self._turn_step2_moved:
            self.dil_step2_turns_with_move += 1
        else:
            self.dil_step2_turns_zero_move += 1
        self._turn_step2_moved = False
        n = state.cfg.n_players
        lisiere_seats: dict[int, list[int]] = {}
        depot_seats: list[int] = []
        parcel_masks = [0] * 30

        for s in range(n):
            for def_idx in (0, 1):
                raw_d = state.get_player_def_loc_raw(s, def_idx)
                if raw_d == 0:
                    continue
                k_d, a_d, b_d, _c_d = state.decode_def_loc(raw_d)
                if k_d == "FORET" and 0 <= int(a_d) < 6 and 1 <= int(b_d) <= 5:
                    parcel_masks[int(a_d) * 5 + (int(b_d) - 1)] |= 1 << s
                elif k_d == "LISIERE":
                    lisiere_seats.setdefault(int(a_d), []).append(s)
                elif k_d == "DEPOT":
                    depot_seats.append(s)

            raw = state.get_player_def_loc_raw(s, 1)
            if raw == 0:
                continue
            kind, a2, _b2, _c2 = state.decode_def_loc(raw)
            if kind == "FORET":
                self.dil_def2_foret += 1
                if not state.post_early_victory:
                    self.v74_def2_total_placed += 1
                    self.v74_def2_foret_total += 1
                    if int(a2) != s:
                        self.v74_def2_foret_allied_ray += 1
                        self.v74_def2_international += 1
            elif kind == "LISIERE":
                self.dil_def2_lisiere += 1
                if not state.post_early_victory:
                    self.v74_def2_total_placed += 1
            elif kind == "DEPOT":
                self.dil_def2_depot += 1
                self.dil_def2_furtivite += 1
                if not state.post_early_victory:
                    self.v74_def2_total_placed += 1
            elif kind in ("REVE_ACTIVATION", "REVE_ACTIVATION_CONSUMED"):
                self.dil_def2_reve += 1
                if not state.post_early_victory:
                    self.v74_def2_total_placed += 1
            elif kind == "IMPASSE":
                self.ok_impasse_totale += 1

        self._turn_parcel_seat_masks = tuple(parcel_masks)
        if state.cfg.mode >= 2:
            self._turn_pre31_lisiere = tuple(
                state.get_lisiere_tile_state(sl)[0] for sl in range(2 * n)
            )
            if not state.post_early_victory:
                for sl in range(2 * n):
                    st_l, nb_l = state.get_lisiere_tile_state(sl)
                    occ_s = lisiere_seats.get(sl, [])
                    if len(occ_s) >= 2:
                        if occ_s[0] != occ_s[1]:
                            self.v74_op_duo_1p1 += 1
                            for s_chk in (occ_s[0], occ_s[1]):
                                r2_chk = state.get_player_def_loc_raw(s_chk, 1)
                                if r2_chk != 0:
                                    k2_c, a2_c, _, _ = state.decode_def_loc(r2_chk)
                                    if k2_c == "LISIERE" and int(a2_c) == sl:
                                        self.v74_def2_international += 1
                        else:
                            self.v74_op_solo_2p0 += 1
                    elif nb_l == 1 and state.cfg.can_place_defender_on_lisiere_status(st_l):
                        self.v74_orphan_1_2_total += 1
        else:
            self._turn_pre31_lisiere = ()

        if not state.post_early_victory:
            if len(depot_seats) >= 2:
                if depot_seats[0] != depot_seats[1]:
                    self.v74_op_duo_1p1 += 1
                    for s_chk in (depot_seats[0], depot_seats[1]):
                        r2_chk = state.get_player_def_loc_raw(s_chk, 1)
                        if r2_chk != 0 and state.decode_def_loc(r2_chk)[0] == "DEPOT":
                            self.v74_def2_international += 1
                else:
                    self.v74_op_solo_2p0 += 1
            elif state.get_depot_total_occupancy() == 1 and state.depot_sabotage_stock > 0:
                self.v74_orphan_1_2_total += 1

    def _capture_v74_pre_step5(self, state: GameState) -> None:
        cfg = state.cfg
        n = cfg.n_players
        p_max = cfg.p_max
        tour = state.tour
        self._turn_pre5_trees = state.total_arbres_plateau()

        standing_pre5: list[tuple[int, int, int, int]] = []
        parcel_masks = [0] * 30
        for s in range(n):
            for d_i in (0, 1):
                raw_d = state.get_player_def_loc_raw(s, d_i)
                if raw_d == 0:
                    continue
                k_d, a_d, b_d, _ = state.decode_def_loc(raw_d)
                if k_d == "FORET" and 0 <= int(a_d) < 6 and 1 <= int(b_d) <= 5:
                    parcel_masks[int(a_d) * 5 + (int(b_d) - 1)] |= 1 << s
                    if not state.is_defender_couche(s, d_i):
                        standing_pre5.append((s, d_i, int(a_d), int(b_d)))
        self._turn_parcel_seat_masks = tuple(parcel_masks)
        self._turn_standing_defs_pre5 = tuple(standing_pre5)

        if state.post_early_victory:
            return

        if tour <= 4:
            self.v74_active_turns_act1 += 1
        else:
            self.v74_active_turns_act2 += 1

        r7_rank0: int | None = None
        r8_rank0: int | None = None
        if cfg.mode >= 3:
            if cfg.profile_for_slot("R7") is not None:
                r7_rank0 = state.find_tactique_rank(TILE_R_BASE + 7)
            if cfg.profile_for_slot("R8") is not None:
                r8_rank0 = state.find_tactique_rank(TILE_R_BASE + 8)

        def _next_fwd(ray_q: int, from_p: int) -> int | None:
            for p_q in range(from_p + 1, p_max + 1):
                if not state.is_route_forestiere(ray_q, p_q):
                    return p_q
            return None

        def _prev_bck(ray_q: int, from_p: int) -> int | None:
            for p_q in range(from_p - 1, 0, -1):
                if not state.is_route_forestiere(ray_q, p_q):
                    return p_q
            return None

        q_turn = 0.0
        seen_seats: set[int] = set()
        seat_iter = list(state.iter_hand_seats())
        if cfg.patron_enabled and PATRON_EXTRA_SEAT not in seat_iter:
            seat_iter.append(PATRON_EXTRA_SEAT)

        for s_h in seat_iter:
            if s_h in seen_seats:
                continue
            seen_seats.add(s_h)
            card, _d1, _d2, _lec, bound_t = state.get_player_hand(s_h)
            if not (1 <= card <= 2 * n and is_tactique_code(bound_t)):
                continue
            r_m, mt_m = unpack_machine_card(card)
            pos_m, st_m, _ = state.get_machine_pos_status(r_m, mt_m)
            if (
                st_m != MACHINE_STATUS_NORMAL
                or pos_m <= 0
                or state.is_machine_etouffee_this_turn(r_m, mt_m)
                or state.has_machine_alteration(r_m, mt_m)
            ):
                continue
            eff_pos = pos_m
            if r7_rank0 is not None and (r7_rank0 + 1) == bound_t:
                pb = _prev_bck(r_m, pos_m)
                if pb is not None:
                    eff_pos = pb
            spec = cfg.tactique_spec(bound_t)
            r8_chg = r8_rank0 is not None and abs((r8_rank0 + 1) - bound_t) <= 1
            is_chg = is_tactique_charge(bound_t, tour) or r8_chg
            eff_red = 0 if is_chg else state.get_machine_effective_rouges(r_m, mt_m)
            _, bl_m = state.get_machine_tokens(r_m, mt_m)
            eff_bl = 0 if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode)) else bl_m

            t_parcels: list[int] = []
            for ck in spec.cibles:
                if ck == "SUR_PLACE" and not state.is_route_forestiere(r_m, eff_pos):
                    t_parcels.append(eff_pos)
                elif ck == "DEVANT":
                    pf = _next_fwd(r_m, eff_pos)
                    if pf is not None:
                        t_parcels.append(pf)
                elif ck == "DERRIERE":
                    pb2 = _prev_bck(r_m, eff_pos)
                    if pb2 is not None:
                        t_parcels.append(pb2)

            for tp in t_parcels:
                ar_tp = state.get_parcel_arbres(r_m, tp)
                sch_tp = state.get_parcel_souches(r_m, tp)
                dmg_est = (
                    float(ar_tp)
                    if mt_m == MACHINE_ABATTEUSE
                    else float(min(1, ar_tp)) + (0.6 if sch_tp > 0 else 0.0)
                )
                if is_chg:
                    dmg_est += 0.45
                if spec.avancee > 0:
                    dmg_est += 0.30
                q_turn += dmg_est
                seuil_v = float(max(1, cfg.seuil_base_parcel(tp) + eff_red - eff_bl + spec.mod_seuil))
                if tour <= 4:
                    self.v74_strike_seuil_sum_act1 += seuil_v
                    self.v74_strike_seuil_cnt_act1 += 1
                else:
                    self.v74_strike_seuil_sum_act2 += seuil_v
                    self.v74_strike_seuil_cnt_act2 += 1
                if state.get_parcel_piege(r_m, tp) != PIEGE_ACTIF:
                    di_tot = state.get_parcel_defenseurs(r_m, tp) + state.get_parcel_insectes(r_m, tp)
                    margin = int(di_tot) - int(seuil_v)
                    self.v74_evaluated_parcel_strikes += 1
                    if margin in (0, -1):
                        self.v74_razor_margin_strikes += 1

        for r_m in range(n):
            for mt_m in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos_m, st_m, _ = state.get_machine_pos_status(r_m, mt_m)
                if (
                    st_m != MACHINE_STATUS_RATISSAGE
                    or pos_m <= 0
                    or state.is_machine_etouffee_this_turn(r_m, mt_m)
                    or state.is_route_forestiere(r_m, pos_m)
                ):
                    continue
                eff_red = state.get_machine_effective_rouges(r_m, mt_m)
                _, bl_m = state.get_machine_tokens(r_m, mt_m)
                seuil_r = float(max(1, cfg.seuil_base_parcel(pos_m) + eff_red - bl_m))
                ar_r = state.get_parcel_arbres(r_m, pos_m)
                q_turn += (float(ar_r) + 0.5) if mt_m == MACHINE_ABATTEUSE else 1.5
                if tour <= 4:
                    self.v74_strike_seuil_sum_act1 += seuil_r
                    self.v74_strike_seuil_cnt_act1 += 1
                else:
                    self.v74_strike_seuil_sum_act2 += seuil_r
                    self.v74_strike_seuil_cnt_act2 += 1
                if state.get_parcel_piege(r_m, pos_m) != PIEGE_ACTIF:
                    di_r = state.get_parcel_defenseurs(r_m, pos_m) + state.get_parcel_insectes(r_m, pos_m)
                    margin_r = int(di_r) - int(seuil_r)
                    self.v74_evaluated_parcel_strikes += 1
                    if margin_r in (0, -1):
                        self.v74_razor_margin_strikes += 1

        if tour <= 4:
            self.v74_raw_pressure_act1 += q_turn
        else:
            self.v74_raw_pressure_act2 += q_turn

    def _capture_v74_post_step5(self, state: GameState) -> None:
        cfg = state.cfg
        if state.post_early_victory:
            return

        # D7.1 : icônes Piste-horloge allumées ce tour
        self.v74_clock_turns_observed += 1
        for c_i in range(TRACK_LEN):
            if self._turn_trig_lit_mask & (1 << c_i):
                self.v74_clock_icon_turns_lit[c_i] += 1

        # M2.2 & D6.4 : parades multi-Peuples & exposition post-couchage
        parried_parcels: set[tuple[int, int]] = set()
        for s_d, d_idx, r_p, p_p in self._turn_standing_defs_pre5:
            if state.is_defender_couche(s_d, d_idx):
                parried_parcels.add((r_p, p_p))
        for r_p, p_p in parried_parcels:
            idx_pm = r_p * 5 + (p_p - 1)
            mask_pm = (
                self._turn_parcel_seat_masks[idx_pm]
                if idx_pm < len(self._turn_parcel_seat_masks)
                else 0
            )
            self.v74_parries_parcel_total += 1
            if _bit_count_u8(mask_pm) >= 2:
                self.v74_parries_multi_peuple += 1
            if state.tour_marker_tilted and state.get_parcel_defenseurs(r_p, p_p) == 0:
                self.v74_second_strike_couche_exposures += 1

        # D5.1 : arbres abattus lors d'une surprise 0-paravent (Inspection générale Cas B)
        if state.patron_case_this_turn == PATRON_CASE_GENERAL:
            cuts_now = max(0, self._turn_pre5_trees - state.total_arbres_plateau())
            self.v74_unpredictable_0b_cuts += cuts_now

        # D9.1 : progression des Rêves vers le rang 1
        if cfg.mode >= 2 and self._turn_reve_ranks_start:
            cur_r_ranks: dict[int, int] = {}
            for rk_i in range(TRACK_LEN):
                tc_i = state.get_tactique_at_rank(rk_i)
                if is_reve_code(tc_i):
                    r_num = tc_i - TILE_R_BASE
                    cur_r_ranks[r_num] = rk_i
                    if rk_i == 0:
                        self.v74_reves_reached_rank1_mask |= 1 << r_num
            for r_num, start_rk in self._turn_reve_ranks_start:
                self.v74_reve_turns_on_track += 1
                end_rk = cur_r_ranks.get(r_num)
                if end_rk is not None and end_rk < start_rk:
                    self.v74_reve_slides_total += start_rk - end_rk

        # D9.2 : co-éligibilité Sommeil & Éveil + décorrélation quota / 0 percée
        som_ok = state.is_sommeil_victory()
        ev_ok = state.is_eveil_gardiens_victory()
        if som_ok and ev_ok:
            self.v74_simultaneous_sommeil_eveil += 1
        if state.is_eveil_attempt_eligible():
            req_ev = cfg.nb_animaux_sauvages + 1
            cur_g = (
                state.count_rooted_gardiens()
                if is_eveil_rooted_mode(cfg.early_end_mode)
                else state.count_gardiens_on_track()
            )
            if cur_g >= req_ev:
                self.v74_eveil_quota_turns += 1
                if not state.tour_marker_tilted:
                    self.v74_eveil_zero_breach_given_quota_turns += 1

    def on_migration_decision(self, dst_kind: str) -> None:
        """Enregistre le choix de déploiement 4.2 parmi >= 2 destinations légales."""
        if dst_kind == "RESTER":
            self.dil_mig_stay += 1
        else:
            self.ok_mig_moves += 1
            if dst_kind == "FORET":
                self.dil_mig_foret += 1
            elif dst_kind == "BUG":
                self.dil_mig_bug += 1

    def on_bug_3_2_decision(self, choice: str) -> None:
        """Enregistre le choix de Déviation d'Insectes 3.2 (PASSER / M_MOINS_1 / M_PLUS_1)."""
        if choice == "PASSER":
            self.dil_bug_passer += 1
        elif choice == "M_MOINS_1":
            self.dil_bug_minus += 1
        elif choice == "M_PLUS_1":
            self.dil_bug_plus += 1

    def on_gardien_case_chosen(self, case_1_6: int) -> None:
        """Enregistre l'icône 1..6 choisie à la construction d'une passerelle Gardien."""
        if case_1_6 == 1:
            self.dil_gardien_c1 += 1
        elif case_1_6 == 2:
            self.dil_gardien_c2 += 1
        elif case_1_6 == 3:
            self.dil_gardien_c3 += 1
        elif case_1_6 == 4:
            self.dil_gardien_c4 += 1
        elif case_1_6 == 5:
            self.dil_gardien_c5 += 1
        elif case_1_6 == 6:
            self.dil_gardien_c6 += 1

    def on_step_transition(self, state: GameState, prev_step: int, next_step: int) -> None:
        """Accumule `mem_debt_score` et les capteurs v7.4 à chaque sous-étape traversée."""
        self._active_cfg = state.cfg
        if next_step == STEP_1_2_DEAL and prev_step == STEP_6_3_END_TURN:
            self.v74_table_audit_checks += 1
            self.v74_table_audit_violations += audit_physical_table_state(state)
            self._turn_closed = False
            self._turn_strikes = 0
            self._turn_reves_opened = 0
            self._turn_trig_lit_mask = 0
            self._turn_gardiens_seen_mask = 0
            self._turn_reves_seen_mask = 0
            self._turn_reveil_active = False
            self._turn_def_snap = None
            self._turn_pre5_snap = None
            self._turn_furt_total_rives_exec = 0
            self._turn_step2_moved = False
            self._turn_standing_defs_pre5 = ()
            self._turn_reve_ranks_start = ()
            return

        if next_step == STEP_2_1_DEF1:
            self.v74_table_audit_checks += 1
            self.v74_table_audit_violations += audit_physical_table_state(state)
            if state.cfg.mode >= 2 and not state.post_early_victory:
                r_starts: list[tuple[int, int]] = []
                for rk_s in range(TRACK_LEN):
                    tc_s = state.get_tactique_at_rank(rk_s)
                    if is_reve_code(tc_s):
                        rn_s = tc_s - TILE_R_BASE
                        r_starts.append((rn_s, rk_s))
                        if rk_s == 0:
                            self.v74_reves_reached_rank1_mask |= 1 << rn_s
                self._turn_reve_ranks_start = tuple(r_starts)

        elif next_step == STEP_3_2_REVEAL and state.cfg.mode >= 2 and not state.post_early_victory:
            n_pl = state.cfg.n_players
            pre31 = self._turn_pre31_lisiere
            for sl_i in range(2 * n_pl):
                tid_i = state.cfg.lisiere_slots[sl_i]
                cur_st_l, _ = state.get_lisiere_tile_state(sl_i)
                prev_st_l = pre31[sl_i] if sl_i < len(pre31) else LISIERE_UNCONSTRUCTED
                if prev_st_l == LISIERE_UNCONSTRUCTED and cur_st_l in (
                    LISIERE_CONSTRUCTED,
                    LISIERE_ROOTED,
                ):
                    self.tile_constructions[tid_i] = self.tile_constructions.get(tid_i, 0) + 1
                    if tid_i.startswith("R"):
                        for rk_c in range(TRACK_LEN):
                            tc_c = state.get_tactique_at_rank(rk_c)
                            if tc_c == TILE_R_BASE + int(tid_i[1:]) and rk_c == 0:
                                self.v74_reves_reached_rank1_mask |= 1 << int(tid_i[1:])
                if cur_st_l == LISIERE_ROOTED or state.is_slot_rooted(sl_i):
                    self._record_newly_rooted_tile(tid_i, sl_i)

        elif next_step == STEP_5_1_TACTIQUES:
            self._turn_strikes = 0
            if (
                state.cfg.mode >= 4
                and state.cfg.profile_for_slot("R7") is not None
                and state.get_tactique_at_rank(0) == TILE_R_BASE + 7
            ):
                self.r7_turns_at_rank1 += 1
            if self._turn_reveil_active:
                self._snapshot_pre_step5(state)
            self._capture_v74_pre_step5(state)

        elif next_step == STEP_5_3_END_CHECK:
            self._capture_v74_post_step5(state)

        elif next_step == STEP_6_2_EVOLUTION:
            if state.cfg.mode >= 2 and not state.post_early_victory:
                for sl_i in range(2 * state.cfg.n_players):
                    if state.is_slot_rooted(sl_i):
                        self._record_newly_rooted_tile(state.cfg.lisiere_slots[sl_i], sl_i)
            if self._turn_reveil_active and self._turn_pre5_snap is not None:
                self._finalize_reveil_turn(state, succeeded=False)

        if prev_step != STEP_GAME_OVER:
            self.mem_debt_score += count_active_transient_modifiers(state)

    def _record_final_routes(self, state: GameState) -> None:
        n = state.cfg.n_players
        p_max = state.cfg.p_max
        r_tot = 0
        r_p5 = 0
        for r_i in range(n):
            for p_i in range(1, p_max + 1):
                if state.is_route_forestiere(r_i, p_i):
                    r_tot += 1
                    if p_i == p_max:
                        r_p5 += 1
        self.v74_routes_end_total = r_tot
        self.v74_routes_p5_end = r_p5

    def on_game_over_ratio(self, state: GameState, *, cause: str, ratio_arbres: float) -> None:
        """Finalise l'anatomie d'Éveil, les jetons Puissance et les reliquats Ockham de fin de partie."""
        self._active_cfg = state.cfg
        if self.edited_horizon is None:
            self._record_final_routes(state)
        tot_pow = state.total_power_tokens_plateau()
        tot_blue = state.total_blue_tokens_plateau()
        if self.act1_reached == 0:
            self.arbres_end_act1 = state.total_arbres_plateau()
            self.ratio_arbres_end_act1 = ratio_arbres
            if state.tour >= 4:
                self.power_tokens_end_act1 = tot_pow
                self.blue_tokens_end_act1 = tot_blue
                self.act1_reached = 1
        self.power_tokens_end_game = tot_pow
        self.blue_tokens_end_game = tot_blue
        self.arbres_communs_fin = state.total_arbres_communs_plateau()
        init_c4 = state.cfg.n_players * state.cfg.common_4_init_trees_per_ray
        self.ratio_arbres_communs = self.arbres_communs_fin / init_c4 if init_c4 > 0 else 0.0

        # Reliquats inutilisés en fin de partie (Pièges, Insectes Forêt/Rangs 1–6, Sabotages)
        n = state.cfg.n_players
        p_max = state.cfg.p_max
        unused_pieges = 0
        unused_ins_board = 0
        for r in range(n):
            for p in range(1, p_max + 1):
                if state.get_parcel_piege(r, p) == PIEGE_ACTIF:
                    unused_pieges += 1
                unused_ins_board += state.get_parcel_insectes(r, p)
        unused_bugs = 0
        for c in range(1, TRACK_LEN + 1):
            unused_bugs += state.get_bugs_at_case(c)

        self.ok_pieges_unused_end = unused_pieges
        self.ok_insectes_foret_unused_end = unused_ins_board
        self.ok_bugs_unused_end = unused_bugs
        self.ok_colonie_unused_end = 0
        wasted_bugs = min(self.dil_mig_bug, unused_bugs)
        wasted_wheel = min(self.dil_mig_foret, unused_ins_board)
        self.ok_mig_wasted_end = wasted_bugs + wasted_wheel
        self.ok_sabotage_unrevealed_end = max(
            0, self.ok_sabotage_acquired - self.da_sabotage_revele
        )

        if self._turn_reveil_active and self._turn_pre5_snap is not None:
            self._finalize_reveil_turn(
                state,
                succeeded=(cause == "REVEIL_GARDIENS"),
                ratio_arbres=ratio_arbres,
            )

    def on_early_victory_continuation_snapshot(
        self,
        state: GameState,
        *,
        snap_state: GameState,
        cause: str,
        score_arbres: int,
        ratio_arbres: float,
        arbres_communs: int,
        arbres_repousse: int,
    ) -> None:
        """Capture sans biaiser la suite le bilan télémétrique exact de l'arrêt anticipé du jeu édité."""
        self._active_cfg = state.cfg
        self._record_final_routes(snap_state)
        if self._turn_reveil_active and self._turn_pre5_snap is not None:
            self._finalize_reveil_turn(
                snap_state,
                succeeded=(cause == "REVEIL_GARDIENS"),
                ratio_arbres=ratio_arbres,
            )
            self._turn_reveil_active = False
            self._turn_pre5_snap = None

        ed_turn_ops = self.turn_physical_ops + arbres_repousse
        ed_tot_ops = self.total_physical_ops + arbres_repousse
        ed_sum_fidd = self.sum_turn_fiddliness
        ed_turns = self.turns_measured
        if ed_turn_ops > 0 or self.turn_player_decisions > 0:
            ed_sum_fidd += ed_turn_ops / max(1, self.turn_player_decisions)
            ed_turns += 1
        ed_fidd = (ed_sum_fidd / ed_turns) if ed_turns > 0 else 0.0
        ed_mem = self.mem_debt_score + count_active_transient_modifiers(state)
        init_c4 = state.cfg.n_players * state.cfg.common_4_init_trees_per_ray
        ed_ratio_c4 = arbres_communs / init_c4 if init_c4 > 0 else 0.0

        ed_ins_foret = sum(
            snap_state.get_parcel_insectes(r_i, p_i)
            for r_i in range(snap_state.cfg.n_players)
            for p_i in range(1, snap_state.cfg.p_max + 1)
            if not snap_state.is_route_forestiere(r_i, p_i)
        )
        ed_bugs = sum(snap_state.get_bugs_at_case(c_i) for c_i in range(1, 7))

        self.edited_horizon = EditedHorizonSnapshot(
            had_early_victory=True,
            tour_fin=state.tour,
            cause_fin=cause,
            score_arbres=score_arbres,
            ratio_arbres=ratio_arbres,
            arbres_communs=arbres_communs,
            ratio_arbres_communs=ed_ratio_c4,
            arbres_repousse_finale=arbres_repousse,
            total_physical_ops=ed_tot_ops,
            total_player_decisions=self.total_player_decisions,
            fiddliness_ratio=ed_fidd,
            mem_debt_score=ed_mem,
            power_tokens_end_game=snap_state.total_power_tokens_plateau(),
            blue_tokens_end_game=snap_state.total_blue_tokens_plateau(),
            trees_cut_act1=self.trees_cut_act1,
            trees_cut_act2=self.trees_cut_act2,
            repousse_recall_completed=self.repousse_recall_completed,
            repousse_recall_orphans=self.repousse_recall_orphans,
            repousse_recall_gardiens=self.repousse_recall_gardiens,
            repousse_recall_reves=self.repousse_recall_reves,
            repousse_recall_nids=self.repousse_recall_nids,
            repousse_recall_reve_collisions=self.repousse_recall_reve_collisions,
            repousse_recall_completed_by_turn=tuple(self.repousse_recall_completed_by_turn),
            repousse_recall_orphans_by_turn=tuple(self.repousse_recall_orphans_by_turn),
            patron_case_a_total=self.patron_case_a_total,
            patron_case_a_ext0=self.patron_case_a_ext0,
            patron_case_a_ext1=self.patron_case_a_ext1,
            patron_case_a_ext2=self.patron_case_a_ext2,
            patron_case_a_by_turn=tuple(self.patron_case_a_by_turn),
            patron_case_b_total=self.patron_case_b_total,
            patron_case_b_by_turn=tuple(self.patron_case_b_by_turn),
            patron_oiseau_seen=self.patron_oiseau_seen,
            patron_oiseau_kept=self.patron_oiseau_kept,
            patron_oiseau_returned=self.patron_oiseau_returned,
            patron_dismantled_total=self.patron_dismantled_total,
            patron_dismantled_act1=self.patron_dismantled_act1,
            patron_dismantled_act2=self.patron_dismantled_act2,
            patron_dismantled_gardiens=self.patron_dismantled_gardiens,
            patron_dismantled_reves=self.patron_dismantled_reves,
            patron_dismantled_nids=self.patron_dismantled_nids,
            patron_dismantled_by_turn=tuple(self.patron_dismantled_by_turn),
            patron_sommeil_alignments_broken=self.patron_sommeil_alignments_broken,
            patron_head_reves_dismantled=self.patron_head_reves_dismantled,
            repousse_recall_reves_rank1=self.repousse_recall_reves_rank1,
            patron_rank1_reves_dismantled=self.patron_rank1_reves_dismantled,
            sommeil_rank1_waiting_turns=self.sommeil_rank1_waiting_turns,
            g13_depot_uses=self.g13_depot_uses,
            g13_parcel_uses=self.g13_parcel_uses,
            nid_deploy_bug=self.nid_deploy_bug,
            nid_deploy_foret=self.nid_deploy_foret,
            da_parade_avec_insectes=self.da_parade_avec_insectes,
            insectes_foret_unused_end=ed_ins_foret,
            bugs_unused_end=ed_bugs,
        )

    def edited_horizon_or_final(self, final_res: GameOver) -> EditedHorizonSnapshot:
        """Retourne l'instantané du jeu édité (arrêt anticipé si survenu, sinon fin réelle Tour 8)."""
        if self.edited_horizon is not None:
            return self.edited_horizon
        s = self.summary()
        return EditedHorizonSnapshot(
            had_early_victory=False,
            tour_fin=final_res.tour_fin,
            cause_fin=final_res.cause_fin,
            score_arbres=final_res.score_arbres,
            ratio_arbres=final_res.ratio_arbres,
            arbres_communs=self.arbres_communs_fin,
            ratio_arbres_communs=self.ratio_arbres_communs,
            arbres_repousse_finale=self.da_arbres_repousse_finale,
            total_physical_ops=s.total_physical_ops,
            total_player_decisions=s.total_player_decisions,
            fiddliness_ratio=s.fiddliness_ratio,
            mem_debt_score=s.mem_debt_score,
            power_tokens_end_game=self.power_tokens_end_game,
            blue_tokens_end_game=self.blue_tokens_end_game,
            trees_cut_act1=self.trees_cut_act1,
            trees_cut_act2=self.trees_cut_act2,
            repousse_recall_completed=self.repousse_recall_completed,
            repousse_recall_orphans=self.repousse_recall_orphans,
            repousse_recall_gardiens=self.repousse_recall_gardiens,
            repousse_recall_reves=self.repousse_recall_reves,
            repousse_recall_nids=self.repousse_recall_nids,
            repousse_recall_reve_collisions=self.repousse_recall_reve_collisions,
            repousse_recall_completed_by_turn=tuple(self.repousse_recall_completed_by_turn),
            repousse_recall_orphans_by_turn=tuple(self.repousse_recall_orphans_by_turn),
            patron_case_a_total=self.patron_case_a_total,
            patron_case_a_ext0=self.patron_case_a_ext0,
            patron_case_a_ext1=self.patron_case_a_ext1,
            patron_case_a_ext2=self.patron_case_a_ext2,
            patron_case_a_by_turn=tuple(self.patron_case_a_by_turn),
            patron_case_b_total=self.patron_case_b_total,
            patron_case_b_by_turn=tuple(self.patron_case_b_by_turn),
            patron_oiseau_seen=self.patron_oiseau_seen,
            patron_oiseau_kept=self.patron_oiseau_kept,
            patron_oiseau_returned=self.patron_oiseau_returned,
            patron_dismantled_total=self.patron_dismantled_total,
            patron_dismantled_act1=self.patron_dismantled_act1,
            patron_dismantled_act2=self.patron_dismantled_act2,
            patron_dismantled_gardiens=self.patron_dismantled_gardiens,
            patron_dismantled_reves=self.patron_dismantled_reves,
            patron_dismantled_nids=self.patron_dismantled_nids,
            patron_dismantled_by_turn=tuple(self.patron_dismantled_by_turn),
            patron_sommeil_alignments_broken=self.patron_sommeil_alignments_broken,
            patron_head_reves_dismantled=self.patron_head_reves_dismantled,
            repousse_recall_reves_rank1=self.repousse_recall_reves_rank1,
            patron_rank1_reves_dismantled=self.patron_rank1_reves_dismantled,
            sommeil_rank1_waiting_turns=self.sommeil_rank1_waiting_turns,
            g13_depot_uses=self.g13_depot_uses,
            g13_parcel_uses=self.g13_parcel_uses,
            nid_deploy_bug=self.nid_deploy_bug,
            nid_deploy_foret=self.nid_deploy_foret,
            da_parade_avec_insectes=self.da_parade_avec_insectes,
            insectes_foret_unused_end=self.ok_insectes_foret_unused_end,
            bugs_unused_end=self.ok_bugs_unused_end,
        )

    def on_machine_strike(self, _state: GameState, _ray: int, eligible_laws_count: int) -> None:
        """Enregistre le nombre de MOD_LOI_DU_COEUR actifs et éligibles sur le rayon frappé."""
        self.strike_count += 1
        self._turn_strikes += 1
        self.strike_law_sum += eligible_laws_count
        self.law_stack_max = max(self.law_stack_max, eligible_laws_count)

    def record_physical_ops(self, _state: GameState, count: int) -> None:
        """Ajoute `count` manipulations physiques de pions/jetons/cartes pour le tour courant."""
        if count > 0:
            self.turn_physical_ops += count
            self.total_physical_ops += count

    def record_player_decision(self, _state: GameState, _seat: int) -> None:
        """Enregistre +1 décision joueur durant le tour courant."""
        self.turn_player_decisions += 1
        self.total_player_decisions += 1

    def on_gardien_sweep(
        self,
        state: GameState,
        *,
        repasses: int,
        opened: int,
        in_combat: bool,
        opened_in_later_pass: int = 0,
    ) -> None:
        """Enregistre une fenêtre d'activation directe sur la Piste-horloge."""
        self.interrupt_windows_count += 1
        self.cascade_sweeps += repasses
        self.gardiens_opened_total += opened
        if opened > 0 and not state.post_early_victory:
            self.v74_causal_combos += opened + max(0, opened_in_later_pass)
        if opened_in_later_pass > 0:
            self.ok_cascade_second_pass_sweeps += 1
        if in_combat and opened > 0:
            self.mid_combat_interrupts += opened

    def on_gardien_bets_resolved(
        self, _state: GameState, *, bets_won: int, bets_lost: int
    ) -> None:
        self.gardien_bets_won += bets_won
        self.gardien_bets_lost += bets_lost

    def on_reveil_attempt(self, state: GameState) -> None:
        """Enregistre un tour éligible à l'Éveil « La Forêt tient » (Tours 5–7, >= A+1 Gardiens en piste)."""
        self.reveil_attempts += 1
        self._turn_reveil_active = True
        g_on_track = state.count_gardiens_on_track()
        def_parade = 1 if state.get_gardien_at_case(TRIG_PARADE)[0] > 0 else 0
        def_alerte = 1 if state.get_gardien_at_case(TRIG_ALERTE)[0] > 0 else 0
        def_reve = 0
        def1_for = 0
        def2_for = 0
        def_dep = 0
        def_lis = 0
        for s in range(state.cfg.n_players):
            for def_idx in (0, 1):
                kind, _a, _b, _c = state.decode_def_loc(state.get_player_def_loc_raw(s, def_idx))
                if kind in ("REVE_ACTIVATION", "REVE_ACTIVATION_CONSUMED"):
                    def_reve += 1
                elif kind == "FORET":
                    if def_idx == 0:
                        def1_for += 1
                    else:
                        def2_for += 1
                elif kind == "DEPOT":
                    def_dep += 1
                elif kind == "LISIERE":
                    def_lis += 1
        self._turn_def_snap = (
            state.tour,
            g_on_track,
            def_parade,
            def_alerte,
            max(0, g_on_track - def_alerte),
            g_on_track,
            def_reve,
            def1_for,
            def2_for,
            def_dep,
            def_lis,
        )

    def on_reveil_failure(self, _state: GameState) -> None:
        """Enregistre explicitement l'échec d'une tentative d'Éveil."""
        self.reveil_failures += 1

    def on_bouclier_lisiere_save(self, count: int = 1) -> None:
        """Enregistre le nombre de Gardiens sauvés du retour en lisière par Bouclier de lisière en 5.3."""
        if count > 0:
            self.bouclier_lisiere_saves += count
            self.ok_bouclier_saves += count

    def on_trigger_lit(self, case_num: int) -> None:
        """Enregistre l'allumage de chacune des 6 cases déclencheurs 1..6 durant le tour."""
        if 1 <= case_num <= TRACK_LEN:
            self._turn_trig_lit_mask |= 1 << (case_num - 1)

    def on_reve_activated(self, count: int = 1) -> None:
        """Enregistre une ouverture de Rêve activée en Étape 3.2."""
        if count > 0:
            self.reves_activated += count
            self._turn_reves_opened += count

    def on_machines_cancelled_by_reve(self, count: int) -> None:
        """Enregistre les cartes Machine annulées par un Rêve activé en Étape 3.2."""
        if count > 0:
            self.machines_cancelled_by_reve += count
            self.da_reve_annulation += count

    def on_machines_bypassed_inactive_reve(self, count: int) -> None:
        """Enregistre les cartes Machine exécutant la Tactique imprimée sous un Rêve inactif."""
        if count > 0:
            self.machines_bypassed_inactive_reve += count

    def on_defense_parade_classique(self, count: int = 1) -> None:
        """Enregistre les frappes parées par Défenseurs seuls (ou parade auto Jaguar/Harpie)."""
        if count > 0:
            self.da_parade_classique += count

    def on_defense_piege(self, count: int = 1) -> None:
        """Enregistre les frappes neutralisées par un Piège armé en 5.1/5.2."""
        if count > 0:
            self.da_piege += count

    def on_defense_parade_avec_insectes(self, count: int = 1) -> None:
        """Enregistre les frappes parées via Parade classique en défaussant >= 1 Insecte."""
        if count > 0:
            self.da_parade_avec_insectes += count

    def on_defense_sabotage_revele(self, count: int = 1) -> None:
        """Enregistre les cartes Sabotage révélées en 3.2 (activation machine neutralisée)."""
        if count > 0:
            self.da_sabotage_revele += count

    def on_defense_bug_deviation(self, count: int = 1) -> None:
        """Enregistre les déviations de dé M par Insecte sur la Piste des Tactiques en 3.2."""
        if count > 0:
            self.da_insecte_bug_deviation += count
            self.record_tile_activation("SLOT_BUG_CERVEAU", count)

    def on_defense_repousse_finale(self, trees_regrown: int) -> None:
        """Enregistre le nombre total d'Arbres repoussés depuis les Souches en fin de partie."""
        if trees_regrown > 0:
            self.da_arbres_repousse_finale += trees_regrown

    def on_end_turn(self, state: GameState, *, game_over: bool) -> None:
        """Clôture le ratio `physical_ops / max(1, decisions_joueurs)` du tour écoulé."""
        if not game_over and state.tour == 4 and self.act1_reached == 0:
            self.power_tokens_end_act1 = state.total_power_tokens_plateau()
            self.blue_tokens_end_act1 = state.total_blue_tokens_plateau()
            init_tot = state.cfg.n_players * sum(state.cfg.dotation_arbres)
            self.arbres_end_act1 = state.total_arbres_plateau()
            self.ratio_arbres_end_act1 = (
                self.arbres_end_act1 / init_tot if init_tot > 0 else 0.0
            )
            self.act1_reached = 1
            if not state.post_early_victory:
                self.v74_trees_end_t4 = self.arbres_end_act1
                self.v74_t4_observed = True
        elif game_over and state.tour == 4 and not self.v74_t4_observed and self.edited_horizon is None:
            self.v74_trees_end_t4 = state.total_arbres_plateau()
            self.v74_t4_observed = True
        if self._turn_closed and game_over:
            return
        if self.turn_physical_ops > 0 or self.turn_player_decisions > 0:
            if not state.post_early_victory or self.edited_horizon is None:
                self.v74_phys_ops_by_turn.append(self.turn_physical_ops)
            ratio = self.turn_physical_ops / max(1, self.turn_player_decisions)
            self.sum_turn_fiddliness += ratio
            self.turns_measured += 1
            self.turn_physical_ops = 0
            self.turn_player_decisions = 0
        if game_over:
            self._turn_closed = True

    def summary(self) -> TelemetrySummary:
        """Retourne l'instantané immuable des capteurs de la partie."""
        pending_turns = self.turns_measured
        pending_sum_fidd = self.sum_turn_fiddliness
        if not self._turn_closed and (self.turn_physical_ops > 0 or self.turn_player_decisions > 0):
            pending_sum_fidd += self.turn_physical_ops / max(1, self.turn_player_decisions)
            pending_turns += 1

        law_mean = (self.strike_law_sum / self.strike_count) if self.strike_count > 0 else 0.0
        fidd_mean = (pending_sum_fidd / pending_turns) if pending_turns > 0 else 0.0
        gard_win_mean = (
            self.gardiens_opened_total / self.interrupt_windows_count
            if self.interrupt_windows_count > 0
            else 0.0
        )
        return TelemetrySummary(
            mem_debt_score=self.mem_debt_score,
            law_stack_mean=law_mean,
            law_stack_max=self.law_stack_max,
            fiddliness_ratio=fidd_mean,
            cascade_sweeps=self.cascade_sweeps,
            mid_combat_interrupts=self.mid_combat_interrupts,
            gardiens_opened_total=self.gardiens_opened_total,
            interrupt_windows_count=self.interrupt_windows_count,
            gardiens_per_window_mean=gard_win_mean,
            total_physical_ops=self.total_physical_ops,
            total_player_decisions=self.total_player_decisions,
            turns_measured=pending_turns,
            reveil_attempts=self.reveil_attempts,
            reveil_failures=self.reveil_failures,
            gardien_bets_won=self.gardien_bets_won,
            gardien_bets_lost=self.gardien_bets_lost,
            bouclier_lisiere_saves=self.bouclier_lisiere_saves,
            reves_activated=self.reves_activated,
            machines_cancelled_by_reve=self.machines_cancelled_by_reve,
            machines_bypassed_inactive_reve=self.machines_bypassed_inactive_reve,
            da_parade_classique=self.da_parade_classique,
            da_piege=self.da_piege,
            da_parade_avec_insectes=self.da_parade_avec_insectes,
            da_reve_annulation=self.da_reve_annulation,
            da_sabotage_revele=self.da_sabotage_revele,
            da_insecte_bug_deviation=self.da_insecte_bug_deviation,
            da_arbres_repousse_finale=self.da_arbres_repousse_finale,
            power_tokens_end_act1=self.power_tokens_end_act1,
            act1_reached=self.act1_reached,
            power_tokens_end_game=self.power_tokens_end_game,
            charge_gains=self.charge_gains,
            charge_gains_act1=self.charge_gains_act1,
            charge_gains_act2=self.charge_gains_act2,
            furtivite_1_rive_turns=self.furtivite_1_rive_turns,
            ok_furt_rive_piege=self.ok_furt_rive_piege,
            ok_furt_rive_sabotage=self.ok_furt_rive_sabotage,
            ok_furt_rive_piege_lost=self.ok_furt_rive_piege_lost,
            ok_furt_rive_sabotage_lost=self.ok_furt_rive_sabotage_lost,
            ok_furt_orphan_pawns=self.ok_furt_orphan_pawns,
            ok_furt_failed_binomes=self.ok_furt_failed_binomes,
            ok_furt_multi_rive_turns=self.ok_furt_multi_rive_turns,
            ok_pieges_placed=self.ok_pieges_placed,
            ok_pieges_triggered=self.ok_pieges_triggered,
            ok_pieges_unused_end=self.ok_pieges_unused_end,
            ok_pont_routier_jumps=self.ok_pont_routier_jumps,
            ok_routes_created=self.ok_routes_created,
            ok_repli_bordure=self.ok_repli_bordure,
            ok_repli_coeur_exception=self.ok_repli_coeur_exception,
            ok_retrait_definitif_machine=self.ok_retrait_definitif_machine,
            ok_abatteuse_ratissage_0_arbre=self.ok_abatteuse_ratissage_0_arbre,
            ok_contact_nid_renvois=self.ok_contact_nid_renvois,
            ok_contact_nid_insectes_perdus=self.ok_contact_nid_insectes_perdus,
            ok_penurie_cartes_machine=self.ok_penurie_cartes_machine,
            ok_charge_activations=self.ok_charge_activations,
            ok_charge_zero_gain=self.ok_charge_zero_gain,
            ok_charge_zero_gain_parried=self.ok_charge_zero_gain_parried,
            ok_charge_zero_gain_barren=self.ok_charge_zero_gain_barren,
            ok_ratissage_entries_6_3=self.ok_ratissage_entries_6_3,
            ok_ratissage_activations=self.ok_ratissage_activations,
            ok_sabotage_acquired=self.ok_sabotage_acquired,
            ok_sabotage_unrevealed_end=self.ok_sabotage_unrevealed_end,
            ok_mig_moves=self.ok_mig_moves,
            ok_mig_wasted_end=self.ok_mig_wasted_end,
            ok_bugs_unused_end=self.ok_bugs_unused_end,
            ok_colonie_unused_end=self.ok_colonie_unused_end,
            ok_insectes_foret_unused_end=self.ok_insectes_foret_unused_end,
            ok_bouclier_saves=self.ok_bouclier_saves,
            ok_gardien_return_lisiere=self.ok_gardien_return_lisiere,
            ok_gardien_face2_upgrades=self.ok_gardien_face2_upgrades,
            ok_cascade_case4_openings=self.ok_cascade_case4_openings,
            ok_cascade_second_pass_sweeps=self.ok_cascade_second_pass_sweeps,
            ok_tour8_blocked_sommeil=self.ok_tour8_blocked_sommeil,
            ok_tour8_blocked_eveil=self.ok_tour8_blocked_eveil,
            ok_liberation_batisseur_3j=self.ok_liberation_batisseur_3j,
            ok_def1_global_fallback=self.ok_def1_global_fallback,
            ok_impasse_totale=self.ok_impasse_totale,
            dil_bug_passer=self.dil_bug_passer,
            dil_bug_minus=self.dil_bug_minus,
            dil_bug_plus=self.dil_bug_plus,
            dil_mig_stay=self.dil_mig_stay,
            dil_mig_foret=self.dil_mig_foret,
            dil_mig_bug=self.dil_mig_bug,
            dil_mig_colonie=self.dil_mig_colonie,
            dil_def1_foret=self.dil_def1_foret,
            dil_def1_lisiere=self.dil_def1_lisiere,
            dil_def1_furtivite=self.dil_def1_furtivite,
            dil_def1_reve=self.dil_def1_reve,
            dil_def2_foret=self.dil_def2_foret,
            dil_def2_lisiere=self.dil_def2_lisiere,
            dil_def2_furtivite=self.dil_def2_furtivite,
            dil_def2_reve=self.dil_def2_reve,
            dil_def2_gardien=self.dil_def2_gardien,
            dil_step2_turns_with_move=self.dil_step2_turns_with_move,
            dil_step2_turns_zero_move=self.dil_step2_turns_zero_move,
            dil_ordre_constr_3_1=self.dil_ordre_constr_3_1,
            dil_ordre_nid_4_2=self.dil_ordre_nid_4_2,
            dil_ordre_att_5_1=self.dil_ordre_att_5_1,
            dil_ordre_rat_5_2=self.dil_ordre_rat_5_2,
            dil_gardien_c1=self.dil_gardien_c1,
            dil_gardien_c2=self.dil_gardien_c2,
            dil_gardien_c3=self.dil_gardien_c3,
            dil_gardien_c4=self.dil_gardien_c4,
            dil_gardien_c5=self.dil_gardien_c5,
            dil_gardien_c6=self.dil_gardien_c6,
            rs_count=self.rs_count,
            rs_tour=self.rs_tour,
            rs_ratio_arbres_bp=self.rs_ratio_arbres_bp,
            rs_t1=self.rs_t1,
            rs_t2=self.rs_t2,
            rs_t3=self.rs_t3,
            rs_t4=self.rs_t4,
            rs_t5=self.rs_t5,
            rs_t6=self.rs_t6,
            rs_t7=self.rs_t7,
            rs_t8=self.rs_t8,
            rs_def_gardien=self.rs_def_gardien,
            rs_def_parade=self.rs_def_parade,
            rs_def_resonance=self.rs_def_resonance,
            rs_def_other_cases=self.rs_def_other_cases,
            rs_distinct_gardiens_bet=self.rs_distinct_gardiens_bet,
            rs_def_reve=self.rs_def_reve,
            rs_def1_foret=self.rs_def1_foret,
            rs_def2_foret=self.rs_def2_foret,
            rs_def_furtivite=self.rs_def_furtivite,
            rs_def_lisiere=self.rs_def_lisiere,
            rs_cards_sabotage=self.rs_cards_sabotage,
            rs_cards_none=self.rs_cards_none,
            rs_cards_machine=self.rs_cards_machine,
            rs_cancelled_reve=self.rs_cancelled_reve,
            rs_bound_tactique=self.rs_bound_tactique,
            rs_ratissage_active=self.rs_ratissage_active,
            rs_machines_retired=self.rs_machines_retired,
            rs_machines_attacked=self.rs_machines_attacked,
            rs_reves_on_track=self.rs_reves_on_track,
            rs_reves_opened=self.rs_reves_opened,
            rs_trig1_lit=self.rs_trig1_lit,
            rs_trig2_lit=self.rs_trig2_lit,
            rs_trig3_lit=self.rs_trig3_lit,
            rs_trig4_lit=self.rs_trig4_lit,
            rs_trig5_lit=self.rs_trig5_lit,
            rs_trig6_lit=self.rs_trig6_lit,
            rs_sabotage_in_deck=self.rs_sabotage_in_deck,
            rs_strikes=self.rs_strikes,
            rs_pre_insects=self.rs_pre_insects,
            rs_pre_pieges=self.rs_pre_pieges,
            rs_insects_spent=self.rs_insects_spent,
            rs_pieges_triggered=self.rs_pieges_triggered,
            rs_cat_zero_strikes=self.rs_cat_zero_strikes,
            rs_cat_piege=self.rs_cat_piege,
            rs_cat_insects_no_piege=self.rs_cat_insects_no_piege,
            rs_cat_pure_def_or_empty=self.rs_cat_pure_def_or_empty,
            rf_count=self.rf_count,
            rf_tour=self.rf_tour,
            rf_def_gardien=self.rf_def_gardien,
            rf_def_parade=self.rf_def_parade,
            rf_def_resonance=self.rf_def_resonance,
            rf_def_other_cases=self.rf_def_other_cases,
            rf_distinct_gardiens_bet=self.rf_distinct_gardiens_bet,
            rf_def_reve=self.rf_def_reve,
            rf_def1_foret=self.rf_def1_foret,
            rf_def2_foret=self.rf_def2_foret,
            rf_cards_sabotage=self.rf_cards_sabotage,
            rf_cancelled_reve=self.rf_cancelled_reve,
            rf_bound_tactique=self.rf_bound_tactique,
            rf_ratissage_active=self.rf_ratissage_active,
            rf_machines_attacked=self.rf_machines_attacked,
            rf_strikes=self.rf_strikes,
            rf_insects_spent=self.rf_insects_spent,
            rf_pieges_triggered=self.rf_pieges_triggered,
            rf_reves_on_track=self.rf_reves_on_track,
            rf_reves_opened=self.rf_reves_opened,
            rf_trig1_lit=self.rf_trig1_lit,
            rf_trig2_lit=self.rf_trig2_lit,
            rf_trig3_lit=self.rf_trig3_lit,
            rf_trig4_lit=self.rf_trig4_lit,
            rf_trig5_lit=self.rf_trig5_lit,
            rf_trig6_lit=self.rf_trig6_lit,
            rf_sabotage_in_deck=self.rf_sabotage_in_deck,
            tile_activations=tuple(sorted(self.tile_activations.items())),
        )

    def v74_summary(self) -> V74TelemetrySummary:
        """Retourne l'instantané immuable des capteurs du Référentiel v7.4 (`I1..I11`)."""
        r1_cnt = 0
        m_r = self.v74_reves_reached_rank1_mask
        while m_r:
            m_r &= m_r - 1
            r1_cnt += 1
        return V74TelemetrySummary(
            table_audit_checks=self.v74_table_audit_checks,
            table_audit_violations=self.v74_table_audit_violations,
            phys_ops_by_turn=tuple(self.v74_phys_ops_by_turn),
            op_duo_1p1=self.v74_op_duo_1p1,
            op_solo_2p0=self.v74_op_solo_2p0,
            parries_multi_peuple=self.v74_parries_multi_peuple,
            parries_parcel_total=self.v74_parries_parcel_total,
            def2_international=self.v74_def2_international,
            def2_foret_allied_ray=self.v74_def2_foret_allied_ray,
            def2_foret_total=self.v74_def2_foret_total,
            def2_total_placed=self.v74_def2_total_placed,
            orphan_1_2_total=self.v74_orphan_1_2_total,
            tile_constructions=tuple(sorted(self.tile_constructions.items())),
            tile_rooted_counts=tuple(sorted(self.tile_rooted_counts.items())),
            tile_springboard_counts=tuple(sorted(self.tile_springboard_counts.items())),
            repousse_printed_cap_total=self.v74_repousse_printed_cap_total,
            clock_icon_turns_lit=tuple(self.v74_clock_icon_turns_lit),
            clock_turns_observed=self.v74_clock_turns_observed,
            causal_combos=self.v74_causal_combos,
            blank_tile_activations=self.v74_blank_tile_activations,
            active_turns_act1=self.v74_active_turns_act1,
            active_turns_act2=self.v74_active_turns_act2,
            raw_pressure_act1=self.v74_raw_pressure_act1,
            raw_pressure_act2=self.v74_raw_pressure_act2,
            strike_seuil_sum_act1=self.v74_strike_seuil_sum_act1,
            strike_seuil_cnt_act1=self.v74_strike_seuil_cnt_act1,
            strike_seuil_sum_act2=self.v74_strike_seuil_sum_act2,
            strike_seuil_cnt_act2=self.v74_strike_seuil_cnt_act2,
            razor_margin_strikes=self.v74_razor_margin_strikes,
            evaluated_parcel_strikes=self.v74_evaluated_parcel_strikes,
            unpredictable_0b_cuts=self.v74_unpredictable_0b_cuts,
            second_strike_couche_exposures=self.v74_second_strike_couche_exposures,
            routes_end_total=self.v74_routes_end_total,
            routes_p5_end=self.v74_routes_p5_end,
            simultaneous_sommeil_eveil=self.v74_simultaneous_sommeil_eveil,
            eveil_quota_turns=self.v74_eveil_quota_turns,
            eveil_zero_breach_given_quota_turns=self.v74_eveil_zero_breach_given_quota_turns,
            reve_slides_total=self.v74_reve_slides_total,
            reve_turns_on_track=self.v74_reve_turns_on_track,
            reves_reached_rank1_count=r1_cnt,
            trees_end_t4=self.v74_trees_end_t4,
            t4_observed=self.v74_t4_observed,
        )

