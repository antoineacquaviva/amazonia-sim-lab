"""État du plateau, profils matériels, cases boisées, compteurs BGA et invariants (100 % stdlib PyPy 3.11)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from engine.rng import SRC_MACHINE_SHUFFLE, shuffle_deterministic
from engine.state import (
    ANIMAUX_SAUVAGES,
    CARD_NONE,
    CARD_PATRON,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MATRICE_PAIRES,
    PEUPLES_ONIRIQUES,
    SYNERGY_META,
    TRACK_LEN,
    V9_CASE_TO_TRIG,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
    v9_gardien_trigger_of_tile,
)

TAC_DEVANT: str = "DEVANT"
TAC_SUR_PLACE: str = "SUR_PLACE"
TAC_AU_LOIN: str = "AU_LOIN"

RAY_PROFILES: dict[str, tuple[int, ...]] = {
    "P5_12233": (1, 2, 2, 3, 3),  # 5 cases, 11 arbres (Standard actuel)
    "P5_12333": (1, 2, 3, 3, 3),  # 5 cases, 12 arbres (Cœur durci)
    "P5_11333": (1, 1, 3, 3, 3),  # 5 cases, 11 arbres (Raide)
    "P4_1233": (1, 2, 3, 3),  # 4 cases, 9 arbres  (Rayon court)
    "P5_22223": (2, 2, 2, 2, 3),  # 5 cases, 11 arbres (Doux / Découverte)
}

COL_EVOL_2TAC: dict[int, tuple[str, str]] = {
    1: (TAC_DEVANT, TAC_SUR_PLACE),
    2: (TAC_DEVANT, TAC_SUR_PLACE),
    3: (TAC_DEVANT, TAC_SUR_PLACE),
    4: (TAC_DEVANT, TAC_SUR_PLACE),
    5: (TAC_SUR_PLACE, TAC_DEVANT),
    6: (TAC_DEVANT, TAC_SUR_PLACE),
}

COL_EVOL_3TAC: dict[int, tuple[str, str]] = {
    1: (TAC_AU_LOIN, TAC_SUR_PLACE),
    2: (TAC_SUR_PLACE, TAC_DEVANT),
    3: (TAC_AU_LOIN, TAC_SUR_PLACE),
    4: (TAC_DEVANT, TAC_SUR_PLACE),
    5: (TAC_SUR_PLACE, TAC_DEVANT),
    6: (TAC_DEVANT, TAC_SUR_PLACE),
}


@dataclass(frozen=True, slots=True)
class V92Config:
    """Paramétrage immuable d'une partie V9.2 (Paliers 1..3, profils de rayon, départs et sonde 3 tactiques)."""

    n_players: int = 4
    peuples: tuple[str, ...] = ("M", "R", "H", "I")
    exp_seed: int = 20261210
    rep_id: int = 0
    palier: int = 3
    etalon: bool = False
    three_tactics: bool = False
    ray_profile_id: str = "P5_12233"
    start_bull_pos: int = 2
    start_abat_pos: int = 3
    continue_after_early_victory: bool = True

    dotation: tuple[int, ...] = field(init=False)
    p_max: int = field(init=False)
    trees_per_ray: int = field(init=False)
    total_init_trees: int = field(init=False)
    frontier_slots: tuple[str, ...] = field(init=False)
    nb_animaux: int = field(init=False)
    nb_oniriques: int = field(init=False)

    def __post_init__(self) -> None:
        assert 3 <= self.n_players <= 6 and len(self.peuples) == self.n_players
        assert self.palier in (1, 2, 3)
        assert self.ray_profile_id in RAY_PROFILES
        dot = RAY_PROFILES[self.ray_profile_id]
        p_m = len(dot)
        assert 1 <= self.start_bull_pos <= p_m and 1 <= self.start_abat_pos <= p_m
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

    @property
    def has_mammiferes(self) -> bool:
        return "M" in self.peuples

    @property
    def has_reptiles(self) -> bool:
        return "R" in self.peuples

    @property
    def has_oiseaux(self) -> bool:
        return "O" in self.peuples

    @property
    def has_humains(self) -> bool:
        return "H" in self.peuples

    @property
    def has_entites(self) -> bool:
        return "E" in self.peuples

    @property
    def has_insectes(self) -> bool:
        return "I" in self.peuples

    def seat_of(self, peuple: str) -> int | None:
        for idx, code in enumerate(self.peuples):
            if code == peuple:
                return idx
        return None

    def frontier_rays(self, slot_idx: int) -> tuple[int, int]:
        edge_idx = slot_idx // 2
        r_left = edge_idx
        r_right = (edge_idx + 1) % self.n_players
        return (r_left, r_right) if (slot_idx % 2 == 0) else (r_right, r_left)

    def col_tactic(self, col_1_6: int, flipped: bool) -> str:
        table = COL_EVOL_3TAC if self.three_tactics else COL_EVOL_2TAC
        t_init, t_fin = table[col_1_6]
        return t_fin if flipped else t_init


@dataclass
class V92Metrics:
    """Capteurs physiques, pauses Board Game Arena, oxygène de construction et Double Horizon."""

    phys_ops_by_step: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    insect_ops: int = 0
    player_decisions: int = 0
    bga_pre_silence_pauses: int = 0
    bga_mid_strike_interrupts: int = 0
    bga_seq_player_turns: int = 0
    bga_seq_atomic_decisions: int = 0
    _last_bga_actor: int = -1

    trees_felled_by_turn: list[int] = field(default_factory=lambda: [0] * 7)
    strikes_on_p1: int = 0
    total_strikes: int = 0
    au_loin_activations: int = 0
    au_loin_capped_by_dr: int = 0
    oiseau_2dice_choices: int = 0
    oiseau_2dice_diff_tactic: int = 0

    tiles_built_t1_t3: int = 0
    tiles_built_total: int = 0
    trigger_events_by_type: list[int] = field(default_factory=lambda: [0, 0, 0])
    gardien_activations_total: int = 0
    gardien_active_turns_total: int = 0
    reve_derive_count: int = 0
    reve_etouff_count: int = 0
    tambour_uses: int = 0
    duel_uses: int = 0
    envol_uses: int = 0
    patron_draws: int = 0
    patron_sanctions: int = 0
    patron_dismantles: int = 0
    saboteurs_infiltrated: int = 0
    saboteurs_resolved: int = 0
    r_traps_placed: int = 0
    r_traps_moved: int = 0
    r_traps_triggered: int = 0
    invariant_violations: int = 0

    early_victory_tour: int = 0
    early_victory_cause: str = ""
    early_victory_trees: int = 0
    ed_snapshot: dict[str, Any] | None = None

    def clone(self) -> V92Metrics:
        m = V92Metrics()
        m.phys_ops_by_step = list(self.phys_ops_by_step)
        m.insect_ops = self.insect_ops
        m.player_decisions = self.player_decisions
        m.bga_pre_silence_pauses = self.bga_pre_silence_pauses
        m.bga_mid_strike_interrupts = self.bga_mid_strike_interrupts
        m.bga_seq_player_turns = self.bga_seq_player_turns
        m.bga_seq_atomic_decisions = self.bga_seq_atomic_decisions
        m._last_bga_actor = self._last_bga_actor
        m.trees_felled_by_turn = list(self.trees_felled_by_turn)
        m.strikes_on_p1 = self.strikes_on_p1
        m.total_strikes = self.total_strikes
        m.au_loin_activations = self.au_loin_activations
        m.au_loin_capped_by_dr = self.au_loin_capped_by_dr
        m.oiseau_2dice_choices = self.oiseau_2dice_choices
        m.oiseau_2dice_diff_tactic = self.oiseau_2dice_diff_tactic
        m.tiles_built_t1_t3 = self.tiles_built_t1_t3
        m.tiles_built_total = self.tiles_built_total
        m.trigger_events_by_type = list(self.trigger_events_by_type)
        m.gardien_activations_total = self.gardien_activations_total
        m.gardien_active_turns_total = self.gardien_active_turns_total
        m.reve_derive_count = self.reve_derive_count
        m.reve_etouff_count = self.reve_etouff_count
        m.tambour_uses = self.tambour_uses
        m.duel_uses = self.duel_uses
        m.envol_uses = self.envol_uses
        m.patron_draws = self.patron_draws
        m.patron_sanctions = self.patron_sanctions
        m.patron_dismantles = self.patron_dismantles
        m.saboteurs_infiltrated = self.saboteurs_infiltrated
        m.saboteurs_resolved = self.saboteurs_resolved
        m.r_traps_placed = self.r_traps_placed
        m.r_traps_moved = self.r_traps_moved
        m.r_traps_triggered = self.r_traps_triggered
        m.invariant_violations = self.invariant_violations
        m.early_victory_tour = self.early_victory_tour
        m.early_victory_cause = self.early_victory_cause
        m.early_victory_trees = self.early_victory_trees
        m.ed_snapshot = dict(self.ed_snapshot) if self.ed_snapshot is not None else None
        return m

    def add_ops(self, etape_1_5: int, count: int, *, insect_ops: int = 0) -> None:
        if count > 0:
            self.phys_ops_by_step[etape_1_5 - 1] += count
        if insect_ops > 0:
            self.insect_ops += insect_ops

    def reset_bga_chain(self) -> None:
        self._last_bga_actor = -1

    def record_seq_choice(
        self, seat: int, n_legal: int, *, pre_silence: bool = False
    ) -> None:
        if n_legal < 2:
            return
        self.player_decisions += 1
        self.bga_seq_atomic_decisions += 1
        if pre_silence:
            self.bga_pre_silence_pauses += 1
        if seat != self._last_bga_actor:
            self.bga_seq_player_turns += 1
            self._last_bga_actor = seat


class V92State:
    """État complet et clonable d'une partie V9.2 avec appariement CRN exact sur les flux RNG V9.0."""

    def __init__(self, cfg: V92Config, *, _empty: bool = False) -> None:
        self.cfg = cfg
        if _empty:
            return
        n = cfg.n_players
        p_m = cfg.p_max
        self.tour: int = 1
        self.etape: int = 0
        self.setup_done: bool = False
        self.paravents_ouverts: bool = False
        self.post_early_victory: bool = False
        self.repousse_applied: bool = False

        self.col_flipped: list[bool] = [False] * TRACK_LEN
        self.arbres: list[list[int]] = [list(cfg.dotation) for _ in range(n)]
        self.souches: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.insectes: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.pieges: list[list[bool]] = [[False] * p_m for _ in range(n)]
        self.nids: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.nid_eclos: set[int] = set()

        self.mach_pos: list[list[int]] = [
            [cfg.start_abat_pos, cfg.start_bull_pos] for _ in range(n)
        ]
        self.mach_retired: list[list[bool]] = [[False, False] for _ in range(n)]
        self.mach_alt: list[list[bool]] = [[False, False] for _ in range(n)]
        self.mach_col: list[list[int]] = [[0, 0] for _ in range(n)]
        self.mach_boxed: list[list[bool]] = [[False, False] for _ in range(n)]

        init_bag: list[int] = []
        for r in range(n):
            init_bag.append(machine_card_code(r, MACHINE_ABATTEUSE))
            init_bag.append(machine_card_code(r, MACHINE_BULLDOZER))
        init_bag.append(CARD_PATRON)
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
        self.piste_gardiens: list[tuple[int, bool]] = [(0, False)] * TRACK_LEN
        self.piste_reves: list[int] = [0] * TRACK_LEN
        self.temoin_eveil_couche: bool = False

        self.patron_ray: int | None = None
        seat_o = cfg.seat_of("O")
        self.vigie_ray: int | None = (
            seat_o if (cfg.palier < 3 and seat_o is not None) else None
        )
        self.duel_pos: tuple[int, int] | None = None
        self.tambour: tuple[str, int] | None = None

        self.r_trap_reserve: int = 2 if cfg.has_reptiles else 0
        self.alt_reserve: int = 3 if cfg.has_entites else 0
        self.essaim_reserve: int = 5 if cfg.has_insectes else 0
        self.metrics: V92Metrics = V92Metrics()

    def clone(self) -> V92State:
        st = V92State(self.cfg, _empty=True)
        st.tour = self.tour
        st.etape = self.etape
        st.setup_done = self.setup_done
        st.paravents_ouverts = self.paravents_ouverts
        st.post_early_victory = self.post_early_victory
        st.repousse_applied = self.repousse_applied
        st.col_flipped = list(self.col_flipped)
        st.arbres = [list(row) for row in self.arbres]
        st.souches = [list(row) for row in self.souches]
        st.insectes = [list(row) for row in self.insectes]
        st.pieges = [list(row) for row in self.pieges]
        st.nids = [list(row) for row in self.nids]
        st.nid_eclos = set(self.nid_eclos)
        st.mach_pos = [list(row) for row in self.mach_pos]
        st.mach_retired = [list(row) for row in self.mach_retired]
        st.mach_alt = [list(row) for row in self.mach_alt]
        st.mach_col = [list(row) for row in self.mach_col]
        st.mach_boxed = [list(row) for row in self.mach_boxed]
        st.bag = list(self.bag)
        st.reshuf_count = self.reshuf_count
        st.hand_card = list(self.hand_card)
        st.hand_d1 = list(self.hand_d1)
        st.hand_d2 = list(self.hand_d2)
        st.def_loc = [list(row) for row in self.def_loc]
        st.slot_status = list(self.slot_status)
        st.piste_gardiens = list(self.piste_gardiens)
        st.piste_reves = list(self.piste_reves)
        st.temoin_eveil_couche = self.temoin_eveil_couche
        st.patron_ray = self.patron_ray
        st.vigie_ray = self.vigie_ray
        st.duel_pos = self.duel_pos
        st.tambour = self.tambour
        st.r_trap_reserve = self.r_trap_reserve
        st.alt_reserve = self.alt_reserve
        st.essaim_reserve = self.essaim_reserve
        st.metrics = self.metrics.clone()
        return st

    def est_boisee(self, r: int, p: int) -> bool:
        return (
            1 <= p <= self.cfg.p_max
            and (self.arbres[r][p - 1] + self.souches[r][p - 1]) > 0
        )

    def is_ray_empty(self, r: int) -> bool:
        return all(
            (self.arbres[r][i] + self.souches[r][i]) == 0 for i in range(self.cfg.p_max)
        )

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

    def total_arbres(self) -> int:
        return sum(sum(row) for row in self.arbres)

    def defenders_on_cell(self, r: int, p: int) -> list[tuple[int, int]]:
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_i in (0, 1):
                if self.def_loc[s][d_i] == ("FORET", r, p):
                    out.append((s, d_i))
        return out

    def defenders_on_frontier(self, slot_idx: int) -> list[tuple[int, int]]:
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_i in (0, 1):
                if self.def_loc[s][d_i] == ("FRONTIERE", slot_idx, 0):
                    out.append((s, d_i))
        return out

    def defenders_on_reve(self, col_1_6: int) -> list[tuple[int, int]]:
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_i in (0, 1):
                if self.def_loc[s][d_i] == ("REVE", col_1_6, 0):
                    out.append((s, d_i))
        return out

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
        self.metrics.reset_bga_chain()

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

    def vider_case(
        self, r: int, p: int, *, patron_handling_active: bool = False
    ) -> bool:
        """Applique le vidage immédiat d'une case tombée à 0/0 et retourne True si la Vigie (P1/P2) doit bouger."""
        assert not self.est_boisee(r, p)
        ops = 0
        ins_ops = 0

        m_num = self.nids[r][p - 1]
        if m_num > 0:
            self.nids[r][p - 1] = 0
            self.nid_eclos.discard(m_num)
            sl = self.slot_of_tile(f"M{m_num}")
            if sl is not None:
                self.slot_status[sl] = LISIERE_UNCONSTRUCTED
            ops += 1

        for s, d_i in self.defenders_on_cell(r, p):
            self.def_loc[s][d_i] = ("MAIN", 0, 0)
            ops += 1

        if self.pieges[r][p - 1]:
            self.pieges[r][p - 1] = False
            self.r_trap_reserve += 1
            ops += 1
        if self.duel_pos == (r, p):
            self.duel_pos = None
            ops += 1
        ins = self.insectes[r][p - 1]
        if ins > 0:
            self.insectes[r][p - 1] = 0
            self.essaim_reserve += ins
            ops += ins
            ins_ops += ins

        need_vigie_reloc = False
        if self.is_ray_empty(r):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if not self.mach_retired[r][mt]:
                    if self.mach_alt[r][mt]:
                        self.mach_alt[r][mt] = False
                        self.alt_reserve += 1
                        ops += 1
                    if self.mach_col[r][mt] != 0:
                        self.mach_col[r][mt] = 0
                        self.mach_boxed[r][mt] = True
                        ops += 1
                    self.mach_retired[r][mt] = True
                    self.mach_pos[r][mt] = 0
                    ops += 1
            if self.patron_ray == r and not patron_handling_active:
                self.patron_ray = None
                self.return_to_bag((CARD_PATRON,))
                ops += 1
            if self.cfg.palier < 3 and self.vigie_ray == r:
                surv = [
                    ry for ry in range(self.cfg.n_players) if not self.is_ray_empty(ry)
                ]
                if not surv:
                    self.vigie_ray = None
                elif len(surv) == 1:
                    self.vigie_ray = surv[0]
                    ops += 1
                else:
                    need_vigie_reloc = True
        else:
            dst_p = self.next_boisee_vers_bordure(r, p)
            if dst_p is None:
                dst_p = self.next_boisee_vers_coeur(r, p)
            assert dst_p is not None
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if not self.mach_retired[r][mt] and self.mach_pos[r][mt] == p:
                    self.mach_pos[r][mt] = dst_p
                    ops += 1

        self.metrics.add_ops(4, ops, insect_ops=ins_ops)
        return need_vigie_reloc

    def dismantle_tile(self, slot_idx: int) -> str:
        tid = self.cfg.frontier_slots[slot_idx]
        fam, _gov, num = SYNERGY_META[tid]
        if fam == FAMILLE_GARDIEN:
            for c_i in range(TRACK_LEN):
                if self.piste_gardiens[c_i][0] == num:
                    self.piste_gardiens[c_i] = (0, False)
        elif fam == FAMILLE_REVE:
            for c_i in range(TRACK_LEN):
                if self.piste_reves[c_i] == num:
                    col_1_6 = c_i + 1
                    for s, d_i in self.defenders_on_reve(col_1_6):
                        self.def_loc[s][d_i] = ("MAIN", 0, 0)
                    if self.tambour == ("REVE", col_1_6):
                        self.tambour = None
                    self.piste_reves[c_i] = 0
        else:
            for r in range(self.cfg.n_players):
                for p_i in range(self.cfg.p_max):
                    if self.nids[r][p_i] == num:
                        self.nids[r][p_i] = 0
            self.nid_eclos.discard(num)
        self.slot_status[slot_idx] = LISIERE_UNCONSTRUCTED
        return tid

    def root_tile(self, slot_idx: int) -> str:
        tid = self.cfg.frontier_slots[slot_idx]
        self.dismantle_tile(slot_idx)
        self.slot_status[slot_idx] = LISIERE_ROOTED
        return tid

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
        """Vérifie 100 % des invariants matériels du plateau V9.2 (0 défaut exigé)."""
        errs: list[str] = []
        n = self.cfg.n_players
        p_m = self.cfg.p_max

        for r in range(n):
            for p in range(1, p_m + 1):
                a, s = self.arbres[r][p - 1], self.souches[r][p - 1]
                if a < 0 or s < 0 or (a + s) > self.cfg.dotation[p - 1]:
                    errs.append(f"Dotation invalide en ({r},{p}): {a}+{s}")
                if (a + s) == 0:
                    if self.machines_on_cell(r, p):
                        errs.append(f"Machine sur case vide ({r},{p})")
                    if self.defenders_on_cell(r, p):
                        errs.append(f"Défenseur sur case vide ({r},{p})")
                    if (
                        self.insectes[r][p - 1] != 0
                        or self.pieges[r][p - 1]
                        or self.nids[r][p - 1] != 0
                    ):
                        errs.append(f"Jeton/Nid sur case vide ({r},{p})")
                    if self.duel_pos == (r, p):
                        errs.append(f"Duel sur case vide ({r},{p})")

        if self.setup_done:
            traps_tot = (
                sum(sum(1 for x in row if x) for row in self.pieges)
                + self.r_trap_reserve
            )
            if traps_tot != (2 if self.cfg.has_reptiles else 0):
                errs.append(f"Circuit Pièges R violé: {traps_tot}")
            alt_tot = (
                sum(sum(1 for x in row if x) for row in self.mach_alt)
                + self.alt_reserve
            )
            if alt_tot != (3 if self.cfg.has_entites else 0):
                errs.append(f"Circuit Altérations E violé: {alt_tot}")
            ins_tot = sum(sum(row) for row in self.insectes) + self.essaim_reserve
            if ins_tot != (5 if self.cfg.has_insectes else 0):
                errs.append(f"Circuit Essaim I violé: {ins_tot}")

        if self.cfg.palier >= 2 and any(t for _g, t in self.piste_gardiens):
            errs.append("Gardien incliné interdit en Frontière locale (P2/P3)")
        if self.cfg.palier == 3 and self.vigie_ray is not None:
            errs.append("Vigie présente au Palier 3")
        if (
            not self.cfg.has_humains or self.cfg.palier < 3
        ) and self.tambour is not None:
            errs.append("Tambour présent sans H ou avant P3")

        for c_i, (g_num, _t) in enumerate(self.piste_gardiens):
            if (
                g_num > 0
                and v9_gardien_trigger_of_tile(f"G{g_num}") != V9_CASE_TO_TRIG[c_i + 1]
            ):
                errs.append(f"Gardien G{g_num} mal placé en case {c_i + 1}")

        hands = [c for c in self.hand_card if c != CARD_NONE]
        for s in range(n):
            in_sab = 0
            for d_i in (0, 1):
                kind = self.def_loc[s][d_i][0]
                scode = saboteur_card_code(s, d_i)
                if kind == "SAC":
                    in_sab += 1
                    if self.bag.count(scode) != 1 or hands.count(scode) != 0:
                        errs.append(f"Saboteur ({s},{d_i}) désynchronisé du sac")
                elif kind == "PARAVENT":
                    in_sab += 1
                    if hands.count(scode) != 1 or self.bag.count(scode) != 0:
                        errs.append(f"Saboteur ({s},{d_i}) désynchronisé du paravent")
                elif self.bag.count(scode) != 0 or hands.count(scode) != 0:
                    errs.append(f"Jeton saboteur fantôme ({s},{d_i})")
            if in_sab > 1:
                errs.append(f"Plus d'1 saboteur pour le siège {s}")

        for c in self.bag + hands:
            if is_saboteur_card(c):
                os, _od = unpack_saboteur_card(c)
                if os >= n:
                    errs.append(f"Saboteur hors table: {c}")

        pat_cnt = self.bag.count(CARD_PATRON) + (
            1 if self.patron_ray is not None else 0
        )
        if pat_cnt != 1 or CARD_PATRON in hands:
            errs.append(f"Conservation Patron violée: {pat_cnt}")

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
                    errs.append(f"Conservation jeton Machine ({r},{mt}) violée: {cnt}")
        return errs


if __name__ == "__main__":
    for prof_id, dot in RAY_PROFILES.items():
        for three_t in (False, True):
            cfg_t = V92Config(
                n_players=6,
                peuples=("M", "R", "H", "E", "I", "O"),
                palier=3,
                etalon=True,
                three_tactics=three_t,
                ray_profile_id=prof_id,
                start_bull_pos=1,
                start_abat_pos=min(len(dot), 3),
            )
            st_t = V92State(cfg_t)
            st_t.pieges[1][0] = True
            st_t.r_trap_reserve -= 1
            st_t.mach_alt[3][0] = True
            st_t.alt_reserve -= 1
            st_t.insectes[4][0] = 2
            st_t.essaim_reserve -= 2
            st_t.setup_done = True
            assert st_t.audit_invariants() == []
            st_t.arbres[0][0] = 0
            st_t.vider_case(0, 1)
            assert st_t.mach_pos[0][MACHINE_BULLDOZER] == 2
            assert st_t.clone().audit_invariants() == []
    print(
        "BRIQUE 1/4 OK : 5 profils de rayon, cases boisées, clonage et invariants validés."
    )
