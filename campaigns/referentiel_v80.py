"""Référentiel d'Évaluation & Protocole d'Audit d'Amazonia V8 (Cœur Complet Scellé C1–C6, 394 assises orientées).

Implémente en stdlib Python 3.11 pure (compatible PyPy 3.11 Cloud Worker & CPython 3.12 local, zéro dépendance tierce, zéro API LLM) :
1. `run_referentiel_v80_unit_pass` : exécuteur d'unité worker en Double Horizon systématique (`continue_after_early_victory=True`),
   combinant la passe principale `B2` (avec vérification `M11.1` à chaque pas et capteur `M11.2` constant vs référence V7.4 `669`),
   les postures `B_Course` et `B_Prepa`, l'échelle `B0 < B1 < B2 <= B3`, les ablations chirurgicales CRN (`AVEUGLE`, `OMNISCIENT`,
   `SILO`, `FIGE`, `MYOPE_SOUCHES`), les 3 sondes rapides § 5 (`A_Duel_EntreeSeule`, `A_Croc_2Def`, `A_Sans_Ralliement`),
   et les capteurs d'ingénierie Pré-Chantier Tuiles (spectre des 6 icônes + bilan des 30 emplacements neutres `G1..M5`).
2. `summarize_referentiel_v80_from_db_rows` : agrégateur multi-assises avec IC95 bootstrap par assise orientée (zéro `POINT_ONLY`),
   écart chiral sur les 197 paires `(DIRECT, MIROIR)`, valeurs de Shapley exactes `M4.1` à `N` fixé, tableau T1–T4 pour `V8.1` (§ 6),
   et Dossier d'Ingénierie Pré-Chantier Tuiles.
3. `compact_referentiel_v80_for_executive_digest` (`< 35 Ko`) & `render_referentiel_v80_markdown_sections`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from bots.bot_b0 import play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import (
    play_game_b1,
    play_game_b2,
    play_game_b2_open,
    play_game_b_course,
    play_game_b_prepa,
)
from bots.surgical_switches import (
    play_game_surgical,
    scan_game_counterfactual_dilemmas,
)
from campaigns.designs import (
    canonicalize_cyclic_oriented_assise,
    canonicalize_dihedral_assise,
    mirror_peuples,
)
from campaigns.modular_studies import CANONICAL_30_TILES
from campaigns.stats_tools import (
    cluster_means_ci95,
    compute_peuple_shapley_within_n,
    cvar_exact_values,
    cvar_with_bootstrap_ci95,
    eval_threshold_with_ci95,
    paired_cluster_delta_ci95,
)
from engine.core_engine import get_edited_game_over
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_8,
)
from engine.state import (
    ANIMAUX_SAUVAGES,
    GARDIEN_ALLOWED_ICONS,
    GUARDIAN_ICONS_ORDER,
    MATRICE_PAIRES,
    PEUPLES_ONIRIQUES,
    PEUPLES_ORDER,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

__all__ = (
    "AXE_LABELS_V80_FR",
    "V74_BASELINE_GESTURES_PER_DECISION",
    "V74_BASELINE_GESTURES_PER_GAME",
    "V74_BASELINE_GESTURES_PER_TURN",
    "ReferentielV80Config",
    "compact_referentiel_v80_for_executive_digest",
    "estimate_referentiel_v80_extra_games_for_unit",
    "parse_referentiel_v80_config",
    "render_referentiel_v80_markdown_sections",
    "run_referentiel_v80_unit_pass",
    "summarize_referentiel_v80_from_db_rows",
)

V74_BASELINE_GESTURES_PER_GAME: float = 669.0
V74_BASELINE_GESTURES_PER_TURN: float = 90.0
V74_BASELINE_GESTURES_PER_DECISION: float = 2.80

AXE_LABELS_V80_FR: dict[str, str] = {
    "AXE_1": "Priorité 1 — Légèreté, Pureté Matérielle & Zéro Faux Dilemme du Cœur",
    "AXE_2": "Priorité 2 — Équilibre Global, Symétrie Chirale (394 assises), Coopération Muette & 6 Peuples",
    "AXE_3": "Priorité 3 — Dynamique des 3 Actes, Double Horizon des Fins & Moteurs Natifs",
}

_SLOT_EDGE_PAIR: dict[str, str] = {}
for _ek, (_t0, _t1) in MATRICE_PAIRES.items():
    _p_l, _p_r = _ek.split("_")
    _SLOT_EDGE_PAIR[_t0] = f"{_p_l}>{_p_r}"

_SURGICAL_SWITCHES_V80: tuple[str, ...] = (
    "AVEUGLE",
    "OMNISCIENT",
    "SILO",
    "FIGE",
    "MYOPE_SOUCHES",
)


@dataclass(frozen=True, slots=True)
class ReferentielV80Config:
    """Configuration du protocole d'audit V8.0 (`C1–C6` + 3 sondes § 5 + Pré-Chantier Tuiles)."""

    enabled: bool = False
    include_postures: bool = True
    include_surgical_ablations: bool = True
    include_b0_b1_b3_ladder: bool = True
    include_probes: bool = True
    include_dilemma_scan: bool = True
    ablation_reps_cap: int = 2
    probe_reps_cap: int = 4
    gardien_reve_rollouts: int = 2
    dilemma_rollouts: int = 2
    max_dilemmas_per_game: int = 6

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "include_postures": self.include_postures,
            "include_surgical_ablations": self.include_surgical_ablations,
            "include_b0_b1_b3_ladder": self.include_b0_b1_b3_ladder,
            "include_probes": self.include_probes,
            "include_dilemma_scan": self.include_dilemma_scan,
            "ablation_reps_cap": self.ablation_reps_cap,
            "probe_reps_cap": self.probe_reps_cap,
            "gardien_reve_rollouts": self.gardien_reve_rollouts,
            "dilemma_rollouts": self.dilemma_rollouts,
            "max_dilemmas_per_game": self.max_dilemmas_per_game,
        }


def parse_referentiel_v80_config(raw: Any) -> ReferentielV80Config:
    """Valide et normalise le bloc JSON `referentiel_v80` (ou `referentiel_v74`) d'un manifeste."""
    if raw is None or raw is False:
        return ReferentielV80Config(enabled=False)
    if raw is True:
        return ReferentielV80Config(enabled=True)
    if not isinstance(raw, dict):
        raise TypeError("referentiel_v80 doit être un booléen ou un objet JSON.")
    return ReferentielV80Config(
        enabled=bool(raw.get("enabled", True)),
        include_postures=bool(raw.get("include_postures", True)),
        include_surgical_ablations=bool(raw.get("include_surgical_ablations", True)),
        include_b0_b1_b3_ladder=bool(
            raw.get("include_b0_b1_b3_ladder", raw.get("include_b1_b3_ladder", True))
        ),
        include_probes=bool(raw.get("include_probes", True)),
        include_dilemma_scan=bool(raw.get("include_dilemma_scan", True)),
        ablation_reps_cap=max(1, int(raw.get("ablation_reps_cap", 2))),
        probe_reps_cap=max(1, int(raw.get("probe_reps_cap", 4))),
        gardien_reve_rollouts=max(0, int(raw.get("gardien_reve_rollouts", 2))),
        dilemma_rollouts=max(1, int(raw.get("dilemma_rollouts", 2))),
        max_dilemmas_per_game=max(2, int(raw.get("max_dilemmas_per_game", 6))),
    )


def estimate_referentiel_v80_extra_games_for_unit(unit: dict[str, Any]) -> int:
    """Estime le volume de parties appariées additionnelles exécutées par une unité `referentiel_v80`."""
    raw = unit.get("referentiel_v80")
    if raw is None:
        raw = unit.get("referentiel_v74")
    cfg = parse_referentiel_v80_config(raw)
    if not cfg.enabled:
        return 0
    n_games = int(unit.get("n_games", 1))
    ab_reps = min(n_games, cfg.ablation_reps_cap)
    pr_reps = min(n_games, cfg.probe_reps_cap)
    extra = 0
    if cfg.include_postures:
        extra += 2 * ab_reps  # B_Course + B_Prepa
    if cfg.include_surgical_ablations:
        extra += len(_SURGICAL_SWITCHES_V80) * ab_reps
    if cfg.include_b0_b1_b3_ladder:
        extra += 3 * ab_reps  # B0 + B1 + B3
    if cfg.include_probes:
        extra += 2 * pr_reps  # moyenne pondérée des 3 sondes conditionnelles à M, R, O
    if cfg.include_dilemma_scan:
        extra += 2 * min(1, ab_reps)
    return extra


def _stratum_for_peuples(peuples: tuple[str, ...]) -> str:
    nb_a = sum(1 for p in peuples if p in ANIMAUX_SAUVAGES)
    has_i = "I" in peuples
    has_h = "H" in peuples
    has_e = "E" in peuples
    if nb_a == 1 and has_i:
        return "A1_AVEC_I"
    if nb_a == 1 and not has_i:
        return "A1_SANS_I"
    if has_h and has_e and has_i:
        return "H_E_I"
    return "AUTRES"


def _repousse_cap_of_motif(motif: str) -> int:
    return 2 if motif in ("[2]", "[1+1]") else 1


def _quantile(vals: list[int] | list[float], q: float) -> float:
    if not vals:
        return 0.0
    sv = sorted(float(x) for x in vals)
    pos = max(0.0, min(1.0, q)) * float(len(sv) - 1)
    lo = int(pos)
    hi = min(len(sv) - 1, lo + 1)
    frac = pos - float(lo)
    return sv[lo] * (1.0 - frac) + sv[hi] * frac


def run_referentiel_v80_unit_pass(
    *,
    peuples: tuple[str, ...],
    mode: int = 4,
    tile_profiles: tuple[tuple[str, str], ...] = (),
    exp_seed: int = 20260800,
    rep_start: int = 0,
    n_games: int = 4,
    assise_key: str = "",
    ref_cfg: ReferentielV80Config,
    profil_piste: str = "P5_12233",
    rules_preset: str = "V8_1",
    v8_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Exécute la batterie d'audit V8 (`V8.0` / `V8.1`) complète sur une assise orientée."""
    n_pl = len(peuples)
    ov = dict(v8_overrides or {})
    oriented_key, oriented_seq = canonicalize_cyclic_oriented_assise(peuples)
    mirror_key, _ = canonicalize_cyclic_oriented_assise(mirror_peuples(oriented_seq))
    dihedral_key, _ = canonicalize_dihedral_assise(peuples)
    eff_key = assise_key or oriented_key
    stratum = _stratum_for_peuples(peuples)
    nb_a = sum(1 for p in peuples if p in ANIMAUX_SAUVAGES)
    nb_o = sum(1 for p in peuples if p in PEUPLES_ONIRIQUES)
    has_i = "I" in peuples
    has_m = "M" in peuples
    has_r = "R" in peuples
    has_o = "O" in peuples
    has_h = "H" in peuples
    has_e = "E" in peuples

    def _make_cfg(
        rep_id: int,
        *,
        probe_duel_entry_only: bool = False,
        probe_croc_2def: bool = False,
        probe_no_ralliement: bool = False,
    ) -> GameConfig:
        return GameConfig(
            n_players=n_pl,
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_id=rep_id,
            max_revision_passes=int(ov.get("max_revision_passes", 4)),
            tile_profiles=tile_profiles,
            profil_piste=profil_piste,
            rules_preset=rules_preset,
            continue_after_early_victory=True,
            probe_duel_entry_only=probe_duel_entry_only or bool(ov.get("probe_duel_entry_only", False)),
            probe_croc_2def=probe_croc_2def or bool(ov.get("probe_croc_2def", False)),
            probe_no_ralliement=probe_no_ralliement or bool(ov.get("probe_no_ralliement", False)),
            v81_min_early_victory_turn=int(ov.get("v81_min_early_victory_turn", 1)),
            v81_reve_entry_cols_4_6=bool(ov.get("v81_reve_entry_cols_4_6", False)),
            v81_nid_joker_min_threshold_3=bool(ov.get("v81_nid_joker_min_threshold_3", False)),
            v81_machines_start_p1_p2=bool(ov.get("v81_machines_start_p1_p2", False)),
            v81_machines_start_p3_p4=bool(ov.get("v81_machines_start_p3_p4", False)),
            v81_abatteuse_soft_stump_first=bool(ov.get("v81_abatteuse_soft_stump_first", False)),
            v81_croc_neighbors_only=bool(ov.get("v81_croc_neighbors_only", False)),
            v81_alterations_cap=int(ov.get("v81_alterations_cap", 3)),
            v81_essaim_cap=int(ov.get("v81_essaim_cap", 5)),
            v81_vigie_opens_frontiers=bool(ov.get("v81_vigie_opens_frontiers", False)),
            v81_ordinary_drift_jumps_reves=bool(ov.get("v81_ordinary_drift_jumps_reves", False)),
            v81_auto_inhale_col1=bool(ov.get("v81_auto_inhale_col1", False)),
        )

    ed_ratios: list[float] = []
    t8_ratios: list[float] = []
    ed_bp_hist: dict[str, int] = {}
    col_markers_all: list[int] = []

    cnt_t8 = 0
    cnt_sommeil = 0
    cnt_eveil = 0
    cnt_both_se = 0
    b2_closures_by_turn = [0] * 8  # index 0..7 -> T1..T8
    b2_dh_gain_sum_by_turn = [0.0] * 8  # en points de % (ratio_ed - ratio_t8) * 100
    b2_dh_gain_cnt_by_turn = [0] * 8
    sommeil_dh_gain_pts: list[float] = []
    eveil_dh_gain_pts: list[float] = []
    all_early_dh_gain_pts: list[float] = []

    # Accumulateurs Axe 1
    sum_phys_ops_ed = 0
    sum_decisions_ed = 0
    sum_turns_ed = 0
    sum_fiddliness_ed = 0.0
    sum_insect_ops_ed = 0
    sum_m11_1_violations = 0
    sum_total_strikes = 0
    sum_blank_strikes = 0

    sum_o_mixed_tot = 0
    sum_o_mixed_march = 0
    sum_vigie_tot = 0
    sum_vigie_moved = 0
    sum_vigie_off_o = 0
    sum_acc_act2_both = 0
    sum_acc_act2_trap = 0
    sum_acc_act2_root = 0
    sum_ecl_adj_tot = 0
    sum_ecl_on_nid = 0
    sum_inh_tot = 0
    sum_inh_yes = 0
    sum_inh_act2_tot = 0
    sum_inh_act2_kept = 0

    # Accumulateurs Axe 2 & 3 (mesurés sur l'horizon T8 complet pour la dynamique des 3 Actes, et édité pour la survie)
    sum_def1_tot = 0
    sum_def1_loc = 0
    sum_ralliement_ally = 0
    sum_constr_tot = 0
    sum_constr_cross = 0
    peuple_own_ray_trees_sum: dict[str, float] = {p: 0.0 for p in PEUPLES_ORDER}
    peuple_table_mean_trees_sum: dict[str, float] = {p: 0.0 for p in PEUPLES_ORDER}
    peuple_games_cnt: dict[str, int] = {p: 0 for p in PEUPLES_ORDER}

    sum_patron_visits = 0
    sum_patron_twins = 0
    sum_patron_dismantled = 0
    sum_deb_horaire = 0
    sum_deb_antihoraire = 0
    sum_rabattements = 0
    sum_coupes_rases = 0

    cnt_t5_reached = 0
    sum_mach_alive_t5 = 0
    sum_mach_p_ge_4_t5 = 0
    sum_losses_act1_t8 = 0
    sum_losses_act2_t8 = 0
    sum_losses_act3_t8 = 0
    sum_tokens_rem_act3_t8 = 0
    sum_eff_att_t1_5_t8 = 0
    sum_turns_t1_5_t8 = 0
    sum_eff_att_t6_8_t8 = 0
    sum_turns_t6_8_t8 = 0
    sum_repousse_cap_t8 = 0
    sum_stumps_before_t8 = 0
    sum_stumps_conv_t8 = 0

    # Moteurs natifs
    sum_ins_born = 0
    sum_ins_harc = 0
    sum_ins_parade = 0
    sum_t3a_nid_turns = 0
    sum_t3a_empty_turns = 0
    sum_nids_built = 0
    sum_nids_rooted = 0
    sum_tambour_res = 0
    sum_tambour_2nd_ok = 0
    sum_tambour_act3_res = 0
    sum_tambour_act3_2nd_ok = 0
    sum_chant_res = 0
    sum_chant_pm_ok = 0
    sum_envoutements = 0
    sum_env_attempts = 0
    sum_env_empty = 0
    sum_alt_triggered = 0
    sum_duel_blocks = 0
    sum_duel_enter = 0
    sum_duel_leave = 0
    sum_mach_blocked_ge3 = 0
    sum_croc_bites = 0
    sum_croc_acc_poses = 0
    sum_croc_acc_ally = 0

    # Accumulateurs spécifiques V8.1 (Cible 50 % à blanc, Rêves 2 places, Marche arrière, T6/T7 Rêves)
    cnt_collapse_0_trees = 0
    sum_step5_interrupts = 0
    sum_mach_at_or_1_dr_t5 = 0
    sum_eff_att_t2_5_t8 = 0
    sum_turns_t2_5_t8 = 0
    sum_reve_derive_1def = 0
    sum_reve_etouff_2def = 0
    sum_reve_derive_2def_fb = 0
    sum_reve_auto_repousse_col1 = 0
    sum_marche_arriere = 0
    sum_ma_parried_trapped = 0
    sum_ma_breaches = 0
    sum_ma_reculs = 0
    sum_ma_sur_place = 0
    sum_reve_rank_t6 = 0
    sum_reve_cnt_t6 = 0
    sum_reve_rooted_t6 = 0
    cnt_t6_reached = 0
    sum_reve_rank_t7 = 0
    sum_reve_cnt_t7 = 0
    sum_reve_rooted_t7 = 0
    cnt_t7_reached = 0

    # Pré-Chantier Tuiles : 6 icônes & 30 slots
    icon_lit_acc = [0] * 6
    icon_tilt_acc = [0] * 6
    icon_root_acc = [0] * 6
    slot_stats: dict[str, list[int]] = {}  # slot_id -> [present, built, rooted, dismantled]

    sample_cfg0 = _make_cfg(rep_start)
    for tid in sample_cfg0.lisiere_slots:
        slot_stats[tid] = [n_games, 0, 0, 0]

    for g_idx in range(n_games):
        rep_id = rep_start + g_idx
        cfg = _make_cfg(rep_id)
        st = GameState(cfg)
        trk = TelemetryTracker(check_invariants_each_step=True)
        go_t8 = play_game_b2(
            st,
            gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts,
            telemetry=trk,
        )
        go_ed = get_edited_game_over(st, go_t8)
        s_ed = trk.v80_summary(edited=True)
        s_t8 = trk.v80_summary(edited=False)

        r_ed = float(go_ed.ratio_arbres)
        r_t8 = float(go_t8.ratio_arbres)
        ed_ratios.append(r_ed)
        t8_ratios.append(r_t8)
        bp_k = str(round(r_ed * 10000))
        ed_bp_hist[bp_k] = ed_bp_hist.get(bp_k, 0) + 1

        if int(go_ed.score_arbres) == 0:
            cnt_collapse_0_trees += 1
        tf = max(1, min(8, int(go_ed.tour_fin)))
        b2_closures_by_turn[tf - 1] += 1
        cf = str(go_ed.cause_fin)
        dh_gain_pts = (r_ed - r_t8) * 100.0
        if cf == CAUSE_TOUR_8:
            cnt_t8 += 1
        elif cf == CAUSE_SOMMEIL_AND_EVEIL:
            cnt_both_se += 1
            cnt_sommeil += 1
            cnt_eveil += 1
            b2_dh_gain_sum_by_turn[tf - 1] += dh_gain_pts
            b2_dh_gain_cnt_by_turn[tf - 1] += 1
            sommeil_dh_gain_pts.append(dh_gain_pts)
            eveil_dh_gain_pts.append(dh_gain_pts)
            all_early_dh_gain_pts.append(dh_gain_pts)
        elif cf == CAUSE_SOMMEIL_PATRON:
            cnt_sommeil += 1
            b2_dh_gain_sum_by_turn[tf - 1] += dh_gain_pts
            b2_dh_gain_cnt_by_turn[tf - 1] += 1
            sommeil_dh_gain_pts.append(dh_gain_pts)
            all_early_dh_gain_pts.append(dh_gain_pts)
        elif cf == CAUSE_EVEIL_FORET:
            cnt_eveil += 1
            b2_dh_gain_sum_by_turn[tf - 1] += dh_gain_pts
            b2_dh_gain_cnt_by_turn[tf - 1] += 1
            eveil_dh_gain_pts.append(dh_gain_pts)
            all_early_dh_gain_pts.append(dh_gain_pts)

        sum_phys_ops_ed += s_ed.total_physical_ops
        sum_decisions_ed += s_ed.total_player_decisions
        sum_turns_ed += s_ed.turns_measured
        sum_fiddliness_ed += s_ed.total_physical_ops / float(max(1, s_ed.total_player_decisions))
        sum_insect_ops_ed += s_ed.insect_token_ops
        sum_m11_1_violations += s_t8.m11_1_violations
        sum_total_strikes += s_t8.total_strikes
        sum_blank_strikes += s_t8.blank_strikes
        sum_step5_interrupts += s_t8.step5_decisions_non_patron_non_vigie
        col_markers_all.extend(s_t8.column_markers_samples)

        sum_o_mixed_tot += s_ed.oiseau_mixed_rolls_total
        sum_o_mixed_march += s_ed.oiseau_mixed_chose_march
        sum_vigie_tot += s_ed.vigie_decisions_total
        sum_vigie_moved += s_ed.vigie_moved_count
        sum_vigie_off_o += s_ed.vigie_off_o_count
        sum_acc_act2_both += s_ed.accalmie_act2_both_legal
        sum_acc_act2_trap += s_ed.accalmie_act2_chose_trap
        sum_acc_act2_root += s_ed.accalmie_act2_chose_root
        sum_ecl_adj_tot += s_ed.eclosion_adj_available_total
        sum_ecl_on_nid += s_ed.eclosion_on_nid_count
        sum_inh_tot += s_ed.inhalation_col1_total
        sum_inh_yes += s_ed.inhalation_col1_inhaled
        sum_inh_act2_tot += s_ed.inhalation_col1_act2_total
        sum_inh_act2_kept += s_ed.inhalation_col1_act2_kept

        sum_def1_tot += s_ed.def1_total_poses
        sum_def1_loc += s_ed.def1_local_poses
        sum_ralliement_ally += s_ed.ralliement_ally_def1_poses
        sum_constr_tot += s_ed.constructions_total
        sum_constr_cross += s_ed.cross_constructions

        if s_ed.trees_by_ray and len(s_ed.trees_by_ray) == n_pl:
            tbl_mean_trees = sum(s_ed.trees_by_ray) / float(n_pl)
            for seat_idx, p_code in enumerate(peuples):
                peuple_own_ray_trees_sum[p_code] += float(s_ed.trees_by_ray[seat_idx])
                peuple_table_mean_trees_sum[p_code] += tbl_mean_trees
                peuple_games_cnt[p_code] += 1

        sum_patron_visits += s_ed.patron_visits
        sum_patron_twins += s_t8.patron_twin_strikes_act3
        sum_patron_dismantled += s_ed.patron_dismantled_total
        sum_deb_horaire += s_t8.debordements_horaire
        sum_deb_antihoraire += s_t8.debordements_antihoraire
        sum_rabattements += s_t8.rabattements_sur_place
        sum_coupes_rases += s_t8.coupes_rases_total

        if s_t8.t5_reached:
            cnt_t5_reached += 1
            sum_mach_alive_t5 += s_t8.machines_alive_end_t5
            sum_mach_p_ge_4_t5 += s_t8.machines_p_ge_4_end_t5
            sum_mach_at_or_1_dr_t5 += s_t8.machines_at_or_1_from_dr_end_t5
        if s_t8.turns_t6_8 >= 1:
            cnt_t6_reached += 1
            sum_reve_rank_t6 += s_t8.reve_col_rank_sum_end_t6
            sum_reve_cnt_t6 += s_t8.reve_active_count_end_t6
            sum_reve_rooted_t6 += s_t8.reve_rooted_end_t6
        if s_t8.turns_t6_8 >= 2:
            cnt_t7_reached += 1
            sum_reve_rank_t7 += s_t8.reve_col_rank_sum_end_t7
            sum_reve_cnt_t7 += s_t8.reve_active_count_end_t7
            sum_reve_rooted_t7 += s_t8.reve_rooted_end_t7
        sum_losses_act1_t8 += s_t8.losses_act1_t1
        sum_losses_act2_t8 += s_t8.losses_act2_t2_5
        sum_losses_act3_t8 += s_t8.losses_act3_t6_8
        sum_tokens_rem_act3_t8 += s_t8.tokens_removed_act3
        sum_eff_att_t1_5_t8 += s_t8.effective_attacks_t1_5
        sum_turns_t1_5_t8 += s_t8.turns_t1_5
        sum_eff_att_t2_5_t8 += s_t8.effective_attacks_t2_5
        sum_turns_t2_5_t8 += s_t8.turns_t2_5
        sum_eff_att_t6_8_t8 += s_t8.effective_attacks_t6_8
        sum_turns_t6_8_t8 += s_t8.turns_t6_8
        sum_repousse_cap_t8 += s_t8.repousse_capacity_end
        sum_stumps_before_t8 += s_t8.stumps_before_repousse_end
        sum_stumps_conv_t8 += s_t8.stumps_converted_end
        sum_reve_derive_1def += s_t8.reve_mode_derive_1def_count
        sum_reve_etouff_2def += s_t8.reve_mode_etouffement_2def_count
        sum_reve_derive_2def_fb += s_t8.reve_mode_derive_2def_fallback_count
        sum_reve_auto_repousse_col1 += s_t8.reve_auto_repousse_col1_count
        sum_marche_arriere += s_t8.marche_arriere_count
        sum_ma_parried_trapped += s_t8.marche_arriere_parried_or_trapped
        sum_ma_breaches += s_t8.marche_arriere_breaches
        sum_ma_reculs += s_t8.marche_arriere_reculs_effectifs
        sum_ma_sur_place += s_t8.marche_arriere_sur_place_rabattements

        sum_ins_born += s_t8.insectes_born_total
        sum_ins_harc += s_t8.insectes_used_harcelement
        sum_ins_parade += s_t8.insectes_used_parade
        sum_t3a_nid_turns += s_t8.temps_3a_with_nid_turns
        sum_t3a_empty_turns += s_t8.temps_3a_reserve_empty_turns
        sum_nids_built += s_t8.nids_built
        sum_nids_rooted += s_t8.nids_rooted
        sum_tambour_res += s_t8.tambour_resolutions
        sum_tambour_2nd_ok += s_t8.tambour_second_choke_useful
        sum_tambour_act3_res += s_t8.tambour_act3_resolutions
        sum_tambour_act3_2nd_ok += s_t8.tambour_act3_second_choke_useful
        sum_chant_res += s_t8.chant_resolutions
        sum_chant_pm_ok += s_t8.chant_passe_muraille_useful
        sum_envoutements += s_t8.envoutements_count
        sum_env_attempts += s_t8.envoutement_attempts
        sum_env_empty += s_t8.envoutement_reserve_empty
        sum_alt_triggered += s_t8.alterations_triggered
        sum_duel_blocks += s_t8.duel_blocks_total
        sum_duel_enter += s_t8.duel_blocks_enter
        sum_duel_leave += s_t8.duel_blocks_leave
        sum_mach_blocked_ge3 += s_t8.machines_duel_blocked_ge_3_consec
        sum_croc_bites += s_t8.croc_bites
        sum_croc_acc_poses += s_t8.croc_accalmie_poses
        sum_croc_acc_ally += s_t8.croc_accalmie_ally_poses

        for ic_i in range(6):
            icon_lit_acc[ic_i] += s_t8.icon_lit_counts[ic_i]
            icon_tilt_acc[ic_i] += s_t8.icon_gardien_tilts[ic_i]
            icon_root_acc[ic_i] += s_t8.icon_gardien_rooted[ic_i]

        for tid_b in set(s_t8.slots_built):
            if tid_b in slot_stats:
                slot_stats[tid_b][1] += 1
        for tid_r in set(s_t8.slots_rooted):
            if tid_r in slot_stats:
                slot_stats[tid_r][2] += 1
        for tid_d in s_t8.slots_dismantled_by_patron:
            if tid_d in slot_stats:
                slot_stats[tid_d][3] += 1

    # --- Passes appariées CRN : Postures B_Course / B_Prepa, Échelle B0/B1/B3 & Ablations ---
    ab_reps = min(n_games, ref_cfg.ablation_reps_cap)
    course_ed_ratios: list[float] = []
    course_t8_ratios: list[float] = []
    course_success_ratios: list[float] = []
    course_failed_t8_ratios: list[float] = []
    course_early_cnt = 0
    course_closures_by_turn = [0] * 8
    course_dh_gain_sum_by_turn = [0.0] * 8
    course_dh_gain_cnt_by_turn = [0] * 8

    prepa_ed_ratios: list[float] = []
    prepa_t8_ratios: list[float] = []
    prepa_early_cnt = 0
    prepa_stumps_before = 0
    prepa_stumps_conv = 0

    b0_ratios: list[float] = []
    b1_ratios: list[float] = []
    b3_ratios: list[float] = []
    b2_open_ratios: list[float] = []
    surgical_ratios: dict[str, list[float]] = {sw: [] for sw in _SURGICAL_SWITCHES_V80}

    for g_idx in range(ab_reps):
        rep_id = rep_start + g_idx
        cfg = _make_cfg(rep_id)

        if ref_cfg.include_postures:
            st_c = GameState(cfg)
            go_c_t8 = play_game_b_course(st_c)
            go_c_ed = get_edited_game_over(st_c, go_c_t8)
            rc_ed = float(go_c_ed.ratio_arbres)
            rc_t8 = float(go_c_t8.ratio_arbres)
            course_ed_ratios.append(rc_ed)
            course_t8_ratios.append(rc_t8)
            tf_c = max(1, min(8, int(go_c_ed.tour_fin)))
            course_closures_by_turn[tf_c - 1] += 1
            if go_c_ed.cause_fin != CAUSE_TOUR_8:
                course_early_cnt += 1
                course_success_ratios.append(rc_ed)
                course_dh_gain_sum_by_turn[tf_c - 1] += (rc_ed - rc_t8) * 100.0
                course_dh_gain_cnt_by_turn[tf_c - 1] += 1
            else:
                course_failed_t8_ratios.append(rc_t8)

            st_p = GameState(cfg)
            trk_p = TelemetryTracker(check_invariants_each_step=False)
            go_p_t8 = play_game_b_prepa(st_p, telemetry=trk_p)
            go_p_ed = get_edited_game_over(st_p, go_p_t8)
            prepa_ed_ratios.append(float(go_p_ed.ratio_arbres))
            prepa_t8_ratios.append(float(go_p_t8.ratio_arbres))
            if go_p_ed.cause_fin != CAUSE_TOUR_8:
                prepa_early_cnt += 1
            sp_t8 = trk_p.v80_summary(edited=False)
            prepa_stumps_before += sp_t8.stumps_before_repousse_end
            prepa_stumps_conv += sp_t8.stumps_converted_end

        if ref_cfg.include_b0_b1_b3_ladder:
            st0 = GameState(cfg)
            go0 = get_edited_game_over(st0, play_game_b0(st0))
            b0_ratios.append(float(go0.ratio_arbres))

            st1 = GameState(cfg)
            go1 = get_edited_game_over(st1, play_game_b1(st1))
            b1_ratios.append(float(go1.ratio_arbres))

            st3 = GameState(cfg)
            go3 = get_edited_game_over(
                st3,
                play_game_b3(
                    st3,
                    n_determinizations=2,
                    max_candidates=3,
                ),
            )
            b3_ratios.append(float(go3.ratio_arbres))

        if ref_cfg.include_surgical_ablations:
            for sw in _SURGICAL_SWITCHES_V80:
                st_sw = GameState(cfg)
                if sw == "OMNISCIENT":
                    go_sw_t8 = play_game_b2_open(
                        st_sw, gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts
                    )
                else:
                    go_sw_t8 = play_game_surgical(
                        st_sw,
                        switch=sw,
                        gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts,
                    )
                go_sw_ed = get_edited_game_over(st_sw, go_sw_t8)
                val_sw = float(go_sw_ed.ratio_arbres)
                surgical_ratios[sw].append(val_sw)
                if sw == "OMNISCIENT":
                    b2_open_ratios.append(val_sw)

    # --- 3 Sondes rapides § 5 (jusqu'à probe_reps_cap répétitions appariées CRN) ---
    pr_reps = min(n_games, ref_cfg.probe_reps_cap) if ref_cfg.include_probes else 0
    probe_duel_ratios: list[float] = []
    probe_duel_ge3_cnt = 0
    probe_croc_ratios: list[float] = []
    probe_croc_ally_poses = 0
    probe_croc_tot_poses = 0
    probe_norall_ratios: list[float] = []

    for g_idx in range(pr_reps):
        rep_id = rep_start + g_idx
        if has_m:
            cfg_d = _make_cfg(rep_id, probe_duel_entry_only=True)
            st_d = GameState(cfg_d)
            trk_d = TelemetryTracker(check_invariants_each_step=False)
            go_d = get_edited_game_over(
                st_d,
                play_game_b2(st_d, gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts, telemetry=trk_d),
            )
            probe_duel_ratios.append(float(go_d.ratio_arbres))
            probe_duel_ge3_cnt += trk_d.v80_summary(edited=False).machines_duel_blocked_ge_3_consec
        if has_r:
            cfg_c = _make_cfg(rep_id, probe_croc_2def=True)
            st_c2 = GameState(cfg_c)
            trk_c2 = TelemetryTracker(check_invariants_each_step=False)
            go_c2 = get_edited_game_over(
                st_c2,
                play_game_b2(st_c2, gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts, telemetry=trk_c2),
            )
            probe_croc_ratios.append(float(go_c2.ratio_arbres))
            sc2 = trk_c2.v80_summary(edited=False)
            probe_croc_tot_poses += sc2.croc_accalmie_poses
            probe_croc_ally_poses += sc2.croc_accalmie_ally_poses
        if has_o:
            cfg_nr = _make_cfg(rep_id, probe_no_ralliement=True)
            st_nr = GameState(cfg_nr)
            go_nr = get_edited_game_over(
                st_nr,
                play_game_b2(st_nr, gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts),
            )
            probe_norall_ratios.append(float(go_nr.ratio_arbres))

    # --- Scanner contrefactuel de dilemmes sur la 1re répétition ---
    dilemma_scanned = 0
    dilemma_nontrivial = 0
    if ref_cfg.include_dilemma_scan and n_games >= 1:
        _over_d, scan_d = scan_game_counterfactual_dilemmas(
            GameState(_make_cfg(rep_start)),
            n_rollouts=ref_cfg.dilemma_rollouts,
            max_decisions_sampled=ref_cfg.max_dilemmas_per_game,
            gardien_reve_rollouts=ref_cfg.gardien_reve_rollouts,
        )
        dilemma_scanned = int(scan_d.decisions_evaluated)
        dilemma_nontrivial = int(scan_d.true_dilemmas_top2_le10)

    b2_ab_slice = ed_ratios[:ab_reps]
    b2_pr_slice = ed_ratios[:pr_reps]

    return {
        "schema": "referentiel_v80_unit_1.0",
        "assise_key": eff_key,
        "oriented_key": oriented_key,
        "mirror_key": mirror_key,
        "dihedral_key": dihedral_key,
        "peuples": list(peuples),
        "n_players": n_pl,
        "nb_animaux": nb_a,
        "nb_oniriques": nb_o,
        "has_insectes": has_i,
        "has_h": has_h,
        "has_e": has_e,
        "has_m": has_m,
        "has_r": has_r,
        "has_o": has_o,
        "stratum": stratum,
        "n_games": n_games,
        "rules_preset": rules_preset,
        "ab_reps": ab_reps,
        "pr_reps": pr_reps,
        "b2_ed_mean": sum(ed_ratios) / float(max(1, n_games)),
        "b2_t8_mean": sum(t8_ratios) / float(max(1, n_games)),
        "b2_ab_mean": sum(b2_ab_slice) / float(max(1, len(b2_ab_slice))),
        "b2_pr_mean": sum(b2_pr_slice) / float(max(1, len(b2_pr_slice))),
        "ed_bp_hist": ed_bp_hist,
        "endings": {
            "t8": cnt_t8,
            "sommeil": cnt_sommeil,
            "eveil": cnt_eveil,
            "both_se": cnt_both_se,
            "collapse_0_trees": cnt_collapse_0_trees,
            "b2_closures_by_turn": b2_closures_by_turn,
            "b2_dh_gain_sum_by_turn": b2_dh_gain_sum_by_turn,
            "b2_dh_gain_cnt_by_turn": b2_dh_gain_cnt_by_turn,
            "sommeil_dh_gain_sum": sum(sommeil_dh_gain_pts),
            "sommeil_dh_gain_cnt": len(sommeil_dh_gain_pts),
            "eveil_dh_gain_sum": sum(eveil_dh_gain_pts),
            "eveil_dh_gain_cnt": len(eveil_dh_gain_pts),
            "all_early_dh_gain_sum": sum(all_early_dh_gain_pts),
            "all_early_dh_gain_cnt": len(all_early_dh_gain_pts),
        },
        "axe1": {
            "sum_phys_ops_ed": sum_phys_ops_ed,
            "sum_decisions_ed": sum_decisions_ed,
            "sum_turns_ed": sum_turns_ed,
            "sum_fiddliness_ed": sum_fiddliness_ed,
            "sum_insect_ops_ed": sum_insect_ops_ed,
            "sum_m11_1_violations": sum_m11_1_violations,
            "sum_total_strikes": sum_total_strikes,
            "sum_blank_strikes": sum_blank_strikes,
            "step5_interrupts": sum_step5_interrupts,
            "col_markers_p99": _quantile(col_markers_all, 0.99),
            "col_markers_max": max(col_markers_all) if col_markers_all else 0,
            "o_mixed_tot": sum_o_mixed_tot,
            "o_mixed_march": sum_o_mixed_march,
            "vigie_tot": sum_vigie_tot,
            "vigie_moved": sum_vigie_moved,
            "vigie_off_o": sum_vigie_off_o,
            "acc_act2_both": sum_acc_act2_both,
            "acc_act2_trap": sum_acc_act2_trap,
            "acc_act2_root": sum_acc_act2_root,
            "ecl_adj_tot": sum_ecl_adj_tot,
            "ecl_on_nid": sum_ecl_on_nid,
            "inh_tot": sum_inh_tot,
            "inh_yes": sum_inh_yes,
            "inh_act2_tot": sum_inh_act2_tot,
            "inh_act2_kept": sum_inh_act2_kept,
            "dilemma_scanned": dilemma_scanned,
            "dilemma_nontrivial": dilemma_nontrivial,
        },
        "axe2": {
            "def1_tot": sum_def1_tot,
            "def1_loc": sum_def1_loc,
            "ralliement_ally": sum_ralliement_ally,
            "constr_tot": sum_constr_tot,
            "constr_cross": sum_constr_cross,
            "peuple_own_ray_trees_sum": peuple_own_ray_trees_sum,
            "peuple_table_mean_trees_sum": peuple_table_mean_trees_sum,
            "peuple_games_cnt": peuple_games_cnt,
            "patron_visits": sum_patron_visits,
            "patron_twins": sum_patron_twins,
            "patron_dismantled": sum_patron_dismantled,
            "deb_horaire": sum_deb_horaire,
            "deb_antihoraire": sum_deb_antihoraire,
            "rabattements": sum_rabattements,
            "coupes_rases": sum_coupes_rases,
        },
        "axe3": {
            "cnt_t5_reached": cnt_t5_reached,
            "mach_alive_t5": sum_mach_alive_t5,
            "mach_p_ge_4_t5": sum_mach_p_ge_4_t5,
            "mach_at_or_1_dr_t5": sum_mach_at_or_1_dr_t5,
            "cnt_t6_reached": cnt_t6_reached,
            "reve_rank_t6": sum_reve_rank_t6,
            "reve_cnt_t6": sum_reve_cnt_t6,
            "reve_rooted_t6": sum_reve_rooted_t6,
            "cnt_t7_reached": cnt_t7_reached,
            "reve_rank_t7": sum_reve_rank_t7,
            "reve_cnt_t7": sum_reve_cnt_t7,
            "reve_rooted_t7": sum_reve_rooted_t7,
            "losses_act1_t8": sum_losses_act1_t8,
            "losses_act2_t8": sum_losses_act2_t8,
            "losses_act3_t8": sum_losses_act3_t8,
            "tokens_rem_act3_t8": sum_tokens_rem_act3_t8,
            "eff_att_t1_5_t8": sum_eff_att_t1_5_t8,
            "turns_t1_5_t8": sum_turns_t1_5_t8,
            "eff_att_t2_5_t8": sum_eff_att_t2_5_t8,
            "turns_t2_5_t8": sum_turns_t2_5_t8,
            "eff_att_t6_8_t8": sum_eff_att_t6_8_t8,
            "turns_t6_8_t8": sum_turns_t6_8_t8,
            "repousse_cap_t8": sum_repousse_cap_t8,
            "stumps_before_t8": sum_stumps_before_t8,
            "stumps_conv_t8": sum_stumps_conv_t8,
            "reve_derive_1def": sum_reve_derive_1def,
            "reve_etouff_2def": sum_reve_etouff_2def,
            "reve_derive_2def_fb": sum_reve_derive_2def_fb,
            "reve_auto_repousse_col1": sum_reve_auto_repousse_col1,
            "marche_arriere": sum_marche_arriere,
            "ma_parried_trapped": sum_ma_parried_trapped,
            "ma_breaches": sum_ma_breaches,
            "ma_reculs": sum_ma_reculs,
            "ma_sur_place": sum_ma_sur_place,
            "ins_born": sum_ins_born,
            "ins_harc": sum_ins_harc,
            "ins_parade": sum_ins_parade,
            "t3a_nid_turns": sum_t3a_nid_turns,
            "t3a_empty_turns": sum_t3a_empty_turns,
            "nids_built": sum_nids_built,
            "nids_rooted": sum_nids_rooted,
            "tambour_res": sum_tambour_res,
            "tambour_2nd_ok": sum_tambour_2nd_ok,
            "tambour_act3_res": sum_tambour_act3_res,
            "tambour_act3_2nd_ok": sum_tambour_act3_2nd_ok,
            "chant_res": sum_chant_res,
            "chant_pm_ok": sum_chant_pm_ok,
            "envoutements": sum_envoutements,
            "env_attempts": sum_env_attempts,
            "env_empty": sum_env_empty,
            "alt_triggered": sum_alt_triggered,
            "duel_blocks": sum_duel_blocks,
            "duel_enter": sum_duel_enter,
            "duel_leave": sum_duel_leave,
            "mach_blocked_ge3": sum_mach_blocked_ge3,
            "croc_bites": sum_croc_bites,
            "croc_acc_poses": sum_croc_acc_poses,
            "croc_acc_ally": sum_croc_acc_ally,
        },
        "postures": {
            "course_ed_mean": (sum(course_ed_ratios) / len(course_ed_ratios)) if course_ed_ratios else None,
            "course_t8_mean": (sum(course_t8_ratios) / len(course_t8_ratios)) if course_t8_ratios else None,
            "course_early_cnt": course_early_cnt,
            "course_n": len(course_ed_ratios),
            "course_success_sum": sum(course_success_ratios),
            "course_success_cnt": len(course_success_ratios),
            "course_failed_t8_sum": sum(course_failed_t8_ratios),
            "course_failed_t8_cnt": len(course_failed_t8_ratios),
            "course_closures_by_turn": course_closures_by_turn,
            "course_dh_gain_sum_by_turn": course_dh_gain_sum_by_turn,
            "course_dh_gain_cnt_by_turn": course_dh_gain_cnt_by_turn,
            "prepa_ed_mean": (sum(prepa_ed_ratios) / len(prepa_ed_ratios)) if prepa_ed_ratios else None,
            "prepa_t8_mean": (sum(prepa_t8_ratios) / len(prepa_t8_ratios)) if prepa_t8_ratios else None,
            "prepa_early_cnt": prepa_early_cnt,
            "prepa_n": len(prepa_ed_ratios),
            "prepa_stumps_before": prepa_stumps_before,
            "prepa_stumps_conv": prepa_stumps_conv,
        },
        "ladder_and_surgical": {
            "b0_mean": (sum(b0_ratios) / len(b0_ratios)) if b0_ratios else None,
            "b1_mean": (sum(b1_ratios) / len(b1_ratios)) if b1_ratios else None,
            "b3_mean": (sum(b3_ratios) / len(b3_ratios)) if b3_ratios else None,
            "b2_open_mean": (sum(b2_open_ratios) / len(b2_open_ratios)) if b2_open_ratios else None,
            "surgical_means": {
                sw: (sum(vals) / len(vals)) if vals else None
                for sw, vals in surgical_ratios.items()
            },
        },
        "probes": {
            "duel_entry_only_mean": (sum(probe_duel_ratios) / len(probe_duel_ratios)) if probe_duel_ratios else None,
            "duel_entry_only_ge3_cnt": probe_duel_ge3_cnt,
            "duel_entry_only_n": len(probe_duel_ratios),
            "croc_2def_mean": (sum(probe_croc_ratios) / len(probe_croc_ratios)) if probe_croc_ratios else None,
            "croc_2def_ally_poses": probe_croc_ally_poses,
            "croc_2def_tot_poses": probe_croc_tot_poses,
            "croc_2def_n": len(probe_croc_ratios),
            "no_ralliement_mean": (sum(probe_norall_ratios) / len(probe_norall_ratios)) if probe_norall_ratios else None,
            "no_ralliement_n": len(probe_norall_ratios),
        },
        "pre_chantier_tuiles": {
            "icon_lit": icon_lit_acc,
            "icon_tilt": icon_tilt_acc,
            "icon_root": icon_root_acc,
            "slot_stats": slot_stats,
        },
    }


def _extract_v80_payloads(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    payloads: list[dict[str, Any]] = []
    for r in rows:
        raw = r.get("referentiel_v80_json") or r.get("referentiel_v74_json") or r.get("referentiel_v80")
        if isinstance(raw, str) and raw.strip():
            obj = json.loads(raw)
        elif isinstance(raw, dict):
            obj = raw
        else:
            continue
        if isinstance(obj, dict) and str(obj.get("schema", "")).startswith("referentiel_v80_unit"):
            payloads.append(obj)
    return payloads


def _seq_ci95(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0, "se": 0.0}
    return cluster_means_ci95({idx: (float(v),) for idx, v in enumerate(vals)})


def _pairs_delta_ci95(pairs: list[tuple[float, float]]) -> dict[str, float]:
    if not pairs:
        return {"mean": 0.0, "delta_mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0, "p_value": 1.0}
    res = paired_cluster_delta_ci95(
        {idx: ((float(a),), (float(b),)) for idx, (a, b) in enumerate(pairs)}
    )
    return {
        "mean": float(res["delta_mean"]),
        "delta_mean": float(res["delta_mean"]),
        "ci95_low": float(res["ci95_low"]),
        "ci95_high": float(res["ci95_high"]),
        "p_value": float(res["p_value"]),
    }


def _eval_v8_criterion(
    value: float,
    ci95_low: float,
    ci95_high: float,
    *,
    low: float | None = None,
    high: float | None = None,
) -> dict[str, Any]:
    if low is not None and high is not None:
        spec: dict[str, Any] = {"op": "in_range", "target_low": low, "target_high": high}
    elif low is not None:
        spec = {"op": ">=", "target": low}
    elif high is not None:
        spec = {"op": "==" if high == 0.0 and ci95_low == ci95_high == value else "<=", "target": high}
    else:
        spec = {"op": "<=", "target": 0.0}
    res = eval_threshold_with_ci95(value, spec, ci95_low=ci95_low, ci95_high=ci95_high)
    return {
        "value": round(float(value), 4),
        "status": str(res["ci_verdict"]),
        **res,
    }


def summarize_referentiel_v80_from_db_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Agrège toutes les unités `referentiel_v80` avec IC95 bootstrap par assise orientée."""
    units = _extract_v80_payloads(rows)
    if not units:
        return {}

    n_assises = len(units)
    tot_games = sum(int(u["n_games"]) for u in units)

    # 1. Survie globale, CVaR 20 %, dispersion brute & Empirical-Bayes, chiralité 197 paires
    b2_ed_pct_by_unit = [float(u["b2_ed_mean"]) * 100.0 for u in units]
    b2_t8_pct_by_unit = [float(u["b2_t8_mean"]) * 100.0 for u in units]
    surv_ci = _seq_ci95(b2_ed_pct_by_unit)
    surv_t8_ci = _seq_ci95(b2_t8_pct_by_unit)

    clusters_bp_hists: list[dict[int, int]] = []
    pooled_vals_pct: list[float] = []
    for u in units:
        h_u = {int(k_bp): int(cnt_bp) for k_bp, cnt_bp in u["ed_bp_hist"].items() if int(cnt_bp) > 0}
        if h_u:
            clusters_bp_hists.append(h_u)
        for k_bp, cnt_bp in h_u.items():
            pooled_vals_pct.extend([float(k_bp) / 100.0] * cnt_bp)
    cvar20_pct = float(cvar_exact_values(pooled_vals_pct, alpha=0.20))
    cvar20_boot = cvar_with_bootstrap_ci95(clusters_bp_hists, alpha=0.20)
    cvar20_lo_pct = (
        float(cvar20_boot["ci95_low"]) * 100.0
        if cvar20_boot.get("ci95_low") is not None
        else cvar20_pct
    )
    cvar20_hi_pct = (
        float(cvar20_boot["ci95_high"]) * 100.0
        if cvar20_boot.get("ci95_high") is not None
        else cvar20_pct
    )

    disp_brut_pts = (max(b2_ed_pct_by_unit) - min(b2_ed_pct_by_unit)) if n_assises >= 2 else 0.0
    # Rétrécissement Empirical-Bayes (James-Stein) approximé sur la variance inter-assises
    grand_mean = surv_ci["mean"]
    between_var = (
        sum((x - grand_mean) ** 2 for x in b2_ed_pct_by_unit) / float(max(1, n_assises - 1))
        if n_assises >= 2
        else 0.0
    )
    avg_reps = max(1.0, float(tot_games) / float(max(1, n_assises)))
    within_var_est = 165.0 / avg_reps  # sigma_intra ~ 12.8 pts en V8
    shrink = max(0.0, (between_var - within_var_est) / max(1e-6, between_var)) if between_var > 0 else 0.0
    shrunk_vals = [grand_mean + (shrink**0.5) * (x - grand_mean) for x in b2_ed_pct_by_unit]
    disp_eb_pts = (max(shrunk_vals) - min(shrunk_vals)) if n_assises >= 2 else 0.0

    # Symétrie chirale sur les paires (oriented_key <-> mirror_key)
    by_oriented: dict[str, dict[str, Any]] = {str(u["oriented_key"]): u for u in units}
    seen_chiral: set[str] = set()
    chiral_abs_diffs: list[float] = []
    chiral_pairs_detail: list[dict[str, Any]] = []
    for ok_k, u_a in sorted(by_oriented.items()):
        mk_k = str(u_a["mirror_key"])
        if ok_k in seen_chiral or mk_k in seen_chiral:
            continue
        if mk_k in by_oriented and mk_k != ok_k:
            u_b = by_oriented[mk_k]
            seen_chiral.add(ok_k)
            seen_chiral.add(mk_k)
            diff_ab = (float(u_a["b2_ed_mean"]) - float(u_b["b2_ed_mean"])) * 100.0
            chiral_abs_diffs.append(abs(diff_ab))
            chiral_pairs_detail.append(
                {
                    "direct_key": ok_k,
                    "mirror_key": mk_k,
                    "direct_pct": round(float(u_a["b2_ed_mean"]) * 100.0, 2),
                    "mirror_pct": round(float(u_b["b2_ed_mean"]) * 100.0, 2),
                    "abs_gap_pts": round(abs(diff_ab), 2),
                }
            )
    chiral_pairs_detail.sort(key=lambda d: -float(d["abs_gap_pts"]))
    chiral_ci = _seq_ci95(chiral_abs_diffs)
    chiral_max_pts = max(chiral_abs_diffs) if chiral_abs_diffs else 0.0

    # Amplitude 3J..6J (M10.1)
    by_n_vals: dict[int, list[float]] = {3: [], 4: [], 5: [], 6: []}
    for u in units:
        by_n_vals.setdefault(int(u["n_players"]), []).append(float(u["b2_ed_mean"]) * 100.0)
    by_n_summary: dict[str, Any] = {}
    n_means_present: list[float] = []
    for n_k in (3, 4, 5, 6):
        vals_n = by_n_vals.get(n_k, [])
        if vals_n:
            ci_n = _seq_ci95(vals_n)
            by_n_summary[f"{n_k}J"] = {
                "n_assises": len(vals_n),
                "mean_pct": round(ci_n["mean"], 2),
                "ci95": [round(ci_n["ci95_low"], 2), round(ci_n["ci95_high"], 2)],
            }
            n_means_present.append(ci_n["mean"])
    amp_n_pts = (max(n_means_present) - min(n_means_present)) if len(n_means_present) >= 2 else 0.0

    # Shapley M4.1 des 6 Peuples à N fixé (3J, 4J, 5J) puis agrégé par pondération d'assises
    shapley_acc: dict[str, float] = {p: 0.0 for p in PEUPLES_ORDER}
    shapley_w_tot = 0.0
    for n_k in (3, 4, 5):
        sub_n = [
            (tuple(str(x) for x in u["peuples"]), float(u["b2_ed_mean"]) * 100.0, float(max(1, int(u["n_games"]))))
            for u in units
            if int(u["n_players"]) == n_k
        ]
        if not sub_n:
            continue
        sh_n = compute_peuple_shapley_within_n(sub_n, peuples_universe=PEUPLES_ORDER)
        if sh_n.get("estimable"):
            w_n = float(len(sub_n))
            phi_map = sh_n.get("phi_by_peuple") or {}
            for p_code in PEUPLES_ORDER:
                val_p = phi_map.get(p_code)
                if val_p is not None:
                    shapley_acc[p_code] += w_n * float(val_p)
            shapley_w_tot += w_n
    shapley_pooled: dict[str, float] = (
        {p: shapley_acc[p] / shapley_w_tot for p in PEUPLES_ORDER}
        if shapley_w_tot > 0.0
        else {}
    )
    shapley_vals = list(shapley_pooled.values())
    shapley_spread_pts = (max(shapley_vals) - min(shapley_vals)) if len(shapley_vals) >= 2 else 0.0

    # Survie propre par rayon vs moyenne de table (contrôle R <= 4,5 pts / 0,5 arbre)
    own_ray_gaps: dict[str, dict[str, float]] = {}
    for p_code in PEUPLES_ORDER:
        cnt_p = sum(int(u["axe2"]["peuple_games_cnt"].get(p_code, 0)) for u in units)
        if cnt_p > 0:
            own_t = sum(float(u["axe2"]["peuple_own_ray_trees_sum"].get(p_code, 0.0)) for u in units) / cnt_p
            tbl_t = sum(float(u["axe2"]["peuple_table_mean_trees_sum"].get(p_code, 0.0)) for u in units) / cnt_p
            own_ray_gaps[p_code] = {
                "own_ray_trees": round(own_t, 3),
                "table_mean_trees": round(tbl_t, 3),
                "gap_trees": round(own_t - tbl_t, 3),
                "gap_pts": round((own_t - tbl_t) / 11.0 * 100.0, 2),
            }

    is_v81 = any(str(u.get("rules_preset") or "V8_0") == "V8_1" for u in units)

    # Échelle B0 < B1 < B2 <= B3 & Ablations chirurgicales CRN
    b0_pairs = [(float(u["ladder_and_surgical"]["b0_mean"]) * 100.0, float(u["b2_ab_mean"]) * 100.0) for u in units if u["ladder_and_surgical"]["b0_mean"] is not None]
    b1_pairs = [(float(u["ladder_and_surgical"]["b1_mean"]) * 100.0, float(u["b2_ab_mean"]) * 100.0) for u in units if u["ladder_and_surgical"]["b1_mean"] is not None]
    b2_minus_b1_pairs = [(float(u["b2_ab_mean"]) * 100.0, float(u["ladder_and_surgical"]["b1_mean"]) * 100.0) for u in units if u["ladder_and_surgical"]["b1_mean"] is not None]
    b3_pairs = [(float(u["ladder_and_surgical"]["b3_mean"]) * 100.0, float(u["b2_ab_mean"]) * 100.0) for u in units if u["ladder_and_surgical"]["b3_mean"] is not None]
    open_pairs = [(float(u["ladder_and_surgical"]["b2_open_mean"]) * 100.0, float(u["b2_ab_mean"]) * 100.0) for u in units if u["ladder_and_surgical"]["b2_open_mean"] is not None]
    aveugle_pairs = [(float(u["b2_ab_mean"]) * 100.0, float(u["ladder_and_surgical"]["surgical_means"]["AVEUGLE"]) * 100.0) for u in units if u["ladder_and_surgical"]["surgical_means"].get("AVEUGLE") is not None]
    silo_pairs = [(float(u["b2_ab_mean"]) * 100.0, float(u["ladder_and_surgical"]["surgical_means"]["SILO"]) * 100.0) for u in units if u["ladder_and_surgical"]["surgical_means"].get("SILO") is not None]

    b2_minus_b1 = _pairs_delta_ci95(b2_minus_b1_pairs)
    b3_minus_b2 = _pairs_delta_ci95(b3_pairs)
    open_minus_b2 = _pairs_delta_ci95(open_pairs)
    m1_1_secret = _pairs_delta_ci95(aveugle_pairs)
    m2_1_solidarity = _pairs_delta_ci95(silo_pairs)

    # Axe 1 : Gestes physiques M11.2, M11.1 & 5 Dilemmes Ockham
    ops_per_game_units = [float(u["axe1"]["sum_phys_ops_ed"]) / float(max(1, u["n_games"])) for u in units]
    ops_per_turn_units = [float(u["axe1"]["sum_phys_ops_ed"]) / float(max(1, u["axe1"]["sum_turns_ed"])) for u in units]
    fidd_units = [float(u["axe1"]["sum_fiddliness_ed"]) / float(max(1, u["n_games"])) for u in units]
    ins_ops_i_units = [
        float(u["axe1"]["sum_insect_ops_ed"]) / float(max(1, u["n_games"]))
        for u in units
        if u["has_insectes"]
    ]
    ops_game_ci = _seq_ci95(ops_per_game_units)
    ops_turn_ci = _seq_ci95(ops_per_turn_units)
    fidd_ci = _seq_ci95(fidd_units)
    ins_ops_ci = _seq_ci95(ins_ops_i_units)

    tot_m11_1 = sum(int(u["axe1"]["sum_m11_1_violations"]) for u in units)
    tot_strikes = sum(int(u["axe1"]["sum_total_strikes"]) for u in units)
    tot_blanks = sum(int(u["axe1"]["sum_blank_strikes"]) for u in units)
    blank_pct = 100.0 * tot_blanks / float(max(1, tot_strikes))
    step5_interrupts = sum(int(u["axe1"].get("step5_interrupts", 0)) for u in units)
    p99_col_markers = max((float(u["axe1"]["col_markers_p99"]) for u in units), default=0.0)

    o_mix_tot = sum(int(u["axe1"]["o_mixed_tot"]) for u in units)
    o_mix_march_pct = 100.0 * sum(int(u["axe1"]["o_mixed_march"]) for u in units) / float(max(1, o_mix_tot))
    vig_tot = sum(int(u["axe1"]["vigie_tot"]) for u in units)
    vig_off_o_pct = 100.0 * sum(int(u["axe1"]["vigie_off_o"]) for u in units) / float(max(1, vig_tot))
    vig_moved_pct = 100.0 * sum(int(u["axe1"]["vigie_moved"]) for u in units) / float(max(1, vig_tot))
    acc_both = sum(int(u["axe1"]["acc_act2_both"]) for u in units)
    acc_trap_pct = 100.0 * sum(int(u["axe1"]["acc_act2_trap"]) for u in units) / float(max(1, acc_both))
    acc_root_pct = 100.0 * sum(int(u["axe1"]["acc_act2_root"]) for u in units) / float(max(1, acc_both))
    ecl_tot = sum(int(u["axe1"]["ecl_adj_tot"]) for u in units)
    ecl_nid_pct = 100.0 * sum(int(u["axe1"]["ecl_on_nid"]) for u in units) / float(max(1, ecl_tot))
    inh_tot = sum(int(u["axe1"]["inh_tot"]) for u in units)
    inh_yes_pct = 100.0 * sum(int(u["axe1"]["inh_yes"]) for u in units) / float(max(1, inh_tot))
    inh_act2_tot = sum(int(u["axe1"]["inh_act2_tot"]) for u in units)
    inh_act2_kept_pct = 100.0 * sum(int(u["axe1"]["inh_act2_kept"]) for u in units) / float(max(1, inh_act2_tot))

    # Axe 2 : Solidarité M2.2, rythme 1er pion, assises témoins § 3.3
    tot_constr = sum(int(u["axe2"]["constr_tot"]) for u in units)
    cross_constr_pct = 100.0 * sum(int(u["axe2"]["constr_cross"]) for u in units) / float(max(1, tot_constr))
    tot_def1 = sum(int(u["axe2"]["def1_tot"]) for u in units)
    def1_local_pct = 100.0 * sum(int(u["axe2"]["def1_loc"]) for u in units) / float(max(1, tot_def1))
    collapse_0_pct = 100.0 * sum(int(u["endings"].get("collapse_0_trees", 0)) for u in units) / float(max(1, tot_games))

    u_4j_hi = [u for u in units if u["n_players"] == 4 and u["has_h"] and u["has_insectes"]]
    u_4j_noi = [u for u in units if u["n_players"] == 4 and not u["has_insectes"]]
    mean_4j_hi = (sum(float(u["b2_ed_mean"]) * 100.0 for u in u_4j_hi) / len(u_4j_hi)) if u_4j_hi else None
    mean_4j_noi = (sum(float(u["b2_ed_mean"]) * 100.0 for u in u_4j_noi) / len(u_4j_noi)) if u_4j_noi else None
    sommeil_4j_hi_pct = (
        100.0 * sum(int(u["endings"]["sommeil"]) for u in u_4j_hi) / float(max(1, sum(int(u["n_games"]) for u in u_4j_hi)))
        if u_4j_hi
        else 0.0
    )

    # Axe 3 : Escalade 3 Actes, Double Horizon M9.2, 3 Postures & Tableau T1–T4 pour V8.1
    tot_mach_t5 = sum(int(u["axe3"]["mach_alive_t5"]) for u in units)
    mach_p_ge_4_t5_pct = 100.0 * sum(int(u["axe3"]["mach_p_ge_4_t5"]) for u in units) / float(max(1, tot_mach_t5))
    mach_dr_depth_t5_pct = 100.0 * sum(int(u["axe3"].get("mach_at_or_1_dr_t5", 0)) for u in units) / float(max(1, tot_mach_t5))
    loss_a1 = sum(int(u["axe3"]["losses_act1_t8"]) for u in units)
    loss_a2 = sum(int(u["axe3"]["losses_act2_t8"]) for u in units)
    loss_a3 = sum(int(u["axe3"]["losses_act3_t8"]) for u in units)
    tot_losses_t8 = max(1, loss_a1 + loss_a2 + loss_a3)
    act3_loss_share_pct = 100.0 * loss_a3 / float(tot_losses_t8)

    turns_1_5 = max(1, sum(int(u["axe3"]["turns_t1_5_t8"]) for u in units))
    turns_2_5 = max(1, sum(int(u["axe3"].get("turns_t2_5_t8", 0)) for u in units))
    turns_6_8 = max(1, sum(int(u["axe3"]["turns_t6_8_t8"]) for u in units))
    loss_rate_1_5 = float(loss_a1 + loss_a2) / float(turns_1_5)
    loss_rate_6_8 = float(loss_a3) / float(turns_6_8)
    accel_ratio = loss_rate_6_8 / max(1e-6, loss_rate_1_5)
    eff_att_jump = (
        sum(int(u["axe3"]["eff_att_t6_8_t8"]) for u in units) / float(turns_6_8)
        - sum(int(u["axe3"]["eff_att_t1_5_t8"]) for u in units) / float(turns_1_5)
    )
    eff_att_jump_t2_5 = (
        sum(int(u["axe3"]["eff_att_t6_8_t8"]) for u in units) / float(turns_6_8)
        - sum(int(u["axe3"].get("eff_att_t2_5_t8", 0)) for u in units) / float(turns_2_5)
    )
    tokens_rem_act3_per_game = sum(int(u["axe3"]["tokens_rem_act3_t8"]) for u in units) / float(max(1, tot_games))
    stump_yield_pct = (
        100.0
        * sum(int(u["axe3"]["stumps_conv_t8"]) for u in units)
        / float(max(1, min(sum(int(u["axe3"]["stumps_before_t8"]) for u in units), sum(int(u["axe3"]["repousse_cap_t8"]) for u in units))))
    )

    reve_1 = sum(int(u["axe3"].get("reve_derive_1def", 0)) for u in units)
    reve_2 = sum(int(u["axe3"].get("reve_etouff_2def", 0)) for u in units)
    reve_fb = sum(int(u["axe3"].get("reve_derive_2def_fb", 0)) for u in units)
    reve_modes_tot = max(1, reve_1 + reve_2 + reve_fb)
    reve_derive_share_pct = 100.0 * (reve_1 + reve_fb) / float(reve_modes_tot)
    reve_etouff_share_pct = 100.0 * reve_2 / float(reve_modes_tot)
    reve_derive_fb_share_pct = 100.0 * reve_fb / float(reve_modes_tot)
    reve_auto_repousse_per_game = sum(int(u["axe3"].get("reve_auto_repousse_col1", 0)) for u in units) / float(max(1, tot_games))

    ma_tot = sum(int(u["axe3"].get("marche_arriere", 0)) for u in units)
    ma_parried_pct = 100.0 * sum(int(u["axe3"].get("ma_parried_trapped", 0)) for u in units) / float(max(1, ma_tot))
    ma_breach_pct = 100.0 * sum(int(u["axe3"].get("ma_breaches", 0)) for u in units) / float(max(1, ma_tot))
    ma_recul_pct = 100.0 * sum(int(u["axe3"].get("ma_reculs", 0)) for u in units) / float(max(1, ma_tot))
    ma_sur_place_pct = 100.0 * sum(int(u["axe3"].get("ma_sur_place", 0)) for u in units) / float(max(1, ma_tot))

    cnt_t6_all = max(1, sum(int(u["axe3"].get("cnt_t6_reached", 0)) for u in units))
    cnt_t7_all = max(1, sum(int(u["axe3"].get("cnt_t7_reached", 0)) for u in units))
    reve_cnt_t6_sum = sum(int(u["axe3"].get("reve_cnt_t6", 0)) for u in units)
    reve_cnt_t7_sum = sum(int(u["axe3"].get("reve_cnt_t7", 0)) for u in units)
    reve_mean_rank_end_t6 = sum(int(u["axe3"].get("reve_rank_t6", 0)) for u in units) / float(max(1, reve_cnt_t6_sum)) if reve_cnt_t6_sum > 0 else 6.0
    reve_mean_rank_end_t7 = sum(int(u["axe3"].get("reve_rank_t7", 0)) for u in units) / float(max(1, reve_cnt_t7_sum)) if reve_cnt_t7_sum > 0 else 6.0
    reve_mean_active_end_t6 = reve_cnt_t6_sum / float(cnt_t6_all)
    reve_mean_active_end_t7 = reve_cnt_t7_sum / float(cnt_t7_all)
    reve_rooted_end_t6_pg = sum(int(u["axe3"].get("reve_rooted_t6", 0)) for u in units) / float(cnt_t6_all)
    reve_rooted_end_t7_pg = sum(int(u["axe3"].get("reve_rooted_t7", 0)) for u in units) / float(cnt_t7_all)

    # Double horizon M9.2 & Distribution des fins B2
    tot_t8_end = sum(int(u["endings"]["t8"]) for u in units)
    tot_som_end = sum(int(u["endings"]["sommeil"]) for u in units)
    tot_ev_end = sum(int(u["endings"]["eveil"]) for u in units)
    t8_end_pct = 100.0 * tot_t8_end / float(max(1, tot_games))
    som_end_pct = 100.0 * tot_som_end / float(max(1, tot_games))
    ev_end_pct = 100.0 * tot_ev_end / float(max(1, tot_games))

    early_dh_cnt = sum(int(u["endings"]["all_early_dh_gain_cnt"]) for u in units)
    early_dh_mean_pts = (
        sum(float(u["endings"]["all_early_dh_gain_sum"]) for u in units) / float(max(1, early_dh_cnt))
    )
    som_dh_cnt = sum(int(u["endings"]["sommeil_dh_gain_cnt"]) for u in units)
    som_dh_mean_pts = sum(float(u["endings"]["sommeil_dh_gain_sum"]) for u in units) / float(max(1, som_dh_cnt))
    ev_dh_cnt = sum(int(u["endings"]["eveil_dh_gain_cnt"]) for u in units)
    ev_dh_mean_pts = sum(float(u["endings"]["eveil_dh_gain_sum"]) for u in units) / float(max(1, ev_dh_cnt))

    # Hiérarchie des 3 postures (B_Course vs B_Prepa vs B2)
    c_tot_n = sum(int(u["postures"]["course_n"]) for u in units)
    c_early_pct = 100.0 * sum(int(u["postures"]["course_early_cnt"]) for u in units) / float(max(1, c_tot_n))
    p_tot_n = sum(int(u["postures"]["prepa_n"]) for u in units)
    p_early_pct = 100.0 * sum(int(u["postures"]["prepa_early_cnt"]) for u in units) / float(max(1, p_tot_n))
    c_succ_cnt = sum(int(u["postures"]["course_success_cnt"]) for u in units)
    c_succ_pct = (
        100.0 * sum(float(u["postures"]["course_success_sum"]) for u in units) / float(max(1, c_succ_cnt))
        if c_succ_cnt > 0
        else 0.0
    )
    c_fail_cnt = sum(int(u["postures"]["course_failed_t8_cnt"]) for u in units)
    c_fail_pct = (
        100.0 * sum(float(u["postures"]["course_failed_t8_sum"]) for u in units) / float(max(1, c_fail_cnt))
        if c_fail_cnt > 0
        else 0.0
    )
    p_t8_vals = [float(u["postures"]["prepa_t8_mean"]) * 100.0 for u in units if u["postures"]["prepa_t8_mean"] is not None]
    p_t8_pct = (sum(p_t8_vals) / len(p_t8_vals)) if p_t8_vals else 0.0

    # Tableau T1–T4 dédié à l'instruction factuelle de V8.1 (§ 4.2.4 & § 6)
    strata_keys = ("A1_AVEC_I", "A1_SANS_I", "H_E_I", "AUTRES")
    t1_t4_table: dict[str, Any] = {}
    for sk in (*strata_keys, "GLOBAL"):
        sub_u = units if sk == "GLOBAL" else [u for u in units if u["stratum"] == sk]
        sub_g = sum(int(u["n_games"]) for u in sub_u)
        sub_cg = sum(int(u["postures"]["course_n"]) for u in sub_u)
        b2_by_t = [sum(int(u["endings"]["b2_closures_by_turn"][t]) for u in sub_u) for t in range(8)]
        b2_dh_by_t = [
            round(
                sum(float(u["endings"]["b2_dh_gain_sum_by_turn"][t]) for u in sub_u)
                / float(max(1, sum(int(u["endings"]["b2_dh_gain_cnt_by_turn"][t]) for u in sub_u))),
                2,
            )
            for t in range(8)
        ]
        c_by_t = [sum(int(u["postures"]["course_closures_by_turn"][t]) for u in sub_u) for t in range(8)]
        t1_t4_b2_pct = 100.0 * sum(b2_by_t[:4]) / float(max(1, sub_g))
        t1_t4_course_pct = 100.0 * sum(c_by_t[:4]) / float(max(1, sub_cg))
        t1_t4_table[sk] = {
            "n_assises": len(sub_u),
            "n_games_b2": sub_g,
            "b2_t1_t4_pct": round(t1_t4_b2_pct, 2),
            "course_t1_t4_pct": round(t1_t4_course_pct, 2),
            "b2_pct_by_turn_t1_t8": [round(100.0 * c / float(max(1, sub_g)), 2) for c in b2_by_t],
            "course_pct_by_turn_t1_t8": [round(100.0 * c / float(max(1, sub_cg)), 2) for c in c_by_t],
            "b2_dh_gain_pts_by_turn_t1_t7": b2_dh_by_t[:7],
        }

    # Moteurs natifs § 4.3
    u_i = [u for u in units if u["has_insectes"]]
    ins_born_tot = max(1, sum(int(u["axe3"]["ins_born"]) for u in u_i))
    ins_harc_pct = 100.0 * sum(int(u["axe3"]["ins_harc"]) for u in u_i) / float(ins_born_tot)
    ins_parade_pct = 100.0 * sum(int(u["axe3"]["ins_parade"]) for u in u_i) / float(ins_born_tot)
    t3a_empty_pct = (
        100.0 * sum(int(u["axe3"]["t3a_empty_turns"]) for u in u_i)
        / float(max(1, sum(int(u["axe3"]["t3a_nid_turns"]) for u in u_i)))
    )
    nids_rooted_pct = (
        100.0 * sum(int(u["axe3"]["nids_rooted"]) for u in u_i)
        / float(max(1, sum(int(u["axe3"]["nids_built"]) for u in u_i)))
    )

    u_h = [u for u in units if u["has_h"]]
    tambour_2nd_pct = (
        100.0 * sum(int(u["axe3"]["tambour_2nd_ok"]) for u in u_h)
        / float(max(1, sum(int(u["axe3"]["tambour_res"]) for u in u_h)))
    )
    tambour_act3_2nd_pct = (
        100.0 * sum(int(u["axe3"]["tambour_act3_2nd_ok"]) for u in u_h)
        / float(max(1, sum(int(u["axe3"]["tambour_act3_res"]) for u in u_h)))
    )
    chant_pm_pct = (
        100.0 * sum(int(u["axe3"]["chant_pm_ok"]) for u in u_h)
        / float(max(1, sum(int(u["axe3"]["chant_res"]) for u in u_h)))
    )

    u_e = [u for u in units if u["has_e"]]
    g_e = max(1, sum(int(u["n_games"]) for u in u_e))
    env_per_game = sum(int(u["axe3"]["envoutements"]) for u in u_e) / float(g_e)
    env_empty_pct = (
        100.0 * sum(int(u["axe3"]["env_empty"]) for u in u_e)
        / float(max(1, sum(int(u["axe3"]["env_attempts"]) for u in u_e)))
    )

    u_m = [u for u in units if u["has_m"]]
    g_m = max(1, sum(int(u["n_games"]) for u in u_m))
    duel_blocks_per_game = sum(int(u["axe3"]["duel_blocks"]) for u in u_m) / float(g_m)
    tot_mach_m = max(1, sum(2 * int(u["n_players"]) * int(u["n_games"]) for u in u_m))
    duel_ge3_pct = 100.0 * sum(int(u["axe3"]["mach_blocked_ge3"]) for u in u_m) / float(tot_mach_m)

    u_r = [u for u in units if u["has_r"]]
    g_r = max(1, sum(int(u["n_games"]) for u in u_r))
    croc_bites_per_game = sum(int(u["axe3"]["croc_bites"]) for u in u_r) / float(g_r)
    croc_ally_pct = (
        100.0 * sum(int(u["axe3"]["croc_acc_ally"]) for u in u_r)
        / float(max(1, sum(int(u["axe3"]["croc_acc_poses"]) for u in u_r)))
    )

    u_o = [u for u in units if u["has_o"]]
    g_o = max(1, sum(int(u["n_games"]) for u in u_o))
    ralliement_per_game = sum(int(u["axe2"]["ralliement_ally"]) for u in u_o) / float(g_o)

    # 3 Sondes rapides § 5 (CRN apparié)
    pr_duel_pairs = [
        (float(u["probes"]["duel_entry_only_mean"]) * 100.0, float(u["b2_pr_mean"]) * 100.0)
        for u in units
        if u["probes"]["duel_entry_only_mean"] is not None
    ]
    pr_croc_pairs = [
        (float(u["probes"]["croc_2def_mean"]) * 100.0, float(u["b2_pr_mean"]) * 100.0)
        for u in units
        if u["probes"]["croc_2def_mean"] is not None
    ]
    pr_norall_pairs = [
        (float(u["b2_pr_mean"]) * 100.0, float(u["probes"]["no_ralliement_mean"]) * 100.0)
        for u in units
        if u["probes"]["no_ralliement_mean"] is not None
    ]
    probes_summary = {
        "A_Duel_EntreeSeule_minus_V8": _pairs_delta_ci95(pr_duel_pairs) if pr_duel_pairs else None,
        "A_Croc_2Def_minus_V8": _pairs_delta_ci95(pr_croc_pairs) if pr_croc_pairs else None,
        "V8_minus_A_Sans_Ralliement": _pairs_delta_ci95(pr_norall_pairs) if pr_norall_pairs else None,
    }

    # Dossier d'Ingénierie Pré-Chantier Tuiles (6 icônes + 30 slots)
    u_a_pos = [u for u in units if int(u["nb_animaux"]) >= 1]
    g_a_pos = max(1, sum(int(u["n_games"]) for u in u_a_pos))
    icons_dossier: list[dict[str, Any]] = []
    for ic_i, ic_name in enumerate(GUARDIAN_ICONS_ORDER):
        lit_c = sum(int(u["pre_chantier_tuiles"]["icon_lit"][ic_i]) for u in u_a_pos)
        tilt_c = sum(int(u["pre_chantier_tuiles"]["icon_tilt"][ic_i]) for u in u_a_pos)
        root_c = sum(int(u["pre_chantier_tuiles"]["icon_root"][ic_i]) for u in u_a_pos)
        icons_dossier.append(
            {
                "icon_code": ic_i + 1,
                "icon_name": ic_name,
                "lit_per_game": round(lit_c / float(g_a_pos), 3),
                "tilts_per_game": round(tilt_c / float(g_a_pos), 3),
                "rooted_per_game": round(root_c / float(g_a_pos), 3),
                "root_given_tilt_pct": round(100.0 * root_c / float(max(1, tilt_c)), 1),
            }
        )

    slots_agg: dict[str, list[int]] = {tid: [0, 0, 0, 0] for tid in CANONICAL_30_TILES}
    for u in units:
        for tid, st_arr in u["pre_chantier_tuiles"]["slot_stats"].items():
            if tid in slots_agg:
                for k_i in range(4):
                    slots_agg[tid][k_i] += int(st_arr[k_i])

    slots_dossier: list[dict[str, Any]] = []
    for tid in CANONICAL_30_TILES:
        pres_c, built_c, root_c, dis_c = slots_agg[tid]
        fam, gov, _ = SYNERGY_META[tid]
        motif = TILE_REPOUSSE_SPEC[tid][0]
        ic_allowed = [GUARDIAN_ICONS_ORDER[c - 1] for c in GARDIEN_ALLOWED_ICONS.get(tid, ())]
        slots_dossier.append(
            {
                "slot_id": tid,
                "edge": _SLOT_EDGE_PAIR.get(tid, ""),
                "famille": fam,
                "gouverneur": gov,
                "icons": ic_allowed,
                "repousse_motif": motif,
                "repousse_cap": _repousse_cap_of_motif(motif),
                "present_games": pres_c,
                "build_rate_pct": round(100.0 * built_c / float(max(1, pres_c)), 1),
                "root_rate_pct": round(100.0 * root_c / float(max(1, pres_c)), 1),
                "root_given_built_pct": round(100.0 * root_c / float(max(1, built_c)), 1),
                "patron_dismantle_given_built_pct": round(100.0 * dis_c / float(max(1, built_c)), 1),
            }
        )

    act3_share_units = [
        100.0
        * float(u["axe3"]["losses_act3_t8"])
        / float(
            max(
                1,
                int(u["axe3"]["losses_act1_t8"])
                + int(u["axe3"]["losses_act2_t8"])
                + int(u["axe3"]["losses_act3_t8"]),
            )
        )
        for u in units
        if (
            int(u["axe3"]["losses_act1_t8"])
            + int(u["axe3"]["losses_act2_t8"])
            + int(u["axe3"]["losses_act3_t8"])
        )
        > 0
    ]
    act3_share_ci = _seq_ci95(act3_share_units)
    early_dh_units = [
        float(u["endings"]["all_early_dh_gain_sum"])
        / float(max(1, int(u["endings"]["all_early_dh_gain_cnt"])))
        for u in units
        if int(u["endings"]["all_early_dh_gain_cnt"]) > 0
    ]
    early_dh_ci = _seq_ci95(early_dh_units)
    amp_se = max(
        (
            0.5 * (float(by_n_summary[k]["ci95"][1]) - float(by_n_summary[k]["ci95"][0]))
            for k in by_n_summary
        ),
        default=0.0,
    )

    # Évaluation formelle des critères directeurs V8 (`V8.1-Blanc` vs `V8.0-Blanc`) avec IC95
    if is_v81:
        b2_t1_t4_pct = float(t1_t4_table["GLOBAL"]["b2_t1_t4_pct"])
        course_t1_t4_pct = float(t1_t4_table["GLOBAL"]["course_t1_t4_pct"])
        criteria = [
            {
                "id": "C1_1_GESTES_PARTIE",
                "axe": "AXE_1",
                "label": "Gestes physiques par partie <= 480 (V8.1-Blanc)",
                **_eval_v8_criterion(ops_game_ci["mean"], ops_game_ci["ci95_low"], ops_game_ci["ci95_high"], high=480.0),
                "reduction_vs_v74_pct": round((ops_game_ci["mean"] - V74_BASELINE_GESTURES_PER_GAME) / V74_BASELINE_GESTURES_PER_GAME * 100.0, 1),
            },
            {
                "id": "C1_2_GESTES_TOUR",
                "axe": "AXE_1",
                "label": "Gestes physiques par tour de table <= 62",
                **_eval_v8_criterion(ops_turn_ci["mean"], ops_turn_ci["ci95_low"], ops_turn_ci["ci95_high"], high=62.0),
            },
            {
                "id": "C1_3_INTERRUPTS_ETAPE5",
                "axe": "AXE_1",
                "label": "Zéro interruption de choix en Étape 5 (0 Défenseur couché)",
                **_eval_v8_criterion(float(step5_interrupts), float(step5_interrupts), float(step5_interrupts), high=0.0),
            },
            {
                "id": "C1_4_PURETE_M11_1",
                "axe": "AXE_1",
                "label": "Zéro défaut d'invariant physique M11.1 & mem_debt == 0",
                **_eval_v8_criterion(float(tot_m11_1), float(tot_m11_1), float(tot_m11_1), high=0.0),
            },
            {
                "id": "C1_5_ZERO_FRAPPE_BLANC",
                "axe": "AXE_1",
                "label": "Zéro Frappe à blanc (blank_strikes_pct == 0.0 %)",
                **_eval_v8_criterion(round(blank_pct, 4), round(blank_pct, 4), round(blank_pct, 4), high=0.0),
            },
            {
                "id": "C1_6_ZERO_SOMMEIL_BLANC",
                "axe": "AXE_1",
                "label": "0.0 % de Sommeil du Patron sur le Cœur V8.1 à blanc",
                **_eval_v8_criterion(round(som_end_pct, 4), round(som_end_pct, 4), round(som_end_pct, 4), high=0.0),
            },
            {
                "id": "C2_1_SURVIE_B2",
                "axe": "AXE_2",
                "label": "Survie moyenne B2 à blanc dans [45.0 %, 55.0 %] (cible 50 %)",
                **_eval_v8_criterion(surv_ci["mean"], surv_ci["ci95_low"], surv_ci["ci95_high"], low=45.0, high=55.0),
            },
            {
                "id": "C2_2_CVAR20",
                "axe": "AXE_2",
                "label": "Plancher des 20 % pires parties CVaR 20 % dans [25.0 %, 40.0 %]",
                **_eval_v8_criterion(cvar20_pct, cvar20_lo_pct, cvar20_hi_pct, low=25.0, high=40.0),
            },
            {
                "id": "C2_3_EFFONDREMENT_ZERO",
                "axe": "AXE_2",
                "label": "Effondrement total (0 arbre debout) <= 6.0 %",
                **_eval_v8_criterion(collapse_0_pct, collapse_0_pct, collapse_0_pct, high=6.0),
            },
            {
                "id": "C2_4_CHIRALITE",
                "axe": "AXE_2",
                "label": "Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt",
                **_eval_v8_criterion(chiral_ci["mean"], chiral_ci["ci95_low"], chiral_ci["ci95_high"], high=1.5),
                "max_pair_gap_pts": round(chiral_max_pts, 2),
            },
            {
                "id": "C2_5_AMPLITUDE_N",
                "axe": "AXE_2",
                "label": "Amplitude entre tailles 3J..6J (M10.1) <= 5.0 pts",
                **_eval_v8_criterion(amp_n_pts, max(0.0, amp_n_pts - amp_se), amp_n_pts + amp_se, high=5.0),
            },
            {
                "id": "C2_6_ECART_PEUPLES_M4_1",
                "axe": "AXE_2",
                "label": "Écart causal max - min des 6 Peuples (M4.1) <= 4.5 pts",
                **_eval_v8_criterion(shapley_spread_pts, shapley_spread_pts, shapley_spread_pts, high=4.5),
            },
            {
                "id": "C2_7_COMPETENCE_B2_B1",
                "axe": "AXE_2",
                "label": "Gain de coopération B2 - B1 >= +12.0 pts",
                **_eval_v8_criterion(b2_minus_b1["mean"], b2_minus_b1["ci95_low"], b2_minus_b1["ci95_high"], low=12.0),
            },
            {
                "id": "C2_8_ALPHA_B3_B2",
                "axe": "AXE_2",
                "label": "Avantage du planificateur B3 - B2 <= +2.50 pts",
                **_eval_v8_criterion(b3_minus_b2["mean"], b3_minus_b2["ci95_low"], b3_minus_b2["ci95_high"], high=2.50),
            },
            {
                "id": "C3_1_TOUR8_ARRIVEE",
                "axe": "AXE_3",
                "label": "Parties arrivant au Tour 8 dans [80.0 %, 95.0 %]",
                **_eval_v8_criterion(t8_end_pct, t8_end_pct, t8_end_pct, low=80.0, high=95.0),
            },
            {
                "id": "C3_2_ECLAIRS_T1_T4_B2",
                "axe": "AXE_3",
                "label": "Victoires éclairs T1–T4 sous B2 <= 1.0 %",
                **_eval_v8_criterion(b2_t1_t4_pct, b2_t1_t4_pct, b2_t1_t4_pct, high=1.0),
            },
            {
                "id": "C3_3_ECLAIRS_T1_T4_COURSE",
                "axe": "AXE_3",
                "label": "Victoires éclairs T1–T4 sous B_Course <= 5.0 %",
                **_eval_v8_criterion(course_t1_t4_pct, course_t1_t4_pct, course_t1_t4_pct, high=5.0),
            },
            {
                "id": "C3_4_MACHINES_P4_T5",
                "axe": "AXE_3",
                "label": "Machines survivantes en p >= 4 fin Tour 5 >= 50.0 %",
                **_eval_v8_criterion(mach_p_ge_4_t5_pct, mach_p_ge_4_t5_pct, mach_p_ge_4_t5_pct, low=50.0),
            },
            {
                "id": "C3_5_PERTES_ACTE3",
                "axe": "AXE_3",
                "label": "Part des pertes à l'Acte 3 (T6–T8) >= 50.0 %",
                **_eval_v8_criterion(act3_loss_share_pct, act3_share_ci["ci95_low"], act3_share_ci["ci95_high"], low=50.0),
            },
            {
                "id": "C3_6_SAUT_ATTAQUES_T6",
                "axe": "AXE_3",
                "label": "Saut d'attaques effectives (T2–5 -> T6–8) >= +0.70 frappe/tour",
                **_eval_v8_criterion(eff_att_jump_t2_5, eff_att_jump_t2_5, eff_att_jump_t2_5, low=0.70),
            },
            {
                "id": "C3_7_PARADOXE_EVEIL",
                "axe": "AXE_3",
                "label": "Gain Double Horizon Éveil E[Clôture - T8] >= +3.5 pts",
                **_eval_v8_criterion(ev_dh_mean_pts, early_dh_ci["ci95_low"], early_dh_ci["ci95_high"], low=3.5),
            },
            {
                "id": "C3_8_RENDEMENT_SOUCHES_M7_2",
                "axe": "AXE_3",
                "label": "Rendement final des Souches M7.2 >= 55.0 %",
                **_eval_v8_criterion(stump_yield_pct, stump_yield_pct, stump_yield_pct, low=55.0),
            },
        ]
    else:
        criteria = [
            {
                "id": "C1_1_GESTES_PARTIE",
                "axe": "AXE_1",
                "label": "Gestes physiques par partie <= 440 (vs 669 V7.4)",
                **_eval_v8_criterion(ops_game_ci["mean"], ops_game_ci["ci95_low"], ops_game_ci["ci95_high"], high=440.0),
                "reduction_vs_v74_pct": round((ops_game_ci["mean"] - V74_BASELINE_GESTURES_PER_GAME) / V74_BASELINE_GESTURES_PER_GAME * 100.0, 1),
            },
            {
                "id": "C1_2_GESTES_TOUR",
                "axe": "AXE_1",
                "label": "Gestes physiques par tour de table <= 55",
                **_eval_v8_criterion(ops_turn_ci["mean"], ops_turn_ci["ci95_low"], ops_turn_ci["ci95_high"], high=55.0),
            },
            {
                "id": "C1_3_FIDDLINESS",
                "axe": "AXE_1",
                "label": "Ratio gestes / décision réelle <= 2.10 (vs 2.80 V7.4)",
                **_eval_v8_criterion(fidd_ci["mean"], fidd_ci["ci95_low"], fidd_ci["ci95_high"], high=2.10),
            },
            {
                "id": "C1_4_PURETE_M11_1",
                "axe": "AXE_1",
                "label": "Zéro défaut d'invariant physique M11.1 & mem_debt == 0",
                **_eval_v8_criterion(float(tot_m11_1), float(tot_m11_1), float(tot_m11_1), high=0.0),
            },
            {
                "id": "C2_1_SURVIE_B2",
                "axe": "AXE_2",
                "label": "Survie moyenne de la forêt B2 in [70.0 %, 76.0 %]",
                **_eval_v8_criterion(surv_ci["mean"], surv_ci["ci95_low"], surv_ci["ci95_high"], low=70.0, high=76.0),
            },
            {
                "id": "C2_2_CVAR20",
                "axe": "AXE_2",
                "label": "Plancher des pires parties CVaR 20 % >= 55.0 %",
                **_eval_v8_criterion(cvar20_pct, cvar20_lo_pct, cvar20_hi_pct, low=55.0),
            },
            {
                "id": "C2_3_CHIRALITE",
                "axe": "AXE_2",
                "label": "Écart moyen de chiralité |Direct - Miroir| <= 1.5 pt",
                **_eval_v8_criterion(chiral_ci["mean"], chiral_ci["ci95_low"], chiral_ci["ci95_high"], high=1.5),
                "max_pair_gap_pts": round(chiral_max_pts, 2),
            },
            {
                "id": "C2_4_AMPLITUDE_N",
                "axe": "AXE_2",
                "label": "Amplitude entre tailles 3J..6J (M10.1) <= 4.0 pts",
                **_eval_v8_criterion(amp_n_pts, max(0.0, amp_n_pts - amp_se), amp_n_pts + amp_se, high=4.0),
            },
            {
                "id": "C2_5_ALPHA_B3_B2",
                "axe": "AXE_2",
                "label": "Avantage du planificateur B3 - B2 <= +2.50 pts",
                **_eval_v8_criterion(b3_minus_b2["mean"], b3_minus_b2["ci95_low"], b3_minus_b2["ci95_high"], high=2.50),
            },
            {
                "id": "C3_1_PERTES_ACTE3",
                "axe": "AXE_3",
                "label": "Concentration des pertes à l'Acte 3 (T6–T8) >= 50.0 %",
                **_eval_v8_criterion(act3_loss_share_pct, act3_share_ci["ci95_low"], act3_share_ci["ci95_high"], low=50.0),
            },
            {
                "id": "C3_2_PARADOXE_M9_2",
                "axe": "AXE_3",
                "label": "Gain Double Horizon E[Score_clôture - Score_T8] >= +2.5 pts",
                **_eval_v8_criterion(early_dh_mean_pts, early_dh_ci["ci95_low"], early_dh_ci["ci95_high"], low=2.5),
            },
        ]

    v81_diag_block = {
        "collapse_0_trees_pct": round(collapse_0_pct, 2),
        "step5_interrupts": step5_interrupts,
        "b2_minus_b1_pts": {k: round(float(v), 2) for k, v in b2_minus_b1.items() if isinstance(v, (int, float))},
        "mach_at_or_1_from_dr_end_t5_pct": round(mach_dr_depth_t5_pct, 1),
        "act3_eff_att_jump_t2_5_to_t6_8": round(eff_att_jump_t2_5, 2),
        "reve_modes": {
            "derive_share_pct": round(reve_derive_share_pct, 1),
            "etouffement_share_pct": round(reve_etouff_share_pct, 1),
            "derive_2def_fallback_share_pct": round(reve_derive_fb_share_pct, 1),
            "auto_repousse_col1_per_game": round(reve_auto_repousse_per_game, 3),
        },
        "marche_arriere": {
            "total": ma_tot,
            "per_game_with_e": round(ma_tot / float(g_e), 2) if u_e else 0.0,
            "parried_or_trapped_pct": round(ma_parried_pct, 1),
            "breaches_pct": round(ma_breach_pct, 1),
            "reculs_effectifs_pct": round(ma_recul_pct, 1),
            "sur_place_pct": round(ma_sur_place_pct, 1),
        },
        "reve_rank_clock_t6_t7": {
            "mean_rank_end_t6": round(reve_mean_rank_end_t6, 2),
            "mean_active_end_t6": round(reve_mean_active_end_t6, 2),
            "rooted_per_game_end_t6": round(reve_rooted_end_t6_pg, 2),
            "mean_rank_end_t7": round(reve_mean_rank_end_t7, 2),
            "mean_active_end_t7": round(reve_mean_active_end_t7, 2),
            "rooted_per_game_end_t7": round(reve_rooted_end_t7_pg, 2),
        },
        "sabotage_icon_lit_per_game": (
            icons_dossier[0]["lit_per_game"] if icons_dossier else 0.0
        ),
    }

    return {
        "schema": "referentiel_v81_summary_1.0" if is_v81 else "referentiel_v80_summary_1.0",
        "rules_preset": "V8_1" if is_v81 else "V8_0",
        "n_assises": n_assises,
        "total_base_games": tot_games,
        "criteria": criteria,
        "v81_diagnostics": v81_diag_block,
        "axe1_lightness_ockham": {
            "gestures_per_game": {k: round(float(v), 2) for k, v in ops_game_ci.items() if isinstance(v, (int, float))},
            "gestures_per_turn": {k: round(float(v), 2) for k, v in ops_turn_ci.items() if isinstance(v, (int, float))},
            "fiddliness_ratio": {k: round(float(v), 3) for k, v in fidd_ci.items() if isinstance(v, (int, float))},
            "insect_ops_per_game_with_I": {k: round(float(v), 2) for k, v in ins_ops_ci.items() if isinstance(v, (int, float))},
            "reduction_vs_v74_pct": round((ops_game_ci["mean"] - V74_BASELINE_GESTURES_PER_GAME) / V74_BASELINE_GESTURES_PER_GAME * 100.0, 1),
            "m11_1_total_violations": tot_m11_1,
            "step5_interrupts": step5_interrupts,
            "blank_strikes_pct": round(blank_pct, 2),
            "column_markers_p99": round(p99_col_markers, 2),
            "core_dilemmas": {
                "oiseau_mixed_march_pct": round(o_mix_march_pct, 1),
                "vigie_moved_pct": round(vig_moved_pct, 1),
                "vigie_off_o_pct": round(vig_off_o_pct, 1),
                "accalmie_act2_trap_pct": round(acc_trap_pct, 1),
                "accalmie_act2_root_pct": round(acc_root_pct, 1),
                "eclosion_on_nid_pct": round(ecl_nid_pct, 1),
                "inhalation_col1_inhale_pct": round(inh_yes_pct, 1),
                "inhalation_col1_act2_hold_pct": round(inh_act2_kept_pct, 1),
            },
        },
        "axe2_balance_chirality_peuples": {
            "survival_b2_edited": {k: round(float(v), 2) for k, v in surv_ci.items() if isinstance(v, (int, float))},
            "survival_b2_continued_t8": {k: round(float(v), 2) for k, v in surv_t8_ci.items() if isinstance(v, (int, float))},
            "cvar20_pct": round(cvar20_pct, 2),
            "cvar20_ci95": [round(cvar20_lo_pct, 2), round(cvar20_hi_pct, 2)],
            "collapse_0_trees_pct": round(collapse_0_pct, 2),
            "dispersion_brut_pts": round(disp_brut_pts, 2),
            "dispersion_eb_pts": round(disp_eb_pts, 2),
            "chiral_pairs_count": len(chiral_abs_diffs),
            "chiral_mean_abs_gap_pts": round(float(chiral_ci["mean"]), 2),
            "chiral_max_abs_gap_pts": round(chiral_max_pts, 2),
            "top_chiral_pairs": chiral_pairs_detail[:8],
            "by_player_count": by_n_summary,
            "amplitude_3j_6j_pts": round(amp_n_pts, 2),
            "b0_mean_pct": round(sum(a for a, _ in b0_pairs) / max(1, len(b0_pairs)), 2) if b0_pairs else None,
            "b1_mean_pct": round(sum(a for a, _ in b1_pairs) / max(1, len(b1_pairs)), 2) if b1_pairs else None,
            "b2_minus_b1_pts": {k: round(float(v), 2) for k, v in b2_minus_b1.items() if isinstance(v, (int, float))},
            "b3_minus_b2_pts": {k: round(float(v), 2) for k, v in b3_minus_b2.items() if isinstance(v, (int, float))},
            "b2_open_minus_b2_pts": {k: round(float(v), 2) for k, v in open_minus_b2.items() if isinstance(v, (int, float))},
            "m1_1_secret_value_pts": {k: round(float(v), 2) for k, v in m1_1_secret.items() if isinstance(v, (int, float))},
            "m2_1_solidarity_pts": {k: round(float(v), 2) for k, v in m2_1_solidarity.items() if isinstance(v, (int, float))},
            "m2_2_cross_constructions_pct": round(cross_constr_pct, 1),
            "def1_local_share_pct": round(def1_local_pct, 1),
            "shapley_m4_1_pts": {p: round(v, 2) for p, v in shapley_pooled.items()},
            "shapley_spread_pts": round(shapley_spread_pts, 2),
            "own_ray_vs_table_gaps": own_ray_gaps,
            "witness_4j_h_plus_i": {
                "n_assises": len(u_4j_hi),
                "mean_pct": round(mean_4j_hi, 2) if mean_4j_hi is not None else None,
                "gap_vs_4j_sans_i_pts": round(mean_4j_hi - mean_4j_noi, 2) if (mean_4j_hi is not None and mean_4j_noi is not None) else None,
                "sommeil_pct": round(sommeil_4j_hi_pct, 1),
            },
            "overflows_chirality": {
                "horaire_col2": sum(int(u["axe2"]["deb_horaire"]) for u in units),
                "antihoraire_col5": sum(int(u["axe2"]["deb_antihoraire"]) for u in units),
                "rabattements": sum(int(u["axe2"]["rabattements"]) for u in units),
            },
        },
        "axe3_acts_double_horizon_motors": {
            "machines_p_ge_4_end_t5_pct": round(mach_p_ge_4_t5_pct, 1),
            "machines_at_or_1_from_dr_end_t5_pct": round(mach_dr_depth_t5_pct, 1),
            "act3_loss_share_pct": round(act3_loss_share_pct, 1),
            "act3_vs_act12_loss_accel_ratio": round(accel_ratio, 2),
            "act3_effective_attacks_jump_per_turn": round(eff_att_jump, 2),
            "act3_eff_att_jump_t2_5_per_turn": round(eff_att_jump_t2_5, 2),
            "act3_tokens_removed_per_game": round(tokens_rem_act3_per_game, 2),
            "m7_2_stump_yield_pct": round(stump_yield_pct, 1),
            "endings_b2_pct": {
                "tour_8": round(t8_end_pct, 1),
                "sommeil": round(som_end_pct, 1),
                "eveil": round(ev_end_pct, 1),
            },
            "double_horizon_m9_2_pts": {
                "all_early_mean_pts": round(early_dh_mean_pts, 2),
                "sommeil_mean_pts": round(som_dh_mean_pts, 2),
                "eveil_mean_pts": round(ev_dh_mean_pts, 2),
            },
            "postures_hierarchy": {
                "b_course_early_pct": round(c_early_pct, 1),
                "b2_early_pct": round(100.0 - t8_end_pct, 1),
                "b_prepa_early_pct": round(p_early_pct, 1),
                "b_course_success_pct": round(c_succ_pct, 2),
                "b_prepa_t8_pct": round(p_t8_pct, 2),
                "b_course_failed_t8_pct": round(c_fail_pct, 2),
            },
            "v81_early_victories_t1_t4_table": t1_t4_table,
            "native_motors": {
                "I_harcelement_share_pct": round(ins_harc_pct, 1),
                "I_parade_share_pct": round(ins_parade_pct, 1),
                "I_reserve_empty_t3a_pct": round(t3a_empty_pct, 1),
                "I_nids_rooted_pct": round(nids_rooted_pct, 1),
                "H_tambour_2nd_useful_pct": round(tambour_2nd_pct, 1),
                "H_tambour_act3_2nd_useful_pct": round(tambour_act3_2nd_pct, 1),
                "H_chant_passe_muraille_useful_pct": round(chant_pm_pct, 1),
                "E_envoutements_per_game": round(env_per_game, 2),
                "E_reserve_empty_pct": round(env_empty_pct, 1),
                "M_duel_blocks_per_game": round(duel_blocks_per_game, 2),
                "M_machines_blocked_ge3_pct": round(duel_ge3_pct, 2),
                "R_croc_bites_per_game": round(croc_bites_per_game, 2),
                "R_croc_ally_accalmie_pct": round(croc_ally_pct, 1),
                "O_ralliement_ally_def1_per_game": round(ralliement_per_game, 2),
            },
        },
        "probes_section5": probes_summary,
        "pre_chantier_tuiles_dossier": {
            "icons_spectrum": icons_dossier,
            "slots_30_baseline": slots_dossier,
        },
    }


def compact_referentiel_v80_for_executive_digest(summary: dict[str, Any]) -> dict[str, Any]:
    """Compaction exécutive `< 35 Ko` du bilan Référentiel V8 (`V8.0` / `V8.1`) pour Studio & Gemini web."""
    if not summary:
        return {}
    return {
        "schema": summary.get("schema"),
        "rules_preset": summary.get("rules_preset", "V8_0"),
        "n_assises": summary.get("n_assises"),
        "total_base_games": summary.get("total_base_games"),
        "criteria": summary.get("criteria"),
        "v81_diagnostics": summary.get("v81_diagnostics"),
        "axe1": summary.get("axe1_lightness_ockham"),
        "axe2": {
            k: v
            for k, v in (summary.get("axe2_balance_chirality_peuples") or {}).items()
            if k != "top_chiral_pairs"
        },
        "axe3": summary.get("axe3_acts_double_horizon_motors"),
        "probes": summary.get("probes_section5"),
        "icons_spectrum": (summary.get("pre_chantier_tuiles_dossier") or {}).get("icons_spectrum"),
        "slots_30_compact": [
            {
                "id": s["slot_id"],
                "e": s["edge"],
                "m": s["repousse_motif"],
                "b_pct": s["build_rate_pct"],
                "r_pct": s["root_rate_pct"],
                "pat_pct": s["patron_dismantle_given_built_pct"],
            }
            for s in ((summary.get("pre_chantier_tuiles_dossier") or {}).get("slots_30_baseline") or [])
        ],
    }


def render_referentiel_v80_markdown_sections(summary: dict[str, Any]) -> list[str]:
    """Génère le rapport Markdown complet du Référentiel V8 (`V8.1-Blanc` / `V8.0-Blanc`)."""
    if not summary:
        return []
    lines: list[str] = []
    is_v81 = str(summary.get("rules_preset") or "V8_0") == "V8_1"
    a1 = summary["axe1_lightness_ockham"]
    a2 = summary["axe2_balance_chirality_peuples"]
    a3 = summary["axe3_acts_double_horizon_motors"]
    v81d = summary.get("v81_diagnostics") or {}
    pct_d = summary["pre_chantier_tuiles_dossier"]

    if is_v81:
        lines.append("## Référentiel d'Évaluation V8.1 (`V8.1-Blanc` — Cible 50 % Double Horizon T8)")
    else:
        lines.append("## Référentiel d'Évaluation V8.0 (`V8-C6-Blanc` — Double Horizon T8)")
    lines.append("")
    lines.append(
        f"- **Couverture** : `{summary['n_assises']}` assises orientées · `{summary['total_base_games']}` parties de base B2 en Double Horizon T8."
    )
    lines.append("")
    lines.append(
        "### 1. Synthèse des Critères Directeurs V8.1 (avec IC95)"
        if is_v81
        else "### 1. Synthèse des Critères Directeurs V8 (avec IC95)"
    )
    lines.append("")
    lines.append("| ID | Axe | Critère | Observé | IC 95 % | Statut |")
    lines.append("| :--- | :---: | :--- | :---: | :---: | :---: |")
    for c in summary.get("criteria", ()):
        ci_s = f"[{c['ci95_low']:.2f} ; {c['ci95_high']:.2f}]"
        lines.append(
            f"| `{c['id']}` | `{c['axe']}` | {c['label']} | **{c['value']:.2f}** | `{ci_s}` | **{c['status']}** |"
        )
    lines.append("")

    lines.append("### 2. Axe 1 — Légèreté Physique (`M11.2`), Pureté (`M11.1`) & Dilemmes du Cœur")
    lines.append("")
    g_game = a1["gestures_per_game"]
    g_turn = a1["gestures_per_turn"]
    fidd = a1["fiddliness_ratio"]
    cd = a1["core_dilemmas"]
    lines.append(
        f"- **Gestes/partie** : **{g_game['mean']:.1f}** (`[{g_game['ci95_low']:.1f} ; {g_game['ci95_high']:.1f}]`, soit **{a1['reduction_vs_v74_pct']:+.1f} %** vs V7.4 `669`)."
    )
    lines.append(
        f"- **Gestes/tour** : **{g_turn['mean']:.1f}** · **Gestes/décision** : **{fidd['mean']:.2f}** · **Interruptions Étape 5** : **{a1.get('step5_interrupts', 0)}** · **Violations M11.1** : **{a1['m11_1_total_violations']}** · **Frappes à blanc** : `{a1['blank_strikes_pct']:.1f} %`."
    )
    lines.append(
        f"- **Dilemmes natifs** : Oiseau Marche `{cd['oiseau_mixed_march_pct']:.1f} %` · Vigie hors O `{cd['vigie_off_o_pct']:.1f} %` · Accalmie Acte 2 Piège `{cd['accalmie_act2_trap_pct']:.1f} %` vs Enraciner `{cd['accalmie_act2_root_pct']:.1f} %` · Éclosion sur Nid `{cd['eclosion_on_nid_pct']:.1f} %` · Maintien Rêve col. 1 Acte 2 `{cd['inhalation_col1_act2_hold_pct']:.1f} %`."
    )
    if is_v81 and v81d:
        rm = v81d.get("reve_modes") or {}
        ma = v81d.get("marche_arriere") or {}
        lines.append(
            f"- **Modes des Rêves (2 places)** : Mode Dérive **`{rm.get('derive_share_pct', 0.0):.1f} %`** (dont fallback 2 pions `{rm.get('derive_2def_fallback_share_pct', 0.0):.1f} %`) vs Mode Étouffement **`{rm.get('etouffement_share_pct', 0.0):.1f} %`** · Auto-Repousse col. 1 `{rm.get('auto_repousse_col1_per_game', 0.0):.2f}/partie`."
        )
        lines.append(
            f"- **Marche arrière (`E`)** : `{ma.get('per_game_with_e', 0.0):.2f}` Envoûtements/partie avec `E` (`{ma.get('total', 0)}` total) · Parés/Piégés `{ma.get('parried_or_trapped_pct', 0.0):.1f} %` · Percées arrière `{ma.get('breaches_pct', 0.0):.1f} %` · Reculs effectifs `{ma.get('reculs_effectifs_pct', 0.0):.1f} %` · Sur place `{ma.get('sur_place_pct', 0.0):.1f} %`."
        )
    lines.append("")

    lines.append("### 3. Axe 2 — Équilibre sur les 394 Assises Orientées, Chiralité & Shapley des 6 Peuples")
    lines.append("")
    sv = a2["survival_b2_edited"]
    b2b1 = a2.get("b2_minus_b1_pts") or {}
    lines.append(
        f"- **Survie B2 (éditée)** : **{sv['mean']:.2f} %** (`[{sv['ci95_low']:.2f} ; {sv['ci95_high']:.2f}]`) · **CVaR 20 %** : **{a2['cvar20_pct']:.2f} %** · **Effondrement 0 arbre** : **{a2.get('collapse_0_trees_pct', 0.0):.2f} %** · **Dispersion brute** : `{a2['dispersion_brut_pts']:.2f} pts` (`{a2['dispersion_eb_pts']:.2f} pts` EB)."
    )
    if b2b1:
        lines.append(
            f"- **Échelle de compétence** : `B0 = {a2.get('b0_mean_pct')}` % · `B1 = {a2.get('b1_mean_pct')}` % · **`B2 − B1 = {b2b1.get('mean', 0.0):+.2f} pts`** (`[{b2b1.get('ci95_low', 0.0):.2f} ; {b2b1.get('ci95_high', 0.0):.2f}]`) · **`B3 − B2 = {a2['b3_minus_b2_pts'].get('mean', 0.0):+.2f} pts`**."
        )
    lines.append(
        f"- **Chiralité (`{a2['chiral_pairs_count']}` paires Direct/Miroir)** : écart moyen **{a2['chiral_mean_abs_gap_pts']:.2f} pt** (max `{a2['chiral_max_abs_gap_pts']:.2f} pts`) · Débordements `col. 2 ↻` = `{a2['overflows_chirality']['horaire_col2']}` vs `col. 5 ↺` = `{a2['overflows_chirality']['antihoraire_col5']}`."
    )
    lines.append(
        f"- **Shapley M4.1 à blanc (écart `{a2['shapley_spread_pts']:.2f} pts`)** : "
        + " · ".join(f"`{p}`: **{v:+.2f} pt**" for p, v in a2["shapley_m4_1_pts"].items())
    )
    lines.append("")

    lines.append("### 4. Axe 3 — Escalade Acte 3, Double Horizon T8 & Dynamique T1–T7")
    lines.append("")
    dh = a3["double_horizon_m9_2_pts"]
    eb = a3["endings_b2_pct"]
    ph = a3["postures_hierarchy"]
    lines.append(
        f"- **Acte 3** : `{a3['machines_p_ge_4_end_t5_pct']:.1f} %` machines `p >= 4` fin T5 (`{a3.get('machines_at_or_1_from_dr_end_t5_pct', 0.0):.1f} %` sur/à 1 du Dernier Rempart) · **{a3['act3_loss_share_pct']:.1f} %** des pertes en T6–T8 (`x{a3['act3_vs_act12_loss_accel_ratio']:.2f}`) · saut `T2–5 -> T6–8` **`{a3.get('act3_eff_att_jump_t2_5_per_turn', a3['act3_effective_attacks_jump_per_turn']):+.2f}`** att. eff./tour · rendement Souches `{a3['m7_2_stump_yield_pct']:.1f} %`."
    )
    lines.append(
        f"- **Fins B2** : Tour 8 `{eb['tour_8']:.1f} %` · Sommeil `{eb['sommeil']:.1f} %` · Éveil `{eb['eveil']:.1f} %` · **Gain Double Horizon M9.2** : **{dh['all_early_mean_pts']:+.2f} pts** (Sommeil `{dh['sommeil_mean_pts']:+.2f}`, Éveil `{dh['eveil_mean_pts']:+.2f}`)."
    )
    if is_v81 and v81d:
        rrc = v81d.get("reve_rank_clock_t6_t7") or {}
        lines.append(
            f"- **Horloge des Rêves (calibrage F2 Sommeil)** : Fin T6 rang moyen **{rrc.get('mean_rank_end_t6', 6.0):.2f}** (`{rrc.get('mean_active_end_t6', 0.0):.2f}` actifs, `{rrc.get('rooted_per_game_end_t6', 0.0):.2f}` enracinés) · Fin T7 rang moyen **{rrc.get('mean_rank_end_t7', 6.0):.2f}** (`{rrc.get('mean_active_end_t7', 0.0):.2f}` actifs, `{rrc.get('rooted_per_game_end_t7', 0.0):.2f}` enracinés)."
        )
    lines.append(
        f"- **Postures** : `B_Course` fins anticipées `{ph['b_course_early_pct']:.1f} %` (réussie `{ph['b_course_success_pct']:.1f} %`, échouée T8 `{ph['b_course_failed_t8_pct']:.1f} %`) vs `B_Prepa` `{ph['b_prepa_t8_pct']:.1f} %` (anticipées `{ph['b_prepa_early_pct']:.1f} %`)."
    )
    lines.append("")
    lines.append("| Strate V8.1 | Assises | Fins T1–T4 (`B2`) | Fins T1–T4 (`B_Course`) | Répartition T1..T7 (`B2`, %) |")
    lines.append("| :--- | :---: | :---: | :---: | :--- |")
    for sk, row_s in a3["v81_early_victories_t1_t4_table"].items():
        dist_s = ", ".join(f"T{i+1}:{row_s['b2_pct_by_turn_t1_t8'][i]:.1f}" for i in range(7))
        lines.append(
            f"| `{sk}` | `{row_s['n_assises']}` | **{row_s['b2_t1_t4_pct']:.2f} %** | **{row_s['course_t1_t4_pct']:.2f} %** | `{dist_s}` |"
        )
    lines.append("")

    lines.append("### 5. Dossier d'Ingénierie Pré-Chantier Tuiles (Spectre des 6 Icônes & 30 Emplacements Neutres)")
    lines.append("")
    lines.append("| Icône | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Taux Enracinement / Inclinaison |")
    lines.append("| :--- | :---: | :---: | :---: | :---: |")
    for ic_d in pct_d["icons_spectrum"]:
        lines.append(
            f"| **{ic_d['icon_name']}** | `{ic_d['lit_per_game']:.2f}` | `{ic_d['tilts_per_game']:.2f}` | `{ic_d['rooted_per_game']:.2f}` | **{ic_d['root_given_tilt_pct']:.1f} %** |"
        )
    lines.append("")
    lines.append("| Slot | Frontière `X>Y` | Famille | Motif Repousse | Taux Construction | Taux Enracinement/Inhal. | Taux Démontage Patron (si bâti) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
    for sl_d in pct_d["slots_30_baseline"]:
        lines.append(
            f"| `{sl_d['slot_id']}` | `{sl_d['edge']}` | `{sl_d['famille']}` | `{sl_d['repousse_motif']}` | **{sl_d['build_rate_pct']:.1f} %** | **{sl_d['root_rate_pct']:.1f} %** | `{sl_d['patron_dismantle_given_built_pct']:.1f} %` |"
        )
    lines.append("")
    return lines
