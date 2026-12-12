"""Gardiens G1..G15 en mode Cœur V8 à blanc (`V8-C6-Blanc`, fenêtre unique `HOOK_ICONE`, 0 effet Recto)."""

from __future__ import annotations

from typing import Any

from engine.effects.registry import register_tile
from engine.primitives import HOOK_ICONE
from engine.state import GameState

__all__ = (
    "GARDIEN_BLANC_SLOTS_V9",
    "handle_gardien_blanc_v9",
)

GARDIEN_BLANC_SLOTS_V9: tuple[str, ...] = (
    "G1",
    "G2",
    "G3",
    "G4",
    "G5",
    "G6",
    "G7",
    "G8",
    "G9",
    "G10",
    "G11",
    "G12",
    "G13",
    "G14",
    "G15",
)


def handle_gardien_blanc_v9(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    """Exécution à blanc sur la fenêtre Icône (validation sans mutation d'état)."""
    if hook != HOOK_ICONE or state.cfg.nb_animaux_sauvages <= 0:
        return None
    return str(ctx.get("slot_id", ""))


@register_tile("G1", "A", (HOOK_ICONE,))
def _g1(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G2", "A", (HOOK_ICONE,))
def _g2(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G3", "A", (HOOK_ICONE,))
def _g3(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G4", "A", (HOOK_ICONE,))
def _g4(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G5", "A", (HOOK_ICONE,))
def _g5(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G6", "A", (HOOK_ICONE,))
def _g6(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G7", "A", (HOOK_ICONE,))
def _g7(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G8", "A", (HOOK_ICONE,))
def _g8(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G9", "A", (HOOK_ICONE,))
def _g9(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G10", "A", (HOOK_ICONE,))
def _g10(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G11", "A", (HOOK_ICONE,))
def _g11(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G12", "A", (HOOK_ICONE,))
def _g12(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G13", "A", (HOOK_ICONE,))
def _g13(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G14", "A", (HOOK_ICONE,))
def _g14(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)


@register_tile("G15", "A", (HOOK_ICONE,))
def _g15(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_gardien_blanc_v9(state, hook, ctx)
