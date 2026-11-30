"""Tests de non-régression de la consolidation v7.0 (Audits externes 1 & 2)."""

from __future__ import annotations

import json
import warnings
from pathlib import Path
from typing import Any

import engine.effects  # noqa: F401
from bots.b2_rollouts import determinize_state_from_obs
from bots.belief_and_ticks import (
    build_belief_summary,
    resolve_step2_full_with_ticks,
    select_best_vigie_target,
)
from bots.bot_b0 import choose_b0
from bots.bot_b3_rh import choose_b3
from bots.heuristic_engine import _score_effect_option, choose_b2, score_target_b2
from campaigns.digest_builder import write_digest_and_prompt_files
from campaigns.reporting import build_executive_digest
from campaigns.v70_reglette_comparison import build_v70_reglette_comparison
from engine.core_engine import (
    DEC_ENRACINEMENT_6_1,
    DEC_OISEAU_CHOIX_JETON_1_1,
    _advance_continuation,
    _advance_main_step,
    _set_active_telemetry,
    apply_choice,
    apply_oiseau_vigie_choice,
    step_until_decision,
    sweep_gardiens,
)
from engine.primitives import (
    HOOK_3_2_OUVERTURE_REVE,
    GameOver,
    dispatch_hook,
)
from engine.state import (
    CARD_NONE,
    DUEL_TERRITOIRE_TENU,
    FACE_DEFINITIF,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    PROFIL_A_V7,
    STEP_1_2_DEAL,
    STEP_2_1_DEF1,
    STEP_3_1_CONSTRUCT,
    STEP_3_2_REVEAL,
    STEP_6_1_ENRACINEMENT,
    TILE_R_BASE,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    VIGIE_KIND_RANK,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker


def _mk(
    peuples: tuple[str, ...] = ("H", "E", "M", "R", "O", "I"),
    *,
    seed: int = 7100,
    tour: int = 2,
) -> GameState:
    cfg = GameConfig(
        n_players=len(peuples),
        mode=4,
        peuples=peuples,
        reglette_profile=PROFIL_A_V7,
        exp_seed=seed,
        rep_id=1,
    )
    st = GameState(cfg)
    st.tour = tour
    st.step = STEP_3_2_REVEAL
    return st


def _score_req(st: GameState, req: Any) -> dict[Any, float]:
    obs = st.get_observation(req.decideur)
    belief = build_belief_summary(obs, st.cfg)
    return {
        opt: _score_effect_option(obs, st.cfg, belief, req, opt, is_b2=True)
        for opt in req.options
    }


def test_b2_score_effect_option_matches_engine_option_shapes() -> None:
    """Contrat moteur <-> B2 : `_score_effect_option` différencie les vraies formes d'options v7.0 sans repli muet."""
    # 1. G3_MOVE_DEF : (seat, def_idx, r_dst, p_dst, carry_duel)
    st_g3 = _mk()
    assert TRIG_PIEGEAGE in GARDIEN_ALLOWED_ICONS["G3"]
    st_g3.set_gardien_at_case(TRIG_PIEGEAGE, 3, tilted=False)
    r_m = st_g3.cfg.seat_of_peuple("M")
    assert r_m is not None
    st_g3.place_defender_foret(r_m, 0, r_m, 2, FACE_DEFINITIF, couche=False)
    st_g3.light_trigger(TRIG_PIEGEAGE)
    sweep_gardiens(st_g3)
    req_g3 = _advance_continuation(st_g3)
    assert req_g3 is not None and req_g3.context.get("effect_kind") == "G3_MOVE_DEF"
    sc_g3 = _score_req(st_g3, req_g3)
    non_pass_g3 = [v for k, v in sc_g3.items() if k != "PASSER"]
    assert non_pass_g3 and max(non_pass_g3) > 0.05

    # 2. G4_CHOOSE_MODE : "FLIP_DUEL_BOTH" > "REDRESSER" > 0.0 (avec Duel sur Territoire tenu)
    st_g4 = _mk()
    st_g4.set_gardien_at_case(TRIG_ALERTE, 4, tilted=False)
    st_g4.set_gardien_at_case(TRIG_PARADE, 1, tilted=True)
    st_g4.set_duel_state_at(r_m, 2, DUEL_TERRITOIRE_TENU)
    st_g4.place_defender_foret(0, 0, 0, 2, FACE_DEFINITIF, couche=True)
    st_g4.light_trigger(TRIG_ALERTE)
    sweep_gardiens(st_g4)
    req_g4 = _advance_continuation(st_g4)
    assert req_g4 is not None and req_g4.context.get("effect_kind") == "G4_CHOOSE_MODE"
    assert "FLIP_DUEL_BOTH" in req_g4.options
    sc_g4 = _score_req(st_g4, req_g4)
    assert sc_g4["FLIP_DUEL_BOTH"] > sc_g4.get("REDRESSER", 0.0) > 0.0

    # 3. G6_COOL_OR_BACK : ('REFROIDIR', 1, 1) bonifié quand la machine a déjà 1 Bleu (passage à 2 Bleus -> étouffement)
    st_g6 = _mk()
    st_g6.set_gardien_at_case(TRIG_PARADE, 6, tilted=False)
    apply_oiseau_vigie_choice(st_g6, (VIGIE_KIND_RAY, 1))
    st_g6.set_machine_pos_status(1, MACHINE_BULLDOZER, 3, MACHINE_STATUS_NORMAL)
    st_g6.set_machine_tokens(1, MACHINE_BULLDOZER, 1, 1)
    st_g6.light_trigger(TRIG_PARADE)
    sweep_gardiens(st_g6)
    req_g6 = _advance_continuation(st_g6)
    assert req_g6 is not None and req_g6.context.get("effect_kind") == "G6_COOL_OR_BACK"
    sc_g6 = _score_req(st_g6, req_g6)
    cool_opt = ("REFROIDIR", 1, MACHINE_BULLDOZER)
    back_opt = ("RECULER", 1, MACHINE_BULLDOZER)
    assert cool_opt in sc_g6 and sc_g6[cool_opt] > sc_g6[back_opt]

    # 4. G12_MOVE_TO_DISCARDED : entier `seat` scoré via `obs.discarded_die_of(seat)`
    st_g12 = _mk()
    st_g12.paravents_ouverts = True
    st_g12.set_gardien_at_case(TRIG_REVE, 12, tilted=False)
    st_g12.set_tactique_at_rank(4, TILE_R_BASE + 4)  # R4 défendu au rang 5
    st_g12.place_defender_reve_activation(0, 5, FACE_DEFINITIF, def_idx=0)
    st_g12.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 5, 2, 2)
    st_g12.light_trigger(TRIG_REVE)
    sweep_gardiens(st_g12)
    req_g12 = _advance_continuation(st_g12)
    assert req_g12 is not None and req_g12.context.get("effect_kind") == "G12_MOVE_TO_DISCARDED"
    assert 1 in req_g12.options
    sc_g12 = _score_req(st_g12, req_g12)
    assert sc_g12[1] > 0.25

    # 5. G13_DEPOT_OR_PARCEL & R3_JUMP_DEF
    st_g13 = _mk()
    st_g13.set_gardien_at_case(TRIG_INSECTE, 13, tilted=False)
    st_g13.place_defender_depot(0, 0, FACE_DEFINITIF)
    st_g13.light_trigger(TRIG_INSECTE)
    sweep_gardiens(st_g13)
    req_g13 = _advance_continuation(st_g13)
    assert req_g13 is not None and req_g13.context.get("effect_kind") == "G13_DEPOT_OR_PARCEL"
    sc_g13 = _score_req(st_g13, req_g13)
    assert sc_g13[("DEPOT",)] > 0.30

    st_r3 = _mk()
    st_r3.set_tactique_at_rank(0, TILE_R_BASE + 3)
    st_r3.place_defender_reve_activation(0, 1, FACE_DEFINITIF, def_idx=0)
    dispatch_hook(
        st_r3,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R3", "case": 1, "cancelled_seats": (), "defenders_on_reve": ((0, 0),)},
    )
    req_r3 = _advance_continuation(st_r3)
    assert req_r3 is not None and req_r3.context.get("effect_kind") == "R3_JUMP_DEF"
    sc_r3 = _score_req(st_r3, req_r3)
    non_pass_r3 = [v for k, v in sc_r3.items() if k != "PASSER"]
    assert non_pass_r3 and max(non_pass_r3) > 0.10


def test_b3_and_determinize_exact_deck_conservation_on_oiseau_draw() -> None:
    """Pendant DEC_OISEAU_CHOIX_JETON_1_1, la déterminisation exclut la 2e carte vue par O et conserve le sac."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("O", "H", "M", "R"),
        reglette_profile=PROFIL_A_V7,
        exp_seed=8080,
        rep_id=2,
    )
    st = GameState(cfg)
    st.tour = 1
    st.step = STEP_1_2_DEAL
    st.rebuild_and_shuffle_machine_deck(increment_reshuffle=False)
    total_cards_init = st.deck_len

    req = step_until_decision(st)
    assert not isinstance(req, GameOver)
    assert req.decision_type == DEC_OISEAU_CHOIX_JETON_1_1
    c1, c2 = int(req.options[0]), int(req.options[1])
    assert c1 != c2

    # Simuler la branche B3 où O garde c1 et exclut c2 du tirage adverse et du sac avant apply_choice
    sim = st.clone()
    sim.set_player_hand(0, c1, 0, 0, 0, 0)
    obs_o = sim.get_observation(0)
    det = determinize_state_from_obs(sim, obs_o, det_idx=0, excluded_other_cards=(c2,))

    rem_cards: list[int] = []
    probe = det.clone()
    while True:
        nxt = probe.draw_next_machine_card()
        if nxt == CARD_NONE:
            break
        rem_cards.append(nxt)
    hand_cards = [det.get_player_hand(s)[0] for s in range(4)]
    # `c2` (en attente d'être remise au sac par APPLY_OISEAU_CHOIX_JETON_1_1) a été soustraite exactement 1 fois
    assert len(rem_cards) + len(hand_cards) == total_cards_init - 1
    if 1 <= c2 <= 8:
        assert c2 not in rem_cards and c2 not in hand_cards[1:]

    chosen = choose_b3(st, req, n_determinizations=2, max_candidates=2, horizon_turns=1)
    assert chosen in req.options
    apply_choice(st, chosen)
    # Après retour de la carte non choisie au sac, le multi-ensemble total retrouve exactement `total_cards_init`
    probe_after = st.clone()
    rem_after: list[int] = []
    while True:
        nxt = probe_after.draw_next_machine_card()
        if nxt == CARD_NONE:
            break
        rem_after.append(nxt)
    hands_after = [st.get_player_hand(s)[0] for s in range(4)]
    assert len(rem_after) + len(hands_after) == total_cards_init


def test_select_best_vigie_target_jointly_evaluates_ranks_for_dreams() -> None:
    """`select_best_vigie_target` choisit un rang `(VIGIE_KIND_RANK, k)` quand R9 / Sommeil rendent ce rang optimal."""
    st = _mk(("H", "E", "O", "M"), tour=5)
    # R1 au rang 1, R2 au rang 2, R9 défendu au rang 5 -> viser le rang 3 (idx 2) fait glisser R9 de 2 rangs (5 -> 3) -> Sommeil 1-2-3 !
    st.set_tactique_at_rank(0, TILE_R_BASE + 1)
    st.set_tactique_at_rank(1, TILE_R_BASE + 2)
    st.set_tactique_at_rank(4, TILE_R_BASE + 9)
    st.place_defender_reve_activation(1, 5, FACE_DEFINITIF, def_idx=0)
    # Calmer toutes les machines en forêt pour isoler le levier onirique
    for r in range(4):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            st.set_machine_tokens(r, mt, 0, 2)

    obs_o = st.get_observation(2)
    belief_o = build_belief_summary(obs_o, st.cfg)
    kind, idx = select_best_vigie_target(obs_o, st.cfg, belief_o)
    assert kind == VIGIE_KIND_RANK
    assert idx == 2  # 0-based index du rang 3


def test_guardian_repousse_unlocked_at_turn_7_for_b2_and_b0() -> None:
    """Au Tour 7 (dernier ménage avant Tour 8), B2 et B0 autorisent la Repousse d'un Gardien rentable."""
    st = _mk(("M", "R", "H", "O"), tour=7)
    slot_g1 = st.find_lisiere_slot_by_tile_id("G1")  # [2] sur M
    assert slot_g1 is not None
    st.set_lisiere_tile_state(slot_g1, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_PARADE, 1, tilted=True)
    # Créer des Souches sur le rayon de M (siège 0) pour rentabiliser immédiatement le verso [2]
    st.set_parcel_arbres_souches(0, 2, 0, 2)
    st.set_parcel_arbres_souches(0, 3, 0, 2)
    st.step = STEP_6_1_ENRACINEMENT

    req = step_until_decision(st)
    assert not isinstance(req, GameOver)
    assert req.decision_type == DEC_ENRACINEMENT_6_1 and req.decideur == 0
    assert slot_g1 in req.options

    assert choose_b2(st, req) == slot_g1
    assert choose_b0(st, req) == slot_g1


def test_step2_ticks_vs_sequential_telemetry_parity() -> None:
    """Parité 1:1 des compteurs `total_player_decisions` et `total_physical_ops` sur l'Étape 2 (accessoires H, M, O inclus)."""
    cfg = GameConfig(
        n_players=6,
        mode=4,
        peuples=("H", "E", "M", "R", "O", "I"),
        reglette_profile=PROFIL_A_V7,
        exp_seed=9191,
        rep_id=4,
        max_revision_passes=0,
    )

    # Préparer le même état de départ juste à l'entrée de STEP_2_1_DEF1 (Tour 1 : Chaman H + Duel M + Vigie O)
    base = GameState(cfg)
    while base.step < STEP_2_1_DEF1:
        out = step_until_decision(base)
        assert not isinstance(out, GameOver)
        if base.step >= STEP_2_1_DEF1:
            break
        apply_choice(base, choose_b0(base, out))
    assert base.step == STEP_2_1_DEF1

    st_seq = base.clone()
    trk_seq = TelemetryTracker()
    while st_seq.step in (STEP_2_1_DEF1, 22):
        prev_t = _set_active_telemetry(trk_seq)
        try:
            req = _advance_continuation(st_seq) if st_seq._continuation else _advance_main_step(st_seq)
        finally:
            _set_active_telemetry(prev_t)
        if req is None:
            continue
        assert not isinstance(req, GameOver)
        apply_choice(st_seq, choose_b2(st_seq, req), telemetry=trk_seq)
    assert st_seq.step == STEP_3_1_CONSTRUCT

    st_tick = base.clone()
    trk_tick = TelemetryTracker()
    resolve_step2_full_with_ticks(
        st_tick,
        score_target_b2,
        k_max_passes=0,
        telemetry=trk_tick,
    )
    assert st_tick.step == STEP_3_1_CONSTRUCT

    assert trk_tick.total_player_decisions == trk_seq.total_player_decisions
    assert trk_tick.total_physical_ops == trk_seq.total_physical_ops


def test_digest_compaction_under_35kb_without_warning_and_strict_v70_metrics(tmp_path: Path) -> None:
    """Le digest exécutif v7.0 reste <= 34 Ko sans UserWarning ; `v70_reglette_comparison` sépare B3-B2 et calcule EB/P20/Acte 1."""
    fat_payload: dict[str, Any] = {
        "campaign_name": "dense_v70_check",
        "schema_version": "7.0.0",
        "totals": {"total_games": 10000, "mean_ratio_arbres": 0.65},
        "ockham_razor": {
            "v64_decision_audit": {
                "tile_effect_dilemmas": {
                    f"EFF_{i}": {"n": 300, "dominant_pct": 72.0, "is_false_dilemma": i == 0}
                    for i in range(40)
                },
                "flagged_false_dilemmas": {"total_flagged": 1, "internal": [], "tile_effects": ["EFF_0"]},
            }
        },
        "assises_197_summary": {
            "all_assises": [
                {"assise_key": f"N4-ASSISE{i:03d}", "n_games": 50, "pct_arbres": 62.5}
                for i in range(197)
            ],
            "worst_assises": [{"assise_key": "N3-HMI", "pct_arbres": 51.0}],
            "best_assises": [{"assise_key": "N6-HMEOIR", "pct_arbres": 77.0}],
        },
        "v70_reglette_comparison": {
            "schema_version": "7.0.0",
            "profiles_compared": ["PROFIL_A_V7"],
            "profiles": {"PROFIL_A_V7": {"reference_bot": "B2", "global_ref_bot": {"pct_arbres": 65.0}}},
        },
    }
    all_30_pairs = (
        [f"G{i}:A" for i in range(1, 16)]
        + [f"R{i}:A" for i in range(1, 11)]
        + [f"M{i}:A" for i in range(1, 6)]
    )
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        d_path, _p_path, full_dig = write_digest_and_prompt_files(
            "dense_v70_check",
            fat_payload,
            tested_tiles=all_30_pairs,
            digests_dir=tmp_path,
            legacy_data_copy=False,
            warn_budget=False,
        )
    user_warns = [w for w in caught if issubclass(w.category, UserWarning)]
    assert len(user_warns) == 0
    assert d_path.exists()
    exec_dig = build_executive_digest(full_dig, max_bytes=34_000)
    assert "v70_reglette_comparison" in exec_dig
    assert len(json.dumps(exec_dig, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) <= 34_000

    # Et le garde-fou UserWarning reste bien actif par défaut si max_bytes=1_000 (contrat unitaire)
    with warnings.catch_warnings(record=True) as caught_tiny:
        warnings.simplefilter("always")
        write_digest_and_prompt_files(
            "tiny_budget_check",
            fat_payload,
            tested_tiles=["G1:A"],
            digests_dir=tmp_path,
            legacy_data_copy=False,
            max_bytes=1_000,
        )
    assert any(issubclass(w.category, UserWarning) for w in caught_tiny)

    # 2. Validation des estimateurs v7.0 consolidés (zéro faux CVaR, P20, fin Acte 1, EB shrinkage, B3-B2 strict)
    rows_no_hist = [
        {
            "reglette_profile": "PROFIL_A_V7",
            "bot": "B2",
            "assise_key": "N3-HMI",
            "n_players": 3,
            "n_games": 4,
            "sum_ratio_arbres": 2.4,
            "sum_ratio_arbres_end_act1": 3.2,
        },
        {
            "reglette_profile": "PROFIL_A_V7",
            "bot": "B1",
            "assise_key": "N3-HMI",
            "n_players": 3,
            "n_games": 4,
            "sum_ratio_arbres": 2.0,
            "sum_ratio_arbres_end_act1": 3.0,
        },
    ]
    comp_no_hist = build_v70_reglette_comparison(rows_no_hist)
    assert comp_no_hist is not None
    pa_no_hist = comp_no_hist["profiles"]["PROFIL_A_V7"]
    # Sans histogramme ni liste par réplication : cvar20_pct reste None (aucun vecteur fictif à variance nulle)
    assert pa_no_hist["global_ref_bot"]["cvar20_pct"] is None
    assert pa_no_hist["global_ref_bot"]["mean_survival_end_act1_pct"] == 80.0
    # Sans B3 : planner_advantage_pts vaut None -> statut "NA" (jamais remplacé par B2 - B1)
    assert pa_no_hist["planner_advantage"]["evaluated_delta_pts"] is None
    assert pa_no_hist["planner_advantage"]["b2_minus_b1"] is not None
    assert pa_no_hist["thresholds_check"]["planner_advantage_pts"]["status"] == "NA"

    # Avec réplications >= 2 et B3 présent : shrinkage Empirical-Bayes, P20 et B3-B2 sont tous évalués
    rows_full = [
        {
            "reglette_profile": "PROFIL_A_V7",
            "bot": "B2",
            "assise_key": "N3-HMI",
            "exp_seed": 100,
            "rep_start": 0,
            "n_players": 3,
            "n_games": 4,
            "sum_ratio_arbres": 2.2,
            "sum_ratio_arbres_end_act1": 3.0,
            "rep_ratios_bp_json": json.dumps([4000, 5000, 6000, 7000]),
        },
        {
            "reglette_profile": "PROFIL_A_V7",
            "bot": "B2",
            "assise_key": "N3-MRO",
            "exp_seed": 101,
            "rep_start": 0,
            "n_players": 3,
            "n_games": 4,
            "sum_ratio_arbres": 2.8,
            "sum_ratio_arbres_end_act1": 3.4,
            "rep_ratios_bp_json": json.dumps([6000, 6500, 7500, 8000]),
        },
        {
            "reglette_profile": "PROFIL_A_V7",
            "bot": "B3",
            "assise_key": "N3-HMI",
            "exp_seed": 100,
            "rep_start": 0,
            "n_players": 3,
            "n_games": 4,
            "sum_ratio_arbres": 2.24,
            "rep_ratios_bp_json": json.dumps([4100, 5100, 6100, 7100]),
        },
        {
            "reglette_profile": "PROFIL_A_V7",
            "bot": "B3",
            "assise_key": "N3-MRO",
            "exp_seed": 101,
            "rep_start": 0,
            "n_players": 3,
            "n_games": 4,
            "sum_ratio_arbres": 2.84,
            "rep_ratios_bp_json": json.dumps([6100, 6600, 7600, 8100]),
        },
    ]
    comp_full = build_v70_reglette_comparison(rows_full)
    assert comp_full is not None
    pa_full = comp_full["profiles"]["PROFIL_A_V7"]
    assert pa_full["global_ref_bot"]["p20_pct"] is not None
    assert pa_full["dispersion"]["shrinkage_dispersion_pts"] is not None
    assert pa_full["dispersion"]["shrinkage_dispersion_pts"] <= pa_full["dispersion"]["dispersion_inter_assises_pts"]
    assert pa_full["planner_advantage"]["evaluated_pair"] == "B3_minus_B2"
    assert pa_full["planner_advantage"]["evaluated_delta_pts"] == 1.0
    assert pa_full["official_heart_thresholds"]["checks"]["planner_advantage_pts"]["status"] == "PASS"
