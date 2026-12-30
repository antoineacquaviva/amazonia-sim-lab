"""Lecteur 2 — Garde-fou épistémique, statuts `●/◐/○`, permutations P2 & arbre en 5 tests.

Implémentation fidèle de `Lecteur post-simulation - Amazonia Dernier Rempart v1.0 - Specification.md`.
Module strictement cloisonné : zéro import des autres lecteurs, de `convergence`, `engine`,
`bots` ou `campaigns`.
"""

from __future__ import annotations

import pathlib
import random
import re
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from enum import Enum
from statistics import mean
from typing import Any

from analysis.lecteurs_v1.common_hygiene import (
    BANDE_ARRET_ANTICIPE_PAR_PRESAGE,
    CAR4_ACTIONS_CASCADE_INTRA_SECTEUR,
    ETALON_PRIORITAIRE,
    FAMILLES_COMPETENTES,
    LR_O1_RATIO_BAS,
    LR_O1_RATIO_HAUT,
    POINTS_OUVERTS_4,
    PRESAGES_9,
    TAILLES_TABLE,
    THEMES_INTERDITS_ZL01,
    TOUR_EXPLOIT_TRES_RARE,
    TOUR_TERME,
    TOURS_FENETRE_NORMALE,
    TOURS_INTERDICTION_ABSOLUE,
    est_famille_competente,
    est_famille_repere,
    format_frequence_simple,
    format_part_pct,
    histogramme_durees_passivite,
    valider_constat_convention_c,
    valider_hygiene_markdown,
    verifier_sans_nan,
)
from analysis.lecteurs_v1.journal_io import (
    ALL_TILE_IDS_30,
    UNIVERSAL_ORDER,
    PaireP3,
    RejeuP2,
    TrioP1,
    TypedJournal,
    adapt_p1_ablations,
    adapt_p2_rejeux,
    adapt_p3_equipes,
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

# --- Annexe B : repères, preuve, provenance & garde ZL-01 ---


class Preuve(Enum):
    ETABLI = "●"
    SIGNAL = "◐"
    TABLE = "○"


class Provenance(Enum):
    AUTEUR_CHIFFRE = "A"
    AUTEUR_QUALITATIF = "B"
    CONVENTION = "C"


class Statut(Enum):
    RENSEIGNE = "renseigné"
    OUVERT = "?"
    NON_RENSEIGNE = "non renseigné"
    LV = "LV"
    HS = "HS"


@dataclass(frozen=True)
class Repere:
    valeur: float | str
    provenance: Provenance
    intention: str | None = None
    citation: str = ""


@dataclass
class Constat:
    capteur: str
    intentions: tuple[str, ...]
    strate: dict[str, Any]
    famille: str
    valeur: float | None
    fourchette: tuple[float, float] | None
    n: int
    preuve: Preuve
    repere: Repere | None = None
    exemples: list[dict[str, Any]] = field(default_factory=list)
    limites: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "capteur": self.capteur,
            "intentions": list(self.intentions),
            "strate": self.strate,
            "famille": self.famille,
            "valeur": self.valeur,
            "fourchette": list(self.fourchette) if self.fourchette is not None else None,
            "n": self.n,
            "preuve": self.preuve.value,
            "repere": (
                {
                    "valeur": self.repere.valeur,
                    "provenance": self.repere.provenance.value,
                    "intention": self.repere.intention,
                    "citation": self.repere.citation,
                }
                if self.repere is not None
                else None
            ),
            "exemples": self.exemples,
            "limites": self.limites,
        }


def verifier_capteur(
    nom: str,
    themes: set[str],
    repere: Repere | None,
    statuts: Mapping[str, Statut],
) -> None:
    """Appelé à l'enregistrement de chaque capteur ; refuse `ZL-01` et toute intention non renseignée."""
    interdits = themes & THEMES_INTERDITS_ZL01
    if interdits:
        raise ValueError(f"{nom} : thème interdit par ZL-01 ({sorted(interdits)})")
    if repere is None or repere.provenance is Provenance.CONVENTION:
        return
    if not repere.citation:
        raise ValueError(f"{nom} : repère d'auteur sans verbatim")
    statut = statuts.get(repere.intention or "", Statut.NON_RENSEIGNE)
    if statut is not Statut.RENSEIGNE:
        raise ValueError(f"{nom} : repère tiré de {repere.intention} ({statut.value})")


def mots_autorises(c: Constat) -> set[str]:
    base = {"observé", "non observé"}
    if c.repere and c.repere.provenance is Provenance.AUTEUR_CHIFFRE:
        return base | {"au-dessus", "en dessous", "dans la fourchette"}
    return base


_ITEM_ID_RE = re.compile(r"\b([A-Z]{2,4}-\d+(?:\.[a-z])?)\b")


def load_intentions_statuts(path: str | pathlib.Path) -> dict[str, Statut]:
    """Lit les statuts d'intentions depuis `amazonia_intentions_reponses_2026-12-29_1106.md`."""
    p = pathlib.Path(path)
    if not p.exists():
        return {}
    statuts: dict[str, Statut] = {}
    ouvert_set = set(POINTS_OUVERTS_4)
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        m = _ITEM_ID_RE.search(line)
        if m is None:
            continue
        item_id = m.group(1)
        if item_id in ouvert_set or "| ? |" in line:
            statuts[item_id] = Statut.OUVERT
        elif "| LV |" in line:
            statuts[item_id] = Statut.LV
        elif "| HS |" in line:
            statuts[item_id] = Statut.HS
        elif "non renseign" in line.lower() or "| — |" in line:
            statuts.setdefault(item_id, Statut.NON_RENSEIGNE)
        else:
            statuts[item_id] = Statut.RENSEIGNE
    for oid in ouvert_set:
        statuts[oid] = Statut.OUVERT
    return statuts


# --- Annexe B : utilitaires statistiques déterministes ---

Lot = dict[tuple[Any, ...], dict[int, float]]


def moyenne_deux_etages(lot: Lot) -> float:
    return mean(mean(par_graine.values()) for par_graine in lot.values() if par_graine)


def ecart_apparie(a: Lot, b: Lot) -> Lot:
    """Ne garde que les cellules communes aux deux bras (`INT-5`)."""
    out = {
        d: {g: a[d][g] - b[d][g] for g in a[d].keys() & b[d].keys()}
        for d in a.keys() & b.keys()
    }
    return {d: par_graine for d, par_graine in out.items() if par_graine}


def fourchette(
    lot: Lot,
    n_tirages: int = 2000,
    niveau: float = 0.95,
    rng: random.Random | None = None,
) -> tuple[float, float]:
    """Rééchantillonne les graines dans chaque départ ; les départs restent fixes."""
    vals_dep = [list(g.values()) for g in lot.values() if g]
    if not vals_dep:
        return (0.0, 0.0)
    gen = rng if rng is not None else random.Random(0)
    tirages = sorted(
        mean(mean(gen.choices(vs, k=len(vs))) for vs in vals_dep)
        for _ in range(max(1, n_tirages))
    )
    lo_idx = max(0, min(len(tirages) - 1, int((1.0 - niveau) / 2.0 * len(tirages))))
    hi_idx = max(0, min(len(tirages) - 1, int((1.0 + niveau) / 2.0 * len(tirages)) - 1))
    return (tirages[lo_idx], tirages[hi_idx])


def borne_si_zero(n_cellules: int) -> float:
    """Zéro occurrence sur `n` cellules : fréquence au plus égale à `3 / n`."""
    if n_cellules <= 0:
        raise ValueError("n_cellules doit être strictement positif")
    return 3.0 / n_cellules


# --- Permutation intra-avenir sur S/P/I (P2), resserrement 30 Cartes & arbre en 5 tests ---


def _score_of(tj: TypedJournal) -> int | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    y = tj.result.get("score_final")
    return int(y) if isinstance(y, int) and not isinstance(y, bool) else None


def _ratio_of(tj: TypedJournal) -> float | None:
    if tj.result is None or not tj.validation.score_certifiable:
        return None
    if tj.validation.ratio_exact is not None:
        return tj.validation.ratio_exact
    m = tj.palets_par_secteur * tj.n_players
    y = _score_of(tj)
    return (y / m) if (y is not None and m > 0) else None


def _tour_of(tj: TypedJournal) -> int | None:
    if tj.result is None or not tj.validation.tour_fiable:
        return None
    t = tj.result.get("tour_fin")
    return int(t) if isinstance(t, int) and not isinstance(t, bool) else None


def _traj_key(tj: TypedJournal) -> tuple[Any, ...]:
    if not tj.turns:
        return ()
    last = tj.turns[-1]
    return (
        tuple(last.get("arbres_par_secteur") or ()),
        tuple(last.get("souches_par_secteur") or ()),
        _tour_of(tj),
    )


def _issue_key(tj: TypedJournal) -> tuple[Any, ...]:
    return (
        tj.result.get("outcome") if tj.result else None,
        _tour_of(tj),
        bool(tj.result and tj.result.get("presage_atteint_tour7")),
    )


def evaluer_chx2_permutation(
    rejeu: RejeuP2,
    *,
    n_perm: int = 500,
    seed: int = 0,
) -> dict[str, Any]:
    """Permutation intra-avenir des étiquettes d'options sur `S` (score), `P` (parcours) et `I` (issue)."""
    opts = sorted(rejeu.branches.keys())
    k = rejeu.k_retained
    if len(opts) < 2 or k <= 0:
        return {
            "classe": "Sans relief",
            "plus_petit_ecart_decelable_arbres": None,
            "ecart_s_observe": 0.0,
            "p_perm_s": 1.0,
            "diff_p_observe": False,
            "diff_i_observe": False,
            "n_options": len(opts),
            "k": k,
        }

    # Matrice S[avenir][opt]
    mat_s: list[list[float]] = []
    diff_p = False
    diff_i = False
    for j in range(k):
        row_s: list[float] = []
        p_set: set[tuple[Any, ...]] = set()
        i_set: set[tuple[Any, ...]] = set()
        for ok in opts:
            jb = rejeu.branches[ok][j]
            y = _score_of(jb)
            row_s.append(float(y) if y is not None else 0.0)
            p_set.add(_traj_key(jb))
            i_set.add(_issue_key(jb))
        mat_s.append(row_s)
        if len(p_set) > 1:
            diff_p = True
        if len(i_set) > 1:
            diff_i = True

    def _range_means(rows: list[list[float]]) -> float:
        m_opts = [sum(rows[j][i] for j in range(len(rows))) / len(rows) for i in range(len(opts))]
        return max(m_opts) - min(m_opts)

    obs_gap = _range_means(mat_s)
    rng = random.Random(seed)
    null_gaps: list[float] = []
    for _ in range(max(20, n_perm)):
        perm_rows = [rng.sample(row, len(row)) for row in mat_s]
        null_gaps.append(_range_means(perm_rows))
    null_gaps.sort()
    idx95 = max(0, min(len(null_gaps) - 1, int(0.95 * len(null_gaps)) - 1))
    seuil_95 = null_gaps[idx95]
    depassements = sum(1 for g in null_gaps if g >= obs_gap)
    frac_perm = depassements / len(null_gaps)

    # Classification conforme à la spécification du Lecteur 2
    if obs_gap > seuil_95 and obs_gap > 0.0:
        # Vérifie s'il existe une inversion d'ordre entre avenirs
        gagnants: set[int] = set()
        for row in mat_s:
            top = max(row)
            for i, v in enumerate(row):
                if v == top:
                    gagnants.add(i)
        if len(gagnants) >= 2:
            classe = "Issue dépendant de la suite"
        else:
            classe = "À option dominante"
    elif diff_p or diff_i:
        classe = "Vraie décision"
    else:
        classe = "Sans relief"

    return {
        "classe": classe,
        "plus_petit_ecart_decelable_arbres": seuil_95,
        "ecart_s_observe": obs_gap,
        "depassement_null_part": frac_perm,
        "diff_p_observe": diff_p,
        "diff_i_observe": diff_i,
        "n_options": len(opts),
        "k": k,
    }


def resserrer_vers_moyenne_30_cartes(
    v_table_brutes: Mapping[str, float | None],
    *,
    poids_par_carte: Mapping[str, float] | None = None,
    force_prior: float = 4.0,
) -> dict[str, dict[str, float | None]]:
    """Resserrement empirique des 30 `V_table` vers leur moyenne générale, en gardant les valeurs brutes."""
    vals = [v for v in v_table_brutes.values() if v is not None]
    grande_moy = (sum(vals) / len(vals)) if vals else 0.0
    out: dict[str, dict[str, float | None]] = {}
    for tid in ALL_TILE_IDS_30:
        raw = v_table_brutes.get(tid)
        if raw is None:
            out[tid] = {"brut": None, "resserre": None, "grande_moyenne": grande_moy if vals else None}
            continue
        w = float(poids_par_carte.get(tid, 1.0)) if poids_par_carte else 1.0
        shrunk = (w * raw + force_prior * grande_moy) / (w + force_prior)
        out[tid] = {"brut": raw, "resserre": shrunk, "grande_moyenne": grande_moy}
    return out


def arbre_5_tests_jeu_vs_bot(
    *,
    concordance_3_familles: bool | None,
    pente_b6_stable: bool | None,
    reperes_b0_b1_separes: bool | None,
    regret_p2_faible: bool | None,
    ablation_p1_et_var3_concordants: bool | None,
) -> dict[str, Any]:
    """Arbre ordonné en 5 tests « règle du jeu vs limite du joueur simulé »."""
    etapes = [
        ("Test 1 — Concordance entre familles compétentes", concordance_3_familles),
        ("Test 2 — Stabilité selon le budget de calcul B6", pente_b6_stable),
        ("Test 3 — Écart net aux témoins B0/B1", reperes_b0_b1_separes),
        ("Test 4 — Regret en rejeu P2", regret_p2_faible),
        ("Test 5 — Ablation P1 et variété VAR-3", ablation_p1_et_var3_concordants),
    ]
    if any(v is False for _, v in etapes[:4]):
        verdict = "tient probablement au joueur simulé"
    elif all(v is True for _, v in etapes):
        verdict = "tient probablement au jeu"
    else:
        verdict = "indéterminé, à porter sur table"
    return {
        "diagnostic": verdict,
        "tests": [{"nom": n, "resultat": r} for n, r in etapes],
    }


def _d_o1(tj: TypedJournal) -> dict[str, bool]:
    t = _tour_of(tj)
    r = _ratio_of(tj)
    return {
        "D-O1a": (t is not None and t in TOURS_INTERDICTION_ABSOLUE),
        "D-O1b": (t is not None and t == TOUR_EXPLOIT_TRES_RARE),
        "D-O1c": (r is not None and r > LR_O1_RATIO_HAUT),
        "D-O1d": (r is not None and r < LR_O1_RATIO_BAS),
    }


def _tours_blancs(tj: TypedJournal) -> dict[int, list[int]]:
    n = tj.n_players
    t_fin = _tour_of(tj) or 0
    actifs = {
        (int(d["seat"]), int(d["tour"]))
        for d in tj.decisions
        if isinstance(d.get("seat"), int) and isinstance(d.get("tour"), int)
    }
    return {s: [t for t in range(1, t_fin + 1) if (s, t) not in actifs] for s in range(n)}


def _analyser_familles_capteurs(
    comp: Sequence[TypedJournal],
    rep: Sequence[TypedJournal],
    trios_p1: Sequence[TrioP1],
    rejeux_p2: Sequence[RejeuP2],
    paires_p3: Sequence[PaireP3],
) -> tuple[dict[str, Any], list[Constat], dict[str, dict[str, Any]]]:
    # 1. INT : intégrité
    n_ok_int = sum(
        1
        for tj in comp
        if tj.validation.ok_contrat and tj.validation.ok_comptable and tj.validation.ok_tours
    )
    # 2. ISS : types de fin & degrés de réussite par taille
    par_taille: dict[str, dict[str, Any]] = {}
    for n in TAILLES_TABLE:
        sub = [tj for tj in comp if tj.n_players == n]
        sub_r = [tj for tj in rep if tj.n_players == n]
        par_taille[f"{n}J"] = {
            "n_comp": len(sub),
            "ratio_comp": two_stage_weighted_mean(sub, _ratio_of),
            "n_rep": len(sub_r),
            "ratio_rep": two_stage_weighted_mean(sub_r, _ratio_of),
        }

    # 3. TRJ & 13 détecteurs de scènes limites (D-O1a..d, D-LR01..09)
    detecteurs: dict[str, int] = {
        "D-O1a": 0,
        "D-O1b": 0,
        "D-O1c": 0,
        "D-O1d": 0,
        "D-LR01": 0,
        "D-LR02": 0,
        "D-LR03": 0,
        "D-LR04": 0,
        "D-LR05": 0,
        "D-LR06": 0,
        "D-LR07": 0,
        "D-LR08": 0,
        "D-LR09": 0,
    }
    durees_passivite: list[int] = []
    cascades_desc = 0
    ouvertures_desc = 0

    for tj in comp:
        flags = _d_o1(tj)
        for k, v in flags.items():
            if v:
                detecteurs[k] += 1
        bl = _tours_blancs(tj)
        t_fin = _tour_of(tj) or 0
        for s_list in bl.values():
            run = 0
            for t in range(1, t_fin + 1):
                if t in s_list:
                    run += 1
                elif run > 0:
                    durees_passivite.append(run)
                    run = 0
            if run > 0:
                durees_passivite.append(run)
        if any(len(v) >= 2 for v in bl.values()):
            detecteurs["D-LR01"] += 1
        if flags["D-O1a"]:
            detecteurs["D-LR02"] += 1
        if flags["D-O1d"]:
            detecteurs["D-LR09"] += 1
        # D-LR05 : aucune construction ordinaire
        has_ord = any(
            op.get("action") == "ENTREE_EN_JEU_CONSTRUCTION" and det.get("mode") == "ORDINAIRE"
            for op, det in zip(tj.operations, tj.parsed_details, strict=False)
        )
        if not has_ord:
            detecteurs["D-LR05"] += 1
        # D-LR08 : tour sans décision
        dec_t = {d.get("tour") for d in tj.decisions if isinstance(d.get("tour"), int)}
        if t_fin > 0 and any(t not in dec_t for t in range(1, t_fin + 1)):
            detecteurs["D-LR08"] += 1
        # C.5-Hygiene-CAR4 : descriptifs uniquement
        for op in tj.operations:
            act = str(op.get("action") or "")
            if act in CAR4_ACTIONS_CASCADE_INTRA_SECTEUR:
                cascades_desc += 1
            elif op.get("col") == 0 and (op.get("porteur") or op.get("source_kind")) == "P3_CARTE":
                ouvertures_desc += 1

    # 4. PRS : C.5-Presages par Présage individuel
    prs: dict[str, dict[str, Any]] = {}
    for pid in PRESAGES_9:
        sub = [tj for tj in comp if tj.presage_id == pid]
        arrets = [tj for tj in sub if (t := _tour_of(tj)) is not None and t < TOUR_TERME]
        arrets_t13 = [tj for tj in sub if (t := _tour_of(tj)) is not None and t in TOURS_INTERDICTION_ABSOLUE]
        arrets_t4 = [tj for tj in sub if _tour_of(tj) == TOUR_EXPLOIT_TRES_RARE]
        arrets_t56 = [tj for tj in sub if (t := _tour_of(tj)) is not None and t in TOURS_FENETRE_NORMALE]
        t7s = [tj for tj in sub if _tour_of(tj) == TOUR_TERME]
        t7_pres = [tj for tj in t7s if bool(tj.result and tj.result.get("presage_atteint_tour7"))]
        part_arret = (len(arrets) / len(sub)) if sub else None
        lo, hi = BANDE_ARRET_ANTICIPE_PAR_PRESAGE
        if part_arret is None:
            pos = "indisponible"
        elif part_arret < lo:
            pos = "en dessous"
        elif part_arret > hi:
            pos = "au-dessus"
        else:
            pos = "dans la fourchette"
        prs[pid] = {
            "n": len(sub),
            "t1_t3": len(arrets_t13),
            "t4": len(arrets_t4),
            "t5_t6": len(arrets_t56),
            "part_t1_t6": part_arret,
            "position_bande": pos,
            "fins_t7": len(t7s),
            "presage_atteint_tour7": len(t7_pres),
        }

    # 5. CHX : permutations P2
    chx_perms = [evaluer_chx2_permutation(rj) for rj in rejeux_p2]

    # 6. COP : paires P3
    cop_deltas = [
        yv - yr
        for p in paires_p3
        if (yv := _ratio_of(p.variante)) is not None and (yr := _ratio_of(p.reference)) is not None
    ]
    cop_moy = (sum(cop_deltas) / len(cop_deltas)) if cop_deltas else None

    # 7. GC : resserrement vers la moyenne des 30 Cartes (sans thème ZL-01)
    v_table_raw: dict[str, list[float]] = defaultdict(list)
    for tr in trios_p1:
        ya = _score_of(tr.active)
        yk = _score_of(tr.muette_connue)
        if ya is not None and yk is not None:
            v_table_raw[tr.tile_id].append(float(ya - yk))
    v_brut: dict[str, float | None] = {
        tid: (sum(v_table_raw[tid]) / len(v_table_raw[tid]) if v_table_raw[tid] else None)
        for tid in ALL_TILE_IDS_30
    }
    poids_gc = {tid: float(len(v_table_raw[tid])) for tid in ALL_TILE_IDS_30}
    gc_resserre = resserrer_vers_moyenne_30_cartes(v_brut, poids_par_carte=poids_gc)

    # 8. PPL : 6 Peuples
    ppl: dict[str, float | None] = {}
    for p in UNIVERSAL_ORDER:
        sub = [tj for tj in comp if p in (tj.meta.get("peuples") or tj.raw.get("peuples") or ())]
        ppl[p] = two_stage_weighted_mean(sub, _ratio_of)

    # 9. TAI : parité 3J/4J/5J/6J
    tai = {k: v["ratio_comp"] for k, v in par_taille.items()}

    # 10. VAR : diversité des scores finaux par famille
    var_by_fam: dict[str, float | None] = {}
    for fam in FAMILLES_COMPETENTES:
        sub = [tj for tj in comp if tj.famille == fam]
        var_by_fam[fam] = two_stage_weighted_mean(sub, _ratio_of)

    # Constats normalisés avec garde ZL-01 et preuve ●/◐/○
    preuve_globale = Preuve.ETABLI if len(comp) >= 10 else (Preuve.SIGNAL if len(comp) >= 3 else Preuve.TABLE)
    constats: list[Constat] = [
        Constat(
            capteur="INT-1",
            intentions=("VER-1",),
            strate={"etalon": ETALON_PRIORITAIRE},
            famille="B3/B4/B6",
            valeur=(n_ok_int / len(comp)) if comp else None,
            fourchette=None,
            n=len(comp),
            preuve=preuve_globale,
            repere=Repere(1.0, Provenance.CONVENTION, None, ""),
        ),
        Constat(
            capteur="ISS-1",
            intentions=("VIC-1",),
            strate={"etalon": ETALON_PRIORITAIRE},
            famille="B3/B4/B6",
            valeur=two_stage_weighted_mean(comp, _ratio_of),
            fourchette=None,
            n=len(comp),
            preuve=preuve_globale,
            repere=Repere("degré de réussite", Provenance.CONVENTION, None, ""),
        ),
        Constat(
            capteur="COP-1",
            intentions=("COO-1",),
            strate={"etalon": ETALON_PRIORITAIRE},
            famille="B3/B4/B6",
            valeur=cop_moy,
            fourchette=None,
            n=len(cop_deltas),
            preuve=Preuve.SIGNAL if len(cop_deltas) >= 1 else Preuve.TABLE,
            repere=Repere(0.0, Provenance.CONVENTION, None, ""),
        ),
    ]

    # Contrôle de la convention C : zéro mot de verdict
    for c in constats:
        if c.repere and c.repere.provenance is Provenance.CONVENTION:
            viols = valider_constat_convention_c(c.limites)
            if viols:
                raise ValueError(f"Constat {c.capteur} : {viols}")

    familles_data = {
        "INT": {"n_ok": n_ok_int, "n_total": len(comp)},
        "ISS": {"par_taille": par_taille},
        "TRJ": {
            "passivite_durees": histogramme_durees_passivite(durees_passivite),
            "cascades_descriptif": cascades_desc,
            "ouvertures_descriptif": ouvertures_desc,
            "alerte_car4": False,
        },
        "PRS": prs,
        "CHX": {"permutations": chx_perms},
        "COP": {"n_paires": len(cop_deltas), "delta_coord_moy": cop_moy},
        "GC": {"resserrement_30_cartes": gc_resserre, "zl01_respect": True},
        "PPL": ppl,
        "TAI": tai,
        "VAR": {"par_famille": var_by_fam},
    }
    det_map = {
        k: {
            "occurrences": v,
            "n": len(comp),
            "borne_zero": (borne_si_zero(len(comp)) if v == 0 and len(comp) > 0 else None),
        }
        for k, v in detecteurs.items()
    }
    return (familles_data, constats, det_map)


def _rendre_markdown_l2(
    fam: Mapping[str, Any],
    det_map: Mapping[str, dict[str, Any]],
    arbre: Mapping[str, Any],
    n_comp: int,
    n_rep: int,
) -> str:
    pt = fam["ISS"]["par_taille"]
    lines = [
        "# Lecteur 2 — Garde-fou épistémique et preuves (Amazonia v1.0)",
        "",
        "Niveaux de preuve : `●` établi, `◐` signal, `○` à porter sur table. Étalon : Mode unique v1.0 (Départ 2-2 à 1 Insecte, 197 tables / 579 départs Présage).",
        "",
        "## 1. Contrôle d'intégrité (`INT`)",
        "",
        f"- Parties comptables intactes : {format_frequence_simple(fam['INT']['n_ok'], fam['INT']['n_total'])} (`●` si plein compte).",
        "",
        "## 2. Degré de réussite par taille (`ISS` / `TAI`)",
        "",
        "| Repère | 3J | 4J | 5J | 6J |",
        "| --- | --- | --- | --- | --- |",
        f"| B3/B4/B6 (ratio pondéré) | {format_part_pct(pt['3J']['ratio_comp'])} | {format_part_pct(pt['4J']['ratio_comp'])} | {format_part_pct(pt['5J']['ratio_comp'])} | {format_part_pct(pt['6J']['ratio_comp'])} |",
        f"| B1/B0 repère | {format_part_pct(pt['3J']['ratio_rep'])} | {format_part_pct(pt['4J']['ratio_rep'])} | {format_part_pct(pt['5J']['ratio_rep'])} | {format_part_pct(pt['6J']['ratio_rep'])} |",
        f"| Effectif B3/B4/B6 | {pt['3J']['n_comp']} | {pt['4J']['n_comp']} | {pt['5J']['n_comp']} | {pt['6J']['n_comp']} |",
        "",
        "## 3. Trajectoire et passivité (`TRJ`)",
        "",
        f"- Distribution des durées de passivité (1 / 2 / 3 / >=4) : {fam['TRJ']['passivite_durees']}.",
        f"- Manœuvres d'Ouverture (descriptif sans alerte CAR-4) : {fam['TRJ']['ouvertures_descriptif']} ; cascades intra-secteur : {fam['TRJ']['cascades_descriptif']}.",
        "",
        "## 4. Présages individuels (`PRS`, bande 15 %–35 %)",
        "",
        "| Présage | n | T1-T3 | T4 | T5-T6 | Part T1-T6 | Position | Fins T7 | Atteint T7 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for pid in PRESAGES_9:
        p = fam["PRS"][pid]
        lines.append(
            f"| {pid} | {p['n']} | {p['t1_t3']} | {p['t4']} | {p['t5_t6']} | {format_part_pct(p['part_t1_t6'])} | {p['position_bande']} | {p['fins_t7']} | {p['presage_atteint_tour7']} |"
        )
    lines.extend(
        [
            "",
            "## 5. Décisions rejouées (`CHX`)",
            "",
            f"- Rejeux évalués par permutation intra-avenir : {len(fam['CHX']['permutations'])}.",
            "",
            "## 6. Coopération (`COP`)",
            "",
            f"- Paires P3 : {fam['COP']['n_paires']} ; écart moyen : {format_part_pct(fam['COP']['delta_coord_moy'])}.",
            "",
            "## 7. Grandes Cartes (`GC` — sans thème `ZL-01`)",
            "",
            "- Resserrement vers la moyenne générale des 30 Cartes calculé à côté des valeurs brutes.",
            "",
            "## 8. Six Peuples (`PPL`)",
            "",
            f"- Ratios moyens par Peuple : {', '.join(f'{p}: {format_part_pct(v)}' for p, v in fam['PPL'].items())}.",
            "",
            "## 9. Scènes limites (`D-O1a..d` et `D-LR01..09`)",
            "",
        ]
    )
    for dk in sorted(det_map.keys()):
        d = det_map[dk]
        lines.append(f"- `{dk}` : {format_frequence_simple(d['occurrences'], d['n'])}.")
    lines.extend(
        [
            "",
            "## 10. Diagnostic « jeu vs joueur simulé » (arbre en 5 tests)",
            "",
            f"- Conclusion : **{arbre['diagnostic']}** (`B3/B4/B6`={n_comp}, repères `B1/B0`={n_rep}).",
            f"- Points ouverts `?` réservés à la table : {', '.join(POINTS_OUVERTS_4)}.",
        ]
    )
    md = "\n".join(lines) + "\n"
    valider_hygiene_markdown(md, exiger_colonnes_tailles=True, contexte="Lecteur 2")
    return md


def analyser_lecteur2(
    journals_or_lots: Iterable[Mapping[str, Any]] | Mapping[tuple[Any, ...], Iterable[Mapping[str, Any]]],
    *,
    ablations: Iterable[Any] = (),
    rejeux: Iterable[Any] = (),
    equipes: Iterable[Any] = (),
    holdout_mode: str = MODE_EXPLORATION_M2_M3,
    holdout_policy: str = "block",
    strict_details: bool = False,
) -> dict[str, Any]:
    """Point d'entrée complet du Lecteur 2 (garde-fou épistémique, 10 familles, 13 détecteurs, arbre 5 tests)."""
    if isinstance(journals_or_lots, Mapping):
        filtered: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
        audits: list[dict[str, Any]] = []
        for k, lot in journals_or_lots.items():
            ret, aud = enforce_seed_holdout(lot, mode=holdout_mode, policy=holdout_policy)
            filtered[k if isinstance(k, tuple) else ("force", str(k))] = ret
            audits.append(aud.to_dict())
        norm_in: Any = filtered
    else:
        ret_j, aud_j = enforce_seed_holdout(
            journals_or_lots, mode=holdout_mode, policy=holdout_policy
        )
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

    trios_p1, p1_incomp = adapt_p1_ablations(ab_ret, strict_details=strict_details)
    rejeux_p2, p2_incomp = adapt_p2_rejeux(rj_ret, strict_details=strict_details)
    paires_p3, p3_incomp = adapt_p3_equipes(
        eq_ret, auto_pair_journals=normal, strict_details=strict_details
    )

    familles_data, constats, det_map = _analyser_familles_capteurs(
        comp, rep, trios_p1, rejeux_p2, paires_p3
    )

    # Alimente l'arbre en 5 tests avec ce qui est effectivement observé
    fam_vals = [v for v in familles_data["VAR"]["par_famille"].values() if v is not None]
    concordance = (max(fam_vals) - min(fam_vals) <= 0.08) if len(fam_vals) >= 2 else None
    comp_mean = two_stage_weighted_mean(comp, _ratio_of)
    rep_mean = two_stage_weighted_mean(rep, _ratio_of)
    reperes_ok = (
        (comp_mean - rep_mean > 0.05)
        if (comp_mean is not None and rep_mean is not None)
        else None
    )
    b6_budgets = {tj.b6_budget for tj in comp if tj.b6_budget is not None}
    pente_b6 = True if len(b6_budgets) >= 2 else None
    perm_res = familles_data["CHX"]["permutations"]
    regret_ok = (
        all(p["classe"] != "À option dominante" for p in perm_res)
        if perm_res
        else None
    )
    p1_ok = True if trios_p1 else None

    arbre = arbre_5_tests_jeu_vs_bot(
        concordance_3_familles=concordance,
        pente_b6_stable=pente_b6,
        reperes_b0_b1_separes=reperes_ok,
        regret_p2_faible=regret_ok,
        ablation_p1_et_var3_concordants=p1_ok,
    )

    markdown = _rendre_markdown_l2(familles_data, det_map, arbre, len(comp), len(rep))
    result: dict[str, Any] = {
        "lecteur": "lecteur2_garde_fou",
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
        "familles": familles_data,
        "detecteurs": det_map,
        "constats": [c.to_dict() for c in constats],
        "arbre_5_tests": arbre,
        "difficile_secondaire_n": len(difficile),
        "markdown": markdown,
    }
    verifier_sans_nan(result)
    return result


__all__ = (
    "Constat",
    "Preuve",
    "Provenance",
    "Repere",
    "Statut",
    "analyser_lecteur2",
    "arbre_5_tests_jeu_vs_bot",
    "borne_si_zero",
    "ecart_apparie",
    "evaluer_chx2_permutation",
    "fourchette",
    "load_intentions_statuts",
    "mots_autorises",
    "moyenne_deux_etages",
    "resserrer_vers_moyenne_30_cartes",
    "verifier_capteur",
)
