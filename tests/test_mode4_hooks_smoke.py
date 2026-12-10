"""Smoke-tests dédiés aux prises d'accroche du Mode 4 v8.0 (30 tuiles V8-C6-Blanc & 4 Fenêtres + 6 Verbes).

Vérifie que le socle v8.0 préserve l'intégralité du câblage Mode 4 :
1. Sélection des 2*N tuiles actives selon le voisinage autour de la table (MATRICE_PAIRES)
   et gouvernance unitaire par peuple d'origine.
2. Repousse visuelle en frontière (`root_tile_on_frontier` + `apply_repousse_finale` +
   comptabilité `da_arbres_repousse_finale`).
3. Déplacement d'un Rêve (`verb_glisser_reve`) et Inhalation/Sommeil du Patron `R_rep + min(1, N_rep) >= O + 1`.
4. Fenêtre `HOOK_ICONE` (allumage d'icône -> déclenchement custom + inclinaison à 90°).
5. Fenêtres `HOOK_ECLOSION` (Nid Temps 3a) et `HOOK_REVE_PT2` (Rêve défendu Temps 4).
6. Parties complètes Mode 4 couvrant les 30 tuiles actives (`G1..G15`, `R1..R10`, `M1..M5`)
   avec `B0`, `B1`, `B2`, `mem_debt == 0` et `m11_1_violations == 0`.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import engine.effects  # noqa: F401
from bots.bot_b0 import play_game_b0
from bots.heuristic_engine import play_game_b1, play_game_b2
from engine.core_engine import (
    apply_choice,
    resolve_single_machine_attack,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_8,
    HOOK_ECLOSION,
    HOOK_ICONE,
    HOOK_REVE_PT2,
    DecisionRequest,
    EffectHandler,
    GameOver,
    clear_tile_registry,
    get_tile_registration,
    list_registered_tiles,
    register_tile,
    verb_alterer,
    verb_glisser_reve,
    verb_pondre_k,
    verb_semer_au_sac,
)
from engine.state import (
    FACE_DEFINITIF,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_STATUS_NORMAL,
    MATRICE_PAIRES,
    PIEGE_ACTIF,
    STEP_4_3_ESSAIM,
    STEP_4_4_REVES,
    STEP_6_2_BILAN,
    SYNERGY_META,
    TRIG_PIEGEAGE,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

ALL_30_TILES_CIRCLES: tuple[tuple[str, ...], ...] = (
    ("M", "R", "O"),
    ("M", "R", "H", "I"),
    ("M", "R", "O", "H", "E"),
    ("M", "R", "O", "H", "E", "I"),
    ("M", "O", "E", "R", "I", "H"),
    ("M", "E", "R", "H", "O", "I"),
)


@contextmanager
def _temporary_tile_hook(
    slot_id: str, profile: str, hooks: tuple[str, ...], handler: EffectHandler
) -> Iterator[None]:
    """Enregistre temporairement un profil de tuile test et restaure le registre global ensuite."""
    saved = [
        reg
        for sid, prof in list_registered_tiles()
        if (reg := get_tile_registration(sid, prof)) is not None
    ]
    try:
        register_tile(slot_id, profile, hooks=hooks)(handler)
        yield
    finally:
        clear_tile_registry()
        for reg in saved:
            register_tile(reg.slot_id, reg.profile, hooks=reg.hooks)(reg.handler)


def test_panier2_2xn_adjacency_selection_and_unitary_governance() -> None:
    """Sélection des 2*N tuiles actives selon les paires adjacentes et gouvernance par peuple."""
    seen_all_30: set[str] = set()
    for peuples in ALL_30_TILES_CIRCLES:
        n = len(peuples)
        cfg = GameConfig(n_players=n, mode=4, peuples=peuples, exp_seed=7401)
        assert len(cfg.lisiere_slots) == 2 * n
        assert len(set(cfg.lisiere_slots)) == 2 * n

        for idx in range(n):
            p_left = peuples[idx]
            p_right = peuples[(idx + 1) % n]
            expected_pair = MATRICE_PAIRES[f"{p_left}_{p_right}"]
            actual_pair = (cfg.lisiere_slots[2 * idx], cfg.lisiere_slots[2 * idx + 1])
            assert actual_pair == expected_pair
            for tid in actual_pair:
                seen_all_30.add(tid)
                _, origin_peuple, _ = SYNERGY_META[tid]
                assert origin_peuple in (p_left, p_right)
                gov_seat = cfg.seat_of_peuple(origin_peuple)
                assert gov_seat is not None and peuples[gov_seat] == origin_peuple

    expected_30 = (
        {f"G{i}" for i in range(1, 16)}
        | {f"R{i}" for i in range(1, 11)}
        | {f"M{i}" for i in range(1, 6)}
    )
    assert seen_all_30 == expected_30


def test_panier2_souches_and_repousse_finale_v8_0() -> None:
    """Repousse visuelle en frontière ([2] sur G1) au décompte final + `da_arbres_repousse_finale`."""
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=7402, rules_preset="V8_0"
    )
    st = GameState(cfg)
    st.tour = 8
    slot_g1 = st.find_lisiere_slot_by_tile_id("G1")
    assert slot_g1 is not None
    st.set_lisiere_tile_state(slot_g1, LISIERE_CONSTRUCTED, 0)
    st.root_tile_on_frontier(slot_g1)
    st.set_parcel_arbres_souches(0, 2, 0, 2)  # 2 souches sur rayon M (0) -> +2 arbres repoussés
    arbres_avant = st.total_arbres_plateau()

    trk = TelemetryTracker()
    st.step = STEP_6_2_BILAN
    over = step_until_decision(st, telemetry=trk)
    assert isinstance(over, GameOver)
    assert over.cause_fin == CAUSE_TOUR_8
    assert over.score_arbres == arbres_avant + 2
    assert trk.summary().da_arbres_repousse_finale == 2


def test_panier2_tile_driven_reve_advance_and_sommeil_patron_v8_0() -> None:
    """Déplacement d'un Rêve (`verb_glisser_reve`) et fin Sommeil du Patron `R_rep + min(1, N_rep) >= O + 1`."""
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("M", "R", "O", "H"), exp_seed=7403, rules_preset="V8_0"
    )
    st = GameState(cfg)
    st.tour = 4
    st.set_reve_num_at_col(3, 3)
    assert verb_glisser_reve(st, 3, 2) is True
    assert st.get_reve_num_at_col(2) == 3

    # H seul peuple onirique (O_onir = 1) -> O + 1 = 2 Rêves enracinés requis (R3 sur O_H et R1 sur H_M)
    reve_ids = [tid for tid in cfg.lisiere_slots if tid.startswith("R")]
    assert len(reve_ids) == 2
    for rid in reve_ids:
        sl = st.find_lisiere_slot_by_tile_id(rid)
        assert sl is not None
        st.set_lisiere_tile_state(sl, LISIERE_CONSTRUCTED, 0)
        st.root_tile_on_frontier(sl)

    assert st.is_sommeil_victory() is True
    st.step = STEP_6_2_BILAN
    over = step_until_decision(st)
    assert isinstance(over, GameOver)
    assert over.cause_fin == CAUSE_SOMMEIL_PATRON


def test_panier2_window_icone_eclosion_and_reve_pt2_hooks_v8_0() -> None:
    """Vérifie les 3 fenêtres dynamiques V8 (`HOOK_ICONE`, `HOOK_ECLOSION`, `HOOK_REVE_PT2`) et les Verbes."""
    fired: list[str] = []

    def _g1_icone_handler(state: GameState, hook: str, _ctx: dict[str, Any]) -> None:
        fired.append(hook)
        verb_semer_au_sac(state)

    def _m2_eclosion_handler(state: GameState, hook: str, ctx: dict[str, Any]) -> None:
        fired.append(hook)
        verb_pondre_k(state, int(ctx["ray"]), int(ctx["p"]), 1)

    def _r4_reve_handler(state: GameState, hook: str, _ctx: dict[str, Any]) -> None:
        fired.append(hook)
        verb_alterer(state, 0, MACHINE_ABATTEUSE)

    with (
        _temporary_tile_hook("G1", "T_IC", (HOOK_ICONE,), _g1_icone_handler),
        _temporary_tile_hook("M2", "T_EC", (HOOK_ECLOSION,), _m2_eclosion_handler),
        _temporary_tile_hook("R4", "T_RV", (HOOK_REVE_PT2,), _r4_reve_handler),
    ):
        # 1. HOOK_ICONE lors d'un Piégeage en Étape 5
        cfg_g = GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "R", "O", "H"),
            tile_profiles=(("G1", "T_IC"),),
            exp_seed=7405,
            rules_preset="V8_0",
        )
        st_g = GameState(cfg_g)
        st_g.tour = 2
        camp_before = st_g.depot_sabotage_stock
        st_g.set_gardien_at_case(TRIG_PIEGEAGE, 1, tilted=False)
        st_g.set_machine_pos_status(0, MACHINE_ABATTEUSE, 2, MACHINE_STATUS_NORMAL)
        st_g.set_parcel_piege(0, 2, PIEGE_ACTIF)
        resolve_single_machine_attack(st_g, 0, MACHINE_ABATTEUSE, 1)
        while st_g._continuation:
            req = step_until_decision(st_g)
            if isinstance(req, DecisionRequest):
                apply_choice(st_g, req.options[0])
            else:
                break
        assert HOOK_ICONE in fired
        assert st_g.is_gardien_tilted(TRIG_PIEGEAGE) is True
        assert st_g.depot_sabotage_stock == camp_before - 1

        # 2. HOOK_ECLOSION au Temps 3a de l'Étape 4
        cfg_m = GameConfig(
            n_players=4,
            mode=4,
            peuples=("E", "I", "H", "R"),
            tile_profiles=(("M2", "T_EC"),),
            exp_seed=7406,
            rules_preset="V8_0",
        )
        st_m = GameState(cfg_m)
        st_m.tour = 2
        st_m.set_parcel_nid(3, 3, 2)
        st_m.place_defender_foret(1, 0, 3, 3, FACE_DEFINITIF)
        ins_before = sum(
            st_m.get_parcel_insectes(r, p) for r in range(4) for p in range(1, 6)
        )
        st_m.step = STEP_4_3_ESSAIM
        while st_m.step == STEP_4_3_ESSAIM:
            out_m = step_until_decision(st_m)
            if isinstance(out_m, DecisionRequest) and st_m.step == STEP_4_3_ESSAIM:
                apply_choice(st_m, out_m.options[0])
            else:
                break
        ins_after = sum(
            st_m.get_parcel_insectes(r, p) for r in range(4) for p in range(1, 6)
        )
        assert HOOK_ECLOSION in fired
        assert ins_after >= ins_before + 2  # 1 éclosion normale + 1 verb_pondre_k

        # 3. HOOK_REVE_PT2 au Temps 4 de l'Étape 4
        cfg_r = GameConfig(
            n_players=4,
            mode=4,
            peuples=("H", "R", "E", "M"),
            tile_profiles=(("R4", "T_RV"),),
            exp_seed=7407,
            rules_preset="V8_0",
        )
        st_r = GameState(cfg_r)
        st_r.tour = 2
        st_r.set_reve_num_at_col(4, 4)
        st_r.place_defender_reve(0, 0, 4, FACE_DEFINITIF)
        st_r.step = STEP_4_4_REVES
        while st_r.step == STEP_4_4_REVES:
            out_r = step_until_decision(st_r)
            if isinstance(out_r, DecisionRequest) and st_r.step == STEP_4_4_REVES:
                apply_choice(st_r, out_r.options[0])
            else:
                break
        assert HOOK_REVE_PT2 in fired
        assert st_r.has_machine_alteration(0, MACHINE_ABATTEUSE) is True  # Altérée !


def test_panier2_end_to_end_mode4_all_30_tiles_b0_b1_b2() -> None:
    """Smoke bout-en-bout Mode 4 sur 6 tables N=3..6 couvrant les 30 tuiles × B0/B1/B2."""
    for idx, peuples in enumerate(ALL_30_TILES_CIRCLES):
        cfg = GameConfig(
            n_players=len(peuples),
            mode=4,
            peuples=peuples,
            exp_seed=7410 + idx,
            rep_id=0,
            max_revision_passes=1,
        )
        for runner in (play_game_b0, play_game_b1, play_game_b2):
            st = GameState(cfg)
            trk = TelemetryTracker()
            over = runner(st, telemetry=trk)
            assert 1 <= over.tour_fin <= 8
            assert 0.0 <= over.ratio_arbres <= 1.0
            assert trk.summary().mem_debt_score == 0
            assert trk.v80_summary().m11_1_violations == 0
    cfg_m2 = GameConfig(n_players=4, mode=2, peuples=("M", "R", "H", "I"), exp_seed=7420)
    trk_m2 = TelemetryTracker()
    over_m2 = play_game_b2(GameState(cfg_m2), telemetry=trk_m2)
    assert 1 <= over_m2.tour_fin <= 8
    assert trk_m2.summary().mem_debt_score == 0


def test_counterfactual_dilemma_scanner_step2_revision_v8() -> None:
    """Non-régression V8.0 : scan_game_counterfactual_dilemmas gère DEPLACER_REFLEXION en révision 2.2."""
    from bots.surgical_switches import scan_game_counterfactual_dilemmas

    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("H", "E", "M"),
        exp_seed=20261208,
        rep_id=0,
        max_revision_passes=4,
        continue_after_early_victory=True,
    )
    over, scan = scan_game_counterfactual_dilemmas(
        GameState(cfg),
        n_rollouts=2,
        max_decisions_sampled=6,
        gardien_reve_rollouts=1,
    )
    assert 1 <= over.tour_fin <= 8
    assert scan.decisions_evaluated >= 1
