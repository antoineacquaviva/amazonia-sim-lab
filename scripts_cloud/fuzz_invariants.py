"""Fuzzer déterministe d'invariants physiques V8.1 / V8.0 exécuté sous PyPy 3.11 (porte [10/10] de verify_lot)."""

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

from bots.b2_economy import COURSE_B2_WEIGHTS, DEFAULT_B2_WEIGHTS, PREPA_B2_WEIGHTS
from bots.bot_b0 import choose_b0
from bots.heuristic_engine import play_game_b1, play_game_b2
from campaigns.designs import enumerate_394_oriented_assises
from engine.core_engine import apply_choice, step_until_decision
from engine.primitives import GameOver
from engine.state import (
    CAMPEMENT_CAP,
    DUEL_NONE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RETIRED,
    PEUPLES_ORDER,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    PROFIL_PISTE_P5_12233,
    PROFIL_PISTE_SPECS,
    STEP_3_1_CONSTRUCT,
    STEP_4_4_REVES,
    STEP_6_2_BILAN,
    TRACK_LEN,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker, audit_physical_table_state

_ALL_394_ASSISES = enumerate_394_oriented_assises()
_ALL_TABLES_BY_N: dict[int, tuple[tuple[str, ...], ...]] = {
    n: tuple(itertools.combinations(PEUPLES_ORDER, n)) for n in (3, 4, 5, 6)
}
_LOT0_NEUTRE_PROFILES: tuple[tuple[str, str], ...] = tuple(
    [(f"G{i}", "NEUTRE") for i in range(1, 16)]
    + [(f"R{i}", "NEUTRE") for i in range(1, 11)]
    + [(f"M{i}", "NEUTRE") for i in range(1, 6)]
)


class BoundAttackInvariantTracker(TelemetryTracker):
    """Vérifie l'invariant bout-en-bout Engagement -> Attaque -> Ménage V8.1 / V8.0."""

    def __init__(self) -> None:
        super().__init__()
        self._engaged_this_turn: set[tuple[int, int]] = set()
        self._choked_this_turn: int = 0
        self._strikes_this_turn: set[tuple[int, int]] = set()
        self.checked_bindings: int = 0
        self.violations: list[str] = []

    def on_after_engagement_markers(self, state: GameState) -> None:
        self._engaged_this_turn = set()
        self._choked_this_turn = 0
        self._strikes_this_turn = set()
        n = state.cfg.n_players
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                col = state.get_machine_engaged_col(r, mt)
                if 1 <= col <= TRACK_LEN:
                    pos, st, _ = state.get_machine_pos_status(r, mt)
                    if st == MACHINE_STATUS_NORMAL and pos > 0:
                        self._engaged_this_turn.add((r, mt))
        super().on_after_engagement_markers(state)

    def on_reve_chokes(
        self,
        state: GameState,
        slot_id: str,
        col: int,
        *,
        choked_count: int,
        tambour_present: bool,
    ) -> None:
        self._choked_this_turn += choked_count
        super().on_reve_chokes(
            state,
            slot_id,
            col,
            choked_count=choked_count,
            tambour_present=tambour_present,
        )

    def on_reve_v81_mode(
        self, state: GameState, slot_id: str, col_1_6: int, *, mode: str
    ) -> None:
        if mode not in ("DERIVE_1DEF", "ETOUFFEMENT_2DEF", "DERIVE_2DEF_FALLBACK"):
            msg = f"Mode Rêve V8.1 illégal : {mode!r} sur {slot_id} col={col_1_6}"
            self.violations.append(msg)
            raise AssertionError(msg)
        super().on_reve_v81_mode(state, slot_id, col_1_6, mode=mode)

    def on_machine_strike_resolved(
        self,
        state: GameState,
        mr: int,
        mt: int,
        col: int,
        tr: int,
        tp: int,
        *,
        seuil: int,
        outcome: str,
        mode_cible: str,
    ) -> None:
        self._strikes_this_turn.add((mr, mt))
        super().on_machine_strike_resolved(
            state,
            mr,
            mt,
            col,
            tr,
            tp,
            seuil=seuil,
            outcome=outcome,
            mode_cible=mode_cible,
        )

    def on_end_turn(self, state: GameState, *, game_over: bool) -> None:
        if not game_over:
            rem_markers = sum(
                state.count_markers_on_column(c) for c in range(1, TRACK_LEN + 1)
            )
            if rem_markers != 0:
                msg = (
                    f"Marqueurs d'engagement non purgés en fin de tour {state.tour} "
                    f"(restants={rem_markers})"
                )
                self.violations.append(msg)
                raise AssertionError(msg)
            if self._choked_this_turn == 0:
                for ray, mt in sorted(self._engaged_this_turn):
                    self.checked_bindings += 1
                    pos, st, _ = state.get_machine_pos_status(ray, mt)
                    if st != MACHINE_STATUS_RETIRED and pos > 0 and (ray, mt) not in self._strikes_this_turn:
                        msg = (
                            f"Invariant engagement->attaque violé : tour={state.tour}, "
                            f"ray={ray}, m_type={mt}, pos={pos}, status={st}"
                        )
                        self.violations.append(msg)
                        raise AssertionError(msg)
        self._engaged_this_turn = set()
        super().on_end_turn(state, game_over=game_over)



def _check_board_invariants(state: GameState) -> None:
    cfg = state.cfg
    n = cfg.n_players
    p_max = cfg.p_max
    assert cfg.profil_piste in PROFIL_PISTE_SPECS
    assert p_max == len(PROFIL_PISTE_SPECS[cfg.profil_piste])
    dotation = cfg.dotation_arbres

    # 1. Audit physique complet Section 12 V8 (M11.1)
    m11_errors = audit_physical_table_state(state)
    assert not m11_errors, f"Violations M11.1 (tour={state.tour}, step={state.step}) : {m11_errors}"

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
            if state.get_parcel_piege(r, p) == PIEGE_ACTIF and croc_pos != (r, p):
                traps_on_ray += 1

            # Clôture stricte du sous-système Essaim hors présence du Peuple I
            if not cfg.has_insectes_peuple:
                assert ins == 0, f"Insecte présent sur ({r},{p}) sans le Peuple I"
                if cfg.mode >= 2:
                    assert state.get_parcel_nid(r, p)[0] == 0, f"Nid présent sur ({r},{p}) sans I"

            # Route Forestière vidée
            if arbres == 0 and souches == 0:
                assert state.get_parcel_defenseurs(r, p) == 0, "Défenseur sur Route Forestière"
                assert ins == 0, "Insecte sur Route Forestière"
                assert state.get_parcel_piege(r, p) == PIEGE_AUCUN, "Piège sur Route Forestière"
                assert croc_pos != (r, p), "Croc sur Route Forestière"
                if duel_st != DUEL_NONE:
                    assert not (duel_r == r and duel_p == p), "Duel sur Route Forestière"
                if cfg.mode >= 2:
                    assert state.get_parcel_nid(r, p)[0] == 0, "Nid sur Route Forestière"

        # INV-08 : au plus 1 Piège personnel par rayon (hors Croc) en V8 ; libre (reserve globale) en V9.0
        if not cfg.is_v90:
            assert traps_on_ray <= 1, f"Plus d'1 Piège personnel sur le rayon {r} : {traps_on_ray}"

    if cfg.is_v90:
        for s_i in range(n):
            for d_i in (0, 1):
                assert not state.is_defender_couche(s_i, d_i), (
                    f"Invariant V9.0 violé : Défenseur ({s_i}, {d_i}) couché en V9.0"
                )
        assert state.campement_sabotage_stock == 0, (
            f"Stock Sabotage Campement invalide en V9.0 : {state.campement_sabotage_stock}"
        )
        assert state.public_saboteurs_in_cycle_count() <= n
        assert state.r_trap_reserve + state.count_r_traps_on_board() <= cfg.r_traps_cap
    elif cfg.is_v81:
        for s_i in range(n):
            for d_i in (0, 1):
                assert not state.is_defender_couche(s_i, d_i), (
                    f"Invariant V8.1 violé : Défenseur ({s_i}, {d_i}) couché en V8.1"
                )
        assert 0 <= state.campement_sabotage_stock <= n, (
            f"Stock Sabotage Campement invalide en V8.1 : {state.campement_sabotage_stock} > {n}"
        )
        assert state.sabotages_total_in_game == n

    # INV-15 : Le Campement à 2 places max
    assert 0 <= state.get_depot_total_occupancy() <= CAMPEMENT_CAP, (
        f"Campement surchargé : {state.get_depot_total_occupancy()}"
    )

    # Cohérence physique des tuiles en frontière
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
            if STEP_4_4_REVES <= state.step <= STEP_6_2_BILAN:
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


def _assert_end_telemetry_invariants(trk: BoundAttackInvariantTracker) -> None:
    assert not trk.violations
    assert trk.summary().mem_debt_score == 0
    v80 = trk.v80_summary()
    assert v80.m11_1_violations == 0, (
        f"Violations d'état physique de table M11.1 : {v80.m11_1_violations}"
    )


def _fuzz_range(bounds: tuple[int, int, int]) -> int:
    start_idx, end_idx, total = bounds

    # Pour total >= 1000 : 28 % Modes 1..3 et 72 % Mode 4 (couvrant les 394 assises orientées + 80 % V8.1 / 20 % V8.0)
    t1 = (total * 7) // 100
    t2 = (total * 14) // 100
    t3 = (total * 21) // 100
    t4 = (total * 28) // 100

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
            tile_profiles = _LOT0_NEUTRE_PROFILES

        mod10 = game_idx % 10
        rules_preset = "V8_0" if mod10 == 0 else ("V8_1" if mod10 in (1, 2) else "V9_0")
        cont_t8 = False
        probe_duel_entry = False
        probe_croc_2def = False
        probe_no_ralliement = False
        v81_min_early_turn = 1
        v81_reve_4_6 = False
        v81_nid_joker_3 = False
        v81_start_p1_p2 = False
        v81_start_p3_p4 = False
        v81_soft_abatteuse = False
        v81_croc_neigh = False
        v81_alt_cap = 3
        v81_essaim_cap = 5
        v81_vigie_front = False
        v81_drift_jumps = False
        v81_auto_inhale = False
        v90_piste_3_tactiques = False
        v90_reptiles_3_pieges = False
        v90_disable_sabotage_sac = False
        v90_patron_no_coupe_rase = False

        if mode == 4:
            m4_idx = game_idx - t4
            assise = _ALL_394_ASSISES[m4_idx % len(_ALL_394_ASSISES)]
            n_players = assise.n_players
            peuples = assise.peuples
            if m4_idx >= len(_ALL_394_ASSISES):
                sb_idx = m4_idx - len(_ALL_394_ASSISES)
                cont_t8 = (sb_idx % 2) == 1
                if rules_preset == "V9_0":
                    v9_slot = sb_idx % 7
                    if v9_slot == 1:
                        v81_start_p3_p4 = True
                    elif v9_slot == 2:
                        v81_start_p1_p2 = True
                    elif v9_slot == 3:
                        v90_piste_3_tactiques = True
                    elif v9_slot == 4:
                        v90_reptiles_3_pieges = True
                    elif v9_slot == 5:
                        v90_disable_sabotage_sac = True
                    elif v9_slot == 6:
                        v90_patron_no_coupe_rase = True
                else:
                    v_slot = sb_idx % 9
                    if v_slot == 1:
                        probe_duel_entry = True
                    elif v_slot == 2:
                        probe_croc_2def = True
                    elif v_slot == 3:
                        probe_no_ralliement = True
                    elif v_slot == 4:
                        if rules_preset == "V8_1":
                            v81_start_p3_p4 = True
                        else:
                            v81_min_early_turn = 5
                            v81_reve_4_6 = True
                    elif v_slot == 5:
                        if rules_preset == "V8_1":
                            v81_soft_abatteuse = True
                        else:
                            v81_nid_joker_3 = True
                            v81_start_p1_p2 = True
                    elif v_slot == 6:
                        v81_croc_neigh = True
                        v81_vigie_front = True
                    elif v_slot == 7:
                        v81_essaim_cap = 4
                        v81_alt_cap = 2
                    elif v_slot == 8:
                        v81_drift_jumps = True
                        v81_auto_inhale = True
        else:
            n_players = 3 + (game_idx % 4)
            tables_n = _ALL_TABLES_BY_N[n_players]
            peuples = tables_n[(game_idx // 4) % len(tables_n)]

        bot_sel = game_idx % 6  # 0,1 -> B0 ; 2 -> B1 ; 3 -> B2 ; 4 -> B_COURSE ; 5 -> B_PREPA

        cfg = GameConfig(
            n_players=n_players,
            mode=mode,
            rules_preset=rules_preset,
            peuples=peuples,
            tile_profiles=tile_profiles,
            symmetric_core_only=symmetric_core_only,
            profil_piste=PROFIL_PISTE_P5_12233,
            exp_seed=900_000 + mode * 10_000 + (5_000 if symmetric_core_only else 0),
            rep_id=game_idx,
            max_revision_passes=0 if bot_sel < 2 else 3,
            continue_after_early_victory=cont_t8,
            probe_duel_entry_only=probe_duel_entry,
            probe_croc_2def=probe_croc_2def,
            probe_no_ralliement=probe_no_ralliement,
            v81_min_early_victory_turn=v81_min_early_turn,
            v81_reve_entry_cols_4_6=v81_reve_4_6,
            v81_nid_joker_min_threshold_3=v81_nid_joker_3,
            v81_machines_start_p1_p2=v81_start_p1_p2,
            v81_machines_start_p3_p4=v81_start_p3_p4,
            v81_abatteuse_soft_stump_first=v81_soft_abatteuse,
            v81_croc_neighbors_only=v81_croc_neigh,
            v81_alterations_cap=v81_alt_cap,
            v81_essaim_cap=v81_essaim_cap,
            v81_vigie_opens_frontiers=v81_vigie_front,
            v81_ordinary_drift_jumps_reves=v81_drift_jumps,
            v81_auto_inhale_col1=v81_auto_inhale,
            v90_piste_3_tactiques=v90_piste_3_tactiques,
            v90_reptiles_3_pieges=v90_reptiles_3_pieges,
            v90_disable_sabotage_sac=v90_disable_sabotage_sac,
            v90_patron_no_coupe_rase=v90_patron_no_coupe_rase,
        )

        state = GameState(cfg)
        trk = BoundAttackInvariantTracker()

        if bot_sel == 2:
            over = play_game_b1(state, max_steps=2000, telemetry=trk)
            _check_board_invariants(state)
            assert 1 <= over.tour_fin <= cfg.max_turns and 0.0 <= over.ratio_arbres <= 1.0
            _assert_end_telemetry_invariants(trk)
            continue

        if bot_sel in (3, 4, 5):
            weights = (
                DEFAULT_B2_WEIGHTS
                if bot_sel == 3
                else (COURSE_B2_WEIGHTS if bot_sel == 4 else PREPA_B2_WEIGHTS)
            )
            gr_roll = 2 if (bot_sel == 3 and (game_idx // 6) % 4 == 0) else 0
            over = play_game_b2(
                state,
                max_steps=2000,
                telemetry=trk,
                weights=weights,
                gardien_reve_rollouts=gr_roll,
            )
            _check_board_invariants(state)
            assert 1 <= over.tour_fin <= cfg.max_turns and 0.0 <= over.ratio_arbres <= 1.0
            _assert_end_telemetry_invariants(trk)
            continue

        steps = 0
        last_checked_tour = 0

        while True:
            steps += 1
            assert steps <= 2000, f"Non-terminaison sur game_idx={game_idx}"
            out = step_until_decision(state, max_internal_steps=2000, telemetry=trk)

            if state.tour != last_checked_tour:
                _check_board_invariants(state)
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
                assert 1 <= out.tour_fin <= cfg.max_turns
                assert 0.0 <= out.ratio_arbres <= 1.0
                _assert_end_telemetry_invariants(trk)
                break

            choice = choose_b0(state, out)
            apply_choice(state, choice, telemetry=trk)

    return end_idx - start_idx


def run_fuzzer(total_games: int = 1000, workers: int | None = None) -> tuple[float, float]:
    """Joue `total_games` parties V8.0 (394 assises orientées, Modes 1..4, B0..B2/Course/Prepa, sondes §5 & leviers §6)."""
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
    parser = argparse.ArgumentParser(description="PyPy Invariant Fuzzer V8.0")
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
