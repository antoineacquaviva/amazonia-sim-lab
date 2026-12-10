"""Primitives formelles, 4 Fenêtres exclusives et 6 Verbes officiels du Cœur V8 scellé (100 % stdlib PyPy 3.11)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple

from engine.state import (
    MACHINE_STATUS_RETIRED,
    MARKER_NONE,
    SYNERGY_META,
    TRACK_LEN,
    GameState,
)

__all__ = (
    "ALL_TILE_WINDOWS_V8",
    "CAUSE_EVEIL_FORET",
    "CAUSE_REVEIL_GARDIENS",
    "CAUSE_REVE_RANG_1",
    "CAUSE_SOMMEIL_AND_EVEIL",
    "CAUSE_SOMMEIL_PATRON",
    "CAUSE_TOUR_7",
    "CAUSE_TOUR_8",
    "DEC_EFFET_TUILE",
    "HOOK_ECLOSION",
    "HOOK_EFFECT_RESUME",
    "HOOK_ICONE",
    "HOOK_LOI_PASSIVE",
    "HOOK_REVE_PT1",
    "HOOK_REVE_PT2",
    "HOOK_REVE_PT3",
    "DecisionRequest",
    "EffectHandler",
    "GameOver",
    "TileRegistration",
    "clear_tile_registry",
    "dispatch_hook",
    "get_tile_registration",
    "list_registered_tiles",
    "push_effect_decision",
    "register_tile",
    "verb_alterer",
    "verb_etouffer",
    "verb_glisser_reve",
    "verb_pondre_k",
    "verb_reculer",
    "verb_semer_au_sac",
)

CAUSE_TOUR_7: str = "TOUR_7_ATTEINT"
CAUSE_TOUR_8: str = "TOUR_8_ATTEINT"
CAUSE_SOMMEIL_PATRON: str = "SOMMEIL_PATRON"
CAUSE_EVEIL_FORET: str = "EVEIL_FORET"
CAUSE_SOMMEIL_AND_EVEIL: str = "SOMMEIL_AND_EVEIL"

# Alias de continuité analytique (requêtes DuckDB / digests historiques)
CAUSE_REVE_RANG_1: str = CAUSE_SOMMEIL_PATRON
CAUSE_REVEIL_GARDIENS: str = CAUSE_EVEIL_FORET

DEC_EFFET_TUILE: str = "EFFET_TUILE"

# Les 4 Fenêtres exclusives V8 (« Une famille, une fenêtre », § 11.1)
HOOK_ICONE: str = "WINDOW_ICONE"
HOOK_ECLOSION: str = "WINDOW_ECLOSION"
HOOK_REVE_PT1: str = "WINDOW_REVE_PT1"
HOOK_REVE_PT2: str = "WINDOW_REVE_PT2"
HOOK_REVE_PT3: str = "WINDOW_REVE_PT3"
HOOK_LOI_PASSIVE: str = "WINDOW_LOI_PASSIVE"
HOOK_EFFECT_RESUME: str = "WINDOW_EFFECT_RESUME"

ALL_TILE_WINDOWS_V8: frozenset[str] = frozenset(
    {
        HOOK_ICONE,
        HOOK_ECLOSION,
        HOOK_REVE_PT1,
        HOOK_REVE_PT2,
        HOOK_REVE_PT3,
        HOOK_LOI_PASSIVE,
        HOOK_EFFECT_RESUME,
    }
)


class DecisionRequest(NamedTuple):
    """Requête atomique de décision adressée à un unique joueur décideur."""

    decideur: int
    decision_type: str
    options: tuple[Any, ...]
    context: dict[str, Any]


class GameOver(NamedTuple):
    """Résultat final immuable d'une partie."""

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


_TILE_REGISTRY: dict[tuple[str, str], TileRegistration] = {}


def register_tile(
    slot_id: str,
    profile: str,
    hooks: Sequence[str] = (),
) -> Callable[[EffectHandler], EffectHandler]:
    """Décorateur d'enregistrement stateless d'une tuile sur sa fenêtre V8."""
    hooks_tup = tuple(hooks)
    for h in hooks_tup:
        assert h in ALL_TILE_WINDOWS_V8, f"Fenêtre V8 inconnue pour {slot_id}:{profile} : {h}"

    def _decorator(fn: EffectHandler) -> EffectHandler:
        _TILE_REGISTRY[(slot_id, profile)] = TileRegistration(
            slot_id=slot_id,
            profile=profile,
            hooks=hooks_tup,
            handler=fn,
        )
        return fn

    return _decorator


def get_tile_registration(slot_id: str, profile: str) -> TileRegistration | None:
    return _TILE_REGISTRY.get((slot_id, profile))


def list_registered_tiles() -> tuple[tuple[str, str], ...]:
    return tuple(sorted(_TILE_REGISTRY.keys()))


def clear_tile_registry() -> None:
    _TILE_REGISTRY.clear()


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
    req = DecisionRequest(
        decideur=decideur,
        decision_type=decision_type,
        options=tuple(options),
        context=dict(context),
    )
    state._continuation.append(
        ("EFFECT_RESUME", slot_id, profile, resume_tag, resume_payload, dict(context))
    )
    state._continuation.append(("WAIT_DECISION", req))
    return req


def dispatch_hook(
    state: GameState,
    hook_name: str,
    ctx: dict[str, Any] | None = None,
) -> list[Any]:
    """Dispatche une fenêtre V8 vers la ou les tuiles actives concernées."""
    if state.cfg.mode < 3:
        return []
    payload = dict(ctx) if ctx is not None else {}
    target_slot = payload.get("slot_id")
    results: list[Any] = []
    if isinstance(target_slot, str):
        prof = state.cfg.profile_for_slot(target_slot)
        if prof is None:
            return []
        reg = _TILE_REGISTRY.get((target_slot, prof))
        if reg is not None and hook_name in reg.hooks:
            payload.setdefault("profile", prof)
            payload.setdefault("gouverneur", SYNERGY_META[target_slot][1])
            results.append(reg.handler(state, hook_name, payload))
        return results

    for slot_idx, slot_id in enumerate(state.cfg.lisiere_slots):
        st, _ = state.get_lisiere_tile_state(slot_idx)
        if st != 2:  # LISIERE_CONSTRUCTED uniquement (§ 1.4 Règle d'or 3)
            continue
        prof = state.cfg.profile_for_slot(slot_id)
        if prof is None:
            continue
        reg = _TILE_REGISTRY.get((slot_id, prof))
        if reg is not None and hook_name in reg.hooks:
            local_ctx = dict(payload)
            local_ctx["slot_id"] = slot_id
            local_ctx["profile"] = prof
            local_ctx["gouverneur"] = SYNERGY_META[slot_id][1]
            results.append(reg.handler(state, hook_name, local_ctx))
    return results


# =========================================================================
# Les six Verbes officiels du Cœur V8 (§ 11.2)
# =========================================================================


def _notify_ops(state: GameState, telemetry: Any | None, count: int, *, insect_ops: int = 0) -> None:
    if telemetry is not None and count > 0:
        telemetry.record_physical_ops(state, count)
    if telemetry is not None and insect_ops > 0 and hasattr(telemetry, "record_insect_ops"):
        telemetry.record_insect_ops(state, insect_ops)


def verb_reculer(
    state: GameState,
    ray: int,
    m_type: int,
    *,
    telemetry: Any | None = None,
) -> bool:
    """Reculer : déplacer 1 machine d'1 parcelle survivante vers la bordure (Routes sautées)."""
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos <= 0:
        return False
    dst_p = state.next_non_razed_towards_border(ray, pos)
    if dst_p is None:
        return False
    state.set_machine_pos_status(ray, m_type, dst_p, st)
    _notify_ops(state, telemetry, 1)
    return True


def verb_etouffer(
    state: GameState,
    ray: int,
    m_type: int,
    *,
    telemetry: Any | None = None,
) -> bool:
    """Étouffer : retirer le marqueur d'engagement d'1 machine active de La fumée du cigare."""
    col = state.get_machine_engaged_col(ray, m_type)
    mk = state.get_machine_marker_kind(ray, m_type)
    if col == 0 or mk == MARKER_NONE:
        return False
    state.release_machine_marker_to_discard(ray, m_type)
    state.mark_machine_etouffee_this_turn(ray, m_type)
    _notify_ops(state, telemetry, 1)
    return True


def verb_alterer(
    state: GameState,
    ray: int,
    m_type: int,
    *,
    telemetry: Any | None = None,
) -> bool:
    """Altérer : poser 1 jeton de la Réserve d'Altération sur 1 machine en forêt sans Altération."""
    if not state.cfg.has_entites_peuple or state.alteration_reserve <= 0:
        return False
    pos, st, _ = state.get_machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos <= 0 or state.has_machine_alteration(ray, m_type):
        return False
    state.alteration_reserve -= 1
    state.set_machine_alteration(ray, m_type, True)
    _notify_ops(state, telemetry, 1)
    return True


def verb_semer_au_sac(
    state: GameState,
    count: int = 1,
    *,
    salt: int = 0,
    telemetry: Any | None = None,
) -> int:
    """Semer au sac : glisser dans le sac opaque jusqu'à `count` Sabotages du Campement (sans icône)."""
    if state.cfg.is_v90:
        return 0
    seeded = 0
    for idx in range(count):
        if state.seed_sabotage_from_campement_into_bag(salt=salt + idx):
            seeded += 1
        else:
            break
    if seeded > 0:
        _notify_ops(state, telemetry, seeded)
    return seeded


def verb_glisser_reve(
    state: GameState,
    src_col_1_6: int,
    dst_col_1_6: int,
    *,
    telemetry: Any | None = None,
) -> bool:
    """Glisser un Rêve : déplacer une tuile Rêve (et ses Défenseurs) vers une colonne libre."""
    if state.cfg.is_v90 and src_col_1_6 == 1 and dst_col_1_6 == 0:
        r_num = state.get_reve_num_at_col(1)
        if r_num == 0:
            return False
        slot_idx = state.find_lisiere_slot_by_tile_id(f"R{r_num}")
        if slot_idx is None:
            return False
        for s, d_idx in list(state.list_defenders_on_reve_case(1)):
            state.remove_player_defender(s, d_idx)
        state.root_tile_on_frontier(slot_idx)
        _notify_ops(state, telemetry, 1)
        return True
    if not (1 <= src_col_1_6 <= TRACK_LEN and 1 <= dst_col_1_6 <= TRACK_LEN):
        return False
    if state.move_reve_to_free_col(src_col_1_6, dst_col_1_6):
        _notify_ops(state, telemetry, 1)
        return True
    return False


def verb_pondre_k(
    state: GameState,
    ray: int,
    p: int,
    k: int = 1,
    *,
    fallback_sources: Sequence[tuple[int, int]] = (),
    telemetry: Any | None = None,
) -> int:
    """Pondre k : placer jusqu'à k Insectes de la réserve (ou prélevés ailleurs si réserve vide, § 11.2)."""
    if not state.cfg.has_insectes_peuple or k <= 0 or state.is_route_forestiere(ray, p):
        return 0
    placed = 0
    phys_ops = 0
    src_iter = iter(fallback_sources)
    for _ in range(k):
        if state.essaim_reserve > 0:
            state.essaim_reserve -= 1
            state.set_parcel_insectes(ray, p, state.get_parcel_insectes(ray, p) + 1)
            placed += 1
            phys_ops += 1
        else:
            relocated = False
            for src_r, src_p in src_iter:
                if (src_r, src_p) == (ray, p) or state.is_route_forestiere(src_r, src_p):
                    continue
                cur_src = state.get_parcel_insectes(src_r, src_p)
                if cur_src > 0:
                    state.set_parcel_insectes(src_r, src_p, cur_src - 1)
                    state.set_parcel_insectes(ray, p, state.get_parcel_insectes(ray, p) + 1)
                    placed += 1
                    phys_ops += 1
                    relocated = True
                    break
            if not relocated:
                break
    if phys_ops > 0:
        _notify_ops(state, telemetry, phys_ops, insect_ops=phys_ops)
    return placed
