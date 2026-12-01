"""Tests unitaires et d'invariants pour l'exploration Sandbox `v7.2`.

Couvre exhaustivement :
1. Non-régression stricte des socles `v7.0` et `v7.1` (défauts `GameConfig`, trajectoires et octets d'état).
2. Rappel payant d'une tuile construite en *Repousse* (`repousse_mode="PAID_2DEF"`) :
   - Suppression totale de la *Repousse* gratuite au ménage (`6.1`).
   - Légalité de pose sous paravent : `2` frontières propres au 1er temps (`2.1`), toute frontière (`2N`) au 2nd temps (`2.2`),
     interdiction stricte sur `LISIERE_ROOTED` ou case saturée `2/2`, construction normale sur `LISIERE_UNCONSTRUCTED`.
   - Résolution à l'étape `3.1` selon l'ordre canonique `M, R, H, E, I, O` + arbitrage `DEC_ORDRE_CONSTRUCTION_3_1`
     priorisant le rappel (libérant immédiatement l'icône d'horloge ou le rang de Réglette pour la tuile jumelle).
   - Devenir des Défenseurs : `2` pions couchés *en attente* (`WAITING`) ciblables par `G4` (*Relever*), bonus `3` joueurs
     libérant `1` pion debout en forêt (`DEC_LIBERATION_BATISSEUR_3_1`), pion isolé `1/2` laissé sans effet jusqu'au ménage `6.2`
     (et couché proprement en `WAITING` si un Nid est détruit par Route ou un Gardien renvoyé par `G3`), `mem_debt == 0`.
   - Retrait propre du plateau : Nid rappelé laissant ses Insectes et Défenseurs sur la parcelle ; Rêve rappelé restaurant `T{rang}`,
     conservant `PISTE_BUGS` et couchant *en attente* (`WAITING`) tout Défenseur posé simultanément sur ce Rêve sous paravent fermé ;
     garde anti-faux-positif sur `reveil_attempts` en `2.2` si `2/2` rappellent un Gardien sous le seuil `A + 1`.
3. Dynamiques Rouge / Bleu en *Mode Charge* (`CHARGE_V7_0` vs `CHARGE_SYSTEMATIC` vs `CHARGE_SYSTEMATIC_PURE_ENGRAVED`) :
   - `CHARGE_SYSTEMATIC` : `+1` Rouge sur toute frappe réelle exécutée en *Charge* (Parade classique, Parade avec Insectes,
     Piège personnel, Croc, percée, ou rang forcé en *Charge* par `R8 La Boiúna`), Seuil de la frappe en cours inchangé,
     timing exact **juste avant** l'allumage de l'icône de Piste-horloge (`G6 Le Toucan toco` sur `TRIG_PARADE` refroidissant
     immédiatement ce nouveau Rouge `0 -> 1 Rouge -> 1 Bleu`), et `0` Rouge sur machine Étouffée pré-attaque, garde `G7 Le Tapir`
     sur Route ou frappe dans le vide.
   - `CHARGE_SYSTEMATIC_PURE_ENGRAVED` : Seuil en *Charge* strictement égal au chiffre gravé (jetons Rouges **et** Bleus ignorés
     en *Charge*, mais toujours actifs en *Assaut* et en *Ratissage*).
4. Profil de piste forestière à 5 parcelles `P5_12223` (`1-2-2-2-3`, `10` arbres/joueur, `common_4 == 9`, Bulldozer `p=2`, Abatteuse `p=3`).
5. Exécution complète sans crash et `mem_debt == 0` sur les `6` variantes factorielles `v7.2` × tous les bots (`B0`, `B1`, `B2`, `B2_OPEN`, `B3`),
   invariance pré-clôture du double horizon, et pipeline de campagne de bout en bout dans `tmp_path` (`digest < 35 Ko` + section Markdown `2ter`).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import engine.effects  # noqa: F401
import run_campaign
from bots.belief_and_ticks import resolve_step2_full_with_ticks
from bots.bot_b0 import choose_b0
from bots.bot_b3_rh import choose_b3
from bots.heuristic_engine import (
    choose_b1,
    choose_b2,
    play_game_b2,
    score_target_b1,
    score_target_b2,
)
from bots.human_eval import (
    load_human_traces_jsonl,
    reconstruct_state_from_trace_record,
    record_human_decision_from_state,
)
from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.worker_main import resolve_manifest_plan, run_campaign_manifest
from engine.core_engine import (
    DEC_ENRACINEMENT_6_1,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_LIBERATION_BATISSEUR_3_1,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    apply_choice,
    apply_step2_def1,
    apply_step2_def2,
    compute_parade_seuil,
    list_legal_targets,
    step_until_decision,
)
from engine.primitives import (
    DecisionRequest,
    GameOver,
    prim_partage_info_etat_gardien,
)
from engine.state import (
    BONUS_DRAW_MAX_2D6,
    BONUS_DRAW_NONE,
    CARD_NONE,
    CHARGE_MODE_SYSTEMATIC,
    CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED,
    CHARGE_MODE_V7_0,
    FACE_DEFINITIF,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RETIRED,
    PIEGE_ACTIF,
    PROFIL_PISTE_P4_1233,
    PROFIL_PISTE_P5_12223,
    PROFIL_PISTE_P5_12233,
    RATISSAGE_TACTIQUE_SPEC,
    REPOUSSE_MODE_FREE_6_1,
    REPOUSSE_MODE_PAID_2DEF,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_3_2_REVEAL,
    STEP_5_1_TACTIQUES,
    TILE_R_BASE,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    GameConfig,
    GameState,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker
from scripts_cloud.fuzz_invariants import (
    BoundAttackInvariantTracker,
    _check_board_invariants,
)

V72_PISTES: tuple[str, ...] = (PROFIL_PISTE_P5_12233, PROFIL_PISTE_P5_12223)
V72_CHARGES: tuple[str, ...] = (
    CHARGE_MODE_V7_0,
    CHARGE_MODE_SYSTEMATIC,
    CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED,
)


def _step_all_decisions_recorded(
    state: GameState,
    bot_kind: str,
    *,
    stop_on_early_closure_snap: bool = False,
) -> tuple[GameOver | None, list[tuple[int, int, int, str, Any]], BoundAttackInvariantTracker]:
    """Joue une partie avec `B0`..`B3` en vérifiant `_check_board_invariants` et `mem_debt == 0` à chaque pas."""
    trk = BoundAttackInvariantTracker()
    trace: list[tuple[int, int, int, str, Any]] = []
    steps = 0
    while True:
        steps += 1
        assert steps <= 2500
        out = step_until_decision(state, telemetry=trk)
        _check_board_invariants(
            state,
            pending_decision_type=out.decision_type if isinstance(out, DecisionRequest) else None,
        )
        if stop_on_early_closure_snap and state.post_early_victory:
            assert not trk.violations
            assert trk.summary().mem_debt_score == 0
            return None, trace, trk
        if isinstance(out, GameOver):
            assert not trk.violations
            assert trk.summary().mem_debt_score == 0
            return out, trace, trk

        def _rec(st: GameState, dec: DecisionRequest, ch: Any) -> None:
            trace.append((st.tour, st.step, dec.decideur, dec.decision_type, ch))

        if (
            bot_kind in ("B1", "B2", "B2_OPEN")
            and state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2)
            and out.decision_type in (DEC_HUMAIN_CHAMAN_2_1, DEC_POSE_DEFENSEUR_1, DEC_POSE_DEFENSEUR_2)
        ):
            scorer = score_target_b2 if bot_kind in ("B2", "B2_OPEN") else score_target_b1
            resolve_step2_full_with_ticks(
                state,
                scorer,
                epsilon_base=24.0,
                epsilon_step=12.0,
                telemetry=trk,
                counterfactual_open_paravents=(bot_kind == "B2_OPEN"),
                on_decision=_rec,
            )
            _check_board_invariants(state)
            continue

        if bot_kind == "B0":
            ch = choose_b0(state, out)
        elif bot_kind == "B1":
            ch = choose_b1(state, out)
        elif bot_kind in ("B2", "B2_OPEN"):
            ch = choose_b2(state, out)
        elif bot_kind == "B3":
            ch = choose_b3(
                state,
                out,
                n_determinizations=1,
                max_determinizations=1,
                horizon_turns=1,
                max_candidates=2,
            )
        else:
            raise ValueError(bot_kind)
        _rec(state, out, ch)
        apply_choice(state, ch, telemetry=trk)
        _check_board_invariants(state)


# ---------------------------------------------------------------------------
# 1. Non-régression stricte des socles v7.0 et v7.1
# ---------------------------------------------------------------------------


def test_v7_0_and_v7_1_defaults_strictly_unchanged() -> None:
    cfg_v70 = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"), exp_seed=7001, rep_id=2)
    assert cfg_v70.profil_piste == PROFIL_PISTE_P5_12233
    assert cfg_v70.bonus_draw_mode == BONUS_DRAW_NONE
    assert cfg_v70.repousse_mode == REPOUSSE_MODE_FREE_6_1
    assert cfg_v70.charge_mode == CHARGE_MODE_V7_0
    assert cfg_v70.continue_after_early_victory is False

    st_a = GameState(cfg_v70)
    st_b = GameState(cfg_v70)
    assert play_game_b2(st_a) == play_game_b2(st_b)
    assert st_a.raw_used_bytes() == st_b.raw_used_bytes()

    cfg_v71 = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "O", "H", "E"),
        exp_seed=7101,
        rep_id=1,
        profil_piste=PROFIL_PISTE_P4_1233,
        bonus_draw_mode=BONUS_DRAW_MAX_2D6,
        continue_after_early_victory=True,
    )
    assert cfg_v71.repousse_mode == REPOUSSE_MODE_FREE_6_1
    assert cfg_v71.charge_mode == CHARGE_MODE_V7_0
    st_71_a = GameState(cfg_v71)
    st_71_b = GameState(cfg_v71)
    assert play_game_b2(st_71_a) == play_game_b2(st_71_b)
    assert st_71_a.raw_used_bytes() == st_71_b.raw_used_bytes()


# ---------------------------------------------------------------------------
# 2. Rappel payant en Repousse (PAID_2DEF) : légalité, 3.1, 3J, collisions & orphelins
# ---------------------------------------------------------------------------


def test_paid_repousse_legality_2_1_vs_2_2_and_no_free_6_1() -> None:
    # Cercle 4J ("M", "R", "H", "I") :
    # seat 0 (M) touche frontières 3 (I_M -> slots 6, 7) et 0 (M_R -> slots 0, 1).
    # Les slots 2, 3 (R_H) et 4, 5 (H_I) sont distants pour seat 0 !
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "I"),
        exp_seed=7201,
        rep_id=0,
        repousse_mode=REPOUSSE_MODE_PAID_2DEF,
    )
    st = GameState(cfg)
    step_until_decision(st)
    assert st.step == STEP_2_1_DEF1

    st.set_lisiere_tile_state(0, LISIERE_CONSTRUCTED, 0)
    st.set_lisiere_tile_state(2, LISIERE_CONSTRUCTED, 0)
    st.set_lisiere_tile_state(1, LISIERE_ROOTED, 0)

    t_21_s0 = list_legal_targets(st, 0, is_first_defender=True)
    assert ("LISIERE", 0) in t_21_s0  # frontière propre construite -> légale en 2.1
    assert ("LISIERE", 6) in t_21_s0  # frontière propre non construite -> légale en 2.1
    assert ("LISIERE", 1) not in t_21_s0  # ROOTED -> jamais ciblable
    assert ("LISIERE", 2) not in t_21_s0  # frontière distante -> illégale au 1er temps

    # Au 2nd temps (is_first_defender=False), toute frontière de la table (< 2 Défenseurs) est légale
    t_22_s0 = list_legal_targets(st, 0, is_first_defender=False)
    assert ("LISIERE", 0) in t_22_s0
    assert ("LISIERE", 2) in t_22_s0
    assert ("LISIERE", 1) not in t_22_s0

    # Saturation à 2 Défenseurs -> n'est plus ciblable
    st.place_defender_lisiere_tile(1, 0, 2, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(2, 0, 2, FACE_DEFINITIF)
    t_22_after = list_legal_targets(st, 0, is_first_defender=False)
    assert ("LISIERE", 2) not in t_22_after

    # Vérifier qu'aucune décision DEC_ENRACINEMENT_6_1 n'est jamais émise sur toute une partie PAID_2DEF
    st_full = GameState(
        GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "R", "H", "I"),
            exp_seed=7202,
            rep_id=1,
            bonus_draw_mode=BONUS_DRAW_MAX_2D6,
            repousse_mode=REPOUSSE_MODE_PAID_2DEF,
        )
    )
    _, trace, trk = _step_all_decisions_recorded(st_full, "B2")
    assert all(dtype != DEC_ENRACINEMENT_6_1 for _, _, _, dtype, _ in trace)
    assert trk.summary().mem_debt_score == 0


def test_paid_repousse_3j_liberation_waiting_relever_and_sibling_order() -> None:
    # Cercle 3J ("O", "M", "R") :
    # frontière 0 (O_M) = ("G4", "R2") -> slots 0 ("G4"), 1 ("R2")
    # frontière 1 (M_R) = ("G1", "G10") -> slots 2 ("G1"), 3 ("G10")
    # frontière 2 (R_O) = ("G5", "G6") -> slots 4 ("G5"), 5 ("G6")
    # En 3.1, l'ordre canonique est M, R, O.
    # Si O résout simultanément slot 0 ("G4" déjà construit sur TRIG_PARADE -> RAPPEL)
    # et slot 5 ("G6" non construit -> CONSTRUCTION), B2 doit résoudre le RAPPEL d'abord,
    # libérant TRIG_PARADE pour y poser immédiatement G6, avec bonus 3J sur chacun !
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("O", "M", "R"),
        exp_seed=7210,
        rep_id=0,
        repousse_mode=REPOUSSE_MODE_PAID_2DEF,
    )
    st = GameState(cfg)
    trk = BoundAttackInvariantTracker()
    st.step = STEP_3_1_CONSTRUCT
    st.paravents_ouverts = False
    for s in range(3):
        st.set_player_hand(s, st.draw_next_machine_card(), 2, 2, 2, 0)

    # G4 est actuellement sur TRIG_PARADE (case 5), slot 0 = LISIERE_CONSTRUCTED
    st.set_gardien_at_case(TRIG_PARADE, 4, False)
    st.set_lisiere_tile_state(0, LISIERE_CONSTRUCTED, 0)
    st.place_defender_lisiere_tile(0, 0, 0, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(1, 0, 0, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(0, 1, 5, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(2, 0, 5, FACE_DEFINITIF)
    st.place_defender_foret(1, 1, 1, 2, FACE_DEFINITIF)
    st.place_defender_foret(2, 1, 2, 2, FACE_DEFINITIF)

    # 1re décision : O choisit l'ordre entre slot 0 (rappel G4) et slot 5 (construction G6)
    dec1 = step_until_decision(st, telemetry=trk)
    assert isinstance(dec1, DecisionRequest)
    assert dec1.decision_type == DEC_ORDRE_CONSTRUCTION_3_1
    assert set(dec1.options) == {0, 5}
    pick_order = choose_b2(st, dec1)
    assert pick_order == 0  # Le rappel passe en premier !
    apply_choice(st, pick_order, telemetry=trk)

    dec_lib_recall = step_until_decision(st, telemetry=trk)
    assert isinstance(dec_lib_recall, DecisionRequest)
    assert dec_lib_recall.decision_type == DEC_LIBERATION_BATISSEUR_3_1
    # G4 a bien été retiré de TRIG_PARADE lors de l'exécution du rappel !
    assert st.get_gardien_at_case(TRIG_PARADE)[0] == 0
    lib_opts = [
        opt for opt in dec_lib_recall.options if opt[0] == 0 and opt[1] == 0 and opt[2] == 0 and opt[3] == 2
    ]
    assert lib_opts
    apply_choice(st, lib_opts[0], telemetry=trk)

    # 2e résolution d'O : construction de G6 (slot 5) -> TRIG_PARADE (libérée par G4 !) accueille directement G6
    # sans débordement, puis demande sa libération 3J !
    dec_lib_build = step_until_decision(st, telemetry=trk)
    assert isinstance(dec_lib_build, DecisionRequest)
    assert dec_lib_build.decision_type == DEC_LIBERATION_BATISSEUR_3_1
    assert st.get_lisiere_tile_state(0) == (LISIERE_ROOTED, 0)
    assert st.get_gardien_at_case(TRIG_PARADE) == (6, False)
    assert st.decode_def_loc(st.get_player_def_loc_raw(1, 0))[0] == "WAITING"
    assert (1, 0) in st.list_couche_defenders(
        include_foret=False, include_reve=False, include_waiting=True, include_route=False
    )
    assert trk.repousse_recall_completed == 1
    assert trk.repousse_recall_gardiens == 1
    apply_choice(st, dec_lib_build.options[0], telemetry=trk)
    out_next = step_until_decision(st, telemetry=trk)
    _check_board_invariants(
        st,
        pending_decision_type=out_next.decision_type if isinstance(out_next, DecisionRequest) else None,
    )
    assert st.get_gardien_at_case(TRIG_PARADE)[0] == 6
    assert not trk.violations


def test_paid_repousse_nid_insects_reve_collision_and_orphan_edge_cases() -> None:
    # Cercle 4J ("M", "H", "I", "E") :
    # frontière 0 (M_H) = ("G7", "R3") -> slot 1 = "R3"
    # frontière 1 (H_I) = ("R6", "M4") -> slot 3 = "M4"
    # frontière 2 (I_E) = ("M5", "R10") -> slot 4 = "M5"
    # frontière 3 (E_M) = ("R7", "G8") -> slot 7 = "G8"
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "H", "I", "E"),
        exp_seed=7220,
        rep_id=0,
        repousse_mode=REPOUSSE_MODE_PAID_2DEF,
    )
    st = GameState(cfg)
    trk = BoundAttackInvariantTracker()
    st.step = STEP_3_1_CONSTRUCT
    st.paravents_ouverts = False
    for s in range(4):
        st.set_player_hand(s, st.draw_next_machine_card(), 2, 2, 2, 0)

    # 1. R3 construit au rang 2 (index 1) avec 1 Bug sur ce rang, et un Défenseur allié (seat 3, def 0)
    #    posé simultanément sur R3 sous paravent fermé ! Deux autres Défenseurs rappellent slot 1 (R3).
    st.set_tactique_at_rank(1, TILE_R_BASE + 3)
    st.set_bugs_at_case(2, 1)
    st.set_lisiere_tile_state(1, LISIERE_CONSTRUCTED, 0)
    st.place_defender_reve_activation(3, 2, FACE_DEFINITIF, def_idx=0)
    st.place_defender_lisiere_tile(0, 0, 1, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(1, 0, 1, FACE_DEFINITIF)

    # 2. Nid M4 construit sur (ray=2, p=4) avec 2 Insectes et 1 Défenseur debout (seat 2, def 0).
    #    Deux autres Défenseurs rappellent slot 3 (M4).
    st.set_parcel_nid(2, 4, 4, active_ce_tour=False)
    st.set_parcel_insectes(2, 4, 2)
    st.set_lisiere_tile_state(3, LISIERE_CONSTRUCTED, 0)
    st.place_defender_foret(2, 0, 2, 4, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(1, 1, 3, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(2, 1, 3, FACE_DEFINITIF)

    # 3. Défenseur orphelin 1/2 (seat 0, def 1) sur slot 7 ("G8" construit en case 3),
    #    et Défenseur orphelin 1/2 (seat 3, def 1) sur slot 4 ("M5" construit sur ray=3, p=1).
    st.set_gardien_at_case(TRIG_INSECTE, 8, False)
    st.set_lisiere_tile_state(7, LISIERE_CONSTRUCTED, 0)
    st.place_defender_lisiere_tile(0, 1, 7, FACE_DEFINITIF)

    st.set_parcel_nid(3, 1, 5, active_ce_tour=False)
    st.set_lisiere_tile_state(4, LISIERE_CONSTRUCTED, 0)
    st.place_defender_lisiere_tile(3, 1, 4, FACE_DEFINITIF)

    out = step_until_decision(st, telemetry=trk)
    _check_board_invariants(
        st, pending_decision_type=out.decision_type if isinstance(out, DecisionRequest) else None
    )

    # Vérifications R3 rappelé + collision simultanée gérée sans dette mémoire :
    assert st.get_lisiere_tile_state(1) == (LISIERE_ROOTED, 0)
    assert st.get_tactique_at_rank(1) == 2  # T2 restaurée !
    assert st.get_bugs_at_case(2) == 1  # PISTE_BUGS intacte !
    assert st.count_reve_activation_defenders_at_case(2) == 0
    assert st.decode_def_loc(st.get_player_def_loc_raw(3, 0))[0] == "WAITING"
    assert trk.repousse_recall_reves == 1
    assert trk.repousse_recall_reve_collisions == 1

    # Vérifications M4 rappelé : Nid retiré, mais Insectes (2) et Défenseur (1) intacts sur (2, 4) !
    assert st.get_lisiere_tile_state(3) == (LISIERE_ROOTED, 0)
    assert st.get_parcel_nid(2, 4) == (0, False)
    assert st.get_parcel_insectes(2, 4) == 2
    assert st.get_parcel_defenseurs(2, 4) == 1
    assert trk.repousse_recall_nids == 1

    # Vérifications orphelins 1/2 : G8 et M5 restent construits, 2 orphelins comptés
    assert trk.repousse_recall_completed == 2
    assert trk.repousse_recall_orphans == 2
    assert st.get_lisiere_tile_state(7) == (LISIERE_CONSTRUCTED, 1)
    assert st.get_lisiere_tile_state(4) == (LISIERE_CONSTRUCTED, 1)

    # Cas limite physique : si G8 est renvoyé en lisière (RETURN_GARDIEN_TO_LISIERE),
    # l'orphelin 1/2 (seat 0, def 1) est proprement couché en WAITING avant remise à UNCONSTRUCTED !
    prim_partage_info_etat_gardien(st, "RETURN_GARDIEN_TO_LISIERE", case_1_6=TRIG_INSECTE)
    assert st.get_lisiere_tile_state(7) == (LISIERE_UNCONSTRUCTED, 0)
    assert st.decode_def_loc(st.get_player_def_loc_raw(0, 1))[0] == "WAITING"
    _check_board_invariants(
        st, pending_decision_type=out.decision_type if isinstance(out, DecisionRequest) else None
    )
    assert not trk.violations


def test_eveil_attempt_guard_subtracts_recalled_gardiens_in_2_2() -> None:
    # Tour 5, table à A=1 Animal sauvage ("M", "H", "I") -> seuil d'Éveil = A + 1 = 2 Gardiens.
    # 2 Gardiens sont en piste en fin de 2.2, mais 2 Défenseurs rappellent l'un d'eux -> 1 seul Gardien en 3.1 !
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "H", "I"),
        exp_seed=7230,
        rep_id=0,
        repousse_mode=REPOUSSE_MODE_PAID_2DEF,
    )
    st = GameState(cfg)
    trk = TelemetryTracker()
    st.tour = 5
    st.step = STEP_2_2_DEF2
    for s in range(3):
        st.set_player_hand(s, machine_card_code(s, MACHINE_BULLDOZER), 2, 2, 2, 0)
    st.set_gardien_at_case(TRIG_PARADE, 7, False)  # G7 (slot 0 de M_H)
    st.set_gardien_at_case(TRIG_ALERTE, 15, False)  # G15
    st.set_lisiere_tile_state(0, LISIERE_CONSTRUCTED, 0)
    apply_step2_def1(st, 0, ("LISIERE", 0))
    apply_step2_def2(st, 1, ("POSER_REFLEXION", ("LISIERE", 0)))
    apply_step2_def1(st, 1, ("FORET", 1, 2))
    apply_step2_def1(st, 2, ("FORET", 2, 2))
    apply_step2_def2(st, 0, ("POSER_REFLEXION", ("FORET", 0, 2)))
    apply_step2_def2(st, 2, ("POSER_REFLEXION", ("FORET", 2, 3)))

    step_until_decision(st, telemetry=trk)
    assert trk.reveil_attempts == 0  # Pas de fausse tentative d'Éveil puisque G7 est rappelé en 3.1 !


# ---------------------------------------------------------------------------
# 3. Dynamiques Rouge / Bleu en Mode Charge (V7_0 / SYSTEMATIC / PURE_ENGRAVED)
# ---------------------------------------------------------------------------


def test_charge_systematic_timing_before_clock_icon_with_g6_cool() -> None:
    """Vérifie le timing exact : en Charge systématique, une frappe réelle parée pose +1 Rouge
    JUSTE AVANT d'allumer TRIG_PARADE, permettant à G6 Le Toucan toco de le refroidir aussitôt en Bleu !
    """
    results: dict[str, tuple[int, int]] = {}
    for chg_mode in (CHARGE_MODE_V7_0, CHARGE_MODE_SYSTEMATIC):
        cfg = GameConfig(
            n_players=3,
            mode=4,
            peuples=("O", "R", "H"),
            exp_seed=7240,
            rep_id=0,
            charge_mode=chg_mode,
        )
        st = GameState(cfg)
        trk = BoundAttackInvariantTracker()
        st.tour = 1  # Acte 1 -> rang 1 est en Mode Charge (1/4 = SUR_PLACE)
        st.step = STEP_3_2_REVEAL
        st.paravents_ouverts = False

        st.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
        st.set_machine_tokens(0, MACHINE_BULLDOZER, 0, 0)
        st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
        for r_other in (1, 2):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                st.set_machine_pos_status(r_other, mt, 0, MACHINE_STATUS_RETIRED)

        st.set_gardien_at_case(TRIG_PARADE, 6, False)
        st.place_defender_foret(0, 0, 0, 1, FACE_DEFINITIF)

        st.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 1, 1, 1, 0)
        st.set_player_hand(1, CARD_NONE, 0, 0, 0, 0)
        st.set_player_hand(2, CARD_NONE, 0, 0, 0, 0)

        out = step_until_decision(st, telemetry=trk)
        while st.tour == 1 and not isinstance(out, GameOver):
            apply_choice(st, choose_b2(st, out), telemetry=trk)
            out = step_until_decision(st, telemetry=trk)

        results[chg_mode] = st.get_machine_tokens(0, MACHINE_BULLDOZER)
        assert not trk.violations

    assert results[CHARGE_MODE_V7_0] == (0, 0)
    assert results[CHARGE_MODE_SYSTEMATIC] == (0, 1)


def test_charge_systematic_traps_void_etouffee_route_guard_and_pure_engraved_seuil() -> None:
    # 1. Vérification directe de compute_parade_seuil : CHARGE_SYSTEMATIC vs CHARGE_SYSTEMATIC_PURE_ENGRAVED
    for cm in (CHARGE_MODE_V7_0, CHARGE_MODE_SYSTEMATIC, CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED):
        cfg_cm = GameConfig(n_players=3, mode=4, peuples=("M", "R", "H"), charge_mode=cm)
        st = GameState(cfg_cm)
        st.tour = 1  # Acte 1 : rang 1 = Charge, rang 4 = Assaut
        # Parcelle p=4 sur P5_12233 : chiffre gravé = 3. Machine avec 1 Rouge et 2 Bleus.
        st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 4, MACHINE_STATUS_NORMAL)
        st.set_machine_tokens(0, MACHINE_ABATTEUSE, 1, 2)
        s_charge = compute_parade_seuil(st, 0, MACHINE_ABATTEUSE, 4, cfg_cm.tactique_spec(1))
        s_assaut = compute_parade_seuil(st, 0, MACHINE_ABATTEUSE, 4, cfg_cm.tactique_spec(4))
        s_rat = compute_parade_seuil(
            st, 0, MACHINE_ABATTEUSE, 4, RATISSAGE_TACTIQUE_SPEC, is_ratissage=True
        )
        if cm == CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED:
            # En Charge : chiffre gravé pur (3), Rouges ET Bleus ignorés !
            assert s_charge == 3
        else:
            # En Charge standard / systématique : Rouges ignorés, Bleus comptés -2 -> 3 - 2 = 1
            assert s_charge == 1
        # En Assaut et en Ratissage : 3 + 1 Rouge - 2 Bleus = 2 dans tous les modes !
        assert s_assaut == 2
        assert s_rat == 2

    # 2. Piège personnel en Charge systématique -> +1 Rouge gagné ; Frappe dans le vide -> 0 Rouge ; Étouffée -> 0 Rouge
    cfg_sys = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "R", "H"),
        exp_seed=7245,
        rep_id=0,
        charge_mode=CHARGE_MODE_SYSTEMATIC,
    )
    st_trap = GameState(cfg_sys)
    trk_trap = TelemetryTracker()
    st_trap.tour = 1
    st_trap.step = STEP_3_2_REVEAL
    st_trap.paravents_ouverts = False
    st_trap.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st_trap.set_parcel_piege(0, 2, PIEGE_ACTIF)
    st_trap.set_machine_pos_status(1, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    st_trap.set_machine_pos_status(2, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st_trap.set_machine_alteration(2, MACHINE_BULLDOZER, True)
    for r_i in range(3):
        st_trap.set_machine_pos_status(r_i, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)

    st_trap.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 1, 1, 1, 0)
    st_trap.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 2, 2, 0)
    st_trap.set_player_hand(2, machine_card_code(2, MACHINE_BULLDOZER), 1, 1, 1, 0)

    out_t = step_until_decision(st_trap, telemetry=trk_trap)
    while st_trap.tour == 1 and not isinstance(out_t, GameOver):
        apply_choice(st_trap, choose_b0(st_trap, out_t), telemetry=trk_trap)
        out_t = step_until_decision(st_trap, telemetry=trk_trap)

    assert st_trap.get_machine_tokens(0, MACHINE_BULLDOZER) == (1, 0)  # Piégée -> +1 Rouge !
    assert st_trap.get_machine_tokens(1, MACHINE_BULLDOZER) == (0, 0)  # Vide -> 0 Rouge !
    assert st_trap.get_machine_tokens(2, MACHINE_BULLDOZER) == (0, 0)  # Étouffée -> 0 Rouge !

    # 3. Garde sur Route de G7 Le Tapir -> annule la frappe AVANT exécution -> 0 Rouge gagné !
    cfg_g7 = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "H", "R"),
        exp_seed=7246,
        rep_id=0,
        charge_mode=CHARGE_MODE_SYSTEMATIC,
    )
    st_g7 = GameState(cfg_g7)
    trk_g7 = TelemetryTracker()
    st_g7.tour = 1
    st_g7.step = STEP_5_1_TACTIQUES
    st_g7.paravents_ouverts = True
    # (0, 2) est une Route avec 1 Défenseur debout en garde G7 ; Bulldozer r=0 en p=3 frappe DERRIERE (rang 2 -> cible p=1)
    st_g7.set_gardien_at_case(TRIG_ALERTE, 7, False)
    st_g7.set_parcel_arbres_souches(0, 2, 0, 0)
    st_g7.place_defender_route_standing(0, 0, 0, 2)
    st_g7.set_machine_pos_status(0, MACHINE_BULLDOZER, 3, MACHINE_STATUS_NORMAL)
    st_g7.set_machine_pos_status(0, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    for r_o in (1, 2):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            st_g7.set_machine_pos_status(r_o, mt, 0, MACHINE_STATUS_RETIRED)
    st_g7.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 2, 2, 2, 2)
    st_g7.set_player_hand(1, CARD_NONE, 0, 0, 0, 0)
    st_g7.set_player_hand(2, CARD_NONE, 0, 0, 0, 0)

    out_g7 = step_until_decision(st_g7, telemetry=trk_g7)
    while st_g7.tour == 1 and not isinstance(out_g7, GameOver):
        apply_choice(st_g7, choose_b0(st_g7, out_g7), telemetry=trk_g7)
        out_g7 = step_until_decision(st_g7, telemetry=trk_g7)

    assert trk_g7.bourbier_blocks == 1
    assert st_g7.get_machine_tokens(0, MACHINE_BULLDOZER) == (0, 0)  # 0 Rouge sur garde G7 !


# ---------------------------------------------------------------------------
# 4. Profil de piste forestière à 5 parcelles P5_12223 (1-2-2-2-3, 10 arbres/J)
# ---------------------------------------------------------------------------


def test_profil_piste_p5_12223_setup_thresholds_and_ratissage() -> None:
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "I"),
        exp_seed=7250,
        rep_id=0,
        profil_piste=PROFIL_PISTE_P5_12223,
        bonus_draw_mode=BONUS_DRAW_MAX_2D6,
        repousse_mode=REPOUSSE_MODE_PAID_2DEF,
        charge_mode=CHARGE_MODE_SYSTEMATIC,
    )
    assert cfg.dotation_arbres == (1, 2, 2, 2, 3)
    assert cfg.p_max == 5
    assert cfg.init_trees_per_ray == 10
    assert cfg.common_4_init_trees_per_ray == 9
    assert [cfg.seuil_base_parcel(p) for p in range(1, 6)] == [1, 2, 2, 2, 3]

    st = GameState(cfg)
    assert st.total_arbres_plateau() == 40
    for r in range(4):
        assert [st.get_parcel_arbres(r, p) for p in range(1, 6)] == [1, 2, 2, 2, 3]
        assert st.get_machine_pos_status(r, MACHINE_BULLDOZER)[:2] == (2, MACHINE_STATUS_NORMAL)
        assert st.get_machine_pos_status(r, MACHINE_ABATTEUSE)[:2] == (3, MACHINE_STATUS_NORMAL)

    # Vérifier l'aller-retour de sérialisation human_trace_1.0 avec tous les nouveaux champs v7.2
    step_until_decision(st)
    legal_0 = list_legal_targets(st, 0, is_first_defender=True)
    rec = record_human_decision_from_state(
        st, 0, legal_0[0], game_id="test_v72_trace", decision_id=1
    )
    assert rec.config["profil_piste"] == PROFIL_PISTE_P5_12223
    assert rec.config["bonus_draw_mode"] == BONUS_DRAW_MAX_2D6
    assert rec.config["repousse_mode"] == REPOUSSE_MODE_PAID_2DEF
    assert rec.config["charge_mode"] == CHARGE_MODE_SYSTEMATIC
    st_rebuilt = reconstruct_state_from_trace_record(rec)
    assert st_rebuilt.cfg.profil_piste == PROFIL_PISTE_P5_12223
    assert st_rebuilt.cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF
    assert st_rebuilt.cfg.charge_mode == CHARGE_MODE_SYSTEMATIC


# ---------------------------------------------------------------------------
# 5. Grille factorielle 2x3 sur B0..B3, double horizon et pipeline de campagne
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("piste", V72_PISTES)
@pytest.mark.parametrize("charge_m", V72_CHARGES)
def test_all_6_v7_2_variants_zero_debt_across_all_bots(piste: str, charge_m: str) -> None:
    peuples_by_bot: dict[str, tuple[str, ...]] = {
        "B0": ("M", "R", "H"),
        "B1": ("M", "O", "H", "I"),
        "B2": ("M", "R", "O", "H", "I"),
        "B2_OPEN": ("H", "E", "I"),
    }
    if charge_m == CHARGE_MODE_SYSTEMATIC:
        # B3 (MCTS sous CPython) testé sur les 2 pistes P5_12233 et P5_12223 en cible nominale v7.2
        peuples_by_bot["B3"] = ("M", "R", "O")
    for idx_b, (bot_k, peuples) in enumerate(peuples_by_bot.items()):
        cfg = GameConfig(
            n_players=len(peuples),
            mode=4,
            peuples=peuples,
            exp_seed=7260 + idx_b,
            rep_id=idx_b,
            profil_piste=piste,
            bonus_draw_mode=BONUS_DRAW_MAX_2D6,
            repousse_mode=REPOUSSE_MODE_PAID_2DEF,
            charge_mode=charge_m,
            continue_after_early_victory=True,
        )
        st = GameState(cfg)
        res, _, trk = _step_all_decisions_recorded(st, bot_k)
        assert isinstance(res, GameOver)
        assert res.tour_fin == 8
        assert trk.summary().mem_debt_score == 0
        assert trk.trees_cut_act1 >= 0
        assert trk.trees_cut_act2 >= 0
        assert sum(trk.repousse_recall_completed_by_turn) == trk.repousse_recall_completed
        assert sum(trk.repousse_recall_orphans_by_turn) == trk.repousse_recall_orphans


@pytest.mark.parametrize("bot_k", ["B0", "B1", "B2", "B3"])
def test_v7_2_dual_horizon_pre_closure_trajectory_invariance(bot_k: str) -> None:
    """Vérifie que `continue_after_early_victory=True` ne modifie strictement AUCUNE décision
    avant la clôture anticipée (Sommeil / Éveil) sur le socle nominal `v7.2`.
    """
    base_kw: dict[str, Any] = {
        "n_players": 3,
        "mode": 4,
        "peuples": ("M", "O", "H"),
        "exp_seed": 7280,
        "profil_piste": PROFIL_PISTE_P5_12233,
        "bonus_draw_mode": BONUS_DRAW_MAX_2D6,
        "repousse_mode": REPOUSSE_MODE_PAID_2DEF,
        "charge_mode": CHARGE_MODE_SYSTEMATIC,
    }
    max_reps = 2 if bot_k == "B3" else 5
    found_early = False
    for rep in range(max_reps):
        st_stop = GameState(GameConfig(**base_kw, rep_id=rep, continue_after_early_victory=False))
        res_stop, tr_stop, _ = _step_all_decisions_recorded(st_stop, bot_k)
        assert isinstance(res_stop, GameOver)
        if res_stop.tour_fin < 8:
            found_early = True
            st_cont = GameState(GameConfig(**base_kw, rep_id=rep, continue_after_early_victory=True))
            _, tr_cont_pre, trk_cont = _step_all_decisions_recorded(
                st_cont, bot_k, stop_on_early_closure_snap=True
            )
            assert tr_cont_pre == tr_stop
            ed_snap = trk_cont.edited_horizon
            assert ed_snap is not None
            assert ed_snap.score_arbres == res_stop.score_arbres
            assert ed_snap.cause_fin == res_stop.cause_fin
            assert ed_snap.tour_fin == res_stop.tour_fin
            break
    if bot_k != "B0":
        assert found_early


def test_v7_2_campaign_pipeline_end_to_end_tmp_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest: dict[str, Any] = {
        "schema_version": "7.0.0",
        "campaign_name": "test_v72_e2e_tmp",
        "description": "Validation pipeline v7.2 2x3 double horizon isolée dans tmp_path",
        "mode": 4,
        "seed": 7299,
        "player_counts": [3],
        "base_instance": {"bundle_id": "STANDARD_A", "peuples_cercle": ["M", "O", "H"]},
        "games_per_configuration": 1,
        "bots": ["B2", "B3"],
        "bonus_draw_mode": "MAX_2D6",
        "repousse_mode": "PAID_2DEF",
        "profil_pistes": ["P5_12233", "P5_12223"],
        "charge_modes": [
            "CHARGE_V7_0",
            "CHARGE_SYSTEMATIC",
            "CHARGE_SYSTEMATIC_PURE_ENGRAVED",
        ],
        "continue_after_early_victory": True,
        "reference_variant_id": "P5_12233__CHARGE_V7_0",
        "b3_config": {
            "reps_cap_per_table": 1,
            "n_determinizations": 1,
            "max_determinizations": 1,
            "max_candidates": 2,
            "horizon_turns": 1,
        },
        "extract_remarkable_traces": {"enabled": True, "max_games": 1},
        "report_output": {"executive_max_bytes": 34000},
    }
    manifest_path = tmp_path / "test_v72_e2e_tmp.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    plan = resolve_manifest_plan(manifest)
    assert len(plan["profile_variants"]) == 6
    assert [v["variant_id"] for v in plan["profile_variants"]] == [
        "P5_12233__CHARGE_V7_0",
        "P5_12233__CHARGE_SYSTEMATIC",
        "P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED",
        "P5_12223__CHARGE_V7_0",
        "P5_12223__CHARGE_SYSTEMATIC",
        "P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED",
    ]

    shards_dir = tmp_path / "shards"
    shards_dir.mkdir()
    rc = run_campaign_manifest(
        manifest_source=str(manifest_path),
        task_index=0,
        task_count=1,
        workers=1,
        local_out_dir=str(shards_dir),
    )
    assert rc == 0

    monkeypatch.setattr(run_campaign, "DATA_DIGESTS_DIR", tmp_path / "data_digests")
    monkeypatch.setattr(run_campaign, "DOCS_RAPPORTS_DIR", tmp_path / "docs_rapports")
    monkeypatch.setattr(run_campaign, "DOCS_TRACES_DIR", tmp_path / "docs_traces")

    parquet_out = tmp_path / "cells.parquet"
    digest_path, prompt_path, full_digest = run_campaign.aggregate_campaign_duckdb(
        manifest=manifest,
        plan=plan,
        shards_dir=shards_dir,
        parquet_path=parquet_out,
        backend="local",
        job_name="sandbox-v72",
        tasks=1,
        job_wall_sec=1.0,
    )
    assert digest_path.is_file()
    assert prompt_path.is_file()
    assert "dual_horizon" in full_digest
    assert "v72_diagnostics" in full_digest
    v72_d = full_digest["v72_diagnostics"]
    assert v72_d["enabled"] is True
    assert set(v72_d["by_variant"]) == {
        "P5_12233__CHARGE_V7_0",
        "P5_12233__CHARGE_SYSTEMATIC",
        "P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED",
        "P5_12223__CHARGE_V7_0",
        "P5_12223__CHARGE_SYSTEMATIC",
        "P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED",
    }
    assert "b3_minus_b2_by_variant" in v72_d
    assert len(v72_d["global"]["recall_completed_by_turn_edited"]) == 8
    assert len(v72_d["global"]["recall_orphans_by_turn_edited"]) == 8

    exec_digest = build_executive_digest(full_digest, max_bytes=34000)
    exec_bytes = len(json.dumps(exec_digest, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    assert exec_bytes <= 34000
    assert "v72_diagnostics" in exec_digest

    md_report = render_campaign_markdown_report(exec_digest)
    assert "## 2bis. Double horizon" in md_report
    assert "## 2ter. Diagnostics v7.2" in md_report
    assert "P5_12233__CHARGE_SYSTEMATIC" in md_report
    assert "P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED" in md_report

    # Vérifier aussi que le manifeste de production campagne_v7_2_double_horizon.json résout exactement 49 644 parties
    prod_manifest_path = (
        Path(__file__).resolve().parents[1]
        / "campaigns"
        / "manifests"
        / "campagne_v7_2_double_horizon.json"
    )
    prod_manifest = json.loads(prod_manifest_path.read_text(encoding="utf-8"))
    prod_plan = resolve_manifest_plan(prod_manifest)
    assert len(prod_plan["profile_variants"]) == 6
    assert prod_plan["total_games"] == 49644

    traces_file = tmp_path / "docs_traces" / "traces_test_v72_e2e_tmp.jsonl"
    if traces_file.exists():
        loaded = load_human_traces_jsonl(traces_file)
        assert len(loaded) > 0
