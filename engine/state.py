"""Etat du plateau, catalogue de tuiles, cloisonnement PlayerObs et invariants du Coeur V9 scelle."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NamedTuple

from engine.assises import (
    ANIMAUX_SAUVAGES,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LOCKED_GARDIEN_TRIGGERS,
    NATURAL_TRIGGER_BY_PEUPLE,
    PEUPLE_TO_ID,
    PEUPLES_ONIRIQUES,
    PRIO_FAMILIES,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    frontier_slots_of_assise,
)
from engine.rng import SRC_PIOCHE, rand_u64

TRACK_LEN: int = 6
MACHINE_ABATTEUSE: int = 0
MACHINE_BULLDOZER: int = 1

CARD_NONE: int = 0
CARD_PATRON: int = 15
CARD_SABOTEUR_BASE: int = 20
CARD_TILE_G1: int = 41
CARD_TILE_G8: int = 48

STATUS_A_CONSTRUIRE: int = 1
STATUS_ACTIVE: int = 2
STATUS_REPOUSSE: int = 3

TAC_AU_LOIN: str = "AU_LOIN"
TAC_DEVANT: str = "DEVANT"
TAC_SUR_PLACE: str = "SUR_PLACE"
_CONT_QUERY_CACHE: list[Any] = []

RULESET_94C_SCELLE: str = "9.4c_scelle"
RULESET_95A_CANDIDAT: str = "9.5a_candidat"

SOCLE_GARDE: int = 1
SOCLE_RIPOSTE: int = 2
SOCLE_RENFORT: int = 3

PROBE_P0_RAYON_22223: str = "SONDE_P0_RAYON_22223"
PROBE_M1_ENGAGEMENT_FIN_E2: str = "SONDE_M1_ENGAGEMENT_FIN_E2"
PROBE_F2_VERSOS_GRADUES: str = "SONDE_F2_VERSOS_GRADUES"
PROBE_M2_ARBRES_SEULS_F1: str = "SONDE_M2_ARBRES_SEULS_F1"
VALID_PROBE_IDS: frozenset[str] = frozenset(
    {
        PROBE_P0_RAYON_22223,
        PROBE_M1_ENGAGEMENT_FIN_E2,
        PROBE_F2_VERSOS_GRADUES,
        PROBE_M2_ARBRES_SEULS_F1,
    }
)

FACE_DOTATIONS: dict[int, tuple[int, ...]] = {
    1: (2, 2, 2, 2, 3),
    2: (1, 1, 3, 3, 3),
    3: (1, 2, 2, 3, 3),
}

DIFFICULTY_SPECS: dict[str, tuple[int, int, int]] = {
    "DECOUVERTE": (1, 1, 2),
    "NORMAL": (1, 2, 3),
    "TENDU": (2, 1, 2),
    "EXPERT": (2, 2, 3),
}

DIFFICULTY_SPECS_95A: dict[str, tuple[int, int, int]] = {
    "DECOUVERTE": (3, 1, 2),
    "NORMAL": (3, 2, 3),
    "TENDU": (3, 2, 4),
    "EXPERT": (3, 3, 4),
}

PISTE_TACTIQUES: dict[int, tuple[str, str]] = {
    1: (TAC_AU_LOIN, TAC_SUR_PLACE),
    2: (TAC_SUR_PLACE, TAC_DEVANT),
    3: (TAC_AU_LOIN, TAC_SUR_PLACE),
    4: (TAC_DEVANT, TAC_SUR_PLACE),
    5: (TAC_SUR_PLACE, TAC_DEVANT),
    6: (TAC_DEVANT, TAC_SUR_PLACE),
}

CAUSE_TOUR_7: str = "TOUR_7_ATTEINT"
CAUSE_EVEIL_FORET: str = "EVEIL_FORET"
CAUSE_SOMMEIL_PATRON: str = "SOMMEIL_PATRON"
CAUSE_SOMMEIL_AND_EVEIL: str = "SOMMEIL_AND_EVEIL"


class GameOver(NamedTuple):
    tour_fin: int
    cause_fin: str
    score_arbres: int
    ratio_arbres: float


@dataclass(frozen=True, slots=True)
class TileSpec:
    tile_id: str
    famille: str
    gouverneur: str
    voisin: str
    repousse_motif: str
    triggers: tuple[int, ...]
    effect_kind: str


def machine_card_code(ray: int, m_type: int) -> int:
    return ray * 2 + m_type + 1


def unpack_machine_card(card: int) -> tuple[int, int]:
    assert 1 <= card <= 12
    idx = card - 1
    return idx // 2, idx % 2


def saboteur_card_code(seat: int, def_idx: int) -> int:
    return CARD_SABOTEUR_BASE + seat * 2 + def_idx


def is_saboteur_card(card: int) -> bool:
    return CARD_SABOTEUR_BASE <= card < CARD_SABOTEUR_BASE + 12


def unpack_saboteur_card(card: int) -> tuple[int, int]:
    assert is_saboteur_card(card)
    idx = card - CARD_SABOTEUR_BASE
    return idx // 2, idx % 2


def cle_jeton(cfg: CoreConfig, carte: int) -> int:
    """Cle canonique d'un jeton du sac, invariante par rotation et symetrie chirale."""
    if 1 <= carte <= 12:
        r_m, mt_m = unpack_machine_card(carte)
        return PEUPLE_TO_ID[cfg.peuples[r_m]] * 2 + mt_m
    if is_saboteur_card(carte):
        s_i, d_i = unpack_saboteur_card(carte)
        return 40 + PEUPLE_TO_ID[cfg.peuples[s_i]] * 2 + d_i
    if carte == CARD_TILE_G1:
        return 101
    if carte == CARD_TILE_G8:
        return 108
    if carte == CARD_PATRON:
        return 115
    return 200 + carte


def build_catalog(
    mode: str = "BLANC", *, dual_gardiens: bool = False
) -> dict[str, TileSpec]:
    assert mode in ("BLANC", "ETALON")
    eff = "ETALON" if mode == "ETALON" else "NEUTRE"
    cat: dict[str, TileSpec] = {}
    for tid, (fam, gov, _num) in SYNERGY_META.items():
        motif, _g, vois = TILE_REPOUSSE_SPEC[tid]
        if fam == FAMILLE_GARDIEN:
            trigs: tuple[int, ...] = (
                LOCKED_GARDIEN_TRIGGERS[tid]
                if dual_gardiens
                else (NATURAL_TRIGGER_BY_PEUPLE[gov],)
            )
        else:
            trigs = ()
        cat[tid] = TileSpec(tid, fam, gov, vois, motif, trigs, eff)
    return cat


_CAT_BLANC: dict[str, TileSpec] = build_catalog("BLANC", dual_gardiens=False)
_CAT_ETALON: dict[str, TileSpec] = build_catalog("ETALON", dual_gardiens=False)
_CANDIDATES_RAW_TEXT: str | None = None
_PROFILE_EFFECT_MAP: dict[tuple[str, str], str] | None = None
_ALL_CANDIDATE_EFFECT_KEYS: frozenset[str] | None = None


def load_candidates_v9() -> dict[str, Any]:
    global _CANDIDATES_RAW_TEXT
    if _CANDIDATES_RAW_TEXT is None:
        path = (
            Path(__file__).resolve().parent.parent
            / "contracts"
            / "tiles_candidates_v9.json"
        )
        _CANDIDATES_RAW_TEXT = path.read_text(encoding="utf-8")
    return json.loads(_CANDIDATES_RAW_TEXT)


def _ensure_candidate_index() -> tuple[dict[tuple[str, str], str], frozenset[str]]:
    global _PROFILE_EFFECT_MAP, _ALL_CANDIDATE_EFFECT_KEYS
    if _PROFILE_EFFECT_MAP is None or _ALL_CANDIDATE_EFFECT_KEYS is None:
        data = load_candidates_v9()
        pmap: dict[tuple[str, str], str] = {}
        keys: set[str] = set()
        for tile in data["tiles"]:
            tid = str(tile["tile_id"])
            for prof in tile["profiles"]:
                pid = str(prof["profile_id"])
                ekey = str(prof["effect_key"])
                pmap[(tid, pid)] = ekey
                keys.add(ekey)
        _PROFILE_EFFECT_MAP = pmap
        _ALL_CANDIDATE_EFFECT_KEYS = frozenset(keys)
    return _PROFILE_EFFECT_MAP, _ALL_CANDIDATE_EFFECT_KEYS


_EXTRA_95A_EFFECT_KEYS: frozenset[str] = frozenset(
    {
        "G7_A_CUIRASSE",
        "R8_A_RACINES",
        "G12_A_CRI",
        "R2_A_SEVE",
        "G13_A_LOCAL",
    }
)

CATALOG_95A_MAP: dict[str, str] = {
    "G1": "B",
    "G2": "A",
    "G3": "A",
    "G4": "A",
    "G5": "A",
    "G6": "A",
    "G7": "G7_A_CUIRASSE",
    "R3": "A",
    "G8": "B",
    "R7": "C",
    "G9": "B",
    "R4": "A",
    "G10": "B",
    "R8": "R8_A_RACINES",
    "G11": "A",
    "R5": "B",
    "G12": "G12_A_CRI",
    "R9": "A",
    "R1": "C",
    "R2": "R2_A_SEVE",
    "G13": "G13_A_LOCAL",
    "M1": "C",
    "G14": "B",
    "M2": "A",
    "G15": "A",
    "M3": "C",
    "R6": "A",
    "M4": "A",
    "R10": "C",
    "M5": "B",
}


def build_candidate_catalog(overrides: Mapping[str, str]) -> dict[str, TileSpec]:
    pmap, valid_keys = _ensure_candidate_index()
    cat = build_catalog("ETALON", dual_gardiens=True)
    for tid, val in overrides.items():
        if tid not in cat:
            raise KeyError(f"Tuile inconnue : {tid}")
        sp = cat[tid]
        if val in ("A", "B", "C"):
            if (tid, val) not in pmap:
                raise KeyError(f"Profil {val} introuvable pour {tid}")
            eff = pmap[(tid, val)]
        elif (
            val in ("ETALON", "NEUTRE")
            or val in valid_keys
            or val in _EXTRA_95A_EFFECT_KEYS
        ):
            eff = val
        else:
            raise ValueError(f"Profil ou effect_key invalide pour {tid} : {val}")
        cat[tid] = TileSpec(
            sp.tile_id,
            sp.famille,
            sp.gouverneur,
            sp.voisin,
            sp.repousse_motif,
            sp.triggers,
            eff,
        )
    return cat


def build_95a_catalog(overrides: Mapping[str, str] | None = None) -> dict[str, TileSpec]:
    merged = dict(CATALOG_95A_MAP)
    if overrides:
        merged.update(overrides)
    return build_candidate_catalog(merged)


@dataclass(frozen=True, slots=True)
class CoreConfig:
    n_players: int = 4
    peuples: tuple[str, ...] = ("M", "R", "O", "H")
    exp_seed: int = 20261215
    rep_id: int = 0
    difficulty: str = "NORMAL"
    etalon: bool = False
    continue_after_early_victory: bool = False
    face_override: int | None = None
    start_bull_override: int | None = None
    start_abat_override: int | None = None
    custom_catalog: Mapping[str, TileSpec] | None = None
    ruleset_variant: str = RULESET_94C_SCELLE
    probe_id: str = ""

    face: int = field(init=False)
    start_bull_pos: int = field(init=False)
    start_abat_pos: int = field(init=False)
    dotation: tuple[int, ...] = field(init=False)
    p_max: int = field(init=False)
    trees_per_ray: int = field(init=False)
    total_init_trees: int = field(init=False)
    frontier_slots: tuple[str, ...] = field(init=False)
    nb_animaux: int = field(init=False)
    nb_oniriques: int = field(init=False)
    is_95a: bool = field(init=False)
    sonde_p0_rayon_22223: bool = field(init=False)
    engage_tokens_end_step2: bool = field(init=False)
    sonde_f2_versos_gradues: bool = field(init=False)
    stumps_count_as_points: bool = field(init=False)
    patron_in_game: bool = field(init=False)
    sommeil_threshold: int = field(init=False)
    _ordered_seats_tup: tuple[int, ...] = field(init=False)
    _slot_by_tid: dict[str, int] = field(init=False)
    _seat_by_peuple: dict[str, int] = field(init=False)

    def __post_init__(self) -> None:
        assert 3 <= self.n_players <= 6 and len(self.peuples) == self.n_players
        assert len(set(self.peuples)) == self.n_players
        norm_rs = self.ruleset_variant.replace("-", "_")
        if norm_rs not in (RULESET_94C_SCELLE, RULESET_95A_CANDIDAT):
            raise ValueError(f"ruleset_variant invalide : {self.ruleset_variant}")
        is_95a = norm_rs == RULESET_95A_CANDIDAT
        if self.probe_id:
            if not is_95a:
                raise ValueError(f"probe_id={self.probe_id} exige ruleset_variant='9.5a_candidat'")
            if self.probe_id not in VALID_PROBE_IDS:
                raise ValueError(f"probe_id invalide : {self.probe_id}")
        s_p0 = is_95a and self.probe_id == PROBE_P0_RAYON_22223
        s_m1 = is_95a and self.probe_id == PROBE_M1_ENGAGEMENT_FIN_E2
        s_f2 = is_95a and self.probe_id == PROBE_F2_VERSOS_GRADUES
        stumps_pts = is_95a and self.probe_id != PROBE_M2_ARBRES_SEULS_F1
        patron_on = not (is_95a and self.n_players == 3)
        if is_95a:
            f_def, sb_def, sa_def = DIFFICULTY_SPECS_95A[self.difficulty]
            if s_p0:
                f_def = 1
        else:
            f_def, sb_def, sa_def = DIFFICULTY_SPECS[self.difficulty]
        fc = self.face_override if self.face_override is not None else f_def
        sb = (
            self.start_bull_override if self.start_bull_override is not None else sb_def
        )
        sa = (
            self.start_abat_override if self.start_abat_override is not None else sa_def
        )
        dot = FACE_DOTATIONS[fc]
        p_m = len(dot)
        assert 1 <= sb < p_m and 1 <= sa < p_m
        slots = frontier_slots_of_assise(self.peuples)
        ord_tup = tuple(
            sorted(range(self.n_players), key=lambda s: PRIO_FAMILIES[self.peuples[s]])
        )
        smap = {tid: idx for idx, tid in enumerate(slots)}
        pmap = {p: idx for idx, p in enumerate(self.peuples)}
        nb_a = sum(1 for p in self.peuples if p in ANIMAUX_SAUVAGES)
        nb_o = sum(1 for p in self.peuples if p in PEUPLES_ONIRIQUES)
        som_th = ((2 * nb_o) if nb_o >= 1 else 99) if is_95a else (nb_o + 1)
        object.__setattr__(self, "ruleset_variant", norm_rs)
        object.__setattr__(self, "face", fc)
        object.__setattr__(self, "start_bull_pos", sb)
        object.__setattr__(self, "start_abat_pos", sa)
        object.__setattr__(self, "dotation", dot)
        object.__setattr__(self, "p_max", p_m)
        object.__setattr__(self, "trees_per_ray", sum(dot))
        object.__setattr__(self, "total_init_trees", self.n_players * sum(dot))
        object.__setattr__(self, "frontier_slots", slots)
        object.__setattr__(self, "nb_animaux", nb_a)
        object.__setattr__(self, "nb_oniriques", nb_o)
        object.__setattr__(self, "is_95a", is_95a)
        object.__setattr__(self, "sonde_p0_rayon_22223", s_p0)
        object.__setattr__(self, "engage_tokens_end_step2", s_m1)
        object.__setattr__(self, "sonde_f2_versos_gradues", s_f2)
        object.__setattr__(self, "stumps_count_as_points", stumps_pts)
        object.__setattr__(self, "patron_in_game", patron_on)
        object.__setattr__(self, "sommeil_threshold", som_th)
        object.__setattr__(self, "_ordered_seats_tup", ord_tup)
        object.__setattr__(self, "_slot_by_tid", smap)
        object.__setattr__(self, "_seat_by_peuple", pmap)

    def seat_of(self, peuple: str) -> int | None:
        return self._seat_by_peuple.get(peuple)

    def slot_of_tile(self, tile_id: str) -> int | None:
        return self._slot_by_tid.get(tile_id)

    def frontier_rays(self, slot_idx: int) -> tuple[int, int]:
        edge_idx = slot_idx // 2
        r_l, r_r = edge_idx, (edge_idx + 1) % self.n_players
        return (r_l, r_r) if (slot_idx % 2 == 0) else (r_r, r_l)

    def peuple_prio(self, peuple: str) -> int:
        return PRIO_FAMILIES[peuple]

    def ordered_seats(self) -> list[int]:
        return list(self._ordered_seats_tup)

    def ordered_seats_tuple(self) -> tuple[int, ...]:
        return self._ordered_seats_tup

    def col_tactic(self, col_1_6: int, flipped: bool) -> str:
        t0, t1 = PISTE_TACTIQUES[col_1_6]
        return t1 if flipped else t0

    def tile_spec(self, tile_id: str) -> TileSpec:
        if self.custom_catalog is not None:
            return self.custom_catalog[tile_id]
        return _CAT_ETALON[tile_id] if self.etalon else _CAT_BLANC[tile_id]

    def allowed_triggers(self, tile_id: str) -> tuple[int, ...]:
        if self.is_95a and SYNERGY_META[tile_id][0] == FAMILLE_GARDIEN:
            return (SOCLE_GARDE, SOCLE_RIPOSTE, SOCLE_RENFORT)
        return self.tile_spec(tile_id).triggers


@dataclass
class CoreMetrics:
    phys_ops: int = 0
    phys_ops_by_step: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    bga_pauses: int = 0
    bga_pre_silence_pauses: int = 0
    bga_mid_strike_interrupts: int = 0
    bga_gardien_assaut_pauses: int = 0
    _in_pre_silence: bool = False
    _in_mid_strike: bool = False
    _in_gardien_assaut_window: bool = False
    _last_actor: int = -1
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
    total_strikes: int = 0
    parades_count: int = 0
    percees_count: int = 0
    duel_uses: int = 0
    tambour_uses: int = 0
    envol_uses: int = 0
    patron_draws: int = 0
    patron_sanctions: int = 0
    patron_dismantles: int = 0
    tiles_t1_t3: int = 0
    tiles_total: int = 0
    gardien_acts: int = 0
    gardien_turns: int = 0
    trigger_events_by_type: list[int] = field(default_factory=lambda: [0, 0, 0])
    gardien_acts_by_trig: list[int] = field(default_factory=lambda: [0, 0, 0])
    gardien_turns_by_trig: list[int] = field(default_factory=lambda: [0, 0, 0])
    gardien_socle_picks_by_id: dict[str, list[int]] = field(default_factory=dict)
    percees_by_mtype: list[int] = field(default_factory=lambda: [0, 0])
    palets_lost_by_mtype: list[int] = field(default_factory=lambda: [0, 0])
    trees_felled_by_mtype: list[int] = field(default_factory=lambda: [0, 0])
    stumps_created_total: int = 0
    stumps_created_p4: int = 0
    stumps_cleared_by_bull: int = 0
    trees_felled_by_turn: list[int] = field(default_factory=lambda: [0] * 7)
    tile_built_by_id: dict[str, int] = field(default_factory=dict)
    tile_first_build_turn_by_id: dict[str, int] = field(default_factory=dict)
    tile_acts_by_id: dict[str, int] = field(default_factory=dict)
    tile_material_acts_by_id: dict[str, int] = field(default_factory=dict)
    tile_material_turn_mask_by_id: dict[str, int] = field(default_factory=dict)
    reve_etouff: int = 0
    reve_gliss: int = 0
    saboteurs_infiltrated: int = 0
    saboteurs_resolved: int = 0
    ed_snapshot: dict[str, Any] | None = None

    def add_ops(self, etape_1_5: int, count: int = 1) -> None:
        if count > 0:
            self.phys_ops += count
            self.phys_ops_by_step[etape_1_5 - 1] += count

    def record_tile_material(self, tile_id: str, tour: int) -> None:
        self.tile_material_acts_by_id[tile_id] = (
            self.tile_material_acts_by_id.get(tile_id, 0) + 1
        )
        self.tile_acts_by_id[tile_id] = self.tile_acts_by_id.get(tile_id, 0) + 1
        t_clamped = max(1, min(7, tour))
        self.tile_material_turn_mask_by_id[tile_id] = (
            self.tile_material_turn_mask_by_id.get(tile_id, 0) | (1 << (t_clamped - 1))
        )

    def record_socle_pick(self, tile_id: str, socle_1_3: int) -> None:
        if 1 <= socle_1_3 <= 3:
            cnts = self.gardien_socle_picks_by_id.get(tile_id)
            if cnts is None:
                cnts = [0, 0, 0]
                self.gardien_socle_picks_by_id[tile_id] = cnts
            cnts[socle_1_3 - 1] += 1

    def clone(self) -> CoreMetrics:
        return CoreMetrics(
            phys_ops=self.phys_ops,
            phys_ops_by_step=list(self.phys_ops_by_step),
            bga_pauses=self.bga_pauses,
            bga_pre_silence_pauses=self.bga_pre_silence_pauses,
            bga_mid_strike_interrupts=self.bga_mid_strike_interrupts,
            bga_gardien_assaut_pauses=self.bga_gardien_assaut_pauses,
            _in_pre_silence=self._in_pre_silence,
            _in_mid_strike=self._in_mid_strike,
            _in_gardien_assaut_window=self._in_gardien_assaut_window,
            _last_actor=self._last_actor,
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
            total_strikes=self.total_strikes,
            parades_count=self.parades_count,
            percees_count=self.percees_count,
            duel_uses=self.duel_uses,
            tambour_uses=self.tambour_uses,
            envol_uses=self.envol_uses,
            patron_draws=self.patron_draws,
            patron_sanctions=self.patron_sanctions,
            patron_dismantles=self.patron_dismantles,
            tiles_t1_t3=self.tiles_t1_t3,
            tiles_total=self.tiles_total,
            gardien_acts=self.gardien_acts,
            gardien_turns=self.gardien_turns,
            trigger_events_by_type=list(self.trigger_events_by_type),
            gardien_acts_by_trig=list(self.gardien_acts_by_trig),
            gardien_turns_by_trig=list(self.gardien_turns_by_trig),
            gardien_socle_picks_by_id={
                k: list(v) for k, v in self.gardien_socle_picks_by_id.items()
            },
            percees_by_mtype=list(self.percees_by_mtype),
            palets_lost_by_mtype=list(self.palets_lost_by_mtype),
            trees_felled_by_mtype=list(self.trees_felled_by_mtype),
            stumps_created_total=self.stumps_created_total,
            stumps_created_p4=self.stumps_created_p4,
            stumps_cleared_by_bull=self.stumps_cleared_by_bull,
            trees_felled_by_turn=list(self.trees_felled_by_turn),
            tile_built_by_id=dict(self.tile_built_by_id),
            tile_first_build_turn_by_id=dict(self.tile_first_build_turn_by_id),
            tile_acts_by_id=dict(self.tile_acts_by_id),
            tile_material_acts_by_id=dict(self.tile_material_acts_by_id),
            tile_material_turn_mask_by_id=dict(self.tile_material_turn_mask_by_id),
            reve_etouff=self.reve_etouff,
            reve_gliss=self.reve_gliss,
            saboteurs_infiltrated=self.saboteurs_infiltrated,
            saboteurs_resolved=self.saboteurs_resolved,
            ed_snapshot=dict(self.ed_snapshot)
            if self.ed_snapshot is not None
            else None,
        )

    def reset_chain(self) -> None:
        self._last_actor = -1

    def record_pause(self, seat: int, n_legal: int, *, count_bga: bool = True) -> None:
        if n_legal >= 2 and count_bga and seat != self._last_actor:
            self.bga_pauses += 1
            if self._in_pre_silence:
                self.bga_pre_silence_pauses += 1
            if self._in_mid_strike:
                self.bga_mid_strike_interrupts += 1
            if self._in_gardien_assaut_window:
                self.bga_gardien_assaut_pauses += 1
            self._last_actor = seat

    def record_sim_window(self, n_active: int) -> None:
        if n_active > 0:
            self.bga_pauses += 1
            self._last_actor = -1


_INERT_METRICS: CoreMetrics = CoreMetrics()


class CoreState:
    def __init__(self, cfg: CoreConfig, *, _empty: bool = False) -> None:
        self.cfg = cfg
        self._bag_seed: int = cfg.exp_seed
        if _empty:
            return
        n, p_m = cfg.n_players, cfg.p_max
        self.tour: int = 1
        self.etape: int = 1
        self.paravents_ouverts: bool = False
        self.post_early_victory: bool = False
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

        self.bag: list[int] = [
            machine_card_code(r, mt)
            for r in cfg.ordered_seats_tuple()
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        ]
        if cfg.patron_in_game:
            self.bag.append(CARD_PATRON)
        self.hand_card: list[int] = [CARD_NONE] * n
        self.hand_d1: list[int] = [0] * n
        self.hand_d2: list[int] = [0] * n
        self.def_loc: list[list[tuple[str, int, int]]] = [
            [("MAIN", 0, 0), ("MAIN", 0, 0)] for _ in range(n)
        ]
        self.slot_status: list[int] = [STATUS_A_CONSTRUIRE] * (2 * n)
        self.gardiens_by_trig: list[list[int]] = [[], [], []]
        self.reve_by_col: list[int] = [0] * TRACK_LEN
        self.temoin_eveil_couche: bool = False
        self.patron_ray: int | None = None
        self.duel_pos: tuple[int, int] | None = None
        self.duel_cuirasse_pos: tuple[int, int] | None = None
        self.tambour_reve: int = 0
        self._secret_oiseau_discard: int = 0

        self.r_trap_reserve: int = 2 if "R" in cfg.peuples else 0
        self.alt_reserve: int = 3 if "E" in cfg.peuples else 0
        self.essaim_reserve: int = 5 if "I" in cfg.peuples else 0

        self.tile_in_bag_cycle: set[str] = set()
        self.g1_last_bandeau: int = 0
        self.boto_track_col: int = 0
        self.duel_guard_slot: int | None = None
        self.duel_bridged: tuple[int, int, int] | None = None
        self.duel_bridged_slot: int | None = None
        self.duel_on_reve: int = 0
        self.mach_trapped_anaconda: list[list[int]] = [[0, 0] for _ in range(n)]
        self.mach_g9_released: list[list[bool]] = [[False, False] for _ in range(n)]
        self.anaconda_host_slot: list[list[int]] = [[-1, -1] for _ in range(n)]
        self.reve_trap_defs: list[int] = [0] * 11
        self.ground_alt: list[list[int]] = [[0] * p_m for _ in range(n)]
        self.ground_alt_host_slot: list[list[int]] = [[-1] * p_m for _ in range(n)]
        self.reve_insect_defs: list[int] = [0] * 11
        self.track_bug_teju: list[int] = [0] * TRACK_LEN
        self.track_mycelium: list[int] = [0] * TRACK_LEN
        self.gardien_pollen: list[int] = [0] * 16
        self.caiman_prisoner_by_slot: dict[int, tuple[int, int]] = {}
        self.captive_by_slot: dict[int, tuple[int, int]] = {}
        self.announced_card: list[int] = [CARD_NONE] * n
        self.hand_card_public: list[bool] = [False] * n
        self.tapir_stumps_by_slot: list[int] = [0] * (2 * n)
        self.matamata_pos: tuple[int, int] | None = None
        self.teju_under_nid: int = 0
        self.harpie_die: int = 0
        self.aieule_memory_reve: int = 0
        self.current_assaut_col: int = 0
        self.mach_activated_this_turn: list[list[bool]] = [[False, False] for _ in range(n)]
        self.reve_resolved_this_turn: set[int] = set()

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

        self.metrics: CoreMetrics = CoreMetrics()
        self._step2_cache_active: bool = False
        self._step2_threat_cache: dict[tuple[Any, ...], Any] = {}

    def clone(self, *, clone_metrics: bool = True) -> CoreState:
        st = CoreState(self.cfg, _empty=True)
        st._bag_seed = self._bag_seed
        st.tour, st.etape = self.tour, self.etape
        st.paravents_ouverts = self.paravents_ouverts
        st.post_early_victory = self.post_early_victory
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
        st.bag = list(self.bag)
        st.hand_card = list(self.hand_card)
        st.hand_d1, st.hand_d2 = list(self.hand_d1), list(self.hand_d2)
        st.def_loc = [list(r) for r in self.def_loc]
        st.slot_status = list(self.slot_status)
        st.gardiens_by_trig = [list(r) for r in self.gardiens_by_trig]
        st.reve_by_col = list(self.reve_by_col)
        st.temoin_eveil_couche = self.temoin_eveil_couche
        st.patron_ray = self.patron_ray
        st.duel_pos = self.duel_pos
        st.duel_cuirasse_pos = self.duel_cuirasse_pos
        st.tambour_reve = self.tambour_reve
        st._secret_oiseau_discard = self._secret_oiseau_discard
        st.r_trap_reserve = self.r_trap_reserve
        st.alt_reserve = self.alt_reserve
        st.essaim_reserve = self.essaim_reserve

        st.tile_in_bag_cycle = set(self.tile_in_bag_cycle)
        st.g1_last_bandeau = self.g1_last_bandeau
        st.boto_track_col = self.boto_track_col
        st.duel_guard_slot = self.duel_guard_slot
        st.duel_bridged = self.duel_bridged
        st.duel_bridged_slot = self.duel_bridged_slot
        st.duel_on_reve = self.duel_on_reve
        st.mach_trapped_anaconda = [list(r) for r in self.mach_trapped_anaconda]
        st.mach_g9_released = [list(r) for r in self.mach_g9_released]
        st.anaconda_host_slot = [list(r) for r in self.anaconda_host_slot]
        st.reve_trap_defs = list(self.reve_trap_defs)
        st.ground_alt = [list(r) for r in self.ground_alt]
        st.ground_alt_host_slot = [list(r) for r in self.ground_alt_host_slot]
        st.reve_insect_defs = list(self.reve_insect_defs)
        st.track_bug_teju = list(self.track_bug_teju)
        st.track_mycelium = list(self.track_mycelium)
        st.gardien_pollen = list(self.gardien_pollen)
        st.caiman_prisoner_by_slot = dict(self.caiman_prisoner_by_slot)
        st.captive_by_slot = dict(self.captive_by_slot)
        st.announced_card = list(self.announced_card)
        st.hand_card_public = list(self.hand_card_public)
        st.tapir_stumps_by_slot = list(self.tapir_stumps_by_slot)
        st.matamata_pos = self.matamata_pos
        st.teju_under_nid = self.teju_under_nid
        st.harpie_die = self.harpie_die
        st.aieule_memory_reve = self.aieule_memory_reve
        st.current_assaut_col = self.current_assaut_col
        st.mach_activated_this_turn = [list(r) for r in self.mach_activated_this_turn]
        st.reve_resolved_this_turn = set(self.reve_resolved_this_turn)

        st.metrics = self.metrics.clone() if clone_metrics else _INERT_METRICS
        st._step2_cache_active = False
        st._step2_threat_cache = {}
        return st

    def has_duel_deployed(self) -> bool:
        return (
            self.duel_pos is not None
            or self.duel_cuirasse_pos is not None
            or self.duel_guard_slot is not None
            or self.duel_bridged is not None
            or self.duel_on_reve != 0
        )

    def est_boisee(self, r: int, p: int) -> bool:
        return (
            1 <= p <= self.cfg.p_max
            and (self.arbres[r][p - 1] + self.souches[r][p - 1]) > 0
        )

    def est_boisee_pour_machine(self, r: int, p: int) -> bool:
        return self.est_boisee(r, p) and self.matamata_pos != (r, p)

    def is_ray_empty(self, r: int) -> bool:
        return all(
            (self.arbres[r][i] + self.souches[r][i]) == 0 for i in range(self.cfg.p_max)
        )

    def dernier_rempart(self, r: int) -> int | None:
        for p in range(self.cfg.p_max, 0, -1):
            if self.est_boisee(r, p):
                return p
        return None

    def dernier_rempart_machine(self, r: int) -> int | None:
        for p in range(self.cfg.p_max, 0, -1):
            if self.est_boisee_pour_machine(r, p):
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

    def next_machine_vers_coeur(self, r: int, from_p: int) -> int | None:
        for p in range(from_p + 1, self.cfg.p_max + 1):
            if self.est_boisee_pour_machine(r, p):
                return p
        return None

    def next_machine_vers_bordure(self, r: int, from_p: int) -> int | None:
        for p in range(from_p - 1, 0, -1):
            if self.est_boisee_pour_machine(r, p):
                return p
        return None

    def is_machine_in_forest(self, r: int, mt: int) -> bool:
        return not self.mach_retired[r][mt] and self.mach_pos[r][mt] > 0

    def protected_souches_count(self, r: int, p: int) -> int:
        return sum(
            1
            for s in range(self.cfg.n_players)
            for d_i in (0, 1)
            if self.def_loc[s][d_i] == ("SOUCHE_TAPIR", r, p)
        )

    def active_or_rooted_tapir_stumps(self) -> int:
        return sum(
            self.tapir_stumps_by_slot[sl]
            for sl, sc in enumerate(self.slot_status)
            if sc in (STATUS_ACTIVE, STATUS_REPOUSSE)
        )

    def effective_reve_effect(self, r_num: int) -> str:
        eff = self.cfg.tile_spec(f"R{r_num}").effect_kind
        if (
            r_num == 2
            and eff == "R2_A_LA_MEMOIRE_DES_SONGES"
            and self.aieule_memory_reve > 0
        ):
            return self.cfg.tile_spec(f"R{self.aieule_memory_reve}").effect_kind
        return eff

    def reve_capacity(self, r_num: int) -> int:
        if self.effective_reve_effect(r_num) == "R5_A_LE_GRAND_CONSEIL":
            return self.cfg.n_players
        return 2

    def reve_all_occupant_seats(self, r_num: int) -> list[int]:
        out = [s for s, _d in self.defenders_on_reve_tile(r_num)]
        if self.reve_trap_defs[r_num] > 0:
            sr = self.cfg.seat_of("R")
            if sr is not None:
                out.extend([sr] * self.reve_trap_defs[r_num])
        if self.reve_insect_defs[r_num] > 0:
            si = self.cfg.seat_of("I")
            if si is not None:
                out.extend([si] * self.reve_insect_defs[r_num])
        if self.cfg.is_95a and self.tambour_reve == r_num:
            sh = self.cfg.seat_of("H")
            if sh is not None:
                out.append(sh)
        return out

    def reve_total_occupants(self, r_num: int) -> int:
        return (
            len(self.defenders_on_reve_tile(r_num))
            + self.reve_trap_defs[r_num]
            + self.reve_insect_defs[r_num]
            + (1 if (self.cfg.is_95a and self.tambour_reve == r_num) else 0)
        )

    def reve_can_accept_peuple(self, r_num: int, peuple: str) -> bool:
        tot = self.reve_total_occupants(r_num)
        if tot >= self.reve_capacity(r_num):
            return False
        if self.effective_reve_effect(r_num) == "R5_A_LE_GRAND_CONSEIL":
            occ_peuples = {
                self.cfg.peuples[s] for s in self.reve_all_occupant_seats(r_num)
            }
            return peuple not in occ_peuples
        return True

    def is_active_perchoir_slot(self, sl: int) -> bool:
        return (
            self.cfg.frontier_slots[sl] == "G5"
            and self.slot_status[sl] == STATUS_ACTIVE
            and self.cfg.tile_spec("G5").effect_kind == "G5_A_LE_PERCHOIR"
        )

    def effective_sommeil_reves_count(self) -> int:
        _g_rep, r_rep, _n_rep = self.count_rooted_by_family()
        sl_m4 = self.slot_of_tile("M4")
        if (
            sl_m4 is not None
            and self.slot_status[sl_m4] == STATUS_REPOUSSE
            and self.cfg.tile_spec("M4").effect_kind == "M4_B_MIEL_DES_SONGES_PROFONDS"
            and sum(sum(row) for row in self.insectes) >= 3
        ):
            return r_rep + 1
        return r_rep

    def active_col_tactic(self, col_1_6: int) -> str:
        return self.cfg.col_tactic(col_1_6, self.col_flipped[col_1_6 - 1])

    def total_arbres(self) -> int:
        return sum(sum(row) for row in self.arbres)

    def total_souches(self) -> int:
        return sum(sum(row) for row in self.souches)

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
        return self.cfg.slot_of_tile(tile_id)

    def get_slot_status(self, slot_idx: int) -> int:
        return self.slot_status[slot_idx]

    def reve_at(self, col_1_6: int) -> int:
        return self.reve_by_col[col_1_6 - 1]

    def get_nid(self, r: int, p: int) -> int:
        return self.nids[r][p - 1]

    def defenders_count_on_cell(self, r: int, p: int) -> int:
        tgt = ("FORET", r, p)
        cnt = 0
        for locs in self.def_loc:
            if locs[0] == tgt:
                cnt += 1
            if locs[1] == tgt:
                cnt += 1
        return cnt

    def mach_tuple(self, r: int, mt: int) -> tuple[int, bool, int, int, bool]:
        return (
            self.mach_pos[r][mt],
            self.mach_retired[r][mt],
            self.mach_alt[r][mt],
            self.mach_col[r][mt],
            self.mach_boxed[r][mt],
        )

    def track_bug_teju_at(self, col_1_6: int) -> int:
        return self.track_bug_teju[col_1_6 - 1]

    def is_seat_paravent_open_by_r10c(self, seat: int) -> bool:
        if self.paravents_ouverts or self.cfg.peuples[seat] not in ("E", "I"):
            return False
        return any(
            rn > 0
            and self.effective_reve_effect(rn) == "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE"
            for rn in self.reve_by_col
        )

    def return_to_bag(self, cards: Sequence[int]) -> None:
        valid = [c for c in cards if c != CARD_NONE]
        if not valid:
            return
        self.bag.extend(valid)
        self.metrics.reset_chain()

    def draw_from_bag(self) -> tuple[int, int]:
        boxed = 0
        cfg = self.cfg
        seed = self._bag_seed
        rep_id = cfg.rep_id
        tour = self.tour
        etape = self.etape
        while self.bag:
            best_idx = 0
            best_key: tuple[int, int] | None = None
            for idx, c in enumerate(self.bag):
                kj = cle_jeton(cfg, c)
                k = (rand_u64(seed, rep_id, SRC_PIOCHE, tour, kj, etape), kj)
                if best_key is None or k < best_key:
                    best_key = k
                    best_idx = idx
            card = self.bag.pop(best_idx)
            if 1 <= card <= 12:
                r_m, mt_m = unpack_machine_card(card)
                if self.is_ray_empty(r_m):
                    self.mach_boxed[r_m][mt_m] = True
                    boxed += 1
                    continue
            return card, boxed
        return CARD_NONE, boxed

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        g_rep = r_rep = n_rep = 0
        for idx, st_code in enumerate(self.slot_status):
            if st_code == STATUS_REPOUSSE:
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
                if self.protected_souches_count(r, p) > s:
                    errs.append(f"Souches protegees Tapir > souches ({r},{p})")
                if (a + s) == 0 and (
                    self.machines_on_cell(r, p)
                    or self.defenders_on_cell(r, p)
                    or self.protected_souches_count(r, p) > 0
                    or self.insectes[r][p - 1] != 0
                    or self.pieges[r][p - 1] != 0
                    or self.ground_alt[r][p - 1] != 0
                    or self.nids[r][p - 1] != 0
                    or self.duel_pos == (r, p)
                    or self.duel_cuirasse_pos == (r, p)
                    or self.matamata_pos == (r, p)
                ):
                    errs.append(f"Piece sur parcelle vide ({r},{p})")

        duel_places = (
            (1 if self.duel_pos is not None else 0)
            + (1 if self.duel_cuirasse_pos is not None else 0)
            + (1 if self.duel_guard_slot is not None else 0)
            + (1 if self.duel_bridged is not None else 0)
            + (1 if self.duel_on_reve != 0 else 0)
        )
        if ("M" not in self.cfg.peuples and duel_places != 0) or duel_places > 1:
            errs.append("Conservation Duel violee")
        if self.duel_cuirasse_pos is not None:
            cr_d, cp_d = self.duel_cuirasse_pos
            if not self.est_boisee(cr_d, cp_d) or self.souches[cr_d][cp_d - 1] < 1:
                errs.append("Duel cuirasse Tapir hors parcelle avec Souche")
        if self.duel_guard_slot is not None and (
            self.slot_status[self.duel_guard_slot] != STATUS_ACTIVE
        ):
            errs.append("Duel Jaguar sur slot inactif")
        if self.duel_bridged is not None:
            br0, br1, bp = self.duel_bridged
            if (
                not self.est_boisee(br0, bp)
                or not self.est_boisee(br1, bp)
                or self.duel_bridged_slot is None
                or self.slot_status[self.duel_bridged_slot] != STATUS_ACTIVE
            ):
                errs.append("Duel pont Atele invalide")
        if self.duel_on_reve != 0 and self.reve_col(self.duel_on_reve) is None:
            errs.append("Duel sur Reve inactif")

        if (
            self.r_trap_reserve < 0
            or sum(sum(r) for r in self.pieges)
            + sum(sum(r) for r in self.mach_trapped_anaconda)
            + sum(self.reve_trap_defs)
            + self.r_trap_reserve
            != (2 if "R" in self.cfg.peuples else 0)
        ):
            errs.append("Conservation Pieges violee")

        if (
            self.alt_reserve < 0
            or sum(sum(r) for r in self.mach_alt)
            + sum(sum(r) for r in self.ground_alt)
            + self.alt_reserve
            != (3 if "E" in self.cfg.peuples else 0)
        ):
            errs.append("Conservation Alterations violee")

        if (
            self.essaim_reserve < 0
            or sum(sum(r) for r in self.insectes)
            + sum(self.reve_insect_defs)
            + sum(self.track_bug_teju)
            + sum(self.track_mycelium)
            + sum(self.gardien_pollen)
            + self.essaim_reserve
            != (5 if "I" in self.cfg.peuples else 0)
        ):
            errs.append("Conservation Insectes violee")

        if self.tambour_reve != 0 and (
            "H" not in self.cfg.peuples or self.reve_col(self.tambour_reve) is None
        ):
            errs.append("Tambour invalide")

        for rn in range(1, 11):
            if self.reve_col(rn) is None:
                if (
                    self.defenders_on_reve_tile(rn)
                    or self.reve_trap_defs[rn] != 0
                    or self.reve_insect_defs[rn] != 0
                ):
                    errs.append(f"Pieces sur Reve inactif R{rn}")
            elif self.reve_total_occupants(rn) > self.reve_capacity(rn):
                errs.append(f"Capacite Reve R{rn} depassee")

        seen_g: set[int] = set()
        for ti, gl in enumerate(self.gardiens_by_trig):
            if len(gl) > 2:
                errs.append(f"Plus de 2 Gardiens sur bandeau {ti + 1}")
            for gn in gl:
                if gn in seen_g or (ti + 1) not in self.cfg.allowed_triggers(f"G{gn}"):
                    errs.append(f"Gardien G{gn} hors bandeau autorise")
                seen_g.add(gn)
        for gn in range(1, 16):
            if self.gardien_pollen[gn] > 0 and gn not in seen_g:
                errs.append(f"Pollen sur Gardien G{gn} absent de la piste")

        if self.matamata_pos is not None:
            mr, mp = self.matamata_pos
            sl10 = self.slot_of_tile("G10")
            if (
                10 in seen_g
                or sl10 is None
                or self.slot_status[sl10] != STATUS_ACTIVE
                or not self.est_boisee(mr, mp)
                or self.machines_on_cell(mr, mp)
                or not any(
                    p2 != mp and self.est_boisee(mr, p2) for p2 in range(1, p_m + 1)
                )
            ):
                errs.append("Etat Matamata invalide")

        if self.teju_under_nid > 0:
            sl14 = self.slot_of_tile("G14")
            if (
                14 in seen_g
                or sl14 is None
                or self.slot_status[sl14] != STATUS_ACTIVE
                or not any(
                    self.nids[r][pi] == self.teju_under_nid
                    for r in range(n)
                    for pi in range(p_m)
                )
            ):
                errs.append("Couvaison Teju sous Nid invalide")

        if (
            self.etape == 4 and self.current_assaut_col == 0 and self.paravents_ouverts
        ) or self.etape == 5:
            if self.boto_track_col != 0:
                errs.append("Boto sur piste hors Assaut")
            for r in range(n):
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if (
                        self.mach_col[r][mt] != 0
                        and self.mach_trapped_anaconda[r][mt] == 0
                        and not self.mach_g9_released[r][mt]
                    ):
                        errs.append(
                            f"Machine ({r},{mt}) sur piste sans Etreinte hors Assaut"
                        )

        if self.etape >= 4:
            for sl in range(2 * n):
                defs_sl = self.defenders_on_frontier(sl)
                if defs_sl and not (
                    self.is_active_perchoir_slot(sl) and len(defs_sl) <= 1
                ):
                    errs.append("Defenseur sur frontiere apres Etape 3")

        hands = [c for c in self.hand_card if c != CARD_NONE]
        for tid_b, card_b, g_b in (("G1", CARD_TILE_G1, 1), ("G8", CARD_TILE_G8, 8)):
            cnt_b = (
                self.bag.count(card_b)
                + hands.count(card_b)
                + self.announced_card.count(card_b)
                + (1 if (tid_b == "G8" and self.boto_track_col > 0) else 0)
            )
            if tid_b in self.tile_in_bag_cycle:
                sl_b = self.slot_of_tile(tid_b)
                if (
                    cnt_b != 1
                    or g_b in seen_g
                    or sl_b is None
                    or self.slot_status[sl_b] != STATUS_ACTIVE
                ):
                    errs.append(f"Cycle sac {tid_b} incoherent")
            elif cnt_b != 0 or (tid_b == "G8" and self.boto_track_col != 0):
                errs.append(f"Mini-Tuile {tid_b} hors cycle actif")

        for s in range(n):
            in_inf = 0
            for d_i in (0, 1):
                loc = self.def_loc[s][d_i]
                kind = loc[0]
                sc = saboteur_card_code(s, d_i)
                if kind == "SAC":
                    in_inf += 1
                    if (
                        self.bag.count(sc) != 1
                        or hands.count(sc) != 0
                        or self.announced_card.count(sc) != 0
                    ):
                        errs.append(f"Infiltre ({s},{d_i}) absent du sac")
                elif kind == "PARAVENT":
                    in_inf += 1
                    if (
                        hands.count(sc) != 1
                        or self.bag.count(sc) != 0
                        or self.announced_card.count(sc) != 0
                    ):
                        errs.append(f"Infiltre ({s},{d_i}) absent du paravent")
                elif kind == "ANNONCE":
                    in_inf += 1
                    s_h = loc[1]
                    if (
                        self.announced_card[s_h] != sc
                        or self.bag.count(sc) != 0
                        or hands.count(sc) != 0
                    ):
                        errs.append(f"Infiltre ({s},{d_i}) absent d'annonce")
                elif (
                    self.bag.count(sc) != 0
                    or hands.count(sc) != 0
                    or self.announced_card.count(sc) != 0
                ):
                    errs.append(f"Infiltre fantome ({s},{d_i})")
            if in_inf > 1:
                errs.append(f"Plus d'1 Defenseur infiltre pour {s}")

        if (
            self.bag.count(CARD_PATRON)
            + self.announced_card.count(CARD_PATRON)
            + (1 if self.patron_ray is not None else 0)
            != (1 if self.cfg.patron_in_game else 0)
            or CARD_PATRON in hands
        ):
            errs.append("Conservation Patron violee")

        captives_set = set(self.captive_by_slot.values())
        for sl_c, (cr, cm) in self.captive_by_slot.items():
            if (
                self.slot_status[sl_c] != STATUS_ACTIVE
                or self.mach_retired[cr][cm]
                or self.mach_pos[cr][cm] != 0
                or self.mach_alt[cr][cm] < 1
            ):
                errs.append(f"Captive Chamane invalide ({cr},{cm})")

        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                mc = machine_card_code(r, mt)
                caiman_cnt = sum(
                    1
                    for sl_p, v in self.caiman_prisoner_by_slot.items()
                    if v == (r, mt) and self.slot_status[sl_p] == STATUS_ACTIVE
                )
                cnt = (
                    self.bag.count(mc)
                    + hands.count(mc)
                    + self.announced_card.count(mc)
                    + (1 if self.mach_col[r][mt] > 0 else 0)
                    + (1 if self.mach_boxed[r][mt] else 0)
                    + caiman_cnt
                )
                if cnt != 1:
                    errs.append(f"Conservation Machine ({r},{mt}) violee")
                if (
                    not self.mach_retired[r][mt]
                    and (r, mt) not in captives_set
                    and not self.est_boisee_pour_machine(r, self.mach_pos[r][mt])
                ):
                    errs.append(f"Machine ({r},{mt}) sur parcelle invalide")
        return errs

    def audit_post_menage(self) -> list[str]:
        errs = self.audit_invariants()
        n = self.cfg.n_players
        for s in range(n):
            for d_i in (0, 1):
                if self.def_loc[s][d_i][0] in ("FORET", "FRONTIERE", "REVE"):
                    errs.append(
                        f"Defenseur ({s},{d_i}) non libere apres Menage : {self.def_loc[s][d_i]}"
                    )
        if self.duel_pos is not None:
            errs.append("duel_pos non rendu au Menage")
        if self.duel_bridged is not None:
            errs.append("duel_bridged non rendu au Menage")
        if self.duel_on_reve != 0:
            errs.append("duel_on_reve non rendu au Menage")
        if self.tambour_reve != 0:
            errs.append("tambour_reve non rendu au Menage")
        if self._secret_oiseau_discard != 0:
            errs.append("_secret_oiseau_discard non remis a 0 au Menage")
        if self.harpie_die != 0:
            errs.append("harpie_die non remis a 0 au Menage")
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if self.mach_trapped_anaconda[r][mt] != 0:
                    errs.append(f"mach_trapped_anaconda non rendu ({r},{mt})")
        return errs


@dataclass(frozen=True, slots=True)
class PlayerObs:
    _st: CoreState
    observer_seat: int
    open_paravents: bool = False
    blind_all_paravents: bool = False

    @property
    def cfg(self) -> CoreConfig:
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
    def post_early_victory(self) -> bool:
        return self._st.post_early_victory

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
    def duel_cuirasse_pos(self) -> tuple[int, int] | None:
        return self._st.duel_cuirasse_pos

    @property
    def duel_guard_slot(self) -> int | None:
        return self._st.duel_guard_slot

    @property
    def duel_bridged(self) -> tuple[int, int, int] | None:
        return self._st.duel_bridged

    @property
    def duel_bridged_slot(self) -> int | None:
        return self._st.duel_bridged_slot

    @property
    def duel_on_reve(self) -> int:
        return self._st.duel_on_reve

    def has_duel_deployed(self) -> bool:
        return self._st.has_duel_deployed()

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

    @property
    def g1_last_bandeau(self) -> int:
        return self._st.g1_last_bandeau

    @property
    def boto_track_col(self) -> int:
        return self._st.boto_track_col

    @property
    def matamata_pos(self) -> tuple[int, int] | None:
        return self._st.matamata_pos

    @property
    def teju_under_nid(self) -> int:
        return self._st.teju_under_nid

    @property
    def harpie_die(self) -> int:
        return self._st.harpie_die

    @property
    def aieule_memory_reve(self) -> int:
        return self._st.aieule_memory_reve

    @property
    def current_assaut_col(self) -> int:
        return self._st.current_assaut_col

    def tiles_in_bag_cycle(self) -> frozenset[str]:
        return frozenset(self._st.tile_in_bag_cycle)

    def is_mach_trapped_anaconda(self, r: int, mt: int) -> bool:
        return self._st.mach_trapped_anaconda[r][mt] > 0

    def is_mach_g9_released(self, r: int, mt: int) -> bool:
        return self._st.mach_g9_released[r][mt]

    def mach_trapped_anaconda(self, r: int, mt: int) -> int:
        return self._st.mach_trapped_anaconda[r][mt]

    def anaconda_host_slot(self, r: int, mt: int) -> int:
        return self._st.anaconda_host_slot[r][mt]

    def reve_trap_defs(self, r_num: int) -> int:
        return self._st.reve_trap_defs[r_num]

    def ground_alt(self, r: int, p: int) -> int:
        return self._st.ground_alt[r][p - 1]

    def ground_alt_host_slot(self, r: int, p: int) -> int:
        return self._st.ground_alt_host_slot[r][p - 1]

    def reve_insect_defs(self, r_num: int) -> int:
        return self._st.reve_insect_defs[r_num]

    def track_bug_teju(self, col_1_6: int) -> int:
        return self._st.track_bug_teju[col_1_6 - 1]

    def track_bug_teju_at(self, col_1_6: int) -> int:
        return self._st.track_bug_teju[col_1_6 - 1]

    def track_mycelium(self, col_1_6: int) -> int:
        return self._st.track_mycelium[col_1_6 - 1]

    def gardien_pollen(self, g_num: int) -> int:
        return self._st.gardien_pollen[g_num]

    def caiman_prisoner_by_slot(self) -> dict[int, tuple[int, int]]:
        return dict(self._st.caiman_prisoner_by_slot)

    def captive_by_slot(self) -> dict[int, tuple[int, int]]:
        return dict(self._st.captive_by_slot)

    def announced_card(self, seat: int) -> int:
        return self._st.announced_card[seat]

    def is_hand_card_public(self, seat: int) -> bool:
        return self._st.hand_card_public[seat]

    def is_seat_paravent_open_by_r10c(self, seat: int) -> bool:
        return self._st.is_seat_paravent_open_by_r10c(seat)

    def tapir_stumps_by_slot(self) -> tuple[int, ...]:
        return tuple(self._st.tapir_stumps_by_slot)

    def mach_activated_this_turn(self, r: int, mt: int) -> bool:
        return self._st.mach_activated_this_turn[r][mt]

    def reve_resolved_this_turn(self) -> frozenset[int]:
        return frozenset(self._st.reve_resolved_this_turn)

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

    def get_nid(self, r: int, p: int) -> int:
        return self._st.nids[r][p - 1]

    def est_boisee(self, r: int, p: int) -> bool:
        return self._st.est_boisee(r, p)

    def is_ray_empty(self, r: int) -> bool:
        return self._st.is_ray_empty(r)

    def dernier_rempart(self, r: int) -> int | None:
        return self._st.dernier_rempart(r)

    def dernier_rempart_machine(self, r: int) -> int | None:
        return self._st.dernier_rempart_machine(r)

    def next_boisee_vers_coeur(self, r: int, from_p: int) -> int | None:
        return self._st.next_boisee_vers_coeur(r, from_p)

    def next_boisee_vers_bordure(self, r: int, from_p: int) -> int | None:
        return self._st.next_boisee_vers_bordure(r, from_p)

    def next_machine_vers_coeur(self, r: int, from_p: int) -> int | None:
        return self._st.next_machine_vers_coeur(r, from_p)

    def next_machine_vers_bordure(self, r: int, from_p: int) -> int | None:
        return self._st.next_machine_vers_bordure(r, from_p)

    def mach_state(self, r: int, mt: int) -> tuple[int, bool, int, int, bool]:
        return (
            self._st.mach_pos[r][mt],
            self._st.mach_retired[r][mt],
            self._st.mach_alt[r][mt],
            self._st.mach_col[r][mt],
            self._st.mach_boxed[r][mt],
        )

    def mach_tuple(self, r: int, mt: int) -> tuple[int, bool, int, int, bool]:
        return self.mach_state(r, mt)

    def slot_status(self, slot_idx: int) -> int:
        return self._st.slot_status[slot_idx]

    def get_slot_status(self, slot_idx: int) -> int:
        return self._st.slot_status[slot_idx]

    def gardiens_on_trig(self, trig_1_3: int) -> tuple[int, ...]:
        return tuple(self._st.gardiens_by_trig[trig_1_3 - 1])

    def gardien_bandeau_of(self, g_num: int) -> int | None:
        for ti, gl in enumerate(self._st.gardiens_by_trig):
            if g_num in gl:
                return ti + 1
        return None

    def continuous_defense_bonus(self, r: int, p: int) -> int:
        if not _CONT_QUERY_CACHE:
            from engine.tiles import (
                query_continuous_defense_bonus,
                query_continuous_seuil_delta,
            )

            _CONT_QUERY_CACHE.extend(
                (query_continuous_defense_bonus, query_continuous_seuil_delta)
            )
        return _CONT_QUERY_CACHE[0](self._st, r, p)

    def continuous_seuil_delta(self, col_1_6: int, r: int, p: int, tac: str) -> int:
        if not _CONT_QUERY_CACHE:
            from engine.tiles import (
                query_continuous_defense_bonus,
                query_continuous_seuil_delta,
            )

            _CONT_QUERY_CACHE.extend(
                (query_continuous_defense_bonus, query_continuous_seuil_delta)
            )
        return _CONT_QUERY_CACHE[1](self._st, col_1_6, r, p, tac)

    def step2_threat_cache(self) -> dict[tuple[Any, ...], Any] | None:
        return self._st._step2_threat_cache if self._st._step2_cache_active else None

    def active_gardiens_count(self) -> int:
        return sum(len(x) for x in self._st.gardiens_by_trig)

    def reve_at(self, col_1_6: int) -> int:
        return self._st.reve_by_col[col_1_6 - 1]

    def reve_col(self, r_num: int) -> int | None:
        return self._st.reve_col(r_num)

    def effective_reve_effect(self, r_num: int) -> str:
        return self._st.effective_reve_effect(r_num)

    def reve_capacity(self, r_num: int) -> int:
        return self._st.reve_capacity(r_num)

    def reve_total_occupants(self, r_num: int) -> int:
        return self._st.reve_total_occupants(r_num)

    def reve_all_occupant_seats(self, r_num: int) -> tuple[int, ...]:
        return tuple(self._st.reve_all_occupant_seats(r_num))

    def reve_can_accept_peuple(self, r_num: int, peuple: str) -> bool:
        return self._st.reve_can_accept_peuple(r_num, peuple)

    def is_active_perchoir_slot(self, sl: int) -> bool:
        return self._st.is_active_perchoir_slot(sl)

    def effective_sommeil_reves_count(self) -> int:
        return self._st.effective_sommeil_reves_count()

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        return self._st.count_rooted_by_family()

    def defenders_on_cell_count(self, r: int, p: int) -> int:
        return self._st.defenders_count_on_cell(r, p)

    def defenders_count_on_cell(self, r: int, p: int) -> int:
        return self._st.defenders_count_on_cell(r, p)

    def frontier_occupant_counts(self) -> list[int]:
        counts = [0] * (2 * self._st.cfg.n_players)
        for locs in self._st.def_loc:
            if locs[0][0] == "FRONTIERE":
                counts[locs[0][1]] += 1
            if locs[1][0] == "FRONTIERE":
                counts[locs[1][1]] += 1
        return counts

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
        can_see = (
            self._st.paravents_ouverts
            or self.open_paravents
            or (
                not self.blind_all_paravents
                and (
                    seat == self.observer_seat
                    or self._st.is_seat_paravent_open_by_r10c(seat)
                )
            )
        )
        if can_see:
            return (
                self._st.hand_card[seat],
                self._st.hand_d1[seat],
                self._st.hand_d2[seat],
            )
        if not self.blind_all_paravents and self._st.hand_card_public[seat]:
            return (self._st.hand_card[seat], 0, 0)
        return (-1 if self._st.hand_card[seat] != CARD_NONE else CARD_NONE, 0, 0)
