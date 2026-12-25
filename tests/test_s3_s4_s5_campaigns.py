"""Portique de tests S3/S4/S5 — comptabilité causale, wave2_confirm_pass, sondes P1-P6 et déterminisme smoke."""

from __future__ import annotations

import json
from itertools import pairwise
from pathlib import Path
from typing import Any

from bots import HeuristicParameterizedAgent, ObjectiveMode, make_agent
from campaigns.metrics_s3 import (
    aggregate_double_horizon_block,
    extract_game_sample,
)
from campaigns.metrics_s4 import (
    FLAVOR_COSMETIQUE,
    FLAVOR_DILEMME,
    FLAVOR_EVIDENCE,
    FLAVOR_TENTATION,
    classify_decision_flavor,
)
from campaigns.runner_s5 import _build_agent_for_tag, run_campaign
from engine import (
    ALL_197_CIRCLES,
    DIFFICULTIES,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    OUTCOME_TRIOMPHE_EVEIL,
    PEUPLE_MAMMIFERES,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    Action,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    check_triomphe_outcome,
    demonter_tuile,
    enraciner_tuile,
    list_accalmie_actions,
    machine_piece,
    play_game,
    run_step2_pose_et_revelation,
    run_step3_constructions,
    run_step4a_engagement,
    run_step4b_assaut,
    run_step5a_accalmie,
)
from engine.core import apply_accalmie_action
from engine.state import (
    JEU_RC5,  # ces tests portent sur le jeu v1.0-rc5, d'avant la Clairière
)


def _assert_immutable_recursive(val: Any, path: str = "root") -> None:
    forbidden = (GameState, GameScenario, list, dict, set)
    assert not isinstance(val, forbidden), (path, type(val))
    if isinstance(val, tuple):
        for idx, item in enumerate(val):
            _assert_immutable_recursive(item, f"{path}[{idx}]")


# =====================================================================
# 1. Exactitude comptable des nouveaux entonnoirs GameMetrics (60 parties)
# =====================================================================


def test_s3_comptabilite_entonnoirs_60_parties_et_separations() -> None:
    scenarios = [GameScenario.generate(710000 + k) for k in range(6)]
    fast_kinds = ("B1_DEBUTANT", "B0_UNIFORME", "B0_FAMILLES")
    for idx in range(60):
        circle = ALL_197_CIRCLES[(idx * 7) % len(ALL_197_CIRCLES)]
        diff = DIFFICULTIES[idx % len(DIFFICULTIES)]
        sc = scenarios[idx % 6]
        st = GameState(GameConfig(peuples=circle.peuples, difficulty=diff))
        kind = "B3_ATTENTIF" if idx % 10 == 0 else fast_kinds[idx % 3]
        ag = make_agent(kind, bot_seed=8100 + idx)
        play_game(st, sc, ag, check_invariants=False)
        m = st.metrics
        assert m.total_machine_fates() == m.draws_machine, (idx, m.total_machine_fates(), m.draws_machine)
        assert m.total_palet_removals() == st.palets_retires, (idx, m.total_palet_removals(), st.palets_retires)

    # Séparation stricte tile_bag_entries vs tile_activations sur #02
    st_bag = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_bag.tiles["#02"].status = STATUS_ACTIF
    st_bag.tiles["#02"].occupants = [0]
    st_bag.hands[0] -= 1
    run_step4a_engagement(st_bag, make_agent("B3_ATTENTIF", bot_seed=1))
    assert st_bag.metrics.tile_bag_entries.get("#02", 0) == 1
    assert st_bag.metrics.tile_activations.get("#02", 0) == 0

    # Séparation stricte tile_demount_count sur enraciner_tuile vs demonter_tuile
    st_dm = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_dm.tiles["#04"].status = STATUS_ACTIF
    enraciner_tuile(st_dm, "#04")
    assert st_dm.metrics.tile_demount_count.get("#04", 0) == 0
    st_dm.tiles["#05"].status = STATUS_ACTIF
    demonter_tuile(st_dm, "#05")
    assert st_dm.metrics.tile_demount_count.get("#05", 0) == 1


# =====================================================================
# 2. Passe simultanée de confirmation wave2_confirm_pass=True : étanchéité, symétrie 0.000 et coordination
# =====================================================================


def test_s5_revisable_wave2_etancheite_symetrie_et_coordination() -> None:
    from engine import ALL_394_ORIENTED_CIRCLES

    # 1) Garde d'étanchéité et d'immuabilité récursive de PlayerObservation.tentative_wave2
    class _SpyRevisionAgent:
        def __init__(self, inner: Any) -> None:
            self.inner = inner
            self.saw_tentative = False

        def choose_wave_action(
            self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
        ) -> Action:
            assert isinstance(obs, PlayerObservation)
            for slot in obs.__slots__:
                _assert_immutable_recursive(getattr(obs, slot), slot)
            if wave == 2 and obs.tentative_wave2:
                self.saw_tentative = True
            return self.inner.choose_wave_action(obs, legal_actions, wave=wave)

        def choose_wave2_lock(
            self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]
        ) -> bool:
            return bool(self.inner.choose_wave2_lock(obs, chosen_action, legal_actions))

        def choose_oiseaux_die(self, obs: PlayerObservation, piece: Any, dice: tuple[int, int]) -> int:
            return self.inner.choose_oiseaux_die(obs, piece, dice)

        def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
            return self.inner.choose_order(obs, context, items)

        def choose_option(
            self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]
        ) -> Action:
            return self.inner.choose_option(obs, context, tile_id, options)

        def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
            return self.inner.choose_accalmie_action(obs, legal_actions)

    # 2) Cas synthétique de coordination : un allié abandonne un pion orphelin 1/2 en confirmation
    st_coord = GameState(
        GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL", wave2_confirm_pass=True)
    )
    st_coord.tour = 2
    # Aucune machine tirée (infiltrés dans les mains) pour isoler le choix tuile vs forêt
    st_coord.hands = [2, 2, 0]
    st_coord.rayons[2].parcel(2).defenseurs = [2, 2]
    # Deux tuiles A_CONSTRUIRE (aucun occupant) -> le premier choisit une tuile, l'autre complète ou révise
    class _OrphanFixAgent:
        def __init__(self) -> None:
            self.calls_w2: dict[int, int] = {}

        def choose_wave_action(
            self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
        ) -> Action:
            if wave == 1:
                return ("FORET", obs.observer_seat, 5, False)
            c = self.calls_w2.get(obs.observer_seat, 0)
            self.calls_w2[obs.observer_seat] = c + 1
            if not obs.tentative_wave2:
                # Soumissions initiales divergentes : siège 0 vise #01, siège 1 vise #02 (deux orphelins 1/2)
                tid = "#01" if obs.observer_seat == 0 else "#02"
                cand = ("TUILE", tid, False)
                return cand if cand in legal_actions else legal_actions[0]
            # En révision, le siège 1 complète #01 avec le siège 0 !
            if obs.observer_seat == 1 and ("TUILE", "#01", False) in legal_actions:
                return ("TUILE", "#01", False)
            return ("TUILE", "#01", False) if ("TUILE", "#01", False) in legal_actions else legal_actions[0]

        def choose_wave2_lock(
            self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]
        ) -> bool:
            return False

        def choose_oiseaux_die(self, obs: PlayerObservation, piece: Any, dice: tuple[int, int]) -> int:
            return 0

        def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
            return items

        def choose_option(
            self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]
        ) -> Action:
            return options[0]

        def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
            return ("PASSER",)

    bga_before = st_coord.metrics.bga_pauses
    run_step2_pose_et_revelation(st_coord, _OrphanFixAgent())
    assert st_coord.metrics.w2_revision_rounds == 1
    assert st_coord.metrics.w2_revised_moves >= 1
    assert st_coord.metrics.bga_pauses >= bga_before + 3
    assert len(st_coord.tiles["#01"].occupants) == 2

    # 3) Symétrie chirale et rotationnelle stricte (0.000) pour B3_ATTENTIF (7 tours) et B4_EXPERT (1 tour complet) avec wave2_confirm_pass=True
    from engine import compute_final_scoring, run_step1_ecoute

    by_cid: dict[int, list[Any]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc)
    o_dir, o_mir = by_cid[1][0], by_cid[1][1]
    p_dir, p_mir = o_dir.peuples, o_mir.peuples
    p_rot = p_dir[1:] + p_dir[:1]
    sc = GameScenario.generate(720001)
    for kind in ("B3_ATTENTIF", "B4_EXPERT"):
        results: list[Any] = []
        for idx_p, p_tup in enumerate((p_dir, p_mir, p_rot)):
            st_r = GameState(
                GameConfig(peuples=p_tup, difficulty="NORMAL", wave2_confirm_pass=True)
            )
            ag_r: Any = make_agent(kind, bot_seed=33)
            if idx_p == 0 and kind == "B3_ATTENTIF":
                ag_r = _SpyRevisionAgent(ag_r)
            if kind == "B3_ATTENTIF":
                res = play_game(st_r, sc, ag_r, check_invariants=False)
                results.append(res)
                if idx_p == 0:
                    assert ag_r.saw_tentative is True
            else:
                run_step1_ecoute(st_r, sc)
                run_step2_pose_et_revelation(st_r, ag_r)
                run_step3_constructions(st_r, ag_r)
                run_step4a_engagement(st_r, ag_r)
                run_step4b_assaut(st_r)
                run_step5a_accalmie(st_r, ag_r)
                results.append(
                    (
                        compute_final_scoring(st_r),
                        st_r.metrics.w2_revision_rounds,
                        st_r.metrics.w2_revised_moves,
                        st_r.metrics.bga_pauses,
                    )
                )
        assert results[0] == results[1] == results[2], (kind, results)


# =====================================================================
# 3. Double Horizon équitable, Courbe S3 & Drapeaux P2 / P4 / P6
# =====================================================================


def test_s3_double_horizon_courbe_et_drapeaux_sondes_p2_p4_p6() -> None:
    # 1) potential_repousse_score_at_triomphe >= triomphe_snapshot.arbres_debout & courbe monotone
    cfg = GameConfig(
        **JEU_RC5,
        peuples=("M", "R", "O"),
        difficulty="NORMAL",
        continue_after_triomphe=True,
    )
    st = GameState(cfg)
    st.tour = 2
    st.col_sombre = [False, False, False, False, False, True]
    for tid in cfg.active_tiles:
        st.tiles[tid].status = STATUS_EN_REPOUSSE
    st.tiles["#01"].occupants = [0]
    st.tiles["#03"].occupants = [1]
    st.hands[0] -= 1
    st.hands[1] -= 1
    st.rayons[0].parcel(2).arbres_debout = 0
    st.rayons[0].parcel(2).souches = 1
    run_step5a_accalmie(st, make_agent("B3_ATTENTIF", bot_seed=1))
    assert st.triomphe_snapshot is not None
    assert st.potential_repousse_score_at_triomphe is not None
    assert st.potential_repousse_score_at_triomphe >= st.triomphe_snapshot.arbres_debout
    play_game(st, GameScenario.generate(730001), make_agent("B3_ATTENTIF", bot_seed=1), check_invariants=False)
    smp = extract_game_sample(st, 1, 0)
    dh = aggregate_double_horizon_block([smp])
    curve_rule = dh["success_curve"]["rule_triomphe_or_x_pct"]
    curve_strict = dh["success_curve"]["strict_trees_saved_x_pct"]
    keys = [str(x) for x in (50, 55, 60, 65, 70, 75, 80, 85, 90)]
    for k in keys:
        assert curve_strict[k] <= curve_rule[k]
    for k1, k2 in pairwise(keys):
        assert curve_strict[k1] >= curve_strict[k2]
    assert set(dh["triomphe_by_turn_pct"].keys()) == {f"T{i}" for i in range(1, 7)}
    assert "mean_exhausted_sanctuaries_per_game" in dh

    # 2) Nouvelle règle canonique v1.0-rc5 : Veilleurs vs Percées (0 clause d'arbres par rayon)
    st_p2 = GameState(GameConfig(**JEU_RC5, peuples=("M", "R", "H"), difficulty="NORMAL"))
    st_p2.tiles["#01"].status = STATUS_EN_REPOUSSE
    st_p2.tiles["#02"].status = STATUS_EN_REPOUSSE
    st_p2.tiles["#01"].occupants = [0]
    st_p2.tiles["#02"].occupants = [1]
    st_p2.hands[0] -= 1
    st_p2.hands[1] -= 1
    assert check_triomphe_outcome(st_p2) == OUTCOME_TRIOMPHE_EVEIL
    st_p2.rayons[2].jetons_percee.append(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st_p2.rayons[2].jetons_percee.append(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    assert check_triomphe_outcome(st_p2) is None

    # 3) Drapeau P4 : forbid_infiltrer
    st_p4 = GameState(GameConfig(**JEU_RC5, peuples=("M", "R", "O"), difficulty="NORMAL", forbid_infiltrer=True))
    st_p4.rayons[0].parcel(2).defenseurs = [0]
    st_p4.hands[0] = 1
    leg_p4 = list_accalmie_actions(st_p4, 0)
    assert all(a[0] != "INFILTRER" for a in leg_p4)

    # 4) Drapeau P6 : undifferentiated_machines_probe (Bulldozer couche les arbres en souches)
    st_p6 = GameState(
        GameConfig(
            **JEU_RC5,
            peuples=("M", "R", "O"),
            difficulty="NORMAL",
            undifferentiated_machines_probe=True,
        )
    )
    st_p6.rayons[0].bulldozer.pos = 2
    st_p6.rayons[0].bulldozer.track_col = 1
    st_p6.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st_p6.rayons[0].parcel(4).arbres_debout = 3
    st_p6.rayons[0].parcel(4).souches = 0
    # Vérifier sur parcelle non Dernier Rempart (rang 4 < 5)
    run_step4b_assaut(st_p6)
    p4 = st_p6.rayons[0].parcel(4)
    assert p4.arbres_debout == 0 and p4.souches == 3
    assert st_p6.metrics.arbres_couches_en_souches == 3


# =====================================================================
# 4. Capteurs S4 : classification des 4 saveurs & projet ouvert abandonné
# =====================================================================


def test_s4_saveur_decisions_et_rupture_projet_abandonne() -> None:
    assert classify_decision_flavor({"a": 1.00, "b": 1.05}, {"a": 1.0, "b": 1.0})[0] == FLAVOR_COSMETIQUE
    assert classify_decision_flavor({"a": 5.0, "b": 4.0}, {"a": 1.0, "b": 2.0})[0] == FLAVOR_TENTATION
    assert classify_decision_flavor({"a": 5.0, "b": 3.0}, {"a": 5.0, "b": 3.0})[0] == FLAVOR_EVIDENCE
    assert classify_decision_flavor({"a": 5.0, "b": 4.5}, {"a": 5.0, "b": 4.5})[0] == FLAVOR_DILEMME

    # Projet ouvert 1/2 en fin de 2.V2, resté orphelin après 3_CONSTRUCTIONS et jamais bâti
    st_ab = GameState(GameConfig(peuples=("M", "R", "O"), difficulty="NORMAL"))
    st_ab.tour = 2
    st_ab.hands = [2, 2, 2]

    class _SingleOrphanAgent:
        def choose_wave_action(
            self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
        ) -> Action:
            if wave == 2 and obs.observer_seat == 0 and ("TUILE", "#01", False) in legal_actions:
                return ("TUILE", "#01", False)
            return ("FORET", obs.observer_seat, 5, False)

        def choose_oiseaux_die(self, obs: PlayerObservation, piece: Any, dice: tuple[int, int]) -> int:
            return 0

        def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
            return items

        def choose_option(
            self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]
        ) -> Action:
            return options[0]

        def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
            return ("PASSER",)

    ag_o = _SingleOrphanAgent()
    run_step2_pose_et_revelation(st_ab, ag_o)
    run_step3_constructions(st_ab, ag_o)
    run_step5a_accalmie(st_ab, ag_o)
    assert st_ab.tiles["#01"].status == STATUS_A_CONSTRUIRE
    assert st_ab.metrics.tile_first_invest_turn["#01"] == 2
    assert st_ab.metrics.tile_invest_pawns_total["#01"] == 1
    assert st_ab.metrics.orphan_build_pawns == 1
    assert "#01" not in st_ab.metrics.tile_built_turn

    # Vérifier le décompte accalmie PASSER
    apply_accalmie_action(st_ab, 0, ("PASSER",))
    assert st_ab.metrics.accalmie_counts["PASSER"] >= 1


# =====================================================================
# 5. Exécution bout-en-bout & Déterminisme multi-workers de --smoke
# =====================================================================


def test_s5_p2_seul_objectif_du_b3_change() -> None:
    circle = ALL_197_CIRCLES[0]
    reference = _build_agent_for_tag("B3_ATTENTIF", 750000, circle)
    assert isinstance(reference, HeuristicParameterizedAgent)
    assert reference.objective == ObjectiveMode.EQUILIBRE
    for tag, objective in (
        ("B3_CONSERVATION", ObjectiveMode.CONSERVATION_PURE),
        ("B3_PRIORITE_TRIOMPHE", ObjectiveMode.TRIOMPHE_PRIORITAIRE),
    ):
        agent = _build_agent_for_tag(tag, 750000, circle)
        assert isinstance(agent, HeuristicParameterizedAgent)
        assert agent.objective == objective
        assert agent.horizon == reference.horizon
        assert agent.sprint_mode == reference.sprint_mode
        assert agent.tile_build_bonus == reference.tile_build_bonus
        assert agent.weights == reference.weights


def test_s5_smoke_determinisme_multi_workers_et_schema(tmp_path: Path) -> None:
    out1 = tmp_path / "smoke_w1.json"
    out2 = tmp_path / "smoke_w2.json"
    run_campaign("smoke", workers=1, output_path=out1)
    run_campaign("smoke", workers=2, output_path=out2)

    assert out1.stat().st_size < 220_000
    d1 = json.loads(out1.read_text(encoding="utf-8"))
    d2 = json.loads(out2.read_text(encoding="utf-8"))

    # Vérifier les 9 sections exigées
    required = (
        "baseline_double_horizon",
        "photographie_plateau_t1_t7",
        "equite_strates_et_peuples",
        "echelle_bots_et_equipes_mixtes",
        "s3_entonnoir_et_credit_contrefactuel",
        "s4_decisions_pluritours_et_silence",
        "portraits_30_tuiles",
        "matrices_15_frontieres_2x2",
        "sondes_arbitrage_p1_p6",
    )
    for sec in required:
        assert d1.get(sec), sec
    assert len(d1["portraits_30_tuiles"]) == 30
    assert len(d1["matrices_15_frontieres_2x2"]) == 15
    assert d1["schema_version"] == "1.0-rc5-pre-v1-validation-json-v2"
    for ag_k in ("B3_ATTENTIF", "B4_EXPERT"):
        dh_ag = d1["baseline_double_horizon"][ag_k]
        assert set(dh_ag["triomphe_by_turn_pct"].keys()) == {f"T{i}" for i in range(1, 7)}
        for t_k in dh_ag["triomphe_by_turn_pct"]:
            assert set(dh_ag["triomphe_by_turn_pct"][t_k].keys()) == {
                "EVEIL",
                "SOMMEIL",
                "DOUBLE",
                "TOTAL",
            }
        assert "mean_exhausted_sanctuaries_per_game" in dh_ag
    assert "B4_EXPERT_by_peuple" in d1["equite_strates_et_peuples"]
    assert len(d1["equite_strates_et_peuples"]["B4_EXPERT_by_peuple"]) == 6
    photo = d1["photographie_plateau_t1_t7"]
    for ag_k in ("B3_ATTENTIF", "B4_EXPERT"):
        ov = photo[ag_k]["overall"]
        assert set(ov.keys()) == {f"T{i}" for i in range(1, 8)}
        for t_k in ov:
            assert len(ov[t_k]) == 33
    p2 = d1["sondes_arbitrage_p1_p6"]["P2_eveil_sommeil_ablation"]
    for arm in ("BOTH_ENABLED", "NO_TRIOMPHE_7T", "SPRINTEUR_BOTH"):
        assert arm in p2
        assert p2[arm]["n_games"] > 0
        assert set(p2[arm]["triomphe_by_turn_pct"].keys()) == {f"T{i}" for i in range(1, 7)}
        assert "mean_exhausted_sanctuaries_per_game" in p2[arm]
    assert p2["NO_TRIOMPHE_7T"]["triomphe_rate_pct"] == 0.0
    p1 = d1["sondes_arbitrage_p1_p6"]["P1_normal_1_2_vs_difficile_2_3_and_bare_forest"]
    for difficulty, baseline, ref in (
        ("NORMAL", "NORMAL_1_2", "BOTH_ENABLED"),
        ("DIFFICILE", "DIFFICILE_2_3", "BOTH_ENABLED_DIFFICILE"),
    ):
        assert all(p2[ref][key] == value for key, value in p1[baseline].items())
        for objective in ("B3_CONSERVATION", "B3_PRIORITE_TRIOMPHE"):
            arm = f"{objective}_{difficulty}"
            contrast = d1["paired_contrasts"][f"P2_{arm}"]
            assert contrast["reference"] == ref
            assert contrast["variant"] == arm
            assert contrast["n_pairs"] == p2[ref]["n_games"] == p2[arm]["n_games"] > 0
            # Un seul cercle en smoke, avec valeurs de sortie arrondies à quatre décimales.
            for metric, effect in (
                ("official_score_pct", "official_score_pt"),
                ("triomphe_rate_pct", "triomphe_pt"),
                ("t7_score_pct", "t7_score_pt"),
            ):
                delta = p2[arm][metric] - p2[ref][metric]
                assert abs(contrast[effect]["mean"] - delta) < 0.0002
                assert contrast[effect]["ci95_low"] is None
    assert d1["s3_entonnoir_et_credit_contrefactuel"]["funnel_and_ledger"]["conservation_check_machines_ok"] is True
    assert d1["s3_entonnoir_et_credit_contrefactuel"]["funnel_and_ledger"]["conservation_check_palets_ok"] is True

    # Égalité bit-à-bit hors wall_seconds et workers
    for d in (d1, d2):
        d["traceability"].pop("wall_seconds", None)
        d["traceability"].pop("workers", None)
    assert d1 == d2


def test_tambour_used_count_compte_les_poses_pas_les_evictions() -> None:
    from engine.core import resolve_wave_simultaneous
    from engine.regles import compute_final_scoring

    st = GameState(GameConfig(peuples=("M", "R", "H")))
    st.wave = 2
    resolve_wave_simultaneous(st, {2: ("TUILE", "#21", True)}, wave=2)
    st.inc_clause("tambour_evince_simultane", 3)
    st.result = compute_final_scoring(st)
    smp = extract_game_sample(st, 1, 0)
    assert st.metrics.tambour_placed == 1
    assert smp.tambour_used_count == 1

