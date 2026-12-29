"""Registre des mesures : dépôt des fiches sur la branche `registre`, import, sommaire.

    registre.py deposer-tir NOM          (réservé au workflow : verse le tir de la branche courante)
    registre.py importer-tirs            verse les tirs passés (branches tir/*) qui n'y sont pas encore
    registre.py importer FICHIER --nom campagne-full-2026-12-24
    registre.py sommaire                 réécrit SOMMAIRE.md
    registre.py sommaire --vers FICHIER  écrit le sommaire dans un fichier, sans toucher au registre
    registre.py equivalence --de A --a B --raison … --preuve …   déclare qu'une retouche ne change aucune mesure
    registre.py empreintes [INSTRUMENT]  les trois empreintes de l'arbre de travail

La branche `registre` ne contient que des fichiers ajoutés, jamais réécrits :
`fiches/<source>.jsonl` (une fiche par ligne), `resultats/<source>.json` (le fichier complet)
et `resultats/<source>.txt` (le constat). `SOMMAIRE.md` est recalculé à chaque dépôt.
Pour lire le registre : `scripts/labo.py consulter MOT`.
"""

from __future__ import annotations

import argparse
import atexit
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns import registre as reg
from campaigns.stats import compute_engine_bots_sha256

BRANCHE = "registre"
MARCHE_SANS_CLONE = "docs/REGISTRE_SANS_CLONE.md"
DISTANT = "origin"
ATTENTE_S = 3.0  # entre deux essais de dépôt, quand un autre calcul vient de pousser
_CHEMINS_D_EMPREINTE = (
    "engine",
    "bots",
    "campaigns",
    "contracts",
    "docs/lecteurs_v1",
    "tests/temoins_rc5.json",
    "tests/temoins_v1_candidat.json",
)
_LISEZ_MOI = """# Registre des mesures

Cette branche est le sommaire de toutes les mesures du simulateur. Le code l'écrit ; personne ne la modifie à la main.

- `SOMMAIRE.md` : toutes les mesures, les plus récentes d'abord, avec leur état.
- `fiches/` : une ligne par mesure (question, résultat, marge, taille, version du jeu).
- `resultats/` : le fichier complet de chaque calcul, auquel chaque fiche renvoie.

Rien n'est jamais réécrit : une mesure périmée reste, datée. Son état (à jour, à rejouer, historique) se calcule à la lecture.

Pour interroger le registre depuis le dépôt : `uv run python scripts/labo.py consulter Tambour`.
"""


def _git(*args: str, cwd: Path = ROOT, check: bool = True) -> str:
    fait = subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True)
    return fait.stdout.strip()


def _git_octets(*args: str, cwd: Path = ROOT) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def _rapatrier(ref: str, depot: Path, distant: str = DISTANT) -> bool:
    """Met à jour refs/remotes/<distant>/<ref>. Faux si la branche n'existe pas ou si le réseau manque."""
    cible = f"+refs/heads/{ref}:refs/remotes/{distant}/{ref}"
    # Dans un clone superficiel (le workflow), ne rapatrier que le dernier commit de la branche
    superficiel = _git("rev-parse", "--is-shallow-repository", cwd=depot, check=False) == "true"
    profondeur = ["--depth=1"] if superficiel else []
    fait = subprocess.run(["git", "fetch", "--quiet", *profondeur, distant, cible], cwd=depot, capture_output=True, text=True, check=False)
    return fait.returncode == 0


def _existe(ref: str, depot: Path) -> bool:
    fait = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], cwd=depot, capture_output=True, check=False)
    return fait.returncode == 0


# ------------------------------------------------------------ arbres et empreintes

_ARBRES: dict[tuple[str, str], Path | None] = {}
_TEMPORAIRES: list[str] = []


@atexit.register
def _menage() -> None:
    for dossier in _TEMPORAIRES:
        shutil.rmtree(dossier, ignore_errors=True)


def _extraire(archive: bytes, dossier: Path) -> None:
    """Extrait une archive produite par git : fichiers ordinaires, chemins relatifs seulement."""
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for membre in tar.getmembers():
            chemin = Path(membre.name)
            if not membre.isfile() or chemin.is_absolute() or ".." in chemin.parts:
                continue
            source = tar.extractfile(membre)
            if source is None:
                continue
            cible = dossier / chemin
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_bytes(source.read())


def arbre_d_un_commit(commit: str, depot: Path = ROOT) -> Path | None:
    """Fichiers d'un commit qui servent aux empreintes, dans un dossier jetable. None si le commit manque."""
    cle = (str(depot), commit)
    if cle not in _ARBRES:
        _ARBRES[cle] = None
        if commit and _existe(commit, depot):
            presents = _git("ls-tree", "--name-only", commit, "--", *_CHEMINS_D_EMPREINTE, cwd=depot).split()
            if presents:
                dossier = tempfile.mkdtemp(prefix="registre-arbre-")
                _TEMPORAIRES.append(dossier)
                _extraire(_git_octets("archive", "--format=tar", commit, "--", *presents, cwd=depot), Path(dossier))
                _ARBRES[cle] = Path(dossier)
    return _ARBRES[cle]


def versions_d_un_resultat(resultat: dict[str, Any], depot: Path = ROOT) -> Callable[[str], dict[str, Any]]:
    """Rend la fonction qui date une mesure : commit, interpréteur et empreintes, par instrument.

    Les empreintes sont calculées sur le commit que le fichier annonce. Si ce commit est introuvable,
    ou si le fichier n'en vient pas (moteur et bots différents), elles restent vides : la mesure
    sera lue comme historique, faute de savoir ce qu'elle a mesuré.
    """
    trace = resultat.get("tracabilite") or resultat.get("traceability") or {}
    commit = str(trace.get("commit") or trace.get("commit_sha") or "")
    python = trace.get("python") or trace.get("python_runtime")
    annonce = str(trace.get("engine_bots_sha256") or "")
    racine = arbre_d_un_commit(commit, depot)
    probleme: str | None = None
    if racine is None:
        probleme = "commit introuvable dans ce dépôt"
    elif annonce and not compute_engine_bots_sha256(racine).startswith(annonce):
        probleme = "le fichier ne vient pas du commit qu'il annonce (moteur ou bots différents)"

    def versions(instrument: str) -> dict[str, Any]:
        base: dict[str, Any] = {"commit": commit or None, "python": python}
        if racine is None or probleme is not None:
            return {**base, "jeu": None, "bots": None, "outil": None, "probleme": probleme}
        return {**base, **reg.empreintes(racine, instrument)}

    return versions


def reference_main(depot: Path = ROOT, *, rafraichir: bool = True) -> reg.Reference:
    """Empreintes de `main`, pour le sommaire ; à défaut, celles de l'arbre de travail."""
    if rafraichir:
        _rapatrier("main", depot)
    ref = f"{DISTANT}/main"
    racine = arbre_d_un_commit(ref, depot)
    if racine is None:
        return reference_locale(depot)
    return reg.Reference(racine, f"main (commit {_git('rev-parse', '--short', ref, cwd=depot)})")


def reference_locale(depot: Path = ROOT) -> reg.Reference:
    commit = _git("rev-parse", "--short", "HEAD", cwd=depot, check=False) or "inconnu"
    return reg.Reference(depot, f"l'arbre de travail (commit {commit})")


def declarer_equivalence(de: str, a: str, raison: str, preuve: str, depot: Path = ROOT, *, date: str | None = None) -> int:
    """Consigne que l'outil du commit `a` mesure comme celui du commit `de` (retouche sans effet sur les mesures).

    Refuse si le jeu ou les bots diffèrent entre les deux commits : là, il faut rejouer. La preuve
    (ce qui a été rejoué à l'identique) est obligatoire ; ce code ne la vérifie pas, un relecteur si.
    Retourne le nombre d'empreintes d'outil reliées.
    """
    if not raison.strip() or not preuve.strip():
        raise ValueError("Une équivalence se déclare avec sa raison et sa preuve")
    avant, apres = arbre_d_un_commit(de, depot), arbre_d_un_commit(a, depot)
    if avant is None or apres is None:
        raise ValueError(f"Commit introuvable : {de if avant is None else a}")
    if reg.empreinte_jeu(avant) != reg.empreinte_jeu(apres):
        raise ValueError("Le jeu diffère entre ces deux commits (parties témoins) : il faut rejouer")
    if reg.empreinte_bots(avant) != reg.empreinte_bots(apres):
        raise ValueError("Les bots diffèrent entre ces deux commits : il faut rejouer")
    outils: dict[str, str] = {}
    for instrument in sorted(reg.INSTRUMENTS):
        x, y = reg.empreinte_outil(avant, instrument), reg.empreinte_outil(apres, instrument)
        if x and y and x != y:
            outils[x] = y
    if not outils:
        raise ValueError("L'outil est le même à ces deux commits : rien à déclarer")
    chemin = depot / reg.EQUIVALENCES
    contenu = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else {"schema": "equivalences-v1", "equivalences": []}
    contenu["equivalences"].append(
        {
            "date": date or time.strftime("%Y-%m-%d", time.gmtime()),
            "de": _git("rev-parse", "--short", de, cwd=depot),
            "a": _git("rev-parse", "--short", a, cwd=depot),
            "raison": raison.strip(),
            "preuve": preuve.strip(),
            "outils": outils,
        }
    )
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return len(outils)


# ------------------------------------------------------------------ lecture du registre


def ecrire_sommaire(fichier: Path, depot: Path = ROOT) -> int:
    """Écrit le sommaire dans un fichier, état calculé sur l'arbre de travail. Ne touche pas au registre.

    Sert au contexte donné aux IA qui ne peuvent pas lancer `consulter` : les mesures à jour et à
    rejouer y sont toutes, sans la limite de 30 par calcul de la page du registre. Retourne le nombre
    de mesures du registre.
    """
    fiches = lire_registre(depot)
    texte = reg.rendre_sommaire(
        fiches, reference_locale(depot), date=time.strftime("%Y-%m-%d", time.gmtime()), complet=("à jour", "à rejouer")
    )
    fichier.write_text(texte, encoding="utf-8", newline="\n")
    return len(fiches)


def lire_registre(depot: Path = ROOT, *, rafraichir: bool = True, ref: str | None = None) -> list[dict[str, Any]]:
    """Toutes les fiches de la branche `registre`. Liste vide si la branche n'existe pas encore."""
    if rafraichir:
        _rapatrier(BRANCHE, depot)
    ref = ref or f"{DISTANT}/{BRANCHE}"
    if not _existe(ref, depot):
        return []
    try:
        archive = _git_octets("archive", "--format=tar", ref, "--", "fiches", cwd=depot)
    except subprocess.CalledProcessError:
        return []
    fiches: list[dict[str, Any]] = []
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for membre in sorted(tar.getmembers(), key=lambda m: m.name):
            source = tar.extractfile(membre) if membre.isfile() and membre.name.endswith(".jsonl") else None
            if source is not None:
                fiches += reg.lire_fiches(source.read().decode("utf-8"))
    return fiches


class Provenance(NamedTuple):
    """D'où vient le registre qu'on vient de lire. Sert à ne pas prendre une vieille copie pour le registre."""

    rafraichi: bool | None  # None : pas tenté (hors ligne demandé)
    revision: str | None  # commit court de la copie locale de la branche `registre`
    jour: str | None  # jour de ce commit

    @property
    def alerte(self) -> bool:
        """Vrai si le rapatriement a échoué : la copie locale peut être ancienne ou incomplète."""
        return self.rafraichi is False

    def en_clair(self) -> str:
        copie = f"révision {self.revision} du {reg.date_courte(self.jour)}" if self.revision and self.jour else "aucune copie locale"
        if self.rafraichi:
            return f"Registre : {copie}, rafraîchi à l'instant."
        if self.rafraichi is None:
            return (
                f"Registre : copie locale non rafraîchie (hors ligne demandé), {copie}. Dans un clone, compare cette "
                "révision à la branche `registre` sur GitHub ; sans clone, elle est locale : seules les empreintes vérifiées font foi."
            )
        return (
            f"ATTENTION — registre NON rafraîchi : le dépôt distant est hors d'atteinte. Copie locale : {copie}. "
            "Des mesures peuvent manquer : ne rejoue rien sur la foi de cette seule recherche. "
            f"Signale cette limite, puis suis `{MARCHE_SANS_CLONE}`."
        )


def lire_registre_et_provenance(depot: Path = ROOT, *, rafraichir: bool = True) -> tuple[list[dict[str, Any]], Provenance]:
    """Les fiches, et ce qu'il faut savoir de leur fraîcheur. `consulter` l'affiche : un échec de réseau ne passe plus inaperçu."""
    rafraichi = _rapatrier(BRANCHE, depot) if rafraichir else None
    fiches = lire_registre(depot=depot, rafraichir=False)
    ref = f"{DISTANT}/{BRANCHE}"
    trace = _git("log", "-1", "--format=%h %cs", ref, cwd=depot, check=False) if _existe(ref, depot) else ""
    revision, _, jour = trace.partition(" ")
    return fiches, Provenance(rafraichi, revision or None, jour or None)


def lire_fichier_du_registre(chemin: str, depot: Path = ROOT, *, ref: str | None = None) -> str | None:
    """Un fichier de la branche `registre` (un résultat complet, par exemple), ou None."""
    ref = ref or f"{DISTANT}/{BRANCHE}"
    fait = subprocess.run(["git", "show", f"{ref}:{chemin}"], cwd=depot, capture_output=True, check=False)
    return fait.stdout.decode("utf-8") if fait.returncode == 0 else None


# -------------------------------------------------------------------------------- dépôt


def preparer_source(
    source: str,
    resultat: dict[str, Any],
    *,
    date: str,
    commande: list[str] | None,
    constat: str | None = None,
    depot: Path = ROOT,
) -> dict[str, bytes]:
    """Fichiers à verser pour un calcul : ses fiches, son résultat complet, son constat."""
    fiches = reg.construire_fiches(
        resultat, source=source, date=date, commande=commande, versions=versions_d_un_resultat(resultat, depot)
    )
    brut = json.dumps(resultat, ensure_ascii=False, separators=(",", ":")) + "\n"
    fichiers = {
        f"fiches/{source}.jsonl": reg.ecrire_fiches(fiches).encode("utf-8"),
        f"resultats/{source}.json": brut.encode("utf-8"),
    }
    if constat:
        fichiers[f"resultats/{source}.txt"] = constat.encode("utf-8")
    return fichiers


def _identite() -> list[str]:
    if os.environ.get("GITHUB_ACTIONS") == "true":
        return ["-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com"]
    return []


def deposer(
    fichiers: dict[str, bytes],
    message: str,
    *,
    depot: Path = ROOT,
    distant: str = DISTANT,
    essais: int = 6,
    pousser: bool = True,
) -> list[str]:
    """Ajoute des fichiers à la branche `registre`, recalcule le sommaire et pousse.

    Un fichier déjà présent n'est jamais réécrit. Si un autre dépôt est passé entre-temps,
    on repart de la branche à jour et on recommence : deux calculs qui finissent ensemble
    y figurent tous les deux.
    """
    ajoutes: list[str] = []
    dernier = ""
    for essai in range(essais):
        _rapatrier(BRANCHE, depot, distant)
        base = f"{distant}/{BRANCHE}"
        with tempfile.TemporaryDirectory(prefix="registre-depot-") as tmp:
            arbre = Path(tmp) / "registre"
            if _existe(base, depot):
                _git("worktree", "add", "--detach", str(arbre), base, cwd=depot)
            else:
                _git("worktree", "add", "--detach", str(arbre), "HEAD", cwd=depot)
                _git("checkout", "--orphan", f"registre-{os.getpid()}", cwd=arbre)
                _git("rm", "-rf", "--quiet", ".", cwd=arbre)
            try:
                ajoutes = []
                for chemin, contenu in sorted(fichiers.items()):
                    cible = arbre / chemin
                    if cible.exists():
                        continue
                    cible.parent.mkdir(parents=True, exist_ok=True)
                    cible.write_bytes(contenu)
                    ajoutes.append(chemin)
                if not (arbre / "README.md").exists():
                    (arbre / "README.md").write_text(_LISEZ_MOI, encoding="utf-8", newline="\n")
                fiches: list[dict[str, Any]] = []
                for jsonl in sorted((arbre / "fiches").glob("*.jsonl")):
                    fiches += reg.lire_fiches(jsonl.read_text(encoding="utf-8"))
                sommaire = reg.rendre_sommaire(fiches, reference_main(depot), date=time.strftime("%Y-%m-%d", time.gmtime()))
                (arbre / "SOMMAIRE.md").write_text(sommaire, encoding="utf-8", newline="\n")
                _git("add", "-A", cwd=arbre)
                if not _git("status", "--porcelain", cwd=arbre):
                    return ajoutes
                _git(*_identite(), "commit", "--quiet", "-m", message, cwd=arbre)
                if not pousser:
                    _git("update-ref", f"refs/remotes/{distant}/{BRANCHE}", "HEAD", cwd=arbre)
                    return ajoutes
                pousse = subprocess.run(
                    ["git", "push", "--quiet", distant, f"HEAD:refs/heads/{BRANCHE}"],
                    cwd=arbre,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if pousse.returncode == 0:
                    return ajoutes
                dernier = pousse.stderr.strip()
            finally:
                subprocess.run(["git", "worktree", "remove", "--force", str(arbre)], cwd=depot, capture_output=True, check=False)
                subprocess.run(["git", "branch", "-D", f"registre-{os.getpid()}"], cwd=depot, capture_output=True, check=False)
        time.sleep(ATTENTE_S * (1 + essai))
    raise RuntimeError(f"Dépôt au registre refusé après {essais} essais : {dernier}")


def deposer_tir(nom: str, racine: Path = ROOT, *, pousser: bool = True) -> int:
    """Verse au registre le tir que le workflow vient de jouer sur la branche courante."""
    resultat_json = racine / "tirs" / "resultat.json"
    if not resultat_json.is_file():
        print("Registre : pas de résultat à verser (le tir a échoué avant d'écrire).")
        return 0
    resultat = json.loads(resultat_json.read_text(encoding="utf-8"))
    brut = os.environ.get("TIR_COMMANDE", "").strip()
    demande = racine / "tirs" / "demande.json"
    if brut:
        commande: list[str] | None = shlex.split(brut)
    elif demande.is_file():
        commande = list(json.loads(demande.read_text(encoding="utf-8"))["commande"])
    else:
        commande = None
    constat = racine / "tirs" / "resultat.txt"
    source = f"tir-{nom}"
    fichiers = preparer_source(
        source,
        resultat,
        date=time.strftime("%Y-%m-%d", time.gmtime()),
        commande=commande,
        constat=constat.read_text(encoding="utf-8") if constat.is_file() else None,
        depot=racine,
    )
    ajoutes = deposer(fichiers, f"registre: {source}", depot=racine, pousser=pousser)
    n = len(reg.lire_fiches(fichiers[f"fiches/{source}.jsonl"].decode("utf-8")))
    print(f"Registre : {n} fiche(s) pour {source}" + ("" if ajoutes else " (déjà versé, rien de réécrit)"))
    return 0


def tirs_distants(depot: Path = ROOT) -> list[str]:
    subprocess.run(
        ["git", "fetch", "--quiet", DISTANT, "+refs/heads/tir/*:refs/remotes/origin/tir/*"],
        cwd=depot,
        capture_output=True,
        check=False,
    )
    refs = _git("for-each-ref", "--format=%(refname:short)", f"refs/remotes/{DISTANT}/tir/", cwd=depot).split()
    return sorted(r.split("/tir/", 1)[1] for r in refs)


def importer_tirs(depot: Path = ROOT, *, pousser: bool = True) -> int:
    """Verse les tirs déjà joués (branches tir/*) qui ne sont pas encore au registre."""
    deja = {f["source"]["nom"] for f in lire_registre(depot)}
    fichiers: dict[str, bytes] = {}
    verses = []
    for nom in tirs_distants(depot):
        source = f"tir-{nom}"
        ref = f"{DISTANT}/tir/{nom}"
        fait = subprocess.run(["git", "show", f"{ref}:tirs/resultat.json"], cwd=depot, capture_output=True, check=False)
        if source in deja or fait.returncode != 0:
            continue
        resultat = json.loads(fait.stdout.decode("utf-8"))
        demande = subprocess.run(["git", "show", f"{ref}:tirs/demande.json"], cwd=depot, capture_output=True, check=False)
        constat = subprocess.run(["git", "show", f"{ref}:tirs/resultat.txt"], cwd=depot, capture_output=True, check=False)
        fichiers.update(
            preparer_source(
                source,
                resultat,
                date=_git("log", "-1", "--format=%cs", ref, cwd=depot),
                commande=list(json.loads(demande.stdout.decode("utf-8"))["commande"]) if demande.returncode == 0 else None,
                constat=constat.stdout.decode("utf-8") if constat.returncode == 0 else None,
                depot=depot,
            )
        )
        verses.append(source)
    if not verses:
        print("Registre : aucun tir nouveau à verser.")
        return 0
    deposer(fichiers, f"registre: import de {len(verses)} tir(s) déjà joué(s)", depot=depot, pousser=pousser)
    print(f"Registre : {len(verses)} tir(s) versé(s) : {', '.join(verses)}")
    return 0


def importer_fichier(
    chemin: Path, nom: str, *, date: str | None, commande: list[str] | None, depot: Path = ROOT, pousser: bool = True
) -> int:
    """Verse un fichier de résultats déjà produit (une campagne jouée sur la VM, par exemple), sans rien rejouer."""
    if not nom or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in nom):
        raise ValueError("Nom de source : minuscules, chiffres et tirets")
    resultat = json.loads(chemin.read_text(encoding="utf-8"))
    versions = versions_d_un_resultat(resultat, depot)
    exemple = versions(reg.instrument_d_un_resultat(resultat) or "campagne")
    if exemple.get("probleme"):
        print(f"Attention : {exemple['probleme']}. Les fiches seront lues comme historiques.", file=sys.stderr)
    jour = date or time.strftime("%Y-%m-%d", time.gmtime(chemin.stat().st_mtime))
    fichiers = preparer_source(nom, resultat, date=jour, commande=commande, depot=depot)
    ajoutes = deposer(fichiers, f"registre: {nom}", depot=depot, pousser=pousser)
    n = len(reg.lire_fiches(fichiers[f"fiches/{nom}.jsonl"].decode("utf-8")))
    print(
        f"Registre : {n} fiche(s) pour {nom}, commit {exemple.get('commit')}"
        + ("" if ajoutes else " (déjà versé, rien de réécrit)")
    )
    return 0


def _commande_d_une_source(arbre: Path, source: str, resultat: dict[str, Any], depot: Path) -> list[str] | None:
    """Retrouve la commande d'un calcul déjà versé, depuis son constat, sa demande de tir ou son schéma."""
    txt = arbre / "resultats" / f"{source}.txt"
    if txt.is_file():
        lignes = txt.read_text(encoding="utf-8").splitlines()
        if lignes and lignes[0].startswith("Tir : labo.py "):
            return shlex.split(lignes[0][len("Tir : labo.py ") :])
    if source.startswith("tir-"):
        ref = f"{DISTANT}/tir/{source[4:]}"
        demande = subprocess.run(["git", "show", f"{ref}:tirs/demande.json"], cwd=depot, capture_output=True, check=False)
        if demande.returncode == 0:
            return list(json.loads(demande.stdout.decode("utf-8"))["commande"])
    if str(resultat.get("schema", "")).startswith("pre-tir") and resultat.get("taille"):
        return ["pretir", "--taille", str(resultat["taille"])]
    return None


def _date_d_une_source(source: str, base: str, depot: Path) -> str:
    """Retrouve la date d'un calcul : dernier commit de tir/*, sinon premier commit qui a versé le JSON."""
    if source.startswith("tir-"):
        ref = f"{DISTANT}/tir/{source[4:]}"
        if _existe(ref, depot):
            return _git("log", "-1", "--format=%cs", ref, cwd=depot)
    historique = _git("log", "--reverse", "--format=%cs", base, "--", f"resultats/{source}.json", cwd=depot, check=False)
    lignes = [ligne for ligne in historique.splitlines() if ligne.strip()]
    return lignes[0] if lignes else time.strftime("%Y-%m-%d", time.gmtime())


def refaire(depot: Path = ROOT, *, distant: str = DISTANT, pousser: bool = True) -> int:
    """Reconstruit toutes les fiches et SOMMAIRE.md à partir des fichiers complets de `resultats/` (A9)."""
    _rapatrier(BRANCHE, depot, distant)
    base = f"{distant}/{BRANCHE}"
    if not _existe(base, depot):
        raise ValueError(f"Branche {BRANCHE!r} introuvable sur {distant}")
    subprocess.run(
        ["git", "fetch", "--quiet", distant, f"+refs/heads/tir/*:refs/remotes/{distant}/tir/*"],
        cwd=depot,
        capture_output=True,
        check=False,
    )
    with tempfile.TemporaryDirectory(prefix="registre-refaire-") as tmp:
        arbre = Path(tmp) / "registre"
        _git("worktree", "add", "--detach", str(arbre), base, cwd=depot)
        try:
            dossier_res = arbre / "resultats"
            dossier_fiches = arbre / "fiches"
            dossier_fiches.mkdir(parents=True, exist_ok=True)
            json_files = sorted(dossier_res.glob("*.json")) if dossier_res.is_dir() else []
            sources = {p.stem for p in json_files}
            for existant in list(dossier_fiches.glob("*.jsonl")):
                if existant.stem not in sources:
                    existant.unlink()
            toutes: list[dict[str, Any]] = []
            for p_json in json_files:
                source = p_json.stem
                resultat = json.loads(p_json.read_text(encoding="utf-8"))
                commande = _commande_d_une_source(arbre, source, resultat, depot)
                date = _date_d_une_source(source, base, depot)
                fiches = reg.construire_fiches(
                    resultat,
                    source=source,
                    date=date,
                    commande=commande,
                    versions=versions_d_un_resultat(resultat, depot),
                )
                (dossier_fiches / f"{source}.jsonl").write_text(
                    reg.ecrire_fiches(fiches), encoding="utf-8", newline="\n"
                )
                toutes += fiches
            if not (arbre / "README.md").exists():
                (arbre / "README.md").write_text(_LISEZ_MOI, encoding="utf-8", newline="\n")
            sommaire = reg.rendre_sommaire(
                toutes, reference_main(depot), date=time.strftime("%Y-%m-%d", time.gmtime())
            )
            (arbre / "SOMMAIRE.md").write_text(sommaire, encoding="utf-8", newline="\n")
            _git("add", "-A", cwd=arbre)
            if _git("status", "--porcelain", cwd=arbre):
                _git(*_identite(), "commit", "--quiet", "-m", f"registre: refait depuis resultats/ ({len(json_files)} calculs)", cwd=arbre)
                if not pousser:
                    _git("update-ref", f"refs/remotes/{distant}/{BRANCHE}", "HEAD", cwd=arbre)
                else:
                    _git("push", "--quiet", distant, f"HEAD:refs/heads/{BRANCHE}", cwd=arbre)
            print(f"Registre : {len(toutes)} fiche(s) refaites depuis {len(json_files)} fichier(s) complet(s).")
            return 0
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(arbre)], cwd=depot, capture_output=True, check=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Registre des mesures (branche « registre »).")
    subs = parser.add_subparsers(dest="action", required=True)
    p_tir = subs.add_parser("deposer-tir", help="Réservé au workflow : verse le tir de la branche courante.")
    p_tir.add_argument("nom")
    subs.add_parser("importer-tirs", help="Verse les tirs passés qui ne sont pas encore au registre.")
    p_imp = subs.add_parser("importer", help="Verse un fichier de résultats déjà produit, sans rien rejouer.")
    p_imp.add_argument("fichier", type=Path)
    p_imp.add_argument("--nom", required=True, help="Nom de la source : minuscules, chiffres et tirets.")
    p_imp.add_argument("--date", default=None, help="Jour de la mesure, AAAA-MM-JJ (défaut : date du fichier).")
    p_imp.add_argument("--commande", default=None, help="Commande qui a produit le fichier, si on la connaît.")
    subs.add_parser("sommaire", help="Recalcule SOMMAIRE.md sur la branche du registre.")
    subs.add_parser("refaire", help="Reconstruit fiches/ et SOMMAIRE.md depuis les fichiers complets de resultats/.")
    subs.choices["sommaire"].add_argument(
        "--vers",
        type=Path,
        default=None,
        help="Écrit le sommaire dans ce fichier, état calculé sur l'arbre de travail, sans toucher au registre.",
    )
    p_equ = subs.add_parser("equivalence", help="Déclare qu'une retouche du moteur ne change aucune mesure.")
    p_equ.add_argument("--de", required=True, help="Commit d'avant la retouche.")
    p_equ.add_argument("--a", required=True, help="Commit d'après la retouche.")
    p_equ.add_argument("--raison", required=True, help="Ce que la retouche change, en une phrase.")
    p_equ.add_argument("--preuve", required=True, help="Ce qui a été rejoué à l'identique avant et après.")
    p_emp = subs.add_parser("empreintes", help="Les trois empreintes de l'arbre de travail.")
    p_emp.add_argument("instrument", nargs="?", default="comparer", choices=sorted(reg.INSTRUMENTS))
    for p in (p_tir, p_imp, subs.choices["importer-tirs"], subs.choices["sommaire"], subs.choices["refaire"]):
        p.add_argument("--sans-pousser", action="store_true", help="Prépare le dépôt sans le pousser (essais).")
    args = parser.parse_args(argv)
    try:
        if args.action == "deposer-tir":
            return deposer_tir(args.nom, pousser=not args.sans_pousser)
        if args.action == "importer-tirs":
            return importer_tirs(pousser=not args.sans_pousser)
        if args.action == "importer":
            commande = shlex.split(args.commande) if args.commande else None
            return importer_fichier(args.fichier, args.nom, date=args.date, commande=commande, pousser=not args.sans_pousser)
        if args.action == "equivalence":
            n = declarer_equivalence(args.de, args.a, args.raison, args.preuve)
            print(f"Équivalence déclarée dans {reg.EQUIVALENCES} : {n} empreinte(s) d'outil reliée(s).")
            return 0
        if args.action == "sommaire" and args.vers is not None:
            print(f"Sommaire écrit dans {args.vers} : {ecrire_sommaire(args.vers)} mesure(s).")
            return 0
        if args.action == "sommaire":
            deposer({}, "registre: sommaire recalculé", pousser=not args.sans_pousser)
            print("Registre : sommaire recalculé.")
            return 0
        if args.action == "refaire":
            return refaire(pousser=not args.sans_pousser)
        for nom, valeur in reg.empreintes(ROOT, args.instrument).items():
            print(f"{nom} = {valeur}")
        return 0
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        erreur = exc.stderr if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", "replace")
        print(f"Erreur git : {erreur.strip()}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
