"""Portique de certification S1 — Les 12 défis automatisés bloquants + couverture des 30 tuiles v1.0-rc1."""

from __future__ import annotations

import inspect
import itertools
import math
from collections import Counter
from typing import Any

from bots import AttentiveCoreAgent, HeuristicParameterizedAgent, UniformRandomAgent
from engine import (
    ALL_197_CIRCLES,
    ALL_394_STARTS,
    ALL_TILE_IDS,
    BOTO_BAG_PIECE,
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    OUTCOME_DECOMPTE_FINAL,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    Action,
    BagPiece,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    assert_assaut_pauses_valid,
    audit_invariants,
    enraciner_tuile,
    infiltre_piece,
    list_legal_wave_actions,
    machine_piece,
    play_game,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_end_of_turn_constructions,
    run_step5b_menage_ou_decompte,
)
from engine.state import (
    JEU_RC5,  # ces tests portent sur le jeu v1.0-rc5, d'avant la Clairière
)


class _ScriptedAgent(UniformRandomAgent):
    """Agent déterministe scriptable pour les tests unitaires ciblés."""

    def __init__(
        self,
        *,
        bot_seed: int = 0,
        wave_fn: Any = None,
        option_fn: Any = None,
        order_fn: Any = None,
        accalmie_fn: Any = None,
        oiseaux_die_idx: int = 0,
    ) -> None:
        super().__init__(bot_seed=bot_seed)
        self._wave_fn = wave_fn
        self._option_fn = option_fn
        self._order_fn = order_fn
        self._accalmie_fn = accalmie_fn
        self._oiseaux_die_idx = oiseaux_die_idx

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if self._wave_fn is not None:
            return self._wave_fn(obs, legal_actions, wave)
        return legal_actions[0]

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]
    ) -> int:
        _ = (obs, piece, dice)
        return self._oiseaux_die_idx

    def choose_order(
        self, obs: PlayerObservation, context: str, items: tuple[str, ...]
    ) -> tuple[str, ...]:
        if self._order_fn is not None:
            return self._order_fn(obs, context, items)
        return items

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if self._option_fn is not None:
            return self._option_fn(obs, context, tile_id, options)
        return options[0]

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        if self._accalmie_fn is not None:
            return self._accalmie_fn(obs, legal_actions)
        return ("PASSER",)


# =====================================================================
# DÉFI 01 — Étanchéité de l'information (« Jumeaux invisibles » & Tisseur)
# =====================================================================


def test_defi_01_etancheite_information_jumeaux_et_tisseur() -> None:
    cfg = GameConfig(peuples=("M", "R", "O", "H", "E", "I"), difficulty="NORMAL")
    sc = GameScenario.generate(20260101)
    st = GameState(cfg)
    run_step1_ecoute(st, sc)

    # 1) PlayerObservation ne contient aucune référence vers GameState / GameScenario / bag
    obs0 = st.make_observation(0)
    assert isinstance(obs0, PlayerObservation)
    forbidden_types = (GameState, GameScenario, list, dict, set)
    for slot in obs0.__slots__:
        val = getattr(obs0, slot)
        assert not isinstance(val, forbidden_types), (slot, type(val))

    # Vérifier que la vue fermée ne distingue pas Machine vs Mini-Tuile
    st_j = st.clone()
    st_j.bag = [bp for bp in st_j.bag if bp != JAGUAR_BAG_PIECE]
    st_j.tiles["#02"].status = STATUS_ACTIF
    st_j.tiles["#02"].in_bag = True
    st_j.tiles["#02"].drawn_by_seat = 1
    st_j.seat_draws[1].drawn_piece = JAGUAR_BAG_PIECE
    st_j.seat_draws[1].dice = ()
    st_m = st_j.clone()
    # Remplacer Jaguar sous paravent du siège 1 par une Machine fictive (sans modifier les autres)
    st_m.tiles["#02"].in_bag = False
    st_m.tiles["#02"].drawn_by_seat = None
    st_m.seat_draws[1].drawn_piece = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st_m.seat_draws[1].dice = (4,)
    obs_j_from_0 = st_j.make_observation(0)
    obs_m_from_0 = st_m.make_observation(0)
    assert obs_j_from_0.seat_draws[1].has_secret_draw is True
    assert obs_j_from_0.seat_draws[1].revealed_piece is None
    assert obs_j_from_0.seat_draws[1].dice == ()
    assert obs_m_from_0.seat_draws[1].has_secret_draw is True
    assert obs_m_from_0.seat_draws[1].revealed_piece is None
    assert obs_m_from_0.seat_draws[1].dice == ()
    assert obs_j_from_0.seat_draws[1] == obs_m_from_0.seat_draws[1]

    # 2) « Jumeaux invisibles » en Vague 1 & Vague 2 (hors Tisseur)
    st_a = GameState(cfg)
    run_step1_ecoute(st_a, sc)
    st_b = st_a.clone()
    # Permuter les tirages et dés cachés des sièges 1 (R) et 3 (H)
    st_b.seat_draws[1].drawn_piece, st_b.seat_draws[3].drawn_piece = (
        st_b.seat_draws[3].drawn_piece,
        st_b.seat_draws[1].drawn_piece,
    )
    st_b.seat_draws[1].dice, st_b.seat_draws[3].dice = (
        st_b.seat_draws[3].dice,
        st_b.seat_draws[1].dice,
    )
    # Vérifier que la vue de M (0), O (2), E (4), I (5) est strictement identique
    for seat in (0, 2, 4, 5):
        obs_a = st_a.make_observation(seat)
        obs_b = st_b.make_observation(seat)
        assert obs_a == obs_b
        leg_a = list_legal_wave_actions(st_a, seat, wave=1)
        leg_b = list_legal_wave_actions(st_b, seat, wave=1)
        act_a = AttentiveCoreAgent(bot_seed=42).choose_wave_action(obs_a, leg_a, wave=1)
        act_b = AttentiveCoreAgent(bot_seed=42).choose_wave_action(obs_b, leg_b, wave=1)
        assert act_a == act_b

    # Tester aussi en Vague 2 après résolution d'une Vague 1 identique
    st_a.wave = 2
    st_b.wave = 2
    for seat in (0, 2, 4, 5):
        obs_a2 = st_a.make_observation(seat)
        obs_b2 = st_b.make_observation(seat)
        assert obs_a2 == obs_b2
        leg = list_legal_wave_actions(st_a, seat, wave=2)
        assert AttentiveCoreAgent(bot_seed=99).choose_wave_action(
            obs_a2, leg, wave=2
        ) == AttentiveCoreAgent(bot_seed=99).choose_wave_action(obs_b2, leg, wave=2)

    # 3) Cas témoin #30 Le Tisseur de Lucioles
    st_off = GameState(GameConfig(peuples=("M", "E", "I"), difficulty="NORMAL"))
    st_off.rayons[1].abatteuse.anneaux = 0
    st_off.reserve_anneaux = 3
    st_off.seat_draws[1].drawn_piece = machine_piece(PEUPLE_ENTITES, MACHINE_ABATTEUSE)
    st_off.seat_draws[1].dice = (1,)
    st_off.seat_draws[2].drawn_piece = machine_piece(PEUPLE_INSECTES, MACHINE_BULLDOZER)
    st_off.seat_draws[2].dice = (6,)
    st_off.tisseur_actif_debut_tour = False

    st_on = st_off.clone()
    st_on.tiles["#30"].status = STATUS_ACTIF
    st_on.tiles["#30"].reve_col = 4
    st_on.tisseur_actif_debut_tour = True

    obs_m_off = st_off.make_observation(0)
    obs_m_on = st_on.make_observation(0)
    assert obs_m_off.seat_draws[1].is_public is False
    assert obs_m_off.seat_draws[1].revealed_piece is None
    assert obs_m_off.seat_draws[1].dice == ()
    assert obs_m_on.seat_draws[1].is_public is True
    assert obs_m_on.seat_draws[1].revealed_piece == machine_piece(
        PEUPLE_ENTITES, MACHINE_ABATTEUSE
    )
    assert obs_m_on.seat_draws[1].dice == (1,)
    assert obs_m_on.seat_draws[2].is_public is True
    assert obs_m_on.seat_draws[2].dice == (6,)

    # Un bot lisant les menaces visibles réagit différemment sous Tisseur actif vs inactif.
    # Le barème est pris sans le recalage des tuiles du profil attentif (lot 3 du labo) : ce
    # test porte sur la lecture des menaces, pas sur l'arbitrage entre forêt et tuiles.
    st_on.wave = 2
    st_off.wave = 2
    leg_t = list_legal_wave_actions(st_on, 0, wave=2)

    def _lecteur_de_menaces() -> HeuristicParameterizedAgent:
        return HeuristicParameterizedAgent(
            bot_seed=1, horizon=5, partner_reasoning=2, temperature=0.0, tile_knowledge=1.0
        )

    act_off = _lecteur_de_menaces().choose_wave_action(
        st_off.make_observation(0), leg_t, wave=2
    )
    act_on = _lecteur_de_menaces().choose_wave_action(
        st_on.make_observation(0), leg_t, wave=2
    )
    assert act_on[0] == "FORET" and act_on[1] in (
        1,
        2,
    )  # Protège le rayon menacé révélé par #30
    assert act_off != act_on


# =====================================================================
# DÉFI 02 — Simultanéité pure & Départages
# =====================================================================


def test_defi_02_simultaneite_pure_et_departages() -> None:
    cfg = GameConfig(peuples=("M", "H", "R", "O", "E"), difficulty="NORMAL")
    # 1) Conflit à 3 joueurs sur #07 (Gouverneur=M(0), Voisin=H(1), autre=O(3)) + toutes permutations 3!
    base = GameState(cfg)
    subs = {
        0: ("TUILE", "#07", False),  # M (Gouverneur)
        3: ("TUILE", "#07", False),  # O (Autre)
        1: ("TUILE", "#07", False),  # H (Voisin)
    }
    snapshots = []
    for perm in itertools.permutations(subs.keys()):
        st = base.clone()
        ordered = {k: subs[k] for k in perm}
        resolve_wave_simultaneous(st, ordered, wave=2)
        snapshots.append(st.canonical_snapshot())
        assert sorted(st.tiles["#07"].occupants) == [0, 1]
        # O (3) se replie sur sa propre Abatteuse (pos 2 en NORMAL)
        assert st.rayons[3].parcel(2).defenseurs == [3]
        assert st.clause_counters["repli_abatteuse"] == 1
        assert audit_invariants(st) == []
    assert all(s == snapshots[0] for s in snapshots)

    # 2) Maintien acquis d'un pion Vague 1 (O=3) face au Gouverneur (M=0) et Voisin (H=1) en Vague 2
    st_w = GameState(cfg)
    st_w.tiles["#07"].occupants.append(3)
    st_w.hands[3] -= 1
    resolve_wave_simultaneous(
        st_w,
        {0: ("TUILE", "#07", False), 1: ("TUILE", "#07", False)},
        wave=2,
    )
    assert sorted(st_w.tiles["#07"].occupants) == [0, 3]
    assert st_w.rayons[1].parcel(2).defenseurs == [1]

    # 3) Effacement du Tambour face à un Défenseur réel visant le même Rêve dans la même vague
    st_t = GameState(cfg)
    resolve_wave_simultaneous(
        st_t,
        {1: ("TUILE", "#21", True), 0: ("TUILE", "#21", False)},
        wave=2,
    )
    assert sorted(st_t.tiles["#21"].occupants) == [0, 1]
    assert st_t.tiles["#21"].tambour is False
    assert st_t.tambour_en_reserve is True
    assert st_t.clause_counters["tambour_evince_simultane"] == 1

    # 4) Repli en main si rayon rasé
    st_r = GameState(cfg)
    for pp in st_r.rayons[3].parcelles:
        pp.arbres_debout = 0
        pp.souches = 0
    st_r.rayons[3].est_rase = True
    st_r.rayons[3].abatteuse.retiree = True
    st_r.rayons[3].abatteuse.pos = 0
    st_r.rayons[3].bulldozer.retiree = True
    st_r.rayons[3].bulldozer.pos = 0
    st_r.palets_retires = 11
    resolve_wave_simultaneous(
        st_r,
        {
            0: ("TUILE", "#07", False),
            1: ("TUILE", "#07", False),
            3: ("TUILE", "#07", False),
        },
        wave=2,
    )
    assert st_r.hands[3] == 2  # Resté en main
    assert st_r.clause_counters["repli_main_rayon_rase"] == 1

    # 5) Interdiction de PASSER dès qu'un coup légal existe + abstention forcée V1 sans rattrapage V2
    st_p = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    leg = list_legal_wave_actions(st_p, 0, wave=1)
    assert ("PASSER",) not in leg

    # Raser rayon 0 et rendre toutes ses tuiles adjacentes et tous les Rêves indisponibles
    for pp in st_p.rayons[0].parcelles:
        pp.arbres_debout = 0
        pp.souches = 0
    st_p.rayons[0].est_rase = True
    st_p.rayons[0].abatteuse.retiree = True
    st_p.rayons[0].abatteuse.pos = 0
    st_p.rayons[0].bulldozer.retiree = True
    st_p.rayons[0].bulldozer.pos = 0
    st_p.palets_retires = 11
    for tid in st_p.config.own_frontier_tiles(0):
        st_p.tiles[tid].status = STATUS_EN_REPOUSSE
        st_p.tiles[tid].repousse_epuisee = True
    assert list_legal_wave_actions(st_p, 0, wave=1) == (("PASSER",),)

    # Si siège 0 n'avait qu'1 Défenseur en main au début de l'Étape 2 -> 0 pose en V1 ET 0 pose en V2
    st_p.hands[0] = 1
    st_p.infiltre_in_bag[0] = True
    st_p.bag.append(infiltre_piece(PEUPLE_MAMMIFERES))
    st_p.rayons[1].parcel(1).defenseurs = []
    # Forcer le siège 0 à enregistrer ce qu'il reçoit
    called_w2_for_0: list[int] = []

    def _w_fn(obs: PlayerObservation, legal: tuple[Action, ...], wave: int) -> Action:
        if obs.observer_seat == 0 and wave == 2:
            called_w2_for_0.append(1)
        return legal[0]

    run_step2_pose_et_revelation(st_p, _ScriptedAgent(wave_fn=_w_fn))
    assert st_p.clause_counters["abstention_forcee_vague1"] == 1
    assert called_w2_for_0 == []


# =====================================================================
# DÉFI 03 — Chronologie fine des étapes
# =====================================================================


def test_defi_03_chronologie_fine_des_etapes() -> None:
    # 1) #05 Toucan toco historique (toucan_frein=False) bâti en Étape 3 n'étouffe PAS sur le dé déjà écarté en Étape 2
    cfg = GameConfig(
        peuples=("M", "R", "O"), difficulty="NORMAL", toucan_frein=False
    )
    st = GameState(cfg)
    st.tiles["#05"].occupants = [1, 2]
    st.hands[1] -= 1
    st.hands[2] -= 1
    # R (1) pioche son Abatteuse avec dé 5 ; O (2) pioche son Bulldozer avec dés (2, 5) et garde 2
    st.seat_draws[1].drawn_piece = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    st.seat_draws[1].dice = (5,)
    st.seat_draws[2].drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_BULLDOZER)
    st.seat_draws[2].dice = (2, 5)
    st.bag = [
        bp
        for bp in st.bag
        if bp not in (st.seat_draws[1].drawn_piece, st.seat_draws[2].drawn_piece)
    ]
    run_step2_pose_et_revelation(st, _ScriptedAgent(oiseaux_die_idx=0))
    assert st.rayons[1].abatteuse.track_col == 5
    run_step3_constructions(st, _ScriptedAgent())
    run_step5a_accalmie(st, _ScriptedAgent())
    assert st.tiles["#05"].status == STATUS_ACTIF
    # Le jeton de R en case 5 est toujours là (Toucan a manqué la fenêtre!)
    assert st.rayons[1].abatteuse.track_col == 5
    assert st.clause_counters["toucan_etouffement"] == 0

    # Déjà ACTIF avant Étape 2 : Étouffe bien sur de_ecarte (y compris sur double!)
    st2 = GameState(cfg)
    st2.tiles["#05"].status = STATUS_ACTIF
    st2.seat_draws[1].drawn_piece = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    st2.seat_draws[1].dice = (3,)
    st2.seat_draws[2].drawn_piece = machine_piece(PEUPLE_OISEAUX, MACHINE_BULLDOZER)
    st2.seat_draws[2].dice = (3, 3)
    st2.bag = [
        bp
        for bp in st2.bag
        if bp not in (st2.seat_draws[1].drawn_piece, st2.seat_draws[2].drawn_piece)
    ]
    run_step2_pose_et_revelation(st2, _ScriptedAgent(oiseaux_die_idx=0))
    assert st2.rayons[1].abatteuse.track_col == 0
    assert st2.clause_counters["toucan_etouffement"] == 1

    # 2) Nid bâti via #23 Cheffe en 4.A.2 pond dès 4.A.4
    st_n = GameState(GameConfig(peuples=("O", "H", "I", "M"), difficulty="NORMAL"))
    st_n.tiles["#23"].status = STATUS_ACTIF
    st_n.tiles["#23"].reve_col = 4
    st_n.tiles["#23"].occupants = [0, 1]
    st_n.hands[0] -= 1
    st_n.hands[1] -= 1
    ins_before = st_n.reserve_insectes
    run_step4a_engagement(
        st_n,
        _ScriptedAgent(
            option_fn=lambda _o, ctx, _t, opts: next(
                (x for x in opts if ctx == "STEP4A2_CHEFFE" and x[1] == "#16"),
                opts[0],
            )
        ),
    )
    assert st_n.tiles["#16"].status == STATUS_ACTIF
    assert st_n.reserve_insectes == ins_before - 1

    # 3) En 4.B Temps 2 : anneau d'Altération prioritaire sur Piège (Piège non consommé)
    st_ap = GameState(GameConfig(peuples=("M", "R", "E"), difficulty="NORMAL"))
    st_ap.rayons[2].abatteuse.pos = 3
    st_ap.rayons[2].abatteuse.track_col = 5  # SUR_PLACE -> avance 0
    st_ap.rayons[2].abatteuse.anneaux = 1
    st_ap.rayons[2].parcel(3).piege = True
    st_ap.rayons[1].parcel(3).piege = False
    st_ap.bag = [
        bp
        for bp in st_ap.bag
        if bp != machine_piece(PEUPLE_ENTITES, MACHINE_ABATTEUSE)
    ]
    run_step4b_assaut(st_ap)
    assert st_ap.rayons[2].abatteuse.anneaux == 0
    assert st_ap.rayons[2].abatteuse.pos == 2  # Recul
    assert st_ap.rayons[2].parcel(3).piege is True  # Piège intact !
    assert st_ap.clause_counters["alteration_prioritaire_sur_piege"] == 1
    assert st_ap.clause_counters["piege_declenche"] == 0

    # 4) #21 Le Rêve de la Guerrière : bonus sur cases < col(#21), mais +0 sur sa propre case
    st_g = GameState(
        GameConfig(
            peuples=("M", "H", "O"),
            difficulty="NORMAL",
            gardiens_vague1=False,
            tambour_appel=False,
            oubli_case_entiere=False,
        )
    )
    st_g.tiles["#21"].status = STATUS_ACTIF
    st_g.tiles["#21"].reve_col = 4
    st_g.tiles["#21"].occupants = [0, 1]  # 2 occupants -> +2 défense
    st_g.hands[0] -= 1
    st_g.hands[1] -= 1
    # Combat en case 1 (AU_LOIN : avance 2, mod -1) sur M (seat 0): pos 1->3 (chiffre 2, seuil=1)
    # Sans Guerrière defense=0, avec Guerrière (+2) => PARADE !
    st_g.rayons[0].bulldozer.track_col = 1
    # Case 4 (DEVANT : avance 1, mod 0) : 2 jetons sur la case (Abatteuse + Bulldozer de H=1).
    # En Temps 1, #21 Étouffe Abatteuse et rend ses 2 occupants AVANT Temps 2 =>
    # Bulldozer (pos 1->2, chiffre 1, seuil 1) combat en Temps 2 avec bonus Guerrière = 0 => PERCÉE !
    st_g.rayons[1].abatteuse.track_col = 4
    st_g.rayons[1].bulldozer.track_col = 4
    st_g.bag = [
        bp
        for bp in st_g.bag
        if bp
        not in (
            machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER),
            machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE),
            machine_piece(PEUPLE_HUMAINS, MACHINE_BULLDOZER),
        )
    ]
    run_step4b_assaut(st_g)
    assert len(st_g.rayons[0].jetons_percee) == 0  # Paré grâce à Guerrière
    assert st_g.rayons[1].abatteuse.track_col == 0
    assert len(st_g.rayons[1].jetons_percee) == 1  # Percé car #21 déjà résolue en Temps 1


# =====================================================================
# DÉFI 04 — Comptabilité exacte & Invariants pas-à-pas (>= 500 parties)
# =====================================================================


def test_defi_04_comptabilite_exacte_et_invariants_pas_a_pas() -> None:
    diffs = ("NORMAL", "DIFFICILE")
    # 504 parties couvrant N in {3,4,5,6} et les 2 difficultés avec hook d'invariants
    n_games = 0
    for idx in range(504):
        circle = ALL_197_CIRCLES[(idx * 7) % len(ALL_197_CIRCLES)]
        diff = diffs[idx % 2]
        sc = GameScenario.generate(70000 + idx)
        st = GameState(GameConfig(peuples=circle.peuples, difficulty=diff))
        ag = (
            AttentiveCoreAgent(bot_seed=1000 + idx)
            if idx % 2 == 0
            else UniformRandomAgent(bot_seed=2000 + idx)
        )
        res = play_game(st, sc, ag, check_invariants=True)
        assert 1 <= res.tour_fin <= 7
        assert res.arbres_debout + res.souches + res.palets_retires == st.config.total_initial_palets
        assert res.tour_fin >= 2 or res.outcome == OUTCOME_DECOMPTE_FINAL
        n_games += 1
    assert n_games == 504

    # Vérifier qu'aucun Triomphe anticipé n'est proclamé au Tour 7 (6 tuiles sombres -> Décompte final)
    st_t7 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_t7.tour = 7
    st_t7.col_sombre = [True] * 6
    for tid in st_t7.config.active_tiles:
        st_t7.tiles[tid].status = STATUS_EN_REPOUSSE
    assert run_step5a_accalmie(st_t7, _ScriptedAgent()) is None
    assert st_t7.clause_counters["triomphe_tour_7"] == 0
    res_7 = run_step5b_menage_ou_decompte(st_t7)
    assert res_7 is not None
    assert res_7.outcome == OUTCOME_DECOMPTE_FINAL
    assert res_7.tour_fin == 7


# =====================================================================
# DÉFI 05 — Étalons mathématiques exacts du Sac (isolé et couplé)
# =====================================================================


def test_defi_05_etalons_mathematiques_sac_isole_et_couple() -> None:
    cfg = GameConfig(peuples=("M", "R", "O", "H"), difficulty="NORMAL")
    n = 4
    m_count = 8
    l_base = 8
    trials = 5000

    tot_machines = 0
    patron_seen = 0
    patron_by_seat = [0] * n
    single_tok_seen = 0
    same_ray_both = 0
    infiltre_ret = 0
    tot_machines_with_inf = 0
    diff_k12_coupled: list[int] = []
    diff_k12_uncoupled: list[int] = []
    target_tok = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    other_tok = machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER)
    inf_m = infiltre_piece(PEUPLE_MAMMIFERES)
    inf_r = infiltre_piece(PEUPLE_REPTILES)

    for i in range(trials):
        sc = GameScenario.generate_turn1(500000 + i)
        sc_alt = GameScenario.generate_turn1(900000 + i)

        # Branche de base (K=0)
        st = GameState(cfg)
        run_step1_ecoute(st, sc)
        drawn = [sd.drawn_piece for sd in st.seat_draws if sd.drawn_piece is not None]
        m_drawn = sum(1 for bp in drawn if bp.kind == "MACHINE")
        tot_machines += m_drawn
        if st.patron_ray is not None:
            patron_seen += 1
            patron_by_seat[st.patron_ray] += 1
        if target_tok in drawn:
            single_tok_seen += 1
            if other_tok in drawn:
                same_ray_both += 1

        # Branche K=1 (1 infiltré) couplée au même GameScenario
        st_inf = GameState(cfg)
        st_inf.infiltre_in_bag[0] = True
        st_inf.bag.append(inf_m)
        run_step1_ecoute(st_inf, sc)
        m_drawn_inf = sum(
            1
            for sd in st_inf.seat_draws
            if sd.drawn_piece is not None and sd.drawn_piece.kind == "MACHINE"
        )
        tot_machines_with_inf += m_drawn_inf
        if not st_inf.infiltre_in_bag[0]:
            infiltre_ret += 1

        # Branche K=2 (2 infiltrés) couplée vs découplée pour réduction de variance CRN
        if i < 1500:
            s2c = GameState(cfg)
            s2c.infiltre_in_bag[0] = True
            s2c.infiltre_in_bag[1] = True
            s2c.bag.append(inf_m)
            s2c.bag.append(inf_r)
            run_step1_ecoute(s2c, sc)
            m2c = sum(
                1
                for sd in s2c.seat_draws
                if sd.drawn_piece is not None and sd.drawn_piece.kind == "MACHINE"
            )
            diff_k12_coupled.append(m_drawn_inf - m2c)

            s2u = GameState(cfg)
            s2u.infiltre_in_bag[0] = True
            s2u.infiltre_in_bag[1] = True
            s2u.bag.append(inf_m)
            s2u.bag.append(inf_r)
            run_step1_ecoute(s2u, sc_alt)
            m2u = sum(
                1
                for sd in s2u.seat_draws
                if sd.drawn_piece is not None and sd.drawn_piece.kind == "MACHINE"
            )
            diff_k12_uncoupled.append(m_drawn_inf - m2u)

    def _tol_prop(p: float, k: int = 4) -> float:
        return k * math.sqrt(p * (1.0 - p) / trials)

    # 1) Espérance machines (K=0) = N = 4.0
    assert abs(tot_machines / trials - (n * m_count / l_base)) < 0.01
    # 2) Probabilité Patron = N / (L + 1) = 4/9 et équirépartition 1/9 par siège
    p_pat = n / (l_base + 1)
    assert abs(patron_seen / trials - p_pat) < _tol_prop(p_pat)
    for seat_cnt in patron_by_seat:
        assert abs(seat_cnt / trials - 1.0 / (l_base + 1)) < _tol_prop(1.0 / (l_base + 1))
    # 3) Probabilité d'un jeton donné = 1/2 et des 2 d'un même rayon = (N-1)/(2(2N-1))
    assert abs(single_tok_seen / trials - 0.5) < _tol_prop(0.5)
    p_both = (n - 1) / (2 * (2 * n - 1))
    assert abs(same_ray_both / trials - p_both) < _tol_prop(p_both)
    # 4) Baisse moyenne induite par 1 infiltré = N*M/(L*(L+1)) et retour = N/(L+1)
    expected_drop = (n * m_count) / (l_base * (l_base + 1))
    assert abs((tot_machines - tot_machines_with_inf) / trials - expected_drop) < 0.05
    assert abs(infiltre_ret / trials - p_pat) < _tol_prop(p_pat)

    # 5) Variance de la différence couplée fortement inférieure à la découplée (K=1 vs K=2)
    def _var(xs: list[int]) -> float:
        mu = sum(xs) / len(xs)
        return sum((x - mu) ** 2 for x in xs) / len(xs)

    assert _var(diff_k12_coupled) < _var(diff_k12_uncoupled) * 0.6

    # 6) Avec #09 Anaconda retenant 1 machine (K=0, M=2N-1=7), toujours exactement N machines tirées
    cfg_an = GameConfig(peuples=("M", "R", "H", "O"), difficulty="NORMAL")
    for j in range(100):
        st_a = GameState(cfg_an)
        st_a.tiles["#09"].status = STATUS_ACTIF
        st_a.tiles["#09"].anaconda_captive_piece = target_tok
        st_a.tiles["#09"].anaconda_has_piege = True
        st_a.rayons[0].abatteuse.captive_anaconda = True
        st_a.reserve_pieges -= 1
        st_a.bag.remove(target_tok)
        run_step1_ecoute(st_a, GameScenario.generate_turn1(30000 + j))
        cnt_m = sum(
            1
            for sd in st_a.seat_draws
            if sd.drawn_piece is not None and sd.drawn_piece.kind == "MACHINE"
        )
        assert cnt_m == n


# =====================================================================
# DÉFI 06 — Choix sans effet au Tour 7
# =====================================================================


def test_defi_06_choix_sans_effet_tour_7() -> None:
    cfg = GameConfig(**JEU_RC5, peuples=("M", "R", "O"), difficulty="NORMAL")
    base = GameState(cfg)
    base.tour = 7
    base.col_sombre = [True] * 6
    base.tiles["#02"].status = STATUS_ACTIF
    base.rayons[1].parcel(2).defenseurs = [1]  # R en forêt
    base.hands[1] -= 1
    base.rayons[0].parcel(2).defenseurs = [0]  # M en forêt (frontière de #02)
    base.hands[0] -= 1

    def _run_with(act_r: Action, act_m: Action):
        st = base.clone()

        def _acc(obs: PlayerObservation, legal: tuple[Action, ...]) -> Action:
            if obs.observer_seat == 1 and act_r in legal:
                return act_r
            if obs.observer_seat == 0 and act_m in legal:
                return act_m
            return ("PASSER",)

        r5a = run_step5a_accalmie(st, _ScriptedAgent(accalmie_fn=_acc))
        if r5a is not None:
            return r5a
        r5b = run_step5b_menage_ou_decompte(st)
        assert r5b is not None
        return r5b

    res_pass = _run_with(("PASSER",), ("PASSER",))
    res_inf = _run_with(("INFILTRER", 1, 2), ("PASSER",))
    res_piege = _run_with(("TENDRE_PIEGE", 1, 2, "RESERVE", 0, 2), ("PASSER",))
    assert res_inf == res_pass
    assert res_piege == res_pass

    # En v1.0-rc5, l'enracinement automatique de fin de Tour 7 convertit la souche restante sans pause BGA
    base.rayons[0].parcel(2).arbres_debout = 0
    base.rayons[0].parcel(2).souches = 1
    res_no_enr = _run_with(("PASSER",), ("PASSER",))
    res_enr = _run_with(("PASSER",), ("ENRACINER", "#02", "FORET", 0, 2))
    assert res_enr == res_no_enr
    assert res_no_enr.symboles == 1
    assert res_no_enr.conversions_effectives == 1
    assert res_no_enr.score_final == res_pass.score_final


# =====================================================================
# DÉFI 07 — Crédit contrefactuel élémentaire
# =====================================================================


def test_defi_07_credit_contrefactuel_elementaire() -> None:
    # Cas témoin 1 : Abatteuse T7 couche 2 arbres (parcelle rang 3 ordinaire, ou rang 5 Coupe rase)
    def _t7_scenario(*, defend: bool, n_symbols: int, is_dr: bool) -> int:
        st = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
        st.tour = 7
        st.col_sombre = [True] * 6
        target_rang = 5 if is_dr else 3
        if is_dr:
            st.palets_retires += st.rayons[0].parcel(5).arbres_debout - 2
            st.rayons[0].parcel(5).arbres_debout = 2
            st.rayons[0].parcel(5).souches = 0
            st.rayons[0].parcel(5).chiffre_grave = 2
            st.rayons[0].abatteuse.pos = 5
        else:
            st.rayons[0].parcel(3).arbres_debout = 2
            st.rayons[0].parcel(3).souches = 0
            st.rayons[0].abatteuse.pos = 3
        st.rayons[0].abatteuse.track_col = 1  # SUR_PLACE face sombre -> avance 0, seuil = 2+1 = 3
        st.bag = [
            bp
            for bp in st.bag
            if bp != machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
        ]
        # Gardiens en Repousse = n_symbols (parmi #01, #02)
        for tid in ("#01", "#02")[:n_symbols]:
            st.tiles[tid].status = STATUS_EN_REPOUSSE
        if defend:
            st.rayons[0].parcel(target_rang).defenseurs = [0, 1]
            st.rayons[0].parcel(target_rang).duel = True
            st.hands[0] -= 1
            st.hands[1] -= 1
            st.duel_en_reserve = False
        run_step4b_assaut(st)
        res = run_step5b_menage_ou_decompte(st)
        assert res is not None
        return res.score_final

    # 2 symboles, Percée ordinaire : gain net de la Parade = 0
    assert _t7_scenario(defend=True, n_symbols=2, is_dr=False) - _t7_scenario(
        defend=False, n_symbols=2, is_dr=False
    ) == 0
    # 1 symbole, Percée ordinaire : gain net de la Parade = +1
    assert _t7_scenario(defend=True, n_symbols=1, is_dr=False) - _t7_scenario(
        defend=False, n_symbols=1, is_dr=False
    ) == 1
    # Coupe rase (rang 5 Le Cœur), 2 symboles : gain net de la Parade = +2
    assert _t7_scenario(defend=True, n_symbols=2, is_dr=True) - _t7_scenario(
        defend=False, n_symbols=2, is_dr=True
    ) == 2

    # Cas témoin 2 : #19 La Ruche des Mélipones historique (0 palet retiré, trace de Percée bloque TRIOMPHE_EVEIL)
    st_ruche = GameState(
        GameConfig(
            peuples=("M", "H", "I"),
            difficulty="NORMAL",
            permutation_16_19=False,
            insectes_depart_2=False,
        )
    )
    st_ruche.tour = 3
    for tid in ("#07", "#13"):  # Tous les Gardiens de la table en Repousse
        st_ruche.tiles[tid].status = STATUS_EN_REPOUSSE
    st_ruche.tiles["#19"].status = STATUS_ACTIF
    st_ruche.tiles["#19"].nid_pos = (1, 2)
    st_ruche.rayons[1].parcel(2).nid_id = "#19"
    st_ruche.rayons[1].parcel(2).arbres_debout = 0
    st_ruche.rayons[1].parcel(2).souches = 1
    st_ruche.rayons[1].parcel(2).insectes = 1
    st_ruche.reserve_insectes -= 1
    st_ruche.rayons[1].bulldozer.pos = 2
    st_ruche.rayons[1].bulldozer.track_col = 5  # SUR_PLACE -> avance 0, seuil 2 > def 1
    st_ruche.bag = [
        bp
        for bp in st_ruche.bag
        if bp != machine_piece(PEUPLE_HUMAINS, MACHINE_BULLDOZER)
    ]
    palets_before = st_ruche.palets_retires
    run_step4b_assaut(st_ruche)
    assert st_ruche.palets_retires == palets_before  # 0 palet retiré !
    assert st_ruche.rayons[1].parcel(2).souches == 1
    assert len(st_ruche.rayons[1].jetons_percee) == 1  # Trace publique posée !
    assert st_ruche.clause_counters["ruche_protection_souches_percee_zero"] == 1
    assert run_step5a_accalmie(st_ruche, _ScriptedAgent()) is None  # Triomphe BLOQUÉ !


# =====================================================================
# DÉFI 08 — Résolution exacte des 4 micro-arbitrages S1
# =====================================================================


def test_defi_08_quatre_micro_arbitrages_s1() -> None:
    # (a) #24 Chamane (Dossier 3C) : ne fait Glisser que l'autre Rêve actif le plus à droite (#26 : 3->1)
    st_c = GameState(GameConfig(peuples=("H", "E", "M"), difficulty="NORMAL"))
    st_c.tiles["#24"].status = STATUS_ACTIF
    st_c.tiles["#24"].reve_col = 5
    st_c.tiles["#24"].tambour = True
    st_c.tambour_en_reserve = False
    st_c.tiles["#21"].status = STATUS_ACTIF
    st_c.tiles["#21"].reve_col = 2
    st_c.tiles["#26"].status = STATUS_ACTIF
    st_c.tiles["#26"].reve_col = 3
    run_step4a_engagement(st_c, _ScriptedAgent())
    assert st_c.tiles["#21"].status == STATUS_ACTIF and st_c.tiles["#21"].reve_col == 2
    assert st_c.tiles["#26"].status == STATUS_ACTIF and st_c.tiles["#26"].reve_col == 1
    assert st_c.clause_counters["chamane_glissement_cascade"] == 1

    # (b) #10 Matamata (Mat-A) : nettoie Défenseurs/Duel/Insectes et démonte si dernière parcelle
    st_m = GameState(
        GameConfig(
            peuples=("M", "R", "E", "I"),
            difficulty="NORMAL",
            insectes_depart_2=False,
        )
    )
    st_m.tiles["#10"].status = STATUS_ACTIF
    st_m.tiles["#10"].occupants = [1]
    st_m.hands[1] -= 1
    # Parcelle (R=1, rang 1) porte 1 Défenseur, le Duel et 1 Insecte, sans machine/Nid/Piège
    st_m.rayons[1].bulldozer.pos = 2
    p1 = st_m.rayons[1].parcel(1)
    p1.defenseurs = [0]
    st_m.hands[0] -= 1
    p1.duel = True
    st_m.duel_en_reserve = False
    p1.insectes = 1
    st_m.reserve_insectes -= 1
    st_m.rayons[1].parcel(3).piege = False
    st_m.reserve_pieges += 1
    run_step4a_engagement(
        st_m,
        _ScriptedAgent(
            option_fn=lambda _o, ctx, _t, opts: (
                ("MATAMATA_COUVRIR", 1, 1) if ctx == "STEP4A3_MATAMATA" else opts[0]
            )
        ),
    )
    assert st_m.tiles["#10"].matamata_pos == (1, 1)
    assert p1.matamata_couvre is True
    assert p1.defenseurs == [] and st_m.hands[0] == 2 and st_m.hands[1] == 2
    assert p1.duel is False and st_m.duel_en_reserve is True
    assert p1.insectes == 0 and st_m.reserve_insectes == 4
    # Maintenant raser les parcelles 2..5 du rayon 1 (R) -> Matamata devient seule boisée -> démontée auto !
    for rg in (2, 3, 4):
        st_m.palets_retires += (
            st_m.rayons[1].parcel(rg).arbres_debout + st_m.rayons[1].parcel(rg).souches
        )
        st_m.rayons[1].parcel(rg).arbres_debout = 0
        st_m.rayons[1].parcel(rg).souches = 0
    st_m.rayons[1].abatteuse.pos = 5
    st_m.rayons[1].bulldozer.pos = 5
    st_m.rayons[1].bulldozer.track_col = 5  # SUR_PLACE -> Coupe rase Dernier Rempart rang 5
    st_m.bag = [
        bp
        for bp in st_m.bag
        if bp != machine_piece(PEUPLE_REPTILES, MACHINE_BULLDOZER)
    ]
    run_step4b_assaut(st_m)
    assert st_m.tiles["#10"].status == STATUS_A_CONSTRUIRE
    assert st_m.tiles["#10"].matamata_pos is None
    assert p1.matamata_couvre is False
    assert st_m.clause_counters["matamata_demontee_derniere_parcelle"] == 1
    assert audit_invariants(st_m) == []

    # (c) #17 Bivouac (Biv-A) : déplacement auto si parcelle sans Nid, bloqué si autre Nid
    st_b1 = GameState(GameConfig(peuples=("R", "I", "M"), difficulty="NORMAL"))
    st_b1.tiles["#17"].status = STATUS_ACTIF
    st_b1.tiles["#17"].nid_pos = (1, 1)
    st_b1.rayons[1].parcel(1).nid_id = "#17"
    st_b1.rayons[1].parcel(1).insectes = 2
    st_b1.reserve_insectes -= 2
    st_b1.rayons[0].abatteuse.pos = 3
    st_b1.rayons[0].abatteuse.track_col = 2
    st_b1.bag = [
        bp
        for bp in st_b1.bag
        if bp != machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    ]
    run_step4a_engagement(
        st_b1,
        _ScriptedAgent(
            option_fn=lambda _o, ctx, _t, opts: (
                ("BIVOUAC_ETOUFFER", 0, MACHINE_ABATTEUSE)
                if ctx == "STEP4A4_BIVOUAC"
                else opts[0]
            )
        ),
    )
    assert st_b1.rayons[0].abatteuse.track_col == 0
    assert st_b1.tiles["#17"].nid_pos == (0, 3)
    assert st_b1.clause_counters["bivouac_deplacement_auto"] == 1

    # Avec un autre Nid (#16) déjà sur (0, 3) -> Étouffement réussi, Bivouac reste sur (1, 1)
    st_b2 = GameState(GameConfig(peuples=("R", "I", "M"), difficulty="NORMAL"))
    st_b2.tiles["#17"].status = STATUS_ACTIF
    st_b2.tiles["#17"].nid_pos = (1, 1)
    st_b2.rayons[1].parcel(1).nid_id = "#17"
    st_b2.rayons[1].parcel(1).insectes = 2
    st_b2.reserve_insectes -= 2
    st_b2.tiles["#16"].status = STATUS_ACTIF
    st_b2.tiles["#16"].nid_pos = (0, 3)
    st_b2.rayons[0].parcel(3).nid_id = "#16"
    st_b2.rayons[0].abatteuse.pos = 3
    st_b2.rayons[0].abatteuse.track_col = 2
    st_b2.bag = [
        bp
        for bp in st_b2.bag
        if bp != machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    ]
    run_step4a_engagement(
        st_b2,
        _ScriptedAgent(
            option_fn=lambda _o, ctx, _t, opts: (
                ("BIVOUAC_ETOUFFER", 0, MACHINE_ABATTEUSE)
                if ctx == "STEP4A4_BIVOUAC"
                else opts[0]
            )
        ),
    )
    assert st_b2.rayons[0].abatteuse.track_col == 0
    assert st_b2.tiles["#17"].nid_pos == (1, 1)
    assert st_b2.clause_counters["bivouac_bloque_autre_nid"] == 1

    # (d) Éclosion Nid par Nid : #17 recycle 2 Insectes (réserve=0 -> 2), #16 pond 1 Insecte !
    st_e = GameState(
        GameConfig(
            peuples=("R", "I", "M"),
            difficulty="NORMAL",
            auto_order_same_player=False,
        )
    )
    st_e.reserve_insectes = 0
    st_e.rayons[1].parcel(2).insectes = 0
    st_e.tiles["#17"].status = STATUS_ACTIF
    st_e.tiles["#17"].nid_pos = (1, 1)
    st_e.rayons[1].parcel(1).nid_id = "#17"
    st_e.rayons[1].parcel(1).insectes = 5
    st_e.tiles["#16"].status = STATUS_ACTIF
    st_e.tiles["#16"].nid_pos = (2, 1)
    st_e.rayons[2].parcel(1).nid_id = "#16"
    st_e.rayons[0].abatteuse.track_col = 3
    st_e.bag = [
        bp
        for bp in st_e.bag
        if bp != machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    ]
    run_step4a_engagement(
        st_e,
        _ScriptedAgent(
            option_fn=lambda _o, ctx, _t, opts: (
                ("CHOISIR", "#17")
                if ctx == "STEP4A4_NID_ORDER"
                else (
                    ("BIVOUAC_ETOUFFER", 0, MACHINE_ABATTEUSE)
                    if ctx == "STEP4A4_BIVOUAC"
                    else opts[0]
                )
            )
        ),
    )
    assert st_e.rayons[2].parcel(1).insectes == 1
    assert st_e.reserve_insectes == 1
    assert st_e.clause_counters["eclosion_recyclage_chaine"] == 1


# =====================================================================
# DÉFI 09 — Énumération exacte de l'espace des tables
# =====================================================================


def test_defi_09_enumeration_exacte_espace_des_tables() -> None:
    by_n = Counter(c.n_players for c in ALL_197_CIRCLES)
    assert by_n == {3: 20, 4: 45, 5: 72, 6: 60}
    assert len(ALL_197_CIRCLES) == 197
    assert len(ALL_394_STARTS) == 394
    tile_by_n: dict[str, Counter[int]] = {tid: Counter() for tid in ALL_TILE_IDS}
    for c in ALL_197_CIRCLES:
        for tid in c.active_tiles:
            tile_by_n[tid][c.n_players] += 1
    for tid in ALL_TILE_IDS:
        assert tile_by_n[tid] == {3: 4, 4: 12, 5: 24, 6: 24}, (tid, tile_by_n[tid])
        assert sum(tile_by_n[tid].values()) == 64


# =====================================================================
# DÉFI 10 — Registre des compteurs de clauses (clause_counters)
# =====================================================================


def test_defi_10_registre_clause_counters() -> None:
    # 1) Nid démonté par vidage + Nid non posable faute de parcelle libre
    st = GameState(GameConfig(peuples=("M", "I", "O"), difficulty="NORMAL"))
    st.tiles["#16"].status = STATUS_ACTIF
    st.tiles["#16"].nid_pos = (1, 5)
    st.rayons[1].parcel(5).nid_id = "#16"
    st.rayons[1].abatteuse.pos = 5
    st.rayons[1].abatteuse.track_col = 5  # Coupe rase Le Cœur rang 5
    st.bag = [
        bp
        for bp in st.bag
        if bp != machine_piece(PEUPLE_INSECTES, MACHINE_ABATTEUSE)
    ]
    run_step4b_assaut(st)
    assert st.clause_counters["nid_demonte_vidage"] == 1
    assert st.clause_counters["coupe_rase_coeur"] == 1

    # Nid non posable faute de parcelle libre
    st_np = GameState(GameConfig(peuples=("M", "I", "O"), difficulty="NORMAL"))
    for rs in (0, 1):
        for p in st_np.rayons[rs].parcelles:
            if p.insectes > 0:
                st_np.reserve_insectes += p.insectes
                p.insectes = 0
            p.arbres_debout = 0
            p.souches = 0
        st_np.rayons[rs].est_rase = True
        st_np.rayons[rs].abatteuse.retiree = True
        st_np.rayons[rs].abatteuse.pos = 0
        st_np.rayons[rs].bulldozer.retiree = True
        st_np.rayons[rs].bulldozer.pos = 0
    st_np.palets_retires = 22
    st_np.tiles["#16"].occupants = [0, 1]
    st_np.hands[0] -= 1
    st_np.hands[1] -= 1
    run_step5b_end_of_turn_constructions(st_np, _ScriptedAgent())
    assert st_np.tiles["#16"].status == STATUS_A_CONSTRUIRE
    assert st_np.clause_counters["nid_non_posable_faute_parcelle"] == 1

    # 2) Clause théorique « piste pleine à 6 Rêves » = 0 en catalogue standard, 1 en état synthétique
    st_std = GameState(GameConfig(peuples=("M", "H", "E"), difficulty="NORMAL"))
    play_game(st_std, GameScenario.generate(4242), AttentiveCoreAgent(bot_seed=42))
    assert st_std.clause_counters["piste_reves_pleine_repousse_directe"] == 0

    from engine import TileState

    st_6r = GameState(GameConfig(peuples=("M", "H", "E", "R", "O", "I"), difficulty="NORMAL"))
    for col, tid in zip(range(1, 7), ("#21", "#22", "#23", "#24", "#25", "#26"), strict=True):
        st_6r.tiles[tid] = TileState(tile_id=tid, status=STATUS_ACTIF, reve_col=col)
    st_6r.tiles["#27"] = TileState(tile_id="#27", status=STATUS_A_CONSTRUIRE, occupants=[2, 3])
    st_6r.hands[2] -= 1
    st_6r.hands[3] -= 1
    run_step5b_end_of_turn_constructions(st_6r, _ScriptedAgent())
    assert st_6r.tiles["#27"].status == STATUS_EN_REPOUSSE
    assert st_6r.clause_counters["piste_reves_pleine_repousse_directe"] == 1

    # 3) Désactivable (track_clauses=False)
    st_off = GameState(
        GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", track_clauses=False)
    )
    play_game(st_off, GameScenario.generate(111), UniformRandomAgent(bot_seed=222))
    assert all(v == 0 for v in st_off.clause_counters.values())


# =====================================================================
# DÉFI 11 — Zéro arrêt pendant l'Assaut (4.B)
# =====================================================================


def test_defi_11_zero_arret_pendant_assaut_4b() -> None:
    sig = inspect.signature(run_step4b_assaut)
    assert "agent" not in sig.parameters

    class _PoisonAgent(AttentiveCoreAgent):
        def __init__(self, st_ref: GameState) -> None:
            super().__init__(bot_seed=9)
            self._st_ref = st_ref

        def _guard(self) -> None:
            if self._st_ref.etape == "4B_ASSAUT":
                raise AssertionError("Agent appelé pendant l'Étape 4.B !")

        def choose_wave_action(self, obs, legal_actions, *, wave):
            self._guard()
            return super().choose_wave_action(obs, legal_actions, wave=wave)

        def choose_oiseaux_die(self, obs, piece, dice):
            self._guard()
            return super().choose_oiseaux_die(obs, piece, dice)

        def choose_order(self, obs, context, items):
            self._guard()
            return super().choose_order(obs, context, items)

        def choose_option(self, obs, context, tile_id, options):
            self._guard()
            return super().choose_option(obs, context, tile_id, options)

        def choose_accalmie_action(self, obs, legal_actions):
            self._guard()
            return super().choose_accalmie_action(obs, legal_actions)

    for idx in range(20):
        c = ALL_197_CIRCLES[idx * 9]
        st = GameState(GameConfig(peuples=c.peuples, difficulty="NORMAL"))
        play_game(st, GameScenario.generate(888 + idx), _PoisonAgent(st))
        assert_assaut_pauses_valid(st)

    # Sous v1_0_candidat : une pause légale à décideur unique passe ; une pause invalide échoue.
    st_cand = GameState(
        GameConfig(
            peuples=("M", "R", "O"),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
        )
    )
    st_cand.record_assaut_pause(1, 0, "ASSAUT_TEST_CHOICE", 2)
    assert_assaut_pauses_valid(st_cand)
    st_cand_bad = GameState(
        GameConfig(
            peuples=("M", "R", "O"),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
        )
    )
    st_cand_bad.record_assaut_pause(1, 0, "ASSAUT_BAD", 1)
    try:
        assert_assaut_pauses_valid(st_cand_bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("Une pause invalide en 4.B doit être rejetée")


# =====================================================================
# DÉFI 12 — Reproductibilité déterministe stricte
# =====================================================================


def test_defi_12_reproductibilite_deterministe_stricte() -> None:
    c = ALL_197_CIRCLES[196]  # 6 joueurs -> couvre les 6 Peuples
    cfg = GameConfig(peuples=c.peuples, difficulty="NORMAL", record_log=True)

    def _run_once() -> tuple[list[str], list[str], dict[str, int], object]:
        fps: list[str] = []

        def _hook(_lbl: str, st: GameState) -> None:
            assert audit_invariants(st) == []
            fps.append(st.fingerprint())

        st = GameState(cfg)
        sc = GameScenario.generate(20261220)
        res = play_game(
            st,
            sc,
            UniformRandomAgent(bot_seed=314159),
            check_invariants=True,
            invariant_hook=_hook,
        )
        return fps, st.log, st.clause_counters, res

    r1 = _run_once()
    r2 = _run_once()
    assert r1 == r2


# =====================================================================
# Tests unitaires complémentaires des tuiles (#01..#30)
# =====================================================================


def test_additional_tiles_spot_checks() -> None:
    # #01 Caïman (R->M), #03 Atèle (M->O), #18 Guêpier (I->O) historiques (v1.0-rc5) sur cercle (R, M, O, I, E, H)
    st = GameState(
        GameConfig(
            **JEU_RC5,
            peuples=("R", "M", "O", "I", "E", "H"),
            difficulty="NORMAL",
            parade_maintien=False,
            caiman_recul=False,
            atele_coeur=False,
            guepier_sur_place=False,
            permutation_16_19=False,
            insectes_depart_2=False,
        )
    )
    st.tiles["#01"].status = STATUS_ACTIF
    st.tiles["#03"].status = STATUS_ACTIF
    st.tiles["#18"].status = STATUS_ACTIF
    st.tiles["#18"].nid_pos = (3, 1)
    st.rayons[3].parcel(1).nid_id = "#18"
    # Parade sur M (seat 1), parcelle 2 (chiffre 1), case 5 (SUR_PLACE -> mod +1 annulé par #18 car insecte >= 1!)
    st.rayons[1].abatteuse.pos = 2
    st.rayons[1].abatteuse.track_col = 5
    st.rayons[1].parcel(2).defenseurs = [1, 0]  # M (1) et R (0) -> M minimal
    st.hands[1] -= 1
    st.hands[0] -= 1
    st.rayons[1].parcel(2).duel = True
    st.duel_en_reserve = False
    st.rayons[1].parcel(2).insectes = 2
    st.reserve_insectes -= 2
    st.bag = [
        bp
        for bp in st.bag
        if bp != machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    ]
    run_step4b_assaut(st)
    assert st.rayons[1].abatteuse.pos == 1  # #01 Caïman recule
    assert st.rayons[1].parcel(2).defenseurs == [1]  # #03 Atèle garde M (minimal)
    assert st.rayons[1].parcel(2).duel is True  # Gardé car Défenseur conservé = M
    assert st.rayons[1].parcel(2).insectes == 0  # Sans #16 Termitière, Insectes rendus

    # #16 Termitière-Cathédrale historique (v1.0-rc5) (I->M) sur cercle (M, I, O)
    st16 = GameState(
        GameConfig(
            **JEU_RC5,
            peuples=("M", "I", "O"),
            difficulty="NORMAL",
            permutation_16_19=False,
            insectes_depart_2=False,
        )
    )
    st16.tiles["#16"].status = STATUS_ACTIF
    st16.tiles["#16"].nid_pos = (1, 1)
    st16.rayons[1].parcel(1).nid_id = "#16"
    st16.rayons[0].abatteuse.pos = 2
    st16.rayons[0].abatteuse.track_col = 4  # DEVANT avance 1 -> rang 3 (chiffre 2, seuil 2)
    st16.rayons[0].parcel(3).insectes = 2
    st16.reserve_insectes -= 2
    st16.bag = [
        bp
        for bp in st16.bag
        if bp != machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    ]
    run_step4b_assaut(st16)
    assert st16.rayons[0].parcel(3).insectes == 1  # #16 conserve 1 Insecte

    # #25 Petite Fille & #29 Aïeule d'Écorce au Décompte final
    st_sc = GameState(
        GameConfig(
            **JEU_RC5,
            peuples=("H", "E", "I"),
            difficulty="NORMAL",
            insectes_depart_2=False,
        )
    )
    st_sc.tour = 7
    st_sc.col_sombre = [True] * 6
    st_sc.tiles["#25"].status = STATUS_EN_REPOUSSE
    st_sc.tiles["#29"].status = STATUS_EN_REPOUSSE
    st_sc.tiles["#24"].status = STATUS_EN_REPOUSSE
    st_sc.rayons[0].parcel(1).arbres_debout = 0
    st_sc.rayons[0].parcel(1).souches = 1
    st_sc.rayons[1].parcel(1).arbres_debout = 0
    st_sc.rayons[1].parcel(1).souches = 1
    st_sc.rayons[2].parcel(1).arbres_debout = 0
    st_sc.rayons[2].parcel(1).souches = 1
    res_sc = run_step5b_menage_ou_decompte(st_sc)
    assert res_sc is not None
    # symboles = 3 versos Rêves (#24, #25, #29) + 1 insecte (#25) + 2 fixe (#29) = 6
    assert res_sc.symboles == 6
    assert res_sc.conversions_effectives == 3
    assert res_sc.symboles_excedentaires == 3

    # #02 Jaguar (M->R) & #08 Boto (M->E) en 4.A.1 et Enracinement libérant #09 Anaconda
    st_jb = GameState(GameConfig(**JEU_RC5, peuples=("M", "E", "H", "R"), difficulty="NORMAL"))
    st_jb.tiles["#02"].status = STATUS_ACTIF
    st_jb.tiles["#02"].in_bag = True
    st_jb.tiles["#02"].drawn_by_seat = 0
    st_jb.seat_draws[0].drawn_piece = JAGUAR_BAG_PIECE
    st_jb.tiles["#08"].status = STATUS_ACTIF
    st_jb.tiles["#08"].in_bag = True
    st_jb.tiles["#08"].drawn_by_seat = 1
    st_jb.seat_draws[1].drawn_piece = BOTO_BAG_PIECE
    st_jb.rayons[0].abatteuse.track_col = 4
    st_jb.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    alt_before = st_jb.reserve_anneaux
    run_step4a_engagement(st_jb, _ScriptedAgent())
    assert st_jb.tiles["#02"].in_bag is False
    assert st_jb.tiles["#08"].in_bag is False
    assert st_jb.rayons[0].abatteuse.track_col == 0
    assert st_jb.reserve_anneaux == alt_before - 1

    # #09 Anaconda capture puis libération à l'Enracinement
    st_an = GameState(GameConfig(**JEU_RC5, peuples=("M", "R", "H"), difficulty="NORMAL"))
    st_an.tiles["#09"].status = STATUS_ACTIF
    st_an.tiles["#09"].occupants = [1]
    st_an.hands[1] -= 1
    st_an.rayons[1].abatteuse.track_col = 3
    st_an.bag.remove(machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE))
    run_step4a_engagement(st_an, _ScriptedAgent())
    assert st_an.tiles["#09"].anaconda_captive_piece is not None
    assert st_an.clause_counters["anaconda_capture"] == 1
    enraciner_tuile(st_an, "#09")
    assert st_an.tiles["#09"].anaconda_captive_piece is None
    assert st_an.tiles["#09"].status == STATUS_EN_REPOUSSE
    assert st_an.clause_counters["anaconda_liberation_enracinement"] == 1
    assert audit_invariants(st_an) == []
