"""Tests unitaires et d'isolation Phase 0 — C1 (B3 Tapir, B4 2nd Veilleur, STYLE_CLAIRIERE)."""

from __future__ import annotations

from dataclasses import replace as dataclass_replace

from bots import AGENT_KINDS, HeuristicParameterizedAgent, make_agent
from bots.agents import (
    _visible_threat_for_ray,
    compute_wave2_confirm_assignments,
)
from bots.veille import tile_grants_auto_vigil
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    list_accalmie_actions,
    list_legal_wave_actions,
    play_game,
)


def _find_circle_with_tapir(n_players: int) -> tuple[str, ...]:
    for c in ALL_197_CIRCLES:
        if c.n_players == n_players and "#07" in c.active_tiles:
            return c.peuples
    raise AssertionError(f"Aucune table à {n_players}J avec #07")


def _find_circle_without_tapir(n_players: int) -> tuple[str, ...]:
    for c in ALL_197_CIRCLES:
        if c.n_players == n_players and "#07" not in c.active_tiles:
            return c.peuples
    raise AssertionError(f"Aucune table à {n_players}J sans #07")


def test_c1_tile_grants_auto_vigil_helper() -> None:
    p_with = _find_circle_with_tapir(4)
    cfg_on = GameConfig(peuples=p_with)
    assert tile_grants_auto_vigil(cfg_on, "#07") is True
    assert tile_grants_auto_vigil(cfg_on, "#21") is False

    cfg_off = GameConfig(peuples=p_with, tapir_clairiere=False)
    assert tile_grants_auto_vigil(cfg_off, "#07") is False

    cfg_neut = GameConfig(peuples=p_with, neutralized_tiles=frozenset({"#07"}))
    assert tile_grants_auto_vigil(cfg_neut, "#07") is False

    p_without = _find_circle_without_tapir(4)
    cfg_no = GameConfig(peuples=p_without)
    assert all(not tile_grants_auto_vigil(cfg_no, tid) for tid in cfg_no.active_tiles)


def test_c1_b3_tapir_build_valuation_scales_with_size_and_sanctuaries() -> None:
    b3 = make_agent("B3_ATTENTIF", bot_seed=1)
    assert isinstance(b3, HeuristicParameterizedAgent)

    # Sans sanctuaire enraciné, B3_ATTENTIF ne sur-valorise plus #07 (garde-fou C3 6c8f734)
    p3 = _find_circle_with_tapir(3)
    st3_none = GameState(GameConfig(peuples=p3))
    st3_none.tour = 2
    assert b3._probe_tile_special_value(st3_none.make_observation(0), "#07") == 0.0

    def _root_n_sanctuaries(st: GameState, count: int) -> None:
        gns = [
            tid
            for tid in st.config.active_tiles
            if tid != "#07" and tid != "#21" and int(tid[1:]) <= 20
        ]
        for tid in gns[:count]:
            st.tiles[tid].status = STATUS_EN_REPOUSSE

    # Dès max(2, quorum_with_auto) sanctuaires disponibles enracinés (2 en 3J/4J, 3 en 6J)
    st3_rooted = st3_none.clone()
    _root_n_sanctuaries(st3_rooted, 2)
    v3_rooted = b3._probe_tile_special_value(st3_rooted.make_observation(0), "#07")
    assert v3_rooted > 0.8

    # 3J > 4J > 6J pour la même économie de voix
    p4 = _find_circle_with_tapir(4)
    p6 = _find_circle_with_tapir(6)
    st4 = GameState(GameConfig(peuples=p4))
    st4.tour = 2
    _root_n_sanctuaries(st4, 2)
    st6 = GameState(GameConfig(peuples=p6))
    st6.tour = 2
    _root_n_sanctuaries(st6, 3)
    v4 = b3._probe_tile_special_value(st4.make_observation(0), "#07")
    v6 = b3._probe_tile_special_value(st6.make_observation(0), "#07")
    assert v3_rooted > v4 > v6 > 0.0

    # Actif : 0 place, ne pas simuler comme un Gardien volontaire
    st3_act = st3_rooted.clone()
    st3_act.tiles["#07"].status = STATUS_ACTIF
    assert b3._probe_tile_special_value(st3_act.make_observation(0), "#07") == 0.0

    # Tour 6 : plus de Clairière active au Tour 7 -> 0.0
    st3_t6 = st3_rooted.clone()
    st3_t6.tour = 6
    assert b3._probe_tile_special_value(st3_t6.make_observation(0), "#07") == 0.0


def test_c1_b3_mammiferes_skip_vigil_and_no_overshoot_with_tapir() -> None:
    # 3J avec #07 Actif : seuil = 2, avec Mammifères d'office => 1 seul vrai pion suffit
    p3 = _find_circle_with_tapir(3)
    st = GameState(GameConfig(peuples=p3))
    st.tour = 2
    st.etape = "2_POSE"
    st.wave = 2
    st.tiles["#07"].status = STATUS_ACTIF
    gn_ids = [
        tid
        for tid in st.config.active_tiles
        if tid != "#07" and int(tid[1:]) <= 20
    ]
    st.tiles[gn_ids[0]].status = STATUS_EN_REPOUSSE
    st.tiles[gn_ids[1]].status = STATUS_EN_REPOUSSE
    m_seat = st.config.seat_of("MAMMIFERES")
    assert m_seat is not None
    others = [s for s in range(3) if s != m_seat]

    b3 = make_agent("B3_ATTENTIF", bot_seed=1)
    assert isinstance(b3, HeuristicParameterizedAgent)

    # Mammifères refusent de poser un Veilleur quand #07 est Actif
    obs_m = st.make_observation(m_seat)
    threats = tuple(_visible_threat_for_ray(obs_m, r) for r in obs_m.rayons)
    sc_m = b3._score_wave_action(
        obs_m,
        ("TUILE", gn_ids[0], False),
        wave=2,
        ray_threats=threats,
        hidden_threats={},
        tile_map={t.tile_id: t for t in obs_m.tiles},
        humains_seat=st.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    assert sc_m <= -60.0

    # Si un non-Mammifère veille déjà en V1, le seuil est atteint : aucun autre Veilleur ne doit être posé
    st.tiles[gn_ids[0]].occupants = [others[0]]
    st.hands[others[0]] -= 1
    obs_o2 = st.make_observation(others[1])
    threats_o2 = tuple(_visible_threat_for_ray(obs_o2, r) for r in obs_o2.rayons)
    sc_o2 = b3._score_wave_action(
        obs_o2,
        ("TUILE", gn_ids[1], False),
        wave=2,
        ray_threats=threats_o2,
        hidden_threats={},
        tile_map={t.tile_id: t for t in obs_o2.tiles},
        humains_seat=st.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    assert sc_o2 <= -60.0

    # En confirmation V2 sur 4J avec #07 Actif (seuil 3 -> 2 vrais pions), un 3e volontaire est replié
    p4 = _find_circle_with_tapir(4)
    st4 = GameState(GameConfig(peuples=p4))
    st4.tour = 2
    st4.etape = "2_POSE"
    st4.wave = 2
    st4.tiles["#07"].status = STATUS_ACTIF
    gn4 = [tid for tid in st4.config.active_tiles if tid != "#07" and int(tid[1:]) <= 20]
    for tid in gn4[:3]:
        st4.tiles[tid].status = STATUS_EN_REPOUSSE
    m4 = st4.config.seat_of("MAMMIFERES")
    assert m4 is not None
    non_m4 = [s for s in range(4) if s != m4]
    tent = (
        (m4, ("TUILE", gn4[0], False)),
        (non_m4[0], ("TUILE", gn4[0], False)),
        (non_m4[1], ("TUILE", gn4[1], False)),
        (non_m4[2], ("TUILE", gn4[2], False)),
    )
    obs4 = dataclass_replace(
        st4.make_observation(non_m4[0]),
        tentative_wave2=tent,
        wave2_locked_seats=(),
    )
    assigned = compute_wave2_confirm_assignments(obs4)
    assert assigned[m4] is None
    kept = [s for s in non_m4 if assigned.get(s) is not None]
    assert len(kept) == 2


def test_c1_b3_retains_tapir_active_in_accalmie_while_eveil_credible() -> None:
    p4 = _find_circle_with_tapir(4)
    st = GameState(GameConfig(peuples=p4))
    st.tour = 2
    st.etape = "5A_ACCALMIE"
    st.paravents_ouverts = True
    st.tiles["#07"].status = STATUS_ACTIF
    m_seat = st.config.seat_of("MAMMIFERES")
    assert m_seat is not None
    # Un Défenseur des Mammifères sur le rayon pour rendre ENRACINER #07 légal
    st.rayons[m_seat].parcelles[4].defenseurs.append(m_seat)
    # À 4J avec #07 actif (quorum = 2), enraciner 2 autres Gardiens/Nids pour crédibiliser l'Éveil (C3 6c8f734)
    other_gs = [
        tid for tid in st.config.active_tiles if tid != "#07" and int(tid[1:]) <= 20
    ][:2]
    assert len(other_gs) == 2
    for tid in other_gs:
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    obs = st.make_observation(m_seat)
    legal = list_accalmie_actions(st, m_seat)
    assert any(a[0] == "ENRACINER" and a[1] == "#07" for a in legal)

    b3 = make_agent("B3_ATTENTIF", bot_seed=1)
    assert isinstance(b3, HeuristicParameterizedAgent)
    scored = dict(b3.score_accalmie_actions(obs, legal))
    enr_07 = next(a for a in legal if a[0] == "ENRACINER" and a[1] == "#07")
    assert scored[enr_07] < scored[("PASSER",)] - 5.0
    assert b3.choose_accalmie_action(obs, legal)[0] != "ENRACINER" or (
        b3.choose_accalmie_action(obs, legal)[1] != "#07"
    )


def test_c1_b3_tapir_chirality_and_rotation_symmetry() -> None:
    by_cid: dict[int, list[tuple[str, ...]]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc.peuples)
    tapir_cids = [c.circle_id for c in ALL_197_CIRCLES if "#07" in c.active_tiles][:4]
    for idx, cid in enumerate(tapir_cids):
        p_dir, p_mir = by_cid[cid][0], by_cid[cid][1]
        p_rot = p_dir[1:] + p_dir[:1]
        results = [
            play_game(
                GameState(GameConfig(peuples=p, difficulty="NORMAL" if idx % 2 == 0 else "DIFFICILE")),
                GameScenario.generate(7100 + idx),
                make_agent("B3_ATTENTIF", bot_seed=7100 + idx),
                check_invariants=False,
            )
            for p in (p_dir, p_mir, p_rot)
        ]
        assert results[0] == results[1] == results[2], cid


def test_c1_b3_still_builds_and_plays_valid_moves_with_tapir() -> None:
    p3 = _find_circle_with_tapir(3)
    st = GameState(GameConfig(peuples=p3))
    st.tour = 1
    st.etape = "2_POSE"
    st.wave = 2
    st.tiles["#07"].status = STATUS_A_CONSTRUIRE
    legal = list_legal_wave_actions(st, 0, wave=2)
    b3 = make_agent("B3_ATTENTIF", bot_seed=5)
    act = b3.choose_wave_action(st.make_observation(0), legal, wave=2)
    assert act in legal
    assert "B3_ATTENTIF" in AGENT_KINDS


def test_c2_b4_multi_partner_vigil_projection_4j_and_6j() -> None:
    from bots.search import SearchReferenceAgent

    b4 = make_agent("B4_EXPERT", bot_seed=3)
    assert isinstance(b4, SearchReferenceAgent)

    # 4J sans #07 (seuil = 3 vrais pions), 4 Gardiens/Nids enracinés libres, 0 Percée
    p4 = _find_circle_without_tapir(4)
    st4 = GameState(GameConfig(peuples=p4))
    st4.tour = 3
    st4.etape = "2_POSE"
    st4.wave = 2
    st4.paravents_ouverts = True
    gn4 = [tid for tid in st4.config.active_tiles if int(tid[1:]) <= 20][:4]
    for tid in gn4:
        st4.tiles[tid].status = STATUS_EN_REPOUSSE
    subs4 = {
        0: ("TUILE", gn4[0], False),
        1: ("FORET", 1, 2, False),
        2: ("FORET", 2, 2, False),
        3: ("FORET", 3, 2, False),
    }
    b4._simulate_w2_confirm_on_subs(st4, subs4, protected_seat=0)
    vigil_seats_4 = [
        s for s, a in subs4.items() if a[0] == "TUILE" and a[1] in gn4
    ]
    assert len(vigil_seats_4) == 3  # 1 initiateur + 2 partenaires
    assert len({subs4[s][1] for s in vigil_seats_4}) == 3  # places distinctes

    # 6J sans #07 (seuil = 4 vrais pions), 4 Gardiens/Nids enracinés libres
    p6 = _find_circle_without_tapir(6)
    st6 = GameState(GameConfig(peuples=p6))
    st6.tour = 3
    st6.etape = "2_POSE"
    st6.wave = 2
    st6.paravents_ouverts = True
    gn6 = [tid for tid in st6.config.active_tiles if int(tid[1:]) <= 20][:4]
    for tid in gn6:
        st6.tiles[tid].status = STATUS_EN_REPOUSSE
    subs6 = {
        0: ("TUILE", gn6[0], False),
        1: ("FORET", 1, 2, False),
        2: ("FORET", 2, 2, False),
        3: ("FORET", 3, 2, False),
        4: ("FORET", 4, 2, False),
        5: ("FORET", 5, 2, False),
    }
    b4._simulate_w2_confirm_on_subs(st6, subs6, protected_seat=0)
    vigil_seats_6 = [
        s for s, a in subs6.items() if a[0] == "TUILE" and a[1] in gn6
    ]
    assert len(vigil_seats_6) == 4  # 1 initiateur + 3 partenaires
    assert len({subs6[s][1] for s in vigil_seats_6}) == 4


def test_c2_b4_refuses_vigil_when_materially_or_defensively_unfeasible() -> None:
    from bots.search import SearchReferenceAgent
    from engine.rng import MACHINE_ABATTEUSE, machine_piece

    b4 = make_agent("B4_EXPERT", bot_seed=3)
    assert isinstance(b4, SearchReferenceAgent)

    # (a) Pas assez de Mini-Tuiles libres (2 au lieu de 3 sur 4J sans Tapir)
    p4 = _find_circle_without_tapir(4)
    st_few = GameState(GameConfig(peuples=p4))
    st_few.tour = 3
    st_few.etape = "2_POSE"
    st_few.wave = 2
    st_few.paravents_ouverts = True
    gn4 = [tid for tid in st_few.config.active_tiles if int(tid[1:]) <= 20][:3]
    for tid in gn4:
        st_few.tiles[tid].status = STATUS_EN_REPOUSSE
    st_few.tiles[gn4[2]].repousse_epuisee = True
    subs_few = {
        0: ("TUILE", gn4[0], False),
        1: ("FORET", 1, 2, False),
        2: ("FORET", 2, 2, False),
        3: ("FORET", 3, 2, False),
    }
    b4._simulate_w2_confirm_on_subs(st_few, subs_few, protected_seat=0)
    assert subs_few[0][0] == "FORET"

    # (b) Défense du Cœur exposée par les partenaires -> refusé
    st_crit = GameState(GameConfig(peuples=p4))
    st_crit.tour = 3
    st_crit.etape = "2_POSE"
    st_crit.wave = 2
    st_crit.paravents_ouverts = True
    for tid in gn4:
        st_crit.tiles[tid].status = STATUS_EN_REPOUSSE
    # Deux machines menacent directement le Cœur (rang 5) sur les rayons 1 et 2
    for rs in (1, 2):
        st_crit.rayons[rs].abatteuse.pos = 5
        st_crit.seat_draws[rs].drawn_piece = machine_piece(
            st_crit.config.peuples[rs], MACHINE_ABATTEUSE
        )
        st_crit.seat_draws[rs].dice = (5,)
    subs_crit = {
        0: ("TUILE", gn4[0], False),
        1: ("FORET", 1, 5, False),
        2: ("FORET", 2, 5, False),
        3: ("FORET", 3, 2, False),
    }
    b4._simulate_w2_confirm_on_subs(st_crit, subs_crit, protected_seat=0)
    assert subs_crit[0][0] == "FORET"
    assert subs_crit[1] == ("FORET", 1, 5, False)
    assert subs_crit[2] == ("FORET", 2, 5, False)

    # (c) Percées déjà accumulées >= Gardiens+Nids enracinés -> refusé
    st_acc = GameState(GameConfig(peuples=p4))
    st_acc.tour = 4
    st_acc.etape = "2_POSE"
    st_acc.wave = 2
    st_acc.paravents_ouverts = True
    for tid in gn4:
        st_acc.tiles[tid].status = STATUS_EN_REPOUSSE
    for _ in range(3):
        st_acc.rayons[0].jetons_percee.append(machine_piece(p4[0], MACHINE_ABATTEUSE))
    subs_acc = {
        0: ("TUILE", gn4[0], False),
        1: ("FORET", 1, 2, False),
        2: ("FORET", 2, 2, False),
        3: ("FORET", 3, 2, False),
    }
    b4._simulate_w2_confirm_on_subs(st_acc, subs_acc, protected_seat=0)
    assert subs_acc[0][0] == "FORET"


def test_c2_b4_anti_waste_above_quorum() -> None:
    from bots.search import SearchReferenceAgent

    b4 = make_agent("B4_EXPERT", bot_seed=3)
    assert isinstance(b4, SearchReferenceAgent)

    p4 = _find_circle_without_tapir(4)
    st = GameState(GameConfig(peuples=p4))
    st.tour = 3
    st.etape = "2_POSE"
    st.wave = 2
    st.paravents_ouverts = True
    gn4 = [tid for tid in st.config.active_tiles if int(tid[1:]) <= 20][:4]
    for tid in gn4:
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    # 3 joueurs déjà en Clairière -> seuil déjà atteint (needed=0)
    for s_i in range(3):
        st.tiles[gn4[s_i]].occupants = [s_i]
        st.hands[s_i] -= 1
    obs3 = st.make_observation(3)
    legal3 = list_legal_wave_actions(st, 3, wave=2)
    cands3 = b4._preselect_wave_candidates(obs3, legal3, wave=2)
    assert not any(a[0] == "TUILE" and a[1] == gn4[3] for a in cands3)


def test_c2_b4_chirality_and_rotation_symmetry() -> None:
    by_cid: dict[int, list[tuple[str, ...]]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc.peuples)
    sample_cids = [
        next(c.circle_id for c in ALL_197_CIRCLES if c.n_players == n)
        for n in (4, 5, 6)
    ]
    for idx, cid in enumerate(sample_cids):
        p_dir, p_mir = by_cid[cid][0], by_cid[cid][1]
        p_rot = p_dir[1:] + p_dir[:1]
        results = [
            play_game(
                GameState(GameConfig(peuples=p, difficulty="NORMAL")),
                GameScenario.generate(8200 + idx),
                make_agent("B4_EXPERT", bot_seed=8200 + idx),
                check_invariants=False,
            )
            for p in (p_dir, p_mir, p_rot)
        ]
        assert results[0] == results[1] == results[2], cid


def test_c3_style_clairiere_registration_and_symmetry() -> None:
    assert "STYLE_CLAIRIERE" in AGENT_KINDS
    ag = make_agent("STYLE_CLAIRIERE", bot_seed=7)
    assert isinstance(ag, HeuristicParameterizedAgent)
    assert ag.clairiere_bonus == 20.0

    by_cid: dict[int, list[tuple[str, ...]]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc.peuples)
    sample_cids = [
        next(c.circle_id for c in ALL_197_CIRCLES if c.n_players == n and "#07" in c.active_tiles)
        for n in (3, 4, 5)
    ]
    for idx, cid in enumerate(sample_cids):
        p_dir, p_mir = by_cid[cid][0], by_cid[cid][1]
        p_rot = p_dir[1:] + p_dir[:1]
        results = [
            play_game(
                GameState(GameConfig(peuples=p, difficulty="NORMAL")),
                GameScenario.generate(9300 + idx),
                make_agent("STYLE_CLAIRIERE", bot_seed=9300 + idx),
                check_invariants=False,
            )
            for p in (p_dir, p_mir, p_rot)
        ]
        assert results[0] == results[1] == results[2], cid


def test_c3_style_clairiere_prioritizes_gardiens_nids_and_keeps_tapir_active() -> None:
    p4 = _find_circle_with_tapir(4)
    st = GameState(GameConfig(peuples=p4))
    st.tour = 1
    st.etape = "2_POSE"
    st.wave = 2
    obs = st.make_observation(0)
    threats = tuple(_visible_threat_for_ray(obs, r) for r in obs.rayons)
    tmap = {t.tile_id: t for t in obs.tiles}
    cl = make_agent("STYLE_CLAIRIERE", bot_seed=1)
    assert isinstance(cl, HeuristicParameterizedAgent)

    # #07 Le Tapir est fortement valorisé à la construction face à un Rêve (#21)
    sc_07 = cl._score_wave_action(
        obs,
        ("TUILE", "#07", False),
        wave=2,
        ray_threats=threats,
        hidden_threats={},
        tile_map=tmap,
        humains_seat=st.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    sc_21 = cl._score_wave_action(
        obs,
        ("TUILE", "#21", False),
        wave=2,
        ray_threats=threats,
        hidden_threats={},
        tile_map=tmap,
        humains_seat=st.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    assert sc_07 > sc_21 + 15.0

    # #19 La Ruche des Mélipones est prioritaire sur un Rêve quand présente
    p_19 = next(c.peuples for c in ALL_197_CIRCLES if "#19" in c.active_tiles and "#25" in c.active_tiles)
    st19 = GameState(GameConfig(peuples=p_19))
    st19.tour = 1
    st19.etape = "2_POSE"
    st19.wave = 2
    obs19 = st19.make_observation(0)
    threats19 = tuple(_visible_threat_for_ray(obs19, r) for r in obs19.rayons)
    tmap19 = {t.tile_id: t for t in obs19.tiles}
    sc_19 = cl._score_wave_action(
        obs19,
        ("TUILE", "#19", False),
        wave=2,
        ray_threats=threats19,
        hidden_threats={},
        tile_map=tmap19,
        humains_seat=st19.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    sc_25 = cl._score_wave_action(
        obs19,
        ("TUILE", "#25", False),
        wave=2,
        ray_threats=threats19,
        hidden_threats={},
        tile_map=tmap19,
        humains_seat=st19.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    assert sc_19 > sc_25 + 15.0

    # En Accalmie 5.A : conserve #07 En jeu tant que l'Éveil est crédible
    st_acc = GameState(GameConfig(peuples=p4))
    st_acc.tour = 2
    st_acc.etape = "5A_ACCALMIE"
    st_acc.paravents_ouverts = True
    st_acc.tiles["#07"].status = STATUS_ACTIF
    m_seat = st_acc.config.seat_of("MAMMIFERES")
    assert m_seat is not None
    st_acc.rayons[m_seat].parcelles[4].defenseurs.append(m_seat)
    other_g = next(tid for tid in st_acc.config.active_tiles if tid != "#07" and int(tid[1:]) <= 20)
    st_acc.tiles[other_g].status = STATUS_EN_REPOUSSE
    legal_acc = list_accalmie_actions(st_acc, m_seat)
    scored_acc = dict(cl.score_accalmie_actions(st_acc.make_observation(m_seat), legal_acc))
    enr_07 = next(a for a in legal_acc if a[0] == "ENRACINER" and a[1] == "#07")
    assert scored_acc[enr_07] < scored_acc[("PASSER",)] - 5.0


def test_c3_style_clairiere_wave1_signal_and_no_suicidal_rush() -> None:
    p3 = _find_circle_without_tapir(3)
    st = GameState(GameConfig(peuples=p3))
    st.tour = 3
    st.etape = "2_POSE"
    st.wave = 1
    gn3 = [tid for tid in st.config.active_tiles if int(tid[1:]) <= 20][:3]
    for tid in gn3:
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    obs = st.make_observation(0)
    threats = tuple(_visible_threat_for_ray(obs, r) for r in obs.rayons)
    tmap = {t.tile_id: t for t in obs.tiles}
    cl = make_agent("STYLE_CLAIRIERE", bot_seed=1)
    assert isinstance(cl, HeuristicParameterizedAgent)

    # Marge positive (3 enracinés > 0 percée) -> signal muet dès V1 autorisé (> 0)
    sc_ok = cl._score_wave_action(
        obs,
        ("TUILE", gn3[0], False),
        wave=1,
        ray_threats=threats,
        hidden_threats={},
        tile_map=tmap,
        humains_seat=st.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    assert sc_ok > 20.0

    # Si Percées >= enracinés -> jamais de rush suicidaire (< 0)
    from engine.rng import MACHINE_ABATTEUSE, machine_piece

    for _ in range(3):
        st.rayons[0].jetons_percee.append(machine_piece(p3[0], MACHINE_ABATTEUSE))
    obs_bad = st.make_observation(0)
    threats_bad = tuple(_visible_threat_for_ray(obs_bad, r) for r in obs_bad.rayons)
    sc_bad = cl._score_wave_action(
        obs_bad,
        ("TUILE", gn3[0], False),
        wave=1,
        ray_threats=threats_bad,
        hidden_threats={},
        tile_map={t.tile_id: t for t in obs_bad.tiles},
        humains_seat=st.config.seat_of("HUMAINS"),
        weakest_seat=None,
    )
    assert sc_bad <= -35.0
