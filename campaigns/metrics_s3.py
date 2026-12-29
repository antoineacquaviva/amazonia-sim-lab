"""Métriques S3 : Double Horizon, équité des Peuples, entonnoir, crédit contrefactuel & 30 tuiles."""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from bots import make_agent
from campaigns.stats import (
    Estimate,
    benjamini_hochberg,
    cvar20,
    empirical_bayes_shrink,
    paired_delta_stats,
    percentile,
    stratified_estimate,
)
from engine.assises import (
    DIFFICULTIES,
    UNIVERSAL_ORDER,
    CircleSpec,
)
from engine.catalog import (
    ALL_TILE_IDS,
    CATALOG_30_TILES,
    FRONTIER_DEFS,
)
from engine.core import (
    Action,
    Agent,
    _return_pawn_from_loc,
    init_turn_cursor,
    play_from_cursor,
)
from engine.core import play_game as _engine_play_game
from engine.regles import max_col_oubli_reve
from engine.rng import (
    MACHINE_TYPES,
    BagPiece,
    GameScenario,
    machine_piece,
)
from engine.state import (
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    STATUS_A_CONSTRUIRE,
    TRACK_LEN,
    TRIOMPHE_OUTCOMES,
    GameConfig,
    GameMetrics,
    GameState,
    PlayerObservation,
)

SUCCESS_THRESHOLDS: tuple[int, ...] = (50, 55, 60, 65, 70, 75, 80, 85, 90)
KEY_CLAUSES: tuple[str, ...] = (
    "repli_abatteuse",
    "repli_main_rayon_rase",
    "tambour_evince_simultane",
    "abstention_forcee_vague1",
    "toucan_etouffement",
    "nid_demonte_vidage",
    "coupe_rase_coeur",
    "coupe_rase_patron",
    "ruche_protection_souches_percee_zero",
    "alteration_prioritaire_sur_piege",
    "piege_declenche",
    "anaconda_capture",
    "anaconda_liberation_enracinement",
    "triomphe_tour_7",
)


def _r4(x: float) -> float:
    return round(float(x), 4)


def _optional(x: float | None) -> float | None:
    return None if x is None else _r4(x)


def _bounds(lo: float | None, hi: float | None) -> list[float] | None:
    return None if lo is None or hi is None else [_r4(lo), _r4(hi)]


def _round_ci(
    mean: float, se: float | None, lo: float | None, hi: float | None, p_val: float | None
) -> dict[str, float | None]:
    return {
        "mean": _r4(mean),
        "se": _optional(se),
        "ci95_low": _optional(lo),
        "ci95_high": _optional(hi),
        "p_value": p_val,
    }


@dataclass(frozen=True, slots=True)
class T7Projection:
    """Projection complète au Tour 7 (None lorsqu'une fin anticipée n'est pas prolongée)."""

    score_final: int
    arbres_debout: int
    souches: int
    palets_retires: int
    symboles: int
    conversions_effectives: int
    symboles_excedentaires: int
    ratio_score: float
    score_pct: float
    min_arbres_par_rayon: int
    ray_trees: tuple[int, ...]
    ray_razed: tuple[bool, ...]
    phys_ops: int
    bga_pauses: int
    tiles_built: int
    tile_built_turn: tuple[tuple[str, int], ...]
    tile_rooted_turn: tuple[tuple[str, int], ...]
    tile_rooted_reason: tuple[tuple[str, str], ...]
    tile_activations: tuple[tuple[str, int], ...]
    exhausted_sanctuaries: int


@dataclass(frozen=True, slots=True)
class GameSample:
    """Résumé immuable compact d'une partie (compatible pickling multiprocessing)."""

    circle_id: int
    n_players: int
    peuples: tuple[str, ...]
    difficulty: str
    rep_idx: int
    total_palets: int
    official_outcome: str
    official_tour_fin: int
    official_score_final: int
    official_arbres_debout: int
    official_souches: int
    official_ratio_score: float
    potential_repousse_score_at_triomphe: int | None
    t7_score_final: int
    t7_arbres_debout: int
    t7_souches: int
    t7_palets_retires: int
    t7_symboles: int
    t7_conversions_effectives: int
    t7_symboles_excedentaires: int
    t7_ratio_score: float
    t7_min_arbres_par_rayon: int
    ray_trees_official: tuple[int, ...]
    ray_trees_t7: tuple[int, ...]
    ray_razed_t7: tuple[bool, ...]
    bga_pauses: int
    bga_pauses_by_step: tuple[int, int, int, int, int]
    bga_assaut_pauses: int
    phys_ops: int
    phys_ops_by_step: tuple[int, int, int, int, int]
    tiles_built: int
    builds_by_turn: tuple[int, int, int, int, int, int, int]
    tile_built_turn: tuple[tuple[str, int], ...]
    tile_rooted_turn: tuple[tuple[str, int], ...]
    tile_activations: tuple[tuple[str, int], ...]
    tile_bag_entries: tuple[tuple[str, int], ...]
    tile_demount_count: tuple[tuple[str, int], ...]
    tile_first_invest_turn: tuple[tuple[str, int], ...]
    tile_invest_pawns_total: tuple[tuple[str, int], ...]
    bga_pauses_by_tile: tuple[tuple[str, int], ...]
    draws_patron: int
    draws_infiltre: int
    draws_mini_tuile: int
    draws_machine: int
    anaconda_captive_turns: int
    machine_fates: tuple[int, ...]
    palet_ledger: tuple[int, int, int, int, int]
    wave_tile_collisions: tuple[int, int]
    wave_evicted_pawns: tuple[int, int]
    wave_tambour_evictions: tuple[int, int]
    orphan_build_pawns: int
    w2_revision_rounds: int
    w2_revised_moves: int
    accalmie_counts: tuple[int, int, int, int]
    clauses: tuple[tuple[str, int], ...]
    # Méta-données de suivi pour agrégations rapides
    is_triomphe: bool
    strict_trees_saved_pct: float
    t7_score_pct: float
    official_turns: int
    bga_pauses_per_turn: float
    phys_ops_per_turn: float
    tambour_used_count: int
    turn_snapshots: tuple[tuple[float, ...], ...] = ()
    official_exhausted_sanctuaries: int = 0
    t7_exhausted_sanctuaries: int = 0
    automatic_roots: int = 0
    preplanned_moves: int = 0
    fallback_moves: int = 0
    early_dice: int = 0
    scenario_seed: int = -1
    bot_seed: int = -1
    tile_rooted_reason: tuple[tuple[str, str], ...] = ()
    t7_projection: T7Projection | None = None
    bga_assaut_invalid_pauses: int = 0

    @property
    def pair_key(self) -> tuple[int, int, int]:
        """Clé d'appariement : même table, mêmes tirages, même graine de bot."""
        return (self.circle_id, self.scenario_seed, self.bot_seed)


MEASURE_NON_JOUEE = "NON_JOUEE"
MEASURE_PEU_JOUEE = "PEU_JOUEE"
MEASURE_JOUEE = "JOUEE"


def tile_measure_status(built_games: int, paired_games: int) -> str:
    """Statut de mesurabilité d'une tuile selon la part des parties où le bot la bâtit."""
    if paired_games <= 0:
        return MEASURE_NON_JOUEE
    rate = float(built_games) / float(paired_games)
    if rate < 0.05:
        return MEASURE_NON_JOUEE
    if rate < 0.25:
        return MEASURE_PEU_JOUEE
    return MEASURE_JOUEE


def paired_score_deltas(
    variant: Sequence[GameSample], reference: Sequence[GameSample]
) -> tuple[list[float], list[float]]:
    """Écarts (variante - référence) en points de % et en arbres, sur les seules paires communes."""
    ref_by_key: dict[tuple[int, int, int], GameSample] = {}
    for r_s in reference:
        if r_s.scenario_seed < 0:
            continue
        if r_s.pair_key in ref_by_key:
            raise ValueError(f"Référence en double pour la paire {r_s.pair_key}")
        ref_by_key[r_s.pair_key] = r_s
    d_pct: list[float] = []
    d_trees: list[float] = []
    for s in variant:
        r = ref_by_key.get(s.pair_key)
        if r is None or s.scenario_seed < 0:
            continue
        d_pct.append(s.t7_score_pct - r.t7_score_pct)
        d_trees.append(float(s.t7_score_final - r.t7_score_final))
    return (d_pct, d_trees)


def alternating_difficulties(
    circles: Sequence[CircleSpec], difficulties: Sequence[str] = DIFFICULTIES
) -> list[str]:
    """Alterne les difficultés au sein de chaque taille de table.

    Alterner sur l'indice brut d'une liste rangée 3J, 4J, 5J, 6J lie la difficulté à la taille de
    table (3J et 5J toujours dans l'une, 4J et 6J toujours dans l'autre).
    """
    seen: dict[int, int] = {}
    out: list[str] = []
    for c in circles:
        k = seen.get(c.n_players, 0)
        seen[c.n_players] = k + 1
        out.append(difficulties[k % len(difficulties)])
    return out


def paired_score_block(
    variant: Sequence[GameSample], reference: Sequence[GameSample]
) -> dict[str, Any]:
    """Bloc compact d'écart apparié (score T7) : points de %, arbres, IC 95 %, p, supériorité."""
    d_pct, d_trees = paired_score_deltas(variant, reference)
    st_pct = paired_delta_stats(d_pct)
    st_trees = paired_delta_stats(d_trees)
    return {
        "n_pairs": st_pct["n_pairs"],
        "delta_pt": st_pct["delta"],
        "ci95_pt": st_pct["ci95"],
        "delta_arbres": st_trees["delta"],
        "ci95_arbres": st_trees["ci95"],
        "p_value": st_pct["p_value"],
        "prob_superiority_pct": st_pct["prob_superiority_pct"],
    }


def extract_game_sample(
    state: GameState,
    circle_id: int,
    rep_idx: int,
    *,
    use_t7_metrics: bool = False,
    scenario_seed: int = -1,
    bot_seed: int = -1,
) -> GameSample:
    """Extrait un GameSample compact depuis un GameState terminé."""
    cfg = state.config
    off_res = state.result
    assert off_res is not None
    tri = state.triomphe_snapshot
    off = tri if tri is not None else off_res
    has_proj = state.projected_t7_result is not None
    res_t7 = state.projected_t7_result if state.projected_t7_result is not None else off_res
    m_src: GameMetrics = (
        state.metrics
        if (use_t7_metrics or state.metrics_at_triomphe is None)
        else state.metrics_at_triomphe
    )
    m_t7: GameMetrics = (
        state.projected_t7_metrics
        if (has_proj and state.projected_t7_metrics is not None)
        else state.metrics
    )
    clause_src = (
        state.clause_counters
        if (use_t7_metrics or state.clause_counters_at_triomphe is None)
        else state.clause_counters_at_triomphe
    )
    tot_p = cfg.total_initial_palets
    is_tri = off.outcome in TRIOMPHE_OUTCOMES
    pot_rep = state.potential_repousse_score_at_triomphe
    if is_tri and pot_rep is not None:
        strict_pct = (100.0 * float(pot_rep)) / float(tot_p)
    else:
        strict_pct = 100.0 * res_t7.ratio_score

    ray_t7 = (
        state.projected_t7_ray_trees
        if (has_proj and state.projected_t7_ray_trees is not None)
        else tuple(r.total_arbres() for r in state.rayons)
    )
    ray_off = (
        state.ray_trees_at_triomphe
        if (is_tri and state.ray_trees_at_triomphe is not None)
        else tuple(r.total_arbres() for r in state.rayons)
    )
    ray_razed_t7 = (
        state.projected_t7_ray_razed
        if (has_proj and state.projected_t7_ray_razed is not None)
        else tuple(r.est_rase for r in state.rayons)
    )
    off_turns = max(1, off.tour_fin)
    ac = m_src.accalmie_counts
    fates = (
        m_src.m_fate_rayon_rase,
        m_src.m_fate_etouffe_toucan,
        m_src.m_fate_captif_anaconda,
        m_src.m_fate_etouffe_engagement,
        m_src.m_fate_etouffe_reve,
        m_src.m_fate_alteree,
        m_src.m_fate_piegee,
        m_src.m_fate_parade,
        m_src.m_fate_percee_ordinaire,
        m_src.m_fate_percee_coupe_rase,
    )
    ledger = (
        m_src.arbres_couches_en_souches,
        m_src.souches_retirees_ordinaire,
        m_src.arbres_retires_ordinaire,
        m_src.arbres_retires_coupe_rase,
        m_src.souches_retirees_coupe_rase,
    )
    clauses_t = tuple(
        (k, int(clause_src.get(k, 0)))
        for k in KEY_CLAUSES
        if clause_src.get(k, 0) > 0
    )
    tamb_used = m_src.tambour_placed
    t7_proj: T7Projection | None
    if is_tri and not cfg.continue_after_triomphe:
        t7_proj = None
    else:
        t7_proj = T7Projection(
            score_final=res_t7.score_final,
            arbres_debout=res_t7.arbres_debout,
            souches=res_t7.souches,
            palets_retires=res_t7.palets_retires,
            symboles=res_t7.symboles,
            conversions_effectives=res_t7.conversions_effectives,
            symboles_excedentaires=res_t7.symboles_excedentaires,
            ratio_score=res_t7.ratio_score,
            score_pct=100.0 * res_t7.ratio_score,
            min_arbres_par_rayon=res_t7.min_arbres_par_rayon,
            ray_trees=ray_t7,
            ray_razed=ray_razed_t7,
            phys_ops=m_t7.phys_ops,
            bga_pauses=m_t7.bga_pauses,
            tiles_built=m_t7.tiles_built,
            tile_built_turn=tuple(sorted(m_t7.tile_built_turn.items())),
            tile_rooted_turn=tuple(sorted(m_t7.tile_rooted_turn.items())),
            tile_rooted_reason=tuple(sorted(m_t7.tile_rooted_reason.items())),
            tile_activations=tuple(sorted(m_t7.tile_activations.items())),
            exhausted_sanctuaries=m_t7.exhausted_sanctuaries,
        )
    return GameSample(
        circle_id=circle_id,
        n_players=cfg.n_players,
        peuples=cfg.peuples,
        difficulty=cfg.difficulty,
        rep_idx=rep_idx,
        total_palets=tot_p,
        official_outcome=off.outcome,
        official_tour_fin=off.tour_fin,
        official_score_final=off.score_final,
        official_arbres_debout=off.arbres_debout,
        official_souches=off.souches,
        official_ratio_score=off.ratio_score,
        potential_repousse_score_at_triomphe=pot_rep,
        t7_score_final=res_t7.score_final,
        t7_arbres_debout=res_t7.arbres_debout,
        t7_souches=res_t7.souches,
        t7_palets_retires=res_t7.palets_retires,
        t7_symboles=res_t7.symboles,
        t7_conversions_effectives=res_t7.conversions_effectives,
        t7_symboles_excedentaires=res_t7.symboles_excedentaires,
        t7_ratio_score=res_t7.ratio_score,
        t7_min_arbres_par_rayon=res_t7.min_arbres_par_rayon,
        ray_trees_official=ray_off,
        ray_trees_t7=ray_t7,
        ray_razed_t7=ray_razed_t7,
        bga_pauses=m_src.bga_pauses,
        bga_pauses_by_step=(
            m_src.bga_pauses_by_step[0],
            m_src.bga_pauses_by_step[1],
            m_src.bga_pauses_by_step[2],
            m_src.bga_pauses_by_step[3],
            m_src.bga_pauses_by_step[4],
        ),
        bga_assaut_pauses=m_src.bga_assaut_pauses,
        phys_ops=m_src.phys_ops,
        phys_ops_by_step=(
            m_src.phys_ops_by_step[0],
            m_src.phys_ops_by_step[1],
            m_src.phys_ops_by_step[2],
            m_src.phys_ops_by_step[3],
            m_src.phys_ops_by_step[4],
        ),
        tiles_built=m_src.tiles_built,
        builds_by_turn=(
            m_src.builds_by_turn[0],
            m_src.builds_by_turn[1],
            m_src.builds_by_turn[2],
            m_src.builds_by_turn[3],
            m_src.builds_by_turn[4],
            m_src.builds_by_turn[5],
            m_src.builds_by_turn[6],
        ),
        tile_built_turn=tuple(sorted(m_src.tile_built_turn.items())),
        tile_rooted_turn=tuple(sorted(m_src.tile_rooted_turn.items())),
        tile_activations=tuple(sorted(m_src.tile_activations.items())),
        tile_bag_entries=tuple(sorted(m_src.tile_bag_entries.items())),
        tile_demount_count=tuple(sorted(m_src.tile_demount_count.items())),
        tile_first_invest_turn=tuple(sorted(m_src.tile_first_invest_turn.items())),
        tile_invest_pawns_total=tuple(sorted(m_src.tile_invest_pawns_total.items())),
        bga_pauses_by_tile=tuple(sorted(m_src.bga_pauses_by_tile.items())),
        draws_patron=m_src.draws_patron,
        draws_infiltre=m_src.draws_infiltre,
        draws_mini_tuile=m_src.draws_mini_tuile,
        draws_machine=m_src.draws_machine,
        anaconda_captive_turns=m_src.anaconda_captive_turns,
        machine_fates=fates,
        palet_ledger=ledger,
        wave_tile_collisions=(
            m_src.wave_tile_collisions[0],
            m_src.wave_tile_collisions[1],
        ),
        wave_evicted_pawns=(
            m_src.wave_evicted_pawns[0],
            m_src.wave_evicted_pawns[1],
        ),
        wave_tambour_evictions=(
            m_src.wave_tambour_evictions[0],
            m_src.wave_tambour_evictions[1],
        ),
        orphan_build_pawns=m_src.orphan_build_pawns,
        w2_revision_rounds=m_src.w2_revision_rounds,
        w2_revised_moves=m_src.w2_revised_moves,
        automatic_roots=m_src.automatic_roots,
        preplanned_moves=m_src.preplanned_moves,
        fallback_moves=m_src.fallback_moves,
        early_dice=m_src.early_dice,
        accalmie_counts=(
            int(ac.get("PASSER", 0)),
            int(ac.get("ENRACINER", 0)),
            int(ac.get("INFILTRER", 0)),
            int(ac.get("TENDRE_PIEGE", 0)),
        ),
        clauses=clauses_t,
        is_triomphe=is_tri,
        strict_trees_saved_pct=strict_pct,
        t7_score_pct=100.0 * res_t7.ratio_score,
        official_turns=off_turns,
        bga_pauses_per_turn=float(m_src.bga_pauses) / float(off_turns),
        phys_ops_per_turn=float(m_src.phys_ops) / float(off_turns),
        tambour_used_count=tamb_used,
        turn_snapshots=tuple(m_src.turn_snapshots),
        official_exhausted_sanctuaries=m_src.exhausted_sanctuaries,
        t7_exhausted_sanctuaries=m_t7.exhausted_sanctuaries,
        scenario_seed=scenario_seed,
        bot_seed=bot_seed,
        tile_rooted_reason=tuple(sorted(m_src.tile_rooted_reason.items())),
        t7_projection=t7_proj,
        bga_assaut_invalid_pauses=m_src.bga_assaut_invalid_pauses,
    )


def simulate_game_sample(
    circle: CircleSpec,
    difficulty: str,
    agent_factory: Callable[[int], Agent],
    *,
    scenario_seed: int,
    bot_seed: int,
    rep_idx: int = 0,
    neutralized_tiles: frozenset[str] = frozenset(),
    continue_after_triomphe: bool = True,
    no_defenders_mode: bool = False,
    open_paravents_bound: bool = False,
    start_bulldozer_override: int | None = None,
    start_abatteuse_override: int | None = None,
    wave2_confirm_pass: bool = True,
    forbid_infiltrer: bool = False,
    undifferentiated_machines_probe: bool = False,
    disable_triomphe: bool = False,
    build_wave2_only: bool = True,
    build_end_of_turn: bool = True,
    preplan_wave2: bool = False,
    early_oiseaux_die: bool = False,
    oiseaux_prechoix_vague2: bool = True,
) -> GameSample:
    """Exécute une partie complète et retourne son GameSample compact."""
    cfg = GameConfig(
        peuples=circle.peuples,
        difficulty=difficulty,
        neutralized_tiles=neutralized_tiles,
        continue_after_triomphe=continue_after_triomphe,
        no_defenders_mode=no_defenders_mode,
        open_paravents_bound=open_paravents_bound,
        start_bulldozer_override=start_bulldozer_override,
        start_abatteuse_override=start_abatteuse_override,
        wave2_confirm_pass=wave2_confirm_pass,
        forbid_infiltrer=forbid_infiltrer,
        undifferentiated_machines_probe=undifferentiated_machines_probe,
        disable_triomphe=disable_triomphe,
        build_wave2_only=build_wave2_only,
        build_end_of_turn=build_end_of_turn,
        preplan_wave2=preplan_wave2,
        early_oiseaux_die=early_oiseaux_die,
        oiseaux_prechoix_vague2=oiseaux_prechoix_vague2,
    )
    st = GameState(cfg)
    sc = GameScenario.generate(scenario_seed)
    ag = agent_factory(bot_seed)
    _engine_play_game(st, sc, ag, check_invariants=False)
    return extract_game_sample(
        st, circle.circle_id, rep_idx, scenario_seed=scenario_seed, bot_seed=bot_seed
    )


def stratified_cluster_stats(
    samples: Sequence[GameSample],
    value_fn: Callable[[GameSample], float],
    *,
    by_keys: Callable[[GameSample], tuple[Any, ...]],
) -> Estimate:
    """Poids égaux par strate puis par cercle dans la strate."""
    strata: dict[tuple[Any, ...], dict[int, list[float]]] = {}
    for smp in samples:
        strata.setdefault(by_keys(smp), {}).setdefault(smp.circle_id, []).append(value_fn(smp))
    return stratified_estimate([list(group.values()) for group in strata.values()])


def sample_weights(
    samples: Sequence[GameSample], stratify_by_difficulty: bool = True
) -> list[float]:
    """Poids normalisés dans l'ordre des parties."""
    keys = [(s.n_players, s.difficulty if stratify_by_difficulty else "") for s in samples]
    cells: dict[tuple[int, str], dict[int, int]] = {}
    for s, key in zip(samples, keys, strict=True):
        group = cells.setdefault(key, {})
        group[s.circle_id] = group.get(s.circle_id, 0) + 1
    return [
        1.0 / (len(cells) * len(cells[key]) * cells[key][s.circle_id])
        for s, key in zip(samples, keys, strict=True)
    ]


def success_curve_for_samples(
    samples: Sequence[GameSample], *, stratify_by_difficulty: bool = True
) -> dict[str, dict[str, float]]:
    """Utilise les mêmes poids que le bilan de réussite."""
    pairs = list(zip(samples, sample_weights(samples, stratify_by_difficulty), strict=True))
    rule: dict[str, float] = {}
    strict: dict[str, float] = {}
    if samples:
        for x in SUCCESS_THRESHOLDS:
            rule[str(x)] = _r4(100 * math.fsum(w for s, w in pairs if s.is_triomphe or s.t7_score_pct >= x))
            strict[str(x)] = _r4(100 * math.fsum(w for s, w in pairs if s.strict_trees_saved_pct >= x))
    return {"rule_triomphe_or_x_pct": rule, "strict_trees_saved_x_pct": strict}


def aggregate_double_horizon_block(
    samples: Sequence[GameSample],
    *,
    stratify_by_difficulty: bool = True,
) -> dict[str, Any]:
    """Agrège un ensemble de GameSample Double Horizon (S3-A)."""
    n = len(samples)
    if n == 0:
        return {"n_games": 0}
    key_fn: Callable[[GameSample], tuple[Any, ...]] = (
        (lambda s: (s.n_players, s.difficulty))
        if stratify_by_difficulty
        else (lambda s: (s.n_players,))
    )
    t7_stats = stratified_cluster_stats(samples, lambda s: s.t7_score_pct, by_keys=key_fn)
    tri_stats = stratified_cluster_stats(
        samples, lambda s: 100.0 if s.is_triomphe else 0.0, by_keys=key_fn
    )
    strict65_stats = stratified_cluster_stats(
        samples,
        lambda s: 100.0 if s.strict_trees_saved_pct >= 65.0 else 0.0,
        by_keys=key_fn,
    )

    weighted = list(zip(samples, sample_weights(samples, stratify_by_difficulty), strict=True))

    def avg(fn: Callable[[GameSample], float]) -> float:
        return _r4(math.fsum(w * fn(s) for s, w in weighted))

    def rates(turn: int | None = None) -> dict[str, float]:
        return {
            key: avg(lambda s, outcome=outcome: 100.0 * (
                s.official_outcome == outcome and (turn is None or s.official_tour_fin == turn)
            ))
            for key, outcome in (
                ("EVEIL", OUTCOME_TRIOMPHE_EVEIL),
                ("SOMMEIL", OUTCOME_TRIOMPHE_SOMMEIL),
                ("DOUBLE", OUTCOME_TRIOMPHE_DOUBLE),
            )
        }

    t7_scores = [s.t7_score_pct for s in samples]
    bga_by_n: dict[str, float] = {}
    bga_6j: list[float] = []
    for n_p in (3, 4, 5, 6):
        sub = [s.bga_pauses_per_turn for s in samples if s.n_players == n_p]
        if sub:
            group = [(s, w) for s, w in weighted if s.n_players == n_p]
            bga_by_n[str(n_p)] = _r4(
                math.fsum(w * s.bga_pauses_per_turn for s, w in group) / math.fsum(w for _, w in group)
            )
            if n_p == 6:
                bga_6j = sub
    bga_steps = [
        avg(lambda s, i=i: s.bga_pauses_by_step[i] / s.official_turns)
        for i in range(5)
    ]

    tri_samples = [
        s
        for s in samples
        if s.is_triomphe and s.potential_repousse_score_at_triomphe is not None
    ]
    if tri_samples:
        nt = float(len(tri_samples))
        raw_tri_pcts = [
            100.0 * float(s.official_arbres_debout) / float(s.total_palets)
            for s in tri_samples
        ]
        rep_tri_pcts = [
            100.0
            * float(s.potential_repousse_score_at_triomphe or 0)
            / float(s.total_palets)
            for s in tri_samples
        ]
        cont_t7_score_pcts = [s.t7_score_pct for s in tri_samples]
        cont_t7_raw_pcts = [
            100.0 * float(s.t7_arbres_debout) / float(s.total_palets)
            for s in tri_samples
        ]
        m_raw_tri = sum(raw_tri_pcts) / nt
        m_rep_tri = sum(rep_tri_pcts) / nt
        m_t7_sc = sum(cont_t7_score_pcts) / nt
        m_t7_raw = sum(cont_t7_raw_pcts) / nt
        dividend: dict[str, Any] = {
            "n_triomphes": len(tri_samples),
            "mean_raw_trees_at_triomphe_pct": _r4(m_raw_tri),
            "mean_repousse_adj_at_triomphe_pct": _r4(m_rep_tri),
            "mean_continued_t7_score_pct": _r4(m_t7_sc),
            "mean_continued_t7_raw_trees_pct": _r4(m_t7_raw),
            "dividend_repousse_vs_t7_score_pt": _r4(m_rep_tri - m_t7_sc),
            "dividend_raw_vs_t7_raw_pt": _r4(m_raw_tri - m_t7_raw),
            "dividend_raw_vs_t7_score_pt": _r4(m_raw_tri - m_t7_sc),
            "share_triomphe_saves_trees_repousse_adj": _r4(
                100.0
                * sum(
                    1
                    for s in tri_samples
                    if (s.potential_repousse_score_at_triomphe or 0) >= s.t7_score_final
                )
                / nt
            ),
            "share_triomphe_saves_trees_raw": _r4(
                100.0
                * sum(
                    1
                    for s in tri_samples
                    if s.official_arbres_debout >= s.t7_score_final
                )
                / nt
            ),
        }
    else:
        dividend = {
            "n_triomphes": 0,
            "mean_raw_trees_at_triomphe_pct": 0.0,
            "mean_repousse_adj_at_triomphe_pct": 0.0,
            "mean_continued_t7_score_pct": 0.0,
            "mean_continued_t7_raw_trees_pct": 0.0,
            "dividend_repousse_vs_t7_score_pt": 0.0,
            "dividend_raw_vs_t7_raw_pt": 0.0,
            "dividend_raw_vs_t7_score_pt": 0.0,
            "share_triomphe_saves_trees_repousse_adj": 0.0,
            "share_triomphe_saves_trees_raw": 0.0,
        }

    triomphe_by_turn_pct: dict[str, dict[str, float]] = {}
    for t in range(1, 7):
        row = rates(t)
        row["TOTAL"] = avg(lambda s, t=t: 100.0 * (s.is_triomphe and s.official_tour_fin == t))
        triomphe_by_turn_pct[f"T{t}"] = row

    return {
        "n_games": n,
        "n_circles": len({s.circle_id for s in samples}),
        "n_strata": len({key_fn(s) for s in samples}),
        "triomphe_rate_pct": _round_ci(*tri_stats),
        "triomphe_by_way_pct": rates(),
        "triomphe_by_turn_pct": triomphe_by_turn_pct,
        "mean_exhausted_sanctuaries_per_game": avg(lambda s: s.official_exhausted_sanctuaries),
        "mean_exhausted_sanctuaries_t7_per_game": avg(lambda s: s.t7_exhausted_sanctuaries),
        "mean_official_tour_fin": avg(lambda s: s.official_tour_fin),
        "t7_score_pct": _round_ci(*t7_stats),
        "t7_cvar20_pct": _r4(cvar20(t7_scores)),
        "t7_p50_pct": _r4(percentile(t7_scores, 50.0)),
        "strict_trees_saved_65_pct": _round_ci(*strict65_stats),
        "bga_pauses_per_turn": avg(lambda s: s.bga_pauses_per_turn),
        "bga_pauses_per_turn_by_n": bga_by_n,
        "bga_pauses_per_turn_p95_6j": _r4(percentile(bga_6j, 95.0)) if bga_6j else 0.0,
        "bga_pauses_per_turn_by_step": bga_steps,
        "bga_assaut_pauses_total": sum(s.bga_assaut_pauses for s in samples),
        "bga_assaut_invalid_pauses_total": sum(
            s.bga_assaut_invalid_pauses for s in samples
        ),
        "phys_ops_per_turn": avg(lambda s: s.phys_ops_per_turn),
        "dividend_triomphe_vs_t7": dividend,
        "success_curve": success_curve_for_samples(samples, stratify_by_difficulty=stratify_by_difficulty),
    }


def aggregate_peuple_equity(
    samples: Sequence[GameSample],
) -> dict[str, Any]:
    """Équité par Peuple : score collectif marginal (3-5J) + survie personnelle du rayon."""
    by_peuple: dict[str, Any] = {}
    for peup in UNIVERSAL_ORDER:
        marg_by_n: dict[str, float] = {}
        marg_vals: list[float] = []
        for n_p in (3, 4, 5):
            with_p = [
                s.t7_score_pct
                for s in samples
                if s.n_players == n_p and peup in s.peuples
            ]
            without_p = [
                s.t7_score_pct
                for s in samples
                if s.n_players == n_p and peup not in s.peuples
            ]
            if with_p and without_p:
                diff_m = (sum(with_p) / float(len(with_p))) - (
                    sum(without_p) / float(len(without_p))
                )
                marg_by_n[str(n_p)] = _r4(diff_m)
                marg_vals.append(diff_m)
        surv_pcts: list[float] = []
        zero_cnt = 0
        le1_cnt = 0
        razed_cnt = 0
        for s in samples:
            if peup in s.peuples:
                seat = s.peuples.index(peup)
                tr = s.ray_trees_t7[seat]
                surv_pcts.append(100.0 * float(tr) / 11.0)
                if tr == 0:
                    zero_cnt += 1
                if tr <= 1:
                    le1_cnt += 1
                if s.ray_razed_t7[seat]:
                    razed_cnt += 1
        ns = float(len(surv_pcts)) if surv_pcts else 1.0
        by_peuple[peup] = {
            "marginal_team_score_pt": _r4(
                sum(marg_vals) / float(len(marg_vals)) if marg_vals else 0.0
            ),
            "marginal_by_n_pt": marg_by_n,
            "n_ray_appearances": len(surv_pcts),
            "personal_survival_pct": _r4(sum(surv_pcts) / ns) if surv_pcts else 0.0,
            "zero_tree_ray_pct": _r4(100.0 * zero_cnt / ns) if surv_pcts else 0.0,
            "le_one_tree_ray_pct": _r4(100.0 * le1_cnt / ns) if surv_pcts else 0.0,
            "razed_ray_pct": _r4(100.0 * razed_cnt / ns) if surv_pcts else 0.0,
        }
    return by_peuple


def aggregate_equity_by_strata_and_peuples(
    samples: Sequence[GameSample],
    *,
    b4_samples: Sequence[GameSample] = (),
) -> dict[str, Any]:
    """Double équité S3-B : par strate (N, diff) et par Peuple (B3 + B4)."""
    by_diff: dict[str, Any] = {}
    for diff in DIFFICULTIES:
        sub = [s for s in samples if s.difficulty == diff]
        if sub:
            by_diff[diff] = aggregate_double_horizon_block(
                sub, stratify_by_difficulty=False
            )

    by_n: dict[str, Any] = {}
    for n_p in (3, 4, 5, 6):
        sub = [s for s in samples if s.n_players == n_p]
        if sub:
            by_n[str(n_p)] = {
                "n_games": len(sub),
                "t7_score_pct": _r4(sum(s.t7_score_pct for s in sub) / float(len(sub))),
                "triomphe_rate_pct": _r4(
                    100.0 * sum(1 for s in sub if s.is_triomphe) / float(len(sub))
                ),
                "strict_65_pct": _r4(
                    100.0
                    * sum(1 for s in sub if s.strict_trees_saved_pct >= 65.0)
                    / float(len(sub))
                ),
                "bga_pauses_per_turn": _r4(
                    sum(s.bga_pauses_per_turn for s in sub) / float(len(sub))
                ),
            }

    return {
        "by_difficulty": by_diff,
        "by_n_players": by_n,
        "by_peuple": aggregate_peuple_equity(samples),
        "B4_EXPERT_by_peuple": aggregate_peuple_equity(b4_samples),
    }


def aggregate_funnel_and_ledger(samples: Sequence[GameSample]) -> dict[str, Any]:
    """Agrège l'entonnoir exact Step 1, les 10 issues Machine, le grand livre et #02/#08."""
    n = len(samples)
    if n == 0:
        return {"n_games": 0}
    inv = 1.0 / float(n)
    fate_names = (
        "rayon_rase",
        "etouffe_toucan",
        "captif_anaconda",
        "etouffe_engagement",
        "etouffe_reve",
        "alteree",
        "piegee",
        "parade",
        "percee_ordinaire",
        "percee_coupe_rase",
    )
    fate_sums = [sum(s.machine_fates[i] for s in samples) for i in range(len(fate_names))]
    tot_dm = sum(s.draws_machine for s in samples)
    tot_fates = sum(fate_sums)
    fate_pct = {
        nm: _r4(100.0 * float(val) / float(tot_dm)) if tot_dm > 0 else 0.0
        for nm, val in zip(fate_names, fate_sums, strict=True)
    }

    led_names = (
        "arbres_couches_en_souches",
        "souches_retirees_ordinaire",
        "arbres_retires_ordinaire",
        "arbres_retires_coupe_rase",
        "souches_retirees_coupe_rase",
    )
    led_sums = [sum(s.palet_ledger[i] for s in samples) for i in range(5)]
    tot_pal_ret = sum(s.t7_palets_retires for s in samples)
    tot_led_ret = sum(led_sums[1:])

    bag_yield: dict[str, Any] = {}
    for tid in ("#02", "#08"):
        entries = sum(dict(s.tile_bag_entries).get(tid, 0) for s in samples)
        acts = sum(dict(s.tile_activations).get(tid, 0) for s in samples)
        bag_yield[tid] = {
            "bag_entries_per_game": _r4(entries * inv),
            "activations_per_game": _r4(acts * inv),
            "yield_ratio": _r4(float(acts) / float(entries)) if entries > 0 else 0.0,
        }

    clause_totals: dict[str, float] = {}
    for k in KEY_CLAUSES:
        val = sum(dict(s.clauses).get(k, 0) for s in samples)
        clause_totals[k] = _r4(val * inv)

    return {
        "n_games": n,
        "draws_per_game": {
            "patron": _r4(sum(s.draws_patron for s in samples) * inv),
            "infiltre": _r4(sum(s.draws_infiltre for s in samples) * inv),
            "mini_tuile": _r4(sum(s.draws_mini_tuile for s in samples) * inv),
            "machine": _r4(tot_dm * inv),
            "anaconda_captive_turns": _r4(
                sum(s.anaconda_captive_turns for s in samples) * inv
            ),
        },
        "machine_fates_per_game": {
            nm: _r4(val * inv) for nm, val in zip(fate_names, fate_sums, strict=True)
        },
        "machine_fates_share_pct": fate_pct,
        "conservation_check_machines_ok": (tot_fates == tot_dm),
        "palet_ledger_per_game": {
            nm: _r4(val * inv) for nm, val in zip(led_names, led_sums, strict=True)
        },
        "conservation_check_palets_ok": (tot_led_ret == tot_pal_ret),
        "mini_tile_bag_yield": bag_yield,
        "clause_rates_per_game": clause_totals,
    }


TURN_SNAPSHOT_FIELDS: tuple[tuple[int, str, bool], ...] = (
    (1, "arbres_debout_pct", False),
    (2, "potential_repousse_score_pct", False),
    (3, "souches_total", False),
    (4, "empty_parcels_total", False),
    (5, "min_trees_any_ray", False),
    (6, "all_rays_ge1_tree_pct", True),
    (7, "all_rays_ge3_trees_pct", True),
    (8, "mean_abatteuse_pos", False),
    (9, "mean_bulldozer_pos", False),
    (10, "machines_at_p4_p5", False),
    (11, "no_machine_at_p5_pct", True),
    (12, "no_machine_at_p4_p5_pct", True),
    (13, "altered_machines_count", False),
    (14, "anneaux_on_board", False),
    (15, "percees_this_turn", False),
    (16, "zero_percee_table_pct", True),
    (17, "zero_percee_animal_rays_pct", True),
    (18, "zero_percee_onirique_rays_pct", True),
    (19, "patron_present_unbreached_pct", True),
    (20, "patron_and_neighbors_unbreached_pct", True),
    (21, "pieges_in_forest", False),
    (22, "insectes_in_forest", False),
    (23, "defs_standing_before_5a", False),
    (24, "bag_size_end_5a", False),
    (25, "infiltres_in_bag_end_5a", False),
    (26, "tiles_built_cum_pct", False),
    (27, "gardiens_actifs", False),
    (28, "gardiens_repousse", False),
    (29, "reves_actifs", False),
    (30, "reves_repousse", False),
    (31, "reves_progress_sum", False),
    (32, "nids_actifs", False),
    (33, "nids_repousse", False),
)


def aggregate_turn_trajectories(
    samples: Sequence[GameSample],
) -> dict[str, dict[str, float]]:
    """Agrège les photographies neutres du plateau par tour T1..T7."""
    by_turn: dict[int, list[tuple[float, ...]]] = {t: [] for t in range(1, 8)}
    for s in samples:
        for snap in s.turn_snapshots:
            if len(snap) == 34:
                t_i = round(snap[0])
                if 1 <= t_i <= 7:
                    by_turn[t_i].append(snap)
    out: dict[str, dict[str, float]] = {}
    for t_i in range(1, 8):
        snaps = by_turn[t_i]
        if not snaps:
            out[f"T{t_i}"] = {}
            continue
        inv = 1.0 / float(len(snaps))
        out[f"T{t_i}"] = {
            name: round(
                (100.0 if is_bin else 1.0) * sum(sn[idx] for sn in snaps) * inv,
                2,
            )
            for idx, name, is_bin in TURN_SNAPSHOT_FIELDS
        }
    return out


def _complete_from_etape(
    st: GameState,
    sc: GameScenario,
    ag: Agent,
    *,
    skip_4a: bool = False,
) -> None:
    init_turn_cursor(st, "STEP4B_INIT" if skip_4a else "STEP4A_INIT")
    play_from_cursor(st, ag, sc)


def _strip_one_parade(st: GameState) -> bool:
    """Retourne les défenseurs/insectes/duel de la première parcelle menacée sur le point d'être parée."""
    cfg = st.config
    for col in range(1, TRACK_LEN + 1):
        tac = st.tactic_at(col)
        for ms in cfg.universal_seats:
            ray = st.rayons[ms]
            if ray.est_rase:
                continue
            for mt in MACHINE_TYPES:
                mach = ray.machine(mt)
                if mach.track_col != col or mach.anneaux >= 1:
                    continue
                pos = mach.pos
                for _ in range(max(0, tac.avance)):
                    nxt = next(
                        (
                            r
                            for r in range(pos + 1, 6)
                            if ray.parcel(r).est_boisee_non_couverte
                        ),
                        None,
                    )
                    if nxt is None:
                        break
                    pos = nxt
                p = ray.parcel(pos)
                if p.piege:
                    continue
                seuil = max(1, p.chiffre_grave + tac.mod_seuil)
                b_g = 0
                if st.is_tile_power_active_on_ray("#21", ms):
                    ts21 = st.tiles["#21"]
                    b_g = len(ts21.occupants) + (1 if ts21.tambour else 0)
                cur_def = len(p.defenseurs) + p.insectes + (1 if p.duel else 0) + b_g
                if cur_def >= seuil and (p.defenseurs or p.insectes > 0 or p.duel):
                    for owner in p.defenseurs:
                        _return_pawn_from_loc(st, owner, ("FORET", ms, pos))
                    p.defenseurs.clear()
                    if p.duel:
                        p.duel = False
                        st.duel_en_reserve = True
                    if p.insectes > 0:
                        st.reserve_insectes += p.insectes
                        p.insectes = 0
                    return True
    return False


def _strip_one_alteration(st: GameState) -> bool:
    for ms in st.config.universal_seats:
        ray = st.rayons[ms]
        for mt in MACHINE_TYPES:
            mach = ray.machine(mt)
            if mach.track_col > 0 and mach.anneaux >= 1:
                mach.anneaux -= 1
                st.reserve_anneaux += 1
                return True
    return False


def _strip_one_piege(st: GameState) -> bool:
    cfg = st.config
    for col in range(1, TRACK_LEN + 1):
        tac = st.tactic_at(col)
        for ms in cfg.universal_seats:
            ray = st.rayons[ms]
            if ray.est_rase:
                continue
            for mt in MACHINE_TYPES:
                mach = ray.machine(mt)
                if mach.track_col != col or mach.anneaux >= 1:
                    continue
                pos = mach.pos
                for _ in range(max(0, tac.avance)):
                    nxt = next(
                        (
                            r
                            for r in range(pos + 1, 6)
                            if ray.parcel(r).est_boisee_non_couverte
                        ),
                        None,
                    )
                    if nxt is None:
                        break
                    pos = nxt
                p = ray.parcel(pos)
                if p.piege:
                    p.piege = False
                    st.reserve_pieges += 1
                    return True
    return False


def _strip_one_reve_watch(st: GameState) -> bool:
    """Retire 1 occupant ou le Tambour d'un Rêve actif armé pour l'Oubli."""
    cfg = st.config
    zone_max = max_col_oubli_reve(cfg)
    for col in range(1, TRACK_LEN + 1):
        if cfg.oubli_case_entiere and col > zone_max:
            continue
        r_tid = st.reve_at(col)
        if r_tid is None:
            continue
        ts = st.tiles[r_tid]
        if cfg.tambour_appel:
            if len(ts.occupants) != 2:
                continue
        else:
            occ = len(ts.occupants) + (1 if ts.tambour else 0)
            if occ < 2:
                continue
        if cfg.oubli_case_entiere:
            has_target = any(
                st.machine_of(ms, mt).track_col == col
                for ms in cfg.universal_seats
                for mt in MACHINE_TYPES
            )
        else:
            f0, f1 = cfg.tile_frontier_seats(r_tid)
            has_target = any(
                st.machine_of(ms, mt).track_col >= col
                for ms in (f0, f1)
                for mt in MACHINE_TYPES
            )
        if not has_target:
            continue
        if not cfg.tambour_appel and ts.tambour:
            ts.tambour = False
            st.tambour_en_reserve = True
            return True
        if ts.occupants:
            owner = ts.occupants.pop()
            _return_pawn_from_loc(st, owner, ("TUILE", r_tid))
            return True
    return False


def run_counterfactual_credit_probe(
    circles: Sequence[CircleSpec],
    *,
    difficulties: Sequence[str],
    agent_kind: str = "B3_ATTENTIF",
    base_seed: int = 310000,
    max_events_per_family: int = 8,
    disable_triomphe: bool = False,
) -> dict[str, Any]:
    """Mesure le gain net contrefactuel réel en arbres finaux et Triomphes des 4 familles."""
    families = ("PARADE", "ALTERATION", "PIEGE", "ETOUFFEMENT")
    tree_gains: dict[str, list[float]] = {f: [] for f in families}
    tri_gains: dict[str, list[float]] = {f: [] for f in families}

    idx = 0
    for circle in circles:
        for diff in difficulties:
            if all(len(tree_gains[f]) >= max_events_per_family for f in families):
                break
            sc = GameScenario.generate(base_seed + idx * 17)
            bot_seed = base_seed + idx * 31
            cfg = GameConfig(
                peuples=circle.peuples,
                difficulty=diff,
                continue_after_triomphe=True,
                disable_triomphe=disable_triomphe,
            )
            st = GameState(cfg)
            ag = make_agent(agent_kind, bot_seed=bot_seed)
            idx += 1

            while st.result is None:
                if all(len(tree_gains[f]) >= max_events_per_family for f in families):
                    break
                init_turn_cursor(st, "TURN_START")
                play_from_cursor(st, ag, sc, stop_at_stage="STEP4A_INIT")

                # Capturer les machines sur la piste avant 4.A pour tester ETOUFFEMENT
                pre_4a_on_track = [
                    (ms, mt, st.machine_of(ms, mt).track_col)
                    for ms in cfg.universal_seats
                    for mt in MACHINE_TYPES
                    if st.machine_of(ms, mt).track_col > 0
                ]
                etouffe_4a_before = st.metrics.m_fate_etouffe_engagement
                play_from_cursor(st, ag, sc, stop_at_stage="STEP4B_INIT")
                etouffe_4a_after = st.metrics.m_fate_etouffe_engagement

                # Capturer l'état juste avant 4.B pour tester PARADE / ALTERATION / PIEGE / ETOUFFEMENT (4.A et Rêve 4.B)
                st_pre_4b = st.clone()
                etouffe_reve_before = st.metrics.m_fate_etouffe_reve
                play_from_cursor(st, ag, sc, stop_at_stage="STEP5A_INIT")
                etouffe_reve_after = st.metrics.m_fate_etouffe_reve

                play_from_cursor(st, ag, sc, stop_after_turn=True)

                # Déterminer quelles familles peuvent être testées sur ce tour
                need_etouffe_4a = (
                    len(tree_gains["ETOUFFEMENT"]) < max_events_per_family
                    and etouffe_4a_after > etouffe_4a_before
                )
                need_etouffe_reve = (
                    len(tree_gains["ETOUFFEMENT"]) < max_events_per_family
                    and not need_etouffe_4a
                    and etouffe_reve_after > etouffe_reve_before
                )
                cf_candidates: list[tuple[str, Callable[[GameState], bool]]] = []
                for fam, fn in (
                    ("PARADE", _strip_one_parade),
                    ("ALTERATION", _strip_one_alteration),
                    ("PIEGE", _strip_one_piege),
                ):
                    if len(tree_gains[fam]) < max_events_per_family:
                        cf_candidates.append((fam, fn))

                if need_etouffe_4a or need_etouffe_reve or cf_candidates:
                    # Calculer le score nominal de fin de partie sur un clone sans écraser `st`
                    st_nom_end = st.clone()
                    if st_nom_end.result is None:
                        ag_nom_rest = make_agent(
                            agent_kind, bot_seed=bot_seed + 9000 + st.tour * 13
                        )
                        _engine_play_game(st_nom_end, sc, ag_nom_rest, check_invariants=False)
                    if st_nom_end.result is not None:
                        nom_trees = float(st_nom_end.result.score_final)
                        nom_tri = 1.0 if st_nom_end.triomphe_snapshot is not None else 0.0
                        cont_seed = bot_seed + 9000 + st.tour * 13

                        if need_etouffe_4a:
                            st_cf_e = st_pre_4b.clone()
                            restored = False
                            for ms_e, mt_e, col_e in pre_4a_on_track:
                                mach_e = st_cf_e.machine_of(ms_e, mt_e)
                                if mach_e.track_col == 0 and not mach_e.captive_anaconda:
                                    bp_e = machine_piece(mach_e.peuple, mt_e)
                                    if bp_e in st_cf_e.bag:
                                        st_cf_e.bag.remove(bp_e)
                                        mach_e.track_col = col_e
                                        restored = True
                                        break
                            if restored:
                                ag_cf_e = make_agent(agent_kind, bot_seed=cont_seed)
                                _complete_from_etape(st_cf_e, sc, ag_cf_e, skip_4a=True)
                                if st_cf_e.result is not None:
                                    tree_gains["ETOUFFEMENT"].append(
                                        nom_trees - float(st_cf_e.result.score_final)
                                    )
                                    tri_gains["ETOUFFEMENT"].append(
                                        nom_tri
                                        - (
                                            1.0
                                            if st_cf_e.triomphe_snapshot is not None
                                            else 0.0
                                        )
                                    )
                        elif need_etouffe_reve:
                            st_cf_er = st_pre_4b.clone()
                            if _strip_one_reve_watch(st_cf_er):
                                ag_cf_er = make_agent(agent_kind, bot_seed=cont_seed)
                                _complete_from_etape(st_cf_er, sc, ag_cf_er, skip_4a=True)
                                if st_cf_er.result is not None:
                                    tree_gains["ETOUFFEMENT"].append(
                                        nom_trees - float(st_cf_er.result.score_final)
                                    )
                                    tri_gains["ETOUFFEMENT"].append(
                                        nom_tri
                                        - (
                                            1.0
                                            if st_cf_er.triomphe_snapshot is not None
                                            else 0.0
                                        )
                                    )

                        for fam, fn in cf_candidates:
                            if len(tree_gains[fam]) >= max_events_per_family:
                                continue
                            st_cf = st_pre_4b.clone()
                            if fn(st_cf):
                                ag_cf = make_agent(agent_kind, bot_seed=cont_seed)
                                _complete_from_etape(st_cf, sc, ag_cf, skip_4a=True)
                                if st_cf.result is not None:
                                    tree_gains[fam].append(
                                        nom_trees - float(st_cf.result.score_final)
                                    )
                                    tri_gains[fam].append(
                                        nom_tri
                                        - (
                                            1.0
                                            if st_cf.triomphe_snapshot is not None
                                            else 0.0
                                        )
                                    )

                if st.result is not None:
                    break

    out: dict[str, Any] = {}
    for fam in families:
        tg = tree_gains[fam]
        trg = tri_gains[fam]
        if tg:
            out[fam] = {
                "n_events": len(tg),
                "mean_net_trees_saved": _r4(sum(tg) / float(len(tg))),
                "mean_net_triomphe_gain_pct": _r4(100.0 * sum(trg) / float(len(trg))),
            }
        else:
            out[fam] = {
                "n_events": 0,
                "mean_net_trees_saved": 0.0,
                "mean_net_triomphe_gain_pct": 0.0,
            }
    return out


class TilePolicyOverrideAgent:
    """Wrapper hors bots/ imposant une politique contrefactuelle sur une tuile unique (S3-D)."""

    def __init__(
        self,
        inner: Agent,
        *,
        forbid_build_tile: str | None = None,
        root_asap_tile: str | None = None,
    ) -> None:
        self.inner = inner
        self.forbid_build_tile = forbid_build_tile
        self.root_asap_tile = root_asap_tile

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if self.forbid_build_tile is not None:
            to = obs.tile(self.forbid_build_tile)
            if to.status == STATUS_A_CONSTRUIRE:
                filtered = tuple(
                    a
                    for a in legal_actions
                    if not (a[0] == "TUILE" and str(a[1]) == self.forbid_build_tile)
                )
                if filtered:
                    return self.inner.choose_wave_action(obs, filtered, wave=wave)
        return self.inner.choose_wave_action(obs, legal_actions, wave=wave)

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        lock_fn = getattr(self.inner, "choose_wave2_lock", None)
        if lock_fn is None:
            return True
        if self.forbid_build_tile is not None:
            to = obs.tile(self.forbid_build_tile)
            if to.status == STATUS_A_CONSTRUIRE:
                filtered = tuple(
                    a
                    for a in legal_actions
                    if not (a[0] == "TUILE" and str(a[1]) == self.forbid_build_tile)
                )
                if filtered:
                    return bool(lock_fn(obs, chosen_action, filtered))
        return bool(lock_fn(obs, chosen_action, legal_actions))

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        return self.inner.choose_oiseaux_die(obs, piece, dice)

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        return self.inner.choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if self.forbid_build_tile is not None and context == "STEP4A2_CHEFFE":
            filtered = tuple(
                o
                for o in options
                if not (o[0] == "BATIR" and str(o[1]) == self.forbid_build_tile)
            )
            if filtered:
                return self.inner.choose_option(obs, context, tile_id, filtered)
        return self.inner.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if self.root_asap_tile is not None:
            for a in legal_actions:
                if a[0] == "ENRACINER" and str(a[1]) == self.root_asap_tile:
                    return a
        return self.inner.choose_accalmie_action(obs, legal_actions)


def _paired_n_stratified_delta(
    by_n_pairs: Mapping[int, Mapping[int, list[float]]],
) -> Estimate:
    """Normal uniquement pour les portraits, appariement avant agrégation."""
    return stratified_estimate([list(group.values()) for group in by_n_pairs.values() if group])


def aggregate_tile_portraits(
    normal_map: Mapping[tuple[int, int], GameSample],
    neutral_map: Mapping[tuple[str, int, int], GameSample],
    never_build_map: Mapping[tuple[str, int, int], GameSample],
    root_asap_map: Mapping[tuple[str, int, int], GameSample],
    *,
    b4_normal_map: Mapping[tuple[int, int], GameSample] | None = None,
    b4_neutral_map: Mapping[tuple[str, int, int], GameSample] | None = None,
) -> dict[str, dict[str, Any]]:
    """Construit le portrait multicritère des 30 tuiles avec FDR Benjamini-Hochberg & EB shrink."""
    raw_rows: dict[str, dict[str, Any]] = {}
    tids = list(ALL_TILE_IDS)
    raw_ests: list[float] = []
    raw_vars: list[float] = []
    p_vals: list[float] = []
    estimable: list[str] = []

    for tid in tids:
        d_text_t7: dict[int, dict[int, list[float]]] = {}
        d_text_s65: dict[int, dict[int, list[float]]] = {}
        d_text_tri: dict[int, dict[int, list[float]]] = {}
        d_build_t7: dict[int, dict[int, list[float]]] = {}
        d_keep_t7: dict[int, dict[int, list[float]]] = {}
        d_bga: dict[int, dict[int, list[float]]] = {}
        matched_norm: list[GameSample] = []

        for (cid, rep), s_norm in normal_map.items():
            s_neut = neutral_map.get((tid, cid, rep))
            if s_neut is None:
                continue
            matched_norm.append(s_norm)
            n_p = s_norm.n_players
            d_text_t7.setdefault(n_p, {}).setdefault(cid, []).append(
                s_norm.t7_score_pct - s_neut.t7_score_pct
            )
            d_text_s65.setdefault(n_p, {}).setdefault(cid, []).append(
                (100.0 if s_norm.strict_trees_saved_pct >= 65.0 else 0.0)
                - (100.0 if s_neut.strict_trees_saved_pct >= 65.0 else 0.0)
            )
            d_text_tri.setdefault(n_p, {}).setdefault(cid, []).append(
                (100.0 if s_norm.is_triomphe else 0.0)
                - (100.0 if s_neut.is_triomphe else 0.0)
            )
            d_bga.setdefault(n_p, {}).setdefault(cid, []).append(
                s_norm.bga_pauses_per_turn - s_neut.bga_pauses_per_turn
            )
            s_nb = never_build_map.get((tid, cid, rep))
            if s_nb is not None:
                d_build_t7.setdefault(n_p, {}).setdefault(cid, []).append(
                    s_norm.t7_score_pct - s_nb.t7_score_pct
                )
            s_ra = root_asap_map.get((tid, cid, rep))
            if s_ra is not None:
                d_keep_t7.setdefault(n_p, {}).setdefault(cid, []).append(
                    s_norm.t7_score_pct - s_ra.t7_score_pct
                )

        m_t7, se_t7, lo_t7, hi_t7, p_t7 = _paired_n_stratified_delta(d_text_t7)
        m_s65, _, _, _, _ = _paired_n_stratified_delta(d_text_s65)
        m_tri, _, _, _, _ = _paired_n_stratified_delta(d_text_tri)
        m_bld, _, _, _, _ = _paired_n_stratified_delta(d_build_t7)
        m_kp, _, _, _, _ = _paired_n_stratified_delta(d_keep_t7)
        m_bga, _, _, _, _ = _paired_n_stratified_delta(d_bga)

        if se_t7 is not None and p_t7 is not None:
            estimable.append(tid)
            raw_ests.append(m_t7)
            raw_vars.append(se_t7 * se_t7)
            p_vals.append(p_t7)

        nm = float(len(matched_norm)) if matched_norm else 1.0
        invested = sum(1 for s in matched_norm if tid in dict(s.tile_first_invest_turn))
        built_turns = [
            dict(s.tile_built_turn)[tid]
            for s in matched_norm
            if tid in dict(s.tile_built_turn)
        ]
        status = tile_measure_status(len(built_turns), len(matched_norm))
        orphan_abandoned = sum(
            1
            for s in matched_norm
            if (tid in dict(s.tile_first_invest_turn)) and (tid not in dict(s.tile_built_turn))
        )
        rooted_cnt = sum(1 for s in matched_norm if tid in dict(s.tile_rooted_turn))
        acts_tot = sum(dict(s.tile_activations).get(tid, 0) for s in matched_norm)
        bag_tot = sum(dict(s.tile_bag_entries).get(tid, 0) for s in matched_norm)

        row: dict[str, Any] = {
            "famille": CATALOG_30_TILES[tid].famille,
            "n_paired": len(matched_norm),
            "measure_status": status,
            "delta_text_vs_neutral_pt": _r4(m_t7),
            "delta_text_vs_neutral_ci95": _bounds(lo_t7, hi_t7),
            "delta_text_p_raw": p_t7,
            "delta_text_q_fdr": None,
            "delta_text_eb_pt": None,
            "delta_text_strict65_pt": _r4(m_s65),
            "delta_text_triomphe_pt": _r4(m_tri),
            "delta_build_decision_pt": _r4(m_bld) if d_build_t7 else None,
            "delta_keep_active_vs_root_asap_pt": _r4(m_kp) if d_keep_t7 else None,
            "delta_bga_pauses_per_turn": _r4(m_bga),
            "invest_rate_pct": _r4(100.0 * invested / nm) if matched_norm else 0.0,
            "built_rate_pct": _r4(100.0 * len(built_turns) / nm) if matched_norm else 0.0,
            "mean_build_turn": _r4(sum(built_turns) / float(len(built_turns))) if built_turns else 0.0,
            "orphan_abandon_rate_pct": _r4(100.0 * orphan_abandoned / float(invested)) if invested else 0.0,
            "activations_per_game": _r4(acts_tot / nm) if matched_norm else 0.0,
            "bag_entries_per_game": _r4(bag_tot / nm) if matched_norm else 0.0,
            "rooted_rate_pct": _r4(100.0 * rooted_cnt / nm) if matched_norm else 0.0,
        }

        if b4_normal_map is not None and b4_neutral_map is not None:
            b4_d: dict[int, dict[int, list[float]]] = {}
            b4_cnt = 0
            b4_built = 0
            for (cid, rep), sn4 in b4_normal_map.items():
                snt4 = b4_neutral_map.get((tid, cid, rep))
                if snt4 is None:
                    continue
                b4_cnt += 1
                if tid in dict(sn4.tile_built_turn):
                    b4_built += 1
                b4_d.setdefault(sn4.n_players, {}).setdefault(cid, []).append(
                    sn4.t7_score_pct - snt4.t7_score_pct
                )
            if b4_cnt > 0:
                b4_m, _, b4_lo, b4_hi, _ = _paired_n_stratified_delta(b4_d)
                row["b4_delta_text_vs_neutral_pt"] = _r4(b4_m)
                row["b4_delta_text_vs_neutral_ci95"] = _bounds(b4_lo, b4_hi)
                row["b4_n_paired"] = b4_cnt
                row["b4_built_rate_pct"] = _r4(100.0 * b4_built / float(b4_cnt))
                row["b4_measure_status"] = tile_measure_status(b4_built, b4_cnt)
            else:
                row["b4_delta_text_vs_neutral_pt"] = None
                row["b4_delta_text_vs_neutral_ci95"] = None
                row["b4_n_paired"] = 0
                row["b4_built_rate_pct"] = None
                row["b4_measure_status"] = MEASURE_NON_JOUEE

        raw_rows[tid] = row

    q_vals = benjamini_hochberg(p_vals)
    eb_vals = empirical_bayes_shrink(raw_ests, raw_vars, prior_mean=0.0)
    for tid, qv, ebv in zip(estimable, q_vals, eb_vals, strict=True):
        raw_rows[tid]["delta_text_q_fdr"] = qv
        raw_rows[tid]["delta_text_eb_pt"] = _r4(ebv)

    return raw_rows


def aggregate_frontier_matrices(
    normal_map: Mapping[tuple[int, int], GameSample],
    neutral_map: Mapping[tuple[str, int, int], GameSample],
    both_neutral_map: Mapping[tuple[str, str, int, int], GameSample],
) -> dict[str, dict[str, Any]]:
    """Matrices factorielles 2x2 des 15 frontières (00, 10, 01, 11)."""
    out: dict[str, dict[str, Any]] = {}
    for fdef in FRONTIER_DEFS:
        ta, tb = fdef.tile_a_to_b, fdef.tile_b_to_a
        fkey = f"{ta}_{tb}"
        d_a: dict[int, dict[int, list[float]]] = {}
        d_b: dict[int, dict[int, list[float]]] = {}
        d_both: dict[int, dict[int, list[float]]] = {}
        d_syn: dict[int, dict[int, list[float]]] = {}
        n_pairs = 0
        for (cid, rep), y11_s in normal_map.items():
            y00_s = both_neutral_map.get((ta, tb, cid, rep))
            y01_s = neutral_map.get((ta, cid, rep))
            y10_s = neutral_map.get((tb, cid, rep))
            if y00_s is None or y01_s is None or y10_s is None:
                continue
            n_pairs += 1
            n_p = y11_s.n_players
            y00 = y00_s.t7_score_pct
            y01 = y01_s.t7_score_pct
            y10 = y10_s.t7_score_pct
            y11 = y11_s.t7_score_pct
            d_a.setdefault(n_p, {}).setdefault(cid, []).append(y10 - y00)
            d_b.setdefault(n_p, {}).setdefault(cid, []).append(y01 - y00)
            d_both.setdefault(n_p, {}).setdefault(cid, []).append(y11 - y00)
            d_syn.setdefault(n_p, {}).setdefault(cid, []).append(y11 - y10 - y01 + y00)
        ma, _, _, _, _ = _paired_n_stratified_delta(d_a)
        mb, _, _, _, _ = _paired_n_stratified_delta(d_b)
        mboth, _, _, _, _ = _paired_n_stratified_delta(d_both)
        msyn, _, losyn, hisyn, psyn = _paired_n_stratified_delta(d_syn)
        out[fkey] = {
            "peuples": [fdef.peuple_a, fdef.peuple_b],
            "tiles": [ta, tb],
            "n_paired": n_pairs,
            "main_a_pt": _r4(ma),
            "main_b_pt": _r4(mb),
            "both_pt": _r4(mboth),
            "synergy_2x2_pt": _r4(msyn),
            "synergy_2x2_ci95": _bounds(losyn, hisyn),
            "synergy_p_raw": psyn,
        }
    return out
