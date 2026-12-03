"""Catalogue Canon v7.0 — Les 10 Rêves (R1..R10, profil 'A').

100 % stateless, stdlib pure PyPy 3.11, zéro `_buf`, zéro `random`, zéro dette mémorielle (`mem_debt == 0`).
Source de vérité : `contracts/tiles_canon_v7_0.json` & `docs/sources_v7/tuiles_v7.md`.
"""

from __future__ import annotations

from typing import Any

from engine.effects.registry import register_tile
from engine.primitives import (
    HOOK_3_2_OUVERTURE_REVE,
    HOOK_EFFECT_RESUME,
    HOOK_MACHINE_RECUL,
    get_vigie_designated,
    list_active_mobile_entries,
    prim_insecte_take_with_priming,
    prim_permutation_piste,
    push_effect_decision,
    verb_alterer,
    verb_etouffer,
    verb_glisser_reve,
    verb_semer_au_sac,
)
from engine.state import (
    CHAMAN_TAMBOUR,
    DUEL_DEFI,
    DUEL_NONE,
    FACE_DEFINITIF,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MAX_ECAILLES,
    TILE_R_BASE,
    TRACK_LEN,
    GameState,
    is_reve_code,
)

__all__ = (
    "r1_liane_v7_0",
    "r2_samauma_v7_0",
    "r3_chamane_jaguar_v7_0",
    "r4_pirogue_v7_0",
    "r5_ciel_deux_eaux_v7_0",
    "r6_tucandeira_v7_0",
    "r7_curupira_v7_0",
    "r8_boiuna_v7_0",
    "r9_matinta_v7_0",
    "r10_lucioles_v7_0",
)


def _gov(state: GameState, peuple: str) -> int:
    s = state.cfg.seat_of_peuple(peuple)
    return s if s is not None else 0


def _alterable_mobiles(
    state: GameState, *, restrict_machines: tuple[tuple[int, int], ...] | None = None
) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    if restrict_machines is not None:
        for r, mt in restrict_machines:
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if (
                st == MACHINE_STATUS_NORMAL
                and pos > 0
                and not state.has_machine_alteration(r, mt)
                and (r, mt) not in out
            ):
                out.append((r, mt))
        return out
    for r in range(state.cfg.n_players):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = state.get_machine_pos_status(r, mt)
            if st == MACHINE_STATUS_NORMAL and pos > 0 and not state.has_machine_alteration(r, mt):
                out.append((r, mt))
    return out


def _glidable_reve_indices(state: GameState) -> list[int]:
    return [
        idx
        for idx in range(1, TRACK_LEN)
        if is_reve_code(state.get_tactique_at_rank(idx))
        and not is_reve_code(state.get_tactique_at_rank(idx - 1))
    ]


def _prompt_alter_mobile(
    state: GameState,
    decideur: int,
    slot_id: str,
    resume_tag: str,
    effect_kind: str,
    *,
    cands: list[tuple[int, int]] | None = None,
) -> None:
    elig = _alterable_mobiles(state) if cands is None else cands
    if not elig:
        return
    if len(elig) == 1:
        verb_alterer(state, elig[0][0], elig[0][1])
        return
    push_effect_decision(
        state,
        decideur,
        tuple(elig),
        {"effect_kind": effect_kind},
        slot_id=slot_id,
        profile="A",
        resume_tag=resume_tag,
    )


def _non_route_parcels_of_rays(
    state: GameState, rays: list[int] | tuple[int, ...]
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


# ---------------------------------------------------------------------------
# R1 — La Liane des Esprits (H > E)
# ---------------------------------------------------------------------------


def _r1_tambour_relay(state: GameState) -> None:
    cur_idx = state.find_tactique_rank(TILE_R_BASE + 1)
    if cur_idx is None or cur_idx >= TRACK_LEN - 1:
        return
    seat_h = state.cfg.seat_of_peuple("H")
    d_tam = state.get_humain_chamane_def_idx(CHAMAN_TAMBOUR)
    if seat_h is None or d_tam is None:
        return
    if not state.is_tambour_on_reve_case(cur_idx + 1, standing_only=True):
        return
    adj_idx = cur_idx + 1
    if (
        is_reve_code(state.get_tactique_at_rank(adj_idx))
        and state.count_reve_activation_defenders_at_case(adj_idx + 1) == 0
    ):
        state.place_defender_reve_standing(seat_h, d_tam, adj_idx + 1)


@register_tile("R1", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r1_liane_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R1 La Liane des Esprits v7.0 : tire 1er Rêve à droite contre elle (collé=paire 1G ; aucun=1G+Altérer) + relais Tambour."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        r1_idx = state.find_tactique_rank(TILE_R_BASE + 1)
        if r1_idx is None:
            return
        right_idx: int | None = None
        for idx in range(r1_idx + 1, TRACK_LEN):
            if is_reve_code(state.get_tactique_at_rank(idx)):
                right_idx = idx
                break
        if right_idx is not None:
            if right_idx > r1_idx + 1:
                verb_glisser_reve(state, right_idx, dst_rank_0_5=r1_idx + 1)
            else:
                # Déjà collé : Glisser la paire d'1 rang libre vers la gauche
                if r1_idx > 0 and not is_reve_code(state.get_tactique_at_rank(r1_idx - 1)):
                    verb_glisser_reve(state, r1_idx, dst_rank_0_5=r1_idx - 1)
                    verb_glisser_reve(state, right_idx, dst_rank_0_5=r1_idx)
            _r1_tambour_relay(state)
        else:
            verb_glisser_reve(state, r1_idx)
            _prompt_alter_mobile(state, _gov(state, "H"), "R1", "R1_ALTER", "R1_ALTER_MOBILE")
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "R1_ALTER":
        ch = ctx["choice"]
        verb_alterer(state, int(ch[0]), int(ch[1]))


# ---------------------------------------------------------------------------
# R2 — Les Contreforts de la Samaúma (E > H, TWIST LEGER)
# ---------------------------------------------------------------------------


@register_tile("R2", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r2_samauma_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R2 La Samaúma v7.0 : 1 Étouffement peut viser 1 mobile sur rayon d'un Chamane (tout rang) ; Glisser 1 Rêve 1G + Altérer."""
    if hook == HOOK_3_2_OUVERTURE_REVE:
        phase = ctx.get("phase")
        if phase == "CANDIDATES":
            chamane_rays = set(state.list_chamane_forest_rays())
            if not chamane_rays:
                return
            own_case = int(ctx["case"])
            extra: list[tuple[int, int, int, int, int]] = ctx["extra_entries"]
            for s in state.iter_hand_seats():
                if (
                    state.was_seat_altered_this_turn(s)
                    or state.was_seat_cancelled_by_reve_this_turn(s)
                ):
                    continue
                card, d1, d2, lec_m, _ = state.get_player_hand(s)
                if 1 <= card <= 12 and 1 <= lec_m <= TRACK_LEN and lec_m != own_case:
                    r_m, mt_m = (card - 1) // 2, (card - 1) % 2
                    if r_m in chamane_rays and not state.is_machine_etouffee_this_turn(r_m, mt_m):
                        extra.append((s, card, d1, d2, lec_m))
            if extra:
                ctx["max_extra"] = 1
            return

        if phase == "OPEN":
            glidable = _glidable_reve_indices(state)
            if len(glidable) == 1:
                verb_glisser_reve(state, glidable[0])
                _prompt_alter_mobile(state, _gov(state, "E"), "R2", "R2_ALTER", "R2_ALTER_MOBILE")
            elif len(glidable) > 1:
                push_effect_decision(
                    state,
                    _gov(state, "E"),
                    tuple(glidable),
                    {"effect_kind": "R2_SLIDE_REVE"},
                    slot_id="R2",
                    profile="A",
                    resume_tag="R2_SLIDE",
                )
            else:
                _prompt_alter_mobile(state, _gov(state, "E"), "R2", "R2_ALTER", "R2_ALTER_MOBILE")
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "R2_SLIDE":
            verb_glisser_reve(state, int(ch))
            _prompt_alter_mobile(state, _gov(state, "E"), "R2", "R2_ALTER", "R2_ALTER_MOBILE")
        elif tag == "R2_ALTER":
            verb_alterer(state, int(ch[0]), int(ch[1]))


# ---------------------------------------------------------------------------
# R3 — La Vision du Chamane-Jaguar (H > M)
# ---------------------------------------------------------------------------


def _r3_prompt_next_jump(
    state: GameState,
    defs_queue: tuple[tuple[int, int], ...],
    cursor: int,
    landing_parcels: tuple[tuple[int, int], ...],
) -> None:
    if cursor >= len(defs_queue) or not landing_parcels:
        return
    s_d, d_d = defs_queue[cursor]
    seat_h = state.cfg.seat_of_peuple("H")
    is_tambour = (
        seat_h is not None
        and s_d == seat_h
        and state.get_humain_chamane_def_idx(CHAMAN_TAMBOUR) == d_d
    )
    d_st, _, _ = state.get_duel_state()
    opts: list[tuple[int, int, bool]] = []
    for r, p in landing_parcels:
        opts.append((r, p, False))
        if is_tambour and d_st != DUEL_NONE:
            opts.append((r, p, True))
    if len(opts) == 1:
        r, p, carry = opts[0]
        state.place_defender_foret(s_d, d_d, r, p, FACE_DEFINITIF, couche=False)
        if carry and d_st != DUEL_NONE:
            state.set_duel_state_at(r, p, d_st)
        _r3_prompt_next_jump(state, defs_queue, cursor + 1, landing_parcels)
        return
    push_effect_decision(
        state,
        _gov(state, "H"),
        tuple(opts),
        {"effect_kind": "R3_JUMP_DEF", "def_seat": s_d, "def_idx": d_d},
        slot_id="R3",
        profile="A",
        resume_tag="R3_JUMP",
        resume_payload=(defs_queue, cursor, landing_parcels),
    )


@register_tile("R3", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r3_chamane_jaguar_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R3 Chamane-Jaguar v7.0 : Glisser 1G puis Défenseurs bondissent debout vers Duel/rayon étouffé (Tambour emporte Duel)."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        r3_idx = state.find_tactique_rank(TILE_R_BASE + 3)
        if r3_idx is None:
            return
        new_idx = verb_glisser_reve(state, r3_idx)
        cur_case = (new_idx if new_idx is not None else r3_idx) + 1
        defs = tuple(state.list_defenders_on_reve_case(cur_case, standing_only=True))
        if not defs:
            return

        cands: list[tuple[int, int]] = []
        seen: set[tuple[int, int]] = set()
        d_st, d_r, d_p = state.get_duel_state()
        if d_st != DUEL_NONE and not state.is_route_forestiere(d_r, d_p):
            cands.append((d_r, d_p))
            seen.add((d_r, d_p))
        for s_c in ctx.get("cancelled_seats", ()):
            card = state.get_player_hand(int(s_c))[0]
            if 1 <= card <= 12:
                r_c = (card - 1) // 2
                for rp in _non_route_parcels_of_rays(state, (r_c,)):
                    if rp not in seen:
                        seen.add(rp)
                        cands.append(rp)
        if not cands:
            fallback_rays = [
                s for p_code in ("H", "M") if (s := state.cfg.seat_of_peuple(p_code)) is not None
            ]
            cands = _non_route_parcels_of_rays(state, fallback_rays)
        if not cands:
            return
        _r3_prompt_next_jump(state, defs, 0, tuple(cands))
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "R3_JUMP":
        defs_queue, cursor, landing_parcels = ctx["payload"]
        s_d, d_d = defs_queue[int(cursor)]
        r, p, carry = int(ctx["choice"][0]), int(ctx["choice"][1]), bool(ctx["choice"][2])
        state.place_defender_foret(s_d, d_d, r, p, FACE_DEFINITIF, couche=False)
        if carry:
            d_st, _, _ = state.get_duel_state()
            if d_st != DUEL_NONE and not state.is_route_forestiere(r, p):
                state.set_duel_state_at(r, p, d_st)
        _r3_prompt_next_jump(state, defs_queue, int(cursor) + 1, landing_parcels)


# ---------------------------------------------------------------------------
# R4 — La Pirogue-Anaconda des ancêtres (H > R, TWIST FORT)
# ---------------------------------------------------------------------------


def _r4_apply_mode(state: GameState, mode: str) -> None:
    if mode == "POUSSEE":
        for idx in range(1, TRACK_LEN):
            if is_reve_code(state.get_tactique_at_rank(idx)) and not is_reve_code(
                state.get_tactique_at_rank(idx - 1)
            ):
                verb_glisser_reve(state, idx)
    elif mode == "REMONTEE":
        r4_idx = state.find_tactique_rank(TILE_R_BASE + 4)
        if r4_idx is None:
            return
        for idx in range(r4_idx + 1, TRACK_LEN):
            if is_reve_code(state.get_tactique_at_rank(idx)):
                prim_permutation_piste(state, "SWAP_RANKS", rank_a=r4_idx, rank_b=idx)
                break


@register_tile("R4", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r4_pirogue_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R4 Pirogue-Anaconda v7.0 : Semer 1 Écaille ; Poussée (tous Rêves 1G si queue ou Chant) OU Remontée (échange à droite)."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        verb_semer_au_sac(state, "ECAILLE", 1)
        r4_idx = state.find_tactique_rank(TILE_R_BASE + 4)
        if r4_idx is None:
            return
        has_right = any(
            is_reve_code(state.get_tactique_at_rank(i)) for i in range(r4_idx + 1, TRACK_LEN)
        )
        has_chant = state.is_chant_on_reve_case(r4_idx + 1, standing_only=True)
        opts: list[str] = []
        if (not has_right) or has_chant:
            opts.append("POUSSEE")
        if has_right:
            opts.append("REMONTEE")
        if not opts:
            return
        if len(opts) == 1:
            _r4_apply_mode(state, opts[0])
            return
        push_effect_decision(
            state,
            _gov(state, "H"),
            tuple(opts),
            {"effect_kind": "R4_POUSSEE_OR_REMONTEE"},
            slot_id="R4",
            profile="A",
            resume_tag="R4_MODE",
        )
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "R4_MODE":
        _r4_apply_mode(state, str(ctx["choice"]))


# ---------------------------------------------------------------------------
# R5 — Le Ciel à deux eaux (H > O, TWIST LEGER)
# ---------------------------------------------------------------------------


@register_tile("R5", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r5_ciel_deux_eaux_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R5 Ciel à deux eaux v7.0 : Avant Étouffements, saute rang jumeau ou rang Vigie libre ; Chant : Étouffe 1 au départ."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "PRE_CANCEL":
        r5_idx = state.find_tactique_rank(TILE_R_BASE + 5)
        if r5_idx is None:
            return
        cands: list[int] = []
        twin_idx = (r5_idx + 3) if r5_idx < 3 else (r5_idx - 3)
        if not is_reve_code(state.get_tactique_at_rank(twin_idx)):
            cands.append(twin_idx)
        for vr in get_vigie_designated(state)["ranks"]:
            v_idx = int(vr) - 1
            if v_idx != r5_idx and v_idx not in cands and not is_reve_code(state.get_tactique_at_rank(v_idx)):
                cands.append(v_idx)
        if not cands:
            return
        push_effect_decision(
            state,
            _gov(state, "H"),
            ("RESTER", *cands),
            {"effect_kind": "R5_JUMP_RANK", "from_idx": r5_idx},
            slot_id="R5",
            profile="A",
            resume_tag="R5_JUMP",
            resume_payload=(r5_idx,),
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "R5_JUMP":
            if ch == "RESTER":
                return
            from_idx = int(ctx["payload"][0])
            dst_idx = int(ch)
            if state.is_chant_on_reve_case(from_idx + 1, standing_only=True):
                dep_mobs = list_active_mobile_entries(state, rank_1_6=from_idx + 1)
                if len(dep_mobs) == 1:
                    s_m, r_m, mt_m, _ = dep_mobs[0]
                    verb_etouffer(state, r_m, mt_m, seat=s_m)
                    state.mark_seat_cancelled_by_reve_this_turn(s_m)
                    verb_glisser_reve(state, from_idx, dst_rank_0_5=dst_idx)
                    return
                if len(dep_mobs) > 1:
                    push_effect_decision(
                        state,
                        _gov(state, "H"),
                        tuple(e[0] for e in dep_mobs),
                        {"effect_kind": "R5_CHANT_DEPART_ETOUFFE", "from_rank": from_idx + 1},
                        slot_id="R5",
                        profile="A",
                        resume_tag="R5_CHANT_ETOUFFE",
                        resume_payload=(from_idx, dst_idx),
                    )
                    return
            verb_glisser_reve(state, from_idx, dst_rank_0_5=dst_idx)
        elif tag == "R5_CHANT_ETOUFFE":
            from_idx, dst_idx = int(ctx["payload"][0]), int(ctx["payload"][1])
            s_m = int(ch)
            card = state.get_player_hand(s_m)[0]
            if 1 <= card <= 12:
                verb_etouffer(state, (card - 1) // 2, (card - 1) % 2, seat=s_m)
                state.mark_seat_cancelled_by_reve_this_turn(s_m)
            verb_glisser_reve(state, from_idx, dst_rank_0_5=dst_idx)


# ---------------------------------------------------------------------------
# R6 — Le Rite de la Tucandeira (H > I)
# ---------------------------------------------------------------------------


def _r6_prompt_discard(
    state: GameState, step_idx: int, max_discards: int, target_ranks: tuple[int, ...], cur_case: int
) -> None:
    if step_idx >= max_discards or not state.cfg.has_insectes_peuple:
        return
    elig_seats: list[int] = []
    for rk in target_ranks:
        for s_m, _, _, _ in list_active_mobile_entries(state, rank_1_6=rk):
            if s_m not in elig_seats:
                elig_seats.append(s_m)
    if not elig_seats:
        return

    srcs: list[tuple[Any, ...]] = []
    if step_idx == 0 and state.count_total_insects_on_board() == 0:
        srcs.append(("RESERVE",))
    else:
        if state.get_bugs_at_case(cur_case) >= 1:
            srcs.append(("BUG", cur_case))
        for p_code in ("H", "I"):
            r_p = state.cfg.seat_of_peuple(p_code)
            if r_p is None:
                continue
            for p in range(1, state.cfg.p_max + 1):
                if not state.is_route_forestiere(r_p, p) and state.get_parcel_insectes(r_p, p) >= 1:
                    srcs.append(("PARCEL", r_p, p))
    if not srcs:
        return

    opts: list[Any] = ["PASSER"]
    for src in srcs:
        for s_m in elig_seats:
            opts.append((src, s_m))
    push_effect_decision(
        state,
        _gov(state, "H"),
        tuple(opts),
        {"effect_kind": "R6_DISCARD_ETOUFFE", "step_idx": step_idx},
        slot_id="R6",
        profile="A",
        resume_tag="R6_STEP",
        resume_payload=(step_idx, max_discards, target_ranks, cur_case),
    )


@register_tile("R6", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r6_tucandeira_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R6 La Tucandeira v7.0 : défausse 1 Insecte de ce rang/H/I (Tambour <=2) -> +1 Étouffement (Chant: rang ±1)."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        if not state.cfg.has_insectes_peuple:
            return
        r6_idx = state.find_tactique_rank(TILE_R_BASE + 6)
        if r6_idx is None:
            return
        cur_case = r6_idx + 1
        max_disc = 2 if state.is_tambour_on_reve_case(cur_case, standing_only=True) else 1
        if state.is_chant_on_reve_case(cur_case, standing_only=True):
            ranks = tuple(r for r in (cur_case - 1, cur_case, cur_case + 1) if 1 <= r <= TRACK_LEN)
        else:
            ranks = (cur_case,)
        _r6_prompt_discard(state, 0, max_disc, ranks, cur_case)
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "R6_STEP":
        ch = ctx["choice"]
        if ch == "PASSER":
            return
        step_idx, max_disc, target_ranks, cur_case = ctx["payload"]
        src, s_m = ch[0], int(ch[1])
        if prim_insecte_take_with_priming(state, src):
            card = state.get_player_hand(s_m)[0]
            if 1 <= card <= 12:
                verb_etouffer(state, (card - 1) // 2, (card - 1) % 2, seat=s_m)
                state.mark_seat_cancelled_by_reve_this_turn(s_m)
        if src[0] != "RESERVE":
            _r6_prompt_discard(state, int(step_idx) + 1, int(max_disc), target_ranks, int(cur_case))


# ---------------------------------------------------------------------------
# R7 — Le Curupira (E > M, LOI PASSIVE)
# ---------------------------------------------------------------------------


@register_tile("R7", "A", hooks=(HOOK_MACHINE_RECUL, HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r7_curupira_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R7 Le Curupira v7.0/v7.4 : Loi passive (Recul avant frappe + 0 avancée ; Recul hors Duel Défi -> Territoire) ; Défendu : Altérer (ou Glisser 1G / Altérer en option v7.4)."""
    if hook == HOOK_MACHINE_RECUL:
        ray = int(ctx["ray"])
        old_pos = int(ctx["old_pos"])
        if state.get_duel_state() == (DUEL_DEFI, ray, old_pos):
            state.flip_duel_to_territoire_tenu()
        return

    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        if state.cfg.r7_choice_slide_or_alter:
            opts: list[tuple[Any, ...]] = []
            r7_idx = state.find_tactique_rank(TILE_R_BASE + 7)
            if (
                r7_idx is not None
                and r7_idx > 0
                and not is_reve_code(state.get_tactique_at_rank(r7_idx - 1))
            ):
                opts.append(("GLISSER",))
            for r, mt in _alterable_mobiles(state):
                opts.append(("ALTERER", r, mt))
            if not opts:
                return
            if len(opts) == 1:
                ch0 = opts[0]
                if ch0[0] == "GLISSER":
                    if r7_idx is not None:
                        verb_glisser_reve(state, r7_idx)
                else:
                    verb_alterer(state, int(ch0[1]), int(ch0[2]))
                return
            push_effect_decision(
                state,
                _gov(state, "E"),
                tuple(opts),
                {"effect_kind": "R7_SLIDE_OR_ALTER"},
                slot_id="R7",
                profile="A",
                resume_tag="R7_CHOICE",
            )
            return
        _prompt_alter_mobile(state, _gov(state, "E"), "R7", "R7_ALTER", "R7_ALTER_MOBILE")
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "R7_ALTER":
            verb_alterer(state, int(ch[0]), int(ch[1]))
        elif tag == "R7_CHOICE":
            if ch[0] == "GLISSER":
                r7_idx = state.find_tactique_rank(TILE_R_BASE + 7)
                if r7_idx is not None:
                    verb_glisser_reve(state, r7_idx)
            else:
                verb_alterer(state, int(ch[1]), int(ch[2]))


# ---------------------------------------------------------------------------
# R8 — La Boiúna (E > R, LOI PASSIVE)
# ---------------------------------------------------------------------------


def _r8_prompt_ecaille_or_alter(state: GameState) -> None:
    opts: list[Any] = []
    if state.count_total_ecailles_in_play() < MAX_ECAILLES:
        opts.append(("SEMER_ECAILLE",))
    for r, mt in _alterable_mobiles(state):
        opts.append(("ALTERER", r, mt))
    if not opts:
        return
    if len(opts) == 1:
        ch = opts[0]
        if ch[0] == "SEMER_ECAILLE":
            verb_semer_au_sac(state, "ECAILLE", 1)
        else:
            verb_alterer(state, int(ch[1]), int(ch[2]))
        return
    push_effect_decision(
        state,
        _gov(state, "E"),
        tuple(opts),
        {"effect_kind": "R8_ECAILLE_OR_ALTER"},
        slot_id="R8",
        profile="A",
        resume_tag="R8_POST",
    )


@register_tile("R8", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r8_boiuna_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R8 La Boiúna v7.0 : Loi passive (rang ±1 : Assaut -> Charge) ; Défendu : Glisser 1 Rêve 1G + Semer 1 Écaille OU Altérer."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        glidable = _glidable_reve_indices(state)
        if len(glidable) == 1:
            verb_glisser_reve(state, glidable[0])
            _r8_prompt_ecaille_or_alter(state)
        elif len(glidable) > 1:
            push_effect_decision(
                state,
                _gov(state, "E"),
                tuple(glidable),
                {"effect_kind": "R8_SLIDE_REVE"},
                slot_id="R8",
                profile="A",
                resume_tag="R8_SLIDE",
            )
        else:
            _r8_prompt_ecaille_or_alter(state)
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "R8_SLIDE":
            verb_glisser_reve(state, int(ch))
            _r8_prompt_ecaille_or_alter(state)
        elif tag == "R8_POST":
            if ch[0] == "SEMER_ECAILLE":
                verb_semer_au_sac(state, "ECAILLE", 1)
            else:
                verb_alterer(state, int(ch[1]), int(ch[2]))


# ---------------------------------------------------------------------------
# R9 — La Matinta Pereira (E > O)
# ---------------------------------------------------------------------------


@register_tile("R9", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r9_matinta_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R9 Matinta Pereira v7.0 : Avant : Glisser 1G ou <=2 rangs libres vers Vigie ; Après : Altérer sous Vigie (sinon E/O)."""
    if hook == HOOK_3_2_OUVERTURE_REVE:
        phase = ctx.get("phase")
        if phase == "PRE_CANCEL":
            r9_idx = state.find_tactique_rank(TILE_R_BASE + 9)
            if r9_idx is None:
                return
            cands: list[int] = []
            if r9_idx > 0 and not is_reve_code(state.get_tactique_at_rank(r9_idx - 1)):
                cands.append(r9_idx - 1)
            for vr in get_vigie_designated(state)["ranks"]:
                v_idx = int(vr) - 1
                if v_idx != r9_idx:
                    step = -1 if v_idx < r9_idx else 1
                    max_d = min(2, abs(v_idx - r9_idx))
                    for dist in range(1, max_d + 1):
                        cand = r9_idx + dist * step
                        if not (0 <= cand < TRACK_LEN) or is_reve_code(
                            state.get_tactique_at_rank(cand)
                        ):
                            break
                        if cand not in cands:
                            cands.append(cand)
            if not cands:
                return
            if len(cands) == 1:
                verb_glisser_reve(state, r9_idx, dst_rank_0_5=cands[0])
                return
            push_effect_decision(
                state,
                _gov(state, "E"),
                tuple(sorted(cands)),
                {"effect_kind": "R9_PRE_SLIDE", "from_idx": r9_idx},
                slot_id="R9",
                profile="A",
                resume_tag="R9_SLIDE",
                resume_payload=(r9_idx,),
            )
            return

        if phase == "OPEN":
            vigie_m = get_vigie_designated(state)["machines"]
            cands_m = _alterable_mobiles(state, restrict_machines=vigie_m) if vigie_m else []
            if not cands_m:
                eo_m: list[tuple[int, int]] = []
                for p_code in ("E", "O"):
                    s = state.cfg.seat_of_peuple(p_code)
                    if s is not None:
                        eo_m.append((s, MACHINE_ABATTEUSE))
                        eo_m.append((s, MACHINE_BULLDOZER))
                cands_m = _alterable_mobiles(state, restrict_machines=tuple(eo_m))
            _prompt_alter_mobile(
                state, _gov(state, "E"), "R9", "R9_ALTER", "R9_ALTER_MOBILE", cands=cands_m
            )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "R9_SLIDE":
            verb_glisser_reve(state, int(ctx["payload"][0]), dst_rank_0_5=int(ch))
        elif tag == "R9_ALTER":
            verb_alterer(state, int(ch[0]), int(ch[1]))


# ---------------------------------------------------------------------------
# R10 — La Rivière des lucioles (E > I, TWIST FORT)
# ---------------------------------------------------------------------------


def _r10_post_slide_alter(state: GameState) -> None:
    cur_idx = state.find_tactique_rank(TILE_R_BASE + 10)
    if cur_idx is not None and state.get_bugs_at_case(cur_idx + 1) >= 1:
        _prompt_alter_mobile(state, _gov(state, "E"), "R10", "R10_ALTER", "R10_ALTER_MOBILE")


@register_tile("R10", "A", hooks=(HOOK_3_2_OUVERTURE_REVE, HOOK_EFFECT_RESUME))
def r10_lucioles_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """R10 Rivière des lucioles v7.0 : Glisser 1G OU tout rang libre à gauche avec Insecte ; Insecte sur son rang -> Altérer."""
    if hook == HOOK_3_2_OUVERTURE_REVE and ctx.get("phase") == "OPEN":
        r10_idx = state.find_tactique_rank(TILE_R_BASE + 10)
        if r10_idx is None:
            return
        cands: list[int] = []
        if r10_idx > 0 and not is_reve_code(state.get_tactique_at_rank(r10_idx - 1)):
            cands.append(r10_idx - 1)
        if state.cfg.has_insectes_peuple:
            for idx in range(r10_idx):
                if (
                    idx not in cands
                    and not is_reve_code(state.get_tactique_at_rank(idx))
                    and state.get_bugs_at_case(idx + 1) >= 1
                ):
                    cands.append(idx)
        if not cands:
            _r10_post_slide_alter(state)
            return
        if len(cands) == 1:
            verb_glisser_reve(state, r10_idx, dst_rank_0_5=cands[0])
            _r10_post_slide_alter(state)
            return
        push_effect_decision(
            state,
            _gov(state, "E"),
            tuple(sorted(cands)),
            {"effect_kind": "R10_JUMP_BUG_RANK", "from_idx": r10_idx},
            slot_id="R10",
            profile="A",
            resume_tag="R10_SLIDE",
            resume_payload=(r10_idx,),
        )
        return

    if hook == HOOK_EFFECT_RESUME:
        tag = str(ctx.get("resume_tag", ""))
        ch = ctx["choice"]
        if tag == "R10_SLIDE":
            verb_glisser_reve(state, int(ctx["payload"][0]), dst_rank_0_5=int(ch))
            _r10_post_slide_alter(state)
        elif tag == "R10_ALTER":
            verb_alterer(state, int(ch[0]), int(ch[1]))
