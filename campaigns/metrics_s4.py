"""Métriques S4 : saveur des décisions, triptyque pluri-tours & anatomie du Silence."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace as dataclass_replace
from typing import Any

from bots import (
    DEFAULT_WEIGHTS,
    HeuristicParameterizedAgent,
    ObjectiveMode,
    PhaseSplitAgent,
    SearchReferenceAgent,
    ValueWeights,
    brier_score,
    evaluate_state,
    make_agent,
    predict_machine_column_probs,
    sample_belief_worlds,
)
from campaigns.metrics_s3 import (
    GameSample,
    _r4,
    alternating_difficulties,
    simulate_game_sample,
)
from campaigns.stats import paired_delta_stats
from engine.assises import CircleSpec
from engine.catalog import (
    ALL_TILE_IDS,
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.core import (
    Action,
    Agent,
    apply_concertation_choice,
    init_concertation_stepper,
    list_legal_wave_actions,
    play_game,
    query_concertation_decision,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.regles import compute_final_scoring
from engine.rng import PIECE_KIND_MACHINE, BagPiece, GameScenario
from engine.state import (
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameState,
    PlayerObservation,
    RayonObs,
)

FLAVOR_COSMETIQUE = "CHOIX_COSMETIQUE"
FLAVOR_TENTATION = "TENTATION_COURTE_VUE"
FLAVOR_EVIDENCE = "EVIDENCE"
FLAVOR_DILEMME = "VRAI_DILEMME"
FLAVOR_CLASSES: tuple[str, ...] = (
    FLAVOR_COSMETIQUE,
    FLAVOR_TENTATION,
    FLAVOR_EVIDENCE,
    FLAVOR_DILEMME,
)

MYOPIC_WEIGHTS: ValueWeights = ValueWeights(
    machine_dist_weight=0.0,
    machine_on_dr_penalty=0.0,
    last_tree_ray_bonus=0.0,
    zero_tree_ray_penalty=0.0,
    single_tree_ray_penalty=0.0,
    anneau_on_active_machine=0.0,
    piege_ahead_machine=0.0,
    piege_behind_machine=0.0,
    captif_out_of_bag=0.0,
    insecte_en_foret=0.0,
    infiltre_in_bag=0.0,
    mini_tuile_in_bag=0.0,
    covered_palet_bonus=0.0,
    reve_progress=0.0,
    active_gardien_bonus=0.0,
    active_nid_bonus=0.0,
    active_reve_bonus=0.0,
    rooted_gardien_bonus=0.0,
    rooted_reve_bonus=0.0,
    rooted_nid_bonus=0.0,
    percee_trace_penalty=0.0,
    triomphe_progress_family=0.0,
    triomphe_bonus_base=0.0,
    seuil_hit_bonus=0.0,
    excess_symbol_bonus=0.0,
    vigil_extra_pawn_bonus=0.0,
    active_backed_souche_weight=0.0,
    early_souche_buffer_weight=0.0,
    residual_souche_weight=0.0,
    sanctuary_ready_bonus=0.0,
    reve_ahead_of_night_bonus=0.0,
)


def evaluate_state_myopic(state: GameState) -> float:
    """Évaluation strictement myope (fin du tour courant, rem_f = 0, zéro ressource future)."""
    return float(compute_final_scoring(state).score_final)


def classify_decision_flavor(
    q_full: Mapping[Any, float],
    q_myopic: Mapping[Any, float],
    *,
    eps_cos: float = 0.15,
    tau_dom: float = 1.25,
    tau_trap: float = 0.35,
) -> tuple[str, float, float, float]:
    """Classe une décision en 4 catégories exclusives : (classe, spread, delta_12, myopic_regret)."""
    if len(q_full) < 2:
        return (FLAVOR_COSMETIQUE, 0.0, 0.0, 0.0)
    vals_full = sorted((float(v) for v in q_full.values()), reverse=True)
    best_full = vals_full[0]
    second_full = vals_full[1]
    worst_full = vals_full[-1]
    spread = best_full - worst_full
    delta_12 = best_full - second_full
    best_myopic_act = max(q_myopic.keys(), key=lambda a: (float(q_myopic[a]), float(q_full[a])))
    myopic_regret = best_full - float(q_full[best_myopic_act])

    if spread < eps_cos:
        return (FLAVOR_COSMETIQUE, spread, delta_12, myopic_regret)
    if myopic_regret >= tau_trap:
        return (FLAVOR_TENTATION, spread, delta_12, myopic_regret)
    if delta_12 >= tau_dom:
        return (FLAVOR_EVIDENCE, spread, delta_12, myopic_regret)
    return (FLAVOR_DILEMME, spread, delta_12, myopic_regret)


def _new_flavor_bucket() -> dict[str, Any]:
    return {
        "n": 0,
        "counts": {k: 0 for k in FLAVOR_CLASSES},
        "spread_sum": 0.0,
        "delta_12_sum": 0.0,
        "myopic_regret_sum": 0.0,
    }


def _record_flavor(
    bucket: dict[str, Any],
    cls: str,
    spread: float,
    delta_12: float,
    myopic_regret: float,
) -> None:
    bucket["n"] += 1
    bucket["counts"][cls] += 1
    bucket["spread_sum"] += spread
    bucket["delta_12_sum"] += delta_12
    bucket["myopic_regret_sum"] += myopic_regret


def _finalize_flavor_bucket(bucket: dict[str, Any], extra: dict[str, Any] | None = None) -> dict[str, Any]:
    n = int(bucket["n"])
    if n == 0:
        out: dict[str, Any] = {
            "n_decisions": 0,
            "shares_pct": {k: 0.0 for k in FLAVOR_CLASSES},
            "mean_spread": 0.0,
            "mean_delta_12": 0.0,
            "mean_myopic_regret": 0.0,
        }
    else:
        inv = 1.0 / float(n)
        out = {
            "n_decisions": n,
            "shares_pct": {
                k: _r4(100.0 * float(bucket["counts"][k]) * inv)
                for k in FLAVOR_CLASSES
            },
            "mean_spread": _r4(bucket["spread_sum"] * inv),
            "mean_delta_12": _r4(bucket["delta_12_sum"] * inv),
            "mean_myopic_regret": _r4(bucket["myopic_regret_sum"] * inv),
        }
    if extra:
        out.update(extra)
    return out


def _eval_open_state_pair(sim: GameState) -> tuple[float, float]:
    """Retourne (Q_full, Q_myopic) depuis le même état résolu fin de tour."""
    return (
        evaluate_state(sim, ObjectiveMode.EQUILIBRE, DEFAULT_WEIGHTS, 0.65),
        evaluate_state_myopic(sim),
    )


def _dedup_accalmie_choices(choices: Sequence[Action]) -> list[Action]:
    seen: set[tuple[Any, ...]] = set()
    out: list[Action] = []
    for a in choices:
        if a[0] == "ENRACINER":
            k: tuple[Any, ...] = ("ENRACINER", str(a[1]))
        elif a[0] == "INFILTRER":
            k = ("INFILTRER",)
        elif a[0] == "TENDRE_PIEGE":
            k = ("TENDRE_PIEGE", a[3], int(a[4]), int(a[5]))
        else:
            k = (str(a[0]),)
        if k not in seen:
            seen.add(k)
            out.append(a)
    return out


def run_decision_flavor_probe(
    circles: Sequence[CircleSpec],
    *,
    difficulties: Sequence[str],
    base_seed: int = 410000,
    n_worlds: int = 3,
    max_wave_cands: int = 6,
    samples_per_game_cap: int = 12,
    bga_pauses_by_tile_ref: Mapping[str, float] | None = None,
    disable_triomphe: bool = False,
) -> dict[str, Any]:
    """Qualification à information constante de la saveur des choix par étape et par tuile (S4-A)."""
    stages = ("2.V1", "2.V2", "2.DE_OISEAUX", "3_CONSTRUCTIONS", "4A_ENGAGEMENT", "5A_ACCALMIE")
    by_stage: dict[str, dict[str, Any]] = {s: _new_flavor_bucket() for s in stages}
    by_tile: dict[str, dict[str, Any]] = {t: _new_flavor_bucket() for t in ALL_TILE_IDS}
    search_helper = SearchReferenceAgent(
        bot_seed=base_seed,
        n_worlds=n_worlds,
        max_wave_cands=max_wave_cands,
        beam_width=4,
        n_next_scenarios=0,
        partner_reasoning=1,
    )
    fast_ag = search_helper._partner

    g_idx = 0
    for circle in circles:
        for diff in difficulties:
            sc = GameScenario.generate(base_seed + g_idx * 19)
            st = GameState(
                GameConfig(
                    peuples=circle.peuples,
                    difficulty=diff,
                    disable_triomphe=disable_triomphe,
                )
            )
            ag = make_agent("B3_ATTENTIF", bot_seed=base_seed + g_idx * 29)
            g_idx += 1
            sampled_this_game = 0

            while st.result is None and sampled_this_game < samples_per_game_cap:
                run_step1_ecoute(st, sc)
                cfg = st.config
                n = cfg.n_players
                st.etape = "2_POSE"
                st.wave1_available = [st.hands[s] >= 1 for s in range(n)]
                st.wave2_available = [st.hands[s] >= 2 for s in range(n)]

                # 2.V1
                st.wave = 1
                w1_seats = [s for s in cfg.universal_seats if st.wave1_available[s]]
                if w1_seats and sampled_this_game < samples_per_game_cap:
                    seat = w1_seats[st.tour % len(w1_seats)]
                    leg = list_legal_wave_actions(st, seat, wave=1)
                    if len(leg) >= 2:
                        obs = st.make_observation(seat)
                        cands = search_helper._preselect_wave_candidates(obs, leg, wave=1)
                        if len(cands) >= 2:
                            worlds = sample_belief_worlds(
                                obs, n_worlds=n_worlds, bot_seed=base_seed + g_idx, partner_reasoning=1
                            )
                            tot_a = sum(wt for _, wt in worlds) or 1.0
                            qf: dict[Action, float] = {}
                            qm: dict[Action, float] = {}
                            for act in cands:
                                vf = vm = 0.0
                                for w, alpha in worlds:
                                    sim = w.clone_fast()
                                    subs = {seat: act}
                                    for os_i in cfg.universal_seats:
                                        if os_i != seat and sim.hands[os_i] >= 1:
                                            subs[os_i] = search_helper._fast_partner_wave_action(sim, os_i, wave=1)
                                    resolve_wave_simultaneous(sim, subs, wave=1)
                                    sim.wave = 0
                                    from engine.core import _reveal_and_apply_toucan

                                    _reveal_and_apply_toucan(sim)
                                    run_step3_constructions(sim, fast_ag)
                                    run_step4a_engagement(sim, fast_ag)
                                    run_step4b_assaut(sim)
                                    ef, em = _eval_open_state_pair(sim)
                                    vf += (alpha / tot_a) * ef
                                    vm += (alpha / tot_a) * em
                                qf[act] = vf
                                qm[act] = vm
                            cls, sp, d12, reg = classify_decision_flavor(qf, qm)
                            _record_flavor(by_stage["2.V1"], cls, sp, d12, reg)
                            sampled_this_game += 1
                # Jouer Vague 1 normalement (y compris éventuelle Mini-Tuile supplémentaire)
                w1_obs = st.make_observations_for_seats(w1_seats)
                w1_subs = {
                    s: ag.choose_wave_action(w1_obs[s], list_legal_wave_actions(st, s, wave=1), wave=1)
                    for s in w1_seats
                }
                extra_sub_w1: tuple[str, int, Action] | None = None
                for tid_l in cfg.active_tiles:
                    ts_l = st.tiles[tid_l]
                    if ts_l.lent_mini_to_seat is not None and ts_l.lent_mini_in_hand:
                        h_s = ts_l.lent_mini_to_seat
                        leg_ex = tuple(
                            a
                            for a in list_legal_wave_actions(st, h_s, wave=1)
                            if not (
                                a[0] == "TUILE"
                                and st.tiles[str(a[1])].status == STATUS_EN_REPOUSSE
                            )
                        )
                        prev_a = w1_subs.get(h_s)
                        if prev_a is not None:
                            if prev_a[0] == "FORET" and bool(prev_a[3]):
                                leg_ex = tuple(a for a in leg_ex if not (a[0] == "FORET" and bool(a[3])))
                            elif prev_a[0] == "TUILE" and bool(prev_a[2]):
                                leg_ex = tuple(a for a in leg_ex if not (a[0] == "TUILE" and bool(a[2])))
                        if leg_ex:
                            extra_sub_w1 = (
                                tid_l,
                                h_s,
                                ag.choose_wave_action(st.make_observation(h_s), leg_ex, wave=1),
                            )
                        break
                resolve_wave_simultaneous(st, w1_subs, wave=1, extra_mini_submission=extra_sub_w1)

                # 2.V2
                st.wave = 2
                w2_seats = [s for s in cfg.universal_seats if st.wave2_available[s]]
                if w2_seats and sampled_this_game < samples_per_game_cap:
                    seat = w2_seats[st.tour % len(w2_seats)]
                    leg2 = list_legal_wave_actions(st, seat, wave=2)
                    if len(leg2) >= 2:
                        obs2 = st.make_observation(seat)
                        cands2 = search_helper._preselect_wave_candidates(obs2, leg2, wave=2)
                        if len(cands2) >= 2:
                            worlds2 = sample_belief_worlds(
                                obs2, n_worlds=n_worlds, bot_seed=base_seed + g_idx, partner_reasoning=1
                            )
                            tot_a2 = sum(wt for _, wt in worlds2) or 1.0
                            qf2: dict[Action, float] = {}
                            qm2: dict[Action, float] = {}
                            for act in cands2:
                                vf = vm = 0.0
                                for w, alpha in worlds2:
                                    sim = w.clone_fast()
                                    subs = {seat: act}
                                    for os_i in cfg.universal_seats:
                                        if os_i != seat and sim.hands[os_i] >= 1:
                                            subs[os_i] = search_helper._fast_partner_wave_action(sim, os_i, wave=2)
                                    resolve_wave_simultaneous(sim, subs, wave=2)
                                    sim.wave = 0
                                    from engine.core import _reveal_and_apply_toucan

                                    _reveal_and_apply_toucan(sim)
                                    run_step3_constructions(sim, fast_ag)
                                    run_step4a_engagement(sim, fast_ag)
                                    run_step4b_assaut(sim)
                                    ef, em = _eval_open_state_pair(sim)
                                    vf += (alpha / tot_a2) * ef
                                    vm += (alpha / tot_a2) * em
                                qf2[act] = vf
                                qm2[act] = vm
                            cls, sp, d12, reg = classify_decision_flavor(qf2, qm2)
                            _record_flavor(by_stage["2.V2"], cls, sp, d12, reg)
                            sampled_this_game += 1
                # Jouer Vague 2 + dé Oiseaux normalement
                so = cfg.seat_of("OISEAUX")
                w2_all_obs = list(w2_seats)
                need_o = False
                if so is not None:
                    sd_o = st.seat_draws[so]
                    if (
                        sd_o.drawn_piece is not None
                        and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
                        and len(sd_o.dice) == 2
                    ):
                        need_o = True
                        if so not in w2_all_obs:
                            w2_all_obs.append(so)
                obs_map2 = st.make_observations_for_seats(w2_all_obs)
                w2_subs = {
                    s: ag.choose_wave_action(obs_map2[s], list_legal_wave_actions(st, s, wave=2), wave=2)
                    for s in w2_seats
                }
                if need_o and so is not None:
                    sd_o = st.seat_draws[so]
                    assert sd_o.drawn_piece is not None
                    if sd_o.dice[0] != sd_o.dice[1] and sampled_this_game < samples_per_game_cap:
                        worlds_o = sample_belief_worlds(
                            obs_map2[so], n_worlds=min(2, n_worlds), bot_seed=base_seed + g_idx, partner_reasoning=1
                        )
                        tot_ao = sum(wt for _, wt in worlds_o) or 1.0
                        qfo: dict[int, float] = {}
                        qmo: dict[int, float] = {}
                        for idx_d in (0, 1):
                            vf = vm = 0.0
                            for w, alpha in worlds_o:
                                sim = w.clone_fast()
                                sim_o = sim.seat_draws[so]
                                sim_o.kept_die = sd_o.dice[idx_d]
                                sim_o.discarded_die = sd_o.dice[1 - idx_d]
                                sim.wave = 0
                                from engine.core import _reveal_and_apply_toucan

                                _reveal_and_apply_toucan(sim)
                                run_step3_constructions(sim, fast_ag)
                                run_step4a_engagement(sim, fast_ag)
                                run_step4b_assaut(sim)
                                ef, em = _eval_open_state_pair(sim)
                                vf += (alpha / tot_ao) * ef
                                vm += (alpha / tot_ao) * em
                            qfo[idx_d] = vf
                            qmo[idx_d] = vm
                        cls, sp, d12, reg = classify_decision_flavor(qfo, qmo)
                        _record_flavor(by_stage["2.DE_OISEAUX"], cls, sp, d12, reg)
                        sampled_this_game += 1
                    pick_i = ag.choose_oiseaux_die(obs_map2[so], sd_o.drawn_piece, (sd_o.dice[0], sd_o.dice[1]))
                    sd_o.kept_die = sd_o.dice[pick_i]
                    sd_o.discarded_die = sd_o.dice[1 - pick_i]
                resolve_wave_simultaneous(st, w2_subs, wave=2)
                st.wave = 0
                from engine.core import _reveal_and_apply_toucan

                _reveal_and_apply_toucan(st)

                # Étapes 3, 4.A et 5.A via stepper
                st.etape = "3_CONSTRUCTIONS"
                init_concertation_stepper(st, "3_CONSTRUCTIONS")
                dec = query_concertation_decision(st)
                while dec is not None:
                    stage_key = (
                        "3_CONSTRUCTIONS"
                        if st.etape in ("3_CONSTRUCTIONS", "5B_MENAGE")
                        else ("4A_ENGAGEMENT" if st.etape == "4A_ENGAGEMENT" else "5A_ACCALMIE")
                    )
                    choices_eval: Sequence[Any]
                    if dec.callback_kind == "ORDER":
                        choices_eval = (dec.order_items, tuple(reversed(dec.order_items)))
                    elif dec.callback_kind == "ACCALMIE":
                        choices_eval = _dedup_accalmie_choices(dec.choices)[:8]
                    else:
                        choices_eval = dec.choices[:8]

                    if len(choices_eval) >= 2 and sampled_this_game < samples_per_game_cap:
                        qf_d: dict[Any, float] = {}
                        qm_d: dict[Any, float] = {}
                        for ch_ev in choices_eval:
                            sim = st.clone_fast()
                            nxt = apply_concertation_choice(sim, ch_ev)
                            for _ in range(16):
                                if nxt is None or (
                                    st.etape not in ("5A_ACCALMIE", "5B_MENAGE")
                                    and sim.etape in ("5A_ACCALMIE", "5B_MENAGE")
                                ):
                                    break
                                pick = (
                                    nxt.order_items
                                    if nxt.callback_kind == "ORDER"
                                    else nxt.choices[0]
                                )
                                nxt = apply_concertation_choice(sim, pick)
                            if sim.etape not in ("5A_ACCALMIE", "5B_MENAGE"):
                                run_step4b_assaut(sim)
                            ef, em = _eval_open_state_pair(sim)
                            qf_d[ch_ev] = ef
                            qm_d[ch_ev] = em
                        cls, sp, d12, reg = classify_decision_flavor(qf_d, qm_d)
                        _record_flavor(by_stage[stage_key], cls, sp, d12, reg)
                        if dec.tile_id and dec.tile_id in by_tile:
                            _record_flavor(by_tile[dec.tile_id], cls, sp, d12, reg)
                        sampled_this_game += 1

                    obs_d = st.make_observation(dec.seat)
                    if dec.callback_kind == "ORDER":
                        chosen: Any = ag.choose_order(obs_d, dec.context, dec.order_items)
                    elif dec.callback_kind == "OPTION":
                        chosen = ag.choose_option(obs_d, dec.context, dec.tile_id, dec.choices)
                    else:
                        chosen = ag.choose_accalmie_action(obs_d, dec.choices)
                    dec = apply_concertation_choice(st, chosen)

                res_5a = st.triomphe_snapshot
                if res_5a is None:
                    run_step5b_menage_ou_decompte(st)
                else:
                    break

    by_stage_out = {s: _finalize_flavor_bucket(b) for s, b in by_stage.items()}
    by_tile_out: dict[str, Any] = {}
    for tid in ALL_TILE_IDS:
        extra: dict[str, Any] = {}
        if bga_pauses_by_tile_ref is not None:
            extra["bga_seq_pauses_per_game"] = _r4(bga_pauses_by_tile_ref.get(tid, 0.0))
        by_tile_out[tid] = _finalize_flavor_bucket(by_tile[tid], extra=extra)
    return {
        "thresholds": {"eps_cos": 0.15, "tau_dom": 1.25, "tau_trap": 0.35},
        "by_stage": by_stage_out,
        "by_tile": by_tile_out,
    }


def run_horizon_comparison_probe(
    circles: Sequence[CircleSpec],
    *,
    difficulties: Sequence[str],
    base_seed: int = 420000,
    fast_smoke: bool = False,
    disable_triomphe: bool = False,
) -> dict[str, Any]:
    """Prime à la prévoyance (S4-B Horizon) sur Famille B et Famille A à tirages couplés."""
    b_full: list[float] = []
    b_myop: list[float] = []
    a_full: list[float] = []
    a_myop: list[float] = []
    nw_a = 1 if fast_smoke else 3
    mc_a = 3 if fast_smoke else 6
    bw_a = 2 if fast_smoke else 5

    idx = 0
    for circle in circles:
        for diff in difficulties:
            sc_seed = base_seed + idx * 13
            b_seed = base_seed + idx * 23
            idx += 1

            sb_f = simulate_game_sample(
                circle,
                diff,
                lambda s: HeuristicParameterizedAgent(
                    bot_seed=s, horizon=5, partner_reasoning=2, tile_knowledge=1.0
                ),
                scenario_seed=sc_seed,
                bot_seed=b_seed,
                disable_triomphe=disable_triomphe,
            )
            sb_m = simulate_game_sample(
                circle,
                diff,
                lambda s: HeuristicParameterizedAgent(
                    bot_seed=s, horizon=0, partner_reasoning=2, tile_knowledge=1.0
                ),
                scenario_seed=sc_seed,
                bot_seed=b_seed,
                disable_triomphe=disable_triomphe,
            )
            b_full.append(sb_f.t7_score_pct)
            b_myop.append(sb_m.t7_score_pct)

            sa_f = simulate_game_sample(
                circle,
                diff,
                lambda s: SearchReferenceAgent(
                    bot_seed=s, n_worlds=nw_a, max_wave_cands=mc_a, beam_width=bw_a, n_next_scenarios=1
                ),
                scenario_seed=sc_seed,
                bot_seed=b_seed,
                disable_triomphe=disable_triomphe,
            )
            sa_m = simulate_game_sample(
                circle,
                diff,
                lambda s: SearchReferenceAgent(
                    bot_seed=s,
                    n_worlds=nw_a,
                    max_wave_cands=mc_a,
                    beam_width=bw_a,
                    n_next_scenarios=0,
                    weights=MYOPIC_WEIGHTS,
                ),
                scenario_seed=sc_seed,
                bot_seed=b_seed,
                disable_triomphe=disable_triomphe,
            )
            a_full.append(sa_f.t7_score_pct)
            a_myop.append(sa_m.t7_score_pct)

    def _pack(full_v: list[float], myop_v: list[float]) -> dict[str, Any]:
        n = len(full_v)
        if n == 0:
            return {
                "n_pairs": 0,
                "full_mean_pct": 0.0,
                "myopic_mean_pct": 0.0,
                "delta_pt": 0.0,
                "delta_ci95_pt": None,
                "p_value": None,
                "prob_superiority_pct": None,
            }
        mf = sum(full_v) / float(n)
        mm = sum(myop_v) / float(n)
        paired = paired_delta_stats(
            [f - m for f, m in zip(full_v, myop_v, strict=True)]
        )
        return {
            "n_pairs": n,
            "full_mean_pct": _r4(mf),
            "myopic_mean_pct": _r4(mm),
            "delta_pt": _r4(mf - mm),
            "delta_ci95_pt": paired["ci95"],
            "p_value": paired["p_value"],
            "prob_superiority_pct": paired["prob_superiority_pct"],
        }

    return {
        "family_b_h5_vs_h0": _pack(b_full, b_myop),
        "family_a_search_vs_myopic": _pack(a_full, a_myop),
    }


def aggregate_rupture_lifecycle(samples: Sequence[GameSample]) -> dict[str, Any]:
    """Destin longitudinal de tous les projets entamés par famille et par tuile (S4-B Rupture)."""
    by_tile: dict[str, Any] = {}
    fam_acc: dict[str, dict[str, float]] = {
        f: {
            "games": 0.0,
            "opened": 0.0,
            "built_same_turn": 0.0,
            "built_later": 0.0,
            "abandoned": 0.0,
            "invest_pawns": 0.0,
            "active_turns": 0.0,
            "demounts": 0.0,
            "activations_when_built": 0.0,
            "built_cnt": 0.0,
        }
        for f in (FAMILLE_GARDIEN, FAMILLE_REVE, FAMILLE_NID)
    }

    for tid in ALL_TILE_IDS:
        fam = CATALOG_30_TILES[tid].famille
        # Nombre exact de parties où la tuile était présente sur la table
        present_games = [
            s
            for s in samples
            if (
                CATALOG_30_TILES[tid].gouverneur in s.peuples
                and CATALOG_30_TILES[tid].voisin in s.peuples
                and abs(
                    s.peuples.index(CATALOG_30_TILES[tid].gouverneur)
                    - s.peuples.index(CATALOG_30_TILES[tid].voisin)
                )
                in (1, s.n_players - 1)
            )
        ]
        n_pres = len(present_games)
        opened = 0
        same_turn = 0
        later = 0
        abandoned = 0
        invest_sum = 0
        active_turns_sum = 0
        demount_sum = 0
        acts_when_built = 0
        built_cnt = 0

        for s in present_games:
            fi = dict(s.tile_first_invest_turn).get(tid)
            bt = dict(s.tile_built_turn).get(tid)
            rt = dict(s.tile_rooted_turn).get(tid)
            inv_p = dict(s.tile_invest_pawns_total).get(tid, 0)
            dm = dict(s.tile_demount_count).get(tid, 0)
            ac = dict(s.tile_activations).get(tid, 0)
            if fi is not None or bt is not None:
                opened += 1
                invest_sum += inv_p
                if bt is None:
                    abandoned += 1
                elif fi is not None and bt == fi:
                    same_turn += 1
                else:
                    later += 1
            if bt is not None:
                built_cnt += 1
                end_t = rt if rt is not None else s.t7_score_final * 0 + 7
                active_turns_sum += max(0, end_t - bt)
                acts_when_built += ac
            demount_sum += dm

        np_f = float(n_pres) if n_pres > 0 else 1.0
        op_f = float(opened) if opened > 0 else 1.0
        bl_f = float(built_cnt) if built_cnt > 0 else 1.0
        by_tile[tid] = {
            "famille": fam,
            "n_games_present": n_pres,
            "open_rate_pct": _r4(100.0 * opened / np_f) if n_pres else 0.0,
            "built_same_turn_pct": _r4(100.0 * same_turn / op_f) if opened else 0.0,
            "built_later_pct": _r4(100.0 * later / op_f) if opened else 0.0,
            "abandoned_never_built_pct": _r4(100.0 * abandoned / op_f) if opened else 0.0,
            "mean_invest_pawns": _r4(invest_sum / op_f) if opened else 0.0,
            "mean_active_turns": _r4(active_turns_sum / bl_f) if built_cnt else 0.0,
            "demount_rate_pct": _r4(100.0 * demount_sum / bl_f) if built_cnt else 0.0,
            "mean_activations_when_built": _r4(acts_when_built / bl_f) if built_cnt else 0.0,
        }
        fa = fam_acc[fam]
        fa["games"] += n_pres
        fa["opened"] += opened
        fa["built_same_turn"] += same_turn
        fa["built_later"] += later
        fa["abandoned"] += abandoned
        fa["invest_pawns"] += invest_sum
        fa["active_turns"] += active_turns_sum
        fa["demounts"] += demount_sum
        fa["activations_when_built"] += acts_when_built
        fa["built_cnt"] += built_cnt

    by_family: dict[str, Any] = {}
    for fam, fa in fam_acc.items():
        gf = fa["games"] if fa["games"] > 0 else 1.0
        of = fa["opened"] if fa["opened"] > 0 else 1.0
        bf = fa["built_cnt"] if fa["built_cnt"] > 0 else 1.0
        by_family[fam] = {
            "open_rate_pct": _r4(100.0 * fa["opened"] / gf) if fa["games"] else 0.0,
            "built_same_turn_pct": _r4(100.0 * fa["built_same_turn"] / of) if fa["opened"] else 0.0,
            "built_later_pct": _r4(100.0 * fa["built_later"] / of) if fa["opened"] else 0.0,
            "abandoned_never_built_pct": _r4(100.0 * fa["abandoned"] / of) if fa["opened"] else 0.0,
            "mean_invest_pawns": _r4(fa["invest_pawns"] / of) if fa["opened"] else 0.0,
            "mean_active_turns": _r4(fa["active_turns"] / bf) if fa["built_cnt"] else 0.0,
            "demount_rate_pct": _r4(100.0 * fa["demounts"] / bf) if fa["built_cnt"] else 0.0,
            "mean_activations_when_built": _r4(fa["activations_when_built"] / bf) if fa["built_cnt"] else 0.0,
        }

    return {"by_family": by_family, "by_tile": by_tile}


class _RigidPreRevealAgent:
    """Évalue les décisions de Concertation en masquant les track_col fraîchement révélés en 2.D.

    Certaines décisions n'existent que grâce aux jetons révélés (capture de l'Anaconda, Étouffement
    du Jaguar ou de l'Activiste…). Le bot qui les simule à partir de l'observation masquée n'y
    retrouve pas la décision qu'on lui pose, et sa simulation lève une erreur. Le joueur rigide,
    qui ne voit pas ces jetons, prend alors la première option qui agit, ou l'ordre tel quel :
    c'est un choix à l'aveugle. Sans cette reprise, la sonde s'arrêtait dès qu'un bot bâtissait ces
    tuiles (répétition du pré-tir, 23 déc. 2026).
    """

    def __init__(self, inner: Agent) -> None:
        self.inner = inner

    @staticmethod
    def _mask_obs(obs: PlayerObservation) -> PlayerObservation:
        masked_rayons: list[RayonObs] = []
        for r in obs.rayons:
            ab = dataclass_replace(r.abatteuse, track_col=0)
            bu = dataclass_replace(r.bulldozer, track_col=0)
            masked_rayons.append(dataclass_replace(r, abatteuse=ab, bulldozer=bu))
        return dataclass_replace(obs, rayons=tuple(masked_rayons))

    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        return self.inner.choose_wave_action(obs, legal_actions, wave=wave)

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]
    ) -> int:
        return self.inner.choose_oiseaux_die(obs, piece, dice)

    def choose_order(
        self, obs: PlayerObservation, context: str, items: tuple[str, ...]
    ) -> tuple[str, ...]:
        try:
            return self.inner.choose_order(self._mask_obs(obs), context, items)
        except ValueError:
            return items

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        try:
            return self.inner.choose_option(self._mask_obs(obs), context, tile_id, options)
        except ValueError:
            agissent = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
            return agissent[0] if agissent else options[0]

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        return self.inner.choose_accalmie_action(self._mask_obs(obs), legal_actions)


def _has_uncovered_critical_threat_after_2d(st: GameState) -> bool:
    cfg = st.config
    for rs in cfg.universal_seats:
        ray = st.rayons[rs]
        if ray.est_rase:
            continue
        dr = ray.dernier_rempart() or 0
        pat = st.patron_ray == rs
        for m in (ray.abatteuse, ray.bulldozer):
            if m.track_col <= 0 or m.retiree or m.anneaux >= 1:
                continue
            tac = st.tactic_at(m.track_col)
            pos = m.pos
            for _ in range(max(0, tac.avance)):
                nxt = next(
                    (r for r in range(pos + 1, 6) if ray.parcel(r).est_boisee_non_couverte),
                    None,
                )
                if nxt is None or (dr and nxt > dr):
                    break
                pos = nxt
            p = ray.parcel(pos)
            if p.piege:
                continue
            seuil = max(1, p.chiffre_grave + tac.mod_seuil)
            cur_def = len(p.defenseurs) + p.insectes + (1 if p.duel else 0)
            if (pat or pos == 5) and cur_def < seuil:
                return True
    return False


def run_flexibility_probe(
    circles: Sequence[CircleSpec],
    *,
    difficulties: Sequence[str],
    base_seed: int = 430000,
    max_events: int = 24,
    disable_triomphe: bool = False,
) -> dict[str, Any]:
    """Rebond à l'ouverture des paravents (S4-B Flexibilité) : flexible vs rigid_pre_reveal."""
    tree_deltas: list[float] = []
    pivot_decisions = 0
    total_decisions = 0
    idx = 0
    for circle in circles:
        for diff in difficulties:
            if len(tree_deltas) >= max_events:
                break
            sc = GameScenario.generate(base_seed + idx * 17)
            b_seed = base_seed + idx * 37
            idx += 1
            st = GameState(
                GameConfig(
                    peuples=circle.peuples,
                    difficulty=diff,
                    continue_after_triomphe=True,
                    disable_triomphe=disable_triomphe,
                )
            )
            ag_norm = make_agent("B3_ATTENTIF", bot_seed=b_seed)
            while st.result is None and len(tree_deltas) < max_events:
                run_step1_ecoute(st, sc)
                run_step2_pose_et_revelation(st, ag_norm)
                if _has_uncovered_critical_threat_after_2d(st):
                    st_flex = st.clone()
                    st_rig = st.clone()
                    ag_flex = make_agent("B3_ATTENTIF", bot_seed=b_seed + 500)
                    ag_rig = _RigidPreRevealAgent(make_agent("B3_ATTENTIF", bot_seed=b_seed + 500))

                    # Mesurer le taux de pivot sur les choix de Concertation du tour courant
                    choices_flex: list[Any] = []
                    choices_rig: list[Any] = []
                    st_f_spy = st.clone()
                    st_r_spy = st.clone()
                    init_concertation_stepper(st_f_spy, "3_CONSTRUCTIONS")
                    init_concertation_stepper(st_r_spy, "3_CONSTRUCTIONS")
                    df = query_concertation_decision(st_f_spy)
                    while df is not None:
                        od = st_f_spy.make_observation(df.seat)
                        ch = (
                            ag_flex.choose_order(od, df.context, df.order_items)
                            if df.callback_kind == "ORDER"
                            else (
                                ag_flex.choose_option(od, df.context, df.tile_id, df.choices)
                                if df.callback_kind == "OPTION"
                                else ag_flex.choose_accalmie_action(od, df.choices)
                            )
                        )
                        choices_flex.append(ch)
                        df = apply_concertation_choice(st_f_spy, ch)
                    dr = query_concertation_decision(st_r_spy)
                    while dr is not None:
                        od = st_r_spy.make_observation(dr.seat)
                        ch = (
                            ag_rig.choose_order(od, dr.context, dr.order_items)
                            if dr.callback_kind == "ORDER"
                            else (
                                ag_rig.choose_option(od, dr.context, dr.tile_id, dr.choices)
                                if dr.callback_kind == "OPTION"
                                else ag_rig.choose_accalmie_action(od, dr.choices)
                            )
                        )
                        choices_rig.append(ch)
                        dr = apply_concertation_choice(st_r_spy, ch)
                    for cf, cr in zip(choices_flex, choices_rig, strict=False):
                        total_decisions += 1
                        if cf != cr:
                            pivot_decisions += 1

                    # Comparer le score de fin de partie (à suite identique)
                    for sim_t, ag_t in ((st_flex, ag_flex), (st_rig, ag_rig)):
                        run_step3_constructions(sim_t, ag_t)
                        run_step4a_engagement(sim_t, ag_t)
                        run_step4b_assaut(sim_t)
                        r5a = run_step5a_accalmie(sim_t, ag_t)
                        if r5a is None:
                            r5b = run_step5b_menage_ou_decompte(sim_t)
                            if r5b is None:
                                play_game(
                                    sim_t,
                                    sc,
                                    make_agent("B3_ATTENTIF", bot_seed=b_seed + 700),
                                    check_invariants=False,
                                )
                    if st_flex.result is not None and st_rig.result is not None:
                        tree_deltas.append(
                            float(st_flex.result.score_final - st_rig.result.score_final)
                        )
                    break
                run_step3_constructions(st, ag_norm)
                run_step4a_engagement(st, ag_norm)
                run_step4b_assaut(st)
                if run_step5a_accalmie(st, ag_norm) is not None:
                    break
                if run_step5b_menage_ou_decompte(st) is not None:
                    break

    return {
        "n_events": len(tree_deltas),
        "total_concertation_decisions": total_decisions,
        "pivot_rate_pct": _r4(100.0 * pivot_decisions / float(total_decisions))
        if total_decisions > 0
        else 0.0,
        "mean_net_trees_gain": _r4(sum(tree_deltas) / float(len(tree_deltas)))
        if tree_deltas
        else 0.0,
    }


def run_silence_anatomy_probe(
    circles: Sequence[CircleSpec],
    baseline_samples: Sequence[GameSample],
    *,
    difficulties: Sequence[str],
    base_seed: int = 440000,
    fast_smoke: bool = False,
    disable_triomphe: bool = False,
) -> dict[str, Any]:
    """Anatomie du Silence (S4-C) : PhaseSplit, Brier W2, empreinte silencieuse par tuile et collisions."""
    # 1) Décomposition Silence vs Concertation via PhaseSplitAgent + H1_PARAVENTS_OUVERTS
    split_keys = (
        "B1_S__B1_C",
        "B1_S__B3_C",
        "B3_S__B1_C",
        "B3_S__B3_C",
        "B3_S__B4_C",
        "H1_OPEN",
    )
    split_scores: dict[str, list[float]] = {k: [] for k in split_keys}
    nw_brier = 4 if fast_smoke else 12
    diffs_by_idx = alternating_difficulties(circles, difficulties)
    for i, circle in enumerate(circles):
        diff = diffs_by_idx[i]
        sc_seed = base_seed + i * 11
        b_seed = base_seed + i * 23
        factories: dict[str, Any] = {
            "B1_S__B1_C": lambda s: PhaseSplitAgent(make_agent("B1_DEBUTANT", bot_seed=s), make_agent("B1_DEBUTANT", bot_seed=s)),
            "B1_S__B3_C": lambda s: PhaseSplitAgent(make_agent("B1_DEBUTANT", bot_seed=s), make_agent("B3_ATTENTIF", bot_seed=s)),
            "B3_S__B1_C": lambda s: PhaseSplitAgent(make_agent("B3_ATTENTIF", bot_seed=s), make_agent("B1_DEBUTANT", bot_seed=s)),
            "B3_S__B3_C": lambda s: PhaseSplitAgent(make_agent("B3_ATTENTIF", bot_seed=s), make_agent("B3_ATTENTIF", bot_seed=s)),
            "B3_S__B4_C": (
                (lambda s: PhaseSplitAgent(make_agent("B3_ATTENTIF", bot_seed=s), SearchReferenceAgent(bot_seed=s, n_worlds=1, max_wave_cands=3, beam_width=2, n_next_scenarios=0)))
                if fast_smoke
                else (lambda s: PhaseSplitAgent(make_agent("B3_ATTENTIF", bot_seed=s), make_agent("B4_EXPERT", bot_seed=s)))
            ),
            "H1_OPEN": (
                (lambda s: SearchReferenceAgent(bot_seed=s, n_worlds=1, max_wave_cands=3, beam_width=2, n_next_scenarios=0, partner_reasoning=2))
                if fast_smoke
                else (lambda s: make_agent("H1_PARAVENTS_OUVERTS", bot_seed=s))
            ),
        }
        for k in split_keys:
            smp = simulate_game_sample(
                circle,
                diff,
                factories[k],
                scenario_seed=sc_seed,
                bot_seed=b_seed,
                open_paravents_bound=(k == "H1_OPEN"),
                disable_triomphe=disable_triomphe,
            )
            split_scores[k].append(smp.t7_score_pct)

    # 2) Score de Brier en Vague 2 (partner_reasoning=0 vs 1 vs avec tentative_wave2)
    brier_p0: list[float] = []
    brier_p1: list[float] = []
    brier_tent: list[float] = []
    tile_w1_tot: dict[str, int] = {t: 0 for t in ALL_TILE_IDS}
    tile_w1_chg: dict[str, int] = {t: 0 for t in ALL_TILE_IDS}
    tile_w2_tot: dict[str, int] = {t: 0 for t in ALL_TILE_IDS}
    tile_w2_chg: dict[str, int] = {t: 0 for t in ALL_TILE_IDS}

    ag_b3 = make_agent("B3_ATTENTIF", bot_seed=base_seed + 7)
    for i, circle in enumerate(circles):
        sc = GameScenario.generate(base_seed + 900 + i * 17)
        st = GameState(
            GameConfig(
                peuples=circle.peuples,
                difficulty=diffs_by_idx[i],
                disable_triomphe=disable_triomphe,
            )
        )
        # Tour 2 après avoir construit quelques tuiles en Tour 1
        run_step1_ecoute(st, sc)
        run_step2_pose_et_revelation(st, ag_b3)
        run_step3_constructions(st, ag_b3)
        run_step4a_engagement(st, ag_b3)
        run_step4b_assaut(st)
        if run_step5a_accalmie(st, ag_b3) is not None:
            continue
        if run_step5b_menage_ou_decompte(st) is not None:
            continue
        run_step1_ecoute(st, sc)
        cfg = st.config
        st.wave = 1
        w1_subs: dict[int, Action] = {}
        for s in cfg.universal_seats:
            if st.hands[s] >= 1:
                leg1 = list_legal_wave_actions(st, s, wave=1)
                obs1 = st.make_observation(s)
                a1 = ag_b3.choose_wave_action(obs1, leg1, wave=1)
                w1_subs[s] = a1
                # Empreinte silencieuse W1 pour chaque tuile active non neutralisée
                if len(leg1) >= 2:
                    for tid in cfg.active_tiles:
                        obs1_n = dataclass_replace(
                            obs1,
                            tiles=tuple(
                                dataclass_replace(t, is_neutralized=True) if t.tile_id == tid else t
                                for t in obs1.tiles
                            ),
                        )
                        a1_n = ag_b3.choose_wave_action(obs1_n, leg1, wave=1)
                        tile_w1_tot[tid] += 1
                        if a1_n != a1:
                            tile_w1_chg[tid] += 1
        extra_sub_sil: tuple[str, int, Action] | None = None
        for tid_l in cfg.active_tiles:
            ts_l = st.tiles[tid_l]
            if ts_l.lent_mini_to_seat is not None and ts_l.lent_mini_in_hand:
                h_s = ts_l.lent_mini_to_seat
                leg_ex = tuple(
                    a
                    for a in list_legal_wave_actions(st, h_s, wave=1)
                    if not (
                        a[0] == "TUILE"
                        and st.tiles[str(a[1])].status == STATUS_EN_REPOUSSE
                    )
                )
                prev_a = w1_subs.get(h_s)
                if prev_a is not None:
                    if prev_a[0] == "FORET" and bool(prev_a[3]):
                        leg_ex = tuple(a for a in leg_ex if not (a[0] == "FORET" and bool(a[3])))
                    elif prev_a[0] == "TUILE" and bool(prev_a[2]):
                        leg_ex = tuple(a for a in leg_ex if not (a[0] == "TUILE" and bool(a[2])))
                if leg_ex:
                    extra_sub_sil = (
                        tid_l,
                        h_s,
                        ag_b3.choose_wave_action(st.make_observation(h_s), leg_ex, wave=1),
                    )
                break
        resolve_wave_simultaneous(st, w1_subs, wave=1, extra_mini_submission=extra_sub_sil)

        st.wave = 2
        w2_seats = [s for s in cfg.universal_seats if st.hands[s] >= 1]
        if w2_seats:
            obs2_map = st.make_observations_for_seats(w2_seats)
            w2_subs = {
                s: ag_b3.choose_wave_action(obs2_map[s], list_legal_wave_actions(st, s, wave=2), wave=2)
                for s in w2_seats
            }
            seat0 = w2_seats[0]
            obs0 = obs2_map[seat0]
            brier_p0.append(
                brier_score(
                    predict_machine_column_probs(obs0, partner_reasoning=0, n_worlds=nw_brier, seed=base_seed + i),
                    st,
                )
            )
            brier_p1.append(
                brier_score(
                    predict_machine_column_probs(obs0, partner_reasoning=1, n_worlds=nw_brier, seed=base_seed + i),
                    st,
                )
            )
            tent_tup = tuple((s, w2_subs[s]) for s in cfg.universal_seats if s in w2_subs)
            obs0_tent = dataclass_replace(obs0, tentative_wave2=tent_tup)
            brier_tent.append(
                brier_score(
                    predict_machine_column_probs(obs0_tent, partner_reasoning=1, n_worlds=nw_brier, seed=base_seed + i),
                    st,
                )
            )
            for s in w2_seats:
                leg2 = list_legal_wave_actions(st, s, wave=2)
                if len(leg2) >= 2:
                    obs2 = obs2_map[s]
                    a2 = w2_subs[s]
                    for tid in cfg.active_tiles:
                        obs2_n = dataclass_replace(
                            obs2,
                            tiles=tuple(
                                dataclass_replace(t, is_neutralized=True) if t.tile_id == tid else t
                                for t in obs2.tiles
                            ),
                        )
                        a2_n = ag_b3.choose_wave_action(obs2_n, leg2, wave=2)
                        tile_w2_tot[tid] += 1
                        if a2_n != a2:
                            tile_w2_chg[tid] += 1

    # 3) Bilan collisions / replis / Tambour / orphelins sur baseline_samples
    nb = float(len(baseline_samples)) if baseline_samples else 1.0
    collisions_w1 = sum(s.wave_tile_collisions[0] for s in baseline_samples) / nb
    collisions_w2 = sum(s.wave_tile_collisions[1] for s in baseline_samples) / nb
    evicted_w1 = sum(s.wave_evicted_pawns[0] for s in baseline_samples) / nb
    evicted_w2 = sum(s.wave_evicted_pawns[1] for s in baseline_samples) / nb
    tamb_ev_w1 = sum(s.wave_tambour_evictions[0] for s in baseline_samples) / nb
    tamb_ev_w2 = sum(s.wave_tambour_evictions[1] for s in baseline_samples) / nb
    orphans = sum(s.orphan_build_pawns for s in baseline_samples) / nb

    silent_footprint = {
        tid: {
            "silent_shift_w1_pct": _r4(100.0 * tile_w1_chg[tid] / float(tile_w1_tot[tid]))
            if tile_w1_tot[tid] > 0
            else 0.0,
            "silent_shift_w2_pct": _r4(100.0 * tile_w2_chg[tid] / float(tile_w2_tot[tid]))
            if tile_w2_tot[tid] > 0
            else 0.0,
        }
        for tid in ALL_TILE_IDS
    }

    return {
        "phase_split_t7_score_pct": {
            k: _r4(sum(v) / float(len(v))) if v else 0.0
            for k, v in split_scores.items()
        },
        "brier_wave2": {
            "n_obs": len(brier_p0),
            "partner_reasoning_0": _r4(sum(brier_p0) / float(len(brier_p0))) if brier_p0 else 0.0,
            "partner_reasoning_1": _r4(sum(brier_p1) / float(len(brier_p1))) if brier_p1 else 0.0,
            "with_tentative_wave2": _r4(sum(brier_tent) / float(len(brier_tent))) if brier_tent else 0.0,
        },
        "collisions_and_orphans_per_game": {
            "wave1_collisions": _r4(collisions_w1),
            "wave2_collisions": _r4(collisions_w2),
            "wave1_evicted_pawns": _r4(evicted_w1),
            "wave2_evicted_pawns": _r4(evicted_w2),
            "wave1_tambour_evictions": _r4(tamb_ev_w1),
            "wave2_tambour_evictions": _r4(tamb_ev_w2),
            "orphan_build_pawns": _r4(orphans),
        },
        "tile_silent_footprint": silent_footprint,
    }
