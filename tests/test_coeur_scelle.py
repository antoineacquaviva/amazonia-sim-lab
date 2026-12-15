"""Tests unitaires et structurels du Coeur V9 scelle (Livret humain & Contrat moteur Etape 4)."""

from __future__ import annotations

from bots import (
    AttentiveCoreAgent,
    ExpertRolloutCoreAgent,
    make_agent,
    reconstruct_belief_state,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    DIFFICULTY_SPECS,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
    CoreConfig,
    CoreState,
    PlayerObs,
    build_catalog,
    list_legal_wave_targets,
    own_frontier_slots,
    play_game,
    run_step3_constructions,
    saboteur_card_code,
    verb_alterer,
    verb_avancer,
    verb_demonter,
    verb_enraciner,
    verb_glisser,
    verb_pieger,
    verb_pondre,
    verb_reculer,
    verb_regenerer,
)


def test_394_assises_and_4_difficulties_setup() -> None:
    assert len(ALL_394_ORIENTED_ASSISES) == 394
    assert {a.pair_id for a in ALL_394_ORIENTED_ASSISES} == set(range(1, 198))
    for diff_name, (face, sb, sa) in DIFFICULTY_SPECS.items():
        cfg = CoreConfig(
            n_players=6,
            peuples=("M", "R", "O", "H", "E", "I"),
            difficulty=diff_name,
            etalon=True,
        )
        st = CoreState(cfg)
        assert cfg.face == face
        assert st.mach_pos[0][MACHINE_BULLDOZER] == sb
        assert st.mach_pos[0][MACHINE_ABATTEUSE] == sa
        assert st.pieges[1][sa] == 1 and st.r_trap_reserve == 1
        assert st.mach_alt[4][MACHINE_ABATTEUSE] == 1 and st.alt_reserve == 2
        assert st.insectes[5][sa - 1] == 1 and st.insectes[5][sa] == 1
        assert st.essaim_reserve == 3
        assert st.audit_invariants() == []


def test_information_cloisonnement_and_belief_reconstruction() -> None:
    cfg = CoreConfig(
        n_players=4,
        peuples=("M", "R", "O", "H"),
        difficulty="NORMAL",
        etalon=True,
    )
    st = CoreState(cfg)
    st.def_loc[0][1] = ("SAC", 0, 0)
    st.return_to_bag((saboteur_card_code(0, 1),))
    st.def_loc[1][1] = ("PARAVENT", 0, 0)
    st.hand_card[3] = saboteur_card_code(1, 1)
    st.hand_card[0] = 1
    st.hand_d1[0] = 4
    st.hand_card[2] = 3
    st.hand_d1[2] = 2
    st.hand_d2[2] = 6

    obs_m = PlayerObs(st, observer_seat=0)
    assert obs_m.def_public_loc(0, 1)[0] == "EN_INFILTRATION"
    assert obs_m.def_public_loc(1, 1)[0] == "EN_INFILTRATION"
    assert obs_m.public_infiltrations_count() == 2
    assert obs_m.hand_of(0) == (1, 4, 0)
    assert obs_m.hand_of(2) == (-1, 0, 0)
    assert obs_m.hand_of(3) == (-1, 0, 0)

    sim = reconstruct_belief_state(obs_m, sample_salt=3)
    assert sim.audit_invariants() == []


def test_verbs_e1_e2_b1_and_dual_triggers_rabattement() -> None:
    dual_cat = build_catalog("ETALON", dual_gardiens=True)
    cfg = CoreConfig(
        n_players=6,
        peuples=("M", "R", "O", "H", "E", "I"),
        difficulty="TENDU",
        etalon=True,
        custom_catalog=dual_cat,
    )
    st = CoreState(cfg)
    ag = AttentiveCoreAgent()

    # Accueil libre B1 : un Reve en case 6 n'interdit pas la pose muette sur une frontiere Reve
    st.reve_by_col[5] = 9
    h_seat = cfg.seat_of("H")
    assert h_seat is not None
    w1_targets = list_legal_wave_targets(st, h_seat, is_wave1=True)
    h_frontiers = own_frontier_slots(h_seat, 6)
    reve_slots = [sl for sl in h_frontiers if cfg.frontier_slots[sl].startswith("R")]
    assert any(t == ("FRONTIERE", reve_slots[0]) for t in w1_targets)

    # Double declencheur Gardien : si Parade a deja 2 Gardiens, rabattement automatique (0 clic)
    sl_g1 = st.slot_of_tile("G1")
    sl_g7 = st.slot_of_tile("G7")
    sl_g8 = st.slot_of_tile("G8")
    assert sl_g1 is not None and sl_g7 is not None and sl_g8 is not None
    assert cfg.allowed_triggers("G1") == (TRIG_PARADE, TRIG_FURTIVITE)
    st.gardiens_by_trig[TRIG_PARADE - 1] = [7, 8]
    st.slot_status[sl_g7] = STATUS_ACTIVE
    st.slot_status[sl_g8] = STATUS_ACTIVE
    st.def_loc[0][0] = ("FRONTIERE", sl_g1, 0)
    st.def_loc[1][0] = ("FRONTIERE", sl_g1, 0)
    pauses_before = st.metrics.bga_pauses
    run_step3_constructions(st, ag, track=True)
    assert 1 in st.gardiens_by_trig[TRIG_FURTIVITE - 1]
    assert st.metrics.bga_pauses == pauses_before

    # Verbes officiels + cumul Alterations E1 + Pieges libres E2
    assert verb_alterer(st, 0, MACHINE_BULLDOZER)
    assert verb_alterer(st, 0, MACHINE_BULLDOZER)
    assert st.mach_alt[0][MACHINE_BULLDOZER] == 2
    assert verb_pieger(st, 0, 2)
    verb_avancer(st, 0, MACHINE_BULLDOZER, 2)
    assert st.mach_pos[0][MACHINE_BULLDOZER] == 3
    assert verb_reculer(st, ag, 0, MACHINE_BULLDOZER, from_gardien=True)
    assert st.mach_pos[0][MACHINE_BULLDOZER] == 2
    assert verb_pondre(st, 0, 2, 2) == 2
    st.arbres[0][4] = 1
    st.souches[0][4] = 2
    assert verb_regenerer(st, 0, 5, 1) == 1
    assert st.arbres[0][4] == 2 and st.souches[0][4] == 1
    assert verb_glisser(st, 9)
    assert st.reve_col(9) == 5
    verb_demonter(st, sl_g1)
    assert st.slot_status[sl_g1] == STATUS_A_CONSTRUIRE
    st.gardiens_by_trig[TRIG_FURTIVITE - 1].append(1)
    st.slot_status[sl_g1] = STATUS_ACTIVE
    verb_enraciner(st, sl_g1)
    assert st.slot_status[sl_g1] == STATUS_REPOUSSE
    assert TRIG_ENTRAIDE == 3
    assert st.audit_invariants() == []


def test_bot_hierarchy_and_rollout_agent() -> None:
    means: dict[str, float] = {}
    for kind in ("B0_HASARD", "B1_MYOPE", "B2_BONNE_MUET"):
        tot = 0.0
        for idx in range(24):
            a = ALL_394_ORIENTED_ASSISES[(idx * 13) % len(ALL_394_ORIENTED_ASSISES)]
            cfg = CoreConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=20261215,
                rep_id=idx,
                difficulty="NORMAL",
                etalon=True,
            )
            st = CoreState(cfg)
            go = play_game(st, make_agent(kind), check_invariants=True)
            tot += go.ratio_arbres
        means[kind] = tot / 24.0
    assert max(means["B0_HASARD"], means["B1_MYOPE"]) + 0.15 < means["B2_BONNE_MUET"]

    cfg_b3 = CoreConfig(
        n_players=4,
        peuples=("M", "R", "O", "H"),
        exp_seed=20261215,
        rep_id=7,
        difficulty="EXPERT",
        etalon=True,
        custom_catalog=build_catalog("ETALON", dual_gardiens=True),
    )
    st_b3 = CoreState(cfg_b3)
    go_b3 = play_game(st_b3, ExpertRolloutCoreAgent(n_samples=1), check_invariants=True)
    assert 0.0 <= go_b3.ratio_arbres <= 1.0
