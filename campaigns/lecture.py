"""Lecture des fichiers de résultats : sens et unité de chaque rubrique, extraction d'un détail.

La page `docs/LECTURE_DES_RESULTATS.md` est la source unique : ce module lit ses tableaux.
Une rubrique absente de la page est une erreur, signalée par `rubriques_inconnues`.

Aucun instrument de mesure n'importe ce module.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from campaigns.registre import instrument_d_un_resultat, noms_des_tuiles, sans_accents

RACINE = Path(__file__).resolve().parent.parent
PAGE = RACINE / "docs" / "LECTURE_DES_RESULTATS.md"

# Clés qui sont des données, pas des rubriques : bots, tuiles, Peuples, tailles, tours, bras
_ETIQUETTE = re.compile(r"^(#\d\d(_#\d\d)?|[A-Z0-9_]+( ?(->|>|/|×) ?[A-Za-z0-9_ ]+)*|\d+(\.[A-Z0-9_]+)?|N\d-[A-Z]+)$")
_CLES_D_ESTIMATION = ("valeur", "ecart", "moyenne", "mean")
_LIGNE = re.compile(r"^\|\s*(`[^|]+)\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*$")

Rubrique = tuple[str, str]  # (unité, sens)
Section = tuple[frozenset[str], dict[str, Rubrique]]  # (instruments concernés, rubriques)
_SECTIONS: dict[Path, list[Section]] = {}
_SANS_CHIFFRE = ("groupe", "étiquettes", "liste", "selon la rubrique")


def sections(page: Path = PAGE) -> list[Section]:
    """Tableaux de la page, chacun avec les instruments que nomme son titre (aucun = rubriques communes)."""
    if page not in _SECTIONS:
        lues: list[Section] = []
        instruments: frozenset[str] = frozenset()
        table: dict[str, Rubrique] = {}
        for ligne in page.read_text(encoding="utf-8").splitlines():
            if ligne.startswith("## "):
                if table:
                    lues.append((instruments, table))
                noms = set(re.findall(r"`([a-z]+)`", ligne))
                if ligne.startswith("## Campagne"):
                    noms.add("campagne")
                instruments, table = frozenset(noms), {}
                continue
            trouve = _LIGNE.match(ligne)
            if trouve is None:
                continue
            unite, sens = trouve.group(2).strip(), trouve.group(3).strip()
            for cle in re.findall(r"`([^`]+)`", trouve.group(1)):
                if cle in table:
                    raise ValueError(f"Rubrique décrite deux fois dans la même section de {page.name} : {cle}")
                table[cle] = (unite, sens)
        if table:
            lues.append((instruments, table))
        _SECTIONS[page] = lues
    return _SECTIONS[page]


def rubrique(cle: str, instrument: str | None, page: Path = PAGE) -> Rubrique | None:
    """Sens d'une rubrique : dans la section de son instrument d'abord, puis les communes, puis ailleurs."""
    toutes = sections(page)
    if instrument == "tuile":
        instrument = "comparer"
    for choix in (lambda i: instrument in i, lambda i: not i, lambda i: True):
        for instruments, table in toutes:
            if choix(instruments) and cle in table:
                return table[cle]
    return None


def est_une_etiquette(cle: str) -> bool:
    return _ETIQUETTE.match(cle) is not None


def rubriques_inconnues(resultat: Any, page: Path = PAGE) -> list[str]:
    """Rubriques d'un fichier que la page n'explique pas. Liste vide si tout est décrit."""
    inconnues: set[str] = set()

    def visiter(o: Any, libre: bool, instrument: str | None) -> None:
        if isinstance(o, dict):
            reconnu = instrument_d_un_resultat(o)
            if reconnu is not None:
                # Un résultat complet a toujours ses propres rubriques, où qu'il soit rangé
                instrument, libre = reconnu, False
            for cle, valeur in o.items():
                connue = rubrique(cle, instrument, page)
                if connue is None and not libre and not est_une_etiquette(cle):
                    inconnues.add(cle)
                # Sous un ensemble d'étiquettes, les clés sont des données : elles ne sont pas contrôlées
                visiter(valeur, connue is not None and _genre_et_unite(connue[0])[0] == "étiquettes", instrument)
        elif isinstance(o, list):
            for valeur in o:
                visiter(valeur, False, instrument)

    visiter(resultat, False, None)
    return sorted(inconnues)


def _estimation(o: Any) -> tuple[float, tuple[float, float] | None] | None:
    if not isinstance(o, dict):
        return None
    for cle in _CLES_D_ESTIMATION:
        v = o.get(cle)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            ic = o.get("ic95")
            if ic is None and o.get("ci95_low") is not None and o.get("ci95_high") is not None:
                ic = (o["ci95_low"], o["ci95_high"])
            if isinstance(ic, (list, tuple)) and len(ic) == 2 and all(isinstance(x, (int, float)) for x in ic):
                return float(v), (float(ic[0]), float(ic[1]))
            return float(v), None
    return None


def _est_une_marge(cle: str) -> bool:
    return cle == "ic95" or "ci95" in cle


def _marge_voisine(parent: dict[str, Any], cle: str) -> tuple[float, float] | None:
    """Intervalle rangé à côté de sa valeur : `x_pt` et `x_ci95`, ou `delta_arbres` et `ci95_arbres`."""
    candidates = [cle.rsplit("_", 1)[0] + "_ci95", "ci95_" + cle.split("_", 1)[-1]]
    for voisine in candidates:
        ic = parent.get(voisine)
        if isinstance(ic, (list, tuple)) and len(ic) == 2 and all(isinstance(x, (int, float)) for x in ic):
            return float(ic[0]), float(ic[1])
    return None


Chiffre = tuple[tuple[str, ...], float, "tuple[float, float] | None"]


def chiffres(resultat: Any) -> Iterator[Chiffre]:
    """Tous les chiffres d'un fichier : (chemin, valeur, intervalle). Une estimation compte pour un chiffre."""

    def visiter(o: Any, chemin: tuple[str, ...]) -> Iterator[Chiffre]:
        est = _estimation(o)
        if est is not None:
            yield chemin, est[0], est[1]
            if isinstance(o, dict) and isinstance(o.get("reference"), (int, float)):
                yield (*chemin, "reference"), float(o["reference"]), None
            return
        if isinstance(o, dict):
            for cle, valeur in o.items():
                if _est_une_marge(str(cle)):
                    continue
                if isinstance(valeur, (int, float)) and not isinstance(valeur, bool):
                    yield (*chemin, str(cle)), float(valeur), _marge_voisine(o, str(cle))
                else:
                    yield from visiter(valeur, (*chemin, str(cle)))
        elif isinstance(o, list):
            for i, valeur in enumerate(o):
                yield from visiter(valeur, (*chemin, str(i)))
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            yield chemin, float(o), None

    yield from visiter(resultat, ())


_UNITE_PAR_SUFFIXE = (("_pct_foret", "% de forêt"), ("_pct", "%"), ("_arbres", "arbres"), ("_pt", "points de forêt"))


_NIVEAU_D_UN_ECART = {"points de forêt": "% de forêt", "points de %": "%"}


def _genre_et_unite(colonne: str) -> tuple[str, str]:
    """« étiquettes, par tour » : un ensemble dont chaque valeur est dans cette unité."""
    genre, _, unite = colonne.partition(",")
    return genre.strip(), unite.strip()


def _rubrique_du_chemin(resultat: Any, chemin: tuple[str, ...], page: Path) -> tuple[str, str]:
    """(unité, sens) de la rubrique la plus proche du chiffre, en remontant le chemin."""
    instrument: str | None = None
    trouvee = ("", "")
    membre: tuple[int, tuple[str, str]] | None = None
    noeud = resultat
    for rang, cle in enumerate(chemin):
        if isinstance(noeud, dict):
            instrument = instrument_d_un_resultat(noeud) or instrument
            noeud = noeud.get(cle)
        elif isinstance(noeud, list):
            noeud = noeud[int(cle)]
            continue
        if membre is not None and rang == membre[0]:
            # Clé d'un ensemble qui nomme son unité : c'est une donnée, même si elle porte le nom
            # d'une rubrique décrite ailleurs. L'unité de l'ensemble prévaut.
            trouvee = membre[1]
            continue
        connue = rubrique(cle, instrument, page)
        if connue is None:
            continue
        genre, unite = _genre_et_unite(connue[0])
        if genre not in _SANS_CHIFFRE:
            trouvee = connue
        elif genre in ("étiquettes", "liste"):
            # L'unité d'un ensemble est écrite dans la page (« étiquettes, par tour ») ou dans son nom (« lieux_pct »)
            unite = unite or next((u for suffixe, u in _UNITE_PAR_SUFFIXE if cle.endswith(suffixe)), "")
            if unite or isinstance(noeud, (dict, list)):
                trouvee = (unite, connue[1])
            else:
                # Un chiffre seul sous une étiquette (« reference » dans une estimation) est un niveau,
                # dans l'unité de l'écart qui l'entoure
                trouvee = (_NIVEAU_D_UN_ECART.get(trouvee[0], trouvee[0]), connue[1])
            if unite and genre == "étiquettes":
                membre = (rang + 1, trouvee)
    return trouvee


def _contexte(resultat: Any, chemin: tuple[str, ...]) -> str:
    """Ce qui situe un chiffre pris dans une liste : la tuile, le bot ou le nom de son élément."""
    morceaux: list[str] = []
    noeud = resultat
    for cle in chemin:
        if isinstance(noeud, list):
            noeud = noeud[int(cle)]
            if isinstance(noeud, dict):
                for champ in ("tuile", "tuiles", "nom", "bot", "from", "to", "objectif"):
                    if champ in noeud and not isinstance(noeud[champ], (dict,)):
                        morceaux.append(str(noeud[champ]))
        elif isinstance(noeud, dict):
            noeud = noeud.get(cle)
        else:
            break
    return " ".join(morceaux)


def _avec_noms(texte: str) -> str:
    noms = noms_des_tuiles()
    return re.sub(r"#\d\d", lambda m: f"{m.group(0)} {noms[m.group(0)]}" if m.group(0) in noms else m.group(0), texte)


def detail(resultat: Any, mots: list[str], *, limite: int = 20, page: Path = PAGE) -> str:
    """Chiffres d'un fichier dont le chemin contient tous les mots, chacun avec son unité et son sens."""
    cles = [sans_accents(m) for m in mots if m.strip()]
    lignes: list[str] = []
    total = 0
    for chemin, valeur, ic in chiffres(resultat):
        if chemin and chemin[0] in ("schema_legend", "sampling"):
            continue
        contexte = _contexte(resultat, chemin)
        cherchable = sans_accents(_avec_noms(" ".join(chemin) + " " + contexte))
        if not all(cle in cherchable for cle in cles):
            continue
        total += 1
        if len(lignes) >= limite:
            continue
        unite, sens = _rubrique_du_chemin(resultat, chemin, page)
        marge = f" [{ic[0]:g} ; {ic[1]:g}]" if ic is not None else ""
        situe = f" ({_avec_noms(contexte)})" if contexte else ""
        lignes.append(f"{'/'.join(chemin)}{situe} = {valeur:g}{marge} {unite}".rstrip() + (f" — {sens}" if sens else ""))
    if not total:
        return f"Aucun chiffre pour « {' '.join(mots)} » dans ce fichier."
    if total > limite:
        lignes.append(f"… {total - limite} autre(s) chiffre(s) : ajoute un mot pour préciser.")
    return "\n".join(lignes)
