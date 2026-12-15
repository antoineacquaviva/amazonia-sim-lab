"""Brique 2/3 : Equipe attentive muette adaptee a B1 et aux sondes D, E1 et E2."""

from __future__ import annotations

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
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    is_saboteur_card,
    unpack_machine_card,
)
from sim_v92.sondes_core import (
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    RandomSondeAgent,
    SondeAgent,
    SondeConfig,
    SondeObs,
    SondeState,
    own_frontier_slots,
    play_sonde_game,
)


@dataclass(slots=True)
class _StrikeEst:
    prob: float
    seuil: int
    severity: float
    col_1_6: int
    rm: int
    mt: int


def _landing_on_tactic(
    obs: SondeObs, r: int, pos: int, tac: str
) -> tuple[int, int]:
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


def _landing_and_seuil(obs: SondeObs, r: int, pos: int, col_1_6: int) -> tuple[int, int]:
    return _landing_on_tactic(obs, r, pos, obs.active_col_tactic(col_1_6))


def _breakthrough_severity(obs: SondeObs, r: int, p_hit: int, mt: int, dr: int) -> float:
    a, s = obs.arbres(r, p_hit), obs.souches(r, p_hit)
    patron_hit = obs.patron_ray == r
    is_dr = p_hit == dr
    if is_dr or patron_hit:
        trees_cost, stumps_cost, empties = float(a), float(s), True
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
        sev += 2.1 + (2.6 if obs.next_boisee_vers_bordure(r, dr) is None else 0.0)
    if patron_hit:
        p_code = obs.cfg.peuples[r]
        act_t = sum(
            1
            for sl, tid in enumerate(obs.cfg.frontier_slots)
            if SYNERGY_META[tid][1] == p_code and obs.slot_status(sl) == LISIERE_CONSTRUCTED
        )
        sev += 2.7 + 2.2 * min(1, act_t)
    if empties and obs.nid(r, p_hit) > 0:
        sev += 2.8
    if obs.cfg.nb_animaux >= 1 and not obs.temoin_eveil_couche:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        sev += 0.55 + 0.65 * g_rep
    return sev


def _collect_board_threats(
    obs: SondeObs, *, ignore_mach: tuple[int, int] | None = None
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

    pool = max(1, obs.bag_count + n_hidden - (1 if obs.patron_ray is None else 0))
    p_unk = min(1.0, n_hidden / float(pool)) if n_hidden > 0 else 0.0

    cell_map: dict[tuple[int, int], list[_StrikeEst]] = {}
    col_pressure = [0.0] * (TRACK_LEN + 1)

    for r in range(n):
        if obs.is_ray_empty(r):
            continue
        dr = obs.dernier_rempart(r)
        if dr is None:
            continue
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if ignore_mach == (r, mt):
                continue
            pos, ret, alt_cnt, col_p, _box = obs.mach_state(r, mt)
            if ret or alt_cnt > 0:
                continue
            if col_p > 0:
                c_list: list[tuple[int, float]] = [(col_p, 1.0)]
            elif (r, mt) in known_cols:
                dt = known_cols[(r, mt)]
                c_list = [(dt[0], 1.0)] if len(dt) == 1 else [(dt[0], 0.52), (dt[1], 0.52)]
            elif p_unk > 0.0:
                w6 = p_unk / float(TRACK_LEN)
                c_list = [(ci, w6) for ci in range(1, TRACK_LEN + 1)]
            else:
                c_list = []

            for col_c, prob in c_list:
                p_hit, seuil = _landing_and_seuil(obs, r, pos, col_c)
                tr_cnt = obs.pieges(r, p_hit)
                tr_mult = 0.06 if tr_cnt >= 2 else (0.14 if tr_cnt == 1 else 1.0)
                eff_p = prob * tr_mult
                sev = _breakthrough_severity(obs, r, p_hit, mt, dr)
                cell_map.setdefault((r, p_hit), []).append(
                    _StrikeEst(eff_p, seuil, sev, col_c, r, mt)
                )
                col_pressure[col_c] += eff_p * sev
    return cell_map, col_pressure


def _next_turn_trap_value(
    obs: SondeObs, r: int, p: int, traps_here_before: int
) -> float:
    """Valeur attendue au Tour t+1 d'un Piege ajoute en (r, p), y compris sous machine (E2)."""
    if obs.is_ray_empty(r):
        return 0.0
    dr = obs.dernier_rempart(r)
    if dr is None:
        return 0.0
    # Au Menage du tour t, la case t se retourne : au tour t+1, cases 1..t sont sombres
    next_tacs = [
        obs.cfg.col_tactic(ci, ci <= obs.tour) for ci in range(1, TRACK_LEN + 1)
    ]
    draw_p = min(0.88, obs.cfg.n_players / float(max(obs.cfg.n_players, obs.bag_count + 3)))

    hit_probs: list[tuple[float, float]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, ret, alt_cnt, _cp, _bx = obs.mach_state(r, mt)
        if ret or alt_cnt >= 2:
            continue
        act_mult = 0.28 if alt_cnt == 1 else 1.0
        cols_hitting = sum(
            1 for tac in next_tacs if _landing_on_tactic(obs, r, pos, tac)[0] == p
        )
        if cols_hitting > 0:
            p_m = draw_p * act_mult * (cols_hitting / 6.0)
            recul_b = 0.9 if obs.next_boisee_vers_bordure(r, p) is not None else 0.2
            sev = _breakthrough_severity(obs, r, p, mt, dr)
            hit_probs.append((p_m, 0.55 * sev + recul_b))

    if not hit_probs:
        return 0.0
    if traps_here_before == 0:
        if len(hit_probs) == 1:
            return hit_probs[0][0] * hit_probs[0][1]
        p0, v0 = hit_probs[0]
        p1, v1 = hit_probs[1]
        return p0 * v0 + (1.0 - p0) * p1 * v1
    if traps_here_before == 1 and len(hit_probs) == 2:
        p0, v0 = hit_probs[0]
        p1, v1 = hit_probs[1]
        return (p0 * p1) * min(v0, v1)
    return -1.5


@dataclass
class AttentiveSondeAgent:
    open_paravents: bool = False
    _salt: int = 0

    def _jitter(self, obs: SondeObs) -> float:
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

    def _p_bonus(self, cfg: SondeConfig, p_code: str) -> float:
        return (6 - cfg.peuple_prio(p_code)) * 1e-5

    def _frontier_can_enter(self, obs: SondeObs, sl: int) -> bool:
        tid = obs.cfg.frontier_slots[sl]
        fam = SYNERGY_META[tid][0]
        if fam == FAMILLE_GARDIEN:
            return obs.cfg.nb_animaux >= 1 and any(
                len(obs.gardiens_on_trig(t)) < 2 for t in obs.cfg.allowed_triggers(tid)
            )
        if fam == FAMILLE_REVE:
            if obs.cfg.nb_oniriques <= 0 or obs.reve_at(TRACK_LEN) != 0:
                return False
            my_gov_p = obs.cfg.peuple_prio(SYNERGY_META[tid][1])
            for sl2, tid2 in enumerate(obs.cfg.frontier_slots):
                if (
                    sl2 != sl
                    and SYNERGY_META[tid2][0] == FAMILLE_REVE
                    and len(obs.defenders_on_frontier(sl2)) >= 2
                    and obs.cfg.peuple_prio(SYNERGY_META[tid2][1]) <= my_gov_p
                ):
                    return False
            return True
        if fam == FAMILLE_CROISSANCE:
            if "I" not in obs.cfg.peuples:
                return False
            r0, r1 = obs.cfg.frontier_rays(sl)
            return any(
                obs.est_boisee(r, p) and obs.nid(r, p) == 0
                for r in (r0, r1)
                for p in range(1, obs.cfg.p_max + 1)
            )
        return False

    def _score_forest(
        self,
        obs: SondeObs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEst]],
        *,
        is_wave1: bool,
        other_main: int,
    ) -> float:
        peuple = obs.cfg.peuples[obs.observer_seat]
        can_duel = peuple == "M" and obs.duel_pos is None
        b_duel = 1 if obs.duel_pos == (r, p) else 0
        defs_here = obs.defenders_on_cell_count(r, p)
        cur_f = defs_here + b_duel + obs.insectes(r, p)
        bring = 2 if can_duel else 1
        strikes = cell_map.get((r, p), [])
        if not strikes:
            base = 0.35 + (0.25 if obs.tour <= 5 else 0.15)
            if obs.cfg.probe_e2_piege_libre and "R" in obs.cfg.peuples and obs.tour <= 6:
                dr = obs.dernier_rempart(r)
                if p == dr and any(
                    not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] == p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    base += 0.45
            return base + 0.05 * p + self._p_bonus(obs.cfg, obs.cfg.peuples[r])

        g_bon = obs.active_gardiens_count() * (0.45 if obs.cfg.etalon else 0.15)
        gain = 0.0
        for st_e in strikes:
            val = st_e.severity + g_bon
            if cur_f >= st_e.seuil:
                gain += st_e.prob * (0.85 if (defs_here + b_duel < st_e.seuil) else 0.12)
            elif cur_f + bring >= st_e.seuil:
                gain += st_e.prob * val
            elif (is_wave1 or other_main >= 1) and (cur_f + bring + 1 >= st_e.seuil):
                gain += 0.56 * st_e.prob * val
            else:
                gain -= 0.25 * st_e.prob
        return max(0.05, gain) + self._p_bonus(obs.cfg, obs.cfg.peuples[r])

    def _score_frontier(
        self,
        obs: SondeObs,
        sl: int,
        *,
        is_wave1: bool,
        other_main: int,
        half_front: int,
        own_fire: float,
    ) -> float:
        if not self._frontier_can_enter(obs, sl):
            return -12.0
        defs_f = obs.defenders_on_frontier(sl)
        tid = obs.cfg.frontier_slots[sl]
        fam, gov, _num = SYNERGY_META[tid]
        motif_b = 0.15 if TILE_REPOUSSE_SPEC[tid][0] == "[1+1]" else 0.1

        if fam == FAMILLE_CROISSANCE:
            fam_v = (4.6 if obs.cfg.etalon else 3.9) if obs.tour <= 4 else 2.6
        elif fam == FAMILLE_GARDIEN:
            free_c = sum(
                max(0, 2 - len(obs.gardiens_on_trig(t)))
                for t in obs.cfg.allowed_triggers(tid)
            )
            fam_v = (4.3 if obs.cfg.etalon else 3.35) + 0.15 * free_c
            if not obs.temoin_eveil_couche:
                fam_v += 0.45
        else:
            fam_v = (4.15 if obs.cfg.etalon else 3.55) + (
                0.45 if "H" in obs.cfg.peuples else 0.0
            ) + (0.35 if "E" in obs.cfg.peuples else 0.0)

        early_b = 0.55 if obs.tour <= 3 else (0.15 if obs.tour <= 5 else -0.6)
        if len(defs_f) == 1:
            dist_b = 0.75 if defs_f[0][0] != obs.observer_seat else 0.15
            return 2.1 + fam_v + early_b + dist_b + motif_b + self._p_bonus(obs.cfg, gov)

        if not is_wave1:
            if other_main < 2 or half_front > 0 or (obs.cfg.n_players == 3 and not obs.paravents_ouverts):
                return -5.0
        elif obs.cfg.n_players == 3:
            infs = obs.public_infiltrations_count()
            if half_front >= 1 or infs >= 2 or (infs >= 1 and own_fire >= 5.2):
                return -5.0
            r0, r1 = obs.cfg.frontier_rays(sl)
            partners = {r0, r1}
            so = obs.cfg.seat_of("O")
            if so is not None:
                partners.add(so)
            partners.discard(obs.observer_seat)
            if not any(obs.def_public_loc(sp, di)[0] == "MAIN" for sp in partners for di in (0, 1)):
                return -5.0

        envol_b = (
            0.35
            if (
                is_wave1
                and obs.cfg.peuples[obs.observer_seat] == "O"
                and sl not in own_frontier_slots(obs.observer_seat, obs.cfg.n_players)
            )
            else 0.0
        )
        return fam_v + early_b + envol_b + motif_b - 0.35 * half_front + self._p_bonus(obs.cfg, gov)

    def _score_reve(
        self,
        obs: SondeObs,
        r_num: int,
        press: float,
        *,
        is_wave1: bool,
        other_main: int,
    ) -> float:
        col_c = obs.reve_col(r_num)
        if col_c is None:
            return -10.0
        defs_r = obs.defenders_on_reve_tile(r_num)
        gov = SYNERGY_META[f"R{r_num}"][1]
        peuple = obs.cfg.peuples[obs.observer_seat]
        tamb_b = 0.85 if (peuple == "H" and obs.tambour_reve == 0) else 0.0
        steps_1p = 1 + (1 if obs.cfg.etalon else 0) + (1 if tamb_b > 0 else 0)
        roots_soon = 1.35 if col_c <= steps_1p else (7 - col_c) * 0.22

        if len(defs_r) == 0:
            etouf = 0.42 * press if (press >= 2.2 and (is_wave1 or other_main >= 1)) else 0.0
            return 2.65 + roots_soon + tamb_b + etouf + self._p_bonus(obs.cfg, gov)

        dist_b = 0.65 if defs_r[0][0] != obs.observer_seat else 0.1
        ent_b = (
            1.15
            if (
                "E" in obs.cfg.peuples
                and obs.alt_reserve > 0
                and ("E" in (peuple, obs.cfg.peuples[defs_r[0][0]]))
            )
            else 0.0
        )
        if press >= 1.2:
            return 2.4 + 0.92 * press + ent_b + tamb_b + dist_b + self._p_bonus(obs.cfg, gov)
        return 1.1 + tamb_b + dist_b + self._p_bonus(obs.cfg, gov)

    def _eval_wave(
        self, obs: SondeObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        cell_map, col_pressure = _collect_board_threats(obs)
        seat, n = obs.observer_seat, obs.cfg.n_players
        other_main = sum(
            1
            for s in range(n)
            if s != seat
            for di in (0, 1)
            if obs.def_public_loc(s, di)[0] == "MAIN"
        )
        half_front = sum(1 for sl in range(2 * n) if len(obs.defenders_on_frontier(sl)) == 1)
        own_fire = sum(
            st_e.prob * st_e.severity
            for (ry, _p), lst in cell_map.items()
            if ry == seat
            for st_e in lst
        )

        best_t, best_sc, comp = legal[0], -1e9, False
        for tgt in legal:
            kind = tgt[0]
            is_c = False
            if kind == "FORET":
                sc = self._score_forest(
                    obs, int(tgt[1]), int(tgt[2]), cell_map, is_wave1=is_wave1, other_main=other_main
                )
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                is_c = len(obs.defenders_on_frontier(sl)) == 1
                sc = self._score_frontier(
                    obs,
                    sl,
                    is_wave1=is_wave1,
                    other_main=other_main,
                    half_front=half_front,
                    own_fire=own_fire,
                )
            else:
                rn = int(tgt[1])
                is_c = len(obs.defenders_on_reve_tile(rn)) == 1
                col_c = obs.reve_col(rn)
                sc = self._score_reve(
                    obs,
                    rn,
                    col_pressure[col_c] if col_c is not None else 0.0,
                    is_wave1=is_wave1,
                    other_main=other_main,
                )
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc, best_t, comp = sc, tgt, is_c
        return best_t, best_sc, comp

    def seat_wave_priority(self, obs: SondeObs, *, is_wave1: bool) -> tuple[int, float]:
        seat, n = obs.observer_seat, obs.cfg.n_players
        c, _d1, _d2 = obs.hand_of(seat)
        has_info = False
        if c is not None and 1 <= c <= 12:
            rm, _mt = unpack_machine_card(c)
            has_info = (not is_wave1) or (rm == seat)
        elif c is not None and is_saboteur_card(c):
            has_info = True

        probe: list[tuple[Any, ...]] = [
            ("FORET", seat, p) for p in range(1, obs.cfg.p_max + 1) if obs.est_boisee(seat, p)
        ]
        slots = range(2 * n) if not is_wave1 else own_frontier_slots(seat, n)
        for sl in slots:
            if obs.slot_status(sl) == 0 and len(obs.defenders_on_frontier(sl)) < 2:
                probe.append(("FRONTIERE", sl))
        if not probe:
            return (3, 0.1)
        best_t, best_sc, completes = self._eval_wave(obs, tuple(probe), is_wave1=is_wave1)
        if completes:
            return (2, max(0.1, best_sc))
        if has_info or (best_t[0] == "FRONTIERE" and best_sc >= 3.8):
            return (1, max(0.1, best_sc))
        return (2, best_sc) if best_sc >= 4.2 else (3, max(0.05, best_sc))

    def choose_wave_target(
        self, obs: SondeObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        return self._eval_wave(obs, legal, is_wave1=is_wave1)[0]

    def choose_duel(self, obs: SondeObs, r: int, p: int) -> bool:
        cell_map, _cp = _collect_board_threats(obs)
        has_other_main = any(
            obs.def_public_loc(obs.observer_seat, di)[0] == "MAIN" for di in (0, 1)
        )
        thresh = 0.9 if has_other_main else 0.05
        # Le Defenseur vient deja d'etre pose en (r, p)
        defs_here = obs.defenders_on_cell_count(r, p)
        cur_f = defs_here + obs.insectes(r, p)
        sc = 0.0
        for st_e in cell_map.get((r, p), []):
            if cur_f < st_e.seuil <= cur_f + 1:
                sc += st_e.prob * (st_e.severity + 0.6)
            elif defs_here < st_e.seuil <= cur_f:
                sc += st_e.prob * 0.75
            elif cur_f < st_e.seuil:
                sc += 0.35 * st_e.prob * st_e.severity
        return sc > thresh

    def choose_tambour(self, obs: SondeObs, r_num: int) -> bool:
        _ = (obs, r_num)
        return True

    def choose_construction_order(
        self, obs: SondeObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        s0, s1 = pairs[0]
        f0 = SYNERGY_META[obs.cfg.frontier_slots[s0]][0]
        f1 = SYNERGY_META[obs.cfg.frontier_slots[s1]][0]
        if f1 == FAMILLE_GARDIEN and f0 != FAMILLE_GARDIEN:
            return pairs[1]
        return pairs[0]

    def choose_gardien_bandeau(
        self, obs: SondeObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        _ = slot_idx
        return min(triggers, key=lambda t: (len(obs.gardiens_on_trig(t)), t))

    def choose_nid_parcel(
        self, obs: SondeObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        cell_map, _cp = _collect_board_threats(obs)
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            dr = obs.dernier_rempart(r)
            vital = obs.arbres(r, p) + obs.souches(r, p)
            risk = sum(st_e.prob * st_e.severity for st_e in cell_map.get((r, p), []))
            sc = 1.2 * vital - 0.9 * risk + (-1.8 if p == dr else 0.0) + self._p_bonus(obs.cfg, obs.cfg.peuples[r])
            if sc > best_sc:
                best_sc, best_c = sc, (r, p)
        return best_c

    def choose_gardien_etalon(
        self, obs: SondeObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        best_opt, best_sc = options[0], 0.0
        for opt in options:
            if opt[0] != "RECULER":
                continue
            rm, mt = int(opt[1]), int(opt[2])
            pos, _ret, _alt, col_m, _bx = obs.mach_state(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            sc = (
                1.5
                + 0.8 * pos
                + (1.2 if pos == dr else 0.0)
                + (0.45 if mt == MACHINE_ABATTEUSE else 0.0)
                + (1.1 if obs.patron_ray == rm else 0.0)
                - (2.5 if (col_m > 0 and obs.pieges(rm, pos) > 0) else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc, best_opt = sc, opt
        return best_opt

    def choose_oiseau_die(
        self, obs: SondeObs, card: int, dice: tuple[int, int]
    ) -> int:
        rm, mt = unpack_machine_card(card)
        pos, ret, alt_cnt, _cp, _bx = obs.mach_state(rm, mt)
        if ret or alt_cnt > 0:
            return dice[0]
        dr = obs.dernier_rempart(rm) or obs.cfg.p_max
        cell_map_oth, _cp_oth = _collect_board_threats(obs, ignore_mach=(rm, mt))

        best_d, best_sc = dice[0], -1e9
        for d in dice:
            p_hit, seuil = _landing_and_seuil(obs, rm, pos, d)
            our_sev = _breakthrough_severity(obs, rm, p_hit, mt, dr)
            traps = obs.pieges(rm, p_hit)
            b_duel = 1 if obs.duel_pos == (rm, p_hit) else 0
            defs = obs.defenders_on_cell_count(rm, p_hit) + b_duel
            ins = obs.insectes(rm, p_hit)

            # Autres frappes attendues sur cette meme parcelle ou cette meme case
            same_cell_oth = [e for e in cell_map_oth.get((rm, p_hit), [])]
            same_col_unprot_loss = 0.0
            for (ry, py), lst in cell_map_oth.items():
                for e in lst:
                    if e.col_1_6 == d:
                        f_o = (
                            obs.defenders_on_cell_count(ry, py)
                            + (1 if obs.duel_pos == (ry, py) else 0)
                            + obs.insectes(ry, py)
                        )
                        if obs.pieges(ry, py) == 0 and f_o < e.seuil:
                            same_col_unprot_loss = max(same_col_unprot_loss, e.prob * e.severity)

            r_here = obs.reve_at(d)
            if r_here > 0 and len(obs.defenders_on_reve_tile(r_here)) >= 2:
                # Si une autre machine dangereuse est aussi sur la case d, un seul Etouffement aura lieu
                safety = 15.0 + (2.0 if "E" in obs.cfg.peuples else 0.0) - same_col_unprot_loss
            elif traps >= 2:
                safety = 11.5
            elif traps == 1:
                oth_p = min(1.0, sum(e.prob for e in same_cell_oth))
                safety = 11.0 - oth_p * our_sev
            elif defs + ins >= seuil:
                ins_used = max(0, seuil - defs)
                rem_ins = ins - ins_used
                oth_loss = sum(
                    e.prob * e.severity for e in same_cell_oth if rem_ins < e.seuil
                )
                safety = 8.0 - 0.7 * ins_used - oth_loss
            else:
                safety = -our_sev

            if safety > best_sc:
                best_sc, best_d = safety, d
        return best_d

    def choose_saboteur_target(
        self, obs: SondeObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        best_t, best_sc = targets[0], -1e9
        for rm, mt in targets:
            pos, _ret, alt_cnt, col_m, _bx = obs.mach_state(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            active_b = 1.4 if (col_m > 0 and alt_cnt == 0) else (-0.8 if alt_cnt > 0 else 0.0)
            sc = (
                1.0 * pos
                + active_b
                + (1.5 if pos == dr else 0.0)
                + (1.2 if obs.patron_ray == rm else 0.0)
                + (0.5 if mt == MACHINE_ABATTEUSE else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc, best_t = sc, (rm, mt)
        return best_t

    def choose_eclosion_cell(
        self, obs: SondeObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            ins = obs.insectes(r, p)
            near = 0.0
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, ret, alt_cnt, col_m, _bx = obs.mach_state(r, mt)
                if ret or alt_cnt > 0:
                    continue
                if col_m > 0:
                    if _landing_and_seuil(obs, r, pos, col_m)[0] == p:
                        near += 3.5
                elif pos in (p, p - 1):
                    near += 1.6
            sc = near + 0.35 * p - 1.1 * ins
            if sc > best_sc:
                best_sc, best_c = sc, (r, p)
        return best_c

    def choose_reve_etouffer(
        self, obs: SondeObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        r_num = obs.reve_at(col_1_6)
        se = obs.cfg.seat_of("E")
        ent_on_reve = (
            se is not None
            and r_num > 0
            and se in {sr for sr, _ in obs.defenders_on_reve_tile(r_num)}
            and obs.alt_reserve > 0
        )
        best_m, best_sc = machines[0], -1e9
        for rm, mt in machines:
            pos, _ret, alt_cnt, _cp, _bx = obs.mach_state(rm, mt)
            if alt_cnt > 0:
                sc = (
                    0.95
                    if (obs.cfg.probe_e1_cumul_alt and ent_on_reve and obs.tour <= 5)
                    else 0.1
                )
            else:
                dr = obs.dernier_rempart(rm) or obs.cfg.p_max
                p_hit, seuil = _landing_and_seuil(obs, rm, pos, col_1_6)
                force = (
                    obs.defenders_on_cell_count(rm, p_hit)
                    + (1 if obs.duel_pos == (rm, p_hit) else 0)
                    + obs.insectes(rm, p_hit)
                )
                sev = _breakthrough_severity(obs, rm, p_hit, mt, dr)
                sc = (0.3 * sev) if (obs.pieges(rm, p_hit) > 0 or force >= seuil) else (2.0 + sev)
            sc += self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc, best_m = sc, (rm, mt)
        return best_m

    def choose_patron_dismantle(
        self, obs: SondeObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        best_sl, best_loss = slots[0], 1e9
        for sl in slots:
            fam, _gov, num = SYNERGY_META[obs.cfg.frontier_slots[sl]]
            if fam == FAMILLE_REVE:
                loss = float(7 - (obs.reve_col(num) or 6)) * 1.4
            elif fam == FAMILLE_CROISSANCE:
                loss = 4.5 if obs.essaim_reserve > 0 else 2.2
            else:
                loss = 3.6 if obs.cfg.etalon else 2.0
            if loss < best_loss:
                best_loss, best_sl = loss, sl
        return best_sl

    def choose_accalmie(
        self, obs: SondeObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        active_g = obs.active_gardiens_count()
        best_opt, best_sc = options[0], 0.25
        for opt in options:
            act = opt[0]
            sc = 0.0
            if act == "PASSER":
                sc = 0.25
            elif act == "ENRACINER_GARDIEN":
                if (
                    obs.cfg.nb_animaux >= 1
                    and not obs.temoin_eveil_couche
                    and (g_rep + 1) >= (obs.cfg.nb_animaux + 1)
                ):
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
                dr_r, dp = int(opt[1]), int(opt[2])
                fut = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                sc = (0.9 + 1.35 * fut + self._p_bonus(obs.cfg, obs.cfg.peuples[dr_r])) if fut > 0.25 else -1.0
            elif act == "DEPLACER_PIEGE_R":
                sr, sp, dr_r, dp = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
                old_v = _next_turn_trap_value(obs, sr, sp, max(0, obs.pieges(sr, sp) - 1))
                new_v = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                gain = new_v - old_v
                sc = (0.8 + 1.35 * gain + self._p_bonus(obs.cfg, obs.cfg.peuples[dr_r])) if gain > 0.85 else -1.0
            elif act == "INFILTRER_SABOTAGE":
                infs = obs.public_infiltrations_count()
                cap = 1 if obs.cfg.n_players == 3 else (obs.cfg.n_players // 2)
                own_t = sum(obs.arbres(obs.observer_seat, p) for p in range(1, obs.cfg.p_max + 1))
                if obs.tour <= 4 and infs < cap and own_t >= 4:
                    sc = 2.6 - 0.3 * infs
                elif obs.tour == 5 and infs == 0 and obs.bag_count <= obs.cfg.n_players + 1 and own_t >= 5:
                    sc = 1.9
                else:
                    sc = -0.5

            if sc > best_sc:
                best_sc, best_opt = sc, opt
        return best_opt


if __name__ == "__main__":
    from campaigns.designs import ALL_394_ORIENTED_ASSISES

    proto: SondeAgent = AttentiveSondeAgent()
    _ = proto
    scores: dict[str, float] = {}
    e2_under = 0
    n_test = 40
    for name, etal, pd, pe1, pe2, rnd, opn in (
        ("RND", False, False, False, False, True, False),
        ("BLANC", False, False, False, False, False, False),
        ("ETALON", True, False, False, False, False, False),
        ("SONDE_D", True, True, False, False, False, False),
        ("SONDE_E1", True, False, True, False, False, False),
        ("SONDE_E2", True, False, False, True, False, False),
        ("OUVERT", True, False, False, False, False, True),
    ):
        tot = 0.0
        for idx in range(n_test):
            a = ALL_394_ORIENTED_ASSISES[(idx * 9) % len(ALL_394_ORIENTED_ASSISES)]
            cfg = SondeConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=20261215,
                rep_id=idx,
                etalon=etal,
                face=1,
                start_bull_pos=2,
                start_abat_pos=3,
                probe_d_oiseau_fin_vague2=pd,
                probe_e1_cumul_alt=pe1,
                probe_e2_piege_libre=pe2,
            )
            st = SondeState(cfg)
            ag: SondeAgent = RandomSondeAgent() if rnd else AttentiveSondeAgent(open_paravents=opn)
            go = play_sonde_game(st, ag, check_invariants=True)
            tot += 100.0 * go.ratio_arbres
            if name == "SONDE_E2":
                e2_under += st.metrics.traps_under_mach
        scores[name] = tot / float(n_test)

    assert scores["BLANC"] > scores["RND"] + 12.0
    assert scores["ETALON"] > scores["BLANC"]
    assert scores["OUVERT"] > scores["ETALON"]
    assert e2_under > 0
    res_s = " | ".join(f"{k}={v:.1f}%" for k, v in scores.items())
    print(f"ETAPE 2/3 OK ({res_s} | Pieges sous machine E2={e2_under}).")
