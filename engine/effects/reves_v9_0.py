"""Rêves R1..R10 en mode Cœur V8 à blanc (`V8-C6-Blanc`, fenêtre `HOOK_REVE_PT2`, 0 effet Recto)."""

from __future__ import annotations

from typing import Any

from engine.effects.registry import register_tile
from engine.primitives import HOOK_REVE_PT2
from engine.state import GameState

__all__ = (
    "REVE_BLANC_SLOTS_V9",
    "handle_reve_blanc_v9",
)

REVE_BLANC_SLOTS_V9: tuple[str, ...] = (
    "R1",
    "R2",
    "R3",
    "R4",
    "R5",
    "R6",
    "R7",
    "R8",
    "R9",
    "R10",
)


def handle_reve_blanc_v9(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    """Exécution à blanc sur la fenêtre Rêve point 2 (validation sans mutation d'état)."""
    if hook != HOOK_REVE_PT2 or state.cfg.nb_peuples_oniriques <= 0:
        return None
    return str(ctx.get("slot_id", ""))


@register_tile("R1", "A", (HOOK_REVE_PT2,))
def _r1(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R2", "A", (HOOK_REVE_PT2,))
def _r2(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R3", "A", (HOOK_REVE_PT2,))
def _r3(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R4", "A", (HOOK_REVE_PT2,))
def _r4(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R5", "A", (HOOK_REVE_PT2,))
def _r5(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R6", "A", (HOOK_REVE_PT2,))
def _r6(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R7", "A", (HOOK_REVE_PT2,))
def _r7(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R8", "A", (HOOK_REVE_PT2,))
def _r8(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R9", "A", (HOOK_REVE_PT2,))
def _r9(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)


@register_tile("R10", "A", (HOOK_REVE_PT2,))
def _r10(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_reve_blanc_v9(state, hook, ctx)
