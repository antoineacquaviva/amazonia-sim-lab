"""Verbes du labo qui ne mesurent rien : catalogue, contrôle des bots, détail d'un fichier, tirs.

Séparé de `scripts/labo.py` pour que les commandes de mesure restent lisibles.
"""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

LIGNES_MAX = 20  # un constat tient en vingt lignes, pied compris, sauf --tout
PISTE = (
    "Piste, pas une mesure : une seule table et peu de paires. "
    "Pour conclure, passe par comparer, sur toutes les tables et avec les deux familles de bots."
)
MESURES = ("comparer", "tuile", "examen", "epreuve", "banc", "chance", "synergies", "apport", "enjeux", "usages", "causes", "banc-d3a", "banc-d3b", "pretir")


def ajouter_parseurs(subs: Any) -> None:
    """Ajoute au labo les verbes catalogue, controle, approfondir et suivre, et l'option --tout."""
    p_cat = subs.add_parser("catalogue", help="Les questions que l'on sait poser, et la commande qui répond à chacune.")
    p_cat.add_argument("mots", nargs="*", help="Mots de la question ; sans mot, toute la liste.")

    p_ctl = subs.add_parser("controle", help="Contrôle des bots : feu vert ou alerte par épreuve, sur un banc commun.")
    p_ctl.add_argument("--source", default=None, help="Banc du registre, par exemple tir-banc-v4-fusion-rc5.")
    p_ctl.add_argument("--fichier", type=Path, default=None, help="Fichier de banc local.")
    p_ctl.add_argument("--hors-ligne", action="store_true", help="Lit la copie locale du registre, sans le rapatrier.")

    p_bou = subs.add_parser("bouge", help="Ce qui a bougé entre deux versions : les écarts qui dépassent leur marge.")
    p_bou.add_argument("--avant", nargs="+", default=None, help="Calculs du registre de l'ancienne version.")
    p_bou.add_argument("--apres", nargs="+", default=None, help="Calculs du registre de la nouvelle version.")
    p_bou.add_argument("--depuis", default=None, help="Commit : rejoue les essais du catalogue sur ce commit et ici.")
    p_bou.add_argument("--tout", action="store_true", help="Tous les écarts, sans limite de lignes.")
    p_bou.add_argument("--hors-ligne", action="store_true", help="Lit la copie locale du registre, sans le rapatrier.")

    p_app = subs.add_parser("approfondir", help="Lance un calcul long sur GitHub : NOM -- commande du labo.")
    p_app.add_argument("--rejouer", action="store_true", help="Même si le registre a déjà cette mesure, à jour.")
    p_app.add_argument("nom", help="Nom du tir : minuscules, chiffres et tirets.")
    p_app.add_argument("reste", nargs=argparse.REMAINDER, help="Après « -- » : la commande du labo à jouer.")

    p_sui = subs.add_parser("suivre", help="Lit le constat d'un calcul lancé par « approfondir ».")
    p_sui.add_argument("nom")
    p_sui.add_argument("--tout", action="store_true", help="Le constat entier, sans limite de lignes.")

    for nom in MESURES:
        subs.choices[nom].add_argument("--tout", action="store_true", help="Le constat entier, sans limite de lignes.")


def raccourcir(commande: str, texte: str, limite: int) -> str:
    """Ramène un constat à `limite` lignes en gardant l'essentiel ; --tout rend le constat entier."""
    lignes = texte.splitlines()
    if len(lignes) <= limite:
        return texte
    if commande == "usages":
        # La répartition Peuple par Peuple est un détail : les privations sont le résultat
        lignes = [x for x in lignes if not x.startswith("  ") and not x.startswith("Par Peuple")]
    elif commande == "examen":
        lignes = [x for x in lignes if not x.rstrip().endswith("SANS_EFFET_NET")]
    if len(lignes) > limite:
        lignes = lignes[: limite - 2] + lignes[-1:]
    retirees = len(texte.splitlines()) - len(lignes)
    return "\n".join((*lignes[:-1], f"… {retirees} ligne(s) de plus : ajoute --tout.", lignes[-1]))


def pied(args: argparse.Namespace, result: dict[str, Any], argv: list[str]) -> str:
    """Dernière ligne d'un constat : niveau de la mesure, réserve, commande qui la rejoue."""
    from campaigns.catalogue import entree_d_une_commande

    if getattr(args, "vm", False):
        niveau = "3 (approfondir)"
    elif getattr(args, "robuste", False):
        niveau = "2 (confirmer)"
    else:
        niveau = "1 (explorer : à confirmer avant de conclure)"
    entree = entree_d_une_commande(args.commande)
    limite = entree.ne_dit_pas.split(". ")[0].rstrip(".") if entree is not None else "rien sur le plaisir ni la clarté"
    limite = limite[0].lower() + limite[1:]
    gardes: list[str] = []
    sauter = False
    for mot in argv:
        if sauter or mot in ("--json", "--tout", "--vm"):
            sauter = False
        elif mot == "--sortie":
            sauter = True
        elif not mot.startswith("--sortie="):
            gardes.append(mot)
    commit = (result.get("tracabilite") or {}).get("commit")
    return (
        f"Niveau {niveau} · Réserve : joueurs simulés ; ne dit pas {limite}"
        f" · Rejeu : labo.py {shlex.join(gardes)} (commit {commit})"
    )


def constat(args: argparse.Namespace, result: dict[str, Any], texte: str, argv: list[str]) -> str:
    """Le constat tel qu'il s'affiche : vingt lignes au plus, et un pied qui dit ce qu'il vaut."""
    if args.commande in ("etude", "explorer", "rejouer"):
        return texte + "\n" + PISTE
    entier = getattr(args, "tout", False) or getattr(args, "vm", False)
    corps = texte if entier else raccourcir(args.commande, texte, LIGNES_MAX - 1)
    return corps + "\n" + pied(args, result, argv)


def resultat_d_une_source(source: str, *, hors_ligne: bool) -> dict[str, Any]:
    """Fichier complet d'un calcul : fichier local, ou source du registre (avec ou sans numéro de fiche)."""
    from scripts import registre as depot

    if Path(source).is_file():
        return json.loads(Path(source).read_text(encoding="utf-8"))
    if not hors_ligne:
        depot._rapatrier(depot.BRANCHE, depot.ROOT)
    texte = depot.lire_fichier_du_registre(f"resultats/{source.split('/')[0]}.json")
    if texte is None:
        raise ValueError(f"Ni fichier local ni source du registre : {source}")
    return json.loads(texte)


def _suggestions_catalogue(mots: list[str], limite: int = 3) -> list[str]:
    """Commandes du catalogue qui répondent aux mots demandés (B6)."""
    from campaigns import catalogue as cat

    if not mots:
        return []
    trouvees = cat.chercher(mots)
    if not trouvees:
        vues: dict[str, cat.Entree] = {}
        for mot in mots:
            for e in cat.chercher([mot]):
                vues.setdefault(e.question, e)
        trouvees = list(vues.values())
    return [f"Pour le mesurer : labo.py {e.commande} ({e.duree})" for e in trouvees[:limite]]


def consulter(args: argparse.Namespace) -> int:
    from campaigns import catalogue
    from campaigns import registre as reg
    from scripts.registre import (
        MARCHE_SANS_CLONE,
        lire_registre_et_provenance,
        reference_locale,
    )

    if args.detail is not None:
        return detail(args)
    avertissements = catalogue.avertissements(args.mots)
    fiches, provenance = lire_registre_et_provenance(rafraichir=not args.hors_ligne)
    if not fiches:
        print(
            "Le registre est vide ou hors d'atteinte (branche « registre » du dépôt). "
            f"Ne rejoue rien pour autant : signale-le, puis suis `{MARCHE_SANS_CLONE}`.",
            file=sys.stderr,
        )
        return 3
    if provenance.alerte:
        # En tête : une copie ancienne ou incomplète ne doit pas passer pour le registre
        print(provenance.en_clair())
    reference = reference_locale()
    if args.fiche is not None:
        trouvee = [f for f in fiches if f["id"] == args.fiche]
        if not trouvee:
            raise ValueError(f"Fiche inconnue : {args.fiche}")
        print(reg.rendre_fiche(trouvee[0], reference))
        return 0
    if not args.mots:
        comptes = {e: sum(1 for f in fiches if reg.etat(f, reference) == e) for e in reg.ETATS}
        print(
            f"Registre : {len(fiches)} mesures ("
            + ", ".join(f"{n} {e}" for e, n in comptes.items())
            + f"). Référence : {reference.nom}.\nDonne un mot du jeu : consulter Tambour, consulter \"#23\" B4_EXPERT."
        )
        if not provenance.alerte:
            print(provenance.en_clair())
        return 0
    avertissements_affiches = avertissements if args.tout else avertissements[:6]
    # Une ligne est gardée pour la provenance du registre : dix lignes au plus en tout
    limite = len(fiches) if args.tout else max(1, 7 - len(avertissements_affiches))
    rendu = reg.rendre_consultation(fiches, args.mots, reference, limite=limite)
    sortie = [*avertissements_affiches, rendu]
    if rendu.startswith("Aucune mesure au registre") and not any(
        a.startswith("Non mesurable") for a in avertissements
    ):
        lignes_prises = len(avertissements_affiches) + len(rendu.splitlines())
        place = 10 - lignes_prises if not args.tout else 3
        if place > 0:
            sortie += _suggestions_catalogue(args.mots, limite=min(2, place))
    if not provenance.alerte:
        sortie.append(provenance.en_clair())
    print("\n".join(sortie))
    return 0


def detail(args: argparse.Namespace) -> int:
    from campaigns import catalogue, lecture

    resultat = resultat_d_une_source(args.detail, hors_ligne=args.hors_ligne)
    inconnues = lecture.rubriques_inconnues(resultat)
    texte = lecture.detail(resultat, args.mots, limite=10**6 if args.tout else LIGNES_MAX - 2)
    lignes = [texte]
    if texte.startswith("Aucun chiffre") and args.mots:
        avertissements = catalogue.avertissements(args.mots)
        lignes = [*avertissements, texte]
        suggestions = _suggestions_catalogue(args.mots, limite=3)
        if suggestions:
            lignes += suggestions
        elif not any(a.startswith("Non mesurable") for a in avertissements):
            lignes.append("Commandes disponibles : labo.py catalogue")
    if inconnues:
        lignes.append(f"Attention : rubriques absentes de docs/LECTURE_DES_RESULTATS.md : {', '.join(inconnues[:8])}")
    lignes.append("Unités et sens : docs/LECTURE_DES_RESULTATS.md")
    if not args.tout:
        corps = "\n".join(lignes).splitlines()
        if len(corps) > LIGNES_MAX:
            corps = [*corps[: LIGNES_MAX - 1], corps[-1]]
        print("\n".join(corps))
    else:
        print("\n".join(lignes))
    return 0


def catalogue(args: argparse.Namespace) -> int:
    from campaigns import catalogue as cat

    avertissements = cat.avertissements(args.mots) if args.mots else []
    trouvees = cat.chercher(args.mots)
    if avertissements:
        print("\n".join(avertissements))
    if not trouvees:
        if not avertissements:
            print("Aucune question du catalogue ne contient ces mots. Liste complète : labo.py catalogue")
        return 0
    if len(trouvees) <= 2:
        print("\n\n".join(cat.rendre_entree(e) for e in trouvees))
    else:
        print(cat.rendre_liste(trouvees))
        print("Détail d'une question : labo.py catalogue MOT")
    return 0


def controle(args: argparse.Namespace) -> int:
    from campaigns import controle as ctl
    from campaigns import registre as reg
    from scripts.registre import lire_registre_et_provenance, reference_locale

    if args.fichier is not None:
        source = str(args.fichier)
    elif args.source is not None:
        source = args.source
    else:
        reference = reference_locale()
        fiches, provenance = lire_registre_et_provenance(rafraichir=not args.hors_ligne)
        if provenance.alerte:
            print(provenance.en_clair())
        a_jour = [
            f
            for f in fiches
            if f["instrument"] == "banc" and reg.etat(f, reference) == "à jour" and f["taille"].get("parties", 0) >= 300
        ]
        if not a_jour:
            print(
                "Aucun banc complet à jour au registre : les bots ou le jeu ont changé depuis le dernier.\n"
                "Joue-en un (18 minutes sur GitHub) : labo.py approfondir banc-NOM -- banc --taille complet"
            )
            return 3
        source = max(a_jour, key=lambda f: f["date"])["source"]["nom"]
    banc = resultat_d_une_source(source, hors_ligne=args.hors_ligne)
    if not str(banc.get("schema", "")).startswith("banc-commun"):
        # Un pré-tir range son banc parmi ses étapes : on le prend là.
        imbriques = [r for _, instrument, r in reg.resultats_imbriques(banc) if instrument == "banc"]
        if not imbriques:
            raise ValueError(f"Aucun banc commun dans : {source}")
        banc = imbriques[0]
    lignes = ctl.controler(banc)
    print(ctl.rendre_controle(banc, lignes, source=source))
    return 1 if any(ligne["etat"] == "ALERTE" for ligne in lignes) else 0


def jouer_les_essais(racine: Path, dossier: Path, nom: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Joue chaque essai du catalogue avec le code de `racine` ; rend ses fiches et les essais manqués.

    Les explorations n'y sont pas : une exploration donne une piste, pas une mesure.
    """
    import subprocess

    from campaigns import catalogue
    from campaigns import registre as reg

    fiches: list[dict[str, Any]] = []
    manques: list[str] = []
    for rang, entree in enumerate(catalogue.entrees()):
        if entree.essai[0] not in reg.INSTRUMENTS:
            continue
        sortie = dossier / f"{nom}-{rang:02d}.json"
        fin = subprocess.run(
            [sys.executable, "scripts/labo.py", *entree.essai, "--sortie", str(sortie)],
            cwd=racine,
            capture_output=True,
            text=True,
            timeout=900,
            check=False,
        )
        if fin.returncode != 0 or not sortie.is_file():
            manques.append(shlex.join(entree.essai))
            continue
        resultat = json.loads(sortie.read_text(encoding="utf-8"))
        nouvelles = reg.construire_fiches(
            resultat, source=nom, date="", commande=list(entree.essai), versions=lambda _instrument: {}
        )
        for fiche in nouvelles:
            fiche["essai"] = shlex.join(entree.essai)
        fiches += nouvelles
    return fiches, manques


def bouge(args: argparse.Namespace) -> int:
    """Rapport « ce qui a bougé » : deux calculs du registre, ou le catalogue rejoué sur deux versions."""
    import subprocess
    import tempfile

    from campaigns import mouvements
    from scripts.registre import lire_registre_et_provenance

    limite = None if args.tout else LIGNES_MAX - 6
    if args.depuis is not None:
        if args.avant or args.apres:
            raise ValueError("--depuis rejoue le catalogue : il ne se combine pas avec --avant et --apres.")
        with tempfile.TemporaryDirectory() as tmp:
            ancien = Path(tmp) / "avant"
            pose = subprocess.run(
                ["git", "worktree", "add", "--detach", str(ancien), args.depuis],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            if pose.returncode != 0:
                raise ValueError(f"Commit introuvable dans ce dépôt : {args.depuis} (essaie « git fetch »).")
            try:
                avant, manques_avant = jouer_les_essais(ancien, Path(tmp), "avant")
                apres, manques_apres = jouer_les_essais(ROOT, Path(tmp), "apres")
            finally:
                subprocess.run(
                    ["git", "worktree", "remove", "--force", str(ancien)], cwd=ROOT, capture_output=True, check=False
                )
        print(mouvements.rendre(mouvements.comparer(avant, apres), args.depuis, "cet arbre de travail", limite=limite))
        for version, manques in ((args.depuis, manques_avant), ("cet arbre de travail", manques_apres)):
            for commande in manques:
                print(f"Essai non joué sur {version} : labo.py {commande}")
        print("Essais du catalogue, à leur plus petite taille : un écart sous sa marge demande un calcul plus long.")
        return 0
    if not args.avant or not args.apres:
        raise ValueError("Donne --avant et --apres (calculs du registre), ou --depuis COMMIT.")
    fiches, provenance = lire_registre_et_provenance(rafraichir=not args.hors_ligne)
    if provenance.alerte:
        print(provenance.en_clair())
    connues = {f["source"]["nom"] for f in fiches}
    for nom in (*args.avant, *args.apres):
        if nom not in connues:
            raise ValueError(f"Calcul inconnu du registre : {nom}")
    avant = [f for f in fiches if f["source"]["nom"] in args.avant]
    apres = [f for f in fiches if f["source"]["nom"] in args.apres]
    print(mouvements.rendre(mouvements.comparer(avant, apres), " + ".join(args.avant), " + ".join(args.apres), limite=limite))
    return 0


def approfondir(args: argparse.Namespace) -> int:
    from scripts import tir

    commande = args.reste[1:] if args.reste[:1] == ["--"] else args.reste
    return tir.main(["demander", *(["--rejouer"] if args.rejouer else []), args.nom, "--", *commande])


def suivre(args: argparse.Namespace) -> int:
    from scripts import tir

    texte = tir.lire(args.nom)
    if texte is None:
        print(f"Pas encore de résultat pour le tir {args.nom!r} (en cours, ou échoué avant d'écrire).")
        return 3
    lignes = texte.rstrip().splitlines()
    if not args.tout and len(lignes) > LIGNES_MAX:
        retirees = len(lignes) - LIGNES_MAX + 1
        lignes = [*lignes[: LIGNES_MAX - 2], f"… {retirees} ligne(s) de plus : ajoute --tout.", lignes[-1]]
    print("\n".join(lignes))
    return 0


VERBES = {"bouge": bouge, "catalogue": catalogue, "controle": controle, "approfondir": approfondir, "suivre": suivre, "consulter": consulter}
