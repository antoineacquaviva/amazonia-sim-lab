"""Implémentation complète des 30 Grandes Cartes (`#01`..`#30`) du profil `v1_0_candidat`.

Toutes les cartes se branchent sur les 5 étiquettes uniques du registre de `engine/candidat.py` :
`ECOUTE`, `OUVERTURE`, `ASSAUT`, `CLOTURE`, `DECOMPTE`, avec exécution stricte `01 -> 30`,
auto-résolution à 0 arrêt pour une action obligatoire à cible unique, et émission systématique
dans le journal factuel brut (`porteur="P3_CARTE"`).
"""

from __future__ import annotations

from typing import Any

from engine.assises import UNIVERSAL_RANK
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.catalog_candidat import candidat_ralliement_sans_plafond
from engine.essai import (
    ajouter_marqueurs,
    berceuse_sur,
    defenseur_de_la_carapace,
    essai_de,
    remodelee,
)
from engine.fin_alternative import (
    FAMILLE_SOMMEIL,
    consommer_pion_oubli,
    pion_oubli_disponible,
    record_central_oubli,
    track_of_famille,
)
from engine.regles import compute_recul_dest
from engine.rng import (
    BOTO_BAG_PIECE,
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


def _decideur_seat(state: GameState, tile_id: str) -> int:
    return state.config.tile_lien_seats(tile_id)[0]


def _jeton_id(state: GameState, ms: int, mt: str) -> str:
    from engine.candidat import candidat_jeton_id

    return candidat_jeton_id(state, ms, mt)


def _col_str(mach: Any) -> str:
    from engine.candidat import candidat_col_str

    return candidat_col_str(mach)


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
            if without_nid and bool(p.nids):
                continue
            if with_piege and not p.piege:
                continue
            if with_insectes_min > 0 and p.insectes < with_insectes_min:
                continue
            out.append((rs, p.rang))
    return out


def _table_wooded_parcels(state: GameState) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for rs in state.config.universal_seats:
        ray = state.rayons[rs]
        if ray.est_rase:
            continue
        for p in ray.parcelles:
            if p.est_boisee:
                out.append((rs, p.rang))
    return out


def _lien_machines_in_forest(
    state: GameState,
    tile_id: str,
    *,
    no_anneau: bool = False,
    has_anneau: bool = False,
    on_track_avance_gt0: bool = False,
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
            if on_track_avance_gt0 and (
                mach.track_col <= 0 or state.tactic_at(mach.track_col).avance <= 0
            ):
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


def _avec_pion_oubli(state: GameState, cibles: list[tuple[int, str, int]]) -> list[tuple[int, str, int]]:
    """Option `pions_oubli` : une Carte ne peut Oublier qu'un jeton Machine dont la case porte encore un pion Oubli."""
    if state.config.pions_oubli is None:
        return cibles
    return [c for c in cibles if pion_oubli_disponible(state, c[2])]


def _table_machines_on_track(
    state: GameState,
    *,
    alone_only: bool = False,
    exclude_col: int = 0,
) -> list[tuple[int, str, int]]:
    out: list[tuple[int, str, int]] = []
    for rs in state.config.universal_seats:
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


def _distinct_occupant_colors(state: GameState, tid: str) -> tuple[str, ...]:
    ts = state.tiles[tid]
    colors = {state.config.peuples[s] for s in ts.occupants}
    return tuple(sorted(colors, key=lambda p: UNIVERSAL_RANK[p]))


def _pop_defender_by_color(state: GameState, tid: str, peuple: str) -> int | None:
    ts = state.tiles[tid]
    ts.occupants.sort(key=lambda s: _ur(state, s))
    for i, s in enumerate(ts.occupants):
        if state.config.peuples[s] == peuple:
            return ts.occupants.pop(i)
    return None


def _forget_machine_by_card(state: GameState, tile_id: str, ms: int, mt: str) -> None:
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    col = mach.track_col
    if col <= 0:
        return
    if state.config.pions_oubli is not None:
        # Une Carte qui Oublie prend un pion Oubli sur la case du jeton visé ; sans pion, pas d'Oubli
        if not pion_oubli_disponible(state, col):
            return
        dest_pion = consommer_pion_oubli(state, col)
        _j_card(state, tile_id, "PION_OUBLI", col=col, detail=f"cause=CARTE;destination={dest_pion}")
    jid = _jeton_id(state, ms, mt)
    s_p = _decideur_seat(state, tile_id)
    was_alone = _is_alone_on_col(state, col, ms, mt)
    mach.track_col = 0
    if berceuse_sur(state, ms, mach.pos):
        pose_b = ajouter_marqueurs(state, "SOMMEIL", 2)
        fj_b = state.fact_journal
        if fj_b is not None and not state._fast_sim:
            fj_b.record_operation(
                tour=state.tour,
                etape=state.etape,
                col=0,
                porteur="P3_PRESAGE",
                source="#19",
                categorie_geste="rangement_arbitre",
                action="BONUS_PRESAGE",
                detail=f"presage=#19;sorte=SOMMEIL;gain=2;pose={pose_b}",
            )
    bp = machine_piece(state.config.peuples[ms], mt)
    state.bag.append(bp)
    _j_card(
        state,
        tile_id,
        "OUBLI_MACHINE",
        col=0,
        detail=(
            f"jeton={jid};cause=CARTE;decideur_seat={s_p};"
            f"col_avant={col};col_apres=SAC;seul={1 if was_alone else 0}"
        ),
    )
    ct_sommeil = track_of_famille(state, FAMILLE_SOMMEIL)
    if ct_sommeil is not None and not state.candidat_suppress_central_stop:
        delta = record_central_oubli(state, mtype=mt, was_alone_on_col=was_alone)
        if delta > 0:
            fj = state.fact_journal
            if fj is not None and not state._fast_sim:
                fj.record_operation(
                    tour=state.tour,
                    etape=state.etape,
                    col=0,
                    porteur="P3_PRESAGE",
                    source=ct_sommeil.card_id,
                    categorie_geste="rangement_arbitre",
                    action="AVANCE_PISTE_SOMMEIL",
                    detail=f"delta={delta};reste={ct_sommeil.remaining};jeton={jid}",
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
    old_col = ts.reve_col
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
            _j_card(
                state,
                tile_id,
                "GLISSE_ENRACINEMENT",
                col=0,
                detail=f"reve={reve_tid};col_avant={old_col};col_apres=ENRACINEE",
            )
        else:
            ts.reve_col = dest
            _j_card(
                state,
                tile_id,
                "GLISSE_REVE",
                col=0,
                detail=f"reve={reve_tid};col_avant={old_col};col_apres={dest};dir=-1",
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
                col=0,
                detail=f"reve={reve_tid};col_avant={old_col};col_apres={dest};dir=+1",
            )


def _lien_duel_pos(state: GameState, tile_id: str) -> tuple[int, int] | None:
    for rs in _lien_seats_sorted(state, tile_id):
        for p in state.rayons[rs].parcelles:
            if p.duel:
                return (rs, p.rang)
    return None


def _return_builders_local(state: GameState, tid: str) -> None:
    ts = state.tiles[tid]
    nb_b = len(ts.occupants)
    had_tamb = ts.tambour
    surplus = max(0, nb_b + (1 if had_tamb else 0) - 2)
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if had_tamb:
        ts.tambour = False
        state.tambour_en_reserve = True
    if nb_b > 0 or had_tamb:
        fj = state.fact_journal
        if fj is not None and not state._fast_sim:
            fj.record_operation(
                tour=state.tour,
                etape=state.etape,
                col=0,
                porteur="P1_COEUR",
                source="CONSTRUCTION",
                categorie_geste="rangement_arbitre",
                action="RETOUR_BATISSEURS",
                detail=f"tile={tid};nb_batisseurs={nb_b};surplus={surplus}",
            )


def _add_nid_to_parcel(state: GameState, nr: int, np: int, tid: str) -> None:
    p_dst = state.rayons[nr].parcel(np)
    if tid not in p_dst.nids:
        p_dst.nids.append(tid)
        p_dst.nids.sort(key=lambda t: int(t[1:]))


# =====================================================================
# EFFETS ÉCOUTE
# =====================================================================


def _eff_ecoute_30(state: GameState, tile_id: str) -> DecisionRequest | None:
    if state.tisseur_actif_debut_tour:
        state.record_tile_activation(tile_id)
        _j_card(
            state,
            tile_id,
            "REVELATION_ENTITES_INSECTES",
            categorie="verification_pure",
            detail="actif_debut_ecoute=1",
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
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_01_POSER", opts, etape=state.etape, moment="CAIMAN_POS"
    )


def _apply_01_poser(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PARCELLE":
        rs, pr = int(choice[1]), int(choice[2])
        state.caiman_pos = (rs, pr)
        state.record_tile_activation("#01")
        _j_card(state, "#01", "CAIMAN_POS", col=0, detail=f"secteur={rs};parcelle={pr}")
    if _cur(state).cand_effect_sub and _cur(state).cand_effect_sub[0] == "VIA_23":
        _finish_effect(state)


def _eff_ouverture_02(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    # Branche 1 : la Mini-Tuile vient d'être piochée à l'Écoute -> retour En jeu + Oubli impératif (table)
    if ts.in_bag and ts.drawn_by_seat is not None:
        if cur.cand_effect_sub != ("OUBLI_RETOUR",):
            d_seat = ts.drawn_by_seat
            ts.drawn_by_seat = None
            ts.in_bag = False
            if 0 <= d_seat < len(state.seat_draws):
                state.seat_draws[d_seat].drawn_piece = None
            state.record_tile_activation("#02")
            _j_card(state, tile_id, "RETOUR_EN_JEU_DEPUIS_SAC")
        if remodelee(state.config, tile_id):
            # Le bond : Oublier un jeton de ce lien, ou se poser sur une parcelle de la table (2 en Défense)
            opts_b: list[Action] = [
                ("OUBLIER", rs, mt) for rs, mt, _ in _avec_pion_oubli(state, _lien_machines_on_track(state, tile_id))
            ]
            opts_b.extend(("BONDIR", rs, pr) for rs, pr in _table_wooded_parcels(state))
            if not opts_b:
                return None
            cur.cand_effect_sub = ("OUBLI_RETOUR",)
            return _opt_req(
                state, tile_id, "CAND_02_OUBLI", tuple(opts_b), etape="3_OUVERTURE_ASSAUT", moment="JAGUAR_BOND"
            )
        targets = _avec_pion_oubli(state, _table_machines_on_track(state))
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
        state.record_tile_bag_entry("#02")
        state.record_tile_activation("#02")
        _j_card(state, "#02", "ENTREE_SAC", categorie="rituel_joueur")


def _apply_02_oubli(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "OUBLIER":
        _forget_machine_by_card(state, "#02", int(choice[1]), str(choice[2]))
    elif choice[0] == "BONDIR":
        cle = (int(choice[1]), int(choice[2]))
        state.candidat_parcel_bonus[cle] = state.candidat_parcel_bonus.get(cle, 0) + 2
        essai = essai_de(state)
        if essai is not None:
            essai.jaguar_pos = cle
        _j_card(state, "#02", "JAGUAR_BONDIT", col=0, detail=f"secteur={cle[0]};parcelle={cle[1]}")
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
    # Grammaire C.2 : déploiement principal impératif (sans PASSER)
    opts = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
    return _opt_req(
        state, tile_id, "CAND_03_DEPLOY", opts, etape="3_OUVERTURE_ASSAUT", moment="ATELE_DEPLOY"
    )


def _apply_03_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    rs, pr = int(choice[1]), int(choice[2])
    n = _deploy_all_defenders_to_parcel(state, "#03", rs, pr)
    state.record_tile_activation("#03")
    _j_card(state, "#03", "DEPLOY_RANG_4_5", col=0, detail=f"secteur={rs};parcelle={pr};nb={n}")
    # Sous-bonus facultatif : peut amener le Duel si en réserve ou sur ce lien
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
        _j_card(state, "#03", "AMENER_DUEL", col=0, detail=f"secteur={rs};parcelle={pr}")
    _finish_effect(state)


def _eff_ouverture_04(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    if remodelee(state.config, tile_id):
        # Le piqué : une proie seule sur sa case ; déployer tous les Défenseurs dans son secteur, ou, à deux, l'Oublier
        if not ts.occupants:
            return None
        proies = _table_machines_on_track(state, alone_only=True)
        opts_p: list[Action] = [("PASSER",)]
        if len(ts.occupants) >= 2:
            opts_p.extend(("OUBLIER", rs, mt) for rs, mt, _ in _avec_pion_oubli(state, proies))
        secteurs = {rs for rs, _mt, _c in proies}
        opts_p.extend(("PIQUER", rs, pr) for rs, pr in _table_wooded_parcels(state) if rs in secteurs)
        if len(opts_p) == 1:
            return None
        return _opt_req(
            state, tile_id, "CAND_04_PIQUE", tuple(opts_p), etape="3_OUVERTURE_ASSAUT", moment="HARPIE_PIQUE"
        )
    rem = int(cur.cand_effect_sub[1]) if (cur.cand_effect_sub and cur.cand_effect_sub[0] == "REM") else len(ts.occupants)
    if state.config.harpie_une_proie:
        rem = min(rem, 1)  # option : une seule proie par tour, quel que soit le nombre de Défenseurs
    if rem <= 0:
        if cur.cand_effect_sub:
            _finish_effect(state)
        return None
    # C.3A : portée globale « de la table », seul sur sa case, facultatif
    targets = _avec_pion_oubli(state, _table_machines_on_track(state, alone_only=True))
    if not targets:
        if cur.cand_effect_sub:
            _finish_effect(state)
        return None
    cur.cand_effect_sub = ("REM", rem)
    opts: list[Action] = [("PASSER",)]
    for rs, mt, _ in targets:
        opts.append(("OUBLIER", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_04_OUBLI", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="HARPIE_OUBLI"
    )


def _apply_04_pique(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "OUBLIER":
        _forget_machine_by_card(state, "#04", int(choice[1]), str(choice[2]))
        state.record_tile_activation("#04")
    elif choice[0] == "PIQUER":
        rs, pr = int(choice[1]), int(choice[2])
        n = _deploy_all_defenders_to_parcel(state, "#04", rs, pr)
        state.record_tile_activation("#04")
        _j_card(state, "#04", "HARPIE_PIQUE", col=0, detail=f"secteur={rs};parcelle={pr};nb={n}")


def _apply_04_oubli(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        _finish_effect(state)
        return
    _forget_machine_by_card(state, "#04", int(choice[1]), str(choice[2]))
    state.record_tile_activation("#04")
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    if rem <= 0 or not _avec_pion_oubli(state, _table_machines_on_track(state, alone_only=True)):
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
        colors = _distinct_occupant_colors(state, tile_id)
        if len(colors) >= 2:
            opts = tuple(
                ("PARCELLE_COULEUR", c, rs, pr)
                for c in colors
                for rs, pr in parcels
            )
        else:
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
    c0 = mach.track_col
    mach.track_col = max(1, min(TRACK_LEN, mach.track_col + delta))
    c1 = mach.track_col
    jid = _jeton_id(state, ms, mt)
    s_p = _decideur_seat(state, "#05")
    state.record_tile_activation("#05")
    _j_card(
        state,
        "#05",
        "DECALAGE_MACHINE",
        col=0,
        detail=(
            f"jeton={jid};decideur_seat={s_p};col_avant={c0};col_apres={c1};"
            f"pos_avant={mach.pos};pos_apres={mach.pos};delta={delta}"
        ),
    )
    rem = int(cur.cand_effect_sub[1])
    cur.cand_effect_sub = ("DEPLOY", rem, ms)


def _apply_05_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PARCELLE_COULEUR":
        peuple_c, rs, pr = str(choice[1]), int(choice[2]), int(choice[3])
        owner = _pop_defender_by_color(state, "#05", peuple_c)
    else:
        rs, pr = int(choice[1]), int(choice[2])
        owner = _return_one_defender_from_tile(state, "#05")
    if owner is not None:
        p = state.rayons[rs].parcel(pr)
        p.defenseurs.append(owner)
        p.defenseurs.sort(key=lambda s: _ur(state, s))
        _j_card(state, "#05", "DEPLOY_DEF", col=0, detail=f"owner={owner};secteur={rs};parcelle={pr}")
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
        colors = _distinct_occupant_colors(state, tile_id)
        if len(colors) >= 2:
            opts = tuple(
                ("PARCELLE_COULEUR", c, rs, pr)
                for c in colors
                for rs, pr in parcels
            )
        else:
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
    # Grammaire C.2 : impératif (sans PASSER), Recul même nul en parcelle 1 autorisé
    opts_r = tuple(("RECULER", rs, mt) for rs, mt in targets)
    cur.cand_effect_sub = ("REM", rem)
    return _opt_req(
        state, tile_id, "CAND_06_RECUL", opts_r, etape="3_OUVERTURE_ASSAUT", moment="IGUANE_RECUL"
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
    c_str = _col_str(mach)
    jid = _jeton_id(state, ms, mt)
    s_p = _decideur_seat(state, "#06")
    state.record_tile_activation("#06")
    _j_card(
        state,
        "#06",
        "RECUL_MACHINE",
        col=0,
        detail=(
            f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
            f"pos_avant={old_pos};pos_apres={mach.pos}"
        ),
    )
    rem = int(cur.cand_effect_sub[1])
    cur.cand_effect_sub = ("DEPLOY", rem, ms)


def _apply_06_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PARCELLE_COULEUR":
        peuple_c, rs, pr = str(choice[1]), int(choice[2]), int(choice[3])
        owner = _pop_defender_by_color(state, "#06", peuple_c)
    else:
        rs, pr = int(choice[1]), int(choice[2])
        owner = _return_one_defender_from_tile(state, "#06")
    if owner is not None:
        p = state.rayons[rs].parcel(pr)
        p.defenseurs.append(owner)
        p.defenseurs.sort(key=lambda s: _ur(state, s))
        _j_card(state, "#06", "DEPLOY_DEF", col=0, detail=f"owner={owner};secteur={rs};parcelle={pr}")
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
        state.record_tile_activation(tile_id)
        _j_card(
            state,
            tile_id,
            "BONUS_REPOUSSE_SOUCHES",
            categorie="verification_pure",
            detail=f"bonus={bonus}",
        )
    return None


def _eff_cloture_07(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#07 remodelé, « Couché sur la souche » : un Défenseur posé sur une parcelle blessée du lien s'y couche.

    Il est en consigne sans quitter la parcelle, et garde 1 Souche. Son joueur décide seul, dans l'ordre des Peuples.
    """
    ts = state.tiles.get(tile_id)
    fins = state.fins
    if not remodelee(state.config, tile_id) or ts is None or ts.status != STATUS_ACTIF or fins is None:
        return None
    cur = _cur(state)
    vus = tuple(cur.cand_effect_sub[1:]) if cur.cand_effect_sub else ()
    if tile_id not in state.protection and fins.jetons_gardien.get(tile_id, 0) > 0:
        for seat in state.config.universal_seats:
            if seat in vus:
                continue
            lits = [
                (rs, pr)
                for rs, pr in _lien_wooded_parcels(state, tile_id)
                if seat in state.rayons[rs].parcel(pr).defenseurs and state.rayons[rs].parcel(pr).souches >= 1
            ]
            if not lits:
                continue
            cur.cand_effect_sub = ("TAPIR", *vus, seat)
            return DecisionRequest(
                request_id=0,
                seat=seat,
                kind="CONCERTATION_OPTION",
                etape="4_CLOTURE",
                context="CAND_07_COUCHER",
                tile_id=tile_id,
                moment="TAPIR_COUCHER",
                options=(("PASSER",), *(("COUCHER", rs, pr) for rs, pr in lits)),
            )
    if cur.cand_effect_sub:
        _finish_effect(state)
    return None


def _apply_07_coucher(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] != "COUCHER":
        return  # la question passe au joueur suivant
    rs, pr = int(choice[1]), int(choice[2])
    state.rayons[rs].parcel(pr).defenseurs.remove(req.seat)
    state.protection["#07"] = (req.seat, False)
    essai = essai_de(state)
    assert essai is not None
    essai.tapir_souche = (rs, pr)
    state.record_tile_activation("#07")
    _j_card(
        state, "#07", "TAPIR_COUCHE", categorie="rituel_joueur", detail=f"seat={req.seat};secteur={rs};parcelle={pr}"
    )
    _finish_effect(state)


def _eff_ouverture_08(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#08 Le Boto (C.2A, 0 place) : cycle au sac + 1 Anneau sur machine non annelée du lien."""
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    # Branche 1 : pioché ce tour-ci à l'Écoute -> retour sur son lien et fin de résolution pour ce tour
    if ts.in_bag and ts.drawn_by_seat is not None:
        d_seat = ts.drawn_by_seat
        ts.drawn_by_seat = None
        ts.in_bag = False
        if 0 <= d_seat < len(state.seat_draws):
            sd = state.seat_draws[d_seat]
            if sd.drawn_piece == BOTO_BAG_PIECE:
                sd.drawn_piece = None
        state.record_tile_activation("#08")
        _j_card(state, "#08", "RETOUR_BOTO_LIEN", categorie="rangement_arbitre")
        return None
    # Branche 2 : présent sur son lien -> peut entrer au sac pour poser 1 Anneau
    if ts.in_bag or state.reserve_anneaux <= 0:
        return None
    targets = _lien_machines_in_forest(state, tile_id, no_anneau=True)
    if not targets:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt in targets:
        opts.append(("POSER_ANNEAU", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_08_ANNEAU", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="BOTO_ANNEAU"
    )


def _apply_08_anneau(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "POSER_ANNEAU":
        ms, mt = int(choice[1]), str(choice[2])
        ts = state.tiles["#08"]
        ts.in_bag = True
        state.bag.append(BOTO_BAG_PIECE)
        mach = state.rayons[ms].machine(mt)
        mach.anneaux += 1
        state.reserve_anneaux -= 1
        c_str = _col_str(mach)
        jid = _jeton_id(state, ms, mt)
        s_p = _decideur_seat(state, "#08")
        state.record_tile_bag_entry("#08")
        state.record_tile_activation("#08")
        _j_card(
            state,
            "#08",
            "POSE_ANNEAU",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
                f"pos_avant={mach.pos};pos_apres={mach.pos};in_bag=1"
            ),
        )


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
        c_str = _col_str(mach)
        jid = _jeton_id(state, ms, mt)
        s_p = _decideur_seat(state, "#09")
        state.record_tile_activation("#09")
        _j_card(
            state,
            "#09",
            "ANACONDA_BLOQUE",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
                f"pos_avant={mach.pos};pos_apres={mach.pos};secteur={ms};parcelle={mach.pos};nb={n}"
            ),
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
    state.record_tile_activation("#10")
    _j_card(state, "#10", "MATAMATA_POS", col=0, detail=f"secteur={rs};parcelle={pr}")
    if _cur(state).cand_effect_sub and _cur(state).cand_effect_sub[0] == "VIA_23":
        _finish_effect(state)


def _consignes_libres(state: GameState) -> list[str]:
    """Gardiens bâtis dont l'emplacement de consigne est libre et qui portent encore un jeton spécial."""
    from engine.candidat import protection_emplacement_libre

    fins = state.fins
    if fins is None:
        return []
    return [
        tid
        for tid in state.config.active_tiles
        if fins.jetons_gardien.get(tid, 0) > 0 and protection_emplacement_libre(state, tid)
    ]


def _eff_ouverture_11(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        if _cur(state).cand_effect_sub:
            _finish_effect(state)
        return None
    dests: list[Action] = []
    messager = remodelee(state.config, tile_id)
    for rs, pr in _lien_wooded_parcels(state, tile_id):
        dests.append(("PARCELLE", rs, pr))
    for rid in ("#21", "#22", "#23", "#24", "#25"):
        rts = state.tiles.get(rid)
        if (
            rts is not None
            and rts.status == STATUS_ACTIF
            and (
                len(rts.occupants) < 2
                or (
                    candidat_ralliement_sans_plafond(rid)
                    and not state.config.is_tile_power_disabled(rid, etiquette="OUVERTURE")
                )
            )
        ):
            dests.append(("REVE_HUMAINS", rid))
    if messager:
        # Le messager : une troisième sorte de destination, et deux Défenseurs vont à deux sortes différentes
        dests.extend(("CONSIGNE", tid) for tid in _consignes_libres(state))
        deja = _cur(state).cand_effect_sub[1:] if _cur(state).cand_effect_sub else ()
        autres = [d for d in dests if d[0] not in deja]
        dests = autres or dests
    if not dests:
        if _cur(state).cand_effect_sub:
            _finish_effect(state)
        return None
    colors = _distinct_occupant_colors(state, tile_id)
    if len(colors) >= 2:
        opts: list[Action] = []
        for c in colors:
            for d in dests:
                if d[0] == "PARCELLE":
                    opts.append(("PARCELLE_COULEUR", c, d[1], d[2]))
                elif d[0] == "CONSIGNE":
                    opts.append(("CONSIGNE_COULEUR", c, d[1]))
                else:
                    opts.append(("REVE_HUMAINS_COULEUR", c, d[1]))
    else:
        opts = dests
    if not messager or not _cur(state).cand_effect_sub:
        _cur(state).cand_effect_sub = ("LOOP",)
    return _opt_req(
        state, tile_id, "CAND_11_DEPLOY", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="ARA_DEPLOY"
    )


def _apply_11_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    kind = choice[0]
    if remodelee(state.config, "#11"):
        _cur(state).cand_effect_sub = (*_cur(state).cand_effect_sub, str(kind).removesuffix("_COULEUR"))
    if kind in ("CONSIGNE", "CONSIGNE_COULEUR"):
        siege = (
            _pop_defender_by_color(state, "#11", str(choice[1]))
            if kind == "CONSIGNE_COULEUR"
            else _return_one_defender_from_tile(state, "#11")
        )
        if siege is not None:
            tid_c = str(choice[-1])
            state.protection[tid_c] = (siege, False)
            state.record_tile_activation("#11")
            _j_card(state, "#11", "ARA_DEPLOY_CONSIGNE", col=0, detail=f"owner={siege};tile={tid_c}")
        if not state.tiles["#11"].occupants:
            _finish_effect(state)
        return
    if kind in ("PARCELLE_COULEUR", "REVE_HUMAINS_COULEUR"):
        owner = _pop_defender_by_color(state, "#11", str(choice[1]))
        payload = choice[2:]
        is_parcel = kind == "PARCELLE_COULEUR"
    else:
        owner = _return_one_defender_from_tile(state, "#11")
        payload = choice[1:]
        is_parcel = kind == "PARCELLE"
    if owner is not None:
        state.record_tile_activation("#11")
        if is_parcel:
            rs, pr = int(payload[0]), int(payload[1])
            p = state.rayons[rs].parcel(pr)
            p.defenseurs.append(owner)
            p.defenseurs.sort(key=lambda s: _ur(state, s))
            _j_card(state, "#11", "ARA_DEPLOY_FORET", col=0, detail=f"owner={owner};secteur={rs};parcelle={pr}")
        else:
            rid = str(payload[0])
            rts = state.tiles[rid]
            rts.occupants.append(owner)
            rts.occupants.sort(key=lambda s: _ur(state, s))
            if rts.tambour and len(rts.occupants) >= 2:
                rts.tambour = False
                state.tambour_en_reserve = True
                _j_card(state, "#11", "RETOUR_TAMBOUR_RESERVE", col=0, detail=f"reve={rid}")
            _j_card(state, "#11", "ARA_DEPLOY_REVE", col=0, detail=f"owner={owner};reve={rid}")
    if not state.tiles["#11"].occupants:
        _finish_effect(state)


def _ibijau_swap_options(state: GameState, tile_id: str) -> list[Action]:
    """Paires non ordonnées dédoublonnées de 2 jetons sur cases différentes, >= 1 sur ce lien."""
    lien_set = set(_lien_seats_sorted(state, tile_id))
    all_on_track = _table_machines_on_track(state)
    opts: list[Action] = []
    n = len(all_on_track)
    for i in range(n):
        ms1, mt1, c1 = all_on_track[i]
        for j in range(i + 1, n):
            ms2, mt2, c2 = all_on_track[j]
            if c1 == c2:
                continue
            if ms1 not in lien_set and ms2 not in lien_set:
                continue
            opts.append(("ECHANGER_JETONS", ms1, mt1, ms2, mt2))
    return opts


def _eff_ouverture_12(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#12 L'Ibijau (C.2A, 0 place) : échange facultatif de case entre 2 jetons Machine."""
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    s_opts = _ibijau_swap_options(state, tile_id)
    if not s_opts:
        return None
    opts: list[Action] = [("PASSER",), *s_opts]
    return _opt_req(
        state, tile_id, "CAND_12_ECHANGER", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="IBIJAU_ECHANGE"
    )


def _apply_12_echanger(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ms1, mt1, ms2, mt2 = int(choice[1]), str(choice[2]), int(choice[3]), str(choice[4])
    m1 = state.rayons[ms1].machine(mt1)
    m2 = state.rayons[ms2].machine(mt2)
    c1, c2 = m1.track_col, m2.track_col
    m1.track_col, m2.track_col = c2, c1
    jid1 = _jeton_id(state, ms1, mt1)
    jid2 = _jeton_id(state, ms2, mt2)
    s_p = _decideur_seat(state, "#12")
    state.record_tile_activation("#12")
    _j_card(
        state,
        "#12",
        "IBIJAU_ECHANGE_JETONS",
        col=0,
        detail=(
            f"decideur_seat={s_p};jeton_1={jid1};col_avant_1={c1};col_apres_1={c2};"
            f"jeton_2={jid2};col_avant_2={c2};col_apres_2={c1}"
        ),
    )


def _eff_ouverture_13(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#13 Le Tamanoir (C.2A, 0 place) : 1 Insecte de ce lien -> Recul effectif d'1 machine de ce lien."""
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "INS":
        srcs = _lien_wooded_parcels(state, tile_id, with_insectes_min=1)
        if not srcs:
            _finish_effect(state)
            return None
        opts_i = tuple(("RETIRER_INSECTE", sr, sp) for sr, sp in srcs)
        return _opt_req(
            state, tile_id, "CAND_13_INS", opts_i, etape="3_OUVERTURE_ASSAUT", moment="TAMANOIR_INS"
        )
    ins_srcs = _lien_wooded_parcels(state, tile_id, with_insectes_min=1)
    if not ins_srcs:
        return None
    reculables = [
        (rs, mt)
        for rs, mt in _lien_machines_in_forest(state, tile_id)
        if compute_recul_dest(state.rayons[rs], state.rayons[rs].machine(mt).pos)
        != state.rayons[rs].machine(mt).pos
    ]
    if not reculables:
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, mt in reculables:
        opts.append(("RECULER", rs, mt))
    return _opt_req(
        state, tile_id, "CAND_13_MACH", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="TAMANOIR_RECUL"
    )


def _do_tamanoir_recul(state: GameState, sr: int, sp: int, ms: int, mt: str) -> None:
    state.rayons[sr].parcel(sp).insectes -= 1
    state.reserve_insectes += 1
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    old_pos = mach.pos
    mach.pos = compute_recul_dest(ray, mach.pos)
    c_str = _col_str(mach)
    jid = _jeton_id(state, ms, mt)
    s_p = _decideur_seat(state, "#13")
    state.record_tile_activation("#13")
    _j_card(
        state,
        "#13",
        "TAMANOIR_RECUL",
        col=0,
        detail=(
            f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
            f"pos_avant={old_pos};pos_apres={mach.pos};ins_secteur={sr};ins_parcelle={sp}"
        ),
    )


def _apply_13_mach(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ms, mt = int(choice[1]), str(choice[2])
    srcs = _lien_wooded_parcels(state, "#13", with_insectes_min=1)
    if len(srcs) == 1:
        _do_tamanoir_recul(state, srcs[0][0], srcs[0][1], ms, mt)
        return
    _cur(state).cand_effect_sub = ("INS", ms, mt)


def _apply_13_ins(state: GameState, req: DecisionRequest, choice: Any) -> None:
    cur = _cur(state)
    ms, mt = int(cur.cand_effect_sub[1]), str(cur.cand_effect_sub[2])
    sr, sp = int(choice[1]), int(choice[2])
    _do_tamanoir_recul(state, sr, sp, ms, mt)
    _finish_effect(state)


def _eff_ouverture_14(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    if remodelee(state.config, tile_id):
        # La mue : échanger les places d'un Piège et d'un Insecte posés sur deux parcelles différentes du lien
        pieges_m = _lien_wooded_parcels(state, tile_id, with_piege=True)
        insectes_m = _lien_wooded_parcels(state, tile_id, without_piege=True, with_insectes_min=1)
        if not pieges_m or not insectes_m:
            return None
        return _opt_req(
            state,
            tile_id,
            "CAND_14_MUE",
            (("PASSER",), *(("MUE", sr, sp, ir, ip) for sr, sp in pieges_m for ir, ip in insectes_m)),
            etape="3_OUVERTURE_ASSAUT",
            moment="TEJU_MUE",
        )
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


def _apply_14_mue(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] != "MUE":
        return
    sr, sp, ir, ip = (int(x) for x in choice[1:])
    avec_piege = state.rayons[sr].parcel(sp)
    avec_insecte = state.rayons[ir].parcel(ip)
    avec_piege.piege = False
    avec_piege.insectes += 1
    avec_insecte.insectes -= 1
    avec_insecte.piege = True
    state.record_tile_activation("#14")
    _j_card(
        state,
        "#14",
        "TEJU_MUE",
        col=0,
        detail=f"piege_secteur={sr};piege_parcelle={sp};insecte_secteur={ir};insecte_parcelle={ip}",
    )


def _apply_14_deploy(state: GameState, req: DecisionRequest, choice: Any) -> None:
    rs, pr = int(choice[1]), int(choice[2])
    n = _deploy_all_defenders_to_parcel(state, "#14", rs, pr)
    state.record_tile_activation("#14")
    _j_card(state, "#14", "TEJU_DEPLOY", col=0, detail=f"secteur={rs};parcelle={pr};nb={n}")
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
            col=0,
            detail=(
                f"piege_secteur={sr};piege_parcelle={sp};"
                f"dst_secteur={dr};dst_parcelle={dp};nb={actual}"
            ),
        )
    _finish_effect(state)


def _eff_ouverture_15(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#15 Le Colibri (Dossier 3, 0 place) : décale d'1 case à gauche 1 jeton Machine du lien pour poser 1 Insecte de réserve sur le lien."""
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    if state.config.is_tile_power_disabled("#15", etiquette="OUVERTURE"):
        return None
    if remodelee(state.config, "#15"):
        return _nectar(state, tile_id)
    if state.reserve_insectes < 1:
        return None
    machines = [
        (rs, mt, col)
        for rs, mt, col in _lien_machines_on_track(state, tile_id)
        if 2 <= col <= TRACK_LEN
    ]
    if not machines:
        return None
    parcels = _lien_wooded_parcels(state, tile_id)
    if not parcels:
        return None
    peuples = state.config.peuples
    opts: list[Action] = [("PASSER",)]
    for ms, mt, _col in machines:
        mp = peuples[ms]
        for dr, dp in parcels:
            opts.append(("COLIBRI_DECALER_POSER", mp, mt, peuples[dr], dp))
    return _opt_req(
        state,
        tile_id,
        "CAND_15_COLIBRI",
        tuple(opts),
        etape="3_OUVERTURE_ASSAUT",
        moment="COLIBRI_DECALER_POSER",
    )


def _nectar(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#15 remodelé, « Le nectar » : isoler une machine rapporte un Insecte, la grouper ou l'amener à un Rêve en coûte un."""
    cfg = state.config
    peuples = cfg.peuples
    fins = state.fins
    reves = _occupied_reve_cols(state)
    jetons = [(rs, mt, c) for rs, mt, c in _lien_machines_on_track(state, tile_id) if c >= 2]
    if not jetons:
        return None
    parcelles = _lien_wooded_parcels(state, tile_id)
    accueil = [
        (rs, pr)
        for rs, pr in parcelles
        if state.rayons[rs].parcel(pr).defenseurs
        or (fins is not None and fins.nb_jetons(rs, pr) > 0)
        or defenseur_de_la_carapace(cfg, state.protection, state.candidat_matamata_pos, rs, pr) is not None
    ]
    bourses = [(rs, pr) for rs, pr in parcelles if state.rayons[rs].parcel(pr).insectes >= 1]
    opts: list[Action] = [("PASSER",)]
    for ms, mt, col in jetons:
        libre = (col - 1) not in reves and not any(c == col - 1 for _r, _m, c in _table_machines_on_track(state))
        if libre and state.reserve_insectes >= 1:
            opts.extend(("NECTAR_GAGNER", peuples[ms], mt, peuples[rs], pr) for rs, pr in accueil)
        elif not libre:
            opts.extend(("NECTAR_PAYER", peuples[ms], mt, peuples[rs], pr) for rs, pr in bourses)
    if len(opts) == 1:
        return None
    return _opt_req(
        state, tile_id, "CAND_15_NECTAR", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="COLIBRI_NECTAR"
    )


def _apply_15_nectar(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ms = state.config.seat_of(str(choice[1]))
    mt = str(choice[2])
    rs = state.config.seat_of(str(choice[3]))
    pr = int(choice[4])
    assert ms is not None and rs is not None
    gain = 1 if choice[0] == "NECTAR_GAGNER" else -1
    mach = state.rayons[ms].machine(mt)
    c0 = mach.track_col
    mach.track_col = c0 - 1
    state.reserve_insectes -= gain
    state.rayons[rs].parcel(pr).insectes += gain
    state.record_tile_activation("#15")
    _j_card(
        state,
        "#15",
        str(choice[0]),
        col=0,
        detail=(
            f"jeton={_jeton_id(state, ms, mt)};decideur_seat={_decideur_seat(state, '#15')};col_avant={c0};"
            f"col_apres={c0 - 1};pos_avant={mach.pos};pos_apres={mach.pos};dst_secteur={rs};dst_parcelle={pr};nb={gain}"
        ),
    )


def _apply_15_colibri(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    ms = state.config.seat_of(str(choice[1]))
    mt = str(choice[2])
    dr = state.config.seat_of(str(choice[3]))
    dp = int(choice[4])
    assert ms is not None and dr is not None
    mach = state.rayons[ms].machine(mt)
    c0 = mach.track_col
    assert 2 <= c0 <= TRACK_LEN
    c1 = c0 - 1
    mach.track_col = c1
    state.reserve_insectes -= 1
    state.rayons[dr].parcel(dp).insectes += 1
    jid = _jeton_id(state, ms, mt)
    s_p = _decideur_seat(state, "#15")
    state.record_tile_activation("#15")
    _j_card(
        state,
        "#15",
        "COLIBRI_DECALER_POSER",
        col=0,
        detail=(
            f"jeton={jid};decideur_seat={s_p};col_avant={c0};col_apres={c1};"
            f"pos_avant={mach.pos};pos_apres={mach.pos};delta=-1;"
            f"dst_secteur={dr};dst_parcelle={dp};nb=1"
        ),
    )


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
    state.record_tile_activation(tile_id)
    _j_card(state, tile_id, "PONTE_NID", col=0, detail=f"secteur={nr};parcelle={np}")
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
        state.record_tile_activation("#18")
        _j_card(state, "#18", "GUEPIER_PONTE_LIBRE", col=0, detail=f"secteur={rs};parcelle={pr}")


def _eff_ouverture_17(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    nr, np = ts.nid_pos
    if state.rayons[nr].parcel(np).insectes < 2:
        return None
    # C.3A : 1 jeton Machine de la table
    targets = _avec_pion_oubli(state, _table_machines_on_track(state))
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
    state.record_tile_activation("#17")
    mach = state.rayons[ms].machine(mt)
    dst_p = state.rayons[ms].parcel(mach.pos)
    if dst_p.est_boisee:
        old_parcel = state.rayons[old_r].parcel(old_p)
        if "#17" in old_parcel.nids:
            old_parcel.nids.remove("#17")
        _add_nid_to_parcel(state, ms, mach.pos, "#17")
        ts.nid_pos = (ms, mach.pos)
        jid = _jeton_id(state, ms, mt)
        s_p = _decideur_seat(state, "#17")
        _j_card(
            state,
            "#17",
            "BIVOUAC_DEPLACE_NID",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};"
                f"secteur_avant={old_r};parcelle_avant={old_p};"
                f"secteur_apres={ms};parcelle_apres={mach.pos}"
            ),
        )


def _eff_ouverture_19(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    nr, np = ts.nid_pos
    miel = remodelee(state.config, tile_id)  # Le prix du miel : 2 Insectes, sans exiger une machine seule
    if state.rayons[nr].parcel(np).insectes < (2 if miel else 1):
        return None
    targets = _avec_pion_oubli(state, _lien_machines_on_track(state, tile_id, alone_only=not miel))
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
    prix = 2 if remodelee(state.config, "#19") else 1
    state.rayons[nr].parcel(np).insectes -= prix
    state.reserve_insectes += prix
    state.record_tile_activation("#19")
    _forget_machine_by_card(state, "#19", int(choice[1]), str(choice[2]))


def _eff_ouverture_20(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or ts.nid_pos is None:
        return None
    nr, np = ts.nid_pos
    n_ins = state.rayons[nr].parcel(np).insectes
    opts: list[Action] = [("PASSER",)]
    if n_ins >= 1:
        for rs, mt, _ in _avec_pion_oubli(state, _lien_machines_on_track(state, tile_id, has_anneau=True)):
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
        state.record_tile_activation("#20")
        if remodelee(state.config, "#20"):
            # La récolte des Anneaux : l'Oubli consomme aussi l'Anneau de la machine
            state.rayons[int(choice[1])].machine(str(choice[2])).anneaux -= 1
            state.reserve_anneaux += 1
        _forget_machine_by_card(state, "#20", int(choice[1]), str(choice[2]))
    elif choice[0] == "POSER_ANNEAU":
        ms, mt = int(choice[1]), str(choice[2])
        state.rayons[nr].parcel(np).insectes -= 2
        state.reserve_insectes += 2
        mach = state.rayons[ms].machine(mt)
        mach.anneaux += 1
        state.reserve_anneaux -= 1
        c_str = _col_str(mach)
        jid = _jeton_id(state, ms, mt)
        s_p = _decideur_seat(state, "#20")
        state.record_tile_activation("#20")
        _j_card(
            state,
            "#20",
            "JARDINS_POSE_ANNEAU",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
                f"pos_avant={mach.pos};pos_apres={mach.pos}"
            ),
        )


# =====================================================================
# RÊVES #21..#30
# =====================================================================


def _eff_ouverture_21(state: GameState, tile_id: str) -> DecisionRequest | None:
    """#21 La Guerrière (C.1B + C.3A) : ralliement sans plafond, déploiement groupé sur la table."""
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    if cur.cand_effect_sub == ("SURPLUS_21",):
        from engine.candidat import skim_tile_or_request

        req_s = skim_tile_or_request(state, tile_id)
        if req_s is None:
            _finish_effect(state)
            return None
        return req_s
    if not ts.occupants:
        return None
    parcels = _table_wooded_parcels(state)
    if not parcels:
        if len(ts.occupants) > 2:
            cur.cand_effect_sub = ("SURPLUS_21",)
            from engine.candidat import skim_tile_or_request

            req_s = skim_tile_or_request(state, tile_id)
            if req_s is None:
                _finish_effect(state)
            return req_s
        return None
    opts: list[Action] = [("PASSER",)]
    for rs, pr in parcels:
        opts.append(("DEPLOYER_GROUPE", rs, pr))
    return _opt_req(
        state, tile_id, "CAND_21_GUERRIERE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="GUERRIERE_DEPLOY"
    )


def _apply_21_guerriere(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "DEPLOYER_GROUPE":
        rs, pr = int(choice[1]), int(choice[2])
        n = _deploy_all_defenders_to_parcel(state, "#21", rs, pr)
        state.record_tile_activation("#21")
        _j_card(state, "#21", "GUERRIERE_DEPLOY", col=0, detail=f"secteur={rs};parcelle={pr};nb={n}")
        return
    if choice[0] == "PASSER" and len(state.tiles["#21"].occupants) > 2:
        _cur(state).cand_effect_sub = ("SURPLUS_21",)


def _eff_ouverture_22(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    dsts = _lien_wooded_parcels(state, tile_id, without_piege=True)
    barricade = remodelee(state.config, tile_id)
    if not dsts and not barricade:
        return None
    opts: list[Action] = [("PASSER",)]
    if barricade:
        opts.extend(("RETIRER", sr, sp) for sr, sp in _lien_wooded_parcels(state, tile_id, with_piege=True))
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
    essai = essai_de(state)
    if choice[0] != "PASSER" and essai is not None and remodelee(state.config, "#22"):
        essai.reves_muets = (*essai.reves_muets, "#22")  # la barricade : ce Rêve n'Oublie pas ce tour
    if choice[0] == "RETIRER":
        sr, sp = int(choice[1]), int(choice[2])
        state.rayons[sr].parcel(sp).piege = False
        state.reserve_pieges += 1
        state.record_tile_activation("#22")
        _j_card(state, "#22", "ACTIVISTE_PIEGE_RETIRE", col=0, detail=f"src_secteur={sr};src_parcelle={sp}")
    elif choice[0] == "RESERVE":
        dr, dp = int(choice[1]), int(choice[2])
        state.reserve_pieges -= 1
        state.rayons[dr].parcel(dp).piege = True
        state.record_tile_activation("#22")
        _j_card(state, "#22", "ACTIVISTE_PIEGE_RESERVE", col=0, detail=f"dst_secteur={dr};dst_parcelle={dp}")
    elif choice[0] == "DEPLACER":
        sr, sp, dr, dp = int(choice[1]), int(choice[2]), int(choice[3]), int(choice[4])
        state.rayons[sr].parcel(sp).piege = False
        state.rayons[dr].parcel(dp).piege = True
        state.record_tile_activation("#22")
        _j_card(
            state,
            "#22",
            "ACTIVISTE_PIEGE_DEPLACER",
            col=0,
            detail=f"src_secteur={sr};src_parcelle={sp};dst_secteur={dr};dst_parcelle={dp}",
        )


def _eff_ouverture_23(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF:
        return None
    cur = _cur(state)
    sub = cur.cand_effect_sub
    if sub and sub[0] == "VIA_23":
        btid = str(sub[1])
        if btid == "#01":
            parcels_01 = _lien_wooded_parcels(state, "#01")
            if not parcels_01:
                _finish_effect(state)
                return None
            opts_01 = tuple(("PARCELLE", rs, pr) for rs, pr in parcels_01)
            return _opt_req(
                state, "#01", "CAND_01_VIA_23", opts_01, etape="3_OUVERTURE_ASSAUT", moment="CHEFFE_CAIMAN"
            )
        if btid == "#10":
            parcels_10 = _lien_wooded_parcels(state, "#10")
            if not parcels_10:
                _finish_effect(state)
                return None
            opts_10 = tuple(("PARCELLE", rs, pr) for rs, pr in parcels_10)
            return _opt_req(
                state, "#10", "CAND_10_VIA_23", opts_10, etape="3_OUVERTURE_ASSAUT", moment="CHEFFE_MATAMATA"
            )
        if btid.startswith("#") and CATALOG_30_TILES[btid].famille == FAMILLE_NID:
            parcels = _lien_wooded_parcels(state, btid)
            if not parcels:
                _finish_effect(state)
                return None
            opts_n = tuple(("PARCELLE", rs, pr) for rs, pr in parcels)
            return _opt_req(
                state, btid, "CAND_NID_VIA_23", opts_n, etape="3_OUVERTURE_ASSAUT", moment="CHEFFE_NID"
            )
        _finish_effect(state)
        return None

    if len(ts.occupants) + (1 if ts.tambour else 0) != 2:
        return None
    # C.3A : toute Tuile À construire de la table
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
        cands.append(tid_c)
    if not cands:
        return None
    cands.sort(key=lambda t: int(t[1:]))
    opts: list[Action] = [("PASSER",)]
    for t_c in cands:
        opts.append(("METTRE_EN_JEU", t_c))
    return _opt_req(
        state, tile_id, "CAND_23_CHEFFE", tuple(opts), etape="3_OUVERTURE_ASSAUT", moment="CHEFFE_BATIR"
    )


def _apply_23_cheffe(state: GameState, req: DecisionRequest, choice: Any) -> None:
    if choice[0] == "PASSER":
        return
    btid = str(choice[1])
    bts = state.tiles[btid]
    fam = CATALOG_30_TILES[btid].famille
    rendus = sorted(bts.occupants, key=lambda s: _ur(state, s))
    rendus_str = ",".join(str(s) for s in rendus)
    cheffe_detail = (
        f"tile={btid};mode=CHEFFE_23;decideur_seat={req.seat};"
        f"batisseurs_rendus_seats={rendus_str}"
    )
    if fam == FAMILLE_REVE:
        occ_cols = _occupied_reve_cols(state)
        col_r = next((c for c in range(TRACK_LEN, 0, -1) if c not in occ_cols), None)
        if col_r is not None:
            bts.status = STATUS_ACTIF
            bts.reve_col = col_r
            _return_builders_local(state, btid)
            if not state._fast_sim and state.config.track_metrics:
                state.record_tile_built(btid)
            state.record_tile_activation("#23")
            _j_card(state, "#23", "CHEFFE_BATIT_REVE", col=0, detail=f"tile={btid};reve_col={col_r}")
            if state.fact_journal is not None and not state._fast_sim:
                state.fact_journal.record_construction(btid, tour=state.tour, mode="CHEFFE_23")
                state.fact_journal.record_operation(
                    tour=state.tour,
                    etape=state.etape,
                    col=0,
                    porteur="P1_COEUR",
                    source="CONSTRUCTION",
                    categorie_geste="rangement_arbitre",
                    action="ENTREE_EN_JEU_CONSTRUCTION",
                    detail=cheffe_detail,
                )
        return
    if fam == FAMILLE_NID:
        parcels = _lien_wooded_parcels(state, btid)
        if not parcels:
            return
        bts.status = STATUS_ACTIF
        _return_builders_local(state, btid)
        if not state._fast_sim and state.config.track_metrics:
            state.record_tile_built(btid)
        state.record_tile_activation("#23")
        _j_card(state, "#23", "CHEFFE_BATIT_NID", col=0, detail=f"tile={btid}")
        if state.fact_journal is not None and not state._fast_sim:
            state.fact_journal.record_construction(btid, tour=state.tour, mode="CHEFFE_23")
            state.fact_journal.record_operation(
                tour=state.tour,
                etape=state.etape,
                col=0,
                porteur="P1_COEUR",
                source="CONSTRUCTION",
                categorie_geste="rangement_arbitre",
                action="ENTREE_EN_JEU_CONSTRUCTION",
                detail=cheffe_detail,
            )
        _cur(state).cand_effect_sub = ("VIA_23", btid)
        return
    # Gardien
    bts.status = STATUS_ACTIF
    _return_builders_local(state, btid)
    if not state._fast_sim and state.config.track_metrics:
        state.record_tile_built(btid)
    state.record_tile_activation("#23")
    _j_card(state, "#23", "CHEFFE_BATIT_GARDIEN", col=0, detail=f"tile={btid}")
    if state.fact_journal is not None and not state._fast_sim:
        state.fact_journal.record_construction(btid, tour=state.tour, mode="CHEFFE_23")
        state.fact_journal.record_operation(
            tour=state.tour,
            etape=state.etape,
            col=0,
            porteur="P1_COEUR",
            source="CONSTRUCTION",
            categorie_geste="rangement_arbitre",
            action="ENTREE_EN_JEU_CONSTRUCTION",
            detail=cheffe_detail,
        )
    if btid in ("#01", "#10") and not state.config.is_tile_power_disabled(
        btid, etiquette="CLOTURE"
    ):
        _cur(state).cand_effect_sub = ("VIA_23", btid)


def _apply_23_nid(state: GameState, req: DecisionRequest, choice: Any) -> None:
    btid = req.tile_id
    rs, pr = int(choice[1]), int(choice[2])
    bts = state.tiles[btid]
    bts.nid_pos = (rs, pr)
    _add_nid_to_parcel(state, rs, pr, btid)
    _j_card(state, btid, "CHEFFE_PLACE_NID", col=0, detail=f"secteur={rs};parcelle={pr}")
    _finish_effect(state)


def _eff_ouverture_24(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status != STATUS_ACTIF or not ts.occupants:
        return None
    # C.3A : 1 jeton Machine d'une autre case de la table
    targets = _table_machines_on_track(state, exclude_col=ts.reve_col)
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
        jid = _jeton_id(state, ms, mt)
        s_p = _decideur_seat(state, "#24")
        state.record_tile_activation("#24")
        _j_card(
            state,
            "#24",
            "CHAMANE_DEPLACE_JETON",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};col_avant={old_col};col_apres={ts.reve_col};"
                f"pos_avant={mach.pos};pos_apres={mach.pos}"
            ),
        )


def _eff_decompte_25(state: GameState, tile_id: str) -> DecisionRequest | None:
    ts = state.tiles.get(tile_id)
    if ts is None or ts.status not in (STATUS_ACTIF, STATUS_EN_REPOUSSE):
        return None
    # C.3A : +1 Repousse par Insecte de la table encore en forêt
    bonus = 0
    for rs in state.config.universal_seats:
        for p in state.rayons[rs].parcelles:
            bonus += p.insectes
    if bonus > 0:
        state.candidat_decompte_bonus += bonus
        state.record_tile_activation(tile_id)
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
    # C.2-Socle §6 : uniquement machines avec jeton sur une case dont la Tactique a avance > 0
    targets = _lien_machines_in_forest(
        state, tile_id, on_track_avance_gt0=True, exclude=excl
    )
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
    mach = state.rayons[ms].machine(mt)
    c_str = _col_str(mach)
    jid = _jeton_id(state, ms, mt)
    s_p = _decideur_seat(state, "#26")
    state.candidat_machine_flags.setdefault((ms, mt), set()).add("PAS_INVERSES")
    state.record_tile_activation("#26")
    _j_card(
        state,
        "#26",
        "PAS_INVERSES_MARQUE",
        col=0,
        detail=(
            f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
            f"pos_avant={mach.pos};pos_apres={mach.pos}"
        ),
    )
    cur = _cur(state)
    rem = int(cur.cand_effect_sub[1]) - 1
    excl = set(cur.cand_effect_sub[2]) | {(ms, mt)}
    if rem <= 0 or not _lien_machines_in_forest(
        state, "#26", on_track_avance_gt0=True, exclude=excl
    ):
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
    s_p = _decideur_seat(state, "#27")
    if choice[0] == "PIEGE_VERS_ANNEAU":
        sr, sp, ms, mt = int(choice[1]), int(choice[2]), int(choice[3]), str(choice[4])
        state.rayons[sr].parcel(sp).piege = False
        state.reserve_pieges += 1
        state.reserve_anneaux -= 1
        mach = state.rayons[ms].machine(mt)
        mach.anneaux += 1
        c_str = _col_str(mach)
        jid = _jeton_id(state, ms, mt)
        state.record_tile_activation("#27")
        _j_card(
            state,
            "#27",
            "ECHANGE_PIEGE_VERS_ANNEAU",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
                f"pos_avant={mach.pos};pos_apres={mach.pos};piege_secteur={sr};piege_parcelle={sp}"
            ),
        )
    elif choice[0] == "ANNEAU_VERS_PIEGE":
        ms, mt, dr, dp = int(choice[1]), str(choice[2]), int(choice[3]), int(choice[4])
        mach = state.rayons[ms].machine(mt)
        mach.anneaux -= 1
        state.reserve_anneaux += 1
        state.reserve_pieges -= 1
        state.rayons[dr].parcel(dp).piege = True
        c_str = _col_str(mach)
        jid = _jeton_id(state, ms, mt)
        state.record_tile_activation("#27")
        _j_card(
            state,
            "#27",
            "ECHANGE_ANNEAU_VERS_PIEGE",
            col=0,
            detail=(
                f"jeton={jid};decideur_seat={s_p};col_avant={c_str};col_apres={c_str};"
                f"pos_avant={mach.pos};pos_apres={mach.pos};piege_secteur={dr};piege_parcelle={dp}"
            ),
        )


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
        s_p = _decideur_seat(state, "#28")
        state.record_tile_activation("#28")
        _j_card(
            state,
            "#28",
            "SIFFLEUR_GLISSE",
            col=0,
            detail=f"decideur_seat={s_p};col_avant={old};col_apres={dest}",
        )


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
    register_card_effect(ETIQ_CLOTURE, "#07", _eff_cloture_07)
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
    register_effect_applier("CAND_01_VIA_23", _apply_01_poser)
    register_effect_applier("CAND_02_ENTRER_SAC", _apply_02_entrer_sac)
    register_effect_applier("CAND_02_OUBLI", _apply_02_oubli)
    register_effect_applier("CAND_03_DEPLOY", _apply_03_deploy)
    register_effect_applier("CAND_03_DUEL", _apply_03_duel)
    register_effect_applier("CAND_04_OUBLI", _apply_04_oubli)
    register_effect_applier("CAND_04_PIQUE", _apply_04_pique)
    register_effect_applier("CAND_05_SHIFT", _apply_05_shift)
    register_effect_applier("CAND_07_COUCHER", _apply_07_coucher)
    register_effect_applier("CAND_05_DEPLOY", _apply_05_deploy)
    register_effect_applier("CAND_06_RECUL", _apply_06_recul)
    register_effect_applier("CAND_06_DEPLOY", _apply_06_deploy)
    register_effect_applier("CAND_08_ANNEAU", _apply_08_anneau)
    register_effect_applier("CAND_09_ANACONDA", _apply_09_anaconda)
    register_effect_applier("CAND_10_POSER", _apply_10_poser)
    register_effect_applier("CAND_10_VIA_23", _apply_10_poser)
    register_effect_applier("CAND_11_DEPLOY", _apply_11_deploy)
    register_effect_applier("CAND_12_ECHANGER", _apply_12_echanger)
    register_effect_applier("CAND_13_MACH", _apply_13_mach)
    register_effect_applier("CAND_13_INS", _apply_13_ins)
    register_effect_applier("CAND_14_DEPLOY", _apply_14_deploy)
    register_effect_applier("CAND_14_PIEGE", _apply_14_piege)
    register_effect_applier("CAND_14_MUE", _apply_14_mue)
    register_effect_applier("CAND_15_NECTAR", _apply_15_nectar)
    register_effect_applier("CAND_15_COLIBRI", _apply_15_colibri)
    register_effect_applier("CAND_17_BIVOUAC", _apply_17_bivouac)
    register_effect_applier("CAND_18_PONTE", _apply_18_ponte)
    register_effect_applier("CAND_19_RUCHE", _apply_19_ruche)
    register_effect_applier("CAND_20_JARDINS", _apply_20_jardins)
    register_effect_applier("CAND_21_GUERRIERE", _apply_21_guerriere)
    register_effect_applier("CAND_22_ACTIVISTE", _apply_22_activiste)
    register_effect_applier("CAND_23_CHEFFE", _apply_23_cheffe)
    register_effect_applier("CAND_NID_VIA_23", _apply_23_nid)
    register_effect_applier("CAND_24_CHAMANE", _apply_24_chamane)
    register_effect_applier("CAND_26_INVERSER", _apply_26_inverser)
    register_effect_applier("CAND_27_MERE", _apply_27_mere)
    register_effect_applier("CAND_28_SIFFLEUR", _apply_28_siffleur)

    _INSTALLED = True
