"""Brique 1/3 : Coeur scelle Livret humain + arbitrages 14 dec. + sondes D, E1 et E2."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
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
    ANIMAUX_SAUVAGES,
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
    MATRICE_PAIRES,
    PEUPLE_TO_ID,
    PEUPLES_ONIRIQUES,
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

TAC_AU_LOIN: str = "AU_LOIN"
TAC_DEVANT: str = "DEVANT"
TAC_SUR_PLACE: str = "SUR_PLACE"

FACE_DOTATIONS: dict[int, tuple[int, ...]] = {
    1: (2, 2, 2, 2, 3),
    2: (1, 1, 3, 3, 3),
}

PISTE_TACTIQUES: dict[int, tuple[str, str]] = {
    1: (TAC_AU_LOIN, TAC_SUR_PLACE),
    2: (TAC_SUR_PLACE, TAC_DEVANT),
    3: (TAC_AU_LOIN, TAC_SUR_PLACE),
    4: (TAC_DEVANT, TAC_SUR_PLACE),
    5: (TAC_SUR_PLACE, TAC_DEVANT),
    6: (TAC_DEVANT, TAC_SUR_PLACE),
}

ORDER_FAMILIES: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
PRIO_FAMILIES: dict[str, int] = {p: idx for idx, p in enumerate(ORDER_FAMILIES)}


@dataclass(frozen=True, slots=True)
class SondeConfig:
    n_players: int = 4
    peuples: tuple[str, ...] = ("M", "R", "O", "H")
    exp_seed: int = 20261215
    rep_id: int = 0
    etalon: bool = False
    face: int = 1
    start_bull_pos: int = 1
    start_abat_pos: int = 2
    probe_d_oiseau_fin_vague2: bool = False
    probe_e1_cumul_alt: bool = False
    probe_e2_piege_libre: bool = False

    dotation: tuple[int, ...] = field(init=False)
    p_max: int = field(init=False)
    trees_per_ray: int = field(init=False)
    total_init_trees: int = field(init=False)
    frontier_slots: tuple[str, ...] = field(init=False)
    nb_animaux: int = field(init=False)
    nb_oniriques: int = field(init=False)

    def __post_init__(self) -> None:
        assert 3 <= self.n_players <= 6 and len(self.peuples) == self.n_players
        dot = FACE_DOTATIONS[self.face]
        p_m = len(dot)
        assert 1 <= self.start_bull_pos < p_m and 1 <= self.start_abat_pos < p_m
        slots: list[str] = []
        for s in range(self.n_players):
            p_l = self.peuples[s]
            p_r = self.peuples[(s + 1) % self.n_players]
            t0, t1 = MATRICE_PAIRES[f"{p_l}_{p_r}"]
            slots.extend((t0, t1))
        object.__setattr__(self, "dotation", dot)
        object.__setattr__(self, "p_max", p_m)
        object.__setattr__(self, "trees_per_ray", sum(dot))
        object.__setattr__(self, "total_init_trees", self.n_players * sum(dot))
        object.__setattr__(self, "frontier_slots", tuple(slots))
        object.__setattr__(
            self, "nb_animaux", sum(1 for p in self.peuples if p in ANIMAUX_SAUVAGES)
        )
        object.__setattr__(
            self, "nb_oniriques", sum(1 for p in self.peuples if p in PEUPLES_ONIRIQUES)
        )

    def seat_of(self, peuple: str) -> int | None:
        for idx, code in enumerate(self.peuples):
            if code == peuple:
                return idx
        return None

    def frontier_rays(self, slot_idx: int) -> tuple[int, int]:
        edge_idx = slot_idx // 2
        r_l, r_r = edge_idx, (edge_idx + 1) % self.n_players
        return (r_l, r_r) if (slot_idx % 2 == 0) else (r_r, r_l)

    def peuple_prio(self, peuple: str) -> int:
        return PRIO_FAMILIES[peuple]

    def ordered_seats(self) -> list[int]:
        return sorted(range(self.n_players), key=lambda s: PRIO_FAMILIES[self.peuples[s]])

    def col_tactic(self, col_1_6: int, flipped: bool) -> str:
        t0, t1 = PISTE_TACTIQUES[col_1_6]
        return t1 if flipped else t0

    def allowed_triggers(self, tile_id: str) -> tuple[int, ...]:
        return (v9_gardien_trigger_of_tile(tile_id),)


@dataclass
class SondeMetrics:
    phys_ops: int = 0
    bga_n2_pauses: int = 0
    _last_n2_actor: int = -1
    oiseau_2dice_choices: int = 0
    oiseau_2dice_diff_tactic: int = 0
    alt_placed: int = 0
    alt_stacked: int = 0
    alt_triggered: int = 0
    traps_laid: int = 0
    traps_under_mach: int = 0
    traps_stacked: int = 0
    traps_triggered: int = 0
    dr_breaches: int = 0
    tiles_t1_t3: int = 0
    tiles_total: int = 0
    gardien_acts: int = 0
    gardien_turns: int = 0
    saboteurs_resolved: int = 0
    patron_sanctions: int = 0

    def clone(self) -> SondeMetrics:
        return SondeMetrics(
            phys_ops=self.phys_ops,
            bga_n2_pauses=self.bga_n2_pauses,
            _last_n2_actor=self._last_n2_actor,
            oiseau_2dice_choices=self.oiseau_2dice_choices,
            oiseau_2dice_diff_tactic=self.oiseau_2dice_diff_tactic,
            alt_placed=self.alt_placed,
            alt_stacked=self.alt_stacked,
            alt_triggered=self.alt_triggered,
            traps_laid=self.traps_laid,
            traps_under_mach=self.traps_under_mach,
            traps_stacked=self.traps_stacked,
            traps_triggered=self.traps_triggered,
            dr_breaches=self.dr_breaches,
            tiles_t1_t3=self.tiles_t1_t3,
            tiles_total=self.tiles_total,
            gardien_acts=self.gardien_acts,
            gardien_turns=self.gardien_turns,
            saboteurs_resolved=self.saboteurs_resolved,
            patron_sanctions=self.patron_sanctions,
        )

    def reset_chain(self) -> None:
        self._last_n2_actor = -1

    def record_pause(self, seat: int, n_legal: int, *, count_n2: bool = True) -> None:
        if n_legal >= 2 and count_n2 and seat != self._last_n2_actor:
            self.bga_n2_pauses += 1
            self._last_n2_actor = seat

    def record_sim_window(self, n_active: int) -> None:
        if n_active > 0:
            self.bga_n2_pauses += 1
            self._last_n2_actor = -1


class SondeState:
    def __init__(self, cfg: SondeConfig, *, _empty: bool = False) -> None:
        self.cfg = cfg
        if _empty:
            return
        n, p_m = cfg.n_players, cfg.p_max
        self.tour: int = 1
        self.etape: int = 1
        self.paravents_ouverts: bool = False
        self.repousse_applied: bool = False
        self.col_flipped: list[bool] = [False] * TRACK_LEN
        self.arbres: list[list[int]] = [list(cfg.dotation) for _ in range(n)]
        self.souches: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.insectes: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.pieges: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.nids: list[list[int]] = [[0] * p_m for _ in range(n)]

        self.mach_pos: list[list[int]] = [
            [cfg.start_abat_pos, cfg.start_bull_pos] for _ in range(n)
        ]
        self.mach_retired: list[list[bool]] = [[False, False] for _ in range(n)]
        self.mach_alt: list[list[int]] = [[0, 0] for _ in range(n)]
        self.mach_col: list[list[int]] = [[0, 0] for _ in range(n)]
        self.mach_boxed: list[list[bool]] = [[False, False] for _ in range(n)]

        init_bag = [
            machine_card_code(r, mt)
            for r in range(n)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        ] + [CARD_PATRON]
        self.bag: list[int] = shuffle_deterministic(
            init_bag, cfg.exp_seed, cfg.rep_id, SRC_MACHINE_SHUFFLE, 1, 0
        )
        self.reshuf_count: int = 0
        self.hand_card: list[int] = [CARD_NONE] * n
        self.hand_d1: list[int] = [0] * n
        self.hand_d2: list[int] = [0] * n
        self.def_loc: list[list[tuple[str, int, int]]] = [
            [("MAIN", 0, 0), ("MAIN", 0, 0)] for _ in range(n)
        ]
        self.slot_status: list[int] = [LISIERE_UNCONSTRUCTED] * (2 * n)
        self.gardiens_by_trig: list[list[int]] = [[], [], []]
        self.reve_by_col: list[int] = [0] * TRACK_LEN
        self.temoin_eveil_couche: bool = False
        self.patron_ray: int | None = None
        self.duel_pos: tuple[int, int] | None = None
        self.tambour_reve: int = 0

        self.r_trap_reserve: int = 2 if "R" in cfg.peuples else 0
        self.alt_reserve: int = 3 if "E" in cfg.peuples else 0
        self.essaim_reserve: int = 5 if "I" in cfg.peuples else 0

        # Dotations fixes de mise en place (Section 2.3.6 - zero Tour 0)
        sr = cfg.seat_of("R")
        if sr is not None:
            self.pieges[sr][cfg.start_abat_pos] = 1
            self.r_trap_reserve -= 1
        se = cfg.seat_of("E")
        if se is not None:
            self.mach_alt[se][MACHINE_ABATTEUSE] = 1
            self.alt_reserve -= 1
        si = cfg.seat_of("I")
        if si is not None:
            self.insectes[si][cfg.start_abat_pos - 1] += 1
            self.insectes[si][cfg.start_abat_pos] += 1
            self.essaim_reserve -= 2

        self.metrics: SondeMetrics = SondeMetrics()

    def clone(self) -> SondeState:
        st = SondeState(self.cfg, _empty=True)
        st.tour, st.etape = self.tour, self.etape
        st.paravents_ouverts = self.paravents_ouverts
        st.repousse_applied = self.repousse_applied
        st.col_flipped = list(self.col_flipped)
        st.arbres = [list(r) for r in self.arbres]
        st.souches = [list(r) for r in self.souches]
        st.insectes = [list(r) for r in self.insectes]
        st.pieges = [list(r) for r in self.pieges]
        st.nids = [list(r) for r in self.nids]
        st.mach_pos = [list(r) for r in self.mach_pos]
        st.mach_retired = [list(r) for r in self.mach_retired]
        st.mach_alt = [list(r) for r in self.mach_alt]
        st.mach_col = [list(r) for r in self.mach_col]
        st.mach_boxed = [list(r) for r in self.mach_boxed]
        st.bag, st.reshuf_count = list(self.bag), self.reshuf_count
        st.hand_card = list(self.hand_card)
        st.hand_d1, st.hand_d2 = list(self.hand_d1), list(self.hand_d2)
        st.def_loc = [list(r) for r in self.def_loc]
        st.slot_status = list(self.slot_status)
        st.gardiens_by_trig = [list(r) for r in self.gardiens_by_trig]
        st.reve_by_col = list(self.reve_by_col)
        st.temoin_eveil_couche = self.temoin_eveil_couche
        st.patron_ray = self.patron_ray
        st.duel_pos = self.duel_pos
        st.tambour_reve = self.tambour_reve
        st.r_trap_reserve = self.r_trap_reserve
        st.alt_reserve = self.alt_reserve
        st.essaim_reserve = self.essaim_reserve
        st.metrics = self.metrics.clone()
        return st

    def est_boisee(self, r: int, p: int) -> bool:
        return 1 <= p <= self.cfg.p_max and (self.arbres[r][p - 1] + self.souches[r][p - 1]) > 0

    def is_ray_empty(self, r: int) -> bool:
        return all((self.arbres[r][i] + self.souches[r][i]) == 0 for i in range(self.cfg.p_max))

    def dernier_rempart(self, r: int) -> int | None:
        for p in range(self.cfg.p_max, 0, -1):
            if self.est_boisee(r, p):
                return p
        return None

    def next_boisee_vers_coeur(self, r: int, from_p: int) -> int | None:
        for p in range(from_p + 1, self.cfg.p_max + 1):
            if self.est_boisee(r, p):
                return p
        return None

    def next_boisee_vers_bordure(self, r: int, from_p: int) -> int | None:
        for p in range(from_p - 1, 0, -1):
            if self.est_boisee(r, p):
                return p
        return None

    def active_col_tactic(self, col_1_6: int) -> str:
        return self.cfg.col_tactic(col_1_6, self.col_flipped[col_1_6 - 1])

    def reve_col(self, r_num: int) -> int | None:
        for ci, rn in enumerate(self.reve_by_col):
            if rn == r_num:
                return ci + 1
        return None

    def defenders_on_cell(self, r: int, p: int) -> list[tuple[int, int]]:
        return [
            (s, d_i)
            for s in range(self.cfg.n_players)
            for d_i in (0, 1)
            if self.def_loc[s][d_i] == ("FORET", r, p)
        ]

    def defenders_on_frontier(self, slot_idx: int) -> list[tuple[int, int]]:
        return [
            (s, d_i)
            for s in range(self.cfg.n_players)
            for d_i in (0, 1)
            if self.def_loc[s][d_i] == ("FRONTIERE", slot_idx, 0)
        ]

    def defenders_on_reve_tile(self, r_num: int) -> list[tuple[int, int]]:
        return [
            (s, d_i)
            for s in range(self.cfg.n_players)
            for d_i in (0, 1)
            if self.def_loc[s][d_i] == ("REVE", r_num, 0)
        ]

    def machines_on_cell(self, r: int, p: int) -> list[int]:
        return [
            mt
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not self.mach_retired[r][mt] and self.mach_pos[r][mt] == p
        ]

    def slot_of_tile(self, tile_id: str) -> int | None:
        for idx, tid in enumerate(self.cfg.frontier_slots):
            if tid == tile_id:
                return idx
        return None

    def return_to_bag(self, cards: Sequence[int]) -> None:
        valid = [c for c in cards if c != CARD_NONE]
        if not valid:
            return
        self.bag.extend(valid)
        self.reshuf_count = min(255, self.reshuf_count + 1)
        self.bag = shuffle_deterministic(
            self.bag,
            self.cfg.exp_seed,
            self.cfg.rep_id,
            SRC_MACHINE_SHUFFLE,
            self.tour,
            200 + self.reshuf_count,
        )
        self.metrics.reset_chain()

    def draw_from_bag(self) -> tuple[int, int]:
        boxed = 0
        while self.bag:
            card = self.bag.pop(0)
            if 1 <= card <= 12:
                r_m, mt_m = unpack_machine_card(card)
                if self.is_ray_empty(r_m):
                    self.mach_boxed[r_m][mt_m] = True
                    boxed += 1
                    continue
            return card, boxed
        return CARD_NONE, boxed

    def vider_parcelle(self, r: int, p: int) -> None:
        ops = 0
        m_num = self.nids[r][p - 1]
        if m_num > 0:
            self.nids[r][p - 1] = 0
            sl = self.slot_of_tile(f"M{m_num}")
            if sl is not None:
                self.slot_status[sl] = LISIERE_UNCONSTRUCTED
            ops += 1
        for s, d_i in self.defenders_on_cell(r, p):
            self.def_loc[s][d_i] = ("MAIN", 0, 0)
            ops += 1
        tr = self.pieges[r][p - 1]
        if tr > 0:
            self.pieges[r][p - 1] = 0
            self.r_trap_reserve += tr
            ops += tr
        if self.duel_pos == (r, p):
            self.duel_pos = None
            ops += 1
        ins = self.insectes[r][p - 1]
        if ins > 0:
            self.insectes[r][p - 1] = 0
            self.essaim_reserve += ins
            ops += ins
        if self.is_ray_empty(r):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if not self.mach_retired[r][mt]:
                    if self.mach_alt[r][mt] > 0:
                        self.alt_reserve += self.mach_alt[r][mt]
                        ops += self.mach_alt[r][mt]
                        self.mach_alt[r][mt] = 0
                    if self.mach_col[r][mt] != 0:
                        self.mach_col[r][mt] = 0
                        self.mach_boxed[r][mt] = True
                        ops += 1
                    self.mach_retired[r][mt] = True
                    self.mach_pos[r][mt] = 0
                    ops += 1
        else:
            dst = self.next_boisee_vers_bordure(r, p) or self.next_boisee_vers_coeur(r, p)
            assert dst is not None
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if not self.mach_retired[r][mt] and self.mach_pos[r][mt] == p:
                    self.mach_pos[r][mt] = dst
                    ops += 1
        self.metrics.phys_ops += ops

    def dismantle_tile(self, slot_idx: int) -> int:
        tid = self.cfg.frontier_slots[slot_idx]
        fam, _gov, num = SYNERGY_META[tid]
        extra = 0
        if fam == FAMILLE_GARDIEN:
            for t_list in self.gardiens_by_trig:
                if num in t_list:
                    t_list.remove(num)
        elif fam == FAMILLE_REVE:
            for ci in range(TRACK_LEN):
                if self.reve_by_col[ci] == num:
                    self.reve_by_col[ci] = 0
            defs_r = self.defenders_on_reve_tile(num)
            for s, d_i in defs_r:
                self.def_loc[s][d_i] = ("MAIN", 0, 0)
            extra += len(defs_r)
            if self.tambour_reve == num:
                self.tambour_reve = 0
                extra += 1
        else:
            for r in range(self.cfg.n_players):
                for pi in range(self.cfg.p_max):
                    if self.nids[r][pi] == num:
                        self.nids[r][pi] = 0
        self.slot_status[slot_idx] = LISIERE_UNCONSTRUCTED
        return extra

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        g_rep = r_rep = n_rep = 0
        for idx, st_code in enumerate(self.slot_status):
            if st_code == LISIERE_ROOTED:
                fam = SYNERGY_META[self.cfg.frontier_slots[idx]][0]
                if fam == FAMILLE_GARDIEN:
                    g_rep += 1
                elif fam == FAMILLE_REVE:
                    r_rep += 1
                else:
                    n_rep += 1
        return g_rep, r_rep, n_rep

    def audit_invariants(self) -> list[str]:
        errs: list[str] = []
        n, p_m = self.cfg.n_players, self.cfg.p_max
        for r in range(n):
            for p in range(1, p_m + 1):
                a, s = self.arbres[r][p - 1], self.souches[r][p - 1]
                if a < 0 or s < 0 or (a + s) > self.cfg.dotation[p - 1]:
                    errs.append(f"Bois invalide ({r},{p})")
                if not self.cfg.probe_e2_piege_libre and self.pieges[r][p - 1] > 1:
                    errs.append("Empilement Piege sans E2")
                if (a + s) == 0 and (
                    self.machines_on_cell(r, p)
                    or self.defenders_on_cell(r, p)
                    or self.insectes[r][p - 1] != 0
                    or self.pieges[r][p - 1] != 0
                    or self.nids[r][p - 1] != 0
                    or self.duel_pos == (r, p)
                ):
                    errs.append(f"Objet sur parcelle vide ({r},{p})")
        if sum(sum(r) for r in self.pieges) + self.r_trap_reserve != (
            2 if "R" in self.cfg.peuples else 0
        ):
            errs.append("Conservation Pieges violee")
        if sum(sum(r) for r in self.mach_alt) + self.alt_reserve != (
            3 if "E" in self.cfg.peuples else 0
        ):
            errs.append("Conservation Alterations violee")
        if not self.cfg.probe_e1_cumul_alt and any(
            x > 1 for row in self.mach_alt for x in row
        ):
            errs.append("Cumul Alteration sans E1")
        if sum(sum(r) for r in self.insectes) + self.essaim_reserve != (
            5 if "I" in self.cfg.peuples else 0
        ):
            errs.append("Conservation Insectes violee")
        if self.tambour_reve != 0 and (
            "H" not in self.cfg.peuples or self.reve_col(self.tambour_reve) is None
        ):
            errs.append("Tambour invalide")
        seen_g: set[int] = set()
        for ti, gl in enumerate(self.gardiens_by_trig):
            if len(gl) > 2:
                errs.append("Plus de 2 Gardiens sur un bandeau")
            for gn in gl:
                if gn in seen_g or (ti + 1) not in self.cfg.allowed_triggers(f"G{gn}"):
                    errs.append(f"Gardien G{gn} mal place")
                seen_g.add(gn)
        if self.etape >= 4 and any(
            self.def_loc[s][d][0] == "FRONTIERE" for s in range(n) for d in (0, 1)
        ):
            errs.append("Defenseur oublie sur frontiere apres Etape 3")
        hands = [c for c in self.hand_card if c != CARD_NONE]
        if self.bag.count(CARD_PATRON) + (1 if self.patron_ray is not None else 0) != 1:
            errs.append("Conservation Patron violee")
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                mc = machine_card_code(r, mt)
                cnt = (
                    self.bag.count(mc)
                    + hands.count(mc)
                    + (1 if self.mach_col[r][mt] > 0 else 0)
                    + (1 if self.mach_boxed[r][mt] else 0)
                )
                if cnt != 1:
                    errs.append(f"Conservation Machine ({r},{mt}) violee")
        return errs


@dataclass(frozen=True, slots=True)
class SondeObs:
    _st: SondeState
    observer_seat: int
    open_paravents: bool = False

    @property
    def cfg(self) -> SondeConfig:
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
    def duel_pos(self) -> tuple[int, int] | None:
        return self._st.duel_pos

    @property
    def tambour_reve(self) -> int:
        return self._st.tambour_reve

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

    def pieges(self, r: int, p: int) -> int:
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

    def mach_state(self, r: int, mt: int) -> tuple[int, bool, int, int, bool]:
        return (
            self._st.mach_pos[r][mt],
            self._st.mach_retired[r][mt],
            self._st.mach_alt[r][mt],
            self._st.mach_col[r][mt],
            self._st.mach_boxed[r][mt],
        )

    def slot_status(self, slot_idx: int) -> int:
        return self._st.slot_status[slot_idx]

    def gardiens_on_trig(self, trig_1_3: int) -> tuple[int, ...]:
        return tuple(self._st.gardiens_by_trig[trig_1_3 - 1])

    def active_gardiens_count(self) -> int:
        return sum(len(x) for x in self._st.gardiens_by_trig)

    def reve_at(self, col_1_6: int) -> int:
        return self._st.reve_by_col[col_1_6 - 1]

    def reve_col(self, r_num: int) -> int | None:
        return self._st.reve_col(r_num)

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        return self._st.count_rooted_by_family()

    def defenders_on_cell_count(self, r: int, p: int) -> int:
        return len(self._st.defenders_on_cell(r, p))

    def defenders_on_frontier(self, slot_idx: int) -> list[tuple[int, int]]:
        return self._st.defenders_on_frontier(slot_idx)

    def defenders_on_reve_tile(self, r_num: int) -> list[tuple[int, int]]:
        return self._st.defenders_on_reve_tile(r_num)

    def def_public_loc(self, seat: int, d_i: int) -> tuple[str, int, int]:
        loc = self._st.def_loc[seat][d_i]
        return ("EN_INFILTRATION", 0, 0) if loc[0] in ("SAC", "PARAVENT") else loc

    def public_infiltrations_count(self) -> int:
        return sum(
            1
            for s in range(self._st.cfg.n_players)
            for i in (0, 1)
            if self._st.def_loc[s][i][0] in ("SAC", "PARAVENT")
        )

    def hand_of(self, seat: int) -> tuple[int | None, int, int]:
        if self._st.paravents_ouverts or self.open_paravents or seat == self.observer_seat:
            return (
                self._st.hand_card[seat],
                self._st.hand_d1[seat],
                self._st.hand_d2[seat],
            )
        return (-1 if self._st.hand_card[seat] != CARD_NONE else CARD_NONE, 0, 0)


class SondeAgent(Protocol):
    open_paravents: bool
    def seat_wave_priority(self, obs: SondeObs, *, is_wave1: bool) -> tuple[int, float]: ...
    def choose_wave_target(self, obs: SondeObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool) -> tuple[Any, ...]: ...
    def choose_duel(self, obs: SondeObs, r: int, p: int) -> bool: ...
    def choose_tambour(self, obs: SondeObs, r_num: int) -> bool: ...
    def choose_construction_order(self, obs: SondeObs, pairs: tuple[tuple[int, int], ...]) -> tuple[int, int]: ...
    def choose_gardien_bandeau(self, obs: SondeObs, slot_idx: int, triggers: tuple[int, ...]) -> int: ...
    def choose_nid_parcel(self, obs: SondeObs, slot_idx: int, cells: tuple[tuple[int, int], ...]) -> tuple[int, int]: ...
    def choose_gardien_etalon(self, obs: SondeObs, tile_id: str, options: tuple[tuple[Any, ...], ...]) -> tuple[Any, ...]: ...
    def choose_oiseau_die(self, obs: SondeObs, card: int, dice: tuple[int, int]) -> int: ...
    def choose_saboteur_target(self, obs: SondeObs, targets: tuple[tuple[int, int], ...]) -> tuple[int, int]: ...
    def choose_eclosion_cell(self, obs: SondeObs, m_num: int, cells: tuple[tuple[int, int], ...]) -> tuple[int, int]: ...
    def choose_reve_etouffer(self, obs: SondeObs, col_1_6: int, machines: tuple[tuple[int, int], ...]) -> tuple[int, int]: ...
    def choose_patron_dismantle(self, obs: SondeObs, ray: int, slots: tuple[int, ...]) -> int: ...
    def choose_accalmie(self, obs: SondeObs, options: tuple[tuple[Any, ...], ...]) -> tuple[Any, ...]: ...


def own_frontier_slots(seat: int, n_players: int) -> tuple[int, int, int, int]:
    left_e, right_e = (seat - 1) % n_players, seat
    return (left_e * 2, left_e * 2 + 1, right_e * 2, right_e * 2 + 1)


def list_nid_parcels(st: SondeState, slot_idx: int) -> tuple[tuple[int, int], ...]:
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
    st: SondeState, seat: int, *, is_wave1: bool
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    n = cfg.n_players
    peuple = cfg.peuples[seat]
    allowed_rays = (
        tuple(range(n)) if (not is_wave1 or st.is_ray_empty(seat)) else (seat,)
    )
    allowed_slots = (
        tuple(range(2 * n))
        if (not is_wave1 or peuple == "O")
        else own_frontier_slots(seat, n)
    )
    out: list[tuple[Any, ...]] = [
        ("FORET", r, p)
        for r in allowed_rays
        for p in range(1, cfg.p_max + 1)
        if st.est_boisee(r, p)
    ]
    # Arbitrage B1 : accueil libre sur toute tuile A construire ayant moins de 2 Defenseurs
    for sl in allowed_slots:
        if st.slot_status[sl] == LISIERE_UNCONSTRUCTED and len(st.defenders_on_frontier(sl)) < 2:
            out.append(("FRONTIERE", sl))
    for r_num in st.reve_by_col:
        if r_num > 0 and len(st.defenders_on_reve_tile(r_num)) < 2:
            out.append(("REVE", r_num))
    return tuple(out)


def list_accalmie_options(st: SondeState, seat: int) -> tuple[tuple[Any, ...], ...]:
    if st.tour >= 7 or all(st.col_flipped):
        return (("PASSER",),)
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    n = cfg.n_players
    opts: list[tuple[Any, ...]] = [("PASSER",)]

    if not any(st.def_loc[seat][i][0] in ("SAC", "PARAVENT") for i in (0, 1)):
        seen: set[tuple[int, int]] = set()
        for d_i in (0, 1):
            loc = st.def_loc[seat][d_i]
            if loc[0] == "FORET" and (loc[1], loc[2]) not in seen:
                seen.add((loc[1], loc[2]))
                opts.append(("INFILTRER_SABOTAGE", loc[1], loc[2], d_i))

    if peuple == "R":
        dests = [
            (r, p)
            for r in range(n)
            for p in range(1, cfg.p_max + 1)
            if st.est_boisee(r, p)
            and len(st.defenders_on_cell(r, p)) >= 1
            and (
                cfg.probe_e2_piege_libre
                or (st.pieges[r][p - 1] == 0 and not st.machines_on_cell(r, p))
            )
        ]
        if st.r_trap_reserve >= 1:
            for dr, dp in dests:
                opts.append(("POSER_PIEGE_R", dr, dp))
        sources = [
            (sr, sp)
            for sr in range(n)
            for sp in range(1, cfg.p_max + 1)
            if st.pieges[sr][sp - 1] >= 1
        ]
        for sr, sp in sources:
            for dr, dp in dests:
                if (sr, sp) != (dr, dp):
                    opts.append(("DEPLACER_PIEGE_R", sr, sp, dr, dp))

    if peuple in ("M", "R", "O", "I"):
        target_fam = FAMILLE_CROISSANCE if peuple == "I" else FAMILLE_GARDIEN
        for sl, tid in enumerate(cfg.frontier_slots):
            if st.slot_status[sl] != LISIERE_CONSTRUCTED:
                continue
            fam, gov, _num = SYNERGY_META[tid]
            if fam != target_fam or gov != peuple:
                continue
            for r in cfg.frontier_rays(sl):
                for p in range(1, cfg.p_max + 1):
                    if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1:
                        kind = "ENRACINER_NID" if peuple == "I" else "ENRACINER_GARDIEN"
                        opts.append((kind, sl, r, p))
    return tuple(opts)


def _pop_defender(st: SondeState, r: int, p: int) -> None:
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


def _fire_trigger(
    st: SondeState,
    agent: SondeAgent,
    trig_code: int,
    *,
    target_ray: int | None = None,
    involved_seats: set[int] | None = None,
    track: bool = True,
) -> None:
    cfg = st.cfg
    if cfg.nb_animaux <= 0:
        return
    matches: list[tuple[int, int, int, int]] = []
    for idx_g, g_num in enumerate(st.gardiens_by_trig[trig_code - 1]):
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        if sl is None:
            continue
        r_gov, r_part = cfg.frontier_rays(sl)
        ok_pf = trig_code in (V9_TRIG_PARADE, V9_TRIG_FURTIVITE) and target_ray in (r_gov, r_part)
        ok_en = trig_code == V9_TRIG_ENTRAIDE and involved_seats is not None and r_gov in involved_seats
        if ok_pf or ok_en:
            matches.append((cfg.peuple_prio(cfg.peuples[r_gov]), idx_g, g_num, r_gov))
    matches.sort()
    seats_ord = cfg.ordered_seats()
    for _pr, _ig, g_num, r_gov in matches:
        if track:
            st.metrics.gardien_acts += 1
        if not cfg.etalon:
            continue
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        assert sl is not None
        r0, r1 = cfg.frontier_rays(sl)
        rec = [
            (rm, mt)
            for rm in seats_ord
            if rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not st.mach_retired[rm][mt]
            and st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt]) is not None
        ]
        if not rec:
            continue
        g_opts: tuple[tuple[Any, ...], ...] = (("PASSER",), *(("RECULER", rm, mt) for rm, mt in rec))
        ch = agent.choose_gardien_etalon(SondeObs(st, r_gov, agent.open_paravents), tid, g_opts)
        if track:
            st.metrics.record_pause(r_gov, len(g_opts))
        if ch[0] == "RECULER":
            rm, mt = int(ch[1]), int(ch[2])
            dst = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
            if dst is not None:
                st.mach_pos[rm][mt] = dst
                if track:
                    st.metrics.phys_ops += 1


def apply_final_repousse(st: SondeState, *, cause: str = CAUSE_TOUR_7) -> GameOver:
    cfg = st.cfg
    if not st.repousse_applied:
        quotas = [0] * cfg.n_players
        for sl, st_code in enumerate(st.slot_status):
            if st_code == LISIERE_ROOTED:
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
                flip = min(rem, st.souches[r][p - 1])
                if flip > 0:
                    st.arbres[r][p - 1] += flip
                    st.souches[r][p - 1] -= flip
                    rem -= flip
                    st.metrics.phys_ops += flip
        st.repousse_applied = True
    tot = sum(sum(row) for row in st.arbres)
    return GameOver(
        tour_fin=st.tour,
        cause_fin=cause,
        score_arbres=tot,
        ratio_arbres=tot / float(cfg.total_init_trees),
    )


def _resolve_oiseau_die(
    st: SondeState, agent: SondeAgent, *, count_n2_pause: bool, track: bool
) -> None:
    so = st.cfg.seat_of("O")
    if so is None:
        return
    co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
    if 1 <= co <= 12 and d1o > 0 and d2o > 0:
        if d1o != d2o:
            d_lo, d_hi = min(d1o, d2o), max(d1o, d2o)
            if track:
                st.metrics.oiseau_2dice_choices += 1
                if st.active_col_tactic(d_lo) != st.active_col_tactic(d_hi):
                    st.metrics.oiseau_2dice_diff_tactic += 1
            ch = agent.choose_oiseau_die(
                SondeObs(st, so, agent.open_paravents), co, (d_lo, d_hi)
            )
            if track:
                st.metrics.record_pause(so, 2, count_n2=count_n2_pause)
            st.hand_d1[so], st.hand_d2[so] = ch, 0
        else:
            st.hand_d2[so] = 0


def play_sonde_game(
    st: SondeState, agent: SondeAgent, *, check_invariants: bool = True
) -> GameOver:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()

    while True:
        # --- Etape 1 : Menace (paravents fermes) ---
        st.etape = 1
        st.paravents_ouverts = False
        st.metrics.reset_chain()
        for s in seats_ord:
            while True:
                c, boxed = st.draw_from_bag()
                st.metrics.phys_ops += boxed
                if c == CARD_PATRON:
                    # Tout OK #4 : Le Patron se pose devant le rayon du piocheur meme rase
                    st.patron_ray = s
                    st.metrics.phys_ops += 2
                    continue
                if is_saboteur_card(c):
                    os_i, od_i = unpack_saboteur_card(c)
                    st.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
                st.hand_card[s] = c
                if c != CARD_NONE:
                    st.metrics.phys_ops += 1
                break
        for s in range(n):
            c = st.hand_card[s]
            if c == CARD_NONE or is_saboteur_card(c):
                st.hand_d1[s] = st.hand_d2[s] = 0
            else:
                p_code = cfg.peuples[s]
                p_id = PEUPLE_TO_ID[p_code]
                st.hand_d1[s] = roll_d6(cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 0)
                if p_code == "O":
                    st.hand_d2[s] = roll_d6(cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 1)
                    st.metrics.phys_ops += 2
                else:
                    st.hand_d2[s] = 0
                    st.metrics.phys_ops += 1

        # --- Etape 2 : Pose muette en 2 vagues + Ouverture des paravents ---
        st.etape = 2
        for is_w1 in (True, False):
            rem = [s for s in range(n) if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))]
            for tick in (1, 2, 3):
                if not rem:
                    break
                ready: list[tuple[int, int, int, int]] = []
                for s in rem:
                    tk, urg = agent.seat_wave_priority(
                        SondeObs(st, s, agent.open_paravents), is_wave1=is_w1
                    )
                    if tk <= tick or tick == 3:
                        ready.append((tick, -round(urg * 1_000_000), cfg.peuple_prio(cfg.peuples[s]), s))
                ready.sort()
                for _tk, _nu, _pr, s in ready:
                    leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                    d_i = next((i for i in (0, 1) if st.def_loc[s][i][0] == "MAIN"), None)
                    if leg and d_i is not None:
                        tgt = agent.choose_wave_target(
                            SondeObs(st, s, agent.open_paravents), leg, is_wave1=is_w1
                        )
                        if tgt[0] == "FORET":
                            rf, pf = int(tgt[1]), int(tgt[2])
                            st.def_loc[s][d_i] = ("FORET", rf, pf)
                            st.metrics.phys_ops += 1
                            if (
                                cfg.peuples[s] == "M"
                                and st.duel_pos is None
                                and agent.choose_duel(SondeObs(st, s, agent.open_paravents), rf, pf)
                            ):
                                st.duel_pos = (rf, pf)
                                st.metrics.phys_ops += 1
                        elif tgt[0] == "FRONTIERE":
                            st.def_loc[s][d_i] = ("FRONTIERE", int(tgt[1]), 0)
                            st.metrics.phys_ops += 1
                        elif tgt[0] == "REVE":
                            rn = int(tgt[1])
                            st.def_loc[s][d_i] = ("REVE", rn, 0)
                            st.metrics.phys_ops += 1
                            if (
                                cfg.peuples[s] == "H"
                                and st.tambour_reve == 0
                                and agent.choose_tambour(SondeObs(st, s, agent.open_paravents), rn)
                            ):
                                st.tambour_reve = rn
                                st.metrics.phys_ops += 1
                    rem.remove(s)

        # Sonde D : choix du de des Oiseaux en fin de 2e vague (0 pause sequentielle BGA)
        if cfg.probe_d_oiseau_fin_vague2:
            _resolve_oiseau_die(st, agent, count_n2_pause=False, track=True)
        st.paravents_ouverts = True
        if check_invariants:
            assert st.audit_invariants() == []

        # --- Etape 3 : Constructions (paravents ouverts) & nettoyage frontieres ---
        st.etape = 3
        st.metrics.reset_chain()
        for s_gov in seats_ord:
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
                    SondeObs(st, s_gov, agent.open_paravents), ((comp[0], comp[1]), (comp[1], comp[0]))
                )
                comp = [s0, s1]
            for sl in comp:
                tid = cfg.frontier_slots[sl]
                fam, _g, num = SYNERGY_META[tid]
                builders = st.defenders_on_frontier(sl)
                b_seats = {sb for sb, _ in builders}
                entered = False
                if fam == FAMILLE_GARDIEN and cfg.nb_animaux >= 1:
                    avail_tr = tuple(
                        t for t in cfg.allowed_triggers(tid) if len(st.gardiens_by_trig[t - 1]) < 2
                    )
                    if avail_tr:
                        if len(avail_tr) == 1:
                            tr_ch = avail_tr[0]
                        else:
                            tr_ch = agent.choose_gardien_bandeau(
                                SondeObs(st, s_gov, agent.open_paravents), sl, avail_tr
                            )
                            st.metrics.record_pause(s_gov, len(avail_tr))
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
                                SondeObs(st, s_gov, agent.open_paravents), sl, ncells
                            )
                            st.metrics.record_pause(s_gov, len(ncells))
                        st.nids[nr][np - 1] = num
                        entered = True
                if entered:
                    st.slot_status[sl] = LISIERE_CONSTRUCTED
                    for sb, db in builders:
                        st.def_loc[sb][db] = ("MAIN", 0, 0)
                    st.metrics.phys_ops += 1 + len(builders)
                    st.metrics.tiles_total += 1
                    if st.tour <= 3:
                        st.metrics.tiles_t1_t3 += 1
                    if len(b_seats) >= 2:
                        _fire_trigger(st, agent, V9_TRIG_ENTRAIDE, involved_seats=b_seats)
        for sl in range(2 * n):
            for sb, db in st.defenders_on_frontier(sl):
                st.def_loc[sb][db] = ("MAIN", 0, 0)
                st.metrics.phys_ops += 1

        # --- Etape 4 : Engagement (4.A) et Assaut des cases 1 a 6 (4.B) ---
        st.etape = 4
        st.metrics.reset_chain()
        st.metrics.phys_ops += n
        if not cfg.probe_d_oiseau_fin_vague2:
            _resolve_oiseau_die(st, agent, count_n2_pause=True, track=True)

        for s in seats_ord:
            c = st.hand_card[s]
            if 1 <= c <= 12:
                mr, mt = unpack_machine_card(c)
                if not st.mach_retired[mr][mt]:
                    st.mach_col[mr][mt] = st.hand_d1[s]
                else:
                    st.mach_boxed[mr][mt] = True
                st.metrics.phys_ops += 1
                st.hand_card[s] = CARD_NONE
                st.hand_d1[s] = st.hand_d2[s] = 0

        for s in seats_ord:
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
                if len(rec_l) == 1:
                    rm, mt = rec_l[0]
                    moved_r = rm
                elif len(rec_l) >= 2:
                    rm, mt = agent.choose_saboteur_target(
                        SondeObs(st, s, agent.open_paravents), tuple(rec_l)
                    )
                    st.metrics.record_pause(s, len(rec_l))
                    moved_r = rm
                if moved_r is not None:
                    dst = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                    assert dst is not None
                    st.mach_pos[rm][mt] = dst
                    st.metrics.phys_ops += 1
                st.hand_card[s] = CARD_NONE
                st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
                st.metrics.phys_ops += 1
                st.metrics.saboteurs_resolved += 1
                if moved_r is not None:
                    _fire_trigger(st, agent, V9_TRIG_FURTIVITE, target_ray=moved_r)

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
                k_sp = min(2 if cfg.etalon else 1, st.essaim_reserve)
                if k_sp <= 0:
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
                            SondeObs(st, si, agent.open_paravents), m_num, tuple(d_cells)
                        )
                        st.metrics.record_pause(si, len(d_cells))
                    st.essaim_reserve -= 1
                    st.insectes[dr_c][dp_c - 1] += 1
                    st.metrics.phys_ops += 1

        se = cfg.seat_of("E")
        for col_c in range(1, TRACK_LEN + 1):
            r_num = st.reve_by_col[col_c - 1]
            defs_r = st.defenders_on_reve_tile(r_num) if r_num > 0 else []
            if r_num > 0 and defs_r:
                tid_r = f"R{r_num}"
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
                    mode_glisser = False
                    if len(act_m) == 1:
                        rm, mt = act_m[0]
                    else:
                        rm, mt = agent.choose_reve_etouffer(
                            SondeObs(st, s_gov, agent.open_paravents), col_c, tuple(act_m)
                        )
                        st.metrics.record_pause(s_gov, len(act_m))
                    st.mach_col[rm][mt] = 0
                    st.return_to_bag((machine_card_code(rm, mt),))
                    st.metrics.phys_ops += 1
                    if (
                        se is not None
                        and se in r_seats
                        and st.alt_reserve > 0
                        and not st.mach_retired[rm][mt]
                        and (cfg.probe_e1_cumul_alt or st.mach_alt[rm][mt] == 0)
                    ):
                        if st.mach_alt[rm][mt] >= 1:
                            st.metrics.alt_stacked += 1
                        st.mach_alt[rm][mt] += 1
                        st.alt_reserve -= 1
                        st.metrics.alt_placed += 1
                        st.metrics.phys_ops += 1
                else:
                    mode_glisser = True

                if has_tamb:
                    st.tambour_reve = 0
                    st.metrics.phys_ops += 1

                n_gliss = (1 if cfg.etalon else 0) + (1 if mode_glisser else 0) + (1 if has_tamb else 0)
                cur_col = col_c
                for _ in range(n_gliss):
                    if cur_col == 0:
                        break
                    if cur_col == 1:
                        sl_r = st.slot_of_tile(tid_r)
                        assert sl_r is not None
                        st.reve_by_col[0] = 0
                        st.slot_status[sl_r] = LISIERE_ROOTED
                        st.metrics.phys_ops += 1
                        cur_col = 0
                    elif st.reve_by_col[cur_col - 2] == 0:
                        st.reve_by_col[cur_col - 1] = 0
                        st.reve_by_col[cur_col - 2] = r_num
                        cur_col -= 1
                        st.metrics.phys_ops += 1
                    else:
                        break

                for sr, dr_i in defs_r:
                    st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
                st.metrics.phys_ops += len(defs_r)
                if len(defs_r) == 2 and len(r_seats) >= 2:
                    _fire_trigger(st, agent, V9_TRIG_ENTRAIDE, involved_seats=r_seats)

            for rm in seats_ord:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if st.mach_col[rm][mt] != col_c or st.mach_retired[rm][mt]:
                        continue
                    # Pas 1 : Alteree ?
                    if st.mach_alt[rm][mt] > 0:
                        st.mach_alt[rm][mt] -= 1
                        st.alt_reserve += 1
                        st.metrics.alt_triggered += 1
                        prev_p = st.next_boisee_vers_bordure(rm, st.mach_pos[rm][mt])
                        if prev_p is not None:
                            st.mach_pos[rm][mt] = prev_p
                            st.metrics.phys_ops += 2
                            _fire_trigger(st, agent, V9_TRIG_FURTIVITE, target_ray=rm)
                        else:
                            st.metrics.phys_ops += 1
                        st.mach_col[rm][mt] = 0
                        st.return_to_bag((machine_card_code(rm, mt),))
                        st.metrics.phys_ops += 1
                        continue

                    # Pas 2 : Deplacement (Avancer)
                    tac = st.active_col_tactic(col_c)
                    dr_rm = st.dernier_rempart(rm)
                    assert dr_rm is not None
                    if tac == TAC_DEVANT:
                        nxt = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                        if nxt is not None:
                            st.mach_pos[rm][mt] = nxt
                            st.metrics.phys_ops += 1
                    elif tac == TAC_AU_LOIN:
                        p1 = st.next_boisee_vers_coeur(rm, st.mach_pos[rm][mt])
                        if p1 is not None:
                            p2 = st.next_boisee_vers_coeur(rm, p1)
                            st.mach_pos[rm][mt] = p2 if p2 is not None else p1
                            st.metrics.phys_ops += 1

                    # Pas 3 : Piegee ?
                    p_cur = st.mach_pos[rm][mt]
                    if st.pieges[rm][p_cur - 1] > 0:
                        st.pieges[rm][p_cur - 1] -= 1
                        st.r_trap_reserve += 1
                        st.metrics.traps_triggered += 1
                        prev_p = st.next_boisee_vers_bordure(rm, p_cur)
                        if prev_p is not None:
                            st.mach_pos[rm][mt] = prev_p
                            st.metrics.phys_ops += 2
                            _fire_trigger(st, agent, V9_TRIG_FURTIVITE, target_ray=rm)
                        else:
                            st.metrics.phys_ops += 1
                        st.mach_col[rm][mt] = 0
                        st.return_to_bag((machine_card_code(rm, mt),))
                        st.metrics.phys_ops += 1
                        continue

                    # Pas 4 : Combat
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
                    b_duel = 1 if st.duel_pos == (rm, p_cur) else 0
                    if b_duel:
                        st.duel_pos = None
                    st.metrics.phys_ops += d_cnt + b_duel
                    ins_p = st.insectes[rm][p_cur - 1]

                    if d_cnt + b_duel + ins_p >= seuil:
                        ins_dep = max(0, seuil - d_cnt - b_duel)
                        if ins_dep > 0:
                            st.insectes[rm][p_cur - 1] -= ins_dep
                            st.essaim_reserve += ins_dep
                            st.metrics.phys_ops += 1
                        _fire_trigger(st, agent, V9_TRIG_PARADE, target_ray=rm)
                        st.mach_col[rm][mt] = 0
                        st.return_to_bag((machine_card_code(rm, mt),))
                        st.metrics.phys_ops += 1
                        continue

                    # Percee
                    patron_hit = st.patron_ray == rm
                    is_dr = p_cur == dr_rm
                    if is_dr:
                        st.metrics.dr_breaches += 1
                    a_b, s_b = st.arbres[rm][p_cur - 1], st.souches[rm][p_cur - 1]
                    if is_dr or patron_hit:
                        st.arbres[rm][p_cur - 1] = 0
                        st.souches[rm][p_cur - 1] = 0
                    elif mt == MACHINE_ABATTEUSE:
                        st.arbres[rm][p_cur - 1] = 0
                        st.souches[rm][p_cur - 1] = s_b + a_b - 1
                    else:
                        st.arbres[rm][p_cur - 1] = a_b - (1 if a_b >= 1 else 0)
                        st.souches[rm][p_cur - 1] = 0
                    st.metrics.phys_ops += 1

                    if not st.est_boisee(rm, p_cur):
                        st.vider_parcelle(rm, p_cur)
                    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
                        st.temoin_eveil_couche = True
                        st.metrics.phys_ops += 1

                    if patron_hit:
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
                                SondeObs(st, rm, agent.open_paravents), rm, act_sl
                            )
                            st.metrics.record_pause(rm, len(act_sl))
                        if chosen_sl is not None:
                            extra = st.dismantle_tile(chosen_sl)
                            st.metrics.phys_ops += 1 + extra
                        st.patron_ray = None
                        st.return_to_bag((CARD_PATRON,))
                        st.metrics.phys_ops += 1

                    if st.mach_col[rm][mt] == col_c:
                        st.mach_col[rm][mt] = 0
                        st.return_to_bag((machine_card_code(rm, mt),))
                        st.metrics.phys_ops += 1

        st.metrics.gardien_turns += sum(len(x) for x in st.gardiens_by_trig)
        if check_invariants:
            assert st.audit_invariants() == []

        # --- Etape 5 : Fin Tour 7, ou Accalmie simultanee -> Bilan -> Menage ---
        st.etape = 5
        st.metrics.reset_chain()
        if all(st.col_flipped) or st.tour >= 7:
            go = apply_final_repousse(st, cause=CAUSE_TOUR_7)
            if check_invariants:
                assert st.audit_invariants() == []
            return go

        snap = st.clone()
        planned: dict[int, tuple[Any, ...]] = {}
        for s in seats_ord:
            opts_0 = list_accalmie_options(snap, s)
            if len(opts_0) > 1:
                planned[s] = agent.choose_accalmie(
                    SondeObs(snap, s, agent.open_paravents), opts_0
                )
        if planned:
            st.metrics.record_sim_window(len(planned))
            # Priorite absolue a son propre pion pour tout joueur qui s'infiltre (5.3.1)
            for s in seats_ord:
                ch = planned.get(s)
                if ch is not None and ch[0] == "INFILTRER_SABOTAGE":
                    d_i = int(ch[3])
                    st.def_loc[s][d_i] = ("SAC", 0, 0)
                    st.return_to_bag((saboteur_card_code(s, d_i),))
                    st.metrics.phys_ops += 1
            for s in seats_ord:
                ch = planned.get(s)
                if ch is None or ch[0] in ("PASSER", "INFILTRER_SABOTAGE"):
                    continue
                cur_opts = list_accalmie_options(st, s)
                if ch not in cur_opts:
                    if len(cur_opts) <= 1:
                        continue
                    ch = agent.choose_accalmie(
                        SondeObs(st, s, agent.open_paravents), cur_opts
                    )
                    st.metrics.record_pause(s, len(cur_opts))
                act = ch[0]
                if act == "POSER_PIEGE_R":
                    dr, dp = int(ch[1]), int(ch[2])
                    if st.machines_on_cell(dr, dp):
                        st.metrics.traps_under_mach += 1
                    if st.pieges[dr][dp - 1] >= 1:
                        st.metrics.traps_stacked += 1
                    _pop_defender(st, dr, dp)
                    st.pieges[dr][dp - 1] += 1
                    st.r_trap_reserve -= 1
                    st.metrics.traps_laid += 1
                    st.metrics.phys_ops += 2
                elif act == "DEPLACER_PIEGE_R":
                    sr, sp, dr, dp = int(ch[1]), int(ch[2]), int(ch[3]), int(ch[4])
                    if st.machines_on_cell(dr, dp):
                        st.metrics.traps_under_mach += 1
                    if st.pieges[dr][dp - 1] >= 1:
                        st.metrics.traps_stacked += 1
                    _pop_defender(st, dr, dp)
                    st.pieges[sr][sp - 1] -= 1
                    st.pieges[dr][dp - 1] += 1
                    st.metrics.traps_laid += 1
                    st.metrics.phys_ops += 2
                elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                    sl_a, ra, pa = int(ch[1]), int(ch[2]), int(ch[3])
                    _pop_defender(st, ra, pa)
                    st.dismantle_tile(sl_a)
                    st.slot_status[sl_a] = LISIERE_ROOTED
                    st.metrics.phys_ops += 2

        g_rep, r_rep, _n_rep = st.count_rooted_by_family()
        ev_ok = not st.temoin_eveil_couche and g_rep >= cfg.nb_animaux + 1
        som_ok = r_rep >= cfg.nb_oniriques + 1
        if ev_ok or som_ok:
            cause = (
                CAUSE_SOMMEIL_AND_EVEIL
                if (ev_ok and som_ok)
                else (CAUSE_SOMMEIL_PATRON if som_ok else CAUSE_EVEIL_FORET)
            )
            go = apply_final_repousse(st, cause=cause)
            if check_invariants:
                assert st.audit_invariants() == []
            return go

        # 5.3 Menage (Le Patron reste en place s'il surveille encore un rayon)
        for s in range(n):
            for d_i in (0, 1):
                if st.def_loc[s][d_i][0] == "FORET":
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    st.metrics.phys_ops += 1
        if st.duel_pos is not None:
            st.duel_pos = None
            st.metrics.phys_ops += 1
        if cfg.nb_animaux >= 1 and st.temoin_eveil_couche:
            st.metrics.phys_ops += 1
        st.temoin_eveil_couche = False
        for ci in range(TRACK_LEN):
            if not st.col_flipped[ci]:
                st.col_flipped[ci] = True
                st.metrics.phys_ops += 1
                break
        st.paravents_ouverts = False
        st.tour += 1
        if check_invariants:
            assert st.audit_invariants() == []


class RandomSondeAgent:
    open_paravents: bool = False

    def __init__(self) -> None:
        self._salt: int = 0

    def _pick(self, obs: SondeObs, options: Sequence[Any]) -> Any:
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

    def seat_wave_priority(self, obs: SondeObs, *, is_wave1: bool) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(self, obs: SondeObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool) -> tuple[Any, ...]:
        _ = is_wave1
        return self._pick(obs, legal)

    def choose_duel(self, obs: SondeObs, r: int, p: int) -> bool:
        _ = (r, p)
        return bool(self._pick(obs, (False, True)))

    def choose_tambour(self, obs: SondeObs, r_num: int) -> bool:
        _ = r_num
        return bool(self._pick(obs, (False, True)))

    def choose_construction_order(self, obs: SondeObs, pairs: tuple[tuple[int, int], ...]) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def choose_gardien_bandeau(self, obs: SondeObs, slot_idx: int, triggers: tuple[int, ...]) -> int:
        _ = slot_idx
        return int(self._pick(obs, triggers))

    def choose_nid_parcel(self, obs: SondeObs, slot_idx: int, cells: tuple[tuple[int, int], ...]) -> tuple[int, int]:
        _ = slot_idx
        return self._pick(obs, cells)

    def choose_gardien_etalon(self, obs: SondeObs, tile_id: str, options: tuple[tuple[Any, ...], ...]) -> tuple[Any, ...]:
        _ = tile_id
        return self._pick(obs, options)

    def choose_oiseau_die(self, obs: SondeObs, card: int, dice: tuple[int, int]) -> int:
        _ = card
        return int(self._pick(obs, dice))

    def choose_saboteur_target(self, obs: SondeObs, targets: tuple[tuple[int, int], ...]) -> tuple[int, int]:
        return self._pick(obs, targets)

    def choose_eclosion_cell(self, obs: SondeObs, m_num: int, cells: tuple[tuple[int, int], ...]) -> tuple[int, int]:
        _ = m_num
        return self._pick(obs, cells)

    def choose_reve_etouffer(self, obs: SondeObs, col_1_6: int, machines: tuple[tuple[int, int], ...]) -> tuple[int, int]:
        _ = col_1_6
        return self._pick(obs, machines)

    def choose_patron_dismantle(self, obs: SondeObs, ray: int, slots: tuple[int, ...]) -> int:
        _ = ray
        return int(self._pick(obs, slots))

    def choose_accalmie(self, obs: SondeObs, options: tuple[tuple[Any, ...], ...]) -> tuple[Any, ...]:
        return self._pick(obs, options)


if __name__ == "__main__":
    from campaigns.designs import ALL_394_ORIENTED_ASSISES

    n_ok = 0
    for idx in range(400):
        assise = ALL_394_ORIENTED_ASSISES[idx % len(ALL_394_ORIENTED_ASSISES)]
        sb, sa = (1, 2) if (idx % 2 == 0) else (2, 3)
        cfg_t = SondeConfig(
            n_players=assise.n_players,
            peuples=assise.peuples,
            exp_seed=20261215,
            rep_id=idx,
            etalon=(idx % 3 != 0),
            face=1 + (idx % 2),
            start_bull_pos=sb,
            start_abat_pos=sa,
            probe_d_oiseau_fin_vague2=bool(idx & 1),
            probe_e1_cumul_alt=bool(idx & 2),
            probe_e2_piege_libre=bool(idx & 4),
        )
        st_t = SondeState(cfg_t)
        go_t = play_sonde_game(st_t, RandomSondeAgent(), check_invariants=True)
        assert 1 <= go_t.tour_fin <= 7 and 0.0 <= go_t.ratio_arbres <= 1.0
        n_ok += 1
    print(f"ETAPE 1/3 OK : {n_ok} parties fuzzees (8 combinaisons D/E1/E2, Faces 1&2) a 0 defaut.")
