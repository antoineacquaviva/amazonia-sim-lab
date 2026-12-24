"""Lot 1 (labo de mesure) : appariement, marge d'erreur, tuiles non jouées et joueur singulier."""

from __future__ import annotations

from collections import Counter
from typing import Any

import pytest

from bots import MixedTeamAgent, MyopicCoreAgent, SearchReferenceAgent, make_agent
from campaigns.metrics_s3 import (
    MEASURE_JOUEE,
    MEASURE_NON_JOUEE,
    MEASURE_PEU_JOUEE,
    GameSample,
    aggregate_tile_portraits,
    alternating_difficulties,
    paired_score_block,
    simulate_game_sample,
    tile_measure_status,
)
from campaigns.metrics_s4 import _RigidPreRevealAgent, run_flexibility_probe
from campaigns.runner_s5 import (
    _build_agent_for_tag,
    _ladder_paired_section,
    _stratified_circles,
    balanced_focus_peuples,
)
from campaigns.stats import paired_delta_stats
from engine import ALL_197_CIRCLES, ALL_TILE_IDS, UNIVERSAL_ORDER


def test_paired_delta_stats_valeurs_connues() -> None:
    vide = paired_delta_stats([])
    assert vide["n_pairs"] == 0 and vide["delta"] is None and vide["ci95"] is None
    seule = paired_delta_stats([2.5])
    assert seule["delta"] == 2.5 and seule["ci95"] is None and seule["p_value"] is None
    st = paired_delta_stats([1.0, 2.0, 3.0, 0.0, -1.0])
    assert st["n_pairs"] == 5 and st["delta"] == 1.0
    ci = st["ci95"]
    assert isinstance(ci, list)
    lo, hi = ci
    # moyenne 1, écart-type 1.5811, t(0.975, 4) = 2.7764 -> demi-largeur 1.9632
    assert abs(lo - (1.0 - 1.9632)) < 1e-3 and abs(hi - (1.0 + 1.9632)) < 1e-3
    assert st["prob_superiority_pct"] == 70.0  # 3 gains, 1 égalité, 1 perte


def test_tile_measure_status_seuils() -> None:
    assert tile_measure_status(0, 0) == MEASURE_NON_JOUEE
    assert tile_measure_status(0, 192) == MEASURE_NON_JOUEE
    assert tile_measure_status(9, 192) == MEASURE_NON_JOUEE  # 4,7 %
    assert tile_measure_status(10, 192) == MEASURE_PEU_JOUEE  # 5,2 %
    assert tile_measure_status(47, 192) == MEASURE_PEU_JOUEE
    assert tile_measure_status(48, 192) == MEASURE_JOUEE  # 25 %


def test_joueur_singulier_reparti_entre_peuples_dans_chaque_strate() -> None:
    for n in (48, 96):
        circles = _stratified_circles(n)
        diffs = alternating_difficulties(circles)
        focus = balanced_focus_peuples(circles, diffs)
        assert all(f in c.peuples for f, c in zip(focus, circles, strict=True))
        # La difficulté ne dépend plus de la taille de table
        for n_p in (3, 4, 5, 6):
            d_cnt = Counter(d for c, d in zip(circles, diffs, strict=True) if c.n_players == n_p)
            assert abs(d_cnt["NORMAL"] - d_cnt["DIFFICILE"]) <= 1, (n, n_p, d_cnt)
        # Chaque Peuple est le joueur singulier à peu près aussi souvent, à toute taille de table
        counts = Counter(focus)
        assert set(counts) == set(UNIVERSAL_ORDER)
        assert max(counts.values()) - min(counts.values()) <= 2, counts
        for n_p in (4, 5, 6):
            sub = Counter(f for c, f in zip(circles, focus, strict=True) if c.n_players == n_p)
            assert set(sub) == set(UNIVERSAL_ORDER), (n, n_p, sub)
            assert max(sub.values()) - min(sub.values()) <= 1, (n, n_p, sub)
        # Et dans les deux difficultés
        for peuple in UNIVERSAL_ORDER:
            by_d = Counter(d for f, d in zip(focus, diffs, strict=True) if f == peuple)
            assert abs(by_d["NORMAL"] - by_d["DIFFICILE"]) <= 2, (n, peuple, by_d)

    circle = next(c for c in ALL_197_CIRCLES if c.peuples[:3] == ("MAMMIFERES", "REPTILES", "OISEAUX"))
    team = _build_agent_for_tag("WEAK_LINK@REPTILES", 1, circle)
    assert isinstance(team, MixedTeamAgent)
    assert isinstance(team._by_peuple["REPTILES"], MyopicCoreAgent)
    assert isinstance(team._default, SearchReferenceAgent)
    leader = _build_agent_for_tag("LEADER@OISEAUX", 1, circle)
    assert isinstance(leader, MixedTeamAgent)
    assert isinstance(leader._by_peuple["OISEAUX"], SearchReferenceAgent)
    assert isinstance(leader._default, MyopicCoreAgent)


def test_ecarts_apparies_sur_tirages_identiques_seulement() -> None:
    circles = _stratified_circles(8)

    def _play(kind: str, seed_shift: int = 0) -> list[GameSample]:
        return [
            simulate_game_sample(
                c,
                "NORMAL",
                lambda s: make_agent(kind, bot_seed=s),
                scenario_seed=77_000 + i + seed_shift,
                bot_seed=78_000 + i,
                no_defenders_mode=(kind == "B0_FORET_SANS_DEFENSE"),
            )
            for i, c in enumerate(circles)
        ]

    nus = _play("B0_FORET_SANS_DEFENSE")
    b3 = _play("B3_ATTENTIF")
    bloc = paired_score_block(b3, nus)
    attendu = sum(a.t7_score_final - b.t7_score_final for a, b in zip(b3, nus, strict=True)) / 8.0
    assert bloc["n_pairs"] == 8 and abs(bloc["delta_arbres"] - attendu) < 1e-9
    assert bloc["delta_arbres"] > 0.0 and bloc["ci95_arbres"][0] > 0.0
    assert bloc["prob_superiority_pct"] > 90.0
    # Une partie comparée à elle-même : écart nul exact
    meme = paired_score_block(b3, b3)
    assert meme["delta_pt"] == 0.0 and meme["ci95_pt"] == [0.0, 0.0]
    # Tirages différents : aucune paire, donc aucun écart « apparié » fabriqué
    assert paired_score_block(_play("B3_ATTENTIF", seed_shift=1000), nus)["n_pairs"] == 0

    section = _ladder_paired_section(
        {"B0_FORET_SANS_DEFENSE": nus, "B3_ATTENTIF": b3}, {}
    )
    assert section["rungs"] == ["B0_FORET_SANS_DEFENSE", "B3_ATTENTIF"]
    assert section["steps"][0]["n_pairs"] == 8
    assert section["vs_B3_ATTENTIF"]["B0_FORET_SANS_DEFENSE"]["delta_arbres"] == -attendu


def test_portrait_tuile_non_jouee_sans_verdict_statistique() -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 4)

    def _partie(rep: int, neutralisee: frozenset[str] = frozenset()) -> GameSample:
        return simulate_game_sample(
            circle,
            "NORMAL",
            lambda s: make_agent("B1_DEBUTANT", bot_seed=s),
            scenario_seed=81_000 + rep,
            bot_seed=82_000 + rep,
            rep_idx=rep,
            neutralized_tiles=neutralisee,
        )

    normal: dict[tuple[int, int], GameSample] = {}
    neutral: dict[tuple[str, int, int], GameSample] = {}
    for rep in range(3):
        normal[(circle.circle_id, rep)] = _partie(rep)
        for tid in circle.active_tiles:
            neutral[(tid, circle.circle_id, rep)] = _partie(rep, frozenset({tid}))
    portraits = aggregate_tile_portraits(normal, neutral, {}, {})
    assert set(portraits) == set(ALL_TILE_IDS)
    jamais_baties = [
        tid
        for tid in circle.active_tiles
        if not any(tid in dict(s.tile_built_turn) for s in normal.values())
    ]
    assert jamais_baties, "le débutant doit laisser au moins une tuile non bâtie"
    for tid in jamais_baties:
        row = portraits[tid]
        assert row["n_paired"] == 3 and row["measure_status"] == MEASURE_NON_JOUEE
        assert row["delta_text_q_fdr"] is None and row["delta_text_eb_pt"] is None
    # Une tuile absente de la table n'a aucune paire : pas de verdict non plus
    absente = next(t for t in ALL_TILE_IDS if t not in circle.active_tiles)
    assert portraits[absente]["n_paired"] == 0
    assert portraits[absente]["delta_text_q_fdr"] is None


@pytest.fixture(autouse=True)
def _isoler_masque(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        _RigidPreRevealAgent, "_mask_obs", staticmethod(_RigidPreRevealAgent._mask_obs)
    )


def test_la_sonde_de_flexibilite_survit_aux_options_nees_des_jetons_reveles() -> None:
    """Le joueur rigide ne voit pas les jetons révélés : une option qui n'existe que grâce à eux n'arrête plus la sonde.

    Sur ces trois tables et ces graines, la sonde levait « Choix invalide » avant la correction
    (Étouffement de l'Activiste, capture de l'Anaconda) : la répétition du pré-tir s'y est arrêtée.
    """
    cercles = [c for c in ALL_197_CIRCLES if c.circle_id in (2, 23, 52)]
    assert len(cercles) == 3
    res = run_flexibility_probe(cercles, difficulties=("NORMAL", "DIFFICILE"), base_seed=430000, max_events=10_000)
    assert res["n_events"] > 0 and res["total_concertation_decisions"] > 0
    assert 0.0 <= res["pivot_rate_pct"] <= 100.0
    assert "rigid_fallback_decisions" in res and "sequence_length_mismatch_events" in res


def test_le_joueur_rigide_choisit_a_l_aveugle_quand_la_simulation_echoue() -> None:
    class Bute:
        def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
            raise ValueError("Choix invalide")

        def choose_order(self, obs: Any, context: str, items: Any) -> Any:
            raise ValueError("Ordre invalide")

    class Docile:
        def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
            return options[-1]

        def choose_order(self, obs: Any, context: str, items: Any) -> Any:
            return tuple(reversed(items))

    class Observation:  # le masque ne lit que les rayons
        rayons: tuple[Any, ...] = ()

    masque = _RigidPreRevealAgent._mask_obs
    _RigidPreRevealAgent._mask_obs = staticmethod(lambda obs: obs)  # type: ignore[method-assign]
    try:
        options = (("PASSER",), ("ETOUFFER", 1, "BULLDOZER"), ("ETOUFFER", 0, "ABATTEUSE"))
        rigide = _RigidPreRevealAgent(Bute())  # type: ignore[arg-type]
        assert rigide.choose_option(Observation(), "STEP4A2_ACTIVISTE", "#22", options) == ("ETOUFFER", 1, "BULLDOZER")  # type: ignore[arg-type]
        assert rigide.choose_option(Observation(), "X", "#22", (("PASSER",),)) == ("PASSER",)  # type: ignore[arg-type]
        assert rigide.choose_order(Observation(), "X", ("#09", "#06")) == ("#09", "#06")  # type: ignore[arg-type]
        assert rigide.fallback_count == 3
        docile = _RigidPreRevealAgent(Docile())  # type: ignore[arg-type]
        assert docile.choose_option(Observation(), "X", "#22", options) == ("ETOUFFER", 0, "ABATTEUSE")  # type: ignore[arg-type]
        assert docile.choose_order(Observation(), "X", ("#09", "#06")) == ("#06", "#09")  # type: ignore[arg-type]
        assert docile.fallback_count == 0
    finally:
        _RigidPreRevealAgent._mask_obs = masque  # type: ignore[method-assign]
