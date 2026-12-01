"""Tests dédiés aux 3 extensions Sandbox `v7.1` (sans altérer le socle `v7.0` par défaut).

Couvre :
1. Zéro régression sur la configuration par défaut `v7.0` (`P5_12233`, `bonus_draw_mode="NONE"`,
   `continue_after_early_victory=False`).
2. Attaque supplémentaire par tour (`"NONE"`, `"1D6"`, `"MAX_2D6"`) :
   - Pioche face cachée après tous les joueurs (y compris l'Oiseau `O` selon `INV-04`), `0` pioche si sac vide.
   - Opacité sous paravent avant l'ouverture `3.2`.
   - Jeton *Sabotage* ou *Écaille* tournant à vide (`0` refroidissement, `0` recul, `0` Croc, `0` icône) et retour au sac.
   - Machine mobile portant déjà une *Altération* déclenchée dès le début de `3.2` sans jet de dé.
   - Régime `1D6` (sans dé écarté -> non ciblable par `G12 L'Ibijau`) vs `MAX_2D6` (`min(2d6)` visible -> ciblable par `G12`).
   - Appariement `CRN` strict des mains et dés des joueurs entre les 3 régimes.
3. Profil de rayon raccourci `P4_1233` (`1-2-3-3`, 9 arbres/joueur) :
   - Bulldozer en `p=2` (seuil `2`), Abatteuse en `p=3` (seuil `3`), `p=1` libre derrière, `p=4` dernière parcelle initiale.
   - Entrée en Ratissage sur `p=4`, ratios de survie sur `9 * N`, bots `B0..B3` et invariants plateau intacts.
4. Poursuite artificielle jusqu'au Tour 8 (`continue_after_early_victory=True`) :
   - Égalité stricte trajectoire par trajectoire avant la 1re fin alternative (*Sommeil* ou *Éveil*) entre
     arrêt réel et poursuite artificielle sur `B0`, `B1`, `B2` **et `B3`**.
   - Exactitude de la photographie du jeu édité (incluant les versos *Repousse* déjà retournés).
   - Poursuite jusqu'à la fin du Tour 8 sans nouvelle fin anticipée et adaptation post-clôture des bots (*Repousse* T5–6).
5. Pipeline de campagne de bout en bout (`< 30 s`, isolé dans `tmp_path`) validant la génération des
   digests complet/exécutif et du rapport Markdown à double horizon côte à côte.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import pytest

import engine.effects  # noqa: F401
import run_campaign
from bots.belief_and_ticks import resolve_step2_full_with_ticks
from bots.bot_b0 import choose_b0, play_game_b0
from bots.bot_b3_rh import choose_b3, play_game_b3
from bots.heuristic_engine import (
    choose_b1,
    choose_b2,
    play_game_b1,
    play_game_b2,
    score_target_b1,
    score_target_b2,
)
from campaigns.reporting import build_executive_digest, render_campaign_markdown_report
from campaigns.worker_main import resolve_manifest_plan, run_campaign_manifest
from engine.core_engine import (
    DEC_ENRACINEMENT_6_1,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_OISEAU_CHOIX_JETON_1_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    apply_choice,
    get_edited_game_over,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
    DEC_EFFET_TUILE,
    DecisionRequest,
    GameOver,
)
from engine.state import (
    BONUS_DRAW_1D6,
    BONUS_DRAW_MAX_2D6,
    BONUS_DRAW_NONE,
    BONUS_SEAT,
    CARD_ECAILLE,
    CARD_NONE,
    CARD_SABOTAGE,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    PROFIL_PISTE_P4_1233,
    PROFIL_PISTE_P5_12233,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_2_REVEAL,
    STEP_4_2_NIDS,
    STEP_5_3_END_CHECK,
    STEP_6_3_END_TURN,
    TILE_R_BASE,
    TRIG_SABOTAGE,
    GameConfig,
    GameState,
    machine_card_code,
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
) -> tuple[GameOver | None, list[tuple[int, int, int, str, Any]], TelemetryTracker]:
    """Joue une partie avec `B0`..`B3` en enregistrant chaque décision prise."""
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
            return None, trace, trk
        if isinstance(out, GameOver):
            assert not trk.violations
            return out, trace, trk

        def _rec(st: GameState, dec: DecisionRequest, ch: Any) -> None:
            trace.append((st.tour, st.step, dec.decideur, dec.decision_type, ch))

        if bot_kind in ("B1", "B2") and state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            scorer = score_target_b2 if bot_kind == "B2" else score_target_b1
            resolve_step2_full_with_ticks(
                state,
                scorer,
                epsilon_base=24.0,
                epsilon_step=12.0,
                telemetry=trk,
                on_decision=_rec,
            )
            _check_board_invariants(state)
            continue

        if bot_kind == "B0":
            ch = choose_b0(state, out)
        elif bot_kind == "B1":
            ch = choose_b1(state, out)
        elif bot_kind == "B2":
            ch = choose_b2(state, out)
        elif bot_kind == "B3":
            ch = choose_b3(
                state,
                out,
                n_determinizations=2,
                max_determinizations=2,
                horizon_turns=1,
                max_candidates=3,
            )
        else:
            raise ValueError(bot_kind)
        _rec(state, out, ch)
        apply_choice(state, ch, telemetry=trk)
        _check_board_invariants(state)


# ---------------------------------------------------------------------------
# 1. Non-régression de la configuration par défaut v7.0
# ---------------------------------------------------------------------------


def test_default_v7_0_config_unchanged() -> None:
    cfg = GameConfig(n_players=4, mode=4, peuples=("M", "R", "H", "I"))
    assert cfg.profil_piste == PROFIL_PISTE_P5_12233
    assert cfg.dotation_arbres == (1, 2, 2, 3, 3)
    assert cfg.p_max == 5
    assert cfg.init_trees_per_ray == 11
    assert cfg.bonus_draw_mode == BONUS_DRAW_NONE
    assert cfg.continue_after_early_victory is False

    st1 = GameState(cfg)
    st2 = GameState(cfg)
    r1 = play_game_b2(st1)
    r2 = play_game_b2(st2)
    assert r1 == r2
    assert st1.raw_used_bytes() == st2.raw_used_bytes()
    assert st1.get_early_closure_snapshot() is None


# ---------------------------------------------------------------------------
# 2. Attaque supplémentaire par tour (NONE / 1D6 / MAX_2D6)
# ---------------------------------------------------------------------------


def test_bonus_draw_crn_pairing_and_oiseau_order_and_empty_bag() -> None:
    # 2a. Appariement CRN strict des mains et dés des joueurs entre NONE, 1D6 et MAX_2D6
    hands_by_mode: dict[str, list[tuple[int, int, int, int]]] = {}
    for b_mode in (BONUS_DRAW_NONE, BONUS_DRAW_1D6, BONUS_DRAW_MAX_2D6):
        cfg = GameConfig(
            n_players=4,
            mode=4,
            peuples=("M", "R", "H", "I"),
            exp_seed=202701,
            rep_id=3,
            bonus_draw_mode=b_mode,
        )
        st = GameState(cfg)
        out = step_until_decision(st)
        assert isinstance(out, DecisionRequest)
        hands_by_mode[b_mode] = [st.get_player_hand(s)[:4] for s in range(4)]
        obs0 = st.get_observation(0)
        if b_mode == BONUS_DRAW_NONE:
            assert obs0.bonus_hand.has_card is False
        else:
            assert obs0.bonus_hand.has_card is True
            # Sous paravent fermé, le jeton bonus reste caché à tous les joueurs
            assert obs0.bonus_hand.card is None

    assert hands_by_mode[BONUS_DRAW_NONE] == hands_by_mode[BONUS_DRAW_1D6]
    assert hands_by_mode[BONUS_DRAW_NONE] == hands_by_mode[BONUS_DRAW_MAX_2D6]

    # 2b. L'Oiseau (O) pioche toujours 2 jetons et en remet 1 AVANT la pioche bonus (INV-04)
    cfg_o = GameConfig(
        n_players=3,
        mode=4,
        peuples=("M", "R", "O"),
        exp_seed=202702,
        rep_id=1,
        bonus_draw_mode=BONUS_DRAW_MAX_2D6,
    )
    st_o = GameState(cfg_o)
    dec_o = step_until_decision(st_o)
    assert isinstance(dec_o, DecisionRequest)
    assert dec_o.decision_type == DEC_OISEAU_CHOIX_JETON_1_1
    # Avant le choix de O, le jeton bonus n'a pas encore été pioché !
    assert st_o.get_player_hand(BONUS_SEAT)[0] == CARD_NONE
    apply_choice(st_o, dec_o.options[0])
    step_until_decision(st_o)
    assert st_o.get_player_hand(BONUS_SEAT)[0] != CARD_NONE

    # 2c. Pénurie (sac vide après avoir servi les joueurs) -> aucune pioche bonus
    st_empty = GameState(
        GameConfig(
            n_players=4,
            mode=2,
            peuples=("M", "R", "H", "E"),
            exp_seed=99,
            rep_id=0,
            bonus_draw_mode=BONUS_DRAW_1D6,
        )
    )
    # Ne laisser que 4 machines actives (exactement 4 jetons au sac pour 4 joueurs -> 0 restant)
    for r in range(4):
        st_empty.set_machine_pos_status(r, MACHINE_ABATTEUSE, 0, MACHINE_STATUS_RETIRED)
    st_empty.sabotage_deck_count = 0
    st_empty.rebuild_and_shuffle_machine_deck(increment_reshuffle=False)
    assert st_empty.deck_len - st_empty.deck_cursor == 4
    out_e = step_until_decision(st_empty)
    assert isinstance(out_e, DecisionRequest)
    assert st_empty.deck_len - st_empty.deck_cursor == 0
    assert st_empty.get_player_hand(BONUS_SEAT)[0] == CARD_NONE
    assert st_empty.get_observation(0).bonus_hand.has_card is False


@pytest.mark.parametrize("void_card", [CARD_SABOTAGE, CARD_ECAILLE])
def test_bonus_draw_sabotage_and_ecaille_spin_in_void(void_card: int) -> None:
    cfg = GameConfig(
        n_players=3,
        mode=2,
        peuples=("M", "R", "H"),
        exp_seed=202710,
        rep_id=2,
        bonus_draw_mode=BONUS_DRAW_MAX_2D6,
    )
    st = GameState(cfg)
    trk = TelemetryTracker()
    # Placer l'état directement à l'entrée de l'ouverture des paravents 3.2 ;
    # 2 parcelles libres de machine avec >=2 Défenseurs debout mettent le moteur en pause en 5.2 (Tour 1)
    st.step = STEP_3_2_REVEAL
    st.paravents_ouverts = False
    st.place_defender_foret(0, 0, 2, 1, 2)
    st.place_defender_foret(0, 1, 2, 1, 2)
    st.place_defender_foret(1, 0, 2, 5, 2)
    st.place_defender_foret(1, 1, 2, 5, 2)
    st.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 2, 2, 2, 0)
    st.set_player_hand(1, machine_card_code(0, MACHINE_ABATTEUSE), 2, 2, 2, 0)
    st.set_player_hand(2, machine_card_code(1, MACHINE_BULLDOZER), 2, 2, 2, 0)
    st.set_player_hand(BONUS_SEAT, void_card, 0, 0, 0, 0)
    if void_card == CARD_ECAILLE:
        st.ecaille_deck_count = 1

    bleus_before = st.total_blue_tokens_plateau()
    sab_before = trk.da_sabotage_revele
    croc_before = st.get_croc_parcel()

    out = step_until_decision(st, telemetry=trk)
    assert isinstance(out, DecisionRequest)
    assert st.tour == 1
    assert st.step >= STEP_4_2_NIDS
    assert st.paravents_ouverts is True
    assert trk.da_sabotage_revele == sab_before
    assert st.total_blue_tokens_plateau() == bleus_before
    assert not st.is_trigger_lit(TRIG_SABOTAGE)
    assert st.get_croc_parcel() == croc_before

    # Au ménage de fin de tour, le jeton regagne bien le sac
    apply_choice(st, choose_b0(st, out), telemetry=trk)
    while st.tour == 1:
        out = step_until_decision(st, telemetry=trk)
        if isinstance(out, GameOver):
            break
        apply_choice(st, choose_b0(st, out), telemetry=trk)
    assert st.tour == 2


def test_bonus_draw_altered_mobile_skips_dice_and_g12_1d6_vs_max2d6() -> None:
    # 1. Machine bonus portant déjà une Altération -> recul + étouffement dès 3.2, SANS jet de dé
    cfg_alt = GameConfig(
        n_players=3,
        mode=2,
        peuples=("M", "R", "O"),
        exp_seed=202720,
        rep_id=4,
        bonus_draw_mode=BONUS_DRAW_MAX_2D6,
    )
    st_alt = GameState(cfg_alt)
    trk_alt = TelemetryTracker()
    st_alt.step = STEP_3_2_REVEAL
    st_alt.paravents_ouverts = False

    # Placer la machine (ray=0, Abatteuse) en p=3 dans le slot bonus avec une Altération posée ;
    # un Sabotage sur seat 0 met le moteur en pause en plein 3.2 juste après l'ouverture !
    st_alt.set_machine_pos_status(0, MACHINE_ABATTEUSE, 3, MACHINE_STATUS_NORMAL)
    st_alt.set_player_hand(0, CARD_SABOTAGE, 0, 0, 0, 0)
    st_alt.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 1, 1, 1, 0)
    st_alt.set_player_hand(2, machine_card_code(1, MACHINE_ABATTEUSE), 1, 1, 1, 0)
    b_code = machine_card_code(0, MACHINE_ABATTEUSE)
    st_alt.set_player_hand(BONUS_SEAT, b_code, 0, 0, 0, 0)
    st_alt.set_machine_alteration(0, MACHINE_ABATTEUSE, True)
    pos_before, _, _ = st_alt.get_machine_pos_status(0, MACHINE_ABATTEUSE)
    assert pos_before == 3

    out_alt = step_until_decision(st_alt, telemetry=trk_alt)
    assert isinstance(out_alt, DecisionRequest)
    assert st_alt.tour == 1
    assert st_alt.step == STEP_3_2_REVEAL

    # Recul de p=3 vers p=2, étouffée, Altération défaussée, et AUCUN dé lancé (d1=0, d2=0, m=0)
    pos_after, _, _ = st_alt.get_machine_pos_status(0, MACHINE_ABATTEUSE)
    assert pos_after == 2
    assert st_alt.is_machine_etouffee_this_turn(0, MACHINE_ABATTEUSE)
    assert not st_alt.has_machine_alteration(0, MACHINE_ABATTEUSE)
    assert st_alt.get_player_hand(BONUS_SEAT) == (b_code, 0, 0, 0, 0)

    # 2. Interaction G12 L'Ibijau (lisière O_E) : 1D6 non ciblable vs MAX_2D6 ciblable via min(2d6)
    for b_mode in (BONUS_DRAW_1D6, BONUS_DRAW_MAX_2D6):
        # Chercher une graine où d1 != d2 en MAX_2D6
        picked_seed = 202730
        if b_mode == BONUS_DRAW_MAX_2D6:
            for cand_seed in range(202730, 202790):
                probe = GameState(
                    GameConfig(
                        n_players=3,
                        mode=4,
                        peuples=("O", "E", "R"),
                        exp_seed=cand_seed,
                        rep_id=0,
                        bonus_draw_mode=b_mode,
                    )
                )
                probe.step = STEP_3_2_REVEAL
                probe.paravents_ouverts = False
                probe.set_player_hand(0, CARD_SABOTAGE, 0, 0, 0, 0)
                probe.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 3, 3, 3, 0)
                probe.set_player_hand(2, machine_card_code(1, MACHINE_ABATTEUSE), 3, 3, 3, 0)
                probe.set_player_hand(BONUS_SEAT, machine_card_code(0, MACHINE_ABATTEUSE), 0, 0, 0, 0)
                step_until_decision(probe)
                assert probe.tour == 1
                assert probe.step == STEP_3_2_REVEAL
                _, d1_p, d2_p, m_p, _ = probe.get_player_hand(BONUS_SEAT)
                if d1_p != d2_p:
                    assert m_p == max(d1_p, d2_p)
                    assert probe.get_player_discarded_die(BONUS_SEAT) == min(d1_p, d2_p)
                    picked_seed = cand_seed
                    break

        st_g12 = GameState(
            GameConfig(
                n_players=3,
                mode=4,
                peuples=("O", "E", "R"),  # Lisière O_E contient G12 L'Ibijau !
                exp_seed=picked_seed,
                rep_id=0,
                bonus_draw_mode=b_mode,
            )
        )
        st_g12.step = STEP_3_2_REVEAL
        st_g12.paravents_ouverts = False
        st_g12.place_defender_foret(0, 0, 2, 1, 2)
        st_g12.place_defender_foret(0, 1, 2, 1, 2)
        st_g12.place_defender_foret(1, 0, 2, 5, 2)
        st_g12.place_defender_foret(1, 1, 2, 5, 2)

        # Placer G12 droit sur TRIG_SABOTAGE (case 1) et donner des doubles aux joueurs (0 cible joueur)
        st_g12.set_gardien_at_case(TRIG_SABOTAGE, 12, False)
        st_g12.set_player_hand(0, CARD_SABOTAGE, 0, 0, 0, 0)
        st_g12.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 3, 3, 3, 0)
        st_g12.set_player_hand(2, machine_card_code(1, MACHINE_ABATTEUSE), 3, 3, 3, 0)
        st_g12.set_player_hand(BONUS_SEAT, machine_card_code(0, MACHINE_ABATTEUSE), 0, 0, 0, 0)

        g12_seen = False
        while True:
            d_g = step_until_decision(st_g12)
            if st_g12.step != STEP_3_2_REVEAL or isinstance(d_g, GameOver):
                break
            if d_g.decision_type == DEC_EFFET_TUILE and d_g.context.get("effect_kind") == "G12_MOVE_TO_DISCARDED":
                g12_seen = True
                assert BONUS_SEAT in d_g.options
                disc_min = st_g12.get_player_discarded_die(BONUS_SEAT)
                apply_choice(st_g12, BONUS_SEAT)
                assert st_g12.get_player_hand(BONUS_SEAT)[3] == disc_min
                continue
            apply_choice(st_g12, d_g.options[0])

        assert st_g12.tour == 1
        if b_mode == BONUS_DRAW_1D6:
            assert st_g12.get_player_discarded_die(BONUS_SEAT) == 0
            assert st_g12.get_observation(0).discarded_die_of(BONUS_SEAT) is None
            assert not g12_seen
        else:
            assert g12_seen


# ---------------------------------------------------------------------------
# 3. Rayon raccourci à 4 parcelles (`P4_1233`, 9 arbres/joueur)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("n_players,peuples", [
    (3, ("M", "R", "O")),
    (4, ("M", "H", "E", "I")),
    (6, ("M", "R", "H", "E", "I", "O")),
])
def test_shortened_ray_p4_1233_geometry_ratissage_and_bots(
    n_players: int,
    peuples: tuple[str, ...],
) -> None:
    cfg = GameConfig(
        n_players=n_players,
        mode=4,
        peuples=peuples,
        exp_seed=202750,
        rep_id=1,
        profil_piste=PROFIL_PISTE_P4_1233,
        bonus_draw_mode=BONUS_DRAW_MAX_2D6,
    )
    assert cfg.dotation_arbres == (1, 2, 3, 3)
    assert cfg.p_max == 4
    assert cfg.init_trees_per_ray == 9
    assert cfg.common_4_parcels == (2, 3, 4)
    assert cfg.common_4_init_trees_per_ray == 8
    assert [cfg.seuil_base_parcel(p) for p in range(1, 5)] == [1, 2, 3, 3]

    st = GameState(cfg)
    assert st.total_arbres_plateau() == 9 * n_players
    for r in range(n_players):
        assert st.get_machine_pos_status(r, MACHINE_BULLDOZER)[:2] == (2, MACHINE_STATUS_NORMAL)
        assert st.get_machine_pos_status(r, MACHINE_ABATTEUSE)[:2] == (3, MACHINE_STATUS_NORMAL)
        assert [st.get_parcel_arbres(r, p) for p in range(1, 5)] == [1, 2, 3, 3]
        assert st.last_non_razed_parcel(r) == 4

    # Vérifier le basculement en Ratissage sur p=4 au ménage 6.3
    st_rat = st.clone()
    st_rat.set_machine_pos_status(0, MACHINE_ABATTEUSE, 4, MACHINE_STATUS_NORMAL)
    st_rat.step = STEP_6_3_END_TURN
    step_until_decision(st_rat)
    assert st_rat.get_machine_pos_status(0, MACHINE_ABATTEUSE)[:2] == (4, MACHINE_STATUS_RATISSAGE)

    # Jouer une partie complète avec invariants de plateau et vérification du ratio sur 9 * N
    res, _tr, trk = _step_all_decisions_recorded(st, "B2")
    assert isinstance(res, GameOver)
    assert abs(res.ratio_arbres - (res.score_arbres / float(9 * n_players))) < 1e-9
    assert trk.summary().mem_debt_score == 0

    if n_players == 3:
        st_b3 = GameState(cfg)
        res_b3 = play_game_b3(
            st_b3,
            n_determinizations=2,
            max_determinizations=2,
            horizon_turns=1,
            max_candidates=3,
        )
        assert 0.0 <= res_b3.ratio_arbres <= 1.0


# ---------------------------------------------------------------------------
# 4. Mode « Poursuite artificielle jusqu'au Tour 8 » & Invariance pré-clôture
# ---------------------------------------------------------------------------


def _find_early_victory_seed(
    *,
    target_cause: str,
    peuples: tuple[str, ...],
    bot_kind: str = "B2",
) -> int:
    for rep in range(80):
        cfg = GameConfig(
            n_players=len(peuples),
            mode=4,
            peuples=peuples,
            exp_seed=202800,
            rep_id=rep,
            continue_after_early_victory=False,
        )
        st = GameState(cfg)
        res = play_game_b2(st) if bot_kind == "B2" else play_game_b1(st)
        if res.cause_fin == target_cause and 5 <= res.tour_fin <= 7:
            return rep
    raise AssertionError(f"Aucune graine trouvée pour {target_cause} sur {peuples}")


@pytest.mark.parametrize("bot_kind", ["B0", "B1", "B2", "B3"])
def test_continue_after_early_victory_strict_pre_closure_invariance_all_bots(bot_kind: str) -> None:
    """Garantie méthodologique impérative : trajectoire strictement identique avant la 1re fin alternative."""
    peuples = ("M", "O", "H", "E")
    chosen_rep = 0
    if bot_kind == "B3":
        chosen_rep = _find_early_victory_seed(target_cause=CAUSE_REVE_RANG_1, peuples=peuples)
    else:
        for rep in range(30):
            probe_cfg = GameConfig(
                n_players=4,
                mode=4,
                peuples=peuples,
                exp_seed=202810,
                rep_id=rep,
                continue_after_early_victory=False,
            )
            st_p = GameState(probe_cfg)
            if bot_kind == "B0":
                r_p = play_game_b0(st_p)
            elif bot_kind == "B1":
                r_p = play_game_b1(st_p)
            else:
                r_p = play_game_b2(st_p)
            if r_p.cause_fin in (CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS) and r_p.tour_fin < 8:
                chosen_rep = rep
                break

    cfg_stop = GameConfig(
        n_players=4,
        mode=4,
        peuples=peuples,
        exp_seed=202810,
        rep_id=chosen_rep,
        continue_after_early_victory=False,
    )
    cfg_cont = GameConfig(
        n_players=4,
        mode=4,
        peuples=peuples,
        exp_seed=202810,
        rep_id=chosen_rep,
        continue_after_early_victory=True,
    )

    st_stop = GameState(cfg_stop)
    res_stop, trace_stop, trk_stop = _step_all_decisions_recorded(st_stop, bot_kind)
    assert isinstance(res_stop, GameOver)

    st_cont_partial = GameState(cfg_cont)
    res_partial, trace_partial, _ = _step_all_decisions_recorded(
        st_cont_partial, bot_kind, stop_on_early_closure_snap=True
    )
    if res_stop.cause_fin in (CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS):
        assert res_partial is None
        assert trace_partial == trace_stop
    else:
        assert res_partial == res_stop
        assert trace_partial == trace_stop

    # Exécution complète jusqu'au Tour 8 et vérification de la photographie exacte
    st_cont_full = GameState(cfg_cont)
    res_cont_full, trace_cont_full, trk_cont_full = _step_all_decisions_recorded(
        st_cont_full, bot_kind
    )
    assert isinstance(res_cont_full, GameOver)
    assert trace_cont_full[: len(trace_stop)] == trace_stop
    assert res_cont_full.tour_fin == 8
    assert res_cont_full.cause_fin == CAUSE_TOUR_8

    ed_go = get_edited_game_over(st_cont_full, res_cont_full)
    assert ed_go == res_stop

    ed_snap = trk_cont_full.edited_horizon_or_final(res_cont_full)
    ts_stop = trk_stop.summary()
    assert ed_snap.tour_fin == res_stop.tour_fin
    assert ed_snap.cause_fin == res_stop.cause_fin
    assert ed_snap.score_arbres == res_stop.score_arbres
    assert abs(ed_snap.ratio_arbres - res_stop.ratio_arbres) < 1e-9
    assert ed_snap.total_physical_ops == ts_stop.total_physical_ops
    assert ed_snap.total_player_decisions == ts_stop.total_player_decisions
    assert abs(ed_snap.fiddliness_ratio - ts_stop.fiddliness_ratio) < 1e-9
    assert ed_snap.mem_debt_score == ts_stop.mem_debt_score


def test_continue_after_early_victory_sommeil_eveil_virtual_repousse_and_post_closure_rooting() -> None:
    # 1. Vérification explicite sur Sommeil ET sur Éveil avec B3 inclus jusqu'à la clôture
    rep_som = _find_early_victory_seed(target_cause=CAUSE_REVE_RANG_1, peuples=("H", "E", "O", "M"))
    rep_ev = _find_early_victory_seed(target_cause=CAUSE_REVEIL_GARDIENS, peuples=("M", "R", "O", "H"))

    for peuples, rep, expected_cause in (
        (("H", "E", "O", "M"), rep_som, CAUSE_REVE_RANG_1),
        (("M", "R", "O", "H"), rep_ev, CAUSE_REVEIL_GARDIENS),
    ):
        cfg_s = GameConfig(
            n_players=4,
            mode=4,
            peuples=peuples,
            exp_seed=202800,
            rep_id=rep,
            continue_after_early_victory=False,
        )
        cfg_c = GameConfig(
            n_players=4,
            mode=4,
            peuples=peuples,
            exp_seed=202800,
            rep_id=rep,
            continue_after_early_victory=True,
        )
        st_s = GameState(cfg_s)
        res_s, tr_s, trk_s = _step_all_decisions_recorded(st_s, "B2")
        assert isinstance(res_s, GameOver)
        assert res_s.cause_fin == expected_cause
        assert 5 <= res_s.tour_fin <= 7

        st_c = GameState(cfg_c)
        res_c, tr_c, trk_c = _step_all_decisions_recorded(st_c, "B2")
        assert isinstance(res_c, GameOver)
        assert tr_c[: len(tr_s)] == tr_s
        assert res_c.tour_fin == 8
        assert res_c.cause_fin == CAUSE_TOUR_8
        assert get_edited_game_over(st_c, res_c) == res_s
        assert trk_c.edited_horizon is not None
        assert trk_c.edited_horizon.had_early_victory is True
        assert trk_c.edited_horizon.score_arbres == res_s.score_arbres
        assert trk_c.edited_horizon.arbres_repousse_finale == trk_s.summary().da_arbres_repousse_finale

    # 2. Test direct de Repousse virtuelle à la clôture T5 + déblocage post-clôture de la Repousse à 6.1
    cfg_base = GameConfig(
        n_players=3,
        mode=4,
        peuples=("H", "O", "M"),
        exp_seed=202899,
        rep_id=0,
        continue_after_early_victory=True,
    )
    st_v = GameState(cfg_base)
    st_v.tour = 6
    # Créer 2 souches sur le rayon 0 (H) et 1 tuile déjà retournée côté Repousse avant 5.3
    st_v.set_parcel_arbres_souches(0, 2, 0, 2)
    slot_rooted = next(
        idx for idx, tid in enumerate(cfg_base.lisiere_slots) if tid.startswith(("M", "G"))
    )
    st_v.root_tile_on_frontier(slot_rooted)
    # Construire 2 Rêves aux rangs 1 et 2 pour déclencher Sommeil à 3J (1-2) en 5.3,
    # dont R3 ([2] H_M) encore en piste : gardé pré-clôture (Sommeil), retourné post-clôture au T6 !
    h_reve_idx, h_reve_tid = next(
        (idx, tid)
        for idx, tid in enumerate(cfg_base.lisiere_slots)
        if tid == "R3"
    )
    r_num = int(h_reve_tid[1:])
    st_v.set_lisiere_tile_state(h_reve_idx, LISIERE_CONSTRUCTED, 0)
    st_v.set_tactique_at_rank(0, TILE_R_BASE + r_num)
    st_v.set_tactique_at_rank(1, TILE_R_BASE + ((r_num % 10) + 1))

    # Cloner en mode standard (arrêt réel) pour comparer le bilan exact de 5.3
    st_real = st_v.clone()
    st_real.cfg = GameConfig(
        n_players=3,
        mode=4,
        peuples=("H", "O", "M"),
        exp_seed=202899,
        rep_id=0,
        continue_after_early_victory=False,
    )
    st_real.step = STEP_5_3_END_CHECK
    trk_real = TelemetryTracker()
    go_real = step_until_decision(st_real, telemetry=trk_real)
    assert isinstance(go_real, GameOver)
    assert go_real.cause_fin == CAUSE_REVE_RANG_1
    assert go_real.tour_fin == 6

    # Exécuter 5.3 en mode poursuite : le plateau réel ne doit PAS avoir consommé ses souches,
    # mais la photographie doit égaler `go_real`, et à 6.1 (Tour 6) B2 retourne désormais R3 ([2]) !
    st_v.step = STEP_5_3_END_CHECK
    souches_before_5_3 = st_v.get_parcel_souches(0, 2)
    trk_v = TelemetryTracker()
    dec_6_1 = step_until_decision(st_v, telemetry=trk_v)
    assert isinstance(dec_6_1, DecisionRequest)
    assert dec_6_1.decision_type == DEC_ENRACINEMENT_6_1
    assert st_v.post_early_victory is True
    assert st_v.get_parcel_souches(0, 2) == souches_before_5_3
    assert trk_v.edited_horizon is not None
    assert trk_v.edited_horizon.score_arbres == go_real.score_arbres
    assert trk_v.edited_horizon.arbres_repousse_finale == trk_real.summary().da_arbres_repousse_finale

    # Tandis qu'en pré-clôture au Tour 6 B2 bloque la Repousse de R3 (garde Sommeil -> PASSER),
    # en post-clôture au Tour 6 B2 arbitre sur les 2 tours restants et retourne R3 ([2]) !
    assert dec_6_1.decideur == 0 and h_reve_idx in dec_6_1.options
    st_pre_6_1 = st_v.clone()
    st_pre_6_1.post_early_victory = False
    assert choose_b2(st_pre_6_1, dec_6_1) == "PASSER"
    assert choose_b2(st_v, dec_6_1) == h_reve_idx


def test_b3_strict_pre_closure_invariance_on_confirmed_early_victory_seed() -> None:
    """Vérifie spécifiquement B3 (rollouts MCTS inclus) sur une graine déclenchant effectivement Sommeil T5-7."""
    peuples = ("H", "E", "O", "M")
    rep_som = _find_early_victory_seed(target_cause=CAUSE_REVE_RANG_1, peuples=peuples)
    cfg_stop = GameConfig(
        n_players=4,
        mode=4,
        peuples=peuples,
        exp_seed=202800,
        rep_id=rep_som,
        continue_after_early_victory=False,
    )
    cfg_cont = GameConfig(
        n_players=4,
        mode=4,
        peuples=peuples,
        exp_seed=202800,
        rep_id=rep_som,
        continue_after_early_victory=True,
    )
    st_s = GameState(cfg_stop)
    res_s, tr_s, _ = _step_all_decisions_recorded(st_s, "B3")
    assert isinstance(res_s, GameOver)

    st_c = GameState(cfg_cont)
    res_c, tr_c, _ = _step_all_decisions_recorded(st_c, "B3")
    assert isinstance(res_c, GameOver)
    assert tr_c[: len(tr_s)] == tr_s
    assert get_edited_game_over(st_c, res_c) == res_s
    assert res_c.tour_fin == 8


# ---------------------------------------------------------------------------
# 5. Pipeline de campagne de bout en bout (< 30 s) avec digests & Markdown
# ---------------------------------------------------------------------------


def test_end_to_end_sandbox_v7_1_campaign_digests_and_report(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    t0 = time.perf_counter()
    data_digests = tmp_path / "data_digests"
    docs_rapports = tmp_path / "rapports"
    docs_traces = tmp_path / "traces"
    monkeypatch.setattr(run_campaign, "DATA_DIGESTS_DIR", data_digests)
    monkeypatch.setattr(run_campaign, "DOCS_RAPPORTS_DIR", docs_rapports)
    monkeypatch.setattr(run_campaign, "DOCS_TRACES_DIR", docs_traces)

    manifest_cont: dict[str, Any] = {
        "schema_version": "7.0.0",
        "campaign_name": "smoke_sandbox_v7_1",
        "description": "Validation Sandbox v7.1 (P4_1233, pioches bonus, double horizon T8)",
        "mode": 4,
        "bots": ["B2"],
        "player_counts": [3],
        "base_instance": {"peuples_cercle": ["M", "O", "H"]},
        "games_per_configuration": 2,
        "profil_pistes": ["P5_12233", "P4_1233"],
        "bonus_draw_modes": ["NONE", "1D6", "MAX_2D6"],
        "continue_after_early_victory": True,
        "seed": 202799,
    }
    manifest_cont_path = tmp_path / "smoke_sandbox_v7_1.json"
    import json

    manifest_cont_path.write_text(json.dumps(manifest_cont), encoding="utf-8")
    plan_cont = resolve_manifest_plan(manifest_cont)
    assert len(plan_cont["profile_variants"]) == 6  # 2 pistes x 3 régimes bonus

    shards_cont = tmp_path / "shards_cont"
    shards_cont.mkdir()
    rc = run_campaign_manifest(
        manifest_source=str(manifest_cont_path),
        task_index=0,
        task_count=1,
        workers=1,
        local_out_dir=str(shards_cont),
    )
    assert rc == 0

    parquet_cont = tmp_path / "cells_cont.parquet"
    digest_path, prompt_path, full_digest = run_campaign.aggregate_campaign_duckdb(
        manifest=manifest_cont,
        plan=plan_cont,
        shards_dir=shards_cont,
        parquet_path=parquet_cont,
        backend="local",
        job_name="sandbox-test",
        tasks=1,
        job_wall_sec=1.0,
    )
    assert digest_path.is_file()
    assert prompt_path.is_file()

    # Vérifier la présence et la cohérence du bloc dual_horizon dans le digest complet et exécutif
    dh = full_digest.get("dual_horizon")
    assert isinstance(dh, dict) and dh.get("enabled") is True
    assert dh["global"]["edited_game"]["mean_ratio_arbres"] == full_digest["totals"]["mean_ratio_arbres"]
    assert dh["global"]["turn_8_complete"]["mean_tours"] == 8.0
    assert len(dh["by_variant"]) == 6

    exec_digest = build_executive_digest(full_digest)
    exec_bytes = len(json.dumps(exec_digest, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    assert exec_bytes <= 34_000
    assert "dual_horizon" in exec_digest

    md_report = render_campaign_markdown_report(full_digest)
    assert "## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet" in md_report
    assert "P4_1233__BONUS_MAX_2D6" in md_report

    # Vérifier que les métriques `totals` du jeu édité en mode poursuite égalent à 100 % une passe standard arrêtée !
    manifest_stop = dict(manifest_cont)
    manifest_stop["campaign_name"] = "smoke_sandbox_v7_1_stop"
    manifest_stop["continue_after_early_victory"] = False
    manifest_stop_path = tmp_path / "smoke_sandbox_v7_1_stop.json"
    manifest_stop_path.write_text(json.dumps(manifest_stop), encoding="utf-8")
    plan_stop = resolve_manifest_plan(manifest_stop)
    shards_stop = tmp_path / "shards_stop"
    shards_stop.mkdir()
    assert (
        run_campaign_manifest(
            manifest_source=str(manifest_stop_path),
            task_index=0,
            task_count=1,
            workers=1,
            local_out_dir=str(shards_stop),
        )
        == 0
    )
    _, _, stop_digest = run_campaign.aggregate_campaign_duckdb(
        manifest=manifest_stop,
        plan=plan_stop,
        shards_dir=shards_stop,
        parquet_path=tmp_path / "cells_stop.parquet",
        backend="local",
        job_name="sandbox-stop",
        tasks=1,
        job_wall_sec=1.0,
    )
    assert "dual_horizon" not in stop_digest
    for k_eq in (
        "total_games",
        "mean_score_arbres",
        "mean_ratio_arbres",
        "cvar20_ratio",
        "mean_tours",
        "pct_tour_8",
        "pct_reve_rang_1",
        "pct_reveil_gardiens",
        "pct_effondrement",
    ):
        assert full_digest["totals"][k_eq] == stop_digest["totals"][k_eq], f"Divergence sur {k_eq}"

    elapsed = time.perf_counter() - t0
    assert elapsed < 30.0, f"Test E2E trop lent : {elapsed:.2f}s >= 30s"
