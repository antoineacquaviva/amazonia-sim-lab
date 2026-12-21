"""Tests unitaires déterministes des arbitrages consolidés Étape 4 (Dossiers 1 à 4 + Correctifs 3-0)."""

from __future__ import annotations

import itertools
from typing import Any

from bots import make_agent
from campaigns.metrics_s3 import run_counterfactual_credit_probe
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    MACHINE_ABATTEUSE,
    OUTCOME_TRIOMPHE_SOMMEIL,
    PEUPLE_HUMAINS,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    Action,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    audit_invariants,
    check_triomphe_outcome,
    compute_final_scoring,
    enraciner_tuile,
    list_accalmie_actions,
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
from engine.core import apply_accalmie_action
from engine.rng import JAGUAR_BAG_PIECE


class _SimpleAgent:
    """Agent scripté minimal pour les tests déterministes Étape 4."""

    def __init__(
        self,
        *,
        wave_fn: Any = None,
        lock_fn: Any = None,
        option_fn: Any = None,
        accalmie_fn: Any = None,
        order_fn: Any = None,
    ) -> None:
        self._wave_fn = wave_fn
        self._lock_fn = lock_fn
        self._option_fn = option_fn
        self._accalmie_fn = accalmie_fn
        self._order_fn = order_fn

    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        if self._wave_fn is not None:
            return self._wave_fn(obs, legal_actions, wave)
        return legal_actions[0]

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        if self._lock_fn is not None:
            return bool(self._lock_fn(obs, chosen_action, legal_actions))
        return True

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: Any, dice: tuple[int, int]
    ) -> int:
        return 0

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
# Correctif 3-0.1 — Pose muette sur les 5 Nids A_CONSTRUIRE
# =====================================================================


def test_3_0_1_pose_et_construction_nid_a_construire() -> None:
    # Sur (M, I, R), #16 (M-I) est un Nid A_CONSTRUIRE sur la frontière de M(0) et I(1)
    st = GameState(GameConfig(peuples=("M", "I", "R"), difficulty="NORMAL"))
    assert st.tiles["#16"].status == STATUS_A_CONSTRUIRE
    assert st.tile_free_places("#16") == 2

    leg_w1 = list_legal_wave_actions(st, 0, wave=1)
    assert ("TUILE", "#16", False) not in leg_w1
    assert ("TUILE", "#16", False) in list_legal_wave_actions(st, 0, wave=2)
    assert ("TUILE", "#16", False) in list_legal_wave_actions(st, 1, wave=2)
    resolve_wave_simultaneous(
        st, {0: ("TUILE", "#16", False), 1: ("TUILE", "#16", False)}, wave=2
    )
    assert sorted(st.tiles["#16"].occupants) == [0, 1]
    assert st.tile_free_places("#16") == 0
    assert audit_invariants(st) == []

    # Vérifier qu'audit_invariants rejette le Tambour sur un Nid
    st_bad = st.clone()
    st_bad.tiles["#16"].tambour = True
    st_bad.tambour_en_reserve = False
    assert any("Tambour interdit sur Nid" in e for e in audit_invariants(st_bad))

    # Sous le Cœur Duo, l'Étape 3 ne construit pas encore ; construction en fin de tour
    run_step3_constructions(st, _SimpleAgent())
    assert st.tiles["#16"].status == STATUS_A_CONSTRUIRE
    run_step5b_end_of_turn_constructions(st, _SimpleAgent())
    assert st.tiles["#16"].status == STATUS_ACTIF
    assert st.tiles["#16"].nid_pos is not None
    assert st.tile_free_places("#16") == 0
    assert audit_invariants(st) == []

    # Occupant interdit une fois le Nid ACTIF
    st_bad_occ = st.clone()
    st_bad_occ.tiles["#16"].occupants.append(0)
    st_bad_occ.hands[0] -= 1
    assert any("Occupants interdits sur Nid non à construire" in e for e in audit_invariants(st_bad_occ))


# =====================================================================
# Dossiers 1A & 1B (Correctif 3-0.2) — 2 difficultés & Coupe rase rang 5
# =====================================================================


def test_dossier_1ab_difficultes_piege_reptile_et_coupe_rase_rang_5() -> None:
    st_n = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    assert st_n.rayons[0].bulldozer.pos == 1
    assert st_n.rayons[0].abatteuse.pos == 2
    assert st_n.rayons[1].parcel(3).piege is True
    assert audit_invariants(st_n) == []

    st_d = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="DIFFICILE"))
    assert st_d.rayons[0].bulldozer.pos == 2
    assert st_d.rayons[0].abatteuse.pos == 3
    assert st_d.rayons[1].parcel(4).piege is True
    assert audit_invariants(st_d) == []

    # Parcelle 4 hors Patron avec parcelle 5 déjà vide -> Percée ORDINAIRE (souches créées par Abatteuse)
    st_p4 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_p4.palets_retires += st_p4.rayons[0].parcel(5).arbres_debout
    st_p4.rayons[0].parcel(5).arbres_debout = 0
    st_p4.rayons[0].parcel(5).souches = 0
    st_p4.rayons[0].abatteuse.pos = 4
    st_p4.rayons[0].abatteuse.track_col = 5  # SUR_PLACE -> avance 0
    st_p4.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    run_step4b_assaut(st_p4)
    p4 = st_p4.rayons[0].parcel(4)
    assert p4.arbres_debout == 0 and p4.souches == 3
    assert st_p4.clause_counters["coupe_rase_coeur"] == 0
    assert st_p4.clause_counters["coupe_rase_patron"] == 0
    assert audit_invariants(st_p4) == []

    # Coupe rase au rang 5 (Le Cœur) sans Patron
    st_p5 = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_p5.rayons[0].abatteuse.pos = 5
    st_p5.rayons[0].abatteuse.track_col = 5
    st_p5.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    run_step4b_assaut(st_p5)
    assert st_p5.rayons[0].parcel(5).arbres_debout == 0
    assert st_p5.rayons[0].parcel(5).souches == 0
    assert st_p5.clause_counters["coupe_rase_coeur"] == 1
    assert audit_invariants(st_p5) == []

    # Coupe rase hors rang 5 avec Le Patron
    from engine.rng import PATRON_PIECE

    st_pat = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_pat.patron_ray = 0
    st_pat.bag.remove(PATRON_PIECE)
    st_pat.rayons[0].abatteuse.pos = 3
    st_pat.rayons[0].abatteuse.track_col = 5
    st_pat.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    run_step4b_assaut(st_pat)
    assert st_pat.rayons[0].parcel(3).arbres_debout == 0
    assert st_pat.rayons[0].parcel(3).souches == 0
    assert st_pat.clause_counters["coupe_rase_patron"] == 1
    assert audit_invariants(st_pat) == []


# =====================================================================
# Dossier 2B — Vague 2 avec 1 passe simultanée de confirmation
# =====================================================================


def test_dossier_2b_vague2_confirmation_unique_et_anti_oscillation() -> None:
    # 1) Tous verrouillent en Choix définitif -> 0 passe de confirmation
    st_lock = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_lock.tour = 2
    st_lock.hands = [2, 2, 2]
    bga0 = st_lock.metrics.bga_pauses
    run_step2_pose_et_revelation(
        st_lock,
        _SimpleAgent(
            wave_fn=lambda obs, leg, wave: ("FORET", obs.observer_seat, 5, False),
            lock_fn=lambda _obs, _act, _leg: True,
        ),
    )
    assert st_lock.metrics.w2_revision_rounds == 0
    assert st_lock.metrics.w2_revised_moves == 0
    assert st_lock.metrics.bga_pauses == bga0 + 2  # V1 + V2 initiale uniquement

    # 2) Permutation invariance et 1 seule passe simultanée avec verrouillés + En réflexion
    base = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    base.tour = 2
    base.hands = [2, 2, 2]
    snapshots: list[Any] = []
    for perm in itertools.permutations((0, 1, 2)):
        st = base.clone()
        st.config = GameConfig(peuples=tuple(base.config.peuples[i] for i in perm), difficulty="NORMAL")
        # Invariance à l'ordre des sièges sur l'agent B3_ATTENTIF
        run_step2_pose_et_revelation(st, make_agent("B3_ATTENTIF", bot_seed=19))
        snapshots.append(
            (
                st.metrics.w2_revision_rounds,
                st.metrics.w2_revised_moves,
                st.metrics.bga_pauses,
                audit_invariants(st),
            )
        )
        assert st.metrics.w2_revision_rounds <= 1
        assert audit_invariants(st) == []
    assert all(s == snapshots[0] for s in snapshots)

    # 3) Anti-oscillation B3_ATTENTIF : deux ouvertures solo En réflexion -> ralliement sur l'ouvreur de rang minimal
    st_ao = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_ao.tour = 2
    st_ao.wave = 2
    st_ao.hands = [1, 1, 0]
    obs_0 = st_ao.make_observation(0)
    obs_1 = st_ao.make_observation(1)
    from dataclasses import replace as dc_replace

    tent = ((0, ("TUILE", "#01", False)), (1, ("TUILE", "#03", False)))
    obs_0_rev = dc_replace(obs_0, tentative_wave2=tent, wave2_locked_seats=())
    obs_1_rev = dc_replace(obs_1, tentative_wave2=tent, wave2_locked_seats=())
    ag = make_agent("B3_ATTENTIF", bot_seed=7)
    a0 = ag.choose_wave_action(obs_0_rev, list_legal_wave_actions(st_ao, 0, wave=2), wave=2)
    a1 = ag.choose_wave_action(obs_1_rev, list_legal_wave_actions(st_ao, 1, wave=2), wave=2)
    assert a0 == ("TUILE", "#01", False)
    assert a1 == ("TUILE", "#01", False)

    # 4) Symétrie chirale et rotationnelle stricte (0.000) sur B3_ATTENTIF et B4_EXPERT
    by_cid: dict[int, list[Any]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc)
    o_dir, o_mir = by_cid[1][0], by_cid[1][1]
    p_dir, p_mir = o_dir.peuples, o_mir.peuples
    p_rot = p_dir[1:] + p_dir[:1]
    sc = GameScenario.generate(771122)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        results = []
        for p_tup in (p_dir, p_mir, p_rot):
            st_sym = GameState(GameConfig(peuples=p_tup, difficulty="NORMAL", wave2_confirm_pass=True))
            ag_sym = make_agent(kind, bot_seed=11)
            if kind == "B3_ATTENTIF":
                results.append(play_game(st_sym, sc, ag_sym, check_invariants=True))
            else:
                run_step1_ecoute(st_sym, sc)
                run_step2_pose_et_revelation(st_sym, ag_sym)
                run_step3_constructions(st_sym, ag_sym)
                run_step4a_engagement(st_sym, ag_sym)
                run_step4b_assaut(st_sym)
                run_step5a_accalmie(st_sym, ag_sym)
                results.append(
                    (
                        compute_final_scoring(st_sym),
                        st_sym.metrics.w2_revision_rounds,
                        st_sym.metrics.w2_revised_moves,
                        st_sym.metrics.bga_pauses,
                    )
                )
        assert results[0] == results[1] == results[2], (kind, results)


# =====================================================================
# Dossiers 3A-3, 3B, 3C, 3D — Rêves, Verso +1, Famille+1, Chamane, L'Envol
# =====================================================================


def test_dossiers_3_reves_triomphe_chamane_et_envol() -> None:
    # 1) Rêve à 2 occupants : ignore machine hors frontière en col, Étouffe machine de sa frontière sur col..6, glisse de 2
    st_r2 = GameState(GameConfig(peuples=("M", "H", "O"), difficulty="NORMAL"))
    # #21 est sur frontière (M=0, H=1) ; O=2 est hors frontière
    st_r2.tiles["#21"].status = STATUS_ACTIF
    st_r2.tiles["#21"].reve_col = 4
    st_r2.tiles["#21"].occupants = [0, 1]
    st_r2.hands[0] -= 1
    st_r2.hands[1] -= 1
    st_r2.rayons[2].abatteuse.track_col = 4  # hors frontière -> ignorée !
    st_r2.rayons[1].abatteuse.track_col = 6  # sur frontière (H), dans col..6 -> ÉTOUFFÉE !
    st_r2.bag.remove(machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE))
    st_r2.bag.remove(machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE))
    run_step4b_assaut(st_r2)
    assert st_r2.rayons[1].abatteuse.track_col == 0
    assert st_r2.metrics.m_fate_etouffe_reve == 1
    assert st_r2.tiles["#21"].reve_col == 2  # Glissé 2 fois (4 -> 3 -> 2)
    assert st_r2.hands[0] == 2 and st_r2.hands[1] == 2
    assert audit_invariants(st_r2) == []

    # Rêve à 1 occupant : glisse d'1 case sans étouffer
    st_r1 = GameState(GameConfig(peuples=("M", "H", "O"), difficulty="NORMAL"))
    st_r1.tiles["#21"].status = STATUS_ACTIF
    st_r1.tiles["#21"].reve_col = 4
    st_r1.tiles["#21"].occupants = [0]
    st_r1.hands[0] -= 1
    st_r1.rayons[1].abatteuse.track_col = 5
    st_r1.bag.remove(machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE))
    run_step4b_assaut(st_r1)
    assert st_r1.metrics.m_fate_percee_ordinaire == 1  # Non étouffée, a combattu normalement
    assert st_r1.tiles["#21"].reve_col == 3  # Glissé 1 fois
    assert st_r1.metrics.m_fate_etouffe_reve == 0
    assert audit_invariants(st_r1) == []

    # 2) Seuil progressif Famille + 1 : 3 Rêves sur 4 à 2 Oniriques (H, E, M) -> TRIOMPHE_SOMMEIL au Tour 6
    st_tr = GameState(GameConfig(peuples=("H", "E", "M"), difficulty="NORMAL"))
    st_tr.tour = 6
    st_tr.col_sombre = [True, True, True, True, True, False]
    for tid in ("#21", "#24", "#26"):
        st_tr.tiles[tid].status = STATUS_EN_REPOUSSE
    assert check_triomphe_outcome(st_tr) == OUTCOME_TRIOMPHE_SOMMEIL

    # Interdiction de tout Triomphe au Tour 7 (all(col_sombre))
    st_tr.tour = 7
    st_tr.col_sombre = [True] * 6
    assert check_triomphe_outcome(st_tr) is None

    # 3) #24 Le Chamane : ne glisse que l'autre Rêve actif le plus à droite
    st_ch = GameState(GameConfig(peuples=("H", "E", "M"), difficulty="NORMAL"))
    st_ch.tiles["#24"].status = STATUS_ACTIF
    st_ch.tiles["#24"].reve_col = 5
    st_ch.tiles["#24"].tambour = True
    st_ch.tambour_en_reserve = False
    st_ch.tiles["#21"].status = STATUS_ACTIF
    st_ch.tiles["#21"].reve_col = 2
    st_ch.tiles["#26"].status = STATUS_ACTIF
    st_ch.tiles["#26"].reve_col = 4
    run_step4a_engagement(st_ch, _SimpleAgent())
    assert st_ch.tiles["#21"].reve_col == 2  # Inchangé
    assert st_ch.tiles["#26"].reve_col == 3  # Seul le plus à droite a glissé

    # 4) Sonde oiseaux_envol_probe : NONE / PARCELLES / INTEGRAL
    st_ev_n = GameState(GameConfig(peuples=("M", "O", "R"), difficulty="NORMAL", oiseaux_envol_probe="NONE"))
    st_ev_p = GameState(GameConfig(peuples=("M", "O", "R"), difficulty="NORMAL", oiseaux_envol_probe="PARCELLES"))
    st_ev_i = GameState(GameConfig(peuples=("M", "O", "R"), difficulty="NORMAL", oiseaux_envol_probe="INTEGRAL", build_wave2_only=False))
    # #01 est sur frontière M-R (non adjacente à O=1), éligible à la construction (A_CONSTRUIRE)
    leg_n = list_legal_wave_actions(st_ev_n, 1, wave=1)
    leg_p = list_legal_wave_actions(st_ev_p, 1, wave=1)
    leg_i = list_legal_wave_actions(st_ev_i, 1, wave=1)
    assert all(a[1] == 1 for a in leg_n if a[0] == "FORET")
    assert {a[1] for a in leg_p if a[0] == "FORET"} == {0, 1, 2}
    assert ("TUILE", "#01", False) not in leg_p
    assert ("TUILE", "#01", False) in leg_i


# =====================================================================
# Dossiers 4B, 4C & Correctif 3-0.3 — #02 Jaguar, #29 Aïeule, #07 Tapir
# =====================================================================


def test_dossiers_4bc_jaguar_aieule_et_cycle_complet_tapir() -> None:
    # 1) #02 Le Jaguar : étouffe une machine sur un rayon NON voisin du piocheur
    st_j = GameState(GameConfig(peuples=("M", "R", "O", "H", "E"), difficulty="NORMAL"))
    st_j.tiles["#02"].status = STATUS_ACTIF
    st_j.tiles["#02"].in_bag = True
    st_j.tiles["#02"].drawn_by_seat = 0
    st_j.seat_draws[0].drawn_piece = JAGUAR_BAG_PIECE
    st_j.rayons[3].abatteuse.track_col = 4  # H(3) non voisin de M(0)
    st_j.bag.remove(machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE))
    run_step4a_engagement(st_j, _SimpleAgent())
    assert st_j.rayons[3].abatteuse.track_col == 0
    assert st_j.tiles["#02"].in_bag is False
    assert audit_invariants(st_j) == []

    # 2) #29 L'Aïeule d'Écorce : +2 fixe (ACTIF ou EN_REPOUSSE), +0 bonus si neutralisée
    for status in (STATUS_ACTIF, STATUS_EN_REPOUSSE):
        st_a = GameState(GameConfig(peuples=("H", "E", "I"), difficulty="NORMAL"))
        st_a.tour = 7
        st_a.col_sombre = [True] * 6
        st_a.tiles["#29"].status = status
        exp = (1 if status == STATUS_EN_REPOUSSE else 0) + 2
        assert compute_final_scoring(st_a).symboles == exp

        st_an = GameState(
            GameConfig(peuples=("H", "E", "I"), difficulty="NORMAL", neutralized_tiles=frozenset({"#29"}))
        )
        st_an.tour = 7
        st_an.col_sombre = [True] * 6
        st_an.tiles["#29"].status = status
        assert compute_final_scoring(st_an).symboles == (1 if status == STATUS_EN_REPOUSSE else 0)

    # 3) Cycle complet 2 tours de #07 Le Tapir (frontière M-H)
    st_t = GameState(GameConfig(peuples=("M", "H", "R"), difficulty="NORMAL"))
    st_t.tour = 1
    st_t.tiles["#07"].status = STATUS_ACTIF
    st_t.tiles["#07"].occupants = [2, 0]  # M(0) Gouverneur bat R(2) -> M reste en veille, R rentre en main
    st_t.hands[0] -= 1
    st_t.hands[2] -= 1
    p_before = st_t.metrics.bga_pauses
    run_step4a_engagement(st_t, _SimpleAgent())
    assert st_t.metrics.bga_pauses == p_before  # 0 clic BGA !
    assert st_t.tiles["#07"].vigil_pawn is True
    assert st_t.tiles["#07"].occupants == [0]
    assert st_t.hands[2] == 2
    assert audit_invariants(st_t) == []

    # Enraciner #07 reste autorisé pendant vigil_pawn
    assert any(a[0] == "ENRACINER" and a[1] == "#07" for a in list_accalmie_actions(st_t, 0))

    # Ménage 5.B : propriétaire récupère son vrai Défenseur + la Mini-Tuile en main
    res_5b = run_step5b_menage_ou_decompte(st_t)
    assert res_5b is None
    assert st_t.tour == 2
    assert st_t.hands[0] == 2
    assert st_t.tiles["#07"].vigil_pawn is False
    assert st_t.tiles["#07"].lent_mini_to_seat == 0
    assert st_t.tiles["#07"].lent_mini_in_hand is True
    assert st_t.tiles["#07"].lent_mini_loc is None
    assert audit_invariants(st_t) == []

    # ENRACINER #07 est interdit tant que la Mini-Tuile est absente
    assert all(
        not (a[0] == "ENRACINER" and a[1] == "#07")
        for a in list_accalmie_actions(st_t, 0)
    )

    # Tour 2 Vague 1 : pose des 2 pions (vrai + Mini-Tuile) dans la même fenêtre simultanée (1 pause BGA)
    st_t.infiltre_in_bag = [False, False, False]
    w1_calls: list[tuple[bool, bool]] = []

    def _tapir_w1(obs: PlayerObservation, leg: tuple[Action, ...], wave: int) -> Action:
        if wave == 1 and obs.observer_seat == 0:
            w1_calls.append((obs.own_wave1_playable, obs.own_extra_wave1_pawn))
            if obs.own_wave1_playable:
                return ("FORET", 0, 2, False)
            return ("FORET", 0, 4, False)
        return ("FORET", obs.observer_seat, 5, False)

    bga_w1 = st_t.metrics.bga_pauses
    run_step2_pose_et_revelation(st_t, _SimpleAgent(wave_fn=_tapir_w1))
    assert w1_calls == [(True, True), (False, True)]
    assert st_t.metrics.bga_pauses >= bga_w1 + 1
    assert st_t.tiles["#07"].lent_mini_in_hand is False
    assert st_t.tiles["#07"].lent_mini_loc == ("FORET", 0, 4)
    assert audit_invariants(st_t) == []

    # INFILTRER interdit sur la Mini-Tuile seule en (0, 4)
    leg_acc = list_accalmie_actions(st_t, 0)
    assert all(not (a[0] == "INFILTRER" and a[1] == 0 and a[2] == 4) for a in leg_acc)

    # Ménage 5.B du Tour 2 : la Mini-Tuile revient Active sur sa frontière
    run_step5b_menage_ou_decompte(st_t)
    assert st_t.tiles["#07"].lent_mini_to_seat is None
    assert st_t.tiles["#07"].lent_mini_in_hand is False
    assert st_t.tiles["#07"].lent_mini_loc is None
    assert audit_invariants(st_t) == []

    # Test retour immédiat via Accalmie (TENDRE_PIEGE) et Parade #03 L'Atèle conservant le vrai pion
    st_at = GameState(GameConfig(peuples=("M", "O", "H"), difficulty="NORMAL"))
    st_at.tiles["#07"].status = STATUS_ACTIF
    st_at.tiles["#07"].lent_mini_to_seat = 0
    st_at.tiles["#07"].lent_mini_in_hand = False
    st_at.tiles["#07"].lent_mini_loc = ("FORET", 0, 2)
    st_at.tiles["#03"].status = STATUS_ACTIF
    st_at.rayons[0].parcel(2).defenseurs = [0, 0]  # 1 vrai pion + 1 Mini-Tuile
    st_at.hands[0] = 1
    st_at.rayons[0].abatteuse.pos = 2
    st_at.rayons[0].abatteuse.track_col = 5  # SUR_PLACE -> seuil 2 paré par les 2 pions
    st_at.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    assert audit_invariants(st_at) == []
    run_step4b_assaut(st_at)
    # #03 L'Atèle conserve le VRAI pion en (0, 2) et fait revenir la Mini-Tuile Active sur sa frontière
    assert st_at.rayons[0].parcel(2).defenseurs == [0]
    assert st_at.tiles["#07"].lent_mini_to_seat is None
    assert st_at.tiles["#07"].lent_mini_loc is None
    assert st_at.hands[0] == 1
    assert audit_invariants(st_at) == []

    # Test enraciner_tuile sur #07 impossible pendant lent_mini_to_seat, et retour via construction / transfert #28
    st_tr28 = GameState(GameConfig(peuples=("M", "H", "O", "E"), difficulty="NORMAL"))
    st_tr28.tiles["#07"].status = STATUS_ACTIF
    st_tr28.tiles["#07"].lent_mini_to_seat = 0
    st_tr28.tiles["#07"].lent_mini_in_hand = False
    st_tr28.tiles["#07"].lent_mini_loc = ("TUILE", "#28")
    st_tr28.tiles["#28"].status = STATUS_A_CONSTRUIRE
    st_tr28.tiles["#28"].occupants = [0, 1]
    st_tr28.hands = [2, 1, 2, 2]
    assert audit_invariants(st_tr28) == []
    run_step5b_end_of_turn_constructions(st_tr28, _SimpleAgent())
    assert st_tr28.tiles["#28"].status == STATUS_ACTIF
    assert st_tr28.tiles["#07"].lent_mini_to_seat is None
    assert st_tr28.tiles["#07"].lent_mini_loc is None
    assert audit_invariants(st_tr28) == []

    # Vérifier le retour immédiat via TENDRE_PIEGE en Accalmie (sur vrai pion en (0, 2), si Mini-Tuile est seule non autorisée)
    st_ac = GameState(GameConfig(peuples=("M", "R", "H"), difficulty="NORMAL"))
    st_ac.tiles["#07"].status = STATUS_ACTIF
    st_ac.tiles["#07"].lent_mini_to_seat = 0
    st_ac.tiles["#07"].lent_mini_in_hand = False
    st_ac.tiles["#07"].lent_mini_loc = ("FORET", 0, 2)
    st_ac.rayons[0].parcel(2).defenseurs = [0]
    st_ac.hands[0] = 2
    assert audit_invariants(st_ac) == []
    apply_accalmie_action(st_ac, 0, ("TENDRE_PIEGE", 0, 2, "RESERVE", 0, 4))
    assert st_ac.tiles["#07"].lent_mini_to_seat is None
    assert st_ac.tiles["#07"].lent_mini_loc is None
    assert st_ac.hands[0] == 2
    assert audit_invariants(st_ac) == []

    # Vérifier enraciner_tuile sur #07 après retour de la Mini-Tuile
    enraciner_tuile(st_ac, "#07")
    assert st_ac.tiles["#07"].status == STATUS_EN_REPOUSSE
    assert audit_invariants(st_ac) == []

    # 4) Correctif 3-0.3 : run_counterfactual_credit_probe parcourt les Tours 1 à 7
    probe = run_counterfactual_credit_probe(
        [ALL_197_CIRCLES[0]],
        difficulties=("NORMAL", "DIFFICILE"),
        agent_kind="B3_ATTENTIF",
        max_events_per_family=4,
    )
    assert sum(v["n_events"] for v in probe.values()) >= 2
