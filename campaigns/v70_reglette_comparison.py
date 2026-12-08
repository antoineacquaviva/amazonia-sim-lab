"""Comparatif CRN v7.0 des 3 profils de Réglette (`PROFIL_A_V7`, `PROFIL_B_MEDIAN`, `PROFIL_C_V65`).

Produit un bloc structuré (JSON + Markdown, 0 € API LLM) évaluant sur les 197 assises
appariées à graines identiques l'ensemble des seuils cibles v7.0 :
- Dispersion inter-assises (<= 28 pts),
- Écart survie 3J <-> 6J (<= 8,7 pts),
- Pires 20 % des parties / CVaR_20% (>= 48 %),
- Avantage du bot planificateur B3 - B2 (<= 2,5 pts) + B2_OPEN - B2 et B2 - B1,
- Survie et Sommeil des 30 assises Humains sans Entités (dont focus M-H-I),
- Taux d'Éveil et part des fins au Tour 5 (par N, par A et focus {M, R, O}),
- Taux de frappes à blanc (vide + Abatteuse sur 0 Arbre) et de Ratissage,
- Manipulations physiques totales (< 537), ratio gestes/décision (< 2,56)
  et faux dilemmes Ockham > 90 % (< 19).
"""

from __future__ import annotations

import json
import math
import random
from collections.abc import Mapping, Sequence
from typing import Any

from campaigns.modular_analytics import build_v64_ockham_from_rows
from campaigns.stats_tools import (
    cvar_with_bootstrap_ci95,
    eval_threshold_with_ci95,
    paired_diff_cluster_ci95,
    t_critical_95,
)
from engine.state import ANIMAUX_SAUVAGES

__all__ = (
    "V70_DIAGNOSTIC_ERGONOMY_THRESHOLDS",
    "V70_OFFICIAL_HEART_THRESHOLDS",
    "V70_REGLETTE_LABELS",
    "V70_REGLETTE_ORDER",
    "V70_TARGET_THRESHOLDS",
    "build_v70_reglette_comparison",
    "render_v70_reglette_markdown_sections",
)

V70_REGLETTE_ORDER: tuple[str, ...] = (
    "PROFIL_A_V7",
    "PROFIL_B_MEDIAN",
    "PROFIL_C_V65",
)
REGLETTE_PROFILES: frozenset[str] = frozenset(V70_REGLETTE_ORDER)

V70_REGLETTE_LABELS: dict[str, str] = {
    "PROFIL_A_V7": "Profil A (défaut v7.0 · 1/4 Sur place · 2/5 Derrière · 3/6 Devant+)",
    "PROFIL_B_MEDIAN": "Profil B (médian · 1/4 Sur place · 2/5 Devant+ · 3/6 Derrière)",
    "PROFIL_C_V65": "Profil C (historique v6.5 · 1/4 Devant+ · 2/5 Sur place · 3/6 Derrière)",
}

# Origine des seuils cibles : ancrés sur la campagne de référence v6.5 (334 640 parties) et la charte d'équité v7.0
V70_OFFICIAL_HEART_THRESHOLDS: dict[str, dict[str, Any]] = {
    "dispersion_inter_assises_pts": {
        "op": "<=",
        "target": 28.0,
        "unit": "pts",
        "rationale": "Plafond d'écart max-min entre les 197 assises garantissant l'absence de configuration condamnée d'avance (I10).",
    },
    "gap_3j_6j_pts": {
        "op": "<=",
        "target": 8.7,
        "unit": "pts",
        "rationale": "Invariance d'échelle entre 3 et 6 joueurs (<= 1 arbre par rayon sur P5_12233, soit ~9 %, I10).",
    },
    "cvar20_pct": {
        "op": ">=",
        "target": 48.0,
        "unit": "%",
        "rationale": "Plancher de survie sur le pire quintile (CVaR 20 %) évitant les effondrements punitifs sans recours (I5/I8).",
    },
    "planner_advantage_pts": {
        "op": "<=",
        "target": 2.5,
        "unit": "pts",
        "rationale": "Garde-fou contre les exploits de temporisation multi-tours ou de calcul opaque hors portée humaine (B3 - B2).",
    },
    "mem_debt_total": {
        "op": "==",
        "target": 0,
        "unit": "dette",
        "rationale": "Invariant physique strict mem_debt == 0 : 100 % des états transitoires matérialisés sur le plateau (I11).",
    },
}

V70_DIAGNOSTIC_ERGONOMY_THRESHOLDS: dict[str, dict[str, Any]] = {
    "mean_physical_ops": {
        "op": "<",
        "target": 537.0,
        "unit": "ops",
        "rationale": "Repère d'ergonomie physique v6.5/v7.0 sur 8 tours (~67 manipulations matérielles moyennes par tour, I11).",
    },
    "ops_per_decision": {
        "op": "<",
        "target": 2.56,
        "unit": "ops/déc",
        "rationale": "Repère de complexité productive évitant les résolutions très procédurales mais pauvres en choix (D11.2).",
    },
    "faux_dilemmes_gt90": {
        "op": "<",
        "target": 19,
        "unit": "dilemmes",
        "rationale": "Rasoir d'Ockham : limite le nombre de choix internes ou d'effets choisis à > 90 % de façon univoque (I5/I11).",
    },
}

V70_TARGET_THRESHOLDS: dict[str, dict[str, Any]] = {
    **V70_OFFICIAL_HEART_THRESHOLDS,
    **V70_DIAGNOSTIC_ERGONOMY_THRESHOLDS,
}


def _row_peuples(row: Mapping[str, Any]) -> tuple[str, ...]:
    raw = str(row.get("peuples") or row.get("table_id") or "")
    parts = [p.strip().upper() for p in raw.split("-") if p.strip()]
    if parts and all(len(p) == 1 for p in parts):
        return tuple(parts)
    # Fallback pour assise_key du type "N3-HMI"
    ak = str(row.get("assise_key") or "")
    if "-" in ak:
        tail = ak.split("-", 1)[1].strip().upper()
        if tail:
            return tuple(tail)
    return tuple(parts)


def _row_assise_key(row: Mapping[str, Any]) -> str:
    ak = str(row.get("assise_key") or "").strip()
    if ak:
        return ak
    return str(row.get("table_id") or row.get("peuples") or "").strip()


def _row_reglette_profile(row: Mapping[str, Any]) -> str | None:
    rp = str(row.get("reglette_profile") or "").strip().upper()
    if rp in REGLETTE_PROFILES:
        return rp
    vid = str(row.get("variant_id") or "").strip().upper()
    if vid in REGLETTE_PROFILES:
        return vid
    for prof in V70_REGLETTE_ORDER:
        if vid.endswith(f"__{prof}"):
            return prof
    return None


def _row_n_animaux(row: Mapping[str, Any]) -> int:
    val = row.get("n_animaux_sauvages")
    if val is not None:
        return int(val)
    return sum(1 for p in _row_peuples(row) if p in ANIMAUX_SAUVAGES)


def _parse_bp_list(raw: Any) -> list[float]:
    if not raw:
        return []
    try:
        vals = json.loads(str(raw))
    except (ValueError, TypeError):
        return []
    if not isinstance(vals, list):
        return []
    return [float(x) / 10000.0 for x in vals]


def _row_bp_hist(r: Mapping[str, Any]) -> dict[int, int]:
    """Extrait l'histogramme exact en points de base d'une cellule sans jamais fabriquer de variance nulle."""
    out: dict[int, int] = {}
    raw_hist = r.get("ratio_bp_counts_json")
    if raw_hist:
        try:
            parsed = json.loads(str(raw_hist))
        except (ValueError, TypeError):
            parsed = None
        if isinstance(parsed, dict) and parsed:
            for k_bp, cnt in parsed.items():
                c_int = int(cnt)
                if c_int > 0:
                    bp_i = int(k_bp)
                    out[bp_i] = out.get(bp_i, 0) + c_int
            if out:
                return out
    vals = _parse_bp_list(r.get("rep_ratios_bp_json"))
    for v in vals:
        bp_i = round(v * 10000)
        out[bp_i] = out.get(bp_i, 0) + 1
    return out


def _quantile_from_bp_hist(hist: Mapping[int, int], q: float = 0.20) -> float | None:
    """Quantile empirique exact (en ratio 0..1) depuis un histogramme de ratios en points de base."""
    ordered = [(int(bp), int(cnt)) for bp, cnt in sorted(hist.items()) if int(cnt) > 0]
    total = sum(cnt for _, cnt in ordered)
    if total <= 0:
        return None
    target = q * total
    cum = 0
    for idx, (bp, cnt) in enumerate(ordered):
        cum += cnt
        if cum > target + 1e-12:
            return bp / 10000.0
        if abs(cum - target) <= 1e-12:
            if idx + 1 < len(ordered):
                return 0.5 * (bp + ordered[idx + 1][0]) / 10000.0
            return bp / 10000.0
    return ordered[-1][0] / 10000.0


def _extract_clusters_and_cvar(
    rows: Sequence[Mapping[str, Any]],
    *,
    seed: int,
    n_boot: int = 250,
) -> dict[str, Any]:
    by_cluster: dict[str, dict[int, int]] = {}
    pooled_hist: dict[int, int] = {}
    for r in rows:
        row_h = _row_bp_hist(r)
        if not row_h:
            continue
        ck = _row_assise_key(r)
        bucket = by_cluster.setdefault(ck, {})
        for bp_i, c_int in row_h.items():
            bucket[bp_i] = bucket.get(bp_i, 0) + c_int
            pooled_hist[bp_i] = pooled_hist.get(bp_i, 0) + c_int
    clusters = [h for h in by_cluster.values() if h]
    if not clusters:
        return {
            "cvar20_ratio": None,
            "cvar20_pct": None,
            "p20_pct": None,
            "ci95_low_pct": None,
            "ci95_high_pct": None,
        }
    res = cvar_with_bootstrap_ci95(clusters, alpha=0.20, n_boot=n_boot, seed=seed)
    est = res.get("cvar")
    lo = res.get("ci95_low")
    hi = res.get("ci95_high")
    p20_ratio = _quantile_from_bp_hist(pooled_hist, q=0.20)
    return {
        "cvar20_ratio": round(float(est), 4) if est is not None else None,
        "cvar20_pct": round(float(est) * 100.0, 2) if est is not None else None,
        "p20_pct": round(float(p20_ratio) * 100.0, 2) if p20_ratio is not None else None,
        "ci95_low_pct": round(float(lo) * 100.0, 2) if lo is not None else None,
        "ci95_high_pct": round(float(hi) * 100.0, 2) if hi is not None else None,
    }


def _compute_assise_dispersion(
    rows: Sequence[Mapping[str, Any]],
    *,
    seed: int,
    n_boot: int = 200,
) -> tuple[float | None, dict[str, Any]]:
    """Calcule la dispersion inter-assises brute, rétrécie Empirical-Bayes (James-Stein) et son IC95 bootstrap."""
    assise_sums: dict[str, tuple[float, int]] = {}
    assise_samples: dict[str, list[float]] = {}
    for r in rows:
        ak = _row_assise_key(r)
        ng = int(r.get("n_games") or 0)
        if ng <= 0:
            continue
        sr = float(r.get("sum_ratio_arbres") or 0.0)
        prev_s, prev_n = assise_sums.get(ak, (0.0, 0))
        assise_sums[ak] = (prev_s + sr, prev_n + ng)
        row_h = _row_bp_hist(r)
        if row_h:
            samp = assise_samples.setdefault(ak, [])
            for bp_i, c_int in sorted(row_h.items()):
                samp.extend([bp_i / 10000.0] * c_int)

    assise_means = {ak: (s / n) for ak, (s, n) in assise_sums.items() if n > 0}
    k_assises = len(assise_means)
    if k_assises < 2:
        return None, {
            "n_assises": k_assises,
            "dispersion_inter_assises_pts": None,
            "shrinkage_dispersion_pts": None,
            "true_inter_assises_std_pts": None,
            "dispersion_ci95_low_pts": None,
            "dispersion_ci95_high_pts": None,
            "estimable_within_noise": False,
            "worst_assise": None,
            "best_assise": None,
        }

    worst_ak = min(assise_means, key=lambda k: assise_means[k])
    best_ak = max(assise_means, key=lambda k: assise_means[k])
    disp_pts = round((assise_means[best_ak] - assise_means[worst_ak]) * 100.0, 2)

    # Estimation du bruit d'échantillonnage intra-assise si des réplications >= 2 existent
    ss_within = 0.0
    df_within = 0
    for ak, vals in assise_samples.items():
        if len(vals) >= 2:
            m_k = sum(vals) / len(vals)
            ss_within += sum((x - m_k) ** 2 for x in vals)
            df_within += len(vals) - 1

    shrink_pts: float | None = None
    true_std_pts: float | None = None
    ci_lo_pts: float | None = None
    ci_hi_pts: float | None = None
    estimable_noise = df_within > 0 and len(assise_samples) == k_assises

    if estimable_noise:
        sigma2_within = ss_within / df_within
        ordered_keys = sorted(assise_means)
        grand_mean = sum(assise_means[k] for k in ordered_keys) / k_assises
        s2_between = sum((assise_means[k] - grand_mean) ** 2 for k in ordered_keys) / (
            k_assises - 1
        )
        v_by_k = {
            k: sigma2_within / max(1, assise_sums[k][1])
            for k in ordered_keys
        }
        mean_v = sum(v_by_k.values()) / k_assises
        tau2 = max(0.0, s2_between - mean_v)
        true_std_pts = round(math.sqrt(tau2) * 100.0, 2)

        eb_means = {
            k: grand_mean
            + ((tau2 / (tau2 + v_by_k[k])) if (tau2 + v_by_k[k]) > 1e-15 else 0.0)
            * (assise_means[k] - grand_mean)
            for k in ordered_keys
        }
        shrink_pts = round((max(eb_means.values()) - min(eb_means.values())) * 100.0, 2)

        rng = random.Random(seed)
        boot_ranges: list[float] = []
        sample_tuples = [tuple(assise_samples[k]) for k in ordered_keys]
        for _ in range(n_boot):
            b_min = 1.0
            b_max = 0.0
            for tup in sample_tuples:
                n_k = len(tup)
                m_b = (sum(rng.choices(tup, k=n_k)) / n_k) if n_k > 1 else tup[0]
                b_min = min(b_min, m_b)
                b_max = max(b_max, m_b)
            boot_ranges.append((b_max - b_min) * 100.0)
        boot_ranges.sort()
        lo_idx = max(0, min(len(boot_ranges) - 1, math.floor(0.025 * (len(boot_ranges) - 1))))
        hi_idx = max(0, min(len(boot_ranges) - 1, math.ceil(0.975 * (len(boot_ranges) - 1))))
        ci_lo_pts = round(boot_ranges[lo_idx], 2)
        ci_hi_pts = round(boot_ranges[hi_idx], 2)

    return disp_pts, {
        "n_assises": k_assises,
        "dispersion_inter_assises_pts": disp_pts,
        "shrinkage_dispersion_pts": shrink_pts,
        "true_inter_assises_std_pts": true_std_pts,
        "dispersion_ci95_low_pts": ci_lo_pts,
        "dispersion_ci95_high_pts": ci_hi_pts,
        "estimable_within_noise": estimable_noise,
        "worst_assise": {
            "assise_key": worst_ak,
            "pct_arbres": round(assise_means[worst_ak] * 100.0, 2),
        },
        "best_assise": {
            "assise_key": best_ak,
            "pct_arbres": round(assise_means[best_ak] * 100.0, 2),
        },
    }


def _agg_basic_slice(
    rows: Sequence[Mapping[str, Any]],
    *,
    seed: int = 20261130,
    with_cvar: bool = False,
) -> dict[str, Any]:
    n_games = sum(int(r.get("n_games") or 0) for r in rows)
    if n_games <= 0:
        return {"n_games": 0, "n_assises": 0}

    assises = {_row_assise_key(r) for r in rows if int(r.get("n_games") or 0) > 0}
    sum_ratio = sum(float(r.get("sum_ratio_arbres") or 0.0) for r in rows)
    has_act1 = any(r.get("sum_ratio_arbres_end_act1") is not None for r in rows)
    sum_ratio_act1 = (
        sum(float(r.get("sum_ratio_arbres_end_act1") or 0.0) for r in rows)
        if has_act1
        else None
    )
    sum_tours = sum(int(r.get("sum_tours") or 0) for r in rows)
    cnt_t8 = sum(int(r.get("count_tour_8") or 0) for r in rows)
    cnt_som = sum(int(r.get("count_reve_rang_1") or 0) for r in rows)
    cnt_eveil = sum(int(r.get("count_reveil_gardiens") or 0) for r in rows)
    cnt_som_t5 = sum(int(r.get("sommeil_t5") or 0) for r in rows)
    cnt_eveil_t5 = sum(int(r.get("eveil_t5") or 0) for r in rows)
    cnt_end_t5_raw = sum(int(r.get("count_end_t5") or 0) for r in rows)
    cnt_end_t5 = cnt_end_t5_raw if cnt_end_t5_raw > 0 else (cnt_som_t5 + cnt_eveil_t5)

    sum_strikes = sum(int(r.get("sum_strike_count") or 0) for r in rows)
    sum_void = sum(int(r.get("sum_void_strikes") or 0) for r in rows)
    sum_ab0 = sum(int(r.get("sum_abatteuse_zero_tree_strikes") or 0) for r in rows)
    total_strike_attempts = sum_strikes + sum_void
    total_blank = sum_void + sum_ab0

    games_rat = sum(int(r.get("games_with_ratissage") or 0) for r in rows)
    sum_first_rat = sum(int(r.get("sum_first_ratissage_tour") or 0) for r in rows)
    sum_rat_entries = sum(int(r.get("sum_ok_ratissage_entries_6_3") or 0) for r in rows)
    sum_rat_acts = sum(int(r.get("sum_ok_ratissage_activations") or 0) for r in rows)

    sum_ops = sum(int(r.get("sum_physical_ops") or 0) for r in rows)
    sum_dec = sum(int(r.get("sum_player_decisions") or 0) for r in rows)
    sum_mem = sum(int(r.get("sum_mem_debt") or 0) for r in rows)
    sum_depot = sum(int(r.get("sum_depot_activations") or 0) for r in rows)
    sum_accalmie = sum(int(r.get("sum_piege_accalmie_placed") or 0) for r in rows)

    out: dict[str, Any] = {
        "n_games": n_games,
        "n_assises": len(assises),
        "mean_ratio_arbres": round(sum_ratio / n_games, 4),
        "pct_arbres": round(sum_ratio * 100.0 / n_games, 2),
        "mean_survival_end_act1_pct": (
            round(sum_ratio_act1 * 100.0 / n_games, 2)
            if sum_ratio_act1 is not None
            else None
        ),
        "mean_tours": round(sum_tours / n_games, 2) if sum_tours > 0 else None,
        "pct_tour_8": round(cnt_t8 * 100.0 / n_games, 2),
        "pct_sommeil": round(cnt_som * 100.0 / n_games, 2),
        "pct_eveil": round(cnt_eveil * 100.0 / n_games, 2),
        "pct_end_t5": round(cnt_end_t5 * 100.0 / n_games, 2),
        "pct_eveil_t5": round(cnt_eveil_t5 * 100.0 / n_games, 2),
        "pct_sommeil_t5": round(cnt_som_t5 * 100.0 / n_games, 2),
        "total_strike_attempts": total_strike_attempts,
        "pct_blank_strikes_total": (
            round(total_blank * 100.0 / total_strike_attempts, 2)
            if total_strike_attempts > 0
            else None
        ),
        "pct_void_strikes": (
            round(sum_void * 100.0 / total_strike_attempts, 2)
            if total_strike_attempts > 0
            else None
        ),
        "pct_abatteuse_zero_tree_strikes": (
            round(sum_ab0 * 100.0 / total_strike_attempts, 2)
            if total_strike_attempts > 0
            else None
        ),
        "mean_void_strikes_per_game": round(sum_void / n_games, 3),
        "mean_abatteuse_zero_tree_per_game": round(sum_ab0 / n_games, 3),
        "pct_games_with_ratissage": round(games_rat * 100.0 / n_games, 2),
        "mean_first_ratissage_tour": (
            round(sum_first_rat / games_rat, 2) if games_rat > 0 else None
        ),
        "mean_ratissage_entries_per_game": round(sum_rat_entries / n_games, 3),
        "mean_ratissage_activations_per_game": round(sum_rat_acts / n_games, 3),
        "mean_physical_ops": round(sum_ops / n_games, 2),
        "mean_player_decisions": round(sum_dec / n_games, 2),
        "ops_per_decision": round(sum_ops / sum_dec, 3) if sum_dec > 0 else None,
        "mean_depot_activations_per_game": round(sum_depot / n_games, 3),
        "mean_piege_accalmie_per_game": round(sum_accalmie / n_games, 3),
        "mem_debt_total": sum_mem,
    }
    if with_cvar:
        out.update(_extract_clusters_and_cvar(rows, seed=seed))
    return out


def _paired_diff_between_row_sets(
    rows_a: Sequence[Mapping[str, Any]],
    rows_b: Sequence[Mapping[str, Any]],
) -> dict[str, Any] | None:
    """Calcule la différence appariée CRN `(A - B)` en points de survie groupée par assise."""
    reps_a: dict[tuple[str, int, int], list[float]] = {}
    reps_b: dict[tuple[str, int, int], list[float]] = {}
    agg_a: dict[tuple[str, int, int], tuple[int, float]] = {}
    agg_b: dict[tuple[str, int, int], tuple[int, float]] = {}

    for r in rows_a:
        key = (_row_assise_key(r), int(r.get("exp_seed") or 0), int(r.get("rep_start") or 0))
        vals = _parse_bp_list(r.get("rep_ratios_bp_json"))
        if vals:
            reps_a[key] = vals
        ng = int(r.get("n_games") or 0)
        if ng > 0:
            agg_a[key] = (ng, float(r.get("sum_ratio_arbres") or 0.0))

    for r in rows_b:
        key = (_row_assise_key(r), int(r.get("exp_seed") or 0), int(r.get("rep_start") or 0))
        vals = _parse_bp_list(r.get("rep_ratios_bp_json"))
        if vals:
            reps_b[key] = vals
        ng = int(r.get("n_games") or 0)
        if ng > 0:
            agg_b[key] = (ng, float(r.get("sum_ratio_arbres") or 0.0))

    common_rep_keys = sorted(set(reps_a.keys()) & set(reps_b.keys()))
    diffs_by_assise: dict[str, list[float]] = {}
    total_pairs = 0
    pairing_level = "game_crn"

    if common_rep_keys:
        for key in common_rep_keys:
            va = reps_a[key]
            vb = reps_b[key]
            m = min(len(va), len(vb))
            if m <= 0:
                continue
            ak = key[0]
            bucket = diffs_by_assise.setdefault(ak, [])
            for i in range(m):
                bucket.append(va[i] - vb[i])
            total_pairs += m
    else:
        # Repli agrégé par assise (uniquement si les vecteurs par réplication sont absents) :
        # pondération par moyenne d'assise sans dupliquer artificiellement de fausses parties.
        common_agg_keys = sorted(set(agg_a.keys()) & set(agg_b.keys()))
        if not common_agg_keys:
            return None
        pairing_level = "assise_mean"
        by_ak_a: dict[str, tuple[int, float]] = {}
        by_ak_b: dict[str, tuple[int, float]] = {}
        for key in common_agg_keys:
            na, sa = agg_a[key]
            nb, sb = agg_b[key]
            ak = key[0]
            pa_n, pa_s = by_ak_a.get(ak, (0, 0.0))
            pb_n, pb_s = by_ak_b.get(ak, (0, 0.0))
            by_ak_a[ak] = (pa_n + na, pa_s + sa)
            by_ak_b[ak] = (pb_n + nb, pb_s + sb)
        for ak in sorted(by_ak_a):
            na, sa = by_ak_a[ak]
            nb, sb = by_ak_b[ak]
            if na > 0 and nb > 0:
                diffs_by_assise[ak] = [(sa / na) - (sb / nb)]
                total_pairs += min(na, nb)

    if not diffs_by_assise or total_pairs <= 0:
        return None
    stats = paired_diff_cluster_ci95(diffs_by_assise)
    delta_mean = float(stats.get("mean_delta") or 0.0)
    ci_lo = stats.get("ci95_low")
    ci_hi = stats.get("ci95_high")
    return {
        "pairing_level": pairing_level,
        "n_paired_assises": int(stats.get("n_tables") or len(diffs_by_assise)),
        "n_paired_games": total_pairs if pairing_level == "assise_mean" else int(stats.get("n_pairs") or total_pairs),
        "delta_ratio_pts": round(delta_mean * 100.0, 2),
        "ci95_low_pts": round(float(ci_lo) * 100.0, 2) if ci_lo is not None else None,
        "ci95_high_pts": round(float(ci_hi) * 100.0, 2) if ci_hi is not None else None,
    }


def _eval_threshold(value: float | None, spec: Mapping[str, Any]) -> str:
    if value is None:
        return "NA"
    op = str(spec["op"])
    target = float(spec["target"])
    v = float(value)
    if op == "<=":
        ok = v <= target
    elif op == "<":
        ok = v < target
    elif op == ">=":
        ok = v >= target
    elif op == "==":
        ok = v == target
    else:
        return "NA"
    return "PASS" if ok else "FAIL"


def build_v70_reglette_comparison(
    cell_rows: Sequence[Mapping[str, Any]],
    *,
    seed: int = 20261130,
) -> dict[str, Any] | None:
    """Construit le tableau de bord comparatif CRN des profils de Réglette v7.0."""
    by_profile: dict[str, list[Mapping[str, Any]]] = {}
    for r in cell_rows:
        if int(r.get("n_games") or 0) <= 0:
            continue
        rp = _row_reglette_profile(r)
        if rp is None:
            continue
        by_profile.setdefault(rp, []).append(r)

    if not by_profile:
        return None

    ordered_profiles = [p for p in V70_REGLETTE_ORDER if p in by_profile] + [
        p for p in sorted(by_profile) if p not in V70_REGLETTE_ORDER
    ]

    all_bots = sorted({str(r.get("bot") or "") for r in cell_rows if r.get("bot")})
    ref_bot = "B2" if "B2" in all_bots else (all_bots[0] if all_bots else "")

    profiles_out: dict[str, Any] = {}
    for p_idx, prof in enumerate(ordered_profiles):
        p_rows = by_profile[prof]
        ref_rows = [r for r in p_rows if str(r.get("bot") or "") == ref_bot] if ref_bot else p_rows
        if not ref_rows:
            ref_rows = p_rows

        global_ref = _agg_basic_slice(ref_rows, seed=seed + 31 * (p_idx + 1), with_cvar=True)

        # 1. Dispersion inter-assises brute, Empirical-Bayes rétrécie & IC95 bootstrap (sur ref_bot)
        disp_pts, disp_block = _compute_assise_dispersion(
            ref_rows, seed=seed + 71 * (p_idx + 1)
        )

        # 2. Ventilation par N (3J..6J) & écart 3J <-> 6J (avec erreur-type et IC95)
        by_n: dict[str, dict[str, Any]] = {}
        rows_by_n: dict[int, list[Mapping[str, Any]]] = {}
        for n_pl in (3, 4, 5, 6):
            sub_n = [r for r in ref_rows if int(r.get("n_players") or 0) == n_pl]
            if sub_n:
                rows_by_n[n_pl] = sub_n
                by_n[f"{n_pl}J"] = _agg_basic_slice(sub_n, with_cvar=False)
        gap_3j_6j_pts: float | None = None
        signed_6j_minus_3j_pts: float | None = None
        gap_3j_6j_ci_lo_pts: float | None = None
        gap_3j_6j_ci_hi_pts: float | None = None
        if "3J" in by_n and "6J" in by_n:
            r3 = float(by_n["3J"]["mean_ratio_arbres"])
            r6 = float(by_n["6J"]["mean_ratio_arbres"])
            signed_6j_minus_3j_pts = round((r6 - r3) * 100.0, 2)
            gap_3j_6j_pts = round(abs(r6 - r3) * 100.0, 2)

            def _mean_se_slice(sub_rows: Sequence[Mapping[str, Any]]) -> tuple[float | None, int]:
                by_ak: dict[str, tuple[float, int]] = {}
                samples_all: list[float] = []
                for rr in sub_rows:
                    ng_r = int(rr.get("n_games") or 0)
                    if ng_r <= 0:
                        continue
                    ak_r = _row_assise_key(rr)
                    ps, pn = by_ak.get(ak_r, (0.0, 0))
                    by_ak[ak_r] = (ps + float(rr.get("sum_ratio_arbres") or 0.0), pn + ng_r)
                    rh = _row_bp_hist(rr)
                    for bp_k, cnt_k in sorted(rh.items()):
                        samples_all.extend([bp_k / 10000.0] * cnt_k)
                if len(by_ak) >= 2:
                    tot_n = sum(pn for _, pn in by_ak.values())
                    m_w = sum(ps for ps, _ in by_ak.values()) / max(1, tot_n)
                    g_c = len(by_ak)
                    var_c = (g_c / (g_c - 1)) * sum(
                        ((ps - pn * m_w) ** 2) for ps, pn in by_ak.values()
                    ) / float(max(1, tot_n * tot_n))
                    return math.sqrt(max(0.0, var_c)), g_c - 1
                if len(samples_all) >= 2:
                    m_s = sum(samples_all) / len(samples_all)
                    v_s = sum((x - m_s) ** 2 for x in samples_all) / (len(samples_all) - 1)
                    return math.sqrt(max(0.0, v_s / len(samples_all))), len(samples_all) - 1
                return None, 0

            se3, df3 = _mean_se_slice(rows_by_n.get(3, ()))
            se6, df6 = _mean_se_slice(rows_by_n.get(6, ()))
            if se3 is not None and se6 is not None:
                se_diff_pts = math.sqrt(se3 * se3 + se6 * se6) * 100.0
                df_eff = max(1, min(df3, df6))
                half_g = t_critical_95(df_eff) * se_diff_pts
                s_lo = (r6 - r3) * 100.0 - half_g
                s_hi = (r6 - r3) * 100.0 + half_g
                gap_3j_6j_ci_lo_pts = round(
                    min(abs(s_lo), abs(s_hi)) if (s_lo * s_hi > 0.0) else 0.0,
                    2,
                )
                gap_3j_6j_ci_hi_pts = round(max(abs(s_lo), abs(s_hi)), 2)

        # 3. Ventilation par A (0..3 Animaux Sauvages)
        by_a: dict[str, dict[str, Any]] = {}
        for a_cnt in (0, 1, 2, 3):
            sub_a = [r for r in ref_rows if _row_n_animaux(r) == a_cnt]
            if sub_a:
                by_a[f"A={a_cnt}"] = _agg_basic_slice(sub_a, with_cvar=False)

        # 4. Focus {M, R, O} (N3-MRO)
        mro_rows = [r for r in ref_rows if set(_row_peuples(r)) == {"M", "R", "O"}]
        focus_mro = (
            _agg_basic_slice(mro_rows, seed=seed + 101 + p_idx, with_cvar=True)
            if mro_rows
            else None
        )

        # 5. 30 assises Humains sans Entités & focus M-H-I (N3-HMI)
        h_no_e_rows = [
            r for r in ref_rows if ("H" in _row_peuples(r) and "E" not in _row_peuples(r))
        ]
        h_no_e_block = (
            _agg_basic_slice(h_no_e_rows, seed=seed + 201 + p_idx, with_cvar=True)
            if h_no_e_rows
            else None
        )
        mhi_rows = [r for r in ref_rows if set(_row_peuples(r)) == {"M", "H", "I"}]
        focus_mhi = (
            _agg_basic_slice(mhi_rows, seed=seed + 301 + p_idx, with_cvar=True)
            if mhi_rows
            else None
        )

        # 6. Échelle par bot & avantage du bot planificateur (strictement B3 - B2 ; B2_OPEN - B2 et B2 - B1 séparés)
        by_bot: dict[str, dict[str, Any]] = {}
        rows_by_bot: dict[str, list[Mapping[str, Any]]] = {}
        for b_name in all_bots:
            b_sub = [r for r in p_rows if str(r.get("bot") or "") == b_name]
            if b_sub:
                rows_by_bot[b_name] = b_sub
                by_bot[b_name] = _agg_basic_slice(
                    b_sub, seed=seed + 401 + p_idx, with_cvar=(b_name == ref_bot)
                )

        b3_vs_b2 = (
            _paired_diff_between_row_sets(rows_by_bot["B3"], rows_by_bot["B2"])
            if ("B3" in rows_by_bot and "B2" in rows_by_bot)
            else None
        )
        b2_open_vs_b2 = (
            _paired_diff_between_row_sets(rows_by_bot["B2_OPEN"], rows_by_bot["B2"])
            if ("B2_OPEN" in rows_by_bot and "B2" in rows_by_bot)
            else None
        )
        b2_vs_b1 = (
            _paired_diff_between_row_sets(rows_by_bot["B2"], rows_by_bot["B1"])
            if ("B2" in rows_by_bot and "B1" in rows_by_bot)
            else None
        )
        planner_pair = "B3_minus_B2" if b3_vs_b2 is not None else None
        planner_adv_pts = b3_vs_b2["delta_ratio_pts"] if b3_vs_b2 is not None else None

        # 7. Faux dilemmes Ockham > 90 % par profil (sur ref_rows, ou p_rows si absent)
        ock_block = build_v64_ockham_from_rows([dict(r) for r in ref_rows])
        if ock_block is None:
            ock_block = build_v64_ockham_from_rows([dict(r) for r in p_rows])
        if ock_block is not None:
            flagged = ock_block.get("flagged_false_dilemmas") or {}
            faux_dilemmes_gt90: int | None = int(flagged.get("total_flagged") or 0)
            faux_dilemmes_list = list(flagged.get("internal") or []) + list(
                flagged.get("tile_effects") or []
            )
        else:
            faux_dilemmes_gt90 = None
            faux_dilemmes_list = []

        # 8. Scorecard des seuils officiels du Cœur v7.0 vs indicateurs diagnostiques d'ergonomie (avec verdict IC95 3 états)
        scorecard_values: dict[str, float | int | None] = {
            "dispersion_inter_assises_pts": disp_pts,
            "gap_3j_6j_pts": gap_3j_6j_pts,
            "cvar20_pct": global_ref.get("cvar20_pct"),
            "planner_advantage_pts": planner_adv_pts,
            "mean_physical_ops": global_ref.get("mean_physical_ops"),
            "ops_per_decision": global_ref.get("ops_per_decision"),
            "faux_dilemmes_gt90": faux_dilemmes_gt90,
            "mem_debt_total": global_ref.get("mem_debt_total"),
        }
        scorecard_ci95: dict[str, tuple[float | None, float | None]] = {
            "dispersion_inter_assises_pts": (
                disp_block.get("dispersion_ci95_low_pts"),
                disp_block.get("dispersion_ci95_high_pts"),
            ),
            "gap_3j_6j_pts": (gap_3j_6j_ci_lo_pts, gap_3j_6j_ci_hi_pts),
            "cvar20_pct": (
                global_ref.get("ci95_low_pct"),
                global_ref.get("ci95_high_pct"),
            ),
            "planner_advantage_pts": (
                b3_vs_b2.get("ci95_low_pts") if b3_vs_b2 is not None else None,
                b3_vs_b2.get("ci95_high_pts") if b3_vs_b2 is not None else None,
            ),
        }
        thresholds_check: dict[str, dict[str, Any]] = {}
        official_heart_check: dict[str, dict[str, Any]] = {}
        diag_ergonomy_check: dict[str, dict[str, Any]] = {}
        n_pass = 0
        n_fail = 0
        n_heart_pass = 0
        n_heart_fail = 0
        n_heart_validated = 0
        n_heart_inconclusive = 0
        n_heart_rejected = 0
        for k_thr, spec in V70_TARGET_THRESHOLDS.items():
            val = scorecard_values[k_thr]
            st = _eval_threshold(val, spec)
            ci_lo_k, ci_hi_k = scorecard_ci95.get(k_thr, (None, None))
            ci_eval = eval_threshold_with_ci95(
                float(val) if val is not None else None,
                spec,
                ci95_low=ci_lo_k,
                ci95_high=ci_hi_k,
            )
            is_official = k_thr in V70_OFFICIAL_HEART_THRESHOLDS
            entry = {
                "value": val,
                "op": spec["op"],
                "target": spec["target"],
                "unit": spec["unit"],
                "status": st,
                "ci_verdict": ci_eval["ci_verdict"],
                "ci95_low": ci_eval["ci95_low"],
                "ci95_high": ci_eval["ci95_high"],
                "rationale": spec.get("rationale", ""),
                "category": "official_heart" if is_official else "diagnostic_ergonomy",
            }
            thresholds_check[k_thr] = entry
            if st == "PASS":
                n_pass += 1
                if is_official:
                    n_heart_pass += 1
            elif st == "FAIL":
                n_fail += 1
                if is_official:
                    n_heart_fail += 1
            if is_official:
                if ci_eval["ci_verdict"] == "VALIDATED":
                    n_heart_validated += 1
                elif ci_eval["ci_verdict"] == "INCONCLUSIVE":
                    n_heart_inconclusive += 1
                elif ci_eval["ci_verdict"] == "REJECTED":
                    n_heart_rejected += 1
                official_heart_check[k_thr] = entry
            else:
                diag_ergonomy_check[k_thr] = entry

        profiles_out[prof] = {
            "label": V70_REGLETTE_LABELS.get(prof, prof),
            "reference_bot": ref_bot,
            "global_ref_bot": global_ref,
            "dispersion": disp_block,
            "gap_3j_6j_pts": gap_3j_6j_pts,
            "gap_3j_6j_ci95_low_pts": gap_3j_6j_ci_lo_pts,
            "gap_3j_6j_ci95_high_pts": gap_3j_6j_ci_hi_pts,
            "signed_6j_minus_3j_pts": signed_6j_minus_3j_pts,
            "by_n_players_ref_bot": by_n,
            "by_n_animaux_ref_bot": by_a,
            "focus_mro_ref_bot": focus_mro,
            "humains_sans_entites_30_ref_bot": h_no_e_block,
            "focus_mhi_ref_bot": focus_mhi,
            "by_bot": by_bot,
            "planner_advantage": {
                "evaluated_pair": planner_pair,
                "evaluated_delta_pts": planner_adv_pts,
                "b3_minus_b2": b3_vs_b2,
                "b2_open_minus_b2": b2_open_vs_b2,
                "b2_minus_b1": b2_vs_b1,
            },
            "ockham_gt90": {
                "faux_dilemmes_gt90_count": faux_dilemmes_gt90,
                "flagged_keys": faux_dilemmes_list[:25],
            },
            "official_heart_thresholds": {
                "checks": official_heart_check,
                "summary": {
                    "pass": n_heart_pass,
                    "fail": n_heart_fail,
                    "validated_ci95": n_heart_validated,
                    "inconclusive_ci95": n_heart_inconclusive,
                    "rejected_ci95": n_heart_rejected,
                },
            },
            "diagnostic_ergonomy_indicators": {
                "checks": diag_ergonomy_check,
                "observables": {
                    "p20_pct": global_ref.get("p20_pct"),
                    "mean_survival_end_act1_pct": global_ref.get("mean_survival_end_act1_pct"),
                    "shrinkage_dispersion_pts": disp_block.get("shrinkage_dispersion_pts"),
                    "pct_blank_strikes_total": global_ref.get("pct_blank_strikes_total"),
                    "pct_games_with_ratissage": global_ref.get("pct_games_with_ratissage"),
                },
            },
            "thresholds_check": thresholds_check,
            "thresholds_summary": {"pass": n_pass, "fail": n_fail},
        }

    # 9. Comparaisons appariées CRN entre profils (sur ref_bot)
    crn_pairs: dict[str, Any] = {}
    pair_specs = (
        ("PROFIL_A_V7", "PROFIL_C_V65"),
        ("PROFIL_B_MEDIAN", "PROFIL_C_V65"),
        ("PROFIL_A_V7", "PROFIL_B_MEDIAN"),
    )
    for pa, pb in pair_specs:
        if pa not in by_profile or pb not in by_profile:
            continue
        ra = [r for r in by_profile[pa] if str(r.get("bot") or "") == ref_bot] or by_profile[pa]
        rb = [r for r in by_profile[pb] if str(r.get("bot") or "") == ref_bot] or by_profile[pb]
        pd = _paired_diff_between_row_sets(ra, rb)
        if pd is None:
            continue
        ga = profiles_out[pa]["global_ref_bot"]
        gb = profiles_out[pb]["global_ref_bot"]

        def _sub(
            k: str,
            src_a: Mapping[str, Any] = ga,
            src_b: Mapping[str, Any] = gb,
        ) -> float | None:
            va = src_a.get(k)
            vb = src_b.get(k)
            if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                return round(float(va) - float(vb), 2)
            return None

        pd["delta_cvar20_pts"] = _sub("cvar20_pct")
        pd["delta_p20_pts"] = _sub("p20_pct")
        pd["delta_end_act1_pts"] = _sub("mean_survival_end_act1_pct")
        pd["delta_eveil_pts"] = _sub("pct_eveil")
        pd["delta_sommeil_pts"] = _sub("pct_sommeil")
        pd["delta_end_t5_pts"] = _sub("pct_end_t5")
        pd["delta_blank_strikes_pts"] = _sub("pct_blank_strikes_total")
        pd["delta_ratissage_pts"] = _sub("pct_games_with_ratissage")
        pd["delta_physical_ops"] = _sub("mean_physical_ops")
        crn_pairs[f"{pa}_minus_{pb}"] = pd

    return {
        "schema_version": "7.0.0",
        "reference_bot": ref_bot,
        "profiles_compared": ordered_profiles,
        "official_heart_thresholds": V70_OFFICIAL_HEART_THRESHOLDS,
        "diagnostic_ergonomy_thresholds": V70_DIAGNOSTIC_ERGONOMY_THRESHOLDS,
        "target_thresholds": V70_TARGET_THRESHOLDS,
        "profiles": profiles_out,
        "crn_paired_comparisons": crn_pairs,
    }


def _fmt_v(val: Any, suffix: str = "", signed: bool = False) -> str:
    if val is None:
        return "—"
    if isinstance(val, int) and not isinstance(val, bool):
        return f"{val:+d}{suffix}" if signed else f"{val}{suffix}"
    if isinstance(val, float):
        return f"{val:+.2f}{suffix}" if signed else f"{val:.2f}{suffix}"
    return str(val)


def render_v70_reglette_markdown_sections(digest: Mapping[str, Any]) -> list[str]:
    """Rend en Markdown le comparatif CRN des profils de Réglette v7.0."""
    comp = digest.get("v70_reglette_comparison")
    if not isinstance(comp, Mapping):
        return []
    profs: list[str] = list(comp.get("profiles_compared") or [])
    p_map: Mapping[str, Any] = comp.get("profiles") or {}
    if not profs:
        return []

    ref_bot = str(comp.get("reference_bot") or "B2")
    lines: list[str] = [
        f"## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `{ref_bot}`)",
        "",
        "### Seuils officiels du Cœur v7.0",
        "",
        "| Seuil officiel v7.0 | " + " | ".join(f"`{p}`" for p in profs) + " |",
        "|---|" + "|".join("---:" for _ in profs) + "|",
    ]

    def _row(label: str, fn: Any) -> str:
        vals = [str(fn(p_map[p])) for p in profs]
        return f"| {label} | " + " | ".join(vals) + " |"

    def _tc(d: dict[str, Any], k: str) -> str:
        for key_src in (
            "thresholds_check",
            "official_heart_thresholds",
            "diagnostic_ergonomy_indicators",
        ):
            src = d.get(key_src)
            if isinstance(src, dict) and isinstance(src.get(k), dict):
                entry = src[k]
                st = str(entry.get("status", "—"))
                civ = str(entry.get("ci_verdict", ""))
                if civ == "INCONCLUSIVE":
                    return f"{st} · IC95 incertain"
                if civ in ("VALIDATED", "REJECTED"):
                    return f"{st} · {civ}"
                return st
        return "—"

    lines.extend(
        [
            _row("Survie moyenne finale", lambda d: _fmt_v(d["global_ref_bot"].get("pct_arbres"), " %")),
            _row(
                "Pires 20 % / CVaR_20% (`>= 48 %`)",
                lambda d: f"{_fmt_v(d['global_ref_bot'].get('cvar20_pct'), ' %')} ({_tc(d, 'cvar20_pct')})",
            ),
            _row(
                "Dispersion inter-assises brute (`<= 28 pts`)",
                lambda d: f"{_fmt_v(d['dispersion'].get('dispersion_inter_assises_pts'), ' pts')} ({_tc(d, 'dispersion_inter_assises_pts')})",
            ),
            _row(
                "Écart survie 3J ↔ 6J (`<= 8,7 pts`)",
                lambda d: f"{_fmt_v(d.get('gap_3j_6j_pts'), ' pts')} ({_tc(d, 'gap_3j_6j_pts')})",
            ),
            _row(
                "Avantage planificateur `B3 - B2` (`<= 2,5 pts`)",
                lambda d: f"{_fmt_v(d['planner_advantage'].get('evaluated_delta_pts'), ' pts', signed=True)} ({_tc(d, 'planner_advantage_pts')})",
            ),
            _row(
                "Dette mémoire (`== 0`)",
                lambda d: f"{_fmt_v(d['global_ref_bot'].get('mem_debt_total'))} ({_tc(d, 'mem_debt_total')})",
            ),
            "",
            "### Indicateurs diagnostiques, calibration & ergonomie v7.0",
            "",
            "| Indicateur diagnostique | " + " | ".join(f"`{p}`" for p in profs) + " |",
            "|---|" + "|".join("---:" for _ in profs) + "|",
            _row(
                "Survie moyenne fin Acte 1 (Tour 4)",
                lambda d: _fmt_v(d["global_ref_bot"].get("mean_survival_end_act1_pct"), " %"),
            ),
            _row(
                "Quantile `P20` (20e centile)",
                lambda d: _fmt_v(d["global_ref_bot"].get("p20_pct"), " %"),
            ),
            _row(
                "Dispersion corrigée Empirical-Bayes (IC95 brute)",
                lambda d: (
                    f"{_fmt_v(d['dispersion'].get('shrinkage_dispersion_pts'), ' pts')} "
                    f"[{_fmt_v(d['dispersion'].get('dispersion_ci95_low_pts'))}; {_fmt_v(d['dispersion'].get('dispersion_ci95_high_pts'))}]"
                    if d["dispersion"].get("shrinkage_dispersion_pts") is not None
                    else "—"
                ),
            ),
            _row(
                "Gain `B2 - B1` / `B2_OPEN - B2`",
                lambda d: (
                    f"{_fmt_v((d['planner_advantage'].get('b2_minus_b1') or {}).get('delta_ratio_pts'), ' pts', signed=True)} / "
                    f"{_fmt_v((d['planner_advantage'].get('b2_open_minus_b2') or {}).get('delta_ratio_pts'), ' pts', signed=True)}"
                ),
            ),
            _row(
                "30 assises Humains sans Entités (survie / Sommeil)",
                lambda d: (
                    f"{_fmt_v(d['humains_sans_entites_30_ref_bot'].get('pct_arbres'), ' %')} / "
                    f"{_fmt_v(d['humains_sans_entites_30_ref_bot'].get('pct_sommeil'), ' %')}"
                    if d.get("humains_sans_entites_30_ref_bot")
                    else "—"
                ),
            ),
            _row(
                "Focus `M—H—I` (survie / Sommeil)",
                lambda d: (
                    f"{_fmt_v(d['focus_mhi_ref_bot'].get('pct_arbres'), ' %')} / "
                    f"{_fmt_v(d['focus_mhi_ref_bot'].get('pct_sommeil'), ' %')}"
                    if d.get("focus_mhi_ref_bot")
                    else "—"
                ),
            ),
            _row(
                "Taux d'Éveil global / Fins Tour 5",
                lambda d: f"{_fmt_v(d['global_ref_bot'].get('pct_eveil'), ' %')} / {_fmt_v(d['global_ref_bot'].get('pct_end_t5'), ' %')}",
            ),
            _row(
                "Focus `{M, R, O}` (Éveil / Fins T5 / survie)",
                lambda d: (
                    f"{_fmt_v(d['focus_mro_ref_bot'].get('pct_eveil'), ' %')} / "
                    f"{_fmt_v(d['focus_mro_ref_bot'].get('pct_end_t5'), ' %')} / "
                    f"{_fmt_v(d['focus_mro_ref_bot'].get('pct_arbres'), ' %')}"
                    if d.get("focus_mro_ref_bot")
                    else "—"
                ),
            ),
            _row(
                "Frappes à blanc total (vide + Abatteuse 0 Arbre)",
                lambda d: (
                    f"{_fmt_v(d['global_ref_bot'].get('pct_blank_strikes_total'), ' %')} "
                    f"({_fmt_v(d['global_ref_bot'].get('pct_void_strikes'), '%')} + "
                    f"{_fmt_v(d['global_ref_bot'].get('pct_abatteuse_zero_tree_strikes'), '%')})"
                ),
            ),
            _row(
                "Taux de Ratissage (parties / tour moyen)",
                lambda d: (
                    f"{_fmt_v(d['global_ref_bot'].get('pct_games_with_ratissage'), ' %')} "
                    f"(T{_fmt_v(d['global_ref_bot'].get('mean_first_ratissage_tour'))})"
                ),
            ),
            _row(
                "Manipulations physiques (repère `< 537`)",
                lambda d: f"{_fmt_v(d['global_ref_bot'].get('mean_physical_ops'))} ({_tc(d, 'mean_physical_ops')})",
            ),
            _row(
                "Ratio gestes / décision (repère `< 2,56`)",
                lambda d: f"{_fmt_v(d['global_ref_bot'].get('ops_per_decision'))} ({_tc(d, 'ops_per_decision')})",
            ),
            _row(
                "Faux dilemmes Ockham > 90 % (repère `< 19`)",
                lambda d: f"{_fmt_v(d['ockham_gt90'].get('faux_dilemmes_gt90_count'))} ({_tc(d, 'faux_dilemmes_gt90')})",
            ),
            "",
        ]
    )

    # Écarts appariés CRN entre profils
    crn_pairs = comp.get("crn_paired_comparisons") or {}
    if crn_pairs:
        lines.extend(
            [
                "### Écarts appariés CRN entre profils de Réglette",
                "",
                "| Paire CRN | Δ Survie (IC 95 %) | Δ Acte 1 | Δ CVaR20 | Δ Éveil | Δ Sommeil | Δ Fins T5 | Δ Blancs | Δ Ratissage |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for pair_key, pd in crn_pairs.items():
            ci_txt = (
                f"[{_fmt_v(pd.get('ci95_low_pts'), signed=True)}; {_fmt_v(pd.get('ci95_high_pts'), signed=True)}]"
                if pd.get("ci95_low_pts") is not None
                else "[—]"
            )
            lines.append(
                f"| `{pair_key}` | {_fmt_v(pd.get('delta_ratio_pts'), ' pts', signed=True)} {ci_txt} | "
                f"{_fmt_v(pd.get('delta_end_act1_pts'), ' pts', signed=True)} | "
                f"{_fmt_v(pd.get('delta_cvar20_pts'), ' pts', signed=True)} | "
                f"{_fmt_v(pd.get('delta_eveil_pts'), ' pts', signed=True)} | "
                f"{_fmt_v(pd.get('delta_sommeil_pts'), ' pts', signed=True)} | "
                f"{_fmt_v(pd.get('delta_end_t5_pts'), ' pts', signed=True)} | "
                f"{_fmt_v(pd.get('delta_blank_strikes_pts'), ' pts', signed=True)} | "
                f"{_fmt_v(pd.get('delta_ratissage_pts'), ' pts', signed=True)} |"
            )
        lines.append("")

    # Ventilation Éveil & Fins T5 par N et par A
    lines.extend(
        [
            "### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`",
            "",
            "| Strate | " + " | ".join(f"`{p}` (Éveil / T5 / Survie)" for p in profs) + " |",
            "|---|" + "|".join("---:" for _ in profs) + "|",
        ]
    )
    for n_key in ("3J", "4J", "5J", "6J"):
        if any(n_key in (p_map[p].get("by_n_players_ref_bot") or {}) for p in profs):
            cells = []
            for p in profs:
                s = (p_map[p].get("by_n_players_ref_bot") or {}).get(n_key)
                cells.append(
                    f"{_fmt_v(s.get('pct_eveil'), '%')} / {_fmt_v(s.get('pct_end_t5'), '%')} / {_fmt_v(s.get('pct_arbres'), '%')}"
                    if s
                    else "—"
                )
            lines.append(f"| `{n_key}` | " + " | ".join(cells) + " |")
    for a_key in ("A=0", "A=1", "A=2", "A=3"):
        if any(a_key in (p_map[p].get("by_n_animaux_ref_bot") or {}) for p in profs):
            cells = []
            for p in profs:
                s = (p_map[p].get("by_n_animaux_ref_bot") or {}).get(a_key)
                cells.append(
                    f"{_fmt_v(s.get('pct_eveil'), '%')} / {_fmt_v(s.get('pct_end_t5'), '%')} / {_fmt_v(s.get('pct_arbres'), '%')}"
                    if s
                    else "—"
                )
            lines.append(f"| `{a_key}` | " + " | ".join(cells) + " |")
    lines.append("")

    return lines
