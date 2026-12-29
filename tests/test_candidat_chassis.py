"""Tests unitaires du châssis candidat v1_0_candidat (Lot 2.A)."""

from __future__ import annotations

from bots import make_agent
from engine.assises import (
    ALL_197_CIRCLES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
)
from engine.candidat import (
    ETIQ_CLOTURE,
    candidat_list_accalmie_actions,
    candidat_list_last_accalmie_enraciner,
    candidat_run_ecoute,
    get_registered_effects,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID
from engine.core import (
    advance_until_decision,
    apply_decision,
    dispatch_agent_decision,
    init_turn_cursor,
    play_game,
)
from engine.rng import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PATRON_PIECE,
    GameScenario,
    infiltre_piece,
    machine_piece,
)
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    TAC_SUR_PLACE,
    GameConfig,
    GameState,
    TacticFace,
    TurnCursor,
    assert_assaut_pauses_valid,
    audit_invariants,
)


def _circle(n: int, *, require: tuple[str, ...] = (), key: str | None = None) -> tuple[str, ...]:
    for c in ALL_197_CIRCLES:
        if key is not None and c.key == key:
            return c.peuples
        if len(c.peuples) == n and all(p in c.peuples for p in require):
            return c.peuples
    raise AssertionError(f"Cercle introuvable n={n} require={require} key={key}")


def _set_col1_tactic(cfg: GameConfig, tac: TacticFace) -> None:
    faces = cfg._tactic_faces
    object.__setattr__(cfg, "_tactic_faces", ((tac, tac), *faces[1:]))


def test_pure_seven_turns_without_central_card() -> None:
    for key in ("N4-MHRE", "N4-MHOE", "N4-RHOE"):
        cfg = GameConfig(
            peuples=_circle(4, key=key),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=None,
        )
        st = GameState(cfg)
        ag = make_agent("B0_UNIFORME", bot_seed=101)
        res = play_game(st, GameScenario.generate(202601), ag, check_invariants=True)
        assert res.tour_fin == 7
        assert res.outcome == OUTCOME_DECOMPTE_FINAL
        assert st.central_track is None
        assert_assaut_pauses_valid(st)
        assert audit_invariants(st) == []


def test_patron_and_infiltre_no_redraw_no_die_no_recul() -> None:
    peuples = _circle(4, require=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    sc = GameScenario.generate(55001)
    st = GameState(cfg)
    # Force l'ordre de tirage : premier siège présent tire PATRON, deuxième tire son infiltré
    present_order = [p for p in sc.draw_seat_order[1] if p in cfg.peuples]
    first_p = present_order[0]
    second_p = present_order[1]
    s1 = cfg.seat_of(first_p)
    s2 = cfg.seat_of(second_p)
    assert s1 is not None and s2 is not None

    # Injecte un infiltré pour s2 dans le sac
    st.infiltre_in_bag[s2] = True
    st.hands[s2] = 1
    inf_bp = infiltre_piece(second_p)
    st.bag.append(inf_bp)

    # Priorité artificielle en mettant toutes les autres pièces à 1.0 sauf PATRON et infiltré
    from types import MappingProxyType

    prio = dict(sc.bag_priorities[1])
    for k in prio:
        prio[k] = 0.9
    prio[PATRON_PIECE] = 0.01
    prio[inf_bp] = 0.02
    sc_mod = GameScenario(
        scenario_seed=sc.scenario_seed,
        bag_priorities=MappingProxyType({**sc.bag_priorities, 1: MappingProxyType(prio)}),
        draw_seat_order=sc.draw_seat_order,
        dice_rolls=sc.dice_rolls,
    )
    candidat_run_ecoute(st, sc_mod)
    assert st.patron_ray == s1
    assert st.seat_draws[s1].patron_drawn_this_turn is True
    assert st.seat_draws[s1].drawn_piece is None
    assert st.seat_draws[s1].dice == ()
    assert st.infiltre_in_bag[s2] is False
    assert st.hands[s2] == 2
    assert st.seat_draws[s2].infiltre_returned_owner == s2
    assert st.seat_draws[s2].drawn_piece is None
    assert st.seat_draws[s2].dice == ()
    assert audit_invariants(st) == []


def test_zero_jetons_percee_and_razed_sector_redraw() -> None:
    """Règle 3B : aucune mise en boîte ni repioche — les jetons d'un secteur rasé retournent au sac."""
    peuples = _circle(3, require=(PEUPLE_MAMMIFERES,))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    ray0 = st.rayons[0]
    # Laisse uniquement le Cœur boisé avec 1 arbre debout pour provoquer le rasage dès la 1re Percée
    for r in range(1, 5):
        p = ray0.parcel(r)
        st.palets_retires += p.arbres_debout + p.souches
        p.arbres_debout = 0
        p.souches = 0
    p5 = ray0.parcel(5)
    st.palets_retires += (p5.arbres_debout - 1) + p5.souches
    p5.arbres_debout = 1
    p5.souches = 0
    ray0.abatteuse.pos = 5
    ray0.bulldozer.pos = 5
    ray0.abatteuse.track_col = 1
    ray0.bulldozer.track_col = 3  # second jeton encore sur une case ultérieure
    ab_bp = machine_piece(cfg.peuples[0], MACHINE_ABATTEUSE)
    bull_bp = machine_piece(cfg.peuples[0], MACHINE_BULLDOZER)
    st.bag.remove(ab_bp)
    st.bag.remove(bull_bp)
    st.paravents_ouverts = True
    st.etape = "3_OUVERTURE_ASSAUT"
    st.turn_cursor = TurnCursor(stage="CAND_STEP3_ASSAUT", assaut_col=1, assaut_sub="T2_INIT")
    _set_col1_tactic(cfg, TacticFace(TAC_SUR_PLACE, 0, 1))

    req = advance_until_decision(st, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert req is None
    assert ray0.est_rase is True
    assert not ray0.jetons_percee
    assert ray0.abatteuse.retiree is False and ray0.bulldozer.retiree is False
    assert ray0.abatteuse.jeton_boite is False
    assert ray0.bulldozer.jeton_boite is False
    assert ab_bp in st.bag
    assert bull_bp in st.bag
    assert ray0.bulldozer.track_col == 0
    assert audit_invariants(st) == []

    # Écoute suivante : si le jeton d'un secteur rasé est tiré, il retourne au sac sans dé ni repioche
    from types import MappingProxyType

    sc_next = GameScenario.generate(55099)
    prio_n = dict(sc_next.bag_priorities[2])
    for k in prio_n:
        prio_n[k] = 0.9
    prio_n[bull_bp] = 0.01
    sc_next_mod = GameScenario(
        scenario_seed=sc_next.scenario_seed,
        bag_priorities=MappingProxyType({**sc_next.bag_priorities, 2: MappingProxyType(prio_n)}),
        draw_seat_order=sc_next.draw_seat_order,
        dice_rolls=sc_next.dice_rolls,
    )
    st.tour = 2
    candidat_run_ecoute(st, sc_next_mod)
    assert ray0.bulldozer.jeton_boite is False
    assert bull_bp in st.bag
    first_draw_seat = cfg.seat_of(
        next(p for p in sc_next.draw_seat_order[2] if p in cfg.peuples)
    )
    assert first_draw_seat is not None
    assert st.seat_draws[first_draw_seat].drawn_piece is None
    assert st.seat_draws[first_draw_seat].dice == ()
    assert st.seat_draws[first_draw_seat].patron_drawn_this_turn is False
    assert audit_invariants(st) == []


def test_infiltrer_restricted_to_own_sector_with_machine() -> None:
    peuples = _circle(3, require=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    # Place 1 pion du siège 0 dans son propre secteur SANS machine (parcelle 4)
    # et 1 pion dans le secteur allié 1 AVEC machine
    st.hands[0] = 0
    st.rayons[0].parcel(4).defenseurs.append(0)
    m_pos_1 = st.rayons[1].abatteuse.pos
    st.rayons[1].parcel(m_pos_1).defenseurs.append(0)
    acts_no = candidat_list_accalmie_actions(st, 0)
    assert not any(a[0] == "INFILTRER" for a in acts_no)

    # Déplace le pion du siège 0 sur la parcelle portant son Abatteuse
    st.rayons[0].parcel(4).defenseurs.remove(0)
    m_pos_0 = st.rayons[0].abatteuse.pos
    st.rayons[0].parcel(m_pos_0).defenseurs.append(0)
    acts_yes = candidat_list_accalmie_actions(st, 0)
    assert ("INFILTRER", 0, m_pos_0) in acts_yes


def test_reptiles_tendre_piege_reserve_and_deplacer() -> None:
    peuples = _circle(3, require=(PEUPLE_REPTILES,))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    sr = cfg.seat_of(PEUPLE_REPTILES)
    assert sr is not None
    # Dotation candidat Reptiles : 1 posé + 2 en réserve = 3 total
    assert st.reserve_pieges == 2
    assert cfg._expected_piege == 3
    st.hands[sr] = 1
    st.rayons[sr].parcel(1).defenseurs.append(sr)
    acts = candidat_list_accalmie_actions(st, sr)
    assert any(a[0] == "TENDRE_PIEGE" and a[3] == "RESERVE" for a in acts)
    assert any(a[0] == "TENDRE_PIEGE" and isinstance(a[3], tuple) for a in acts)
    assert audit_invariants(st) == []


def test_tenir_coute_que_coute_zero_one_two_lone_duel_and_standup() -> None:
    peuples = _circle(3, require=(PEUPLE_MAMMIFERES, PEUPLE_OISEAUX))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    sm = cfg.seat_of(PEUPLE_MAMMIFERES)
    assert sm is not None
    ray = st.rayons[sm]
    # Parcelle 3 : chiffre gravé 2, Sur place (+1) => Force = 3
    # 1 Défenseur Mammifères + Duel (+1) = Défense 2 == Force - 1 => question Tenir !
    p3 = ray.parcel(3)
    st.hands[sm] = 0
    p3.defenseurs = [sm]
    p3.duel = True
    st.duel_en_reserve = False
    # Place le 2e pion Mammifères en réserve/main ou sur parcelle 4 pour tester 2 Tenir
    p4 = ray.parcel(4)
    p4.defenseurs = [sm]
    ray.abatteuse.pos = 3
    ray.bulldozer.pos = 3
    ray.abatteuse.track_col = 1
    ray.bulldozer.track_col = 1
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st.paravents_ouverts = True
    st.etape = "3_OUVERTURE_ASSAUT"
    st.turn_cursor = TurnCursor(stage="CAND_STEP3_ASSAUT", assaut_col=1, assaut_sub="T2_INIT")
    _set_col1_tactic(cfg, TacticFace(TAC_SUR_PLACE, 0, 1))

    # 1) Cas « Tenir » sur Abatteuse : pion couché, Duel reste seul (= 0 défense au Bulldozer suivant !)
    req = advance_until_decision(st, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert req is not None and req.kind == "ASSAUT_CHOICE"
    assert req.seat == sm and req.options == (("TENIR",), ("LAISSER_PERCER",))
    apply_decision(st, ("TENIR",), actor_seat=sm, request_id=req.request_id)
    # Le Bulldozer suivant ne trouve que Duel seul (0 Défenseurs => Défense == 0 => Percée immédiate sans question)
    req2 = advance_until_decision(st, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert req2 is None
    assert st.couches[sm] == 1
    assert p3.defenseurs == []
    assert p3.duel is True
    assert_assaut_pauses_valid(st)
    assert audit_invariants(st) == []

    # Vérifie que le pion couché est exclu de l'Accalmie et de la Dernière Accalmie
    assert st.hands[sm] == 0
    assert st.couches[sm] == 1
    p4.defenseurs.clear()
    st.hands[sm] = 1  # un pion en main, un couché
    assert not any(a[0] == "INFILTRER" for a in candidat_list_accalmie_actions(st, sm))
    assert candidat_list_last_accalmie_enraciner(st, sm) == (("PASSER",),)

    # 2) Redressement à l'Ouverture suivante
    st.turn_cursor = TurnCursor(stage="CAND_STEP3_OUVERTURE")
    req3 = advance_until_decision(st, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert req3 is None
    assert st.couches[sm] == 0
    assert st.hands[sm] == 2
    assert audit_invariants(st) == []

    # 3) Cas « 2 pions couchés » sur deux Combats distincts
    st2 = GameState(cfg)
    ray2 = st2.rayons[sm]
    st2.hands[sm] = 0
    # Parcelle 1 (gravé 1, Sur place => Force 2) : 1 pion => Tenir #1
    ray2.parcel(1).defenseurs = [sm]
    # Parcelle 1 gravé 1, Sur place => Force 2 ; on ajoute 1 pion + 1 Duel sur parcelle 3 (Force 3) => Tenir #2
    ray2.parcel(3).defenseurs = [sm]
    ray2.parcel(3).duel = True
    st2.duel_en_reserve = False
    ray2.abatteuse.pos = 1
    ray2.bulldozer.pos = 3
    ray2.abatteuse.track_col = 1
    ray2.bulldozer.track_col = 1
    st2.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st2.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st2.paravents_ouverts = True
    st2.turn_cursor = TurnCursor(stage="CAND_STEP3_ASSAUT", assaut_col=1, assaut_sub="T2_INIT")
    r_a = advance_until_decision(st2, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert r_a is not None and r_a.kind == "ASSAUT_CHOICE"
    apply_decision(st2, ("TENIR",), actor_seat=sm, request_id=r_a.request_id)
    r_b = advance_until_decision(st2, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert r_b is not None and r_b.kind == "ASSAUT_CHOICE"
    apply_decision(st2, ("TENIR",), actor_seat=sm, request_id=r_b.request_id)
    r_end = advance_until_decision(st2, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert r_end is None
    assert st2.couches[sm] == 2
    assert audit_invariants(st2) == []


def test_derniere_accalmie_disputed_payment_m_r_o() -> None:
    """Règle 1B : Dernière Accalmie simultanée à 1 action max par joueur et payeur canonique dédoublonné."""
    peuples = _circle(3, require=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    sm = cfg.seat_of(PEUPLE_MAMMIFERES)
    sr = cfg.seat_of(PEUPLE_REPTILES)
    so = cfg.seat_of(PEUPLE_OISEAUX)
    assert sm is not None and sr is not None and so is not None

    st_base = GameState(cfg)
    t_mo = next(
        tid for tid in cfg.active_tiles
        if cfg.protecteur_seat(tid) == sm and cfg.voisin_seat(tid) == so
        and CATALOG_30_TILES[tid].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
    )
    t_mr = next(
        tid for tid in cfg.active_tiles
        if cfg.protecteur_seat(tid) == sm and cfg.voisin_seat(tid) == sr
        and CATALOG_30_TILES[tid].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
    )
    st_base.tiles[t_mo].status = STATUS_ACTIF
    st_base.tiles[t_mr].status = STATUS_ACTIF
    st_base.hands[sm] = 0
    st_base.rayons[sm].parcel(1).defenseurs = [sm]
    st_base.rayons[so].parcel(1).defenseurs = [sm]

    s = st_base.clone()
    s.turn_cursor = TurnCursor(stage="CAND_STEP4_DERNIERE_ACCALMIE_INIT")
    r1 = advance_until_decision(s, None, stop_at_stage="CAND_STEP4_DECOMPTE_EFFECTS")
    assert r1 is not None and r1.seat == sm
    # Un seul représentant payeur canonique par tuile cible (dédoublonné)
    enr_mo = [o for o in r1.options if o[0] == "ENRACINER" and o[1] == t_mo]
    enr_mr = [o for o in r1.options if o[0] == "ENRACINER" and o[1] == t_mr]
    assert len(enr_mo) == 1
    assert len(enr_mr) == 1
    apply_decision(s, enr_mo[0], actor_seat=sm, request_id=r1.request_id)
    # 1 seule action maximum par joueur : plus de 2e demande pour sm
    r2 = advance_until_decision(s, None, stop_at_stage="CAND_STEP4_DECOMPTE_EFFECTS")
    assert r2 is None
    assert s.tiles[t_mo].status == "EN_REPOUSSE"
    assert s.tiles[t_mr].status == STATUS_ACTIF
    assert audit_invariants(s) == []


def test_nid_construction_lays_egg_same_cloture() -> None:
    peuples = _circle(3, require=(PEUPLE_INSECTES, PEUPLE_MAMMIFERES))
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    nid_id = next(
        tid for tid in cfg.active_tiles if CATALOG_30_TILES[tid].famille == FAMILLE_NID
    )
    assert nid_id in get_registered_effects(ETIQ_CLOTURE)
    ts = st.tiles[nid_id]
    ts.status = STATUS_A_CONSTRUIRE
    ts.occupants = [0, 1]
    st.hands[0] -= 1
    st.hands[1] -= 1
    res_before = st.reserve_insectes
    st.turn_cursor = TurnCursor(stage="CAND_STEP4_CONSTRUCTIONS_INIT")
    req = advance_until_decision(st, None, stop_at_stage="TURN_START")
    assert req is not None and req.context == "CAND_PLACEMENT_NID"
    apply_decision(st, req.options[0], actor_seat=req.seat, request_id=req.request_id)
    nxt = advance_until_decision(st, None, stop_at_stage="TURN_START")
    assert nxt is None
    assert ts.status == STATUS_ACTIF
    assert st.reserve_insectes == res_before - 1
    assert audit_invariants(st) == []


def test_random_and_stepwise_clone_resume_candidat_games() -> None:
    # Vérifie que B0_UNIFORME et B0_FAMILLES terminent 100 % des tailles 3..6J sans violation
    for idx, n in enumerate((3, 4, 5, 6)):
        for diff in ("NORMAL", "DIFFICILE"):
            for kind in ("B0_UNIFORME", "B0_FAMILLES"):
                cfg = GameConfig(
                    peuples=_circle(n, require=(PEUPLE_HUMAINS,) if n >= 4 else ()),
                    difficulty=diff,
                    ruleset_profile=RULESET_PROFILE_CANDIDAT,
                    central_card_override=None,
                )
                sc = GameScenario.generate(7000 + idx * 17 + len(diff) + len(kind))
                st = GameState(cfg)
                ag = make_agent(kind, bot_seed=8000 + idx)
                res = play_game(st, sc, ag, check_invariants=True)
                assert 1 <= res.tour_fin <= 7
                assert_assaut_pauses_valid(st)
                assert audit_invariants(st) == []

    # Test pas-à-pas avec clone/reprise en cours de partie
    cfg_r = GameConfig(
        peuples=_circle(4, require=(PEUPLE_OISEAUX, PEUPLE_INSECTES)),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    sc_r = GameScenario.generate(99911)
    st_r = GameState(cfg_r)
    ag_r = make_agent("B0_UNIFORME", bot_seed=99922)
    init_turn_cursor(st_r, "TURN_START")
    checked = False
    while True:
        req = advance_until_decision(st_r, sc_r)
        if req is None:
            break
        if not checked and st_r.tour == 2:
            checked = True
            c_fast = st_r.clone_fast()
            assert c_fast.fast_board_key() == st_r.fast_board_key()
            ch = dispatch_agent_decision(st_r, req, ag_r)
            apply_decision(st_r, ch, sc_r, actor_seat=req.seat, request_id=req.request_id)
            apply_decision(c_fast, ch, sc_r, actor_seat=req.seat, request_id=req.request_id)
            assert c_fast.fast_board_key() == st_r.fast_board_key()
            continue
        ch = dispatch_agent_decision(st_r, req, ag_r)
        apply_decision(st_r, ch, sc_r, actor_seat=req.seat, request_id=req.request_id)
    assert checked
    assert st_r.result is not None
    assert_assaut_pauses_valid(st_r)
    assert audit_invariants(st_r) == []


def test_pose_muette_no_voluntary_pass_and_uncapped() -> None:
    from engine.candidat import candidat_list_legal_wave_actions

    cfg = GameConfig(
        peuples=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    st.tiles["#02"].status = STATUS_ACTIF
    st.tiles["#02"].occupants = [0, 1]  # déjà 2 Défenseurs dessus
    st.hands[2] = 1
    acts_v1 = candidat_list_legal_wave_actions(st, 2, wave=1)
    assert ("PASSER",) not in acts_v1
    assert ("TUILE", "#02", False) in acts_v1  # sans plafond !
    acts_v2 = candidat_list_legal_wave_actions(st, 2, wave=2)
    assert ("PASSER",) not in acts_v2
    assert ("TUILE", "#02", False) in acts_v2
    # Main vide -> PASSER obligatoire
    st.hands[2] = 0
    assert candidat_list_legal_wave_actions(st, 2, wave=1) == (("PASSER",),)


def test_oiseaux_die_double_and_v2_confidentiality() -> None:
    cfg = GameConfig(
        peuples=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    so = cfg.seat_of(PEUPLE_OISEAUX)
    assert so is not None

    # Cas 1 : double -> 0 DecisionRequest OISEAUX_DIE
    st = GameState(cfg)
    st.wave1_available = [True, True, True]
    st.wave2_available = [True, True, True]
    sd = st.seat_draws[so]
    sd.drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE)
    sd.dice = (4, 4)
    st.turn_cursor = TurnCursor(
        stage="CAND_STEP2_V2",
        w2_active_seats=(0, 1, 2),
        w2_idx=3,
        w2_subs=((0, ("FORET", 0, 1, False)), (1, ("FORET", 1, 1, False)), (2, ("FORET", 2, 1, False))),
        w2_locked=((0, True), (1, True), (2, True)),
    )
    req = advance_until_decision(st, None, stop_at_stage="CAND_STEP2_FINISH")
    assert req is None
    assert sd.kept_die == 4 and sd.discarded_die == 4 and sd.chosen_die_idx == 0

    # Cas 2 : dés différents -> pas de fuite en V2, puis vue provisoire initiale en CONFIRM
    st2 = GameState(cfg)
    st2.wave1_available = [True, True, True]
    st2.wave2_available = [True, True, True]
    sd2 = st2.seat_draws[so]
    sd2.drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE)
    sd2.dice = (2, 5)
    st2.turn_cursor = TurnCursor(
        stage="CAND_STEP2_V2",
        w2_active_seats=(0, 1, 2),
        w2_idx=3,
        w2_subs=((0, ("FORET", 0, 1, False)), (1, ("FORET", 1, 2, False)), (2, ("FORET", 2, 1, False))),
        w2_locked=((0, False), (1, True), (2, True)),
        w2_legal=(
            (0, (("FORET", 0, 1, False), ("FORET", 0, 3, False))),
            (1, (("FORET", 1, 2, False),)),
            (2, (("FORET", 2, 1, False),)),
        ),
    )
    r_pre = advance_until_decision(st2, None, stop_at_stage="CAND_STEP2_FINISH")
    assert r_pre is not None and r_pre.context == "CAND_OISEAUX_DIE_V2"
    assert r_pre.tentative_wave2 == ()
    assert r_pre.wave2_locked_seats == ()
    apply_decision(st2, 0, None, actor_seat=so, request_id=r_pre.request_id)
    r_conf = advance_until_decision(st2, None, stop_at_stage="CAND_STEP2_FINISH")
    assert r_conf is not None and r_conf.context == "CAND_VAGUE2_CONFIRM" and r_conf.seat == 0
    # Le siège 0 révise vers (0, 3) ; Oiseaux doit voir la pose provisoire INITIALE (0, 1) du siège 0 !
    apply_decision(st2, ("FORET", 0, 3, False), None, actor_seat=0, request_id=r_conf.request_id)
    r_ois = advance_until_decision(st2, None, stop_at_stage="CAND_STEP2_FINISH")
    assert r_ois is not None and r_ois.context == "CAND_OISEAUX_DIE_CONFIRM" and r_ois.seat == so
    assert dict(r_ois.tentative_wave2)[0] == ("FORET", 0, 1, False)


def test_c1b_surplus_ouverture_and_menage_return() -> None:
    from engine.candidat import skim_tile_or_request

    # Rêve #21 protégé par Humains, avec 3 Défenseurs sans Entités -> auto-résolu (invariant)
    cfg = GameConfig(
        peuples=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX, PEUPLE_HUMAINS),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 4
    st.hands[0] = 1
    st.hands[1] = 1
    st.hands[2] = 1
    st.tiles["#21"].occupants = [0, 1, 2]
    assert skim_tile_or_request(st, "#21") is None
    assert len(st.tiles["#21"].occupants) == 2
    assert sum(st.surplus_debout) == 1
    assert audit_invariants(st) == []

    # Gardien #02 avec 3 couleurs distinctes -> demande au Protecteur avec paires triées
    st2 = GameState(cfg)
    st2.tiles["#02"].status = STATUS_ACTIF
    st2.hands[0] = 1
    st2.hands[1] = 1
    st2.hands[2] = 1
    st2.tiles["#02"].occupants = [0, 1, 2]
    st2.etape = "3_OUVERTURE_ASSAUT"
    st2.paravents_ouverts = True
    st2.turn_cursor = TurnCursor(
        stage="CAND_STEP3_OUVERTURE_SURPLUS",
        cand_effect_queue=("#02",),
        cand_effect_idx=0,
    )
    req = advance_until_decision(st2, None, stop_at_stage="CAND_STEP3_OUVERTURE_EFFECTS")
    assert req is not None and req.context == "SURPLUS_OUVERTURE"
    assert len(req.options) == 3  # (M,R), (M,O), (R,O)
    apply_decision(st2, req.options[0], None, actor_seat=req.seat, request_id=req.request_id)
    assert advance_until_decision(st2, None, stop_at_stage="CAND_STEP3_OUVERTURE_EFFECTS") is None
    assert st2.surplus_debout[2] == 1
    assert audit_invariants(st2) == []

    # Au Ménage, surplus_debout retourne en main
    from engine.candidat import _candidat_menage

    _candidat_menage(st2)
    assert st2.surplus_debout == [0, 0, 0, 0]
    assert st2.hands == [2, 2, 2, 2]


def test_anneau_penurie_and_m1_relocation_and_cumul_2_nids() -> None:
    from engine.candidat import _apply_percee_damage
    from engine.state import PEUPLE_ENTITES

    cfg = GameConfig(
        peuples=(PEUPLE_MAMMIFERES, PEUPLE_ENTITES, PEUPLE_INSECTES, PEUPLE_REPTILES),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    sm = cfg.seat_of(PEUPLE_MAMMIFERES)
    se = cfg.seat_of(PEUPLE_ENTITES)
    si = cfg.seat_of(PEUPLE_INSECTES)
    assert sm is not None and se is not None and si is not None

    # 1) Pénurie d'Anneaux Entités lors d'un Oubli de Rêve avec 2 machines non annelées
    st.tiles["#26"].status = STATUS_ACTIF
    st.tiles["#26"].reve_col = 3
    st.hands[se] = 1
    st.hands[sm] = 1
    st.tiles["#26"].occupants = [sm, se]
    st.rayons[se].abatteuse.anneaux = 1
    st.rayons[se].bulldozer.anneaux = 1
    st.reserve_anneaux = 1
    st.rayons[sm].abatteuse.anneaux = 0
    st.rayons[sm].bulldozer.anneaux = 0
    st.rayons[sm].abatteuse.track_col = 3
    st.rayons[sm].bulldozer.track_col = 3
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st.paravents_ouverts = True
    st.etape = "3_OUVERTURE_ASSAUT"
    st.turn_cursor = TurnCursor(stage="CAND_STEP3_ASSAUT", assaut_col=3, assaut_sub="T1")
    req = advance_until_decision(st, None, stop_at_stage="CAND_STEP4_CHECK_STOP")
    assert req is not None and req.context == "ENTITES_ANNEAU_PENURIE" and req.seat == se
    assert len(req.options) == 2
    apply_decision(st, req.options[1], None, actor_seat=se, request_id=req.request_id)
    assert advance_until_decision(st, None, stop_at_stage="CAND_STEP4_CHECK_STOP") is None
    assert st.rayons[sm].abatteuse.anneaux + st.rayons[sm].bulldozer.anneaux == 1
    assert st.reserve_anneaux == 0
    assert audit_invariants(st) == []

    # 2) Cumul de 2 Nids (4c) + vidage parcelle + Option M1 (vers le Cœur)
    st2 = GameState(cfg)
    p2 = st2.rayons[si].parcel(2)
    p2.arbres_debout = 1
    p2.souches = 0
    p2.nids = ["#17", "#20"]
    st2.tiles["#17"].status = STATUS_ACTIF
    st2.tiles["#17"].nid_pos = (si, 2)
    st2.tiles["#20"].status = STATUS_ACTIF
    st2.tiles["#20"].nid_pos = (si, 2)
    st2.rayons[si].abatteuse.pos = 2
    st2.rayons[si].bulldozer.pos = 2
    _apply_percee_damage(st2, si, MACHINE_BULLDOZER, 2, col=1)
    assert p2.nids == []
    assert st2.tiles["#17"].status == STATUS_A_CONSTRUIRE
    assert st2.tiles["#20"].status == STATUS_A_CONSTRUIRE
    assert st2.rayons[si].abatteuse.pos == 3  # vers le Cœur (Option M1)
    assert st2.rayons[si].bulldozer.pos == 3


def test_etalonnage_presages_smoke() -> None:
    from campaigns.etalonnage_presages import (
        executer_etalonnage_presages,
        formater_constat_etalonnage,
    )

    rep = executer_etalonnage_presages(
        profils=("B3_ATTENTIF",),
        graines_debit=1,
        graines_verif=1,
        limite_cercles=4,
        workers=1,
    )
    assert rep["instrument"] == "etalonnage-presages"
    assert len(rep["grille_proposee"]) == 9
    assert "B3_ATTENTIF" in rep["verification_active"]
    txt = formater_constat_etalonnage(rep)
    assert "Étalonnage Marche 1" in txt

