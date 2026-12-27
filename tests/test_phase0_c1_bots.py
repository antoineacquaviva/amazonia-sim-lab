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

    # 3J avec un Gardien/Nid déjà enraciné vs aucun sanctuaire enraciné
    p3 = _find_circle_with_tapir(3)
    st3_none = GameState(GameConfig(peuples=p3))
    st3_none.tour = 2
    v_none = b3._probe_tile_special_value(st3_none.make_observation(0), "#07")

    st3_rooted = st3_none.clone()
    other_gn = next(
        tid
        for tid in st3_rooted.config.active_tiles
        if tid != "#07" and tid != "#21" and int(tid[1:]) <= 20
    )
    st3_rooted.tiles[other_gn].status = STATUS_EN_REPOUSSE
    v_rooted = b3._probe_tile_special_value(st3_rooted.make_observation(0), "#07")

    assert v_none > 0.8
    assert v_rooted > v_none

    # 3J > 4J > 6J pour la même économie de voix
    p4 = _find_circle_with_tapir(4)
    p6 = _find_circle_with_tapir(6)
    st4 = GameState(GameConfig(peuples=p4))
    st4.tour = 2
    st6 = GameState(GameConfig(peuples=p6))
    st6.tour = 2
    v4 = b3._probe_tile_special_value(st4.make_observation(0), "#07")
    v6 = b3._probe_tile_special_value(st6.make_observation(0), "#07")
    assert v_none > v4 > v6

    # Actif : 0 place, ne pas simuler comme un Gardien volontaire
    st3_act = st3_none.clone()
    st3_act.tiles["#07"].status = STATUS_ACTIF
    assert b3._probe_tile_special_value(st3_act.make_observation(0), "#07") == 0.0

    # Tour 6 : plus de Clairière active au Tour 7 -> 0.0
    st3_t6 = st3_none.clone()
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
    # Mettre un autre Gardien enraciné pour crédibiliser l'Éveil
    other_g = next(
        tid for tid in st.config.active_tiles if tid != "#07" and int(tid[1:]) <= 20
    )
    st.tiles[other_g].status = STATUS_EN_REPOUSSE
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
