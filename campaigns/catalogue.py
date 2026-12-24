"""Catalogue des questions, sujets non mesurables et angles morts des bots.

Les pages `docs/CATALOGUE_DES_QUESTIONS.md` et `docs/ANGLES_MORTS_DES_BOTS.md` sont les seules
listes : ce module les lit. Aucun instrument de mesure n'importe ce module.
"""

from __future__ import annotations

import re
import shlex
from dataclasses import dataclass
from pathlib import Path

from campaigns.registre import sans_accents

RACINE = Path(__file__).resolve().parent.parent
PAGE_CATALOGUE = RACINE / "docs" / "CATALOGUE_DES_QUESTIONS.md"
PAGE_ANGLES_MORTS = RACINE / "docs" / "ANGLES_MORTS_DES_BOTS.md"
_CHAMP = re.compile(r"^- \*\*(.+?) :\*\* (.*)$")
_CHAMPS = ("Commande", "Essai", "Niveau", "Durée", "Unité", "Lire", "Ne dit pas", "Mots")


@dataclass(frozen=True)
class Entree:
    question: str
    commande: str
    commandes: tuple[str, ...]
    essai: tuple[str, ...]
    niveau: str
    duree: str
    unite: str
    lire: str
    ne_dit_pas: str
    mots: tuple[str, ...]

    @property
    def instrument(self) -> str:
        """Premier mot de la commande : le nom de la commande du labo."""
        return self.commande.strip("`").split()[0]


def _sans_code(texte: str) -> str:
    return texte.strip().strip("`")


def entrees(page: Path = PAGE_CATALOGUE) -> list[Entree]:
    """Les questions du catalogue, dans l'ordre de la page."""
    lues: list[Entree] = []
    question: str | None = None
    champs: dict[str, str] = {}

    def clore() -> None:
        if question is None:
            return
        manquants = [c for c in _CHAMPS if c not in champs]
        if manquants:
            raise ValueError(f"Catalogue : « {question} » sans {', '.join(manquants)}")
        premiere = re.search(r"`([^`]+)`", champs["Commande"])
        lues.append(
            Entree(
                question=question,
                commande=premiere.group(1) if premiere else champs["Commande"],
                commandes=tuple(c.split()[0] for c in re.findall(r"`([^`]+)`", champs["Commande"])),
                essai=tuple(shlex.split(_sans_code(champs["Essai"]))),
                niveau=champs["Niveau"],
                duree=champs["Durée"],
                unite=champs["Unité"],
                lire=champs["Lire"],
                ne_dit_pas=champs["Ne dit pas"],
                mots=tuple(m.strip() for m in champs["Mots"].split(",") if m.strip()),
            )
        )

    for ligne in page.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("#"):
            clore()
            question, champs = (ligne[4:].strip(), {}) if ligne.startswith("### ") else (None, {})
            continue
        trouve = _CHAMP.match(ligne)
        if trouve is not None and question is not None:
            champs[trouve.group(1)] = trouve.group(2).strip()
    clore()
    return lues


def _tableau(page: Path, titre: str, colonnes: int) -> list[list[str]]:
    """Lignes du premier tableau qui suit un titre, sans l'en-tête."""
    lignes: list[list[str]] = []
    dedans = False
    for ligne in page.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("#"):
            dedans = titre in ligne if titre else True
            continue
        if not dedans or not ligne.startswith("|"):
            continue
        cellules = [c.strip() for c in ligne.strip().strip("|").split("|")]
        if len(cellules) == colonnes and not set(cellules[0]) <= set("-: ") and cellules[0] != "Mots":
            lignes.append(cellules)
    return lignes


def non_mesurables(page: Path = PAGE_CATALOGUE) -> list[tuple[tuple[str, ...], str]]:
    """Ce que le simulateur ne sait pas mesurer : (mots, raison)."""
    return [
        (tuple(m.strip() for m in mots.split(",") if m.strip()), raison)
        for mots, raison in _tableau(page, "ne sait pas mesurer", 2)
    ]


def angles_morts(page: Path = PAGE_ANGLES_MORTS) -> list[tuple[tuple[str, ...], str, str, str]]:
    """Ce que les bots jouent mal : (mots, angle mort, mesure qui le montre, commande)."""
    return [
        (tuple(m.strip() for m in mots.split(",") if m.strip()), quoi, mesure, commande.strip("`"))
        for mots, quoi, mesure, commande in _tableau(page, "Angles morts", 4)
    ]


def _singulier(mot: str) -> str:
    return mot[:-1] if len(mot) >= 5 and mot.endswith("s") else mot


def _mot_entier(mot: str, texte: str) -> bool:
    fin = "s?" if len(mot) >= 4 and not mot.endswith("s") else ""
    return re.search(rf"(?<!\w){re.escape(mot)}{fin}(?!\w)", texte) is not None


def _touche(mots_de_la_ligne: tuple[str, ...], demande: list[str]) -> bool:
    """Vrai si la demande parle de ce sujet : un de ses mots y figure, ou l'inverse."""
    phrase = sans_accents(" ".join(demande))
    cles = [_singulier(m) for m in re.findall(r"\w+", phrase) if len(m) >= 4]
    for mot in mots_de_la_ligne:
        norme = sans_accents(mot)
        mots_norme = [_singulier(w) for w in re.findall(r"\w+", norme)]
        if _mot_entier(norme, phrase) or any(cle in mots_norme for cle in cles):
            return True
    return False


def avertissements(demande: list[str]) -> list[str]:
    """Ce qu'il faut dire avant tout chiffre : sujet non mesurable, ou angle mort des bots."""
    lignes = [f"Non mesurable : {raison}" for mots, raison in non_mesurables() if _touche(mots, demande)]
    for mots, quoi, mesure, commande in angles_morts():
        if _touche(mots, demande):
            lignes.append(f"Angle mort des bots : {quoi} {mesure} Pour le refaire : {commande}")
    return lignes


def chercher(demande: list[str], page: Path = PAGE_CATALOGUE) -> list[Entree]:
    """Entrées dont la question, la commande ou les mots contiennent tous les mots demandés."""
    cles = [sans_accents(m) for m in demande if m.strip()]
    trouvees = []
    for e in entrees(page):
        index = sans_accents(" ".join((e.question, e.commande, *e.mots)))
        if all(cle in index for cle in cles):
            trouvees.append(e)
    return trouvees


def entree_d_une_commande(commande: str, page: Path = PAGE_CATALOGUE) -> Entree | None:
    """Première entrée du catalogue qui se joue par cette commande du labo."""
    toutes = entrees(page)
    for e in toutes:
        if e.instrument == commande:
            return e
    for e in toutes:
        if commande in e.commandes:
            return e
    return None


def rendre_liste(liste: list[Entree]) -> str:
    return "\n".join(f"{e.question} → {e.commande} ({e.duree})" for e in liste)


def rendre_entree(e: Entree) -> str:
    return "\n".join(
        (
            e.question,
            f"Commande : labo.py {e.commande}",
            f"Niveau : {e.niveau}",
            f"Durée : {e.duree} · Unité : {e.unite}",
            f"Lire : {e.lire}",
            f"Ne dit pas : {e.ne_dit_pas}",
        )
    )
