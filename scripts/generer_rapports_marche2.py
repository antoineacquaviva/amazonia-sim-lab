"""Assembleur local de la triple lecture Marche 2 (Mode Normal + Sonde 1-2 vs 2-3).

Lit un dossier d'artefacts (`<dir>/<nom_tir>/resultat.json` et `resultat.journals.jsonl.gz`),
vérifie `decisions_non_retrouvees_total == 0` et `holdout_violations == 0`, reconstruit les
entrées `lots` / `P1` / `P2` / `P3`, exécute les 3 Lecteurs cloisonnés et la Page de
convergence en mode `EXPLORATION_M2_M3` (`policy="block"`, `strict_details=True`), valide
l'hygiène éditoriale (`0` violation) et écrit les 4 rapports Markdown + résumés JSON.
"""

from __future__ import annotations

import argparse
import gc
import gzip
import json
import os
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analysis.lecteurs_v1 import (
    MODE_EXPLORATION_M2_M3,
    analyser_lecteur1,
    analyser_lecteur2,
    analyser_lecteur3,
    executer_convergence_complete,
    generer_page_convergence,
    valider_hygiene_markdown,
    verifier_sans_nan,
)


def _iter_jsonl_gz(path: Path) -> Any:
    with gzip.open(path, mode="rt", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s:
                yield json.loads(s)


def assemble_and_read(
    artifacts_dir: Path,
    *,
    docs_dir: Path,
    data_dir: Path,
    titre_lot: str = "Marche 2 — Mode Normal (197/579) & Sonde 1-2 vs 2-3",
    parallel: bool = False,
    step: str = "all",
    work_dir: Path | None = None,
    report_prefix: str = "RAPPORT_MARCHE2",
    synthese_name: str = "synthese_marche2.json",
) -> dict[str, Any]:
    """Assemble tous les tirs d'un dossier, vérifie les invariants et produit les 4 rapports."""
    t_start = time.perf_counter()
    tir_dirs = sorted(
        p for p in artifacts_dir.iterdir() if p.is_dir() and (p / "resultat.json").is_file()
    )
    if not tir_dirs:
        raise ValueError(f"Aucun tir avec resultat.json trouvé dans {artifacts_dir}")

    resumes: dict[str, dict[str, Any]] = {}
    lots: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    p1_active: dict[tuple[str, int], dict[str, Any]] = {}
    p1_arms_raw: list[dict[str, Any]] = []
    rejeux: list[dict[str, Any]] = []
    p3_refs: dict[tuple[str, int], dict[str, Any]] = {}
    p3_mixtes: list[dict[str, Any]] = []

    total_dnr = 0
    total_holdout_viol = 0
    total_games = 0

    for td in tir_dirs:
        name = td.name
        t_sh = time.perf_counter()
        res_json = json.loads((td / "resultat.json").read_text(encoding="utf-8"))
        resumes[name] = res_json
        dnr = int(res_json.get("decisions_non_retrouvees_total", 0))
        hv = int(res_json.get("holdout_violations", 0))
        total_dnr += dnr
        total_holdout_viol += hv
        total_games += int((res_json.get("tracabilite") or {}).get("parties", 0))
        if dnr != 0:
            raise RuntimeError(f"decisions_non_retrouvees_total != 0 sur {name} : {dnr}")
        if hv != 0:
            raise RuntimeError(f"holdout_violations != 0 sur {name} : {hv}")

        gz_path = td / "resultat.journals.jsonl.gz"
        if not gz_path.is_file():
            continue
        rec_cnt = 0
        for rec in _iter_jsonl_gz(gz_path):
            rec_cnt += 1
            rtype = rec.get("record_type")
            if rtype == "journal":
                plan = str(rec.get("plan") or "naturel")
                prof = str(rec.get("profil") or "AUTRE")
                lots[(plan, prof)].append(rec["journal"])
            elif rtype == "p1_active":
                p1_active[(str(rec["profil"]), int(rec["circle_id"]))] = rec["journal"]
            elif rtype == "p1_trio_arms":
                p1_arms_raw.append(rec)
            elif rtype == "p2_rejeu":
                rejeux.append(
                    {
                        "journal": rec["journal"],
                        "decision_idx": int(rec["decision_idx"]),
                        "b1_choice": rec.get("b1_choice"),
                        "branches": rec["branches"],
                    }
                )
            elif rtype == "p3_ref":
                p3_refs[(str(rec["profil"]), int(rec["circle_id"]))] = rec["journal"]
            elif rtype == "p3_mixte":
                p3_mixtes.append(rec)
        print(f"[load] {name}: {rec_cnt} records in {time.perf_counter() - t_sh:.1f}s", flush=True)

    print(f"[load] done in {time.perf_counter() - t_start:.1f}s", flush=True)

    # Reconstitution des trios P1 complets
    ablations: list[dict[str, Any]] = []
    for arm in p1_arms_raw:
        key = (str(arm["profil"]), int(arm["circle_id"]))
        j_act = p1_active.get(key)
        if j_act is None:
            continue
        trio_meta = dict(j_act["meta"])
        trio_meta["tile_id"] = arm["tile_id"]
        trio_meta["nid_mode"] = arm.get("nid_mode", "non_applicable")
        trio_meta["first_divergence_tour"] = arm.get("first_divergence_tour")
        ablations.append(
            {
                "tile_id": arm["tile_id"],
                "nid_mode": arm.get("nid_mode", "non_applicable"),
                "meta": trio_meta,
                "first_divergence_tour": arm.get("first_divergence_tour"),
                "journals": {
                    "active": j_act,
                    "muette_connue": arm["muette_connue"],
                    "muette_a_l_insu": arm["muette_a_l_insu"],
                },
            }
        )

    # Reconstitution des paires P3 explicites (équipes mixtes + B6 convention vs muet)
    equipes: list[tuple[str, tuple[dict[str, Any], dict[str, Any]]]] = []
    for mx in p3_mixtes:
        prof = str(mx["profil"])
        cid = int(mx["circle_id"])
        j_ref = p3_refs.get((prof, cid))
        if j_ref is not None:
            equipes.append((str(mx["contraste"]), (mx["journal"], j_ref)))
    # Paires convention B6 vs muet B6
    b6_cids = sorted(
        cid for (prof, cid) in p3_refs if prof == "B6_ROLLOUT" and ("B6_SANS_CONVENTION", cid) in p3_refs
    )
    for cid in b6_cids:
        equipes.append(
            (
                "convention_vs_muet:B6_ROLLOUT",
                (p3_refs[("B6_ROLLOUT", cid)], p3_refs[("B6_SANS_CONVENTION", cid)]),
            )
        )

    def _compute_paired_sonde_12_vs_23() -> dict[str, Any] | None:
        dif_nat: list[dict[str, Any]] = []
        norm_by_prof: dict[str, dict[tuple[Any, ...], dict[str, Any]]] = defaultdict(dict)

        def _j_key(j: dict[str, Any]) -> tuple[Any, ...]:
            m = j.get("meta") or {}
            return (
                tuple(m.get("peuples") or ()),
                m.get("presage_id"),
                m.get("scenario_seed"),
            )

        def _j_ratio(j: dict[str, Any]) -> float | None:
            r = j.get("result") or {}
            v = r.get("ratio_score")
            return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None

        for (plan, prof), jlist in lots.items():
            if plan != "naturel":
                continue
            base_prof = prof.removesuffix("_DIFFICILE")
            for j in jlist:
                diff = str((j.get("meta") or {}).get("difficulty") or "NORMAL").upper()
                if diff == "DIFFICILE":
                    dif_nat.append({"prof": base_prof, "journal": j})
                elif diff == "NORMAL":
                    norm_by_prof[base_prof][_j_key(j)] = j
        if not dif_nat:
            return None

        comp_profiles = {"B4_EXPERT", "B6_ROLLOUT", "B6_ROLLOUT_X4"}
        order_profiles = (
            "B1_DEBUTANT",
            "B4_EXPERT",
            "B4_SANS_APPARIEMENT",
            "B6_ROLLOUT",
            "B6_ROLLOUT_X4",
        )
        by_prof_pairs: dict[str, list[tuple[int, float, float]]] = defaultdict(list)
        for rec in dif_nat:
            bp = rec["prof"]
            jd = rec["journal"]
            jn = norm_by_prof.get(bp, {}).get(_j_key(jd))
            if jn is None:
                continue
            rn = _j_ratio(jn)
            rd = _j_ratio(jd)
            n_p = len((jd.get("meta") or {}).get("peuples") or ())
            if rn is None or rd is None or n_p not in (3, 4, 5, 6):
                continue
            by_prof_pairs[bp].append((n_p, rn, rd))

        if not by_prof_pairs:
            return None

        par_profil: dict[str, Any] = {}
        d12_by_sz: dict[str, list[float]] = {f"{n}J": [] for n in (3, 4, 5, 6)}
        d23_by_sz: dict[str, list[float]] = {f"{n}J": [] for n in (3, 4, 5, 6)}
        parts_txt: list[str] = []
        for bp in order_profiles:
            pts = by_prof_pairs.get(bp)
            if not pts:
                continue
            mn = sum(x[1] for x in pts) / len(pts)
            md = sum(x[2] for x in pts) / len(pts)
            par_profil[bp] = {
                "n_paires": len(pts),
                "depart_12_normal": round(mn, 6),
                "depart_23_difficile": round(md, 6),
                "ecart_pct_pts": round((md - mn) * 100.0, 2),
                "par_taille": {
                    f"{n}J": {
                        "n": len(sub),
                        "normal": round(sum(x[1] for x in sub) / len(sub), 6) if sub else None,
                        "difficile": round(sum(x[2] for x in sub) / len(sub), 6) if sub else None,
                    }
                    for n in (3, 4, 5, 6)
                    for sub in ([x for x in pts if x[0] == n],)
                },
            }
            parts_txt.append(
                f"{bp} ({len(pts)} paires) {mn * 100:.1f} % -> {md * 100:.1f} % ({(md - mn) * 100:+.1f} pts)"
            )
            if bp in comp_profiles:
                for n_p, rn, rd in pts:
                    d12_by_sz[f"{n_p}J"].append(rn)
                    d23_by_sz[f"{n_p}J"].append(rd)

        d12_out = {
            sz: (round(sum(vals) / len(vals), 6) if vals else None)
            for sz, vals in d12_by_sz.items()
        }
        d23_out = {
            sz: (round(sum(vals) / len(vals), 6) if vals else None)
            for sz, vals in d23_by_sz.items()
        }
        return {
            "depart_12_normal": d12_out,
            "depart_23_difficile": d23_out,
            "par_profil": par_profil,
            "commentaire": (
                "Étalon = Départ 1-2 (Normal, 197 tables) apparié par graine avec Départ 2-3 (Difficile) ; "
                + " ; ".join(parts_txt)
                + "."
            ),
        }

    sonde_12_23 = _compute_paired_sonde_12_vs_23()
    lots_dict = dict(lots)
    lots.clear()
    p1_active.clear()
    p1_arms_raw.clear()
    p3_refs.clear()
    p3_mixtes.clear()
    gc.collect()
    nb_journaux_lots = sum(len(v) for v in lots_dict.values())
    print(
        f"[prep] ready in {time.perf_counter() - t_start:.1f}s "
        f"(lots={nb_journaux_lots}, P1={len(ablations)}, P2={len(rejeux)}, P3={len(equipes)})",
        flush=True,
    )

    meta_bundle: dict[str, Any] = {
        "resumes": resumes,
        "total_games": total_games,
        "total_dnr": total_dnr,
        "total_holdout_viol": total_holdout_viol,
        "nb_journaux_lots": nb_journaux_lots,
        "nb_trios_p1": len(ablations),
        "nb_rejeux_p2": len(rejeux),
        "nb_paires_p3": len(equipes),
        "sonde_12_23": sonde_12_23,
    }

    if step in ("lecteur1", "lecteur2", "lecteur3"):
        assert work_dir is not None
        work_dir.mkdir(parents=True, exist_ok=True)
        r_map = {
            "lecteur1": analyser_lecteur1,
            "lecteur2": analyser_lecteur2,
            "lecteur3": analyser_lecteur3,
        }
        t_r = time.perf_counter()
        res_r = r_map[step](
            lots_dict,
            ablations=ablations,
            rejeux=rejeux,
            equipes=equipes,
            holdout_mode=MODE_EXPLORATION_M2_M3,
            holdout_policy="block",
            strict_details=True,
        )
        (work_dir / f"{step}.json").write_text(
            json.dumps(res_r, ensure_ascii=False, allow_nan=False),
            encoding="utf-8",
            newline="\n",
        )
        if step == "lecteur1":
            (work_dir / "meta.json").write_text(
                json.dumps(meta_bundle, ensure_ascii=False, allow_nan=False),
                encoding="utf-8",
                newline="\n",
            )
        print(
            f"[{step}] done in {time.perf_counter() - t_r:.1f}s (total {time.perf_counter() - t_start:.1f}s)",
            flush=True,
        )
        return {"step": step, "total_s": round(time.perf_counter() - t_start, 2)}

    if parallel and hasattr(os, "fork"):
        gc.freeze()
        readers = (
            ("lecteur1", analyser_lecteur1),
            ("lecteur2", analyser_lecteur2),
            ("lecteur3", analyser_lecteur3),
        )
        with tempfile.TemporaryDirectory(prefix="m2_readers_") as tmp_dir:
            tmp_path = Path(tmp_dir)
            pids: dict[int, tuple[str, Path]] = {}
            for rname, rfn in readers:
                out_file = tmp_path / f"{rname}.json"
                pid = os.fork()
                if pid == 0:
                    exit_code = 1
                    try:
                        t_r = time.perf_counter()
                        res_r = rfn(
                            lots_dict,
                            ablations=ablations,
                            rejeux=rejeux,
                            equipes=equipes,
                            holdout_mode=MODE_EXPLORATION_M2_M3,
                            holdout_policy="block",
                            strict_details=True,
                        )
                        out_file.write_text(
                            json.dumps(res_r, ensure_ascii=False, allow_nan=False),
                            encoding="utf-8",
                        )
                        print(f"[{rname}] done in {time.perf_counter() - t_r:.1f}s", flush=True)
                        exit_code = 0
                    except Exception:  # noqa: BLE001
                        import traceback

                        traceback.print_exc()
                    finally:
                        os._exit(exit_code)
                pids[pid] = (rname, out_file)

            results_by_name: dict[str, dict[str, Any]] = {}
            failed_readers: list[str] = []
            while pids:
                pid, status = os.wait()
                rname, out_file = pids.pop(pid)
                if not os.WIFEXITED(status) or os.WEXITSTATUS(status) != 0:
                    failed_readers.append(f"{rname}(status={status})")
                else:
                    results_by_name[rname] = json.loads(out_file.read_text(encoding="utf-8"))
            if failed_readers:
                raise RuntimeError(f"Échec lecteur(s) parallèle(s) : {', '.join(failed_readers)}")
            page = generer_page_convergence(
                results_by_name["lecteur1"],
                results_by_name["lecteur2"],
                results_by_name["lecteur3"],
                sonde_depart_12_vs_23=sonde_12_23,
                titre_lot=titre_lot,
            )
            out: dict[str, Any] = {
                "lecteur1": results_by_name["lecteur1"],
                "lecteur2": results_by_name["lecteur2"],
                "lecteur3": results_by_name["lecteur3"],
                "convergence": page,
            }
            verifier_sans_nan(out)
    else:
        out = executer_convergence_complete(
            lots_dict,
            ablations=ablations,
            rejeux=rejeux,
            equipes=equipes,
            sonde_depart_12_vs_23=sonde_12_23,
            holdout_mode=MODE_EXPLORATION_M2_M3,
            holdout_policy="block",
            strict_details=True,
            titre_lot=titre_lot,
        )

    syn = _finalize_outputs(
        out,
        meta_bundle,
        docs_dir=docs_dir,
        data_dir=data_dir,
        report_prefix=report_prefix,
        synthese_name=synthese_name,
    )
    print(f"[total] finished in {time.perf_counter() - t_start:.1f}s", flush=True)
    return syn


def _finalize_outputs(
    out: dict[str, Any],
    meta_bundle: dict[str, Any],
    *,
    docs_dir: Path,
    data_dir: Path,
    report_prefix: str = "RAPPORT_MARCHE2",
    synthese_name: str = "synthese_marche2.json",
) -> dict[str, Any]:
    m0 = out["lecteur1"]["modules"]["M0"]
    if (
        m0["m0_1_nb_anomalies_contrat"] != 0
        or m0["m0_1_nb_anomalies_comptables"] != 0
        or m0["m0_1_nb_anomalies_details"] != 0
    ):
        raise RuntimeError(
            "Anomalies détectées dans M0.1 : "
            f"contrat={m0['m0_1_nb_anomalies_contrat']}, "
            f"comptes={m0['m0_1_nb_anomalies_comptables']}, "
            f"details={m0['m0_1_nb_anomalies_details']}"
        )

    docs_dir.mkdir(parents=True, exist_ok=True)
    files_md = {
        f"{report_prefix}_CONVERGENCE.md": out["convergence"]["markdown"],
        f"{report_prefix}_LECTEUR1.md": out["lecteur1"]["markdown"],
        f"{report_prefix}_LECTEUR2.md": out["lecteur2"]["markdown"],
        f"{report_prefix}_LECTEUR3.md": out["lecteur3"]["markdown"],
    }
    for fname, content in files_md.items():
        valider_hygiene_markdown(content, exiger_colonnes_tailles=True, contexte=fname)
        (docs_dir / fname).write_text(content, encoding="utf-8", newline="\n")

    resumes: dict[str, dict[str, Any]] = meta_bundle["resumes"]
    data_dir.mkdir(parents=True, exist_ok=True)
    for tir_name, res_json in sorted(resumes.items()):
        verifier_sans_nan(res_json)
        (data_dir / f"{tir_name}.json").write_text(
            json.dumps(res_json, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    synthese_globale: dict[str, Any] = {
        "schema": "marche2-synthese-v1",
        "holdout_mode": MODE_EXPLORATION_M2_M3,
        "nb_tirs": len(resumes),
        "tirs": sorted(resumes.keys()),
        "parties_totales": meta_bundle["total_games"],
        "decisions_non_retrouvees_total": meta_bundle["total_dnr"],
        "holdout_violations": meta_bundle["total_holdout_viol"],
        "nb_journaux_lots": meta_bundle["nb_journaux_lots"],
        "nb_trios_p1": meta_bundle["nb_trios_p1"],
        "nb_rejeux_p2": meta_bundle["nb_rejeux_p2"],
        "nb_paires_p3": meta_bundle["nb_paires_p3"],
        "convergence_nb_lignes": out["convergence"]["nb_lignes"],
        "diagnostic_arbre_5_tests": out["convergence"]["diagnostic_arbre_5_tests"],
        "couple_scenes": out["convergence"]["couple_scenes"],
        "sonde_depart_12_vs_23": out["convergence"]["sonde_depart_12_vs_23"],
        "m0_integrite": {
            "contrat": m0["m0_1_nb_anomalies_contrat"],
            "comptables": m0["m0_1_nb_anomalies_comptables"],
            "details": m0["m0_1_nb_anomalies_details"],
        },
        "incomplets": {
            "l1": out["lecteur1"]["incomplets"],
            "l2": out["lecteur2"]["incomplets"],
            "l3": out["lecteur3"]["incomplets"],
        },
    }
    verifier_sans_nan(synthese_globale)
    (data_dir / synthese_name).write_text(
        json.dumps(synthese_globale, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return synthese_globale


def _run_convergence_from_cache(
    work_dir: Path,
    *,
    docs_dir: Path,
    data_dir: Path,
    titre_lot: str,
    report_prefix: str = "RAPPORT_MARCHE2",
    synthese_name: str = "synthese_marche2.json",
) -> dict[str, Any]:
    meta_bundle: dict[str, Any] = json.loads((work_dir / "meta.json").read_text(encoding="utf-8"))
    r1: dict[str, Any] = json.loads((work_dir / "lecteur1.json").read_text(encoding="utf-8"))
    r2: dict[str, Any] = json.loads((work_dir / "lecteur2.json").read_text(encoding="utf-8"))
    r3: dict[str, Any] = json.loads((work_dir / "lecteur3.json").read_text(encoding="utf-8"))
    page = generer_page_convergence(
        r1,
        r2,
        r3,
        sonde_depart_12_vs_23=meta_bundle.get("sonde_12_23"),
        titre_lot=titre_lot,
    )
    out = {"lecteur1": r1, "lecteur2": r2, "lecteur3": r3, "convergence": page}
    verifier_sans_nan(out)
    return _finalize_outputs(
        out,
        meta_bundle,
        docs_dir=docs_dir,
        data_dir=data_dir,
        report_prefix=report_prefix,
        synthese_name=synthese_name,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assemble les artefacts Marche 2 / Marche 3 et génère les 4 rapports Markdown."
    )
    parser.add_argument("--artifacts-dir", type=Path, required=True)
    parser.add_argument("--docs-dir", type=Path, default=ROOT / "docs")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "marche2")
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=ROOT / ".tmp_runs" / "marche2_readers",
    )
    parser.add_argument(
        "--step",
        choices=("all", "lecteur1", "lecteur2", "lecteur3", "convergence"),
        default="all",
    )
    parser.add_argument(
        "--titre",
        default="Marche 2 — Mode Normal (197/579) & Sonde 1-2 vs 2-3",
    )
    parser.add_argument(
        "--report-prefix",
        default="RAPPORT_MARCHE2",
        help="Préfixe des 4 rapports Markdown (ex. RAPPORT_MARCHE3_F1).",
    )
    parser.add_argument(
        "--synthese-name",
        default="synthese_marche2.json",
        help="Nom du fichier JSON de synthèse dans --data-dir.",
    )
    parser.add_argument(
        "--parallel",
        action="store_true",
        help="Exécute les 3 Lecteurs cloisonnés en parallèle via os.fork (POSIX).",
    )
    args = parser.parse_args(argv)
    if args.step == "convergence":
        syn = _run_convergence_from_cache(
            args.work_dir,
            docs_dir=args.docs_dir,
            data_dir=args.data_dir,
            titre_lot=str(args.titre),
            report_prefix=str(args.report_prefix),
            synthese_name=str(args.synthese_name),
        )
    else:
        syn = assemble_and_read(
            args.artifacts_dir,
            docs_dir=args.docs_dir,
            data_dir=args.data_dir,
            titre_lot=str(args.titre),
            parallel=bool(args.parallel),
            step=str(args.step),
            work_dir=args.work_dir,
            report_prefix=str(args.report_prefix),
            synthese_name=str(args.synthese_name),
        )
    if args.step in ("lecteur1", "lecteur2", "lecteur3"):
        print(f"Étape {args.step} terminée en {syn['total_s']} s -> {args.work_dir / (args.step + '.json')}")
    else:
        print(
            f"Rapports générés ({args.report_prefix}) : {syn['nb_tirs']} tir(s), {syn['parties_totales']} partie(s), "
            f"P1={syn['nb_trios_p1']}, P2={syn['nb_rejeux_p2']}, P3={syn['nb_paires_p3']}, "
            f"convergence={syn['convergence_nb_lignes']} lignes, dnr={syn['decisions_non_retrouvees_total']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
