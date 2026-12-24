"""Tests dédiés pré-v1.0 (v1.0-rc5) : Veillée, Sommeil du Patron, Tapir, automatismes BGA & symétrie."""

from __future__ import annotations

from dataclasses import replace as dataclass_replace

from bots.agents import (
    AttentiveCoreAgent,
    UniformRandomAgent,
    compute_wave2_confirm_assignments,
)
from bots.panel import make_agent
from engine.assises import (
    ALL_394_ORIENTED_CIRCLES,
    PEUPLE_HUMAINS,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
)
from engine.core import (
    Action,
    _advance_stepper,
    _auto_enraciner_end_of_tour7,
    _build_obs_after_own_act1,
    list_accalmie_actions,
    list_legal_wave_actions,
    play_game,
    reconstruct_open_state,
    run_step2_pose_et_revelation,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_menage_ou_decompte,
)
from engine.regles import (
    check_triomphe_outcome,
    compute_final_scoring,
)
from engine.rng import (
    MACHINE_ABATTEUSE,
    GameScenario,
    machine_piece,
)
from engine.state import (
    JEU_RC5,  # ces tests portent sur le jeu v1.0-rc5, d'avant la Clairière
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    ConcertationCursor,
    GameConfig,
    GameState,
    PlayerObservation,
    audit_invariants,
)


class _ScriptedAgent(UniformRandomAgent):
    def __init__(
        self,
        *,
        wave_fn=None,
        lock_fn=None,
        option_fn=None,
        accalmie_fn=None,
        seed: int = 0,
    ) -> None:
        super().__init__(bot_seed=seed)
        self._wave_fn = wave_fn
        self._lock_fn = lock_fn
        self._option_fn = option_fn
        self._accalmie_fn = accalmie_fn

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if self._wave_fn is not None:
            return self._wave_fn(obs, legal_actions, wave)
        return ("PASSER",)

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        if self._lock_fn is not None:
            return bool(self._lock_fn(obs, chosen_action))
        return False

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str | None,
        options: tuple[Action, ...],
    ) -> Action:
        if self._option_fn is not None:
            return self._option_fn(obs, context, tile_id, options)
        return options[0]

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if self._accalmie_fn is not None:
            return self._accalmie_fn(obs, legal_actions)
        return ("PASSER",)


def test_rc5_veillee_cartouche_unique_et_invariants() -> None:
    # Cercle 3J : M(0), R(1), H(2).
    # Tuiles actives : #01 (R->M), #02 (M->R), #07 (M->H), #09 (R->H), #21 (H->M Rêve), #22 (H->R Rêve).
    st = GameState(GameConfig(**JEU_RC5, peuples=("M", "R", "H"), difficulty="NORMAL"))
    st.tour = 3
    st.tiles["#02"].status = STATUS_EN_REPOUSSE  # Gardien M(0)->R(1)
    st.tiles["#09"].status = STATUS_EN_REPOUSSE  # Gardien R(1)->H(2) (hors frontière de M)
    st.tiles["#21"].status = STATUS_EN_REPOUSSE  # Rêve (jamais de Veilleur)
    st.tiles["#01"].status = STATUS_A_CONSTRUIRE
    st.tiles["#07"].status = STATUS_A_CONSTRUIRE

    assert st.tile_free_places("#02") == 1
    assert st.tile_free_places("#09") == 1
    assert st.tile_free_places("#21") == 0

    # Vérifier aussi qu'un Nid (#16) en Repousse offre 1 place puis 0 une fois épuisé
    st_nid = GameState(GameConfig(**JEU_RC5, peuples=("M", "R", "I"), difficulty="NORMAL"))
    st_nid.tiles["#16"].status = STATUS_EN_REPOUSSE
    assert st_nid.tile_free_places("#16") == 1
    st_nid.tiles["#16"].repousse_epuisee = True
    assert st_nid.tile_free_places("#16") == 0

    # Vague 1 : accessible uniquement sur la frontière du siège (M -> #02, pas #09)
    st.wave = 1
    pm = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st.seat_draws[0].drawn_piece = pm
    st.seat_draws[0].dice = (1,)
    st.bag.remove(pm)
    st.tambour_en_reserve = True
    leg_v1_m = list_legal_wave_actions(st, 0, wave=1)
    assert ("TUILE", "#02", False) in leg_v1_m
    assert ("TUILE", "#02", True) not in leg_v1_m  # Tambour interdit en Repousse
    assert ("TUILE", "#09", False) not in leg_v1_m  # Hors frontière de M
    assert ("TUILE", "#21", False) not in leg_v1_m  # Rêve interdit

    # Vague 2 : accessible globalement (M peut poser sur #09)
    st.wave = 2
    leg_v2_m = list_legal_wave_actions(st, 0, wave=2)
    assert ("TUILE", "#09", False) in leg_v2_m
    assert ("TUILE", "#09", True) not in leg_v2_m
    assert ("TUILE", "#21", False) not in leg_v2_m

    # Collision sur #02 en Vague 1 : Gouverneur (0=M) prioritaire sur Voisin (1=R)
    st.wave = 1
    pr = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    st.seat_draws[1].drawn_piece = pr
    st.seat_draws[1].dice = (1,)
    st.bag.remove(pr)
    ph = machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE)
    st.seat_draws[2].drawn_piece = ph
    st.seat_draws[2].dice = (1,)
    st.bag.remove(ph)

    def _wave_pick(obs: PlayerObservation, legal: tuple[Action, ...], wave: int) -> Action:
        if wave == 1 and obs.observer_seat in (0, 1):
            return ("TUILE", "#02", False)
        return legal[0]

    run_step2_pose_et_revelation(st, _ScriptedAgent(wave_fn=_wave_pick))
    assert st.tiles["#02"].occupants == [0]  # M Gouverneur l'emporte sur R
    assert st.tiles["#02"].repousse_epuisee is False
    assert audit_invariants(st) == []

    # Reconstruction d'état ouvert conserve repousse_epuisee
    obs0 = st.make_observation(0)
    rec = reconstruct_open_state(obs0)
    assert rec.tiles["#02"].repousse_epuisee is False

    # Inéligibilité totale en 5.A Accalmie pour un Veilleur sur EN_REPOUSSE
    st.etape = "5A_ACCALMIE"
    st.paravents_ouverts = True
    leg_5a = list_accalmie_actions(st, 0)
    assert not any(a[0] == "ENRACINER" and a[1] == "#02" for a in leg_5a)
    assert not any(a[0] == "PIEGER" and a[1] == "#02" for a in leg_5a)

    # Pas encore de Triomphe Éveil (1 seul joueur veilleur <= 3 // 2)
    assert check_triomphe_outcome(st) is None

    # Avec 2 joueurs veilleurs distincts (M sur #02 et R sur #09) et 0 percée -> OUTCOME_TRIOMPHE_EVEIL
    st.tiles["#09"].occupants = [1]
    st.hands[1] -= 1
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_EVEIL
    # Égalité stricte (2 veilleurs vs 2 percées) ne déclenche pas l'Éveil
    st.rayons[0].jetons_percee.append(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st.rayons[1].jetons_percee.append(machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE))
    assert check_triomphe_outcome(st) is None
    st.rayons[0].jetons_percee.clear()
    st.rayons[1].jetons_percee.clear()

    # Ménage : retour en main des Veilleurs, repousse_epuisee = True, compteur incrémenté, symboles conservés
    syms_before = compute_final_scoring(st).symboles
    run_step5b_menage_ou_decompte(st)
    assert st.tiles["#02"].occupants == []
    assert st.tiles["#09"].occupants == []
    assert st.tiles["#02"].repousse_epuisee is True
    assert st.tiles["#09"].repousse_epuisee is True
    assert st.hands[0] == 2
    assert st.hands[1] == 2
    assert st.metrics.exhausted_sanctuaries == 2
    assert st.tile_free_places("#02") == 0
    assert compute_final_scoring(st).symboles == syms_before
    assert audit_invariants(st) == []

    # Invariants : rejette occupant sur tuile épuisée, > 1 occupant ou Tambour sur EN_REPOUSSE
    st_bad1 = st.clone()
    st_bad1.tiles["#02"].occupants = [0]
    assert audit_invariants(st_bad1)

    st_bad2 = st.clone()
    st_bad2.tiles["#02"].repousse_epuisee = False
    st_bad2.tiles["#02"].occupants = [0, 1]
    assert audit_invariants(st_bad2)

    st_bad3 = st.clone()
    st_bad3.tiles["#02"].repousse_epuisee = False
    st_bad3.tiles["#02"].tambour = True
    assert audit_invariants(st_bad3)


def test_rc5_repli_confirmation_vague2_sans_epuiser_tuile() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", wave2_confirm_pass=True))
    st.tour = 4
    st.wave = 2
    st.col_sombre = [True, True, True, False, False, False]
    st.tiles["#01"].status = STATUS_EN_REPOUSSE
    st.tiles["#03"].status = STATUS_EN_REPOUSSE
    pm = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st.seat_draws[0].drawn_piece = pm
    st.seat_draws[0].dice = (1,)
    st.bag.remove(pm)
    pr = machine_piece(PEUPLE_REPTILES, MACHINE_ABATTEUSE)
    st.seat_draws[1].drawn_piece = pr
    st.seat_draws[1].dice = (1,)
    st.bag.remove(pr)
    po = machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE)
    st.seat_draws[2].drawn_piece = po
    st.seat_draws[2].dice = (1, 2)
    st.seat_draws[2].kept_die = 1
    st.seat_draws[2].discarded_die = 2
    st.bag.remove(po)

    # choose_wave2_lock retourne False sur STATUS_EN_REPOUSSE
    bot = AttentiveCoreAgent(bot_seed=1)
    assert (
        bot.choose_wave2_lock(
            st.make_observation(0),
            ("TUILE", "#01", False),
            list_legal_wave_actions(st, 0, wave=2),
        )
        is False
    )

    # Vérifier le repli en passe 2 quand un seul joueur tente la Veillée (quorum 2 non atteint)
    obs_tent = dataclass_replace(
        st.make_observation(0),
        tentative_wave2=((0, ("TUILE", "#01", False)),),
        wave2_locked_seats=(),
    )
    assigned = compute_wave2_confirm_assignments(obs_tent)
    assert assigned.get(0) is None

    # Simuler la vraie résolution Vague 2 avec un seul joueur qui pose sur #01 en passe 1 puis replie en passe 2
    st.wave = 1

    def _wave_repli(obs: PlayerObservation, legal: tuple[Action, ...], wave: int) -> Action:
        if wave == 2 and obs.observer_seat == 0:
            if not obs.tentative_wave2:
                return ("TUILE", "#01", False)
            return ("FORET", 0, 1, False)
        return legal[0]

    run_step2_pose_et_revelation(
        st,
        _ScriptedAgent(wave_fn=_wave_repli, lock_fn=lambda _o, _a: False),
    )
    assert st.tiles["#01"].occupants == []
    assert st.tiles["#01"].repousse_epuisee is False
    assert audit_invariants(st) == []


def test_rc5_exclusion_mini_tuile_tapir_sur_en_repousse() -> None:
    # Sur ("M", "H", "O"), les tuiles actives sur la frontière de M(0) sont #07, #21, #03, #04.
    st = GameState(
        GameConfig(peuples=("M", "H", "O"), difficulty="NORMAL", build_wave2_only=False)
    )
    st.tour = 3
    st.tiles["#07"].status = STATUS_ACTIF
    st.tiles["#07"].lent_mini_to_seat = 0
    st.tiles["#07"].lent_mini_in_hand = True
    st.tiles["#03"].status = STATUS_EN_REPOUSSE
    st.tiles["#04"].status = STATUS_A_CONSTRUIRE

    # 1) Avec un vrai pion en main : _build_obs_after_own_act1 exclut EN_REPOUSSE de legal_extra
    leg_w1 = list_legal_wave_actions(st, 0, wave=1)
    assert ("TUILE", "#03", False) in leg_w1
    _obs_after, leg_extra = _build_obs_after_own_act1(
        st.make_observation(0),
        ("FORET", 0, 1, False),
        leg_w1,
    )
    assert not any(a[0] == "TUILE" and a[1] == "#03" for a in leg_extra)
    assert ("TUILE", "#04", False) in leg_extra

    # 2) Avec 0 vrai pion en main : run_step2_pose_et_revelation exclut EN_REPOUSSE
    st_zero = st.clone()
    st_zero.hands[0] = 0
    st_zero.rayons[0].parcel(1).defenseurs = [0, 0]
    pm = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st_zero.seat_draws[0].drawn_piece = pm
    st_zero.seat_draws[0].dice = (1,)
    st_zero.bag.remove(pm)
    seen_legals: list[tuple[Action, ...]] = []

    def _capture_wave(obs: PlayerObservation, legal: tuple[Action, ...], wave: int) -> Action:
        if wave == 1 and obs.observer_seat == 0:
            seen_legals.append(legal)
        return legal[0]

    run_step2_pose_et_revelation(st_zero, _ScriptedAgent(wave_fn=_capture_wave))
    assert seen_legals
    assert not any(a[0] == "TUILE" and a[1] == "#03" for a in seen_legals[0])
    assert audit_invariants(st_zero) == []

    # 3) audit_invariants rejette une Mini-Tuile posée sur une tuile EN_REPOUSSE
    st_bad = st.clone()
    st_bad.tiles["#07"].lent_mini_in_hand = False
    st_bad.tiles["#07"].lent_mini_loc = ("TUILE", "#03")
    st_bad.tiles["#03"].occupants = [0]
    assert audit_invariants(st_bad)


def test_rc5_sommeil_du_patron_et_double_triomphe() -> None:
    # Sur ("H", "E", "M"), les Gardiens actifs sont #07 et #08.
    st = GameState(GameConfig(peuples=("H", "E", "M"), difficulty="NORMAL"))
    st.tour = 4
    st.col_sombre = [True, True, True, False, False, False]
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 4  # Colonne claire

    # Sans Patron sorti -> pas de Sommeil
    st.patron_ray = None
    assert check_triomphe_outcome(st) is None

    # Patron sorti sur rayon 0 + 1 Rêve sur colonne claire + 0 percée -> SOMMEIL
    st.patron_ray = 0
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_SOMMEIL

    # Rêve sur colonne sombre -> ne compte pas
    st.tiles["#21"].reve_col = 3
    assert check_triomphe_outcome(st) is None

    # Rêve en Repousse -> compte même si toutes les colonnes 1..5 sont sombres (tant que col 6 claire)
    st.tiles["#21"].status = STATUS_EN_REPOUSSE
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_SOMMEIL

    # Égalité stricte (1 Rêve vs 1 percée) -> ne déclenche pas
    st.rayons[1].jetons_percee.append(machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE))
    assert check_triomphe_outcome(st) is None

    # Patron percé en 4.B -> retourne dans le sac -> bloque Sommeil
    st_b = GameState(GameConfig(peuples=("H", "E", "M"), difficulty="NORMAL"))
    st_b.tour = 4
    st_b.col_sombre = [True, True, True, False, False, False]
    st_b.tiles["#21"].status = STATUS_EN_REPOUSSE
    st_b.patron_ray = 0
    st_b.rayons[0].abatteuse.track_col = 5
    ph = machine_piece(PEUPLE_HUMAINS, MACHINE_ABATTEUSE)
    st_b.bag.remove(ph)
    run_step4b_assaut(st_b)
    assert st_b.patron_ray is None
    assert check_triomphe_outcome(st_b) is None

    # Double Triomphe : Éveil (#07 et #08) + Sommeil (#21)
    st.rayons[1].jetons_percee.clear()
    st.tiles["#07"].status = STATUS_EN_REPOUSSE
    st.tiles["#07"].occupants = [0]
    st.hands[0] -= 1
    st.tiles["#08"].status = STATUS_EN_REPOUSSE
    st.tiles["#08"].occupants = [1]
    st.hands[1] -= 1
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_DOUBLE


def test_rc5_auto_order_same_player_zero_clic_bga() -> None:
    # 1) 4A4_LOOP : Nid #16 résolu avant #17 sans émettre STEP4A4_NID_ORDER (0 pause BGA)
    st_nid = GameState(
        GameConfig(
            peuples=("R", "I", "M"),
            difficulty="NORMAL",
            auto_order_same_player=True,
        )
    )
    st_nid.tiles["#17"].status = STATUS_ACTIF
    st_nid.tiles["#17"].nid_pos = (1, 1)
    st_nid.rayons[1].parcel(1).nid_id = "#17"
    st_nid.tiles["#16"].status = STATUS_ACTIF
    st_nid.tiles["#16"].nid_pos = (2, 1)
    st_nid.rayons[2].parcel(1).nid_id = "#16"
    st_nid.concertation_cursor = ConcertationCursor(phase="4A4_LOOP", idx=0)
    dec = _advance_stepper(st_nid, stop_at_4a_sub="4B", auto_run_4b=False)
    assert dec is None or (
        dec.callback_kind != "ORDER" and dec.context != "STEP4A4_NID_ORDER"
    )

    # 2) 4A2_HUM_LOOP : sur ("H", "R", "O"), H gouverne #22 et #23 -> ordre croissant sans STEP4A2_REVE_ORDER
    st_hum = GameState(
        GameConfig(
            peuples=("H", "R", "O"),
            difficulty="NORMAL",
            auto_order_same_player=True,
        )
    )
    st_hum.tiles["#22"].status = STATUS_ACTIF
    st_hum.tiles["#22"].reve_col = 4
    st_hum.tiles["#22"].occupants = [0]
    st_hum.tiles["#23"].status = STATUS_ACTIF
    st_hum.tiles["#23"].reve_col = 5
    st_hum.tiles["#23"].occupants = [0]
    st_hum.hands[0] = 0
    st_hum.concertation_cursor = ConcertationCursor(phase="4A2_HUM_LOOP", idx=0)
    dec_h = _advance_stepper(st_hum, stop_at_4a_sub="4A3", auto_run_4b=False)
    assert dec_h is None or (
        dec_h.callback_kind != "ORDER" and dec_h.context != "STEP4A2_REVE_ORDER"
    )

    # 3) 3_GOV & 5B_BUILD_GOV : sur ("M", "R", "H"), M(0) gouverne #02 et #07 (2 places chacun)
    for phase_name, stop_sub in (("3_GOV", "4A"), ("5B_BUILD_GOV", "END")):
        st_b = GameState(
            GameConfig(
                peuples=("M", "R", "H"),
                difficulty="NORMAL",
                auto_order_same_player=True,
                build_end_of_turn=(phase_name == "5B_BUILD_GOV"),
            )
        )
        st_b.tiles["#02"].status = STATUS_A_CONSTRUIRE
        st_b.tiles["#02"].occupants = [0, 1]
        st_b.tiles["#07"].status = STATUS_A_CONSTRUIRE
        st_b.tiles["#07"].occupants = [0, 2]
        st_b.hands[0] -= 2
        st_b.hands[1] -= 1
        st_b.hands[2] -= 1
        st_b.concertation_cursor = ConcertationCursor(phase=phase_name, idx=0)
        dec_b = _advance_stepper(st_b, stop_at_4a_sub=stop_sub, auto_run_4b=False)
        assert dec_b is None or dec_b.callback_kind != "ORDER"
        assert st_b.tiles["#02"].status == STATUS_ACTIF
        assert st_b.tiles["#07"].status == STATUS_ACTIF

    # 4) 4A3_GOV : deux Gardiens volontaires du même Gouverneur M (#02 et #07) -> #02 auto-choisi sans ORDER
    st_g = GameState(
        GameConfig(
            peuples=("M", "R", "H"),
            difficulty="NORMAL",
            auto_order_same_player=True,
        )
    )
    st_g.tiles["#02"].status = STATUS_ACTIF
    st_g.tiles["#02"].occupants = [0]
    st_g.tiles["#07"].status = STATUS_ACTIF
    st_g.tiles["#07"].occupants = [0]
    st_g.hands[0] = 0
    st_g.concertation_cursor = ConcertationCursor(phase="4A3_GOV", idx=0)
    dec_g = _advance_stepper(st_g, stop_at_4a_sub="4A4", auto_run_4b=False)
    assert dec_g is None or dec_g.callback_kind != "ORDER"
    assert st_g.tiles["#02"].in_bag is True


def test_rc5_auto_enraciner_fin_tour7_zero_pause_bga() -> None:
    # Sur ("M", "H", "O"), #03 est un Gardien gouverné par M(0).
    st = GameState(GameConfig(**JEU_RC5, peuples=("M", "H", "O"), difficulty="NORMAL"))
    st.tour = 7
    st.col_sombre = [True] * 6
    st.tiles["#03"].status = STATUS_ACTIF
    st.tiles["#07"].status = STATUS_ACTIF
    st.tiles["#07"].lent_mini_to_seat = 0
    st.tiles["#07"].lent_mini_in_hand = False
    st.tiles["#07"].lent_mini_loc = ("FORET", 0, 1)
    # Mettre uniquement la Mini-Tuile sur (0,1) et un vrai Défenseur sur (0,2)
    st.rayons[0].parcel(1).defenseurs = [0]
    st.rayons[0].parcel(2).defenseurs = [0]
    st.hands[0] -= 1
    # Ajouter une souche pour rendre l'enracinement utile
    st.rayons[0].parcel(1).arbres_debout = 0
    st.rayons[0].parcel(1).souches = 1

    # 1) Appel direct : 0 pause BGA ajoutée
    st_direct = st.clone()
    _auto_enraciner_end_of_tour7(st_direct)
    assert st_direct.tiles["#03"].status == STATUS_EN_REPOUSSE
    assert st_direct.rayons[0].parcel(2).defenseurs == []
    assert st_direct.rayons[0].parcel(1).defenseurs == [0]  # Mini-Tuile intouchée
    assert st_direct.metrics.bga_pauses == 0
    assert audit_invariants(st_direct) == []

    # 2) Via run_step5a_accalmie avec agent qui passe : 1 seule pause (celle de 5.A), 0 pause supplémentaire
    run_step5a_accalmie(st, _ScriptedAgent())
    assert st.tiles["#03"].status == STATUS_EN_REPOUSSE
    assert st.rayons[0].parcel(2).defenseurs == []
    assert st.rayons[0].parcel(1).defenseurs == [0]
    assert st.metrics.bga_pauses == 1
    assert audit_invariants(st) == []


def test_rc5_symetrie_chirale_et_rotative_stricte() -> None:
    by_cid: dict[int, list[object]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc)

    o_dir, o_mir = by_cid[1][0], by_cid[1][1]
    p_dir = o_dir.peuples  # type: ignore[attr-defined]
    p_mir = o_mir.peuples  # type: ignore[attr-defined]
    p_rot = p_dir[1:] + p_dir[:1]
    sc = GameScenario.generate(95001)

    for label in ("B3_ATTENTIF", "B4_EXPERT", "STYLE_SPRINTEUR"):
        results = []
        for p_tup in (p_dir, p_mir, p_rot):
            st = GameState(
                GameConfig(peuples=p_tup, difficulty="NORMAL", disable_triomphe=False)
            )
            ag = make_agent(label, bot_seed=42)
            results.append(play_game(st, sc, ag, check_invariants=True))
        assert results[0] == results[1] == results[2], (label, results)
