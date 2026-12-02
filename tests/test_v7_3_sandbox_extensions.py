"""Tests unitaires, d'invariants et de bout en bout pour Amazonia : Dernier Rempart `v7.3`.

Couvre exhaustivement :
1. Non-régression stricte des socles `v7.0`, `v7.1` et `v7.2` + résolution automatique `RULES_PRESET_V7_3`.
2. Mise en place Tour 1, lancer `2d6` secrets sur `CARD_PATRON` (aucune décision `DEC_OISEAU_CHOIX_DE_1_3` si `O` tient `CARD_PATRON`) et retour au sac à chaque Ménage (`6.3`).
3. Privilège des Oiseaux (`O`) face à `CARD_PATRON` :
   - choix libre garder vs remettre au sac ;
   - tirage uniforme parmi tous les jetons restants du sac à l'ouverture (`3.2`) lorsque `CARD_PATRON` est remis au sac ;
   - arbitrage rationnel de `B2` (remet au sac au Tour 1 avec machines normales ; garde si ses machines sont hors sac face à des tuiles actives voisines).
4. Séquence stricte d'ouverture (`3.1` -> `3.2` Patron -> pioche d'ouverture -> Altérations/Insectes/Rêves/Vigie) :
   - Cas A (`2` extraites) : Abatteuse `max(d1, d2)`, Bulldozer `min(d1, d2)` (`PATRON_EXTRA_SEAT`), `0` dé écarté (`L'Ibijau` `G12` inéligible), exclusion de tout double tirage par la pioche d'ouverture.
   - Cas A (`1` extraite) : reçoit `max(d1, d2)`, `min(d1, d2)` visible comme dé écarté (`G12` éligible si `d1 != d2`).
   - Cas A (`0` extraite) : `min(d1, d2)` visible comme dé écarté.
   - Cas B (pioche d'ouverture = `CARD_PATRON`) : `0` machine ajoutée, `0` dé supplémentaire lancé, inspection générale `0..N-1`.
5. Démontage des tuiles actives en Étape 5 (`5.1` & `5.2`) :
   - déclenchement ssi perte réelle d'au moins `1` arbre debout (`arbres_after < arbres_before`) sur un rayon inspecté (`0` démontage sur souches à `0` arbre, parade, piège ou rayon non inspecté) ;
   - résolution complète préalable du Gardien en `Alerte` (`TRIG_ALERTE`, même interactif et gouverné par le rayon touché) avant démontage ;
   - immunité absolue des tuiles en `Repousse` (`LISIERE_ROOTED`, y compris retournées à `3.1` ce même tour) ;
   - retrait propre Gardien / Nid (Insectes laissés sur place) / Rêve (`T{rang}` restauré sans décalage, Défenseurs couchés en `WAITING`, arrêt immédiat des Lois passives `R7` / `R8` pour les machines suivantes du même tour).
6. Fins anticipées déverrouillées Tours `1` à `7` (priorité `Sommeil > Éveil`) :
   - Sommeil du Patron à `100 %` des Rêves (`1–2` ou `1–2–3–4`), dès l'Acte 1, fermé si `>= 1` Rêve en `Repousse`.
   - Éveil de la Forêt à `>= a + 1` Gardiens en `Repousse` + `0` percée, dès l'Acte 1, inactif si `a == 0` (`H-E-I`), Gardiens sur piste exclus.
7. Mode continuation sans biais (`continue_after_early_victory=True`) :
   - invariance bit-à-bit pré-clôture sur `B0..B3` ;
   - bascule immédiate d'objectif après Sommeil photographié (`B2` rappelle les Rêves en `Repousse` pour maximiser le Tour 8) ;
   - suivi passif des fenêtres (`post_exploit_*`), `human_eval` roundtrip et pipeline campagne `v7.3` complet (`digest < 35 Ko` + section Markdown `2quater`).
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
    load_human_traces_jsonl,
    reconstruct_state_from_trace_record,
    record_human_decision_from_state,
)
from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.worker_main import resolve_manifest_plan, run_campaign_manifest
from engine.core_engine import (
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_OISEAU_CHOIX_DE_1_3,
    DEC_OISEAU_CHOIX_JETON_1_1,
    DEC_PIEGE_ACCALMIE_5_2,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    apply_choice,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
    DEC_EFFET_TUILE,
    DecisionRequest,
    GameOver,
    is_boiuna_charge_rank,
    is_curupira_rank,
)
from engine.state import (
    BONUS_DRAW_MAX_2D6,
    BONUS_DRAW_NONE,
    BONUS_SEAT,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHARGE_MODE_SYSTEMATIC,
    CHARGE_MODE_V7_0,
    EARLY_END_V7_0,
    EARLY_END_V7_3,
    FACE_DEFINITIF,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    PATRON_CASE_GENERAL,
    PATRON_CASE_TARGETED,
    PATRON_EXTRA_SEAT,
    PROFIL_PISTE_P5_12233,
    REPOUSSE_MODE_FREE_6_1,
    REPOUSSE_MODE_PAID_2DEF,
    RULES_PRESET_NONE,
    RULES_PRESET_V7_3,
    STEP_1_2_DEAL,
    STEP_1_3_DICE,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_5_1_TACTIQUES,
    STEP_5_3_END_CHECK,
    STEP_6_3_END_TURN,
    SYNERGY_META,
    TILE_R_BASE,
    TRIG_ALERTE,
    TRIG_PARADE,
    TRIG_REVE,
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


def _finish_current_turn(
    state: GameState,
    *,
    telemetry: TelemetryTracker | None = None,
) -> DecisionRequest | GameOver:
    """Résout toutes les décisions restantes du tour courant et s'arrête à GameOver ou à la 1re décision du tour suivant."""
    start_tour = state.tour
    out = step_until_decision(state, telemetry=telemetry)
    steps = 0
    while state.tour == start_tour and not isinstance(out, GameOver):
        steps += 1
        assert steps <= 250
        apply_choice(state, choose_b0(state, out), telemetry=telemetry)
        out = step_until_decision(state, telemetry=telemetry)
    return out


def _arm_accalmie_pause(
    state: GameState,
    ray_pause: int,
    defs_p1: tuple[tuple[int, int], tuple[int, int]] = ((1, 0), (1, 1)),
    defs_p5: tuple[tuple[int, int], tuple[int, int]] = ((2, 0), (2, 1)),
) -> None:
    """Place 2 Défenseurs debout sur `(ray_pause, 1)` ET `(ray_pause, 5)` (`len(elig_p) == 2`) pour garantir `DEC_PIEGE_ACCALMIE_5_2`."""
    for (s, d), p in ((defs_p1[0], 1), (defs_p1[1], 1), (defs_p5[0], 5), (defs_p5[1], 5)):
        state.place_defender_foret(s, d, ray_pause, p, FACE_DEFINITIF, couche=False)


def _root_slot_for_test(state: GameState, slot_idx: int) -> None:
    """Enracine proprement une tuile en frontière (masque `ROOTED_SLOTS_MASK` + statut `LISIERE_ROOTED`)."""
    state.root_tile_on_frontier(slot_idx)
    state.set_lisiere_tile_state(slot_idx, LISIERE_ROOTED, 0)


def _step_to_accalmie_5_2(
    state: GameState,
    *,
    telemetry: TelemetryTracker | None = None,
) -> DecisionRequest:
    """Avance jusqu'à `DEC_PIEGE_ACCALMIE_5_2` du même tour (après `3.2` et `5.1`, avant `6.2` et `6.3`)."""
    start_tour = state.tour
    for _ in range(100):
        out = step_until_decision(state, telemetry=telemetry)
        assert not isinstance(out, GameOver)
        assert state.tour == start_tour
        if out.decision_type == DEC_PIEGE_ACCALMIE_5_2:
            return out
        apply_choice(state, choose_b0(state, out), telemetry=telemetry)
    raise AssertionError("N'a pas atteint DEC_PIEGE_ACCALMIE_5_2 dans le tour courant")


# ---------------------------------------------------------------------------
# 1. Non-régression stricte v7.0 / v7.1 / v7.2 & preset RULES_PRESET_V7_3
# ---------------------------------------------------------------------------


def test_v7_0_v7_2_non_regression_and_v7_3_preset_defaults() -> None:
    cfg_v70 = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"), exp_seed=7301, rep_id=0)
    assert cfg_v70.rules_preset == RULES_PRESET_NONE
    assert cfg_v70.patron_enabled is False
    assert cfg_v70.early_end_mode == EARLY_END_V7_0
    assert cfg_v70.early_end_min_tour() == 5
    assert cfg_v70.bonus_draw_mode == BONUS_DRAW_NONE
    assert cfg_v70.repousse_mode == REPOUSSE_MODE_FREE_6_1
    assert cfg_v70.charge_mode == CHARGE_MODE_V7_0

    cfg_v73 = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "I"),
        exp_seed=7301,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    assert cfg_v73.rules_preset == RULES_PRESET_V7_3
    assert cfg_v73.patron_enabled is True
    assert cfg_v73.early_end_mode == EARLY_END_V7_3
    assert cfg_v73.early_end_min_tour() == 1
    assert cfg_v73.profil_piste == PROFIL_PISTE_P5_12233
    assert cfg_v73.bonus_draw_mode == BONUS_DRAW_MAX_2D6
    assert cfg_v73.repousse_mode == REPOUSSE_MODE_PAID_2DEF
    assert cfg_v73.charge_mode == CHARGE_MODE_SYSTEMATIC


# ---------------------------------------------------------------------------
# 2. Sac Tour 1, dés secrets 1.3 sur CARD_PATRON & Ménage 6.3
# ---------------------------------------------------------------------------


def test_patron_in_bag_from_turn_1_secret_dice_and_menage_return() -> None:
    cfg = GameConfig(
        n_players=4,
        mode=4,
        peuples=("M", "R", "H", "O"),
        exp_seed=7302,
        rep_id=1,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    # 4 joueurs : 8 machines + 1 Sabotage initial + 1 Patron = 10 jetons au sac dès le Tour 1
    assert st.deck_len == 10
    st_chk = st.clone()
    bag_cards = [st_chk.draw_next_machine_card() for _ in range(st_chk.deck_len)]
    assert bag_cards.count(CARD_PATRON) == 1

    # Forcer l'Oiseau (seat 3) à détenir CARD_PATRON avant 1.3 : il lance 2d6 sans décision DEC_OISEAU_CHOIX_DE_1_3 !
    st.step = STEP_1_3_DICE
    st.set_player_hand(0, machine_card_code(0, MACHINE_ABATTEUSE))
    st.set_player_hand(1, machine_card_code(1, MACHINE_ABATTEUSE))
    st.set_player_hand(2, CARD_SABOTAGE)
    st.set_player_hand(3, CARD_PATRON)
    out = step_until_decision(st)
    assert isinstance(out, DecisionRequest)
    assert out.decision_type != DEC_OISEAU_CHOIX_DE_1_3
    card_o, d1_o, d2_o, lec_o, _ = st.get_player_hand(3)
    assert card_o == CARD_PATRON
    assert 1 <= d1_o <= 6 and 1 <= d2_o <= 6
    assert lec_o == 0

    # Au Ménage 6.3, Le Patron retourne systématiquement dans le sac pour le Tour 2
    st.step = STEP_6_3_END_TURN
    out2 = _finish_current_turn(st)
    assert st.tour == 2
    assert isinstance(out2, DecisionRequest)
    assert out2.decision_type == DEC_OISEAU_CHOIX_JETON_1_1
    st_chk2 = st.clone()
    rem_bag_t2 = [
        c for c in (st_chk2.draw_next_machine_card() for _ in range(st_chk2.deck_len)) if c != CARD_NONE
    ]
    all_t2_tokens = (
        [st.get_player_hand(s)[0] for s in range(3)] + list(out2.options) + rem_bag_t2
    )
    assert len(all_t2_tokens) == 10
    assert all_t2_tokens.count(CARD_PATRON) == 1


# ---------------------------------------------------------------------------
# 3. Privilège des Oiseaux face au Patron & tirage uniforme de l'ouverture
# ---------------------------------------------------------------------------


def test_oiseau_privilege_keep_or_return_patron_and_uniform_opening_draw() -> None:
    # Vérifie que lorsque l'Oiseau remet CARD_PATRON au sac, la pioche d'ouverture 3.2
    # tire uniformément parmi tous les jetons restants (et non pas systématiquement CARD_PATRON !).
    outcomes_case_b: set[int] = set()
    for seed_off in range(24):
        cfg = GameConfig(
            n_players=3,
            mode=4,
            peuples=("M", "H", "O"),
            exp_seed=7400 + seed_off,
            rep_id=0,
            rules_preset=RULES_PRESET_V7_3,
        )
        st = GameState(cfg)
        assert st.step == STEP_1_2_DEAL
        # Ordre de pioche M (seat 0), H (seat 1), puis O (seat 2) voit 2 jetons : c0=M0_BULL, c1=CARD_PATRON
        custom_bag = [
            machine_card_code(0, MACHINE_ABATTEUSE),
            machine_card_code(1, MACHINE_ABATTEUSE),
            machine_card_code(0, MACHINE_BULLDOZER),
            CARD_PATRON,
            machine_card_code(1, MACHINE_BULLDOZER),
            machine_card_code(2, MACHINE_ABATTEUSE),
            machine_card_code(2, MACHINE_BULLDOZER),
            CARD_SABOTAGE,
            CARD_SABOTAGE,
        ]
        st._store_deck_cards(custom_bag)  # pyright: ignore[reportPrivateUsage]
        dec = step_until_decision(st)
        assert isinstance(dec, DecisionRequest)
        assert dec.decision_type == DEC_OISEAU_CHOIX_JETON_1_1
        assert CARD_PATRON in dec.options

        # Au Tour 1 avec toutes ses machines normales et 0 tuile active adverse, B2 remet Le Patron au sac !
        b2_pick = choose_b2(st, dec)
        assert b2_pick == machine_card_code(0, MACHINE_BULLDOZER)

        trk = TelemetryTracker()
        apply_choice(st, b2_pick, telemetry=trk)
        assert trk.patron_oiseau_seen == 1
        assert trk.patron_oiseau_returned == 1

        # Résoudre uniquement le Tour 1 : trk.patron_case_b_total vaut 1 ssi l'ouverture 3.2 a tiré CARD_PATRON
        _finish_current_turn(st, telemetry=trk)
        outcomes_case_b.add(trk.patron_case_b_total)

    # Sur 24 graines distinctes avec 6 jetons restants au sac (dont 1 Patron),
    # Le Patron sort parfois en Cas B (1) et le plus souvent non (0) !
    assert outcomes_case_b == {0, 1}


def test_oiseau_b2_keeps_patron_when_own_machines_retired_and_table_exposed() -> None:
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "H", "O"),
        exp_seed=7450,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    # Les 2 machines du rayon d'Oiseau (seat 2) sont déjà retirées -> 0 risque d'auto-extraction !
    st.set_machine_pos_status(2, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    st.set_machine_pos_status(2, MACHINE_BULLDOZER, 0, MACHINE_STATUS_RETIRED)
    # De plus, des Rêves et Gardiens actifs sont présents sur les autres rayons (menacés par un Cas B surprise)
    slot_r = next(
        i for i, tid in enumerate(cfg.lisiere_slots) if SYNERGY_META[tid][0] == FAMILLE_REVE
    )
    r_code = tile_id_to_code(cfg.lisiere_slots[slot_r])
    st.set_lisiere_tile_state(slot_r, LISIERE_CONSTRUCTED, 0)
    st.set_tactique_at_rank(0, r_code)

    custom_bag = [
        machine_card_code(0, MACHINE_ABATTEUSE),
        machine_card_code(1, MACHINE_ABATTEUSE),
        CARD_PATRON,
        machine_card_code(0, MACHINE_BULLDOZER),
        machine_card_code(1, MACHINE_BULLDOZER),
    ]
    st._store_deck_cards(custom_bag)  # pyright: ignore[reportPrivateUsage]
    dec = step_until_decision(st)
    assert isinstance(dec, DecisionRequest)
    assert dec.decision_type == DEC_OISEAU_CHOIX_JETON_1_1
    assert choose_b2(st, dec) == CARD_PATRON


# ---------------------------------------------------------------------------
# 4. Séquence stricte 3.2 : Cas A (2, 1, 0 extraites + Ibijau G12) & Cas B
# ---------------------------------------------------------------------------


def test_patron_case_a_2_extracted_max_min_zero_discarded_and_ibijau_blocked() -> None:
    # M-O-E possède G12 L'Ibijau (O_E, sur TRIG_REVE) et R7 Le Curupira (E_M, Loi passive sans effet d'ouverture)
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "O", "E"),
        exp_seed=7501,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    slot_g12 = st.find_lisiere_slot_by_tile_id("G12")
    slot_r7 = st.find_lisiere_slot_by_tile_id("R7")
    assert slot_g12 is not None and slot_r7 is not None
    st.set_lisiere_tile_state(slot_g12, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_REVE, 12, False)
    st.set_lisiere_tile_state(slot_r7, LISIERE_CONSTRUCTED, 0)
    st.set_tactique_at_rank(0, TILE_R_BASE + 7)
    st.place_defender_reve_activation(2, 1, FACE_DEFINITIF, def_idx=0)  # allume TRIG_REVE en 3.2 !
    _arm_accalmie_pause(st, 1, ((0, 0), (0, 1)), ((1, 0), (1, 1)))

    st.step = STEP_3_1_CONSTRUCT
    # Seat 0 détient CARD_PATRON avec dés (2, 6) ; ses 2 machines sont dans le sac restant !
    st.set_player_hand(0, CARD_PATRON, 2, 6, 0, 0)
    st.set_player_hand(1, CARD_SABOTAGE, 0, 0, 0, 0)
    st.set_player_hand(2, CARD_SABOTAGE, 0, 0, 0, 0)
    # Le sac restant ne contient QUE les 2 machines de seat 0 et 1 Sabotage :
    # comme Cas A extrait les 2 machines AVANT la pioche d'ouverture, la pioche d'ouverture DOIT tirer CARD_SABOTAGE !
    st._store_deck_cards(  # pyright: ignore[reportPrivateUsage]
        [
            machine_card_code(0, MACHINE_ABATTEUSE),
            machine_card_code(0, MACHINE_BULLDOZER),
            CARD_SABOTAGE,
        ]
    )

    trk = TelemetryTracker()
    ibijau_options: tuple[Any, ...] = ()
    for _ in range(30):
        out = step_until_decision(st, telemetry=trk)
        assert isinstance(out, DecisionRequest)
        if out.decision_type == DEC_EFFET_TUILE and out.context.get("slot_id") == "G12":
            ibijau_options = out.options
        if out.decision_type == DEC_PIEGE_ACCALMIE_5_2:
            break
        apply_choice(st, choose_b0(st, out), telemetry=trk)

    assert st.patron_case_this_turn == PATRON_CASE_TARGETED
    assert st.inspected_rays_mask == (1 << 0)
    assert st.patron_extracted_count == 2
    assert trk.patron_case_a_total == 1
    assert trk.patron_case_a_ext2 == 1

    # Abatteuse en seat 0 avec max(2, 6) = 6 ; Bulldozer en PATRON_EXTRA_SEAT avec min(2, 6) = 2
    c0, _, _, lec0, _ = st.get_player_hand(0)
    cp, _, _, lecp, _ = st.get_player_hand(PATRON_EXTRA_SEAT)
    cb, cbd1, cbd2, cblec, _ = st.get_player_hand(BONUS_SEAT)
    assert c0 == machine_card_code(0, MACHINE_ABATTEUSE)
    assert lec0 == 6
    assert cp == machine_card_code(0, MACHINE_BULLDOZER)
    assert lecp == 2
    # La pioche supplémentaire n'a pu tirer aucune des deux machines déjà extraites -> CARD_SABOTAGE sans effet (0 dé)
    assert cb == CARD_SABOTAGE
    assert (cbd1, cbd2, cblec) == (0, 0, 0)
    # Aucun dé écarté ne subsiste devant seat 0 ni PATRON_EXTRA_SEAT -> L'Ibijau n'a aucune cible !
    assert st.get_player_discarded_die(0) == 0
    assert st.get_player_discarded_die(PATRON_EXTRA_SEAT) == 0
    assert ibijau_options == ()


def test_patron_case_a_1_extracted_keeps_min_discarded_and_ibijau_can_target() -> None:
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "O", "E"),
        exp_seed=7502,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    # Mettre l'Abatteuse de seat 0 en Ratissage -> seul le Bulldozer de seat 0 est dans le sac !
    st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 5, MACHINE_STATUS_RATISSAGE)
    slot_g12 = st.find_lisiere_slot_by_tile_id("G12")
    slot_r7 = st.find_lisiere_slot_by_tile_id("R7")
    assert slot_g12 is not None and slot_r7 is not None
    st.set_lisiere_tile_state(slot_g12, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_REVE, 12, False)
    st.set_lisiere_tile_state(slot_r7, LISIERE_CONSTRUCTED, 0)
    st.set_tactique_at_rank(0, TILE_R_BASE + 7)
    st.place_defender_reve_activation(2, 1, FACE_DEFINITIF, def_idx=0)

    st.step = STEP_3_1_CONSTRUCT
    # Seat 0 détient CARD_PATRON avec dés (2, 5) -> 1 machine extraite reçoit max=5, dé écarté visible = 2 !
    st.set_player_hand(0, CARD_PATRON, 2, 5, 0, 0)
    st.set_player_hand(1, CARD_SABOTAGE, 0, 0, 0, 0)
    st.set_player_hand(2, CARD_SABOTAGE, 0, 0, 0, 0)
    st._store_deck_cards([machine_card_code(0, MACHINE_BULLDOZER), CARD_SABOTAGE])  # pyright: ignore[reportPrivateUsage]

    trk = TelemetryTracker()
    ibijau_targets: list[Any] = []
    for _ in range(30):
        out = step_until_decision(st, telemetry=trk)
        assert isinstance(out, DecisionRequest)
        if out.decision_type == DEC_EFFET_TUILE and out.context.get("slot_id") == "G12":
            ibijau_targets = [o for o in out.options if o != "PASSER"]
            assert 0 in ibijau_targets
            # Choisir activement le siège 0 pour vérifier que L'Ibijau déplace son dé de 5 vers 2 !
            apply_choice(st, 0, telemetry=trk)
            break
        apply_choice(st, choose_b0(st, out), telemetry=trk)

    assert st.patron_case_this_turn == PATRON_CASE_TARGETED
    assert st.patron_extracted_count == 1
    assert trk.patron_case_a_ext1 == 1
    assert st.get_player_discarded_die(0) == 2
    assert 0 in ibijau_targets
    _, _, _, lec0, _ = st.get_player_hand(0)
    assert lec0 == 2


def test_patron_case_a_0_extracted_and_case_b_general_inspection() -> None:
    # 1) Cas A avec 0 machine extraite (les 2 machines de seat 0 ont déjà été piochées par seats 1 et 2)
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "H", "O"),
        exp_seed=7503,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    _arm_accalmie_pause(st, 2)
    st.step = STEP_3_1_CONSTRUCT
    st.set_player_hand(0, CARD_PATRON, 3, 6, 0, 0)
    st.set_player_hand(1, machine_card_code(0, MACHINE_ABATTEUSE), 4, 4, 4, 0)
    st.set_player_hand(2, machine_card_code(0, MACHINE_BULLDOZER), 5, 5, 5, 0)
    st._store_deck_cards([CARD_SABOTAGE])  # pyright: ignore[reportPrivateUsage]
    trk = TelemetryTracker()
    _step_to_accalmie_5_2(st, telemetry=trk)
    assert st.patron_case_this_turn == PATRON_CASE_TARGETED
    assert st.patron_extracted_count == 0
    assert trk.patron_case_a_ext0 == 1
    assert st.get_player_discarded_die(0) == 3

    # 2) Cas B : CARD_PATRON révélé par la pioche supplémentaire d'ouverture
    st_b = GameState(cfg)
    _arm_accalmie_pause(st_b, 2)
    st_b.step = STEP_3_1_CONSTRUCT
    st_b.set_player_hand(0, CARD_SABOTAGE, 0, 0, 0, 0)
    st_b.set_player_hand(1, CARD_SABOTAGE, 0, 0, 0, 0)
    st_b.set_player_hand(2, CARD_SABOTAGE, 0, 0, 0, 0)
    st_b._store_deck_cards([CARD_PATRON])  # pyright: ignore[reportPrivateUsage]
    trk_b = TelemetryTracker()
    _step_to_accalmie_5_2(st_b, telemetry=trk_b)
    assert st_b.patron_case_this_turn == PATRON_CASE_GENERAL
    assert st_b.inspected_rays_mask == 0b111
    assert trk_b.patron_case_b_total == 1
    cb_card, cb_d1, cb_d2, cb_lec, _ = st_b.get_player_hand(BONUS_SEAT)
    assert cb_card == CARD_PATRON
    assert (cb_d1, cb_d2, cb_lec) == (0, 0, 0)


# ---------------------------------------------------------------------------
# 5. Démontage Étape 5 : condition A2 (>=1 arbre perdu), Alerte avant démontage,
#    immunité Repousse, et cessation immédiate des Lois R7 / R8
# ---------------------------------------------------------------------------


def test_patron_dismantle_requires_tree_loss_not_zero_tree_stump_and_spares_repousse() -> None:
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "R", "I"),
        exp_seed=7601,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    _arm_accalmie_pause(st, 1)
    # Trouver les 2 tuiles gouvernées par seat 0 (M) : l'une active sur la piste, l'autre déjà en Repousse !
    m_slots = [
        i for i, tid in enumerate(cfg.lisiere_slots) if SYNERGY_META[tid][1] == "M"
    ]
    assert len(m_slots) == 2
    slot_active, slot_rooted = m_slots[0], m_slots[1]
    tid_active = cfg.lisiere_slots[slot_active]
    assert SYNERGY_META[tid_active][0] == FAMILLE_GARDIEN
    g_num = int(tid_active[1:])
    st.set_lisiere_tile_state(slot_active, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_PARADE, g_num, False)
    _root_slot_for_test(st, slot_rooted)

    # Cas 1 (A2) : Bulldozer frappe une parcelle de souches à 0 arbre debout sous inspection -> 0 arbre coupé -> 0 démontage !
    st.set_parcel_arbres_souches(0, 2, 0, 2)  # p=2 a 0 arbre debout, 2 souches
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st.set_patron_general_inspection()
    st.step = STEP_5_1_TACTIQUES
    # Rang 1 en Acte 1 = Sur place (Charge) -> frappe (0, 2) qui a 0 arbre debout (devient Route, mais 0 arbre coupé !)
    st.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 1, 1, 1, 1)
    st.set_player_hand(1, CARD_NONE)
    st.set_player_hand(2, CARD_NONE)
    trk1 = TelemetryTracker()
    _step_to_accalmie_5_2(st, telemetry=trk1)
    assert st.is_route_forestiere(0, 2)
    assert trk1.patron_dismantled_total == 0
    assert st.get_lisiere_tile_state(slot_active)[0] == LISIERE_CONSTRUCTED
    assert st.get_gardien_at_case(TRIG_PARADE)[0] == g_num

    # Cas 2 : Abatteuse coupe >= 1 arbre sur (0, 3) sous inspection -> slot_active démonté, slot_rooted intact !
    st2 = GameState(cfg)
    _arm_accalmie_pause(st2, 1)
    st2.set_lisiere_tile_state(slot_active, LISIERE_CONSTRUCTED, 0)
    st2.place_defender_lisiere_tile(0, 0, slot_active, FACE_DEFINITIF)  # 1 pion orphelin 1/2 dessus !
    st2.set_gardien_at_case(TRIG_PARADE, g_num, True)  # même incliné à 90°, il doit être démonté !
    _root_slot_for_test(st2, slot_rooted)
    # Mettre aussi un Nid actif de I (seat 2) avec 2 Insectes sur (2, 2) pour vérifier que les Insectes restent !
    i_nid_slot = next(
        i
        for i, tid in enumerate(cfg.lisiere_slots)
        if SYNERGY_META[tid][1] == "I" and tid.startswith("M")
    )
    m_num = int(cfg.lisiere_slots[i_nid_slot][1:])
    st2.set_lisiere_tile_state(i_nid_slot, LISIERE_CONSTRUCTED, 0)
    st2.set_parcel_nid(2, 2, m_num, False)
    st2.set_parcel_insectes(2, 2, 2)

    st2.set_patron_general_inspection()
    st2.step = STEP_5_1_TACTIQUES
    st2.set_player_hand(0, machine_card_code(0, MACHINE_ABATTEUSE), 1, 1, 1, 1)  # frappe (0, 3) : 2 -> 1 arbre
    st2.set_player_hand(1, machine_card_code(2, MACHINE_ABATTEUSE), 1, 1, 1, 1)  # frappe (2, 3) : 2 -> 1 arbre
    st2.set_player_hand(2, CARD_NONE)
    trk2 = TelemetryTracker()
    _step_to_accalmie_5_2(st2, telemetry=trk2)

    assert st2.get_lisiere_tile_state(slot_active) == (LISIERE_UNCONSTRUCTED, 0)
    assert st2.get_gardien_at_case(TRIG_PARADE) == (0, False)
    assert st2.decode_def_loc(st2.get_player_def_loc_raw(0, 0))[0] == "WAITING"
    assert st2.get_lisiere_tile_state(slot_rooted)[0] == LISIERE_ROOTED
    # Le Nid de I a été démonté, mais ses 2 Insectes sur (2, 2) sont intacts !
    assert st2.get_lisiere_tile_state(i_nid_slot)[0] == LISIERE_UNCONSTRUCTED
    assert st2.get_parcel_nid(2, 2) == (0, False)
    assert st2.get_parcel_insectes(2, 2) == 2
    assert trk2.patron_dismantled_gardiens >= 1
    assert trk2.patron_dismantled_nids >= 1


def test_patron_alerte_resolves_completely_before_dismantle_even_when_governed_by_victim() -> None:
    # G7 Le Tapir appartient à M (seat 0) et peut être posé sur TRIG_ALERTE.
    # Si le rayon 0 perd un arbre sous inspection et déclenche Alerte,
    # G7 DOIT résoudre complètement son choix interactif d'Alerte AVANT d'être démonté par Le Patron !
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "R", "H"),
        exp_seed=7605,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    _arm_accalmie_pause(st, 1)
    slot_g7 = st.find_lisiere_slot_by_tile_id("G7")
    assert slot_g7 is not None
    assert SYNERGY_META["G7"][1] == "M"  # gouverné par seat 0 !
    st.set_lisiere_tile_state(slot_g7, LISIERE_CONSTRUCTED, 0)
    st.set_gardien_at_case(TRIG_ALERTE, 7, False)
    # Préparer une Route existante en (0, 1) et 1 pion couché pour que G7 propose un choix interactif sur Alerte !
    st.set_parcel_arbres_souches(0, 1, 0, 0)
    st.mark_defender_waiting(0, 0)

    st.set_patron_targeted_visit(0, extracted_count=1, has_min_discarded_die=True)
    st.step = STEP_5_1_TACTIQUES
    st.set_player_hand(0, machine_card_code(0, MACHINE_ABATTEUSE), 1, 4, 4, 1)  # frappe (0, 3) -> perd 1 arbre !
    st.set_player_hand(1, CARD_NONE)
    st.set_player_hand(2, CARD_NONE)

    saw_g7_decision_while_still_constructed = False
    trk = TelemetryTracker()
    for _ in range(25):
        out = step_until_decision(st, telemetry=trk)
        assert isinstance(out, DecisionRequest)
        assert st.tour == 1
        if out.decision_type == DEC_PIEGE_ACCALMIE_5_2:
            break
        if out.decision_type == DEC_EFFET_TUILE and out.context.get("slot_id") == "G7":
            # Au moment où G7 demande son choix d'Alerte, il n'est PAS encore démonté !
            assert st.get_lisiere_tile_state(slot_g7)[0] == LISIERE_CONSTRUCTED
            saw_g7_decision_while_still_constructed = True
            route_opt = next(
                o for o in out.options if isinstance(o, tuple) and o[:3] == (0, 0, "ROUTE")
            )
            apply_choice(st, route_opt, telemetry=trk)
            continue
        apply_choice(st, choose_b0(st, out), telemetry=trk)

    assert saw_g7_decision_while_still_constructed is True
    # L'effet de G7 a bien placé le garde debout sur la Route (0, 1), PUIS Le Patron a démonté G7 !
    assert st.decode_def_loc(st.get_player_def_loc_raw(0, 0))[:3] == ("ROUTE", 0, 1)
    assert st.get_lisiere_tile_state(slot_g7)[0] == LISIERE_UNCONSTRUCTED
    assert st.get_gardien_at_case(TRIG_ALERTE) == (0, False)


def test_patron_dismantle_reve_restores_tactique_no_shift_and_stops_r7_r8_immediately() -> None:
    # A) R8 La Boiúna (E_R, gouvernée par E = seat 1) et R4 (H_R, gouvernée par H = seat 2) sur R-E-H
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("R", "E", "H"),
        exp_seed=7610,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st = GameState(cfg)
    _arm_accalmie_pause(st, 0, ((0, 0), (0, 1)), ((2, 0), (2, 1)))
    slot_r8 = st.find_lisiere_slot_by_tile_id("R8")
    slot_r4 = st.find_lisiere_slot_by_tile_id("R4")
    assert slot_r8 is not None and slot_r4 is not None
    # R8 au rang 4 (index 3, normalement Assaut en Acte 1 !) et R4 au rang 5 (index 4)
    st.set_lisiere_tile_state(slot_r8, LISIERE_CONSTRUCTED, 0)
    st.set_tactique_at_rank(3, TILE_R_BASE + 8)
    st.set_lisiere_tile_state(slot_r4, LISIERE_CONSTRUCTED, 0)
    st.set_tactique_at_rank(4, TILE_R_BASE + 4)
    # Poser 1 Défenseur couché sur R8 (rang 4) pour vérifier qu'il part en WAITING au démontage
    st.place_defender_reve_activation(1, 4, FACE_DEFINITIF, def_idx=0)
    st.lay_down_all_defenders_on_reve(4)
    assert is_boiuna_charge_rank(st, 4) is True

    # Visite ciblée sur le rayon 1 (E) :
    # - Rang 1 : Abatteuse du rayon 1 (E) frappe (1, 3) et coupe 1 arbre -> R8 (gouverné par E) est démonté,
    #   tandis que R4 (gouverné par H) reste intact au rang 5 sans décalage !
    # - Rang 4 : Abatteuse du rayon 2 (H) est liée au rang 4 (restauré en T4 Assaut Acte 1).
    #   Comme R8 a cessé IMMÉDIATEMENT, cette attaque au rang 4 s'exécute en ASSAUT (0 jeton Rouge ajouté !).
    st.set_patron_targeted_visit(1, extracted_count=1, has_min_discarded_die=True)
    st.step = STEP_5_1_TACTIQUES
    st.set_player_hand(0, machine_card_code(1, MACHINE_ABATTEUSE), 1, 1, 1, 1)
    st.set_player_hand(1, machine_card_code(2, MACHINE_ABATTEUSE), 4, 4, 4, 4)
    st.set_player_hand(2, CARD_NONE)

    reds_before, _ = st.get_machine_tokens(2, MACHINE_ABATTEUSE)
    trk = TelemetryTracker()
    _step_to_accalmie_5_2(st, telemetry=trk)

    assert st.get_tactique_at_rank(3) == 4
    assert st.get_tactique_at_rank(4) == TILE_R_BASE + 4
    assert is_boiuna_charge_rank(st, 4) is False
    assert st.decode_def_loc(st.get_player_def_loc_raw(1, 0))[0] == "WAITING"
    reds_after, _ = st.get_machine_tokens(2, MACHINE_ABATTEUSE)
    assert reds_after == reds_before  # Assaut pur (R8 n'était plus actif au rang 4 !)

    # B) R7 Le Curupira (E_M, gouverné par E = seat 1) sur M-E-H : cessation immédiate du pré-recul !
    cfg7 = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "E", "H"),
        exp_seed=7611,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st7 = GameState(cfg7)
    _arm_accalmie_pause(st7, 0, ((0, 0), (0, 1)), ((2, 0), (2, 1)))
    slot_r7 = st7.find_lisiere_slot_by_tile_id("R7")
    assert slot_r7 is not None
    st7.set_lisiere_tile_state(slot_r7, LISIERE_CONSTRUCTED, 0)
    st7.set_tactique_at_rank(3, TILE_R_BASE + 7)
    assert is_curupira_rank(st7, 4) is True

    st7.set_patron_targeted_visit(1, extracted_count=1, has_min_discarded_die=True)
    st7.step = STEP_5_1_TACTIQUES
    st7.set_player_hand(0, machine_card_code(1, MACHINE_ABATTEUSE), 1, 1, 1, 1)  # démonte R7 au rang 1 !
    st7.set_player_hand(1, machine_card_code(2, MACHINE_ABATTEUSE), 4, 4, 4, 4)  # attaque au rang 4 sans pré-recul !
    st7.set_player_hand(2, CARD_NONE)
    _step_to_accalmie_5_2(st7)
    assert is_curupira_rank(st7, 4) is False
    # L'Abatteuse du rayon 2 (partie de p=3 sur T4 = Sur place) n'a PAS reculé en p=2 !
    assert st7.get_machine_pos_status(2, MACHINE_ABATTEUSE)[0] == 3


# ---------------------------------------------------------------------------
# 6. Fins anticipées déverrouillées v7.3 (Tours 1–7, priorité Sommeil > Éveil)
# ---------------------------------------------------------------------------


def test_v7_3_sommeil_100_pct_reves_act1_repousse_closes_and_priority_over_eveil() -> None:
    # 1) 2 Peuples oniriques (H, E) -> exige 4 Rêves aux rangs 1–2–3–4 (3 Rêves sur 4 NE suffisent PAS en v7.3 !)
    cfg_2oni = GameConfig(
        n_players=3,
        mode=4,
        peuples=("H", "E", "M"),
        exp_seed=7701,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    reve_slots = [
        (i, tile_id_to_code(tid))
        for i, tid in enumerate(cfg_2oni.lisiere_slots)
        if SYNERGY_META[tid][0] == FAMILLE_REVE
    ]
    assert len(reve_slots) == 4

    # Seulement 3 Rêves aux rangs 1-2-3 au Tour 2 -> PAS de Sommeil !
    st_3 = GameState(cfg_2oni)
    st_3.tour = 2
    for rank_i in range(3):
        sl_i, r_code = reve_slots[rank_i]
        st_3.set_lisiere_tile_state(sl_i, LISIERE_CONSTRUCTED, 0)
        st_3.set_tactique_at_rank(rank_i, r_code)
    st_3.step = STEP_5_3_END_CHECK
    _finish_current_turn(st_3)
    assert st_3.tour == 3  # la partie a continué

    # Les 4 Rêves aux rangs 1-2-3-4 dès le Tour 2 (Acte 1 !) + condition d'Éveil (2 Gardiens en Repousse, 0 percée)
    # -> Sommeil du Patron gagne immédiatement au Tour 2 ET prime sur l'Éveil !
    st_4 = GameState(cfg_2oni)
    st_4.tour = 2
    for rank_i in range(4):
        sl_i, r_code = reve_slots[rank_i]
        st_4.set_lisiere_tile_state(sl_i, LISIERE_CONSTRUCTED, 0)
        st_4.set_tactique_at_rank(rank_i, r_code)
    gard_slots = [
        i
        for i, tid in enumerate(cfg_2oni.lisiere_slots)
        if SYNERGY_META[tid][0] == FAMILLE_GARDIEN
    ]
    for gs in gard_slots[:2]:  # a=1 (M seul Animal sauvage) -> a+1 = 2 Gardiens en Repousse !
        _root_slot_for_test(st_4, gs)
    st_4.set_tour_marker_tilted(False)
    st_4.step = STEP_5_3_END_CHECK
    out = step_until_decision(st_4)
    assert isinstance(out, GameOver)
    assert out.tour_fin == 2
    assert out.cause_fin == CAUSE_REVE_RANG_1

    # Si 1 seul des 4 Rêves est en Repousse, Sommeil devient définitivement impossible -> l'Éveil prend le relais !
    st_rep = GameState(cfg_2oni)
    st_rep.tour = 2
    _root_slot_for_test(st_rep, reve_slots[0][0])
    for rank_i in range(3):
        sl_i, r_code = reve_slots[rank_i + 1]
        st_rep.set_lisiere_tile_state(sl_i, LISIERE_CONSTRUCTED, 0)
        st_rep.set_tactique_at_rank(rank_i, r_code)
    for gs in gard_slots[:2]:
        _root_slot_for_test(st_rep, gs)
    st_rep.set_tour_marker_tilted(False)
    st_rep.step = STEP_5_3_END_CHECK
    out_ev = step_until_decision(st_rep)
    assert isinstance(out_ev, GameOver)
    assert out_ev.tour_fin == 2
    assert out_ev.cause_fin == CAUSE_REVEIL_GARDIENS


def test_v7_3_eveil_requires_rooted_gardiens_not_track_and_disabled_when_a_eq_0() -> None:
    # 1) Sur a=1 (M-H-E), 4 Gardiens sur La Piste des Gardiens (LISIERE_CONSTRUCTED) mais 0 en Repousse -> PAS d'Éveil !
    cfg_a1 = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "H", "E"),
        exp_seed=7705,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st_trk = GameState(cfg_a1)
    st_trk.tour = 6
    g_slots = [
        (i, int(tid[1:]))
        for i, tid in enumerate(cfg_a1.lisiere_slots)
        if SYNERGY_META[tid][0] == FAMILLE_GARDIEN
    ]
    for case_idx, (sl_i, g_num) in enumerate(g_slots[:2], start=1):
        st_trk.set_lisiere_tile_state(sl_i, LISIERE_CONSTRUCTED, 0)
        st_trk.set_gardien_at_case(case_idx, g_num, False)
    st_trk.set_tour_marker_tilted(False)
    st_trk.step = STEP_5_3_END_CHECK
    _finish_current_turn(st_trk)
    assert st_trk.tour == 7  # pas d'Éveil sans Repousse !

    # 2) Sur H-E-I (a = 0 Animal sauvage), même avec tous les Gardiens en Repousse et 0 percée -> Éveil inactif !
    cfg_a0 = GameConfig(
        n_players=3,
        mode=4,
        peuples=("H", "E", "I"),
        exp_seed=7706,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
    )
    st_a0 = GameState(cfg_a0)
    st_a0.tour = 5
    for i, tid in enumerate(cfg_a0.lisiere_slots):
        if SYNERGY_META[tid][0] == FAMILLE_GARDIEN:
            _root_slot_for_test(st_a0, i)
    st_a0.set_tour_marker_tilted(False)
    st_a0.step = STEP_5_3_END_CHECK
    _finish_current_turn(st_a0)
    assert st_a0.tour == 6


# ---------------------------------------------------------------------------
# 7. Continuation sans biais : invariance pré-clôture, bascule d'objectif B2,
#    spectre complet B0..B3, human_eval & pipeline de campagne v7.3
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bot_k", ["B0", "B1", "B2", "B3"])
def test_v7_3_continuation_pre_closure_bit_for_bit_invariance(bot_k: str) -> None:
    """Vérifie que `continue_after_early_victory=True` ne modifie strictement AUCUNE décision
    ni aucun tirage PRNG avant `T_exploit` en `v7.3`.
    """
    base_kw: dict[str, Any] = {
        "n_players": 3,
        "mode": 4,
        "peuples": ("M", "O", "H"),
        "exp_seed": 7800,
        "rules_preset": RULES_PRESET_V7_3,
    }
    max_reps = 3 if bot_k == "B3" else 12
    for rep in range(max_reps):
        st_stop = GameState(GameConfig(**base_kw, rep_id=rep, continue_after_early_victory=False))
        res_stop, tr_stop, _ = _step_all_decisions_recorded(st_stop, bot_k)
        assert isinstance(res_stop, GameOver)
        if res_stop.tour_fin < 8:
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


def test_v7_3_post_sommeil_continuation_switches_b2_objective_to_recall_reves() -> None:
    """Vérifie qu'avant Sommeil, `B2` refuse de rappeler un Rêve en `Repousse` (pour ne pas tuer le Sommeil),
    mais qu'aussitôt `post_early_victory=True` franchi en mode continuation, `B2` valorise fortement
    le rappel de ce même Rêve pour régénérer des souches en vue du Tour 8 !
    """
    cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "O", "H"),  # 1 seul Peuple onirique (H) -> Sommeil à 2 Rêves aux rangs 1–2
        exp_seed=7850,
        rep_id=0,
        rules_preset=RULES_PRESET_V7_3,
        continue_after_early_victory=True,
    )
    st = GameState(cfg)
    out = step_until_decision(st)
    while st.step != STEP_2_1_DEF1:
        assert isinstance(out, DecisionRequest)
        apply_choice(st, choose_b2(st, out))
        out = step_until_decision(st)
    assert st.step == STEP_2_1_DEF1
    st.tour = 5

    reve_slots = [
        (i, tile_id_to_code(tid))
        for i, tid in enumerate(cfg.lisiere_slots)
        if SYNERGY_META[tid][0] == FAMILLE_REVE
    ]
    assert len(reve_slots) == 2
    for rk_i, (sl_i, r_code) in enumerate(reve_slots):
        st.set_lisiere_tile_state(sl_i, LISIERE_CONSTRUCTED, 0)
        st.set_tactique_at_rank(rk_i, r_code)
    # Créer des souches disponibles pour que la Repousse rapporte de vrais arbres !
    for r in range(3):
        st.set_parcel_arbres_souches(r, 2, 0, 2)
        st.set_parcel_arbres_souches(r, 3, 0, 2)

    target_reve_slot = reve_slots[0][0]
    target_reve_tid = cfg.lisiere_slots[target_reve_slot]
    seat_h = cfg.seat_of_peuple("H")
    assert seat_h is not None
    # Avant la victoire anticipée (post_early_victory == False) : rappeler ce Rêve détruit 100 % du Sommeil -> net_recall < 0 !
    obs_before = st.get_observation(seat_h)
    belief_before = build_belief_summary(obs_before, cfg)
    res_b, trig_b = compute_b2_resource_and_trigger_values_trees(obs_before, cfg, belief_before)
    net_recall_before = score_tile_recall_trees(
        obs_before, cfg, target_reve_tid, target_reve_slot, res_b, trig_b
    )
    score_before = score_target_b2(
        obs_before, cfg, belief_before, ("LISIERE", target_reve_slot), True
    )
    # Après la victoire anticipée photographiée (post_early_victory == True) : Sommeil déjà acquis -> B2 rappelle le Rêve !
    st.post_early_victory = True
    obs_after = st.get_observation(seat_h)
    belief_after = build_belief_summary(obs_after, cfg)
    res_a, trig_a = compute_b2_resource_and_trigger_values_trees(obs_after, cfg, belief_after)
    net_recall_after = score_tile_recall_trees(
        obs_after, cfg, target_reve_tid, target_reve_slot, res_a, trig_a
    )
    score_after = score_target_b2(
        obs_after, cfg, belief_after, ("LISIERE", target_reve_slot), True
    )
    assert net_recall_before < 0.0
    assert score_before <= 5.0
    assert net_recall_after > 0.35
    assert score_after > 35.0
    assert score_after > 7.0 * score_before


@pytest.mark.parametrize("bot_k", ["B0", "B1", "B2", "B2_OPEN", "B3"])
def test_v7_3_full_games_all_bots_and_human_trace_roundtrip(bot_k: str) -> None:
    peuples_by_bot = {
        "B0": ("M", "R", "H"),
        "B1": ("M", "O", "E", "I"),
        "B2": ("M", "R", "O", "H", "I"),
        "B2_OPEN": ("M", "H", "O", "I", "R", "E"),
        "B3": ("M", "O", "H"),
    }
    peuples = peuples_by_bot[bot_k]
    cfg = GameConfig(
        n_players=len(peuples),
        mode=4,
        peuples=peuples,
        exp_seed=7890,
        rep_id=1,
        rules_preset=RULES_PRESET_V7_3,
        continue_after_early_victory=True,
    )
    st = GameState(cfg)
    res, _, trk = _step_all_decisions_recorded(st, bot_k)
    assert isinstance(res, GameOver)
    assert res.cause_fin in (CAUSE_TOUR_8, CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS)
    assert trk.summary().mem_debt_score == 0
    assert sum(trk.patron_case_a_by_turn) == trk.patron_case_a_total
    assert sum(trk.patron_case_b_by_turn) == trk.patron_case_b_total
    assert sum(trk.patron_dismantled_by_turn) == trk.patron_dismantled_total

    if bot_k == "B2":
        st_tr = GameState(cfg)
        step_until_decision(st_tr)
        rec = record_human_decision_from_state(
            st_tr,
            0,
            ("FORET", 0, 2),
            game_id="v73_trace_roundtrip",
            decision_id=1,
            is_first_defender=True,
        )
        rebuilt = reconstruct_state_from_trace_record(rec)
        assert rebuilt.cfg.patron_enabled is True
        assert rebuilt.cfg.early_end_mode == EARLY_END_V7_3


def test_v7_3_campaign_pipeline_end_to_end_tmp_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest: dict[str, Any] = {
        "schema_version": "7.0.0",
        "campaign_name": "test_v73_e2e_tmp",
        "description": "Validation pipeline v7.3 (Le Patron, fins T1-T7 & continuation T8) isolée dans tmp_path",
        "mode": 4,
        "seed": 7999,
        "player_counts": [4],
        "base_instance": {"peuples_cercle": ["M", "H", "E", "I"]},
        "games_per_configuration": 1,
        "bots": ["B2", "B3"],
        "rules_preset": "V7_3",
        "continue_after_early_victory": True,
        "b3_config": {
            "reps_cap_per_table": 1,
            "n_determinizations": 1,
            "max_determinizations": 1,
            "max_candidates": 2,
            "horizon_turns": 1,
        },
        "include_v64_ockham_audit": True,
        "extract_remarkable_traces": {"enabled": True, "max_games": 2},
        "report_output": {"executive_max_bytes": 34000},
    }
    manifest_path = tmp_path / "test_v73_e2e_tmp.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    plan = resolve_manifest_plan(manifest)
    assert plan["rules_preset"] == "V7_3"
    assert plan["patron_modes"] == (True,)
    assert plan["early_end_modes"] == ("V7_3",)
    assert plan["bonus_draw_modes"] == ("MAX_2D6",)
    assert plan["repousse_modes"] == ("PAID_2DEF",)
    assert plan["charge_modes"] == ("CHARGE_SYSTEMATIC",)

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
        job_name="sandbox-v73",
        tasks=1,
        job_wall_sec=1.0,
    )
    assert digest_path.is_file()
    assert prompt_path.is_file()
    assert "dual_horizon" in full_digest
    assert "v73_diagnostics" in full_digest
    v73_d = full_digest["v73_diagnostics"]
    assert v73_d["enabled"] is True
    assert v73_d["terminologie_v7_3"]["patron"] == "Le Patron"
    assert v73_d["terminologie_v7_3"]["fumee_du_cigare"] == "La fumée du cigare"
    assert v73_d["terminologie_v7_3"]["piste_des_gardiens"] == "La Piste des Gardiens"
    assert v73_d["terminologie_v7_3"]["campement"] == "Le Campement"
    assert "focus_a1_18_assises" in v73_d["unlocked_endings"]
    assert "counterfactual_t8" in v73_d
    assert "focus_4j_with_insectes" in v73_d["patron_xray"]

    exec_digest = build_executive_digest(full_digest, max_bytes=34000)
    exec_bytes = len(json.dumps(exec_digest, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    assert exec_bytes <= 34000
    assert "v73_diagnostics" in exec_digest

    md_report = render_campaign_markdown_report(exec_digest)
    assert "## 2bis. Double horizon" in md_report
    assert "## 2quater. Diagnostics v7.3" in md_report
    assert "Le Patron" in md_report
    assert "La fumée du cigare" in md_report

    # Vérifier le manifeste de production campagne_v7_3_double_horizon.json (197 assises)
    prod_manifest_path = (
        Path(__file__).resolve().parents[1]
        / "campaigns"
        / "manifests"
        / "campagne_v7_3_double_horizon.json"
    )
    prod_manifest = json.loads(prod_manifest_path.read_text(encoding="utf-8"))
    prod_plan = resolve_manifest_plan(prod_manifest)
    assert len(prod_plan["profile_variants"]) == 1
    # 197 assises * (4 bots * 60 reps + 1 bot B3 * 12 reps) = 197 * 252 = 49 644 parties (99 288 lectures d'horizon)
    assert prod_plan["total_games"] == 49644

    traces_file = tmp_path / "docs_traces" / "traces_test_v73_e2e_tmp.jsonl"
    if traces_file.exists():
        loaded = load_human_traces_jsonl(traces_file)
        assert len(loaded) > 0
