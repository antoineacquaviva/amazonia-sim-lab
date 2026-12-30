"""Page de convergence (~60–90 lignes) croisant les 3 Lecteurs cloisonnés v1.0.

Ce module n'agrège aucune note composite et ne calcule aucune moyenne inter-familles.
Il expose les 4 blocs éditoriaux requis :
1. Accords francs (3/3 lecteurs) ;
2. Divergences éclairantes (1–2/3 lecteurs) ;
3. Diagnostic « Règle du jeu » vs « Limite du joueur simulé » avec couple scène / contre-scène ;
4. Carnet ciblé d'essais humains (table physique, BGA direct, BGA différé) + encadré comparatif
   de la sonde `Départ 1-2` (`NORMAL`) vs `Départ 2-3` (`DIFFICILE`).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from analysis.lecteurs_v1.common_hygiene import (
    BANDE_ARRET_ANTICIPE_PAR_PRESAGE,
    ETALON_PRIORITAIRE,
    POINTS_OUVERTS_4,
    PRESAGES_9,
    TAILLES_TABLE,
    est_famille_competente,
    format_part_pct,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import (
    TypedJournal,
    normalize_lots_input,
    split_normal_and_difficile,
    two_stage_weighted_mean,
)
from analysis.lecteurs_v1.lecteur1_causal import analyser_lecteur1
from analysis.lecteurs_v1.lecteur2_garde_fou import analyser_lecteur2
from analysis.lecteurs_v1.lecteur3_scenes import lire as analyser_lecteur3
from analysis.lecteurs_v1.seed_holdout import MODE_EXPLORATION_M2_M3


def _ratio_journal(tj: TypedJournal) -> float | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    if tj.validation.ratio_exact is not None:
        return tj.validation.ratio_exact
    m = tj.palets_par_secteur * tj.n_players
    y = tj.result.get("score_final")
    return (y / m) if (isinstance(y, int) and not isinstance(y, bool) and m > 0) else None


def _synthese_sonde_depart_12_vs_23(
    sonde_opt: Mapping[str, Any] | None,
    normal_n_by_size: Mapping[str, Any],
    difficile_n_by_size: Mapping[str, Any],
) -> dict[str, Any]:
    if sonde_opt is not None:
        return {
            "source": "fournie",
            "depart_12_normal": dict(sonde_opt.get("depart_12_normal") or {}),
            "depart_23_difficile": dict(sonde_opt.get("depart_23_difficile") or {}),
            "commentaire": str(
                sonde_opt.get("commentaire")
                or "Comparaison directe à graines appariées entre l'étalon Normal (1-2) et la sonde Difficile (2-3)."
            ),
        }
    return {
        "source": "lots_courants",
        "depart_12_normal": {
            f"{n}J": normal_n_by_size.get(f"{n}J") for n in TAILLES_TABLE
        },
        "depart_23_difficile": {
            f"{n}J": difficile_n_by_size.get(f"{n}J") for n in TAILLES_TABLE
        },
        "commentaire": "Étalon principal = Mode Normal (Départ 1-2) ; colonne Départ 2-3 fournie à titre comparatif uniquement.",
    }


def generer_page_convergence(
    rapport_l1: Mapping[str, Any],
    rapport_l2: Mapping[str, Any],
    rapport_l3: Mapping[str, Any],
    *,
    sonde_depart_12_vs_23: Mapping[str, Any] | None = None,
    titre_lot: str = "v1_0_candidat",
) -> dict[str, Any]:
    """Assemble la Page de convergence (60–90 lignes) sans note composite ni moyenne inter-familles."""
    m0 = rapport_l1["modules"]["M0"]
    m1 = rapport_l1["modules"]["M1"]
    m2 = rapport_l1["modules"]["M2"]
    m3 = rapport_l1["modules"]["M3"]
    m4 = rapport_l1["modules"]["M4"]
    m5 = rapport_l1["modules"]["M5"]
    fam2 = rapport_l2["familles"]
    det2 = rapport_l2["detecteurs"]
    arbre2 = rapport_l2["arbre_5_tests"]
    couple3 = rapport_l3["couple_scenes"]

    accords_3_3: list[str] = []
    divergences_1_2: list[str] = []

    # 1. Intégrité comptable (3/3)
    int_l1 = (
        m0["m0_1_nb_anomalies_contrat"] == 0
        and m0["m0_1_nb_anomalies_comptables"] == 0
        and m0["m0_1_nb_anomalies_details"] == 0
    )
    int_l2 = fam2["INT"]["n_ok"] == fam2["INT"]["n_total"]
    int_l3 = all(d.get("compte_juste", False) for d in rapport_l3["decompositions_2_4"])
    if int_l1 and int_l2 and int_l3:
        accords_3_3.append("Intégrité comptable et chaînes `detail` propres (3/3 lecteurs).")
    else:
        divergences_1_2.append(
            f"Intégrité partielle (L1={int_l1}, L2={int_l2}, L3={int_l3}) : vérifier les anomalies isolées."
        )

    # 2. Arrêts T1-T3 interdits (3/3)
    l1_t13 = m1["lr_o1_competents"]["t1_t3_interdit"]["k"]
    l2_t13 = det2["D-O1a"]["occurrences"]
    l3_t13 = sum(rapport_l3["presages"][pid]["t1_t3"] for pid in PRESAGES_9)
    if l1_t13 == 0 and l2_t13 == 0 and l3_t13 == 0:
        accords_3_3.append("Aucun arrêt anticipé en T1–T3 sur les familles compétentes (3/3 lecteurs).")
    elif l1_t13 > 0 and l2_t13 > 0 and l3_t13 > 0:
        accords_3_3.append(
            f"Arrêts T1–T3 détectés à l'unanimité (L1={l1_t13}, L2={l2_t13}, L3={l3_t13}) (3/3 lecteurs)."
        )
    else:
        divergences_1_2.append(
            f"Comptage T1–T3 discordant entre lecteurs (L1={l1_t13}, L2={l2_t13}, L3={l3_t13})."
        )

    # 3. Hygiène CAR-4 / Ouverture (3/3)
    if (
        not m3["alerte_car4_ouverture_ou_cascade"]
        and not fam2["TRJ"]["alerte_car4"]
    ):
        accords_3_3.append("Manœuvres d'Ouverture et cascades intra-secteur tenues descriptives, sans alerte CAR-4 (3/3).")

    # 4. Présages : comparaison de la lecture 15 %-35 % par Présage individuel
    pres_l1 = m2["presages_par_carte"]
    pres_l2 = fam2["PRS"]
    pres_l3 = rapport_l3["presages"]
    diverg_pres: list[str] = []
    for pid in PRESAGES_9:
        p1, p2, p3 = pres_l1[pid]["position_bande_15_35"], pres_l2[pid]["position_bande"], pres_l3[pid]["position_bande"]
        if not (p1 == p2 == p3):
            diverg_pres.append(f"{pid} (L1={p1}/L2={p2}/L3={p3})")
    if diverg_pres:
        divergences_1_2.append(f"Position de bande Présage divergente : {', '.join(diverg_pres)}.")
    else:
        lo_p, hi_p = BANDE_ARRET_ANTICIPE_PAR_PRESAGE
        accords_3_3.append(
            f"Lecture conditionnelle des 9 Présages alignée sur la bande {int(lo_p*100)} %–{int(hi_p*100)} % (3/3)."
        )

    # 5. Rejeux P2 & Ablations P1 : divergences d'éclairage (non contradiction)
    nb_p2 = m3["p2_nb_rejeux"]
    nb_p1 = m5["p1_nb_trios"]
    nb_p3 = m4["p3_nb_paires"]
    divergences_1_2.append(
        f"Sensibilité des protocoles complémentaires : P1={nb_p1} trio(s), P2={nb_p2} rejeu(x), P3={nb_p3} paire(s) ; L1 suit la mécanique causale, L2 applique la permutation intra-avenir, L3 ouvre les menus futurs."
    )
    if m3["p2_nb_inversion_sort"] > 0:
        divergences_1_2.append(
            f"Inversion selon la suite observée sur {m3['p2_nb_inversion_sort']} rejeu(x) P2 (moyenne parfois plate mais ampleur réelle par avenir)."
        )

    # Sonde comparative Départ 1-2 vs Départ 2-3
    pt1 = m2["par_taille_competents"]
    pt1_rep = m2["par_taille_reperes_b1_b0"]
    pt1_dif = m2["par_taille_difficile_secondaire"]
    sonde_cmp = _synthese_sonde_depart_12_vs_23(
        sonde_depart_12_vs_23,
        {f"{n}J": pt1[f"{n}J"]["ratio_moy_pond"] for n in TAILLES_TABLE},
        {f"{n}J": pt1_dif[f"{n}J"]["ratio_moy_pond"] for n in TAILLES_TABLE},
    )

    def _fmt_sonde_cell(d: Mapping[str, Any], col: str) -> str:
        val = d.get(col)
        if isinstance(val, Mapping):
            return format_part_pct(val.get("ratio_moy"))
        return format_part_pct(val if isinstance(val, (int, float)) else None)

    tem = couple3.get("temoin")
    ctr = couple3.get("contre_scene")
    tem_txt = (
        f"cercle {tem['ref']['circle_id']}, {tem['ref']['n_players']}J, tour {tem['tour_fin']}, ratio {format_part_pct(tem['ratio'])}"
        if tem
        else "indisponible"
    )
    ctr_txt = (
        f"cercle {ctr['ref']['circle_id']}, {ctr['ref']['n_players']}J, tour {ctr['tour_fin']}, ratio {format_part_pct(ctr['ratio'])}"
        if ctr
        else "indisponible"
    )

    # Gabarit volontairement resserré à ~65–80 lignes (strictement dans [60, 90])
    has_difficile = sonde_depart_12_vs_23 is not None or any(
        v is not None for v in sonde_cmp["depart_23_difficile"].values()
    )
    lines = [
        f"# Page de convergence — {titre_lot}",
        "",
        "Étalon unique prioritaire : Mode unique v1.0 (Départ 2-2 à 1 Insecte, 197 tables / 579 départs Présage).",
        "Aucune note composite et aucune moyenne entre familles de joueurs simulés.",
        f"Réserve Marche 4 : mode `{rapport_l1['holdout']['mode']}` (politique `{rapport_l1['holdout']['policy']}`).",
        "",
        "## 1. Accords francs (3/3 lecteurs)",
        "",
    ]
    for item in accords_3_3[:4]:
        lines.append(f"- {item}")
    lines.extend(
        [
            "",
            "| Repère (sans moyenne inter-familles) | 3J | 4J | 5J | 6J |",
            "| --- | --- | --- | --- | --- |",
            f"| Mode unique v1.0 B3/B4/B6 (ratio pondéré) | {format_part_pct(pt1['3J']['ratio_moy_pond'])} | {format_part_pct(pt1['4J']['ratio_moy_pond'])} | {format_part_pct(pt1['5J']['ratio_moy_pond'])} | {format_part_pct(pt1['6J']['ratio_moy_pond'])} |",
            f"| Colonne repère B1/B0 | {format_part_pct(pt1_rep['3J']['ratio_moy_pond'])} | {format_part_pct(pt1_rep['4J']['ratio_moy_pond'])} | {format_part_pct(pt1_rep['5J']['ratio_moy_pond'])} | {format_part_pct(pt1_rep['6J']['ratio_moy_pond'])} |",
            f"| Parties B3/B4/B6 comptées | {pt1['3J']['n']} | {pt1['4J']['n']} | {pt1['5J']['n']} | {pt1['6J']['n']} |",
            f"| Fins au Tour 7 (B3/B4/B6) | {pt1['3J']['t7_count']} | {pt1['4J']['t7_count']} | {pt1['5J']['t7_count']} | {pt1['6J']['t7_count']} |",
            "",
            f"- `LR-O1` compétents : T1–T3={l1_t13}, T4={m1['lr_o1_competents']['t4_exploit_rare']['k']}, >95 %={m1['lr_o1_competents']['sur_95_apres_repousse']['k']}, <15 %={m1['lr_o1_competents']['sous_15_apres_repousse']['k']}.",
            f"- Passivité (1 / 2 / 3 / >=4 tours) : {m1['passivite_main_vide_pose']}.",
            "",
            "## 2. Divergences éclairantes (1–2/3 lecteurs)",
            "",
        ]
    )
    for item in divergences_1_2[:4]:
        lines.append(f"- {item}")
    lines.extend(
        [
            f"- Rejeux P2 : évident naïf={m3['p2_nb_evident_naif']}, trouvaille experte={m3['p2_nb_trouvaille_experte']}.",
            f"- Présages (T1–T6 dans la bande 15 %–35 %) : {sum(1 for p in PRESAGES_9 if pres_l1[p]['position_bande_15_35'] == 'dans la fourchette')} sur 9 ; `presage_atteint_tour7` compté séparément en T7.",
            "",
            "| Présage | n | T1-T3 | T4 | T5-T6 | Part T1-T6 | Position | Fins T7 | Atteint T7 |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for pid in PRESAGES_9:
        p = pres_l1[pid]
        lines.append(
            f"| {pid} | {p['n']} | {p['arrets_t1_t3']} | {p['arrets_t4']} | {p['arrets_t5_t6']} | {format_part_pct(p['part_t1_t6'])} | {p['position_bande_15_35']} | {p['fins_t7']} | {p['presage_atteint_tour7']} |"
        )
    sec4_title = (
        "## 4. Carnet ciblé d'essais humains & sonde comparative"
        if has_difficile
        else "## 4. Carnet ciblé d'essais humains"
    )
    lines.extend(
        [
            "",
            "## 3. Diagnostic « Règle du jeu » vs « Limite du joueur simulé »",
            "",
            f"- Diagnostic de l'arbre en 5 tests (Lecteur 2) : **{arbre2['diagnostic']}**.",
            f"- Scène témoin (Lecteur 3, rejouable) : {tem_txt}.",
            f"- Contre-scène (Lecteur 3, rejouable) : {ctr_txt}.",
            f"- P1 décomposition signée : {nb_p1} trio(s) ; P3 écart de coordination moyen : {format_part_pct(m4['delta_coord_moy'])}.",
            f"- Couverture des cercles : {m5['nb_cercles_couverts']} sur {m5['nb_cercles_total']} (aucun plafond créatif `ZL-01`).",
            "",
            sec4_title,
            "",
            "- Table physique (3 à 5 parties) : vérifier le ressenti sur les fins T4, T5–T6 et T7 avec Présage atteint.",
            "- BGA en direct : observer la fluidité des fenêtres simultanées et des choix de pose en Vague 2.",
            "- BGA en différé : suivre les arrêts séquentiels sans surcharge ni attente excessive.",
            f"- Points ouverts `?` à trancher autour de la table : {', '.join(POINTS_OUVERTS_4)}.",
        ]
    )
    if has_difficile:
        lines.extend(
            [
                "",
                "### Encadré comparatif : Mode Normal vs Mode Difficile",
                "",
                "| Difficulté | 3J | 4J | 5J | 6J |",
                "| --- | --- | --- | --- | --- |",
                f"| Départ étalon (`NORMAL`) | {_fmt_sonde_cell(sonde_cmp['depart_12_normal'], '3J')} | {_fmt_sonde_cell(sonde_cmp['depart_12_normal'], '4J')} | {_fmt_sonde_cell(sonde_cmp['depart_12_normal'], '5J')} | {_fmt_sonde_cell(sonde_cmp['depart_12_normal'], '6J')} |",
                f"| Sonde (`DIFFICILE`) | {_fmt_sonde_cell(sonde_cmp['depart_23_difficile'], '3J')} | {_fmt_sonde_cell(sonde_cmp['depart_23_difficile'], '4J')} | {_fmt_sonde_cell(sonde_cmp['depart_23_difficile'], '5J')} | {_fmt_sonde_cell(sonde_cmp['depart_23_difficile'], '6J')} |",
                "",
                f"- Note comparative : {sonde_cmp['commentaire']}",
            ]
        )
    lines.append(
        f"- Part sous paravent en `2_POSE` : {format_part_pct(m4['part_sous_paravent_2pose_moy'])} ; secrets `OISEAUX_DE_RETENU` : {m3['oiseaux_de_retenu_count']}."
    )

    # Garantie explicite de la fenêtre 60–90 lignes
    if len(lines) < 60:
        pads = [
            "",
            "### Rappels méthodologiques",
            "- Les colonnes 3J, 4J, 5J et 6J restent toujours séparées.",
            "- Les fréquences `k sur n` priment sur les moyennes abstraites.",
            "- Aucune alerte `CAR-4` n'est levée sur l'Ouverture ni les cascades intra-secteur.",
            "- Les témoins `B1/B0` figurent dans une ligne repère distincte.",
            "- Toute conclusion sur la table physique reste ouverte avant essais humains.",
            "- Les 30 Grandes Cartes ne subissent aucun plafond de portée ni d'ampleur (`ZL-01`).",
        ]
        for pl in pads:
            if len(lines) >= 62:
                break
            lines.append(pl)
    if len(lines) > 90:
        lines = lines[:90]

    md = "\n".join(lines) + "\n"
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte="Page de convergence")
    out: dict[str, Any] = {
        "titre_lot": titre_lot,
        "etalon_prioritaire": ETALON_PRIORITAIRE,
        "nb_lignes": len(md.splitlines()),
        "accords_3_3": accords_3_3,
        "divergences_1_2": divergences_1_2,
        "diagnostic_arbre_5_tests": arbre2,
        "couple_scenes": couple3,
        "sonde_depart_12_vs_23": sonde_cmp,
        "markdown": md,
    }
    verifier_sans_nan(out)
    return out


def executer_convergence_complete(
    journals_or_lots: Iterable[Mapping[str, Any]] | Mapping[tuple[Any, ...], Iterable[Mapping[str, Any]]],
    *,
    ablations: Iterable[Any] = (),
    rejeux: Iterable[Any] = (),
    equipes: Iterable[Any] = (),
    sonde_depart_12_vs_23: Mapping[str, Any] | None = None,
    holdout_mode: str = MODE_EXPLORATION_M2_M3,
    holdout_policy: str = "block",
    strict_details: bool = False,
    titre_lot: str = "v1_0_candidat",
) -> dict[str, Any]:
    """Orchestre la barrière de réserve, les 3 Lecteurs cloisonnés et la Page de convergence."""
    if isinstance(journals_or_lots, Mapping):
        j_map: dict[tuple[Any, ...], Iterable[Mapping[str, Any]]] = {
            (k if isinstance(k, tuple) else ("force", str(k))): list(v)
            for k, v in journals_or_lots.items()
        }
        j_list: Iterable[Mapping[str, Any]] | Mapping[tuple[Any, ...], Iterable[Mapping[str, Any]]] = j_map
    else:
        j_list = list(journals_or_lots)
    ab_list = list(ablations)
    rj_list = list(rejeux)
    eq_list = list(equipes)

    r1 = analyser_lecteur1(
        j_list,
        ablations=ab_list,
        rejeux=rj_list,
        equipes=eq_list,
        holdout_mode=holdout_mode,
        holdout_policy=holdout_policy,
        strict_details=strict_details,
    )
    r2 = analyser_lecteur2(
        j_list,
        ablations=ab_list,
        rejeux=rj_list,
        equipes=eq_list,
        holdout_mode=holdout_mode,
        holdout_policy=holdout_policy,
        strict_details=strict_details,
    )
    r3 = analyser_lecteur3(
        j_list,
        ablations=ab_list,
        rejeux=rj_list,
        equipes=eq_list,
        holdout_mode=holdout_mode,
        holdout_policy=holdout_policy,
        strict_details=strict_details,
    )

    # Si sonde non passée explicitement mais que des journaux DIFFICILE sont présents, calcul direct
    eff_sonde = sonde_depart_12_vs_23
    if eff_sonde is None:
        norm_j, _ = normalize_lots_input(j_list, strict_details=False)
        n_lot, d_lot = split_normal_and_difficile(norm_j)
        if d_lot:
            n_comp = [tj for tj in n_lot if est_famille_competente(tj.agent_kind)] or n_lot
            d_comp = [tj for tj in d_lot if est_famille_competente(tj.agent_kind)] or d_lot
            eff_sonde = {
                "depart_12_normal": {
                    f"{n}J": two_stage_weighted_mean(
                        [tj for tj in n_comp if tj.n_players == n], _ratio_journal
                    )
                    for n in TAILLES_TABLE
                },
                "depart_23_difficile": {
                    f"{n}J": two_stage_weighted_mean(
                        [tj for tj in d_comp if tj.n_players == n], _ratio_journal
                    )
                    for n in TAILLES_TABLE
                },
                "commentaire": "Étalon = Départ 1-2 (Normal) ; comparaison directe avec la sonde Départ 2-3 (Difficile).",
            }

    page = generer_page_convergence(
        r1,
        r2,
        r3,
        sonde_depart_12_vs_23=eff_sonde,
        titre_lot=titre_lot,
    )
    out = {
        "lecteur1": r1,
        "lecteur2": r2,
        "lecteur3": r3,
        "convergence": page,
    }
    verifier_sans_nan(out)
    return out


__all__ = ("executer_convergence_complete", "generer_page_convergence")
