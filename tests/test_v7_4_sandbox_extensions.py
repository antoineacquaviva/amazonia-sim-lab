"""Tests unitaires, d'invariants et de bout en bout pour Amazonia : Dernier Rempart `v7.4`.

Couvre exhaustivement :
1. Presets `RULES_PRESET_V7_4` / `V7_4_INTEGRAL` / `V7_4_UNIFIED` & non-régression `v7.3`.
2. Restriction stricte du rappel en *Repousse* d'un Rêve au **rang 1** de *La fumée du cigare* :
   - illégalité rangs 2..6 (`can_recall_lisiere_slot`, `list_legal_targets`, `place_defender_lisiere_tile`) ;
   - légalité au rang 1, immobilité des autres Rêves/Insectes, collision Défenseur couché `WAITING`,
     cessation immédiate des Lois passives `R7`/`R8`, compteur `repousse_recall_reves_rank1` ;
   - Gardiens & Nids toujours rappelables indépendamment de leur position.
3. Nouvelle condition de *Sommeil du Patron* (`T1..T7`, priorité `Sommeil > Éveil`, **sans** exigence 0 percée) :
   - Seuil Intégral (`2` si `o=1`, `4` si `o=2`) vs Seuil Unifié (`2` si `o=1`, `3` si `o=2`), inactif si `o=0` ;
   - déclenchement même si `tour_marker_tilted == True` (arbres coupés ce tour).
4. Option commutable `R7 Le Curupira` (`r7_choice_slide_or_alter`) :
   - choix exclusif `("GLISSER",)` vs `("ALTERER", r, mt)` vs témoin `v7.3` (`False`) ;
   - Loi passive de `R7` strictement inchangée.
5. Protocole Double Horizon sans biais (`continue_after_early_victory=True`) :
   - parité bit-à-bit de `Arbres(T_exploit)` et `0` Repousse virtuelle sur tuiles encore actives.
6. Bots (`B0..B3`), politiques `ASAP` vs `MAX_TREES`, `sommeil_rank1_waiting_turns`, `G13` *Campement*,
   déploiement Nids (`FORET` vs `BUG`), `human_eval` roundtrip et `mem_debt == 0`.
7. Pipeline campagne `v7.4` bout en bout (`v74_diagnostics`, `< 35 Ko`, Markdown `2quinquies` + manifestes prod).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import engine.effects  # noqa: F401
import run_campaign
from bots.b2_economy import (
    compute_b2_resource_and_trigger_values_trees,
    score_tile_recall_trees,
)
from bots.belief_and_ticks import build_belief_summary, resolve_step2_full_with_ticks
from bots.bot_b0 import choose_b0
from bots.bot_b3_rh import choose_b3
from bots.heuristic_engine import (
    choose_b1,
    choose_b2,
    score_target_b1,
    score_target_b2,
)
from bots.human_eval import (
    reconstruct_state_from_trace_record,
    record_human_decision_from_state,
)
from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.worker_main import resolve_manifest_plan, run_campaign_manifest
from engine.core_engine import (
    DEC_DEPLOIEMENT_NID_4_2,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    _advance_continuation,
    apply_choice,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    DEC_EFFET_TUILE,
    HOOK_3_2_OUVERTURE_REVE,
    DecisionRequest,
    GameOver,
    dispatch_hook,
    is_curupira_rank,
)
from engine.state import (
    BONUS_DRAW_MAX_2D6,
    CHARGE_MODE_SYSTEMATIC,
    EARLY_END_V7_3,
    EARLY_END_V7_4_INTEGRAL,
    EARLY_END_V7_4_UNIFIED,
    FACE_DEFINITIF,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    REPOUSSE_MODE_PAID_2DEF,
    RULES_PRESET_V7_3,
    RULES_PRESET_V7_4,
    RULES_PRESET_V7_4_INTEGRAL,
    RULES_PRESET_V7_4_UNIFIED,
    SOMMEIL_CLOSING_ASAP,
    SOMMEIL_CLOSING_MAX_TREES,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_3_2_REVEAL,
    STEP_5_3_END_CHECK,
    SYNERGY_META,
    TILE_R_BASE,
    TRIG_PARADE,
    GameConfig,
    GameState,
    machine_card_code,
    tile_id_to_code,
)
from engine.telemetry import TelemetryTracker
from scripts_cloud.fuzz_invariants import (
    BoundAttackInvariantTracker,
    _check_board_invariants,
)


def _find_slot_by_family(state: GameState, famille: str, *, tile_id: str | None = None) -> int:
    for slot_idx, tid in enumerate(state.cfg.lisiere_slots):
        fam = SYNERGY_META[tid][0]
        if fam == famille and (tile_id is None or tid == tile_id):
            return slot_idx
    raise AssertionError(f"Aucun slot famille={famille} tile_id={tile_id}")


def _root_slot(state: GameState, slot_idx: int) -> None:
    state.root_tile_on_frontier(slot_idx)
    state.set_lisiere_tile_state(slot_idx, LISIERE_ROOTED, 0)


def _play_with_invariants(
    state: GameState,
    bot_kind: str,
) -> tuple[GameOver, BoundAttackInvariantTracker]:
    trk = BoundAttackInvariantTracker()
    steps = 0
    while True:
        steps += 1
        assert steps <= 2500
        out = step_until_decision(state, telemetry=trk)
        _check_board_invariants(
            state,
            pending_decision_type=out.decision_type if isinstance(out, DecisionRequest) else None,
        )
        if isinstance(out, GameOver):
            assert not trk.violations
            assert trk.summary().mem_debt_score == 0
            return out, trk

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
        apply_choice(state, ch, telemetry=trk)
        _check_board_invariants(state)


# ---------------------------------------------------------------------------
# 1. Presets v7.4 & non-régression v7.3
# ---------------------------------------------------------------------------


def test_v74_presets_and_sommeil_thresholds() -> None:
    cfg_v73 = GameConfig(n_players=4, mode=4, peuples=("H", "E", "R", "O"), rules_preset=RULES_PRESET_V7_3)
    assert cfg_v73.early_end_mode == EARLY_END_V7_3
    assert cfg_v73.reve_recall_rank1_only is False
    assert cfg_v73.is_reve_recall_rank1_only is False
    assert cfg_v73.r7_choice_slide_or_alter is False
    assert cfg_v73.sommeil_closing_policy == SOMMEIL_CLOSING_ASAP
    assert cfg_v73.sommeil_required_reves() == 4

    cfg_int = GameConfig(n_players=4, mode=4, peuples=("H", "E", "R", "O"), rules_preset=RULES_PRESET_V7_4)
    assert cfg_int.early_end_mode == EARLY_END_V7_4_INTEGRAL
    assert cfg_int.bonus_draw_mode == BONUS_DRAW_MAX_2D6
    assert cfg_int.repousse_mode == REPOUSSE_MODE_PAID_2DEF
    assert cfg_int.charge_mode == CHARGE_MODE_SYSTEMATIC
    assert cfg_int.patron_enabled is True
    assert cfg_int.reve_recall_rank1_only is True
    assert cfg_int.is_reve_recall_rank1_only is True
    assert cfg_int.sommeil_required_reves() == 4

    cfg_uni = GameConfig(
        n_players=4, mode=4, peuples=("H", "E", "R", "O"), rules_preset=RULES_PRESET_V7_4_UNIFIED
    )
    assert cfg_uni.early_end_mode == EARLY_END_V7_4_UNIFIED
    assert cfg_uni.reve_recall_rank1_only is True
    assert cfg_uni.sommeil_required_reves() == 3

    # o = 1 : Intégral = 2, Unifié = 2
    cfg_o1_int = GameConfig(
        n_players=4, mode=4, peuples=("H", "R", "O", "M"), rules_preset=RULES_PRESET_V7_4_INTEGRAL
    )
    cfg_o1_uni = GameConfig(
        n_players=4, mode=4, peuples=("H", "R", "O", "M"), rules_preset=RULES_PRESET_V7_4_UNIFIED
    )
    assert cfg_o1_int.sommeil_required_reves() == 2
    assert cfg_o1_uni.sommeil_required_reves() == 2

    # o = 0 : 0 (Sommeil inactif)
    cfg_o0 = GameConfig(
        n_players=4, mode=4, peuples=("R", "O", "M", "I"), rules_preset=RULES_PRESET_V7_4_UNIFIED
    )
    assert cfg_o0.sommeil_required_reves() == 0


# ---------------------------------------------------------------------------
# 2. Restriction stricte du rappel d'un Rêve au rang 1 de La fumée du cigare
# ---------------------------------------------------------------------------


def test_v74_reve_recall_restricted_to_rank1_and_clean_resolution() -> None:
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("E", "M", "O", "I"),
        exp_seed=7401,
        rep_id=1,
        rules_preset=RULES_PRESET_V7_4_INTEGRAL,
    )
    st = GameState(cfg)
    # Avancer jusqu'à DEC_POSE_DEFENSEUR_1
    while True:
        out = step_until_decision(st)
        assert isinstance(out, DecisionRequest)
        if out.decision_type == DEC_POSE_DEFENSEUR_1:
            break
        apply_choice(st, choose_b0(st, out))

    # Trouver R7 (Loi passive), un autre Rêve, un Gardien et un Nid
    slot_r7 = _find_slot_by_family(st, FAMILLE_REVE, tile_id="R7")
    slot_r_other = next(
        idx
        for idx, tid in enumerate(cfg.lisiere_slots)
        if idx != slot_r7 and SYNERGY_META[tid][0] == FAMILLE_REVE
    )
    tid_other = cfg.lisiere_slots[slot_r_other]
    slot_g = _find_slot_by_family(st, FAMILLE_GARDIEN)
    slot_m = _find_slot_by_family(st, FAMILLE_CROISSANCE)

    # Construire R7 au rang 3 (index 2), l'autre Rêve au rang 2 (index 1), un Gardien sur piste, un Nid sur p=3
    st.set_lisiere_tile_state(slot_r7, LISIERE_CONSTRUCTED, 0)
    st.set_lisiere_tile_state(slot_r_other, LISIERE_CONSTRUCTED, 0)
    st.set_lisiere_tile_state(slot_g, LISIERE_CONSTRUCTED, 0)
    st.set_lisiere_tile_state(slot_m, LISIERE_CONSTRUCTED, 0)
    st.set_tactique_at_rank(2, tile_id_to_code("R7"))
    st.set_tactique_at_rank(1, tile_id_to_code(tid_other))
    st.set_tactique_at_rank(0, 1)
    st.set_bugs_at_case(1, 1)
    st.set_bugs_at_case(2, 2)
    st.set_bugs_at_case(3, 1)
    st.set_gardien_at_case(TRIG_PARADE, int(cfg.lisiere_slots[slot_g][1:]))
    st.set_parcel_nid(3, 3, int(cfg.lisiere_slots[slot_m][1:]), True)

    obs0 = st.get_observation(0)
    # R7 au rang 3 et l'autre Rêve au rang 2 sont ILLÉGAUX au rappel
    assert st.can_recall_lisiere_slot(slot_r7) is False
    assert obs0.can_recall_lisiere_slot(slot_r7) is False
    assert st.can_recall_lisiere_slot(slot_r_other) is False
    assert obs0.can_recall_lisiere_slot(slot_r_other) is False
    # Gardien et Nid restent LÉGAUX au rappel
    assert st.can_recall_lisiere_slot(slot_g) is True
    assert obs0.can_recall_lisiere_slot(slot_g) is True
    assert st.can_recall_lisiere_slot(slot_m) is True
    assert obs0.can_recall_lisiere_slot(slot_m) is True

    # Vérifier le refus dans place_defender_lisiere_tile et dans les cibles légales de DEC_POSE_DEFENSEUR_1
    with pytest.raises(AssertionError):
        st.place_defender_lisiere_tile(0, 0, slot_r7, FACE_DEFINITIF)
    st._continuation.clear()
    out_r3 = step_until_decision(st)
    assert isinstance(out_r3, DecisionRequest)
    assert out_r3.decision_type == DEC_POSE_DEFENSEUR_1
    assert ("LISIERE", slot_r7) not in out_r3.options
    assert ("LISIERE", slot_r_other) not in out_r3.options
    assert ("LISIERE", slot_g) in out_r3.options

    # Déplacer R7 au rang 1 (index 0) : devient immédiatement LÉGAL au rappel
    st.set_tactique_at_rank(2, 3)
    st.set_tactique_at_rank(0, tile_id_to_code("R7"))
    assert is_curupira_rank(st, 1) is True
    assert st.can_recall_lisiere_slot(slot_r7) is True
    assert st.get_observation(0).can_recall_lisiere_slot(slot_r7) is True
    st._continuation.clear()
    out_r1 = step_until_decision(st)
    assert isinstance(out_r1, DecisionRequest)
    assert ("LISIERE", slot_r7) in out_r1.options

    # Poser 2 Défenseurs sur la frontière de R7 (rappel) ET 1 Défenseur en activation sur R7 (rang 1)
    st._continuation.clear()
    st.place_defender_lisiere_tile(0, 0, slot_r7, FACE_DEFINITIF)
    st.place_defender_lisiere_tile(1, 0, slot_r7, FACE_DEFINITIF)
    st.place_defender_reve_activation(2, 1, FACE_DEFINITIF, def_idx=0)
    st.step = STEP_3_1_CONSTRUCT

    trk = TelemetryTracker()
    while st.step == STEP_3_1_CONSTRUCT:
        out_next = step_until_decision(st, telemetry=trk)
        assert not isinstance(out_next, GameOver)
        if st.step == STEP_3_1_CONSTRUCT:
            apply_choice(st, out_next.options[0], telemetry=trk)

    # R7 a quitté le rang 1 et est physiquement en Repousse
    assert st.is_slot_rooted(slot_r7) is True
    assert st.get_lisiere_tile_state(slot_r7)[0] == LISIERE_ROOTED
    assert st.get_tactique_at_rank(0) == 1
    # Loi passive de R7 aussitôt coupée
    assert is_curupira_rank(st, 1) is False
    # Autre Rêve (rang 2) et Insectes sur La fumée du cigare n'ont pas bougé
    assert st.get_tactique_at_rank(1) == tile_id_to_code(tid_other)
    assert st.get_bugs_at_case(1) == 1
    assert st.get_bugs_at_case(2) == 2
    assert st.get_bugs_at_case(3) == 1
    # Défenseur en collision sur R7 couché en attente (WAITING)
    loc_kind = st.decode_def_loc(st.get_player_def_loc_raw(2, 0))[0]
    assert loc_kind == "WAITING"
    assert st.is_defender_couche(2, 0) is True
    assert trk.repousse_recall_reves_rank1 == 1
    assert trk.repousse_recall_reve_collisions == 1


# ---------------------------------------------------------------------------
# 3. Nouvelle condition Sommeil du Patron (Intégral vs Unifié, sans 0 percée)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("preset", "peuples", "n_rooted", "expected_sommeil"),
    [
        (RULES_PRESET_V7_4_INTEGRAL, ("R", "O", "M", "I"), 0, False),
        (RULES_PRESET_V7_4_UNIFIED, ("R", "O", "M", "I"), 0, False),
        (RULES_PRESET_V7_4_INTEGRAL, ("H", "R", "O", "M"), 1, False),
        (RULES_PRESET_V7_4_INTEGRAL, ("H", "R", "O", "M"), 2, True),
        (RULES_PRESET_V7_4_UNIFIED, ("H", "R", "O", "M"), 2, True),
        (RULES_PRESET_V7_4_INTEGRAL, ("H", "E", "R", "O"), 3, False),
        (RULES_PRESET_V7_4_INTEGRAL, ("H", "E", "R", "O"), 4, True),
        (RULES_PRESET_V7_4_UNIFIED, ("H", "E", "R", "O"), 2, False),
        (RULES_PRESET_V7_4_UNIFIED, ("H", "E", "R", "O"), 3, True),
    ],
)
def test_v74_sommeil_thresholds_and_tour_marker_tilt_immunity(
    preset: str,
    peuples: tuple[str, ...],
    n_rooted: int,
    expected_sommeil: bool,
) -> None:
    cfg = GameConfig(n_players=len(peuples), mode=4, peuples=peuples, rules_preset=preset)
    st = GameState(cfg)
    st.tour = 2  # Acte 1 (Tours 1..7 déverrouillés)
    st.set_tour_marker_tilted(True)  # Percée ce tour-ci : DOIT quand même déclencher le Sommeil !

    reve_slots = [
        idx for idx, tid in enumerate(cfg.lisiere_slots) if SYNERGY_META[tid][0] == FAMILLE_REVE
    ]
    for s_idx in reve_slots[:n_rooted]:
        _root_slot(st, s_idx)

    assert st.is_sommeil_pattern_met() is expected_sommeil
    assert st.get_observation(0).is_sommeil_pattern_met() is expected_sommeil

    st.step = STEP_5_3_END_CHECK
    out = step_until_decision(st)
    if expected_sommeil:
        assert isinstance(out, GameOver)
        assert out.cause_fin == CAUSE_REVE_RANG_1
        assert out.tour_fin == 2
    else:
        assert not isinstance(out, GameOver)


def test_v74_sommeil_has_priority_over_eveil_and_eveil_still_needs_no_breach() -> None:
    cfg = GameConfig(
        n_players=4, mode=4, peuples=("H", "R", "O", "M"), rules_preset=RULES_PRESET_V7_4_UNIFIED
    )
    st = GameState(cfg)
    st.tour = 3
    st.set_tour_marker_tilted(False)

    reve_slots = [
        idx for idx, tid in enumerate(cfg.lisiere_slots) if SYNERGY_META[tid][0] == FAMILLE_REVE
    ]
    gard_slots = [
        idx for idx, tid in enumerate(cfg.lisiere_slots) if SYNERGY_META[tid][0] == FAMILLE_GARDIEN
    ]
    for s_idx in reve_slots:
        _root_slot(st, s_idx)
    # a = 3 Animaux sauvages -> 4 Gardiens en Repousse pour Éveil
    for s_idx in gard_slots[:4]:
        _root_slot(st, s_idx)

    assert st.is_sommeil_pattern_met() is True
    assert st.is_eveil_gardiens_pattern_met() is True
    st.step = STEP_5_3_END_CHECK
    out = step_until_decision(st)
    assert isinstance(out, GameOver)
    assert out.cause_fin == CAUSE_REVE_RANG_1

    # Sans Sommeil : Éveil gagne si marqueur droit, échoue si marqueur incliné
    st2 = GameState(cfg)
    st2.tour = 3
    for s_idx in gard_slots[:4]:
        _root_slot(st2, s_idx)
    st2.set_tour_marker_tilted(True)
    assert st2.is_eveil_gardiens_pattern_met() is False
    st2.set_tour_marker_tilted(False)
    assert st2.is_eveil_gardiens_pattern_met() is True
    st2.step = STEP_5_3_END_CHECK
    out2 = step_until_decision(st2)
    assert isinstance(out2, GameOver)
    assert out2.cause_fin == CAUSE_REVEIL_GARDIENS


# ---------------------------------------------------------------------------
# 4. Option commutable R7 Le Curupira (Glisser ou Altérer)
# ---------------------------------------------------------------------------


def test_v74_r7_curupira_switchable_slide_or_alter() -> None:
    def _setup_r7_open(r7_flag: bool) -> tuple[GameState, DecisionRequest]:
        cfg = GameConfig(
            n_players=4,
            mode=4,
            peuples=("E", "M", "O", "R"),
            exp_seed=7404,
            rep_id=1,
            rules_preset=RULES_PRESET_V7_4_INTEGRAL,
            r7_choice_slide_or_alter=r7_flag,
        )
        st = GameState(cfg)
        st.tour = 2
        st.step = STEP_3_2_REVEAL
        slot_r7 = _find_slot_by_family(st, FAMILLE_REVE, tile_id="R7")
        st.set_lisiere_tile_state(slot_r7, LISIERE_CONSTRUCTED, 0)
        # R7 au rang 3 (index 2), rang 2 (index 1) libre
        st.set_tactique_at_rank(2, TILE_R_BASE + 7)
        st.set_tactique_at_rank(1, 2)
        # 2 machines mobiles en main sur rangs 4 et 5 (hors R7) pour proposer Altération
        st.set_player_hand(0, machine_card_code(0, MACHINE_ABATTEUSE), 4, 4, 4, 4)
        st.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 5, 5, 5, 5)
        st.set_player_hand(2, 0, 0, 0, 0, 0)
        st.set_player_hand(3, 0, 0, 0, 0, 0)
        dispatch_hook(
            st,
            HOOK_3_2_OUVERTURE_REVE,
            {"phase": "OPEN", "slot_id": "R7", "case": 3, "cancelled_seats": ()},
        )
        out = _advance_continuation(st)
        assert isinstance(out, DecisionRequest)
        assert out.decision_type == DEC_EFFET_TUILE
        assert out.context.get("slot_id") == "R7"
        return st, out

    # Témoin v7.3 (r7_choice_slide_or_alter=False) : Altération seule, jamais GLISSER
    st_off, dec_off = _setup_r7_open(False)
    assert ("GLISSER",) not in dec_off.options
    assert any(isinstance(o, tuple) and len(o) == 2 for o in dec_off.options)
    assert is_curupira_rank(st_off, 3) is True

    # Option v7.4 (r7_choice_slide_or_alter=True) : choix exclusif GLISSER vs ALTERER
    st_on_slide, dec_on = _setup_r7_open(True)
    assert dec_on.context.get("effect_kind") == "R7_SLIDE_OR_ALTER"
    assert ("GLISSER",) in dec_on.options
    alter_opts = [o for o in dec_on.options if isinstance(o, tuple) and o[0] == "ALTERER"]
    assert len(alter_opts) >= 2

    # Branche 1 : choisir GLISSER -> R7 passe au rang 2, aucune machine altérée, Loi passive suivie au rang 2
    st_on_alter = st_on_slide.clone()
    apply_choice(st_on_slide, ("GLISSER",))
    while st_on_slide._continuation:
        _advance_continuation(st_on_slide)
    assert st_on_slide.get_tactique_at_rank(1) == TILE_R_BASE + 7
    assert st_on_slide.get_tactique_at_rank(2) == 3
    assert is_curupira_rank(st_on_slide, 2) is True
    assert st_on_slide.has_machine_alteration(0, MACHINE_ABATTEUSE) is False
    assert st_on_slide.has_machine_alteration(1, MACHINE_BULLDOZER) is False

    # Branche 2 : choisir ALTERER -> machine altérée, R7 reste au rang 3
    _, r_alt, mt_alt = alter_opts[0]
    apply_choice(st_on_alter, alter_opts[0])
    while st_on_alter._continuation:
        _advance_continuation(st_on_alter)
    assert st_on_alter.get_tactique_at_rank(2) == TILE_R_BASE + 7
    assert st_on_alter.get_tactique_at_rank(1) == 2
    assert st_on_alter.has_machine_alteration(r_alt, mt_alt) is True


# ---------------------------------------------------------------------------
# 5. Double Horizon sans biais : parité bit-à-bit de Arbres(T_exploit)
# ---------------------------------------------------------------------------


def test_v74_dual_horizon_unbiased_parity_and_zero_virtual_repousse() -> None:
    found_early = False
    for rep in range(1, 25):
        cfg_stop = GameConfig(
            n_players=4,
            mode=4,
            peuples=("H", "E", "R", "O"),
            exp_seed=7405,
            rep_id=rep,
            rules_preset=RULES_PRESET_V7_4_UNIFIED,
            continue_after_early_victory=False,
        )
        cfg_cont = GameConfig(
            n_players=4,
            mode=4,
            peuples=("H", "E", "R", "O"),
            exp_seed=7405,
            rep_id=rep,
            rules_preset=RULES_PRESET_V7_4_UNIFIED,
            continue_after_early_victory=True,
        )
        st_stop = GameState(cfg_stop)
        res_stop, trk_stop = _play_with_invariants(st_stop, "B2")

        st_cont = GameState(cfg_cont)
        res_cont, trk_cont = _play_with_invariants(st_cont, "B2")

        ed = trk_cont.edited_horizon_or_final(res_cont)
        assert ed.tour_fin == res_stop.tour_fin
        assert ed.cause_fin == res_stop.cause_fin
        assert ed.score_arbres == res_stop.score_arbres
        assert ed.ratio_arbres == pytest.approx(res_stop.ratio_arbres, abs=1e-9)
        assert ed.arbres_repousse_finale == trk_stop.da_arbres_repousse_finale

        if res_stop.cause_fin in (CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS):
            found_early = True
            assert ed.had_early_victory is True
            assert res_cont.tour_fin == 8
            # Vérification stricte : 0 arbre virtuel pour les tuiles non enracinées
            rooted_cnt = sum(1 for s in range(2 * cfg_stop.n_players) if st_stop.is_slot_rooted(s))
            if rooted_cnt == 0:
                assert ed.arbres_repousse_finale == 0
            break
    assert found_early, "Au moins une victoire anticipée attendue sur 24 donnes v7.4 Unifié"


# ---------------------------------------------------------------------------
# 6. Bots B0..B3, politique ASAP vs MAX_TREES, G13 Campement, Nids & human_eval
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bot_kind", ["B0", "B1", "B2", "B2_OPEN", "B3"])
def test_v74_all_bots_zero_mem_debt_and_invariants(bot_kind: str) -> None:
    for preset, pol, r7_opt in (
        (RULES_PRESET_V7_4_INTEGRAL, SOMMEIL_CLOSING_ASAP, False),
        (RULES_PRESET_V7_4_UNIFIED, SOMMEIL_CLOSING_MAX_TREES, True),
    ):
        cfg = GameConfig(
            n_players=4,
            mode=4,
            peuples=("H", "E", "I", "O"),
            exp_seed=7406,
            rep_id=3,
            rules_preset=preset,
            r7_choice_slide_or_alter=r7_opt,
            sommeil_closing_policy=pol,
        )
        st = GameState(cfg)
        res, trk = _play_with_invariants(st, bot_kind)
        assert 1 <= res.tour_fin <= 8
        assert 0.0 <= res.ratio_arbres <= 1.0
        assert trk.summary().mem_debt_score == 0


def test_v74_sommeil_closing_policy_asap_vs_max_trees_and_waiting_turn_metric() -> None:
    def _make_state(policy: str) -> tuple[GameState, int, str]:
        cfg = GameConfig(
            n_players=4,
            mode=4,
            peuples=("H", "R", "O", "M"),
            exp_seed=7407,
            rep_id=1,
            rules_preset=RULES_PRESET_V7_4_INTEGRAL,
            sommeil_closing_policy=policy,
        )
        st = GameState(cfg)
        st.tour = 2
        reve_slots = [
            idx for idx, tid in enumerate(cfg.lisiere_slots) if SYNERGY_META[tid][0] == FAMILLE_REVE
        ]
        _root_slot(st, reve_slots[0])
        st.set_lisiere_tile_state(reve_slots[1], LISIERE_CONSTRUCTED, 0)
        tid2 = cfg.lisiere_slots[reve_slots[1]]
        st.set_tactique_at_rank(0, tile_id_to_code(tid2))
        # Beaucoup de souches déjà présentes et autres tuiles construites pour rendre la poursuite rentable en MAX_TREES
        for r in range(4):
            st.set_parcel_arbres_souches(r, 2, 0, 2)
            st.set_parcel_arbres_souches(r, 3, 0, 2)
        for idx in range(2 * cfg.n_players):
            if idx not in reve_slots:
                st.set_lisiere_tile_state(idx, LISIERE_CONSTRUCTED, 0)
        return st, reve_slots[1], tid2

    st_asap, slot_r2, tid_r2 = _make_state(SOMMEIL_CLOSING_ASAP)
    st_max, _, _ = _make_state(SOMMEIL_CLOSING_MAX_TREES)

    obs_asap = st_asap.get_observation(0)
    obs_max = st_max.get_observation(0)
    b_asap = build_belief_summary(obs_asap, st_asap.cfg)
    b_max = build_belief_summary(obs_max, st_max.cfg)
    res_a, trig_a = compute_b2_resource_and_trigger_values_trees(obs_asap, st_asap.cfg, b_asap)
    res_m, trig_m = compute_b2_resource_and_trigger_values_trees(obs_max, st_max.cfg, b_max)

    sc_asap = score_tile_recall_trees(obs_asap, st_asap.cfg, tid_r2, slot_r2, res_a, trig_a)
    sc_max = score_tile_recall_trees(obs_max, st_max.cfg, tid_r2, slot_r2, res_m, trig_m)
    assert sc_asap > sc_max

    # Si le Rêve au rang 1 n'est PAS rappelé à l'étape 3.1, sommeil_rank1_waiting_turns s'incrémente
    st_wait = st_asap.clone()
    st_wait.step = STEP_3_1_CONSTRUCT
    trk = TelemetryTracker()
    step_until_decision(st_wait, telemetry=trk)
    assert trk.sommeil_rank1_waiting_turns == 1


def test_v74_g13_uses_campement_and_nid_prefers_live_forest_parade_over_dead_bug() -> None:
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "I", "O", "H"),
        exp_seed=7408,
        rep_id=2,
        rules_preset=RULES_PRESET_V7_4_INTEGRAL,
    )
    st = GameState(cfg)
    st.tour = 2
    st.paravents_ouverts = True
    for s in range(4):
        st.set_player_hand(s, 0, 0, 0, 0, 0)
    st.set_machine_tokens(0, MACHINE_ABATTEUSE, 2, 0)
    st.set_machine_tokens(1, MACHINE_BULLDOZER, 2, 0)
    dec_g13 = DecisionRequest(
        decideur=0,
        decision_type=DEC_EFFET_TUILE,
        options=(("DEPOT",), ("PARCEL", 0, 2), ("PARCEL", 0, 3)),
        context={"slot": "G13", "effect_kind": "G13_DEPOT_OR_PARCEL"},
    )
    assert choose_b2(st, dec_g13) == ("DEPOT",)

    # DEC_DEPLOIEMENT_NID_4_2 : face à une attaque ouverte sur p=3 parée par +1 Insecte,
    # B2 préfère FORET (parade exacte) au lieu de jeter un 2e BUG stérile sur La fumée du cigare.
    st2 = GameState(cfg)
    st2.tour = 3
    st2.paravents_ouverts = True
    st2.set_parcel_arbres_souches(1, 3, 2, 0)
    st2.place_defender_foret(1, 0, 1, 3, FACE_DEFINITIF, couche=False)
    st2.set_machine_pos_status(1, MACHINE_ABATTEUSE, 3, MACHINE_STATUS_NORMAL, False)
    st2.set_player_hand(1, machine_card_code(1, MACHINE_ABATTEUSE), 4, 4, 4, 4)  # 4 = Sur place
    for s in (0, 2, 3):
        st2.set_player_hand(s, 0, 0, 0, 0, 0)
    st2.set_bugs_at_case(4, 1)
    dec_nid = DecisionRequest(
        decideur=1,
        decision_type=DEC_DEPLOIEMENT_NID_4_2,
        options=(("FORET", 1, 3), ("BUG", 4), ("BUG", 5)),
        context={"ray": 1, "p": 3, "nid_num": 1, "remaining_deploy": 1},
    )
    assert choose_b2(st2, dec_nid) == ("FORET", 1, 3)


def test_v74_human_eval_roundtrip_preserves_v74_flags() -> None:
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("H", "E", "R", "O"),
        exp_seed=7409,
        rep_id=1,
        rules_preset=RULES_PRESET_V7_4_UNIFIED,
        r7_choice_slide_or_alter=True,
        sommeil_closing_policy=SOMMEIL_CLOSING_MAX_TREES,
    )
    st = GameState(cfg)
    dec = step_until_decision(st)
    assert isinstance(dec, DecisionRequest)
    rec = record_human_decision_from_state(
        st,
        0,
        ("FORET", 0, 2),
        game_id="v74_trace_roundtrip",
        decision_id=1,
        is_first_defender=True,
    )
    st_rec = reconstruct_state_from_trace_record(rec)
    assert st_rec.cfg.early_end_mode == EARLY_END_V7_4_UNIFIED
    assert st_rec.cfg.reve_recall_rank1_only is True
    assert st_rec.cfg.r7_choice_slide_or_alter is True
    assert st_rec.cfg.sommeil_closing_policy == SOMMEIL_CLOSING_MAX_TREES


# ---------------------------------------------------------------------------
# 7. Pipeline campagne v7.4 bout en bout (v74_diagnostics, < 35 Ko, Markdown)
# ---------------------------------------------------------------------------


def test_v74_campaign_pipeline_end_to_end_digest_and_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest: dict[str, Any] = {
        "schema_version": "7.0.0",
        "campaign_name": "test_v74_e2e_mini",
        "description": "Mini-campagne de validation v7.4",
        "mode": 4,
        "seed": 7410,
        "player_counts": [3, 4],
        "table_selection": "BENCHMARK_ASSISES",
        "reps_per_assise": 1,
        "bots": ["B2"],
        "rules_preset": "V7_4_INTEGRAL",
        "early_end_modes": ["V7_4_INTEGRAL", "V7_4_UNIFIED"],
        "continue_after_early_victory": True,
        "report_output": {"executive_max_bytes": 34000},
    }
    plan = resolve_manifest_plan(manifest)
    assert len(plan["profile_variants"]) == 2

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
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

    parquet_path = tmp_path / "cells.parquet"
    digest_path, prompt_path, full_digest = run_campaign.aggregate_campaign_duckdb(
        manifest=manifest,
        plan=plan,
        shards_dir=shards_dir,
        parquet_path=parquet_path,
        backend="local",
        job_name="sandbox-v74",
        tasks=1,
        job_wall_sec=1.0,
    )
    assert digest_path.is_file()
    assert prompt_path.is_file()
    assert "v73_diagnostics" in full_digest
    assert "v74_diagnostics" in full_digest
    v74_d = full_digest["v74_diagnostics"]
    assert v74_d["enabled"] is True
    assert set(v74_d["endings_by_o"].keys()) == {"o_0", "o_1", "o_2"}
    assert "dream_march" in v74_d and "focal" in v74_d["dream_march"]
    sub4 = v74_d["essaim_efficiency"]["subfamilies_4j"]
    assert sub4["4J_sans_I"]["n_games"] > 0
    assert sub4["4J_I_sans_H"]["n_games"] > 0

    exec_digest = build_executive_digest(full_digest, max_bytes=34_000)
    raw_bytes = len(json.dumps(exec_digest, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    assert raw_bytes <= 34_000
    assert "v74_diagnostics" in exec_digest

    md_report = render_campaign_markdown_report(exec_digest)
    assert "## 2quinquies. Diagnostics v7.4" in md_report
    assert "`4J sans Insectes`" in md_report

    # Vérifier la résolution des manifestes de production v7.4
    manifests_dir = Path(__file__).resolve().parents[1] / "campaigns" / "manifests"
    prod_plan = resolve_manifest_plan(
        json.loads((manifests_dir / "campagne_v7_4_double_horizon.json").read_text(encoding="utf-8"))
    )
    assert len(prod_plan["profile_variants"]) == 4
    r7_plan = resolve_manifest_plan(
        json.loads((manifests_dir / "campagne_v7_4_probe_r7_curupira.json").read_text(encoding="utf-8"))
    )
    assert len(r7_plan["profile_variants"]) == 4
