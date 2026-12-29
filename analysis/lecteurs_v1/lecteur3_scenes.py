"""Lecteur 3 — Scènes rejouables, couples témoin/contre-scène & décomposition exacte (`Amazonia_Lecteur_v1.md`).

Module strictement cloisonné : zéro import des autres lecteurs, de `convergence`, `engine`,
`bots` ou `campaigns`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from fractions import Fraction
from itertools import permutations
from typing import Any

from analysis.lecteurs_v1.common_hygiene import (
    BANDE_ARRET_ANTICIPE_PAR_PRESAGE,
    CAR4_ACTIONS_CASCADE_INTRA_SECTEUR,
    ETALON_PRIORITAIRE,
    PRESAGES_9,
    PRESAGES_EVEIL,
    PRESAGES_SOMMEIL,
    TAILLES_TABLE,
    TOUR_EXPLOIT_TRES_RARE,
    TOUR_TERME,
    TOURS_FENETRE_NORMALE,
    TOURS_INTERDICTION_ABSOLUE,
    est_famille_competente,
    est_famille_repere,
    format_frequence_simple,
    format_part_pct,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import (
    CERCLES_197,
    PaireP3,
    RejeuP2,
    TrioP1,
    TypedJournal,
    adapt_p1_ablations,
    adapt_p2_rejeux,
    adapt_p3_equipes,
    canonical_json_key,
    normalize_lots_input,
    split_normal_and_difficile,
    two_stage_weighted_mean,
)
from analysis.lecteurs_v1.seed_holdout import (
    MODE_EXPLORATION_M2_M3,
    enforce_p1_holdout,
    enforce_p2_holdout,
    enforce_p3_holdout,
    enforce_seed_holdout,
)

# --- Fonctions pures de référence (Sections 2.3, 2.4, 2.9, 2.11, 2.12, 2.13 et 2.17) ---

_LIENS_2_3: tuple[str, ...] = (
    "RM", "MR", "MO", "OM", "OR", "RO", "MH", "ME", "RH", "RE",
    "OH", "OE", "MI", "RI", "OI", "IM", "IR", "IO", "IH", "IE",
    "HM", "HR", "HO", "HE", "HI", "EM", "ER", "EO", "EH", "EI",
)


def actives(p: str | Sequence[str]) -> set[int]:
    """§2.3 : ensemble des numéros de tuiles `1..30` actives pour un cercle `p`."""
    codes = (
        "".join(ch[0] for ch in p)
        if not isinstance(p, str)
        else p
    )
    n = len(codes)
    paires = {codes[i] + codes[(i + 1) % n] for i in range(n)}
    paires |= {a[1] + a[0] for a in list(paires)}
    return {i for i, lien in enumerate(_LIENS_2_3, start=1) if lien in paires}


def enumerer_cercles_2_3() -> dict[str, Any]:
    """Vérifie et renvoie la combinatoire canonique des 197 cercles (§2.3 / §2.17)."""
    eveil = {int(t[1:]) for t in PRESAGES_EVEIL}
    sommeil = {int(t[1:]) for t in PRESAGES_SOMMEIL}
    cercles = [
        p
        for n in range(3, 7)
        for p in permutations("MROHEI", n)
        if p[0] == min(p) and p[1] < p[-1]
    ]
    e_list = [actives("".join(p)) & (eveil | sommeil) for p in cercles]
    sommeil_moy: Fraction = sum(
        (Fraction(len(e & sommeil), len(e)) for e in e_list if e),
        Fraction(0),
    ) / len(e_list)
    return {
        "nb_cercles": len(e_list),
        "nb_sans_presage": e_list.count(set()),
        "nb_departs_avec_presage": sum(map(len, e_list)),
        "nb_paires_departs": 2 * sum(max(1, len(e)) for e in e_list),
        "couverture_par_tuile": {
            i: sum(i in actives("".join(p)) for p in cercles) for i in range(1, 31)
        },
        "part_sommeil_exacte": f"{sommeil_moy.numerator}/{sommeil_moy.denominator}",
    }


def faits_lr_o1(
    n: int, tour: int, score: int, *, palets_par_secteur: int = 11
) -> dict[str, bool]:
    """§2.4 : bornes entières exactes LR-O1 (aucun arrondi flottant)."""
    m = palets_par_secteur * n
    return {
        "avant_t5": tour <= 4,
        "sous_15": 20 * score < 3 * m,
        "sur_95": 20 * score > 19 * m,
    }


def decomposer_decompte_2_4(
    n: int,
    tour: int | None,
    arbres: int,
    souches: int,
    symboles_b: int,
    conversions_c: int,
    score_annonce: int,
    *,
    repousse_base_b0: int = 0,
    tour_fiable: bool = True,
    palets_par_secteur: int = 11,
) -> dict[str, Any]:
    """§2.4 : `M - Y = (M - A - S) + (S - C)` et isolement des comptes discordants (§2.16)."""
    m = palets_par_secteur * n
    y_calcule = arbres + conversions_c
    conv_attendu = min(symboles_b, souches)
    compte_juste = (
        arbres >= 0
        and souches >= 0
        and arbres + souches <= m
        and symboles_b >= 0
        and conversions_c == conv_attendu
        and score_annonce == y_calcule
        and 0 <= score_annonce <= m
        and symboles_b >= repousse_base_b0
    )
    palets_detruits = m - arbres - souches
    souches_non_converties = souches - conversions_c
    symboles_non_convertis = max(0, symboles_b - conversions_c)
    avant_t5 = (tour <= 4) if (tour_fiable and tour is not None) else None

    if not compte_juste:
        motifs: list[str] = ["compte_discordant"]
        if avant_t5 is True:
            motifs.append("avant_t5")
        return {
            "compte_juste": False,
            "m": m,
            "y_calcule": y_calcule,
            "y_annonce": score_annonce,
            "palets_detruits": palets_detruits,
            "souches_non_converties": souches_non_converties,
            "symboles_non_convertis": symboles_non_convertis,
            "identite_ok": (m - y_calcule == palets_detruits + souches_non_converties),
            "avant_t5": avant_t5,
            "sous_15": None,
            "sur_95": None,
            "motifs_dedupliques": sorted(set(motifs)),
        }

    fl = faits_lr_o1(n, tour if (tour_fiable and tour is not None) else 7, score_annonce)
    motifs_ok: list[str] = []
    if avant_t5 is True:
        motifs_ok.append("avant_t5")
    if fl["sous_15"]:
        motifs_ok.append("sous_15")
    if fl["sur_95"]:
        motifs_ok.append("sur_95")
    return {
        "compte_juste": True,
        "m": m,
        "y_calcule": y_calcule,
        "y_annonce": score_annonce,
        "palets_detruits": palets_detruits,
        "souches_non_converties": souches_non_converties,
        "symboles_non_convertis": symboles_non_convertis,
        "identite_ok": (m - y_calcule == palets_detruits + souches_non_converties),
        "avant_t5": avant_t5,
        "sous_15": fl["sous_15"],
        "sur_95": fl["sur_95"],
        "motifs_dedupliques": sorted(set(motifs_ok)),
    }


def evaluer_rejeu_2_9(
    scores_par_option: Mapping[str, Sequence[int]],
    *,
    menus_futurs_par_option: Mapping[str, Sequence[frozenset[tuple[Any, ...]]]] | None = None,
    suites_par_option: Mapping[str, Sequence[tuple[Any, ...]]] | None = None,
) -> dict[str, Any]:
    """§2.9 : évalue un rejeu P2 sur 3 axes (Arbres, Possibilités, Suites)."""
    opts = sorted(scores_par_option.keys())
    if len(opts) < 2:
        return {"incomplet": True, "motif": "moins_de_2_options"}
    k_lens = {len(scores_par_option[o]) for o in opts}
    if len(k_lens) != 1 or 0 in k_lens:
        return {"incomplet": True, "motif": "avenirs_non_alignes"}
    k = next(iter(k_lens))
    opt_a, opt_b = opts[0], opts[1]
    deltas = [int(scores_par_option[opt_a][i]) - int(scores_par_option[opt_b][i]) for i in range(k)]
    diff_moy = sum(deltas) / k
    diff_abs_moy = sum(abs(d) for d in deltas) / k
    pos = sum(1 for d in deltas if d > 0)
    neg = sum(1 for d in deltas if d < 0)
    inversion = (pos > 0 and neg > 0)

    # Axe Possibilités : différence symétrique des menus futurs à score égal
    menu_distinct = False
    nb_diff_menu = 0
    if menus_futurs_par_option is not None:
        m_a = menus_futurs_par_option.get(opt_a) or ()
        m_b = menus_futurs_par_option.get(opt_b) or ()
        for i in range(min(k, len(m_a), len(m_b))):
            sd = m_a[i] ^ m_b[i]
            if sd:
                menu_distinct = True
                nb_diff_menu += len(sd)

    # Axe Suites : divergence des trajectoires avant Repousse / conversions
    suites_distinctes = False
    if suites_par_option is not None:
        s_a = suites_par_option.get(opt_a) or ()
        s_b = suites_par_option.get(opt_b) or ()
        for i in range(min(k, len(s_a), len(s_b))):
            if s_a[i] != s_b[i]:
                suites_distinctes = True
                break

    return {
        "incomplet": False,
        "options": [opt_a, opt_b],
        "k": k,
        "deltas": deltas,
        "diff_moyenne": diff_moy,
        "diff_absolue_moyenne": diff_abs_moy,
        "signes": {"positifs": pos, "negatifs": neg, "nuls": k - pos - neg},
        "inversion_selon_avenir": inversion,
        "ouverture_possibilites": menu_distinct,
        "nb_menus_differents": nb_diff_menu,
        "suites_distinctes": suites_distinctes,
    }


def evaluer_expositions_2_11(
    *,
    mise_en_jeu_attestee: bool | None,
    construction_ordinaire_attestee: bool | None,
    origine_events: Sequence[str] = (),
) -> dict[str, Any]:
    """§2.11 : double lecture `LR-05` sans jamais remplir une photo seule par zéro."""
    if not origine_events and construction_ordinaire_attestee is None:
        cstr_ord: bool | str = "inconnu"
    elif construction_ordinaire_attestee is not None:
        cstr_ord = bool(construction_ordinaire_attestee)
    else:
        cstr_ord = "ORDINAIRE" in origine_events

    if not origine_events and mise_en_jeu_attestee is None:
        mise_en_jeu: bool | str = "inconnu"
    elif mise_en_jeu_attestee is not None:
        mise_en_jeu = bool(mise_en_jeu_attestee)
    else:
        mise_en_jeu = ("ORDINAIRE" in origine_events) or ("CHEFFE_23" in origine_events)

    return {
        "mise_en_jeu_attestee": mise_en_jeu,
        "construction_ordinaire_attestee": cstr_ord,
        "cheffe_23_presente": ("CHEFFE_23" in origine_events) if origine_events else "inconnu",
    }


def evaluer_trio_2_12(
    y_active: int | None,
    y_muette_connue: int | None,
    y_muette_a_l_insu: int | None,
    *,
    first_divergence_tour: int | None = None,
) -> dict[str, Any]:
    """§2.12 : décomposition signée `V = Y_A - Y_K`, `F = Y_A - Y_I`, `R = Y_I - Y_K` (`V == F + R`)."""
    if y_active is None or y_muette_connue is None or y_muette_a_l_insu is None:
        return {"incomplet": True, "motif": "bras_manquant"}
    v = int(y_active) - int(y_muette_connue)
    f = int(y_active) - int(y_muette_a_l_insu)
    r = int(y_muette_a_l_insu) - int(y_muette_connue)
    return {
        "incomplet": False,
        "V": v,
        "F": f,
        "R": r,
        "identite_ok": (v == f + r),
        "first_divergence_tour": first_divergence_tour,
    }


def suivre_secrets_2_13(tj: TypedJournal) -> dict[str, Any]:
    """§2.13 : chaîne de preuve à 3 états (`Transformation établie`, `Stabilité documentée`, `Indéterminé`)."""
    pioches = 0
    ouv_changes = 0
    ouv_stables = 0
    cascades = 0
    for op, det in zip(tj.operations, tj.parsed_details, strict=False):
        act = str(op.get("action") or "")
        col = op.get("col")
        if act == "PIOCHE_MACHINE_SECRETE":
            pioches += 1
        elif act in CAR4_ACTIONS_CASCADE_INTRA_SECTEUR:
            cascades += 1
        elif col == 0 and (op.get("porteur") or op.get("source_kind")) == "P3_CARTE":
            if "col_avant_1" in det or "col_avant_2" in det:
                for suffix in ("_1", "_2"):
                    ca = det.get(f"col_avant{suffix}")
                    cp = det.get(f"col_apres{suffix}")
                    if ca is not None and cp is not None:
                        if ca != cp:
                            ouv_changes += 1
                        else:
                            ouv_stables += 1
            elif "col_avant" in det and "col_apres" in det:
                if det["col_avant"] != det["col_apres"]:
                    ouv_changes += 1
                else:
                    ouv_stables += 1
            elif "pos_avant" in det and "pos_apres" in det:
                if det["pos_avant"] != det["pos_apres"]:
                    ouv_changes += 1
                else:
                    ouv_stables += 1
    if ouv_changes > 0:
        etat = "Transformation établie"
    elif pioches > 0 and ouv_stables > 0:
        etat = "Stabilité documentée"
    else:
        etat = "Indéterminé"
    return {
        "etat_preuve": etat,
        "pioches": pioches,
        "manoeuvres_ouverture_descriptif": ouv_changes + ouv_stables,
        "cascades_assaut_descriptif": cascades,
        "alerte_car4": False,
    }


def _extract_menu_future(
    tj: TypedJournal, *, start_idx: int = 0
) -> frozenset[tuple[Any, ...]]:
    return frozenset(
        (
            d.get("tour"),
            d.get("seat"),
            d.get("moment") or d.get("context") or d.get("etape") or d.get("phase"),
            d.get("source") or d.get("source_id"),
            d.get("nb_options_legales"),
        )
        for d in tj.decisions[start_idx:]
    )


def _extract_suite(tj: TypedJournal) -> tuple[Any, ...]:
    if not tj.turns:
        return ()
    last = tj.turns[-1]
    return (
        tuple(last.get("arbres_par_secteur") or ()),
        tuple(last.get("souches_par_secteur") or ()),
        tj.result.get("conversions_effectives") if tj.result else None,
        tuple(sorted((tj.result.get("tuiles_etat_final") or {}).items()))
        if (tj.result and isinstance(tj.result.get("tuiles_etat_final"), Mapping))
        else (),
    )


def _ratio_of(tj: TypedJournal) -> float | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    if tj.validation.ratio_exact is not None:
        return tj.validation.ratio_exact
    m = tj.palets_par_secteur * tj.n_players
    y = tj.result.get("score_final")
    return (y / m) if (isinstance(y, int) and m > 0) else None


def _score_of(tj: TypedJournal) -> int | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    y = tj.result.get("score_final")
    return int(y) if isinstance(y, int) and not isinstance(y, bool) else None


def _tour_of(tj: TypedJournal) -> int | None:
    if tj.result is None or not tj.validation.tour_fiable:
        return None
    t = tj.result.get("tour_fin")
    return int(t) if isinstance(t, int) and not isinstance(t, bool) else None


def _selectionner_couple_scenes(
    journaux: Sequence[TypedJournal],
) -> dict[str, Any]:
    """Choisit un couple reproductible scène témoin / contre-scène par clé canonique triée."""
    if not journaux:
        return {"temoin": None, "contre_scene": None}
    elig = [tj for tj in journaux if _ratio_of(tj) is not None]
    if not elig:
        elig = list(journaux)
    # Tri canonique déterministe par ratio puis JSON trié de la référence
    ordered = sorted(
        elig,
        key=lambda tj: (
            _ratio_of(tj) if _ratio_of(tj) is not None else -1.0,
            canonical_json_key(tj.ref_dict),
        ),
    )
    bas = ordered[0]
    haut = ordered[-1]
    return {
        "temoin": {
            "ref": haut.ref_dict,
            "score": _score_of(haut),
            "ratio": _ratio_of(haut),
            "tour_fin": _tour_of(haut),
            "outcome": haut.result.get("outcome") if haut.result else None,
            "rejouable": (haut.scenario_seed is not None and haut.bot_seed is not None),
        },
        "contre_scene": {
            "ref": bas.ref_dict,
            "score": _score_of(bas),
            "ratio": _ratio_of(bas),
            "tour_fin": _tour_of(bas),
            "outcome": bas.result.get("outcome") if bas.result else None,
            "rejouable": (bas.scenario_seed is not None and bas.bot_seed is not None),
        },
    }


def _rendre_markdown_l3(
    par_taille: Mapping[str, dict[str, Any]],
    par_taille_rep: Mapping[str, dict[str, Any]],
    presages: Mapping[str, dict[str, Any]],
    couple: Mapping[str, Any],
    rejeux_eval: Sequence[Mapping[str, Any]],
    trios_eval: Sequence[Mapping[str, Any]],
    nb_cercles_vus: int,
    n_comp: int,
    n_rep: int,
) -> str:
    lines = [
        "# Lecteur 3 — Scènes rejouables et décomposition exacte (Amazonia v1.0)",
        "",
        f"Étalon unique prioritaire : Mode `{ETALON_PRIORITAIRE}` (Départ 1-2, 197 tables / 579 départs Présage).",
        "",
        "## 1. Repères par taille de table (`3J / 4J / 5J / 6J`)",
        "",
        "| Repère | 3J | 4J | 5J | 6J |",
        "| --- | --- | --- | --- | --- |",
        f"| Ratio moyen pondéré (B3/B4/B6) | {format_part_pct(par_taille['3J']['ratio_moy'])} | {format_part_pct(par_taille['4J']['ratio_moy'])} | {format_part_pct(par_taille['5J']['ratio_moy'])} | {format_part_pct(par_taille['6J']['ratio_moy'])} |",
        f"| Colonne repère (B1/B0) | {format_part_pct(par_taille_rep['3J']['ratio_moy'])} | {format_part_pct(par_taille_rep['4J']['ratio_moy'])} | {format_part_pct(par_taille_rep['5J']['ratio_moy'])} | {format_part_pct(par_taille_rep['6J']['ratio_moy'])} |",
        f"| Effectif B3/B4/B6 | {par_taille['3J']['n']} | {par_taille['4J']['n']} | {par_taille['5J']['n']} | {par_taille['6J']['n']} |",
        "",
        "## 2. Présages individuels (`C.5-Presages`, bande 15 %–35 %)",
        "",
        "| Présage | n | T1-T3 | T4 | T5-T6 | Part T1-T6 | Position | Fins T7 | Atteint T7 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for pid in PRESAGES_9:
        p = presages[pid]
        lines.append(
            f"| {pid} | {p['n']} | {p['t1_t3']} | {p['t4']} | {p['t5_t6']} | {format_part_pct(p['part_t1_t6'])} | {p['position_bande']} | {p['fins_t7']} | {p['presage_atteint_tour7']} |"
        )
    tem = couple.get("temoin")
    ctr = couple.get("contre_scene")
    lines.extend(
        [
            "",
            "## 3. Couple scène témoin / contre-scène rejouable",
            "",
            f"- Scène témoin : cercle={tem['ref']['circle_id'] if tem else 'ND'}, taille={tem['ref']['n_players'] if tem else 'ND'}J, tour={tem['tour_fin'] if tem else 'ND'}, ratio={format_part_pct(tem['ratio']) if tem else 'indisponible'}.",
            f"- Contre-scène : cercle={ctr['ref']['circle_id'] if ctr else 'ND'}, taille={ctr['ref']['n_players'] if ctr else 'ND'}J, tour={ctr['tour_fin'] if ctr else 'ND'}, ratio={format_part_pct(ctr['ratio']) if ctr else 'indisponible'}.",
            "",
            "## 4. Rejeux P2, trios P1 et couverture des 197 cercles",
            "",
            f"- Rejeux évalués sur 3 axes (Arbres, Possibilités, Suites) : {len(rejeux_eval)}.",
            f"- Trios P1 signés (`V = F + R`) : {len(trios_eval)}.",
            f"- Cercles couverts : {nb_cercles_vus} sur {len(CERCLES_197)} (B3/B4/B6={n_comp}, B1/B0={n_rep}).",
            "",
            "## 5. Micro-essais humains suggérés",
            "",
            "- Table physique : observer la tension autour des arrêts T4 et des fins T7 avec Présage atteint.",
            "- BGA en direct : vérifier la fluidité des fenêtres simultanées et du rythme de pose.",
            "- BGA en différé : suivre les arrêts séquentiels sans délai de réponse excessif.",
            f"- Fréquence simple de contrôle : {format_frequence_simple(nb_cercles_vus, len(CERCLES_197))}.",
        ]
    )
    md = "\n".join(lines) + "\n"
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte="Lecteur 3")
    return md


def lire(
    lots: Iterable[Mapping[str, Any]] | Mapping[tuple[Any, ...], Iterable[Mapping[str, Any]]],
    *,
    ablations: Iterable[Any] = (),
    rejeux: Iterable[Any] = (),
    equipes: Iterable[Any] = (),
    tirages: int = 200,
    graine: int = 0,
    holdout_mode: str = MODE_EXPLORATION_M2_M3,
    holdout_policy: str = "block",
    strict_details: bool = False,
) -> dict[str, Any]:
    """Fonction pure principale du Lecteur 3 (`Amazonia_Lecteur_v1.md`, §2.1)."""
    del tirages, graine  # paramètres conservés pour signature §2.1 et reproductibilité future
    if isinstance(lots, Mapping):
        filtered: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
        audits: list[dict[str, Any]] = []
        for k, lot in lots.items():
            ret, aud = enforce_seed_holdout(lot, mode=holdout_mode, policy=holdout_policy)
            filtered[k if isinstance(k, tuple) else ("force", str(k))] = ret
            audits.append(aud.to_dict())
        norm_in: Any = filtered
    else:
        ret_j, aud_j = enforce_seed_holdout(lots, mode=holdout_mode, policy=holdout_policy)
        audits = [aud_j.to_dict()]
        norm_in = ret_j

    ab_ret, aud_p1 = enforce_p1_holdout(ablations, mode=holdout_mode, policy=holdout_policy)
    rj_ret, aud_p2 = enforce_p2_holdout(rejeux, mode=holdout_mode, policy=holdout_policy)
    eq_ret, aud_p3 = enforce_p3_holdout(equipes, mode=holdout_mode, policy=holdout_policy)

    journaux, doublons = normalize_lots_input(norm_in, strict_details=strict_details)
    normal, difficile = split_normal_and_difficile(journaux)
    if not normal and not difficile and journaux:
        normal = list(journaux)
    comp = [tj for tj in normal if est_famille_competente(tj.agent_kind)]
    rep = [tj for tj in normal if est_famille_repere(tj.agent_kind)]
    if not comp and not rep and normal:
        comp = list(normal)

    trios_p1: list[TrioP1]
    rejeux_p2: list[RejeuP2]
    paires_p3: list[PaireP3]
    trios_p1, p1_incomp = adapt_p1_ablations(ab_ret, strict_details=strict_details)
    rejeux_p2, p2_incomp = adapt_p2_rejeux(rj_ret, strict_details=strict_details)
    paires_p3, p3_incomp = adapt_p3_equipes(
        eq_ret, auto_pair_journals=normal, strict_details=strict_details
    )

    # Décompositions exactes & doubles lectures LR-05
    decompositions: list[dict[str, Any]] = []
    secrets_resume: Counter[str] = Counter()
    expositions_lr05: list[dict[str, Any]] = []
    fiches_cercles: dict[int, dict[str, Any]] = {}

    for tj in comp:
        if tj.result:
            a_av = tj.result.get("arbres_avant_repousse_par_secteur") or ()
            s_av = tj.result.get("souches_avant_repousse_par_secteur") or ()
            b_rep = tj.result.get("symboles_repousse")
            c_eff = tj.result.get("conversions_effectives")
            y_fin = tj.result.get("score_final")
            if (
                all(isinstance(x, int) for x in a_av)
                and all(isinstance(x, int) for x in s_av)
                and isinstance(b_rep, int)
                and isinstance(c_eff, int)
                and isinstance(y_fin, int)
            ):
                dec = decomposer_decompte_2_4(
                    tj.n_players,
                    _tour_of(tj),
                    sum(a_av),
                    sum(s_av),
                    b_rep,
                    c_eff,
                    y_fin,
                    tour_fiable=tj.validation.tour_fiable,
                    palets_par_secteur=tj.palets_par_secteur,
                )
                decompositions.append({"ref": tj.ref_dict, **dec})
        sec = suivre_secrets_2_13(tj)
        secrets_resume[sec["etat_preuve"]] += 1

        origines = [
            det.get("mode", "")
            for op, det in zip(tj.operations, tj.parsed_details, strict=False)
            if op.get("action") == "ENTREE_EN_JEU_CONSTRUCTION"
        ]
        expositions_lr05.append(
            {
                "ref": tj.ref_dict,
                **evaluer_expositions_2_11(
                    mise_en_jeu_attestee=None,
                    construction_ordinaire_attestee=None,
                    origine_events=origines,
                ),
            }
        )
        if tj.circle_id is not None:
            fc = fiches_cercles.setdefault(
                tj.circle_id,
                {"circle_id": tj.circle_id, "n_players": tj.n_players, "nb_parties": 0, "ratios": []},
            )
            fc["nb_parties"] += 1
            r = _ratio_of(tj)
            if r is not None:
                fc["ratios"].append(r)

    # Rejeux P2 sur 3 axes
    rejeux_eval: list[dict[str, Any]] = []
    for rj in rejeux_p2:
        scores_opt: dict[str, list[int]] = {}
        menus_opt: dict[str, list[frozenset[tuple[Any, ...]]]] = {}
        suites_opt: dict[str, list[tuple[Any, ...]]] = {}
        for ok, seq in rj.branches.items():
            scores_opt[ok] = [int(y) if (y := _score_of(jb)) is not None else 0 for jb in seq]
            menus_opt[ok] = [
                _extract_menu_future(jb, start_idx=rj.decision_idx + 1) for jb in seq
            ]
            suites_opt[ok] = [_extract_suite(jb) for jb in seq]
        rejeux_eval.append(
            {
                "decision_idx": rj.decision_idx,
                **evaluer_rejeu_2_9(
                    scores_opt,
                    menus_futurs_par_option=menus_opt,
                    suites_par_option=suites_opt,
                ),
            }
        )

    # Trios P1 signés V = F + R
    trios_eval: list[dict[str, Any]] = []
    for tr in trios_p1:
        trios_eval.append(
            {
                "tile_id": tr.tile_id,
                **evaluer_trio_2_12(
                    _score_of(tr.active),
                    _score_of(tr.muette_connue),
                    _score_of(tr.muette_a_l_insu),
                    first_divergence_tour=tr.first_divergence_tour,
                ),
            }
        )

    # Paires P3
    equipes_eval = [
        {
            "contraste": p.nom_contraste,
            "delta_ratio": (
                rv - rr
                if (rv := _ratio_of(p.variante)) is not None
                and (rr := _ratio_of(p.reference)) is not None
                else None
            ),
        }
        for p in paires_p3
    ]

    # Tailles & Présages
    par_taille: dict[str, dict[str, Any]] = {}
    par_taille_rep: dict[str, dict[str, Any]] = {}
    for n in TAILLES_TABLE:
        sub = [tj for tj in comp if tj.n_players == n]
        sub_r = [tj for tj in rep if tj.n_players == n]
        par_taille[f"{n}J"] = {"n": len(sub), "ratio_moy": two_stage_weighted_mean(sub, _ratio_of)}
        par_taille_rep[f"{n}J"] = {"n": len(sub_r), "ratio_moy": two_stage_weighted_mean(sub_r, _ratio_of)}

    presages: dict[str, dict[str, Any]] = {}
    lo, hi = BANDE_ARRET_ANTICIPE_PAR_PRESAGE
    for pid in PRESAGES_9:
        sub = [tj for tj in comp if tj.presage_id == pid]
        arrets = [tj for tj in sub if (t := _tour_of(tj)) is not None and t < TOUR_TERME]
        part = (len(arrets) / len(sub)) if sub else None
        if part is None:
            pos = "indisponible"
        elif part < lo:
            pos = "en dessous"
        elif part > hi:
            pos = "au-dessus"
        else:
            pos = "dans la fourchette"
        t7s = [tj for tj in sub if _tour_of(tj) == TOUR_TERME]
        presages[pid] = {
            "n": len(sub),
            "t1_t3": sum(1 for tj in sub if (t := _tour_of(tj)) is not None and t in TOURS_INTERDICTION_ABSOLUE),
            "t4": sum(1 for tj in sub if _tour_of(tj) == TOUR_EXPLOIT_TRES_RARE),
            "t5_t6": sum(1 for tj in sub if (t := _tour_of(tj)) is not None and t in TOURS_FENETRE_NORMALE),
            "part_t1_t6": part,
            "position_bande": pos,
            "fins_t7": len(t7s),
            "presage_atteint_tour7": sum(
                1 for tj in t7s if bool(tj.result and tj.result.get("presage_atteint_tour7"))
            ),
        }

    couple = _selectionner_couple_scenes(comp)
    fiches_out = {
        str(cid): {
            "circle_id": v["circle_id"],
            "n_players": v["n_players"],
            "nb_parties": v["nb_parties"],
            "ratio_moy": (sum(v["ratios"]) / len(v["ratios"])) if v["ratios"] else None,
        }
        for cid, v in sorted(fiches_cercles.items())
    }
    markdown = _rendre_markdown_l3(
        par_taille,
        par_taille_rep,
        presages,
        couple,
        rejeux_eval,
        trios_eval,
        len(fiches_cercles),
        len(comp),
        len(rep),
    )

    result: dict[str, Any] = {
        "lecteur": "lecteur3_scenes",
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
        "doublons_ou_conflits": doublons,
        "par_taille": par_taille,
        "par_taille_reperes": par_taille_rep,
        "presages": presages,
        "decompositions_2_4": decompositions,
        "secrets_2_13": dict(secrets_resume),
        "expositions_lr05": expositions_lr05,
        "rejeux_2_9": rejeux_eval,
        "trios_2_12": trios_eval,
        "equipes_p3": equipes_eval,
        "couple_scenes": couple,
        "fiches_197_cercles": fiches_out,
        "difficile_secondaire_n": len(difficile),
        "micro_essais": {
            "table_physique": "Observer les fins T4, les arrêts Présage T5-T6 et le sentiment autour des fins T7.",
            "bga_direct": "Vérifier la lisibilité des fenêtres simultanées et du rythme de pose.",
            "bga_differe": "Suivre les arrêts séquentiels et la compréhension sans parole.",
        },
        "markdown": markdown,
    }
    verifier_sans_nan(result)
    return result


__all__ = (
    "actives",
    "decomposer_decompte_2_4",
    "enumerer_cercles_2_3",
    "evaluer_expositions_2_11",
    "evaluer_rejeu_2_9",
    "evaluer_trio_2_12",
    "faits_lr_o1",
    "lire",
    "suivre_secrets_2_13",
)
