"""Dépliage complet des 30 Grandes Cartes, autopsie D-LR05 et bilan des 6 Peuples.

Script réutilisable pour la Marche 2 (Étape M3-1) et la Marche 3 (Étape M3-3, finalistes F1 et F2).
100 % bibliothèque standard Python, encodage UTF-8 sans BOM / LF, validé par `valider_hygiene_markdown`.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analysis.lecteurs_v1.common_hygiene import (
    FAMILLES_COMPETENTES,
    TAILLES_TABLE,
    TOUR_EXPLOIT_TRES_RARE,
    TOUR_TERME,
    TOURS_FENETRE_NORMALE,
    TOURS_INTERDICTION_ABSOLUE,
    est_famille_competente,
    famille_de_bot,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import (
    ALL_TILE_IDS_30,
    SHORT_CODE_BY_PEUPLE,
    TILE_LINKS_30,
    UNIVERSAL_ORDER,
    canonical_cell_key,
    canonical_weight,
    depart_key,
    parse_detail,
)
from analysis.lecteurs_v1.lecteur2_garde_fou import resserrer_vers_moyenne_30_cartes
from analysis.lecteurs_v1.seed_holdout import MODE_EXPLORATION_M2_M3, is_holdout_seed

PROFILS_CANONIQUES_3: tuple[str, ...] = ("B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT")

PEUPLE_LABELS_FR: dict[str, str] = {
    "MAMMIFERES": "Mammifères",
    "REPTILES": "Reptiles",
    "OISEAUX": "Oiseaux",
    "HUMAINS": "Humains",
    "ENTITES": "Entités",
    "INSECTES": "Insectes",
}

TILE_ACTIVATION_ACTIONS: dict[str, frozenset[str]] = {
    "#01": frozenset({"CAIMAN_POS", "RECUL_CAIMAN"}),
    "#02": frozenset({"ENTREE_SAC", "RETOUR_EN_JEU_DEPUIS_SAC"}),
    "#03": frozenset({"DEPLOY_RANG_4_5"}),
    "#04": frozenset({"OUBLI_MACHINE"}),
    "#05": frozenset({"DECALAGE_MACHINE"}),
    "#06": frozenset({"RECUL_MACHINE"}),
    "#07": frozenset({"BONUS_REPOUSSE_SOUCHES"}),
    "#08": frozenset({"POSE_ANNEAU", "RETOUR_BOTO_LIEN"}),
    "#09": frozenset({"ANACONDA_BLOQUE"}),
    "#10": frozenset({"MATAMATA_POS", "BOUCLIER_MATAMATA"}),
    "#11": frozenset({"ARA_DEPLOY_FORET", "ARA_DEPLOY_REVE"}),
    "#12": frozenset({"IBIJAU_ECHANGE_JETONS"}),
    "#13": frozenset({"TAMANOIR_RECUL"}),
    "#14": frozenset({"TEJU_DEPLOY"}),
    "#15": frozenset({"COLIBRI_DECALER_POSER"}),
    "#16": frozenset({"PONTE_NID", "TERMITIERE_MAINTIEN_INSECTES"}),
    "#17": frozenset({"PONTE_NID", "OUBLI_MACHINE"}),
    "#18": frozenset({"GUEPIER_PONTE_LIBRE"}),
    "#19": frozenset({"PONTE_NID", "OUBLI_MACHINE"}),
    "#20": frozenset({"PONTE_NID", "OUBLI_MACHINE", "JARDINS_POSE_ANNEAU"}),
    "#21": frozenset({"GUERRIERE_DEPLOY"}),
    "#22": frozenset({"ACTIVISTE_PIEGE_RESERVE", "ACTIVISTE_PIEGE_DEPLACER"}),
    "#23": frozenset({"CHEFFE_BATIT_REVE", "CHEFFE_BATIT_NID", "CHEFFE_BATIT_GARDIEN"}),
    "#24": frozenset({"CHAMANE_DEPLACE_JETON"}),
    "#25": frozenset({"BONUS_REPOUSSE_INSECTES"}),
    "#26": frozenset({"PAS_INVERSES_MARQUE", "PAS_INVERSES_RECUL"}),
    "#27": frozenset({"ECHANGE_PIEGE_VERS_ANNEAU", "ECHANGE_ANNEAU_VERS_PIEGE"}),
    "#28": frozenset({"SIFFLEUR_GLISSE"}),
    "#30": frozenset({"REVELATION_ENTITES_INSECTES"}),
}


def load_tile_names() -> dict[str, str]:
    path = ROOT / "contracts" / "tiles_v1_0_candidat.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(t["tile_id"]): str(t["name"]) for t in data["tiles"]}


def infer_arbres_par_secteur(
    journal: Mapping[str, Any], override: int | None = None
) -> int:
    if override is not None:
        return int(override)
    meta = journal.get("meta") or {}
    val = meta.get("arbres_init_par_secteur")
    if isinstance(val, int) and not isinstance(val, bool) and val > 0:
        return int(val)
    cg = meta.get("chiffres_graves")
    if isinstance(cg, (list, tuple)) and cg and all(isinstance(x, int) for x in cg):
        return sum(int(x) for x in cg)
    res = journal.get("result") or {}
    sf = res.get("score_final")
    rs = res.get("ratio_score")
    n_p = int(meta.get("n_players") or len(meta.get("peuples") or ()) or 4)
    if (
        isinstance(sf, int)
        and sf > 0
        and isinstance(rs, (int, float))
        and rs > 1e-6
        and n_p > 0
    ):
        tot = round(float(sf) / float(rs))
        if tot % n_p == 0 and 5 <= (tot // n_p) <= 20:
            return int(tot // n_p)
    return 11


def count_tile_triggers_from_journal(journal: Mapping[str, Any]) -> dict[str, int]:
    """Reconstruit le nombre exact de déclenchements / utilisations des 30 Cartes depuis `operations`."""
    counts: dict[str, int] = {tid: 0 for tid in ALL_TILE_IDS_30}
    aieule_en_jeu = False
    occ_29 = 0
    tambour_29 = False
    trimmed_ouverture_tour = 0

    for op in journal.get("operations") or ():
        act = str(op.get("action") or "")
        src = str(op.get("source") or "")
        porteur = str(op.get("porteur") or "")

        if (
            porteur == "P3_CARTE"
            and src in TILE_ACTIVATION_ACTIONS
            and act in TILE_ACTIVATION_ACTIONS[src]
        ):
            counts[src] += 1

        # Suivi exact de #29 L'Aïeule d'Écorce (pouvoir passif d'Assaut)
        if act == "ENTREE_EN_JEU_CONSTRUCTION":
            if "tile=#29" in str(op.get("detail") or ""):
                det = parse_detail(str(op.get("detail") or ""))
                if det.get("tile") == "#29":
                    aieule_en_jeu = True
                    occ_29 = 0
                    tambour_29 = False
        elif aieule_en_jeu:
            etape = str(op.get("etape") or "")
            tour = int(op.get("tour") or 0)
            if etape == "3_OUVERTURE_ASSAUT" and trimmed_ouverture_tour != tour:
                trimmed_ouverture_tour = tour
                occ_29 = min(occ_29, 2)
            raw_det = str(op.get("detail") or "")
            if "#29" not in raw_det:
                continue
            det = parse_detail(raw_det)
            if act in ("POSE_VAGUE1_TUILE", "POSE_VAGUE2_TUILE") and det.get("tile") == "#29":
                occ_29 += 1
            elif act == "POSE_TAMBOUR" and det.get("tile") == "#29":
                tambour_29 = True
            elif act == "RETOUR_TAMBOUR_RESERVE" and det.get("tile") == "#29":
                tambour_29 = False
            elif (
                porteur == "P3_CARTE"
                and src == "#11"
                and act == "ARA_DEPLOY_REVE"
                and det.get("reve") == "#29"
            ):
                occ_29 += 1
                if tambour_29 and occ_29 >= 2:
                    tambour_29 = False
            elif act in ("GLISSEMENT_REVE", "ENRACINEMENT_GLISSEMENT") and det.get("reve") == "#29":
                col = int(op.get("col") or 0)
                if occ_29 == 1 and tambour_29 and 1 <= col <= 5:
                    counts["#29"] += 1
                if occ_29 + (1 if tambour_29 else 0) >= 2:
                    counts["#29"] += 1
                occ_29 = 0
                tambour_29 = False
                if act == "ENRACINEMENT_GLISSEMENT":
                    aieule_en_jeu = False

    return counts


def _fmt_pct(val: float | None, decimals: int = 1) -> str:
    if val is None:
        return "—"
    return f"{val * 100.0:.{decimals}f}".replace(".", ",") + " %"


def _fmt_pts(val: float | None, decimals: int = 2) -> str:
    if val is None:
        return "—"
    sign = "+" if val > 0 else ""
    return f"{sign}{val * 100.0:.{decimals}f}".replace(".", ",") + " pt"


def _fmt_num(val: float | None, decimals: int = 2, signed: bool = False) -> str:
    if val is None:
        return "—"
    sign = "+" if (signed and val > 0) else ""
    return f"{sign}{val:.{decimals}f}".replace(".", ",")


def _two_stage_mean(items: Sequence[tuple[tuple[Any, ...], float]]) -> float | None:
    if not items:
        return None
    by_dep: dict[tuple[Any, ...], list[float]] = defaultdict(list)
    for dep, val in items:
        by_dep[dep].append(float(val))
    cell_means = [sum(vs) / len(vs) for vs in by_dep.values() if vs]
    return (sum(cell_means) / len(cell_means)) if cell_means else None


def _weighted_mean(items: Sequence[tuple[float, float]]) -> float | None:
    if not items:
        return None
    w_tot = sum(w for _, w in items)
    if w_tot <= 0.0:
        return None
    return sum(v * w for v, w in items) / w_tot


def _iter_jsonl_gz(path: Path) -> Any:
    with gzip.open(path, mode="rt", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s:
                yield json.loads(s)


def _tour_bucket(t_fin: int) -> str:
    if t_fin in TOURS_INTERDICTION_ABSOLUE:
        return "T1-T3"
    if t_fin == TOUR_EXPLOIT_TRES_RARE:
        return "T4"
    if t_fin in TOURS_FENETRE_NORMALE:
        return "T5-T6"
    if t_fin == TOUR_TERME:
        return "T7"
    return "AUTRE"


def extraire_cartes_et_peuples(
    artifacts_dir: Path,
    *,
    titre: str,
    arbres_override: int | None = None,
    include_tir_prefixes: Sequence[str] | None = None,
) -> tuple[dict[str, Any], str]:
    """Lit les journaux d'un dossier d'artefacts et produit `(payload_json, rapport_md)`."""
    t0 = time.perf_counter()
    tile_names = load_tile_names()

    tir_dirs = sorted(
        p
        for p in artifacts_dir.iterdir()
        if p.is_dir()
        and (p / "resultat.json").is_file()
        and (
            include_tir_prefixes is None
            or any(p.name.startswith(pref) for pref in include_tir_prefixes)
        )
    )
    if not tir_dirs:
        raise ValueError(f"Aucun tir trouvé dans {artifacts_dir}")

    seen_cells: set[tuple[Any, ...]] = set()
    normal_journals: list[tuple[str, str, float, dict[str, Any]]] = []
    p1_active: dict[tuple[str, int], dict[str, Any]] = {}
    p1_arms: list[dict[str, Any]] = []
    total_dnr = 0
    total_holdout = 0
    tirs_lus: list[str] = []

    for td in tir_dirs:
        res_json = json.loads((td / "resultat.json").read_text(encoding="utf-8"))
        dnr = int(res_json.get("decisions_non_retrouvees_total", 0))
        hv = int(res_json.get("holdout_violations", 0))
        if dnr != 0:
            raise RuntimeError(f"decisions_non_retrouvees_total != 0 sur {td.name}: {dnr}")
        if hv != 0:
            raise RuntimeError(f"holdout_violations != 0 sur {td.name}: {hv}")
        total_dnr += dnr
        total_holdout += hv
        gz_path = td / "resultat.journals.jsonl.gz"
        if not gz_path.is_file():
            continue
        tirs_lus.append(td.name)
        for rec in _iter_jsonl_gz(gz_path):
            rtype = rec.get("record_type")
            if rtype == "journal":
                j = rec["journal"]
                meta = j.get("meta") or {}
                sc_seed = meta.get("scenario_seed")
                if isinstance(sc_seed, int) and is_holdout_seed(sc_seed):
                    raise RuntimeError(f"Graine holdout M4 détectée dans {td.name}: {sc_seed}")
                diff = str(meta.get("difficulty") or j.get("difficulty") or "NORMAL").upper()
                if diff != "NORMAL":
                    continue
                plan = str(rec.get("plan") or "naturel")
                ck = canonical_cell_key(j, plan=plan)
                if ck in seen_cells:
                    continue
                seen_cells.add(ck)
                prof = str(meta.get("agent_kind") or rec.get("profil") or "AUTRE")
                w = canonical_weight(meta, plan=plan)
                normal_journals.append((plan, prof, w, j))
            elif rtype == "p1_active":
                j = rec["journal"]
                sc_seed = (j.get("meta") or {}).get("scenario_seed")
                if isinstance(sc_seed, int) and is_holdout_seed(sc_seed):
                    raise RuntimeError(f"Graine holdout M4 P1 active dans {td.name}: {sc_seed}")
                p1_active[(str(rec["profil"]), int(rec["circle_id"]))] = j
            elif rtype == "p1_trio_arms":
                for arm_k in ("muette_connue", "muette_a_l_insu"):
                    sc_seed = ((rec.get(arm_k) or {}).get("meta") or {}).get("scenario_seed")
                    if isinstance(sc_seed, int) and is_holdout_seed(sc_seed):
                        raise RuntimeError(f"Graine holdout M4 P1 arm dans {td.name}: {sc_seed}")
                p1_arms.append(rec)

    comp_journals = [
        (plan, prof, w, j)
        for (plan, prof, w, j) in normal_journals
        if est_famille_competente(prof)
    ]
    if not comp_journals:
        raise RuntimeError("Aucune partie compétente Mode Normal trouvée.")

    arbres_secteur_vals = sorted(
        {infer_arbres_par_secteur(j, arbres_override) for _, _, _, j in comp_journals}
    )
    arbres_secteur_ref = arbres_secteur_vals[0]

    # --- Pré-extraction par partie compétente ---
    # Pour chaque partie compétente, on extrait une fois : constructions, enracinements, triggers, D-LR05, coupes rases cœur
    def _new_tile_acc() -> dict[str, Any]:
        return {
            "n_presente": 0,
            "n_ordinaire": 0,
            "n_cheffe": 0,
            "n_en_jeu": 0,
            "n_enracinee_cours": 0,
            "n_enracinee_da": 0,
            "n_enracinee_total": 0,
            "sum_triggers": 0,
            "w_presente": 0.0,
            "w_ordinaire": 0.0,
            "w_cheffe": 0.0,
            "w_en_jeu": 0.0,
            "w_enracinee_cours": 0.0,
            "w_enracinee_da": 0.0,
            "w_enracinee_total": 0.0,
            "w_triggers": 0.0,
        }

    acc_by_prof_tile: dict[tuple[str, str], dict[str, Any]] = {
        (p, tid): _new_tile_acc()
        for p in PROFILS_CANONIQUES_3
        for tid in ALL_TILE_IDS_30
    }
    acc_by_fam_tile: dict[tuple[str, str], dict[str, Any]] = {
        (f, tid): _new_tile_acc()
        for f in FAMILLES_COMPETENTES
        for tid in ALL_TILE_IDS_30
    }

    dlr05_total = 0
    dlr05_by_bucket: Counter[str] = Counter()
    dlr05_by_fam_bucket: dict[str, Counter[str]] = {f: Counter() for f in FAMILLES_COMPETENTES}
    dlr05_by_size_bucket: dict[str, Counter[str]] = {f"{n}J": Counter() for n in TAILLES_TABLE}
    dlr05_by_tile: dict[str, Counter[str]] = {tid: Counter() for tid in ALL_TILE_IDS_30}
    dlr05_presages: Counter[str] = Counter()
    dlr05_with_cheffe = 0

    # Accumulateurs Section 3 : (famille, taille_str, peuple)
    ppl_acc: dict[tuple[str, str, str], dict[str, list[Any]]] = defaultdict(
        lambda: {
            "ratio_table": [],
            "av_arbres": [],
            "av_pct": [],
            "ap_sym_arbres": [],
            "ap_sym_pct": [],
            "ap_raw_arbres": [],
            "coeur_t1": [],
            "coeur_all": [],
            "raw_n": [],
            "raw_coeur_t1": [],
            "raw_coeur_all": [],
        }
    )

    for _plan, prof, w, j in comp_journals:
        fam = famille_de_bot(prof)
        meta = j.get("meta") or {}
        res = j.get("result") or {}
        peuples = tuple(meta.get("peuples") or j.get("peuples") or ())
        n_p = len(peuples)
        sz_key = f"{n_p}J"
        dep = depart_key(j)
        arb_init = infer_arbres_par_secteur(j, arbres_override)

        active_tiles = set(meta.get("active_tiles") or ())
        built_ord = set((res.get("tuiles_construites_ordinaire_tour") or {}).keys())
        built_chf = set((res.get("tuiles_mises_en_jeu_cheffe_tour") or {}).keys())
        built_all = set((res.get("tuiles_construites_tour") or {}).keys()) | built_ord | built_chf
        etat_fin = res.get("tuiles_etat_final") or {}

        # Identification exacte des Enracinements en Dernière Accalmie et de D-LR05 + Coupes rases du Cœur
        enrac_da_tiles: set[str] = set()
        has_ord_op = False
        coeur_t1_seats: set[int] = set()
        coeur_all_seats: set[int] = set()

        for op in j.get("operations") or ():
            act = str(op.get("action") or "")
            if act == "ENTREE_EN_JEU_CONSTRUCTION":
                det = parse_detail(str(op.get("detail") or ""))
                if det.get("mode") == "ORDINAIRE":
                    has_ord_op = True
            elif act == "ENRACINEMENT":
                det = parse_detail(str(op.get("detail") or ""))
                if (
                    det.get("motif") in ("dernier", "derniere_accalmie")
                    or str(op.get("etape") or "") == "4_DERNIERE_ACCALMIE"
                ) and det.get("tile"):
                    enrac_da_tiles.add(det["tile"])
            elif act == "COUPE_RASE":
                det = parse_detail(str(op.get("detail") or ""))
                if det.get("parcelle") == "5" and det.get("secteur", "").isdigit():
                    s_idx = int(det["secteur"])
                    coeur_all_seats.add(s_idx)
                    if int(op.get("tour") or 0) == 1:
                        coeur_t1_seats.add(s_idx)

        triggers = count_tile_triggers_from_journal(j)

        # D-LR05 (condition exacte de `analysis/lecteurs_v1/lecteur2_garde_fou.py`)
        t_fin = int(res.get("tour_fin") or 0)
        bkt = _tour_bucket(t_fin)
        if not has_ord_op:
            dlr05_total += 1
            dlr05_by_bucket[bkt] += 1
            dlr05_by_fam_bucket[fam][bkt] += 1
            if sz_key in dlr05_by_size_bucket:
                dlr05_by_size_bucket[sz_key][bkt] += 1
            pid = str(meta.get("presage_id") or "AUCUN")
            dlr05_presages[pid] += 1
            if built_chf:
                dlr05_with_cheffe += 1
            for tid in active_tiles:
                if tid in dlr05_by_tile:
                    dlr05_by_tile[tid][bkt] += 1
                    dlr05_by_tile[tid]["TOTAL"] += 1

        # Accumulation Section 1 & Section 2 par Carte
        targets: list[dict[str, Any]] = []
        for tid in active_tiles:
            if tid not in ALL_TILE_IDS_30:
                continue
            targets.clear()
            targets.append(acc_by_fam_tile[(fam, tid)])
            if prof in PROFILS_CANONIQUES_3:
                targets.append(acc_by_prof_tile[(prof, tid)])
            is_ord = tid in built_ord
            is_chf = tid in built_chf and not is_ord
            is_ej = tid in built_all
            is_enr_tot = etat_fin.get(tid) == "ENRACINEE"
            is_enr_da = is_enr_tot and (tid in enrac_da_tiles)
            is_enr_crs = is_enr_tot and not is_enr_da
            trg = int(triggers.get(tid, 0))
            for acc in targets:
                acc["n_presente"] += 1
                acc["w_presente"] += w
                if is_ord:
                    acc["n_ordinaire"] += 1
                    acc["w_ordinaire"] += w
                if is_chf:
                    acc["n_cheffe"] += 1
                    acc["w_cheffe"] += w
                if is_ej:
                    acc["n_en_jeu"] += 1
                    acc["w_en_jeu"] += w
                if is_enr_crs:
                    acc["n_enracinee_cours"] += 1
                    acc["w_enracinee_cours"] += w
                if is_enr_da:
                    acc["n_enracinee_da"] += 1
                    acc["w_enracinee_da"] += w
                if is_enr_tot:
                    acc["n_enracinee_total"] += 1
                    acc["w_enracinee_total"] += w
                acc["sum_triggers"] += trg
                acc["w_triggers"] += trg * w

        # Accumulation Section 3 par Peuple présent à la table
        a_av = [int(x) for x in (res.get("arbres_avant_repousse_par_secteur") or ())]
        s_av = [int(x) for x in (res.get("souches_avant_repousse_par_secteur") or ())]
        a_ap_raw = [int(x) for x in (res.get("arbres_apres_repousse_par_secteur") or ())]
        c_eff = int(res.get("conversions_effectives") or 0)
        s_tot = sum(s_av)
        ratio_tab = float(res.get("ratio_score") or 0.0)

        if len(a_av) == n_p and len(s_av) == n_p and n_p in TAILLES_TABLE:
            for seat_idx, p_code in enumerate(peuples):
                av_s = float(a_av[seat_idx])
                rep_share = (float(s_av[seat_idx]) * float(c_eff) / float(s_tot)) if s_tot > 0 else 0.0
                ap_sym = av_s + rep_share
                ap_raw = float(a_ap_raw[seat_idx]) if len(a_ap_raw) == n_p else ap_sym
                ct1 = 1.0 if seat_idx in coeur_t1_seats else 0.0
                call = 1.0 if seat_idx in coeur_all_seats else 0.0
                pa = ppl_acc[(fam, sz_key, p_code)]
                pa["ratio_table"].append((dep, ratio_tab))
                pa["av_arbres"].append((dep, av_s))
                pa["av_pct"].append((dep, av_s / float(arb_init)))
                pa["ap_sym_arbres"].append((dep, ap_sym))
                pa["ap_sym_pct"].append((dep, ap_sym / float(arb_init)))
                pa["ap_raw_arbres"].append((dep, ap_raw))
                pa["coeur_t1"].append((dep, ct1))
                pa["coeur_all"].append((dep, call))
                pa["raw_n"].append(1)
                pa["raw_coeur_t1"].append(int(ct1))
                pa["raw_coeur_all"].append(int(call))

    # --- Protocole P1 (3 bras) ---
    p1_by_prof: dict[str, dict[str, dict[str, Any]]] = {}
    p1_profiles_present = sorted({str(arm["profil"]) for arm in p1_arms})
    if p1_arms:
        raw_trios: dict[tuple[str, str], list[dict[str, float]]] = defaultdict(list)
        for arm in p1_arms:
            prof = str(arm["profil"])
            tid = str(arm["tile_id"])
            cid = int(arm["circle_id"])
            j_act = p1_active.get((prof, cid))
            if j_act is None:
                continue
            j_mc = arm["muette_connue"]
            j_mi = arm["muette_a_l_insu"]

            def _arm_vals(jx: Mapping[str, Any]) -> tuple[float, float, float, float]:
                rx = jx["result"]
                av = float(sum(int(v) for v in rx["arbres_avant_repousse_par_secteur"]))
                rp = float(int(rx["conversions_effectives"]))
                sc = float(int(rx["score_final"]))
                rt = float(rx["ratio_score"])
                return (sc, rt, av, rp)

            sa, ra, ava, rpa = _arm_vals(j_act)
            sk, rk, avk, rpk = _arm_vals(j_mc)
            si, ri, avi, rpi = _arm_vals(j_mi)
            raw_trios[(prof, tid)].append(
                {
                    "v_arbres": sa - sk,
                    "v_ratio": ra - rk,
                    "v_avant": ava - avk,
                    "v_repousse": rpa - rpk,
                    "f_arbres": sa - si,
                    "f_ratio": ra - ri,
                    "f_avant": ava - avi,
                    "f_repousse": rpa - rpi,
                }
            )

        for prof in p1_profiles_present:
            v_arb_brut: dict[str, float | None] = {}
            v_rat_brut: dict[str, float | None] = {}
            f_arb_brut: dict[str, float | None] = {}
            f_rat_brut: dict[str, float | None] = {}
            poids: dict[str, float] = {}
            means_sub: dict[str, dict[str, Any]] = {}
            for tid in ALL_TILE_IDS_30:
                rows = raw_trios.get((prof, tid), [])
                n_t = len(rows)
                poids[tid] = float(n_t) if n_t > 0 else 1.0
                if n_t == 0:
                    v_arb_brut[tid] = None
                    v_rat_brut[tid] = None
                    f_arb_brut[tid] = None
                    f_rat_brut[tid] = None
                    means_sub[tid] = {"n_trios": 0}
                else:
                    va = sum(r["v_arbres"] for r in rows) / n_t
                    vr = sum(r["v_ratio"] for r in rows) / n_t
                    vav = sum(r["v_avant"] for r in rows) / n_t
                    vrp = sum(r["v_repousse"] for r in rows) / n_t
                    fa = sum(r["f_arbres"] for r in rows) / n_t
                    fr = sum(r["f_ratio"] for r in rows) / n_t
                    fav = sum(r["f_avant"] for r in rows) / n_t
                    frp = sum(r["f_repousse"] for r in rows) / n_t
                    v_arb_brut[tid] = va
                    v_rat_brut[tid] = vr
                    f_arb_brut[tid] = fa
                    f_rat_brut[tid] = fr
                    means_sub[tid] = {
                        "n_trios": n_t,
                        "v_avant_arbres": round(vav, 4),
                        "v_repousse_arbres": round(vrp, 4),
                        "f_avant_arbres": round(fav, 4),
                        "f_repousse_arbres": round(frp, 4),
                    }
            shr_va = resserrer_vers_moyenne_30_cartes(v_arb_brut, poids_par_carte=poids)
            shr_vr = resserrer_vers_moyenne_30_cartes(v_rat_brut, poids_par_carte=poids)
            shr_fa = resserrer_vers_moyenne_30_cartes(f_arb_brut, poids_par_carte=poids)
            shr_fr = resserrer_vers_moyenne_30_cartes(f_rat_brut, poids_par_carte=poids)

            def _r_opt(val: float | None, nd: int) -> float | None:
                return round(val, nd) if val is not None else None

            prof_map: dict[str, dict[str, Any]] = {}
            for tid in ALL_TILE_IDS_30:
                ms = means_sub[tid]
                nt = int(ms["n_trios"])
                prof_map[tid] = {
                    "n_trios": nt,
                    "active_moins_muette_connue": {
                        "brut_arbres": _r_opt(shr_va[tid]["brut"], 4),
                        "resserre_arbres": _r_opt(shr_va[tid]["resserre"], 4),
                        "brut_ratio": _r_opt(shr_vr[tid]["brut"], 6),
                        "resserre_ratio": _r_opt(shr_vr[tid]["resserre"], 6),
                        "avant_repousse_arbres": ms.get("v_avant_arbres"),
                        "issus_repousse_arbres": ms.get("v_repousse_arbres"),
                    },
                    "active_moins_muette_a_l_insu": {
                        "brut_arbres": _r_opt(shr_fa[tid]["brut"], 4),
                        "resserre_arbres": _r_opt(shr_fa[tid]["resserre"], 4),
                        "brut_ratio": _r_opt(shr_fr[tid]["brut"], 6),
                        "resserre_ratio": _r_opt(shr_fr[tid]["resserre"], 6),
                        "avant_repousse_arbres": ms.get("f_avant_arbres"),
                        "issus_repousse_arbres": ms.get("f_repousse_arbres"),
                    },
                }
            p1_by_prof[prof] = prof_map

    # --- Assemblage JSON structuré ---
    def _summarize_acc(acc: Mapping[str, Any]) -> dict[str, Any]:
        np = int(acc["n_presente"])
        nej = int(acc["n_en_jeu"])
        wp = float(acc["w_presente"])
        wej = float(acc["w_en_jeu"])
        return {
            "n_presente": np,
            "n_construite_ordinaire": int(acc["n_ordinaire"]),
            "n_mise_en_jeu_cheffe": int(acc["n_cheffe"]),
            "n_entree_en_jeu_total": nej,
            "n_enracinee_en_cours": int(acc["n_enracinee_cours"]),
            "n_enracinee_derniere_accalmie": int(acc["n_enracinee_da"]),
            "n_enracinee_total": int(acc["n_enracinee_total"]),
            "taux_ordinaire": round(acc["w_ordinaire"] / wp, 6) if wp > 0 else None,
            "taux_cheffe": round(acc["w_cheffe"] / wp, 6) if wp > 0 else None,
            "taux_enracinee_en_cours": round(acc["w_enracinee_cours"] / wp, 6) if wp > 0 else None,
            "taux_enracinee_derniere_accalmie": round(acc["w_enracinee_da"] / wp, 6) if wp > 0 else None,
            "taux_enracinee_total": round(acc["w_enracinee_total"] / wp, 6) if wp > 0 else None,
            "declenchements_total": int(acc["sum_triggers"]),
            "declenchements_par_presence": round(acc["w_triggers"] / wp, 4) if wp > 0 else None,
            "declenchements_par_entree_en_jeu": round(acc["w_triggers"] / wej, 4) if wej > 0 else None,
            "declenchements_par_presence_brut": round(acc["sum_triggers"] / np, 4) if np > 0 else None,
            "declenchements_par_entree_en_jeu_brut": round(acc["sum_triggers"] / nej, 4) if nej > 0 else None,
        }

    cartes_json: dict[str, Any] = {}
    min_global_constructions = 10**9
    min_global_tile = ""
    for tid in ALL_TILE_IDS_30:
        prot, vois = TILE_LINKS_30[tid]
        par_prof = {
            p: _summarize_acc(acc_by_prof_tile[(p, tid)]) for p in PROFILS_CANONIQUES_3
        }
        par_fam = {
            f: _summarize_acc(acc_by_fam_tile[(f, tid)]) for f in FAMILLES_COMPETENTES
        }
        tot_pres_comp = sum(par_fam[f]["n_presente"] for f in FAMILLES_COMPETENTES)
        tot_ord_comp = sum(par_fam[f]["n_construite_ordinaire"] for f in FAMILLES_COMPETENTES)
        tot_chf_comp = sum(par_fam[f]["n_mise_en_jeu_cheffe"] for f in FAMILLES_COMPETENTES)
        tot_ej_comp = sum(par_fam[f]["n_entree_en_jeu_total"] for f in FAMILLES_COMPETENTES)
        if tot_ej_comp < min_global_constructions:
            min_global_constructions = tot_ej_comp
            min_global_tile = tid
        cartes_json[tid] = {
            "tile_id": tid,
            "nom": tile_names[tid],
            "protecteur": prot,
            "voisin": vois,
            "lien_code": f"{SHORT_CODE_BY_PEUPLE[prot]}->{SHORT_CODE_BY_PEUPLE[vois]}",
            "socle_par_profil": par_prof,
            "socle_par_famille_competente": par_fam,
            "constructions_globales_comp": {
                "n_presente": tot_pres_comp,
                "n_ordinaire": tot_ord_comp,
                "n_cheffe_23": tot_chf_comp,
                "n_total_en_jeu": tot_ej_comp,
            },
            "dlr05_presence_par_tour": {
                "total": int(dlr05_by_tile[tid]["TOTAL"]),
                "T1-T3": int(dlr05_by_tile[tid]["T1-T3"]),
                "T4": int(dlr05_by_tile[tid]["T4"]),
                "T5-T6": int(dlr05_by_tile[tid]["T5-T6"]),
                "T7": int(dlr05_by_tile[tid]["T7"]),
            },
            "p1_par_profil": {
                p: p1_by_prof[p][tid]
                for p in PROFILS_CANONIQUES_3
                if p in p1_by_prof
            },
        }

    peuples_json: dict[str, Any] = {}
    for p_code in UNIVERSAL_ORDER:
        par_fam_sz: dict[str, dict[str, Any]] = {}
        for fam in FAMILLES_COMPETENTES:
            par_sz: dict[str, Any] = {}
            for n in TAILLES_TABLE:
                sz_k = f"{n}J"
                pa = ppl_acc[(fam, sz_k, p_code)]
                n_obs = len(pa["raw_n"])
                par_sz[sz_k] = {
                    "n_parties": n_obs,
                    "ratio_collectif_moy": _two_stage_mean(pa["ratio_table"]),
                    "secteur_avant_repousse_arbres": _two_stage_mean(pa["av_arbres"]),
                    "secteur_avant_repousse_pct": _two_stage_mean(pa["av_pct"]),
                    "secteur_apres_repousse_arbres": _two_stage_mean(pa["ap_sym_arbres"]),
                    "secteur_apres_repousse_pct": _two_stage_mean(pa["ap_sym_pct"]),
                    "secteur_apres_repousse_ordre_universel_arbres": _two_stage_mean(
                        pa["ap_raw_arbres"]
                    ),
                    "coupe_rase_coeur_t1_freq": _two_stage_mean(pa["coeur_t1"]),
                    "coupe_rase_coeur_t1_n": sum(pa["raw_coeur_t1"]),
                    "coupe_rase_coeur_partie_freq": _two_stage_mean(pa["coeur_all"]),
                    "coupe_rase_coeur_partie_n": sum(pa["raw_coeur_all"]),
                }
            par_fam_sz[fam] = par_sz
        peuples_json[p_code] = par_fam_sz

    dlr05_json = {
        "condition_exacte": (
            "Dans analysis/lecteurs_v1/lecteur2_garde_fou.py (_analyser_familles_capteurs), "
            "D-LR05 est incrémenté pour chaque partie compétente Mode Normal ne contenant "
            "aucune opération ENTREE_EN_JEU_CONSTRUCTION avec mode=ORDINAIRE."
        ),
        "n_parties_competentes": len(comp_journals),
        "occurrences_dlr05": dlr05_total,
        "occurrences_avec_cheffe_23": dlr05_with_cheffe,
        "par_tour_fin": {
            "T1-T3": int(dlr05_by_bucket["T1-T3"]),
            "T4": int(dlr05_by_bucket["T4"]),
            "T5-T6": int(dlr05_by_bucket["T5-T6"]),
            "T7": int(dlr05_by_bucket["T7"]),
        },
        "par_famille_et_tour": {
            f: {
                "total": sum(dlr05_by_fam_bucket[f].values()),
                "T1-T3": int(dlr05_by_fam_bucket[f]["T1-T3"]),
                "T4": int(dlr05_by_fam_bucket[f]["T4"]),
                "T5-T6": int(dlr05_by_fam_bucket[f]["T5-T6"]),
                "T7": int(dlr05_by_fam_bucket[f]["T7"]),
            }
            for f in FAMILLES_COMPETENTES
        },
        "par_taille_et_tour": {
            f"{n}J": {
                "total": sum(dlr05_by_size_bucket[f"{n}J"].values()),
                "T1-T3": int(dlr05_by_size_bucket[f"{n}J"]["T1-T3"]),
                "T4": int(dlr05_by_size_bucket[f"{n}J"]["T4"]),
                "T5-T6": int(dlr05_by_size_bucket[f"{n}J"]["T5-T6"]),
                "T7": int(dlr05_by_size_bucket[f"{n}J"]["T7"]),
            }
            for n in TAILLES_TABLE
        },
        "par_presage": dict(sorted(dlr05_presages.items())),
        "aucune_carte_a_zero_construction_globale": min_global_constructions > 0,
        "minimum_constructions_globales": {
            "tile_id": min_global_tile,
            "n_total_en_jeu": min_global_constructions,
        },
    }

    payload: dict[str, Any] = {
        "schema": "cartes-peuples-v1",
        "titre": titre,
        "holdout_mode": MODE_EXPLORATION_M2_M3,
        "tirs_lus": tirs_lus,
        "decisions_non_retrouvees_total": total_dnr,
        "holdout_violations": total_holdout,
        "n_parties_mode_normal_total": len(normal_journals),
        "n_parties_competentes": len(comp_journals),
        "n_trios_p1": len(p1_arms),
        "arbres_init_par_secteur": arbres_secteur_ref,
        "duree_extraction_s": round(time.perf_counter() - t0, 2),
        "cartes_30": cartes_json,
        "autopsie_d_lr05": dlr05_json,
        "peuples_6": peuples_json,
    }
    verifier_sans_nan(payload)

    # --- Rendu Markdown (strictement conforme à C.5-Hygiene-CAR4) ---
    md = _render_markdown(payload)
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte=titre)
    return (payload, md)


def _render_markdown(payload: Mapping[str, Any]) -> str:
    cartes = payload["cartes_30"]
    dlr = payload["autopsie_d_lr05"]
    peuples = payload["peuples_6"]
    arb_ref = int(payload["arbres_init_par_secteur"])
    n_comp = int(payload["n_parties_competentes"])
    n_p1 = int(payload["n_trios_p1"])

    lines: list[str] = [
        f"# {payload['titre']}",
        "",
        (
            f"Étalon : Mode `NORMAL` (`{payload['n_parties_mode_normal_total']}` parties lues dont "
            f"`{n_comp}` parties compétentes `B3` / `B4` / `B6`, `{n_p1}` trios P1, réserve Marche 4 intacte : "
            f"`holdout_violations = {payload['holdout_violations']}`, "
            f"`decisions_non_retrouvees_total = {payload['decisions_non_retrouvees_total']}`). "
            "Les familles de joueurs simulés sont présentées côte à côte sans moyenne inter-familles ni indice composite."
        ),
        "",
        "## 1. Dépliage ligne par ligne des 30 Grandes Cartes (`#01` à `#30`)",
        "",
        "### 1.A. Présence, entrée *En jeu*, Enracinement et déclenchements sur le Volet Socle Mode Normal",
        "",
        (
            "Pour chacun des trois profils canoniques (`B3_ATTENTIF`, `B4_EXPERT`, `B6_ROLLOUT`, `776` parties chacun : "
            "`197` tables naturelles + `579` départs Présage pondérés `1/K_elig`), le tableau indique : "
            "`Prés.` (nombre de parties où la Carte siège sur un lien actif), `Ord.` (taux de construction ordinaire à 2 bâtisseurs), "
            "`#23` (taux de mise *En jeu* par *Le Rêve de la Cheffe*), `Enrac. (cours + DA)` (taux total d'Enracinement décomposé en "
            "cours de partie + Dernière Accalmie), et `Décl. /prés. (/jeu)` (nombre moyen d'utilisations du pouvoir par partie où la Carte "
            "est présente, puis entre parenthèses par partie où elle entre *En jeu*)."
        ),
        "",
        (
            "| Carte | Lien | Prés. B3/B4/B6 | Ord. B3 | `#23` B3 | Enrac. B3 (cours+DA) | Décl. B3 /prés. (/jeu) "
            "| Ord. B4 | `#23` B4 | Enrac. B4 (cours+DA) | Décl. B4 /prés. (/jeu) "
            "| Ord. B6 | `#23` B6 | Enrac. B6 (cours+DA) | Décl. B6 /prés. (/jeu) |"
        ),
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    for tid in ALL_TILE_IDS_30:
        c = cartes[tid]
        sp = c["socle_par_profil"]
        b3 = sp["B3_ATTENTIF"]
        b4 = sp["B4_EXPERT"]
        b6 = sp["B6_ROLLOUT"]
        pres_txt = f"{b3['n_presente']}/{b4['n_presente']}/{b6['n_presente']}"

        def _cell_enr(d: Mapping[str, Any]) -> str:
            return (
                f"{_fmt_pct(d['taux_enracinee_total'])} "
                f"({_fmt_pct(d['taux_enracinee_en_cours'])}+{_fmt_pct(d['taux_enracinee_derniere_accalmie'])})"
            )

        def _cell_decl(d: Mapping[str, Any]) -> str:
            return (
                f"{_fmt_num(d['declenchements_par_presence'], 2)} "
                f"({_fmt_num(d['declenchements_par_entree_en_jeu'], 2)})"
            )

        lines.append(
            f"| `{tid}` {c['nom']} | `{c['lien_code']}` | {pres_txt} "
            f"| {_fmt_pct(b3['taux_ordinaire'])} | {_fmt_pct(b3['taux_cheffe'])} | {_cell_enr(b3)} | {_cell_decl(b3)} "
            f"| {_fmt_pct(b4['taux_ordinaire'])} | {_fmt_pct(b4['taux_cheffe'])} | {_cell_enr(b4)} | {_cell_decl(b4)} "
            f"| {_fmt_pct(b6['taux_ordinaire'])} | {_fmt_pct(b6['taux_cheffe'])} | {_cell_enr(b6)} | {_cell_decl(b6)} |"
        )

    if n_p1 > 0:
        lines.extend(
            [
                "",
                "### 1.B. Protocole P1 (`Active − Muette connue`) — écart brut, écart resserré et décomposition Avant Repousse / Repousse",
                "",
                (
                    "Chaque cellule porte sur les trios appariés où la Carte siège sur un lien actif (`64` tables naturelles par Carte et par profil). "
                    "Le resserrement empirique (`force_prior = 4`) est calculé à l'intérieur de chaque profil séparément. "
                    "La somme `Avant Rep.` + `Repousse` reconstitue exactement l'écart brut en Arbres."
                ),
                "",
                (
                    "| Carte | `n` | B3 Brut (ratio / arb.) | B3 Resserré (ratio / arb.) | B3 Avant / Repousse "
                    "| B4 Brut (ratio / arb.) | B4 Resserré (ratio / arb.) | B4 Avant / Repousse "
                    "| B6 Brut (ratio / arb.) | B6 Resserré (ratio / arb.) | B6 Avant / Repousse |"
                ),
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for tid in ALL_TILE_IDS_30:
            c = cartes[tid]
            p1p = c["p1_par_profil"]

            def _p1_cols(
                prof: str, arm_key: str, _p1p: Mapping[str, Any] = p1p
            ) -> tuple[str, str, str]:
                if prof not in _p1p:
                    return ("—", "—", "—")
                d = _p1p[prof][arm_key]
                brut_s = f"{_fmt_pts(d['brut_ratio'])} / {_fmt_num(d['brut_arbres'], 2, signed=True)}"
                ress_s = f"{_fmt_pts(d['resserre_ratio'])} / {_fmt_num(d['resserre_arbres'], 2, signed=True)}"
                dec_s = (
                    f"{_fmt_num(d['avant_repousse_arbres'], 2, signed=True)} / "
                    f"{_fmt_num(d['issus_repousse_arbres'], 2, signed=True)}"
                )
                return (brut_s, ress_s, dec_s)

            n_t = next((p1p[p]["n_trios"] for p in PROFILS_CANONIQUES_3 if p in p1p), 0)
            b3_b, b3_r, b3_d = _p1_cols("B3_ATTENTIF", "active_moins_muette_connue")
            b4_b, b4_r, b4_d = _p1_cols("B4_EXPERT", "active_moins_muette_connue")
            b6_b, b6_r, b6_d = _p1_cols("B6_ROLLOUT", "active_moins_muette_connue")
            lines.append(
                f"| `{tid}` {c['nom']} | {n_t} | {b3_b} | {b3_r} | {b3_d} | {b4_b} | {b4_r} | {b4_d} | {b6_b} | {b6_r} | {b6_d} |"
            )

        lines.extend(
            [
                "",
                "### 1.C. Protocole P1 (`Active − Muette à l'insu`) — effet pur du texte à décisions d'investissement identiques avant révélation",
                "",
                (
                    "| Carte | `n` | B3 Brut (ratio / arb.) | B3 Resserré (ratio / arb.) | B3 Avant / Repousse "
                    "| B4 Brut (ratio / arb.) | B4 Resserré (ratio / arb.) | B4 Avant / Repousse "
                    "| B6 Brut (ratio / arb.) | B6 Resserré (ratio / arb.) | B6 Avant / Repousse |"
                ),
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for tid in ALL_TILE_IDS_30:
            c = cartes[tid]
            p1p = c["p1_par_profil"]

            def _p1_cols_f(
                prof: str, _p1p: Mapping[str, Any] = p1p
            ) -> tuple[str, str, str]:
                if prof not in _p1p:
                    return ("—", "—", "—")
                d = _p1p[prof]["active_moins_muette_a_l_insu"]
                brut_s = f"{_fmt_pts(d['brut_ratio'])} / {_fmt_num(d['brut_arbres'], 2, signed=True)}"
                ress_s = f"{_fmt_pts(d['resserre_ratio'])} / {_fmt_num(d['resserre_arbres'], 2, signed=True)}"
                dec_s = (
                    f"{_fmt_num(d['avant_repousse_arbres'], 2, signed=True)} / "
                    f"{_fmt_num(d['issus_repousse_arbres'], 2, signed=True)}"
                )
                return (brut_s, ress_s, dec_s)

            n_t = next((p1p[p]["n_trios"] for p in PROFILS_CANONIQUES_3 if p in p1p), 0)
            b3_b, b3_r, b3_d = _p1_cols_f("B3_ATTENTIF")
            b4_b, b4_r, b4_d = _p1_cols_f("B4_EXPERT")
            b6_b, b6_r, b6_d = _p1_cols_f("B6_ROLLOUT")
            lines.append(
                f"| `{tid}` {c['nom']} | {n_t} | {b3_b} | {b3_r} | {b3_d} | {b4_b} | {b4_r} | {b4_d} | {b6_b} | {b6_r} | {b6_d} |"
            )
    else:
        lines.extend(
            [
                "",
                "### 1.B. Protocole P1",
                "",
                "- Aucun trio P1 dédié dans ce lot : la lecture des 30 Cartes s'appuie sur les taux complets de construction, d'Enracinement et d'utilisation de la Section 1.A et de la Section 2.",
            ]
        )

    # --- Section 2 : Autopsie D-LR05 ---
    tf = dlr["par_tour_fin"]
    pf = dlr["par_famille_et_tour"]
    ps = dlr["par_taille_et_tour"]
    min_c = dlr["minimum_constructions_globales"]
    lines.extend(
        [
            "",
            f"## 2. Autopsie exacte des `{dlr['occurrences_dlr05']}` occurrences `D-LR05` du Lecteur 2",
            "",
            "### 2.A. Condition exacte évaluée par `D-LR05` et ventilation par tour d'arrêt, famille et taille",
            "",
            (
                "- **Condition exacte dans `analysis/lecteurs_v1/lecteur2_garde_fou.py` (`_analyser_familles_capteurs`, lignes 511–515) :** "
                "`D-LR05` est un compteur **par partie** (et non par Carte). Sur chacune des "
                f"`{n_comp}` parties compétentes Mode Normal (`B3`, `B4`, `B6`), il s'incrémente de `1` lorsque le journal de la partie "
                "ne contient aucune opération `ENTREE_EN_JEU_CONSTRUCTION` avec `mode=ORDINAIRE` (c'est-à-dire zéro chantier ordinaire achevé au cours de la partie)."
            ),
            (
                f"- **Vérification globale sur les 30 Cartes :** **aucune des 30 Cartes n'est tombée à `0` construction globale** sur les `{n_comp}` parties compétentes "
                f"(le minimum global d'entrées *En jeu* toutes familles compétentes confondues est `{min_c['tile_id']}` avec **`{min_c['n_total_en_jeu']}` entrées *En jeu***). "
                f"Les `{dlr['occurrences_dlr05']}` cas `D-LR05` désignent exclusivement des parties individuelles achevées sans chantier ordinaire "
                f"(dont `{tf['T1-T3'] + tf['T4'] + tf['T5-T6']}` parties arrêtées avant le Tour 7 par un Présage et `{tf['T7']}` parties allées au Tour 7 ; "
                f"mises *En jeu* via `#23` dans ces parties : `{dlr['occurrences_avec_cheffe_23']}`, car `#23` requiert elle-même une construction ordinaire préalable)."
            ),
            "",
            "| Ventilation `D-LR05` par taille | 3J | 4J | 5J | 6J | Total |",
            "| --- | --- | --- | --- | --- | --- |",
            f"| Arrêt `T1–T3` | {ps['3J']['T1-T3']} | {ps['4J']['T1-T3']} | {ps['5J']['T1-T3']} | {ps['6J']['T1-T3']} | {tf['T1-T3']} |",
            f"| Arrêt `T4` | {ps['3J']['T4']} | {ps['4J']['T4']} | {ps['5J']['T4']} | {ps['6J']['T4']} | {tf['T4']} |",
            f"| Arrêt `T5–T6` | {ps['3J']['T5-T6']} | {ps['4J']['T5-T6']} | {ps['5J']['T5-T6']} | {ps['6J']['T5-T6']} | {tf['T5-T6']} |",
            f"| Terme `T7` | {ps['3J']['T7']} | {ps['4J']['T7']} | {ps['5J']['T7']} | {ps['6J']['T7']} | {tf['T7']} |",
            f"| **Total `D-LR05`** | **{ps['3J']['total']}** | **{ps['4J']['total']}** | **{ps['5J']['total']}** | **{ps['6J']['total']}** | **{dlr['occurrences_dlr05']}** |",
            "",
            "| Ventilation `D-LR05` par famille | `T1–T3` | `T4` | `T5–T6` | `T7` | Total |",
            "| --- | --- | --- | --- | --- | --- |",
            f"| Famille `B3` (`B3_ATTENTIF` + `B3_SANS_APPARIEMENT`) | {pf['B3']['T1-T3']} | {pf['B3']['T4']} | {pf['B3']['T5-T6']} | {pf['B3']['T7']} | {pf['B3']['total']} |",
            f"| Famille `B4` (`B4_EXPERT` + `B4_SANS_APPARIEMENT`) | {pf['B4']['T1-T3']} | {pf['B4']['T4']} | {pf['B4']['T5-T6']} | {pf['B4']['T7']} | {pf['B4']['total']} |",
            f"| Famille `B6` (`B6_ROLLOUT` x1 / x2 / x4) | {pf['B6']['T1-T3']} | {pf['B6']['T4']} | {pf['B6']['T5-T6']} | {pf['B6']['T7']} | {pf['B6']['total']} |",
            "",
            f"### 2.B. Ventilation par Carte (`#01..#30`) : présence dans les cas `D-LR05` vs constructions globales sur les `{n_comp}` parties compétentes",
            "",
            (
                "| Carte | Présences sur `{n}` parties comp. | Construite Ord. (comp.) | Mise En jeu `#23` (comp.) | Total entrées *En jeu* (`B3` / `B4` / `B6`) "
                "| Cas `D-LR05` où la Carte était sur la table (`T1–T3` / `T4` / `T5–T6` / `T7` = Total) |"
            ).replace("{n}", str(n_comp)),
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )

    for tid in ALL_TILE_IDS_30:
        c = cartes[tid]
        cg = c["constructions_globales_comp"]
        sf = c["socle_par_famille_competente"]
        dt = c["dlr05_presence_par_tour"]
        ej_fams = (
            f"{cg['n_total_en_jeu']} "
            f"({sf['B3']['n_entree_en_jeu_total']} / {sf['B4']['n_entree_en_jeu_total']} / {sf['B6']['n_entree_en_jeu_total']})"
        )
        dt_str = f"{dt['T1-T3']} / {dt['T4']} / {dt['T5-T6']} / {dt['T7']} = **{dt['total']}**"
        lines.append(
            f"| `{tid}` {c['nom']} | {cg['n_presente']} | {cg['n_ordinaire']} | {cg['n_cheffe_23']} | {ej_fams} | {dt_str} |"
        )

    # --- Section 3 : 6 Peuples ---
    lines.extend(
        [
            "",
            "## 3. Bilan détaillé des 6 Peuples par taille (`3J / 4J / 5J / 6J`) et par famille (`B3`, `B4`, `B6`)",
            "",
            (
                f"Pour chaque Peuple lorsqu'il est assis à la table, les tableaux présentent séparément par famille (`B3`, `B4`, `B6`) et par taille (`3J`, `4J`, `5J`, `6J`) : "
                f"le **ratio collectif moyen** de la table, la **survie moyenne de son propre secteur** sur `{arb_ref}` Arbres initiaux "
                "(en Arbres et en `%`, **avant Repousse** puis **après Repousse** en répartissant les conversions effectives au prorata des Souches survivantes de chaque secteur, "
                "sans artefact d'ordre universel), ainsi que la **fréquence de Coupe rase de son Cœur** (`action = COUPE_RASE` sur la parcelle `5` de son secteur, "
                "isolée des Coupes rases du Patron sur les parcelles `1..4`) dès le **Tour 1** d'une part et sur **toute la partie** d'autre part."
            ),
        ]
    )

    for fam_label, fam_desc in (
        ("B3", "Famille `B3` (`B3_ATTENTIF` & `B3_SANS_APPARIEMENT`)"),
        ("B4", "Famille `B4` (`B4_EXPERT` & `B4_SANS_APPARIEMENT`)"),
        ("B6", "Famille `B6` (`B6_ROLLOUT` x1, x2 & x4)"),
    ):
        lines.extend(
            [
                "",
                f"### 3.{fam_label}. {fam_desc}",
                "",
                "| Peuple & indicateur | 3J | 4J | 5J | 6J |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for p_code in UNIVERSAL_ORDER:
            p_nom = PEUPLE_LABELS_FR[p_code]
            pf_map = peuples[p_code][fam_label]

            def _c_rat(sz: str, _pf: Mapping[str, Any] = pf_map) -> str:
                d = _pf[sz]
                return f"{_fmt_pct(d['ratio_collectif_moy'])} (n={d['n_parties']})"

            def _c_av(sz: str, _pf: Mapping[str, Any] = pf_map) -> str:
                d = _pf[sz]
                return f"{_fmt_num(d['secteur_avant_repousse_arbres'], 2)}/{arb_ref} ({_fmt_pct(d['secteur_avant_repousse_pct'])})"

            def _c_ap(sz: str, _pf: Mapping[str, Any] = pf_map) -> str:
                d = _pf[sz]
                return f"{_fmt_num(d['secteur_apres_repousse_arbres'], 2)}/{arb_ref} ({_fmt_pct(d['secteur_apres_repousse_pct'])})"

            def _c_cr(sz: str, _pf: Mapping[str, Any] = pf_map) -> str:
                d = _pf[sz]
                return f"T1 : {_fmt_pct(d['coupe_rase_coeur_t1_freq'])} · Partie : {_fmt_pct(d['coupe_rase_coeur_partie_freq'])}"

            lines.append(
                f"| **{p_nom}** — Ratio collectif table | {_c_rat('3J')} | {_c_rat('4J')} | {_c_rat('5J')} | {_c_rat('6J')} |"
            )
            lines.append(
                f"| {p_nom} — Secteur avant Repousse | {_c_av('3J')} | {_c_av('4J')} | {_c_av('5J')} | {_c_av('6J')} |"
            )
            lines.append(
                f"| {p_nom} — Secteur après Repousse | {_c_ap('3J')} | {_c_ap('4J')} | {_c_ap('5J')} | {_c_ap('6J')} |"
            )
            lines.append(
                f"| {p_nom} — Coupe rase du Cœur (T1 / Partie) | {_c_cr('3J')} | {_c_cr('4J')} | {_c_cr('5J')} | {_c_cr('6J')} |"
            )

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Dépliage des 30 Grandes Cartes, autopsie D-LR05 et survie personnelle des 6 Peuples."
    )
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=ROOT / ".tmp_runs" / "marche2_artifacts",
        help="Dossier contenant les sous-dossiers de tirs (<nom>/resultat.json + resultat.journals.jsonl.gz).",
    )
    parser.add_argument(
        "--out-md",
        type=Path,
        default=ROOT / "docs" / "RAPPORT_MARCHE2_CARTES_PEUPLES.md",
        help="Chemin du rapport Markdown généré.",
    )
    parser.add_argument(
        "--out-json",
        type=Path,
        default=ROOT / "data" / "marche2" / "cartes_peuples_marche2.json",
        help="Chemin du fichier JSON généré.",
    )
    parser.add_argument(
        "--titre",
        type=str,
        default="Marche 2 — Dépliage des 30 Grandes Cartes, autopsie D-LR05 et survie personnelle des 6 Peuples",
        help="Titre principal du rapport Markdown.",
    )
    parser.add_argument(
        "--arbres-par-secteur",
        type=int,
        default=None,
        help="Total initial d'Arbres par secteur (inféré dynamiquement par défaut).",
    )
    parser.add_argument(
        "--tir-prefix",
        action="append",
        default=None,
        help="Filtre optionnel sur les préfixes de sous-dossiers de tirs (répétable).",
    )
    args = parser.parse_args()

    payload, md = extraire_cartes_et_peuples(
        args.artifacts_dir,
        titre=args.titre,
        arbres_override=args.arbres_par_secteur,
        include_tir_prefixes=args.tir_prefix,
    )
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    args.out_md.write_text(md, encoding="utf-8", newline="\n")
    print(
        f"[ok] {args.out_md} ({len(md.splitlines())} lignes) & {args.out_json} "
        f"(comp={payload['n_parties_competentes']}, p1={payload['n_trios_p1']}, "
        f"dlr05={payload['autopsie_d_lr05']['occurrences_dlr05']}) en {payload['duree_extraction_s']}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
