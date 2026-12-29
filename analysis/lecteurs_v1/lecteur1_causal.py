"""Lecteur 1 — Lecture causale, mécanique & arbitrages (`sp_cification_lecteur_post_simulation_amazonia_v1_0.md`).

Module strictement cloisonné : zéro import des autres lecteurs, de `convergence`, `engine`,
`bots` ou `campaigns`.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from analysis.lecteurs_v1.common_hygiene import (
    ARBITRAGES_12,
    BANDE_ARRET_ANTICIPE_PAR_PRESAGE,
    CAR4_ACTIONS_CASCADE_INTRA_SECTEUR,
    COLONNES_TAILLES,
    ETALON_PRIORITAIRE,
    FAMILLES_COMPETENTES,
    FAMILLES_REPERES,
    LR_O1_RATIO_BAS,
    LR_O1_RATIO_HAUT,
    MAJORITE_TOUR7_MIN,
    POINTS_OUVERTS_4,
    PRESAGES_9,
    TAILLES_TABLE,
    TOUR_EXPLOIT_TRES_RARE,
    TOUR_TERME,
    TOURS_FENETRE_NORMALE,
    TOURS_INTERDICTION_ABSOLUE,
    est_famille_competente,
    est_famille_repere,
    format_frequence_simple,
    format_part_pct,
    histogramme_durees_passivite,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import (
    ALL_TILE_IDS_30,
    CERCLES_197,
    TILE_LINKS_30,
    UNIVERSAL_ORDER,
    PaireP3,
    RejeuP2,
    TrioP1,
    TypedJournal,
    adapt_p1_ablations,
    adapt_p2_rejeux,
    adapt_p3_equipes,
    normalize_lots_input,
    parse_jeton_id,
    split_normal_and_difficile,
    tile_base_repousse,
    tile_family,
    two_stage_weighted_mean,
)
from analysis.lecteurs_v1.seed_holdout import (
    MODE_EXPLORATION_M2_M3,
    enforce_p1_holdout,
    enforce_p2_holdout,
    enforce_p3_holdout,
    enforce_seed_holdout,
)

# --- Utilitaires internes ---


def _demi_palets_vect(arbres: Sequence[int], souches: Sequence[int]) -> int:
    return sum(2 * int(a) + int(s) for a, s in zip(arbres, souches, strict=False))


def _ratio_score(tj: TypedJournal) -> float | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    if tj.validation.ratio_exact is not None:
        return tj.validation.ratio_exact
    m = tj.palets_par_secteur * tj.n_players
    y = tj.result.get("score_final")
    if isinstance(y, int) and not isinstance(y, bool) and m > 0:
        return y / m
    return None


def _score_final(tj: TypedJournal) -> int | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    y = tj.result.get("score_final")
    return int(y) if isinstance(y, int) and not isinstance(y, bool) else None


def _tour_fin(tj: TypedJournal) -> int | None:
    if tj.result is None or not tj.validation.tour_fiable:
        return None
    t = tj.result.get("tour_fin")
    return int(t) if isinstance(t, int) and not isinstance(t, bool) else None


def _pct_index(sorted_vals: Sequence[float], q: float) -> float | None:
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = pos - lo
    return float(sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac)


def _distribution_simple(vals: Sequence[float]) -> dict[str, Any]:
    if not vals:
        return {"n": 0, "moy": None, "min": None, "c25": None, "c50": None, "c75": None, "max": None}
    s = sorted(float(v) for v in vals)
    return {
        "n": len(s),
        "moy": sum(s) / len(s),
        "min": s[0],
        "c25": _pct_index(s, 0.25),
        "c50": _pct_index(s, 0.50),
        "c75": _pct_index(s, 0.75),
        "max": s[-1],
    }


def _stat_incident(name: str, hits: list[TypedJournal], total: int) -> dict[str, Any]:
    # Double lecture : 1re occurrence (k / M) et récurrence sur les cellules répétées
    by_dep: dict[tuple[Any, ...], int] = Counter()
    for tj in hits:
        by_dep[(tj.circle_id, tj.difficulty, tj.presage_id)] += 1
    recurrence_deps = sum(1 for c in by_dep.values() if c >= 2)
    return {
        "code": name,
        "k": len(hits),
        "m": total,
        "taux": (len(hits) / total) if total > 0 else None,
        "recurrence_departs": recurrence_deps,
        "premiere_trace": hits[0].ref_dict if hits else None,
    }


def _passivite_par_siege(tj: TypedJournal) -> dict[str, Any]:
    t_fin = _tour_fin(tj) or 0
    n = tj.n_players
    main_vide_par_siege: list[int] = []
    exclus_v1: list[int] = []
    durees_main_vide: list[int] = []
    durees_roue_libre: list[int] = []

    active_dec: set[tuple[int, int]] = set()
    active_opt_non_triviale: set[tuple[int, int]] = set()
    pose_v1_seats: set[int] = set()
    for d in tj.decisions:
        seat = d.get("seat")
        tour = d.get("tour")
        nb_opt = d.get("nb_options_legales")
        etape = str(d.get("etape") or d.get("phase") or "")
        moment = str(d.get("moment") or "")
        if isinstance(seat, int) and isinstance(tour, int):
            active_dec.add((seat, tour))
            if isinstance(nb_opt, int) and nb_opt >= 2:
                active_opt_non_triviale.add((seat, tour))
            if tour == 1 and (moment == "VAGUE1" or etape == "2_POSE"):
                pose_v1_seats.add(seat)

    for op, det in zip(tj.operations, tj.parsed_details, strict=False):
        if op.get("tour") == 1 and op.get("action") in ("POSE_VAGUE1_FORET", "POSE_VAGUE1_TUILE"):
            s_raw = det.get("seat")
            if s_raw is not None and s_raw.isdigit():
                pose_v1_seats.add(int(s_raw))

    for s in tj.summaries:
        etape_s = str(s.get("etape") or s.get("phase") or "")
        if etape_s == "2_POSE" and s.get("tour") == 1:
            sc = s.get("seat")
            if isinstance(sc, int):
                pose_v1_seats.add(sc)

    for seat in range(n):
        run_mv = 0
        run_rl = 0
        mv_count = 0
        for t in range(1, t_fin + 1):
            if (seat, t) not in active_dec:
                mv_count += 1
                run_mv += 1
            elif run_mv > 0:
                durees_main_vide.append(run_mv)
                run_mv = 0
            if (seat, t) not in active_opt_non_triviale:
                run_rl += 1
            elif run_rl > 0:
                durees_roue_libre.append(run_rl)
                run_rl = 0
        if run_mv > 0:
            durees_main_vide.append(run_mv)
        if run_rl > 0:
            durees_roue_libre.append(run_rl)
        main_vide_par_siege.append(mv_count)
        if (seat, 1) not in active_dec and seat not in pose_v1_seats:
            exclus_v1.append(seat)

    return {
        "main_vide_pose_sieges": main_vide_par_siege,
        "exclus_vague1_sieges": exclus_v1,
        "durees_main_vide": durees_main_vide,
        "durees_roue_libre": durees_roue_libre,
    }


def _suivre_jetons_secrets(tj: TypedJournal) -> dict[str, Any]:
    """Classe chaque jeton Machine selon les 3 régimes A/B/C et suit `OISEAUX_DE_RETENU`."""
    par_jeton: dict[str, dict[str, Any]] = {}
    oiseaux_retenus: list[dict[str, Any]] = []
    cascades_assaut: list[dict[str, Any]] = []
    manoeuvres_ouverture: list[dict[str, Any]] = []
    total_ops_carte = 0
    total_ops_auto_coeur = 0
    total_ops_auto_m33 = 0
    has_categorie_geste = False
    total_arrets_differe_ops = 0

    for op, det in zip(tj.operations, tj.parsed_details, strict=False):
        act = str(op.get("action") or "")
        etape = str(op.get("etape") or op.get("phase") or "")
        col = int(op.get("col") or 0) if isinstance(op.get("col"), int) else -1
        porteur = str(op.get("porteur") or op.get("source_kind") or "")
        source_id = op.get("source") or op.get("source_id")
        cat_geste = op.get("categorie_geste")
        if cat_geste is not None:
            has_categorie_geste = True
            if porteur in ("P1_COEUR", "P2_PARAVENT") and str(cat_geste) != "rituel_joueur":
                total_ops_auto_m33 += 1
        if porteur == "P3_CARTE":
            total_ops_carte += 1
        elif porteur == "P1_COEUR":
            total_ops_auto_coeur += 1
        if op.get("fenetre_simultanee") is False:
            total_arrets_differe_ops += 1

        if act == "PIOCHE_MACHINE_SECRETE":
            jid = det.get("jeton")
            if jid and parse_jeton_id(jid, tj.n_players) is not None:
                rec = par_jeton.setdefault(
                    jid,
                    {
                        "jeton": jid,
                        "public_sous_30": det.get("public_sous_30") == "1",
                        "dice": det.get("dice", ""),
                        "die_kept": None,
                        "mouvements_ouverture": [],
                        "effets_assaut": [],
                        "regime": "C",
                    },
                )
                rec["public_sous_30"] = rec["public_sous_30"] or (det.get("public_sous_30") == "1")
                rec["dice"] = det.get("dice", rec["dice"])
        elif act == "OISEAUX_DE_RETENU":
            jid = det.get("jeton")
            entry = {
                "jeton": jid,
                "seat": det.get("seat"),
                "die_kept": det.get("die_kept"),
                "tour": op.get("tour"),
            }
            oiseaux_retenus.append(entry)
            if jid and jid in par_jeton:
                par_jeton[jid]["die_kept"] = det.get("die_kept")
        elif act in CAR4_ACTIONS_CASCADE_INTRA_SECTEUR:
            cascades_assaut.append(
                {
                    "tour": op.get("tour"),
                    "col": col,
                    "cause_jeton": det.get("cause_jeton"),
                    "jeton_deplace": det.get("jeton_deplace"),
                    "parcelle_avant": det.get("parcelle_avant"),
                    "parcelle_apres": det.get("parcelle_apres"),
                    "descriptif_sans_alerte_car4": True,
                }
            )
        elif col == 0 and porteur == "P3_CARTE":
            if "jeton_1" in det or "jeton_2" in det:
                for suffix in ("_1", "_2"):
                    jid_s = det.get(f"jeton{suffix}")
                    if jid_s:
                        mv_s = {
                            "tour": op.get("tour"),
                            "source_id": source_id,
                            "action": act,
                            "jeton": jid_s,
                            "col_avant": det.get(f"col_avant{suffix}"),
                            "col_apres": det.get(f"col_apres{suffix}"),
                            "pos_avant": None,
                            "pos_apres": None,
                            "descriptif_sans_alerte_car4": True,
                        }
                        manoeuvres_ouverture.append(mv_s)
                        if jid_s in par_jeton:
                            par_jeton[jid_s]["mouvements_ouverture"].append(mv_s)
            else:
                jid = det.get("jeton")
                if jid or "col_avant" in det or "pos_avant" in det:
                    mv = {
                        "tour": op.get("tour"),
                        "source_id": source_id,
                        "action": act,
                        "jeton": jid,
                        "col_avant": det.get("col_avant"),
                        "col_apres": det.get("col_apres"),
                        "pos_avant": det.get("pos_avant"),
                        "pos_apres": det.get("pos_apres"),
                        "descriptif_sans_alerte_car4": True,
                    }
                    manoeuvres_ouverture.append(mv)
                    if jid and jid in par_jeton:
                        par_jeton[jid]["mouvements_ouverture"].append(mv)
        elif col >= 1 and etape in ("3_OUVERTURE_ASSAUT", "4_ASSAUT", ""):
            jid = det.get("jeton")
            if jid and jid in par_jeton:
                par_jeton[jid]["effets_assaut"].append(
                    {"tour": op.get("tour"), "col": col, "action": act, "detail": det}
                )

    has_dec_fenetre = any("fenetre_simultanee" in d for d in tj.decisions)
    if has_dec_fenetre:
        total_arrets_differe = sum(1 for d in tj.decisions if d.get("fenetre_simultanee") is False)
    else:
        total_arrets_differe = total_arrets_differe_ops

    regimes: Counter[str] = Counter()
    for rec in par_jeton.values():
        mvs = rec["mouvements_ouverture"]
        effs = rec["effets_assaut"]
        if any(m.get("col_apres") == "SAC" or (m.get("col_avant") != m.get("col_apres") and m.get("col_apres") is not None) for m in mvs):
            rec["regime"] = "A"
        elif any(m.get("pos_avant") != m.get("pos_apres") and m.get("pos_apres") is not None for m in mvs) or effs:
            rec["regime"] = "B"
        else:
            rec["regime"] = "C"
        regimes[rec["regime"]] += 1

    if has_categorie_geste:
        nb_dec_non_passees = sum(1 for d in tj.decisions if not d.get("est_passe"))
        ratio_auto: float | None = total_ops_auto_m33 / max(1, nb_dec_non_passees)
    else:
        denom = total_ops_auto_coeur + total_ops_carte
        ratio_auto = (total_ops_auto_coeur / denom) if denom > 0 else None
    return {
        "jetons": par_jeton,
        "regimes": dict(regimes),
        "oiseaux_retenus": oiseaux_retenus,
        "cascades_assaut": cascades_assaut,
        "manoeuvres_ouverture": manoeuvres_ouverture,
        "ratio_auto_coeur": ratio_auto,
        "arrets_differe": total_arrets_differe,
        "total_ops_carte": total_ops_carte,
        "total_ops_auto_coeur": total_ops_auto_coeur,
    }


def _extract_constructions(tj: TypedJournal) -> dict[str, list[dict[str, Any]]]:
    ordinaire: list[dict[str, Any]] = []
    cheffe_23: list[dict[str, Any]] = []
    for op, det in zip(tj.operations, tj.parsed_details, strict=False):
        if op.get("action") != "ENTREE_EN_JEU_CONSTRUCTION":
            continue
        mode = det.get("mode", "")
        entry = {
            "tour": op.get("tour"),
            "tile_id": det.get("tile") or op.get("source") or op.get("source_id"),
            "mode": mode or "ND",
            "batisseurs_seats": det.get("batisseurs_seats", ""),
            "nb_batisseurs": int(det["nb_batisseurs"]) if det.get("nb_batisseurs", "").isdigit() else None,
            "surplus": int(det["surplus"]) if det.get("surplus", "").isdigit() else None,
            "tambour": det.get("tambour") == "1",
        }
        if mode == "CHEFFE_23":
            cheffe_23.append(entry)
        elif mode == "ORDINAIRE":
            ordinaire.append(entry)
    return {"ordinaire": ordinaire, "cheffe_23": cheffe_23}


@dataclass(frozen=True, slots=True)
class _ContexteModules:
    competents: list[TypedJournal]
    reperes: list[TypedJournal]
    tous_normal: list[TypedJournal]
    tous_difficile: list[TypedJournal]


def _preparer_m0(journaux: Sequence[TypedJournal]) -> dict[str, Any]:
    anomalies_contrat: list[dict[str, Any]] = []
    anomalies_comptables: list[dict[str, Any]] = []
    anomalies_details: list[dict[str, Any]] = []
    co_interventions: Counter[tuple[str, str]] = Counter()
    for tj in journaux:
        v = tj.validation
        if not v.ok_contrat:
            anomalies_contrat.append({"ref": tj.ref_dict, "anomalies": list(v.anomalies)})
        if not v.ok_comptable or not v.ok_tours or not v.ok_fin:
            anomalies_comptables.append({"ref": tj.ref_dict, "anomalies": list(v.anomalies)})
        if not v.ok_details:
            anomalies_details.append({"ref": tj.ref_dict, "errors": list(v.detail_errors)})
        # M0.2 : co-interventions P3_CARTE au même (tour, col)
        by_tc: dict[tuple[Any, Any], set[str]] = defaultdict(set)
        for op in tj.operations:
            porteur = op.get("porteur") or op.get("source_kind")
            if porteur == "P3_CARTE":
                sid = str(op.get("source") or op.get("source_id") or "")
                if sid.startswith("#"):
                    by_tc[(op.get("tour"), op.get("col"))].add(sid)
        for cards in by_tc.values():
            cs = sorted(cards)
            for i in range(len(cs)):
                for j in range(i + 1, len(cs)):
                    co_interventions[(cs[i], cs[j])] += 1

    return {
        "m0_1_nb_anomalies_contrat": len(anomalies_contrat),
        "m0_1_nb_anomalies_comptables": len(anomalies_comptables),
        "m0_1_nb_anomalies_details": len(anomalies_details),
        "anomalies_contrat": anomalies_contrat[:10],
        "anomalies_comptables": anomalies_comptables[:10],
        "anomalies_details": anomalies_details[:10],
        "m0_2_co_interventions_lr04": [
            {"paire": [a, b], "occurrences": c}
            for (a, b), c in co_interventions.most_common(12)
        ],
    }


def _calculer_m1(ctx: _ContexteModules) -> dict[str, Any]:
    comp = ctx.competents
    rep = ctx.reperes
    m = len(comp)

    def _scan_lr_o1(lot: Sequence[TypedJournal]) -> dict[str, Any]:
        t13 = [tj for tj in lot if (t := _tour_fin(tj)) is not None and t in TOURS_INTERDICTION_ABSOLUE]
        t4 = [tj for tj in lot if _tour_fin(tj) == TOUR_EXPLOIT_TRES_RARE]
        av_t5 = t13 + t4
        sur95 = [tj for tj in lot if (r := _ratio_score(tj)) is not None and r > LR_O1_RATIO_HAUT]
        sous15 = [tj for tj in lot if (r := _ratio_score(tj)) is not None and r < LR_O1_RATIO_BAS]
        return {
            "n": len(lot),
            "t1_t3_interdit": _stat_incident("LR_O1_T1_T3", t13, len(lot)),
            "t4_exploit_rare": _stat_incident("LR_O1_T4", t4, len(lot)),
            "avant_t5_cumule": _stat_incident("LR_O1_AVANT_T5", av_t5, len(lot)),
            "sur_95_apres_repousse": _stat_incident("LR_O1_SUR_95", sur95, len(lot)),
            "sous_15_apres_repousse": _stat_incident("LR_O1_SOUS_15", sous15, len(lot)),
        }

    lr_o1_comp = _scan_lr_o1(comp)
    lr_o1_rep = _scan_lr_o1(rep)

    durees_mv: list[int] = []
    durees_rl: list[int] = []
    exclus_v1_total = 0
    lr02_hits: list[TypedJournal] = []
    lr05_hits: list[TypedJournal] = []
    lr08_hits: list[TypedJournal] = []
    lr09_hits: list[TypedJournal] = []

    for tj in comp:
        pv = _passivite_par_siege(tj)
        durees_mv.extend(pv["durees_main_vide"])
        durees_rl.extend(pv["durees_roue_libre"])
        exclus_v1_total += len(pv["exclus_vague1_sieges"])

        # LR-02 : arrêt T1-T4 ou effondrement brutal > 50 % du stock en 1 tour
        if tj.turns:
            v0_init = 2 * tj.palets_par_secteur * tj.n_players
            prev_v = v0_init
            brutal = False
            for t_obj in tj.turns:
                a_t = t_obj.get("arbres_par_secteur") or ()
                s_t = t_obj.get("souches_par_secteur") or ()
                vt = _demi_palets_vect(a_t, s_t)
                if prev_v - vt > 0.5 * v0_init:
                    brutal = True
                prev_v = vt
            if brutal:
                lr02_hits.append(tj)

        # LR-05 : aucune construction ordinaire sur toute la partie
        cstr = _extract_constructions(tj)
        if not cstr["ordinaire"] and tj.result and tj.result.get("tuiles_construites_ordinaire_tour") is not None:
            if not tj.result.get("tuiles_construites_ordinaire_tour"):
                lr05_hits.append(tj)
        elif not cstr["ordinaire"] and not cstr["cheffe_23"]:
            lr05_hits.append(tj)

        # LR-08 : tour entier sans décision humaine
        dec_tours = {d.get("tour") for d in tj.decisions if isinstance(d.get("tour"), int)}
        t_fin = _tour_fin(tj) or 0
        if t_fin > 0 and any(t not in dec_tours for t in range(1, t_fin + 1)):
            lr08_hits.append(tj)

        # LR-09 : fin anticipée ou < 15 % avec ratio d'auto élevé
        r = _ratio_score(tj)
        if r is not None and r < LR_O1_RATIO_BAS:
            lr09_hits.append(tj)

    return {
        "lr_o1_competents": lr_o1_comp,
        "lr_o1_reperes_b1_b0": lr_o1_rep,
        "passivite_main_vide_pose": histogramme_durees_passivite(durees_mv),
        "passivite_tau_roue_libre": histogramme_durees_passivite(durees_rl),
        "exclus_vague1_occurrences": exclus_v1_total,
        "lr02_effondrement_brutal": _stat_incident("LR_02", lr02_hits, m),
        "lr05_aucune_construction_ordinaire": _stat_incident("LR_05", lr05_hits, m),
        "lr08_tour_sans_decision": _stat_incident("LR_08", lr08_hits, m),
        "lr09_score_bas_coup_du_sort": _stat_incident("LR_09", lr09_hits, m),
    }


def _calculer_m2(ctx: _ContexteModules) -> dict[str, Any]:
    comp = ctx.competents
    rep = ctx.reperes

    def _stats_par_taille(lot: Sequence[TypedJournal]) -> dict[str, dict[str, Any]]:
        out: dict[str, dict[str, Any]] = {}
        for n in TAILLES_TABLE:
            sub = [tj for tj in lot if tj.n_players == n]
            ratios = [r for tj in sub if (r := _ratio_score(tj)) is not None]
            scores = [float(y) for tj in sub if (y := _score_final(tj)) is not None]
            moy_pond = two_stage_weighted_mean(sub, _ratio_score)
            out[f"{n}J"] = {
                "n": len(sub),
                "ratio_moy_pond": moy_pond,
                "ratio_dist": _distribution_simple(ratios),
                "score_dist": _distribution_simple(scores),
                "t7_count": sum(1 for tj in sub if _tour_fin(tj) == TOUR_TERME),
                "arret_anticipe_count": sum(
                    1
                    for tj in sub
                    if (t := _tour_fin(tj)) is not None and t < TOUR_TERME
                ),
            }
        return out

    # Pertes en demi-palets V_t = sum(2*arbres + souches), V_0 = 2*palets_par_secteur*N
    conc_max_tours: list[float] = []
    tours_creux = 0
    tours_tot = 0
    t3_matrix: dict[str, list[float]] = {"bas": [], "milieu": [], "haut": []}
    repousse_shares: list[float] = []
    ecarts_projection_t7: list[float] = []

    for tj in comp:
        v0 = 2 * tj.palets_par_secteur * tj.n_players
        prev_v = v0
        pertes: list[int] = []
        for idx, t_obj in enumerate(tj.turns):
            a_t = t_obj.get("arbres_par_secteur") or ()
            s_t = t_obj.get("souches_par_secteur") or ()
            vt = _demi_palets_vect(a_t, s_t)
            perte = max(0, prev_v - vt)
            pertes.append(perte)
            tours_tot += 1
            if perte == 0:
                tours_creux += 1
            if idx == 2 and v0 > 0:
                ratio_t3 = vt / v0
                r_fin = _ratio_score(tj)
                if r_fin is not None:
                    if ratio_t3 < 0.55:
                        t3_matrix["bas"].append(r_fin)
                    elif ratio_t3 < 0.78:
                        t3_matrix["milieu"].append(r_fin)
                    else:
                        t3_matrix["haut"].append(r_fin)
            prev_v = vt
        if pertes and sum(pertes) > 0:
            conc_max_tours.append(max(pertes) / sum(pertes))
        if tj.result and tj.validation.score_certifiable:
            y = _score_final(tj)
            c_eff = tj.result.get("conversions_effectives")
            if y is not None and y > 0 and isinstance(c_eff, int):
                repousse_shares.append(c_eff / y)
        if tj.projected_t7 and tj.result and tj.validation.score_certifiable:
            yt7 = tj.projected_t7.get("score_final_t7")
            y = _score_final(tj)
            if isinstance(yt7, int) and y is not None:
                ecarts_projection_t7.append(float(y - yt7))

    # C.5-Presages : bande 15 %-35 % par Présage individuel au centre (T1-T6 uniquement)
    presages_bilan: dict[str, dict[str, Any]] = {}
    for pid in PRESAGES_9:
        sub = [tj for tj in comp if tj.presage_id == pid]
        arrets_t16 = [tj for tj in sub if (t := _tour_fin(tj)) is not None and t < TOUR_TERME]
        arrets_t13 = [tj for tj in sub if (t := _tour_fin(tj)) is not None and t in TOURS_INTERDICTION_ABSOLUE]
        arrets_t4 = [tj for tj in sub if _tour_fin(tj) == TOUR_EXPLOIT_TRES_RARE]
        arrets_t56 = [tj for tj in sub if (t := _tour_fin(tj)) is not None and t in TOURS_FENETRE_NORMALE]
        fins_t7 = [tj for tj in sub if _tour_fin(tj) == TOUR_TERME]
        t7_presage_atteint = [
            tj for tj in fins_t7 if bool(tj.result and tj.result.get("presage_atteint_tour7"))
        ]
        part_t16 = (len(arrets_t16) / len(sub)) if sub else None
        lo, hi = BANDE_ARRET_ANTICIPE_PAR_PRESAGE
        if part_t16 is None:
            position_bande = "indisponible"
        elif part_t16 < lo:
            position_bande = "en dessous"
        elif part_t16 > hi:
            position_bande = "au-dessus"
        else:
            position_bande = "dans la fourchette"
        presages_bilan[pid] = {
            "n": len(sub),
            "arrets_t1_t3": len(arrets_t13),
            "arrets_t4": len(arrets_t4),
            "arrets_t5_t6": len(arrets_t56),
            "arrets_t1_t6": len(arrets_t16),
            "part_t1_t6": part_t16,
            "position_bande_15_35": position_bande,
            "fins_t7": len(fins_t7),
            "presage_atteint_tour7": len(t7_presage_atteint),
        }

    fins_t7_global = sum(1 for tj in comp if _tour_fin(tj) == TOUR_TERME)
    part_t7_global = (fins_t7_global / len(comp)) if comp else None

    # Parité 4J par cercle
    parite_4j: dict[str, float] = {}
    for cid in sorted({tj.circle_id for tj in comp if tj.n_players == 4 and tj.circle_id is not None}):
        sub = [tj for tj in comp if tj.n_players == 4 and tj.circle_id == cid]
        mp = two_stage_weighted_mean(sub, _ratio_score)
        if mp is not None:
            parite_4j[str(cid)] = mp

    return {
        "etalon": ETALON_PRIORITAIRE,
        "par_taille_competents": _stats_par_taille(comp),
        "par_taille_reperes_b1_b0": _stats_par_taille(rep),
        "par_taille_difficile_secondaire": _stats_par_taille(ctx.tous_difficile),
        "conc_max_tour_moy": (sum(conc_max_tours) / len(conc_max_tours)) if conc_max_tours else None,
        "part_tours_creux": (tours_creux / tours_tot) if tours_tot > 0 else None,
        "part_repousse_dans_score_moy": (sum(repousse_shares) / len(repousse_shares)) if repousse_shares else None,
        "matrice_t3_reprise": {
            k: (sum(vs) / len(vs) if vs else None) for k, vs in t3_matrix.items()
        },
        "ecart_score_final_moins_projection_t7": _distribution_simple(ecarts_projection_t7),
        "part_fins_t7_global": part_t7_global,
        "majorite_t7_atteinte": (part_t7_global is not None and part_t7_global > MAJORITE_TOUR7_MIN),
        "presages_par_carte": presages_bilan,
        "parite_4j_cercles": parite_4j,
    }


def _calculer_m3(
    ctx: _ContexteModules,
    rejeux_p2: Sequence[RejeuP2],
) -> dict[str, Any]:
    regimes_tot: Counter[str] = Counter()
    oiseaux_retenus_total = 0
    cascades_total = 0
    manoeuvres_ouv_total = 0
    ratios_auto: list[float] = []
    arrets_differe_total = 0

    for tj in ctx.competents:
        trk = _suivre_jetons_secrets(tj)
        for rg, cnt in trk["regimes"].items():
            regimes_tot[rg] += cnt
        oiseaux_retenus_total += len(trk["oiseaux_retenus"])
        cascades_total += len(trk["cascades_assaut"])
        manoeuvres_ouv_total += len(trk["manoeuvres_ouverture"])
        if trk["ratio_auto_coeur"] is not None:
            ratios_auto.append(trk["ratio_auto_coeur"])
        arrets_differe_total += trk["arrets_differe"]

    # Taxonomie P2
    p2_items: list[dict[str, Any]] = []
    nb_evident_naif = 0
    nb_trouvaille_experte = 0
    nb_inversion_sort = 0
    for rj in rejeux_p2:
        opt_means: dict[str, float] = {}
        opt_scores: dict[str, list[int]] = {}
        for ok, seq in rj.branches.items():
            ys = [y for jb in seq if (y := _score_final(jb)) is not None]
            if ys:
                opt_scores[ok] = ys
                opt_means[ok] = sum(ys) / len(ys)
        if len(opt_means) < 2:
            continue
        sorted_opts = sorted(opt_means.items(), key=lambda kv: (-kv[1], kv[0]))
        best_opt, best_val = sorted_opts[0]
        second_val = sorted_opts[1][1]
        ecart_second = best_val - second_val
        impact_score = best_val - sorted_opts[-1][1]
        evident_naif = (rj.b1_choice is not None and str(rj.b1_choice) == best_opt)
        trouvaille_experte = (
            rj.b1_choice is not None
            and str(rj.b1_choice) != best_opt
            and ecart_second >= 1.0
        )
        if evident_naif:
            nb_evident_naif += 1
        if trouvaille_experte:
            nb_trouvaille_experte += 1
        # Inversion selon l'avenir
        gagnants_par_k: set[str] = set()
        for k in range(rj.k_retained):
            vals_k = [(opt_scores[ok][k], ok) for ok in opt_scores if k < len(opt_scores[ok])]
            if vals_k:
                top_v = max(v for v, _ in vals_k)
                for v, ok in vals_k:
                    if v == top_v:
                        gagnants_par_k.add(ok)
        inversion = len(gagnants_par_k) >= 2
        if inversion:
            nb_inversion_sort += 1
        div_traj = any(
            len({tuple(jb.turns[-1].get("arbres_par_secteur") or ()) for jb in seq if jb.turns}) > 1
            for seq in rj.branches.values()
        )
        p2_items.append(
            {
                "decision_idx": rj.decision_idx,
                "k_retained": rj.k_retained,
                "best_option": best_opt,
                "impact_score": impact_score,
                "ecart_second": ecart_second,
                "evident_naif": evident_naif,
                "trouvaille_experte": trouvaille_experte,
                "inversion_sort": inversion,
                "divergence_trajectoire": div_traj,
                "domination_nette": (ecart_second >= 1.0 and not inversion),
            }
        )

    return {
        "regimes_jetons_secrets": dict(regimes_tot),
        "oiseaux_de_retenu_count": oiseaux_retenus_total,
        "cascades_intra_secteur_descriptif": cascades_total,
        "manoeuvres_ouverture_descriptif": manoeuvres_ouv_total,
        "alerte_car4_ouverture_ou_cascade": False,
        "ratio_auto_coeur_moy": (sum(ratios_auto) / len(ratios_auto)) if ratios_auto else None,
        "arrets_differe_bga": arrets_differe_total,
        "p2_nb_rejeux": len(p2_items),
        "p2_nb_evident_naif": nb_evident_naif,
        "p2_nb_trouvaille_experte": nb_trouvaille_experte,
        "p2_nb_inversion_sort": nb_inversion_sort,
        "p2_details": p2_items[:20],
    }


def _calculer_m4(
    ctx: _ContexteModules,
    paires_p3: Sequence[PaireP3],
    rejeux_p2: Sequence[RejeuP2] = (),
) -> dict[str, Any]:
    deltas: list[float] = []
    par_contraste: dict[str, list[float]] = defaultdict(list)
    for p in paires_p3:
        yv = _ratio_score(p.variante)
        yr = _ratio_score(p.reference)
        if yv is not None and yr is not None:
            d = yv - yr
            deltas.append(d)
            par_contraste[p.nom_contraste].append(d)

    co_constructions = 0
    total_constructions = 0
    surplus_debout = 0
    wave2_confirm = 0
    part_sous_paravent_vals: list[float] = []
    siege_scores: dict[int, list[float]] = defaultdict(list)

    for tj in ctx.competents:
        cstr = _extract_constructions(tj)
        for c in cstr["ordinaire"]:
            total_constructions += 1
            if c["nb_batisseurs"] is not None and c["nb_batisseurs"] >= 2:
                co_constructions += 1
            if c["surplus"] is not None and c["surplus"] > 0:
                surplus_debout += c["surplus"]
        non_passe_tot = 0
        non_passe_2pose = 0
        for d in tj.decisions:
            moment_d = str(d.get("moment") or "")
            etape_d = str(d.get("etape") or d.get("phase") or "")
            if moment_d in ("VAGUE2_CONFIRM", "WAVE2_CONFIRM") or (
                not moment_d and etape_d == "2_POSE"
            ):
                wave2_confirm += 1
            if not d.get("est_passe"):
                non_passe_tot += 1
                if etape_d == "2_POSE":
                    non_passe_2pose += 1
        # PartSousParavent verrouillée en 2_POSE (part des décisions non passées)
        if non_passe_tot > 0:
            part_sous_paravent_vals.append(non_passe_2pose / non_passe_tot)
        if tj.result and tj.validation.score_certifiable:
            a_av = tj.result.get("arbres_avant_repousse_par_secteur") or ()
            for seat, val in enumerate(a_av):
                if isinstance(val, int):
                    siege_scores[seat].append(float(val))

    # Part d'ImpactScore P2 verrouillée en 2_POSE si des rejeux P2 sont fournis
    imp_tot = 0.0
    imp_2pose = 0.0
    for rj in rejeux_p2:
        means: list[float] = []
        for seq in rj.branches.values():
            rs = [r for jb in seq if (r := _ratio_score(jb)) is not None]
            if rs:
                means.append(sum(rs) / len(rs))
        if len(means) >= 2:
            imp = max(means) - min(means)
            imp_tot += imp
            if str(rj.decision.get("etape") or rj.decision.get("phase") or "") == "2_POSE":
                imp_2pose += imp
    part_sous_paravent_p2: float | None = (imp_2pose / imp_tot) if imp_tot > 0.0 else None

    return {
        "p3_nb_paires": len(paires_p3),
        "delta_coord_moy": (sum(deltas) / len(deltas)) if deltas else None,
        "par_contraste": {
            k: {"n": len(vs), "delta_moy": sum(vs) / len(vs)}
            for k, vs in sorted(par_contraste.items())
        },
        "co_constructions_ordinaires": co_constructions,
        "total_constructions_ordinaires": total_constructions,
        "surplus_debout_total": surplus_debout,
        "alerte_liens_inertes_coo2a": False,
        "wave2_confirm_decisions": wave2_confirm,
        "part_sous_paravent_2pose_moy": (
            sum(part_sous_paravent_vals) / len(part_sous_paravent_vals)
            if part_sous_paravent_vals
            else None
        ),
        "part_sous_paravent_p2_impact": part_sous_paravent_p2,
        "parite_sieges_arbres_moy": {
            str(s): sum(vs) / len(vs) for s, vs in sorted(siege_scores.items()) if vs
        },
    }


def _calculer_m5(
    ctx: _ContexteModules,
    trios_p1: Sequence[TrioP1],
) -> dict[str, Any]:
    exp_par_tuile: Counter[str] = Counter()
    cstr_ord_par_tuile: Counter[str] = Counter()
    cheffe_23_par_tuile: Counter[str] = Counter()
    op_par_tuile: Counter[str] = Counter()
    cercles_vus: set[int] = set()

    for tj in ctx.competents:
        if tj.circle_id is not None:
            cercles_vus.add(tj.circle_id)
        for tid in tj.meta.get("active_tiles") or ():
            exp_par_tuile[str(tid)] += 1
        cstr = _extract_constructions(tj)
        for c in cstr["ordinaire"]:
            if c["tile_id"]:
                cstr_ord_par_tuile[str(c["tile_id"])] += 1
        for c in cstr["cheffe_23"]:
            if c["tile_id"]:
                cheffe_23_par_tuile[str(c["tile_id"])] += 1
        for op in tj.operations:
            if (op.get("porteur") or op.get("source_kind")) == "P3_CARTE":
                sid = str(op.get("source") or op.get("source_id") or "")
                if sid.startswith("#"):
                    op_par_tuile[sid] += 1

    # Décomposition P1 signée
    p1_decomps: list[dict[str, Any]] = []
    for tr in trios_p1:
        ya = _score_final(tr.active)
        yk = _score_final(tr.muette_connue)
        yi = _score_final(tr.muette_a_l_insu)
        if ya is None or yk is None or yi is None:
            continue
        delta_total = ya - yk
        delta_meca = ya - yi
        delta_alloc = yi - yk
        p1_decomps.append(
            {
                "tile_id": tr.tile_id,
                "y_act": ya,
                "y_mc": yk,
                "y_mi": yi,
                "delta_total": delta_total,
                "delta_meca": delta_meca,
                "delta_alloc": delta_alloc,
                "delta_alloc_signe_oppose": yk - yi,
                "identite_ok": (delta_total == delta_meca + delta_alloc),
                "first_divergence_tour": tr.first_divergence_tour,
                "nid_mode": tr.nid_mode,
            }
        )

    cartes: dict[str, dict[str, Any]] = {}
    for tid in ALL_TILE_IDS_30:
        a, b = TILE_LINKS_30[tid]
        cartes[tid] = {
            "tile_id": tid,
            "famille": tile_family(tid),
            "repousse_base": tile_base_repousse(tid),
            "lien": [a, b],
            "expositions": exp_par_tuile[tid],
            "constructions_ordinaires": cstr_ord_par_tuile[tid],
            "mises_en_jeu_cheffe_23": cheffe_23_par_tuile[tid],
            "declenchements_p3": op_par_tuile[tid],
            "zl01_sans_plafond": True,
        }

    return {
        "cartes_30": cartes,
        "nb_cercles_couverts": len(cercles_vus),
        "nb_cercles_total": len(CERCLES_197),
        "p1_decompositions": p1_decomps,
        "p1_nb_trios": len(p1_decomps),
        "zl01_respect": True,
    }


def _calculer_m6(ctx: _ContexteModules) -> dict[str, Any]:
    par_peuple: dict[str, list[float]] = {p: [] for p in UNIVERSAL_ORDER}
    par_famille: dict[str, list[float]] = {f: [] for f in FAMILLES_COMPETENTES}
    par_repere: dict[str, list[float]] = {f: [] for f in FAMILLES_REPERES}
    for tj in ctx.competents:
        r = _ratio_score(tj)
        if r is None:
            continue
        par_famille.setdefault(tj.famille, []).append(r)
        for p in tj.meta.get("peuples") or tj.raw.get("peuples") or ():
            if p in par_peuple:
                par_peuple[p].append(r)
    for tj in ctx.reperes:
        r = _ratio_score(tj)
        if r is not None:
            par_repere.setdefault(tj.famille, []).append(r)

    return {
        "signatures_peuples": {
            p: {
                "n": len(vs),
                "ratio_moy": (sum(vs) / len(vs)) if vs else None,
            }
            for p, vs in par_peuple.items()
        },
        "concordance_familles_separees": {
            f: {"n": len(vs), "ratio_moy": (sum(vs) / len(vs)) if vs else None}
            for f, vs in par_famille.items()
        },
        "reperes_plancher_separes": {
            f: {"n": len(vs), "ratio_moy": (sum(vs) / len(vs)) if vs else None}
            for f, vs in par_repere.items()
        },
        "sans_moyenne_inter_familles": True,
    }


def _rendre_markdown_l1(
    m0: dict[str, Any],
    m1: dict[str, Any],
    m2: dict[str, Any],
    m3: dict[str, Any],
    m4: dict[str, Any],
    m5: dict[str, Any],
    m6: dict[str, Any],
) -> str:
    pt = m2["par_taille_competents"]
    pr = m2["par_taille_reperes_b1_b0"]
    lro = m1["lr_o1_competents"]
    lror = m1["lr_o1_reperes_b1_b0"]

    def _cell_ratio(d: Mapping[str, Any], col: str) -> str:
        return format_part_pct(d.get(col, {}).get("ratio_moy_pond"))

    lines = [
        "# Lecteur 1 — Lecture causale et arbitrages (Amazonia v1.0)",
        "",
        f"Étalon unique prioritaire : Mode `{ETALON_PRIORITAIRE}` (Départ 1-2, 197 tables / 579 départs Présage).",
        "",
        "## 1. Intégrité et lignes rouges (`LR-O1`)",
        "",
        f"- Intégrité `M0.1` : contrat={m0['m0_1_nb_anomalies_contrat']}, comptes={m0['m0_1_nb_anomalies_comptables']}, details={m0['m0_1_nb_anomalies_details']}.",
        f"- `LR-O1` compétents (B3/B4/B6) : T1-T3 = {format_frequence_simple(lro['t1_t3_interdit']['k'], lro['t1_t3_interdit']['m'])}, T4 (exploit rare) = {format_frequence_simple(lro['t4_exploit_rare']['k'], lro['t4_exploit_rare']['m'])}, >95 % après Repousse = {format_frequence_simple(lro['sur_95_apres_repousse']['k'], lro['sur_95_apres_repousse']['m'])}, <15 % après Repousse = {format_frequence_simple(lro['sous_15_apres_repousse']['k'], lro['sous_15_apres_repousse']['m'])}.",
        f"- Colonne repère (B1/B0) : T1-T3 = {format_frequence_simple(lror['t1_t3_interdit']['k'], lror['t1_t3_interdit']['m'])}, >95 % = {format_frequence_simple(lror['sur_95_apres_repousse']['k'], lror['sur_95_apres_repousse']['m'])}, <15 % = {format_frequence_simple(lror['sous_15_apres_repousse']['k'], lror['sous_15_apres_repousse']['m'])}.",
        f"- Passivité (distribution complète 1 / 2 / 3 / >=4 tours) : main vide {m1['passivite_main_vide_pose']}, roue libre {m1['passivite_tau_roue_libre']}.",
        "",
        "## 2. Degré de réussite par taille de table (`3J / 4J / 5J / 6J`)",
        "",
        "| Repère | 3J | 4J | 5J | 6J |",
        "| --- | --- | --- | --- | --- |",
        f"| Ratio moyen pondéré (B3/B4/B6) | {_cell_ratio(pt, '3J')} | {_cell_ratio(pt, '4J')} | {_cell_ratio(pt, '5J')} | {_cell_ratio(pt, '6J')} |",
        f"| Ratio moyen repère (B1/B0) | {_cell_ratio(pr, '3J')} | {_cell_ratio(pr, '4J')} | {_cell_ratio(pr, '5J')} | {_cell_ratio(pr, '6J')} |",
        f"| Parties comptées (B3/B4/B6) | {pt['3J']['n']} | {pt['4J']['n']} | {pt['5J']['n']} | {pt['6J']['n']} |",
        f"| Fins au Tour 7 (B3/B4/B6) | {pt['3J']['t7_count']} | {pt['4J']['t7_count']} | {pt['5J']['t7_count']} | {pt['6J']['t7_count']} |",
        "",
        f"- Part globale des fins au Tour 7 : {format_part_pct(m2['part_fins_t7_global'])}.",
        f"- Concentration max par tour (demi-palets) : {format_part_pct(m2['conc_max_tour_moy'])}.",
        f"- Part de la Repousse dans le score : {format_part_pct(m2['part_repousse_dans_score_moy'])}.",
        "",
        "## 3. Présages individuels (`C.5-Presages`, bande 15 % à 35 % sur T1-T6)",
        "",
        "| Présage | n | T1-T3 | T4 | T5-T6 | Part T1-T6 | Position | Fins T7 | Présage atteint T7 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for pid in PRESAGES_9:
        pb = m2["presages_par_carte"][pid]
        lines.append(
            f"| {pid} | {pb['n']} | {pb['arrets_t1_t3']} | {pb['arrets_t4']} | {pb['arrets_t5_t6']} | {format_part_pct(pb['part_t1_t6'])} | {pb['position_bande_15_35']} | {pb['fins_t7']} | {pb['presage_atteint_tour7']} |"
        )
    fam_txt = ", ".join(
        f"{k}: {format_part_pct(v['ratio_moy'])}"
        for k, v in m6["concordance_familles_separees"].items()
    )
    lines.extend(
        [
            "",
            "## 4. Décisions, secrets et coopération (`M3`–`M4`)",
            "",
            f"- Régimes de jetons secrets (A/B/C) : {m3['regimes_jetons_secrets']}.",
            f"- Manœuvres d'Ouverture (`col == 0`, descriptif sans alerte CAR-4) : {m3['manoeuvres_ouverture_descriptif']} ; cascades intra-secteur : {m3['cascades_intra_secteur_descriptif']}.",
            f"- Rejeux P2 : {m3['p2_nb_rejeux']} (évident naïf : {m3['p2_nb_evident_naif']}, trouvaille experte : {m3['p2_nb_trouvaille_experte']}, inversion selon la suite : {m3['p2_nb_inversion_sort']}).",
            f"- Paires P3 : {m4['p3_nb_paires']} ; écart de coordination moyen : {format_part_pct(m4['delta_coord_moy'])}.",
            f"- Part sous paravent verrouillée en `2_POSE` : {format_part_pct(m4['part_sous_paravent_2pose_moy'])}.",
            "",
            "## 5. Cartes, Peuples et points ouverts (`M5`–`M6`)",
            "",
            f"- Couverture des cercles : {m5['nb_cercles_couverts']} sur {m5['nb_cercles_total']} (zéro plafond créatif `ZL-01`).",
            f"- Trios d'ablation P1 traités : {m5['p1_nb_trios']}.",
            f"- Familles compétentes séparées (sans moyenne entre familles) : {fam_txt}.",
            f"- Arbitrages d'auteur suivis : {len(ARBITRAGES_12)} ; points ouverts `?` : {', '.join(POINTS_OUVERTS_4)}.",
            "",
            f"Colonnes de référence rappelées : {' / '.join(COLONNES_TAILLES)}.",
        ]
    )
    md = "\n".join(lines) + "\n"
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte="Lecteur 1")
    return md


def analyser_lecteur1(
    journals_or_lots: Iterable[Mapping[str, Any]] | Mapping[tuple[Any, ...], Iterable[Mapping[str, Any]]],
    *,
    ablations: Iterable[Any] = (),
    rejeux: Iterable[Any] = (),
    equipes: Iterable[Any] = (),
    holdout_mode: str = MODE_EXPLORATION_M2_M3,
    holdout_policy: str = "block",
    strict_details: bool = False,
) -> dict[str, Any]:
    """Point d'entrée complet du Lecteur 1 (causalité, demi-palets, P1/P2/P3, rapport Markdown)."""
    if isinstance(journals_or_lots, Mapping):
        filtered_lots: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
        audits: list[dict[str, Any]] = []
        for k, lot in journals_or_lots.items():
            ret, aud = enforce_seed_holdout(lot, mode=holdout_mode, policy=holdout_policy)
            key_t = k if isinstance(k, tuple) else ("force", str(k))
            filtered_lots[key_t] = ret
            audits.append(aud.to_dict())
        norm_input: Any = filtered_lots
    else:
        ret_j, aud_j = enforce_seed_holdout(
            journals_or_lots, mode=holdout_mode, policy=holdout_policy
        )
        audits = [aud_j.to_dict()]
        norm_input = ret_j

    ab_ret, aud_p1 = enforce_p1_holdout(ablations, mode=holdout_mode, policy=holdout_policy)
    rj_ret, aud_p2 = enforce_p2_holdout(rejeux, mode=holdout_mode, policy=holdout_policy)
    eq_ret, aud_p3 = enforce_p3_holdout(equipes, mode=holdout_mode, policy=holdout_policy)

    journaux, doublons = normalize_lots_input(norm_input, strict_details=strict_details)
    normal, difficile = split_normal_and_difficile(journaux)
    # Si un lot synthétique ne porte aucune étiquette de difficulté reconnue, il reste en normal
    if not normal and not difficile and journaux:
        normal = list(journaux)

    ctx = _ContexteModules(
        competents=[tj for tj in normal if est_famille_competente(tj.agent_kind)],
        reperes=[tj for tj in normal if est_famille_repere(tj.agent_kind)],
        tous_normal=normal,
        tous_difficile=difficile,
    )
    if not ctx.competents and not ctx.reperes and normal:
        ctx = _ContexteModules(
            competents=list(normal),
            reperes=[],
            tous_normal=normal,
            tous_difficile=difficile,
        )

    trios_p1, p1_incomp = adapt_p1_ablations(ab_ret, strict_details=strict_details)
    rejeux_p2, p2_incomp = adapt_p2_rejeux(rj_ret, strict_details=strict_details)
    paires_p3, p3_incomp = adapt_p3_equipes(
        eq_ret, auto_pair_journals=normal, strict_details=strict_details
    )

    m0 = _preparer_m0(journaux)
    m0["doublons_ou_conflits"] = doublons
    m1 = _calculer_m1(ctx)
    m2 = _calculer_m2(ctx)
    m3 = _calculer_m3(ctx, rejeux_p2)
    m4 = _calculer_m4(ctx, paires_p3, rejeux_p2=rejeux_p2)
    m5 = _calculer_m5(ctx, trios_p1)
    m6 = _calculer_m6(ctx)
    markdown = _rendre_markdown_l1(m0, m1, m2, m3, m4, m5, m6)

    result: dict[str, Any] = {
        "lecteur": "lecteur1_causal",
        "etalon_prioritaire": ETALON_PRIORITAIRE,
        "holdout": {
            "mode": holdout_mode,
            "policy": holdout_policy,
            "journaux": audits,
            "p1": aud_p1.to_dict(),
            "p2": aud_p2.to_dict(),
            "p3": aud_p3.to_dict(),
        },
        "incomplets": {"p1": p1_incomp, "p2": p2_incomp, "p3": p3_incomp},
        "modules": {"M0": m0, "M1": m1, "M2": m2, "M3": m3, "M4": m4, "M5": m5, "M6": m6},
        "markdown": markdown,
    }
    verifier_sans_nan(result)
    return result


__all__ = ("analyser_lecteur1",)
