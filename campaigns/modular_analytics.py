"""Agrégateurs analytiques v6.4 : Tuiles à blanc, 2×2, Moteurs, 197 Assises, Audit B3 et Ockham.

100 % stdlib Python (compatible PyPy 3.11 et CPython 3.12, zéro dépendance tierce).
Consomme directement les cellules pré-agrégées par les workers (`cell_table_rows` / DuckDB)
et produit des blocs structurés prêts pour les digests exécutifs et rapports Markdown.
"""

from __future__ import annotations

import json
import math
from typing import Any

from campaigns.modular_studies import (
    CANONICAL_15_EDGES,
    CANONICAL_30_TILES,
    get_disjoint_motors,
)
from campaigns.ockham_and_traces import (
    RemarkableGameBookmark,
    merge_v64_ockham_audits,
    select_top_remarkable_bookmarks,
    summarize_v64_ockham_audit,
)
from campaigns.stats_tools import (
    cvar_with_bootstrap_ci95,
    holm_bonferroni_adjust,
    paired_diff_cluster_ci95,
)
from engine.state import (
    BONUS_DRAW_NONE,
    CANONICAL_ARBRES_PAR_RAYON,
    CANONICAL_PROFIL_PISTE,
    MATRICE_PAIRES,
    PROFIL_PISTE_SPECS,
)

__all__ = (
    "build_assises_197_summary",
    "build_b3_degenerate_audit",
    "build_modular_study_block",
    "build_v64_forks_summary",
    "build_v64_ockham_from_rows",
    "build_v65_diagnostics_block",
    "collect_remarkable_bookmarks_from_rows",
)


def _cell_pair_key(row: dict[str, Any]) -> tuple[str, int, str, int, int]:
    """Clé CRN exacte d'appariement par grappe `(bot, n_players, table_id, exp_seed, rep_start)`."""
    return (
        str(row.get("bot", "B2")),
        int(row.get("n_players", 4)),
        str(row.get("table_id", "")),
        int(row.get("exp_seed", 0)),
        int(row.get("rep_start", 0)),
    )


def _extract_row_ratios(row: dict[str, Any]) -> tuple[float, int, list[int] | None]:
    ng = max(1, int(row.get("n_games") or 1))
    mr = float(row.get("sum_ratio_arbres") or 0.0) / float(ng)
    raw_bp = row.get("rep_ratios_bp_json")
    bp: list[int] | None = None
    if raw_bp:
        try:
            parsed = json.loads(str(raw_bp)) if not isinstance(raw_bp, list) else raw_bp
            if isinstance(parsed, list) and parsed:
                bp = [int(x) for x in parsed]
        except (ValueError, TypeError):
            bp = None
    return mr, ng, bp


def _pair_diffs_for_cluster(
    a: tuple[float, int, list[int] | None],
    b: tuple[float, int, list[int] | None],
) -> list[float]:
    ma, na, bpa = a
    mb, nb, bpb = b
    n_pair = min(na, nb)
    if bpa is not None and bpb is not None and len(bpa) >= n_pair > 0 and len(bpb) >= n_pair:
        return [(bpa[i] - bpb[i]) / 10000.0 for i in range(n_pair)]
    return [ma - mb] * max(1, n_pair)


def _format_cluster_ci_stats(stats: dict[str, Any]) -> dict[str, Any]:
    mean_d = stats.get("mean_delta")
    lo = stats.get("ci95_low")
    hi = stats.get("ci95_high")
    pv = stats.get("p_value")
    return {
        "delta": round(float(mean_d), 5) if mean_d is not None else 0.0,
        "ci95": [round(float(lo), 5), round(float(hi), 5)] if (lo is not None and hi is not None) else None,
        "p_value": round(float(pv), 6) if pv is not None else None,
        "estimable": bool(stats.get("estimable", False)),
        "n_paired_tables": int(stats.get("n_tables", 0)),
        "n_paired_games": int(stats.get("n_pairs", 0)),
    }


def _cluster_paired_diff(
    rows_a: dict[tuple[str, int, str, int, int], tuple[float, int, list[int] | None]],
    rows_b: dict[tuple[str, int, str, int, int], tuple[float, int, list[int] | None]],
) -> dict[str, Any] | None:
    """Calcule la différence CRN appariée `A - B` groupée par table avec IC 95 % CR1."""
    common = sorted(set(rows_a) & set(rows_b))
    if not common:
        return None
    diffs_by_cluster: dict[tuple[str, int, str], list[float]] = {}
    for key in common:
        cluster_k = (key[0], key[1], key[2])
        diffs_by_cluster.setdefault(cluster_k, []).extend(_pair_diffs_for_cluster(rows_a[key], rows_b[key]))
    stats = paired_diff_cluster_ci95(diffs_by_cluster)
    return _format_cluster_ci_stats(stats)


def _weighted_mean_of_variant(
    rows_v: dict[tuple[str, int, str, int, int], tuple[float, int, list[int] | None]]
) -> float | None:
    tot_w = sum(w for _, w, _ in rows_v.values())
    if tot_w <= 0:
        return None
    return round(sum(m * w for m, w, _ in rows_v.values()) / float(tot_w), 5)


def build_modular_study_block(
    cell_rows: list[dict[str, Any]],
    plan: dict[str, Any],
    *,
    preferred_bot: str | None = None,
) -> dict[str, Any] | None:
    """Construit le bloc analytique complet d'une étude `tile_study` (Solo, LOO, L_syn, 2×2, Moteurs)."""
    mod_meta = plan.get("modular_study_meta")
    if not isinstance(mod_meta, dict) or not cell_rows:
        return None

    # Si plusieurs bots sont présents, on analyse sur le bot de référence (B2 sinon le 1er)
    bots_present = sorted({str(r.get("bot", "B2")).upper() for r in cell_rows})
    ref_bot = (
        preferred_bot.upper()
        if (preferred_bot and preferred_bot.upper() in bots_present)
        else ("B2" if "B2" in bots_present else bots_present[0])
    )
    filtered_rows = [r for r in cell_rows if str(r.get("bot", "B2")).upper() == ref_bot]

    # Indexer les performances par variant_id ET par active_slots canoniques (gère les alias dédupliqués)
    by_vid: dict[str, dict[tuple[str, int, str, int, int], tuple[float, int, list[int] | None]]] = {}
    for r in filtered_rows:
        vid = str(r["variant_id"])
        ng = int(r["n_games"])
        if ng <= 0:
            continue
        by_vid.setdefault(vid, {})[_cell_pair_key(r)] = _extract_row_ratios(r)

    variants_meta = list(mod_meta.get("variants") or [])
    vid_by_active: dict[tuple[str, ...], str] = {}
    for vm in variants_meta:
        act_t = tuple(str(s) for s in vm.get("active_slots", ()))
        vid_by_active[act_t] = str(vm["variant_id"])

    def _rows_for_active(
        act_slots: tuple[str, ...],
    ) -> dict[tuple[str, int, str, int, int], tuple[float, int, list[int] | None]]:
        canon = tuple(s for s in CANONICAL_30_TILES if s in set(act_slots))
        vid = vid_by_active.get(canon)
        return by_vid.get(vid, {}) if vid is not None else {}

    rows_neutre = _rows_for_active(())
    rows_active = _rows_for_active(CANONICAL_30_TILES)

    # 1. Solo isolé, Leave-One-Out (LOO) et Levier Synergique L_syn = Delta_eco - Delta_solo
    solo_vs_eco: dict[str, dict[str, Any]] = {}
    solo_pvals: list[tuple[str, float | None]] = []
    eco_pvals: list[tuple[str, float | None]] = []

    for slot in CANONICAL_30_TILES:
        r_solo = _rows_for_active((slot,))
        r_loo = _rows_for_active(tuple(s for s in CANONICAL_30_TILES if s != slot))
        has_s = bool(r_solo and rows_neutre)
        has_e = bool(r_loo and rows_active)
        if not (has_s or has_e):
            continue
        entry: dict[str, Any] = {"slot": slot}
        if has_s:
            st_s = _cluster_paired_diff(r_solo, rows_neutre)
            if st_s is not None:
                entry["delta_solo"] = st_s["delta"]
                entry["ci95_solo"] = st_s["ci95"]
                entry["p_solo"] = st_s["p_value"]
                entry["n_paired_tables_solo"] = st_s["n_paired_tables"]
                solo_pvals.append((slot, st_s["p_value"]))
        if has_e:
            # Perte écosystème quand la tuile est retirée = ALL_ACTIVE - LOO(slot)
            st_e = _cluster_paired_diff(rows_active, r_loo)
            if st_e is not None:
                entry["delta_eco"] = st_e["delta"]
                entry["ci95_eco"] = st_e["ci95"]
                entry["p_eco"] = st_e["p_value"]
                entry["n_paired_tables_eco"] = st_e["n_paired_tables"]
                eco_pvals.append((slot, st_e["p_value"]))
        if "delta_solo" in entry and "delta_eco" in entry:
            # Levier synergique L_syn = (ALL_ACTIVE - LOO) - (SOLO - ALL_NEUTRE) sur tables communes
            common_4 = sorted(set(rows_active) & set(r_loo) & set(r_solo) & set(rows_neutre))
            if common_4:
                syn_by_cluster: dict[tuple[str, int, str], list[float]] = {}
                for k in common_4:
                    d_eco = _pair_diffs_for_cluster(rows_active[k], r_loo[k])
                    d_sol = _pair_diffs_for_cluster(r_solo[k], rows_neutre[k])
                    m_len = min(len(d_eco), len(d_sol))
                    syn_by_cluster.setdefault((k[0], k[1], k[2]), []).extend(
                        d_eco[i] - d_sol[i] for i in range(m_len)
                    )
                st_syn = _format_cluster_ci_stats(paired_diff_cluster_ci95(syn_by_cluster))
                entry["levier_synergique"] = st_syn["delta"]
                entry["ci95_levier"] = st_syn["ci95"]
                entry["p_levier"] = st_syn["p_value"]
            else:
                entry["levier_synergique"] = round(float(entry["delta_eco"]) - float(entry["delta_solo"]), 5)
        solo_vs_eco[slot] = entry

    if solo_pvals:
        adj_s = holm_bonferroni_adjust(solo_pvals)
        for s_k, h_info in adj_s.items():
            solo_vs_eco[s_k]["p_holm_solo"] = h_info.get("holm_adjusted_p")
    if eco_pvals:
        adj_e = holm_bonferroni_adjust(eco_pvals)
        for s_k, h_info in adj_e.items():
            solo_vs_eco[s_k]["p_holm_eco"] = h_info.get("holm_adjusted_p")

    # 2. Carrés 2×2 des 15 lisières (détection automatique via active_slots)
    edges_2x2: dict[str, dict[str, Any]] = {}
    edge_pvals: list[tuple[str, float | None]] = []
    bg_mode = str(mod_meta.get("background", "ALL_NEUTRE")).upper()
    is_blank_bg = bg_mode == "ALL_NEUTRE"

    for ek, (sa, sb) in CANONICAL_15_EDGES.items():
        if is_blank_bg:
            r00 = _rows_for_active(())
            r10 = _rows_for_active((sa,))
            r01 = _rows_for_active((sb,))
            r11 = _rows_for_active((sa, sb))
        else:
            r00 = _rows_for_active(tuple(x for x in CANONICAL_30_TILES if x not in (sa, sb)))
            r10 = _rows_for_active(tuple(x for x in CANONICAL_30_TILES if x != sb))
            r01 = _rows_for_active(tuple(x for x in CANONICAL_30_TILES if x != sa))
            r11 = _rows_for_active(CANONICAL_30_TILES)
        if not (r00 and r10 and r01 and r11):
            continue
        common_e = sorted(set(r00) & set(r10) & set(r01) & set(r11))
        if not common_e:
            continue
        inter_by_cluster: dict[tuple[str, int, str], list[float]] = {}
        for k in common_e:
            d11_10 = _pair_diffs_for_cluster(r11[k], r10[k])
            d01_00 = _pair_diffs_for_cluster(r01[k], r00[k])
            m_len = min(len(d11_10), len(d01_00))
            inter_by_cluster.setdefault((k[0], k[1], k[2]), []).extend(
                d11_10[i] - d01_00[i] for i in range(m_len)
            )
        st_i = _format_cluster_ci_stats(paired_diff_cluster_ci95(inter_by_cluster))
        edge_pvals.append((ek, st_i["p_value"]))
        edges_2x2[ek] = {
            "edge": ek,
            "slot_a": sa,
            "slot_b": sb,
            "background": bg_mode,
            "y00": _weighted_mean_of_variant({k: r00[k] for k in common_e}),
            "y10": _weighted_mean_of_variant({k: r10[k] for k in common_e}),
            "y01": _weighted_mean_of_variant({k: r01[k] for k in common_e}),
            "y11": _weighted_mean_of_variant({k: r11[k] for k in common_e}),
            "interaction_2x2": st_i["delta"],
            "ci95_interaction": st_i["ci95"],
            "p_interaction": st_i["p_value"],
            "n_paired_tables": st_i["n_paired_tables"],
        }
    if edge_pvals:
        adj_ed = holm_bonferroni_adjust(edge_pvals)
        for ek, h_info in adj_ed.items():
            edges_2x2[ek]["p_holm_interaction"] = h_info.get("holm_adjusted_p")

    # 3. Moteurs (seuls vs par ablation + synergie holistique si 5 moteurs disjoints présents)
    motors_summary: dict[str, dict[str, Any]] = {}
    motor_ids_seen: dict[str, list[str]] = {}
    for vm in variants_meta:
        role = str(vm.get("study_role", ""))
        if role in ("motor_solo", "motor_ablation"):
            m_id = str(vm.get("group_id", ""))
            m_slots = list((vm.get("extra_meta") or {}).get("motor_slots") or vm.get("target_slots") or [])
            if m_id:
                motor_ids_seen[m_id] = m_slots

    for m_id, m_slots in motor_ids_seen.items():
        r_ms = _rows_for_active(tuple(m_slots))
        r_ma = _rows_for_active(tuple(s for s in CANONICAL_30_TILES if s not in set(m_slots)))
        m_entry: dict[str, Any] = {"motor_id": m_id, "slots": m_slots, "n_slots": len(m_slots)}
        if r_ms and rows_neutre:
            st_ms = _cluster_paired_diff(r_ms, rows_neutre)
            if st_ms is not None:
                m_entry["delta_solo"] = st_ms["delta"]
                m_entry["ci95_solo"] = st_ms["ci95"]
                m_entry["p_solo"] = st_ms["p_value"]
        if r_ma and rows_active:
            st_ma = _cluster_paired_diff(rows_active, r_ma)
            if st_ma is not None:
                m_entry["delta_ablation"] = st_ma["delta"]
                m_entry["ci95_ablation"] = st_ma["ci95"]
                m_entry["p_ablation"] = st_ma["p_value"]
        if "delta_solo" in m_entry and "delta_ablation" in m_entry:
            m_entry["synergy_inter_motors"] = round(
                float(m_entry["delta_ablation"]) - float(m_entry["delta_solo"]), 5
            )
        motors_summary[m_id] = m_entry

    holistic_synergy: dict[str, Any] | None = None
    disjoint_keys = list(get_disjoint_motors().keys())
    if (
        rows_active
        and rows_neutre
        and all(k in motors_summary and "delta_solo" in motors_summary[k] for k in disjoint_keys)
    ):
        st_tot = _cluster_paired_diff(rows_active, rows_neutre)
        if st_tot is not None:
            sum_solos = sum(float(motors_summary[k]["delta_solo"]) for k in disjoint_keys)
            holistic_synergy = {
                "total_ecosystem_gain": st_tot["delta"],
                "sum_5_disjoint_motors_solo": round(sum_solos, 5),
                "holistic_interaction": round(float(st_tot["delta"]) - sum_solos, 5),
            }

    # 4. Sous-ensembles / variantes personnalisées
    subsets_summary: dict[str, dict[str, Any]] = {}
    for vm in variants_meta:
        role = str(vm.get("study_role", ""))
        if role not in ("subset", "custom"):
            continue
        vid = str(vm["variant_id"])
        r_v = by_vid.get(vid, {})
        if not r_v:
            continue
        s_entry: dict[str, Any] = {
            "variant_id": vid,
            "study_role": role,
            "n_active": len(vm.get("active_slots", ())),
            "active_slots": list(vm.get("active_slots", ())),
            "mean_ratio_arbres": _weighted_mean_of_variant(r_v),
        }
        if rows_neutre:
            st_n = _cluster_paired_diff(r_v, rows_neutre)
            if st_n is not None:
                s_entry["delta_vs_all_neutre"] = st_n["delta"]
                s_entry["ci95_vs_all_neutre"] = st_n["ci95"]
        if rows_active:
            st_a = _cluster_paired_diff(r_v, rows_active)
            if st_a is not None:
                s_entry["delta_vs_all_active"] = st_a["delta"]
                s_entry["ci95_vs_all_active"] = st_a["ci95"]
        subsets_summary[vid] = s_entry

    out: dict[str, Any] = {
        "study_type": mod_meta.get("study_type"),
        "reference_bot": ref_bot,
        "baseline_all_neutre_ratio": _weighted_mean_of_variant(rows_neutre) if rows_neutre else None,
        "baseline_all_active_ratio": _weighted_mean_of_variant(rows_active) if rows_active else None,
        "solo_vs_ecosystem": solo_vs_eco,
        "edges_2x2": edges_2x2,
        "motors_summary": motors_summary,
        "subsets_summary": subsets_summary,
    }
    if holistic_synergy is not None:
        out["holistic_synergy"] = holistic_synergy
    return out


def build_assises_197_summary(
    cell_rows: list[dict[str, Any]],
    *,
    preferred_bot: str | None = None,
    preferred_variant: str | None = None,
) -> dict[str, Any] | None:
    """Agrège les performances sur les assises canoniques diédrales (jusqu'à 197 assises / 42 compositions)."""
    if not cell_rows or not any(r.get("assise_key") for r in cell_rows):
        return None
    bots_present = sorted({str(r.get("bot", "B2")).upper() for r in cell_rows})
    ref_bot = (
        preferred_bot.upper()
        if (preferred_bot and preferred_bot.upper() in bots_present)
        else ("B2" if "B2" in bots_present else bots_present[0])
    )
    rows_b = [r for r in cell_rows if str(r.get("bot", "B2")).upper() == ref_bot]
    vids_present = sorted({str(r.get("variant_id", "BASE")) for r in rows_b})
    ref_vid = (
        preferred_variant
        if (preferred_variant and preferred_variant in vids_present)
        else ("ALL_ACTIVE" if "ALL_ACTIVE" in vids_present else ("BASE" if "BASE" in vids_present else vids_present[0]))
    )
    rows_f = [r for r in rows_b if str(r.get("variant_id", "BASE")) == ref_vid]
    if not rows_f:
        return None

    acc_assise: dict[str, dict[str, Any]] = {}
    acc_comp: dict[str, dict[str, Any]] = {}
    for r in rows_f:
        ak = str(r.get("assise_key") or "")
        ck = str(r.get("composition_key") or "")
        if not ak:
            continue
        ng = int(r.get("n_games", 0))
        if ng <= 0:
            continue
        for bucket, key in ((acc_assise, ak), (acc_comp, ck or ak)):
            d = bucket.setdefault(
                key,
                {
                    "n_players": int(r["n_players"]),
                    "assise_key": ak,
                    "composition_key": ck,
                    "n_games": 0,
                    "sum_ratio": 0.0,
                    "c_t8": 0,
                    "c_som": 0,
                    "c_ev": 0,
                },
            )
            d["n_games"] += ng
            d["sum_ratio"] += float(r.get("sum_ratio_arbres", 0.0))
            d["c_t8"] += int(r.get("count_tour_8", 0))
            d["c_som"] += int(r.get("count_reve_rang_1", 0))
            d["c_ev"] += int(r.get("count_reveil_gardiens", 0))

    if not acc_assise:
        return None

    def _fmt_item(d: dict[str, Any]) -> dict[str, Any]:
        ng = max(1, int(d["n_games"]))
        p8 = round(d["c_t8"] * 100.0 / ng, 2)
        ps = round(d["c_som"] * 100.0 / ng, 2)
        pe = round(d["c_ev"] * 100.0 / ng, 2)
        return {
            "assise_key": d["assise_key"],
            "composition_key": d["composition_key"],
            "n_players": d["n_players"],
            "n_games": int(d["n_games"]),
            "mean_ratio_arbres": round(d["sum_ratio"] / ng, 4),
            "pct_tour_8": p8,
            "pct_reve_rang_1": ps,
            "pct_reveil_gardiens": pe,
            "pct_effondrement": round(max(0.0, 100.0 - p8 - ps - pe), 2),
        }

    all_assises = [_fmt_item(d) for d in acc_assise.values()]
    all_assises.sort(key=lambda x: (x["mean_ratio_arbres"], x["assise_key"]))
    by_n_spread: dict[str, dict[str, Any]] = {}
    for n_pl in sorted({a["n_players"] for a in all_assises}):
        sub = [a for a in all_assises if a["n_players"] == n_pl]
        by_n_spread[f"{n_pl}J"] = {
            "n_assises": len(sub),
            "min_ratio": sub[0]["mean_ratio_arbres"],
            "max_ratio": sub[-1]["mean_ratio_arbres"],
            "spread_pts": round((sub[-1]["mean_ratio_arbres"] - sub[0]["mean_ratio_arbres"]) * 100.0, 2),
            "worst_assise": sub[0]["assise_key"],
            "best_assise": sub[-1]["assise_key"],
        }

    return {
        "reference_bot": ref_bot,
        "reference_variant": ref_vid,
        "n_assises_covered": len(all_assises),
        "n_compositions_covered": len(acc_comp),
        "by_n_players_spread": by_n_spread,
        "worst_assises": all_assises[:12],
        "best_assises": list(reversed(all_assises[-12:])),
        "all_assises": all_assises,
    }


def build_b3_degenerate_audit(
    cell_rows: list[dict[str, Any]],
    *,
    variant_tile_profiles_map: dict[str, tuple[tuple[str, str], ...]] | None = None,
) -> tuple[dict[str, Any], RemarkableGameBookmark | None]:
    """Compare B3 MCTS à B2 en CRN apparié pour détecter toute stratégie dégénérée / exploit."""
    b2_map: dict[tuple[str, int, str, int, int], dict[str, Any]] = {}
    b3_map: dict[tuple[str, int, str, int, int], dict[str, Any]] = {}
    for r in cell_rows:
        b = str(r.get("bot", "")).upper()
        key = (
            str(r.get("variant_id", "BASE")),
            int(r.get("n_players", 4)),
            str(r.get("table_id", "")),
            int(r.get("exp_seed", 0)),
            int(r.get("rep_start", 0)),
        )
        if b == "B2":
            b2_map[key] = r
        elif b == "B3":
            b3_map[key] = r

    common = sorted(set(b2_map) & set(b3_map))
    if not common:
        return {"enabled": False}, None

    diffs_by_cluster: dict[tuple[str, int, str], list[float]] = {}
    b2_end = {"tour_8": 0, "sommeil": 0, "eveil": 0, "n": 0}
    b3_end = {"tour_8": 0, "sommeil": 0, "eveil": 0, "n": 0}
    assise_divs: list[dict[str, Any]] = []
    top_bm: RemarkableGameBookmark | None = None
    top_div_val = -1e9
    tot_paired_games = 0

    for key in common:
        r2 = b2_map[key]
        r3 = b3_map[key]
        e2 = _extract_row_ratios(r2)
        e3 = _extract_row_ratios(r3)
        n2 = e2[1]
        n3 = e3[1]
        n_pair = min(n2, n3)
        tot_paired_games += n_pair
        # Appariement exact sur les n_pair premières répliques via rep_ratios_bp_json si B3 a un cap
        pair_diffs = _pair_diffs_for_cluster(e3, e2)
        cluster_k = (key[0], key[1], key[2])
        diffs_by_cluster.setdefault(cluster_k, []).extend(pair_diffs)
        delta_k = sum(pair_diffs) / float(max(1, len(pair_diffs)))
        m2 = (
            sum(e2[2][:n_pair]) / (10000.0 * n_pair)
            if (e2[2] is not None and len(e2[2]) >= n_pair > 0)
            else e2[0]
        )
        m3 = (
            sum(e3[2][:n_pair]) / (10000.0 * n_pair)
            if (e3[2] is not None and len(e3[2]) >= n_pair > 0)
            else e3[0]
        )

        b2_end["tour_8"] += int(r2.get("count_tour_8", 0))
        b2_end["sommeil"] += int(r2.get("count_reve_rang_1", 0))
        b2_end["eveil"] += int(r2.get("count_reveil_gardiens", 0))
        b2_end["n"] += n2
        b3_end["tour_8"] += int(r3.get("count_tour_8", 0))
        b3_end["sommeil"] += int(r3.get("count_reve_rang_1", 0))
        b3_end["eveil"] += int(r3.get("count_reveil_gardiens", 0))
        b3_end["n"] += n3

        ak = str(r3.get("assise_key") or r3.get("table_id") or "")
        vid_s = str(r3.get("variant_id", "BASE"))
        assise_divs.append(
            {
                "assise_key": ak,
                "variant_id": vid_s,
                "b2_ratio": round(m2, 4),
                "b3_ratio": round(m3, 4),
                "delta_ratio": round(delta_k, 4),
                "n_paired_games": n_pair,
            }
        )
        if delta_k > top_div_val:
            top_div_val = delta_k
            peuples_t = tuple(p for p in str(r3.get("peuples", "")).split("-") if p)
            t_profs = (
                variant_tile_profiles_map.get(vid_s, ())
                if variant_tile_profiles_map
                else ()
            )
            best_idx = 0
            best_game_m3 = m3
            best_game_m2 = m2
            bp3 = e3[2]
            bp2 = e2[2]
            if (
                bp3 is not None
                and bp2 is not None
                and len(bp3) >= n_pair > 0
                and len(bp2) >= n_pair
            ):
                best_diff_bp = bp3[0] - bp2[0]
                for idx_r in range(1, n_pair):
                    d_bp = bp3[idx_r] - bp2[idx_r]
                    if d_bp > best_diff_bp:
                        best_diff_bp = d_bp
                        best_idx = idx_r
                best_game_m3 = bp3[best_idx] / 10000.0
                best_game_m2 = bp2[best_idx] / 10000.0
            best_rep_id = int(r3.get("rep_start", 0)) + best_idx
            n_pl_b3 = int(r3["n_players"])
            prof_piste_b3 = str(r3.get("profil_piste") or CANONICAL_PROFIL_PISTE)
            trees_per_ray_b3 = sum(
                PROFIL_PISTE_SPECS.get(prof_piste_b3, (1, 2, 2, 3, 3))
            ) or CANONICAL_ARBRES_PAR_RAYON
            top_bm = RemarkableGameBookmark(
                category="b3_vs_b2_outlier",
                metric_value=round(delta_k, 5),
                bot="B3",
                variant_id=vid_s,
                n_players=n_pl_b3,
                mode=int(r3["mode"]),
                peuples=peuples_t,
                exp_seed=int(r3.get("exp_seed", 0)),
                rep_id=best_rep_id,
                chassis_id=int(r3.get("config_id", -1)),
                tile_profiles=t_profs,
                score_arbres=round(best_game_m3 * n_pl_b3 * trees_per_ray_b3),
                ratio_arbres=round(best_game_m3, 4),
                cause_fin="B3_VS_B2_OUTLIER",
                tour_fin=8,
                assise_key=ak,
                coordonnateur_initial=best_rep_id % n_pl_b3,
                note=(
                    f"assise B3={m3*100:.1f}% vs B2={m2*100:.1f}% ({delta_k*100:+.1f} pts) | "
                    f"partie rep={best_rep_id}: B3={best_game_m3*100:.1f}% vs B2={best_game_m2*100:.1f}%"
                ),
                profil_piste=prof_piste_b3,
                bonus_draw_mode=str(r3.get("bonus_draw_mode") or BONUS_DRAW_NONE),
                repousse_mode=str(r3.get("repousse_mode") or "FREE_6_1"),
                charge_mode=str(r3.get("charge_mode") or "CHARGE_V7_0"),
            )

    st_fmt = _format_cluster_ci_stats(paired_diff_cluster_ci95(diffs_by_cluster))
    assise_divs.sort(key=lambda x: -x["delta_ratio"])

    def _pct_end(d: dict[str, int], k: str) -> float:
        return round(d[k] * 100.0 / max(1, d["n"]), 2)

    p2_t8, p2_som, p2_ev = _pct_end(b2_end, "tour_8"), _pct_end(b2_end, "sommeil"), _pct_end(b2_end, "eveil")
    p3_t8, p3_som, p3_ev = _pct_end(b3_end, "tour_8"), _pct_end(b3_end, "sommeil"), _pct_end(b3_end, "eveil")
    p2_eff = max(0.0, 100.0 - p2_t8 - p2_som - p2_ev)
    p3_eff = max(0.0, 100.0 - p3_t8 - p3_som - p3_ev)
    shifts = {
        "tour_8": round(p3_t8 - p2_t8, 2),
        "sommeil": round(p3_som - p2_som, 2),
        "eveil": round(p3_ev - p2_ev, 2),
        "effondrement": round(p3_eff - p2_eff, 2),
    }
    mean_d = float(st_fmt["delta"])
    is_deg = mean_d > 0.08 or any(abs(v) >= 15.0 for v in shifts.values())

    return (
        {
            "enabled": True,
            "paired_tables": int(st_fmt["n_paired_tables"]),
            "paired_games": int(tot_paired_games),
            "delta_b3_minus_b2_ratio": mean_d,
            "ci95": st_fmt["ci95"],
            "p_value": st_fmt["p_value"],
            "ending_shifts_pts": shifts,
            "degenerate_flag": is_deg,
            "top_divergent_assises": assise_divs[:8],
        },
        top_bm,
    )


def build_v64_forks_summary(fork_row: dict[str, Any]) -> dict[str, Any]:
    """Formate l'ensemble des métriques de micro-forks causaux v6.4 & v6.5 (moyenne, SD, IC95)."""
    specs: tuple[tuple[str, str, str, str], ...] = (
        ("2_1_b2_vs_b0", "fork_2_1_anchors", "sum_delta_v_2_1_b2_vs_b0", "sum_sq_delta_v_2_1_b2_vs_b0"),
        ("2_1_reve", "fork_2_1_reve_anchors", "sum_delta_v_2_1_reve", "sum_sq_delta_v_2_1_reve"),
        ("2_2_negociation", "fork_anchors", "sum_delta_v_neg", "sum_sq_delta_v_neg"),
        ("furt_rive_piege", "fork_furt_rp_anchors", "sum_delta_v_furt_rp", "sum_sq_delta_v_furt_rp"),
        ("furt_rive_sabotage", "fork_furt_rs_anchors", "sum_delta_v_furt_rs", "sum_sq_delta_v_furt_rs"),
        ("furt_sentinelle", "fork_furt_sent_anchors", "sum_delta_v_furt_sent", "sum_sq_delta_v_furt_sent"),
        ("4_1_pose_piege", "fork_4_1_piege_anchors", "sum_delta_v_4_1_piege", "sum_sq_delta_v_4_1_piege"),
        ("6_1_enracinement", "fork_6_1_enrac_anchors", "sum_delta_v_6_1_enrac", "sum_sq_delta_v_6_1_enrac"),
        ("eveil_a_plus_1", "fork_eveil_anchors", "sum_delta_v_eveil_vs_survival", "sum_sq_delta_v_eveil_vs_survival"),
        ("2_2_gardien_pari", "fork_2_2_gpari_anchors", "sum_delta_v_2_2_gpari", "sum_sq_delta_v_2_2_gpari"),
        ("2_1_chaman_chosen_vs_alt", "fork_2_1_chaman_anchors", "sum_delta_v_2_1_chaman_chosen", "sum_sq_delta_v_2_1_chaman_chosen"),
        ("2_1_chaman_tambour_minus_chant", "fork_2_1_chaman_anchors", "sum_delta_v_2_1_chaman_tmc", "sum_sq_delta_v_2_1_chaman_tmc"),
        ("alteration", "fork_alteration_anchors", "sum_delta_v_alteration", "sum_sq_delta_v_alteration"),
        ("3_1_gardien_icone", "fork_3_1_gicon_anchors", "sum_delta_v_3_1_gicon", "sum_sq_delta_v_3_1_gicon"),
        # Extensions v6.5 (tactiques atomiques)
        ("v65_parade_derriere_charge_parry_minus_concede", "fork_v65_derriere_anchors", "sum_delta_v_v65_derriere_pmc", "sum_sq_delta_v_v65_derriere_pmc"),
        ("v65_parade_derriere_charge_chosen_vs_alt", "fork_v65_derriere_anchors", "sum_delta_v_v65_derriere_ch", "sum_sq_delta_v_v65_derriere_ch"),
        ("v65_sabotage_chosen_vs_alt", "fork_v65_sabotage_anchors", "sum_delta_v_v65_sabotage_ch", "sum_sq_delta_v_v65_sabotage_ch"),
        ("v65_sabotage_refroidir_minus_reculer", "fork_v65_sabotage_anchors", "sum_delta_v_v65_sabotage_rmr", "sum_sq_delta_v_v65_sabotage_rmr"),
        ("v65_oiseau_de_chosen_vs_alt", "fork_v65_oiseau_de_anchors", "sum_delta_v_v65_oiseau_de", "sum_sq_delta_v_v65_oiseau_de"),
        ("v65_oiseau_de_libre_vs_min", "fork_v65_oiseau_de_min_anchors", "sum_delta_v_v65_oiseau_de_min", "sum_sq_delta_v_v65_oiseau_de_min"),
        ("v65_oiseau_perchoir_orientation", "fork_v65_perch_orient_anchors", "sum_delta_v_v65_perch_orient", "sum_sq_delta_v_v65_perch_orient"),
        ("v65_oiseau_perchoir_vs_none", "fork_v65_perch_none_anchors", "sum_delta_v_v65_perch_none", "sum_sq_delta_v_v65_perch_none"),
        ("v65_bug_devant_deviate_minus_pass", "fork_v65_bug_devant_anchors", "sum_delta_v_v65_bug_devant_dmp", "sum_sq_delta_v_v65_bug_devant_dmp"),
        ("v65_bug_devant_chosen_vs_alt", "fork_v65_bug_devant_anchors", "sum_delta_v_v65_bug_devant_ch", "sum_sq_delta_v_v65_bug_devant_ch"),
        ("v65_bug_any_vs_pass", "fork_v65_bug_any_anchors", "sum_delta_v_v65_bug_any", "sum_sq_delta_v_v65_bug_any"),
        ("v65_duel_pose_defi", "fork_v65_duel_pose_anchors", "sum_delta_v_v65_duel_pose", "sum_sq_delta_v_v65_duel_pose"),
        ("v65_duel_territoire_tenu", "fork_v65_duel_tenu_anchors", "sum_delta_v_v65_duel_tenu", "sum_sq_delta_v_v65_duel_tenu"),
        ("v65_reve_rang1_defend", "fork_v65_reve1_anchors", "sum_delta_v_v65_reve1", "sum_sq_delta_v_v65_reve1"),
        ("v65_sommeil_marche_step2", "fork_v65_sommeil_marche_anchors", "sum_delta_v_v65_sommeil_marche", "sum_sq_delta_v_v65_sommeil_marche"),
        ("v65_sommeil_marche_delta_sommeil_prob", "fork_v65_sommeil_marche_anchors", "sum_delta_som_v65_sommeil_marche", "sum_sq_delta_som_v65_sommeil_marche"),
    )
    out: dict[str, Any] = {}
    for label, col_n, col_s, col_sq in specs:
        n_a = int(fork_row.get(col_n) or 0)
        if n_a <= 0:
            continue
        s_v = float(fork_row.get(col_s) or 0.0)
        sq_v = float(fork_row.get(col_sq) or 0.0)
        mean_v = s_v / float(n_a)
        var = max(0.0, (sq_v - (s_v * s_v) / n_a) / (n_a - 1)) if n_a >= 2 else 0.0
        sd_v = math.sqrt(var)
        ci_half = round(1.96 * math.sqrt(var / n_a), 5) if n_a >= 2 else None
        out[label] = {
            "n_anchors": n_a,
            "mean_delta_v": round(mean_v, 5),
            "sd_delta_v": round(sd_v, 5),
            "ci95_half": ci_half,
        }
    return out


def _safe_json_loads(raw: Any) -> Any:
    if not raw:
        return None
    try:
        return json.loads(str(raw))
    except (ValueError, TypeError):
        return None


def build_v64_ockham_from_rows(
    cell_rows: list[dict[str, Any]],
    *,
    false_dilemma_threshold_pct: float = 90.0,
    min_samples: int = 20,
) -> dict[str, Any] | None:
    """Fusionne les colonnes `v64_dilemmas_json` de tous les shards et détecte les faux dilemmes (> 90 %)."""
    audits: list[dict[str, Any]] = []
    for r in cell_rows:
        parsed = _safe_json_loads(r.get("v64_dilemmas_json"))
        if isinstance(parsed, dict):
            audits.append(parsed)
    if not audits:
        return None
    merged = merge_v64_ockham_audits(audits)
    return summarize_v64_ockham_audit(
        merged,
        false_dilemma_threshold_pct=false_dilemma_threshold_pct,
        min_samples=min_samples,
    )


def collect_remarkable_bookmarks_from_rows(
    cell_rows: list[dict[str, Any]],
    *,
    extra_bookmarks: list[RemarkableGameBookmark] | None = None,
    max_games: int = 8,
) -> list[RemarkableGameBookmark]:
    """Collecte et sélectionne les K parties remarquables à rejouer en `human_trace_1.0`."""
    collected: list[dict[str, Any] | RemarkableGameBookmark] = []
    if extra_bookmarks:
        collected.extend(extra_bookmarks)
    for r in cell_rows:
        items = _safe_json_loads(r.get("remarkable_bookmarks_json"))
        if isinstance(items, list):
            collected.extend(items)
    return select_top_remarkable_bookmarks(collected, max_games=max_games)


def _slots_present_in_peuples_str(peuples_str: str) -> set[str]:
    parts = [p.strip().upper() for p in peuples_str.split("-") if p.strip()]
    n = len(parts)
    out: set[str] = set()
    if n >= 3:
        for i in range(n):
            pair = MATRICE_PAIRES.get(f"{parts[i]}_{parts[(i + 1) % n]}")
            if pair:
                out.add(pair[0])
                out.add(pair[1])
    return out


def build_v65_diagnostics_block(
    cell_rows: list[dict[str, Any]],
    *,
    seed: int = 20261128,
) -> dict[str, Any] | None:
    """Agrège les diagnostics comparatifs v6.5 (4 parcelles intérieures, Ratissage, Rouges/Bleus, Curupira, Tapir, Duel, Oiseau)."""
    if not cell_rows or not any(r.get("sum_ratio_arbres_communs") is not None for r in cell_rows):
        return None

    def _agg_subset(rows: list[dict[str, Any]], *, compute_cvar: bool = True) -> dict[str, Any]:
        ng = 0
        sum_r = 0.0
        sum_c4 = 0.0
        sum_a = 0
        sum_ac4 = 0
        sum_ops = 0
        sum_dec = 0
        sum_fidd = 0.0
        sum_red_a1 = 0
        cnt_a1 = 0
        sum_red_end = 0
        sum_blue_a1 = 0
        sum_blue_end = 0
        sum_mach_games_a1 = 0
        sum_mach_games = 0
        g_rat = 0
        sum_fr_tour = 0
        sum_rat_ent = 0
        sum_rat_act = 0
        sum_void = 0
        g_void = 0
        sum_dlv = 0
        sum_dent = 0
        g_dent = 0
        sum_brb = 0
        g_brb = 0
        sum_r7_t1 = 0
        g_r7_t1 = 0
        sum_r7_r1 = 0
        g_r7_r1 = 0
        sum_r7_oth = 0
        c_t8 = 0
        c_som = 0
        c_ev = 0
        comm4_clusters: dict[str, dict[int, int]] = {}
        glob_clusters: dict[str, dict[int, int]] = {}

        for r in rows:
            n_g = int(r.get("n_games") or 0)
            if n_g <= 0:
                continue
            n_pl = int(r.get("n_players") or 4)
            n_m = 2 * n_pl
            a1 = int(r.get("count_act1_reached") or 0)
            ng += n_g
            sum_r += float(r.get("sum_ratio_arbres") or 0.0)
            sum_c4 += float(r.get("sum_ratio_arbres_communs") or 0.0)
            sum_a += int(r.get("sum_arbres") or 0)
            sum_ac4 += int(r.get("sum_arbres_communs") or 0)
            sum_ops += int(r.get("sum_physical_ops") or 0)
            sum_dec += int(r.get("sum_player_decisions") or 0)
            sum_fidd += float(r.get("sum_fiddliness") or 0.0)
            sum_red_a1 += int(r.get("sum_power_tokens_end_act1") or 0)
            cnt_a1 += a1
            sum_mach_games_a1 += a1 * n_m
            sum_mach_games += n_g * n_m
            sum_red_end += int(r.get("sum_power_tokens_end_game") or 0)
            sum_blue_a1 += int(r.get("sum_blue_tokens_end_act1") or 0)
            sum_blue_end += int(r.get("sum_blue_tokens_end_game") or 0)
            g_rat += int(r.get("games_with_ratissage") or 0)
            sum_fr_tour += int(r.get("sum_first_ratissage_tour") or 0)
            sum_rat_ent += int(r.get("sum_ok_ratissage_entries_6_3") or 0)
            sum_rat_act += int(r.get("sum_ok_ratissage_activations") or 0)
            sum_void += int(r.get("sum_void_strikes") or 0)
            g_void += int(r.get("games_void_strikes") or 0)
            sum_dlv += int(r.get("sum_duel_blocks_leave") or 0)
            sum_dent += int(r.get("sum_duel_blocks_enter") or 0)
            g_dent += int(r.get("games_duel_blocks_enter") or 0)
            sum_brb += int(r.get("sum_bourbier_blocks") or 0)
            g_brb += int(r.get("games_bourbier_blocks") or 0)
            sum_r7_t1 += int(r.get("sum_r7_turns_at_rank1") or 0)
            g_r7_t1 += int(r.get("games_r7_turns_at_rank1") or 0)
            sum_r7_r1 += int(r.get("sum_r7_rank1_reversals") or 0)
            g_r7_r1 += int(r.get("games_r7_rank1_reversals") or 0)
            sum_r7_oth += int(r.get("sum_r7_other_reversals") or 0)
            c_t8 += int(r.get("count_tour_8") or 0)
            c_som += int(r.get("count_reve_rang_1") or 0)
            c_ev += int(r.get("count_reveil_gardiens") or 0)
            if compute_cvar:
                ck = str(r.get("peuples") or r.get("table_id") or "")
                raw_c4h = _safe_json_loads(r.get("comm4_bp_counts_json"))
                if isinstance(raw_c4h, dict):
                    dst4 = comm4_clusters.setdefault(ck, {})
                    for k_bp, v_cnt in raw_c4h.items():
                        iv = int(v_cnt)
                        if iv > 0:
                            dst4[int(k_bp)] = dst4.get(int(k_bp), 0) + iv
                raw_gh = _safe_json_loads(r.get("ratio_bp_counts_json"))
                if isinstance(raw_gh, dict):
                    dstg = glob_clusters.setdefault(ck, {})
                    for k_bp, v_cnt in raw_gh.items():
                        iv = int(v_cnt)
                        if iv > 0:
                            dstg[int(k_bp)] = dstg.get(int(k_bp), 0) + iv

        if ng <= 0:
            return {"n_games": 0}
        cvar_c4_val: float | None = None
        cvar_c4_ci: list[float] | None = None
        cvar_gl_val: float | None = None
        if compute_cvar and comm4_clusters:
            boot4 = cvar_with_bootstrap_ci95(
                [comm4_clusters[k] for k in sorted(comm4_clusters)],
                alpha=0.20,
                n_boot=200,
                seed=(seed ^ 6501) & 0x7FFFFFFF,
            )
            cvar_c4_val = float(boot4["cvar"])
            if boot4.get("ci95_low") is not None and boot4.get("ci95_high") is not None:
                cvar_c4_ci = [float(boot4["ci95_low"]), float(boot4["ci95_high"])]
        if compute_cvar and glob_clusters:
            bootg = cvar_with_bootstrap_ci95(
                [glob_clusters[k] for k in sorted(glob_clusters)],
                alpha=0.20,
                n_boot=200,
                seed=(seed ^ 6502) & 0x7FFFFFFF,
            )
            cvar_gl_val = float(bootg["cvar"])

        return {
            "n_games": ng,
            "mean_ratio_arbres": round(sum_r / ng, 4),
            "mean_ratio_arbres_communs": round(sum_c4 / ng, 4),
            "cvar20_ratio": cvar_gl_val,
            "cvar20_comm4_ratio": cvar_c4_val,
            "cvar20_comm4_ci95": cvar_c4_ci,
            "mean_score_arbres": round(sum_a / ng, 3),
            "mean_arbres_communs": round(sum_ac4 / ng, 3),
            "mean_fiddliness_ops": round(sum_fidd / ng, 3),
            "mean_physical_ops": round(sum_ops / ng, 2),
            "mean_player_decisions": round(sum_dec / ng, 2),
            "ops_per_decision_global": round(sum_ops / max(1, sum_dec), 3),
            "pct_tour_8": round(c_t8 * 100.0 / ng, 2),
            "pct_reve_rang_1": round(c_som * 100.0 / ng, 2),
            "pct_reveil_gardiens": round(c_ev * 100.0 / ng, 2),
            "pct_games_with_ratissage": round(g_rat * 100.0 / ng, 2),
            "mean_first_ratissage_tour": round(sum_fr_tour / g_rat, 3) if g_rat > 0 else None,
            "mean_ratissage_entries": round(sum_rat_ent / ng, 3),
            "mean_ratissage_activations": round(sum_rat_act / ng, 3),
            "mean_red_tokens_end_act1": round(sum_red_a1 / cnt_a1, 3) if cnt_a1 > 0 else 0.0,
            "red_per_machine_end_act1": round(sum_red_a1 / sum_mach_games_a1, 4) if sum_mach_games_a1 > 0 else 0.0,
            "mean_blue_tokens_end_act1": round(sum_blue_a1 / cnt_a1, 3) if cnt_a1 > 0 else 0.0,
            "mean_red_tokens_end_game": round(sum_red_end / ng, 3),
            "red_per_machine_end_game": round(sum_red_end / max(1, sum_mach_games), 4),
            "mean_blue_tokens_end_game": round(sum_blue_end / ng, 3),
            "mean_void_strikes": round(sum_void / ng, 3),
            "pct_games_void_strikes": round(g_void * 100.0 / ng, 2),
            "mean_duel_blocks_leave": round(sum_dlv / ng, 3),
            "mean_duel_blocks_enter": round(sum_dent / ng, 3),
            "pct_games_duel_blocks_enter": round(g_dent * 100.0 / ng, 2),
            "mean_bourbier_blocks": round(sum_brb / ng, 4),
            "pct_games_bourbier_blocks": round(g_brb * 100.0 / ng, 2),
            "mean_r7_turns_at_rank1": round(sum_r7_t1 / ng, 3),
            "pct_games_r7_rank1": round(g_r7_t1 * 100.0 / ng, 2),
            "mean_r7_rank1_reversals": round(sum_r7_r1 / ng, 3),
            "pct_games_r7_rank1_reversals": round(g_r7_r1 * 100.0 / ng, 2),
            "mean_r7_other_reversals": round(sum_r7_oth / ng, 3),
        }

    # Filtrage sur la variante de référence si plusieurs variantes (sinon toutes les lignes)
    vids = sorted({str(r.get("variant_id", "BASE")) for r in cell_rows})
    ref_vid = "ALL_ACTIVE" if "ALL_ACTIVE" in vids else ("BASE" if "BASE" in vids else vids[0])
    ref_rows = [r for r in cell_rows if str(r.get("variant_id", "BASE")) == ref_vid]
    if not ref_rows:
        ref_rows = cell_rows

    bots_present = sorted({str(r.get("bot", "B2")).upper() for r in ref_rows})
    ref_bot = "B2" if "B2" in bots_present else bots_present[0]
    b2_rows = [r for r in ref_rows if str(r.get("bot", "B2")).upper() == ref_bot]

    by_bot: dict[str, Any] = {}
    for b in bots_present:
        b_rows = [r for r in ref_rows if str(r.get("bot", "B2")).upper() == b]
        by_bot[b] = _agg_subset(b_rows, compute_cvar=True)

    by_n_ref_bot: dict[str, Any] = {}
    by_n_all: dict[str, Any] = {}
    for n_pl in sorted({int(r["n_players"]) for r in ref_rows}):
        n_b2 = [r for r in b2_rows if int(r["n_players"]) == n_pl]
        if n_b2:
            by_n_ref_bot[str(n_pl)] = _agg_subset(n_b2, compute_cvar=True)
        n_all = [r for r in ref_rows if int(r["n_players"]) == n_pl]
        by_n_all[str(n_pl)] = _agg_subset(n_all, compute_cvar=True)

    gap_6j_3j_comm4_ref: float | None = None
    if "3" in by_n_ref_bot and "6" in by_n_ref_bot:
        gap_6j_3j_comm4_ref = round(
            (by_n_ref_bot["6"]["mean_ratio_arbres_communs"] - by_n_ref_bot["3"]["mean_ratio_arbres_communs"])
            * 100.0,
            2,
        )

    # Focus mécaniques v6.5 sur le bot de référence (B2)
    def _has_peuple(row: dict[str, Any], code: str) -> bool:
        return code in str(row.get("peuples") or "").split("-")

    def _has_slot(row: dict[str, Any], slot: str) -> bool:
        return slot in _slots_present_in_peuples_str(str(row.get("peuples") or ""))

    o_yes = [r for r in b2_rows if _has_peuple(r, "O")]
    o_no = [r for r in b2_rows if not _has_peuple(r, "O")]
    r7_rows = [r for r in b2_rows if _has_slot(r, "R7")]
    g7_rows = [r for r in b2_rows if _has_slot(r, "G7")]
    g2_rows = [r for r in b2_rows if _has_slot(r, "G2")]
    g9_rows = [r for r in b2_rows if _has_slot(r, "G9")]
    g12_rows = [r for r in b2_rows if _has_slot(r, "G12")]
    m_rows = [r for r in b2_rows if _has_peuple(r, "M")]

    focus_b2: dict[str, Any] = {}
    if o_yes and o_no:
        focus_b2["oiseau_present"] = _agg_subset(o_yes, compute_cvar=False)
        focus_b2["oiseau_absent"] = _agg_subset(o_no, compute_cvar=False)
    for key_lbl, sub_rows in (
        ("r7_curupira_tables", r7_rows),
        ("g7_tapir_tables", g7_rows),
        ("g2_anaconda_tables", g2_rows),
        ("g9_caiman_tables", g9_rows),
        ("g12_ibijau_tables", g12_rows),
        ("mammifere_duel_tables", m_rows),
    ):
        if sub_rows:
            focus_b2[key_lbl] = _agg_subset(sub_rows, compute_cvar=False)

    return {
        "reference_variant": ref_vid,
        "reference_bot": ref_bot,
        "global": _agg_subset(ref_rows, compute_cvar=True),
        "by_bot": by_bot,
        "by_n_players_ref_bot": by_n_ref_bot,
        "by_n_players_all_bots": by_n_all,
        "gap_6j_3j_comm4_ref_bot_pts": gap_6j_3j_comm4_ref,
        "focus_mechanisms_ref_bot": focus_b2,
    }
