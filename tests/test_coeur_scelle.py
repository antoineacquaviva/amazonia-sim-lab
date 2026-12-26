"""Tests de non-régression du Cœur v1.0-rc5 (dotations, horloge, verbes, bots et symétrie)."""

from __future__ import annotations

from bots import (
    AttentiveCoreAgent,
    FamilyRandomAgent,
    UniformRandomAgent,
    make_agent,
)
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    DIFFICULTY_POSITIONS,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PATRON_PIECE,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    PISTE_TACTIQUES_HORLOGE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    avancer_machine,
    play_game,
    reculer_machine,
)


def test_setup_difficulties_and_initial_endowments() -> None:
    all_6 = (
        PEUPLE_MAMMIFERES,
        PEUPLE_REPTILES,
        PEUPLE_OISEAUX,
        PEUPLE_HUMAINS,
        PEUPLE_ENTITES,
        PEUPLE_INSECTES,
    )
    for diff, (sb, sa) in DIFFICULTY_POSITIONS.items():
        cfg = GameConfig(peuples=all_6, difficulty=diff)
        st = GameState(cfg)
        assert cfg.chiffres_graves == (1, 1, 2, 3, 4)
        assert cfg.total_initial_palets == 66
        assert len(st.bag) == 13 and PATRON_PIECE in st.bag
        for s in range(6):
            assert st.hands[s] == 2
            assert st.rayons[s].bulldozer.pos == sb
            assert st.rayons[s].abatteuse.pos == sa
        # Fondations initiales (§1.6)
        assert st.duel_en_reserve is True
        assert st.tambour_en_reserve is True
        assert st.rayons[1].parcel(min(5, sa + 1)).piege is True and st.reserve_pieges == 1
        assert st.rayons[4].abatteuse.anneaux == 1 and st.reserve_anneaux == 2
        assert (
            st.rayons[5].parcel(sa).insectes == 1
            and st.rayons[5].parcel(min(5, sa + 1)).insectes == 1
            and st.reserve_insectes == 3
        )
        assert audit_invariants(st) == []
        st_legacy = GameState(GameConfig(peuples=all_6, difficulty=diff, insectes_depart_2=False))
        assert st_legacy.rayons[5].parcel(sa).insectes == 1 and st_legacy.reserve_insectes == 4
        assert audit_invariants(st_legacy) == []

    # Patron présent dès 3 joueurs (exception 3J supprimée)
    cfg3 = GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL")
    st3 = GameState(cfg3)
    assert len(st3.bag) == 7 and PATRON_PIECE in st3.bag
    assert audit_invariants(st3) == []


def test_tactics_clock_flipping_order() -> None:
    assert PISTE_TACTIQUES_HORLOGE[1][0].name == TAC_AU_LOIN
    assert PISTE_TACTIQUES_HORLOGE[2][0].name == TAC_AU_LOIN
    assert PISTE_TACTIQUES_HORLOGE[3][0].name == TAC_DEVANT
    assert PISTE_TACTIQUES_HORLOGE[4][0].name == TAC_DEVANT
    assert PISTE_TACTIQUES_HORLOGE[5][0].name == TAC_SUR_PLACE
    assert PISTE_TACTIQUES_HORLOGE[6][0].name == TAC_SUR_PLACE
    for col in (1, 2, 3, 4):
        assert PISTE_TACTIQUES_HORLOGE[col][1].name == TAC_SUR_PLACE
    for col in (5, 6):
        assert PISTE_TACTIQUES_HORLOGE[col][1].name == TAC_DEVANT


def test_movement_verbs_skip_empty_and_covered() -> None:
    cfg = GameConfig(peuples=("M", "R", "E"), difficulty="NORMAL")
    st = GameState(cfg)
    # Raser parcelle 3 et couvrir parcelle 4 avec Matamata
    st.rayons[0].parcel(3).arbres_debout = 0
    st.rayons[0].parcel(3).souches = 0
    st.palets_retires = 2
    st.tiles["#10"].status = "ACTIF"
    st.tiles["#10"].matamata_pos = (0, 4)
    st.rayons[0].parcel(4).matamata_couvre = True
    assert st.rayons[0].dernier_rempart() == 5
    st.rayons[0].abatteuse.pos = 2
    assert avancer_machine(st, 0, MACHINE_ABATTEUSE, 1) == 5
    assert reculer_machine(st, 0, MACHINE_ABATTEUSE) is True
    assert st.rayons[0].abatteuse.pos == 2
    assert reculer_machine(st, 0, MACHINE_BULLDOZER) is False
    assert st.rayons[0].bulldozer.pos == 1
    assert audit_invariants(st) == []


def test_bots_compatibility_and_mirror_rotation_invariance() -> None:
    assert len(ALL_197_CIRCLES) == 197
    assert len(ALL_394_ORIENTED_CIRCLES) == 394
    by_cid: dict[int, list[object]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc)

    # Tester B0 uniforme, B0 par familles, B1, B2, B3
    for kind in ("B0_UNIFORME", "B0_FAMILLES", "B1_DEBUTANT", "B2_FAMILIAL", "B3_ATTENTIF"):
        c = ALL_197_CIRCLES[10]
        sc = GameScenario.generate(20261220)
        st = GameState(GameConfig(peuples=c.peuples, difficulty="NORMAL"))
        res = play_game(st, sc, make_agent(kind, bot_seed=77), check_invariants=True)
        assert 1 <= res.tour_fin <= 7
        assert 0.0 <= res.ratio_score <= 1.0

    # Symétrie chirale et rotationnelle stricte sur Uniform, Family et Attentive
    sample_cids = sorted(by_cid.keys())[::16][:12]
    for idx, cid in enumerate(sample_cids):
        o_dir, o_mir = by_cid[cid][0], by_cid[cid][1]
        p_dir = o_dir.peuples  # type: ignore[attr-defined]
        p_mir = o_mir.peuples  # type: ignore[attr-defined]
        p_rot = p_dir[1:] + p_dir[:1]
        sc = GameScenario.generate(1000 + idx)
        agent_cls = (
            AttentiveCoreAgent
            if idx % 3 == 0
            else (UniformRandomAgent if idx % 3 == 1 else FamilyRandomAgent)
        )
        results = [
            play_game(
                GameState(GameConfig(peuples=p_tup, difficulty=("NORMAL", "DIFFICILE")[idx % 2])),
                sc,
                agent_cls(bot_seed=500 + idx),
                check_invariants=True,
            )
            for p_tup in (p_dir, p_mir, p_rot)
        ]
        assert results[0] == results[1] == results[2], (cid, p_dir, results)
