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
    # AUDIT [DEAD-06 | CODE-MORT | MINEUR] : renseigné par core.py mais lu par aucun effet. Piste : supprimer le
    # champ.
    stifled_machine: tuple[int, int] | None = None
    trigger_machine: tuple[int, int] | None = None
    trigger_origin_parcel: int = 0
    parade_excess: int = 0
    is_rebound: bool = False


TileWindowHandler = Callable[[CoreState, Any, TileContext, bool], None]
DefenseBonusFn = Callable[[CoreState, int, int, int], int]
SeuilDeltaFn = Callable[[CoreState, int, int, int, int, str], int]


@dataclass(frozen=True, slots=True)
class TileEffectDef:
    effect_kind: str
    windows: frozenset[str] = frozenset()
    handler: TileWindowHandler | None = None
    replaces_base_eclosion: bool = False
    # AUDIT [DEAD-06 | CODE-MORT | MINEUR] : les deux crochets continus (défense et Seuil), leurs drapeaux
    # globaux et leurs boucles ne servent à aucun des 71 profils : G3:B et R3:A sont codés en dur dans
    # query_continuous_defense_bonus. Piste : brancher ces effets sur les crochets, ou retirer les crochets.
    defense_bonus_fn: DefenseBonusFn | None = None
    seuil_delta_fn: SeuilDeltaFn | None = None


_EFFECT_REGISTRY: dict[str, TileEffectDef] = {}
_HAS_DEFENSE_BONUS_FN: bool = False
_HAS_SEUIL_DELTA_FN: bool = False


def register_tile_effect(defn: TileEffectDef) -> TileEffectDef:
    global _HAS_DEFENSE_BONUS_FN, _HAS_SEUIL_DELTA_FN
    for w in defn.windows:
        assert w in ALL_TILE_WINDOWS, f"Fenetre tuile inconnue : {w}"
    _EFFECT_REGISTRY[defn.effect_kind] = defn
    if defn.defense_bonus_fn is not None:
        _HAS_DEFENSE_BONUS_FN = True
    if defn.seuil_delta_fn is not None:
        _HAS_SEUIL_DELTA_FN = True
    return defn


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
    if track:
        act_tid = (
            st.cfg.frontier_slots[ctx.slot_idx]
            if 0 <= ctx.slot_idx < len(st.cfg.frontier_slots)
            else ctx.tile_id
        )
        # AUDIT [STAT-05 | STATISTIQUE | MAJEUR] : compte les appels du gestionnaire, pas les effets : un PASSER
        # ou une cible vide valent une activation, et les 21 profils sans gestionnaire (R4:A, M1:B, R3:A...)
        # restent à 0. Piste : compter seulement si l'appel a produit au moins un geste physique, et poser une
        # sonde sur chaque effet continu.
        st.metrics.tile_acts_by_id[act_tid] = (
            st.metrics.tile_acts_by_id.get(act_tid, 0) + 1
        )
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
                defn.handler(st, agent, ctx, track)
            return
    defn.handler(st, agent, ctx, track)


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

    fam = SYNERGY_META[ctx.tile_id][0]
    if fam == "GARDIEN" and ctx.window == WINDOW_GARDIEN:
        r0, r1 = st.cfg.frontier_rays(ctx.slot_idx)
        rec = [
            ("RECULER", rm, mt)
            for rm in st.cfg.ordered_seats()
            if rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not st.mach_retired[rm][mt]
            and st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt]) is not None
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
        nr, np = ctx.nid_pos
        opts: list[tuple[Any, ...]] = [("PONDRE", nr, np)]
        pb = st.next_boisee_vers_bordure(nr, np)
        if pb is not None:
            opts.append(("PONDRE", nr, pb))
        ph = st.next_boisee_vers_coeur(nr, np)
        if ph is not None:
            opts.append(("PONDRE", nr, ph))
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
