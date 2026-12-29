"""Constantes d'arbitrages auteur et validateur lexical automatique des 3 Lecteurs v1.0.

Ce module est pur stdlib et indépendant de `engine/`, `bots/` et `campaigns/`.
Il garantit le respect strict de :
- `C.5-PrioriteNormal` (étalon unique prioritaire : Mode Normal, 197 tables / 579 départs Présage),
- `C.5-Presages` (`TOU-3` & `TOU-4.e` : bande 15 % à 35 % par Présage individuel au centre),
- `C.5-Hygiene-CAR4` (`CAR-4` & `LR-O1` : Ouverture et cascades intra-secteur descriptives),
- `ZL-01` (immunité totale des Grandes Cartes),
- Hygiène éditoriale (zéro mot de verdict sur convention C, zéro mot binaire hors citation
  verbatim, zéro jargon technique brut, colonnes `3J / 4J / 5J / 6J` séparées).
"""

from __future__ import annotations

import math
import re
from typing import Any

# --- Paramétrage d'auteur obligatoire ---

ETALON_PRIORITAIRE: str = "NORMAL"
DIFFICULTES_SONDE: tuple[str, ...] = ("NORMAL", "DIFFICILE")

TABLES_PAR_TAILLE: dict[int, int] = {3: 20, 4: 45, 5: 72, 6: 60}
TOTAL_TABLES_NORMAL: int = 197
TOTAL_DEPARTS_PRESAGES_NORMAL: int = 579
TAILLES_TABLE: tuple[int, ...] = (3, 4, 5, 6)
COLONNES_TAILLES: tuple[str, ...] = ("3J", "4J", "5J", "6J")

PRESAGES_EVEIL: frozenset[str] = frozenset({"#01", "#03", "#05", "#13", "#14", "#15"})
PRESAGES_SOMMEIL: frozenset[str] = frozenset({"#19", "#20", "#29"})
PRESAGES_9: tuple[str, ...] = (
    "#01",
    "#03",
    "#05",
    "#13",
    "#14",
    "#15",
    "#19",
    "#20",
    "#29",
)

# C.5-Presages (TOU-3 & TOU-4.e)
BANDE_ARRET_ANTICIPE_PAR_PRESAGE: tuple[float, float] = (0.15, 0.35)
MAJORITE_TOUR7_MIN: float = 0.50
TOURS_INTERDICTION_ABSOLUE: tuple[int, ...] = (1, 2, 3)
TOUR_EXPLOIT_TRES_RARE: int = 4
TOURS_FENETRE_NORMALE: tuple[int, ...] = (5, 6)
TOUR_TERME: int = 7

# LR-O1 (seuils chiffrés d'auteur)
LR_O1_TOUR_MIN: int = 5
LR_O1_RATIO_BAS: float = 0.15
LR_O1_RATIO_HAUT: float = 0.95

# C.5-Hygiene-CAR4
CAR4_ACTIONS_CASCADE_INTRA_SECTEUR: frozenset[str] = frozenset(
    {"DEPLACEMENT_PARCELLE_VIDEE"}
)
DUREES_PASSIVITE_LABELS: tuple[str, ...] = ("1", "2", "3", ">=4")

# ZL-01 & Points ouverts
THEMES_INTERDITS_ZL01: frozenset[str] = frozenset(
    {"portee", "nb_cibles", "ampleur_effet", "originalite", "twist"}
)
POINTS_OUVERTS_4: tuple[str, ...] = ("DEC-1.e", "VER-1.c", "VER-3.d", "LR-O6")

# 12 Arbitrages de l'auteur (export du 2026-12-29 11:06)
ARBITRAGES_12: tuple[dict[str, str], ...] = (
    {
        "id": "ARB-01",
        "pole_gauche": "Tension dramatique",
        "pole_droit": "Sentiment de maîtrise",
        "position": "Refus d'opposer",
    },
    {
        "id": "ARB-02",
        "pole_gauche": "Variété d'une partie à l'autre",
        "pole_droit": "Possibilité de prévoir et de progresser",
        "position": "Variété d'une partie à l'autre prime",
    },
    {
        "id": "ARB-03",
        "pole_gauche": "Simplicité des règles communes",
        "pole_droit": "Richesse des Grandes Cartes",
        "position": "Refus d'opposer",
    },
    {
        "id": "ARB-04",
        "pole_gauche": "Équilibre entre les Peuples",
        "pole_droit": "Personnalité marquée de chaque Peuple",
        "position": "Personnalité marquée de chaque Peuple prime",
    },
    {
        "id": "ARB-05",
        "pole_gauche": "Fidélité à la table physique",
        "pole_droit": "Fluidité en ligne",
        "position": "Fidélité à la table physique prime",
    },
    {
        "id": "ARB-06",
        "pole_gauche": "Accueil de la première partie",
        "pole_droit": "Profondeur pour les habitués",
        "position": "Profondeur pour les habitués prime",
    },
    {
        "id": "ARB-07",
        "pole_gauche": "Fidélité au propos",
        "pole_droit": "Confort de jeu",
        "position": "Refus d'opposer",
    },
    {
        "id": "ARB-08",
        "pole_gauche": "Surprise",
        "pole_droit": "Comprendre pourquoi on obtient ce résultat",
        "position": "Comprendre pourquoi prime",
    },
    {
        "id": "ARB-09",
        "pole_gauche": "Partie resserrée",
        "pole_droit": "Ampleur du récit",
        "position": "Partie resserrée prime",
    },
    {
        "id": "ARB-10",
        "pole_gauche": "Chacun compte autant",
        "pole_droit": "Moments de bravoure individuels",
        "position": "Chacun compte autant prime",
    },
    {
        "id": "ARB-11",
        "pole_gauche": "Toutes les cartes utiles",
        "pole_droit": "Quelques cartes inoubliables",
        "position": "Refus d'opposer",
    },
    {
        "id": "ARB-12",
        "pole_gauche": "Silence et déduction",
        "pole_droit": "Chaleur des échanges autour de la table",
        "position": "Refus d'opposer",
    },
)

# Citations exactes du questionnaire / réponses autorisées entre guillemets français
CITATIONS_QUESTIONNAIRE_AUTORISEES: tuple[str, ...] = (
    "Une même façon de jouer gagne quels que soient les cartes et les Peuples.",
    "La table gagne sans s’être coordonnée.",
    "La table gagne sans s'être coordonnée.",
    "La table perd sans comprendre pourquoi.",
    "La table perd sur un seul coup du sort.",
    "Comprendre pourquoi on a gagné ou perdu",
    "il n’y a pas de défaite il n’y a que des victoires plus ou moins réussies",
    "il n'y a pas de défaite il n'y a que des victoires plus ou moins réussies",
    "attention pas de victoire ou de défaite, un degré de réussite qui doit favoriser la coordination",
    "une belle victoire c'est une victoire où on a le sentiment d'avoir trouvé des bonnes solutions des bonnes stratégies et d'avoir parlé les plus grosses menaces. Une victoire qui me déçoit c'est les extremes : trop d'arbres perdus alors qu'il n'y a pas eu de grosses erreurs, trop d'arbres sauvés sans choix difficiles.",
    "Un degré de réussite",
    "mais en fin de partie, certains arbres sont plus probablement épargnés et d'autres plus probablement menacés",
)

# --- Classification des familles de joueurs simulés ---

FAMILLES_COMPETENTES: tuple[str, ...] = ("B3", "B4", "B6")
FAMILLES_REPERES: tuple[str, ...] = ("B1", "B0")


def famille_de_bot(agent_kind: str | None) -> str:
    """Normalise le nom d'un agent vers sa famille d'analyse (`B3`, `B4`, `B6`, `B1`, `B0`, `MIXTE`, `AUTRE`)."""
    if not agent_kind:
        return "AUTRE"
    k = str(agent_kind).strip().upper()
    if k.startswith("B3"):
        return "B3"
    if k.startswith("B4"):
        return "B4"
    if k.startswith("B6"):
        return "B6"
    if k.startswith("B1"):
        return "B1"
    if k.startswith("B0"):
        return "B0"
    if k == "MIXTE":
        return "MIXTE"
    return "AUTRE"


def budget_b6(agent_kind: str | None) -> str | None:
    """Retourne le budget explicite encodé dans le nom d'un agent B6 (`x1`, `x2`, `x4`), sinon None."""
    if not agent_kind:
        return None
    k = str(agent_kind).strip().upper()
    if k in ("B6_ROLLOUT_X4", "B6_X4"):
        return "x4"
    if k in ("B6_ROLLOUT_X2", "B6_X2"):
        return "x2"
    if k in ("B6_ROLLOUT", "B6_ROLLOUT_X1", "B6_X1"):
        return "x1"
    return None


def est_famille_competente(agent_kind: str | None) -> bool:
    """Vrai pour les familles compétentes `B3`, `B4` et `B6`."""
    return famille_de_bot(agent_kind) in FAMILLES_COMPETENTES


def est_famille_repere(agent_kind: str | None) -> bool:
    """Vrai pour les témoins plancher `B1` et `B0`."""
    return famille_de_bot(agent_kind) in FAMILLES_REPERES


# --- Validateur lexical automatique ---

class HygieneLexicaleError(ValueError):
    """Levée lorsqu'un texte généré viole une règle d'hygiène éditoriale."""


_VERDICT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("conforme", re.compile(r"\bconformes?\b", re.IGNORECASE)),
    ("hors cible", re.compile(r"\bhors[\s-]+cibles?\b", re.IGNORECASE)),
    ("franchi", re.compile(r"\bfranchi(?:e|s|es|r)?\b", re.IGNORECASE)),
    ("validé", re.compile(r"\bvalid(?:é|ée|és|ées|e|er)\b", re.IGNORECASE)),
    ("recalé", re.compile(r"\brecal(?:é|ée|és|ées|e|er)\b", re.IGNORECASE)),
)

_BINAIRE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("taux de victoire", re.compile(r"\btaux\s+de\s+victoires?\b", re.IGNORECASE)),
    ("victoire", re.compile(r"\bvictoires?\b", re.IGNORECASE)),
    ("défaite", re.compile(r"\bd[eé]faites?\b", re.IGNORECASE)),
    ("gagné", re.compile(r"\bgagn(?:é|ée|és|ées|e|ent|er)\b", re.IGNORECASE)),
    ("perdu", re.compile(r"\bperd(?:u|ue|us|ues|ent|re|s)?\b", re.IGNORECASE)),
)

_JARGON_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("p-value", re.compile(r"\bp[\s_-]?values?\b", re.IGNORECASE)),
    ("bootstrap", re.compile(r"\bbootstrap\w*\b", re.IGNORECASE)),
    ("écart-type", re.compile(r"\b[eé]cart[\s-]?types?\b", re.IGNORECASE)),
    ("quantile", re.compile(r"\bquantiles?\b", re.IGNORECASE)),
    ("significatif", re.compile(r"\bsignificati(?:f|fs|ve|ves|vit[eé])\b", re.IGNORECASE)),
    ("IQR", re.compile(r"\biqr\b", re.IGNORECASE)),
    ("Jensen-Shannon", re.compile(r"\bjensen[\s-]?shannon\b", re.IGNORECASE)),
    ("Spearman", re.compile(r"\bspearman\b", re.IGNORECASE)),
)


def _masquer_citations_autorisees(texte: str) -> str:
    """Remplace uniquement les citations exactes entre `« ... »` autorisées par un marqueur neutre."""
    out = texte
    for cit in CITATIONS_QUESTIONNAIRE_AUTORISEES:
        out = out.replace(f"« {cit} »", "« [citation] »")
        out = out.replace(f"«{cit}»", "« [citation] »")
    return out


def valider_constat_convention_c(texte: str) -> list[str]:
    """Vérifie qu'un texte adossé à une convention C ne contient aucun mot de verdict."""
    violations: list[str] = []
    for label, pat in _VERDICT_PATTERNS:
        if pat.search(texte):
            violations.append(f"verdict_interdit_convention_c:{label}")
    return violations


def _a_colonnes_tailles_separees(markdown: str) -> bool:
    for line in markdown.splitlines():
        s = line.strip()
        if not s.startswith("|") or not s.endswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 4:
            continue
        found = set()
        for cell in cells:
            for tag in COLONNES_TAILLES:
                if re.search(rf"\b{tag}\b", cell):
                    found.add(tag)
        if found == set(COLONNES_TAILLES):
            return True
    return False


def detecter_violations_hygiene(
    markdown: str,
    *,
    exiger_colonnes_tailles: bool = True,
) -> list[str]:
    """Retourne la liste des violations lexicales et structurelles détectées."""
    violations: list[str] = []
    propre = _masquer_citations_autorisees(markdown)
    for label, pat in _VERDICT_PATTERNS:
        if pat.search(propre):
            violations.append(f"verdict_interdit:{label}")
    for label, pat in _BINAIRE_PATTERNS:
        if pat.search(propre):
            violations.append(f"mot_binaire_interdit:{label}")
    for label, pat in _JARGON_PATTERNS:
        if pat.search(propre):
            violations.append(f"jargon_interdit:{label}")
    if exiger_colonnes_tailles and not _a_colonnes_tailles_separees(markdown):
        violations.append("colonnes_tailles_manquantes:3J/4J/5J/6J")
    return violations


def valider_hygiene_markdown(
    markdown: str,
    *,
    exiger_colonnes_tailles: bool = True,
    contexte: str = "rapport",
) -> None:
    """Valide strictement un Markdown généré ; lève `HygieneLexicaleError` en cas d'écart."""
    violations = detecter_violations_hygiene(
        markdown, exiger_colonnes_tailles=exiger_colonnes_tailles
    )
    if violations:
        raise HygieneLexicaleError(
            f"{contexte} : violation(s) d'hygiène éditoriale : {', '.join(violations)}"
        )


def format_part_pct(ratio: float | None) -> str:
    """Formate une proportion `[0..1]` en pourcentage français simple, ou `indisponible`."""
    if ratio is None:
        return "indisponible"
    return f"{ratio * 100.0:.1f} %".replace(".", ",")


def format_frequence_simple(k: int, n: int) -> str:
    """Formate un comptage `k` sur `n` en fréquence lisible (`k sur n`, `1 sur m`)."""
    if n <= 0:
        return "non observé (0 partie)"
    if k <= 0:
        return f"0 sur {n} (au plus 1 sur {max(1, round(n / 3))})"
    inv = n / k
    if inv >= 1.5:
        return f"{k} sur {n} (environ 1 sur {inv:.1f})".replace(".", ",")
    return f"{k} sur {n}"


def verifier_sans_nan(obj: Any, chemin: str = "$") -> None:
    """Vérifie récursivement qu'une structure JSON-sérialisable ne contient aucun NaN ni Inf."""
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError(f"Nombre non fini interdit à {chemin} : {obj!r}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            verifier_sans_nan(v, f"{chemin}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            verifier_sans_nan(v, f"{chemin}[{i}]")


def histogramme_durees_passivite(durees: list[int]) -> dict[str, int]:
    """Distribution complète des durées de passivité en 4 classes : `1`, `2`, `3`, `>=4`."""
    hist = {k: 0 for k in DUREES_PASSIVITE_LABELS}
    for d in durees:
        if d <= 0:
            continue
        if d == 1:
            hist["1"] += 1
        elif d == 2:
            hist["2"] += 1
        elif d == 3:
            hist["3"] += 1
        else:
            hist[">=4"] += 1
    return hist


__all__ = (
    "ARBITRAGES_12",
    "BANDE_ARRET_ANTICIPE_PAR_PRESAGE",
    "CAR4_ACTIONS_CASCADE_INTRA_SECTEUR",
    "CITATIONS_QUESTIONNAIRE_AUTORISEES",
    "COLONNES_TAILLES",
    "DIFFICULTES_SONDE",
    "DUREES_PASSIVITE_LABELS",
    "ETALON_PRIORITAIRE",
    "FAMILLES_COMPETENTES",
    "FAMILLES_REPERES",
    "LR_O1_RATIO_BAS",
    "LR_O1_RATIO_HAUT",
    "LR_O1_TOUR_MIN",
    "MAJORITE_TOUR7_MIN",
    "POINTS_OUVERTS_4",
    "PRESAGES_9",
    "PRESAGES_EVEIL",
    "PRESAGES_SOMMEIL",
    "TABLES_PAR_TAILLE",
    "TAILLES_TABLE",
    "THEMES_INTERDITS_ZL01",
    "TOTAL_DEPARTS_PRESAGES_NORMAL",
    "TOTAL_TABLES_NORMAL",
    "TOURS_FENETRE_NORMALE",
    "TOURS_INTERDICTION_ABSOLUE",
    "TOUR_EXPLOIT_TRES_RARE",
    "TOUR_TERME",
    "HygieneLexicaleError",
    "budget_b6",
    "detecter_violations_hygiene",
    "est_famille_competente",
    "est_famille_repere",
    "famille_de_bot",
    "format_frequence_simple",
    "format_part_pct",
    "histogramme_durees_passivite",
    "valider_constat_convention_c",
    "valider_hygiene_markdown",
    "verifier_sans_nan",
)
