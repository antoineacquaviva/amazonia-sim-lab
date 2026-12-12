"""Nids M1..M5 en mode Cœur V8 à blanc (`V8-C6-Blanc`, fenêtre unique `HOOK_ECLOSION`, 0 effet Recto)."""

from __future__ import annotations

from typing import Any

from engine.effects.registry import register_tile
from engine.primitives import HOOK_ECLOSION
from engine.state import GameState

__all__ = (
    "NID_BLANC_SLOTS_V9",
    "handle_nid_blanc_v9",
)

NID_BLANC_SLOTS_V9: tuple[str, ...] = (
    "M1",
    "M2",
    "M3",
    "M4",
    "M5",
)


def handle_nid_blanc_v9(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    """Exécution à blanc sur la fenêtre Éclosion (validation sans mutation d'état)."""
    if hook != HOOK_ECLOSION or not state.cfg.has_insectes_peuple:
        return None
    return str(ctx.get("slot_id", ""))


@register_tile("M1", "A", (HOOK_ECLOSION,))
def _m1(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_nid_blanc_v9(state, hook, ctx)


@register_tile("M2", "A", (HOOK_ECLOSION,))
def _m2(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_nid_blanc_v9(state, hook, ctx)


@register_tile("M3", "A", (HOOK_ECLOSION,))
def _m3(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_nid_blanc_v9(state, hook, ctx)


@register_tile("M4", "A", (HOOK_ECLOSION,))
def _m4(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_nid_blanc_v9(state, hook, ctx)


@register_tile("M5", "A", (HOOK_ECLOSION,))
def _m5(state: GameState, hook: str, ctx: dict[str, Any]) -> str | None:
    return handle_nid_blanc_v9(state, hook, ctx)
