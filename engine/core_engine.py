"""Moteur déterministe d'exécution des Cœurs V9.0 (5 Étapes, 7 Tours) & V8.0/V8.1 préservés (100 % stdlib PyPy 3.11)."""

from __future__ import annotations

from collections.abc import Sequence
from itertools import combinations
from typing import Any

import engine.effects as _effects_loader  # noqa: F401
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    CAUSE_TOUR_8,
    DEC_EFFET_TUILE,
    HOOK_ECLOSION,
    HOOK_EFFECT_RESUME,
    HOOK_ICONE,
    HOOK_LOI_PASSIVE,
    HOOK_REVE_PT1,
    HOOK_REVE_PT2,
    HOOK_REVE_PT3,
    DecisionRequest,
    GameOver,
    dispatch_hook,
    get_tile_registration,
    verb_alterer,
    verb_etouffer,
    verb_glisser_reve,
    verb_pondre_k,
    verb_reculer,
    verb_semer_au_sac,
)
from engine.rng import SRC_DICE, roll_d6
from engine.state import (
    BONUS_DICE_ENTITY_ID,
    CAMPEMENT_CAP,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_NONE,
    CHAMAN_TAMBOUR,
    EARLY_CLOSURE_EVEIL,
    EARLY_CLOSURE_SOMMEIL,
    EARLY_CLOSURE_SOMMEIL_AND_EVEIL,
    FACE_DEFINITIF,
    FACE_REFLEXION,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RETIRED,
    MARKER_MACHINE_TOKEN,
    MARKER_PATRON_DIE,
    MARKER_PATRON_TOKEN,
    PEUPLE_DRAW_PRIORITY,
    PEUPLE_TO_ID,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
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
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    V9_TRIG_ENTRAIDE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_PARADE,
    V9_TRIG_TO_CASES,
    GameState,
    TactiqueSpec,
    bonus_draws_for_tour,
    col_advances_towards_heart,
    col_has_seuil_plus_one,
    is_saboteur_card,
    machine_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
    v9_gardien_trigger_of_tile,
    v9_tactic_advances_towards_heart,
    v9_tactic_has_seuil_plus_one,
)

__all__ = (
    "DEC_ACCALMIE_6_1",
    "DEC_CHOIX_CASE_GARDIEN",
    "DEC_CHOIX_CIBLE_REVE_3_2",
    "DEC_CHOIX_GARDIEN_DECLENCHEUR",
    "DEC_DEPLOIEMENT_NID_4_2",
    "DEC_ECLOSION_NID_4_3A",
    "DEC_EFFET_TUILE",
    "DEC_ENRACINEMENT_6_1",
    "DEC_ENVOUTEMENT_4_4",
    "DEC_HARCELEMENT_4_3B",
    "DEC_HUMAIN_CHAMAN_2_1",
    "DEC_MAMMIFERE_DUEL_2",
    "DEC_OISEAU_CHOIX_DE_1_3",
    "DEC_OISEAU_CHOIX_DE_4_1",
    "DEC_OISEAU_VIGIE_1_3",
    "DEC_OISEAU_VIGIE_2",
    "DEC_OISEAU_VIGIE_RAYON_RASE",
    "DEC_ORDRE_CONSTRUCTION_3_1",
    "DEC_ORDRE_NID_4_2",
    "DEC_ORDRE_NID_4_3A",
    "DEC_PATRON_DEMONTAGE_5_8",
    "DEC_PLACEMENT_NID_3_1",
    "DEC_POSE_DEFENSEUR_1",
    "DEC_POSE_DEFENSEUR_2",
    "DEC_REVE_ETOUFFER_4_4",
    "DEC_REVE_INHALATION_4_4",
    "DEC_REVISION_DEFENSEUR_2",
    "DEC_SABOTAGE_CIBLE_3_2",
    "DEC_SABOTAGE_CIBLE_4_2",
    "DEC_SETUP_ALTERATION_FONDATRICE",
    "DEC_SETUP_CROC_FONDATEUR",
    "DEC_SETUP_ESSAIM_FONDATEUR",
    "advance_step2_to_2_2",
    "apply_choice",
    "apply_mammifere_duel_choice",
    "apply_repousse_finale",
    "apply_step2_def1",
    "apply_step2_def2",
    "apply_step2_revision",
    "compute_attack_target_and_seuil",
    "compute_parade_seuil",
    "finish_step2_to_3_1",
    "get_edited_game_over",
    "is_tile_placeable",
    "list_accalmie_options",
    "list_duel_options_for_m",
    "list_legal_targets",
    "list_nid_placement_parcels",
    "resolve_single_machine_attack",
    "step_until_decision",
)

# Constantes de décision V8 / V9
DEC_SETUP_CROC_FONDATEUR: str = "SETUP_CROC_FONDATEUR"
DEC_SETUP_ALTERATION_FONDATRICE: str = "SETUP_ALTERATION_FONDATRICE"
DEC_SETUP_ESSAIM_FONDATEUR: str = "SETUP_ESSAIM_FONDATEUR"
DEC_OISEAU_VIGIE_1_3: str = "OISEAU_VIGIE_1_3"
DEC_OISEAU_VIGIE_RAYON_RASE: str = "OISEAU_VIGIE_RAYON_RASE"
DEC_HUMAIN_CHAMAN_2_1: str = "HUMAIN_CHAMAN_2_1"
DEC_POSE_DEFENSEUR_1: str = "POSE_DEFENSEUR_1"
DEC_POSE_DEFENSEUR_2: str = "POSE_DEFENSEUR_2"
DEC_REVISION_DEFENSEUR_2: str = "REVISION_DEFENSEUR_2"
DEC_MAMMIFERE_DUEL_2: str = "MAMMIFERE_DUEL_2"
DEC_ORDRE_CONSTRUCTION_3_1: str = "ORDRE_CONSTRUCTION_3_1"
DEC_CHOIX_CASE_GARDIEN: str = "CHOIX_CASE_GARDIEN"
DEC_PLACEMENT_NID_3_1: str = "PLACEMENT_NID_3_1"
DEC_OISEAU_CHOIX_DE_4_1: str = "OISEAU_CHOIX_DE_4_1"
DEC_SABOTAGE_CIBLE_4_2: str = "SABOTAGE_CIBLE_4_2"
DEC_ORDRE_NID_4_3A: str = "ORDRE_NID_4_3A"
DEC_ECLOSION_NID_4_3A: str = "ECLOSION_NID_4_3A"
DEC_HARCELEMENT_4_3B: str = "HARCELEMENT_4_3B"
DEC_REVE_ETOUFFER_4_4: str = "REVE_ETOUFFER_4_4"
DEC_ENVOUTEMENT_4_4: str = "ENVOUTEMENT_4_4"
DEC_REVE_INHALATION_4_4: str = "REVE_INHALATION_4_4"
DEC_PATRON_DEMONTAGE_5_8: str = "PATRON_DEMONTAGE_5_8"
DEC_ACCALMIE_6_1: str = "ACCALMIE_6_1"
DEC_CHOIX_GARDIEN_DECLENCHEUR: str = "CHOIX_GARDIEN_DECLENCHEUR"

# Alias rétro-compatibles
DEC_OISEAU_VIGIE_2: str = DEC_OISEAU_VIGIE_1_3
DEC_OISEAU_CHOIX_DE_1_3: str = DEC_OISEAU_CHOIX_DE_4_1
DEC_SABOTAGE_CIBLE_3_2: str = DEC_SABOTAGE_CIBLE_4_2
DEC_ORDRE_NID_4_2: str = DEC_ORDRE_NID_4_3A
DEC_DEPLOIEMENT_NID_4_2: str = DEC_ECLOSION_NID_4_3A
DEC_CHOIX_CIBLE_REVE_3_2: str = DEC_REVE_ETOUFFER_4_4
DEC_ENRACINEMENT_6_1: str = DEC_ACCALMIE_6_1

_CAUSE_CODE_TO_STR: dict[int, str] = {
    EARLY_CLOSURE_SOMMEIL: CAUSE_SOMMEIL_PATRON,
    EARLY_CLOSURE_EVEIL: CAUSE_EVEIL_FORET,
    EARLY_CLOSURE_SOMMEIL_AND_EVEIL: CAUSE_SOMMEIL_AND_EVEIL,
}


def _phys_ops(
    state: GameState, telemetry: Any | None, count: int, *, insect_ops: int = 0
) -> None:
    if telemetry is not None:
        if count > 0:
            telemetry.record_physical_ops(state, count)
        if insect_ops > 0 and hasattr(telemetry, "record_insect_ops"):
            telemetry.record_insect_ops(state, insect_ops)


def _push_seq(state: GameState, items: Sequence[tuple[Any, ...]]) -> None:
    for item in reversed(items):
        state._continuation.append(item)


def _ordered_seats_m_to_o(state: GameState) -> list[int]:
    return sorted(
        range(state.cfg.n_players),
        key=lambda s: PEUPLE_DRAW_PRIORITY[state.cfg.peuples[s]],
    )


def _frontier_rays_of_slot(slot_idx: int, n_players: int) -> tuple[int, int]:
    edge_idx = slot_idx // 2
    r_left = edge_idx
    r_right = (edge_idx + 1) % n_players
    if slot_idx % 2 == 0:
        return (r_left, r_right)
    return (r_right, r_left)


def list_nid_placement_parcels(state: GameState, slot_idx: int) -> tuple[tuple[int, int], ...]:
    """Parcelles survivantes sans machine ni autre Nid sur les 2 rayons de la frontière du Nid (§ 6.1)."""
    if not state.cfg.has_insectes_peuple:
        return ()
    r_orig, r_vois = _frontier_rays_of_slot(slot_idx, state.cfg.n_players)
    out: list[tuple[int, int]] = []
    for r in (r_orig, r_vois):
        for p in range(1, state.cfg.p_max + 1):
            if state.is_route_forestiere(r, p):
                continue
            if state.get_parcel_nid(r, p)[0] != 0:
                continue
            if state.machines_on_parcel(r, p):
                continue
            out.append((r, p))
    return tuple(out)


def _guardian_allowed_cases(state: GameState, tile_id: str) -> tuple[int, ...]:
    if state.cfg.is_v90:
        return V9_TRIG_TO_CASES[v9_gardien_trigger_of_tile(tile_id)]
    return GARDIEN_ALLOWED_ICONS[tile_id]


def _rightmost_free_reve_column(state: GameState) -> int | None:
    if state.cfg.is_v81_or_v90:
        return TRACK_LEN if state.get_reve_num_at_col(TRACK_LEN) == 0 else None
    min_col = 4 if state.cfg.v81_reve_entry_cols_4_6 else 1
    for c in range(TRACK_LEN, min_col - 1, -1):
        if state.get_reve_num_at_col(c) == 0:
            return c
    return None


def is_tile_placeable(state: GameState, slot_idx: int) -> bool:
    """Vrai si la tuile Recto `slot_idx` dispose d'un emplacement d'accueil libre (§ 1.2 & § 6.1)."""
    st, _cnt = state.get_lisiere_tile_state(slot_idx)
    if st != LISIERE_UNCONSTRUCTED:
        return False
    tid = state.cfg.lisiere_slots[slot_idx]
    fam, _gov, _num = SYNERGY_META[tid]
    if fam == FAMILLE_GARDIEN:
        if state.cfg.nb_animaux_sauvages <= 0:
            return False
        for ic in _guardian_allowed_cases(state, tid):
            if state.get_gardien_at_case(ic)[0] == 0:
                return True
        return False
    if fam == FAMILLE_REVE:
        if state.cfg.nb_peuples_oniriques <= 0:
            return False
        return _rightmost_free_reve_column(state) is not None
    if fam == FAMILLE_CROISSANCE:
        if not state.cfg.has_insectes_peuple:
            return False
        return len(list_nid_placement_parcels(state, slot_idx)) > 0
    return False


def _own_frontier_slots(seat: int, n_players: int) -> tuple[int, ...]:
    left_edge = (seat - 1) % n_players
    right_edge = seat
    return (left_edge * 2, left_edge * 2 + 1, right_edge * 2, right_edge * 2 + 1)


def list_legal_targets(
    state: GameState,
    seat: int,
    *,
    is_first_defender: bool,
    exclude_own_def2: bool = False,
) -> tuple[tuple[Any, ...], ...]:
    """Énumère toutes les cibles légales pour la 1re ou la 2e vague (§ 8.2 V8 / § 8.3 V9)."""
    n = state.cfg.n_players
    peuple = state.cfg.peuples[seat]
    universal = (not is_first_defender) or (state.cfg.accessories_enabled and peuple == "H")

    # Si exclude_own_def2=True (révision 2.2 V8), calculer l'occupation hors Def2 actuel de `seat`
    own_def2_raw = state.get_player_def_loc_raw(seat, 1) if exclude_own_def2 else 0

    targets: list[tuple[Any, ...]] = []

    # 1. Parcelles survivantes de forêt
    if universal or state.is_ray_razed(seat):
        allowed_rays = tuple(range(n))
    else:
        rays_acc = [seat]
        if (
            state.cfg.accessories_enabled
            and not state.cfg.probe_no_ralliement
            and state.vigie_ray is not None
            and state.vigie_ray != seat
        ):
            rays_acc.append(state.vigie_ray)
        allowed_rays = tuple(rays_acc)

    for r in allowed_rays:
        for p in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(r, p):
                targets.append(("FORET", r, p))

    # 2. Tuiles Recto non construites à accueil disponible (< 2 Défenseurs)
    if state.cfg.lisiere_slots:
        if universal:
            cand_slots = tuple(range(len(state.cfg.lisiere_slots)))
        else:
            s_list = list(_own_frontier_slots(seat, n))
            if (
                (state.cfg.is_v90 or state.cfg.v81_vigie_opens_frontiers)
                and state.cfg.accessories_enabled
                and not state.cfg.probe_no_ralliement
                and state.vigie_ray is not None
            ):
                for vs in _own_frontier_slots(state.vigie_ray, n):
                    if vs not in s_list:
                        s_list.append(vs)
            cand_slots = tuple(s_list)

        for slot_idx in cand_slots:
            if not is_tile_placeable(state, slot_idx):
                continue
            _st, cnt = state.get_lisiere_tile_state(slot_idx)
            eff_cnt = cnt - (1 if own_def2_raw == (31 + slot_idx) else 0)
            if eff_cnt < 2:
                targets.append(("LISIERE", slot_idx))

    # 3. Rêves actifs sur La fumée du cigare (plafond universel 2 places en V8.1/V9.0 § 5.1)
    if state.cfg.nb_peuples_oniriques >= 1:
        for c in range(1, TRACK_LEN + 1):
            if state.get_reve_num_at_col(c) > 0:
                if state.cfg.is_v81_or_v90:
                    occ_r = len(state.list_defenders_on_reve_case(c)) - (
                        1 if own_def2_raw == (42 + c) else 0
                    )
                    if occ_r >= 2:
                        continue
                targets.append(("REVE", c))

    # 4. Le Campement (>= 1 Sabotage et < 2 Défenseurs ; absent en V9.0)
    if (not state.cfg.is_v90) and state.campement_sabotage_stock >= 1:
        occ = state.count_depot_defenders() - (1 if own_def2_raw == 49 else 0)
        if occ < CAMPEMENT_CAP:
            targets.append(("DEPOT",))

    return tuple(targets)


def list_duel_options_for_m(state: GameState, seat_m: int) -> tuple[tuple[Any, ...], ...]:
    """Options légales du Duel mono-face pour M à l'Étape 2 (§ 7.1)."""
    if not state.cfg.accessories_enabled or state.cfg.peuples[seat_m] != "M":
        return ()
    cur_duel = state.get_duel_parcel()
    parcels: list[tuple[int, int]] = []
    for d_idx in (0, 1):
        kind, r, p = state.decode_def_loc(state.get_player_def_loc_raw(seat_m, d_idx))
        if kind == "FORET" and (r, p) not in parcels:
            parcels.append((r, p))
    if not parcels:
        return ()
    opts: list[tuple[Any, ...]] = [("PASSER",)]
    for r, p in parcels:
        if cur_duel != (r, p):
            opts.append(("POSER_DUEL", r, p))
    return tuple(opts) if len(opts) > 1 else ()


# =========================================================================
# Mutateurs atomiques de l'Étape 2 (partagés entre boucle séquentielle et Ticks)
# =========================================================================


def _place_defender_on_target(
    state: GameState,
    seat: int,
    def_idx: int,
    target: tuple[Any, ...],
    face: int,
    *,
    is_wave1: bool | None = None,
    telemetry: Any | None = None,
) -> None:
    kind = target[0]
    if kind == "PASSER_IMPASSE":
        return
    wave1 = (state.step == STEP_2_1_DEF1) if (state.cfg.is_v90 and is_wave1 is None) else (
        is_wave1 if is_wave1 is not None else (def_idx == 0)
    )
    if kind == "FORET":
        r, p = int(target[1]), int(target[2])
        if wave1 and r != seat:
            # Invariant Ralliement (§ 12)
            peuple = state.cfg.peuples[seat]
            if peuple != "H" and not state.is_ray_razed(seat):
                assert (
                    state.cfg.accessories_enabled
                    and not state.cfg.probe_no_ralliement
                    and state.vigie_ray == r
                ), f"Violation Ralliement 2.1 : siège {seat} ({peuple}) hors Vigie ({state.vigie_ray})"
                if telemetry is not None and hasattr(telemetry, "on_ralliement_def1"):
                    telemetry.on_ralliement_def1(state, seat, r, p)
        state.place_defender_foret(seat, def_idx, r, p, face)
        _phys_ops(state, telemetry, 1)
    elif kind == "LISIERE":
        state.place_defender_lisiere_tile(seat, def_idx, int(target[1]), face)
        _phys_ops(state, telemetry, 1)
    elif kind == "REVE":
        state.place_defender_reve(seat, def_idx, int(target[1]), face)
        _phys_ops(state, telemetry, 1)
    elif kind == "DEPOT":
        state.place_defender_depot(seat, def_idx, face)
        _phys_ops(state, telemetry, 1)
    else:
        raise ValueError(f"Cible Défenseur inconnue : {target!r}")

    if telemetry is not None and hasattr(telemetry, "on_defender_placed"):
        telemetry.on_defender_placed(state, seat, def_idx, target)


def apply_step2_def1(
    state: GameState,
    seat: int,
    target: tuple[Any, ...],
    *,
    telemetry: Any | None = None,
) -> None:
    if state.cfg.is_v90:
        d_idx = state.next_hand_defender_idx(seat)
        if d_idx is None:
            return
        _place_defender_on_target(
            state, seat, d_idx, target, FACE_DEFINITIF, is_wave1=True, telemetry=telemetry
        )
        return
    _place_defender_on_target(
        state, seat, 0, target, FACE_DEFINITIF, is_wave1=True, telemetry=telemetry
    )


def apply_step2_def2(
    state: GameState,
    seat: int,
    choice: tuple[Any, ...],
    *,
    telemetry: Any | None = None,
) -> None:
    if choice[0] == "PASSER_IMPASSE":
        return
    if state.cfg.is_v90:
        d_idx = state.next_hand_defender_idx(seat)
        if d_idx is None:
            return
        target = choice[1] if choice[0] in ("POSER_DEFINITIF", "POSER_REFLEXION") else choice
        _place_defender_on_target(
            state, seat, d_idx, target, FACE_DEFINITIF, is_wave1=False, telemetry=telemetry
        )
        return
    target = choice[1] if choice[0] == "POSER_REFLEXION" else choice
    _place_defender_on_target(
        state, seat, 1, target, FACE_REFLEXION, is_wave1=False, telemetry=telemetry
    )


def apply_step2_revision(
    state: GameState,
    seat: int,
    choice: tuple[Any, ...],
    *,
    telemetry: Any | None = None,
) -> None:
    act = choice[0]
    if act == "GARDER_REFLEXION":
        return
    if act == "VERROUILLER_DEFINITIF":
        if not state.is_player_def2_definitif(seat):
            state.flip_defender2_to_definitif_in_place(seat)
            _phys_ops(state, telemetry, 1)
        return
    if act == "DEPLACER_REFLEXION":
        _place_defender_on_target(state, seat, 1, choice[1], FACE_REFLEXION, telemetry=telemetry)
        return
    if act == "DEPLACER_DEFINITIF":
        _place_defender_on_target(state, seat, 1, choice[1], FACE_DEFINITIF, telemetry=telemetry)
        return
    raise ValueError(f"Choix révision 2.2 inconnu : {choice!r}")


def apply_mammifere_duel_choice(
    state: GameState,
    seat_m: int,
    choice: tuple[Any, ...],
    *,
    telemetry: Any | None = None,
) -> None:
    _ = seat_m
    if not choice or choice[0] == "PASSER":
        return
    if choice[0] in ("POSER_DUEL", "POSER_DUEL_DEFI"):
        r, p = int(choice[1]), int(choice[2])
        if state.get_duel_parcel() != (r, p):
            state.set_duel_parcel(r, p)
            _phys_ops(state, telemetry, 1)
        return
    raise ValueError(f"Choix Duel inconnu : {choice!r}")


def advance_step2_to_2_2(state: GameState) -> None:
    state.step = STEP_2_2_DEF2
    state.set_step2_pass_state(0)


def finish_step2_to_3_1(state: GameState, *, telemetry: Any | None = None) -> None:
    if not state.cfg.is_v90:
        flipped = 0
        for s in range(state.cfg.n_players):
            if state.get_player_def_loc_raw(s, 1) != 0 and not state.is_player_def2_definitif(s):
                state.flip_defender2_to_definitif_in_place(s)
                flipped += 1
        if flipped > 0:
            _phys_ops(state, telemetry, flipped)
    state.step2_locked = True
    state.step = STEP_3_1_CONSTRUCT


# =========================================================================
# Allumage sur La Piste des Gardiens (V8 : 6 icônes ; V9 : 3 déclencheurs)
# =========================================================================


def _schedule_light_icon(
    state: GameState,
    icon_code: int,
    *,
    event_ctx: dict[str, Any] | None = None,
    telemetry: Any | None = None,
) -> None:
    """Empile en tête de continuation l'allumage immédiat d'une icône V8 (si A >= 1)."""
    if state.cfg.nb_animaux_sauvages <= 0 or icon_code <= 0:
        return
    state.light_trigger(icon_code)
    if telemetry is not None and hasattr(telemetry, "on_icon_lit"):
        telemetry.on_icon_lit(state, icon_code)
    g_num, tilted = state.get_gardien_at_case(icon_code)
    if g_num > 0 and not tilted:
        slot_id = f"G{g_num}"
        ctx = dict(event_ctx) if event_ctx is not None else {}
        ctx["slot_id"] = slot_id
        ctx["icon_code"] = icon_code
        state._continuation.append(("FINISH_GARDIEN_TILT", icon_code, slot_id))
        state._continuation.append(("RUN_GARDIEN_WINDOW", icon_code, slot_id, ctx))


def _schedule_gardien_tilt_case_v9(
    state: GameState,
    case_1_6: int,
    g_num: int,
    v9_trig: int,
    event_ctx: dict[str, Any] | None,
    telemetry: Any | None,
) -> None:
    slot_id = f"G{g_num}"
    ctx = dict(event_ctx) if event_ctx is not None else {}
    ctx["slot_id"] = slot_id
    ctx["icon_code"] = case_1_6
    ctx["v9_trigger"] = v9_trig
    if telemetry is not None and hasattr(telemetry, "on_v9_gardien_tilted"):
        telemetry.on_v9_gardien_tilted(state, v9_trig, case_1_6, slot_id)
    state._continuation.append(("FINISH_GARDIEN_TILT", case_1_6, slot_id))
    state._continuation.append(("RUN_GARDIEN_WINDOW", case_1_6, slot_id, ctx))


def _schedule_light_v9_trigger(
    state: GameState,
    v9_trig: int,
    *,
    event_ctx: dict[str, Any] | None = None,
    telemetry: Any | None = None,
) -> None:
    """Empile en tête de continuation l'allumage V9 d'un déclencheur (1 allumage = max 1 Gardien droit)."""
    if state.cfg.nb_animaux_sauvages <= 0 or v9_trig not in V9_TRIG_TO_CASES:
        return
    state.light_trigger(v9_trig)
    if telemetry is not None:
        if hasattr(telemetry, "on_v9_trigger_lit"):
            telemetry.on_v9_trigger_lit(state, v9_trig, event_ctx=event_ctx)
        if hasattr(telemetry, "on_icon_lit"):
            telemetry.on_icon_lit(state, v9_trig)

    c1, c2 = V9_TRIG_TO_CASES[v9_trig]
    uprights: list[tuple[int, int, str]] = []
    for c in (c1, c2):
        g_num, tilted = state.get_gardien_at_case(c)
        if g_num > 0 and not tilted:
            gov = SYNERGY_META[f"G{g_num}"][1]
            uprights.append((c, g_num, gov))
    if not uprights:
        return
    if len(uprights) == 1:
        c, g_num, _gov = uprights[0]
        _schedule_gardien_tilt_case_v9(state, c, g_num, v9_trig, event_ctx, telemetry)
        return

    (_c0, _g0, gov0), (_c1, _g1, gov1) = uprights[0], uprights[1]
    if gov0 != gov1:
        c, g_num, _gov = min(uprights, key=lambda item: PEUPLE_DRAW_PRIORITY[item[2]])
        _schedule_gardien_tilt_case_v9(state, c, g_num, v9_trig, event_ctx, telemetry)
        return

    gov_seat = state.cfg.seat_of_peuple(gov0)
    assert gov_seat is not None
    req_g = DecisionRequest(
        decideur=gov_seat,
        decision_type=DEC_CHOIX_GARDIEN_DECLENCHEUR,
        options=(uprights[0][0], uprights[1][0]),
        context={"tour": state.tour, "v9_trigger": v9_trig, "peuple": gov0},
    )
    _push_seq(
        state,
        (
            ("WAIT_DECISION", req_g),
            ("APPLY_V9_CHOIX_GARDIEN_DECLENCHEUR", v9_trig, dict(event_ctx or {})),
        ),
    )


# =========================================================================
# Calcul de cible, Seuil et Fiche de Frappe en 9 points (§ 4 & § 8.5)
# =========================================================================


def compute_attack_target_and_seuil(
    state: GameState,
    m_ray: int,
    m_type: int,
    col_1_6: int,
) -> tuple[int, int, int, bool, bool, str]:
    """Calcule `(target_ray, target_p, seuil, started_on_own_dr, target_is_dr, mode_cible)`.

    `mode_cible` in `{"SUR_PLACE", "DEVANT", "DERRIERE", "DEBORDEMENT_HORAIRE", "DEBORDEMENT_ANTIHORAIRE",
    "RABATTEMENT_SUR_PLACE", "MARCHE_ARRIERE_DERRIERE", "MARCHE_ARRIERE_SUR_PLACE"}`.
    """
    m_pos, st, _ = state.get_machine_pos_status(m_ray, m_type)
    assert st != MACHINE_STATUS_RETIRED and m_pos >= 1
    dr_own = state.dernier_rempart_of_ray(m_ray)
    assert dr_own is not None, "Machine active sur rayon rasé interdite"
    started_on_own_dr = m_pos == dr_own

    if state.cfg.is_v90:
        if state.has_machine_alteration(m_ray, m_type):
            prev_p = state.next_non_razed_towards_border(m_ray, m_pos)
            if prev_p is not None:
                t_ray, t_p, mode_c = m_ray, prev_p, "MARCHE_ARRIERE_DERRIERE"
            else:
                t_ray, t_p, mode_c = m_ray, m_pos, "MARCHE_ARRIERE_SUR_PLACE"
            seuil = state.cfg.seuil_base_parcel(t_p)
            target_is_dr = state.is_dernier_rempart(t_ray, t_p)
            return (t_ray, t_p, seuil, started_on_own_dr, target_is_dr, mode_c)

        tac = state.v9_active_col_tactic(col_1_6)
        if tac in ("ENFONCEMENT", "PILONNAGE"):
            t_ray, t_p, mode_c = m_ray, m_pos, "SUR_PLACE"
        elif tac == "INCURSION":
            if not started_on_own_dr:
                nxt = state.next_non_razed_towards_heart(m_ray, m_pos)
                assert nxt is not None
                t_ray, t_p, mode_c = m_ray, nxt, "DEVANT"
            else:
                t_ray, t_p, mode_c = m_ray, m_pos, "RABATTEMENT_SUR_PLACE"
        elif tac == "REVERS":
            prev_p = state.next_non_razed_towards_border(m_ray, m_pos)
            if prev_p is not None:
                t_ray, t_p, mode_c = m_ray, prev_p, "DERRIERE"
            else:
                t_ray, t_p, mode_c = m_ray, m_pos, "RABATTEMENT_SUR_PLACE"
        else:
            raise ValueError(f"Tactique V9 inconnue : {tac}")
        seuil = state.cfg.seuil_base_parcel(t_p) + (1 if v9_tactic_has_seuil_plus_one(tac) else 0)
        target_is_dr = state.is_dernier_rempart(t_ray, t_p)
        return (t_ray, t_p, seuil, started_on_own_dr, target_is_dr, mode_c)

    if state.cfg.is_v81 and state.has_machine_alteration(m_ray, m_type):
        prev_p = state.next_non_razed_towards_border(m_ray, m_pos)
        if prev_p is not None:
            t_ray, t_p, mode_c = m_ray, prev_p, "MARCHE_ARRIERE_DERRIERE"
        else:
            t_ray, t_p, mode_c = m_ray, m_pos, "MARCHE_ARRIERE_SUR_PLACE"
        seuil = state.cfg.seuil_base_parcel(t_p)
        target_is_dr = state.is_dernier_rempart(t_ray, t_p)
        return (t_ray, t_p, seuil, started_on_own_dr, target_is_dr, mode_c)

    if col_1_6 in (1, 4, 6):
        t_ray, t_p, mode_c = m_ray, m_pos, "SUR_PLACE"
    elif col_1_6 == 3:
        prev_p = state.next_non_razed_towards_border(m_ray, m_pos)
        if prev_p is not None:
            t_ray, t_p, mode_c = m_ray, prev_p, "DERRIERE"
        else:
            t_ray, t_p, mode_c = m_ray, m_pos, "RABATTEMENT_SUR_PLACE"
    elif col_1_6 == 2:
        if not started_on_own_dr:
            nxt = state.next_non_razed_towards_heart(m_ray, m_pos)
            assert nxt is not None
            t_ray, t_p, mode_c = m_ray, nxt, "DEVANT"
        else:
            neigh = (m_ray + 1) % state.cfg.n_players
            dr_n = state.dernier_rempart_of_ray(neigh)
            if dr_n is not None:
                t_ray, t_p, mode_c = neigh, dr_n, "DEBORDEMENT_HORAIRE"
            else:
                t_ray, t_p, mode_c = m_ray, m_pos, "RABATTEMENT_SUR_PLACE"
    elif col_1_6 == 5:
        if not started_on_own_dr:
            nxt = state.next_non_razed_towards_heart(m_ray, m_pos)
            assert nxt is not None
            t_ray, t_p, mode_c = m_ray, nxt, "DEVANT"
        else:
            neigh = (m_ray - 1) % state.cfg.n_players
            dr_n = state.dernier_rempart_of_ray(neigh)
            if dr_n is not None:
                t_ray, t_p, mode_c = neigh, dr_n, "DEBORDEMENT_ANTIHORAIRE"
            else:
                t_ray, t_p, mode_c = m_ray, m_pos, "RABATTEMENT_SUR_PLACE"
    else:
        raise ValueError(f"Colonne invalide : {col_1_6}")

    seuil = state.cfg.seuil_base_parcel(t_p) + (1 if col_has_seuil_plus_one(col_1_6) else 0)
    target_is_dr = state.is_dernier_rempart(t_ray, t_p)
    return (t_ray, t_p, seuil, started_on_own_dr, target_is_dr, mode_c)


def compute_parade_seuil(
    state: GameState,
    _ray: int,
    _m_type: int,
    target_p: int,
    tactique: TactiqueSpec,
    *,
    cible_type: str = "SUR_PLACE",
    is_ratissage: bool = False,
) -> int:
    _ = (cible_type, is_ratissage)
    return state.cfg.seuil_base_parcel(target_p) + tactique.mod_seuil


def _will_attacker_advance_point_6(
    state: GameState,
    m_ray: int,
    m_pos: int,
    col_1_6: int,
    started_on_own_dr: bool,
    no_advance_law: bool,
) -> bool:
    """Vérifie si l'attaquant en (m_ray, m_pos) avancera effectivement au point 6 (§ 3.2 & § 8.5.5)."""
    if state.cfg.is_v90:
        adv = v9_tactic_advances_towards_heart(state.v9_active_col_tactic(col_1_6))
        if not adv or started_on_own_dr or no_advance_law:
            return False
        dst_p = state.next_non_razed_towards_heart(m_ray, m_pos)
        if dst_p is None:
            return False
        duel = state.get_duel_parcel()
        return not (duel is not None and duel == (m_ray, dst_p))
    if not col_advances_towards_heart(col_1_6) or started_on_own_dr or no_advance_law:
        return False
    dst_p = state.next_non_razed_towards_heart(m_ray, m_pos)
    if dst_p is None:
        return False
    duel = state.get_duel_parcel()
    if duel is not None:
        if duel == (m_ray, m_pos) and not state.cfg.probe_duel_entry_only:
            return False
        if duel == (m_ray, dst_p):
            return False
    return True


def _convert_parcel_to_route(
    state: GameState,
    r: int,
    p: int,
    *,
    attacker_advancing: tuple[int, int] | None,
    patron_will_return_in_pt8: bool = False,
    telemetry: Any | None = None,
) -> bool:
    """Convertit (r, p) tombée à 0 Arbre et 0 Souche en Route Forestière (§ 3.2).

    Retourne True si la Vigie se dressait devant `r` tout juste intégralement rasé et doit être déplacée.
    """
    ops = 0
    ins_ops = 0

    # 1. Nid éventuel -> frontière face Recto
    nid_num, _ = state.get_parcel_nid(r, p)
    if nid_num > 0:
        slot_idx = state.find_lisiere_slot_by_tile_id(f"M{nid_num}")
        state.set_parcel_nid(r, p, 0, False)
        if slot_idx is not None:
            state.set_lisiere_tile_state(slot_idx, LISIERE_UNCONSTRUCTED, 0)
        ops += 1

    # 2. Défenseurs -> main
    for s, d_idx in list(state.list_defenders_on_parcel(r, p)):
        state.remove_player_defender(s, d_idx)
        ops += 1

    # 3. Piège, Croc, Duel, Insectes -> réserves respectives
    if state.get_parcel_personal_trap(r, p) == 1:
        state.set_parcel_piege(r, p, PIEGE_AUCUN)
        ops += 1
    if state.get_croc_parcel() == (r, p):
        state.clear_croc()
        ops += 1
    if state.get_duel_parcel() == (r, p):
        state.clear_duel()
        ops += 1
    ins_here = state.get_parcel_insectes(r, p)
    if ins_here > 0:
        state.set_parcel_insectes(r, p, 0)
        state.essaim_reserve += ins_here
        ops += ins_here
        ins_ops += ins_here

    # 4. Rayon intégralement rasé ou repli des machines présentes
    need_vigie_reloc = False
    if state.is_ray_razed(r):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            _pos, st, _ = state.get_machine_pos_status(r, mt)
            if st != MACHINE_STATUS_RETIRED:
                if state.has_machine_alteration(r, mt):
                    state.set_machine_alteration(r, mt, False)
                    state.alteration_reserve += 1
                    ops += 1
                if state.cfg.is_v90:
                    if state.get_machine_engaged_col(r, mt) != 0:
                        if state.release_machine_marker_code(r, mt) != CARD_NONE:
                            state.mark_machine_token_boxed(r, mt)
                        ops += 1
                else:
                    if state.get_machine_engaged_col(r, mt) != 0:
                        state.release_machine_marker_to_discard(r, mt)
                        ops += 1
                state.set_machine_pos_status(r, mt, 0, MACHINE_STATUS_RETIRED)
                ops += 1
        if state.patron_figurine_ray == r:
            if state.cfg.is_v90:
                if not patron_will_return_in_pt8:
                    state.clear_patron_figurine()
                    state.return_cards_directly_to_bag((CARD_PATRON,))
                    ops += 1
            else:
                # Rayon désormais rasé : retirer la figurine devant le paravent
                state.move_patron_figurine_to_screen(r)
                ops += 1
        if state.vigie_ray == r:
            surviving = [ry for ry in range(state.cfg.n_players) if not state.is_ray_razed(ry)]
            if not surviving:
                state.set_vigie_ray(None)
            elif len(surviving) == 1:
                state.set_vigie_ray(surviving[0])
                ops += 1
            else:
                need_vigie_reloc = True
    else:
        retreat_p = state.next_non_razed_towards_border(r, p)
        if retreat_p is None:
            retreat_p = state.next_non_razed_towards_heart(r, p)
        assert retreat_p is not None
        for mt in state.machines_on_parcel(r, p):
            if attacker_advancing == (r, mt):
                continue
            state.set_machine_pos_status(r, mt, retreat_p, MACHINE_STATUS_NORMAL)
            ops += 1

    _phys_ops(state, telemetry, ops, insect_ops=ins_ops)
    return need_vigie_reloc


def _v9_post_strike_move(
    state: GameState,
    m_ray: int,
    m_type: int,
    col_1_6: int,
    t_ray: int,
    t_p: int,
    *,
    is_altered: bool,
    started_on_own_dr: bool,
    no_advance_law: bool,
    outcome: str,
    mode_c: str,
    telemetry: Any | None = None,
) -> None:
    """Exécute le point 5 post-frappe V9 (Marche arrière ou Enfoncement/Incursion avec Duel d'entrée seule)."""
    m_pos_cur, m_st_cur, _ = state.get_machine_pos_status(m_ray, m_type)
    if m_st_cur == MACHINE_STATUS_RETIRED:
        return
    if is_altered:
        recul_moved = verb_reculer(state, m_ray, m_type, telemetry=telemetry)
        if (not recul_moved) and state.is_route_forestiere(m_ray, m_pos_cur):
            fallback_h = state.next_non_razed_towards_heart(m_ray, m_pos_cur)
            if fallback_h is not None:
                state.set_machine_pos_status(m_ray, m_type, fallback_h, m_st_cur)
                _phys_ops(state, telemetry, 1)
        if state.has_machine_alteration(m_ray, m_type):
            state.set_machine_alteration(m_ray, m_type, False)
            state.alteration_reserve += 1
            _phys_ops(state, telemetry, 1)
        if telemetry is not None and hasattr(telemetry, "on_marche_arriere_resolved"):
            telemetry.on_marche_arriere_resolved(
                state,
                m_ray,
                m_type,
                col_1_6,
                t_ray,
                t_p,
                outcome=outcome,
                recul_moved=recul_moved,
                mode_cible=mode_c,
            )
    else:
        tac = state.v9_active_col_tactic(col_1_6)
        if (
            v9_tactic_advances_towards_heart(tac)
            and not started_on_own_dr
            and not no_advance_law
        ):
            dst_p = state.next_non_razed_towards_heart(m_ray, m_pos_cur)
            if dst_p is not None:
                duel = state.get_duel_parcel()
                if duel == (m_ray, dst_p):
                    consec = state.mark_machine_duel_blocked_this_turn(m_ray, m_type)
                    if telemetry is not None and hasattr(telemetry, "on_duel_block"):
                        telemetry.on_duel_block(
                            state, m_ray, m_type, kind="ENTER", consec_turns=consec
                        )
                else:
                    state.set_machine_pos_status(m_ray, m_type, dst_p, m_st_cur)
                    _phys_ops(state, telemetry, 1)

    # Garde-fou Route : si la machine reste posée sur une Route (ex. bloquée par le Duel), repli § 3.2
    pos_after, st_after, _ = state.get_machine_pos_status(m_ray, m_type)
    if st_after != MACHINE_STATUS_RETIRED and state.is_route_forestiere(m_ray, pos_after):
        retreat_p = state.next_non_razed_towards_border(m_ray, pos_after)
        if retreat_p is None:
            retreat_p = state.next_non_razed_towards_heart(m_ray, pos_after)
        if retreat_p is not None:
            state.set_machine_pos_status(m_ray, m_type, retreat_p, MACHINE_STATUS_NORMAL)
            _phys_ops(state, telemetry, 1)


def _resolve_single_machine_attack_v9(
    state: GameState,
    m_ray: int,
    m_type: int,
    col_1_6: int,
    *,
    telemetry: Any | None = None,
) -> DecisionRequest | None:
    """Exécute la Fiche de frappe V9 en 6 points (B2.1..B2.5 + Patron / Vigie)."""
    is_altered = state.has_machine_alteration(m_ray, m_type)
    no_advance_law = False
    r_num_col = state.get_reve_num_at_col(col_1_6)
    if r_num_col > 0 and state.cfg.mode >= 3:
        law_out = dispatch_hook(
            state,
            HOOK_LOI_PASSIVE,
            {"slot_id": f"R{r_num_col}", "col": col_1_6, "ray": m_ray, "m_type": m_type},
        )
        for item in law_out:
            if isinstance(item, dict) and item.get("no_advance"):
                no_advance_law = True

    _m_pos_now, m_st_now, _ = state.get_machine_pos_status(m_ray, m_type)
    if m_st_now == MACHINE_STATUS_RETIRED:
        return None

    # Point 1 : Cible et Seuil
    t_ray, t_p, seuil, started_on_own_dr, target_is_dr, mode_c = compute_attack_target_and_seuil(
        state, m_ray, m_type, col_1_6
    )
    a_before = state.get_parcel_arbres(t_ray, t_p)
    s_before = state.get_parcel_souches(t_ray, t_p)
    assert (a_before + s_before) >= 1, "Aucune frappe à blanc possible en V9"

    # Point 2 : Interception par un Piège (R)
    if state.get_parcel_piege(t_ray, t_p) == PIEGE_ACTIF:
        state.remove_r_trap_to_reserve(t_ray, t_p)
        _phys_ops(state, telemetry, 1)
        recul_moved = verb_reculer(state, m_ray, m_type, telemetry=telemetry)
        if is_altered:
            state.set_machine_alteration(m_ray, m_type, False)
            state.alteration_reserve += 1
            _phys_ops(state, telemetry, 1)
            if telemetry is not None and hasattr(telemetry, "on_marche_arriere_resolved"):
                telemetry.on_marche_arriere_resolved(
                    state,
                    m_ray,
                    m_type,
                    col_1_6,
                    t_ray,
                    t_p,
                    outcome="TRAP_R",
                    recul_moved=recul_moved,
                    mode_cible=mode_c,
                )
        if telemetry is not None:
            if hasattr(telemetry, "on_trap_parry"):
                telemetry.on_trap_parry(state, t_ray, t_p, was_croc=False)
            if hasattr(telemetry, "on_v9_r_trap_triggered"):
                telemetry.on_v9_r_trap_triggered(state, t_ray, t_p)
            if hasattr(telemetry, "on_machine_strike_resolved"):
                telemetry.on_machine_strike_resolved(
                    state,
                    m_ray,
                    m_type,
                    col_1_6,
                    t_ray,
                    t_p,
                    seuil=seuil,
                    outcome="TRAP_R",
                    mode_cible=mode_c,
                )
        state._continuation.append(("ATTACK_V9_FINISH", m_ray, m_type))
        state._continuation.append(
            (
                "V9_LIGHT_TRIGGER",
                V9_TRIG_FURTIVITE,
                {"source": "PIEGE_R", "m_ray": m_ray, "m_type": m_type, "target_ray": t_ray},
            )
        )
        return None

    # Point 3 : Balayage des Défenseurs & Parade classique
    defs_here = state.list_defenders_on_parcel(t_ray, t_p)
    def_peoples = {state.cfg.peuples[s] for s, _d in defs_here}
    n_defs = len(defs_here)
    n_ins = state.get_parcel_insectes(t_ray, t_p)
    swept = state.return_all_parcel_defenders_to_hand(t_ray, t_p)
    _phys_ops(state, telemetry, swept)

    if n_defs + n_ins >= seuil:
        ins_used = max(0, seuil - n_defs)
        if ins_used > 0:
            state.set_parcel_insectes(t_ray, t_p, n_ins - ins_used)
            state.essaim_reserve += ins_used
            _phys_ops(state, telemetry, ins_used, insect_ops=ins_used)
        _v9_post_strike_move(
            state,
            m_ray,
            m_type,
            col_1_6,
            t_ray,
            t_p,
            is_altered=is_altered,
            started_on_own_dr=started_on_own_dr,
            no_advance_law=no_advance_law,
            outcome="PARADE",
            mode_c=mode_c,
            telemetry=telemetry,
        )
        contrib_peoples = set(def_peoples)
        if ins_used > 0:
            contrib_peoples.add("I")
        is_entraide = len(contrib_peoples) >= 2
        if telemetry is not None:
            if hasattr(telemetry, "on_classical_parade"):
                telemetry.on_classical_parade(
                    state,
                    t_ray,
                    t_p,
                    seuil=seuil,
                    n_defs=n_defs,
                    n_ins=n_ins,
                    ins_used=ins_used,
                    newly_laid=0,
                )
            if hasattr(telemetry, "on_machine_strike_resolved"):
                telemetry.on_machine_strike_resolved(
                    state,
                    m_ray,
                    m_type,
                    col_1_6,
                    t_ray,
                    t_p,
                    seuil=seuil,
                    outcome="PARADE",
                    mode_cible=mode_c,
                )
        state._continuation.append(("ATTACK_V9_FINISH", m_ray, m_type))
        if is_entraide:
            state._continuation.append(
                (
                    "V9_LIGHT_TRIGGER",
                    V9_TRIG_ENTRAIDE,
                    {"source": "PARADE", "m_ray": m_ray, "target_ray": t_ray},
                )
            )
        state._continuation.append(
            (
                "V9_LIGHT_TRIGGER",
                V9_TRIG_PARADE,
                {"source": "PARADE", "m_ray": m_ray, "target_ray": t_ray},
            )
        )
        return None

    # Point 4 : Percée (avec dégâts en un seul geste § 4.1 & § 2.4 + double sanction du Patron § 9)
    if state.get_duel_parcel() == (t_ray, t_p):
        state.clear_duel()
        _phys_ops(state, telemetry, 1)

    patron_triggers = (state.patron_figurine_ray == t_ray) and (a_before >= 1)
    do_coupe_rase = target_is_dr or (patron_triggers and not state.cfg.v90_patron_no_coupe_rase)
    outcome = "BREACH_COUPE_RASE" if do_coupe_rase else "BREACH"

    if do_coupe_rase:
        trees_felled = a_before
        tokens_removed = a_before + s_before
        state.set_parcel_arbres_souches(t_ray, t_p, 0, 0)
        _phys_ops(state, telemetry, a_before + s_before)
    elif m_type == MACHINE_ABATTEUSE:
        if a_before >= 1:
            trees_felled = a_before
            tokens_removed = 1
            state.set_parcel_arbres_souches(t_ray, t_p, 0, s_before + a_before - 1)
            _phys_ops(state, telemetry, a_before)
        else:
            trees_felled = 0
            tokens_removed = 1
            state.set_parcel_arbres_souches(t_ray, t_p, 0, s_before - 1)
            _phys_ops(state, telemetry, 1)
    else:
        felled = 1 if a_before >= 1 else 0
        trees_felled = felled
        tokens_removed = felled + s_before
        state.set_parcel_arbres_souches(t_ray, t_p, a_before - felled, 0)
        _phys_ops(state, telemetry, felled + s_before)

    need_vigie_reloc = False
    if state.is_route_forestiere(t_ray, t_p):
        m_pos_cur, _, _ = state.get_machine_pos_status(m_ray, m_type)
        if is_altered:
            will_move_pt5 = (
                (m_ray, m_pos_cur) == (t_ray, t_p)
                and not state.is_ray_razed(m_ray)
                and state.next_non_razed_towards_border(m_ray, m_pos_cur) is not None
            )
        else:
            will_move_pt5 = (
                (m_ray, m_pos_cur) == (t_ray, t_p)
                and not state.is_ray_razed(m_ray)
                and _will_attacker_advance_point_6(
                    state, m_ray, m_pos_cur, col_1_6, started_on_own_dr, no_advance_law
                )
            )
        need_vigie_reloc = _convert_parcel_to_route(
            state,
            t_ray,
            t_p,
            attacker_advancing=(m_ray, m_type) if will_move_pt5 else None,
            patron_will_return_in_pt8=patron_triggers,
            telemetry=telemetry,
        )

    if state.cfg.nb_animaux_sauvages >= 1 and not state.tour_marker_tilted:
        state.set_tour_marker_tilted(True)
        _phys_ops(state, telemetry, 1)

    _v9_post_strike_move(
        state,
        m_ray,
        m_type,
        col_1_6,
        t_ray,
        t_p,
        is_altered=is_altered,
        started_on_own_dr=started_on_own_dr,
        no_advance_law=no_advance_law,
        outcome=outcome,
        mode_c=mode_c,
        telemetry=telemetry,
    )

    if telemetry is not None:
        if hasattr(telemetry, "on_breach"):
            telemetry.on_breach(
                state,
                m_ray,
                m_type,
                col_1_6,
                t_ray,
                t_p,
                trees_felled=trees_felled,
                tokens_removed=tokens_removed,
                coupe_rase=do_coupe_rase,
                mode_cible=mode_c,
            )
        if hasattr(telemetry, "on_machine_strike_resolved"):
            telemetry.on_machine_strike_resolved(
                state,
                m_ray,
                m_type,
                col_1_6,
                t_ray,
                t_p,
                seuil=seuil,
                outcome=outcome,
                mode_cible=mode_c,
            )

    seq_tail: list[tuple[Any, ...]] = []
    if patron_triggers:
        seq_tail.append(("ATTACK_V9_PATRON", t_ray, do_coupe_rase, trees_felled))
    if need_vigie_reloc:
        seat_o = state.cfg.seat_of_peuple("O")
        surv = tuple(ry for ry in range(state.cfg.n_players) if not state.is_ray_razed(ry))
        if seat_o is not None and len(surv) > 1:
            req_v = DecisionRequest(
                decideur=seat_o,
                decision_type=DEC_OISEAU_VIGIE_RAYON_RASE,
                options=surv,
                context={"tour": state.tour, "razed_ray": t_ray},
            )
            seq_tail.append(("WAIT_DECISION", req_v))
            seq_tail.append(("APPLY_VIGIE_MOVE", seat_o))
    seq_tail.append(("ATTACK_V9_FINISH", m_ray, m_type))
    _push_seq(state, seq_tail)
    return None


def resolve_single_machine_attack(
    state: GameState,
    m_ray: int,
    m_type: int,
    col_1_6: int,
    *,
    telemetry: Any | None = None,
) -> DecisionRequest | None:
    """Exécute la fiche de frappe V9.0 (6 pts), V8.1 (8 pts) ou V8.0 (9 pts) pour `(m_ray, m_type)`."""
    if state.cfg.is_v90:
        return _resolve_single_machine_attack_v9(state, m_ray, m_type, col_1_6, telemetry=telemetry)
    is_v81 = state.cfg.is_v81
    is_altered = is_v81 and state.has_machine_alteration(m_ray, m_type)

    # Point préalable éventuel (Loi passive de colonne)
    no_advance_law = False
    r_num_col = state.get_reve_num_at_col(col_1_6)
    if r_num_col > 0 and state.cfg.mode >= 3:
        law_out = dispatch_hook(
            state,
            HOOK_LOI_PASSIVE,
            {"slot_id": f"R{r_num_col}", "col": col_1_6, "ray": m_ray, "m_type": m_type},
        )
        for item in law_out:
            if isinstance(item, dict) and item.get("no_advance"):
                no_advance_law = True

    _m_pos_now, m_st_now, _ = state.get_machine_pos_status(m_ray, m_type)
    if m_st_now == MACHINE_STATUS_RETIRED:
        return None

    # Cible et Seuil (Marche arrière si altérée en V8.1, sinon colonne fixe)
    t_ray, t_p, seuil, started_on_own_dr, target_is_dr, mode_c = compute_attack_target_and_seuil(
        state, m_ray, m_type, col_1_6
    )

    a_before = state.get_parcel_arbres(t_ray, t_p)
    s_before = state.get_parcel_souches(t_ray, t_p)
    # Zéro frappe à blanc en V8.1 (§ 4.1)
    is_blank_strike = (
        (not is_v81) and (m_type == MACHINE_ABATTEUSE) and (a_before == 0) and (not target_is_dr)
    )

    icon_to_light = 0
    trees_felled = 0
    tokens_removed = 0
    outcome = "BLANK"
    need_vigie_reloc = False

    if is_blank_strike:
        if telemetry is not None and hasattr(telemetry, "on_blank_strike"):
            telemetry.on_blank_strike(state, m_ray, m_type, col_1_6, t_ray, t_p)
    else:
        # Interception par un Piège (préserve Défenseurs, Insectes et Duel en place)
        if state.get_parcel_piege(t_ray, t_p) == PIEGE_ACTIF:
            was_croc = state.get_croc_parcel() == (t_ray, t_p)
            if was_croc:
                state.clear_croc()
            else:
                state.set_parcel_piege(t_ray, t_p, PIEGE_AUCUN)
            _phys_ops(state, telemetry, 1)
            icon_to_light = TRIG_PIEGEAGE
            outcome = "TRAP_CROC" if was_croc else "TRAP_PERSO"
            if telemetry is not None and hasattr(telemetry, "on_trap_parry"):
                telemetry.on_trap_parry(state, t_ray, t_p, was_croc=was_croc)
        else:
            n_defs = state.get_parcel_defenseurs(t_ray, t_p)
            n_ins = state.get_parcel_insectes(t_ray, t_p)
            if is_v81:
                # V8.1 § 8.6 pt 3 : tous les D Défenseurs sur la parcelle ciblée rentrent aussitôt en main
                swept = state.return_all_parcel_defenders_to_hand(t_ray, t_p)
                _phys_ops(state, telemetry, swept)

            if n_defs + n_ins >= seuil:
                ins_used = max(0, seuil - n_defs)
                if ins_used > 0:
                    state.set_parcel_insectes(t_ray, t_p, n_ins - ins_used)
                    state.essaim_reserve += ins_used
                newly_laid = 0
                if not is_v81:
                    newly_laid = state.set_parcel_defenders_posture(t_ray, t_p, couche=True)
                    _phys_ops(state, telemetry, ins_used + newly_laid, insect_ops=ins_used)
                elif ins_used > 0:
                    _phys_ops(state, telemetry, ins_used, insect_ops=ins_used)
                icon_to_light = TRIG_PARADE
                outcome = "PARADE"
                if telemetry is not None and hasattr(telemetry, "on_classical_parade"):
                    telemetry.on_classical_parade(
                        state,
                        t_ray,
                        t_p,
                        seuil=seuil,
                        n_defs=n_defs,
                        n_ins=n_ins,
                        ins_used=ins_used,
                        newly_laid=newly_laid,
                    )
            else:
                # Percée
                outcome = "BREACH_COUPE_RASE" if target_is_dr else "BREACH"
                if state.get_duel_parcel() == (t_ray, t_p):
                    state.clear_duel()
                    _phys_ops(state, telemetry, 1)

                if target_is_dr:
                    # Coupe rase (§ 4.1) : retire tous les Arbres debout et toutes les Souches
                    trees_felled = a_before
                    tokens_removed = a_before + s_before
                    state.set_parcel_arbres_souches(t_ray, t_p, 0, 0)
                    _phys_ops(state, telemetry, a_before + s_before)
                elif m_type == MACHINE_ABATTEUSE:
                    if is_v81:
                        if state.cfg.v81_abatteuse_soft_stump_first:
                            if s_before >= 1:
                                trees_felled = a_before
                                tokens_removed = 1
                                state.set_parcel_arbres_souches(t_ray, t_p, 0, s_before - 1 + a_before)
                                _phys_ops(state, telemetry, a_before + 1)
                            else:
                                trees_felled = a_before
                                tokens_removed = 0
                                state.set_parcel_arbres_souches(t_ray, t_p, 0, a_before)
                                _phys_ops(state, telemetry, a_before)
                        else:
                            # V8.1 canon (§ 4.1) : tous Arbres -> Souches puis −1 Souche
                            trees_felled = a_before
                            tokens_removed = 1
                            new_souches = s_before + a_before - 1
                            assert new_souches >= 0
                            state.set_parcel_arbres_souches(t_ray, t_p, 0, new_souches)
                            _phys_ops(state, telemetry, a_before + 1)
                    else:
                        trees_felled = a_before
                        tokens_removed = 0
                        state.set_parcel_arbres_souches(t_ray, t_p, 0, s_before + a_before)
                        _phys_ops(state, telemetry, a_before)
                else:
                    # Bulldozer hors Dernier Rempart : 1 Arbre -> Souche, puis retire toutes les Souches
                    felled = 1 if a_before >= 1 else 0
                    stumps_out = s_before + felled
                    trees_felled = felled
                    tokens_removed = stumps_out
                    state.set_parcel_arbres_souches(t_ray, t_p, a_before - felled, 0)
                    _phys_ops(state, telemetry, felled + stumps_out)

                if state.is_route_forestiere(t_ray, t_p):
                    m_pos_cur, _, _ = state.get_machine_pos_status(m_ray, m_type)
                    if is_altered:
                        will_move_pt5 = (
                            (m_ray, m_pos_cur) == (t_ray, t_p)
                            and not state.is_ray_razed(m_ray)
                            and state.next_non_razed_towards_border(m_ray, m_pos_cur) is not None
                        )
                    else:
                        will_move_pt5 = (
                            (m_ray, m_pos_cur) == (t_ray, t_p)
                            and not state.is_ray_razed(m_ray)
                            and _will_attacker_advance_point_6(
                                state, m_ray, m_pos_cur, col_1_6, started_on_own_dr, no_advance_law
                            )
                        )
                    need_vigie_reloc = _convert_parcel_to_route(
                        state,
                        t_ray,
                        t_p,
                        attacker_advancing=(m_ray, m_type) if will_move_pt5 else None,
                        telemetry=telemetry,
                    )

                if state.tour <= 7 and not state.tour_marker_tilted:
                    state.set_tour_marker_tilted(True)
                    _phys_ops(state, telemetry, 1)
                icon_to_light = TRIG_ALERTE

                if telemetry is not None and hasattr(telemetry, "on_breach"):
                    telemetry.on_breach(
                        state,
                        m_ray,
                        m_type,
                        col_1_6,
                        t_ray,
                        t_p,
                        trees_felled=trees_felled,
                        tokens_removed=tokens_removed,
                        coupe_rase=target_is_dr,
                        mode_cible=mode_c,
                    )

    # Mouvement post-frappe : Marche arrière (Recul + retour Altération) ou Avancée (§ 8.6 pt 5)
    m_pos_6, m_st_6, _ = state.get_machine_pos_status(m_ray, m_type)
    if is_altered:
        recul_moved = False
        if m_st_6 != MACHINE_STATUS_RETIRED:
            recul_moved = verb_reculer(state, m_ray, m_type, telemetry=telemetry)
            if state.has_machine_alteration(m_ray, m_type):
                state.set_machine_alteration(m_ray, m_type, False)
                state.alteration_reserve += 1
                _phys_ops(state, telemetry, 1)
        if telemetry is not None and hasattr(telemetry, "on_marche_arriere_resolved"):
            telemetry.on_marche_arriere_resolved(
                state,
                m_ray,
                m_type,
                col_1_6,
                t_ray,
                t_p,
                outcome=outcome,
                recul_moved=recul_moved,
                mode_cible=mode_c,
            )
    elif (
        m_st_6 != MACHINE_STATUS_RETIRED
        and col_advances_towards_heart(col_1_6)
        and not started_on_own_dr
        and not no_advance_law
    ):
        dst_p = state.next_non_razed_towards_heart(m_ray, m_pos_6)
        if dst_p is not None:
            duel = state.get_duel_parcel()
            if duel == (m_ray, m_pos_6) and not state.cfg.probe_duel_entry_only:
                consec = state.mark_machine_duel_blocked_this_turn(m_ray, m_type)
                if telemetry is not None and hasattr(telemetry, "on_duel_block"):
                    telemetry.on_duel_block(state, m_ray, m_type, kind="LEAVE", consec_turns=consec)
            elif duel == (m_ray, dst_p):
                consec = state.mark_machine_duel_blocked_this_turn(m_ray, m_type)
                if telemetry is not None and hasattr(telemetry, "on_duel_block"):
                    telemetry.on_duel_block(state, m_ray, m_type, kind="ENTER", consec_turns=consec)
            else:
                state.set_machine_pos_status(m_ray, m_type, dst_p, m_st_6)
                _phys_ops(state, telemetry, 1)

    if telemetry is not None and hasattr(telemetry, "on_machine_strike_resolved"):
        telemetry.on_machine_strike_resolved(
            state,
            m_ray,
            m_type,
            col_1_6,
            t_ray,
            t_p,
            seuil=seuil,
            outcome=outcome,
            mode_cible=mode_c,
        )

    # Empilement inverse des points finaux (Vigie si rasé -> Icône -> Le Patron -> Fin activation)
    seq_tail: list[tuple[Any, ...]] = []
    if need_vigie_reloc:
        seat_o = state.cfg.seat_of_peuple("O")
        surv = tuple(ry for ry in range(state.cfg.n_players) if not state.is_ray_razed(ry))
        if seat_o is not None and len(surv) > 1:
            req_v = DecisionRequest(
                decideur=seat_o,
                decision_type=DEC_OISEAU_VIGIE_RAYON_RASE,
                options=surv,
                context={"tour": state.tour, "razed_ray": t_ray},
            )
            seq_tail.append(("WAIT_DECISION", req_v))
            seq_tail.append(("APPLY_VIGIE_MOVE", seat_o))

    seq_tail.append(("ATTACK_PT7_8_9", m_ray, m_type, t_ray, trees_felled, icon_to_light))
    _push_seq(state, seq_tail)
    return None


# =========================================================================
# Options d'Accalmie (6.1) et Décompte Final / Double Horizon (6.2 / 10.2)
# =========================================================================


def _list_accalmie_options_v9(state: GameState, seat: int) -> tuple[tuple[Any, ...], ...]:
    """Énumère les actions légales d'Accalmie V9 (Tours 1–6 uniquement, § 8.6.1)."""
    if state.tour >= 7 or state.all_cols_flipped():
        return (("PASSER",),)
    peuple = state.cfg.peuples[seat]
    n = state.cfg.n_players
    opts: list[tuple[Any, ...]] = [("PASSER",)]

    # 1. S'infiltrer en Sabotage dans le sac (max 1 dans le sac/paravent, si 2e Défenseur visible)
    if (not state.cfg.v90_disable_sabotage_sac) and (
        not state.player_has_defender_in_sabotage_cycle(seat)
    ):
        for d_idx in (0, 1):
            kind, r, p = state.decode_def_loc(state.get_player_def_loc_raw(seat, d_idx))
            if kind == "FORET":
                opts.append(("INFILTRER_SABOTAGE", r, p, d_idx))

    # 2. Poser ou déplacer 1 Piège (R uniquement, 2 ou 3 Pièges en circuit fermé, Défenseur reste sur place)
    if state.cfg.accessories_enabled and peuple == "R" and state.cfg.r_traps_cap > 0:
        if state.r_trap_reserve >= 1:
            for r in range(n):
                for p in range(1, state.cfg.p_max + 1):
                    if state.is_route_forestiere(r, p):
                        continue
                    if state.get_parcel_piege(r, p) != PIEGE_AUCUN:
                        continue
                    if state.machines_on_parcel(r, p):
                        continue
                    if state.get_parcel_defenseurs(r, p) >= 1:
                        opts.append(("POSER_PIEGE_R", r, p))
        else:
            for src_r, src_p in state.list_r_traps_on_board():
                for dst_r in range(n):
                    for dst_p in range(1, state.cfg.p_max + 1):
                        if (dst_r, dst_p) == (src_r, src_p) or state.is_route_forestiere(
                            dst_r, dst_p
                        ):
                            continue
                        if state.get_parcel_piege(dst_r, dst_p) != PIEGE_AUCUN:
                            continue
                        if state.machines_on_parcel(dst_r, dst_p):
                            continue
                        if state.get_parcel_defenseurs(dst_r, dst_p) >= 1:
                            opts.append(("DEPLACER_PIEGE_R", src_r, src_p, dst_r, dst_p))

    # 3. Enraciner 1 Gardien incliné à 90° gouverné par `seat`
    if state.cfg.enracinement_enabled and peuple in ("M", "R", "O"):
        for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
            st, _ = state.get_lisiere_tile_state(slot_idx)
            if st != LISIERE_CONSTRUCTED:
                continue
            fam, gov, g_num = SYNERGY_META[tid]
            if fam != FAMILLE_GARDIEN or gov != peuple:
                continue
            is_tilted = any(
                state.get_gardien_at_case(c) == (g_num, True) for c in range(1, TRACK_LEN + 1)
            )
            if not is_tilted:
                continue
            r0, r1 = _frontier_rays_of_slot(slot_idx, n)
            for r in (r0, r1):
                for p in range(1, state.cfg.p_max + 1):
                    if (
                        not state.is_route_forestiere(r, p)
                        and state.get_parcel_defenseurs(r, p) >= 1
                    ):
                        opts.append(("ENRACINER_GARDIEN", slot_idx, r, p))

    # 4. Enraciner 1 Nid actif (I uniquement, sur la parcelle même du Nid avec >= 1 Défenseur)
    if state.cfg.enracinement_enabled and peuple == "I":
        for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
            st, _ = state.get_lisiere_tile_state(slot_idx)
            if st != LISIERE_CONSTRUCTED:
                continue
            fam, gov, m_num = SYNERGY_META[tid]
            if fam != FAMILLE_CROISSANCE or gov != "I":
                continue
            nid_pos = state.get_nid_position(m_num)
            if nid_pos is None:
                continue
            nr, np, _ = nid_pos
            if (
                not state.is_route_forestiere(nr, np)
                and state.get_parcel_defenseurs(nr, np) >= 1
            ):
                opts.append(("ENRACINER_NID", slot_idx, nr, np))

    return tuple(opts)


def list_accalmie_options(state: GameState, seat: int) -> tuple[tuple[Any, ...], ...]:
    """Énumère les actions légales d'Accalmie pour le siège `seat` (§ 8.6.1)."""
    if state.cfg.is_v90:
        return _list_accalmie_options_v9(state, seat)
    if state.tour >= 8:
        return (("PASSER",),)
    peuple = state.cfg.peuples[seat]
    opts: list[tuple[Any, ...]] = [("PASSER",)]

    # 1. Poser son Piège personnel (tout Peuple sauf R)
    if not (
        state.cfg.accessories_enabled and peuple == "R"
    ) and state.ray_has_personal_trap_in_reserve(seat):
        for p in range(1, state.cfg.p_max + 1):
            if state.is_route_forestiere(seat, p):
                continue
            if state.get_parcel_piege(seat, p) != PIEGE_AUCUN:
                continue
            if state.machines_on_parcel(seat, p):
                continue
            if state.count_standing_defenders_on_parcel(seat, p) >= 2:
                opts.append(("POSER_PIEGE_PERSO", seat, p))

    # 2. Poser ou déplacer le Croc (R uniquement)
    if state.cfg.accessories_enabled and peuple == "R":
        cur_croc = state.get_croc_parcel()
        min_def = 2 if state.cfg.probe_croc_2def else 1
        if state.cfg.v81_croc_neighbors_only:
            n = state.cfg.n_players
            cand_rays: tuple[int, ...] = tuple(
                dict.fromkeys((seat, (seat - 1) % n, (seat + 1) % n))
            )
        else:
            cand_rays = tuple(range(state.cfg.n_players))
        for r in cand_rays:
            for p in range(1, state.cfg.p_max + 1):
                if cur_croc == (r, p) or state.is_route_forestiere(r, p):
                    continue
                if state.get_parcel_piege(r, p) != PIEGE_AUCUN:
                    continue
                if state.machines_on_parcel(r, p):
                    continue
                if state.count_standing_defenders_on_parcel(r, p) >= min_def:
                    opts.append(("POSER_CROC", r, p))

    # 3. Enraciner 1 Gardien incliné gouverné par `seat`
    if state.cfg.enracinement_enabled and peuple in ("M", "R", "O"):
        for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
            st, _ = state.get_lisiere_tile_state(slot_idx)
            if st != LISIERE_CONSTRUCTED:
                continue
            fam, gov, g_num = SYNERGY_META[tid]
            if fam != FAMILLE_GARDIEN or gov != peuple:
                continue
            is_tilted = any(
                state.get_gardien_at_case(c) == (g_num, True) for c in range(1, TRACK_LEN + 1)
            )
            if not is_tilted:
                continue
            r0, r1 = _frontier_rays_of_slot(slot_idx, state.cfg.n_players)
            for r in (r0, r1):
                for p in range(1, state.cfg.p_max + 1):
                    if (
                        not state.is_route_forestiere(r, p)
                        and state.count_standing_defenders_on_parcel(r, p) >= 1
                    ):
                        opts.append(("ENRACINER_GARDIEN", slot_idx, r, p))

    # 4. Enraciner 1 Nid actif (I uniquement)
    if state.cfg.enracinement_enabled and peuple == "I":
        for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
            st, _ = state.get_lisiere_tile_state(slot_idx)
            if st != LISIERE_CONSTRUCTED:
                continue
            fam, gov, m_num = SYNERGY_META[tid]
            if fam != FAMILLE_CROISSANCE or gov != "I":
                continue
            nid_pos = state.get_nid_position(m_num)
            if nid_pos is None:
                continue
            nr, np, _ = nid_pos
            if (
                not state.is_route_forestiere(nr, np)
                and state.count_standing_defenders_on_parcel(nr, np) >= 1
            ):
                opts.append(("ENRACINER_NID", slot_idx, nr, np))

    return tuple(opts)


def _compute_repousse_quotas_by_ray(state: GameState) -> list[int]:
    quotas = [0] * state.cfg.n_players
    for slot_idx, tid, motif, _orig, _vois in state.list_rooted_tiles():
        r_orig, r_vois = _frontier_rays_of_slot(slot_idx, state.cfg.n_players)
        if motif == "[2]":
            quotas[r_orig] += 2
        elif motif == "[1+1]":
            quotas[r_orig] += 1
            quotas[r_vois] += 1
        else:
            quotas[r_orig] += 1
    return quotas


def apply_repousse_finale(
    state: GameState,
    *,
    cause_fin: str = CAUSE_TOUR_8,
    telemetry: Any | None = None,
) -> GameOver:
    """Applique une unique fois les versos Repousse aux Souches survivantes et retourne `GameOver` (§ 10.2)."""
    converted_total = 0
    if not state.repousse_finale_applied:
        quotas = _compute_repousse_quotas_by_ray(state)
        stumps_before = [state.total_souches_rayon(r) for r in range(state.cfg.n_players)]
        for r in range(state.cfg.n_players):
            rem_q = quotas[r]
            if rem_q <= 0:
                continue
            for p in range(state.cfg.p_max, 0, -1):
                if rem_q <= 0:
                    break
                a = state.get_parcel_arbres(r, p)
                s = state.get_parcel_souches(r, p)
                if s > 0:
                    flip = min(rem_q, s)
                    state.set_parcel_arbres_souches(r, p, a + flip, s - flip)
                    rem_q -= flip
                    converted_total += flip
        state.repousse_finale_applied = True
        _phys_ops(state, telemetry, converted_total)
        if telemetry is not None and hasattr(telemetry, "on_repousse_finale"):
            telemetry.on_repousse_finale(
                state,
                quotas_by_ray=tuple(quotas),
                stumps_before_by_ray=tuple(stumps_before),
                converted_total=converted_total,
            )

    state.step = STEP_GAME_OVER
    score = state.total_arbres_plateau()
    total_init = state.cfg.n_players * state.cfg.init_trees_per_ray
    ratio = score / total_init if total_init > 0 else 0.0
    if telemetry is not None and hasattr(telemetry, "on_end_turn"):
        telemetry.on_end_turn(state, game_over=True)
    return GameOver(
        tour_fin=state.tour,
        cause_fin=cause_fin,
        score_arbres=score,
        ratio_arbres=ratio,
    )


def get_edited_game_over(state: GameState, final_res: GameOver) -> GameOver:
    """Retourne le résultat à l'horizon du jeu édité (arrêt anticipé photographié ou Tour 8)."""
    snap = state.get_early_closure_snapshot()
    if snap is None:
        return final_res
    t_early, c_code, arbres_early, _comm4, _rep = snap
    total_init = state.cfg.n_players * state.cfg.init_trees_per_ray
    return GameOver(
        tour_fin=t_early,
        cause_fin=_CAUSE_CODE_TO_STR.get(c_code, CAUSE_SOMMEIL_PATRON),
        score_arbres=arbres_early,
        ratio_arbres=(arbres_early / total_init) if total_init > 0 else 0.0,
    )


# =========================================================================
# Exécution par continuation et automate des 6 Étapes (§ 8)
# =========================================================================

_PENDING_CHOICE_SENTINEL = object()
_LAST_APPLIED_CHOICE: list[Any] = [_PENDING_CHOICE_SENTINEL]


def apply_choice(
    state: GameState,
    choice: Any,
    *,
    telemetry: Any | None = None,
) -> None:
    """Valide et injecte le choix du joueur pour la requête `WAIT_DECISION` au sommet de pile."""
    assert state._continuation, "Aucune décision en attente dans _continuation"
    top = state._continuation[-1]
    assert top[0] == "WAIT_DECISION", f"Sommet de pile inattendu : {top[0]}"
    req: DecisionRequest = top[1]
    assert choice in req.options, (
        f"Choix illégal {choice!r} pour {req.decision_type} (options={req.options!r})"
    )
    state._continuation.pop()
    if telemetry is not None:
        telemetry.record_player_decision(state, req.decideur)
        if hasattr(telemetry, "on_decision_applied"):
            telemetry.on_decision_applied(state, req, choice)
    _LAST_APPLIED_CHOICE[0] = choice
    # Résoudre immédiatement l'étape d'application couplée si présente
    if state._continuation and str(state._continuation[-1][0]).startswith("APPLY_"):
        item = state._continuation.pop()
        _execute_apply_tag(state, item, choice, telemetry=telemetry)
        _LAST_APPLIED_CHOICE[0] = _PENDING_CHOICE_SENTINEL


def _execute_apply_tag(
    state: GameState,
    item: tuple[Any, ...],
    choice: Any,
    *,
    telemetry: Any | None = None,
) -> None:
    tag = item[0]

    if tag == "APPLY_SETUP_CROC":
        seat_r = int(item[1])
        if state.cfg.is_v90:
            state.place_r_trap(seat_r, int(choice))
            return
        state.set_croc_parcel(seat_r, int(choice))
        return

    if tag == "APPLY_SETUP_ALTERATION":
        seat_e = int(item[1])
        m_type = int(choice)
        state.alteration_reserve -= 1
        state.set_machine_alteration(seat_e, m_type, True)
        return

    if tag == "APPLY_SETUP_ESSAIM":
        seat_i = int(item[1])
        parcels: tuple[int, ...] = tuple(choice)
        for p in parcels:
            state.essaim_reserve -= 1
            state.set_parcel_insectes(seat_i, p, state.get_parcel_insectes(seat_i, p) + 1)
        return

    if tag == "APPLY_VIGIE_MOVE":
        _seat_o = int(item[1])
        dst_ray = int(choice)
        prev_ray = state.vigie_ray
        if prev_ray != dst_ray:
            state.set_vigie_ray(dst_ray)
            _phys_ops(state, telemetry, 1)
        if telemetry is not None and hasattr(telemetry, "on_vigie_choice"):
            telemetry.on_vigie_choice(state, prev_ray=prev_ray, new_ray=dst_ray)
        return

    if tag == "APPLY_HUMAIN_CHAMAN_2_1":
        ch1 = int(choice)
        ch2 = CHAMAN_CHANT if ch1 == CHAMAN_TAMBOUR else CHAMAN_TAMBOUR
        state.set_humain_chaman_archetype(0, ch1)
        state.set_humain_chaman_archetype(1, ch2)
        return

    if tag == "APPLY_STEP2_DEF1":
        seat = int(item[1])
        apply_step2_def1(state, seat, choice, telemetry=telemetry)
        if state.cfg.accessories_enabled and state.cfg.peuples[seat] == "M":
            if state.cfg.is_v90:
                if choice and choice[0] == "FORET":
                    r_d, p_d = int(choice[1]), int(choice[2])
                    if state.get_duel_parcel() != (r_d, p_d):
                        req_d = DecisionRequest(
                            decideur=seat,
                            decision_type=DEC_MAMMIFERE_DUEL_2,
                            options=(("PASSER",), ("POSER_DUEL", r_d, p_d)),
                            context={"tour": state.tour, "step": "2.1"},
                        )
                        _push_seq(state, (("WAIT_DECISION", req_d), ("APPLY_DUEL_2", seat)))
            else:
                d_opts = list_duel_options_for_m(state, seat)
                if d_opts:
                    req_d = DecisionRequest(
                        decideur=seat,
                        decision_type=DEC_MAMMIFERE_DUEL_2,
                        options=d_opts,
                        context={"tour": state.tour, "step": "2.1"},
                    )
                    _push_seq(state, (("WAIT_DECISION", req_d), ("APPLY_DUEL_2", seat)))
        return

    if tag == "APPLY_STEP2_DEF2_INIT":
        seat = int(item[1])
        apply_step2_def2(state, seat, choice, telemetry=telemetry)
        if state.cfg.accessories_enabled and state.cfg.peuples[seat] == "M":
            if state.cfg.is_v90:
                tgt = (
                    choice[1]
                    if (choice and choice[0] in ("POSER_DEFINITIF", "POSER_REFLEXION"))
                    else choice
                )
                if tgt and tgt[0] == "FORET":
                    r_d, p_d = int(tgt[1]), int(tgt[2])
                    if state.get_duel_parcel() != (r_d, p_d):
                        req_d = DecisionRequest(
                            decideur=seat,
                            decision_type=DEC_MAMMIFERE_DUEL_2,
                            options=(("PASSER",), ("POSER_DUEL", r_d, p_d)),
                            context={"tour": state.tour, "step": "2.2"},
                        )
                        _push_seq(state, (("WAIT_DECISION", req_d), ("APPLY_DUEL_2", seat)))
            else:
                d_opts = list_duel_options_for_m(state, seat)
                if d_opts:
                    req_d = DecisionRequest(
                        decideur=seat,
                        decision_type=DEC_MAMMIFERE_DUEL_2,
                        options=d_opts,
                        context={"tour": state.tour, "step": "2.2"},
                    )
                    _push_seq(state, (("WAIT_DECISION", req_d), ("APPLY_DUEL_2", seat)))
        return

    if tag == "APPLY_STEP2_REVISION":
        seat = int(item[1])
        apply_step2_revision(state, seat, choice, telemetry=telemetry)
        if (
            state.cfg.accessories_enabled
            and state.cfg.peuples[seat] == "M"
            and not state.is_player_def2_definitif(seat)
        ):
            d_opts = list_duel_options_for_m(state, seat)
            if d_opts:
                req_d = DecisionRequest(
                    decideur=seat,
                    decision_type=DEC_MAMMIFERE_DUEL_2,
                    options=d_opts,
                    context={"tour": state.tour, "step": "2.2_rev"},
                )
                _push_seq(state, (("WAIT_DECISION", req_d), ("APPLY_DUEL_2", seat)))
        return

    if tag == "APPLY_DUEL_2":
        seat_m = int(item[1])
        apply_mammifere_duel_choice(state, seat_m, choice, telemetry=telemetry)
        return

    if tag == "APPLY_ORDRE_CONSTRUCTION_3_1":
        s_first, s_second = int(choice[0]), int(choice[1])
        _push_seq(
            state,
            (
                ("CONSTRUCT_SINGLE_SLOT", s_first),
                ("CONSTRUCT_SINGLE_SLOT", s_second),
            ),
        )
        return

    if tag == "APPLY_CHOIX_CASE_GARDIEN":
        slot_idx, g_num = int(item[1]), int(item[2])
        chosen_ic = int(choice)
        tid = state.cfg.lisiere_slots[slot_idx]
        distinct_p = len({s for s, _ in state.list_defenders_on_lisiere(slot_idx)}) >= 2
        state.set_gardien_at_case(chosen_ic, g_num, False)
        state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, 0)
        _phys_ops(state, telemetry, 1)
        _return_builders_to_hand_3_1(state, slot_idx, telemetry=telemetry)
        if telemetry is not None and hasattr(telemetry, "on_tile_constructed"):
            telemetry.on_tile_constructed(state, tid, loc=("ICONE", chosen_ic))
        if state.cfg.is_v90 and distinct_p:
            state._continuation.append(
                ("V9_LIGHT_TRIGGER", V9_TRIG_ENTRAIDE, {"source": "CONSTRUCTION", "slot_id": tid})
            )
        return

    if tag == "APPLY_PLACEMENT_NID_3_1":
        slot_idx, m_num = int(item[1]), int(item[2])
        nr, np = int(choice[0]), int(choice[1])
        tid = state.cfg.lisiere_slots[slot_idx]
        distinct_p = len({s for s, _ in state.list_defenders_on_lisiere(slot_idx)}) >= 2
        state.set_parcel_nid(nr, np, m_num, False)
        state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, 0)
        _phys_ops(state, telemetry, 1)
        _return_builders_to_hand_3_1(state, slot_idx, telemetry=telemetry)
        if telemetry is not None and hasattr(telemetry, "on_tile_constructed"):
            telemetry.on_tile_constructed(state, tid, loc=("FORET", nr, np))
        if state.cfg.is_v90 and distinct_p:
            state._continuation.append(
                ("V9_LIGHT_TRIGGER", V9_TRIG_ENTRAIDE, {"source": "CONSTRUCTION", "slot_id": tid})
            )
        return

    if tag == "APPLY_V9_CHOIX_GARDIEN_DECLENCHEUR":
        v9_trig, ev_ctx = int(item[1]), dict(item[2])
        chosen_c = int(choice)
        g_num, tilted = state.get_gardien_at_case(chosen_c)
        assert g_num > 0 and not tilted, f"Case Gardien V9 invalide : {chosen_c}"
        _schedule_gardien_tilt_case_v9(state, chosen_c, g_num, v9_trig, ev_ctx, telemetry)
        return

    if tag == "APPLY_OISEAU_CHOIX_DE_4_1":
        seat_o = int(item[1])
        chosen_d = int(choice)
        c_o, d1_o, d2_o, _, _ = state.get_player_hand(seat_o)
        if telemetry is not None and hasattr(telemetry, "on_oiseau_die_choice"):
            telemetry.on_oiseau_die_choice(state, c_o, d1_o, d2_o, chosen_d)
        # Stocker le dé choisi en d1, d2=0 pour la suite immédiate de Temps 1
        state.set_player_hand(seat_o, c_o, chosen_d, 0)
        return

    if tag == "APPLY_SABOTAGE_4_2":
        seat = int(item[1])
        r_m, mt_m = int(choice[0]), int(choice[1])
        verb_reculer(state, r_m, mt_m, telemetry=telemetry)
        state.set_player_hand(seat, CARD_NONE, 0, 0)
        state.push_turn_discard(CARD_SABOTAGE)
        _phys_ops(state, telemetry, 1)
        if telemetry is not None and hasattr(telemetry, "on_sabotage_resolved"):
            telemetry.on_sabotage_resolved(state, seat, moved=True)
        _schedule_light_icon(
            state, TRIG_SABOTAGE, event_ctx={"seat": seat, "ray": r_m}, telemetry=telemetry
        )
        return

    if tag == "APPLY_V9_SABOTAGE_4_2":
        seat = int(item[1])
        r_m, mt_m = int(choice[0]), int(choice[1])
        c_s = state.get_player_hand(seat)[0]
        owner_s, owner_d = unpack_saboteur_card(c_s)
        verb_reculer(state, r_m, mt_m, telemetry=telemetry)
        state.set_player_hand(seat, CARD_NONE, 0, 0)
        state.return_saboteur_to_owner_hand(owner_s, owner_d)
        _phys_ops(state, telemetry, 1)
        if telemetry is not None:
            if hasattr(telemetry, "on_v9_saboteur_resolved"):
                telemetry.on_v9_saboteur_resolved(state, drawer=seat, owner=owner_s, moved=True)
            if hasattr(telemetry, "on_sabotage_resolved"):
                telemetry.on_sabotage_resolved(state, seat, moved=True)
        state._continuation.append(
            (
                "V9_LIGHT_TRIGGER",
                V9_TRIG_FURTIVITE,
                {"source": "SABOTAGE", "seat": seat, "owner": owner_s, "ray": r_m},
            )
        )
        return

    if tag == "APPLY_ORDRE_NID_4_3A":
        chosen_m_num = int(choice)
        state._continuation.append(("RESOLVE_NID_ECLOSION", chosen_m_num))
        return

    if tag == "APPLY_ECLOSION_NID_4_3A":
        m_num, nid_r, nid_p = int(item[1]), int(item[2]), int(item[3])
        if choice[0] == "PONDRE_RESERVE":
            dst_r, dst_p = int(choice[1]), int(choice[2])
            verb_pondre_k(state, dst_r, dst_p, 1, telemetry=telemetry)
            if telemetry is not None and hasattr(telemetry, "on_eclosion_choice"):
                telemetry.on_eclosion_choice(
                    state, m_num, on_nid_parcel=((dst_r, dst_p) == (nid_r, nid_p))
                )
        elif choice[0] == "PRELEVER_ET_PONDRE":
            dst_r, dst_p, src_r, src_p = (
                int(choice[1]),
                int(choice[2]),
                int(choice[3]),
                int(choice[4]),
            )
            verb_pondre_k(
                state,
                dst_r,
                dst_p,
                1,
                fallback_sources=((src_r, src_p),),
                telemetry=telemetry,
            )
            if telemetry is not None and hasattr(telemetry, "on_eclosion_choice"):
                telemetry.on_eclosion_choice(
                    state, m_num, on_nid_parcel=((dst_r, dst_p) == (nid_r, nid_p))
                )
        state.set_nid_activated(m_num, True)
        state._continuation.append(("AFTER_NID_ECLOSION", m_num, nid_r, nid_p))
        return

    if tag == "APPLY_HARCELEMENT_4_3B":
        if choice[0] == "PASSER":
            # Fin du Temps 3b -> Temps 4
            state.step = STEP_4_4_REVES
            return
        _lbl, r_m, mt_m, dst_col = choice
        r_m_i, mt_m_i, dst_col_i = int(r_m), int(mt_m), int(dst_col)
        pos_m, _st_m, _ = state.get_machine_pos_status(r_m_i, mt_m_i)
        cur_ins = state.get_parcel_insectes(r_m_i, pos_m)
        assert cur_ins >= 1
        state.set_parcel_insectes(r_m_i, pos_m, cur_ins - 1)
        state.essaim_reserve += 1
        state.move_machine_marker_column(r_m_i, mt_m_i, dst_col_i)
        state.mark_machine_harcelee_this_turn(r_m_i, mt_m_i)
        _phys_ops(state, telemetry, 2, insect_ops=1)
        if telemetry is not None and hasattr(telemetry, "on_harcelement"):
            telemetry.on_harcelement(state, r_m_i, mt_m_i, dst_col_i)
        # Boucle Harcèlement continue après l'allumage d'Insecte
        state._continuation.append(("HARCELEMENT_LOOP",))
        _schedule_light_icon(
            state,
            TRIG_INSECTE,
            event_ctx={"source": "HARCELEMENT", "ray": r_m_i, "col": dst_col_i},
            telemetry=telemetry,
        )
        return

    if tag == "APPLY_REVE_ETOUFFER_4_4":
        col_c, r_num = int(item[1]), int(item[2])
        chosen_machines: tuple[tuple[int, int], ...] = tuple(choice)
        choked: list[tuple[int, int]] = []
        for rm, mt in chosen_machines:
            if verb_etouffer(state, int(rm), int(mt), telemetry=telemetry):
                choked.append((int(rm), int(mt)))
        is_tambour = state.is_tambour_on_reve_case(col_c)
        if telemetry is not None and hasattr(telemetry, "on_reve_chokes"):
            telemetry.on_reve_chokes(
                state, f"R{r_num}", col_c, choked_count=len(choked), tambour_present=is_tambour
            )
        state._continuation.append(("REVE_PT1_ENVOUTEMENT", col_c, r_num, tuple(choked)))
        return

    if tag == "APPLY_REVE_ETOUFFER_V81_4_4":
        col_c, r_num = int(item[1]), int(item[2])
        rm_i, mt_i = int(choice[0][0]), int(choice[0][1])
        choked_ok = verb_etouffer(state, rm_i, mt_i, telemetry=telemetry)
        slot_id = f"R{r_num}"
        if telemetry is not None and hasattr(telemetry, "on_reve_chokes"):
            telemetry.on_reve_chokes(
                state, slot_id, col_c, choked_count=(1 if choked_ok else 0), tambour_present=False
            )
        if telemetry is not None and hasattr(telemetry, "on_reve_v81_mode"):
            telemetry.on_reve_v81_mode(state, slot_id, col_c, mode="ETOUFFEMENT_2DEF")
        seat_e = state.cfg.seat_of_peuple("E")
        if choked_ok and seat_e is not None:
            e_on_reve = any(s == seat_e for s, _d in state.list_defenders_on_reve_case(col_c))
            if e_on_reve:
                if telemetry is not None and hasattr(telemetry, "on_envoutement_attempt"):
                    telemetry.on_envoutement_attempt(
                        state, reserve_empty=(state.alteration_reserve <= 0)
                    )
                if (
                    state.alteration_reserve > 0
                    and not state.has_machine_alteration(rm_i, mt_i)
                    and verb_alterer(state, rm_i, mt_i, telemetry=telemetry)
                    and telemetry is not None
                    and hasattr(telemetry, "on_envoutement")
                ):
                    telemetry.on_envoutement(state, rm_i, mt_i)
        state._continuation.append(("REVE_V81_PT2_3_4", col_c, r_num, False))
        return

    if tag == "APPLY_V9_REVE_ETOUFFER":
        col_c, r_num, distinct_peoples = int(item[1]), int(item[2]), bool(item[3])
        rm_i, mt_i = int(choice[0][0]), int(choice[0][1])
        choked_ok = verb_etouffer(state, rm_i, mt_i, telemetry=telemetry)
        slot_id = f"R{r_num}"
        if telemetry is not None:
            if hasattr(telemetry, "on_reve_chokes"):
                telemetry.on_reve_chokes(
                    state, slot_id, col_c, choked_count=(1 if choked_ok else 0), tambour_present=False
                )
            if hasattr(telemetry, "on_reve_v81_mode"):
                telemetry.on_reve_v81_mode(state, slot_id, col_c, mode="ETOUFFEMENT_2DEF")
        seat_e = state.cfg.seat_of_peuple("E")
        if choked_ok and seat_e is not None:
            e_on_reve = any(s == seat_e for s, _d in state.list_defenders_on_reve_case(col_c))
            if e_on_reve:
                if telemetry is not None and hasattr(telemetry, "on_envoutement_attempt"):
                    telemetry.on_envoutement_attempt(
                        state, reserve_empty=(state.alteration_reserve <= 0)
                    )
                if (
                    state.alteration_reserve > 0
                    and not state.has_machine_alteration(rm_i, mt_i)
                    and verb_alterer(state, rm_i, mt_i, telemetry=telemetry)
                    and telemetry is not None
                    and hasattr(telemetry, "on_envoutement")
                ):
                    telemetry.on_envoutement(state, rm_i, mt_i)
        state._continuation.append(("V9_REVE_PT2_3_4", col_c, r_num, False, distinct_peoples))
        return

    if tag == "APPLY_ENVOUTEMENT_4_4":
        rm, mt = int(choice[0]), int(choice[1])
        if (
            verb_alterer(state, rm, mt, telemetry=telemetry)
            and telemetry is not None
            and hasattr(telemetry, "on_envoutement")
        ):
            telemetry.on_envoutement(state, rm, mt)
        return

    if tag == "APPLY_REVE_INHALATION_4_4":
        slot_idx, r_num = int(item[1]), int(item[2])
        do_inhale = choice == "INHALER"
        if telemetry is not None and hasattr(telemetry, "on_inhalation_choice"):
            telemetry.on_inhalation_choice(state, f"R{r_num}", inhaled=do_inhale)
        if do_inhale:
            # Retourner tous les Défenseurs du Rêve en main avant de retirer le Rêve de la colonne 1
            defs_on_c1 = list(state.list_defenders_on_reve_case(1))
            for s, d_idx in defs_on_c1:
                state.remove_player_defender(s, d_idx)
            if defs_on_c1:
                _phys_ops(state, telemetry, len(defs_on_c1))
            state.root_tile_on_frontier(slot_idx)
            _phys_ops(state, telemetry, 1)
        return

    if tag == "APPLY_PATRON_DEMONTAGE_5_8":
        t_ray = int(item[1])
        slot_idx = int(choice)
        tid = state.cfg.lisiere_slots[slot_idx]
        state.dismantle_active_tile_to_recto(slot_idx)
        state.increment_patron_dismantled_this_turn()
        if state.cfg.is_v90:
            state.clear_patron_figurine()
            state.return_cards_directly_to_bag((CARD_PATRON,))
            _phys_ops(state, telemetry, 2)
            if telemetry is not None:
                if hasattr(telemetry, "on_patron_dismantle"):
                    telemetry.on_patron_dismantle(state, t_ray, tid)
                if hasattr(telemetry, "on_v9_patron_sanction"):
                    telemetry.on_v9_patron_sanction(state, t_ray, dismantled_tid=tid)
            return
        state.move_patron_figurine_to_screen(t_ray)
        _phys_ops(state, telemetry, 2)
        if telemetry is not None and hasattr(telemetry, "on_patron_dismantle"):
            telemetry.on_patron_dismantle(state, t_ray, tid)
        return

    if tag == "APPLY_ACCALMIE_6_1":
        seat = int(item[1])
        state.mark_seat_acted_accalmie(seat)
        act = choice[0]
        if telemetry is not None and hasattr(telemetry, "on_accalmie_action"):
            telemetry.on_accalmie_action(state, seat, choice)
        if act == "PASSER":
            return
        if act == "INFILTRER_SABOTAGE":
            r, p, d_idx = int(choice[1]), int(choice[2]), int(choice[3])
            ok = state.infiltrate_defender_to_bag(seat, d_idx)
            assert ok, f"Infiltration saboteur illégale : siège={seat}, def={d_idx}"
            _phys_ops(state, telemetry, 1)
            if telemetry is not None and hasattr(telemetry, "on_v9_saboteur_infiltrated"):
                telemetry.on_v9_saboteur_infiltrated(state, seat, r, p)
            return
        if act == "POSER_PIEGE_R":
            r, p = int(choice[1]), int(choice[2])
            state.place_r_trap(r, p)
            _phys_ops(state, telemetry, 1)
            if telemetry is not None and hasattr(telemetry, "on_v9_r_trap_placed"):
                telemetry.on_v9_r_trap_placed(state, r, p, moved=False)
            return
        if act == "DEPLACER_PIEGE_R":
            sr, sp, dr, dp = int(choice[1]), int(choice[2]), int(choice[3]), int(choice[4])
            state.move_r_trap(sr, sp, dr, dp)
            _phys_ops(state, telemetry, 1)
            if telemetry is not None and hasattr(telemetry, "on_v9_r_trap_placed"):
                telemetry.on_v9_r_trap_placed(state, dr, dp, moved=True)
            return
        if act == "POSER_PIEGE_PERSO":
            r, p = int(choice[1]), int(choice[2])
            state.set_parcel_piege(r, p, PIEGE_ACTIF)
            _phys_ops(state, telemetry, 1)
            return
        if act == "POSER_CROC":
            r, p = int(choice[1]), int(choice[2])
            state.set_croc_parcel(r, p)
            _phys_ops(state, telemetry, 1)
            return
        if act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
            slot_idx, r, p = int(choice[1]), int(choice[2]), int(choice[3])
            ret = state.return_one_standing_defender_from_parcel(r, p)
            assert ret is not None
            state.root_tile_on_frontier(slot_idx)
            _phys_ops(state, telemetry, 2)
            return
        raise ValueError(f"Action d'Accalmie inconnue : {choice!r}")

    if tag == "APPLY_EFFECT_RESUME":
        slot_id, prof, resume_tag, resume_payload, ctx = item[1], item[2], item[3], item[4], item[5]
        reg = get_tile_registration(slot_id, prof)
        if reg is not None:
            r_ctx = dict(ctx)
            r_ctx["choice"] = choice
            r_ctx["resume_tag"] = resume_tag
            r_ctx["resume_payload"] = resume_payload
            reg.handler(state, HOOK_EFFECT_RESUME, r_ctx)
        return

    raise RuntimeError(f"Tag APPLY inconnu : {tag}")


def _return_builders_to_hand_3_1(
    state: GameState, slot_idx: int, *, telemetry: Any | None = None
) -> None:
    builders = list(state.list_defenders_on_lisiere(slot_idx))
    for s, d_idx in builders:
        state.remove_player_defender(s, d_idx)
    if builders:
        _phys_ops(state, telemetry, len(builders))


def _step_continuation(
    state: GameState,
    *,
    telemetry: Any | None = None,
) -> DecisionRequest | GameOver | None:
    item = state._continuation.pop()
    tag = item[0]

    if tag == "WAIT_DECISION":
        state._continuation.append(item)
        return item[1]

    if tag == "EFFECT_RESUME":
        slot_id, prof, resume_tag, resume_payload, ctx = item[1], item[2], item[3], item[4], item[5]
        choice = _LAST_APPLIED_CHOICE[0]
        _LAST_APPLIED_CHOICE[0] = _PENDING_CHOICE_SENTINEL
        reg = get_tile_registration(slot_id, prof)
        if reg is not None:
            r_ctx = dict(ctx)
            r_ctx["choice"] = choice
            r_ctx["resume_tag"] = resume_tag
            r_ctx["resume_payload"] = resume_payload
            reg.handler(state, HOOK_EFFECT_RESUME, r_ctx)
        return None

    if tag == "RUN_GARDIEN_WINDOW":
        _icon_code, slot_id, ctx = int(item[1]), str(item[2]), dict(item[3])
        if telemetry is not None and hasattr(telemetry, "on_tile_activated"):
            telemetry.on_tile_activated(state, slot_id)
        dispatch_hook(state, HOOK_ICONE, ctx)
        return None

    if tag == "FINISH_GARDIEN_TILT":
        icon_code, _slot_id = int(item[1]), str(item[2])
        g_num, tilted = state.get_gardien_at_case(icon_code)
        if g_num > 0 and not tilted:
            state.set_gardien_tilted(icon_code, True)
            _phys_ops(state, telemetry, 1)
        return None

    if tag == "CONSTRUCT_SINGLE_SLOT":
        slot_idx = int(item[1])
        st, cnt = state.get_lisiere_tile_state(slot_idx)
        if st != LISIERE_UNCONSTRUCTED or cnt < 2:
            return None
        if not is_tile_placeable(state, slot_idx):
            # Construction devenue impossible (§ 8.3.3) : les 2 pions rentrent immédiatement en main
            _return_builders_to_hand_3_1(state, slot_idx, telemetry=telemetry)
            return None
        tid = state.cfg.lisiere_slots[slot_idx]
        fam, gov, num = SYNERGY_META[tid]
        gov_seat = state.cfg.seat_of_peuple(gov)
        assert gov_seat is not None
        distinct_p = len({s for s, _ in state.list_defenders_on_lisiere(slot_idx)}) >= 2

        if fam == FAMILLE_GARDIEN:
            free_icons = tuple(
                ic for ic in _guardian_allowed_cases(state, tid) if state.get_gardien_at_case(ic)[0] == 0
            )
            if state.cfg.is_v90 or len(free_icons) == 1:
                chosen_ic = free_icons[0]
                state.set_gardien_at_case(chosen_ic, num, False)
                state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, 0)
                _phys_ops(state, telemetry, 1)
                _return_builders_to_hand_3_1(state, slot_idx, telemetry=telemetry)
                if telemetry is not None and hasattr(telemetry, "on_tile_constructed"):
                    telemetry.on_tile_constructed(state, tid, loc=("ICONE", chosen_ic))
                if state.cfg.is_v90 and distinct_p:
                    state._continuation.append(
                        (
                            "V9_LIGHT_TRIGGER",
                            V9_TRIG_ENTRAIDE,
                            {"source": "CONSTRUCTION", "slot_id": tid},
                        )
                    )
                return None
            req_g = DecisionRequest(
                decideur=gov_seat,
                decision_type=DEC_CHOIX_CASE_GARDIEN,
                options=free_icons,
                context={"tour": state.tour, "tile_id": tid, "slot_idx": slot_idx},
            )
            _push_seq(
                state,
                (("WAIT_DECISION", req_g), ("APPLY_CHOIX_CASE_GARDIEN", slot_idx, num)),
            )
            return req_g

        if fam == FAMILLE_REVE:
            dst_col = _rightmost_free_reve_column(state)
            assert dst_col is not None
            state.set_reve_num_at_col(dst_col, num)
            state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, 0)
            _phys_ops(state, telemetry, 1)
            _return_builders_to_hand_3_1(state, slot_idx, telemetry=telemetry)
            if telemetry is not None and hasattr(telemetry, "on_tile_constructed"):
                telemetry.on_tile_constructed(state, tid, loc=("COLONNE", dst_col))
            if state.cfg.is_v90 and distinct_p:
                state._continuation.append(
                    (
                        "V9_LIGHT_TRIGGER",
                        V9_TRIG_ENTRAIDE,
                        {"source": "CONSTRUCTION", "slot_id": tid},
                    )
                )
            return None

        # FAMILLE_CROISSANCE (Nid)
        nid_parcels = list_nid_placement_parcels(state, slot_idx)
        if len(nid_parcels) == 1:
            nr, np = nid_parcels[0]
            state.set_parcel_nid(nr, np, num, False)
            state.set_lisiere_tile_state(slot_idx, LISIERE_CONSTRUCTED, 0)
            _phys_ops(state, telemetry, 1)
            _return_builders_to_hand_3_1(state, slot_idx, telemetry=telemetry)
            if telemetry is not None and hasattr(telemetry, "on_tile_constructed"):
                telemetry.on_tile_constructed(state, tid, loc=("FORET", nr, np))
            if state.cfg.is_v90 and distinct_p:
                state._continuation.append(
                    (
                        "V9_LIGHT_TRIGGER",
                        V9_TRIG_ENTRAIDE,
                        {"source": "CONSTRUCTION", "slot_id": tid},
                    )
                )
            return None
        req_n = DecisionRequest(
            decideur=gov_seat,
            decision_type=DEC_PLACEMENT_NID_3_1,
            options=nid_parcels,
            context={"tour": state.tour, "tile_id": tid, "slot_idx": slot_idx},
        )
        _push_seq(state, (("WAIT_DECISION", req_n), ("APPLY_PLACEMENT_NID_3_1", slot_idx, num)))
        return req_n

    if tag == "FINISH_STEP_3_CAMPEMENT_AND_ORPHANS":
        # 2. Le Campement (2/2 Défenseurs -> Semer 1 Sabotage au sac sans icône, retour en main)
        camp_defs = list(state.list_defenders_on_depot())
        if len(camp_defs) == CAMPEMENT_CAP and state.campement_sabotage_stock >= 1:
            verb_semer_au_sac(state, 1, telemetry=telemetry)
            for s, d_idx in camp_defs:
                state.remove_player_defender(s, d_idx)
            _phys_ops(state, telemetry, len(camp_defs))
            if telemetry is not None and hasattr(telemetry, "on_campement_activated"):
                telemetry.on_campement_activated(state)
        elif camp_defs:
            for s, d_idx in camp_defs:
                state.remove_player_defender(s, d_idx)
            _phys_ops(state, telemetry, len(camp_defs))
            if telemetry is not None and hasattr(telemetry, "on_orphan_returned"):
                telemetry.on_orphan_returned(state, count=len(camp_defs))

        # 3. Orphelins 1/2 sur frontières Recto -> retour immédiat en main
        orphans = 0
        for slot_idx in range(len(state.cfg.lisiere_slots)):
            rem_b = list(state.list_defenders_on_lisiere(slot_idx))
            for s, d_idx in rem_b:
                state.remove_player_defender(s, d_idx)
                orphans += 1
        if orphans > 0:
            _phys_ops(state, telemetry, orphans)
            if telemetry is not None and hasattr(telemetry, "on_orphan_returned"):
                telemetry.on_orphan_returned(state, count=orphans)

        state.step = STEP_4_1_ENGAGEMENT
        return None

    if tag == "FINISH_STEP_4_1_ENGAGEMENT":
        _resolve_engagement_1a_1b_1c(state, telemetry=telemetry)
        state.step = STEP_4_2_SABOTAGES
        return None

    if tag == "RESOLVE_NID_ECLOSION":
        m_num = int(item[1])
        pos = state.get_nid_position(m_num)
        if pos is None or pos[2]:
            return None
        nid_r, nid_p, _ = pos
        seat_i = state.cfg.seat_of_peuple("I")
        assert seat_i is not None
        # Parcelles éligibles : propre parcelle ou adjacente survivante du même rayon (Routes sautées)
        dst_parcels: list[tuple[int, int]] = [(nid_r, nid_p)]
        p_b = state.next_non_razed_towards_border(nid_r, nid_p)
        if p_b is not None:
            dst_parcels.append((nid_r, p_b))
        p_h = state.next_non_razed_towards_heart(nid_r, nid_p)
        if p_h is not None:
            dst_parcels.append((nid_r, p_h))

        if state.essaim_reserve > 0:
            if len(dst_parcels) == 1:
                verb_pondre_k(state, nid_r, nid_p, 1, telemetry=telemetry)
                state.set_nid_activated(m_num, True)
                state._continuation.append(("AFTER_NID_ECLOSION", m_num, nid_r, nid_p))
                return None
            opts_e = tuple(("PONDRE_RESERVE", r, p) for r, p in dst_parcels)
        else:
            # Réserve vide : I peut prélever 1 Insecte sur une autre parcelle du plateau (§ 11.2 Pondre k)
            reloc_opts: list[tuple[Any, ...]] = [("PASSER_RESERVE_VIDE",)]
            for dr, dp in dst_parcels:
                for sr in range(state.cfg.n_players):
                    for sp in range(1, state.cfg.p_max + 1):
                        if (sr, sp) != (dr, dp) and state.get_parcel_insectes(sr, sp) > 0:
                            reloc_opts.append(("PRELEVER_ET_PONDRE", dr, dp, sr, sp))
            if len(reloc_opts) == 1:
                state.set_nid_activated(m_num, True)
                state._continuation.append(("AFTER_NID_ECLOSION", m_num, nid_r, nid_p))
                return None
            opts_e = tuple(reloc_opts)

        if telemetry is not None and hasattr(telemetry, "on_eclosion_options_offered"):
            telemetry.on_eclosion_options_offered(
                state, m_num, has_adjacent=(len(dst_parcels) > 1)
            )
        req_ec = DecisionRequest(
            decideur=seat_i,
            decision_type=DEC_ECLOSION_NID_4_3A,
            options=opts_e,
            context={"tour": state.tour, "tile_id": f"M{m_num}", "ray": nid_r, "p": nid_p},
        )
        _push_seq(
            state,
            (("WAIT_DECISION", req_ec), ("APPLY_ECLOSION_NID_4_3A", m_num, nid_r, nid_p)),
        )
        return req_ec

    if tag == "AFTER_NID_ECLOSION":
        m_num, nid_r, nid_p = int(item[1]), int(item[2]), int(item[3])
        slot_id = f"M{m_num}"
        if telemetry is not None and hasattr(telemetry, "on_tile_activated"):
            telemetry.on_tile_activated(state, slot_id)
        dispatch_hook(
            state, HOOK_ECLOSION, {"slot_id": slot_id, "ray": nid_r, "p": nid_p}
        )
        if not state.cfg.is_v90:
            _schedule_light_icon(
                state,
                TRIG_INSECTE,
                event_ctx={"source": "ECLOSION", "slot_id": slot_id, "ray": nid_r, "p": nid_p},
                telemetry=telemetry,
            )
        return None

    if tag == "HARCELEMENT_LOOP":
        seat_i = state.cfg.seat_of_peuple("I")
        if seat_i is None:
            state.step = STEP_4_4_REVES
            return None
        h_opts: list[tuple[Any, ...]] = [("PASSER",)]
        for r in _ordered_seats_m_to_o(state):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                col = state.get_machine_engaged_col(r, mt)
                if col == 0 or state.is_machine_harcelee_this_turn(r, mt):
                    continue
                pos, st, _ = state.get_machine_pos_status(r, mt)
                if st == MACHINE_STATUS_RETIRED or state.get_parcel_insectes(r, pos) <= 0:
                    continue
                if col > 1:
                    h_opts.append(("HARCELER", r, mt, col - 1))
                if col < TRACK_LEN:
                    h_opts.append(("HARCELER", r, mt, col + 1))
        if len(h_opts) == 1:
            state.step = STEP_4_4_REVES
            return None
        req_h = DecisionRequest(
            decideur=seat_i,
            decision_type=DEC_HARCELEMENT_4_3B,
            options=tuple(h_opts),
            context={"tour": state.tour},
        )
        _push_seq(state, (("WAIT_DECISION", req_h), ("APPLY_HARCELEMENT_4_3B",)))
        return req_h

    if tag == "REVE_PT1_ENVOUTEMENT":
        col_c, r_num, choked = int(item[1]), int(item[2]), tuple(item[3])
        state._continuation.append(("REVE_PT2_3_4_5", col_c, r_num))
        seat_e = state.cfg.seat_of_peuple("E")
        if seat_e is not None and choked:
            e_on_reve = any(s == seat_e for s, _d in state.list_defenders_on_reve_case(col_c))
            if e_on_reve:
                if telemetry is not None and hasattr(telemetry, "on_envoutement_attempt"):
                    telemetry.on_envoutement_attempt(
                        state, reserve_empty=(state.alteration_reserve <= 0)
                    )
                if state.alteration_reserve > 0:
                    eligible = tuple(
                        (rm, mt) for rm, mt in choked if not state.has_machine_alteration(rm, mt)
                    )
                    if len(eligible) == 1:
                        if (
                            verb_alterer(state, eligible[0][0], eligible[0][1], telemetry=telemetry)
                            and telemetry is not None
                            and hasattr(telemetry, "on_envoutement")
                        ):
                            telemetry.on_envoutement(state, eligible[0][0], eligible[0][1])
                    elif len(eligible) > 1:
                        req_env = DecisionRequest(
                            decideur=seat_e,
                            decision_type=DEC_ENVOUTEMENT_4_4,
                            options=eligible,
                            context={"tour": state.tour, "col": col_c, "tile_id": f"R{r_num}"},
                        )
                        _push_seq(
                            state, (("WAIT_DECISION", req_env), ("APPLY_ENVOUTEMENT_4_4",))
                        )
                        return req_env
        return None

    if tag == "REVE_PT2_3_4_5":
        _init_col, r_num = int(item[1]), int(item[2])
        slot_id = f"R{r_num}"
        cur_col = state.find_reve_column(r_num)
        if cur_col is None:
            return None
        # Point 2 : Fenêtre « Rêve »
        if telemetry is not None and hasattr(telemetry, "on_tile_activated"):
            telemetry.on_tile_activated(state, slot_id)
        dispatch_hook(state, HOOK_REVE_PT2, {"slot_id": slot_id, "col": cur_col})
        state._continuation.append(("REVE_PT3_4_5", r_num))
        return None

    if tag == "REVE_PT3_4_5":
        r_num = int(item[1])
        slot_id = f"R{r_num}"
        cur_col = state.find_reve_column(r_num)
        if cur_col is None:
            return None

        # Point 3 : Dérive obligatoire (§ 8.4 Temps 4 point 3)
        has_chant = state.is_chant_on_reve_case(cur_col)
        rem_markers = state.count_markers_on_column(cur_col)
        new_col = cur_col
        if has_chant:
            dst_pm: int | None = None
            for c_left in range(cur_col - 1, 0, -1):
                if state.get_reve_num_at_col(c_left) == 0:
                    dst_pm = c_left
                    break
            if dst_pm is not None:
                jumped_reve = (cur_col - dst_pm) > 1
                left_occupied = rem_markers > 0
                verb_glisser_reve(state, cur_col, dst_pm, telemetry=telemetry)
                new_col = dst_pm
                if telemetry is not None and hasattr(telemetry, "on_passe_muraille_drift"):
                    telemetry.on_passe_muraille_drift(
                        state,
                        slot_id,
                        src_col=cur_col,
                        dst_col=dst_pm,
                        jumped_reve=jumped_reve,
                        left_occupied_col=left_occupied,
                    )
            elif telemetry is not None and hasattr(telemetry, "on_passe_muraille_drift"):
                telemetry.on_passe_muraille_drift(
                    state,
                    slot_id,
                    src_col=cur_col,
                    dst_col=cur_col,
                    jumped_reve=False,
                    left_occupied_col=False,
                )
        elif rem_markers == 0 and cur_col > 1:
            if state.cfg.v81_ordinary_drift_jumps_reves:
                for c_left in range(cur_col - 1, 0, -1):
                    if state.get_reve_num_at_col(c_left) == 0:
                        verb_glisser_reve(state, cur_col, c_left, telemetry=telemetry)
                        new_col = c_left
                        break
            elif state.get_reve_num_at_col(cur_col - 1) == 0:
                verb_glisser_reve(state, cur_col, cur_col - 1, telemetry=telemetry)
                new_col = cur_col - 1

        dispatch_hook(state, HOOK_REVE_PT3, {"slot_id": slot_id, "col": new_col})
        state._continuation.append(("REVE_PT5_CLOSE", r_num))

        # Point 4 : Inhalation en colonne 1 uniquement (§ 8.4 Temps 4 point 4)
        if new_col == 1:
            slot_idx = state.find_lisiere_slot_by_tile_id(slot_id)
            assert slot_idx is not None
            if state.cfg.v81_auto_inhale_col1:
                defs_c1 = list(state.list_defenders_on_reve_case(1))
                for s, d_idx in defs_c1:
                    state.remove_player_defender(s, d_idx)
                if defs_c1:
                    _phys_ops(state, telemetry, len(defs_c1))
                state.root_tile_on_frontier(slot_idx)
                _phys_ops(state, telemetry, 1)
                return None
            gov = SYNERGY_META[slot_id][1]
            gov_seat = state.cfg.seat_of_peuple(gov)
            assert gov_seat is not None
            req_inh = DecisionRequest(
                decideur=gov_seat,
                decision_type=DEC_REVE_INHALATION_4_4,
                options=("INHALER", "MAINTENIR_COL_1"),
                context={"tour": state.tour, "tile_id": slot_id, "slot_idx": slot_idx},
            )
            _push_seq(
                state,
                (("WAIT_DECISION", req_inh), ("APPLY_REVE_INHALATION_4_4", slot_idx, r_num)),
            )
            return req_inh
        return None

    if tag == "REVE_PT5_CLOSE":
        r_num = int(item[1])
        slot_id = f"R{r_num}"
        cur_col = state.find_reve_column(r_num)
        if cur_col is not None:
            defs_rem = list(state.list_defenders_on_reve_case(cur_col))
            for s, d_idx in defs_rem:
                state.remove_player_defender(s, d_idx)
            if defs_rem:
                _phys_ops(state, telemetry, len(defs_rem))
        _schedule_light_icon(
            state, TRIG_REVE, event_ctx={"slot_id": slot_id}, telemetry=telemetry
        )
        return None

    if tag == "REVE_V81_PT2_3_4":
        _init_col, r_num, mode_derive = int(item[1]), int(item[2]), bool(item[3])
        slot_id = f"R{r_num}"
        cur_col = state.find_reve_column(r_num)
        if cur_col is None:
            return None
        # Point 2 : Fenêtre « Rêve »
        if telemetry is not None and hasattr(telemetry, "on_tile_activated"):
            telemetry.on_tile_activated(state, slot_id)
        dispatch_hook(state, HOOK_REVE_PT2, {"slot_id": slot_id, "col": cur_col})
        state._continuation.append(("REVE_V81_PT3_4", r_num, mode_derive))
        return None

    if tag == "REVE_V81_PT3_4":
        r_num, mode_derive = int(item[1]), bool(item[2])
        slot_id = f"R{r_num}"
        cur_col = state.find_reve_column(r_num)
        if cur_col is None:
            return None

        # Point 3 : Dérive (uniquement en Mode Dérive § 8.5 Temps 4 pt 3)
        if mode_derive:
            if cur_col == 1:
                defs_c1 = list(state.list_defenders_on_reve_case(1))
                for s, d_idx in defs_c1:
                    state.remove_player_defender(s, d_idx)
                if defs_c1:
                    _phys_ops(state, telemetry, len(defs_c1))
                slot_idx = state.find_lisiere_slot_by_tile_id(slot_id)
                assert slot_idx is not None
                state.root_tile_on_frontier(slot_idx)
                _phys_ops(state, telemetry, 1)
                if telemetry is not None and hasattr(telemetry, "on_inhalation_choice"):
                    telemetry.on_inhalation_choice(state, slot_id, inhaled=True)
                if telemetry is not None and hasattr(telemetry, "on_reve_auto_repousse_col1"):
                    telemetry.on_reve_auto_repousse_col1(state, slot_id)
            elif state.get_reve_num_at_col(cur_col - 1) == 0:
                verb_glisser_reve(state, cur_col, cur_col - 1, telemetry=telemetry)

        final_col = state.find_reve_column(r_num)
        dispatch_hook(state, HOOK_REVE_PT3, {"slot_id": slot_id, "col": final_col or 0})

        # Point 4 : Clôture (retour immédiat en main + icône Rêve)
        if final_col is not None:
            defs_rem = list(state.list_defenders_on_reve_case(final_col))
            for s, d_idx in defs_rem:
                state.remove_player_defender(s, d_idx)
            if defs_rem:
                _phys_ops(state, telemetry, len(defs_rem))
        _schedule_light_icon(
            state, TRIG_REVE, event_ctx={"slot_id": slot_id}, telemetry=telemetry
        )
        return None

    if tag == "ATTACK_PT7_8_9":
        m_ray, m_type, t_ray, trees_felled, icon_to_light = (
            int(item[1]),
            int(item[2]),
            int(item[3]),
            int(item[4]),
            int(item[5]),
        )
        # Empiler d'abord Point 9, puis Point 8, puis Point 7 pour exécuter 7 -> 8 -> 9 !
        state._continuation.append(("ATTACK_PT9_FINISH", m_ray, m_type))
        state._continuation.append(("ATTACK_PT8_PATRON", t_ray, trees_felled))
        if icon_to_light > 0:
            _schedule_light_icon(
                state,
                icon_to_light,
                event_ctx={"m_ray": m_ray, "m_type": m_type, "target_ray": t_ray},
                telemetry=telemetry,
            )
        return None

    if tag == "ATTACK_PT8_PATRON":
        t_ray, trees_felled = int(item[1]), int(item[2])
        if trees_felled >= 1 and state.patron_figurine_ray == t_ray:
            peuple_t = state.cfg.peuples[t_ray]
            active_slots_t = tuple(
                idx
                for idx, tid in enumerate(state.cfg.lisiere_slots)
                if SYNERGY_META[tid][1] == peuple_t
                and state.get_lisiere_tile_state(idx)[0] == LISIERE_CONSTRUCTED
            )
            if len(active_slots_t) == 0:
                state.move_patron_figurine_to_screen(t_ray)
                _phys_ops(state, telemetry, 1)
                return None
            if len(active_slots_t) == 1:
                tid = state.cfg.lisiere_slots[active_slots_t[0]]
                state.dismantle_active_tile_to_recto(active_slots_t[0])
                state.increment_patron_dismantled_this_turn()
                state.move_patron_figurine_to_screen(t_ray)
                _phys_ops(state, telemetry, 2)
                if telemetry is not None and hasattr(telemetry, "on_patron_dismantle"):
                    telemetry.on_patron_dismantle(state, t_ray, tid)
                return None
            req_pat = DecisionRequest(
                decideur=t_ray,
                decision_type=DEC_PATRON_DEMONTAGE_5_8,
                options=active_slots_t,
                context={"tour": state.tour, "ray": t_ray},
            )
            _push_seq(
                state,
                (("WAIT_DECISION", req_pat), ("APPLY_PATRON_DEMONTAGE_5_8", t_ray)),
            )
            return req_pat
        return None

    if tag == "ATTACK_PT9_FINISH":
        m_ray, m_type = int(item[1]), int(item[2])
        if state.get_machine_engaged_col(m_ray, m_type) != 0:
            state.release_machine_marker_to_discard(m_ray, m_type)
            _phys_ops(state, telemetry, 1)
        state.mark_machine_attacked_this_turn(m_ray, m_type)
        return None

    # --- Continuations V9.0 (allumages séquentiels, 4.A engagement, passage unique 1 -> 6) ---
    if tag == "V9_LIGHT_TRIGGER":
        v9_trig, ev_ctx = int(item[1]), dict(item[2])
        _schedule_light_v9_trigger(state, v9_trig, event_ctx=ev_ctx, telemetry=telemetry)
        return None

    if tag == "V9_4A_ENGAGE_AND_DISPATCH":
        for s in _ordered_seats_m_to_o(state):
            c, d1, _d2, _, _ = state.get_player_hand(s)
            if 1 <= c <= 12:
                mr, mt = unpack_machine_card(c)
                _pos, st, _ = state.get_machine_pos_status(mr, mt)
                if st != MACHINE_STATUS_RETIRED:
                    state.engage_machine_on_column(mr, mt, d1, MARKER_MACHINE_TOKEN)
                    _phys_ops(state, telemetry, 1)
                else:
                    state.mark_machine_token_boxed(mr, mt)
                    _phys_ops(state, telemetry, 1)
                state.set_player_hand(s, CARD_NONE, 0, 0)
            elif is_saboteur_card(c):
                state.set_player_hand(s, c, 0, 0)
            else:
                state.set_player_hand(s, CARD_NONE, 0, 0)
        if telemetry is not None and hasattr(telemetry, "on_after_engagement_markers"):
            telemetry.on_after_engagement_markers(state)
        state.step = STEP_4_2_SABOTAGES
        return None

    if tag == "V9_PASSAGE_COL":
        col_c = int(item[1])
        if col_c > TRACK_LEN:
            state.finalize_duel_consecutive_blocks_end_of_step5()
            if state.all_cols_flipped():
                return apply_repousse_finale(state, cause_fin=CAUSE_TOUR_7, telemetry=telemetry)
            state.step = STEP_6_1_ACCALMIE
            return None
        _push_seq(
            state,
            (
                ("V9_COL_B1_REVE", col_c),
                ("V9_COL_B2_STRIKES", col_c),
                ("V9_COL_B3_CLEANUP", col_c),
                ("V9_PASSAGE_COL", col_c + 1),
            ),
        )
        return None

    if tag == "V9_COL_B1_REVE":
        col_c = int(item[1])
        r_num = state.get_reve_num_at_col(col_c)
        if r_num <= 0:
            return None
        defs_here = list(state.list_defenders_on_reve_case(col_c))
        if not defs_here:
            # Rêve non défendu : inactif et ne dérive pas en V9
            return None
        slot_id = f"R{r_num}"
        gov = SYNERGY_META[slot_id][1]
        gov_seat = state.cfg.seat_of_peuple(gov)
        assert gov_seat is not None
        distinct_peoples = len({s for s, _d in defs_here}) >= 2

        active_on_col: list[tuple[int, int]] = []
        for r in _ordered_seats_m_to_o(state):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if state.get_machine_engaged_col(r, mt) == col_c:
                    active_on_col.append((r, mt))

        dispatch_hook(state, HOOK_REVE_PT1, {"slot_id": slot_id, "col": col_c})

        n_defs_r = len(defs_here)
        assert n_defs_r in (1, 2), f"Occupation illégale sur Rêve V9 : {n_defs_r}"
        if n_defs_r == 1:
            if telemetry is not None:
                if hasattr(telemetry, "on_reve_chokes"):
                    telemetry.on_reve_chokes(
                        state, slot_id, col_c, choked_count=0, tambour_present=False
                    )
                if hasattr(telemetry, "on_reve_v81_mode"):
                    telemetry.on_reve_v81_mode(state, slot_id, col_c, mode="DERIVE_1DEF")
            state._continuation.append(("V9_REVE_PT2_3_4", col_c, r_num, True, False))
            return None

        if not active_on_col:
            if telemetry is not None:
                if hasattr(telemetry, "on_reve_chokes"):
                    telemetry.on_reve_chokes(
                        state, slot_id, col_c, choked_count=0, tambour_present=False
                    )
                if hasattr(telemetry, "on_reve_v81_mode"):
                    telemetry.on_reve_v81_mode(state, slot_id, col_c, mode="DERIVE_2DEF_FALLBACK")
            state._continuation.append(("V9_REVE_PT2_3_4", col_c, r_num, True, distinct_peoples))
            return None

        if len(active_on_col) == 1:
            rm, mt = active_on_col[0]
            choked_ok = verb_etouffer(state, rm, mt, telemetry=telemetry)
            if telemetry is not None:
                if hasattr(telemetry, "on_reve_chokes"):
                    telemetry.on_reve_chokes(
                        state,
                        slot_id,
                        col_c,
                        choked_count=(1 if choked_ok else 0),
                        tambour_present=False,
                    )
                if hasattr(telemetry, "on_reve_v81_mode"):
                    telemetry.on_reve_v81_mode(state, slot_id, col_c, mode="ETOUFFEMENT_2DEF")
            seat_e = state.cfg.seat_of_peuple("E")
            if choked_ok and seat_e is not None and any(s == seat_e for s, _d in defs_here):
                if telemetry is not None and hasattr(telemetry, "on_envoutement_attempt"):
                    telemetry.on_envoutement_attempt(
                        state, reserve_empty=(state.alteration_reserve <= 0)
                    )
                if (
                    state.alteration_reserve > 0
                    and not state.has_machine_alteration(rm, mt)
                    and verb_alterer(state, rm, mt, telemetry=telemetry)
                    and telemetry is not None
                    and hasattr(telemetry, "on_envoutement")
                ):
                    telemetry.on_envoutement(state, rm, mt)
            state._continuation.append(("V9_REVE_PT2_3_4", col_c, r_num, False, distinct_peoples))
            return None

        opts_et = tuple(((rm, mt),) for rm, mt in active_on_col)
        req_et = DecisionRequest(
            decideur=gov_seat,
            decision_type=DEC_REVE_ETOUFFER_4_4,
            options=opts_et,
            context={"tour": state.tour, "col": col_c, "tile_id": slot_id, "cap_k": 1},
        )
        _push_seq(
            state,
            (
                ("WAIT_DECISION", req_et),
                ("APPLY_V9_REVE_ETOUFFER", col_c, r_num, distinct_peoples),
            ),
        )
        return req_et

    if tag == "V9_REVE_PT2_3_4":
        _init_col, r_num, mode_derive, distinct_peoples = (
            int(item[1]),
            int(item[2]),
            bool(item[3]),
            bool(item[4]),
        )
        slot_id = f"R{r_num}"
        cur_col = state.find_reve_column(r_num)
        if cur_col is None:
            return None
        if telemetry is not None and hasattr(telemetry, "on_tile_activated"):
            telemetry.on_tile_activated(state, slot_id)
        dispatch_hook(state, HOOK_REVE_PT2, {"slot_id": slot_id, "col": cur_col})

        if mode_derive:
            if cur_col == 1:
                defs_c1 = list(state.list_defenders_on_reve_case(1))
                for s, d_idx in defs_c1:
                    state.remove_player_defender(s, d_idx)
                if defs_c1:
                    _phys_ops(state, telemetry, len(defs_c1))
                slot_idx = state.find_lisiere_slot_by_tile_id(slot_id)
                assert slot_idx is not None
                state.root_tile_on_frontier(slot_idx)
                _phys_ops(state, telemetry, 1)
                if telemetry is not None:
                    if hasattr(telemetry, "on_inhalation_choice"):
                        telemetry.on_inhalation_choice(state, slot_id, inhaled=True)
                    if hasattr(telemetry, "on_reve_auto_repousse_col1"):
                        telemetry.on_reve_auto_repousse_col1(state, slot_id)
            elif state.get_reve_num_at_col(cur_col - 1) == 0:
                verb_glisser_reve(state, cur_col, cur_col - 1, telemetry=telemetry)

        final_col = state.find_reve_column(r_num)
        dispatch_hook(state, HOOK_REVE_PT3, {"slot_id": slot_id, "col": final_col or 0})

        if final_col is not None:
            defs_rem = list(state.list_defenders_on_reve_case(final_col))
            for s, d_idx in defs_rem:
                state.remove_player_defender(s, d_idx)
            if defs_rem:
                _phys_ops(state, telemetry, len(defs_rem))

        if distinct_peoples:
            state._continuation.append(
                ("V9_LIGHT_TRIGGER", V9_TRIG_ENTRAIDE, {"source": "REVE", "slot_id": slot_id})
            )
        return None

    if tag == "V9_COL_B2_STRIKES":
        col_c = int(item[1])
        for r in _ordered_seats_m_to_o(state):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if (
                    state.get_machine_engaged_col(r, mt) == col_c
                    and not state.has_machine_attacked_this_turn(r, mt)
                ):
                    state._continuation.append(("V9_COL_B2_STRIKES", col_c))
                    _resolve_single_machine_attack_v9(state, r, mt, col_c, telemetry=telemetry)
                    return None
        return None

    if tag == "V9_COL_B3_CLEANUP":
        col_c = int(item[1])
        codes: list[int] = []
        for r in _ordered_seats_m_to_o(state):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if state.get_machine_engaged_col(r, mt) == col_c:
                    code = state.release_machine_marker_code(r, mt)
                    if code != CARD_NONE:
                        codes.append(code)
        if codes:
            state.return_cards_directly_to_bag(codes)
            _phys_ops(state, telemetry, 1)
        return None

    if tag == "ATTACK_V9_PATRON":
        t_ray, _do_cr, _tf = int(item[1]), bool(item[2]), int(item[3])
        if state.patron_figurine_ray != t_ray:
            return None
        peuple_t = state.cfg.peuples[t_ray]
        active_slots_t = tuple(
            idx
            for idx, tid in enumerate(state.cfg.lisiere_slots)
            if SYNERGY_META[tid][1] == peuple_t
            and state.get_lisiere_tile_state(idx)[0] == LISIERE_CONSTRUCTED
        )
        if len(active_slots_t) == 0:
            state.clear_patron_figurine()
            state.return_cards_directly_to_bag((CARD_PATRON,))
            _phys_ops(state, telemetry, 1)
            if telemetry is not None and hasattr(telemetry, "on_v9_patron_sanction"):
                telemetry.on_v9_patron_sanction(state, t_ray, dismantled_tid=None)
            return None
        if len(active_slots_t) == 1:
            tid = state.cfg.lisiere_slots[active_slots_t[0]]
            state.dismantle_active_tile_to_recto(active_slots_t[0])
            state.increment_patron_dismantled_this_turn()
            state.clear_patron_figurine()
            state.return_cards_directly_to_bag((CARD_PATRON,))
            _phys_ops(state, telemetry, 2)
            if telemetry is not None:
                if hasattr(telemetry, "on_patron_dismantle"):
                    telemetry.on_patron_dismantle(state, t_ray, tid)
                if hasattr(telemetry, "on_v9_patron_sanction"):
                    telemetry.on_v9_patron_sanction(state, t_ray, dismantled_tid=tid)
            return None
        req_pat = DecisionRequest(
            decideur=t_ray,
            decision_type=DEC_PATRON_DEMONTAGE_5_8,
            options=active_slots_t,
            context={"tour": state.tour, "ray": t_ray},
        )
        _push_seq(
            state,
            (("WAIT_DECISION", req_pat), ("APPLY_PATRON_DEMONTAGE_5_8", t_ray)),
        )
        return req_pat

    if tag == "ATTACK_V9_FINISH":
        m_ray, m_type = int(item[1]), int(item[2])
        state.mark_machine_attacked_this_turn(m_ray, m_type)
        return None

    raise RuntimeError(f"Continuation inconnue : {tag}")


def _resolve_engagement_1a_1b_1c(
    state: GameState,
    *,
    telemetry: Any | None = None,
) -> None:
    """Résout atomiquement les Temps 1a (Le Patron), 1b (Tirages bonus) et 1c (Altérations & marqueurs)."""
    n = state.cfg.n_players
    # (ray, m_type) -> (col_1_6, marker_kind)
    candidates: dict[tuple[int, int], tuple[int, int]] = {}
    revealed_machine_tokens: set[tuple[int, int]] = set()
    patron_holder: int | None = None

    # 1. Machines révélées sous paravent par les joueurs
    for s in range(n):
        c, d1, d2, _, _ = state.get_player_hand(s)
        if 1 <= c <= 12:
            mr, mt = unpack_machine_card(c)
            revealed_machine_tokens.add((mr, mt))
            col = min(d1, d2) if d2 > 0 else d1
            _pos, st, _ = state.get_machine_pos_status(mr, mt)
            if st != MACHINE_STATUS_RETIRED:
                candidates[(mr, mt)] = (col, MARKER_MACHINE_TOKEN)
            else:
                state.push_turn_discard(c)
                _phys_ops(state, telemetry, 1)
            state.set_player_hand(s, CARD_NONE, 0, 0)
        elif c == CARD_PATRON:
            patron_holder = s

    # 1a. Le Patron (Tours 2 à 8, § 8.4 Temps 1a)
    if patron_holder is not None:
        state.set_patron_drawer_seat(patron_holder)
        _c_p, d1_p, d2_p, _, _ = state.get_player_hand(patron_holder)
        state.set_player_hand(patron_holder, CARD_NONE, 0, 0)

        if state.is_ray_razed(patron_holder):
            state.push_turn_discard(CARD_PATRON)
            _phys_ops(state, telemetry, 1)
        else:
            state.set_patron_figurine_at_ray(patron_holder)
            _phys_ops(state, telemetry, 1)

            ab_pos_st = state.get_machine_pos_status(patron_holder, MACHINE_ABATTEUSE)[1]
            bu_pos_st = state.get_machine_pos_status(patron_holder, MACHINE_BULLDOZER)[1]
            ab_avail = (
                ab_pos_st != MACHINE_STATUS_RETIRED
                and (patron_holder, MACHINE_ABATTEUSE) not in revealed_machine_tokens
            )
            bu_avail = (
                bu_pos_st != MACHINE_STATUS_RETIRED
                and (patron_holder, MACHINE_BULLDOZER) not in revealed_machine_tokens
            )

            if state.tour >= 6:
                # Acte 3 : un seul dé retenu (d1_p, déjà choisi parmi 2 si P = O) -> frappe jumelée !
                d_ret = d1_p
                if ab_avail:
                    candidates[(patron_holder, MACHINE_ABATTEUSE)] = (d_ret, MARKER_PATRON_TOKEN)
                else:
                    state.push_turn_discard(CARD_PATRON)
                    _phys_ops(state, telemetry, 1)
                if bu_avail:
                    candidates[(patron_holder, MACHINE_BULLDOZER)] = (d_ret, MARKER_PATRON_DIE)
            else:
                # Acte 2 (Tours 2 à 5) : max -> Abatteuse, min -> Bulldozer
                d_max = max(d1_p, d2_p) if d2_p > 0 else d1_p
                d_min = min(d1_p, d2_p) if d2_p > 0 else d1_p
                if ab_avail:
                    candidates[(patron_holder, MACHINE_ABATTEUSE)] = (d_max, MARKER_PATRON_TOKEN)
                else:
                    state.push_turn_discard(CARD_PATRON)
                    _phys_ops(state, telemetry, 1)
                if bu_avail:
                    candidates[(patron_holder, MACHINE_BULLDOZER)] = (d_min, MARKER_PATRON_DIE)

            if telemetry is not None and hasattr(telemetry, "on_patron_revealed"):
                telemetry.on_patron_revealed(
                    state,
                    patron_holder,
                    ab_engaged=ab_avail,
                    bu_engaged=bu_avail,
                    twin_strike=(state.tour >= 6 and ab_avail and bu_avail),
                )

    # 1c. Tirage(s) bonus : 1 aux Tours 1–5, 2 aux Tours 6–8 (§ 8.5 Temps 1c)
    target_bonus = bonus_draws_for_tour(state.tour)
    if state.cfg.is_v81:
        engaged_bonus = 0
        while engaged_bonus < target_bonus:
            b_card, boxed_cnt = state.draw_from_bag_skipping_razed()
            if boxed_cnt > 0:
                _phys_ops(state, telemetry, boxed_cnt)
            if b_card == CARD_NONE:
                break
            _phys_ops(state, telemetry, 1)
            if 1 <= b_card <= 12:
                mr, mt = unpack_machine_card(b_card)
                _pos, st, _ = state.get_machine_pos_status(mr, mt)
                if st != MACHINE_STATUS_RETIRED and (mr, mt) not in candidates:
                    bd1 = roll_d6(
                        state.cfg.exp_seed,
                        state.cfg.rep_id,
                        SRC_DICE,
                        state.tour,
                        BONUS_DICE_ENTITY_ID + engaged_bonus,
                        0,
                    )
                    bd2 = roll_d6(
                        state.cfg.exp_seed,
                        state.cfg.rep_id,
                        SRC_DICE,
                        state.tour,
                        BONUS_DICE_ENTITY_ID + engaged_bonus,
                        1,
                    )
                    b_col = max(bd1, bd2)
                    _phys_ops(state, telemetry, 2)
                    candidates[(mr, mt)] = (b_col, MARKER_MACHINE_TOKEN)
                    state.record_bonus_draw_info(engaged_bonus, b_card, b_col)
                    engaged_bonus += 1
                    continue
            # Jeton Le Patron, Sabotage, ou machine déjà engagée -> Défausse du tour sans effet
            state.push_turn_discard(b_card)
            _phys_ops(state, telemetry, 1)
    else:
        for b_idx in range(target_bonus):
            b_card, boxed_cnt = state.draw_from_bag_skipping_razed()
            if boxed_cnt > 0:
                _phys_ops(state, telemetry, boxed_cnt)
            if b_card == CARD_NONE:
                continue
            _phys_ops(state, telemetry, 1)
            if 1 <= b_card <= 12:
                mr, mt = unpack_machine_card(b_card)
                _pos, st, _ = state.get_machine_pos_status(mr, mt)
                if st != MACHINE_STATUS_RETIRED and (mr, mt) not in candidates:
                    bd1 = roll_d6(
                        state.cfg.exp_seed,
                        state.cfg.rep_id,
                        SRC_DICE,
                        state.tour,
                        BONUS_DICE_ENTITY_ID + b_idx,
                        0,
                    )
                    bd2 = roll_d6(
                        state.cfg.exp_seed,
                        state.cfg.rep_id,
                        SRC_DICE,
                        state.tour,
                        BONUS_DICE_ENTITY_ID + b_idx,
                        1,
                    )
                    b_col = max(bd1, bd2)
                    _phys_ops(state, telemetry, 2)
                    candidates[(mr, mt)] = (b_col, MARKER_MACHINE_TOKEN)
                    state.record_bonus_draw_info(b_idx, b_card, b_col)
                    continue
            # Jeton Le Patron, Sabotage, ou machine déjà engagée -> Défausse du tour sans effet
            state.push_turn_discard(b_card)
            state.record_bonus_draw_info(b_idx, b_card, 0)
            _phys_ops(state, telemetry, 1)

    # Pose des marqueurs (ordre M -> O, puis Abatteuse -> Bulldozer)
    # V8.1 : les machines altérées s'engagent normalement (Marche arrière à l'Étape 5)
    # V8.0 : les machines altérées sont interceptées dès ce stade
    for r in _ordered_seats_m_to_o(state):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            cand = candidates.get((r, mt))
            if cand is None:
                continue
            col, mk = cand
            if (not state.cfg.is_v81) and state.has_machine_alteration(r, mt):
                # V8.0 uniquement : Recule d'1 parcelle, rend son Altération en réserve, jeton -> Défausse
                verb_reculer(state, r, mt, telemetry=telemetry)
                state.set_machine_alteration(r, mt, False)
                state.alteration_reserve += 1
                if mk == MARKER_MACHINE_TOKEN:
                    state.push_turn_discard(machine_card_code(r, mt))
                elif mk == MARKER_PATRON_TOKEN:
                    state.push_turn_discard(CARD_PATRON)
                state.mark_machine_altered_intercepted_this_turn(r, mt)
                _phys_ops(state, telemetry, 2)
                if telemetry is not None and hasattr(telemetry, "on_alteration_triggered"):
                    telemetry.on_alteration_triggered(state, r, mt)
            else:
                state.engage_machine_on_column(r, mt, col, mk)
                _phys_ops(state, telemetry, 1)

    # Reprendre tous les dés restants (les Sabotages conservés en main attendent Temps 2 sans dés)
    for s in range(n):
        c_rem, _, _, _, _ = state.get_player_hand(s)
        state.set_player_hand(s, c_rem if c_rem == CARD_SABOTAGE else CARD_NONE, 0, 0)

    if telemetry is not None and hasattr(telemetry, "on_after_engagement_markers"):
        telemetry.on_after_engagement_markers(state)


def _advance_main_step(
    state: GameState,
    *,
    telemetry: Any | None = None,
) -> DecisionRequest | GameOver | None:
    n = state.cfg.n_players
    step = state.step

    if step == STEP_GAME_OVER:
        return apply_repousse_finale(state, telemetry=telemetry)

    # --- Mise en place des fondations des Peuples (§ 2.2.8, ordre M -> R -> H -> E -> I -> O) ---
    if step == STEP_0_SETUP:
        seq_setup: list[tuple[Any, ...]] = []
        seat_r = state.cfg.seat_of_peuple("R")
        r_needs_setup = (
            (state.cfg.r_traps_cap > 0 and state.count_r_traps_on_board() == 0)
            if state.cfg.is_v90
            else (state.get_croc_parcel() is None)
        )
        if seat_r is not None and r_needs_setup:
            req_r = DecisionRequest(
                decideur=seat_r,
                decision_type=DEC_SETUP_CROC_FONDATEUR,
                options=tuple(range(1, state.cfg.p_max + 1)),
                context={"ray": seat_r, "v9_founder_trap": state.cfg.is_v90},
            )
            seq_setup.extend((("WAIT_DECISION", req_r), ("APPLY_SETUP_CROC", seat_r)))

        seat_e = state.cfg.seat_of_peuple("E")
        if seat_e is not None and state.count_alterations_on_machines() == 0:
            req_e = DecisionRequest(
                decideur=seat_e,
                decision_type=DEC_SETUP_ALTERATION_FONDATRICE,
                options=(MACHINE_ABATTEUSE, MACHINE_BULLDOZER),
                context={"ray": seat_e},
            )
            seq_setup.extend((("WAIT_DECISION", req_e), ("APPLY_SETUP_ALTERATION", seat_e)))

        seat_i = state.cfg.seat_of_peuple("I")
        if seat_i is not None and state.count_total_insects_on_board() == 0:
            n_founders = 1 if state.cfg.v81_essaim_cap <= 4 else 2
            if n_founders == 1:
                essaim_opts: tuple[tuple[int, ...], ...] = tuple(
                    (p,) for p in range(1, state.cfg.p_max + 1)
                )
            else:
                essaim_opts = tuple(
                    (p1, p2)
                    for p1 in range(1, state.cfg.p_max + 1)
                    for p2 in range(p1, state.cfg.p_max + 1)
                )
            req_i = DecisionRequest(
                decideur=seat_i,
                decision_type=DEC_SETUP_ESSAIM_FONDATEUR,
                options=essaim_opts,
                context={"ray": seat_i, "count": n_founders},
            )
            seq_setup.extend((("WAIT_DECISION", req_i), ("APPLY_SETUP_ESSAIM", seat_i)))

        state.setup_done = True
        state.step = STEP_1_2_DEAL
        if seq_setup:
            _push_seq(state, seq_setup)
        return None

    # --- Étape 1 : Pioche, dés secrets et Vigie (§ 8.1 V8 / § 8.2 V9) ---
    if step == STEP_1_2_DEAL:
        if state.cfg.is_v90:
            dealt_ops = 0
            for s in _ordered_seats_m_to_o(state):
                while True:
                    c, boxed = state.draw_from_bag_skipping_razed()
                    dealt_ops += boxed
                    if c == CARD_PATRON:
                        if not state.is_ray_razed(s):
                            state.set_patron_figurine_at_ray(s)
                            dealt_ops += 2  # +1 pioche du Patron +1 pose devant le rayon
                            if telemetry is not None and hasattr(telemetry, "on_v9_patron_drawn"):
                                telemetry.on_v9_patron_drawn(state, s)
                            continue
                        # Arbitrage A4 : rayon s rasé -> repiocher d'abord, puis remettre Le Patron au sac
                        c2, boxed2 = state.draw_from_bag_skipping_razed()
                        dealt_ops += boxed2
                        state.return_cards_directly_to_bag((CARD_PATRON,))
                        dealt_ops += 1
                        c = c2
                    if is_saboteur_card(c):
                        owner_s, owner_d = unpack_saboteur_card(c)
                        state.set_saboteur_drawn_to_paravent(owner_s, owner_d)
                        if telemetry is not None and hasattr(telemetry, "on_v9_saboteur_drawn"):
                            telemetry.on_v9_saboteur_drawn(state, s, owner_s)
                    state.set_player_hand(s, c, 0, 0)
                    if c != CARD_NONE:
                        dealt_ops += 1
                    break
            _phys_ops(state, telemetry, dealt_ops)
            state.step = STEP_1_3_DICE
            return None

        dealt = 0
        boxed_total = 0
        for s in _ordered_seats_m_to_o(state):
            c, boxed = state.draw_from_bag_skipping_razed()
            state.set_player_hand(s, c, 0, 0)
            boxed_total += boxed
            if c != CARD_NONE:
                dealt += 1
        _phys_ops(state, telemetry, dealt + boxed_total)
        state.step = STEP_1_3_DICE
        return None

    if step == STEP_1_3_DICE:
        dice_ops = 0
        is_act3 = state.tour >= 6
        for s in range(n):
            c, _, _, _, _ = state.get_player_hand(s)
            peuple_code = state.cfg.peuples[s]
            peuple_id = PEUPLE_TO_ID[peuple_code]
            d1 = roll_d6(state.cfg.exp_seed, state.cfg.rep_id, SRC_DICE, state.tour, peuple_id, 0)
            want_two = (
                (state.cfg.accessories_enabled and peuple_code == "O")
                if state.cfg.is_v90
                else ((not is_act3) or (state.cfg.accessories_enabled and peuple_code == "O"))
            )
            if want_two:
                d2 = roll_d6(
                    state.cfg.exp_seed, state.cfg.rep_id, SRC_DICE, state.tour, peuple_id, 1
                )
                dice_ops += 2
            else:
                d2 = 0
                dice_ops += 1
            state.set_player_hand(s, c, d1, d2)
        _phys_ops(state, telemetry, dice_ops)
        state.step = STEP_1_4_VIGIE
        return None

    if step == STEP_1_4_VIGIE:
        seat_o = state.cfg.seat_of_peuple("O")
        state.step = STEP_2_1_DEF1
        if seat_o is not None and state.cfg.accessories_enabled:
            surv = tuple(r for r in range(n) if not state.is_ray_razed(r))
            if len(surv) > 1:
                req_v = DecisionRequest(
                    decideur=seat_o,
                    decision_type=DEC_OISEAU_VIGIE_1_3,
                    options=surv,
                    context={"tour": state.tour, "current_vigie_ray": state.vigie_ray},
                )
                _push_seq(state, (("WAIT_DECISION", req_v), ("APPLY_VIGIE_MOVE", seat_o)))
                return req_v
        return None

    # --- Étape 2 : Pose muette (§ 8.2 V8 / § 8.3 V9) ---
    if step == STEP_2_1_DEF1:
        if state.cfg.is_v90:
            for s in range(n):
                hand_inds = state.hand_defenders_indices(s)
                in_sab = state.player_has_defender_in_sabotage_cycle(s)
                needs_wave1 = (len(hand_inds) == 2) or (len(hand_inds) == 1 and in_sab)
                if needs_wave1:
                    opts_1 = list_legal_targets(state, s, is_first_defender=True)
                    if not opts_1:
                        continue
                    req_1 = DecisionRequest(
                        decideur=s,
                        decision_type=DEC_POSE_DEFENSEUR_1,
                        options=opts_1,
                        context={"tour": state.tour, "step": "2.1"},
                    )
                    _push_seq(state, (("WAIT_DECISION", req_1), ("APPLY_STEP2_DEF1", s)))
                    return req_1
            advance_step2_to_2_2(state)
            return None

        for s in range(n):
            if state.get_player_def_loc_raw(s, 0) == 0:
                if (
                    not state.cfg.is_v81_or_v90
                    and state.cfg.accessories_enabled
                    and state.cfg.peuples[s] == "H"
                    and state.get_humain_chaman_archetype(0) == CHAMAN_NONE
                ):
                    req_ch = DecisionRequest(
                        decideur=s,
                        decision_type=DEC_HUMAIN_CHAMAN_2_1,
                        options=(CHAMAN_TAMBOUR, CHAMAN_CHANT),
                        context={"tour": state.tour, "step": "2.1"},
                    )
                    _push_seq(
                        state, (("WAIT_DECISION", req_ch), ("APPLY_HUMAIN_CHAMAN_2_1", s))
                    )
                    return req_ch
                opts_1 = list_legal_targets(state, s, is_first_defender=True) or (
                    ("PASSER_IMPASSE",),
                )
                if opts_1 == (("PASSER_IMPASSE",),):
                    continue
                req_1 = DecisionRequest(
                    decideur=s,
                    decision_type=DEC_POSE_DEFENSEUR_1,
                    options=opts_1,
                    context={"tour": state.tour, "step": "2.1"},
                )
                _push_seq(state, (("WAIT_DECISION", req_1), ("APPLY_STEP2_DEF1", s)))
                return req_1
        advance_step2_to_2_2(state)
        return None

    if step == STEP_2_2_DEF2:
        if state.cfg.is_v90:
            # V9 : 2e vague simultanée définitive directe (0 Réflexion, 0 révision)
            for s in range(n):
                if state.next_hand_defender_idx(s) is not None:
                    raw_t = list_legal_targets(state, s, is_first_defender=False)
                    if not raw_t:
                        continue
                    req_2 = DecisionRequest(
                        decideur=s,
                        decision_type=DEC_POSE_DEFENSEUR_2,
                        options=raw_t,
                        context={"tour": state.tour, "step": "2.2"},
                    )
                    _push_seq(state, (("WAIT_DECISION", req_2), ("APPLY_STEP2_DEF2_INIT", s)))
                    return req_2
            finish_step2_to_3_1(state, telemetry=telemetry)
            return None

        # Phase 1 : pose initiale face Réflexion de tous les 2es Défenseurs
        for s in range(n):
            if state.get_player_def_loc_raw(s, 1) == 0 and not state.is_player_def2_definitif(s):
                raw_t = list_legal_targets(state, s, is_first_defender=False)
                opts_2 = (
                    tuple(("POSER_REFLEXION", t) for t in raw_t)
                    if raw_t
                    else (("PASSER_IMPASSE",),)
                )
                if opts_2 == (("PASSER_IMPASSE",),):
                    state.set_player_def2_definitif(s, True)
                    continue
                req_2 = DecisionRequest(
                    decideur=s,
                    decision_type=DEC_POSE_DEFENSEUR_2,
                    options=opts_2,
                    context={"tour": state.tour, "step": "2.2"},
                )
                _push_seq(state, (("WAIT_DECISION", req_2), ("APPLY_STEP2_DEF2_INIT", s)))
                return req_2

        # Phase 2 : révisions et clôture N - 1 (§ 8.2.2)
        unlocked = [
            s
            for s in range(n)
            if state.get_player_def_loc_raw(s, 1) != 0 and not state.is_player_def2_definitif(s)
        ]
        pass_idx = state.get_step2_pass_state()
        if not unlocked or pass_idx >= state.cfg.max_revision_passes:
            finish_step2_to_3_1(state, telemetry=telemetry)
            return None

        if len(unlocked) == 1:
            # Ultime ajustement du dernier joueur (§ 8.2.2), validation immédiate sur Définitif
            last_s = unlocked[0]
            raw_t = list_legal_targets(
                state, last_s, is_first_defender=False, exclude_own_def2=True
            )
            cur_kind, cur_a, cur_b = state.decode_def_loc(state.get_player_def_loc_raw(last_s, 1))
            cur_tup = (
                ("FORET", cur_a, cur_b)
                if cur_kind == "FORET"
                else (
                    ("LISIERE", cur_a)
                    if cur_kind == "LISIERE"
                    else (("REVE", cur_a) if cur_kind == "REVE" else ("DEPOT",))
                )
            )
            ult_opts: list[tuple[Any, ...]] = [("VERROUILLER_DEFINITIF",)]
            for t in raw_t:
                if t != cur_tup:
                    ult_opts.append(("DEPLACER_DEFINITIF", t))
            state.set_step2_pass_state(state.cfg.max_revision_passes)
            req_u = DecisionRequest(
                decideur=last_s,
                decision_type=DEC_REVISION_DEFENSEUR_2,
                options=tuple(ult_opts),
                context={"tour": state.tour, "step": "2.2_ultimate"},
            )
            _push_seq(state, (("WAIT_DECISION", req_u), ("APPLY_STEP2_REVISION", last_s)))
            return req_u

        # Passe de révision sur les sièges encore en Réflexion
        state.set_step2_pass_state(pass_idx + 1)
        seq_rev: list[tuple[Any, ...]] = []
        # Construire uniquement pour le premier siège déverrouillé puis ré-évaluer N-1 dynamiquement
        s_rev = unlocked[pass_idx % len(unlocked)]
        raw_t = list_legal_targets(state, s_rev, is_first_defender=False, exclude_own_def2=True)
        cur_kind, cur_a, cur_b = state.decode_def_loc(state.get_player_def_loc_raw(s_rev, 1))
        cur_tup = (
            ("FORET", cur_a, cur_b)
            if cur_kind == "FORET"
            else (
                ("LISIERE", cur_a)
                if cur_kind == "LISIERE"
                else (("REVE", cur_a) if cur_kind == "REVE" else ("DEPOT",))
            )
        )
        rev_opts: list[tuple[Any, ...]] = [("GARDER_REFLEXION",), ("VERROUILLER_DEFINITIF",)]
        for t in raw_t:
            if t != cur_tup:
                rev_opts.append(("DEPLACER_REFLEXION", t))
                rev_opts.append(("DEPLACER_DEFINITIF", t))
        req_r = DecisionRequest(
            decideur=s_rev,
            decision_type=DEC_REVISION_DEFENSEUR_2,
            options=tuple(rev_opts),
            context={"tour": state.tour, "step": "2.2_rev", "pass": pass_idx},
        )
        seq_rev.extend((("WAIT_DECISION", req_r), ("APPLY_STEP2_REVISION", s_rev)))
        _push_seq(state, seq_rev)
        return req_r

    # --- Étape 3 : Constructions et Campement (§ 8.3) ---
    if step == STEP_3_1_CONSTRUCT:
        seq_3: list[tuple[Any, ...]] = []
        for s_gov in _ordered_seats_m_to_o(state):
            p_gov = state.cfg.peuples[s_gov]
            completed_slots = [
                idx
                for idx, tid in enumerate(state.cfg.lisiere_slots)
                if SYNERGY_META[tid][1] == p_gov
                and state.get_lisiere_tile_state(idx) == (LISIERE_UNCONSTRUCTED, 2)
            ]
            if len(completed_slots) == 1:
                seq_3.append(("CONSTRUCT_SINGLE_SLOT", completed_slots[0]))
            elif len(completed_slots) == 2:
                s0, s1 = completed_slots[0], completed_slots[1]
                req_ord = DecisionRequest(
                    decideur=s_gov,
                    decision_type=DEC_ORDRE_CONSTRUCTION_3_1,
                    options=((s0, s1), (s1, s0)),
                    context={"tour": state.tour, "peuple": p_gov},
                )
                seq_3.extend(
                    (("WAIT_DECISION", req_ord), ("APPLY_ORDRE_CONSTRUCTION_3_1", s_gov))
                )
        seq_3.append(("FINISH_STEP_3_CAMPEMENT_AND_ORPHANS",))
        _push_seq(state, seq_3)
        return None

    # --- Étape 4 : Ouverture des paravents (§ 8.4 V8 / § 8.5 V9) ---
    if step == STEP_4_1_ENGAGEMENT:
        if not state.paravents_ouverts:
            state.paravents_ouverts = True
            _phys_ops(state, telemetry, n)

        seq_4_1: list[tuple[Any, ...]] = []
        seat_o = state.cfg.seat_of_peuple("O")
        if seat_o is not None and state.cfg.accessories_enabled:
            c_o, d1_o, d2_o, _, _ = state.get_player_hand(seat_o)
            needs_die_choice = (
                (1 <= c_o <= 12)
                if state.cfg.is_v90
                else ((1 <= c_o <= 12) or (c_o == CARD_PATRON and state.tour >= 6))
            )
            if needs_die_choice and d1_o > 0 and d2_o > 0 and d1_o != d2_o:
                d_lo, d_hi = min(d1_o, d2_o), max(d1_o, d2_o)
                req_do = DecisionRequest(
                    decideur=seat_o,
                    decision_type=DEC_OISEAU_CHOIX_DE_4_1,
                    options=(d_lo, d_hi),
                    context={
                        "tour": state.tour,
                        "card": c_o,
                        "d1": d1_o,
                        "d2": d2_o,
                        "min_d": d_lo,
                        "max_d": d_hi,
                    },
                )
                seq_4_1.extend(
                    (("WAIT_DECISION", req_do), ("APPLY_OISEAU_CHOIX_DE_4_1", seat_o))
                )
        seq_4_1.append(
            ("V9_4A_ENGAGE_AND_DISPATCH",)
            if state.cfg.is_v90
            else ("FINISH_STEP_4_1_ENGAGEMENT",)
        )
        _push_seq(state, seq_4_1)
        return None

    if step == STEP_4_2_SABOTAGES:
        if state.cfg.is_v90:
            for s in _ordered_seats_m_to_o(state):
                c_s = state.get_player_hand(s)[0]
                if is_saboteur_card(c_s):
                    owner_s, owner_d = unpack_saboteur_card(c_s)
                    adj_rays = tuple(dict.fromkeys((s, (s - 1) % n, (s + 1) % n)))
                    reculable: list[tuple[int, int]] = []
                    for r in adj_rays:
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                            pos, st, _ = state.get_machine_pos_status(r, mt)
                            if (
                                st != MACHINE_STATUS_RETIRED
                                and state.next_non_razed_towards_border(r, pos) is not None
                            ):
                                reculable.append((r, mt))
                    if not reculable:
                        state.set_player_hand(s, CARD_NONE, 0, 0)
                        state.return_saboteur_to_owner_hand(owner_s, owner_d)
                        _phys_ops(state, telemetry, 1)
                        if telemetry is not None:
                            if hasattr(telemetry, "on_v9_saboteur_resolved"):
                                telemetry.on_v9_saboteur_resolved(
                                    state, drawer=s, owner=owner_s, moved=False
                                )
                            if hasattr(telemetry, "on_sabotage_resolved"):
                                telemetry.on_sabotage_resolved(state, s, moved=False)
                        state._continuation.append(
                            (
                                "V9_LIGHT_TRIGGER",
                                V9_TRIG_FURTIVITE,
                                {"source": "SABOTAGE", "seat": s, "owner": owner_s},
                            )
                        )
                        return None
                    if len(reculable) == 1:
                        rm, mt = reculable[0]
                        verb_reculer(state, rm, mt, telemetry=telemetry)
                        state.set_player_hand(s, CARD_NONE, 0, 0)
                        state.return_saboteur_to_owner_hand(owner_s, owner_d)
                        _phys_ops(state, telemetry, 1)
                        if telemetry is not None:
                            if hasattr(telemetry, "on_v9_saboteur_resolved"):
                                telemetry.on_v9_saboteur_resolved(
                                    state, drawer=s, owner=owner_s, moved=True
                                )
                            if hasattr(telemetry, "on_sabotage_resolved"):
                                telemetry.on_sabotage_resolved(state, s, moved=True)
                        state._continuation.append(
                            (
                                "V9_LIGHT_TRIGGER",
                                V9_TRIG_FURTIVITE,
                                {"source": "SABOTAGE", "seat": s, "owner": owner_s, "ray": rm},
                            )
                        )
                        return None
                    req_sab = DecisionRequest(
                        decideur=s,
                        decision_type=DEC_SABOTAGE_CIBLE_4_2,
                        options=tuple(reculable),
                        context={"tour": state.tour, "seat": s},
                    )
                    _push_seq(state, (("WAIT_DECISION", req_sab), ("APPLY_V9_SABOTAGE_4_2", s)))
                    return req_sab

            if state.cfg.has_insectes_peuple:
                state.step = STEP_4_3_ESSAIM
            else:
                state.step = STEP_5_1_ATTACKS
                state._continuation.append(("V9_PASSAGE_COL", 1))
            return None

        for s in _ordered_seats_m_to_o(state):
            c_s, _, _, _, _ = state.get_player_hand(s)
            if c_s == CARD_SABOTAGE:
                adj_rays = tuple(dict.fromkeys((s, (s - 1) % n, (s + 1) % n)))
                reculable: list[tuple[int, int]] = []
                for r in adj_rays:
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                        pos, st, _ = state.get_machine_pos_status(r, mt)
                        if (
                            st != MACHINE_STATUS_RETIRED
                            and state.next_non_razed_towards_border(r, pos) is not None
                        ):
                            reculable.append((r, mt))
                if not reculable:
                    # L'impossible s'ignore, mais Sabotage s'allume quand même (§ 5.4)
                    state.set_player_hand(s, CARD_NONE, 0, 0)
                    state.push_turn_discard(CARD_SABOTAGE)
                    _phys_ops(state, telemetry, 1)
                    if telemetry is not None and hasattr(telemetry, "on_sabotage_resolved"):
                        telemetry.on_sabotage_resolved(state, s, moved=False)
                    _schedule_light_icon(
                        state, TRIG_SABOTAGE, event_ctx={"seat": s}, telemetry=telemetry
                    )
                    return None
                if len(reculable) == 1:
                    verb_reculer(state, reculable[0][0], reculable[0][1], telemetry=telemetry)
                    state.set_player_hand(s, CARD_NONE, 0, 0)
                    state.push_turn_discard(CARD_SABOTAGE)
                    _phys_ops(state, telemetry, 1)
                    if telemetry is not None and hasattr(telemetry, "on_sabotage_resolved"):
                        telemetry.on_sabotage_resolved(state, s, moved=True)
                    _schedule_light_icon(
                        state,
                        TRIG_SABOTAGE,
                        event_ctx={"seat": s, "ray": reculable[0][0]},
                        telemetry=telemetry,
                    )
                    return None
                req_sab = DecisionRequest(
                    decideur=s,
                    decision_type=DEC_SABOTAGE_CIBLE_4_2,
                    options=tuple(reculable),
                    context={"tour": state.tour, "seat": s},
                )
                _push_seq(state, (("WAIT_DECISION", req_sab), ("APPLY_SABOTAGE_4_2", s)))
                return req_sab

        state.step = STEP_4_3_ESSAIM if state.cfg.has_insectes_peuple else STEP_4_4_REVES
        return None

    if step == STEP_4_3_ESSAIM:
        if not state.cfg.has_insectes_peuple:
            if state.cfg.is_v90:
                state.step = STEP_5_1_ATTACKS
                state._continuation.append(("V9_PASSAGE_COL", 1))
            else:
                state.step = STEP_4_4_REVES
            return None
        # 3a. Éclosion de chaque Nid actif non encore éclos ce tour
        pending_nids: list[int] = []
        all_active_nids = 0
        for m_num in range(1, 6):
            pos = state.get_nid_position(m_num)
            if pos is not None:
                all_active_nids += 1
                if not pos[2]:
                    pending_nids.append(m_num)

        if (
            all_active_nids > 0
            and len(pending_nids) == all_active_nids
            and telemetry is not None
            and hasattr(telemetry, "on_enter_temps_3a")
        ):
            telemetry.on_enter_temps_3a(
                state, active_nids=all_active_nids, reserve_empty=(state.essaim_reserve == 0)
            )

        if len(pending_nids) == 1:
            state._continuation.append(("RESOLVE_NID_ECLOSION", pending_nids[0]))
            return None
        if len(pending_nids) > 1:
            seat_i = state.cfg.seat_of_peuple("I")
            assert seat_i is not None
            req_on = DecisionRequest(
                decideur=seat_i,
                decision_type=DEC_ORDRE_NID_4_3A,
                options=tuple(pending_nids),
                context={"tour": state.tour},
            )
            _push_seq(state, (("WAIT_DECISION", req_on), ("APPLY_ORDRE_NID_4_3A",)))
            return req_on

        if state.cfg.is_v90:
            # V9 : 0 Harcèlement -> passage unique des colonnes 1 -> 6
            state.step = STEP_5_1_ATTACKS
            state._continuation.append(("V9_PASSAGE_COL", 1))
            return None

        # Tous les Nids actifs ont éclos -> 3b. Harcèlement en ordre libre (V8)
        state._continuation.append(("HARCELEMENT_LOOP",))
        return None

    if step == STEP_4_4_REVES:
        # Sélectionner le Rêve défendu le plus à gauche (§ 8.5 Temps 4)
        leftmost_col: int | None = None
        for c in range(1, TRACK_LEN + 1):
            if state.get_reve_num_at_col(c) > 0 and len(state.list_defenders_on_reve_case(c)) > 0:
                leftmost_col = c
                break
        if leftmost_col is None:
            state.step = STEP_5_1_ATTACKS
            return None

        r_num = state.get_reve_num_at_col(leftmost_col)
        slot_id = f"R{r_num}"
        gov = SYNERGY_META[slot_id][1]
        gov_seat = state.cfg.seat_of_peuple(gov)
        assert gov_seat is not None

        defs_here = list(state.list_defenders_on_reve_case(leftmost_col))
        active_on_col: list[tuple[int, int]] = []
        for r in _ordered_seats_m_to_o(state):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if state.get_machine_engaged_col(r, mt) == leftmost_col:
                    active_on_col.append((r, mt))

        dispatch_hook(state, HOOK_REVE_PT1, {"slot_id": slot_id, "col": leftmost_col})

        if state.cfg.is_v81:
            n_defs_r = len(defs_here)
            assert n_defs_r in (1, 2), f"Occupation illégale sur Rêve V8.1 : {n_defs_r}"
            if n_defs_r == 1:
                if telemetry is not None and hasattr(telemetry, "on_reve_chokes"):
                    telemetry.on_reve_chokes(
                        state, slot_id, leftmost_col, choked_count=0, tambour_present=False
                    )
                if telemetry is not None and hasattr(telemetry, "on_reve_v81_mode"):
                    telemetry.on_reve_v81_mode(state, slot_id, leftmost_col, mode="DERIVE_1DEF")
                state._continuation.append(("REVE_V81_PT2_3_4", leftmost_col, r_num, True))
                return None

            # 2 Défenseurs présents : Mode Étouffement si >= 1 machine active, sinon bascule Mode Dérive
            if not active_on_col:
                if telemetry is not None and hasattr(telemetry, "on_reve_chokes"):
                    telemetry.on_reve_chokes(
                        state, slot_id, leftmost_col, choked_count=0, tambour_present=False
                    )
                if telemetry is not None and hasattr(telemetry, "on_reve_v81_mode"):
                    telemetry.on_reve_v81_mode(
                        state, slot_id, leftmost_col, mode="DERIVE_2DEF_FALLBACK"
                    )
                state._continuation.append(("REVE_V81_PT2_3_4", leftmost_col, r_num, True))
                return None

            if len(active_on_col) == 1:
                rm, mt = active_on_col[0]
                choked_ok = verb_etouffer(state, rm, mt, telemetry=telemetry)
                if telemetry is not None and hasattr(telemetry, "on_reve_chokes"):
                    telemetry.on_reve_chokes(
                        state,
                        slot_id,
                        leftmost_col,
                        choked_count=(1 if choked_ok else 0),
                        tambour_present=False,
                    )
                if telemetry is not None and hasattr(telemetry, "on_reve_v81_mode"):
                    telemetry.on_reve_v81_mode(
                        state, slot_id, leftmost_col, mode="ETOUFFEMENT_2DEF"
                    )
                seat_e = state.cfg.seat_of_peuple("E")
                if choked_ok and seat_e is not None:
                    e_on_reve = any(s == seat_e for s, _d in defs_here)
                    if e_on_reve:
                        if telemetry is not None and hasattr(telemetry, "on_envoutement_attempt"):
                            telemetry.on_envoutement_attempt(
                                state, reserve_empty=(state.alteration_reserve <= 0)
                            )
                        if (
                            state.alteration_reserve > 0
                            and not state.has_machine_alteration(rm, mt)
                            and verb_alterer(state, rm, mt, telemetry=telemetry)
                            and telemetry is not None
                            and hasattr(telemetry, "on_envoutement")
                        ):
                            telemetry.on_envoutement(state, rm, mt)
                state._continuation.append(("REVE_V81_PT2_3_4", leftmost_col, r_num, False))
                return None

            # Plusieurs machines actives sur la colonne : le gouverneur en Étouffe exactement 1
            opts_v81 = tuple(((rm, mt),) for rm, mt in active_on_col)
            req_et = DecisionRequest(
                decideur=gov_seat,
                decision_type=DEC_REVE_ETOUFFER_4_4,
                options=opts_v81,
                context={
                    "tour": state.tour,
                    "col": leftmost_col,
                    "tile_id": slot_id,
                    "cap_k": 1,
                },
            )
            _push_seq(
                state,
                (("WAIT_DECISION", req_et), ("APPLY_REVE_ETOUFFER_V81_4_4", leftmost_col, r_num)),
            )
            return req_et

        # --- Branche V8.0 conservée intacte ---
        # Capacité k = Défenseurs présents (Tambour = 2)
        seat_h = state.cfg.seat_of_peuple("H")
        cap_k = 0
        for s, d_idx in defs_here:
            if s == seat_h and state.get_humain_chaman_archetype(d_idx) == CHAMAN_TAMBOUR:
                cap_k += 2
            else:
                cap_k += 1

        # Point 1 : Étouffements (0..k machines actives de la colonne)
        if not active_on_col or cap_k <= 0:
            if telemetry is not None and hasattr(telemetry, "on_reve_chokes"):
                telemetry.on_reve_chokes(
                    state,
                    slot_id,
                    leftmost_col,
                    choked_count=0,
                    tambour_present=state.is_tambour_on_reve_case(leftmost_col),
                )
            state._continuation.append(("REVE_PT1_ENVOUTEMENT", leftmost_col, r_num, ()))
            return None

        max_choke = min(cap_k, len(active_on_col))
        subsets: list[tuple[tuple[int, int], ...]] = []
        for sz in range(max_choke, -1, -1):
            for comb in combinations(active_on_col, sz):
                subsets.append(tuple(comb))
        req_et = DecisionRequest(
            decideur=gov_seat,
            decision_type=DEC_REVE_ETOUFFER_4_4,
            options=tuple(subsets),
            context={"tour": state.tour, "col": leftmost_col, "tile_id": slot_id, "cap_k": cap_k},
        )
        _push_seq(
            state,
            (("WAIT_DECISION", req_et), ("APPLY_REVE_ETOUFFER_4_4", leftmost_col, r_num)),
        )
        return req_et

    # --- Étape 5 : Attaques (colonnes 1 -> 6, M -> O, Abatteuse -> Bulldozer, § 8.5) ---
    if step == STEP_5_1_ATTACKS:
        if state.cfg.is_v90:
            state._continuation.append(("V9_PASSAGE_COL", 1))
            return None
        for col_c in range(1, TRACK_LEN + 1):
            for r in _ordered_seats_m_to_o(state):
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if (
                        state.get_machine_engaged_col(r, mt) == col_c
                        and not state.has_machine_attacked_this_turn(r, mt)
                    ):
                        resolve_single_machine_attack(
                            state, r, mt, col_c, telemetry=telemetry
                        )
                        return None

        state.finalize_duel_consecutive_blocks_end_of_step5()
        state.step = STEP_6_1_ACCALMIE if state.tour <= 7 else STEP_6_2_BILAN
        return None

    # --- Étape 6 : Accalmie, Bilan et Ménage (§ 8.6 V8 / § 8.6 V9) ---
    if step == STEP_6_1_ACCALMIE:
        if state.tour >= (7 if state.cfg.is_v90 else 8):
            state.step = STEP_6_2_BILAN
            return None
        for s in _ordered_seats_m_to_o(state):
            if state.has_seat_acted_accalmie(s):
                continue
            acc_opts = list_accalmie_options(state, s)
            if len(acc_opts) <= 1:
                state.mark_seat_acted_accalmie(s)
                continue
            req_acc = DecisionRequest(
                decideur=s,
                decision_type=DEC_ACCALMIE_6_1,
                options=acc_opts,
                context={"tour": state.tour, "peuple": state.cfg.peuples[s]},
            )
            _push_seq(state, (("WAIT_DECISION", req_acc), ("APPLY_ACCALMIE_6_1", s)))
            return req_acc

        state.step = STEP_6_2_BILAN
        return None

    if step == STEP_6_2_BILAN:
        max_early_t = 6 if state.cfg.is_v90 else 7
        if state.tour <= max_early_t and not state.post_early_victory:
            sommeil_ok = state.is_sommeil_victory()
            eveil_ok = state.is_eveil_gardiens_victory()
            if sommeil_ok or eveil_ok:
                if sommeil_ok and eveil_ok:
                    c_code = EARLY_CLOSURE_SOMMEIL_AND_EVEIL
                    c_str = CAUSE_SOMMEIL_AND_EVEIL
                elif sommeil_ok:
                    c_code = EARLY_CLOSURE_SOMMEIL
                    c_str = CAUSE_SOMMEIL_PATRON
                else:
                    c_code = EARLY_CLOSURE_EVEIL
                    c_str = CAUSE_EVEIL_FORET

                if not state.cfg.continue_after_early_victory:
                    return apply_repousse_finale(state, cause_fin=c_str, telemetry=telemetry)

                # Mode Double Horizon : photographier l'arrêt sans muter l'état courant !
                snap_clone = state.clone()
                trees_before = snap_clone.total_arbres_plateau()
                ed_go = apply_repousse_finale(snap_clone, cause_fin=c_str, telemetry=None)
                rep_trees = ed_go.score_arbres - trees_before
                state.record_early_closure_snapshot(
                    tour=state.tour,
                    cause_code=c_code,
                    arbres=ed_go.score_arbres,
                    repousse_trees=rep_trees,
                )
                if telemetry is not None and hasattr(telemetry, "record_edited_horizon_snapshot"):
                    telemetry.record_edited_horizon_snapshot(
                        state,
                        tour_fin=state.tour,
                        cause_fin=c_str,
                        score_arbres=ed_go.score_arbres,
                        ratio_arbres=ed_go.ratio_arbres,
                        arbres_repousse=rep_trees,
                    )
                state.post_early_victory = True

        if state.cfg.is_v90:
            if state.tour >= 7 or state.all_cols_flipped():
                return apply_repousse_finale(state, cause_fin=CAUSE_TOUR_7, telemetry=telemetry)
        elif state.tour >= 8:
            return apply_repousse_finale(state, cause_fin=CAUSE_TOUR_8, telemetry=telemetry)

        state.step = STEP_6_3_MENAGE
        return None

    if step == STEP_6_3_MENAGE:
        if state.cfg.is_v90:
            # 5.3 V9 : Défenseurs en forêt -> main (Le Patron reste en place),
            # redressement groupé (Gardiens + Témoin d'Éveil), retournement colonne gauche.
            menage_ops = 0
            for s in range(n):
                for d_idx in (0, 1):
                    raw_loc = state.get_player_def_loc_raw(s, d_idx)
                    if 1 <= raw_loc <= 30:
                        state.remove_player_defender(s, d_idx)
                        menage_ops += 1
                state.clear_player_dice(s)

            had_tilted = state.tour_marker_tilted
            for c in range(1, TRACK_LEN + 1):
                g_num, tilted = state.get_gardien_at_case(c)
                if g_num > 0 and tilted:
                    state.set_gardien_tilted(c, False)
                    had_tilted = True
            if state.cfg.nb_animaux_sauvages >= 1 and had_tilted:
                menage_ops += 1  # Redressement groupé en 1 geste (§ 2.5)

            flipped_col = state.flip_leftmost_unflipped_col()
            if flipped_col is not None:
                menage_ops += 1  # Retournement de la tuile Colonne la plus à gauche

            _phys_ops(state, telemetry, menage_ops)

            state.reset_transient_modifiers()
            state.paravents_ouverts = False
            state.step2_locked = False
            if telemetry is not None and hasattr(telemetry, "on_end_turn"):
                telemetry.on_end_turn(state, game_over=False)

            state.tour = state.tour + 1
            state.step = STEP_1_2_DEAL
            return None

        # 6.3a V8 : Tous les Défenseurs en forêt rentrent en main + retrait figurine Le Patron
        menage_ops = 0
        for s in range(n):
            for d_idx in (0, 1):
                if state.get_player_def_loc_raw(s, d_idx) != 0:
                    state.remove_player_defender(s, d_idx)
                    menage_ops += 1
            state.clear_player_dice(s)
        state.set_humain_chaman_archetype(0, CHAMAN_NONE)
        state.set_humain_chaman_archetype(1, CHAMAN_NONE)

        if state.patron_figurine_ray is not None or state.patron_figurine_screen_seat is not None:
            state.clear_patron_figurine()
            menage_ops += 1

        # 6.3b : Tous les Gardiens inclinés se redressent
        for c in range(1, TRACK_LEN + 1):
            g_num, tilted = state.get_gardien_at_case(c)
            if g_num > 0 and tilted:
                state.set_gardien_tilted(c, False)
                menage_ops += 1

        # 6.3c & 6.3d : Défausse du tour -> sac en un seul geste + avancée marqueur de Tour + bascules Case 2 / Case 6
        next_tour = state.tour + 1
        inject_patron = (next_tour == 2) and (not state.patron_in_game)
        had_discard = state.return_turn_discard_and_shuffle_bag_6_3(inject_patron=inject_patron)
        if had_discard > 0:
            menage_ops += 1  # Remise de la Défausse en un seul geste
        if inject_patron:
            menage_ops += 1  # Bascule Case 2 : glisser le jeton Le Patron au sac
        if next_tour == 6 and not state.act3_second_die_boxed:
            state.act3_second_die_boxed = True
            non_o_count = n - (1 if state.cfg.seat_of_peuple("O") is not None else 0)
            menage_ops += non_o_count  # Bascule Case 6 : ranger le 2e dé hors O dans la boîte
        menage_ops += 2  # Avancer/redresser le marqueur de Tour (+1) + mélanger le sac (+1)

        _phys_ops(state, telemetry, menage_ops)

        state.reset_transient_modifiers()
        state.paravents_ouverts = False
        state.step2_locked = False
        if telemetry is not None and hasattr(telemetry, "on_end_turn"):
            telemetry.on_end_turn(state, game_over=False)

        state.tour = next_tour
        state.step = STEP_1_2_DEAL
        return None

    raise RuntimeError(f"Étape V8 inconnue : {step}")


def step_until_decision(
    state: GameState,
    *,
    max_internal_steps: int = 2000,
    telemetry: Any | None = None,
) -> DecisionRequest | GameOver:
    """Fait progresser déterministement `state` jusqu'à la prochaine `DecisionRequest` ou `GameOver`."""
    for _ in range(max_internal_steps):
        if state._continuation:
            out = _step_continuation(state, telemetry=telemetry)
            if out is not None:
                if telemetry is not None and hasattr(telemetry, "audit_invariants"):
                    telemetry.audit_invariants(state)
                return out
            continue
        out = _advance_main_step(state, telemetry=telemetry)
        if out is not None:
            if telemetry is not None and hasattr(telemetry, "audit_invariants"):
                telemetry.audit_invariants(state)
            return out
    raise RuntimeError(
        f"Dépassement de max_internal_steps={max_internal_steps} (tour={state.tour}, step={state.step})"
    )
