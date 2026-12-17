"""Orchestrateur complet Passe 3ter : Referentiel 10 portes + Volet 1 (74/92) + Volet 2 (4 Piliers) + Volet 3 (Bifurcations)."""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from campaigns.bifurcations import run_bifurcations
from campaigns.experience_joueur_3ter import run_experience_3ter
from campaigns.referentiel import (
    run_referentiel_suite,
    write_referentiel_outputs,
)
from campaigns.scanner_temps_3b import run_scanner
from campaigns.stats import compute_engine_bots_sha256
from engine import load_candidates_v9

ROOT: Path = Path(__file__).resolve().parent.parent


def _merge_profiles(
    candidates: dict[str, Any],
    v1_profs: dict[str, dict[str, Any]],
    v2_profs: dict[str, dict[str, Any]],
    v3_profs: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pk = f"{tid}:{prof['profile_id']}"
            m1 = dict(v1_profs.get(pk, {}))
            m2 = dict(v2_profs.get(pk, {}))
            m3 = dict(v3_profs.get(pk, {}))
            comb: dict[str, Any] = {}
            comb.update(m1)
            comb.update(m2)
            comb.update(m3)
            if comb.get("mean_build_turn") is None and comb.get("eco_mean_build_turn") is not None:
                comb["mean_build_turn"] = comb["eco_mean_build_turn"]
            merged[pk] = comb
    return merged


def _build_digest_passe_3ter(
    *,
    generated_at: str,
    fast: bool,
    sha256: str,
    invariant_violations: int,
    chiral_max: float,
    elapsed_s: float,
    ref_results: dict[str, dict[str, Any]],
    ref_gates: list[dict[str, Any]],
    exp_summary: dict[str, Any],
    merged_profiles: dict[str, dict[str, Any]],
    top_synergies_25: list[dict[str, Any]],
    candidates: dict[str, Any],
) -> dict[str, Any]:
    prof_compact: dict[str, list[Any]] = {}
    for tile in candidates["tiles"]:
        tid = str(tile["tile_id"])
        for prof in tile["profiles"]:
            pk = f"{tid}:{prof['profile_id']}"
            m = merged_profiles[pk]
            top_syn: Any = None
            if m.get("best_any_partner") is not None:
                top_syn = [m["best_any_partner"], m["best_any_synergy_pct"]]
            elif m.get("best_partner_profile") is not None:
                top_syn = [m["best_partner_profile"], m["synergy_2x2_pct"]]
            prof_compact[pk] = [
                m.get("delta_vs_etalon_pct"),
                m.get("ci95"),
                m.get("delta_t7_pct"),
                m.get("delta_eco_pct"),
                m.get("built_rate"),
                m.get("mean_build_turn"),
                m.get("material_acts_per_game"),
                m.get("rooted_rate"),
                m.get("delta_bga_pt"),
                m.get("tve_profile_pct"),
                m.get("silent_agency_pct"),
                m.get("vlp_pt"),
                m.get("choice_cls"),
                top_syn,
            ]

    ref_arms_short = {
        aid: [
            ref_results[aid]["pct_394"],
            [ref_results[aid]["ci95_low"], ref_results[aid]["ci95_high"]],
            ref_results[aid]["bga_pt"],
        ]
        for aid in (
            "DEC_ETALON",
            "NOR_ETALON",
            "TEN_ETALON",
            "EXP_ETALON",
            "NOR_ETALON_DUAL15",
            "ECH_B1_DEBUTANTS",
            "ECH_B15_OCCASIONNELS",
            "ECH_B3_EXCELLENTE_MUET",
            "ECH_B4_EXCELLENTE_OUVERT",
            "COORD_C1_AVEUGLE",
            "DOC_S1_FORET_PURE",
            "DOC_S2_EVEIL",
            "DOC_S3_SOMMEIL",
            "DOC_S4_ESSAIM",
            "DOC_S5_SABOTAGE",
            "DOC_S6_CONTROLE",
        )
        if aid in ref_results
    }
    syn_compact = [
        {
            "p": s["pair"],
            "syn": s["synergy_pct"],
            "ci": s["ci95"],
            "n": s["n_tables"],
        }
        for s in top_synergies_25
    ]

    return {
        "schema_version": "9.3ter-digest",
        "generated_at": generated_at,
        "fast_mode": fast,
        "elapsed_s": round(elapsed_s, 1),
        "engine_bots_sha256": sha256,
        "invariant_violations": invariant_violations,
        "chiral_check_max_diff": chiral_max,
        "referentiel_10_gates": {
            "ok": f"{sum(1 for g in ref_gates if bool(g['ok']))}/{len(ref_gates)}",
            "gates": [[g["gate"], bool(g["ok"]), g["detail"]] for g in ref_gates],
            "arms": ref_arms_short,
        },
        "experience_4_piliers": exp_summary,
        "profile_fields": [
            "d_ed",
            "ci_ed",
            "d_t7",
            "d_eco",
            "built",
            "t_build",
            "mat_acts",
            "rooted",
            "bga",
            "tve",
            "sa",
            "vlp",
            "choice_cls",
            "top_syn",
        ],
        "profiles": prof_compact,
        "top_25_synergies_inter_frontieres": syn_compact,
    }


def _render_rapport_passe_3ter(
    *,
    generated_at: str,
    fast: bool,
    sha256: str,
    invariant_violations: int,
    chiral_max: float,
    elapsed_s: float,
    workers: int,
    ref_gates: list[dict[str, Any]],
    exp_summary: dict[str, Any],
    merged_profiles: dict[str, dict[str, Any]],
    top_synergies_25: list[dict[str, Any]],
) -> str:
    n_ok = sum(1 for g in ref_gates if bool(g["ok"]))
    lines: list[str] = [
        "# Rapport complet Passe 3ter — Correctifs d'Audit, 74 Profils & 4 Piliers Experience Joueur",
        "",
        f"- **Genere** : `{generated_at}` · **Mode** : `{'FAST' if fast else 'COMPLET'}` · **Duree** : `{elapsed_s:.1f} s` (`{workers}` workers)",
        f"- **SHA-256 moteur/bots/SSOT** : `{sha256}`",
        f"- **Invariants** : `{invariant_violations}` violation · **Symetrie chirale max** : `{chiral_max:.4f} pt` · **Referentiel** : `{n_ok}/{len(ref_gates)}` portes OK",
        "",
        "## 1. Bilan global des 4 Piliers (Echelle 5)",
        "",
        f"- **Twist vecu a temps (TVE global)** : `{exp_summary['tve_table_pct']:.1f} %` · Par format : `{exp_summary['tve_by_n']}`",
        f"- **Sieges spectateurs** : `{exp_summary['spectator_rate_pct']:.1f} %` · Par Peuple : `{exp_summary['spectator_rate_by_peuple']}`",
        f"- **Diversite de moteurs (`MOT` moyen)** : `{exp_summary['mot_mean']:.2f}` familles actives (>= 2 tours) / siege",
        f"- **Arrets BGA/tour (catalogues complets)** : moyenne `{exp_summary['bga_pt_mean']:.3f}/t` · 95e centile 6J : `{exp_summary['bga_6j_p95']}`",
        "",
        "### Plafond TVE sur les compositions a 3 joueurs",
        "",
        "| Composition 3J | TVE (%) |",
        "|---|---:|",
    ]
    for ck, tv in exp_summary.get("tve_by_3p_comp", {}).items():
        lines.append(f"| `{ck}` | {tv:.1f} % |")

    lines.extend(
        [
            "",
            "### Bifurcations macroscopiques",
            "",
            "| Choix macroscopique | Decisions | mu (pt) | tau (pt) | Bascule (%) | VLP (pt) | Classe |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for mk, mv in exp_summary.get("macro_bifurcations", {}).items():
        lines.append(
            f"| `{mk}` | {mv['n_decisions']} | {mv['mu_pt']:+.3f} | {mv['tau_pt']:.3f} | "
            f"{mv['bascule_pct']:.1f} | **{mv['vlp_pt']:.3f}** | `{mv['choice_cls']}` |"
        )

    lines.extend(
        [
            "",
            "## 2. Profils candidats (74 profils — Performance & Experience Joueur)",
            "",
            "| Profil | d_ED | IC95 | d_T7 | d_Eco | Bati% (T) | Effets | Enrac% | d_BGA | TVE% | AS% | VLP | Classe choix | Top synergie |",
            "|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---|",
        ]
    )
    ordered = sorted(
        merged_profiles.items(),
        key=lambda kv: float(kv[1].get("delta_vs_etalon_pct") or 0.0),
        reverse=True,
    )
    for pk, m in ordered:
        ci = m.get("ci95") or [0.0, 0.0]
        bt_s = (
            f"{m.get('built_rate', 0.0):.1f}% (T{m['mean_build_turn']:.1f})"
            if m.get("mean_build_turn") is not None
            else f"{m.get('built_rate', 0.0):.1f}%"
        )
        tve_s = f"{m['tve_profile_pct']:.1f}" if m.get("tve_profile_pct") is not None else "-"
        syn_p = m.get("best_any_partner") or m.get("best_partner_profile") or "-"
        syn_v = (
            m["best_any_synergy_pct"]
            if m.get("best_any_synergy_pct") is not None
            else m.get("synergy_2x2_pct")
        )
        syn_s = f"`{syn_p}` ({syn_v:+.2f})" if syn_v is not None else "-"
        lines.append(
            f"| `{pk}` | {float(m.get('delta_vs_etalon_pct', 0.0)):+.2f}% | [{ci[0]:+.2f},{ci[1]:+.2f}] | "
            f"{float(m.get('delta_t7_pct', 0.0)):+.2f}% | {float(m.get('delta_eco_pct', 0.0)):+.2f}% | "
            f"{bt_s} | {float(m.get('material_acts_per_game', 0.0)):.2f} | {float(m.get('rooted_rate', 0.0)):.1f}% | "
            f"{float(m.get('delta_bga_pt', 0.0)):+.3f} | {tve_s} | {float(m.get('silent_agency_pct', 0.0)):.1f} | "
            f"{float(m.get('vlp_pt', 0.0)):.3f} | `{m.get('choice_cls', '-')}` | {syn_s} |"
        )

    lines.extend(
        [
            "",
            "## 3. Top 25 synergies inter-frontieres",
            "",
            "| Rang | Paire inter-frontieres | Synergie (pt) | IC95 | Ridge | Tables |",
            "|---:|---|---:|---|---:|---:|",
        ]
    )
    for idx, sy in enumerate(top_synergies_25, 1):
        lines.append(
            f"| {idx} | `{sy['pair']}` | **{sy['synergy_pct']:+.2f}** | "
            f"[{sy['ci95'][0]:+.2f}, {sy['ci95'][1]:+.2f}] | {sy['ridge_pct']:+.2f} | {sy['n_tables']} |"
        )
    lines.append("")
    return "\n".join(lines)


def run_passe_3ter(
    *,
    workers: int,
    fast: bool,
    reps_scanner: int = 8,
    difficulty: str = "NORMAL",
    bot_kind: str = "B2_BONNE_MUET",
) -> dict[str, Any]:
    t0 = time.perf_counter()
    candidates = load_candidates_v9()
    sha256 = compute_engine_bots_sha256()
    fast_dir = ROOT / ".tmp_runs" / "passe_3ter_fast"

    pool_ctx = multiprocessing.Pool(processes=workers) if workers > 1 else None
    try:
        ref_res, ref_gates, ref_games, ref_dt = run_referentiel_suite(
            workers=workers, fast_smoke=fast, pool=pool_ctx
        )
        write_referentiel_outputs(
            ref_res,
            ref_gates,
            ref_games,
            ref_dt,
            workers,
            fast_smoke=fast,
            out_dir=fast_dir if fast else None,
        )
        n_ok = sum(1 for g in ref_gates if bool(g["ok"]))
        if n_ok != len(ref_gates):
            failed = [
                f"{g['gate']}: {g['detail']}" for g in ref_gates if not bool(g["ok"])
            ]
            raise RuntimeError("Referentiel non conforme : " + " | ".join(failed))

        v1 = run_scanner(
            workers=workers,
            reps=1 if fast else reps_scanner,
            difficulty=difficulty,
            bot_kind=bot_kind,
            fast=fast,
            update_studio=False,
            pool=pool_ctx,
            write_outputs=False,
        )

        v2 = run_experience_3ter(
            workers=workers,
            fast=fast,
            difficulty=difficulty,
            bot_kind=bot_kind,
            pool=pool_ctx,
            s00_pair_means=v1.get("_s00_pair_means"),
            write_outputs=False,
        )

        v3 = run_bifurcations(
            workers=workers,
            fast=fast,
            pool=pool_ctx,
            volet2_profiles=v2["profiles"],
            write_outputs=False,
        )
    finally:
        if pool_ctx is not None:
            pool_ctx.close()
            pool_ctx.join()

    inv_viol = (
        sum(int(r.get("inv_viol", 0)) for r in ref_res.values())
        + int(v1["invariant_violations"])
    )
    if inv_viol != 0:
        raise RuntimeError(f"Violations d'invariants detectees : {inv_viol}")

    chiral_max = round(
        max(
            float(ref_res["NOR_BLANC"]["chiral_sym"]["max_abs_diff"]),
            float(ref_res["NOR_ETALON"]["chiral_sym"]["max_abs_diff"]),
            float(v1["chiral_check_max_diff"]),
            float(v2["chiral_check_max_diff"]),
        ),
        4,
    )
    if chiral_max > 0.0:
        raise RuntimeError(f"Asymetrie chirale non nulle : {chiral_max}")

    merged_profiles = _merge_profiles(
        candidates, v1["profiles"], v2["profiles"], v3["profiles"]
    )
    exp_summary = dict(v2["experience_summary"])
    exp_summary["macro_bifurcations"] = v3["macro_bifurcations"]
    exp_summary["n_catalogs"] = v2["n_catalogs"]
    exp_summary["games_volet2"] = v2["games"]
    exp_summary["decisions_volet3"] = v3["decisions_sampled"]

    elapsed_s = round(time.perf_counter() - t0, 2)
    generated_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    top_syn_25 = list(v2["top_synergies_any_frontier"])

    studio_payload: dict[str, Any] = {
        "schema_version": "9.3ter",
        "generated_at": generated_at,
        "fast_mode": fast,
        "elapsed_s": elapsed_s,
        "workers": workers,
        "engine_bots_sha256": sha256,
        "invariant_violations": inv_viol,
        "chiral_check_max_diff": chiral_max,
        "baseline_etalon_dual15": v1["baseline_etalon_dual15"],
        "experience_summary": exp_summary,
        "top_synergies_any_frontier": top_syn_25,
        "profiles_count": len(merged_profiles),
        "duels_count": v1["duels_count"],
        "profiles": merged_profiles,
        "frontiers": v1["frontiers"],
    }

    digest_obj = _build_digest_passe_3ter(
        generated_at=generated_at,
        fast=fast,
        sha256=sha256,
        invariant_violations=inv_viol,
        chiral_max=chiral_max,
        elapsed_s=elapsed_s,
        ref_results=ref_res,
        ref_gates=ref_gates,
        exp_summary=exp_summary,
        merged_profiles=merged_profiles,
        top_synergies_25=top_syn_25,
        candidates=candidates,
    )
    digest_txt = json.dumps(digest_obj, ensure_ascii=False, separators=(",", ":"))
    digest_bytes = len(digest_txt.encode("utf-8"))
    if digest_bytes >= 32_768:
        raise RuntimeError(
            f"Digest passe_3ter trop volumineux : {digest_bytes} octets >= 32768"
        )

    report_md = _render_rapport_passe_3ter(
        generated_at=generated_at,
        fast=fast,
        sha256=sha256,
        invariant_violations=inv_viol,
        chiral_max=chiral_max,
        elapsed_s=elapsed_s,
        workers=workers,
        ref_gates=ref_gates,
        exp_summary=exp_summary,
        merged_profiles=merged_profiles,
        top_synergies_25=top_syn_25,
    )

    if fast:
        fast_dir.mkdir(parents=True, exist_ok=True)
        (fast_dir / "studio_metrics_v9.json").write_text(
            json.dumps(studio_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (fast_dir / "rapport_passe_3ter.md").write_text(
            report_md, encoding="utf-8", newline="\n"
        )
        (fast_dir / "digest_passe_3ter.json").write_text(
            digest_txt + "\n", encoding="utf-8", newline="\n"
        )
    else:
        met_p = ROOT / "data" / "studio_metrics_v9.json"
        rap_p = ROOT / "data" / "rapports" / "rapport_passe_3ter.md"
        dig_p = ROOT / "data" / "digests_executifs" / "digest_passe_3ter.json"
        met_p.parent.mkdir(parents=True, exist_ok=True)
        rap_p.parent.mkdir(parents=True, exist_ok=True)
        dig_p.parent.mkdir(parents=True, exist_ok=True)
        met_p.write_text(
            json.dumps(studio_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        rap_p.write_text(report_md, encoding="utf-8", newline="\n")
        dig_p.write_text(digest_txt + "\n", encoding="utf-8", newline="\n")
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_studio_v9.py")],
            check=True,
            cwd=str(ROOT),
        )
        subprocess.run(
            [sys.executable, str(ROOT / "verify_lot.py")],
            check=True,
            cwd=str(ROOT),
        )

    print("=" * 72)
    print(
        f"[passe_3ter] OK | fast={fast} | profils={len(merged_profiles)}/74 | "
        f"duels={v1['duels_count']}/92 | Ref=10/10 | inv={inv_viol} | chiral={chiral_max:.4f} | "
        f"digest={digest_bytes} o | {elapsed_s:.2f}s"
    )
    print("=" * 72)
    return studio_payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Orchestrateur complet de la Passe 3ter d'Amazonia : Dernier Rempart."
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=max(1, os.cpu_count() or 1),
        help="Nombre de workers multiprocessing (defaut: nproc).",
    )
    parser.add_argument(
        "--reps",
        type=int,
        default=8,
        help="Repetitions DIRECT pour le Volet 1 scanner (defaut: 8).",
    )
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()
    run_passe_3ter(
        workers=max(1, int(args.workers)),
        fast=bool(args.fast),
        reps_scanner=max(1, int(args.reps)),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
