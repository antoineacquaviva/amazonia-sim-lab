"""Catalogue Canon v7.0 — Les 5 Nids de l'Essaim (M1..M5, profil 'A').

100 % stateless, stdlib pure PyPy 3.11, zéro `_buf`, zéro `random`, zéro dette mémorielle (`mem_debt == 0`).
Source de vérité : `contracts/tiles_canon_v7_0.json` & `docs/sources_v7/tuiles_v7.md`.
"""

from __future__ import annotations

from typing import Any

from engine.effects.registry import register_tile
from engine.primitives import (
    HOOK_4_2_NID_APRES_PROD,
    HOOK_4_2_NID_AVANT_PROD,
    HOOK_EFFECT_RESUME,
    get_vigie_designated,
    prim_creation_entite,
    prim_deplacement_nid,
    push_effect_decision,
    verb_alterer,
    verb_glisser_reve,
    verb_relever,
    verb_semer_au_sac,
)
from engine.state import (
    CHAMAN_CHANT,
    DUEL_DEFI,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    GameState,
)

__all__ = (
    "m1_castanheira_v7_0",
    "m2_fourmis_lions_v7_0",
    "m3_bivouac_v7_0",
    "m4_melipones_v7_0",
    "m5_souche_lanterne_v7_0",
)


def _gov(state: GameState, peuple: str) -> int:
    s = state.cfg.seat_of_peuple(peuple)
    return s if s is not None else 0


def _one_step_neighbors(state: GameState, r: int, p: int) -> list[tuple[int, int]]:
    """Voisins à 1 pas sur la forêt : radial (en sautant les Routes) ou latéral à même profondeur."""
    n = state.cfg.n_players
    out: list[tuple[int, int]] = []
    p_fwd = state.next_non_razed_towards_heart(r, p)
    if p_fwd is not None:
        out.append((r, p_fwd))
    p_back = state.next_non_razed_towards_border(r, p)
    if p_back is not None:
        out.append((r, p_back))
    for nr in ((r - 1) % n, (r + 1) % n):
        if nr != r and not state.is_route_forestiere(nr, p) and (nr, p) not in out:
            out.append((nr, p))
    return out


def _ray_dist(r: int, targets: tuple[int, ...], n: int) -> int:
    return min(min((r - t) % n, (t - r) % n) for t in targets)


# ---------------------------------------------------------------------------
# M1 — La Castanheira (I > M)
# ---------------------------------------------------------------------------


@register_tile("M1", "A", hooks=(HOOK_4_2_NID_APRES_PROD, HOOK_EFFECT_RESUME))
def m1_castanheira_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """M1 La Castanheira v7.0 : (+1 Insecte si 0 Souche en noyau) ; Duel sur 0-Souche I/M -> Territoire tenu."""
    if hook == HOOK_4_2_NID_APRES_PROD:
        d_st, d_r, d_p = state.get_duel_state()
        if d_st != DUEL_DEFI or state.is_route_forestiere(d_r, d_p):
            return
        im_rays = {
            s for p_code in ("I", "M") if (s := state.cfg.seat_of_peuple(p_code)) is not None
        }
        if d_r in im_rays and state.get_parcel_souches(d_r, d_p) == 0:
            push_effect_decision(
                state,
                _gov(state, "I"),
                ("RETOURNER_TERRITOIRE", "PASSER"),
                {"effect_kind": "M1_FLIP_DUEL", "duel_ray": d_r, "duel_p": d_p},
                slot_id="M1",
                profile="A",
                resume_tag="M1_DUEL",
            )
        return

    if (
        hook == HOOK_EFFECT_RESUME
        and ctx.get("resume_tag") == "M1_DUEL"
        and ctx["choice"] == "RETOURNER_TERRITOIRE"
    ):
        state.flip_duel_to_territoire_tenu()


# ---------------------------------------------------------------------------
# M2 — L'Entonnoir des Fourmis-lions (I > R, TWIST LEGER)
# ---------------------------------------------------------------------------


@register_tile("M2", "A", hooks=(HOOK_4_2_NID_APRES_PROD, HOOK_EFFECT_RESUME))
def m2_fourmis_lions_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """M2 Fourmis-lions v7.0 : (passif Piège d'accalmie en noyau) ; Prod : Croc sur Nid/R, sinon Semer 1 Écaille."""
    if hook == HOOK_4_2_NID_APRES_PROD:
        if state.get_croc_parcel() is not None:
            verb_semer_au_sac(state, "ECAILLE", 1)
            return
        r_m, p_m = int(ctx["ray"]), int(ctx["p"])
        cands: list[tuple[int, int]] = []
        if not state.is_route_forestiere(r_m, p_m):
            cands.append((r_m, p_m))
        seat_r = state.cfg.seat_of_peuple("R")
        if seat_r is not None:
            for p in range(1, state.cfg.p_max + 1):
                if not state.is_route_forestiere(seat_r, p) and (seat_r, p) not in cands:
                    cands.append((seat_r, p))
        if not cands:
            return
        if len(cands) == 1:
            prim_creation_entite(state, "CROC", ray=cands[0][0], p=cands[0][1])
            return
        push_effect_decision(
            state,
            _gov(state, "I"),
            tuple(cands),
            {"effect_kind": "M2_POSE_CROC"},
            slot_id="M2",
            profile="A",
            resume_tag="M2_CROC",
        )
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "M2_CROC":
        ch = ctx["choice"]
        prim_creation_entite(state, "CROC", ray=int(ch[0]), p=int(ch[1]))


# ---------------------------------------------------------------------------
# M3 — Le Bivouac des Légionnaires (I > O, TWIST FORT)
# ---------------------------------------------------------------------------


@register_tile("M3", "A", hooks=(HOOK_4_2_NID_AVANT_PROD, HOOK_EFFECT_RESUME))
def m3_bivouac_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """M3 Bivouac Légionnaires v7.0 : avant Prod, déplace Nid+Défenseurs+Insectes d'1 pas, ou <=2 pas vers/sur Vigie."""
    if hook == HOOK_4_2_NID_AVANT_PROD:
        r_src, p_src = int(ctx["ray"]), int(ctx["p"])
        n = state.cfg.n_players
        step1_all = _one_step_neighbors(state, r_src, p_src)
        dests: set[tuple[int, int]] = set()
        for r1, p1 in step1_all:
            if state.get_parcel_nid(r1, p1)[0] == 0:
                dests.add((r1, p1))

        vigie_rays = tuple(int(vr) for vr in get_vigie_designated(state)["rays"])
        if vigie_rays:
            src_dist = _ray_dist(r_src, vigie_rays, n)
            for r1, p1 in step1_all:
                for r2, p2 in _one_step_neighbors(state, r1, p1):
                    if (r2, p2) == (r_src, p_src):
                        continue
                    if state.get_parcel_nid(r2, p2)[0] != 0:
                        continue
                    if r2 in vigie_rays or _ray_dist(r2, vigie_rays, n) < src_dist:
                        dests.add((r2, p2))

        if not dests:
            return
        push_effect_decision(
            state,
            _gov(state, "I"),
            ("RESTER", *sorted(dests)),
            {"effect_kind": "M3_MOVE_NID", "from_ray": r_src, "from_p": p_src},
            slot_id="M3",
            profile="A",
            resume_tag="M3_MOVE",
        )
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "M3_MOVE":
        ch = ctx["choice"]
        if ch != "RESTER":
            prim_deplacement_nid(state, 3, int(ch[0]), int(ch[1]))


# ---------------------------------------------------------------------------
# M4 — Le Rucher des Mélipones (I > H)
# ---------------------------------------------------------------------------


def _m4_prompt_relever(state: GameState, r_m4: int, p_m4: int, step_idx: int) -> None:
    if step_idx >= 2:
        return
    if state.is_route_forestiere(r_m4, p_m4) or state.get_parcel_insectes(r_m4, p_m4) < 1:
        return
    couches = state.list_couche_defenders(
        include_foret=False, include_reve=True, include_waiting=True, include_route=False
    )
    if not couches:
        return
    dsts: list[tuple[int, int]] = [(r_m4, p_m4)]
    for cr in state.list_chamane_forest_rays():
        for p in range(1, state.cfg.p_max + 1):
            if not state.is_route_forestiere(cr, p) and (cr, p) not in dsts:
                dsts.append((cr, p))
    opts: list[Any] = ["PASSER"]
    for s_d, d_d in couches:
        for dr, dp in dsts:
            opts.append((s_d, d_d, dr, dp))
    push_effect_decision(
        state,
        _gov(state, "I"),
        tuple(opts),
        {"effect_kind": "M4_RELEVER_DEF", "step_idx": step_idx},
        slot_id="M4",
        profile="A",
        resume_tag="M4_STEP",
        resume_payload=(r_m4, p_m4, step_idx),
    )


@register_tile("M4", "A", hooks=(HOOK_4_2_NID_APRES_PROD, HOOK_EFFECT_RESUME))
def m4_melipones_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """M4 Mélipones v7.0 : défausse 1–2 Insectes du Nid -> Relever 1–2 couchés (attente/Rêve) vers Nid/Chamane ; Chant -> Rêve 1G."""
    if hook == HOOK_4_2_NID_APRES_PROD:
        _m4_prompt_relever(state, int(ctx["ray"]), int(ctx["p"]), 0)
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "M4_STEP":
        ch = ctx["choice"]
        if ch == "PASSER":
            return
        r_m4, p_m4, step_idx = int(ctx["payload"][0]), int(ctx["payload"][1]), int(ctx["payload"][2])
        cur_ins = state.get_parcel_insectes(r_m4, p_m4)
        if cur_ins < 1:
            return
        state.set_parcel_insectes(r_m4, p_m4, cur_ins - 1)
        s_d, d_d, dr, dp = int(ch[0]), int(ch[1]), int(ch[2]), int(ch[3])
        kind, rev_case, _, _ = state.decode_def_loc(state.get_player_def_loc_raw(s_d, d_d))
        seat_h = state.cfg.seat_of_peuple("H")
        was_chant_on_reve = (
            kind == "REVE_ACTIVATION_CONSUMED"
            and seat_h is not None
            and s_d == seat_h
            and state.get_humain_chamane_def_idx(CHAMAN_CHANT) == d_d
        )
        verb_relever(state, s_d, d_d, dst_ray=dr, dst_p=dp)
        if was_chant_on_reve and 1 <= rev_case <= 6:
            verb_glisser_reve(state, rev_case - 1)
        _m4_prompt_relever(state, r_m4, p_m4, step_idx + 1)


# ---------------------------------------------------------------------------
# M5 — La Souche-lanterne (I > E)
# ---------------------------------------------------------------------------


@register_tile("M5", "A", hooks=(HOOK_4_2_NID_APRES_PROD, HOOK_EFFECT_RESUME))
def m5_souche_lanterne_v7_0(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
    """M5 Souche-lanterne v7.0 : (1 Insecte produit -> tout rang 1..6 en noyau) ; posé sur Rêve -> Altérer 1 mobile."""
    if hook == HOOK_4_2_NID_APRES_PROD:
        if ctx.get("phase") != "M5_BUG_ON_REVE":
            return
        cands: list[tuple[int, int]] = []
        for r in range(state.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st, _ = state.get_machine_pos_status(r, mt)
                if st == MACHINE_STATUS_NORMAL and pos > 0 and not state.has_machine_alteration(r, mt):
                    cands.append((r, mt))
        if not cands:
            return
        if len(cands) == 1:
            verb_alterer(state, cands[0][0], cands[0][1])
            return
        push_effect_decision(
            state,
            _gov(state, "I"),
            tuple(cands),
            {"effect_kind": "M5_ALTER_MOBILE"},
            slot_id="M5",
            profile="A",
            resume_tag="M5_ALTER",
        )
        return

    if hook == HOOK_EFFECT_RESUME and ctx.get("resume_tag") == "M5_ALTER":
        ch = ctx["choice"]
        verb_alterer(state, int(ch[0]), int(ch[1]))
