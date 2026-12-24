"""Rapport « ce qui a bougé » entre deux versions (exigence E4 du cahier des charges).

Deux listes de fiches, une par version. Une mesure se reconnaît à son instrument, son libellé, ses bots
et son unité (et, quand le catalogue est rejoué, à l'essai qui l'a donnée). Elle « a bougé » quand l'écart entre les deux versions dépasse sa marge : la marge de
l'écart entre deux estimations indépendantes, soit la racine de la somme des carrés des deux
demi-intervalles à 95 %.

Ce module ne joue aucune partie et aucun instrument ne l'importe : il ne change l'empreinte d'aucune mesure.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any

Identite = tuple[str, str, tuple[str, ...], str, str]


@dataclass(frozen=True)
class Mouvement:
    """Une même mesure dans les deux versions."""

    instrument: str
    libelle: str
    bots: tuple[str, ...]
    unite: str
    avant: float
    apres: float
    marge: float | None  # None : l'une des deux versions ne donne pas d'intervalle

    @property
    def ecart(self) -> float:
        return self.apres - self.avant

    @property
    def depasse(self) -> bool:
        return self.marge is not None and abs(self.ecart) > self.marge

    @property
    def poids(self) -> float:
        """L'écart rapporté à sa marge : ce qui a le plus sûrement bougé vient en tête."""
        if self.marge is None:
            return 0.0
        return abs(self.ecart) / self.marge if self.marge > 0.0 else math.inf


@dataclass
class Bilan:
    """Ce que donne la comparaison de deux versions."""

    comparees: int = 0
    identiques: int = 0
    depassent: list[Mouvement] = field(default_factory=list)
    sous_la_marge: list[Mouvement] = field(default_factory=list)
    sans_marge: list[Mouvement] = field(default_factory=list)
    seulement_avant: int = 0
    seulement_apres: int = 0
    ambigues: int = 0

    @property
    def vide(self) -> bool:
        """Rien n'a bougé : toutes les mesures comparées sont identiques."""
        return not (self.depassent or self.sous_la_marge or self.sans_marge)


def identite(fiche: dict[str, Any]) -> Identite:
    resultat = fiche.get("resultat") or {}
    return (
        str(fiche.get("instrument", "")),
        str(fiche.get("libelle", "")),
        tuple(fiche.get("bots") or ()),
        str(resultat.get("unite", "")),
        # Quand le catalogue est rejoué, deux essais peuvent donner le même libellé sur des tables différentes
        str(fiche.get("essai", "")),
    )


def _valeur(fiche: dict[str, Any]) -> float | None:
    valeur = (fiche.get("resultat") or {}).get("valeur")
    return float(valeur) if isinstance(valeur, (int, float)) and not isinstance(valeur, bool) else None


def _demi_intervalle(fiche: dict[str, Any]) -> float | None:
    ic = (fiche.get("resultat") or {}).get("ic95")
    if not isinstance(ic, (list, tuple)) or len(ic) != 2 or any(not isinstance(b, (int, float)) for b in ic):
        return None
    return 0.5 * abs(float(ic[1]) - float(ic[0]))


def _par_identite(fiches: list[dict[str, Any]]) -> tuple[dict[Identite, dict[str, Any]], set[Identite]]:
    """Une fiche par mesure. Une mesure recopiée à l'identique compte une fois ; deux valeurs
    différentes sous la même identité la rendent ambiguë, et elle n'est pas comparée."""
    vues: dict[Identite, dict[str, Any]] = {}
    ambigues: set[Identite] = set()
    for fiche in fiches:
        if _valeur(fiche) is None:
            continue
        cle = identite(fiche)
        deja = vues.setdefault(cle, fiche)
        if deja is not fiche and json.dumps(deja.get("resultat"), sort_keys=True) != json.dumps(
            fiche.get("resultat"), sort_keys=True
        ):
            ambigues.add(cle)
    return {cle: f for cle, f in vues.items() if cle not in ambigues}, ambigues


def comparer(avant: list[dict[str, Any]], apres: list[dict[str, Any]]) -> Bilan:
    """Compare, mesure par mesure, les fiches de deux versions."""
    a, ambigues_a = _par_identite(avant)
    b, ambigues_b = _par_identite(apres)
    ambigues = ambigues_a | ambigues_b
    bilan = Bilan(ambigues=len(ambigues))
    bilan.seulement_avant = sum(1 for cle in a if cle not in b and cle not in ambigues)
    bilan.seulement_apres = sum(1 for cle in b if cle not in a and cle not in ambigues)
    for cle in sorted(cle for cle in a if cle in b):
        v_avant, v_apres = _valeur(a[cle]), _valeur(b[cle])
        assert v_avant is not None and v_apres is not None
        bilan.comparees += 1
        if v_avant == v_apres:
            bilan.identiques += 1
            continue
        h_avant, h_apres = _demi_intervalle(a[cle]), _demi_intervalle(b[cle])
        marge = None if h_avant is None or h_apres is None else math.hypot(h_avant, h_apres)
        mouvement = Mouvement(cle[0], cle[1], cle[2], cle[3], v_avant, v_apres, marge)
        if marge is None:
            bilan.sans_marge.append(mouvement)
        elif mouvement.depasse:
            bilan.depassent.append(mouvement)
        else:
            bilan.sous_la_marge.append(mouvement)
    bilan.depassent.sort(key=lambda m: (-m.poids, m.instrument, m.libelle))
    bilan.sous_la_marge.sort(key=lambda m: (-m.poids, m.instrument, m.libelle))
    bilan.sans_marge.sort(key=lambda m: (-abs(m.ecart), m.instrument, m.libelle))
    return bilan


def _nombre(valeur: float) -> str:
    return f"{valeur:+.2f}"


def _ligne(m: Mouvement) -> str:
    bots = f" · {' / '.join(m.bots)}" if m.bots else ""
    marge = f", marge ±{m.marge:.2f}" if m.marge is not None else ", sans marge"
    unite = f" {m.unite}" if m.unite else ""
    return f"- {m.libelle}{bots} : {m.avant:.2f} → {m.apres:.2f}{unite} (écart {_nombre(m.ecart)}{marge})"


def rendre(bilan: Bilan, avant: str, apres: str, *, limite: int | None = 12) -> str:
    """Le rapport en clair. `limite` borne la liste des écarts ; None la donne entière."""
    if bilan.comparees == 0:
        return (
            f"Ce qui a bougé de {avant} à {apres} : aucune mesure commune aux deux versions "
            f"({bilan.seulement_avant} d'un côté, {bilan.seulement_apres} de l'autre)."
        )
    if bilan.vide:
        lignes = [f"Rien n'a bougé de {avant} à {apres} : {bilan.comparees} mesures comparées, toutes identiques."]
    else:
        titre = f"Ce qui a bougé de {avant} à {apres} : {bilan.comparees} mesures comparées"
        lignes = [f"{titre}, {len(bilan.depassent)} dépassent leur marge."]
        montrees = bilan.depassent if limite is None else bilan.depassent[:limite]
        lignes += [_ligne(m) for m in montrees]
        if len(montrees) < len(bilan.depassent):
            lignes.append(f"  … et {len(bilan.depassent) - len(montrees)} autres (--tout).")
        reste = [f"{bilan.identiques} identiques"]
        if bilan.sous_la_marge:
            reste.append(f"{len(bilan.sous_la_marge)} ont changé sans dépasser leur marge")
        if bilan.sans_marge:
            reste.append(f"{len(bilan.sans_marge)} ont changé sans marge pour en juger (mesures descriptives)")
        lignes.append("Le reste : " + ", ".join(reste) + ".")
        if limite is None:
            lignes += [_ligne(m) for m in bilan.sous_la_marge + bilan.sans_marge]
    absentes = []
    if bilan.seulement_avant:
        absentes.append(f"{bilan.seulement_avant} seulement dans {avant}")
    if bilan.seulement_apres:
        absentes.append(f"{bilan.seulement_apres} seulement dans {apres}")
    if bilan.ambigues:
        absentes.append(f"{bilan.ambigues} ambiguës (plusieurs valeurs sous le même libellé)")
    if absentes:
        lignes.append("Non comparées : " + ", ".join(absentes) + ".")
    return "\n".join(lignes)
