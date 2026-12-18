"""Registre modulaire des 4 fenetres de tuiles, effets continus et choix BGA a zero clic."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from engine.assises import SYNERGY_META
from engine.state import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_ACTIVE,
    CoreState,
    PlayerObs,
)

if TYPE_CHECKING:
    from engine.core import CoreAgent

WINDOW_GARDIEN: str = "GARDIEN_TRIGGER"
WINDOW_REVE_ETOUFFE: str = "REVE_ETOUFFE"
WINDOW_REVE_GLISSE: str = "REVE_GLISSE"
WINDOW_NID_ECLOSION: str = "NID_ECLOSION"

ALL_TILE_WINDOWS: frozenset[str] = frozenset(
    {
        WINDOW_GARDIEN,
        WINDOW_REVE_ETOUFFE,
        WINDOW_REVE_GLISSE,
        WINDOW_NID_ECLOSION,
    }
)


@dataclass(frozen=True, slots=True)
class TileContext:
    slot_idx: int
    tile_id: str
    gouverneur_seat: int
    window: str
    trigger_code: int = 0
    reve_col: int = 0
    nid_pos: tuple[int, int] | None = None
    trigger_machine: tuple[int, int] | None = None
    trigger_origin_parcel: int = 0
    parade_excess: int = 0
    is_rebound: bool = False
    just_etouffed: bool = False


TileWindowHandler = Callable[[CoreState, Any, TileContext, bool], None]
DefenseBonusFn = Callable[[CoreState, int, int, int], int]
SeuilDeltaFn = Callable[[CoreState, int, int, int, int, str], int]


@dataclass(frozen=True, slots=True)
class TileEffectDef:
    effect_kind: str
    windows: frozenset[str] = frozenset()
    handler: TileWindowHandler | None = None
    replaces_base_eclosion: bool = False
    defense_bonus_fn: DefenseBonusFn | None = None
    seuil_delta_fn: SeuilDeltaFn | None = None


_EFFECT_REGISTRY: dict[str, TileEffectDef] = {}
_HAS_DEFENSE_BONUS_FN: bool = False
_HAS_SEUIL_DELTA_FN: bool = False


def _refresh_hook_flags() -> None:
    global _HAS_DEFENSE_BONUS_FN, _HAS_SEUIL_DELTA_FN
    _HAS_DEFENSE_BONUS_FN = any(
        d.defense_bonus_fn is not None for d in _EFFECT_REGISTRY.values()
    )
    _HAS_SEUIL_DELTA_FN = any(
        d.seuil_delta_fn is not None for d in _EFFECT_REGISTRY.values()
    )


def register_tile_effect(defn: TileEffectDef) -> TileEffectDef:
    for w in defn.windows:
        assert w in ALL_TILE_WINDOWS, f"Fenetre tuile inconnue : {w}"
    _EFFECT_REGISTRY[defn.effect_kind] = defn
    _refresh_hook_flags()
    return defn


def unregister_tile_effect(effect_kind: str) -> None:
    _EFFECT_REGISTRY.pop(effect_kind, None)
    _refresh_hook_flags()


def get_tile_effect(effect_kind: str) -> TileEffectDef:
    return _EFFECT_REGISTRY[effect_kind]


def list_registered_effect_kinds() -> tuple[str, ...]:
    return tuple(sorted(_EFFECT_REGISTRY.keys()))


def resolve_tile_choice(
    st: CoreState,
    agent: CoreAgent,
    seat: int,
    tile_id: str,
    window: str,
    options: Sequence[tuple[Any, ...]],
    *,
    allow_pass: bool = False,
    track: bool = True,
) -> tuple[Any, ...] | None:
    """Applique la regle BGA n° 4 : 0 clic si 0 ou 1 seule option obligatoire."""
    if not options:
        return None
    if not allow_pass and len(options) == 1:
        return options[0]
    full_opts: tuple[tuple[Any, ...], ...] = (
        (("PASSER",), *options) if allow_pass else tuple(options)
    )
    obs = PlayerObs(st, seat, agent.open_paravents, agent.blind_all_paravents)
    ch = agent.choose_tile_effect(obs, tile_id, window, full_opts)
    if track:
        st.metrics.record_pause(seat, len(full_opts))
    return None if ch[0] == "PASSER" else ch


def dispatch_tile_window(
    st: CoreState,
    agent: CoreAgent,
    ctx: TileContext,
    *,
    track: bool = True,
) -> None:
    if (
        ctx.window in (WINDOW_REVE_ETOUFFE, WINDOW_REVE_GLISSE)
        and ctx.tile_id.startswith("R")
    ):
        eff_kind = st.effective_reve_effect(int(ctx.tile_id[1:]))
    else:
        eff_kind = st.cfg.tile_spec(ctx.tile_id).effect_kind
    defn = _EFFECT_REGISTRY[eff_kind]
    if ctx.window not in defn.windows or defn.handler is None:
        return

    act_tid = (
        st.cfg.frontier_slots[ctx.slot_idx]
        if 0 <= ctx.slot_idx < len(st.cfg.frontier_slots)
        else ctx.tile_id
    )
    # Si G11:A copie une autre tuile sur son propre emplacement, l'appel externe credite deja G11.
    skip_inner_g11 = ctx.is_rebound and act_tid == "G11" and ctx.tile_id != "G11"

    enter_gard_assaut = track and ctx.window == WINDOW_GARDIEN and st.etape == 4
    prev_gard_assaut = st.metrics._in_gardien_assaut_window
    if enter_gard_assaut:
        st.metrics._in_gardien_assaut_window = True
    try:
        if (
            ctx.window == WINDOW_GARDIEN
            and ctx.tile_id.startswith("G")
            and ctx.slot_idx == st.slot_of_tile(ctx.tile_id)
        ):
            g_num = int(ctx.tile_id[1:])
            pollen = st.gardien_pollen[g_num]
            if pollen > 0:
                orig_b = next(
                    (ti + 1 for ti, gl in enumerate(st.gardiens_by_trig) if g_num in gl),
                    0,
                )
                st.gardien_pollen[g_num] = 0
                st.essaim_reserve += pollen
                if track:
                    st.metrics.add_ops(min(5, max(1, st.etape)), pollen)
                for rep in range(1 + pollen):
                    if rep > 0 and (
                        orig_b == 0 or g_num not in st.gardiens_by_trig[orig_b - 1]
                    ):
                        break
                    ops_before = st.metrics.phys_ops
                    defn.handler(st, agent, ctx, track)
                    if track and not skip_inner_g11 and st.metrics.phys_ops > ops_before:
                        st.metrics.record_tile_material(act_tid, st.tour)
                return

        ops_before = st.metrics.phys_ops
        defn.handler(st, agent, ctx, track)
        if track and not skip_inner_g11 and st.metrics.phys_ops > ops_before:
            st.metrics.record_tile_material(act_tid, st.tour)
    finally:
        if enter_gard_assaut:
            st.metrics._in_gardien_assaut_window = prev_gard_assaut


def query_continuous_defense_bonus(st: CoreState, r: int, p: int) -> int:
    tot = 0
    if st.duel_bridged is not None:
        br0, br1, bp = st.duel_bridged
        if p == bp and r in (br0, br1):
            tot += 1
    if st.etape == 4 and st.current_assaut_col > 0:
        rn = st.reve_by_col[st.current_assaut_col - 1]
        if rn > 0 and st.effective_reve_effect(rn) == "R3_A_ELLE_FAIT_FACE":
            tot += st.reve_total_occupants(rn) + (1 if st.duel_on_reve == rn else 0)
    souches_here = st.souches[r][p - 1]
    if souches_here > 0:
        for rn_8 in st.reve_by_col:
            if rn_8 > 0 and st.effective_reve_effect(rn_8) == "R8_A_RACINES":
                sl_r8 = st.slot_of_tile(f"R{rn_8}")
                if sl_r8 is not None and r in st.cfg.frontier_rays(sl_r8):
                    tot += souches_here
    if _HAS_DEFENSE_BONUS_FN:
        for sl, st_code in enumerate(st.slot_status):
            if st_code != STATUS_ACTIVE:
                continue
            tid = st.cfg.frontier_slots[sl]
            defn = _EFFECT_REGISTRY[st.cfg.tile_spec(tid).effect_kind]
            if defn.defense_bonus_fn is not None:
                tot += defn.defense_bonus_fn(st, sl, r, p)
    return tot


def query_continuous_seuil_delta(
    st: CoreState, col_c: int, r: int, p: int, tac: str
) -> int:
    if not _HAS_SEUIL_DELTA_FN:
        return 0
    tot = 0
    for sl, st_code in enumerate(st.slot_status):
        if st_code != STATUS_ACTIVE:
            continue
        tid = st.cfg.frontier_slots[sl]
        defn = _EFFECT_REGISTRY[st.cfg.tile_spec(tid).effect_kind]
        if defn.seuil_delta_fn is not None:
            tot += defn.seuil_delta_fn(st, sl, col_c, r, p, tac)
    return tot


def _handle_etalon(
    st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool
) -> None:
    from engine.core import verb_glisser, verb_pondre, verb_reculer
    from engine.regles import peut_machine_reculer

    fam = SYNERGY_META[ctx.tile_id][0]
    if fam == "GARDIEN" and ctx.window == WINDOW_GARDIEN:
        if st.cfg.is_95a:
            if ctx.trigger_machine is not None:
                rm, mt = ctx.trigger_machine
                if peut_machine_reculer(st, rm, mt):
                    verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)
                return
            r0, r1 = st.cfg.frontier_rays(ctx.slot_idx)
            rec = [
                ("RECULER", rm, mt)
                for rm in st.cfg.ordered_seats()
                if rm in (r0, r1)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if peut_machine_reculer(st, rm, mt)
            ]
            ch = resolve_tile_choice(
                st,
                agent,
                ctx.gouverneur_seat,
                ctx.tile_id,
                ctx.window,
                rec,
                allow_pass=False,
                track=track,
            )
            if ch is not None and ch[0] == "RECULER":
                verb_reculer(
                    st, agent, int(ch[1]), int(ch[2]), from_gardien=True, track=track
                )
            return
        r0, r1 = st.cfg.frontier_rays(ctx.slot_idx)
        rec = [
            ("RECULER", rm, mt)
            for rm in st.cfg.ordered_seats()
            if rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if peut_machine_reculer(st, rm, mt)
        ]
        ch = resolve_tile_choice(
            st,
            agent,
            ctx.gouverneur_seat,
            ctx.tile_id,
            ctx.window,
            rec,
            allow_pass=True,
            track=track,
        )
        if ch is not None and ch[0] == "RECULER":
            verb_reculer(
                st, agent, int(ch[1]), int(ch[2]), from_gardien=True, track=track
            )
    elif fam == "REVE" and ctx.window in (WINDOW_REVE_ETOUFFE, WINDOW_REVE_GLISSE):
        r_num = SYNERGY_META[ctx.tile_id][2]
        verb_glisser(st, r_num, track=track)
    elif fam == "CROISSANCE" and ctx.window == WINDOW_NID_ECLOSION:
        if st.essaim_reserve <= 0 or ctx.nid_pos is None:
            return
        from engine.regles import cases_eclosion

        nr, np = ctx.nid_pos
        opts: list[tuple[Any, ...]] = [("PONDRE", r, p) for r, p in cases_eclosion(st, nr, np)]
        ch = resolve_tile_choice(
            st,
            agent,
            ctx.gouverneur_seat,
            ctx.tile_id,
            ctx.window,
            opts,
            allow_pass=False,
            track=track,
        )
        if ch is not None:
            verb_pondre(st, int(ch[1]), int(ch[2]), 1, track=track)


register_tile_effect(TileEffectDef("NEUTRE", frozenset()))
register_tile_effect(
    TileEffectDef(
        "ETALON",
        frozenset(
            {
                WINDOW_GARDIEN,
                WINDOW_REVE_ETOUFFE,
                WINDOW_REVE_GLISSE,
                WINDOW_NID_ECLOSION,
            }
        ),
        handler=_handle_etalon,
    )
)
