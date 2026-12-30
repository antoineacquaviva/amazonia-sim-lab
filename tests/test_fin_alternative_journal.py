"""Tests du Lot 2.B : 9 cartes « Fin alternative » (4A.2D S-Qualitatif) & Journal factuel brut."""

from __future__ import annotations

import json
from collections import Counter

import pytest

from bots import make_agent
from engine import (
    ALL_197_CIRCLES,
    CATEGORIES_GESTE,
    FACT_JOURNAL_SCHEMA_VERSION,
    FIN_ALTERNATIVE_CARDS,
    FIN_ALTERNATIVE_JUMELLES,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    PORTEURS,
    RULESET_PROFILE_CANDIDAT,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    GameConfig,
    GameScenario,
    GameState,
    advance_until_decision,
    apply_decision,
    assert_assaut_pauses_valid,
    audit_invariants,
    check_central_stop,
    compute_advance_dest,
    current_decision_request,
    derived_seed,
    dispatch_agent_decision,
    draw_central_card,
    eligible_central_cards,
    enumerate_candidat_starts,
    group_consecutive_protector_effects,
    init_central_track,
    init_turn_cursor,
    play_from_cursor,
    play_game,
    record_central_oubli,
    record_central_parade,
)


def _circle_with(tile_id: str, *, n_players: int | None = None) -> tuple[str, ...]:
    for c in ALL_197_CIRCLES:
        if n_players is not None and len(c.peuples) != n_players:
            continue
        if tile_id in c.active_tiles:
            return c.peuples
    raise AssertionError(f"Aucun cercle trouvé avec {tile_id!r}")


def _circle_key(key: str) -> tuple[str, ...]:
    return next(c.peuples for c in ALL_197_CIRCLES if c.key == key)


def test_enumeration_197_cercles_et_1158_departs() -> None:
    assert len(ALL_197_CIRCLES) == 197
    assert FIN_ALTERNATIVE_JUMELLES == (
        "#01",
        "#03",
        "#05",
        "#13",
        "#14",
        "#15",
        "#19",
        "#20",
        "#29",
    )
    assert len(FIN_ALTERNATIVE_CARDS) == 9

    dist: Counter[int] = Counter()
    pure_keys: list[str] = []
    pair_count = 0
    for c in ALL_197_CIRCLES:
        elig = eligible_central_cards(c.active_tiles)
        dist[len(elig)] += 1
        if not elig:
            pure_keys.append(c.key)
        else:
            pair_count += len(elig)

    assert sorted(pure_keys) == sorted(["N4-MHRE", "N4-MHOE", "N4-RHOE"])
    assert sum(v for k, v in dist.items() if k >= 1) == 194
    assert [dist[k] for k in range(6)] == [3, 15, 45, 77, 45, 12]
    assert pair_count == 576

    starts = enumerate_candidat_starts()
    assert len(starts) == 1158
    assert sum(1 for s in starts if s.central_card_id is None) == 6
    assert sum(1 for s in starts if s.central_card_id is not None) == 576 * 2


def test_provisional_tracks_and_overrides() -> None:
    expected = {
        "#01": (8, 10, 13, 14),
        "#03": (11, 13, 14, 15),
        "#05": (7, 11, 13, 15),
        "#13": (12, 15, 16, 16),
        "#14": (8, 11, 15, 16),
        "#15": (12, 13, 16, 16),
        "#19": (9, 11, 12, 13),
        "#20": (6, 8, 10, 11),
        "#29": (7, 9, 11, 13),
    }
    for cid, piste in expected.items():
        assert FIN_ALTERNATIVE_CARDS[cid].piste_initiale == piste

    cfg = GameConfig(
        peuples=_circle_with("#01", n_players=3),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="#01",
        central_track_overrides=(("#01", (4, 5, 6, 7)),),
    )
    ct = init_central_track(cfg, scenario_seed=12345)
    assert ct is not None
    assert ct.initial_steps == 4
    assert ct.remaining == 4

    # Carte non éligible -> ValueError
    with pytest.raises(ValueError, match="non éligible"):
        GameConfig(
            peuples=_circle_key("N4-MHRE"),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="#01",
        )


def test_central_draw_rng_independence_and_pure_4j() -> None:
    # Sur les 3 cercles 4J purs, toujours None
    for key in ("N4-MHRE", "N4-MHOE", "N4-RHOE"):
        c = next(x for x in ALL_197_CIRCLES if x.key == key)
        assert draw_central_card(c.active_tiles, 42) is None
        cfg = GameConfig(
            peuples=c.peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="AUTO",
        )
        assert init_central_track(cfg, 42) is None

    # Sur un cercle avec 5 cartes éligibles : indépendant du RNG de GameScenario
    c5 = next(x for x in ALL_197_CIRCLES if len(eligible_central_cards(x.active_tiles)) == 5)
    sc_before = GameScenario.generate(777777)
    bag_before = {t: dict(m) for t, m in sc_before.bag_priorities.items()}
    dice_before = {t: dict(m) for t, m in sc_before.dice_rolls.items()}
    seen = {draw_central_card(c5.active_tiles, 777777 + i) for i in range(40)}
    assert len(seen) >= 4
    assert derived_seed("fin_alternative", 777777) == derived_seed("fin_alternative", 777777)
    assert derived_seed("fin_alternative", 777777) != derived_seed("autre_tag", 777777)

    sc_after = GameScenario.generate(777777)
    assert {t: dict(m) for t, m in sc_after.bag_priorities.items()} == bag_before
    assert {t: dict(m) for t, m in sc_after.dice_rolls.items()} == dice_before


def test_all_9_s_qualitatif_motifs() -> None:
    # 6 cartes Éveil
    eveil_cases = [
        ("#01", (TAC_SUR_PLACE, 2, MACHINE_ABATTEUSE), (TAC_DEVANT, 5, MACHINE_BULLDOZER)),
        ("#03", (TAC_DEVANT, 4, MACHINE_BULLDOZER), (TAC_SUR_PLACE, 3, MACHINE_ABATTEUSE)),
        ("#03", (TAC_AU_LOIN, 5, MACHINE_ABATTEUSE), (TAC_AU_LOIN, 2, MACHINE_ABATTEUSE)),
        ("#05", (TAC_AU_LOIN, 1, MACHINE_BULLDOZER), (TAC_DEVANT, 5, MACHINE_ABATTEUSE)),
        ("#13", (TAC_DEVANT, 1, MACHINE_ABATTEUSE), (TAC_SUR_PLACE, 5, MACHINE_BULLDOZER)),
        ("#14", (TAC_AU_LOIN, 2, MACHINE_BULLDOZER), (TAC_SUR_PLACE, 5, MACHINE_ABATTEUSE)),
        ("#15", (TAC_DEVANT, 2, MACHINE_BULLDOZER), (TAC_SUR_PLACE, 5, MACHINE_ABATTEUSE)),
    ]
    for cid, match_args, miss_args in eveil_cases:
        cfg = GameConfig(
            peuples=_circle_with(cid),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=cid,
        )
        st = GameState(cfg)
        st.central_track = init_central_track(cfg, 10)
        assert st.central_track is not None
        start = st.central_track.remaining
        d_match = record_central_parade(
            st, tactic_name=match_args[0], parcel_rang=match_args[1], mtype=match_args[2]
        )
        d_miss = record_central_parade(
            st, tactic_name=miss_args[0], parcel_rang=miss_args[1], mtype=miss_args[2]
        )
        # Un Oubli ne doit pas faire avancer une carte Éveil
        d_oubli = record_central_oubli(st, mtype=MACHINE_ABATTEUSE, was_alone_on_col=True)
        assert d_match == 2, cid
        assert d_miss == 1, cid
        assert d_oubli == 0, cid
        assert st.central_track.remaining == start - 3

    # 3 cartes Sommeil
    sommeil_cases = [
        ("#19", (MACHINE_ABATTEUSE, True), (MACHINE_BULLDOZER, False)),
        ("#20", (MACHINE_BULLDOZER, False), (MACHINE_ABATTEUSE, True)),
        ("#29", (MACHINE_ABATTEUSE, False), (MACHINE_BULLDOZER, True)),
    ]
    for cid, match_args, miss_args in sommeil_cases:
        cfg = GameConfig(
            peuples=_circle_with(cid),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=cid,
        )
        st = GameState(cfg)
        st.central_track = init_central_track(cfg, 10)
        assert st.central_track is not None
        start = st.central_track.remaining
        d_match = record_central_oubli(
            st, mtype=match_args[0], was_alone_on_col=match_args[1]
        )
        d_miss = record_central_oubli(
            st, mtype=miss_args[0], was_alone_on_col=miss_args[1]
        )
        # Une Parade ne doit pas faire avancer une carte Sommeil
        d_parade = record_central_parade(
            st, tactic_name=TAC_SUR_PLACE, parcel_rang=5, mtype=MACHINE_ABATTEUSE
        )
        assert d_match == 2, cid
        assert d_miss == 1, cid
        assert d_parade == 0, cid
        assert st.central_track.remaining == start - 3

    # Cas spécifique #19 : 2 jetons Oubliés simultanément -> aucun des deux n'est seul (1 + 1)
    cfg19 = GameConfig(
        peuples=_circle_with("#19"),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="#19",
    )
    st19 = GameState(cfg19)
    st19.central_track = init_central_track(cfg19, 1)
    assert record_central_oubli(st19, mtype=MACHINE_ABATTEUSE, was_alone_on_col=False) == 1
    assert record_central_oubli(st19, mtype=MACHINE_BULLDOZER, was_alone_on_col=False) == 1


def test_anneau_et_piege_ne_font_pas_avancer_eveil() -> None:
    # Anneau Entités et Piège Reptiles en Assaut -> 0 avance Éveil
    peuples = next(
        c.peuples
        for c in ALL_197_CIRCLES
        if PEUPLE_ENTITES in c.peuples
        and PEUPLE_REPTILES in c.peuples
        and "#01" in c.active_tiles
    )
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="#01",
    )
    st = GameState(cfg)
    st.central_track = init_central_track(cfg, 1)
    assert st.central_track is not None
    start = st.central_track.remaining

    se = cfg.seat_of(PEUPLE_ENTITES)
    sr = cfg.seat_of(PEUPLE_REPTILES)
    assert se is not None and sr is not None

    # Place une machine avec Anneau en case 1 (Entités) et une machine devant un Piège en case 1 (Reptiles)
    ray_e = st.rayons[se]
    ray_e.abatteuse.pos = 1
    ray_e.abatteuse.track_col = 1
    ray_e.abatteuse.anneaux = 1
    st.reserve_anneaux -= 1

    ray_r = st.rayons[sr]
    ray_r.abatteuse.pos = 1
    ray_r.abatteuse.track_col = 1
    dest_r = compute_advance_dest(ray_r, 1, max(0, st.tactic_at(1).avance))
    ray_r.parcel(dest_r).piege = True

    st.tour = 1
    st.paravents_ouverts = True
    init_turn_cursor(st, "CAND_STEP3_ASSAUT")
    assert st.turn_cursor is not None
    st.turn_cursor.assaut_col = 1
    st.turn_cursor.assaut_sub = "T1"
    advance_until_decision(st, GameScenario.generate(5), stop_at_stage="CAND_STEP4_CHECK_STOP")

    assert ray_e.abatteuse.anneaux == 0
    assert ray_r.parcel(dest_r).piege is False
    assert ray_r.abatteuse.track_col == 0
    assert st.central_track.remaining == start


def test_stop_penultimate_jumelle_enracinee() -> None:
    for cid, expected_outcome in (("#01", OUTCOME_TRIOMPHE_EVEIL), ("#19", OUTCOME_TRIOMPHE_SOMMEIL)):
        cfg = GameConfig(
            peuples=_circle_with(cid),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=cid,
        )
        st = GameState(cfg)
        st.central_track = init_central_track(cfg, 1)
        assert st.central_track is not None

        # remaining == 1 sans Jumelle Enracinée -> pas d'arrêt
        st.central_track.remaining = 1
        st.tiles[cid].status = STATUS_ACTIF
        assert check_central_stop(st) == (False, "", "")

        # remaining == 1 avec Jumelle Enracinée -> arrêt immédiat
        st.tiles[cid].status = STATUS_EN_REPOUSSE
        stopped, outcome, motif = check_central_stop(st)
        assert stopped is True
        assert outcome == expected_outcome
        assert cid in motif

        # remaining == 0 même sans Jumelle Enracinée -> arrêt immédiat
        st.central_track.remaining = 0
        st.tiles[cid].status = STATUS_ACTIF
        stopped0, outcome0, _ = check_central_stop(st)
        assert stopped0 is True
        assert outcome0 == expected_outcome


def test_projection_t7_separee_sur_arret_central_anticipe() -> None:
    peuples = _circle_with("#01", n_players=3)
    sc = GameScenario.generate(888001)

    results = {}
    for cont in (False, True):
        cfg = GameConfig(
            peuples=peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="#01",
            central_track_overrides=(("#01", (1, 1, 1, 1)),),
            continue_after_triomphe=cont,
        )
        st = GameState(cfg, record_journal=True)
        # Enraciner #01 dès le départ garantit un arrêt anticipé dès la fin d'Assaut T1
        st.tiles["#01"].status = STATUS_EN_REPOUSSE
        play_game(st, sc, make_agent("B0_UNIFORME", bot_seed=42), check_invariants=True)
        results[cont] = st

    st_off = results[False]
    st_pro = results[True]
    assert st_off.result is not None and st_pro.result is not None
    assert st_off.result.outcome == OUTCOME_TRIOMPHE_EVEIL
    assert st_off.result.tour_fin == 1
    assert st_off.result == st_pro.result
    assert st_off.projected_t7_result is None
    assert st_pro.projected_t7_result is not None
    assert st_pro.projected_t7_result.tour_fin == 7
    assert st_pro.projected_t7_result.outcome == OUTCOME_DECOMPTE_FINAL

    # Le journal officiel ne doit pas contenir les tours de prolongation
    assert st_pro.fact_journal is not None
    summaries = st_pro.fact_journal.summaries
    assert any(s["kind"] == "ARRET_OFFICIEL" and s["tour"] == 1 for s in summaries)
    assert all(s["tour"] <= 1 for s in summaries)


def test_group_consecutive_protector_effects() -> None:
    cfg = GameConfig(
        peuples=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX, PEUPLE_HUMAINS),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
    )
    groups = group_consecutive_protector_effects(cfg, cfg.active_tiles)
    flat = tuple(t for _, tids in groups for t in tids)
    assert flat == tuple(sorted(cfg.active_tiles, key=lambda t: int(t[1:])))
    for i in range(len(groups) - 1):
        assert groups[i][0] != groups[i + 1][0]


def test_fact_journal_json_jsonl_and_fast_sim_disabled() -> None:
    peuples = _circle_with("#01", n_players=3)
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="AUTO",
    )
    st = GameState(cfg, record_journal=True)
    assert st.fact_journal is not None
    play_game(st, GameScenario.generate(555001), make_agent("B0_UNIFORME", bot_seed=91))
    fj = st.fact_journal
    payload = json.loads(fj.to_json())
    assert payload["schema_version"] == FACT_JOURNAL_SCHEMA_VERSION
    assert payload["ruleset_profile"] == RULESET_PROFILE_CANDIDAT
    assert payload["operations"]
    assert payload["decisions"]
    assert payload["summaries"]
    assert payload["turns"]
    assert any(s["kind"] == "ARRET_OFFICIEL" for s in payload["summaries"])
    assert all("surplus_debout_par_secteur" in s for s in payload["summaries"])
    for tr in payload["turns"]:
        assert tr["type"] == "turn"
        assert "arbres_par_secteur" in tr and "surplus_debout_par_secteur" in tr
        assert "presage_restant" in tr and "tuiles_etat" in tr and "secteurs_rases" in tr
    for op in payload["operations"]:
        assert op["porteur"] in PORTEURS
        assert op["categorie_geste"] in CATEGORIES_GESTE
        if op["action"] == "PERCEE":
            assert "arbres_perdus=" in op["detail"]
            assert "souches_creees=" in op["detail"]
            assert "souches_perdues=" in op["detail"]
            assert "parcelle_videe=" in op["detail"]
    for dec in payload["decisions"]:
        assert isinstance(dec["fenetre_simultanee"], bool)
        assert dec["nb_options_legales"] >= 1
        if dec["moment"] == "VAGUE2_LOCK":
            assert dec["nb_options_legales"] == 2
        if dec["moment"] == "DERNIERE_ACCALMIE":
            assert dec["fenetre_simultanee"] is True

    # JSONL : chaque ligne doit être du JSON valide (header + ops + decs + summaries + turns)
    lines = fj.to_jsonl().splitlines()
    assert len(lines) == (
        1 + len(fj.operations) + len(fj.decisions) + len(fj.summaries) + len(fj.turns)
    )
    parsed = [json.loads(line) for line in lines]
    assert parsed[0]["type"] == "header"
    assert all("type" in row for row in parsed)

    # Désactivé pendant _fast_sim et sur clone()/clone_fast()
    assert st.clone().fact_journal is None
    st_fast = st.clone_fast()
    assert st_fast._fast_sim is True
    assert st_fast.fact_journal is None
    st_fast._init_fact_journal_if_enabled()
    assert st_fast.fact_journal is None


def test_end_to_end_random_and_clone_resume_with_central_cards() -> None:
    sample_circles = [
        _circle_with("#01", n_players=3),
        _circle_key("N4-MHRE"),
        _circle_with("#19", n_players=4),
        _circle_with("#13", n_players=5),
        _circle_with("#29", n_players=6),
    ]
    for idx, peuples in enumerate(sample_circles):
        cfg = GameConfig(
            peuples=peuples,
            difficulty="NORMAL" if idx % 2 == 0 else "DIFFICILE",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="AUTO",
        )
        sc = GameScenario.generate(600000 + idx)
        # B0_UNIFORME et B3_ATTENTIF doivent terminer proprement sans violation d'invariant
        for agent_kind in ("B0_UNIFORME", "B3_ATTENTIF"):
            st = GameState(cfg, record_journal=True)
            res = play_game(
                st, sc, make_agent(agent_kind, bot_seed=7000 + idx), check_invariants=True
            )
            assert res.tour_fin >= 1
            assert audit_invariants(st) == []
            assert_assaut_pauses_valid(st)

        # Agent de test par reprise/clonage à mi-partie
        st_res = GameState(cfg)
        ag_res = make_agent("B0_UNIFORME", bot_seed=8000 + idx)
        init_turn_cursor(st_res, "TURN_START")
        cloned_once = False
        while True:
            req = advance_until_decision(st_res, sc)
            if req is None:
                break
            assert current_decision_request(st_res) == req
            if not cloned_once and st_res.tour >= 2:
                cloned_once = True
                c1 = st_res.clone()
                c2 = st_res.clone_fast()
                r1 = play_from_cursor(c1, make_agent("B0_UNIFORME", bot_seed=8100 + idx), sc, check_invariants=True)
                r2 = play_from_cursor(c2, make_agent("B0_UNIFORME", bot_seed=8100 + idx), sc, check_invariants=True)
                assert r1 is not None and r2 is not None
                assert r1 == r2
            ch = dispatch_agent_decision(st_res, req, ag_res)
            apply_decision(st_res, ch, sc, actor_seat=req.seat, request_id=req.request_id)
        assert st_res.result is not None
        assert_assaut_pauses_valid(st_res)
