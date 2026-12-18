"""Moteur en 5 etapes, 8 verbes du Coeur + 2 verbes tuiles, hooks modulaires et Double Horizon."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

from engine.assises import (
    ANIMAUX_SAUVAGES,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    PEUPLE_TO_ID,
    SYNERGY_META,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
)
from engine.regles import (
    cases_eclosion,
    destination_avance,
    destination_recul,
    lire_effets_continus,
    peut_machine_reculer,
    quotas_repousse,
)
from engine.rng import SRC_BOT_TIEBREAK, SRC_DICE, rand_below, roll_d6
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_TILE_G1,
    CARD_TILE_G8,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    SOCLE_GARDE,
    SOCLE_RENFORT,
    SOCLE_RIPOSTE,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    TRACK_LEN,
    CoreState,
    GameOver,
    PlayerObs,
    cle_jeton,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
)
from engine.tiles import (
    WINDOW_GARDIEN,
    WINDOW_NID_ECLOSION,
    WINDOW_REVE_ETOUFFE,
    WINDOW_REVE_GLISSE,
    TileContext,
    dispatch_tile_window,
    get_tile_effect,
    query_continuous_defense_bonus,
    query_continuous_seuil_delta,
    resolve_tile_choice,
)


class CoreAgent(Protocol):
    open_paravents: bool
    blind_all_paravents: bool
    silo_wave_snapshot: bool

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]: ...
    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]: ...
    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool: ...
    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool: ...
    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int: ...
    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]: ...
    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int: ...
    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int: ...
    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...


def make_obs(st: CoreState, seat: int, agent: CoreAgent) -> PlayerObs:
    return PlayerObs(st, seat, agent.open_paravents, agent.blind_all_paravents)


def _ops(st: CoreState, count: int = 1, *, track: bool = True) -> None:
    if track and count > 0:
        st.metrics.add_ops(min(5, max(1, st.etape)), count)


def _active_reves_with_effect(st: CoreState, eff_kind: str) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for rn in st.reve_by_col:
        if rn > 0 and st.effective_reve_effect(rn) == eff_kind:
            sl = st.slot_of_tile(f"R{rn}")
            if sl is not None:
                out.append((rn, sl))
    return out


def _release_chamane_captive(
    st: CoreState, crm: int, cmt: int, *, track: bool = True
) -> None:
    if st.mach_retired[crm][cmt]:
        return
    dst_p: int | None = None
    for p in range(1, st.cfg.p_max + 1):
        if st.est_boisee_pour_machine(crm, p):
            dst_p = p
            break
    if dst_p is not None:
        st.mach_pos[crm][cmt] = dst_p
        _ops(st, 1, track=track)
        return
    if st.mach_alt[crm][cmt] > 0:
        st.alt_reserve += st.mach_alt[crm][cmt]
        _ops(st, st.mach_alt[crm][cmt], track=track)
        st.mach_alt[crm][cmt] = 0
    if st.mach_col[crm][cmt] > 0:
        st.mach_col[crm][cmt] = 0
        st.mach_g9_released[crm][cmt] = False
        st.mach_boxed[crm][cmt] = True
        _ops(st, 1, track=track)
    st.mach_retired[crm][cmt] = True
    st.mach_pos[crm][cmt] = 0


def _check_matamata_sole_parcel(
    st: CoreState, r: int, *, track: bool = True
) -> None:
    if st.matamata_pos is None or st.matamata_pos[0] != r:
        return
    mp = st.matamata_pos[1]
    if not any(
        p2 != mp and st.est_boisee(r, p2) for p2 in range(1, st.cfg.p_max + 1)
    ):
        sl10 = st.slot_of_tile("G10")
        if sl10 is not None:
            verb_demonter(st, sl10, track=track)


def _trigger_r1c_resonance(
    st: CoreState,
    agent: CoreAgent,
    *,
    r1c_slots: list[tuple[int, int]] | None = None,
    just_slid_rn: int = 0,
    track: bool = True,
) -> None:
    r1c_list = (
        r1c_slots
        if r1c_slots is not None
        else _active_reves_with_effect(st, "R1_C_RESONANCE_TROIS_ANNEAUX")
    )
    if not r1c_list or st.alt_reserve <= 0:
        return
    sh = st.cfg.seat_of("H")
    se = st.cfg.seat_of("E")
    rays_he = sorted(
        (r for r in (sh, se) if r is not None),
        key=lambda r_i: st.cfg.peuple_prio(st.cfg.peuples[r_i]),
    )
    for rn_c, sl_c in r1c_list:
        if st.alt_reserve <= 0:
            break
        if st.reve_col(rn_c) is None and rn_c != just_slid_rn:
            continue
        tid_c = st.cfg.frontier_slots[sl_c]
        s_gov_c = st.cfg.seat_of(SYNERGY_META[tid_c][1])
        assert s_gov_c is not None
        opts = tuple(
            ("ALTERER", rm, mt)
            for rm in rays_he
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.is_machine_in_forest(rm, mt)
        )
        ch = resolve_tile_choice(
            st,
            agent,
            s_gov_c,
            tid_c,
            WINDOW_REVE_GLISSE,
            opts,
            allow_pass=False,
            track=track,
        )
        did_alt = ch is not None and verb_alterer(
            st, int(ch[1]), int(ch[2]), track=track
        )
        if did_alt and track:
            st.metrics.record_tile_material(tid_c, st.tour)


def check_and_trigger_mycelium_on_entry(
    st: CoreState, r_num: int, col_1_6: int, *, track: bool = True
) -> None:
    if (
        1 <= col_1_6 <= TRACK_LEN
        and st.track_mycelium[col_1_6 - 1] > 0
        and st.reve_col(r_num) == col_1_6
    ):
        st.track_mycelium[col_1_6 - 1] -= 1
        st.essaim_reserve += 1
        _ops(st, 1, track=track)
        verb_glisser_saut(st, r_num, 1, track=track)


def _credit_avance_blocker(
    st: CoreState, rm: int, blocker: str, *, track: bool
) -> None:
    if not track or not blocker:
        return
    if blocker == "M1A":
        st.metrics.record_tile_material("M1", st.tour)
    elif blocker == "R4B":
        for _rn4, sl_r4 in _active_reves_with_effect(st, "R4_B_LA_CHAINE_HUMAINE"):
            if rm in st.cfg.frontier_rays(sl_r4):
                st.metrics.record_tile_material(
                    st.cfg.frontier_slots[sl_r4], st.tour
                )
    elif blocker == "R2B":
        for _rn2, sl_r2 in _active_reves_with_effect(st, "R2_B_CARCASSES_ENVOUTEES"):
            st.metrics.record_tile_material(st.cfg.frontier_slots[sl_r2], st.tour)


def _credit_matamata_bypass(
    st: CoreState, rm: int, p0: int, p1: int, *, track: bool
) -> None:
    if not track or st.matamata_pos is None or st.matamata_pos[0] != rm:
        return
    mp = st.matamata_pos[1]
    lo, hi = (p0, p1) if p0 <= p1 else (p1, p0)
    if lo <= mp <= hi:
        st.metrics.record_tile_material("G10", st.tour)


def verb_avancer(
    st: CoreState, rm: int, mt: int, steps: int, *, track: bool = True
) -> int:
    cur = st.mach_pos[rm][mt]
    dst, blocker = destination_avance(st, rm, mt, steps)
    _credit_avance_blocker(st, rm, blocker, track=track)
    if dst != cur:
        _credit_matamata_bypass(st, rm, cur, dst, track=track)
        st.mach_pos[rm][mt] = dst
        _ops(st, 1, track=track)
    return dst


def _reverse_pas2_r7a(
    st: CoreState, rm: int, mt: int, steps: int, *, track: bool = True
) -> tuple[int, bool]:
    cur = st.mach_pos[rm][mt]
    dst, hit_m1a = destination_recul(st, rm, mt, steps)
    if track and hit_m1a:
        st.metrics.record_tile_material("M1", st.tour)
    moved = dst != cur
    if moved:
        _credit_matamata_bypass(st, rm, cur, dst, track=track)
        st.mach_pos[rm][mt] = dst
        _ops(st, 1, track=track)
    return dst, moved


def verb_reculer(
    st: CoreState,
    agent: CoreAgent,
    rm: int,
    mt: int,
    *,
    from_gardien: bool = False,
    track: bool = True,
) -> bool:
    if st.mach_retired[rm][mt] or st.mach_pos[rm][mt] <= 0:
        return False
    orig_p = st.mach_pos[rm][mt]
    dst, hit_m1a = destination_recul(st, rm, mt, 1)
    if track and hit_m1a:
        st.metrics.record_tile_material("M1", st.tour)
    if dst == orig_p:
        return False
    _credit_matamata_bypass(st, rm, orig_p, dst, track=track)
    st.mach_pos[rm][mt] = dst
    _ops(st, 1, track=track)
    if not from_gardien and not st.cfg.is_95a:
        fire_trigger(
            st,
            agent,
            TRIG_FURTIVITE,
            target_ray=rm,
            trigger_machine=(rm, mt),
            trigger_origin_parcel=orig_p,
            track=track,
        )
    return True


def verb_etouffer(st: CoreState, rm: int, mt: int, *, track: bool = True) -> bool:
    if st.mach_col[rm][mt] <= 0:
        return False
    if st.mach_trapped_anaconda[rm][mt] > 0:
        st.r_trap_reserve += st.mach_trapped_anaconda[rm][mt]
        st.mach_trapped_anaconda[rm][mt] = 0
        st.anaconda_host_slot[rm][mt] = -1
    st.mach_col[rm][mt] = 0
    st.mach_g9_released[rm][mt] = False
    st.return_to_bag((machine_card_code(rm, mt),))
    _ops(st, 1, track=track)
    return True


def verb_alterer(st: CoreState, rm: int, mt: int, *, track: bool = True) -> bool:
    if st.alt_reserve <= 0 or st.mach_retired[rm][mt]:
        return False
    if track and st.mach_alt[rm][mt] >= 1:
        st.metrics.alt_stacked += 1
    st.mach_alt[rm][mt] += 1
    st.alt_reserve -= 1
    if track:
        st.metrics.alt_placed += 1
    _ops(st, 1, track=track)
    return True


def verb_demonter(
    st: CoreState,
    slot_idx: int,
    *,
    _for_enraciner: bool = False,
    track: bool = True,
) -> None:
    tid = st.cfg.frontier_slots[slot_idx]
    fam, _gov, num = SYNERGY_META[tid]
    extra = 0
    if fam == FAMILLE_GARDIEN:
        for gl in st.gardiens_by_trig:
            if num in gl:
                gl.remove(num)
        if st.gardien_pollen[num] > 0:
            st.essaim_reserve += st.gardien_pollen[num]
            extra += st.gardien_pollen[num]
            st.gardien_pollen[num] = 0
        if not _for_enraciner and st.tapir_stumps_by_slot[slot_idx] > 0:
            st.tapir_stumps_by_slot[slot_idx] = 0
        if tid == "G4":
            st.harpie_die = 0
        if tid == "G5":
            for sf, df in st.defenders_on_frontier(slot_idx):
                st.def_loc[sf][df] = ("MAIN", 0, 0)
                extra += 1
        if tid in ("G7", "G11"):
            r0, r1 = st.cfg.frontier_rays(slot_idx)
            keep_rays: set[int] = set()
            if tid == "G11":
                sl_g7 = st.slot_of_tile("G7")
                if (
                    sl_g7 is not None
                    and st.slot_status[sl_g7] == STATUS_ACTIVE
                    and st.cfg.tile_spec("G7").effect_kind == "G7_B_COUCHE_SUR_LA_SOUCHE"
                ):
                    keep_rays.update(st.cfg.frontier_rays(sl_g7))
            for s_idx in range(st.cfg.n_players):
                for d_i in (0, 1):
                    loc = st.def_loc[s_idx][d_i]
                    if (
                        loc[0] == "SOUCHE_TAPIR"
                        and loc[1] in (r0, r1)
                        and loc[1] not in keep_rays
                    ):
                        st.def_loc[s_idx][d_i] = ("MAIN", 0, 0)
                        extra += 1
        if tid == "G10" and st.matamata_pos is not None:
            st.matamata_pos = None
        if tid == "G14" and st.teju_under_nid > 0:
            st.teju_under_nid = 0
    elif fam == FAMILLE_REVE:
        for ci in range(TRACK_LEN):
            if st.reve_by_col[ci] == num:
                st.reve_by_col[ci] = 0
        defs_r = st.defenders_on_reve_tile(num)
        for s, d_i in defs_r:
            st.def_loc[s][d_i] = ("MAIN", 0, 0)
        extra += len(defs_r)
        if st.reve_trap_defs[num] > 0:
            st.r_trap_reserve += st.reve_trap_defs[num]
            extra += st.reve_trap_defs[num]
            st.reve_trap_defs[num] = 0
        if st.reve_insect_defs[num] > 0:
            st.essaim_reserve += st.reve_insect_defs[num]
            extra += st.reve_insect_defs[num]
            st.reve_insect_defs[num] = 0
        if st.duel_on_reve == num:
            st.duel_on_reve = 0
            extra += 1
        if st.tambour_reve == num:
            st.tambour_reve = 0
            extra += 1
        if num == 2:
            st.aieule_memory_reve = 0
    else:
        for r in range(st.cfg.n_players):
            for pi in range(st.cfg.p_max):
                if st.nids[r][pi] == num:
                    st.nids[r][pi] = 0
        if st.teju_under_nid == num:
            st.teju_under_nid = 0
            sl_g14 = st.slot_of_tile("G14")
            if sl_g14 is not None:
                if _for_enraciner:
                    verb_enraciner(st, sl_g14, track=track)
                else:
                    verb_demonter(st, sl_g14, _for_enraciner=False, track=track)

    if st.duel_guard_slot == slot_idx:
        st.duel_guard_slot = None
        extra += 1
    if st.duel_bridged_slot == slot_idx:
        st.duel_bridged = None
        st.duel_bridged_slot = None
        extra += 1
    for r in range(st.cfg.n_players):
        for pi in range(st.cfg.p_max):
            if (
                st.ground_alt[r][pi] > 0
                and st.ground_alt_host_slot[r][pi] == slot_idx
            ):
                st.alt_reserve += st.ground_alt[r][pi]
                extra += st.ground_alt[r][pi]
                st.ground_alt[r][pi] = 0
                st.ground_alt_host_slot[r][pi] = -1
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if (
                st.mach_trapped_anaconda[r][mt] > 0
                and st.anaconda_host_slot[r][mt] == slot_idx
            ):
                st.r_trap_reserve += st.mach_trapped_anaconda[r][mt]
                extra += st.mach_trapped_anaconda[r][mt]
                st.mach_trapped_anaconda[r][mt] = 0
                st.anaconda_host_slot[r][mt] = -1
                if st.mach_col[r][mt] > 0 and (
                    st.mach_activated_this_turn[r][mt]
                    or st.etape == 5
                    or (st.etape == 4 and st.current_assaut_col == 0 and st.paravents_ouverts)
                    or (st.etape == 4 and st.current_assaut_col > st.mach_col[r][mt])
                ):
                    st.mach_g9_released[r][mt] = True
    if slot_idx in st.caiman_prisoner_by_slot:
        prm, pmt = st.caiman_prisoner_by_slot.pop(slot_idx)
        if st.mach_retired[prm][pmt] or st.is_ray_empty(prm):
            st.mach_boxed[prm][pmt] = True
        else:
            st.return_to_bag((machine_card_code(prm, pmt),))
        extra += 1
    if slot_idx in st.captive_by_slot:
        crm, cmt = st.captive_by_slot.pop(slot_idx)
        _release_chamane_captive(st, crm, cmt, track=track)
        extra += 1

    st.slot_status[slot_idx] = STATUS_A_CONSTRUIRE
    _ops(st, 1 + extra, track=track)


def verb_enraciner(st: CoreState, slot_idx: int, *, track: bool = True) -> None:
    verb_demonter(st, slot_idx, _for_enraciner=True, track=track)
    st.slot_status[slot_idx] = STATUS_REPOUSSE


def verb_glisser(st: CoreState, r_num: int, *, track: bool = True) -> bool:
    if st.cfg.is_95a:
        return verb_glisser_saut(st, r_num, 1, track=track)
    col_c = st.reve_col(r_num)
    if col_c is None:
        return False
    if col_c == 1:
        sl = st.slot_of_tile(f"R{r_num}")
        assert sl is not None
        verb_enraciner(st, sl, track=track)
        return True
    if st.reve_by_col[col_c - 2] == 0:
        st.reve_by_col[col_c - 1] = 0
        st.reve_by_col[col_c - 2] = r_num
        _ops(st, 1, track=track)
        check_and_trigger_mycelium_on_entry(st, r_num, col_c - 1, track=track)
        return True
    return False


def verb_glisser_saut(
    st: CoreState, r_num: int, steps: int = 1, *, track: bool = True
) -> bool:
    moved = False
    for _ in range(steps):
        col_c = st.reve_col(r_num)
        if col_c is None:
            break
        dst_col = next(
            (c_i for c_i in range(col_c - 1, 0, -1) if st.reve_by_col[c_i - 1] == 0),
            None,
        )
        if dst_col is None:
            sl = st.slot_of_tile(f"R{r_num}")
            assert sl is not None
            verb_enraciner(st, sl, track=track)
            return True
        st.reve_by_col[col_c - 1] = 0
        st.reve_by_col[dst_col - 1] = r_num
        _ops(st, 1, track=track)
        moved = True
        check_and_trigger_mycelium_on_entry(st, r_num, dst_col, track=track)
    return moved


def verb_pondre(
    st: CoreState, r: int, p: int, count: int = 1, *, track: bool = True
) -> int:
    if count <= 0 or st.essaim_reserve <= 0 or not st.est_boisee(r, p):
        return 0
    k = min(count, st.essaim_reserve)
    st.essaim_reserve -= k
    st.insectes[r][p - 1] += k
    _ops(st, k, track=track)
    return k


def verb_regenerer(
    st: CoreState, r: int, p: int, count: int = 1, *, track: bool = True
) -> int:
    if count <= 0 or not st.est_boisee(r, p) or st.souches[r][p - 1] <= 0:
        return 0
    k = min(count, st.souches[r][p - 1])
    st.souches[r][p - 1] -= k
    st.arbres[r][p - 1] += k
    _ops(st, k, track=track)
    if st.duel_cuirasse_pos == (r, p) and st.souches[r][p - 1] == 0:
        st.duel_cuirasse_pos = None
        _ops(st, 1, track=track)
    excess = st.protected_souches_count(r, p) - st.souches[r][p - 1]
    if excess > 0:
        for s in st.cfg.ordered_seats():
            for d_i in (0, 1):
                if excess <= 0:
                    break
                if st.def_loc[s][d_i] == ("SOUCHE_TAPIR", r, p):
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    _ops(st, 1, track=track)
                    excess -= 1
    return k


def verb_pieger(st: CoreState, r: int, p: int, *, track: bool = True) -> bool:
    if st.r_trap_reserve <= 0 or not st.est_boisee(r, p):
        return False
    st.r_trap_reserve -= 1
    st.pieges[r][p - 1] += 1
    _ops(st, 1, track=track)
    return True


def own_frontier_slots(seat: int, n_players: int) -> tuple[int, int, int, int]:
    left_e, right_e = (seat - 1) % n_players, seat
    return (left_e * 2, left_e * 2 + 1, right_e * 2, right_e * 2 + 1)


def list_nid_parcels(st: CoreState, slot_idx: int) -> tuple[tuple[int, int], ...]:
    if "I" not in st.cfg.peuples:
        return ()
    r0, r1 = st.cfg.frontier_rays(slot_idx)
    return tuple(
        (r, p)
        for r in (r0, r1)
        for p in range(1, st.cfg.p_max + 1)
        if st.est_boisee(r, p) and st.nids[r][p - 1] == 0
    )


def list_legal_wave_targets(
    st: CoreState, seat: int, *, is_wave1: bool
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    n = cfg.n_players
    peuple = cfg.peuples[seat]
    allowed_rays = (
        tuple(cfg.ordered_seats())
        if (not is_wave1 or st.is_ray_empty(seat))
        else (seat,)
    )
    raw_slots = (
        tuple(range(2 * n))
        if (not is_wave1 or peuple == "O")
        else own_frontier_slots(seat, n)
    )
    allowed_slots = tuple(sorted(raw_slots, key=lambda sl_i: cfg.frontier_slots[sl_i]))
    forest_cells: list[tuple[int, int]] = [
        (r, p)
        for r in allowed_rays
        for p in range(1, cfg.p_max + 1)
        if st.est_boisee(r, p)
    ]
    if is_wave1:
        sl_m3 = st.slot_of_tile("M3")
        if (
            sl_m3 is not None
            and st.slot_status[sl_m3] == STATUS_ACTIVE
            and cfg.tile_spec("M3").effect_kind == "M3_C_SENTINELLES_DES_CIMES"
        ):
            seen_fc = set(forest_cells)
            for r in cfg.ordered_seats():
                for p in range(1, cfg.p_max + 1):
                    if (
                        (r, p) not in seen_fc
                        and st.est_boisee(r, p)
                        and st.insectes[r][p - 1] >= 1
                    ):
                        forest_cells.append((r, p))
                        seen_fc.add((r, p))
    out: list[tuple[Any, ...]] = [("FORET", r, p) for r, p in forest_cells]
    for sl in allowed_slots:
        if (
            st.slot_status[sl] == STATUS_A_CONSTRUIRE
            and len(st.defenders_on_frontier(sl)) < 2
        ) or (
            st.is_active_perchoir_slot(sl)
            and len(st.defenders_on_frontier(sl)) < 1
        ):
            out.append(("FRONTIERE", sl))
    for r_num in sorted(rn for rn in st.reve_by_col if rn > 0):
        if st.reve_can_accept_peuple(r_num, peuple):
            out.append(("REVE", r_num))
    return tuple(out)


def list_accalmie_options(st: CoreState, seat: int) -> tuple[tuple[Any, ...], ...]:
    if st.tour >= 7 or all(st.col_flipped):
        return (("PASSER",),)
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    opts: list[tuple[Any, ...]] = [("PASSER",)]

    if not any(
        st.def_loc[seat][i][0] in ("SAC", "PARAVENT", "ANNONCE") for i in (0, 1)
    ):
        seen: set[tuple[int, int]] = set()
        inf_list: list[tuple[int, int, int, int]] = []
        for d_i in (0, 1):
            loc = st.def_loc[seat][d_i]
            if loc[0] == "FORET" and (loc[1], loc[2]) not in seen:
                seen.add((loc[1], loc[2]))
                inf_list.append(
                    (cfg.peuple_prio(cfg.peuples[loc[1]]), loc[2], loc[1], d_i)
                )
        inf_list.sort()
        for _pr, p_i, r_i, d_i in inf_list:
            opts.append(("INFILTRER_SABOTAGE", r_i, p_i, d_i))

    if peuple == "R":
        dests = [
            (r, p)
            for r in seats_ord
            for p in range(1, cfg.p_max + 1)
            if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1
        ]
        if st.r_trap_reserve >= 1:
            for dr, dp in dests:
                opts.append(("POSER_PIEGE_R", dr, dp))
        sources = [
            (sr, sp)
            for sr in seats_ord
            for sp in range(1, cfg.p_max + 1)
            if st.pieges[sr][sp - 1] >= 1
        ]
        for sr, sp in sources:
            for dr, dp in dests:
                if (sr, sp) != (dr, dp):
                    opts.append(("DEPLACER_PIEGE_R", sr, sp, dr, dp))

    if peuple in ("M", "R", "O", "I"):
        target_fam = FAMILLE_CROISSANCE if peuple == "I" else FAMILLE_GARDIEN
        for sl in sorted(range(2 * n), key=lambda sl_i: cfg.frontier_slots[sl_i]):
            tid = cfg.frontier_slots[sl]
            if st.slot_status[sl] != STATUS_ACTIVE:
                continue
            if tid in st.tile_in_bag_cycle:
                continue
            if tid == "G14" and st.teju_under_nid > 0:
                continue
            fam, gov, _num = SYNERGY_META[tid]
            if fam != target_fam or gov != peuple:
                continue
            for r in sorted(
                cfg.frontier_rays(sl), key=lambda ry: cfg.peuple_prio(cfg.peuples[ry])
            ):
                for p in range(1, cfg.p_max + 1):
                    if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1:
                        kind = "ENRACINER_NID" if peuple == "I" else "ENRACINER_GARDIEN"
                        opts.append((kind, sl, r, p))
    return tuple(opts)


def list_ultimate_accalmie_options(
    st: CoreState, seat: int
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    n = cfg.n_players
    opts: list[tuple[Any, ...]] = [("PASSER",)]
    for sl in sorted(range(2 * n), key=lambda sl_i: cfg.frontier_slots[sl_i]):
        tid = cfg.frontier_slots[sl]
        if st.slot_status[sl] != STATUS_ACTIVE:
            continue
        if tid in st.tile_in_bag_cycle:
            continue
        if tid == "G14" and st.teju_under_nid > 0:
            continue
        _fam, gov, _num = SYNERGY_META[tid]
        if gov != peuple:
            continue
        for r in sorted(
            cfg.frontier_rays(sl), key=lambda ry: cfg.peuple_prio(cfg.peuples[ry])
        ):
            for p in range(1, cfg.p_max + 1):
                if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1:
                    opts.append(("ENRACINER_T7", sl, r, p))
    return tuple(opts)


def _vider_parcelle(st: CoreState, r: int, p: int, *, track: bool = True) -> None:
    _check_matamata_sole_parcel(st, r, track=track)
    m_num = st.nids[r][p - 1]
    if m_num > 0:
        sl = st.slot_of_tile(f"M{m_num}")
        assert sl is not None
        verb_demonter(st, sl, track=track)
    assert not st.defenders_on_cell(r, p)
    assert not any(
        st.def_loc[s][d_i] == ("SOUCHE_TAPIR", r, p)
        for s in range(st.cfg.n_players)
        for d_i in (0, 1)
    )
    assert st.pieges[r][p - 1] == 0
    assert st.ground_alt[r][p - 1] == 0
    assert st.duel_pos != (r, p)
    assert st.duel_cuirasse_pos != (r, p)
    if st.duel_bridged is not None:
        br0, br1, bp = st.duel_bridged
        if p == bp and r in (br0, br1):
            st.duel_bridged = None
            st.duel_bridged_slot = None
            _ops(st, 1, track=track)
    ins = st.insectes[r][p - 1]
    if ins > 0:
        st.insectes[r][p - 1] = 0
        st.essaim_reserve += ins
        _ops(st, ins, track=track)
    if st.is_ray_empty(r):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.mach_trapped_anaconda[r][mt] > 0:
                st.r_trap_reserve += st.mach_trapped_anaconda[r][mt]
                st.mach_trapped_anaconda[r][mt] = 0
                st.anaconda_host_slot[r][mt] = -1
            for sl_p, pr in list(st.caiman_prisoner_by_slot.items()):
                if pr == (r, mt):
                    st.caiman_prisoner_by_slot.pop(sl_p, None)
                    st.mach_boxed[r][mt] = True
                    _ops(st, 1, track=track)
            for sl_c, cap in list(st.captive_by_slot.items()):
                if cap == (r, mt):
                    st.captive_by_slot.pop(sl_c, None)
                    _release_chamane_captive(st, r, mt, track=track)
            if not st.mach_retired[r][mt]:
                if st.mach_alt[r][mt] > 0:
                    st.alt_reserve += st.mach_alt[r][mt]
                    _ops(st, st.mach_alt[r][mt], track=track)
                    st.mach_alt[r][mt] = 0
                if st.mach_col[r][mt] != 0:
                    st.mach_col[r][mt] = 0
                    st.mach_g9_released[r][mt] = False
                    st.mach_boxed[r][mt] = True
                    _ops(st, 1, track=track)
                st.mach_retired[r][mt] = True
                st.mach_pos[r][mt] = 0
                _ops(st, 1, track=track)
    else:
        dst = st.next_machine_vers_bordure(r, p) or st.next_machine_vers_coeur(r, p)
        assert dst is not None
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.mach_retired[r][mt] and st.mach_pos[r][mt] == p:
                st.mach_pos[r][mt] = dst
                _ops(st, 1, track=track)


def _pop_defender(st: CoreState, r: int, p: int) -> None:
    ordered = sorted(
        range(st.cfg.n_players),
        key=lambda s: (0 if s == r else 1, st.cfg.peuple_prio(st.cfg.peuples[s])),
    )
    for s in ordered:
        for d_i in (1, 0):
            if st.def_loc[s][d_i] == ("FORET", r, p):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                return
    raise AssertionError(f"Aucun Defenseur en ({r},{p})")


def fire_trigger(
    st: CoreState,
    agent: CoreAgent,
    trig_code: int,
    *,
    target_ray: int | None = None,
    target_rays: set[int] | None = None,
    involved_seats: set[int] | None = None,
    trigger_machine: tuple[int, int] | None = None,
    trigger_origin_parcel: int = 0,
    parade_excess: int = 0,
    just_etouffed: bool = False,
    track: bool = True,
) -> None:
    cfg = st.cfg
    if cfg.nb_animaux <= 0:
        return
    if track:
        st.metrics.trigger_events_by_type[trig_code - 1] += 1
    matches: list[tuple[int, int, int, int, int]] = []
    if cfg.is_95a:
        for idx_g, g_num in enumerate(st.gardiens_by_trig[trig_code - 1]):
            tid = f"G{g_num}"
            sl = st.slot_of_tile(tid)
            if sl is None:
                continue
            r_gov, r_part = cfg.frontier_rays(sl)
            ok_gr = trig_code in (SOCLE_GARDE, SOCLE_RIPOSTE) and target_ray in (
                r_gov,
                r_part,
            )
            ok_ren = (
                trig_code == SOCLE_RENFORT
                and target_rays is not None
                and bool({r_gov, r_part} & target_rays)
            )
            if ok_gr or ok_ren:
                # Tri canonique invariant chiralement : priorite Peuple gouverneur puis numero tuile
                matches.append(
                    (cfg.peuple_prio(cfg.peuples[r_gov]), g_num, g_num, r_gov, sl)
                )
        matches.sort()
        for _pr, _gn_k, g_num, r_gov, sl in matches:
            if track:
                st.metrics.gardien_acts += 1
                st.metrics.gardien_acts_by_trig[trig_code - 1] += 1
            ctx = TileContext(
                slot_idx=sl,
                tile_id=f"G{g_num}",
                gouverneur_seat=r_gov,
                window=WINDOW_GARDIEN,
                trigger_code=trig_code,
                trigger_machine=trigger_machine,
                trigger_origin_parcel=trigger_origin_parcel,
                parade_excess=parade_excess,
                just_etouffed=just_etouffed,
            )
            dispatch_tile_window(st, agent, ctx, track=track)
        return
    for idx_g, g_num in enumerate(st.gardiens_by_trig[trig_code - 1]):
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        if sl is None:
            continue
        r_gov, r_part = cfg.frontier_rays(sl)
        ok_pf = trig_code in (TRIG_PARADE, TRIG_FURTIVITE) and target_ray in (
            r_gov,
            r_part,
        )
        ok_en = (
            trig_code == TRIG_ENTRAIDE
            and involved_seats is not None
            and r_gov in involved_seats
        )
        if ok_pf or ok_en:
            matches.append(
                (cfg.peuple_prio(cfg.peuples[r_gov]), idx_g, g_num, r_gov, sl)
            )
    if trig_code == TRIG_FURTIVITE and target_ray is not None:
        sl12 = st.slot_of_tile("G12")
        if (
            sl12 is not None
            and st.slot_status[sl12] == STATUS_REPOUSSE
            and cfg.tile_spec("G12").effect_kind == "G12_B_L_OEIL_ENTROUVERT"
            and 12 not in st.gardiens_by_trig[trig_code - 1]
        ):
            r_gov12, r_part12 = cfg.frontier_rays(sl12)
            if target_ray in (r_gov12, r_part12):
                matches.append(
                    (cfg.peuple_prio(cfg.peuples[r_gov12]), 99, 12, r_gov12, sl12)
                )
    matches.sort()
    for _pr, _ig, g_num, r_gov, sl in matches:
        if track:
            st.metrics.gardien_acts += 1
            st.metrics.gardien_acts_by_trig[trig_code - 1] += 1
        ctx = TileContext(
            slot_idx=sl,
            tile_id=f"G{g_num}",
            gouverneur_seat=r_gov,
            window=WINDOW_GARDIEN,
            trigger_code=trig_code,
            trigger_machine=trigger_machine,
            trigger_origin_parcel=trigger_origin_parcel,
            parade_excess=parade_excess,
        )
        dispatch_tile_window(st, agent, ctx, track=track)


def _restaurer_arbres_rayon(
    st: CoreState,
    r: int,
    count: int,
    *,
    count_stumps_as_palets: bool,
    track: bool = True,
) -> int:
    if count <= 0 or st.is_ray_empty(r):
        return 0
    rem = count
    restored = 0
    cfg = st.cfg
    if not count_stumps_as_palets:
        for p in range(cfg.p_max, 0, -1):
            if rem <= 0:
                break
            if st.souches[r][p - 1] > 0:
                reg = verb_regenerer(st, r, p, rem, track=track)
                rem -= reg
                restored += reg
    for p in range(cfg.p_max, 0, -1):
        if rem <= 0:
            break
        cap = cfg.dotation[p - 1] - st.arbres[r][p - 1] - st.souches[r][p - 1]
        if cap > 0:
            k = min(rem, cap)
            st.arbres[r][p - 1] += k
            _ops(st, k, track=track)
            rem -= k
            restored += k
    return restored


def apply_final_repousse(
    st: CoreState, *, cause: str = CAUSE_TOUR_7, track: bool = True
) -> GameOver:
    cfg = st.cfg
    if not st.repousse_applied:
        st.etape = 5
        if cfg.is_95a:
            sl_r6 = st.slot_of_tile("R6")
            if (
                sl_r6 is not None
                and st.slot_status[sl_r6] in (STATUS_ACTIVE, STATUS_REPOUSSE)
                and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
            ):
                for r in cfg.ordered_seats():
                    if not st.is_ray_empty(r) and sum(st.insectes[r]) >= 1:
                        got = _restaurer_arbres_rayon(
                            st,
                            r,
                            1,
                            count_stumps_as_palets=cfg.stumps_count_as_points,
                            track=track,
                        )
                        if got > 0 and track:
                            st.metrics.record_tile_material("R6", st.tour)
            quotas = quotas_repousse(st)
            for r in range(cfg.n_players):
                _restaurer_arbres_rayon(
                    st,
                    r,
                    quotas[r],
                    count_stumps_as_palets=cfg.stumps_count_as_points,
                    track=track,
                )
            st.repousse_applied = True
        else:
            sl_r6 = st.slot_of_tile("R6")
            if (
                sl_r6 is not None
                and st.slot_status[sl_r6] in (STATUS_ACTIVE, STATUS_REPOUSSE)
                and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
            ):
                for r in cfg.ordered_seats():
                    rem_ins = sum(st.insectes[r])
                    if rem_ins <= 0:
                        continue
                    for p in range(cfg.p_max, 0, -1):
                        if rem_ins <= 0:
                            break
                        if st.souches[r][p - 1] > 0:
                            reg = verb_regenerer(st, r, p, rem_ins, track=track)
                            rem_ins -= reg
                            if reg > 0 and track:
                                st.metrics.record_tile_material("R6", st.tour)
            quotas = quotas_repousse(st)
            for r in range(cfg.n_players):
                rem = quotas[r]
                for p in range(cfg.p_max, 0, -1):
                    if rem <= 0:
                        break
                    rem -= verb_regenerer(st, r, p, rem, track=track)
            st.repousse_applied = True
    if cfg.is_95a:
        tot = (
            st.total_arbres() + st.total_souches()
            if cfg.stumps_count_as_points
            else st.total_arbres()
        )
    else:
        tot = st.total_arbres() + st.active_or_rooted_tapir_stumps()
    return GameOver(st.tour, cause, tot, tot / float(cfg.total_init_trees))


def place_wave_pawn(
    st: CoreState,
    seat: int,
    tgt: tuple[Any, ...],
    agent: CoreAgent,
    *,
    is_wave1: bool = False,
    track: bool = True,
) -> None:
    d_i = next((i for i in (0, 1) if st.def_loc[seat][i][0] == "MAIN"), None)
    if d_i is None or tgt[0] == "PASSER_IMPASSE":
        return
    peuple = st.cfg.peuples[seat]
    if tgt[0] == "FORET":
        rf, pf = int(tgt[1]), int(tgt[2])
        if track and is_wave1 and rf != seat and not st.is_ray_empty(seat):
            st.metrics.record_tile_material("M3", st.tour)
        st.def_loc[seat][d_i] = ("FORET", rf, pf)
        _ops(st, 1, track=track)
        if (
            peuple == "M"
            and not st.has_duel_deployed()
            and agent.choose_duel(make_obs(st, seat, agent), rf, pf)
        ):
            st.duel_pos = (rf, pf)
            _ops(st, 1, track=track)
    elif tgt[0] == "FRONTIERE":
        sl = int(tgt[1])
        if (
            track
            and is_wave1
            and peuple == "O"
            and sl not in own_frontier_slots(seat, st.cfg.n_players)
        ):
            st.metrics.envol_uses += 1
        st.def_loc[seat][d_i] = ("FRONTIERE", sl, 0)
        _ops(st, 1, track=track)
    elif tgt[0] == "REVE":
        rn = int(tgt[1])
        st.def_loc[seat][d_i] = ("REVE", rn, 0)
        _ops(st, 1, track=track)
        if track and st.reve_total_occupants(rn) > 2:
            st.metrics.record_tile_material(f"R{rn}", st.tour)
        if (
            peuple == "M"
            and not st.has_duel_deployed()
            and st.effective_reve_effect(rn) == "R3_A_ELLE_FAIT_FACE"
            and agent.choose_duel(make_obs(st, seat, agent), seat, 0)
        ):
            st.duel_on_reve = rn
            _ops(st, 1, track=track)
        elif (
            peuple == "H"
            and st.tambour_reve == 0
            and (
                not st.cfg.is_95a
                or (
                    st.reve_total_occupants(rn) == 1
                    and st.reve_capacity(rn) >= 2
                )
            )
            and agent.choose_tambour(make_obs(st, seat, agent), rn)
        ):
            st.tambour_reve = rn
            _ops(st, 1, track=track)


def _apply_harpie_discard(st: CoreState, discarded_d: int, *, track: bool = True) -> None:
    sl_g4 = st.slot_of_tile("G4")
    if (
        discarded_d > 0
        and sl_g4 is not None
        and st.slot_status[sl_g4] == STATUS_ACTIVE
        and st.cfg.tile_spec("G4").effect_kind == "G4_A_SERRE_DU_SECOND_DE"
    ):
        st.harpie_die = discarded_d
        _ops(st, 1, track=track)
        if track:
            st.metrics.record_tile_material("G4", st.tour)


def _resolve_oiseau_die_choice(
    st: CoreState,
    agent: CoreAgent,
    *,
    obs_state: CoreState | None = None,
    defer_harpie: bool = False,
    track: bool = True,
) -> None:
    so = st.cfg.seat_of("O")
    if so is None:
        return
    co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
    if not ((1 <= co <= 12 or co == CARD_TILE_G8) and d1o > 0 and d2o > 0):
        return
    if d1o != d2o:
        d_lo, d_hi = min(d1o, d2o), max(d1o, d2o)
        if track:
            st.metrics.oiseau_2dice_choices += 1
            if st.active_col_tactic(d_lo) != st.active_col_tactic(d_hi):
                st.metrics.oiseau_2dice_diff_tactic += 1
        src_obs = make_obs(obs_state if obs_state is not None else st, so, agent)
        ch = agent.choose_oiseau_die(src_obs, co, (d_lo, d_hi))
        discarded_d = d_hi if ch == d_lo else d_lo
        st.hand_d1[so], st.hand_d2[so] = ch, 0
    else:
        discarded_d = d2o
        st.hand_d2[so] = 0
    if defer_harpie:
        st._secret_oiseau_discard = discarded_d
    else:
        _apply_harpie_discard(st, discarded_d, track=track)


def _engage_machine_and_boto_tokens(st: CoreState, *, track: bool = True) -> None:
    for s in st.cfg.ordered_seats():
        c = st.hand_card[s]
        if 1 <= c <= 12:
            mr, mt = unpack_machine_card(c)
            if not st.mach_retired[mr][mt]:
                st.mach_col[mr][mt] = st.hand_d1[s]
            else:
                st.mach_boxed[mr][mt] = True
            _ops(st, 1, track=track)
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.hand_card_public[s] = False
        elif c == CARD_TILE_G8:
            st.boto_track_col = st.hand_d1[s]
            _ops(st, 1, track=track)
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.hand_card_public[s] = False


def close_silence_and_open_paravents(
    st: CoreState,
    agent: CoreAgent,
    *,
    end_of_step2: bool = False,
    track: bool = True,
) -> None:
    if track:
        st.metrics._in_pre_silence = False
    if st.paravents_ouverts:
        if end_of_step2 and st.cfg.engage_tokens_end_step2:
            _engage_machine_and_boto_tokens(st, track=track)
        st._step2_cache_active = False
        st._step2_threat_cache.clear()
        return
    if st.cfg.is_95a:
        _resolve_oiseau_die_choice(st, agent, defer_harpie=True, track=track)
        if st._secret_oiseau_discard > 0:
            _apply_harpie_discard(st, st._secret_oiseau_discard, track=track)
            st._secret_oiseau_discard = 0
    else:
        _resolve_oiseau_die_choice(st, agent, defer_harpie=False, track=track)
    st.paravents_ouverts = True
    if end_of_step2 and st.cfg.engage_tokens_end_step2:
        _engage_machine_and_boto_tokens(st, track=track)
    st._step2_cache_active = False
    st._step2_threat_cache.clear()


def construct_single_slot(
    st: CoreState,
    agent: CoreAgent,
    sl: int,
    b_seats: set[int],
    *,
    track: bool = True,
) -> bool:
    cfg = st.cfg
    tid = cfg.frontier_slots[sl]
    if st.slot_status[sl] != STATUS_A_CONSTRUIRE:
        return False
    fam, gov, num = SYNERGY_META[tid]
    s_gov = cfg.seat_of(gov)
    if s_gov is None:
        return False
    builders = st.defenders_on_frontier(sl)
    entered = False
    dst_col = TRACK_LEN
    col6_was_busy = False
    if fam == FAMILLE_GARDIEN and cfg.nb_animaux >= 1:
        avail = tuple(
            t
            for t in cfg.allowed_triggers(tid)
            if len(st.gardiens_by_trig[t - 1]) < 2
        )
        if avail:
            if len(avail) == 1:
                tr_ch = avail[0]
            else:
                tr_ch = agent.choose_gardien_bandeau(
                    make_obs(st, s_gov, agent), sl, avail
                )
                if track:
                    st.metrics.record_pause(s_gov, len(avail))
            st.gardiens_by_trig[tr_ch - 1].append(num)
            if track:
                st.metrics.record_socle_pick(tid, tr_ch)
            entered = True
    elif fam == FAMILLE_REVE:
        if cfg.tile_spec(tid).effect_kind == "R9_A_IL_SIFFLE_GARDIEN_REPOND":
            free_cols = tuple(
                c for c in range(1, TRACK_LEN + 1) if st.reve_by_col[c - 1] == 0
            )
        elif cfg.is_95a:
            rm_col = next(
                (c for c in range(TRACK_LEN, 0, -1) if st.reve_by_col[c - 1] == 0),
                None,
            )
            free_cols = (rm_col,) if rm_col is not None else ()
        else:
            free_cols = (TRACK_LEN,) if st.reve_by_col[TRACK_LEN - 1] == 0 else ()
        if free_cols:
            col6_was_busy = st.reve_by_col[TRACK_LEN - 1] != 0
            if len(free_cols) == 1:
                dst_col = free_cols[0]
            else:
                ch_c = resolve_tile_choice(
                    st,
                    agent,
                    s_gov,
                    tid,
                    WINDOW_REVE_GLISSE,
                    tuple(("R9A_POSER_CASE", num, c) for c in free_cols),
                    allow_pass=False,
                    track=track,
                )
                dst_col = int(ch_c[2]) if ch_c is not None else free_cols[0]
            st.reve_by_col[dst_col - 1] = num
            entered = True
    elif fam == FAMILLE_CROISSANCE:
        ncells = list_nid_parcels(st, sl)
        if ncells:
            if len(ncells) == 1:
                nr, np = ncells[0]
            else:
                nr, np = agent.choose_nid_parcel(
                    make_obs(st, s_gov, agent), sl, ncells
                )
                if track:
                    st.metrics.record_pause(s_gov, len(ncells))
            st.nids[nr][np - 1] = num
            entered = True
    if entered:
        st.slot_status[sl] = STATUS_ACTIVE
        for sb, db in builders:
            st.def_loc[sb][db] = ("MAIN", 0, 0)
        _ops(st, 1 + len(builders), track=track)
        if track:
            st.metrics.tiles_total += 1
            st.metrics.tile_built_by_id[tid] = (
                st.metrics.tile_built_by_id.get(tid, 0) + 1
            )
            st.metrics.tile_first_build_turn_by_id.setdefault(tid, st.tour)
            if st.tour <= 3:
                st.metrics.tiles_t1_t3 += 1
        if fam == FAMILLE_REVE:
            if (
                track
                and cfg.tile_spec(tid).effect_kind == "R9_A_IL_SIFFLE_GARDIEN_REPOND"
                and (dst_col != TRACK_LEN or col6_was_busy)
            ):
                st.metrics.record_tile_material(tid, st.tour)
            check_and_trigger_mycelium_on_entry(st, num, dst_col, track=track)
        if cfg.is_95a:
            fire_trigger(
                st,
                agent,
                SOCLE_RENFORT,
                target_rays=set(cfg.frontier_rays(sl)),
                track=track,
            )
        elif len(b_seats) >= 2:
            fire_trigger(
                st, agent, TRIG_ENTRAIDE, involved_seats=b_seats, track=track
            )
    return entered


def run_step3_constructions(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    cfg = st.cfg
    n = cfg.n_players
    st.etape = 3
    if track:
        st.metrics.reset_chain()
    for s_gov in cfg.ordered_seats():
        p_gov = cfg.peuples[s_gov]
        comp = sorted(
            [
                sl
                for sl, tid in enumerate(cfg.frontier_slots)
                if SYNERGY_META[tid][1] == p_gov
                and st.slot_status[sl] == STATUS_A_CONSTRUIRE
                and len(st.defenders_on_frontier(sl)) == 2
            ],
            key=lambda sl_i: cfg.frontier_slots[sl_i],
        )
        if len(comp) == 2:
            sl0, sl1 = comp[0], comp[1]
            tid0, tid1 = cfg.frontier_slots[sl0], cfg.frontier_slots[sl1]
            fam0, fam1 = SYNERGY_META[tid0][0], SYNERGY_META[tid1][0]
            shared_host = (fam0 == FAMILLE_REVE and fam1 == FAMILLE_REVE) or (
                fam0 == FAMILLE_GARDIEN
                and fam1 == FAMILLE_GARDIEN
                and bool(
                    set(cfg.allowed_triggers(tid0)) & set(cfg.allowed_triggers(tid1))
                )
            )
            if cfg.is_95a:
                rays_pair = set(cfg.frontier_rays(sl0)) | set(cfg.frontier_rays(sl1))
                has_adj_renfort = any(
                    (sl_g := cfg.slot_of_tile(f"G{g_n}")) is not None
                    and bool(set(cfg.frontier_rays(sl_g)) & rays_pair)
                    for g_n in st.gardiens_by_trig[SOCLE_RENFORT - 1]
                )
                potential_entraide = (
                    FAMILLE_GARDIEN in (fam0, fam1) or has_adj_renfort
                )
            else:
                potential_entraide = any(
                    len({sb for sb, _ in st.defenders_on_frontier(sl_x)}) >= 2
                    for sl_x in (sl0, sl1)
                )
            if track and (shared_host or potential_entraide):
                st.metrics.record_pause(s_gov, 2)
            s0, s1 = agent.choose_construction_order(
                make_obs(st, s_gov, agent), ((sl0, sl1), (sl1, sl0))
            )
            comp = [s0, s1]
        for sl in comp:
            builders = st.defenders_on_frontier(sl)
            b_seats = {sb for sb, _ in builders}
            construct_single_slot(st, agent, sl, b_seats, track=track)
    for sl in range(2 * n):
        if st.is_active_perchoir_slot(sl):
            defs_p = sorted(
                st.defenders_on_frontier(sl),
                key=lambda it: (cfg.peuple_prio(cfg.peuples[it[0]]), it[1]),
            )
            for sb, db in defs_p[1:]:
                st.def_loc[sb][db] = ("MAIN", 0, 0)
                _ops(st, 1, track=track)
            continue
        for sb, db in st.defenders_on_frontier(sl):
            st.def_loc[sb][db] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)


def _return_gardien_to_free_socle_95a(
    st: CoreState,
    agent: CoreAgent,
    sm: int,
    sl_g: int,
    tid_g: str,
    g_num: int,
    *,
    track: bool = True,
) -> None:
    avail_s = tuple(
        t
        for t in (SOCLE_GARDE, SOCLE_RIPOSTE, SOCLE_RENFORT)
        if len(st.gardiens_by_trig[t - 1]) < 2
    )
    if not avail_s:
        verb_demonter(st, sl_g, track=track)
        return
    if len(avail_s) == 1:
        tr_ch = avail_s[0]
    else:
        tr_ch = agent.choose_gardien_bandeau(make_obs(st, sm, agent), sl_g, avail_s)
        if track:
            st.metrics.record_pause(sm, len(avail_s))
    st.gardiens_by_trig[tr_ch - 1].append(g_num)
    if track:
        st.metrics.record_socle_pick(tid_g, tr_ch)
    _ops(st, 1, track=track)


def _resolve_g1b_ambush(
    st: CoreState, agent: CoreAgent, picker_seat: int, *, track: bool = True
) -> None:
    from engine.effects_v9 import apply_tile_option

    cfg = st.cfg
    n = cfg.n_players
    sm = cfg.seat_of("M")
    assert sm is not None
    if track:
        st.metrics.record_tile_material("G1", st.tour)
    adj = tuple(
        sorted(
            dict.fromkeys((picker_seat, (picker_seat - 1) % n, (picker_seat + 1) % n)),
            key=lambda rm_i: cfg.peuple_prio(cfg.peuples[rm_i]),
        )
    )
    et_opts = tuple(
        ("ETOUFFER", rm, mt)
        for rm in adj
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if st.mach_col[rm][mt] > 0 and not st.mach_retired[rm][mt]
    )
    ch_et = resolve_tile_choice(
        st, agent, sm, "G1", WINDOW_GARDIEN, et_opts, allow_pass=False, track=track
    )
    if ch_et is not None:
        apply_tile_option(st, agent, ch_et, track=track)
    st.tile_in_bag_cycle.discard("G1")
    sl_g1 = st.slot_of_tile("G1")
    b_idx = st.g1_last_bandeau or 1
    st.g1_last_bandeau = 0
    if sl_g1 is not None:
        if cfg.is_95a:
            _return_gardien_to_free_socle_95a(st, agent, sm, sl_g1, "G1", 1, track=track)
        elif len(st.gardiens_by_trig[b_idx - 1]) < 2:
            ret_opts = (("RETOUR_G1_ACTIF", b_idx), ("RETOUR_G1_REPOUSSE", sl_g1))
            ch_r = resolve_tile_choice(
                st,
                agent,
                sm,
                "G1",
                WINDOW_GARDIEN,
                ret_opts,
                allow_pass=False,
                track=track,
            )
            if ch_r is not None:
                apply_tile_option(st, agent, ch_r, track=track)
            else:
                verb_enraciner(st, sl_g1, track=track)
        else:
            verb_enraciner(st, sl_g1, track=track)


def _resolve_g8b_boto(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    from engine.effects_v9 import apply_tile_option

    cfg = st.cfg
    seats_ord = cfg.ordered_seats()
    sm = cfg.seat_of("M")
    assert sm is not None
    if track:
        st.metrics.record_tile_material("G8", st.tour)
    st.boto_track_col = 0
    st.tile_in_bag_cycle.discard("G8")
    if st.alt_reserve > 0:
        alt_opts = tuple(
            ("ALTERER", rm, mt)
            for rm in seats_ord
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.is_machine_in_forest(rm, mt)
        )
        ch_a = resolve_tile_choice(
            st, agent, sm, "G8", WINDOW_GARDIEN, alt_opts, allow_pass=False, track=track
        )
        if ch_a is not None:
            apply_tile_option(st, agent, ch_a, track=track)
    sl_g8 = st.slot_of_tile("G8")
    if sl_g8 is not None:
        if cfg.is_95a:
            _return_gardien_to_free_socle_95a(st, agent, sm, sl_g8, "G8", 8, track=track)
            return
        avail_b = tuple(
            t for t in cfg.allowed_triggers("G8") if len(st.gardiens_by_trig[t - 1]) < 2
        )
        if not avail_b:
            verb_demonter(st, sl_g8, track=track)
        elif len(avail_b) == 1:
            st.gardiens_by_trig[avail_b[0] - 1].append(8)
            _ops(st, 1, track=track)
        else:
            tr_ch = agent.choose_gardien_bandeau(
                make_obs(st, sm, agent), sl_g8, avail_b
            )
            if track:
                st.metrics.record_pause(sm, len(avail_b))
            st.gardiens_by_trig[tr_ch - 1].append(8)
            _ops(st, 1, track=track)


def _resolve_reve_action_and_close(
    st: CoreState,
    agent: CoreAgent,
    col_c: int,
    r_num: int,
    seats_ord: list[int],
    se: int | None,
    *,
    is_deferred_r3a: bool = False,
    track: bool = True,
) -> None:
    from engine.effects_v9 import apply_tile_option

    cfg = st.cfg
    tot_occ = st.reve_total_occupants(r_num)
    if tot_occ <= 0 or st.reve_col(r_num) != col_c:
        return
    tid_r = f"R{r_num}"
    sl_r = st.slot_of_tile(tid_r)
    assert sl_r is not None
    s_gov = cfg.seat_of(SYNERGY_META[tid_r][1])
    assert s_gov is not None

    r_seats = set(st.reve_all_occupant_seats(r_num))
    has_tamb = st.tambour_reve == r_num
    eff_r = st.effective_reve_effect(r_num)
    saved_defs_r = (
        sorted(
            st.defenders_on_reve_tile(r_num),
            key=lambda it: (cfg.peuple_prio(cfg.peuples[it[0]]), it[1]),
        )
        if eff_r == "R3_B_LA_CHARGE_APRES_LE_SONGE"
        else []
    )

    st.reve_resolved_this_turn.add(r_num)
    any_token_left = any(
        st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
        for rm in seats_ord
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
    )
    did_etouffer: tuple[int, int] | None = None
    if is_deferred_r3a and any_token_left:
        if st.tambour_reve == r_num:
            st.tambour_reve = 0
            _ops(st, 1, track=track)
    elif eff_r == "R5_A_LE_GRAND_CONSEIL":
        if track:
            st.metrics.reve_gliss += 1
            st.metrics.record_tile_material(tid_r, st.tour)
        for _ in range(tot_occ):
            if st.reve_col(r_num) is None:
                break
            verb_glisser(st, r_num, track=track)
        if has_tamb and (cfg.is_95a or st.reve_col(r_num) is not None):
            if track:
                st.metrics.tambour_uses += 1
            if st.tambour_reve == r_num:
                st.tambour_reve = 0
                _ops(st, 1, track=track)
            if not cfg.is_95a and st.reve_col(r_num) is not None:
                r2c_list = _active_reves_with_effect(st, "R2_C_DOUBLE_ECHO_DU_TAMBOUR")
                if r2c_list:
                    gl = verb_glisser_saut(st, r_num, 2, track=track)
                    if gl and track:
                        for rn_2c, _sl_2c in r2c_list:
                            st.metrics.record_tile_material(f"R{rn_2c}", st.tour)
                else:
                    verb_glisser(st, r_num, track=track)
    else:
        act_m = [
            (rm, mt)
            for rm in seats_ord
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
        ]
        should_etouffer = (
            not is_deferred_r3a
            and bool(act_m)
            and (tot_occ >= 2 or eff_r == "R9_C_BRUME_HAUTES_BRANCHES")
        )
        if should_etouffer:
            if track:
                st.metrics.reve_etouff += 1
            if len(act_m) == 1:
                rm, mt = act_m[0]
            else:
                rm, mt = agent.choose_reve_etouffer(
                    make_obs(st, s_gov, agent), col_c, tuple(act_m)
                )
                if track:
                    st.metrics.record_pause(s_gov, len(act_m))
            verb_etouffer(st, rm, mt, track=track)
            did_etouffer = (rm, mt)
            so = cfg.seat_of("O")
            if track and eff_r == "R9_C_BRUME_HAUTES_BRANCHES" and (
                tot_occ == 1 or (so is not None and so in r_seats)
            ):
                st.metrics.record_tile_material(tid_r, st.tour)
            alter_by_occ = (se is not None and se in r_seats) or (
                eff_r == "R9_C_BRUME_HAUTES_BRANCHES"
                and so is not None
                and so in r_seats
            )
            r2a_seve_list = (
                _active_reves_with_effect(st, "R2_A_SEVE")
                if cfg.is_95a
                else []
            )
            if alter_by_occ:
                verb_alterer(st, rm, mt, track=track)
            elif r2a_seve_list and verb_alterer(st, rm, mt, track=track) and track:
                for rn_s, _sl_s in r2a_seve_list:
                    st.metrics.record_tile_material(f"R{rn_s}", st.tour)
            dispatch_tile_window(
                st,
                agent,
                TileContext(
                    slot_idx=sl_r,
                    tile_id=tid_r,
                    gouverneur_seat=s_gov,
                    window=WINDOW_REVE_ETOUFFE,
                    reve_col=col_c,
                    trigger_machine=(rm, mt),
                    just_etouffed=True,
                ),
                track=track,
            )
        else:
            if track:
                st.metrics.reve_gliss += 1
            dispatch_tile_window(
                st,
                agent,
                TileContext(
                    slot_idx=sl_r,
                    tile_id=tid_r,
                    gouverneur_seat=s_gov,
                    window=WINDOW_REVE_GLISSE,
                    reve_col=col_c,
                ),
                track=track,
            )
            if cfg.is_95a:
                for _ in range(tot_occ):
                    if st.reve_col(r_num) is None:
                        break
                    verb_glisser(st, r_num, track=track)
            else:
                verb_glisser(st, r_num, track=track)

        if has_tamb:
            if cfg.is_95a:
                if track:
                    st.metrics.tambour_uses += 1
                if st.tambour_reve == r_num:
                    st.tambour_reve = 0
                    _ops(st, 1, track=track)
                if eff_r == "R1_C_RESONANCE_TROIS_ANNEAUX":
                    _trigger_r1c_resonance(
                        st,
                        agent,
                        r1c_slots=[(r_num, sl_r)],
                        just_slid_rn=r_num,
                        track=track,
                    )
            elif eff_r == "R1_A_LA_TRANSE":
                pass
            else:
                if track:
                    st.metrics.tambour_uses += 1
                if st.tambour_reve == r_num:
                    st.tambour_reve = 0
                    _ops(st, 1, track=track)
                r1c_self = (
                    [(r_num, sl_r)]
                    if eff_r == "R1_C_RESONANCE_TROIS_ANNEAUX"
                    else []
                )
                r2c_list = _active_reves_with_effect(
                    st, "R2_C_DOUBLE_ECHO_DU_TAMBOUR"
                )
                if r2c_list:
                    gl = verb_glisser_saut(st, r_num, 2, track=track)
                    if gl and track:
                        for rn_2c, _sl_2c in r2c_list:
                            st.metrics.record_tile_material(f"R{rn_2c}", st.tour)
                else:
                    gl = verb_glisser(st, r_num, track=track)
                if gl and r1c_self:
                    _trigger_r1c_resonance(
                        st,
                        agent,
                        r1c_slots=r1c_self,
                        just_slid_rn=r_num,
                        track=track,
                    )

    if st.reve_col(r_num) == col_c and st.track_mycelium[col_c - 1] > 0:
        check_and_trigger_mycelium_on_entry(st, r_num, col_c, track=track)

    # Cloture systematique
    if eff_r == "R3_B_LA_CHARGE_APRES_LE_SONGE" and saved_defs_r:
        r0, r1 = cfg.frontier_rays(sl_r)
        dep_cells = [
            (dr, dp)
            for dr in sorted((r0, r1), key=lambda ry: cfg.peuple_prio(cfg.peuples[ry]))
            for dp in range(1, cfg.p_max + 1)
            if st.est_boisee(dr, dp)
        ]
        for sr, dr_i in saved_defs_r:
            if dep_cells:
                opts_dep = tuple(
                    ("R3B_DEPLOYER", dr, dp, sr, dr_i) for dr, dp in dep_cells
                )
                ch_d = resolve_tile_choice(
                    st,
                    agent,
                    s_gov,
                    tid_r,
                    WINDOW_REVE_GLISSE,
                    opts_dep,
                    allow_pass=False,
                    track=track,
                )
                assert ch_d is not None
                apply_tile_option(st, agent, ch_d, track=track)
                if track:
                    st.metrics.record_tile_material(tid_r, st.tour)
                dr_t, dp_t = int(ch_d[1]), int(ch_d[2])
                if cfg.peuples[sr] == "M" and not st.has_duel_deployed():
                    if track:
                        st.metrics.record_pause(sr, 2)
                    if agent.choose_duel(make_obs(st, sr, agent), dr_t, dp_t):
                        st.duel_pos = (dr_t, dp_t)
                        _ops(st, 1, track=track)
            elif st.def_loc[sr][dr_i][0] == "REVE":
                st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
                _ops(st, 1, track=track)
    else:
        rem_defs = st.defenders_on_reve_tile(r_num)
        if rem_defs:
            for sr, dr_i in rem_defs:
                st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
            _ops(st, len(rem_defs), track=track)

    if st.reve_trap_defs[r_num] > 0:
        st.r_trap_reserve += st.reve_trap_defs[r_num]
        _ops(st, st.reve_trap_defs[r_num], track=track)
        st.reve_trap_defs[r_num] = 0
    if st.reve_insect_defs[r_num] > 0:
        st.essaim_reserve += st.reve_insect_defs[r_num]
        _ops(st, st.reve_insect_defs[r_num], track=track)
        st.reve_insect_defs[r_num] = 0
    if st.duel_on_reve == r_num:
        st.duel_on_reve = 0
        _ops(st, 1, track=track)
    if cfg.is_95a and st.tambour_reve == r_num:
        st.tambour_reve = 0
        _ops(st, 1, track=track)

    if cfg.is_95a:
        if did_etouffer is not None:
            fire_trigger(
                st,
                agent,
                SOCLE_GARDE,
                target_ray=did_etouffer[0],
                trigger_machine=did_etouffer,
                just_etouffed=True,
                track=track,
            )
    elif tot_occ >= 2 and len(r_seats) >= 2:
        fire_trigger(st, agent, TRIG_ENTRAIDE, involved_seats=r_seats, track=track)


def _m1_active_pos(st: CoreState) -> tuple[int, int, str] | None:
    sl1 = st.slot_of_tile("M1")
    if sl1 is None or st.slot_status[sl1] != STATUS_ACTIVE:
        return None
    eff1 = st.cfg.tile_spec("M1").effect_kind
    if eff1 not in ("M1_B_LA_TOUR_DE_GUET", "M1_C_REMPART_D_ARGILE_ROUGE"):
        return None
    for r in range(st.cfg.n_players):
        for pi in range(st.cfg.p_max):
            if st.nids[r][pi] == 1:
                return r, pi + 1, eff1
    return None


def _is_m1b_neighbor(st: CoreState, m1_r: int, m1_p: int, rm: int, p_cur: int) -> bool:
    if (rm, p_cur) == (m1_r, m1_p):
        return False
    n = st.cfg.n_players
    if rm == m1_r:
        return p_cur in (
            st.next_boisee_vers_coeur(m1_r, m1_p),
            st.next_boisee_vers_bordure(m1_r, m1_p),
        )
    return p_cur == m1_p and rm in ((m1_r - 1) % n, (m1_r + 1) % n)


def _find_r8a_trap_mirror(st: CoreState, rm: int, p_cur: int) -> tuple[int, int] | None:
    for _rn8, sl8 in _active_reves_with_effect(st, "R8_A_LE_REFLET_DES_PIEGES"):
        r0, r1 = st.cfg.frontier_rays(sl8)
        if rm in (r0, r1):
            r_oth = r1 if rm == r0 else r0
            if st.est_boisee(r_oth, p_cur) and st.pieges[r_oth][p_cur - 1] > 0:
                return r_oth, p_cur
    return None


def _is_m2a_fosse(st: CoreState, rm: int, p_cur: int) -> bool:
    sl2 = st.slot_of_tile("M2")
    if (
        sl2 is None
        or st.slot_status[sl2] != STATUS_ACTIVE
        or st.cfg.tile_spec("M2").effect_kind != "M2_A_LA_FOSSE_GROUILLANTE"
    ):
        return False
    return rm in st.cfg.frontier_rays(sl2) and st.insectes[rm][p_cur - 1] >= 2


def _fire_r7a_furtivite(
    st: CoreState,
    agent: CoreAgent,
    moved: bool,
    rm: int,
    mt: int,
    orig_p: int,
    *,
    track: bool,
) -> None:
    if moved and st.is_machine_in_forest(rm, mt) and not st.cfg.is_95a:
        fire_trigger(
            st,
            agent,
            TRIG_FURTIVITE,
            target_ray=rm,
            trigger_machine=(rm, mt),
            trigger_origin_parcel=orig_p,
            track=track,
        )


def run_step4_assaut(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    from engine.effects_v9 import apply_tile_option

    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    st.etape = 4
    st.current_assaut_col = 0
    st.mach_activated_this_turn = [[False, False] for _ in range(n)]
    st.mach_g9_released = [[False, False] for _ in range(n)]
    st.reve_resolved_this_turn.clear()
    if track:
        st.metrics.reset_chain()
        st.metrics._in_mid_strike = False
    _ops(st, n, track=track)

    # 4.A.1 Jetons Machine + Faux Jeton G8:B (sauf si deja engages fin E2 par SONDE_M1)
    if not cfg.engage_tokens_end_step2 or any(
        st.hand_card[s] == CARD_TILE_G8 or (1 <= st.hand_card[s] <= 12)
        for s in seats_ord
    ):
        _engage_machine_and_boto_tokens(st, track=track)

    # 4.A.1b G1:B Rodeur invisible dans les fourrets
    for s in seats_ord:
        if st.hand_card[s] == CARD_TILE_G1:
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.hand_card_public[s] = False
            _ops(st, 1, track=track)
            _resolve_g1b_ambush(st, agent, s, track=track)

    # 4.A.2 Defenseurs infiltres
    continus_4a = lire_effets_continus(st)
    for s in seats_ord:
        c = st.hand_card[s]
        if is_saboteur_card(c):
            os_i, od_i = unpack_saboteur_card(c)
            adj = tuple(
                sorted(
                    dict.fromkeys((s, (s - 1) % n, (s + 1) % n)),
                    key=lambda rm_i: cfg.peuple_prio(cfg.peuples[rm_i]),
                )
            )
            rec_l: list[tuple[int, int]] = []
            blocked_m1a = False
            for rm in adj:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if not st.is_machine_in_forest(rm, mt):
                        continue
                    if peut_machine_reculer(st, rm, mt, continus_4a):
                        rec_l.append((rm, mt))
                    elif (
                        st.next_machine_vers_bordure(rm, st.mach_pos[rm][mt])
                        is not None
                    ):
                        blocked_m1a = True
            if track and blocked_m1a:
                st.metrics.record_tile_material("M1", st.tour)
            chosen: tuple[int, int] | None = None
            if len(rec_l) == 1:
                chosen = rec_l[0]
            elif len(rec_l) >= 2:
                chosen = agent.choose_saboteur_target(
                    make_obs(st, s, agent), tuple(rec_l)
                )
                if track:
                    st.metrics.record_pause(s, len(rec_l))
            st.hand_card[s] = CARD_NONE
            st.hand_card_public[s] = False
            st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)
            if track:
                st.metrics.saboteurs_resolved += 1
            if chosen is not None:
                verb_reculer(
                    st, agent, chosen[0], chosen[1], from_gardien=False, track=track
                )

    # 4.A.3 Eclosion des Nids actifs
    si = cfg.seat_of("I")
    if si is not None:
        active_nids = [
            (m_num, r, p)
            for m_num in range(1, 6)
            for r in range(n)
            for p in range(1, cfg.p_max + 1)
            if st.nids[r][p - 1] == m_num
        ]
        for m_num, nr, np in active_nids:
            tid_m = f"M{m_num}"
            sl_m = st.slot_of_tile(tid_m)
            assert sl_m is not None
            defn_m = get_tile_effect(cfg.tile_spec(tid_m).effect_kind)
            if not defn_m.replaces_base_eclosion and st.essaim_reserve > 0:
                d_cells = cases_eclosion(st, nr, np)
                if len(d_cells) == 1:
                    dr_c, dp_c = d_cells[0]
                else:
                    dr_c, dp_c = agent.choose_eclosion_cell(
                        make_obs(st, si, agent), m_num, d_cells
                    )
                    if track:
                        st.metrics.record_pause(si, len(d_cells))
                verb_pondre(st, dr_c, dp_c, 1, track=track)
            dispatch_tile_window(
                st,
                agent,
                TileContext(
                    slot_idx=sl_m,
                    tile_id=tid_m,
                    gouverneur_seat=si,
                    window=WINDOW_NID_ECLOSION,
                    nid_pos=(nr, np),
                ),
                track=track,
            )

    # 4.B Parcours des cases 1 .. 6
    se = cfg.seat_of("E")
    sl_m3 = st.slot_of_tile("M3")
    has_m3a = (
        sl_m3 is not None
        and cfg.tile_spec("M3").effect_kind == "M3_A_LE_NID_TOMBE"
    )
    for col_c in range(1, TRACK_LEN + 1):
        st.current_assaut_col = col_c
        if st.boto_track_col == col_c:
            _resolve_g8b_boto(st, agent, track=track)

        r_num = st.reve_by_col[col_c - 1]
        deferred_r3a = 0
        if r_num > 0 and st.reve_total_occupants(r_num) > 0:
            if (
                r_num == 2
                and cfg.tile_spec("R2").effect_kind == "R2_A_LA_MEMOIRE_DES_SONGES"
            ):
                rep_reves = [
                    rn_rep
                    for rn_rep in range(1, 11)
                    if rn_rep != 2
                    and (sl_rep := st.slot_of_tile(f"R{rn_rep}")) is not None
                    and st.slot_status[sl_rep] == STATUS_REPOUSSE
                ]
                if rep_reves:
                    s_r2 = cfg.seat_of("E")
                    assert s_r2 is not None
                    opts_mem = tuple(("MEMOIRE_AIEULE", rn_rep) for rn_rep in rep_reves)
                    ch_mem = resolve_tile_choice(
                        st,
                        agent,
                        s_r2,
                        "R2",
                        WINDOW_REVE_GLISSE,
                        opts_mem,
                        allow_pass=False,
                        track=track,
                    )
                    if ch_mem is not None:
                        apply_tile_option(st, agent, ch_mem, track=track)

            if st.effective_reve_effect(r_num) == "R3_A_ELLE_FAIT_FACE":
                deferred_r3a = r_num
            else:
                _resolve_reve_action_and_close(
                    st,
                    agent,
                    col_c,
                    r_num,
                    seats_ord,
                    se,
                    is_deferred_r3a=False,
                    track=track,
                )

        while True:
            nxt_mach: tuple[int, int] | None = None
            for rm in seats_ord:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if (
                        st.mach_col[rm][mt] == col_c
                        and not st.mach_retired[rm][mt]
                        and not st.mach_activated_this_turn[rm][mt]
                    ):
                        nxt_mach = (rm, mt)
                        break
                if nxt_mach is not None:
                    break
            if nxt_mach is None:
                break
            rm, mt = nxt_mach
            st.mach_activated_this_turn[rm][mt] = True

            if st.mach_trapped_anaconda[rm][mt] > 0:
                continue
            if (rm, mt) in st.captive_by_slot.values():
                verb_etouffer(st, rm, mt, track=track)
                continue

            if track:
                st.metrics._in_mid_strike = True
            try:
                if st.mach_alt[rm][mt] > 0:
                    p_alt = st.mach_pos[rm][mt]
                    sl_m5 = st.slot_of_tile("M5")
                    if (
                        sl_m5 is not None
                        and st.slot_status[sl_m5] == STATUS_ACTIVE
                        and cfg.tile_spec("M5").effect_kind
                        == "M5_C_SPORES_D_ENVOUTEMENT"
                        and p_alt > 0
                        and st.insectes[rm][p_alt - 1] >= 1
                    ):
                        st.insectes[rm][p_alt - 1] -= 1
                        st.essaim_reserve += 1
                        if track:
                            st.metrics.alt_triggered += 1
                            st.metrics.record_tile_material("M5", st.tour)
                        _ops(st, 1, track=track)
                    else:
                        st.mach_alt[rm][mt] -= 1
                        st.alt_reserve += 1
                        if track:
                            st.metrics.alt_triggered += 1
                        _ops(st, 1, track=track)
                    if track:
                        st.metrics._in_mid_strike = False
                    if cfg.is_95a:
                        verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)
                        fire_trigger(
                            st,
                            agent,
                            SOCLE_GARDE,
                            target_ray=rm,
                            trigger_machine=(rm, mt),
                            trigger_origin_parcel=p_alt,
                            track=track,
                        )
                        if st.mach_col[rm][mt] == col_c:
                            verb_etouffer(st, rm, mt, track=track)
                    else:
                        verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                        verb_etouffer(st, rm, mt, track=track)
                    continue

                tac = st.active_col_tactic(col_c)
                rn_col = st.reve_by_col[col_c - 1]
                is_r7a = (
                    rn_col > 0
                    and st.effective_reve_effect(rn_col) == "R7_A_LA_FORET_A_L_ENVERS"
                )
                r7a_moved = False
                orig_p_r7a = 0
                if is_r7a:
                    orig_p_r7a = st.mach_pos[rm][mt]
                    steps_rev = (
                        2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
                    )
                    _, r7a_moved = _reverse_pas2_r7a(
                        st, rm, mt, steps_rev, track=track
                    )
                    if track and (
                        r7a_moved
                        or (
                            steps_rev > 0
                            and destination_avance(st, rm, mt, steps_rev)[0]
                            != orig_p_r7a
                        )
                    ):
                        st.metrics.record_tile_material(f"R{rn_col}", st.tour)
                else:
                    if tac == TAC_DEVANT:
                        verb_avancer(st, rm, mt, 1, track=track)
                    elif tac == TAC_AU_LOIN:
                        verb_avancer(st, rm, mt, 2, track=track)

                p_cur = st.mach_pos[rm][mt]
                if st.ground_alt[rm][p_cur - 1] > 0:
                    host_sl = st.ground_alt_host_slot[rm][p_cur - 1]
                    st.ground_alt[rm][p_cur - 1] -= 1
                    if st.ground_alt[rm][p_cur - 1] == 0:
                        st.ground_alt_host_slot[rm][p_cur - 1] = -1
                    st.mach_alt[rm][mt] += 1
                    if track:
                        st.metrics.alt_placed += 1
                        if 0 <= host_sl < len(cfg.frontier_slots):
                            st.metrics.record_tile_material(
                                cfg.frontier_slots[host_sl], st.tour
                            )
                    _ops(st, 1, track=track)
                    verb_etouffer(st, rm, mt, track=track)
                    if track:
                        st.metrics._in_mid_strike = False
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                if has_m3a and st.nids[rm][p_cur - 1] == 3 and sl_m3 is not None:
                    if track:
                        st.metrics.record_tile_material("M3", st.tour)
                        st.metrics._in_mid_strike = False
                    verb_reculer(st, agent, rm, mt, from_gardien=cfg.is_95a, track=track)
                    verb_demonter(st, sl_m3, track=track)
                    if cfg.is_95a:
                        fire_trigger(
                            st,
                            agent,
                            SOCLE_GARDE,
                            target_ray=rm,
                            trigger_machine=(rm, mt),
                            trigger_origin_parcel=p_cur,
                            track=track,
                        )
                        if st.mach_col[rm][mt] == col_c:
                            verb_etouffer(st, rm, mt, track=track)
                    else:
                        verb_etouffer(st, rm, mt, track=track)
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                if st.pieges[rm][p_cur - 1] > 0:
                    st.pieges[rm][p_cur - 1] -= 1
                    st.r_trap_reserve += 1
                    if track:
                        st.metrics.traps_triggered += 1
                        st.metrics._in_mid_strike = False
                    _ops(st, 1, track=track)
                    if cfg.is_95a:
                        verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)
                        fire_trigger(
                            st,
                            agent,
                            SOCLE_GARDE,
                            target_ray=rm,
                            trigger_machine=(rm, mt),
                            trigger_origin_parcel=p_cur,
                            track=track,
                        )
                        if st.mach_col[rm][mt] == col_c:
                            verb_etouffer(st, rm, mt, track=track)
                    else:
                        verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                        verb_etouffer(st, rm, mt, track=track)
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                mir_trap = _find_r8a_trap_mirror(st, rm, p_cur)
                if mir_trap is not None:
                    mr_r, mr_p = mir_trap
                    st.pieges[mr_r][mr_p - 1] -= 1
                    st.r_trap_reserve += 1
                    if track:
                        st.metrics.traps_triggered += 1
                        for rn_8, sl_8 in _active_reves_with_effect(
                            st, "R8_A_LE_REFLET_DES_PIEGES"
                        ):
                            if rm in cfg.frontier_rays(sl_8):
                                st.metrics.record_tile_material(
                                    f"R{rn_8}", st.tour
                                )
                        st.metrics._in_mid_strike = False
                    _ops(st, 1, track=track)
                    if cfg.is_95a:
                        verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)
                        fire_trigger(
                            st,
                            agent,
                            SOCLE_GARDE,
                            target_ray=rm,
                            trigger_machine=(rm, mt),
                            trigger_origin_parcel=p_cur,
                            track=track,
                        )
                        if st.mach_col[rm][mt] == col_c:
                            verb_etouffer(st, rm, mt, track=track)
                    else:
                        verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                        verb_etouffer(st, rm, mt, track=track)
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                if _is_m2a_fosse(st, rm, p_cur):
                    st.insectes[rm][p_cur - 1] -= 2
                    st.essaim_reserve += 2
                    if track:
                        st.metrics.traps_triggered += 1
                        st.metrics.record_tile_material("M2", st.tour)
                        st.metrics._in_mid_strike = False
                    _ops(st, 2, track=track)
                    if cfg.is_95a:
                        verb_reculer(st, agent, rm, mt, from_gardien=True, track=track)
                        fire_trigger(
                            st,
                            agent,
                            SOCLE_GARDE,
                            target_ray=rm,
                            trigger_machine=(rm, mt),
                            trigger_origin_parcel=p_cur,
                            track=track,
                        )
                        if st.mach_col[rm][mt] == col_c:
                            verb_etouffer(st, rm, mt, track=track)
                    else:
                        verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                        verb_etouffer(st, rm, mt, track=track)
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                base_s = cfg.dotation[p_cur - 1]
                raw_seuil = (
                    base_s + 1
                    if tac == TAC_SUR_PLACE
                    else (max(1, base_s - 1) if tac == TAC_AU_LOIN else base_s)
                )
                teju_delta = 0
                if st.track_bug_teju[col_c - 1] > 0:
                    st.track_bug_teju[col_c - 1] -= 1
                    st.essaim_reserve += 1
                    teju_delta = -1
                    _ops(st, 1, track=track)
                seuil = max(
                    1,
                    raw_seuil
                    + teju_delta
                    + query_continuous_seuil_delta(st, col_c, rm, p_cur, tac),
                )

                if track:
                    st.metrics.total_strikes += 1
                m1_info = _m1_active_pos(st)
                use_m1b = (
                    m1_info is not None
                    and m1_info[2] == "M1_B_LA_TOUR_DE_GUET"
                    and _is_m1b_neighbor(st, m1_info[0], m1_info[1], rm, p_cur)
                )
                defs_cell = st.defenders_on_cell(rm, p_cur)
                defs_m1b = (
                    st.defenders_on_cell(m1_info[0], m1_info[1])
                    if use_m1b and m1_info is not None
                    else []
                )
                all_defs = defs_cell + defs_m1b
                d_cnt = len(all_defs)
                for sd, di in all_defs:
                    st.def_loc[sd][di] = ("MAIN", 0, 0)
                b_duel = 0
                cuirasse_used = False
                if st.duel_pos == (rm, p_cur) or (
                    use_m1b
                    and m1_info is not None
                    and st.duel_pos == (m1_info[0], m1_info[1])
                ):
                    b_duel += 1
                    st.duel_pos = None
                    if track:
                        st.metrics.duel_uses += 1
                if st.duel_cuirasse_pos == (rm, p_cur):
                    b_duel += 1
                    cuirasse_used = True
                    st.duel_cuirasse_pos = None
                    if track:
                        st.metrics.duel_uses += 1
                        st.metrics.record_tile_material("G7", st.tour)
                _ops(st, d_cnt + b_duel, track=track)
                ins_local = st.insectes[rm][p_cur - 1]
                ins_m1b = (
                    st.insectes[m1_info[0]][m1_info[1] - 1]
                    if use_m1b and m1_info is not None
                    else 0
                )
                if track and use_m1b and (
                    defs_m1b
                    or ins_m1b > 0
                    or (m1_info is not None and b_duel > 0 and st.duel_pos is None)
                ):
                    st.metrics.record_tile_material("M1", st.tour)
                ins_p = ins_local + ins_m1b
                c_bon = query_continuous_defense_bonus(st, rm, p_cur)
                if track and st.souches[rm][p_cur - 1] > 0:
                    for rn_r8, sl_r8 in _active_reves_with_effect(st, "R8_A_RACINES"):
                        if rm in cfg.frontier_rays(sl_r8):
                            st.metrics.record_tile_material(f"R{rn_r8}", st.tour)
                if (
                    track
                    and rn_col > 0
                    and st.effective_reve_effect(rn_col) == "R3_A_ELLE_FAIT_FACE"
                    and st.reve_total_occupants(rn_col) > 0
                ):
                    st.metrics.record_tile_material(f"R{rn_col}", st.tour)
                total_f = d_cnt + b_duel + c_bon + ins_p

                if total_f >= seuil:
                    if track:
                        st.metrics.parades_count += 1
                    sl_m1c = st.slot_of_tile("M1")
                    m1c_free = (
                        m1_info is not None
                        and m1_info[2] == "M1_C_REMPART_D_ARGILE_ROUGE"
                        and sl_m1c is not None
                        and rm in cfg.frontier_rays(sl_m1c)
                    )
                    needed_ins = max(0, seuil - d_cnt - b_duel - c_bon)
                    if track and m1c_free and needed_ins > 0:
                        st.metrics.record_tile_material("M1", st.tour)
                    ins_dep = 0 if m1c_free else needed_ins
                    if ins_dep > 0:
                        from_loc = min(ins_dep, st.insectes[rm][p_cur - 1])
                        st.insectes[rm][p_cur - 1] -= from_loc
                        from_m1 = ins_dep - from_loc
                        if from_m1 > 0 and m1_info is not None:
                            st.insectes[m1_info[0]][m1_info[1] - 1] -= from_m1
                        st.essaim_reserve += ins_dep
                        _ops(st, 1, track=track)
                    if track:
                        st.metrics._in_mid_strike = False
                    fire_trigger(
                        st,
                        agent,
                        SOCLE_GARDE if cfg.is_95a else TRIG_PARADE,
                        target_ray=rm,
                        trigger_machine=(rm, mt),
                        parade_excess=total_f - seuil,
                        track=track,
                    )
                    if st.mach_col[rm][mt] == col_c:
                        verb_etouffer(st, rm, mt, track=track)
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                if (
                    d_cnt >= 1
                    and st.duel_guard_slot is not None
                    and rm in cfg.frontier_rays(st.duel_guard_slot)
                ):
                    if track:
                        dg_tid = cfg.frontier_slots[st.duel_guard_slot]
                        st.metrics.record_tile_material(dg_tid, st.tour)
                        st.metrics.duel_uses += 1
                        st.metrics.parades_count += 1
                        st.metrics._in_mid_strike = False
                    st.duel_guard_slot = None
                    _ops(st, 1, track=track)
                    if cfg.is_95a:
                        fire_trigger(
                            st,
                            agent,
                            SOCLE_GARDE,
                            target_ray=rm,
                            trigger_machine=(rm, mt),
                            parade_excess=0,
                            track=track,
                        )
                    if st.mach_col[rm][mt] == col_c:
                        verb_etouffer(st, rm, mt, track=track)
                    _fire_r7a_furtivite(
                        st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                    )
                    continue

                if track:
                    st.metrics.percees_count += 1
                    st.metrics.percees_by_mtype[mt] += 1
                patron_hit = st.patron_ray == rm
                dr_rm = st.dernier_rempart_machine(rm)
                is_dr = dr_rm is not None and p_cur == dr_rm
                if track and is_dr:
                    st.metrics.dr_breaches += 1
                a_b, s_b = st.arbres[rm][p_cur - 1], st.souches[rm][p_cur - 1]
                prot = s_b if cuirasse_used else st.protected_souches_count(rm, p_cur)
                if is_dr or patron_hit:
                    felled = a_b
                    st.arbres[rm][p_cur - 1] = 0
                    st.souches[rm][p_cur - 1] = prot
                elif mt == MACHINE_ABATTEUSE:
                    felled = a_b
                    st.arbres[rm][p_cur - 1] = 0
                    st.souches[rm][p_cur - 1] = (
                        s_b if (cuirasse_used and a_b == 0) else max(prot, s_b + a_b - 1)
                    )
                else:
                    felled = 1 if a_b >= 1 else 0
                    st.arbres[rm][p_cur - 1] = a_b - felled
                    st.souches[rm][p_cur - 1] = prot
                a_after, s_after = st.arbres[rm][p_cur - 1], st.souches[rm][p_cur - 1]
                _ops(st, 1, track=track)
                if track:
                    st.metrics.trees_felled_by_turn[st.tour - 1] += felled
                    st.metrics.trees_felled_by_mtype[mt] += felled
                    st.metrics.palets_lost_by_mtype[mt] += (a_b + s_b) - (a_after + s_after)
                    if s_after > s_b:
                        d_st = s_after - s_b
                        st.metrics.stumps_created_total += d_st
                        if p_cur == 4:
                            st.metrics.stumps_created_p4 += d_st
                    if mt == MACHINE_BULLDOZER and s_b > s_after:
                        st.metrics.stumps_cleared_by_bull += s_b - s_after

                if not st.est_boisee(rm, p_cur):
                    _vider_parcelle(st, rm, p_cur, track=track)
                if (
                    cfg.nb_animaux >= 1
                    and not st.temoin_eveil_couche
                    and (not cfg.is_95a or cfg.peuples[rm] in ANIMAUX_SAUVAGES)
                ):
                    st.temoin_eveil_couche = True
                    _ops(st, 1, track=track)

                if track:
                    st.metrics._in_mid_strike = False

                if patron_hit:
                    if track:
                        st.metrics.patron_sanctions += 1
                    act_sl = tuple(
                        sorted(
                            (
                                sl
                                for sl, tid in enumerate(cfg.frontier_slots)
                                if SYNERGY_META[tid][1] == cfg.peuples[rm]
                                and st.slot_status[sl] == STATUS_ACTIVE
                                and tid not in st.tile_in_bag_cycle
                                and not (tid == "G10" and st.matamata_pos is not None)
                                and not (tid == "G14" and st.teju_under_nid > 0)
                            ),
                            key=lambda sl_i: cfg.frontier_slots[sl_i],
                        )
                    )
                    chosen_sl: int | None = None
                    if len(act_sl) == 1:
                        chosen_sl = act_sl[0]
                    elif len(act_sl) >= 2:
                        chosen_sl = agent.choose_patron_dismantle(
                            make_obs(st, rm, agent), rm, act_sl
                        )
                        if track:
                            st.metrics.record_pause(rm, len(act_sl))
                    if chosen_sl is not None:
                        if track:
                            st.metrics.patron_dismantles += 1
                        verb_demonter(st, chosen_sl, track=track)
                    st.patron_ray = None
                    st.return_to_bag((CARD_PATRON,))
                    _ops(st, 1, track=track)

                if cfg.is_95a:
                    fire_trigger(
                        st,
                        agent,
                        SOCLE_RIPOSTE,
                        target_ray=rm,
                        trigger_machine=(rm, mt),
                        track=track,
                    )

                if st.mach_col[rm][mt] == col_c:
                    verb_etouffer(st, rm, mt, track=track)
                _fire_r7a_furtivite(
                    st, agent, r7a_moved, rm, mt, orig_p_r7a, track=track
                )
            finally:
                if track:
                    st.metrics._in_mid_strike = False

        st.current_assaut_col = col_c + 1
        if deferred_r3a > 0:
            _resolve_reve_action_and_close(
                st,
                agent,
                col_c,
                deferred_r3a,
                seats_ord,
                se,
                is_deferred_r3a=True,
                track=track,
            )

    if (
        st.tambour_reve > 0
        and st.effective_reve_effect(st.tambour_reve) == "R1_A_LA_TRANSE"
        and st.reve_col(st.tambour_reve) is not None
    ):
        tamb_r = st.tambour_reve
        transe_reves = [rn for rn in st.reve_by_col if rn > 0]
        if track:
            st.metrics.tambour_uses += 1
        any_transe_slid = False
        for rn_t in transe_reves:
            if st.reve_col(rn_t) is not None and verb_glisser(st, rn_t, track=track):
                any_transe_slid = True
        if track and any_transe_slid:
            st.metrics.record_tile_material(f"R{tamb_r}", st.tour)
        if st.tambour_reve != 0:
            st.tambour_reve = 0
            _ops(st, 1, track=track)

    st.current_assaut_col = 0
    st.mach_activated_this_turn = [[False, False] for _ in range(n)]
    st.reve_resolved_this_turn.clear()
    if track:
        st.metrics._in_mid_strike = False
        for ti in range(3):
            cnt_t = len(st.gardiens_by_trig[ti])
            st.metrics.gardien_turns += cnt_t
            st.metrics.gardien_turns_by_trig[ti] += cnt_t


def run_accalmie(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    st.etape = 5
    seats_ord = st.cfg.ordered_seats()
    snap = st.clone(clone_metrics=False)
    planned: dict[int, tuple[Any, ...]] = {}
    for s in seats_ord:
        opts_0 = list_accalmie_options(snap, s)
        if len(opts_0) > 1:
            planned[s] = agent.choose_accalmie(make_obs(snap, s, agent), opts_0)
    if not planned:
        return
    if track:
        st.metrics.record_sim_window(len(planned))
    for s in seats_ord:
        ch = planned.get(s)
        if ch is not None and ch[0] == "INFILTRER_SABOTAGE":
            d_i = int(ch[3])
            st.def_loc[s][d_i] = ("SAC", 0, 0)
            st.return_to_bag((saboteur_card_code(s, d_i),))
            if track:
                st.metrics.saboteurs_infiltrated += 1
            _ops(st, 1, track=track)
    for s in seats_ord:
        ch = planned.get(s)
        if ch is None or ch[0] in ("PASSER", "INFILTRER_SABOTAGE"):
            continue
        cur_opts = list_accalmie_options(st, s)
        if ch not in cur_opts:
            if len(cur_opts) <= 1:
                continue
            ch = agent.choose_accalmie(make_obs(st, s, agent), cur_opts)
            if track:
                st.metrics.record_pause(s, len(cur_opts))
        act = ch[0]
        if act == "INFILTRER_SABOTAGE":
            d_i = int(ch[3])
            st.def_loc[s][d_i] = ("SAC", 0, 0)
            st.return_to_bag((saboteur_card_code(s, d_i),))
            if track:
                st.metrics.saboteurs_infiltrated += 1
            _ops(st, 1, track=track)
        elif act == "POSER_PIEGE_R":
            dr, dp = int(ch[1]), int(ch[2])
            if track:
                if st.machines_on_cell(dr, dp):
                    st.metrics.traps_under_mach += 1
                if st.pieges[dr][dp - 1] >= 1:
                    st.metrics.traps_stacked += 1
                st.metrics.traps_laid += 1
            _pop_defender(st, dr, dp)
            _ops(st, 1, track=track)
            verb_pieger(st, dr, dp, track=track)
        elif act == "DEPLACER_PIEGE_R":
            sr, sp, dr, dp = int(ch[1]), int(ch[2]), int(ch[3]), int(ch[4])
            if track:
                if st.machines_on_cell(dr, dp):
                    st.metrics.traps_under_mach += 1
                if st.pieges[dr][dp - 1] >= 1:
                    st.metrics.traps_stacked += 1
                st.metrics.traps_laid += 1
            _pop_defender(st, dr, dp)
            st.pieges[sr][sp - 1] -= 1
            st.pieges[dr][dp - 1] += 1
            _ops(st, 2, track=track)
        elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
            sl_a, ra, pa = int(ch[1]), int(ch[2]), int(ch[3])
            _pop_defender(st, ra, pa)
            _ops(st, 1, track=track)
            verb_enraciner(st, sl_a, track=track)


def run_ultimate_accalmie_t7(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    st.etape = 5
    seats_ord = st.cfg.ordered_seats()
    snap = st.clone(clone_metrics=False)
    planned: dict[int, tuple[Any, ...]] = {}
    for s in seats_ord:
        opts_0 = list_ultimate_accalmie_options(snap, s)
        if len(opts_0) > 1:
            planned[s] = agent.choose_accalmie(make_obs(snap, s, agent), opts_0)
    if not planned:
        return
    if track:
        st.metrics.record_sim_window(len(planned))
    r6_list = _active_reves_with_effect(st, "R6_B_ENCORE_UNE_MINUTE")
    r6_tid = f"R{r6_list[0][0]}" if r6_list else "R6"
    for s in seats_ord:
        ch = planned.get(s)
        if ch is None or ch[0] != "ENRACINER_T7":
            continue
        cur_opts = list_ultimate_accalmie_options(st, s)
        if ch not in cur_opts:
            if len(cur_opts) <= 1:
                continue
            ch = agent.choose_accalmie(make_obs(st, s, agent), cur_opts)
            if track:
                st.metrics.record_pause(s, len(cur_opts))
        if ch[0] == "ENRACINER_T7":
            sl_a, ra, pa = int(ch[1]), int(ch[2]), int(ch[3])
            _pop_defender(st, ra, pa)
            _ops(st, 1, track=track)
            verb_enraciner(st, sl_a, track=track)
            if track:
                st.metrics.record_tile_material(r6_tid, st.tour)


def run_step1_menace(st: CoreState, *, track: bool = True) -> None:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    st.etape = 1
    st.paravents_ouverts = False
    st.hand_card_public = [False] * n
    if track:
        st.metrics.reset_chain()
    for s in seats_ord:
        while True:
            if st.announced_card[s] != CARD_NONE:
                c = st.announced_card[s]
                st.announced_card[s] = CARD_NONE
                from_announced = True
                boxed = 0
            else:
                c, boxed = st.draw_from_bag()
                from_announced = False
            _ops(st, boxed, track=track)
            if from_announced and 1 <= c <= 12:
                r_m, mt_m = unpack_machine_card(c)
                if st.is_ray_empty(r_m):
                    st.mach_boxed[r_m][mt_m] = True
                    _ops(st, 1, track=track)
                    continue
            if c == CARD_PATRON:
                st.patron_ray = s
                if track:
                    st.metrics.patron_draws += 1
                _ops(st, 2, track=track)
                continue
            if is_saboteur_card(c):
                os_i, od_i = unpack_saboteur_card(c)
                st.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
            st.hand_card[s] = c
            st.hand_card_public[s] = from_announced and c != CARD_NONE
            if c != CARD_NONE:
                _ops(st, 1, track=track)
            break
    for s in range(n):
        c = st.hand_card[s]
        if c == CARD_NONE or is_saboteur_card(c) or c == CARD_TILE_G1:
            st.hand_d1[s] = st.hand_d2[s] = 0
        else:
            p_code = cfg.peuples[s]
            kj = cle_jeton(cfg, c)
            st.hand_d1[s] = roll_d6(
                cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, kj, 0
            )
            if p_code == "O":
                st.hand_d2[s] = roll_d6(
                    cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, kj, 1
                )
                _ops(st, 2, track=track)
            else:
                st.hand_d2[s] = 0
                _ops(st, 1, track=track)


def run_step2_wave(
    st: CoreState,
    agent: CoreAgent,
    *,
    waves: tuple[bool, ...] = (True, False),
    skip_w1_already_moved: bool = False,
    track: bool = True,
) -> None:
    cfg = st.cfg
    seats_ord = cfg.ordered_seats()
    st.etape = 2
    st._step2_cache_active = True
    st._step2_threat_cache.clear()
    if track:
        st.metrics._in_pre_silence = not st.paravents_ouverts
        if not st.paravents_ouverts and any(
            st.is_seat_paravent_open_by_r10c(s) for s in seats_ord
        ):
            for rn_10 in st.reve_by_col:
                if (
                    rn_10 > 0
                    and st.effective_reve_effect(rn_10)
                    == "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE"
                ):
                    st.metrics.record_tile_material(f"R{rn_10}", st.tour)
                    break

    silo_snap = st.clone(clone_metrics=False) if agent.silo_wave_snapshot else None
    for is_w1 in waves:
        if is_w1 and skip_w1_already_moved:
            active = [
                s
                for s in seats_ord
                if not any(
                    st.def_loc[s][i][0] in ("FORET", "FRONTIERE", "REVE")
                    for i in (0, 1)
                )
                and any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
            ]
        else:
            active = [
                s
                for s in seats_ord
                if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
            ]
        if active:
            if silo_snap is not None:
                planned_w: dict[int, tuple[Any, ...]] = {}
                for s in active:
                    sim_s = silo_snap.clone(clone_metrics=False)
                    sim_s._step2_cache_active = st._step2_cache_active
                    sim_s._step2_threat_cache = st._step2_threat_cache
                    if not is_w1 and st.def_loc[s][0][0] != "MAIN":
                        sim_s.def_loc[s][0] = st.def_loc[s][0]
                    leg_b = list_legal_wave_targets(sim_s, s, is_wave1=is_w1)
                    if leg_b:
                        planned_w[s] = agent.choose_wave_target(
                            make_obs(sim_s, s, agent), leg_b, is_wave1=is_w1
                        )
                for s in sorted(
                    active, key=lambda x: cfg.peuple_prio(cfg.peuples[x])
                ):
                    real_leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                    if real_leg:
                        tgt = planned_w.get(s, real_leg[0])
                        if tgt not in real_leg:
                            tgt = agent.choose_wave_target(
                                make_obs(st, s, agent), real_leg, is_wave1=is_w1
                            )
                        place_wave_pawn(
                            st, s, tgt, agent, is_wave1=is_w1, track=track
                        )
            else:
                for s in sorted(
                    active, key=lambda x: cfg.peuple_prio(cfg.peuples[x])
                ):
                    real_leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                    if real_leg:
                        tgt = agent.choose_wave_target(
                            make_obs(st, s, agent), real_leg, is_wave1=is_w1
                        )
                        place_wave_pawn(
                            st, s, tgt, agent, is_wave1=is_w1, track=track
                        )

        if is_w1 and not st.paravents_ouverts:
            triggered_r4a = [
                rn_a
                for rn_a, _sl_a in _active_reves_with_effect(
                    st, "R4_A_L_ALERTE_PUBLIQUE"
                )
                if st.reve_total_occupants(rn_a) >= 1
            ]
            if triggered_r4a:
                if track:
                    for rn_a in triggered_r4a:
                        st.metrics.record_tile_material(f"R{rn_a}", st.tour)
                close_silence_and_open_paravents(
                    st, agent, end_of_step2=False, track=track
                )
                if agent.silo_wave_snapshot:
                    silo_snap = st.clone(clone_metrics=False)
        elif not is_w1 and cfg.is_95a and not st.paravents_ouverts:
            _resolve_oiseau_die_choice(
                st,
                agent,
                obs_state=(silo_snap if silo_snap is not None else st),
                defer_harpie=True,
                track=track,
            )

    close_silence_and_open_paravents(st, agent, end_of_step2=True, track=track)


def run_step5_bilan_menage(
    st: CoreState,
    agent: CoreAgent,
    *,
    check_invariants: bool = True,
    track: bool = True,
) -> GameOver | None:
    from engine.effects_v9 import apply_tile_option

    cfg = st.cfg
    n = cfg.n_players
    st.etape = 5
    if track:
        st.metrics.reset_chain()
    if all(st.col_flipped) or st.tour >= 7:
        if _active_reves_with_effect(st, "R6_B_ENCORE_UNE_MINUTE"):
            run_ultimate_accalmie_t7(st, agent, track=track)
        go = apply_final_repousse(st, cause=CAUSE_TOUR_7, track=track)
        if check_invariants:
            assert st.audit_invariants() == []
        return go

    run_accalmie(st, agent, track=track)

    g_rep, r_rep, _n_rep = st.count_rooted_by_family()
    ev_ok = not st.temoin_eveil_couche and g_rep >= cfg.nb_animaux + 1
    eff_r_rep = st.effective_sommeil_reves_count()
    som_ok = (
        (cfg.nb_oniriques >= 1 and eff_r_rep >= cfg.sommeil_threshold)
        if cfg.is_95a
        else (eff_r_rep >= cfg.nb_oniriques + 1)
    )
    if track and som_ok and r_rep < (cfg.sommeil_threshold if cfg.is_95a else cfg.nb_oniriques + 1) <= eff_r_rep:
        st.metrics.record_tile_material("M4", st.tour)
    if (ev_ok or som_ok) and not st.post_early_victory:
        cause = (
            CAUSE_SOMMEIL_AND_EVEIL
            if (ev_ok and som_ok)
            else (CAUSE_SOMMEIL_PATRON if som_ok else CAUSE_EVEIL_FORET)
        )
        if not cfg.continue_after_early_victory:
            go = apply_final_repousse(st, cause=cause, track=track)
            if check_invariants:
                assert st.audit_invariants() == []
            return go
        if track:
            snap = st.clone()
            ed_go = apply_final_repousse(snap, cause=cause, track=True)
            st.metrics.ed_snapshot = {
                "tour_fin": st.tour,
                "cause_fin": cause,
                "score_arbres": ed_go.score_arbres,
                "ratio_arbres": ed_go.ratio_arbres,
                "phys_ops": snap.metrics.phys_ops,
                "phys_ops_by_step": list(snap.metrics.phys_ops_by_step),
                "bga_pauses": snap.metrics.bga_pauses,
                "bga_gardien_assaut_pauses": snap.metrics.bga_gardien_assaut_pauses,
                "gardien_acts": snap.metrics.gardien_acts,
                "gardien_turns": snap.metrics.gardien_turns,
                "gardien_acts_by_trig": list(snap.metrics.gardien_acts_by_trig),
                "gardien_turns_by_trig": list(snap.metrics.gardien_turns_by_trig),
                "gardien_socle_picks_by_id": {
                    k: list(v)
                    for k, v in snap.metrics.gardien_socle_picks_by_id.items()
                },
                "percees_by_mtype": list(snap.metrics.percees_by_mtype),
                "palets_lost_by_mtype": list(snap.metrics.palets_lost_by_mtype),
                "trees_felled_by_mtype": list(snap.metrics.trees_felled_by_mtype),
                "stumps_created_total": snap.metrics.stumps_created_total,
                "stumps_created_p4": snap.metrics.stumps_created_p4,
                "stumps_cleared_by_bull": snap.metrics.stumps_cleared_by_bull,
                "temoin_eveil_couche": bool(snap.temoin_eveil_couche),
                "trees_by_ray": [sum(row) for row in snap.arbres],
                "souches_by_ray": [sum(row) for row in snap.souches],
                "points_by_ray": [
                    sum(snap.arbres[ri])
                    + (sum(snap.souches[ri]) if cfg.stumps_count_as_points else 0)
                    for ri in range(n)
                ],
                "tile_built_by_id": dict(snap.metrics.tile_built_by_id),
                "tile_first_build_turn_by_id": dict(
                    snap.metrics.tile_first_build_turn_by_id
                ),
                "tile_acts_by_id": dict(snap.metrics.tile_acts_by_id),
                "tile_material_acts_by_id": dict(
                    snap.metrics.tile_material_acts_by_id
                ),
                "tile_material_turn_mask_by_id": dict(
                    snap.metrics.tile_material_turn_mask_by_id
                ),
                "slot_status": list(snap.slot_status),
            }
        st.post_early_victory = True

    # 5.3 Menage
    for s in range(n):
        for d_i in (0, 1):
            loc = st.def_loc[s][d_i]
            if (
                loc[0] in ("FORET", "REVE")
                or (loc[0] == "FRONTIERE" and st.is_active_perchoir_slot(loc[1]))
            ):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                _ops(st, 1, track=track)
            elif loc[0] == "SOUCHE_TAPIR":
                if track:
                    st.metrics.record_tile_material("G7", st.tour)
                ch_t = resolve_tile_choice(
                    st,
                    agent,
                    s,
                    "G7",
                    WINDOW_GARDIEN,
                    (("GARDER_SOUCHE_TAPIR", d_i), ("RELEVER_SOUCHE_TAPIR", d_i)),
                    allow_pass=False,
                    track=track,
                )
                if ch_t is not None:
                    apply_tile_option(st, agent, ch_t, track=track)
    if st.duel_pos is not None:
        st.duel_pos = None
        _ops(st, 1, track=track)
    if st.duel_bridged is not None:
        st.duel_bridged = None
        st.duel_bridged_slot = None
        _ops(st, 1, track=track)
    if st.duel_on_reve != 0:
        st.duel_on_reve = 0
        _ops(st, 1, track=track)
    if st.tambour_reve != 0:
        st.tambour_reve = 0
        _ops(st, 1, track=track)
    st._secret_oiseau_discard = 0
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.mach_trapped_anaconda[r][mt] > 0:
                st.r_trap_reserve += st.mach_trapped_anaconda[r][mt]
                _ops(st, st.mach_trapped_anaconda[r][mt], track=track)
                st.mach_trapped_anaconda[r][mt] = 0
                st.anaconda_host_slot[r][mt] = -1
                if st.mach_col[r][mt] > 0:
                    st.mach_g9_released[r][mt] = True
    st.harpie_die = 0
    st.current_assaut_col = 0
    st.mach_activated_this_turn = [[False, False] for _ in range(n)]
    st.reve_resolved_this_turn.clear()
    if cfg.nb_animaux >= 1 and st.temoin_eveil_couche:
        _ops(st, 1, track=track)
    st.temoin_eveil_couche = False
    if st.patron_ray is not None:
        r8b_reves = [
            rn
            for rn in st.reve_by_col
            if rn > 0
            and st.effective_reve_effect(rn) == "R8_B_SOMNOLENCE_EAUX_STAGNANTES"
        ]
        cand_rays = sorted(
            {r for r in (cfg.seat_of("E"), cfg.seat_of("R")) if r is not None},
            key=lambda r: cfg.peuple_prio(cfg.peuples[r]),
        )
        if cand_rays:
            for rn in r8b_reves:
                if st.reve_col(rn) is None:
                    continue
                s_gov = cfg.seat_of(SYNERGY_META[f"R{rn}"][1])
                if s_gov is None:
                    continue
                opts_r8b = tuple(("R8B_MENAGE_PATRON", rn, dst) for dst in cand_rays)
                ch_r8b = resolve_tile_choice(
                    st,
                    agent,
                    s_gov,
                    f"R{rn}",
                    WINDOW_REVE_GLISSE,
                    opts_r8b,
                    allow_pass=True,
                    track=track,
                )
                if ch_r8b is not None:
                    ops_b = st.metrics.phys_ops
                    apply_tile_option(st, agent, ch_r8b, track=track)
                    if track and st.metrics.phys_ops > ops_b:
                        st.metrics.record_tile_material(f"R{rn}", st.tour)
    for ci in range(TRACK_LEN):
        if not st.col_flipped[ci]:
            st.col_flipped[ci] = True
            _ops(st, 1, track=track)
            break
    st.paravents_ouverts = False
    st.tour += 1
    if check_invariants:
        assert st.audit_invariants() == []
        assert st.audit_post_menage() == []
    return None


def play_game(
    st: CoreState, agent: CoreAgent, *, check_invariants: bool = True
) -> GameOver:
    while True:
        run_step1_menace(st, track=True)
        run_step2_wave(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        run_step3_constructions(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        run_step4_assaut(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        go = run_step5_bilan_menage(
            st, agent, check_invariants=check_invariants, track=True
        )
        if go is not None:
            return go


@dataclass
class RandomCoreAgent:
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salts: list[int] = field(default_factory=lambda: [0] * 6)

    def _pick(self, obs: PlayerObs, options: Sequence[Any]) -> Any:
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        self._salts[pid] = (self._salts[pid] + 1) & 0xFFFF
        idx = rand_below(
            len(options),
            obs.cfg.exp_seed,
            obs.cfg.rep_id,
            SRC_BOT_TIEBREAK,
            obs.tour,
            pid,
            self._salts[pid],
        )
        return options[idx]

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        return self._pick(obs, legal) if legal else ("PASSER_IMPASSE",)

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        _ = (r, p)
        return bool(self._pick(obs, (False, True)))

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        _ = r_num
        return bool(self._pick(obs, (False, True)))

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        _ = slot_idx
        return int(self._pick(obs, triggers))

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        return self._pick(obs, cells)

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = (tile_id, window)
        return self._pick(obs, options)

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = card
        return int(self._pick(obs, dice))

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, targets)

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        return self._pick(obs, cells)

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = col_1_6
        return self._pick(obs, machines)

    def choose_patron_dismantle(
        self,
        obs: PlayerObs,
        ray: int,
        slots: tuple[int, ...],
    ) -> int:
        _ = ray
        return self._pick(obs, slots)

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        return self._pick(obs, options)
