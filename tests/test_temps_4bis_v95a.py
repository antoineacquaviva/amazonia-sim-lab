"""Tests unitaires et de symétrie chirale pour la passe Temps 4bis (`9.5a_candidat` + 4 sondes)."""

from __future__ import annotations

from typing import Any

import engine.tiles as tiles_mod
from bots.agents import AttentiveCoreAgent, ExpertRolloutCoreAgent, make_agent
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CARD_NONE,
    CARD_PATRON,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PROBE_F2_VERSOS_GRADUES,
    PROBE_M1_ENGAGEMENT_FIN_E2,
    PROBE_M2_ARBRES_SEULS_F1,
    PROBE_P0_RAYON_22223,
    RULESET_94C_SCELLE,
    RULESET_95A_CANDIDAT,
    SOCLE_GARDE,
    SOCLE_RENFORT,
    SOCLE_RIPOSTE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    CoreConfig,
    CoreState,
    PlayerObs,
    RandomCoreAgent,
    apply_final_repousse,
    apply_tile_option,
    build_95a_catalog,
    cases_eclosion,
    construct_single_slot,
    machine_card_code,
    play_game,
    quotas_repousse,
    run_step2_wave,
    run_step4_assaut,
    run_step5_bilan_menage,
    tile_verso_trees_95a,
    verb_glisser,
    verb_regenerer,
)
from engine.tiles import WINDOW_GARDIEN, TileContext, dispatch_tile_window


def _cfg_95a(
    peuples: tuple[str, ...],
    *,
    difficulty: str = "NORMAL",
    probe_id: str = "",
    overrides: dict[str, str] | None = None,
    rep_id: int = 1,
    exp_seed: int = 20261218,
) -> CoreConfig:
    return CoreConfig(
        n_players=len(peuples),
        peuples=peuples,
        exp_seed=exp_seed,
        rep_id=rep_id,
        difficulty=difficulty,
        etalon=True,
        custom_catalog=build_95a_catalog(overrides),
        ruleset_variant=RULESET_95A_CANDIDAT,
        probe_id=probe_id,
    )


class _ScriptedAgent(RandomCoreAgent):
    """Agent déterministe léger pour tester précisément chaque fenêtre moteur."""

    def __init__(self, *, socle: int = SOCLE_GARDE, die_pick: int = 0) -> None:
        super().__init__()
        self.socle = socle
        self.die_pick = die_pick
        self.seen_oiseau_obs_discard: int = -1
        self.tile_choices_calls: int = 0

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        _ = (obs, slot_idx)
        return self.socle if self.socle in triggers else triggers[0]

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = card
        self.seen_oiseau_obs_discard = getattr(obs, "_secret_oiseau_discard", -1)
        if self.die_pick in dice:
            return self.die_pick
        return dice[0]

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = (obs, tile_id, window)
        self.tile_choices_calls += 1
        non_pass = [o for o in options if o[0] != "PASSER"]
        return non_pass[0] if non_pass else options[0]

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        _ = (obs, r_num)
        return True

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = (obs, col_1_6)
        return machines[0]


def test_94c_scelle_non_regression_defaults() -> None:
    cfg4 = CoreConfig(4, ("M", "O", "E", "I"))
    assert cfg4.ruleset_variant == RULESET_94C_SCELLE
    assert not cfg4.is_95a
    assert cfg4.dotation == (2, 2, 2, 2, 3)
    assert cfg4.patron_in_game
    assert cfg4.sommeil_threshold == 2

    cfg3 = CoreConfig(3, ("M", "O", "R"))
    assert not cfg3.is_95a
    assert cfg3.patron_in_game
    assert cfg3.sommeil_threshold == 1
    st3 = CoreState(cfg3)
    assert CARD_PATRON in st3.bag
    assert not tiles_mod._HAS_DEFENSE_BONUS_FN
    assert not tiles_mod._HAS_SEUIL_DELTA_FN


def test_95a_rayon_12233_difficulties_and_3p_no_patron() -> None:
    for diff, (sb, sa) in (
        ("DECOUVERTE", (1, 2)),
        ("NORMAL", (2, 3)),
        ("TENDU", (2, 4)),
        ("EXPERT", (3, 4)),
    ):
        cfg = _cfg_95a(("M", "O", "R"), difficulty=diff)
        assert cfg.is_95a
        assert cfg.dotation == (1, 2, 2, 3, 3)
        assert cfg.trees_per_ray == 11
        assert not cfg.patron_in_game
        assert cfg.sommeil_threshold == 99  # 0 Onirique => Sommeil impossible
        st = CoreState(cfg)
        assert CARD_PATRON not in st.bag
        for r in range(3):
            assert st.mach_pos[r][MACHINE_BULLDOZER] == sb
            assert st.mach_pos[r][MACHINE_ABATTEUSE] == sa
            assert st.arbres[r] == [1, 2, 2, 3, 3]
        assert st.audit_invariants() == []

    # À 4P..6P le Patron est présent dans le sac ; seuil Sommeil = 2 ou 4 (jamais 0)
    for peup in (
        ("M", "O", "E", "I"),
        ("M", "O", "R", "E", "H"),
        ("M", "O", "R", "E", "H", "I"),
    ):
        cfg_p = _cfg_95a(peup)
        assert cfg_p.patron_in_game
        st_p = CoreState(cfg_p)
        assert CARD_PATRON in st_p.bag
        assert cfg_p.sommeil_threshold == (4 if ("E" in peup and "H" in peup) else 2)


def test_95a_six_free_socles_garde_riposte_renfort_and_exclusions() -> None:
    # 5P avec G1 en ETALON pour tester proprement RENFORT (sans plonger dans le sac via G1:B)
    peup = ("M", "R", "O", "E", "I")
    cfg = _cfg_95a(peup, overrides={"G1": "ETALON"})
    for g_num in range(1, 16):
        tid = f"G{g_num}"
        assert cfg.allowed_triggers(tid) == (SOCLE_GARDE, SOCLE_RIPOSTE, SOCLE_RENFORT)

    st = CoreState(cfg)
    sl_g1 = st.slot_of_tile("G1")
    assert sl_g1 is not None
    r_g1 = set(cfg.frontier_rays(sl_g1))
    sl_far = next(
        sl
        for sl in range(2 * cfg.n_players)
        if not (set(cfg.frontier_rays(sl)) & r_g1)
    )
    sl_adj = next(
        sl
        for sl in range(2 * cfg.n_players)
        if sl != sl_g1 and bool(set(cfg.frontier_rays(sl)) & r_g1)
    )

    # 1) RENFORT déclenche à sa propre construction ET sur une frontière adjacente, mais PAS distante
    agent_ren = _ScriptedAgent(socle=SOCLE_RENFORT)
    st.tour = 1
    st.etape = 3
    rm_g1 = cfg.frontier_rays(sl_g1)[0]
    st.mach_pos[rm_g1][MACHINE_ABATTEUSE] = 3
    built = construct_single_slot(st, agent_ren, sl_g1, {0, 1}, track=True)
    assert built
    assert 1 in st.gardiens_by_trig[SOCLE_RENFORT - 1]
    assert st.metrics.gardien_socle_picks_by_id["G1"] == [0, 0, 1]
    acts_after_self = st.metrics.gardien_acts_by_trig[SOCLE_RENFORT - 1]
    assert acts_after_self >= 1

    st.mach_pos[rm_g1][MACHINE_ABATTEUSE] = 3
    construct_single_slot(st, agent_ren, sl_adj, {0, 1}, track=True)
    assert st.metrics.gardien_acts_by_trig[SOCLE_RENFORT - 1] >= acts_after_self + 1

    acts_before_far = st.metrics.gardien_acts_by_trig[SOCLE_RENFORT - 1]
    construct_single_slot(st, agent_ren, sl_far, {2, 3}, track=True)
    assert st.metrics.gardien_acts_by_trig[SOCLE_RENFORT - 1] == acts_before_far

    # 2) GARDE ne déclenche PAS sur sabotage 4.A.2
    st_g = CoreState(cfg)
    st_g.slot_status[sl_g1] = STATUS_ACTIVE
    st_g.gardiens_by_trig[SOCLE_GARDE - 1].append(1)
    st_g.mach_pos[rm_g1][MACHINE_ABATTEUSE] = 3
    st_g.mach_col[rm_g1][MACHINE_ABATTEUSE] = 1
    sm_seat = cfg.seat_of("M")
    assert sm_seat is not None
    st_g.def_loc[sm_seat][0] = ("ANNONCE", 0, 0)
    st_g.announced_card[0] = 100 + sm_seat * 2
    st_g.etape = 4
    run_step4_assaut(st_g, _ScriptedAgent(socle=SOCLE_GARDE), track=True)
    assert st_g.metrics.gardien_acts_by_trig[SOCLE_GARDE - 1] == 0

    # Parade sur rm_g1 -> GARDE déclenche avec cette machine à 0 clic
    st_par = CoreState(cfg)
    st_par.slot_status[sl_g1] = STATUS_ACTIVE
    st_par.gardiens_by_trig[SOCLE_GARDE - 1].append(1)
    st_par.mach_pos[rm_g1][MACHINE_ABATTEUSE] = 2
    st_par.mach_col[rm_g1][MACHINE_ABATTEUSE] = 2
    st_par.def_loc[0][0] = ("FORET", rm_g1, 2)
    st_par.def_loc[1][0] = ("FORET", rm_g1, 2)
    st_par.def_loc[2][0] = ("FORET", rm_g1, 2)
    st_par.etape = 4
    ag_par = _ScriptedAgent(socle=SOCLE_GARDE)
    run_step4_assaut(st_par, ag_par, track=True)
    assert st_par.metrics.parades_count >= 1
    assert st_par.metrics.gardien_acts_by_trig[SOCLE_GARDE - 1] >= 1
    assert ag_par.tile_choices_calls == 0

    # 3) RIPOSTE déclenche sur Percée (après vidage parcelle)
    st_rip = CoreState(cfg)
    st_rip.slot_status[sl_g1] = STATUS_ACTIVE
    st_rip.gardiens_by_trig[SOCLE_RIPOSTE - 1].append(1)
    st_rip.mach_pos[rm_g1][MACHINE_ABATTEUSE] = 2
    st_rip.mach_col[rm_g1][MACHINE_ABATTEUSE] = 2
    st_rip.arbres[rm_g1][2] = 2
    st_rip.etape = 4
    run_step4_assaut(st_rip, _ScriptedAgent(socle=SOCLE_RIPOSTE), track=True)
    assert st_rip.metrics.percees_count >= 1
    assert st_rip.metrics.gardien_acts_by_trig[SOCLE_RIPOSTE - 1] >= 1


def test_95a_reves_rightmost_jump_tambour_and_sommeil() -> None:
    cfg = _cfg_95a(("M", "O", "H", "E"))
    st = CoreState(cfg)
    assert cfg.sommeil_threshold == 4

    # Entrée à droite (col 6 -> col 5 -> col 4)
    sl_r5 = st.slot_of_tile("R5")
    sl_r1 = st.slot_of_tile("R1")
    assert sl_r5 is not None and sl_r1 is not None
    ag = _ScriptedAgent()
    assert construct_single_slot(st, ag, sl_r5, {0, 1}, track=True)
    assert st.reve_by_col[5] == 5
    assert construct_single_slot(st, ag, sl_r1, {1, 2}, track=True)
    assert st.reve_by_col[4] == 1

    # verb_glisser saute par-dessus les Rêves occupés
    verb_glisser(st, 5, track=False)
    assert st.reve_col(5) == 4  # a sauté par-dessus R1 (col 5)

    # Tambour occupe 1 place sur 2 : impossible d'entrer sur un Rêve déjà occupé
    st2 = CoreState(cfg)
    st2.reve_by_col[4] = 5
    st2.slot_status[sl_r5] = STATUS_ACTIVE
    sh = cfg.seat_of("H")
    assert sh is not None
    st2.def_loc[sh][0] = ("REVE", 5, 0)
    st2.tambour_reve = 5
    assert st2.reve_total_occupants(5) == 2
    assert not st2.reve_can_accept_peuple(5, "M")

    # Solo H avec Tambour peut Étouffer sur la colonne du Rêve
    st2.mach_col[0][MACHINE_ABATTEUSE] = 5
    st2.etape = 4
    run_step4_assaut(st2, _ScriptedAgent(), track=True)
    assert st2.metrics.reve_etouff >= 1

    # Sommeil déclenché dès que 4 Rêves sont en REPOUSSE
    st_som = CoreState(cfg)
    reves_slots = [
        sl
        for sl, tid in enumerate(cfg.frontier_slots)
        if tid.startswith("R")
    ][:4]
    assert len(reves_slots) == 4
    for sl in reves_slots:
        st_som.slot_status[sl] = STATUS_REPOUSSE
    st_som.tour = 4
    go = run_step5_bilan_menage(st_som, _ScriptedAgent(), check_invariants=True, track=True)
    assert go is not None
    assert "SOMMEIL" in go.cause_fin


def test_95a_bird_die_wave2_local_eclosion_and_animal_only_eveil() -> None:
    cfg = _cfg_95a(("M", "O", "E", "I"))
    st = CoreState(cfg)
    sl_g4 = st.slot_of_tile("G4")
    assert sl_g4 is not None
    st.slot_status[sl_g4] = STATUS_ACTIVE
    so = cfg.seat_of("O")
    assert so is not None
    st.hand_card[so] = machine_card_code(0, MACHINE_ABATTEUSE)
    st.hand_d1[so] = 2
    st.hand_d2[so] = 5
    ag = _ScriptedAgent(die_pick=2)
    run_step2_wave(st, ag, track=True)
    # Le choix du dé ne doit pas voir _secret_oiseau_discard dans PlayerObs (zéro fuite)
    assert ag.seen_oiseau_obs_discard == -1
    assert st.paravents_ouverts
    assert st.harpie_die == 5  # dé écarté transféré à Harpie (G4:A) à l'ouverture
    assert st._secret_oiseau_discard == 0

    # Éclosion Nid strictement locale (1 seule case)
    assert cases_eclosion(st, 1, 3) == ((1, 3),)

    # Éveil : ne tombe PAS sur percée contre E / I, tombe sur M / O
    cfg_ev = _cfg_95a(("M", "O", "E", "I"))
    st_ev = CoreState(cfg_ev)
    se = cfg_ev.seat_of("E")
    assert se is not None
    st_ev.mach_pos[se][MACHINE_ABATTEUSE] = 2
    st_ev.mach_col[se][MACHINE_ABATTEUSE] = 2
    st_ev.etape = 4
    run_step4_assaut(st_ev, _ScriptedAgent(), track=True)
    assert not st_ev.temoin_eveil_couche

    sm = cfg_ev.seat_of("M")
    assert sm is not None
    st_ev.mach_pos[sm][MACHINE_ABATTEUSE] = 2
    st_ev.mach_col[sm][MACHINE_ABATTEUSE] = 2
    st_ev.mach_activated_this_turn[sm][MACHINE_ABATTEUSE] = False
    st_ev.etape = 4
    run_step4_assaut(st_ev, _ScriptedAgent(), track=True)
    assert st_ev.temoin_eveil_couche


def test_95a_palets_option_f1_and_r6a() -> None:
    cfg = _cfg_95a(("H", "E", "I"))
    st = CoreState(cfg)
    # Réduire 2 arbres et créer 1 souche sur le rayon 0 (H)
    st.arbres[0] = [1, 1, 2, 2, 3]
    st.souches[0] = [0, 1, 0, 0, 0]
    sl_r6 = st.slot_of_tile("R6")
    assert sl_r6 is not None
    st.slot_status[sl_r6] = STATUS_ACTIVE
    st.insectes[0][2] = 1
    assert tile_verso_trees_95a(cfg, "R6") == 0
    assert tile_verso_trees_95a(cfg, "G1") == 1
    assert tile_verso_trees_95a(cfg, "M1") == 2
    assert quotas_repousse(st)[0] == 0
    go = apply_final_repousse(st, track=True)
    # Rayon 0 avait 9 arbres + 1 souche = 10 palets; +1 R6:A => plafonné à 11
    assert sum(st.arbres[0]) + sum(st.souches[0]) == 11
    assert go.score_arbres == 33


def test_95a_five_retouched_tiles_and_g2a_harmonization() -> None:
    assert not tiles_mod._HAS_DEFENSE_BONUS_FN

    # 1) G7_A_CUIRASSE (H-E-M) : pose sur souche, +1 défense, protège souches même contre Bulldozer
    cfg_hem = _cfg_95a(("H", "E", "M"))
    st = CoreState(cfg_hem)
    sl_g7 = st.slot_of_tile("G7")
    assert sl_g7 is not None
    r_g7 = cfg_hem.frontier_rays(sl_g7)[0]
    st.slot_status[sl_g7] = STATUS_ACTIVE
    st.souches[r_g7][2] = 2
    st.arbres[r_g7][2] = 0
    assert apply_tile_option(st, _ScriptedAgent(), ("G7A_CUIRASSE_POSER", r_g7, 3), track=False)
    assert st.duel_cuirasse_pos == (r_g7, 3)
    st.mach_pos[r_g7][MACHINE_BULLDOZER] = 3
    st.mach_col[r_g7][MACHINE_BULLDOZER] = 2
    st.etape = 4
    run_step4_assaut(st, _ScriptedAgent(), track=True)
    assert st.metrics.percees_count == 1
    assert st.souches[r_g7][2] == 2
    verb_regenerer(st, r_g7, 3, 2, track=False)
    assert st.duel_cuirasse_pos is None

    # 2) R8_A_RACINES (H-E-R) : +1 défense par souche sur ses 2 rayons frontaliers
    cfg_her = _cfg_95a(("H", "E", "R"))
    st_r8 = CoreState(cfg_her)
    sl_r8 = st_r8.slot_of_tile("R8")
    assert sl_r8 is not None
    rr0, rr1 = cfg_her.frontier_rays(sl_r8)
    st_r8.slot_status[sl_r8] = STATUS_ACTIVE
    st_r8.reve_by_col[4] = 8
    st_r8.souches[rr0][2] = 2
    st_r8.souches[rr1][1] = 1
    assert tiles_mod.query_continuous_defense_bonus(st_r8, rr0, 3) == 2
    assert tiles_mod.query_continuous_defense_bonus(st_r8, rr1, 2) == 1

    # 3) G12_A_CRI (H-E-O) : altère uniquement les Abatteuses sur ses 2 rayons puis s'enracine
    cfg_heo = _cfg_95a(("H", "E", "O"))
    st_g12 = CoreState(cfg_heo)
    sl_g12 = st_g12.slot_of_tile("G12")
    assert sl_g12 is not None
    gr0, gr1 = cfg_heo.frontier_rays(sl_g12)
    st_g12.slot_status[sl_g12] = STATUS_ACTIVE
    alt0_before = st_g12.mach_alt[gr0][MACHINE_ABATTEUSE]
    alt1_before = st_g12.mach_alt[gr1][MACHINE_ABATTEUSE]
    bull0_before = st_g12.mach_alt[gr0][MACHINE_BULLDOZER]
    dispatch_tile_window(
        st_g12,
        _ScriptedAgent(),
        TileContext(
            slot_idx=sl_g12,
            tile_id="G12",
            gouverneur_seat=cfg_heo.seat_of("O") or 0,
            window=WINDOW_GARDIEN,
            trigger_code=SOCLE_RENFORT,
        ),
        track=True,
    )
    assert st_g12.mach_alt[gr0][MACHINE_ABATTEUSE] == alt0_before + 1
    assert st_g12.mach_alt[gr1][MACHINE_ABATTEUSE] == alt1_before + 1
    assert st_g12.mach_alt[gr0][MACHINE_BULLDOZER] == bull0_before
    assert st_g12.slot_status[sl_g12] == STATUS_REPOUSSE

    # 4) R2_A_SEVE (H-E-M) : altération gratuite sur n'importe quel Étouffement de Rêve
    st_r2 = CoreState(cfg_hem)
    sl_r2 = st_r2.slot_of_tile("R2")
    assert sl_r2 is not None
    st_r2.slot_status[sl_r2] = STATUS_ACTIVE
    st_r2.reve_by_col[3] = 2
    sh = cfg_hem.seat_of("H")
    assert sh is not None
    st_r2.def_loc[sh][0] = ("REVE", 2, 0)
    st_r2.tambour_reve = 2
    st_r2.mach_col[0][MACHINE_ABATTEUSE] = 4
    alt_before = st_r2.alt_reserve
    st_r2.etape = 4
    run_step4_assaut(st_r2, _ScriptedAgent(), track=True)
    assert st_r2.alt_reserve == alt_before - 1

    # 5) G13_A_LOCAL (H-M-I) : avale les insectes sur la parcelle de la machine et recule de 1 + nb_ins
    cfg_hmi = _cfg_95a(("H", "M", "I"))
    st_g13 = CoreState(cfg_hmi)
    sl_g13 = st_g13.slot_of_tile("G13")
    assert sl_g13 is not None
    r_g13 = cfg_hmi.frontier_rays(sl_g13)[0]
    st_g13.slot_status[sl_g13] = STATUS_ACTIVE
    st_g13.mach_pos[r_g13][MACHINE_ABATTEUSE] = 4
    st_g13.insectes[r_g13][3] = 2
    ess_before = st_g13.essaim_reserve
    dispatch_tile_window(
        st_g13,
        _ScriptedAgent(),
        TileContext(
            slot_idx=sl_g13,
            tile_id="G13",
            gouverneur_seat=cfg_hmi.seat_of("I") or 0,
            window=WINDOW_GARDIEN,
            trigger_code=SOCLE_GARDE,
            trigger_machine=(r_g13, MACHINE_ABATTEUSE),
        ),
        track=True,
    )
    assert st_g13.insectes[r_g13][3] == 0
    assert st_g13.essaim_reserve == ess_before + 2
    assert st_g13.mach_pos[r_g13][MACHINE_ABATTEUSE] == 1

    # 6) G2:A harmonisé (H-M-R) : capture d'une machine juste Étouffée dans le sac
    cfg_hmr = _cfg_95a(("H", "M", "R"))
    st_g2 = CoreState(cfg_hmr)
    sl_g2 = st_g2.slot_of_tile("G2")
    assert sl_g2 is not None
    r_g2 = cfg_hmr.frontier_rays(sl_g2)[0]
    st_g2.slot_status[sl_g2] = STATUS_ACTIVE
    mc = machine_card_code(r_g2, MACHINE_ABATTEUSE)
    assert mc in st_g2.bag
    dispatch_tile_window(
        st_g2,
        _ScriptedAgent(),
        TileContext(
            slot_idx=sl_g2,
            tile_id="G2",
            gouverneur_seat=cfg_hmr.seat_of("R") or 0,
            window=WINDOW_GARDIEN,
            trigger_code=SOCLE_GARDE,
            trigger_machine=(r_g2, MACHINE_ABATTEUSE),
            just_etouffed=True,
        ),
        track=True,
    )
    assert st_g2.caiman_prisoner_by_slot.get(sl_g2) == (r_g2, MACHINE_ABATTEUSE)
    assert mc not in st_g2.bag


def test_95a_four_comparative_probes() -> None:
    cfg_p0 = _cfg_95a(("M", "O", "E", "I"), probe_id=PROBE_P0_RAYON_22223)
    assert cfg_p0.dotation == (2, 2, 2, 2, 3)

    cfg_m1 = _cfg_95a(("M", "O", "E", "I"), probe_id=PROBE_M1_ENGAGEMENT_FIN_E2)
    assert cfg_m1.engage_tokens_end_step2
    st_m1 = CoreState(cfg_m1)
    st_m1.hand_card[0] = machine_card_code(0, MACHINE_ABATTEUSE)
    st_m1.hand_d1[0] = 3
    run_step2_wave(st_m1, _ScriptedAgent(), track=True)
    assert st_m1.hand_card[0] == CARD_NONE
    assert st_m1.mach_col[0][MACHINE_ABATTEUSE] == 3

    cfg_f2 = _cfg_95a(("M", "O", "E", "I"), probe_id=PROBE_F2_VERSOS_GRADUES)
    assert cfg_f2.sonde_f2_versos_gradues
    assert tile_verso_trees_95a(cfg_f2, "R3") == 0
    assert tile_verso_trees_95a(cfg_f2, "R6") == 1
    assert tile_verso_trees_95a(cfg_f2, "G1") == 0
    assert tile_verso_trees_95a(cfg_f2, "G8") == 1
    assert tile_verso_trees_95a(cfg_f2, "G7") == 2
    assert tile_verso_trees_95a(cfg_f2, "M1") == 2

    cfg_m2 = _cfg_95a(("M", "O", "E", "I"), probe_id=PROBE_M2_ARBRES_SEULS_F1)
    assert not cfg_m2.stumps_count_as_points
    st_m2 = CoreState(cfg_m2)
    st_m2.arbres[0][1] = 0
    st_m2.souches[0][1] = 2
    go_m2 = apply_final_repousse(st_m2, track=False)
    # 11*3 + 9 = 42 (les souches ne comptent pas)
    assert go_m2.score_arbres == 42


def test_95a_fuzzer_and_exact_chiral_invariance() -> None:
    by_pair: dict[int, list[Any]] = {}
    for a in ALL_394_ORIENTED_ASSISES:
        by_pair.setdefault(a.pair_id, []).append(a)

    sample_pids = sorted(by_pair.keys())[::11][:18]
    for idx, pid in enumerate(sample_pids):
        a_dir, a_mir = by_pair[pid][0], by_pair[pid][1]
        p_dir = a_dir.peuples
        p_mir = a_mir.peuples
        p_rot = p_dir[1:] + p_dir[:1]
        agent_cls = (
            RandomCoreAgent
            if idx % 3 == 0
            else (AttentiveCoreAgent if idx % 3 == 1 else ExpertRolloutCoreAgent)
        )
        goes = [
            play_game(
                CoreState(
                    _cfg_95a(
                        p_tup,
                        difficulty=("DECOUVERTE", "NORMAL", "TENDU", "EXPERT")[idx % 4],
                        rep_id=500 + idx,
                        exp_seed=20261218,
                    )
                ),
                agent_cls(),
                check_invariants=True,
            )
            for p_tup in (p_dir, p_mir, p_rot)
        ]
        assert goes[0] == goes[1] == goes[2], (pid, p_dir, goes)

    # Multi-sondes fuzzer (invariants == 0)
    for probe in (
        "",
        PROBE_P0_RAYON_22223,
        PROBE_M1_ENGAGEMENT_FIN_E2,
        PROBE_F2_VERSOS_GRADUES,
        PROBE_M2_ARBRES_SEULS_F1,
    ):
        for p_tup in (("M", "O", "R"), ("M", "O", "E", "I"), ("M", "O", "R", "E", "H", "I")):
            st = CoreState(_cfg_95a(p_tup, probe_id=probe, rep_id=77))
            play_game(st, make_agent("B2_BONNE_MUET"), check_invariants=True)
            assert st.audit_invariants() == []
