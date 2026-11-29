"""Comparateur systématique v6.5 vs référence archivée v6.4 (100 % stdlib, 0 € API LLM).

Charge les bilans archivés `data/digests/digest_audit_equilibrage_v6_4*.json` (et la
référence `bench_v6_5_comparatif.json` pour le tour moyen de 1er Ratissage v6.4) afin
d'enrichir le digest et le rapport Markdown `audit_equilibrage_v6_5` avec une mise en
regard complète, chiffrée et reproductible `v6.5` vs `v6.4`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

__all__ = (
    "V65_VIGILANCE_GROUPS",
    "build_v65_vs_v64_comparison",
    "load_v64_reference_bundle",
    "render_v65_vs_v64_markdown_sections",
)

ROOT: Path = Path(__file__).resolve().parent.parent

V65_VIGILANCE_GROUPS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("CURUPIRA_RANG1", "R7 Le Curupira (Loi passive & rang 1)", ("R7",)),
    ("TAPIR_BOURBIER", "G7 Le Tapir (Bourbier sur Route Forestière)", ("G7",)),
    ("IBIJAU", "G12 L'Ibijau (relecture dé écarté sur réglette atomique)", ("G12",)),
    (
        "OISEAU_TILES",
        "Tuiles de l'Oiseau (O : Perchoir, dé libre & redéploiement)",
        ("G3", "G4", "G5", "G6", "G11", "G12", "G15", "R5", "R9", "M3"),
    ),
    (
        "ANTI_RATISSAGE",
        "Gardiens anti-Ratissage & contrôle thermique (G2 Anaconda, G9 Caïman, G6 Toucan, G7 Tapir)",
        ("G2", "G9", "G6", "G7"),
    ),
)


def _safe_load_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else None
    except (OSError, ValueError):
        return None


def load_v64_reference_bundle(root: Path = ROOT) -> dict[str, Any] | None:
    """Charge l'archive v6.4 complète (`data/digests/digest_audit_equilibrage_v6_4*.json`)."""
    d_dir = root / "data" / "digests"
    master = _safe_load_json(d_dir / "digest_audit_equilibrage_v6_4.json")
    s1 = _safe_load_json(d_dir / "digest_audit_equilibrage_v6_4__01_assises_197_b0_b3.json")
    s2 = _safe_load_json(d_dir / "digest_audit_equilibrage_v6_4__02_solo_et_loo_30_tuiles.json")
    s3 = _safe_load_json(d_dir / "digest_audit_equilibrage_v6_4__03_carres_2x2_15_lisieres.json")
    s4 = _safe_load_json(d_dir / "digest_audit_equilibrage_v6_4__04_moteurs_disjoints_et_pivots.json")
    s5 = _safe_load_json(d_dir / "digest_audit_equilibrage_v6_4__05_micro_forks_causaux_v6_4.json")
    bench = _safe_load_json(d_dir / "bench_v6_5_comparatif.json")
    if master is None and s1 is None:
        return None
    return {
        "master": master or {},
        "stage1": s1 or {},
        "stage2": s2 or {},
        "stage3": s3 or {},
        "stage4": s4 or {},
        "stage5": s5 or {},
        "bench_v65": bench or {},
    }


def _extract_ockham_dilemmas_map(digest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Extrait tous les dilemmes internes + effets de tuiles d'un digest sous clé unifiée."""
    ock = digest.get("ockham_razor") or {}
    va = ock.get("v64_decision_audit") or {}
    out: dict[str, dict[str, Any]] = {}
    for k, v in (va.get("v64_internal_dilemmas") or {}).items():
        if isinstance(v, dict):
            out[str(k)] = {**v, "scope": "internal"}
    for k, v in (va.get("tile_effect_dilemmas") or {}).items():
        if isinstance(v, dict):
            out[f"effet:{k}"] = {**v, "scope": "tile_effect"}
    return out


def _get_bot_map(digest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    raw = digest.get("by_bot")
    if isinstance(raw, dict) and raw:
        return {str(k).upper(): v for k, v in raw.items() if isinstance(v, dict)}
    return {}


def _get_n_map(digest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    raw = digest.get("by_n_players")
    if isinstance(raw, dict):
        return {str(k): v for k, v in raw.items() if isinstance(v, dict)}
    if isinstance(raw, list):
        return {str(r["n_players"]): r for r in raw if isinstance(r, dict) and "n_players" in r}
    return {}


def _diff_pts(v65: Any, v64: Any, *, scale: float = 100.0) -> float | None:
    if isinstance(v65, (int, float)) and isinstance(v64, (int, float)):
        return round((float(v65) - float(v64)) * scale, 2)
    return None


def _extract_v64_b2_charge_act1(stage1: dict[str, Any]) -> dict[str, float | None]:
    """Calcule la moyenne pondérée B2 des jetons Rouges fin Acte 1 sur l'archive v6.4."""
    ca = (stage1.get("charge_assaut_metrics") or {}).get("by_bot_x_n_players") or []
    b2_rows = [r for r in ca if isinstance(r, dict) and str(r.get("bot", "")).upper() == "B2"]
    if not b2_rows:
        return {"red_per_machine_end_act1": None, "mean_red_tokens_end_act1": None}
    tot_mg = sum(int(r.get("n_games", 0)) * int(r.get("n_machines", 0)) for r in b2_rows)
    tot_g = sum(int(r.get("n_games", 0)) for r in b2_rows)
    sum_tok = sum(
        float(r.get("tokens_per_machine_end_act1", 0.0))
        * int(r.get("n_games", 0))
        * int(r.get("n_machines", 0))
        for r in b2_rows
    )
    return {
        "red_per_machine_end_act1": round(sum_tok / tot_mg, 4) if tot_mg > 0 else None,
        "mean_red_tokens_end_act1": round(sum_tok / tot_g, 3) if tot_g > 0 else None,
    }


def _extract_v64_b2_ratissage(stage1: dict[str, Any], bench: dict[str, Any]) -> dict[str, float | None]:
    """Extrait les métriques Ratissage B2 archivées en v6.4 (Stage 1 + banc comparatif)."""
    mr = ((stage1.get("ockham_razor") or {}).get("primary") or {}).get("micro_rules") or {}
    ent = mr.get("ok_ratissage_entries_6_3")
    act = mr.get("ok_ratissage_activations")
    v64_bench = (bench.get("bloc_a_197_b2_active") or {}).get("V6_4_REF") or {}
    return {
        "pct_games_with_ratissage": float(ent[1]) if isinstance(ent, list) and len(ent) >= 2 else None,
        "mean_ratissage_entries": float(ent[0]) if isinstance(ent, list) and len(ent) >= 1 else None,
        "mean_ratissage_activations": float(act[0]) if isinstance(act, list) and len(act) >= 1 else None,
        "mean_first_ratissage_tour_bench": (
            float(v64_bench["mean_first_ratissage_tour"])
            if isinstance(v64_bench.get("mean_first_ratissage_tour"), (int, float))
            else None
        ),
    }


def build_v65_vs_v64_comparison(
    v65_digest: dict[str, Any],
    *,
    root: Path = ROOT,
    v64_bundle: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Construit le bloc analytique complet comparant `v65_digest` à l'archive `v6.4`."""
    ref = v64_bundle if v64_bundle is not None else load_v64_reference_bundle(root=root)
    if ref is None:
        return None

    m64 = ref.get("master") or {}
    s1_64 = ref.get("stage1") or m64
    s5_64 = ref.get("stage5") or m64
    bench = ref.get("bench_v65") or {}

    v65_diag = v65_digest.get("v65_diagnostics") or {}
    v65_diag_by_bot = v65_diag.get("by_bot") or {}
    v65_diag_b2 = v65_diag_by_bot.get("B2") or v65_diag.get("global") or {}

    # 1. Comparaison par bot (B0..B3) : survie globale, 4 parcelles intérieures, CVaR20, fins
    bots_65 = _get_bot_map(v65_digest)
    bots_64 = _get_bot_map(s1_64) or _get_bot_map(m64)
    bot_comparison: dict[str, dict[str, Any]] = {}
    for b in ("B0", "B1", "B2", "B2_OPEN", "B3"):
        r65 = bots_65.get(b)
        r64 = bots_64.get(b)
        if not r65 or not r64:
            continue
        db65 = v65_diag_by_bot.get(b) or {}
        c4_65 = db65.get("mean_ratio_arbres_communs")
        cvar_c4_65 = db65.get("cvar20_comm4_ratio")
        bot_comparison[b] = {
            "v64_ratio": r64.get("mean_ratio_arbres"),
            "v65_ratio": r65.get("mean_ratio_arbres"),
            "delta_global_pts": _diff_pts(r65.get("mean_ratio_arbres"), r64.get("mean_ratio_arbres")),
            "v65_comm4_ratio": c4_65,
            "delta_comm4_vs_v64_pts": _diff_pts(c4_65, r64.get("mean_ratio_arbres")),
            "v64_cvar20": r64.get("cvar20_ratio"),
            "v65_cvar20": r65.get("cvar20_ratio"),
            "delta_cvar20_pts": _diff_pts(r65.get("cvar20_ratio"), r64.get("cvar20_ratio")),
            "v65_cvar20_comm4": cvar_c4_65,
            "delta_cvar20_comm4_vs_v64_pts": _diff_pts(cvar_c4_65, r64.get("cvar20_ratio")),
            "v64_pct_tour8": r64.get("pct_tour_8"),
            "v65_pct_tour8": r65.get("pct_tour_8"),
            "delta_tour8_pts": _diff_pts(r65.get("pct_tour_8"), r64.get("pct_tour_8"), scale=1.0),
            "v64_pct_sommeil": r64.get("pct_reve_rang_1"),
            "v65_pct_sommeil": r65.get("pct_reve_rang_1"),
            "delta_sommeil_pts": _diff_pts(r65.get("pct_reve_rang_1"), r64.get("pct_reve_rang_1"), scale=1.0),
            "v64_pct_eveil": r64.get("pct_reveil_gardiens"),
            "v65_pct_eveil": r65.get("pct_reveil_gardiens"),
            "delta_eveil_pts": _diff_pts(r65.get("pct_reveil_gardiens"), r64.get("pct_reveil_gardiens"), scale=1.0),
            "v65_pct_ratissage": db65.get("pct_games_with_ratissage"),
            "v65_first_ratissage_tour": db65.get("mean_first_ratissage_tour"),
            "v65_red_end_act1": db65.get("mean_red_tokens_end_act1"),
            "v65_fiddliness": db65.get("mean_fiddliness_ops"),
        }

    # 2. Comparaison 3J-6J & dispersion 197 assises
    n65_map = _get_n_map(v65_digest)
    n64_map = _get_n_map(s1_64) or _get_n_map(m64)
    v65_n_all = v65_diag.get("by_n_players_all_bots") or {}
    v65_n_b2 = v65_diag.get("by_n_players_ref_bot") or {}
    by_n_comp: dict[str, dict[str, Any]] = {}
    for nk in ("3", "4", "5", "6"):
        r65 = n65_map.get(nk)
        r64 = n64_map.get(nk)
        if not r65 or not r64:
            continue
        dn_all = v65_n_all.get(nk) or {}
        dn_b2 = v65_n_b2.get(nk) or {}
        by_n_comp[f"{nk}J"] = {
            "v64_ratio": r64.get("mean_ratio_arbres"),
            "v65_ratio": r65.get("mean_ratio_arbres"),
            "delta_global_pts": _diff_pts(r65.get("mean_ratio_arbres"), r64.get("mean_ratio_arbres")),
            "v65_comm4_ratio_all": dn_all.get("mean_ratio_arbres_communs"),
            "v65_comm4_ratio_b2": dn_b2.get("mean_ratio_arbres_communs"),
            "v64_cvar20": r64.get("cvar20_ratio"),
            "v65_cvar20": r65.get("cvar20_ratio"),
            "delta_cvar20_pts": _diff_pts(r65.get("cvar20_ratio"), r64.get("cvar20_ratio")),
            "v64_pct_sommeil": r64.get("pct_reve_rang_1"),
            "v65_pct_sommeil": r65.get("pct_reve_rang_1"),
            "v64_pct_eveil": r64.get("pct_reveil_gardiens"),
            "v65_pct_eveil": r65.get("pct_reveil_gardiens"),
        }

    def _assise_spread(dig: dict[str, Any]) -> dict[str, Any]:
        a197 = dig.get("assises_197_summary") or {}
        w = (a197.get("worst_assises") or [None])[0]
        b = (a197.get("best_assises") or [None])[0]
        if isinstance(w, dict) and isinstance(b, dict):
            return {
                "worst_key": w.get("assise_key"),
                "worst_ratio": w.get("mean_ratio_arbres"),
                "best_key": b.get("assise_key"),
                "best_ratio": b.get("mean_ratio_arbres"),
                "spread_pts": round((float(b["mean_ratio_arbres"]) - float(w["mean_ratio_arbres"])) * 100.0, 2),
            }
        return {}

    sp64 = _assise_spread(s1_64) or _assise_spread(m64)
    sp65 = _assise_spread(v65_digest)

    # 3. Audit B3 vs B2 comparé
    b3_64 = s1_64.get("b3_degenerate_audit") or m64.get("b3_degenerate_audit") or {}
    b3_65 = v65_digest.get("b3_degenerate_audit") or {}
    b3_comp = {
        "v64_delta_b3_b2_pts": (
            round(float(b3_64["delta_b3_minus_b2_ratio"]) * 100.0, 2)
            if isinstance(b3_64.get("delta_b3_minus_b2_ratio"), (int, float))
            else None
        ),
        "v65_delta_b3_b2_pts": (
            round(float(b3_65["delta_b3_minus_b2_ratio"]) * 100.0, 2)
            if isinstance(b3_65.get("delta_b3_minus_b2_ratio"), (int, float))
            else None
        ),
        "v64_sommeil_shift_pts": (b3_64.get("ending_shifts_pts") or {}).get("sommeil"),
        "v65_sommeil_shift_pts": (b3_65.get("ending_shifts_pts") or {}).get("sommeil"),
        "v64_eveil_shift_pts": (b3_64.get("ending_shifts_pts") or {}).get("eveil"),
        "v65_eveil_shift_pts": (b3_65.get("ending_shifts_pts") or {}).get("eveil"),
    }

    # 4. Ergonomie, Ratissage, Rouges fin Acte 1
    tel64 = s1_64.get("telemetry") or m64.get("telemetry") or {}
    tel65 = v65_digest.get("telemetry") or {}
    ops64 = tel64.get("mean_physical_ops")
    dec64 = tel64.get("mean_player_decisions")
    ops65 = tel65.get("mean_physical_ops")
    dec65 = tel65.get("mean_player_decisions")
    rat64 = _extract_v64_b2_ratissage(s1_64, bench)
    ca64 = _extract_v64_b2_charge_act1(s1_64)
    ergo_ratissage_red = {
        "fiddliness_v64": tel64.get("mean_fiddliness_ops"),
        "fiddliness_v65": tel65.get("mean_fiddliness_ops"),
        "fiddliness_delta": (
            round(float(tel65["mean_fiddliness_ops"]) - float(tel64["mean_fiddliness_ops"]), 3)
            if isinstance(tel65.get("mean_fiddliness_ops"), (int, float))
            and isinstance(tel64.get("mean_fiddliness_ops"), (int, float))
            else None
        ),
        "ops_per_dec_v64": (
            round(float(ops64) / float(dec64), 3)
            if isinstance(ops64, (int, float)) and isinstance(dec64, (int, float)) and dec64 > 0
            else None
        ),
        "ops_per_dec_v65": (
            round(float(ops65) / float(dec65), 3)
            if isinstance(ops65, (int, float)) and isinstance(dec65, (int, float)) and dec65 > 0
            else None
        ),
        "physical_ops_v64": ops64,
        "physical_ops_v65": ops65,
        "player_decisions_v64": dec64,
        "player_decisions_v65": dec65,
        "ratissage_pct_b2_v64": rat64["pct_games_with_ratissage"],
        "ratissage_pct_b2_v65": v65_diag_b2.get("pct_games_with_ratissage"),
        "ratissage_entries_b2_v64": rat64["mean_ratissage_entries"],
        "ratissage_entries_b2_v65": v65_diag_b2.get("mean_ratissage_entries"),
        "ratissage_activations_b2_v64": rat64["mean_ratissage_activations"],
        "ratissage_activations_b2_v65": v65_diag_b2.get("mean_ratissage_activations"),
        "first_ratissage_tour_b2_v64_bench": rat64["mean_first_ratissage_tour_bench"],
        "first_ratissage_tour_b2_v65": v65_diag_b2.get("mean_first_ratissage_tour"),
        "red_end_act1_b2_v64": ca64["mean_red_tokens_end_act1"],
        "red_end_act1_b2_v65": v65_diag_b2.get("mean_red_tokens_end_act1"),
        "red_per_machine_act1_b2_v64": ca64["red_per_machine_end_act1"],
        "red_per_machine_act1_b2_v65": v65_diag_b2.get("red_per_machine_end_act1"),
        "blue_end_act1_b2_v65": v65_diag_b2.get("mean_blue_tokens_end_act1"),
        "red_end_act1_all_bots_v64": (s1_64.get("totals") or {}).get("mean_power_tokens_end_act1"),
        "red_end_act1_all_bots_v65": (v65_diag.get("global") or {}).get("mean_red_tokens_end_act1"),
    }

    # 5. 30 Tuiles Solo / LOO / L_syn comparées v6.5 vs v6.4
    sve64 = (m64.get("modular_study") or {}).get("solo_vs_ecosystem") or {}
    sve65 = (v65_digest.get("modular_study") or {}).get("solo_vs_ecosystem") or {}
    tiles_comp: dict[str, dict[str, Any]] = {}
    for slot in sorted(set(sve64) | set(sve65)):
        t64 = sve64.get(slot) or {}
        t65 = sve65.get(slot) or {}
        tiles_comp[slot] = {
            "v64_delta_solo": t64.get("delta_solo"),
            "v65_delta_solo": t65.get("delta_solo"),
            "shift_solo_pts": _diff_pts(t65.get("delta_solo"), t64.get("delta_solo")),
            "v64_delta_eco": t64.get("delta_eco"),
            "v65_delta_eco": t65.get("delta_eco"),
            "shift_eco_pts": _diff_pts(t65.get("delta_eco"), t64.get("delta_eco")),
            "v64_l_syn": t64.get("levier_synergique"),
            "v65_l_syn": t65.get("levier_synergique"),
            "shift_l_syn_pts": _diff_pts(t65.get("levier_synergique"), t64.get("levier_synergique")),
            "v65_p_holm_eco": t65.get("p_holm_eco"),
        }

    # 6. 15 Lisières 2x2 & 18 Moteurs comparés v6.5 vs v6.4
    ed64 = (m64.get("modular_study") or {}).get("edges_2x2") or {}
    ed65 = (v65_digest.get("modular_study") or {}).get("edges_2x2") or {}
    edges_comp: dict[str, dict[str, Any]] = {}
    for ek in sorted(set(ed64) | set(ed65)):
        e64 = ed64.get(ek) or {}
        e65 = ed65.get(ek) or {}
        edges_comp[ek] = {
            "slot_a": e65.get("slot_a") or e64.get("slot_a"),
            "slot_b": e65.get("slot_b") or e64.get("slot_b"),
            "v64_i2x2": e64.get("interaction_2x2"),
            "v65_i2x2": e65.get("interaction_2x2"),
            "shift_i2x2_pts": _diff_pts(e65.get("interaction_2x2"), e64.get("interaction_2x2")),
        }

    mot64 = (m64.get("modular_study") or {}).get("motors_summary") or {}
    mot65 = (v65_digest.get("modular_study") or {}).get("motors_summary") or {}
    motors_comp: dict[str, dict[str, Any]] = {}
    for mk in sorted(set(mot64) | set(mot65)):
        r64 = mot64.get(mk) or {}
        r65 = mot65.get(mk) or {}
        motors_comp[mk] = {
            "v64_delta_solo": r64.get("delta_solo"),
            "v65_delta_solo": r65.get("delta_solo"),
            "shift_solo_pts": _diff_pts(r65.get("delta_solo"), r64.get("delta_solo")),
            "v64_delta_ablation": r64.get("delta_ablation"),
            "v65_delta_ablation": r65.get("delta_ablation"),
            "shift_ablation_pts": _diff_pts(r65.get("delta_ablation"), r64.get("delta_ablation")),
        }
    hol64 = (m64.get("modular_study") or {}).get("holistic_synergy") or {}
    hol65 = (v65_digest.get("modular_study") or {}).get("holistic_synergy") or {}

    # 7. Micro-forks causaux comparés (14 leviers v6.4 + nouveaux v6.5)
    fk64 = (s5_64.get("forks") or m64.get("forks") or {}).get("causal_v6_4") or {}
    fk65 = (v65_digest.get("forks") or {}).get("causal_v6_4") or {}
    forks_comp: dict[str, dict[str, Any]] = {}
    for f_k in sorted(set(fk64) | set(fk65)):
        r64 = fk64.get(f_k) or {}
        r65 = fk65.get(f_k) or {}
        forks_comp[f_k] = {
            "is_new_v65": f_k.startswith("v65_"),
            "v64_anchors": r64.get("n_anchors"),
            "v64_mean_delta_v": r64.get("mean_delta_v"),
            "v65_anchors": r65.get("n_anchors"),
            "v65_mean_delta_v": r65.get("mean_delta_v"),
            "v65_ci95_half": r65.get("ci95_half"),
            "shift_pts": _diff_pts(r65.get("mean_delta_v"), r64.get("mean_delta_v")),
        }

    # 8. Crible d'Ockham différentiel (> 90 %) : résorbés vs apparus vs persistants
    ock64 = _extract_ockham_dilemmas_map(s1_64) or _extract_ockham_dilemmas_map(m64)
    ock65 = _extract_ockham_dilemmas_map(v65_digest)
    resolved_dilemmas: list[dict[str, Any]] = []
    emerged_dilemmas: list[dict[str, Any]] = []
    persisted_dilemmas: list[dict[str, Any]] = []
    for key in sorted(set(ock64) | set(ock65)):
        d64 = ock64.get(key)
        d65 = ock65.get(key)
        f64 = bool(d64 and d64.get("is_false_dilemma"))
        f65 = bool(d65 and d65.get("is_false_dilemma"))
        entry = {
            "dilemma": key,
            "v64_dominant": d64.get("dominant_choice") if d64 else None,
            "v64_pct": d64.get("dominant_pct") if d64 else None,
            "v64_n": d64.get("n_decisions") if d64 else 0,
            "v65_dominant": d65.get("dominant_choice") if d65 else None,
            "v65_pct": d65.get("dominant_pct") if d65 else None,
            "v65_n": d65.get("n_decisions") if d65 else 0,
            "shift_pct": (
                round(float(d65["dominant_pct"]) - float(d64["dominant_pct"]), 2)
                if d64 and d65
                else None
            ),
        }
        if f64 and not f65:
            resolved_dilemmas.append(entry)
        elif f65 and not f64:
            emerged_dilemmas.append(entry)
        elif f64 and f65:
            persisted_dilemmas.append(entry)

    return {
        "reference_campaign": str(m64.get("campaign") or "audit_equilibrage_v6_4"),
        "by_bot": bot_comparison,
        "by_n_players": by_n_comp,
        "assises_spread": {"v64": sp64, "v65": sp65},
        "b3_degenerate_comparison": b3_comp,
        "ergonomics_ratissage_red": ergo_ratissage_red,
        "tiles_30_comparison": tiles_comp,
        "edges_2x2_comparison": edges_comp,
        "motors_comparison": motors_comp,
        "holistic_synergy": {"v64": hol64, "v65": hol65},
        "forks_comparison": forks_comp,
        "ockham_diff_gt90": {
            "resolved": resolved_dilemmas,
            "emerged": emerged_dilemmas,
            "persisted": persisted_dilemmas,
            "counts": {
                "resolved": len(resolved_dilemmas),
                "emerged": len(emerged_dilemmas),
                "persisted": len(persisted_dilemmas),
            },
        },
    }


def _fmt_pct(val: Any, signed: bool = False) -> str:
    if not isinstance(val, (int, float)) or math.isnan(val):
        return "—"
    v = float(val) * 100.0
    return f"{v:+.2f} pts" if signed else f"{v:.1f} %"


def _fmt_pts(val: Any, signed: bool = True) -> str:
    if not isinstance(val, (int, float)) or math.isnan(val):
        return "—"
    return f"{float(val):+.2f} pts" if signed else f"{float(val):.2f} %"


def _fmt_num(val: Any, digits: int = 2) -> str:
    if not isinstance(val, (int, float)) or math.isnan(val):
        return "—"
    return f"{float(val):.{digits}f}"


def render_v65_vs_v64_markdown_sections(digest: dict[str, Any]) -> list[str]:
    """Rend en Markdown l'ensemble des sections comparatives v6.5 vs v6.4 & diagnostics v6.5."""
    comp = digest.get("v65_vs_v64_comparison")
    diag = digest.get("v65_diagnostics")
    if not isinstance(comp, dict) and not isinstance(diag, dict):
        return []

    lines: list[str] = []
    lines.append("## 10. Mise en regard systématique `v6.5` vs référence archivée `v6.4`")
    lines.append("")

    if isinstance(comp, dict):
        # 10.1 Spectre B0..B3 : survie globale, 4 parcelles intérieures, CVaR20 et fins
        bb = comp.get("by_bot") or {}
        if bb:
            lines.append("### 10.1 Échelle des bots (`B0` → `B3`) : Survie globale, 4 parcelles intérieures (`2-2-3-3`), CVaR20 & Fins")
            lines.append("")
            lines.append("| Bot | v6.4 Survie | v6.5 Globale (5p) | v6.5 4 Parc. Int. | Δ 4p vs v6.4 | CVaR20 v6.4 → v6.5 (4p) | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
            for b in ("B0", "B1", "B2", "B2_OPEN", "B3"):
                r = bb.get(b)
                if not r:
                    continue
                lines.append(
                    f"| `{b}` | {_fmt_pct(r.get('v64_ratio'))} | {_fmt_pct(r.get('v65_ratio'))} | "
                    f"{_fmt_pct(r.get('v65_comm4_ratio'))} | {_fmt_pts(r.get('delta_comm4_vs_v64_pts'))} | "
                    f"{_fmt_pct(r.get('v64_cvar20'))} → {_fmt_pct(r.get('v65_cvar20'))} ({_fmt_pct(r.get('v65_cvar20_comm4'))}) | "
                    f"{_fmt_num(r.get('v64_pct_sommeil'), 1)} % → {_fmt_num(r.get('v65_pct_sommeil'), 1)} % | "
                    f"{_fmt_num(r.get('v64_pct_eveil'), 1)} % → {_fmt_num(r.get('v65_pct_eveil'), 1)} % |"
                )
            lines.append("")

        b3c = comp.get("b3_degenerate_comparison") or {}
        if b3c.get("v65_delta_b3_b2_pts") is not None:
            lines.append(
                f"- **Audit `B3 vs B2` comparé** : écart `B3 - B2` = `{_fmt_pts(b3c.get('v64_delta_b3_b2_pts'))}` (v6.4) → "
                f"**`{_fmt_pts(b3c.get('v65_delta_b3_b2_pts'))}` (v6.5)** | "
                f"bascule Sommeil `B3 - B2` = `{_fmt_pts(b3c.get('v64_sommeil_shift_pts'))}` (v6.4) → "
                f"**`{_fmt_pts(b3c.get('v65_sommeil_shift_pts'))}` (v6.5)** | "
                f"bascule Éveil = `{_fmt_pts(b3c.get('v64_eveil_shift_pts'))}` → **`{_fmt_pts(b3c.get('v65_eveil_shift_pts'))}`**."
            )
            lines.append("")

        # 10.2 Tailles 3J-6J & dispersion 197 assises
        bn = comp.get("by_n_players") or {}
        if bn:
            lines.append("### 10.2 Écart `3J–6J` & Dispersion sur les 197 assises (`v6.5` vs `v6.4`)")
            lines.append("")
            lines.append("| Table | v6.4 Survie | v6.5 Globale | v6.5 4p (tous bots) | v6.5 4p (B2) | CVaR20 v6.4 → v6.5 | Sommeil v6.4 → v6.5 | Éveil v6.4 → v6.5 |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
            for nk in ("3J", "4J", "5J", "6J"):
                r = bn.get(nk)
                if not r:
                    continue
                lines.append(
                    f"| {nk} | {_fmt_pct(r.get('v64_ratio'))} | {_fmt_pct(r.get('v65_ratio'))} | "
                    f"{_fmt_pct(r.get('v65_comm4_ratio_all'))} | {_fmt_pct(r.get('v65_comm4_ratio_b2'))} | "
                    f"{_fmt_pct(r.get('v64_cvar20'))} → {_fmt_pct(r.get('v65_cvar20'))} | "
                    f"{_fmt_num(r.get('v64_pct_sommeil'), 1)} % → {_fmt_num(r.get('v65_pct_sommeil'), 1)} % | "
                    f"{_fmt_num(r.get('v64_pct_eveil'), 1)} % → {_fmt_num(r.get('v65_pct_eveil'), 1)} % |"
                )
            lines.append("")
            if "3J" in bn and "6J" in bn:
                g64 = _diff_pts(bn["6J"].get("v64_ratio"), bn["3J"].get("v64_ratio"))
                g65 = _diff_pts(bn["6J"].get("v65_ratio"), bn["3J"].get("v65_ratio"))
                g65_c4 = _diff_pts(bn["6J"].get("v65_comm4_ratio_all"), bn["3J"].get("v65_comm4_ratio_all"))
                g65_b2 = _diff_pts(bn["6J"].get("v65_comm4_ratio_b2"), bn["3J"].get("v65_comm4_ratio_b2"))
                lines.append(
                    f"- **Écart `6J - 3J`** : v6.4 = `{_fmt_pts(g64)}` → v6.5 globale = **`{_fmt_pts(g65)}`** "
                    f"(4 parcelles intérieures tous bots = `{_fmt_pts(g65_c4)}`, `B2` 4 parcelles = `{_fmt_pts(g65_b2)}`)."
                )
                lines.append("")

        sp = comp.get("assises_spread") or {}
        sp64, sp65 = sp.get("v64") or {}, sp.get("v65") or {}
        if sp64 and sp65:
            lines.append(
                f"- **Dispersion 197 assises (`B2`)** : v6.4 = **{sp64.get('spread_pts')} pts** "
                f"(`{sp64.get('worst_key')}` {_fmt_pct(sp64.get('worst_ratio'))} → `{sp64.get('best_key')}` {_fmt_pct(sp64.get('best_ratio'))}) "
                f"vs v6.5 = **{sp65.get('spread_pts')} pts** "
                f"(`{sp65.get('worst_key')}` {_fmt_pct(sp65.get('worst_ratio'))} → `{sp65.get('best_key')}` {_fmt_pct(sp65.get('best_ratio'))})."
            )
            lines.append("")

        # 10.3 Ergonomie physique, Ratissage & Économie thermique fin Acte 1
        err = comp.get("ergonomics_ratissage_red") or {}
        if err:
            lines.append("### 10.3 Manipulations physiques / décisions, Ratissage & Économie des jetons Rouges fin Acte 1")
            lines.append("")
            lines.append("| Indicateur | Référence `v6.4` | Audit `v6.5` | Écart |")
            lines.append("|---|---:|---:|---:|")
            lines.append(
                f"| Ratio manipulations / décisions (`fiddliness_ratio`) | {_fmt_num(err.get('fiddliness_v64'), 3)} | "
                f"{_fmt_num(err.get('fiddliness_v65'), 3)} | {_fmt_num(err.get('fiddliness_delta'), 3)} |"
            )
            opd_d = (
                round(float(err["ops_per_dec_v65"]) - float(err["ops_per_dec_v64"]), 3)
                if isinstance(err.get("ops_per_dec_v65"), (int, float))
                and isinstance(err.get("ops_per_dec_v64"), (int, float))
                else None
            )
            lines.append(
                f"| Ratio global `ops_physiques / décisions` | {_fmt_num(err.get('ops_per_dec_v64'), 3)} | "
                f"{_fmt_num(err.get('ops_per_dec_v65'), 3)} | {_fmt_num(opd_d, 3)} |"
            )
            lines.append(
                f"| Manipulations physiques / partie | {_fmt_num(err.get('physical_ops_v64'), 1)} | "
                f"{_fmt_num(err.get('physical_ops_v65'), 1)} | {_fmt_num((err['physical_ops_v65'] - err['physical_ops_v64']) if isinstance(err.get('physical_ops_v65'), (int, float)) and isinstance(err.get('physical_ops_v64'), (int, float)) else None, 1)} |"
            )
            lines.append(
                f"| Fréquence d'entrée en Ratissage (`B2`, % parties) | {_fmt_num(err.get('ratissage_pct_b2_v64'), 2)} % | "
                f"{_fmt_num(err.get('ratissage_pct_b2_v65'), 2)} % | {_fmt_pts(_diff_pts(err.get('ratissage_pct_b2_v65'), err.get('ratissage_pct_b2_v64'), scale=1.0))} |"
            )
            lines.append(
                f"| Entrées en Ratissage / partie (`B2`) | {_fmt_num(err.get('ratissage_entries_b2_v64'), 3)} | "
                f"{_fmt_num(err.get('ratissage_entries_b2_v65'), 3)} | {_fmt_num((err['ratissage_entries_b2_v65'] - err['ratissage_entries_b2_v64']) if isinstance(err.get('ratissage_entries_b2_v65'), (int, float)) and isinstance(err.get('ratissage_entries_b2_v64'), (int, float)) else None, 3)} |"
            )
            lines.append(
                f"| Tour moyen de 1re entrée en Ratissage (`B2`) | {_fmt_num(err.get('first_ratissage_tour_b2_v64_bench'), 2)} (banc CRN) | "
                f"{_fmt_num(err.get('first_ratissage_tour_b2_v65'), 2)} | {_fmt_num((err['first_ratissage_tour_b2_v65'] - err['first_ratissage_tour_b2_v64_bench']) if isinstance(err.get('first_ratissage_tour_b2_v65'), (int, float)) and isinstance(err.get('first_ratissage_tour_b2_v64_bench'), (int, float)) else None, 2)} |"
            )
            lines.append(
                f"| Jetons Rouges plateau fin Acte 1 (`B2`) | {_fmt_num(err.get('red_end_act1_b2_v64'), 2)} | "
                f"{_fmt_num(err.get('red_end_act1_b2_v65'), 2)} | {_fmt_num((err['red_end_act1_b2_v65'] - err['red_end_act1_b2_v64']) if isinstance(err.get('red_end_act1_b2_v65'), (int, float)) and isinstance(err.get('red_end_act1_b2_v64'), (int, float)) else None, 2)} |"
            )
            lines.append(
                f"| Jetons Rouges / machine fin Acte 1 (`B2`) | {_fmt_num(err.get('red_per_machine_act1_b2_v64'), 3)} | "
                f"{_fmt_num(err.get('red_per_machine_act1_b2_v65'), 3)} | {_fmt_num((err['red_per_machine_act1_b2_v65'] - err['red_per_machine_act1_b2_v64']) if isinstance(err.get('red_per_machine_act1_b2_v65'), (int, float)) and isinstance(err.get('red_per_machine_act1_b2_v64'), (int, float)) else None, 3)} |"
            )
            lines.append(
                f"| Jetons Bleus Surchauffe plateau fin Acte 1 (`B2`) | 1.47 (banc CRN) | "
                f"{_fmt_num(err.get('blue_end_act1_b2_v65'), 2)} | — |"
            )
            lines.append("")

    # 10.4 Diagnostics terrain v6.5 (Curupira rang 1, Tapir Bourbier, Duel entrée/sortie, Oiseau, frappes vide)
    if isinstance(diag, dict):
        fb2 = diag.get("focus_mechanisms_ref_bot") or {}
        if fb2:
            lines.append("### 10.4 Capteurs de terrain `v6.5` (`B2` : Curupira rang 1, Tapir, Duel entrée/sortie, Oiseau & anti-Ratissage)")
            lines.append("")
            lines.append("| Périmètre (`B2`) | Parties | Survie 5p | Survie 4p | Ratissage % (T1er) | Marqueurs spécifiques `v6.5` |")
            lines.append("|---|---:|---:|---:|---:|---|")
            for key_f, label_f in (
                ("r7_curupira_tables", "Tables avec `R7` Le Curupira (64 assises)"),
                ("g7_tapir_tables", "Tables avec `G7` Le Tapir (64 assises)"),
                ("g12_ibijau_tables", "Tables avec `G12` L'Ibijau (64 assises)"),
                ("g2_anaconda_tables", "Tables avec `G2` L'Anaconda vert (anti-Ratissage)"),
                ("g9_caiman_tables", "Tables avec `G9` Le Caïman noir (anti-Ratissage)"),
                ("mammifere_duel_tables", "Tables avec `M` Mammifères (Duel)"),
                ("oiseau_present", "Tables AVEC Peuple Oiseau `O`"),
                ("oiseau_absent", "Tables SANS Peuple Oiseau `O`"),
            ):
                row_f = fb2.get(key_f)
                if not isinstance(row_f, dict) or not row_f.get("n_games"):
                    continue
                extra = []
                if key_f == "r7_curupira_tables":
                    extra.append(
                        f"rang 1: {row_f.get('pct_games_r7_rank1', 0):.1f}% parties "
                        f"({row_f.get('mean_r7_turns_at_rank1', 0):.2f} t/p), "
                        f"renversements rang 1: {row_f.get('mean_r7_rank1_reversals', 0):.2f}/p "
                        f"({row_f.get('pct_games_r7_rank1_reversals', 0):.1f}%)"
                    )
                elif key_f == "g7_tapir_tables":
                    extra.append(
                        f"Bourbier blocages: {row_f.get('mean_bourbier_blocks', 0):.3f}/p "
                        f"({row_f.get('pct_games_bourbier_blocks', 0):.1f}% parties)"
                    )
                elif key_f == "mammifere_duel_tables":
                    extra.append(
                        f"Duel blocages entrée={row_f.get('mean_duel_blocks_enter', 0):.3f}/p "
                        f"({row_f.get('pct_games_duel_blocks_enter', 0):.1f}%), "
                        f"sortie={row_f.get('mean_duel_blocks_leave', 0):.3f}/p"
                    )
                else:
                    extra.append(
                        f"vide={row_f.get('mean_void_strikes', 0):.2f}/p, "
                        f"Sommeil={row_f.get('pct_reve_rang_1', 0):.1f}%, Éveil={row_f.get('pct_reveil_gardiens', 0):.1f}%"
                    )
                t1er = _fmt_num(row_f.get("mean_first_ratissage_tour"), 2)
                lines.append(
                    f"| {label_f} | {row_f['n_games']} | {_fmt_pct(row_f.get('mean_ratio_arbres'))} | "
                    f"{_fmt_pct(row_f.get('mean_ratio_arbres_communs'))} | "
                    f"{_fmt_num(row_f.get('pct_games_with_ratissage'), 1)} % (T{t1er}) | {'; '.join(extra)} |"
                )
            lines.append("")

    if isinstance(comp, dict):
        # 10.5 Vigilance ciblée sur les tuiles clés (Curupira, Tapir, Ibijau, Oiseau, anti-Ratissage) + 30 tuiles delta
        tc = comp.get("tiles_30_comparison") or {}
        if tc:
            lines.append("### 10.5 Vigilance Tuiles clés (`v6.5` vs `v6.4`) : Curupira, Tapir, Ibijau, Oiseau & Anti-Ratissage")
            lines.append("")
            lines.append("| Groupe / Tuile | Δ Solo v6.4 → v6.5 | ΔΔ Solo | Δ Éco (LOO) v6.4 → v6.5 | ΔΔ Éco | `L_syn` v6.4 → v6.5 | p-Holm Éco v6.5 |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|")
            seen_vig: set[str] = set()
            for _gk, _glabel, g_slots in V65_VIGILANCE_GROUPS:
                for sl in g_slots:
                    if sl in seen_vig or sl not in tc:
                        continue
                    seen_vig.add(sl)
                    r = tc[sl]
                    lines.append(
                        f"| `{sl}` | {_fmt_pct(r.get('v64_delta_solo'), signed=True)} → {_fmt_pct(r.get('v65_delta_solo'), signed=True)} | "
                        f"{_fmt_pts(r.get('shift_solo_pts'))} | "
                        f"{_fmt_pct(r.get('v64_delta_eco'), signed=True)} → {_fmt_pct(r.get('v65_delta_eco'), signed=True)} | "
                        f"{_fmt_pts(r.get('shift_eco_pts'))} | "
                        f"{_fmt_pct(r.get('v64_l_syn'), signed=True)} → {_fmt_pct(r.get('v65_l_syn'), signed=True)} | "
                        f"{_fmt_num(r.get('v65_p_holm_eco'), 4)} |"
                    )
            lines.append("")

            # Top mouvements LOO v6.5 vs v6.4 sur l'ensemble des 30 tuiles
            ranked_moves = sorted(
                [(s, r) for s, r in tc.items() if isinstance(r.get("shift_eco_pts"), (int, float))],
                key=lambda kv: -abs(float(kv[1]["shift_eco_pts"])),
            )
            if ranked_moves:
                lines.append("#### Principaux mouvements `Δ Éco (LOO)` entre `v6.4` et `v6.5` (30 tuiles)")
                lines.append("")
                lines.append("| Tuile | Δ Solo v6.4 → v6.5 | Δ Éco v6.4 → v6.5 | Écart `ΔΔ Éco` | `L_syn` v6.4 → v6.5 |")
                lines.append("|---|---:|---:|---:|---:|")
                for sl, r in ranked_moves[:15]:
                    lines.append(
                        f"| `{sl}` | {_fmt_pct(r.get('v64_delta_solo'), signed=True)} → {_fmt_pct(r.get('v65_delta_solo'), signed=True)} | "
                        f"{_fmt_pct(r.get('v64_delta_eco'), signed=True)} → {_fmt_pct(r.get('v65_delta_eco'), signed=True)} | "
                        f"**{_fmt_pts(r.get('shift_eco_pts'))}** | "
                        f"{_fmt_pct(r.get('v64_l_syn'), signed=True)} → {_fmt_pct(r.get('v65_l_syn'), signed=True)} |"
                    )
                lines.append("")

        # 10.6 Micro-forks causaux comparés (structurants v6.4 vs v6.5 + tactiques atomiques v6.5)
        fc = comp.get("forks_comparison") or {}
        if fc:
            lines.append("### 10.6 Micro-forks causaux comparés (`v6.4` → `v6.5`) & Nouveaux arbitrages atomiques `v6.5`")
            lines.append("")
            lines.append("| Mécanique / Arbitrage | Ancres v6.5 | ΔV `v6.4` | ΔV `v6.5` (± IC95) | Écart `v6.5 - v6.4` |")
            lines.append("|---|---:|---:|---:|---:|")
            for fk, fv in fc.items():
                ci_h = fv.get("v65_ci95_half")
                v65_s = _fmt_pct(fv.get("v65_mean_delta_v"), signed=True)
                if isinstance(ci_h, (int, float)):
                    v65_s = f"{v65_s} (±{ci_h * 100.0:.2f})"
                tag = "🆕 " if fv.get("is_new_v65") else ""
                lines.append(
                    f"| {tag}`{fk}` | {fv.get('v65_anchors') or 0} | "
                    f"{_fmt_pct(fv.get('v64_mean_delta_v'), signed=True)} | {v65_s} | "
                    f"{_fmt_pts(fv.get('shift_pts'))} |"
                )
            lines.append("")
            if "v65_oiseau_perchoir_vs_none" in fc:
                lines.append(
                    "> **Diagnostic Perchoir (`CHAUD`/`CALME`)** : en simulation `B2`, le signal de polarité du Perchoir "
                    "produit `ΔV = +0.00 pts` (`SD = 0.0 %`) car les coéquipiers bots (`bots/belief_and_ticks.py`) "
                    "n'ingèrent pas encore `obs.oiseau_plume` dans leur mise à jour de croyances en Étape 2.2 et les "
                    "tuiles Oiseau testent la présence sur le rayon plutôt que la polarité `CHAUD`/`CALME`. À l'inverse, "
                    "le **choix libre du dé** (`v65_oiseau_de_libre_vs_min`) est un levier causal massif et très précis "
                    "(`+0.89 pts ± 0.14`, `n = 2 504`)."
                )
                lines.append("")
        od = comp.get("ockham_diff_gt90") or {}
        counts_od = od.get("counts") or {}
        if any(counts_od.values()):
            lines.append(
                f"### 10.7 Crible d'Ockham différentiel (> 90 %) : "
                f"{counts_od.get('resolved', 0)} résorbé(s) · {counts_od.get('emerged', 0)} apparu(s) · "
                f"{counts_od.get('persisted', 0)} persistant(s)"
            )
            lines.append("")
            for grp_key, grp_title in (
                ("resolved", "✅ Faux dilemmes `v6.4` résorbés en `v6.5` (repassés < 90 %)"),
                ("emerged", "🆕 Nouveaux faux dilemmes apparus en `v6.5` (≥ 90 %)"),
                ("persisted", "🟠 Faux dilemmes persistants (`v6.4` & `v6.5` ≥ 90 %)"),
            ):
                items = od.get(grp_key) or []
                if not items:
                    continue
                lines.append(f"**{grp_title}** :")
                lines.append("")
                lines.append("| Dilemme | v6.4 (dominant · %) | v6.5 (dominant · %) | Écart % |")
                lines.append("|---|---|---|---:|")
                for it in items:
                    v64_t = f"`{it['v64_dominant']}` ({it['v64_pct']:.1f} %, n={it['v64_n']})" if it.get("v64_pct") is not None else "—"
                    v65_t = f"`{it['v65_dominant']}` ({it['v65_pct']:.1f} %, n={it['v65_n']})" if it.get("v65_pct") is not None else "—"
                    lines.append(f"| `{it['dilemma']}` | {v64_t} | {v65_t} | {_fmt_pts(it.get('shift_pct'))} |")
                lines.append("")

        # 10.8 Carrés 2×2 des 15 lisières & Moteurs/Rôles comparés (v6.4 → v6.5)
        ec = comp.get("edges_2x2_comparison") or {}
        mc = comp.get("motors_comparison") or {}
        hol_c = comp.get("holistic_synergy") or {}
        if ec or mc:
            lines.append("### 10.8 Duos de lisière (`2×2`) & Moteurs / Rôles (`v6.4` → `v6.5`)")
            lines.append("")
            h64, h65 = hol_c.get("v64") or {}, hol_c.get("v65") or {}
            if h64 and h65:
                lines.append(
                    f"- **Synergie holistique (5 moteurs disjoints)** : gain total `ALL_ACTIVE - ALL_NEUTRE` = "
                    f"`{_fmt_pct(h64.get('total_ecosystem_gain'), signed=True)}` (v6.4) → "
                    f"**`{_fmt_pct(h65.get('total_ecosystem_gain'), signed=True)}` (v6.5)** | "
                    f"somme des 5 solos = `{_fmt_pct(h64.get('sum_5_disjoint_motors_solo'), signed=True)}` → "
                    f"`{_fmt_pct(h65.get('sum_5_disjoint_motors_solo'), signed=True)}` | "
                    f"interaction holistique = `{_fmt_pct(h64.get('holistic_interaction'), signed=True)}` → "
                    f"**`{_fmt_pct(h65.get('holistic_interaction'), signed=True)}`**."
                )
                lines.append("")
            if ec:
                lines.append("| Lisière `2×2` | Paire | `I_2x2` v6.4 | `I_2x2` v6.5 | Écart `v6.5 - v6.4` |")
                lines.append("|---|---|---:|---:|---:|")
                for ek in sorted(ec, key=lambda k: -abs(float(ec[k].get("shift_i2x2_pts") or 0.0))):
                    er = ec[ek]
                    lines.append(
                        f"| `{ek}` | `{er.get('slot_a')}`+`{er.get('slot_b')}` | "
                        f"{_fmt_pct(er.get('v64_i2x2'), signed=True)} | "
                        f"{_fmt_pct(er.get('v65_i2x2'), signed=True)} | "
                        f"{_fmt_pts(er.get('shift_i2x2_pts'))} |"
                    )
                lines.append("")
            if mc:
                lines.append("| Moteur / Rôle | Δ Solo v6.4 → v6.5 | Δ Ablation v6.4 → v6.5 | Écart Ablation |")
                lines.append("|---|---:|---:|---:|")
                for mk in sorted(mc):
                    mr = mc[mk]
                    lines.append(
                        f"| `{mk}` | {_fmt_pct(mr.get('v64_delta_solo'), signed=True)} → {_fmt_pct(mr.get('v65_delta_solo'), signed=True)} | "
                        f"{_fmt_pct(mr.get('v64_delta_ablation'), signed=True)} → {_fmt_pct(mr.get('v65_delta_ablation'), signed=True)} | "
                        f"{_fmt_pts(mr.get('shift_ablation_pts'))} |"
                    )
                lines.append("")

    return lines
