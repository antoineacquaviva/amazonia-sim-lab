"""Orchestrateur Etape 3 / Passe 2 : echelle d'equipes, 5 regimes de paravents & 7 voies strategiques."""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import os
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from campaigns.designs import ALL_394_ORIENTED_ASSISES
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
)
from engine.rng import (
    SRC_DICE,
    SRC_MACHINE_SHUFFLE,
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
    PEUPLE_DRAW_PRIORITY,
    PEUPLE_TO_ID,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    V9_TRIG_ENTRAIDE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_PARADE,
    V9_TRIG_TO_CASES,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
    v9_gardien_trigger_of_tile,
)
from sim_v92.bot_v92 import AttentiveV92Agent
from sim_v92.engine_v92 import (
    RandomLegalV92Agent,
    V92Agent,
    V92Obs,
    apply_final_repousse_v92,
    fire_trigger_v92,
    is_tile_placeable_v92,
    list_accalmie_options_v92,
    list_legal_wave_targets_v92,
    list_nid_parcels_v92,
    make_obs,
    ordered_seats_m_to_o,
    play_v92_game,
)
from sim_v92.state_v92 import (
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    V92Config,
    V92State,
)

EXP_SEED_PASSE2: int = 20261213
PEUPLES_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
FORMATS_N: tuple[int, ...] = (3, 4, 5, 6)
ASSISES_COUNT_BY_N: dict[int, int] = {3: 40, 4: 90, 5: 144, 6: 120}


@dataclass
class MyopicV92Agent(AttentiveV92Agent):
    """Equipe debutante reactive : defend les cases deja occupees par une machine sans anticiper."""

    def seat_wave_priority(self, obs: V92Obs, *, is_wave1: bool) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: V92Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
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
                col_c = int(tgt[1])
                sc = 2.6 if len(obs.defenders_on_reve(col_c)) == 0 else 1.2
            else:
                sc = -5.0
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc = sc
                best_t = tgt
        return best_t

    def choose_oiseau_die(self, obs: V92Obs, card: int, dice: tuple[int, int]) -> int:
        _ = (obs, card)
        return dice[0]

    def choose_accalmie(
        self, obs: V92Obs, options: tuple[tuple[Any, ...], ...]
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
class DoctrineV92Agent(AttentiveV92Agent):
    """Variantes de doctrines strategiques S1..S6 pour l'audit de pluralite et d'anti-hegemonie."""

    doctrine: str = "S0_EQUILIBRE"

    def _score_forest_cell(
        self,
        obs: V92Obs,
        r: int,
        p: int,
        cell_map: Any,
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
        obs: V92Obs,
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

    def _score_reve_col(
        self,
        obs: V92Obs,
        col_c: int,
        col_pressure: list[float],
        *,
        is_wave1: bool,
        other_pawns_in_main: int,
    ) -> float:
        base = super()._score_reve_col(
            obs,
            col_c,
            col_pressure,
            is_wave1=is_wave1,
            other_pawns_in_main=other_pawns_in_main,
        )
        if base < -5.0:
            return base
        if self.doctrine == "S1_FORET_PURE":
            return -12.0
        n_defs = len(obs.defenders_on_reve(col_c))
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return (base + 3.2) if n_defs == 0 else (base - 2.4)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and n_defs == 1:
            return base + 2.8
        return base

    def choose_tambour(self, obs: V92Obs, placed_target: tuple[Any, ...]) -> bool:
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return True
        return super().choose_tambour(obs, placed_target)

    def choose_accalmie(
        self, obs: V92Obs, options: tuple[tuple[Any, ...], ...]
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
                    pa = int(opt[2])
                    sc = 2.0 + 0.5 * pa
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


def reconstruct_belief_state(obs: V92Obs, sample_salt: int) -> V92State:
    """Reconstruit un etat V92State 100 % honnete uniquement depuis les methodes publiques de V92Obs."""
    cfg = obs.cfg
    n = cfg.n_players
    sim = V92State(cfg)
    sim.tour = obs.tour
    sim.etape = obs.etape
    sim.setup_done = True
    sim.paravents_ouverts = obs.paravents_ouverts
    sim.post_early_victory = obs.post_early_victory
    sim.patron_ray = obs.patron_ray
    sim.vigie_ray = obs.vigie_ray
    sim.duel_pos = obs.duel_pos
    sim.tambour = obs.tambour
    sim.temoin_eveil_couche = obs.temoin_eveil_couche
    sim.r_trap_reserve = obs.r_trap_reserve
    sim.alt_reserve = obs.alt_reserve
    sim.essaim_reserve = obs.essaim_reserve

    for ci in range(TRACK_LEN):
        sim.col_flipped[ci] = obs.col_flipped(ci + 1)
        sim.piste_gardiens[ci] = obs.gardien_at(ci + 1)
        sim.piste_reves[ci] = obs.reve_at(ci + 1)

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

    hand_unseen: list[int] = []
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mc = machine_card_code(r, mt)
            if mc not in accounted_machines:
                hand_unseen.append(mc)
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


def evaluate_post_turn_state(st: V92State) -> float:
    """Evalue l'etat du plateau a la fin de l'Accalmie (echelle : % de foret sauvee)."""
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
        go = apply_final_repousse_v92(snap)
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

    act_g = sum(1 for gn, _tl in st.piste_gardiens if gn > 0)
    val += act_g * ((1.25 if cfg.etalon else 0.55) * rem_t + 1.1)

    act_nids = sum(
        1 for r in range(cfg.n_players) for p_i in range(cfg.p_max) if st.nids[r][p_i] > 0
    )
    val += act_nids * (
        (1.35 if cfg.etalon else 0.9) * min(rem_t, st.essaim_reserve) + 1.1
    )

    for ci in range(TRACK_LEN):
        if st.piste_reves[ci] > 0:
            val += 1.05 * (6 - ci) + 0.6 * rem_t

    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
        val += 2.3 * g_rep + 1.0 * act_g
    if cfg.nb_oniriques >= 1:
        val += 2.2 * r_rep + (3.2 if r_rep >= cfg.nb_oniriques else 0.0)

    ins_board = sum(sum(row) for row in st.insectes)
    val += 1.1 * ins_board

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


def _local_place_wave_pawn_p3(
    st: V92State, seat: int, target: tuple[Any, ...], *, is_wave1: bool, agent: V92Agent
) -> None:
    d_i = next((i for i in (0, 1) if st.def_loc[seat][i][0] == "MAIN"), None)
    if d_i is None or target[0] == "PASSER_IMPASSE":
        return
    _ = is_wave1
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    if target[0] == "FORET":
        r, p = int(target[1]), int(target[2])
        st.def_loc[seat][d_i] = ("FORET", r, p)
        if peuple == "M" and st.duel_pos is None:
            d_opts = (("PASSER",), ("POSER_DUEL", r, p))
            ch_d = agent.choose_duel(make_obs(st, seat, agent), target, d_opts)
            if ch_d[0] == "POSER_DUEL":
                st.duel_pos = (r, p)
    elif target[0] == "FRONTIERE":
        sl = int(target[1])
        st.def_loc[seat][d_i] = ("FRONTIERE", sl, 0)
        if (
            peuple == "H"
            and st.tambour is None
            and SYNERGY_META[cfg.frontier_slots[sl]][0] == FAMILLE_REVE
            and agent.choose_tambour(make_obs(st, seat, agent), target)
        ):
            st.tambour = ("FRONTIERE", sl)
    elif target[0] == "REVE":
        col_c = int(target[1])
        st.def_loc[seat][d_i] = ("REVE", col_c, 0)
        if (
            peuple == "H"
            and st.tambour is None
            and agent.choose_tambour(make_obs(st, seat, agent), target)
        ):
            st.tambour = ("REVE", col_c)


def _local_pop_one_defender(st: V92State, r: int, p: int) -> None:
    ordered = sorted(
        range(st.cfg.n_players),
        key=lambda s: (0 if s == r else 1, PEUPLE_DRAW_PRIORITY[st.cfg.peuples[s]]),
    )
    for s in ordered:
        for d_i in (1, 0):
            if st.def_loc[s][d_i] == ("FORET", r, p):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                return
    raise AssertionError(f"Aucun Defenseur present en ({r},{p})")


def simulate_turn_to_step5(
    st: V92State, bot: V92Agent, *, currently_in_wave1: bool
) -> float:
    """Simule la fin du tour courant (fin Etape 2 -> Etape 3 -> Etape 4 -> Accalmie Etape 5.2)."""
    cfg = st.cfg
    n = cfg.n_players
    seats_m2o = ordered_seats_m_to_o(cfg)

    if st.etape == 2:
        waves = (True, False) if currently_in_wave1 else (False,)
        for is_w1 in waves:
            if is_w1:
                rem = [
                    s
                    for s in seats_m2o
                    if not any(
                        st.def_loc[s][i][0] in ("FORET", "FRONTIERE", "REVE")
                        for i in (0, 1)
                    )
                    and any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
                ]
            else:
                rem = [
                    s
                    for s in seats_m2o
                    if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
                ]
            for s in rem:
                leg = list_legal_wave_targets_v92(st, s, is_wave1=is_w1)
                if leg:
                    tgt = bot.choose_wave_target(make_obs(st, s, bot), leg, is_wave1=is_w1)
                    _local_place_wave_pawn_p3(st, s, tgt, is_wave1=is_w1, agent=bot)

        st.etape = 3
        for s_gov in seats_m2o:
            p_gov = cfg.peuples[s_gov]
            comp = [
                sl
                for sl, tid in enumerate(cfg.frontier_slots)
                if SYNERGY_META[tid][1] == p_gov
                and st.slot_status[sl] == LISIERE_UNCONSTRUCTED
                and len(st.defenders_on_frontier(sl)) == 2
            ]
            if len(comp) == 2:
                s0, s1 = bot.choose_construction_order(
                    make_obs(st, s_gov, bot), ((comp[0], comp[1]), (comp[1], comp[0]))
                )
                comp = [s0, s1]
            for sl in comp:
                builders = st.defenders_on_frontier(sl)
                if not is_tile_placeable_v92(st, sl):
                    for sb, db in builders:
                        st.def_loc[sb][db] = ("MAIN", 0, 0)
                    if st.tambour == ("FRONTIERE", sl):
                        st.tambour = None
                    continue
                tid = cfg.frontier_slots[sl]
                fam, _g, num = SYNERGY_META[tid]
                b_seats = {sb for sb, _ in builders}
                if fam == FAMILLE_GARDIEN:
                    c1, c2 = V9_TRIG_TO_CASES[v9_gardien_trigger_of_tile(tid)]
                    c_free = c1 if st.piste_gardiens[c1 - 1][0] == 0 else c2
                    st.piste_gardiens[c_free - 1] = (num, False)
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                elif fam == FAMILLE_REVE:
                    st.piste_reves[TRACK_LEN - 1] = num
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                    if st.tambour == ("FRONTIERE", sl):
                        st.tambour = None
                        if st.piste_reves[TRACK_LEN - 2] == 0:
                            st.piste_reves[TRACK_LEN - 1] = 0
                            st.piste_reves[TRACK_LEN - 2] = num
                else:
                    nid_cells = list_nid_parcels_v92(st, sl)
                    nr, np = (
                        nid_cells[0]
                        if len(nid_cells) == 1
                        else bot.choose_nid_parcel(make_obs(st, s_gov, bot), sl, nid_cells)
                    )
                    st.nids[nr][np - 1] = num
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                for sb, db in builders:
                    st.def_loc[sb][db] = ("MAIN", 0, 0)
                if len(b_seats) >= 2:
                    fire_trigger_v92(
                        st, bot, V9_TRIG_ENTRAIDE, etape_1_5=3, involved_seats=b_seats
                    )
        for sl in range(2 * n):
            for sb, db in st.defenders_on_frontier(sl):
                st.def_loc[sb][db] = ("MAIN", 0, 0)
        if st.tambour is not None and st.tambour[0] == "FRONTIERE":
            st.tambour = None

    if st.etape <= 4:
        st.etape = 4
        st.paravents_ouverts = True
        if cfg.has_oiseaux:
            so = cfg.seat_of("O")
            if so is not None:
                co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
                if 1 <= co <= 12 and d1o > 0 and d2o > 0 and d1o != d2o:
                    ch_do = bot.choose_oiseau_die(
                        make_obs(st, so, bot), co, (min(d1o, d2o), max(d1o, d2o))
                    )
                    st.hand_d1[so], st.hand_d2[so] = ch_do, 0

        for s in seats_m2o:
            c = st.hand_card[s]
            if 1 <= c <= 12:
                mr, mt = unpack_machine_card(c)
                if not st.mach_retired[mr][mt]:
                    st.mach_col[mr][mt] = st.hand_d1[s]
                else:
                    st.mach_boxed[mr][mt] = True
                st.hand_card[s] = CARD_NONE
                st.hand_d1[s] = st.hand_d2[s] = 0

        for s in seats_m2o:
            c = st.hand_card[s]
            if is_saboteur_card(c):
                os_i, od_i = unpack_saboteur_card(c)
                adj = tuple(dict.fromkeys((s, (s - 1) % n, (s + 1) % n)))
                rec_l = [
                    (rm, mt)
                    for rm in adj
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not st.mach_retired[rm][mt]
                    and st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt]) is not None
                ]
                moved_r: int | None = None
                if len(rec_l) >= 1:
                    rm, mt = (
                        rec_l[0]
                        if len(rec_l) == 1
                        else bot.choose_saboteur_target(make_obs(st, s, bot), tuple(rec_l))
                    )
                    dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                    if dst_p is not None:
                        st.mach_pos[rm][mt] = dst_p
                        moved_r = rm
                st.hand_card[s] = CARD_NONE
                st.hand_d1[s] = st.hand_d2[s] = 0
                st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
                if moved_r is not None:
                    fire_trigger_v92(
                        st, bot, V9_TRIG_FURTIVITE, etape_1_5=4, target_ray=moved_r
                    )

        if cfg.has_insectes:
            si = cfg.seat_of("I")
            if si is not None:
                for m_num in range(1, 6):
                    for r in range(n):
                        for p in range(1, cfg.p_max + 1):
                            if st.nids[r][p - 1] == m_num:
                                k_sp = min(2 if cfg.etalon else 1, st.essaim_reserve)
                                d_cells: list[tuple[int, int]] = [(r, p)]
                                pb = st.next_boisee_vers_bordure(r, p)
                                if pb is not None:
                                    d_cells.append((r, pb))
                                ph = st.next_boisee_vers_coeur(r, p)
                                if ph is not None:
                                    d_cells.append((r, ph))
                                for _ in range(k_sp):
                                    dr_c, dp_c = (
                                        d_cells[0]
                                        if len(d_cells) == 1
                                        else bot.choose_eclosion_cell(
                                            make_obs(st, si, bot), m_num, tuple(d_cells)
                                        )
                                    )
                                    st.essaim_reserve -= 1
                                    st.insectes[dr_c][dp_c - 1] += 1
                                st.nid_eclos.add(m_num)

        for col_c in range(1, TRACK_LEN + 1):
            r_num = st.piste_reves[col_c - 1]
            defs_r = st.defenders_on_reve(col_c)
            if r_num > 0 and defs_r:
                tid_r = f"R{r_num}"
                s_gov = cfg.seat_of(SYNERGY_META[tid_r][1])
                assert s_gov is not None
                r_seats = {sr for sr, _ in defs_r}
                has_tamb = cfg.palier == 3 and st.tambour == ("REVE", col_c)
                act_m = [
                    (rm, mt)
                    for rm in seats_m2o
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
                ]
                mode_derive = len(defs_r) == 1 or not act_m
                if not mode_derive:
                    rm, mt = (
                        act_m[0]
                        if len(act_m) == 1
                        else bot.choose_reve_etouffer(
                            make_obs(st, s_gov, bot), col_c, tuple(act_m)
                        )
                    )
                    st.mach_col[rm][mt] = 0
                    st.return_to_bag((machine_card_code(rm, mt),))
                    se = cfg.seat_of("E")
                    if (
                        se is not None
                        and se in r_seats
                        and st.alt_reserve > 0
                        and not st.mach_alt[rm][mt]
                        and not st.mach_retired[rm][mt]
                    ):
                        st.alt_reserve -= 1
                        st.mach_alt[rm][mt] = True
                if has_tamb:
                    st.tambour = None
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
                        st.piste_reves[0] = 0
                        st.slot_status[sl_r] = LISIERE_ROOTED
                        cur_col = 0
                    elif st.piste_reves[cur_col - 2] == 0:
                        st.piste_reves[cur_col - 1] = 0
                        st.piste_reves[cur_col - 2] = r_num
                        cur_col -= 1
                    else:
                        break
                for sr, dr_i in defs_r:
                    st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
                if len(defs_r) == 2 and len(r_seats) >= 2:
                    fire_trigger_v92(
                        st, bot, V9_TRIG_ENTRAIDE, etape_1_5=4, involved_seats=r_seats
                    )

            for rm in seats_m2o:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if st.mach_col[rm][mt] != col_c or st.mach_retired[rm][mt]:
                        continue
                    if st.mach_alt[rm][mt]:
                        prev_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                        st.mach_alt[rm][mt] = False
                        st.alt_reserve += 1
                        if prev_p is not None:
                            st.mach_pos[rm][mt] = prev_p
                            fire_trigger_v92(
                                st, bot, V9_TRIG_FURTIVITE, etape_1_5=4, target_ray=rm
                            )
                        continue
                    tac = st.active_col_tactic(col_c)
                    dr_rm = st.dernier_rempart(rm)
                    assert dr_rm is not None
                    if tac == TAC_DEVANT and st.mach_pos[rm][mt] != dr_rm:
                        nxt_p = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                        if nxt_p is not None:
                            st.mach_pos[rm][mt] = nxt_p
                    elif tac == TAC_AU_LOIN:
                        p1 = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                        if p1 is not None:
                            p2 = st.next_boisee_vers_coeur(rm, p1)
                            st.mach_pos[rm][mt] = p2 if p2 is not None else p1
                    p_cur = st.mach_pos[rm][mt]
                    if st.pieges[rm][p_cur - 1]:
                        st.pieges[rm][p_cur - 1] = False
                        st.r_trap_reserve += 1
                        prev_p = st.next_boisee_vers_bordure(rm, p_cur)
                        if prev_p is not None:
                            st.mach_pos[rm][mt] = prev_p
                            fire_trigger_v92(
                                st, bot, V9_TRIG_FURTIVITE, etape_1_5=4, target_ray=rm
                            )
                        continue
                    base_s = cfg.dotation[p_cur - 1]
                    seuil = (
                        base_s + 1
                        if tac == TAC_SUR_PLACE
                        else (max(1, base_s - 1) if tac == TAC_AU_LOIN else base_s)
                    )
                    defs_cell = st.defenders_on_cell(rm, p_cur)
                    d_cnt = len(defs_cell)
                    for sd, di in defs_cell:
                        st.def_loc[sd][di] = ("MAIN", 0, 0)
                    b_duel = 0
                    if cfg.palier == 3 and st.duel_pos == (rm, p_cur):
                        b_duel = 1
                        st.duel_pos = None
                    ins_p = st.insectes[rm][p_cur - 1]
                    if d_cnt + b_duel + ins_p >= seuil:
                        ins_dep = max(0, seuil - d_cnt - b_duel)
                        if ins_dep > 0:
                            st.insectes[rm][p_cur - 1] -= ins_dep
                            st.essaim_reserve += ins_dep
                        fire_trigger_v92(
                            st, bot, V9_TRIG_PARADE, etape_1_5=4, target_ray=rm
                        )
                        continue
                    patron_hit = st.patron_ray == rm
                    is_dr = p_cur == dr_rm
                    a_bef = st.arbres[rm][p_cur - 1]
                    s_bef = st.souches[rm][p_cur - 1]
                    if is_dr or patron_hit:
                        st.arbres[rm][p_cur - 1] = 0
                        st.souches[rm][p_cur - 1] = 0
                    elif mt == MACHINE_ABATTEUSE:
                        st.arbres[rm][p_cur - 1] = 0
                        st.souches[rm][p_cur - 1] = s_bef + a_bef - 1
                    else:
                        felled = 1 if a_bef >= 1 else 0
                        st.arbres[rm][p_cur - 1] = a_bef - felled
                        st.souches[rm][p_cur - 1] = 0
                    if not st.est_boisee(rm, p_cur):
                        st.vider_case(rm, p_cur, patron_handling_active=patron_hit)
                    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
                        st.temoin_eveil_couche = True
                    if patron_hit:
                        act_sl = tuple(
                            sl
                            for sl, tid in enumerate(cfg.frontier_slots)
                            if SYNERGY_META[tid][1] == cfg.peuples[rm]
                            and st.slot_status[sl] == LISIERE_CONSTRUCTED
                        )
                        if len(act_sl) == 1:
                            st.dismantle_tile(act_sl[0])
                        elif len(act_sl) >= 2:
                            st.dismantle_tile(
                                bot.choose_patron_dismantle(
                                    make_obs(st, rm, bot), rm, act_sl
                                )
                            )
                        st.patron_ray = None
                        st.return_to_bag((CARD_PATRON,))

            col_cards: list[int] = []
            for rm in seats_m2o:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if st.mach_col[rm][mt] == col_c:
                        st.mach_col[rm][mt] = 0
                        col_cards.append(machine_card_code(rm, mt))
            if col_cards:
                st.return_to_bag(col_cards)

    st.etape = 5
    if st.tour < 7 and not all(st.col_flipped):
        for s in seats_m2o:
            acc_opts = list_accalmie_options_v92(st, s)
            if len(acc_opts) <= 1:
                continue
            ch_a = bot.choose_accalmie(make_obs(st, s, bot), acc_opts)
            act = ch_a[0]
            if act == "INFILTRER_SABOTAGE":
                d_i = int(ch_a[3])
                st.def_loc[s][d_i] = ("SAC", 0, 0)
                st.return_to_bag((saboteur_card_code(s, d_i),))
            elif act == "POSER_PIEGE_R":
                ra, pa = int(ch_a[1]), int(ch_a[2])
                _local_pop_one_defender(st, ra, pa)
                st.pieges[ra][pa - 1] = True
                st.r_trap_reserve -= 1
            elif act == "DEPLACER_PIEGE_R":
                sr, sp, dr_r, dp = int(ch_a[1]), int(ch_a[2]), int(ch_a[3]), int(ch_a[4])
                _local_pop_one_defender(st, dr_r, dp)
                st.pieges[sr][sp - 1] = False
                st.pieges[dr_r][dp - 1] = True
            elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                sl_a, ra, pa = int(ch_a[1]), int(ch_a[2]), int(ch_a[3])
                _local_pop_one_defender(st, ra, pa)
                st.root_tile(sl_a)

    return evaluate_post_turn_state(st)


@dataclass
class ExpertRolloutV92Agent(AttentiveV92Agent):
    """Excellente equipe avec anticipation d'1 tour par tirages mentaux honnetes (zero fuite)."""

    n_samples: int = 2
    _roll_step: int = 0

    def _fast_partner_bot(self) -> AttentiveV92Agent:
        return AttentiveV92Agent(open_paravents=self.open_paravents)

    def choose_wave_target(
        self, obs: V92Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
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
            base_sim = reconstruct_belief_state(obs, self._roll_step * 4 + k_i)
            for c_idx, cand in enumerate(cands):
                sim_c = base_sim.clone()
                _local_place_wave_pawn_p3(
                    sim_c, obs.observer_seat, cand, is_wave1=is_wave1, agent=f_bot
                )
                totals[c_idx] += simulate_turn_to_step5(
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

    def choose_oiseau_die(self, obs: V92Obs, card: int, dice: tuple[int, int]) -> int:
        f_bot = self._fast_partner_bot()
        base_sim = reconstruct_belief_state(obs, 501)
        best_d = dice[0]
        best_val = -1e9
        for d in dice:
            sim_d = base_sim.clone()
            sim_d.hand_card[obs.observer_seat] = card
            sim_d.hand_d1[obs.observer_seat] = d
            sim_d.hand_d2[obs.observer_seat] = 0
            v = simulate_turn_to_step5(sim_d, f_bot, currently_in_wave1=False)
            if v > best_val:
                best_val = v
                best_d = d
        return best_d


@dataclass(frozen=True, slots=True)
class Passe2Arm:
    """Definition d'un bras experimental de la Passe 2."""

    arm_id: str
    volet: str
    etalon: bool
    start_bull: int
    start_abat: int
    bot_kind: str
    is_rollout: bool


def _is_horaire(peuples: tuple[str, ...]) -> bool:
    n = len(peuples)
    idx_min = min(range(n), key=lambda i: PEUPLE_DRAW_PRIORITY[peuples[i]])
    p_next = peuples[(idx_min + 1) % n]
    p_prev = peuples[(idx_min - 1) % n]
    return PEUPLE_DRAW_PRIORITY[p_next] < PEUPLE_DRAW_PRIORITY[p_prev]


def make_passe2_agent(bot_kind: str) -> V92Agent:
    if bot_kind == "B0_HASARD":
        return RandomLegalV92Agent()
    if bot_kind == "B1_MYOPE":
        return MyopicV92Agent()
    if bot_kind == "B2_BONNE_MUET":
        return AttentiveV92Agent()
    if bot_kind == "B3_EXCELLENTE_MUET":
        return ExpertRolloutV92Agent(open_paravents=False, n_samples=2)
    if bot_kind == "B4_EXCELLENTE_OUVERT":
        return ExpertRolloutV92Agent(open_paravents=True, n_samples=1)
    if bot_kind == "C1_SILO_AVEUGLE":
        return AttentiveV92Agent(blind_all_paravents=True, silo_wave_snapshot=True)
    if bot_kind == "C2_SILO_PRIVE":
        return AttentiveV92Agent(blind_all_paravents=False, silo_wave_snapshot=True)
    if bot_kind == "C4_ATTENTIF_OUVERT":
        return AttentiveV92Agent(open_paravents=True)
    if bot_kind.startswith("S"):
        return DoctrineV92Agent(doctrine=bot_kind)
    raise ValueError(f"Agent inconnu: {bot_kind}")


def build_passe2_arms() -> list[Passe2Arm]:
    arms: list[Passe2Arm] = []
    for et_flag, et_tag in ((False, "BLANC"), (True, "ETALON")):
        for bk, is_r in (
            ("B0_HASARD", False),
            ("B1_MYOPE", False),
            ("B2_BONNE_MUET", False),
            ("B3_EXCELLENTE_MUET", True),
            ("B4_EXCELLENTE_OUVERT", True),
        ):
            arms.append(Passe2Arm(f"ECH_{et_tag}_12_{bk}", "ECHELLE", et_flag, 1, 2, bk, is_r))

    for et_flag, et_tag in ((False, "BLANC"), (True, "ETALON")):
        arms.append(
            Passe2Arm(f"DIFF_{et_tag}_23_B2_BONNE_MUET", "DIFFICILE_23", et_flag, 2, 3, "B2_BONNE_MUET", False)
        )
        arms.append(
            Passe2Arm(f"DIFF_{et_tag}_23_B3_EXCELLENTE_MUET", "DIFFICILE_23", et_flag, 2, 3, "B3_EXCELLENTE_MUET", True)
        )

    for et_flag, et_tag in ((False, "BLANC"), (True, "ETALON")):
        for ck in ("C1_SILO_AVEUGLE", "C2_SILO_PRIVE", "C4_ATTENTIF_OUVERT"):
            arms.append(Passe2Arm(f"COORD_{et_tag}_12_{ck}", "COORDINATION", et_flag, 1, 2, ck, False))

    for et_flag, et_tag in ((False, "BLANC"), (True, "ETALON")):
        for sk in (
            "S1_FORET_PURE",
            "S2_RUSH_EVEIL",
            "S3_RUSH_SOMMEIL",
            "S4_CROISSANCE_ESSAIM",
            "S5_SABOTAGE_INTENSIF",
            "S6_CONTROLE_PIEGES_ALT",
        ):
            arms.append(Passe2Arm(f"STRAT_{et_tag}_12_{sk}", "STRATEGIES", et_flag, 1, 2, sk, False))
    return arms


def _empty_bucket() -> dict[str, Any]:
    return {
        "games": 0,
        "r_sum": 0.0,
        "r_sq": 0.0,
        "rt7_sum": 0.0,
        "tfin_sum": 0.0,
        "ops_sum": 0.0,
        "bga_pre_sum": 0.0,
        "bga_pt_sum": 0.0,
        "t13_sum": 0.0,
        "ttot_sum": 0.0,
        "c_t7": 0,
        "c_ev": 0,
        "c_so": 0,
        "c_bo": 0,
        "no_h_g": 0,
        "no_h_so": 0,
        "wh_g": 0,
        "wh_so": 0,
        "g_act": 0.0,
        "g_trn": 0.0,
        "ois_ch": 0.0,
        "ois_df": 0.0,
        "au_act": 0.0,
        "au_cap": 0.0,
        "p1_st": 0.0,
        "tot_st": 0.0,
        "sab_res": 0.0,
        "trap_tr": 0.0,
        "reve_et": 0.0,
        "reve_dr": 0.0,
        "duel_u": 0.0,
        "tamb_u": 0.0,
        "env_u": 0.0,
        "pat_s": 0.0,
        "hor_g": 0,
        "hor_r": 0.0,
        "ant_g": 0,
        "ant_r": 0.0,
        "p_g": {p: 0 for p in PEUPLES_ORDER},
        "p_tm": {p: 0.0 for p in PEUPLES_ORDER},
        "p_ry": {p: 0.0 for p in PEUPLES_ORDER},
    }


def _run_chunk_p2(
    task: tuple[Passe2Arm, int, int, dict[int, int]],
) -> dict[int, dict[str, Any]]:
    arm, i0, i1, reps_by_n = task
    buckets = {n: _empty_bucket() for n in FORMATS_N}

    for a_idx in range(i0, i1):
        assise = ALL_394_ORIENTED_ASSISES[a_idx]
        n = assise.n_players
        peuples = assise.peuples
        hor = _is_horaire(peuples)
        has_h = "H" in peuples
        b = buckets[n]

        for rep_l in range(reps_by_n[n]):
            cfg = V92Config(
                n_players=n,
                peuples=peuples,
                exp_seed=EXP_SEED_PASSE2,
                rep_id=a_idx * 100 + rep_l,
                palier=3,
                etalon=arm.etalon,
                three_tactics=True,
                ray_profile_id="P5_12233",
                start_bull_pos=arm.start_bull,
                start_abat_pos=arm.start_abat,
                continue_after_early_victory=True,
            )
            st = V92State(cfg)
            ag = make_passe2_agent(arm.bot_kind)
            go_t7 = play_v92_game(st, ag, check_invariants=(rep_l == 0))
            if rep_l > 0:
                errs = st.audit_invariants()
                if errs:
                    raise AssertionError(f"Invariant viole ({arm.arm_id}): {errs}")

            m = st.metrics
            snap = m.ed_snapshot
            if snap is not None:
                r_ed = float(snap["ratio_arbres"])
                t_ed = int(snap["tour_fin"])
                c_ed = str(snap["cause_fin"])
                ops_ed = float(sum(snap["phys_ops_by_step"]))
                bga_ed = float(snap["bga_seq_player_turns"]) / float(t_ed)
                ga_ed = float(snap["gardien_activations_total"])
                gt_ed = float(snap["gardien_active_turns_total"])
                rt_ed: list[int] = list(snap["trees_by_ray"])
            else:
                r_ed = go_t7.ratio_arbres
                t_ed = go_t7.tour_fin
                c_ed = go_t7.cause_fin
                ops_ed = float(sum(m.phys_ops_by_step))
                bga_ed = float(m.bga_seq_player_turns) / float(t_ed)
                ga_ed = float(m.gardien_activations_total)
                gt_ed = float(m.gardien_active_turns_total)
                rt_ed = [sum(row) for row in st.arbres]

            b["games"] += 1
            b["r_sum"] += r_ed
            b["r_sq"] += r_ed * r_ed
            b["rt7_sum"] += go_t7.ratio_arbres
            b["tfin_sum"] += float(t_ed)
            b["ops_sum"] += ops_ed
            b["bga_pre_sum"] += float(m.bga_pre_silence_pauses)
            b["bga_pt_sum"] += bga_ed
            b["t13_sum"] += float(m.tiles_built_t1_t3)
            b["ttot_sum"] += float(m.tiles_built_total)

            is_som = c_ed in (CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL)
            if c_ed == CAUSE_TOUR_7:
                b["c_t7"] += 1
            elif c_ed == CAUSE_EVEIL_FORET:
                b["c_ev"] += 1
            elif c_ed == CAUSE_SOMMEIL_PATRON:
                b["c_so"] += 1
            elif c_ed == CAUSE_SOMMEIL_AND_EVEIL:
                b["c_bo"] += 1

            if has_h:
                b["wh_g"] += 1
                if is_som:
                    b["wh_so"] += 1
            else:
                b["no_h_g"] += 1
                if is_som:
                    b["no_h_so"] += 1

            b["g_act"] += ga_ed
            b["g_trn"] += gt_ed
            b["ois_ch"] += float(m.oiseau_2dice_choices)
            b["ois_df"] += float(m.oiseau_2dice_diff_tactic)
            b["au_act"] += float(m.au_loin_activations)
            b["au_cap"] += float(m.au_loin_capped_by_dr)
            b["p1_st"] += float(m.strikes_on_p1)
            b["tot_st"] += float(m.total_strikes)
            b["sab_res"] += float(m.saboteurs_resolved)
            b["trap_tr"] += float(m.r_traps_triggered)
            b["reve_et"] += float(m.reve_etouff_count)
            b["reve_dr"] += float(m.reve_derive_count)
            b["duel_u"] += float(m.duel_uses)
            b["tamb_u"] += float(m.tambour_uses)
            b["env_u"] += float(m.envol_uses)
            b["pat_s"] += float(m.patron_sanctions)

            if hor:
                b["hor_g"] += 1
                b["hor_r"] += r_ed
            else:
                b["ant_g"] += 1
                b["ant_r"] += r_ed

            tpr = float(cfg.trees_per_ray)
            for si_i, pc in enumerate(peuples):
                b["p_g"][pc] += 1
                b["p_tm"][pc] += r_ed
                b["p_ry"][pc] += float(rt_ed[si_i]) / tpr
    return buckets


def _summarize_p2(
    arm: Passe2Arm, parts: list[dict[int, dict[str, Any]]]
) -> dict[str, Any]:
    merged = {n: _empty_bucket() for n in FORMATS_N}
    s_keys = tuple(k for k in _empty_bucket() if k not in ("p_g", "p_tm", "p_ry"))
    for part in parts:
        for n in FORMATS_N:
            dst, src = merged[n], part[n]
            for k in s_keys:
                dst[k] += src[k]
            for p in PEUPLES_ORDER:
                dst["p_g"][p] += src["p_g"][p]
                dst["p_tm"][p] += src["p_tm"][p]
                dst["p_ry"][p] += src["p_ry"][p]

    by_n: dict[str, dict[str, Any]] = {}
    for n in FORMATS_N:
        b = merged[n]
        g = max(1, int(b["games"]))
        mr = b["r_sum"] / g
        vr = max(0.0, (b["r_sq"] / g) - (mr * mr))
        se = 100.0 * math.sqrt(vr / g)
        gr = b["g_act"] / b["g_trn"] if b["g_trn"] > 0 else 0.0
        hp = 100.0 * b["hor_r"] / max(1, b["hor_g"])
        ap = 100.0 * b["ant_r"] / max(1, b["ant_g"])
        by_n[str(n)] = {
            "games": int(b["games"]),
            "pct": round(100.0 * mr, 2),
            "se": round(se, 2),
            "pt7": round(100.0 * b["rt7_sum"] / g, 2),
            "tfin": round(b["tfin_sum"] / g, 2),
            "ops": round(b["ops_sum"] / g, 1),
            "bga_pre": round(b["bga_pre_sum"] / g, 3),
            "bga_pt": round(b["bga_pt_sum"] / g, 2),
            "t13": round(b["t13_sum"] / g, 2),
            "ttot": round(b["ttot_sum"] / g, 2),
            "gr": round(gr, 3),
            "sym": round(hp - ap, 2),
            "e_t7": round(100.0 * b["c_t7"] / g, 1),
            "e_ev": round(100.0 * b["c_ev"] / g, 1),
            "e_so": round(100.0 * b["c_so"] / g, 1),
            "e_bo": round(100.0 * b["c_bo"] / g, 1),
        }

    def _w394(fld: str) -> float:
        return (
            sum(ASSISES_COUNT_BY_N[n] * float(by_n[str(n)][fld]) for n in FORMATS_N)
            / 394.0
        )

    def _equi(fld: str) -> float:
        return sum(float(by_n[str(n)][fld]) for n in FORMATS_N) / 4.0

    def _acc394(key: str) -> float:
        return round(
            sum(
                ASSISES_COUNT_BY_N[n] * (merged[n][key] / max(1, merged[n]["games"]))
                for n in FORMATS_N
            )
            / 394.0,
            2,
        )

    tot_ga = sum(
        ASSISES_COUNT_BY_N[n] * (merged[n]["g_act"] / max(1, merged[n]["games"]))
        for n in FORMATS_N
    )
    tot_gt = sum(
        ASSISES_COUNT_BY_N[n] * (merged[n]["g_trn"] / max(1, merged[n]["games"]))
        for n in FORMATS_N
    )
    g_all = tot_ga / tot_gt if tot_gt > 0 else 0.0
    g_ratio = (
        float(by_n["6"]["gr"]) / float(by_n["3"]["gr"])
        if float(by_n["3"]["gr"]) > 0
        else 0.0
    )

    p_team: dict[str, float] = {}
    p_ray: dict[str, float] = {}
    for p in PEUPLES_ORDER:
        wt = wr = wc = 0.0
        for n in FORMATS_N:
            pg = merged[n]["p_g"][p]
            if pg > 0:
                w = float(ASSISES_COUNT_BY_N[n]) * (float(n) / 6.0)
                wt += w * (100.0 * merged[n]["p_tm"][p] / pg)
                wr += w * (100.0 * merged[n]["p_ry"][p] / pg)
                wc += w
        p_team[p] = round(wt / max(1.0, wc), 2)
        p_ray[p] = round(wr / max(1.0, wc), 2)

    no_h_so = sum(int(merged[n]["no_h_so"]) for n in FORMATS_N)
    no_h_g = sum(int(merged[n]["no_h_g"]) for n in FORMATS_N)
    wh_so = sum(int(merged[n]["wh_so"]) for n in FORMATS_N)
    wh_g = sum(int(merged[n]["wh_g"]) for n in FORMATS_N)

    ois_df = 100.0 * sum(merged[n]["ois_df"] for n in FORMATS_N) / max(
        1.0, sum(merged[n]["ois_ch"] for n in FORMATS_N)
    )
    au_cap = 100.0 * sum(merged[n]["au_cap"] for n in FORMATS_N) / max(
        1.0, sum(merged[n]["au_act"] for n in FORMATS_N)
    )
    p1_pct = 100.0 * sum(merged[n]["p1_st"] for n in FORMATS_N) / max(
        1.0, sum(merged[n]["tot_st"] for n in FORMATS_N)
    )

    return {
        "spec": asdict(arm),
        "games": sum(int(merged[n]["games"]) for n in FORMATS_N),
        "pct_394": round(_w394("pct"), 2),
        "pct_equi": round(_equi("pct"), 2),
        "pct_t7": round(_w394("pt7"), 2),
        "pct_by_n": {str(n): by_n[str(n)]["pct"] for n in FORMATS_N},
        "se_by_n": {str(n): by_n[str(n)]["se"] for n in FORMATS_N},
        "tfin_394": round(_w394("tfin"), 2),
        "ops_394": round(_w394("ops"), 1),
        "bga_pre": round(_w394("bga_pre"), 3),
        "bga_pt": round(_w394("bga_pt"), 2),
        "t13": round(_w394("t13"), 2),
        "ttot": round(_w394("ttot"), 2),
        "sym": round(_w394("sym"), 2),
        "gard": [round(g_all, 3), round(g_ratio, 2)],
        "ends": {
            "t7": round(_w394("e_t7"), 1),
            "eveil": round(_w394("e_ev"), 1),
            "sommeil": round(_w394("e_so"), 1),
            "both": round(_w394("e_bo"), 1),
        },
        "som_h": [
            round(100.0 * no_h_so / max(1, no_h_g), 2),
            round(100.0 * wh_so / max(1, wh_g), 2),
        ],
        "ois_df_pct": round(ois_df, 1),
        "au_cap_pct": round(au_cap, 1),
        "p1_pct": round(p1_pct, 1),
        "levers": {
            "sab": _acc394("sab_res"),
            "trap": _acc394("trap_tr"),
            "etouf": _acc394("reve_et"),
            "deriv": _acc394("reve_dr"),
            "duel": _acc394("duel_u"),
            "tamb": _acc394("tamb_u"),
            "envol": _acc394("env_u"),
            "pat_s": _acc394("pat_s"),
        },
        "p_team": p_team,
        "p_ray": p_ray,
        "p_spread": round(max(p_team.values()) - min(p_team.values()), 2),
    }


def render_passe2_report(
    res: dict[str, dict[str, Any]], elapsed_s: float, n_workers: int
) -> str:
    tot_g = sum(int(v["games"]) for v in res.values())
    h_cfg = (
        "- **Configuration scellee (Niveau 1)** : Palier 3 + **3 tactiques au contact** "
        "(*Au loin*, *Devant*, *Sur place*, pivots col. 2 & 5) + **rayon 5 cases `1-2-2-3-3`** "
        "+ **depart Standard `(1, 2)`** (et sonde **Mode Difficile `(2, 3)`**)."
    )
    h_vol = (
        f"- **Volume execute** : **{tot_g:,} parties** appariees (graine `{EXP_SEED_PASSE2}`) "
        f"sur les **394 configurations orientees** (3 a 6 joueurs) en **{elapsed_s:.1f} s** "
        f"sur {n_workers} workers PyPy, **0 violation d'invariant**."
    )
    lines: list[str] = [
        "# Rapport Etape 3 / Passe 2 - Validation finale du Coeur V9 allegue",
        "",
        h_cfg,
        h_vol,
        "",
        "---",
        "",
        "## 1. Echelle de maitrise des equipes (Mode Standard 1-2 & Mode Difficile 2-3)",
        "",
        "| Banc & Niveau d'equipe | Survie 394 (Equi) | 3J | 4J | 5J | 6J | Tuiles T1-3 / Tot | Eveil / Sommeil | Gestes | Pauses BGA/t |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    ladder_rows = (
        ("ECH_BLANC_12_B0_HASARD", "Blanc (1,2) - B0 Hasard legal"),
        ("ECH_BLANC_12_B1_MYOPE", "Blanc (1,2) - B1 Debutants myopes"),
        ("ECH_BLANC_12_B2_BONNE_MUET", "Blanc (1,2) - B2 Bonne equipe muette"),
        ("ECH_BLANC_12_B3_EXCELLENTE_MUET", "Blanc (1,2) - B3 Excellente equipe muette"),
        ("ECH_BLANC_12_B4_EXCELLENTE_OUVERT", "Blanc (1,2) - B4 Plafond ouvert (anticipation)"),
        ("ECH_ETALON_12_B0_HASARD", "Etalon (1,2) - B0 Hasard legal"),
        ("ECH_ETALON_12_B1_MYOPE", "Etalon (1,2) - B1 Debutants myopes"),
        ("ECH_ETALON_12_B2_BONNE_MUET", "Etalon (1,2) - B2 Bonne equipe muette"),
        ("ECH_ETALON_12_B3_EXCELLENTE_MUET", "Etalon (1,2) - B3 Excellente equipe muette"),
        ("ECH_ETALON_12_B4_EXCELLENTE_OUVERT", "Etalon (1,2) - B4 Plafond ouvert (anticipation)"),
        ("DIFF_BLANC_23_B2_BONNE_MUET", "Difficile (2,3) Blanc - B2 Bonne equipe"),
        ("DIFF_BLANC_23_B3_EXCELLENTE_MUET", "Difficile (2,3) Blanc - B3 Excellente equipe"),
        ("DIFF_ETALON_23_B2_BONNE_MUET", "Difficile (2,3) Etalon - B2 Bonne equipe"),
        ("DIFF_ETALON_23_B3_EXCELLENTE_MUET", "Difficile (2,3) Etalon - B3 Excellente equipe"),
    )
    for aid, lbl in ladder_rows:
        r = res[aid]
        pn = r["pct_by_n"]
        ev = r["ends"]["eveil"] + r["ends"]["both"]
        so = r["ends"]["sommeil"] + r["ends"]["both"]
        lines.append(
            f"| **{lbl}** | **{r['pct_394']:.2f} %** ({r['pct_equi']:.2f} %) | "
            f"{pn['3']:.1f} % | {pn['4']:.1f} % | {pn['5']:.1f} % | {pn['6']:.1f} % | "
            f"{r['t13']:.2f} / {r['ttot']:.2f} | {ev:.1f} % / {so:.1f} % | "
            f"{r['ops_394']:.1f} | {r['bga_pt']:.2f} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Etude de coordination silencieuse sous paravents en 5 regimes (depart 1, 2)",
            "",
            "| Banc & Regime d'information | Survie 394 (Equi) | 3J | 4J | 5J | 6J | Gain vs precedent (394 / 3J) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for tag_lbl, c_chain in (
        (
            "Coeur a blanc",
            (
                ("ECH_BLANC_12_B0_HASARD", "C0 - Hasard legal"),
                ("COORD_BLANC_12_C1_SILO_AVEUGLE", "C1 - Bulle aveugle (sans son paravent)"),
                ("COORD_BLANC_12_C2_SILO_PRIVE", "C2 - Paravent prive en pose simultanee pure"),
                ("ECH_BLANC_12_B2_BONNE_MUET", "C3 - Equipe attentive muette (jeu reel)"),
                ("COORD_BLANC_12_C4_ATTENTIF_OUVERT", "C4 - Paravents ouverts (sans silence)"),
            ),
        ),
        (
            "30 tuiles etalons",
            (
                ("ECH_ETALON_12_B0_HASARD", "C0 - Hasard legal"),
                ("COORD_ETALON_12_C1_SILO_AVEUGLE", "C1 - Bulle aveugle (sans son paravent)"),
                ("COORD_ETALON_12_C2_SILO_PRIVE", "C2 - Paravent prive en pose simultanee pure"),
                ("ECH_ETALON_12_B2_BONNE_MUET", "C3 - Equipe attentive muette (jeu reel)"),
                ("COORD_ETALON_12_C4_ATTENTIF_OUVERT", "C4 - Paravents ouverts (sans silence)"),
            ),
        ),
    ):
        prev_394: float | None = None
        prev_3j: float | None = None
        for aid, clbl in c_chain:
            r = res[aid]
            pn = r["pct_by_n"]
            c394 = float(r["pct_394"])
            c3j = float(pn["3"])
            if prev_394 is None or prev_3j is None:
                d_str = "-"
            else:
                d_str = f"{c394 - prev_394:+.2f} pt ({c3j - prev_3j:+.2f} pt a 3J)"
            prev_394, prev_3j = c394, c3j
            lines.append(
                f"| **{tag_lbl} — {clbl}** | **{c394:.2f} %** ({r['pct_equi']:.2f} %) | "
                f"{c3j:.1f} % | {pn['4']:.1f} % | {pn['5']:.1f} % | {pn['6']:.1f} % | {d_str} |"
            )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Audit de pluralite et d'anti-hegemonie sur les 7 voies strategiques (depart 1, 2)",
            "",
            "| Banc & Doctrine d'equipe | Survie 394 (ecart S0) | 3J -> 6J | Tuiles tot. | Eveil / Sommeil | Sabotages | Pieges / Etouff. |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for tag_lbl, ref_id, s_list in (
        (
            "Blanc",
            "ECH_BLANC_12_B2_BONNE_MUET",
            (
                ("ECH_BLANC_12_B2_BONNE_MUET", "S0 - Equilibre polyvalent (ref.)"),
                ("STRAT_BLANC_12_S1_FORET_PURE", "S1 - Tout en foret (0 construction)"),
                ("STRAT_BLANC_12_S2_RUSH_EVEIL", "S2 - Priorite Gardiens & Eveil"),
                ("STRAT_BLANC_12_S3_RUSH_SOMMEIL", "S3 - Priorite Reves & Sommeil"),
                ("STRAT_BLANC_12_S4_CROISSANCE_ESSAIM", "S4 - Priorite Nids & Essaim"),
                ("STRAT_BLANC_12_S5_SABOTAGE_INTENSIF", "S5 - Guerilla Sabotage intensif"),
                ("STRAT_BLANC_12_S6_CONTROLE_PIEGES_ALT", "S6 - Controle Pieges & Alterations"),
            ),
        ),
        (
            "Etalon",
            "ECH_ETALON_12_B2_BONNE_MUET",
            (
                ("ECH_ETALON_12_B2_BONNE_MUET", "S0 - Equilibre polyvalent (ref.)"),
                ("STRAT_ETALON_12_S1_FORET_PURE", "S1 - Tout en foret (0 construction)"),
                ("STRAT_ETALON_12_S2_RUSH_EVEIL", "S2 - Priorite Gardiens & Eveil"),
                ("STRAT_ETALON_12_S3_RUSH_SOMMEIL", "S3 - Priorite Reves & Sommeil"),
                ("STRAT_ETALON_12_S4_CROISSANCE_ESSAIM", "S4 - Priorite Nids & Essaim"),
                ("STRAT_ETALON_12_S5_SABOTAGE_INTENSIF", "S5 - Guerilla Sabotage intensif"),
                ("STRAT_ETALON_12_S6_CONTROLE_PIEGES_ALT", "S6 - Controle Pieges & Alterations"),
            ),
        ),
    ):
        ref_v = float(res[ref_id]["pct_394"])
        for aid, slbl in s_list:
            r = res[aid]
            pn = r["pct_by_n"]
            lv = r["levers"]
            ev = r["ends"]["eveil"] + r["ends"]["both"]
            so = r["ends"]["sommeil"] + r["ends"]["both"]
            diff = float(r["pct_394"]) - ref_v
            lines.append(
                f"| **{tag_lbl} — {slbl}** | **{r['pct_394']:.2f} %** ({diff:+.2f}) | "
                f"{pn['3']:.1f} % -> {pn['6']:.1f} % | {r['ttot']:.2f} | "
                f"{ev:.1f} % / {so:.1f} % | {lv['sab']:.2f} | {lv['trap']:.2f} / {lv['etouf']:.2f} |"
            )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Controle final des invariants d'equite, de symetrie et de sobriete",
            "",
            "| Bras de reference | Symetrie Hor.-Antihor. | Amplitude 6 Peuples | Gardiens (act./t, 6J/3J) | Sommeil sans H / avec H | 2 des Oiseaux distincts | Au loin bride DR | Pauses pre-silence |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for aid in (
        "ECH_BLANC_12_B2_BONNE_MUET",
        "ECH_ETALON_12_B2_BONNE_MUET",
        "ECH_BLANC_12_B3_EXCELLENTE_MUET",
        "ECH_ETALON_12_B3_EXCELLENTE_MUET",
        "DIFF_BLANC_23_B2_BONNE_MUET",
        "DIFF_ETALON_23_B2_BONNE_MUET",
    ):
        r = res[aid]
        lines.append(
            f"| `{aid}` | {r['sym']:+.2f} pt | **{r['p_spread']:.2f} pt** | "
            f"{r['gard'][0]:.2f} (ratio {r['gard'][1]:.2f}) | "
            f"{r['som_h'][0]:.2f} % / {r['som_h'][1]:.2f} % | "
            f"**{r['ois_df_pct']:.1f} %** | {r['au_cap_pct']:.1f} % | **{r['bga_pre']:.2f}** |"
        )

    lines.append("")
    return "\n".join(lines)


def _self_test_honesty() -> None:
    cfg = V92Config(
        n_players=4,
        peuples=("M", "R", "H", "O"),
        exp_seed=999111,
        rep_id=7,
        palier=3,
        etalon=True,
        three_tactics=True,
        ray_profile_id="P5_12233",
        start_bull_pos=1,
        start_abat_pos=2,
    )
    st = V92State(cfg)
    ag = ExpertRolloutV92Agent(open_paravents=False, n_samples=2)
    go = play_v92_game(st, ag, check_invariants=True)
    assert 0.0 <= go.ratio_arbres <= 1.0
    obs_t = make_obs(st, 0, ag)
    sim_b = reconstruct_belief_state(obs_t, 1)
    assert sim_b.audit_invariants() == []


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)
    )
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    _self_test_honesty()
    arms = build_passe2_arms()
    if args.smoke:
        arms = [
            a
            for a in arms
            if a.arm_id
            in (
                "ECH_BLANC_12_B1_MYOPE",
                "ECH_BLANC_12_B3_EXCELLENTE_MUET",
                "COORD_BLANC_12_C2_SILO_PRIVE",
                "STRAT_ETALON_12_S3_RUSH_SOMMEIL",
            )
        ]

    tmp_dir = Path(".tmp_runs")
    rap_dir = Path("data/rapports")
    dig_dir = Path("data/digests_executifs")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    rap_dir.mkdir(parents=True, exist_ok=True)
    dig_dir.mkdir(parents=True, exist_ok=True)

    ckpt = tmp_dir / (
        "passe2_v92_smoke.json" if args.smoke else "passe2_v92_checkpoint.json"
    )
    results: dict[str, dict[str, Any]] = {}
    if ckpt.exists() and not args.reset and not args.smoke:
        results = json.loads(ckpt.read_text(encoding="utf-8"))
        print(f"Reprise checkpoint Passe 2 : {len(results)}/{len(arms)} bras.")

    n_assises = 24 if args.smoke else len(ALL_394_ORIENTED_ASSISES)
    n_chunks = max(1, min(n_assises, args.workers * 2))
    step = (n_assises + n_chunks - 1) // n_chunks
    slices = [
        (c * step, min(n_assises, (c + 1) * step))
        for c in range(n_chunks)
        if c * step < n_assises
    ]

    t0 = time.perf_counter()
    done_g = 0
    with multiprocessing.Pool(processes=args.workers) as pool:
        for idx_a, arm in enumerate(arms, 1):
            if arm.arm_id in results:
                continue
            if args.smoke:
                reps = {3: 1, 4: 1, 5: 1, 6: 1}
            elif arm.is_rollout:
                reps = {3: 4, 4: 2, 5: 2, 6: 2}
            else:
                reps = {3: 8, 4: 4, 5: 3, 6: 3}

            ta = time.perf_counter()
            parts = pool.map(_run_chunk_p2, [(arm, s0, s1, reps) for s0, s1 in slices])
            summ = _summarize_p2(arm, parts)
            results[arm.arm_id] = summ
            done_g += int(summ["games"])
            dta = time.perf_counter() - ta
            rate = done_g / max(0.01, time.perf_counter() - t0)
            if not args.smoke:
                ckpt.write_text(
                    json.dumps(results, ensure_ascii=False), encoding="utf-8"
                )
            print(
                f"[{idx_a:02d}/{len(arms):02d}] {arm.arm_id:<36} | "
                f"394={summ['pct_394']:5.2f}% (3J={summ['pct_by_n']['3']:5.1f}%) | "
                f"ops={summ['ops_394']:5.1f} | {dta:4.1f}s ({rate:3.0f} p/s)",
                flush=True,
            )

    dt_tot = time.perf_counter() - t0
    if args.smoke:
        print(f"PASSE 2 SMOKE OK ({done_g} parties en {dt_tot:.2f}s).")
        return

    md_path = rap_dir / "rapport_passe2_v9_2_validation_finale.md"
    md_path.write_text(
        render_passe2_report(results, dt_tot, args.workers), encoding="utf-8"
    )

    digest_obj = {
        "campagne": "Etape 3 - Passe 2 (Validation finale : echelle d'equipes, 5 regimes paravents & 7 voies)",
        "exp_seed": EXP_SEED_PASSE2,
        "socle_scelle": {
            "palier": 3,
            "three_tactics": True,
            "ray_profile": "P5_12233",
            "start_standard": [1, 2],
            "start_difficile": [2, 3],
        },
        "total_games": sum(int(v["games"]) for v in results.values()),
        "workers": args.workers,
        "elapsed_sec": round(dt_tot, 1),
        "arms": results,
    }
    dig_path = dig_dir / "digest_passe2_v9_2_validation_finale.json"
    dig_txt = json.dumps(digest_obj, ensure_ascii=False, indent=2)
    if len(dig_txt.encode("utf-8")) > 34_000:
        dig_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    dig_path.write_text(dig_txt, encoding="utf-8")

    print()
    print("==================================================================")
    print(f"PASSE 2 TERMINEE AVEC SUCCES en {dt_tot / 60.0:.1f} min !")
    print(f"Rapport : {md_path}")
    print(f"Digest  : {dig_path} ({len(dig_txt.encode('utf-8')) / 1024.0:.1f} Ko)")
    print("==================================================================")


if __name__ == "__main__":
    main()
