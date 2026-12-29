"""Tests du curseur de tour clonable/interruptible (Lot 1.B) et de la formule de Combat unifiée."""

from __future__ import annotations

import pytest

from bots import make_agent
from bots.famille3 import RolloutAgent
from bots.famille3 import _table as f3_table
from bots.valuation import (
    effective_combat_seuil,
    effective_parcel_defense,
    ray_frontier_auras,
)
from engine.assises import ALL_197_CIRCLES, PEUPLE_OISEAUX
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.core import (
    advance_until_decision,
    apply_decision,
    current_decision_request,
    dispatch_agent_decision,
    init_turn_cursor,
    make_decision_observation,
    play_from_cursor,
    play_game,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_end_of_turn_constructions,
    run_step5b_menage_ou_decompte,
)
from engine.regles import compute_combat_values, evaluate_combat
from engine.rng import MACHINE_ABATTEUSE, BagPiece, GameScenario
from engine.state import (
    JEU_RC5,
    RULESET_PROFILE_CANDIDAT,
    RULESET_PROFILE_RC,
    STATUS_ACTIF,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    DecisionRequest,
    GameConfig,
    GameState,
    TacticFace,
    assert_assaut_pauses_valid,
)


def _find_circle(
    n_players: int,
    *,
    required_tiles: tuple[str, ...] = (),
    require_peuple: str | None = None,
    require_families: tuple[str, ...] = (),
) -> tuple[str, ...]:
    for c in ALL_197_CIRCLES:
        if len(c.peuples) != n_players:
            continue
        if require_peuple is not None and require_peuple not in c.peuples:
            continue
        tset = set(c.active_tiles)
        if not all(t in tset for t in required_tiles):
            continue
        fams = {CATALOG_30_TILES[t].famille for t in c.active_tiles}
        if not all(f in fams for f in require_families):
            continue
        return c.peuples
    raise AssertionError(
        f"Aucun cercle {n_players}J trouvé pour {required_tiles=} {require_peuple=} {require_families=}"
    )


def _run_manual_game(
    cfg: GameConfig, scenario: GameScenario, agent_kind: str, bot_seed: int
) -> GameState:
    st = GameState(cfg)
    ag = make_agent(agent_kind, bot_seed=bot_seed)
    while st.result is None:
        run_step1_ecoute(st, scenario)
        run_step2_pose_et_revelation(st, ag)
        run_step3_constructions(st, ag)
        run_step4a_engagement(st, ag)
        run_step4b_assaut(st)
        if run_step5a_accalmie(st, ag) is not None:
            break
        if cfg.build_end_of_turn:
            run_step5b_end_of_turn_constructions(st, ag)
        if run_step5b_menage_ou_decompte(st) is not None:
            break
    return st


def _run_stepwise_game(
    cfg: GameConfig, scenario: GameScenario, agent_kind: str, bot_seed: int
) -> tuple[GameState, int]:
    st = GameState(cfg)
    ag = make_agent(agent_kind, bot_seed=bot_seed)
    init_turn_cursor(st, "TURN_START")
    steps = 0
    while True:
        req = advance_until_decision(st, scenario)
        if req is None:
            break
        assert current_decision_request(st) == req
        choice = dispatch_agent_decision(st, req, ag)
        apply_decision(
            st, choice, scenario, actor_seat=req.seat, request_id=req.request_id
        )
        assert current_decision_request(st) is None
        steps += 1
    assert st.result is not None
    return st, steps


def test_cursor_event_by_event_identity_across_profiles_and_options() -> None:
    cases: list[tuple[str, GameConfig, int, int, str]] = [
        (
            "3j_normal_b0",
            GameConfig(peuples=_find_circle(3), difficulty="NORMAL"),
            910001,
            1001,
            "B0_UNIFORME",
        ),
        (
            "4j_diff_b3",
            GameConfig(peuples=_find_circle(4), difficulty="DIFFICILE"),
            910002,
            1002,
            "B3_ATTENTIF",
        ),
        (
            "5j_normal_b4",
            GameConfig(
                peuples=_find_circle(5, require_peuple=PEUPLE_OISEAUX),
                difficulty="NORMAL",
            ),
            910003,
            1003,
            "B4_EXPERT",
        ),
        (
            "6j_diff_b3_rc5",
            GameConfig(
                peuples=_find_circle(6),
                difficulty="DIFFICILE",
                **JEU_RC5,
            ),
            910004,
            1004,
            "B3_ATTENTIF",
        ),
        (
            "4j_no_prechoix_no_eot_build",
            GameConfig(
                peuples=_find_circle(4, require_peuple=PEUPLE_OISEAUX),
                difficulty="NORMAL",
                oiseaux_prechoix_vague2=False,
                build_end_of_turn=False,
            ),
            910005,
            1005,
            "B3_ATTENTIF",
        ),
        (
            "4j_preplan_and_early_die",
            GameConfig(
                peuples=_find_circle(4, require_peuple=PEUPLE_OISEAUX),
                difficulty="NORMAL",
                preplan_wave2=True,
                early_oiseaux_die=True,
                wave2_confirm_pass=False,
            ),
            910006,
            1006,
            "B3_ATTENTIF",
        ),
        (
            "4j_b6_rollout",
            GameConfig(
                peuples=_find_circle(4, require_peuple=PEUPLE_OISEAUX),
                difficulty="NORMAL",
            ),
            910007,
            1007,
            "B6_ROLLOUT",
        ),
    ]

    for label, cfg, sc_seed, bot_seed, agent_kind in cases:
        sc = GameScenario.generate(sc_seed)
        st_play = GameState(cfg)
        res_play = play_game(
            st_play, sc, make_agent(agent_kind, bot_seed=bot_seed), check_invariants=True
        )
        st_step, steps = _run_stepwise_game(cfg, sc, agent_kind, bot_seed)
        assert steps > 0, label
        assert st_step.result == res_play, label
        assert st_step.canonical_snapshot() == st_play.canonical_snapshot(), label
        assert st_step.metrics.phys_ops == st_play.metrics.phys_ops, label
        assert st_step.metrics.bga_assaut_pauses == 0, label

        # Comparaison directe avec l'enchaînement manuel historique (hors options à timing d'étape 2 exotique)
        if not cfg.preplan_wave2 and not cfg.early_oiseaux_die:
            st_man = _run_manual_game(cfg, sc, agent_kind, bot_seed)
            assert st_man.result == res_play, f"manuel vs play_game: {label}"
            assert st_man.canonical_snapshot() == st_play.canonical_snapshot(), (
                f"snapshot manuel vs play_game: {label}"
            )


def test_cursor_suspend_clone_resume_and_request_validation() -> None:
    cfg = GameConfig(
        peuples=_find_circle(4, require_peuple=PEUPLE_OISEAUX),
        difficulty="NORMAL",
        wave2_confirm_pass=True,
    )
    sc = GameScenario.generate(920001)
    st = GameState(cfg)
    ag = make_agent("B3_ATTENTIF", bot_seed=2001)
    init_turn_cursor(st, "TURN_START")

    seen_stages: set[str] = set()
    seen_kinds: set[str] = set()
    checked_clone_kinds: set[str] = set()

    while True:
        req = advance_until_decision(st, sc)
        if req is None:
            break
        assert current_decision_request(st) == req
        assert current_decision_request(st) == req  # idempotence
        assert st.turn_cursor is not None
        seen_stages.add(st.turn_cursor.stage)
        seen_kinds.add(req.kind)

        if req.kind in ("WAVE1", "WAVE2", "WAVE2_CONFIRM") and req.kind not in checked_clone_kinds:
            checked_clone_kinds.add(req.kind)
            # Rejets de validation avant consommation
            wrong_seat = (req.seat + 1) % cfg.n_players
            choice = dispatch_agent_decision(st, req, ag)
            with pytest.raises(ValueError, match="Siège décideur invalide"):
                apply_decision(
                    st, choice, sc, actor_seat=wrong_seat, request_id=req.request_id
                )
            with pytest.raises(ValueError, match="Identifiant de requête invalide"):
                apply_decision(
                    st, choice, sc, actor_seat=req.seat, request_id=req.request_id + 999
                )
            with pytest.raises(ValueError):
                apply_decision(
                    st, ("ACTION_ILLEGALE",), sc, actor_seat=req.seat, request_id=req.request_id
                )
            # La demande n'a pas été consommée
            assert current_decision_request(st) == req

            # Sensibilité de canonical_snapshot et fast_board_key au curseur suspendu
            c_no_cur = st.clone()
            c_no_cur.turn_cursor = None
            assert st.canonical_snapshot() != c_no_cur.canonical_snapshot()
            assert st.fast_board_key() != c_no_cur.fast_board_key()

            # Clonage clone() et clone_fast() puis reprise identique
            c_full = st.clone()
            c_fast = st.clone_fast()
            assert current_decision_request(c_full) == req
            assert current_decision_request(c_fast) == req

            ag_full = make_agent("B3_ATTENTIF", bot_seed=2002)
            ag_fast = make_agent("B3_ATTENTIF", bot_seed=2002)
            ag_orig = make_agent("B3_ATTENTIF", bot_seed=2002)
            ch_full = dispatch_agent_decision(c_full, req, ag_full)
            ch_fast = dispatch_agent_decision(c_fast, req, ag_fast)
            ch_orig = dispatch_agent_decision(st.clone(), req, ag_orig)
            assert ch_full == ch_fast == ch_orig

            apply_decision(c_full, ch_full, sc, actor_seat=req.seat, request_id=req.request_id)
            apply_decision(c_fast, ch_fast, sc, actor_seat=req.seat, request_id=req.request_id)
            with pytest.raises(RuntimeError, match="Aucune demande de décision active"):
                apply_decision(c_full, ch_full, sc, actor_seat=req.seat, request_id=req.request_id)

            res_full = play_from_cursor(c_full, ag_full, sc)
            res_fast = play_from_cursor(c_fast, ag_fast, sc)
            assert res_full is not None and res_fast is not None
            assert res_full == res_fast
            assert c_full.canonical_snapshot()[:-1] == c_fast.canonical_snapshot()[:-1]

        choice = dispatch_agent_decision(st, req, ag)
        apply_decision(st, choice, sc, actor_seat=req.seat, request_id=req.request_id)

    assert "WAVE1" in seen_kinds
    assert "WAVE2" in seen_kinds
    assert st.result is not None
    assert_assaut_pauses_valid(st)


def test_cursor_mid_step4b_assaut_interrupt_clone_and_profile_guard() -> None:
    peuples = _find_circle(4, require_families=(FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE))
    sc = GameScenario.generate(920050)
    fired = False

    def synth_hook(
        state: GameState, col: int, ms: int, mt: str
    ) -> DecisionRequest | None:
        nonlocal fired
        if fired or state.tour < 2:
            return None
        fired = True
        return DecisionRequest(
            request_id=0,
            seat=ms,
            kind="ASSAUT_CHOICE",
            etape="4B_ASSAUT",
            context=f"SYNTH_ASSAUT:{mt}:{col}",
            col=col,
            moment="COMBAT",
            options=("CONTINUER", "REPLIER"),
        )

    cfg_cand = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
    )
    st = GameState(cfg_cand)
    ag = make_agent("B3_ATTENTIF", bot_seed=3001)
    init_turn_cursor(st, "TURN_START")

    req_hit: DecisionRequest | None = None
    while True:
        req = advance_until_decision(st, sc, assaut_hook=synth_hook)
        if req is None:
            break
        if req.kind == "ASSAUT_CHOICE" and req.context.startswith("SYNTH_ASSAUT:"):
            req_hit = req
            break
        ch = dispatch_agent_decision(st, req, ag)
        apply_decision(st, ch, sc, actor_seat=req.seat, request_id=req.request_id)

    assert req_hit is not None
    assert req_hit.etape == "4B_ASSAUT"
    assert req_hit.seat in range(cfg_cand.n_players)
    assert st.metrics.bga_assaut_pauses >= 1
    assert_assaut_pauses_valid(st)

    # Clonage au milieu de STEP4B et reprise identique
    c1 = st.clone()
    c2 = st.clone_fast()
    assert current_decision_request(c1) == req_hit
    assert current_decision_request(c2) == req_hit
    assert c1.canonical_snapshot() == st.canonical_snapshot()
    assert c1.fast_board_key() == st.fast_board_key()

    apply_decision(c1, "CONTINUER", sc, actor_seat=req_hit.seat, request_id=req_hit.request_id)
    apply_decision(c2, "CONTINUER", sc, actor_seat=req_hit.seat, request_id=req_hit.request_id)
    res1 = play_from_cursor(c1, make_agent("B3_ATTENTIF", bot_seed=3002), sc)
    res2 = play_from_cursor(c2, make_agent("B3_ATTENTIF", bot_seed=3002), sc)
    assert res1 is not None and res2 is not None
    assert res1 == res2
    assert c1.canonical_snapshot()[:-1] == c2.canonical_snapshot()[:-1]

    # Vérifie que v1_0_rc refuse une pause en Assaut
    cfg_rc = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_RC,
    )
    st_rc = GameState(cfg_rc)
    fired = False
    init_turn_cursor(st_rc, "TURN_START")
    while True:
        req = advance_until_decision(st_rc, sc, assaut_hook=synth_hook)
        if req is None or req.kind == "ASSAUT_CHOICE":
            break
        ch = dispatch_agent_decision(st_rc, req, make_agent("B3_ATTENTIF", bot_seed=3001))
        apply_decision(st_rc, ch, sc, actor_seat=req.seat, request_id=req.request_id)
    assert st_rc.metrics.bga_assaut_pauses == 1
    with pytest.raises(AssertionError, match="4\\.B"):
        assert_assaut_pauses_valid(st_rc)


def test_make_decision_observation_zero_secret_leak() -> None:
    cfg = GameConfig(
        peuples=_find_circle(4, require_peuple=PEUPLE_OISEAUX),
        difficulty="NORMAL",
        wave2_confirm_pass=True,
    )
    sc = GameScenario.generate(930001)
    st = GameState(cfg)
    ag = make_agent("B3_ATTENTIF", bot_seed=4001)
    init_turn_cursor(st, "TURN_START")

    checked: set[str] = set()
    for _ in range(80):
        req = advance_until_decision(st, sc)
        if req is None:
            break
        if req.kind in ("WAVE1", "WAVE2", "OISEAUX_DIE") and req.kind not in checked:
            checked.add(req.kind)
            obs_orig = make_decision_observation(st, req)
            mut = st.clone()
            # Mute les tirages secrets des autres sièges et leurs intentions non révélées
            other_seats = [s for s in range(cfg.n_players) if s != req.seat]
            for os_idx in other_seats:
                sd = mut.seat_draws[os_idx]
                if not obs_orig.seat_draws[os_idx].is_public:
                    sd.drawn_piece = BagPiece(
                        "MACHINE", cfg.peuples[os_idx], "BULLDOZER", 999
                    )
                    sd.dice = (6, 6)
            assert mut.turn_cursor is not None
            if mut.turn_cursor.w1_subs:
                mut_w1 = tuple(
                    (s, ("PASSER",) if s != req.seat else a)
                    for s, a in mut.turn_cursor.w1_subs
                )
                mut.turn_cursor.w1_subs = mut_w1
            if mut.turn_cursor.w2_subs and req.kind != "WAVE2_CONFIRM":
                mut_w2 = tuple(
                    (s, ("PASSER",) if s != req.seat else a)
                    for s, a in mut.turn_cursor.w2_subs
                )
                mut.turn_cursor.w2_subs = mut_w2
            obs_mut = make_decision_observation(mut, req)
            assert obs_mut == obs_orig, f"Fuite secrète détectée sur {req.kind}"
        ch = dispatch_agent_decision(st, req, ag)
        apply_decision(st, ch, sc, actor_seat=req.seat, request_id=req.request_id)

    assert "WAVE1" in checked
    assert "WAVE2" in checked


def test_b6_rollout_decisions_non_retrouvees_zero() -> None:
    for n_players, seed in ((3, 940003), (4, 940004), (5, 940005), (6, 940006)):
        peuples = _find_circle(
            n_players,
            require_peuple=PEUPLE_OISEAUX,
            require_families=(FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE),
        )
        cfg = GameConfig(peuples=peuples, difficulty="NORMAL")
        sc = GameScenario.generate(seed)
        st = GameState(cfg)
        ag = make_agent("B6_ROLLOUT", bot_seed=seed + 10)
        assert isinstance(ag, RolloutAgent)
        res = play_game(st, sc, ag, check_invariants=True)
        assert res.tour_fin >= 1
        assert ag.decisions_non_retrouvees == 0, (
            f"B6_ROLLOUT {n_players}J a perdu une décision"
        )


def test_unified_combat_equivalence() -> None:
    tactics = (
        TacticFace(TAC_SUR_PLACE, 0, 1),
        TacticFace(TAC_DEVANT, 1, 0),
        TacticFace(TAC_AU_LOIN, 2, -1),
    )
    for n_players, tile_pair in ((3, ("#03", "#16")), (4, ("#18", "#21"))):
        peuples = _find_circle(n_players, required_tiles=tile_pair)
        cfg = GameConfig(peuples=peuples, difficulty="NORMAL")
        st = GameState(cfg)
        for tid in tile_pair:
            st.tiles[tid].status = STATUS_ACTIF
        if "#03" in tile_pair:
            st.tiles["#03"].occupants = []
        ray0 = st.rayons[0]
        p5 = ray0.parcel(5)
        p5.defenseurs = [0, 1]
        p5.insectes = 1
        p5.duel = True

        obs = st.make_observation(0)
        auras = ray_frontier_auras(cfg, st.tiles, 0)
        p_obs = obs.rayons[0].parcelles[4]
        tbl = f3_table(cfg)

        for tac in tactics:
            ev = evaluate_combat(st, 0, 5, tac)
            cv = compute_combat_values(
                p5.chiffre_grave,
                p5.rang,
                tac,
                len(p5.defenseurs),
                p5.insectes,
                p5.duel,
                cancels_sur_place=ev.mod_seuil_annule
                or (tac.name == TAC_SUR_PLACE and st.is_tile_active_on_ray("#18", 0)),
                table_cancels_sur_place_insect=(
                    "#18" in st.tiles
                    and st.tiles["#18"].status == STATUS_ACTIF
                    and not cfg.guepier_sur_place
                    and not cfg.is_tile_neutralized("#18")
                ),
                bonus_guerriere=ev.bonus_guerriere,
                bonus_coeur=ev.bonus_coeur,
                bonus_def_insecte=ev.bonus_def_insecte,
            )
            assert ev.seuil == cv.seuil
            assert ev.defense_totale == cv.defense_totale
            assert ev.ecart == ev.defense_totale - ev.seuil
            assert effective_combat_seuil(p_obs, tac, auras) == ev.seuil
            assert (
                effective_parcel_defense(p_obs, auras, with_duel=p5.duel)
                == ev.defense_totale
            )
            assert tbl.defense(st, 0, 5) == ev.defense_totale
            ray0.abatteuse.pos = 4
            ray0.abatteuse.track_col = 1
            st.col_sombre[0] = False
            old_faces = cfg._tactic_faces
            object.__setattr__(cfg, "_tactic_faces", ((tac, tac), *old_faces[1:]))
            try:
                c_res = tbl.combat(st, 0, MACHINE_ABATTEUSE, 1)
                if c_res is not None and c_res[0] == 5:
                    assert c_res[1] == ev.seuil
            finally:
                object.__setattr__(cfg, "_tactic_faces", old_faces)

    # Mini-tuile #07 sur la parcelle 5 (Cœur) : exclue du décompte des vrais défenseurs hors Clairière
    peuples_07 = _find_circle(3, required_tiles=("#07",))
    for tapir_cl in (False, True):
        cfg_07 = GameConfig(
            peuples=peuples_07, difficulty="NORMAL", tapir_clairiere=tapir_cl
        )
        st_07 = GameState(cfg_07)
        ts07 = st_07.tiles["#07"]
        ts07.status = STATUS_ACTIF
        ts07.lent_mini_to_seat = 0
        ts07.lent_mini_in_hand = False
        ts07.lent_mini_loc = ("FORET", 0, 5)
        p5_07 = st_07.rayons[0].parcel(5)
        p5_07.defenseurs = [0]
        p5_07.insectes = 0
        p5_07.duel = False
        tac_sp = TacticFace(TAC_SUR_PLACE, 0, 0)
        ev_07 = evaluate_combat(st_07, 0, 5, tac_sp)
        ev_excl = evaluate_combat(
            st_07, 0, 5, tac_sp, exclude_mini_for_vrais=False
        )
        assert ev_07.defense_totale == 1
        assert ev_excl.defense_totale == 1
        assert ev_07.bonus_coeur == 0
        assert ev_07.ecart == ev_07.defense_totale - ev_07.seuil
