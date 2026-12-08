"""Catalogue Canon v7.0 — Les 15 Gardiens Piste-horloge (G1..G15, profil 'A').

100 % stateless, stdlib pure PyPy 3.11, zéro `_buf`, zéro `random`, zéro dette mémorielle (`mem_debt == 0`).
Source de vérité : `contracts/tiles_canon_v7_0.json` & `docs/sources_v7/tuiles_v7.md`.
"""

from __future__ import annotations

from typing import Any

from engine.effects.registry import register_tile
from engine.primitives import (
    HOOK_EFFECT_RESUME,
    HOOK_GARDIEN_OUVERTURE,
    get_vigie_designated,
    list_active_mobile_entries,
    prim_creation_entite,
    prim_deplacement,
    prim_insecte_take_with_priming,
    prim_mod_puissance,
    prim_resolve_depot_non_3j,
    push_effect_decision,
    record_g13_choice,
    verb_alterer,
    verb_etouffer,
    verb_glisser_reve,
    verb_reculer,
    verb_redresser,
    verb_refroidir,
    verb_relever,
    verb_semer_au_sac,
)
from engine.state import (
    DEPOT_CAP,
    DUEL_DEFI,
    DUEL_NONE,
    DUEL_TERRITOIRE_TENU,
    FACE_DEFINITIF,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RETIRED,
    STEP_3_2_REVEAL,
    TRACK_LEN,
    GameState,
    is_reve_code,
)

__all__ = (
    "g1_jaguar_v7_0",
    "g2_anaconda_v7_0",
    "g3_atele_v7_0",
    "g4_ara_v7_0",
    "g5_iguane_v7_0",
    "g6_toucan_v7_0",
    "g7_tapir_v7_0",
    "g8_boto_v7_0",
    "g9_caiman_v7_0",
    "g10_corail_v7_0",
    "g11_martin_pecheur_v7_0",
    "g12_ibijau_v7_0",
    "g13_capucin_v7_0",
    "g14_teju_v7_0",
    "g15_colibri_v7_0",
)


def _gov(state: GameState, peuple: str) -> int:
    s = state.cfg.seat_of_peuple(peuple)
    return s if s is not None else 0


def _non_route_parcels_of_rays(
    state: GameState, rays: tuple[int, ...] | list[int]
) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()
    for r in rays:
        if not (0 <= r < state.cfg.n_players):
            continue
        for p in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(r, p) and (r, p) not in seen:
                seen.add((r, p))
                out.append((r, p))
    return out


def _all_non_route_parcels(state: GameState) -> list[tuple[int, int]]:
    return _non_route_parcels_of_rays(state, tuple(range(state.cfg.n_players)))


def _peuple_rays(state: GameState, peuples: tuple[str, ...]) -> list[int]:
    out: list[int] = []
    for p_code in peuples:
        s = state.cfg.seat_of_peuple(p_code)
        if s is not None and s not in out:
            out.append(s)
    return out


# ---------------------------------------------------------------------------
# G1 — Le Jaguar (M > R, Parade)
# ---------------------------------------------------------------------------


@register_tile("G1", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g1_jaguar_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G1 Le Jaguar v7.0 : Défenseurs de cette Parade finissent debout ; Duel sur rayon -> Croc sur ce rayon."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        p_ray = ctx.get("parade_ray")
        p_depth = ctx.get("parade_p")
        if p_ray is not None and p_depth is not None:
            r_i, p_i = int(p_ray), int(p_depth)
            if not state.is_route_forestiere(r_i, p_i):
                state.set_parcel_defenders_posture(r_i, p_i, couche=False)
            d_st, d_r, _ = state.get_duel_state()
            if d_st != DUEL_NONE and d_r == r_i:
                parcels = _non_route_parcels_of_rays(state, (r_i,))
                if parcels:
                    opts: list[Any] = ["PASSER", *(("CROC", r, p) for r, p in parcels)]
                    push_effect_decision(
                        state,
                        _gov(state, "M"),
                        tuple(opts),
                        {"effect_kind": "G1_CROC_RAY", "ray": r_i},
                        slot_id="G1",
                        profile="A",
                        resume_tag="G1_CROC",
                    )
        return

    if hook == HOOK_EFFECT_RESUME:
        ch = ctx["choice"]
        if ch != "PASSER":
            prim_creation_entite(state, "CROC", ray=int(ch[1]), p=int(ch[2]))


# ---------------------------------------------------------------------------
# G2 — L'Anaconda vert (R > M, Piégeage, TWIST FORT)
# ---------------------------------------------------------------------------


@register_tile("G2", "A", hooks=(HOOK_GARDIEN_OUVERTURE,))
def g2_anaconda_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G2 L'Anaconda vert v7.0 : Reculer 1 la machine piégée (même Ratissage -> jeton au sac) ; Duel ou bordure -> Refroidir."""
    if hook != HOOK_GARDIEN_OUVERTURE:
        return
    t_ray = ctx.get("trapped_ray")
    t_mt = ctx.get("trapped_m_type")
    if t_ray is None or t_mt is None:
        return
    r_i, mt_i = int(t_ray), int(t_mt)
    moved = verb_reculer(state, r_i, mt_i, allow_ratissage=True)
    d_st, d_r, _ = state.get_duel_state()
    if (d_st != DUEL_NONE and d_r == r_i) or (not moved):
        verb_refroidir(state, r_i, mt_i, 1)


# ---------------------------------------------------------------------------
# G3 — L'Atèle (M > O, Piégeage)
# ---------------------------------------------------------------------------


@register_tile("G3", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g3_atele_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G3 L'Atèle v7.0 : Déplace 1 Défenseur (posture gardée) parcelle à Arbre -> voisin ou Vigie (+ Duel optionnel)."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        n = state.cfg.n_players
        vigie_parcels = set(get_vigie_designated(state)["parcels"])
        d_st, d_r, d_p = state.get_duel_state()
        moves: list[tuple[Any, ...]] = []
        for s in range(n):
            for d in (0, 1):
                kind, r_src, p_src, _ = state.decode_def_loc(state.get_player_def_loc_raw(s, d))
                if kind != "FORET" or state.get_parcel_arbres(r_src, p_src) < 1:
                    continue
                neighbor_rays = {(r_src - 1) % n, (r_src + 1) % n}
                has_duel = d_st != DUEL_NONE and d_r == r_src and d_p == p_src
                for r_dst in range(n):
                    for p_dst in range(1, state.cfg.p_max + 1):
                        if (r_dst, p_dst) == (r_src, p_src):
                            continue
                        if state.get_parcel_arbres(r_dst, p_dst) < 1:
                            continue
                        if r_dst not in neighbor_rays and (r_dst, p_dst) not in vigie_parcels:
                            continue
                        moves.append((s, d, r_dst, p_dst, False))
                        if has_duel:
                            moves.append((s, d, r_dst, p_dst, True))
        if not moves:
            return
        push_effect_decision(
            state,
            _gov(state, "M"),
            ("PASSER", *moves),
            {"effect_kind": "G3_MOVE_DEF"},
            slot_id="G3",
            profile="A",
            resume_tag="G3_MOVE",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        ch = ctx["choice"]
        if ch == "PASSER":
            return
        s, d, r_dst, p_dst, carry_duel = int(ch[0]), int(ch[1]), int(ch[2]), int(ch[3]), bool(ch[4])
        prim_deplacement(
            state,
            "DEFENSEUR",
            src_seat=s,
            src_def_idx=d,
            dst_ray=r_dst,
            dst_p=p_dst,
            preserve_posture=True,
        )
        if carry_duel:
            d_st, _, _ = state.get_duel_state()
            if d_st != DUEL_NONE and not state.is_route_forestiere(r_dst, p_dst):
                state.set_duel_state_at(r_dst, p_dst, d_st)


# ---------------------------------------------------------------------------
# G4 — L'Ara rouge (O > M, Alerte, TWIST LEGER)
# ---------------------------------------------------------------------------


def _g4_list_other_tilted(state: GameState) -> list[int]:
    out: list[int] = []
    for c in range(1, TRACK_LEN + 1):
        g_num, tilted = state.get_gardien_at_case(c)
        if g_num > 0 and g_num != 4 and tilted:
            out.append(c)
    return out


def _g4_list_relever_targets(state: GameState) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    couches = state.list_couche_defenders(
        include_foret=True, include_reve=True, include_waiting=True, include_route=False
    )
    dst_set: set[tuple[int, int]] = set(_non_route_parcels_of_rays(state, _peuple_rays(state, ("O", "M"))))
    for rp in get_vigie_designated(state)["parcels"]:
        dst_set.add((int(rp[0]), int(rp[1])))
    return couches, sorted(dst_set)


def _g4_prompt_relever(state: GameState) -> None:
    couches, dsts = _g4_list_relever_targets(state)
    if not couches or not dsts:
        return
    opts = tuple((s, d, r, p) for s, d in couches for r, p in dsts)
    if len(opts) == 1:
        s, d, r, p = opts[0]
        verb_relever(state, s, d, dst_ray=r, dst_p=p)
        return
    push_effect_decision(
        state,
        _gov(state, "O"),
        opts,
        {"effect_kind": "G4_RELEVER"},
        slot_id="G4",
        profile="A",
        resume_tag="G4_RELEVER",
    )


@register_tile("G4", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g4_ara_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G4 L'Ara rouge v7.0 : Redresser 1 autre Gardien OU Relever 1 couché vers O/M/Vigie ; Duel Territoire->Défi = les deux."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        other_tilted = _g4_list_other_tilted(state)
        couches, dsts = _g4_list_relever_targets(state)
        can_redresser = bool(other_tilted)
        can_relever = bool(couches and dsts)
        can_flip_both = state.get_duel_state()[0] == DUEL_TERRITOIRE_TENU and (
            can_redresser or can_relever
        )
        modes: list[str] = []
        if can_redresser:
            modes.append("REDRESSER")
        if can_relever:
            modes.append("RELEVER")
        if can_flip_both:
            modes.append("FLIP_DUEL_BOTH")
        if not modes:
            return
        if len(modes) == 1:
            mode = modes[0]
            if mode == "REDRESSER":
                if len(other_tilted) == 1:
                    verb_redresser(state, other_tilted[0])
                else:
                    push_effect_decision(
                        state,
                        _gov(state, "O"),
                        tuple(other_tilted),
                        {"effect_kind": "G4_REDRESSER"},
                        slot_id="G4",
                        profile="A",
                        resume_tag="G4_REDRESSER",
                        resume_payload=(0,),
                    )
            elif mode == "RELEVER":
                _g4_prompt_relever(state)
            return
        push_effect_decision(
            state,
            _gov(state, "O"),
            tuple(modes),
            {"effect_kind": "G4_CHOOSE_MODE"},
            slot_id="G4",
            profile="A",
            resume_tag="G4_MODE",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "G4_MODE":
            mode = str(ch)
            do_both = mode == "FLIP_DUEL_BOTH"
            if do_both:
                state.flip_duel_to_defi()
            if mode in ("REDRESSER", "FLIP_DUEL_BOTH"):
                other_tilted = _g4_list_other_tilted(state)
                if len(other_tilted) == 1:
                    verb_redresser(state, other_tilted[0])
                    if do_both:
                        _g4_prompt_relever(state)
                elif len(other_tilted) > 1:
                    push_effect_decision(
                        state,
                        _gov(state, "O"),
                        tuple(other_tilted),
                        {"effect_kind": "G4_REDRESSER"},
                        slot_id="G4",
                        profile="A",
                        resume_tag="G4_REDRESSER",
                        resume_payload=(1 if do_both else 0,),
                    )
                elif do_both:
                    _g4_prompt_relever(state)
            elif mode == "RELEVER":
                _g4_prompt_relever(state)
        elif tag == "G4_REDRESSER":
            verb_redresser(state, int(ch))
            if int(ctx["payload"][0]):
                _g4_prompt_relever(state)
        elif tag == "G4_RELEVER":
            s, d, r, p = int(ch[0]), int(ch[1]), int(ch[2]), int(ch[3])
            verb_relever(state, s, d, dst_ray=r, dst_p=p)


# ---------------------------------------------------------------------------
# G5 — L'Iguane vert (R > O, Sabotage)
# ---------------------------------------------------------------------------


@register_tile("G5", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g5_iguane_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G5 L'Iguane vert v7.0 : Semer 1 Écaille ; poser/déplacer Croc sous la Vigie (sinon R/O)."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        verb_semer_au_sac(state, "ECAILLE", 1)
        vigie_p = get_vigie_designated(state)["parcels"]
        cands = list(vigie_p) if vigie_p else _non_route_parcels_of_rays(state, _peuple_rays(state, ("R", "O")))
        if not cands:
            return
        if len(cands) == 1:
            prim_creation_entite(state, "CROC", ray=int(cands[0][0]), p=int(cands[0][1]))
            return
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(cands),
            {"effect_kind": "G5_CROC"},
            slot_id="G5",
            profile="A",
            resume_tag="G5_CROC",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        ch = ctx["choice"]
        prim_creation_entite(state, "CROC", ray=int(ch[0]), p=int(ch[1]))


# ---------------------------------------------------------------------------
# G6 — Le Toucan toco (O > R, Parade)
# ---------------------------------------------------------------------------


@register_tile("G6", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g6_toucan_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G6 Le Toucan toco v7.0 : Sous Vigie (sinon O/R), Refroidir 1 machine OU Reculer 1 mobile ; >= 2 Bleus -> Étouffer."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        vigie_m = get_vigie_designated(state)["machines"]
        if vigie_m:
            machines = list(vigie_m)
        else:
            machines = []
            for r in _peuple_rays(state, ("O", "R")):
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    pos, st, _ = state.get_machine_pos_status(r, mt)
                    if st != MACHINE_STATUS_RETIRED and pos > 0:
                        machines.append((r, mt))
        opts: list[tuple[str, int, int]] = []
        for r, mt in machines:
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st == MACHINE_STATUS_RETIRED or pos == 0:
                continue
            rouges, _ = state.get_machine_tokens(r, mt)
            if rouges >= 1:
                opts.append(("REFROIDIR", r, mt))
            if st == MACHINE_STATUS_NORMAL and state.next_non_razed_towards_border(r, pos) is not None:
                opts.append(("RECULER", r, mt))
        if not opts:
            return
        if len(opts) == 1:
            act, r, mt = opts[0]
            if act == "REFROIDIR":
                verb_refroidir(state, r, mt, 1)
                if state.get_machine_tokens(r, mt)[1] >= 2:
                    verb_etouffer(state, r, mt)
            else:
                verb_reculer(state, r, mt)
            return
        push_effect_decision(
            state,
            _gov(state, "O"),
            tuple(opts),
            {"effect_kind": "G6_COOL_OR_BACK"},
            slot_id="G6",
            profile="A",
            resume_tag="G6_ACT",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        act, r, mt = str(ctx["choice"][0]), int(ctx["choice"][1]), int(ctx["choice"][2])
        if act == "REFROIDIR":
            verb_refroidir(state, r, mt, 1)
            if state.get_machine_tokens(r, mt)[1] >= 2:
                verb_etouffer(state, r, mt)
        else:
            verb_reculer(state, r, mt)


# ---------------------------------------------------------------------------
# G7 — Le Tapir (M > H, Alerte, TWIST FORT)
# ---------------------------------------------------------------------------


def _g7_prompt_duel_move(state: GameState, dst_ray: int) -> None:
    d_st, _, _ = state.get_duel_state()
    if d_st == DUEL_NONE:
        return
    parcels = _non_route_parcels_of_rays(state, (dst_ray,))
    if not parcels:
        return
    push_effect_decision(
        state,
        _gov(state, "M"),
        ("PASSER", *parcels),
        {"effect_kind": "G7_DUEL_MOVE", "ray": dst_ray},
        slot_id="G7",
        profile="A",
        resume_tag="G7_DUEL",
    )


@register_tile("G7", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g7_tapir_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G7 Le Tapir v7.0 : 1 Défenseur (couché partout ou debout M/H) -> debout sur Route (sinon M/H) + déplacer Duel."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        mh_rays = set(_peuple_rays(state, ("M", "H")))
        elig_defs: list[tuple[int, int]] = state.list_couche_defenders(
            include_foret=True, include_reve=True, include_waiting=True, include_route=True
        )
        seen_defs = set(elig_defs)
        for s in range(state.cfg.n_players):
            for d in (0, 1):
                if (s, d) in seen_defs:
                    continue
                kind, a, _, _ = state.decode_def_loc(state.get_player_def_loc_raw(s, d))
                if kind == "FORET" and a in mh_rays and not state.is_defender_couche(s, d):
                    elig_defs.append((s, d))
                    seen_defs.add((s, d))
        if not elig_defs:
            return

        routes: list[tuple[int, int]] = []
        for r in range(state.cfg.n_players):
            for p in range(1, state.cfg.p_max + 1):
                if state.is_route_forestiere(r, p):
                    routes.append((r, p))
        if routes:
            dsts = tuple(("ROUTE", r, p) for r, p in routes)
        else:
            fallback = _non_route_parcels_of_rays(state, _peuple_rays(state, ("M", "H")))
            if not fallback:
                return
            dsts = tuple(("FORET", r, p) for r, p in fallback)

        opts: list[Any] = ["PASSER"]
        for s, d in elig_defs:
            for d_kind, dr, dp in dsts:
                opts.append((s, d, d_kind, dr, dp))
        push_effect_decision(
            state,
            _gov(state, "M"),
            tuple(opts),
            {"effect_kind": "G7_GUARD_ROUTE"},
            slot_id="G7",
            profile="A",
            resume_tag="G7_PLACE",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if ch == "PASSER":
            return
        if tag == "G7_PLACE":
            s, d, d_kind, dr, dp = int(ch[0]), int(ch[1]), str(ch[2]), int(ch[3]), int(ch[4])
            if d_kind == "ROUTE":
                state.place_defender_route_standing(s, d, dr, dp)
            else:
                state.place_defender_foret(s, d, dr, dp, FACE_DEFINITIF, couche=False)
            _g7_prompt_duel_move(state, dr)
        elif tag == "G7_DUEL":
            d_st, _, _ = state.get_duel_state()
            if d_st != DUEL_NONE and not state.is_route_forestiere(int(ch[0]), int(ch[1])):
                state.set_duel_state_at(int(ch[0]), int(ch[1]), d_st)


# ---------------------------------------------------------------------------
# G8 — Le Boto (M > E, Rêve)
# ---------------------------------------------------------------------------


def _g8_step_duel(state: GameState) -> None:
    me_parcels = _non_route_parcels_of_rays(state, _peuple_rays(state, ("M", "E")))
    if not me_parcels:
        return
    if len(me_parcels) == 1:
        _g8_apply_duel_and_alter(state, me_parcels[0][0], me_parcels[0][1])
        return
    push_effect_decision(
        state,
        _gov(state, "M"),
        tuple(me_parcels),
        {"effect_kind": "G8_DUEL_ME"},
        slot_id="G8",
        profile="A",
        resume_tag="G8_DUEL",
    )


def _g8_apply_duel_and_alter(state: GameState, r: int, p: int) -> None:
    d_st, _, _ = state.get_duel_state()
    face = d_st if d_st != DUEL_NONE else DUEL_DEFI
    state.set_duel_state_at(r, p, face)
    mobiles: list[tuple[int, int]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, st, _ = state.get_machine_pos_status(r, mt)
        if st == MACHINE_STATUS_NORMAL and pos > 0 and not state.has_machine_alteration(r, mt):
            mobiles.append((r, mt))
    if len(mobiles) == 1:
        verb_alterer(state, mobiles[0][0], mobiles[0][1])
    elif len(mobiles) > 1:
        push_effect_decision(
            state,
            _gov(state, "M"),
            tuple(mobiles),
            {"effect_kind": "G8_ALTER_RAY", "ray": r},
            slot_id="G8",
            profile="A",
            resume_tag="G8_ALTER",
        )


@register_tile("G8", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g8_boto_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G8 Le Boto v7.0 : Glisser 1 Rêve 1G ; poser/déplacer Duel sur M/E + Altérer 1 mobile de ce rayon."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        glidable = [
            idx
            for idx in range(1, TRACK_LEN)
            if is_reve_code(state.get_tactique_at_rank(idx))
            and not is_reve_code(state.get_tactique_at_rank(idx - 1))
        ]
        if len(glidable) == 1:
            verb_glisser_reve(state, glidable[0])
            _g8_step_duel(state)
        elif len(glidable) > 1:
            push_effect_decision(
                state,
                _gov(state, "M"),
                tuple(glidable),
                {"effect_kind": "G8_SLIDE_REVE"},
                slot_id="G8",
                profile="A",
                resume_tag="G8_SLIDE",
            )
        else:
            _g8_step_duel(state)
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "G8_SLIDE":
            verb_glisser_reve(state, int(ch))
            _g8_step_duel(state)
        elif tag == "G8_DUEL":
            _g8_apply_duel_and_alter(state, int(ch[0]), int(ch[1]))
        elif tag == "G8_ALTER":
            verb_alterer(state, int(ch[0]), int(ch[1]))


# ---------------------------------------------------------------------------
# G9 — Le Caïman noir (R > H, Rêve | Parade)
# ---------------------------------------------------------------------------


def _g9_maybe_cool(state: GameState, r_ch: int, reculed: bool) -> None:
    tambour_p = state.get_humain_tambour_parcel()
    tambour_here = tambour_p is not None and tambour_p[0] == r_ch
    if not (tambour_here or not reculed):
        return
    coolable: list[tuple[int, int]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, st, _ = state.get_machine_pos_status(r_ch, mt)
        if st != MACHINE_STATUS_RETIRED and pos > 0 and state.get_machine_tokens(r_ch, mt)[0] >= 1:
            coolable.append((r_ch, mt))
    if len(coolable) == 1:
        verb_refroidir(state, coolable[0][0], coolable[0][1], 1)
    elif len(coolable) > 1:
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(coolable),
            {"effect_kind": "G9_COOL", "ray": r_ch},
            slot_id="G9",
            profile="A",
            resume_tag="G9_COOL",
        )


def _g9_after_croc(state: GameState, r_ch: int) -> None:
    reculables: list[tuple[int, int]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, st, _ = state.get_machine_pos_status(r_ch, mt)
        if st == MACHINE_STATUS_NORMAL and pos > 1 and state.next_non_razed_towards_border(r_ch, pos) is not None:
            reculables.append((r_ch, mt))
    if not reculables:
        _g9_maybe_cool(state, r_ch, False)
    elif len(reculables) == 1:
        ok = verb_reculer(state, reculables[0][0], reculables[0][1])
        _g9_maybe_cool(state, r_ch, ok)
    else:
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(reculables),
            {"effect_kind": "G9_RECUL", "ray": r_ch},
            slot_id="G9",
            profile="A",
            resume_tag="G9_RECUL",
            resume_payload=(r_ch,),
        )


@register_tile("G9", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g9_caiman_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G9 Le Caïman noir v7.0 : Rayon R ou Chamane -> Croc + Reculer 1 mobile ; Tambour ou 0 recul -> Refroidir."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        rays = list(_peuple_rays(state, ("R",)))
        for cr in state.list_chamane_forest_rays():
            if cr not in rays:
                rays.append(cr)
        cands = _non_route_parcels_of_rays(state, rays)
        if not cands:
            return
        if len(cands) == 1:
            prim_creation_entite(state, "CROC", ray=cands[0][0], p=cands[0][1])
            _g9_after_croc(state, cands[0][0])
            return
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(cands),
            {"effect_kind": "G9_CROC_RAY"},
            slot_id="G9",
            profile="A",
            resume_tag="G9_CROC",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "G9_CROC":
            r_ch, p_ch = int(ch[0]), int(ch[1])
            prim_creation_entite(state, "CROC", ray=r_ch, p=p_ch)
            _g9_after_croc(state, r_ch)
        elif tag == "G9_RECUL":
            ok = verb_reculer(state, int(ch[0]), int(ch[1]))
            _g9_maybe_cool(state, int(ctx["payload"][0]), ok)
        elif tag == "G9_COOL":
            verb_refroidir(state, int(ch[0]), int(ch[1]), 1)


# ---------------------------------------------------------------------------
# G10 — Le Serpent Corail (R > E, Rêve | Alerte, TWIST LEGER)
# ---------------------------------------------------------------------------


def _g10_apply_machine(state: GameState, r: int, mt: int) -> None:
    pos, st, _ = state.get_machine_pos_status(r, mt)
    if st == MACHINE_STATUS_RETIRED or pos == 0:
        return
    _, bleus = state.get_machine_tokens(r, mt)
    if st == MACHINE_STATUS_NORMAL and bleus >= 1:
        verb_alterer(state, r, mt)
    else:
        # Twist Léger G10 : seule tuile autorisée à poser +1 Bleu à sec de la réserve (INV-02)
        prim_mod_puissance(state, r, mt, delta_bleus=1)


def _g10_after_croc(state: GameState, r: int) -> None:
    machines: list[tuple[int, int]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, st, _ = state.get_machine_pos_status(r, mt)
        if st != MACHINE_STATUS_RETIRED and pos > 0:
            machines.append((r, mt))
    if len(machines) == 1:
        _g10_apply_machine(state, machines[0][0], machines[0][1])
    elif len(machines) > 1:
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(machines),
            {"effect_kind": "G10_BLUE_OR_ALTER", "ray": r},
            slot_id="G10",
            profile="A",
            resume_tag="G10_MACH",
        )


@register_tile("G10", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g10_corail_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G10 Le Serpent Corail v7.0 : Croc n'importe où -> machine du rayon : +1 Bleu à sec, ou Altérer si mobile déjà Bleue."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        cands = _all_non_route_parcels(state)
        if not cands:
            return
        if len(cands) == 1:
            prim_creation_entite(state, "CROC", ray=cands[0][0], p=cands[0][1])
            _g10_after_croc(state, cands[0][0])
            return
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(cands),
            {"effect_kind": "G10_CROC"},
            slot_id="G10",
            profile="A",
            resume_tag="G10_CROC",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "G10_CROC":
            prim_creation_entite(state, "CROC", ray=int(ch[0]), p=int(ch[1]))
            _g10_after_croc(state, int(ch[0]))
        elif tag == "G10_MACH":
            _g10_apply_machine(state, int(ch[0]), int(ch[1]))


# ---------------------------------------------------------------------------
# G11 — Le Martin-pêcheur (O > H, Sabotage)
# ---------------------------------------------------------------------------


@register_tile("G11", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g11_martin_pecheur_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G11 Le Martin-pêcheur v7.0 : 1 Oiseau/Chamane (debout forêt ou en attente) -> debout parcelle/Rêve Vigie (sinon O/H)."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        elig_defs: list[tuple[int, int]] = []
        for s in range(state.cfg.n_players):
            if state.cfg.peuples[s] not in ("O", "H"):
                continue
            for d in (0, 1):
                kind, _, _, _ = state.decode_def_loc(state.get_player_def_loc_raw(s, d))
                if kind == "WAITING" or (kind == "FORET" and not state.is_defender_couche(s, d)):
                    elig_defs.append((s, d))
        if not elig_defs:
            return

        vigie = get_vigie_designated(state)
        dsts: list[tuple[Any, ...]] = [("FORET", int(r), int(p)) for r, p in vigie["parcels"]]
        for rk in vigie["ranks"]:
            rk_i = int(rk)
            if is_reve_code(state.get_tactique_at_rank(rk_i - 1)):
                dsts.append(("REVE", rk_i))
        if not dsts:
            dsts = [
                ("FORET", r, p)
                for r, p in _non_route_parcels_of_rays(state, _peuple_rays(state, ("O", "H")))
            ]
        if not dsts:
            return

        push_effect_decision(
            state,
            _gov(state, "O"),
            ("PASSER", *elig_defs),
            {"effect_kind": "G11_PICK_DEF", "dst_count": len(dsts)},
            slot_id="G11",
            profile="A",
            resume_tag="G11_DEF",
            resume_payload=(tuple(dsts),),
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if ch == "PASSER":
            return
        if tag == "G11_DEF":
            s, d = int(ch[0]), int(ch[1])
            dsts_tup = tuple(ctx["payload"][0])
            if len(dsts_tup) == 1:
                dst = dsts_tup[0]
                if dst[0] == "FORET":
                    state.place_defender_foret(s, d, int(dst[1]), int(dst[2]), FACE_DEFINITIF, couche=False)
                else:
                    state.place_defender_reve_standing(s, d, int(dst[1]))
            else:
                push_effect_decision(
                    state,
                    _gov(state, "O"),
                    dsts_tup,
                    {"effect_kind": "G11_PICK_DST", "def_seat": s, "def_idx": d},
                    slot_id="G11",
                    profile="A",
                    resume_tag="G11_DST",
                    resume_payload=(s, d),
                )
        elif tag == "G11_DST":
            s, d = int(ctx["payload"][0]), int(ctx["payload"][1])
            if ch[0] == "FORET":
                state.place_defender_foret(s, d, int(ch[1]), int(ch[2]), FACE_DEFINITIF, couche=False)
            else:
                state.place_defender_reve_standing(s, d, int(ch[1]))


# ---------------------------------------------------------------------------
# G12 — L'Ibijau (O > E, Rêve, TWIST FORT)
# ---------------------------------------------------------------------------


def _g12_apply_seat(state: GameState, s: int) -> None:
    card, d1, d2, lec_m, _ = state.get_player_hand(s)
    if not (1 <= card <= 12):
        return
    d_disc = state.get_player_discarded_die(s)
    if not (1 <= d_disc <= TRACK_LEN) or d_disc == lec_m:
        return
    r, mt = (card - 1) // 2, (card - 1) % 2
    new_bound = 0 if state.step == STEP_3_2_REVEAL else d_disc
    state.set_player_hand(s, card, d1, d2, d_disc, new_bound)
    if (
        is_reve_code(state.get_tactique_at_rank(d_disc - 1))
        and state.count_reve_activation_defenders_at_case(d_disc) == 0
    ):
        verb_alterer(state, r, mt)


@register_tile("G12", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g12_ibijau_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G12 L'Ibijau v7.0 : Dé d'1 mobile active -> rang distinct de son dé écarté ; rejoint Rêve sans Défenseur debout -> Altérer."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        active = list_active_mobile_entries(state)
        cands: list[int] = []
        for s, _r, _mt, rk in active:
            d_disc = state.get_player_discarded_die(s)
            if 1 <= d_disc <= TRACK_LEN and d_disc != rk:
                cands.append(s)
        if not cands:
            return
        push_effect_decision(
            state,
            _gov(state, "O"),
            ("PASSER", *cands),
            {"effect_kind": "G12_MOVE_TO_DISCARDED"},
            slot_id="G12",
            profile="A",
            resume_tag="G12_SEAT",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        ch = ctx["choice"]
        if ch != "PASSER":
            _g12_apply_seat(state, int(ch))


# ---------------------------------------------------------------------------
# G13 — Le Singe-Capucin (M > I, Insecte | Piégeage, TWIST LEGER)
# ---------------------------------------------------------------------------


@register_tile("G13", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g13_capucin_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G13 Le Singe-Capucin v7.0 : +1 Insecte réserve -> place libre Dépôt (déclenche si 2/2) OU parcelle M/I (+ Duel)."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        if not state.cfg.has_insectes_peuple:
            return
        opts: list[tuple[Any, ...]] = []
        if state.depot_sabotage_stock >= 1 and state.get_depot_total_occupancy() < DEPOT_CAP:
            opts.append(("DEPOT",))
        d_st, d_r, d_p = state.get_duel_state()
        for r, p in _non_route_parcels_of_rays(state, _peuple_rays(state, ("M", "I"))):
            opts.append(("PARCEL", r, p, False))
            if d_st != DUEL_NONE and (d_r, d_p) != (r, p):
                opts.append(("PARCEL", r, p, True))
        if not opts:
            return
        if len(opts) == 1:
            ch0 = opts[0]
            if ch0[0] == "DEPOT":
                state.depot_insects += 1
                prim_resolve_depot_non_3j(state)
                record_g13_choice(is_depot=True)
            else:
                prim_creation_entite(state, "INSECTE", ray=int(ch0[1]), p=int(ch0[2]), light_trigger=False)
                record_g13_choice(is_depot=False)
            return
        push_effect_decision(
            state,
            _gov(state, "M"),
            tuple(opts),
            {"effect_kind": "G13_DEPOT_OR_PARCEL"},
            slot_id="G13",
            profile="A",
            resume_tag="G13_ACT",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        ch = ctx["choice"]
        if ch[0] == "DEPOT":
            if state.depot_sabotage_stock >= 1 and state.get_depot_total_occupancy() < DEPOT_CAP:
                state.depot_insects += 1
                prim_resolve_depot_non_3j(state)
                record_g13_choice(is_depot=True)
        else:
            r, p, move_duel = int(ch[1]), int(ch[2]), bool(ch[3])
            prim_creation_entite(state, "INSECTE", ray=r, p=p, count=1, light_trigger=False)
            if move_duel:
                d_st, _, _ = state.get_duel_state()
                if d_st != DUEL_NONE:
                    state.set_duel_state_at(r, p, d_st)
            record_g13_choice(is_depot=False)


# ---------------------------------------------------------------------------
# G14 — Le Téju (R > I, Insecte)
# ---------------------------------------------------------------------------


@register_tile("G14", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g14_teju_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G14 Le Téju v7.0 : Semer 1 Écaille ; poser/déplacer Croc sur parcelle d'un Nid ou d'un Insecte (sinon R/I)."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        verb_semer_au_sac(state, "ECAILLE", 1)
        cands: list[tuple[int, int]] = []
        for r in range(state.cfg.n_players):
            for p in range(1, state.cfg.p_max + 1):
                if state.is_route_forestiere(r, p):
                    continue
                if state.get_parcel_nid(r, p)[0] > 0 or state.get_parcel_insectes(r, p) >= 1:
                    cands.append((r, p))
        if not cands:
            cands = _non_route_parcels_of_rays(state, _peuple_rays(state, ("R", "I")))
        if not cands:
            return
        if len(cands) == 1:
            prim_creation_entite(state, "CROC", ray=cands[0][0], p=cands[0][1])
            return
        push_effect_decision(
            state,
            _gov(state, "R"),
            tuple(cands),
            {"effect_kind": "G14_CROC_NID_INS"},
            slot_id="G14",
            profile="A",
            resume_tag="G14_CROC",
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        ch = ctx["choice"]
        prim_creation_entite(state, "CROC", ray=int(ch[0]), p=int(ch[1]))


# ---------------------------------------------------------------------------
# G15 — Le Colibri (O > I, Insecte | Parade)
# ---------------------------------------------------------------------------


def _g15_insect_sources(state: GameState, *, allow_priming: bool) -> list[tuple[Any, ...]]:
    srcs: list[tuple[Any, ...]] = []
    if allow_priming and state.count_total_insects_on_board() == 0:
        return [("RESERVE",)]
    for r in range(state.cfg.n_players):
        for p in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(r, p) and state.get_parcel_insectes(r, p) >= 1:
                srcs.append(("PARCEL", r, p))
    for c in range(1, TRACK_LEN + 1):
        if state.get_bugs_at_case(c) >= 1:
            srcs.append(("BUG", c))
    return srcs


def _g15_prompt_step(state: GameState, step_idx: int, bonus_granted: bool) -> None:
    if step_idx >= 2:
        return
    srcs = _g15_insect_sources(state, allow_priming=(step_idx == 0))
    if not srcs:
        return
    dsts = _all_non_route_parcels(state)
    if not dsts:
        return
    push_effect_decision(
        state,
        _gov(state, "O"),
        ("PASSER", *srcs),
        {"effect_kind": "G15_PICK_SRC", "step_idx": step_idx},
        slot_id="G15",
        profile="A",
        resume_tag="G15_SRC",
        resume_payload=(step_idx, 1 if bonus_granted else 0),
    )


@register_tile("G15", "A", hooks=(HOOK_GARDIEN_OUVERTURE, HOOK_EFFECT_RESUME))
def g15_colibri_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """G15 Le Colibri v7.0 : Déplacer <= 2 Insectes (Amorçage si 0) vers parcelles ; arrivée Nid ou Vigie -> +1 Insecte réserve."""
    if hook == HOOK_GARDIEN_OUVERTURE:
        if not state.cfg.has_insectes_peuple:
            return
        _g15_prompt_step(state, 0, False)
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if ch == "PASSER":
            return
        if tag == "G15_SRC":
            step_idx, bonus_i = int(ctx["payload"][0]), int(ctx["payload"][1])
            src = ch
            dsts = [
                (r, p)
                for r, p in _all_non_route_parcels(state)
                if not (src[0] == "PARCEL" and r == int(src[1]) and p == int(src[2]))
            ]
            if not dsts:
                return
            push_effect_decision(
                state,
                _gov(state, "O"),
                tuple(dsts),
                {"effect_kind": "G15_PICK_DST", "step_idx": step_idx},
                slot_id="G15",
                profile="A",
                resume_tag="G15_DST",
                resume_payload=(step_idx, bonus_i, src),
            )
        elif tag == "G15_DST":
            step_idx, bonus_i, src = int(ctx["payload"][0]), int(ctx["payload"][1]), ctx["payload"][2]
            dst_r, dst_p = int(ch[0]), int(ch[1])
            bonus_granted = bool(bonus_i)
            if prim_insecte_take_with_priming(state, src):
                prim_creation_entite(state, "INSECTE", ray=dst_r, p=dst_p, count=1, light_trigger=False)
                vigie_parcels = set(get_vigie_designated(state)["parcels"])
                if not bonus_granted and (
                    state.get_parcel_nid(dst_r, dst_p)[0] > 0 or (dst_r, dst_p) in vigie_parcels
                ):
                    prim_creation_entite(state, "INSECTE", ray=dst_r, p=dst_p, count=1, light_trigger=False)
                    bonus_granted = True
            # Pas de 2e déplacement si le 1er était un Amorçage depuis 0 en jeu (1 seul Insecte en Amorçage)
            if src[0] != "RESERVE":
                _g15_prompt_step(state, step_idx + 1, bonus_granted)
