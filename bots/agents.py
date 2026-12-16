"""Equipes simulees optimisees et sans fuite d'information pour le Coeur V9 scelle et l'Etape 5."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from engine import (
    CARD_NONE,
    CARD_PATRON,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    SYNERGY_META,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    TRACK_LEN,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
    WINDOW_REVE_ETOUFFE,
    WINDOW_REVE_GLISSE,
    CoreAgent,
    CoreConfig,
    CoreState,
    PlayerObs,
    RandomCoreAgent,
    apply_final_repousse,
    close_silence_and_open_paravents,
    get_tile_effect,
    is_saboteur_card,
    list_legal_wave_targets,
    machine_card_code,
    make_obs,
    own_frontier_slots,
    place_wave_pawn,
    run_accalmie,
    run_step3_constructions,
    run_step4_assaut,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
    verb_alterer,
    verb_avancer,
    verb_demonter,
    verb_enraciner,
    verb_etouffer,
    verb_glisser,
    verb_pieger,
    verb_pondre,
    verb_reculer,
    verb_regenerer,
)
from engine.assises import PEUPLE_TO_ID
from engine.rng import (
    SRC_BOT_TIEBREAK,
    SRC_DICE,
    SRC_MACHINE_SHUFFLE,
    rand_below,
    roll_d6,
    shuffle_deterministic,
)

AGENT_KINDS: tuple[str, ...] = (
    "B0_HASARD",
    "B1_MYOPE",
    "B1_5_OCCASIONNEL",
    "B2_BONNE_MUET",
    "B3_EXCELLENTE_MUET",
    "B4_EXCELLENTE_OUVERT",
    "C1_SILO_AVEUGLE",
    "C2_SILO_PRIVE",
    "C4_ATTENTIF_OUVERT",
    "S0_EQUILIBRE",
    "S1_FORET_PURE",
    "S2_RUSH_EVEIL",
    "S3_RUSH_SOMMEIL",
    "S4_CROISSANCE_ESSAIM",
    "S5_SABOTAGE_INTENSIF",
    "S6_CONTROLE_PIEGES_ALT",
)


@dataclass(slots=True)
class _StrikeEst:
    prob: float
    seuil: int
    severity: float
    col_1_6: int


def _landing_on_tactic(
    obs: PlayerObs, r: int, pos: int, tac: str, col_1_6: int = 0
) -> tuple[int, int]:
    dot = obs.cfg.dotation
    if tac == TAC_SUR_PLACE:
        p_hit, raw_s = pos, dot[pos - 1] + 1
    elif tac == TAC_DEVANT:
        nxt = obs.next_boisee_vers_coeur(r, pos)
        p_hit = nxt if nxt is not None else pos
        raw_s = dot[p_hit - 1]
    else:
        assert tac == TAC_AU_LOIN
        p1 = obs.next_boisee_vers_coeur(r, pos)
        if p1 is None:
            p_hit = pos
        else:
            p2 = obs.next_boisee_vers_coeur(r, p1)
            p_hit = p2 if p2 is not None else p1
        raw_s = max(1, dot[p_hit - 1] - 1)
    delta = obs.continuous_seuil_delta(col_1_6, r, p_hit, tac) if col_1_6 > 0 else 0
    return p_hit, max(1, raw_s + delta)


def _landing_and_seuil(
    obs: PlayerObs, r: int, pos: int, col_1_6: int
) -> tuple[int, int]:
    return _landing_on_tactic(obs, r, pos, obs.active_col_tactic(col_1_6), col_1_6)


def _breakthrough_severity(
    obs: PlayerObs, r: int, p_hit: int, mt: int, dr: int
) -> float:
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
            if SYNERGY_META[tid][1] == p_code and obs.slot_status(sl) == STATUS_ACTIVE
        )
        sev += 2.7 + 2.2 * min(1, act_t)
    if empties and obs.nid(r, p_hit) > 0:
        sev += 2.8
    if obs.cfg.nb_animaux >= 1 and not obs.temoin_eveil_couche:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        sev += 0.55 + 0.65 * g_rep
    return sev


def _collect_board_threats(
    obs: PlayerObs, *, ignore_mach: tuple[int, int] | None = None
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

    for r in obs.cfg.ordered_seats():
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
                c_list = (
                    [(dt[0], 1.0)] if len(dt) == 1 else [(dt[0], 0.52), (dt[1], 0.52)]
                )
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
                    _StrikeEst(eff_p, seuil, sev, col_c)
                )
                col_pressure[col_c] += eff_p * sev
    return cell_map, col_pressure


def _local_gardien_trigger_bonus(obs: PlayerObs, trig_1_3: int, ray: int) -> float:
    """Valeur locale exacte des Gardiens actifs du bandeau trig_1_3 couvrant le rayon ray."""
    if obs.cfg.nb_animaux <= 0:
        return 0.0
    bon = 0.0
    for g_num in obs.gardiens_on_trig(trig_1_3):
        tid = f"G{g_num}"
        sl = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == tid), None)
        if sl is None:
            continue
        r0, r1 = obs.cfg.frontier_rays(sl)
        if ray not in (r0, r1):
            continue
        if obs.cfg.tile_spec(tid).effect_kind == "NEUTRE":
            continue
        has_target = any(
            not obs.mach_state(rm, mt)[1]
            and obs.next_boisee_vers_bordure(rm, obs.mach_state(rm, mt)[0]) is not None
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        )
        bon += 0.95 if has_target else 0.25
    return bon


def _expected_bandeau_cadence(obs: PlayerObs, slot_idx: int, trig_1_3: int) -> float:
    """Estime la cadence locale d'allumage d'un bandeau pour choisir un double declencheur."""
    r0, r1 = obs.cfg.frontier_rays(slot_idx)
    p0, p1 = obs.cfg.peuples[r0], obs.cfg.peuples[r1]
    tid = obs.cfg.frontier_slots[slot_idx]
    gov = SYNERGY_META[tid][1]
    s_gov = obs.cfg.seat_of(gov) or obs.observer_seat
    crowd_pen = 0.28 * len(obs.gardiens_on_trig(trig_1_3))

    if trig_1_3 == TRIG_PARADE:
        active_m = sum(
            1
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not obs.mach_state(rm, mt)[1] and obs.mach_state(rm, mt)[2] == 0
        )
        cad = (
            1.05
            + 0.16 * active_m
            + (0.35 if "M" in (p0, p1) else 0.0)
            + (0.28 if "I" in obs.cfg.peuples else 0.0)
        )
        return cad - crowd_pen

    if trig_1_3 == TRIG_FURTIVITE:
        alt_here = sum(
            obs.mach_state(rm, mt)[2]
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not obs.mach_state(rm, mt)[1]
        )
        traps_here = sum(
            obs.pieges(rm, p) for rm in (r0, r1) for p in range(1, obs.cfg.p_max + 1)
        )
        cad = (
            0.55
            + 0.24 * obs.public_infiltrations_count()
            + (0.65 if "R" in obs.cfg.peuples else 0.0)
            + (0.25 if "R" in (p0, p1) else 0.0)
            + (0.45 if "E" in obs.cfg.peuples else 0.0)
            + 0.25 * (alt_here + traps_here)
        )
        return cad - crowd_pen

    unbuilt_gov = sum(
        1
        for sl in own_frontier_slots(s_gov, obs.cfg.n_players)
        if obs.slot_status(sl) == STATUS_A_CONSTRUIRE
    )
    act_reves = sum(1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0)
    time_mult = 1.0 if obs.tour <= 3 else (0.8 if obs.tour == 4 else 0.55)
    cad = time_mult * (
        0.45
        + 0.30 * unbuilt_gov
        + 0.34 * act_reves
        + (0.35 if gov == "O" else 0.0)
        + (0.22 if obs.cfg.nb_oniriques >= 1 else 0.0)
    )
    return cad - crowd_pen


def _free_glide_reach(obs: PlayerObs, start_col: int, steps: int) -> int:
    """Retourne la case atteinte (0 = Repousse) par un Reve glissant de steps crans depuis start_col."""
    cur = start_col
    for _ in range(steps):
        if cur <= 0:
            return 0
        if cur == 1:
            return 0
        if obs.reve_at(cur - 1) == 0:
            cur -= 1
        else:
            break
    return cur


def _next_turn_trap_value(
    obs: PlayerObs, r: int, p: int, traps_here_before: int
) -> float:
    if obs.is_ray_empty(r):
        return 0.0
    dr = obs.dernier_rempart(r)
    if dr is None:
        return 0.0
    next_tacs = [
        obs.cfg.col_tactic(ci, ci <= obs.tour) for ci in range(1, TRACK_LEN + 1)
    ]
    draw_p = min(
        0.88, obs.cfg.n_players / float(max(obs.cfg.n_players, obs.bag_count + 3))
    )

    hit_probs: list[tuple[float, float]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, ret, alt_cnt, _cp, _bx = obs.mach_state(r, mt)
        if ret or alt_cnt >= 2:
            continue
        act_mult = 0.28 if alt_cnt == 1 else 1.0
        cols_hitting = sum(
            1
            for ci, tac in enumerate(next_tacs, 1)
            if _landing_on_tactic(obs, r, pos, tac, ci)[0] == p
        )
        if cols_hitting > 0:
            p_m = draw_p * act_mult * (cols_hitting / 6.0)
            recul_b = 0.9 + 0.5 * _local_gardien_trigger_bonus(obs, TRIG_FURTIVITE, r)
            if obs.next_boisee_vers_bordure(r, p) is None:
                recul_b = 0.2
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


def _apply_standard_tile_option(
    st: CoreState, bot: CoreAgent, opt: tuple[Any, ...]
) -> bool:
    """Applique une option atomique standard sur un clone pour evaluation universelle Etape 5."""
    kind = opt[0]
    if kind == "PASSER":
        return True
    if kind == "RECULER" and len(opt) >= 3:
        verb_reculer(st, bot, int(opt[1]), int(opt[2]), from_gardien=True, track=False)
        return True
    if kind == "AVANCER" and len(opt) >= 4:
        verb_avancer(st, int(opt[1]), int(opt[2]), int(opt[3]), track=False)
        return True
    if kind == "ETOUFFER" and len(opt) >= 3:
        verb_etouffer(st, int(opt[1]), int(opt[2]), track=False)
        return True
    if kind == "ALTERER" and len(opt) >= 3:
        verb_alterer(st, int(opt[1]), int(opt[2]), track=False)
        return True
    if kind == "GLISSER" and len(opt) >= 2:
        verb_glisser(st, int(opt[1]), track=False)
        return True
    if kind == "PONDRE" and len(opt) >= 3:
        k = int(opt[3]) if len(opt) >= 4 else 1
        verb_pondre(st, int(opt[1]), int(opt[2]), k, track=False)
        return True
    if kind == "REGENERER" and len(opt) >= 3:
        k = int(opt[3]) if len(opt) >= 4 else 1
        verb_regenerer(st, int(opt[1]), int(opt[2]), k, track=False)
        return True
    if kind == "PIEGER" and len(opt) >= 3:
        verb_pieger(st, int(opt[1]), int(opt[2]), track=False)
        return True
    if kind == "ENRACINER" and len(opt) >= 2:
        verb_enraciner(st, int(opt[1]), track=False)
        return True
    if kind == "DEMONTER" and len(opt) >= 2:
        verb_demonter(st, int(opt[1]), track=False)
        return True
    return False


@dataclass
class AttentiveCoreAgent:
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salts: list[int] = field(default_factory=lambda: [0] * 6)

    def _jitter(self, obs: PlayerObs, scale: float = 1e-7) -> float:
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        self._salts[pid] = (self._salts[pid] + 1) & 0xFFFF
        val = rand_below(
            1000,
            obs.cfg.exp_seed,
            obs.cfg.rep_id,
            SRC_BOT_TIEBREAK,
            obs.tour,
            pid,
            self._salts[pid],
        )
        return val * scale

    def _p_bonus(self, cfg: CoreConfig, p_code: str) -> float:
        return (6 - cfg.peuple_prio(p_code)) * 1e-5

    def _frontier_can_enter(self, obs: PlayerObs, sl: int) -> bool:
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
        obs: PlayerObs,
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
        c_bon = obs.continuous_defense_bonus(r, p)
        defs_here = obs.defenders_on_cell_count(r, p)
        cur_f = defs_here + b_duel + c_bon + obs.insectes(r, p)
        bring = 2 if can_duel else 1
        strikes = cell_map.get((r, p), [])
        if not strikes:
            base = 0.35 + (0.25 if obs.tour <= 5 else 0.15)
            if "R" in obs.cfg.peuples and obs.tour <= 6:
                dr = obs.dernier_rempart(r)
                if p == dr and any(
                    not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] == p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    base += 0.45
            return base + 0.05 * p + self._p_bonus(obs.cfg, obs.cfg.peuples[r])

        local_parade_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, r)
        gain = 0.0
        for st_e in strikes:
            val = st_e.severity + local_parade_b
            if cur_f >= st_e.seuil:
                gain += st_e.prob * (
                    0.85 if (defs_here + b_duel + c_bon < st_e.seuil) else 0.12
                )
            elif cur_f + bring >= st_e.seuil:
                gain += st_e.prob * val
            elif (is_wave1 or other_main >= 1) and (cur_f + bring + 1 >= st_e.seuil):
                gain += 0.56 * st_e.prob * val
            else:
                gain -= 0.25 * st_e.prob
        return max(0.05, gain) + self._p_bonus(obs.cfg, obs.cfg.peuples[r])

    def _score_frontier(
        self,
        obs: PlayerObs,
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
        motif_b = 0.18 if obs.cfg.tile_spec(tid).repousse_motif in ("[2]", "[1+1]") else 0.08
        has_eff = obs.cfg.tile_spec(tid).effect_kind != "NEUTRE"

        if fam == FAMILLE_CROISSANCE:
            fam_v = (4.6 if has_eff else 3.9) if obs.tour <= 4 else 2.6
        elif fam == FAMILLE_GARDIEN:
            best_cad = max(
                (
                    _expected_bandeau_cadence(obs, sl, t)
                    for t in obs.cfg.allowed_triggers(tid)
                ),
                default=0.8,
            )
            fam_v = (4.15 + 0.22 * best_cad) if has_eff else 3.35
            if not obs.temoin_eveil_couche:
                fam_v += 0.45
        else:
            _g_rep, r_rep, _n_rep = obs.count_rooted_by_family()
            som_b = 0.55 if (obs.cfg.nb_oniriques >= 1 and r_rep >= 1) else 0.0
            fam_v = (
                (4.25 if has_eff else 3.55)
                + (0.50 if "H" in obs.cfg.peuples else 0.0)
                + (0.35 if "E" in obs.cfg.peuples else 0.0)
                + som_b
            )

        early_b = 0.55 if obs.tour <= 3 else (0.15 if obs.tour <= 5 else -0.6)
        if len(defs_f) == 1:
            p_other = defs_f[0][0]
            is_distinct = p_other != obs.observer_seat
            entraide_b = 0.0
            if is_distinct:
                for g_num in obs.gardiens_on_trig(TRIG_ENTRAIDE):
                    g_gov = SYNERGY_META[f"G{g_num}"][1]
                    if g_gov in (
                        obs.cfg.peuples[obs.observer_seat],
                        obs.cfg.peuples[p_other],
                    ):
                        entraide_b += 0.55
            dist_b = (0.75 + entraide_b) if is_distinct else 0.15
            return (
                2.1 + fam_v + early_b + dist_b + motif_b + self._p_bonus(obs.cfg, gov)
            )

        if not is_wave1:
            if (
                other_main < 2
                or half_front > 0
                or (obs.cfg.n_players == 3 and not obs.paravents_ouverts)
            ):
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
            if not any(
                obs.def_public_loc(sp, di)[0] == "MAIN"
                for sp in partners
                for di in (0, 1)
            ):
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
        return (
            fam_v
            + early_b
            + envol_b
            + motif_b
            - 0.35 * half_front
            + self._p_bonus(obs.cfg, gov)
        )

    def _score_reve(
        self,
        obs: PlayerObs,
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
        tid = f"R{r_num}"
        gov = SYNERGY_META[tid][1]
        peuple = obs.cfg.peuples[obs.observer_seat]
        eff_def = get_tile_effect(obs.cfg.tile_spec(tid).effect_kind)
        has_glisse_eff = WINDOW_REVE_GLISSE in eff_def.windows
        has_etouf_eff = WINDOW_REVE_ETOUFFE in eff_def.windows

        tamb_already = obs.tambour_reve == r_num
        can_bring_tamb = peuple == "H" and obs.tambour_reve == 0
        tamb_b = 0.95 if can_bring_tamb else 0.0

        steps_1p = (
            1
            + (1 if has_glisse_eff else 0)
            + (1 if (tamb_already or can_bring_tamb) else 0)
        )
        dst_1p = _free_glide_reach(obs, col_c, steps_1p)
        _g_rep, r_rep, _n_rep = obs.count_rooted_by_family()
        wins_sommeil = (
            not obs.post_early_victory
            and obs.tour <= 6
            and obs.cfg.nb_oniriques >= 1
            and dst_1p == 0
            and (r_rep + 1) >= (obs.cfg.nb_oniriques + 1)
        )

        if len(defs_r) == 0:
            if wins_sommeil:
                return 24.0 + tamb_b + self._p_bonus(obs.cfg, gov)
            roots_b = 2.1 if dst_1p == 0 else (7 - dst_1p) * 0.32
            som_prog = 0.65 if (obs.cfg.nb_oniriques >= 1 and r_rep >= 1) else 0.25
            etouf = (
                0.42 * press
                if (press >= 2.2 and (is_wave1 or other_main >= 1))
                else 0.0
            )
            return (
                3.15 + roots_b + som_prog + tamb_b + etouf + self._p_bonus(obs.cfg, gov)
            )

        # Le Reve porte deja 1 Defenseur : attention a ne pas bloquer une sortie gagnante en Repousse !
        steps_if_etouf = (1 if (has_etouf_eff and obs.cfg.etalon) else 0) + (
            1 if (tamb_already or can_bring_tamb) else 0
        )
        dst_etouf = _free_glide_reach(obs, col_c, steps_if_etouf)
        existing_1p_dst = _free_glide_reach(
            obs, col_c, 1 + (1 if has_glisse_eff else 0) + (1 if tamb_already else 0)
        )
        existing_wins_sommeil = (
            not obs.post_early_victory
            and obs.tour <= 6
            and obs.cfg.nb_oniriques >= 1
            and existing_1p_dst == 0
            and (r_rep + 1) >= (obs.cfg.nb_oniriques + 1)
        )
        if existing_wins_sommeil and dst_etouf > 0 and press >= 0.35:
            return -6.0

        p_other = defs_r[0][0]
        is_distinct = p_other != obs.observer_seat
        entraide_b = 0.0
        if is_distinct:
            for g_num in obs.gardiens_on_trig(TRIG_ENTRAIDE):
                g_gov = SYNERGY_META[f"G{g_num}"][1]
                if g_gov in (peuple, obs.cfg.peuples[p_other]):
                    entraide_b += 0.55
        dist_b = (0.65 + entraide_b) if is_distinct else 0.1
        ent_b = (
            1.15
            if (
                "E" in obs.cfg.peuples
                and obs.alt_reserve > 0
                and ("E" in (peuple, obs.cfg.peuples[p_other]))
            )
            else 0.0
        )
        if wins_sommeil and can_bring_tamb and (press < 0.35 or dst_etouf == 0):
            return 20.0 + dist_b + self._p_bonus(obs.cfg, gov)
        if press >= 1.2:
            return (
                2.4
                + 0.92 * press
                + ent_b
                + tamb_b
                + dist_b
                + self._p_bonus(obs.cfg, gov)
            )
        if can_bring_tamb and dst_1p == 0 and existing_1p_dst > 0:
            return 3.4 + dist_b + self._p_bonus(obs.cfg, gov)
        return 0.95 + tamb_b + dist_b + self._p_bonus(obs.cfg, gov)

    def _eval_wave(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        if not legal:
            return (("PASSER_IMPASSE",), -9.0, False)
        cell_map, col_pressure = _collect_board_threats(obs)
        seat, n = obs.observer_seat, obs.cfg.n_players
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
                    obs,
                    int(tgt[1]),
                    int(tgt[2]),
                    cell_map,
                    is_wave1=is_wave1,
                    other_main=other_main,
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
            elif kind == "REVE":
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
            else:
                sc = -9.0
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc, best_t, comp = sc, tgt, is_c
        return best_t, best_sc, comp

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        seat, n = obs.observer_seat, obs.cfg.n_players
        c, _d1, _d2 = obs.hand_of(seat)
        has_info = False
        if c is not None and 1 <= c <= 12:
            rm, _mt = unpack_machine_card(c)
            has_info = (not is_wave1) or (rm == seat)
        elif c is not None and is_saboteur_card(c):
            has_info = True

        probe: list[tuple[Any, ...]] = [
            ("FORET", seat, p)
            for p in range(1, obs.cfg.p_max + 1)
            if obs.est_boisee(seat, p)
        ]
        raw_slots = tuple(range(2 * n)) if not is_wave1 else own_frontier_slots(seat, n)
        for sl in sorted(raw_slots, key=lambda sl_i: obs.cfg.frontier_slots[sl_i]):
            if (
                obs.slot_status(sl) == STATUS_A_CONSTRUIRE
                and len(obs.defenders_on_frontier(sl)) < 2
            ):
                probe.append(("FRONTIERE", sl))
        for rn in sorted(
            obs.reve_at(ci) for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0
        ):
            if len(obs.defenders_on_reve_tile(rn)) < 2:
                probe.append(("REVE", rn))
        if not probe:
            return (3, 0.1)
        best_t, best_sc, completes = self._eval_wave(
            obs, tuple(probe), is_wave1=is_wave1
        )
        if completes:
            return (2, max(0.1, best_sc))
        if has_info or (best_t[0] in ("FRONTIERE", "REVE") and best_sc >= 3.8):
            return (1, max(0.1, best_sc))
        return (2, best_sc) if best_sc >= 4.2 else (3, max(0.05, best_sc))

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        return self._eval_wave(obs, legal, is_wave1=is_wave1)[0]

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        cell_map, _cp = _collect_board_threats(obs)
        has_other_main = any(
            obs.def_public_loc(obs.observer_seat, di)[0] == "MAIN" for di in (0, 1)
        )
        thresh = 0.9 if has_other_main else 0.05
        defs_here = obs.defenders_on_cell_count(r, p) + obs.continuous_defense_bonus(
            r, p
        )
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

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        _ = (obs, r_num)
        return True

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        s0, s1 = pairs[0]
        t0, t1 = obs.cfg.frontier_slots[s0], obs.cfg.frontier_slots[s1]
        f0, f1 = SYNERGY_META[t0][0], SYNERGY_META[t1][0]
        if f1 == FAMILLE_GARDIEN and f0 != FAMILLE_GARDIEN:
            return pairs[1]
        if (
            f0 == FAMILLE_GARDIEN
            and f1 == FAMILLE_GARDIEN
            and TRIG_ENTRAIDE in obs.cfg.allowed_triggers(t1)
            and TRIG_ENTRAIDE not in obs.cfg.allowed_triggers(t0)
        ):
            return pairs[1]
        return pairs[0]

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        return max(
            triggers,
            key=lambda t: (_expected_bandeau_cadence(obs, slot_idx, t), -t),
        )

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        cell_map, _cp = _collect_board_threats(obs)
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            dr = obs.dernier_rempart(r)
            vital = obs.arbres(r, p) + obs.souches(r, p)
            risk = sum(st_e.prob * st_e.severity for st_e in cell_map.get((r, p), []))
            sc = (
                1.2 * vital
                - 0.9 * risk
                + (-1.8 if p == dr else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[r])
            )
            if sc > best_sc:
                best_sc, best_c = sc, (r, p)
        return best_c

    def choose_gardien_effect(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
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

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        if all(o[0] in ("PASSER", "RECULER") for o in options):
            return self.choose_gardien_effect(obs, tile_id, options)
        if window == "NID_ECLOSION" and all(
            o[0] == "PONDRE" and len(o) == 3 for o in options
        ):
            cells = tuple((int(o[1]), int(o[2])) for o in options)
            rc, pc = self.choose_eclosion_cell(obs, int(tile_id[1:]), cells)
            return ("PONDRE", rc, pc)
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        base_sim = reconstruct_belief_state(obs, 700 + (self._salts[pid] & 0x3F))
        best_opt, best_val = options[0], -1e9
        for opt in options:
            sim_o = base_sim.clone()
            if _apply_standard_tile_option(sim_o, self, opt):
                v = evaluate_post_turn_state(sim_o) + self._jitter(obs)
                if v > best_val:
                    best_val, best_opt = v, opt
        return best_opt

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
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
            defs = (
                obs.defenders_on_cell_count(rm, p_hit)
                + b_duel
                + obs.continuous_defense_bonus(rm, p_hit)
            )
            ins = obs.insectes(rm, p_hit)

            same_cell_oth = cell_map_oth.get((rm, p_hit), [])
            same_col_unprot_loss = 0.0
            for (ry, py), lst in cell_map_oth.items():
                for e in lst:
                    if e.col_1_6 == d:
                        f_o = (
                            obs.defenders_on_cell_count(ry, py)
                            + (1 if obs.duel_pos == (ry, py) else 0)
                            + obs.continuous_defense_bonus(ry, py)
                            + obs.insectes(ry, py)
                        )
                        if obs.pieges(ry, py) == 0 and f_o < e.seuil:
                            same_col_unprot_loss = max(
                                same_col_unprot_loss, e.prob * e.severity
                            )

            r_here = obs.reve_at(d)
            if r_here > 0 and len(obs.defenders_on_reve_tile(r_here)) >= 2:
                safety = (
                    15.0
                    + (2.0 if "E" in obs.cfg.peuples else 0.0)
                    - same_col_unprot_loss
                )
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
                par_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, rm)
                safety = 8.0 + par_b - 0.7 * ins_used - oth_loss
            else:
                safety = -our_sev

            if safety > best_sc:
                best_sc, best_d = safety, d
        return best_d

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        best_t, best_sc = targets[0], -1e9
        for rm, mt in targets:
            pos, _ret, alt_cnt, col_m, _bx = obs.mach_state(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            active_b = (
                1.4 if (col_m > 0 and alt_cnt == 0) else (-0.8 if alt_cnt > 0 else 0.0)
            )
            furt_b = _local_gardien_trigger_bonus(obs, TRIG_FURTIVITE, rm)
            sc = (
                1.0 * pos
                + active_b
                + furt_b
                + (1.5 if pos == dr else 0.0)
                + (1.2 if obs.patron_ray == rm else 0.0)
                + (0.5 if mt == MACHINE_ABATTEUSE else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc, best_t = sc, (rm, mt)
        return best_t

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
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
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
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
                sc = 0.95 if (ent_on_reve and obs.tour <= 5) else 0.1
            else:
                dr = obs.dernier_rempart(rm) or obs.cfg.p_max
                p_hit, seuil = _landing_and_seuil(obs, rm, pos, col_1_6)
                force = (
                    obs.defenders_on_cell_count(rm, p_hit)
                    + (1 if obs.duel_pos == (rm, p_hit) else 0)
                    + obs.continuous_defense_bonus(rm, p_hit)
                    + obs.insectes(rm, p_hit)
                )
                sev = _breakthrough_severity(obs, rm, p_hit, mt, dr)
                sc = (
                    (0.3 * sev)
                    if (obs.pieges(rm, p_hit) > 0 or force >= seuil)
                    else (2.0 + sev)
                )
            sc += self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc, best_m = sc, (rm, mt)
        return best_m

    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        best_sl, best_loss = slots[0], 1e9
        for sl in slots:
            tid = obs.cfg.frontier_slots[sl]
            fam, _gov, num = SYNERGY_META[tid]
            if fam == FAMILLE_REVE:
                loss = float(7 - (obs.reve_col(num) or 6)) * 1.4
            elif fam == FAMILLE_CROISSANCE:
                loss = 4.5 if obs.essaim_reserve > 0 else 2.2
            else:
                loss = 3.6 if obs.cfg.tile_spec(tid).effect_kind != "NEUTRE" else 2.0
            if loss < best_loss:
                best_loss, best_sl = loss, sl
        return best_sl

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        best_opt, best_sc = options[0], 0.25

        for opt in options:
            act = opt[0]
            sc = 0.0
            if act == "PASSER":
                sc = 0.25
            elif act == "ENRACINER_GARDIEN":
                sl_g = int(opt[1])
                tid_g = obs.cfg.frontier_slots[sl_g]
                g_num = SYNERGY_META[tid_g][2]
                has_eff = obs.cfg.tile_spec(tid_g).effect_kind != "NEUTRE"
                arrows = (
                    2
                    if obs.cfg.tile_spec(tid_g).repousse_motif in ("[2]", "[1+1]")
                    else 1
                )
                if (
                    not obs.post_early_victory
                    and obs.cfg.nb_animaux >= 1
                    and not obs.temoin_eveil_couche
                    and (g_rep + 1) >= (obs.cfg.nb_animaux + 1)
                ):
                    sc = 50.0
                elif not has_eff or obs.tour >= 5:
                    sc = 5.3 + 0.3 * arrows
                elif obs.tour == 4:
                    bandeau = obs.gardien_bandeau_of(g_num) or 1
                    cad = _expected_bandeau_cadence(obs, sl_g, bandeau)
                    if (
                        obs.active_gardiens_count() >= 2
                        or cad < 0.85
                        or not obs.temoin_eveil_couche
                    ):
                        sc = 3.7 + 0.3 * arrows - 0.35 * cad
                    else:
                        sc = 1.4
                else:
                    sc = (
                        1.8
                        if (
                            not obs.temoin_eveil_couche
                            and (g_rep + 2) >= (obs.cfg.nb_animaux + 1)
                        )
                        else 0.1
                    )
            elif act == "ENRACINER_NID":
                sl_n = int(opt[1])
                tid_n = obs.cfg.frontier_slots[sl_n]
                arrows_n = (
                    2
                    if obs.cfg.tile_spec(tid_n).repousse_motif in ("[2]", "[1+1]")
                    else 1
                )
                if obs.tour >= 6 or obs.essaim_reserve == 0:
                    sc = 4.8 + 0.5 * arrows_n
                elif obs.tour == 5 and obs.essaim_reserve <= 1:
                    sc = 3.4 + 0.4 * arrows_n
                else:
                    sc = 0.1
            elif act == "POSER_PIEGE_R":
                dr_r, dp = int(opt[1]), int(opt[2])
                fut = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                sc = (
                    (0.9 + 1.35 * fut + self._p_bonus(obs.cfg, obs.cfg.peuples[dr_r]))
                    if fut > 0.25
                    else -1.0
                )
            elif act == "DEPLACER_PIEGE_R":
                sr, sp, dr_r, dp = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
                old_v = _next_turn_trap_value(
                    obs, sr, sp, max(0, obs.pieges(sr, sp) - 1)
                )
                new_v = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                gain = new_v - old_v
                sc = (
                    (0.8 + 1.35 * gain + self._p_bonus(obs.cfg, obs.cfg.peuples[dr_r]))
                    if gain > 0.85
                    else -1.0
                )
            elif act == "INFILTRER_SABOTAGE":
                infs = obs.public_infiltrations_count()
                cap = 1 if obs.cfg.n_players == 3 else (obs.cfg.n_players // 2)
                own_t = sum(
                    obs.arbres(obs.observer_seat, p)
                    for p in range(1, obs.cfg.p_max + 1)
                )
                if obs.tour <= 4 and infs < cap and own_t >= 4:
                    sc = 2.6 - 0.3 * infs
                elif (
                    obs.tour == 5
                    and infs == 0
                    and obs.bag_count <= obs.cfg.n_players + 1
                    and own_t >= 5
                ):
                    sc = 1.9
                else:
                    sc = -0.5

            if sc > best_sc:
                best_sc, best_opt = sc, opt
        return best_opt


@dataclass
class MyopicCoreAgent(AttentiveCoreAgent):
    """Equipe debutante « pompier » reactive sans lecture des deplacements ni constructions."""

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        if not legal:
            return ("PASSER_IMPASSE",)
        best_t, best_sc = legal[0], -1e9
        for tgt in legal:
            kind = tgt[0]
            if kind == "FORET":
                r, p = int(tgt[1]), int(tgt[2])
                m_here = sum(
                    1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] == p
                )
                defs = obs.defenders_on_cell_count(r, p) + obs.insectes(r, p)
                sc = (
                    3.4 if (m_here > 0 and defs < obs.cfg.dotation[p - 1]) else 0.4
                ) + 0.12 * p
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                if not self._frontier_can_enter(obs, sl):
                    sc = -8.0
                else:
                    defs_f = len(obs.defenders_on_frontier(sl))
                    sc = 3.0 if defs_f == 1 else (1.7 if obs.tour <= 2 else 0.6)
            else:
                rn = int(tgt[1])
                sc = 2.5 if len(obs.defenders_on_reve_tile(rn)) == 0 else 1.2
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc, best_t = sc, tgt
        return best_t

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = (obs, card)
        return dice[0]

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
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
class OccasionalCoreAgent(AttentiveCoreAgent):
    """Joueurs occasionnels : batissent quelques alliances et anticipent avec imprecisions humaines."""

    silo_wave_snapshot: bool = True

    def _eval_wave(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        if not legal:
            return (("PASSER_IMPASSE",), -9.0, False)
        cell_map, col_pressure = _collect_board_threats(obs)
        seat, n = obs.observer_seat, obs.cfg.n_players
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
                    obs,
                    int(tgt[1]),
                    int(tgt[2]),
                    cell_map,
                    is_wave1=is_wave1,
                    other_main=other_main,
                )
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                is_c = len(obs.defenders_on_frontier(sl)) == 1
                sc = 0.85 * self._score_frontier(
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
                sc = 0.85 * self._score_reve(
                    obs,
                    rn,
                    col_pressure[col_c] if col_c is not None else 0.0,
                    is_wave1=is_wave1,
                    other_main=other_main,
                )
            # Bruit de jugement humain (~0 a 4.2 points) simulant des lectures approximatives
            sc += self._jitter(obs, scale=4.2e-3)
            if sc > best_sc:
                best_sc, best_t, comp = sc, tgt, is_c
        return best_t, best_sc, comp


@dataclass
class DoctrineCoreAgent(AttentiveCoreAgent):
    """Doctrines strategiques S0..S6 pour l'audit de pluralite et d'anti-hegemonie."""

    doctrine: str = "S0_EQUILIBRE"

    def _score_forest(
        self,
        obs: PlayerObs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEst]],
        *,
        is_wave1: bool,
        other_main: int,
    ) -> float:
        base = super()._score_forest(
            obs, r, p, cell_map, is_wave1=is_wave1, other_main=other_main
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

    def _score_frontier(
        self,
        obs: PlayerObs,
        sl: int,
        *,
        is_wave1: bool,
        other_main: int,
        half_front: int,
        own_fire: float,
    ) -> float:
        if self.doctrine == "S1_FORET_PURE":
            return -15.0
        base = super()._score_frontier(
            obs,
            sl,
            is_wave1=is_wave1,
            other_main=other_main,
            half_front=half_front,
            own_fire=own_fire,
        )
        if base < -2.0:
            return base
        fam = SYNERGY_META[obs.cfg.frontier_slots[sl]][0]
        if self.doctrine == "S2_RUSH_EVEIL":
            return base + (3.4 if fam == FAMILLE_GARDIEN else -0.9)
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return base + (3.8 if fam == FAMILLE_REVE else -0.8)
        if self.doctrine == "S4_CROISSANCE_ESSAIM":
            return base + (3.8 if fam == FAMILLE_CROISSANCE else -0.6)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and fam == FAMILLE_REVE:
            return base + 1.6
        return base

    def _score_reve(
        self,
        obs: PlayerObs,
        r_num: int,
        press: float,
        *,
        is_wave1: bool,
        other_main: int,
    ) -> float:
        base = super()._score_reve(
            obs, r_num, press, is_wave1=is_wave1, other_main=other_main
        )
        if base < -5.0:
            return base
        if self.doctrine == "S1_FORET_PURE":
            return -12.0
        n_defs = len(obs.defenders_on_reve_tile(r_num))
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return (base + 3.6) if n_defs == 0 else (base - 3.2)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and n_defs == 1:
            return base + 2.8
        return base

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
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
        return super().choose_accalmie(obs, options)


def reconstruct_belief_state(obs: PlayerObs, sample_salt: int) -> CoreState:
    """Reconstruit un etat CoreState honnete depuis les seules methodes publiques de PlayerObs."""
    cfg = obs.cfg
    n = cfg.n_players
    sim = CoreState(cfg)
    sim.tour = obs.tour
    sim.etape = obs.etape
    sim.paravents_ouverts = obs.paravents_ouverts
    sim.post_early_victory = obs.post_early_victory
    sim.patron_ray = obs.patron_ray
    sim.duel_pos = obs.duel_pos
    sim.tambour_reve = obs.tambour_reve
    sim.temoin_eveil_couche = obs.temoin_eveil_couche
    sim.r_trap_reserve = obs.r_trap_reserve
    sim.alt_reserve = obs.alt_reserve
    sim.essaim_reserve = obs.essaim_reserve

    for ti in range(3):
        sim.gardiens_by_trig[ti] = list(obs.gardiens_on_trig(ti + 1))
    for ci in range(TRACK_LEN):
        sim.col_flipped[ci] = obs.col_flipped(ci + 1)
        sim.reve_by_col[ci] = obs.reve_at(ci + 1)
    for sl in range(2 * n):
        sim.slot_status[sl] = obs.slot_status(sl)

    for r in range(n):
        for p in range(1, cfg.p_max + 1):
            sim.arbres[r][p - 1] = obs.arbres(r, p)
            sim.souches[r][p - 1] = obs.souches(r, p)
            sim.insectes[r][p - 1] = obs.insectes(r, p)
            sim.pieges[r][p - 1] = obs.pieges(r, p)
            sim.nids[r][p - 1] = obs.nid(r, p)

    seats_ord = cfg.ordered_seats()
    accounted_machines: set[int] = set()
    bag_only_cards: list[int] = []
    for r in seats_ord:
        ray_empty = obs.is_ray_empty(r)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, ret, alt_c, col_p, box = obs.mach_state(r, mt)
            sim.mach_pos[r][mt] = pos
            sim.mach_retired[r][mt] = ret
            sim.mach_alt[r][mt] = alt_c
            sim.mach_col[r][mt] = col_p
            sim.mach_boxed[r][mt] = box
            mc = machine_card_code(r, mt)
            if col_p > 0 or box:
                accounted_machines.add(mc)
            elif ray_empty:
                accounted_machines.add(mc)
                bag_only_cards.append(mc)

    infil_pawns: list[tuple[int, int]] = []
    for s in seats_ord:
        for di in (0, 1):
            loc = obs.def_public_loc(s, di)
            if loc[0] == "EN_INFILTRATION":
                infil_pawns.append((s, di))
                sim.def_loc[s][di] = ("SAC", 0, 0)
            else:
                sim.def_loc[s][di] = loc

    accounted_sabs: set[int] = set()
    hidden_seats: list[int] = []
    for s in seats_ord:
        c_h, d1_h, d2_h = obs.hand_of(s)
        if c_h == -1:
            hidden_seats.append(s)
            sim.hand_card[s] = CARD_NONE
            sim.hand_d1[s] = sim.hand_d2[s] = 0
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
        for r in seats_ord
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if machine_card_code(r, mt) not in accounted_machines
    ]
    for os_i, od_i in infil_pawns:
        sc_code = saboteur_card_code(os_i, od_i)
        if sc_code not in accounted_sabs:
            hand_unseen.append(sc_code)

    seed_b = cfg.exp_seed ^ (
        0x5A170 + PEUPLE_TO_ID[cfg.peuples[obs.observer_seat]] * 97
    )
    shuf_unseen = shuffle_deterministic(
        hand_unseen, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 80 + sample_salt
    )
    for idx_h, s_h in enumerate(hidden_seats):
        dealt = shuf_unseen[idx_h]
        sim.hand_card[s_h] = dealt
        if is_saboteur_card(dealt):
            os_i, od_i = unpack_saboteur_card(dealt)
            sim.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
            sim.hand_d1[s_h] = sim.hand_d2[s_h] = 0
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
                if (p_code == "O" and not obs.paravents_ouverts)
                else 0
            )

    rem_bag = list(shuf_unseen[len(hidden_seats) :]) + bag_only_cards
    if obs.patron_ray is None:
        rem_bag.append(CARD_PATRON)
    sim.bag = shuffle_deterministic(
        rem_bag, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 140 + sample_salt
    )
    return sim


def evaluate_post_turn_state(st: CoreState) -> float:
    cfg = st.cfg
    tree_pct = 100.0 / float(cfg.total_init_trees)
    g_rep, r_rep, _n_rep = st.count_rooted_by_family()
    ev_ok = (
        not st.post_early_victory
        and not st.temoin_eveil_couche
        and g_rep >= cfg.nb_animaux + 1
    )
    som_ok = not st.post_early_victory and r_rep >= cfg.nb_oniriques + 1
    if ev_ok or som_ok or st.tour >= 7 or all(st.col_flipped):
        snap = st.clone()
        go = apply_final_repousse(snap)
        early_b = (2.2 * (7 - st.tour) + 2.5) if (ev_ok or som_ok) else 0.0
        return 100.0 * go.ratio_arbres + early_b

    quotas = [0] * cfg.n_players
    for sl, st_code in enumerate(st.slot_status):
        if st_code == STATUS_REPOUSSE:
            motif = cfg.tile_spec(cfg.frontier_slots[sl]).repousse_motif
            r_o, r_v = cfg.frontier_rays(sl)
            quotas[r_o] += 2 if motif == "[2]" else 1
            if motif == "[1+1]":
                quotas[r_v] += 1

    proj_rep = extra_stumps = 0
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
    eff_pct = (st.total_arbres() + proj_rep) * tree_pct
    val = eff_pct - 2.0 * rem_t + 0.14 * extra_stumps * tree_pct

    act_g_with_eff = sum(
        1
        for gl in st.gardiens_by_trig
        for gn in gl
        if cfg.tile_spec(f"G{gn}").effect_kind != "NEUTRE"
    )
    act_g_neutre = sum(len(x) for x in st.gardiens_by_trig) - act_g_with_eff
    val += (
        act_g_with_eff * (0.48 * rem_t + 0.65) + act_g_neutre * (0.18 * rem_t + 0.55)
    ) * tree_pct

    act_nids = sum(
        1 for r in range(cfg.n_players) for pi in range(cfg.p_max) if st.nids[r][pi] > 0
    )
    val += (
        act_nids
        * ((0.55 if cfg.etalon else 0.38) * min(rem_t, st.essaim_reserve) + 0.55)
        * tree_pct
    )

    for ci, rn in enumerate(st.reve_by_col):
        if rn > 0:
            val += (0.45 * (6 - ci) + 0.25 * rem_t) * tree_pct

    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
        val += 1.6 * g_rep + 0.6 * (act_g_with_eff + act_g_neutre)
    if cfg.nb_oniriques >= 1:
        val += 1.8 * r_rep + (2.6 if r_rep >= cfg.nb_oniriques else 0.0)

    val += 0.50 * sum(sum(row) for row in st.insectes) * tree_pct
    for r in cfg.ordered_seats():
        if st.is_ray_empty(r):
            val -= 1.4 * tree_pct
            continue
        dr = st.dernier_rempart(r) or cfg.p_max
        for p in range(1, cfg.p_max + 1):
            tr = st.pieges[r][p - 1]
            if tr > 0:
                has_m = any(
                    not st.mach_retired[r][mt] and st.mach_pos[r][mt] <= p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                )
                val += (0.78 if has_m else 0.30) * min(2, tr) * tree_pct
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.mach_retired[r][mt]:
                val += 0.72 * st.mach_alt[r][mt] * tree_pct
                pos = st.mach_pos[r][mt]
                val += (0.24 * (dr - pos) - (0.50 if pos == dr else 0.0)) * tree_pct

    sabs_bag = sum(1 for c in st.bag if is_saboteur_card(c))
    val += 0.22 * min(rem_t, 3) * sabs_bag * tree_pct
    if cfg.n_players == 3 and sabs_bag >= 2:
        val -= 1.1 * tree_pct
    return val


def simulate_turn_to_step5(
    st: CoreState, bot: CoreAgent, *, currently_in_wave1: bool
) -> float:
    seats_ord = st.cfg.ordered_seats()
    if st.etape == 2 and not st.paravents_ouverts:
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
            for tick in (1, 2, 3):
                if not rem:
                    break
                ready: list[tuple[int, int, int, int]] = []
                for s in rem:
                    tk, urg = bot.seat_wave_priority(
                        make_obs(st, s, bot), is_wave1=is_w1
                    )
                    if tk <= tick or tick == 3:
                        ready.append(
                            (
                                tick,
                                -round(urg * 1_000_000),
                                st.cfg.peuple_prio(st.cfg.peuples[s]),
                                s,
                            )
                        )
                ready.sort()
                for _tk, _nu, _pr, s in ready:
                    leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                    if leg:
                        tgt = bot.choose_wave_target(
                            make_obs(st, s, bot), leg, is_wave1=is_w1
                        )
                        place_wave_pawn(st, s, tgt, bot, is_wave1=is_w1, track=False)
                    rem.remove(s)
        close_silence_and_open_paravents(st, bot, track=False)

    if st.etape <= 3:
        run_step3_constructions(st, bot, track=False)
    if st.etape <= 4:
        run_step4_assaut(st, bot, track=False)
    st.etape = 5
    if st.tour < 7 and not all(st.col_flipped):
        run_accalmie(st, bot, track=False)
    return evaluate_post_turn_state(st)


@dataclass
class ExpertRolloutCoreAgent(AttentiveCoreAgent):
    """Excellente equipe (B3/B4) avec anticipation honnete d'1 tour sans fuite d'information."""

    n_samples: int = 2
    max_cands: int = 2
    cand_margin: float = 2.2
    _roll_steps: list[int] = field(default_factory=lambda: [0] * 6)

    def _fast_partner(self) -> AttentiveCoreAgent:
        return AttentiveCoreAgent(open_paravents=self.open_paravents)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        if not legal:
            return ("PASSER_IMPASSE",)
        if len(legal) == 1:
            return legal[0]

        scored: list[tuple[float, tuple[Any, ...]]] = []
        for tgt in legal:
            _, sc_1, _ = self._eval_wave(obs, (tgt,), is_wave1=is_wave1)
            scored.append((sc_1, tgt))
        scored.sort(key=lambda it: it[0], reverse=True)

        top_prior = scored[0][0]
        cands = [
            tgt
            for sc_v, tgt in scored[: self.max_cands]
            if (top_prior - sc_v) <= self.cand_margin
        ]
        if len(cands) <= 1:
            return scored[0][1]

        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        self._roll_steps[pid] = (self._roll_steps[pid] + 1) & 0x7FFF
        step_p = self._roll_steps[pid]
        f_bot = self._fast_partner()
        k_eff = 1 if self.open_paravents else self.n_samples
        totals = [0.0] * len(cands)
        for k_i in range(k_eff):
            base_sim = reconstruct_belief_state(obs, step_p * 4 + k_i)
            for c_idx, cand in enumerate(cands):
                sim_c = base_sim.clone()
                place_wave_pawn(
                    sim_c,
                    obs.observer_seat,
                    cand,
                    f_bot,
                    is_wave1=is_wave1,
                    track=False,
                )
                totals[c_idx] += simulate_turn_to_step5(
                    sim_c, f_bot, currently_in_wave1=is_wave1
                )

        prior_map = {tgt: sc_v for sc_v, tgt in scored[: self.max_cands]}
        best_idx, best_val = 0, -1e9
        for c_idx, cand in enumerate(cands):
            v = (totals[c_idx] / float(k_eff)) + 0.45 * prior_map[cand]
            if v > best_val:
                best_val, best_idx = v, c_idx
        return cands[best_idx]

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        f_bot = self._fast_partner()
        k_eff = 1 if self.open_paravents else self.n_samples
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        totals = [0.0, 0.0]
        for k_i in range(k_eff):
            base_sim = reconstruct_belief_state(
                obs, 500 + self._roll_steps[pid] * 2 + k_i
            )
            for d_idx, d in enumerate(dice):
                sim_d = base_sim.clone()
                sim_d.hand_card[obs.observer_seat] = card
                sim_d.hand_d1[obs.observer_seat] = d
                sim_d.hand_d2[obs.observer_seat] = 0
                sim_d.paravents_ouverts = True
                sim_d.etape = 3
                totals[d_idx] += simulate_turn_to_step5(
                    sim_d, f_bot, currently_in_wave1=False
                )
        return dice[0] if totals[0] >= totals[1] else dice[1]


def make_agent(kind: str) -> CoreAgent:
    if kind == "B0_HASARD":
        return RandomCoreAgent()
    if kind == "B1_MYOPE":
        return MyopicCoreAgent()
    if kind == "B1_5_OCCASIONNEL":
        return OccasionalCoreAgent()
    if kind == "B2_BONNE_MUET":
        return AttentiveCoreAgent()
    if kind == "B3_EXCELLENTE_MUET":
        return ExpertRolloutCoreAgent(open_paravents=False, n_samples=2)
    if kind == "B4_EXCELLENTE_OUVERT":
        return ExpertRolloutCoreAgent(open_paravents=True, n_samples=1)
    if kind == "C1_SILO_AVEUGLE":
        return AttentiveCoreAgent(blind_all_paravents=True, silo_wave_snapshot=True)
    if kind == "C2_SILO_PRIVE":
        return AttentiveCoreAgent(blind_all_paravents=False, silo_wave_snapshot=True)
    if kind == "C4_ATTENTIF_OUVERT":
        return AttentiveCoreAgent(open_paravents=True)
    if kind.startswith("S"):
        return DoctrineCoreAgent(doctrine=kind)
    raise ValueError(f"Agent inconnu: {kind}")
