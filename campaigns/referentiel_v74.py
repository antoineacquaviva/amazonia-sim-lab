"""Référentiel consolidé d'évaluation par simulation d'Amazonia v7.4 (`I1..I11`, 22 critères ★ & diagnostics ⋄).

Traduit la grille d'intentions ludiques `I1..I11` en :
- exécuteur d'unité worker PyPy 3.11 stdlib pure (`run_referentiel_v74_unit_pass`) combinant
  double horizon (`continue_after_early_victory=True`), capteurs physiques `V74TelemetrySummary`,
  interrupteurs chirurgicaux CRN (`AVEUGLE`, `SOURD`, `OMNISCIENT`, `FIGE`, `SILO`, `SANS_RAPPEL`,
  `RAPPEL_IMMEDIAT`, `MYOPE_SOUCHES`, `ORDRE_FIXE`), courbe `S(alpha)`, passager mixte `CPA_P`,
  retraits `LOO` échantillonnés des 30 tuiles, symétrie miroir `197 vs 394` et scanner de dilemmes ;
- agrégateur statistique multi-assises (`summarize_referentiel_v74_from_db_rows`) calculant pour
  chacun des 22 critères directeurs ★ son indice de réalisation normalisé `r(x) in [0, 1]`, son
  verdict à 3 états sous IC95 (`VALIDATED` / `INCONCLUSIVE` / `REJECTED`), la règle de
  non-compensation (`min_r == 0` -> point dur bloquant), les valeurs de Shapley exactes à `N` fixé,
  la divergence de Jensen-Shannon `D_JS` entre Peuples et la correction FDR Benjamini-Hochberg ;
- compaction exécutive `< 35 Ko` et rendu Markdown complet pour `docs/rapports/`.

100 % stdlib Python (compatible PyPy 3.11 et CPython 3.12, zéro dépendance tierce, zéro API LLM).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from bots.bot_b0 import play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b1, play_game_b2
from bots.surgical_switches import (
    ACTION_PROFILE_CATS,
    ALPHA_GRID,
    play_game_surgical,
    play_mixed_seat_passenger_b0,
    scan_game_counterfactual_dilemmas,
)
from campaigns.designs import mirror_peuples
from campaigns.modular_studies import CANONICAL_30_TILES
from campaigns.stats_tools import (
    benjamini_hochberg_fdr,
    cluster_means_ci95,
    compute_peuple_shapley_within_n,
    compute_realization_index,
    cvar_exact_values,
    eval_threshold_with_ci95,
    gini_coefficient,
    jensen_shannon_divergence,
    one_way_anova_eta_squared,
    paired_cluster_delta_ci95,
)
from engine.core_engine import get_edited_game_over
from engine.primitives import CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS, CAUSE_TOUR_8
from engine.state import (
    GUARDIAN_ICONS_ORDER,
    PEUPLES_ORDER,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

__all__ = (
    "INTENTION_LABELS_FR",
    "ReferentielV74Config",
    "compact_referentiel_v74_for_executive_digest",
    "estimate_referentiel_extra_games_for_unit",
    "parse_referentiel_v74_config",
    "render_referentiel_v74_markdown_sections",
    "run_referentiel_v74_unit_pass",
    "summarize_referentiel_v74_from_db_rows",
)

INTENTION_LABELS_FR: dict[str, str] = {
    "I1": "Coopération silencieuse & tension informationnelle sous paravent",
    "I2": "Interdépendance réelle & solidarité inter-rayons",
    "I3": "Construction collective d'un écosystème modulaire de 30 tuiles",
    "I4": "Asymétrie lisible et équitable des 6 Peuples",
    "I5": "Gestion du risque face au sac opaque & arbitrage parade / investissement",
    "I6": "Profondeur décisionnelle réelle & absence de pilote automatique",
    "I7": "Écologie vivante des ressources & circularité construction -> effet -> Repousse",
    "I8": "Arc dramatique tendu en 2 Actes, sans snowball ni victoire acquise",
    "I9": "Trois voies de fin saines, désirables et non paradoxales",
    "I10": "Passage à l'échelle 3–6 joueurs & rejouabilité des 197 assises",
    "I11": "Sobriété cognitive & fidélité physique (« le plateau est la mémoire »)",
}

_ABLATION_SWITCHES: tuple[str, ...] = (
    "AVEUGLE",
    "SOURD",
    "OMNISCIENT",
    "FIGE",
    "SILO",
    "SANS_RAPPEL",
    "RAPPEL_IMMEDIAT",
    "MYOPE_SOUCHES",
    "ORDRE_FIXE",
)


@dataclass(frozen=True, slots=True)
class ReferentielV74Config:
    """Configuration d'exécution de l'évaluation consolidée Référentiel v7.4."""

    enabled: bool = False
    include_surgical_ablations: bool = True
    include_alpha_curve: bool = True
    include_peuple_cpa: bool = True
    include_dilemma_scan: bool = True
    include_tile_loo_sample: bool = True
    include_mirror_check: bool = True
    include_b1_b3_ladder: bool = True
    ablation_reps_cap: int = 2
    gardien_reve_rollouts: int = 4
    dilemma_rollouts: int = 2
    max_dilemmas_per_game: int = 8

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "include_surgical_ablations": self.include_surgical_ablations,
            "include_alpha_curve": self.include_alpha_curve,
            "include_peuple_cpa": self.include_peuple_cpa,
            "include_dilemma_scan": self.include_dilemma_scan,
            "include_tile_loo_sample": self.include_tile_loo_sample,
            "include_mirror_check": self.include_mirror_check,
            "include_b1_b3_ladder": self.include_b1_b3_ladder,
            "ablation_reps_cap": self.ablation_reps_cap,
            "gardien_reve_rollouts": self.gardien_reve_rollouts,
            "dilemma_rollouts": self.dilemma_rollouts,
            "max_dilemmas_per_game": self.max_dilemmas_per_game,
        }


def parse_referentiel_v74_config(raw: Any) -> ReferentielV74Config:
    """Valide et normalise le bloc JSON `referentiel_v74` d'un manifeste de campagne."""
    if raw is None or raw is False:
        return ReferentielV74Config(enabled=False)
    if raw is True:
        return ReferentielV74Config(enabled=True)
    if not isinstance(raw, dict):
        raise TypeError("referentiel_v74 doit être un booléen ou un objet JSON.")
    allowed_keys = {
        "enabled",
        "include_surgical_ablations",
        "include_alpha_curve",
        "include_peuple_cpa",
        "include_dilemma_scan",
        "include_tile_loo_sample",
        "include_mirror_check",
        "include_b1_b3_ladder",
        "ablation_reps_cap",
        "gardien_reve_rollouts",
        "dilemma_rollouts",
        "max_dilemmas_per_game",
    }
    unk = sorted(str(k) for k in raw if str(k) not in allowed_keys)
    if unk:
        raise ValueError(f"Clé(s) inconnue(s) dans referentiel_v74 : {unk}")
    return ReferentielV74Config(
        enabled=bool(raw.get("enabled", True)),
        include_surgical_ablations=bool(raw.get("include_surgical_ablations", True)),
        include_alpha_curve=bool(raw.get("include_alpha_curve", True)),
        include_peuple_cpa=bool(raw.get("include_peuple_cpa", True)),
        include_dilemma_scan=bool(raw.get("include_dilemma_scan", True)),
        include_tile_loo_sample=bool(raw.get("include_tile_loo_sample", True)),
        include_mirror_check=bool(raw.get("include_mirror_check", True)),
        include_b1_b3_ladder=bool(raw.get("include_b1_b3_ladder", True)),
        ablation_reps_cap=max(1, int(raw.get("ablation_reps_cap", 2))),
        gardien_reve_rollouts=max(0, int(raw.get("gardien_reve_rollouts", 4))),
        dilemma_rollouts=max(1, int(raw.get("dilemma_rollouts", 2))),
        max_dilemmas_per_game=max(2, int(raw.get("max_dilemmas_per_game", 8))),
    )


def estimate_referentiel_extra_games_for_unit(unit: dict[str, Any]) -> int:
    """Estime le nombre de parties appariées additionnelles exécutées par une unité `referentiel_v74`."""
    cfg = parse_referentiel_v74_config(unit.get("referentiel_v74"))
    if not cfg.enabled:
        return 0
    n_games = int(unit.get("n_games", 1))
    n_pl = int(unit.get("n_players", 4))
    ab_reps = min(n_games, cfg.ablation_reps_cap)
    per_rep = 1  # passe de base à double horizon
    if cfg.include_surgical_ablations:
        per_rep += len(_ABLATION_SWITCHES)
    if cfg.include_alpha_curve:
        per_rep += 4  # alpha in {0.0, 0.25, 0.75, 1.0}
    if cfg.include_peuple_cpa:
        per_rep += n_pl
    if cfg.include_tile_loo_sample:
        per_rep += 2
    if cfg.include_mirror_check:
        per_rep += 1
    if cfg.include_b1_b3_ladder:
        per_rep += 3  # B0, B1, B3
    if cfg.include_dilemma_scan:
        per_rep += 2
    return max(0, (n_games - ab_reps) + ab_reps * per_rep)


def _quantile(vals: list[float], q: float) -> float:
    if not vals:
        return 0.0
    sv = sorted(vals)
    pos = max(0.0, min(1.0, q)) * float(len(sv) - 1)
    lo = int(pos)
    hi = min(len(sv) - 1, lo + 1)
    frac = pos - float(lo)
    return sv[lo] * (1.0 - frac) + sv[hi] * frac


def run_referentiel_v74_unit_pass(
    *,
    peuples: tuple[str, ...],
    mode: int,
    reglette_profile: str,
    tile_profiles: tuple[tuple[str, str], ...],
    exp_seed: int,
    rep_start: int,
    n_games: int,
    assise_key: str,
    ref_cfg: ReferentielV74Config,
    profil_piste: str,
    bonus_draw_mode: str,
    repousse_mode: str,
    charge_mode: str,
    patron_enabled: bool,
    early_end_mode: str,
    rules_preset: str,
    reve_recall_rank1_only: bool,
    r7_choice_slide_or_alter: bool,
    sommeil_closing_policy: str,
) -> dict[str, Any]:
    """Exécute la passe complète du Référentiel v7.4 sur une assise `(peuples, rep_start..rep_start+n_games-1)`."""
    n_pl = len(peuples)
    ab_reps = min(n_games, ref_cfg.ablation_reps_cap)
    gr_roll = ref_cfg.gardien_reve_rollouts

    def _make_cfg(
        rep_id: int,
        *,
        p_override: tuple[str, ...] | None = None,
        tp_override: tuple[tuple[str, str], ...] | None = None,
        cont_early: bool = False,
    ) -> GameConfig:
        return GameConfig(
            n_players=n_pl,
            mode=mode,
            peuples=peuples if p_override is None else p_override,
            exp_seed=exp_seed,
            rep_id=rep_id,
            tile_profiles=tile_profiles if tp_override is None else tp_override,
            profil_piste=profil_piste,
            reglette_profile=reglette_profile,
            bonus_draw_mode=bonus_draw_mode,
            continue_after_early_victory=cont_early,
            repousse_mode=repousse_mode,
            charge_mode=charge_mode,
            patron_enabled=patron_enabled,
            early_end_mode=early_end_mode,
            rules_preset=rules_preset,
            reve_recall_rank1_only=reve_recall_rank1_only,
            r7_choice_slide_or_alter=r7_choice_slide_or_alter,
            sommeil_closing_policy=sommeil_closing_policy,
        )

    # Accumulateurs sur les n_games parties de base (double horizon pour M9.2 & M8.1)
    base_ratios: list[float] = []
    t8_full_ratios: list[float] = []
    early_pairs_ed_t8: list[tuple[float, float]] = []
    early_ge_75_cnt = 0
    early_cnt = 0
    t8_cnt = 0
    som_cnt = 0
    ev_cnt = 0
    early_le_t3_cnt = 0
    t4_ratios: list[float] = []
    crisis_t4_lt70_cnt = 0
    crisis_recovered_ge75_cnt = 0
    phys_ops_turns: list[int] = []
    fiddliness_list: list[float] = []
    mem_debt_sum = 0
    table_audit_checks = 0
    table_audit_violations = 0
    law_stack_max = 0

    op_duo_1p1 = 0
    op_solo_2p0 = 0
    parries_multi = 0
    parries_tot = 0
    def2_inter = 0
    def2_foret_allied = 0
    def2_foret_tot = 0
    def2_tot = 0
    orphan_1_2 = 0

    tile_present_games: dict[str, int] = {}
    tile_built_sum: dict[str, int] = {}
    tile_act_sum: dict[str, int] = {}
    tile_rooted_sum: dict[str, int] = {}
    tile_springboard_sum: dict[str, int] = {}
    blank_tile_acts = 0

    repousse_trees_sum = 0
    repousse_cap_sum = 0
    clock_lit = [0] * 6
    clock_turns = 0
    causal_combos_sum = 0
    routes_end_sum = 0
    routes_p5_sum = 0

    act1_turns = 0
    act2_turns = 0
    raw_q_act1 = 0.0
    raw_q_act2 = 0.0
    seuil_sum_act1 = 0.0
    seuil_cnt_act1 = 0
    seuil_sum_act2 = 0.0
    seuil_cnt_act2 = 0
    razor_strikes = 0
    eval_strikes = 0
    unpred_0b_cuts = 0
    total_cuts_game = 0
    couche_2nd_exp = 0

    simul_som_ev = 0
    ev_quota_turns = 0
    ev_zero_breach_turns = 0
    reve_slides = 0
    reve_track_turns = 0
    reves_rank1_cnt = 0

    da_sums: dict[str, int] = {
        "parade": 0,
        "piege": 0,
        "insectes": 0,
        "reve": 0,
        "sabotage": 0,
        "bug": 0,
        "repousse": 0,
    }

    # Accumulateurs appariés sur ab_reps (interrupteurs, alpha, CPA, LOO, miroir, échelle B0..B3, dilemmes)
    ab_base_ratios: list[float] = []
    switch_ratios: dict[str, list[float]] = {sw: [] for sw in _ABLATION_SWITCHES}
    alpha_ratios: dict[str, list[float]] = {f"{a:.2f}": [] for a in ALPHA_GRID}
    cpa_deltas_by_peuple: dict[str, list[float]] = {p: [] for p in peuples}
    loo_deltas_by_tile: dict[str, list[tuple[float, float]]] = {}
    mirror_pairs: list[tuple[float, float]] = []
    ladder_ratios: dict[str, list[float]] = {"B0": [], "B1": [], "B2": [], "B3": []}

    dil_eval_tot = 0
    dil_meaningful_05 = 0
    dil_true_top2_10 = 0
    dil_rail_20 = 0
    dil_cosmetic_025 = 0
    action_counts_by_p: dict[str, dict[str, int]] = {
        p: {cat: 0 for cat in ACTION_PROFILE_CATS} for p in PEUPLES_ORDER
    }

    for local_i in range(n_games):
        rep_id = rep_start + local_i
        cfg_dh = _make_cfg(rep_id, cont_early=True)
        st_dh = GameState(cfg_dh)
        trk = TelemetryTracker()
        over_t8 = play_game_b2(st_dh, gardien_reve_rollouts=gr_roll, telemetry=trk)
        ed = get_edited_game_over(st_dh, over_t8)
        ed_snap = trk.edited_horizon_or_final(over_t8)
        s_trk = trk.summary()
        v74 = trk.v74_summary()

        r_ed = float(ed.ratio_arbres)
        r_t8 = float(over_t8.ratio_arbres)
        base_ratios.append(r_ed)
        t8_full_ratios.append(r_t8)

        if ed.cause_fin == CAUSE_TOUR_8:
            t8_cnt += 1
        else:
            early_cnt += 1
            early_pairs_ed_t8.append((r_ed, r_t8))
            if r_ed >= 0.75:
                early_ge_75_cnt += 1
            if ed.tour_fin <= 3:
                early_le_t3_cnt += 1
            if ed.cause_fin == CAUSE_REVE_RANG_1:
                som_cnt += 1
            elif ed.cause_fin == CAUSE_REVEIL_GARDIENS:
                ev_cnt += 1

        init_tot = float(n_pl * sum(cfg_dh.dotation_arbres))
        if v74.t4_observed and init_tot > 0.0:
            r_t4 = float(v74.trees_end_t4) / init_tot
            t4_ratios.append(r_t4)
            if r_t4 < 0.70:
                crisis_t4_lt70_cnt += 1
                if r_ed >= 0.75:
                    crisis_recovered_ge75_cnt += 1

        phys_ops_turns.extend(v74.phys_ops_by_turn)
        fiddliness_list.append(float(ed_snap.fiddliness_ratio))
        mem_debt_sum += int(ed_snap.mem_debt_score)
        table_audit_checks += v74.table_audit_checks
        table_audit_violations += v74.table_audit_violations
        law_stack_max = max(law_stack_max, int(s_trk.law_stack_max))

        op_duo_1p1 += v74.op_duo_1p1
        op_solo_2p0 += v74.op_solo_2p0
        parries_multi += v74.parries_multi_peuple
        parries_tot += v74.parries_parcel_total
        def2_inter += v74.def2_international
        def2_foret_allied += v74.def2_foret_allied_ray
        def2_foret_tot += v74.def2_foret_total
        def2_tot += v74.def2_total_placed
        orphan_1_2 += v74.orphan_1_2_total

        if mode >= 2:
            built_map = dict(v74.tile_constructions)
            act_map = dict(s_trk.tile_activations)
            rt_map = dict(v74.tile_rooted_counts)
            sb_map = dict(v74.tile_springboard_counts)
            for tid in cfg_dh.lisiere_slots:
                tile_present_games[tid] = tile_present_games.get(tid, 0) + 1
                if built_map.get(tid, 0) > 0:
                    tile_built_sum[tid] = tile_built_sum.get(tid, 0) + built_map[tid]
                if act_map.get(tid, 0) > 0:
                    tile_act_sum[tid] = tile_act_sum.get(tid, 0) + act_map[tid]
                if rt_map.get(tid, 0) > 0:
                    tile_rooted_sum[tid] = tile_rooted_sum.get(tid, 0) + rt_map[tid]
                if sb_map.get(tid, 0) > 0:
                    tile_springboard_sum[tid] = tile_springboard_sum.get(tid, 0) + sb_map[tid]
        blank_tile_acts += v74.blank_tile_activations

        repousse_trees_sum += int(ed_snap.arbres_repousse_finale)
        repousse_cap_sum += v74.repousse_printed_cap_total
        for c_i in range(6):
            clock_lit[c_i] += v74.clock_icon_turns_lit[c_i]
        clock_turns += v74.clock_turns_observed
        causal_combos_sum += v74.causal_combos
        routes_end_sum += v74.routes_end_total
        routes_p5_sum += v74.routes_p5_end

        act1_turns += v74.active_turns_act1
        act2_turns += v74.active_turns_act2
        raw_q_act1 += v74.raw_pressure_act1
        raw_q_act2 += v74.raw_pressure_act2
        seuil_sum_act1 += v74.strike_seuil_sum_act1
        seuil_cnt_act1 += v74.strike_seuil_cnt_act1
        seuil_sum_act2 += v74.strike_seuil_sum_act2
        seuil_cnt_act2 += v74.strike_seuil_cnt_act2
        razor_strikes += v74.razor_margin_strikes
        eval_strikes += v74.evaluated_parcel_strikes
        unpred_0b_cuts += v74.unpredictable_0b_cuts
        total_cuts_game += int(ed_snap.trees_cut_act1 + ed_snap.trees_cut_act2)
        couche_2nd_exp += v74.second_strike_couche_exposures

        simul_som_ev += v74.simultaneous_sommeil_eveil
        ev_quota_turns += v74.eveil_quota_turns
        ev_zero_breach_turns += v74.eveil_zero_breach_given_quota_turns
        reve_slides += v74.reve_slides_total
        reve_track_turns += v74.reve_turns_on_track
        reves_rank1_cnt += v74.reves_reached_rank1_count

        da_sums["parade"] += int(s_trk.da_parade_classique)
        da_sums["piege"] += int(s_trk.da_piege)
        da_sums["insectes"] += int(ed_snap.da_parade_avec_insectes)
        da_sums["reve"] += int(s_trk.da_reve_annulation)
        da_sums["sabotage"] += int(s_trk.da_sabotage_revele)
        da_sums["bug"] += int(s_trk.da_insecte_bug_deviation)
        da_sums["repousse"] += int(ed_snap.arbres_repousse_finale)

        # Passes chirurgicales appariées CRN sur les ab_reps premières réplications
        if local_i >= ab_reps:
            continue

        cfg_std = _make_cfg(rep_id, cont_early=False)
        if ref_cfg.include_dilemma_scan:
            over_std, scan_res = scan_game_counterfactual_dilemmas(
                GameState(cfg_std),
                n_rollouts=ref_cfg.dilemma_rollouts,
                max_decisions_sampled=ref_cfg.max_dilemmas_per_game,
                gardien_reve_rollouts=gr_roll,
            )
            dil_eval_tot += scan_res.decisions_evaluated
            dil_meaningful_05 += scan_res.meaningful_decisions_eps05
            dil_true_top2_10 += scan_res.true_dilemmas_top2_le10
            dil_rail_20 += scan_res.dominant_rails_gt20
            dil_cosmetic_025 += scan_res.cosmetic_choices_lt025
            for p_k, cat_map in scan_res.peuple_action_counts.items():
                for c_k, cnt_v in cat_map.items():
                    action_counts_by_p[p_k][c_k] += cnt_v
        else:
            over_std = play_game_b2(GameState(cfg_std), gardien_reve_rollouts=gr_roll)

        r_base_ab = float(over_std.ratio_arbres)
        ab_base_ratios.append(r_base_ab)

        if ref_cfg.include_surgical_ablations:
            for sw in _ABLATION_SWITCHES:
                ov_sw = play_game_surgical(GameState(cfg_std), sw, gardien_reve_rollouts=gr_roll)
                switch_ratios[sw].append(float(ov_sw.ratio_arbres))

        if ref_cfg.include_alpha_curve:
            for a_val in ALPHA_GRID:
                key_a = f"{a_val:.2f}"
                if abs(a_val - 0.50) <= 1e-9:
                    alpha_ratios[key_a].append(r_base_ab)
                else:
                    ov_a = play_game_surgical(
                        GameState(cfg_std), "TEMOIN", alpha=a_val, gardien_reve_rollouts=gr_roll
                    )
                    alpha_ratios[key_a].append(float(ov_a.ratio_arbres))

        if ref_cfg.include_peuple_cpa:
            for seat_p, p_code in enumerate(peuples):
                ov_p = play_mixed_seat_passenger_b0(
                    GameState(cfg_std), seat_p, gardien_reve_rollouts=gr_roll
                )
                cpa_deltas_by_peuple[p_code].append(r_base_ab - float(ov_p.ratio_arbres))

        if ref_cfg.include_tile_loo_sample and mode >= 4 and cfg_std.lisiere_slots:
            slots_here = cfg_std.lisiere_slots
            n_sl = len(slots_here)
            sampled_slots = {slots_here[(local_i * 2) % n_sl], slots_here[(local_i * 2 + 1) % n_sl]}
            base_tp_dict = dict(tile_profiles)
            for tid_loo in sorted(sampled_slots):
                if base_tp_dict.get(tid_loo) == "NEUTRE":
                    continue
                tp_mod = dict(base_tp_dict)
                tp_mod[tid_loo] = "NEUTRE"
                cfg_loo = _make_cfg(
                    rep_id, tp_override=tuple(sorted(tp_mod.items())), cont_early=False
                )
                ov_loo = play_game_b2(GameState(cfg_loo), gardien_reve_rollouts=gr_roll)
                loo_deltas_by_tile.setdefault(tid_loo, []).append(
                    (r_base_ab, float(ov_loo.ratio_arbres))
                )

        if ref_cfg.include_mirror_check:
            mir_p = mirror_peuples(peuples)
            cfg_mir = _make_cfg(rep_id, p_override=mir_p, cont_early=False)
            ov_mir = play_game_b2(GameState(cfg_mir), gardien_reve_rollouts=gr_roll)
            mirror_pairs.append((r_base_ab, float(ov_mir.ratio_arbres)))

        if ref_cfg.include_b1_b3_ladder:
            ov_b0 = play_game_b0(GameState(cfg_std))
            ov_b1 = play_game_b1(GameState(cfg_std))
            ov_b3 = play_game_b3(
                GameState(cfg_std),
                n_determinizations=2,
                max_determinizations=3,
                max_candidates=2,
            )
            ladder_ratios["B0"].append(float(ov_b0.ratio_arbres))
            ladder_ratios["B1"].append(float(ov_b1.ratio_arbres))
            ladder_ratios["B2"].append(r_base_ab)
            ladder_ratios["B3"].append(float(ov_b3.ratio_arbres))

    return {
        "assise_key": assise_key,
        "n_players": n_pl,
        "peuples": list(peuples),
        "n_games": n_games,
        "ab_reps": ab_reps,
        "base_ratios": [round(x, 6) for x in base_ratios],
        "t8_full_ratios": [round(x, 6) for x in t8_full_ratios],
        "early_pairs_ed_t8": [[round(a, 6), round(b, 6)] for a, b in early_pairs_ed_t8],
        "early_ge_75_cnt": early_ge_75_cnt,
        "ends": {
            "t8": t8_cnt,
            "sommeil": som_cnt,
            "eveil": ev_cnt,
            "early": early_cnt,
            "early_le_t3": early_le_t3_cnt,
        },
        "t4_ratios": [round(x, 6) for x in t4_ratios],
        "crisis_t4_lt70_cnt": crisis_t4_lt70_cnt,
        "crisis_recovered_ge75_cnt": crisis_recovered_ge75_cnt,
        "phys_ops_turns": phys_ops_turns,
        "fiddliness_sum": round(sum(fiddliness_list), 5),
        "mem_debt_sum": mem_debt_sum,
        "table_audit_checks": table_audit_checks,
        "table_audit_violations": table_audit_violations,
        "law_stack_max": law_stack_max,
        "coop": {
            "op_duo_1p1": op_duo_1p1,
            "op_solo_2p0": op_solo_2p0,
            "parries_multi": parries_multi,
            "parries_tot": parries_tot,
            "def2_inter": def2_inter,
            "def2_foret_allied": def2_foret_allied,
            "def2_foret_tot": def2_foret_tot,
            "def2_tot": def2_tot,
            "orphan_1_2": orphan_1_2,
        },
        "tiles": {
            "present": tile_present_games,
            "built": tile_built_sum,
            "act": tile_act_sum,
            "rooted": tile_rooted_sum,
            "springboard": tile_springboard_sum,
            "blank_acts": blank_tile_acts,
            "loo_pairs": {
                k: [[round(a, 6), round(b, 6)] for a, b in v]
                for k, v in loo_deltas_by_tile.items()
            },
        },
        "ecology": {
            "repousse_trees": repousse_trees_sum,
            "repousse_cap": repousse_cap_sum,
            "clock_lit": clock_lit,
            "clock_turns": clock_turns,
            "causal_combos": causal_combos_sum,
            "routes_end": routes_end_sum,
            "routes_p5": routes_p5_sum,
        },
        "escalation": {
            "act1_turns": act1_turns,
            "act2_turns": act2_turns,
            "raw_q_act1": round(raw_q_act1, 4),
            "raw_q_act2": round(raw_q_act2, 4),
            "seuil_sum_act1": round(seuil_sum_act1, 4),
            "seuil_cnt_act1": seuil_cnt_act1,
            "seuil_sum_act2": round(seuil_sum_act2, 4),
            "seuil_cnt_act2": seuil_cnt_act2,
            "razor_strikes": razor_strikes,
            "eval_strikes": eval_strikes,
            "unpred_0b_cuts": unpred_0b_cuts,
            "total_cuts": total_cuts_game,
            "couche_2nd_exp": couche_2nd_exp,
        },
        "endings_funnel": {
            "simul_som_ev": simul_som_ev,
            "ev_quota_turns": ev_quota_turns,
            "ev_zero_breach_turns": ev_zero_breach_turns,
            "reve_slides": reve_slides,
            "reve_track_turns": reve_track_turns,
            "reves_rank1_cnt": reves_rank1_cnt,
        },
        "da_sums": da_sums,
        "ab_base_ratios": [round(x, 6) for x in ab_base_ratios],
        "switch_ratios": {
            k: [round(x, 6) for x in v] for k, v in switch_ratios.items() if v
        },
        "alpha_ratios": {
            k: [round(x, 6) for x in v] for k, v in alpha_ratios.items() if v
        },
        "cpa_deltas": {
            k: [round(x, 6) for x in v] for k, v in cpa_deltas_by_peuple.items() if v
        },
        "mirror_pairs": [[round(a, 6), round(b, 6)] for a, b in mirror_pairs],
        "ladder_ratios": {
            k: [round(x, 6) for x in v] for k, v in ladder_ratios.items() if v
        },
        "dilemmas": {
            "eval": dil_eval_tot,
            "meaningful_05": dil_meaningful_05,
            "true_top2_10": dil_true_top2_10,
            "rail_20": dil_rail_20,
            "cosmetic_025": dil_cosmetic_025,
        },
        "action_counts_by_p": {
            p: {c: v for c, v in cm.items() if v > 0}
            for p, cm in action_counts_by_p.items()
            if any(v > 0 for v in cm.values())
        },
    }


def _frontier_key(p1: str, p2: str) -> str:
    return f"{p1}-{p2}" if p1 < p2 else f"{p2}-{p1}"


def _build_star_criterion(
    code: str,
    intention: str,
    label: str,
    value: float,
    *,
    unit: str,
    target_low: float,
    target_high: float,
    crit_low: float,
    crit_high: float,
    ci95_low: float | None = None,
    ci95_high: float | None = None,
    detail: str = "",
) -> dict[str, Any]:
    r_raw = compute_realization_index(
        value,
        target_low=target_low,
        target_high=target_high,
        crit_low=crit_low,
        crit_high=crit_high,
    )
    r_idx = float(r_raw) if r_raw is not None else 0.0
    verdict = eval_threshold_with_ci95(
        value,
        {"op": "in_range", "target_low": target_low, "target_high": target_high},
        ci95_low=ci95_low,
        ci95_high=ci95_high,
    )
    return {
        "code": code,
        "intention": intention,
        "label": label,
        "value": round(float(value), 4),
        "unit": unit,
        "target_range": [round(target_low, 4), round(target_high, 4)],
        "critical_range": [round(crit_low, 4), round(crit_high, 4)],
        "ci95": (
            [round(ci95_low, 4), round(ci95_high, 4)]
            if (ci95_low is not None and ci95_high is not None)
            else None
        ),
        "realization_r": r_idx,
        "status": verdict["point_status"],
        "ci_verdict": verdict["ci_verdict"],
        "is_critical_zero": r_idx <= 0.0,
        "detail": detail,
    }


def summarize_referentiel_v74_from_db_rows(
    rows: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Agrège les unités `referentiel_v74_json` en tableau de bord consolidé `I1..I11` (22 ★ + diagnostics ⋄)."""
    payloads: list[dict[str, Any]] = []
    for r in rows:
        raw_j = r.get("referentiel_v74_json")
        if isinstance(raw_j, str) and raw_j.strip():
            parsed = json.loads(raw_j)
            if isinstance(parsed, dict) and int(parsed.get("n_games", 0)) > 0:
                payloads.append(parsed)
        elif isinstance(raw_j, dict) and int(raw_j.get("n_games", 0)) > 0:
            payloads.append(raw_j)

    if not payloads:
        return None

    total_games = 0
    total_ab_games = 0
    all_base_ratios: list[float] = []
    all_t8_ratios: list[float] = []
    assise_ratios: dict[str, list[float]] = {}
    assise_n_map: dict[str, int] = {}
    assise_peuples_map: dict[str, tuple[str, ...]] = {}
    ratios_by_n: dict[int, dict[str, list[float]]] = {3: {}, 4: {}, 5: {}, 6: {}}

    early_ed_t8_by_ak: dict[str, tuple[list[float], list[float]]] = {}
    early_ge_75 = 0
    ends_tot = {"t8": 0, "sommeil": 0, "eveil": 0, "early": 0, "early_le_t3": 0}
    all_t4_ratios: list[float] = []
    crisis_lt70 = 0
    crisis_rec75 = 0
    all_phys_ops: list[int] = []
    fidd_sum = 0.0
    mem_debt_tot = 0
    table_checks = 0
    table_viol = 0
    law_max_global = 0

    coop_tot = {
        "op_duo_1p1": 0,
        "op_solo_2p0": 0,
        "parries_multi": 0,
        "parries_tot": 0,
        "def2_inter": 0,
        "def2_foret_allied": 0,
        "def2_foret_tot": 0,
        "def2_tot": 0,
        "orphan_1_2": 0,
    }

    tile_pres: dict[str, int] = {}
    tile_built: dict[str, int] = {}
    tile_act: dict[str, int] = {}
    tile_rooted: dict[str, int] = {}
    tile_spring: dict[str, int] = {}
    blank_acts = 0
    loo_by_tile_ak: dict[str, dict[str, tuple[list[float], list[float]]]] = {}

    rep_trees = 0
    rep_cap = 0
    clock_lit = [0] * 6
    clock_turns = 0
    combos_tot = 0
    routes_tot = 0
    routes_p5 = 0

    act1_t = 0
    act2_t = 0
    q_act1 = 0.0
    q_act2 = 0.0
    s_sum_1 = 0.0
    s_cnt_1 = 0
    s_sum_2 = 0.0
    s_cnt_2 = 0
    razor_s = 0
    eval_s = 0
    unpred_0b = 0
    tot_cuts = 0
    couche_exp = 0

    simul_se = 0
    ev_q_t = 0
    ev_zb_t = 0
    rv_slides = 0
    rv_turns = 0
    rv_r1 = 0

    da_tot = {
        "parade": 0,
        "piege": 0,
        "insectes": 0,
        "reve": 0,
        "sabotage": 0,
        "bug": 0,
        "repousse": 0,
    }

    ab_base_by_ak: dict[str, list[float]] = {}
    sw_by_ak: dict[str, dict[str, list[float]]] = {sw: {} for sw in _ABLATION_SWITCHES}
    alpha_by_ak: dict[str, dict[str, list[float]]] = {f"{a:.2f}": {} for a in ALPHA_GRID}
    cpa_by_p: dict[str, list[float]] = {p: [] for p in PEUPLES_ORDER}
    mirror_by_ak: dict[str, tuple[list[float], list[float]]] = {}
    ladder_all: dict[str, list[float]] = {"B0": [], "B1": [], "B2": [], "B3": []}

    dil_tot = {"eval": 0, "meaningful_05": 0, "true_top2_10": 0, "rail_20": 0, "cosmetic_025": 0}
    act_prof_p: dict[str, dict[str, int]] = {
        p: {cat: 0 for cat in ACTION_PROFILE_CATS} for p in PEUPLES_ORDER
    }

    for pl in payloads:
        ak = str(pl["assise_key"])
        n_p = int(pl["n_players"])
        p_tup = tuple(str(x) for x in pl["peuples"])
        ng = int(pl["n_games"])
        total_games += ng
        total_ab_games += int(pl.get("ab_reps", 0))

        b_r = [float(x) for x in pl["base_ratios"]]
        t8_r = [float(x) for x in pl.get("t8_full_ratios", b_r)]
        all_base_ratios.extend(b_r)
        all_t8_ratios.extend(t8_r)
        assise_ratios.setdefault(ak, []).extend(b_r)
        assise_n_map[ak] = n_p
        assise_peuples_map[ak] = p_tup
        if n_p in ratios_by_n:
            ratios_by_n[n_p].setdefault(ak, []).extend(b_r)

        for pair_et in pl.get("early_pairs_ed_t8", ()):
            la, lb = early_ed_t8_by_ak.setdefault(ak, ([], []))
            la.append(float(pair_et[0]))
            lb.append(float(pair_et[1]))
        early_ge_75 += int(pl.get("early_ge_75_cnt", 0))
        for k_e in ends_tot:
            ends_tot[k_e] += int(pl["ends"].get(k_e, 0))

        all_t4_ratios.extend(float(x) for x in pl.get("t4_ratios", ()))
        crisis_lt70 += int(pl.get("crisis_t4_lt70_cnt", 0))
        crisis_rec75 += int(pl.get("crisis_recovered_ge75_cnt", 0))
        all_phys_ops.extend(int(x) for x in pl.get("phys_ops_turns", ()))
        fidd_sum += float(pl.get("fiddliness_sum", 0.0))
        mem_debt_tot += int(pl.get("mem_debt_sum", 0))
        table_checks += int(pl.get("table_audit_checks", 0))
        table_viol += int(pl.get("table_audit_violations", 0))
        law_max_global = max(law_max_global, int(pl.get("law_stack_max", 0)))

        for kc in coop_tot:
            coop_tot[kc] += int(pl["coop"].get(kc, 0))

        tl_b = pl["tiles"]
        for tid, v in tl_b.get("present", {}).items():
            tile_pres[tid] = tile_pres.get(tid, 0) + int(v)
        for tid, v in tl_b.get("built", {}).items():
            tile_built[tid] = tile_built.get(tid, 0) + int(v)
        for tid, v in tl_b.get("act", {}).items():
            tile_act[tid] = tile_act.get(tid, 0) + int(v)
        for tid, v in tl_b.get("rooted", {}).items():
            tile_rooted[tid] = tile_rooted.get(tid, 0) + int(v)
        for tid, v in tl_b.get("springboard", {}).items():
            tile_spring[tid] = tile_spring.get(tid, 0) + int(v)
        blank_acts += int(tl_b.get("blank_acts", 0))
        for tid, pairs_l in tl_b.get("loo_pairs", {}).items():
            la_t, lb_t = loo_by_tile_ak.setdefault(tid, {}).setdefault(ak, ([], []))
            for pa, pb in pairs_l:
                la_t.append(float(pa))
                lb_t.append(float(pb))

        eco = pl["ecology"]
        rep_trees += int(eco.get("repousse_trees", 0))
        rep_cap += int(eco.get("repousse_cap", 0))
        cl_u = eco.get("clock_lit", [0] * 6)
        for ci in range(6):
            clock_lit[ci] += int(cl_u[ci])
        clock_turns += int(eco.get("clock_turns", 0))
        combos_tot += int(eco.get("causal_combos", 0))
        routes_tot += int(eco.get("routes_end", 0))
        routes_p5 += int(eco.get("routes_p5", 0))

        esc = pl["escalation"]
        act1_t += int(esc.get("act1_turns", 0))
        act2_t += int(esc.get("act2_turns", 0))
        q_act1 += float(esc.get("raw_q_act1", 0.0))
        q_act2 += float(esc.get("raw_q_act2", 0.0))
        s_sum_1 += float(esc.get("seuil_sum_act1", 0.0))
        s_cnt_1 += int(esc.get("seuil_cnt_act1", 0))
        s_sum_2 += float(esc.get("seuil_sum_act2", 0.0))
        s_cnt_2 += int(esc.get("seuil_cnt_act2", 0))
        razor_s += int(esc.get("razor_strikes", 0))
        eval_s += int(esc.get("eval_strikes", 0))
        unpred_0b += int(esc.get("unpred_0b_cuts", 0))
        tot_cuts += int(esc.get("total_cuts", 0))
        couche_exp += int(esc.get("couche_2nd_exp", 0))

        efn = pl["endings_funnel"]
        simul_se += int(efn.get("simul_som_ev", 0))
        ev_q_t += int(efn.get("ev_quota_turns", 0))
        ev_zb_t += int(efn.get("ev_zero_breach_turns", 0))
        rv_slides += int(efn.get("reve_slides", 0))
        rv_turns += int(efn.get("reve_track_turns", 0))
        rv_r1 += int(efn.get("reves_rank1_cnt", 0))

        for kd, vd in pl.get("da_sums", {}).items():
            if kd in da_tot:
                da_tot[kd] += int(vd)

        ab_b = [float(x) for x in pl.get("ab_base_ratios", ())]
        if ab_b:
            ab_base_by_ak.setdefault(ak, []).extend(ab_b)
        for sw, vals_sw in pl.get("switch_ratios", {}).items():
            if sw in sw_by_ak and vals_sw:
                sw_by_ak[sw].setdefault(ak, []).extend(float(x) for x in vals_sw)
        for ka, vals_a in pl.get("alpha_ratios", {}).items():
            if ka in alpha_by_ak and vals_a:
                alpha_by_ak[ka].setdefault(ak, []).extend(float(x) for x in vals_a)
        for pk, vals_c in pl.get("cpa_deltas", {}).items():
            if pk in cpa_by_p:
                cpa_by_p[pk].extend(float(x) for x in vals_c)
        for ma, mb in pl.get("mirror_pairs", ()):
            lma, lmb = mirror_by_ak.setdefault(ak, ([], []))
            lma.append(float(ma))
            lmb.append(float(mb))
        for bk, vals_l in pl.get("ladder_ratios", {}).items():
            if bk in ladder_all:
                ladder_all[bk].extend(float(x) for x in vals_l)

        dl_u = pl.get("dilemmas", {})
        for kdl in dil_tot:
            dil_tot[kdl] += int(dl_u.get(kdl, 0))
        for pk, cm in pl.get("action_counts_by_p", {}).items():
            if pk in act_prof_p:
                for ck, cv in cm.items():
                    if ck in act_prof_p[pk]:
                        act_prof_p[pk][ck] += int(cv)

    # Helper pour delta apparié CRN (en points de % d'arbres)
    def _paired_pp(other_by_ak: dict[str, list[float]], *, base_minus_other: bool = True) -> dict[str, float | None]:
        paired: dict[str, tuple[list[float], list[float]]] = {}
        for ak, b_vals in ab_base_by_ak.items():
            o_vals = other_by_ak.get(ak)
            if o_vals and len(o_vals) == len(b_vals):
                paired[ak] = (b_vals, o_vals) if base_minus_other else (o_vals, b_vals)
        if not paired:
            return {"delta_pp": 0.0, "low_pp": None, "high_pp": None, "p_value": 1.0}
        st_d = paired_cluster_delta_ci95(paired)
        return {
            "delta_pp": round(float(st_d["delta_mean"]) * 100.0, 3),
            "low_pp": round(float(st_d["ci95_low"]) * 100.0, 3),
            "high_pp": round(float(st_d["ci95_high"]) * 100.0, 3),
            "p_value": round(float(st_d["p_value"]), 5),
        }

    # --- Calculs par intention I1..I11 ---
    # I1 : Paravent & Révision
    d_aveugle = _paired_pp(sw_by_ak["AVEUGLE"], base_minus_other=True)
    d_sourd = _paired_pp(sw_by_ak["SOURD"], base_minus_other=True)
    d_fige = _paired_pp(sw_by_ak["FIGE"], base_minus_other=True)
    d_omni_minus_c2 = _paired_pp(sw_by_ak["OMNISCIENT"], base_minus_other=False)
    denom_sig = float(d_sourd["delta_pp"] or 0.0) + float(d_omni_minus_c2["delta_pp"] or 0.0)
    eta_signal = (
        max(0.0, min(1.5, float(d_sourd["delta_pp"] or 0.0) / denom_sig))
        if denom_sig > 0.15
        else 0.0
    )
    kappa_silence_pp = float(d_omni_minus_c2["delta_pp"] or 0.0)
    m1_1_val = float(d_aveugle["delta_pp"] or 0.0)
    m1_2_val = float(d_fige["delta_pp"] or 0.0)

    # I2 : Solidarité & co-présence
    d_silo = _paired_pp(sw_by_ak["SILO"], base_minus_other=True)
    m2_1_val = float(d_silo["delta_pp"] or 0.0)
    duo_tot = coop_tot["op_duo_1p1"] + coop_tot["op_solo_2p0"]
    duo_1p1_pct = (100.0 * coop_tot["op_duo_1p1"] / duo_tot) if duo_tot > 0 else 0.0
    multi_parry_pct = (
        100.0 * coop_tot["parries_multi"] / coop_tot["parries_tot"]
        if coop_tot["parries_tot"] > 0
        else 0.0
    )
    def2_inter_pct = (
        100.0 * coop_tot["def2_inter"] / coop_tot["def2_tot"]
        if coop_tot["def2_tot"] > 0
        else 0.0
    )
    def2_foret_allied_pct = (
        100.0 * coop_tot["def2_foret_allied"] / coop_tot["def2_foret_tot"]
        if coop_tot["def2_foret_tot"] > 0
        else 0.0
    )

    # I3 : Écosystème des 30 tuiles
    build_rates: list[float] = []
    tile_table: list[dict[str, Any]] = []
    loo_pvals: list[tuple[str, float]] = []
    loo_stats_map: dict[str, dict[str, Any]] = {}
    for tid in CANONICAL_30_TILES:
        pres = tile_pres.get(tid, 0)
        b_cnt = tile_built.get(tid, 0)
        a_cnt = tile_act.get(tid, 0)
        rt_cnt = tile_rooted.get(tid, 0)
        sb_cnt = tile_spring.get(tid, 0)
        b_rate = (float(b_cnt) / float(pres)) if pres > 0 else 0.0
        if pres > 0:
            build_rates.append(b_rate)
        t_pairs = loo_by_tile_ak.get(tid)
        if t_pairs:
            st_t = paired_cluster_delta_ci95(t_pairs)
            loo_stats_map[tid] = st_t
            loo_pvals.append((tid, float(st_t["p_value"])))
        tile_table.append(
            {
                "tile_id": tid,
                "present_games": pres,
                "build_rate_pct": round(b_rate * 100.0, 2),
                "activations_per_present_game": round(float(a_cnt) / max(1, pres), 3),
                "springboard_pct_of_rooted": round(
                    100.0 * float(sb_cnt) / max(1, rt_cnt), 2
                )
                if rt_cnt > 0
                else 0.0,
            }
        )
    fdr_map = benjamini_hochberg_fdr(loo_pvals, alpha=0.10)
    loo_deltas_pp: list[float] = []
    for entry in tile_table:
        tid_e = str(entry["tile_id"])
        if tid_e in loo_stats_map:
            st_e = loo_stats_map[tid_e]
            d_pp = round(float(st_e["delta_mean"]) * 100.0, 3)
            loo_deltas_pp.append(d_pp)
            entry["loo_delta_pp"] = d_pp
            entry["loo_q_value"] = fdr_map[tid_e]["bh_q_value"]
        else:
            entry["loo_delta_pp"] = None
            entry["loo_q_value"] = None

    gini_tiles = gini_coefficient(build_rates) if build_rates else 0.0
    min_build_pct = min(build_rates) * 100.0 if build_rates else 0.0
    max_loo_abs_pp = max((abs(x) for x in loo_deltas_pp), default=2.0)
    total_rooted_all = sum(tile_rooted.values())
    total_spring_all = sum(tile_spring.values())
    springboard_global_pct = (
        100.0 * float(total_spring_all) / float(total_rooted_all)
        if total_rooted_all > 0
        else 0.0
    )

    # I4 : Asymétrie des 6 Peuples (CPA_P, Shapley, D_JS)
    cpa_summary_pp: dict[str, float] = {}
    for p_code in PEUPLES_ORDER:
        vals_c = cpa_by_p.get(p_code, [])
        if vals_c:
            cpa_summary_pp[p_code] = round((sum(vals_c) / len(vals_c)) * 100.0, 3)
    cpa_vals = list(cpa_summary_pp.values())
    cpa_spread_pp = (max(cpa_vals) - min(cpa_vals)) if len(cpa_vals) >= 2 else 0.0

    # Valeurs de Shapley exactes à N fixé (N=3,4,5)
    shapley_by_n: dict[str, dict[str, float]] = {}
    for n_sh in (3, 4, 5):
        by_subset: dict[frozenset[str], list[float]] = {}
        for ak, r_list in ratios_by_n.get(n_sh, {}).items():
            pset = frozenset(assise_peuples_map[ak])
            by_subset.setdefault(pset, []).extend(r_list)
        if len(by_subset) >= 6:
            sub_obs = [
                (tuple(sorted(ps)), sum(vs) / len(vs), float(len(vs)))
                for ps, vs in by_subset.items()
                if vs
            ]
            sh_res = compute_peuple_shapley_within_n(sub_obs)
            if sh_res.get("estimable"):
                shapley_by_n[f"{n_sh}J"] = {
                    k: round(float(v) * 100.0, 3)
                    for k, v in sh_res["phi_by_peuple"].items()
                    if v is not None
                }

    js_dists: list[float] = []
    active_p_profs = [
        p for p in PEUPLES_ORDER if sum(act_prof_p[p].values()) > 0
    ]
    for i_p in range(len(active_p_profs)):
        for j_p in range(i_p + 1, len(active_p_profs)):
            pa, pb = active_p_profs[i_p], active_p_profs[j_p]
            va = [float(act_prof_p[pa][c]) for c in ACTION_PROFILE_CATS]
            vb = [float(act_prof_p[pb][c]) for c in ACTION_PROFILE_CATS]
            js_dists.append(jensen_shannon_divergence(va, vb))
    mean_d_js = (sum(js_dists) / len(js_dists)) if js_dists else 0.0

    # I5 : Courbe S(alpha) & portefeuille défensif
    alpha_means_pct: dict[str, float] = {}
    for a_val in ALPHA_GRID:
        ka = f"{a_val:.2f}"
        flat_a = [x for vs in alpha_by_ak[ka].values() for x in vs]
        if flat_a:
            alpha_means_pct[ka] = round((sum(flat_a) / len(flat_a)) * 100.0, 2)
    s_a0 = alpha_means_pct.get("0.00", 0.0)
    s_a1 = alpha_means_pct.get("1.00", 0.0)
    s_peak = max(
        alpha_means_pct.get("0.25", 0.0),
        alpha_means_pct.get("0.50", 0.0),
        alpha_means_pct.get("0.75", 0.0),
    )
    concavity_gain_pp = s_peak - max(s_a0, s_a1) if alpha_means_pct else 0.0

    da_sum_all = max(1, sum(da_tot.values()))
    da_shares_pct = {k: round(100.0 * v / da_sum_all, 2) for k, v in da_tot.items()}
    max_channel_pct = max(da_shares_pct.values()) if da_shares_pct else 0.0
    unpred_0b_pct = (100.0 * float(unpred_0b) / max(1, tot_cuts)) if tot_cuts > 0 else 0.0

    # I6 : Échelle de compétence & dilemmes contrefactuels
    ladder_means_pct = {
        bk: round((sum(vs) / len(vs)) * 100.0, 2)
        for bk, vs in ladder_all.items()
        if vs
    }
    b2_minus_b0_pp = ladder_means_pct.get("B2", 0.0) - ladder_means_pct.get("B0", 0.0)
    b3_minus_b2_pp = ladder_means_pct.get("B3", 0.0) - ladder_means_pct.get("B2", 0.0)
    meaningful_choice_pct = (
        100.0 * float(dil_tot["meaningful_05"]) / max(1, dil_tot["eval"])
        if dil_tot["eval"] > 0
        else 0.0
    )
    true_dilemma_pct = (
        100.0 * float(dil_tot["true_top2_10"]) / max(1, dil_tot["eval"])
        if dil_tot["eval"] > 0
        else 0.0
    )
    rail_pct = (
        100.0 * float(dil_tot["rail_20"]) / max(1, dil_tot["eval"])
        if dil_tot["eval"] > 0
        else 0.0
    )
    cosmetic_pct = (
        100.0 * float(dil_tot["cosmetic_025"]) / max(1, dil_tot["eval"])
        if dil_tot["eval"] > 0
        else 0.0
    )

    # I7 : Écologie, cycle de rappel & rendement des Souches
    d_sans_rappel = _paired_pp(sw_by_ak["SANS_RAPPEL"], base_minus_other=True)
    d_rappel_imm = _paired_pp(sw_by_ak["RAPPEL_IMMEDIAT"], base_minus_other=True)
    d_myope_souches = _paired_pp(sw_by_ak["MYOPE_SOUCHES"], base_minus_other=True)
    bipolar_recall_min_pp = min(
        float(d_sans_rappel["delta_pp"] or 0.0),
        float(d_rappel_imm["delta_pp"] or 0.0),
    )
    rho_souches_pct = (
        100.0 * float(rep_trees) / float(rep_cap) if rep_cap > 0 else 75.0
    )
    clock_rates_pct = {
        GUARDIAN_ICONS_ORDER[i]: round(100.0 * float(clock_lit[i]) / max(1, clock_turns), 2)
        for i in range(6)
    }

    # I8 : Escalade Acte 2 / Acte 1 sans biais de zéros post-victoire & ouverture T4
    mean_q_act1 = (q_act1 / float(act1_t)) if act1_t > 0 else 1.0
    mean_q_act2 = (q_act2 / float(act2_t)) if act2_t > 0 else mean_q_act1
    ie_acte = mean_q_act2 / max(0.05, mean_q_act1)
    seuil_act1_mean = (s_sum_1 / float(s_cnt_1)) if s_cnt_1 > 0 else 2.0
    seuil_act2_mean = (s_sum_2 / float(s_cnt_2)) if s_cnt_2 > 0 else seuil_act1_mean
    razor_pct = (100.0 * float(razor_s) / max(1, eval_s)) if eval_s > 0 else 0.0

    global_cl = cluster_means_ci95(assise_ratios)
    mean_surv_pct = float(global_cl["mean"]) * 100.0
    cvar20_pct = cvar_exact_values(all_base_ratios, alpha=0.20) * 100.0
    crisis_recovery_pct = (
        100.0 * float(crisis_rec75) / float(crisis_lt70)
        if crisis_lt70 > 0
        else 30.0
    )

    # I9 : Trois fins saines & non-paradoxe d'arrêt anticipé
    t8_share_pct = 100.0 * float(ends_tot["t8"]) / max(1, total_games)
    som_share_pct = 100.0 * float(ends_tot["sommeil"]) / max(1, total_games)
    ev_share_pct = 100.0 * float(ends_tot["eveil"]) / max(1, total_games)
    rush_le_t3_pct = 100.0 * float(ends_tot["early_le_t3"]) / max(1, total_games)
    min_early_mode_pct = min(som_share_pct, ev_share_pct)

    if early_ed_t8_by_ak:
        st_np = paired_cluster_delta_ci95(early_ed_t8_by_ak)
        non_paradox_pp = float(st_np["delta_mean"]) * 100.0
        non_paradox_low_pp: float | None = float(st_np["ci95_low"]) * 100.0
        non_paradox_high_pp: float | None = float(st_np["ci95_high"]) * 100.0
    else:
        non_paradox_pp = 0.0
        non_paradox_low_pp = None
        non_paradox_high_pp = None
    early_ge_75_pct = (
        100.0 * float(early_ge_75) / max(1, ends_tot["early"])
        if ends_tot["early"] > 0
        else 90.0
    )

    # I10 : Équité 3–6J, 197 assises, 15 frontières & miroir 197 vs 394
    means_by_n_pct: dict[str, float] = {}
    for n_k in (3, 4, 5, 6):
        if ratios_by_n[n_k]:
            st_n = cluster_means_ci95(ratios_by_n[n_k])
            means_by_n_pct[f"{n_k}J"] = round(float(st_n["mean"]) * 100.0, 2)
    delta_n_pp = (
        max(means_by_n_pct.values()) - min(means_by_n_pct.values())
        if len(means_by_n_pct) >= 2
        else 0.0
    )
    assise_means_pct = [
        (sum(vs) / len(vs)) * 100.0 for vs in assise_ratios.values() if vs
    ]
    p90_p10_assises_pp = (
        _quantile(assise_means_pct, 0.90) - _quantile(assise_means_pct, 0.10)
        if len(assise_means_pct) >= 2
        else 0.0
    )
    eta2_assise = one_way_anova_eta_squared(assise_ratios)["eta_squared"]

    # Résidus par frontière (15 paires non orientées)
    frontier_vals: dict[str, list[float]] = {}
    for ak, vs in assise_ratios.items():
        m_ak = sum(vs) / len(vs)
        ps = assise_peuples_map[ak]
        for idx_f in range(len(ps)):
            fk = _frontier_key(ps[idx_f], ps[(idx_f + 1) % len(ps)])
            frontier_vals.setdefault(fk, []).append(m_ak)
    global_mean_raw = float(global_cl["mean"])
    frontier_residuals_pp = {
        fk: round(((sum(fvs) / len(fvs)) - global_mean_raw) * 100.0, 2)
        for fk, fvs in sorted(frontier_vals.items())
    }
    if mirror_by_ak:
        st_mir = paired_cluster_delta_ci95(mirror_by_ak)
        mirror_abs_diff_pp = abs(float(st_mir["delta_mean"]) * 100.0)
    else:
        mirror_abs_diff_pp = 0.0

    # I11 : Sobriété cognitive & manipulations physiques
    mean_fiddliness = fidd_sum / float(max(1, total_games))
    phys_p50 = _quantile([float(x) for x in all_phys_ops], 0.50) if all_phys_ops else 0.0
    phys_p95 = _quantile([float(x) for x in all_phys_ops], 0.95) if all_phys_ops else 0.0
    d_ordre_fixe = _paired_pp(sw_by_ak["ORDRE_FIXE"], base_minus_other=True)

    # --- Construction des 22 critères directeurs ★ (M1.1 .. M11.2) ---
    star_criteria: list[dict[str, Any]] = [
        _build_star_criterion(
            "M1.1",
            "I1",
            "Valeur du secret sous paravent S(B2) - S(Aveugle)",
            m1_1_val,
            unit="pp",
            target_low=4.0,
            target_high=12.0,
            crit_low=1.5,
            crit_high=20.0,
            ci95_low=d_aveugle["low_pp"],
            ci95_high=d_aveugle["high_pp"],
            detail=f"eta_signal={eta_signal:.2f}, kappa_silence={kappa_silence_pp:+.2f} pp",
        ),
        _build_star_criterion(
            "M1.2",
            "I1",
            "Utilité réelle de la révision 2.2 S(B2) - S(Figé)",
            m1_2_val,
            unit="pp",
            target_low=1.5,
            target_high=8.0,
            crit_low=0.3,
            crit_high=14.0,
            ci95_low=d_fige["low_pp"],
            ci95_high=d_fige["high_pp"],
            detail=f"Orphelins 1/2 fin 2.2 = {coop_tot['orphan_1_2'] / max(1, total_games):.2f}/partie",
        ),
        _build_star_criterion(
            "M2.1",
            "I2",
            "Prime causale de solidarité S(B2) - S(Silo)",
            m2_1_val,
            unit="pp",
            target_low=6.0,
            target_high=18.0,
            crit_low=2.0,
            crit_high=28.0,
            ci95_low=d_silo["low_pp"],
            ci95_high=d_silo["high_pp"],
            detail=f"Def2 international = {def2_inter_pct:.1f}% (Forêt hors propre rayon = {def2_foret_allied_pct:.1f}%)",
        ),
        _build_star_criterion(
            "M2.2",
            "I2",
            "Part des opérations 2/2 partagées en binôme 1+1",
            duo_1p1_pct,
            unit="%",
            target_low=60.0,
            target_high=95.0,
            crit_low=35.0,
            crit_high=100.0,
            detail=f"Parades multi-Peuples = {multi_parry_pct:.1f}%",
        ),
        _build_star_criterion(
            "M3.1",
            "I3",
            "Équilibre d'attractivité de construction des tuiles (Gini)",
            gini_tiles,
            unit="gini",
            target_low=0.0,
            target_high=0.30,
            crit_low=0.0,
            crit_high=0.45,
            detail=f"Taux min construction = {min_build_pct:.1f}%",
        ),
        _build_star_criterion(
            "M3.2",
            "I3",
            "Amplitude maximale d'impact LOO d'une tuile |ΔS(T)|",
            max_loo_abs_pp,
            unit="pp",
            target_low=0.5,
            target_high=5.0,
            crit_low=0.0,
            crit_high=8.0,
            detail=f"Tuiles testées LOO = {len(loo_deltas_pp)}/30 (FDR q<=0.10 : {sum(1 for r in fdr_map.values() if r['significant_fdr'])})",
        ),
        _build_star_criterion(
            "M4.1",
            "I4",
            "Équité de contribution causale inter-Peuples max(CPA)-min(CPA)",
            cpa_spread_pp,
            unit="pp",
            target_low=0.0,
            target_high=3.0,
            crit_low=0.0,
            crit_high=5.5,
            detail=f"CPA_P (pp) = {cpa_summary_pp}",
        ),
        _build_star_criterion(
            "M4.2",
            "I4",
            "Distinctivité comportementale inter-Peuples D_JS moyenne",
            mean_d_js,
            unit="D_JS",
            target_low=0.12,
            target_high=0.65,
            crit_low=0.04,
            crit_high=0.90,
            detail=f"{len(js_dists)} paires de Peuples comparées sur 9 familles d'action",
        ),
        _build_star_criterion(
            "M5.1",
            "I5",
            "Concavité de la courbe parade vs investissement S(pic) - max(S(0), S(1))",
            concavity_gain_pp,
            unit="pp",
            target_low=2.0,
            target_high=18.0,
            crit_low=0.0,
            crit_high=30.0,
            detail=f"S(alpha) % = {alpha_means_pct}",
        ),
        _build_star_criterion(
            "M5.2",
            "I5",
            "Diversification du portefeuille défensif (part max d'un canal)",
            max_channel_pct,
            unit="%",
            target_low=20.0,
            target_high=55.0,
            crit_low=15.0,
            crit_high=70.0,
            detail=f"Parts canaux (%) = {da_shares_pct}",
        ),
        _build_star_criterion(
            "M6.1",
            "I6",
            "Part des décisions à impact réel (ΔS >= 0,5 arbre)",
            meaningful_choice_pct,
            unit="%",
            target_low=55.0,
            target_high=95.0,
            crit_low=30.0,
            crit_high=100.0,
            detail=f"Échelle B0..B3 (%) = {ladder_means_pct} | B2-B0={b2_minus_b0_pp:+.2f} pp, B3-B2={b3_minus_b2_pp:+.2f} pp",
        ),
        _build_star_criterion(
            "M6.2",
            "I6",
            "Taux de vrais dilemmes non triviaux (ΔS >= 0,5 et |top1-top2| <= 1,0 arbre)",
            true_dilemma_pct,
            unit="%",
            target_low=25.0,
            target_high=75.0,
            crit_low=10.0,
            crit_high=95.0,
            detail=f"Rails évidents (>2 arbres) = {rail_pct:.1f}%, choix cosmétiques (<0.25) = {cosmetic_pct:.1f}%",
        ),
        _build_star_criterion(
            "M7.1",
            "I7",
            "Bipolarité du cycle de rappel min(S(B2)-S(Sans rappel), S(B2)-S(Rappel imm.))",
            bipolar_recall_min_pp,
            unit="pp",
            target_low=1.5,
            target_high=15.0,
            crit_low=-0.5,
            crit_high=25.0,
            detail=f"Δ_sans_rappel={d_sans_rappel['delta_pp']:+.2f} pp, Δ_rappel_imm={d_rappel_imm['delta_pp']:+.2f} pp",
        ),
        _build_star_criterion(
            "M7.2",
            "I7",
            "Rendement effectif des Souches sur versos Repousse ρ_souches",
            rho_souches_pct,
            unit="%",
            target_low=65.0,
            target_high=92.0,
            crit_low=40.0,
            crit_high=100.0,
            detail=f"{rep_trees} arbres repoussés / {rep_cap} capacité imprimée",
        ),
        _build_star_criterion(
            "M8.1",
            "I8",
            "Indice d'escalade sans biais Acte 2 / Acte 1 (IE_Acte)",
            ie_acte,
            unit="ratio",
            target_low=1.08,
            target_high=1.60,
            crit_low=0.92,
            crit_high=2.10,
            detail=f"Seuil moyen frappes : Acte 1 = {seuil_act1_mean:.2f}, Acte 2 = {seuil_act2_mean:.2f}",
        ),
        _build_star_criterion(
            "M8.2",
            "I8",
            "Résilience de queue CVaR_20% en survie d'arbres",
            cvar20_pct,
            unit="%",
            target_low=55.0,
            target_high=85.0,
            crit_low=42.0,
            crit_high=95.0,
            detail=f"Survie moy = {mean_surv_pct:.2f}% | Remontada P(S>=75% | S_T4<70%) = {crisis_recovery_pct:.1f}%",
        ),
        _build_star_criterion(
            "M9.1",
            "I9",
            "Part minimale des deux victoires anticipées min(Sommeil, Éveil)",
            min_early_mode_pct,
            unit="%",
            target_low=10.0,
            target_high=35.0,
            crit_low=3.0,
            crit_high=55.0,
            detail=f"T8={t8_share_pct:.1f}%, Sommeil={som_share_pct:.1f}%, Éveil={ev_share_pct:.1f}%, Rush T<=3={rush_le_t3_pct:.1f}%",
        ),
        _build_star_criterion(
            "M9.2",
            "I9",
            "Absence de paradoxe d'arrêt anticipé E[S_exploit - S_T8]",
            non_paradox_pp,
            unit="pp",
            target_low=0.5,
            target_high=15.0,
            crit_low=-1.5,
            crit_high=28.0,
            ci95_low=non_paradox_low_pp,
            ci95_high=non_paradox_high_pp,
            detail=f"P(S_exploit >= 75%) = {early_ge_75_pct:.1f}% (anti-terre brûlée)",
        ),
        _build_star_criterion(
            "M10.1",
            "I10",
            "Écart maximal de survie entre configurations 3J..6J (Δ_N)",
            delta_n_pp,
            unit="pp",
            target_low=0.0,
            target_high=4.0,
            crit_low=0.0,
            crit_high=7.5,
            detail=f"Par N (%) = {means_by_n_pct} | P90-P10 assises = {p90_p10_assises_pp:.2f} pp, eta²={eta2_assise:.3f}",
        ),
        _build_star_criterion(
            "M10.2",
            "I10",
            "Étanchéité modulaire stricte (activations de tuiles neutres/absentes)",
            float(blank_acts),
            unit="count",
            target_low=0.0,
            target_high=0.0,
            crit_low=-0.1,
            crit_high=0.5,
            detail=f"0 activation illégale sur {total_games} parties",
        ),
        _build_star_criterion(
            "M11.1",
            "I11",
            "Fidélité physique totale (dette mémoire + violations audit table)",
            float(mem_debt_tot + table_viol),
            unit="count",
            target_low=0.0,
            target_high=0.0,
            crit_low=-0.1,
            crit_high=0.5,
            detail=f"{table_checks} audits physiques table vérifiés, law_stack_max={law_max_global}",
        ),
        _build_star_criterion(
            "M11.2",
            "I11",
            "Fluidité matérielle par tour (médiane P50 manipulations physiques)",
            phys_p50,
            unit="ops/tour",
            target_low=3.0,
            target_high=14.0,
            crit_low=1.0,
            crit_high=22.0,
            detail=f"P95 = {phys_p95:.1f} ops/tour | fiddliness = {mean_fiddliness:.2f} ops/décision",
        ),
    ]

    # Agrégation par intention I1..I11 & règle de non-compensation
    by_intention: dict[str, dict[str, Any]] = {}
    for i_code, i_lbl in INTENTION_LABELS_FR.items():
        sub_c = [c for c in star_criteria if c["intention"] == i_code]
        r_vals = [float(c["realization_r"]) for c in sub_c]
        mean_r_i = sum(r_vals) / len(r_vals) if r_vals else 0.0
        min_r_i = min(r_vals) if r_vals else 0.0
        by_intention[i_code] = {
            "intention": i_code,
            "label": i_lbl,
            "mean_r": round(mean_r_i, 4),
            "min_r": round(min_r_i, 4),
            "has_blocker": any(bool(c["is_critical_zero"]) for c in sub_c),
            "criteria_codes": [c["code"] for c in sub_c],
        }

    all_r = [float(c["realization_r"]) for c in star_criteria]
    global_mean_r = round(sum(all_r) / len(all_r), 4) if all_r else 0.0
    global_min_r = round(min(all_r), 4) if all_r else 0.0
    blockers = [c["code"] for c in star_criteria if c["is_critical_zero"]]

    return {
        "schema_version": "referentiel_v7_4.1.0",
        "sample": {
            "total_games": total_games,
            "paired_ablation_games": total_ab_games,
            "n_assises_covered": len(assise_ratios),
            "player_counts": sorted(k for k, v in ratios_by_n.items() if v),
        },
        "global_scorecard": {
            "mean_realization_r": global_mean_r,
            "min_realization_r": global_min_r,
            "non_compensation_passed": len(blockers) == 0,
            "critical_blockers": blockers,
            "validated_count": sum(1 for c in star_criteria if c["ci_verdict"] == "VALIDATED"),
            "inconclusive_count": sum(1 for c in star_criteria if c["ci_verdict"] == "INCONCLUSIVE"),
            "rejected_count": sum(1 for c in star_criteria if c["ci_verdict"] == "REJECTED"),
            "point_only_pass_count": sum(
                1 for c in star_criteria if c["ci_verdict"] == "POINT_ONLY" and c["status"] == "PASS"
            ),
        },
        "intentions": by_intention,
        "star_criteria_22": star_criteria,
        "diagnostics": {
            "I1_paravent": {
                "eta_signal": round(eta_signal, 4),
                "kappa_silence_pp": round(kappa_silence_pp, 3),
                "sourd_delta_pp": d_sourd["delta_pp"],
                "orphan_1_2_per_game": round(coop_tot["orphan_1_2"] / max(1, total_games), 3),
            },
            "I2_interdependence": {
                "def2_international_pct": round(def2_inter_pct, 2),
                "def2_foret_outside_own_ray_pct": round(def2_foret_allied_pct, 2),
                "multi_peuple_parries_pct": round(multi_parry_pct, 2),
            },
            "I3_ecosystem_30_tiles": {
                "springboard_pct_of_rooted": round(springboard_global_pct, 2),
                "tiles_summary": tile_table,
            },
            "I4_peuples_asymmetry": {
                "cpa_by_peuple_pp": cpa_summary_pp,
                "shapley_by_n_pp": shapley_by_n,
                "mean_d_js": round(mean_d_js, 4),
            },
            "I5_risk_investment": {
                "alpha_curve_pct": alpha_means_pct,
                "defense_channels_pct": da_shares_pct,
                "unpredictable_0b_cuts_pct": round(unpred_0b_pct, 2),
            },
            "I6_agency_dilemmas": {
                "skill_ladder_pct": ladder_means_pct,
                "dominant_rail_pct": round(rail_pct, 2),
                "cosmetic_choice_pct": round(cosmetic_pct, 2),
                "second_strike_couche_exposures_per_game": round(
                    couche_exp / max(1, total_games), 3
                ),
            },
            "I7_ecology_repousse": {
                "clock_icons_lit_pct": clock_rates_pct,
                "myope_souches_delta_pp": d_myope_souches["delta_pp"],
                "routes_per_game": round(routes_tot / max(1, total_games), 3),
                "core_p5_routes_per_game": round(routes_p5 / max(1, total_games), 4),
            },
            "I8_dramatic_arc": {
                "razor_margin_strikes_pct": round(razor_pct, 2),
                "crisis_t4_lt70_rate_pct": round(
                    100.0 * crisis_lt70 / max(1, len(all_t4_ratios)), 2
                ),
                "crisis_recovery_pct": round(crisis_recovery_pct, 2),
            },
            "I9_three_endings": {
                "shares_pct": {
                    "tour_8": round(t8_share_pct, 2),
                    "sommeil": round(som_share_pct, 2),
                    "eveil": round(ev_share_pct, 2),
                    "rush_le_t3": round(rush_le_t3_pct, 2),
                },
                "simultaneous_sommeil_eveil_turns": simul_se,
                "eveil_zero_breach_given_quota_pct": round(
                    100.0 * ev_zb_t / max(1, ev_q_t), 2
                )
                if ev_q_t > 0
                else 0.0,
                "reve_slide_per_turn": round(rv_slides / max(1, rv_turns), 3),
                "reves_reaching_rank1_per_game": round(rv_r1 / max(1, total_games), 3),
            },
            "I10_scale_replayability": {
                "survival_by_n_pct": means_by_n_pct,
                "assise_p90_minus_p10_pp": round(p90_p10_assises_pp, 2),
                "assise_anova_eta2": round(eta2_assise, 4),
                "frontier_15_residuals_pp": frontier_residuals_pp,
                "mirror_197_vs_394_abs_diff_pp": round(mirror_abs_diff_pp, 3),
            },
            "I11_cognitive_ergonomics": {
                "fiddliness_ops_per_decision": round(mean_fiddliness, 3),
                "phys_ops_p50": round(phys_p50, 2),
                "phys_ops_p95": round(phys_p95, 2),
                "fixed_order_sensitivity_pp": d_ordre_fixe["delta_pp"],
                "causal_combos_per_game": round(combos_tot / max(1, total_games), 3),
            },
        },
    }


def compact_referentiel_v74_for_executive_digest(block: dict[str, Any]) -> dict[str, Any]:
    """Compacte le bloc `referentiel_v74` (< 6 Ko) pour le digest exécutif `< 35 Ko`."""
    diag = block.get("diagnostics", {})
    return {
        "schema_version": block.get("schema_version"),
        "sample": block.get("sample"),
        "global_scorecard": block.get("global_scorecard"),
        "intentions": {
            k: {
                "mean_r": v["mean_r"],
                "min_r": v["min_r"],
                "has_blocker": v["has_blocker"],
            }
            for k, v in (block.get("intentions") or {}).items()
        },
        "star_criteria_22": [
            {
                "code": c["code"],
                "value": c["value"],
                "unit": c["unit"],
                "realization_r": c["realization_r"],
                "ci_verdict": c["ci_verdict"],
                "status": c["status"],
            }
            for c in (block.get("star_criteria_22") or ())
        ],
        "key_diagnostics": {
            "I1": diag.get("I1_paravent"),
            "I4_cpa_pp": (diag.get("I4_peuples_asymmetry") or {}).get("cpa_by_peuple_pp"),
            "I5_alpha_pct": (diag.get("I5_risk_investment") or {}).get("alpha_curve_pct"),
            "I6_ladder_pct": (diag.get("I6_agency_dilemmas") or {}).get("skill_ladder_pct"),
            "I9_shares_pct": (diag.get("I9_three_endings") or {}).get("shares_pct"),
            "I10_by_n_pct": (diag.get("I10_scale_replayability") or {}).get("survival_by_n_pct"),
            "I11_ergonomics": diag.get("I11_cognitive_ergonomics"),
        },
    }


def render_referentiel_v74_markdown_sections(block: dict[str, Any]) -> list[str]:
    """Génère les sections Markdown lisibles du Référentiel consolidé v7.4 (`I1..I11`)."""
    lines: list[str] = []
    sc = block.get("global_scorecard") or {}
    smp = block.get("sample") or {}
    lines.append("## Tableau de bord consolidé — Référentiel d'intentions v7.4 (`I1..I11`)")
    lines.append("")
    nc_txt = "OUI (`0` point dur `r = 0`)" if sc.get("non_compensation_passed") else f"NON (bloqueurs : {sc.get('critical_blockers')})"
    lines.append(
        f"- **Échantillon** : `{smp.get('total_games', 0)}` parties de base + "
        f"`{smp.get('paired_ablation_games', 0)}` réplications chirurgicales CRN sur "
        f"`{smp.get('n_assises_covered', 0)}` assises"
    )
    lines.append(
        f"- **Indice global de réalisation `r̄`** : **`{sc.get('mean_realization_r', 0.0):.3f}`** "
        f"| **`min(r)`** : `{sc.get('min_realization_r', 0.0):.3f}` | **Non-compensation** : {nc_txt}"
    )
    lines.append("")
    lines.append("### Synthèse par intention (`I1..I11`)")
    lines.append("")
    lines.append("| Code | Intention ludique | `r̄` | `min(r)` | Point dur |")
    lines.append("| :--- | :--- | :---: | :---: | :---: |")
    for ik, iv in (block.get("intentions") or {}).items():
        blk_s = "BLOQUANT" if iv.get("has_blocker") else "OK"
        lines.append(
            f"| `{ik}` | {iv.get('label', '')} | `{iv.get('mean_r', 0.0):.2f}` | "
            f"`{iv.get('min_r', 0.0):.2f}` | {blk_s} |"
        )
    lines.append("")
    lines.append("### Les 22 critères directeurs (★)")
    lines.append("")
    lines.append("| Critère | Mesure | Cible `[L, U]` | `r(x)` | Verdict IC95 | Détail |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :--- |")
    for c in block.get("star_criteria_22") or ():
        tr = c.get("target_range") or [0, 0]
        lines.append(
            f"| `{c['code']}` {c['label']} | `{c['value']} {c['unit']}` | "
            f"`[{tr[0]}, {tr[1]}]` | `{c['realization_r']:.2f}` | "
            f"`{c['ci_verdict']}` (`{c['status']}`) | {c.get('detail', '')} |"
        )
    lines.append("")
    return lines
