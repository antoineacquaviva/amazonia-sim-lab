"""Portique de certification S2 — 10 contrôles bloquants (AST, capteurs N2, supports neutres, bots Familles A/B)."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from bots import (
    AttentiveCoreAgent,
    HeuristicParameterizedAgent,
    MixedTeamAgent,
    PhaseSplitAgent,
    SearchReferenceAgent,
    brier_score,
    deduce_unseen_pieces,
    make_agent,
    make_cross_play_team,
    make_game_setup,
    make_leader_team,
    make_shapley_coalition_team,
    make_weak_link_team,
    predict_machine_column_probs,
    sample_belief_worlds,
)
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_EVEIL,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    PIECE_KIND_INFILTRE,
    PIECE_KIND_PATRON,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    Action,
    Agent,
    ConcertationCursor,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    apply_concertation_choice,
    assert_assaut_pauses_valid,
    audit_invariants,
    check_triomphe_outcome,
    infiltre_piece,
    list_accalmie_actions,
    list_legal_wave_actions,
    machine_piece,
    play_game,
    query_concertation_decision,
    reconstruct_open_state,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_end_of_turn_constructions,
    run_step5b_menage_ou_decompte,
)

ROOT = Path(__file__).resolve().parent.parent
_TILE_ID_RE = re.compile(r"#\d\d")


class _SilentPassAgent(AttentiveCoreAgent):
    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = (obs, legal_actions)
        return ("PASSER",)


# =====================================================================
# TEST S2-01 — Garde AST « Zéro code propre aux tuiles dans bots/ »
# =====================================================================


def test_s2_01_ast_zero_code_propre_aux_tuiles_dans_bots() -> None:
    bots_dir = ROOT / "bots"
    py_files = sorted(bots_dir.glob("*.py"))
    assert len(py_files) >= 5
    for pf in py_files:
        src = pf.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=pf.as_posix())
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                m = _TILE_ID_RE.search(node.value)
                assert m is None, (
                    f"Identifiant de tuile interdit ({m.group(0)!r}) trouvé dans "
                    f"{pf.name}:{node.lineno}"
                )


# =====================================================================
# TEST S2-02 — Double Horizon, Compteurs BGA / Gestes & Supports neutres
# =====================================================================


def test_s2_02_double_horizon_compteurs_bga_gestes_et_supports_neutres() -> None:
    # 1) Double Horizon (continue_after_triomphe)
    def _run_dh(cont: bool) -> GameState:
        cfg = GameConfig(
            peuples=("M", "R", "O"),
            difficulty="NORMAL",
            continue_after_triomphe=cont,
        )
        st = GameState(cfg)
        st.tour = 2
        st.col_sombre = [False, False, False, False, False, True]
        for tid in cfg.active_tiles:
            st.tiles[tid].status = STATUS_EN_REPOUSSE
        # 2 Veilleurs distincts (quorum 3J = 2) sur sanctuaires EN_REPOUSSE -> TRIOMPHE_EVEIL
        st.tiles["#01"].occupants = [0]
        st.tiles["#03"].occupants = [1]
        st.hands[0] -= 1
        st.hands[1] -= 1
        sc = GameScenario.generate(99100)
        # Lancer juste 5.A puis poursuivre si cont=True
        r5a = run_step5a_accalmie(st, _SilentPassAgent())
        if r5a is not None:
            return st
        run_step5b_menage_ou_decompte(st)
        play_game(st, sc, _SilentPassAgent())
        return st

    st_stop = _run_dh(False)
    st_cont = _run_dh(True)
    assert st_stop.result is not None
    assert st_stop.result.outcome == OUTCOME_TRIOMPHE_EVEIL
    assert st_stop.triomphe_snapshot == st_stop.result
    assert st_cont.triomphe_snapshot == st_stop.triomphe_snapshot
    assert st_cont.metrics_at_triomphe is not None
    assert st_cont.result is not None
    assert st_cont.result.outcome == OUTCOME_DECOMPTE_FINAL
    assert st_cont.result.tour_fin == 7

    # 2) Compteurs BGA : 0 pause assaut, 0 pause sur double identique Oiseaux sans 2e Défenseur, 0 pause choix forcé
    st_m = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_m.hands = [1, 1, 1]  # Aucun joueur n'a de 2e Défenseur
    st_m.infiltre_in_bag = [True, True, True]
    st_m.bag.extend(
        [
            infiltre_piece(PEUPLE_MAMMIFERES),
            infiltre_piece(PEUPLE_REPTILES),
            infiltre_piece(PEUPLE_OISEAUX),
        ]
    )
    st_m.seat_draws[2].drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE)
    st_m.seat_draws[2].dice = (4, 4)
    st_m.bag.remove(st_m.seat_draws[2].drawn_piece)
    run_step2_pose_et_revelation(st_m, AttentiveCoreAgent(bot_seed=1))
    # Vague 1 a des choix -> 1 pause ; Vague 2 n'a aucun 2e Défenseur ET double (4, 4) -> 0 pause !
    assert st_m.metrics.bga_pauses_by_step[1] == 1
    assert_assaut_pauses_valid(st_m)
    assert st_m.metrics.bga_assaut_pauses == 0
    assert st_m.metrics.phys_ops > 0

    # Choix forcé à 1 option en 4.A.1 (1 seule cible possible pour Jaguar) -> 0 pause
    st_f = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_f.tiles["#02"].status = STATUS_ACTIF
    st_f.tiles["#02"].in_bag = True
    st_f.tiles["#02"].drawn_by_seat = 0
    st_f.seat_draws[0].drawn_piece = JAGUAR_BAG_PIECE
    st_f.rayons[0].abatteuse.track_col = 3
    st_f.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    run_step4a_engagement(st_f, AttentiveCoreAgent(bot_seed=1))
    assert st_f.metrics.bga_pauses_by_step[3] == 0

    # 3) Supports neutres (mécanique complète)
    neut_cfg = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        difficulty="NORMAL",
        neutralized_tiles=frozenset(
            {"#30", "#05", "#28", "#02", "#04", "#17", "#26", "#25", "#29"}
        ),
    )
    st_n = GameState(neut_cfg)
    # #30 neutralisé : tisseur_actif_debut_tour reste False
    st_n.tiles["#30"].status = STATUS_ACTIF
    st_n.tiles["#30"].reve_col = 6
    run_step1_ecoute(st_n, GameScenario.generate(777))
    assert st_n.tisseur_actif_debut_tour is False

    # #05 neutralisé : pas d'étouffement sur le dé écarté des Oiseaux
    st_n5 = GameState(neut_cfg)
    st_n5.tiles["#05"].status = STATUS_ACTIF
    sr = neut_cfg.seat_of(PEUPLE_REPTILES)
    so = neut_cfg.seat_of(PEUPLE_OISEAUX)
    assert sr is not None and so is not None
    mp_r = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    mp_o = machine_piece(PEUPLE_OISEAUX, MACHINE_BULLDOZER)
    st_n5.seat_draws[sr].drawn_piece = mp_r
    st_n5.seat_draws[sr].dice = (3,)
    st_n5.seat_draws[so].drawn_piece = mp_o
    st_n5.seat_draws[so].dice = (3, 3)
    st_n5.bag.remove(mp_r)
    st_n5.bag.remove(mp_o)
    run_step2_pose_et_revelation(st_n5, _SilentPassAgent())
    assert st_n5.rayons[sr].abatteuse.track_col == 3

    # #28 neutralisé : entrée standard sur max(free_cols) == 5 (6 occupée par #30)
    cfg_28 = GameConfig(
        peuples=("O", "E", "I"),
        difficulty="NORMAL",
        neutralized_tiles=frozenset({"#28", "#30"}),
    )
    st_n28 = GameState(cfg_28)
    st_n28.tiles["#30"].status = STATUS_ACTIF
    st_n28.tiles["#30"].reve_col = 6
    st_n28.tiles["#28"].occupants = [0, 1]
    st_n28.hands[0] -= 1
    st_n28.hands[1] -= 1
    run_step5b_end_of_turn_constructions(st_n28, _SilentPassAgent())
    assert st_n28.tiles["#28"].status == STATUS_ACTIF
    assert st_n28.tiles["#28"].reve_col == 5

    # #02 neutralisé : n'entre pas dans le sac en 4.A.3 ; #17 neutralisé : pond 1 Insecte auto sans Bivouac
    cfg_02_17 = GameConfig(
        peuples=("M", "R", "I"),
        difficulty="NORMAL",
        neutralized_tiles=frozenset({"#02", "#17"}),
    )
    st_n02 = GameState(cfg_02_17)
    st_n02.tiles["#02"].status = STATUS_ACTIF
    st_n02.tiles["#02"].occupants = [0]
    st_n02.hands[0] -= 1
    st_n02.tiles["#17"].status = STATUS_ACTIF
    st_n02.tiles["#17"].nid_pos = (2, 1)
    st_n02.rayons[2].parcel(1).nid_id = "#17"
    st_n02.rayons[2].parcel(1).insectes = 2
    st_n02.reserve_insectes -= 2
    st_n02.rayons[1].abatteuse.track_col = 2
    st_n02.bag.remove(machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE))
    run_step4a_engagement(st_n02, AttentiveCoreAgent(bot_seed=1))
    assert st_n02.tiles["#02"].in_bag is False
    assert st_n02.tiles["#02"].occupants == [0]
    assert st_n02.rayons[2].parcel(1).insectes == 3  # Ponte de base maintenue !
    assert st_n02.rayons[1].abatteuse.track_col == 2  # Pouvoir Bivouac coupé !

    # #26 neutralisé : étouffe toujours à 2 occupants mais ne fait PAS Reculer
    cfg_26 = GameConfig(
        peuples=("M", "E", "H"),
        difficulty="NORMAL",
        neutralized_tiles=frozenset({"#26"}),
    )
    st_n26 = GameState(cfg_26)
    st_n26.tiles["#26"].status = STATUS_ACTIF
    st_n26.tiles["#26"].reve_col = 3
    st_n26.tiles["#26"].occupants = [0, 2]
    st_n26.hands[0] -= 1
    st_n26.hands[2] -= 1
    st_n26.rayons[0].abatteuse.pos = 4
    st_n26.rayons[0].abatteuse.track_col = 3
    st_n26.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    run_step4b_assaut(st_n26)
    assert st_n26.rayons[0].abatteuse.track_col == 0
    assert st_n26.rayons[0].abatteuse.pos == 4  # Pas de recul bonus !

    # #25 et #29 neutralisés : les 2 Rêves en Repousse donnent quand même leur verso commun (+1 chacun = 2)
    cfg_25_29 = GameConfig(
        peuples=("H", "E", "I"),
        difficulty="NORMAL",
        neutralized_tiles=frozenset({"#25", "#29"}),
    )
    st_ns = GameState(cfg_25_29)
    st_ns.tour = 7
    st_ns.col_sombre = [True] * 6
    st_ns.tiles["#25"].status = STATUS_EN_REPOUSSE
    st_ns.tiles["#29"].status = STATUS_EN_REPOUSSE
    res_ns = run_step5b_menage_ou_decompte(st_ns)
    assert res_ns is not None
    assert res_ns.symboles == 2

    # 4) Adaptation sans script : B3_ATTENTIF et B4_EXPERT occupent #04 actif mais pas #04 neutralisé
    def _make_harpie_state(neutralized: bool) -> GameState:
        cfg_h = GameConfig(
            peuples=("M", "O", "H"),
            difficulty="NORMAL",
            neutralized_tiles=frozenset({"#04"}) if neutralized else frozenset(),
        )
        st_h = GameState(cfg_h)
        st_h.tour = 3
        st_h.wave = 2
        st_h.tiles["#04"].status = STATUS_ACTIF
        # Retirer les autres tuiles à construire pour isoler la décision
        for tid in cfg_h.active_tiles:
            if tid != "#04":
                st_h.tiles[tid].status = STATUS_EN_REPOUSSE
                st_h.tiles[tid].repousse_epuisee = True
        st_h.rayons[0].abatteuse.pos = 4
        st_h.rayons[0].abatteuse.anneaux = 0
        st_h.patron_ray = 0
        st_h.seat_draws[0].drawn_piece = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
        st_h.seat_draws[0].dice = (5,)  # Menace frontière de #04 visible par M (seat 0)
        st_h.bag.remove(st_h.seat_draws[0].drawn_piece)
        st_h.rayons[0].parcel(4).defenseurs = []
        st_h.rayons[1].parcel(2).defenseurs = [1, 1]
        st_h.rayons[2].parcel(2).defenseurs = [2, 2]
        st_h.hands = [1, 0, 0]
        return st_h

    st_h_on = _make_harpie_state(False)
    st_h_off = _make_harpie_state(True)
    leg_on = list_legal_wave_actions(st_h_on, 0, wave=2)
    leg_off = list_legal_wave_actions(st_h_off, 0, wave=2)
    # Mettre les observations à jour avec Tisseur ou en utilisant le siège 0 qui voit sa propre menace
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        ag_on = make_agent(kind, bot_seed=7)
        ag_off = make_agent(kind, bot_seed=7)
        a_on = ag_on.choose_wave_action(st_h_on.make_observation(0), leg_on, wave=2)
        a_off = ag_off.choose_wave_action(st_h_off.make_observation(0), leg_off, wave=2)
        assert a_on == ("TUILE", "#04", False), (kind, a_on)
        assert a_off != ("TUILE", "#04", False), (kind, a_off)

    # 5) B0_FORET_SANS_DEFENSE (no_defenders_mode=True) sans erreur d'invariant
    st_b0, ag_b0 = make_game_setup(("M", "R", "O"), "NORMAL", "B0_FORET_SANS_DEFENSE", bot_seed=1)
    res_b0 = play_game(st_b0, GameScenario.generate(555), ag_b0, check_invariants=True)
    assert audit_invariants(st_b0) == []
    assert 1 <= res_b0.tour_fin <= 7


# =====================================================================
# TEST S2-03 — Étanchéité (« Jumeaux invisibles ») & Réaction au Tisseur
# =====================================================================


def test_s2_03_etancheite_jumeaux_invisibles_et_reaction_tisseur() -> None:
    cfg = GameConfig(peuples=("M", "R", "O", "H", "E", "I"), difficulty="NORMAL")
    sc1 = GameScenario.generate(20260301)
    st_a = GameState(cfg)
    run_step1_ecoute(st_a, sc1)
    st_b = st_a.clone()
    # Permuter deux tirages et dés cachés adverses (sièges 1=R et 3=H)
    st_b.seat_draws[1].drawn_piece, st_b.seat_draws[3].drawn_piece = (
        st_b.seat_draws[3].drawn_piece,
        st_b.seat_draws[1].drawn_piece,
    )
    st_b.seat_draws[1].dice, st_b.seat_draws[3].dice = (
        st_b.seat_draws[3].dice,
        st_b.seat_draws[1].dice,
    )

    def _make_panel_agents() -> list[Agent]:
        return [
            make_agent("B3_ATTENTIF", bot_seed=11),
            make_agent("B4_EXPERT", bot_seed=11),
            MixedTeamAgent(
                agents_by_peuple={
                    "O": make_agent("B4_EXPERT", bot_seed=11),
                    "M": make_agent("B3_ATTENTIF", bot_seed=11),
                },
                default_agent=make_agent("B3_ATTENTIF", bot_seed=11),
            ),
            PhaseSplitAgent(
                silence_agent=make_agent("B3_ATTENTIF", bot_seed=11),
                concertation_agent=make_agent("B4_EXPERT", bot_seed=11),
            ),
        ]

    # Vague 1 & Vague 2 sur sièges M (0) et O (2)
    for w_val in (1, 2):
        st_a.wave = w_val
        st_b.wave = w_val
        for seat in (0, 2):
            obs_a = st_a.make_observation(seat)
            obs_b = st_b.make_observation(seat)
            assert obs_a == obs_b
            leg = list_legal_wave_actions(st_a, seat, wave=w_val)
            for ag_a, ag_b in zip(_make_panel_agents(), _make_panel_agents(), strict=True):
                assert ag_a.choose_wave_action(obs_a, leg, wave=w_val) == ag_b.choose_wave_action(
                    obs_b, leg, wave=w_val
                )

    # Choix dé Oiseaux étanche
    st_a.seat_draws[2].drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE)
    st_a.seat_draws[2].dice = (1, 5)
    st_b.seat_draws[2].drawn_piece = st_a.seat_draws[2].drawn_piece
    st_b.seat_draws[2].dice = (1, 5)
    obs_oa = st_a.make_observation(2)
    obs_ob = st_b.make_observation(2)
    for ag_a, ag_b in zip(_make_panel_agents(), _make_panel_agents(), strict=True):
        assert ag_a.choose_oiseaux_die(obs_oa, st_a.seat_draws[2].drawn_piece, (1, 5)) == ag_b.choose_oiseaux_die(
            obs_ob, st_b.seat_draws[2].drawn_piece, (1, 5)
        )

    # Cas témoin #30 Tisseur de Lucioles (menaces cachées symétriques sur les 3 rayons)
    st_off = GameState(GameConfig(peuples=("M", "E", "I"), difficulty="NORMAL"))
    for rs_t in (0, 1, 2):
        st_off.rayons[rs_t].abatteuse.pos = 4
    st_off.rayons[1].abatteuse.anneaux = 0
    st_off.reserve_anneaux = 3
    st_off.seat_draws[1].drawn_piece = machine_piece(PEUPLE_ENTITES, MACHINE_ABATTEUSE)
    st_off.seat_draws[1].dice = (1,)
    st_off.seat_draws[2].drawn_piece = machine_piece(PEUPLE_INSECTES, MACHINE_BULLDOZER)
    st_off.seat_draws[2].dice = (6,)
    st_off.tisseur_actif_debut_tour = False
    st_off.wave = 2
    st_on = st_off.clone()
    st_on.tiles["#30"].status = STATUS_ACTIF
    st_on.tiles["#30"].reve_col = 4
    st_on.tisseur_actif_debut_tour = True
    leg_t = list_legal_wave_actions(st_on, 0, wave=2)
    for ag_off, ag_on in zip(_make_panel_agents(), _make_panel_agents(), strict=True):
        act_off = ag_off.choose_wave_action(st_off.make_observation(0), leg_t, wave=2)
        act_on = ag_on.choose_wave_action(st_on.make_observation(0), leg_t, wave=2)
        assert act_on[0] == "FORET" and act_on[1] == 1
        assert act_off != act_on


# =====================================================================
# TEST S2-04 — Déduction exacte du sac & Score de Brier
# =====================================================================


def test_s2_04_deduction_exacte_du_sac_et_score_de_brier() -> None:
    cfg = GameConfig(peuples=("M", "R", "O", "H"), difficulty="NORMAL")
    st = GameState(cfg)
    st.infiltre_in_bag[0] = True
    st.bag.append(infiltre_piece(PEUPLE_MAMMIFERES))
    run_step1_ecoute(st, GameScenario.generate(20260401))
    obs0 = st.make_observation(0)

    u_secret, _u_bag_only = deduce_unseen_pieces(obs0)
    assert all(p.kind not in (PIECE_KIND_PATRON, PIECE_KIND_INFILTRE) for p in u_secret)
    worlds = sample_belief_worlds(obs0, n_worlds=12, bot_seed=5, partner_reasoning=0)
    for w, _alpha in worlds:
        for s, sd in enumerate(w.seat_draws):
            if s != 0 and not obs0.seat_draws[s].is_public and sd.drawn_piece is not None:
                assert sd.drawn_piece.kind not in (PIECE_KIND_PATRON, PIECE_KIND_INFILTRE)

    # Repondération Niveau 1 en Vague 2 sur cible défendue en Vague 1 par un partenaire
    st_w2 = GameState(GameConfig(peuples=("M", "R", "O", "H"), difficulty="NORMAL"))
    st_w2.wave = 2
    st_w2.rayons[1].abatteuse.pos = 4
    st_w2.seat_draws[1].drawn_piece = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    st_w2.seat_draws[1].dice = (5,)  # SUR_PLACE -> menace rang 4 de R (seat 1)
    st_w2.seat_draws[2].drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_BULLDOZER)
    st_w2.seat_draws[2].dice = (2, 4)
    st_w2.seat_draws[3].drawn_piece = machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE)
    st_w2.seat_draws[3].dice = (1,)
    st_w2.bag = [
        bp
        for bp in st_w2.bag
        if bp
        not in (
            st_w2.seat_draws[1].drawn_piece,
            st_w2.seat_draws[2].drawn_piece,
            st_w2.seat_draws[3].drawn_piece,
        )
    ]
    # R a défendu en Vague 1 son propre rang 4
    st_w2.rayons[1].parcel(4).defenseurs = [1]
    st_w2.hands[1] = 1
    obs_w2 = st_w2.make_observation(0)
    p0 = predict_machine_column_probs(obs_w2, partner_reasoning=0, n_worlds=24, seed=9)
    p1 = predict_machine_column_probs(obs_w2, partner_reasoning=1, n_worlds=24, seed=9)
    assert p1[(PEUPLE_REPTILES, MACHINE_ABATTEUSE, 5)] > p0[(PEUPLE_REPTILES, MACHINE_ABATTEUSE, 5)]

    # Score de Brier moyen meilleur (plus bas) avec repondération Niveau 1
    b_unif_sum = 0.0
    b_l1_sum = 0.0
    for i in range(10):
        st_tr = GameState(GameConfig(peuples=("M", "R", "O", "H"), difficulty="NORMAL"))
        st_tr.wave = 2
        sc_tr = GameScenario.generate(3000 + i)
        run_step1_ecoute(st_tr, sc_tr)
        # Simuler une Vague 1 informative avec B3_ATTENTIF (chaque partenaire défend sa vraie menace)
        ag_info = AttentiveCoreAgent(bot_seed=i)
        subs: dict[int, Action] = {}
        for s in (1, 2, 3):
            if st_tr.hands[s] >= 1:
                leg_s = list_legal_wave_actions(st_tr, s, wave=1)
                subs[s] = ag_info.choose_wave_action(st_tr.make_observation(s), leg_s, wave=1)
        from engine import resolve_wave_simultaneous

        resolve_wave_simultaneous(st_tr, subs, wave=1)
        obs_obs = st_tr.make_observation(0)
        pu = predict_machine_column_probs(obs_obs, partner_reasoning=0, n_worlds=20, seed=100 + i)
        pl = predict_machine_column_probs(obs_obs, partner_reasoning=1, n_worlds=20, seed=100 + i)
        b_unif_sum += brier_score(pu, st_tr)
        b_l1_sum += brier_score(pl, st_tr)
    assert b_l1_sum <= b_unif_sum


# =====================================================================
# TEST S2-05 — Anti-triche temporelle
# =====================================================================


def test_s2_05_anti_triche_temporelle() -> None:
    cfg = GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL")
    # Tour 7, face sombre partout (case 5 SUR_PLACE -> avance 0, mod +1), M (seat 0) seul avec 1 Défenseur en main.
    # - Action A ("FORET", 0, 5, False) : M voit son propre tirage (M, ABATTEUSE) en case 5
    #   menacant DR rang 5 (3 arbres, chiffre 3 -> seuil 4, def=3 -> gap=1). Sauve +3 dans w1 ET w2 (moyenne +3.0).
    # - Action B ("FORET", 1, 5, False) : dans w1 seulement, R a (R, ABATTEUSE) en case 5
    #   menacant DR de R (4 arbres, seuil 5, def=4 -> gap=1). Sauve +4 dans w1, 0 dans w2 (moyenne +2.0).
    # - Action C ("FORET", 2, 5, False) : dans w2 seulement, R a (O, ABATTEUSE) en case 5
    #   menacant DR de O (4 arbres, seuil 5, def=4 -> gap=1). Sauve 0 dans w1, +4 dans w2 (moyenne +2.0).
    base = GameState(cfg)
    base.tour = 7
    base.wave = 2
    base.col_sombre = [True] * 6
    for tid in cfg.active_tiles:
        base.tiles[tid].status = STATUS_EN_REPOUSSE
    # Configurer M (seat 0) DR rang 5 = 3 arbres, chiffre 3 -> seuil 4
    base.rayons[0].parcel(5).chiffre_grave = 3
    base.rayons[0].parcel(5).arbres_debout = 3
    base.rayons[0].parcel(5).souches = 0
    base.palets_retires += 1
    base.rayons[0].abatteuse.pos = 5
    # Configurer R (seat 1) DR rang 5 = 4 arbres, chiffre 4 -> seuil 5
    base.rayons[1].abatteuse.pos = 5
    # Configurer O (seat 2) DR rang 5 = 4 arbres, chiffre 4 -> seuil 5
    base.rayons[2].abatteuse.pos = 5
    # Placer assez de défenseurs initiaux pour avoir gap=1 sur chacun des 3 DR
    # Utiliser des pions déjà posés (hands = [1, 0, 0] -> on ajuste hands et défenseurs proprement)
    base.rayons[0].parcel(5).defenseurs = [1, 2, 1]  # 3 -> gap=1 sur seuil 4
    base.rayons[1].parcel(5).defenseurs = [2]  # Wait: respect conservation = 2 defs per seat
    # Reinitialiser proprement avec exactement 2 défenseurs par siège en comptant les mains :
    base.rayons[0].parcel(5).defenseurs = [0]
    base.rayons[1].parcel(5).defenseurs = [1, 1]
    base.rayons[2].parcel(5).defenseurs = [2, 2]
    base.hands = [1, 0, 0]
    # Ajuster chiffre_grave pour que chaque DR ait exactement gap=1 en face sombre (+1):
    base.rayons[0].parcel(5).chiffre_grave = 1  # seuil = 2, def = 1 -> gap=1 (3 arbres debout via chiffre_grave 3 + 2 def)
    # Pour garantir conservation stricte tout en gardant 3 vs 4 arbres debout, on règle chiffre_grave = 3 (M) et 4 (R,O)
    # et on pose un surplus propre de défense via les parcelles (fast_sim autorise les tests unitaires synthétiques)
    base._fast_sim = True
    base.rayons[0].parcel(5).chiffre_grave = 3
    base.rayons[0].parcel(5).arbres_debout = 3
    base.rayons[0].parcel(5).defenseurs = [0, 1, 2]  # 3 -> seuil 4, gap=1
    base.rayons[1].parcel(5).chiffre_grave = 4
    base.rayons[1].parcel(5).arbres_debout = 4
    base.rayons[1].parcel(5).defenseurs = [1, 1, 2, 2]  # 4 -> seuil 5, gap=1
    base.rayons[2].parcel(5).chiffre_grave = 4
    base.rayons[2].parcel(5).arbres_debout = 4
    base.rayons[2].parcel(5).defenseurs = [1, 1, 2, 2]  # 4 -> seuil 5, gap=1
    base.hands = [1, 0, 0]

    mp_m = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    mp_r = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    mp_o = machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE)
    base.seat_draws[0].drawn_piece = mp_m
    base.seat_draws[0].dice = (1,)
    base.bag = [bp for bp in base.bag if bp != mp_m]

    w1 = base.clone_fast()
    w1.seat_draws[1].drawn_piece = mp_r
    w1.seat_draws[1].dice = (1,)
    w1.bag = [bp for bp in w1.bag if bp != mp_r]

    w2 = base.clone_fast()
    w2.seat_draws[1].drawn_piece = mp_o
    w2.seat_draws[1].dice = (1,)
    w2.bag = [bp for bp in w2.bag if bp != mp_o]

    obs_test = w1.make_observation(0)
    legal_test: tuple[Action, ...] = (
        ("FORET", 0, 5, False),  # A : +3 dans w1 et +3 dans w2 (moyenne +3.0)
        ("FORET", 1, 5, False),  # B : +4 dans w1 et  0 dans w2 (moyenne +2.0)
        ("FORET", 2, 5, False),  # C :  0 dans w1 et +4 dans w2 (moyenne +2.0)
    )
    ag = SearchReferenceAgent(bot_seed=0, n_worlds=2, max_wave_cands=3, beam_width=4)
    # Vérifier qu'un monde unique préfère bien B (en w1) et C (en w2),
    # tandis que la moyenne équiprobable (0.5, 0.5) choisit l'action sûre A !
    assert ag.choose_wave_action_from_worlds(
        obs_test, legal_test, [(w1, 1.0)], wave=2
    ) == ("FORET", 1, 5, False)
    assert ag.choose_wave_action_from_worlds(
        obs_test, legal_test, [(w2, 1.0)], wave=2
    ) == ("FORET", 2, 5, False)
    assert ag.choose_wave_action_from_worlds(
        obs_test, legal_test, [(w1, 0.5), (w2, 0.5)], wave=2
    ) == ("FORET", 0, 5, False)


# =====================================================================
# TEST S2-06 — Symétrie chirale et rotationnelle stricte (0.000)
# =====================================================================


def test_s2_06_symetrie_chirale_et_rotationnelle_stricte() -> None:
    by_cid: dict[int, list[object]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc)

    # 1) B3_ATTENTIF : parties complètes sur 3 cercles (3J et 4J) x 3 orientations
    for idx, cid in enumerate((1, 12, 30)):
        o_dir, o_mir = by_cid[cid][0], by_cid[cid][1]
        p_dir = o_dir.peuples  # type: ignore[attr-defined]
        p_mir = o_mir.peuples  # type: ignore[attr-defined]
        p_rot = p_dir[1:] + p_dir[:1]
        sc = GameScenario.generate(6000 + idx)
        results = [
            play_game(
                GameState(GameConfig(peuples=p_tup, difficulty="NORMAL")),
                sc,
                make_agent("B3_ATTENTIF", bot_seed=77 + idx),
                check_invariants=True,
            )
            for p_tup in (p_dir, p_mir, p_rot)
        ]
        assert results[0] == results[1] == results[2], (cid, "B3_ATTENTIF", results)

    # 2) B4_EXPERT et CROSS_PLAY : parties complètes 7 tours sur cid=1 (dir, mir, rot)
    o_dir1, o_mir1 = by_cid[1][0], by_cid[1][1]
    p_dir1 = o_dir1.peuples  # type: ignore[attr-defined]
    p_mir1 = o_mir1.peuples  # type: ignore[attr-defined]
    p_rot1 = p_dir1[1:] + p_dir1[:1]
    sc1 = GameScenario.generate(6000)
    for kind in ("B4_EXPERT", "CROSS_PLAY"):
        results = []
        for p_tup in (p_dir1, p_mir1, p_rot1):
            st = GameState(GameConfig(peuples=p_tup, difficulty="NORMAL"))
            ag = (
                make_cross_play_team(p_tup, "B4_EXPERT", "B3_ATTENTIF", bot_seed=77)
                if kind == "CROSS_PLAY"
                else make_agent(kind, bot_seed=77)
            )
            results.append(play_game(st, sc1, ag, check_invariants=True))
        assert results[0] == results[1] == results[2], (1, kind, results)

    # 3) B4_EXPERT 4J (cid=30) : invariance exacte par coup (Vague 1, Vague 2 et Accalmie 5.A)
    from bots.agents import _canonical_choice_key

    o_dir30, o_mir30 = by_cid[30][0], by_cid[30][1]
    p_dir30 = o_dir30.peuples  # type: ignore[attr-defined]
    p_mir30 = o_mir30.peuples  # type: ignore[attr-defined]
    p_rot30 = p_dir30[1:] + p_dir30[:1]
    sc30 = GameScenario.generate(6002)
    wave_keys: list[tuple[object, object]] = []
    acc_keys: list[object] = []
    for p_tup in (p_dir30, p_mir30, p_rot30):
        st = GameState(GameConfig(peuples=p_tup, difficulty="NORMAL"))
        run_step1_ecoute(st, sc30)
        seat_m = st.config.seat_of(PEUPLE_MAMMIFERES)
        assert seat_m is not None
        st.wave = 1
        ag = make_agent("B4_EXPERT", bot_seed=79)
        a1 = ag.choose_wave_action(
            st.make_observation(seat_m),
            list_legal_wave_actions(st, seat_m, wave=1),
            wave=1,
        )
        st.wave = 2
        a2 = ag.choose_wave_action(
            st.make_observation(seat_m),
            list_legal_wave_actions(st, seat_m, wave=2),
            wave=2,
        )
        wave_keys.append(
            (_canonical_choice_key(p_tup, a1), _canonical_choice_key(p_tup, a2))
        )
        st_acc = GameState(GameConfig(peuples=p_tup, difficulty="NORMAL"))
        st_acc.tour = 2
        st_acc.etape = "5A_ACCALMIE"
        st_acc.paravents_ouverts = True
        seat_r = st_acc.config.seat_of(PEUPLE_REPTILES)
        assert seat_r is not None
        st_acc.rayons[seat_r].parcel(4).defenseurs = [seat_r]
        st_acc.hands[seat_r] = 1
        st_acc.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=1)
        a_acc = ag.choose_accalmie_action(
            st_acc.make_observation(seat_r),
            list_accalmie_actions(st_acc, seat_r),
        )
        acc_keys.append(_canonical_choice_key(p_tup, a_acc))
    assert wave_keys[0] == wave_keys[1] == wave_keys[2], wave_keys
    assert acc_keys[0] == acc_keys[1] == acc_keys[2], acc_keys


# =====================================================================
# TEST S2-07 — Quatre tests de compétence à solution connue
# =====================================================================


def test_s2_07_quatre_tests_de_competence_a_solution_connue() -> None:
    # 1) Parade décisive : sauver une Coupe rase sur le Dernier Rempart
    st_p = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_p.tour = 7
    st_p.wave = 2
    st_p.col_sombre = [True] * 6
    st_p.rayons[0].abatteuse.pos = 5
    st_p.rayons[0].parcel(5).defenseurs = [0, 1]
    st_p.rayons[0].parcel(5).chiffre_grave = 4
    st_p.rayons[0].parcel(5).arbres_debout = 4
    st_p.seat_draws[0].drawn_piece = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st_p.seat_draws[0].dice = (5,)  # SUR_PLACE -> seuil 5 (gap = 3 -> +1 ou Duel aide)
    st_p.rayons[0].parcel(5).defenseurs = [0, 1, 2, 1]
    st_p.hands = [1, 0, 0]
    st_p.bag.remove(st_p.seat_draws[0].drawn_piece)
    st_p.rayons[0].parcel(5).defenseurs = [1, 1, 2]  # 3 présents, seuil 5 -> gap 2, avec Duel = Parade !
    st_p.duel_en_reserve = True
    leg_p = list_legal_wave_actions(st_p, 0, wave=2)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        ag = make_agent(kind, bot_seed=3)
        act = ag.choose_wave_action(st_p.make_observation(0), leg_p, wave=2)
        assert act[0] == "FORET" and act[1] == 0 and act[2] == 5, (kind, act)

    # 2) Dilemme d'Accalmie : conserver un Gardien productif au T2, mais l'enraciner s'il déclenche Triomphe / conversion T7
    st_keep = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_keep.tour = 2
    st_keep.etape = "5A_ACCALMIE"
    st_keep.paravents_ouverts = True
    st_keep.tiles["#04"].status = STATUS_ACTIF
    st_keep.rayons[0].parcel(2).defenseurs = [0]
    st_keep.hands[0] = 1
    st_keep.infiltre_in_bag[0] = True
    st_keep.bag.append(infiltre_piece(PEUPLE_MAMMIFERES))
    st_keep.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
    leg_k = list_accalmie_actions(st_keep, 0)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        act_k = make_agent(kind, bot_seed=1).choose_accalmie_action(
            st_keep.make_observation(0), leg_k
        )
        assert act_k == ("PASSER",), (kind, act_k)

    # Ouverture du 2e sanctuaire de Veille (quorum 3J = 2) au Tour 6 quand #01 est disponible et #05 épuisé
    st_tri = st_keep.clone()
    st_tri.tour = 6
    st_tri.col_sombre = [True, True, True, True, True, False]
    for tid in st_tri.config.active_tiles:
        if tid == "#01":
            st_tri.tiles[tid].status = STATUS_EN_REPOUSSE
            st_tri.tiles[tid].repousse_epuisee = False
            st_tri.tiles[tid].occupants = []
        elif tid == "#05":
            st_tri.tiles[tid].status = STATUS_EN_REPOUSSE
            st_tri.tiles[tid].repousse_epuisee = True
        elif tid in ("#02", "#04", "#06"):
            st_tri.tiles[tid].status = STATUS_A_CONSTRUIRE
    st_tri.tiles["#03"].status = STATUS_ACTIF
    st_tri.rayons[0].parcel(1).arbres_debout = 0
    st_tri.rayons[0].parcel(1).souches = 2
    st_tri.rayons[0].parcel(2).defenseurs = [0]
    leg_tri = list_accalmie_actions(st_tri, 0)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        act_t = make_agent(kind, bot_seed=1).choose_accalmie_action(
            st_tri.make_observation(0), leg_tri
        )
        assert act_t[0] == "ENRACINER" and act_t[1] == "#03", (kind, act_t)
    st_sp = st_tri.clone()
    st_sp.tour = 3
    st_sp.col_sombre = [True, True, False, False, False, False]
    st_sp.rayons[0].parcel(1).arbres_debout = 2
    st_sp.rayons[0].parcel(1).souches = 0
    act_sp = make_agent("STYLE_SPRINTEUR", bot_seed=1).choose_accalmie_action(
        st_sp.make_observation(0), list_accalmie_actions(st_sp, 0)
    )
    assert act_sp[0] == "ENRACINER" and act_sp[1] == "#03", act_sp

    # Conversion d'une Souche au Tour 7
    st_t7 = st_keep.clone()
    st_t7.tour = 7
    st_t7.col_sombre = [True] * 6
    st_t7.tiles["#04"].status = STATUS_A_CONSTRUIRE
    st_t7.tiles["#02"].status = STATUS_ACTIF
    st_t7.rayons[0].parcel(2).arbres_debout = 0
    st_t7.rayons[0].parcel(2).souches = 1
    leg_t7 = list_accalmie_actions(st_t7, 0)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        act_7 = make_agent(kind, bot_seed=1).choose_accalmie_action(
            st_t7.make_observation(0), leg_t7
        )
        assert act_7[0] == "ENRACINER" and act_7[1] == "#02", (kind, act_7)

    # 3) Combo de Concertation : SearchReferenceAgent étouffe M Abatteuse via Harpie #04 pour préserver la Veillée
    st_cb = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_cb.tour = 3
    st_cb.etape = "4A_ENGAGEMENT"
    st_cb.paravents_ouverts = True
    for tid in st_cb.config.active_tiles:
        if tid in ("#01", "#02", "#03"):
            st_cb.tiles[tid].status = STATUS_EN_REPOUSSE
        elif tid in ("#05", "#06"):
            st_cb.tiles[tid].status = STATUS_A_CONSTRUIRE
    st_cb.tiles["#01"].occupants = [0]
    st_cb.tiles["#03"].occupants = [1]
    st_cb.hands[0] -= 1
    st_cb.hands[1] -= 1
    st_cb.rayons[1].jetons_percee.append(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st_cb.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st_cb.tiles["#04"].status = STATUS_ACTIF
    st_cb.tiles["#04"].occupants = [2]
    st_cb.hands[2] = 1
    st_cb.rayons[0].abatteuse.track_col = 5  # Seul sur sa case -> Harpie #04 peut Étouffer !
    st_cb.rayons[2].abatteuse.track_col = 2
    st_cb.rayons[2].abatteuse.anneaux = 1  # Leurre déjà altéré -> Harpie doit viser M Abatteuse
    st_cb.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st_cb.bag.remove(machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE))
    st_cb.rayons[0].parcel(2).defenseurs = [0]
    st_cb.hands[0] = 0
    st_cb.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
    ag_exp = SearchReferenceAgent(bot_seed=0, beam_width=6, n_next_scenarios=1)
    # Exécuter la concertation via le stepper avec ag_exp
    st_sim = reconstruct_open_state(st_cb.make_observation(2))
    dec = query_concertation_decision(st_sim)
    while dec is not None:
        obs_d = st_sim.make_observation(dec.seat)
        if dec.callback_kind == "ORDER":
            ch = ag_exp.choose_order(obs_d, dec.context, dec.order_items)
        elif dec.callback_kind == "OPTION":
            ch = ag_exp.choose_option(obs_d, dec.context, dec.tile_id, dec.choices)
        else:
            ch = ag_exp.choose_accalmie_action(obs_d, dec.choices)
        dec = apply_concertation_choice(st_sim, ch)
    # Doit avoir étouffé M Abatteuse (frontière de #04), évité la 2e percée, et validé TRIOMPHE_EVEIL (2 > 1) !
    assert len(st_sim.rayons[0].jetons_percee) == 0
    assert check_triomphe_outcome(st_sim) == OUTCOME_TRIOMPHE_EVEIL

    # 4) Coopération Tambour : allié partner_reasoning >= 1 évite d'évincer le Tambour des Humains
    st_tb = GameState(GameConfig(peuples=("M", "H", "O"), difficulty="NORMAL"))
    st_tb.tour = 2
    st_tb.wave = 1
    st_tb.tambour_en_reserve = True
    st_tb.tiles["#21"].status = STATUS_ACTIF
    st_tb.tiles["#21"].reve_col = 4
    st_tb.tiles["#21"].occupants = []
    # Comparer partner_reasoning=0 vs 2 sur un Rêve libre à 2 places quand HUMAINS a un pion jouable
    ag_p1 = HeuristicParameterizedAgent(bot_seed=0, partner_reasoning=2, horizon=3)
    ag_p0 = HeuristicParameterizedAgent(bot_seed=0, partner_reasoning=0, horizon=3)
    obs_m = st_tb.make_observation(0)
    t_map = {t.tile_id: t for t in obs_m.tiles}
    h_threats: dict[tuple[int, int], float] = {}
    r_threats = tuple((0.0, 0, 0) for _ in obs_m.rayons)
    sc_p1 = ag_p1._score_wave_action(
        obs_m, ("TUILE", "#21", False), wave=1, ray_threats=r_threats, hidden_threats=h_threats, tile_map=t_map, humains_seat=1, weakest_seat=None
    )
    sc_p0 = ag_p0._score_wave_action(
        obs_m, ("TUILE", "#21", False), wave=1, ray_threats=r_threats, hidden_threats=h_threats, tile_map=t_map, humains_seat=1, weakest_seat=None
    )
    assert sc_p1 < sc_p0


# =====================================================================
# TEST S2-08 — Monotonie de l'échelle bornée sur tirages couplés
# =====================================================================


def test_s2_08_monotonie_echelle_bornee_sur_tirages_couples() -> None:
    n_pairs = 10
    totals: dict[str, float] = {
        k: 0.0
        for k in (
            "B0_FORET_SANS_DEFENSE",
            "B0_UNIFORME",
            "B1_DEBUTANT",
            "B3_ATTENTIF",
            "B4_EXPERT",
            "H1_PARAVENTS_OUVERTS",
        )
    }
    for i in range(n_pairs):
        circle = ALL_197_CIRCLES[i % 20]
        sc = GameScenario.generate(88000 + i)
        for kind in totals:
            st, ag = make_game_setup(circle.peuples, "DIFFICILE", kind, bot_seed=100 + i)
            res = play_game(st, sc, ag, check_invariants=False)
            totals[kind] += res.ratio_score

    means = {k: v / n_pairs for k, v in totals.items()}
    assert means["B0_FORET_SANS_DEFENSE"] < means["B0_UNIFORME"], means
    assert means["B0_UNIFORME"] < means["B1_DEBUTANT"], means
    assert means["B1_DEBUTANT"] < means["B3_ATTENTIF"], means
    assert means["B3_ATTENTIF"] <= means["H1_PARAVENTS_OUVERTS"], means
    assert means["B4_EXPERT"] > means["B1_DEBUTANT"], means


# =====================================================================
# TEST S2-09 — Convergence (B4 vs B5) & Jeu croisé
# =====================================================================


def test_s2_09_convergence_b4_b5_et_jeu_croise() -> None:
    b4 = make_agent("B4_EXPERT", bot_seed=5)
    b5 = make_agent("B5_QUASI_OPTIMAL", bot_seed=5)

    # 1a) Concordance B4 vs B5 : Accalmie 5.A (Triomphe immédiat, seuil Famille + 1 = 4)
    st_t = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_t.tour = 4
    st_t.etape = "5A_ACCALMIE"
    st_t.paravents_ouverts = True
    for tid in st_t.config.active_tiles:
        if tid in ("#01", "#03", "#05"):
            st_t.tiles[tid].status = STATUS_EN_REPOUSSE
        elif tid in ("#04", "#06"):
            st_t.tiles[tid].status = STATUS_A_CONSTRUIRE
    st_t.tiles["#02"].status = STATUS_ACTIF
    st_t.rayons[0].parcel(2).defenseurs = [0]
    st_t.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
    leg_t = list_accalmie_actions(st_t, 0)
    assert b4.choose_accalmie_action(st_t.make_observation(0), leg_t) == b5.choose_accalmie_action(
        st_t.make_observation(0), leg_t
    )

    # 1b) Concordance B4 vs B5 : Vague 2 (Parade décisive)
    st_w2 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_w2.tour = 7
    st_w2.wave = 2
    st_w2.col_sombre = [True] * 6
    st_w2.rayons[0].abatteuse.pos = 5
    st_w2.rayons[0].parcel(5).chiffre_grave = 4
    st_w2.rayons[0].parcel(5).arbres_debout = 4
    st_w2.rayons[0].parcel(5).defenseurs = [1, 1, 2]
    st_w2.seat_draws[0].drawn_piece = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st_w2.seat_draws[0].dice = (5,)
    st_w2.bag.remove(st_w2.seat_draws[0].drawn_piece)
    st_w2.hands = [1, 0, 0]
    st_w2.duel_en_reserve = True
    leg_w2 = list_legal_wave_actions(st_w2, 0, wave=2)
    assert b4.choose_wave_action(st_w2.make_observation(0), leg_w2, wave=2) == b5.choose_wave_action(
        st_w2.make_observation(0), leg_w2, wave=2
    )

    # 1c) Concordance B4 vs B5 : Vague 1 (défense propre rayon / tuile)
    st_w1 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_w1.tour = 3
    st_w1.wave = 1
    st_w1.rayons[0].abatteuse.pos = 4
    st_w1.seat_draws[0].drawn_piece = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st_w1.seat_draws[0].dice = (5,)
    st_w1.bag.remove(st_w1.seat_draws[0].drawn_piece)
    st_w1.rayons[0].parcel(4).defenseurs = []
    st_w1.hands = [2, 1, 1]
    leg_w1 = list_legal_wave_actions(st_w1, 0, wave=1)
    assert b4.choose_wave_action(st_w1.make_observation(0), leg_w1, wave=1) == b5.choose_wave_action(
        st_w1.make_observation(0), leg_w1, wave=1
    )

    # 1d) Concordance B4 vs B5 : choix dé Oiseaux
    st_oi = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_oi.tour = 4
    st_oi.wave = 2
    st_oi.rayons[0].abatteuse.pos = 4
    mp_o = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st_oi.seat_draws[2].drawn_piece = mp_o
    st_oi.seat_draws[2].dice = (1, 5)
    st_oi.bag.remove(mp_o)
    st_oi.rayons[0].parcel(4).defenseurs = [0, 1]
    st_oi.rayons[0].parcel(5).defenseurs = []
    st_oi.hands = [1, 1, 1]
    obs_oi = st_oi.make_observation(2)
    assert b4.choose_oiseaux_die(obs_oi, mp_o, (1, 5)) == b5.choose_oiseaux_die(obs_oi, mp_o, (1, 5))

    # 1e) Concordance B4 vs B5 : Engagement 4.A (Harpie étouffe la seule machine non altérée)
    st_4a = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_4a.tour = 3
    st_4a.etape = "4A_ENGAGEMENT"
    st_4a.paravents_ouverts = True
    for tid in st_4a.config.active_tiles:
        if tid != "#04":
            st_4a.tiles[tid].status = STATUS_EN_REPOUSSE
    st_4a.tiles["#04"].status = STATUS_ACTIF
    st_4a.tiles["#04"].occupants = [2]
    st_4a.hands[2] = 1
    st_4a.rayons[0].abatteuse.track_col = 5
    st_4a.rayons[2].abatteuse.track_col = 2
    st_4a.rayons[2].abatteuse.anneaux = 1
    st_4a.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st_4a.bag.remove(machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE))
    st_4a.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
    dec_4a = query_concertation_decision(st_4a)
    assert dec_4a is not None and dec_4a.callback_kind == "OPTION"
    obs_4a = st_4a.make_observation(dec_4a.seat)
    assert b4.choose_option(obs_4a, dec_4a.context, dec_4a.tile_id, dec_4a.choices) == b5.choose_option(
        obs_4a, dec_4a.context, dec_4a.tile_id, dec_4a.choices
    )

    # 2) Jeu croisé (B4_EXPERT + B3_ATTENTIF) surpasse nettement B1_DEBUTANT sans erreur d'invariant
    xp_sum = 0.0
    b1_sum = 0.0
    for i in range(3):
        circle = ALL_197_CIRCLES[(i * 7) % 20]
        sc = GameScenario.generate(95000 + i)
        st_xp = GameState(GameConfig(peuples=circle.peuples, difficulty="DIFFICILE"))
        ag_xp = make_cross_play_team(circle.peuples, "B4_EXPERT", "B3_ATTENTIF", bot_seed=200 + i)
        xp_sum += play_game(st_xp, sc, ag_xp, check_invariants=True).ratio_score

        st_b1, ag_b1 = make_game_setup(circle.peuples, "DIFFICILE", "B1_DEBUTANT", bot_seed=200 + i)
        b1_sum += play_game(st_b1, sc, ag_b1, check_invariants=True).ratio_score
    assert xp_sum > b1_sum


# =====================================================================
# TEST S2-10 — Chercheurs de failles (STYLE_SPRINTEUR & STYLE_SACRIFICATEUR)
# =====================================================================


def test_s2_10_chercheurs_de_failles_sprinteur_et_sacrificateur() -> None:
    # Cercle à 1 seul Animal (M, H, E) -> seulement 2 Gardiens
    one_animal = ("M", "H", "E")
    sc = GameScenario.generate(44401)
    st_sp, ag_sp = make_game_setup(one_animal, "NORMAL", "STYLE_SPRINTEUR", bot_seed=1)
    st_rm, ag_rm = make_game_setup(one_animal, "NORMAL", "STYLE_REMPART", bot_seed=1)
    play_game(st_sp, sc, ag_sp, check_invariants=True)
    play_game(st_rm, sc, ag_rm, check_invariants=True)
    g_sp, _, _ = st_sp.count_rooted_by_family()
    g_rm, _, _ = st_rm.count_rooted_by_family()
    assert st_sp.metrics.tiles_built > st_rm.metrics.tiles_built
    assert g_sp >= g_rm

    # Exécution propre des styles et équipes mixtes
    for kind in ("STYLE_SACRIFICATEUR", "STYLE_EGOISTE", "STYLE_JARDINIER", "STYLE_SABOTEUR", "STYLE_CONTROLEUR", "STYLE_ETOUFFEUR", "C1_BULLE_AVEUGLE"):
        st_k, ag_k = make_game_setup(("M", "R", "O", "H", "E", "I"), "NORMAL", kind, bot_seed=9)
        res_k = play_game(st_k, GameScenario.generate(44402), ag_k, check_invariants=True)
        assert 1 <= res_k.tour_fin <= 7

    for team_ag in (
        make_weak_link_team("M", "B3_ATTENTIF", "B1_DEBUTANT", bot_seed=3),
        make_leader_team("M", "B3_ATTENTIF", "B1_DEBUTANT", bot_seed=3),
        make_shapley_coalition_team(("M", "R", "O"), frozenset({"M", "O"}), "B3_ATTENTIF", "B1_DEBUTANT", bot_seed=3),
        PhaseSplitAgent(make_agent("B3_ATTENTIF", bot_seed=3), make_agent("B4_EXPERT", bot_seed=3)),
    ):
        st_t = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
        res_t = play_game(st_t, GameScenario.generate(44403), team_ag, check_invariants=True)
        assert 1 <= res_t.tour_fin <= 7
