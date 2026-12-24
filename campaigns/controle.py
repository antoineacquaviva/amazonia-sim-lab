"""Contrôle des bots : lit un banc commun et rend un feu vert ou une alerte par épreuve.

Les seuils sont dans `docs/CONTROLE_DES_BOTS.md` : les changer ne demande aucune ligne de code.
Aucun instrument de mesure n'importe ce module.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parent.parent
PAGE = RACINE / "docs" / "CONTROLE_DES_BOTS.md"
ATTENTIF, EXPERT, FAMILIAL, HASARD = "B3_ATTENTIF", "B4_EXPERT", "B2_FAMILIAL", "B0_UNIFORME"

Seuil = tuple[str, str, float, str]  # (libellé, « moins de » ou « plus de », valeur, unité)


def seuils(page: Path = PAGE) -> dict[str, Seuil]:
    """Code de l'épreuve -> seuil d'alerte, lu dans le tableau de la page."""
    lus: dict[str, Seuil] = {}
    for ligne in page.read_text(encoding="utf-8").splitlines():
        cellules = [c.strip() for c in ligne.strip().strip("|").split("|")]
        if not ligne.startswith("|") or len(cellules) != 4:
            continue
        code = re.fullmatch(r"`([a-z_]+)`", cellules[3])
        nombre = re.match(r"(-?\d+(?:[.,]\d+)?)\s*(.*)", cellules[2])
        if code is None or nombre is None or cellules[1] not in ("moins de", "plus de"):
            continue
        lus[code.group(1)] = (cellules[0], cellules[1], float(nombre.group(1).replace(",", ".")), nombre.group(2))
    return lus


def _moyenne(o: Any) -> float | None:
    if isinstance(o, dict):
        for cle in ("moyenne", "valeur"):
            if isinstance(o.get(cle), (int, float)):
                return float(o[cle])
    return None


def _ecart_apparie(echelle: dict[str, Any], a: str, b: str) -> tuple[float, tuple[float, float] | None] | None:
    """Score de `a` moins score de `b`, sur les mêmes parties quand le banc les garde."""
    sa, sb = (echelle.get(a) or {}).get("scores"), (echelle.get(b) or {}).get("scores")
    if isinstance(sa, list) and isinstance(sb, list) and len(sa) == len(sb) and len(sa) > 1:
        ecarts = [float(x) - float(y) for x, y in zip(sa, sb)]
        n = len(ecarts)
        moyenne = math.fsum(ecarts) / n
        variance = math.fsum((e - moyenne) ** 2 for e in ecarts) / (n - 1)
        demi = 1.96 * math.sqrt(variance / n)
        return moyenne, (moyenne - demi, moyenne + demi)
    ma, mb = _moyenne((echelle.get(a) or {}).get("score_arbres")), _moyenne((echelle.get(b) or {}).get("score_arbres"))
    if ma is None or mb is None:
        return None
    return ma - mb, None


def mesures_du_banc(banc: dict[str, Any]) -> dict[str, tuple[float, tuple[float, float] | None, str]]:
    """Valeur de chaque épreuve dans un banc : (valeur, intervalle, précision en clair)."""
    echelle = banc.get("echelle") or {}
    vues: dict[str, tuple[float, tuple[float, float] | None, str]] = {}
    ecart = _ecart_apparie(echelle, ATTENTIF, FAMILIAL)
    if ecart is not None:
        vues["attentif_moins_familial"] = (ecart[0], ecart[1], "")
    ecart = _ecart_apparie(echelle, ATTENTIF, EXPERT)
    if ecart is not None:
        signe = "le bot attentif devant" if ecart[0] >= 0 else "le bot expert devant"
        vues["ecart_attentif_expert"] = (abs(ecart[0]), None, signe)
    baties_a = (echelle.get(ATTENTIF) or {}).get("tuile_batie_pct")
    baties_e = (echelle.get(EXPERT) or {}).get("tuile_batie_pct")
    if isinstance(baties_a, dict) and isinstance(baties_e, dict) and baties_a:
        meilleur = {t: max(float(baties_a[t]), float(baties_e.get(t, 0.0))) for t in baties_a}
        tuile = min(meilleur, key=lambda t: (meilleur[t], t))
        vues["tuile_la_moins_batie"] = (meilleur[tuile], None, f"tuile {tuile}")
    bots = (banc.get("epreuve") or {}).get("bots") or {}
    regret_a = _moyenne((bots.get(ATTENTIF) or {}).get("regret_arbres"))
    regret_h = _moyenne((bots.get(HASARD) or {}).get("regret_arbres"))
    if regret_a is not None and regret_h is not None:
        vues["regret_attentif_moins_hasard"] = (regret_a - regret_h, None, f"{regret_a:.2f} contre {regret_h:.2f}")
    return vues


def controler(banc: dict[str, Any], page: Path = PAGE) -> list[dict[str, Any]]:
    """Une ligne par épreuve : valeur, seuil, et « feu vert », « ALERTE » ou « non mesuré »."""
    vues = mesures_du_banc(banc)
    lignes: list[dict[str, Any]] = []
    for code, (libelle, sens, seuil, unite) in seuils(page).items():
        vue = vues.get(code)
        if vue is None:
            lignes.append({"code": code, "libelle": libelle, "etat": "non mesuré", "seuil": seuil, "sens": sens, "unite": unite})
            continue
        valeur, ic, precision = vue
        alerte = valeur < seuil if sens == "moins de" else valeur > seuil
        lignes.append(
            {
                "code": code,
                "libelle": libelle,
                "etat": "ALERTE" if alerte else "feu vert",
                "valeur": valeur,
                "ic95": ic,
                "precision": precision,
                "seuil": seuil,
                "sens": sens,
                "unite": unite,
            }
        )
    return lignes


def rendre_controle(banc: dict[str, Any], lignes: list[dict[str, Any]], *, source: str) -> str:
    alertes = sum(1 for ligne in lignes if ligne["etat"] == "ALERTE")
    non_mesures = sum(1 for ligne in lignes if ligne["etat"] == "non mesuré")
    if alertes:
        bilan = f"{alertes} alerte(s) sur {len(lignes)} épreuves"
    elif non_mesures:
        bilan = f"aucune alerte, {non_mesures} épreuve(s) non mesurée(s)"
    else:
        bilan = f"feu vert sur les {len(lignes)} épreuves"
    sortie = [f"Contrôle des bots sur {source} : {bilan}."]
    for ligne in lignes:
        if ligne["etat"] == "non mesuré":
            sortie.append(f"[non mesuré] {ligne['libelle']} : ce banc ne le donne pas.")
            continue
        ic = ligne.get("ic95")
        marge = f" [{ic[0]:.2f} ; {ic[1]:.2f}]" if ic else ""
        precision = f" ({ligne['precision']})" if ligne.get("precision") else ""
        sortie.append(
            f"[{ligne['etat']}] {ligne['libelle']} : {ligne['valeur']:.2f}{marge}{precision}"
            f" — alerte si {ligne['sens']} {ligne['seuil']:g} {ligne['unite']}"
        )
    temoins = banc.get("temoins") or {}
    if "meme_jeu" in temoins:
        meme = "oui" if temoins["meme_jeu"] else "NON : ce banc n'a pas joué le jeu de référence"
        sortie.append(f"Même jeu que les parties témoins du moteur : {meme}.")
    trace = banc.get("tracabilite") or {}
    sortie.append(f"Banc : taille {banc.get('taille')}, commit {trace.get('commit')}, {trace.get('python')}.")
    return "\n".join(sortie)
