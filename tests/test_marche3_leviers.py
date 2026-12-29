"""Tests unitaires Marche 3 — Réglages matériels C0..C9, mode 7 tours pleins et grilles Présages."""

from __future__ import annotations

from typing import Any

import pytest

from analysis.lecteurs_v1 import (
    analyser_lecteur1,
    analyser_lecteur2,
    analyser_lecteur3,
    validate_fact_journal,
)
from analysis.lecteurs_v1.journal_io import palets_init_par_secteur
from bots import make_agent
from bots.famille3 import RolloutAgent
from campaigns.labo import parse_overrides
from campaigns.marche2_candidat import (
    REGLAGES_MARCHE3,
    count_agent_dnr,
    derive_exploration_seeds,
    executer_marche2,
    parse_extra_config_json,
    resolve_reglage_marche3,
    sonde_difficile_marche3_overrides,
)
from campaigns.temoins import compute_temoins, diff_temoins, load_temoins
from campaigns.temoins_candidat import (
    TEMOINS_CANDIDAT_PATH,
    load_temoins_candidat,
    verify_temoins_candidat,
)
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    DEFAULT_CHIFFRES_GRAVES,
    DEFAULT_PISTE_TACTIQUES,
    HORLOGE_H0,
    HORLOGE_H1_ALTERNEE,
    HORLOGE_H2_EQUILIBREE_222,
    PEUPLE_INSECTES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    RULESET_PROFILE_CANDIDAT,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    UNIVERSAL_ORDER,
    Action,
    BagPiece,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    TacticFace,
    assert_assaut_pauses_valid,
    audit_invariants,
    compute_combat_values,
    play_game,
)


def _check_forces_02b(cfg: GameConfig) -> None:
    """Vérifie la loi 0.2B : AU_LOIN = max(1, g-1), DEVANT = g, SUR_PLACE = g+1."""
    tf_al = TacticFace(TAC_AU_LOIN, 2, -1)
    tf_dv = TacticFace(TAC_DEVANT, 1, 0)
    tf_sp = TacticFace(TAC_SUR_PLACE, 0, 1)
    for idx, g in enumerate(cfg.chiffres_graves):
        rang = idx + 1
        assert compute_combat_values(g, rang, tf_al, 0, 0, False).seuil == max(1, g - 1)
        assert compute_combat_values(g, rang, tf_dv, 0, 0, False).seuil == g
        assert compute_combat_values(g, rang, tf_sp, 0, 0, False).seuil == g + 1


def test_defauts_gameconfig_strictement_intangibles() -> None:
    """Aucune valeur par défaut de GameConfig ne doit avoir changé."""
    cfg = GameConfig(peuples=UNIVERSAL_ORDER)
    assert cfg.chiffres_graves == DEFAULT_CHIFFRES_GRAVES == (1, 1, 2, 3, 4)
    assert cfg.piste_tactiques == DEFAULT_PISTE_TACTIQUES == HORLOGE_H0
    assert cfg.parcelle_init_bulldozer is None
    assert cfg.parcelle_init_abatteuse is None
    assert cfg.parcelle_init_piege_reptiles is None
    assert cfg.parcelles_init_insectes is None
    assert cfg.sans_arret_presage is False
    assert cfg.presage_seuils_override is None
    assert cfg.start_bulldozer == 1
    assert cfg.start_abatteuse == 2


def test_initialisation_exacte_c0_a_c9_et_depart_33() -> None:
    """Vérifie l'initialisation exacte des 10 réglages C0..C9 et du cran Difficile 3-3."""
    expected: dict[str, tuple[tuple[int, ...], int, tuple[tuple[str, str], ...], tuple[int, int], int, tuple[int, ...]]] = {
        "C0_TEMOIN_M2": ((1, 1, 2, 3, 4), 11, HORLOGE_H0, (1, 2), 3, (2, 3)),
        "C1_POS_22": ((1, 1, 2, 3, 4), 11, HORLOGE_H0, (2, 2), 3, (3, 4)),
        "C2_POS_23": ((1, 1, 2, 3, 4), 11, HORLOGE_H0, (2, 3), 4, (3, 4)),
        "C3_POS_22_INS1": ((1, 1, 2, 3, 4), 11, HORLOGE_H0, (2, 2), 3, (3,)),
        "C4_FORET_11233_D22": ((1, 1, 2, 3, 3), 10, HORLOGE_H0, (2, 2), 3, (3, 4)),
        "C5_FORET_12224_D12": ((1, 2, 2, 2, 4), 11, HORLOGE_H0, (1, 2), 3, (2, 3)),
        "C6_FORET_12233_D23": ((1, 2, 2, 3, 3), 11, HORLOGE_H0, (2, 3), 4, (3, 4)),
        "C7_FORET_12234_D22": ((1, 2, 2, 3, 4), 12, HORLOGE_H0, (2, 2), 3, (3, 4)),
        "C8_HORLOGE_H1_D22": ((1, 1, 2, 3, 4), 11, HORLOGE_H1_ALTERNEE, (2, 2), 3, (3, 4)),
        "C9_CROISE_12234_H2_D22": ((1, 2, 2, 3, 4), 12, HORLOGE_H2_EQUILIBREE_222, (2, 2), 3, (3, 4)),
    }
    assert set(REGLAGES_MARCHE3) == set(expected)

    # Vérifie les 3 horloges recto-verso
    assert HORLOGE_H1_ALTERNEE == (
        (TAC_DEVANT, TAC_SUR_PLACE),
        (TAC_AU_LOIN, TAC_SUR_PLACE),
        (TAC_SUR_PLACE, TAC_DEVANT),
        (TAC_DEVANT, TAC_SUR_PLACE),
        (TAC_AU_LOIN, TAC_SUR_PLACE),
        (TAC_SUR_PLACE, TAC_DEVANT),
    )
    assert HORLOGE_H2_EQUILIBREE_222 == (
        (TAC_SUR_PLACE, TAC_DEVANT),
        (TAC_DEVANT, TAC_SUR_PLACE),
        (TAC_AU_LOIN, TAC_DEVANT),
        (TAC_SUR_PLACE, TAC_AU_LOIN),
        (TAC_DEVANT, TAC_AU_LOIN),
        (TAC_AU_LOIN, TAC_SUR_PLACE),
    )
    # 2/2/2 sur les faces claires ET sur les faces sombres pour H2
    for face_idx in (0, 1):
        counts = {t: sum(1 for c in HORLOGE_H2_EQUILIBREE_222 if c[face_idx] == t) for t in (TAC_AU_LOIN, TAC_DEVANT, TAC_SUR_PLACE)}
        assert counts == {TAC_AU_LOIN: 2, TAC_DEVANT: 2, TAC_SUR_PLACE: 2}

    for idx, (reg_id, (grav, tot_arbres, horloge, (sb, sa), piege_pos, ins_pos)) in enumerate(expected.items()):
        short_alias = f"C{idx}"
        canon, ov = resolve_reglage_marche3(short_alias)
        assert canon == reg_id
        cfg = GameConfig(
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            peuples=UNIVERSAL_ORDER,
            **ov,
        )
        assert hash(cfg) is not None
        assert cfg.chiffres_graves == grav
        assert sum(cfg.chiffres_graves) == tot_arbres
        assert cfg.piste_tactiques == horloge
        assert (cfg.start_bulldozer, cfg.start_abatteuse) == (sb, sa)
        _check_forces_02b(cfg)

        st = GameState(cfg)
        assert st.total_arbres() == 6 * tot_arbres
        for ray in st.rayons:
            assert tuple(p.arbres_debout for p in ray.parcelles) == grav
            assert (ray.bulldozer.pos, ray.abatteuse.pos) == (sb, sa)
        # Vérification des faces claires / sombres de l'horloge
        for col_1_6 in range(1, 7):
            st.col_sombre[col_1_6 - 1] = False
            assert st.tactic_at(col_1_6).name == horloge[col_1_6 - 1][0]
            st.col_sombre[col_1_6 - 1] = True
            assert st.tactic_at(col_1_6).name == horloge[col_1_6 - 1][1]
        # Total Pièges constant = 3
        sr = cfg.seat_of(PEUPLE_REPTILES)
        assert sr is not None
        assert st.total_pieges_en_foret() == 1
        assert st.reserve_pieges == 2
        assert st.total_pieges_en_foret() + st.reserve_pieges == 3
        assert st.rayons[sr].parcel(piege_pos).piege is True
        # Total Insectes constant = 5
        si = cfg.seat_of(PEUPLE_INSECTES)
        assert si is not None
        assert st.total_insectes_en_foret() == len(ins_pos)
        assert st.reserve_insectes == 5 - len(ins_pos)
        assert st.total_insectes_en_foret() + st.reserve_insectes == 5
        for p_rang in range(1, 6):
            expected_ins = sum(1 for x in ins_pos if x == p_rang)
            assert st.rayons[si].parcel(p_rang).insectes == expected_ins
        assert audit_invariants(st) == []

    # Vérifie le cran Difficile 3-3 (pour un finaliste en 2-3) et les crans 1-2 -> 2-3, 2-2(1 ins) -> 2-3(4,)
    ov_33 = sonde_difficile_marche3_overrides(REGLAGES_MARCHE3["C2_POS_23"])
    assert (ov_33["parcelle_init_bulldozer"], ov_33["parcelle_init_abatteuse"]) == (3, 3)
    assert ov_33["parcelle_init_piege_reptiles"] == 4
    assert ov_33["parcelles_init_insectes"] == (4,)
    st_33 = GameState(GameConfig(ruleset_profile=RULESET_PROFILE_CANDIDAT, peuples=UNIVERSAL_ORDER, **ov_33))
    assert st_33.total_insectes_en_foret() == 1 and st_33.reserve_insectes == 4
    assert st_33.total_pieges_en_foret() == 1 and st_33.reserve_pieges == 2
    assert all((r.bulldozer.pos, r.abatteuse.pos) == (3, 3) for r in st_33.rayons)
    assert audit_invariants(st_33) == []

    ov_c3_diff = sonde_difficile_marche3_overrides(REGLAGES_MARCHE3["C3_POS_22_INS1"])
    assert (ov_c3_diff["parcelle_init_bulldozer"], ov_c3_diff["parcelle_init_abatteuse"]) == (2, 3)
    assert ov_c3_diff["parcelles_init_insectes"] == (4,)

    # Garde plafond <= 3 sur les machines
    with pytest.raises(ValueError, match=r"1\.\.3"):
        GameConfig(
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            peuples=UNIVERSAL_ORDER,
            parcelle_init_abatteuse=4,
        )


def test_sans_arret_presage_et_presage_seuils_override() -> None:
    """Vérifie sans_arret_presage=True (7 tours systématiques + trace fin d'Assaut) et presage_seuils_override."""
    # Seuil minuscule S=1 à 4J : avec sans_arret_presage=False la partie s'arrête tôt ;
    # avec sans_arret_presage=True elle va jusqu'au Tour 7 (DECOMPTE_FINAL) et trace t=1..7.
    peuples_4j = ("MAMMIFERES", "REPTILES", "OISEAUX", "HUMAINS")
    sc_seed, bt_seed = derive_exploration_seeds(20261229, 10, "NAT", 0)
    cfg_stop = GameConfig(
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        peuples=peuples_4j,
        central_card_override="#01",
        presage_seuils_override={1: (1, 1, 1, 1)},
        sans_arret_presage=False,
    )
    assert hash(cfg_stop) is not None
    st_stop = GameState(cfg_stop, record_journal=True)
    res_stop = play_game(st_stop, GameScenario.generate(sc_seed), make_agent("B3_ATTENTIF", bot_seed=bt_seed), check_invariants=True)
    assert res_stop.tour_fin < 7
    assert res_stop.outcome == "TRIOMPHE_EVEIL"

    cfg_7t = GameConfig(
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        peuples=peuples_4j,
        central_card_override="#01",
        presage_seuils_override={"#01": (1, 1, 1, 1)},
        sans_arret_presage=True,
        **REGLAGES_MARCHE3["C4_FORET_11233_D22"],
    )
    st_7t = GameState(cfg_7t, record_journal=True)
    assert st_7t.fact_journal is not None
    st_7t.fact_journal.configure_team(
        agents_par_siege=["B3_ATTENTIF"] * 4,
        conventions_par_siege=[True] * 4,
        bot_seed=bt_seed,
        scenario_seed=sc_seed,
    )
    res_7t = play_game(st_7t, GameScenario.generate(sc_seed), make_agent("B3_ATTENTIF", bot_seed=bt_seed), check_invariants=True)
    assert res_7t.tour_fin == 7
    assert res_7t.outcome == "DECOMPTE_FINAL"
    assert len(st_7t.candidat_assaut_presages_history) == 7
    # L'observation masque central_card_id quand sans_arret_presage=True
    obs0 = st_7t.make_observation(0)
    assert obs0.central_card_id is None
    assert obs0.central_remaining is None

    j_dict = st_7t.fact_journal.to_dict()
    assert palets_init_par_secteur(j_dict["meta"]) == 10
    rep_7t, _ = validate_fact_journal(j_dict)
    assert rep_7t.ok_contrat and rep_7t.ok_comptable and rep_7t.anomalies == () and rep_7t.detail_errors == ()
    assert len(j_dict["turns"]) == 7
    for t_idx, t_entry in enumerate(j_dict["turns"]):
        pfa = t_entry.get("presages_fin_assaut")
        assert isinstance(pfa, dict) and "#01" in pfa, f"Tour {t_idx + 1} sans trace #01"
        assert set(pfa["#01"].keys()) == {"compteur", "jumelle_enracinee"}

    # Vérifie aussi la lecture sans anomalie par les 3 Lecteurs pour 10 et 12 arbres
    sc_seed2, bt_seed2 = derive_exploration_seeds(20261229, 10, "NAT", 1)
    _, ov_c9 = parse_extra_config_json(reglage="C9", sans_arret_presage=True)
    st_12 = GameState(
        GameConfig(ruleset_profile=RULESET_PROFILE_CANDIDAT, peuples=peuples_4j, **ov_c9),
        record_journal=True,
    )
    assert st_12.fact_journal is not None
    st_12.fact_journal.configure_team(
        agents_par_siege=["B3_ATTENTIF"] * 4,
        conventions_par_siege=[True] * 4,
        bot_seed=bt_seed2,
        scenario_seed=sc_seed2,
    )
    play_game(st_12, GameScenario.generate(sc_seed2), make_agent("B3_ATTENTIF", bot_seed=bt_seed2), check_invariants=True)
    j12 = st_12.fact_journal.to_dict()
    assert palets_init_par_secteur(j12["meta"]) == 12
    rep_12, _ = validate_fact_journal(j12)
    assert rep_12.ok_contrat and rep_12.ok_comptable and rep_12.anomalies == () and rep_12.detail_errors == ()

    for j_sample in (j_dict, j12):
        lots = {("naturel", "B3_ATTENTIF"): [j_sample]}
        l1 = analyser_lecteur1(lots)
        l2 = analyser_lecteur2(lots)
        l3 = analyser_lecteur3(lots)
        m0 = l1["modules"]["M0"]
        assert m0["m0_1_nb_anomalies_contrat"] == 0
        assert m0["m0_1_nb_anomalies_comptables"] == 0
        assert m0["m0_1_nb_anomalies_details"] == 0
        assert l2["markdown"] and l3["markdown"]

    # Vérifie parse_overrides du labo avec les nouvelles clés
    ov_items = dict(
        parse_overrides(
            [
                "ruleset_profile=v1_0_candidat",
                "chiffres_graves=[1,2,2,3,4]",
                'piste_tactiques="H2_EQUILIBREE_222"',
                "parcelle_init_bulldozer=2",
                "parcelle_init_abatteuse=2",
                "parcelle_init_piege_reptiles=3",
                "parcelles_init_insectes=[3]",
                "sans_arret_presage=true",
                'presage_seuils_override={"#01":[4,5,6,7]}',
            ]
        )
    )
    cfg_labo = GameConfig(peuples=peuples_4j, **ov_items)
    assert cfg_labo.piste_tactiques == HORLOGE_H2_EQUILIBREE_222
    assert cfg_labo.parcelles_init_insectes == (3,)
    assert cfg_labo.sans_arret_presage is True


class _DecisionRecorder:
    """Enregistre les décisions dans l'ordre universel pour vérifier l'invariance chirale/rotative."""

    def __init__(self, agent: object) -> None:
        self.agent: Any = agent
        self.trace: list[tuple[int, str, str, int, int]] = []

    def _rec(self, obs: PlayerObservation, phase: str, idx: int, n_opt: int) -> None:
        self.trace.append((obs.tour, phase, obs.observer_peuple, idx, n_opt))

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        a = self.agent.choose_wave_action(obs, legal_actions, wave=wave)
        self._rec(obs, f"W{wave}", legal_actions.index(a), len(legal_actions))
        return a

    def choose_wave2_lock(self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        v = self.agent.choose_wave2_lock(obs, chosen_action, legal_actions)
        self._rec(obs, "LOCK", int(v), 2)
        return v

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        k = self.agent.choose_oiseaux_die(obs, piece, dice)
        self._rec(obs, "DIE", k, 2 if dice[0] != dice[1] else 1)
        return k

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        o = self.agent.choose_order(obs, context, items)
        self._rec(obs, "ORD", items.index(o[0]), len(items))
        return o

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        a = self.agent.choose_option(obs, context, tile_id, options)
        self._rec(obs, "OPT", options.index(a), len(options))
        return a

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        a = self.agent.choose_accalmie_action(obs, legal_actions)
        self._rec(obs, "ACC", legal_actions.index(a), len(legal_actions))
        return a


@pytest.mark.parametrize(
    "reglage_id",
    [
        "C3_POS_22_INS1",
        "C4_FORET_11233_D22",
        "C7_FORET_12234_D22",
        "C8_HORLOGE_H1_D22",
        "C9_CROISE_12234_H2_D22",
    ],
)
def test_parties_completes_dnr_zero_et_symetrie_c3_c4_c7_c8_c9(reglage_id: str) -> None:
    """Exécute B1, B3, B4 et B6_ROLLOUT sur C3/C4/C7/C8/C9 avec dnr==0 et symétrie 0.000."""
    # Cercle 3J contenant Oiseaux + Reptiles ou Insectes pour tester rapidité + symétrie complète
    cercles_3j = [
        c.circle_id
        for c in ALL_197_CIRCLES
        if c.n_players == 3 and PEUPLE_OISEAUX in c.peuples and (PEUPLE_INSECTES in c.peuples or PEUPLE_REPTILES in c.peuples)
    ]
    cid = cercles_3j[sum(ord(ch) for ch in reglage_id) % len(cercles_3j)]
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
    rot1 = direct[1:] + direct[:1]
    ov = dict(REGLAGES_MARCHE3[reglage_id])

    for bot_idx, bot_kind in enumerate(("B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT")):
        sc_seed = 7100 + bot_idx * 17
        bt_seed = 910 + bot_idx
        results = []
        traces = []
        for orient in (direct, miroir, rot1):
            ag = make_agent(bot_kind, bot_seed=bt_seed)
            rec = _DecisionRecorder(ag)
            cfg = GameConfig(
                ruleset_profile=RULESET_PROFILE_CANDIDAT,
                peuples=orient,
                sans_arret_presage=(bot_idx % 2 == 0),
                **ov,
            )
            st = GameState(cfg)
            res = play_game(st, GameScenario.generate(sc_seed), rec, check_invariants=True)
            assert audit_invariants(st) == []
            assert_assaut_pauses_valid(st)
            assert count_agent_dnr(ag) == 0
            if isinstance(ag, RolloutAgent):
                assert ag.decisions_non_retrouvees == 0
            if cfg.sans_arret_presage:
                assert res.tour_fin == 7
            results.append((res.score_final, res.ratio_score, res.tour_fin, res.outcome))
            traces.append(tuple(rec.trace))
        assert results[0] == results[1] == results[2], (reglage_id, bot_kind, results)
        assert traces[0] == traces[1] == traces[2], (reglage_id, bot_kind, "symétrie chirale/rotative rompue")


def test_executer_marche2_profils_graines_et_reglage() -> None:
    """Vérifie le support de --profils-graines, --reglage et --sans-arret-presage dans executer_marche2."""
    res = executer_marche2(
        volet="v1a-socle",
        profils=("B3_ATTENTIF",),
        plans=("naturel",),
        profils_graines="B1_DEBUTANT:2,B3_ATTENTIF:1",
        reglage="C4",
        sans_arret_presage=True,
        limite_cercles=1,
        workers=1,
        graine=20261229,
    )
    assert res["decisions_non_retrouvees_total"] == 0
    assert res["holdout_violations"] == 0
    assert res["parametres"]["reglage"] == "C4_FORET_11233_D22"
    assert res["parametres"]["sans_arret_presage"] is True
    assert res["tracabilite"]["parties"] == 3
    cells = res["synthese"]["cellules"]
    assert cells["B1_DEBUTANT|naturel"]["n"] == 2
    assert cells["B3_ATTENTIF|naturel"]["n"] == 1
    assert cells["B1_DEBUTANT|naturel"]["t7_pct"] == 100.0


def test_non_regression_temoins_candidat_21_et_rc5_653() -> None:
    """Les 21 témoins candidat et les 653 témoins RC5 restent strictement intacts (0 écart)."""
    ok_cand, diffs_cand = verify_temoins_candidat(TEMOINS_CANDIDAT_PATH)
    assert ok_cand and diffs_cand == []
    assert len(load_temoins_candidat(TEMOINS_CANDIDAT_PATH)) == 21

    actual = compute_temoins()
    assert len(actual["moteur"]) + len(actual["bots"]) == 653
    diffs_rc5 = diff_temoins(load_temoins(), actual)
    assert diffs_rc5 == {}
