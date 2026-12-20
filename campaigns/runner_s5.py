"""Orchestrateur S5 déterministe multi-workers (smoke / agile / full) & sondes P1..P6."""

from __future__ import annotations

import json
import multiprocessing as mp
import platform
import subprocess
import time
from collections.abc import Sequence
from dataclasses import dataclass
from dataclasses import replace as dataclass_replace
from pathlib import Path
from typing import Any

from bots import (
    HeuristicParameterizedAgent,
    make_agent,
    make_cross_play_team,
    make_leader_team,
    make_weak_link_team,
)
from campaigns.metrics_s3 import (
    GameSample,
    TilePolicyOverrideAgent,
    _r4,
    aggregate_double_horizon_block,
    aggregate_equity_by_strata_and_peuples,
    aggregate_frontier_matrices,
    aggregate_funnel_and_ledger,
    aggregate_tile_portraits,
    run_counterfactual_credit_probe,
    simulate_game_sample,
)
from campaigns.metrics_s4 import (
    aggregate_rupture_lifecycle,
    run_decision_flavor_probe,
    run_flexibility_probe,
    run_horizon_comparison_probe,
    run_silence_anatomy_probe,
)
from campaigns.stats import compute_engine_bots_sha256, cvar20
from engine.assises import (
    ALL_197_CIRCLES,
    ALL_394_STARTS,
    DIFFICULTIES,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_OISEAUX,
    PEUPLES_ONIRIQUES,
    CircleSpec,
)
from engine.catalog import ALL_TILE_IDS, FRONTIER_DEFS
from engine.core import Action, Agent
from engine.rng import BagPiece
from engine.state import GameState, ParcelObs, PlayerObservation, RayonObs

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_VERSION = "1.0-rc2-etape4-json-v1"

SCHEMA_LEGEND: dict[str, str] = {
    "t7_score_pct": "Score final au Tour 7 (arbres + conversions) en % des palets initiaux.",
    "triomphe_rate_pct": "Part (%) des parties gagnées par Triomphe anticipé (Eveil, Sommeil ou Double).",
    "strict_trees_saved_65_pct": "Part (%) >= 65% avec score potentiel Repousse au Triomphe ou score T7 sinon.",
    "dividend_repousse_vs_t7_score_pt": "Points de % gagnés par arrêt au Triomphe (avec Repousse) vs poursuite T7.",
    "t7_cvar20_pct": "Moyenne des 20% pires scores finaux T7 (en % des palets initiaux).",
    "bga_pauses_per_turn": "Nombre moyen de barrières de clic/synchronisation BGA par tour officiel.",
    "phys_ops_per_turn": "Nombre moyen de manipulations physiques par tour officiel.",
    "marginal_team_score_pt": "Écart moyen de score collectif (pt %) avec vs sans le Peuple à N in {3,4,5}.",
    "personal_survival_pct": "Arbres debout moyens restants sur le rayon propre du Peuple / 11 (en %).",
    "delta_text_vs_neutral_pt": "Écart apparié CRN (pt % T7) entre tuile normale et support neutre.",
    "delta_text_q_fdr": "q-value ajustée Benjamini-Hochberg (FDR) sur les 30 tuiles.",
    "delta_text_eb_pt": "Estimation réduite par Bayes empirique vers 0 (pt %).",
    "delta_build_decision_pt": "Écart apparié (pt % T7) normal - interdiction de bâtir la tuile.",
    "delta_keep_active_vs_root_asap_pt": "Écart apparié (pt % T7) normal - enracinement immédiat.",
    "synergy_2x2_pt": "Terme d'interaction factorielle Y_11 - Y_10 - Y_01 + Y_00 (pt % T7).",
    "mean_net_trees_saved": "Gain net contrefactuel moyen en arbres finaux attribué à l'action.",
    "CHOIX_COSMETIQUE": "Décision où spread = max(Q_full) - min(Q_full) < 0.15.",
    "TENTATION_COURTE_VUE": "Décision où myopic_regret >= 0.35 (hors choix cosmétique).",
    "EVIDENCE": "Décision où delta_12 >= 1.25 (hors cosmétique et tentation).",
    "VRAI_DILEMME": "Décision restante : écart significatif sans évidence ni piège myope.",
    "silent_shift_w1_pct": "Part (%) des choix muets Vague 1 modifiés quand la tuile devient neutre.",
    "orphan_build_pawns": "Pions moyens restés bloqués (1/2) sur des tuiles A_CONSTRUIRE après l'Étape 3.",
}


class _BlindWave2Agent:
    """Sonde P3a : masque les poses alliées (autres sièges) en Vague 2."""

    def __init__(self, inner: Agent) -> None:
        self.inner = inner

    @staticmethod
    def _mask_ally_w1_poses(obs: PlayerObservation) -> PlayerObservation:
        me = obs.observer_seat
        new_rayons: list[RayonObs] = []
        for r in obs.rayons:
            new_parcelles: list[ParcelObs] = []
            for p in r.parcelles:
                kept_defs = tuple(d for d in p.defenseurs if d == me)
                new_parcelles.append(dataclass_replace(p, defenseurs=kept_defs))
            new_rayons.append(dataclass_replace(r, parcelles=tuple(new_parcelles)))
        new_tiles = tuple(
            dataclass_replace(
                t,
                occupants=tuple(o for o in t.occupants if o == me),
                lent_mini_loc=(
                    t.lent_mini_loc
                    if t.lent_mini_to_seat == me
                    else None
                ),
                free_places=(
                    0
                    if t.free_places == 0
                    else min(
                        2,
                        t.free_places
                        + len(t.occupants)
                        - sum(1 for o in t.occupants if o == me),
                    )
                ),
            )
            for t in obs.tiles
        )
        return dataclass_replace(
            obs,
            rayons=tuple(new_rayons),
            tiles=new_tiles,
            tentative_wave2=(),
            wave2_locked_seats=(),
        )

    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        if wave == 2:
            return self.inner.choose_wave_action(
                self._mask_ally_w1_poses(obs), legal_actions, wave=wave
            )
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
        return bool(lock_fn(self._mask_ally_w1_poses(obs), chosen_action, legal_actions))

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]
    ) -> int:
        return self.inner.choose_oiseaux_die(
            self._mask_ally_w1_poses(obs), piece, dice
        )

    def choose_order(
        self, obs: PlayerObservation, context: str, items: tuple[str, ...]
    ) -> tuple[str, ...]:
        return self.inner.choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        return self.inner.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        return self.inner.choose_accalmie_action(obs, legal_actions)


class _ForbidTambourAgent:
    """Sonde P5 : interdit l'usage du Tambour lors des poses sur les Rêves."""

    def __init__(self, inner: Agent) -> None:
        self.inner = inner

    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        filtered = tuple(
            a for a in legal_actions if not (a[0] == "TUILE" and bool(a[2]))
        )
        return self.inner.choose_wave_action(
            obs, filtered if filtered else legal_actions, wave=wave
        )

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        lock_fn = getattr(self.inner, "choose_wave2_lock", None)
        if lock_fn is None:
            return True
        return bool(lock_fn(obs, chosen_action, legal_actions))

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]
    ) -> int:
        return self.inner.choose_oiseaux_die(obs, piece, dice)

    def choose_order(
        self, obs: PlayerObservation, context: str, items: tuple[str, ...]
    ) -> tuple[str, ...]:
        return self.inner.choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        return self.inner.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        return self.inner.choose_accalmie_action(obs, legal_actions)


@dataclass(frozen=True, slots=True)
class ModeConfig:
    mode: str
    b3_reps: int
    b4_starts: int
    b4_reps: int
    ladder_circles: int
    tile_b3_reps: int
    tile_b4_circles: int
    tile_b4_reps: int
    frontier_reps: int
    probe_circles: int
    cf_events_per_fam: int
    flavor_circles: int
    horizon_circles: int
    flex_events: int
    silence_circles: int
    all_197_for_tiles: bool


def get_mode_config(mode: str) -> ModeConfig:
    if mode == "smoke":
        return ModeConfig(
            mode="smoke",
            b3_reps=1,
            b4_starts=2,
            b4_reps=1,
            ladder_circles=2,
            tile_b3_reps=1,
            tile_b4_circles=1,
            tile_b4_reps=1,
            frontier_reps=1,
            probe_circles=2,
            cf_events_per_fam=1,
            flavor_circles=1,
            horizon_circles=1,
            flex_events=1,
            silence_circles=1,
            all_197_for_tiles=False,
        )
    if mode == "agile":
        return ModeConfig(
            mode="agile",
            b3_reps=6,
            b4_starts=144,
            b4_reps=2,
            ladder_circles=48,
            tile_b3_reps=3,
            tile_b4_circles=16,
            tile_b4_reps=2,
            frontier_reps=2,
            probe_circles=32,
            cf_events_per_fam=12,
            flavor_circles=12,
            horizon_circles=24,
            flex_events=24,
            silence_circles=16,
            all_197_for_tiles=True,
        )
    if mode == "full":
        return ModeConfig(
            mode="full",
            b3_reps=12,
            b4_starts=394,
            b4_reps=2,
            ladder_circles=96,
            tile_b3_reps=8,
            tile_b4_circles=197,
            tile_b4_reps=2,
            frontier_reps=6,
            probe_circles=64,
            cf_events_per_fam=24,
            flavor_circles=24,
            horizon_circles=48,
            flex_events=48,
            silence_circles=32,
            all_197_for_tiles=True,
        )
    raise ValueError(f"Mode inconnu : {mode!r} (attendu: smoke, agile, full)")


def _stratified_circles(count: int) -> list[CircleSpec]:
    """Sélectionne un sous-ensemble déterministe stratifié équilibrant 3J, 4J, 5J, 6J."""
    if count >= len(ALL_197_CIRCLES):
        return list(ALL_197_CIRCLES)
    by_n: dict[int, list[CircleSpec]] = {n: [] for n in (3, 4, 5, 6)}
    for c in ALL_197_CIRCLES:
        by_n[c.n_players].append(c)
    picked: list[CircleSpec] = []
    idx = 0
    while len(picked) < count:
        added = False
        for n in (3, 4, 5, 6):
            lst = by_n[n]
            if idx < len(lst) and len(picked) < count:
                picked.append(lst[idx])
                added = True
        if not added:
            break
        idx += 1
    return picked


def _stratified_starts(count: int) -> list[tuple[CircleSpec, str]]:
    if count >= len(ALL_394_STARTS):
        return [(s.circle, s.difficulty) for s in ALL_394_STARTS]
    by_stratum: dict[tuple[int, str], list[CircleSpec]] = {}
    for s in ALL_394_STARTS:
        by_stratum.setdefault((s.circle.n_players, s.difficulty), []).append(s.circle)
    keys = sorted(by_stratum.keys())
    picked: list[tuple[CircleSpec, str]] = []
    idx = 0
    while len(picked) < count:
        added = False
        for k in keys:
            lst = by_stratum[k]
            if idx < len(lst) and len(picked) < count:
                picked.append((lst[idx], k[1]))
                added = True
        if not added:
            break
        idx += 1
    return picked


def _build_agent_for_tag(tag: str, bot_seed: int, circle: CircleSpec) -> Agent:
    if tag == "WEAK_LINK":
        return make_weak_link_team(
            circle.peuples[0], "B4_EXPERT", "B1_DEBUTANT", bot_seed=bot_seed
        )
    if tag == "LEADER":
        return make_leader_team(
            circle.peuples[0], "B4_EXPERT", "B1_DEBUTANT", bot_seed=bot_seed
        )
    if tag == "CROSS_PLAY":
        return make_cross_play_team(
            circle.peuples, "B4_EXPERT", "B3_ATTENTIF", bot_seed=bot_seed
        )
    if tag == "SMOKE_WEAK_LINK":
        return make_weak_link_team(
            circle.peuples[0], "B3_ATTENTIF", "B1_DEBUTANT", bot_seed=bot_seed
        )
    if tag == "SMOKE_LEADER":
        return make_leader_team(
            circle.peuples[0], "B3_ATTENTIF", "B1_DEBUTANT", bot_seed=bot_seed
        )
    if tag == "SMOKE_CROSS_PLAY":
        return make_cross_play_team(
            circle.peuples, "B3_ATTENTIF", "B2_FAMILIAL", bot_seed=bot_seed
        )
    if tag == "W2_BLIND_B3":
        return _BlindWave2Agent(
            HeuristicParameterizedAgent(
                bot_seed=bot_seed, horizon=5, partner_reasoning=2, tile_knowledge=1.0
            )
        )
    if tag == "W2_BLIND_B4":
        return _BlindWave2Agent(make_agent("B4_EXPERT", bot_seed=bot_seed))
    if tag == "NO_TAMBOUR_B3":
        return _ForbidTambourAgent(make_agent("B3_ATTENTIF", bot_seed=bot_seed))
    if tag == "NO_TAMBOUR_B4":
        return _ForbidTambourAgent(make_agent("B4_EXPERT", bot_seed=bot_seed))
    if tag.startswith("FORBID_BUILD:"):
        tid = tag.split(":", 1)[1]
        return TilePolicyOverrideAgent(
            make_agent("B3_ATTENTIF", bot_seed=bot_seed), forbid_build_tile=tid
        )
    if tag.startswith("ROOT_ASAP:"):
        tid = tag.split(":", 1)[1]
        return TilePolicyOverrideAgent(
            make_agent("B3_ATTENTIF", bot_seed=bot_seed), root_asap_tile=tid
        )
    return make_agent(tag, bot_seed=bot_seed)


# Descripteur de tâche immuable (100 % picklable)
# (bucket, key, circle_id, diff, rep_idx, agent_tag, sc_seed, bot_seed, flags_tuple)
TaskSpec = tuple[
    str,
    Any,
    int,
    str,
    int,
    str,
    int,
    int,
    tuple[tuple[str, ...], bool, bool, bool, int | None, bool, str, bool, bool],
]

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}


def _execute_task(task: TaskSpec) -> tuple[str, Any, GameSample]:
    (
        bucket,
        key,
        cid,
        diff,
        rep_idx,
        agent_tag,
        sc_seed,
        bot_seed,
        flags,
    ) = task
    (
        neut_t,
        cont_tri,
        no_def,
        open_p,
        ab_ovr,
        confirm_w2,
        envol_probe,
        fam_rays,
        no_inf,
    ) = flags
    undiff = False
    if agent_tag.endswith("|UNDIFF"):
        agent_tag = agent_tag[:-7]
        undiff = True
    circle = _CIRCLES_BY_ID[cid]
    smp = simulate_game_sample(
        circle,
        diff,
        lambda s: _build_agent_for_tag(agent_tag, s, circle),
        scenario_seed=sc_seed,
        bot_seed=bot_seed,
        rep_idx=rep_idx,
        neutralized_tiles=frozenset(neut_t),
        continue_after_triomphe=cont_tri,
        no_defenders_mode=no_def,
        open_paravents_bound=open_p,
        start_abatteuse_override=ab_ovr,
        wave2_confirm_pass=confirm_w2,
        oiseaux_envol_probe=envol_probe,
        triomphe_family_rays_only=fam_rays,
        forbid_infiltrer=no_inf,
        undifferentiated_machines_probe=undiff,
    )
    return (bucket, key, smp)


def _round_deep(obj: Any) -> Any:
    if isinstance(obj, float):
        return round(obj, 4)
    if isinstance(obj, dict):
        return {k: _round_deep(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round_deep(x) for x in obj]
    if isinstance(obj, tuple):
        return [_round_deep(x) for x in obj]
    return obj


def _git_head_sha() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _minimal_tile_cover_circles() -> list[CircleSpec]:
    """En mode smoke, couvre les 30 tuiles et les 15 frontières via un sous-ensemble minimal de cercles 3J."""
    covered_t: set[str] = set()
    covered_f: set[int] = set()
    picked: list[CircleSpec] = []
    frontier_by_tile: dict[str, int] = {}
    for fdef in FRONTIER_DEFS:
        frontier_by_tile[fdef.tile_a_to_b] = fdef.frontier_id
        frontier_by_tile[fdef.tile_b_to_a] = fdef.frontier_id

    pool = [c for c in ALL_197_CIRCLES if c.n_players == 3]
    remaining = list(pool)
    while remaining and (len(covered_t) < 30 or len(covered_f) < 15):
        best = max(
            remaining,
            key=lambda c: (
                len(set(c.active_tiles) - covered_t),
                len({frontier_by_tile[t] for t in c.active_tiles} - covered_f),
                -c.circle_id,
            ),
        )
        new_t = set(best.active_tiles) - covered_t
        new_f = {frontier_by_tile[t] for t in best.active_tiles} - covered_f
        if not new_t and not new_f:
            break
        picked.append(best)
        covered_t |= set(best.active_tiles)
        covered_f |= {frontier_by_tile[t] for t in best.active_tiles}
        remaining.remove(best)
    return picked


def _flags(
    neut: tuple[str, ...] = (),
    *,
    cont: bool = True,
    no_def: bool = False,
    open_p: bool = False,
    ab_ovr: int | None = None,
    confirm_w2: bool = True,
    envol_probe: str = "NONE",
    fam_rays: bool = False,
    no_inf: bool = False,
) -> tuple[tuple[str, ...], bool, bool, bool, int | None, bool, str, bool, bool]:
    return (neut, cont, no_def, open_p, ab_ovr, confirm_w2, envol_probe, fam_rays, no_inf)


def _summarize_samples_pair(samples: Sequence[GameSample]) -> dict[str, Any]:
    if not samples:
        return {"n_games": 0}
    n = float(len(samples))
    return {
        "n_games": len(samples),
        "t7_score_pct": _r4(sum(s.t7_score_pct for s in samples) / n),
        "triomphe_rate_pct": _r4(100.0 * sum(1 for s in samples if s.is_triomphe) / n),
        "strict_trees_saved_65_pct": _r4(
            100.0 * sum(1 for s in samples if s.strict_trees_saved_pct >= 65.0) / n
        ),
        "cvar20_pct": _r4(cvar20([s.t7_score_pct for s in samples])),
        "mean_bga_pauses_per_turn": _r4(sum(s.bga_pauses_per_turn for s in samples) / n),
        "mean_phys_ops_per_turn": _r4(sum(s.phys_ops_per_turn for s in samples) / n),
        "collisions_w2_per_game": _r4(sum(s.wave_tile_collisions[1] for s in samples) / n),
        "orphan_build_pawns_per_game": _r4(sum(s.orphan_build_pawns for s in samples) / n),
        "tambour_evictions_w2_per_game": _r4(
            sum(s.wave_tambour_evictions[1] for s in samples) / n
        ),
        "w2_revision_rounds_per_game": _r4(sum(s.w2_revision_rounds for s in samples) / n),
        "w2_revised_moves_per_game": _r4(sum(s.w2_revised_moves for s in samples) / n),
        "accalmie_shares_pct": {
            nm: _r4(
                100.0
                * sum(s.accalmie_counts[i] for s in samples)
                / max(1.0, float(sum(sum(s.accalmie_counts) for s in samples)))
            )
            for i, nm in enumerate(("PASSER", "ENRACINER", "INFILTRER", "TENDRE_PIEGE"))
        },
    }


def _execute_subprobe(spec: tuple[str, dict[str, Any]]) -> tuple[str, Any]:
    kind, kw = spec
    circles = [_CIRCLES_BY_ID[cid] for cid in kw["circle_ids"]]
    if kind == "CF_B3":
        return (
            kind,
            run_counterfactual_credit_probe(
                circles,
                difficulties=tuple(kw["difficulties"]),
                agent_kind="B3_ATTENTIF",
                max_events_per_family=int(kw["max_events"]),
            ),
        )
    if kind == "CF_B4":
        return (
            kind,
            run_counterfactual_credit_probe(
                circles,
                difficulties=tuple(kw["difficulties"]),
                agent_kind="B4_EXPERT",
                base_seed=320000,
                max_events_per_family=int(kw["max_events"]),
            ),
        )
    if kind == "FLAVOR":
        return (
            kind,
            run_decision_flavor_probe(
                circles,
                difficulties=tuple(kw["difficulties"]),
                n_worlds=int(kw["n_worlds"]),
                max_wave_cands=int(kw["max_wave_cands"]),
                samples_per_game_cap=int(kw["samples_per_game_cap"]),
                bga_pauses_by_tile_ref=None,
            ),
        )
    if kind == "HORIZON":
        return (
            kind,
            run_horizon_comparison_probe(
                circles,
                difficulties=tuple(kw["difficulties"]),
                fast_smoke=bool(kw.get("fast_smoke", False)),
            ),
        )
    if kind == "FLEX":
        return (
            kind,
            run_flexibility_probe(
                circles,
                difficulties=tuple(kw["difficulties"]),
                max_events=int(kw["max_events"]),
            ),
        )
    if kind == "SILENCE":
        return (
            kind,
            run_silence_anatomy_probe(
                circles,
                (),
                difficulties=tuple(kw["difficulties"]),
                fast_smoke=bool(kw.get("fast_smoke", False)),
            ),
        )
    raise ValueError(f"Sous-sonde inconnue : {kind!r}")


def _b4_circles_per_tile_stratified(count_per_tile: int) -> dict[int, set[str]]:
    """Sélectionne `count_per_tile` cercles stratifiés (équilibrés 3..6J) par tuile."""
    by_cid: dict[int, set[str]] = {}
    if count_per_tile >= 64:
        for c in ALL_197_CIRCLES:
            by_cid[c.circle_id] = set(c.active_tiles)
        return by_cid
    per_n = max(1, count_per_tile // 4)
    for tid in ALL_TILE_IDS:
        by_n: dict[int, list[CircleSpec]] = {n: [] for n in (3, 4, 5, 6)}
        for c in ALL_197_CIRCLES:
            if tid in c.active_tiles:
                by_n[c.n_players].append(c)
        picked: list[CircleSpec] = []
        for n_p in (3, 4, 5, 6):
            picked.extend(by_n[n_p][:per_n])
        if len(picked) < count_per_tile:
            rem = [c for n_p in (3, 4, 5, 6) for c in by_n[n_p][per_n:]]
            picked.extend(rem[: count_per_tile - len(picked)])
        for c in picked:
            by_cid.setdefault(c.circle_id, set()).add(tid)
    return by_cid


def run_campaign(mode: str, *, workers: int = 1, output_path: Path | None = None) -> dict[str, Any]:
    """Exécute la campagne complète S3/S4/S5 de manière 100 % déterministe quel que soit `workers`."""
    t0 = time.perf_counter()
    cfg = get_mode_config(mode)
    n_workers = max(1, int(workers))

    tasks: list[TaskSpec] = []

    # 1) Baseline Double Horizon (B3_ATTENTIF + B4_EXPERT)
    b3_starts = (
        [
            (c, DIFFICULTIES[i % len(DIFFICULTIES)])
            for i, c in enumerate(_stratified_circles(4))
        ]
        if mode == "smoke"
        else [(s.circle, s.difficulty) for s in ALL_394_STARTS]
    )
    for idx, (c, diff) in enumerate(b3_starts):
        for rep in range(cfg.b3_reps):
            sc_seed = 100000 + idx * 17 + rep * 10007
            b_seed = 200000 + idx * 29 + rep * 10009
            tasks.append(("BASE_B3", (c.circle_id, diff, rep), c.circle_id, diff, rep, "B3_ATTENTIF", sc_seed, b_seed, _flags()))

    if mode == "smoke":
        b4_starts: list[tuple[CircleSpec, str]] = [
            (ALL_197_CIRCLES[0], "NORMAL"),
        ]
    else:
        b4_starts = _stratified_starts(cfg.b4_starts)
    for idx, (c, diff) in enumerate(b4_starts):
        for rep in range(cfg.b4_reps):
            sc_seed = 150000 + idx * 19 + rep * 10037
            b_seed = 250000 + idx * 31 + rep * 10039
            tasks.append(("BASE_B4", (c.circle_id, diff, rep), c.circle_id, diff, rep, "B4_EXPERT", sc_seed, b_seed, _flags()))

    # 2) Échelle des bots & équipes mixtes
    ladder_circles = (
        [ALL_197_CIRCLES[0]]
        if mode == "smoke"
        else _stratified_circles(cfg.ladder_circles)
    )
    ladder_agents = (
        ("B0_FORET_SANS_DEFENSE", True, False),
        ("B0_UNIFORME", False, False),
        ("B1_DEBUTANT", False, False),
        ("B2_FAMILIAL", False, False),
        ("B3_ATTENTIF", False, False),
        ("B4_EXPERT", False, False),
        ("H1_PARAVENTS_OUVERTS", False, True),
        ("STYLE_REMPART", False, False),
        ("STYLE_SPRINTEUR", False, False),
        ("STYLE_SABOTEUR", False, False),
        ("STYLE_CONTROLEUR", False, False),
        ("WEAK_LINK", False, False),
        ("LEADER", False, False),
        ("CROSS_PLAY", False, False),
    )
    if mode == "smoke":
        ladder_agents = tuple(a for a in ladder_agents if a[0] != "B4_EXPERT")
    else:
        ladder_agents = (
            *ladder_agents,
            ("B5_QUASI_OPTIMAL", False, False),
            ("STYLE_JARDINIER", False, False),
            ("STYLE_ETOUFFEUR", False, False),
            ("STYLE_EGOISTE", False, False),
            ("STYLE_SACRIFICATEUR", False, False),
        )
    for idx, c in enumerate(ladder_circles):
        diff = DIFFICULTIES[idx % len(DIFFICULTIES)]
        sc_seed = 300000 + idx * 13
        b_seed = 350000 + idx * 23
        for ag_tag, no_def, open_p in ladder_agents:
            exec_tag = (
                f"SMOKE_{ag_tag}"
                if mode == "smoke" and ag_tag in ("WEAK_LINK", "LEADER", "CROSS_PLAY")
                else ag_tag
            )
            tasks.append(
                ("LADDER", ag_tag, c.circle_id, diff, idx, exec_tag, sc_seed, b_seed, _flags(no_def=no_def, open_p=open_p))
            )

    # 3) Portraits 30 tuiles & 15 frontières 2x2 (CRN apparié)
    tile_circles = list(ALL_197_CIRCLES) if cfg.all_197_for_tiles else _minimal_tile_cover_circles()
    seen_smoke_tids: set[str] = set()
    seen_smoke_frontiers: set[int] = set()
    for c_idx, c in enumerate(tile_circles):
        for rep in range(cfg.tile_b3_reps):
            sc_seed = 500000 + c.circle_id * 37 + rep * 10061
            b_seed = 550000 + c.circle_id * 41 + rep * 10067
            tasks.append(("TILE_NORM", (c.circle_id, rep), c.circle_id, "NORMAL", rep, "B3_ATTENTIF", sc_seed, b_seed, _flags()))
            for tid in c.active_tiles:
                if mode == "smoke":
                    if tid in seen_smoke_tids:
                        continue
                    seen_smoke_tids.add(tid)
                tasks.append(("TILE_NEUT", (tid, c.circle_id, rep), c.circle_id, "NORMAL", rep, "B3_ATTENTIF", sc_seed, b_seed, _flags((tid,))))
                if mode != "smoke" or len(seen_smoke_tids) <= 4:
                    tasks.append(("TILE_NB", (tid, c.circle_id, rep), c.circle_id, "NORMAL", rep, f"FORBID_BUILD:{tid}", sc_seed, b_seed, _flags()))
                    tasks.append(("TILE_RA", (tid, c.circle_id, rep), c.circle_id, "NORMAL", rep, f"ROOT_ASAP:{tid}", sc_seed, b_seed, _flags()))
            if rep < cfg.frontier_reps:
                for i_pos in range(c.n_players):
                    pa = c.peuples[i_pos]
                    pb = c.peuples[(i_pos + 1) % c.n_players]
                    for fdef in FRONTIER_DEFS:
                        if {fdef.peuple_a, fdef.peuple_b} == {pa, pb}:
                            if mode == "smoke":
                                if fdef.frontier_id in seen_smoke_frontiers:
                                    continue
                                seen_smoke_frontiers.add(fdef.frontier_id)
                            ta, tb = fdef.tile_a_to_b, fdef.tile_b_to_a
                            tasks.append(("TILE_00", (ta, tb, c.circle_id, rep), c.circle_id, "NORMAL", rep, "B3_ATTENTIF", sc_seed, b_seed, _flags((ta, tb))))
                            break
        _ = c_idx

    if mode == "smoke":
        c0 = ALL_197_CIRCLES[0]
        # Réutiliser b4_samples[0] (graines 150000, 250000) comme TILE_B4_NORM
        tasks.append(("TILE_B4_NEUT", (c0.active_tiles[0], c0.circle_id, 0), c0.circle_id, "NORMAL", 0, "B4_EXPERT", 150000, 250000, _flags((c0.active_tiles[0],))))
    else:
        b4_t_map = _b4_circles_per_tile_stratified(cfg.tile_b4_circles)
        for cid_b4 in sorted(b4_t_map.keys()):
            c = _CIRCLES_BY_ID[cid_b4]
            tids_b4 = sorted(b4_t_map[cid_b4])
            for rep in range(cfg.tile_b4_reps):
                sc_seed = 590000 + c.circle_id * 43 + rep * 10079
                b_seed = 610000 + c.circle_id * 47 + rep * 10091
                tasks.append(("TILE_B4_NORM", (c.circle_id, rep), c.circle_id, "NORMAL", rep, "B4_EXPERT", sc_seed, b_seed, _flags()))
                for tid in tids_b4:
                    tasks.append(("TILE_B4_NEUT", (tid, c.circle_id, rep), c.circle_id, "NORMAL", rep, "B4_EXPERT", sc_seed, b_seed, _flags((tid,))))

    # 4) Sondes d'arbitrage P1..P7
    if mode == "smoke":
        c_3j_ho = next(
            c
            for c in ALL_197_CIRCLES
            if c.n_players == 3 and PEUPLE_HUMAINS in c.peuples and PEUPLE_OISEAUX in c.peuples
        )
        probe_circles: list[CircleSpec] = [c_3j_ho]
    else:
        probe_circles = _stratified_circles(cfg.probe_circles)
    for idx, c in enumerate(probe_circles):
        sc_seed = 700000 + idx * 17
        b_seed = 750000 + idx * 29
        # P1 : NORMAL (1-2) vs DIFFICILE (2-3) & bare forest
        tasks.append(("P1", "NORMAL_1_2", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags()))
        tasks.append(("P1", "DIFFICILE_2_3", c.circle_id, "DIFFICILE", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags()))
        tasks.append(("P1", "BARE_FOREST_NORMAL", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags(ALL_TILE_IDS)))
        tasks.append(("P1", "BARE_FOREST_DIFFICILE", c.circle_id, "DIFFICILE", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags(ALL_TILE_IDS)))
        # P2 : triomphe_family_rays_only False vs True
        p2_agents = ("B3_ATTENTIF", "STYLE_SPRINTEUR") if mode == "smoke" else ("B3_ATTENTIF", "STYLE_SPRINTEUR", "B4_EXPERT")
        for ag_p2 in p2_agents:
            tasks.append(("P2", f"{ag_p2}_ALL_RAYS", c.circle_id, "NORMAL", idx, ag_p2, sc_seed, b_seed, _flags(fam_rays=False)))
            tasks.append(("P2", f"{ag_p2}_FAMILY_RAYS", c.circle_id, "NORMAL", idx, ag_p2, sc_seed, b_seed, _flags(fam_rays=True)))
        # P3 : W2 blind vs direct-only vs single-confirm
        tasks.append(("P3", "B3_BLIND_W2", c.circle_id, "NORMAL", idx, "W2_BLIND_B3", sc_seed, b_seed, _flags(confirm_w2=False)))
        tasks.append(("P3", "B3_DIRECT_ONLY_W2", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags(confirm_w2=False)))
        tasks.append(("P3", "B3_SINGLE_CONFIRM_W2", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags(confirm_w2=True)))
        if mode != "smoke":
            tasks.append(("P3", "B4_BLIND_W2", c.circle_id, "NORMAL", idx, "W2_BLIND_B4", sc_seed, b_seed, _flags(confirm_w2=False)))
            tasks.append(("P3", "B4_DIRECT_ONLY_W2", c.circle_id, "NORMAL", idx, "B4_EXPERT", sc_seed, b_seed, _flags(confirm_w2=False)))
            tasks.append(("P3", "B4_SINGLE_CONFIRM_W2", c.circle_id, "NORMAL", idx, "B4_EXPERT", sc_seed, b_seed, _flags(confirm_w2=True)))
        # P4 : forbid_infiltrer False vs True
        tasks.append(("P4", "ALLOW_INFILTRER", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags(no_inf=False)))
        tasks.append(("P4", "FORBID_INFILTRER", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags(no_inf=True)))
        # P5 : Humains Tambour on vs off
        if PEUPLE_HUMAINS in c.peuples:
            tasks.append(("P5", "WITH_TAMBOUR", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags()))
            tasks.append(("P5", "NO_TAMBOUR", c.circle_id, "NORMAL", idx, "NO_TAMBOUR_B3", sc_seed, b_seed, _flags()))
            if mode != "smoke":
                tasks.append(("P5", "B4_WITH_TAMBOUR", c.circle_id, "NORMAL", idx, "B4_EXPERT", sc_seed, b_seed, _flags()))
                tasks.append(("P5", "B4_NO_TAMBOUR", c.circle_id, "NORMAL", idx, "NO_TAMBOUR_B4", sc_seed, b_seed, _flags()))
        # P6 : Machine differentiation
        tasks.append(("P6", "DIFF_MACHINES", c.circle_id, "NORMAL", idx, "B3_ATTENTIF", sc_seed, b_seed, _flags()))
        tasks.append(("P6", "UNDIFF_MACHINES", c.circle_id, "NORMAL", idx, "B3_ATTENTIF|UNDIFF", sc_seed, b_seed, _flags()))
        # P7 : L'Envol (Oiseaux en 1re vague)
        if PEUPLE_OISEAUX in c.peuples:
            p7_agents = ("B3_ATTENTIF",) if mode == "smoke" else ("B3_ATTENTIF", "B4_EXPERT")
            for ag_p7 in p7_agents:
                for ev_mode in ("NONE", "PARCELLES", "INTEGRAL"):
                    tasks.append(("P7", f"{ag_p7}_ENVOL_{ev_mode}", c.circle_id, "NORMAL", idx, ag_p7, sc_seed, b_seed, _flags(envol_probe=ev_mode)))

    # 5) Descripteurs fixes des sous-sondes (exécutés dans le même Pool si workers > 1)
    if mode == "smoke":
        subprobe_specs: list[tuple[str, dict[str, Any]]] = [
            ("CF_B3", {"circle_ids": [ALL_197_CIRCLES[0].circle_id], "difficulties": ["NORMAL"], "max_events": 1}),
            ("FLAVOR", {"circle_ids": [ALL_197_CIRCLES[0].circle_id], "difficulties": ["NORMAL"], "n_worlds": 1, "max_wave_cands": 3, "samples_per_game_cap": 3}),
            ("HORIZON", {"circle_ids": [ALL_197_CIRCLES[0].circle_id], "difficulties": ["NORMAL"], "fast_smoke": True}),
            ("FLEX", {"circle_ids": [ALL_197_CIRCLES[0].circle_id], "difficulties": ["NORMAL", "DIFFICILE"], "max_events": 1}),
            ("SILENCE", {"circle_ids": [ALL_197_CIRCLES[0].circle_id], "difficulties": ["NORMAL"], "fast_smoke": True}),
        ]
    else:
        subprobe_specs = [
            ("CF_B3", {"circle_ids": [c.circle_id for c in _stratified_circles(max(2, cfg.flavor_circles))], "difficulties": ["NORMAL", "DIFFICILE"], "max_events": cfg.cf_events_per_fam}),
            ("CF_B4", {"circle_ids": [c.circle_id for c in _stratified_circles(max(2, cfg.flavor_circles // 2))], "difficulties": ["NORMAL", "DIFFICILE"], "max_events": max(4, cfg.cf_events_per_fam // 2)}),
            ("FLAVOR", {"circle_ids": [c.circle_id for c in _stratified_circles(cfg.flavor_circles)], "difficulties": ["NORMAL", "DIFFICILE"], "n_worlds": 3, "max_wave_cands": 6, "samples_per_game_cap": 10}),
            ("HORIZON", {"circle_ids": [c.circle_id for c in _stratified_circles(cfg.horizon_circles)], "difficulties": ["NORMAL", "DIFFICILE"], "fast_smoke": False}),
            ("FLEX", {"circle_ids": [c.circle_id for c in _stratified_circles(max(2, cfg.horizon_circles))], "difficulties": ["NORMAL", "DIFFICILE"], "max_events": cfg.flex_events}),
            ("SILENCE", {"circle_ids": [c.circle_id for c in _stratified_circles(cfg.silence_circles)], "difficulties": list(DIFFICULTIES), "fast_smoke": False}),
        ]

    # Exécution ordonnée (Pool unique si workers > 1)
    if n_workers > 1:
        chunk = max(1, len(tasks) // (n_workers * 4))
        with mp.Pool(processes=n_workers) as pool:
            sub_async = pool.map_async(_execute_subprobe, subprobe_specs)
            results = pool.map(_execute_task, tasks, chunksize=chunk)
            sub_results = sub_async.get()
    else:
        results = [_execute_task(t) for t in tasks]
        sub_results = [_execute_subprobe(sp) for sp in subprobe_specs]

    sub_map = dict(sub_results)

    # Réduction déterministe dans l'ordre exact de `tasks`
    b3_samples: list[GameSample] = []
    b4_samples: list[GameSample] = []
    ladder_map: dict[str, list[GameSample]] = {}
    tile_norm: dict[tuple[int, int], GameSample] = {}
    tile_neut: dict[tuple[str, int, int], GameSample] = {}
    tile_nb: dict[tuple[str, int, int], GameSample] = {}
    tile_ra: dict[tuple[str, int, int], GameSample] = {}
    tile_00: dict[tuple[str, str, int, int], GameSample] = {}
    tile_b4_norm: dict[tuple[int, int], GameSample] = {}
    tile_b4_neut: dict[tuple[str, int, int], GameSample] = {}
    p_buckets: dict[str, dict[str, list[GameSample]]] = {
        p: {} for p in ("P1", "P2", "P3", "P4", "P5", "P6", "P7")
    }

    for bucket, key, smp in results:
        if bucket == "BASE_B3":
            b3_samples.append(smp)
        elif bucket == "BASE_B4":
            b4_samples.append(smp)
        elif bucket == "LADDER":
            ladder_map.setdefault(str(key), []).append(smp)
        elif bucket == "TILE_NORM":
            tile_norm[key] = smp
        elif bucket == "TILE_NEUT":
            tile_neut[key] = smp
        elif bucket == "TILE_NB":
            tile_nb[key] = smp
        elif bucket == "TILE_RA":
            tile_ra[key] = smp
        elif bucket == "TILE_00":
            tile_00[key] = smp
        elif bucket == "TILE_B4_NORM":
            tile_b4_norm[key] = smp
        elif bucket == "TILE_B4_NEUT":
            tile_b4_neut[key] = smp
        elif bucket in p_buckets:
            p_buckets[bucket].setdefault(str(key), []).append(smp)

    if mode == "smoke" and b4_samples:
        tile_b4_norm[(ALL_197_CIRCLES[0].circle_id, 0)] = b4_samples[0]
        ladder_map["B4_EXPERT"] = list(b4_samples)

    # S3 : Baseline Double Horizon, Équité, Entonnoir & Crédit contrefactuel
    baseline_dh = {
        "B3_ATTENTIF": aggregate_double_horizon_block(b3_samples),
        "B4_EXPERT": aggregate_double_horizon_block(b4_samples),
    }
    equity = aggregate_equity_by_strata_and_peuples(b3_samples)
    funnel = aggregate_funnel_and_ledger(b3_samples)
    cf_probe: dict[str, Any] = {"B3_ATTENTIF": sub_map["CF_B3"]}
    if "CF_B4" in sub_map:
        cf_probe["B4_EXPERT"] = sub_map["CF_B4"]

    # Pauses BGA séquentielles moyennes par tuile (pour croiser S4-A)
    bga_tile_ref = {
        tid: _r4(
            sum(dict(s.bga_pauses_by_tile).get(tid, 0) for s in b3_samples)
            / max(1.0, float(len(b3_samples)))
        )
        for tid in ALL_TILE_IDS
    }

    # S4 : Saveur des décisions, Triptyque pluri-tours & Anatomie du Silence
    flavor: dict[str, Any] = sub_map["FLAVOR"]
    for tid in ALL_TILE_IDS:
        flavor["by_tile"][tid]["bga_seq_pauses_per_game"] = bga_tile_ref[tid]
    horizon_p: dict[str, Any] = sub_map["HORIZON"]
    rupture = aggregate_rupture_lifecycle(b3_samples)
    flexibility: dict[str, Any] = sub_map["FLEX"]
    silence: dict[str, Any] = sub_map["SILENCE"]
    nb = float(len(b3_samples)) if b3_samples else 1.0
    silence["collisions_and_orphans_per_game"] = {
        "wave1_collisions": _r4(sum(s.wave_tile_collisions[0] for s in b3_samples) / nb),
        "wave2_collisions": _r4(sum(s.wave_tile_collisions[1] for s in b3_samples) / nb),
        "wave1_evicted_pawns": _r4(sum(s.wave_evicted_pawns[0] for s in b3_samples) / nb),
        "wave2_evicted_pawns": _r4(sum(s.wave_evicted_pawns[1] for s in b3_samples) / nb),
        "wave1_tambour_evictions": _r4(sum(s.wave_tambour_evictions[0] for s in b3_samples) / nb),
        "wave2_tambour_evictions": _r4(sum(s.wave_tambour_evictions[1] for s in b3_samples) / nb),
        "orphan_build_pawns": _r4(sum(s.orphan_build_pawns for s in b3_samples) / nb),
    }

    # S3-D : Portraits 30 tuiles & 15 frontières 2x2
    portraits_30 = aggregate_tile_portraits(
        tile_norm,
        tile_neut,
        tile_nb,
        tile_ra,
        b4_normal_map=tile_b4_norm,
        b4_neutral_map=tile_b4_neut,
    )
    frontiers_15 = aggregate_frontier_matrices(tile_norm, tile_neut, tile_00)

    # Synthèse P5 par nombre de Peuples Oniriques (0 / 1H / 1E / 2 H+E) sur b3_samples
    onirique_groups: dict[str, list[GameSample]] = {
        "0_ONIRIQUE": [],
        "1_HUMAINS": [],
        "1_ENTITES": [],
        "2_HUMAINS_ENTITES": [],
    }
    for s in b3_samples:
        has_h = PEUPLE_HUMAINS in s.peuples
        has_e = PEUPLE_ENTITES in s.peuples
        if has_h and has_e:
            onirique_groups["2_HUMAINS_ENTITES"].append(s)
        elif has_h:
            onirique_groups["1_HUMAINS"].append(s)
        elif has_e:
            onirique_groups["1_ENTITES"].append(s)
        else:
            onirique_groups["0_ONIRIQUE"].append(s)

    onirique_summary = {
        k: {
            "n_games": len(v),
            "t7_score_pct": _r4(sum(s.t7_score_pct for s in v) / float(len(v))) if v else 0.0,
            "mean_souches": _r4(sum(s.t7_souches for s in v) / float(len(v))) if v else 0.0,
            "mean_symboles": _r4(sum(s.t7_symboles for s in v) / float(len(v))) if v else 0.0,
            "mean_conversions": _r4(
                sum(s.t7_conversions_effectives for s in v) / float(len(v))
            )
            if v
            else 0.0,
            "humains_survival_pct": _r4(
                sum(
                    100.0 * s.ray_trees_t7[s.peuples.index(PEUPLE_HUMAINS)] / 11.0
                    for s in v
                    if PEUPLE_HUMAINS in s.peuples
                )
                / max(1.0, float(sum(1 for s in v if PEUPLE_HUMAINS in s.peuples)))
            )
            if any(PEUPLE_HUMAINS in s.peuples for s in v)
            else 0.0,
        }
        for k, v in onirique_groups.items()
    }

    def _summarize_p2_arm(smps: Sequence[GameSample]) -> dict[str, Any]:
        base = _summarize_samples_pair(smps)
        if not smps:
            return base
        n_f = float(len(smps))
        tri_smps = [s for s in smps if s.is_triomphe]
        base["eveil_rate_pct"] = _r4(
            100.0 * sum(1 for s in smps if s.official_outcome == "TRIOMPHE_EVEIL") / n_f
        )
        base["sommeil_rate_pct"] = _r4(
            100.0 * sum(1 for s in smps if s.official_outcome == "TRIOMPHE_SOMMEIL") / n_f
        )
        base["double_rate_pct"] = _r4(
            100.0 * sum(1 for s in smps if s.official_outcome == "TRIOMPHE_DOUBLE") / n_f
        )
        if tri_smps:
            nt = float(len(tri_smps))
            base["mean_raw_trees_at_triomphe"] = _r4(
                sum(s.official_arbres_debout for s in tri_smps) / nt
            )
            base["mean_raw_trees_at_triomphe_pct"] = _r4(
                sum(
                    100.0 * float(s.official_arbres_debout) / float(s.total_palets)
                    for s in tri_smps
                )
                / nt
            )
        else:
            base["mean_raw_trees_at_triomphe"] = 0.0
            base["mean_raw_trees_at_triomphe_pct"] = 0.0
        return base

    def _summarize_p7_arm(smps: Sequence[GameSample]) -> dict[str, Any]:
        base = _summarize_samples_pair(smps)
        o_smps = [s for s in smps if PEUPLE_OISEAUX in s.peuples]
        if o_smps:
            no = float(len(o_smps))
            base["oiseaux_personal_survival_pct"] = _r4(
                sum(
                    100.0 * s.ray_trees_t7[s.peuples.index(PEUPLE_OISEAUX)] / 11.0
                    for s in o_smps
                )
                / no
            )
            base["oiseaux_razed_ray_pct"] = _r4(
                100.0
                * sum(
                    1 for s in o_smps if s.ray_razed_t7[s.peuples.index(PEUPLE_OISEAUX)]
                )
                / no
            )
        else:
            base["oiseaux_personal_survival_pct"] = 0.0
            base["oiseaux_razed_ray_pct"] = 0.0
        return base

    p2_by_n: dict[str, dict[str, Any]] = {}
    for arm, smps in p_buckets["P2"].items():
        p2_by_n[arm] = {
            str(n_p): _summarize_p2_arm([s for s in smps if s.n_players == n_p])
            for n_p in (3, 4, 5, 6)
            if any(s.n_players == n_p for s in smps)
        }

    p3_by_n: dict[str, dict[str, Any]] = {}
    for arm, smps in p_buckets["P3"].items():
        p3_by_n[arm] = {
            str(n_p): _summarize_samples_pair([s for s in smps if s.n_players == n_p])
            for n_p in (3, 4, 5, 6)
            if any(s.n_players == n_p for s in smps)
        }

    sondes_p1_p6: dict[str, Any] = {
        "P1_normal_1_2_vs_difficile_2_3_and_bare_forest": {
            arm: _summarize_samples_pair(smps) for arm, smps in p_buckets["P1"].items()
        },
        "P2_triomphe_all_rays_vs_family_rays": {
            "summary": {
                arm: _summarize_p2_arm(smps) for arm, smps in p_buckets["P2"].items()
            },
            "by_n_players": p2_by_n,
        },
        "P3_wave2_blind_vs_direct_only_vs_single_confirm": {
            "summary": {
                arm: _summarize_samples_pair(smps) for arm, smps in p_buckets["P3"].items()
            },
            "by_n_players": p3_by_n,
        },
        "P4_accalmie_vitality_across_skill_ladder": {
            "forbid_infiltrer_duel": {
                arm: _summarize_samples_pair(smps) for arm, smps in p_buckets["P4"].items()
            },
            "accalmie_shares_by_agent_pct": {
                ag_k: _summarize_samples_pair(smps)["accalmie_shares_pct"]
                for ag_k, smps in ladder_map.items()
            },
        },
        "P5_humains_dignity_tambour_and_onirique_tables": {
            "tambour_duel": {
                arm: _summarize_samples_pair(smps) for arm, smps in p_buckets["P5"].items()
            },
            "onirique_tables": onirique_summary,
        },
        "P6_machine_differentiation_and_parade_conservation": {
            "machines_duel": {
                arm: _summarize_samples_pair(smps) for arm, smps in p_buckets["P6"].items()
            },
            "parade_conservation_ablation_refs": {
                "#03": portraits_30.get("#03", {}).get("delta_text_vs_neutral_pt", 0.0),
                "#16": portraits_30.get("#16", {}).get("delta_text_vs_neutral_pt", 0.0),
            },
        },
        "P7_oiseaux_envol_wave1": {
            arm: _summarize_p7_arm(smps) for arm, smps in p_buckets["P7"].items()
        },
    }

    ladder_summary = {
        ag_k: _summarize_samples_pair(smps) for ag_k, smps in ladder_map.items()
    }

    wall_s = time.perf_counter() - t0
    py_impl = platform.python_implementation()
    py_ver = platform.python_version()
    total_games = len(results)

    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "traceability": {
            "mode": mode,
            "commit_sha": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256(ROOT),
            "python_runtime": f"{py_impl} {py_ver}",
            "workers": n_workers,
            "wall_seconds": _r4(wall_s),
            "total_games_simulated": total_games,
        },
        "schema_legend": SCHEMA_LEGEND,
        "baseline_double_horizon": baseline_dh,
        "equite_strates_et_peuples": equity,
        "echelle_bots_et_equipes_mixtes": ladder_summary,
        "s3_entonnoir_et_credit_contrefactuel": {
            "funnel_and_ledger": funnel,
            "counterfactual_credit": cf_probe,
        },
        "s4_decisions_pluritours_et_silence": {
            "decision_flavor": flavor,
            "horizon_comparison": horizon_p,
            "rupture_lifecycle": rupture,
            "flexibility_probe": flexibility,
            "silence_anatomy": silence,
        },
        "portraits_30_tuiles": portraits_30,
        "matrices_15_frontieres_2x2": frontiers_15,
        "sondes_arbitrage_p1_p6": sondes_p1_p6,
    }
    payload = _round_deep(payload)

    if output_path is None:
        if mode == "smoke":
            output_path = ROOT / ".tmp_runs" / "s5_smoke" / "digest_v1_0_rc1_smoke.json"
        else:
            output_path = ROOT / "data" / "digests" / f"digest_v1_0_rc1_{mode}.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    output_path.write_text(text + "\n", encoding="utf-8", newline="\n")
    return payload


_ = (GameState, PEUPLES_ONIRIQUES)
