"""Fuzzer déterministe d'invariants physiques v7.0 exécuté sous PyPy 3.11 (porte verify_lot)."""

from __future__ import annotations

import argparse
import itertools
import multiprocessing
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bots.bot_b0 import choose_b0
from bots.heuristic_engine import play_game_b1, play_game_b2
from campaigns.designs import enumerate_197_canonical_assises
from engine.core_engine import (
    DEC_OISEAU_CHOIX_JETON_1_1,
    apply_choice,
    step_until_decision,
)
from engine.primitives import GameOver
from engine.state import (
    BONUS_DRAW_MODES,
    CARD_ECAILLE,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHARGE_MODES,
    DEPOT_CAP,
    DUEL_NONE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RETIRED,
    MAX_ECAILLES,
    MAX_SABOTAGES_FINIS,
    PATRON_CASE_TARGETED,
    PEUPLES_ORDER,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    PROFIL_A_V7,
    PROFIL_B_MEDIAN,
    PROFIL_C_V65,
    PROFIL_PISTE_P4_1233,
    PROFIL_PISTE_P5_12223,
    PROFIL_PISTE_P5_12233,
    PROFIL_PISTE_SPECS,
    REPOUSSE_MODES,
    STEP_1_2_DEAL,
    STEP_3_1_CONSTRUCT,
    STEP_3_2_REVEAL,
    STEP_5_1_TACTIQUES,
    STEP_5_2_RATISSAGE,
    STEP_5_3_END_CHECK,
    STEP_6_2_EVOLUTION,
    TRACK_LEN,
    GameConfig,
    GameState,
    is_tactique_code,
    machine_card_code,
    unpack_machine_card,
)
from engine.telemetry import TelemetryTracker

_ALL_197_ASSISES = enumerate_197_canonical_assises()
_ALL_TABLES_BY_N: dict[int, tuple[tuple[str, ...], ...]] = {
    n: tuple(itertools.combinations(PEUPLES_ORDER, n)) for n in (3, 4, 5, 6)
}
_REGLETTE_CYCLE: tuple[str, ...] = (PROFIL_A_V7, PROFIL_B_MEDIAN, PROFIL_C_V65)
_LOT0_NEUTRE_PROFILES: tuple[tuple[str, str], ...] = tuple(
    [(f"G{i}", "NEUTRE") for i in range(1, 16)]
    + [(f"R{i}", "NEUTRE") for i in range(1, 11)]
    + [(f"M{i}", "NEUTRE") for i in range(1, 6)]
)


class BoundAttackInvariantTracker(TelemetryTracker):
    """Vérifie l'invariant bout-en-bout 3.2 -> 5.2 et le retour des Défenseurs sur Rêves."""

    def __init__(self) -> None:
        super().__init__()
        self._bound_end_3_2: list[tuple[int, int, int, int]] = []
        self.checked_bindings: int = 0
        self.violations: list[str] = []

    def on_step_transition(self, state: GameState, prev_step: int, next_step: int) -> None:
        if prev_step == STEP_3_2_REVEAL:
            bound: list[tuple[int, int, int, int]] = []
            n = state.cfg.n_players
            for s in range(n):
                for d_idx in (0, 1):
                    loc_kind = state.decode_def_loc(state.get_player_def_loc_raw(s, d_idx))[0]
                    if loc_kind == "REVE_ACTIVATION":
                        msg = f"Défenseur ({s},{d_idx}) oublié sur REVE_ACTIVATION en fin d'Étape 3.2 (tour={state.tour})"
                        self.violations.append(msg)
                        raise AssertionError(msg)
            for s in state.iter_hand_seats():
                card, _, _, _, bound_t = state.get_player_hand(s)
                if 1 <= card <= 2 * n and is_tactique_code(bound_t):
                    ray, mt = unpack_machine_card(card)
                    pos, st, _ = state.get_machine_pos_status(ray, mt)
                    if st == MACHINE_STATUS_NORMAL and pos > 0:
                        bound.append((state.tour, ray, mt, bound_t))
            self._bound_end_3_2 = bound
        elif prev_step == STEP_5_2_RATISSAGE and next_step == STEP_5_3_END_CHECK:
            for b_tour, ray, mt, bound_t in self._bound_end_3_2:
                self.checked_bindings += 1
                pos, st, _ = state.get_machine_pos_status(ray, mt)
                _, _, attacked = state.get_machine_turn_stats(ray, mt)
                if (
                    not attacked
                    and st != MACHINE_STATUS_RETIRED
                    and pos > 0
                    and not state.is_machine_etouffee_this_turn(ray, mt)
                ):
                    msg = (
                        f"Invariant 3.2->5.2 violé : tour={b_tour}, ray={ray}, m_type={mt}, "
                        f"bound_t=T{bound_t}, pos={pos}, status={st}, attacked={attacked}"
                    )
                    self.violations.append(msg)
                    raise AssertionError(msg)
            self._bound_end_3_2 = []
        super().on_step_transition(state, prev_step, next_step)


def _check_board_invariants(state: GameState, *, pending_decision_type: str | None = None) -> None:
    cfg = state.cfg
    n = cfg.n_players
    p_max = cfg.p_max
    assert cfg.profil_piste in PROFIL_PISTE_SPECS
    assert p_max == len(PROFIL_PISTE_SPECS[cfg.profil_piste])
    dotation = cfg.dotation_arbres
    duel_st, duel_r, duel_p = state.get_duel_state()
    croc_pos = state.get_croc_parcel()

    for r in range(n):
        traps_on_ray = 0
        for p in range(1, p_max + 1):
            arbres = state.get_parcel_arbres(r, p)
            souches = state.get_parcel_souches(r, p)
            cap = dotation[p - 1]
            assert 0 <= arbres + souches <= cap, (
                f"Invariant Arbres+Souches violé sur ({r},{p}) : {arbres}+{souches} > {cap}"
            )
            ins = state.get_parcel_insectes(r, p)
            assert ins >= 0
            assert state.get_parcel_defenseurs(r, p) >= 0
            if state.get_parcel_piege(r, p) == PIEGE_ACTIF:
                traps_on_ray += 1

            # INV-16 : clôture stricte du sous-système Essaim hors présence du Peuple I
            if not cfg.has_insectes_peuple:
                assert ins == 0, f"Insecte présent sur ({r},{p}) sans le Peuple I"
                if cfg.mode >= 2:
                    assert state.get_parcel_nid(r, p)[0] == 0, f"Nid présent sur ({r},{p}) sans I"

            # INV-14 : Route Forestière vidée (hors garde de Route G7 sur _LOC_ROUTE_BASE)
            if arbres == 0 and souches == 0:
                assert state.get_parcel_defenseurs(r, p) == 0, "Défenseur sur Route Forestière"
                assert ins == 0, "Insecte sur Route Forestière"
                assert state.get_parcel_piege(r, p) == PIEGE_AUCUN, "Piège sur Route Forestière"
                assert croc_pos != (r, p), "Croc sur Route Forestière"
                if duel_st != DUEL_NONE:
                    assert not (duel_r == r and duel_p == p), "Duel sur Route Forestière"
                if cfg.mode >= 2:
                    assert state.get_parcel_nid(r, p)[0] == 0, "Nid sur Route Forestière"

        # INV-09 : 1 seul Piège personnel par rayon
        assert traps_on_ray <= 1, f"Plus d'1 Piège personnel sur le rayon {r} : {traps_on_ray}"

    for c in range(1, TRACK_LEN + 1):
        bugs_c = state.get_bugs_at_case(c)
        assert bugs_c >= 0
        if not cfg.has_insectes_peuple:
            assert bugs_c == 0, f"Insecte Bug sur case {c} sans Peuple I"

    if not cfg.has_insectes_peuple:
        assert state.depot_insects == 0, "Insecte sur le Dépôt sans Peuple I"

    # INV-15 : Dépôt de Sabotage à 2 places & pile finie de 4 Sabotages
    assert 0 <= state.get_depot_total_occupancy() <= DEPOT_CAP, (
        f"Dépôt surchargé : {state.get_depot_total_occupancy()}"
    )
    sabs_in_hands = sum(
        1 for s in state.iter_hand_seats() if state.get_player_hand(s)[0] == CARD_SABOTAGE
    )
    total_sab = (
        state.depot_sabotage_stock
        + state.sabotage_deck_count
        + state.sabotage_pending_count
    )
    assert 0 <= total_sab <= MAX_SABOTAGES_FINIS, (
        f"Conservation pile Sabotages violée : {total_sab} > {MAX_SABOTAGES_FINIS}"
    )
    assert sabs_in_hands <= state.sabotage_deck_count

    # INV-07 : plafond physique des 4 Écailles
    assert state.count_total_ecailles_in_play() <= MAX_ECAILLES, "Plus de 4 Écailles en jeu"

    # Conservation exacte du multi-ensemble des jetons du sac opaque + mains
    deck_probe = state.clone()
    rem_cards: list[int] = []
    while True:
        nxt_c = deck_probe.draw_next_machine_card()
        if nxt_c == CARD_NONE:
            break
        rem_cards.append(nxt_c)
    hand_cards = [
        state.get_player_hand(s)[0]
        for s in state.iter_hand_seats()
        if state.get_player_hand(s)[0] != CARD_NONE
    ]
    pooled_cards = rem_cards + hand_cards

    assert pooled_cards.count(CARD_SABOTAGE) <= state.sabotage_deck_count, (
        f"Trop de Sabotages dans sac+mains : {pooled_cards.count(CARD_SABOTAGE)} > {state.sabotage_deck_count}"
    )
    assert pooled_cards.count(CARD_ECAILLE) <= state.ecaille_deck_count, (
        f"Trop d'Écailles dans sac+mains : {pooled_cards.count(CARD_ECAILLE)} > {state.ecaille_deck_count}"
    )
    in_oiseau_draw = pending_decision_type == DEC_OISEAU_CHOIX_JETON_1_1
    if not cfg.patron_enabled:
        assert pooled_cards.count(CARD_PATRON) == 0, "CARD_PATRON présent alors que patron_enabled=False"
    elif (
        state.deck_len > 0
        and STEP_1_2_DEAL < state.step < STEP_6_2_EVOLUTION
        and not in_oiseau_draw
    ):
        patron_beside_ray = (
            1
            if (
                state.patron_case_this_turn == PATRON_CASE_TARGETED
                and state.patron_extracted_count >= 1
            )
            else 0
        )
        assert pooled_cards.count(CARD_PATRON) + patron_beside_ray == 1, (
            f"Conservation du Patron violée : pooled={pooled_cards.count(CARD_PATRON)}, beside={patron_beside_ray}"
        )
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mc = machine_card_code(r, mt)
            cnt_mc = pooled_cards.count(mc)
            assert cnt_mc <= 1, f"Jeton machine dupliqué dans sac+mains : ray={r}, mt={mt}, cnt={cnt_mc}"
            if (
                state.deck_len > 0
                and STEP_1_2_DEAL < state.step < STEP_5_1_TACTIQUES
                and not in_oiseau_draw
            ):
                _m_pos, m_st, _ = state.get_machine_pos_status(r, mt)
                expected_cnt = 1 if m_st == MACHINE_STATUS_NORMAL else 0
                assert cnt_mc == expected_cnt, (
                    f"Désynchronisation sac+mains vs statut machine ({r},{mt}) : cnt={cnt_mc}, status={m_st}"
                )

    # INV-13 / v7.2 : cohérence physique des tuiles en frontière et synchronisation exacte des Défenseurs posés
    if cfg.mode >= 2:
        for slot_idx in range(2 * n):
            st_l, nb_l = state.get_lisiere_tile_state(slot_idx)
            tracked_l = sum(
                1
                for s_i in range(n)
                for d_i in (0, 1)
                if state.decode_def_loc(state.get_player_def_loc_raw(s_i, d_i))[:2]
                == ("LISIERE", slot_idx)
            )
            assert nb_l == tracked_l, (
                f"Désynchronisation Défenseurs frontière slot={slot_idx} : nb={nb_l} != tracked={tracked_l}"
            )
            if nb_l > 0 and state.step != STEP_3_1_CONSTRUCT:
                assert cfg.can_place_defender_on_lisiere_status(st_l), (
                    f"Défenseur présent sur frontière slot={slot_idx} en statut illégal st={st_l}"
                )
            if STEP_3_2_REVEAL <= state.step <= STEP_5_3_END_CHECK:
                assert nb_l < 2, f"Binôme 2/2 non résolu en frontière après 3.1 sur slot={slot_idx}"
    for _slot_idx, _tid, motif, orig_p, vois_p in state.list_rooted_tiles():
        assert motif in ("[1]", "[2]", "[1+1]")
        assert orig_p in PEUPLES_ORDER and vois_p in PEUPLES_ORDER

    active_normal_machines = sum(
        1
        for r in range(n)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if state.get_machine_pos_status(r, mt)[1] == MACHINE_STATUS_NORMAL
    )
    assert 0 <= active_normal_machines <= 2 * n
    assert state.sabotage_deck_count >= 0


def _assert_end_telemetry_invariants(
    trk: BoundAttackInvariantTracker, *, has_neutre_profiles: bool = False
) -> None:
    assert not trk.violations
    assert trk.summary().mem_debt_score == 0
    v74 = trk.v74_summary()
    assert v74.table_audit_violations == 0, f"Violations d'état physique de table : {v74.table_audit_violations}"
    if not has_neutre_profiles:
        assert v74.blank_tile_activations == 0, (
            f"Activations de tuiles à blanc hors profil NEUTRE : {v74.blank_tile_activations}"
        )


_PISTE_CYCLE: tuple[str, ...] = (
    PROFIL_PISTE_P5_12233,
    PROFIL_PISTE_P5_12223,
    PROFIL_PISTE_P4_1233,
)


def _fuzz_range(bounds: tuple[int, int, int]) -> int:
    start_idx, end_idx, total = bounds

    # Pour total >= 1000 : 36 % Modes 1..3 et 64 % Mode 4 (591 = 197 assises x 3 Réglettes + 49 variantes v7.1..v7.4/B3)
    t1 = (total * 9) // 100
    t2 = (total * 18) // 100
    t3 = (total * 27) // 100
    t4 = (total * 36) // 100

    for game_idx in range(start_idx, end_idx):
        symmetric_core_only = False
        tile_profiles: tuple[tuple[str, str], ...] = ()
        if game_idx < t1:
            mode = 1
        elif game_idx < t2:
            mode = 2
            symmetric_core_only = True
        elif game_idx < t3:
            mode = 2
        elif game_idx < t4:
            mode = 3
            tile_profiles = _LOT0_NEUTRE_PROFILES
        else:
            mode = 4

        profil_piste = PROFIL_PISTE_P5_12233
        bonus_draw_mode = BONUS_DRAW_MODES[0]
        repousse_mode = REPOUSSE_MODES[0]
        charge_mode = CHARGE_MODES[0]
        patron_enabled = False
        rules_preset = "NONE"
        cont_t8 = False
        r7_opt = False
        som_pol = "ASAP"
        if mode == 4:
            m4_idx = game_idx - t4
            assise = _ALL_197_ASSISES[m4_idx % len(_ALL_197_ASSISES)]
            n_players = assise.n_players
            peuples = assise.peuples
            base_span = len(_ALL_197_ASSISES) * len(_REGLETTE_CYCLE)
            if m4_idx >= base_span:
                sb_idx = m4_idx - base_span
                reglette_profile = _REGLETTE_CYCLE[sb_idx % len(_REGLETTE_CYCLE)]
                v_slot = sb_idx % 7
                if v_slot == 0:
                    rules_preset = "V7_3"
                elif v_slot == 1:
                    rules_preset = "V7_4_INTEGRAL"
                    r7_opt = False
                    som_pol = "ASAP"
                elif v_slot == 2:
                    rules_preset = "V7_4_UNIFIED"
                    r7_opt = True
                    som_pol = "ASAP"
                elif v_slot == 3:
                    rules_preset = "V7_4_INTEGRAL"
                    r7_opt = True
                    som_pol = "MAX_TREES"
                elif v_slot == 4:
                    rules_preset = "V7_4_UNIFIED"
                    r7_opt = False
                    som_pol = "MAX_TREES"
                else:
                    # Axes indépendants v7.1/v7.2 hors preset v7.3/v7.4
                    profil_piste = _PISTE_CYCLE[sb_idx % len(_PISTE_CYCLE)]
                    bonus_draw_mode = BONUS_DRAW_MODES[sb_idx % len(BONUS_DRAW_MODES)]
                    repousse_mode = REPOUSSE_MODES[(sb_idx // 2) % len(REPOUSSE_MODES)]
                    charge_mode = CHARGE_MODES[(sb_idx // 3) % len(CHARGE_MODES)]
                    patron_enabled = (sb_idx % 2) == 0
                cont_t8 = (sb_idx % 2) == 1
            else:
                reglette_profile = _REGLETTE_CYCLE[
                    (m4_idx // len(_ALL_197_ASSISES)) % len(_REGLETTE_CYCLE)
                ]
        else:
            n_players = 3 + (game_idx % 4)
            tables_n = _ALL_TABLES_BY_N[n_players]
            peuples = tables_n[(game_idx // 4) % len(tables_n)]
            reglette_profile = _REGLETTE_CYCLE[game_idx % len(_REGLETTE_CYCLE)]

        bot_sel = game_idx % 5  # 0,1,2 -> B0 ; 3 -> B1 ; 4 -> B2

        cfg = GameConfig(
            n_players=n_players,
            mode=mode,
            peuples=peuples,
            tile_profiles=tile_profiles,
            symmetric_core_only=symmetric_core_only,
            profil_piste=profil_piste,
            reglette_profile=reglette_profile,
            bonus_draw_mode=bonus_draw_mode,
            repousse_mode=repousse_mode,
            charge_mode=charge_mode,
            patron_enabled=patron_enabled,
            exp_seed=900_000 + mode * 10_000 + (5_000 if symmetric_core_only else 0),
            rep_id=game_idx,
            max_revision_passes=0 if bot_sel < 3 else 3,
            rules_preset=rules_preset,
            continue_after_early_victory=cont_t8,
            r7_choice_slide_or_alter=r7_opt,
            sommeil_closing_policy=som_pol,
        )

        state = GameState(cfg)
        trk = BoundAttackInvariantTracker()

        if bot_sel == 3:
            over = play_game_b1(state, max_steps=2000, telemetry=trk)
            _check_board_invariants(state)
            assert 1 <= over.tour_fin <= 8 and 0.0 <= over.ratio_arbres <= 1.0
            _assert_end_telemetry_invariants(trk, has_neutre_profiles=bool(tile_profiles))
            continue

        if bot_sel == 4:
            gr_roll = 2 if ((game_idx // 5) % 4 == 0) else 0
            over = play_game_b2(
                state, max_steps=2000, telemetry=trk, gardien_reve_rollouts=gr_roll
            )
            _check_board_invariants(state)
            assert 1 <= over.tour_fin <= 8 and 0.0 <= over.ratio_arbres <= 1.0
            _assert_end_telemetry_invariants(trk, has_neutre_profiles=bool(tile_profiles))
            continue

        steps = 0
        last_checked_tour = 0

        while True:
            steps += 1
            assert steps <= 2000, f"Non-terminaison sur game_idx={game_idx}"
            out = step_until_decision(state, max_internal_steps=2000, telemetry=trk)

            if state.tour != last_checked_tour:
                _check_board_invariants(
                    state,
                    pending_decision_type=(None if isinstance(out, GameOver) else out.decision_type),
                )
                last_checked_tour = state.tour

            if steps == 3 and (game_idx % 50 == 0):
                snap = state.raw_used_bytes()
                cloned = state.clone()
                assert cloned.raw_used_bytes() == snap
                if not isinstance(out, GameOver):
                    apply_choice(cloned, choose_b0(cloned, out))
                    assert state.raw_used_bytes() == snap

            if isinstance(out, GameOver):
                _check_board_invariants(state)
                assert 1 <= out.tour_fin <= 8
                assert 0.0 <= out.ratio_arbres <= 1.0
                _assert_end_telemetry_invariants(trk, has_neutre_profiles=bool(tile_profiles))
                break

            choice = choose_b0(state, out)
            apply_choice(state, choice, telemetry=trk)

    return end_idx - start_idx


def run_fuzzer(total_games: int = 1000, workers: int | None = None) -> tuple[float, float]:
    """Joue `total_games` parties v7.0 (3 profils Réglette, Modes 1..4, B0..B2, N=3..6)."""
    n_workers = workers if workers is not None else min(4, max(1, os.cpu_count() or 1))
    t0 = time.perf_counter()

    if n_workers <= 1 or total_games < 200:
        _fuzz_range((0, total_games, total_games))
    else:
        n_chunks = min(total_games, max(n_workers * 8, 16))
        chunk = total_games // n_chunks
        rem = total_games % n_chunks
        chunks: list[tuple[int, int, int]] = []
        cur = 0
        for w in range(n_chunks):
            nxt = cur + chunk + (1 if w < rem else 0)
            if nxt > cur:
                chunks.append((cur, nxt, total_games))
            cur = nxt
        with multiprocessing.Pool(processes=n_workers) as pool:
            done = sum(pool.imap_unordered(_fuzz_range, chunks))
        assert done == total_games

    elapsed = time.perf_counter() - t0
    gps = total_games / elapsed if elapsed > 0 else 0.0
    return elapsed, gps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PyPy Invariant Fuzzer v7.0")
    parser.add_argument("--games", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=None)
    args = parser.parse_args(argv)

    elapsed, gps = run_fuzzer(args.games, workers=args.workers)
    impl = platform.python_implementation()
    print(
        f"Fuzzer OK ({impl} {platform.python_version()}) : "
        f"{args.games} parties en {elapsed:.3f}s ({gps:.0f} parties/s)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
