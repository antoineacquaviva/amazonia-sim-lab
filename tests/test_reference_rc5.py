"""Arbitrages de l'auteur et indépendance des joueurs, référence expérimentale rc5."""

from unittest.mock import patch

import pytest

from bots import ObjectiveMode, SearchReferenceAgent, evaluate_state, make_agent
from engine import (
    ALL_197_CIRCLES,
    CATALOG_30_TILES,
    FAMILLE_REVE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    OUTCOME_TRIOMPHE_SOMMEIL,
    PATRON_PIECE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    Action,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    build_triomphe_result,
    check_triomphe_outcome,
    compute_final_scoring,
    infiltre_piece,
    list_accalmie_actions,
    list_legal_wave_actions,
    machine_piece,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step4b_assaut,
    run_step5a_accalmie,
    run_step5b_end_of_turn_constructions,
    run_step5b_menage_ou_decompte,
)


def test_repousse_globale_un_symbole_par_reve() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H")))
    st.tiles["#21"].status = STATUS_EN_REPOUSSE
    assert 1 not in st.config.tile_frontier_seats("#21")
    p = st.rayons[1].parcel(4)
    p.arbres_debout, p.souches = 1, 2
    result = compute_final_scoring(st)
    assert result.symboles == result.conversions_effectives == 1
    assert result.score_final == st.total_arbres() + 1


def test_trois_objectifs_sans_prime_au_score_officiel() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H")))
    st.tour, st.etape = 3, "5A_ACCALMIE"
    st.col_sombre = [False] * 4 + [True] * 2
    st.tiles["#21"].status = STATUS_EN_REPOUSSE
    st.patron_ray = 0
    st.bag.remove(PATRON_PIECE)
    assert check_triomphe_outcome(st) == OUTCOME_TRIOMPHE_SOMMEIL
    conservation = evaluate_state(st, ObjectiveMode.CONSERVATION_PURE)
    equilibre = evaluate_state(st, ObjectiveMode.EQUILIBRE)
    priorite = evaluate_state(st, ObjectiveMode.TRIOMPHE_PRIORITAIRE)
    assert conservation < equilibre < priorite
    result = build_triomphe_result(st, OUTCOME_TRIOMPHE_SOMMEIL)
    assert result.score_final == compute_final_scoring(st).score_final == 33
    assert not audit_invariants(st)


def test_infiltre_rendu_sans_menace_ni_recul() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H"), difficulty="DIFFICILE"))
    st.infiltre_in_bag[0] = True
    st.hands[0] -= 1
    st.bag.append(infiltre_piece(st.config.peuples[0]))
    run_step1_ecoute(st, GameScenario.generate(2))
    draw = st.seat_draws[2]
    assert draw.infiltre_returned_owner == 0
    assert draw.drawn_piece is None and not draw.dice
    assert st.hands[0] == 2 and not st.infiltre_in_bag[0]
    assert all((r.bulldozer.pos, r.abatteuse.pos) == (2, 3) for r in st.rayons)
    assert not audit_invariants(st)


@pytest.mark.parametrize("percee", [False, True])
def test_patron_retour_unique_sans_demontage_direct(percee: bool) -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H")))
    st.tiles["#02"].status = STATUS_ACTIF
    st.patron_ray = 0
    st.bag.remove(PATRON_PIECE)
    if percee:
        st.rayons[0].abatteuse.track_col = 5
        st.bag.remove(machine_piece(st.config.peuples[0], MACHINE_ABATTEUSE))
    run_step4b_assaut(st)
    assert (st.patron_ray is None) == percee
    assert st.bag.count(PATRON_PIECE) == int(percee)
    run_step5b_menage_ou_decompte(st)
    assert st.patron_ray is None and st.bag.count(PATRON_PIECE) == 1
    assert st.tiles["#02"].status == STATUS_ACTIF
    assert not audit_invariants(st)


@pytest.mark.parametrize(
    "machine,avant,apres",
    [
        (MACHINE_ABATTEUSE, (2, 1), (0, 3)),
        (MACHINE_ABATTEUSE, (0, 3), (0, 2)),
        (MACHINE_BULLDOZER, (1, 2), (1, 0)),
        (MACHINE_BULLDOZER, (3, 0), (2, 0)),
        (MACHINE_BULLDOZER, (0, 3), (0, 0)),
    ],
)
def test_percee_effet_unique_et_survie_des_pions(
    machine: str, avant: tuple[int, int], apres: tuple[int, int]
) -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H")))
    ray = st.rayons[0]
    p = ray.parcel(4)
    p.arbres_debout, p.souches = avant
    resolve_wave_simultaneous(st, {0: ("FORET", 0, 4, True)}, wave=1)
    # Sur place, seuil 4. Le Défenseur et le Duel ne suffisent pas.
    ray.machine(machine).pos = 4
    ray.machine(machine).track_col = 5
    st.bag.remove(machine_piece(ray.peuple, machine))
    run_step4b_assaut(st)
    assert (p.arbres_debout, p.souches) == apres
    reste = sum(apres) > 0
    assert p.defenseurs == ([0] if reste else [])
    assert p.duel == reste and st.duel_en_reserve != reste
    assert (("INFILTRER", 0, 4) in list_accalmie_actions(st, 0)) == reste
    assert not audit_invariants(st)


def test_dix_reves_accessibles_en_vague_un_sur_tous_les_cercles() -> None:
    vus = set()
    for cercle in ALL_197_CIRCLES:
        st = GameState(GameConfig(peuples=cercle.peuples))
        for tid, tile in st.tiles.items():
            if CATALOG_30_TILES[tid].famille != FAMILLE_REVE:
                continue
            vus.add(tid)
            tile.status, tile.reve_col = STATUS_ACTIF, 6
            for seat in st.config.universal_seats:
                assert ("TUILE", tid, False) in list_legal_wave_actions(st, seat, wave=1)
            tile.status, tile.reve_col = STATUS_EN_REPOUSSE, 0
    assert len(vus) == 10


def test_tambour_suffit_en_vague_deux_pour_construire_un_reve() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H")))
    action = ("TUILE", "#21", True)
    assert action not in list_legal_wave_actions(st, 2, wave=1)
    assert action in list_legal_wave_actions(st, 2, wave=2)
    resolve_wave_simultaneous(st, {2: action}, wave=2)
    assert st.tiles["#21"].occupants == [2] and st.tiles["#21"].tambour
    run_step5b_end_of_turn_constructions(st, make_agent("B3_ATTENTIF"))
    assert st.tiles["#21"].status == STATUS_ACTIF and st.tambour_en_reserve
    assert not audit_invariants(st)


def test_pioches_cachees_sans_effet_sur_le_joueur_suivant() -> None:
    # La même instance pilote toute la table, comme dans les études.
    # Les Reptiles voient (ou non) une menace sur la frontière du Gardien.
    st = GameState(GameConfig(peuples=("M", "R", "O", "H")))
    st.tiles["#06"].status = STATUS_ACTIF
    run_step1_ecoute(st, GameScenario.generate(22))
    st.etape, st.wave = "2_POSE", 1
    st.wave1_available = [True] * 4
    st.wave2_available = [True] * 4
    twin = st.clone()
    draws = twin.seat_draws
    draws[1], draws[3] = draws[3], draws[1]
    assert not audit_invariants(st) and not audit_invariants(twin)
    assert st.make_observation(1) != twin.make_observation(1)
    assert st.make_observation(2) == twin.make_observation(2)

    def oiseaux(state: GameState, order: tuple[int, ...]) -> Action:
        bot = make_agent("B3_ATTENTIF")

        def pose(seat: int) -> Action:
            return bot.choose_wave_action(
                state.make_observation(seat),
                list_legal_wave_actions(state, seat, wave=1),
                wave=1,
            )

        for seat in order:
            pose(seat)
        return pose(2)

    assert oiseaux(st, (0, 1)) == oiseaux(twin, (0, 1)) == oiseaux(st, ())


@pytest.mark.parametrize("kind", ["B4_EXPERT", "B5_QUASI_OPTIMAL"])
def test_accalmie_sans_transmission_du_plan_entre_joueurs(kind: str) -> None:
    st = GameState(GameConfig(peuples=("M", "O", "H")))
    for seat in range(3):
        st.hands[seat] -= 1
        st.rayons[seat].parcel(2).defenseurs.append(seat)
    bot = make_agent(kind)
    assert isinstance(bot, SearchReferenceAgent)
    # Chacun peut infiltrer. Tous doivent calculer leur propre décision,
    # même si le plan d'un autre a déjà anticipé exactement cette position.
    with patch.object(bot, "_beam_plan_from_obs", wraps=bot._beam_plan_from_obs) as plan:
        run_step5a_accalmie(st, bot)
        assert [call.args[0].observer_seat for call in plan.call_args_list] == [0, 1, 2]
    assert not audit_invariants(st)
