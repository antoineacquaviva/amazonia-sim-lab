"""Implémentation complète des 30 Grandes Cartes (`#01`..`#30`) du profil `v1_0_candidat`.

Toutes les cartes se branchent sur les 5 étiquettes uniques du registre de `engine/candidat.py` :
`ECOUTE`, `OUVERTURE`, `ASSAUT`, `CLOTURE`, `DECOMPTE`, avec exécution stricte `01 -> 30`,
auto-résolution à 0 arrêt pour une action obligatoire à cible unique, et émission systématique
dans le journal factuel brut (`porteur="P3_CARTE"`).
"""

from __future__ import annotations

from typing import Any

from engine.assises import (
    PEUPLE_HUMAINS,
    PEUPLE_OISEAUX,
    UNIVERSAL_RANK,
)
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.fin_alternative import record_central_oubli
from engine.regles import compute_recul_dest
from engine.rng import (
    JAGUAR_BAG_PIECE,
    MACHINE_TYPES,
    machine_piece,
)
from engine.state import (
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    DecisionRequest,
    GameState,
    TurnCursor,
)

Action = tuple[Any, ...]


# --- Helpers canoniques communs ---


def _ur(state: GameState, seat: int) -> int:
    return UNIVERSAL_RANK[state.config.peuples[seat]]


def _j_card(
    state: GameState,
    tile_id: str,
    action: str,
    *,
    categorie: str = "rangement_arbitre",
    col: int = 0,
    detail: str = "",
) -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_operation(
            tour=state.tour,
            etape=state.etape,
            col=col,
            porteur="P3_CARTE",
            source=tile_id,
            categorie_geste=categorie,
            action=action,
            detail=detail,
        )


def _lien_seats_sorted(state: GameState, tile_id: str) -> tuple[int, int]:
    prot, vois = state.config.tile_lien_seats(tile_id)
    if _ur(state, prot) <= _ur(state, vois):
        return (prot, vois)
    return (vois, prot)


def _lien_wooded_parcels(
    state: GameState,
    tile_id: str,
    *,
    rangs: tuple[int, ...] = (1, 2, 3, 4, 5),
    only_sectors: tuple[int, ...] | None = None,
    without_piege: bool = False,
    without_nid: bool = False,
    with_piege: bool = False,
    with_insectes_min: int = 0,
    exclude_pos: tuple[int, int] | None = None,
) -> list[tuple[int, int]]:
    sectors = _lien_seats_sorted(state, tile_id)
    out: list[tuple[int, int]] = []
    for rs in sectors:
        if only_sectors is not None and rs not in only_sectors:
            continue
        ray = state.rayons[rs]
        if ray.est_rase:
            continue
        for p in ray.parcelles:
            if not p.est_boisee or p.rang not in rangs:
                continue
            if exclude_pos is not None and (rs, p.rang) == exclude_pos:
                continue
            if without_piege and p.piege:
                continue
            if without_nid and p.nid_id is not None:
                continue
            if with_piege and not p.piege:
                continue
            if with_insectes_min > 0 and p.insectes < with_insectes_min:
                continue
            out.append((rs, p.rang))
    return out


def _lien_machines_in_forest(
    state: GameState,
    tile_id: str,
    *,
    no_anneau: bool = False,
    has_anneau: bool = False,
    exclude: set[tuple[int, str]] | None = None,
) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for rs in _lien_seats_sorted(state, tile_id):
        ray = state.rayons[rs]
        if ray.est_rase:
            continue
        for mt in MACHINE_TYPES:
            mach = ray.machine(mt)
            if mach.retiree:
                continue
            if exclude is not None and (rs, mt) in exclude:
                continue
            if no_anneau and mach.anneaux > 0:
                continue
            if has_anneau and mach.anneaux <= 0:
                continue
            out.append((rs, mt))
    return out


def _lien_machines_on_track(
    state: GameState,
    tile_id: str,
    *,
    alone_only: bool = False,
    has_anneau: bool = False,
    exclude_col: int = 0,
    exclude: set[tuple[int, str]] | None = None,
) -> list[tuple[int, str, int]]:
    out: list[tuple[int, str, int]] = []
    for rs in _lien_seats_sorted(state, tile_id):
        ray = state.rayons[rs]
        if ray.est_rase:
            continue
        for mt in MACHINE_TYPES:
            mach = ray.machine(mt)
            col = mach.track_col
            if col <= 0:
                continue
            if exclude_col and col == exclude_col:
                continue
            if exclude is not None and (rs, mt) in exclude:
                continue
            if has_anneau and mach.anneaux <= 0:
                continue
            if alone_only and not _is_alone_on_col(state, col, rs, mt):
                continue
            out.append((rs, mt, col))
    return out


def _is_alone_on_col(state: GameState, col: int, ms: int, mt: str) -> bool:
    cnt = 0
    for rs in state.config.universal_seats:
        ray = state.rayons[rs]
        for m_t in MACHINE_TYPES:
            if ray.machine(m_t).track_col == col:
                cnt += 1
                if cnt > 1:
                    return False
    return cnt == 1 and state.rayons[ms].machine(mt).track_col == col


def _occupied_reve_cols(state: GameState) -> set[int]:
    return {
        ts.reve_col
        for oid, ts in state.tiles.items()
        if CATALOG_30_TILES[oid].famille == FAMILLE_REVE
        and ts.status == STATUS_ACTIF
        and ts.reve_col > 0
    }


def _forget_machine_by_card(state: GameState, tile_id: str, ms: int, mt: str) -> None:
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    col = mach.track_col
    if col <= 0:
        return
    was_alone = _is_alone_on_col(state, col, ms, mt)
    mach.track_col = 0
    bp = machine_piece(state.config.peuples[ms], mt)
    state.bag.append(bp)
    _j_card(
        state,
        tile_id,
        "OUBLI_MACHINE",
        col=col,
        detail=f"{bp.label()},seul={was_alone}",
    )
    if state.central_track is not None and not state.candidat_suppress_central_stop:
        delta = record_central_oubli(state, mtype=mt, was_alone_on_col=was_alone)
        if delta > 0:
            fj = state.fact_journal
            if fj is not None and not state._fast_sim:
                fj.record_operation(
                    tour=state.tour,
                    etape=state.etape,
                    col=col,
                    porteur="P3_CENTRALE",
                    source=state.central_track.card_id,
                    categorie_geste="rangement_arbitre",
                    action="AVANCE_PISTE_SOMMEIL",
                    detail=f"delta={delta},reste={state.central_track.remaining}",
                )


def _return_one_defender_from_tile(state: GameState, tid: str) -> int | None:
    ts = state.tiles[tid]
    if not ts.occupants:
        return None
    ts.occupants.sort(key=lambda s: _ur(state, s))
    return ts.occupants.pop(0)


def _deploy_all_defenders_to_parcel(
    state: GameState, tid: str, dst_r: int, dst_p: int
) -> int:
    ts = state.tiles[tid]
    p = state.rayons[dst_r].parcel(dst_p)
    n_moved = len(ts.occupants)
    for s in ts.occupants:
        p.defenseurs.append(s)
    p.defenseurs.sort(key=lambda s: _ur(state, s))
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True
        _j_card(state, tid, "RETOUR_TAMBOUR_RESERVE")
    return n_moved


def _cur(state: GameState) -> TurnCursor:
    assert state.turn_cursor is not None
    return state.turn_cursor


def _finish_effect(state: GameState) -> None:
    cur = _cur(state)
    cur.cand_effect_sub = ()
    cur.cand_effect_idx += 1


def _opt_req(
    state: GameState,
    tile_id: str,
    context: str,
    options: tuple[Action, ...],
    *,
    etape: str,
    moment: str,
) -> DecisionRequest:
    prot, _ = state.config.tile_lien_seats(tile_id)
    return DecisionRequest(
        request_id=0,
        seat=prot,
        kind="CONCERTATION_OPTION",
        etape=etape,
        context=context,
        tile_id=tile_id,
        moment=moment,
        options=options,
    )


def _glide_reve_step(
    state: GameState, tile_id: str, reve_tid: str, direction: int
) -> None:
    """Glisse `reve_tid` d'1 case sans Rêve dans `direction` (-1 gauche, +1 droite)."""
    ts = state.tiles[reve_tid]
    occ_cols = _occupied_reve_cols(state) - {ts.reve_col}
    if direction < 0:
        dest = ts.reve_col - 1
        while dest >= 1 and dest in occ_cols:
            dest -= 1
        if dest < 1:
            ts.status = STATUS_EN_REPOUSSE
            ts.reve_col = 0
            for owner in ts.occupants:
                state.hands[owner] += 1
            ts.occupants.clear()
            if ts.tambour:
                ts.tambour = False
                state.tambour_en_reserve = True
            if not state._fast_sim and state.config.track_metrics:
                state.record_tile_rooted(reve_tid, reason="glissement")
            _j_card(state, tile_id, "GLISSE_ENRACINEMENT", detail=f"reve={reve_tid}")
        else:
            ts.reve_col = dest
            _j_card(
                state,
                tile_id,
                "GLISSE_REVE",
                col=dest,
                detail=f"reve={reve_tid},dir=-1",
            )
    else:
        dest = ts.reve_col + 1
        while dest <= TRACK_LEN and dest in occ_cols:
            dest += 1
        if dest <= TRACK_LEN:
            ts.reve_col = dest
            _j_card(
                state,
                tile_id,
                "GLISSE_REVE",
                col=dest,
                detail=f"reve={reve_tid},dir=+1",
            )


def _lien_duel_pos(state: GameState, tile_id: str) -> tuple[int, int] | None:
    for rs in _lien_seats_sorted(state, tile_id):
        for p in state.rayons[rs].parcelles:
            if p.duel:
                return (rs, p.rang)
    return None


def _return_builders_local(state: GameState, tid: str) -> None:
    ts = state.tiles[tid]
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True


# =====================================================================
# EFFETS ÉCOUTE
# =====================================================================


def _eff_ecoute_30(state: GameState, tile_id: str) -> DecisionRequest | None:
    if state.tisseur_actif_debut_tour:
        _j_card(
            state,
            tile_id,
            "REVELATION_ENTITES_INSECTES",
            categorie="verification_pure",
            detail="actif_debut_ecoute=True",
        )
    return None


# =====================================================================
# GARDIENS #01..#15
# =====================================================================


def _eff_cloture_01(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    opts: list[Action] = []
    if state.caiman_pos is not None:
        opts.append(("PASSER",))
    for rs, pr in parcels:
        if state.caiman_pos != (rs, pr):
            opts.append(("PARCELLE", rs, pr))
    if not opts or (len(opts) == 1 and opts[0][0] == "PASSER"):
        return None
    return _opt_req(
        state, tile_id, "CAND_01_POSER", tuple(opts), etape=state.etape, moment="CAIMAN_POS"
    )


def _apply_01_poser(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PARCELLE":
        rs, pr = int(choice[1]), int(choice[2])
        state.caiman_pos = (rs, pr)
        _j_card(state, "#01", "CAIMAN_POS", detail=f"secteur={rs},parcelle={pr}")
    if _cur(state).cand_effect_sub and _cur(state).cand_effect_sub[0] == "VIA_23":
        _finish_effect(state)


def _eff_ouverture_02(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    # Branche 1 : la Mini-Tuile vient d'être piochée à l'Écoute -> retour En jeu + Oubli obligatoire
    if ts.in_bag and ts.drawn_by_seat is not None:
        if cur.cand_effect_sub != ("OUBLI_RETOUR",):
            d_seat = ts.drawn_by_seat
            ts.drawn_by_seat = None
            ts.in_bag = False
            if 0 <= d_seat < len(state.seat_draws):
                state.seat_draws[d_seat].drawn_piece = None
            _j_card(state, tile_id, "RETOUR_EN_JEU_DEPUIS_SAC")
        targets = _lien_machines_on_track(state, tile_id)
        if not targets:
            return None
        cur.cand_effect_sub = ("OUBLI_RETOUR",)
        opts = tuple(("OUBLIER", rs, mt) for rs, mt, _ in targets)
        return _opt_req(
            state, tile_id, "CAND_02_OUBLI", opts, etape="3_OUVERTURE_ASSAUT", moment="JAGUAR_OUBLI"
        )
    # Branche 2 : en jeu avec >= 1 Défenseur -> peut entrer au sac
    if not ts.in_bag and ts.occupants:
        return _opt_req(
            state,
            tile_id,
            "CAND_02_ENTRER_SAC",
            (("PASSER",), ("ENTRER_SAC",)),
            etape="3_OUVERTURE_ASSAUT",
            moment="JAGUAR_SAC",
        )
    return None


def _apply_02_entrer_sac(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "ENTRER_SAC":
        ts = state.tiles["#02"]
        for owner in ts.occupants:
            state.hands[owner] += 1
        ts.occupants.clear()
        ts.in_bag = True
        state.bag.append(JAGUAR_BAG_PIECE)
        _j_card(state, "#02", "ENTREE_SAC", categorie="rituel_joueur")


def _apply_02_oubli(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "OUBLIER":
        _forget_machine_by_card(state, "#02", int(choice[1]), str(choice[2]))
    _finish_effect(state)


def _eff_ouverture_03(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    sub = _cur(state).cand_effect_sub
    if sub and sub[0] == "DUEL":
        dr, dp = int(sub[1]), int(sub[2])
        return _opt_req(
            state,
            tile_id,
            "CAND_03_DUEL",
            (("PASSER",), ("AMENER_DUEL", dr, dp)),
            etape="3_OUVERTURE_ASSAUT",
            moment="ATELE_DUEL",
        )
    if not ts.occupants:
        return None
    parcels = _lien_wooded_parcels(state, tile_id, rangs=(4, 5))
    if not parcels:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, pr in parcels:
        opts.append(("PARCELLE", rs, pr))
    return _opt_req(
        state, tile_id, "CAND_03_DEPLOY", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="ATELE_DEPLOY"
    )


def _apply_03_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    rs, pr = int(choice[1]), int(choice[2])
    n = _deploy_all_defenders_to_parcel(state, "#03", rs, pr)
    _j_card(state, "#03", "DEPLOY_RANG_4_5", detail=f"secteur={rs},parcelle={pr},nb={n}")
    # Peut amener le Duel si en réserve ou sur ce lien (et pas déjà sur cette parcelle)
    if not state.rayons[rs].parcel(pr).duel and (
        state.duel_en_reserve or _lien_duel_pos(state, "#03") is not None
    ):
        _cur(state).cand_effect_sub = ("DUEL", rs, pr)


def _apply_03_duel(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "AMENER_DUEL":
        rs, pr = int(choice[1]), int(choice[2])
        if state.duel_en_reserve:
            state.duel_en_reserve = False
        else:
            dpos = _lien_duel_pos(state, "#03")
            if dpos is not None:
                state.rayons[dpos[0]].parcel(dpos[1]).duel = False
        state.rayons[rs].parcel(pr).duel = True
        _j_card(state, "#03", "AMENER_DUEL", detail=f"secteur={rs},parcelle={pr}")
    _finish_effect(state)


def _eff_ouverture_04(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) if (cur.cand_effect_sub and cur.cand_effect_sub[0] == "REM") else len(ts.occupants)
    if rem <= 0:
        if cur.cand_effect_sub:
            _finish_effect(state)
        return None
    targets = _lien_machines_on_track(state, tile_id, alone_only=True)
    if not targets:
        if cur.cand_effect_sub:
            _finish_effect(state)
        return None
    cur.cand_effect_sub = ("REM", rem)
    opts = tuple(("OUBLIER", rs, mt) for rs, mt, _ in targets)
    return _opt_req(
        state, tile_id, "CAND_04_OUBLI", opts, etape="3_OUVERTURE_ASSAUT", moment="HARPIE_OUBLI"
    )


def _apply_04_oubli(state: GameState, req: DecisionRequest, choice: Any) -> None:
    _forget_machine_by_card(state, "#04", int(choice[1]), str(choice[2]))
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    if rem <= 0 or not _lien_machines_on_track(state, "#04", alone_only=True):
        _finish_effect(state)
    else:
        cur.cand_effect_sub = ("REM", rem)


def _eff_ouverture_05(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "DEPLOY":
        rem, ms = int(sub[1]), int(sub[2])
        parcels = _lien_wooded_parcels(state, tile_id, only_sectors=(ms,))
        if not parcels:
            cur.cand_effect_sub = ("REM", rem - 1) if rem > 1 else ()
            if not cur.cand_effect_sub:
                cur.cand_effect_idx += 1
            return None
        opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
        return _opt_req(
            state, tile_id, "CAND_05_DEPLOY", opts, etape="3_OUVERTURE_ASSAUT", moment="TOUCAN_DEPLOY"
        )
    rem = int(sub[1]) if (sub and sub[0] == "REM") else len(ts.occupants)
    if rem <= 0 or not ts.occupants:
        if sub:
            _finish_effect(state)
        return None
    targets = _lien_machines_on_track(state, tile_id)
    if not targets:
        if sub:
            _finish_effect(state)
        return None
    opts_shift: list[Action] = [("PASSER",)]
    for rs, mt, col in targets:
        if col > 1:
            opts_shift.append(("DECALER", rs, mt, -1))
        if col < TRACK_LEN:
            opts_shift.append(("DECALER", rs, mt, 1))
    cur.cand_effect_sub = ("REM", rem)
    return _opt_req(
        state, tile_id, "CAND_05_SHIFT", tuple(opts_shift), etape="3_OUVERTURE_ASSAUT", moment="TOUCAN_DECALER"
    )


def _apply_05_shift(state: GameState, req: DecisionRequest, choice: Any) -> None:
    cur = _cur(state)
    if choice[0] == "PASSER":
        _finish_effect(state)
        return
    ms, mt, delta = int(choice[1]), str(choice[2]), int(choice[3])
    mach = state.rayons[ms].machine(mt)
    mach.track_col = max(1, min(TRACK_LEN, mach.track_col + delta))
    _j_card(state, "#05", "DECALAGE_MACHINE", col=mach.track_col, detail=f"seat={ms},mt={mt},delta={delta}")
    rem = int(cur.cand_effect_sub[1])
    cur.cand_effect_sub = ("DEPLOY", rem, ms)


def _apply_05_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    owner = _return_one_defender_from_tile(state, "#05")
    if owner is not None:
        p = state.rayons[rs].parcel(pr)
        p.defenseurs.append(owner)
        p.defenseurs.sort(key=lambda s: _ur(state, s))
        _j_card(state, "#05", "DEPLOY_DEF", detail=f"owner={owner},secteur={rs},parcelle={pr}")
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    if rem <= 0 or not state.tiles["#05"].occupants:
        _finish_effect(state)
    else:
        cur.cand_effect_sub = ("REM", rem)


def _eff_ouverture_06(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "DEPLOY":
        rem, ms = int(sub[1]), int(sub[2])
        parcels = _lien_wooded_parcels(state, tile_id, only_sectors=(ms,))
        if not parcels:
            if rem <= 1:
                _finish_effect(state)
            else:
                cur.cand_effect_sub = ("REM", rem - 1)
            return None
        opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
        return _opt_req(
            state, tile_id, "CAND_06_DEPLOY", opts, etape="3_OUVERTURE_ASSAUT", moment="IGUANE_DEPLOY"
        )
    rem = int(sub[1]) if (sub and sub[0] == "REM") else len(ts.occupants)
    if rem <= 0 or not ts.occupants:
        if sub:
            _finish_effect(state)
        return None
    targets = _lien_machines_in_forest(state, tile_id)
    if not targets:
        if sub:
            _finish_effect(state)
        return None
    opts_r: list[Action] = [("PASSER",)]
    for rs, mt in targets:
        opts_r.append(("RECULER", rs, mt))
    cur.cand_effect_sub = ("REM", rem)
    return _opt_req(
        state, tile_id, "CAND_06_RECUL", tuple(opts_r), etape="3_OUVERTURE_ASSAUT", moment="IGUANE_RECUL"
    )


def _apply_06_recul(state: GameState, req: DecisionRequest, choice: Any) -> None:
    cur = _cur(state)
    if choice[0] == "PASSER":
        _finish_effect(state)
        return
    ms, mt = int(choice[1]), str(choice[2])
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    old_pos = mach.pos
    mach.pos = compute_recul_dest(ray, mach.pos)
    _j_card(state, "#06", "RECUL_MACHINE", detail=f"seat={ms},mt={mt},{old_pos}->{mach.pos}")
    rem = int(cur.cand_effect_sub[1])
    cur.cand_effect_sub = ("DEPLOY", rem, ms)


def _apply_06_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    owner = _return_one_defender_from_tile(state, "#06")
    if owner is not None:
        p = state.rayons[rs].parcel(pr)
        p.defenseurs.append(owner)
        p.defenseurs.sort(key=lambda s: _ur(state, s))
        _j_card(state, "#06", "DEPLOY_DEF", detail=f"owner={owner},secteur={rs},parcelle={pr}")
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    if rem <= 0 or not state.tiles["#06"].occupants:
        _finish_effect(state)
    else:
        cur.cand_effect_sub = ("REM", rem)


def _eff_decompte_07(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status not in (STATUS_ACTIF, STATUS_EN_REPOUSSE):
        return None
    bonus = 0
    for rs in _lien_seats_sorted(state, tile_id):
        for p in state.rayons[rs].parcelles:
            if p.arbres_debout == 0 and p.souches >= 1:
                bonus += 1
    if bonus > 0:
        state.candidat_decompte_bonus += bonus
        _j_card(
            state,
            tile_id,
            "BONUS_REPOUSSE_SOUCHES",
            categorie="verification_pure",
            detail=f"bonus={bonus}",
        )
    return None


def _eff_ouverture_08(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    if state.reserve_anneaux <= 0:
        return None
    targets = _lien_machines_in_forest(state, tile_id, no_anneau=True)
    if not targets:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt in targets:
        opts.append(("ANNEAU", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_08_ANNEAU", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="BOTO_ANNEAU"
    )


def _apply_08_anneau(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "ANNEAU":
        ms, mt = int(choice[1]), str(choice[2])
        state.rayons[ms].machine(mt).anneaux += 1
        state.reserve_anneaux -= 1
        _j_card(state, "#08", "POSE_ANNEAU", detail=f"seat={ms},mt={mt}")


def _eff_ouverture_09(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    targets = _lien_machines_in_forest(state, tile_id)
    if not targets:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt in targets:
        opts.append(("ANACONDA", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_09_ANACONDA", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="ANACONDA_CIBLE"
    )


def _apply_09_anaconda(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "ANACONDA":
        ms, mt = int(choice[1]), str(choice[2])
        mach = state.rayons[ms].machine(mt)
        state.candidat_anaconda_machine = (ms, mt)
        state.candidat_machine_flags.setdefault((ms, mt), set()).add("NO_AVANCE")
        n = _deploy_all_defenders_to_parcel(state, "#09", ms, mach.pos)
        _j_card(
            state,
            "#09",
            "ANACONDA_BLOQUE",
            detail=f"seat={ms},mt={mt},parcelle={mach.pos},nb={n}",
        )


def _eff_cloture_10(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    if state.candidat_matamata_pos is not None:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_10_POSER", opts, etape=state.etape, moment="MATAMATA_POS"
    )


def _apply_10_poser(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    state.candidat_matamata_pos = (rs, pr)
    _j_card(state, "#10", "MATAMATA_POS", detail=f"secteur={rs},parcelle={pr}")
    if _cur(state).cand_effect_sub and _cur(state).cand_effect_sub[0] == "VIA_23":
        _finish_effect(state)


def _eff_ouverture_11(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        if _cur(state).cand_effect_sub:
            _finish_effect(state)
        return None
    opts: list[Action] = []
    for rs, pr in _lien_wooded_parcels(state, tile_id):
        opts.append(("PARCELLE", rs, pr))
    for rid in ("#21", "#22", "#23", "#24", "#25"):
        rts = state.tiles.get(rid)
        if rts is not None and rts.status == STATUS_ACTIF and len(rts.occupants) < 2:
            opts.append(("REVE_HUMAINS", rid))
    if not opts:
        if _cur(state).cand_effect_sub:
            _finish_effect(state)
        return None
    _cur(state).cand_effect_sub = ("LOOP",)
    return _opt_req(
        state, tile_id, "CAND_11_DEPLOY", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="ARA_DEPLOY"
    )


def _apply_11_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    owner = _return_one_defender_from_tile(state, "#11")
    if owner is not None:
        if choice[0] == "PARCELLE":
            rs, pr = int(choice[1]), int(choice[2])
            p = state.rayons[rs].parcel(pr)
            p.defenseurs.append(owner)
            p.defenseurs.sort(key=lambda s: _ur(state, s))
            _j_card(state, "#11", "ARA_DEPLOY_FORET", detail=f"owner={owner},secteur={rs},parcelle={pr}")
        else:
            rid = str(choice[1])
            rts = state.tiles[rid]
            if rts.tambour:
                rts.tambour = False
                state.tambour_en_reserve = True
                _j_card(state, "#11", "RETOUR_TAMBOUR_RESERVE", detail=f"reve={rid}")
            rts.occupants.append(owner)
            rts.occupants.sort(key=lambda s: _ur(state, s))
            _j_card(state, "#11", "ARA_DEPLOY_REVE", detail=f"owner={owner},reve={rid}")
    if not state.tiles["#11"].occupants:
        _finish_effect(state)


def _ibijau_options(state: GameState) -> list[Action]:
    occ_cols = _occupied_reve_cols(state)
    opts: list[Action] = []
    for rid in ("#26", "#27", "#28", "#29", "#30"):
        rts = state.tiles.get(rid)
        if rts is None or rts.status != STATUS_ACTIF:
            continue
        # À gauche : toujours légal (si dépasse 1 -> Enracinement)
        opts.append(("GLISSER", rid, -1))
        # À droite : légal seulement s'il existe une case libre <= 6
        if any(c not in occ_cols for c in range(rts.reve_col + 1, TRACK_LEN + 1)):
            opts.append(("GLISSER", rid, 1))
    return opts


def _eff_ouverture_12(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) if (cur.cand_effect_sub and cur.cand_effect_sub[0] == "REM") else len(ts.occupants)
    if rem <= 0:
        if cur.cand_effect_sub:
            _finish_effect(state)
        return None
    g_opts = _ibijau_options(state)
    if not g_opts:
        if cur.cand_effect_sub:
            _finish_effect(state)
        return None
    cur.cand_effect_sub = ("REM", rem)
    opts: list[Action] = [("PASSER",), *g_opts]
    return _opt_req(
        state, tile_id, "CAND_12_GLISSER", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="IBIJAU_GLISSE"
    )


def _apply_12_glisser(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        _finish_effect(state)
        return
    _glide_reve_step(state, "#12", str(choice[1]), int(choice[2]))
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    if rem <= 0 or not _ibijau_options(state):
        _finish_effect(state)
    else:
        cur.cand_effect_sub = ("REM", rem)


def _eff_ouverture_13(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "INS":
        dst_r, dst_p, rem = int(sub[1]), int(sub[2]), int(sub[3])
        if rem <= 0:
            _finish_effect(state)
            return None
        srcs = _lien_wooded_parcels(
            state, tile_id, with_insectes_min=1, exclude_pos=(dst_r, dst_p)
        )
        if not srcs:
            _finish_effect(state)
            return None
        opts_i: list[Action] = [("PASSER",)]
        for sr, sp in srcs:
            opts_i.append(("INSECTE", sr, sp))
        return _opt_req(
            state, tile_id, "CAND_13_INS", tuple(opts_i), etape="3_OUVERTURE_ASSAUT", moment="TAMANOIR_INS"
        )
    if not ts.occupants:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_13_DEPLOY", opts, etape="3_OUVERTURE_ASSAUT", moment="TAMANOIR_DEPLOY"
    )


def _apply_13_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    n = _deploy_all_defenders_to_parcel(state, "#13", rs, pr)
    _j_card(state, "#13", "TAMANOIR_DEPLOY", detail=f"secteur={rs},parcelle={pr},nb={n}")
    srcs = _lien_wooded_parcels(state, "#13", with_insectes_min=1, exclude_pos=(rs, pr))
    if srcs:
        _cur(state).cand_effect_sub = ("INS", rs, pr, 2)
    else:
        _finish_effect(state)


def _apply_13_ins(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        _finish_effect(state)
        return
    cur = _cur(state)
    dst_r, dst_p, rem = int(cur.cand_effect_sub[1]), int(cur.cand_effect_sub[2]), int(cur.cand_effect_sub[3])
    sr, sp = int(choice[1]), int(choice[2])
    state.rayons[sr].parcel(sp).insectes -= 1
    state.rayons[dst_r].parcel(dst_p).insectes += 1
    _j_card(state, "#13", "TAMANOIR_INSECTE", detail=f"from=({sr},{sp}),dst=({dst_r},{dst_p})")
    rem -= 1
    if rem <= 0 or not _lien_wooded_parcels(state, "#13", with_insectes_min=1, exclude_pos=(dst_r, dst_p)):
        _finish_effect(state)
    else:
        cur.cand_effect_sub = ("INS", dst_r, dst_p, rem)


def _eff_ouverture_14(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "PIEGE":
        dst_r, dst_p = int(sub[1]), int(sub[2])
        pieges = _lien_wooded_parcels(state, tile_id, with_piege=True)
        max_ins = min(2, state.reserve_insectes)
        if not pieges or max_ins <= 0:
            _finish_effect(state)
            return None
        opts_p: list[Action] = [("PASSER",)]
        for sr, sp in pieges:
            for cnt in range(1, max_ins + 1):
                opts_p.append(("ECHANGE", sr, sp, cnt, dst_r, dst_p))
        return _opt_req(
            state, tile_id, "CAND_14_PIEGE", tuple(opts_p), etape="3_OUVERTURE_ASSAUT", moment="TEJU_PIEGE"
        )
    if not ts.occupants:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_14_DEPLOY", opts, etape="3_OUVERTURE_ASSAUT", moment="TEJU_DEPLOY"
    )


def _apply_14_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    n = _deploy_all_defenders_to_parcel(state, "#14", rs, pr)
    _j_card(state, "#14", "TEJU_DEPLOY", detail=f"secteur={rs},parcelle={pr},nb={n}")
    if state.reserve_insectes > 0 and _lien_wooded_parcels(state, "#14", with_piege=True):
        _cur(state).cand_effect_sub = ("PIEGE", rs, pr)
    else:
        _finish_effect(state)


def _apply_14_piege(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "ECHANGE":
        sr, sp, cnt, dr, dp = (
            int(choice[1]),
            int(choice[2]),
            int(choice[3]),
            int(choice[4]),
            int(choice[5]),
        )
        state.rayons[sr].parcel(sp).piege = False
        state.reserve_pieges += 1
        actual = min(cnt, state.reserve_insectes)
        state.reserve_insectes -= actual
        state.rayons[dr].parcel(dp).insectes += actual
        _j_card(
            state,
            "#14",
            "TEJU_PIEGE_INSECTES",
            detail=f"piege=({sr},{sp}),dst=({dr},{dp}),nb={actual}",
        )
    _finish_effect(state)


def _eff_ouverture_15(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "INS":
        dst_r, dst_p, used_sectors = int(sub[1]), int(sub[2]), tuple(sub[3])
        srcs = _lien_wooded_parcels(
            state, tile_id, with_insectes_min=1, exclude_pos=(dst_r, dst_p)
        )
        if not srcs:
            if not ts.occupants or len(used_sectors) >= 2:
                _finish_effect(state)
            else:
                cur.cand_effect_sub = ("SECT", used_sectors)
            return None
        opts_i: list[Action] = [("PASSER",)]
        for sr, sp in srcs:
            opts_i.append(("INSECTE", sr, sp))
        return _opt_req(
            state, tile_id, "CAND_15_INS", tuple(opts_i), etape="3_OUVERTURE_ASSAUT", moment="COLIBRI_INS"
        )
    used: tuple[int, ...] = tuple(sub[1]) if (sub and sub[0] == "SECT") else ()
    if not ts.occupants or len(used) >= 2:
        if sub:
            _finish_effect(state)
        return None
    allowed_sectors = tuple(rs for rs in _lien_seats_sorted(state, tile_id) if rs not in used)
    parcels = _lien_wooded_parcels(state, tile_id, only_sectors=allowed_sectors)
    if not parcels:
        if sub:
            _finish_effect(state)
        return None
    cur.cand_effect_sub = ("SECT", used)
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_15_DEPLOY", opts, etape="3_OUVERTURE_ASSAUT", moment="COLIBRI_DEPLOY"
    )


def _apply_15_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    owner = _return_one_defender_from_tile(state, "#15")
    if owner is not None:
        p = state.rayons[rs].parcel(pr)
        p.defenseurs.append(owner)
        p.defenseurs.sort(key=lambda s: _ur(state, s))
        _j_card(state, "#15", "COLIBRI_DEPLOY", detail=f"owner={owner},secteur={rs},parcelle={pr}")
    cur = _cur(state)
    used = tuple(cur.cand_effect_sub[1]) + (rs,)
    srcs = _lien_wooded_parcels(state, "#15", with_insectes_min=1, exclude_pos=(rs, pr))
    if srcs:
        cur.cand_effect_sub = ("INS", rs, pr, used)
    elif state.tiles["#15"].occupants and len(used) < 2:
        cur.cand_effect_sub = ("SECT", used)
    else:
        _finish_effect(state)


def _apply_15_ins(state: GameState, req: DecisionRequest, choice: Any) -> None:
    cur = _cur(state)
    dst_r, dst_p, used = int(cur.cand_effect_sub[1]), int(cur.cand_effect_sub[2]), tuple(cur.cand_effect_sub[3])
    if choice[0] == "INSECTE":
        sr, sp = int(choice[1]), int(choice[2])
        state.rayons[sr].parcel(sp).insectes -= 1
        state.rayons[dst_r].parcel(dst_p).insectes += 1
        _j_card(state, "#15", "COLIBRI_INSECTE", detail=f"from=({sr},{sp}),dst=({dst_r},{dst_p})")
    if state.tiles["#15"].occupants and len(used) < 2:
        cur.cand_effect_sub = ("SECT", used)
    else:
        _finish_effect(state)


# =====================================================================
# NIDS #16..#20
# =====================================================================


def _eff_cloture_ponte_nid_card(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    if state.reserve_insectes <= 0:
        return None
    nr, np = ts.nid_pos
    p = state.rayons[nr].parcel(np)
    if not p.est_boisee:
        return None
    p.insectes += 1
    state.reserve_insectes -= 1
    _j_card(state, tile_id, "PONTE_NID", detail=f"secteur={nr},parcelle={np}")
    return None


def _eff_cloture_18(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    if state.reserve_insectes <= 0:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_18_PONTE", opts, etape="4_CLOTURE", moment="GUEPIER_PONTE"
    )


def _apply_18_ponte(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    if state.reserve_insectes > 0:
        state.rayons[rs].parcel(pr).insectes += 1
        state.reserve_insectes -= 1
        _j_card(state, "#18", "GUEPIER_PONTE_LIBRE", detail=f"secteur={rs},parcelle={pr}")


def _eff_ouverture_17(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    nr, np = ts.nid_pos
    if state.rayons[nr].parcel(np).insectes < 2:
        return None
    targets = _lien_machines_on_track(state, tile_id)
    if not targets:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt, _ in targets:
        opts.append(("OUBLIER", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_17_BIVOUAC", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="BIVOUAC_OUBLI"
    )


def _apply_17_bivouac(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ts = state.tiles["#17"]
    if ts.nid_pos is None:
        return
    old_r, old_p = ts.nid_pos
    ms, mt = int(choice[1]), str(choice[2])
    state.rayons[old_r].parcel(old_p).insectes -= 2
    state.reserve_insectes += 2
    _forget_machine_by_card(state, "#17", ms, mt)
    mach = state.rayons[ms].machine(mt)
    dst_p = state.rayons[ms].parcel(mach.pos)
    if dst_p.est_boisee and dst_p.nid_id is None:
        state.rayons[old_r].parcel(old_p).nid_id = None
        dst_p.nid_id = "#17"
        ts.nid_pos = (ms, mach.pos)
        _j_card(state, "#17", "BIVOUAC_DEPLACE_NID", detail=f"dst=({ms},{mach.pos})")


def _eff_ouverture_19(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    nr, np = ts.nid_pos
    if state.rayons[nr].parcel(np).insectes < 1:
        return None
    targets = _lien_machines_on_track(state, tile_id, alone_only=True)
    if not targets:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt, _ in targets:
        opts.append(("OUBLIER", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_19_RUCHE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="RUCHE_OUBLI"
    )


def _apply_19_ruche(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ts = state.tiles["#19"]
    if ts.nid_pos is None:
        return
    nr, np = ts.nid_pos
    state.rayons[nr].parcel(np).insectes -= 1
    state.reserve_insectes += 1
    _forget_machine_by_card(state, "#19", int(choice[1]), str(choice[2]))


def _eff_ouverture_20(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    nr, np = ts.nid_pos
    n_ins = state.rayons[nr].parcel(np).insectes
    opts: list[Action] = [("PASSER",)]
    if n_ins >= 1:
        for rs, mt, _ in _lien_machines_on_track(state, tile_id, has_anneau=True):
            opts.append(("OUBLI_ANNEAU", rs, mt))
    if n_ins >= 2 and state.reserve_anneaux >= 1:
        for rs, mt in _lien_machines_in_forest(state, tile_id, no_anneau=True):
            opts.append(("POSER_ANNEAU", rs, mt))
    if len(opts) <= 1:
        return None
    return _opt_req(
        state, tile_id, "CAND_20_JARDINS", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="JARDINS_ACTION"
    )


def _apply_20_jardins(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ts = state.tiles["#20"]
    if ts.nid_pos is None:
        return
    nr, np = ts.nid_pos
    if choice[0] == "OUBLI_ANNEAU":
        state.rayons[nr].parcel(np).insectes -= 1
        state.reserve_insectes += 1
        _forget_machine_by_card(state, "#20", int(choice[1]), str(choice[2]))
    elif choice[0] == "POSER_ANNEAU":
        ms, mt = int(choice[1]), str(choice[2])
        state.rayons[nr].parcel(np).insectes -= 2
        state.reserve_insectes += 2
        state.rayons[ms].machine(mt).anneaux += 1
        state.reserve_anneaux -= 1
        _j_card(state, "#20", "JARDINS_POSE_ANNEAU", detail=f"seat={ms},mt={mt}")


# =====================================================================
# RÊVES #21..#30
# =====================================================================


def _eff_ouverture_21(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, pr in parcels:
        opts.append(("PARCELLE", rs, pr))
    return _opt_req(
        state, tile_id, "CAND_21_GUERRIERE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="GUERRIERE_DEPLOY"
    )


def _apply_21_guerriere(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PARCELLE":
        rs, pr = int(choice[1]), int(choice[2])
        n = _deploy_all_defenders_to_parcel(state, "#21", rs, pr)
        _j_card(state, "#21", "GUERRIERE_DEPLOY", detail=f"secteur={rs},parcelle={pr},nb={n}")


def _eff_ouverture_22(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    dsts = _lien_wooded_parcels(state, tile_id, without_piege=True)
    if not dsts:
        return None
    opts: list[Action] = [("PASSER",)]
    if state.reserve_pieges > 0:
        for dr, dp in dsts:
            opts.append(("RESERVE", dr, dp))
    for sr, sp in _lien_wooded_parcels(state, tile_id, with_piege=True):
        for dr, dp in dsts:
            opts.append(("DEPLACER", sr, sp, dr, dp))
    if len(opts) <= 1:
        return None
    return _opt_req(
        state, tile_id, "CAND_22_ACTIVISTE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="ACTIVISTE_PIEGE"
    )


def _apply_22_activiste(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "RESERVE":
        dr, dp = int(choice[1]), int(choice[2])
        state.reserve_pieges -= 1
        state.rayons[dr].parcel(dp).piege = True
        _j_card(state, "#22", "ACTIVISTE_PIEGE_RESERVE", detail=f"dst=({dr},{dp})")
    elif choice[0] == "DEPLACER":
        sr, sp, dr, dp = int(choice[1]), int(choice[2]), int(choice[3]), int(choice[4])
        state.rayons[sr].parcel(sp).piege = False
        state.rayons[dr].parcel(dp).piege = True
        _j_card(state, "#22", "ACTIVISTE_PIEGE_DEPLACER", detail=f"from=({sr},{sp}),dst=({dr},{dp})")


def _eff_ouverture_23(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "VIA_23":
        btid = str(sub[1])
        if btid == "#01":
            req_01 = _eff_cloture_01(state, "#01")
            if req_01 is None:
                _finish_effect(state)
            return req_01
        if btid == "#10":
            req_10 = _eff_cloture_10(state, "#10")
            if req_10 is None:
                _finish_effect(state)
            return req_10
        if btid.startswith("#") and CATALOG_30_TILES[btid].famille == FAMILLE_NID:
            parcels = _lien_wooded_parcels(state, btid, without_nid=True)
            if not parcels:
                _finish_effect(state)
                return None
            opts_n = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
            return _opt_req(
                state, btid, "CAND_23_NID", opts_n, etape="3_OUVERTURE_ASSAUT", moment="CHEFFE_NID"
            )
        _finish_effect(state)
        return None

    if len(ts.occupants) + (1 if ts.tambour else 0) != 2:
        return None
    cands: list[str] = []
    for tid_c in state.config.active_tiles:
        cts = state.tiles[tid_c]
        if cts.status != STATUS_A_CONSTRUIRE:
            continue
        if (
            CATALOG_30_TILES[tid_c].famille == FAMILLE_REVE
            and len(_occupied_reve_cols(state)) >= TRACK_LEN
        ):
            continue
        prot_c, _ = state.config.tile_lien_seats(tid_c)
        if state.config.peuples[prot_c] in (PEUPLE_HUMAINS, PEUPLE_OISEAUX):
            cands.append(tid_c)
    if not cands:
        return None
    cands.sort(key=lambda t: int(t[1:]))
    opts: list[Action] = [("PASSER",)]
    for t_c in cands:
        opts.append(("BATIR", t_c))
    return _opt_req(
        state, tile_id, "CAND_23_CHEFFE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="CHEFFE_BATIR"
    )


def _apply_23_cheffe(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    btid = str(choice[1])
    bts = state.tiles[btid]
    fam = CATALOG_30_TILES[btid].famille
    if fam == FAMILLE_REVE:
        occ_cols = _occupied_reve_cols(state)
        col_r = next((c for c in range(TRACK_LEN, 0, -1) if c not in occ_cols), None)
        if col_r is not None:
            bts.status = STATUS_ACTIF
            bts.reve_col = col_r
            _return_builders_local(state, btid)
            if not state._fast_sim and state.config.track_metrics:
                state.record_tile_built(btid)
            _j_card(state, "#23", "CHEFFE_BATIT_REVE", col=col_r, detail=f"tile={btid}")
        return
    if fam == FAMILLE_NID:
        parcels = _lien_wooded_parcels(state, btid, without_nid=True)
        if not parcels:
            return
        bts.status = STATUS_ACTIF
        _return_builders_local(state, btid)
        if not state._fast_sim and state.config.track_metrics:
            state.record_tile_built(btid)
        _j_card(state, "#23", "CHEFFE_BATIT_NID", detail=f"tile={btid}")
        _cur(state).cand_effect_sub = ("VIA_23", btid)
        return
    # Gardien
    bts.status = STATUS_ACTIF
    _return_builders_local(state, btid)
    if not state._fast_sim and state.config.track_metrics:
        state.record_tile_built(btid)
    _j_card(state, "#23", "CHEFFE_BATIT_GARDIEN", detail=f"tile={btid}")
    if btid in ("#01", "#10"):
        _cur(state).cand_effect_sub = ("VIA_23", btid)


def _apply_23_nid(state: GameState, req: DecisionRequest, choice: Any) -> None:
    btid = req.tile_id
    rs, pr = int(choice[1]), int(choice[2])
    bts = state.tiles[btid]
    bts.nid_pos = (rs, pr)
    state.rayons[rs].parcel(pr).nid_id = btid
    _j_card(state, btid, "CHEFFE_PLACE_NID", detail=f"secteur={rs},parcelle={pr}")
    _finish_effect(state)


def _eff_ouverture_24(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    targets = _lien_machines_on_track(state, tile_id, exclude_col=ts.reve_col)
    if not targets:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt, _ in targets:
        opts.append(("ATTIRER", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_24_CHAMANE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="CHAMANE_ATTIRER"
    )


def _apply_24_chamane(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "ATTIRER":
        ts = state.tiles["#24"]
        ms, mt = int(choice[1]), str(choice[2])
        mach = state.rayons[ms].machine(mt)
        old_col = mach.track_col
        mach.track_col = ts.reve_col
        _j_card(
            state,
            "#24",
            "CHAMANE_DEPLACE_JETON",
            col=ts.reve_col,
            detail=f"seat={ms},mt={mt},{old_col}->{ts.reve_col}",
        )


def _eff_decompte_25(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status not in (STATUS_ACTIF, STATUS_EN_REPOUSSE):
        return None
    bonus = 0
    for rs in _lien_seats_sorted(state, tile_id):
        for p in state.rayons[rs].parcelles:
            bonus += p.insectes
    if bonus > 0:
        state.candidat_decompte_bonus += bonus
        _j_card(
            state,
            tile_id,
            "BONUS_REPOUSSE_INSECTES",
            categorie="verification_pure",
            detail=f"bonus={bonus}",
        )
    return None


def _eff_ouverture_26(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "REM":
        rem = int(sub[1])
        excl = set(sub[2])
    else:
        rem = len(ts.occupants)
        excl = set()
    if rem <= 0:
        if sub:
            _finish_effect(state)
        return None
    targets = _lien_machines_in_forest(state, tile_id, exclude=excl)
    if not targets:
        if sub:
            _finish_effect(state)
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt in targets:
        opts.append(("INVERSER", rs, mt))
    cur.cand_effect_sub = ("REM", rem, tuple(sorted(excl)))
    return _opt_req(
        state, tile_id, "CAND_26_INVERSER", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="PAS_INVERSES"
    )


def _apply_26_inverser(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        _finish_effect(state)
        return
    ms, mt = int(choice[1]), str(choice[2])
    state.candidat_machine_flags.setdefault((ms, mt), set()).add("PAS_INVERSES")
    _j_card(state, "#26", "PAS_INVERSES_MARQUE", detail=f"seat={ms},mt={mt}")
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    excl = set(cur.cand_effect_sub[2]) | {(ms, mt)}
    if rem <= 0 or not _lien_machines_in_forest(state, "#26", exclude=excl):
        _finish_effect(state)
    else:
        cur.cand_effect_sub = ("REM", rem, tuple(sorted(excl)))


def _eff_ouverture_27(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    opts: list[Action] = [("PASSER",)]
    if state.reserve_anneaux >= 1:
        pieges = _lien_wooded_parcels(state, tile_id, with_piege=True)
        m_no_ann = _lien_machines_in_forest(state, tile_id, no_anneau=True)
        for sr, sp in pieges:
            for ms, mt in m_no_ann:
                opts.append(("PIEGE_VERS_ANNEAU", sr, sp, ms, mt))
    if state.reserve_pieges >= 1:
        m_ann = _lien_machines_in_forest(state, tile_id, has_anneau=True)
        p_no_piege = _lien_wooded_parcels(state, tile_id, without_piege=True)
        for ms, mt in m_ann:
            for dr, dp in p_no_piege:
                opts.append(("ANNEAU_VERS_PIEGE", ms, mt, dr, dp))
    if len(opts) <= 1:
        return None
    return _opt_req(
        state, tile_id, "CAND_27_MERE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="MERE_ECHANGE"
    )


def _apply_27_mere(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PIEGE_VERS_ANNEAU":
        sr, sp, ms, mt = int(choice[1]), int(choice[2]), int(choice[3]), str(choice[4])
        state.rayons[sr].parcel(sp).piege = False
        state.reserve_pieges += 1
        state.reserve_anneaux -= 1
        state.rayons[ms].machine(mt).anneaux += 1
        _j_card(state, "#27", "ECHANGE_PIEGE_VERS_ANNEAU", detail=f"piege=({sr},{sp}),m=({ms},{mt})")
    elif choice[0] == "ANNEAU_VERS_PIEGE":
        ms, mt, dr, dp = int(choice[1]), str(choice[2]), int(choice[3]), int(choice[4])
        state.rayons[ms].machine(mt).anneaux -= 1
        state.reserve_anneaux += 1
        state.reserve_pieges -= 1
        state.rayons[dr].parcel(dp).piege = True
        _j_card(state, "#27", "ECHANGE_ANNEAU_VERS_PIEGE", detail=f"m=({ms},{mt}),piege=({dr},{dp})")


def _eff_ouverture_28(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    occ_cols = _occupied_reve_cols(state) - {ts.reve_col}
    free_left = [c for c in range(1, ts.reve_col) if c not in occ_cols]
    if not free_left:
        return None
    opts: list[Action] = [("PASSER",)]
    for c in free_left:
        opts.append(("COL", c))
    return _opt_req(
        state, tile_id, "CAND_28_SIFFLEUR", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="SIFFLEUR_GLISSE"
    )


def _apply_28_siffleur(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "COL":
        dest = int(choice[1])
        old = state.tiles["#28"].reve_col
        state.tiles["#28"].reve_col = dest
        _j_card(state, "#28", "SIFFLEUR_GLISSE", col=dest, detail=f"{old}->{dest}")


# --- Installation globale ---


_INSTALLED = False


def install_all_candidat_card_effects() -> None:
    """Enregistre les 30 Grandes Cartes (`#01`..`#30`) dans le registre de `engine/candidat.py`."""
    global _INSTALLED
    if _INSTALLED:
        return
    from engine.candidat import (
        ETIQ_CLOTURE,
        ETIQ_DECOMPTE,
        ETIQ_ECOUTE,
        ETIQ_OUVERTURE,
        register_card_effect,
        register_effect_applier,
    )

    # Écoute
    register_card_effect(ETIQ_ECOUTE, "#30", _eff_ecoute_30)

    # Ouverture (ordre strict 01 -> 30 géré par get_registered_effects)
    register_card_effect(ETIQ_OUVERTURE, "#02", _eff_ouverture_02)
    register_card_effect(ETIQ_OUVERTURE, "#03", _eff_ouverture_03)
    register_card_effect(ETIQ_OUVERTURE, "#04", _eff_ouverture_04)
    register_card_effect(ETIQ_OUVERTURE, "#05", _eff_ouverture_05)
    register_card_effect(ETIQ_OUVERTURE, "#06", _eff_ouverture_06)
    register_card_effect(ETIQ_OUVERTURE, "#08", _eff_ouverture_08)
    register_card_effect(ETIQ_OUVERTURE, "#09", _eff_ouverture_09)
    register_card_effect(ETIQ_OUVERTURE, "#11", _eff_ouverture_11)
    register_card_effect(ETIQ_OUVERTURE, "#12", _eff_ouverture_12)
    register_card_effect(ETIQ_OUVERTURE, "#13", _eff_ouverture_13)
    register_card_effect(ETIQ_OUVERTURE, "#14", _eff_ouverture_14)
    register_card_effect(ETIQ_OUVERTURE, "#15", _eff_ouverture_15)
    register_card_effect(ETIQ_OUVERTURE, "#17", _eff_ouverture_17)
    register_card_effect(ETIQ_OUVERTURE, "#19", _eff_ouverture_19)
    register_card_effect(ETIQ_OUVERTURE, "#20", _eff_ouverture_20)
    register_card_effect(ETIQ_OUVERTURE, "#21", _eff_ouverture_21)
    register_card_effect(ETIQ_OUVERTURE, "#22", _eff_ouverture_22)
    register_card_effect(ETIQ_OUVERTURE, "#23", _eff_ouverture_23)
    register_card_effect(ETIQ_OUVERTURE, "#24", _eff_ouverture_24)
    register_card_effect(ETIQ_OUVERTURE, "#26", _eff_ouverture_26)
    register_card_effect(ETIQ_OUVERTURE, "#27", _eff_ouverture_27)
    register_card_effect(ETIQ_OUVERTURE, "#28", _eff_ouverture_28)

    # Clôture
    register_card_effect(ETIQ_CLOTURE, "#01", _eff_cloture_01)
    register_card_effect(ETIQ_CLOTURE, "#10", _eff_cloture_10)
    register_card_effect(ETIQ_CLOTURE, "#16", _eff_cloture_ponte_nid_card)
    register_card_effect(ETIQ_CLOTURE, "#17", _eff_cloture_ponte_nid_card)
    register_card_effect(ETIQ_CLOTURE, "#18", _eff_cloture_18)
    register_card_effect(ETIQ_CLOTURE, "#19", _eff_cloture_ponte_nid_card)
    register_card_effect(ETIQ_CLOTURE, "#20", _eff_cloture_ponte_nid_card)

    # Décompte
    register_card_effect(ETIQ_DECOMPTE, "#07", _eff_decompte_07)
    register_card_effect(ETIQ_DECOMPTE, "#25", _eff_decompte_25)

    # Appliers
    register_effect_applier("CAND_01_POSER", _apply_01_poser)
    register_effect_applier("CAND_02_ENTRER_SAC", _apply_02_entrer_sac)
    register_effect_applier("CAND_02_OUBLI", _apply_02_oubli)
    register_effect_applier("CAND_03_DEPLOY", _apply_03_deploy)
    register_effect_applier("CAND_03_DUEL", _apply_03_duel)
    register_effect_applier("CAND_04_OUBLI", _apply_04_oubli)
    register_effect_applier("CAND_05_SHIFT", _apply_05_shift)
    register_effect_applier("CAND_05_DEPLOY", _apply_05_deploy)
    register_effect_applier("CAND_06_RECUL", _apply_06_recul)
    register_effect_applier("CAND_06_DEPLOY", _apply_06_deploy)
    register_effect_applier("CAND_08_ANNEAU", _apply_08_anneau)
    register_effect_applier("CAND_09_ANACONDA", _apply_09_anaconda)
    register_effect_applier("CAND_10_POSER", _apply_10_poser)
    register_effect_applier("CAND_11_DEPLOY", _apply_11_deploy)
    register_effect_applier("CAND_12_GLISSER", _apply_12_glisser)
    register_effect_applier("CAND_13_DEPLOY", _apply_13_deploy)
    register_effect_applier("CAND_13_INS", _apply_13_ins)
    register_effect_applier("CAND_14_DEPLOY", _apply_14_deploy)
    register_effect_applier("CAND_14_PIEGE", _apply_14_piege)
    register_effect_applier("CAND_15_DEPLOY", _apply_15_deploy)
    register_effect_applier("CAND_15_INS", _apply_15_ins)
    register_effect_applier("CAND_17_BIVOUAC", _apply_17_bivouac)
    register_effect_applier("CAND_18_PONTE", _apply_18_ponte)
    register_effect_applier("CAND_19_RUCHE", _apply_19_ruche)
    register_effect_applier("CAND_20_JARDINS", _apply_20_jardins)
    register_effect_applier("CAND_21_GUERRIERE", _apply_21_guerriere)
    register_effect_applier("CAND_22_ACTIVISTE", _apply_22_activiste)
    register_effect_applier("CAND_23_CHEFFE", _apply_23_cheffe)
    register_effect_applier("CAND_23_NID", _apply_23_nid)
    register_effect_applier("CAND_24_CHAMANE", _apply_24_chamane)
    register_effect_applier("CAND_26_INVERSER", _apply_26_inverser)
    register_effect_applier("CAND_27_MERE", _apply_27_mere)
    register_effect_applier("CAND_28_SIFFLEUR", _apply_28_siffleur)

    _INSTALLED = True
