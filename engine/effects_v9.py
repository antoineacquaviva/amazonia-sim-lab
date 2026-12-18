"""Implémentation modulaire des 74 profils candidats V9.3ter et de apply_tile_option."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from engine.assises import (
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    SYNERGY_META,
    TRIG_FURTIVITE,
    TRIG_PARADE,
)
from engine.regles import (
    cases_eclosion,
    est_verrouillee_m1a,
    lire_effets_continus,
    max_pas_recul,
    peut_machine_reculer,
)
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_TILE_G1,
    CARD_TILE_G8,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    TRACK_LEN,
    CoreState,
    PlayerObs,
    is_saboteur_card,
    machine_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
)
from engine.tiles import (
    WINDOW_GARDIEN,
    WINDOW_NID_ECLOSION,
    WINDOW_REVE_ETOUFFE,
    WINDOW_REVE_GLISSE,
    TileContext,
    TileEffectDef,
    dispatch_tile_window,
    register_tile_effect,
    resolve_tile_choice,
)

if TYPE_CHECKING:
    from engine.core import CoreAgent

# Liste blanche stricte des effets ponctuels d'activation / de resolution
# copiables par G11:A (Ara Cameleon), sans boucle ni deplacement de tuile.
G11_COPYABLE_EFFECTS: frozenset[str] = frozenset(
    {
        "ETALON",
        "G1_A_DETTE_DE_SANG",
        "G2_A_MACHOIRE_EAUX_NOIRES",
        "G2_B_TRAINE_JUSQU_A_L_ANTRE",
        "G3_A_DE_CIME_EN_CIME",
        "G3_B_LES_LONGS_BRAS",
        "G4_A_SERRE_DU_SECOND_DE",
        "G4_B_SERRES_GRANDS_ARBRES",
        "G4_C_LE_PIQUE",
        "G5_B_GUETTEUR_PLONGE_PIEGE_RESTE",
        "G6_A_LA_MENACE_ANNONCEE",
        "G6_B_LE_CRI_QUI_DETOURNE",
        "G7_A_CUIRASSE",
        "G7_A_JARDINIER_DES_CENDRES",
        "G7_B_COUCHE_SUR_LA_SOUCHE",
        "G7_C_LE_SENTIER_DES_REVES",
        "G8_A_LA_FORCE_EN_TROP",
        "G9_A_L_ETREINTE_LENTE",
        "G9_B_SERPENT_SOUS_LE_SONGE",
        "G10_A_ANNEAU_SOUS_LES_FEUILLES",
        "G11_B_LA_VOIX_DU_PATRON",
        "G11_C_VOLEE_VERS_LES_SONGES",
        "G12_B_L_OEIL_ENTROUVERT",
        "G12_C_COMPLAINTE_LUNE_PALE",
        "G13_A_LOCAL",
        "G13_A_UN_COUP_DE_LANGUE",
        "G13_B_EVENTRER_LE_NID",
        "G14_A_FOUISSEUR_DE_GALERIES",
        "G14_B_NIDIFICATION_TERRIERS",
        "G15_A_LE_POLLEN",
        "R1_B_L_ESPRIT_EMPORTE",
        "R7_B_COLLIERS_D_EMPREINTES",
        "R9_B_CHASSE_CROISE",
        "R10_B_DES_LUCIOLES_DANS_LE_MOTEUR",
    }
)


def _ops(st: CoreState, count: int = 1, *, track: bool = True) -> None:
    if track and count > 0:
        st.metrics.add_ops(min(5, max(1, st.etape)), count)


def _ordered_frontier_rays(st: CoreState, sl: int) -> tuple[int, ...]:
    cfg = st.cfg
    r0, r1 = cfg.frontier_rays(sl)
    return tuple(
        sorted(dict.fromkeys((r0, r1)), key=lambda r: cfg.peuple_prio(cfg.peuples[r]))
    )


def _ordered_o_three_rays(st: CoreState) -> tuple[int, ...]:
    cfg = st.cfg
    so = cfg.seat_of("O")
    if so is None:
        return ()
    n = cfg.n_players
    return tuple(
        sorted(
            dict.fromkeys(((so - 1) % n, so, (so + 1) % n)),
            key=lambda r: cfg.peuple_prio(cfg.peuples[r]),
        )
    )


def _bandeau_of_gardien(st: CoreState, g_num: int) -> int:
    for ti, gl in enumerate(st.gardiens_by_trig):
        if g_num in gl:
            return ti + 1
    return 0


def _drain_pollen(st: CoreState, g_num: int, *, track: bool = True) -> None:
    p_cnt = st.gardien_pollen[g_num]
    if p_cnt > 0:
        st.gardien_pollen[g_num] = 0
        st.essaim_reserve += p_cnt
        _ops(st, p_cnt, track=track)


def _machine_hand_seat(st: CoreState, rm: int, mt: int) -> int | None:
    mc = machine_card_code(rm, mt)
    for s in st.cfg.ordered_seats():
        if st.hand_card[s] == mc:
            return s
    return None


def _has_ground_alt_for_slot(st: CoreState, sl: int) -> bool:
    for r in range(st.cfg.n_players):
        for pi in range(st.cfg.p_max):
            if st.ground_alt[r][pi] > 0 and st.ground_alt_host_slot[r][pi] == sl:
                return True
    return False


def _can_caiman_capture_95a(
    st: CoreState, rm: int, mt: int, *, allow_just_etouffed: bool
) -> bool:
    """Vérifie si G2:A peut capturer (rm, mt) en 9.5a."""
    if st.mach_retired[rm][mt] or (rm, mt) in st.caiman_prisoner_by_slot.values():
        return False
    if st.mach_col[rm][mt] > 0:
        return True
    sh = _machine_hand_seat(st, rm, mt)
    if sh is not None and (st.paravents_ouverts or st.hand_card_public[sh]):
        return True
    mc = machine_card_code(rm, mt)
    if mc in st.announced_card:
        return True
    return allow_just_etouffed and mc in st.bag


def _can_construct_slot_now(st: CoreState, sl: int) -> bool:
    cfg = st.cfg
    if st.slot_status[sl] != STATUS_A_CONSTRUIRE:
        return False
    tid = cfg.frontier_slots[sl]
    fam, gov, _ = SYNERGY_META[tid]
    if cfg.seat_of(gov) is None:
        return False
    if fam == FAMILLE_GARDIEN:
        return cfg.nb_animaux >= 1 and any(
            len(st.gardiens_by_trig[t - 1]) < 2 for t in cfg.allowed_triggers(tid)
        )
    if fam == FAMILLE_REVE:
        if (
            cfg.is_95a
            or cfg.tile_spec(tid).effect_kind == "R9_A_IL_SIFFLE_GARDIEN_REPOND"
        ):
            return any(c == 0 for c in st.reve_by_col)
        return st.reve_by_col[TRACK_LEN - 1] == 0
    if fam == FAMILLE_CROISSANCE:
        from engine.core import list_nid_parcels

        return bool(list_nid_parcels(st, sl))
    return False


def _laterally_reachable_rays(
    st: CoreState, r_start: int, p_rank: int
) -> tuple[int, ...]:
    n = st.cfg.n_players
    cfg = st.cfg
    reached: set[int] = set()
    for step in (-1, 1):
        cur = r_start
        for _ in range(n - 1):
            nxt = (cur + step) % n
            if nxt == r_start or not st.est_boisee(nxt, p_rank):
                break
            reached.add(nxt)
            cur = nxt
    return tuple(sorted(reached, key=lambda r: cfg.peuple_prio(cfg.peuples[r])))


def _unique_cell_tuples(
    cells_with_counts: Iterable[tuple[int, int, int]], k: int
) -> list[tuple[tuple[int, int], ...]]:
    pool: list[tuple[int, int]] = []
    for r, p, cnt in cells_with_counts:
        for _ in range(cnt):
            pool.append((r, p))
    if k <= 0 or len(pool) < k:
        return []
    seen: set[tuple[tuple[int, int], ...]] = set()
    out: list[tuple[tuple[int, int], ...]] = []
    # Enumerate subsets by indices in pool and deduplicate on sorted coordinate tuples
    n_pool = len(pool)

    def _rec(idx: int, cur: list[tuple[int, int]]) -> None:
        if len(cur) == k:
            tup = tuple(cur)
            if tup not in seen:
                seen.add(tup)
                out.append(tup)
            return
        if n_pool - idx < k - len(cur):
            return
        cur.append(pool[idx])
        _rec(idx + 1, cur)
        cur.pop()
        _rec(idx + 1, cur)

    _rec(0, [])
    return out


def apply_tile_option(
    st: CoreState,
    agent: CoreAgent,
    opt: tuple[Any, ...],
    *,
    track: bool = True,
) -> bool:
    """Applique directement une option retournee par resolve_tile_choice."""
    from engine.core import (
        _release_chamane_captive,
        check_and_trigger_mycelium_on_entry,
        construct_single_slot,
        verb_alterer,
        verb_demonter,
        verb_enraciner,
        verb_etouffer,
        verb_glisser,
        verb_glisser_saut,
        verb_pondre,
        verb_reculer,
    )

    if not opt:
        return False
    tag = opt[0]
    if tag == "PASSER":
        return True
    if tag == "RECULER":
        verb_reculer(st, agent, int(opt[1]), int(opt[2]), from_gardien=True, track=track)
        return True
    if tag == "PONDRE":
        verb_pondre(st, int(opt[1]), int(opt[2]), 1, track=track)
        return True
    if tag == "ETOUFFER":
        verb_etouffer(st, int(opt[1]), int(opt[2]), track=track)
        return True
    if tag == "ALTERER":
        verb_alterer(st, int(opt[1]), int(opt[2]), track=track)
        return True
    if tag == "RETOUR_G1_ACTIF":
        b_idx = int(opt[1])
        st.tile_in_bag_cycle.discard("G1")
        st.g1_last_bandeau = 0
        if 1 not in st.gardiens_by_trig[b_idx - 1]:
            st.gardiens_by_trig[b_idx - 1].append(1)
        _ops(st, 1, track=track)
        return True
    if tag == "RETOUR_G1_REPOUSSE":
        sl_g1 = int(opt[1])
        st.tile_in_bag_cycle.discard("G1")
        st.g1_last_bandeau = 0
        verb_enraciner(st, sl_g1, track=track)
        return True
    if tag == "MEMOIRE_AIEULE":
        new_mem = int(opt[1])
        if st.aieule_memory_reve != new_mem:
            sl_r2 = st.slot_of_tile("R2")
            if sl_r2 is not None and sl_r2 in st.captive_by_slot:
                crm, cmt = st.captive_by_slot.pop(sl_r2)
                _release_chamane_captive(st, crm, cmt, track=track)
            st.aieule_memory_reve = new_mem
            if track and new_mem > 0:
                st.metrics.record_tile_material("R2", st.tour)
            if (
                st.duel_on_reve == 2
                and st.effective_reve_effect(2) != "R3_A_ELLE_FAIT_FACE"
            ):
                st.duel_on_reve = 0
                _ops(st, 1, track=track)
        return True
    if tag == "R3B_DEPLOYER":
        dr_t, dp_t = int(opt[1]), int(opt[2])
        if len(opt) >= 5:
            sr, dr_i = int(opt[3]), int(opt[4])
            st.def_loc[sr][dr_i] = ("FORET", dr_t, dp_t)
            _ops(st, 1, track=track)
        else:
            for rn_c in (3, 2):
                defs = st.defenders_on_reve_tile(rn_c)
                if defs:
                    sr, dr_i = min(
                        defs,
                        key=lambda it: st.cfg.peuple_prio(st.cfg.peuples[it[0]]),
                    )
                    st.def_loc[sr][dr_i] = ("FORET", dr_t, dp_t)
                    _ops(st, 1, track=track)
                    break
        return True
    if tag == "GARDER_SOUCHE_TAPIR":
        return True
    if tag == "RELEVER_SOUCHE_TAPIR":
        d_i = int(opt[1])
        sm = st.cfg.seat_of("M")
        if sm is not None and st.def_loc[sm][d_i][0] == "SOUCHE_TAPIR":
            st.def_loc[sm][d_i] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)
        return True

    if tag == "G1A_ARME_DUEL":
        sl = int(opt[1])
        if not st.has_duel_deployed() and "M" in st.cfg.peuples:
            st.duel_guard_slot = sl
            _ops(st, 1, track=track)
        return True
    if tag in ("G1B_PLONGER", "G8B_PLONGER"):
        sl, orig_b = int(opt[1]), int(opt[2])
        tid = "G1" if tag == "G1B_PLONGER" else "G8"
        g_num = 1 if tid == "G1" else 8
        card_b = CARD_TILE_G1 if tid == "G1" else CARD_TILE_G8
        if g_num in st.gardiens_by_trig[orig_b - 1]:
            st.gardiens_by_trig[orig_b - 1].remove(g_num)
        _drain_pollen(st, g_num, track=track)
        if tid == "G1":
            st.g1_last_bandeau = orig_b
        st.tile_in_bag_cycle.add(tid)
        st.return_to_bag((card_b,))
        _ops(st, 1, track=track)
        _ = sl
        return True
    if tag == "G2A_CAPTURER":
        sl, rm, mt = int(opt[1]), int(opt[2]), int(opt[3])
        if sl in st.caiman_prisoner_by_slot:
            return True
        if st.cfg.is_95a:
            if (rm, mt) in st.caiman_prisoner_by_slot.values() or st.mach_retired[rm][
                mt
            ]:
                return True
            allow_je = bool(opt[4]) if len(opt) >= 5 else False
            mc = machine_card_code(rm, mt)
            captured = False
            if st.mach_col[rm][mt] > 0:
                if st.mach_trapped_anaconda[rm][mt] > 0:
                    st.r_trap_reserve += st.mach_trapped_anaconda[rm][mt]
                    st.mach_trapped_anaconda[rm][mt] = 0
                    st.anaconda_host_slot[rm][mt] = -1
                st.mach_col[rm][mt] = 0
                st.mach_g9_released[rm][mt] = False
                captured = True
            elif (sh := _machine_hand_seat(st, rm, mt)) is not None and (
                st.paravents_ouverts or st.hand_card_public[sh]
            ):
                st.hand_card[sh] = CARD_NONE
                st.hand_d1[sh] = 0
                st.hand_d2[sh] = 0
                st.hand_card_public[sh] = False
                captured = True
            elif mc in st.announced_card:
                for idx_a, c_a in enumerate(st.announced_card):
                    if c_a == mc:
                        st.announced_card[idx_a] = CARD_NONE
                        captured = True
                        break
            elif allow_je and mc in st.bag:
                st.bag.remove(mc)
                captured = True
            if captured:
                st.caiman_prisoner_by_slot[sl] = (rm, mt)
                _ops(st, 1, track=track)
            return True
        if st.mach_col[rm][mt] > 0:
            if st.mach_trapped_anaconda[rm][mt] > 0:
                st.r_trap_reserve += st.mach_trapped_anaconda[rm][mt]
                st.mach_trapped_anaconda[rm][mt] = 0
                st.anaconda_host_slot[rm][mt] = -1
            st.mach_col[rm][mt] = 0
            st.mach_g9_released[rm][mt] = False
            st.caiman_prisoner_by_slot[sl] = (rm, mt)
            _ops(st, 1, track=track)
        return True
    if tag == "G2B_TRAINE":
        rm, mt, dst_p = int(opt[1]), int(opt[2]), int(opt[3])
        if st.is_machine_in_forest(rm, mt):
            continus = lire_effets_continus(st)
            cur_p = st.mach_pos[rm][mt]
            if est_verrouillee_m1a(rm, cur_p, continus):
                if track:
                    st.metrics.record_tile_material("M1", st.tour)
                return True
            if (
                continus.m1_effect == "M1_A_LE_VERROU_D_ARGILE"
                and continus.m1_pos is not None
                and continus.m1_pos[0] == rm
                and dst_p < continus.m1_pos[1] < cur_p
            ):
                dst_p = continus.m1_pos[1]
                if track:
                    st.metrics.record_tile_material("M1", st.tour)
            if st.est_boisee_pour_machine(rm, dst_p):
                st.mach_pos[rm][mt] = dst_p
                _ops(st, 1, track=track)
        return True
    if tag == "G3A_VOLTIGER":
        sd, di, r_src, p_rank, r_dst = (
            int(opt[1]),
            int(opt[2]),
            int(opt[3]),
            int(opt[4]),
            int(opt[5]),
        )
        if st.def_loc[sd][di] == ("FORET", r_src, p_rank) and st.est_boisee(
            r_dst, p_rank
        ):
            st.def_loc[sd][di] = ("FORET", r_dst, p_rank)
            if st.duel_pos == (r_src, p_rank):
                st.duel_pos = (r_dst, p_rank)
            _ops(st, 1, track=track)
        return True
    if tag == "G3B_DUEL_PONT":
        sl, ra, rb, p_rank = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
        if (
            not st.has_duel_deployed()
            and st.est_boisee(ra, p_rank)
            and st.est_boisee(rb, p_rank)
        ):
            st.duel_bridged = (ra, rb, p_rank)
            st.duel_bridged_slot = sl
            _ops(st, 1, track=track)
        return True
    if tag == "G3C_REBONDIR":
        sl_oth, tid_oth, trig_b, tm_opt, orig_p, p_exc = (
            int(opt[1]),
            str(opt[2]),
            int(opt[3]),
            opt[4],
            int(opt[5]),
            int(opt[6]),
        )
        orig_trig = int(opt[7]) if len(opt) >= 8 else trig_b
        just_etouffed = bool(opt[8]) if len(opt) >= 9 else False
        r_gov_oth = st.cfg.seat_of(SYNERGY_META[tid_oth][1])
        assert r_gov_oth is not None
        if track:
            st.metrics.gardien_acts += 1
            st.metrics.gardien_acts_by_trig[trig_b - 1] += 1
        dispatch_tile_window(
            st,
            agent,
            TileContext(
                slot_idx=sl_oth,
                tile_id=tid_oth,
                gouverneur_seat=r_gov_oth,
                window=WINDOW_GARDIEN,
                trigger_code=orig_trig,
                trigger_machine=tm_opt,
                trigger_origin_parcel=orig_p,
                parade_excess=p_exc,
                is_rebound=True,
                just_etouffed=just_etouffed,
            ),
            track=track,
        )
        return True
    if tag == "G4A_DEPLACER":
        rm, mt, d_val = int(opt[1]), int(opt[2]), int(opt[3])
        if st.harpie_die > 0:
            st.harpie_die = 0
            _ops(st, 1, track=track)
        sh = _machine_hand_seat(st, rm, mt)
        if st.mach_col[rm][mt] > 0:
            if d_val < st.current_assaut_col:
                verb_etouffer(st, rm, mt, track=track)
            else:
                st.mach_col[rm][mt] = d_val
                _ops(st, 1, track=track)
        elif sh is not None:
            st.hand_d1[sh] = d_val
            _ops(st, 1, track=track)
        return True
    if tag == "G4B_COUCHER_ETOUFFER":
        rf, pf, rm, mt = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
        if st.arbres[rf][pf - 1] >= 1:
            st.arbres[rf][pf - 1] -= 1
            st.souches[rf][pf - 1] += 1
            _ops(st, 1, track=track)
            verb_etouffer(st, rm, mt, track=track)
        return True
    if tag == "G4C_PIQUER":
        so, di, rm, pm = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
        if st.def_loc[so][di][0] == "MAIN" and st.est_boisee(rm, pm):
            st.def_loc[so][di] = ("FORET", rm, pm)
            _ops(st, 1, track=track)
        return True
    if tag == "G5A_PLONGER":
        _sl, sd, di, rf, pf = (
            int(opt[1]),
            int(opt[2]),
            int(opt[3]),
            int(opt[4]),
            int(opt[5]),
        )
        if st.def_loc[sd][di][0] == "FRONTIERE" and st.est_boisee(rf, pf):
            st.def_loc[sd][di] = ("FORET", rf, pf)
            _ops(st, 1, track=track)
        return True
    if tag == "G5B_PIEGER":
        sd, di, dr, dp, sr, sp = (
            int(opt[1]),
            int(opt[2]),
            int(opt[3]),
            int(opt[4]),
            int(opt[5]),
            int(opt[6]),
        )
        if st.def_loc[sd][di] == ("FORET", dr, dp):
            st.def_loc[sd][di] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)
            if sr < 0 and st.r_trap_reserve > 0:
                if track and st.pieges[dr][dp - 1] >= 1:
                    st.metrics.traps_stacked += 1
                st.r_trap_reserve -= 1
                st.pieges[dr][dp - 1] += 1
                if track:
                    st.metrics.traps_laid += 1
                _ops(st, 1, track=track)
            elif sr >= 0 and st.pieges[sr][sp - 1] > 0:
                if track and st.pieges[dr][dp - 1] >= 1:
                    st.metrics.traps_stacked += 1
                st.pieges[sr][sp - 1] -= 1
                st.pieges[dr][dp - 1] += 1
                if track:
                    st.metrics.traps_laid += 1
                _ops(st, 1, track=track)
        return True
    if tag == "G6A_ANNONCER":
        target_s = int(opt[1])
        if st.announced_card[target_s] == CARD_NONE:
            card, boxed = st.draw_from_bag()
            _ops(st, boxed, track=track)
            if card != CARD_NONE:
                st.announced_card[target_s] = card
                if is_saboteur_card(card):
                    os_i, od_i = unpack_saboteur_card(card)
                    st.def_loc[os_i][od_i] = ("ANNONCE", target_s, 0)
                _ops(st, 1, track=track)
        return True
    if tag == "G6B_DETOURNER":
        rm, mt, dst_c = int(opt[1]), int(opt[2]), int(opt[3])
        if st.mach_col[rm][mt] > 0:
            st.mach_col[rm][mt] = dst_c
            _ops(st, 1, track=track)
        else:
            sh = _machine_hand_seat(st, rm, mt)
            if sh is not None:
                st.hand_d1[sh] = dst_c
                _ops(st, 1, track=track)
        return True
    if tag == "G7A_PRELEVER_SOUCHE":
        sl, rf, pf = int(opt[1]), int(opt[2]), int(opt[3])
        if (
            st.souches[rf][pf - 1] > st.protected_souches_count(rf, pf)
            and st.arbres[rf][pf - 1] + st.souches[rf][pf - 1] >= 2
        ):
            st.souches[rf][pf - 1] -= 1
            st.tapir_stumps_by_slot[sl] += 1
            _ops(st, 1, track=track)
        return True
    if tag == "G7A_CUIRASSE_POSER":
        rf, pf = int(opt[1]), int(opt[2])
        if (
            not st.has_duel_deployed()
            and "M" in st.cfg.peuples
            and st.souches[rf][pf - 1] >= 1
        ):
            st.duel_cuirasse_pos = (rf, pf)
            _ops(st, 1, track=track)
        return True
    if tag == "G7B_COUCHER_SOUCHE":
        sm, di, rf, pf = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
        if (
            st.def_loc[sm][di][0] == "MAIN"
            and st.souches[rf][pf - 1] > st.protected_souches_count(rf, pf)
        ):
            st.def_loc[sm][di] = ("SOUCHE_TAPIR", rf, pf)
            _ops(st, 1, track=track)
        return True
    if tag == "G7C_GLISSER_REVE":
        verb_glisser(st, int(opt[1]), track=track)
        return True
    if tag == "G9A_ETREINDRE":
        sl, rm, mt = int(opt[1]), int(opt[2]), int(opt[3])
        if st.r_trap_reserve > 0 and st.mach_trapped_anaconda[rm][mt] == 0:
            if st.mach_col[rm][mt] == 0:
                sh = _machine_hand_seat(st, rm, mt)
                if sh is not None and st.hand_d1[sh] > 0:
                    st.mach_col[rm][mt] = st.hand_d1[sh]
                    st.hand_card[sh] = CARD_NONE
                    st.hand_d1[sh] = st.hand_d2[sh] = 0
                    st.hand_card_public[sh] = False
                    _ops(st, 1, track=track)
            if st.mach_col[rm][mt] > 0:
                st.r_trap_reserve -= 1
                st.mach_trapped_anaconda[rm][mt] = 1
                st.mach_g9_released[rm][mt] = False
                st.anaconda_host_slot[rm][mt] = sl
                _ops(st, 1, track=track)
        return True
    if tag == "G9B_PIEGE_REVE":
        rn = int(opt[1])
        if st.r_trap_reserve > 0 and st.reve_can_accept_peuple(rn, "R"):
            st.r_trap_reserve -= 1
            st.reve_trap_defs[rn] += 1
            _ops(st, 1, track=track)
        return True
    if tag == "G10A_ANNEAU_SOL":
        sl, rf, pf = int(opt[1]), int(opt[2]), int(opt[3])
        if (
            st.alt_reserve > 0
            and not _has_ground_alt_for_slot(st, sl)
            and st.est_boisee(rf, pf)
        ):
            st.alt_reserve -= 1
            st.ground_alt[rf][pf - 1] += 1
            st.ground_alt_host_slot[rf][pf - 1] = sl
            _ops(st, 1, track=track)
        return True
    if tag == "G10B_POSER_FORET":
        sl, rf, pf = int(opt[1]), int(opt[2]), int(opt[3])
        if (
            st.matamata_pos is None
            and st.est_boisee(rf, pf)
            and not st.machines_on_cell(rf, pf)
        ):
            for gl in st.gardiens_by_trig:
                if 10 in gl:
                    gl.remove(10)
            _drain_pollen(st, 10, track=track)
            st.matamata_pos = (rf, pf)
            _ops(st, 1, track=track)
            _ = sl
        return True
    if tag == "G11A_COPIER":
        sl, gov_s, tid_t, win_t, trig_c, tm_opt, orig_p, p_exc = (
            int(opt[1]),
            int(opt[2]),
            str(opt[3]),
            str(opt[4]),
            int(opt[5]),
            opt[6],
            int(opt[7]),
            int(opt[8]),
        )
        just_etouffed = bool(opt[9]) if len(opt) >= 10 else False
        eff_tid = tid_t
        if tid_t == "R2" and st.effective_reve_effect(2) != "R2_A_LA_MEMOIRE_DES_SONGES":
            eff_tid = f"R{st.aieule_memory_reve}"
        dispatch_tile_window(
            st,
            agent,
            TileContext(
                slot_idx=sl,
                tile_id=eff_tid,
                gouverneur_seat=gov_s,
                window=win_t,
                trigger_code=trig_c,
                trigger_machine=tm_opt,
                trigger_origin_parcel=orig_p,
                parade_excess=p_exc,
                is_rebound=True,
                just_etouffed=just_etouffed,
            ),
            track=track,
        )
        return True
    if tag == "G11B_PLACER_PATRON":
        if not st.cfg.patron_in_game:
            return True
        dst_r = int(opt[1])
        if CARD_PATRON not in st.announced_card:
            if st.patron_ray is None and CARD_PATRON in st.bag:
                st.bag.remove(CARD_PATRON)
            st.patron_ray = dst_r
            _ops(st, 1, track=track)
        return True
    if tag == "G11C_ENVOL_REVE":
        sd, di, rn = int(opt[1]), int(opt[2]), int(opt[3])
        if st.def_loc[sd][di][0] == "FORET" and st.reve_can_accept_peuple(
            rn, st.cfg.peuples[sd]
        ):
            st.def_loc[sd][di] = ("REVE", rn, 0)
            _ops(st, 1, track=track)
        return True
    if tag == "G12A_CRI_UNI":
        sl, targets = int(opt[1]), tuple(opt[2])
        for rm, mt in targets:
            if st.alt_reserve <= 0:
                break
            verb_alterer(st, int(rm), int(mt), track=track)
        if st.slot_status[sl] == STATUS_ACTIVE:
            verb_enraciner(st, sl, track=track)
        return True
    if tag == "G12A_CRI_ABAT":
        sl, targets = int(opt[1]), tuple(opt[2])
        for rm, mt in targets:
            if st.alt_reserve <= 0:
                break
            verb_alterer(st, int(rm), int(mt), track=track)
        if st.slot_status[sl] == STATUS_ACTIVE:
            verb_enraciner(st, sl, track=track)
        return True
    if tag == "G12B_RECULER_SOUCHE":
        verb_reculer(st, agent, int(opt[1]), int(opt[2]), from_gardien=True, track=track)
        return True
    if tag == "G12C_GLISSER_SAUT":
        verb_glisser_saut(st, int(opt[1]), 1, track=track)
        return True
    if tag == "G13A_LANGUE":
        rm, mt, cells = int(opt[1]), int(opt[2]), tuple(opt[3])
        swallowed = 0
        for ri, pi in cells:
            if st.insectes[ri][pi - 1] > 0:
                st.insectes[ri][pi - 1] -= 1
                st.essaim_reserve += 1
                swallowed += 1
        _ops(st, swallowed, track=track)
        for _ in range(swallowed):
            verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)
        return True
    if tag == "G13A_LOCAL":
        _exec_g13a_local(st, agent, int(opt[1]), int(opt[2]), track=track)
        return True
    if tag == "G13B_EVENTRER":
        sl_m, nr, np = int(opt[1]), int(opt[2]), int(opt[3])
        if st.slot_status[sl_m] == STATUS_ACTIVE:
            verb_demonter(st, sl_m, track=track)
            if st.essaim_reserve > 0 and st.est_boisee(nr, np):
                verb_pondre(st, nr, np, st.essaim_reserve, track=track)
        return True
    if tag == "G14A_BUG_PISTE":
        sr, sp, col_c = int(opt[1]), int(opt[2]), int(opt[3])
        if sr < 0 and st.essaim_reserve > 0:
            st.essaim_reserve -= 1
            st.track_bug_teju[col_c - 1] += 1
            _ops(st, 1, track=track)
        elif sr >= 0 and st.insectes[sr][sp - 1] > 0:
            st.insectes[sr][sp - 1] -= 1
            st.track_bug_teju[col_c - 1] += 1
            _ops(st, 1, track=track)
        return True
    if tag == "G14B_PONDRE_MACH":
        rm, mt = int(opt[1]), int(opt[2])
        if st.is_machine_in_forest(rm, mt) and st.essaim_reserve > 0:
            verb_pondre(st, rm, st.mach_pos[rm][mt], 2, track=track)
        return True
    if tag == "G14C_COUVER":
        m_num = int(opt[1])
        if st.teju_under_nid == 0:
            for gl in st.gardiens_by_trig:
                if 14 in gl:
                    gl.remove(14)
            _drain_pollen(st, 14, track=track)
            st.teju_under_nid = m_num
            _ops(st, 1, track=track)
        return True
    if tag == "G15A_POLLEN":
        g_oth = int(opt[1])
        if st.essaim_reserve > 0 and _bandeau_of_gardien(st, g_oth) > 0:
            st.essaim_reserve -= 1
            st.gardien_pollen[g_oth] += 1
            _ops(st, 1, track=track)
        return True
    if tag == "G15B_PONDRE_VOL":
        verb_pondre(st, int(opt[1]), int(opt[2]), 1, track=track)
        return True
    if tag == "R1B_CAPTURER":
        sl, rm, mt = int(opt[1]), int(opt[2]), int(opt[3])
        if (
            sl not in st.captive_by_slot
            and st.is_machine_in_forest(rm, mt)
            and st.mach_alt[rm][mt] >= 1
        ):
            st.mach_pos[rm][mt] = 0
            st.captive_by_slot[sl] = (rm, mt)
            _ops(st, 1, track=track)
        return True
    if tag == "R5B_BATIR":
        sl_t, b_seats = int(opt[1]), set(opt[2])
        construct_single_slot(st, agent, sl_t, b_seats, track=track)
        return True
    if tag == "R8B_MENAGE_PATRON":
        rn, dst_r = int(opt[1]), int(opt[2])
        if st.patron_ray is not None and st.reve_col(rn) is not None:
            if st.patron_ray != dst_r:
                st.patron_ray = dst_r
                _ops(st, 1, track=track)
            verb_glisser_saut(st, rn, 1, track=track)
        return True
    if tag == "R9A_POSER_CASE":
        rn, dst_col = int(opt[1]), int(opt[2])
        if 1 <= dst_col <= TRACK_LEN and st.reve_by_col[dst_col - 1] == 0:
            st.reve_by_col[dst_col - 1] = rn
            sl_r = st.slot_of_tile(f"R{rn}")
            if sl_r is not None and st.slot_status[sl_r] == STATUS_A_CONSTRUIRE:
                st.slot_status[sl_r] = STATUS_ACTIVE
            _ops(st, 1, track=track)
            check_and_trigger_mycelium_on_entry(st, rn, dst_col, track=track)
        return True
    if tag == "R9A_SONNER_GARDIEN":
        sl_g, tid_g, trig_b = int(opt[1]), str(opt[2]), int(opt[3])
        r_gov_g = st.cfg.seat_of(SYNERGY_META[tid_g][1])
        assert r_gov_g is not None
        if track:
            st.metrics.gardien_acts += 1
            st.metrics.gardien_acts_by_trig[trig_b - 1] += 1
        dispatch_tile_window(
            st,
            agent,
            TileContext(
                slot_idx=sl_g,
                tile_id=tid_g,
                gouverneur_seat=r_gov_g,
                window=WINDOW_GARDIEN,
                trigger_code=trig_b,
                trigger_machine=None,
                is_rebound=True,
            ),
            track=track,
        )
        return True
    if tag == "R9B_ECHANGER":
        rm = int(opt[1])
        if st.is_machine_in_forest(rm, 0) and st.is_machine_in_forest(rm, 1):
            st.mach_pos[rm][0], st.mach_pos[rm][1] = (
                st.mach_pos[rm][1],
                st.mach_pos[rm][0],
            )
            _ops(st, 2, track=track)
        return True
    if tag == "R10A_FEUX_FOLLETS":
        rn, cells = int(opt[1]), tuple(opt[2])
        rem = 0
        for ri, pi in cells:
            if st.insectes[ri][pi - 1] > 0:
                st.insectes[ri][pi - 1] -= 1
                st.essaim_reserve += 1
                rem += 1
        _ops(st, rem, track=track)
        if rem > 0:
            verb_glisser_saut(st, rn, rem, track=track)
        return True
    if tag == "M2B_MIGRER":
        nr, np, dr, dp = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
        if st.nids[nr][np - 1] == 2 and st.est_boisee(dr, dp) and st.nids[dr][dp - 1] == 0:
            st.nids[nr][np - 1] = 0
            st.nids[dr][dp - 1] = 2
            ins = st.insectes[nr][np - 1]
            if ins > 0:
                st.insectes[nr][np - 1] = 0
                st.insectes[dr][dp - 1] += ins
            _ops(st, 1 + ins, track=track)
        return True
    if tag == "M3B_CHARGER":
        nr, np = int(opt[1]), int(opt[2])
        verb_pondre(st, nr, np, 1, track=track)
        return True
    if tag == "M3B_TIRER":
        nr, np, dr, dp = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
        k = st.insectes[nr][np - 1]
        if k > 0 and st.est_boisee(dr, dp):
            st.insectes[nr][np - 1] = 0
            st.insectes[dr][dp - 1] += k
            _ops(st, k, track=track)
        return True
    if tag == "M4A_PONDRE_REVE":
        rn = int(opt[1])
        if st.essaim_reserve > 0 and st.reve_can_accept_peuple(rn, "I"):
            st.essaim_reserve -= 1
            st.reve_insect_defs[rn] += 1
            _ops(st, 1, track=track)
        return True
    if tag == "M5A_COUPER_PONDRE":
        nr, np, dst_p = int(opt[1]), int(opt[2]), int(opt[3])
        if st.arbres[nr][np - 1] >= 1 and st.essaim_reserve > 0 and st.est_boisee(nr, dst_p):
            st.arbres[nr][np - 1] -= 1
            st.souches[nr][np - 1] += 1
            verb_pondre(st, nr, dst_p, 1, track=track)
        return True
    if tag == "M5B_MYCELIUM":
        sr, sp, col_c = int(opt[1]), int(opt[2]), int(opt[3])
        if sr < 0 and st.essaim_reserve > 0:
            st.essaim_reserve -= 1
            st.track_mycelium[col_c - 1] += 1
            _ops(st, 1, track=track)
        elif sr >= 0 and st.insectes[sr][sp - 1] > 0:
            st.insectes[sr][sp - 1] -= 1
            st.track_mycelium[col_c - 1] += 1
            _ops(st, 1, track=track)
        return True
    return False


def _choose_and_apply(
    st: CoreState,
    agent: CoreAgent,
    ctx: TileContext,
    opts: list[tuple[Any, ...]],
    *,
    allow_pass: bool,
    track: bool,
) -> tuple[Any, ...] | None:
    if not opts:
        return None
    ch = resolve_tile_choice(
        st,
        agent,
        ctx.gouverneur_seat,
        ctx.tile_id,
        ctx.window,
        opts,
        allow_pass=allow_pass,
        track=track,
    )
    if ch is not None:
        apply_tile_option(st, agent, ch, track=track)
    return ch


# ---------------------------------------------------------------------------
# Gardiens G1..G15
# ---------------------------------------------------------------------------


def _h_g1a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.has_duel_deployed() or "M" not in st.cfg.peuples:
        return
    _choose_and_apply(
        st,
        agent,
        ctx,
        [("G1A_ARME_DUEL", ctx.slot_idx)],
        allow_pass=True,
        track=track,
    )


def _h_g1b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if (
        ctx.tile_id != "G1"
        or ctx.slot_idx != st.slot_of_tile("G1")
        or "G1" in st.tile_in_bag_cycle
    ):
        return
    orig_b = _bandeau_of_gardien(st, 1)
    if orig_b <= 0:
        return
    _choose_and_apply(
        st,
        agent,
        ctx,
        [("G1B_PLONGER", ctx.slot_idx, orig_b)],
        allow_pass=True,
        track=track,
    )


def _h_g2a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    sl = ctx.slot_idx
    if sl in st.caiman_prisoner_by_slot:
        return
    if st.cfg.is_95a:
        if ctx.trigger_machine is not None:
            rm, mt = ctx.trigger_machine
            cand = (
                [(rm, mt)]
                if _can_caiman_capture_95a(
                    st, rm, mt, allow_just_etouffed=ctx.just_etouffed
                )
                else []
            )
        else:
            rays = _ordered_frontier_rays(st, sl)
            cand = [
                (rm, mt)
                for rm in rays
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if _can_caiman_capture_95a(st, rm, mt, allow_just_etouffed=False)
            ]
        opts = [
            (
                "G2A_CAPTURER",
                sl,
                rm,
                mt,
                1 if (ctx.just_etouffed and ctx.trigger_machine == (rm, mt)) else 0,
            )
            for rm, mt in cand
        ]
        _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)
        return
    if ctx.trigger_machine is not None:
        rm, mt = ctx.trigger_machine
        cand = (
            [(rm, mt)]
            if (st.mach_col[rm][mt] > 0 and not st.mach_retired[rm][mt])
            else []
        )
    else:
        rays = _ordered_frontier_rays(st, sl)
        cand = [
            (rm, mt)
            for rm in rays
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.mach_col[rm][mt] > 0 and not st.mach_retired[rm][mt]
        ]
    opts = [("G2A_CAPTURER", sl, rm, mt) for rm, mt in cand]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g2b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.trigger_machine is not None:
        cand = [ctx.trigger_machine]
    else:
        rays = _ordered_frontier_rays(st, ctx.slot_idx)
        cand = [
            (rm, mt)
            for rm in rays
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        ]
    continus = lire_effets_continus(st)
    opts: list[tuple[Any, ...]] = []
    for rm, mt in cand:
        if not st.is_machine_in_forest(rm, mt):
            continue
        cur_p = st.mach_pos[rm][mt]
        dst = next(
            (
                p
                for p in range(cur_p - 1, 0, -1)
                if st.est_boisee_pour_machine(rm, p) and st.pieges[rm][p - 1] > 0
            ),
            None,
        )
        if dst is not None:
            if est_verrouillee_m1a(rm, cur_p, continus):
                if track:
                    st.metrics.record_tile_material("M1", st.tour)
                continue
            opts.append(("G2B_TRAINE", rm, mt, dst))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g3a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts: list[tuple[Any, ...]] = []
    for sd in st.cfg.ordered_seats():
        for di in (0, 1):
            loc = st.def_loc[sd][di]
            if loc[0] != "FORET":
                continue
            r_src, p_rank = int(loc[1]), int(loc[2])
            for r_dst in _laterally_reachable_rays(st, r_src, p_rank):
                opts.append(("G3A_VOLTIGER", sd, di, r_src, p_rank, r_dst))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g3b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.has_duel_deployed() or "M" not in st.cfg.peuples:
        return
    rays = _ordered_frontier_rays(st, ctx.slot_idx)
    if len(rays) < 2:
        return
    ra, rb = rays[0], rays[1]
    opts = [
        ("G3B_DUEL_PONT", ctx.slot_idx, ra, rb, p)
        for p in range(1, st.cfg.p_max + 1)
        if st.est_boisee(ra, p) and st.est_boisee(rb, p)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g3c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.is_rebound:
        return
    g_self = int(ctx.tile_id[1:]) if ctx.tile_id.startswith("G") else 0
    my_b = _bandeau_of_gardien(st, g_self)
    orig_trig = ctx.trigger_code if ctx.trigger_code > 0 else my_b
    opts: list[tuple[Any, ...]] = []
    seen_oth: list[tuple[str, int, int]] = []
    for ti in range(3):
        if ti + 1 == my_b:
            continue
        for g_oth in st.gardiens_by_trig[ti]:
            if g_oth == g_self:
                continue
            tid_oth = f"G{g_oth}"
            sl_oth = st.slot_of_tile(tid_oth)
            if sl_oth is None:
                continue
            ek = st.cfg.tile_spec(tid_oth).effect_kind
            if ek in ("G3_C_CRI_ALERTE_CANOPEE", "G11_A_VOIX_AUX_CENT_VISAGES"):
                continue
            seen_oth.append((tid_oth, sl_oth, ti + 1))
    seen_oth.sort(key=lambda item: item[0])
    for tid_oth, sl_oth, trig_b in seen_oth:
        opts.append(
            (
                "G3C_REBONDIR",
                sl_oth,
                tid_oth,
                trig_b,
                ctx.trigger_machine,
                ctx.trigger_origin_parcel,
                ctx.parade_excess,
                orig_trig,
                1 if ctx.just_etouffed else 0,
            )
        )
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g4a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    d_val = st.harpie_die
    if d_val <= 0:
        return
    opts: list[tuple[Any, ...]] = []
    for rm in st.cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.mach_retired[rm][mt] or st.mach_activated_this_turn[rm][mt]:
                continue
            on_track = st.mach_col[rm][mt] > 0 and (
                st.mach_col[rm][mt] != d_val or d_val < st.current_assaut_col
            )
            in_hand = (
                st.etape == 3
                and st.paravents_ouverts
                and (sh := _machine_hand_seat(st, rm, mt)) is not None
                and st.hand_d1[sh] != d_val
            )
            if on_track or in_hand:
                opts.append(("G4A_DEPLACER", rm, mt, d_val))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g4b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    rays = _ordered_frontier_rays(st, ctx.slot_idx)
    felled = [
        (rf, pf)
        for rf in rays
        for pf in range(1, st.cfg.p_max + 1)
        if st.arbres[rf][pf - 1] >= 1
    ]
    pend = [
        (rm, mt)
        for rm in rays
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if st.mach_col[rm][mt] > 0
        and not st.mach_retired[rm][mt]
        and not st.mach_activated_this_turn[rm][mt]
    ]
    opts = [
        ("G4B_COUCHER_ETOUFFER", rf, pf, rm, mt)
        for rf, pf in felled
        for rm, mt in pend
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g4c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    so = st.cfg.seat_of("O")
    if so is None:
        return
    di = next((i for i in (0, 1) if st.def_loc[so][i][0] == "MAIN"), None)
    if di is None:
        return
    opts = [
        ("G4C_PIQUER", so, di, rm, p)
        for rm in st.cfg.ordered_seats()
        for p in range(1, st.cfg.p_max + 1)
        if st.machines_on_cell(rm, p)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g5a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.tile_id != "G5" or ctx.slot_idx != st.slot_of_tile("G5"):
        return
    defs = st.defenders_on_frontier(ctx.slot_idx)
    if not defs:
        return
    sd, di = defs[0]
    rays = _ordered_frontier_rays(st, ctx.slot_idx)
    opts = [
        ("G5A_PLONGER", ctx.slot_idx, sd, di, rf, pf)
        for rf in rays
        for pf in range(1, st.cfg.p_max + 1)
        if st.est_boisee(rf, pf)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g5b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if "R" not in st.cfg.peuples:
        return
    defs: list[tuple[int, int, int, int]] = []
    for r in st.cfg.ordered_seats():
        for p in range(1, st.cfg.p_max + 1):
            if not st.est_boisee(r, p):
                continue
            for sd, di in st.defenders_on_cell(r, p):
                defs.append((sd, di, r, p))
    defs.sort(key=lambda it: (st.cfg.peuple_prio(st.cfg.peuples[it[0]]), it[1]))
    if not defs:
        return
    opts: list[tuple[Any, ...]] = []
    if st.r_trap_reserve > 0:
        for sd, di, dr, dp in defs:
            opts.append(("G5B_PIEGER", sd, di, dr, dp, -1, 0))
    srcs = [
        (sr, sp)
        for sr in st.cfg.ordered_seats()
        for sp in range(1, st.cfg.p_max + 1)
        if st.pieges[sr][sp - 1] > 0
    ]
    if srcs:
        for sd, di, dr, dp in defs:
            for sr, sp in srcs:
                if (sr, sp) != (dr, dp):
                    opts.append(("G5B_PIEGER", sd, di, dr, dp, sr, sp))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g6a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    has_drawable = any(
        not (1 <= c <= 12 and st.is_ray_empty(unpack_machine_card(c)[0]))
        for c in st.bag
    )
    if not has_drawable:
        return
    opts = [
        ("G6A_ANNONCER", s)
        for s in st.cfg.ordered_seats()
        if st.announced_card[s] == CARD_NONE
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g6b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts: list[tuple[Any, ...]] = []
    for rm in st.cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.mach_retired[rm][mt] or st.mach_activated_this_turn[rm][mt]:
                continue
            if st.mach_col[rm][mt] > 0:
                cur_c = st.mach_col[rm][mt]
                min_c = max(1, st.current_assaut_col)
            elif (
                st.etape == 3
                and st.paravents_ouverts
                and (sh := _machine_hand_seat(st, rm, mt)) is not None
                and st.hand_d1[sh] > 0
            ):
                cur_c = st.hand_d1[sh]
                min_c = 1
            else:
                continue
            for dst_c in (cur_c - 1, cur_c + 1):
                if min_c <= dst_c <= TRACK_LEN:
                    opts.append(("G6B_DETOURNER", rm, mt, dst_c))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g7a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts = [
        ("G7A_PRELEVER_SOUCHE", ctx.slot_idx, rf, pf)
        for rf in _ordered_frontier_rays(st, ctx.slot_idx)
        for pf in range(1, st.cfg.p_max + 1)
        if st.souches[rf][pf - 1] > st.protected_souches_count(rf, pf)
        and st.arbres[rf][pf - 1] + st.souches[rf][pf - 1] >= 2
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g7a_cuirasse(
    st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool
) -> None:
    if st.has_duel_deployed() or "M" not in st.cfg.peuples:
        return
    opts = [
        ("G7A_CUIRASSE_POSER", rf, pf)
        for rf in _ordered_frontier_rays(st, ctx.slot_idx)
        for pf in range(1, st.cfg.p_max + 1)
        if st.souches[rf][pf - 1] >= 1
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g7b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    sm = st.cfg.seat_of("M")
    if sm is None:
        return
    di = next((i for i in (0, 1) if st.def_loc[sm][i][0] == "MAIN"), None)
    if di is None:
        return
    opts = [
        ("G7B_COUCHER_SOUCHE", sm, di, rf, pf)
        for rf in _ordered_frontier_rays(st, ctx.slot_idx)
        for pf in range(1, st.cfg.p_max + 1)
        if st.souches[rf][pf - 1] > st.protected_souches_count(rf, pf)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g7c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts = [
        ("G7C_GLISSER_REVE", rn)
        for rn in st.reve_by_col
        if rn > 0 and st.reve_total_occupants(rn) == 0
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g8a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    from engine.core import verb_alterer

    _ = agent
    if ctx.trigger_machine is None or st.alt_reserve <= 0:
        return
    rm, mt = ctx.trigger_machine
    if st.mach_retired[rm][mt]:
        return
    if ctx.trigger_code == TRIG_PARADE:
        k = max(0, ctx.parade_excess)
    elif ctx.trigger_code == TRIG_FURTIVITE and ctx.trigger_origin_parcel > 0:
        k = len(st.defenders_on_cell(rm, ctx.trigger_origin_parcel))
    else:
        k = 0
    for _ in range(min(k, st.alt_reserve)):
        verb_alterer(st, rm, mt, track=track)


def _h_g8b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if (
        ctx.tile_id != "G8"
        or ctx.slot_idx != st.slot_of_tile("G8")
        or "G8" in st.tile_in_bag_cycle
    ):
        return
    orig_b = _bandeau_of_gardien(st, 8)
    if orig_b <= 0:
        return
    _choose_and_apply(
        st,
        agent,
        ctx,
        [("G8B_PLONGER", ctx.slot_idx, orig_b)],
        allow_pass=True,
        track=track,
    )


def _h_g9a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.r_trap_reserve <= 0:
        return
    opts: list[tuple[Any, ...]] = []
    for rm in st.cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if (
                st.mach_retired[rm][mt]
                or st.mach_activated_this_turn[rm][mt]
                or st.mach_trapped_anaconda[rm][mt] > 0
            ):
                continue
            on_track = st.mach_col[rm][mt] > 0
            in_hand = (
                st.paravents_ouverts
                and (sh := _machine_hand_seat(st, rm, mt)) is not None
                and st.hand_d1[sh] > 0
            )
            if on_track or in_hand:
                opts.append(("G9A_ETREINDRE", ctx.slot_idx, rm, mt))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g9b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.r_trap_reserve <= 0 or "R" not in st.cfg.peuples:
        return
    opts = [
        ("G9B_PIEGE_REVE", rn)
        for rn in st.reve_by_col
        if rn > 0 and st.reve_can_accept_peuple(rn, "R")
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g10a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.alt_reserve <= 0 or _has_ground_alt_for_slot(st, ctx.slot_idx):
        return
    opts = [
        ("G10A_ANNEAU_SOL", ctx.slot_idx, rf, pf)
        for rf in _ordered_frontier_rays(st, ctx.slot_idx)
        for pf in range(1, st.cfg.p_max + 1)
        if st.est_boisee(rf, pf)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g10b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if (
        ctx.tile_id != "G10"
        or ctx.slot_idx != st.slot_of_tile("G10")
        or st.matamata_pos is not None
        or "G10" in st.tile_in_bag_cycle
    ):
        return
    opts = [
        ("G10B_POSER_FORET", ctx.slot_idx, rf, pf)
        for rf in _ordered_frontier_rays(st, ctx.slot_idx)
        for pf in range(1, st.cfg.p_max + 1)
        if st.est_boisee(rf, pf)
        and not st.machines_on_cell(rf, pf)
        and any(p2 != pf and st.est_boisee(rf, p2) for p2 in range(1, st.cfg.p_max + 1))
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g11a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.is_rebound:
        return
    g_self = int(ctx.tile_id[1:]) if ctx.tile_id.startswith("G") else 0
    seen_g: set[int] = set()
    targets: list[tuple[str, str]] = []
    for gl in st.gardiens_by_trig:
        for gn in gl:
            if gn == g_self or gn in seen_g:
                continue
            seen_g.add(gn)
            tid_t = f"G{gn}"
            if st.cfg.tile_spec(tid_t).effect_kind in G11_COPYABLE_EFFECTS:
                targets.append((tid_t, WINDOW_GARDIEN))
    for rn in st.reve_by_col:
        if rn <= 0:
            continue
        tid_t = f"R{rn}"
        eff = st.effective_reve_effect(rn)
        if eff in G11_COPYABLE_EFFECTS and eff != "ETALON":
            targets.append((tid_t, WINDOW_REVE_ETOUFFE))
    targets.sort(key=lambda it: it[0])
    opts = [
        (
            "G11A_COPIER",
            ctx.slot_idx,
            ctx.gouverneur_seat,
            tid_t,
            win_t,
            ctx.trigger_code,
            ctx.trigger_machine,
            ctx.trigger_origin_parcel,
            ctx.parade_excess,
            1 if ctx.just_etouffed else 0,
        )
        for tid_t, win_t in targets
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g11b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if not st.cfg.patron_in_game or CARD_PATRON in st.announced_card:
        return
    opts = [
        ("G11B_PLACER_PATRON", r)
        for r in st.cfg.ordered_seats()
        if r != st.patron_ray
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g11c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    rays_o = _ordered_o_three_rays(st)
    if not rays_o:
        return
    reves_avail = [
        rn
        for rn in st.reve_by_col
        if rn > 0
        and rn not in st.reve_resolved_this_turn
        and (
            st.etape != 4
            or (
                (col_r := st.reve_col(rn)) is not None
                and col_r >= st.current_assaut_col
            )
        )
    ]
    if not reves_avail:
        return
    opts: list[tuple[Any, ...]] = []
    for rf in rays_o:
        for p in range(1, st.cfg.p_max + 1):
            for sd, di in st.defenders_on_cell(rf, p):
                peuple = st.cfg.peuples[sd]
                for rn in reves_avail:
                    if st.reve_can_accept_peuple(rn, peuple):
                        opts.append(("G11C_ENVOL_REVE", sd, di, rn))
    opts.sort(
        key=lambda o: (
            st.cfg.peuple_prio(st.cfg.peuples[int(o[1])]),
            int(o[2]),
            st.reve_col(int(o[3])) or 0,
        )
    )
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g12a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.slot_status[ctx.slot_idx] != STATUS_ACTIVE:
        return
    rays = _ordered_frontier_rays(st, ctx.slot_idx)
    machs = [
        (rm, mt)
        for rm in rays
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if not st.mach_retired[rm][mt]
    ]
    k_alt = min(st.alt_reserve, len(machs))
    opts: list[tuple[Any, ...]] = []
    if k_alt == len(machs):
        opts.append(("G12A_CRI_UNI", ctx.slot_idx, tuple(machs)))
    elif k_alt == 0:
        opts.append(("G12A_CRI_UNI", ctx.slot_idx, ()))
    else:
        for sub in _unique_cell_tuples(((m[0], m[1], 1) for m in machs), k_alt):
            opts.append(("G12A_CRI_UNI", ctx.slot_idx, sub))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g12a_cri(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.slot_status[ctx.slot_idx] != STATUS_ACTIVE:
        return
    rays = _ordered_frontier_rays(st, ctx.slot_idx)
    abats = [
        (rm, MACHINE_ABATTEUSE)
        for rm in rays
        if not st.mach_retired[rm][MACHINE_ABATTEUSE]
    ]
    k_alt = min(st.alt_reserve, len(abats))
    opts: list[tuple[Any, ...]] = []
    if k_alt == len(abats):
        opts.append(("G12A_CRI_ABAT", ctx.slot_idx, tuple(abats)))
    elif k_alt == 0:
        opts.append(("G12A_CRI_ABAT", ctx.slot_idx, ()))
    else:
        for sub in _unique_cell_tuples(((m[0], m[1], 1) for m in abats), k_alt):
            opts.append(("G12A_CRI_ABAT", ctx.slot_idx, sub))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g12b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    continus = lire_effets_continus(st)
    opts: list[tuple[Any, ...]] = []
    for rm in st.cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.is_machine_in_forest(rm, mt):
                continue
            pm = st.mach_pos[rm][mt]
            if st.souches[rm][pm - 1] >= 1 and st.next_machine_vers_bordure(rm, pm) is not None:
                if peut_machine_reculer(st, rm, mt, continus):
                    opts.append(("G12B_RECULER_SOUCHE", rm, mt))
                elif track:
                    st.metrics.record_tile_material("M1", st.tour)
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g12c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts = [("G12C_GLISSER_SAUT", rn) for rn in st.reve_by_col if rn > 0]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _exec_g13a_local(
    st: CoreState, agent: CoreAgent, rm: int, mt: int, track: bool
) -> None:
    from engine.core import verb_reculer

    if not st.is_machine_in_forest(rm, mt):
        return
    pm = st.mach_pos[rm][mt]
    nb_ins = st.insectes[rm][pm - 1]
    if nb_ins > 0:
        st.insectes[rm][pm - 1] = 0
        st.essaim_reserve += nb_ins
        _ops(st, nb_ins, track=track)
    for _ in range(1 + nb_ins):
        verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)


def _h_g13a_local(
    st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool
) -> None:
    if ctx.trigger_machine is not None:
        rm, mt = ctx.trigger_machine
        _exec_g13a_local(st, agent, rm, mt, track)
        return
    opts = [
        ("G13A_LOCAL", rm, mt)
        for rm in _ordered_frontier_rays(st, ctx.slot_idx)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if st.is_machine_in_forest(rm, mt)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g13a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    rays = _ordered_frontier_rays(st, ctx.slot_idx)
    ins_cells = [
        (ri, pi, st.insectes[ri][pi - 1])
        for ri in st.cfg.ordered_seats()
        for pi in range(1, st.cfg.p_max + 1)
        if st.insectes[ri][pi - 1] > 0
    ]
    total_ins = sum(c for _, _, c in ins_cells)
    if total_ins <= 0:
        return
    continus = lire_effets_continus(st)
    opts: list[tuple[Any, ...]] = []
    for rm in rays:
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.is_machine_in_forest(rm, mt):
                continue
            cur = st.mach_pos[rm][mt]
            max_steps = max_pas_recul(st, rm, mt, continus)
            if (
                max_steps == 0
                and track
                and st.next_machine_vers_bordure(rm, cur) is not None
            ):
                st.metrics.record_tile_material("M1", st.tour)
            for k in range(1, min(total_ins, max_steps) + 1):
                for tup in _unique_cell_tuples(ins_cells, k):
                    opts.append(("G13A_LANGUE", rm, mt, tup))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g13b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts: list[tuple[Any, ...]] = []
    for m_num in range(1, 6):
        sl_m = st.slot_of_tile(f"M{m_num}")
        if sl_m is None or st.slot_status[sl_m] != STATUS_ACTIVE:
            continue
        for r in range(st.cfg.n_players):
            for p in range(1, st.cfg.p_max + 1):
                if st.nids[r][p - 1] == m_num:
                    opts.append(("G13B_EVENTRER", sl_m, r, p))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g14a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if "I" not in st.cfg.peuples:
        return
    sources: list[tuple[int, int]] = []
    if st.essaim_reserve > 0:
        sources.append((-1, 0))
    for rf in _ordered_frontier_rays(st, ctx.slot_idx):
        for pf in range(1, st.cfg.p_max + 1):
            if st.insectes[rf][pf - 1] > 0:
                sources.append((rf, pf))
    if not sources:
        return
    opts = [
        ("G14A_BUG_PISTE", sr, sp, col_c)
        for sr, sp in sources
        for col_c in range(1, TRACK_LEN + 1)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g14b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    from engine.core import verb_pondre

    if "I" not in st.cfg.peuples or st.essaim_reserve <= 0:
        return
    if ctx.trigger_machine is not None:
        rm, mt = ctx.trigger_machine
        if st.is_machine_in_forest(rm, mt):
            verb_pondre(st, rm, st.mach_pos[rm][mt], 2, track=track)
        return
    opts = [
        ("G14B_PONDRE_MACH", rm, mt)
        for rm in _ordered_frontier_rays(st, ctx.slot_idx)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if st.is_machine_in_forest(rm, mt)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g14c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if (
        ctx.tile_id != "G14"
        or ctx.slot_idx != st.slot_of_tile("G14")
        or st.teju_under_nid > 0
        or "G14" in st.tile_in_bag_cycle
    ):
        return
    opts = [
        ("G14C_COUVER", m_num)
        for m_num in range(1, 6)
        if (sl_m := st.slot_of_tile(f"M{m_num}")) is not None
        and st.slot_status[sl_m] == STATUS_ACTIVE
        and any(
            st.nids[r][p - 1] == m_num
            for r in range(st.cfg.n_players)
            for p in range(1, st.cfg.p_max + 1)
        )
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_g15a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if "I" not in st.cfg.peuples or st.essaim_reserve <= 0:
        return
    own_tid = st.cfg.frontier_slots[ctx.slot_idx]
    g_self = int(own_tid[1:]) if own_tid.startswith("G") else 0
    active_oth = sorted(
        {gn for gl in st.gardiens_by_trig for gn in gl if gn != g_self}
    )
    opts = [("G15A_POLLEN", g_oth) for g_oth in active_oth]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_g15b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if "O" in st.cfg.peuples and "I" in st.cfg.peuples and st.essaim_reserve > 0:
        opts = [
            ("G15B_PONDRE_VOL", r, p)
            for r in _ordered_o_three_rays(st)
            for p in range(1, st.cfg.p_max + 1)
            if st.est_boisee(r, p)
        ]
        _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)
    if ctx.tile_id == "G15" and ctx.slot_idx == st.slot_of_tile("G15"):
        cur_b = _bandeau_of_gardien(st, 15)
        if cur_b > 0:
            for alt_b in st.cfg.allowed_triggers("G15"):
                if alt_b != cur_b and len(st.gardiens_by_trig[alt_b - 1]) < 2:
                    st.gardiens_by_trig[cur_b - 1].remove(15)
                    st.gardiens_by_trig[alt_b - 1].append(15)
                    _ops(st, 1, track=track)
                    break


# ---------------------------------------------------------------------------
# Reves R1..R10
# ---------------------------------------------------------------------------


def _h_r1b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.slot_idx in st.captive_by_slot:
        return
    opts = [
        ("R1B_CAPTURER", ctx.slot_idx, rm, mt)
        for rm in st.cfg.ordered_seats()
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if st.is_machine_in_forest(rm, mt) and st.mach_alt[rm][mt] >= 1
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_r5b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    rn = int(ctx.tile_id[1:]) if ctx.tile_id.startswith("R") else 0
    if rn <= 0 or st.reve_total_occupants(rn) < 2:
        return
    b_seats = tuple(sorted(set(st.reve_all_occupant_seats(rn))))
    opts = [
        ("R5B_BATIR", sl, b_seats)
        for sl in sorted(
            range(2 * st.cfg.n_players),
            key=lambda s_i: st.cfg.frontier_slots[s_i],
        )
        if _can_construct_slot_now(st, sl)
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_r7b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    from engine.core import verb_reculer

    for rm in st.cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.is_machine_in_forest(rm, mt) and st.mach_alt[rm][mt] > 0:
                verb_reculer(
                    st, agent, rm, mt, from_gardien=ctx.is_rebound, track=track
                )


def _h_r7c(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    from engine.core import verb_glisser_saut

    _ = agent
    if ctx.window != WINDOW_REVE_ETOUFFE or not ctx.tile_id.startswith("R"):
        return
    verb_glisser_saut(st, int(ctx.tile_id[1:]), 1, track=track)


def _h_r9a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.is_rebound:
        return
    items: list[tuple[str, int, int]] = []
    seen_g: set[int] = set()
    for ti in range(3):
        for g_num in st.gardiens_by_trig[ti]:
            if g_num in seen_g:
                continue
            tid_g = f"G{g_num}"
            sl_g = st.slot_of_tile(tid_g)
            if sl_g is None:
                continue
            ek = st.cfg.tile_spec(tid_g).effect_kind
            if ek in ("G3_C_CRI_ALERTE_CANOPEE", "G11_A_VOIX_AUX_CENT_VISAGES"):
                continue
            seen_g.add(g_num)
            items.append((tid_g, sl_g, ti + 1))
    items.sort(key=lambda it: it[0])
    opts = [("R9A_SONNER_GARDIEN", sl_g, tid_g, trig_b) for tid_g, sl_g, trig_b in items]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_r9b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    opts = [
        ("R9B_ECHANGER", rm)
        for rm in st.cfg.ordered_seats()
        if st.is_machine_in_forest(rm, 0)
        and st.is_machine_in_forest(rm, 1)
        and st.mach_pos[rm][0] != st.mach_pos[rm][1]
    ]
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_r10a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if "I" not in st.cfg.peuples or not ctx.tile_id.startswith("R"):
        return
    rn = int(ctx.tile_id[1:])
    ins_cells = [
        (rf, pf, st.insectes[rf][pf - 1])
        for rf in _ordered_frontier_rays(st, ctx.slot_idx)
        for pf in range(1, st.cfg.p_max + 1)
        if st.insectes[rf][pf - 1] > 0
    ]
    total_ins = sum(c for _, _, c in ins_cells)
    if total_ins <= 0:
        return
    opts: list[tuple[Any, ...]] = []
    for k in (1, 2):
        if total_ins < k:
            break
        for tup in _unique_cell_tuples(ins_cells, k):
            opts.append(("R10A_FEUX_FOLLETS", rn, tup))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)


def _h_r10b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    from engine.core import verb_alterer

    _ = (agent, ctx)
    if "I" not in st.cfg.peuples or st.alt_reserve <= 0:
        return
    for rm in st.cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.alt_reserve <= 0:
                return
            if not st.is_machine_in_forest(rm, mt):
                continue
            pm = st.mach_pos[rm][mt]
            if st.insectes[rm][pm - 1] > 0:
                st.insectes[rm][pm - 1] -= 1
                st.essaim_reserve += 1
                _ops(st, 1, track=track)
                verb_alterer(st, rm, mt, track=track)


# ---------------------------------------------------------------------------
# Nids M1..M5
# ---------------------------------------------------------------------------


def _h_m2b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    from engine.core import verb_pondre

    if ctx.nid_pos is None:
        return
    nr, np = ctx.nid_pos
    n = st.cfg.n_players
    adj_set: set[tuple[int, int]] = set()
    for dp in (st.next_boisee_vers_bordure(nr, np), st.next_boisee_vers_coeur(nr, np)):
        if dp is not None and st.nids[nr][dp - 1] == 0:
            adj_set.add((nr, dp))
    for dr in ((nr - 1) % n, (nr + 1) % n):
        if dr != nr and st.est_boisee(dr, np) and st.nids[dr][np - 1] == 0:
            adj_set.add((dr, np))
    adj = sorted(adj_set, key=lambda it: (st.cfg.peuple_prio(st.cfg.peuples[it[0]]), it[1]))
    if adj:
        ch = _choose_and_apply(
            st,
            agent,
            ctx,
            [("M2B_MIGRER", nr, np, dr, dp) for dr, dp in adj],
            allow_pass=True,
            track=track,
        )
        if ch is not None and ch[0] == "M2B_MIGRER":
            nr, np = int(ch[3]), int(ch[4])
    if st.essaim_reserve > 0:
        d_cells = cases_eclosion(st, nr, np)
        if len(d_cells) == 1:
            dr_c, dp_c = d_cells[0]
        else:
            dr_c, dp_c = agent.choose_eclosion_cell(
                PlayerObs(st, ctx.gouverneur_seat, agent.open_paravents, agent.blind_all_paravents),
                2,
                d_cells,
            )
            if track:
                st.metrics.record_pause(ctx.gouverneur_seat, len(d_cells))
        verb_pondre(st, dr_c, dp_c, 1, track=track)


def _h_m3b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.nid_pos is None:
        return
    nr, np = ctx.nid_pos
    opts: list[tuple[Any, ...]] = []
    if st.essaim_reserve > 0:
        opts.append(("M3B_CHARGER", nr, np))
    if st.insectes[nr][np - 1] > 0:
        for dr in st.cfg.ordered_seats():
            for dp in range(1, st.cfg.p_max + 1):
                if (dr, dp) != (nr, np) and st.est_boisee(dr, dp):
                    opts.append(("M3B_TIRER", nr, np, dr, dp))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_m4a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if st.essaim_reserve <= 0 or ctx.nid_pos is None:
        return
    nr, np = ctx.nid_pos
    opts: list[tuple[Any, ...]] = [("PONDRE", r, p) for r, p in cases_eclosion(st, nr, np)]
    for rn in st.reve_by_col:
        if rn > 0 and st.reve_can_accept_peuple(rn, "I"):
            opts.append(("M4A_PONDRE_REVE", rn))
    _choose_and_apply(st, agent, ctx, opts, allow_pass=False, track=track)


def _h_m5a(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.nid_pos is None:
        return
    nr, np = ctx.nid_pos
    while st.arbres[nr][np - 1] > 0 and st.essaim_reserve > 0:
        opts = [
            ("M5A_COUPER_PONDRE", nr, np, dst_p)
            for dst_p in range(1, st.cfg.p_max + 1)
            if st.est_boisee(nr, dst_p)
        ]
        ch = _choose_and_apply(st, agent, ctx, opts, allow_pass=True, track=track)
        if ch is None:
            break


def _h_m5b(st: CoreState, agent: CoreAgent, ctx: TileContext, track: bool) -> None:
    if ctx.nid_pos is None:
        return
    nr, np = ctx.nid_pos
    opts: list[tuple[Any, ...]] = []
    if st.essaim_reserve > 0:
        for cr, cp in cases_eclosion(st, nr, np):
            opts.append(("PONDRE", cr, cp))
    sources: list[tuple[int, int]] = []
    if st.essaim_reserve > 0:
        sources.append((-1, 0))
    for rf in _ordered_frontier_rays(st, ctx.slot_idx):
        for pf in range(1, st.cfg.p_max + 1):
            if st.insectes[rf][pf - 1] > 0:
                sources.append((rf, pf))
    for sr, sp in sources:
        for col_c in range(1, TRACK_LEN + 1):
            opts.append(("M5B_MYCELIUM", sr, sp, col_c))
    _choose_and_apply(
        st,
        agent,
        ctx,
        opts,
        allow_pass=(st.essaim_reserve == 0),
        track=track,
    )


# ---------------------------------------------------------------------------
# Enregistrement complet des 74 effect_key de contracts/tiles_candidates_v9.json
# ---------------------------------------------------------------------------

_REVE_ACT_WINDOWS = frozenset({WINDOW_REVE_ETOUFFE, WINDOW_REVE_GLISSE})
_GARD_WINDOWS = frozenset({WINDOW_GARDIEN})
_NID_WINDOWS = frozenset({WINDOW_NID_ECLOSION})

for _ek, _wins, _fn, _repl in (
    # Lot 1
    ("G1_A_DETTE_DE_SANG", _GARD_WINDOWS, _h_g1a, False),
    ("G1_B_RODEUR_INVISIBLE", _GARD_WINDOWS, _h_g1b, False),
    ("G2_A_MACHOIRE_EAUX_NOIRES", _GARD_WINDOWS, _h_g2a, False),
    ("G2_B_TRAINE_JUSQU_A_L_ANTRE", _GARD_WINDOWS, _h_g2b, False),
    ("G3_A_DE_CIME_EN_CIME", _GARD_WINDOWS, _h_g3a, False),
    ("G3_B_LES_LONGS_BRAS", _GARD_WINDOWS, _h_g3b, False),
    ("G3_C_CRI_ALERTE_CANOPEE", _GARD_WINDOWS, _h_g3c, False),
    ("G4_A_SERRE_DU_SECOND_DE", _GARD_WINDOWS, _h_g4a, False),
    ("G4_B_SERRES_GRANDS_ARBRES", _GARD_WINDOWS, _h_g4b, False),
    ("G4_C_LE_PIQUE", _GARD_WINDOWS, _h_g4c, False),
    ("G5_A_LE_PERCHOIR", _GARD_WINDOWS, _h_g5a, False),
    ("G5_B_GUETTEUR_PLONGE_PIEGE_RESTE", _GARD_WINDOWS, _h_g5b, False),
    ("G6_A_LA_MENACE_ANNONCEE", _GARD_WINDOWS, _h_g6a, False),
    ("G6_B_LE_CRI_QUI_DETOURNE", _GARD_WINDOWS, _h_g6b, False),
    # Lot 2
    ("G7_A_JARDINIER_DES_CENDRES", _GARD_WINDOWS, _h_g7a, False),
    ("G7_B_COUCHE_SUR_LA_SOUCHE", _GARD_WINDOWS, _h_g7b, False),
    ("G7_C_LE_SENTIER_DES_REVES", _GARD_WINDOWS, _h_g7c, False),
    ("R3_A_ELLE_FAIT_FACE", frozenset(), None, False),
    ("R3_B_LA_CHARGE_APRES_LE_SONGE", frozenset(), None, False),
    ("G8_A_LA_FORCE_EN_TROP", _GARD_WINDOWS, _h_g8a, False),
    ("G8_B_LE_FAUX_JETON", _GARD_WINDOWS, _h_g8b, False),
    ("R7_A_LA_FORET_A_L_ENVERS", frozenset(), None, False),
    ("R7_B_COLLIERS_D_EMPREINTES", _REVE_ACT_WINDOWS, _h_r7b, False),
    ("R7_C_SILLAGE_MACHINES_ENVOUTEES", frozenset({WINDOW_REVE_ETOUFFE}), _h_r7c, False),
    ("G9_A_L_ETREINTE_LENTE", _GARD_WINDOWS, _h_g9a, False),
    ("G9_B_SERPENT_SOUS_LE_SONGE", _GARD_WINDOWS, _h_g9b, False),
    ("R4_A_L_ALERTE_PUBLIQUE", frozenset(), None, False),
    ("R4_B_LA_CHAINE_HUMAINE", frozenset(), None, False),
    ("G10_A_ANNEAU_SOUS_LES_FEUILLES", _GARD_WINDOWS, _h_g10a, False),
    ("G10_B_TAS_DE_FEUILLES_MORTES", _GARD_WINDOWS, _h_g10b, False),
    ("R8_A_LE_REFLET_DES_PIEGES", frozenset(), None, False),
    ("R8_B_SOMNOLENCE_EAUX_STAGNANTES", frozenset(), None, False),
    # Lot 3
    ("G11_A_VOIX_AUX_CENT_VISAGES", _GARD_WINDOWS, _h_g11a, False),
    ("G11_B_LA_VOIX_DU_PATRON", _GARD_WINDOWS, _h_g11b, False),
    ("G11_C_VOLEE_VERS_LES_SONGES", _GARD_WINDOWS, _h_g11c, False),
    ("R5_A_LE_GRAND_CONSEIL", frozenset(), None, False),
    ("R5_B_ELLE_VOIT_TOUTES_FRONTIERES", _REVE_ACT_WINDOWS, _h_r5b, False),
    ("G12_A_UN_SEUL_CRI_DANS_LA_NUIT", _GARD_WINDOWS, _h_g12a, False),
    ("G12_B_L_OEIL_ENTROUVERT", _GARD_WINDOWS, _h_g12b, False),
    ("G12_C_COMPLAINTE_LUNE_PALE", _GARD_WINDOWS, _h_g12c, False),
    ("R9_A_IL_SIFFLE_GARDIEN_REPOND", _REVE_ACT_WINDOWS, _h_r9a, False),
    ("R9_B_CHASSE_CROISE", _REVE_ACT_WINDOWS, _h_r9b, False),
    ("R9_C_BRUME_HAUTES_BRANCHES", frozenset(), None, False),
    ("R1_A_LA_TRANSE", frozenset(), None, False),
    ("R1_B_L_ESPRIT_EMPORTE", _REVE_ACT_WINDOWS, _h_r1b, False),
    ("R1_C_RESONANCE_TROIS_ANNEAUX", frozenset(), None, False),
    ("R2_A_LA_MEMOIRE_DES_SONGES", frozenset(), None, False),
    ("R2_B_CARCASSES_ENVOUTEES", frozenset(), None, False),
    ("R2_C_DOUBLE_ECHO_DU_TAMBOUR", frozenset(), None, False),
    # Lot 4
    ("G13_A_UN_COUP_DE_LANGUE", _GARD_WINDOWS, _h_g13a, False),
    ("G13_B_EVENTRER_LE_NID", _GARD_WINDOWS, _h_g13b, False),
    ("M1_A_LE_VERROU_D_ARGILE", frozenset(), None, False),
    ("M1_B_LA_TOUR_DE_GUET", frozenset(), None, False),
    ("M1_C_REMPART_D_ARGILE_ROUGE", frozenset(), None, False),
    ("G14_A_FOUISSEUR_DE_GALERIES", _GARD_WINDOWS, _h_g14a, False),
    ("G14_B_NIDIFICATION_TERRIERS", _GARD_WINDOWS, _h_g14b, False),
    ("G14_C_DES_OEUFS_DANS_LA_TERMITIERE", _GARD_WINDOWS, _h_g14c, False),
    ("M2_A_LA_FOSSE_GROUILLANTE", frozenset(), None, False),
    ("M2_B_LA_MAREE_EN_MARCHE", _NID_WINDOWS, _h_m2b, True),
    ("G15_A_LE_POLLEN", _GARD_WINDOWS, _h_g15a, False),
    ("G15_B_VOL_STATIONNAIRE", _GARD_WINDOWS, _h_g15b, False),
    ("M3_A_LE_NID_TOMBE", frozenset(), None, False),
    ("M3_B_CHARGER_OU_TIRER", _NID_WINDOWS, _h_m3b, True),
    ("M3_C_SENTINELLES_DES_CIMES", frozenset(), None, False),
    ("R6_A_LES_PETITES_MAINS", frozenset(), None, False),
    ("R6_B_ENCORE_UNE_MINUTE", frozenset(), None, False),
    ("M4_A_ELLES_PORTENT_LES_SONGES", _NID_WINDOWS, _h_m4a, True),
    ("M4_B_MIEL_DES_SONGES_PROFONDS", frozenset(), None, False),
    ("R10_A_FIL_DE_FEUX_FOLLETS", _REVE_ACT_WINDOWS, _h_r10a, False),
    ("R10_B_DES_LUCIOLES_DANS_LE_MOTEUR", _REVE_ACT_WINDOWS, _h_r10b, False),
    ("R10_C_CLAIRVOYANCE_BIOLUMINESCENTE", frozenset(), None, False),
    ("M5_A_COUPER_POUR_CULTIVER", _NID_WINDOWS, _h_m5a, False),
    ("M5_B_MYCELIUM_DES_SONGES", _NID_WINDOWS, _h_m5b, True),
    ("M5_C_SPORES_D_ENVOUTEMENT", frozenset(), None, False),
    # Retouches 9.5a
    ("G7_A_CUIRASSE", _GARD_WINDOWS, _h_g7a_cuirasse, False),
    ("R8_A_RACINES", frozenset(), None, False),
    ("G12_A_CRI", _GARD_WINDOWS, _h_g12a_cri, False),
    ("R2_A_SEVE", frozenset(), None, False),
    ("G13_A_LOCAL", _GARD_WINDOWS, _h_g13a_local, False),
):
    register_tile_effect(
        TileEffectDef(
            effect_kind=_ek,
            windows=_wins,
            handler=_fn,
            replaces_base_eclosion=_repl,
        )
    )
