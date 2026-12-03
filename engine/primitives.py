"""Bus des 7 Primitives Formelles, 8 Verbes du Cœur v7.0, Vigie factorisée et registre de hooks."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, ClassVar, NamedTuple

from engine.state import (
    BONUS_DRAW_NONE,
    BONUS_SEAT,
    CARD_NONE,
    DEPOT_CAP,
    FACE_DEFINITIF,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    LISIERE_CONSTRUCTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    STEP_3_2_REVEAL,
    SYNERGY_META,
    TILE_R_BASE,
    TRACK_LEN,
    TRIG_INSECTE,
    TRIG_PIEGEAGE,
    TRIG_SABOTAGE,
    VIGIE_KIND_RAY,
    GameState,
    is_reve_code,
    is_tactique_code,
    machine_card_code,
)

__all__ = (
    "ALL_PRIMITIVES",
    "CAUSE_REVEIL_GARDIENS",
    "CAUSE_REVE_RANG_1",
    "CAUSE_TOUR_8",
    "DEC_EFFET_TUILE",
    "HOOK_1_3_LECTURE_DE",
    "HOOK_2_1_DEBUT",
    "HOOK_2_1_PORTEE_DEF1",
    "HOOK_3_1_CONSTRUCTION",
    "HOOK_3_2_APRES_DEVIATION",
    "HOOK_3_2_APRES_REVELATION",
    "HOOK_3_2_ECAILLE_REVELEE",
    "HOOK_3_2_OUVERTURE_REVE",
    "HOOK_3_2_REVELATION",
    "HOOK_4_2_NID_APRES_PROD",
    "HOOK_4_2_NID_AVANT_PROD",
    "HOOK_5_3_PRE_RETRAIT",
    "HOOK_5_APRES_PARADE_PIEGE",
    "HOOK_5_CIBLAGE_MACHINE",
    "HOOK_5_DEBUT",
    "HOOK_5_DEFENSE_PARCELLE",
    "HOOK_5_FIN_ATTAQUE_MACHINE",
    "HOOK_5_LAW_QUERY",
    "HOOK_5_ORDRE_RAYON",
    "HOOK_5_PARADE_CLASSIQUE",
    "HOOK_5_SEUIL_PARADE",
    "HOOK_5_TERRASSEMENT",
    "HOOK_EFFECT_RESUME",
    "HOOK_ENRACINEMENT",
    "HOOK_GARDIEN_OUVERTURE",
    "HOOK_MACHINE_RECUL",
    "PRIM_CREATION_ENTITE",
    "PRIM_DEPLACEMENT",
    "PRIM_MOD_LOI_DU_COEUR",
    "PRIM_MOD_PUISSANCE",
    "PRIM_MOD_SEUIL",
    "PRIM_PARTAGE_INFO_ETAT_GARDIEN",
    "PRIM_PERMUTATION_PISTE",
    "DecisionRequest",
    "EffectHandler",
    "GameOver",
    "TileRegistration",
    "apply_machine_nid_contact",
    "clear_tile_registry",
    "dispatch_hook",
    "get_tile_registration",
    "get_vigie_designated",
    "has_pending_decision",
    "is_boiuna_charge_rank",
    "is_curupira_rank",
    "list_active_mobile_entries",
    "list_machines_targeting_parcel",
    "list_registered_tiles",
    "list_targeted_parcels",
    "prim_creation_entite",
    "prim_deplacement",
    "prim_deplacement_nid",
    "prim_insecte_take_with_priming",
    "prim_mod_loi_du_coeur",
    "prim_mod_puissance",
    "prim_mod_seuil",
    "prim_partage_info_etat_gardien",
    "prim_permutation_piste",
    "prim_resolve_depot_non_3j",
    "push_continuation_sequence",
    "push_effect_decision",
    "record_g13_choice",
    "register_tile",
    "verb_alterer",
    "verb_etouffer",
    "verb_glisser_reve",
    "verb_reculer",
    "verb_redresser",
    "verb_refroidir",
    "verb_relever",
    "verb_semer_au_sac",
)

# Causes canoniques de fin de partie
CAUSE_TOUR_8: str = "TOUR_8_ATTEINT"
CAUSE_REVE_RANG_1: str = "REVE_RANG_1"
CAUSE_REVEIL_GARDIENS: str = "REVEIL_GARDIENS"

# Type canonique de décision émise par un effet de tuile
DEC_EFFET_TUILE: str = "EFFET_TUILE"

# Les 7 Primitives Formelles actives Mode 4
PRIM_MOD_SEUIL: str = "MOD_SEUIL"
PRIM_CREATION_ENTITE: str = "CREATION_ENTITE"
PRIM_DEPLACEMENT: str = "DEPLACEMENT"
PRIM_MOD_PUISSANCE: str = "MOD_PUISSANCE"
PRIM_PERMUTATION_PISTE: str = "PERMUTATION_PISTE"
PRIM_PARTAGE_INFO_ETAT_GARDIEN: str = "PARTAGE_INFO_ETAT_GARDIEN"
PRIM_MOD_LOI_DU_COEUR: str = "MOD_LOI_DU_COEUR"

ALL_PRIMITIVES: tuple[str, ...] = (
    PRIM_MOD_SEUIL,
    PRIM_CREATION_ENTITE,
    PRIM_DEPLACEMENT,
    PRIM_MOD_PUISSANCE,
    PRIM_PERMUTATION_PISTE,
    PRIM_PARTAGE_INFO_ETAT_GARDIEN,
    PRIM_MOD_LOI_DU_COEUR,
)

# Fenêtres / Hooks du bus d'exécution v7.0
HOOK_1_3_LECTURE_DE: str = "HOOK_1_3_LECTURE_DE"
HOOK_2_1_DEBUT: str = "HOOK_2_1_DEBUT"
HOOK_2_1_PORTEE_DEF1: str = "HOOK_2_1_PORTEE_DEF1"
HOOK_3_1_CONSTRUCTION: str = "HOOK_3_1_CONSTRUCTION"
HOOK_3_2_REVELATION: str = "HOOK_3_2_REVELATION"
HOOK_3_2_ECAILLE_REVELEE: str = "HOOK_3_2_ECAILLE_REVELEE"
HOOK_3_2_APRES_DEVIATION: str = "HOOK_3_2_APRES_DEVIATION"
HOOK_3_2_OUVERTURE_REVE: str = "HOOK_3_2_OUVERTURE_REVE"
HOOK_3_2_APRES_REVELATION: str = "HOOK_3_2_APRES_REVELATION"
HOOK_GARDIEN_OUVERTURE: str = "HOOK_GARDIEN_OUVERTURE"
HOOK_4_2_NID_AVANT_PROD: str = "HOOK_4_2_NID_AVANT_PROD"
HOOK_4_2_NID_APRES_PROD: str = "HOOK_4_2_NID_APRES_PROD"
HOOK_5_DEBUT: str = "HOOK_5_DEBUT"
HOOK_5_ORDRE_RAYON: str = "HOOK_5_ORDRE_RAYON"
HOOK_5_CIBLAGE_MACHINE: str = "HOOK_5_CIBLAGE_MACHINE"
HOOK_5_LAW_QUERY: str = "HOOK_5_LAW_QUERY"
HOOK_5_SEUIL_PARADE: str = "HOOK_5_SEUIL_PARADE"
HOOK_5_DEFENSE_PARCELLE: str = "HOOK_5_DEFENSE_PARCELLE"
HOOK_5_APRES_PARADE_PIEGE: str = "HOOK_5_APRES_PARADE_PIEGE"
HOOK_5_PARADE_CLASSIQUE: str = "HOOK_5_PARADE_CLASSIQUE"
HOOK_5_TERRASSEMENT: str = "HOOK_5_TERRASSEMENT"
HOOK_5_FIN_ATTAQUE_MACHINE: str = "HOOK_5_FIN_ATTAQUE_MACHINE"
HOOK_5_3_PRE_RETRAIT: str = "HOOK_5_3_PRE_RETRAIT"
HOOK_MACHINE_RECUL: str = "HOOK_MACHINE_RECUL"
HOOK_ENRACINEMENT: str = "HOOK_ENRACINEMENT"
HOOK_EFFECT_RESUME: str = "HOOK_EFFECT_RESUME"


class _TelemetryCtx:
    """Point d'accroche interne à coût zéro quand aucun TelemetryTracker n'est actif."""

    active: ClassVar[Any | None] = None


def _set_active_telemetry(tracker: Any | None) -> Any | None:
    prev = _TelemetryCtx.active
    _TelemetryCtx.active = tracker
    return prev


def _get_active_telemetry() -> Any | None:
    return _TelemetryCtx.active


def _record_phys_ops(state: GameState, count: int) -> None:
    trk = _TelemetryCtx.active
    if trk is not None and count > 0:
        trk.record_physical_ops(state, count)


class DecisionRequest(NamedTuple):
    """Suspension déterministe de la machine à états demandant un choix légal à un siège."""

    decideur: int
    decision_type: str
    options: tuple[Any, ...]
    context: dict[str, Any]


class GameOver(NamedTuple):
    """Résultat final d'une partie après Repousse Finale."""

    tour_fin: int
    cause_fin: str
    score_arbres: int
    ratio_arbres: float


EffectHandler = Callable[[GameState, str, dict[str, Any]], Any]


@dataclass(frozen=True, slots=True)
class TileRegistration:
    slot_id: str
    profile: str
    hooks: tuple[str, ...]
    handler: EffectHandler


class _RegistryStore:
    """Stockage interne des profils stateless enregistrés via @register_tile."""

    by_key: ClassVar[dict[tuple[str, str], TileRegistration]] = {}
    by_hook: ClassVar[dict[str, list[TileRegistration]]] = {}


def register_tile(
    slot_id: str,
    profile: str,
    hooks: Sequence[str] = (),
) -> Callable[[EffectHandler], EffectHandler]:
    """Décorateur d'enregistrement d'un profil stateless (slot_id, profile)."""
    hooks_tuple = tuple(hooks)

    def _decorator(fn: EffectHandler) -> EffectHandler:
        reg = TileRegistration(
            slot_id=slot_id,
            profile=profile,
            hooks=hooks_tuple,
            handler=fn,
        )
        key = (slot_id, profile)
        old = _RegistryStore.by_key.get(key)
        if old is not None:
            for h in old.hooks:
                lst = _RegistryStore.by_hook.get(h, [])
                _RegistryStore.by_hook[h] = [r for r in lst if (r.slot_id, r.profile) != key]
        _RegistryStore.by_key[key] = reg
        for h in hooks_tuple:
            _RegistryStore.by_hook.setdefault(h, []).append(reg)
        return fn

    return _decorator


def get_tile_registration(slot_id: str, profile: str) -> TileRegistration | None:
    return _RegistryStore.by_key.get((slot_id, profile))


def list_registered_tiles() -> tuple[tuple[str, str], ...]:
    return tuple(sorted(_RegistryStore.by_key.keys()))


def clear_tile_registry() -> None:
    _RegistryStore.by_key.clear()
    _RegistryStore.by_hook.clear()


def has_pending_decision(state: GameState) -> bool:
    return bool(state._continuation and state._continuation[0][0] == "WAIT_DECISION")


def push_continuation_sequence(
    state: GameState, frames: Sequence[tuple[Any, ...]]
) -> None:
    if frames:
        state._continuation[0:0] = list(frames)


def push_effect_decision(
    state: GameState,
    decideur: int,
    options: Sequence[Any],
    context: dict[str, Any],
    *,
    slot_id: str,
    profile: str,
    resume_tag: str = "RESUME",
    resume_payload: tuple[Any, ...] = (),
    decision_type: str = DEC_EFFET_TUILE,
) -> DecisionRequest:
    """Suspend proprement un effet de tuile sur une DecisionRequest gouvernée par `decideur`."""
    opts_tuple = tuple(options)
    assert len(opts_tuple) >= 1, f"Options vides interdites pour {slot_id}:{profile}"
    assert 0 <= decideur < state.cfg.n_players
    ctx_copy = dict(context)
    ctx_copy.setdefault("slot_id", slot_id)
    ctx_copy.setdefault("profile", profile)
    req = DecisionRequest(
        decideur=decideur,
        decision_type=decision_type,
        options=opts_tuple,
        context=ctx_copy,
    )
    push_continuation_sequence(
        state,
        (
            ("WAIT_DECISION", req),
            ("APPLY_EFFECT_CHOICE", slot_id, profile, resume_tag, tuple(resume_payload)),
        ),
    )
    return req


def _is_slot_in_play_for_hook(
    state: GameState, slot_id: str, hook_name: str = ""
) -> bool:
    if slot_id == "SLOT_BUG_CERVEAU":
        return state.cfg.mode >= 2 and state.cfg.has_insectes_peuple
    meta = SYNERGY_META.get(slot_id)
    if meta is None:
        return False
    if hook_name == HOOK_ENRACINEMENT:
        l_slot = state.find_lisiere_slot_by_tile_id(slot_id)
        if l_slot is not None and state.is_slot_rooted(l_slot):
            return True
    fam, _, num = meta
    if fam == FAMILLE_GARDIEN:
        for c in range(1, TRACK_LEN + 1):
            g_num, _ = state.get_gardien_at_case(c)
            if g_num == num:
                return True
        return False
    if fam == FAMILLE_CROISSANCE:
        return state.get_nid_position(num) is not None
    return state.find_tactique_rank(TILE_R_BASE + num) is not None


def _matching_registrations(
    state: GameState, hook_name: str, target_slot: str | None
) -> list[TileRegistration]:
    regs = _RegistryStore.by_hook.get(hook_name)
    if not regs:
        return []
    out: list[TileRegistration] = []
    for reg in regs:
        if target_slot is not None and reg.slot_id != target_slot:
            continue
        if state.cfg.profile_for_slot(reg.slot_id) != reg.profile:
            continue
        if not _is_slot_in_play_for_hook(state, reg.slot_id, hook_name):
            continue
        out.append(reg)
    return out


def dispatch_hook(state: GameState, hook_name: str, ctx: dict[str, Any] | None = None) -> list[Any]:
    """Exécute le bus de hooks pour les tuiles en jeu ayant un profil actif."""
    if state.cfg.mode == 1:
        return []
    regs = _RegistryStore.by_hook.get(hook_name)
    if not regs:
        return []
    payload = ctx if ctx is not None else {}
    target_slot = payload.get("slot_id")
    matched = _matching_registrations(state, hook_name, target_slot)
    if not matched:
        return []

    results: list[Any] = []
    for idx, reg in enumerate(matched):
        rem_slots = tuple(r.slot_id for r in matched[idx + 1 :])
        resume_frame: tuple[Any, ...] | None = None
        if rem_slots:
            frozen_ctx = tuple(
                (k, v)
                for k, v in payload.items()
                if isinstance(v, (int, str, bool, float, tuple, type(None)))
            )
            resume_frame = ("RESUME_HOOK_QUEUE", hook_name, rem_slots, frozen_ctx)
            state._continuation.insert(0, resume_frame)

        results.append(reg.handler(state, hook_name, payload))

        if resume_frame is not None:
            if state._continuation and state._continuation[0] == resume_frame:
                state._continuation.pop(0)
            else:
                return results
        elif has_pending_decision(state):
            return results
    return results


# ---------------------------------------------------------------------------
# Lois passives v7.0 (R7 Le Curupira, R8 La Boiúna) & Vigie factorisée
# ---------------------------------------------------------------------------


def is_curupira_rank(state: GameState, rank_1_6: int) -> bool:
    """Vrai si R7 (Le Curupira) siège activement au rang `rank_1_6` (Recul 1 avant frappe + 0 avancée)."""
    if state.cfg.mode < 3 or state.cfg.profile_for_slot("R7") is None:
        return False
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return False
    return state.get_tactique_at_rank(rank_1_6 - 1) == TILE_R_BASE + 7


def is_boiuna_charge_rank(state: GameState, rank_1_6: int) -> bool:
    """Vrai si R8 (La Boiúna) siège sur `rank_1_6` ou un rang adjacent ±1 (Assaut -> Charge)."""
    if state.cfg.mode < 3 or state.cfg.profile_for_slot("R8") is None:
        return False
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return False
    r8_idx = state.find_tactique_rank(TILE_R_BASE + 8)
    if r8_idx is None:
        return False
    return abs((rank_1_6 - 1) - r8_idx) <= 1


def list_active_mobile_entries(
    state: GameState, *, rank_1_6: int | None = None
) -> list[tuple[int, int, int, int]]:
    """Retourne les `(seat, ray, m_type, active_rank_1_6)` des machines mobiles actives non résolues."""
    out: list[tuple[int, int, int, int]] = []
    for s in state.iter_hand_seats():
        if state.was_seat_altered_this_turn(s) or state.was_seat_cancelled_by_reve_this_turn(s):
            continue
        card, _, _, lec_m, bound_t = state.get_player_hand(s)
        if not (1 <= card <= 12):
            continue
        r, mt = (card - 1) // 2, (card - 1) % 2
        if state.is_machine_etouffee_this_turn(r, mt):
            continue
        if is_tactique_code(bound_t):
            eff_rank = bound_t
        elif state.step == STEP_3_2_REVEAL and 1 <= lec_m <= TRACK_LEN:
            eff_rank = lec_m
        else:
            continue
        pos, st, _ = state.get_machine_pos_status(r, mt)
        _, _, attacked = state.get_machine_turn_stats(r, mt)
        if st != MACHINE_STATUS_NORMAL or pos == 0 or attacked:
            continue
        if rank_1_6 is not None and eff_rank != rank_1_6:
            continue
        out.append((s, r, mt, eff_rank))
    return out


def _target_parcel_for_mobile(
    state: GameState, ray: int, pos: int, rank_1_6: int
) -> int | None:
    """Calcule la parcelle visée par une machine mobile en `(ray, pos)` au rang `rank_1_6` (avec R7)."""
    eff_pos = pos
    if is_curupira_rank(state, rank_1_6):
        p_back = state.next_non_razed_towards_border(ray, pos)
        if p_back is not None:
            eff_pos = p_back
    spec = state.cfg.tactique_spec(rank_1_6)
    for c_type in spec.cibles:
        if c_type == "SUR_PLACE":
            return eff_pos if not state.is_route_forestiere(ray, eff_pos) else None
        if c_type == "DEVANT":
            return state.next_non_razed_towards_heart(ray, eff_pos)
        if c_type == "DERRIERE":
            return state.next_non_razed_towards_border(ray, eff_pos)
    return None


def get_vigie_designated(state: GameState) -> dict[str, tuple[Any, ...]]:
    """Définition unique de « désigné par la Vigie » (INV-16) :
    - Si la Vigie pointe un rayon : ce rayon, ses parcelles non-Route et ses machines non retirées.
    - Si la Vigie pointe un rang 1..6 : ce rang, toute machine mobile active sur ce rang,
      son rayon et la parcelle réelle qu'elle vise.
    """
    active, kind, idx, _ = state.get_vigie_signal()
    if not active or not state.cfg.accessories_enabled:
        return {"rays": (), "ranks": (), "parcels": (), "machines": ()}

    if kind == VIGIE_KIND_RAY:
        if not (0 <= idx < state.cfg.n_players):
            return {"rays": (), "ranks": (), "parcels": (), "machines": ()}
        parcels = tuple(
            (idx, p)
            for p in range(1, state.cfg.p_max + 1)
            if not state.is_route_forestiere(idx, p)
        )
        machines: list[tuple[int, int]] = []
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(idx, mt)
            if st != MACHINE_STATUS_RETIRED and pos > 0:
                machines.append((idx, mt))
        return {
            "rays": (idx,),
            "ranks": (),
            "parcels": parcels,
            "machines": tuple(machines),
        }

    # VIGIE_KIND_RANK (idx = 0..5 -> rank_1_6 = idx + 1)
    rank_1_6 = idx + 1
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return {"rays": (), "ranks": (), "parcels": (), "machines": ()}

    entries = list_active_mobile_entries(state, rank_1_6=rank_1_6)
    rays_set: set[int] = set()
    parcels_set: set[tuple[int, int]] = set()
    machines_set: set[tuple[int, int]] = set()
    for _, r, mt, eff_rank in entries:
        pos, st, _ = state.get_machine_pos_status(r, mt)
        if st != MACHINE_STATUS_NORMAL or pos == 0:
            continue
        rays_set.add(r)
        machines_set.add((r, mt))
        tp = _target_parcel_for_mobile(state, r, pos, eff_rank)
        if tp is not None and not state.is_route_forestiere(r, tp):
            parcels_set.add((r, tp))
    return {
        "rays": tuple(sorted(rays_set)),
        "ranks": (rank_1_6,),
        "parcels": tuple(sorted(parcels_set)),
        "machines": tuple(sorted(machines_set)),
    }


# ---------------------------------------------------------------------------
# Implémentation des 7 Primitives Formelles v7.0
# ---------------------------------------------------------------------------


def prim_mod_seuil(
    state: GameState,
    delta: int,
    *,
    ray: int | None = None,
    p: int | None = None,
    m_type: int | None = None,
) -> None:
    if ray is not None and m_type is not None:
        state.add_machine_seuil_mod_turn(ray, m_type, delta)
    elif ray is not None and p is not None:
        state.add_parcel_seuil_mod_turn(ray, p, delta)
    elif ray is not None:
        for depth in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(ray, depth):
                state.add_parcel_seuil_mod_turn(ray, depth, delta)
    else:
        state.add_global_mod_seuil_turn(delta)


def prim_creation_entite(
    state: GameState,
    entity_type: str,
    *,
    ray: int = 0,
    p: int = 1,
    m_type: int = 0,
    count: int = 1,
    light_trigger: bool = True,
) -> None:
    """Primitive 2 : CREATION_ENTITE — Insecte, Piège, Croc, Sabotage, Écaille, Altération, Bug, Arbre."""
    assert count >= 1
    if entity_type == "INSECTE":
        if not state.cfg.has_insectes_peuple:
            return
        state.set_parcel_insectes(ray, p, min(255, state.get_parcel_insectes(ray, p) + count))
        _record_phys_ops(state, count)
        if light_trigger:
            state.light_trigger(TRIG_INSECTE)
            trk = _get_active_telemetry()
            if trk is not None:
                trk.on_trigger_lit(TRIG_INSECTE)
        return

    if entity_type == "PIEGE":
        assert not state.is_route_forestiere(ray, p), "Impossible de piéger une Route Forestière"
        if state.ray_has_personal_trap(ray):
            return
        state.set_parcel_piege(ray, p, PIEGE_ACTIF)
        _record_phys_ops(state, 1)
        trk = _get_active_telemetry()
        if trk is not None:
            trk.ok_pieges_placed += 1
            if light_trigger:
                trk.on_trigger_lit(TRIG_PIEGEAGE)
        if light_trigger:
            state.light_trigger(TRIG_PIEGEAGE)
        return

    if entity_type == "CROC":
        assert not state.is_route_forestiere(ray, p), "Impossible de poser le Croc sur une Route Forestière"
        state.set_croc_parcel(ray, p)
        _record_phys_ops(state, 1)
        return

    if entity_type == "SABOTAGE":
        moved = state.add_permanent_sabotage(count=count, from_depot=True)
        if moved > 0:
            trk = _get_active_telemetry()
            if trk is not None:
                trk.ok_sabotage_acquired += moved
                if light_trigger:
                    trk.on_trigger_lit(TRIG_SABOTAGE)
            if light_trigger:
                state.light_trigger(TRIG_SABOTAGE)
            _record_phys_ops(state, moved)
        return

    if entity_type == "ECAILLE":
        added = state.add_ecaille_to_bag(count=count)
        if added > 0:
            trk = _get_active_telemetry()
            if trk is not None:
                trk.ok_sabotage_acquired += added
                if light_trigger:
                    trk.on_trigger_lit(TRIG_SABOTAGE)
            if light_trigger:
                state.light_trigger(TRIG_SABOTAGE)
            _record_phys_ops(state, added)
        return

    if entity_type == "ALTERATION":
        pos, st, _ = state.get_machine_pos_status(ray, m_type)
        if st != MACHINE_STATUS_NORMAL or pos == 0:
            return
        if state.has_machine_alteration(ray, m_type):
            return
        state.set_machine_alteration(ray, m_type, True)
        _record_phys_ops(state, 1)
        return

    if entity_type == "BUG":
        if not state.cfg.has_insectes_peuple:
            return
        assert 1 <= p <= TRACK_LEN
        state.set_bugs_at_case(p, min(255, state.get_bugs_at_case(p) + count))
        _record_phys_ops(state, count)
        if light_trigger:
            state.light_trigger(TRIG_INSECTE)
            trk = _get_active_telemetry()
            if trk is not None:
                trk.on_trigger_lit(TRIG_INSECTE)
        return

    if entity_type == "ARBRE":
        assert not state.is_route_forestiere(ray, p)
        arbres = state.get_parcel_arbres(ray, p)
        souches = state.get_parcel_souches(ray, p)
        cap = state.cfg.parcel_token_cap(p)
        converted = min(count, souches, max(0, cap - arbres))
        if converted > 0:
            state.set_parcel_arbres_souches(ray, p, arbres + converted, souches - converted)
            _record_phys_ops(state, converted)
        return

    raise ValueError(f"CREATION_ENTITE inconnue : {entity_type}")


def prim_resolve_depot_non_3j(state: GameState) -> bool:
    """Résout immédiatement le Dépôt plein (2/2) lorsqu'il inclut un Insecte G13 (hors bonus 3J 2 Défenseurs)."""
    if state.depot_sabotage_stock < 1 or state.get_depot_total_occupancy() < DEPOT_CAP:
        return False
    verb_semer_au_sac(state, "SABOTAGE", 1)
    ins_disc = state.depot_insects
    if ins_disc > 0:
        state.depot_insects = 0
        _record_phys_ops(state, ins_disc)
    defs = state.list_defenders_on_depot()
    for s, d in defs:
        state.mark_defender_waiting(s, d)
    if defs:
        _record_phys_ops(state, len(defs))
    state.clear_depot_last_placer()
    trk = _get_active_telemetry()
    if trk is not None:
        trk.depot_activations += 1
    return True


def record_g13_choice(*, is_depot: bool) -> None:
    """Enregistre le choix de G13 Le Singe-Capucin (Campement vs parcelle) sans effet sur l'état."""
    trk = _get_active_telemetry()
    if trk is not None and hasattr(trk, "on_g13_choice"):
        trk.on_g13_choice(is_depot=is_depot)


def apply_machine_nid_contact(state: GameState, ray: int, p: int) -> bool:
    """INV-14 : zéro écrasement au contact hors Route Forestière."""
    _ = (state, ray, p)
    return False


def _tracked_defenders_at(
    state: GameState,
    *,
    src_ray: int,
    src_p: int,
    src_lisiere_slot: int | None = None,
    from_waiting: bool = False,
    src_seat: int | None = None,
) -> list[tuple[int, int]]:
    matched: list[tuple[int, int]] = []
    for s in range(state.cfg.n_players):
        if src_seat is not None and s != src_seat:
            continue
        for d in (0, 1):
            raw = state.get_player_def_loc_raw(s, d)
            if raw == 0:
                continue
            kind, a, b, _ = state.decode_def_loc(raw)
            if from_waiting:
                if kind == "WAITING":
                    matched.append((s, d))
            elif src_lisiere_slot is not None:
                if kind == "LISIERE" and a == src_lisiere_slot:
                    matched.append((s, d))
            elif kind == "FORET" and a == src_ray and b == src_p:
                matched.append((s, d))
    return matched


def prim_deplacement(
    state: GameState,
    entity_type: str,
    *,
    src_ray: int = 0,
    src_p: int = 1,
    dst_ray: int = 0,
    dst_p: int = 1,
    src_lisiere_slot: int | None = None,
    from_waiting: bool = False,
    src_seat: int | None = None,
    src_def_idx: int | None = None,
    preserve_posture: bool = False,
    m_type: int = 0,
    allow_ratissage: bool = False,
    global_track: str | None = None,
    global_case: int = 1,
    count: int = 1,
) -> bool:
    """Primitive 3 : DEPLACEMENT — déplace Insecte, Machine, Piège ou Défenseur."""
    if entity_type == "INSECTE":
        if not state.cfg.has_insectes_peuple:
            return False
        cur = state.get_parcel_insectes(src_ray, src_p)
        assert cur >= count
        state.set_parcel_insectes(src_ray, src_p, cur - count)
        if global_track == "BUG":
            state.set_bugs_at_case(global_case, min(255, state.get_bugs_at_case(global_case) + count))
        else:
            assert not state.is_route_forestiere(dst_ray, dst_p)
            state.set_parcel_insectes(
                dst_ray, dst_p, min(255, state.get_parcel_insectes(dst_ray, dst_p) + count)
            )
        _record_phys_ops(state, count)
        return True

    if entity_type == "MACHINE":
        pos, st, pending_s = state.get_machine_pos_status(src_ray, m_type)
        if st == MACHINE_STATUS_RETIRED or pos == 0:
            return False
        if st == MACHINE_STATUS_RATISSAGE and not allow_ratissage:
            return False
        assert not state.is_route_forestiere(dst_ray, dst_p)
        # G2 (allow_ratissage=True) : sortir une machine de Ratissage remet son jeton au sac (NORMAL)
        new_st = MACHINE_STATUS_NORMAL if st == MACHINE_STATUS_RATISSAGE else st
        state.set_machine_pos_status(dst_ray, m_type, dst_p, new_st, pending_s)
        _record_phys_ops(state, 1)
        return True

    if entity_type == "PIEGE":
        assert state.get_parcel_piege(src_ray, src_p) == PIEGE_ACTIF
        assert not state.is_route_forestiere(dst_ray, dst_p)
        assert state.get_parcel_piege(dst_ray, dst_p) == PIEGE_AUCUN
        state.set_parcel_piege(src_ray, src_p, PIEGE_AUCUN)
        state.set_parcel_piege(dst_ray, dst_p, PIEGE_ACTIF)
        _record_phys_ops(state, 1)
        return True

    if entity_type == "DEFENSEUR":
        assert count >= 1
        assert not state.is_route_forestiere(dst_ray, dst_p)
        if src_seat is not None and src_def_idx is not None:
            couche_flag = (
                state.is_defender_couche(src_seat, src_def_idx) if preserve_posture else False
            )
            state.place_defender_foret(
                src_seat, src_def_idx, dst_ray, dst_p, FACE_DEFINITIF, couche=couche_flag
            )
            _record_phys_ops(state, 1)
            return True
        tracked = _tracked_defenders_at(
            state,
            src_ray=src_ray,
            src_p=src_p,
            src_lisiere_slot=src_lisiere_slot,
            from_waiting=from_waiting,
            src_seat=src_seat,
        )
        moved_tracked = min(count, len(tracked))
        for idx in range(moved_tracked):
            s_id, d_id = tracked[idx]
            couche_flag = state.is_defender_couche(s_id, d_id) if preserve_posture else False
            state.place_defender_foret(
                s_id, d_id, dst_ray, dst_p, FACE_DEFINITIF, couche=couche_flag
            )
        rem_untracked = count - moved_tracked
        if rem_untracked > 0:
            assert src_lisiere_slot is None and not from_waiting
            cur = state.get_parcel_defenseurs(src_ray, src_p)
            assert cur >= rem_untracked
            state.set_parcel_defenseurs(src_ray, src_p, cur - rem_untracked)
            state.set_parcel_defenseurs(
                dst_ray, dst_p, state.get_parcel_defenseurs(dst_ray, dst_p) + rem_untracked
            )
        _record_phys_ops(state, count)
        return True

    raise ValueError(f"DEPLACEMENT inconnu : {entity_type}")


def prim_mod_puissance(
    state: GameState,
    ray: int,
    m_type: int,
    *,
    delta_rouges: int = 0,
    delta_bleus: int = 0,
    flip_rouge_to_bleu: int = 0,
) -> None:
    """Primitive 4 : MOD_PUISSANCE — ajuste les jetons Puissance rouges et bleus Surchauffe."""
    rouges, bleus = state.get_machine_tokens(ray, m_type)
    ops = 0
    if flip_rouge_to_bleu > 0:
        converted = min(flip_rouge_to_bleu, rouges)
        rouges -= converted
        bleus += converted
        ops += converted
    new_rouges = max(0, min(15, rouges + delta_rouges))
    new_bleus = max(0, min(15, bleus + delta_bleus))
    ops += abs(new_rouges - rouges) + abs(new_bleus - bleus)
    state.set_machine_tokens(ray, m_type, new_rouges, new_bleus)
    _record_phys_ops(state, ops)


def prim_permutation_piste(
    state: GameState,
    action: str,
    *,
    rank_a: int = 0,
    rank_b: int = 0,
    seat: int = 0,
    seat_a: int = 0,
    seat_b: int = 0,
    delta_m: int = 0,
    rebind_tactique: bool = False,
) -> bool:
    """Primitive 5 : PERMUTATION_PISTE — glissement libre Rêve, échange ou décalage dé M."""
    if action == "SLIDE_REVE_FREE_LEFT":
        assert 0 <= rank_a < TRACK_LEN
        new_rank = state.slide_reve_1_free_left(rank_a)
        if new_rank is None:
            return False
        _record_phys_ops(state, 1)
        return True

    if action == "SWAP_RANKS":
        assert 0 <= rank_a < TRACK_LEN and 0 <= rank_b < TRACK_LEN
        if rank_a == rank_b:
            return False
        state.swap_tactique_ranks(rank_a, rank_b)
        _record_phys_ops(state, 1)
        return True

    if action == "SWAP_MACHINE_RANKS":
        if seat_a == seat_b:
            return False
        card_a, d1_a, d2_a, lec_a, bound_a = state.get_player_hand(seat_a)
        card_b, d1_b, d2_b, lec_b, bound_b = state.get_player_hand(seat_b)
        state.set_player_hand(seat_a, card_a, d1_a, d2_a, lec_b, bound_b)
        state.set_player_hand(seat_b, card_b, d1_b, d2_b, lec_a, bound_a)
        _record_phys_ops(state, 2)
        return True

    if action == "SHIFT_LECTURE_M":
        card, d1, d2, lec_m, bound_t = state.get_player_hand(seat)
        if lec_m == 0:
            return False
        new_m = max(1, min(6, lec_m + delta_m))
        new_bound = new_m if (rebind_tactique and 1 <= card <= 12 and bound_t > 0) else bound_t
        state.set_player_hand(seat, card, d1, d2, new_m, new_bound)
        if new_m != lec_m:
            _record_phys_ops(state, 1)
            return True
        return False

    raise ValueError(f"PERMUTATION_PISTE inconnue : {action}")


def prim_partage_info_etat_gardien(
    state: GameState,
    action: str,
    *,
    case_1_6: int = 1,
    event_ctx: dict[str, Any] | None = None,
) -> bool:
    """Primitive 7 : PARTAGE_INFO_ETAT_GARDIEN — Piste-horloge directe à 90° & paravents (INV-10)."""
    if action == "OPEN_PARAVENTS":
        if not state.paravents_ouverts:
            state.paravents_ouverts = True
            extra_bonus_op = (
                1
                if (
                    state.cfg.bonus_draw_mode != BONUS_DRAW_NONE
                    and state.get_player_hand(BONUS_SEAT)[0] != CARD_NONE
                )
                else 0
            )
            _record_phys_ops(state, state.cfg.n_players + extra_bonus_op)
        return True

    if action == "TRIGGER_GARDIEN_AT_ICON":
        g_num, tilted = state.get_gardien_at_case(case_1_6)
        if g_num == 0 or tilted:
            return False
        # Incline le Gardien à 90° (1 activation max/tour sauf Redresser G4, INV-10)
        state.set_gardien_tilted(case_1_6, True)
        state.mark_gardien_opened_this_turn(case_1_6)
        _record_phys_ops(state, 1)
        trk = _get_active_telemetry()
        if trk is not None:
            trk.record_tile_activation(f"G{g_num}", 1)
        payload: dict[str, Any] = {"slot_id": f"G{g_num}", "case": case_1_6}
        if event_ctx:
            payload.update(event_ctx)
        dispatch_hook(state, HOOK_GARDIEN_OUVERTURE, payload)
        return True

    if action == "RETURN_GARDIEN_TO_LISIERE":
        g_num, _ = state.get_gardien_at_case(case_1_6)
        if g_num == 0:
            return False
        state.set_gardien_at_case(case_1_6, 0, False)
        extra_ops = 0
        l_slot = state.find_lisiere_slot_by_tile_id(f"G{g_num}")
        if l_slot is not None:
            st, _ = state.get_lisiere_tile_state(l_slot)
            if st == LISIERE_CONSTRUCTED:
                for s_l, d_l in _tracked_defenders_at(
                    state, src_ray=0, src_p=1, src_lisiere_slot=l_slot
                ):
                    state.mark_defender_waiting(s_l, d_l)
                    extra_ops += 1
                state.set_lisiere_tile_state(l_slot, LISIERE_UNCONSTRUCTED, 0)
        _record_phys_ops(state, 1 + extra_ops)
        return True

    raise ValueError(f"PARTAGE_INFO_ETAT_GARDIEN inconnue : {action}")


def prim_mod_loi_du_coeur(state: GameState, law_id: str, *, active: bool = True) -> bool:
    _ = (state, law_id, active)
    return active


# ---------------------------------------------------------------------------
# Les 8 Verbes du Cœur v7.0 & Primitives natives Essaim (INV-17)
# ---------------------------------------------------------------------------


def verb_refroidir(state: GameState, ray: int, m_type: int, count: int = 1) -> int:
    """Verbe 1 (Refroidir) : retourne jusqu'à `count` Rouges existants en Bleus Surchauffe (−1)."""
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos == 0 or count <= 0:
        return 0
    rouges, _ = state.get_machine_tokens(ray, m_type)
    converted = min(count, rouges)
    if converted <= 0:
        return 0
    prim_mod_puissance(state, ray, m_type, flip_rouge_to_bleu=converted)
    return converted


def verb_alterer(state: GameState, ray: int, m_type: int) -> bool:
    """Verbe 2 (Altérer) : pose 1 Altération sur une machine mobile qui n'en porte pas (jamais Ratissage)."""
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st != MACHINE_STATUS_NORMAL or pos == 0:
        return False
    if state.has_machine_alteration(ray, m_type):
        return False
    prim_creation_entite(state, "ALTERATION", ray=ray, m_type=m_type)
    return True


def verb_reculer(
    state: GameState, ray: int, m_type: int, *, allow_ratissage: bool = False
) -> bool:
    """Verbe 3 (Reculer) : déplace une machine d'1 parcelle vers la bordure en sautant les Routes.

    Sans effet en Ratissage sauf `allow_ratissage=True` (Twist Fort G2 L'Anaconda vert : remet aussi
    le jeton Machine au sac via MACHINE_STATUS_NORMAL). Déclenche `HOOK_MACHINE_RECUL` (R7).
    """
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos <= 1:
        return False
    if st == MACHINE_STATUS_RATISSAGE and not allow_ratissage:
        return False
    dst_p = state.next_non_razed_towards_border(ray, pos)
    if dst_p is None:
        return False
    moved = prim_deplacement(
        state,
        "MACHINE",
        src_ray=ray,
        src_p=pos,
        dst_ray=ray,
        dst_p=dst_p,
        m_type=m_type,
        allow_ratissage=allow_ratissage,
    )
    if moved:
        dispatch_hook(
            state,
            HOOK_MACHINE_RECUL,
            {"ray": ray, "m_type": m_type, "old_pos": pos, "new_pos": dst_p},
        )
    return moved


def verb_etouffer(
    state: GameState, ray: int, m_type: int, *, seat: int | None = None
) -> bool:
    """Verbe 4 (Étouffer) : neutralise toute l'activation restante de la machine à ce tour (90° + dé retiré)."""
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos == 0:
        return False
    already = state.is_machine_etouffee_this_turn(ray, m_type)
    state.mark_machine_etouffee_this_turn(ray, m_type)
    if st == MACHINE_STATUS_NORMAL:
        target_code = machine_card_code(ray, m_type)
        holder = seat
        if holder is None:
            for s in state.iter_hand_seats():
                c_code, _, _, _, _ = state.get_player_hand(s)
                if c_code == target_code:
                    holder = s
                    break
        if holder is not None:
            c_code, d1, d2, lec_m, bound_t = state.get_player_hand(holder)
            if c_code == target_code and bound_t != 0:
                state.set_player_hand(holder, c_code, d1, d2, lec_m, 0)
    if not already:
        _record_phys_ops(state, 1)
    return not already


def verb_semer_au_sac(
    state: GameState, token_type: str = "SABOTAGE", count: int = 1
) -> int:
    """Verbe 5 (Semer au sac) : glisse `count` jetons disponibles (SABOTAGE du Dépôt ou ECAILLE) sans icône."""
    assert count >= 1
    if token_type == "SABOTAGE":
        before = state.sabotage_pending_count
        prim_creation_entite(state, "SABOTAGE", count=count, light_trigger=False)
        return max(0, state.sabotage_pending_count - before)
    if token_type == "ECAILLE":
        before = state.count_total_ecailles_in_play()
        prim_creation_entite(state, "ECAILLE", count=count, light_trigger=False)
        return max(0, state.count_total_ecailles_in_play() - before)
    raise ValueError(f"verb_semer_au_sac type inconnu : {token_type}")


def verb_glisser_reve(
    state: GameState,
    rank_0_5: int,
    *,
    dst_rank_0_5: int | None = None,
) -> int | None:
    """Verbe 6 (Glisser un Rêve) : déplace un Rêve vers un rang libre avec ses Défenseurs (sans Insectes)."""
    assert 0 <= rank_0_5 < TRACK_LEN
    if not is_reve_code(state.get_tactique_at_rank(rank_0_5)):
        return None
    if dst_rank_0_5 is not None:
        if state.move_reve_to_free_rank(rank_0_5, dst_rank_0_5):
            _record_phys_ops(state, 1)
            return dst_rank_0_5
        return None
    new_r = state.slide_reve_1_free_left(rank_0_5)
    if new_r is not None:
        _record_phys_ops(state, 1)
    return new_r


def verb_relever(
    state: GameState,
    seat: int,
    def_idx: int,
    *,
    dst_ray: int | None = None,
    dst_p: int | None = None,
) -> bool:
    """Verbe 7 (Relever) : remet DEBOUT un Défenseur couché (en place ou sur `(dst_ray, dst_p)`)."""
    raw = state.get_player_def_loc_raw(seat, def_idx)
    if raw == 0 or raw == 255:
        return False
    if dst_ray is not None and dst_p is not None:
        if state.is_route_forestiere(dst_ray, dst_p):
            return False
        state.place_defender_foret(seat, def_idx, dst_ray, dst_p, FACE_DEFINITIF, couche=False)
        _record_phys_ops(state, 1)
        return True
    kind, _, _, _ = state.decode_def_loc(raw)
    if kind in ("FORET", "ROUTE") and state.is_defender_couche(seat, def_idx):
        state.set_defender_couche(seat, def_idx, False)
        _record_phys_ops(state, 1)
        return True
    return False


def verb_redresser(state: GameState, case_1_6: int) -> bool:
    """Verbe 8 (Redresser) : remet droit un Gardien incliné à 90° sur la Piste-horloge (G4)."""
    if not state.is_gardien_tilted(case_1_6):
        return False
    state.set_gardien_tilted(case_1_6, False)
    _record_phys_ops(state, 1)
    return True


def prim_deplacement_nid(
    state: GameState, m_num: int, dst_ray: int, dst_p: int
) -> bool:
    """Déménagement unifié d'un Nid (INV-17) : emporte tous ses Insectes et Défenseurs (postures gardées)."""
    pos_info = state.get_nid_position(m_num)
    if pos_info is None:
        return False
    src_ray, src_p, active = pos_info
    if (src_ray, src_p) == (dst_ray, dst_p):
        return False
    if state.is_route_forestiere(dst_ray, dst_p):
        return False
    existing_nid, _ = state.get_parcel_nid(dst_ray, dst_p)
    if existing_nid != 0:
        return False
    state.set_parcel_nid(dst_ray, dst_p, m_num, active_ce_tour=active)
    ins = state.get_parcel_insectes(src_ray, src_p)
    if ins > 0:
        state.set_parcel_insectes(src_ray, src_p, 0)
        state.set_parcel_insectes(
            dst_ray, dst_p, min(255, state.get_parcel_insectes(dst_ray, dst_p) + ins)
        )
    for s_id, d_id in state.list_defenders_on_parcel(src_ray, src_p):
        couche = state.is_defender_couche(s_id, d_id)
        state.place_defender_foret(s_id, d_id, dst_ray, dst_p, FACE_DEFINITIF, couche=couche)
    _record_phys_ops(state, 1)
    return True


def prim_insecte_take_with_priming(
    state: GameState, src: tuple[Any, ...]
) -> bool:
    """Prélève 1 Insecte depuis `src` (ou réserve si 0 Insecte en jeu — Amorçage natif INV-17)."""
    if not state.cfg.has_insectes_peuple:
        return False
    tag = src[0]
    if tag == "RESERVE":
        if state.count_total_insects_on_board() == 0:
            _record_phys_ops(state, 1)
            return True
        return False
    if tag == "PARCEL":
        r, p = int(src[1]), int(src[2])
        cur = state.get_parcel_insectes(r, p)
        if cur <= 0:
            return False
        state.set_parcel_insectes(r, p, cur - 1)
        _record_phys_ops(state, 1)
        return True
    if tag == "BUG":
        c = int(src[1])
        cur = state.get_bugs_at_case(c)
        if cur <= 0:
            return False
        state.set_bugs_at_case(c, cur - 1)
        _record_phys_ops(state, 1)
        return True
    return False


def list_targeted_parcels(state: GameState) -> tuple[tuple[int, int], ...]:
    """Retourne toutes les « parcelles ciblées » actuelles (mobiles non Étouffées + Ratissages, avec R7)."""
    targeted: set[tuple[int, int]] = set()
    n = state.cfg.n_players

    for _, r, mt, eff_rank in list_active_mobile_entries(state):
        pos, st, _ = state.get_machine_pos_status(r, mt)
        if st != MACHINE_STATUS_NORMAL or pos == 0:
            continue
        tp = _target_parcel_for_mobile(state, r, pos, eff_rank)
        if tp is not None and not state.is_route_forestiere(r, tp):
            targeted.add((r, tp))

    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if state.is_machine_etouffee_this_turn(r, mt):
                continue
            pos, st, _ = state.get_machine_pos_status(r, mt)
            _, _, attacked = state.get_machine_turn_stats(r, mt)
            if (
                st == MACHINE_STATUS_RATISSAGE
                and pos > 0
                and not attacked
                and not state.is_route_forestiere(r, pos)
            ):
                targeted.add((r, pos))

    return tuple(sorted(targeted))


def list_machines_targeting_parcel(
    state: GameState,
    ray: int,
    p: int,
    *,
    mobile_only: bool = False,
) -> tuple[tuple[int, int], ...]:
    """Retourne les machines `(ray, m_type)` non Étouffées n'ayant pas encore frappé qui visent `(ray, p)`."""
    matched: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()

    for _, r, mt, eff_rank in list_active_mobile_entries(state):
        if r != ray:
            continue
        pos, st, _ = state.get_machine_pos_status(r, mt)
        if st != MACHINE_STATUS_NORMAL or pos == 0:
            continue
        tp = _target_parcel_for_mobile(state, r, pos, eff_rank)
        if tp == p and (r, mt) not in seen:
            seen.add((r, mt))
            matched.append((r, mt))

    if not mobile_only:
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if state.is_machine_etouffee_this_turn(ray, mt):
                continue
            pos, st, _ = state.get_machine_pos_status(ray, mt)
            _, _, attacked = state.get_machine_turn_stats(ray, mt)
            if (
                st == MACHINE_STATUS_RATISSAGE
                and pos == p
                and not attacked
                and not state.is_route_forestiere(ray, pos)
                and (ray, mt) not in seen
            ):
                seen.add((ray, mt))
                matched.append((ray, mt))

    return tuple(sorted(matched))
