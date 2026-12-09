"""Audit de Difficulté, Coupes d'Arbres & Autopsie du Patron V8.1 (100 % stdlib PyPy 3.11 / CPython 3.12).

Répond aux 3 questions d'équilibrage sur la difficulté V8.1 :
1. Quelles sont les conditions exactes qui font que des Arbres (et des Souches) sont coupés ?
   - Partition comptable exacte (somme = 100 % des arbres abattus) par origine de machine
     (Paravent joueur min(2d6), Tirage bonus max(2d6), Le Patron), par 6 causes tactiques
     mutuellement exclusives (Balayage multi-frappes, Surcharge Seuil +1 col 3/4/6, Débordement,
     Revers/Marche arrière, Sous-effectif partiel, Parcelle ouverte à 0 Défenseur), par colonne 1..6,
     par parcelle p1..p5, par Acte (1/2/3) et Coupes rases sur Dernier Rempart.
2. Qu'est-ce qui permet d'éviter ces pertes d'Arbres pour les Défenseurs ?
   - Quantification des 7 boucliers défensifs (Parade Défenseurs, Parade Essaim, Piège perso
     & 2es frappes sauvées, Croc & 2es frappes sauvées, Étouffement Rêves, Sabotage/Harcèlement/Duel,
     Repousse finale) + autopsie contrastée Survie >=45 % vs Zone médiane vs Effondrement 0 arbre
     + échelle de maîtrise / information (B0 -> B1 -> B2 -> B2_OPEN -> B3).
3. Qu'est-ce qui permet au Patron de réussir ses coupes d'arbres et démontages ?
   - Autopsie Acte 2 (split max/min) vs Acte 3 (frappe jumelée même colonne + balayage puis
     Bulldozer), neutralisations par Rêves/Pièges/Croc, et impact des leviers CRN § 6
     (Abatteuse Opt A Souche d'abord, Départ P1/P2, Combo, Sans Campement, Pont V8.0 vs V8.1).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from bots.belief_and_ticks import TargetFilter, resolve_step2_full_with_ticks
from bots.bot_b0 import play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import (
    choose_b2,
    play_game_b1,
    play_game_b2,
    play_game_b2_open,
    score_target_b2,
)
from campaigns.designs import ALL_394_ORIENTED_ASSISES, LOT0_NEUTRE_PROFILES
from campaigns.stats_tools import cluster_means_ci95, paired_cluster_delta_ci95
from engine.core_engine import (
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    apply_choice,
    get_edited_game_over,
    step_until_decision,
)
from engine.primitives import GameOver
from engine.state import (
    MACHINE_ABATTEUSE,
    MARKER_PATRON_DIE,
    MARKER_PATRON_TOKEN,
    RULES_PRESET_V8_0,
    RULES_PRESET_V8_1,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_5_1_ATTACKS,
    TRACK_LEN,
    GameConfig,
    GameState,
    act_of_tour,
    col_has_seuil_plus_one,
    unpack_machine_card,
)
from engine.telemetry import TelemetryTracker

__all__ = (
    "BREACH_CAUSES_ORDER",
    "DIFFICULTY_LEVERS_ORDER",
    "MACHINE_ORIGINS_ORDER",
    "DifficultyAuditConfig",
    "DifficultyAutopsyTelemetry",
    "compact_difficulty_audit_for_executive_digest",
    "estimate_difficulty_audit_extra_games_for_unit",
    "parse_difficulty_audit_config",
    "render_difficulty_audit_markdown_sections",
    "run_difficulty_audit_unit_pass",
    "summarize_difficulty_audit_from_db_rows",
)

MACHINE_ORIGINS_ORDER: tuple[str, ...] = ("PARAVENT_JOUEUR", "BONUS_MAX2D6", "PATRON")

MACHINE_ORIGIN_LABELS: dict[str, str] = {
    "PARAVENT_JOUEUR": "Paravent joueur (min 2d6)",
    "BONUS_MAX2D6": "Tirages bonus 1b/1c (max 2d6)",
    "PATRON": "Le Patron (inspection & Acte 3 jumelé)",
}

BREACH_CAUSES_ORDER: tuple[str, ...] = (
    "C1_BALAYAGE_MULTI_FRAPPES",
    "C2_SURCHARGE_SEUIL_PLUS_1",
    "C3_DEBORDEMENT_VOISIN",
    "C4_REVERS_OU_MARCHE_ARRIERE",
    "C5_SOUS_EFFECTIF_PARTIEL",
    "C6_PARCELLE_OUVERTE_0_DEF",
)

BREACH_CAUSE_LABELS: dict[str, str] = {
    "C1_BALAYAGE_MULTI_FRAPPES": "2e+ frappe après balayage des Défenseurs (sans Piège)",
    "C2_SURCHARGE_SEUIL_PLUS_1": "Surcharge Seuil +1 (colonnes 3, 4 ou 6)",
    "C3_DEBORDEMENT_VOISIN": "Débordement latéral (col. 2 ↻ ou col. 5 ↺)",
    "C4_REVERS_OU_MARCHE_ARRIERE": "Frappe Derrière / Revers / Marche arrière / Rabattement",
    "C5_SOUS_EFFECTIF_PARTIEL": "Sous-effectif partiel (0 < force < Seuil)",
    "C6_PARCELLE_OUVERTE_0_DEF": "Parcelle ouverte non défendue (0 Défenseur/Insecte)",
}

DIFFICULTY_LEVERS_ORDER: tuple[str, ...] = (
    "L1_ABATTEUSE_SOFT_OPT_A",
    "L2_MACHINES_DEPART_P1_P2",
    "L3_COMBO_P1P2_ABATTEUSE_SOFT",
    "L4_SANS_CAMPEMENT_SABOTAGE",
    "L5_TEMOIN_REGLES_V8_0",
)

DIFFICULTY_LEVER_LABELS: dict[str, str] = {
    "L1_ABATTEUSE_SOFT_OPT_A": "Option A §6 : Abatteuse retire 1 Souche si déjà présente",
    "L2_MACHINES_DEPART_P1_P2": "Option B §6 : Départ reculé des machines P1 / P2",
    "L3_COMBO_P1P2_ABATTEUSE_SOFT": "Combo Option A + Option B (P1/P2 + Abatteuse douce)",
    "L4_SANS_CAMPEMENT_SABOTAGE": "Contrefactuel : sans Campement / Sabotages",
    "L5_TEMOIN_REGLES_V8_0": "Témoin historique : socle V8.0 scellé",
}

OUTCOME_BUCKETS_ORDER: tuple[str, ...] = ("SURVIE_HAUTE", "ZONE_MEDIANE", "EFFONDREMENT_0")


_ASSISE_STRIDE_INDEX: dict[str, int] = {a.key: idx for idx, a in enumerate(ALL_394_ORIENTED_ASSISES)}


@dataclass(frozen=True, slots=True)
class DifficultyAuditConfig:
    enabled: bool = False
    include_skill_ladder: bool = True
    include_difficulty_levers: bool = True
    ladder_reps_cap: int = 4
    b3_reps_cap: int = 1
    b3_assise_stride: int = 1
    lever_reps_cap: int = 4
    gardien_reve_rollouts: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": bool(self.enabled),
            "include_skill_ladder": bool(self.include_skill_ladder),
            "include_difficulty_levers": bool(self.include_difficulty_levers),
            "ladder_reps_cap": int(self.ladder_reps_cap),
            "b3_reps_cap": int(self.b3_reps_cap),
            "b3_assise_stride": int(self.b3_assise_stride),
            "lever_reps_cap": int(self.lever_reps_cap),
            "gardien_reve_rollouts": int(self.gardien_reve_rollouts),
        }


def parse_difficulty_audit_config(raw: Any) -> DifficultyAuditConfig:
    if raw is None or raw is False:
        return DifficultyAuditConfig(enabled=False)
    if raw is True:
        return DifficultyAuditConfig(enabled=True)
    if not isinstance(raw, Mapping):
        raise TypeError(f"difficulty_audit invalide (attendu objet ou booléen) : {raw!r}")
    return DifficultyAuditConfig(
        enabled=bool(raw.get("enabled", True)),
        include_skill_ladder=bool(raw.get("include_skill_ladder", True)),
        include_difficulty_levers=bool(raw.get("include_difficulty_levers", True)),
        ladder_reps_cap=max(0, int(raw.get("ladder_reps_cap", 4))),
        b3_reps_cap=max(0, int(raw.get("b3_reps_cap", 1))),
        b3_assise_stride=max(1, int(raw.get("b3_assise_stride", 1))),
        lever_reps_cap=max(0, int(raw.get("lever_reps_cap", 4))),
        gardien_reve_rollouts=max(0, int(raw.get("gardien_reve_rollouts", 0))),
    )


def estimate_difficulty_audit_extra_games_for_unit(unit: Mapping[str, Any]) -> int:
    raw = unit.get("difficulty_audit")
    if not isinstance(raw, Mapping) or not raw.get("enabled"):
        return 0
    n_games = int(unit.get("n_games", 0))
    extra = 0
    if raw.get("include_skill_ladder", True):
        reps_lad = min(n_games, max(0, int(raw.get("ladder_reps_cap", 4))))
        stride = max(1, int(raw.get("b3_assise_stride", 1)))
        a_key = str(unit.get("assise_key") or unit.get("table_id") or "")
        a_idx = _ASSISE_STRIDE_INDEX.get(a_key, 0)
        reps_b3 = min(n_games, max(0, int(raw.get("b3_reps_cap", 1)))) if (a_idx % stride) == 0 else 0
        extra += 3 * reps_lad + reps_b3
    if raw.get("include_difficulty_levers", True):
        reps_lev = min(n_games, max(0, int(raw.get("lever_reps_cap", 4))))
        extra += 5 * reps_lev
    return extra


class DifficultyAutopsyTelemetry:
    """Autopsie comptable exacte des coupes d'arbres, boucliers défensifs et coups du Patron."""

    def __init__(self) -> None:
        self.inner = TelemetryTracker(check_invariants_each_step=False)

        # Compteurs horizon édité
        self.breach_count: int = 0
        self.breach_trees_felled: int = 0
        self.breach_stumps_removed: int = 0  # tokens_removed_total - trees_felled on same hit? Wait: exact tokens_removed
        self.routes_created: int = 0
        self.coupes_rases_cnt: int = 0
        self.coupes_rases_trees: int = 0

        self.trees_by_origin: dict[str, int] = {k: 0 for k in MACHINE_ORIGINS_ORDER}
        self.breaches_by_origin: dict[str, int] = {k: 0 for k in MACHINE_ORIGINS_ORDER}
        self.strikes_by_origin: dict[str, int] = {k: 0 for k in MACHINE_ORIGINS_ORDER}
        self.trapped_by_origin: dict[str, int] = {k: 0 for k in MACHINE_ORIGINS_ORDER}
        self.parried_by_origin: dict[str, int] = {k: 0 for k in MACHINE_ORIGINS_ORDER}
        self.choked_by_origin: dict[str, int] = {k: 0 for k in MACHINE_ORIGINS_ORDER}

        self.trees_by_cause: dict[str, int] = {k: 0 for k in BREACH_CAUSES_ORDER}
        self.breaches_by_cause: dict[str, int] = {k: 0 for k in BREACH_CAUSES_ORDER}

        self.trees_by_act: list[int] = [0, 0, 0]  # Acte 1 (T1), Acte 2 (T2-5), Acte 3 (T6-8)
        self.trees_by_col: list[int] = [0] * TRACK_LEN  # col 1..6
        self.breaches_by_col: list[int] = [0] * TRACK_LEN
        self.trees_by_parcel: list[int] = [0] * 5  # p 1..5
        self.trees_by_mtype: list[int] = [0, 0]  # 0 Abatteuse, 1 Bulldozer
        self.breaches_by_mtype: list[int] = [0, 0]

        # Boucliers & préventions de pertes
        self.parades_pure_defs: int = 0
        self.parades_hybrid_essaim: int = 0
        self.trap_perso_parries: int = 0
        self.trap_croc_parries: int = 0
        self.trap_2nd_strike_saves: int = 0
        self.reve_chokes_total: int = 0
        self.sabotages_moved: int = 0
        self.duel_blocks: int = 0
        self.harcelements_count: int = 0
        self.repousse_converted_end: int = 0

        # Autopsie Patron Acte 2 vs Acte 3
        self.patron_act2_visits: int = 0
        self.patron_act3_visits: int = 0
        self.patron_act3_twin_combos: int = 0
        self.patron_act2_choked_reve: int = 0
        self.patron_act3_choked_reve: int = 0
        self.patron_act2_trapped: int = 0
        self.patron_act3_trapped: int = 0
        self.patron_act2_parried: int = 0
        self.patron_act3_parried: int = 0
        self.patron_act2_breaches: int = 0
        self.patron_act3_breaches: int = 0
        self.patron_act2_trees: int = 0
        self.patron_act3_trees: int = 0
        self.patron_act3_twin_sweep_breaches: int = 0
        self.patron_act3_twin_sweep_trees: int = 0
        self.patron_act2_dismantled: int = 0
        self.patron_act3_dismantled: int = 0
        self.patron_act3_trap_broke_combo: int = 0

        # État instantané du tour courant (horizon édité)
        self._snap_defs: dict[tuple[int, int], int] = {}
        self._snap_ins: dict[tuple[int, int], int] = {}
        self._turn_origins: dict[tuple[int, int], str] = {}
        self._turn_engaged_at_4_1: set[tuple[int, int]] = set()
        self._step5_entered_this_turn: bool = False
        self._swept_defs_this_turn: dict[tuple[int, int], int] = {}
        self._trap_saved_this_turn: dict[tuple[int, int], bool] = {}
        self._patron_trapped_first_this_turn: set[tuple[int, int]] = set()
        self._last_breach_trees: int = 0
        self._saw_route_before: set[tuple[int, int]] = set()

    def __getattr__(self, name: str) -> Any:
        return getattr(self.inner, name)

    def _refresh_board_snap(self, state: GameState) -> None:
        for r in range(state.cfg.n_players):
            for p in range(1, state.cfg.p_max + 1):
                self._snap_defs[(r, p)] = state.get_parcel_defenseurs(r, p)
                self._snap_ins[(r, p)] = state.get_parcel_insectes(r, p)

    def record_physical_ops(self, state: GameState, count: int) -> None:
        self.inner.record_physical_ops(state, count)
        if state.post_early_victory:
            return
        if state.step != STEP_5_1_ATTACKS:
            self._refresh_board_snap(state)
        elif not self._step5_entered_this_turn:
            self._on_enter_step5(state)

    def _on_enter_step5(self, state: GameState) -> None:
        self._step5_entered_this_turn = True
        self._refresh_board_snap(state)
        for mr, mt in self._turn_engaged_at_4_1:
            if state.get_machine_engaged_col(mr, mt) == 0:
                orig = self._turn_origins.get((mr, mt), "PARAVENT_JOUEUR")
                self.choked_by_origin[orig] += 1
                if orig == "PATRON":
                    if state.tour >= 6:
                        self.patron_act3_choked_reve += 1
                    else:
                        self.patron_act2_choked_reve += 1

    def on_after_engagement_markers(self, state: GameState) -> None:
        self.inner.on_after_engagement_markers(state)
        if state.post_early_victory:
            return
        self._refresh_board_snap(state)
        self._turn_origins.clear()
        self._turn_engaged_at_4_1.clear()
        self._step5_entered_this_turn = False
        bonus_machines: set[tuple[int, int]] = set()
        for b_card, b_col in state.get_bonus_draws_info():
            if 1 <= int(b_card) <= 12 and int(b_col) > 0:
                bonus_machines.add(unpack_machine_card(int(b_card)))

        for r in range(state.cfg.n_players):
            for mt in (0, 1):
                if state.get_machine_engaged_col(r, mt) > 0:
                    mk = state.get_machine_marker_kind(r, mt)
                    if mk in (MARKER_PATRON_TOKEN, MARKER_PATRON_DIE):
                        orig = "PATRON"
                    elif (r, mt) in bonus_machines:
                        orig = "BONUS_MAX2D6"
                    else:
                        orig = "PARAVENT_JOUEUR"
                    self._turn_origins[(r, mt)] = orig
                    self._turn_engaged_at_4_1.add((r, mt))

    def on_patron_revealed(
        self,
        state: GameState,
        seat_p: int,
        *,
        ab_engaged: bool,
        bu_engaged: bool,
        twin_strike: bool,
    ) -> None:
        self.inner.on_patron_revealed(
            state, seat_p, ab_engaged=ab_engaged, bu_engaged=bu_engaged, twin_strike=twin_strike
        )
        if state.post_early_victory:
            return
        if state.tour >= 6:
            self.patron_act3_visits += 1
            if twin_strike:
                self.patron_act3_twin_combos += 1
        else:
            self.patron_act2_visits += 1

    def on_patron_dismantle(self, state: GameState, ray: int, tid: str) -> None:
        self.inner.on_patron_dismantle(state, ray, tid)
        if state.post_early_victory:
            return
        if state.tour >= 6:
            self.patron_act3_dismantled += 1
        else:
            self.patron_act2_dismantled += 1

    def on_sabotage_resolved(self, state: GameState, seat: int, *, moved: bool) -> None:
        self.inner.on_sabotage_resolved(state, seat, moved=moved)
        if state.post_early_victory:
            return
        if moved:
            self.sabotages_moved += 1

    def on_duel_block(self, state: GameState, mr: int, mt: int, *, kind: str, consec_turns: int) -> None:
        self.inner.on_duel_block(state, mr, mt, kind=kind, consec_turns=consec_turns)
        if not state.post_early_victory:
            self.duel_blocks += 1

    def on_harcelement(self, state: GameState, r: int, mt: int, dst_col: int) -> None:
        self.inner.on_harcelement(state, r, mt, dst_col)
        if not state.post_early_victory:
            self.harcelements_count += 1

    def on_reve_chokes(
        self, state: GameState, slot_id: str, col: int, *, choked_count: int, tambour_present: bool
    ) -> None:
        self.inner.on_reve_chokes(state, slot_id, col, choked_count=choked_count, tambour_present=tambour_present)
        if not state.post_early_victory:
            self.reve_chokes_total += int(choked_count)

    def on_trap_parry(self, state: GameState, tr: int, tp: int, *, was_croc: bool) -> None:
        self.inner.on_trap_parry(state, tr, tp, was_croc=was_croc)
        if state.post_early_victory:
            return
        if not self._step5_entered_this_turn:
            self._on_enter_step5(state)
        self._trap_saved_this_turn[(tr, tp)] = True
        if was_croc:
            self.trap_croc_parries += 1
        else:
            self.trap_perso_parries += 1

    def on_classical_parade(
        self,
        state: GameState,
        tr: int,
        tp: int,
        *,
        seuil: int,
        n_defs: int,
        n_ins: int,
        ins_used: int,
        newly_laid: int,
    ) -> None:
        self.inner.on_classical_parade(
            state, tr, tp, seuil=seuil, n_defs=n_defs, n_ins=n_ins, ins_used=ins_used, newly_laid=newly_laid
        )
        if state.post_early_victory:
            return
        if not self._step5_entered_this_turn:
            self._on_enter_step5(state)
        if ins_used > 0:
            self.parades_hybrid_essaim += 1
        else:
            self.parades_pure_defs += 1
        if self._trap_saved_this_turn.get((tr, tp), False):
            self.trap_2nd_strike_saves += 1

    def on_breach(
        self,
        state: GameState,
        mr: int,
        mt: int,
        col: int,
        tr: int,
        tp: int,
        *,
        trees_felled: int,
        tokens_removed: int,
        coupe_rase: bool,
        mode_cible: str,
    ) -> None:
        self.inner.on_breach(
            state,
            mr,
            mt,
            col,
            tr,
            tp,
            trees_felled=trees_felled,
            tokens_removed=tokens_removed,
            coupe_rase=coupe_rase,
            mode_cible=mode_cible,
        )
        if state.post_early_victory:
            return
        if not self._step5_entered_this_turn:
            self._on_enter_step5(state)

        tf = int(trees_felled)
        tok_r = int(tokens_removed)
        self._last_breach_trees = tf
        orig = self._turn_origins.get((mr, mt), "PARAVENT_JOUEUR")
        act_idx = act_of_tour(state.tour) - 1
        col_idx = max(0, min(TRACK_LEN - 1, int(col) - 1))
        p_idx = max(0, min(4, int(tp) - 1))
        mt_idx = 0 if int(mt) == MACHINE_ABATTEUSE else 1

        self.breach_count += 1
        self.breach_trees_felled += tf
        self.breach_stumps_removed += max(0, tok_r)
        if state.is_route_forestiere(tr, tp) and (tr, tp) not in self._saw_route_before:
            self._saw_route_before.add((tr, tp))
            self.routes_created += 1
        if coupe_rase:
            self.coupes_rases_cnt += 1
            self.coupes_rases_trees += tf

        self.breaches_by_origin[orig] += 1
        self.trees_by_origin[orig] += tf
        self.trees_by_act[act_idx] += tf
        self.breaches_by_col[col_idx] += 1
        self.trees_by_col[col_idx] += tf
        self.trees_by_parcel[p_idx] += tf
        self.breaches_by_mtype[mt_idx] += 1
        self.trees_by_mtype[mt_idx] += tf

        if orig == "PATRON":
            if state.tour >= 6:
                self.patron_act3_breaches += 1
                self.patron_act3_trees += tf
            else:
                self.patron_act2_breaches += 1
                self.patron_act2_trees += tf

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
        # Lire les compteurs de l'instant avant de mettre à jour le snapshot!
        n_defs_before = self._snap_defs.get((tr, tp), 0)
        n_ins_before = self._snap_ins.get((tr, tp), 0)
        already_swept = self._swept_defs_this_turn.get((tr, tp), 0) > 0
        tf_hit = self._last_breach_trees
        self._last_breach_trees = 0

        self.inner.on_machine_strike_resolved(
            state, mr, mt, col, tr, tp, seuil=seuil, outcome=outcome, mode_cible=mode_cible
        )
        if state.post_early_victory:
            return
        if not self._step5_entered_this_turn:
            self._on_enter_step5(state)

        orig = self._turn_origins.get((mr, mt), "PARAVENT_JOUEUR")
        self.strikes_by_origin[orig] += 1
        if outcome in ("TRAP_CROC", "TRAP_PERSO"):
            self.trapped_by_origin[orig] += 1
            if orig == "PATRON":
                if state.tour >= 6:
                    self.patron_act3_trapped += 1
                    if int(mt) == MACHINE_ABATTEUSE:
                        self._patron_trapped_first_this_turn.add((tr, tp))
                else:
                    self.patron_act2_trapped += 1
        elif outcome == "PARADE":
            self.parried_by_origin[orig] += 1
            if orig == "PATRON":
                if state.tour >= 6:
                    self.patron_act3_parried += 1
                    if (tr, tp) in self._patron_trapped_first_this_turn:
                        self.patron_act3_trap_broke_combo += 1
                else:
                    self.patron_act2_parried += 1
        elif outcome in ("BREACH", "BREACH_COUPE_RASE"):
            force_before = n_defs_before + n_ins_before
            if already_swept:
                cause = "C1_BALAYAGE_MULTI_FRAPPES"
            elif force_before > 0 and force_before == (seuil - 1) and col_has_seuil_plus_one(col):
                cause = "C2_SURCHARGE_SEUIL_PLUS_1"
            elif mode_cible in ("DEBORDEMENT_HORAIRE", "DEBORDEMENT_ANTIHORAIRE"):
                cause = "C3_DEBORDEMENT_VOISIN"
            elif mode_cible in (
                "DERRIERE",
                "MARCHE_ARRIERE_DERRIERE",
                "MARCHE_ARRIERE_SUR_PLACE",
                "RABATTEMENT_SUR_PLACE",
            ):
                cause = "C4_REVERS_OU_MARCHE_ARRIERE"
            elif force_before > 0:
                cause = "C5_SOUS_EFFECTIF_PARTIEL"
            else:
                cause = "C6_PARCELLE_OUVERTE_0_DEF"

            self.breaches_by_cause[cause] += 1
            self.trees_by_cause[cause] += tf_hit
            if orig == "PATRON" and state.tour >= 6 and already_swept:
                self.patron_act3_twin_sweep_breaches += 1
                self.patron_act3_twin_sweep_trees += tf_hit

        # Mettre à jour le balayage & snapshot pour la machine suivante en Step 5
        if outcome not in ("TRAP_CROC", "TRAP_PERSO", "BLANK") and n_defs_before > 0:
            self._swept_defs_this_turn[(tr, tp)] = self._swept_defs_this_turn.get((tr, tp), 0) + n_defs_before
        self._snap_defs[(tr, tp)] = state.get_parcel_defenseurs(tr, tp)
        self._snap_ins[(tr, tp)] = state.get_parcel_insectes(tr, tp)

    def on_repousse_finale(
        self,
        state: GameState,
        *,
        quotas_by_ray: tuple[int, ...],
        stumps_before_by_ray: tuple[int, ...],
        converted_total: int,
    ) -> None:
        self.inner.on_repousse_finale(
            state,
            quotas_by_ray=quotas_by_ray,
            stumps_before_by_ray=stumps_before_by_ray,
            converted_total=converted_total,
        )
        if not state.post_early_victory:
            self.repousse_converted_end = int(converted_total)

    def record_edited_horizon_snapshot(
        self,
        state: GameState,
        *,
        tour_fin: int,
        cause_fin: str,
        score_arbres: int,
        ratio_arbres: float,
        arbres_repousse: int,
    ) -> None:
        self.inner.record_edited_horizon_snapshot(
            state,
            tour_fin=tour_fin,
            cause_fin=cause_fin,
            score_arbres=score_arbres,
            ratio_arbres=ratio_arbres,
            arbres_repousse=arbres_repousse,
        )
        self.repousse_converted_end = int(arbres_repousse)

    def on_end_turn(self, state: GameState, *, game_over: bool) -> None:
        self.inner.on_end_turn(state, game_over=game_over)
        self._swept_defs_this_turn.clear()
        self._trap_saved_this_turn.clear()
        self._patron_trapped_first_this_turn.clear()
        self._step5_entered_this_turn = False
        self._turn_origins.clear()
        self._turn_engaged_at_4_1.clear()
        if not state.post_early_victory:
            self._refresh_board_snap(state)


def _play_b2_no_campement(
    state: GameState,
    *,
    telemetry: Any | None = None,
    max_steps: int = 2000,
) -> GameOver:
    def _no_depot(tgt: tuple[Any, ...], _is_first: bool) -> bool:
        return str(tgt[0]) != "DEPOT"

    tgt_filter: TargetFilter = _no_depot
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError(f"Garde-fou max_steps={max_steps} dépassé (L4 sans Campement)")
        out = step_until_decision(state, max_internal_steps=max(2000, max_steps), telemetry=telemetry)
        if isinstance(out, GameOver):
            return out
        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            resolve_step2_full_with_ticks(
                state,
                score_target_b2,
                k_max_passes=2,
                epsilon_base=24.0,
                epsilon_step=12.0,
                target_filter=tgt_filter,
                telemetry=telemetry,
            )
            continue
        ch = choose_b2(state, out)
        apply_choice(state, ch, telemetry=telemetry)


def run_difficulty_audit_unit_pass(
    *,
    mode: int,
    peuples: tuple[str, ...],
    exp_seed: int,
    rep_start: int,
    n_games: int,
    tile_profiles: tuple[tuple[str, str], ...],
    assise_key: str,
    diff_cfg: DifficultyAuditConfig,
    profil_piste: str = "P5_12233",
    rules_preset: str = RULES_PRESET_V8_1,
) -> dict[str, Any]:
    """Exécute l'Audit Difficulté & Coupes V8.1 sur une unité (1 assise orientée)."""
    n_pl = len(peuples)
    eff_profiles = tile_profiles if tile_profiles else LOT0_NEUTRE_PROFILES

    def _make_cfg(rep_id: int, **overrides: Any) -> GameConfig:
        base = GameConfig(
            n_players=n_pl,
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_id=rep_id,
            tile_profiles=eff_profiles,
            profil_piste=profil_piste,
            rules_preset=rules_preset,
            continue_after_early_victory=True,
        )
        return replace(base, **overrides) if overrides else base

    # Accumulateurs Autopsie de base B2
    sum_breach_cnt = 0
    sum_breach_trees = 0
    sum_breach_stumps = 0
    sum_routes = 0
    sum_coupes_rases = 0
    sum_coupes_rases_trees = 0

    trees_origin = {k: 0 for k in MACHINE_ORIGINS_ORDER}
    breaches_origin = {k: 0 for k in MACHINE_ORIGINS_ORDER}
    strikes_origin = {k: 0 for k in MACHINE_ORIGINS_ORDER}
    trapped_origin = {k: 0 for k in MACHINE_ORIGINS_ORDER}
    parried_origin = {k: 0 for k in MACHINE_ORIGINS_ORDER}
    choked_origin = {k: 0 for k in MACHINE_ORIGINS_ORDER}
    trees_cause = {k: 0 for k in BREACH_CAUSES_ORDER}
    breaches_cause = {k: 0 for k in BREACH_CAUSES_ORDER}
    trees_act = [0, 0, 0]
    trees_col = [0] * TRACK_LEN
    breaches_col = [0] * TRACK_LEN
    trees_parcel = [0] * 5
    trees_mtype = [0, 0]
    breaches_mtype = [0, 0]

    shields = {
        "parades_pure": 0,
        "parades_hybrid": 0,
        "trap_perso": 0,
        "trap_croc": 0,
        "trap_2nd_saved": 0,
        "reve_chokes": 0,
        "sabotages_moved": 0,
        "duel_blocks": 0,
        "harcelements": 0,
        "repousse_converted": 0,
    }
    patron_acc = {
        "act2_visits": 0,
        "act3_visits": 0,
        "act3_twin_combos": 0,
        "act2_choked_reve": 0,
        "act3_choked_reve": 0,
        "act2_trapped": 0,
        "act3_trapped": 0,
        "act2_parried": 0,
        "act3_parried": 0,
        "act2_breaches": 0,
        "act3_breaches": 0,
        "act2_trees": 0,
        "act3_trees": 0,
        "act3_twin_sweep_breaches": 0,
        "act3_twin_sweep_trees": 0,
        "act2_dismantled": 0,
        "act3_dismantled": 0,
        "act3_trap_broke_combo": 0,
    }

    # Profils contrastés par issue (Survie haute vs Médiane vs Effondrement 0 arbre)
    # [n_games, sum_ratio_ed, sum_trees_act12, sum_traps, sum_chokes, sum_sabs, sum_coupes_rases, sum_patron_dism]
    outcome_buckets: dict[str, list[float]] = {k: [0.0] * 8 for k in OUTCOME_BUCKETS_ORDER}

    base_ed_ratios: list[float] = []
    base_t8_ratios: list[float] = []
    base_collapse_flags: list[int] = []

    for g_idx in range(n_games):
        rep_id = rep_start + g_idx
        st = GameState(_make_cfg(rep_id))
        aut = DifficultyAutopsyTelemetry()
        go_t8 = play_game_b2(
            st,
            gardien_reve_rollouts=diff_cfg.gardien_reve_rollouts,
            telemetry=aut,
        )
        go_ed = get_edited_game_over(st, go_t8)

        r_ed = float(go_ed.ratio_arbres)
        base_ed_ratios.append(r_ed)
        base_t8_ratios.append(float(go_t8.ratio_arbres))
        is_col = 1 if int(go_ed.score_arbres) == 0 else 0
        base_collapse_flags.append(is_col)

        sum_breach_cnt += aut.breach_count
        sum_breach_trees += aut.breach_trees_felled
        sum_breach_stumps += aut.breach_stumps_removed
        sum_routes += aut.routes_created
        sum_coupes_rases += aut.coupes_rases_cnt
        sum_coupes_rases_trees += aut.coupes_rases_trees

        for k in MACHINE_ORIGINS_ORDER:
            trees_origin[k] += aut.trees_by_origin[k]
            breaches_origin[k] += aut.breaches_by_origin[k]
            strikes_origin[k] += aut.strikes_by_origin[k]
            trapped_origin[k] += aut.trapped_by_origin[k]
            parried_origin[k] += aut.parried_by_origin[k]
            choked_origin[k] += aut.choked_by_origin[k]
        for k in BREACH_CAUSES_ORDER:
            trees_cause[k] += aut.trees_by_cause[k]
            breaches_cause[k] += aut.breaches_by_cause[k]
        for i in range(3):
            trees_act[i] += aut.trees_by_act[i]
        for i in range(TRACK_LEN):
            trees_col[i] += aut.trees_by_col[i]
            breaches_col[i] += aut.breaches_by_col[i]
        for i in range(5):
            trees_parcel[i] += aut.trees_by_parcel[i]
        for i in range(2):
            trees_mtype[i] += aut.trees_by_mtype[i]
            breaches_mtype[i] += aut.breaches_by_mtype[i]

        shields["parades_pure"] += aut.parades_pure_defs
        shields["parades_hybrid"] += aut.parades_hybrid_essaim
        shields["trap_perso"] += aut.trap_perso_parries
        shields["trap_croc"] += aut.trap_croc_parries
        shields["trap_2nd_saved"] += aut.trap_2nd_strike_saves
        shields["reve_chokes"] += aut.reve_chokes_total
        shields["sabotages_moved"] += aut.sabotages_moved
        shields["duel_blocks"] += aut.duel_blocks
        shields["harcelements"] += aut.harcelements_count
        shields["repousse_converted"] += aut.repousse_converted_end

        for pk in patron_acc:
            patron_acc[pk] += int(getattr(aut, f"patron_{pk}"))

        ob_k = "EFFONDREMENT_0" if is_col else ("SURVIE_HAUTE" if r_ed >= 0.45 else "ZONE_MEDIANE")
        bv = outcome_buckets[ob_k]
        bv[0] += 1.0
        bv[1] += r_ed
        bv[2] += float(aut.trees_by_act[0] + aut.trees_by_act[1])
        bv[3] += float(aut.trap_perso_parries + aut.trap_croc_parries)
        bv[4] += float(aut.reve_chokes_total)
        bv[5] += float(aut.sabotages_moved)
        bv[6] += float(aut.coupes_rases_cnt)
        bv[7] += float(aut.patron_act2_dismantled + aut.patron_act3_dismantled)

    # Échelle de compétence & d'information CRN
    ladder_res: dict[str, Any] = {}
    reps_lad = min(n_games, diff_cfg.ladder_reps_cap) if diff_cfg.include_skill_ladder else 0
    if reps_lad > 0:
        b2_lad_ed = sum(base_ed_ratios[:reps_lad]) / float(reps_lad)
        b2_lad_col = 100.0 * sum(base_collapse_flags[:reps_lad]) / float(reps_lad)
        b0_ed, b1_ed, op_ed = 0.0, 0.0, 0.0
        b0_col, b1_col, op_col = 0, 0, 0
        for g_i in range(reps_lad):
            rep_id = rep_start + g_i
            st0 = GameState(_make_cfg(rep_id))
            go0 = get_edited_game_over(st0, play_game_b0(st0))
            b0_ed += float(go0.ratio_arbres)
            if int(go0.score_arbres) == 0:
                b0_col += 1

            st1 = GameState(_make_cfg(rep_id))
            go1 = get_edited_game_over(st1, play_game_b1(st1))
            b1_ed += float(go1.ratio_arbres)
            if int(go1.score_arbres) == 0:
                b1_col += 1

            sto = GameState(_make_cfg(rep_id))
            goo = get_edited_game_over(
                sto, play_game_b2_open(sto, gardien_reve_rollouts=diff_cfg.gardien_reve_rollouts)
            )
            op_ed += float(goo.ratio_arbres)
            if int(goo.score_arbres) == 0:
                op_col += 1

        ladder_res = {
            "n_pairs": reps_lad,
            "b0_ed_mean": b0_ed / float(reps_lad),
            "b1_ed_mean": b1_ed / float(reps_lad),
            "b2_ed_mean": b2_lad_ed,
            "b2_open_ed_mean": op_ed / float(reps_lad),
            "b0_collapse_pct": 100.0 * b0_col / float(reps_lad),
            "b1_collapse_pct": 100.0 * b1_col / float(reps_lad),
            "b2_collapse_pct": b2_lad_col,
            "b2_open_collapse_pct": 100.0 * op_col / float(reps_lad),
        }

        a_idx = _ASSISE_STRIDE_INDEX.get(assise_key, 0)
        run_b3_here = (a_idx % max(1, diff_cfg.b3_assise_stride)) == 0
        reps_b3 = min(n_games, diff_cfg.b3_reps_cap) if run_b3_here else 0
        if reps_b3 > 0:
            b3_ed, b3_col = 0.0, 0
            for g_i in range(reps_b3):
                rep_id = rep_start + g_i
                st3 = GameState(_make_cfg(rep_id))
                go3 = get_edited_game_over(
                    st3,
                    play_game_b3(
                        st3,
                        k_max_passes=2,
                        n_determinizations=2,
                        max_determinizations=2,
                        max_candidates=3,
                        horizon_turns=1,
                    ),
                )
                b3_ed += float(go3.ratio_arbres)
                if int(go3.score_arbres) == 0:
                    b3_col += 1
            ladder_res["b3_n_pairs"] = reps_b3
            ladder_res["b2_b3ref_ed_mean"] = sum(base_ed_ratios[:reps_b3]) / float(reps_b3)
            ladder_res["b3_ed_mean"] = b3_ed / float(reps_b3)
            ladder_res["b3_collapse_pct"] = 100.0 * b3_col / float(reps_b3)

    # 5 Leviers de difficulté CRN (Opt A, P1/P2, Combo, Sans Campement, Pont V8.0)
    levers_res: dict[str, dict[str, Any]] = {}
    reps_lev = min(n_games, diff_cfg.lever_reps_cap) if diff_cfg.include_difficulty_levers else 0
    if reps_lev > 0:
        b_ed = sum(base_ed_ratios[:reps_lev]) / float(reps_lev)
        b_t8 = sum(base_t8_ratios[:reps_lev]) / float(reps_lev)
        b_col = 100.0 * sum(base_collapse_flags[:reps_lev]) / float(reps_lev)

        for lid in DIFFICULTY_LEVERS_ORDER:
            l_ed, l_t8, l_col = 0.0, 0.0, 0
            for g_i in range(reps_lev):
                rep_id = rep_start + g_i
                if lid == "L1_ABATTEUSE_SOFT_OPT_A":
                    cfg_l = _make_cfg(rep_id, v81_abatteuse_soft_stump_first=True)
                elif lid == "L2_MACHINES_DEPART_P1_P2":
                    cfg_l = _make_cfg(rep_id, v81_machines_start_p1_p2=True)
                elif lid == "L3_COMBO_P1P2_ABATTEUSE_SOFT":
                    cfg_l = _make_cfg(
                        rep_id, v81_machines_start_p1_p2=True, v81_abatteuse_soft_stump_first=True
                    )
                elif lid == "L5_TEMOIN_REGLES_V8_0":
                    cfg_l = _make_cfg(rep_id, rules_preset=RULES_PRESET_V8_0)
                else:
                    cfg_l = _make_cfg(rep_id)
                st_l = GameState(cfg_l)
                if lid == "L4_SANS_CAMPEMENT_SABOTAGE":
                    go_t8_l = _play_b2_no_campement(st_l)
                else:
                    go_t8_l = play_game_b2(st_l, gardien_reve_rollouts=diff_cfg.gardien_reve_rollouts)
                go_ed_l = get_edited_game_over(st_l, go_t8_l)
                l_ed += float(go_ed_l.ratio_arbres)
                l_t8 += float(go_t8_l.ratio_arbres)
                if int(go_ed_l.score_arbres) == 0:
                    l_col += 1
            levers_res[lid] = {
                "n_pairs": reps_lev,
                "base_ed_mean": b_ed,
                "lever_ed_mean": l_ed / float(reps_lev),
                "base_t8_mean": b_t8,
                "lever_t8_mean": l_t8 / float(reps_lev),
                "base_collapse_pct": b_col,
                "lever_collapse_pct": 100.0 * l_col / float(reps_lev),
            }

    return {
        "schema_version": "8.1.0",
        "assise_key": assise_key,
        "peuples": list(peuples),
        "n_players": n_pl,
        "n_games": int(n_games),
        "base_ed_mean": sum(base_ed_ratios) / float(max(1, n_games)),
        "base_t8_mean": sum(base_t8_ratios) / float(max(1, n_games)),
        "base_collapse_pct": 100.0 * sum(base_collapse_flags) / float(max(1, n_games)),
        "breaches": {
            "count": int(sum_breach_cnt),
            "trees_felled": int(sum_breach_trees),
            "stumps_removed": int(sum_breach_stumps),
            "routes_created": int(sum_routes),
            "coupes_rases_cnt": int(sum_coupes_rases),
            "coupes_rases_trees": int(sum_coupes_rases_trees),
            "trees_by_origin": trees_origin,
            "breaches_by_origin": breaches_origin,
            "strikes_by_origin": strikes_origin,
            "trapped_by_origin": trapped_origin,
            "parried_by_origin": parried_origin,
            "choked_by_origin": choked_origin,
            "trees_by_cause": trees_cause,
            "breaches_by_cause": breaches_cause,
            "trees_by_act": trees_act,
            "trees_by_col": trees_col,
            "breaches_by_col": breaches_col,
            "trees_by_parcel": trees_parcel,
            "trees_by_mtype": trees_mtype,
            "breaches_by_mtype": breaches_mtype,
        },
        "shields": shields,
        "patron": patron_acc,
        "outcome_buckets": {k: [round(x, 4) for x in v] for k, v in outcome_buckets.items()},
        "skill_ladder": ladder_res,
        "difficulty_levers": levers_res,
    }


def _seq_ci95(vals: Sequence[float]) -> dict[str, float]:
    if not vals:
        return {"mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    return cluster_means_ci95({idx: (float(v),) for idx, v in enumerate(vals)})


def _pairs_delta_ci95(pairs: Sequence[tuple[float, float]]) -> dict[str, float]:
    if not pairs:
        return {"mean_delta": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    res = paired_cluster_delta_ci95(
        {idx: ((float(a),), (float(b),)) for idx, (a, b) in enumerate(pairs)}
    )
    return {
        "mean_delta": float(res["delta_mean"]),
        "ci95_low": float(res["ci95_low"]),
        "ci95_high": float(res["ci95_high"]),
    }


def summarize_difficulty_audit_from_db_rows(
    cell_rows: Sequence[Mapping[str, Any]],
) -> dict[str, Any] | None:
    """Agrège `difficulty_audit_json` de toutes les assises en autopsie V8.1 complète."""
    import json

    units: list[dict[str, Any]] = []
    seen: set[str] = set()
    for r in cell_rows:
        raw = r.get("difficulty_audit_json")
        if not raw or not isinstance(raw, str):
            continue
        try:
            u = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(u, dict) or "breaches" not in u:
            continue
        ak = str(u.get("assise_key") or r.get("assise_key") or r.get("table_id") or "")
        if ak and ak in seen:
            continue
        if ak:
            seen.add(ak)
        units.append(u)

    if not units:
        return None

    tot_games = max(1, sum(int(u.get("n_games", 0)) for u in units))
    ed_ci = _seq_ci95([float(u["base_ed_mean"]) * 100.0 for u in units])
    t8_ci = _seq_ci95([float(u["base_t8_mean"]) * 100.0 for u in units])
    col_ci = _seq_ci95([float(u["base_collapse_pct"]) for u in units])

    tot_breaches = sum(int(u["breaches"]["count"]) for u in units)
    tot_trees = sum(int(u["breaches"]["trees_felled"]) for u in units)
    tot_stumps_out = sum(int(u["breaches"]["stumps_removed"]) for u in units)
    tot_routes = sum(int(u["breaches"]["routes_created"]) for u in units)
    tot_cr_cnt = sum(int(u["breaches"]["coupes_rases_cnt"]) for u in units)
    tot_cr_trees = sum(int(u["breaches"]["coupes_rases_trees"]) for u in units)
    denom_trees = max(1, tot_trees)
    denom_breaches = max(1, tot_breaches)

    by_origin: list[dict[str, Any]] = []
    for k in MACHINE_ORIGINS_ORDER:
        t_o = sum(int(u["breaches"]["trees_by_origin"][k]) for u in units)
        b_o = sum(int(u["breaches"]["breaches_by_origin"][k]) for u in units)
        s_o = sum(int(u["breaches"]["strikes_by_origin"][k]) for u in units)
        tr_o = sum(int(u["breaches"]["trapped_by_origin"][k]) for u in units)
        pa_o = sum(int(u["breaches"]["parried_by_origin"][k]) for u in units)
        ch_o = sum(int(u["breaches"]["choked_by_origin"][k]) for u in units)
        engaged_o = s_o + ch_o
        by_origin.append(
            {
                "origin_id": k,
                "label": MACHINE_ORIGIN_LABELS[k],
                "engaged_per_game": round(engaged_o / float(tot_games), 3),
                "choked_reve_pct": round(100.0 * ch_o / float(max(1, engaged_o)), 1),
                "trapped_pct_of_strikes": round(100.0 * tr_o / float(max(1, s_o)), 1),
                "parried_pct_of_strikes": round(100.0 * pa_o / float(max(1, s_o)), 1),
                "breaches_per_game": round(b_o / float(tot_games), 3),
                "trees_felled_per_game": round(t_o / float(tot_games), 3),
                "trees_share_pct": round(100.0 * t_o / float(denom_trees), 2),
                "trees_raw_count": t_o,
            }
        )

    by_cause: list[dict[str, Any]] = []
    for k in BREACH_CAUSES_ORDER:
        t_c = sum(int(u["breaches"]["trees_by_cause"][k]) for u in units)
        b_c = sum(int(u["breaches"]["breaches_by_cause"][k]) for u in units)
        by_cause.append(
            {
                "cause_id": k,
                "label": BREACH_CAUSE_LABELS[k],
                "breaches_per_game": round(b_c / float(tot_games), 3),
                "breaches_share_pct": round(100.0 * b_c / float(denom_breaches), 2),
                "trees_felled_per_game": round(t_c / float(tot_games), 3),
                "trees_share_pct": round(100.0 * t_c / float(denom_trees), 2),
                "trees_raw_count": t_c,
            }
        )

    acts = [sum(int(u["breaches"]["trees_by_act"][i]) for u in units) for i in range(3)]
    cols_t = [sum(int(u["breaches"]["trees_by_col"][i]) for u in units) for i in range(TRACK_LEN)]
    cols_b = [sum(int(u["breaches"]["breaches_by_col"][i]) for u in units) for i in range(TRACK_LEN)]
    parcels_t = [sum(int(u["breaches"]["trees_by_parcel"][i]) for u in units) for i in range(5)]
    mtypes_t = [sum(int(u["breaches"]["trees_by_mtype"][i]) for u in units) for i in range(2)]

    # Boucliers défensifs
    sh_sum = {k: sum(int(u["shields"][k]) for u in units) for k in units[0]["shields"]}
    traps_tot = sh_sum["trap_perso"] + sh_sum["trap_croc"]

    # Patron Acte 2 vs Acte 3
    p_sum = {k: sum(int(u["patron"][k]) for u in units) for k in units[0]["patron"]}
    p_tot_visits = max(1, p_sum["act2_visits"] + p_sum["act3_visits"])
    p_tot_dism = p_sum["act2_dismantled"] + p_sum["act3_dismantled"]

    # Profils contrastés par issue
    contrasted: dict[str, Any] = {}
    for ob_k in OUTCOME_BUCKETS_ORDER:
        v = [sum(float(u["outcome_buckets"][ob_k][j]) for u in units) for j in range(8)]
        cnt = round(v[0])
        contrasted[ob_k] = {
            "n_games": cnt,
            "share_pct": round(100.0 * cnt / float(tot_games), 2),
            "mean_ratio_ed_pct": round(100.0 * v[1] / float(max(1, cnt)), 2) if cnt > 0 else None,
            "trees_cut_act1_2_pg": round(v[2] / float(max(1, cnt)), 2) if cnt > 0 else None,
            "trap_parries_pg": round(v[3] / float(max(1, cnt)), 2) if cnt > 0 else None,
            "reve_chokes_pg": round(v[4] / float(max(1, cnt)), 2) if cnt > 0 else None,
            "sabotages_pg": round(v[5] / float(max(1, cnt)), 2) if cnt > 0 else None,
            "coupes_rases_pg": round(v[6] / float(max(1, cnt)), 2) if cnt > 0 else None,
            "patron_dismantled_pg": round(v[7] / float(max(1, cnt)), 2) if cnt > 0 else None,
        }

    # Échelle de compétence / information
    lad_units = [u for u in units if u.get("skill_ladder")]
    skill_summary: dict[str, Any] | None = None
    if lad_units:
        b1_b0 = _pairs_delta_ci95(
            [(float(u["skill_ladder"]["b1_ed_mean"]) * 100.0, float(u["skill_ladder"]["b0_ed_mean"]) * 100.0) for u in lad_units]
        )
        b2_b1 = _pairs_delta_ci95(
            [(float(u["skill_ladder"]["b2_ed_mean"]) * 100.0, float(u["skill_ladder"]["b1_ed_mean"]) * 100.0) for u in lad_units]
        )
        op_b2 = _pairs_delta_ci95(
            [(float(u["skill_ladder"]["b2_open_ed_mean"]) * 100.0, float(u["skill_ladder"]["b2_ed_mean"]) * 100.0) for u in lad_units]
        )
        b3_units = [u for u in lad_units if u["skill_ladder"].get("b3_ed_mean") is not None]
        b3_b2 = (
            _pairs_delta_ci95(
                [(float(u["skill_ladder"]["b3_ed_mean"]) * 100.0, float(u["skill_ladder"]["b2_b3ref_ed_mean"]) * 100.0) for u in b3_units]
            )
            if b3_units
            else None
        )
        skill_summary = {
            "n_assises": len(lad_units),
            "b3_n_assises": len(b3_units),
            "b0_mean_pct": round(100.0 * sum(float(u["skill_ladder"]["b0_ed_mean"]) for u in lad_units) / len(lad_units), 2),
            "b1_mean_pct": round(100.0 * sum(float(u["skill_ladder"]["b1_ed_mean"]) for u in lad_units) / len(lad_units), 2),
            "b2_mean_pct": round(100.0 * sum(float(u["skill_ladder"]["b2_ed_mean"]) for u in lad_units) / len(lad_units), 2),
            "b2_open_mean_pct": round(100.0 * sum(float(u["skill_ladder"]["b2_open_ed_mean"]) for u in lad_units) / len(lad_units), 2),
            "b3_mean_pct": (
                round(100.0 * sum(float(u["skill_ladder"]["b3_ed_mean"]) for u in b3_units) / len(b3_units), 2)
                if b3_units
                else None
            ),
            "gain_tactique_b1_minus_b0_pts": round(float(b1_b0["mean_delta"]), 2),
            "gain_coordination_b2_minus_b1_pts": round(float(b2_b1["mean_delta"]), 2),
            "cout_secret_paravents_open_minus_b2_pts": round(float(op_b2["mean_delta"]), 2),
            "gain_planification_b3_minus_b2_pts": round(float(b3_b2["mean_delta"]), 2) if b3_b2 else None,
        }

    # 5 Leviers de difficulté
    levers_summary: list[dict[str, Any]] = []
    for lid in DIFFICULTY_LEVERS_ORDER:
        lu = [u for u in units if lid in (u.get("difficulty_levers") or {})]
        if not lu:
            continue
        d_ed = _pairs_delta_ci95(
            [
                (
                    float(u["difficulty_levers"][lid]["lever_ed_mean"]) * 100.0,
                    float(u["difficulty_levers"][lid]["base_ed_mean"]) * 100.0,
                )
                for u in lu
            ]
        )
        d_t8 = _pairs_delta_ci95(
            [
                (
                    float(u["difficulty_levers"][lid]["lever_t8_mean"]) * 100.0,
                    float(u["difficulty_levers"][lid]["base_t8_mean"]) * 100.0,
                )
                for u in lu
            ]
        )
        d_col = _pairs_delta_ci95(
            [
                (
                    float(u["difficulty_levers"][lid]["lever_collapse_pct"]),
                    float(u["difficulty_levers"][lid]["base_collapse_pct"]),
                )
                for u in lu
            ]
        )
        levers_summary.append(
            {
                "lever_id": lid,
                "label": DIFFICULTY_LEVER_LABELS[lid],
                "n_assises": len(lu),
                "delta_ed_pts": round(float(d_ed["mean_delta"]), 2),
                "ci95_ed_pts": [round(float(d_ed["ci95_low"]), 2), round(float(d_ed["ci95_high"]), 2)],
                "delta_t8_pts": round(float(d_t8["mean_delta"]), 2),
                "delta_collapse_pct": round(float(d_col["mean_delta"]), 2),
            }
        )

    return {
        "schema_version": "8.1.0",
        "n_assises": len(units),
        "n_games": int(tot_games),
        "covered_assises_target": len(ALL_394_ORIENTED_ASSISES),
        "baseline": {
            "mean_ed_pct": round(float(ed_ci["mean"]), 2),
            "ci95_ed_pct": [round(float(ed_ci["ci95_low"]), 2), round(float(ed_ci["ci95_high"]), 2)],
            "mean_t8_pct": round(float(t8_ci["mean"]), 2),
            "collapse_0_pct": round(float(col_ci["mean"]), 2),
            "ci95_collapse_pct": [round(float(col_ci["ci95_low"]), 2), round(float(col_ci["ci95_high"]), 2)],
        },
        "cut_conditions": {
            "breaches_per_game": round(tot_breaches / float(tot_games), 3),
            "trees_felled_per_game": round(tot_trees / float(tot_games), 3),
            "tokens_removed_per_game": round(tot_stumps_out / float(tot_games), 3),
            "routes_created_per_game": round(tot_routes / float(tot_games), 3),
            "coupes_rases_per_game": round(tot_cr_cnt / float(tot_games), 3),
            "coupe_rase_trees_share_pct": round(100.0 * tot_cr_trees / float(denom_trees), 2),
            "trees_raw_total": int(tot_trees),
            "by_origin": by_origin,
            "by_cause": by_cause,
            "by_act_share_pct": [round(100.0 * a / float(denom_trees), 2) for a in acts],
            "by_act_per_game": [round(a / float(tot_games), 3) for a in acts],
            "by_column": [
                {
                    "col": idx + 1,
                    "breaches_pg": round(cols_b[idx] / float(tot_games), 3),
                    "trees_pg": round(cols_t[idx] / float(tot_games), 3),
                    "trees_share_pct": round(100.0 * cols_t[idx] / float(denom_trees), 2),
                }
                for idx in range(TRACK_LEN)
            ],
            "by_parcel_share_pct": [round(100.0 * p / float(denom_trees), 2) for p in parcels_t],
            "by_machine_type": {
                "abatteuse_trees_share_pct": round(100.0 * mtypes_t[0] / float(denom_trees), 2),
                "bulldozer_trees_share_pct": round(100.0 * mtypes_t[1] / float(denom_trees), 2),
            },
        },
        "defense_shields": {
            "parades_pure_pg": round(sh_sum["parades_pure"] / float(tot_games), 3),
            "parades_hybrid_essaim_pg": round(sh_sum["parades_hybrid"] / float(tot_games), 3),
            "trap_perso_parries_pg": round(sh_sum["trap_perso"] / float(tot_games), 3),
            "trap_croc_parries_pg": round(sh_sum["trap_croc"] / float(tot_games), 3),
            "trap_2nd_strike_save_rate_pct": round(100.0 * sh_sum["trap_2nd_saved"] / float(max(1, traps_tot)), 1),
            "trap_2nd_strike_saves_pg": round(sh_sum["trap_2nd_saved"] / float(tot_games), 3),
            "reve_chokes_pg": round(sh_sum["reve_chokes"] / float(tot_games), 3),
            "sabotages_moved_pg": round(sh_sum["sabotages_moved"] / float(tot_games), 3),
            "duel_blocks_pg": round(sh_sum["duel_blocks"] / float(tot_games), 3),
            "harcelements_pg": round(sh_sum["harcelements"] / float(tot_games), 3),
            "repousse_stumps_converted_pg": round(sh_sum["repousse_converted"] / float(tot_games), 3),
        },
        "patron_autopsy": {
            "visits_per_game": round((p_sum["act2_visits"] + p_sum["act3_visits"]) / float(tot_games), 3),
            "dismantled_per_visit": round(p_tot_dism / float(p_tot_visits), 3),
            "act2": {
                "visits_pg": round(p_sum["act2_visits"] / float(tot_games), 3),
                "choked_reve_pg": round(p_sum["act2_choked_reve"] / float(tot_games), 3),
                "trapped_pg": round(p_sum["act2_trapped"] / float(tot_games), 3),
                "parried_pg": round(p_sum["act2_parried"] / float(tot_games), 3),
                "breaches_pg": round(p_sum["act2_breaches"] / float(tot_games), 3),
                "trees_pg": round(p_sum["act2_trees"] / float(tot_games), 3),
                "dismantled_pg": round(p_sum["act2_dismantled"] / float(tot_games), 3),
            },
            "act3": {
                "visits_pg": round(p_sum["act3_visits"] / float(tot_games), 3),
                "twin_combos_pg": round(p_sum["act3_twin_combos"] / float(tot_games), 3),
                "choked_reve_pg": round(p_sum["act3_choked_reve"] / float(tot_games), 3),
                "trapped_pg": round(p_sum["act3_trapped"] / float(tot_games), 3),
                "trap_broke_combo_pg": round(p_sum["act3_trap_broke_combo"] / float(tot_games), 3),
                "parried_pg": round(p_sum["act3_parried"] / float(tot_games), 3),
                "breaches_pg": round(p_sum["act3_breaches"] / float(tot_games), 3),
                "trees_pg": round(p_sum["act3_trees"] / float(tot_games), 3),
                "twin_sweep_breaches_pg": round(p_sum["act3_twin_sweep_breaches"] / float(tot_games), 3),
                "twin_sweep_trees_pg": round(p_sum["act3_twin_sweep_trees"] / float(tot_games), 3),
                "dismantled_pg": round(p_sum["act3_dismantled"] / float(tot_games), 3),
            },
        },
        "contrasted_outcomes": contrasted,
        "skill_ladder": skill_summary,
        "difficulty_levers": levers_summary,
    }


def compact_difficulty_audit_for_executive_digest(
    block: Mapping[str, Any], *, slim_level: int = 0
) -> dict[str, Any]:
    if slim_level <= 0:
        return dict(block)
    out: dict[str, Any] = {
        "schema_version": block.get("schema_version", "8.1.0"),
        "n_assises": block.get("n_assises"),
        "n_games": block.get("n_games"),
        "baseline": block.get("baseline"),
        "defense_shields": block.get("defense_shields"),
        "patron_autopsy": block.get("patron_autopsy"),
        "skill_ladder": block.get("skill_ladder"),
        "contrasted_outcomes": block.get("contrasted_outcomes"),
    }
    cc = block.get("cut_conditions") or {}
    if slim_level == 1:
        out["cut_conditions"] = {
            "trees_felled_per_game": cc.get("trees_felled_per_game"),
            "coupes_rases_per_game": cc.get("coupes_rases_per_game"),
            "coupe_rase_trees_share_pct": cc.get("coupe_rase_trees_share_pct"),
            "by_act_share_pct": cc.get("by_act_share_pct"),
            "by_parcel_share_pct": cc.get("by_parcel_share_pct"),
            "by_machine_type": cc.get("by_machine_type"),
            "by_origin": [
                {
                    "id": o.get("origin_id"),
                    "share_pct": o.get("trees_share_pct"),
                    "trees_pg": o.get("trees_felled_per_game"),
                    "choked_pct": o.get("choked_reve_pct"),
                }
                for o in (cc.get("by_origin") or ())
            ],
            "by_cause": [
                {
                    "id": c.get("cause_id"),
                    "share_pct": c.get("trees_share_pct"),
                    "trees_pg": c.get("trees_felled_per_game"),
                }
                for c in (cc.get("by_cause") or ())
            ],
            "by_column": cc.get("by_column"),
        }
        out["difficulty_levers"] = [
            {
                "id": lv.get("lever_id"),
                "d_ed": lv.get("delta_ed_pts"),
                "d_t8": lv.get("delta_t8_pts"),
                "d_col": lv.get("delta_collapse_pct"),
            }
            for lv in (block.get("difficulty_levers") or ())
        ]
    else:
        out["cut_conditions"] = {
            "trees_felled_per_game": cc.get("trees_felled_per_game"),
            "coupe_rase_trees_share_pct": cc.get("coupe_rase_trees_share_pct"),
            "by_act_share_pct": cc.get("by_act_share_pct"),
            "by_origin": [[o.get("origin_id"), o.get("trees_share_pct")] for o in (cc.get("by_origin") or ())],
            "by_cause": [[c.get("cause_id"), c.get("trees_share_pct")] for c in (cc.get("by_cause") or ())],
        }
        out["difficulty_levers"] = [
            [lv.get("lever_id"), lv.get("delta_ed_pts"), lv.get("delta_collapse_pct")]
            for lv in (block.get("difficulty_levers") or ())
        ]
    return out


def render_difficulty_audit_markdown_sections(block: Mapping[str, Any]) -> list[str]:
    lines: list[str] = []
    bl = block.get("baseline") or {}
    cc = block.get("cut_conditions") or {}
    ds = block.get("defense_shields") or {}
    pa = block.get("patron_autopsy") or {}
    lines.append("## Audit de Difficulté, Coupes d'Arbres & Le Patron V8.1")
    lines.append("")
    lines.append(
        f"- **Référence B2 V8.1-Blanc** (`{block.get('n_games', 0)}` parties / `{block.get('n_assises', 0)}` assises) : "
        f"survie éditée `{bl.get('mean_ed_pct')} %` (`{bl.get('mean_t8_pct')} %` à T8), "
        f"**taux d'effondrement 0 arbre** `{bl.get('collapse_0_pct')} %`."
    )
    lines.append(
        f"- **Volume de dégâts** : `{cc.get('trees_felled_per_game')}` Arbres abattus/partie "
        f"(`{cc.get('tokens_removed_per_game')}` Pions retirés du plateau/p, `{cc.get('routes_created_per_game')}` Routes créées/p, "
        f"`{cc.get('coupes_rases_per_game')}` Coupes rases/p soit `{cc.get('coupe_rase_trees_share_pct')} %` des Arbres)."
    )
    lines.append("")
    lines.append("### 1. Origine des machines & 6 causes racines des coupes d'arbres (partition à 100 %)")
    lines.append("| Origine machine | Engagements/p | Étouffées Rêve (%) | Piégées (%) | Parées (%) | Arbres/p | Part des Arbres coupés |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for o in cc.get("by_origin") or ():
        lines.append(
            f"| {o.get('label')} | {o.get('engaged_per_game')} | {o.get('choked_reve_pct')} % | "
            f"{o.get('trapped_pct_of_strikes')} % | {o.get('parried_pct_of_strikes')} % | "
            f"{o.get('trees_felled_per_game')} | **{o.get('trees_share_pct')} %** |"
        )
    lines.append("")
    lines.append("| Cause tactique racine | Percées/p | Part Percées (%) | Arbres/p | Part Arbres coupés |")
    lines.append("|---|---:|---:|---:|---:|")
    for c in cc.get("by_cause") or ():
        lines.append(
            f"| `{c.get('cause_id')}` — {c.get('label')} | {c.get('breaches_per_game')} | "
            f"{c.get('breaches_share_pct')} % | {c.get('trees_felled_per_game')} | **{c.get('trees_share_pct')} %** |"
        )
    lines.append("")
    lines.append("### 2. Colonnes 1→6, Parcelles p1→p5 & Boucliers des Défenseurs")
    lines.append("| Colonne | Percées/p | Arbres/p | Part Arbres (%) |")
    lines.append("|---:|---:|---:|---:|")
    for col in cc.get("by_column") or ():
        lines.append(
            f"| Colonne `{col.get('col')}` | {col.get('breaches_pg')} | {col.get('trees_pg')} | {col.get('trees_share_pct')} % |"
        )
    lines.append("")
    lines.append(
        f"- **Boucliers par partie** : Parades pures `{ds.get('parades_pure_pg')}`, "
        f"Parades Essaim `{ds.get('parades_hybrid_essaim_pg')}`, Piège perso `{ds.get('trap_perso_parries_pg')}`, "
        f"Croc `{ds.get('trap_croc_parries_pg')}` (**2es frappes sauvées grâce au Piège/Croc : `{ds.get('trap_2nd_strike_save_rate_pct')} %`**, "
        f"soit `{ds.get('trap_2nd_strike_saves_pg')}`/partie), Étouffements Rêve `{ds.get('reve_chokes_pg')}`, "
        f"Sabotages actifs `{ds.get('sabotages_moved_pg')}`, Blocs Duel `{ds.get('duel_blocks_pg')}`, "
        f"Souches relevées en Repousse `{ds.get('repousse_stumps_converted_pg')}`."
    )
    lines.append("")
    a2 = pa.get("act2") or {}
    a3 = pa.get("act3") or {}
    lines.append("### 3. Autopsie du Patron (Acte 2 vs Acte 3 jumelé)")
    lines.append(
        f"- **Acte 2 (T2–T5)** : `{a2.get('visits_pg')}` inspections/p → "
        f"étouffées Rêve `{a2.get('choked_reve_pg')}`, piégées `{a2.get('trapped_pg')}`, "
        f"parées `{a2.get('parried_pg')}`, **{a2.get('trees_pg')} Arbres coupés/p**, "
        f"`{a2.get('dismantled_pg')}` démontages/p."
    )
    lines.append(
        f"- **Acte 3 (T6–T8 jumelé)** : `{a3.get('visits_pg')}` visites/p "
        f"(`{a3.get('twin_combos_pg')}` doubles combos A+B) → étouffées Rêve `{a3.get('choked_reve_pg')}`, "
        f"piégées `{a3.get('trapped_pg')}` (combo cassé par Piège : `{a3.get('trap_broke_combo_pg')}`/p), "
        f"**{a3.get('trees_pg')} Arbres coupés/p** (dont `{a3.get('twin_sweep_trees_pg')}` Arbres via balayage Abatteuse + percée Bulldozer), "
        f"`{a3.get('dismantled_pg')}` démontages/p."
    )
    lines.append("")
    co = block.get("contrasted_outcomes") or {}
    if co:
        lines.append("### 3b. Profil contrasté : Parties survivantes (≥45 %) vs Effondrements (0 Arbre)")
        lines.append("| Issue | Parties (%) | Survie éd. | Arbres Actes 1-2 | Pièges/p | Étouff. Rêve/p | Sabotages/p | Coupes rases/p | Démontages Patron/p |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for ob_k in OUTCOME_BUCKETS_ORDER:
            rv = co.get(ob_k) or {}
            lines.append(
                f"| `{ob_k}` | {rv.get('share_pct')} % | {rv.get('mean_ratio_ed_pct')} | "
                f"{rv.get('trees_cut_act1_2_pg')} | {rv.get('trap_parries_pg')} | "
                f"{rv.get('reve_chokes_pg')} | {rv.get('sabotages_pg')} | "
                f"{rv.get('coupes_rases_pg')} | {rv.get('patron_dismantled_pg')} |"
            )
        lines.append("")
    sk = block.get("skill_ladder")
    if isinstance(sk, dict) and sk:
        lines.append("### 4. Décomposition maîtrise / information (`B0 → B1 → B2 → B2_OPEN → B3`)")
        b3_seg = ""
        if sk.get("b3_mean_pct") is not None and sk.get("gain_planification_b3_minus_b2_pts") is not None:
            b3_seg = (
                f" | `B3` ({sk.get('b3_n_assises', 0)} assises): `{sk.get('b3_mean_pct')} %` "
                f"(`{float(sk['gain_planification_b3_minus_b2_pts']):+.2f}` pts planification)"
            )
        lines.append(
            f"- `B0`: `{sk.get('b0_mean_pct')} %` | `B1`: `{sk.get('b1_mean_pct')} %` (`{sk.get('gain_tactique_b1_minus_b0_pts'):+.2f}` pts tactique) | "
            f"`B2`: `{sk.get('b2_mean_pct')} %` (`{sk.get('gain_coordination_b2_minus_b1_pts'):+.2f}` pts coordination) | "
            f"`B2_OPEN`: `{sk.get('b2_open_mean_pct')} %` (`{sk.get('cout_secret_paravents_open_minus_b2_pts'):+.2f}` pts coût du paravent)"
            f"{b3_seg}."
        )
        lines.append("")
    levs = block.get("difficulty_levers") or ()
    if levs:
        lines.append("### 5. Leviers de difficulté appariés CRN (§ 6 & Pont V8.0)")
        lines.append("| Levier | Assises | Δ Édité (pts) [IC 95 %] | Δ T8 (pts) | Δ Effondrement (%) |")
        lines.append("|---|---:|---|---:|---:|")
        for lv in levs:
            ci_l = lv.get("ci95_ed_pts") or [0.0, 0.0]
            lines.append(
                f"| `{lv.get('lever_id')}` — {lv.get('label')} | {lv.get('n_assises')} | "
                f"{lv.get('delta_ed_pts'):+.2f} [{ci_l[0]:+.2f}, {ci_l[1]:+.2f}] | "
                f"{lv.get('delta_t8_pts'):+.2f} | {lv.get('delta_collapse_pct'):+.2f} % |"
            )
        lines.append("")
    return lines
