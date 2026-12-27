"""Instrument 3 (Phase 0 C2) : sonde de tension par étape et rejeu contrefactuel du Tour 3."""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from engine.assises import DIFFICULTIES
from engine.catalog import CATALOG_30_TILES, FAMILLE_REVE
from engine.core import (
    Agent,
    _reveal_and_apply_toucan,
    play_game,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.rng import GameScenario
from engine.state import STATUS_ACTIF, STATUS_EN_REPOUSSE, GameState
from instruments.common import (
    AgentFactory,
    derived_seed,
    make_game_config,
    official_result_of,
    resolve_agent_factory,
    run_game_with_hooks,
    select_starts,
)

TENSION_MILESTONES: tuple[str, ...] = (
    "DEBUT_TOUR",
    "FIN_POSE_MUETTE_AVANT_OUVERTURE",
    "APRES_OUVERTURE_PARAVENTS",
    "APRES_ENGAGEMENT",
    "APRES_ASSAUT_BILAN",
    "FIN_MENAGE",
)


def _r4(val: float) -> float:
    return round(float(val), 4)


def _mean(vals: Sequence[float]) -> float:
    return (sum(vals) / float(len(vals))) if vals else 0.0


def _std(vals: Sequence[float]) -> float:
    if len(vals) < 2:
        return 0.0
    m = _mean(vals)
    var = sum((x - m) ** 2 for x in vals) / float(len(vals))
    return math.sqrt(var)


def _capture_tension_point(state: GameState, tour: int, jalon: str) -> dict[str, Any]:
    """Capture en lecture seule l'état physique et les marges de fin anticipée à un jalon."""
    cfg = state.config
    g_rep, _r_rep, n_rep = state.count_rooted_by_family()
    enracines_gn = g_rep + n_rep
    percees_tour = sum(len(r.jetons_percee) for r in state.rayons)

    veilleurs_list = state.veilleurs()
    if cfg.clairiere:
        veilleurs_voix = len(state.joueurs_qui_veillent())
        veillee_formee = state.veillee_formee()
        eveil_base = len(veilleurs_list) if cfg.eveil_marge_veilleurs else enracines_gn
    else:
        veilleurs_voix = len(set(veilleurs_list))
        veillee_formee = veilleurs_voix > (cfg.n_players // 2)
        eveil_base = len(veilleurs_list)

    seuil_veillee = (cfg.n_players // 2) + 1
    reves_devant_nuit = sum(
        1
        for tid, ts in state.tiles.items()
        if CATALOG_30_TILES[tid].famille == FAMILLE_REVE
        and (
            ts.status == STATUS_EN_REPOUSSE
            or (
                ts.status == STATUS_ACTIF
                and 1 <= ts.reve_col <= 6
                and not state.col_sombre[ts.reve_col - 1]
            )
        )
    )

    tuiles_en_jeu = sum(
        1 for tid in cfg.active_tiles if state.tiles[tid].status == STATUS_ACTIF
    )
    tuiles_enracinees = sum(
        1 for tid in cfg.active_tiles if state.tiles[tid].status == STATUS_EN_REPOUSSE
    )

    return {
        "tour": int(tour),
        "jalon": jalon,
        "arbres_debout": state.total_arbres(),
        "souches": state.total_souches(),
        "coupes_rases_coeur_cumulees": int(state.clause_counters.get("coupe_rase_coeur", 0)),
        "coupes_rases_patron_cumulees": int(state.clause_counters.get("coupe_rase_patron", 0)),
        "reserves": {
            "insectes": int(state.reserve_insectes),
            "pieges": int(state.reserve_pieges),
            "anneaux": int(state.reserve_anneaux),
        },
        "tuiles_en_jeu": tuiles_en_jeu,
        "tuiles_enracinees": tuiles_enracinees,
        "gardiens_nids_enracines": enracines_gn,
        "marge_eveil": {
            "veilleurs_voix": veilleurs_voix,
            "seuil_veillee": seuil_veillee,
            "veillee_formee": bool(veillee_formee),
            "gardiens_nids_enracines": enracines_gn,
            "percees_tour": percees_tour,
            "marge_eveil_arbres": eveil_base - percees_tour,
        },
        "marge_sommeil": {
            "patron_en_foret": state.patron_ray is not None,
            "reves_devant_nuit": reves_devant_nuit,
            "percees_tour": percees_tour,
            "marge_sommeil_arbres": reves_devant_nuit - percees_tour,
        },
    }


def _complete_from_milestone(
    clone: GameState,
    jalon: str,
    scenario: GameScenario,
    agent: Agent,
) -> int:
    """Termine une partie isolée depuis un clone pris à un jalon exact."""
    if clone.result is not None or clone.triomphe_snapshot is not None:
        return official_result_of(clone).score_final

    if jalon == "DEBUT_TOUR" or jalon == "FIN_MENAGE":
        play_game(clone, scenario, agent, check_invariants=False)
        return official_result_of(clone).score_final

    if jalon == "FIN_POSE_MUETTE_AVANT_OUVERTURE":
        clone.wave = 0
        _reveal_and_apply_toucan(clone)
        run_step3_constructions(clone, agent)
        run_step4a_engagement(clone, agent)
        run_step4b_assaut(clone)
        res_5a = run_step5a_accalmie(clone, agent)
        if res_5a is None:
            run_step5b_menage_ou_decompte(clone)
    elif jalon == "APRES_OUVERTURE_PARAVENTS":
        run_step3_constructions(clone, agent)
        run_step4a_engagement(clone, agent)
        run_step4b_assaut(clone)
        res_5a = run_step5a_accalmie(clone, agent)
        if res_5a is None:
            run_step5b_menage_ou_decompte(clone)
    elif jalon == "APRES_ENGAGEMENT":
        run_step4b_assaut(clone)
        res_5a = run_step5a_accalmie(clone, agent)
        if res_5a is None:
            run_step5b_menage_ou_decompte(clone)
    elif jalon == "APRES_ASSAUT_BILAN":
        res_5a = run_step5a_accalmie(clone, agent)
        if res_5a is None:
            run_step5b_menage_ou_decompte(clone)

    if clone.result is None and clone.triomphe_snapshot is None:
        play_game(clone, scenario, agent, check_invariants=False)
    return official_result_of(clone).score_final


def instrument_single_game(
    state: GameState,
    scenario: GameScenario,
    main_agent_factory: AgentFactory,
    *,
    bot_seed: int,
    enable_tension: bool = False,
    rollouts_tension: int = 0,
    enable_turn3_replay: bool = False,
    rejeu_a_seeds: int = 8,
    alt_agent_factory: AgentFactory | None = None,
    max_score_ratio: float | None = None,
    custom_filter: Callable[[GameState], bool] | None = None,
    probe_seed: int = 0,
    check_invariants: bool = False,
) -> tuple[GameState, dict[str, Any]]:
    """Exécute la partie principale puis applique sonde de tension / rejeu Tour 3 sur clones isolés."""
    if rollouts_tension < 0:
        raise ValueError(f"rollouts_tension doit être >= 0 (reçu {rollouts_tension})")
    if rejeu_a_seeds < 0:
        raise ValueError(f"rejeu_a_seeds doit être >= 0 (reçu {rejeu_a_seeds})")

    tension_points: list[dict[str, Any]] = []
    tension_clones: list[GameState] = []
    snapshot_t3: GameState | None = None

    def _on_turn_start(st: GameState) -> None:
        nonlocal snapshot_t3
        if enable_turn3_replay and st.tour == 3 and snapshot_t3 is None:
            snapshot_t3 = st.clone()
        if enable_tension and st.triomphe_snapshot is None:
            tension_points.append(_capture_tension_point(st, st.tour, "DEBUT_TOUR"))
            if rollouts_tension > 0:
                tension_clones.append(st.clone())

    def _inv_hook(label: str, st: GameState) -> None:
        if not enable_tension or st.triomphe_snapshot is not None:
            return
        if label == "2.V2":
            jalon = "FIN_POSE_MUETTE_AVANT_OUVERTURE"
        elif label == "2.Rev":
            jalon = "APRES_OUVERTURE_PARAVENTS"
        elif label == "4A.4":
            jalon = "APRES_ENGAGEMENT"
        else:
            return
        tension_points.append(_capture_tension_point(st, st.tour, jalon))
        if rollouts_tension > 0:
            tension_clones.append(st.clone())

    def _on_after_step4b(st: GameState, current_tour: int) -> None:
        if enable_tension and (st.triomphe_snapshot is None or st.triomphe_snapshot.tour_fin == current_tour):
            tension_points.append(_capture_tension_point(st, current_tour, "APRES_ASSAUT_BILAN"))
            if rollouts_tension > 0:
                tension_clones.append(st.clone())

    def _on_turn_end(st: GameState, finished_tour: int) -> None:
        if enable_tension and (st.triomphe_snapshot is None or st.triomphe_snapshot.tour_fin == finished_tour):
            tension_points.append(_capture_tension_point(st, finished_tour, "FIN_MENAGE"))
            if rollouts_tension > 0:
                tension_clones.append(st.clone())

    main_agent = main_agent_factory(bot_seed)
    run_game_with_hooks(
        state,
        scenario,
        main_agent,
        on_turn_start=_on_turn_start if (enable_tension or enable_turn3_replay) else None,
        on_after_step4b=_on_after_step4b if enable_tension else None,
        on_turn_end=_on_turn_end if enable_tension else None,
        invariant_hook=_inv_hook if enable_tension else None,
        check_invariants=check_invariants,
    )

    off_res = official_result_of(state)

    # Rollouts isolés de tension (si rollouts_tension > 0)
    if enable_tension and rollouts_tension > 0:
        for idx, (pt, clone) in enumerate(zip(tension_points, tension_clones, strict=True)):
            r_scores: list[float] = []
            for k in range(rollouts_tension):
                sc_k = GameScenario.generate(
                    derived_seed("tension_sc", probe_seed, scenario.scenario_seed, bot_seed, idx, k)
                )
                ag_k = main_agent_factory(
                    derived_seed("tension_bot", probe_seed, scenario.scenario_seed, bot_seed, idx, k)
                )
                sc_val = _complete_from_milestone(clone.clone(), pt["jalon"], sc_k, ag_k)
                r_scores.append(float(sc_val))
            pt["rollout_k"] = rollouts_tension
            pt["rollout_score_moyen"] = _r4(_mean(r_scores))
            pt["rollout_score_ecart_type"] = _r4(_std(r_scores))

    # Rejeu contrefactuel du Tour 3
    turn3_diag: dict[str, Any] | None = None
    if enable_turn3_replay and snapshot_t3 is not None:
        coeur_cr = int(state.clause_counters.get("coupe_rase_coeur", 0))
        triggered = (
            coeur_cr >= 1
            or (max_score_ratio is not None and off_res.ratio_score <= max_score_ratio)
            or (custom_filter is not None and bool(custom_filter(state)))
        )
        if triggered:
            rejeu_a_scores: list[float] = []
            rejeu_a_coeur_falls = 0
            for r in range(rejeu_a_seeds):
                sc_a = GameScenario.generate(
                    derived_seed("rejeu_a_sc", probe_seed, scenario.scenario_seed, bot_seed, r)
                )
                ag_a = main_agent_factory(
                    derived_seed("rejeu_a_bot", probe_seed, scenario.scenario_seed, bot_seed, r)
                )
                st_a = snapshot_t3.clone()
                play_game(st_a, sc_a, ag_a, check_invariants=False)
                rejeu_a_scores.append(float(official_result_of(st_a).score_final))
                if int(st_a.clause_counters.get("coupe_rase_coeur", 0)) >= 1:
                    rejeu_a_coeur_falls += 1

            prob_tombe = (
                float(rejeu_a_coeur_falls) / float(rejeu_a_seeds)
                if rejeu_a_seeds > 0
                else 0.0
            )
            if prob_tombe >= 0.70:
                classe = "PLATEAU_CONDAMNE_AVANT_T3"
            elif prob_tombe <= 0.30:
                classe = "ACCIDENT_ASSAUT_T3_T7"
            else:
                classe = "ZONE_CRITIQUE_MIXTE"

            rejeu_a = {
                "r_graines": rejeu_a_seeds,
                "prob_coeur_tombe": _r4(prob_tombe),
                "score_moyen": _r4(_mean(rejeu_a_scores)),
                "delta_arbres_moyen": _r4(_mean(rejeu_a_scores) - float(off_res.score_final)),
                "diagnostic": classe,
            }

            alt_f = alt_agent_factory if alt_agent_factory is not None else resolve_agent_factory("B4_EXPERT")
            ag_b = alt_f(derived_seed("rejeu_b_bot", probe_seed, scenario.scenario_seed, bot_seed))
            st_b = snapshot_t3.clone()
            # Rejeu B réutilise EXACTEMENT le même `scenario` (aléas Tours 3..7 identiques bit à bit)
            play_game(st_b, scenario, ag_b, check_invariants=False)
            cr_b = int(st_b.clause_counters.get("coupe_rase_coeur", 0))
            score_b = official_result_of(st_b).score_final
            rejeu_b = {
                "coeur_sauve": cr_b == 0,
                "coupes_rases_coeur_rejeu_b": cr_b,
                "score_rejeu_b": score_b,
                "delta_arbres_recuperables": score_b - off_res.score_final,
            }

            turn3_diag = {
                "scenario_seed": scenario.scenario_seed,
                "score_reel": off_res.score_final,
                "coupes_rases_coeur_reel": coeur_cr,
                "motif_declenchement": (
                    "COUPE_RASE_COEUR" if coeur_cr >= 1 else "FILTRE_CIBLE"
                ),
                "rejeu_a": rejeu_a,
                "rejeu_b": rejeu_b,
            }

    return state, {
        "tension": tension_points,
        "turn3_replay": turn3_diag,
    }


def _aggregate_tension(all_traces: Sequence[Sequence[dict[str, Any]]]) -> list[dict[str, Any]]:
    buckets: dict[tuple[int, str], list[dict[str, Any]]] = {}
    for trace in all_traces:
        for pt in trace:
            key = (int(pt["tour"]), str(pt["jalon"]))
            buckets.setdefault(key, []).append(pt)

    milestone_order = {m: i for i, m in enumerate(TENSION_MILESTONES)}
    rows: list[dict[str, Any]] = []
    for (tour, jalon) in sorted(buckets, key=lambda k: (k[0], milestone_order.get(k[1], 99))):
        pts = buckets[(tour, jalon)]
        row: dict[str, Any] = {
            "tour": tour,
            "jalon": jalon,
            "n_observations": len(pts),
            "arbres_debout_moyen": _r4(_mean([float(p["arbres_debout"]) for p in pts])),
            "souches_moyen": _r4(_mean([float(p["souches"]) for p in pts])),
            "coupes_rases_coeur_cumul_moyen": _r4(_mean([float(p["coupes_rases_coeur_cumulees"]) for p in pts])),
            "coupes_rases_patron_cumul_moyen": _r4(_mean([float(p["coupes_rases_patron_cumulees"]) for p in pts])),
            "tuiles_en_jeu_moyen": _r4(_mean([float(p["tuiles_en_jeu"]) for p in pts])),
            "tuiles_enracinees_moyen": _r4(_mean([float(p["tuiles_enracinees"]) for p in pts])),
            "marge_eveil_moyenne": _r4(_mean([float(p["marge_eveil"]["marge_eveil_arbres"]) for p in pts])),
            "marge_sommeil_moyenne": _r4(_mean([float(p["marge_sommeil"]["marge_sommeil_arbres"]) for p in pts])),
        }
        if any("rollout_score_moyen" in p for p in pts):
            row["rollout_score_moyen"] = _r4(
                _mean([float(p["rollout_score_moyen"]) for p in pts if "rollout_score_moyen" in p])
            )
            row["rollout_score_ecart_type_moyen"] = _r4(
                _mean([float(p["rollout_score_ecart_type"]) for p in pts if "rollout_score_ecart_type" in p])
            )
        rows.append(row)
    return rows


def run_dramaturgie_analysis(
    *,
    bot: str | AgentFactory = "B3_ATTENTIF",
    alt_bot: str | AgentFactory = "B4_EXPERT",
    n_tables: int | None = 8,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    seeds_per_start: int = 1,
    base_seed: int = 20261227,
    enable_tension: bool = False,
    rollouts_tension: int = 0,
    enable_turn3_replay: bool = False,
    rejeu_a_seeds: int = 8,
    max_score_ratio: float | None = None,
    config_overrides: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Lance la sonde de tension et/ou le rejeu contrefactuel du Tour 3 sur un lot de tables."""
    if not enable_tension and not enable_turn3_replay:
        raise ValueError(
            "Aucun diagnostic activé : passe enable_tension=True et/ou enable_turn3_replay=True."
        )
    if seeds_per_start <= 0:
        raise ValueError(f"seeds_per_start doit être >= 1 (reçu {seeds_per_start})")

    main_f = resolve_agent_factory(bot)
    alt_f = resolve_agent_factory(alt_bot)
    starts = select_starts(n_tables=n_tables, difficulties=difficulties, n_players=n_players)

    all_traces: list[list[dict[str, Any]]] = []
    replays: list[dict[str, Any]] = []
    n_games = 0
    for circle, diff in starts:
        for rep_idx in range(seeds_per_start):
            sc_seed = derived_seed("dram_sc", base_seed, circle.circle_id, diff, rep_idx)
            b_seed = derived_seed("dram_bot", base_seed, circle.circle_id, diff, rep_idx)
            sc = GameScenario.generate(sc_seed)
            st = GameState(
                make_game_config(circle, diff, config_overrides, continue_after_triomphe=True)
            )
            _, data = instrument_single_game(
                st,
                sc,
                main_f,
                bot_seed=b_seed,
                enable_tension=enable_tension,
                rollouts_tension=rollouts_tension,
                enable_turn3_replay=enable_turn3_replay,
                rejeu_a_seeds=rejeu_a_seeds,
                alt_agent_factory=alt_f,
                max_score_ratio=max_score_ratio,
                probe_seed=base_seed,
            )
            if enable_tension:
                all_traces.append(data["tension"])
            if data["turn3_replay"] is not None:
                entry = {
                    "circle_id": circle.circle_id,
                    "n_players": circle.n_players,
                    "difficulty": diff,
                    **data["turn3_replay"],
                }
                replays.append(entry)
            n_games += 1

    replay_summary: dict[str, Any] | None = None
    if enable_turn3_replay:
        if replays:
            n_rep = len(replays)
            n_saved = sum(1 for r in replays if r["rejeu_b"]["coeur_sauve"])
            replay_summary = {
                "n_parties_diagnostiquees": n_rep,
                "prob_coeur_tombe_rejeu_a_moyenne": _r4(
                    _mean([float(r["rejeu_a"]["prob_coeur_tombe"]) for r in replays])
                ),
                "delta_arbres_rejeu_a_moyen": _r4(
                    _mean([float(r["rejeu_a"]["delta_arbres_moyen"]) for r in replays])
                ),
                "taux_sauvetage_coeur_rejeu_b_pct": _r4(100.0 * float(n_saved) / float(n_rep)),
                "delta_arbres_recuperables_rejeu_b_moyen": _r4(
                    _mean([float(r["rejeu_b"]["delta_arbres_recuperables"]) for r in replays])
                ),
                "cas": replays,
            }
        else:
            replay_summary = {
                "n_parties_diagnostiquees": 0,
                "prob_coeur_tombe_rejeu_a_moyenne": None,
                "delta_arbres_rejeu_a_moyen": None,
                "taux_sauvetage_coeur_rejeu_b_pct": None,
                "delta_arbres_recuperables_rejeu_b_moyen": None,
                "cas": [],
            }

    return {
        "schema": "c2-dramaturgie-v1",
        "bot": bot if isinstance(bot, str) else "custom_agent",
        "alt_bot": alt_bot if isinstance(alt_bot, str) else "custom_alt_agent",
        "n_games": n_games,
        "enable_tension": bool(enable_tension),
        "rollouts_tension": int(rollouts_tension),
        "enable_turn3_replay": bool(enable_turn3_replay),
        "rejeu_a_seeds": int(rejeu_a_seeds),
        "tension_par_etape": _aggregate_tension(all_traces) if enable_tension else [],
        "rejeu_tour3": replay_summary,
    }


def render_dramaturgie_markdown(report: dict[str, Any]) -> str:
    """Rend le rapport de dramaturgie (tension + rejeu Tour 3) en Markdown."""
    lines = [
        f"### Sonde de dramaturgie — `{report['bot']}` ({report['n_games']} parties)",
        "",
    ]
    if report["enable_tension"]:
        lines.extend(
            [
                "#### Tension par tour et étape",
                "| Tour | Jalon | Arbres | Souches | CR Cœur | Tuiles jeu/enrac. | Marge Éveil | Marge Sommeil |",
                "|---:|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for row in report["tension_par_etape"]:
            lines.append(
                f"| {row['tour']} | `{row['jalon']}` | {row['arbres_debout_moyen']:.2f} | "
                f"{row['souches_moyen']:.2f} | {row['coupes_rases_coeur_cumul_moyen']:.2f} | "
                f"{row['tuiles_en_jeu_moyen']:.2f}/{row['tuiles_enracinees_moyen']:.2f} | "
                f"{row['marge_eveil_moyenne']:+.2f} | {row['marge_sommeil_moyenne']:+.2f} |"
            )
        lines.append("")

    rt3 = report.get("rejeu_tour3")
    if rt3 is not None:
        lines.append(f"#### Rejeu contrefactuel du Tour 3 (bot alternatif : `{report['alt_bot']}`)")
        if rt3["n_parties_diagnostiquees"] == 0:
            lines.append("Aucune partie n'a déclenché le diagnostic (aucune Coupe rase de Cœur ni filtre cible atteint).")
        else:
            lines.extend(
                [
                    f"- Parties diagnostiquées : `{rt3['n_parties_diagnostiquees']}`",
                    f"- Rejeu A (rebrassage T3–T7, R={report['rejeu_a_seeds']}) : P(Cœur tombe) = `{rt3['prob_coeur_tombe_rejeu_a_moyenne']:.3f}`, Δarbres = `{rt3['delta_arbres_rejeu_a_moyen']:+.3f}`",
                    f"- Rejeu B (même aléa, `{report['alt_bot']}`) : sauvetage Cœur = `{rt3['taux_sauvetage_coeur_rejeu_b_pct']:.1f}%`, Δarbres récupérables = `{rt3['delta_arbres_recuperables_rejeu_b_moyen']:+.3f}`",
                ]
            )
    return "\n".join(lines)
