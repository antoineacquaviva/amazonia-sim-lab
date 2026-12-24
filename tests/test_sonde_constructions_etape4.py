"""Tests unitaires déterministes — Sonde architecturale constructions (Piste 1 × Piste 3) & Souches."""

from __future__ import annotations

from dataclasses import replace as dataclass_replace
from typing import Any

from bots import compute_wave2_confirm_assignments, make_agent
from engine import (
    ALL_394_ORIENTED_CIRCLES,
    MACHINE_ABATTEUSE,
    OUTCOME_DECOMPTE_FINAL,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    Action,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    audit_invariants,
    build_triomphe_result,
    check_triomphe_outcome,
    compute_final_scoring,
    list_accalmie_actions,
    list_legal_wave_actions,
    machine_piece,
    play_game,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.state import (
    JEU_RC5,  # ces tests portent sur le jeu v1.0-rc5, d'avant la Clairière
)


class _PassAgent:
    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        _ = (obs, wave)
        for act in legal_actions:
            if act[0] == "FORET":
                return act
        return legal_actions[0]

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: Any, dice: tuple[int, int]
    ) -> int:
        _ = (obs, piece, dice)
        return 0

    def choose_order(
        self, obs: PlayerObservation, context: str, items: tuple[str, ...]
    ) -> tuple[str, ...]:
        _ = (obs, context)
        return items

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (obs, context, tile_id)
        for opt in options:
            if opt[0] == "BATIR":
                return opt
        return options[0]

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = (obs, legal_actions)
        return ("PASSER",)


def test_disable_triomphe_7_tours_et_triomphe_avec_repousse() -> None:
    # 1) disable_triomphe=True : aucun arrêt anticipé au Tour 3 malgré Éveil + Sommeil remplis
    cfg_no_tri = GameConfig(
        peuples=("M", "R", "H"),
        difficulty="NORMAL",
        disable_triomphe=True,
    )
    st = GameState(cfg_no_tri)
    st.tour = 3
    st.col_sombre = [False, False, False, False, True, True]
    for tid in cfg_no_tri.active_tiles:
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    assert check_triomphe_outcome(st) is None
    res = play_game(st, GameScenario.generate(881001), _PassAgent(), check_invariants=True)
    assert res.outcome == OUTCOME_DECOMPTE_FINAL
    assert res.tour_fin == 7

    # 2) disable_triomphe=False : build_triomphe_result crédite la régénération des Souches
    cfg_tri = GameConfig(
        peuples=("M", "R", "H"),
        difficulty="NORMAL",
        disable_triomphe=False,
    )
    st_t = GameState(cfg_tri)
    st_t.tour = 3
    st_t.col_sombre = [False, False, False, False, True, True]
    for tid in cfg_tri.active_tiles:
        st_t.tiles[tid].status = STATUS_EN_REPOUSSE
    st_t.patron_ray = 0
    st_t.rayons[0].parcel(2).arbres_debout = 0
    st_t.rayons[0].parcel(2).souches = 1
    out = check_triomphe_outcome(st_t)
    assert out is not None
    fin = compute_final_scoring(st_t)
    tri_res = build_triomphe_result(st_t, out)
    assert tri_res.conversions_effectives == fin.conversions_effectives == 1
    assert tri_res.score_final == fin.score_final == fin.arbres_debout + 1
    assert tri_res.symboles == fin.symboles
    assert tri_res.symboles_excedentaires == fin.symboles_excedentaires
    assert tri_res.ratio_score == fin.ratio_score


def test_piste3_build_wave2_only_vague1_tapir_et_vague2() -> None:
    cfg = GameConfig(
        **JEU_RC5,
        peuples=("M", "H", "O"),
        difficulty="NORMAL",
        build_wave2_only=True,
    )
    st = GameState(cfg)
    # Rendre actif un Gardien volontaire adjacent à M (#07) et un Rêve (#21)
    st.tiles["#07"].status = STATUS_ACTIF
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 4
    # Garder #03 (M->O) et #23 (H->O) à construire (dont un Rêve 0/2 pour tester Tambour en V2)
    assert st.tiles["#03"].status == STATUS_A_CONSTRUIRE
    assert st.tiles["#23"].status == STATUS_A_CONSTRUIRE

    # En Vague 1 : zéro pose vers une tuile A_CONSTRUIRE, mais #07 ACTIF et #21 ACTIF restent légaux
    for seat in range(3):
        leg1 = list_legal_wave_actions(st, seat, wave=1)
        for act in leg1:
            if act[0] == "TUILE":
                assert st.tiles[str(act[1])].status != STATUS_A_CONSTRUIRE, (seat, act)
    leg_m1 = list_legal_wave_actions(st, 0, wave=1)
    assert ("TUILE", "#07", False) in leg_m1
    assert ("TUILE", "#21", False) in list_legal_wave_actions(st, 2, wave=1)

    # Vérifier que la même restriction s'applique à la Mini-Tuile prêtée de #07 en Vague 1
    st_tap = GameState(cfg)
    st_tap.tiles["#07"].status = STATUS_ACTIF
    st_tap.tiles["#07"].lent_mini_to_seat = 1
    st_tap.tiles["#07"].lent_mini_in_hand = True
    st_tap.tiles["#21"].status = STATUS_ACTIF
    st_tap.tiles["#21"].reve_col = 3
    recorded_extra_legal: list[tuple[Action, ...]] = []

    class _SpyTapirAgent(_PassAgent):
        def choose_wave_action(
            self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
        ) -> Action:
            if wave == 1 and obs.own_extra_wave1_pawn:
                recorded_extra_legal.append(legal_actions)
            return super().choose_wave_action(obs, legal_actions, wave=wave)

    run_step2_pose_et_revelation(st_tap, _SpyTapirAgent())
    assert recorded_extra_legal, "Mini-Tuile supplémentaire non jouée en Vague 1"
    for act in recorded_extra_legal[0]:
        if act[0] == "TUILE":
            assert st_tap.tiles[str(act[1])].status != STATUS_A_CONSTRUIRE

    # En Vague 2 : toutes les tuiles A_CONSTRUIRE redeviennent légales (y compris Humains+Tambour sur Rêve 0/2)
    leg_h2 = list_legal_wave_actions(st, 1, wave=2)
    assert ("TUILE", "#03", False) in leg_h2
    assert ("TUILE", "#23", False) in leg_h2
    assert ("TUILE", "#23", True) in leg_h2


def test_piste1_build_end_of_turn_immobilisation_cheffe_et_tour7() -> None:
    # 1) Deux bâtisseurs sur un Nid (#16, M<->I) restent immobilisés pendant 4.A, 4.B et 5.A
    cfg = GameConfig(
        **JEU_RC5,
        peuples=("M", "I", "R"),
        difficulty="NORMAL",
        build_end_of_turn=True,
    )
    st = GameState(cfg)
    st.tour = 2
    st.hands = [1, 1, 2]
    st.tiles["#16"].occupants = [0, 1]
    run_step3_constructions(st, _PassAgent())
    assert st.tiles["#16"].status == STATUS_A_CONSTRUIRE
    assert st.tiles["#16"].occupants == [0, 1]
    assert st.hands[0] == 1 and st.hands[1] == 1
    assert audit_invariants(st) == []

    # Aucune ponte en 4.A.4
    ins_before = st.reserve_insectes
    run_step4a_engagement(st, _PassAgent())
    assert st.reserve_insectes == ins_before
    assert st.tiles["#16"].status == STATUS_A_CONSTRUIRE
    assert audit_invariants(st) == []

    # En 5.A, les bâtisseurs sur #16 ne peuvent ni INFILTRER ni ENRACINER ni TENDRE_PIEGE
    for seat in (0, 1):
        leg_acc = list_accalmie_actions(st, seat)
        assert leg_acc == (("PASSER",),)

    run_step4b_assaut(st)
    assert audit_invariants(st) == []

    res_5a = run_step5a_accalmie(st, _PassAgent())
    assert res_5a is None
    assert st.tiles["#16"].status == STATUS_ACTIF
    assert st.tiles["#16"].occupants == []
    assert st.hands[0] == 2 and st.hands[1] == 2
    assert st.metrics.builds_by_turn[1] == 1
    assert audit_invariants(st) == []

    # 1bis) Idem pour un Gardien réflexe (#01, R<->M) : zéro effet passif en 4.B avant construction fin de tour
    st_g = GameState(cfg)
    st_g.tour = 2
    st_g.hands = [1, 0, 1]
    st_g.tiles["#01"].occupants = [0, 2]
    st_g.rayons[0].abatteuse.pos = 3
    st_g.rayons[0].abatteuse.track_col = 1
    st_g.bag.remove(machine_piece("MAMMIFERES", MACHINE_ABATTEUSE))
    st_g.rayons[0].parcel(5).defenseurs = [1, 1]  # Pare la machine en 4.B (seuil 4-1=3)
    st_g.rayons[0].parcel(5).insectes = 1
    st_g.reserve_insectes -= 1
    run_step3_constructions(st_g, _PassAgent())
    assert st_g.tiles["#01"].status == STATUS_A_CONSTRUIRE
    assert audit_invariants(st_g) == []
    run_step4a_engagement(st_g, _PassAgent())
    run_step4b_assaut(st_g)
    assert audit_invariants(st_g) == []
    # #01 n'est pas encore actif -> la machine n'a PAS reculé
    assert st_g.rayons[0].abatteuse.pos == 5
    assert st_g.metrics.tile_activations.get("#01", 0) == 0
    run_step5a_accalmie(st_g, _PassAgent())
    assert st_g.tiles["#01"].status == STATUS_ACTIF
    assert st_g.metrics.builds_by_turn[1] == 1
    assert audit_invariants(st_g) == []

    # 2) Exception à chaud de #23 Le Rêve de la Cheffe en 4.A.2 sous build_end_of_turn=True
    cfg_ch = GameConfig(
        **JEU_RC5,
        peuples=("H", "O", "I"),
        difficulty="NORMAL",
        build_end_of_turn=True,
    )
    st_ch = GameState(cfg_ch)
    st_ch.tour = 2
    st_ch.tiles["#23"].status = STATUS_ACTIF
    st_ch.tiles["#23"].reve_col = 4
    st_ch.tiles["#23"].occupants = [0, 1]
    st_ch.hands = [1, 1, 2]
    # Laisser #18 (O<->I, Nid) comme seule cible construite par la Cheffe -> doit pondre en 4.A.4 du MÊME tour !
    for tid in cfg_ch.active_tiles:
        if tid not in ("#23", "#18"):
            st_ch.tiles[tid].status = STATUS_EN_REPOUSSE
    ins_before_ch = st_ch.reserve_insectes
    run_step4a_engagement(st_ch, _PassAgent())
    assert st_ch.tiles["#18"].status == STATUS_ACTIF
    assert st_ch.reserve_insectes == ins_before_ch - 1
    assert st_ch.metrics.builds_by_turn[1] == 1
    assert audit_invariants(st_ch) == []

    # 3) Tour 7 sous build_end_of_turn=True : non construit, compté dans orphan_build_pawns, et refusé par B3 & B4
    st_t7 = GameState(cfg)
    st_t7.tour = 7
    st_t7.col_sombre = [True] * 6
    st_t7.tiles["#16"].occupants = [0, 1]
    st_t7.hands = [1, 1, 2]
    run_step5a_accalmie(st_t7, _PassAgent())
    assert st_t7.tiles["#16"].status == STATUS_A_CONSTRUIRE
    assert st_t7.metrics.orphan_build_pawns == 2
    assert st_t7.metrics.builds_by_turn[6] == 0
    res_t7 = run_step5b_menage_ou_decompte(st_t7)
    assert res_t7 is not None and res_t7.outcome == OUTCOME_DECOMPTE_FINAL

    # B3_ATTENTIF et B4_EXPERT refusent de poser sur une tuile A_CONSTRUIRE au Tour 7 sous build_end_of_turn=True
    st_bot7 = GameState(
        GameConfig(
            **JEU_RC5,
            peuples=("M", "I", "R"),
            difficulty="NORMAL",
            build_end_of_turn=True,
            disable_triomphe=True,
        )
    )
    st_bot7.tour = 7
    st_bot7.col_sombre = [True] * 6
    st_bot7.paravents_ouverts = True
    st_bot7.tiles["#16"].occupants = [1]  # Même à 1/2, elle ne peut pas finir au Tour 7
    st_bot7.hands = [2, 1, 2]
    obs7 = st_bot7.make_observation(0)
    leg7 = list_legal_wave_actions(st_bot7, 0, wave=2)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        ag = make_agent(kind, bot_seed=77)
        chosen = ag.choose_wave_action(obs7, leg7, wave=2)
        if chosen[0] == "TUILE":
            assert st_bot7.tiles[str(chosen[1])].status != STATUS_A_CONSTRUIRE, (kind, chosen)


def test_coordination_vague2_sans_chasse_croise_et_symetrie_duo_0_000() -> None:
    # 1) compute_wave2_confirm_assignments à 4 joueurs :
    #    - Paire 2/2 déjà formée sur #01 (sièges 0 et 1) -> reste sur #01
    #    - Deux ouvreurs solo En réflexion sur #06 (siège 2) et #08 (siège 3) -> ralliés ensemble sur une seule tuile !
    cfg4 = GameConfig(
        peuples=("M", "R", "O", "E"),
        difficulty="NORMAL",
        build_wave2_only=True,
        build_end_of_turn=True,
        disable_triomphe=True,
    )
    st4 = GameState(cfg4)
    st4.tour = 2
    obs4 = dataclass_replace(
        st4.make_observation(2),
        tentative_wave2=(
            (0, ("TUILE", "#01", False)),
            (1, ("TUILE", "#01", False)),
            (2, ("TUILE", "#06", False)),
            (3, ("TUILE", "#08", False)),
        ),
        wave2_locked_seats=(),
    )
    asg4 = compute_wave2_confirm_assignments(obs4)
    assert asg4[0] == "#01" and asg4[1] == "#01"
    assert asg4[2] is not None and asg4[2] == asg4[3]
    assert asg4[2] != "#01"

    # 2) Ouvreur solo sans aucun partenaire En réflexion disponible -> None (signal de repli en forêt)
    obs_alone = dataclass_replace(
        st4.make_observation(2),
        tentative_wave2=(
            (0, ("FORET", 0, 5, False)),
            (1, ("FORET", 1, 5, False)),
            (2, ("TUILE", "#06", False)),
        ),
        wave2_locked_seats=(0, 1),
    )
    asg_alone = compute_wave2_confirm_assignments(obs_alone)
    assert asg_alone[2] is None
    st4_w2 = st4.clone()
    st4_w2.paravents_ouverts = True
    leg_alone = list_legal_wave_actions(st4_w2, 2, wave=2)
    retreat = make_agent("B3_ATTENTIF", bot_seed=77).choose_wave_action(
        obs_alone, leg_alone, wave=2
    )
    # Repli : l'ouvreur ne reste pas seul sur la tuile qu'il ne peut pas bâtir. Depuis le
    # recalage des tuiles du profil attentif (lot 3 du labo), le repli peut viser une autre
    # tuile utile plutôt que la forêt.
    assert retreat[:2] != ("TUILE", "#06"), retreat

    # 3) Symétrie chirale et rotationnelle stricte (0.000) sur le Duo Piste 1 + Piste 3
    by_cid: dict[int, list[Any]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc)
    p_dir = by_cid[1][0].peuples
    p_mir = by_cid[1][1].peuples
    p_rot = p_dir[1:] + p_dir[:1]
    sc = GameScenario.generate(991007)

    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        outcomes: list[Any] = []
        for p_tup in (p_dir, p_mir, p_rot):
            st_r = GameState(
                GameConfig(
                    peuples=p_tup,
                    difficulty="NORMAL",
                    disable_triomphe=True,
                    build_wave2_only=True,
                    build_end_of_turn=True,
                    wave2_confirm_pass=True,
                )
            )
            ag_r = make_agent(kind, bot_seed=55)
            if kind == "B3_ATTENTIF":
                res = play_game(st_r, sc, ag_r, check_invariants=True)
                outcomes.append(
                    (res, tuple(st_r.metrics.builds_by_turn), st_r.metrics.orphan_build_pawns)
                )
            else:
                run_step1_ecoute(st_r, sc)
                run_step2_pose_et_revelation(st_r, ag_r)
                run_step3_constructions(st_r, ag_r)
                run_step4a_engagement(st_r, ag_r)
                run_step4b_assaut(st_r)
                run_step5a_accalmie(st_r, ag_r)
                outcomes.append(
                    (
                        compute_final_scoring(st_r),
                        tuple(st_r.metrics.builds_by_turn),
                        st_r.metrics.orphan_build_pawns,
                        st_r.metrics.tiles_built,
                    )
                )
        assert outcomes[0] == outcomes[1] == outcomes[2], (kind, outcomes)


def test_jetons_machine_rayon_rase_en_boite() -> None:
    from engine import (
        MACHINE_BULLDOZER,
        PEUPLE_MAMMIFERES,
    )

    # (a) Percée qui rase le rayon 0 alors que le 2e jeton Machine attend sur une case ultérieure
    st = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    for rg in (1, 2, 3, 4):
        p = st.rayons[0].parcel(rg)
        st.palets_retires += p.arbres_debout + p.souches
        p.arbres_debout = 0
        p.souches = 0
    st.rayons[0].abatteuse.pos = 5
    st.rayons[0].bulldozer.pos = 5
    # Abatteuse perce en case 3 (coupe rase rang 5), Bulldozer attend en case 5
    st.rayons[0].abatteuse.track_col = 3
    st.rayons[0].bulldozer.track_col = 5
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st.metrics.draws_machine = 2
    assert audit_invariants(st) == []

    run_step4b_assaut(st)
    assert st.rayons[0].est_rase is True
    # 2e jeton (Bulldozer) immédiatement rangé en boîte dès le rasage
    assert st.rayons[0].bulldozer.track_col == 0
    assert st.rayons[0].bulldozer.jeton_boite is True
    assert st.metrics.m_fate_rayon_rase == 1
    assert st.metrics.total_machine_fates() == st.metrics.draws_machine == 2
    # 1er jeton (Abatteuse) reste en jetons_percee jusqu'au Ménage
    assert st.rayons[0].abatteuse.jeton_boite is False
    assert st.rayons[0].jetons_percee == [machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)]
    assert audit_invariants(st) == []

    # Au Ménage 5.B, le jeton de Percée du rayon rasé va dans la boîte (pas dans le sac)
    bag_before = list(st.bag)
    res_5b = run_step5b_menage_ou_decompte(st)
    assert res_5b is None
    assert st.rayons[0].jetons_percee == []
    assert st.rayons[0].abatteuse.jeton_boite is True
    assert machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE) not in st.bag
    assert machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER) not in st.bag
    assert st.bag == bag_before
    assert audit_invariants(st) == []

    # (b) Jeton Machine d'un rayon déjà rasé présent dans le sac lors de l'Écoute (run_step1_ecoute)
    st_b = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    for rg in range(1, 6):
        p = st_b.rayons[0].parcel(rg)
        st_b.palets_retires += p.arbres_debout + p.souches
        p.arbres_debout = 0
        p.souches = 0
    st_b.rayons[0].est_rase = True
    st_b.rayons[0].abatteuse.retiree = True
    st_b.rayons[0].abatteuse.pos = 0
    st_b.rayons[0].bulldozer.retiree = True
    st_b.rayons[0].bulldozer.pos = 0
    target_bp = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    assert target_bp in st_b.bag
    assert audit_invariants(st_b) == []

    # Chercher une graine déterministe où target_bp est pioché en premier au Tour 1
    chosen_sc: GameScenario | None = None
    for seed in range(1, 500):
        sc_try = GameScenario.generate(seed)
        prios = sc_try.bag_priorities[1]
        first_bp = min(st_b.bag, key=lambda bp: prios[bp])
        if first_bp == target_bp:
            chosen_sc = sc_try
            break
    assert chosen_sc is not None

    draws_before = st_b.metrics.draws_machine
    run_step1_ecoute(st_b, chosen_sc)
    assert st_b.rayons[0].abatteuse.jeton_boite is True
    assert target_bp not in st_b.bag
    # Le jeton mis en boîte n'est pas compté dans draws_machine et le joueur a repioché
    assert st_b.clause_counters["jeton_rayon_rase_remis_sac"] >= 1
    assert all(
        sd.drawn_piece != target_bp for sd in st_b.seat_draws
    )
    assert st_b.metrics.draws_machine >= draws_before + 1
    assert audit_invariants(st_b) == []


def test_ordre_fixe_jaguar_puis_boto_sans_arret_bga() -> None:
    from engine import (
        BOTO_BAG_PIECE,
        JAGUAR_BAG_PIECE,
        PEUPLE_REPTILES,
    )

    st = GameState(GameConfig(peuples=("M", "R", "E"), difficulty="NORMAL"))
    st.tiles["#02"].status = STATUS_ACTIF
    st.tiles["#02"].in_bag = True
    st.tiles["#02"].drawn_by_seat = 0
    st.tiles["#08"].status = STATUS_ACTIF
    st.tiles["#08"].in_bag = True
    st.tiles["#08"].drawn_by_seat = 1
    st.seat_draws[0].drawn_piece = JAGUAR_BAG_PIECE
    st.seat_draws[1].drawn_piece = BOTO_BAG_PIECE
    # 2 machines sur la piste pour que #02 ait un choix non trivial
    st.rayons[0].abatteuse.track_col = 2
    st.rayons[1].abatteuse.track_col = 4
    st.bag.remove(machine_piece("MAMMIFERES", MACHINE_ABATTEUSE))
    st.bag.remove(machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE))
    assert audit_invariants(st) == []

    order_calls: list[str] = []
    option_order: list[str] = []

    class _Spy4A1Agent(_PassAgent):
        def choose_order(
            self, obs: PlayerObservation, context: str, items: tuple[str, ...]
        ) -> tuple[str, ...]:
            order_calls.append(context)
            return items

        def choose_option(
            self,
            obs: PlayerObservation,
            context: str,
            tile_id: str,
            options: tuple[Action, ...],
        ) -> Action:
            option_order.append(context)
            return options[0]

    run_step4a_engagement(st, _Spy4A1Agent())
    assert order_calls == []
    assert option_order[:2] == ["STEP4A1_JAGUAR", "STEP4A1_BOTO"]
    assert st.tiles["#02"].in_bag is False
    assert st.tiles["#08"].in_bag is False
    assert audit_invariants(st) == []


def test_double_binome_vague2_et_photographie_t1_t7() -> None:
    from bots import SearchReferenceAgent

    # 1) Double binôme simulé en Vague 2 par SearchReferenceAgent
    cfg4 = GameConfig(
        peuples=("M", "R", "O", "E"),
        difficulty="NORMAL",
        disable_triomphe=True,
    )
    st4 = GameState(cfg4)
    st4.tour = 2
    st4.wave = 2
    subs: dict[int, Action] = {
        0: ("TUILE", "#01", False),
        1: ("TUILE", "#05", False),
        2: ("TUILE", "#06", False),
        3: ("TUILE", "#08", False),
    }
    agent_s = SearchReferenceAgent(bot_seed=12)
    agent_s._simulate_w2_confirm_on_subs(st4, subs)
    by_tile: dict[str, list[int]] = {}
    for s, act in subs.items():
        if act[0] == "TUILE":
            by_tile.setdefault(str(act[1]), []).append(s)
    assert len(by_tile) == 2
    assert all(len(v) == 2 for v in by_tile.values())

    # 2) Partie complète 7 tours à 6 joueurs : 7 snapshots de longueur 34 et zéro invariant violé
    cfg6 = GameConfig(
        peuples=("M", "R", "O", "H", "E", "I"),
        difficulty="NORMAL",
        disable_triomphe=True,
    )
    st6 = GameState(cfg6)
    res6 = play_game(
        st6,
        GameScenario.generate(20261221),
        make_agent("B3_ATTENTIF", bot_seed=99),
        check_invariants=True,
    )
    assert res6.outcome == OUTCOME_DECOMPTE_FINAL
    assert res6.tour_fin == 7
    assert len(st6.metrics.turn_snapshots) == 7
    assert [int(sn[0]) for sn in st6.metrics.turn_snapshots] == [1, 2, 3, 4, 5, 6, 7]
    assert all(len(sn) == 34 for sn in st6.metrics.turn_snapshots)
    assert audit_invariants(st6) == []

