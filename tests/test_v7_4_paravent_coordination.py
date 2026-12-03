"""Tests d'invariants méthodologiques, d'étanchéité et de non-régression pour l'étude de
coordination sous paravent v7.4 (`campaigns/paravent_coordination.py`)."""

from __future__ import annotations

import json
from pathlib import Path

import engine.effects  # noqa: F401
from bots.b2_economy import (
    _machine_discrete_strike_dist,
    evaluate_forest_marginal_breakdown,
    is_own_hand_covered,
    score_reve_marginal_trees,
)
from bots.belief_and_ticks import (
    build_belief_summary,
    extract_open_pre_reveal_attacks,
    make_blind_observation,
    resolve_step2_full_with_ticks,
    select_best_vigie_target,
)
from bots.heuristic_engine import make_b2_scorer, play_game_b2, score_target_b2
from bots.human_eval import load_human_traces_jsonl
from campaigns.paravent_coordination import (
    COORDINATION_REGIMES,
    REGIME_A,
    REGIME_B,
    REGIME_C1_PUBLIC,
    REGIME_C1_SILO,
    REGIME_C2,
    TWIN_TRACE_REGIMES,
    CoordinationStudyConfig,
    _resolve_step2_c1_silo,
    extract_twin_coordination_traces_jsonl,
    play_regime_game,
    render_twin_witness_dossier_markdown,
    run_coordination_unit_pass,
    select_top_coordination_bookmarks,
    summarize_coordination_study_from_db_rows,
    summarize_coordination_study_from_rows,
)
from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.worker_main import resolve_manifest_plan
from engine.core_engine import (
    apply_choice,
    apply_oiseau_vigie_choice,
    apply_step2_def1,
    get_edited_game_over,
    step_until_decision,
)
from engine.primitives import DecisionRequest
from engine.state import (
    CARD_PATRON,
    CARD_SABOTAGE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STEP_2_1_DEF1,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    machine_card_code,
    tile_id_to_code,
)


def _advance_to_step_2_1(state: GameState) -> None:
    while state.step < STEP_2_1_DEF1:
        dec = step_until_decision(state)
        assert isinstance(dec, DecisionRequest)
        if state.step >= STEP_2_1_DEF1:
            break
        apply_choice(state, dec.options[0])
    step_until_decision(state)
    assert state.step == STEP_2_1_DEF1
    assert not state.paravents_ouverts


def test_1_regime_a_strict_blindness_on_all_paravents_including_own() -> None:
    """En Régime A, même la modification radicale de TOUS les paravents (y compris celui du
    décideur) ne modifie aucune observation ni aucune pose de l'Étape 2."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "O", "H"),
        exp_seed=20261204,
        rep_id=1,
        rules_preset="V7_4_UNIFIED",
        early_end_mode="V7_4_UNIFIED",
        sommeil_closing_policy="ASAP",
        r7_choice_slide_or_alter=True,
    )
    s1 = GameState(cfg)
    _advance_to_step_2_1(s1)
    s2 = s1.clone()

    # Altérer radicalement les 4 paravents (dont le siège 0 lui-même) et le choix de dé Oiseau
    for s in range(cfg.n_players):
        s1.set_player_hand(s, CARD_SABOTAGE, 1, 1, 0, 0)
    s1.set_oiseau_chose_d2(False)

    s2.set_player_hand(0, CARD_PATRON, 6, 5, 0, 0)
    s2.set_player_hand(1, machine_card_code(0, MACHINE_ABATTEUSE), 6, 6, 6, 6)
    s2.set_player_hand(2, machine_card_code(2, MACHINE_BULLDOZER), 4, 5, 4, 4)
    s2.set_player_hand(3, machine_card_code(3, MACHINE_ABATTEUSE), 3, 3, 3, 3)
    s2.set_oiseau_chose_d2(True)

    for s in range(cfg.n_players):
        obs1 = make_blind_observation(s1, s)
        obs2 = make_blind_observation(s2, s)
        assert obs1.hand_of(s).has_card is True
        assert obs1.hand_of(s).card is None
        assert obs2.hand_of(s).card is None
        assert obs1.oiseau_chose_d2 is False
        assert obs2.oiseau_chose_d2 is False
        assert build_belief_summary(obs1, cfg) == build_belief_summary(obs2, cfg)
        assert is_own_hand_covered(obs1, cfg) is False

    resolve_step2_full_with_ticks(
        s1,
        score_target_b2,
        epsilon_base=24.0,
        obs_provider=make_blind_observation,
        urgency_obs_provider=make_blind_observation,
    )
    resolve_step2_full_with_ticks(
        s2,
        score_target_b2,
        epsilon_base=24.0,
        obs_provider=make_blind_observation,
        urgency_obs_provider=make_blind_observation,
    )
    for s in range(cfg.n_players):
        assert s1.get_player_def_loc_raw(s, 0) == s2.get_player_def_loc_raw(s, 0)
        assert s1.get_player_def_loc_raw(s, 1) == s2.get_player_def_loc_raw(s, 1)


def test_2_regime_c1_silo_closed_bubble_zero_partner_pose_influence() -> None:
    """En C1-Silo, les poses d'un joueur sur une parcelle de Forêt non plafonnée sont invariantes
    aux paravents (et donc aux poses en Forêt) de ses partenaires."""
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "R", "I"),
        exp_seed=9901,
        rep_id=2,
        rules_preset="V7_4_UNIFIED",
        early_end_mode="V7_4_UNIFIED",
        sommeil_closing_policy="ASAP",
        r7_choice_slide_or_alter=True,
    )
    s_a = GameState(cfg)
    _advance_to_step_2_1(s_a)
    # Forcer le siège 0 à avoir une attaque claire en Forêt sur son propre rayon (sans plafond 2/2)
    s_a.set_player_hand(0, machine_card_code(0, MACHINE_ABATTEUSE), 1, 1, 1, 1)
    s_b = s_a.clone()

    # Modifier les mains des sièges 1 et 2 uniquement vers des attaques Forêt (pas de saturation Lisière/Dépôt)
    s_a.set_player_hand(1, machine_card_code(1, MACHINE_ABATTEUSE), 1, 1, 1, 1)
    s_a.set_player_hand(2, machine_card_code(2, MACHINE_ABATTEUSE), 1, 1, 1, 1)
    s_b.set_player_hand(1, machine_card_code(0, MACHINE_BULLDOZER), 2, 2, 2, 2)
    s_b.set_player_hand(2, machine_card_code(1, MACHINE_BULLDOZER), 3, 3, 3, 3)

    _resolve_step2_c1_silo(s_a)
    _resolve_step2_c1_silo(s_b)
    assert s_a.get_player_def_loc_raw(0, 0) == s_b.get_player_def_loc_raw(0, 0)
    assert s_a.get_player_def_loc_raw(0, 1) == s_b.get_player_def_loc_raw(0, 1)


def test_3_regime_c1_public_watertight_paravent_signals() -> None:
    """En C1-Public (`infer_ally_signals=False`, `emit_private_signals=False`), aucune déduction
    bayésienne sur les paravents voisins ne circule via Lisière 1/2, Dépôt 1/2, poses Forêt ou Vigie,
    et aucun appel privé 1/2 en 2.2 n'est émis vers un tiers."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "O", "I"),
        exp_seed=7712,
        rep_id=0,
        rules_preset="V7_4_UNIFIED",
        early_end_mode="V7_4_UNIFIED",
        sommeil_closing_policy="ASAP",
        r7_choice_slide_or_alter=True,
    )
    st_clean = GameState(cfg)
    _advance_to_step_2_1(st_clean)
    st_clean.set_player_hand(0, CARD_SABOTAGE, 2, 3, 0, 0)

    st_signaled = st_clean.clone()
    # Simuler des signaux alliés massifs (Vigie Oiseau sur rayon 1 + Défenseur allié sur Lisière 0 et Dépôt)
    apply_oiseau_vigie_choice(st_signaled, (VIGIE_KIND_RAY, 1))
    apply_step2_def1(st_signaled, 1, ("LISIERE", 0), check_legal=False)
    apply_step2_def1(st_signaled, 2, ("DEPOT",), check_legal=False)

    obs_clean = st_clean.get_observation(0)
    obs_sig = st_signaled.get_observation(0)
    bel_c1_clean = build_belief_summary(obs_clean, cfg, infer_ally_signals=False)
    bel_c1_sig = build_belief_summary(obs_sig, cfg, infer_ally_signals=False)

    assert bel_c1_clean.p_neighbor_sabotage == bel_c1_sig.p_neighbor_sabotage
    assert bel_c1_clean.parcel_strike_prob == bel_c1_sig.parcel_strike_prob

    # Vérifier qu'en 2.2, une menace privée Seuil 2 sur le rayon d'autrui n'émet aucun signal `d_coop` privé
    st_priv = GameState(cfg)
    _advance_to_step_2_1(st_priv)
    # Placer une attaque Abatteuse(1) de Seuil >= 2 sous le paravent du joueur 0
    st_priv.set_player_hand(0, machine_card_code(1, MACHINE_ABATTEUSE), 1, 1, 1, 1)
    obs_p0 = st_priv.get_observation(0)
    obs_pub0 = make_blind_observation(st_priv, 0)
    bel_p0 = build_belief_summary(obs_p0, cfg, infer_ally_signals=False)
    bel_pub0 = build_belief_summary(obs_pub0, cfg, infer_ally_signals=False)

    # Sur une parcelle p=2 (Seuil de base 2, 0 défenseur), 1 seul pion en 2.2 ne pare pas seul :
    # en `emit_private_signals=False`, `coop_staging_trees` hors accalmie ne doit PAS gonfler d'un signal privé !
    bd_c2 = evaluate_forest_marginal_breakdown(
        obs_p0, cfg, bel_p0, 1, 3, is_first_defender=False, infer_ally_signals=True, emit_private_signals=True
    )
    bd_c1p = evaluate_forest_marginal_breakdown(
        obs_p0, cfg, bel_p0, 1, 3, is_first_defender=False, infer_ally_signals=False, emit_private_signals=False
    )
    bd_blind = evaluate_forest_marginal_breakdown(
        obs_pub0, cfg, bel_pub0, 1, 3, is_first_defender=False, infer_ally_signals=False, emit_private_signals=False
    )
    assert bd_c2.coop_staging_trees > bd_c1p.coop_staging_trees + 0.25
    # Le terme d_coop pur (hors légère modulation p_stay_standing d'accalmie) reste aligné sur le risque public
    assert abs((bd_c1p.total_trees - bd_c1p.coop_staging_trees) - (bd_blind.total_trees - bd_blind.coop_staging_trees)) < 1e-6

    # Vigie sans tuile active de rayon : Oiseau n'émet pas l'alarme privée +95 sur son propre rayon
    st_o = GameState(cfg)
    _advance_to_step_2_1(st_o)
    st_o.set_player_hand(2, machine_card_code(1, MACHINE_ABATTEUSE), 2, 2, 2, 2)
    obs_o = st_o.get_observation(2)
    bel_o = build_belief_summary(obs_o, cfg, infer_ally_signals=False)
    v_sig = select_best_vigie_target(obs_o, cfg, bel_o, emit_private_signals=True)
    v_c1p = select_best_vigie_target(obs_o, cfg, bel_o, emit_private_signals=False)
    assert v_sig == (VIGIE_KIND_RAY, 1)
    assert v_c1p == "PASSER"

    # Et même lorsqu'une tuile mécanique de Vigie (ex. R9) est en piste, `emit_private_signals=False`
    # évalue la Vigie sur la croyance publique sans fuite du jeton privé (1, Abatteuse) :
    st_o.set_tactique_at_rank(4, tile_id_to_code("R9"))
    obs_o_r9 = st_o.get_observation(2)
    obs_o_r9_blind = make_blind_observation(st_o, 2)
    bel_o_r9 = build_belief_summary(obs_o_r9, cfg, infer_ally_signals=False)
    bel_o_r9_blind = build_belief_summary(obs_o_r9_blind, cfg, infer_ally_signals=False)
    assert select_best_vigie_target(obs_o_r9, cfg, bel_o_r9, emit_private_signals=False) == (
        select_best_vigie_target(obs_o_r9_blind, cfg, bel_o_r9_blind, emit_private_signals=False)
    )


def test_4_regime_c2_bit_for_bit_identical_to_b2_v74() -> None:
    """Exigence stricte de non-régression : le Régime C2 reproduit bit-à-bit `play_game_b2` en v7.4
    sur 3J, 4J, 5J et 6J."""
    circles = (
        ("M", "E", "I"),
        ("M", "R", "H", "I"),
        ("M", "O", "E", "H", "I"),
        ("M", "R", "H", "E", "I", "O"),
    )
    for idx_c, peuples in enumerate(circles):
        cont_flag = idx_c % 2 == 1
        cfg = GameConfig(
            n_players=len(peuples),
            mode=4,
            peuples=peuples,
            exp_seed=20261204 + idx_c,
            rep_id=idx_c,
            rules_preset="V7_4_UNIFIED",
            early_end_mode="V7_4_UNIFIED",
            sommeil_closing_policy="ASAP",
            r7_choice_slide_or_alter=True,
            continue_after_early_victory=cont_flag,
        )
        st_c2 = GameState(cfg)
        res_c2, _met = play_regime_game(st_c2, REGIME_C2, gardien_reve_rollouts=2)

        st_b2 = GameState(cfg)
        raw_b2 = play_game_b2(st_b2, gardien_reve_rollouts=2)
        ed_b2 = get_edited_game_over(st_b2, raw_b2)

        assert res_c2 == ed_b2
        assert st_c2.raw_used_bytes() == st_b2.raw_used_bytes()


def test_5_regime_b_open_ceiling_patron_cas_a_cross_reve_and_alteration() -> None:
    """En paravents ouverts avant 3.2 (Régime B), l'équipe voit :
    1) les extractions déterministes du Patron Cas A et l'inspection à 100 % sur le rayon visité,
    2) l'étouffement croisé d'une machine alliée / Patron sur un Rêve par un partenaire libre,
    3) la neutralisation préalable à 3.2 d'une machine déjà porteuse d'une Altération."""
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "E"),
        exp_seed=4040,
        rep_id=0,
        rules_preset="V7_4_UNIFIED",
        early_end_mode="V7_4_UNIFIED",
        sommeil_closing_policy="ASAP",
        r7_choice_slide_or_alter=True,
    )
    st = GameState(cfg)
    _advance_to_step_2_1(st)

    # Installer un Rêve actif en case 6 de la piste Tactique (comme après construction en 3.1)
    reve_case = 6
    st.set_tactique_at_rank(reve_case - 1, tile_id_to_code("R1"))
    # Siège 0 libre (Sabotage), Siège 1 tire Le Patron avec dés pointant vers `reve_case`,
    # Siège 2 tire Bulldozer(2) mais déjà porteur d'une Altération, Siège 3 libre (Sabotage).
    st.set_player_hand(0, CARD_SABOTAGE, 1, 1, 0, 0)
    st.set_player_hand(1, CARD_PATRON, reve_case, reve_case, 0, 0)
    st.set_player_hand(2, machine_card_code(2, MACHINE_BULLDOZER), 1, 1, 1, 1)
    st.set_machine_alteration(2, MACHINE_BULLDOZER, True)
    st.set_player_hand(3, CARD_SABOTAGE, 2, 2, 0, 0)

    st.paravents_ouverts = True
    obs0_open = st.get_observation(0)
    st.paravents_ouverts = False
    obs0_closed = st.get_observation(0)

    open_pre = extract_open_pre_reveal_attacks(obs0_open, cfg)
    assert open_pre.patron_drawer_seat == 1
    assert open_pre.insp_prob[1] == 1.0
    # Les 2 engins normaux du siège 1 (extraits du sac par Cas A) sont détectés sur `reve_case`
    cards_at_reve = {e[1] for e in open_pre.entries_by_rank[reve_case - 1]}
    assert machine_card_code(1, MACHINE_ABATTEUSE) in cards_at_reve
    assert machine_card_code(1, MACHINE_BULLDOZER) in cards_at_reve

    # La machine altérée (2, Bulldozer) a une probabilité de frappe nulle en ouvert pré-3.2
    bel_open = build_belief_summary(obs0_open, cfg)
    for tp in range(1, 6):
        assert _machine_discrete_strike_dist(obs0_open, cfg, bel_open, 2, MACHINE_BULLDOZER, tp) == ()

    # Le siège 0 (qui a tiré Sabotage) valorise massivement l'étouffement croisé du Rêve en Régime B !
    bel_closed = build_belief_summary(obs0_closed, cfg)
    sc_reve_closed = score_reve_marginal_trees(obs0_closed, cfg, bel_closed, reve_case, is_first_defender=True)
    sc_reve_open = score_reve_marginal_trees(obs0_open, cfg, bel_open, reve_case, is_first_defender=True)
    assert sc_reve_open > sc_reve_closed + 1.5

    # Et `make_b2_scorer` reste cohérent
    assert make_b2_scorer()(obs0_open, cfg, bel_open, ("REVE_ACTIVATION", reve_case), True) > 200.0


def test_6_variance_separation_and_silent_resolution_denominator_guard() -> None:
    """Vérifie :
    1) la séparation stricte entre incertitude inter-cercles (`CR1`, >= 2 cercles) et intra-cercle
       (graines appariées, `1` seul cercle comme `6J`),
    2) le déclenchement explicite du garde-fou lorsque `B - C1-Public` est proche de zéro."""
    rows: list[dict[str, object]] = []
    # 3J : 2 cercles x 6 graines -> `INTER_CIRCLE_CR1` estimable, dénominateur franc (0.04)
    for c_idx, a_key in enumerate(("N3-HEI", "N3-MRO")):
        peuples_3 = ("H", "E", "I") if c_idx == 0 else ("M", "R", "O")
        for rep in range(6):
            base = 0.60 + 0.01 * c_idx + 0.004 * rep
            vals = {
                REGIME_A: base,
                REGIME_C1_SILO: base + 0.02,
                REGIME_C1_PUBLIC: base + 0.12,
                REGIME_C2: base + 0.15,
                REGIME_B: base + 0.16,
            }
            for reg, rv in vals.items():
                rows.append(
                    {
                        "coordination_regime": reg,
                        "assise_key": a_key,
                        "assise_id": c_idx,
                        "n_players": 3,
                        "peuples": list(peuples_3),
                        "rep_id": rep,
                        "score_arbres": round(rv * 33),
                        "ratio_arbres": rv,
                        "cause_fin": "TOUR_8_ATTEINT",
                        "tour_fin": 8,
                    }
                )

    # 6J : 1 seul cercle x 6 graines, et dénominateur `B - C1-Public = 0.001 < 0.005` !
    for rep in range(6):
        base6 = 0.75 + 0.003 * (rep % 3)
        vals6 = {
            REGIME_A: base6 - 0.10,
            REGIME_C1_SILO: base6 - 0.08,
            REGIME_C1_PUBLIC: base6,
            REGIME_C2: base6 + 0.0005,
            REGIME_B: base6 + 0.0010,
        }
        for reg, rv in vals6.items():
            rows.append(
                {
                    "coordination_regime": reg,
                    "assise_key": "N6-HEMROI",
                    "assise_id": 196,
                    "n_players": 6,
                    "peuples": ["H", "E", "M", "R", "O", "I"],
                    "rep_id": rep,
                    "score_arbres": round(rv * 66),
                    "ratio_arbres": rv,
                    "cause_fin": "TOUR_8_ATTEINT",
                    "tour_fin": 8,
                }
            )

    summary = summarize_coordination_study_from_rows(rows)
    st_3j = summary["by_n_players"]["3J"]
    st_6j = summary["by_n_players"]["6J"]

    c_3j = st_3j["paired_contrasts"]["C2_minus_C1_PUBLIC"]["delta_survival"]
    assert c_3j["primary_uncertainty_scope"] == "INTER_CIRCLE_CR1"
    assert c_3j["inter_circle"]["estimable"] is True
    assert c_3j["intra_circle_paired_seeds"]["estimable"] is True
    assert st_3j["silent_resolution_rates"]["vs_c1_public_gap"]["guard_triggered"] is False
    assert abs(st_3j["silent_resolution_rates"]["vs_c1_public_gap"]["value"] - 0.75) < 1e-3

    c_6j = st_6j["paired_contrasts"]["C2_minus_C1_PUBLIC"]["delta_survival"]
    assert c_6j["primary_uncertainty_scope"] == "INTRA_CIRCLE_PAIRED_SEEDS_SINGLE_CIRCLE"
    assert c_6j["inter_circle"]["estimable"] is False
    assert c_6j["inter_circle"]["status"] == "non_estimable_single_table"
    assert c_6j["intra_circle_paired_seeds"]["estimable"] is True
    assert c_6j["ci95_low"] == c_6j["intra_circle_paired_seeds"]["ci95_low"]

    sr_6j = st_6j["silent_resolution_rates"]["vs_c1_public_gap"]
    assert sr_6j["guard_triggered"] is True
    assert sr_6j["value"] is None
    assert sr_6j["status"] == "INDETERMINATE_NEAR_ZERO_DENOMINATOR"

    # Vérification des IC 95 % sur la queue CVaR 20 %, des classements de cercles et des contrôles d'intégrité
    assert st_3j["regimes"][REGIME_C2]["cvar20_ci95_low"] is not None
    assert st_3j["paired_contrasts"]["C2_minus_C1_PUBLIC"]["delta_cvar20_ci95"][0] is not None
    assert st_6j["paired_contrasts"]["B_minus_A"]["delta_cvar20_ci95"][0] is not None
    assert len(summary["all_circles"]) == 3
    assert "most_self_sufficient" in summary["circle_rankings"]
    assert "most_interdependent_total_cross_need" in summary["circle_rankings"]
    assert summary["scientific_integrity_checks"]["completeness_check"]["balanced_across_all_circles"] is True


def test_7_end_to_end_unit_pass_twin_traces_and_executive_digest(tmp_path: Path) -> None:
    """Vérifie le pipeline complet : manifeste -> unit pass -> agrégation DB -> traces jumelles
    `human_trace_1.0` -> digest exécutif `< 35 Ko` -> rapport Markdown."""
    root = Path(__file__).resolve().parent.parent
    manifest_full = json.loads(
        (root / "campaigns" / "manifests" / "etude_coordination_paravent_v7_4.json").read_text(
            encoding="utf-8"
        )
    )
    plan_full = resolve_manifest_plan(manifest_full)
    assert plan_full["coordination_study"]["enabled"] is True
    assert len(plan_full["units"]) == 197

    coord_cfg = CoordinationStudyConfig(
        enabled=True,
        gardien_reve_rollouts=0,
        compute_revision_counterfactual=True,
        max_bookmarks_per_unit=2,
        max_twin_groups=2,
    )
    unit_payload = run_coordination_unit_pass(
        peuples=("M", "R", "H", "I"),
        mode=4,
        reglette_profile="PROFIL_A_V7",
        tile_profiles=tuple((f"G{i}", "A") for i in range(1, 16))
        + tuple((f"R{i}", "A") for i in range(1, 11))
        + tuple((f"M{i}", "A") for i in range(1, 6)),
        k_max=3,
        exp_seed=20261204,
        rep_start=0,
        n_games=2,
        assise_key="N4-MRHI",
        assise_id=42,
        coord_cfg=coord_cfg,
        profil_piste="P5_12233",
        bonus_draw_mode="MAX_2D6",
        repousse_mode="PAID_2DEF",
        charge_mode="SYSTEMATIC",
        patron_enabled=True,
        early_end_mode="V7_4_UNIFIED",
        rules_preset="V7_4_UNIFIED",
        continue_after_early_victory=True,
        reve_recall_rank1_only=True,
        r7_choice_slide_or_alter=True,
        sommeil_closing_policy="ASAP",
    )
    db_rows = [
        {
            "assise_key": "N4-MRHI",
            "n_players": 4,
            "coordination_study_json": json.dumps(unit_payload),
        }
    ]
    study = summarize_coordination_study_from_db_rows(db_rows)
    assert study is not None
    assert set(study["global"]["regimes"].keys()) == set(COORDINATION_REGIMES)

    # Exporter et valider les traces jumelles human_trace_1.0
    bms = study["remarkable_twin_bookmarks"] or [
        {
            "category": "test_twin",
            "priority_score": 1.0,
            "assise_id": 42,
            "assise_key": "N4-MRHI",
            "n_players": 4,
            "mode": 4,
            "peuples": ["M", "R", "H", "I"],
            "exp_seed": 20261204,
            "rep_id": 0,
            "reglette_profile": "PROFIL_A_V7",
            "profil_piste": "P5_12233",
            "bonus_draw_mode": "MAX_2D6",
            "repousse_mode": "PAID_2DEF",
            "charge_mode": "SYSTEMATIC",
            "patron_enabled": True,
            "early_end_mode": "V7_4_UNIFIED",
            "rules_preset": "V7_4_UNIFIED",
            "continue_after_early_victory": True,
            "reve_recall_rank1_only": True,
            "r7_choice_slide_or_alter": True,
            "sommeil_closing_policy": "ASAP",
            "ratio_a": 0.6,
            "ratio_c1_public": 0.7,
            "ratio_c2": 0.8,
            "ratio_b": 0.82,
        }
    ]
    tr_path = tmp_path / "traces_twin_test.jsonl"
    tr_meta = extract_twin_coordination_traces_jsonl(
        bms,
        tr_path,
        campaign_name="test_coord",
        max_groups=1,
        gardien_reve_rollouts=0,
    )
    loaded = load_human_traces_jsonl(tr_path)
    assert len(loaded) == tr_meta["n_decisions"] > 0
    seen_levels = {r.player_level for r in loaded}
    assert seen_levels == {f"B2_{reg}" for reg in TWIN_TRACE_REGIMES}
    assert tr_meta["twin_vignettes"][0]["critical_turn_comparison"]["shared_paravents_at_2_1"]

    fake_full_digest = {
        "schema_version": "7.0.0",
        "campaign": "test_coord",
        "description": "Test digest",
        "generated_at_utc": "2026-12-03T18:00:00Z",
        "totals": {"total_games": 2, "mean_ratio_arbres": 0.75, "cvar20_ratio": 0.55},
        "plan": {"player_counts": [4], "bots": ["B2"]},
        "paravent_coordination": study,
        "twin_coordination_traces": tr_meta,
        "padding_large_block": {"all_assises": [{"k": i, "blob": "x" * 200} for i in range(250)]},
    }
    exec_d = build_executive_digest(fake_full_digest, max_bytes=34000)
    exec_bytes = json.dumps(exec_d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    assert len(exec_bytes) <= 34000
    assert "paravent_coordination" in exec_d
    md = render_campaign_markdown_report(exec_d)
    assert "## 13. Défi de Coordination sous Paravent" in md
    dossier_md = render_twin_witness_dossier_markdown(tr_meta, study, campaign_name="test_coord")
    assert "Chronique pas à pas" in dossier_md
    assert "Tour 1" in dossier_md

    # Sélection prioritaire des 4 cas-témoins canoniques
    four_cats = (
        "cas1_silent_coordination_rescue",
        "cas2_silence_limit_b_over_c2",
        "cas3_individual_self_sufficiency",
        "cas4_low_paravent_grip",
    )
    synth_bms = [
        {
            **bms[0],
            "category": cat,
            "assise_key": f"N4-TEST{idx}",
            "rep_id": idx,
            "priority_score": 0.5,
        }
        for idx, cat in enumerate(four_cats)
    ]
    picked4 = select_top_coordination_bookmarks(synth_bms, max_groups=4)
    assert [x.category for x in picked4] == list(four_cats)
