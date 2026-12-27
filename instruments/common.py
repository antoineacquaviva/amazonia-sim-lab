"""Utilitaires communs des instruments externes (100 % stdlib, agnostiques aux bots)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from bots import make_agent
from engine.assises import DIFFICULTIES, CircleSpec
from engine.core import (
    Agent,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.rng import GameScenario
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    GameConfig,
    GameResult,
    GameState,
    audit_invariants,
)

AgentFactory = Callable[[int], Agent]


def derived_seed(*parts: int | str) -> int:
    """Graine SHA-256 déterministe 63 bits (identique CPython/PyPy, isolée du flux moteur)."""
    payload = "|".join(str(p) for p in parts).encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    return int.from_bytes(digest[:8], "big") & 0x7FFFFFFFFFFFFFFF


def resolve_agent_factory(bot: str | AgentFactory) -> AgentFactory:
    """Retourne une fabrique d'agents compatible avec tout bot respectant engine.core.Agent."""
    if callable(bot):
        return bot
    bot_name = str(bot)

    def _factory(seed: int) -> Agent:
        return make_agent(bot_name, bot_seed=seed)

    return _factory


def make_game_config(
    circle: CircleSpec,
    difficulty: str,
    overrides: Mapping[str, Any] | None = None,
    *,
    continue_after_triomphe: bool = False,
) -> GameConfig:
    """Construit un GameConfig en appliquant proprement d'éventuelles surcharges."""
    kwargs: dict[str, Any] = {
        "peuples": circle.peuples,
        "difficulty": difficulty,
        "continue_after_triomphe": continue_after_triomphe,
    }
    if overrides:
        for k, v in overrides.items():
            if k == "peuples":
                continue
            if k == "neutralized_tiles":
                kwargs[k] = frozenset(str(t) for t in v)
            else:
                kwargs[k] = v
    return GameConfig(**kwargs)


def select_starts(
    n_tables: int | None = None,
    *,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    required_tiles: frozenset[str] = frozenset(),
) -> list[tuple[CircleSpec, str]]:
    """Sélection équilibrée déterministe de départs (table, difficulté) par taille 3J..6J."""
    from campaigns.labo import table_pools

    pools = table_pools(required_tiles=required_tiles, n_players=tuple(n_players))
    if not pools:
        raise ValueError("Aucune table disponible pour les critères demandés.")

    chosen_tables: list[CircleSpec] = []
    if n_tables is None:
        for pool in pools:
            chosen_tables.extend(pool)
    else:
        if n_tables <= 0:
            raise ValueError(f"n_tables doit être strictement positif (reçu {n_tables})")
        max_len = max(len(p) for p in pools)
        idx_by_pool = [0] * len(pools)
        while len(chosen_tables) < n_tables:
            progressed = False
            for pi, pool in enumerate(pools):
                if idx_by_pool[pi] < len(pool) and idx_by_pool[pi] < max_len:
                    chosen_tables.append(pool[idx_by_pool[pi]])
                    idx_by_pool[pi] += 1
                    progressed = True
                    if len(chosen_tables) >= n_tables:
                        break
            if not progressed:
                # Boucler si n_tables excède le nombre de tables distinctes filtrées
                idx_by_pool = [0] * len(pools)

    starts: list[tuple[CircleSpec, str]] = []
    for circle in chosen_tables:
        for diff in difficulties:
            starts.append((circle, diff))
    return starts


def official_result_of(state: GameState) -> GameResult:
    """Retourne le résultat officiel d'une partie terminée (triomphe si présent, sinon final)."""
    res = state.triomphe_snapshot if state.triomphe_snapshot is not None else state.result
    if res is None:
        raise RuntimeError("Partie non terminée : aucun résultat officiel disponible.")
    return res


def outcome_key(outcome: str) -> str:
    """Normalise le nom de la fin vers une clé concise."""
    if outcome == OUTCOME_DECOMPTE_FINAL:
        return "tour_7"
    if outcome == OUTCOME_TRIOMPHE_EVEIL:
        return "eveil"
    if outcome == OUTCOME_TRIOMPHE_SOMMEIL:
        return "sommeil"
    if outcome == OUTCOME_TRIOMPHE_DOUBLE:
        return "double"
    return outcome.lower()


def _default_invariant_hook(label: str, state: GameState) -> None:
    errs = audit_invariants(state)
    if errs:
        raise AssertionError(f"Invariant violé ({label}) : {errs}")


def run_game_with_hooks(
    state: GameState,
    scenario: GameScenario,
    agent: Agent,
    *,
    on_turn_start: Callable[[GameState], None] | None = None,
    on_after_step4b: Callable[[GameState, int], None] | None = None,
    on_turn_end: Callable[[GameState, int], None] | None = None,
    invariant_hook: Callable[[str, GameState], None] | None = None,
    check_invariants: bool = False,
) -> GameResult:
    """Exécute la boucle publique de engine.core.play_game avec crochets en lecture seule."""
    if check_invariants:
        if invariant_hook is None:
            hook: Callable[[str, GameState], None] | None = _default_invariant_hook
        else:

            def _combined_hook(label: str, st: GameState) -> None:
                _default_invariant_hook(label, st)
                invariant_hook(label, st)

            hook = _combined_hook
    else:
        hook = invariant_hook

    while state.result is None:
        current_tour = state.tour
        if on_turn_start is not None:
            on_turn_start(state)

        run_step1_ecoute(state, scenario)
        if hook is not None:
            hook("1", state)

        run_step2_pose_et_revelation(state, agent, invariant_hook=hook)
        run_step3_constructions(state, agent, invariant_hook=hook)
        run_step4a_engagement(state, agent, invariant_hook=hook)
        run_step4b_assaut(state, invariant_hook=hook)
        if on_after_step4b is not None:
            on_after_step4b(state, current_tour)

        res_5a = run_step5a_accalmie(state, agent, invariant_hook=hook)
        if res_5a is not None:
            if on_turn_end is not None:
                on_turn_end(state, current_tour)
            return res_5a

        res_5b = run_step5b_menage_ou_decompte(state, invariant_hook=hook)
        if on_turn_end is not None:
            on_turn_end(state, current_tour)
        if res_5b is not None:
            return res_5b

    return state.result


def canonical_game_fingerprint(state: GameState) -> str:
    """Empreinte SHA-256 déterministe d'une partie terminée pour contrôle de non-contamination RNG."""
    off = official_result_of(state)
    res_t7 = state.result
    assert res_t7 is not None
    ray_t7 = tuple(r.total_arbres() for r in state.rayons)
    ray_off = (
        state.ray_trees_at_triomphe
        if state.ray_trees_at_triomphe is not None
        else ray_t7
    )
    m = state.metrics
    payload = {
        "outcome": off.outcome,
        "tour_fin": off.tour_fin,
        "score_final": off.score_final,
        "arbres_debout": off.arbres_debout,
        "souches": off.souches,
        "t7_outcome": res_t7.outcome,
        "t7_score_final": res_t7.score_final,
        "ray_trees_official": list(ray_off),
        "ray_trees_t7": list(ray_t7),
        "bga_pauses": m.bga_pauses,
        "bga_pauses_by_step": list(m.bga_pauses_by_step),
        "phys_ops": m.phys_ops,
        "phys_ops_by_step": list(m.phys_ops_by_step),
        "clauses": sorted(
            (k, int(v)) for k, v in state.clause_counters.items() if v != 0
        ),
        "tiles": sorted(
            (tid, ts.status, bool(ts.repousse_epuisee))
            for tid, ts in state.tiles.items()
        ),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
