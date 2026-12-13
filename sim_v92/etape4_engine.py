"""Moteur en 5 étapes et agents simulés (B0..B4, C1..C4, S0..S6) pour le tir de contrôle Étape 4."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    GameOver,
)
from engine.rng import (
    SRC_BOT_TIEBREAK,
    SRC_DICE,
    SRC_MACHINE_SHUFFLE,
    rand_below,
    roll_d6,
    shuffle_deterministic,
)
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PEUPLE_TO_ID,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    V9_TRIG_ENTRAIDE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_PARADE,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
    v9_gardien_trigger_of_tile,
)
from sim_v92.etape4_state import Etape4Config, Etape4Obs, Etape4State
from sim_v92.state_v92 import TAC_AU_LOIN, TAC_DEVANT, TAC_SUR_PLACE


class Etape4Agent(Protocol):
    """Contrat de décision sans fuite d'information pour tous les agents Étape 4."""

    open_paravents: bool
    blind_all_paravents: bool
    silo_wave_snapshot: bool

    def choose_setup_trap(self, obs: Etape4Obs, cells: tuple[int, ...]) -> int: ...
    def choose_setup_alt(self, obs: Etape4Obs, mtypes: tuple[int, ...]) -> int: ...
    def choose_setup_essaim(
        self, obs: Etape4Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def seat_wave_priority(
        self, obs: Etape4Obs, *, is_wave1: bool
    ) -> tuple[int, float]: ...
    def choose_wave_target(
        self, obs: Etape4Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]: ...
    def choose_duel(
        self,
        obs: Etape4Obs,
        placed_target: tuple[Any, ...],
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]: ...
    def choose_tambour(
        self, obs: Etape4Obs, placed_target: tuple[Any, ...]
    ) -> bool: ...
    def choose_construction_order(
        self, obs: Etape4Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_nid_parcel(
        self, obs: Etape4Obs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_gardien_etalon(
        self, obs: Etape4Obs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...
    def choose_oiseau_die(
        self, obs: Etape4Obs, card: int, dice: tuple[int, int]
    ) -> int: ...
    def choose_saboteur_target(
        self, obs: Etape4Obs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_eclosion_cell(
        self, obs: Etape4Obs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_reve_etouffer(
        self, obs: Etape4Obs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_patron_dismantle(
        self, obs: Etape4Obs, ray: int, slots: tuple[int, ...]
    ) -> int: ...
    def choose_accalmie(
        self, obs: Etape4Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...


def make_obs_e4(st: Etape4State, seat: int, agent: Etape4Agent) -> Etape4Obs:
    return Etape4Obs(
        st,
        observer_seat=seat,
        open_paravents=agent.open_paravents,
        blind_all_paravents=agent.blind_all_paravents,
    )


def own_frontier_slots_e4(seat: int, n_players: int) -> tuple[int, int, int, int]:
    left_e = (seat - 1) % n_players
    right_e = seat
    return (left_e * 2, left_e * 2 + 1, right_e * 2, right_e * 2 + 1)


def list_nid_parcels_e4(st: Etape4State, slot_idx: int) -> tuple[tuple[int, int], ...]:
    if not st.cfg.has_insectes:
        return ()
    r0, r1 = st.cfg.frontier_rays(slot_idx)
    allow_mach = st.cfg.nest_allows_machine_cell
    out: list[tuple[int, int]] = []
    for r in (r0, r1):
        for p in range(1, st.cfg.p_max + 1):
            if not st.est_boisee(r, p) or st.nids[r][p - 1] != 0:
                continue
            if not allow_mach and st.machines_on_cell(r, p):
                continue
            out.append((r, p))
    return tuple(out)


def is_tile_placeable_e4(st: Etape4State, slot_idx: int) -> bool:
    if st.slot_status[slot_idx] != LISIERE_UNCONSTRUCTED:
        return False
    tid = st.cfg.frontier_slots[slot_idx]
    fam = SYNERGY_META[tid][0]
    if fam == FAMILLE_GARDIEN:
        if st.cfg.nb_animaux <= 0:
            return False
        if st.cfg.unlimited_guardians_per_trigger:
            return True
        trig = v9_gardien_trigger_of_tile(tid)
        return len(st.gardiens_by_trig[trig - 1]) < 2
    if fam == FAMILLE_REVE:
        if st.cfg.nb_oniriques <= 0:
            return False
        return (
            st.cfg.unlimited_dreams_per_col or len(st.reves_by_col[TRACK_LEN - 1]) == 0
        )
    if fam == FAMILLE_CROISSANCE:
        return len(list_nid_parcels_e4(st, slot_idx)) > 0
    return False


def list_legal_wave_targets_e4(
    st: Etape4State, seat: int, *, is_wave1: bool
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    n = cfg.n_players
    peuple = cfg.peuples[seat]
    targets: list[tuple[Any, ...]] = []

    if not is_wave1:
        allowed_rays = tuple(range(n))
        allowed_slots: tuple[int, ...] = tuple(range(2 * n))
    else:
        allowed_rays = tuple(range(n)) if st.is_ray_empty(seat) else (seat,)
        allowed_slots = (
            tuple(range(2 * n)) if peuple == "O" else own_frontier_slots_e4(seat, n)
        )

    for r in allowed_rays:
        for p in range(1, cfg.p_max + 1):
            if st.est_boisee(r, p):
                targets.append(("FORET", r, p))

    for sl in allowed_slots:
        if is_tile_placeable_e4(st, sl) and len(st.defenders_on_frontier(sl)) < 2:
            targets.append(("FRONTIERE", sl))

    if cfg.nb_oniriques >= 1:
        for col_c in range(1, TRACK_LEN + 1):
            for r_num in st.reves_by_col[col_c - 1]:
                if len(st.defenders_on_reve_tile(r_num)) < 2:
                    targets.append(("REVE", r_num))

    return tuple(targets)


def list_accalmie_options_e4(st: Etape4State, seat: int) -> tuple[tuple[Any, ...], ...]:
    if st.tour >= 7 or all(st.col_flipped):
        return (("PASSER",),)
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    n = cfg.n_players
    opts: list[tuple[Any, ...]] = [("PASSER",)]

    in_sab = any(st.def_loc[seat][i][0] in ("SAC", "PARAVENT") for i in (0, 1))
    if not in_sab:
        seen_cells: set[tuple[int, int]] = set()
        for d_i in (0, 1):
            loc = st.def_loc[seat][d_i]
            if loc[0] == "FORET" and (loc[1], loc[2]) not in seen_cells:
                seen_cells.add((loc[1], loc[2]))
                opts.append(("INFILTRER_SABOTAGE", loc[1], loc[2], d_i))

    if peuple == "R":
        eligible_trap_cells = [
            (r, p)
            for r in range(n)
            for p in range(1, cfg.p_max + 1)
            if st.est_boisee(r, p)
            and not st.pieges[r][p - 1]
            and not st.machines_on_cell(r, p)
            and len(st.defenders_on_cell(r, p)) >= 1
        ]
        if st.r_trap_reserve >= 1:
            for r, p in eligible_trap_cells:
                opts.append(("POSER_PIEGE_R", r, p))
        else:
            on_board = [
                (sr, sp)
                for sr in range(n)
                for sp in range(1, cfg.p_max + 1)
                if st.pieges[sr][sp - 1]
            ]
            for sr, sp in on_board:
                for dr, dp in eligible_trap_cells:
                    opts.append(("DEPLACER_PIEGE_R", sr, sp, dr, dp))

    if peuple in ("M", "R", "O"):
        for sl, tid in enumerate(cfg.frontier_slots):
            if st.slot_status[sl] != LISIERE_CONSTRUCTED:
                continue
            fam, gov, g_num = SYNERGY_META[tid]
            if fam != FAMILLE_GARDIEN or gov != peuple:
                continue
            if not any(g_num in lst for lst in st.gardiens_by_trig):
                continue
            for r in cfg.frontier_rays(sl):
                for p in range(1, cfg.p_max + 1):
                    if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1:
                        opts.append(("ENRACINER_GARDIEN", sl, r, p))

    if peuple == "I":
        for sl, tid in enumerate(cfg.frontier_slots):
            if st.slot_status[sl] != LISIERE_CONSTRUCTED:
                continue
            fam, gov, m_num = SYNERGY_META[tid]
            if fam != FAMILLE_CROISSANCE or gov != "I":
                continue
            for r in range(n):
                for p in range(1, cfg.p_max + 1):
                    if (
                        st.nids[r][p - 1] == m_num
                        and len(st.defenders_on_cell(r, p)) >= 1
                    ):
                        opts.append(("ENRACINER_NID", sl, r, p))

    return tuple(opts)


def _pop_one_defender_to_hand_e4(st: Etape4State, r: int, p: int) -> None:
    ordered = sorted(
        range(st.cfg.n_players),
        key=lambda s: (0 if s == r else 1, st.cfg.peuple_prio(st.cfg.peuples[s])),
    )
    for s in ordered:
        for d_i in (1, 0):
            if st.def_loc[s][d_i] == ("FORET", r, p):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                return
    raise AssertionError(f"Aucun Défenseur présent en ({r},{p})")


def fire_trigger_e4(
    st: Etape4State,
    agent: Etape4Agent,
    trig_code: int,
    *,
    etape_1_5: int,
    target_ray: int | None = None,
    involved_seats: set[int] | None = None,
    track_metrics: bool = True,
) -> None:
    cfg = st.cfg
    if cfg.nb_animaux <= 0:
        return
    if track_metrics:
        st.metrics.trigger_events_by_type[trig_code - 1] += 1

    matches: list[tuple[int, int, int, int]] = []
    for idx_g, g_num in enumerate(st.gardiens_by_trig[trig_code - 1]):
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        if sl is None:
            continue
        r_gov, r_part = cfg.frontier_rays(sl)
        is_pf = trig_code in (V9_TRIG_PARADE, V9_TRIG_FURTIVITE) and target_ray in (
            r_gov,
            r_part,
        )
        is_en = (
            trig_code == V9_TRIG_ENTRAIDE
            and involved_seats is not None
            and r_gov in involved_seats
        )
        if is_pf or is_en:
            matches.append((cfg.peuple_prio(cfg.peuples[r_gov]), idx_g, g_num, r_gov))

    matches.sort()
    seats_ord = cfg.ordered_seats()
    for _prio, _idx_g, g_num, r_gov in matches:
        if track_metrics:
            st.metrics.gardien_activations_total += 1
            if (
                etape_1_5 == 3
                and trig_code == V9_TRIG_ENTRAIDE
                and cfg.peuples[r_gov] == "O"
            ):
                st.metrics.oiseau_entraide_step3_acts += 1
        if not cfg.etalon:
            continue
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        assert sl is not None
        r0, r1 = cfg.frontier_rays(sl)
        reculable: list[tuple[int, int]] = []
        for r_m in seats_ord:
            if r_m not in (r0, r1):
                continue
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if (
                    not st.mach_retired[r_m][mt]
                    and st.next_boisee_vers_bordure(r_m, st.mach_pos[r_m][mt])
                    is not None
                ):
                    reculable.append((r_m, mt))
        if not reculable:
            continue
        g_opts: tuple[tuple[Any, ...], ...] = (
            ("PASSER",),
            *(("RECULER", rm, mt) for rm, mt in reculable),
        )
        ch = agent.choose_gardien_etalon(make_obs_e4(st, r_gov, agent), tid, g_opts)
        if track_metrics:
            st.metrics.record_seq_choice(r_gov, len(g_opts))
        if ch[0] == "RECULER":
            rm, mt = int(ch[1]), int(ch[2])
            dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
            if dst_p is not None:
                st.mach_pos[rm][mt] = dst_p
                if track_metrics:
                    st.metrics.add_ops(etape_1_5, 1)


def apply_final_repousse_e4(st: Etape4State, *, cause: str = CAUSE_TOUR_7) -> GameOver:
    cfg = st.cfg
    if not st.repousse_applied:
        quotas = [0] * cfg.n_players
        for sl, st_code in enumerate(st.slot_status):
            if st_code == LISIERE_ROOTED:
                motif = TILE_REPOUSSE_SPEC[cfg.frontier_slots[sl]][0]
                r_orig, r_vois = cfg.frontier_rays(sl)
                quotas[r_orig] += 2 if motif == "[2]" else 1
                if motif == "[1+1]":
                    quotas[r_vois] += 1
        conv = 0
        for r in range(cfg.n_players):
            rem = quotas[r]
            for p in range(cfg.p_max, 0, -1):
                if rem <= 0:
                    break
                s_here = st.souches[r][p - 1]
                if s_here > 0:
                    flip = min(rem, s_here)
                    st.arbres[r][p - 1] += flip
                    st.souches[r][p - 1] -= flip
                    rem -= flip
                    conv += flip
        st.repousse_applied = True
        st.metrics.add_ops(5, conv)
    st.etape = 99
    tot = st.total_arbres()
    return GameOver(
        tour_fin=st.tour,
        cause_fin=cause,
        score_arbres=tot,
        ratio_arbres=tot / float(cfg.total_init_trees),
    )


def _place_wave_pawn_e4(
    st: Etape4State,
    seat: int,
    target: tuple[Any, ...],
    *,
    is_wave1: bool,
    agent: Etape4Agent,
    track_metrics: bool = True,
) -> None:
    d_i = next((i for i in (0, 1) if st.def_loc[seat][i][0] == "MAIN"), None)
    if d_i is None or target[0] == "PASSER_IMPASSE":
        return
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    if target[0] == "FORET":
        r, p = int(target[1]), int(target[2])
        st.def_loc[seat][d_i] = ("FORET", r, p)
        if track_metrics:
            st.metrics.add_ops(2, 1)
        if peuple == "M" and st.duel_pos is None:
            d_opts = (("PASSER",), ("POSER_DUEL", r, p))
            ch_d = agent.choose_duel(make_obs_e4(st, seat, agent), target, d_opts)
            if ch_d[0] == "POSER_DUEL":
                st.duel_pos = (r, p)
                if track_metrics:
                    st.metrics.add_ops(2, 1)
    elif target[0] == "FRONTIERE":
        sl = int(target[1])
        if (
            track_metrics
            and is_wave1
            and peuple == "O"
            and sl not in own_frontier_slots_e4(seat, cfg.n_players)
        ):
            st.metrics.envol_uses += 1
        st.def_loc[seat][d_i] = ("FRONTIERE", sl, 0)
        if track_metrics:
            st.metrics.add_ops(2, 1)
        if (
            peuple == "H"
            and st.tambour is None
            and SYNERGY_META[cfg.frontier_slots[sl]][0] == FAMILLE_REVE
            and agent.choose_tambour(make_obs_e4(st, seat, agent), target)
        ):
            st.tambour = ("FRONTIERE", sl)
            if track_metrics:
                st.metrics.add_ops(2, 1)
    elif target[0] == "REVE":
        r_num = int(target[1])
        st.def_loc[seat][d_i] = ("REVE", r_num, 0)
        if track_metrics:
            st.metrics.add_ops(2, 1)
        if (
            peuple == "H"
            and st.tambour is None
            and agent.choose_tambour(make_obs_e4(st, seat, agent), target)
        ):
            st.tambour = ("REVE", r_num)
            if track_metrics:
                st.metrics.add_ops(2, 1)


def _update_max_reves_col(st: Etape4State) -> None:
    mx = max((len(lst) for lst in st.reves_by_col), default=0)
    st.metrics.max_reves_same_col = max(st.metrics.max_reves_same_col, mx)


def _run_step3_e4(
    st: Etape4State, agent: Etape4Agent, *, track_metrics: bool = True
) -> None:
    cfg = st.cfg
    n = cfg.n_players
    st.etape = 3
    if track_metrics:
        st.metrics.reset_bga_chain()
    for s_gov in cfg.ordered_seats():
        p_gov = cfg.peuples[s_gov]
        comp = [
            sl
            for sl, tid in enumerate(cfg.frontier_slots)
            if SYNERGY_META[tid][1] == p_gov
            and st.slot_status[sl] == LISIERE_UNCONSTRUCTED
            and len(st.defenders_on_frontier(sl)) == 2
        ]
        if len(comp) == 2:
            s0, s1 = agent.choose_construction_order(
                make_obs_e4(st, s_gov, agent), ((comp[0], comp[1]), (comp[1], comp[0]))
            )
            if track_metrics:
                st.metrics.record_seq_choice(s_gov, 2, count_n2=False)
            comp = [s0, s1]
        for sl in comp:
            builders = st.defenders_on_frontier(sl)
            if not is_tile_placeable_e4(st, sl):
                for sb, db in builders:
                    st.def_loc[sb][db] = ("MAIN", 0, 0)
                if track_metrics:
                    st.metrics.add_ops(3, len(builders))
                if st.tambour == ("FRONTIERE", sl):
                    st.tambour = None
                    if track_metrics:
                        st.metrics.add_ops(3, 1)
                continue
            tid = cfg.frontier_slots[sl]
            fam, _g, num = SYNERGY_META[tid]
            b_seats = {sb for sb, _ in builders}
            if fam == FAMILLE_GARDIEN:
                trig = v9_gardien_trigger_of_tile(tid)
                st.gardiens_by_trig[trig - 1].append(num)
                st.slot_status[sl] = LISIERE_CONSTRUCTED
                for sb, db in builders:
                    st.def_loc[sb][db] = ("MAIN", 0, 0)
                if track_metrics:
                    st.metrics.add_ops(3, 1 + len(builders))
            elif fam == FAMILLE_REVE:
                st.reves_by_col[TRACK_LEN - 1].append(num)
                st.slot_status[sl] = LISIERE_CONSTRUCTED
                for sb, db in builders:
                    st.def_loc[sb][db] = ("MAIN", 0, 0)
                if track_metrics:
                    st.metrics.add_ops(3, 1 + len(builders))
                if st.tambour == ("FRONTIERE", sl):
                    st.tambour = None
                    if (
                        cfg.unlimited_dreams_per_col
                        or len(st.reves_by_col[TRACK_LEN - 2]) == 0
                    ):
                        st.reves_by_col[TRACK_LEN - 1].remove(num)
                        st.reves_by_col[TRACK_LEN - 2].append(num)
                        if track_metrics:
                            st.metrics.add_ops(3, 2)
                            st.metrics.tambour_uses += 1
                    elif track_metrics:
                        st.metrics.add_ops(3, 1)
                if track_metrics:
                    _update_max_reves_col(st)
            else:
                nid_cells = list_nid_parcels_e4(st, sl)
                if len(nid_cells) == 1:
                    nr, np = nid_cells[0]
                else:
                    nr, np = agent.choose_nid_parcel(
                        make_obs_e4(st, s_gov, agent), sl, nid_cells
                    )
                    if track_metrics:
                        st.metrics.record_seq_choice(s_gov, len(nid_cells))
                st.nids[nr][np - 1] = num
                st.slot_status[sl] = LISIERE_CONSTRUCTED
                for sb, db in builders:
                    st.def_loc[sb][db] = ("MAIN", 0, 0)
                if track_metrics:
                    st.metrics.add_ops(3, 1 + len(builders))

            if track_metrics:
                st.metrics.tiles_built_total += 1
                if st.tour <= 3:
                    st.metrics.tiles_built_t1_t3 += 1
            if len(b_seats) >= 2:
                fire_trigger_e4(
                    st,
                    agent,
                    V9_TRIG_ENTRAIDE,
                    etape_1_5=3,
                    involved_seats=b_seats,
                    track_metrics=track_metrics,
                )

    orphans = 0
    for sl in range(2 * n):
        for sb, db in st.defenders_on_frontier(sl):
            st.def_loc[sb][db] = ("MAIN", 0, 0)
            orphans += 1
    if track_metrics and orphans > 0:
        st.metrics.add_ops(3, orphans)
    if st.tambour is not None and st.tambour[0] == "FRONTIERE":
        st.tambour = None
        if track_metrics:
            st.metrics.add_ops(3, 1)


def _run_step4_e4(
    st: Etape4State, agent: Etape4Agent, *, track_metrics: bool = True
) -> None:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    st.etape = 4
    st.paravents_ouverts = True
    if track_metrics:
        st.metrics.reset_bga_chain()
        st.metrics.add_ops(4, n)

    if cfg.has_oiseaux:
        so = cfg.seat_of("O")
        assert so is not None
        co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
        if 1 <= co <= 12 and d1o > 0 and d2o > 0 and d1o != d2o:
            d_lo, d_hi = min(d1o, d2o), max(d1o, d2o)
            if track_metrics:
                st.metrics.oiseau_2dice_choices += 1
                if st.active_col_tactic(d_lo) != st.active_col_tactic(d_hi):
                    st.metrics.oiseau_2dice_diff_tactic += 1
            ch_do = agent.choose_oiseau_die(
                make_obs_e4(st, so, agent), co, (d_lo, d_hi)
            )
            if track_metrics:
                st.metrics.record_seq_choice(so, 2)
            st.hand_d1[so], st.hand_d2[so] = ch_do, 0

    for s in seats_ord:
        c = st.hand_card[s]
        if 1 <= c <= 12:
            mr, mt = unpack_machine_card(c)
            if not st.mach_retired[mr][mt]:
                st.mach_col[mr][mt] = st.hand_d1[s]
            else:
                st.mach_boxed[mr][mt] = True
            if track_metrics:
                st.metrics.add_ops(4, 1)
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0

    for s in seats_ord:
        c = st.hand_card[s]
        if is_saboteur_card(c):
            os_i, od_i = unpack_saboteur_card(c)
            adj = tuple(dict.fromkeys((s, (s - 1) % n, (s + 1) % n)))
            rec_list = [
                (rm, mt)
                for rm in adj
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if not st.mach_retired[rm][mt]
                and st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt]) is not None
            ]
            moved_ray: int | None = None
            if len(rec_list) == 1:
                rm, mt = rec_list[0]
                dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                assert dst_p is not None
                st.mach_pos[rm][mt] = dst_p
                moved_ray = rm
                if track_metrics:
                    st.metrics.add_ops(4, 1)
            elif len(rec_list) >= 2:
                rm, mt = agent.choose_saboteur_target(
                    make_obs_e4(st, s, agent), tuple(rec_list)
                )
                if track_metrics:
                    st.metrics.record_seq_choice(s, len(rec_list))
                dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                assert dst_p is not None
                st.mach_pos[rm][mt] = dst_p
                moved_ray = rm
                if track_metrics:
                    st.metrics.add_ops(4, 1)
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
            if track_metrics:
                st.metrics.add_ops(4, 1)
                st.metrics.saboteurs_resolved += 1
            if moved_ray is not None:
                fire_trigger_e4(
                    st,
                    agent,
                    V9_TRIG_FURTIVITE,
                    etape_1_5=4,
                    target_ray=moved_ray,
                    track_metrics=track_metrics,
                )

    if cfg.has_insectes:
        si = cfg.seat_of("I")
        assert si is not None
        active_nids = [
            (m_num, r, p)
            for m_num in range(1, 6)
            for r in range(n)
            for p in range(1, cfg.p_max + 1)
            if st.nids[r][p - 1] == m_num
        ]
        for m_num, nr, np in active_nids:
            k_sp = min(2 if cfg.etalon else 1, st.essaim_reserve)
            if k_sp <= 0:
                st.nid_eclos.add(m_num)
                continue
            d_cells: list[tuple[int, int]] = [(nr, np)]
            pb = st.next_boisee_vers_bordure(nr, np)
            if pb is not None:
                d_cells.append((nr, pb))
            ph = st.next_boisee_vers_coeur(nr, np)
            if ph is not None:
                d_cells.append((nr, ph))
            for _ in range(k_sp):
                if len(d_cells) == 1:
                    dr_c, dp_c = d_cells[0]
                else:
                    dr_c, dp_c = agent.choose_eclosion_cell(
                        make_obs_e4(st, si, agent), m_num, tuple(d_cells)
                    )
                    if track_metrics:
                        st.metrics.record_seq_choice(si, len(d_cells))
                st.essaim_reserve -= 1
                st.insectes[dr_c][dp_c - 1] += 1
                if track_metrics:
                    st.metrics.add_ops(4, 1, insect_ops=1)
            st.nid_eclos.add(m_num)

    se = cfg.seat_of("E")
    for col_c in range(1, TRACK_LEN + 1):
        defended_r = [
            rn
            for rn in st.reves_by_col[col_c - 1]
            if len(st.defenders_on_reve_tile(rn)) >= 1
        ]
        if len(defended_r) >= 2:
            defended_r.sort(
                key=lambda rn: (
                    cfg.peuple_prio(SYNERGY_META[f"R{rn}"][1]),
                    -len(st.defenders_on_reve_tile(rn)),
                    -(
                        1
                        if se is not None
                        and se in {sr for sr, _ in st.defenders_on_reve_tile(rn)}
                        else 0
                    ),
                    rn,
                )
            )
            g0 = SYNERGY_META[f"R{defended_r[0]}"][1]
            g1 = SYNERGY_META[f"R{defended_r[1]}"][1]
            act_init = sum(
                1
                for rm in seats_ord
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
            )
            if (
                track_metrics
                and g0 == g1
                and act_init == 1
                and len(st.defenders_on_reve_tile(defended_r[0])) == 2
                and len(st.defenders_on_reve_tile(defended_r[1])) == 2
            ):
                sg = cfg.seat_of(g0)
                if sg is not None:
                    st.metrics.record_seq_choice(sg, 2)

        for r_num in defended_r:
            defs_r = st.defenders_on_reve_tile(r_num)
            if not defs_r or r_num not in st.reves_by_col[col_c - 1]:
                continue
            tid_r = f"R{r_num}"
            s_gov = cfg.seat_of(SYNERGY_META[tid_r][1])
            assert s_gov is not None
            r_seats = {sr for sr, _ in defs_r}
            distinct_r = len(r_seats) >= 2
            has_tamb = st.tambour == ("REVE", r_num)
            act_m = [
                (rm, mt)
                for rm in seats_ord
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
            ]
            if len(defs_r) == 1 or not act_m:
                mode_derive = True
                if track_metrics:
                    st.metrics.reve_derive_count += 1
            else:
                mode_derive = False
                if track_metrics:
                    st.metrics.reve_etouff_count += 1
                if len(act_m) == 1:
                    rm, mt = act_m[0]
                else:
                    rm, mt = agent.choose_reve_etouffer(
                        make_obs_e4(st, s_gov, agent), col_c, tuple(act_m)
                    )
                    if track_metrics:
                        st.metrics.record_seq_choice(s_gov, len(act_m))
                st.mach_col[rm][mt] = 0
                st.return_to_bag((machine_card_code(rm, mt),))
                if track_metrics:
                    st.metrics.add_ops(4, 1)
                if (
                    se is not None
                    and se in r_seats
                    and st.alt_reserve > 0
                    and not st.mach_alt[rm][mt]
                    and not st.mach_retired[rm][mt]
                ):
                    st.alt_reserve -= 1
                    st.mach_alt[rm][mt] = True
                    if track_metrics:
                        st.metrics.add_ops(4, 1)

            if has_tamb:
                st.tambour = None
                if track_metrics:
                    st.metrics.add_ops(4, 1)
                    st.metrics.tambour_uses += 1

            n_drifts = (
                (1 if cfg.etalon else 0)
                + (1 if mode_derive else 0)
                + (1 if has_tamb else 0)
            )
            cur_col = col_c
            for _ in range(n_drifts):
                if cur_col == 0:
                    break
                if cur_col == 1:
                    sl_r = st.slot_of_tile(tid_r)
                    assert sl_r is not None
                    st.reves_by_col[0].remove(r_num)
                    st.slot_status[sl_r] = LISIERE_ROOTED
                    if track_metrics:
                        st.metrics.add_ops(4, 1)
                    cur_col = 0
                elif (
                    cfg.unlimited_dreams_per_col
                    or len(st.reves_by_col[cur_col - 2]) == 0
                ):
                    st.reves_by_col[cur_col - 1].remove(r_num)
                    st.reves_by_col[cur_col - 2].append(r_num)
                    cur_col -= 1
                    if track_metrics:
                        st.metrics.add_ops(4, 1)
                else:
                    break

            for sr, dr_i in defs_r:
                st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
            if track_metrics:
                st.metrics.add_ops(4, len(defs_r))
                _update_max_reves_col(st)
            if len(defs_r) == 2 and distinct_r:
                fire_trigger_e4(
                    st,
                    agent,
                    V9_TRIG_ENTRAIDE,
                    etape_1_5=4,
                    involved_seats=r_seats,
                    track_metrics=track_metrics,
                )

        for rm in seats_ord:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if st.mach_col[rm][mt] != col_c or st.mach_retired[rm][mt]:
                    continue
                if st.mach_alt[rm][mt]:
                    prev_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                    st.mach_alt[rm][mt] = False
                    st.alt_reserve += 1
                    if prev_p is not None:
                        st.mach_pos[rm][mt] = prev_p
                        if track_metrics:
                            st.metrics.add_ops(4, 2)
                        fire_trigger_e4(
                            st,
                            agent,
                            V9_TRIG_FURTIVITE,
                            etape_1_5=4,
                            target_ray=rm,
                            track_metrics=track_metrics,
                        )
                    elif track_metrics:
                        st.metrics.add_ops(4, 1)
                    continue

                tac = st.active_col_tactic(col_c)
                dr_rm = st.dernier_rempart(rm)
                assert dr_rm is not None
                if tac == TAC_DEVANT:
                    nxt_p = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                    if nxt_p is not None:
                        st.mach_pos[rm][mt] = nxt_p
                        if track_metrics:
                            st.metrics.add_ops(4, 1)
                elif tac == TAC_AU_LOIN:
                    if track_metrics:
                        st.metrics.au_loin_activations += 1
                    p1 = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                    if p1 is None:
                        if track_metrics:
                            st.metrics.au_loin_capped_by_dr += 1
                    else:
                        p2 = st.next_boisee_vers_coeur(rm, p1)
                        if p2 is None:
                            if track_metrics:
                                st.metrics.au_loin_capped_by_dr += 1
                            st.mach_pos[rm][mt] = p1
                        else:
                            st.mach_pos[rm][mt] = p2
                        if track_metrics:
                            st.metrics.add_ops(4, 1)

                p_cur = st.mach_pos[rm][mt]
                if st.pieges[rm][p_cur - 1]:
                    st.pieges[rm][p_cur - 1] = False
                    st.r_trap_reserve += 1
                    if track_metrics:
                        st.metrics.r_traps_triggered += 1
                    prev_p = st.next_boisee_vers_bordure(rm, p_cur)
                    if prev_p is not None:
                        st.mach_pos[rm][mt] = prev_p
                        if track_metrics:
                            st.metrics.add_ops(4, 2)
                        fire_trigger_e4(
                            st,
                            agent,
                            V9_TRIG_FURTIVITE,
                            etape_1_5=4,
                            target_ray=rm,
                            track_metrics=track_metrics,
                        )
                    elif track_metrics:
                        st.metrics.add_ops(4, 1)
                    continue

                base_s = cfg.dotation[p_cur - 1]
                if tac == TAC_SUR_PLACE:
                    seuil = base_s + 1
                elif tac == TAC_AU_LOIN:
                    seuil = max(1, base_s - 1)
                else:
                    seuil = base_s

                if track_metrics:
                    st.metrics.total_strikes += 1
                    if p_cur == 1:
                        st.metrics.strikes_on_p1 += 1
                    if seuil >= 3:
                        st.metrics.strikes_seuil_ge3 += 1

                defs_cell = st.defenders_on_cell(rm, p_cur)
                d_cnt = len(defs_cell)
                for sd, di in defs_cell:
                    st.def_loc[sd][di] = ("MAIN", 0, 0)
                b_duel = 0
                if st.duel_pos == (rm, p_cur):
                    b_duel = 1
                    st.duel_pos = None
                    if track_metrics:
                        st.metrics.duel_uses += 1
                if track_metrics:
                    st.metrics.add_ops(4, d_cnt + b_duel)

                ins_p = st.insectes[rm][p_cur - 1]
                if d_cnt + b_duel + ins_p >= seuil:
                    ins_dep = max(0, seuil - d_cnt - b_duel)
                    if ins_dep > 0:
                        st.insectes[rm][p_cur - 1] -= ins_dep
                        st.essaim_reserve += ins_dep
                        if track_metrics:
                            st.metrics.add_ops(4, 1, insect_ops=ins_dep)
                    fire_trigger_e4(
                        st,
                        agent,
                        V9_TRIG_PARADE,
                        etape_1_5=4,
                        target_ray=rm,
                        track_metrics=track_metrics,
                    )
                    continue

                patron_hit = st.patron_ray == rm
                is_dr = p_cur == dr_rm
                a_bef = st.arbres[rm][p_cur - 1]
                s_bef = st.souches[rm][p_cur - 1]
                if is_dr or patron_hit:
                    felled = a_bef
                    st.arbres[rm][p_cur - 1] = 0
                    st.souches[rm][p_cur - 1] = 0
                elif mt == MACHINE_ABATTEUSE:
                    felled = a_bef
                    st.arbres[rm][p_cur - 1] = 0
                    st.souches[rm][p_cur - 1] = s_bef + a_bef - 1
                else:
                    felled = 1 if a_bef >= 1 else 0
                    st.arbres[rm][p_cur - 1] = a_bef - felled
                    st.souches[rm][p_cur - 1] = 0
                if track_metrics:
                    st.metrics.add_ops(4, 1)
                    st.metrics.trees_felled_by_turn[st.tour - 1] += felled

                if not st.est_boisee(rm, p_cur):
                    st.vider_case(rm, p_cur, patron_handling_active=patron_hit)
                if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
                    st.temoin_eveil_couche = True
                    if track_metrics:
                        st.metrics.add_ops(4, 1)

                if patron_hit:
                    if track_metrics:
                        st.metrics.patron_sanctions += 1
                    act_sl = tuple(
                        sl
                        for sl, tid in enumerate(cfg.frontier_slots)
                        if SYNERGY_META[tid][1] == cfg.peuples[rm]
                        and st.slot_status[sl] == LISIERE_CONSTRUCTED
                    )
                    chosen_sl: int | None = None
                    if len(act_sl) == 1:
                        chosen_sl = act_sl[0]
                    elif len(act_sl) >= 2:
                        chosen_sl = agent.choose_patron_dismantle(
                            make_obs_e4(st, rm, agent), rm, act_sl
                        )
                        if track_metrics:
                            st.metrics.record_seq_choice(rm, len(act_sl))
                    if chosen_sl is not None:
                        tid_d = cfg.frontier_slots[chosen_sl]
                        fam_d, _gd, num_d = SYNERGY_META[tid_d]
                        extra_ret = 0
                        if fam_d == FAMILLE_REVE:
                            extra_ret += len(st.defenders_on_reve_tile(num_d))
                            if st.tambour == ("REVE", num_d):
                                extra_ret += 1
                        st.dismantle_tile(chosen_sl)
                        if track_metrics:
                            st.metrics.add_ops(4, 1 + extra_ret)
                            st.metrics.patron_dismantles += 1
                    st.patron_ray = None
                    st.return_to_bag((CARD_PATRON,))
                    if track_metrics:
                        st.metrics.add_ops(4, 1)

        col_cards: list[int] = []
        for rm in seats_ord:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if st.mach_col[rm][mt] == col_c:
                    st.mach_col[rm][mt] = 0
                    col_cards.append(machine_card_code(rm, mt))
        if col_cards:
            st.return_to_bag(col_cards)
            if track_metrics:
                st.metrics.add_ops(4, 1)

    if track_metrics:
        st.metrics.gardien_active_turns_total += st.active_gardiens_count()


def _apply_single_accalmie_e4(
    st: Etape4State, seat: int, ch_a: tuple[Any, ...], *, track_metrics: bool
) -> None:
    act = ch_a[0]
    if act == "PASSER":
        return
    if act == "INFILTRER_SABOTAGE":
        d_i = int(ch_a[3])
        st.def_loc[seat][d_i] = ("SAC", 0, 0)
        st.return_to_bag((saboteur_card_code(seat, d_i),))
        if track_metrics:
            st.metrics.add_ops(5, 1)
            st.metrics.saboteurs_infiltrated += 1
    elif act == "POSER_PIEGE_R":
        ra, pa = int(ch_a[1]), int(ch_a[2])
        _pop_one_defender_to_hand_e4(st, ra, pa)
        st.pieges[ra][pa - 1] = True
        st.r_trap_reserve -= 1
        if track_metrics:
            st.metrics.add_ops(5, 2)
            st.metrics.r_traps_placed += 1
    elif act == "DEPLACER_PIEGE_R":
        sr, sp, dr, dp = int(ch_a[1]), int(ch_a[2]), int(ch_a[3]), int(ch_a[4])
        _pop_one_defender_to_hand_e4(st, dr, dp)
        st.pieges[sr][sp - 1] = False
        st.pieges[dr][dp - 1] = True
        if track_metrics:
            st.metrics.add_ops(5, 2)
            st.metrics.r_traps_moved += 1
    elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
        sl_a, ra, pa = int(ch_a[1]), int(ch_a[2]), int(ch_a[3])
        _pop_one_defender_to_hand_e4(st, ra, pa)
        st.root_tile(sl_a)
        if track_metrics:
            st.metrics.add_ops(5, 2)


def _run_accalmie_e4(
    st: Etape4State, agent: Etape4Agent, *, track_metrics: bool = True
) -> None:
    seats_ord = st.cfg.ordered_seats()
    if not st.cfg.simultaneous_accalmie:
        for s in seats_ord:
            acc_opts = list_accalmie_options_e4(st, s)
            if len(acc_opts) <= 1:
                continue
            ch_a = agent.choose_accalmie(make_obs_e4(st, s, agent), acc_opts)
            if track_metrics:
                st.metrics.record_seq_choice(s, len(acc_opts), count_n2=True)
            _apply_single_accalmie_e4(st, s, ch_a, track_metrics=track_metrics)
        return

    snap = st.clone()
    planned: dict[int, tuple[Any, ...]] = {}
    for s in seats_ord:
        opts_0 = list_accalmie_options_e4(snap, s)
        if len(opts_0) > 1:
            planned[s] = agent.choose_accalmie(make_obs_e4(snap, s, agent), opts_0)
            if track_metrics:
                st.metrics.record_seq_choice(s, len(opts_0), count_n2=False)
    if not planned:
        return
    if track_metrics:
        st.metrics.record_n2_simultaneous_window(len(planned))
    for s in seats_ord:
        if s not in planned:
            continue
        cur_opts = list_accalmie_options_e4(st, s)
        ch_s = planned[s]
        if ch_s in cur_opts:
            _apply_single_accalmie_e4(st, s, ch_s, track_metrics=track_metrics)
        elif len(cur_opts) > 1:
            ch_fb = agent.choose_accalmie(make_obs_e4(st, s, agent), cur_opts)
            if track_metrics:
                st.metrics.record_seq_choice(s, len(cur_opts), count_n2=True)
            _apply_single_accalmie_e4(st, s, ch_fb, track_metrics=track_metrics)


def _check_invariants_e4(st: Etape4State) -> None:
    errs = st.audit_invariants()
    if errs:
        st.metrics.invariant_violations += len(errs)
        raise AssertionError(
            f"Violation invariant Etape 4 (T{st.tour} E{st.etape}): {errs}"
        )


def play_etape4_game(
    st: Etape4State, agent: Etape4Agent, *, check_invariants: bool = True
) -> GameOver:
    """Exécute une partie complète Étape 4 (Mise en place + jusqu'à 7 tours en 5 étapes)."""
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()

    if not st.setup_done:
        if cfg.has_reptiles:
            sr = cfg.seat_of("R")
            assert sr is not None
            c_cells = tuple(
                p for p in range(1, cfg.p_max + 1) if not st.machines_on_cell(sr, p)
            ) or tuple(range(1, cfg.p_max + 1))
            p_tr = agent.choose_setup_trap(make_obs_e4(st, sr, agent), c_cells)
            st.pieges[sr][p_tr - 1] = True
            st.r_trap_reserve -= 1
        if cfg.has_entites:
            se = cfg.seat_of("E")
            assert se is not None
            mt_e = agent.choose_setup_alt(
                make_obs_e4(st, se, agent), (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            st.mach_alt[se][mt_e] = True
            st.alt_reserve -= 1
        if cfg.has_insectes:
            si = cfg.seat_of("I")
            assert si is not None
            pairs_i = tuple(
                (p1, p2)
                for p1 in range(1, cfg.p_max + 1)
                for p2 in range(p1, cfg.p_max + 1)
            )
            p1_i, p2_i = agent.choose_setup_essaim(make_obs_e4(st, si, agent), pairs_i)
            st.insectes[si][p1_i - 1] += 1
            st.insectes[si][p2_i - 1] += 1
            st.essaim_reserve -= 2
        st.setup_done = True
        st.etape = 1
        if check_invariants:
            _check_invariants_e4(st)

    while True:
        st.etape = 1
        st.paravents_ouverts = False
        st.metrics.reset_bga_chain()

        for s in seats_ord:
            while True:
                c, boxed = st.draw_from_bag()
                st.metrics.add_ops(1, boxed)
                if c == CARD_PATRON:
                    if not st.is_ray_empty(s):
                        st.patron_ray = s
                        st.metrics.add_ops(1, 2)
                        st.metrics.patron_draws += 1
                        continue
                    c2, boxed2 = st.draw_from_bag()
                    st.return_to_bag((CARD_PATRON,))
                    st.metrics.add_ops(1, 1 + boxed2)
                    c = c2
                if is_saboteur_card(c):
                    os_i, od_i = unpack_saboteur_card(c)
                    st.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
                st.hand_card[s] = c
                if c != CARD_NONE:
                    st.metrics.add_ops(1, 1)
                break

        for s in range(n):
            c = st.hand_card[s]
            if c == CARD_NONE or is_saboteur_card(c):
                st.hand_d1[s] = 0
                st.hand_d2[s] = 0
            else:
                p_code = cfg.peuples[s]
                p_id = PEUPLE_TO_ID[p_code]
                d1 = roll_d6(cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 0)
                if p_code == "O":
                    d2 = roll_d6(cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 1)
                    st.hand_d1[s], st.hand_d2[s] = d1, d2
                    st.metrics.add_ops(1, 2)
                else:
                    st.hand_d1[s], st.hand_d2[s] = d1, 0
                    st.metrics.add_ops(1, 1)
        if check_invariants:
            _check_invariants_e4(st)

        st.etape = 2
        silo_snap = st.clone() if agent.silo_wave_snapshot else None
        for is_w1 in (True, False):
            active_seats = [
                s
                for s in range(n)
                if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
            ]
            if not active_seats:
                continue
            if silo_snap is not None:
                planned_w: dict[int, tuple[Any, ...]] = {}
                for s in active_seats:
                    sim_s = silo_snap.clone()
                    if not is_w1 and st.def_loc[s][0][0] != "MAIN":
                        sim_s.def_loc[s][0] = st.def_loc[s][0]
                    leg_b = list_legal_wave_targets_e4(sim_s, s, is_wave1=is_w1)
                    if leg_b:
                        planned_w[s] = agent.choose_wave_target(
                            make_obs_e4(sim_s, s, agent), leg_b, is_wave1=is_w1
                        )
                for s in sorted(
                    active_seats, key=lambda x: cfg.peuple_prio(cfg.peuples[x])
                ):
                    real_leg = list_legal_wave_targets_e4(st, s, is_wave1=is_w1)
                    if not real_leg:
                        continue
                    tgt = planned_w.get(s, real_leg[0])
                    if tgt not in real_leg:
                        tgt = agent.choose_wave_target(
                            make_obs_e4(st, s, agent), real_leg, is_wave1=is_w1
                        )
                    st.metrics.player_decisions += 1
                    _place_wave_pawn_e4(st, s, tgt, is_wave1=is_w1, agent=agent)
            else:
                rem = list(active_seats)
                for tick in (1, 2, 3):
                    if not rem:
                        break
                    ready: list[tuple[int, int, int, int]] = []
                    for s in rem:
                        tk, urg = agent.seat_wave_priority(
                            make_obs_e4(st, s, agent), is_wave1=is_w1
                        )
                        if tk <= tick or tick == 3:
                            prio = cfg.peuple_prio(cfg.peuples[s])
                            ready.append((tick, -round(urg * 1_000_000), prio, s))
                    ready.sort()
                    for _tk, _nurg, _pr, s in ready:
                        real_leg = list_legal_wave_targets_e4(st, s, is_wave1=is_w1)
                        if real_leg:
                            tgt = agent.choose_wave_target(
                                make_obs_e4(st, s, agent), real_leg, is_wave1=is_w1
                            )
                            st.metrics.player_decisions += 1
                            _place_wave_pawn_e4(st, s, tgt, is_wave1=is_w1, agent=agent)
                        rem.remove(s)
        if check_invariants:
            _check_invariants_e4(st)

        _run_step3_e4(st, agent, track_metrics=True)
        if check_invariants:
            _check_invariants_e4(st)

        _run_step4_e4(st, agent, track_metrics=True)
        if check_invariants:
            _check_invariants_e4(st)

        st.etape = 5
        st.metrics.reset_bga_chain()
        if all(st.col_flipped) or st.tour >= 7:
            res_end = apply_final_repousse_e4(st, cause=CAUSE_TOUR_7)
            if check_invariants:
                _check_invariants_e4(st)
            return res_end

        _run_accalmie_e4(st, agent, track_metrics=True)

        g_rep, r_rep, _n_rep = st.count_rooted_by_family()
        som_ok = cfg.nb_oniriques >= 1 and r_rep >= cfg.nb_oniriques + 1
        ev_ok = (
            cfg.nb_animaux >= 1
            and g_rep >= cfg.nb_animaux + 1
            and not st.temoin_eveil_couche
        )
        if (som_ok or ev_ok) and not st.post_early_victory:
            c_str = (
                CAUSE_SOMMEIL_AND_EVEIL
                if (som_ok and ev_ok)
                else (CAUSE_SOMMEIL_PATRON if som_ok else CAUSE_EVEIL_FORET)
            )
            if not cfg.continue_after_early_victory:
                res_early = apply_final_repousse_e4(st, cause=c_str)
                if check_invariants:
                    _check_invariants_e4(st)
                return res_early
            snap = st.clone()
            ed_go = apply_final_repousse_e4(snap, cause=c_str)
            st.metrics.early_victory_tour = st.tour
            st.metrics.early_victory_cause = c_str
            st.metrics.early_victory_trees = ed_go.score_arbres
            st.metrics.ed_snapshot = {
                "tour_fin": st.tour,
                "cause_fin": c_str,
                "score_arbres": ed_go.score_arbres,
                "ratio_arbres": ed_go.ratio_arbres,
                "phys_ops_by_step": list(snap.metrics.phys_ops_by_step),
                "bga_seq_player_turns": snap.metrics.bga_seq_player_turns,
                "bga_n2_pauses": snap.metrics.bga_n2_pauses,
                "gardien_activations_total": snap.metrics.gardien_activations_total,
                "gardien_active_turns_total": snap.metrics.gardien_active_turns_total,
                "trees_by_ray": [sum(row) for row in snap.arbres],
            }
            st.post_early_victory = True

        m_ops = 0
        for s in range(n):
            for d_i in (0, 1):
                if st.def_loc[s][d_i][0] == "FORET":
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    m_ops += 1
        if st.duel_pos is not None:
            st.duel_pos = None
            m_ops += 1
        if st.tambour is not None:
            st.tambour = None
            m_ops += 1
        if cfg.nb_animaux >= 1 and st.temoin_eveil_couche:
            m_ops += 1
        st.temoin_eveil_couche = False
        st.nid_eclos.clear()
        for ci in range(TRACK_LEN):
            if not st.col_flipped[ci]:
                st.col_flipped[ci] = True
                m_ops += 1
                break

        st.metrics.add_ops(5, m_ops)
        st.paravents_ouverts = False
        st.tour += 1
        if check_invariants:
            _check_invariants_e4(st)


@dataclass(slots=True)
class _StrikeEstE4:
    prob: float
    seuil: int
    severity: float
    col_1_6: int


def _landing_and_seuil_e4(
    obs: Etape4Obs, r: int, pos: int, col_1_6: int
) -> tuple[int, int]:
    tac = obs.active_col_tactic(col_1_6)
    dot = obs.cfg.dotation
    if tac == TAC_SUR_PLACE:
        return pos, dot[pos - 1] + 1
    if tac == TAC_DEVANT:
        nxt = obs.next_boisee_vers_coeur(r, pos)
        p_hit = nxt if nxt is not None else pos
        return p_hit, dot[p_hit - 1]
    assert tac == TAC_AU_LOIN
    p1 = obs.next_boisee_vers_coeur(r, pos)
    if p1 is None:
        p_hit = pos
    else:
        p2 = obs.next_boisee_vers_coeur(r, p1)
        p_hit = p2 if p2 is not None else p1
    return p_hit, max(1, dot[p_hit - 1] - 1)


def _breakthrough_severity_e4(
    obs: Etape4Obs, r: int, p_hit: int, mt: int, dr: int
) -> float:
    a = obs.arbres(r, p_hit)
    s = obs.souches(r, p_hit)
    patron_hit = obs.patron_ray == r
    is_dr = p_hit == dr

    if is_dr or patron_hit:
        trees_cost = float(a)
        stumps_cost = float(s)
        empties = True
    elif mt == MACHINE_ABATTEUSE:
        trees_cost = (1.0 + 0.65 * max(0, a - 1)) if a >= 1 else 0.0
        stumps_cost = 1.0 if (a == 0 and s >= 1) else 0.0
        empties = (a + s) <= 1
    else:
        trees_cost = 1.0 if a >= 1 else 0.0
        stumps_cost = float(s)
        empties = a <= 1

    sev = 2.25 * trees_cost + 0.55 * stumps_cost
    if is_dr:
        sev += 2.1
        if obs.next_boisee_vers_bordure(r, dr) is None:
            sev += 2.6
    if patron_hit:
        p_code = obs.cfg.peuples[r]
        act_tiles = sum(
            1
            for sl, tid in enumerate(obs.cfg.frontier_slots)
            if SYNERGY_META[tid][1] == p_code
            and obs.slot_status(sl) == LISIERE_CONSTRUCTED
        )
        sev += 2.7 + 2.2 * min(1, act_tiles)
    if empties and obs.nid(r, p_hit) > 0:
        sev += 2.8
    if obs.cfg.nb_animaux >= 1 and not obs.temoin_eveil_couche:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        sev += 0.55 + 0.65 * g_rep
    return sev


def _collect_board_threats_e4(
    obs: Etape4Obs,
) -> tuple[dict[tuple[int, int], list[_StrikeEstE4]], list[float]]:
    n = obs.cfg.n_players
    known_cols: dict[tuple[int, int], tuple[int, ...]] = {}
    n_hidden = 0
    for s in range(n):
        c, d1, d2 = obs.hand_of(s)
        if c == -1:
            n_hidden += 1
        elif c is not None and 1 <= c <= 12:
            rm, mt = unpack_machine_card(c)
            if d1 > 0 and d2 > 0 and d1 != d2:
                known_cols[(rm, mt)] = (d1, d2)
            elif d1 > 0:
                known_cols[(rm, mt)] = (d1,)

    pool_no_pat = max(
        1, obs.bag_count + n_hidden - (1 if obs.patron_ray is None else 0)
    )
    p_unk = min(1.0, n_hidden / float(pool_no_pat)) if n_hidden > 0 else 0.0

    cell_map: dict[tuple[int, int], list[_StrikeEstE4]] = {}
    col_pressure = [0.0] * (TRACK_LEN + 1)

    for r in range(n):
        if obs.is_ray_empty(r):
            continue
        dr = obs.dernier_rempart(r)
        if dr is None:
            continue
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, ret, alt, col_p, _box = obs.mach_pos_ret_alt_col_box(r, mt)
            if ret or alt:
                continue
            if col_p > 0:
                c_list: list[tuple[int, float]] = [(col_p, 1.0)]
            elif (r, mt) in known_cols:
                dt = known_cols[(r, mt)]
                c_list = (
                    [(dt[0], 1.0)] if len(dt) == 1 else [(dt[0], 0.52), (dt[1], 0.52)]
                )
            elif p_unk > 0.0:
                w6 = p_unk / float(TRACK_LEN)
                c_list = [(ci, w6) for ci in range(1, TRACK_LEN + 1)]
            else:
                c_list = []

            for col_c, prob in c_list:
                p_hit, seuil = _landing_and_seuil_e4(obs, r, pos, col_c)
                eff_p = prob * (0.14 if obs.piege(r, p_hit) else 1.0)
                sev = _breakthrough_severity_e4(obs, r, p_hit, mt, dr)
                cell_map.setdefault((r, p_hit), []).append(
                    _StrikeEstE4(prob=eff_p, seuil=seuil, severity=sev, col_1_6=col_c)
                )
                col_pressure[col_c] += eff_p * sev

    return cell_map, col_pressure


class RandomLegalEtape4Agent:
    """Agent légal déterministe (hasard uniforme) pour le plancher B0 et le fuzzer."""

    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False

    def __init__(self) -> None:
        self._salt: int = 0

    def _pick(self, obs: Etape4Obs, options: Sequence[Any]) -> Any:
        self._salt = (self._salt + 1) & 0xFFFF
        idx = rand_below(
            len(options),
            obs.cfg.exp_seed,
            obs.cfg.rep_id,
            SRC_BOT_TIEBREAK,
            obs.tour,
            obs.observer_seat,
            self._salt,
        )
        return options[idx]

    def choose_setup_trap(self, obs: Etape4Obs, cells: tuple[int, ...]) -> int:
        return int(self._pick(obs, cells))

    def choose_setup_alt(self, obs: Etape4Obs, mtypes: tuple[int, ...]) -> int:
        return int(self._pick(obs, mtypes))

    def choose_setup_essaim(
        self, obs: Etape4Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def seat_wave_priority(
        self, obs: Etape4Obs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: Etape4Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        if not legal:
            return ("PASSER_IMPASSE",)
        return self._pick(obs, legal)

    def choose_duel(
        self,
        obs: Etape4Obs,
        placed_target: tuple[Any, ...],
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = placed_target
        return self._pick(obs, options)

    def choose_tambour(self, obs: Etape4Obs, placed_target: tuple[Any, ...]) -> bool:
        _ = placed_target
        return bool(self._pick(obs, (False, True)))

    def choose_construction_order(
        self, obs: Etape4Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def choose_nid_parcel(
        self, obs: Etape4Obs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        return self._pick(obs, cells)

    def choose_gardien_etalon(
        self, obs: Etape4Obs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        return self._pick(obs, options)

    def choose_oiseau_die(
        self, obs: Etape4Obs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = card
        return int(self._pick(obs, dice))

    def choose_saboteur_target(
        self, obs: Etape4Obs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, targets)

    def choose_eclosion_cell(
        self, obs: Etape4Obs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        return self._pick(obs, cells)

    def choose_reve_etouffer(
        self, obs: Etape4Obs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = col_1_6
        return self._pick(obs, machines)

    def choose_patron_dismantle(
        self, obs: Etape4Obs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        return self._pick(obs, slots)

    def choose_accalmie(
        self, obs: Etape4Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        return self._pick(obs, options)


@dataclass
class AttentiveEtape4Agent:
    """Équipe attentive muette Étape 4 (gère multi-Rêves par colonne et ordre des familles)."""

    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salt: int = 0

    def _jitter(self, obs: Etape4Obs) -> float:
        self._salt = (self._salt + 1) & 0xFFFF
        val = rand_below(
            1000,
            obs.cfg.exp_seed,
            obs.cfg.rep_id,
            SRC_BOT_TIEBREAK,
            obs.tour,
            obs.observer_seat,
            self._salt,
        )
        return val * 1e-7

    def _p_prio_bonus(self, cfg: Etape4Config, p_code: str) -> float:
        return (6 - cfg.peuple_prio(p_code)) * 1e-5

    def choose_setup_trap(self, obs: Etape4Obs, cells: tuple[int, ...]) -> int:
        target_p = min(
            obs.cfg.p_max, max(obs.cfg.start_bull_pos, obs.cfg.start_abat_pos) + 1
        )
        best_p = cells[0]
        best_sc = -1e9
        for p in cells:
            sc = -abs(p - target_p) * 1.5 + (0.4 if p > 1 else 0.0)
            if sc > best_sc:
                best_sc = sc
                best_p = p
        return best_p

    def choose_setup_alt(self, obs: Etape4Obs, mtypes: tuple[int, ...]) -> int:
        if (
            MACHINE_ABATTEUSE in mtypes
            and obs.cfg.start_abat_pos >= obs.cfg.start_bull_pos
        ):
            return MACHINE_ABATTEUSE
        return mtypes[-1]

    def choose_setup_essaim(
        self, obs: Etape4Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        p_a = min(obs.cfg.p_max, obs.cfg.start_abat_pos + 1)
        p_b = min(obs.cfg.p_max, obs.cfg.start_bull_pos + 1)
        best_pair = pairs[0]
        best_sc = -1e9
        for p1, p2 in pairs:
            d1 = abs(p1 - p_b) + abs(p2 - p_a)
            d2 = abs(p1 - p_a) + abs(p2 - p_b)
            sc = -min(d1, d2) + (0.6 if p1 != p2 else 0.0)
            if sc > best_sc:
                best_sc = sc
                best_pair = (p1, p2)
        return best_pair

    def _score_forest_cell(
        self,
        obs: Etape4Obs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEstE4]],
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        peuple = obs.cfg.peuples[obs.observer_seat]
        can_duel = peuple == "M" and obs.duel_pos is None
        b_duel_here = 1 if obs.duel_pos == (r, p) else 0
        defs_here = obs.defenders_on_cell_count(r, p)
        ins_here = obs.insectes(r, p)
        cur_force = defs_here + b_duel_here + ins_here
        bring = 2 if can_duel else 1

        strikes = cell_map.get((r, p), [])
        base_idle = 0.35 + (0.25 if obs.tour <= 5 else 0.15)
        if not strikes:
            return (
                base_idle + 0.05 * p + self._p_prio_bonus(obs.cfg, obs.cfg.peuples[r])
            )

        parade_g_bonus = obs.active_gardiens_count() * (
            0.45 if obs.cfg.etalon else 0.15
        )
        gain = 0.0
        for st_e in strikes:
            val = st_e.severity + parade_g_bonus
            if cur_force >= st_e.seuil:
                gain += st_e.prob * (
                    0.85 if (defs_here + b_duel_here < st_e.seuil) else 0.12
                )
            elif cur_force + bring >= st_e.seuil:
                gain += st_e.prob * val
            elif (is_wave1 or other_pawns_in_main >= 1) and (
                cur_force + bring + 1 >= st_e.seuil
            ):
                gain += 0.56 * st_e.prob * val
            else:
                gain -= 0.25 * st_e.prob

        return max(0.05, gain) + self._p_prio_bonus(obs.cfg, obs.cfg.peuples[r])

    def _can_prudently_open_frontier(
        self,
        obs: Etape4Obs,
        sl: int,
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
        open_half_frontiers: int,
        urgent_ray_fire: float,
    ) -> bool:
        if not is_wave1:
            if other_pawns_in_main <= 0:
                return False
            if obs.cfg.n_players == 3 and not obs.paravents_ouverts:
                return False
            return other_pawns_in_main >= 2 and open_half_frontiers == 0

        if obs.cfg.n_players == 3:
            if open_half_frontiers >= 1:
                return False
            sabs = obs.public_saboteurs_in_cycle_count()
            if sabs >= 2 or (sabs >= 1 and urgent_ray_fire >= 5.2):
                return False
            r0, r1 = obs.cfg.frontier_rays(sl)
            partners = {r0, r1}
            so = obs.cfg.seat_of("O")
            if so is not None:
                partners.add(so)
            partners.discard(obs.observer_seat)
            return any(
                obs.def_public_loc(sp, di)[0] == "MAIN"
                for sp in partners
                for di in (0, 1)
            )
        return True

    def _score_frontier_slot(
        self,
        obs: Etape4Obs,
        sl: int,
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
        open_half_frontiers: int,
        urgent_ray_fire: float,
    ) -> float:
        defs_f = obs.defenders_on_frontier(sl)
        tid = obs.cfg.frontier_slots[sl]
        fam, gov, _num = SYNERGY_META[tid]
        motif = TILE_REPOUSSE_SPEC[tid][0]
        motif_b = 0.15 if motif == "[1+1]" else 0.1

        if fam == FAMILLE_CROISSANCE:
            fam_v = (4.6 if obs.cfg.etalon else 3.9) if obs.tour <= 4 else 2.6
        elif fam == FAMILLE_GARDIEN:
            trig = v9_gardien_trigger_of_tile(tid)
            free_c = max(0, 2 - len(obs.gardiens_on_trig(trig)))
            fam_v = (4.3 if obs.cfg.etalon else 3.35) + 0.15 * free_c
            if not obs.temoin_eveil_couche:
                fam_v += 0.45
        else:
            fam_v = 4.15 if obs.cfg.etalon else 3.55
            if obs.cfg.has_humains:
                fam_v += 0.45
            if obs.cfg.has_entites:
                fam_v += 0.35

        early_b = 0.55 if obs.tour <= 3 else (0.15 if obs.tour <= 5 else -0.6)
        if len(defs_f) == 1:
            distinct_b = 0.75 if defs_f[0][0] != obs.observer_seat else 0.15
            return (
                2.1
                + fam_v
                + early_b
                + distinct_b
                + motif_b
                + self._p_prio_bonus(obs.cfg, gov)
            )

        if not self._can_prudently_open_frontier(
            obs,
            sl,
            is_wave1=is_wave1,
            other_pawns_in_main=other_pawns_in_main,
            open_half_frontiers=open_half_frontiers,
            urgent_ray_fire=urgent_ray_fire,
        ):
            return -5.0

        envol_b = (
            0.35
            if (
                is_wave1
                and obs.cfg.peuples[obs.observer_seat] == "O"
                and sl
                not in own_frontier_slots_e4(obs.observer_seat, obs.cfg.n_players)
            )
            else 0.0
        )
        return (
            fam_v
            + early_b
            + envol_b
            + motif_b
            - 0.35 * open_half_frontiers
            + self._p_prio_bonus(obs.cfg, gov)
        )

    def _score_reve_tile(
        self,
        obs: Etape4Obs,
        r_num: int,
        eff_press: float,
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        col_c = obs.reve_col(r_num)
        if col_c is None:
            return -10.0
        defs_r = obs.defenders_on_reve_tile(r_num)
        gov = SYNERGY_META[f"R{r_num}"][1]
        peuple = obs.cfg.peuples[obs.observer_seat]
        tamb_b = 0.85 if (peuple == "H" and obs.tambour is None) else 0.0
        steps_1p = 1 + (1 if obs.cfg.etalon else 0) + (1 if tamb_b > 0 else 0)
        roots_soon = 1.35 if col_c <= steps_1p else (7 - col_c) * 0.22

        if len(defs_r) == 0:
            etouf_pot = (
                0.42 * eff_press
                if (eff_press >= 2.2 and (is_wave1 or other_pawns_in_main >= 1))
                else 0.0
            )
            return (
                2.65
                + roots_soon
                + tamb_b
                + etouf_pot
                + self._p_prio_bonus(obs.cfg, gov)
            )

        distinct_b = 0.65 if defs_r[0][0] != obs.observer_seat else 0.1
        ent_b = (
            1.15
            if (
                obs.cfg.has_entites
                and obs.alt_reserve > 0
                and ("E" in (peuple, obs.cfg.peuples[defs_r[0][0]]))
            )
            else 0.0
        )
        if eff_press >= 1.2:
            return (
                2.4
                + 0.92 * eff_press
                + ent_b
                + tamb_b
                + distinct_b
                + self._p_prio_bonus(obs.cfg, gov)
            )
        return 1.1 + tamb_b + distinct_b + self._p_prio_bonus(obs.cfg, gov)

    def _effective_col_pressure(
        self,
        obs: Etape4Obs,
        col_c: int,
        r_num: int,
        cell_map: dict[tuple[int, int], list[_StrikeEstE4]],
        col_pressure: list[float],
    ) -> float:
        already_stif = sum(
            1
            for rn in obs.reves_at(col_c)
            if rn != r_num and len(obs.defenders_on_reve_tile(rn)) >= 2
        )
        if already_stif <= 0:
            return col_pressure[col_c]
        s_vals = sorted(
            (
                st_e.prob * st_e.severity
                for lst in cell_map.values()
                for st_e in lst
                if st_e.col_1_6 == col_c
            ),
            reverse=True,
        )
        return sum(s_vals[already_stif:])

    def _evaluate_wave_options(
        self, obs: Etape4Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        if not legal:
            return (("PASSER_IMPASSE",), -9.0, False)
        cell_map, col_pressure = _collect_board_threats_e4(obs)
        seat = obs.observer_seat
        n = obs.cfg.n_players
        other_main = sum(
            1
            for s in range(n)
            if s != seat
            for di in (0, 1)
            if obs.def_public_loc(s, di)[0] == "MAIN"
        )
        half_front = sum(
            1 for sl in range(2 * n) if len(obs.defenders_on_frontier(sl)) == 1
        )
        own_ray_fire = sum(
            st_e.prob * st_e.severity
            for (ry, _p), lst in cell_map.items()
            if ry == seat
            for st_e in lst
        )

        best_t = legal[0]
        best_sc = -1e9
        completes_pair = False
        for tgt in legal:
            kind = tgt[0]
            is_comp = False
            if kind == "FORET":
                sc = self._score_forest_cell(
                    obs,
                    int(tgt[1]),
                    int(tgt[2]),
                    cell_map,
                    is_wave1=is_wave1,
                    other_pawns_in_main=other_main,
                )
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                is_comp = len(obs.defenders_on_frontier(sl)) == 1
                sc = self._score_frontier_slot(
                    obs,
                    sl,
                    is_wave1=is_wave1,
                    other_pawns_in_main=other_main,
                    open_half_frontiers=half_front,
                    urgent_ray_fire=own_ray_fire,
                )
            elif kind == "REVE":
                r_num = int(tgt[1])
                is_comp = len(obs.defenders_on_reve_tile(r_num)) == 1
                col_c = obs.reve_col(r_num)
                eff_p = (
                    self._effective_col_pressure(
                        obs, col_c, r_num, cell_map, col_pressure
                    )
                    if col_c is not None
                    else 0.0
                )
                sc = self._score_reve_tile(
                    obs,
                    r_num,
                    eff_p,
                    is_wave1=is_wave1,
                    other_pawns_in_main=other_main,
                )
            else:
                sc = -9.0
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc = sc
                best_t = tgt
                completes_pair = is_comp
        return best_t, best_sc, completes_pair

    def seat_wave_priority(
        self, obs: Etape4Obs, *, is_wave1: bool
    ) -> tuple[int, float]:
        seat = obs.observer_seat
        c, _d1, _d2 = obs.hand_of(seat)
        has_direct_info = False
        if c is not None and 1 <= c <= 12:
            rm, _mt = unpack_machine_card(c)
            if not is_wave1 or rm == seat:
                has_direct_info = True
        elif c is not None and is_saboteur_card(c):
            has_direct_info = True

        n = obs.cfg.n_players
        probe_leg: list[tuple[Any, ...]] = [
            ("FORET", seat, p)
            for p in range(1, obs.cfg.p_max + 1)
            if obs.est_boisee(seat, p)
        ]
        slots = range(2 * n) if not is_wave1 else own_frontier_slots_e4(seat, n)
        for sl in slots:
            if obs.slot_status(sl) == 0 and len(obs.defenders_on_frontier(sl)) < 2:
                probe_leg.append(("FRONTIERE", sl))
        if not probe_leg:
            return (3, 0.1)

        best_t, best_sc, completes = self._evaluate_wave_options(
            obs, tuple(probe_leg), is_wave1=is_wave1
        )
        if completes:
            return (2, max(0.1, best_sc))
        if has_direct_info or (best_t[0] == "FRONTIERE" and best_sc >= 3.8):
            return (1, max(0.1, best_sc))
        if best_sc >= 4.2:
            return (2, best_sc)
        return (3, max(0.05, best_sc))

    def choose_wave_target(
        self, obs: Etape4Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        best_t, _sc, _comp = self._evaluate_wave_options(obs, legal, is_wave1=is_wave1)
        return best_t

    def choose_duel(
        self,
        obs: Etape4Obs,
        placed_target: tuple[Any, ...],
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = placed_target
        cell_map, _cp = _collect_board_threats_e4(obs)
        has_pawn_in_main = any(
            obs.def_public_loc(obs.observer_seat, di)[0] == "MAIN" for di in (0, 1)
        )
        best_opt = options[0]
        best_sc = 0.9 if has_pawn_in_main else 0.05
        for opt in options:
            if opt[0] != "POSER_DUEL":
                continue
            r, p = int(opt[1]), int(opt[2])
            strikes = cell_map.get((r, p), [])
            cur_f = obs.defenders_on_cell_count(r, p) + obs.insectes(r, p)
            sc = 0.0
            for st_e in strikes:
                if cur_f < st_e.seuil <= cur_f + 1:
                    sc += st_e.prob * (st_e.severity + 0.6)
                elif cur_f < st_e.seuil:
                    sc += 0.35 * st_e.prob * st_e.severity
            if sc > best_sc:
                best_sc = sc
                best_opt = opt
        return best_opt

    def choose_tambour(self, obs: Etape4Obs, placed_target: tuple[Any, ...]) -> bool:
        if placed_target[0] == "REVE":
            return True
        if placed_target[0] == "FRONTIERE":
            sl = int(placed_target[1])
            return len(obs.defenders_on_frontier(sl)) >= 2 or obs.cfg.n_players >= 4
        return False

    def choose_construction_order(
        self, obs: Etape4Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        s0, s1 = pairs[0]
        t0, t1 = obs.cfg.frontier_slots[s0], obs.cfg.frontier_slots[s1]
        f0, f1 = SYNERGY_META[t0][0], SYNERGY_META[t1][0]
        if f1 == FAMILLE_GARDIEN and f0 != FAMILLE_GARDIEN:
            return pairs[1]
        if (
            f0 == FAMILLE_GARDIEN
            and f1 == FAMILLE_GARDIEN
            and v9_gardien_trigger_of_tile(t1) == V9_TRIG_ENTRAIDE
            and v9_gardien_trigger_of_tile(t0) != V9_TRIG_ENTRAIDE
        ):
            return pairs[1]
        return pairs[0]

    def choose_nid_parcel(
        self, obs: Etape4Obs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        cell_map, _cp = _collect_board_threats_e4(obs)
        best_c = cells[0]
        best_sc = -1e9
        for r, p in cells:
            dr = obs.dernier_rempart(r)
            vital = obs.arbres(r, p) + obs.souches(r, p)
            risk = sum(st_e.prob * st_e.severity for st_e in cell_map.get((r, p), []))
            dr_pen = -1.8 if p == dr else 0.0
            sc = (
                1.2 * vital
                - 0.9 * risk
                + dr_pen
                + self._p_prio_bonus(obs.cfg, obs.cfg.peuples[r])
            )
            if sc > best_sc:
                best_sc = sc
                best_c = (r, p)
        return best_c

    def choose_gardien_etalon(
        self, obs: Etape4Obs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        best_opt = options[0]
        best_sc = 0.0
        for opt in options:
            if opt[0] != "RECULER":
                continue
            rm, mt = int(opt[1]), int(opt[2])
            pos, _ret, _alt, col_m, _box = obs.mach_pos_ret_alt_col_box(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            sc = 1.5 + 0.8 * pos + (1.2 if pos == dr else 0.0)
            if mt == MACHINE_ABATTEUSE:
                sc += 0.45
            if obs.patron_ray == rm:
                sc += 1.1
            if col_m > 0 and obs.piege(rm, pos):
                sc -= 2.5
            sc += self._p_prio_bonus(obs.cfg, obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc = sc
                best_opt = opt
        return best_opt

    def choose_oiseau_die(
        self, obs: Etape4Obs, card: int, dice: tuple[int, int]
    ) -> int:
        rm, mt = unpack_machine_card(card)
        pos, ret, alt, _cp, _bx = obs.mach_pos_ret_alt_col_box(rm, mt)
        if ret or alt:
            return dice[0]
        dr = obs.dernier_rempart(rm) or obs.cfg.p_max
        best_d = dice[0]
        best_safety = -1e9
        for d in dice:
            has_stifle = any(
                len(obs.defenders_on_reve_tile(rn)) >= 2 for rn in obs.reves_at(d)
            )
            if has_stifle:
                safety = 15.0 + (2.0 if obs.cfg.has_entites else 0.0)
            else:
                p_hit, seuil = _landing_and_seuil_e4(obs, rm, pos, d)
                if obs.piege(rm, p_hit):
                    safety = 11.0
                else:
                    b_duel = 1 if obs.duel_pos == (rm, p_hit) else 0
                    defs = obs.defenders_on_cell_count(rm, p_hit) + b_duel
                    ins = obs.insectes(rm, p_hit)
                    if defs + ins >= seuil:
                        safety = 8.0 - 0.7 * max(0, seuil - defs)
                    else:
                        safety = -_breakthrough_severity_e4(obs, rm, p_hit, mt, dr)
            if safety > best_safety:
                best_safety = safety
                best_d = d
        return best_d

    def choose_saboteur_target(
        self, obs: Etape4Obs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        best_t = targets[0]
        best_sc = -1e9
        for rm, mt in targets:
            pos, _ret, _alt, _cp, _bx = obs.mach_pos_ret_alt_col_box(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            sc = (
                1.0 * pos
                + (1.5 if pos == dr else 0.0)
                + (1.2 if obs.patron_ray == rm else 0.0)
                + (0.5 if mt == MACHINE_ABATTEUSE else 0.0)
                + self._p_prio_bonus(obs.cfg, obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc = sc
                best_t = (rm, mt)
        return best_t

    def choose_eclosion_cell(
        self, obs: Etape4Obs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        best_c = cells[0]
        best_sc = -1e9
        for r, p in cells:
            ins = obs.insectes(r, p)
            mach_near = 0.0
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, ret, alt, col_m, _bx = obs.mach_pos_ret_alt_col_box(r, mt)
                if ret or alt:
                    continue
                if col_m > 0:
                    p_hit, _s = _landing_and_seuil_e4(obs, r, pos, col_m)
                    if p_hit == p:
                        mach_near += 3.5
                elif pos in (p, p - 1):
                    mach_near += 1.6
            sc = mach_near + 0.35 * p - 1.1 * ins
            if sc > best_sc:
                best_sc = sc
                best_c = (r, p)
        return best_c

    def choose_reve_etouffer(
        self, obs: Etape4Obs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        best_m = machines[0]
        best_sc = -1e9
        for rm, mt in machines:
            pos, _ret, alt, _cp, _bx = obs.mach_pos_ret_alt_col_box(rm, mt)
            if alt:
                sc = 0.1
            else:
                dr = obs.dernier_rempart(rm) or obs.cfg.p_max
                p_hit, seuil = _landing_and_seuil_e4(obs, rm, pos, col_1_6)
                b_duel = 1 if obs.duel_pos == (rm, p_hit) else 0
                force = (
                    obs.defenders_on_cell_count(rm, p_hit)
                    + b_duel
                    + obs.insectes(rm, p_hit)
                )
                sev = _breakthrough_severity_e4(obs, rm, p_hit, mt, dr)
                sc = (
                    (0.3 * sev)
                    if (obs.piege(rm, p_hit) or force >= seuil)
                    else (2.0 + sev)
                )
            sc += self._p_prio_bonus(obs.cfg, obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc = sc
                best_m = (rm, mt)
        return best_m

    def choose_patron_dismantle(
        self, obs: Etape4Obs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        best_sl = slots[0]
        best_keep_loss = 1e9
        for sl in slots:
            tid = obs.cfg.frontier_slots[sl]
            fam, _gov, num = SYNERGY_META[tid]
            if fam == FAMILLE_REVE:
                col_r = obs.reve_col(num) or 6
                loss = float(7 - col_r) * 1.4
            elif fam == FAMILLE_CROISSANCE:
                loss = 4.5 if obs.essaim_reserve > 0 else 2.2
            else:
                loss = 3.6 if obs.cfg.etalon else 2.0
            if loss < best_keep_loss:
                best_keep_loss = loss
                best_sl = sl
        return best_sl

    def choose_accalmie(
        self, obs: Etape4Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        active_g = obs.active_gardiens_count()
        best_opt = options[0]
        best_sc = 0.25
        for opt in options:
            act = opt[0]
            sc = 0.0
            if act == "PASSER":
                sc = 0.25
            elif act == "ENRACINER_GARDIEN":
                wins_eveil = (
                    not obs.post_early_victory
                    and obs.cfg.nb_animaux >= 1
                    and not obs.temoin_eveil_couche
                    and (g_rep + 1) >= (obs.cfg.nb_animaux + 1)
                )
                if wins_eveil:
                    sc = 50.0
                elif not obs.cfg.etalon or obs.tour >= 5:
                    sc = 5.5
                elif obs.tour == 4 or active_g >= 2:
                    sc = 3.8
                else:
                    sc = 1.6 if not obs.temoin_eveil_couche else 0.1
            elif act == "ENRACINER_NID":
                if obs.tour >= 6 or obs.essaim_reserve == 0:
                    sc = 5.2
                elif obs.tour == 5 and obs.essaim_reserve <= 1:
                    sc = 3.5
                else:
                    sc = 0.1
            elif act == "POSER_PIEGE_R":
                ra, pa = int(opt[1]), int(opt[2])
                ahead = 0.0
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    pos, ret, _alt, _cp, _bx = obs.mach_pos_ret_alt_col_box(ra, mt)
                    if not ret and pos < pa:
                        ahead += (
                            2.2 if obs.next_boisee_vers_coeur(ra, pos) == pa else 1.1
                        )
                sc = 1.6 + ahead + self._p_prio_bonus(obs.cfg, obs.cfg.peuples[ra])
            elif act == "DEPLACER_PIEGE_R":
                sr, sp, dr_r, dp = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
                old_use = sum(
                    1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_pos_ret_alt_col_box(sr, mt)[1]
                    and obs.mach_pos_ret_alt_col_box(sr, mt)[0] < sp
                )
                new_use = sum(
                    2
                    if obs.next_boisee_vers_coeur(
                        dr_r, obs.mach_pos_ret_alt_col_box(dr_r, mt)[0]
                    )
                    == dp
                    else 1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_pos_ret_alt_col_box(dr_r, mt)[1]
                    and obs.mach_pos_ret_alt_col_box(dr_r, mt)[0] < dp
                )
                sc = (1.5 + 1.1 * new_use) if (old_use == 0 and new_use >= 1) else -1.0
            elif act == "INFILTRER_SABOTAGE":
                sabs = obs.public_saboteurs_in_cycle_count()
                cap = 1 if obs.cfg.n_players == 3 else (obs.cfg.n_players // 2)
                own_trees = sum(
                    obs.arbres(obs.observer_seat, p)
                    for p in range(1, obs.cfg.p_max + 1)
                )
                if obs.tour <= 4 and sabs < cap and own_trees >= 4:
                    sc = 2.6 - 0.3 * sabs
                elif (
                    obs.tour == 5
                    and sabs == 0
                    and obs.bag_count <= obs.cfg.n_players + 1
                    and own_trees >= 5
                ):
                    sc = 1.9
                else:
                    sc = -0.5

            if sc > best_sc:
                best_sc = sc
                best_opt = opt
        return best_opt


@dataclass
class MyopicEtape4Agent(AttentiveEtape4Agent):
    """Équipe débutante réactive sans anticipation ni construction."""

    def seat_wave_priority(
        self, obs: Etape4Obs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: Etape4Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        if not legal:
            return ("PASSER_IMPASSE",)
        best_t = legal[0]
        best_sc = -1e9
        for tgt in legal:
            kind = tgt[0]
            if kind == "FORET":
                r, p = int(tgt[1]), int(tgt[2])
                m_here = sum(
                    1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_pos_ret_alt_col_box(r, mt)[1]
                    and obs.mach_pos_ret_alt_col_box(r, mt)[0] == p
                )
                defs = obs.defenders_on_cell_count(r, p) + obs.insectes(r, p)
                need = obs.cfg.dotation[p - 1]
                sc = (3.4 if (m_here > 0 and defs < need) else 0.4) + 0.12 * p
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                defs_f = len(obs.defenders_on_frontier(sl))
                sc = 3.1 if defs_f == 1 else (1.9 if obs.tour <= 2 else 0.7)
            elif kind == "REVE":
                r_num = int(tgt[1])
                sc = 2.6 if len(obs.defenders_on_reve_tile(r_num)) == 0 else 1.2
            else:
                sc = -5.0
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc = sc
                best_t = tgt
        return best_t

    def choose_oiseau_die(
        self, obs: Etape4Obs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = (obs, card)
        return dice[0]

    def choose_accalmie(
        self, obs: Etape4Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        if obs.tour >= 5:
            for opt in options:
                if opt[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                    return opt
        for opt in options:
            if opt[0] == "POSER_PIEGE_R":
                return opt
        return options[0]


@dataclass
class DoctrineEtape4Agent(AttentiveEtape4Agent):
    """Doctrines stratégiques S1..S6 pour l'audit de pluralité et d'anti-hégémonie."""

    doctrine: str = "S0_EQUILIBRE"

    def _score_forest_cell(
        self,
        obs: Etape4Obs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEstE4]],
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        base = super()._score_forest_cell(
            obs,
            r,
            p,
            cell_map,
            is_wave1=is_wave1,
            other_pawns_in_main=other_pawns_in_main,
        )
        if self.doctrine == "S1_FORET_PURE":
            return base + 1.5
        if (
            self.doctrine == "S2_RUSH_EVEIL"
            and not obs.temoin_eveil_couche
            and (r, p) in cell_map
        ):
            return base + 2.2
        return base

    def _score_frontier_slot(
        self,
        obs: Etape4Obs,
        sl: int,
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
        open_half_frontiers: int,
        urgent_ray_fire: float,
    ) -> float:
        if self.doctrine == "S1_FORET_PURE":
            return -15.0
        base = super()._score_frontier_slot(
            obs,
            sl,
            is_wave1=is_wave1,
            other_pawns_in_main=other_pawns_in_main,
            open_half_frontiers=open_half_frontiers,
            urgent_ray_fire=urgent_ray_fire,
        )
        if base < -2.0:
            return base
        fam = SYNERGY_META[obs.cfg.frontier_slots[sl]][0]
        if self.doctrine == "S2_RUSH_EVEIL":
            return base + (3.4 if fam == FAMILLE_GARDIEN else -0.9)
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return base + (3.6 if fam == FAMILLE_REVE else -0.8)
        if self.doctrine == "S4_CROISSANCE_ESSAIM":
            return base + (3.8 if fam == FAMILLE_CROISSANCE else -0.6)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and fam == FAMILLE_REVE:
            return base + 1.6
        return base

    def _score_reve_tile(
        self,
        obs: Etape4Obs,
        r_num: int,
        eff_press: float,
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        base = super()._score_reve_tile(
            obs,
            r_num,
            eff_press,
            is_wave1=is_wave1,
            other_pawns_in_main=other_pawns_in_main,
        )
        if base < -5.0:
            return base
        if self.doctrine == "S1_FORET_PURE":
            return -12.0
        n_defs = len(obs.defenders_on_reve_tile(r_num))
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return (base + 3.2) if n_defs == 0 else (base - 2.4)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and n_defs == 1:
            return base + 2.8
        return base

    def choose_tambour(self, obs: Etape4Obs, placed_target: tuple[Any, ...]) -> bool:
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return True
        return super().choose_tambour(obs, placed_target)

    def choose_accalmie(
        self, obs: Etape4Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        if self.doctrine == "S5_SABOTAGE_INTENSIF" and obs.tour <= 5:
            for opt in options:
                if opt[0] == "INFILTRER_SABOTAGE":
                    return opt
        if self.doctrine == "S2_RUSH_EVEIL" and (
            not obs.temoin_eveil_couche or obs.tour >= 4
        ):
            for opt in options:
                if opt[0] == "ENRACINER_GARDIEN":
                    return opt
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT":
            best_trap: tuple[Any, ...] | None = None
            best_sc = 1.2
            for opt in options:
                if opt[0] == "POSER_PIEGE_R":
                    sc = 2.0 + 0.5 * int(opt[2])
                    if sc > best_sc:
                        best_sc = sc
                        best_trap = opt
                elif opt[0] == "DEPLACER_PIEGE_R":
                    dr_r, dp = int(opt[3]), int(opt[4])
                    ahead = sum(
                        1
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                        if not obs.mach_pos_ret_alt_col_box(dr_r, mt)[1]
                        and obs.mach_pos_ret_alt_col_box(dr_r, mt)[0] < dp
                    )
                    if ahead >= 1 and (2.2 + ahead) > best_sc:
                        best_sc = 2.2 + ahead
                        best_trap = opt
            if best_trap is not None:
                return best_trap
        return super().choose_accalmie(obs, options)


def reconstruct_belief_state_e4(obs: Etape4Obs, sample_salt: int) -> Etape4State:
    """Reconstruit un état Etape4State honnête depuis les seules méthodes publiques d'Etape4Obs."""
    cfg = obs.cfg
    n = cfg.n_players
    sim = Etape4State(cfg)
    sim.tour = obs.tour
    sim.etape = obs.etape
    sim.setup_done = True
    sim.paravents_ouverts = obs.paravents_ouverts
    sim.post_early_victory = obs.post_early_victory
    sim.patron_ray = obs.patron_ray
    sim.duel_pos = obs.duel_pos
    sim.tambour = obs.tambour
    sim.temoin_eveil_couche = obs.temoin_eveil_couche
    sim.r_trap_reserve = obs.r_trap_reserve
    sim.alt_reserve = obs.alt_reserve
    sim.essaim_reserve = obs.essaim_reserve

    for ti in range(3):
        sim.gardiens_by_trig[ti] = list(obs.gardiens_on_trig(ti + 1))
    for ci in range(TRACK_LEN):
        sim.col_flipped[ci] = obs.col_flipped(ci + 1)
        sim.reves_by_col[ci] = list(obs.reves_at(ci + 1))
    for sl in range(2 * n):
        sim.slot_status[sl] = obs.slot_status(sl)

    for r in range(n):
        for p in range(1, cfg.p_max + 1):
            sim.arbres[r][p - 1] = obs.arbres(r, p)
            sim.souches[r][p - 1] = obs.souches(r, p)
            sim.insectes[r][p - 1] = obs.insectes(r, p)
            sim.pieges[r][p - 1] = obs.piege(r, p)
            m_num = obs.nid(r, p)
            sim.nids[r][p - 1] = m_num
            if m_num > 0 and obs.etape >= 5:
                sim.nid_eclos.add(m_num)

    accounted_machines: set[int] = set()
    bag_only_cards: list[int] = []
    for r in range(n):
        ray_empty = obs.is_ray_empty(r)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, ret, alt, col_p, box = obs.mach_pos_ret_alt_col_box(r, mt)
            sim.mach_pos[r][mt] = pos
            sim.mach_retired[r][mt] = ret
            sim.mach_alt[r][mt] = alt
            sim.mach_col[r][mt] = col_p
            sim.mach_boxed[r][mt] = box
            mc = machine_card_code(r, mt)
            if col_p > 0 or box:
                accounted_machines.add(mc)
            elif ray_empty:
                accounted_machines.add(mc)
                bag_only_cards.append(mc)

    sab_cycle_pawns: list[tuple[int, int]] = []
    for s in range(n):
        for di in (0, 1):
            loc = obs.def_public_loc(s, di)
            if loc[0] == "SAC_CYCLE":
                sab_cycle_pawns.append((s, di))
                sim.def_loc[s][di] = ("SAC", 0, 0)
            else:
                sim.def_loc[s][di] = loc

    accounted_sabs: set[int] = set()
    hidden_seats: list[int] = []
    for s in range(n):
        c_h, d1_h, d2_h = obs.hand_of(s)
        if c_h == -1:
            hidden_seats.append(s)
            sim.hand_card[s] = CARD_NONE
            sim.hand_d1[s] = 0
            sim.hand_d2[s] = 0
        else:
            c_val = CARD_NONE if c_h is None else c_h
            sim.hand_card[s] = c_val
            sim.hand_d1[s] = d1_h
            sim.hand_d2[s] = d2_h
            if 1 <= c_val <= 12:
                accounted_machines.add(c_val)
            elif is_saboteur_card(c_val):
                accounted_sabs.add(c_val)
                os_i, od_i = unpack_saboteur_card(c_val)
                sim.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)

    hand_unseen: list[int] = [
        machine_card_code(r, mt)
        for r in range(n)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if machine_card_code(r, mt) not in accounted_machines
    ]
    for os_i, od_i in sab_cycle_pawns:
        sc_code = saboteur_card_code(os_i, od_i)
        if sc_code not in accounted_sabs:
            hand_unseen.append(sc_code)

    seed_b = cfg.exp_seed ^ (0x5A170 + obs.observer_seat * 97)
    shuf_unseen = shuffle_deterministic(
        hand_unseen, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 80 + sample_salt
    )
    for idx_h, s_h in enumerate(hidden_seats):
        dealt = shuf_unseen[idx_h]
        sim.hand_card[s_h] = dealt
        if is_saboteur_card(dealt):
            os_i, od_i = unpack_saboteur_card(dealt)
            sim.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
            sim.hand_d1[s_h] = 0
            sim.hand_d2[s_h] = 0
        else:
            p_code = cfg.peuples[s_h]
            p_id = PEUPLE_TO_ID[p_code]
            sim.hand_d1[s_h] = roll_d6(
                seed_b, cfg.rep_id, SRC_DICE, obs.tour, p_id, 20 + sample_salt * 2
            )
            sim.hand_d2[s_h] = (
                roll_d6(
                    seed_b, cfg.rep_id, SRC_DICE, obs.tour, p_id, 21 + sample_salt * 2
                )
                if p_code == "O"
                else 0
            )

    rem_bag = list(shuf_unseen[len(hidden_seats) :]) + bag_only_cards
    if obs.patron_ray is None:
        rem_bag.append(CARD_PATRON)
    sim.bag = shuffle_deterministic(
        rem_bag, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 140 + sample_salt
    )
    return sim


def evaluate_post_turn_state_e4(st: Etape4State) -> float:
    cfg = st.cfg
    g_rep, r_rep, _n_rep = st.count_rooted_by_family()
    som_ok = cfg.nb_oniriques >= 1 and r_rep >= cfg.nb_oniriques + 1
    ev_ok = (
        cfg.nb_animaux >= 1
        and g_rep >= cfg.nb_animaux + 1
        and not st.temoin_eveil_couche
    )
    if som_ok or ev_ok or st.tour >= 7 or all(st.col_flipped):
        snap = st.clone()
        go = apply_final_repousse_e4(snap)
        early_b = (2.4 * (7 - st.tour) + 2.5) if (som_ok or ev_ok) else 0.0
        return 100.0 * go.ratio_arbres + early_b

    quotas = [0] * cfg.n_players
    for sl, st_code in enumerate(st.slot_status):
        if st_code == LISIERE_ROOTED:
            motif = TILE_REPOUSSE_SPEC[cfg.frontier_slots[sl]][0]
            r_orig, r_vois = cfg.frontier_rays(sl)
            quotas[r_orig] += 2 if motif == "[2]" else 1
            if motif == "[1+1]":
                quotas[r_vois] += 1

    proj_rep = 0
    extra_stumps = 0
    for r in range(cfg.n_players):
        rem_q = quotas[r]
        for p in range(cfg.p_max, 0, -1):
            s_here = st.souches[r][p - 1]
            if s_here > 0:
                used = min(rem_q, s_here)
                proj_rep += used
                rem_q -= used
                extra_stumps += s_here - used

    rem_t = 7 - st.tour
    eff_pct = 100.0 * (st.total_arbres() + proj_rep) / float(cfg.total_init_trees)
    val = eff_pct - 2.15 * rem_t + 0.25 * extra_stumps

    act_g = st.active_gardiens_count()
    val += act_g * ((1.25 if cfg.etalon else 0.55) * rem_t + 1.1)

    act_nids = sum(
        1
        for r in range(cfg.n_players)
        for p_i in range(cfg.p_max)
        if st.nids[r][p_i] > 0
    )
    val += act_nids * (
        (1.35 if cfg.etalon else 0.9) * min(rem_t, st.essaim_reserve) + 1.1
    )

    for ci in range(TRACK_LEN):
        val += len(st.reves_by_col[ci]) * (1.05 * (6 - ci) + 0.6 * rem_t)

    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
        val += 2.3 * g_rep + 1.0 * act_g
    if cfg.nb_oniriques >= 1:
        val += 2.2 * r_rep + (3.2 if r_rep >= cfg.nb_oniriques else 0.0)

    val += 1.1 * sum(sum(row) for row in st.insectes)

    for r in range(cfg.n_players):
        if st.is_ray_empty(r):
            val -= 2.2
            continue
        dr = st.dernier_rempart(r) or cfg.p_max
        for p in range(1, cfg.p_max + 1):
            if st.pieges[r][p - 1]:
                ahead = any(
                    not st.mach_retired[r][mt] and st.mach_pos[r][mt] < p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                )
                val += 1.75 if ahead else 0.65
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.mach_retired[r][mt]:
                if st.mach_alt[r][mt]:
                    val += 1.7
                pos = st.mach_pos[r][mt]
                val += 0.55 * (dr - pos)
                if pos == dr:
                    val -= 1.05

    sabs_bag = sum(1 for c in st.bag if is_saboteur_card(c))
    val += 0.5 * min(rem_t, 3) * sabs_bag
    if cfg.n_players == 3 and sabs_bag >= 2:
        val -= 1.5
    return val


def simulate_turn_to_step5_e4(
    st: Etape4State, bot: Etape4Agent, *, currently_in_wave1: bool
) -> float:
    seats_ord = st.cfg.ordered_seats()
    if st.etape == 2:
        waves = (True, False) if currently_in_wave1 else (False,)
        for is_w1 in waves:
            if is_w1:
                rem = [
                    s
                    for s in seats_ord
                    if not any(
                        st.def_loc[s][i][0] in ("FORET", "FRONTIERE", "REVE")
                        for i in (0, 1)
                    )
                    and any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
                ]
            else:
                rem = [
                    s
                    for s in seats_ord
                    if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
                ]
            for s in rem:
                leg = list_legal_wave_targets_e4(st, s, is_wave1=is_w1)
                if leg:
                    tgt = bot.choose_wave_target(
                        make_obs_e4(st, s, bot), leg, is_wave1=is_w1
                    )
                    _place_wave_pawn_e4(
                        st, s, tgt, is_wave1=is_w1, agent=bot, track_metrics=False
                    )
        _run_step3_e4(st, bot, track_metrics=False)

    if st.etape <= 4:
        _run_step4_e4(st, bot, track_metrics=False)

    st.etape = 5
    if st.tour < 7 and not all(st.col_flipped):
        _run_accalmie_e4(st, bot, track_metrics=False)
    return evaluate_post_turn_state_e4(st)


@dataclass
class ExpertRolloutEtape4Agent(AttentiveEtape4Agent):
    """Excellente équipe (B3/B4) avec anticipation d'1 tour sans aucune fuite d'information."""

    n_samples: int = 2
    _roll_step: int = 0

    def _fast_partner_bot(self) -> AttentiveEtape4Agent:
        return AttentiveEtape4Agent(open_paravents=self.open_paravents)

    def choose_wave_target(
        self, obs: Etape4Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        if not legal:
            return ("PASSER_IMPASSE",)
        if len(legal) == 1:
            return legal[0]

        scored: list[tuple[float, tuple[Any, ...]]] = []
        for tgt in legal:
            _, sc_1, _ = self._evaluate_wave_options(obs, (tgt,), is_wave1=is_wave1)
            scored.append((sc_1, tgt))
        scored.sort(key=lambda it: it[0], reverse=True)

        top_prior = scored[0][0]
        cands = [tgt for sc_v, tgt in scored[:3] if (top_prior - sc_v) <= 3.0]
        if len(cands) <= 1:
            return scored[0][1]

        self._roll_step = (self._roll_step + 1) & 0x7FFF
        f_bot = self._fast_partner_bot()
        k_eff = 1 if self.open_paravents else self.n_samples
        totals = [0.0] * len(cands)
        for k_i in range(k_eff):
            base_sim = reconstruct_belief_state_e4(obs, self._roll_step * 4 + k_i)
            for c_idx, cand in enumerate(cands):
                sim_c = base_sim.clone()
                _place_wave_pawn_e4(
                    sim_c,
                    obs.observer_seat,
                    cand,
                    is_wave1=is_wave1,
                    agent=f_bot,
                    track_metrics=False,
                )
                totals[c_idx] += simulate_turn_to_step5_e4(
                    sim_c, f_bot, currently_in_wave1=is_wave1
                )

        best_idx = 0
        best_val = -1e9
        prior_map = {tgt: sc_v for sc_v, tgt in scored[:3]}
        for c_idx, cand in enumerate(cands):
            v = (totals[c_idx] / float(k_eff)) + 0.12 * prior_map[cand]
            if v > best_val:
                best_val = v
                best_idx = c_idx
        return cands[best_idx]

    def choose_oiseau_die(
        self, obs: Etape4Obs, card: int, dice: tuple[int, int]
    ) -> int:
        f_bot = self._fast_partner_bot()
        base_sim = reconstruct_belief_state_e4(obs, 501)
        best_d = dice[0]
        best_val = -1e9
        for d in dice:
            sim_d = base_sim.clone()
            sim_d.hand_card[obs.observer_seat] = card
            sim_d.hand_d1[obs.observer_seat] = d
            sim_d.hand_d2[obs.observer_seat] = 0
            v = simulate_turn_to_step5_e4(sim_d, f_bot, currently_in_wave1=False)
            if v > best_val:
                best_val = v
                best_d = d
        return best_d


def make_etape4_agent(bot_kind: str) -> Etape4Agent:
    if bot_kind == "B0_HASARD":
        return RandomLegalEtape4Agent()
    if bot_kind == "B1_MYOPE":
        return MyopicEtape4Agent()
    if bot_kind == "B2_BONNE_MUET":
        return AttentiveEtape4Agent()
    if bot_kind == "B3_EXCELLENTE_MUET":
        return ExpertRolloutEtape4Agent(open_paravents=False, n_samples=2)
    if bot_kind == "B4_EXCELLENTE_OUVERT":
        return ExpertRolloutEtape4Agent(open_paravents=True, n_samples=1)
    if bot_kind == "C1_SILO_AVEUGLE":
        return AttentiveEtape4Agent(blind_all_paravents=True, silo_wave_snapshot=True)
    if bot_kind == "C2_SILO_PRIVE":
        return AttentiveEtape4Agent(blind_all_paravents=False, silo_wave_snapshot=True)
    if bot_kind == "C4_ATTENTIF_OUVERT":
        return AttentiveEtape4Agent(open_paravents=True)
    if bot_kind.startswith("S"):
        return DoctrineEtape4Agent(doctrine=bot_kind)
    raise ValueError(f"Agent inconnu: {bot_kind}")
