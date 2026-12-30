"""Analyseur Marche 3bis — Double épreuve des 6 routines automatiques (`A1..A6`).

Lit le dossier d'artefacts PyPy 3.11 (Volet A + Volet B : `tir-m3bis-recette-a1-a6` et
`tir-m3bis-clandestin-a1..a6`), contrôle `dnr == 0`, `holdout_violations == 0` et `M0.1 == 0`,
puis produit :
- `docs/RAPPORT_MARCHE3BIS_AUTOMATES.md` (hygiène éditoriale vérifiée à 0 violation)
- `data/marche3bis/synthese_marche3bis.json` (JSON strict sans NaN/Inf)

100 % bibliothèque standard Python, UTF-8 sans BOM / LF.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analysis.lecteurs_v1.common_hygiene import (
    PRESAGES_9,
    TAILLES_TABLE,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import (
    UNIVERSAL_ORDER,
    validate_fact_journal,
)

AUTOMATE_META: tuple[tuple[str, str, str], ...] = (
    ("A1_GARDIEN_COEUR", "Palier 1", "Réflexe aveugle défensif"),
    ("A2_BLOQUEUR_CONTACT", "Palier 1", "Réflexe aveugle au contact"),
    ("A3_SENTINELLE_SECRET", "Palier 2", "Un seul signal : tirage secret"),
    ("A4_BATISSEUR_MECANIQUE", "Palier 2", "Un seul signal : bâtir / enraciner"),
    ("A5_OBSEDE_REVES", "Palier 2", "Un seul signal : tout sur les Rêves"),
    ("A6_COIN_DE_NAPPE", "Palier 3", "Micro-recette collective + 2 faces V2"),
)

REPERES_VOLET_A: tuple[tuple[str, str, str], ...] = (
    ("B0_UNIFORME", "Repère", "Aléatoire légal uniforme"),
    ("B1_DEBUTANT", "Repère", "Débutant myope"),
    ("B3_ATTENTIF", "Repère", "Attentif heuristique"),
    ("B4_EXPERT", "Repère", "Expert recherche"),
    ("B6_ROLLOUT", "Repère", "Déroulement x1"),
    ("B6_ROLLOUT_X2", "Repère", "Déroulement x2"),
    ("B6_ROLLOUT_X4", "Repère", "Déroulement x4"),
)

PEUPLE_LABELS: dict[str, str] = {
    "MAMMIFERES": "M",
    "REPTILES": "R",
    "OISEAUX": "O",
    "HUMAINS": "H",
    "ENTITES": "E",
    "INSECTES": "I",
}


def _iter_jsonl_gz(path: Path) -> Iterable[dict[str, Any]]:
    with gzip.open(path, mode="rt", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s:
                yield json.loads(s)


def _ratio_of(j: dict[str, Any]) -> float:
    res = j.get("result") or {}
    meta = j.get("meta") or {}
    p_s = int(meta.get("arbres_init_par_secteur") or 11)
    n = len(meta.get("peuples") or ())
    m_stock = p_s * n
    y = int(res.get("score_final") or 0)
    return (y / m_stock) if m_stock > 0 else 0.0


def _score_of(j: dict[str, Any]) -> int:
    return int((j.get("result") or {}).get("score_final") or 0)


def _tour_fin_of(j: dict[str, Any]) -> int:
    return int((j.get("result") or {}).get("tour_fin") or 0)


def _presage_of(j: dict[str, Any]) -> str:
    return str((j.get("meta") or {}).get("presage_id") or "AUCUN")


def _presage_t7_of(j: dict[str, Any]) -> bool:
    return bool((j.get("result") or {}).get("presage_atteint_tour7", False))


def _circle_id_of(j: dict[str, Any]) -> int:
    return int((j.get("meta") or {}).get("circle_id") or 0)


def _n_players_of(j: dict[str, Any]) -> int:
    return len((j.get("meta") or {}).get("peuples") or ())


def _peuples_of(j: dict[str, Any]) -> list[str]:
    return [str(p) for p in ((j.get("meta") or {}).get("peuples") or ())]


def _fmt_pct(val: float | None, decimals: int = 1) -> str:
    if val is None:
        return "—"
    return f"{val * 100.0:.{decimals}f} %"


def _fmt_pts(val: float | None, decimals: int = 1) -> str:
    if val is None:
        return "—"
    return f"{val * 100.0:+.{decimals}f} pts"


def _fmt_num(val: float | None, decimals: int = 2) -> str:
    if val is None:
        return "—"
    return f"{val:+.{decimals}f}"


def _weighted_mean(items: list[tuple[float, float]]) -> float | None:
    if not items:
        return None
    w_tot = sum(w for _, w in items)
    return (sum(v * w for v, w in items) / w_tot) if w_tot > 0 else None


def _run_m01_check(j: dict[str, Any], acc: dict[str, int]) -> None:
    rep, _ = validate_fact_journal(j, strict_details=True)
    if not rep.ok_contrat:
        acc["contrat"] += 1
    if not rep.ok_comptable:
        acc["comptables"] += 1
    if not rep.ok_details or rep.detail_errors:
        acc["details"] += 1


def analyser_marche3bis(
    artifacts_dir: Path,
    *,
    rapport_path: Path,
    synthese_path: Path,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    auto_names = [a[0] for a in AUTOMATE_META]
    rep_names = [r[0] for r in REPERES_VOLET_A]

    m01_acc = {"contrat": 0, "comptables": 0, "details": 0}
    total_dnr = 0
    total_hv = 0
    tirs_vus: dict[str, dict[str, Any]] = {}

    # Stockage compact des métriques par profil (Volet A + Épreuve 1)
    socle_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    b6_nat_ref: dict[int, dict[str, Any]] = {}  # circle_id -> ref metrics (B6_ROLLOUT naturel)

    # Stockage compact Épreuve 2 (Passager clandestin)
    cland_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)

    volet_a_dirs = [
        "tir-m3bis-v1a-rapides",
        "tir-m3bis-v1a-b4",
        "tir-m3bis-v1a-b6-x1",
        "tir-m3bis-v1a-b6-x2",
        "tir-m3bis-v1a-b6-x4-nat",
        "tir-m3bis-v1a-b6-x4-frc",
    ]
    volet_b_dirs = [
        "tir-m3bis-recette-a1-a6",
        "tir-m3bis-clandestin-a1",
        "tir-m3bis-clandestin-a2",
        "tir-m3bis-clandestin-a3",
        "tir-m3bis-clandestin-a4",
        "tir-m3bis-clandestin-a5",
        "tir-m3bis-clandestin-a6",
    ]

    for name in [*volet_a_dirs, *volet_b_dirs, "tir-m3bis-p1-lien-oi"]:
        td = artifacts_dir / name
        res_p = td / "resultat.json"
        if not res_p.is_file():
            raise FileNotFoundError(f"Artefact manquant : {res_p}")
        rj = json.loads(res_p.read_text(encoding="utf-8"))
        dnr = int(rj.get("decisions_non_retrouvees_total", 0))
        hv = int(rj.get("holdout_violations", 0))
        total_dnr += dnr
        total_hv += hv
        if dnr != 0:
            raise RuntimeError(f"dnr != 0 sur {name} : {dnr}")
        if hv != 0:
            raise RuntimeError(f"holdout_violations != 0 sur {name} : {hv}")
        tirs_vus[name] = {
            "parties": int((rj.get("tracabilite") or {}).get("parties", 0)),
            "duree_s": float(rj.get("duree_s", 0.0)),
            "python": str((rj.get("tracabilite") or {}).get("python", "")),
            "dnr": dnr,
            "holdout_violations": hv,
        }
        gz_p = td / "resultat.journals.jsonl.gz"
        if name == "tir-m3bis-p1-lien-oi" or not gz_p.is_file():
            continue
        for rec in _iter_jsonl_gz(gz_p):
            rtype = rec.get("record_type")
            j = rec.get("journal")
            if not isinstance(j, dict):
                continue
            _run_m01_check(j, m01_acc)
            if rtype == "journal":
                prof = str(rec.get("profil") or "")
                plan = str(rec.get("plan") or "naturel")
                w = float(rec.get("weight", 1.0))
                cid = _circle_id_of(j)
                n_p = _n_players_of(j)
                ratio = _ratio_of(j)
                score = _score_of(j)
                tf = _tour_fin_of(j)
                pid = _presage_of(j)
                pt7 = _presage_t7_of(j)
                row = {
                    "plan": plan,
                    "weight": w,
                    "circle_id": cid,
                    "peuples": _peuples_of(j),
                    "n_players": n_p,
                    "ratio": ratio,
                    "score": score,
                    "tour_fin": tf,
                    "presage_id": pid,
                    "presage_t7": pt7,
                }
                socle_rows[prof].append(row)
                if prof == "B6_ROLLOUT" and plan == "naturel" and cid not in b6_nat_ref:
                    arbres_v = (j.get("result") or {}).get("arbres_avant_repousse_par_secteur") or ()
                    b6_nat_ref[cid] = {
                        "score": score,
                        "ratio": ratio,
                        "arbres_par_secteur": [int(x) for x in arbres_v],
                    }
            elif rtype == "p3_clandestin":
                auto_k = str(rec.get("automate") or "")
                cid = int(rec.get("circle_id") or 0)
                seat_s = int(rec.get("seat_automate") or 0)
                peuple_s = str(rec.get("peuple_automate") or "")
                arbres_v = (j.get("result") or {}).get("arbres_avant_repousse_par_secteur") or ()
                cland_rows[auto_k].append(
                    {
                        "circle_id": cid,
                        "n_players": _n_players_of(j),
                        "seat_automate": seat_s,
                        "peuple_automate": peuple_s,
                        "score": _score_of(j),
                        "ratio": _ratio_of(j),
                        "arbres_par_secteur": [int(x) for x in arbres_v],
                    }
                )

    if any(v != 0 for v in m01_acc.values()):
        raise RuntimeError(f"Anomalies M0.1 détectées : {m01_acc}")

    # --- 1. Cadran 2D (tous les profils A1..A6 + B0/B1/B3/B4/B6) ---
    cadran: dict[str, dict[str, Any]] = {}
    for prof in [*rep_names, *auto_names]:
        rows = socle_rows.get(prof, [])
        par_taille: dict[str, dict[str, Any]] = {}
        for sz in TAILLES_TABLE:
            sub = [r for r in rows if r["n_players"] == sz]
            par_taille[f"{sz}J"] = {
                "n": len(sub),
                "ratio": _weighted_mean([(r["ratio"], r["weight"]) for r in sub]),
                "t1_t3": sum(1 for r in sub if r["tour_fin"] <= 3),
                "t4": sum(1 for r in sub if r["tour_fin"] == 4),
                "t5_t6": sum(1 for r in sub if 5 <= r["tour_fin"] <= 6),
                "t7": sum(1 for r in sub if r["tour_fin"] == 7),
                "sous_15": sum(1 for r in sub if r["ratio"] < 0.15),
                "sur_95": sum(1 for r in sub if r["ratio"] > 0.95),
            }
        # Moyenne pondérée simple à poids égal entre les 4 tailles pour lecture comparative globale (par famille, jamais inter-familles)
        global_r = _weighted_mean([(r["ratio"], r["weight"]) for r in rows])
        vals_t = [par_taille[f"{sz}J"]["ratio"] for sz in TAILLES_TABLE if par_taille[f"{sz}J"]["ratio"] is not None]
        amp = (max(vals_t) - min(vals_t)) if len(vals_t) == 4 else None
        cadran[prof] = {
            "n_total": len(rows),
            "ratio_pond_global": global_r,
            "amplitude_3j_6j": amp,
            "par_taille": par_taille,
        }

    # --- 2. Épreuve 1 — Recette collective (pires/meilleures tables parmi 197 + 9 Présages) ---
    epreuve1: dict[str, dict[str, Any]] = {}
    for prof in auto_names:
        rows = socle_rows.get(prof, [])
        nat_rows = [r for r in rows if r["plan"] == "naturel"]
        by_cid: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for r in nat_rows:
            by_cid[r["circle_id"]].append(r)
        circle_stats: list[dict[str, Any]] = []
        for cid, sub in by_cid.items():
            mr = sum(x["ratio"] for x in sub) / len(sub)
            peu_s = "-".join(PEUPLE_LABELS.get(p) or p[0] for p in sub[0]["peuples"])
            circle_stats.append(
                {
                    "circle_id": cid,
                    "n_players": sub[0]["n_players"],
                    "peuples_sigle": peu_s,
                    "ratio_moy": round(mr, 5),
                    "n": len(sub),
                }
            )
        circle_stats.sort(key=lambda c: (c["ratio_moy"], c["circle_id"]))
        nb_sur_75 = sum(1 for c in circle_stats if c["ratio_moy"] > 0.75)

        pres_stats: dict[str, dict[str, Any]] = {}
        for pid in PRESAGES_9:
            sub = [r for r in rows if r["presage_id"] == pid]
            n_p = len(sub)
            t13 = sum(1 for r in sub if r["tour_fin"] <= 3)
            t4 = sum(1 for r in sub if r["tour_fin"] == 4)
            t56 = sum(1 for r in sub if 5 <= r["tour_fin"] <= 6)
            t7 = sum(1 for r in sub if r["tour_fin"] == 7)
            pt7 = sum(1 for r in sub if r["tour_fin"] == 7 and r["presage_t7"])
            part_t16 = ((t13 + t4 + t56) / n_p) if n_p > 0 else None
            pres_stats[pid] = {
                "n": n_p,
                "t1_t3": t13,
                "t4": t4,
                "t5_t6": t56,
                "t7": t7,
                "part_t1_t6": part_t16,
                "presage_atteint_t7": pt7,
            }
        epreuve1[prof] = {
            "nb_cercles_naturels": len(circle_stats),
            "nb_cercles_sur_75_pct": nb_sur_75,
            "pires_5_tables": circle_stats[:5],
            "meilleures_5_tables": list(reversed(circle_stats[-5:])),
            "presages": pres_stats,
        }

    # --- 3. Épreuve 2 — Passager clandestin (apparié à B6_ROLLOUT naturel) ---
    epreuve2: dict[str, dict[str, Any]] = {}
    for prof in auto_names:
        crows = cland_rows.get(prof, [])
        by_size: dict[str, list[dict[str, Any]]] = defaultdict(list)
        by_peuple: dict[str, list[dict[str, Any]]] = defaultdict(list)
        all_paired: list[dict[str, Any]] = []
        for r in crows:
            ref = b6_nat_ref.get(r["circle_id"])
            if ref is None:
                continue
            d_arbres = r["score"] - ref["score"]
            d_ratio = r["ratio"] - ref["ratio"]
            av = r["arbres_par_secteur"]
            seat_s = r["seat_automate"]
            if len(av) >= 3 and seat_s < len(av):
                own_a = float(av[seat_s])
                mates_a = (sum(float(x) for x in av) - own_a) / (len(av) - 1)
                ref_av = ref["arbres_par_secteur"]
                ref_own_a = float(ref_av[seat_s]) if seat_s < len(ref_av) else own_a
                ref_mates_a = (
                    (sum(float(x) for x in ref_av) - ref_own_a) / (len(ref_av) - 1)
                    if len(ref_av) >= 3
                    else mates_a
                )
            else:
                continue
            entry = {
                "d_arbres": float(d_arbres),
                "d_ratio": float(d_ratio),
                "own_a": own_a,
                "mates_a": mates_a,
                "d_own_a": own_a - ref_own_a,
                "d_mates_a": mates_a - ref_mates_a,
            }
            all_paired.append(entry)
            by_size[f"{r['n_players']}J"].append(entry)
            by_peuple[r["peuple_automate"]].append(entry)

        def _agg(es: list[dict[str, Any]]) -> dict[str, Any]:
            if not es:
                return {
                    "n": 0,
                    "d_arbres_moy": None,
                    "d_ratio_moy": None,
                    "own_a_moy": None,
                    "mates_a_moy": None,
                    "d_own_a_moy": None,
                    "d_mates_a_moy": None,
                }
            n_e = len(es)
            return {
                "n": n_e,
                "d_arbres_moy": round(sum(x["d_arbres"] for x in es) / n_e, 3),
                "d_ratio_moy": round(sum(x["d_ratio"] for x in es) / n_e, 5),
                "own_a_moy": round(sum(x["own_a"] for x in es) / n_e, 3),
                "mates_a_moy": round(sum(x["mates_a"] for x in es) / n_e, 3),
                "d_own_a_moy": round(sum(x["d_own_a"] for x in es) / n_e, 3),
                "d_mates_a_moy": round(sum(x["d_mates_a"] for x in es) / n_e, 3),
            }

        epreuve2[prof] = {
            "global": _agg(all_paired),
            "par_taille": {f"{sz}J": _agg(by_size[f"{sz}J"]) for sz in TAILLES_TABLE},
            "par_peuple": {p: _agg(by_peuple[p]) for p in UNIVERSAL_ORDER},
        }

    # --- 4. Contrôle factuel des 3 signaux d'alerte C.7 ---
    b6x1_g = cadran["B6_ROLLOUT"]["ratio_pond_global"]
    b6x4_g = cadran["B6_ROLLOUT_X4"]["ratio_pond_global"]
    max_auto_prof = max(
        auto_names,
        key=lambda p: cadran[p]["ratio_pond_global"] if cadran[p]["ratio_pond_global"] is not None else -1.0,
    )
    max_auto_g = cadran[max_auto_prof]["ratio_pond_global"]
    ecart_b6x1 = (b6x1_g - max_auto_g) if (b6x1_g is not None and max_auto_g is not None) else None
    ecart_b6x4 = (b6x4_g - max_auto_g) if (b6x4_g is not None and max_auto_g is not None) else None

    alertes_c7 = {
        "alerte_1_plafond": {
            "meilleur_automate": max_auto_prof,
            "ratio_meilleur_automate": max_auto_g,
            "ratio_b6_x1": b6x1_g,
            "ratio_b6_x4": b6x4_g,
            "ecart_b6x1_moins_meilleur_auto": ecart_b6x1,
            "ecart_b6x4_moins_meilleur_auto": ecart_b6x4,
        },
        "alerte_2_faille_locale_ou_presage": {
            prof: {
                "nb_tables_sur_75_pct": epreuve1[prof]["nb_cercles_sur_75_pct"],
                "presages_sur_50_pct_t1_t6": [
                    pid
                    for pid in PRESAGES_9
                    if (epreuve1[prof]["presages"][pid]["part_t1_t6"] or 0.0) > 0.50
                ],
            }
            for prof in auto_names
        },
        "alerte_3_roue_libre_peuple": {
            prof: {
                "pire_peuple": min(
                    UNIVERSAL_ORDER,
                    key=lambda p: epreuve2[prof]["par_peuple"][p]["d_arbres_moy"]
                    if epreuve2[prof]["par_peuple"][p]["d_arbres_moy"] is not None
                    else 0.0,
                ),
                "moins_impactant_peuple": max(
                    UNIVERSAL_ORDER,
                    key=lambda p: epreuve2[prof]["par_peuple"][p]["d_arbres_moy"]
                    if epreuve2[prof]["par_peuple"][p]["d_arbres_moy"] is not None
                    else -999.0,
                ),
                "ecart_min_max_arbres": round(
                    max(
                        epreuve2[prof]["par_peuple"][p]["d_arbres_moy"] or 0.0
                        for p in UNIVERSAL_ORDER
                    )
                    - min(
                        epreuve2[prof]["par_peuple"][p]["d_arbres_moy"] or 0.0
                        for p in UNIVERSAL_ORDER
                    ),
                    3,
                ),
            }
            for prof in auto_names
        },
    }

    # --- Rédaction Markdown (hygiène stricte, colonnes 3J/4J/5J/6J séparées) ---
    total_parties = sum(v["parties"] for v in tirs_vus.values())
    lines: list[str] = [
        "# Rapport Marche 3bis — Double épreuve des 6 routines automatiques (`A1..A6`)",
        "",
        "Étalon unique prioritaire : Mode unique v1.0 (Départ 2-2 à 1 Insecte, 197 tables / 579 départs Présage).",
        f"Exécution PyPy 3.11 (`EXPLORATION_M2_M3`, `holdout_violations = {total_hv}`, `dnr = {total_dnr}`, `M0.1 = {m01_acc}`).",
        f"Volume total des 14 tirs : **{total_parties}** parties (Volet A + Volet B : `9 312` parties homogènes `A1..A6` et `5 760` parties mixtes passager clandestin).",
        "",
        "## 1. Cadran 2D « Degré de sophistication × Valeur apportée »",
        "",
        "Les colonnes `3J`, `4J`, `5J` et `6J` restent séparées et aucune note composite n'est calculée.",
        "",
        "| Profil | Niveau | Principe | 3J | 4J | 5J | 6J | Amp. | Global | Écart vs B1 | Écart vs B6 x1 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    b1_g = cadran["B1_DEBUTANT"]["ratio_pond_global"]
    for prof, niv, desc in [*REPERES_VOLET_A, *AUTOMATE_META]:
        c = cadran[prof]
        pt = c["par_taille"]
        g = c["ratio_pond_global"]
        d_b1 = (g - b1_g) if (g is not None and b1_g is not None) else None
        d_b6 = (g - b6x1_g) if (g is not None and b6x1_g is not None) else None
        lines.append(
            f"| `{prof}` | {niv} | {desc} | {_fmt_pct(pt['3J']['ratio'])} | {_fmt_pct(pt['4J']['ratio'])} | {_fmt_pct(pt['5J']['ratio'])} | {_fmt_pct(pt['6J']['ratio'])} | {_fmt_pct(c['amplitude_3j_6j'])} | {_fmt_pct(g)} | {_fmt_pts(d_b1)} | {_fmt_pts(d_b6)} |"
        )

    lines.extend(
        [
            "",
            "## 2. Épreuve 1 — Recette collective (tables homogènes `A1..A6`)",
            "",
            "### 2.1. Répartition des fins de partie et extrêmes par taille (`3J / 4J / 5J / 6J`)",
            "",
            "| Routine | Parties | T1-T3 | T4 | T5-T6 | T7 | <15 % | >95 % | Tables >75 % (sur 197) |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for prof in auto_names:
        pt = cadran[prof]["par_taille"]
        t13 = sum(pt[f"{s}J"]["t1_t3"] for s in TAILLES_TABLE)
        t4 = sum(pt[f"{s}J"]["t4"] for s in TAILLES_TABLE)
        t56 = sum(pt[f"{s}J"]["t5_t6"] for s in TAILLES_TABLE)
        t7 = sum(pt[f"{s}J"]["t7"] for s in TAILLES_TABLE)
        s15 = sum(pt[f"{s}J"]["sous_15"] for s in TAILLES_TABLE)
        s95 = sum(pt[f"{s}J"]["sur_95"] for s in TAILLES_TABLE)
        n_tot = cadran[prof]["n_total"]
        nb75 = epreuve1[prof]["nb_cercles_sur_75_pct"]
        lines.append(
            f"| `{prof}` | {n_tot} | {t13} | {t4} | {t56} | {t7} | {s15} | {s95} | {nb75} |"
        )

    lines.extend(
        [
            "",
            "### 2.2. Pires et meilleures tables naturelles (parmi les 197 cercles)",
            "",
        ]
    )
    for prof in auto_names:
        ep = epreuve1[prof]
        pires = " ; ".join(
            f"C{c['circle_id']} ({c['n_players']}J {c['peuples_sigle']} : {c['ratio_moy']*100:.1f} %)"
            for c in ep["pires_5_tables"][:3]
        )
        meil = " ; ".join(
            f"C{c['circle_id']} ({c['n_players']}J {c['peuples_sigle']} : {c['ratio_moy']*100:.1f} %)"
            for c in ep["meilleures_5_tables"][:3]
        )
        lines.append(f"- **`{prof}`** — Pires : {pires} | Meilleures : {meil}")

    lines.extend(
        [
            "",
            "### 2.3. Comportement face aux 9 Présages (part d'arrêts anticipés `T1–T6`)",
            "",
            "| Routine | #01 | #03 | #05 | #13 | #14 | #15 | #19 | #20 | #29 |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for prof in auto_names:
        cells = [_fmt_pct(epreuve1[prof]["presages"][pid]["part_t1_t6"]) for pid in PRESAGES_9]
        lines.append(f"| `{prof}` | " + " | ".join(cells) + " |")

    lines.extend(
        [
            "",
            "## 3. Épreuve 2 — Passager clandestin (`1` automate + `N-1` `B6_ROLLOUT`)",
            "",
            "Écart apparié par graine contre la table pure `N × B6_ROLLOUT` sur les `197` cercles naturels (`960` parties par routine, `160` paires par Peuple).",
            "",
            "### 3.1. Perte collective d'Arbres par taille (`3J / 4J / 5J / 6J`) et survie des secteurs",
            "",
            "| Routine | Global (Arbres) | Global (pts) | 3J | 4J | 5J | 6J | Secteur automate | Secteurs partenaires | Écart auto − part. |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for prof in auto_names:
        g = epreuve2[prof]["global"]
        pt = epreuve2[prof]["par_taille"]
        diff_am = (
            (g["own_a_moy"] - g["mates_a_moy"])
            if (g["own_a_moy"] is not None and g["mates_a_moy"] is not None)
            else None
        )
        lines.append(
            f"| `{prof}` | {_fmt_num(g['d_arbres_moy'])} | {_fmt_pts(g['d_ratio_moy'])} | {_fmt_num(pt['3J']['d_arbres_moy'])} | {_fmt_num(pt['4J']['d_arbres_moy'])} | {_fmt_num(pt['5J']['d_arbres_moy'])} | {_fmt_num(pt['6J']['d_arbres_moy'])} | {g['own_a_moy']:.2f} | {g['mates_a_moy']:.2f} | {_fmt_num(diff_am)} |"
        )

    lines.extend(
        [
            "",
            "### 3.2. Perte collective d'Arbres par Peuple occupé par l'automate (`160` paires par cellule)",
            "",
            "| Routine | M | R | O | H | E | I | Amplitude M..I |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for prof in auto_names:
        pp = epreuve2[prof]["par_peuple"]
        vals = [_fmt_num(pp[p]["d_arbres_moy"]) for p in UNIVERSAL_ORDER]
        amp_p = alertes_c7["alerte_3_roue_libre_peuple"][prof]["ecart_min_max_arbres"]
        lines.append(f"| `{prof}` | " + " | ".join(vals) + f" | {amp_p:.2f} |")

    lines.extend(
        [
            "",
            "## 4. Contrôle factuel des 3 signaux d'alerte (`C.7`)",
            "",
            "### Alerte 1 — Plafond trop bas",
            f"- Routine la plus élevée : `{max_auto_prof}` à {_fmt_pct(max_auto_g)} (contre `B6_ROLLOUT` à {_fmt_pct(b6x1_g)}, écart {_fmt_pts(ecart_b6x1)} ; et `B6_ROLLOUT_X4` à {_fmt_pct(b6x4_g)}, écart {_fmt_pts(ecart_b6x4)}).",
            "",
            "### Alerte 2 — Faille locale (> 75 %) ou déclenchement massif d'un Présage (> 50 % T1–T6)",
        ]
    )
    for prof in auto_names:
        a2 = alertes_c7["alerte_2_faille_locale_ou_presage"][prof]
        plist = ", ".join(a2["presages_sur_50_pct_t1_t6"]) if a2["presages_sur_50_pct_t1_t6"] else "aucun"
        lines.append(
            f"- `{prof}` : {a2['nb_tables_sur_75_pct']} table(s) naturelle(s) au-dessus de 75 % ; Présages au-dessus de 50 % d'arrêts `T1–T6` : {plist}."
        )
    lines.extend(
        [
            "",
            "### Alerte 3 — Siège ou Peuple en roue libre",
        ]
    )
    for prof in auto_names:
        a3 = alertes_c7["alerte_3_roue_libre_peuple"][prof]
        pp = epreuve2[prof]["par_peuple"]
        p_min = a3["pire_peuple"]
        p_max = a3["moins_impactant_peuple"]
        lines.append(
            f"- `{prof}` : perte la plus marquée sur {p_min} ({_fmt_num(pp[p_min]['d_arbres_moy'])} Arbres), la moins marquée sur {p_max} ({_fmt_num(pp[p_max]['d_arbres_moy'])} Arbres), amplitude {a3['ecart_min_max_arbres']:.2f} Arbres."
        )

    # --- Annexe Volet A : détail 3J / 4J / 5J / 6J des 9 Présages scellés (compétents B3/B4/B6) ---
    comp_volet_a_names = ("B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT", "B6_ROLLOUT_X2", "B6_ROLLOUT_X4")
    comp_rows_a = [r for pname in comp_volet_a_names for r in socle_rows.get(pname, [])]
    presages_va_par_taille: dict[str, dict[str, Any]] = {}
    for pid in PRESAGES_9:
        entry_sz: dict[str, Any] = {}
        for sz in TAILLES_TABLE:
            sub = [r for r in comp_rows_a if r["presage_id"] == pid and r["n_players"] == sz]
            n_s = len(sub)
            t13 = sum(1 for r in sub if r["tour_fin"] <= 3)
            t4 = sum(1 for r in sub if r["tour_fin"] == 4)
            t56 = sum(1 for r in sub if 5 <= r["tour_fin"] <= 6)
            t7 = sum(1 for r in sub if r["tour_fin"] == 7)
            pt7 = sum(1 for r in sub if r["tour_fin"] == 7 and r["presage_t7"])
            entry_sz[f"{sz}J"] = {
                "n": n_s,
                "t1_t3": t13,
                "t4": t4,
                "t5_t6": t56,
                "t7": t7,
                "part_t1_t6": ((t13 + t4 + t56) / n_s) if n_s > 0 else None,
                "presage_atteint_t7": pt7,
            }
        presages_va_par_taille[pid] = entry_sz

    lines.extend(
        [
            "",
            "## 5. Annexe Volet A — Détail `3J / 4J / 5J / 6J` des 9 Présages scellés (`B3`, `B4`, `B6`)",
            "",
            "Part d'arrêts anticipés `T1–T6` (et effectif `k/n`) sur les `5 432` parties compétentes du Volet A :",
            "",
            "| Présage | 3J (T1–T6) | 4J (T1–T6) | 5J (T1–T6) | 6J (T1–T6) | Atteint T7 (3J/4J/5J/6J) |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for pid in PRESAGES_9:
        ep_a = presages_va_par_taille[pid]
        cells_sz = []
        t7_hits = []
        for sz in TAILLES_TABLE:
            d_sz = ep_a[f"{sz}J"]
            k_16 = d_sz["t1_t3"] + d_sz["t4"] + d_sz["t5_t6"]
            cells_sz.append(f"{_fmt_pct(d_sz['part_t1_t6'])} ({k_16}/{d_sz['n']})")
            t7_hits.append(f"{d_sz['presage_atteint_t7']}/{d_sz['t7']}")
        lines.append(
            f"| `{pid}` | " + " | ".join(cells_sz) + " | " + " / ".join(t7_hits) + " |"
        )

    md = "\n".join(lines) + "\n"
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte="Rapport Marche 3bis Automates")

    synthese: dict[str, Any] = {
        "schema": "marche3bis-synthese-v1",
        "duree_analyse_s": round(time.perf_counter() - t0, 2),
        "mode_holdout": "EXPLORATION_M2_M3",
        "holdout_violations": total_hv,
        "decisions_non_retrouvees_total": total_dnr,
        "m0_1": m01_acc,
        "total_parties_14_tirs": total_parties,
        "tirs": tirs_vus,
        "cadran_2d": cadran,
        "epreuve1_recette_collective": epreuve1,
        "epreuve2_passager_clandestin": epreuve2,
        "alertes_c7": alertes_c7,
        "presages_volet_a_par_taille": presages_va_par_taille,
    }
    verifier_sans_nan(synthese)

    rapport_path.parent.mkdir(parents=True, exist_ok=True)
    synthese_path.parent.mkdir(parents=True, exist_ok=True)
    rapport_path.write_text(md, encoding="utf-8", newline="\n")
    synthese_path.write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"[marche3bis] écrit {rapport_path} et {synthese_path} en {synthese['duree_analyse_s']} s")
    return synthese


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyseur Marche 3bis (A1..A6).")
    parser.add_argument("--artifacts-dir", type=Path, required=True)
    parser.add_argument("--rapport", type=Path, default=ROOT / "docs" / "RAPPORT_MARCHE3BIS_AUTOMATES.md")
    parser.add_argument("--synthese", type=Path, default=ROOT / "data" / "marche3bis" / "synthese_marche3bis.json")
    args = parser.parse_args()
    analyser_marche3bis(args.artifacts_dir, rapport_path=args.rapport, synthese_path=args.synthese)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
