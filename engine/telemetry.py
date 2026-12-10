"""Collecteur télémétrique V8.0 : audit physique continu M11.1 (Section 12), capteur de gestes constant M11.2, Référentiel C1–C6 & diagnostics Pré-Chantier Tuiles (100 % stdlib PyPy 3.11)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, NamedTuple, Protocol, runtime_checkable

from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    DEF_LOC_SABOTEUR_PARAVENT,
    DEF_LOC_SABOTEUR_SAC,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MARKER_MACHINE_TOKEN,
    MARKER_PATRON_TOKEN,
    STEP_0_SETUP,
    STEP_1_2_DEAL,
    STEP_1_3_DICE,
    STEP_1_4_VIGIE,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_4_1_ENGAGEMENT,
    STEP_4_2_SABOTAGES,
    STEP_4_3_ESSAIM,
    STEP_4_4_REVES,
    STEP_5_1_ATTACKS,
    STEP_6_1_ACCALMIE,
    STEP_6_2_BILAN,
    STEP_6_3_MENAGE,
    STEP_GAME_OVER,
    SYNERGY_META,
    TRACK_LEN,
    V9_CASE_TO_TRIG,
    V9_TRIG_ENTRAIDE,
    GameState,
    act_of_tour,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_saboteur_card,
    v9_gardien_trigger_of_tile,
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
    "V80TelemetrySummary",
    "audit_physical_table_state",
    "compute_physical_table_state_hash",
    "count_active_transient_modifiers",
)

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


def count_active_transient_modifiers(_state: GameState) -> int:
    """En V8 scellé, 100 % des états actifs sont matérialisés physiquement sur la table (`mem_debt == 0`)."""
    return 0


def compute_physical_table_state_hash(state: GameState) -> str:
    """Empreinte SHA-256 canonique de l'état physique complet de la table V8."""
    return hashlib.sha256(state.raw_used_bytes()).hexdigest()


def audit_physical_table_state(state: GameState) -> list[str]:
    """Vérifie tous les invariants physiques de la Section 12 des Règles du Cœur V8 (`M11.1`, 0 défaut exigé)."""
    errors: list[str] = []
    n = state.cfg.n_players
    p_max = state.cfg.p_max

    # 1. Forêt & Dernier Rempart
    for r in range(n):
        razed = state.is_ray_razed(r)
        dr = state.dernier_rempart_of_ray(r)
        if razed and dr is not None:
            errors.append(f"Rayon {r} rasé mais Dernier Rempart={dr}")
        if (not razed) and dr is None:
            errors.append(f"Rayon {r} non rasé mais Dernier Rempart=None")
        for p in range(1, p_max + 1):
            a = state.get_parcel_arbres(r, p)
            s = state.get_parcel_souches(r, p)
            cap = state.cfg.parcel_token_cap(p)
            if a + s > cap:
                errors.append(f"Parcelle ({r},{p}) dépasse sa dotation ({a}+{s} > {cap})")
            if state.is_route_forestiere(r, p):
                if state.machines_on_parcel(r, p):
                    errors.append(f"Machine présente sur Route Forestière ({r},{p})")
                if state.get_parcel_defenseurs(r, p) > 0:
                    errors.append(f"Défenseur présent sur Route Forestière ({r},{p})")
                if state.get_parcel_insectes(r, p) > 0:
                    errors.append(f"Insecte présent sur Route Forestière ({r},{p})")
                if state.get_parcel_piege(r, p) != 0:
                    errors.append(f"Piège présent sur Route Forestière ({r},{p})")
                if state.get_parcel_nid(r, p)[0] != 0:
                    errors.append(f"Nid présent sur Route Forestière ({r},{p})")

    # 2..7 : Branche dédiée Cœur V9.0 vs Cœur V8.0/V8.1
    if state.cfg.is_v90:
        return _audit_physical_table_state_v90(state, errors)

    # 2. Piste des tactiques & Défenseurs en Étape 5 (V8.0 / V8.1)
    if state.step in (STEP_6_1_ACCALMIE, STEP_6_3_MENAGE):
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if state.get_machine_engaged_col(r, mt) != 0:
                    errors.append(f"Marqueur machine ({r},{mt}) non retiré après l'Étape 5")

    if state.step == STEP_5_1_ATTACKS:
        for s in range(n):
            for d_idx in (0, 1):
                raw = state.get_player_def_loc_raw(s, d_idx)
                if raw != 0 and not (1 <= raw <= 30):
                    errors.append(
                        f"Défenseur ({s},{d_idx}) hors forêt à l'entrée en Étape 5 (raw={raw})"
                    )

    # 3. Unicité stricte des Pièges & Accessoires animaux
    croc_p = state.get_croc_parcel()
    seat_r = state.cfg.seat_of_peuple("R")
    seat_m = state.cfg.seat_of_peuple("M")
    seat_o = state.cfg.seat_of_peuple("O")

    if not state.cfg.accessories_enabled or seat_r is None:
        if croc_p is not None:
            errors.append("Croc présent alors que R est absent")
    else:
        if state.ray_has_personal_trap_in_reserve(seat_r) or state.ray_has_personal_trap(seat_r):
            errors.append("Piège personnel distinct présent sur le rayon de R")

    for r in range(n):
        if state.cfg.accessories_enabled and state.cfg.peuples[r] == "R":
            continue
        in_res = 1 if state.ray_has_personal_trap_in_reserve(r) else 0
        on_ray = sum(1 for p in range(1, p_max + 1) if state.get_parcel_personal_trap(r, p) == 1)
        if in_res + on_ray != 1:
            errors.append(f"Conservation Piège personnel violée sur rayon {r} ({in_res}+{on_ray}!=1)")

    for r in range(n):
        for p in range(1, p_max + 1):
            p_traps = state.get_parcel_personal_trap(r, p) + (1 if croc_p == (r, p) else 0)
            if p_traps > 1:
                errors.append(f"Plus d'1 Piège sur la parcelle ({r},{p})")

    if (not state.cfg.accessories_enabled or seat_m is None) and state.get_duel_parcel() is not None:
        errors.append("Duel présent alors que M est absent")

    if not state.cfg.accessories_enabled or seat_o is None:
        if state.vigie_ray is not None:
            errors.append("Vigie présente alors que O est absent")
    else:
        any_surviving = any(not state.is_ray_razed(r) for r in range(n))
        pending_vigie_reloc = any(
            isinstance(it, tuple)
            and len(it) >= 2
            and it[0] == "WAIT_DECISION"
            and getattr(it[1], "decision_type", "") == "OISEAU_VIGIE_RAYON_RASE"
            for it in state._continuation
        )
        if any_surviving and not pending_vigie_reloc:
            vr = state.vigie_ray
            if vr is None or state.is_ray_razed(vr):
                errors.append(f"Vigie invalide sur rayon rasé ou absente (vigie_ray={vr})")

    # 4. Circuits fermés (E = 3 Altérations, I = 5 Insectes) après STEP_0_SETUP
    if state.setup_done and state.step != STEP_0_SETUP:
        alt_total = state.count_alterations_on_machines() + state.alteration_reserve
        exp_alt = (
            state.cfg.v81_alterations_cap
            if (state.cfg.accessories_enabled and state.cfg.has_entites_peuple)
            else 0
        )
        if alt_total != exp_alt:
            errors.append(f"Circuit fermé Altérations violé : {alt_total} != {exp_alt}")

        ins_total = state.count_total_insects_on_board() + state.essaim_reserve
        exp_ins = (
            state.cfg.v81_essaim_cap
            if (state.cfg.accessories_enabled and state.cfg.has_insectes_peuple)
            else 0
        )
        if ins_total != exp_ins:
            errors.append(f"Circuit fermé Essaim violé : {ins_total} != {exp_ins}")

    # 5. Étanchéité A = 0
    if state.cfg.nb_animaux_sauvages == 0 and state.triggers_lit != 0:
        errors.append(f"Icônes allumées alors que A = 0 (triggers_lit={state.triggers_lit})")

    # 6. Le Patron & conservation exacte des jetons du sac
    if state.patron_dismantled_this_turn > 1:
        errors.append(f"Plus d'1 tuile démontée par Le Patron ce tour ({state.patron_dismantled_this_turn})")

    bag_cards = state.remaining_bag_cards()
    disc_cards = state.turn_discard_cards()
    hand_cards = [
        state.get_player_hand(s)[0]
        for s in range(n)
        if state.get_player_hand(s)[0] != CARD_NONE
    ]
    marker_cards: list[int] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mk = state.get_machine_marker_kind(r, mt)
            if mk == MARKER_MACHINE_TOKEN:
                marker_cards.append(machine_card_code(r, mt))
            elif mk == MARKER_PATRON_TOKEN:
                marker_cards.append(CARD_PATRON)

    all_visible_and_bag = list(bag_cards) + list(disc_cards) + hand_cards + marker_cards
    if state.tour == 1 and CARD_PATRON in all_visible_and_bag:
        errors.append("Jeton Le Patron présent dans le circuit dès le Tour 1")
    if state.tour >= 2 and all_visible_and_bag.count(CARD_PATRON) != 1:
        errors.append(
            f"Conservation du jeton Le Patron violée au Tour {state.tour} "
            f"(count={all_visible_and_bag.count(CARD_PATRON)})"
        )

    sab_total = state.campement_sabotage_stock + all_visible_and_bag.count(CARD_SABOTAGE)
    if sab_total != state.sabotages_total_in_game:
        errors.append(
            f"Conservation Sabotages violée : {sab_total} != {state.sabotages_total_in_game}"
        )

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mc = machine_card_code(r, mt)
            c_cnt = all_visible_and_bag.count(mc) + (1 if state.is_machine_token_boxed(r, mt) else 0)
            if c_cnt != 1:
                errors.append(
                    f"Conservation jeton Machine ({r},{mt}) violée : count={c_cnt}"
                )

    # 7. Spécificités physiques V8.1 (zéro posture, loi universelle 2 places, Campement T1)
    if state.cfg.is_v81:
        for s in range(n):
            for d_idx in (0, 1):
                if state.is_defender_couche(s, d_idx):
                    errors.append(f"Défenseur ({s},{d_idx}) couché interdit en V8.1")
        camp_cnt = len(state.list_defenders_on_depot())
        if camp_cnt > 2:
            errors.append(f"Plus de 2 Défenseurs sur Le Campement en V8.1 ({camp_cnt})")
        for slot_idx in range(len(state.cfg.lisiere_slots)):
            lis_cnt = len(state.list_defenders_on_lisiere(slot_idx))
            if lis_cnt > 2:
                errors.append(
                    f"Plus de 2 Défenseurs sur la tuile frontière {slot_idx} en V8.1 ({lis_cnt})"
                )
        for c in range(1, TRACK_LEN + 1):
            defs_c = len(state.list_defenders_on_reve_case(c))
            if state.get_reve_num_at_col(c) == 0 and defs_c > 0:
                errors.append(f"Défenseur sur colonne Rêve {c} vide ({defs_c})")
            if defs_c > 2:
                errors.append(f"Plus de 2 Défenseurs sur Rêve colonne {c} en V8.1 ({defs_c})")
        if (
            state.setup_done
            and state.tour == 1
            and state.step < STEP_3_1_CONSTRUCT
            and state.campement_sabotage_stock != n
        ):
            errors.append(
                f"Tour 1 avant Campement : {state.campement_sabotage_stock} Sabotage(s) au Campement != {n}"
            )

    return errors


def _audit_physical_table_state_v90(state: GameState, errors: list[str]) -> list[str]:
    """Vérifie les invariants physiques de la Section 12 des Règles du Cœur V9.0."""
    n = state.cfg.n_players
    p_max = state.cfg.p_max

    # 1b. Dotation finie globale (11 * N pions)
    if state.total_arbres_plateau() + state.total_souches_plateau() > 11 * n:
        errors.append(
            f"Dotation globale > 11*N en V9.0 ({state.total_arbres_plateau()}+{state.total_souches_plateau()} > {11 * n})"
        )

    # 2. Horloge des 7 Tours & 6 Colonnes évolutives, zéro défausse, zéro Campement
    if not (1 <= state.tour <= 7):
        errors.append(f"Tour invalide en V9.0 : {state.tour}")
    elif state.step != STEP_6_3_MENAGE:
        exp_flipped = (1 << (state.tour - 1)) - 1
        actual_flipped = state.v9_col_flipped_mask & 0x3F
        if actual_flipped != exp_flipped:
            errors.append(
                f"Colonnes retournées incompatibles avec Tour {state.tour} : mask={actual_flipped:#x} != {exp_flipped:#x}"
            )

    disc_cards = state.turn_discard_cards()
    if disc_cards:
        errors.append(f"Défausse externe interdite en V9.0 : len={len(disc_cards)}")
    if state.campement_sabotage_stock != 0:
        errors.append(f"Stock Campement doit être nul en V9.0 ({state.campement_sabotage_stock})")
    if state.count_depot_defenders() != 0:
        errors.append(f"Défenseur présent sur Campement inexistant en V9.0 ({state.count_depot_defenders()})")

    if state.step in (STEP_6_1_ACCALMIE, STEP_6_2_BILAN, STEP_6_3_MENAGE, STEP_GAME_OVER):
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if state.get_machine_engaged_col(r, mt) != 0 or state.get_machine_marker_kind(r, mt) != 0:
                    errors.append(f"Marqueur machine ({r},{mt}) non nettoyé après Étape 4.B en V9.0")

    # 3. Sac opaque, Défenseurs saboteurs (50/51), loi des 2 places, zéro posture couchée
    bag_cards = state.remaining_bag_cards()
    hand_cards = [
        state.get_player_hand(s)[0]
        for s in range(n)
        if state.get_player_hand(s)[0] != CARD_NONE
    ]

    for s in range(n):
        sab_cycle_cnt = 0
        for d_idx in (0, 1):
            if state.is_defender_couche(s, d_idx):
                errors.append(f"Défenseur ({s},{d_idx}) couché interdit en V9.0")
            raw = state.get_player_def_loc_raw(s, d_idx)
            sab_code = saboteur_card_code(s, d_idx)
            if raw == DEF_LOC_SABOTEUR_SAC:
                sab_cycle_cnt += 1
                if bag_cards.count(sab_code) != 1:
                    errors.append(f"Défenseur ({s},{d_idx}) en sac absent du sac (code={sab_code})")
                if hand_cards.count(sab_code) != 0:
                    errors.append(f"Défenseur ({s},{d_idx}) en double entre sac et paravent")
            elif raw == DEF_LOC_SABOTEUR_PARAVENT:
                sab_cycle_cnt += 1
                if hand_cards.count(sab_code) != 1:
                    errors.append(f"Défenseur ({s},{d_idx}) sous paravent absent des mains (code={sab_code})")
                if bag_cards.count(sab_code) != 0:
                    errors.append(f"Défenseur ({s},{d_idx}) en double entre paravent et sac")
            else:
                if bag_cards.count(sab_code) != 0 or hand_cards.count(sab_code) != 0:
                    errors.append(f"Jeton Saboteur ({s},{d_idx}) encore au sac/paravent alors que raw={raw}")
                if raw != 0 and not (1 <= raw <= 48):
                    errors.append(f"Localisation Défenseur ({s},{d_idx}) invalide en V9.0 (raw={raw})")

            if state.step == STEP_5_1_ATTACKS and raw != 0 and not (1 <= raw <= 30) and not (43 <= raw <= 48) and raw != DEF_LOC_SABOTEUR_SAC:
                errors.append(f"Défenseur ({s},{d_idx}) invalide pendant passage 1->6 (raw={raw})")
            elif state.step in (STEP_6_1_ACCALMIE, STEP_6_2_BILAN) and raw != 0 and not (1 <= raw <= 30) and raw != DEF_LOC_SABOTEUR_SAC:
                errors.append(f"Défenseur ({s},{d_idx}) hors forêt/main/sac en Étape 5 (raw={raw})")

        if sab_cycle_cnt > 1:
            errors.append(f"Plus d'1 Défenseur du joueur {s} dans le cycle Sabotage ({sab_cycle_cnt})")
        if state.cfg.v90_disable_sabotage_sac and sab_cycle_cnt > 0:
            errors.append(f"Saboteur dans le sac alors que v90_disable_sabotage_sac=True (siège {s})")

    for c in bag_cards:
        if is_saboteur_card(c):
            os, od = unpack_saboteur_card(c)
            if os >= n or state.get_player_def_loc_raw(os, od) != DEF_LOC_SABOTEUR_SAC:
                errors.append(f"Carte saboteur orpheline au sac : {c}")
    for c in hand_cards:
        if is_saboteur_card(c):
            os, od = unpack_saboteur_card(c)
            if os >= n or state.get_player_def_loc_raw(os, od) != DEF_LOC_SABOTEUR_PARAVENT:
                errors.append(f"Carte saboteur orpheline sous paravent : {c}")

    for slot_idx in range(len(state.cfg.lisiere_slots)):
        if len(state.list_defenders_on_lisiere(slot_idx)) > 2:
            errors.append(f"Plus de 2 Défenseurs sur tuile frontière {slot_idx} en V9.0")
    for c in range(1, TRACK_LEN + 1):
        defs_c = len(state.list_defenders_on_reve_case(c))
        if state.get_reve_num_at_col(c) == 0 and defs_c > 0:
            errors.append(f"Défenseur sur colonne Rêve {c} vide ({defs_c})")
        if defs_c > 2:
            errors.append(f"Plus de 2 Défenseurs sur Rêve colonne {c} en V9.0 ({defs_c})")

    # 4. Le Patron & conservation des jetons Machine (0 Sabotage carte 13)
    if state.patron_dismantled_this_turn > 1:
        errors.append(f"Plus d'1 tuile démontée par Le Patron ce tour ({state.patron_dismantled_this_turn})")
    if state.patron_figurine_screen_seat is not None:
        errors.append(f"Patron sous paravent interdit en V9.0 (seat={state.patron_figurine_screen_seat})")

    marker_cards: list[int] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mk = state.get_machine_marker_kind(r, mt)
            if mk == MARKER_MACHINE_TOKEN:
                marker_cards.append(machine_card_code(r, mt))
            elif mk == MARKER_PATRON_TOKEN:
                errors.append(f"Marqueur Patron sur colonne interdit en V9.0 ({r},{mt})")

    all_bag_hand_markers = list(bag_cards) + hand_cards + marker_cards
    if CARD_SABOTAGE in all_bag_hand_markers:
        errors.append("Jeton Sabotage externe (13) interdit en V9.0")
    if CARD_PATRON in hand_cards:
        errors.append("Le Patron ne doit pas rester sous un paravent en V9.0")

    p_ray = state.patron_figurine_ray
    pending_patron_return = p_ray is not None and any(
        isinstance(it, tuple)
        and len(it) >= 2
        and it[0] in ("ATTACK_V9_PATRON", "APPLY_PATRON_DEMONTAGE_5_8")
        and it[1] == p_ray
        for it in state._continuation
    )
    if p_ray is not None and state.is_ray_razed(p_ray) and not pending_patron_return:
        errors.append(f"Figurine Le Patron devant un rayon déjà rasé ({p_ray})")
    patron_cnt = bag_cards.count(CARD_PATRON) + (1 if p_ray is not None else 0)
    if patron_cnt != 1:
        errors.append(f"Conservation du Patron violée en V9.0 (sac+rayon={patron_cnt} != 1)")

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mc = machine_card_code(r, mt)
            c_cnt = all_bag_hand_markers.count(mc) + (1 if state.is_machine_token_boxed(r, mt) else 0)
            if c_cnt != 1:
                errors.append(f"Conservation jeton Machine ({r},{mt}) violée en V9.0 : count={c_cnt}")

    # 5. Accessoires, Pièges R (0 Croc), Duel M, Vigie O, réserves E=3 / I=5
    if state.get_croc_parcel() is not None:
        errors.append("Croc présent alors qu'il est fusionné dans les Pièges de R en V9.0")
    for r in range(n):
        if state.ray_has_personal_trap_in_reserve(r):
            errors.append(f"Réserve de Piège personnel V8 présente sur rayon {r} en V9.0")
        for p in range(1, p_max + 1):
            if state.get_parcel_personal_trap(r, p) > 1:
                errors.append(f"Plus d'1 Piège sur parcelle ({r},{p})")

    seat_m = state.cfg.seat_of_peuple("M")
    seat_o = state.cfg.seat_of_peuple("O")
    if (not state.cfg.accessories_enabled or seat_m is None) and state.get_duel_parcel() is not None:
        errors.append("Duel présent alors que M est absent")

    if not state.cfg.accessories_enabled or seat_o is None:
        if state.vigie_ray is not None:
            errors.append("Vigie présente alors que O est absent")
    else:
        any_surviving = any(not state.is_ray_razed(r) for r in range(n))
        pending_vigie_reloc = any(
            isinstance(it, tuple)
            and len(it) >= 2
            and it[0] == "WAIT_DECISION"
            and getattr(it[1], "decision_type", "") == "OISEAU_VIGIE_RAYON_RASE"
            for it in state._continuation
        )
        if any_surviving and not pending_vigie_reloc:
            vr = state.vigie_ray
            if vr is None or state.is_ray_razed(vr):
                errors.append(f"Vigie invalide sur rayon rasé ou absente (vigie_ray={vr})")

    if state.setup_done and state.step != STEP_0_SETUP:
        r_traps_tot = state.count_r_traps_on_board() + state.r_trap_reserve
        if r_traps_tot != state.cfg.r_traps_cap:
            errors.append(f"Circuit fermé Pièges R violé : {r_traps_tot} != {state.cfg.r_traps_cap}")

        alt_total = state.count_alterations_on_machines() + state.alteration_reserve
        exp_alt = (
            state.cfg.v81_alterations_cap
            if (state.cfg.accessories_enabled and state.cfg.has_entites_peuple)
            else 0
        )
        if alt_total != exp_alt:
            errors.append(f"Circuit fermé Altérations violé : {alt_total} != {exp_alt}")

        ins_total = state.count_total_insects_on_board() + state.essaim_reserve
        exp_ins = (
            state.cfg.v81_essaim_cap
            if (state.cfg.accessories_enabled and state.cfg.has_insectes_peuple)
            else 0
        )
        if ins_total != exp_ins:
            errors.append(f"Circuit fermé Essaim violé : {ins_total} != {exp_ins}")

    # 6. Piste des Gardiens (3 déclencheurs x 2 emplacements) & étanchéité A = 0
    if state.cfg.nb_animaux_sauvages == 0:
        if state.triggers_lit != 0:
            errors.append(f"Déclencheurs allumés alors que A = 0 (triggers_lit={state.triggers_lit})")
        if state.count_gardiens_on_track() != 0:
            errors.append(f"Gardien présent sur piste alors que A = 0 ({state.count_gardiens_on_track()})")

    for c in range(1, TRACK_LEN + 1):
        g_num, _tilted = state.get_gardien_at_case(c)
        if g_num > 0:
            tid = f"G{g_num}"
            exp_trig = V9_CASE_TO_TRIG[c]
            actual_trig = v9_gardien_trigger_of_tile(tid)
            if actual_trig != exp_trig:
                errors.append(
                    f"Gardien {tid} sur case {c} (déclencheur {exp_trig} != {actual_trig})"
                )
            slot_idx = state.find_lisiere_slot_by_tile_id(tid)
            if slot_idx is None or state.get_lisiere_tile_state(slot_idx)[0] != LISIERE_CONSTRUCTED:
                errors.append(f"Gardien {tid} sur piste alors que statut frontière != CONSTRUCTED")

    return errors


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
    power_tokens_end_game: int = 0
    blue_tokens_end_game: int = 0
    trees_cut_act1: int = 0
    trees_cut_act2: int = 0
    trees_cut_act3: int = 0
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
    insect_token_ops: int = 0


@dataclass(frozen=True, slots=True)
class V80TelemetrySummary:
    """Synthèse complète des métriques du Référentiel V8 (C1–C6) et d'ingénierie Pré-Chantier Tuiles."""

    # Axe 1 — Légèreté, Pureté & Ockham du Cœur
    total_physical_ops: int
    total_player_decisions: int
    turns_measured: int
    phys_ops_by_turn: tuple[int, ...]
    insect_token_ops: int
    m11_1_violations: int
    total_strikes: int
    blank_strikes: int
    void_strikes: int
    max_column_markers: int
    column_markers_samples: tuple[int, ...]
    # 5 dilemmes natifs du Cœur (§ 2.3)
    oiseau_mixed_rolls_total: int
    oiseau_mixed_chose_march: int
    oiseau_mixed_chose_anchor: int
    vigie_decisions_total: int
    vigie_moved_count: int
    vigie_off_o_count: int
    accalmie_act2_both_legal: int
    accalmie_act2_chose_trap: int
    accalmie_act2_chose_root: int
    eclosion_adj_available_total: int
    eclosion_on_nid_count: int
    eclosion_on_adj_count: int
    inhalation_col1_total: int
    inhalation_col1_inhaled: int
    inhalation_col1_kept: int
    inhalation_col1_act2_total: int
    inhalation_col1_act2_inhaled: int
    inhalation_col1_act2_kept: int

    # Axe 2 — Solidarité, Paravent, Peuples & Patron
    def1_total_poses: int
    def1_local_poses: int
    ralliement_ally_def1_poses: int
    constructions_total: int
    cross_constructions: int
    trees_by_ray: tuple[int, ...]
    patron_visits: int
    patron_twin_strikes_act3: int
    patron_dismantled_total: int
    patron_dismantled_gardiens: int
    patron_dismantled_reves: int
    patron_dismantled_nids: int

    # Axe 3 — Dynamique des 3 Actes, Dernier Rempart & Moteurs de Peuples
    t5_reached: bool
    machines_alive_end_t5: int
    machines_p_ge_4_end_t5: int
    losses_act1_t1: int
    losses_act2_t2_5: int
    losses_act3_t6_8: int
    tokens_removed_act1: int
    tokens_removed_act2: int
    tokens_removed_act3: int
    effective_attacks_t1_5: int
    turns_t1_5: int
    effective_attacks_t6_8: int
    turns_t6_8: int
    coupes_rases_total: int
    debordements_horaire: int
    debordements_antihoraire: int
    rabattements_sur_place: int
    repousse_capacity_end: int
    stumps_before_repousse_end: int
    stumps_converted_end: int

    # Moteurs de Peuples (§ 4.3)
    insectes_born_total: int
    insectes_used_harcelement: int
    insectes_used_parade: int
    temps_3a_with_nid_turns: int
    temps_3a_reserve_empty_turns: int
    nids_built: int
    nids_rooted: int
    tambour_resolutions: int
    tambour_second_choke_useful: int
    tambour_act3_resolutions: int
    tambour_act3_second_choke_useful: int
    chant_resolutions: int
    chant_passe_muraille_useful: int
    envoutements_count: int
    envoutement_attempts: int
    envoutement_reserve_empty: int
    alterations_triggered: int
    duel_blocks_total: int
    duel_blocks_enter: int
    duel_blocks_leave: int
    machines_duel_blocked_ge_3_consec: int
    croc_bites: int
    croc_accalmie_poses: int
    croc_accalmie_ally_poses: int

    # Ingénierie Pré-Chantier Tuiles (Spectre 6 icônes & cycle des 30 emplacements X > Y)
    icon_lit_counts: tuple[int, ...]  # (Sabotage, Rêve, Insecte, Piégeage, Parade, Alerte)
    icon_gardien_tilts: tuple[int, ...]
    icon_gardien_rooted: tuple[int, ...]
    slots_built: tuple[str, ...]
    slots_rooted: tuple[str, ...]
    slots_dismantled_by_patron: tuple[str, ...]
    # Extensions V8.1 (valeurs par défaut pour rétrocompatibilité V8.0)
    machines_at_or_1_from_dr_end_t5: int = 0
    effective_attacks_t2_5: int = 0
    turns_t2_5: int = 0
    reve_mode_derive_1def_count: int = 0
    reve_mode_etouffement_2def_count: int = 0
    reve_mode_derive_2def_fallback_count: int = 0
    reve_auto_repousse_col1_count: int = 0
    marche_arriere_count: int = 0
    marche_arriere_parried_or_trapped: int = 0
    marche_arriere_breaches: int = 0
    marche_arriere_reculs_effectifs: int = 0
    marche_arriere_sur_place_rabattements: int = 0
    reve_col_rank_sum_end_t6: int = 0
    reve_active_count_end_t6: int = 0
    reve_rooted_end_t6: int = 0
    reve_col_rank_sum_end_t7: int = 0
    reve_active_count_end_t7: int = 0
    reve_rooted_end_t7: int = 0
    step5_decisions_non_patron_non_vigie: int = 0
    # Extensions V9.0 (valeurs par défaut pour rétrocompatibilité V8.0 / V8.1)
    v9_trigger_lit_counts: tuple[int, int, int] = (0, 0, 0)  # (Parade, Furtivité, Entraide)
    v9_trigger_gardien_tilts: tuple[int, int, int] = (0, 0, 0)
    v9_trigger_entraide_by_source: tuple[int, int, int] = (0, 0, 0)  # (CONSTRUCTION, REVE, PARADE)
    v9_patron_draws: int = 0
    v9_patron_sanctions: int = 0
    v9_patron_dismantles: int = 0
    v9_saboteurs_infiltrated: int = 0
    v9_saboteurs_drawn: int = 0
    v9_saboteurs_resolved: int = 0
    v9_r_traps_placed: int = 0
    v9_r_traps_moved: int = 0
    v9_r_traps_triggered: int = 0
    v9_losses_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0)
    v9_trees_felled_by_turn: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0)
    v9_machines_on_dr_end_t4: int = 0
    v9_t4_reached: bool = False
    v9_phys_ops_by_step: tuple[int, int, int, int, int] = (0, 0, 0, 0, 0)


V74TelemetrySummary = V80TelemetrySummary


@runtime_checkable
class TelemetryProtocol(Protocol):
    def record_physical_ops(self, state: GameState, count: int) -> None: ...
    def record_player_decision(self, state: GameState, seat: int) -> None: ...
    def record_tile_activation(self, slot_id: str, count: int = 1) -> None: ...
    def on_end_turn(self, state: GameState, *, game_over: bool) -> None: ...
    def summary(self) -> TelemetrySummary: ...


class TelemetrySummary(NamedTuple):
    """Synthèse rétro-compatible par partie pour le pipeline d'agrégation DuckDB."""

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
    da_parade_classique: int = 0
    da_piege: int = 0
    da_parade_avec_insectes: int = 0
    da_reve_annulation: int = 0
    da_sabotage_revele: int = 0
    da_insecte_bug_deviation: int = 0
    da_arbres_repousse_finale: int = 0
    power_tokens_end_act1: int = 0
    act1_reached: int = 0
    power_tokens_end_game: int = 0
    charge_gains: int = 0
    charge_gains_act1: int = 0
    charge_gains_act2: int = 0
    furtivite_1_rive_turns: int = 0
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
    tile_activations: tuple[tuple[str, int], ...] = ()
    rs_count: int = 0
    rf_count: int = 0

    def __getattr__(self, name: str) -> Any:
        if name in REVEIL_ANATOMY_FIELDS:
            return 0
        raise AttributeError(name)


@dataclass
class TelemetryTracker:
    """Collecteur complet d'une partie V8 (avec prise en charge native du Double Horizon T8)."""

    check_invariants_each_step: bool = True

    # Compteurs physiques & cognitifs
    total_physical_ops: int = 0
    turn_physical_ops: int = 0
    total_player_decisions: int = 0
    turn_player_decisions: int = 0
    turns_measured: int = 0
    sum_turn_fiddliness: float = 0.0
    phys_ops_by_turn: list[int] = field(default_factory=list)
    insect_token_ops: int = 0
    m11_1_violations: int = 0
    m11_1_error_messages: list[str] = field(default_factory=list)
    depot_activations: int = 0
    _n_players_seen: int = 4
    _init_trees_per_ray_seen: int = 11

    # Horizon édité (Double Horizon T8)
    edited_horizon: EditedHorizonSnapshot | None = None
    edited_v80_snapshot: V80TelemetrySummary | None = None

    # Activations de tuiles & spectre des 6 icônes
    tile_activations: dict[str, int] = field(default_factory=dict)
    icon_lit_counts: list[int] = field(default_factory=lambda: [0] * 6)
    icon_gardien_tilts: list[int] = field(default_factory=lambda: [0] * 6)
    icon_gardien_rooted: list[int] = field(default_factory=lambda: [0] * 6)
    _gardien_last_icon: dict[int, int] = field(default_factory=dict)
    slots_built: list[str] = field(default_factory=list)
    slots_rooted: list[str] = field(default_factory=list)
    slots_dismantled: list[str] = field(default_factory=list)

    # Attribution défensive & Ockham
    da_parade_classique: int = 0
    da_piege: int = 0
    da_parade_avec_insectes: int = 0
    da_reve_annulation: int = 0
    da_sabotage_revele: int = 0
    da_insecte_bug_deviation: int = 0
    da_arbres_repousse_finale: int = 0
    ok_furt_orphan_pawns: int = 0
    ok_pieges_placed: int = 0
    ok_pieges_triggered: int = 0

    # 5 dilemmes natifs du Cœur (§ 2.3)
    oiseau_mixed_rolls_total: int = 0
    oiseau_mixed_chose_march: int = 0
    oiseau_mixed_chose_anchor: int = 0
    vigie_decisions_total: int = 0
    vigie_moved_count: int = 0
    vigie_off_o_count: int = 0
    accalmie_act2_both_legal: int = 0
    accalmie_act2_chose_trap: int = 0
    accalmie_act2_chose_root: int = 0
    eclosion_adj_available_total: int = 0
    eclosion_on_nid_count: int = 0
    eclosion_on_adj_count: int = 0
    inhalation_col1_total: int = 0
    inhalation_col1_inhaled: int = 0
    inhalation_col1_kept: int = 0
    inhalation_col1_act2_total: int = 0
    inhalation_col1_act2_inhaled: int = 0
    inhalation_col1_act2_kept: int = 0

    # Axe 2 & Axe 3
    def1_total_poses: int = 0
    def1_local_poses: int = 0
    ralliement_ally_def1_poses: int = 0
    constructions_total: int = 0
    cross_constructions: int = 0
    _lisiere_builders_seats: dict[int, list[int]] = field(default_factory=dict)

    patron_visits: int = 0
    patron_twin_strikes_act3: int = 0
    patron_dismantled_total: int = 0
    patron_dismantled_gardiens: int = 0
    patron_dismantled_reves: int = 0
    patron_dismantled_nids: int = 0
    patron_dismantled_by_turn: list[int] = field(default_factory=lambda: [0] * 8)

    total_strikes: int = 0
    blank_strikes: int = 0
    max_column_markers: int = 0
    column_markers_samples: list[int] = field(default_factory=list)

    t5_reached: bool = False
    machines_alive_end_t5: int = 0
    machines_p_ge_4_end_t5: int = 0
    arbres_end_act1: int = 0
    arbres_end_t5: int = 0
    losses_act1_t1: int = 0
    losses_act2_t2_5: int = 0
    losses_act3_t6_8: int = 0
    tokens_removed_act1: int = 0
    tokens_removed_act2: int = 0
    tokens_removed_act3: int = 0
    effective_attacks_t1_5: int = 0
    turns_t1_5: int = 0
    effective_attacks_t6_8: int = 0
    turns_t6_8: int = 0
    coupes_rases_total: int = 0
    debordements_horaire: int = 0
    debordements_antihoraire: int = 0
    rabattements_sur_place: int = 0

    repousse_capacity_end: int = 0
    stumps_before_repousse_end: int = 0
    stumps_converted_end: int = 0
    trees_by_ray_end: tuple[int, ...] = ()

    # Moteurs de Peuples (§ 4.3)
    insectes_born_total: int = 0
    insectes_used_harcelement: int = 0
    insectes_used_parade: int = 0
    temps_3a_with_nid_turns: int = 0
    temps_3a_reserve_empty_turns: int = 0
    nids_built: int = 0
    nids_rooted: int = 0
    tambour_resolutions: int = 0
    tambour_second_choke_useful: int = 0
    tambour_act3_resolutions: int = 0
    tambour_act3_second_choke_useful: int = 0
    chant_resolutions: int = 0
    chant_passe_muraille_useful: int = 0
    envoutements_count: int = 0
    envoutement_attempts: int = 0
    envoutement_reserve_empty: int = 0
    alterations_triggered: int = 0
    duel_blocks_total: int = 0
    duel_blocks_enter: int = 0
    duel_blocks_leave: int = 0
    _machines_ever_blocked_ge_3: set[tuple[int, int]] = field(default_factory=set)
    croc_bites: int = 0
    croc_accalmie_poses: int = 0
    croc_accalmie_ally_poses: int = 0

    # Extensions V8.1
    machines_at_or_1_from_dr_end_t5: int = 0
    effective_attacks_t2_5: int = 0
    turns_t2_5: int = 0
    reve_mode_derive_1def_count: int = 0
    reve_mode_etouffement_2def_count: int = 0
    reve_mode_derive_2def_fallback_count: int = 0
    reve_auto_repousse_col1_count: int = 0
    marche_arriere_count: int = 0
    marche_arriere_parried_or_trapped: int = 0
    marche_arriere_breaches: int = 0
    marche_arriere_reculs_effectifs: int = 0
    marche_arriere_sur_place_rabattements: int = 0
    reve_col_rank_sum_end_t6: int = 0
    reve_active_count_end_t6: int = 0
    reve_rooted_end_t6: int = 0
    reve_col_rank_sum_end_t7: int = 0
    reve_active_count_end_t7: int = 0
    reve_rooted_end_t7: int = 0
    step5_decisions_non_patron_non_vigie: int = 0
    # Extensions V9.0
    v9_trigger_lit_counts: list[int] = field(default_factory=lambda: [0, 0, 0])
    v9_trigger_gardien_tilts: list[int] = field(default_factory=lambda: [0, 0, 0])
    v9_trigger_entraide_by_source: list[int] = field(default_factory=lambda: [0, 0, 0])
    v9_patron_draws: int = 0
    v9_patron_sanctions: int = 0
    v9_patron_dismantles: int = 0
    v9_saboteurs_infiltrated: int = 0
    v9_saboteurs_drawn: int = 0
    v9_saboteurs_resolved: int = 0
    v9_r_traps_placed: int = 0
    v9_r_traps_moved: int = 0
    v9_r_traps_triggered: int = 0
    v9_losses_by_turn: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0, 0, 0])
    v9_trees_felled_by_turn: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0, 0, 0])
    v9_machines_on_dr_end_t4: int = 0
    v9_t4_reached: bool = False
    v9_phys_ops_by_step: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])

    # --- Hooks appelés par core_engine / primitives / bots ---
    def audit_invariants(self, state: GameState) -> None:
        if not self.check_invariants_each_step:
            return
        errs = audit_physical_table_state(state)
        if errs:
            self.m11_1_violations += len(errs)
            if len(self.m11_1_error_messages) < 10:
                self.m11_1_error_messages.extend(errs[: 10 - len(self.m11_1_error_messages)])

    def record_physical_ops(self, state: GameState, count: int) -> None:
        if count > 0:
            self.total_physical_ops += count
            self.turn_physical_ops += count
            if state.cfg.is_v90:
                st = state.step
                if st in (STEP_1_2_DEAL, STEP_1_3_DICE, STEP_1_4_VIGIE):
                    self.v9_phys_ops_by_step[0] += count
                elif st in (STEP_2_1_DEF1, STEP_2_2_DEF2):
                    self.v9_phys_ops_by_step[1] += count
                elif st == STEP_3_1_CONSTRUCT:
                    self.v9_phys_ops_by_step[2] += count
                elif st in (
                    STEP_4_1_ENGAGEMENT,
                    STEP_4_2_SABOTAGES,
                    STEP_4_3_ESSAIM,
                    STEP_4_4_REVES,
                    STEP_5_1_ATTACKS,
                ):
                    self.v9_phys_ops_by_step[3] += count
                elif st in (STEP_6_1_ACCALMIE, STEP_6_2_BILAN, STEP_6_3_MENAGE, STEP_GAME_OVER):
                    self.v9_phys_ops_by_step[4] += count

    def record_insect_ops(self, _state: GameState, count: int) -> None:
        if count > 0:
            self.insect_token_ops += count

    def record_player_decision(self, state: GameState, _seat: int) -> None:
        if state.step == STEP_0_SETUP:
            return
        self.total_player_decisions += 1
        self.turn_player_decisions += 1

    def record_tile_activation(self, slot_id: str, count: int = 1) -> None:
        self.tile_activations[slot_id] = self.tile_activations.get(slot_id, 0) + count

    def on_tile_activated(self, _state: GameState, slot_id: str) -> None:
        self.record_tile_activation(slot_id, 1)

    def on_decision_applied(self, state: GameState, req: Any, choice: Any) -> None:
        dtype = str(getattr(req, "decision_type", ""))
        if state.step == STEP_5_1_ATTACKS and dtype not in (
            "PATRON_DEMONTAGE_5_8",
            "OISEAU_VIGIE_RAYON_RASE",
        ):
            self.step5_decisions_non_patron_non_vigie += 1
        if dtype == "SETUP_ESSAIM_FONDATEUR":
            self.insectes_born_total += len(choice)
        elif dtype == "ACCALMIE_6_1" and 2 <= state.tour <= 5:
            opts = getattr(req, "options", ())
            has_trap = any(
                o[0] in ("POSER_PIEGE_PERSO", "POSER_CROC", "POSER_PIEGE_R", "DEPLACER_PIEGE_R")
                for o in opts
            )
            has_root = any(o[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID") for o in opts)
            if has_trap and has_root:
                self.accalmie_act2_both_legal += 1
                if choice[0] in ("POSER_PIEGE_PERSO", "POSER_CROC", "POSER_PIEGE_R", "DEPLACER_PIEGE_R"):
                    self.accalmie_act2_chose_trap += 1
                elif choice[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                    self.accalmie_act2_chose_root += 1

    def on_vigie_choice(
        self, state: GameState, *, prev_ray: int | None, new_ray: int
    ) -> None:
        self.vigie_decisions_total += 1
        if prev_ray is not None and prev_ray != new_ray:
            self.vigie_moved_count += 1
        seat_o = state.cfg.seat_of_peuple("O")
        if seat_o is not None and new_ray != seat_o:
            self.vigie_off_o_count += 1

    def on_oiseau_die_choice(
        self, _state: GameState, _card: int, d1: int, d2: int, chosen_d: int
    ) -> None:
        m1 = d1 in (1, 2, 5)
        m2 = d2 in (1, 2, 5)
        if m1 != m2:
            self.oiseau_mixed_rolls_total += 1
            if chosen_d in (1, 2, 5):
                self.oiseau_mixed_chose_march += 1
            else:
                self.oiseau_mixed_chose_anchor += 1

    def on_ralliement_def1(self, _state: GameState, _seat: int, _r: int, _p: int) -> None:
        self.ralliement_ally_def1_poses += 1

    def on_defender_placed(
        self, state: GameState, seat: int, def_idx: int, target: tuple[Any, ...]
    ) -> None:
        kind = target[0]
        if def_idx == 0:
            self.def1_total_poses += 1
            if kind == "FORET" and int(target[1]) == seat:
                self.def1_local_poses += 1
            elif kind == "LISIERE":
                n = state.cfg.n_players
                s_idx = int(target[1])
                own_slots = (
                    ((seat - 1) % n) * 2,
                    ((seat - 1) % n) * 2 + 1,
                    seat * 2,
                    seat * 2 + 1,
                )
                if s_idx in own_slots:
                    self.def1_local_poses += 1
        if kind == "LISIERE":
            s_idx = int(target[1])
            lst = self._lisiere_builders_seats.setdefault(s_idx, [])
            lst.append(seat)

    def on_tile_constructed(self, state: GameState, tid: str, *, loc: tuple[Any, ...]) -> None:
        self.constructions_total += 1
        self.slots_built.append(tid)
        slot_idx = state.find_lisiere_slot_by_tile_id(tid)
        if slot_idx is not None:
            b_seats = self._lisiere_builders_seats.pop(slot_idx, [])
            if len(set(b_seats)) >= 2:
                self.cross_constructions += 1
        fam, _gov, num = SYNERGY_META[tid]
        if fam == FAMILLE_GARDIEN and loc[0] == "ICONE":
            self._gardien_last_icon[num] = int(loc[1])
        elif fam == FAMILLE_CROISSANCE:
            self.nids_built += 1

    def on_campement_activated(self, _state: GameState) -> None:
        self.depot_activations += 1

    def on_orphan_returned(self, _state: GameState, *, count: int) -> None:
        self.ok_furt_orphan_pawns += count
        self._lisiere_builders_seats.clear()

    def on_after_engagement_markers(self, state: GameState) -> None:
        col_max = 0
        for c in range(1, TRACK_LEN + 1):
            cnt = state.count_markers_on_column(c)
            self.column_markers_samples.append(cnt)
            col_max = max(col_max, cnt)
        self.max_column_markers = max(self.max_column_markers, col_max)

    def on_patron_revealed(
        self,
        _state: GameState,
        _seat_p: int,
        *,
        ab_engaged: bool,
        bu_engaged: bool,
        twin_strike: bool,
    ) -> None:
        _ = (ab_engaged, bu_engaged)
        self.patron_visits += 1
        if twin_strike:
            self.patron_twin_strikes_act3 += 1

    def on_alteration_triggered(self, _state: GameState, _r: int, _mt: int) -> None:
        self.alterations_triggered += 1

    def on_sabotage_resolved(self, _state: GameState, _seat: int, *, moved: bool) -> None:
        _ = moved
        self.da_sabotage_revele += 1

    def on_enter_temps_3a(
        self, _state: GameState, *, active_nids: int, reserve_empty: bool
    ) -> None:
        if active_nids > 0:
            self.temps_3a_with_nid_turns += 1
            if reserve_empty:
                self.temps_3a_reserve_empty_turns += 1

    def on_eclosion_options_offered(
        self, _state: GameState, _m_num: int, *, has_adjacent: bool
    ) -> None:
        if has_adjacent:
            self.eclosion_adj_available_total += 1

    def on_eclosion_choice(
        self, state: GameState, m_num: int, *, on_nid_parcel: bool
    ) -> None:
        self.insectes_born_total += 1
        pos = state.get_nid_position(m_num)
        if pos is not None:
            nr, np, _ = pos
            has_adj = (
                state.next_non_razed_towards_border(nr, np) is not None
                or state.next_non_razed_towards_heart(nr, np) is not None
            )
            if has_adj:
                if on_nid_parcel:
                    self.eclosion_on_nid_count += 1
                else:
                    self.eclosion_on_adj_count += 1

    def on_harcelement(
        self, _state: GameState, _r: int, _mt: int, _dst_col: int
    ) -> None:
        self.insectes_used_harcelement += 1
        self.da_insecte_bug_deviation += 1

    def on_reve_chokes(
        self,
        state: GameState,
        _slot_id: str,
        _col: int,
        *,
        choked_count: int,
        tambour_present: bool,
    ) -> None:
        self.da_reve_annulation += choked_count
        if tambour_present:
            self.tambour_resolutions += 1
            if choked_count >= 2:
                self.tambour_second_choke_useful += 1
            if state.tour >= 6:
                self.tambour_act3_resolutions += 1
                if choked_count >= 2:
                    self.tambour_act3_second_choke_useful += 1

    def on_reve_v81_mode(
        self, _state: GameState, _slot_id: str, _col_1_6: int, *, mode: str
    ) -> None:
        if mode == "DERIVE_1DEF":
            self.reve_mode_derive_1def_count += 1
        elif mode == "ETOUFFEMENT_2DEF":
            self.reve_mode_etouffement_2def_count += 1
        elif mode == "DERIVE_2DEF_FALLBACK":
            self.reve_mode_derive_2def_fallback_count += 1

    def on_reve_auto_repousse_col1(self, _state: GameState, _slot_id: str) -> None:
        self.reve_auto_repousse_col1_count += 1

    def on_envoutement_attempt(self, _state: GameState, *, reserve_empty: bool) -> None:
        self.envoutement_attempts += 1
        if reserve_empty:
            self.envoutement_reserve_empty += 1

    def on_envoutement(self, _state: GameState, _r: int, _mt: int) -> None:
        self.envoutements_count += 1

    def on_passe_muraille_drift(
        self,
        _state: GameState,
        _slot_id: str,
        *,
        src_col: int,
        dst_col: int,
        jumped_reve: bool,
        left_occupied_col: bool,
    ) -> None:
        _ = (src_col, dst_col)
        self.chant_resolutions += 1
        if jumped_reve or left_occupied_col:
            self.chant_passe_muraille_useful += 1

    def on_inhalation_choice(
        self, state: GameState, slot_id: str, *, inhaled: bool
    ) -> None:
        self.inhalation_col1_total += 1
        if inhaled:
            self.inhalation_col1_inhaled += 1
            self.slots_rooted.append(slot_id)
        else:
            self.inhalation_col1_kept += 1
        if 2 <= state.tour <= 5:
            self.inhalation_col1_act2_total += 1
            if inhaled:
                self.inhalation_col1_act2_inhaled += 1
            else:
                self.inhalation_col1_act2_kept += 1

    def on_icon_lit(self, state: GameState, icon_code: int) -> None:
        if state.cfg.is_v90:
            if 1 <= icon_code <= 3:
                self.icon_lit_counts[icon_code - 1] += 1
            return
        if 1 <= icon_code <= 6:
            self.icon_lit_counts[icon_code - 1] += 1
            g_num, tilted = state.get_gardien_at_case(icon_code)
            if g_num > 0 and not tilted:
                self.icon_gardien_tilts[icon_code - 1] += 1
                self._gardien_last_icon[g_num] = icon_code

    def on_v9_trigger_lit(
        self,
        _state: GameState,
        v9_trig: int,
        *,
        event_ctx: dict[str, Any] | None = None,
    ) -> None:
        if 1 <= v9_trig <= 3:
            self.v9_trigger_lit_counts[v9_trig - 1] += 1
            if v9_trig == V9_TRIG_ENTRAIDE and event_ctx:
                src = str(event_ctx.get("source", ""))
                if src == "CONSTRUCTION":
                    self.v9_trigger_entraide_by_source[0] += 1
                elif src == "REVE":
                    self.v9_trigger_entraide_by_source[1] += 1
                elif src == "PARADE":
                    self.v9_trigger_entraide_by_source[2] += 1

    def on_v9_gardien_tilted(
        self, _state: GameState, v9_trig: int, _case_1_6: int, slot_id: str
    ) -> None:
        if 1 <= v9_trig <= 3:
            self.v9_trigger_gardien_tilts[v9_trig - 1] += 1
            self.icon_gardien_tilts[v9_trig - 1] += 1
        meta = SYNERGY_META.get(slot_id)
        if meta is not None:
            self._gardien_last_icon[meta[2]] = v9_trig

    def on_v9_patron_drawn(self, _state: GameState, _seat: int) -> None:
        self.v9_patron_draws += 1
        self.patron_visits += 1

    def on_v9_patron_sanction(
        self, _state: GameState, _ray: int, *, dismantled_tid: str | None
    ) -> None:
        self.v9_patron_sanctions += 1
        if dismantled_tid is not None:
            self.v9_patron_dismantles += 1

    def on_v9_saboteur_infiltrated(
        self, _state: GameState, _seat: int, _ray: int, _parcel: int
    ) -> None:
        self.v9_saboteurs_infiltrated += 1

    def on_v9_saboteur_drawn(self, _state: GameState, _drawer: int, _owner: int) -> None:
        self.v9_saboteurs_drawn += 1

    def on_v9_saboteur_resolved(
        self, _state: GameState, *, drawer: int, owner: int, moved: bool
    ) -> None:
        _ = (drawer, owner, moved)
        self.v9_saboteurs_resolved += 1

    def on_v9_r_trap_placed(
        self, _state: GameState, _ray: int, _parcel: int, *, moved: bool
    ) -> None:
        self.ok_pieges_placed += 1
        if moved:
            self.v9_r_traps_moved += 1
        else:
            self.v9_r_traps_placed += 1

    def on_v9_r_trap_triggered(self, _state: GameState, _ray: int, _parcel: int) -> None:
        self.v9_r_traps_triggered += 1

    def on_blank_strike(
        self, _state: GameState, _mr: int, _mt: int, _col: int, _tr: int, _tp: int
    ) -> None:
        self.blank_strikes += 1

    def on_trap_parry(
        self, _state: GameState, _tr: int, _tp: int, *, was_croc: bool
    ) -> None:
        self.da_piege += 1
        self.ok_pieges_triggered += 1
        if was_croc:
            self.croc_bites += 1

    def on_classical_parade(
        self,
        _state: GameState,
        _tr: int,
        _tp: int,
        *,
        seuil: int,
        n_defs: int,
        n_ins: int,
        ins_used: int,
        newly_laid: int,
    ) -> None:
        _ = (seuil, n_defs, n_ins, newly_laid)
        self.da_parade_classique += 1
        if ins_used > 0:
            self.da_parade_avec_insectes += 1
            self.insectes_used_parade += ins_used

    def on_breach(
        self,
        state: GameState,
        _mr: int,
        _mt: int,
        _col: int,
        _tr: int,
        _tp: int,
        *,
        trees_felled: int,
        tokens_removed: int,
        coupe_rase: bool,
        mode_cible: str,
    ) -> None:
        _ = mode_cible
        if coupe_rase:
            self.coupes_rases_total += 1
        act = act_of_tour(state.tour)
        # Unité de perte d'arbre : chaque Arbre debout abattu ou retiré en Coupe rase,
        # + Souches retirées qui ne pourront plus repousser (mesurées séparément dans tokens_removed)
        loss_u = trees_felled + max(0, tokens_removed - trees_felled)
        if 1 <= state.tour <= 7:
            self.v9_losses_by_turn[state.tour - 1] += loss_u
            self.v9_trees_felled_by_turn[state.tour - 1] += trees_felled
        if act == 1:
            self.losses_act1_t1 += loss_u
            self.tokens_removed_act1 += tokens_removed
        elif act == 2:
            self.losses_act2_t2_5 += loss_u
            self.tokens_removed_act2 += tokens_removed
        else:
            self.losses_act3_t6_8 += loss_u
            self.tokens_removed_act3 += tokens_removed

    def on_duel_block(
        self,
        _state: GameState,
        mr: int,
        mt: int,
        *,
        kind: str,
        consec_turns: int,
    ) -> None:
        self.duel_blocks_total += 1
        if kind == "ENTER":
            self.duel_blocks_enter += 1
        else:
            self.duel_blocks_leave += 1
        if consec_turns >= 3:
            self._machines_ever_blocked_ge_3.add((mr, mt))

    def on_machine_strike_resolved(
        self,
        state: GameState,
        _mr: int,
        _mt: int,
        _col: int,
        _tr: int,
        _tp: int,
        *,
        seuil: int,
        outcome: str,
        mode_cible: str,
    ) -> None:
        _ = seuil
        self.total_strikes += 1
        if mode_cible == "DEBORDEMENT_HORAIRE":
            self.debordements_horaire += 1
        elif mode_cible == "DEBORDEMENT_ANTIHORAIRE":
            self.debordements_antihoraire += 1
        elif mode_cible == "RABATTEMENT_SUR_PLACE":
            self.rabattements_sur_place += 1
        if outcome != "BLANK":
            if state.tour <= 5:
                self.effective_attacks_t1_5 += 1
                if state.tour >= 2:
                    self.effective_attacks_t2_5 += 1
            else:
                self.effective_attacks_t6_8 += 1

    def on_marche_arriere_resolved(
        self,
        _state: GameState,
        _mr: int,
        _mt: int,
        _col: int,
        _tr: int,
        _tp: int,
        *,
        outcome: str,
        recul_moved: bool,
        mode_cible: str,
    ) -> None:
        self.marche_arriere_count += 1
        self.alterations_triggered += 1
        if outcome in ("TRAP", "PARADE"):
            self.marche_arriere_parried_or_trapped += 1
        elif outcome in ("BREACH", "BREACH_COUPE_RASE"):
            self.marche_arriere_breaches += 1
        if recul_moved:
            self.marche_arriere_reculs_effectifs += 1
        if mode_cible == "MARCHE_ARRIERE_SUR_PLACE":
            self.marche_arriere_sur_place_rabattements += 1

    def on_patron_dismantle(self, state: GameState, _ray: int, tid: str) -> None:
        self.patron_dismantled_total += 1
        self.slots_dismantled.append(tid)
        if 1 <= state.tour <= 8:
            self.patron_dismantled_by_turn[state.tour - 1] += 1
        fam = SYNERGY_META[tid][0]
        if fam == FAMILLE_GARDIEN:
            self.patron_dismantled_gardiens += 1
        elif fam == FAMILLE_REVE:
            self.patron_dismantled_reves += 1
        else:
            self.patron_dismantled_nids += 1

    def on_accalmie_action(
        self, state: GameState, seat: int, choice: tuple[Any, ...]
    ) -> None:
        act = choice[0]
        if act == "POSER_PIEGE_PERSO":
            self.ok_pieges_placed += 1
        elif act == "POSER_CROC":
            self.ok_pieges_placed += 1
            self.croc_accalmie_poses += 1
            target_ray = int(choice[1])
            if target_ray != seat:
                self.croc_accalmie_ally_poses += 1
        elif act == "ENRACINER_GARDIEN":
            slot_idx = int(choice[1])
            tid = state.cfg.lisiere_slots[slot_idx]
            self.slots_rooted.append(tid)
            g_num = SYNERGY_META[tid][2]
            ic = self._gardien_last_icon.get(g_num, 0)
            if state.cfg.is_v90 and not (1 <= ic <= 3):
                ic = v9_gardien_trigger_of_tile(tid)
            if 1 <= ic <= 6:
                self.icon_gardien_rooted[ic - 1] += 1
        elif act == "ENRACINER_NID":
            slot_idx = int(choice[1])
            tid = state.cfg.lisiere_slots[slot_idx]
            self.slots_rooted.append(tid)
            self.nids_rooted += 1

    def on_repousse_finale(
        self,
        state: GameState,
        *,
        quotas_by_ray: tuple[int, ...],
        stumps_before_by_ray: tuple[int, ...],
        converted_total: int,
    ) -> None:
        self.repousse_capacity_end = sum(quotas_by_ray)
        self.stumps_before_repousse_end = sum(stumps_before_by_ray)
        self.stumps_converted_end = converted_total
        self.da_arbres_repousse_finale = converted_total
        self.trees_by_ray_end = tuple(
            state.total_arbres_rayon(r) for r in range(state.cfg.n_players)
        )

    def record_edited_horizon_snapshot(
        self,
        state: GameState,
        *,
        tour_fin: int,
        cause_fin: str,
        score_arbres: int,
        ratio_arbres: float,
        arbres_repousse: int,
    ) -> None:
        ed_ops = self.total_physical_ops + arbres_repousse
        ed_decs = self.total_player_decisions
        ed_turns = self.turns_measured + 1
        ed_fidd = (
            (self.sum_turn_fiddliness + (self.turn_physical_ops + arbres_repousse) / max(1, self.turn_player_decisions))
            / max(1, ed_turns)
        )
        self.edited_horizon = EditedHorizonSnapshot(
            had_early_victory=True,
            tour_fin=tour_fin,
            cause_fin=cause_fin,
            score_arbres=score_arbres,
            ratio_arbres=ratio_arbres,
            arbres_communs=score_arbres,
            ratio_arbres_communs=ratio_arbres,
            arbres_repousse_finale=arbres_repousse,
            total_physical_ops=ed_ops,
            total_player_decisions=ed_decs,
            fiddliness_ratio=ed_fidd,
            mem_debt_score=0,
            trees_cut_act1=self.losses_act1_t1,
            trees_cut_act2=self.losses_act2_t2_5,
            trees_cut_act3=self.losses_act3_t6_8,
            patron_case_a_total=self.patron_visits,
            patron_dismantled_total=self.patron_dismantled_total,
            patron_dismantled_gardiens=self.patron_dismantled_gardiens,
            patron_dismantled_reves=self.patron_dismantled_reves,
            patron_dismantled_nids=self.patron_dismantled_nids,
            patron_dismantled_by_turn=tuple(self.patron_dismantled_by_turn),
            da_parade_avec_insectes=self.da_parade_avec_insectes,
            insectes_foret_unused_end=state.count_total_insects_on_board(),
            insect_token_ops=self.insect_token_ops,
        )
        # Photographie complète de V80TelemetrySummary à l'arrêt anticipé !
        snap_clone = state.clone()
        from engine.core_engine import apply_repousse_finale

        apply_repousse_finale(snap_clone, cause_fin=cause_fin, telemetry=None)
        ed_trees_by_ray = tuple(
            snap_clone.total_arbres_rayon(r) for r in range(state.cfg.n_players)
        )
        self.edited_v80_snapshot = self._build_v80_summary(
            override_ops=ed_ops,
            override_turns=ed_turns,
            override_phys_by_turn=(*self.phys_ops_by_turn, self.turn_physical_ops + arbres_repousse),
            override_trees_by_ray=ed_trees_by_ray,
            override_stumps_converted=arbres_repousse,
        )

    def on_end_turn(self, state: GameState, *, game_over: bool) -> None:
        self._n_players_seen = state.cfg.n_players
        self._init_trees_per_ray_seen = state.cfg.init_trees_per_ray
        if state.tour == 1 and not game_over:
            self.arbres_end_act1 = state.total_arbres_plateau()
        if state.tour == 4 and (not game_over or state.step == 99):
            self.v9_t4_reached = True
            on_dr = 0
            for r in range(state.cfg.n_players):
                dr = state.dernier_rempart_of_ray(r)
                if dr is None:
                    continue
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    pos, st, _ = state.get_machine_pos_status(r, mt)
                    if st != MACHINE_STATUS_RETIRED and pos == dr:
                        on_dr += 1
            self.v9_machines_on_dr_end_t4 = on_dr
        if state.tour == 5 and (not game_over or state.step == 99):
            self.t5_reached = True
            self.arbres_end_t5 = state.total_arbres_plateau()
            alive = 0
            deep = 0
            at_or_1_dr = 0
            for r in range(state.cfg.n_players):
                dr = state.dernier_rempart_of_ray(r)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    pos, st, _ = state.get_machine_pos_status(r, mt)
                    if st != MACHINE_STATUS_RETIRED:
                        alive += 1
                        if pos >= 4:
                            deep += 1
                        if dr is not None and (
                            pos == dr or state.next_non_razed_towards_heart(r, pos) == dr
                        ):
                            at_or_1_dr += 1
            self.machines_alive_end_t5 = alive
            self.machines_p_ge_4_end_t5 = deep
            self.machines_at_or_1_from_dr_end_t5 = at_or_1_dr

        if state.tour == 6 and (not game_over or state.step == 99):
            rank_sum = 0
            cnt_act = 0
            for c in range(1, TRACK_LEN + 1):
                if state.get_reve_num_at_col(c) > 0:
                    rank_sum += c
                    cnt_act += 1
            self.reve_col_rank_sum_end_t6 = rank_sum
            self.reve_active_count_end_t6 = cnt_act
            self.reve_rooted_end_t6 = state.count_rooted_reves()

        if state.tour == 7 and (not game_over or state.step == 99):
            rank_sum = 0
            cnt_act = 0
            for c in range(1, TRACK_LEN + 1):
                if state.get_reve_num_at_col(c) > 0:
                    rank_sum += c
                    cnt_act += 1
            self.reve_col_rank_sum_end_t7 = rank_sum
            self.reve_active_count_end_t7 = cnt_act
            self.reve_rooted_end_t7 = state.count_rooted_reves()

        if state.tour <= 5:
            self.turns_t1_5 += 1
            if state.tour >= 2:
                self.turns_t2_5 += 1
        else:
            self.turns_t6_8 += 1

        if self.turn_physical_ops > 0 or self.turn_player_decisions > 0:
            self.phys_ops_by_turn.append(self.turn_physical_ops)
            self.sum_turn_fiddliness += self.turn_physical_ops / max(
                1, self.turn_player_decisions
            )
            self.turns_measured += 1
            self.turn_physical_ops = 0
            self.turn_player_decisions = 0

        if game_over and not self.trees_by_ray_end:
            self.trees_by_ray_end = tuple(
                state.total_arbres_rayon(r) for r in range(state.cfg.n_players)
            )

    def _build_v80_summary(
        self,
        *,
        override_ops: int | None = None,
        override_turns: int | None = None,
        override_phys_by_turn: tuple[int, ...] | None = None,
        override_trees_by_ray: tuple[int, ...] | None = None,
        override_stumps_converted: int | None = None,
    ) -> V80TelemetrySummary:
        return V80TelemetrySummary(
            total_physical_ops=override_ops if override_ops is not None else self.total_physical_ops,
            total_player_decisions=self.total_player_decisions,
            turns_measured=override_turns if override_turns is not None else max(1, self.turns_measured),
            phys_ops_by_turn=(
                override_phys_by_turn
                if override_phys_by_turn is not None
                else tuple(self.phys_ops_by_turn)
            ),
            insect_token_ops=self.insect_token_ops,
            m11_1_violations=self.m11_1_violations,
            total_strikes=self.total_strikes,
            blank_strikes=self.blank_strikes,
            void_strikes=0,
            max_column_markers=self.max_column_markers,
            column_markers_samples=tuple(self.column_markers_samples),
            oiseau_mixed_rolls_total=self.oiseau_mixed_rolls_total,
            oiseau_mixed_chose_march=self.oiseau_mixed_chose_march,
            oiseau_mixed_chose_anchor=self.oiseau_mixed_chose_anchor,
            vigie_decisions_total=self.vigie_decisions_total,
            vigie_moved_count=self.vigie_moved_count,
            vigie_off_o_count=self.vigie_off_o_count,
            accalmie_act2_both_legal=self.accalmie_act2_both_legal,
            accalmie_act2_chose_trap=self.accalmie_act2_chose_trap,
            accalmie_act2_chose_root=self.accalmie_act2_chose_root,
            eclosion_adj_available_total=self.eclosion_adj_available_total,
            eclosion_on_nid_count=self.eclosion_on_nid_count,
            eclosion_on_adj_count=self.eclosion_on_adj_count,
            inhalation_col1_total=self.inhalation_col1_total,
            inhalation_col1_inhaled=self.inhalation_col1_inhaled,
            inhalation_col1_kept=self.inhalation_col1_kept,
            inhalation_col1_act2_total=self.inhalation_col1_act2_total,
            inhalation_col1_act2_inhaled=self.inhalation_col1_act2_inhaled,
            inhalation_col1_act2_kept=self.inhalation_col1_act2_kept,
            def1_total_poses=self.def1_total_poses,
            def1_local_poses=self.def1_local_poses,
            ralliement_ally_def1_poses=self.ralliement_ally_def1_poses,
            constructions_total=self.constructions_total,
            cross_constructions=self.cross_constructions,
            trees_by_ray=(
                override_trees_by_ray
                if override_trees_by_ray is not None
                else self.trees_by_ray_end
            ),
            patron_visits=self.patron_visits,
            patron_twin_strikes_act3=self.patron_twin_strikes_act3,
            patron_dismantled_total=self.patron_dismantled_total,
            patron_dismantled_gardiens=self.patron_dismantled_gardiens,
            patron_dismantled_reves=self.patron_dismantled_reves,
            patron_dismantled_nids=self.patron_dismantled_nids,
            t5_reached=self.t5_reached,
            machines_alive_end_t5=self.machines_alive_end_t5,
            machines_p_ge_4_end_t5=self.machines_p_ge_4_end_t5,
            losses_act1_t1=self.losses_act1_t1,
            losses_act2_t2_5=self.losses_act2_t2_5,
            losses_act3_t6_8=self.losses_act3_t6_8,
            tokens_removed_act1=self.tokens_removed_act1,
            tokens_removed_act2=self.tokens_removed_act2,
            tokens_removed_act3=self.tokens_removed_act3,
            effective_attacks_t1_5=self.effective_attacks_t1_5,
            turns_t1_5=self.turns_t1_5,
            effective_attacks_t6_8=self.effective_attacks_t6_8,
            turns_t6_8=self.turns_t6_8,
            coupes_rases_total=self.coupes_rases_total,
            debordements_horaire=self.debordements_horaire,
            debordements_antihoraire=self.debordements_antihoraire,
            rabattements_sur_place=self.rabattements_sur_place,
            repousse_capacity_end=self.repousse_capacity_end,
            stumps_before_repousse_end=self.stumps_before_repousse_end,
            stumps_converted_end=(
                override_stumps_converted
                if override_stumps_converted is not None
                else self.stumps_converted_end
            ),
            insectes_born_total=self.insectes_born_total,
            insectes_used_harcelement=self.insectes_used_harcelement,
            insectes_used_parade=self.insectes_used_parade,
            temps_3a_with_nid_turns=self.temps_3a_with_nid_turns,
            temps_3a_reserve_empty_turns=self.temps_3a_reserve_empty_turns,
            nids_built=self.nids_built,
            nids_rooted=self.nids_rooted,
            tambour_resolutions=self.tambour_resolutions,
            tambour_second_choke_useful=self.tambour_second_choke_useful,
            tambour_act3_resolutions=self.tambour_act3_resolutions,
            tambour_act3_second_choke_useful=self.tambour_act3_second_choke_useful,
            chant_resolutions=self.chant_resolutions,
            chant_passe_muraille_useful=self.chant_passe_muraille_useful,
            envoutements_count=self.envoutements_count,
            envoutement_attempts=self.envoutement_attempts,
            envoutement_reserve_empty=self.envoutement_reserve_empty,
            alterations_triggered=self.alterations_triggered,
            duel_blocks_total=self.duel_blocks_total,
            duel_blocks_enter=self.duel_blocks_enter,
            duel_blocks_leave=self.duel_blocks_leave,
            machines_duel_blocked_ge_3_consec=len(self._machines_ever_blocked_ge_3),
            croc_bites=self.croc_bites,
            croc_accalmie_poses=self.croc_accalmie_poses,
            croc_accalmie_ally_poses=self.croc_accalmie_ally_poses,
            icon_lit_counts=tuple(self.icon_lit_counts),
            icon_gardien_tilts=tuple(self.icon_gardien_tilts),
            icon_gardien_rooted=tuple(self.icon_gardien_rooted),
            slots_built=tuple(self.slots_built),
            slots_rooted=tuple(self.slots_rooted),
            slots_dismantled_by_patron=tuple(self.slots_dismantled),
            machines_at_or_1_from_dr_end_t5=self.machines_at_or_1_from_dr_end_t5,
            effective_attacks_t2_5=self.effective_attacks_t2_5,
            turns_t2_5=self.turns_t2_5,
            reve_mode_derive_1def_count=self.reve_mode_derive_1def_count,
            reve_mode_etouffement_2def_count=self.reve_mode_etouffement_2def_count,
            reve_mode_derive_2def_fallback_count=self.reve_mode_derive_2def_fallback_count,
            reve_auto_repousse_col1_count=self.reve_auto_repousse_col1_count,
            marche_arriere_count=self.marche_arriere_count,
            marche_arriere_parried_or_trapped=self.marche_arriere_parried_or_trapped,
            marche_arriere_breaches=self.marche_arriere_breaches,
            marche_arriere_reculs_effectifs=self.marche_arriere_reculs_effectifs,
            marche_arriere_sur_place_rabattements=self.marche_arriere_sur_place_rabattements,
            reve_col_rank_sum_end_t6=self.reve_col_rank_sum_end_t6,
            reve_active_count_end_t6=self.reve_active_count_end_t6,
            reve_rooted_end_t6=self.reve_rooted_end_t6,
            reve_col_rank_sum_end_t7=self.reve_col_rank_sum_end_t7,
            reve_active_count_end_t7=self.reve_active_count_end_t7,
            reve_rooted_end_t7=self.reve_rooted_end_t7,
            step5_decisions_non_patron_non_vigie=self.step5_decisions_non_patron_non_vigie,
            v9_trigger_lit_counts=(
                self.v9_trigger_lit_counts[0],
                self.v9_trigger_lit_counts[1],
                self.v9_trigger_lit_counts[2],
            ),
            v9_trigger_gardien_tilts=(
                self.v9_trigger_gardien_tilts[0],
                self.v9_trigger_gardien_tilts[1],
                self.v9_trigger_gardien_tilts[2],
            ),
            v9_trigger_entraide_by_source=(
                self.v9_trigger_entraide_by_source[0],
                self.v9_trigger_entraide_by_source[1],
                self.v9_trigger_entraide_by_source[2],
            ),
            v9_patron_draws=self.v9_patron_draws,
            v9_patron_sanctions=self.v9_patron_sanctions,
            v9_patron_dismantles=self.v9_patron_dismantles,
            v9_saboteurs_infiltrated=self.v9_saboteurs_infiltrated,
            v9_saboteurs_drawn=self.v9_saboteurs_drawn,
            v9_saboteurs_resolved=self.v9_saboteurs_resolved,
            v9_r_traps_placed=self.v9_r_traps_placed,
            v9_r_traps_moved=self.v9_r_traps_moved,
            v9_r_traps_triggered=self.v9_r_traps_triggered,
            v9_losses_by_turn=tuple(self.v9_losses_by_turn),
            v9_trees_felled_by_turn=tuple(self.v9_trees_felled_by_turn),
            v9_machines_on_dr_end_t4=self.v9_machines_on_dr_end_t4,
            v9_t4_reached=self.v9_t4_reached,
            v9_phys_ops_by_step=(
                self.v9_phys_ops_by_step[0],
                self.v9_phys_ops_by_step[1],
                self.v9_phys_ops_by_step[2],
                self.v9_phys_ops_by_step[3],
                self.v9_phys_ops_by_step[4],
            ),
        )

    def v80_summary(self, *, edited: bool = True) -> V80TelemetrySummary:
        if edited and self.edited_v80_snapshot is not None:
            return self.edited_v80_snapshot
        return self._build_v80_summary()

    def v74_summary(self) -> V80TelemetrySummary:
        return self.v80_summary(edited=True)

    def edited_horizon_or_final(self, final_go: Any) -> EditedHorizonSnapshot:
        if self.edited_horizon is not None:
            return self.edited_horizon
        fidd = self.sum_turn_fiddliness / max(1, self.turns_measured)
        return EditedHorizonSnapshot(
            had_early_victory=False,
            tour_fin=int(final_go.tour_fin),
            cause_fin=str(final_go.cause_fin),
            score_arbres=int(final_go.score_arbres),
            ratio_arbres=float(final_go.ratio_arbres),
            arbres_communs=int(final_go.score_arbres),
            ratio_arbres_communs=float(final_go.ratio_arbres),
            arbres_repousse_finale=self.da_arbres_repousse_finale,
            total_physical_ops=self.total_physical_ops,
            total_player_decisions=self.total_player_decisions,
            fiddliness_ratio=fidd,
            mem_debt_score=0,
            trees_cut_act1=self.trees_cut_act1,
            trees_cut_act2=self.trees_cut_act2,
            trees_cut_act3=self.trees_cut_act3,
            repousse_recall_completed=self.repousse_recall_completed,
            repousse_recall_gardiens=self.repousse_recall_gardiens,
            repousse_recall_reves=self.repousse_recall_reves,
            repousse_recall_nids=self.repousse_recall_nids,
            patron_case_a_total=self.patron_visits,
            patron_dismantled_total=self.patron_dismantled_total,
            patron_dismantled_gardiens=self.patron_dismantled_gardiens,
            patron_dismantled_reves=self.patron_dismantled_reves,
            patron_dismantled_nids=self.patron_dismantled_nids,
            patron_dismantled_by_turn=tuple(self.patron_dismantled_by_turn),
            da_parade_avec_insectes=self.da_parade_avec_insectes,
            insect_token_ops=self.insect_token_ops,
        )

    # --- Propriétés de compatibilité DuckDB / shards JSONL ---
    @property
    def arbres_communs_fin(self) -> int:
        return sum(self.trees_by_ray_end)

    @property
    def ratio_arbres_communs(self) -> float:
        denom = max(1, self._n_players_seen * self._init_trees_per_ray_seen)
        return float(self.arbres_communs_fin) / float(denom)

    @property
    def ratio_arbres_end_act1(self) -> float:
        denom = max(1, self._n_players_seen * self._init_trees_per_ray_seen)
        return float(self.arbres_end_act1) / float(denom)

    @property
    def blue_tokens_end_act1(self) -> int:
        return 0

    @property
    def blue_tokens_end_game(self) -> int:
        return 0

    @property
    def trees_cut_act1(self) -> int:
        return self.losses_act1_t1

    @property
    def trees_cut_act2(self) -> int:
        return self.losses_act2_t2_5 + self.losses_act3_t6_8

    @property
    def trees_cut_act3(self) -> int:
        return self.losses_act3_t6_8

    @property
    def repousse_recall_completed(self) -> int:
        return len(self.slots_rooted)

    @property
    def repousse_recall_orphans(self) -> int:
        return 0

    @property
    def repousse_recall_gardiens(self) -> int:
        return sum(1 for t in self.slots_rooted if t.startswith("G"))

    @property
    def repousse_recall_reves(self) -> int:
        return sum(1 for t in self.slots_rooted if t.startswith("R"))

    @property
    def repousse_recall_nids(self) -> int:
        return sum(1 for t in self.slots_rooted if t.startswith("M"))

    @property
    def repousse_recall_reve_collisions(self) -> int:
        return 0

    @property
    def repousse_recall_completed_by_turn(self) -> tuple[int, ...]:
        return (0, 0, 0, 0, 0, 0, 0, 0)

    @property
    def repousse_recall_orphans_by_turn(self) -> tuple[int, ...]:
        return (0, 0, 0, 0, 0, 0, 0, 0)

    @property
    def patron_case_a_total(self) -> int:
        return self.patron_visits

    @property
    def patron_case_a_ext0(self) -> int:
        return 0

    @property
    def patron_case_a_ext1(self) -> int:
        return self.patron_visits

    @property
    def patron_case_a_ext2(self) -> int:
        return self.patron_twin_strikes_act3

    @property
    def patron_case_a_by_turn(self) -> tuple[int, ...]:
        return (0, 0, 0, 0, 0, 0, 0, 0)

    @property
    def patron_case_b_total(self) -> int:
        return 0

    @property
    def patron_case_b_by_turn(self) -> tuple[int, ...]:
        return (0, 0, 0, 0, 0, 0, 0, 0)

    @property
    def patron_oiseau_seen(self) -> int:
        return 0

    @property
    def patron_oiseau_kept(self) -> int:
        return 0

    @property
    def patron_oiseau_returned(self) -> int:
        return 0

    @property
    def patron_dismantled_act1(self) -> int:
        return sum(self.patron_dismantled_by_turn[:5])

    @property
    def patron_dismantled_act2(self) -> int:
        return sum(self.patron_dismantled_by_turn[5:])

    @property
    def patron_sommeil_alignments_broken(self) -> int:
        return 0

    @property
    def patron_head_reves_dismantled(self) -> int:
        return 0

    @property
    def repousse_recall_reves_rank1(self) -> int:
        return self.inhalation_col1_inhaled

    @property
    def patron_rank1_reves_dismantled(self) -> int:
        return 0

    @property
    def sommeil_rank1_waiting_turns(self) -> int:
        return self.inhalation_col1_kept

    @property
    def g13_depot_uses(self) -> int:
        return 0

    @property
    def g13_parcel_uses(self) -> int:
        return 0

    @property
    def nid_deploy_bug(self) -> int:
        return self.insectes_used_harcelement

    @property
    def nid_deploy_foret(self) -> int:
        return self.insectes_born_total

    @property
    def first_ratissage_tour(self) -> int:
        return 0

    @property
    def void_strikes(self) -> int:
        return 0

    @property
    def strike_count(self) -> int:
        return self.total_strikes

    @property
    def abatteuse_zero_tree_strikes(self) -> int:
        return self.blank_strikes

    @property
    def total_machine_activations(self) -> int:
        return self.total_strikes

    @property
    def piege_accalmie_placed(self) -> int:
        return self.ok_pieges_placed

    @property
    def bourbier_blocks(self) -> int:
        return 0

    @property
    def r7_turns_at_rank1(self) -> int:
        return 0

    @property
    def r7_rank1_reversals(self) -> int:
        return 0

    @property
    def r7_other_reversals(self) -> int:
        return 0

    @property
    def post_exploit_any_window_broke_once(self) -> bool:
        return False

    @property
    def post_exploit_any_window_reappeared(self) -> bool:
        return False

    @property
    def post_exploit_turns_observed(self) -> int:
        return 0

    @property
    def post_exploit_same_cause_turns_held(self) -> int:
        return 0

    @property
    def post_exploit_same_cause_held_next_turn(self) -> bool:
        return False

    @property
    def post_exploit_same_cause_unbroken_to_t8(self) -> bool:
        return False

    @property
    def post_exploit_same_cause_broke_once(self) -> bool:
        return False

    @property
    def post_exploit_same_cause_reappeared(self) -> bool:
        return False

    def summary(self) -> TelemetrySummary:
        t_acts = tuple(sorted(self.tile_activations.items()))
        if self.edited_horizon is not None:
            ed = self.edited_horizon
            return TelemetrySummary(
                mem_debt_score=0,
                law_stack_mean=0.0,
                law_stack_max=0,
                fiddliness_ratio=ed.fiddliness_ratio,
                cascade_sweeps=0,
                mid_combat_interrupts=0,
                gardiens_opened_total=sum(self.icon_gardien_tilts),
                interrupt_windows_count=sum(self.icon_lit_counts),
                gardiens_per_window_mean=(
                    sum(self.icon_gardien_tilts) / max(1, sum(self.icon_lit_counts))
                ),
                total_physical_ops=ed.total_physical_ops,
                total_player_decisions=ed.total_player_decisions,
                turns_measured=max(1, ed.tour_fin),
                da_parade_classique=self.da_parade_classique,
                da_piege=self.da_piege,
                da_parade_avec_insectes=ed.da_parade_avec_insectes,
                da_reve_annulation=self.da_reve_annulation,
                da_sabotage_revele=self.da_sabotage_revele,
                da_insecte_bug_deviation=self.da_insecte_bug_deviation,
                da_arbres_repousse_finale=ed.arbres_repousse_finale,
                ok_furt_orphan_pawns=self.ok_furt_orphan_pawns,
                ok_pieges_placed=self.ok_pieges_placed,
                ok_pieges_triggered=self.ok_pieges_triggered,
                ok_insectes_foret_unused_end=ed.insectes_foret_unused_end,
                tile_activations=t_acts,
            )
        fidd = self.sum_turn_fiddliness / max(1, self.turns_measured)
        return TelemetrySummary(
            mem_debt_score=0,
            law_stack_mean=0.0,
            law_stack_max=0,
            fiddliness_ratio=fidd,
            cascade_sweeps=0,
            mid_combat_interrupts=0,
            gardiens_opened_total=sum(self.icon_gardien_tilts),
            interrupt_windows_count=sum(self.icon_lit_counts),
            gardiens_per_window_mean=(
                sum(self.icon_gardien_tilts) / max(1, sum(self.icon_lit_counts))
            ),
            total_physical_ops=self.total_physical_ops,
            total_player_decisions=self.total_player_decisions,
            turns_measured=max(1, self.turns_measured),
            da_parade_classique=self.da_parade_classique,
            da_piege=self.da_piege,
            da_parade_avec_insectes=self.da_parade_avec_insectes,
            da_reve_annulation=self.da_reve_annulation,
            da_sabotage_revele=self.da_sabotage_revele,
            da_insecte_bug_deviation=self.da_insecte_bug_deviation,
            da_arbres_repousse_finale=self.da_arbres_repousse_finale,
            ok_furt_orphan_pawns=self.ok_furt_orphan_pawns,
            ok_pieges_placed=self.ok_pieges_placed,
            ok_pieges_triggered=self.ok_pieges_triggered,
            ok_insectes_foret_unused_end=0,
            tile_activations=t_acts,
        )
