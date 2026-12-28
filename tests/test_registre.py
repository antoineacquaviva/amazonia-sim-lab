"""Registre des mesures : empreintes, fiches, états, consultation, dépôt (exigences A1 à A9)."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Any

import pytest

from campaigns import registre as reg
from campaigns.stats import compute_engine_bots_sha256
from scripts import registre as depot_registre

ROOT = Path(__file__).resolve().parent.parent


def _git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def _ecrire(racine: Path, fichiers: dict[str, str]) -> None:
    for chemin, contenu in fichiers.items():
        cible = racine / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding="utf-8", newline="\n")


_ARBRE = {
    "engine/core.py": "REGLE = 1\n",
    "bots/agents.py": "POIDS = 1\n",
    "campaigns/__init__.py": "",
    "campaigns/stats.py": "def moyenne(xs):\n    return sum(xs) / len(xs)\n",
    "campaigns/labo.py": "from campaigns.stats import moyenne\n",
    "campaigns/usages.py": "def f():\n    from campaigns import stats\n    return stats\n",
    "campaigns/chance.py": "import campaigns.stats\n",
    "campaigns/autre.py": "X = 1\n",
    "contracts/tiles_v1_0_rc1.json": "{}\n",
    "tests/temoins_rc5.json": json.dumps({"moteur": {"a": "1 D7 x"}, "bots": {"b": "2 D7 y"}}) + "\n",
}


@pytest.fixture
def arbre(tmp_path: Path) -> Path:
    _ecrire(tmp_path, _ARBRE)
    return tmp_path


def test_empreintes_suivent_ce_qu_elles_resument(arbre: Path) -> None:
    avant = {i: reg.empreintes(arbre, i) for i in ("comparer", "usages", "chance")}

    # Un fichier sans rapport avec les instruments ne périme rien
    _ecrire(arbre, {"campaigns/autre.py": "X = 2\n", "campaigns/registre.py": "Y = 1\n"})
    assert {i: reg.empreintes(arbre, i) for i in avant} == avant

    # La moindre retouche d'un bot change l'empreinte des bots, et elle seule (A3)
    _ecrire(arbre, {"bots/agents.py": "POIDS = 2\n"})
    apres = reg.empreintes(arbre, "comparer")
    assert apres["bots"] != avant["comparer"]["bots"]
    assert (apres["jeu"], apres["outil"]) == (avant["comparer"]["jeu"], avant["comparer"]["outil"])

    # Un module de mesure partagé change l'outil de tous ceux qui l'importent, même en différé
    _ecrire(arbre, {"campaigns/stats.py": "def moyenne(xs):\n    return 0\n"})
    for instrument in avant:
        assert reg.empreinte_outil(arbre, instrument) != avant[instrument]["outil"]

    # Remanier le moteur change l'outil, pas le jeu ; changer les parties témoins change le jeu (A2)
    reference_jeu = reg.empreinte_jeu(arbre)
    outil = reg.empreinte_outil(arbre, "comparer")
    _ecrire(arbre, {"engine/core.py": "REGLE = 1  # remanié\n"})
    assert reg.empreinte_jeu(arbre) == reference_jeu
    assert reg.empreinte_outil(arbre, "comparer") != outil
    _ecrire(arbre, {"tests/temoins_rc5.json": json.dumps({"moteur": {"a": "2 D7 z"}, "bots": {}}) + "\n"})
    assert reg.empreinte_jeu(arbre) != reference_jeu


def test_aucun_instrument_n_importe_le_registre() -> None:
    """Sinon, retoucher le registre périmerait des mesures."""
    for commande, entree in reg.INSTRUMENTS.items():
        modules = reg.modules_de_mesure(ROOT, entree)
        assert entree in modules, commande
        assert "registre" not in modules, commande
    assert reg.modules_de_mesure(ROOT, "runner_s5") == ["comparisons", "metrics_s3", "metrics_s4", "runner_s5", "stats"]


def test_toute_commande_du_labo_qui_mesure_a_son_instrument() -> None:
    from scripts.tir import COMMANDES_PERMISES

    assert set(COMMANDES_PERMISES) <= set(reg.INSTRUMENTS)


def _comparaison(ecart: float = -1.9, ic: tuple[float, float] = (-2.2, -1.6), **trace: Any) -> dict[str, Any]:
    return {
        "schema": "labo-v1",
        "question": "L'Infiltration sert-elle ?",
        "reference": {"jeu": "v1.0-rc5 par défaut"},
        "variante": {"forbid_infiltrer": True},
        "cellules": [
            {
                "bot": "B3_ATTENTIF",
                "objectif": "EQUILIBRE",
                "n_paires": 1536,
                "verdict": "EFFET_NEGATIF",
                "score_officiel_arbres": {"reference": 32.6, "ecart": ecart, "ic95": list(ic)},
            }
        ],
        "tracabilite": {"commit": "abc1234", "python": "PyPy 3.11.17", "graine": 20261223, "parties": 3072, **trace},
    }


def _versions(jeu: str | None = "j", bots: str | None = "b", outil: str | None = "o"):
    return lambda instrument: {"commit": "abc1234", "python": "PyPy 3.11.17", "jeu": jeu, "bots": bots, "outil": outil}


def _fiches(resultat: dict[str, Any], source: str = "tir-essai", **empreintes: Any) -> list[dict[str, Any]]:
    return reg.construire_fiches(
        resultat,
        source=source,
        date="2026-12-24",
        commande=["comparer", "--variante", "forbid_infiltrer=true"],
        versions=_versions(**empreintes),
    )


class _Reference(reg.Reference):
    def __init__(
        self, jeu: str = "j", bots: str = "b", outil: str | None = "o", equivalences: dict[str, tuple[str, str]] | None = None
    ) -> None:
        self.nom = "essai"
        self.jeu, self.bots, self._o = jeu, bots, outil
        self.equivalences = equivalences or {}

    def outil(self, instrument: str) -> str | None:
        return self._o


def test_fiche_d_une_comparaison() -> None:
    (fiche,) = _fiches(_comparaison())
    assert fiche["schema"] == reg.SCHEMA_FICHE and fiche["id"] == "tir-essai/001"
    assert fiche["resultat"] == {"valeur": -1.9, "ic95": [-2.2, -1.6], "unite": "arbres", "nature": "ecart"}
    assert fiche["verdict"] == "établi" and fiche["bots"] == ["B3_ATTENTIF"]
    assert fiche["taille"] == {"paires": 1536} and fiche["graine"] == 20261223
    assert fiche["commande"] == "labo.py comparer --variante forbid_infiltrer=true"
    assert fiche["source"] == {
        "nom": "tir-essai",
        "fichier": "resultats/tir-essai.json",
        "chemin": "cellules/0/score_officiel_arbres",
    }
    assert set(fiche["version"]) >= {"commit", "python", "jeu", "bots", "outil"}
    assert reg.lire_fiches(reg.ecrire_fiches([fiche])) == [fiche]


def test_un_intervalle_qui_contient_zero_n_est_pas_etabli() -> None:
    resultat = _comparaison(0.2, (-0.5, 0.9))
    resultat["cellules"][0]["verdict"] = "INDETERMINE"
    assert _fiches(resultat)[0]["verdict"] == "non établi"


def test_un_resultat_inconnu_laisse_une_fiche_qui_renvoie_au_fichier() -> None:
    (fiche,) = _fiches({"schema": "nouveau-v9", "tracabilite": {"parties": 12}})
    assert fiche["verdict"] == "détail non extrait" and fiche["resultat"] is None


def test_les_trois_etats() -> None:
    (fiche,) = _fiches(_comparaison())
    assert reg.etat(fiche, _Reference()) == "à jour"
    assert reg.etat(fiche, _Reference(bots="autres")) == "à rejouer"
    assert reg.etat(fiche, _Reference(outil="autre")) == "à rejouer"
    assert reg.etat(fiche, _Reference(jeu="autre")) == "historique"
    (inconnue,) = _fiches(_comparaison(), jeu=None)
    assert reg.etat(inconnue, _Reference()) == "historique"
    assert "non identifiée" in reg.raison(inconnue, _Reference())


def test_consulter_donne_l_etat_avant_le_chiffre_en_dix_lignes_au_plus() -> None:
    fiches: list[dict[str, Any]] = []
    for i in range(25):
        fiches += _fiches(_comparaison(-1.0 - i / 100), source=f"tir-n{i:02d}", bots="b" if i % 2 else "vieux")
    texte = reg.rendre_consultation(fiches, ["infiltration"], _Reference())
    lignes = texte.splitlines()
    assert len(lignes) <= 10
    assert "25 mesure(s)" in lignes[0] and "à jour" in lignes[0] and "à rejouer" in lignes[0]
    for ligne in lignes[1:-1]:
        assert ligne.startswith(("[à jour]", "[à rejouer]", "[historique]"))
        assert ligne.index("]") < ligne.index("arbres")
    assert lignes[1].startswith("[à jour]"), "les mesures à jour passent d'abord"
    assert "autre(s)" in lignes[-1]
    assert len(reg.rendre_consultation(fiches, ["infiltration"], _Reference(), limite=99).splitlines()) == 26


def test_consulter_ne_compte_qu_une_fois_une_mesure_recopiee_dans_le_meme_calcul() -> None:
    """Un pré-tir recopie le même bras de base sous chacun de ses réglages : une ligne suffit."""
    une = _fiches(_comparaison(), source="pre-tir")
    copies = [dict(f, id=f"pre-tir/{i:03d}") for i in range(1, 4) for f in une]
    ailleurs = _fiches(_comparaison(), source="autre-tir")
    texte = reg.rendre_consultation(copies + ailleurs, ["infiltration"], _Reference())
    assert "2 mesure(s)" in texte.splitlines()[0], "la même mesure dans un autre calcul reste une mesure à part"
    assert len(reg.sans_repetitions(copies)) == len(une)


def test_consulter_cherche_par_mot_du_jeu_sans_accent_ni_majuscule() -> None:
    tuile = _comparaison()
    tuile["question"] = ""
    tuile["reference"] = {"neutralized_tiles": ["#21"]}
    tuile["variante"] = {"jeu": "v1.0-rc5 par défaut"}
    fiches = _fiches(_comparaison(), source="tir-a") + _fiches(tuile, source="tir-b")
    assert [f["source"]["nom"] for f in reg.chercher(fiches, ["INFILTRATION"])] == ["tir-a"]
    assert [f["source"]["nom"] for f in reg.chercher(fiches, ["#21"])] == ["tir-b"]
    assert [f["source"]["nom"] for f in reg.chercher(fiches, ["guerriere"])] == ["tir-b"]
    assert [f["source"]["nom"] for f in reg.chercher(fiches, ["b3_attentif", "interdite"])] == ["tir-a"]
    vide = reg.rendre_consultation(fiches, ["tambour"], _Reference())
    assert "Aucune mesure" in vide and "pas une absence d'effet" in vide


def test_une_demande_identique_a_une_mesure_a_jour_est_retrouvee() -> None:
    fiches = _fiches(_comparaison())
    commande = ["comparer", "--variante", "forbid_infiltrer=true"]
    assert reg.deja_mesure(fiches, commande, _Reference()) == fiches
    assert reg.deja_mesure(fiches, commande, _Reference(bots="autres")) == []
    assert reg.deja_mesure(fiches, [*commande, "--joueurs", "3"], _Reference()) == []


def test_la_campagne_donne_ses_mesures_principales_en_points_de_foret(tmp_path: Path) -> None:
    from campaigns.runner_s5 import run_campaign

    digest = run_campaign("smoke", workers=1, output_path=tmp_path / "smoke.json")
    fiches = reg.construire_fiches(digest, source="campagne-essai", date="2026-12-24", commande=None, versions=_versions())
    assert len(fiches) >= 50 and {f["instrument"] for f in fiches} == {"campagne"}
    assert fiches[0]["graine"] == digest["sampling"]["seed"]
    sondes = [f for f in fiches if f["source"]["chemin"].startswith("paired_contrasts/")]
    tuiles = [f for f in fiches if f["source"]["chemin"].startswith("portraits_30_tuiles/")]
    assert len(sondes) == len(digest["paired_contrasts"]) and len(tuiles) >= 30
    assert {f["resultat"]["unite"] for f in sondes + tuiles} == {"points de forêt"}
    assert all("Tour 7" in f["libelle"] for f in tuiles), "le portrait d'une tuile se lit au Tour 7, pas au score officiel"


# ------------------------------------------------------------------ dépôt sur la branche


@pytest.fixture
def depots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """Un dépôt distant nu et deux clones : deux calculs qui déposent au même registre."""
    monkeypatch.setattr(depot_registre, "ATTENTE_S", 0.0)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    origine = tmp_path / "origine.git"
    _git("init", "--quiet", "--bare", "-b", "main", str(origine), cwd=tmp_path)
    premier = tmp_path / "premier"
    premier.mkdir()
    _git("init", "--quiet", "-b", "main", cwd=premier)
    for cle, valeur in (("user.name", "essai"), ("user.email", "essai@exemple.invalid")):
        _git("config", cle, valeur, cwd=premier)
    _ecrire(premier, _ARBRE)
    _git("add", "-A", cwd=premier)
    _git("commit", "--quiet", "-m", "arbre", cwd=premier)
    _git("remote", "add", "origin", str(origine), cwd=premier)
    _git("push", "--quiet", "origin", "main", cwd=premier)
    second = tmp_path / "second"
    _git("clone", "--quiet", str(origine), str(second), cwd=tmp_path)
    for cle, valeur in (("user.name", "essai"), ("user.email", "essai@exemple.invalid")):
        _git("config", cle, valeur, cwd=second)
    return premier, second


def _resultat_du_depot(depot: Path, ecart: float = -1.9) -> dict[str, Any]:
    return _comparaison(
        ecart,
        commit=_git("rev-parse", "--short", "HEAD", cwd=depot),
        engine_bots_sha256=compute_engine_bots_sha256(depot)[:16],
    )


def _source(depot: Path, nom: str, ecart: float = -1.9) -> dict[str, bytes]:
    return depot_registre.preparer_source(
        nom, _resultat_du_depot(depot, ecart), date="2026-12-24", commande=["comparer"], constat="constat\n", depot=depot
    )


def test_un_depot_cree_le_registre_et_ne_reecrit_jamais(depots: tuple[Path, Path]) -> None:
    premier, second = depots
    assert depot_registre.lire_registre(premier) == []
    ajoutes = depot_registre.deposer(_source(premier, "tir-a"), "registre: tir-a", depot=premier)
    assert ajoutes == ["fiches/tir-a.jsonl", "resultats/tir-a.json", "resultats/tir-a.txt"]

    (fiche,) = depot_registre.lire_registre(second)
    assert fiche["id"] == "tir-a/001"
    # Les empreintes viennent du commit annoncé : la fiche est à jour pour un clone du même commit
    assert reg.etat(fiche, depot_registre.reference_locale(second)) == "à jour"
    assert fiche["version"]["jeu"] == reg.empreinte_jeu(second)

    # Le fichier complet est gardé avec ses fiches, et le sommaire est lisible (A9)
    complet = depot_registre.lire_fichier_du_registre(fiche["source"]["fichier"], second)
    assert complet is not None and json.loads(complet)["cellules"][0]["n_paires"] == 1536
    sommaire = depot_registre.lire_fichier_du_registre("SOMMAIRE.md", second)
    assert sommaire is not None and "## tir-a" in sommaire and "à jour" in sommaire
    # Le même sommaire s'écrit dans un fichier pour le contexte des IA, sans toucher au registre
    avant = _git("rev-parse", "origin/registre", cwd=second)
    assert depot_registre.ecrire_sommaire(second / "sommaire.txt", second) == 1
    assert "## tir-a" in (second / "sommaire.txt").read_text(encoding="utf-8")
    assert _git("ls-remote", "origin", "refs/heads/registre", cwd=second).split()[0] == avant

    # Un second dépôt du même nom ne réécrit rien (A5)
    assert depot_registre.deposer(_source(second, "tir-a", ecart=9.9), "registre: tir-a", depot=second) == []
    assert depot_registre.lire_registre(premier)[0]["resultat"]["valeur"] == -1.9


def test_deux_calculs_qui_finissent_ensemble_figurent_tous_les_deux(
    depots: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    premier, second = depots
    depot_registre.deposer(_source(premier, "tir-a"), "registre: tir-a", depot=premier)
    vrai_run = subprocess.run
    etat = {"course": True}

    def run_avec_concurrent(args: list[str], **kw: Any):
        # Juste avant le premier « push » du premier dépôt, le second dépôt passe devant
        if etat["course"] and args[:2] == ["git", "push"]:
            etat["course"] = False
            depot_registre.deposer(_source(second, "tir-c"), "registre: tir-c", depot=second)
        return vrai_run(args, **kw)

    monkeypatch.setattr(depot_registre.subprocess, "run", run_avec_concurrent)
    depot_registre.deposer(_source(premier, "tir-b"), "registre: tir-b", depot=premier)
    monkeypatch.setattr(depot_registre.subprocess, "run", vrai_run)
    assert sorted(f["source"]["nom"] for f in depot_registre.lire_registre(second)) == ["tir-a", "tir-b", "tir-c"]
    sommaire = depot_registre.lire_fichier_du_registre("SOMMAIRE.md", second)
    assert sommaire is not None and all(f"## tir-{x}" in sommaire for x in "abc")


def test_un_fichier_qui_ne_vient_pas_du_commit_annonce_reste_historique(depots: tuple[Path, Path]) -> None:
    premier, _ = depots
    resultat = _resultat_du_depot(premier)
    resultat["tracabilite"]["engine_bots_sha256"] = "0" * 16
    version = depot_registre.versions_d_un_resultat(resultat, premier)("comparer")
    assert version["jeu"] is None and "ne vient pas du commit" in version["probleme"]
    resultat["tracabilite"]["commit"] = "fffffff"
    version = depot_registre.versions_d_un_resultat(resultat, premier)("comparer")
    assert version["jeu"] is None and "introuvable" in version["probleme"]


def test_un_bot_retouche_fait_passer_la_mesure_a_rejouer(depots: tuple[Path, Path]) -> None:
    premier, second = depots
    depot_registre.deposer(_source(premier, "tir-a"), "registre: tir-a", depot=premier)
    (fiche,) = depot_registre.lire_registre(second)
    _ecrire(second, {"bots/agents.py": "POIDS = 3\n"})
    assert reg.etat(fiche, depot_registre.reference_locale(second)) == "à rejouer"
    _ecrire(second, {"tests/temoins_rc5.json": json.dumps({"moteur": {"a": "9 D7 w"}, "bots": {}}) + "\n"})
    assert reg.etat(fiche, depot_registre.reference_locale(second)) == "historique"


def test_la_provenance_du_registre_se_dit_et_un_echec_de_reseau_ne_passe_pas_inapercu(
    depots: tuple[Path, Path],
) -> None:
    """Défaut trouvé par ChatGPT le 26 déc. 2026 : sans réseau, `consulter` lisait une vieille copie sans rien dire."""
    premier, second = depots
    depot_registre.deposer(_source(premier, "tir-a"), "registre: tir-a", depot=premier)
    fiches, provenance = depot_registre.lire_registre_et_provenance(second)
    assert len(fiches) == 1 and provenance.rafraichi is True and not provenance.alerte
    assert provenance.revision == _git("rev-parse", "--short", "origin/registre", cwd=second)
    assert provenance.en_clair().startswith("Registre : révision ") and "rafraîchi à l'instant" in provenance.en_clair()

    # Hors ligne demandé : rien n'est rapatrié, on le dit, sans alerte
    fiches, hors_ligne = depot_registre.lire_registre_et_provenance(second, rafraichir=False)
    assert len(fiches) == 1 and hors_ligne.rafraichi is None and not hors_ligne.alerte
    assert "hors ligne demandé" in hors_ligne.en_clair() and hors_ligne.revision == provenance.revision

    # Le distant devient injoignable alors qu'un tir vient d'arriver : la vieille copie est lue, avec l'alerte
    depot_registre.deposer(_source(premier, "tir-b"), "registre: tir-b", depot=premier)
    _git("remote", "set-url", "origin", str(second / "nulle-part.git"), cwd=second)
    fiches, coupe = depot_registre.lire_registre_et_provenance(second)
    assert len(fiches) == 1, "la copie locale ne connaît pas le tir arrivé entre-temps"
    assert coupe.rafraichi is False and coupe.alerte and coupe.revision == provenance.revision
    texte = coupe.en_clair()
    assert texte.startswith("ATTENTION — registre NON rafraîchi") and "ne rejoue rien" in texte
    assert depot_registre.MARCHE_SANS_CLONE in texte and (reg.RACINE / depot_registre.MARCHE_SANS_CLONE).is_file()

    # Aucune copie locale et pas de réseau : on le dit aussi
    vide = second.parent / "vide"
    _git("init", "--quiet", str(vide), cwd=second.parent)
    _git("remote", "add", "origin", str(second / "nulle-part.git"), cwd=vide)
    fiches, rien = depot_registre.lire_registre_et_provenance(vide)
    assert fiches == [] and rien.alerte and "aucune copie locale" in rien.en_clair()


def test_le_sommaire_pour_lecteur_liste_toutes_les_mesures_a_jour() -> None:
    """Défaut trouvé le 26 déc. 2026 : une IA sans outil ne recevait que 30 mesures par calcul."""
    nombreuses = [dict(f, id=f"gros/{i:03d}", libelle=f"Mesure numéro {i}") for i in range(40) for f in _fiches(_comparaison(), source="gros")]
    anciennes = [dict(f, id=f"vieux/{i:03d}", libelle=f"Ancienne numéro {i}") for i in range(40) for f in _fiches(_comparaison(), source="vieux", jeu="autre")]
    page = reg.rendre_sommaire(anciennes + nombreuses, _Reference(), date="2026-12-26")
    assert "Mesure numéro 29" in page and "Mesure numéro 30" not in page and "et 10 autres mesures" in page
    lecteur = reg.rendre_sommaire(anciennes + nombreuses, _Reference(), date="2026-12-26", complet=("à jour", "à rejouer"))
    assert all(f"Mesure numéro {i} " in lecteur for i in range(40))
    # L'historique reste limité, vient après, et la page le dit
    assert "Ancienne numéro 29" in lecteur and "Ancienne numéro 30" not in lecteur
    assert lecteur.index("## gros") < lecteur.index("## vieux")
    assert "toutes leurs mesures listées" in lecteur and "limités à 30 mesures" in lecteur


def test_une_equivalence_declaree_garde_la_mesure_a_jour_et_le_dit() -> None:
    """Une retouche de l'outil sans effet sur les mesures se déclare : on ne rejoue pas tout pour un compteur."""
    (fiche,) = _fiches(_comparaison(), outil="vieux")
    assert reg.etat(fiche, _Reference()) == "à rejouer"
    suites = {"vieux": ("milieu", "2026-12-25"), "milieu": ("o", "2026-12-26")}
    declaree = _Reference(equivalences=suites)
    assert reg.etat(fiche, declaree) == "à jour"
    assert reg.ligne_de_fiche(fiche, declaree).startswith("[à jour, par équivalence déclarée le 26 déc. 2026] ")
    assert "par équivalence déclarée le 26 déc. 2026" in reg.rendre_fiche(fiche, declaree)
    assert "par équivalence déclarée" in reg.rendre_sommaire([fiche], declaree, date="2026-12-26")
    # Une mesure faite avec l'outil d'aujourd'hui n'a pas besoin de la mention
    (neuve,) = _fiches(_comparaison())
    assert reg.ligne_de_fiche(neuve, declaree).startswith("[à jour] ")
    # L'équivalence ne couvre que l'outil : des bots retouchés demandent toujours un rejeu
    assert reg.etat_en_clair(fiche, _Reference(bots="autres", equivalences=suites)) == "à rejouer : bots modifiés"
    # Une chaîne qui ne mène pas à l'outil d'aujourd'hui, ou qui tourne en rond, ne vaut rien
    assert reg.etat(fiche, _Reference(equivalences={"vieux": ("ailleurs", "2026-12-25")})) == "à rejouer"
    boucle = {"vieux": ("milieu", "2026-12-25"), "milieu": ("vieux", "2026-12-26")}
    assert reg.etat_en_clair(fiche, _Reference(equivalences=boucle)) == "à rejouer : outil modifié"


def test_declarer_une_equivalence_demande_une_preuve_et_refuse_si_le_jeu_ou_les_bots_changent(
    depots: tuple[Path, Path],
) -> None:
    premier, second = depots
    depot_registre.deposer(_source(premier, "tir-a"), "registre: tir-a", depot=premier)
    (fiche,) = depot_registre.lire_registre(second)

    def commit(fichiers: dict[str, str], message: str) -> str:
        _ecrire(second, fichiers)
        _git("add", "-A", cwd=second)
        _git("commit", "--quiet", "-m", message, cwd=second)
        return _git("rev-parse", "HEAD", cwd=second)

    for cle, valeur in (("user.name", "essai"), ("user.email", "essai@exemple.invalid")):
        _git("config", cle, valeur, cwd=second)
    depart = _git("rev-parse", "HEAD", cwd=second)
    compteur = commit({"engine/core.py": "REGLE = 1\nCOMPTEUR = 0\n"}, "un compteur")
    assert reg.etat_en_clair(fiche, depot_registre.reference_locale(second)) == "à rejouer : outil modifié"

    with pytest.raises(ValueError, match="raison et sa preuve"):
        depot_registre.declarer_equivalence(depart, compteur, "un compteur", " ", second)
    with pytest.raises(ValueError, match="rien à déclarer"):
        depot_registre.declarer_equivalence(compteur, compteur, "rien", "rien", second)
    assert depot_registre.declarer_equivalence(depart, compteur, "un compteur", "rejoué à l'identique", second, date="2026-12-26") >= 1
    declaration = json.loads((second / reg.EQUIVALENCES).read_text(encoding="utf-8"))["equivalences"][0]
    assert declaration["raison"] == "un compteur" and declaration["preuve"] == "rejoué à l'identique"
    apres = depot_registre.reference_locale(second)
    assert reg.etat_en_clair(fiche, apres) == "à jour, par équivalence déclarée le 26 déc. 2026"

    # Une vraie retouche de l'outil après la déclaration : de nouveau à rejouer
    regle = commit({"engine/core.py": "REGLE = 2\nCOMPTEUR = 0\n"}, "une règle")
    assert reg.etat(fiche, depot_registre.reference_locale(second)) == "à rejouer"
    # Les bots ou le jeu ont changé entre les deux commits : refus, il faut rejouer
    bots = commit({"bots/agents.py": "POIDS = 3\n"}, "un bot")
    with pytest.raises(ValueError, match="bots diffèrent"):
        depot_registre.declarer_equivalence(regle, bots, "x", "y", second)
    jeu = commit({"tests/temoins_rc5.json": json.dumps({"moteur": {"a": "9 D7 w"}, "bots": {}}) + "\n"}, "un jeu")
    with pytest.raises(ValueError, match="jeu diffère"):
        depot_registre.declarer_equivalence(bots, jeu, "x", "y", second)
    with pytest.raises(ValueError, match="introuvable"):
        depot_registre.declarer_equivalence("fffffff", jeu, "x", "y", second)


def test_la_declaration_du_depot_relie_des_empreintes_et_porte_sa_preuve() -> None:
    declarations = json.loads((reg.RACINE / reg.EQUIVALENCES).read_text(encoding="utf-8"))["equivalences"]
    assert declarations
    for d in declarations:
        assert d["raison"].strip() and d["preuve"].strip() and d["de"] != d["a"] and d["outils"]
        assert all(avant != apres for avant, apres in d["outils"].items())


def test_le_tir_verse_sa_fiche_sans_geste_manuel(depots: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch) -> None:
    premier, second = depots
    monkeypatch.delenv("TIR_COMMANDE", raising=False)
    resultat = _resultat_du_depot(premier)
    _ecrire(
        premier,
        {
            "tirs/demande.json": json.dumps({"commande": ["comparer", "--variante", "forbid_infiltrer=true"]}),
            "tirs/resultat.json": json.dumps(resultat),
            "tirs/resultat.txt": "Tir : labo.py comparer\n",
        },
    )
    assert depot_registre.deposer_tir("essai", premier) == 0
    (fiche,) = depot_registre.lire_registre(second)
    assert fiche["id"] == "tir-essai/001"
    assert fiche["commande"] == "labo.py comparer --variante forbid_infiltrer=true"
    assert depot_registre.lire_fichier_du_registre("resultats/tir-essai.txt", second) == "Tir : labo.py comparer\n"


def test_consulter_dit_pourquoi_rejouer_et_montre_d_abord_ce_qui_a_le_moins_change() -> None:
    """Après la correction d'un instrument, la mesure du même jeu et des mêmes bots passe avant les plus anciennes."""
    bots_et_outil = _fiches(_comparaison(), source="avant-fusion", bots="vieux", outil="vieux")
    outil_seul = _fiches(_comparaison(), source="campagne", outil="vieux")
    a_jour = _fiches(_comparaison(), source="apres-correction")
    lignes = reg.rendre_consultation(bots_et_outil + outil_seul + a_jour, ["infiltration"], _Reference()).splitlines()
    assert "1 à jour, 2 à rejouer" in lignes[0]
    assert lignes[1].startswith("[à jour] ") and lignes[1].endswith("apres-correction/001")
    assert lignes[2].startswith("[à rejouer : outil modifié] ") and lignes[2].endswith("campagne/001")
    assert lignes[3].startswith("[à rejouer : bots modifiés, outil modifié] ") and lignes[3].endswith("avant-fusion/001")


def test_deja_mesure_ignore_l_ordre_des_options_et_les_options_techniques() -> None:
    from scripts.tir import normaliser_commande

    fiches = _fiches(_comparaison())
    autre_ordre = ["--max-paires", "768", "--graine", "20261223", "--variante", "forbid_infiltrer=true", "--workers", "8"]
    assert reg.deja_mesure(fiches, ["comparer", *autre_ordre], _Reference(), normaliser=normaliser_commande) == fiches
    assert reg.deja_mesure(fiches, ["comparer", "--variante", "forbid_infiltrer=true", "--joueurs", "3"], _Reference(), normaliser=normaliser_commande) == []


def test_consulter_coeur_ne_remonte_pas_les_autres_compteurs_causes() -> None:
    resultat = {
        "schema": "causes-v1",
        "bras": {
            "B3_ATTENTIF / jeu de base": {
                "debout": {"moyenne": 58.0, "ic95": [57.0, 59.0]},
                "restes_souches": {"moyenne": 2.0, "ic95": [1.5, 2.5]},
                "cr_coeur": {"moyenne": 13.0, "ic95": [12.0, 14.0]},
            }
        },
        "plan": {"parties_par_bras": 64},
        "tracabilite": {"commit": "abc1234", "python": "CPython 3.12"},
    }
    fiches = reg.construire_fiches(resultat, source="causes-test", date="2026-12-24", commande=None, versions=_versions())
    trouvees = reg.chercher(fiches, ["cœur"])
    assert len(trouvees) == 1 and "Coupe rase au cœur" in trouvees[0]["libelle"]
    # Même sur d'anciennes fiches déjà archivées qui portent « cœur » sur tous les compteurs
    anciennes = [dict(f, mots=[*(f.get("mots") or []), "cœur"]) for f in fiches]
    assert len(reg.chercher(anciennes, ["cœur"])) == 1


def test_un_registre_efface_puis_refait_redonne_les_memes_fiches(depots: tuple[Path, Path], tmp_path: Path) -> None:
    premier, second = depots
    aujourdhui = time.strftime("%Y-%m-%d")
    tir_cmd = ["comparer", "--variante", "forbid_infiltrer=true"]
    res_tir = _resultat_du_depot(premier)
    fichiers_tir = depot_registre.preparer_source(
        "tir-a",
        res_tir,
        date=aujourdhui,
        commande=tir_cmd,
        constat="Tir : labo.py comparer --variante forbid_infiltrer=true\n",
        depot=premier,
    )
    fichiers_cmp = depot_registre.preparer_source(
        "campagne-a",
        _resultat_du_depot(premier, ecart=-0.5),
        date=aujourdhui,
        commande=None,
        constat=None,
        depot=premier,
    )
    depot_registre.deposer({**fichiers_tir, **fichiers_cmp}, "registre: initial", depot=premier)
    attendues = depot_registre.lire_registre(second)
    assert len(attendues) == 2

    # Efface fiches/ et SOMMAIRE.md sur la branche registre, sans toucher resultats/
    arbre = tmp_path / "effacer"
    _git("worktree", "add", "--detach", str(arbre), "origin/registre", cwd=premier)
    try:
        _git("rm", "-rf", "--quiet", "fiches", "SOMMAIRE.md", cwd=arbre)
        _git("commit", "--quiet", "-m", "effacer fiches", cwd=arbre)
        _git("push", "--quiet", "origin", "HEAD:refs/heads/registre", cwd=arbre)
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(arbre)], cwd=premier, capture_output=True, check=False)

    assert depot_registre.lire_registre(second) == []
    assert depot_registre.refaire(premier) == 0
    assert depot_registre.lire_registre(second) == attendues


def test_une_comparaison_restreinte_a_des_tables_le_dit_dans_son_libelle() -> None:
    constat = {
        "schema": "labo-v1",
        "reference": {"jeu": "par défaut"},
        "variante": {"clairiere": True},
        "tables": {"avec": [], "sans": ["#07", "#16"]},
        "cellules": [
            {
                "bot": "B3_ATTENTIF",
                "objectif": "EQUILIBRE",
                "n_paires": 96,
                "verdict": "NEGLIGEABLE",
                "score_officiel_arbres": {"ecart": 0.1, "ic95": [-0.1, 0.3], "reference": 33.0},
                "fins_par_voie_pct": {"eveil": {"reference": 0.0, "variante": 1.0}},
            }
        ],
    }
    (m,) = [x for x in reg._de_comparaison(constat) if x is not None]
    assert "(tables sans #07" in m["libelle"] and "#16" in m["libelle"]
    assert m["extra"]["fins_par_voie_pct"] == {"eveil": {"reference": 0.0, "variante": 1.0}}
    del constat["tables"]
    (m,) = [x for x in reg._de_comparaison(constat) if x is not None]
    assert "tables" not in m["libelle"]


def test_fiches_sans_valeur_ou_sans_empreinte_outil_jamais_a_jour() -> None:
    ref = _Reference(jeu="jeu0", bots="bots0", outil="outil0")
    for schema in ("charge-table-v1", "c2-ablation-v1", "c2-sonde-enjeux-v1"):
        (fiche,) = _fiches({"schema": schema, "tracabilite": {"parties": 8}}, jeu="jeu0", bots="bots0", outil=None)
        assert fiche["resultat"] is None
        assert reg.etat(fiche, ref) != "à jour"
        assert "non extraite" in reg.raison(fiche, ref)
        assert "outil" in reg.raison(fiche, ref)

    # Valeur absente malgré des empreintes valides -> jamais "à jour"
    (sans_val,) = _fiches(_comparaison(), jeu="jeu0", bots="bots0", outil="outil0")
    sans_val["resultat"] = {"valeur": None, "ic95": None, "unite": "arbres", "nature": "ecart"}
    assert reg.etat(sans_val, ref) == "à rejouer"
    assert "mesure non extraite" in reg.raison(sans_val, ref)

    # Empreinte d'outil absente malgré une valeur valide et une référence à None -> jamais "à jour"
    ref_outil_none = _Reference(jeu="jeu0", bots="bots0", outil=None)
    (sans_outil,) = _fiches(_comparaison(), jeu="jeu0", bots="bots0", outil=None)
    assert reg.etat(sans_outil, ref_outil_none) == "à rejouer"
    assert "empreinte d'outil absente" in reg.raison(sans_outil, ref_outil_none)

