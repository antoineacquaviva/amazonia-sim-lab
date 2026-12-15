"""Moteur en 5 etapes, 8 verbes du Coeur + 2 verbes tuiles, hooks modulaires et Double Horizon."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

from engine.assises import (
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    PEUPLE_TO_ID,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
)
from engine.rng import SRC_BOT_TIEBREAK, SRC_DICE, rand_below, roll_d6
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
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
    def choose_gardien_effect(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...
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


def verb_avancer(
    st: CoreState, rm: int, mt: int, steps: int, *, track: bool = True
) -> int:
    cur = st.mach_pos[rm][mt]
    moved = False
    for _ in range(steps):
        nxt = st.next_boisee_vers_coeur(rm, cur)
        if nxt is None:
            break
        cur = nxt
        moved = True
    if moved:
        st.mach_pos[rm][mt] = cur
        _ops(st, 1, track=track)
    return cur


def verb_reculer(
    st: CoreState,
    agent: CoreAgent,
    rm: int,
    mt: int,
    *,
    from_gardien: bool = False,
    track: bool = True,
) -> bool:
    if st.mach_retired[rm][mt]:
        return False
    dst = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
    if dst is None:
        return False
    st.mach_pos[rm][mt] = dst
    _ops(st, 1, track=track)
    if not from_gardien:
        fire_trigger(st, agent, TRIG_FURTIVITE, target_ray=rm, track=track)
    return True


def verb_etouffer(st: CoreState, rm: int, mt: int, *, track: bool = True) -> bool:
    if st.mach_col[rm][mt] <= 0:
        return False
    st.mach_col[rm][mt] = 0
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


def verb_demonter(st: CoreState, slot_idx: int, *, track: bool = True) -> None:
    tid = st.cfg.frontier_slots[slot_idx]
    fam, _gov, num = SYNERGY_META[tid]
    extra = 0
    if fam == FAMILLE_GARDIEN:
        for gl in st.gardiens_by_trig:
            if num in gl:
                gl.remove(num)
    elif fam == FAMILLE_REVE:
        for ci in range(TRACK_LEN):
            if st.reve_by_col[ci] == num:
                st.reve_by_col[ci] = 0
        defs_r = st.defenders_on_reve_tile(num)
        for s, d_i in defs_r:
            st.def_loc[s][d_i] = ("MAIN", 0, 0)
        extra += len(defs_r)
        if st.tambour_reve == num:
            st.tambour_reve = 0
            extra += 1
    else:
        for r in range(st.cfg.n_players):
            for pi in range(st.cfg.p_max):
                if st.nids[r][pi] == num:
                    st.nids[r][pi] = 0
    st.slot_status[slot_idx] = STATUS_A_CONSTRUIRE
    _ops(st, 1 + extra, track=track)


def verb_enraciner(st: CoreState, slot_idx: int, *, track: bool = True) -> None:
    verb_demonter(st, slot_idx, track=track)
    st.slot_status[slot_idx] = STATUS_REPOUSSE


def verb_glisser(st: CoreState, r_num: int, *, track: bool = True) -> bool:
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
        return True
    return False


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
    out: list[tuple[Any, ...]] = [
        ("FORET", r, p)
        for r in allowed_rays
        for p in range(1, cfg.p_max + 1)
        if st.est_boisee(r, p)
    ]
    for sl in allowed_slots:
        if (
            st.slot_status[sl] == STATUS_A_CONSTRUIRE
            and len(st.defenders_on_frontier(sl)) < 2
        ):
            out.append(("FRONTIERE", sl))
    for r_num in sorted(rn for rn in st.reve_by_col if rn > 0):
        if len(st.defenders_on_reve_tile(r_num)) < 2:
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

    if not any(st.def_loc[seat][i][0] in ("SAC", "PARAVENT") for i in (0, 1)):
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


def _vider_parcelle(st: CoreState, r: int, p: int, *, track: bool = True) -> None:
    m_num = st.nids[r][p - 1]
    if m_num > 0:
        sl = st.slot_of_tile(f"M{m_num}")
        assert sl is not None
        verb_demonter(st, sl, track=track)
    for s, d_i in st.defenders_on_cell(r, p):
        st.def_loc[s][d_i] = ("MAIN", 0, 0)
        _ops(st, 1, track=track)
    tr = st.pieges[r][p - 1]
    if tr > 0:
        st.pieges[r][p - 1] = 0
        st.r_trap_reserve += tr
        _ops(st, tr, track=track)
    if st.duel_pos == (r, p):
        st.duel_pos = None
        _ops(st, 1, track=track)
    ins = st.insectes[r][p - 1]
    if ins > 0:
        st.insectes[r][p - 1] = 0
        st.essaim_reserve += ins
        _ops(st, ins, track=track)
    if st.is_ray_empty(r):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.mach_retired[r][mt]:
                if st.mach_alt[r][mt] > 0:
                    st.alt_reserve += st.mach_alt[r][mt]
                    _ops(st, st.mach_alt[r][mt], track=track)
                    st.mach_alt[r][mt] = 0
                if st.mach_col[r][mt] != 0:
                    st.mach_col[r][mt] = 0
                    st.mach_boxed[r][mt] = True
                    _ops(st, 1, track=track)
                st.mach_retired[r][mt] = True
                st.mach_pos[r][mt] = 0
                _ops(st, 1, track=track)
    else:
        dst = st.next_boisee_vers_bordure(r, p) or st.next_boisee_vers_coeur(r, p)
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
    involved_seats: set[int] | None = None,
    track: bool = True,
) -> None:
    cfg = st.cfg
    if cfg.nb_animaux <= 0:
        return
    if track:
        st.metrics.trigger_events_by_type[trig_code - 1] += 1
    matches: list[tuple[int, int, int, int, int]] = []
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
        )
        dispatch_tile_window(st, agent, ctx, track=track)


def apply_final_repousse(st: CoreState, *, cause: str = CAUSE_TOUR_7) -> GameOver:
    cfg = st.cfg
    if not st.repousse_applied:
        st.etape = 5
        quotas = [0] * cfg.n_players
        for sl, st_code in enumerate(st.slot_status):
            if st_code == STATUS_REPOUSSE:
                motif = TILE_REPOUSSE_SPEC[cfg.frontier_slots[sl]][0]
                r_o, r_v = cfg.frontier_rays(sl)
                quotas[r_o] += 2 if motif == "[2]" else 1
                if motif == "[1+1]":
                    quotas[r_v] += 1
        for r in range(cfg.n_players):
            rem = quotas[r]
            for p in range(cfg.p_max, 0, -1):
                if rem <= 0:
                    break
                rem -= verb_regenerer(st, r, p, rem, track=True)
        st.repousse_applied = True
    tot = st.total_arbres()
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
        st.def_loc[seat][d_i] = ("FORET", rf, pf)
        _ops(st, 1, track=track)
        if (
            peuple == "M"
            and st.duel_pos is None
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
        if (
            peuple == "H"
            and st.tambour_reve == 0
            and agent.choose_tambour(make_obs(st, seat, agent), rn)
        ):
            st.tambour_reve = rn
            _ops(st, 1, track=track)


def close_silence_and_open_paravents(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    so = st.cfg.seat_of("O")
    if so is not None:
        co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
        if 1 <= co <= 12 and d1o > 0 and d2o > 0:
            if d1o != d2o:
                d_lo, d_hi = min(d1o, d2o), max(d1o, d2o)
                if track:
                    st.metrics.oiseau_2dice_choices += 1
                    if st.active_col_tactic(d_lo) != st.active_col_tactic(d_hi):
                        st.metrics.oiseau_2dice_diff_tactic += 1
                ch = agent.choose_oiseau_die(make_obs(st, so, agent), co, (d_lo, d_hi))
                st.hand_d1[so], st.hand_d2[so] = ch, 0
            else:
                st.hand_d2[so] = 0
    st.paravents_ouverts = True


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
            s0, s1 = agent.choose_construction_order(
                make_obs(st, s_gov, agent), ((comp[0], comp[1]), (comp[1], comp[0]))
            )
            comp = [s0, s1]
        for sl in comp:
            tid = cfg.frontier_slots[sl]
            fam, _g, num = SYNERGY_META[tid]
            builders = st.defenders_on_frontier(sl)
            b_seats = {sb for sb, _ in builders}
            entered = False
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
                    entered = True
            elif fam == FAMILLE_REVE and st.reve_by_col[TRACK_LEN - 1] == 0:
                st.reve_by_col[TRACK_LEN - 1] = num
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
                    if st.tour <= 3:
                        st.metrics.tiles_t1_t3 += 1
                if len(b_seats) >= 2:
                    fire_trigger(
                        st, agent, TRIG_ENTRAIDE, involved_seats=b_seats, track=track
                    )
    for sl in range(2 * n):
        for sb, db in st.defenders_on_frontier(sl):
            st.def_loc[sb][db] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)


def run_step4_assaut(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    st.etape = 4
    if track:
        st.metrics.reset_chain()
    _ops(st, n, track=track)

    for s in seats_ord:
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
            rec_l = [
                (rm, mt)
                for rm in adj
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if not st.mach_retired[rm][mt]
                and st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt]) is not None
            ]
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
            st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)
            if track:
                st.metrics.saboteurs_resolved += 1
            if chosen is not None:
                verb_reculer(
                    st, agent, chosen[0], chosen[1], from_gardien=False, track=track
                )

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
                d_cells: list[tuple[int, int]] = [(nr, np)]
                pb = st.next_boisee_vers_bordure(nr, np)
                if pb is not None:
                    d_cells.append((nr, pb))
                ph = st.next_boisee_vers_coeur(nr, np)
                if ph is not None:
                    d_cells.append((nr, ph))
                if len(d_cells) == 1:
                    dr_c, dp_c = d_cells[0]
                else:
                    dr_c, dp_c = agent.choose_eclosion_cell(
                        make_obs(st, si, agent), m_num, tuple(d_cells)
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

    se = cfg.seat_of("E")
    for col_c in range(1, TRACK_LEN + 1):
        r_num = st.reve_by_col[col_c - 1]
        defs_r = list(st.defenders_on_reve_tile(r_num)) if r_num > 0 else []
        if r_num > 0 and defs_r:
            tid_r = f"R{r_num}"
            sl_r = st.slot_of_tile(tid_r)
            assert sl_r is not None
            s_gov = cfg.seat_of(SYNERGY_META[tid_r][1])
            assert s_gov is not None
            r_seats = {sr for sr, _ in defs_r}
            has_tamb = st.tambour_reve == r_num
            act_m = [
                (rm, mt)
                for rm in seats_ord
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
            ]
            if len(defs_r) == 2 and act_m:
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
                if se is not None and se in r_seats:
                    verb_alterer(st, rm, mt, track=track)
                dispatch_tile_window(
                    st,
                    agent,
                    TileContext(
                        slot_idx=sl_r,
                        tile_id=tid_r,
                        gouverneur_seat=s_gov,
                        window=WINDOW_REVE_ETOUFFE,
                        reve_col=col_c,
                        stifled_machine=(rm, mt),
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
                verb_glisser(st, r_num, track=track)

            if has_tamb:
                if track:
                    st.metrics.tambour_uses += 1
                if st.tambour_reve == r_num:
                    st.tambour_reve = 0
                    _ops(st, 1, track=track)
                verb_glisser(st, r_num, track=track)

            rem_defs = st.defenders_on_reve_tile(r_num)
            for sr, dr_i in rem_defs:
                st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
            _ops(st, len(rem_defs), track=track)
            if len(defs_r) == 2 and len(r_seats) >= 2:
                fire_trigger(
                    st, agent, TRIG_ENTRAIDE, involved_seats=r_seats, track=track
                )

        for rm in seats_ord:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if st.mach_col[rm][mt] != col_c or st.mach_retired[rm][mt]:
                    continue
                if st.mach_alt[rm][mt] > 0:
                    st.mach_alt[rm][mt] -= 1
                    st.alt_reserve += 1
                    if track:
                        st.metrics.alt_triggered += 1
                    _ops(st, 1, track=track)
                    verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                    verb_etouffer(st, rm, mt, track=track)
                    continue

                tac = st.active_col_tactic(col_c)
                dr_rm = st.dernier_rempart(rm)
                assert dr_rm is not None
                if tac == TAC_DEVANT:
                    verb_avancer(st, rm, mt, 1, track=track)
                elif tac == TAC_AU_LOIN:
                    verb_avancer(st, rm, mt, 2, track=track)

                p_cur = st.mach_pos[rm][mt]
                if st.pieges[rm][p_cur - 1] > 0:
                    st.pieges[rm][p_cur - 1] -= 1
                    st.r_trap_reserve += 1
                    if track:
                        st.metrics.traps_triggered += 1
                    _ops(st, 1, track=track)
                    verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                    verb_etouffer(st, rm, mt, track=track)
                    continue

                base_s = cfg.dotation[p_cur - 1]
                raw_seuil = (
                    base_s + 1
                    if tac == TAC_SUR_PLACE
                    else (max(1, base_s - 1) if tac == TAC_AU_LOIN else base_s)
                )
                seuil = max(
                    1,
                    raw_seuil + query_continuous_seuil_delta(st, col_c, rm, p_cur, tac),
                )

                if track:
                    st.metrics.total_strikes += 1
                defs_cell = st.defenders_on_cell(rm, p_cur)
                d_cnt = len(defs_cell)
                for sd, di in defs_cell:
                    st.def_loc[sd][di] = ("MAIN", 0, 0)
                b_duel = 1 if st.duel_pos == (rm, p_cur) else 0
                if b_duel:
                    st.duel_pos = None
                    if track:
                        st.metrics.duel_uses += 1
                _ops(st, d_cnt + b_duel, track=track)
                ins_p = st.insectes[rm][p_cur - 1]
                c_bon = query_continuous_defense_bonus(st, rm, p_cur)

                if d_cnt + b_duel + c_bon + ins_p >= seuil:
                    if track:
                        st.metrics.parades_count += 1
                    ins_dep = max(0, seuil - d_cnt - b_duel - c_bon)
                    if ins_dep > 0:
                        st.insectes[rm][p_cur - 1] -= ins_dep
                        st.essaim_reserve += ins_dep
                        _ops(st, 1, track=track)
                    fire_trigger(st, agent, TRIG_PARADE, target_ray=rm, track=track)
                    verb_etouffer(st, rm, mt, track=track)
                    continue

                if track:
                    st.metrics.percees_count += 1
                patron_hit = st.patron_ray == rm
                is_dr = p_cur == dr_rm
                if track and is_dr:
                    st.metrics.dr_breaches += 1
                a_b, s_b = st.arbres[rm][p_cur - 1], st.souches[rm][p_cur - 1]
                if is_dr or patron_hit:
                    felled = a_b
                    st.arbres[rm][p_cur - 1] = 0
                    st.souches[rm][p_cur - 1] = 0
                elif mt == MACHINE_ABATTEUSE:
                    felled = a_b
                    st.arbres[rm][p_cur - 1] = 0
                    st.souches[rm][p_cur - 1] = s_b + a_b - 1
                else:
                    felled = 1 if a_b >= 1 else 0
                    st.arbres[rm][p_cur - 1] = a_b - felled
                    st.souches[rm][p_cur - 1] = 0
                _ops(st, 1, track=track)
                if track:
                    st.metrics.trees_felled_by_turn[st.tour - 1] += felled

                if not st.est_boisee(rm, p_cur):
                    _vider_parcelle(st, rm, p_cur, track=track)
                if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
                    st.temoin_eveil_couche = True
                    _ops(st, 1, track=track)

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

                if st.mach_col[rm][mt] == col_c:
                    verb_etouffer(st, rm, mt, track=track)

    if track:
        for ti in range(3):
            cnt_t = len(st.gardiens_by_trig[ti])
            st.metrics.gardien_turns += cnt_t
            st.metrics.gardien_turns_by_trig[ti] += cnt_t


def run_accalmie(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    st.etape = 5
    seats_ord = st.cfg.ordered_seats()
    snap = st.clone()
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
        if act == "POSER_PIEGE_R":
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


def play_game(
    st: CoreState, agent: CoreAgent, *, check_invariants: bool = True
) -> GameOver:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()

    while True:
        st.etape = 1
        st.paravents_ouverts = False
        st.metrics.reset_chain()
        for s in seats_ord:
            while True:
                c, boxed = st.draw_from_bag()
                _ops(st, boxed, track=True)
                if c == CARD_PATRON:
                    st.patron_ray = s
                    st.metrics.patron_draws += 1
                    _ops(st, 2, track=True)
                    continue
                if is_saboteur_card(c):
                    os_i, od_i = unpack_saboteur_card(c)
                    st.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
                st.hand_card[s] = c
                if c != CARD_NONE:
                    _ops(st, 1, track=True)
                break
        for s in range(n):
            c = st.hand_card[s]
            if c == CARD_NONE or is_saboteur_card(c):
                st.hand_d1[s] = st.hand_d2[s] = 0
            else:
                p_code = cfg.peuples[s]
                p_id = PEUPLE_TO_ID[p_code]
                st.hand_d1[s] = roll_d6(
                    cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 0
                )
                if p_code == "O":
                    st.hand_d2[s] = roll_d6(
                        cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 1
                    )
                    _ops(st, 2, track=True)
                else:
                    st.hand_d2[s] = 0
                    _ops(st, 1, track=True)

        st.etape = 2
        silo_snap = st.clone() if agent.silo_wave_snapshot else None
        for is_w1 in (True, False):
            active = [
                s
                for s in seats_ord
                if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
            ]
            if not active:
                continue
            if silo_snap is not None:
                planned_w: dict[int, tuple[Any, ...]] = {}
                for s in active:
                    sim_s = silo_snap.clone()
                    if not is_w1 and st.def_loc[s][0][0] != "MAIN":
                        sim_s.def_loc[s][0] = st.def_loc[s][0]
                    leg_b = list_legal_wave_targets(sim_s, s, is_wave1=is_w1)
                    if leg_b:
                        planned_w[s] = agent.choose_wave_target(
                            make_obs(sim_s, s, agent), leg_b, is_wave1=is_w1
                        )
                for s in sorted(active, key=lambda x: cfg.peuple_prio(cfg.peuples[x])):
                    real_leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                    if real_leg:
                        tgt = planned_w.get(s, real_leg[0])
                        if tgt not in real_leg:
                            tgt = agent.choose_wave_target(
                                make_obs(st, s, agent), real_leg, is_wave1=is_w1
                            )
                        place_wave_pawn(st, s, tgt, agent, is_wave1=is_w1, track=True)
            else:
                rem = list(active)
                for tick in (1, 2, 3):
                    if not rem:
                        break
                    ready: list[tuple[int, int, int, int]] = []
                    for s in rem:
                        tk, urg = agent.seat_wave_priority(
                            make_obs(st, s, agent), is_wave1=is_w1
                        )
                        if tk <= tick or tick == 3:
                            ready.append(
                                (
                                    tick,
                                    -round(urg * 1_000_000),
                                    cfg.peuple_prio(cfg.peuples[s]),
                                    s,
                                )
                            )
                    ready.sort()
                    for _tk, _nu, _pr, s in ready:
                        real_leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                        if real_leg:
                            tgt = agent.choose_wave_target(
                                make_obs(st, s, agent), real_leg, is_wave1=is_w1
                            )
                            place_wave_pawn(
                                st, s, tgt, agent, is_wave1=is_w1, track=True
                            )
                        rem.remove(s)

        close_silence_and_open_paravents(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        run_step3_constructions(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        run_step4_assaut(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        st.etape = 5
        st.metrics.reset_chain()
        if all(st.col_flipped) or st.tour >= 7:
            go = apply_final_repousse(st, cause=CAUSE_TOUR_7)
            if check_invariants:
                assert st.audit_invariants() == []
            return go

        run_accalmie(st, agent, track=True)

        g_rep, r_rep, _n_rep = st.count_rooted_by_family()
        ev_ok = not st.temoin_eveil_couche and g_rep >= cfg.nb_animaux + 1
        som_ok = r_rep >= cfg.nb_oniriques + 1
        if (ev_ok or som_ok) and not st.post_early_victory:
            cause = (
                CAUSE_SOMMEIL_AND_EVEIL
                if (ev_ok and som_ok)
                else (CAUSE_SOMMEIL_PATRON if som_ok else CAUSE_EVEIL_FORET)
            )
            if not cfg.continue_after_early_victory:
                go = apply_final_repousse(st, cause=cause)
                if check_invariants:
                    assert st.audit_invariants() == []
                return go
            snap = st.clone()
            ed_go = apply_final_repousse(snap, cause=cause)
            st.metrics.ed_snapshot = {
                "tour_fin": st.tour,
                "cause_fin": cause,
                "score_arbres": ed_go.score_arbres,
                "ratio_arbres": ed_go.ratio_arbres,
                "phys_ops": snap.metrics.phys_ops,
                "phys_ops_by_step": list(snap.metrics.phys_ops_by_step),
                "bga_pauses": snap.metrics.bga_pauses,
                "gardien_acts": snap.metrics.gardien_acts,
                "gardien_turns": snap.metrics.gardien_turns,
                "gardien_acts_by_trig": list(snap.metrics.gardien_acts_by_trig),
                "gardien_turns_by_trig": list(snap.metrics.gardien_turns_by_trig),
                "trees_by_ray": [sum(row) for row in snap.arbres],
            }
            st.post_early_victory = True

        for s in range(n):
            for d_i in (0, 1):
                if st.def_loc[s][d_i][0] == "FORET":
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    _ops(st, 1, track=True)
        if st.duel_pos is not None:
            st.duel_pos = None
            _ops(st, 1, track=True)
        if cfg.nb_animaux >= 1 and st.temoin_eveil_couche:
            _ops(st, 1, track=True)
        st.temoin_eveil_couche = False
        for ci in range(TRACK_LEN):
            if not st.col_flipped[ci]:
                st.col_flipped[ci] = True
                _ops(st, 1, track=True)
                break
        st.paravents_ouverts = False
        st.tour += 1
        if check_invariants:
            assert st.audit_invariants() == []
    _ = resolve_tile_choice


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

    def choose_gardien_effect(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        return self._pick(obs, options)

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
