"""Moteur linéaire en 5 étapes V9.2 (Paliers 1..3, 30 tuiles étalons, sonde 3 tactiques & isolation paravents)."""

from __future__ import annotations

import multiprocessing
import os
import time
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
from engine.rng import SRC_BOT_TIEBREAK, SRC_DICE, rand_below, roll_d6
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
from sim_v92.state_v92 import (
    RAY_PROFILES,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    V92Config,
    V92State,
)


@dataclass(frozen=True, slots=True)
class V92Obs:
    """Vue filtrée stricte interdisant toute lecture de l'ordre du sac ou des paravents fermés alliés."""

    _st: V92State
    observer_seat: int
    open_paravents: bool = False
    blind_all_paravents: bool = False

    @property
    def cfg(self) -> V92Config:
        return self._st.cfg

    @property
    def tour(self) -> int:
        return self._st.tour

    @property
    def etape(self) -> int:
        return self._st.etape

    @property
    def paravents_ouverts(self) -> bool:
        return self._st.paravents_ouverts or self.open_paravents

    @property
    def bag_count(self) -> int:
        return len(self._st.bag)

    @property
    def patron_ray(self) -> int | None:
        return self._st.patron_ray

    @property
    def vigie_ray(self) -> int | None:
        return self._st.vigie_ray

    @property
    def duel_pos(self) -> tuple[int, int] | None:
        return self._st.duel_pos

    @property
    def tambour(self) -> tuple[str, int] | None:
        return self._st.tambour

    @property
    def temoin_eveil_couche(self) -> bool:
        return self._st.temoin_eveil_couche

    @property
    def r_trap_reserve(self) -> int:
        return self._st.r_trap_reserve

    @property
    def alt_reserve(self) -> int:
        return self._st.alt_reserve

    @property
    def essaim_reserve(self) -> int:
        return self._st.essaim_reserve

    @property
    def post_early_victory(self) -> bool:
        return self._st.post_early_victory

    def col_flipped(self, col_1_6: int) -> bool:
        return self._st.col_flipped[col_1_6 - 1]

    def active_col_tactic(self, col_1_6: int) -> str:
        return self._st.active_col_tactic(col_1_6)

    def arbres(self, r: int, p: int) -> int:
        return self._st.arbres[r][p - 1]

    def souches(self, r: int, p: int) -> int:
        return self._st.souches[r][p - 1]

    def insectes(self, r: int, p: int) -> int:
        return self._st.insectes[r][p - 1]

    def piege(self, r: int, p: int) -> bool:
        return self._st.pieges[r][p - 1]

    def nid(self, r: int, p: int) -> int:
        return self._st.nids[r][p - 1]

    def est_boisee(self, r: int, p: int) -> bool:
        return self._st.est_boisee(r, p)

    def is_ray_empty(self, r: int) -> bool:
        return self._st.is_ray_empty(r)

    def dernier_rempart(self, r: int) -> int | None:
        return self._st.dernier_rempart(r)

    def next_boisee_vers_coeur(self, r: int, from_p: int) -> int | None:
        return self._st.next_boisee_vers_coeur(r, from_p)

    def next_boisee_vers_bordure(self, r: int, from_p: int) -> int | None:
        return self._st.next_boisee_vers_bordure(r, from_p)

    def mach_pos_ret_alt_col_box(
        self, r: int, mt: int
    ) -> tuple[int, bool, bool, int, bool]:
        return (
            self._st.mach_pos[r][mt],
            self._st.mach_retired[r][mt],
            self._st.mach_alt[r][mt],
            self._st.mach_col[r][mt],
            self._st.mach_boxed[r][mt],
        )

    def slot_status(self, slot_idx: int) -> int:
        return self._st.slot_status[slot_idx]

    def gardien_at(self, case_1_6: int) -> tuple[int, bool]:
        return self._st.piste_gardiens[case_1_6 - 1]

    def reve_at(self, col_1_6: int) -> int:
        return self._st.piste_reves[col_1_6 - 1]

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        return self._st.count_rooted_by_family()

    def defenders_on_cell_count(self, r: int, p: int) -> int:
        return len(self._st.defenders_on_cell(r, p))

    def defenders_on_frontier(self, slot_idx: int) -> list[tuple[int, int]]:
        return self._st.defenders_on_frontier(slot_idx)

    def defenders_on_reve(self, col_1_6: int) -> list[tuple[int, int]]:
        return self._st.defenders_on_reve(col_1_6)

    def def_public_loc(self, seat: int, d_i: int) -> tuple[str, int, int]:
        loc = self._st.def_loc[seat][d_i]
        if loc[0] in ("SAC", "PARAVENT"):
            return ("SAC_CYCLE", 0, 0)
        return loc

    def player_in_sabotage_cycle(self, seat: int) -> bool:
        return any(self._st.def_loc[seat][i][0] in ("SAC", "PARAVENT") for i in (0, 1))

    def public_saboteurs_in_cycle_count(self) -> int:
        return sum(
            1
            for s in range(self._st.cfg.n_players)
            for i in (0, 1)
            if self._st.def_loc[s][i][0] in ("SAC", "PARAVENT")
        )

    def hand_of(self, seat: int) -> tuple[int | None, int, int]:
        can_see = (
            self._st.paravents_ouverts
            or self.open_paravents
            or (not self.blind_all_paravents and seat == self.observer_seat)
        )
        if can_see:
            return (
                self._st.hand_card[seat],
                self._st.hand_d1[seat],
                self._st.hand_d2[seat],
            )
        has_c = self._st.hand_card[seat] != CARD_NONE
        return (-1 if has_c else CARD_NONE, 0, 0)


class V92Agent(Protocol):
    """Contrat de décision sans fuite d'information pour tous les bots V9.2."""

    open_paravents: bool
    blind_all_paravents: bool
    silo_wave_snapshot: bool

    def choose_setup_trap(self, obs: V92Obs, cells: tuple[int, ...]) -> int: ...
    def choose_setup_alt(self, obs: V92Obs, mtypes: tuple[int, ...]) -> int: ...
    def choose_setup_essaim(
        self, obs: V92Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_vigie(
        self, obs: V92Obs, rays: tuple[int, ...], *, reason: str
    ) -> int: ...
    def seat_wave_priority(
        self, obs: V92Obs, *, is_wave1: bool
    ) -> tuple[int, float]: ...
    def choose_wave_target(
        self, obs: V92Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]: ...
    def choose_duel(
        self,
        obs: V92Obs,
        placed_target: tuple[Any, ...],
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]: ...
    def choose_tambour(self, obs: V92Obs, placed_target: tuple[Any, ...]) -> bool: ...
    def choose_construction_order(
        self, obs: V92Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_nid_parcel(
        self, obs: V92Obs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_gardien_tilt(self, obs: V92Obs, cases: tuple[int, int]) -> int: ...
    def choose_gardien_etalon(
        self, obs: V92Obs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...
    def choose_oiseau_die(
        self, obs: V92Obs, card: int, dice: tuple[int, int]
    ) -> int: ...
    def choose_saboteur_target(
        self, obs: V92Obs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_eclosion_cell(
        self, obs: V92Obs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_reve_etouffer(
        self, obs: V92Obs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_patron_dismantle(
        self, obs: V92Obs, ray: int, slots: tuple[int, ...]
    ) -> int: ...
    def choose_accalmie(
        self, obs: V92Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...


def make_obs(st: V92State, seat: int, agent: V92Agent) -> V92Obs:
    return V92Obs(
        st,
        observer_seat=seat,
        open_paravents=agent.open_paravents,
        blind_all_paravents=agent.blind_all_paravents,
    )


def ordered_seats_m_to_o(cfg: V92Config) -> list[int]:
    return sorted(
        range(cfg.n_players), key=lambda s: PEUPLE_DRAW_PRIORITY[cfg.peuples[s]]
    )


def own_frontier_slots(seat: int, n_players: int) -> tuple[int, int, int, int]:
    left_e = (seat - 1) % n_players
    right_e = seat
    return (left_e * 2, left_e * 2 + 1, right_e * 2, right_e * 2 + 1)


def list_nid_parcels_v92(st: V92State, slot_idx: int) -> tuple[tuple[int, int], ...]:
    if not st.cfg.has_insectes:
        return ()
    r0, r1 = st.cfg.frontier_rays(slot_idx)
    out: list[tuple[int, int]] = []
    for r in (r0, r1):
        for p in range(1, st.cfg.p_max + 1):
            if (
                not st.est_boisee(r, p)
                or st.nids[r][p - 1] != 0
                or st.machines_on_cell(r, p)
            ):
                continue
            out.append((r, p))
    return tuple(out)


def is_tile_placeable_v92(st: V92State, slot_idx: int) -> bool:
    if st.slot_status[slot_idx] != LISIERE_UNCONSTRUCTED:
        return False
    tid = st.cfg.frontier_slots[slot_idx]
    fam = SYNERGY_META[tid][0]
    if fam == FAMILLE_GARDIEN:
        if st.cfg.nb_animaux <= 0:
            return False
        c1, c2 = V9_TRIG_TO_CASES[v9_gardien_trigger_of_tile(tid)]
        return st.piste_gardiens[c1 - 1][0] == 0 or st.piste_gardiens[c2 - 1][0] == 0
    if fam == FAMILLE_REVE:
        return st.cfg.nb_oniriques >= 1 and st.piste_reves[TRACK_LEN - 1] == 0
    if fam == FAMILLE_CROISSANCE:
        return len(list_nid_parcels_v92(st, slot_idx)) > 0
    return False


def list_legal_wave_targets_v92(
    st: V92State, seat: int, *, is_wave1: bool
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    n = cfg.n_players
    peuple = cfg.peuples[seat]
    targets: list[tuple[Any, ...]] = []

    if not is_wave1:
        allowed_rays = tuple(range(n))
        allowed_slots = tuple(range(2 * n))
    elif cfg.palier < 3:
        univ = peuple == "H"
        if univ or st.is_ray_empty(seat):
            allowed_rays = tuple(range(n))
        else:
            r_list = [seat]
            if st.vigie_ray is not None and st.vigie_ray != seat:
                r_list.append(st.vigie_ray)
            allowed_rays = tuple(r_list)
        if univ:
            allowed_slots = tuple(range(2 * n))
        else:
            s_list = list(own_frontier_slots(seat, n))
            if st.vigie_ray is not None:
                for vs in own_frontier_slots(st.vigie_ray, n):
                    if vs not in s_list:
                        s_list.append(vs)
            allowed_slots = tuple(s_list)
    else:
        allowed_rays = tuple(range(n)) if st.is_ray_empty(seat) else (seat,)
        allowed_slots = (
            tuple(range(2 * n)) if peuple == "O" else own_frontier_slots(seat, n)
        )

    for r in allowed_rays:
        for p in range(1, cfg.p_max + 1):
            if st.est_boisee(r, p):
                targets.append(("FORET", r, p))

    for sl in allowed_slots:
        if is_tile_placeable_v92(st, sl) and len(st.defenders_on_frontier(sl)) < 2:
            targets.append(("FRONTIERE", sl))

    if cfg.nb_oniriques >= 1:
        for col_c in range(1, TRACK_LEN + 1):
            if st.piste_reves[col_c - 1] > 0 and len(st.defenders_on_reve(col_c)) < 2:
                targets.append(("REVE", col_c))

    return tuple(targets)


def list_accalmie_options_v92(st: V92State, seat: int) -> tuple[tuple[Any, ...], ...]:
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
            if cfg.palier == 1:
                ok_g = any(g == g_num and t for g, t in st.piste_gardiens)
            else:
                ok_g = any(g == g_num for g, _t in st.piste_gardiens)
            if not ok_g:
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


def _pop_one_defender_to_hand(st: V92State, r: int, p: int) -> None:
    ordered = sorted(
        range(st.cfg.n_players),
        key=lambda s: (0 if s == r else 1, PEUPLE_DRAW_PRIORITY[st.cfg.peuples[s]]),
    )
    for s in ordered:
        for d_i in (1, 0):
            if st.def_loc[s][d_i] == ("FORET", r, p):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                return
    raise AssertionError(f"Aucun Défenseur présent en ({r},{p})")


def fire_trigger_v92(
    st: V92State,
    agent: V92Agent,
    trig_code: int,
    *,
    etape_1_5: int,
    target_ray: int | None = None,
    involved_seats: set[int] | None = None,
) -> None:
    cfg = st.cfg
    if cfg.nb_animaux <= 0:
        return
    st.metrics.trigger_events_by_type[trig_code - 1] += 1
    c1, c2 = V9_TRIG_TO_CASES[trig_code]

    if cfg.palier == 1:
        uprights = [
            (
                c,
                st.piste_gardiens[c - 1][0],
                SYNERGY_META[f"G{st.piste_gardiens[c - 1][0]}"][1],
            )
            for c in (c1, c2)
            if st.piste_gardiens[c - 1][0] > 0 and not st.piste_gardiens[c - 1][1]
        ]
        if not uprights:
            return
        if len(uprights) == 1:
            c_ch, g_ch, _ = uprights[0]
        elif uprights[0][2] != uprights[1][2]:
            c_ch, g_ch, _ = min(uprights, key=lambda it: PEUPLE_DRAW_PRIORITY[it[2]])
        else:
            s_gov = cfg.seat_of(uprights[0][2])
            assert s_gov is not None
            c_ch = agent.choose_gardien_tilt(make_obs(st, s_gov, agent), (c1, c2))
            st.metrics.record_seq_choice(s_gov, 2)
            g_ch = st.piste_gardiens[c_ch - 1][0]
        st.piste_gardiens[c_ch - 1] = (g_ch, True)
        st.metrics.add_ops(etape_1_5, 1)
        st.metrics.gardien_activations_total += 1
        return

    # Paliers 2 et 3 : Frontière locale à plat, sans plafond par tour
    matches: list[tuple[int, int, int, int]] = []
    for c in (c1, c2):
        g_num = st.piste_gardiens[c - 1][0]
        if g_num <= 0:
            continue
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
            matches.append((PEUPLE_DRAW_PRIORITY[cfg.peuples[r_gov]], c, g_num, r_gov))

    matches.sort()
    seats_m2o = ordered_seats_m_to_o(cfg)
    for _prio, _c, g_num, r_gov in matches:
        st.metrics.gardien_activations_total += 1
        if not cfg.etalon:
            continue
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        assert sl is not None
        r0, r1 = cfg.frontier_rays(sl)
        reculable: list[tuple[int, int]] = []
        for r_m in seats_m2o:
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
            continue  # Optimisation BGA obligatoire : 0 cible éligible = 0 clic, 0 geste
        g_opts: tuple[tuple[Any, ...], ...] = (
            ("PASSER",),
            *(("RECULER", rm, mt) for rm, mt in reculable),
        )
        ch = agent.choose_gardien_etalon(make_obs(st, r_gov, agent), tid, g_opts)
        st.metrics.record_seq_choice(r_gov, len(g_opts))
        if ch[0] == "RECULER":
            rm, mt = int(ch[1]), int(ch[2])
            dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
            if dst_p is not None:
                st.mach_pos[rm][mt] = dst_p
                st.metrics.add_ops(etape_1_5, 1)


def apply_final_repousse_v92(st: V92State, *, cause: str = CAUSE_TOUR_7) -> GameOver:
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


def _check_step_invariants(st: V92State) -> None:
    errs = st.audit_invariants()
    if errs:
        st.metrics.invariant_violations += len(errs)
        raise AssertionError(
            f"Violation invariant V9.2 (T{st.tour} E{st.etape}): {errs}"
        )


def _place_wave_pawn(
    st: V92State, seat: int, target: tuple[Any, ...], *, is_wave1: bool, agent: V92Agent
) -> None:
    d_i = next((i for i in (0, 1) if st.def_loc[seat][i][0] == "MAIN"), None)
    if d_i is None or target[0] == "PASSER_IMPASSE":
        return
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    if target[0] == "FORET":
        r, p = int(target[1]), int(target[2])
        st.def_loc[seat][d_i] = ("FORET", r, p)
        st.metrics.add_ops(2, 1)
        if peuple == "M":
            if cfg.palier == 3:
                if st.duel_pos is None:
                    d_opts = (("PASSER",), ("POSER_DUEL", r, p))
                    ch_d = agent.choose_duel(make_obs(st, seat, agent), target, d_opts)
                    if ch_d[0] == "POSER_DUEL":
                        st.duel_pos = (r, p)
                        st.metrics.add_ops(2, 1)
            else:
                parcels: list[tuple[int, int]] = []
                for idx_d in (0, 1):
                    loc_d = st.def_loc[seat][idx_d]
                    if loc_d[0] == "FORET" and (loc_d[1], loc_d[2]) not in parcels:
                        parcels.append((loc_d[1], loc_d[2]))
                d_list: list[tuple[Any, ...]] = [("PASSER",)]
                for rp in parcels:
                    if st.duel_pos != rp:
                        d_list.append(("POSER_DUEL", rp[0], rp[1]))
                if len(d_list) > 1:
                    ch_d = agent.choose_duel(
                        make_obs(st, seat, agent), target, tuple(d_list)
                    )
                    if ch_d[0] == "POSER_DUEL":
                        st.duel_pos = (int(ch_d[1]), int(ch_d[2]))
                        st.metrics.add_ops(2, 1)
    elif target[0] == "FRONTIERE":
        sl = int(target[1])
        if (
            is_wave1
            and cfg.palier == 3
            and peuple == "O"
            and sl not in own_frontier_slots(seat, cfg.n_players)
        ):
            st.metrics.envol_uses += 1
        st.def_loc[seat][d_i] = ("FRONTIERE", sl, 0)
        st.metrics.add_ops(2, 1)
        if (
            cfg.palier == 3
            and peuple == "H"
            and st.tambour is None
            and SYNERGY_META[cfg.frontier_slots[sl]][0] == FAMILLE_REVE
            and agent.choose_tambour(make_obs(st, seat, agent), target)
        ):
            st.tambour = ("FRONTIERE", sl)
            st.metrics.add_ops(2, 1)
    elif target[0] == "REVE":
        col_c = int(target[1])
        st.def_loc[seat][d_i] = ("REVE", col_c, 0)
        st.metrics.add_ops(2, 1)
        if (
            cfg.palier == 3
            and peuple == "H"
            and st.tambour is None
            and agent.choose_tambour(make_obs(st, seat, agent), target)
        ):
            st.tambour = ("REVE", col_c)
            st.metrics.add_ops(2, 1)


def play_v92_game(
    st: V92State, agent: V92Agent, *, check_invariants: bool = True
) -> GameOver:
    """Exécute une partie complète V9.2 (Mise en place + jusqu'à 7 tours en 5 étapes)."""
    cfg = st.cfg
    n = cfg.n_players
    seats_m2o = ordered_seats_m_to_o(cfg)

    # --- Étape 0 : Mise en place ---
    if not st.setup_done:
        if cfg.has_reptiles:
            sr = cfg.seat_of("R")
            assert sr is not None
            if cfg.palier == 3:
                c_cells = tuple(
                    p for p in range(1, cfg.p_max + 1) if not st.machines_on_cell(sr, p)
                ) or tuple(range(1, cfg.p_max + 1))
            else:
                c_cells = tuple(range(1, cfg.p_max + 1))
            p_tr = agent.choose_setup_trap(make_obs(st, sr, agent), c_cells)
            st.pieges[sr][p_tr - 1] = True
            st.r_trap_reserve -= 1
        if cfg.has_entites:
            se = cfg.seat_of("E")
            assert se is not None
            mt_e = agent.choose_setup_alt(
                make_obs(st, se, agent), (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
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
            p1_i, p2_i = agent.choose_setup_essaim(make_obs(st, si, agent), pairs_i)
            st.insectes[si][p1_i - 1] += 1
            st.insectes[si][p2_i - 1] += 1
            st.essaim_reserve -= 2
        st.setup_done = True
        st.etape = 1
        if check_invariants:
            _check_step_invariants(st)

    # --- Boucle des 7 tours ---
    while True:
        # 1. ÉTAPE 1 : Menace (pioche, dé sans lancer fictif, Vigie uniquement en P1/P2)
        st.etape = 1
        st.paravents_ouverts = False
        st.metrics.reset_bga_chain()

        for s in seats_m2o:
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

        if cfg.palier < 3 and cfg.has_oiseaux:
            so = cfg.seat_of("O")
            assert so is not None
            surv_r = tuple(r for r in range(n) if not st.is_ray_empty(r))
            if len(surv_r) > 1:
                dst_v = agent.choose_vigie(
                    make_obs(st, so, agent), surv_r, reason="STEP1"
                )
                st.metrics.record_seq_choice(so, len(surv_r), pre_silence=True)
                if dst_v != st.vigie_ray:
                    st.vigie_ray = dst_v
                    st.metrics.add_ops(1, 1)
        if check_invariants:
            _check_step_invariants(st)

        # 2. ÉTAPE 2 : Pose muette en 2 vagues simultanées définitives
        st.etape = 2
        silo_snap = st.clone() if agent.silo_wave_snapshot else None
        for is_w1, salt_w in ((True, 210), (False, 220)):
            active_seats = [
                s
                for s in range(n)
                if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
            ]
            if not active_seats:
                continue
            if silo_snap is not None:
                # Régime C1_SILO : chacun planifie dans sa bulle isolée, priorité M->O en cas de collision
                planned: dict[int, tuple[Any, ...]] = {}
                for s in active_seats:
                    sim_s = silo_snap.clone()
                    if not is_w1 and st.def_loc[s][0][0] != "MAIN":
                        sim_s.def_loc[s][0] = st.def_loc[s][0]
                    leg_b = list_legal_wave_targets_v92(sim_s, s, is_wave1=is_w1)
                    if leg_b:
                        planned[s] = agent.choose_wave_target(
                            make_obs(sim_s, s, agent), leg_b, is_wave1=is_w1
                        )
                for s in sorted(
                    active_seats, key=lambda x: PEUPLE_DRAW_PRIORITY[cfg.peuples[x]]
                ):
                    real_leg = list_legal_wave_targets_v92(st, s, is_wave1=is_w1)
                    if not real_leg:
                        continue
                    tgt = planned.get(s, real_leg[0])
                    if tgt not in real_leg:
                        tgt = agent.choose_wave_target(
                            make_obs(st, s, agent), real_leg, is_wave1=is_w1
                        )
                    st.metrics.player_decisions += 1
                    _place_wave_pawn(st, s, tgt, is_wave1=is_w1, agent=agent)
            else:
                rem = list(active_seats)
                for tick in (1, 2, 3):
                    if not rem:
                        break
                    ready: list[tuple[int, int, int, int]] = []
                    for s in rem:
                        tk, urg = agent.seat_wave_priority(
                            make_obs(st, s, agent), is_wave1=is_w1
                        )
                        if tk <= tick or tick == 3:
                            prio = PEUPLE_DRAW_PRIORITY[cfg.peuples[s]]
                            ready.append((tick, -round(urg * 1_000_000), prio, s))
                    ready.sort()
                    for _tk, _nurg, _pr, s in ready:
                        real_leg = list_legal_wave_targets_v92(st, s, is_wave1=is_w1)
                        if real_leg:
                            tgt = agent.choose_wave_target(
                                make_obs(st, s, agent), real_leg, is_wave1=is_w1
                            )
                            st.metrics.player_decisions += 1
                            _place_wave_pawn(st, s, tgt, is_wave1=is_w1, agent=agent)
                        rem.remove(s)
                    _ = salt_w
        if check_invariants:
            _check_step_invariants(st)

        # 3. ÉTAPE 3 : Constructions & nettoyage des frontières
        st.etape = 3
        st.metrics.reset_bga_chain()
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
                s0, s1 = agent.choose_construction_order(
                    make_obs(st, s_gov, agent), ((comp[0], comp[1]), (comp[1], comp[0]))
                )
                st.metrics.record_seq_choice(s_gov, 2)
                comp = [s0, s1]
            for sl in comp:
                builders = st.defenders_on_frontier(sl)
                if not is_tile_placeable_v92(st, sl):
                    for sb, db in builders:
                        st.def_loc[sb][db] = ("MAIN", 0, 0)
                    st.metrics.add_ops(3, len(builders))
                    if st.tambour == ("FRONTIERE", sl):
                        st.tambour = None
                        st.metrics.add_ops(3, 1)
                    continue
                tid = cfg.frontier_slots[sl]
                fam, _g, num = SYNERGY_META[tid]
                b_seats = {sb for sb, _ in builders}
                distinct_b = len(b_seats) >= 2
                if fam == FAMILLE_GARDIEN:
                    c1, c2 = V9_TRIG_TO_CASES[v9_gardien_trigger_of_tile(tid)]
                    c_free = c1 if st.piste_gardiens[c1 - 1][0] == 0 else c2
                    st.piste_gardiens[c_free - 1] = (num, False)
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                    st.metrics.add_ops(3, 1 + len(builders))
                    for sb, db in builders:
                        st.def_loc[sb][db] = ("MAIN", 0, 0)
                elif fam == FAMILLE_REVE:
                    st.piste_reves[TRACK_LEN - 1] = num
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                    st.metrics.add_ops(3, 1 + len(builders))
                    for sb, db in builders:
                        st.def_loc[sb][db] = ("MAIN", 0, 0)
                    if st.tambour == ("FRONTIERE", sl):
                        st.tambour = None
                        if st.piste_reves[TRACK_LEN - 2] == 0:
                            st.piste_reves[TRACK_LEN - 1] = 0
                            st.piste_reves[TRACK_LEN - 2] = num
                            st.metrics.add_ops(3, 2)
                            st.metrics.tambour_uses += 1
                        else:
                            st.metrics.add_ops(3, 1)
                else:
                    nid_cells = list_nid_parcels_v92(st, sl)
                    if len(nid_cells) == 1:
                        nr, np = nid_cells[0]
                    else:
                        nr, np = agent.choose_nid_parcel(
                            make_obs(st, s_gov, agent), sl, nid_cells
                        )
                        st.metrics.record_seq_choice(s_gov, len(nid_cells))
                    st.nids[nr][np - 1] = num
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                    st.metrics.add_ops(3, 1 + len(builders))
                    for sb, db in builders:
                        st.def_loc[sb][db] = ("MAIN", 0, 0)
                st.metrics.tiles_built_total += 1
                if st.tour <= 3:
                    st.metrics.tiles_built_t1_t3 += 1
                if distinct_b:
                    fire_trigger_v92(
                        st, agent, V9_TRIG_ENTRAIDE, etape_1_5=3, involved_seats=b_seats
                    )

        orphans = 0
        for sl in range(2 * n):
            for sb, db in st.defenders_on_frontier(sl):
                st.def_loc[sb][db] = ("MAIN", 0, 0)
                orphans += 1
        if orphans > 0:
            st.metrics.add_ops(3, orphans)
        if st.tambour is not None and st.tambour[0] == "FRONTIERE":
            st.tambour = None
            st.metrics.add_ops(3, 1)
        if check_invariants:
            _check_step_invariants(st)

        # 4. ÉTAPE 4 : Engagement (4.A) et Passage unique 1 -> 6 (4.B)
        st.etape = 4
        st.paravents_ouverts = True
        st.metrics.reset_bga_chain()
        st.metrics.add_ops(4, n)

        if cfg.has_oiseaux:
            so = cfg.seat_of("O")
            assert so is not None
            co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
            if 1 <= co <= 12 and d1o > 0 and d2o > 0 and d1o != d2o:
                d_lo, d_hi = min(d1o, d2o), max(d1o, d2o)
                st.metrics.oiseau_2dice_choices += 1
                if st.active_col_tactic(d_lo) != st.active_col_tactic(d_hi):
                    st.metrics.oiseau_2dice_diff_tactic += 1
                ch_do = agent.choose_oiseau_die(
                    make_obs(st, so, agent), co, (d_lo, d_hi)
                )
                st.metrics.record_seq_choice(so, 2)
                st.hand_d1[so], st.hand_d2[so] = ch_do, 0

        for s in seats_m2o:
            c = st.hand_card[s]
            if 1 <= c <= 12:
                mr, mt = unpack_machine_card(c)
                if not st.mach_retired[mr][mt]:
                    st.mach_col[mr][mt] = st.hand_d1[s]
                else:
                    st.mach_boxed[mr][mt] = True
                st.metrics.add_ops(4, 1)
                st.hand_card[s] = CARD_NONE
                st.hand_d1[s] = st.hand_d2[s] = 0

        for s in seats_m2o:
            c = st.hand_card[s]
            if is_saboteur_card(c):
                os_i, od_i = unpack_saboteur_card(c)
                adj = tuple(dict.fromkeys((s, (s - 1) % n, (s + 1) % n)))
                rec_list: list[tuple[int, int]] = []
                for rm in adj:
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                        if (
                            not st.mach_retired[rm][mt]
                            and st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                            is not None
                        ):
                            rec_list.append((rm, mt))
                moved_ray: int | None = None
                if len(rec_list) == 1:
                    rm, mt = rec_list[0]
                    dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                    assert dst_p is not None
                    st.mach_pos[rm][mt] = dst_p
                    st.metrics.add_ops(4, 1)
                    moved_ray = rm
                elif len(rec_list) >= 2:
                    rm, mt = agent.choose_saboteur_target(
                        make_obs(st, s, agent), tuple(rec_list)
                    )
                    st.metrics.record_seq_choice(s, len(rec_list))
                    dst_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                    assert dst_p is not None
                    st.mach_pos[rm][mt] = dst_p
                    st.metrics.add_ops(4, 1)
                    moved_ray = rm
                st.hand_card[s] = CARD_NONE
                st.hand_d1[s] = st.hand_d2[s] = 0
                st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
                st.metrics.add_ops(4, 1)
                st.metrics.saboteurs_resolved += 1
                if moved_ray is not None or cfg.palier == 1:
                    fire_trigger_v92(
                        st, agent, V9_TRIG_FURTIVITE, etape_1_5=4, target_ray=moved_ray
                    )

        if cfg.has_insectes:
            si = cfg.seat_of("I")
            assert si is not None
            active_nids: list[tuple[int, int, int]] = []
            for m_num in range(1, 6):
                for r in range(n):
                    for p in range(1, cfg.p_max + 1):
                        if st.nids[r][p - 1] == m_num:
                            active_nids.append((m_num, r, p))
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
                        dr, dp = d_cells[0]
                    else:
                        dr, dp = agent.choose_eclosion_cell(
                            make_obs(st, si, agent), m_num, tuple(d_cells)
                        )
                        st.metrics.record_seq_choice(si, len(d_cells))
                    st.essaim_reserve -= 1
                    st.insectes[dr][dp - 1] += 1
                    st.metrics.add_ops(4, 1, insect_ops=1)
                st.nid_eclos.add(m_num)

        # 4.B : Passage unique colonne 1 -> 6
        for col_c in range(1, TRACK_LEN + 1):
            r_num = st.piste_reves[col_c - 1]
            defs_r = st.defenders_on_reve(col_c)
            if r_num > 0 and defs_r:
                tid_r = f"R{r_num}"
                s_gov = cfg.seat_of(SYNERGY_META[tid_r][1])
                assert s_gov is not None
                r_seats = {sr for sr, _ in defs_r}
                distinct_r = len(r_seats) >= 2
                has_tamb = cfg.palier == 3 and st.tambour == ("REVE", col_c)
                act_m = [
                    (rm, mt)
                    for rm in seats_m2o
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
                ]
                if len(defs_r) == 1 or not act_m:
                    mode_derive = True
                    st.metrics.reve_derive_count += 1
                else:
                    mode_derive = False
                    st.metrics.reve_etouff_count += 1
                    if len(act_m) == 1:
                        rm, mt = act_m[0]
                    else:
                        rm, mt = agent.choose_reve_etouffer(
                            make_obs(st, s_gov, agent), col_c, tuple(act_m)
                        )
                        st.metrics.record_seq_choice(s_gov, len(act_m))
                    st.mach_col[rm][mt] = 0
                    st.return_to_bag((machine_card_code(rm, mt),))
                    st.metrics.add_ops(4, 1)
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
                        st.metrics.add_ops(4, 1)

                if has_tamb:
                    st.tambour = None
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
                        st.piste_reves[0] = 0
                        st.slot_status[sl_r] = LISIERE_ROOTED
                        st.metrics.add_ops(4, 1)
                        cur_col = 0
                    elif st.piste_reves[cur_col - 2] == 0:
                        st.piste_reves[cur_col - 1] = 0
                        st.piste_reves[cur_col - 2] = r_num
                        cur_col -= 1
                        st.metrics.add_ops(4, 1)
                    else:
                        break

                for sr, dr_i in defs_r:
                    st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
                st.metrics.add_ops(4, len(defs_r))
                if len(defs_r) == 2 and distinct_r:
                    fire_trigger_v92(
                        st, agent, V9_TRIG_ENTRAIDE, etape_1_5=4, involved_seats=r_seats
                    )

            # 4.B2 : Activation en 4 pas linéaires des machines de la colonne col_c
            for rm in seats_m2o:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if st.mach_col[rm][mt] != col_c or st.mach_retired[rm][mt]:
                        continue
                    # Pas 1 : Altérée ?
                    if st.mach_alt[rm][mt]:
                        prev_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                        st.mach_alt[rm][mt] = False
                        st.alt_reserve += 1
                        if prev_p is not None:
                            st.mach_pos[rm][mt] = prev_p
                            st.metrics.add_ops(4, 2)
                            fire_trigger_v92(
                                st, agent, V9_TRIG_FURTIVITE, etape_1_5=4, target_ray=rm
                            )
                        else:
                            st.metrics.add_ops(4, 1)
                        continue

                    # Pas 2 : Déplacement
                    tac = st.active_col_tactic(col_c)
                    dr_rm = st.dernier_rempart(rm)
                    assert dr_rm is not None
                    if tac == TAC_DEVANT:
                        if st.mach_pos[rm][mt] != dr_rm:
                            nxt_p = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                            if nxt_p is not None and not (
                                cfg.palier < 3 and st.duel_pos == (rm, nxt_p)
                            ):
                                st.mach_pos[rm][mt] = nxt_p
                                st.metrics.add_ops(4, 1)
                    elif tac == TAC_AU_LOIN:
                        st.metrics.au_loin_activations += 1
                        p0 = st.mach_pos[rm][mt]
                        p1 = st.next_boisee_vers_coeur(rm, p0)
                        if p1 is None:
                            st.metrics.au_loin_capped_by_dr += 1
                        else:
                            p2 = st.next_boisee_vers_coeur(rm, p1)
                            if p2 is None:
                                st.metrics.au_loin_capped_by_dr += 1
                                st.mach_pos[rm][mt] = p1
                            else:
                                st.mach_pos[rm][mt] = p2
                            st.metrics.add_ops(4, 1)

                    # Pas 3 : Piégée ?
                    p_cur = st.mach_pos[rm][mt]
                    if st.pieges[rm][p_cur - 1]:
                        st.pieges[rm][p_cur - 1] = False
                        st.r_trap_reserve += 1
                        st.metrics.r_traps_triggered += 1
                        prev_p = st.next_boisee_vers_bordure(rm, p_cur)
                        if prev_p is not None:
                            st.mach_pos[rm][mt] = prev_p
                            st.metrics.add_ops(4, 2)
                            fire_trigger_v92(
                                st, agent, V9_TRIG_FURTIVITE, etape_1_5=4, target_ray=rm
                            )
                        else:
                            st.metrics.add_ops(4, 1)
                            if cfg.palier == 1:
                                fire_trigger_v92(
                                    st,
                                    agent,
                                    V9_TRIG_FURTIVITE,
                                    etape_1_5=4,
                                    target_ray=rm,
                                )
                        continue

                    # Pas 4 : Combat sur (rm, p_cur)
                    st.metrics.total_strikes += 1
                    if p_cur == 1:
                        st.metrics.strikes_on_p1 += 1
                    base_s = cfg.dotation[p_cur - 1]
                    if tac == TAC_SUR_PLACE:
                        seuil = base_s + 1
                    elif tac == TAC_AU_LOIN:
                        seuil = max(1, base_s - 1)
                    else:
                        seuil = base_s

                    defs_cell = st.defenders_on_cell(rm, p_cur)
                    d_cnt = len(defs_cell)
                    def_peoples = {cfg.peuples[sd] for sd, _ in defs_cell}
                    for sd, di in defs_cell:
                        st.def_loc[sd][di] = ("MAIN", 0, 0)
                    b_duel = 0
                    if cfg.palier == 3 and st.duel_pos == (rm, p_cur):
                        b_duel = 1
                        st.duel_pos = None
                        st.metrics.duel_uses += 1
                    st.metrics.add_ops(4, d_cnt + b_duel)

                    ins_p = st.insectes[rm][p_cur - 1]
                    if d_cnt + b_duel + ins_p >= seuil:
                        ins_dep = max(0, seuil - d_cnt - b_duel)
                        if ins_dep > 0:
                            st.insectes[rm][p_cur - 1] -= ins_dep
                            st.essaim_reserve += ins_dep
                            st.metrics.add_ops(4, 1, insect_ops=ins_dep)
                        fire_trigger_v92(
                            st, agent, V9_TRIG_PARADE, etape_1_5=4, target_ray=rm
                        )
                        if cfg.palier == 1:
                            contrib = set(def_peoples) | (
                                {"I"} if ins_dep > 0 else set()
                            )
                            if len(contrib) >= 2:
                                fire_trigger_v92(
                                    st, agent, V9_TRIG_ENTRAIDE, etape_1_5=4
                                )
                        continue

                    # Percée (Patron franc : Arbres ou Souches)
                    if cfg.palier < 3 and st.duel_pos == (rm, p_cur):
                        st.duel_pos = None
                        st.metrics.add_ops(4, 1)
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
                    st.metrics.add_ops(4, 1)
                    st.metrics.trees_felled_by_turn[st.tour - 1] += felled

                    need_vigie = False
                    if not st.est_boisee(rm, p_cur):
                        need_vigie = st.vider_case(
                            rm, p_cur, patron_handling_active=patron_hit
                        )
                    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
                        st.temoin_eveil_couche = True
                        st.metrics.add_ops(4, 1)

                    if patron_hit:
                        st.metrics.patron_sanctions += 1
                        act_sl = tuple(
                            sl
                            for sl, tid in enumerate(cfg.frontier_slots)
                            if SYNERGY_META[tid][1] == cfg.peuples[rm]
                            and st.slot_status[sl] == LISIERE_CONSTRUCTED
                        )
                        if len(act_sl) == 1:
                            chosen_sl: int | None = act_sl[0]
                        elif len(act_sl) >= 2:
                            chosen_sl = agent.choose_patron_dismantle(
                                make_obs(st, rm, agent), rm, act_sl
                            )
                            st.metrics.record_seq_choice(rm, len(act_sl))
                        else:
                            chosen_sl = None
                        if chosen_sl is not None:
                            tid_d = cfg.frontier_slots[chosen_sl]
                            fam_d, _gd, num_d = SYNERGY_META[tid_d]
                            extra_ret = 0
                            if fam_d == FAMILLE_REVE:
                                for ci in range(TRACK_LEN):
                                    if st.piste_reves[ci] == num_d:
                                        extra_ret += len(st.defenders_on_reve(ci + 1))
                                        if st.tambour == ("REVE", ci + 1):
                                            extra_ret += 1
                            st.dismantle_tile(chosen_sl)
                            st.metrics.add_ops(4, 1 + extra_ret)
                            st.metrics.patron_dismantles += 1
                        st.patron_ray = None
                        st.return_to_bag((CARD_PATRON,))
                        st.metrics.add_ops(4, 1)

                    if need_vigie and cfg.palier < 3 and cfg.has_oiseaux:
                        so = cfg.seat_of("O")
                        surv_v = tuple(ry for ry in range(n) if not st.is_ray_empty(ry))
                        if so is not None and len(surv_v) > 1:
                            st.vigie_ray = agent.choose_vigie(
                                make_obs(st, so, agent), surv_v, reason="RAZED"
                            )
                            st.metrics.record_seq_choice(so, len(surv_v))
                            st.metrics.add_ops(4, 1)

            # 4.B3 : Retour groupé au sac des jetons Machine de la colonne col_c
            col_cards: list[int] = []
            for rm in seats_m2o:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if st.mach_col[rm][mt] == col_c:
                        st.mach_col[rm][mt] = 0
                        col_cards.append(machine_card_code(rm, mt))
            if col_cards:
                st.return_to_bag(col_cards)
                st.metrics.add_ops(4, 1)

        st.metrics.gardien_active_turns_total += sum(
            1 for g_num, _t in st.piste_gardiens if g_num > 0
        )
        if check_invariants:
            _check_step_invariants(st)

        # 5. ÉTAPE 5 : Fin directe T7, ou Accalmie -> Bilan -> Ménage & Retournement
        st.etape = 5
        st.metrics.reset_bga_chain()
        if all(st.col_flipped) or st.tour >= 7:
            res_end = apply_final_repousse_v92(st, cause=CAUSE_TOUR_7)
            if check_invariants:
                _check_step_invariants(st)
            return res_end

        for s in seats_m2o:
            acc_opts = list_accalmie_options_v92(st, s)
            if len(acc_opts) <= 1:
                continue
            ch_a = agent.choose_accalmie(make_obs(st, s, agent), acc_opts)
            st.metrics.record_seq_choice(s, len(acc_opts))
            act = ch_a[0]
            if act == "PASSER":
                continue
            if act == "INFILTRER_SABOTAGE":
                d_i = int(ch_a[3])
                st.def_loc[s][d_i] = ("SAC", 0, 0)
                st.return_to_bag((saboteur_card_code(s, d_i),))
                st.metrics.add_ops(5, 1)
                st.metrics.saboteurs_infiltrated += 1
            elif act == "POSER_PIEGE_R":
                ra, pa = int(ch_a[1]), int(ch_a[2])
                if cfg.palier == 3:
                    _pop_one_defender_to_hand(st, ra, pa)
                    st.metrics.add_ops(5, 2)
                else:
                    st.metrics.add_ops(5, 1)
                st.pieges[ra][pa - 1] = True
                st.r_trap_reserve -= 1
                st.metrics.r_traps_placed += 1
            elif act == "DEPLACER_PIEGE_R":
                sr, sp, dr, dp = int(ch_a[1]), int(ch_a[2]), int(ch_a[3]), int(ch_a[4])
                if cfg.palier == 3:
                    _pop_one_defender_to_hand(st, dr, dp)
                    st.metrics.add_ops(5, 2)
                else:
                    st.metrics.add_ops(5, 1)
                st.pieges[sr][sp - 1] = False
                st.pieges[dr][dp - 1] = True
                st.metrics.r_traps_moved += 1
            elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                sl_a, ra, pa = int(ch_a[1]), int(ch_a[2]), int(ch_a[3])
                _pop_one_defender_to_hand(st, ra, pa)
                st.root_tile(sl_a)
                st.metrics.add_ops(5, 2)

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
                res_early = apply_final_repousse_v92(st, cause=c_str)
                if check_invariants:
                    _check_step_invariants(st)
                return res_early
            snap = st.clone()
            ed_go = apply_final_repousse_v92(snap, cause=c_str)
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
                "bga_seq_atomic_decisions": snap.metrics.bga_seq_atomic_decisions,
                "gardien_activations_total": snap.metrics.gardien_activations_total,
                "gardien_active_turns_total": snap.metrics.gardien_active_turns_total,
                "trees_by_ray": [sum(row) for row in snap.arbres],
            }
            st.post_early_victory = True

        # 5.3 : Ménage et Retournement de la colonne non retournée la plus à gauche
        m_ops = 0
        for s in range(n):
            for d_i in (0, 1):
                if st.def_loc[s][d_i][0] == "FORET":
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    m_ops += 1
        if cfg.palier == 3 and st.duel_pos is not None:
            st.duel_pos = None
            m_ops += 1
        if cfg.palier == 3 and st.tambour is not None:
            st.tambour = None
            m_ops += 1

        had_tilt = st.temoin_eveil_couche
        st.temoin_eveil_couche = False
        if cfg.palier == 1:
            for ci in range(TRACK_LEN):
                gn, tl = st.piste_gardiens[ci]
                if gn > 0 and tl:
                    st.piste_gardiens[ci] = (gn, False)
                    had_tilt = True
        if cfg.nb_animaux >= 1 and had_tilt:
            m_ops += 1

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
            _check_step_invariants(st)


class RandomLegalV92Agent:
    """Agent légal déterministe (hasard uniforme via engine.rng) pour le fuzzer d'invariants et le plancher B0."""

    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False

    def __init__(self) -> None:
        self._salt: int = 0

    def _pick(self, obs: V92Obs, options: Sequence[Any]) -> Any:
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

    def choose_setup_trap(self, obs: V92Obs, cells: tuple[int, ...]) -> int:
        return int(self._pick(obs, cells))

    def choose_setup_alt(self, obs: V92Obs, mtypes: tuple[int, ...]) -> int:
        return int(self._pick(obs, mtypes))

    def choose_setup_essaim(
        self, obs: V92Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def choose_vigie(self, obs: V92Obs, rays: tuple[int, ...], *, reason: str) -> int:
        _ = reason
        return int(self._pick(obs, rays))

    def seat_wave_priority(self, obs: V92Obs, *, is_wave1: bool) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: V92Obs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        return self._pick(obs, legal)

    def choose_duel(
        self,
        obs: V92Obs,
        placed_target: tuple[Any, ...],
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = placed_target
        return self._pick(obs, options)

    def choose_tambour(self, obs: V92Obs, placed_target: tuple[Any, ...]) -> bool:
        _ = placed_target
        return bool(self._pick(obs, (False, True)))

    def choose_construction_order(
        self, obs: V92Obs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def choose_nid_parcel(
        self, obs: V92Obs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        return self._pick(obs, cells)

    def choose_gardien_tilt(self, obs: V92Obs, cases: tuple[int, int]) -> int:
        return int(self._pick(obs, cases))

    def choose_gardien_etalon(
        self, obs: V92Obs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        return self._pick(obs, options)

    def choose_oiseau_die(self, obs: V92Obs, card: int, dice: tuple[int, int]) -> int:
        _ = card
        return int(self._pick(obs, dice))

    def choose_saboteur_target(
        self, obs: V92Obs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, targets)

    def choose_eclosion_cell(
        self, obs: V92Obs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        return self._pick(obs, cells)

    def choose_reve_etouffer(
        self, obs: V92Obs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = col_1_6
        return self._pick(obs, machines)

    def choose_patron_dismantle(
        self, obs: V92Obs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        return int(self._pick(obs, slots))

    def choose_accalmie(
        self, obs: V92Obs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        return self._pick(obs, options)


def _fuzz_chunk(args: tuple[int, int]) -> int:
    from campaigns.designs import ALL_394_ORIENTED_ASSISES

    start_i, end_i = args
    profs = tuple(RAY_PROFILES.keys())
    starts = ((1, 2), (1, 3), (2, 3), (2, 4))
    for idx in range(start_i, end_i):
        assise = ALL_394_ORIENTED_ASSISES[idx % len(ALL_394_ORIENTED_ASSISES)]
        pal = (idx % 3) + 1
        etal = (idx % 2) == 1 and pal >= 2
        three_t = (idx % 5) == 0 and pal == 3
        prof_id = profs[idx % len(profs)]
        sb, sa = starts[(idx // 3) % len(starts)]
        cfg = V92Config(
            n_players=assise.n_players,
            peuples=assise.peuples,
            exp_seed=920_000 + pal * 1000,
            rep_id=idx,
            palier=pal,
            etalon=etal,
            three_tactics=three_t,
            ray_profile_id=prof_id,
            start_bull_pos=sb,
            start_abat_pos=sa,
            continue_after_early_victory=True,
        )
        st = V92State(cfg)
        ag = RandomLegalV92Agent()
        res = play_v92_game(st, ag, check_invariants=True)
        assert 1 <= res.tour_fin <= 7 and 0.0 <= res.ratio_arbres <= 1.0
        assert st.metrics.invariant_violations == 0
        if pal == 3:
            assert st.metrics.bga_pre_silence_pauses == 0
        if not etal and (pal < 3 or not cfg.has_humains):
            assert st.metrics.early_victory_cause not in (
                CAUSE_SOMMEIL_PATRON,
                CAUSE_SOMMEIL_AND_EVEIL,
            )
    return end_i - start_i


if __name__ == "__main__":
    n_total = 2000
    n_workers = max(1, (os.cpu_count() or 2) - 1)
    t0 = time.perf_counter()
    step = n_total // n_workers
    chunks = [
        (w * step, n_total if w == n_workers - 1 else (w + 1) * step)
        for w in range(n_workers)
    ]
    with multiprocessing.Pool(processes=n_workers) as pool:
        done = sum(pool.map(_fuzz_chunk, chunks))
    dt = time.perf_counter() - t0
    print(
        f"BRIQUE 2/4 OK : {done} parties fuzzées (P1..P3, 5 profils, 4 départs, Étalon & 3 tactiques) "
        f"à 0 défaut sur {n_workers} workers PyPy en {dt:.2f}s ({done / dt:.0f} parties/s)."
    )
