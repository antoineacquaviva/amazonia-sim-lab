"""Tests unitaires et contrôles de Phase 0 C2 (instruments externes agnostiques aux bots)."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

from bots import make_agent
from campaigns.metrics_s3 import GameSample, extract_game_sample
from engine.assises import ALL_197_CIRCLES
from engine.core import Action, play_game
from engine.rng import BagPiece, GameScenario
from engine.state import GameConfig, GameState, PlayerObservation
from instruments.common import (
    canonical_game_fingerprint,
    make_game_config,
    select_starts,
)
from instruments.poids_interet import (
    STOP_FAMILIES,
    compute_ablation_report,
    probe_game_decision_stakes,
    render_ablation_markdown,
    render_decision_stakes_markdown,
    run_ablation_registry,
    run_decision_stakes_probe,
)
from scripts.labo import main as labo_main

ROOT = Path(__file__).resolve().parent.parent


class _MinimalCustomAgent:
    """Bot minimal hors bots/ vérifiant l'agnostisme complet (aucun attribut privé requis)."""

    def __init__(self, seed: int) -> None:
        self._seed = seed

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        return legal_actions[0]

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        return 0 if dice[0] >= dice[1] else 1

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        return items

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        return options[0]

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return legal_actions[0]


def _make_synthetic_sample(
    circle_id: int,
    *,
    n_players: int,
    difficulty: str = "NORMAL",
    scenario_seed: int = 1,
    bot_seed: int = 1,
    score_off: int = 30,
    score_t7: int = 30,
    bga_per_turn: float = 2.0,
    phys_ops: int = 40,
    turns: int = 7,
    outcome: str = "DECOMPTE_FINAL",
    ray_trees: tuple[int, ...] | None = None,
) -> GameSample:
    from engine.assises import UNIVERSAL_ORDER

    peuples = UNIVERSAL_ORDER[:n_players]
    tot = 11 * n_players
    rays = ray_trees if ray_trees is not None else tuple([score_off // n_players] * n_players)
    return GameSample(
        circle_id=circle_id,
        n_players=n_players,
        peuples=peuples,
        difficulty=difficulty,
        rep_idx=0,
        total_palets=tot,
        official_outcome=outcome,
        official_tour_fin=turns,
        official_score_final=score_off,
        official_arbres_debout=score_off,
        official_souches=0,
        official_ratio_score=score_off / float(tot),
        potential_repousse_score_at_triomphe=None,
        t7_score_final=score_t7,
        t7_arbres_debout=score_t7,
        t7_souches=0,
        t7_palets_retires=tot - score_t7,
        t7_symboles=0,
        t7_conversions_effectives=0,
        t7_symboles_excedentaires=0,
        t7_ratio_score=score_t7 / float(tot),
        t7_min_arbres_par_rayon=min(rays),
        ray_trees_official=rays,
        ray_trees_t7=rays,
        ray_razed_t7=tuple(r == 0 for r in rays),
        bga_pauses=round(bga_per_turn * turns),
        bga_pauses_by_step=(1, 1, 1, 1, 1),
        bga_assaut_pauses=0,
        phys_ops=phys_ops,
        phys_ops_by_step=(8, 8, 8, 8, 8),
        tiles_built=2,
        builds_by_turn=(1, 1, 0, 0, 0, 0, 0),
        tile_built_turn=(),
        tile_rooted_turn=(),
        tile_activations=(),
        tile_bag_entries=(),
        tile_demount_count=(),
        tile_first_invest_turn=(),
        tile_invest_pawns_total=(),
        bga_pauses_by_tile=(),
        draws_patron=0,
        draws_infiltre=0,
        draws_mini_tuile=0,
        draws_machine=10,
        anaconda_captive_turns=0,
        machine_fates=(0,) * 10,
        palet_ledger=(0, 0, 0, 0, 0),
        wave_tile_collisions=(0, 0),
        wave_evicted_pawns=(0, 0),
        wave_tambour_evictions=(0, 0),
        orphan_build_pawns=0,
        w2_revision_rounds=0,
        w2_revised_moves=0,
        accalmie_counts=(0, 0, 0, 0),
        clauses=(),
        is_triomphe=outcome != "DECOMPTE_FINAL",
        strict_trees_saved_pct=100.0 * score_t7 / float(tot),
        t7_score_pct=100.0 * score_t7 / float(tot),
        official_turns=turns,
        bga_pauses_per_turn=bga_per_turn,
        phys_ops_per_turn=float(phys_ops) / float(turns),
        tambour_used_count=0,
        scenario_seed=scenario_seed,
        bot_seed=bot_seed,
    )


def test_instruments_ne_importent_aucun_module_interne_bots() -> None:
    forbidden = ("bots.valuation", "bots.agents", "bots.search", "bots.beliefs")
    for py_file in sorted((ROOT / "instruments").glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                assert not any(
                    node.module == f or node.module.startswith(f + ".") for f in forbidden
                ), f"Import interdit {node.module} dans {py_file}"
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    assert not any(
                        alias.name == f or alias.name.startswith(f + ".") for f in forbidden
                    ), f"Import interdit {alias.name} dans {py_file}"


def test_ablation_alerte_poids_mort_et_calculs() -> None:
    # Cas 1 : coût BGA > 0.02/tour et impact < 0.50 arbre -> ALERTE_POIDS_MORT=True
    refs = [
        _make_synthetic_sample(1, n_players=3, scenario_seed=1, score_off=25, bga_per_turn=2.10, phys_ops=42),
        _make_synthetic_sample(2, n_players=6, scenario_seed=2, score_off=45, bga_per_turn=2.20, phys_ops=50),
    ]
    abls = [
        _make_synthetic_sample(1, n_players=3, scenario_seed=1, score_off=25, bga_per_turn=2.00, phys_ops=40),
        _make_synthetic_sample(2, n_players=6, scenario_seed=2, score_off=45, bga_per_turn=2.10, phys_ops=48),
    ]
    rep = compute_ablation_report(refs, abls, brick_name="brique_lourde")
    assert rep["ALERTE_POIDS_MORT"] is True
    assert abs(rep["cout_procedural"]["delta_arrets_bga_par_tour"] - 0.10) < 1e-6
    assert abs(rep["cout_procedural"]["delta_arrets_bga_par_tour_6j"] - 0.10) < 1e-6
    assert abs(rep["cout_procedural"]["delta_manipulations_par_partie"] - 2.0) < 1e-6
    assert rep["interet_ludique"]["delta_score_officiel_arbres"] == 0.0
    md = render_ablation_markdown(rep)
    assert "ALERTE_POIDS_MORT=True" in md

    # Cas 2 : même coût, mais impact >= 0.50 arbre -> ALERTE_POIDS_MORT=False
    refs_fort = [
        _make_synthetic_sample(1, n_players=3, scenario_seed=1, score_off=26, bga_per_turn=2.10, phys_ops=42),
        _make_synthetic_sample(2, n_players=6, scenario_seed=2, score_off=46, bga_per_turn=2.20, phys_ops=50),
    ]
    rep_fort = compute_ablation_report(refs_fort, abls, brick_name="brique_utile")
    assert rep_fort["ALERTE_POIDS_MORT"] is False
    assert abs(rep_fort["interet_ludique"]["delta_score_officiel_arbres"] - 1.0) < 1e-6

    # Cas 3 : aucun surcoût procédural et pas de règle dédiée -> False
    rep_neutre = compute_ablation_report(abls, abls, brick_name="neutre")
    assert rep_neutre["ALERTE_POIDS_MORT"] is False

    # Cas 4 : règle dédiée sans gain -> True
    rep_dediee = compute_ablation_report(abls, abls, brick_name="regle", dedicated_rule=True)
    assert rep_dediee["ALERTE_POIDS_MORT"] is True


def test_sonde_enjeux_non_contamination_et_agent_custom() -> None:
    circle = ALL_197_CIRCLES[0]
    cfg = make_game_config(circle, "NORMAL", continue_after_triomphe=True)
    sc = GameScenario.generate(20261227)

    # Avec B3_ATTENTIF : empreinte bit-à-bit identique entre sonde OFF et sonde ON
    st_off = GameState(cfg)
    play_game(st_off, sc, make_agent("B3_ATTENTIF", bot_seed=42), check_invariants=False)
    fp_off = canonical_game_fingerprint(st_off)

    st_on = GameState(cfg)
    _, data = probe_game_decision_stakes(
        st_on,
        sc,
        lambda s: make_agent("B3_ATTENTIF", bot_seed=s),
        bot_seed=42,
        sampling_rate=0.5,
        probe_seed=99,
    )
    fp_on = canonical_game_fingerprint(st_on)
    assert fp_on == fp_off
    assert len(data["decisions"]) > 0
    assert len(data["sampled_evals"]) > 0

    # Avec un bot custom minimal hors bots/ (zéro couplage interne)
    st_custom = GameState(cfg)
    _, data_custom = probe_game_decision_stakes(
        st_custom,
        sc,
        _MinimalCustomAgent,
        bot_seed=7,
        sampling_rate=0.25,
        probe_seed=11,
    )
    assert len(data_custom["decisions"]) > 0


def test_smoke_cli_ablation_et_sonde_enjeux(tmp_path: Path, capsys: Any) -> None:
    out_ab = tmp_path / "ablation.json"
    rc = labo_main(
        [
            "ablation",
            "--tuile",
            "#07",
            "--tables",
            "4",
            "--difficulte",
            "NORMAL",
            "--bot",
            "B3_ATTENTIF",
            "--sortie",
            str(out_ab),
        ]
    )
    assert rc == 0
    rep_ab = json.loads(out_ab.read_text(encoding="utf-8"))
    assert rep_ab["schema"] == "c2-ablation-v1"
    assert rep_ab["n_pairs"] == 4
    assert isinstance(rep_ab["ALERTE_POIDS_MORT"], bool)
    assert "Registre d'ablation" in capsys.readouterr().out

    out_se = tmp_path / "sonde_enjeux.json"
    rc2 = labo_main(
        [
            "sonde-enjeux",
            "--tables",
            "4",
            "--difficulte",
            "NORMAL",
            "--bot",
            "B3_ATTENTIF",
            "--taux-echantillonnage",
            "0.2",
            "--sortie",
            str(out_se),
        ]
    )
    assert rc2 == 0
    rep_se = json.loads(out_se.read_text(encoding="utf-8"))
    assert rep_se["schema"] == "c2-sonde-enjeux-v1"
    assert tuple(rep_se["par_famille"].keys()) == STOP_FAMILIES
    md = render_decision_stakes_markdown(rep_se)
    assert "Vrai choix vs Hasard" in md
    assert "Sonde d'enjeu décisionnel" in capsys.readouterr().out


def test_direct_api_ablation_et_sonde_enjeux() -> None:
    rep_ab = run_ablation_registry(
        ref_overrides={},
        ablation_overrides={"forbid_infiltrer": True},
        bot="B3_ATTENTIF",
        n_tables=2,
        difficulties=("NORMAL",),
        base_seed=123,
    )
    assert rep_ab["n_pairs"] == 2
    rep_se = run_decision_stakes_probe(
        bot=_MinimalCustomAgent,
        n_tables=2,
        difficulties=("NORMAL",),
        sampling_rate=0.2,
        base_seed=123,
    )
    assert rep_se["n_games"] == 2
    assert rep_se["bot"] == "custom_agent"
    # Vérifie que select_starts produit des tailles variées
    starts = select_starts(n_tables=8, difficulties=("NORMAL",))
    assert {c.n_players for c, _ in starts} == {3, 4, 5, 6}
    assert isinstance(extract_game_sample(play_game_helper(), 0, 0), GameSample)


def play_game_helper() -> GameState:
    st = GameState(GameConfig(peuples=ALL_197_CIRCLES[0].peuples, continue_after_triomphe=True))
    play_game(st, GameScenario.generate(55), make_agent("B3_ATTENTIF", bot_seed=55), check_invariants=False)
    return st


def test_equilibre_recale_identite_interpolation_extrapolation_et_methode_b() -> None:
    from instruments.equilibre import (
        compare_rescaled_difficulty,
        render_equilibre_markdown,
    )

    # Échantillons synthétiques couvrant 3J et 6J (tous les 6 Peuples présents)
    tn = [
        _make_synthetic_sample(1, n_players=3, difficulty="NORMAL", scenario_seed=1, score_off=25, ray_trees=(9, 8, 8)),
        _make_synthetic_sample(2, n_players=6, difficulty="NORMAL", scenario_seed=2, score_off=48, ray_trees=(8, 8, 8, 8, 8, 8)),
    ]
    td = [
        _make_synthetic_sample(1, n_players=3, difficulty="DIFFICILE", scenario_seed=1, score_off=19, ray_trees=(7, 6, 6)),
        _make_synthetic_sample(2, n_players=6, difficulty="DIFFICILE", scenario_seed=2, score_off=36, ray_trees=(6, 6, 6, 6, 6, 6)),
    ]

    # 1) Identité V == T -> alpha_N=0, alpha_D=1, tous écarts = 0
    rep_id = compare_rescaled_difficulty(tn, td, tn, td)
    assert "note_unique" not in rep_id
    ma_n = rep_id["methode_a_recalage"]["aligne_sur_T_NORMAL"]
    ma_d = rep_id["methode_a_recalage"]["aligne_sur_T_DIFFICILE"]
    assert abs(ma_n["alpha_exact"] - 0.0) < 1e-9
    assert abs(ma_d["alpha_exact"] - 1.0) < 1e-9
    assert ma_n["EXTRAPOLATION_HORS_PLAGE"] is False
    assert ma_d["EXTRAPOLATION_HORS_PLAGE"] is False
    assert ma_n["comparaison"]["score_officiel_arbres"]["ecart_recale"] == 0.0
    assert ma_d["comparaison"]["score_officiel_arbres"]["ecart_recale"] == 0.0

    # 2) Interpolation exacte : V_N = 28/50 (moy=39), V_D = 16/34 (moy=25), T_N moy=36.5 -> alpha in (0, 1)
    vn_interp = [
        _make_synthetic_sample(1, n_players=3, difficulty="NORMAL", scenario_seed=1, score_off=28, ray_trees=(10, 9, 9)),
        _make_synthetic_sample(2, n_players=6, difficulty="NORMAL", scenario_seed=2, score_off=50, ray_trees=(9, 9, 8, 8, 8, 8)),
    ]
    vd_interp = [
        _make_synthetic_sample(1, n_players=3, difficulty="DIFFICILE", scenario_seed=1, score_off=16, ray_trees=(6, 5, 5)),
        _make_synthetic_sample(2, n_players=6, difficulty="DIFFICILE", scenario_seed=2, score_off=34, ray_trees=(6, 6, 6, 6, 5, 5)),
    ]
    rep_int = compare_rescaled_difficulty(tn, td, vn_interp, vd_interp)
    blk_n = rep_int["methode_a_recalage"]["aligne_sur_T_NORMAL"]
    assert 0.0 < blk_n["alpha_exact"] < 1.0
    assert blk_n["EXTRAPOLATION_HORS_PLAGE"] is False
    assert abs(blk_n["comparaison"]["score_officiel_arbres"]["ecart_recale"]) < 1e-4

    # Méthode B : la somme des déformations centrées des Peuples présents est nulle
    mb_n = rep_int["methode_b_differentiel_centre"]["NORMAL"]
    peuple_vals = [v for v in mb_n["deformation_centree_peuples_sur_11"].values() if v is not None]
    assert abs(sum(peuple_vals)) < 1e-3

    # 3) Extrapolation hors plage : V plus faible que T même en NORMAL -> alpha < 0
    vn_ext = [
        _make_synthetic_sample(1, n_players=3, difficulty="NORMAL", scenario_seed=1, score_off=20, ray_trees=(7, 7, 6)),
        _make_synthetic_sample(2, n_players=6, difficulty="NORMAL", scenario_seed=2, score_off=40, ray_trees=(7, 7, 7, 7, 6, 6)),
    ]
    vd_ext = [
        _make_synthetic_sample(1, n_players=3, difficulty="DIFFICILE", scenario_seed=1, score_off=14, ray_trees=(5, 5, 4)),
        _make_synthetic_sample(2, n_players=6, difficulty="DIFFICILE", scenario_seed=2, score_off=30, ray_trees=(5, 5, 5, 5, 5, 5)),
    ]
    extra_prog = {
        "T_NORMAL_DEBUTANT": tn,
        "T_NORMAL_EXPERT": vn_interp,
        "T_DIFFICILE_DEBUTANT": td,
        "T_DIFFICILE_EXPERT": vd_interp,
        "V_NORMAL_DEBUTANT": vn_ext,
        "V_NORMAL_EXPERT": vn_interp,
        "V_DIFFICILE_DEBUTANT": vd_ext,
        "V_DIFFICILE_EXPERT": vd_interp,
    }
    rep_ext = compare_rescaled_difficulty(tn, td, vn_ext, vd_ext, extra_bots_progression=extra_prog)
    blk_ext = rep_ext["methode_a_recalage"]["aligne_sur_T_NORMAL"]
    assert blk_ext["alpha_exact"] < 0.0
    assert blk_ext["EXTRAPOLATION_HORS_PLAGE"] is True
    assert "EXTRAPOLATION_HORS_PLAGE" in blk_ext["avertissement"]
    assert "progression_debutant_expert_arbres" in blk_ext["comparaison"]
    md = render_equilibre_markdown(rep_ext)
    assert "EXTRAPOLATION_HORS_PLAGE" in md
    assert "Progression Déb→Exp" in md


def test_smoke_cli_equilibre_recale(tmp_path: Path, capsys: Any) -> None:
    out_eq = tmp_path / "equilibre.json"
    rc = labo_main(
        [
            "equilibre-recale",
            "--variante",
            "forbid_infiltrer=true",
            "--tables",
            "4",
            "--bot",
            "B3_ATTENTIF",
            "--sortie",
            str(out_eq),
        ]
    )
    assert rc == 0
    rep = json.loads(out_eq.read_text(encoding="utf-8"))
    assert rep["schema"] == "c2-equilibre-recale-v1"
    assert rep["n_pairs_normal"] == 4
    assert rep["n_pairs_difficile"] == 4
    assert "Comparateur recalé à difficulté égale" in capsys.readouterr().out


def test_dramaturgie_tension_rollouts_et_rejeu_tour3(tmp_path: Path, capsys: Any) -> None:
    from instruments.dramaturgie import (
        TENSION_MILESTONES,
        instrument_single_game,
        render_dramaturgie_markdown,
    )

    # Inactif par défaut : dramaturgie sans --sonde-tension ni --rejeu-tour3 -> erreur (code 2)
    assert labo_main(["dramaturgie"]) == 2
    capsys.readouterr()

    # Sonde de tension (6 jalons) + rollouts K=2 + Rejeu Tour 3 (forçé via max_score_ratio=1.0)
    circle = ALL_197_CIRCLES[10]
    cfg = make_game_config(circle, "DIFFICILE", continue_after_triomphe=True)
    sc = GameScenario.generate(20261229)
    st = GameState(cfg)
    _, data = instrument_single_game(
        st,
        sc,
        lambda s: make_agent("B1_DEBUTANT", bot_seed=s),
        bot_seed=19,
        enable_tension=True,
        rollouts_tension=2,
        enable_turn3_replay=True,
        rejeu_a_seeds=4,
        alt_agent_factory=_MinimalCustomAgent,
        max_score_ratio=1.0,
        probe_seed=77,
    )
    seen_jalons = {pt["jalon"] for pt in data["tension"]}
    assert seen_jalons == set(TENSION_MILESTONES)
    assert all("rollout_score_moyen" in pt and "rollout_score_ecart_type" in pt for pt in data["tension"])
    rt3 = data["turn3_replay"]
    assert rt3 is not None
    assert rt3["rejeu_a"]["r_graines"] == 4
    assert rt3["rejeu_a"]["diagnostic"] in (
        "PLATEAU_CONDAMNE_AVANT_T3",
        "ACCIDENT_ASSAUT_T3_T7",
        "ZONE_CRITIQUE_MIXTE",
    )
    assert isinstance(rt3["rejeu_b"]["coeur_sauve"], bool)

    # Smoke CLI sur 4 tables en DIFFICILE
    out_dr = tmp_path / "dramaturgie.json"
    rc = labo_main(
        [
            "dramaturgie",
            "--sonde-tension",
            "--rejeu-tour3",
            "--rejeu-a-graines",
            "4",
            "--bot",
            "B1_DEBUTANT",
            "--bot-alternatif",
            "B4_EXPERT",
            "--tables",
            "4",
            "--difficulte",
            "DIFFICILE",
            "--sortie",
            str(out_dr),
        ]
    )
    assert rc == 0
    rep = json.loads(out_dr.read_text(encoding="utf-8"))
    assert rep["schema"] == "c2-dramaturgie-v1"
    assert len(rep["tension_par_etape"]) > 0
    assert rep["rejeu_tour3"] is not None
    md = render_dramaturgie_markdown(rep)
    assert "Sonde de dramaturgie" in md
    assert "Sonde de dramaturgie" in capsys.readouterr().out


def test_controle2_inertie_stricte_50_parties() -> None:
    from instruments.common import run_game_with_hooks
    from instruments.dramaturgie import instrument_single_game

    starts = select_starts(n_tables=25, difficulties=("NORMAL", "DIFFICILE"))
    assert len(starts) == 50
    for idx, (circle, diff) in enumerate(starts):
        cfg = make_game_config(circle, diff, continue_after_triomphe=True)
        sc = GameScenario.generate(3000 + idx)
        b_seed = 4000 + idx

        st_ref = GameState(cfg)
        play_game(st_ref, sc, make_agent("B3_ATTENTIF", bot_seed=b_seed), check_invariants=False)
        fp_ref = canonical_game_fingerprint(st_ref)

        st_hook = GameState(cfg)
        run_game_with_hooks(
            st_hook, sc, make_agent("B3_ATTENTIF", bot_seed=b_seed), check_invariants=False
        )
        assert canonical_game_fingerprint(st_hook) == fp_ref

        st_off = GameState(cfg)
        instrument_single_game(
            st_off,
            sc,
            lambda s: make_agent("B3_ATTENTIF", bot_seed=s),
            bot_seed=b_seed,
            enable_tension=False,
            rollouts_tension=0,
            enable_turn3_replay=False,
        )
        assert canonical_game_fingerprint(st_off) == fp_ref


def test_controle3_non_contamination_rng_20_parties_simultane() -> None:
    from instruments.common import run_game_with_hooks
    from instruments.dramaturgie import _capture_tension_point, instrument_single_game
    from instruments.poids_interet import _RecordingAgent

    starts = select_starts(n_tables=10, difficulties=("NORMAL", "DIFFICILE"))
    assert len(starts) == 20
    for idx, (circle, diff) in enumerate(starts):
        bot_name = "B1_DEBUTANT" if idx % 2 == 0 else "B3_ATTENTIF"
        cfg = make_game_config(circle, diff, continue_after_triomphe=True)
        sc = GameScenario.generate(5000 + idx)
        b_seed = 6000 + idx

        def _factory(seed: int, name: str = bot_name) -> Any:
            return make_agent(name, bot_seed=seed)

        # 1) Exécution nue (référence)
        st_nu = GameState(cfg)
        play_game(st_nu, sc, _factory(b_seed), check_invariants=False)
        fp_nu = canonical_game_fingerprint(st_nu)

        # 2) Sonde d'enjeu décisionnel active
        st_enjeu = GameState(cfg)
        probe_game_decision_stakes(
            st_enjeu,
            sc,
            _factory,
            bot_seed=b_seed,
            sampling_rate=0.25 if idx < 6 else 0.05,
            probe_seed=88,
        )
        assert canonical_game_fingerprint(st_enjeu) == fp_nu

        # 3) Sonde de tension (K=2 sur 4 parties représentatives, K=0 sur les autres) + rejeu Tour 3
        st_dram = GameState(cfg)
        instrument_single_game(
            st_dram,
            sc,
            _factory,
            bot_seed=b_seed,
            enable_tension=True,
            rollouts_tension=2 if idx < 4 else 0,
            enable_turn3_replay=True,
            rejeu_a_seeds=4,
            alt_agent_factory=lambda s: make_agent("B4_EXPERT", bot_seed=s),
            max_score_ratio=1.0 if idx < 4 else None,
            probe_seed=88,
        )
        assert canonical_game_fingerprint(st_dram) == fp_nu

        # 4) Les 3 sondes actives simultanément dans la même exécution
        st_all = GameState(cfg)
        rec = _RecordingAgent(_factory(b_seed))
        tension_pts: list[dict[str, Any]] = []
        t3_clones: list[GameState] = []

        def _on_start(st: GameState, _rec: Any = rec, _pts: list[dict[str, Any]] = tension_pts, _t3: list[GameState] = t3_clones) -> None:
            if st.tour == 3:
                _t3.append(st.clone())
            _rec.start_turn(st.tour, record_decisions=st.triomphe_snapshot is None)
            if st.triomphe_snapshot is None:
                _pts.append(_capture_tension_point(st, st.tour, "DEBUT_TOUR"))

        def _on_4b(st: GameState, tour: int, _pts: list[dict[str, Any]] = tension_pts) -> None:
            if st.triomphe_snapshot is None or st.triomphe_snapshot.tour_fin == tour:
                _pts.append(_capture_tension_point(st, tour, "APRES_ASSAUT_BILAN"))

        run_game_with_hooks(
            st_all,
            sc,
            rec,  # type: ignore[arg-type]
            on_turn_start=_on_start,
            on_after_step4b=_on_4b,
            check_invariants=False,
        )
        assert canonical_game_fingerprint(st_all) == fp_nu
        assert len(tension_pts) > 0
        assert len(rec.decisions) > 0
