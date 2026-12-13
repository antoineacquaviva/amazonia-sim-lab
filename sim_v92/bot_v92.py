"""Joueur simulé attentif muet V9.2 (paravents fermés, plafond ouvert, bulle silo & prudence 3J)."""

from __future__ import annotations

import multiprocessing
import os
import time
from dataclasses import dataclass
from typing import Any

from engine.rng import SRC_BOT_TIEBREAK, rand_below
from engine.state import (
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PEUPLE_DRAW_PRIORITY,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    V9_TRIG_TO_CASES,
    is_saboteur_card,
    unpack_machine_card,
    v9_gardien_trigger_of_tile,
)
from sim_v92.engine_v92 import (
    RandomLegalV92Agent,
    V92Agent,
    V92Obs,
    own_frontier_slots,
    play_v92_game,
)
from sim_v92.state_v92 import (
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    V92Config,
    V92State,
)


@dataclass(slots=True)
class _StrikeEst:
    prob: float
    seuil: int
    severity: float
    col_1_6: int


def _landing_and_seuil(obs: V92Obs, r: int, pos: int, col_1_6: int) -> tuple[int, int]:
    tac = obs.active_col_tactic(col_1_6)
    dot = obs.cfg.dotation
    if tac == TAC_SUR_PLACE:
        return pos, dot[pos - 1] + 1
    if tac == TAC_DEVANT:
        nxt = obs.next_boisee_vers_coeur(r, pos)
        if nxt is not None and not (obs.cfg.palier < 3 and obs.duel_pos == (r, nxt)):
            p_hit = nxt
        else:
            p_hit = pos
        return p_hit, dot[p_hit - 1]
    assert tac == TAC_AU_LOIN
    p1 = obs.next_boisee_vers_coeur(r, pos)
    if p1 is None:
        p_hit = pos
    else:
        p2 = obs.next_boisee_vers_coeur(r, p1)
        p_hit = p2 if p2 is not None else p1
    return p_hit, max(1, dot[p_hit - 1] - 1)


def _breakthrough_severity(obs: V92Obs, r: int, p_hit: int, mt: int, dr: int) -> float:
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


def _collect_board_threats(
    obs: V92Obs,
) -> tuple[dict[tuple[int, int], list[_StrikeEst]], list[float]]:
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

    cell_map: dict[tuple[int, int], list[_StrikeEst]] = {}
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
                if len(dt) == 1:
                    c_list = [(dt[0], 1.0)]
                else:
                    c_list = [(dt[0], 0.52), (dt[1], 0.52)]
            elif p_unk > 0.0:
                w6 = p_unk / float(TRACK_LEN)
                c_list = [(ci, w6) for ci in range(1, TRACK_LEN + 1)]
            else:
                c_list = []

            for col_c, prob in c_list:
                p_hit, seuil = _landing_and_seuil(obs, r, pos, col_c)
                eff_p = prob * (0.14 if obs.piege(r, p_hit) else 1.0)
                sev = _breakthrough_severity(obs, r, p_hit, mt, dr)
                cell_map.setdefault((r, p_hit), []).append(
                    _StrikeEst(prob=eff_p, seuil=seuil, severity=sev, col_1_6=col_c)
                )
                col_pressure[col_c] += eff_p * sev

    return cell_map, col_pressure


@dataclass
class AttentiveV92Agent:
    """Équipe attentive muette respectant l'isolation des paravents et la prudence à 3 joueurs."""

    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salt: int = 0

    def _jitter(self, obs: V92Obs) -> float:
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

    def _p_prio_bonus(self, p_code: str) -> float:
        return (6 - PEUPLE_DRAW_PRIORITY[p_code]) * 1e-5

    def choose_setup_trap(self, obs: V92Obs, cells: tuple[int, ...]) -> int:
        sb = obs.cfg.start_bull_pos
        sa = obs.cfg.start_abat_pos
        target_p = min(obs.cfg.p_max, max(sb, sa) + 1)
        best_p = cells[0]
        best_sc = -1e9
        for p in cells:
            sc = -abs(p - target_p) * 1.5 + (0.4 if p > 1 else 0.0)
            if sc > best_sc:
                best_sc = sc
                best_p = p
        return best_p

    def choose_setup_alt(self, obs: V92Obs, mtypes: tuple[int, ...]) -> int:
        if (
            MACHINE_ABATTEUSE in mtypes
            and obs.cfg.start_abat_pos >= obs.cfg.start_bull_pos
        ):
            return MACHINE_ABATTEUSE
        return mtypes[-1]

    def choose_setup_essaim(
        self, obs: V92Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        p_a = min(obs.cfg.p_max, obs.cfg.start_abat_pos + 1)
        p_b = min(obs.cfg.p_max, obs.cfg.start_bull_pos + 1)
        best_pair = pairs[0]
        best_sc = -1e9
        for p1, p2 in pairs:
            d1 = abs(p1 - p_b) + abs(p2 - p_a)
            d2 = abs(p1 - p_a) + abs(p2 - p_b)
            spread = 0.6 if p1 != p2 else 0.0
            sc = -min(d1, d2) + spread
            if sc > best_sc:
                best_sc = sc
                best_pair = (p1, p2)
        return best_pair

    def choose_vigie(self, obs: V92Obs, rays: tuple[int, ...], *, reason: str) -> int:
        _ = reason
        cell_map, _cp = _collect_board_threats(obs)
        best_r = rays[0]
        best_sc = -1e9
        for r in rays:
            ray_risk = sum(
                st_e.prob * st_e.severity
                for (ry, _p), lst in cell_map.items()
                if ry == r
                for st_e in lst
            )
            own_pen = -1.2 if r == obs.observer_seat else 0.0
            sc = ray_risk + own_pen + self._p_prio_bonus(obs.cfg.peuples[r])
            if sc > best_sc:
                best_sc = sc
                best_r = r
        return best_r

    def _score_forest_cell(
        self,
        obs: V92Obs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEst]],
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        seat = obs.observer_seat
        peuple = obs.cfg.peuples[seat]
        can_duel = peuple == "M" and obs.cfg.palier == 3 and obs.duel_pos is None
        b_duel_here = 1 if (obs.cfg.palier == 3 and obs.duel_pos == (r, p)) else 0
        defs_here = obs.defenders_on_cell_count(r, p)
        ins_here = obs.insectes(r, p)
        cur_force = defs_here + b_duel_here + ins_here
        bring = 2 if can_duel else 1

        strikes = cell_map.get((r, p), [])
        base_idle = 0.35 + (0.25 if obs.tour <= 5 else 0.15)
        if not strikes:
            return base_idle + 0.05 * p + self._p_prio_bonus(obs.cfg.peuples[r])

        parade_g_bonus = 0.0
        for ci in range(1, TRACK_LEN + 1):
            gn, tl = obs.gardien_at(ci)
            if gn > 0 and (obs.cfg.palier >= 2 or not tl):
                parade_g_bonus += 0.45 if obs.cfg.etalon else 0.15

        gain = 0.0
        for st_e in strikes:
            val = st_e.severity + parade_g_bonus
            if cur_force >= st_e.seuil:
                if defs_here + b_duel_here < st_e.seuil:
                    gain += st_e.prob * 0.85
                else:
                    gain += st_e.prob * 0.12
            elif cur_force + bring >= st_e.seuil:
                gain += st_e.prob * val
            elif (is_wave1 or other_pawns_in_main >= 1) and (
                cur_force + bring + 1 >= st_e.seuil
            ):
                gain += 0.56 * st_e.prob * val
            else:
                gain -= 0.25 * st_e.prob

        return max(0.05, gain) + self._p_prio_bonus(obs.cfg.peuples[r])

    def _can_prudently_open_frontier(
        self,
        obs: V92Obs,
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
            if so is not None and obs.cfg.palier == 3:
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
        obs: V92Obs,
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
            c1, c2 = V9_TRIG_TO_CASES[v9_gardien_trigger_of_tile(tid)]
            free_c = sum(1 for c in (c1, c2) if obs.gardien_at(c)[0] == 0)
            fam_v = (4.3 if obs.cfg.etalon else 3.35) + 0.15 * free_c
            if not obs.temoin_eveil_couche:
                fam_v += 0.45
        else:
            fam_v = 4.15 if obs.cfg.etalon else 3.55
            if obs.cfg.has_humains and obs.cfg.palier == 3:
                fam_v += 0.45
            if obs.cfg.has_entites:
                fam_v += 0.35

        early_b = 0.55 if obs.tour <= 3 else (0.15 if obs.tour <= 5 else -0.6)
        if len(defs_f) == 1:
            distinct_b = 0.75 if defs_f[0][0] != obs.observer_seat else 0.15
            return (
                2.1 + fam_v + early_b + distinct_b + motif_b + self._p_prio_bonus(gov)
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
                and obs.cfg.palier == 3
                and obs.cfg.peuples[obs.observer_seat] == "O"
                and sl not in own_frontier_slots(obs.observer_seat, obs.cfg.n_players)
            )
            else 0.0
        )
        return (
            fam_v
            + early_b
            + envol_b
            + motif_b
            - 0.35 * open_half_frontiers
            + self._p_prio_bonus(gov)
        )

    def _score_reve_col(
        self,
        obs: V92Obs,
        col_c: int,
        col_pressure: list[float],
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        defs_r = obs.defenders_on_reve(col_c)
        r_num = obs.reve_at(col_c)
        if r_num <= 0:
            return -10.0
        gov = SYNERGY_META[f"R{r_num}"][1]
        peuple = obs.cfg.peuples[obs.observer_seat]
        tamb_b = (
            0.85
            if (obs.cfg.palier == 3 and peuple == "H" and obs.tambour is None)
            else 0.0
        )
        steps_1p = 1 + (1 if obs.cfg.etalon else 0) + (1 if tamb_b > 0 else 0)
        roots_soon = 1.35 if col_c <= steps_1p else (7 - col_c) * 0.22
        press = col_pressure[col_c]

        if len(defs_r) == 0:
            etouf_pot = (
                0.42 * press
                if (press >= 2.2 and (is_wave1 or other_pawns_in_main >= 1))
                else 0.0
            )
            return 2.65 + roots_soon + tamb_b + etouf_pot + self._p_prio_bonus(gov)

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
        if press >= 1.2:
            return (
                2.4
                + 0.92 * press
                + ent_b
                + tamb_b
                + distinct_b
                + self._p_prio_bonus(gov)
            )
        return 1.1 + tamb_b + distinct_b + self._p_prio_bonus(gov)

    def _evaluate_wave_options(
        self, obs: V92Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        cell_map, col_pressure = _collect_board_threats(obs)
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
                col_c = int(tgt[1])
                is_comp = len(obs.defenders_on_reve(col_c)) == 1
                sc = self._score_reve_col(
                    obs,
                    col_c,
                    col_pressure,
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

    def seat_wave_priority(self, obs: V92Obs, *, is_wave1: bool) -> tuple[int, float]:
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
        probe_leg: list[tuple[Any, ...]] = []
        for p in range(1, obs.cfg.p_max + 1):
            if obs.est_boisee(seat, p):
                probe_leg.append(("FORET", seat, p))
        slots = range(2 * n) if not is_wave1 else own_frontier_slots(seat, n)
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
        self, obs: V92Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        best_t, _sc, _comp = self._evaluate_wave_options(obs, legal, is_wave1=is_wave1)
        return best_t

    def choose_duel(
        self,
        obs: V92Obs,
        placed_target: tuple[Any, ...],
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = placed_target
        cell_map, _cp = _collect_board_threats(obs)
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

    def choose_tambour(self, obs: V92Obs, placed_target: tuple[Any, ...]) -> bool:
        if placed_target[0] == "REVE":
            return True
        if placed_target[0] == "FRONTIERE":
            sl = int(placed_target[1])
            return len(obs.defenders_on_frontier(sl)) >= 2 or obs.cfg.n_players >= 4
        return False

    def choose_construction_order(
        self, obs: V92Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        s0, s1 = pairs[0]
        f0 = SYNERGY_META[obs.cfg.frontier_slots[s0]][0]
        f1 = SYNERGY_META[obs.cfg.frontier_slots[s1]][0]
        if f1 == FAMILLE_GARDIEN and f0 != FAMILLE_GARDIEN:
            return pairs[1]
        return pairs[0]

    def choose_nid_parcel(
        self, obs: V92Obs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        cell_map, _cp = _collect_board_threats(obs)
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
                + self._p_prio_bonus(obs.cfg.peuples[r])
            )
            if sc > best_sc:
                best_sc = sc
                best_c = (r, p)
        return best_c

    def choose_gardien_tilt(self, obs: V92Obs, cases: tuple[int, int]) -> int:
        _ = obs
        return cases[0]

    def choose_gardien_etalon(
        self, obs: V92Obs, tile_id: str, options: tuple[tuple[Any, ...], ...]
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
            sc += self._p_prio_bonus(obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc = sc
                best_opt = opt
        return best_opt

    def choose_oiseau_die(self, obs: V92Obs, card: int, dice: tuple[int, int]) -> int:
        rm, mt = unpack_machine_card(card)
        pos, ret, alt, _cp, _bx = obs.mach_pos_ret_alt_col_box(rm, mt)
        if ret or alt:
            return dice[0]
        dr = obs.dernier_rempart(rm) or obs.cfg.p_max
        best_d = dice[0]
        best_safety = -1e9
        for d in dice:
            if obs.reve_at(d) > 0 and len(obs.defenders_on_reve(d)) >= 2:
                safety = 15.0 + (2.0 if obs.cfg.has_entites else 0.0)
            else:
                p_hit, seuil = _landing_and_seuil(obs, rm, pos, d)
                if obs.piege(rm, p_hit):
                    safety = 11.0
                else:
                    b_duel = (
                        1
                        if (obs.cfg.palier == 3 and obs.duel_pos == (rm, p_hit))
                        else 0
                    )
                    defs = obs.defenders_on_cell_count(rm, p_hit) + b_duel
                    ins = obs.insectes(rm, p_hit)
                    if defs + ins >= seuil:
                        ins_used = max(0, seuil - defs)
                        safety = 8.0 - 0.7 * ins_used
                    else:
                        safety = -_breakthrough_severity(obs, rm, p_hit, mt, dr)
            if safety > best_safety:
                best_safety = safety
                best_d = d
        return best_d

    def choose_saboteur_target(
        self, obs: V92Obs, targets: tuple[tuple[int, int], ...]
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
                + self._p_prio_bonus(obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc = sc
                best_t = (rm, mt)
        return best_t

    def choose_eclosion_cell(
        self, obs: V92Obs, m_num: int, cells: tuple[tuple[int, int], ...]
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
                    p_hit, _s = _landing_and_seuil(obs, r, pos, col_m)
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
        self, obs: V92Obs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        best_m = machines[0]
        best_sc = -1e9
        for rm, mt in machines:
            pos, _ret, alt, _cp, _bx = obs.mach_pos_ret_alt_col_box(rm, mt)
            if alt:
                sc = 0.1
            else:
                dr = obs.dernier_rempart(rm) or obs.cfg.p_max
                p_hit, seuil = _landing_and_seuil(obs, rm, pos, col_1_6)
                b_duel = (
                    1 if (obs.cfg.palier == 3 and obs.duel_pos == (rm, p_hit)) else 0
                )
                force = (
                    obs.defenders_on_cell_count(rm, p_hit)
                    + b_duel
                    + obs.insectes(rm, p_hit)
                )
                sev = _breakthrough_severity(obs, rm, p_hit, mt, dr)
                if obs.piege(rm, p_hit) or force >= seuil:
                    sc = 0.3 * sev
                else:
                    sc = 2.0 + sev
            sc += self._p_prio_bonus(obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc = sc
                best_m = (rm, mt)
        return best_m

    def choose_patron_dismantle(
        self, obs: V92Obs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        best_sl = slots[0]
        best_keep_loss = 1e9
        for sl in slots:
            tid = obs.cfg.frontier_slots[sl]
            fam, _gov, num = SYNERGY_META[tid]
            if fam == FAMILLE_REVE:
                col_r = 6
                for ci in range(1, TRACK_LEN + 1):
                    if obs.reve_at(ci) == num:
                        col_r = ci
                        break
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
        self, obs: V92Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        active_g = sum(1 for ci in range(1, TRACK_LEN + 1) if obs.gardien_at(ci)[0] > 0)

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
                sc = 1.6 + ahead + self._p_prio_bonus(obs.cfg.peuples[ra])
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


def _bench_chunk(args: tuple[int, int, str]) -> tuple[int, float, int]:
    from campaigns.designs import ALL_394_ORIENTED_ASSISES

    i0, i1, mode = args
    tot_r = 0.0
    tot_t13 = 0
    for idx in range(i0, i1):
        assise = ALL_394_ORIENTED_ASSISES[idx % len(ALL_394_ORIENTED_ASSISES)]
        cfg = V92Config(
            n_players=assise.n_players,
            peuples=assise.peuples,
            exp_seed=930_000,
            rep_id=idx,
            palier=3,
            etalon=(mode == "ETALON_ATT"),
            three_tactics=(mode == "3TAC_ATT"),
            ray_profile_id="P5_12233",
            start_bull_pos=2,
            start_abat_pos=3,
            continue_after_early_victory=False,
        )
        st = V92State(cfg)
        if mode == "RND":
            ag: V92Agent = RandomLegalV92Agent()
        elif mode == "OPEN":
            ag = AttentiveV92Agent(open_paravents=True)
        elif mode == "SILO":
            ag = AttentiveV92Agent(blind_all_paravents=True, silo_wave_snapshot=True)
        else:
            ag = AttentiveV92Agent()
        go = play_v92_game(st, ag, check_invariants=True)
        tot_r += go.ratio_arbres
        tot_t13 += st.metrics.tiles_built_t1_t3
    return (i1 - i0, tot_r, tot_t13)


if __name__ == "__main__":
    proto_check: V92Agent = AttentiveV92Agent()
    _ = proto_check

    n_per_mode = 120
    n_workers = max(1, (os.cpu_count() or 2) - 1)
    t0 = time.perf_counter()
    modes = ("RND", "SILO", "BLANC_ATT", "OPEN", "ETALON_ATT", "3TAC_ATT")
    summary: dict[str, tuple[float, float]] = {}

    with multiprocessing.Pool(processes=n_workers) as pool:
        for md in modes:
            step = max(1, n_per_mode // n_workers)
            chunks = [
                (w * step, n_per_mode if w == n_workers - 1 else (w + 1) * step, md)
                for w in range(n_workers)
                if w * step < n_per_mode
            ]
            res_list = pool.map(_bench_chunk, chunks)
            n_g = sum(x[0] for x in res_list)
            mean_r = 100.0 * sum(x[1] for x in res_list) / float(n_g)
            mean_t = sum(x[2] for x in res_list) / float(n_g)
            summary[md] = (mean_r, mean_t)

    assert summary["BLANC_ATT"][0] > summary["RND"][0] + 10.0
    assert summary["OPEN"][0] >= summary["BLANC_ATT"][0] - 1.5
    assert summary["ETALON_ATT"][0] > summary["BLANC_ATT"][0]
    dt = time.perf_counter() - t0
    stats_str = " | ".join(
        f"{k}: {v[0]:.1f}% (T1-3={v[1]:.2f} tuiles)" for k, v in summary.items()
    )
    print(f"BRIQUE 3/4 OK ({6 * n_per_mode} parties en {dt:.2f}s) -> {stats_str}")
