"""Tir à la demande : fait jouer une commande du labo par GitHub Actions (PyPy), puis lit son résultat.

Un tir est une branche `tir/NOM` qui porte un fichier `tirs/demande.json`. La pousser déclenche
`.github/workflows/tir.yml`, qui joue la commande sous PyPy et verse `tirs/resultat.txt` et
`tirs/resultat.json` sur cette même branche. Le résultat est aussi recopié au registre : une fois
la branche rangée par le ménage, `lire` le retrouve là.

    tir.py demander examen-b4 -- examen --bots B4_EXPERT --paires 96 --budget-s 3000
    tir.py lire examen-b4
    tir.py menage --jours 7    (supprime les branches de tir anciennes déjà au registre)
    tir.py executer        (réservé au workflow)
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import platform
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.labo import build_parser
from scripts.labo import main as labo_main

COMMANDES_PERMISES: tuple[str, ...] = (
    "comparer",
    "tuile",
    "examen",
    "epreuve",
    "banc",
    "chance",
    "synergies",
    "apport",
    "enjeux",
    "usages",
    "causes",
    "banc-d3a",
    "banc-d3b",
    "etalonnage-presages",
    "marche2-candidat",
    "pretir",
)
# Ajoutées par le tir lui-même : la demande ne doit pas les fixer
OPTIONS_RESERVEES: tuple[str, ...] = ("--vm", "--json", "--sortie")
DEMANDE = "tirs/demande.json"
RESULTAT_TXT = "tirs/resultat.txt"
RESULTAT_JSON = "tirs/resultat.json"
_NOM = re.compile(r"[a-z0-9][a-z0-9-]{0,40}")
REGISTRE = "registre"
JOURS_DE_GARDE = 7


def valider_nom(nom: str) -> str:
    if not _NOM.fullmatch(nom):
        raise ValueError(f"Nom de tir invalide : {nom!r} (minuscules, chiffres et tirets, 41 caractères au plus)")
    return nom


def valider_commande(argv: list[str]) -> list[str]:
    """Vérifie qu'une demande est bien une commande du labo, sans rien lancer."""
    if not argv or argv[0] not in COMMANDES_PERMISES:
        raise ValueError(f"Un tir joue une commande du labo : {', '.join(COMMANDES_PERMISES)}")
    reservees = [a for a in argv if a.split("=", 1)[0] in OPTIONS_RESERVEES]
    if reservees:
        raise ValueError(f"Options ajoutées par le tir, à retirer de la demande : {reservees}")
    with contextlib.redirect_stderr(io.StringIO()) as err:
        try:
            build_parser().parse_args(argv)
        except SystemExit as exc:
            raise ValueError(f"Commande refusée par le labo : {err.getvalue().strip()}") from exc
    return list(argv)


def _git(*args: str, cwd: Path = ROOT) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def demander(nom: str, argv: list[str], depot: Path = ROOT) -> str:
    """Crée la branche tir/NOM à partir du commit courant, avec la demande, et la pousse."""
    branche = f"tir/{valider_nom(nom)}"
    commande = valider_commande(argv)
    if _git("status", "--porcelain", "--untracked-files=no", cwd=depot):
        print("Attention : des modifications non validées ne feront pas partie du tir.", file=sys.stderr)
    if _git("ls-remote", "--heads", "origin", branche, cwd=depot):
        raise ValueError(f"Le tir {nom!r} existe déjà : choisis un autre nom")
    with tempfile.TemporaryDirectory(prefix="tir-") as tmp:
        arbre = Path(tmp) / "arbre"
        _git("worktree", "add", "--detach", str(arbre), "HEAD", cwd=depot)
        try:
            demande = arbre / DEMANDE
            demande.parent.mkdir(parents=True, exist_ok=True)
            demande.write_text(
                json.dumps({"commande": commande}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            _git("checkout", "-b", branche, cwd=arbre)
            _git("add", "-f", DEMANDE, cwd=arbre)
            _git("commit", "-m", f"tir: demande {nom}", cwd=arbre)
            _git("push", "origin", branche, cwd=arbre)
        finally:
            _git("worktree", "remove", "--force", str(arbre), cwd=depot)
            # La branche locale n'a servi qu'à pousser : le tir vit sur le dépôt distant
            subprocess.run(["git", "branch", "-D", branche], cwd=depot, check=False, capture_output=True)
    return branche


_OPTIONS_TECHNIQUES: frozenset[str] = frozenset(("workers", "vm", "json", "sortie", "tout"))


def normaliser_commande(argv: list[str]) -> str | None:
    """Forme canonique d'une commande du labo : ordre des options et options techniques ignorés."""
    if not argv or argv[0] not in COMMANDES_PERMISES:
        return None
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            ns = vars(build_parser().parse_args(argv))
    except (SystemExit, ValueError):
        return None
    canon = {k: str(v) if isinstance(v, Path) else v for k, v in ns.items() if k not in _OPTIONS_TECHNIQUES}
    return json.dumps(canon, sort_keys=True, ensure_ascii=False)


def deja_au_registre(argv: list[str], depot: Path = ROOT) -> str | None:
    """Si le registre a déjà cette mesure, à jour, rend ses fiches au lieu de la rejouer."""
    from campaigns import registre as reg
    from scripts.registre import lire_registre, reference_locale

    reference = reference_locale(depot)
    fiches = reg.deja_mesure(
        lire_registre(depot),
        valider_commande(argv),
        reference,
        normaliser=normaliser_commande,
    )
    if not fiches:
        return None
    lignes = [f"Déjà mesuré et à jour ({len(fiches)} fiche(s) au registre) : aucun tir lancé."]
    lignes += [reg.ligne_de_fiche(f, reference) for f in fiches[:8]]
    if len(fiches) > 8:
        lignes.append(f"… {len(fiches) - 8} autre(s) : labo.py consulter {fiches[0]['source']['nom']} --tout")
    lignes.append("Pour le rejouer quand même : tir.py demander --rejouer NOM -- …")
    return "\n".join(lignes)


def lire(nom: str, depot: Path = ROOT, fichier: str = RESULTAT_TXT) -> str | None:
    """Retourne le constat d'un tir (ou son résultat complet, avec `fichier`), ou None s'il n'est pas encore versé."""
    nom = valider_nom(nom)
    branche = f"tir/{nom}"
    try:
        _git("fetch", "--quiet", "origin", f"+refs/heads/{branche}:refs/remotes/origin/{branche}", cwd=depot)
        return _git("show", f"origin/{branche}:{fichier}", cwd=depot)
    except subprocess.CalledProcessError:
        pass
    # Branche rangée par le ménage, ou tir en cours : le registre garde les résultats versés
    try:
        _git("fetch", "--quiet", "origin", f"+refs/heads/{REGISTRE}:refs/remotes/origin/{REGISTRE}", cwd=depot)
        return _git("show", f"origin/{REGISTRE}:resultats/tir-{nom}{Path(fichier).suffix}", cwd=depot)
    except subprocess.CalledProcessError:
        return None


def menage(jours: int = JOURS_DE_GARDE, depot: Path = ROOT, maintenant: float | None = None) -> str:
    """Supprime du dépôt distant les branches de tir anciennes dont le résultat est au registre.

    Une branche sans résultat au registre n'est jamais supprimée : elle porte peut-être la seule
    copie d'une mesure. Retourne le compte rendu.
    """
    if jours < 0:
        raise ValueError("--jours ne peut pas être négatif")
    maintenant = time.time() if maintenant is None else maintenant
    tetes = _git("ls-remote", "--heads", "origin", "refs/heads/tir/*", cwd=depot).splitlines()
    branches = sorted(ligne.split("refs/heads/", 1)[1] for ligne in tetes if "refs/heads/" in ligne)
    try:
        _git("fetch", "--quiet", "origin", f"+refs/heads/{REGISTRE}:refs/remotes/origin/{REGISTRE}", cwd=depot)
        verses = set(_git("ls-tree", "--name-only", f"origin/{REGISTRE}", "resultats/", cwd=depot).splitlines())
    except subprocess.CalledProcessError:
        verses = set()
    supprimees: list[str] = []
    recentes: list[str] = []
    sans_fiche: list[str] = []
    for branche in branches:
        source = "tir-" + branche.removeprefix("tir/")
        if not {f"resultats/{source}.txt", f"resultats/{source}.json"} & verses:
            sans_fiche.append(branche)
            continue
        _git("fetch", "--quiet", "--depth", "1", "origin", f"+refs/heads/{branche}:refs/remotes/origin/{branche}", cwd=depot)
        age = maintenant - float(_git("log", "-1", "--format=%ct", f"origin/{branche}", cwd=depot))
        if age < jours * 86400:
            recentes.append(branche)
            continue
        _git("push", "--quiet", "origin", "--delete", branche, cwd=depot)
        supprimees.append(branche)
    bilan = (
        f"Ménage des tirs : {len(supprimees)} branche(s) supprimée(s), {len(recentes)} gardée(s) "
        f"(moins de {jours} jour(s)), {len(sans_fiche)} gardée(s) faute de résultat au registre."
    )
    lignes = [bilan]
    lignes += [f"- supprimée : {b}" for b in supprimees]
    lignes += [f"- sans résultat au registre : {b}" for b in sans_fiche]
    return "\n".join(lignes)


def executer(racine: Path = ROOT, commande_env: str | None = None) -> int:
    """Joue la demande et écrit le constat. Appelé par le workflow, sur la branche du tir."""
    brut = os.environ.get("TIR_COMMANDE", "") if commande_env is None else commande_env
    if brut.strip():
        argv = shlex.split(brut)
    else:
        argv = list(json.loads((racine / DEMANDE).read_text(encoding="utf-8"))["commande"])
    sortie_txt = racine / RESULTAT_TXT
    sortie_txt.parent.mkdir(parents=True, exist_ok=True)
    entete = f"Tir : labo.py {shlex.join(argv)}"
    debut = time.perf_counter()
    tampon = io.StringIO()
    try:
        complet = valider_commande(argv)
        if "--workers" not in complet:
            complet += ["--workers", str(os.cpu_count() or 2)]
        complet += ["--vm", "--sortie", str(racine / RESULTAT_JSON)]
        with contextlib.redirect_stdout(tampon), contextlib.redirect_stderr(tampon):
            code = labo_main(complet)
    except ValueError as exc:
        tampon.write(f"Erreur : {exc}\n")
        code = 2
    pied = (
        f"Machine : {platform.python_implementation()} {platform.python_version()}, "
        f"{os.cpu_count()} cœurs, {time.perf_counter() - debut:.0f} s, code {code}"
    )
    texte = "\n".join((entete, tampon.getvalue().rstrip(), pied)) + "\n"
    sortie_txt.write_text(texte, encoding="utf-8", newline="\n")
    print(texte, end="")
    return code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tir à la demande sur GitHub Actions (PyPy).")
    subs = parser.add_subparsers(dest="action", required=True)
    p_dem = subs.add_parser("demander", help="Pousse une demande de tir : NOM -- commande du labo.")
    p_dem.add_argument(
        "--rejouer",
        action="store_true",
        help="Lance le tir même si le registre a déjà cette mesure, à jour (à placer avant NOM).",
    )
    p_dem.add_argument("nom")
    p_dem.add_argument("commande", nargs=argparse.REMAINDER, help="Après « -- » : arguments de labo.py.")
    p_lire = subs.add_parser("lire", help="Affiche le constat d'un tir terminé.")
    p_lire.add_argument("nom")
    p_men = subs.add_parser("menage", help="Supprime les branches de tir anciennes déjà au registre.")
    p_men.add_argument("--jours", type=int, default=JOURS_DE_GARDE, help="Âge minimal, en jours (7 par défaut).")
    subs.add_parser("executer", help="Réservé au workflow : joue la demande de la branche courante.")
    args = parser.parse_args(argv)
    try:
        if args.action == "executer":
            return executer()
        if args.action == "menage":
            print(menage(args.jours))
            return 0
        if args.action == "lire":
            texte = lire(args.nom)
            if texte is None:
                print(f"Pas encore de résultat pour le tir {args.nom!r} (en cours, ou échoué avant d'écrire).")
                return 3
            print(texte)
            return 0
        commande = args.commande[1:] if args.commande[:1] == ["--"] else args.commande
        if not args.rejouer:
            deja = deja_au_registre(commande)
            if deja:
                print(deja)
                return 0
        branche = demander(args.nom, commande)
        print(f"Tir demandé sur la branche {branche}. Résultat : tir.py lire {args.nom}")
        return 0
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        print(f"Erreur git : {(exc.stderr or '').strip()}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
