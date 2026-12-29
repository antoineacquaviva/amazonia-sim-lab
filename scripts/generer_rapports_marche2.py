"""Assembleur local de la triple lecture Marche 2 (Mode Normal + Sonde 1-2 vs 2-3).

Lit un dossier d'artefacts (`<dir>/<nom_tir>/resultat.json` et `resultat.journals.jsonl.gz`),
vérifie `decisions_non_retrouvees_total == 0` et `holdout_violations == 0`, reconstruit les
entrées `lots` / `P1` / `P2` / `P3`, exécute les 3 Lecteurs cloisonnés et la Page de
convergence en mode `EXPLORATION_M2_M3` (`policy="block"`, `strict_details=True`), valide
l'hygiène éditoriale (`0` violation) et écrit les 4 rapports Markdown + résumés JSON.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analysis.lecteurs_v1 import (
    MODE_EXPLORATION_M2_M3,
    executer_convergence_complete,
    valider_hygiene_markdown,
    verifier_sans_nan,
)


def _intern_hook(d: dict[Any, Any]) -> dict[Any, Any]:
    return {
        (sys.intern(k) if isinstance(k, str) else k): (
            sys.intern(v) if isinstance(v, str) and len(v) <= 48 else v
        )
        for k, v in d.items()
    }


def _iter_jsonl_gz(path: Path) -> Any:
    with gzip.open(path, mode="rt", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s:
                yield json.loads(s, object_hook=_intern_hook)


def assemble_and_read(
    artifacts_dir: Path,
    *,
    docs_dir: Path,
    data_dir: Path,
    titre_lot: str = "Marche 2 — Mode Normal (197/579) & Sonde 1-2 vs 2-3",
) -> dict[str, Any]:
    """Assemble tous les tirs d'un dossier, vérifie les invariants et produit les 4 rapports."""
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
        for rec in _iter_jsonl_gz(gz_path):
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
        for (plan, prof), jlist in lots.items():
            if plan == "naturel" and prof.endswith("_DIFFICILE"):
                base_prof = prof[: -len("_DIFFICILE")]
                for j in jlist:
                    dif_nat.append({"prof": base_prof, "journal": j})
        if not dif_nat:
            return None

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

        norm_by_prof: dict[str, dict[tuple[Any, ...], dict[str, Any]]] = defaultdict(dict)
        for (plan, prof), jlist in lots.items():
            if plan == "naturel" and not prof.endswith("_DIFFICILE"):
                for j in jlist:
                    norm_by_prof[prof][_j_key(j)] = j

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

    out = executer_convergence_complete(
        dict(lots),
        ablations=ablations,
        rejeux=rejeux,
        equipes=equipes,
        sonde_depart_12_vs_23=sonde_12_23,
        holdout_mode=MODE_EXPLORATION_M2_M3,
        holdout_policy="block",
        strict_details=True,
        titre_lot=titre_lot,
    )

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
        "RAPPORT_MARCHE2_CONVERGENCE.md": out["convergence"]["markdown"],
        "RAPPORT_MARCHE2_LECTEUR1.md": out["lecteur1"]["markdown"],
        "RAPPORT_MARCHE2_LECTEUR2.md": out["lecteur2"]["markdown"],
        "RAPPORT_MARCHE2_LECTEUR3.md": out["lecteur3"]["markdown"],
    }
    for fname, content in files_md.items():
        valider_hygiene_markdown(content, exiger_colonnes_tailles=True, contexte=fname)
        (docs_dir / fname).write_text(content, encoding="utf-8", newline="\n")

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
        "parties_totales": total_games,
        "decisions_non_retrouvees_total": total_dnr,
        "holdout_violations": total_holdout_viol,
        "nb_journaux_lots": sum(len(v) for v in lots.values()),
        "nb_trios_p1": len(ablations),
        "nb_rejeux_p2": len(rejeux),
        "nb_paires_p3": len(equipes),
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
    (data_dir / "synthese_marche2.json").write_text(
        json.dumps(synthese_globale, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return synthese_globale


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assemble les artefacts Marche 2 et génère les 4 rapports Markdown."
    )
    parser.add_argument("--artifacts-dir", type=Path, required=True)
    parser.add_argument("--docs-dir", type=Path, default=ROOT / "docs")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "marche2")
    parser.add_argument(
        "--titre",
        default="Marche 2 — Mode Normal (197/579) & Sonde 1-2 vs 2-3",
    )
    args = parser.parse_args(argv)
    syn = assemble_and_read(
        args.artifacts_dir,
        docs_dir=args.docs_dir,
        data_dir=args.data_dir,
        titre_lot=str(args.titre),
    )
    print(
        f"Rapports Marche 2 générés : {syn['nb_tirs']} tir(s), {syn['parties_totales']} partie(s), "
        f"P1={syn['nb_trios_p1']}, P2={syn['nb_rejeux_p2']}, P3={syn['nb_paires_p3']}, "
        f"convergence={syn['convergence_nb_lignes']} lignes, dnr={syn['decisions_non_retrouvees_total']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
