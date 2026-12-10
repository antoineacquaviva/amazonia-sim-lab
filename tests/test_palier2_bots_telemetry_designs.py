"""Tests unitaires Palier 2 (V8.0) : Télémétrie, Bots B1/B2/B_Course/B_Prepa isolés et Plans/Micro-Forks."""

from __future__ import annotations

import engine.effects  # noqa: F401
from bots.belief_and_ticks import (
    build_belief_summary,
    compute_private_urgency,
    order_seats_by_tick_and_urgency,
    resolve_step2_full_with_ticks,
)
from bots.heuristic_engine import (
    ALL_ACTIVE_RESOURCES,
    choose_b1,
    choose_b2,
    count_active_laws_from_obs,
    get_economie_catalog,
    play_game_b1,
    play_game_b2,
    play_game_b_course,
    play_game_b_prepa,
    score_target_b1,
    score_target_b2,
)
from campaigns.designs import (
    MANDATORY_6_CIRCLES,
    aggregate_micro_forks,
    enumerate_394_oriented_assises,
    inter_block_ci95,
    paired_mirror_blocks,
    run_micro_fork_on_config,
    sequential_halving_select,
)
from engine.core_engine import (
    DEC_ECLOSION_NID_4_3A,
    apply_choice,
    resolve_single_machine_attack,
    step_until_decision,
)
from engine.primitives import DecisionRequest
from engine.state import (
    CARD_SABOTAGE,
    FACE_DEFINITIF,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    STEP_2_1_DEF1,
    STEP_4_3_ESSAIM,
    STEP_5_1_ATTACKS,
    GameConfig,
    GameState,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker


# ---------------------------------------------------------------------------
# 1. Isolation stricte de B1 et B2 sous paravent fermé (exigence explicite M11.1)
# ---------------------------------------------------------------------------
def test_b1_and_b2_strict_isolation_under_closed_paravents() -> None:
    cfg = GameConfig(n_players=4, mode=2, peuples=("M", "R", "O", "H"), exp_seed=202602, rep_id=9)
    s_a = GameState(cfg)
    req_a = step_until_decision(s_a)
    assert isinstance(req_a, DecisionRequest)
    assert s_a.paravents_ouverts is False

    s_b = s_a.clone()
    decideur = req_a.decideur

    # Modifier radicalement les mains et dés cachés de TOUS les voisins dans s_b
    for offset in (1, 2, 3):
        nb = (decideur + offset) % cfg.n_players
        s_a.set_player_hand(nb, CARD_SABOTAGE, 0, 0, 0, 0)
        s_b.set_player_hand(nb, machine_card_code(decideur, MACHINE_BULLDOZER), 6, 6, 6, 0)

    req_b = step_until_decision(s_b)
    assert isinstance(req_b, DecisionRequest)

    obs_a = s_a.get_observation(decideur)
    obs_b = s_b.get_observation(decideur)
    assert obs_a == obs_b
    bel_a = build_belief_summary(obs_a, cfg)
    bel_b = build_belief_summary(obs_b, cfg)
    assert bel_a == bel_b
    assert compute_private_urgency(obs_a, cfg, bel_a) == compute_private_urgency(obs_b, cfg, bel_b)
    assert choose_b1(s_a, req_a) == choose_b1(s_b, req_b)
    assert choose_b2(s_a, req_a) == choose_b2(s_b, req_b)


# ---------------------------------------------------------------------------
# 2. Ticks 1..3 : Émetteur Sabotage au Tick 1, zéro biais siège 0, arrêt révision 2.2
# ---------------------------------------------------------------------------
def test_ticks_sabotage_altruist_tick1_zero_seat0_bias_and_early_stop() -> None:
    cfg = GameConfig(
        n_players=4, mode=2, peuples=("M", "R", "O", "H"), exp_seed=4242, rep_id=3, rules_preset="V8_1"
    )
    state = GameState(cfg)
    while state.step < STEP_2_1_DEF1:
        r_s1 = step_until_decision(state)
        assert isinstance(r_s1, DecisionRequest)
        if state.step >= STEP_2_1_DEF1:
            break
        apply_choice(state, r_s1.options[0])

    state.set_player_hand(2, CARD_SABOTAGE, 0, 0, 0, 0)
    obs2 = state.get_observation(2)
    tick2, u2 = compute_private_urgency(obs2, cfg, build_belief_summary(obs2, cfg))
    assert tick2 == 1
    assert u2 >= 0.84

    # Vérifier l'absence de biais de siège 0 lorsque tous les sièges ont exactement la même urgence
    first_winners = [0, 0, 0, 0]
    for rep in range(120):
        c_rep = GameConfig(n_players=4, mode=1, exp_seed=777, rep_id=rep, rules_preset="V8_1")
        ordered = order_seats_by_tick_and_urgency(
            [(0, 2, 0.50), (1, 2, 0.50), (2, 2, 0.50), (3, 2, 0.50)],
            c_rep,
            tour=1,
            sous_etape=211,
        )
        first_winners[ordered[0]] += 1
    for cnt in first_winners:
        assert 15 <= cnt <= 45, f"Biais détecté dans le bris d'égalité PRNG : {first_winners}"

    # Vérifier l'arrêt immédiat en 2.2 quand epsilon_base est très élevé (0 mouvement en passe 1)
    stats = resolve_step2_full_with_ticks(
        state, score_target_b2, k_max_passes=4, epsilon_base=1e6
    )
    assert stats["passes_executed"] == 1
    assert stats["revision_moves"] == 0
    assert state.step > STEP_2_1_DEF1


# ---------------------------------------------------------------------------
# 3. B1 (bruit softmax), B2 (Campement T1 vs T8) & postures B_Course / B_Prepa V8
# ---------------------------------------------------------------------------
def test_b1_softmax_b2_campement_decay_and_v8_postures() -> None:
    econ = get_economie_catalog()
    assert len(econ) == 30
    seen_res = {
        tok
        for node in econ.values()
        for tok in (*node.inputs_requis, *node.outputs_produits)
        if tok.startswith("RES_")
    }
    assert seen_res <= set(ALL_ACTIVE_RESOURCES)
    assert "RES_APPRENTISSAGE" not in seen_res

    cfg_zero_law = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=9192, rep_id=1, rules_preset="V8_1"
    )
    st_zero = GameState(cfg_zero_law)
    assert count_active_laws_from_obs(st_zero.get_observation(0), cfg_zero_law) == 0
    assert score_target_b1.softmax_tau > 0.0
    over_det = play_game_b1(GameState(cfg_zero_law), tau_b1=0.0)
    over_noisy = play_game_b1(GameState(cfg_zero_law), tau_b1=120.0)
    over_course = play_game_b_course(GameState(cfg_zero_law))
    over_prepa = play_game_b_prepa(GameState(cfg_zero_law))
    for ov in (over_det, over_noisy, over_course, over_prepa):
        assert 1 <= ov.tour_fin <= 8

    # B2 : Le Campement (Sabotage) fortement valorisé au Tour 1 vs faiblement au Tour 8
    cfg_sab = GameConfig(
        n_players=4, mode=2, peuples=("M", "R", "O", "H"), exp_seed=303, rules_preset="V8_1"
    )
    st_t1 = GameState(cfg_sab)
    st_t1.set_player_hand(0, CARD_SABOTAGE, 0, 0, 0, 0)
    st_t1.place_defender_depot(1, 0, FACE_DEFINITIF)
    st_t8 = st_t1.clone()
    st_t8.tour = 8

    obs_t1 = st_t1.get_observation(0)
    obs_t8 = st_t8.get_observation(0)
    sc_sab_t1 = score_target_b2(obs_t1, cfg_sab, build_belief_summary(obs_t1, cfg_sab), ("DEPOT",), False)
    sc_sab_t8 = score_target_b2(obs_t8, cfg_sab, build_belief_summary(obs_t8, cfg_sab), ("DEPOT",), False)
    assert sc_sab_t1 > sc_sab_t8 + 40.0


# ---------------------------------------------------------------------------
# 4. Capteurs cognitifs et physiques V8 de engine/telemetry.py
# ---------------------------------------------------------------------------
def test_telemetry_cognitive_sensors_and_v80_summary() -> None:
    cfg = GameConfig(
        n_players=4,
        mode=2,
        peuples=("M", "R", "O", "I"),
        exp_seed=5150,
    )
    state = GameState(cfg)
    trk = TelemetryTracker()

    # 1) Éclosion Temps 3a : chaque Insecte produit et posé consomme >= 1 op physique
    state.set_parcel_nid(3, 2, 1)
    state.place_defender_foret(3, 0, 3, 2, FACE_DEFINITIF)
    state.step = STEP_4_3_ESSAIM
    req_m1 = step_until_decision(state, telemetry=trk)
    assert isinstance(req_m1, DecisionRequest)
    assert req_m1.decision_type == DEC_ECLOSION_NID_4_3A
    ops_before_move = trk.total_physical_ops
    ins_before_p3 = state.get_parcel_insectes(3, 3)
    apply_choice(state, ("PONDRE_RESERVE", 3, 3), telemetry=trk)
    assert trk.total_physical_ops - ops_before_move >= 1
    assert state.get_parcel_insectes(3, 3) == ins_before_p3 + 1

    # 2) Interruptions mid-combat sur la piste des Gardiens V8 (TRIG_PARADE = 5, TRIG_ALERTE = 6)
    state.set_gardien_at_case(5, 1, tilted=False)
    state.set_gardien_at_case(6, 4, tilted=False)
    state.step = STEP_5_1_ATTACKS
    state.set_machine_pos_status(1, MACHINE_ABATTEUSE, 1, MACHINE_STATUS_NORMAL)
    state.place_defender_foret(0, 0, 1, 1, FACE_DEFINITIF)  # Seuil 1 sur p=1 -> Parade (5)
    resolve_single_machine_attack(state, 1, MACHINE_ABATTEUSE, 1, telemetry=trk)
    while state._continuation:
        r_c = step_until_decision(state, telemetry=trk)
        if isinstance(r_c, DecisionRequest):
            apply_choice(state, r_c.options[0], telemetry=trk)
        else:
            break

    # 3) Partie complète B2 en Mode 2 avec télémétrie V8 active (mem_debt == 0, m11_1 == 0)
    trk_game = TelemetryTracker()
    over_b2 = play_game_b2(GameState(cfg), telemetry=trk_game)
    s_game = trk_game.summary()
    v80_game = trk_game.v80_summary()
    assert 1 <= over_b2.tour_fin <= 8
    assert s_game.mem_debt_score == 0
    assert v80_game.m11_1_violations == 0
    assert s_game.fiddliness_ratio > 0.0
    assert s_game.turns_measured == over_b2.tour_fin


# ---------------------------------------------------------------------------
# 5. Plans expérimentaux (394 assises orientées, blocs miroirs & Micro-Forks)
# ---------------------------------------------------------------------------
def test_394_oriented_assises_paired_mirror_blocks_and_unbiased_micro_fork() -> None:
    assises_394 = enumerate_394_oriented_assises()
    assert len(assises_394) == 394

    blocks = paired_mirror_blocks(blocks_per_n=3, reps_per_side=3, exp_seed=202611)
    assert len(blocks) >= 12

    all_orientations_in_blocks: set[tuple[str, ...]] = set()
    for blk in blocks:
        assert len(blk.rep_ids) == 3
        assert blk.peuples[0] == blk.mirror_peuples[0]
        all_orientations_in_blocks.add(blk.peuples)
        all_orientations_in_blocks.add(blk.mirror_peuples)

    for cid, req_circle in MANDATORY_6_CIRCLES:
        rotations = {req_circle[i:] + req_circle[:i] for i in range(len(req_circle))}
        assert rotations & all_orientations_in_blocks, f"Cercle obligatoire manquant : {cid}"

    mean_v, se_v, hw_v = inter_block_ci95([0.62, 0.65, 0.60, 0.68, 0.64])
    assert 0.60 < mean_v < 0.68 and se_v > 0.0 and hw_v > se_v

    recs = []
    for rep in range(3):
        cfg_mf = GameConfig(
            n_players=4,
            mode=2,
            peuples=("M", "R", "H", "I"),
            exp_seed=8080,
            rep_id=rep,
        )
        mf = run_micro_fork_on_config(
            cfg_mf, target_tour=2, is_b2=True, n_selection_rollouts=2, n_eval_rollouts=3
        )
        assert mf is not None
        assert mf.tour_anchor == 2
        assert -1.0 <= mf.delta_v_negociation <= 1.0
        assert -1.0 <= mf.c_prive <= 1.0
        assert -1.0 <= mf.rho_delta <= 1.0
        recs.append(mf)

    agg = aggregate_micro_forks(recs)
    assert agg.n_anchors == 3

    kept = sequential_halving_select({0: 0.71, 1: 0.52, 2: 0.69, 3: 0.48})
    assert kept == (0, 2)
