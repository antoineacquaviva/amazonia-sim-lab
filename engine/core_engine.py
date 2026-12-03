"""Machine à états déterministe suspendable des 6 étapes (Socle canonique v7.0, Réglette A/B/C, Piste-horloge & Dépôt)."""

from __future__ import annotations

from itertools import combinations
from typing import Any

from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
    HOOK_1_3_LECTURE_DE,
    HOOK_2_1_DEBUT,
    HOOK_2_1_PORTEE_DEF1,
    HOOK_3_1_CONSTRUCTION,
    HOOK_3_2_APRES_DEVIATION,
    HOOK_3_2_APRES_REVELATION,
    HOOK_3_2_ECAILLE_REVELEE,
    HOOK_3_2_OUVERTURE_REVE,
    HOOK_3_2_REVELATION,
    HOOK_4_2_NID_APRES_PROD,
    HOOK_4_2_NID_AVANT_PROD,
    HOOK_5_3_PRE_RETRAIT,
    HOOK_5_APRES_PARADE_PIEGE,
    HOOK_5_CIBLAGE_MACHINE,
    HOOK_5_DEBUT,
    HOOK_5_DEFENSE_PARCELLE,
    HOOK_5_FIN_ATTAQUE_MACHINE,
    HOOK_5_ORDRE_RAYON,
    HOOK_5_PARADE_CLASSIQUE,
    HOOK_5_SEUIL_PARADE,
    HOOK_5_TERRASSEMENT,
    HOOK_EFFECT_RESUME,
    HOOK_ENRACINEMENT,
    DecisionRequest,
    GameOver,
    _get_active_telemetry,
    _record_phys_ops,
    _set_active_telemetry,
    dispatch_hook,
    get_tile_registration,
    has_pending_decision,
    is_boiuna_charge_rank,
    is_curupira_rank,
    list_active_mobile_entries,
    list_machines_targeting_parcel,
    list_targeted_parcels,
    prim_creation_entite,
    prim_deplacement,
    prim_partage_info_etat_gardien,
    prim_permutation_piste,
    push_continuation_sequence,
    push_effect_decision,
    register_tile,
    verb_etouffer,
    verb_glisser_reve,
    verb_reculer,
    verb_refroidir,
    verb_semer_au_sac,
)
from engine.rng import SRC_DICE, roll_d6
from engine.state import (
    BONUS_DICE_ENTITY_ID,
    BONUS_DRAW_1D6,
    BONUS_DRAW_NONE,
    BONUS_SEAT,
    CARD_ECAILLE,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_NONE,
    CHAMAN_TAMBOUR,
    DEPOT_CAP,
    DUEL_DEFI,
    DUEL_NONE,
    EARLY_CLOSURE_EVEIL,
    EARLY_CLOSURE_SOMMEIL,
    FACE_DEFINITIF,
    FACE_REFLEXION,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    MAX_N,
    MAX_P,
    NUM_SYNERGY_SLOTS,
    PATRON_EXTRA_SEAT,
    PEUPLE_DRAW_PRIORITY,
    PEUPLE_TO_ID,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    RATISSAGE_TACTIQUE_SPEC,
    REPOUSSE_MODE_FREE_6_1,
    REPOUSSE_MODE_PAID_2DEF,
    STEP_1_2_DEAL,
    STEP_1_3_DICE,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_3_2_REVEAL,
    STEP_4_2_NIDS,
    STEP_5_1_TACTIQUES,
    STEP_5_2_RATISSAGE,
    STEP_5_3_END_CHECK,
    STEP_6_1_ENRACINEMENT,
    STEP_6_2_EVOLUTION,
    STEP_6_3_END_TURN,
    STEP_GAME_OVER,
    SYNERGY_META,
    TILE_R_BASE,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    VIGIE_KIND_RANK,
    VIGIE_KIND_RAY,
    GameState,
    TactiqueSpec,
    ignores_blue_in_charge_mode,
    is_eveil_rooted_mode,
    is_reve_code,
    is_systematic_charge_mode,
    is_tactique_charge,
    is_tactique_code,
    is_v7_4_early_end_mode,
    machine_card_code,
)

__all__ = (
    "DEC_CHOIX_CASE_GARDIEN",
    "DEC_CHOIX_CIBLE_REVE_3_2",
    "DEC_DEPLOIEMENT_NID_4_2",
    "DEC_ENRACINEMENT_6_1",
    "DEC_HUMAIN_CHAMAN_2_1",
    "DEC_LIBERATION_BATISSEUR_3_1",
    "DEC_LIBERATION_DEPOT_3_1",
    "DEC_MAMMIFERE_DUEL_2",
    "DEC_OISEAU_CHOIX_DE_1_3",
    "DEC_OISEAU_CHOIX_JETON_1_1",
    "DEC_OISEAU_VIGIE_2",
    "DEC_ORDRE_ATTAQUE_5_1",
    "DEC_ORDRE_CONSTRUCTION_3_1",
    "DEC_ORDRE_NID_4_2",
    "DEC_ORDRE_RATISSAGE_5_2",
    "DEC_PIEGE_ACCALMIE_5_2",
    "DEC_PLACEMENT_NID_3_1",
    "DEC_POSE_DEFENSEUR_1",
    "DEC_POSE_DEFENSEUR_2",
    "DEC_REPTILE_POSE_CROC_3_2",
    "DEC_REVISION_DEFENSEUR_2",
    "DEC_SABOTAGE_CIBLE_3_2",
    "advance_step2_to_2_2",
    "apply_choice",
    "apply_mammifere_duel_choice",
    "apply_oiseau_vigie_choice",
    "apply_repousse_finale",
    "apply_step2_def1",
    "apply_step2_def2",
    "clear_step2_pending_wait",
    "compute_parade_seuil",
    "effective_standing_for_accalmie",
    "ensure_builtin_migration_registered",
    "finish_step2_to_3_1",
    "get_edited_game_over",
    "insert_reve_on_track",
    "is_machine_active_this_turn",
    "is_tile_placeable",
    "list_legal_targets",
    "list_machines_targeting_parcel",
    "list_targeted_parcels",
    "lock_all_def2_in_place",
    "rebind_step_3_2_hand",
    "resolve_single_machine_attack",
    "step_until_decision",
    "sweep_gardiens",
)

# Types canoniques de DecisionRequest v7.0
DEC_OISEAU_CHOIX_JETON_1_1: str = "OISEAU_CHOIX_JETON_1_1"
DEC_OISEAU_CHOIX_DE_1_3: str = "OISEAU_CHOIX_DE_1_3"
DEC_HUMAIN_CHAMAN_2_1: str = "HUMAIN_CHAMAN_2_1"
DEC_MAMMIFERE_DUEL_2: str = "MAMMIFERE_DUEL_2"
DEC_OISEAU_VIGIE_2: str = "OISEAU_VIGIE_2"
DEC_POSE_DEFENSEUR_1: str = "POSE_DEFENSEUR_1"
DEC_POSE_DEFENSEUR_2: str = "POSE_DEFENSEUR_2"
DEC_REVISION_DEFENSEUR_2: str = "REVISION_DEFENSEUR_2"
DEC_ORDRE_CONSTRUCTION_3_1: str = "ORDRE_CONSTRUCTION_3_1"
DEC_CHOIX_CASE_GARDIEN: str = "CHOIX_CASE_GARDIEN"
DEC_LIBERATION_BATISSEUR_3_1: str = "LIBERATION_BATISSEUR_3_1"
DEC_LIBERATION_DEPOT_3_1: str = "LIBERATION_DEPOT_3_1"
DEC_PLACEMENT_NID_3_1: str = "PLACEMENT_NID_3_1"
DEC_SABOTAGE_CIBLE_3_2: str = "SABOTAGE_CIBLE_3_2"
DEC_REPTILE_POSE_CROC_3_2: str = "REPTILE_POSE_CROC_3_2"
DEC_CHOIX_CIBLE_REVE_3_2: str = "CHOIX_CIBLE_REVE_3_2"
DEC_ORDRE_NID_4_2: str = "ORDRE_NID_4_2"
DEC_DEPLOIEMENT_NID_4_2: str = "DEPLOIEMENT_NID_4_2"
DEC_ORDRE_ATTAQUE_5_1: str = "ORDRE_ATTAQUE_TACTIQUE_5_1"
DEC_ORDRE_RATISSAGE_5_2: str = "ORDRE_RATISSAGE_5_2"
DEC_PIEGE_ACCALMIE_5_2: str = "PIEGE_ACCALMIE_5_2"
DEC_ENRACINEMENT_6_1: str = "ENRACINEMENT_6_1"


def _transition_step(state: GameState, new_step: int) -> None:
    prev_step = state.step
    if prev_step != new_step:
        trk = _get_active_telemetry()
        if trk is not None:
            trk.on_step_transition(state, prev_step, new_step)
        state.step = new_step


# ---------------------------------------------------------------------------
# Règle native Essaim v7.0 : Déviations d'Insectes ±1 en 3.2 (INV-17)
# ---------------------------------------------------------------------------


def _peuple_order_key(state: GameState, seat_or_ray: int) -> int:
    return PEUPLE_DRAW_PRIORITY[state.cfg.peuples[seat_or_ray]]


def _seats_in_peuple_order(state: GameState) -> tuple[int, ...]:
    return tuple(sorted(range(state.cfg.n_players), key=lambda s: _peuple_order_key(state, s)))


def _seats_in_peuple_order_with_extras(state: GameState) -> tuple[int, ...]:
    """Ordre canonique des mains actives en 3.2 (sièges Peuples + 2e engin Patron + pioche bonus)."""
    base = _seats_in_peuple_order(state)
    out: list[int] = []
    p_drawer = state.patron_drawer_seat if state.cfg.patron_enabled else None
    has_p_extra = (
        state.cfg.patron_enabled and state.get_player_hand(PATRON_EXTRA_SEAT)[0] != CARD_NONE
    )
    inserted_p = False
    for s in base:
        out.append(s)
        if has_p_extra and p_drawer == s:
            out.append(PATRON_EXTRA_SEAT)
            inserted_p = True
    if has_p_extra and not inserted_p:
        out.append(PATRON_EXTRA_SEAT)
    if state.cfg.bonus_draw_mode != BONUS_DRAW_NONE:
        out.append(BONUS_SEAT)
    return tuple(out)


def _bug_b_step_queue(state: GameState, passed_mask: int = 0) -> None:
    if not state.cfg.has_insectes_peuple:
        return
    seats_seq = _seats_in_peuple_order_with_extras(state)
    for s in seats_seq:
        if (
            (passed_mask & (1 << s))
            or state.was_seat_altered_this_turn(s)
            or state.was_seat_deviated_by_bug_this_turn(s)
        ):
            continue
        card, _, _, lec_m, _ = state.get_player_hand(s)
        if not (1 <= card <= 12 and 1 <= lec_m <= TRACK_LEN):
            continue
        r, mt = (card - 1) // 2, (card - 1) % 2
        if state.is_machine_etouffee_this_turn(r, mt):
            continue
        if state.get_bugs_at_case(lec_m) < 1:
            continue
        shifts: list[str] = ["PASSER"]
        if lec_m > 1:
            shifts.append("M_MOINS_1")
        if lec_m < TRACK_LEN:
            shifts.append("M_PLUS_1")
        gov_i = state.cfg.seat_of_peuple("I")
        decideur = gov_i if gov_i is not None else (0 if s >= state.cfg.n_players else s)
        push_effect_decision(
            state,
            decideur,
            tuple(shifts),
            {
                "effect_kind": "BUG_DEVIATION_SYNAPTIQUE_3_2",
                "target_seat": s,
                "case": lec_m,
            },
            slot_id="SLOT_BUG_CERVEAU",
            profile="B",
            resume_tag="DEVIATION_3_2",
            resume_payload=(s, lec_m, passed_mask),
        )
        return


def _bug_b_handler(state: GameState, hook: str, ctx: dict[str, Any]) -> Any:
    """Règle native Essaim v7.0 : en 3.2, défausse 1 Insecte du rang M pour décaler M de ±1 (max 1/mobile/tour)."""
    if not state.cfg.has_insectes_peuple:
        return None
    if hook == HOOK_3_2_REVELATION:
        if ctx.get("phase") == "BUG_DEVIATIONS" or not ctx:
            _bug_b_step_queue(state, 0)
        return None
    if hook == HOOK_EFFECT_RESUME:
        choice = str(ctx["choice"])
        payload = ctx["payload"]
        s_int, c_int = int(payload[0]), int(payload[1])
        prev_passed = int(payload[2]) if len(payload) > 2 else 0
        trk_b = _get_active_telemetry()
        if trk_b is not None:
            trk_b.on_bug_3_2_decision(choice)
        if choice in ("M_MOINS_1", "M_PLUS_1"):
            push_continuation_sequence(state, (("BUG_B_CONTINUE_3_2", prev_passed),))
            bugs = state.get_bugs_at_case(c_int)
            if bugs >= 1:
                state.set_bugs_at_case(c_int, bugs - 1)
                _record_phys_ops(state, 1)
                delta = -1 if choice == "M_MOINS_1" else 1
                prim_permutation_piste(
                    state, "SHIFT_LECTURE_M", seat=s_int, delta_m=delta, rebind_tactique=True
                )
                state.mark_seat_deviated_by_bug_this_turn(s_int)
                card, _, _, new_m, _ = state.get_player_hand(s_int)
                if 1 <= card <= 12 and state.cfg.mode >= 3:
                    r_m, mt_m = (card - 1) // 2, (card - 1) % 2
                    dispatch_hook(
                        state,
                        HOOK_3_2_APRES_DEVIATION,
                        {
                            "seat": s_int,
                            "ray": r_m,
                            "m_type": mt_m,
                            "old_case": c_int,
                            "new_case": new_m,
                        },
                    )
                state.light_trigger(TRIG_INSECTE)
                if trk_b is not None:
                    trk_b.on_trigger_lit(TRIG_INSECTE)
                    trk_b.on_defense_bug_deviation(1)
                sweep_gardiens(state)
        else:
            push_continuation_sequence(state, (("BUG_B_CONTINUE_3_2", prev_passed | (1 << s_int)),))
    return None


def ensure_builtin_migration_registered() -> None:
    """Garantit l'enregistrement du slot Essaim natif `SLOT_BUG_CERVEAU:B`."""
    if get_tile_registration("SLOT_BUG_CERVEAU", "B") is None:
        register_tile(
            "SLOT_BUG_CERVEAU", "B", hooks=(HOOK_3_2_REVELATION, HOOK_EFFECT_RESUME)
        )(_bug_b_handler)


ensure_builtin_migration_registered()
__import__("engine.effects")


# ---------------------------------------------------------------------------
# Piste-horloge directe v7.0 (6 icônes, 0 pari, inclinaison à 90°, INV-10)
# ---------------------------------------------------------------------------


def _freeze_event_ctx(event_ctx: dict[str, Any] | None) -> tuple[tuple[str, Any], ...]:
    if not event_ctx:
        return ()
    return tuple(
        (str(k), v)
        for k, v in event_ctx.items()
        if isinstance(v, (int, str, bool, float, tuple, type(None)))
    )


def _sweep_gardiens_from(
    state: GameState,
    start_case: int,
    in_combat: bool,
    opened_total: int,
    frozen_event_ctx: tuple[tuple[str, Any], ...] = (),
) -> int:
    """Active directement tout Gardien droit présent sur une icône allumée `start_case..6` (INV-10)."""
    event_dict = dict(frozen_event_ctx) if frozen_event_ctx else None
    for case_num in range(start_case, TRACK_LEN + 1):
        if state.is_trigger_lit(case_num):
            state.clear_trigger(case_num)
            g_num, tilted = state.get_gardien_at_case(case_num)
            if g_num > 0 and not tilted:
                opened_total += 1
                resume_frame = (
                    "RESUME_SWEEP_GARDIENS",
                    case_num + 1,
                    1 if in_combat else 0,
                    opened_total,
                    frozen_event_ctx,
                )
                push_continuation_sequence(state, (resume_frame,))
                prim_partage_info_etat_gardien(
                    state,
                    "TRIGGER_GARDIEN_AT_ICON",
                    case_1_6=case_num,
                    event_ctx=event_dict,
                )
                if state._continuation and state._continuation[0] == resume_frame:
                    state._continuation.pop(0)
                else:
                    return opened_total

    state.triggers_lit = 0
    trk = _get_active_telemetry()
    if trk is not None:
        trk.on_gardien_sweep(
            state,
            repasses=0,
            opened=opened_total,
            in_combat=in_combat,
            opened_in_later_pass=0,
        )
    return opened_total


def sweep_gardiens(
    state: GameState,
    *,
    event_ctx: dict[str, Any] | None = None,
    telemetry: Any | None = None,
) -> int:
    """Activation directe de la Piste-horloge (icônes 1..6, inclinaison à 90°, INV-10)."""
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        if state.cfg.mode == 1:
            state.triggers_lit = 0
            return 0
        if state.triggers_lit == 0:
            return 0
        in_combat = state.step in (STEP_5_1_TACTIQUES, STEP_5_2_RATISSAGE)
        return _sweep_gardiens_from(
            state, 1, in_combat, 0, _freeze_event_ctx(event_ctx)
        )
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


# ---------------------------------------------------------------------------
# Gouvernance & aides Étape 2 (Forêt, Frontières, Rêves, Dépôt — zéro Furtivité/Pari)
# ---------------------------------------------------------------------------


def _governor_for_peuple(state: GameState, peuple_code: str) -> int:
    seat = state.cfg.seat_of_peuple(peuple_code)
    return seat if seat is not None else 0


# Tables immuables pré-allouées de cibles (zéro allocation de tuples dans les boucles chaudes)
_FORET_TARGETS: tuple[tuple[tuple[str, int, int], ...], ...] = tuple(
    tuple(("FORET", r, p) for p in range(MAX_P + 1)) for r in range(MAX_N)
)
_LIS_TARGETS: tuple[tuple[str, int], ...] = tuple(
    ("LISIERE", slot_idx) for slot_idx in range(NUM_SYNERGY_SLOTS)
)
_REVE_ACTIVATION_TARGETS: tuple[tuple[str, int], ...] = tuple(
    ("REVE_ACTIVATION", case_c) for case_c in range(TRACK_LEN + 1)
)
_DEPOT_TARGET: tuple[str] = ("DEPOT",)
_ALL_CANONICAL_TARGETS: tuple[tuple[Any, ...], ...] = (
    tuple(t for row in _FORET_TARGETS for t in row[1:])
    + _LIS_TARGETS
    + _REVE_ACTIVATION_TARGETS[1:]
    + (_DEPOT_TARGET,)
)
_DEF2_DEFINITIF_WRAP: dict[tuple[Any, ...], tuple[str, tuple[Any, ...]]] = {
    t: ("POSER_DEFINITIF", t) for t in _ALL_CANONICAL_TARGETS
}
_DEF2_REFLEXION_WRAP: dict[tuple[Any, ...], tuple[str, tuple[Any, ...]]] = {
    t: ("POSER_REFLEXION", t) for t in _ALL_CANONICAL_TARGETS
}
_RAYS_BY_N: tuple[tuple[int, ...], ...] = tuple(tuple(range(k)) for k in range(MAX_N + 1))
_LIS_SLOTS_BY_N: tuple[tuple[int, ...], ...] = tuple(
    tuple(range(2 * k)) for k in range(MAX_N + 1)
)
_DEF1_LOCAL_RANGES: dict[tuple[int, int], tuple[tuple[int, ...], tuple[int, ...]]] = {
    (n_val, s_val): (
        (s_val,),
        (s_val * 2, s_val * 2 + 1, ((s_val - 1) % n_val) * 2, ((s_val - 1) % n_val) * 2 + 1),
    )
    for n_val in range(3, MAX_N + 1)
    for s_val in range(n_val)
}
_STEP_2_1_CTX_BY_TOUR: tuple[dict[str, Any], ...] = tuple(
    {"tour": t, "step": "2.1"} for t in range(17)
)
_STEP_2_2_CTX_BY_TOUR: tuple[dict[str, Any], ...] = tuple(
    {"tour": t, "step": "2.2"} for t in range(17)
)


def _current_def_canonical_spot(state: GameState, seat: int, def_idx: int) -> tuple[Any, ...] | None:
    raw = state.get_player_def_loc_raw(seat, def_idx)
    if raw == 0:
        return None
    kind, a, b, _ = state.decode_def_loc(raw)
    if kind == "FORET":
        return _FORET_TARGETS[a][b]
    if kind == "LISIERE":
        return _LIS_TARGETS[a]
    if kind == "REVE_ACTIVATION":
        return _REVE_ACTIVATION_TARGETS[a]
    if kind == "DEPOT":
        return _DEPOT_TARGET
    return None


def is_tile_placeable(state: GameState, slot_idx: int) -> bool:
    """Vrai si la tuile de frontière `slot_idx` possède au moins 1 emplacement d'accueil libre (INV-15)."""
    if state.cfg.mode < 2 or not (0 <= slot_idx < 2 * state.cfg.n_players):
        return False
    tile_id = state.cfg.lisiere_slots[slot_idx]
    fam, _, _ = SYNERGY_META[tile_id]
    if fam == FAMILLE_GARDIEN:
        allowed = GARDIEN_ALLOWED_ICONS[tile_id]
        return any(state.get_gardien_at_case(c)[0] == 0 for c in allowed)
    if fam == FAMILLE_REVE:
        for i in range(TRACK_LEN):
            if not is_reve_code(state.get_tactique_at_rank(i)):
                return True
        return False
    if fam == FAMILLE_CROISSANCE:
        if not state.cfg.has_insectes_peuple:
            return False
        lisiere_idx = slot_idx // 2
        r0 = lisiere_idx
        r1 = (lisiere_idx + 1) % state.cfg.n_players
        for r in (r0, r1):
            for p in range(1, state.cfg.p_max + 1):
                if (
                    not state.is_route_forestiere(r, p)
                    and not state.machines_on_parcel(r, p)
                    and state.get_parcel_nid(r, p)[0] == 0
                ):
                    return True
        return False
    return False


def _list_legal_targets_impl(
    state: GameState,
    seat: int,
    *,
    is_first_defender: bool,
    exclude_own_def2: bool = False,
    force_global: bool = False,
) -> tuple[tuple[Any, ...], ...]:
    n = state.cfg.n_players
    p_max = state.cfg.p_max
    own_spot = _current_def_canonical_spot(state, seat, 1) if exclude_own_def2 else None

    use_global = force_global or (not is_first_defender)
    extra_targets: tuple[tuple[Any, ...], ...] = ()
    if is_first_defender and state.cfg.mode >= 3:
        portee_ctx: dict[str, Any] = {"seat": seat, "global_range": False, "extra_targets": []}
        dispatch_hook(state, HOOK_2_1_PORTEE_DEF1, portee_ctx)
        use_global = use_global or bool(portee_ctx.get("global_range"))
        extra_targets = tuple(portee_ctx.get("extra_targets", ()))

    all_rays = _RAYS_BY_N[n]
    # Humains (H) : le pion Tambour a accès à tout rayon dès le 1er temps (INV-03)
    is_humain_tambour_2_1 = (
        is_first_defender
        and state.cfg.accessories_enabled
        and state.cfg.peuples[seat] == "H"
        and state.get_humain_chaman_archetype(0) in (CHAMAN_NONE, CHAMAN_TAMBOUR)
    )
    own_ray_all_routes = is_first_defender and state.first_non_razed_from_border(seat) is None

    if not use_global:
        rays, lis_slots = _DEF1_LOCAL_RANGES[(n, seat)]
        if is_humain_tambour_2_1 or own_ray_all_routes:
            rays = all_rays
    else:
        rays = all_rays
        lis_slots = _LIS_SLOTS_BY_N[n]

    targets: list[tuple[Any, ...]] = []

    # 1. Parcelles Forêt non rasées
    for r in rays:
        f_row = _FORET_TARGETS[r]
        for p in range(1, p_max + 1):
            if not state.is_route_forestiere(r, p):
                targets.append(f_row[p])

    # 2. Tuiles de Synergie en frontière (construction si plaçable INV-15, ou rappel payant en Repousse v7.2/v7.4)
    if state.cfg.mode >= 2:
        for slot_idx in lis_slots:
            st, nb = state.get_lisiere_tile_state(slot_idx)
            cand_l = _LIS_TARGETS[slot_idx]
            if own_spot == cand_l:
                nb = max(0, nb - 1)
            if nb >= 2:
                continue
            if (st == LISIERE_UNCONSTRUCTED and is_tile_placeable(state, slot_idx)) or (
                st == LISIERE_CONSTRUCTED and state.can_recall_lisiere_slot(slot_idx)
            ):
                targets.append(cand_l)

    # 3. Dépôt de Sabotage (ouvert en 2.1 ET en 2.2 tant qu'il porte >= 1 Sabotage et < 2 occupants, INV-04 / INV-15)
    if state.depot_sabotage_stock >= 1:
        occ = state.get_depot_total_occupancy()
        if own_spot == _DEPOT_TARGET:
            occ = max(0, occ - 1)
        if occ < DEPOT_CAP:
            targets.append(_DEPOT_TARGET)

    # 4. Activation de Rêve sur la Réglette (ouverte en 2.1 ET en 2.2, Mode >= 2)
    if state.cfg.mode >= 2:
        for c_num in range(1, TRACK_LEN + 1):
            if is_reve_code(state.get_tactique_at_rank(c_num - 1)):
                targets.append(_REVE_ACTIVATION_TARGETS[c_num])

    if extra_targets and not use_global:
        for ext_t in extra_targets:
            if ext_t not in targets:
                targets.append(ext_t)

    # Repli ultime anti-blocage si 0 cible
    if not targets and is_first_defender and not use_global:
        for r in all_rays:
            f_row = _FORET_TARGETS[r]
            for p in range(1, p_max + 1):
                if not state.is_route_forestiere(r, p):
                    targets.append(f_row[p])

    return tuple(targets)


def list_legal_targets(
    state: GameState,
    seat: int,
    *,
    is_first_defender: bool,
    exclude_own_def2: bool = False,
) -> tuple[tuple[Any, ...], ...]:
    """Énumère toutes les poses légales v7.0 (Forêt, Frontières plaçables, Dépôt, Rêves)."""
    return _list_legal_targets_impl(
        state,
        seat,
        is_first_defender=is_first_defender,
        exclude_own_def2=exclude_own_def2,
    )


def _apply_defender_target(
    state: GameState, seat: int, def_idx: int, target: tuple[Any, ...], face: int
) -> None:
    kind = target[0]
    if kind == "FORET":
        _, r, p = target
        state.place_defender_foret(seat, def_idx, int(r), int(p), face, couche=False)
        _record_phys_ops(state, 1)
    elif kind == "LISIERE":
        _, slot_idx = target
        state.place_defender_lisiere_tile(seat, def_idx, int(slot_idx), face)
        _record_phys_ops(state, 1)
    elif kind == "DEPOT":
        state.place_defender_depot(seat, def_idx, face)
        _record_phys_ops(state, 1)
    elif kind == "REVE_ACTIVATION":
        _, case_c = target
        state.place_defender_reve_activation(seat, int(case_c), face, def_idx=def_idx)
        _record_phys_ops(state, 1)
    elif kind == "PASSER_IMPASSE":
        state.mark_defender_impasse(seat, def_idx, face)
        return
    else:
        raise ValueError(f"Cible Défenseur invalide : {target}")


def apply_mammifere_duel_choice(
    state: GameState,
    place_defi: bool,
    ray: int,
    p: int,
    *,
    telemetry: Any | None = None,
) -> None:
    seat_m = state.cfg.seat_of_peuple("M")
    if not state.cfg.accessories_enabled or seat_m is None:
        return
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        if telemetry is not None:
            telemetry.record_player_decision(state, seat_m)
        if place_defi and not state.is_route_forestiere(ray, p):
            state.set_duel_defi(ray, p)
            _record_phys_ops(state, 1)
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def apply_oiseau_vigie_choice(
    state: GameState,
    choice: Any,
    *,
    telemetry: Any | None = None,
) -> None:
    """Applique la pose ou l'ajustement de la Vigie sans polarité par O ('PASSER' ou (kind, idx))."""
    seat_o = state.cfg.seat_of_peuple("O")
    if not state.cfg.accessories_enabled or seat_o is None:
        return
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        if telemetry is not None:
            telemetry.record_player_decision(state, seat_o)
        if choice == "PASSER" or choice is None:
            return
        kind, idx = choice
        cur = state.get_vigie_signal()
        if cur[:3] == (True, int(kind), int(idx)):
            return
        state.set_vigie_signal(True, int(kind), int(idx), locked=False)
        _record_phys_ops(state, 1)
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def _list_oiseau_vigie_options(state: GameState) -> tuple[Any, ...]:
    opts: list[Any] = ["PASSER"]
    for r in range(state.cfg.n_players):
        opts.append((VIGIE_KIND_RAY, r))
    for k in range(TRACK_LEN):
        opts.append((VIGIE_KIND_RANK, k))
    return tuple(opts)


def clear_step2_pending_wait(state: GameState) -> None:
    if not state._continuation or state._continuation[0][0] != "WAIT_DECISION":
        return
    req = state._continuation[0][1]
    if req.decision_type in (
        DEC_POSE_DEFENSEUR_1,
        DEC_POSE_DEFENSEUR_2,
        DEC_REVISION_DEFENSEUR_2,
        DEC_HUMAIN_CHAMAN_2_1,
        DEC_MAMMIFERE_DUEL_2,
        DEC_OISEAU_VIGIE_2,
    ):
        state._continuation.pop(0)
        if state._continuation and state._continuation[0][0] in (
            "APPLY_DEF1",
            "APPLY_DEF2_INIT",
            "STEP2_REV_QUEUE",
            "APPLY_HUMAIN_CHAMAN_2_1",
            "APPLY_MAMMIFERE_DUEL_2",
            "APPLY_OISEAU_VIGIE_2",
        ):
            state._continuation.pop(0)


def advance_step2_to_2_2(state: GameState, *, telemetry: Any | None = None) -> None:
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        clear_step2_pending_wait(state)
        state.set_step2_pass_state(0, False)
        _transition_step(state, STEP_2_2_DEF2)
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def finish_step2_to_3_1(state: GameState, *, telemetry: Any | None = None) -> None:
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        clear_step2_pending_wait(state)
        lock_all_def2_in_place(state)
        _transition_step(state, STEP_3_1_CONSTRUCT)
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def apply_step2_def1(
    state: GameState,
    seat: int,
    target: tuple[Any, ...],
    *,
    check_legal: bool = True,
    telemetry: Any | None = None,
) -> None:
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        if check_legal:
            legal = list_legal_targets(state, seat, is_first_defender=True)
            if legal:
                assert target in legal, f"Cible 2.1 illégale pour siège {seat} : {target}"
        if (
            state.cfg.accessories_enabled
            and state.cfg.peuples[seat] == "H"
            and state.get_humain_chaman_archetype(0) == CHAMAN_NONE
        ):
            if target[0] == "FORET" and int(target[1]) != seat:
                state.set_humain_chaman_archetype(0, CHAMAN_TAMBOUR)
            elif target[0] == "REVE_ACTIVATION":
                state.set_humain_chaman_archetype(0, CHAMAN_CHANT)
            else:
                state.set_humain_chaman_archetype(0, CHAMAN_TAMBOUR)
        _apply_defender_target(state, seat, 0, target, FACE_DEFINITIF)
        if telemetry is not None:
            telemetry.record_player_decision(state, seat)
        trk = _get_active_telemetry()
        if trk is not None:
            t_kind = str(target[0])
            trk.on_step2_def1_placed(t_kind)
            if t_kind in ("FORET", "LISIERE"):
                rays_loc, slots_loc = _DEF1_LOCAL_RANGES[(state.cfg.n_players, seat)]
                is_h_tambour = (
                    state.cfg.accessories_enabled
                    and state.cfg.peuples[seat] == "H"
                    and state.get_humain_chaman_archetype(0) == CHAMAN_TAMBOUR
                )
                out_of_local = (
                    (t_kind == "FORET" and int(target[1]) not in rays_loc and not is_h_tambour)
                    or (t_kind == "LISIERE" and int(target[1]) not in slots_loc)
                )
                if out_of_local and state.cfg.mode <= 2:
                    trk.ok_def1_global_fallback += 1
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def apply_step2_def2(
    state: GameState,
    seat: int,
    action: tuple[str, Any],
    *,
    check_legal: bool = True,
    telemetry: Any | None = None,
) -> bool:
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        act_type, target = action
        if act_type == "GARDER_REFLEXION":
            if telemetry is not None:
                telemetry.record_player_decision(state, seat)
            return False
        if act_type == "VERROUILLER_DEFINITIF":
            state.flip_defender2_to_definitif_in_place(seat)
            if state.cfg.accessories_enabled and state.cfg.peuples[seat] == "O":
                state.lock_vigie_signal()
            _record_phys_ops(state, 1)
            if telemetry is not None:
                telemetry.record_player_decision(state, seat)
            return False

        face = (
            FACE_DEFINITIF
            if act_type in ("POSER_DEFINITIF", "DEPLACER_DEFINITIF")
            else FACE_REFLEXION
        )
        prev_spot = _current_def_canonical_spot(state, seat, 1)
        if check_legal:
            legal = list_legal_targets(state, seat, is_first_defender=False, exclude_own_def2=True)
            if legal:
                assert target in legal, f"Cible 2.2 illégale pour siège {seat} : {target}"
        _apply_defender_target(state, seat, 1, target, face)
        if face == FACE_DEFINITIF and state.cfg.accessories_enabled and state.cfg.peuples[seat] == "O":
            state.lock_vigie_signal()
        if telemetry is not None:
            telemetry.record_player_decision(state, seat)
        moved = prev_spot != target
        if moved and prev_spot is not None:
            trk = _get_active_telemetry()
            if trk is not None:
                trk.on_step2_revision_moved()
        return moved
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def lock_all_def2_in_place(state: GameState) -> None:
    """Verrouille tous les 2es Défenseurs en place, fige la Vigie (INV-03) et note l'éligibilité Éveil."""
    flipped = 0
    for s in range(state.cfg.n_players):
        if state.get_player_def_loc_raw(s, 1) != 0 and not state.is_player_def2_definitif(s):
            state.flip_defender2_to_definitif_in_place(s)
            flipped += 1
    if state.cfg.accessories_enabled and state.cfg.seat_of_peuple("O") is not None:
        state.lock_vigie_signal()
    if flipped > 0:
        _record_phys_ops(state, flipped)

    if not state.step2_locked:
        trk = _get_active_telemetry()
        if trk is not None:
            trk.on_step2_locked_summary(state)
            if state.is_eveil_attempt_eligible():
                paid_recall = (
                    state.cfg.enracinement_enabled
                    and state.cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF
                )
                req_ev = state.cfg.nb_animaux_sauvages + 1
                if is_eveil_rooted_mode(state.cfg.early_end_mode):
                    rooted_delta = 0
                    if paid_recall:
                        for idx in range(2 * state.cfg.n_players):
                            if SYNERGY_META[state.cfg.lisiere_slots[idx]][0] != FAMILLE_GARDIEN:
                                continue
                            st_l, nb_l = state.get_lisiere_tile_state(idx)
                            if st_l == LISIERE_CONSTRUCTED and nb_l == 2:
                                rooted_delta += 1
                    if state.count_rooted_gardiens() + rooted_delta >= req_ev:
                        trk.on_reveil_attempt(state)
                else:
                    g_delta = 0
                    for idx in range(2 * state.cfg.n_players):
                        if SYNERGY_META[state.cfg.lisiere_slots[idx]][0] != FAMILLE_GARDIEN:
                            continue
                        st_l, nb_l = state.get_lisiere_tile_state(idx)
                        if st_l == LISIERE_UNCONSTRUCTED and nb_l == 2:
                            g_delta += 1
                        elif paid_recall and st_l == LISIERE_CONSTRUCTED and nb_l == 2:
                            g_delta -= 1
                    if state.count_gardiens_on_track() + g_delta >= req_ev:
                        trk.on_reveil_attempt(state)

    state.step2_locked = True


# ---------------------------------------------------------------------------
# Étape 3.1 : Constructions, Rappels payants en Repousse (v7.2), Bonus 3J & Dépôt
# ---------------------------------------------------------------------------


def insert_reve_on_track(state: GameState, r_num: int) -> int | None:
    """Pose un Rêve construit sur le rang libre de Rêve le plus à droite (6, 5, ...)."""
    assert 1 <= r_num <= 10
    target_idx: int | None = None
    for idx in range(TRACK_LEN - 1, -1, -1):
        if not is_reve_code(state.get_tactique_at_rank(idx)):
            target_idx = idx
            break
    assert target_idx is not None, "Aucune case libre sur la Réglette pour poser le Rêve"
    state.set_tactique_at_rank(target_idx, TILE_R_BASE + r_num)
    _record_phys_ops(state, 1)
    return None


def _tracked_builders_on_slot(state: GameState, slot_idx: int) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for s in range(state.cfg.n_players):
        for d in (0, 1):
            raw = state.get_player_def_loc_raw(s, d)
            if raw != 0:
                kind, a, _, _ = state.decode_def_loc(raw)
                if kind == "LISIERE" and a == slot_idx:
                    out.append((s, d))
    return out


def _send_slot_builders_to_waiting(
    state: GameState,
    slot_idx: int,
    *,
    keep_unconstructed: bool = False,
    final_status: int | None = None,
) -> None:
    tracked = _tracked_builders_on_slot(state, slot_idx)
    for s, d in tracked:
        state.mark_defender_waiting(s, d)
    if final_status is not None:
        new_st = final_status
    else:
        new_st = LISIERE_UNCONSTRUCTED if keep_unconstructed else LISIERE_CONSTRUCTED
    state.set_lisiere_tile_state(slot_idx, new_st, 0)
    if tracked:
        _record_phys_ops(state, len(tracked))


def _valid_frontier_parcels_3_1(
    state: GameState, slot_idx: int
) -> tuple[tuple[int, int], ...]:
    """INV-15 v7.0 : à 3J, toute parcelle non-Route de l'un des 2 rayons de cette frontière."""
    lisiere_idx = slot_idx // 2
    r0 = lisiere_idx
    r1 = (lisiere_idx + 1) % state.cfg.n_players
    valid: list[tuple[int, int]] = []
    for r in (r0, r1):
        for p in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(r, p) and (r, p) not in valid:
                valid.append((r, p))
    return tuple(valid)


def _liberation_options_one(
    state: GameState, slot_idx: int
) -> tuple[tuple[int, int, int, int], ...]:
    """Options de libération 3J d'1 des 2 bâtisseurs : `(b_seat, b_def_idx, ray, p)`."""
    valid_parcels = _valid_frontier_parcels_3_1(state, slot_idx)
    if not valid_parcels:
        return ()
    tracked = _tracked_builders_on_slot(state, slot_idx)
    opts: list[tuple[int, int, int, int]] = []
    for b_seat, b_def in tracked:
        for r, p in valid_parcels:
            opts.append((b_seat, b_def, r, p))
    return tuple(opts)


def _apply_builder_liberation(
    state: GameState, slot_idx: int, choice: tuple[int, int, int, int]
) -> None:
    _ = slot_idx
    b_seat, b_def, r, p = choice
    assert b_seat >= 0, f"Bâtisseur non tracé interdit en v7.0 : {choice}"
    state.place_defender_foret(b_seat, b_def, r, p, FACE_DEFINITIF, couche=False)
    _record_phys_ops(state, 1)
    trk = _get_active_telemetry()
    if trk is not None and state.cfg.n_players == 3:
        trk.ok_liberation_batisseur_3j += 1


def _resolve_depot_3_1(state: GameState) -> DecisionRequest | None:
    """Résout le Dépôt de Sabotage en 3.1 avant ouverture des paravents (INV-04 / INV-15)."""
    if state.depot_sabotage_stock < 1 or state.get_depot_total_occupancy() < DEPOT_CAP:
        return None
    verb_semer_au_sac(state, "SABOTAGE", 1)
    ins_disc = state.depot_insects
    if ins_disc > 0:
        state.depot_insects = 0
        _record_phys_ops(state, ins_disc)
    trk = _get_active_telemetry()
    if trk is not None:
        trk.depot_activations += 1

    defs = state.list_defenders_on_depot()
    last = state.get_depot_last_placer()
    state.clear_depot_last_placer()

    # Bonus 3J : uniquement lorsque 2 Défenseurs occupent le Dépôt (INV-15 / INV-18)
    if state.cfg.n_players == 3 and len(defs) == 2:
        second = last if (last is not None and last in defs) else defs[-1]
        first = defs[0] if defs[1] == second else defs[1]
        state.mark_defender_waiting(first[0], first[1])
        _record_phys_ops(state, 1)
        s2, d2 = second
        own_parcels = tuple(
            (s2, p)
            for p in range(1, state.cfg.p_max + 1)
            if not state.is_route_forestiere(s2, p)
        )
        if not own_parcels:
            state.mark_defender_waiting(s2, d2)
            _record_phys_ops(state, 1)
            return None
        if len(own_parcels) == 1:
            r2, p2 = own_parcels[0]
            state.place_defender_foret(s2, d2, r2, p2, FACE_DEFINITIF, couche=False)
            _record_phys_ops(state, 1)
            if trk is not None:
                trk.ok_liberation_batisseur_3j += 1
            return None
        req_dep = DecisionRequest(
            decideur=s2,
            decision_type=DEC_LIBERATION_DEPOT_3_1,
            options=own_parcels,
            context={"seat": s2, "def_idx": d2, "tour": state.tour},
        )
        push_continuation_sequence(
            state,
            (
                ("WAIT_DECISION", req_dep),
                ("APPLY_LIBERATION_DEPOT_3_1", s2, d2),
            ),
        )
        return req_dep

    for s, d in defs:
        state.mark_defender_waiting(s, d)
    if defs:
        _record_phys_ops(state, len(defs))
    return None


def rebind_step_3_2_hand(state: GameState, seat: int) -> None:
    card, d1, d2, lec_m, _ = state.get_player_hand(seat)
    if 1 <= card <= 12 and 1 <= lec_m <= TRACK_LEN:
        state.set_player_hand(seat, card, d1, d2, lec_m, lec_m)


# ---------------------------------------------------------------------------
# Étape 5 : Attaques, Parades, Posture, Pièges d'Accalmie & Routes
# ---------------------------------------------------------------------------


def is_machine_active_this_turn(state: GameState, ray: int, m_type: int) -> bool:
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos == 0:
        return False
    if state.is_machine_etouffee_this_turn(ray, m_type):
        return False
    if st == MACHINE_STATUS_RATISSAGE:
        return True
    target_card = machine_card_code(ray, m_type)
    for s in state.iter_hand_seats():
        card, _, _, _, bound_t = state.get_player_hand(s)
        if card == target_card and bound_t > 0:
            return True
    return False


def _effective_machine_power(state: GameState, ray: int, m_type: int) -> tuple[int, int]:
    rouges = state.get_machine_effective_rouges(ray, m_type)
    _, bleus = state.get_machine_tokens(ray, m_type)
    return rouges, bleus


def _is_effective_charge(state: GameState, rank_1_6: int, is_ratissage: bool) -> bool:
    """Vrai si l'attaque est en Mode Charge (bandelette d'Acte OU Loi passive R8 Boiúna)."""
    if is_ratissage:
        return False
    return is_tactique_charge(rank_1_6, state.tour) or is_boiuna_charge_rank(state, rank_1_6)


def compute_parade_seuil(
    state: GameState,
    ray: int,
    m_type: int,
    target_p: int,
    tactique: TactiqueSpec,
    *,
    cible_type: str = "SUR_PLACE",
    is_ratissage: bool = False,
) -> int:
    """Calcule le Seuil de Parade effectif (plancher 1, INV-07 & R8 Boiúna)."""
    base = state.cfg.seuil_base_parcel(target_p)
    is_charge = _is_effective_charge(state, tactique.code, is_ratissage)
    rouges, bleus = _effective_machine_power(state, ray, m_type)
    if is_charge:
        rouges = 0
        if ignores_blue_in_charge_mode(state.cfg.charge_mode):
            bleus = 0
    extra_mod = (
        state.get_global_mod_seuil_turn()
        + state.get_machine_seuil_mod_turn(ray, m_type)
        + state.get_parcel_seuil_mod_turn(ray, target_p)
    )
    ctx: dict[str, Any] = {
        "ray": ray,
        "m_type": m_type,
        "target_p": target_p,
        "tactique": tactique.tile_id,
        "cible_type": cible_type,
        "is_ratissage": is_ratissage,
        "is_charge": is_charge,
        "rouges": rouges,
        "bleus": bleus,
        "delta_seuil": 0,
    }
    dispatch_hook(state, HOOK_5_SEUIL_PARADE, ctx)
    raw = (
        base
        + int(ctx["rouges"])
        - int(ctx["bleus"])
        + tactique.mod_seuil
        + extra_mod
        + int(ctx["delta_seuil"])
    )
    return max(1, raw)


def _check_route_guard_block(
    state: GameState, ray: int, origin_pos: int, dest_p: int
) -> bool:
    """G7 Le Tapir : un Défenseur debout sur une Route sautée annule la 1re machine et se couche."""
    if abs(dest_p - origin_pos) <= 1:
        return False
    step_dir = 1 if dest_p > origin_pos else -1
    for mid_p in range(origin_pos + step_dir, dest_p, step_dir):
        if not state.is_route_forestiere(ray, mid_p):
            continue
        guards = state.list_standing_defenders_on_route(ray, mid_p)
        if guards:
            s_g, d_g = guards[0]
            state.set_defender_couche(s_g, d_g, True)
            _record_phys_ops(state, 1)
            trk = _get_active_telemetry()
            if trk is not None:
                trk.route_guard_blocks += 1
                trk.bourbier_blocks += 1
            return True
    return False


def _handle_route_creation(state: GameState, ray: int, razed_p: int) -> None:
    """Transforme `(ray, razed_p)` en Route Forestière (0/0), vide la case (INV-14) et replie les machines."""
    trk = _get_active_telemetry()
    if trk is not None:
        trk.ok_routes_created += 1
    ops = 0
    ins_here = state.get_parcel_insectes(ray, razed_p)
    m_num, _ = state.get_parcel_nid(ray, razed_p)
    if m_num > 0:
        state.clear_nid(m_num)
        ops += 1
        l_slot = state.find_lisiere_slot_by_tile_id(f"M{m_num}")
        if l_slot is not None:
            for s_l, d_l in _tracked_builders_on_slot(state, l_slot):
                state.mark_defender_waiting(s_l, d_l)
                ops += 1
            state.set_lisiere_tile_state(l_slot, LISIERE_UNCONSTRUCTED, 0)
        if trk is not None:
            trk.ok_contact_nid_renvois += 1
            if ins_here > 0:
                trk.ok_contact_nid_insectes_perdus += ins_here

    if ins_here > 0:
        state.set_parcel_insectes(ray, razed_p, 0)
        ops += ins_here
    if state.get_parcel_piege(ray, razed_p) != PIEGE_AUCUN:
        state.set_parcel_piege(ray, razed_p, PIEGE_AUCUN)
        ops += 1
    if state.get_croc_parcel() == (ray, razed_p):
        state.clear_croc()
        ops += 1
    duel_st, duel_r, duel_p = state.get_duel_state()
    if duel_st != DUEL_NONE and duel_r == ray and duel_p == razed_p:
        state.clear_duel()
        ops += 1

    for s in range(state.cfg.n_players):
        for d in (0, 1):
            raw = state.get_player_def_loc_raw(s, d)
            if raw != 0:
                kind, a, b, _ = state.decode_def_loc(raw)
                if kind == "FORET" and a == ray and b == razed_p:
                    state.remove_player_defender(s, d)
                    ops += 1
    state.set_parcel_defenseurs(ray, razed_p, 0)

    # Repli automatique des machines présentes sur `(ray, razed_p)`
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, st, pending_s = state.get_machine_pos_status(ray, mt)
        if st == MACHINE_STATUS_RETIRED or pos != razed_p:
            continue
        p_back = state.next_non_razed_towards_border(ray, razed_p)
        if p_back is not None:
            state.set_machine_pos_status(ray, mt, p_back, st, pending_s)
            ops += 1
            if trk is not None:
                trk.ok_repli_bordure += 1
                if p_back < razed_p - 1:
                    trk.ok_pont_routier_jumps += 1
        else:
            p_fwd = state.next_non_razed_towards_heart(ray, razed_p)
            if p_fwd is not None:
                state.set_machine_pos_status(ray, mt, p_fwd, st, pending_s)
                ops += 1
                if trk is not None:
                    trk.ok_repli_coeur_exception += 1
                    if p_fwd > razed_p + 1:
                        trk.ok_pont_routier_jumps += 1
            else:
                r_tok, b_tok = state.get_machine_tokens(ray, mt)
                state.set_machine_pos_status(ray, mt, 0, MACHINE_STATUS_RETIRED, False)
                state.set_machine_tokens(ray, mt, 0, 0)
                if state.has_machine_alteration(ray, mt):
                    state.set_machine_alteration(ray, mt, False)
                    ops += 1
                ops += 1 + r_tok + b_tok
                if trk is not None:
                    trk.ok_retrait_definitif_machine += 1
    if ops > 0:
        _record_phys_ops(state, ops)


def _maybe_flip_duel_on_parade_or_trap(state: GameState, ray: int, target_p: int) -> None:
    if (
        not state.is_route_forestiere(ray, target_p)
        and state.get_duel_state() == (DUEL_DEFI, ray, target_p)
        and state.flip_duel_to_territoire_tenu()
    ):
        _record_phys_ops(state, 1)


def _clear_mobile_die_after_attack(state: GameState, ray: int, m_type: int) -> None:
    target_code = machine_card_code(ray, m_type)
    for s in state.iter_hand_seats():
        card, d1, d2, lec_m, bound_t = state.get_player_hand(s)
        if card == target_code and bound_t != 0:
            state.set_player_hand(s, card, d1, d2, lec_m, 0)
            break


def effective_standing_for_accalmie(state: GameState, ray: int, p: int) -> int:
    """Nombre effectif de Défenseurs debout pour le Piège d'accalmie (compte Insectes sur M2, INV-09)."""
    standing = state.count_standing_defenders_on_parcel(ray, p)
    if (
        state.cfg.mode >= 3
        and state.cfg.profile_for_slot("M2") is not None
        and state.get_parcel_nid(ray, p)[0] == 2
    ):
        standing += state.get_parcel_insectes(ray, p)
    return standing


def _eligible_accalmie_parcels_for_ray(state: GameState, ray: int) -> tuple[int, ...]:
    """Parcelles éligibles au Piège d'accalmie en fin d'attaques pour `ray` (INV-09)."""
    if state.ray_has_personal_trap(ray):
        return ()
    out: list[int] = []
    for p in range(1, state.cfg.p_max + 1):
        if state.is_route_forestiere(ray, p):
            continue
        if state.machines_on_parcel(ray, p):
            continue
        if effective_standing_for_accalmie(state, ray, p) >= 2:
            out.append(p)
    return tuple(out)


def _dismantle_patron_ray_tiles(state: GameState, ray: int) -> int:
    """Démonte en v7.3 toutes les tuiles actives gouvernées par le Peuple du rayon inspecté blessé."""
    if state.cfg.mode < 2:
        return 0
    peuple_code = state.cfg.peuples[ray]
    trk = _get_active_telemetry()
    sommeil_was_met = state.is_sommeil_pattern_met()
    req_som = state.cfg.sommeil_required_reves()
    dismantled = 0

    for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
        fam, orig_p, num = SYNERGY_META[tid]
        if orig_p != peuple_code:
            continue
        if state.is_slot_rooted(slot_idx):
            continue
        st_l, _ = state.get_lisiere_tile_state(slot_idx)
        if st_l != LISIERE_CONSTRUCTED:
            continue

        extra_ops = 0
        for s_l, d_l in _tracked_builders_on_slot(state, slot_idx):
            state.mark_defender_waiting(s_l, d_l)
            extra_ops += 1
        state.set_lisiere_tile_state(slot_idx, LISIERE_UNCONSTRUCTED, 0)

        broke_head_reve = False
        was_rank_1 = False
        if fam == FAMILLE_GARDIEN:
            for c in range(1, TRACK_LEN + 1):
                if state.get_gardien_at_case(c)[0] == num:
                    state.set_gardien_at_case(c, 0, False)
                    break
        elif fam == FAMILLE_CROISSANCE:
            state.clear_nid(num)
        elif fam == FAMILLE_REVE:
            rank_r = state.find_tactique_rank(TILE_R_BASE + num)
            if rank_r is not None:
                if rank_r == 0:
                    was_rank_1 = True
                if req_som > 0 and rank_r < req_som:
                    broke_head_reve = True
                state.set_tactique_at_rank(rank_r, rank_r + 1)
                for s_d, d_d in state.list_defenders_on_reve_case(
                    rank_r + 1, standing_only=False
                ):
                    state.mark_defender_waiting(s_d, d_d)
                    extra_ops += 1

        _record_phys_ops(state, 1 + extra_ops)
        dismantled += 1
        if trk is not None and hasattr(trk, "on_patron_tile_dismantled"):
            trk.on_patron_tile_dismantled(
                tid,
                fam,
                state.tour,
                broke_head_reve=broke_head_reve,
                was_rank_1=was_rank_1,
            )

    if (
        dismantled > 0
        and sommeil_was_met
        and not state.is_sommeil_pattern_met()
        and trk is not None
        and hasattr(trk, "on_patron_sommeil_broken")
    ):
        trk.on_patron_sommeil_broken(state.tour)

    return dismantled


def _resolve_machine_targets_from(
    state: GameState,
    ray: int,
    m_type: int,
    tactique: TactiqueSpec,
    effective_ratissage: bool,
    targets: tuple[tuple[str, int], ...],
    start_idx: int,
    damaged_parcels: int,
    parried_strikes: int,
    executed_strikes: int,
    curupira_active: bool = False,
) -> None:
    trk = _get_active_telemetry()
    aborted_by_route_guard = False
    trees_cut_on_ray = False
    event_ctx: dict[str, Any] = {}

    if (
        trk is not None
        and start_idx == 0
        and not effective_ratissage
        and not is_tactique_charge(tactique.code, state.tour)
        and is_boiuna_charge_rank(state, tactique.code)
    ):
        trk.record_tile_activation("R8", 1)

    # Contrôle pré-frappe de la garde de Route (G7 Le Tapir) : toute tentative de sauter une Route
    # gardée (cible radiale DEVANT/DERRIERE ou avancée sur Route déjà existante) annule toute
    # l'activation de l'engin (0 frappe, 0 avancée, 0 Rouge, marqueur de Tour laissé droit).
    if start_idx == 0:
        cur_m_pos, cur_m_st, _ = state.get_machine_pos_status(ray, m_type)
        if cur_m_pos > 0:
            for c_type_pre, target_p_pre in targets:
                if state.is_route_forestiere(ray, target_p_pre):
                    continue
                if c_type_pre in ("DEVANT", "DERRIERE") and _check_route_guard_block(
                    state, ray, cur_m_pos, target_p_pre
                ):
                    aborted_by_route_guard = True
                    break
            if (
                not aborted_by_route_guard
                and not curupira_active
                and not effective_ratissage
                and cur_m_st == MACHINE_STATUS_NORMAL
                and tactique.avancee > 0
                and not state.is_duel_territoire_tenu_at(ray, cur_m_pos)
            ):
                p_adv_pre = state.next_non_razed_towards_heart(ray, cur_m_pos)
                if (
                    p_adv_pre is not None
                    and not state.is_duel_territoire_tenu_at(ray, p_adv_pre)
                    and _check_route_guard_block(state, ray, cur_m_pos, p_adv_pre)
                ):
                    aborted_by_route_guard = True

    is_charge_atk = _is_effective_charge(state, tactique.code, effective_ratissage)
    systematic_charge = is_charge_atk and is_systematic_charge_mode(state.cfg.charge_mode)
    gained_red_pre_trigger = False

    def _maybe_grant_systematic_charge_red() -> None:
        nonlocal gained_red_pre_trigger
        if not systematic_charge or gained_red_pre_trigger:
            return
        cur_p_c, cur_st_c, _ = state.get_machine_pos_status(ray, m_type)
        if cur_st_c == MACHINE_STATUS_RETIRED or cur_p_c == 0:
            return
        r_tok_c, b_tok_c = state.get_machine_tokens(ray, m_type)
        if r_tok_c < 15:
            state.set_machine_tokens(ray, m_type, r_tok_c + 1, b_tok_c)
            _record_phys_ops(state, 1)
            gained_red_pre_trigger = True
            if trk is not None:
                trk.on_charge_gain(1, tour=state.tour)

    if not aborted_by_route_guard:
        for t_idx in range(start_idx, len(targets)):
            c_type, target_p = targets[t_idx]
            if state.is_route_forestiere(ray, target_p):
                continue

            if c_type in ("DEVANT", "DERRIERE"):
                cur_m_pos, _, _ = state.get_machine_pos_status(ray, m_type)
                if cur_m_pos > 0 and _check_route_guard_block(state, ray, cur_m_pos, target_p):
                    aborted_by_route_guard = True
                    break

            executed_strikes += 1
            if trk is not None:
                law_cnt = 0
                if curupira_active:
                    law_cnt += 1
                if not effective_ratissage and is_boiuna_charge_rank(state, tactique.code):
                    law_cnt += 1
                trk.on_machine_strike(state, ray, law_cnt)

            # Chaîne des parades (1: Croc -> 2: Piège personnel -> 3: Parade classique)
            # Maillon 1 : Croc Reptile prioritaire sur Piège personnel (INV-09)
            if state.get_croc_parcel() == (ray, target_p):
                state.clear_croc()
                _record_phys_ops(state, 1)
                if trk is not None:
                    trk.ok_pieges_triggered += 1
                    trk.on_defense_piege(1)
                _maybe_grant_systematic_charge_red()
                if trk is not None:
                    trk.on_trigger_lit(TRIG_PIEGEAGE)
                state.light_trigger(TRIG_PIEGEAGE)
                event_ctx["trapped_ray"] = ray
                event_ctx["trapped_m_type"] = m_type
                event_ctx["is_croc"] = True
                _maybe_flip_duel_on_parade_or_trap(state, ray, target_p)
                parried_strikes += 1
                if state.cfg.mode >= 3:
                    dispatch_hook(
                        state,
                        HOOK_5_APRES_PARADE_PIEGE,
                        {"ray": ray, "m_type": m_type, "target_p": target_p, "is_croc": True},
                    )
                continue

            # Maillon 2 : Piège personnel du rayon (SINGLE_STRIKE -> retourne en réserve du rayon)
            if state.get_parcel_piege(ray, target_p) == PIEGE_ACTIF:
                state.set_parcel_piege(ray, target_p, PIEGE_AUCUN)
                _record_phys_ops(state, 1)
                if trk is not None:
                    trk.ok_pieges_triggered += 1
                    trk.on_defense_piege(1)
                _maybe_grant_systematic_charge_red()
                if trk is not None:
                    trk.on_trigger_lit(TRIG_PIEGEAGE)
                state.light_trigger(TRIG_PIEGEAGE)
                event_ctx["trapped_ray"] = ray
                event_ctx["trapped_m_type"] = m_type
                event_ctx["is_croc"] = False
                _maybe_flip_duel_on_parade_or_trap(state, ray, target_p)
                parried_strikes += 1
                if state.cfg.mode >= 3:
                    dispatch_hook(
                        state,
                        HOOK_5_APRES_PARADE_PIEGE,
                        {"ray": ray, "m_type": m_type, "target_p": target_p, "is_croc": False},
                    )
                continue

            # Maillon 3 : Parade classique (Défenseurs debout ou déjà couchés + Insectes >= Seuil, INV-09)
            local_defs = state.get_parcel_defenseurs(ray, target_p)
            local_ins = state.get_parcel_insectes(ray, target_p)
            def_ctx: dict[str, Any] = {
                "ray": ray,
                "m_type": m_type,
                "target_p": target_p,
                "cible_type": c_type,
                "def_points": local_defs,
                "ins_points": local_ins,
                "remote_support": 0,
            }
            dispatch_hook(state, HOOK_5_DEFENSE_PARCELLE, def_ctx)
            def_non_ins = int(def_ctx["def_points"]) + int(def_ctx["remote_support"])
            avail_ins = int(def_ctx["ins_points"])
            total_def = def_non_ins + avail_ins

            seuil = compute_parade_seuil(
                state,
                ray,
                m_type,
                target_p,
                tactique,
                cible_type=c_type,
                is_ratissage=effective_ratissage,
            )

            if total_def >= seuil:
                manque = max(0, seuil - def_non_ins)
                final_discard = 0
                if manque > 0:
                    ins_to_discard = min(avail_ins, manque)
                    pc_ctx: dict[str, Any] = {
                        "ray": ray,
                        "target_p": target_p,
                        "local_defs": local_defs,
                        "manque": manque,
                        "ins_to_discard": ins_to_discard,
                    }
                    dispatch_hook(state, HOOK_5_PARADE_CLASSIQUE, pc_ctx)
                    final_discard = max(0, min(local_ins, int(pc_ctx["ins_to_discard"])))
                    if final_discard > 0:
                        state.set_parcel_insectes(ray, target_p, local_ins - final_discard)
                        _record_phys_ops(state, final_discard)

                # INV-09 : Parade classique couche sur place tous les Défenseurs de la parcelle
                # (G1 Le Jaguar les redresse aussitôt sur TRIG_PARADE si 0 Insecte défaussé)
                laid = state.set_parcel_defenders_posture(ray, target_p, couche=True)
                if laid > 0:
                    _record_phys_ops(state, laid)

                _maybe_grant_systematic_charge_red()
                if final_discard >= 1:
                    state.light_trigger(TRIG_INSECTE)
                    if trk is not None:
                        trk.on_trigger_lit(TRIG_INSECTE)
                        trk.on_defense_parade_avec_insectes(1)
                else:
                    state.light_trigger(TRIG_PARADE)
                    event_ctx["parade_ray"] = ray
                    event_ctx["parade_p"] = target_p
                    if trk is not None:
                        trk.on_trigger_lit(TRIG_PARADE)
                        trk.on_defense_parade_classique(1)
                _maybe_flip_duel_on_parade_or_trap(state, ray, target_p)
                parried_strikes += 1
                continue

            # Frappe réelle ni parée ni piégée : renvoie le Duel en réserve, dégâts, Marqueur Tour 90° & Alerte
            duel_st, duel_r, duel_p = state.get_duel_state()
            if (
                duel_st != DUEL_NONE
                and duel_r == ray
                and duel_p == target_p
                and not state.is_route_forestiere(ray, target_p)
            ):
                state.clear_duel()
                _record_phys_ops(state, 1)

            arbres_before = state.get_parcel_arbres(ray, target_p)
            souches_before = state.get_parcel_souches(ray, target_p)
            arbres_after = arbres_before
            souches_after = souches_before
            dmg_ops = 0

            if m_type == MACHINE_ABATTEUSE:
                if arbres_before > 0:
                    cut = arbres_before
                    arbres_after = 0
                    souches_after += cut
                    dmg_ops += cut
                else:
                    if trk is not None:
                        trk.abatteuse_zero_tree_strikes += 1
                        if effective_ratissage and souches_before > 0:
                            trk.ok_abatteuse_ratissage_0_arbre += 1
            else:
                cut = min(1, arbres_before)
                arbres_after -= cut
                souches_after += cut
                dmg_ops += cut
                terr_ctx: dict[str, Any] = {
                    "ray": ray,
                    "target_p": target_p,
                    "souches_after_cut": souches_after,
                    "protected_souches": 0,
                }
                dispatch_hook(state, HOOK_5_TERRASSEMENT, terr_ctx)
                new_souches = min(souches_after, max(0, int(terr_ctx["protected_souches"])))
                dmg_ops += max(0, souches_after - new_souches)
                souches_after = new_souches

            state.set_parcel_arbres_souches(ray, target_p, arbres_after, souches_after)
            if arbres_after < arbres_before:
                trees_cut_on_ray = True
                if trk is not None:
                    trk.on_trees_cut(arbres_before - arbres_after, tour=state.tour)
            if dmg_ops > 0:
                _record_phys_ops(state, dmg_ops)
            if arbres_after < arbres_before or souches_after < souches_before:
                damaged_parcels += 1

            if arbres_after == 0 and souches_after == 0:
                _handle_route_creation(state, ray, target_p)

            # INV-11 : incliner le marqueur de Tour à 90° dès la 1re percée sur parcelle réelle du tour
            if not state.tour_marker_tilted:
                state.set_tour_marker_tilted(True)
                if state.cfg.early_end_min_tour() <= state.tour <= 7:
                    _record_phys_ops(state, 1)

            _maybe_grant_systematic_charge_red()
            # INV-10 : allumer Alerte (icône 6)
            state.light_trigger(TRIG_ALERTE)
            if trk is not None:
                trk.on_trigger_lit(TRIG_ALERTE)

    all_parried = executed_strikes > 0 and parried_strikes == executed_strikes
    unparried_real_strikes = max(0, executed_strikes - parried_strikes)
    if executed_strikes == 0 and not aborted_by_route_guard and trk is not None:
        trk.void_strikes += 1

    fin_ctx: dict[str, Any] = {
        "ray": ray,
        "m_type": m_type,
        "tactique": tactique.tile_id,
        "tactique_code": tactique.code,
        "is_ratissage": effective_ratissage,
        "is_charge": is_charge_atk,
        "all_parried": all_parried,
        "damaged_parcels": damaged_parcels,
        "allow_advance": not curupira_active,
        "allow_red_gain": True,
    }
    dispatch_hook(state, HOOK_5_FIN_ATTAQUE_MACHINE, fin_ctx)

    # 3. Avancée éventuelle (Devant + avancée), sauf frappe dans le vide, garde G7, R7, Duel Territoire tenu
    cur_pos, cur_st, _ = state.get_machine_pos_status(ray, m_type)
    void_blocks_adv = executed_strikes == 0
    if (
        not aborted_by_route_guard
        and not void_blocks_adv
        and bool(fin_ctx["allow_advance"])
        and cur_st == MACHINE_STATUS_NORMAL
        and cur_pos > 0
        and tactique.avancee > 0
    ):
        for _ in range(tactique.avancee):
            cur_pos, cur_st, _ = state.get_machine_pos_status(ray, m_type)
            if cur_st != MACHINE_STATUS_NORMAL or cur_pos == 0:
                break
            if state.is_duel_territoire_tenu_at(ray, cur_pos):
                if trk is not None:
                    trk.duel_blocks_leave += 1
                break
            p_next = state.next_non_razed_towards_heart(ray, cur_pos)
            if p_next is None:
                break
            if state.is_duel_territoire_tenu_at(ray, p_next):
                if trk is not None:
                    trk.duel_blocks_enter += 1
                break
            if _check_route_guard_block(state, ray, cur_pos, p_next):
                break
            if trk is not None and abs(p_next - cur_pos) > 1:
                trk.ok_pont_routier_jumps += 1
            prim_deplacement(
                state,
                "MACHINE",
                src_ray=ray,
                m_type=m_type,
                dst_ray=ray,
                dst_p=p_next,
            )

    # 4. Mode CHARGE (+1 Rouge : en CHARGE_V7_0 ssi frappe réelle non parée ni piégée ; en Charge systématique v7.2 posé pré-icône)
    cur_pos, cur_st, _ = state.get_machine_pos_status(ray, m_type)
    if systematic_charge:
        gained_red = gained_red_pre_trigger
    else:
        qualifies_charge_gain = executed_strikes >= 1 and unparried_real_strikes >= 1
        gained_red = False
        if (
            is_charge_atk
            and qualifies_charge_gain
            and bool(fin_ctx["allow_red_gain"])
            and cur_st != MACHINE_STATUS_RETIRED
            and cur_pos > 0
        ):
            r_tok, b_tok = state.get_machine_tokens(ray, m_type)
            if r_tok < 15:
                state.set_machine_tokens(ray, m_type, r_tok + 1, b_tok)
                _record_phys_ops(state, 1)
                gained_red = True
                if trk is not None:
                    trk.on_charge_gain(1, tour=state.tour)
    if is_charge_atk and trk is not None:
        trk.on_charge_activation_resolved(gained_red=gained_red, all_parried=all_parried)

    state.set_machine_turn_stats(ray, m_type, damaged_parcels, gained_red, True)
    if not effective_ratissage:
        _clear_mobile_die_after_attack(state, ray, m_type)

    # 5. Fin du bloc machine -> Piste des Gardiens (INV-10), puis démontage Patron (v7.3) si arbres coupés sous inspection
    dismantle_frame: tuple[Any, ...] | None = None
    if (
        state.cfg.patron_enabled
        and trees_cut_on_ray
        and state.is_ray_under_patron_inspection(ray)
    ):
        dismantle_frame = ("PATRON_DISMANTLE_RAY", ray)
        push_continuation_sequence(state, (dismantle_frame,))
    sweep_gardiens(state, event_ctx=event_ctx)
    if (
        dismantle_frame is not None
        and state._continuation
        and state._continuation[0] == dismantle_frame
    ):
        state._continuation.pop(0)
        _dismantle_patron_ray_tiles(state, ray)


def resolve_single_machine_attack(
    state: GameState,
    ray: int,
    m_type: int,
    tactique: TactiqueSpec,
    *,
    is_ratissage: bool = False,
    telemetry: Any | None = None,
) -> None:
    """Résout une machine d'un seul tenant : R7 pré-recul -> cible -> parade/dégâts -> avancée -> Charge -> Gardien."""
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        pos, st, _ = state.get_machine_pos_status(ray, m_type)
        if st == MACHINE_STATUS_RETIRED or pos == 0 or state.is_machine_etouffee_this_turn(ray, m_type):
            state.set_machine_turn_stats(ray, m_type, 0, False, True)
            if not is_ratissage:
                _clear_mobile_die_after_attack(state, ray, m_type)
            return

        effective_ratissage = is_ratissage or st == MACHINE_STATUS_RATISSAGE
        trk = _get_active_telemetry()
        if trk is not None:
            trk.total_machine_activations += 1
            if effective_ratissage:
                trk.ok_ratissage_activations += 1

        # R7 Le Curupira (Loi passive) : toute mobile attaquant depuis son rang Recule 1 AVANT sa frappe et 0 avancée
        curupira_active = (not effective_ratissage) and is_curupira_rank(state, tactique.code)
        if curupira_active:
            if trk is not None:
                trk.record_tile_activation("R7", 1)
            if verb_reculer(state, ray, m_type) and trk is not None:
                if tactique.code == 1:
                    trk.r7_rank1_reversals += 1
                else:
                    trk.r7_other_reversals += 1
            pos, st, _ = state.get_machine_pos_status(ray, m_type)

        # Cible réelle depuis la position courante (saut radial standard des Routes)
        targets: list[tuple[str, int]] = []
        for c_type in tactique.cibles:
            if c_type == "SUR_PLACE":
                if not state.is_route_forestiere(ray, pos):
                    targets.append((c_type, pos))
            elif c_type == "DEVANT":
                p_dev = state.next_non_razed_towards_heart(ray, pos)
                if p_dev is not None:
                    if trk is not None and p_dev > pos + 1:
                        trk.ok_pont_routier_jumps += 1
                    targets.append((c_type, p_dev))
            elif c_type == "DERRIERE":
                p_back = state.next_non_razed_towards_border(ray, pos)
                if p_back is not None:
                    if trk is not None and pos - p_back > 1:
                        trk.ok_pont_routier_jumps += 1
                    targets.append((c_type, p_back))
        if state.cfg.mode >= 3:
            cib_ctx: dict[str, Any] = {
                "ray": ray,
                "m_type": m_type,
                "pos": pos,
                "tactique": tactique.tile_id,
                "tactique_code": tactique.code,
                "raw_cibles": tactique.cibles,
                "is_ratissage": effective_ratissage,
                "targets": targets,
            }
            dispatch_hook(state, HOOK_5_CIBLAGE_MACHINE, cib_ctx)
            targets = list(cib_ctx["targets"])

        _resolve_machine_targets_from(
            state,
            ray,
            m_type,
            tactique,
            effective_ratissage,
            tuple(targets),
            0,
            0,
            0,
            0,
            curupira_active,
        )
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


# ---------------------------------------------------------------------------
# Étape 5.3 : Test de fin Acte 2, Repousse Finale visuelle (INV-12) & GameOver
# ---------------------------------------------------------------------------


def _regrow_souches_on_ray(state: GameState, ray: int, count: int) -> int:
    rem = count
    converted_total = 0
    for p in range(1, state.cfg.p_max + 1):
        if rem <= 0:
            break
        if state.is_route_forestiere(ray, p):
            continue
        souches = state.get_parcel_souches(ray, p)
        if souches <= 0:
            continue
        before_a = state.get_parcel_arbres(ray, p)
        prim_creation_entite(
            state, "ARBRE", ray=ray, p=p, count=min(rem, souches), light_trigger=False
        )
        gained = state.get_parcel_arbres(ray, p) - before_a
        converted_total += gained
        rem -= gained
    return converted_total


def apply_repousse_finale(state: GameState) -> GameOver:
    """Clôture la partie de manière idempotente, applique les versos Repousse ([1]/[2]/[1+1]) et calcule le score."""
    if state.tour >= 8:
        cause = CAUSE_TOUR_8
    elif state.cfg.mode >= 2 and state.is_sommeil_victory():
        cause = CAUSE_REVE_RANG_1
    elif state.is_eveil_gardiens_victory():
        cause = CAUSE_REVEIL_GARDIENS
    else:
        cause = CAUSE_TOUR_8

    if not state.repousse_finale_applied:
        trk = _get_active_telemetry()
        if (
            trk is not None
            and state.tour >= 8
            and state.cfg.mode >= 2
            and not state.post_early_victory
        ):
            if state.is_sommeil_pattern_met():
                trk.ok_tour8_blocked_sommeil += 1
            if state.is_eveil_gardiens_pattern_met():
                trk.ok_tour8_blocked_eveil += 1

        arbres_before_repousse = state.total_arbres_plateau()

        # Versos Repousse visuels sans texte (INV-12 : [1], [2], [1+1])
        for _slot_idx, _tid, motif, orig_p, vois_p in state.list_rooted_tiles():
            r_orig = state.cfg.seat_of_peuple(orig_p)
            r_vois = state.cfg.seat_of_peuple(vois_p)
            if motif == "[1]" and r_orig is not None:
                _regrow_souches_on_ray(state, r_orig, 1)
            elif motif == "[2]" and r_orig is not None:
                _regrow_souches_on_ray(state, r_orig, 2)
            elif motif == "[1+1]":
                if r_orig is not None:
                    _regrow_souches_on_ray(state, r_orig, 1)
                if r_vois is not None:
                    _regrow_souches_on_ray(state, r_vois, 1)

        state.repousse_finale_applied = True
        state._continuation.clear()
        _transition_step(state, STEP_GAME_OVER)
        score_now = state.total_arbres_plateau()
        arbres_regrown = max(0, score_now - arbres_before_repousse)
        init_now = state.cfg.n_players * sum(state.cfg.dotation_arbres)
        ratio_now = score_now / init_now if init_now > 0 else 0.0
        if trk is not None:
            trk.on_defense_repousse_finale(arbres_regrown)
            trk.on_game_over_ratio(state, cause=cause, ratio_arbres=ratio_now)
            trk.on_end_turn(state, game_over=True)

    score = state.total_arbres_plateau()
    init_total = state.cfg.n_players * sum(state.cfg.dotation_arbres)
    ratio = score / init_total if init_total > 0 else 0.0
    return GameOver(
        tour_fin=state.tour,
        cause_fin=cause,
        score_arbres=score,
        ratio_arbres=ratio,
    )


def get_edited_game_over(state: GameState, final_res: GameOver) -> GameOver:
    """Retourne le `GameOver` exact du jeu édité (arrêt anticipé virtuel si capturé, sinon `final_res`)."""
    snap = state.get_early_closure_snapshot()
    if snap is None:
        return final_res
    t_fin, c_code, ed_score, _ed_comm4, _ed_rep = snap
    cause = CAUSE_REVE_RANG_1 if c_code == EARLY_CLOSURE_SOMMEIL else CAUSE_REVEIL_GARDIENS
    init_tot = state.cfg.n_players * sum(state.cfg.dotation_arbres)
    ratio = ed_score / init_tot if init_tot > 0 else 0.0
    return GameOver(
        tour_fin=t_fin,
        cause_fin=cause,
        score_arbres=ed_score,
        ratio_arbres=ratio,
    )


def _check_end_of_game_condition(state: GameState) -> bool:
    """Fins anticipées (`5..7` en v7.0, `1..7` en v7.3) ; fin obligatoire au Tour 8."""
    if state.tour >= 8:
        return True
    min_t = state.cfg.early_end_min_tour()
    if min_t <= state.tour <= 7 and state.cfg.mode >= 2 and not state.post_early_victory:
        if state.is_sommeil_victory():
            return True
        if state.is_eveil_gardiens_victory():
            return True
    return False


def _resolve_step_5_3_end_or_continue(
    state: GameState, *, return_gameover_now: bool
) -> GameOver | None:
    """Gère la fin de partie en 5.3 ou la photographie + poursuite sans biais jusqu'au Tour 8."""
    trk = _get_active_telemetry()
    if state.post_early_victory and trk is not None and hasattr(trk, "on_post_exploit_turn_end"):
        trk.on_post_exploit_turn_end(
            state,
            tour=state.tour,
            som_met=state.is_sommeil_pattern_met(),
            ev_met=state.is_eveil_gardiens_pattern_met(),
        )

    if state.tour >= 8:
        _transition_step(state, STEP_GAME_OVER)
        return apply_repousse_finale(state) if return_gameover_now else None

    min_t = state.cfg.early_end_min_tour()
    if min_t <= state.tour <= 7 and state.cfg.mode >= 2 and not state.post_early_victory:
        is_som = state.is_sommeil_victory()
        is_ev = (not is_som) and state.is_eveil_gardiens_victory()
        if is_som or is_ev:
            if not state.cfg.continue_after_early_victory:
                _transition_step(state, STEP_GAME_OVER)
                return apply_repousse_finale(state) if return_gameover_now else None

            early_cause = CAUSE_REVE_RANG_1 if is_som else CAUSE_REVEIL_GARDIENS
            early_code = EARLY_CLOSURE_SOMMEIL if is_som else EARLY_CLOSURE_EVEIL
            snap_st = state.clone()
            arbres_before_rep = snap_st.total_arbres_plateau()
            prev_trk = _set_active_telemetry(None)
            try:
                for _slot_idx, _tid, motif, orig_p, vois_p in snap_st.list_rooted_tiles():
                    r_orig = snap_st.cfg.seat_of_peuple(orig_p)
                    r_vois = snap_st.cfg.seat_of_peuple(vois_p)
                    if motif == "[1]" and r_orig is not None:
                        _regrow_souches_on_ray(snap_st, r_orig, 1)
                    elif motif == "[2]" and r_orig is not None:
                        _regrow_souches_on_ray(snap_st, r_orig, 2)
                    elif motif == "[1+1]":
                        if r_orig is not None:
                            _regrow_souches_on_ray(snap_st, r_orig, 1)
                        if r_vois is not None:
                            _regrow_souches_on_ray(snap_st, r_vois, 1)
            finally:
                _set_active_telemetry(prev_trk)

            ed_score = snap_st.total_arbres_plateau()
            ed_comm4 = snap_st.total_arbres_communs_plateau()
            ed_regrown = max(0, ed_score - arbres_before_rep)
            init_tot = state.cfg.n_players * sum(state.cfg.dotation_arbres)
            ed_ratio = ed_score / init_tot if init_tot > 0 else 0.0

            state.record_early_closure_snapshot(
                tour_fin=state.tour,
                cause_code=early_code,
                score_arbres=ed_score,
                arbres_communs=ed_comm4,
                arbres_repousse=ed_regrown,
            )
            if trk is not None and hasattr(trk, "on_early_victory_continuation_snapshot"):
                trk.on_early_victory_continuation_snapshot(
                    state,
                    snap_state=snap_st,
                    cause=early_cause,
                    score_arbres=ed_score,
                    ratio_arbres=ed_ratio,
                    arbres_communs=ed_comm4,
                    arbres_repousse=ed_regrown,
                )
            state.post_early_victory = True
            _transition_step(state, STEP_6_2_EVOLUTION)
            return None

    _transition_step(state, STEP_6_2_EVOLUTION)
    return None


# ---------------------------------------------------------------------------
# Helpers Ratissage 6.3, Déploiement Nid 4.2, Files 5.1 / 5.2
# ---------------------------------------------------------------------------


def _transition_eligible_machines_to_ratissage(state: GameState) -> None:
    """Fait basculer en Ratissage au ménage toute machine mobile sur la dernière parcelle survivante (INV-08)."""
    ops = 0
    entries = 0
    for r in range(state.cfg.n_players):
        last_p = state.last_non_razed_parcel(r)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st != MACHINE_STATUS_NORMAL or pos == 0:
                continue
            if last_p is not None and pos == last_p:
                state.set_machine_pos_status(r, mt, pos, MACHINE_STATUS_RATISSAGE, False)
                r_tok, b_tok = state.get_machine_tokens(r, mt)
                if r_tok < 15:
                    state.set_machine_tokens(r, mt, r_tok + 1, b_tok)
                    ops += 1
                if state.has_machine_alteration(r, mt):
                    state.set_machine_alteration(r, mt, False)
                    ops += 1
                ops += 1
                entries += 1
    if ops > 0:
        _record_phys_ops(state, ops)
    if entries > 0:
        trk = _get_active_telemetry()
        if trk is not None:
            trk.ok_ratissage_entries_6_3 += entries
            if trk.first_ratissage_tour == 0:
                trk.first_ratissage_tour = state.tour


def _list_nid_deploy_options(
    state: GameState, ray: int, p: int, *, allow_any_rank: bool = False
) -> tuple[tuple[Any, ...], ...]:
    """Options de Déploiement direct en 4.2 (forêt + rangs 1–6 si dernière parcelle ou M5 ; 0 Colonie, INV-17)."""
    if not state.cfg.has_insectes_peuple or state.is_route_forestiere(ray, p):
        return ()
    opts: list[tuple[Any, ...]] = [("FORET", ray, p)]
    p_fwd = state.next_non_razed_towards_heart(ray, p)
    if p_fwd is not None:
        opts.append(("FORET", ray, p_fwd))
    p_back = state.next_non_razed_towards_border(ray, p)
    if p_back is not None:
        opts.append(("FORET", ray, p_back))
    if state.cfg.mode >= 2 and (allow_any_rank or p == state.last_non_razed_parcel(ray)):
        for c in range(1, TRACK_LEN + 1):
            opts.append(("BUG", c))
    return tuple(opts)


def _is_ray_bulldozer_first(state: GameState, ray: int) -> bool:
    if state.cfg.mode < 3:
        return False
    ord_ctx: dict[str, Any] = {"ray": ray, "bulldozer_first": False}
    dispatch_hook(state, HOOK_5_ORDRE_RAYON, ord_ctx)
    return bool(ord_ctx.get("bulldozer_first"))


def _resolve_tactique_5_1_machine(state: GameState, rm: int, mt: int, rank_t_code: int) -> None:
    _, st, _ = state.get_machine_pos_status(rm, mt)
    if st == MACHINE_STATUS_RATISSAGE:
        resolve_single_machine_attack(state, rm, mt, RATISSAGE_TACTIQUE_SPEC, is_ratissage=True)
        return
    eff_code = rank_t_code
    t_card = machine_card_code(rm, mt)
    for s in state.iter_hand_seats():
        card, _, _, _, bound_t = state.get_player_hand(s)
        if card == t_card and is_tactique_code(bound_t):
            eff_code = bound_t
            break
    resolve_single_machine_attack(state, rm, mt, state.cfg.tactique_spec(eff_code))


def _eligible_tactique_machines_at_rank(state: GameState, t_code: int) -> list[tuple[int, int]]:
    pending_by_ray: dict[int, list[int]] = {}
    for s in state.iter_hand_seats():
        card, _, _, _, bound_t = state.get_player_hand(s)
        if bound_t == t_code and 1 <= card <= 12:
            r, mt = (card - 1) // 2, (card - 1) % 2
            if state.is_machine_etouffee_this_turn(r, mt):
                continue
            pos, st, _ = state.get_machine_pos_status(r, mt)
            _, _, attacked = state.get_machine_turn_stats(r, mt)
            if st == MACHINE_STATUS_NORMAL and pos > 0 and not attacked:
                pending_by_ray.setdefault(r, []).append(mt)

    eligible: list[tuple[int, int]] = []
    for r in _seats_in_peuple_order(state):
        mts = pending_by_ray.get(r)
        if not mts:
            continue
        if _is_ray_bulldozer_first(state, r) and MACHINE_BULLDOZER in mts:
            eligible.append((r, MACHINE_BULLDOZER))
        elif MACHINE_ABATTEUSE in mts:
            eligible.append((r, MACHINE_ABATTEUSE))
        else:
            eligible.append((r, MACHINE_BULLDOZER))
    return eligible


def _eligible_ratissage_machines(state: GameState) -> list[tuple[int, int]]:
    eligible: list[tuple[int, int]] = []
    for r in _seats_in_peuple_order(state):
        ab_pos, ab_st, _ = state.get_machine_pos_status(r, MACHINE_ABATTEUSE)
        _, _, ab_att = state.get_machine_turn_stats(r, MACHINE_ABATTEUSE)
        bu_pos, bu_st, _ = state.get_machine_pos_status(r, MACHINE_BULLDOZER)
        _, _, bu_att = state.get_machine_turn_stats(r, MACHINE_BULLDOZER)

        ab_ok = (
            ab_st == MACHINE_STATUS_RATISSAGE
            and ab_pos > 0
            and not ab_att
            and not state.is_machine_etouffee_this_turn(r, MACHINE_ABATTEUSE)
        )
        bu_ok = (
            bu_st == MACHINE_STATUS_RATISSAGE
            and bu_pos > 0
            and not bu_att
            and not state.is_machine_etouffee_this_turn(r, MACHINE_BULLDOZER)
        )
        if _is_ray_bulldozer_first(state, r) and bu_ok:
            eligible.append((r, MACHINE_BULLDOZER))
        elif ab_ok:
            eligible.append((r, MACHINE_ABATTEUSE))
        elif bu_ok:
            eligible.append((r, MACHINE_BULLDOZER))
    return eligible


# ---------------------------------------------------------------------------
# Étape 3.2 : Fil d'ouverture imprimé 1 -> 4 (INV-13)
# ---------------------------------------------------------------------------


def _eligible_sabotage_targets_3_2(state: GameState, seat: int) -> tuple[tuple[int, int], ...]:
    n = state.cfg.n_players
    rays = sorted({seat, (seat - 1) % n, (seat + 1) % n})
    out: list[tuple[int, int]] = []
    for r in rays:
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st == MACHINE_STATUS_RETIRED or pos == 0:
                continue
            rouges, _ = state.get_machine_tokens(r, mt)
            if rouges >= 1 or (
                st == MACHINE_STATUS_NORMAL
                and state.next_non_razed_towards_border(r, pos) is not None
            ):
                out.append((r, mt))
    return tuple(out)


def _apply_sabotage_target_3_2(state: GameState, ray: int, m_type: int) -> None:
    rouges, _ = state.get_machine_tokens(ray, m_type)
    if rouges >= 1:
        verb_refroidir(state, ray, m_type, 1)
    else:
        verb_reculer(state, ray, m_type)


def _list_all_non_route_parcels(state: GameState) -> tuple[tuple[int, int], ...]:
    out: list[tuple[int, int]] = []
    for r in range(state.cfg.n_players):
        for p in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(r, p):
                out.append((r, p))
    return tuple(out)


def _resolve_patron_and_opening_draw_3_2(state: GameState) -> None:
    """Séquence stricte v7.3 à la levée des paravents (avant Altérations, Insectes, Rêves et Vigie) :
    1) Cas A (Visite ciblée sous le paravent de `seat_p`) : extrait du sac AVANT la pioche d'ouverture
       les engins de `seat_p` encore présents dans le sac (`2` -> Abatteuse=max, Bulldozer=min, 0 dé écarté ;
       `1` -> max, min écarté visible ; `0` -> min écarté visible) et inspecte uniquement le rayon `seat_p`.
    2) Pioche supplémentaire d'ouverture uniforme dans le sac restant :
       - si `CARD_PATRON` sort -> Cas B (Inspection générale surprise de tous les rayons `0..N-1`, 0 dé lancé) ;
       - sinon -> placée en `BONUS_SEAT` (Machine résolue normalement, sans effet si Sabotage/Écaille).
    """
    if not state.cfg.patron_enabled:
        return

    trk = _get_active_telemetry()
    n = state.cfg.n_players
    state.set_player_hand(PATRON_EXTRA_SEAT, CARD_NONE, 0, 0, 0, 0)

    # 1. Recherche d'un joueur ayant révélé Le Patron sous son paravent (Cas A)
    for seat_p in range(n):
        card_p, d1_p, d2_p, _, _ = state.get_player_hand(seat_p)
        if card_p != CARD_PATRON:
            continue
        d_max = max(d1_p, d2_p)
        d_min = min(d1_p, d2_p)
        c_ab = machine_card_code(seat_p, MACHINE_ABATTEUSE)
        c_bu = machine_card_code(seat_p, MACHINE_BULLDOZER)
        ab_ext = state.remove_machine_card_from_deck_if_present(c_ab)
        bu_ext = state.remove_machine_card_from_deck_if_present(c_bu)
        if ab_ext and bu_ext:
            state.set_player_hand(seat_p, c_ab, d_max, 0, d_max, 0)
            state.set_player_hand(PATRON_EXTRA_SEAT, c_bu, d_min, 0, d_min, 0)
            state.set_patron_targeted_visit(
                seat_p, extracted_count=2, has_min_discarded_die=False
            )
            _record_phys_ops(state, 2)
            ext_cnt = 2
        elif ab_ext or bu_ext:
            c_only = c_ab if ab_ext else c_bu
            state.set_player_hand(seat_p, c_only, d1_p, d2_p, d_max, 0)
            state.set_patron_targeted_visit(
                seat_p, extracted_count=1, has_min_discarded_die=True
            )
            _record_phys_ops(state, 1)
            ext_cnt = 1
        else:
            state.set_patron_targeted_visit(
                seat_p, extracted_count=0, has_min_discarded_die=True
            )
            ext_cnt = 0
        if trk is not None and hasattr(trk, "on_patron_revealed_case_a"):
            trk.on_patron_revealed_case_a(seat_p, extracted_count=ext_cnt, tour=state.tour)
        break

    # 2. Pioche supplémentaire d'ouverture dans le sac restant (uniforme sur les jetons restants)
    if state.cfg.bonus_draw_mode != BONUS_DRAW_NONE:
        b_card = state.draw_random_remaining_card(
            tour=state.tour, entity_id=BONUS_DICE_ENTITY_ID, salt=99
        )
        state.set_player_hand(BONUS_SEAT, b_card, 0, 0, 0, 0)
        if b_card != CARD_NONE:
            _record_phys_ops(state, 2)  # Pioche + révélation publique du jeton d'ouverture
            if b_card == CARD_PATRON:
                state.set_patron_general_inspection()
                if trk is not None and hasattr(trk, "on_patron_revealed_case_b"):
                    trk.on_patron_revealed_case_b(tour=state.tour)


def _resolve_alterations_3_2(state: GameState) -> None:
    """Temps 1 du fil d'ouverture : retire l'Altération, Recule d'1 parcelle et Étouffe."""
    seats_seq = _seats_in_peuple_order_with_extras(state)
    for s in seats_seq:
        card, _, _, _, _ = state.get_player_hand(s)
        if not (1 <= card <= 12):
            continue
        r, mt = (card - 1) // 2, (card - 1) % 2
        if not state.has_machine_alteration(r, mt):
            continue
        state.set_machine_alteration(r, mt, False)
        state.mark_seat_altered_this_turn(s)
        verb_reculer(state, r, mt)
        verb_etouffer(state, r, mt, seat=s)
        _record_phys_ops(state, 1)
        if state.cfg.mode >= 3:
            dispatch_hook(
                state,
                HOOK_3_2_REVELATION,
                {"phase": "ALTERATION_LOST", "seat": s, "ray": r, "m_type": mt},
            )


def _roll_bonus_mobile_dice_3_2(state: GameState) -> None:
    """Attribue son dé sur la Réglette à une machine mobile bonus non altérée (1d6 ou max(2d6))."""
    b_mode = state.cfg.bonus_draw_mode
    if b_mode == BONUS_DRAW_NONE or state.was_seat_altered_this_turn(BONUS_SEAT):
        return
    card, d1_cur, _, _, _ = state.get_player_hand(BONUS_SEAT)
    if not (1 <= card <= 12) or d1_cur != 0:
        return
    r, mt = (card - 1) // 2, (card - 1) % 2
    if state.is_machine_etouffee_this_turn(r, mt):
        return
    d1 = roll_d6(
        state.cfg.exp_seed, state.cfg.rep_id, SRC_DICE, state.tour, BONUS_DICE_ENTITY_ID, 0
    )
    if b_mode == BONUS_DRAW_1D6:
        state.set_player_hand(BONUS_SEAT, card, d1, 0, d1, 0)
        _record_phys_ops(state, 1)
    else:
        d2 = roll_d6(
            state.cfg.exp_seed, state.cfg.rep_id, SRC_DICE, state.tour, BONUS_DICE_ENTITY_ID, 1
        )
        lec_m = max(d1, d2)
        state.set_player_hand(BONUS_SEAT, card, d1, d2, lec_m, 0)
        _record_phys_ops(state, 2)


def _bind_remaining_active_mobiles_3_2(state: GameState) -> None:
    """Pose les dés de toutes les mobiles actives sur leur rang 1..6."""
    for s in state.iter_hand_seats():
        if (
            state.was_seat_altered_this_turn(s)
            or state.was_seat_cancelled_by_reve_this_turn(s)
        ):
            continue
        card, d1, d2, lec_m, bound_t = state.get_player_hand(s)
        if 1 <= card <= 12 and 1 <= lec_m <= TRACK_LEN:
            r, mt = (card - 1) // 2, (card - 1) % 2
            if state.is_machine_etouffee_this_turn(r, mt):
                continue
            if bound_t == 0:
                state.set_player_hand(s, card, d1, d2, lec_m, lec_m)


def _resolve_defended_reve_3_2(
    state: GameState,
    r_idx: int,
    r_num: int,
    entries: tuple[tuple[int, int, int, int, int], ...],
    cancelled_seats: tuple[int, ...],
    extra_entries: tuple[tuple[int, int, int, int, int], ...] = (),
) -> None:
    """Résout un Rêve défendu en 3.2 (INV-03 / INV-10 / INV-13) :
    1) Étouffe les machines choisies (0..k : jeton 90°, dé retiré).
    2) Exécute intégralement le pouvoir propre du Rêve (Défenseurs encore DEBOUT pour R1/R3).
    3) Post-OPEN : si le Chant défendait ce Rêve et 0 mobile active ne reste sur son rang (même à 0 étouffée),
       Glisser d'1 rang libre à gauche ; coucher les Défenseurs restants ; allumer TOUJOURS TRIG_REVE + sweep !
    """
    case_1_6 = r_idx + 1
    had_chant = state.is_chant_on_reve_case(case_1_6, standing_only=True)
    cancelled_set = set(cancelled_seats)

    for s, card, d1, d2, lec_m in entries:
        r_m, mt_m = (card - 1) // 2, (card - 1) % 2
        if s in cancelled_set:
            verb_etouffer(state, r_m, mt_m, seat=s)
            state.mark_seat_cancelled_by_reve_this_turn(s)
        else:
            state.set_player_hand(s, card, d1, d2, lec_m, case_1_6)
    for s, card, d1, d2, lec_m in extra_entries:
        if s in cancelled_set:
            r_m, mt_m = (card - 1) // 2, (card - 1) % 2
            verb_etouffer(state, r_m, mt_m, seat=s)
            state.mark_seat_cancelled_by_reve_this_turn(s)

    n_cancel = len(cancelled_set)
    n_bypass_own = sum(1 for e in entries if e[0] not in cancelled_set)
    state.mark_reve_opened_this_turn(r_num)

    trk = _get_active_telemetry()
    if trk is not None:
        trk.record_tile_activation(f"R{r_num}", 1)
        trk.on_reve_activated(1)
        if n_cancel > 0:
            trk.on_machines_cancelled_by_reve(n_cancel)
        if n_bypass_own > 0:
            trk.on_machines_bypassed_inactive_reve(n_bypass_own)

    # Clôture post-pouvoir (glissement Chant si rang vide, couchage Défenseurs, TRIG_REVE + sweep)
    push_continuation_sequence(
        state,
        (("STEP_3_2_POST_REVE_FINISH", r_num, 1 if had_chant else 0),),
    )

    if state.cfg.mode >= 3:
        dispatch_hook(
            state,
            HOOK_3_2_OUVERTURE_REVE,
            {
                "phase": "OPEN",
                "slot_id": f"R{r_num}",
                "r_num": r_num,
                "case": case_1_6,
                "cancelled_seats": tuple(cancelled_seats),
                "n_cancel": n_cancel,
            },
        )


def _run_step_3_2(state: GameState) -> None:
    """Fil d'ouverture imprimé v7.0..v7.3 (INV-13) :
    (0) Paravents ouverts -> [v7.3 : Le Patron Cas A + pioche d'ouverture / Cas B] -> Altérations -> pose des dés sur 1..6 ;
    (2) Sabotages ordinaires & Écailles (Croc sur toute parcelle) un par un (+ TRIG_SABOTAGE + sweep) ;
    (3) Déviations d'Insectes ±1 une par une (+ TRIG_INSECTE + sweep) ;
    (4) Rêves défendus (toujours le plus à gauche avec >= 1 Défenseur debout) -> TRIG_REVE + sweep ;
    (5) Post-révélation Mode 3/4 -> transition directe vers Étape 4.2 Production des Nids.
    """
    prim_partage_info_etat_gardien(state, "OPEN_PARAVENTS")
    _resolve_patron_and_opening_draw_3_2(state)
    _resolve_alterations_3_2(state)
    _roll_bonus_mobile_dice_3_2(state)
    _bind_remaining_active_mobiles_3_2(state)

    sab_seats = [
        s
        for s in _seats_in_peuple_order(state)
        if state.get_player_hand(s)[0] in (CARD_SABOTAGE, CARD_ECAILLE)
    ]

    frames: list[tuple[Any, ...]] = []
    if sab_seats:
        frames.append(("STEP_3_2_SABOTAGE_QUEUE", tuple(sab_seats), 0))
    if state.cfg.mode >= 2 and (state.cfg.has_insectes_peuple or state.cfg.mode >= 3):
        frames.append(("STEP_3_2_BUG_DEVIATIONS",))
    frames.append(("STEP_3_2_REVES_SCAN", 1, 0))
    if state.cfg.mode >= 3:
        frames.append(("STEP_3_2_POST",))
    frames.append(("STEP_3_2_END",))
    push_continuation_sequence(state, frames)


# ---------------------------------------------------------------------------
# Étape 6 : Ménage & Repousse volontaire en frontière (INV-12)
# ---------------------------------------------------------------------------


def _eligible_rooting_options_for_seat(state: GameState, seat: int) -> tuple[Any, ...]:
    """Options de Repousse volontaire en frontière : ('PASSER', slot_idx, ...) (max 1/joueur, INV-12)."""
    p_code = state.cfg.peuples[seat]
    eligible_slots: list[int] = []
    for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
        if state.is_slot_rooted(slot_idx):
            continue
        fam, orig, num = SYNERGY_META[tid]
        if orig != p_code:
            continue
        on_board = False
        if fam == FAMILLE_GARDIEN:
            for c in range(1, TRACK_LEN + 1):
                if state.get_gardien_at_case(c)[0] == num:
                    on_board = True
                    break
        elif fam == FAMILLE_REVE:
            on_board = state.find_tactique_rank(TILE_R_BASE + num) is not None
        elif fam == FAMILLE_CROISSANCE:
            on_board = state.get_nid_position(num) is not None
        if on_board:
            eligible_slots.append(slot_idx)

    if not eligible_slots:
        return ()
    return ("PASSER", *eligible_slots)


def _apply_voluntary_rooting_6_1(state: GameState, seat: int, slot_idx: int) -> None:
    """Retourne irréversiblement une tuile construite du Peuple de `seat` sur sa frontière face Repousse (INV-12)."""
    tid = state.cfg.lisiere_slots[slot_idx]
    fam, orig, num = SYNERGY_META[tid]
    assert orig == state.cfg.peuples[seat], "Repousse réservée aux tuiles gouvernées par ce Peuple"
    if fam == FAMILLE_GARDIEN:
        for c in range(1, TRACK_LEN + 1):
            if state.get_gardien_at_case(c)[0] == num:
                state.set_gardien_at_case(c, 0, False)
                break
    elif fam == FAMILLE_REVE:
        rank_r = state.find_tactique_rank(TILE_R_BASE + num)
        assert rank_r is not None
        state.set_tactique_at_rank(rank_r, rank_r + 1)  # Laisse PISTE_BUGS intact
    elif fam == FAMILLE_CROISSANCE:
        assert state.get_nid_position(num) is not None
        state.clear_nid(num)  # Laisse FORET_INSECTES intact

    state.root_tile_on_frontier(slot_idx)
    _record_phys_ops(state, 1)
    if state.cfg.mode >= 3:
        dispatch_hook(
            state,
            HOOK_ENRACINEMENT,
            {"slot_id": tid, "slot_idx": slot_idx, "ray": seat},
        )


def _run_step_6_2(state: GameState) -> GameOver | None:
    """Ménage de fin de tour 6.2 : retour Défenseurs, redressement Gardiens & Ratissages, RAZ transitoires."""
    trk = _get_active_telemetry()
    if trk is not None:
        cleanup_ops = 0
        for s in range(state.cfg.n_players):
            for d in (0, 1):
                raw = state.get_player_def_loc_raw(s, d)
                if raw not in (0, 255):
                    cleanup_ops += 1
            if state.get_player_hand(s)[0] != CARD_NONE:
                cleanup_ops += 1
        if (
            state.cfg.bonus_draw_mode != BONUS_DRAW_NONE
            and state.get_player_hand(BONUS_SEAT)[0] != CARD_NONE
        ):
            cleanup_ops += 1
        if state.cfg.patron_enabled:
            if state.get_player_hand(PATRON_EXTRA_SEAT)[0] != CARD_NONE:
                cleanup_ops += 1
            if state.patron_extracted_count >= 1:
                cleanup_ops += 1  # Remise au sac du jeton Le Patron révélé devant le joueur
        for c in range(1, TRACK_LEN + 1):
            if state.is_gardien_tilted(c):
                cleanup_ops += 1
        _record_phys_ops(state, cleanup_ops)

    state.cleanup_end_of_turn_6_2()
    if state.cfg.enracinement_enabled and state.cfg.repousse_mode == REPOUSSE_MODE_FREE_6_1:
        _transition_step(state, STEP_6_1_ENRACINEMENT)
    else:
        _transition_step(state, STEP_6_3_END_TURN)
    return None


# ---------------------------------------------------------------------------
# Boucle principale suspendable : step_until_decision & apply_choice
# ---------------------------------------------------------------------------


def _advance_continuation(state: GameState) -> DecisionRequest | None:
    n = state.cfg.n_players
    top: tuple[Any, ...] = state._continuation[0]
    tag = str(top[0])

    if tag == "WAIT_DECISION":
        req_wait = top[1]
        assert isinstance(req_wait, DecisionRequest)
        return req_wait

    if tag == "PATRON_DISMANTLE_RAY":
        _, ray_d = state._continuation.pop(0)
        _dismantle_patron_ray_tiles(state, int(ray_d))
        return None

    if tag == "LIGHT_TRIGGER_SYNC":
        _, case_num = state._continuation.pop(0)
        state.light_trigger(int(case_num))
        trk = _get_active_telemetry()
        if trk is not None:
            trk.on_trigger_lit(int(case_num))
        return None

    if tag == "DEFERRED_EFFECT_CALLBACK":
        _, slot_id, profile, resume_tag, payload = state._continuation.pop(0)
        reg = get_tile_registration(str(slot_id), str(profile))
        if reg is not None:
            reg.handler(
                state,
                HOOK_EFFECT_RESUME,
                {
                    "slot_id": str(slot_id),
                    "profile": str(profile),
                    "resume_tag": str(resume_tag),
                    "payload": payload,
                    "choice": None,
                },
            )
        return None

    if tag == "RESUME_HOOK_QUEUE":
        _, hook_name, rem_slots, frozen_ctx = state._continuation.pop(0)
        for idx, slot_id in enumerate(rem_slots):
            rest = rem_slots[idx + 1 :]
            r_frame: tuple[Any, ...] | None = None
            if rest:
                r_frame = ("RESUME_HOOK_QUEUE", hook_name, rest, frozen_ctx)
                push_continuation_sequence(state, (r_frame,))
            payload = dict(frozen_ctx)
            payload["slot_id"] = slot_id
            dispatch_hook(state, str(hook_name), payload)
            if r_frame is not None:
                if state._continuation and state._continuation[0] == r_frame:
                    state._continuation.pop(0)
                else:
                    return None
            elif has_pending_decision(state):
                return None
        return None

    if tag == "RESUME_SWEEP_GARDIENS":
        _, next_case, in_combat_i, opened_tot, frozen_ev = state._continuation.pop(0)
        _sweep_gardiens_from(
            state, int(next_case), bool(in_combat_i), int(opened_tot), tuple(frozen_ev)
        )
        return None

    if tag == "SWEEP_GARDIENS_NOW":
        state._continuation.pop(0)
        sweep_gardiens(state)
        return None

    if tag == "STEP_1_3_FINISH":
        state._continuation.pop(0)
        if state.cfg.mode >= 3:
            push_continuation_sequence(state, (("STEP_1_3_HOOK_QUEUE", 0),))
        else:
            _transition_step(state, STEP_2_1_DEF1)
        return None

    if tag == "STEP_1_3_HOOK_QUEUE":
        _, start_seat = state._continuation.pop(0)
        s_idx = int(start_seat)
        while s_idx < n:
            card, _, _, _, _ = state.get_player_hand(s_idx)
            if 1 <= card <= 12:
                next_f = ("STEP_1_3_HOOK_QUEUE", s_idx + 1)
                push_continuation_sequence(state, (next_f,))
                dispatch_hook(state, HOOK_1_3_LECTURE_DE, {"seat": s_idx})
                if state._continuation and state._continuation[0] == next_f:
                    state._continuation.pop(0)
                    s_idx += 1
                else:
                    return None
            else:
                s_idx += 1
        _transition_step(state, STEP_2_1_DEF1)
        dispatch_hook(state, HOOK_2_1_DEBUT, {})
        return None

    if tag == "STEP_3_1_DEPOT_CHECK":
        state._continuation.pop(0)
        req_dep = _resolve_depot_3_1(state)
        if req_dep is not None:
            return req_dep
        _transition_step(state, STEP_3_2_REVEAL)
        return None

    if tag == "STEP_3_2_SABOTAGE_QUEUE":
        _, sab_seats, cur_idx = state._continuation.pop(0)
        if cur_idx < len(sab_seats):
            s = int(sab_seats[cur_idx])
            card = state.get_player_hand(s)[0]
            if cur_idx + 1 < len(sab_seats):
                push_continuation_sequence(
                    state, (("STEP_3_2_SABOTAGE_QUEUE", sab_seats, cur_idx + 1),)
                )
            trk = _get_active_telemetry()
            if trk is not None:
                trk.on_defense_sabotage_revele(1)
            if card == CARD_SABOTAGE:
                targets_sab = _eligible_sabotage_targets_3_2(state, s)
                if len(targets_sab) == 1:
                    _apply_sabotage_target_3_2(state, targets_sab[0][0], targets_sab[0][1])
                    state.light_trigger(TRIG_SABOTAGE)
                    if trk is not None:
                        trk.on_trigger_lit(TRIG_SABOTAGE)
                    sweep_gardiens(state)
                    return None
                if len(targets_sab) > 1:
                    req_s = DecisionRequest(
                        decideur=s,
                        decision_type=DEC_SABOTAGE_CIBLE_3_2,
                        options=targets_sab,
                        context={"tour": state.tour, "seat_sabotage": s},
                    )
                    push_continuation_sequence(
                        state,
                        (
                            ("WAIT_DECISION", req_s),
                            ("APPLY_SABOTAGE_CIBLE_3_2",),
                            ("LIGHT_TRIGGER_SYNC", TRIG_SABOTAGE),
                            ("SWEEP_GARDIENS_NOW",),
                        ),
                    )
                    return req_s
                state.light_trigger(TRIG_SABOTAGE)
                if trk is not None:
                    trk.on_trigger_lit(TRIG_SABOTAGE)
                sweep_gardiens(state)
                return None

            if card == CARD_ECAILLE:
                # Écaille : R pose/déplace le Croc sur TOUTE parcelle non-Route du plateau, puis TRIG_SABOTAGE
                post_ec: list[tuple[Any, ...]] = []
                if state.cfg.mode >= 3:
                    post_ec.append(("STEP_3_2_POST_ECAILLE_HOOK", s))
                post_ec.append(("LIGHT_TRIGGER_SYNC", TRIG_SABOTAGE))
                post_ec.append(("SWEEP_GARDIENS_NOW",))
                if state.cfg.accessories_enabled:
                    all_parcels = _list_all_non_route_parcels(state)
                    if len(all_parcels) == 1:
                        prim_creation_entite(
                            state, "CROC", ray=all_parcels[0][0], p=all_parcels[0][1]
                        )
                        push_continuation_sequence(state, post_ec)
                        return None
                    if len(all_parcels) > 1:
                        gov_r = _governor_for_peuple(state, "R")
                        req_c = DecisionRequest(
                            decideur=gov_r,
                            decision_type=DEC_REPTILE_POSE_CROC_3_2,
                            options=all_parcels,
                            context={"tour": state.tour, "seat_ecaille": s},
                        )
                        push_continuation_sequence(
                            state,
                            (
                                ("WAIT_DECISION", req_c),
                                ("APPLY_REPTILE_CROC_3_2",),
                                *post_ec,
                            ),
                        )
                        return req_c
                push_continuation_sequence(state, post_ec)
                return None

            state.light_trigger(TRIG_SABOTAGE)
            if trk is not None:
                trk.on_trigger_lit(TRIG_SABOTAGE)
            sweep_gardiens(state)
        return None

    if tag == "STEP_3_2_POST_ECAILLE_HOOK":
        _, s_ec = state._continuation.pop(0)
        dispatch_hook(state, HOOK_3_2_ECAILLE_REVELEE, {"seat": int(s_ec)})
        return None

    if tag == "STEP_3_2_BUG_DEVIATIONS":
        state._continuation.pop(0)
        dispatch_hook(state, HOOK_3_2_REVELATION, {"phase": "BUG_DEVIATIONS"})
        return None

    if tag == "BUG_B_CONTINUE_3_2":
        _, next_seat = state._continuation.pop(0)
        _bug_b_step_queue(state, int(next_seat))
        return None

    if tag == "STEP_3_2_REVES_SCAN":
        rev_frame = state._continuation.pop(0)
        first_entry_i = int(rev_frame[1])
        resolutions_done = int(rev_frame[2]) if len(rev_frame) > 2 else 0
        if first_entry_i:
            _bind_remaining_active_mobiles_3_2(state)
        trk = _get_active_telemetry()
        # Toujours résoudre le Rêve portant >= 1 Défenseur debout le plus à gauche (INV-13),
        # y compris s'il reçoit en relais un nouveau Défenseur debout (ex. R1 Le Tambour).
        if resolutions_done < 16:
            for r_idx in range(TRACK_LEN):
                code_m = state.get_tactique_at_rank(r_idx)
                if not is_reve_code(code_m):
                    continue
                r_num = code_m - TILE_R_BASE
                if state.count_reve_activation_defenders_at_case(r_idx + 1) < 1:
                    continue
                push_continuation_sequence(
                    state,
                    (
                        ("STEP_3_2_REVE_AFTER_PRE", r_num),
                        ("STEP_3_2_REVES_SCAN", 0, resolutions_done + 1),
                    ),
                )
                if state.cfg.mode >= 3:
                    dispatch_hook(
                        state,
                        HOOK_3_2_OUVERTURE_REVE,
                        {
                            "phase": "PRE_CANCEL",
                            "slot_id": f"R{r_num}",
                            "r_num": r_num,
                            "r_idx": r_idx,
                            "case": r_idx + 1,
                        },
                    )
                return None

        _bind_remaining_active_mobiles_3_2(state)
        if trk is not None:
            for r_idx in range(TRACK_LEN):
                code_m = state.get_tactique_at_rank(r_idx)
                if is_reve_code(code_m) and not state.has_reve_opened_this_turn(code_m - TILE_R_BASE):
                    case_1_6 = r_idx + 1
                    byp = len(list_active_mobile_entries(state, rank_1_6=case_1_6))
                    if byp > 0:
                        trk.on_machines_bypassed_inactive_reve(byp)
        return None

    if tag == "STEP_3_2_REVE_AFTER_PRE":
        _, r_num_raw = state._continuation.pop(0)
        r_num = int(r_num_raw)
        cur_r_idx = state.find_tactique_rank(TILE_R_BASE + r_num)
        if cur_r_idx is None:
            return None
        case_1_6 = cur_r_idx + 1
        n_def = state.count_reve_activation_defenders_at_case(case_1_6)
        if n_def < 1:
            return None

        entries: list[tuple[int, int, int, int, int]] = []
        for s in state.iter_hand_seats():
            if (
                state.was_seat_altered_this_turn(s)
                or state.was_seat_cancelled_by_reve_this_turn(s)
            ):
                continue
            card, d1, d2, lec_m, _ = state.get_player_hand(s)
            if 1 <= card <= 12 and lec_m == case_1_6:
                r_m, mt_m = (card - 1) // 2, (card - 1) % 2
                if not state.is_machine_etouffee_this_turn(r_m, mt_m):
                    entries.append((s, card, d1, d2, lec_m))

        entries_tup = tuple(entries)
        extra_list: list[tuple[int, int, int, int, int]] = []
        max_extra = 0
        if state.cfg.mode >= 3:
            cand_ctx: dict[str, Any] = {
                "phase": "CANDIDATES",
                "slot_id": f"R{r_num}",
                "r_num": r_num,
                "r_idx": cur_r_idx,
                "case": case_1_6,
                "own_entries": entries_tup,
                "extra_entries": extra_list,
                "max_extra": 0,
            }
            dispatch_hook(state, HOOK_3_2_OUVERTURE_REVE, cand_ctx)
            max_extra = int(cand_ctx.get("max_extra", len(extra_list)))
        own_seats = {e[0] for e in entries_tup}
        extra_tup = tuple(e for e in extra_list if e[0] not in own_seats)
        extra_seats = {e[0] for e in extra_tup}
        all_entries = entries_tup + extra_tup

        eff_extra_cap = min(max_extra, len(extra_tup)) if extra_tup else 0
        k_cancel = min(n_def, len(entries_tup) + eff_extra_cap)

        if k_cancel > 0:
            seat_list = tuple(e[0] for e in all_entries)
            valid_combos_list: list[tuple[int, ...]] = []
            for sz in range(k_cancel, -1, -1):
                for c in combinations(seat_list, sz):
                    if sum(1 for sc in c if sc in extra_seats) <= eff_extra_cap:
                        valid_combos_list.append(c)
            valid_combos = tuple(valid_combos_list)
            if len(valid_combos) == 1:
                _resolve_defended_reve_3_2(
                    state, cur_r_idx, r_num, entries_tup, valid_combos[0], extra_tup
                )
                return None
            if len(valid_combos) > 1:
                gov_r = _governor_for_peuple(state, SYNERGY_META[f"R{r_num}"][1])
                req_rev = DecisionRequest(
                    decideur=gov_r,
                    decision_type=DEC_CHOIX_CIBLE_REVE_3_2,
                    options=valid_combos,
                    context={
                        "case": case_1_6,
                        "r_num": r_num,
                        "tile_id": f"R{r_num}",
                        "n_def": n_def,
                        "entries": tuple((e[0], e[1]) for e in all_entries),
                        "tour": state.tour,
                    },
                )
                push_continuation_sequence(
                    state,
                    (
                        ("WAIT_DECISION", req_rev),
                        ("APPLY_CHOIX_CIBLE_REVE_3_2", cur_r_idx, r_num, entries_tup, extra_tup),
                    ),
                )
                return req_rev

        _resolve_defended_reve_3_2(state, cur_r_idx, r_num, entries_tup, (), extra_tup)
        return None

    if tag == "STEP_3_2_POST_REVE_FINISH":
        _, r_num_raw, had_chant_i = state._continuation.pop(0)
        r_num = int(r_num_raw)
        cur_idx = state.find_tactique_rank(TILE_R_BASE + r_num)

        # INV-03 : Pion Chant — s'il défendait ce Rêve et qu'0 mobile active ne reste sur son rang,
        # Glisser d'1 rang libre à gauche (même à 0 machine étouffée au départ !)
        if (
            int(had_chant_i)
            and cur_idx is not None
            and len(list_active_mobile_entries(state, rank_1_6=cur_idx + 1)) == 0
        ):
            new_idx = verb_glisser_reve(state, cur_idx)
            if new_idx is not None:
                cur_idx = new_idx

        # INV-13 : coucher à plat les Défenseurs encore debout sur ce Rêve (sauf R3 déjà bondis / R1 Tambour)
        if cur_idx is not None:
            laid = state.lay_down_all_defenders_on_reve(cur_idx + 1)
            if laid > 0:
                _record_phys_ops(state, laid)

        # INV-10 : TRIG_REVE s'allume TOUJOURS à la résolution d'un Rêve défendu (même à 0 machine étouffée)
        state.light_trigger(TRIG_REVE)
        trk = _get_active_telemetry()
        if trk is not None:
            trk.on_trigger_lit(TRIG_REVE)
        sweep_gardiens(state)
        return None

    if tag == "STEP_3_2_POST":
        state._continuation.pop(0)
        dispatch_hook(state, HOOK_3_2_APRES_REVELATION, {})
        return None

    if tag == "STEP_3_2_END":
        state._continuation.pop(0)
        sweep_gardiens(state)
        if not has_pending_decision(state):
            _transition_step(state, STEP_4_2_NIDS)
        else:
            state._continuation.append(("TRANSITION_TO_STEP", STEP_4_2_NIDS))
        return None

    if tag == "TRANSITION_TO_STEP":
        _, dst_step = state._continuation.pop(0)
        _transition_step(state, int(dst_step))
        return None

    if tag == "STEP2_REV_QUEUE":
        seats_tuple: tuple[int, ...] = top[1]
        cursor = int(top[2])
        if cursor < len(seats_tuple):
            seat = seats_tuple[cursor]
            if state.is_player_def2_definitif(seat) or state.get_player_def_loc_raw(seat, 1) == 0:
                state._continuation[0] = ("STEP2_REV_QUEUE", seats_tuple, cursor + 1)
                return None
            # INV-03 : clôture à N-1 joueurs validés -> au plus 1 ultime ajustement puis Définitif
            refl_remaining = sum(
                1
                for s_chk in range(n)
                if state.get_player_def_loc_raw(s_chk, 1) != 0
                and not state.is_player_def2_definitif(s_chk)
            )
            final_n_minus_1 = refl_remaining == 1
            cur_spot = _current_def_canonical_spot(state, seat, 1)
            legal_t = list_legal_targets(
                state, seat, is_first_defender=False, exclude_own_def2=True
            )
            if final_n_minus_1:
                rev_opts: list[tuple[str, Any]] = [("VERROUILLER_DEFINITIF", None)]
                for t in legal_t:
                    if t != cur_spot:
                        rev_opts.append(("DEPLACER_DEFINITIF", t))
            else:
                rev_opts = [
                    ("GARDER_REFLEXION", None),
                    ("VERROUILLER_DEFINITIF", None),
                ]
                for t in legal_t:
                    if t != cur_spot:
                        rev_opts.append(("DEPLACER_REFLEXION", t))
                        rev_opts.append(("DEPLACER_DEFINITIF", t))
            pass_idx, _ = state.get_step2_pass_state()
            req = DecisionRequest(
                decideur=seat,
                decision_type=DEC_REVISION_DEFENSEUR_2,
                options=tuple(rev_opts),
                context={
                    "tour": state.tour,
                    "pass": pass_idx,
                    "final_adjustment_n_minus_1": final_n_minus_1,
                },
            )
            push_continuation_sequence(state, (("WAIT_DECISION", req),))
            return req

        state._continuation.pop(0)
        pass_idx, moved = state.get_step2_pass_state()
        rem_seats = tuple(
            s
            for s in range(n)
            if state.get_player_def_loc_raw(s, 1) != 0 and not state.is_player_def2_definitif(s)
        )
        if not moved or pass_idx >= state.cfg.max_revision_passes or not rem_seats:
            lock_all_def2_in_place(state)
            _transition_step(state, STEP_3_1_CONSTRUCT)
        else:
            state.set_step2_pass_state(pass_idx + 1, False)
            state._continuation.append(("STEP2_REV_QUEUE", rem_seats, 0))
        return None

    if tag == "CONSTRUCT_SLOT":
        slot_idx = int(top[1])
        state._continuation.pop(0)
        return _begin_single_construction(state, slot_idx)

    if tag == "SEND_REMAINING_BUILDERS_WAITING_3_1":
        slot_idx = int(top[1])
        keep_uncon = bool(top[2]) if len(top) > 2 else False
        final_st = int(top[3]) if len(top) > 3 and top[3] is not None else None
        state._continuation.pop(0)
        _send_slot_builders_to_waiting(
            state,
            slot_idx,
            keep_unconstructed=keep_uncon,
            final_status=final_st,
        )
        return None

    if tag == "CHECK_LIBERATION_3_1":
        slot_idx = int(top[1])
        state._continuation.pop(0)
        if n != 3:
            return None
        lib_opts = _liberation_options_one(state, slot_idx)
        if len(lib_opts) == 1:
            _apply_builder_liberation(state, slot_idx, lib_opts[0])
        elif len(lib_opts) > 1:
            tile_id = state.cfg.lisiere_slots[slot_idx]
            _, orig, _ = SYNERGY_META[tile_id]
            gov = _governor_for_peuple(state, orig)
            req = DecisionRequest(
                decideur=gov,
                decision_type=DEC_LIBERATION_BATISSEUR_3_1,
                options=lib_opts,
                context={"slot_idx": slot_idx, "tile_id": tile_id},
            )
            push_continuation_sequence(
                state, (("WAIT_DECISION", req), ("APPLY_LIBERATION_3_1", slot_idx))
            )
            return req
        return None

    if tag == "NID_PRODUCE_AFTER_MOVE_4_2":
        _, m_num_raw = state._continuation.pop(0)
        m_num = int(m_num_raw)
        pos_info = state.get_nid_position(m_num)
        if pos_info is None:
            return None
        r_n, p_n, _ = pos_info
        cur_ins = state.get_parcel_insectes(r_n, p_n)
        created = 1 if cur_ins <= 1 else 2
        # M1 La Castanheira : +1 Insecte supplémentaire si 0 Souche sur sa parcelle
        if (
            m_num == 1
            and state.cfg.mode >= 3
            and state.cfg.profile_for_slot("M1") is not None
            and state.get_parcel_souches(r_n, p_n) == 0
        ):
            created += 1
        m5_rank_avail = (
            1
            if (
                m_num == 5
                and state.cfg.mode >= 3
                and state.cfg.profile_for_slot("M5") is not None
            )
            else 0
        )
        push_continuation_sequence(
            state,
            (
                ("NID_DEPLOY_INSECT_4_2", m_num, created, m5_rank_avail),
                ("NID_POST_PROD_4_2", m_num),
                ("LIGHT_TRIGGER_SYNC", TRIG_INSECTE),
                ("SWEEP_GARDIENS_NOW",),
            ),
        )
        return None

    if tag == "NID_DEPLOY_INSECT_4_2":
        _, m_num_raw, rem_raw, m5_avail_raw = state._continuation.pop(0)
        m_num = int(m_num_raw)
        rem = int(rem_raw)
        m5_avail = int(m5_avail_raw)
        if rem <= 0:
            return None
        pos_info = state.get_nid_position(m_num)
        if pos_info is None:
            return None
        r_n, p_n, _ = pos_info
        opts_dep = _list_nid_deploy_options(state, r_n, p_n, allow_any_rank=bool(m5_avail))
        if not opts_dep:
            return None
        if len(opts_dep) == 1:
            _apply_nid_deploy_choice_4_2(state, m_num, opts_dep[0], bool(m5_avail))
            if rem > 1:
                push_continuation_sequence(
                    state, (("NID_DEPLOY_INSECT_4_2", m_num, rem - 1, m5_avail),)
                )
            return None
        gov_i = _governor_for_peuple(state, "I")
        req_dep = DecisionRequest(
            decideur=gov_i,
            decision_type=DEC_DEPLOIEMENT_NID_4_2,
            options=opts_dep,
            context={
                "m_num": m_num,
                "tile_id": f"M{m_num}",
                "ray": r_n,
                "p": p_n,
                "remaining": rem,
                "m5_rank_avail": bool(m5_avail),
                "tour": state.tour,
            },
        )
        push_continuation_sequence(
            state,
            (
                ("WAIT_DECISION", req_dep),
                ("APPLY_DEPLOIEMENT_NID_4_2", m_num, rem, m5_avail),
            ),
        )
        return req_dep

    if tag == "NID_POST_PROD_4_2":
        _, m_num_raw = state._continuation.pop(0)
        m_num = int(m_num_raw)
        pos_info = state.get_nid_position(m_num)
        if pos_info is None:
            return None
        r_n, p_n, _ = pos_info
        dispatch_hook(
            state,
            HOOK_4_2_NID_APRES_PROD,
            {"slot_id": f"M{m_num}", "m_num": m_num, "ray": r_n, "p": p_n},
        )
        return None

    if tag == "TACTIQUE_RANK_5_1":
        found_code = 0
        eligible_m: list[tuple[int, int]] = []
        for rank_idx in range(TRACK_LEN):
            t_code_cand = rank_idx + 1
            cand_m = _eligible_tactique_machines_at_rank(state, t_code_cand)
            if cand_m:
                found_code = t_code_cand
                eligible_m = cand_m
                break
        if found_code == 0:
            state._continuation.pop(0)
            _transition_step(state, STEP_5_2_RATISSAGE)
            return None
        # Ordre déterministe inter-rayons M, R, H, E, I, O et intra-rayon Abatteuse -> Bulldozer (INV-16)
        rm, mt = eligible_m[0]
        _resolve_tactique_5_1_machine(state, rm, mt, found_code)
        return None

    if tag == "PIEGE_ACCALMIE_QUEUE_5_2":
        _, ray_idx_raw = state._continuation.pop(0)
        rays_ordered = _seats_in_peuple_order(state)
        ray_idx = int(ray_idx_raw)
        trk = _get_active_telemetry()
        while ray_idx < n:
            ray_cur = rays_ordered[ray_idx]
            elig_p = _eligible_accalmie_parcels_for_ray(state, ray_cur)
            if not elig_p:
                ray_idx += 1
                continue
            if len(elig_p) == 1:
                prim_creation_entite(
                    state, "PIEGE", ray=ray_cur, p=elig_p[0], light_trigger=False
                )
                if trk is not None:
                    trk.piege_accalmie_placed += 1
                ray_idx += 1
                continue
            req_acc = DecisionRequest(
                decideur=ray_cur,
                decision_type=DEC_PIEGE_ACCALMIE_5_2,
                options=elig_p,
                context={"ray": ray_cur, "tour": state.tour},
            )
            push_continuation_sequence(
                state,
                (
                    ("WAIT_DECISION", req_acc),
                    ("APPLY_PIEGE_ACCALMIE_5_2", ray_cur),
                    ("PIEGE_ACCALMIE_QUEUE_5_2", ray_idx + 1),
                ),
            )
            return req_acc
        _transition_step(state, STEP_5_3_END_CHECK)
        return None

    if tag == "STEP_5_3_FINISH":
        state._continuation.pop(0)
        sweep_gardiens(state)
        if has_pending_decision(state):
            state._continuation.append(("STEP_5_3_END_EVAL",))
            return None
        _resolve_step_5_3_end_or_continue(state, return_gameover_now=False)
        return None

    if tag == "STEP_5_3_END_EVAL":
        state._continuation.pop(0)
        _resolve_step_5_3_end_or_continue(state, return_gameover_now=False)
        return None

    if tag == "STEP_6_1_ENRACINEMENT_QUEUE":
        _, seats_q, cur_idx = state._continuation.pop(0)
        s_pos = int(cur_idx)
        while s_pos < len(seats_q):
            s = int(seats_q[s_pos])
            opts_r = _eligible_rooting_options_for_seat(state, s)
            if len(opts_r) <= 1:
                s_pos += 1
                continue
            req_root = DecisionRequest(
                decideur=s,
                decision_type=DEC_ENRACINEMENT_6_1,
                options=opts_r,
                context={"seat": s, "peuple": state.cfg.peuples[s], "tour": state.tour},
            )
            seq_r: list[tuple[Any, ...]] = [
                ("WAIT_DECISION", req_root),
                ("APPLY_ENRACINEMENT_6_1", s),
            ]
            if s_pos + 1 < len(seats_q):
                seq_r.append(("STEP_6_1_ENRACINEMENT_QUEUE", seats_q, s_pos + 1))
            else:
                seq_r.append(("TRANSITION_TO_STEP", STEP_6_3_END_TURN))
            push_continuation_sequence(state, seq_r)
            return req_root
        _transition_step(state, STEP_6_3_END_TURN)
        return None

    raise RuntimeError(f"Continuation inconnue : {tag}")


def _deal_bonus_card_after_players(state: GameState) -> None:
    """Pioche 1 jeton supplémentaire face cachée après les joueurs (hors v7.3 où elle suit Le Patron en 3.2)."""
    if state.cfg.bonus_draw_mode == BONUS_DRAW_NONE or state.cfg.patron_enabled:
        return
    b_card = state.draw_next_machine_card()
    state.set_player_hand(BONUS_SEAT, b_card, 0, 0, 0, 0)
    if b_card != CARD_NONE:
        _record_phys_ops(state, 1)


def _advance_main_step(state: GameState) -> DecisionRequest | GameOver | None:
    n = state.cfg.n_players
    step = state.step

    if step == STEP_GAME_OVER:
        return apply_repousse_finale(state)

    if step == STEP_1_2_DEAL:
        if state.cfg.bonus_draw_mode != BONUS_DRAW_NONE:
            state.set_player_hand(BONUS_SEAT, CARD_NONE, 0, 0, 0, 0)
        # INV-04 : départage déterministe sans Coordonnateur, Oiseau (O) toujours servi en dernier
        seat_o = state.cfg.seat_of_peuple("O")
        non_o = [s for s in range(n) if s != seat_o]
        non_o.sort(
            key=lambda s: (
                state.count_ratissage_on_ray(s),
                state.total_arbres_rayon(s),
                PEUPLE_DRAW_PRIORITY[state.cfg.peuples[s]],
            )
        )
        dealt = 0
        shortages = 0
        for s in non_o:
            c = state.draw_next_machine_card()
            state.set_player_hand(s, c, 0, 0, 0, 0)
            if c != CARD_NONE:
                dealt += 1
            else:
                shortages += 1

        if seat_o is not None:
            if state.cfg.accessories_enabled:
                c1 = state.draw_next_machine_card()
                c2 = state.draw_next_machine_card()
                if c1 == CARD_NONE:
                    state.set_player_hand(seat_o, CARD_NONE, 0, 0, 0, 0)
                    shortages += 1
                elif c2 == CARD_NONE:
                    state.set_player_hand(seat_o, c1, 0, 0, 0, 0)
                    dealt += 1
                elif c1 == c2:
                    state.set_player_hand(seat_o, c1, 0, 0, 0, 0)
                    state.return_card_to_deck(c2)
                    dealt += 1
                else:
                    dealt += 1
                    if dealt > 0:
                        _record_phys_ops(state, dealt)
                    if shortages > 0:
                        trk = _get_active_telemetry()
                        if trk is not None:
                            trk.ok_penurie_cartes_machine += shortages
                    req_p = DecisionRequest(
                        decideur=seat_o,
                        decision_type=DEC_OISEAU_CHOIX_JETON_1_1,
                        options=(c1, c2),
                        context={"tour": state.tour, "candidates": (c1, c2)},
                    )
                    push_continuation_sequence(
                        state,
                        (
                            ("WAIT_DECISION", req_p),
                            ("APPLY_OISEAU_CHOIX_JETON_1_1", seat_o, c1, c2),
                        ),
                    )
                    return req_p
            else:
                c_o = state.draw_next_machine_card()
                state.set_player_hand(seat_o, c_o, 0, 0, 0, 0)
                if c_o != CARD_NONE:
                    dealt += 1
                else:
                    shortages += 1

        if dealt > 0:
            _record_phys_ops(state, dealt)
        if shortages > 0:
            trk = _get_active_telemetry()
            if trk is not None:
                trk.ok_penurie_cartes_machine += shortages
        _deal_bonus_card_after_players(state)
        _transition_step(state, STEP_1_3_DICE)
        return None

    if step == STEP_1_3_DICE:
        # INV-05 : lancer universel de 2 dés 1..6 pour tous ; O choisit librement sur Machine
        dice_ops = 0
        state.set_oiseau_chose_d2(False)
        for s in range(n):
            card, _, _, _, _ = state.get_player_hand(s)
            peuple_id = PEUPLE_TO_ID[state.cfg.peuples[s]]
            d1 = roll_d6(state.cfg.exp_seed, state.cfg.rep_id, SRC_DICE, state.tour, peuple_id, 0)
            d2 = roll_d6(state.cfg.exp_seed, state.cfg.rep_id, SRC_DICE, state.tour, peuple_id, 1)
            lec_m = min(d1, d2) if (1 <= card <= 12) else 0
            state.set_player_hand(s, card, d1, d2, lec_m, 0)
            dice_ops += 2

        seat_o = state.cfg.seat_of_peuple("O")
        if seat_o is not None and state.cfg.accessories_enabled:
            card_o, d1_o, d2_o, _, _ = state.get_player_hand(seat_o)
            if 1 <= card_o <= 12:
                if d1_o != d2_o:
                    _record_phys_ops(state, dice_ops)
                    req_ch_d = DecisionRequest(
                        decideur=seat_o,
                        decision_type=DEC_OISEAU_CHOIX_DE_1_3,
                        options=(d1_o, d2_o),
                        context={
                            "tour": state.tour,
                            "card": card_o,
                            "d1": d1_o,
                            "d2": d2_o,
                            "min_d": min(d1_o, d2_o),
                            "max_d": max(d1_o, d2_o),
                        },
                    )
                    push_continuation_sequence(
                        state,
                        (
                            ("WAIT_DECISION", req_ch_d),
                            ("APPLY_OISEAU_CHOIX_DE_1_3", seat_o, d1_o, d2_o),
                            ("STEP_1_3_FINISH",),
                        ),
                    )
                    return req_ch_d
                state.set_oiseau_chose_d2(False)

        if dice_ops > 0:
            _record_phys_ops(state, dice_ops)
        if state.cfg.mode >= 3:
            state._continuation.append(("STEP_1_3_HOOK_QUEUE", 0))
            return None
        _transition_step(state, STEP_2_1_DEF1)
        return None

    if step == STEP_2_1_DEF1:
        for s in range(n):
            if state.get_player_def_loc_raw(s, 0) == 0:
                if (
                    state.cfg.accessories_enabled
                    and state.cfg.peuples[s] == "H"
                    and state.get_humain_chaman_archetype(0) == CHAMAN_NONE
                ):
                    req_ch = DecisionRequest(
                        decideur=s,
                        decision_type=DEC_HUMAIN_CHAMAN_2_1,
                        options=(CHAMAN_TAMBOUR, CHAMAN_CHANT),
                        context={"tour": state.tour, "step": "2.1"},
                    )
                    push_continuation_sequence(
                        state, (("WAIT_DECISION", req_ch), ("APPLY_HUMAIN_CHAMAN_2_1", s))
                    )
                    return req_ch
                opts_1 = list_legal_targets(state, s, is_first_defender=True) or (("PASSER_IMPASSE",),)
                req = DecisionRequest(
                    s, DEC_POSE_DEFENSEUR_1, opts_1, _STEP_2_1_CTX_BY_TOUR[state.tour]
                )
                push_continuation_sequence(state, (("WAIT_DECISION", req), ("APPLY_DEF1", s)))
                return req
        state.set_step2_pass_state(0, False)
        _transition_step(state, STEP_2_2_DEF2)
        return None

    if step == STEP_2_2_DEF2:
        for s in range(n):
            if state.get_player_def_loc_raw(s, 1) == 0:
                legal_2 = list_legal_targets(state, s, is_first_defender=False)
                if not legal_2:
                    opts_2: tuple[tuple[str, Any], ...] = (("POSER_DEFINITIF", ("PASSER_IMPASSE",)),)
                elif state.cfg.max_revision_passes <= 0:
                    opts_2 = tuple(_DEF2_DEFINITIF_WRAP[t] for t in legal_2)
                else:
                    built_2: list[tuple[str, Any]] = []
                    for t in legal_2:
                        built_2.append(_DEF2_DEFINITIF_WRAP[t])
                        built_2.append(_DEF2_REFLEXION_WRAP[t])
                    opts_2 = tuple(built_2)
                req = DecisionRequest(
                    s, DEC_POSE_DEFENSEUR_2, opts_2, _STEP_2_2_CTX_BY_TOUR[state.tour]
                )
                push_continuation_sequence(
                    state, (("WAIT_DECISION", req), ("APPLY_DEF2_INIT", s))
                )
                return req

        if state.cfg.max_revision_passes <= 0:
            lock_all_def2_in_place(state)
            _transition_step(state, STEP_3_1_CONSTRUCT)
            return None

        refl_seats = tuple(
            s
            for s in range(n)
            if state.get_player_def_loc_raw(s, 1) != 0 and not state.is_player_def2_definitif(s)
        )
        if not refl_seats:
            lock_all_def2_in_place(state)
            _transition_step(state, STEP_3_1_CONSTRUCT)
        else:
            state.set_step2_pass_state(1, False)
            state._continuation.append(("STEP2_REV_QUEUE", refl_seats, 0))
        return None

    if step == STEP_3_1_CONSTRUCT:
        if state.cfg.mode >= 2:
            paid_recall_active = (
                state.cfg.enracinement_enabled
                and state.cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF
            )
            ready_slots = [
                idx
                for idx in range(2 * n)
                if state.get_lisiere_tile_state(idx) == (LISIERE_UNCONSTRUCTED, 2)
                or (
                    paid_recall_active
                    and state.get_lisiere_tile_state(idx) == (LISIERE_CONSTRUCTED, 2)
                )
            ]
            if ready_slots:
                ready_slots.sort(
                    key=lambda idx: (
                        PEUPLE_DRAW_PRIORITY[SYNERGY_META[state.cfg.lisiere_slots[idx]][1]],
                        idx,
                    )
                )
                first_orig = SYNERGY_META[state.cfg.lisiere_slots[ready_slots[0]]][1]
                first_group = [
                    idx
                    for idx in ready_slots
                    if SYNERGY_META[state.cfg.lisiere_slots[idx]][1] == first_orig
                ]
                if len(first_group) == 1:
                    state._continuation.append(("CONSTRUCT_SLOT", first_group[0]))
                    return None
                gov_c = _governor_for_peuple(state, first_orig)
                req = DecisionRequest(
                    gov_c,
                    DEC_ORDRE_CONSTRUCTION_3_1,
                    tuple(first_group),
                    {
                        "tiles": [state.cfg.lisiere_slots[idx] for idx in first_group],
                        "tour": state.tour,
                    },
                )
                push_continuation_sequence(
                    state, (("WAIT_DECISION", req), ("APPLY_CONSTRUCT_ORDER",))
                )
                return req

            if paid_recall_active:
                trk_or = _get_active_telemetry()
                if trk_or is not None:
                    orphan_recalls = sum(
                        1
                        for idx in range(2 * n)
                        if state.get_lisiere_tile_state(idx) == (LISIERE_CONSTRUCTED, 1)
                    )
                    if orphan_recalls > 0:
                        trk_or.on_repousse_recall_orphan(orphan_recalls, tour=state.tour)
                    if (
                        is_v7_4_early_end_mode(state.cfg.early_end_mode)
                        and not state.post_early_victory
                        and 1 <= state.tour <= 7
                        and state.cfg.nb_peuples_oniriques >= 1
                        and state.count_rooted_reves() == state.cfg.sommeil_required_reves() - 1
                        and is_reve_code(state.get_tactique_at_rank(0))
                        and hasattr(trk_or, "on_sommeil_rank1_waiting_turn")
                    ):
                        trk_or.on_sommeil_rank1_waiting_turn(state.tour)

        # Toutes les constructions et rappels terminés -> résoudre le Dépôt de Sabotage avant ouverture
        req_dep = _resolve_depot_3_1(state)
        if req_dep is not None:
            push_continuation_sequence(
                state,
                (
                    state._continuation.pop(0),
                    state._continuation.pop(0),
                    ("TRANSITION_TO_STEP", STEP_3_2_REVEAL),
                ),
            )
            return req_dep
        _transition_step(state, STEP_3_2_REVEAL)
        return None

    if step == STEP_3_2_REVEAL:
        _run_step_3_2(state)
        return None

    if step == STEP_4_2_NIDS:
        if state.cfg.mode == 1 or not state.cfg.has_insectes_peuple:
            _transition_step(state, STEP_5_1_TACTIQUES)
            return None
        eligible_nids: list[int] = []
        for m_num in range(1, 6):
            pos_info = state.get_nid_position(m_num)
            if pos_info is not None:
                r, p, active_turn = pos_info
                if not active_turn and state.get_parcel_defenseurs(r, p) >= 1:
                    eligible_nids.append(m_num)
        if not eligible_nids:
            _transition_step(state, STEP_5_1_TACTIQUES)
            return None
        if len(eligible_nids) == 1:
            _resolve_nid_block(state, eligible_nids[0])
            return None
        gov = _governor_for_peuple(state, "I")
        req = DecisionRequest(gov, DEC_ORDRE_NID_4_2, tuple(eligible_nids), {"tour": state.tour})
        push_continuation_sequence(state, (("WAIT_DECISION", req), ("APPLY_NID_4_2",)))
        return req

    if step == STEP_5_1_TACTIQUES:
        state._continuation.append(("TACTIQUE_RANK_5_1", 0))
        if state.cfg.mode >= 3:
            dispatch_hook(state, HOOK_5_DEBUT, {})
        return None

    if step == STEP_5_2_RATISSAGE:
        eligible_s = _eligible_ratissage_machines(state)
        if not eligible_s:
            # Fin des attaques -> Pièges d'accalmie (INV-09) puis Test de fin (INV-11)
            push_continuation_sequence(state, (("PIEGE_ACCALMIE_QUEUE_5_2", 0),))
            return None
        # Ordre déterministe inter-rayons M, R, H, E, I, O et intra-rayon Abatteuse -> Bulldozer (INV-16)
        rm, mt = eligible_s[0]
        resolve_single_machine_attack(
            state, rm, mt, RATISSAGE_TACTIQUE_SPEC, is_ratissage=True
        )
        return None

    if step == STEP_5_3_END_CHECK:
        if state.cfg.mode >= 3:
            push_continuation_sequence(state, (("STEP_5_3_FINISH",),))
            dispatch_hook(state, HOOK_5_3_PRE_RETRAIT, {})
            return None
        return _resolve_step_5_3_end_or_continue(state, return_gameover_now=True)

    if step == STEP_6_2_EVOLUTION:
        return _run_step_6_2(state)

    if step == STEP_6_1_ENRACINEMENT:
        if (
            not state.cfg.enracinement_enabled
            or state.cfg.mode < 2
            or state.cfg.repousse_mode != REPOUSSE_MODE_FREE_6_1
        ):
            _transition_step(state, STEP_6_3_END_TURN)
            return None
        seats_q = _seats_in_peuple_order(state)
        push_continuation_sequence(state, (("STEP_6_1_ENRACINEMENT_QUEUE", seats_q, 0),))
        return None

    if step == STEP_6_3_END_TURN:
        _transition_eligible_machines_to_ratissage(state)
        state.rebuild_and_shuffle_machine_deck(increment_reshuffle=True)
        _record_phys_ops(state, 1)
        trk = _get_active_telemetry()
        if trk is not None:
            trk.on_end_turn(state, game_over=False)
        state.tour += 1
        _transition_step(state, STEP_1_2_DEAL)
        return None

    raise RuntimeError(f"Étape moteur inconnue : {step}")


def step_until_decision(
    state: GameState,
    *,
    max_internal_steps: int = 2000,
    telemetry: Any | None = None,
) -> DecisionRequest | GameOver:
    """Avance la machine à états jusqu'à la prochaine DecisionRequest ou jusqu'à GameOver."""
    ensure_builtin_migration_registered()
    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        internal_steps = 0
        while True:
            internal_steps += 1
            if internal_steps > max_internal_steps:
                cfg = state.cfg
                raise RuntimeError(
                    f"Cycle interne détecté (> {max_internal_steps} sous-transitions) : "
                    f"mode={cfg.mode}, reglette={cfg.reglette_profile}, n_players={cfg.n_players}, "
                    f"exp_seed={cfg.exp_seed}, rep_id={cfg.rep_id}, tour={state.tour}, "
                    f"step={state.step}, continuation={state._continuation!r}"
                )
            if state._continuation:
                res_cont = _advance_continuation(state)
                if res_cont is not None:
                    return res_cont
                continue
            res_step = _advance_main_step(state)
            if res_step is not None:
                return res_step
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)


def _begin_single_recall_3_1(state: GameState, slot_idx: int, nb: int) -> DecisionRequest | None:
    """Résout le rappel payant en Repousse d'une tuile construite réunissant 2 Défenseurs en frontière (v7.2).

    Cas limites physiques garantis sans dette mémoire :
    - Gardien : retiré de la Piste-horloge avant l'ouverture 3.2.
    - Rêve : retiré de la Réglette (T{rang} restauré, Insectes sur rang conservés) ; tout Défenseur
      posé simultanément sous paravent fermé sur ce Rêve est couché *en attente* devant son propriétaire.
    - Nid : retiré de sa parcelle Forêt en laissant ses Insectes (et Défenseurs de parcelle) sur place.
    - Les 2 Défenseurs de rappel bénéficient du bonus 3J (1 libéré debout sur l'un des 2 rayons de la
      frontière) et le(s) restant(s) sont couchés *en attente* devant leurs propriétaires.
    """
    tile_id = state.cfg.lisiere_slots[slot_idx]
    fam, orig_code, num = SYNERGY_META[tile_id]
    gov = _governor_for_peuple(state, orig_code)
    reve_collisions = 0
    reve_was_rank1 = False

    if fam == FAMILLE_GARDIEN:
        for c in range(1, TRACK_LEN + 1):
            if state.get_gardien_at_case(c)[0] == num:
                state.set_gardien_at_case(c, 0, False)
                break
    elif fam == FAMILLE_REVE:
        rank_r = state.find_tactique_rank(TILE_R_BASE + num)
        if rank_r is not None:
            reve_was_rank1 = rank_r == 0
            collided_defs = state.list_defenders_on_reve_case(rank_r + 1)
            for s_c, d_c in collided_defs:
                state.mark_defender_waiting(s_c, d_c)
                reve_collisions += 1
            if reve_collisions > 0:
                _record_phys_ops(state, reve_collisions)
            state.set_tactique_at_rank(rank_r, rank_r + 1)  # Laisse PISTE_BUGS intact
    elif fam == FAMILLE_CROISSANCE:
        state.clear_nid(num)  # Laisse FORET_INSECTES et Défenseurs de parcelle intacts

    state.root_tile_on_frontier(slot_idx)
    state.set_lisiere_tile_state(slot_idx, LISIERE_ROOTED, nb)
    _record_phys_ops(state, 1)

    trk = _get_active_telemetry()
    if trk is not None:
        trk.on_repousse_recall_completed(
            tour=state.tour,
            famille=fam,
            reve_collisions=reve_collisions,
            was_rank_1=reve_was_rank1,
        )

    if state.cfg.mode >= 3:
        dispatch_hook(
            state,
            HOOK_ENRACINEMENT,
            {"slot_id": tile_id, "slot_idx": slot_idx, "ray": gov},
        )

    push_continuation_sequence(
        state,
        (
            ("CHECK_LIBERATION_3_1", slot_idx),
            ("SEND_REMAINING_BUILDERS_WAITING_3_1", slot_idx, False, LISIERE_ROOTED),
        ),
    )
    return None


def _begin_single_construction(state: GameState, slot_idx: int) -> DecisionRequest | None:
    st, nb = state.get_lisiere_tile_state(slot_idx)
    if nb < 2:
        return None
    if (
        st == LISIERE_CONSTRUCTED
        and state.cfg.enracinement_enabled
        and state.cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF
    ):
        return _begin_single_recall_3_1(state, slot_idx, nb)
    if st != LISIERE_UNCONSTRUCTED:
        return None
    tile_id = state.cfg.lisiere_slots[slot_idx]
    fam, orig_code, num = SYNERGY_META[tile_id]
    gov = _governor_for_peuple(state, orig_code)
    constr_ctx: dict[str, Any] = {
        "slot_id": tile_id,
        "slot_idx": slot_idx,
        "allowed_cases": GARDIEN_ALLOWED_ICONS.get(tile_id, ()),
    }
    dispatch_hook(state, HOOK_3_1_CONSTRUCTION, constr_ctx)

    post_frames = (
        ("CHECK_LIBERATION_3_1", slot_idx),
        ("SEND_REMAINING_BUILDERS_WAITING_3_1", slot_idx, False),
    )

    if fam == FAMILLE_GARDIEN:
        allowed_cases = tuple(int(c) for c in constr_ctx.get("allowed_cases", ()))
        free_cases = tuple(
            c for c in allowed_cases if state.get_gardien_at_case(c)[0] == 0
        )
        if not free_cases:
            # Conflit simultané sur la même icône : reste reconstructible en frontière, bâtisseurs couchés
            push_continuation_sequence(
                state, (("SEND_REMAINING_BUILDERS_WAITING_3_1", slot_idx, True),)
            )
            return None
        if len(free_cases) == 1:
            state.set_gardien_at_case(free_cases[0], num, tilted=False)
            state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, nb)
            _record_phys_ops(state, 1)
            push_continuation_sequence(state, post_frames)
            return None
        req = DecisionRequest(
            decideur=gov,
            decision_type=DEC_CHOIX_CASE_GARDIEN,
            options=free_cases,
            context={"slot_idx": slot_idx, "tile_id": tile_id},
        )
        push_continuation_sequence(
            state,
            (
                ("WAIT_DECISION", req),
                ("APPLY_GARDIEN_CASE_3_1", slot_idx, num),
                *post_frames,
            ),
        )
        return req

    if fam == FAMILLE_REVE:
        if all(is_reve_code(state.get_tactique_at_rank(i)) for i in range(TRACK_LEN)):
            push_continuation_sequence(
                state, (("SEND_REMAINING_BUILDERS_WAITING_3_1", slot_idx, True),)
            )
            return None
        insert_reve_on_track(state, num)
        state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, nb)
        push_continuation_sequence(state, post_frames)
        return None

    # FAMILLE_CROISSANCE (Nid M1..M5)
    lisiere_idx = slot_idx // 2
    r0 = lisiere_idx
    r1 = (lisiere_idx + 1) % state.cfg.n_players
    valid_parcels: list[tuple[int, int]] = []
    for r in (r0, r1):
        for p in range(1, state.cfg.p_max + 1):
            if (
                not state.is_route_forestiere(r, p)
                and not state.machines_on_parcel(r, p)
                and state.get_parcel_nid(r, p)[0] == 0
                and (r, p) not in valid_parcels
            ):
                valid_parcels.append((r, p))

    if not valid_parcels:
        push_continuation_sequence(
            state, (("SEND_REMAINING_BUILDERS_WAITING_3_1", slot_idx, True),)
        )
        return None

    if len(valid_parcels) == 1:
        rn, pn = valid_parcels[0]
        state.set_parcel_nid(rn, pn, num, False)
        state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, nb)
        _record_phys_ops(state, 1)
        push_continuation_sequence(state, post_frames)
        return None

    gov_nid = _governor_for_peuple(state, "I")
    req = DecisionRequest(
        decideur=gov_nid,
        decision_type=DEC_PLACEMENT_NID_3_1,
        options=tuple(valid_parcels),
        context={"slot_idx": slot_idx, "tile_id": tile_id},
    )
    push_continuation_sequence(
        state,
        (
            ("WAIT_DECISION", req),
            ("APPLY_NID_PLACE_3_1", slot_idx, num),
            *post_frames,
        ),
    )
    return req


def _apply_nid_deploy_choice_4_2(
    state: GameState, m_num: int, dest: tuple[Any, ...], m5_rank_avail: bool
) -> bool:
    """Pose 1 Insecte produit en 4.2. Retourne True si le quota de rang libre M5 a été consommé."""
    kind = dest[0]
    trk = _get_active_telemetry()
    if kind == "FORET":
        prim_creation_entite(
            state, "INSECTE", ray=int(dest[1]), p=int(dest[2]), count=1, light_trigger=False
        )
        if trk is not None and hasattr(trk, "on_nid_deploy"):
            trk.on_nid_deploy(is_bug=False)
        return False
    if kind == "BUG":
        rank_c = int(dest[1])
        prim_creation_entite(state, "BUG", p=rank_c, count=1, light_trigger=False)
        if trk is not None and hasattr(trk, "on_nid_deploy"):
            trk.on_nid_deploy(is_bug=True)
        used_m5 = False
        if m_num == 5 and m5_rank_avail:
            pos_info = state.get_nid_position(5)
            if pos_info is None or pos_info[1] != state.last_non_razed_parcel(pos_info[0]):
                used_m5 = True
            # M5 La Souche-lanterne : posé sur le rang d'un Rêve -> Altérer 1 machine mobile
            if is_reve_code(state.get_tactique_at_rank(rank_c - 1)):
                dispatch_hook(
                    state,
                    HOOK_4_2_NID_APRES_PROD,
                    {
                        "slot_id": "M5",
                        "m_num": 5,
                        "phase": "M5_BUG_ON_REVE",
                        "rank": rank_c,
                    },
                )
        return used_m5
    raise ValueError(f"Destination Déploiement Nid 4.2 invalide : {dest!r}")


def _resolve_nid_block(state: GameState, m_num: int) -> None:
    if not state.cfg.has_insectes_peuple:
        return
    pos_info = state.get_nid_position(m_num)
    if pos_info is None:
        return
    r, p, _ = pos_info
    state.set_nid_activated(m_num, True)
    trk = _get_active_telemetry()
    if trk is not None:
        trk.record_tile_activation(f"M{m_num}", 1)
    push_continuation_sequence(state, (("NID_PRODUCE_AFTER_MOVE_4_2", m_num),))
    if state.cfg.mode >= 3:
        dispatch_hook(
            state,
            HOOK_4_2_NID_AVANT_PROD,
            {"slot_id": f"M{m_num}", "m_num": m_num, "ray": r, "p": p},
        )


def _maybe_prompt_mammifere_duel(state: GameState, seat: int, target: Any, step_lbl: str) -> None:
    if (
        not state.cfg.accessories_enabled
        or state.cfg.peuples[seat] != "M"
        or not isinstance(target, tuple)
        or len(target) < 3
        or target[0] != "FORET"
    ):
        return
    r_m, p_m = int(target[1]), int(target[2])
    if state.is_route_forestiere(r_m, p_m):
        return
    if state.get_duel_state() == (DUEL_DEFI, r_m, p_m):
        return
    req_d = DecisionRequest(
        decideur=seat,
        decision_type=DEC_MAMMIFERE_DUEL_2,
        options=("POSER_DUEL_DEFI", "PASSER"),
        context={
            "ray": r_m,
            "p": p_m,
            "step": step_lbl,
            "current_duel": state.get_duel_state(),
            "tour": state.tour,
        },
    )
    push_continuation_sequence(
        state, (("WAIT_DECISION", req_d), ("APPLY_MAMMIFERE_DUEL_2", r_m, p_m))
    )


def _maybe_prompt_oiseau_vigie(state: GameState, seat: int, step_lbl: str) -> None:
    if (
        not state.cfg.accessories_enabled
        or state.cfg.peuples[seat] != "O"
        or state.get_vigie_signal()[3]
    ):
        return
    req_v = DecisionRequest(
        decideur=seat,
        decision_type=DEC_OISEAU_VIGIE_2,
        options=_list_oiseau_vigie_options(state),
        context={
            "step": step_lbl,
            "current_vigie": state.get_vigie_signal(),
            "tour": state.tour,
        },
    )
    push_continuation_sequence(
        state, (("WAIT_DECISION", req_v), ("APPLY_OISEAU_VIGIE_2",))
    )


def apply_choice(
    state: GameState,
    choice: Any,
    *,
    telemetry: Any | None = None,
) -> None:
    """Applique le choix légal répondant à la DecisionRequest courante."""
    assert state._continuation and state._continuation[0][0] == "WAIT_DECISION", (
        "Aucune DecisionRequest en attente"
    )
    _, req = state._continuation.pop(0)
    assert choice in req.options, f"Choix illégal {choice!r} hors de {req.options!r}"

    assert state._continuation, "Continuation manquante après WAIT_DECISION"
    top = state._continuation[0]
    tag = top[0]

    prev_trk = _set_active_telemetry(telemetry) if telemetry is not None else None
    try:
        trk = _get_active_telemetry()
        if trk is not None:
            trk.record_player_decision(state, int(req.decideur))

        if tag == "APPLY_EFFECT_CHOICE":
            _, slot_id, profile, resume_tag, resume_payload = state._continuation.pop(0)
            reg = get_tile_registration(str(slot_id), str(profile))
            assert reg is not None, f"Profil non enregistré à la reprise : {slot_id}:{profile}"
            reg.handler(
                state,
                HOOK_EFFECT_RESUME,
                {
                    "slot_id": str(slot_id),
                    "profile": str(profile),
                    "choice": choice,
                    "resume_tag": str(resume_tag),
                    "payload": resume_payload,
                },
            )
            return

        if tag == "APPLY_OISEAU_CHOIX_JETON_1_1":
            _, seat_o_raw, c1_raw, c2_raw = state._continuation.pop(0)
            kept = int(choice)
            returned = int(c2_raw) if kept == int(c1_raw) else int(c1_raw)
            if (
                CARD_PATRON in (int(c1_raw), int(c2_raw))
                and trk is not None
                and hasattr(trk, "on_patron_oiseau_choice")
            ):
                trk.on_patron_oiseau_choice(kept=(kept == CARD_PATRON), tour=state.tour)
            state.set_player_hand(int(seat_o_raw), kept, 0, 0, 0, 0)
            state.return_card_to_deck(returned)
            _record_phys_ops(state, 1)
            _deal_bonus_card_after_players(state)
            _transition_step(state, STEP_1_3_DICE)
            return

        if tag == "APPLY_OISEAU_CHOIX_DE_1_3":
            _, seat_o_raw, _d1_raw, d2_raw = state._continuation.pop(0)
            seat_o = int(seat_o_raw)
            chosen_m = int(choice)
            card, d1, d2, _, bound_t = state.get_player_hand(seat_o)
            state.set_player_hand(seat_o, card, d1, d2, chosen_m, bound_t)
            state.set_oiseau_chose_d2(chosen_m == int(d2_raw))
            return

        if tag == "APPLY_HUMAIN_CHAMAN_2_1":
            state._continuation.pop(0)
            state.set_humain_chaman_archetype(0, int(choice))
            return

        if tag == "APPLY_MAMMIFERE_DUEL_2":
            _, r_m, p_m = state._continuation.pop(0)
            apply_mammifere_duel_choice(
                state, choice == "POSER_DUEL_DEFI", int(r_m), int(p_m)
            )
            return

        if tag == "APPLY_OISEAU_VIGIE_2":
            state._continuation.pop(0)
            apply_oiseau_vigie_choice(state, choice)
            return

        if tag == "APPLY_DEF1":
            _, seat_raw = state._continuation.pop(0)
            seat_i = int(seat_raw)
            apply_step2_def1(state, seat_i, choice, check_legal=False)
            _maybe_prompt_mammifere_duel(state, seat_i, choice, "2.1")
            _maybe_prompt_oiseau_vigie(state, seat_i, "2.1")
            return

        if tag == "APPLY_DEF2_INIT":
            _, seat_raw = state._continuation.pop(0)
            seat_i = int(seat_raw)
            apply_step2_def2(state, seat_i, choice, check_legal=False)
            if isinstance(choice, tuple) and len(choice) == 2 and choice[0] in (
                "POSER_DEFINITIF",
                "POSER_REFLEXION",
            ):
                _maybe_prompt_mammifere_duel(state, seat_i, choice[1], "2.2")
            _maybe_prompt_oiseau_vigie(state, seat_i, "2.2")
            return

        if tag == "STEP2_REV_QUEUE":
            _, seats_tuple, cursor = top
            seat_i = int(seats_tuple[cursor])
            moved = apply_step2_def2(state, seat_i, choice, check_legal=False)
            if moved:
                p_idx, _ = state.get_step2_pass_state()
                state.set_step2_pass_state(p_idx, True)
            state._continuation[0] = ("STEP2_REV_QUEUE", seats_tuple, cursor + 1)
            if isinstance(choice, tuple) and len(choice) == 2 and choice[0] in (
                "DEPLACER_REFLEXION",
                "DEPLACER_DEFINITIF",
            ):
                _maybe_prompt_mammifere_duel(state, seat_i, choice[1], "2.2_rev")
            if moved:
                _maybe_prompt_oiseau_vigie(state, seat_i, "2.2_rev")
            return

        if tag == "APPLY_CONSTRUCT_ORDER":
            state._continuation.pop(0)
            if trk is not None and len(req.options) >= 2:
                trk.dil_ordre_constr_3_1 += 1
            push_continuation_sequence(state, (("CONSTRUCT_SLOT", int(choice)),))
            return

        if tag == "APPLY_GARDIEN_CASE_3_1":
            _, slot_idx, g_num = state._continuation.pop(0)
            if trk is not None and len(req.options) >= 2:
                trk.on_gardien_case_chosen(int(choice))
            _, nb = state.get_lisiere_tile_state(int(slot_idx))
            state.set_gardien_at_case(int(choice), int(g_num), tilted=False)
            state.set_lisiere_tile_state(int(slot_idx), LISIERE_CONSTRUCTED, nb)
            _record_phys_ops(state, 1)
            return

        if tag == "APPLY_LIBERATION_3_1":
            _, slot_idx = state._continuation.pop(0)
            _apply_builder_liberation(state, int(slot_idx), choice)
            return

        if tag == "APPLY_LIBERATION_DEPOT_3_1":
            _, s2_raw, d2_raw = state._continuation.pop(0)
            r2, p2 = choice
            state.place_defender_foret(int(s2_raw), int(d2_raw), int(r2), int(p2), FACE_DEFINITIF, couche=False)
            _record_phys_ops(state, 1)
            if trk is not None:
                trk.ok_liberation_batisseur_3j += 1
            return

        if tag == "APPLY_NID_PLACE_3_1":
            _, slot_idx, m_num = state._continuation.pop(0)
            rn, pn = choice
            _, nb = state.get_lisiere_tile_state(int(slot_idx))
            state.set_parcel_nid(int(rn), int(pn), int(m_num), False)
            state.set_lisiere_tile_state(int(slot_idx), LISIERE_CONSTRUCTED, nb)
            _record_phys_ops(state, 1)
            return

        if tag == "APPLY_SABOTAGE_CIBLE_3_2":
            state._continuation.pop(0)
            r_s, mt_s = choice
            _apply_sabotage_target_3_2(state, int(r_s), int(mt_s))
            return

        if tag == "APPLY_REPTILE_CROC_3_2":
            state._continuation.pop(0)
            r_c, p_c = choice
            prim_creation_entite(state, "CROC", ray=int(r_c), p=int(p_c))
            return

        if tag == "APPLY_CHOIX_CIBLE_REVE_3_2":
            _, r_idx, r_num, entries_tup, extra_tup = state._continuation.pop(0)
            chosen_seats = tuple(int(s) for s in choice)
            _resolve_defended_reve_3_2(
                state, int(r_idx), int(r_num), entries_tup, chosen_seats, extra_tup
            )
            return

        if tag == "APPLY_NID_4_2":
            state._continuation.pop(0)
            if trk is not None and len(req.options) >= 2:
                trk.dil_ordre_nid_4_2 += 1
            _resolve_nid_block(state, int(choice))
            return

        if tag == "APPLY_DEPLOIEMENT_NID_4_2":
            _, m_num_raw, rem_raw, m5_avail_raw = state._continuation.pop(0)
            m_num = int(m_num_raw)
            rem = int(rem_raw)
            m5_avail = int(m5_avail_raw)
            dst_kind = str(choice[0])
            if trk is not None and len(req.options) >= 2:
                trk.on_migration_decision(dst_kind)
            # Empiler la suite AVANT _apply_nid_deploy_choice_4_2 car M5 peut suspendre pour Altérer !
            used_m5 = False
            next_m5 = m5_avail
            if dst_kind == "BUG" and m_num == 5 and m5_avail:
                pos_info = state.get_nid_position(5)
                if pos_info is None or pos_info[1] != state.last_non_razed_parcel(pos_info[0]):
                    used_m5 = True
                    next_m5 = 0
            if rem > 1:
                push_continuation_sequence(
                    state, (("NID_DEPLOY_INSECT_4_2", m_num, rem - 1, next_m5),)
                )
            _apply_nid_deploy_choice_4_2(state, m_num, choice, bool(m5_avail))
            _ = used_m5
            return

        if tag == "APPLY_TACTIQUE_5_1":
            _, t_code = state._continuation.pop(0)
            if trk is not None and len(req.options) >= 2:
                trk.dil_ordre_att_5_1 += 1
            rm, mt = choice
            _resolve_tactique_5_1_machine(state, int(rm), int(mt), int(t_code))
            return

        if tag == "APPLY_RATISSAGE_5_2":
            state._continuation.pop(0)
            if trk is not None and len(req.options) >= 2:
                trk.dil_ordre_rat_5_2 += 1
            rm, mt = choice
            resolve_single_machine_attack(
                state, int(rm), int(mt), RATISSAGE_TACTIQUE_SPEC, is_ratissage=True
            )
            return

        if tag == "APPLY_PIEGE_ACCALMIE_5_2":
            _, ray_i = state._continuation.pop(0)
            prim_creation_entite(state, "PIEGE", ray=int(ray_i), p=int(choice), light_trigger=False)
            if trk is not None:
                trk.piege_accalmie_placed += 1
            return

        if tag == "APPLY_ENRACINEMENT_6_1":
            _, seat_r = state._continuation.pop(0)
            if choice != "PASSER":
                _apply_voluntary_rooting_6_1(state, int(seat_r), int(choice))
            return

        raise RuntimeError(f"Tag de continuation inconnu : {tag}")
    finally:
        if telemetry is not None:
            _set_active_telemetry(prev_trk)
