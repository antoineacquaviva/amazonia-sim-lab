"""Analyse déterministe Marche 3 : criblage C0..C9, sélection F1/F2, étalonnage Passe A/B et rapport."""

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

from analysis.lecteurs_v1 import validate_fact_journal
from analysis.lecteurs_v1.common_hygiene import (
    PRESAGES_9,
    PRESAGES_EVEIL,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import palets_init_par_secteur
from campaigns.marche2_candidat import (
    REGLAGES_MARCHE3,
    sonde_difficile_marche3_overrides,
)
from engine.catalog_candidat import CATALOG_CANDIDAT_30_TILES

CRIBLE_ORDER: tuple[str, ...] = (
    "C0_TEMOIN_M2",
    "C1_POS_22",
    "C2_POS_23",
    "C3_POS_22_INS1",
    "C4_FORET_11233_D22",
    "C5_FORET_12224_D12",
    "C6_FORET_12233_D23",
    "C7_FORET_12234_D22",
    "C8_HORLOGE_H1_D22",
    "C9_CROISE_12234_H2_D22",
)
GROUPE_1_IDS: tuple[str, ...] = ("C1_POS_22", "C2_POS_23", "C3_POS_22_INS1")
GROUPE_2_IDS: tuple[str, ...] = (
    "C4_FORET_11233_D22",
    "C5_FORET_12224_D12",
    "C6_FORET_12233_D23",
    "C7_FORET_12234_D22",
    "C8_HORLOGE_H1_D22",
    "C9_CROISE_12234_H2_D22",
)
CRIBLE_PROFILES: tuple[str, ...] = (
    "B1_DEBUTANT",
    "B3_ATTENTIF",
    "B4_EXPERT",
    "B6_ROLLOUT",
    "B6_ROLLOUT_X4",
)
COMPETENT_CRIBLE_PROFILES: frozenset[str] = frozenset(
    {"B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT", "B6_ROLLOUT_X4"}
)
SIZES: tuple[int, ...] = (3, 4, 5, 6)

REGLAGE_META: dict[str, dict[str, str]] = {
    "C0_TEMOIN_M2": {"foret": "1-1-2-3-4 (11)", "horloge": "H0", "pos": "(1,2) / P=3 / I=(2,3)", "role": "Témoin Marche 2 en 7 tours"},
    "C1_POS_22": {"foret": "1-1-2-3-4 (11)", "horloge": "H0", "pos": "(2,2) / P=3 / I=(3,4)", "role": "Intermédiaire 2-2, P1 libre"},
    "C2_POS_23": {"foret": "1-1-2-3-4 (11)", "horloge": "H0", "pos": "(2,3) / P=4 / I=(3,4)", "role": "Position avancée 2-3"},
    "C3_POS_22_INS1": {"foret": "1-1-2-3-4 (11)", "horloge": "H0", "pos": "(2,2) / P=3 / I=(3,)", "role": "Départ 2-2 + 1 seul Insecte posé"},
    "C4_FORET_11233_D22": {"foret": "1-1-2-3-3 (10)", "horloge": "H0", "pos": "(2,2) / P=3 / I=(3,4)", "role": "Borne 10 arbres, P4-P5 à 3-3"},
    "C5_FORET_12224_D12": {"foret": "1-2-2-2-4 (11)", "horloge": "H0", "pos": "(1,2) / P=3 / I=(2,3)", "role": "11 arbres tendu dès P2 en 1-2"},
    "C6_FORET_12233_D23": {"foret": "1-2-2-3-3 (11)", "horloge": "H0", "pos": "(2,3) / P=4 / I=(3,4)", "role": "11 arbres à Cœur=3 en 2-3"},
    "C7_FORET_12234_D22": {"foret": "1-2-2-3-4 (12)", "horloge": "H0", "pos": "(2,2) / P=3 / I=(3,4)", "role": "Borne 12 arbres en 2-2"},
    "C8_HORLOGE_H1_D22": {"foret": "1-1-2-3-4 (11)", "horloge": "H1_ALTERNEE", "pos": "(2,2) / P=3 / I=(3,4)", "role": "Horloge alternée [Dev,AL,SP]x2"},
    "C9_CROISE_12234_H2_D22": {"foret": "1-2-2-3-4 (12)", "horloge": "H2_EQUILIBREE_222", "pos": "(2,2) / P=3 / I=(3,4)", "role": "Croisé 12 arbres + horloge 2/2/2"},
}


def _parse_detail(detail: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if not detail:
        return out
    for part in detail.replace(";", ",").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _fmt_pct(val: float | None, nd: int = 1) -> str:
    if val is None:
        return "—"
    return f"{val * 100.0:.{nd}f} %".replace(".", ",")


def _fmt_pts(val: float | None, nd: int = 1) -> str:
    if val is None:
        return "—"
    return f"{val * 100.0:+.{nd}f} pt".replace(".", ",")


def _iter_journal_records(gz_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with gzip.open(gz_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s:
                rows.append(json.loads(s))
    return rows


def _heart_clearcut_flags(journal: dict[str, Any]) -> tuple[bool, bool, set[int], set[int]]:
    """Retourne (has_t1, has_any, seats_t1, seats_any) pour les Coupes rases du Cœur (parcelle == 5)."""
    seats_t1: set[int] = set()
    seats_any: set[int] = set()
    for op in journal.get("operations") or ():
        if op.get("action") != "COUPE_RASE":
            continue
        det = _parse_detail(str(op.get("detail") or ""))
        if det.get("parcelle") != "5":
            continue
        sec_raw = det.get("secteur")
        seat = int(sec_raw) if (sec_raw is not None and sec_raw.isdigit()) else -1
        seats_any.add(seat)
        if int(op.get("tour") or 0) == 1:
            seats_t1.add(seat)
    return (bool(seats_t1), bool(seats_any), seats_t1, seats_any)


def _ratio_avant_apres(journal: dict[str, Any]) -> tuple[float, float]:
    meta = journal["meta"]
    res = journal["result"]
    n_p = len(meta["peuples"])
    palets = palets_init_par_secteur(meta)
    denom = float(palets * n_p)
    score_apres = float(res["score_final"])
    turns = journal.get("turns") or []
    arbres_avant_list = res.get("arbres_avant_repousse")
    if isinstance(arbres_avant_list, list) and len(arbres_avant_list) == n_p:
        score_avant = float(sum(int(x) for x in arbres_avant_list))
    elif turns:
        score_avant = float(sum(int(x) for x in (turns[-1].get("arbres_par_secteur") or ())))
    else:
        score_avant = score_apres
    return (score_avant / denom, score_apres / denom)


def analyser_un_reglage_crible(art_dir: Path, expected_reglage: str) -> dict[str, Any]:
    res_json = json.loads((art_dir / "resultat.json").read_text(encoding="utf-8"))
    assert int(res_json["holdout_violations"]) == 0, f"Holdout violation in {art_dir}"
    assert int(res_json["decisions_non_retrouvees_total"]) == 0, f"DNR > 0 in {art_dir}"
    prm = res_json.get("parametres") or {}
    assert prm.get("reglage") == expected_reglage, (prm.get("reglage"), expected_reglage)
    assert prm.get("sans_arret_presage") is True

    records = _iter_journal_records(art_dir / "resultat.journals.jsonl.gz")
    assert len(records) == 1773, f"Attendu 1773 parties dans {art_dir}, lu {len(records)}"

    by_prof_ratios: dict[str, list[float]] = defaultdict(list)
    by_prof_avant: dict[str, list[float]] = defaultdict(list)
    by_prof_size: dict[tuple[str, int], list[float]] = defaultdict(list)
    by_prof_t1_coeur: dict[str, int] = defaultdict(int)
    by_prof_any_coeur: dict[str, int] = defaultdict(int)
    by_prof_sect_t1: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    by_prof_sect_any: dict[str, list[int]] = defaultdict(lambda: [0, 0])

    # Appariement graine 0 par (profil, tuple(peuples)) : la 1re occurrence de chaque cercle est rep_idx=0
    seed0_by_prof_circle: dict[str, dict[tuple[str, ...], float]] = defaultdict(dict)

    comp_ratios: list[float] = []
    comp_inf_15 = 0
    comp_sup_95 = 0
    comp_t1_coeur = 0
    comp_any_coeur = 0

    for rec in records:
        prof = str(rec["profil"])
        j = rec["journal"]
        v_rep, _ = validate_fact_journal(j)
        assert v_rep.ok_contrat and v_rep.ok_comptable and v_rep.anomalies == (), (
            expected_reglage,
            v_rep.anomalies,
        )
        assert int(j["result"]["tour_fin"]) == 7, f"Partie arrêtée avant T7 en mode 7T : {expected_reglage}"
        peuples = tuple(j["meta"]["peuples"])
        n_p = len(peuples)
        r_av, r_ap = _ratio_avant_apres(j)
        has_t1, has_any, s_t1, s_any = _heart_clearcut_flags(j)

        by_prof_ratios[prof].append(r_ap)
        by_prof_avant[prof].append(r_av)
        by_prof_size[(prof, n_p)].append(r_ap)
        if peuples not in seed0_by_prof_circle[prof]:
            seed0_by_prof_circle[prof][peuples] = r_ap

        if has_t1:
            by_prof_t1_coeur[prof] += 1
        if has_any:
            by_prof_any_coeur[prof] += 1
        by_prof_sect_t1[prof][0] += len([s for s in s_t1 if s >= 0])
        by_prof_sect_t1[prof][1] += n_p
        by_prof_sect_any[prof][0] += len([s for s in s_any if s >= 0])
        by_prof_sect_any[prof][1] += n_p

        if prof in COMPETENT_CRIBLE_PROFILES:
            comp_ratios.append(r_ap)
            if r_ap < 0.15:
                comp_inf_15 += 1
            if r_ap > 0.95:
                comp_sup_95 += 1
            if has_t1:
                comp_t1_coeur += 1
            if has_any:
                comp_any_coeur += 1

    assert len(comp_ratios) == 1379
    par_profil: dict[str, dict[str, Any]] = {}
    for prof in CRIBLE_PROFILES:
        vals = by_prof_ratios[prof]
        vals_av = by_prof_avant[prof]
        n_g = len(vals)
        par_taille = {
            str(sz): round(sum(by_prof_size[(prof, sz)]) / len(by_prof_size[(prof, sz)]), 6)
            for sz in SIZES
        }
        st1 = by_prof_sect_t1[prof]
        sany = by_prof_sect_any[prof]
        par_profil[prof] = {
            "n": n_g,
            "ratio_apres_moy": round(sum(vals) / n_g, 6),
            "ratio_avant_moy": round(sum(vals_av) / n_g, 6),
            "repousse_gain_moy": round((sum(vals) - sum(vals_av)) / n_g, 6),
            "par_taille": par_taille,
            "amplitude_3j_6j": round(max(par_taille.values()) - min(par_taille.values()), 6),
            "part_parties_coeur_t1": round(by_prof_t1_coeur[prof] / n_g, 6),
            "part_parties_coeur_7t": round(by_prof_any_coeur[prof] / n_g, 6),
            "part_secteurs_coeur_t1": round(st1[0] / st1[1], 6) if st1[1] else 0.0,
            "part_secteurs_coeur_7t": round(sany[0] / sany[1], 6) if sany[1] else 0.0,
        }

    b6_mean = par_profil["B6_ROLLOUT"]["ratio_apres_moy"]
    b6_amp = par_profil["B6_ROLLOUT"]["amplitude_3j_6j"]
    b6x4_mean = par_profil["B6_ROLLOUT_X4"]["ratio_apres_moy"]
    b1_mean = par_profil["B1_DEBUTANT"]["ratio_apres_moy"]

    # Écart apparié exact sur les 197 tables (moyenne des profils et graine 0 directe)
    ecart_b6x4_b1_moy = round(b6x4_mean - b1_mean, 6)
    circles_197 = sorted(seed0_by_prof_circle["B6_ROLLOUT_X4"].keys())
    assert len(circles_197) == 197
    ecart_b6x4_b1_seed0 = round(
        sum(
            seed0_by_prof_circle["B6_ROLLOUT_X4"][c] - seed0_by_prof_circle["B1_DEBUTANT"][c]
            for c in circles_197
        )
        / 197.0,
        6,
    )
    ecart_b6x4_b6_moy = round(b6x4_mean - b6_mean, 6)

    part_inf_15 = round(comp_inf_15 / len(comp_ratios), 6)
    part_sup_95 = round(comp_sup_95 / len(comp_ratios), 6)

    return {
        "reglage": expected_reglage,
        "meta_plateau": REGLAGE_META[expected_reglage],
        "n_parties": len(records),
        "n_competentes": len(comp_ratios),
        "holdout_violations": 0,
        "dnr": 0,
        "lr_o1": {
            "n_inf_15": comp_inf_15,
            "part_inf_15": part_inf_15,
            "n_sup_95": comp_sup_95,
            "part_sup_95": part_sup_95,
            "qualifie_filtre_1": (part_inf_15 <= 0.002 + 1e-12 and part_sup_95 <= 0.020 + 1e-12),
            "penalite_repli_filtre_1": round(5.0 * part_inf_15 + part_sup_95, 6),
            "part_parties_coeur_t1_comp": round(comp_t1_coeur / len(comp_ratios), 6),
            "part_parties_coeur_7t_comp": round(comp_any_coeur / len(comp_ratios), 6),
        },
        "zone_normal_b6": {
            "ratio_b6": b6_mean,
            "amplitude_3j_6j_b6": b6_amp,
            "dans_55_70": (0.55 <= b6_mean <= 0.70),
            "amp_sous_4_5": (b6_amp <= 0.045 + 1e-12),
            "qualifie_filtre_2": (0.55 <= b6_mean <= 0.70 and b6_amp <= 0.045 + 1e-12),
            "dist_55_70": round(
                0.0 if 0.55 <= b6_mean <= 0.70 else (0.55 - b6_mean if b6_mean < 0.55 else b6_mean - 0.70),
                6,
            ),
        },
        "ecarts_strategiques": {
            "b6x4_moins_b1_moy": ecart_b6x4_b1_moy,
            "b6x4_moins_b1_graine0": ecart_b6x4_b1_seed0,
            "b6x4_moins_b6_moy": ecart_b6x4_b6_moy,
        },
        "par_profil": par_profil,
    }


def selectionner_finaliste_groupe(
    candidats_ids: tuple[str, ...],
    par_reglage: dict[str, dict[str, Any]],
    nom_groupe: str,
) -> dict[str, Any]:
    """Applique la règle lexicographique déterministe en 3 filtres (zéro note composite)."""
    # Filtre 1 : LR-O1 sur parties compétentes (part(<15%) <= 0,2% ET part(>95%) <= 2,0%)
    f1_exact = [cid for cid in candidats_ids if par_reglage[cid]["lr_o1"]["qualifie_filtre_1"]]
    if f1_exact:
        f1_retenus = f1_exact
        f1_mode = "qualification directe (part < 15 % <= 0,2 % et part > 95 % <= 2,0 %)"
    else:
        ranked_f1 = sorted(
            candidats_ids,
            key=lambda cid: (par_reglage[cid]["lr_o1"]["penalite_repli_filtre_1"], cid),
        )
        f1_retenus = ranked_f1[:2]
        f1_mode = "repli sur les 2 candidats minimisant 5 * part(< 15 %) + part(> 95 %)"

    # Filtre 2 : ratio B6 dans [55,0 %, 70,0 %] ET amplitude 3J..6J <= 4,5 pts
    f2_exact = [cid for cid in f1_retenus if par_reglage[cid]["zone_normal_b6"]["qualifie_filtre_2"]]
    if f2_exact:
        f2_retenus = f2_exact
        f2_mode = "qualification directe (B6 dans [55,0 % ; 70,0 %] et amplitude 3J-6J <= 4,5 pts)"
    else:
        ranked_f2 = sorted(
            f1_retenus,
            key=lambda cid: (
                par_reglage[cid]["zone_normal_b6"]["dist_55_70"],
                max(0.0, par_reglage[cid]["zone_normal_b6"]["amplitude_3j_6j_b6"] - 0.045),
                cid,
            ),
        )
        f2_retenus = ranked_f2[:2]
        f2_mode = "repli sur les 2 qualifiés les plus proches de [55,0 % ; 70,0 %]"

    # Filtre 3 : départage par l'écart stratégique B6_ROLLOUT_X4 - B1_DEBUTANT (égalité à 0,2 pt -> B6_X4 - B6)
    best_gap = max(par_reglage[cid]["ecarts_strategiques"]["b6x4_moins_b1_moy"] for cid in f2_retenus)
    proches = [
        cid
        for cid in f2_retenus
        if best_gap - par_reglage[cid]["ecarts_strategiques"]["b6x4_moins_b1_moy"] <= 0.002 + 1e-12
    ]
    if len(proches) == 1:
        elu = proches[0]
        f3_mode = "maximum de (B6 x4 - B1)"
    else:
        proches_sorted = sorted(
            proches,
            key=lambda cid: (
                -par_reglage[cid]["ecarts_strategiques"]["b6x4_moins_b6_moy"],
                -par_reglage[cid]["ecarts_strategiques"]["b6x4_moins_b1_moy"],
                cid,
            ),
        )
        elu = proches_sorted[0]
        f3_mode = "écart (B6 x4 - B1) à moins de 0,2 pt : départage par maximum de (B6 x4 - B6 x1)"

    return {
        "groupe": nom_groupe,
        "candidats": list(candidats_ids),
        "filtre1_retenus": f1_retenus,
        "filtre1_mode": f1_mode,
        "filtre2_retenus": f2_retenus,
        "filtre2_mode": f2_mode,
        "filtre3_proches": proches,
        "filtre3_mode": f3_mode,
        "elu": elu,
    }


def cmd_criblage(args: argparse.Namespace) -> int:
    crible_dir: Path = args.crible_dir
    par_reglage: dict[str, dict[str, Any]] = {}
    for idx, reg_id in enumerate(CRIBLE_ORDER):
        sub_dir = crible_dir / f"tir-m3-crible-c{idx}"
        par_reglage[reg_id] = analyser_un_reglage_crible(sub_dir, reg_id)

    sel_f1 = selectionner_finaliste_groupe(GROUPE_1_IDS, par_reglage, "Groupe 1 (plateau 1-1-2-3-4 et H0)")
    sel_f2 = selectionner_finaliste_groupe(GROUPE_2_IDS, par_reglage, "Groupe 2 (levier forêt et/ou horloge)")

    payload = {
        "schema": "marche3-criblage-v1",
        "parties_totales": sum(r["n_parties"] for r in par_reglage.values()),
        "holdout_violations": 0,
        "decisions_non_retrouvees_total": 0,
        "par_reglage": par_reglage,
        "selection_f1": sel_f1,
        "selection_f2": sel_f2,
        "f1": sel_f1["elu"],
        "f2": sel_f2["elu"],
    }
    verifier_sans_nan(payload)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"F1 = {sel_f1['elu']} ({sel_f1['filtre1_mode']} -> {sel_f1['filtre2_mode']} -> {sel_f1['filtre3_mode']})")
    print(f"F2 = {sel_f2['elu']} ({sel_f2['filtre1_mode']} -> {sel_f2['filtre2_mode']} -> {sel_f2['filtre3_mode']})")
    for reg_id in CRIBLE_ORDER:
        r = par_reglage[reg_id]
        print(
            f"  {reg_id:24s} | <15%={_fmt_pct(r['lr_o1']['part_inf_15'], 2)} | >95%={_fmt_pct(r['lr_o1']['part_sup_95'], 2)} "
            f"| B6={_fmt_pct(r['zone_normal_b6']['ratio_b6'], 1)} (amp={_fmt_pct(r['zone_normal_b6']['amplitude_3j_6j_b6'], 1)}) "
            f"| B6x4-B1={_fmt_pts(r['ecarts_strategiques']['b6x4_moins_b1_moy'], 1)} "
            f"| CoeurT1={_fmt_pct(r['lr_o1']['part_parties_coeur_t1_comp'], 2)}"
        )
    return 0


def cmd_passe_a(args: argparse.Namespace) -> int:
    art_dir: Path = args.art_dir
    res_json = json.loads((art_dir / "resultat.json").read_text(encoding="utf-8"))
    assert int(res_json["holdout_violations"]) == 0
    assert int(res_json["decisions_non_retrouvees_total"]) == 0
    assert (res_json.get("parametres") or {}).get("sans_arret_presage") is True

    records = _iter_journal_records(art_dir / "resultat.journals.jsonl.gz")
    assert len(records) == 2316, f"Attendu 2316 parties Passe A, lu {len(records)}"

    # Pour chaque couple (p, N), extraire progres_effectif(t) pour t=1..6 sur les départs où presage_id == p
    progres_by_pn: dict[tuple[str, int], list[list[int]]] = defaultdict(list)
    for rec in records:
        j = rec["journal"]
        meta = j["meta"]
        pid = meta.get("presage_id")
        if pid not in PRESAGES_9:
            continue
        n_p = len(meta["peuples"])
        turns = j["turns"]
        assert len(turns) == 7
        curve: list[int] = []
        for t_idx in range(6):
            pfa = turns[t_idx]["presages_fin_assaut"][pid]
            val = int(pfa["compteur"]) + (1 if bool(pfa["jumelle_enracinee"]) else 0)
            curve.append(val)
        progres_by_pn[(pid, n_p)].append(curve)

    s0_grid: dict[str, list[int]] = {}
    details: dict[str, dict[str, Any]] = {}

    for pid in PRESAGES_9:
        is_eveil = pid in PRESAGES_EVEIL
        marge_eveil = 1 if is_eveil else 0
        raw_s: dict[int, int] = {}
        details[pid] = {}
        for sz in SIZES:
            curves = progres_by_pn[(pid, sz)]
            assert len(curves) > 0, f"Aucune partie Passe A pour ({pid}, {sz}J)"
            n_c = len(curves)
            max_t3 = max(c[2] for c in curves)
            max_t4 = max(c[3] for c in curves)
            max_t6 = max(c[5] for c in curves)
            s_min_t3 = max_t3 + 1 + marge_eveil

            def _part_at(t_zero_idx: int, s_val: int, _curves: list[list[int]] = curves) -> float:
                return sum(1 for c in _curves if c[t_zero_idx] >= s_val) / len(_curves)

            # Plus petit entier >= s_min_t3 vérifiant Part(T4 >= S) <= 3,0 %
            s_floor = s_min_t3
            while _part_at(3, s_floor) > 0.03 + 1e-12:
                s_floor += 1

            # Parmi s >= s_floor (qui vérifient tous T3 et T4 <= 3%), choisir celui dont Part(T6 >= S)
            # est le plus proche de 23,0 % (et le plus petit entier en cas d'égalité).
            hi_search = max(s_floor + 2, max_t6 + 2)
            best_s = min(
                range(s_floor, hi_search + 1),
                key=lambda s_cand: (round(abs(_part_at(5, s_cand) - 0.23), 12), s_cand),
            )
            raw_s[sz] = best_s
            details[pid][str(sz)] = {
                "n": n_c,
                "max_observe_t3": max_t3,
                "max_observe_t4": max_t4,
                "max_observe_t6": max_t6,
                "s_min_t3": s_min_t3,
                "s_floor_t4": s_floor,
                "s0_avant_monotonie": best_s,
                "part_t4_s0_brut": round(_part_at(3, best_s), 6),
                "part_t6_s0_brut": round(_part_at(5, best_s), 6),
            }

        # Monotonie 3J <= 4J <= 5J <= 6J
        mono: list[int] = []
        prev = 1
        for sz in SIZES:
            cur = max(prev, raw_s[sz])
            mono.append(cur)
            prev = cur
            curves = progres_by_pn[(pid, sz)]
            details[pid][str(sz)]["s0"] = cur
            details[pid][str(sz)]["part_t3_pred_s0"] = round(
                sum(1 for c in curves if c[2] >= cur) / len(curves), 6
            )
            details[pid][str(sz)]["part_t4_pred_s0"] = round(
                sum(1 for c in curves if c[3] >= cur) / len(curves), 6
            )
            details[pid][str(sz)]["part_t6_pred_s0"] = round(
                sum(1 for c in curves if c[5] >= cur) / len(curves), 6
            )
        s0_grid[pid] = mono

    payload = {
        "schema": "marche3-passe-a-v1",
        "reglage": (res_json.get("parametres") or {}).get("reglage"),
        "n_parties": len(records),
        "holdout_violations": 0,
        "dnr": 0,
        "s0_grid": s0_grid,
        "s0_compact_json": json.dumps(s0_grid, separators=(",", ":")),
        "details": details,
    }
    verifier_sans_nan(payload)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"S0_JSON={payload['s0_compact_json']}")
    for pid in PRESAGES_9:
        t6s = [ _fmt_pct(details[pid][str(sz)]["part_t6_pred_s0"], 1) for sz in SIZES ]
        print(f"  {pid} : S0={s0_grid[pid]} | T6_pred=({', '.join(t6s)})")
    return 0


def cmd_passe_b(args: argparse.Namespace) -> int:
    passe_a = json.loads(args.passe_a_json.read_text(encoding="utf-8"))
    s0_grid: dict[str, list[int]] = passe_a["s0_grid"]
    details_a: dict[str, dict[str, Any]] = passe_a["details"]

    art_dir: Path = args.art_dir
    res_json = json.loads((art_dir / "resultat.json").read_text(encoding="utf-8"))
    assert int(res_json["holdout_violations"]) == 0
    assert int(res_json["decisions_non_retrouvees_total"]) == 0
    assert (res_json.get("parametres") or {}).get("sans_arret_presage") is False

    records = _iter_journal_records(art_dir / "resultat.journals.jsonl.gz")
    assert len(records) == 2316, f"Attendu 2316 parties Passe B, lu {len(records)}"

    tours_by_pn: dict[tuple[str, int], list[int]] = defaultdict(list)
    for rec in records:
        j = rec["journal"]
        meta = j["meta"]
        pid = meta.get("presage_id")
        if pid not in PRESAGES_9:
            continue
        n_p = len(meta["peuples"])
        tours_by_pn[(pid, n_p)].append(int(j["result"]["tour_fin"]))

    s_final_grid: dict[str, list[int]] = {}
    details_b: dict[str, dict[str, Any]] = {}

    for pid in PRESAGES_9:
        s0_row = s0_grid[pid]
        retouched: dict[int, int] = {}
        details_b[pid] = {}
        for idx, sz in enumerate(SIZES):
            s0_val = int(s0_row[idx])
            t_fins = tours_by_pn[(pid, sz)]
            n_sub = len(t_fins)
            assert n_sub > 0
            n_t13 = sum(1 for t in t_fins if 1 <= t <= 3)
            n_t4 = sum(1 for t in t_fins if t == 4)
            n_t56 = sum(1 for t in t_fins if 5 <= t <= 6)
            n_t16 = n_t13 + n_t4 + n_t56
            part_t13 = n_t13 / n_sub
            part_t4 = n_t4 / n_sub
            part_t56 = n_t56 / n_sub
            part_t16 = n_t16 / n_sub
            max_t3_a = int(details_a[pid][str(sz)]["max_observe_t3"])

            if n_t13 > 0 or part_t16 > 0.35 + 1e-12:
                delta = 2 if (part_t16 > 0.43 + 1e-12 or part_t13 > 0.015 + 1e-12) else 1
                motif = f"+{delta} (T1-T3={n_t13}, T1-T6={_fmt_pct(part_t16, 1)})"
            elif part_t16 < 0.15 - 1e-12 and max_t3_a < s0_val - 1:
                delta = -1
                motif = f"-1 (T1-T6={_fmt_pct(part_t16, 1)} < 15 % et max_T3_A={max_t3_a} < {s0_val - 1})"
            else:
                delta = 0
                motif = "0 (stable)"

            s_ret = max(1, s0_val + delta)
            retouched[sz] = s_ret
            details_b[pid][str(sz)] = {
                "n": n_sub,
                "s0": s0_val,
                "arrets_t1_t3": n_t13,
                "arrets_t4": n_t4,
                "arrets_t5_t6": n_t56,
                "part_t1_t3": round(part_t13, 6),
                "part_t4": round(part_t4, 6),
                "part_t5_t6": round(part_t56, 6),
                "part_t1_t6": round(part_t16, 6),
                "delta_retouche": delta,
                "motif_retouche": motif,
                "s_avant_monotonie": s_ret,
            }

        mono: list[int] = []
        prev = 1
        for sz in SIZES:
            cur = max(prev, retouched[sz])
            mono.append(cur)
            prev = cur
            details_b[pid][str(sz)]["s_final"] = cur
        s_final_grid[pid] = mono

    payload = {
        "schema": "marche3-passe-b-v1",
        "reglage": (res_json.get("parametres") or {}).get("reglage"),
        "n_parties": len(records),
        "holdout_violations": 0,
        "dnr": 0,
        "s0_grid": s0_grid,
        "s_final_grid": s_final_grid,
        "s_final_compact_json": json.dumps(s_final_grid, separators=(",", ":")),
        "details": details_b,
    }
    verifier_sans_nan(payload)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"S_FINAL_JSON={payload['s_final_compact_json']}")
    for pid in PRESAGES_9:
        t16s = [_fmt_pct(details_b[pid][str(sz)]["part_t1_t6"], 1) for sz in SIZES]
        t13_tot = sum(details_b[pid][str(sz)]["arrets_t1_t3"] for sz in SIZES)
        print(
            f"  {pid} : S0={s0_grid[pid]} -> S_final={s_final_grid[pid]} "
            f"| PasseB T1-T3={t13_tot}, T1-T6=({', '.join(t16s)})"
        )
    return 0


def _collect_campagne_summary(art_dir: Path) -> dict[str, Any]:
    """Extrait les ratios par profil x taille, Coupes rases du Cœur, taux Présages Temps 3 et Sonde Difficile."""
    norm_by_prof_size: dict[tuple[str, int], list[tuple[float, float]]] = defaultdict(list)
    diff_by_prof_size: dict[tuple[str, int], list[float]] = defaultdict(list)
    comp_coeur_t1 = 0
    comp_coeur_all = 0
    comp_n = 0
    comp_inf_15 = 0
    comp_sup_95 = 0
    comp_t13 = 0
    comp_t4 = 0
    comp_t56 = 0
    comp_t7 = 0
    pres_t3_by_p: dict[str, list[int]] = defaultdict(list)
    pres_t3_by_pn: dict[tuple[str, int], list[int]] = defaultdict(list)

    comp_set = {
        "B3_ATTENTIF",
        "B3_SANS_APPARIEMENT",
        "B4_EXPERT",
        "B4_SANS_APPARIEMENT",
        "B6_ROLLOUT",
        "B6_ROLLOUT_X2",
        "B6_ROLLOUT_X4",
    }

    for gz in sorted(art_dir.rglob("*.journals.jsonl.gz")):
        for rec in _iter_journal_records(gz):
            if rec.get("record_type") != "journal":
                continue
            volet = str(rec.get("volet") or "")
            prof = str(rec.get("profil") or "")
            w = float(rec.get("weight", 1.0))
            j = rec["journal"]
            meta = j["meta"]
            res = j["result"]
            diff = str(meta.get("difficulty") or "NORMAL").upper()
            n_p = len(meta["peuples"])
            _, r_ap = _ratio_avant_apres(j)
            t_fin = int(res["tour_fin"])

            if volet == "v2" or diff == "DIFFICILE":
                diff_by_prof_size[(prof, n_p)].append(r_ap)
                continue

            norm_by_prof_size[(prof, n_p)].append((r_ap, w))
            if prof in comp_set:
                comp_n += 1
                has_t1, has_any, _, _ = _heart_clearcut_flags(j)
                if has_t1:
                    comp_coeur_t1 += 1
                if has_any:
                    comp_coeur_all += 1
                if r_ap < 0.15:
                    comp_inf_15 += 1
                if r_ap > 0.95:
                    comp_sup_95 += 1
                if t_fin <= 3:
                    comp_t13 += 1
                elif t_fin == 4:
                    comp_t4 += 1
                elif t_fin in (5, 6):
                    comp_t56 += 1
                else:
                    comp_t7 += 1
                pid = meta.get("presage_id")
                if pid in PRESAGES_9:
                    pres_t3_by_p[pid].append(t_fin)
                    pres_t3_by_pn[(pid, n_p)].append(t_fin)

    def _wmean(items: list[tuple[float, float]]) -> float | None:
        wt = sum(w for _, w in items)
        return round(sum(x * w for x, w in items) / wt, 6) if wt > 0 else None

    norm_profiles: dict[str, Any] = {}
    for prof in ("B0_ALEATOIRE", "B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT", "B6_ROLLOUT_X2", "B6_ROLLOUT_X4"):
        all_items = [it for sz in SIZES for it in norm_by_prof_size.get((prof, sz), [])]
        if not all_items:
            continue
        by_sz = {str(sz): _wmean(norm_by_prof_size.get((prof, sz), [])) for sz in SIZES}
        sz_vals = [v for v in by_sz.values() if v is not None]
        norm_profiles[prof] = {
            "global": _wmean(all_items),
            "par_taille": by_sz,
            "amplitude_3j_6j": round(max(sz_vals) - min(sz_vals), 6) if sz_vals else None,
        }

    diff_profiles: dict[str, Any] = {}
    for prof in ("B1_DEBUTANT", "B4_EXPERT", "B4_SANS_APPARIEMENT", "B6_ROLLOUT", "B6_ROLLOUT_X4"):
        all_d = [v for sz in SIZES for v in diff_by_prof_size.get((prof, sz), [])]
        if not all_d:
            continue
        by_sz_d = {
            str(sz): round(sum(diff_by_prof_size[(prof, sz)]) / len(diff_by_prof_size[(prof, sz)]), 6)
            for sz in SIZES
            if diff_by_prof_size.get((prof, sz))
        }
        diff_profiles[prof] = {
            "global": round(sum(all_d) / len(all_d), 6),
            "par_taille": by_sz_d,
        }

    pres_t3: dict[str, Any] = {}
    for pid in PRESAGES_9:
        ts = pres_t3_by_p.get(pid, [])
        n_t = len(ts)
        by_sz_p = {}
        for sz in SIZES:
            ts_sz = pres_t3_by_pn.get((pid, sz), [])
            by_sz_p[str(sz)] = (
                round(sum(1 for t in ts_sz if t <= 6) / len(ts_sz), 6) if ts_sz else None
            )
        pres_t3[pid] = {
            "n": n_t,
            "t1_t3": sum(1 for t in ts if t <= 3),
            "t4": sum(1 for t in ts if t == 4),
            "t5_t6": sum(1 for t in ts if t in (5, 6)),
            "part_t1_t6": round(sum(1 for t in ts if t <= 6) / n_t, 6) if n_t else None,
            "par_taille_t1_t6": by_sz_p,
        }

    return {
        "n_competentes": comp_n,
        "part_inf_15": round(comp_inf_15 / comp_n, 6) if comp_n else 0.0,
        "part_sup_95": round(comp_sup_95 / comp_n, 6) if comp_n else 0.0,
        "part_coeur_t1": round(comp_coeur_t1 / comp_n, 6) if comp_n else 0.0,
        "part_coeur_partie": round(comp_coeur_all / comp_n, 6) if comp_n else 0.0,
        "part_t1_t3": round(comp_t13 / comp_n, 6) if comp_n else 0.0,
        "part_t4": round(comp_t4 / comp_n, 6) if comp_n else 0.0,
        "part_t5_t6": round(comp_t56 / comp_n, 6) if comp_n else 0.0,
        "part_t7": round(comp_t7 / comp_n, 6) if comp_n else 0.0,
        "normal_par_profil": norm_profiles,
        "difficile_par_profil": diff_profiles,
        "presages_temps3": pres_t3,
    }


def _build_rapport_criblage_md(
    criblage: dict[str, Any],
    passe_a_f1: dict[str, Any],
    passe_b_f1: dict[str, Any],
    passe_a_f2: dict[str, Any],
    passe_b_f2: dict[str, Any],
    m2_sum: dict[str, Any],
    f1_sum: dict[str, Any],
    f2_sum: dict[str, Any],
    syn_m2: dict[str, Any],
    syn_f1: dict[str, Any],
    syn_f2: dict[str, Any],
) -> str:
    f1_id = str(criblage["f1"])
    f2_id = str(criblage["f2"])
    par_reg = criblage["par_reglage"]

    lines: list[str] = [
        "# Marche 3 — Criblage matériel `C0..C9`, étalonnage actif des 9 Présages & comparaison `F1` vs `F2`",
        "",
        "- Périmètre d'exploration : mode `EXPLORATION_M2_M3` (`holdout_violations = 0`, `decisions_non_retrouvees = 0` sur tous les tirs).",
        f"- Temps 2 (criblage en 7 tours pleins sans arrêt Présage) : `10` réglages × `1 773` parties sur les `197` tables naturelles = **`{criblage['parties_totales']}` parties**.",
        f"- Finaliste Groupe 1 (plateau `1-1-2-3-4` et horloge `H0` conservés) : **`{f1_id}`** ({REGLAGE_META[f1_id]['pos']}).",
        f"- Finaliste Groupe 2 (levier forêt et/ou horloge activé) : **`{f2_id}`** ({REGLAGE_META[f2_id]['foret']}, {REGLAGE_META[f2_id]['horloge']}, {REGLAGE_META[f2_id]['pos']}).",
        "",
        "## 1. Criblage parallèle en 7 tours pleins des 10 réglages `C0..C9` (`sans_arret_presage=True`)",
        "",
        "### 1.1 Vue d'ensemble par famille de joueurs simulés et critères de sélection (`1 773` parties par réglage)",
        "",
        "| Réglage | Forêt (total) | Horloge | Mise en place | `< 15 %` (comp.) | `> 95 %` (comp.) | Cœur rasé T1 | Cœur rasé 7T | `B1` | `B3` | `B4` | `B6 x1` | `B6 x4` | Amp. `3J–6J` (`B6`) | Écart `B6 x4 − B1` |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cid in CRIBLE_ORDER:
        r = par_reg[cid]
        mp = r["meta_plateau"]
        lr = r["lr_o1"]
        zn = r["zone_normal_b6"]
        es = r["ecarts_strategiques"]
        pp = r["par_profil"]
        lines.append(
            f"| `{cid}` | {mp['foret']} | `{mp['horloge']}` | `{mp['pos']}` "
            f"| {_fmt_pct(lr['part_inf_15'], 2)} | {_fmt_pct(lr['part_sup_95'], 2)} "
            f"| {_fmt_pct(lr['part_parties_coeur_t1_comp'], 2)} | {_fmt_pct(lr['part_parties_coeur_7t_comp'], 1)} "
            f"| {_fmt_pct(pp['B1_DEBUTANT']['ratio_apres_moy'], 1)} "
            f"| {_fmt_pct(pp['B3_ATTENTIF']['ratio_apres_moy'], 1)} "
            f"| {_fmt_pct(pp['B4_EXPERT']['ratio_apres_moy'], 1)} "
            f"| {_fmt_pct(zn['ratio_b6'], 1)} "
            f"| {_fmt_pct(pp['B6_ROLLOUT_X4']['ratio_apres_moy'], 1)} "
            f"| {_fmt_pct(zn['amplitude_3j_6j_b6'], 1)} "
            f"| {_fmt_pts(es['b6x4_moins_b1_moy'], 1)} |"
        )

    lines.extend(
        [
            "",
            "### 1.2 Tenue par taille de table (`3J / 4J / 5J / 6J`) séparément par famille (`B3`, `B4`, `B6 x1`)",
            "",
            "| Réglage | Famille | 3J | 4J | 5J | 6J | Global famille | Avant Repousse | Apport Repousse |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for cid in CRIBLE_ORDER:
        pp = par_reg[cid]["par_profil"]
        for prof, lbl in (("B3_ATTENTIF", "B3"), ("B4_EXPERT", "B4"), ("B6_ROLLOUT", "B6 x1")):
            d = pp[prof]
            pt = d["par_taille"]
            lines.append(
                f"| `{cid}` | `{lbl}` "
                f"| {_fmt_pct(pt['3'], 1)} | {_fmt_pct(pt['4'], 1)} | {_fmt_pct(pt['5'], 1)} | {_fmt_pct(pt['6'], 1)} "
                f"| {_fmt_pct(d['ratio_apres_moy'], 1)} | {_fmt_pct(d['ratio_avant_moy'], 1)} | {_fmt_pts(d['repousse_gain_moy'], 1)} |"
            )

    lines.extend(
        [
            "",
            "## 2. Trace déterministe de sélection des deux finalistes `F1` et `F2` (zéro note composite)",
            "",
        ]
    )
    for tag, sel in (("F1", criblage["selection_f1"]), ("F2", criblage["selection_f2"])):
        lines.extend(
            [
                f"### 2.{1 if tag == 'F1' else 2} Sélection de `{tag}` — {sel['groupe']}",
                "",
                f"- Candidats du groupe : {', '.join(f'`{c}`' for c in sel['candidats'])}.",
                f"- **Filtre 1 (`LR-O1` : `< 15 % <= 0,2 %` et `> 95 % <= 2,0 %`)** : {sel['filtre1_mode']} → {', '.join(f'`{c}`' for c in sel['filtre1_retenus'])}.",
                f"- **Filtre 2 (zone Mode Normal `[55,0 % ; 70,0 %]` et amplitude `3J–6J <= 4,5 pts` sur `B6 x1`)** : {sel['filtre2_mode']} → {', '.join(f'`{c}`' for c in sel['filtre2_retenus'])}.",
                f"- **Filtre 3 (écart stratégique `B6 x4 − B1`)** : {sel['filtre3_mode']} → finaliste retenu **`{sel['elu']}`**.",
                "",
            ]
        )

    lines.extend(
        [
            "## 3. Étalonnage actif en boucle fermée des 9 Présages (`S_0` → `S_final` → Temps 3)",
            "",
        ]
    )
    for idx_f, (tag, f_id, pa, pb, fsum) in enumerate(
        (
            ("F1", f1_id, passe_a_f1, passe_b_f1, f1_sum),
            ("F2", f2_id, passe_a_f2, passe_b_f2, f2_sum),
        ),
        start=1,
    ):
        lines.extend(
            [
                f"### 3.{idx_f} Grilles `S_0` et `S_final` pour `{tag}` (`{f_id}`)",
                "",
                "| Présage | Nom | Famille | `S_0` `[3J,4J,5J,6J]` | `S_final` `[3J,4J,5J,6J]` | Passe A T6 (`S_0`) | Passe B `T1–T3` | Passe B `T1–T6` (`S_0`) | Temps 3 `T1–T3` (`S_final`) | Temps 3 `T1–T6` (`S_final`) | 3J | 4J | 5J | 6J |",
                "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for pid in PRESAGES_9:
            cdef = CATALOG_CANDIDAT_30_TILES[pid]
            fam_lbl = "Éveil" if pid in PRESAGES_EVEIL else "Sommeil"
            s0 = pa["s0_grid"][pid]
            sf = pb["s_final_grid"][pid]
            da = pa["details"][pid]
            db = pb["details"][pid]
            dt3 = fsum["presages_temps3"][pid]
            # Taux agrégé sur les 256 parties du Présage en Passe A et Passe B
            n_tot_ab = sum(int(da[str(sz)]["n"]) for sz in SIZES)
            pa_t6 = sum(float(da[str(sz)]["part_t6_pred_s0"]) * int(da[str(sz)]["n"]) for sz in SIZES) / n_tot_ab
            pb_t13 = sum(int(db[str(sz)]["arrets_t1_t3"]) for sz in SIZES)
            pb_t16 = sum(float(db[str(sz)]["part_t1_t6"]) * int(db[str(sz)]["n"]) for sz in SIZES) / n_tot_ab
            t3_sz = dt3["par_taille_t1_t6"]
            lines.append(
                f"| `{pid}` | {cdef.name} | {fam_lbl} | `{s0}` | `{sf}` "
                f"| {_fmt_pct(pa_t6, 1)} | {pb_t13} / {n_tot_ab} | {_fmt_pct(pb_t16, 1)} "
                f"| {dt3['t1_t3']} / {dt3['n']} | {_fmt_pct(dt3['part_t1_t6'], 1)} "
                f"| {_fmt_pct(t3_sz['3'], 1)} | {_fmt_pct(t3_sz['4'], 1)} | {_fmt_pct(t3_sz['5'], 1)} | {_fmt_pct(t3_sz['6'], 1)} |"
            )
        lines.append("")

    # Section 4 : Tableau comparatif direct Marche 2 (C0) vs F1 vs F2 + Sondes Mode Difficile
    ov_f1_diff = sonde_difficile_marche3_overrides(REGLAGES_MARCHE3[f1_id])
    ov_f2_diff = sonde_difficile_marche3_overrides(REGLAGES_MARCHE3[f2_id])

    def _fmt_couple(syn_d: dict[str, Any]) -> str:
        cs = syn_d.get("couple_scenes")
        if not isinstance(cs, dict):
            return str(cs or "—")
        tem = cs.get("temoin") or {}
        con = cs.get("contre_scene") or {}
        rt = (tem.get("ref") or {}).get("circle_key", "?")
        rc = (con.get("ref") or {}).get("circle_key", "?")
        tt = tem.get("tour_fin", "?")
        tc = con.get("tour_fin", "?")
        pt = _fmt_pct(tem.get("ratio"), 1) if isinstance(tem.get("ratio"), (int, float)) else "?"
        pc = _fmt_pct(con.get("ratio"), 1) if isinstance(con.get("ratio"), (int, float)) else "?"
        return f"`{rt}` (T{tt}, {pt}) / `{rc}` (T{tc}, {pc})"

    def _fmt_arbre(syn_d: dict[str, Any]) -> str:
        ab = syn_d.get("diagnostic_arbre_5_tests")
        if isinstance(ab, dict):
            return str(ab.get("diagnostic") or "—")
        return str(ab or "—")

    lines.extend(
        [
            "## 4. Comparaison directe Marche 2 (`C0`) vs Finaliste `F1` vs Finaliste `F2` (Mode Normal & Sonde Mode Difficile)",
            "",
            "### 4.1 Repères globaux sur les `5 432` parties compétentes du Mode Normal (Présages actifs)",
            "",
            "| Indicateur | Marche 2 (`C0`, départ `1–2`) | Finaliste `F1` (`" + f1_id + "`) | Finaliste `F2` (`" + f2_id + "`) |",
            "| --- | ---: | ---: | ---: |",
            f"| Parties compétentes Mode Normal | `{m2_sum['n_competentes']}` | `{f1_sum['n_competentes']}` | `{f2_sum['n_competentes']}` |",
            f"| Arrêts `T1–T3` (`LR-O1`) | {_fmt_pct(m2_sum['part_t1_t3'], 2)} | {_fmt_pct(f1_sum['part_t1_t3'], 2)} | {_fmt_pct(f2_sum['part_t1_t3'], 2)} |",
            f"| Arrêts `T4` | {_fmt_pct(m2_sum['part_t4'], 2)} | {_fmt_pct(f1_sum['part_t4'], 2)} | {_fmt_pct(f2_sum['part_t4'], 2)} |",
            f"| Arrêts `T5–T6` | {_fmt_pct(m2_sum['part_t5_t6'], 1)} | {_fmt_pct(f1_sum['part_t5_t6'], 1)} | {_fmt_pct(f2_sum['part_t5_t6'], 1)} |",
            f"| Parties allant au `Tour 7` | {_fmt_pct(m2_sum['part_t7'], 1)} | {_fmt_pct(f1_sum['part_t7'], 1)} | {_fmt_pct(f2_sum['part_t7'], 1)} |",
            f"| Part `< 15 %` après Repousse | {_fmt_pct(m2_sum['part_inf_15'], 2)} | {_fmt_pct(f1_sum['part_inf_15'], 2)} | {_fmt_pct(f2_sum['part_inf_15'], 2)} |",
            f"| Part `> 95 %` après Repousse | {_fmt_pct(m2_sum['part_sup_95'], 2)} | {_fmt_pct(f1_sum['part_sup_95'], 2)} | {_fmt_pct(f2_sum['part_sup_95'], 2)} |",
            f"| Parties avec Coupe rase d'un Cœur dès `T1` | {_fmt_pct(m2_sum['part_coeur_t1'], 2)} | {_fmt_pct(f1_sum['part_coeur_t1'], 2)} | {_fmt_pct(f2_sum['part_coeur_t1'], 2)} |",
            f"| Parties avec Coupe rase d'un Cœur (toute la partie) | {_fmt_pct(m2_sum['part_coeur_partie'], 1)} | {_fmt_pct(f1_sum['part_coeur_partie'], 1)} | {_fmt_pct(f2_sum['part_coeur_partie'], 1)} |",
            f"| Couple de scènes (Lecteur 3 : témoin / contre-scène) | {_fmt_couple(syn_m2)} | {_fmt_couple(syn_f1)} | {_fmt_couple(syn_f2)} |",
            f"| Arbre en 5 tests (Lecteur 2) | {_fmt_arbre(syn_m2)} | {_fmt_arbre(syn_f1)} | {_fmt_arbre(syn_f2)} |",
            "",
            "### 4.2 Ratios d'Arbres sauvés par profil et par taille (`3J / 4J / 5J / 6J`) — Mode Normal vs Sonde Mode Difficile",
            "",
            f"- Sonde Mode Difficile `F1` (`985` parties, même forêt, même horloge et même grille `S_final(F1)`) : machines `({ov_f1_diff['parcelle_init_bulldozer']}, {ov_f1_diff['parcelle_init_abatteuse']})`, Piège `{ov_f1_diff['parcelle_init_piege_reptiles']}`, Insectes `{ov_f1_diff['parcelles_init_insectes']}`.",
            f"- Sonde Mode Difficile `F2` (`985` parties, même forêt, même horloge et même grille `S_final(F2)`) : machines `({ov_f2_diff['parcelle_init_bulldozer']}, {ov_f2_diff['parcelle_init_abatteuse']})`, Piège `{ov_f2_diff['parcelle_init_piege_reptiles']}`, Insectes `{ov_f2_diff['parcelles_init_insectes']}`.",
            "",
            "| Campagne | Mode | Profil | 3J | 4J | 5J | 6J | Global profil |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for camp_lbl, csum in (
        ("Marche 2 (`C0`)", m2_sum),
        (f"Finaliste `F1` (`{f1_id}`)", f1_sum),
        (f"Finaliste `F2` (`{f2_id}`)", f2_sum),
    ):
        for prof in ("B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT", "B6_ROLLOUT_X4"):
            d = csum["normal_par_profil"].get(prof)
            if not d:
                continue
            pt = d["par_taille"]
            lines.append(
                f"| {camp_lbl} | Normal | `{prof}` "
                f"| {_fmt_pct(pt['3'], 1)} | {_fmt_pct(pt['4'], 1)} | {_fmt_pct(pt['5'], 1)} | {_fmt_pct(pt['6'], 1)} "
                f"| {_fmt_pct(d['global'], 1)} |"
            )
        for prof in ("B1_DEBUTANT", "B4_EXPERT", "B6_ROLLOUT", "B6_ROLLOUT_X4"):
            dd = csum["difficile_par_profil"].get(prof)
            if not dd:
                continue
            ptd = dd["par_taille"]
            lines.append(
                f"| {camp_lbl} | Difficile | `{prof}` "
                f"| {_fmt_pct(ptd.get('3'), 1)} | {_fmt_pct(ptd.get('4'), 1)} | {_fmt_pct(ptd.get('5'), 1)} | {_fmt_pct(ptd.get('6'), 1)} "
                f"| {_fmt_pct(dd['global'], 1)} |"
            )

    md = "\n".join(lines) + "\n"
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte="RAPPORT_MARCHE3_CRIBLAGE.md")
    return md


def cmd_rapport(args: argparse.Namespace) -> int:
    criblage = json.loads(args.criblage_json.read_text(encoding="utf-8"))
    passe_a_f1 = json.loads(args.passe_a_f1.read_text(encoding="utf-8"))
    passe_b_f1 = json.loads(args.passe_b_f1.read_text(encoding="utf-8"))
    passe_a_f2 = json.loads(args.passe_a_f2.read_text(encoding="utf-8"))
    passe_b_f2 = json.loads(args.passe_b_f2.read_text(encoding="utf-8"))

    syn_m2 = json.loads(args.syn_m2.read_text(encoding="utf-8"))
    syn_f1 = json.loads(args.syn_f1.read_text(encoding="utf-8"))
    syn_f2 = json.loads(args.syn_f2.read_text(encoding="utf-8"))

    m2_sum = _collect_campagne_summary(args.m2_art_dir)
    f1_sum = _collect_campagne_summary(args.f1_art_dir)
    f2_sum = _collect_campagne_summary(args.f2_art_dir)

    md = _build_rapport_criblage_md(
        criblage,
        passe_a_f1,
        passe_b_f1,
        passe_a_f2,
        passe_b_f2,
        m2_sum,
        f1_sum,
        f2_sum,
        syn_m2,
        syn_f1,
        syn_f2,
    )
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(md, encoding="utf-8", newline="\n")

    synthese_m3 = {
        "schema": "marche3-synthese-globale-v1",
        "holdout_mode": "EXPLORATION_M2_M3",
        "holdout_violations_total": (
            int(criblage["holdout_violations"])
            + int(passe_a_f1["holdout_violations"])
            + int(passe_b_f1["holdout_violations"])
            + int(passe_a_f2["holdout_violations"])
            + int(passe_b_f2["holdout_violations"])
            + int(syn_f1["holdout_violations"])
            + int(syn_f2["holdout_violations"])
        ),
        "decisions_non_retrouvees_total": (
            int(criblage["decisions_non_retrouvees_total"])
            + int(passe_a_f1["dnr"])
            + int(passe_b_f1["dnr"])
            + int(passe_a_f2["dnr"])
            + int(passe_b_f2["dnr"])
            + int(syn_f1["decisions_non_retrouvees_total"])
            + int(syn_f2["decisions_non_retrouvees_total"])
        ),
        "criblage": criblage,
        "etalonnage_presages": {
            "F1": {
                "reglage": criblage["f1"],
                "s0_grid": passe_a_f1["s0_grid"],
                "s_final_grid": passe_b_f1["s_final_grid"],
                "passe_a": passe_a_f1["details"],
                "passe_b": passe_b_f1["details"],
                "temps_3": f1_sum["presages_temps3"],
            },
            "F2": {
                "reglage": criblage["f2"],
                "s0_grid": passe_a_f2["s0_grid"],
                "s_final_grid": passe_b_f2["s_final_grid"],
                "passe_a": passe_a_f2["details"],
                "passe_b": passe_b_f2["details"],
                "temps_3": f2_sum["presages_temps3"],
            },
        },
        "comparaison_campagnes": {
            "marche2_c0": {"synthese_lecteurs": syn_m2, "indicateurs": m2_sum},
            "finaliste_f1": {"reglage": criblage["f1"], "synthese_lecteurs": syn_f1, "indicateurs": f1_sum},
            "finaliste_f2": {"reglage": criblage["f2"], "synthese_lecteurs": syn_f2, "indicateurs": f2_sum},
        },
    }
    verifier_sans_nan(synthese_m3)
    args.out_synthese.parent.mkdir(parents=True, exist_ok=True)
    args.out_synthese.write_text(
        json.dumps(synthese_m3, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"[rapport] {args.out_md} ({len(md.splitlines())} lignes) et {args.out_synthese} générés.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Outil d'analyse et d'étalonnage Marche 3.")
    subs = p.add_subparsers(dest="cmd", required=True)

    p_cr = subs.add_parser("criblage")
    p_cr.add_argument("--crible-dir", type=Path, default=ROOT / ".tmp_runs" / "marche3_crible")
    p_cr.add_argument("--out-json", type=Path, default=ROOT / "data" / "marche3" / "criblage_c0_c9.json")

    p_pa = subs.add_parser("passe-a")
    p_pa.add_argument("--art-dir", type=Path, required=True)
    p_pa.add_argument("--out-json", type=Path, required=True)

    p_pb = subs.add_parser("passe-b")
    p_pb.add_argument("--passe-a-json", type=Path, required=True)
    p_pb.add_argument("--art-dir", type=Path, required=True)
    p_pb.add_argument("--out-json", type=Path, required=True)

    p_rp = subs.add_parser("rapport")
    p_rp.add_argument("--criblage-json", type=Path, default=ROOT / "data" / "marche3" / "criblage_c0_c9.json")
    p_rp.add_argument("--passe-a-f1", type=Path, default=ROOT / "data" / "marche3" / "passe_a_f1.json")
    p_rp.add_argument("--passe-b-f1", type=Path, default=ROOT / "data" / "marche3" / "passe_b_f1.json")
    p_rp.add_argument("--passe-a-f2", type=Path, default=ROOT / "data" / "marche3" / "passe_a_f2.json")
    p_rp.add_argument("--passe-b-f2", type=Path, default=ROOT / "data" / "marche3" / "passe_b_f2.json")
    p_rp.add_argument("--syn-m2", type=Path, default=ROOT / "data" / "marche2" / "synthese_marche2.json")
    p_rp.add_argument("--syn-f1", type=Path, default=ROOT / "data" / "marche3" / "f1" / "synthese_f1.json")
    p_rp.add_argument("--syn-f2", type=Path, default=ROOT / "data" / "marche3" / "f2" / "synthese_f2.json")
    p_rp.add_argument("--m2-art-dir", type=Path, default=ROOT / ".tmp_runs" / "marche2_artifacts")
    p_rp.add_argument("--f1-art-dir", type=Path, default=ROOT / ".tmp_runs" / "marche3_f1_artifacts")
    p_rp.add_argument("--f2-art-dir", type=Path, default=ROOT / ".tmp_runs" / "marche3_f2_artifacts")
    p_rp.add_argument("--out-md", type=Path, default=ROOT / "docs" / "RAPPORT_MARCHE3_CRIBLAGE.md")
    p_rp.add_argument("--out-synthese", type=Path, default=ROOT / "data" / "marche3" / "synthese_marche3.json")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "criblage":
        return cmd_criblage(args)
    if args.cmd == "passe-a":
        return cmd_passe_a(args)
    if args.cmd == "passe-b":
        return cmd_passe_b(args)
    if args.cmd == "rapport":
        return cmd_rapport(args)
    raise ValueError(f"Sous-commande inconnue : {args.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
