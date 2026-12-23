"""Programme du pré-tir : toutes les mesures de la branche, en une commande et un rapport.

Le pré-tir enchaîne la campagne d'origine et les mesures du labo, à trois tailles : `smoke`
(quelques dizaines de secondes, pour vérifier que tout tourne), `agile` (répétition) et `full`
(tir complet). Chaque étape est une commande du labo, jouée sans budget de temps : sa taille fixe
ce qu'elle joue, et le résultat ne dépend ni de la machine ni du nombre de processus.

Chaque étape finie est écrite aussitôt sur disque. Une interruption ne perd donc que l'étape en
cours, et `reprendre=True` repart des étapes déjà écrites (même taille, même code). Le rapport
réunit les constats texte de toutes les étapes dans un fichier Markdown, et leurs résultats
complets dans un fichier JSON.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import time
import traceback
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from campaigns.apport import apport_des_peuples, render_apport
from campaigns.banc_commun import rendre as rendre_banc
from campaigns.banc_commun import tirer as tirer_banc
from campaigns.causes import causes_des_defaites, render_causes
from campaigns.chance import part_de_chance, render_chance
from campaigns.competence import epreuve_premiere_pose, render_epreuve
from campaigns.enjeux import enjeux_des_decisions, render_enjeux
from campaigns.labo import (
    Bras,
    compare,
    examen_tuiles,
    parse_overrides,
    render_examen,
    render_text,
)
from campaigns.runner_s5 import _git_head_sha, run_campaign
from campaigns.stats import compute_engine_bots_sha256
from campaigns.synergies import render_synergies, synergies
from campaigns.usages import render_usages, usages_des_poses
from engine.catalog import ALL_TILE_IDS

SCHEMA = "pre-tir-v1"
TAILLES: tuple[str, ...] = ("smoke", "agile", "full")
ROOT = Path(__file__).resolve().parent.parent
_SANS_LIMITE = math.inf
TRACE_MAX = 4000  # caractères gardés de la trace d'une étape en échec
# Ce qu'une étape peut lever sans que le programme s'arrête (une interruption au clavier, elle, l'arrête)
_PANNES = (ArithmeticError, AssertionError, AttributeError, LookupError, OSError, RuntimeError, TypeError, ValueError)

# Réglages mesurés un par un : (nom, libellé, options de la référence, options de la variante).
# Ce sont des options que le moteur a déjà ; le programme mesure leur effet, il n'en propose aucune.
REGLAGES: tuple[tuple[str, str, tuple[str, ...], tuple[str, ...]], ...] = (
    ("difficile", "Niveau difficile plutôt que normal", ("difficulty=NORMAL",), ("difficulty=DIFFICILE",)),
    ("sans_infiltration", "Sans l'Infiltration", (), ("forbid_infiltrer=true",)),
    ("machines_indifferenciees", "Machines indifférenciées", (), ("undifferentiated_machines_probe=true",)),
    ("sans_confirmation", "2e vague sans passe de confirmation", (), ("wave2_confirm_pass=false",)),
    ("sans_fin_anticipee", "Sans fin anticipée", (), ("disable_triomphe=true",)),
    (
        "sans_modificateur_de_seuil",
        "Tactiques sans modificateur de Seuil",
        (),
        ('tactiques_params=[["AU_LOIN",2,0],["DEVANT",1,0],["SUR_PLACE",0,0]]',),
    ),
    (
        "au_loin_avance_de_1",
        "Tactique Au loin : avance de 1 au lieu de 2",
        (),
        ('tactiques_params=[["AU_LOIN",1,-1],["DEVANT",1,0],["SUR_PLACE",0,1]]',),
    ),
    ("repousse_1_1_1", "Barème de Repousse 1, 1, 1", (), ("repousse_symbols=[1,1,1]",)),
    ("repousse_1_2_2", "Barème de Repousse 1, 2, 2", (), ("repousse_symbols=[1,2,2]",)),
    ("repousse_2_2_2", "Barème de Repousse 2, 2, 2", (), ("repousse_symbols=[2,2,2]",)),
    ("pieges_0", "Aucun Piège posé au départ", (), ("dotation_pieges_poses=0",)),
    ("pieges_2", "Deux Pièges posés au départ", (), ("dotation_pieges_poses=2",)),
    ("anneaux_0", "Aucun anneau posé au départ", (), ("dotation_anneaux_poses=0",)),
    ("anneaux_2", "Deux anneaux posés au départ", (), ("dotation_anneaux_poses=2",)),
    ("insectes_0", "Aucun Insecte posé au départ", (), ("dotation_insectes_poses=0",)),
    ("insectes_2", "Deux Insectes posés au départ", (), ("dotation_insectes_poses=2",)),
    ("chiffres_1_1_2_3_3", "Chiffres gravés 1, 1, 2, 3, 3", (), ("chiffres_graves=[1,1,2,3,3]",)),
    ("chiffres_1_2_2_3_4", "Chiffres gravés 1, 2, 2, 3, 4", (), ("chiffres_graves=[1,2,2,3,4]",)),
    ("chiffres_1_1_1_2_3", "Chiffres gravés 1, 1, 1, 2, 3", (), ("chiffres_graves=[1,1,1,2,3]",)),
    ("ordre_au_choix", "Ordre de résolution au choix du joueur", (), ("auto_order_same_player=false",)),
)


@dataclass(frozen=True, slots=True)
class Etape:
    """Une étape du programme : un nom court, un titre de fiche, et ce qu'elle joue à chaque taille."""

    nom: str
    titre: str
    jouer: Callable[[str, int], tuple[dict[str, Any], str]]


def _par_taille(taille: str, smoke: Any, agile: Any, full: Any) -> Any:
    return {"smoke": smoke, "agile": agile, "full": full}[taille]


def _campagne(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    dossier = ROOT / (".tmp_runs" if taille == "smoke" else "data/digests")
    chemin = dossier / f"digest_v1_0_rc5_pre_v1_{taille}.json"
    payload = run_campaign(taille, workers=workers, output_path=chemin)
    tr = payload["traceability"]
    resume = {
        "fichier": str(chemin.relative_to(ROOT)),
        "parties": tr["total_games_simulated"],
        "secondes": round(float(tr["wall_seconds"]), 1),
        # Le rapport complet de la campagne voyage avec l'étape : sur une machine jetable (tir à la
        # demande), le fichier écrit par la campagne est perdu avec elle.
        "digest": payload,
    }
    texte = (
        f"Campagne d'origine ({taille}) : {resume['parties']} parties, {resume['secondes']} s. "
        f"Rapport complet : {resume['fichier']}"
    )
    return resume, texte


def _banc(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = tirer_banc(taille="essai", niveaux=("B1_DEBUTANT", "B3_ATTENTIF"), candidats=("B3_ATTENTIF",), workers=workers)
    else:
        res = tirer_banc(taille=_par_taille(taille, "essai", "court", "complet"), workers=workers)
    return res, rendre_banc(res)


def _examen(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    res = examen_tuiles(
        bots=_par_taille(taille, ("B3_ATTENTIF",), ("B3_ATTENTIF", "B4_EXPERT"), ("B3_ATTENTIF", "B4_EXPERT")),
        tiles=_par_taille(taille, ALL_TILE_IDS[:2], ALL_TILE_IDS, ALL_TILE_IDS),
        pairs=_par_taille(taille, 24, 48, 384),
        budget_s=_SANS_LIMITE,
        workers=workers,
    )
    return res, render_examen(res)


def _comparaison(
    reference: Bras, variante: Bras, question: str, plan: Sequence[tuple[str, int]], workers: int
) -> tuple[list[dict[str, Any]], str]:
    """Une comparaison par bot, chacun avec son plafond de paires ; rend les résultats et leurs constats."""
    resultats: list[dict[str, Any]] = []
    textes: list[str] = []
    for bot, paires in plan:
        res = compare(
            reference,
            variante,
            bots=(bot,),
            max_pairs=paires,
            seuil_arbres=1.0,
            precision_arbres=0.25,
            budget_s=_SANS_LIMITE,
            workers=workers,
            question=question,
        )
        resultats.append(res)
        textes.append(render_text(res))
    return resultats, "\n".join(textes)


def _appariement(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    plan = _par_taille(
        taille,
        (("B3_ATTENTIF", "B3_SANS_APPARIEMENT", 24),),
        (("B3_ATTENTIF", "B3_SANS_APPARIEMENT", 384), ("B4_EXPERT", "B4_SANS_APPARIEMENT", 192)),
        (("B3_ATTENTIF", "B3_SANS_APPARIEMENT", 3072), ("B4_EXPERT", "B4_SANS_APPARIEMENT", 1536)),
    )
    resultats: list[dict[str, Any]] = []
    textes: list[str] = []
    for avec, sans, paires in plan:
        res = compare(
            Bras(bot=avec),
            Bras(bot=sans),
            max_pairs=paires,
            seuil_arbres=1.0,
            precision_arbres=0.25,
            budget_s=_SANS_LIMITE,
            workers=workers,
            question="Que rapporte la convention d'appariement des bots ?",
        )
        resultats.append(res)
        textes.append(render_text(res))
    return {"comparaisons": resultats}, "\n".join(textes)


def _reglages(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    choisis = REGLAGES[:2] if taille == "smoke" else REGLAGES
    plan = _par_taille(
        taille,
        (("B3_ATTENTIF", 24),),
        (("B3_ATTENTIF", 384), ("B4_EXPERT", 96)),
        (("B3_ATTENTIF", 1536), ("B4_EXPERT", 384)),
    )
    parties_causes = _par_taille(taille, 24, 192, 576)
    out: dict[str, Any] = {}
    textes: list[str] = []
    for nom, libelle, ref, var in choisis:
        reference, variante = Bras(config=parse_overrides(ref)), Bras(config=parse_overrides(var))
        comparaisons, texte = _comparaison(reference, variante, libelle, plan, workers)
        fiche: dict[str, Any] = {"libelle": libelle, "comparaisons": comparaisons, "causes": None}
        textes.append(f"— {libelle} —\n{texte}")
        if not ref:
            # Par où la règle gagne ou perd ses arbres (bot attentif recalé)
            causes = causes_des_defaites(
                bots=("B3_ATTENTIF",),
                variante=parse_overrides(var),
                parties=parties_causes,
                budget_s=_SANS_LIMITE,
                workers=workers,
            )
            fiche["causes"] = causes
            textes.append(render_causes(causes))
        out[nom] = fiche
    return out, "\n\n".join(textes)


def _chance(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = part_de_chance(
            bots=("B2_FAMILIAL", "B3_ATTENTIF"),
            tables=4,
            pioches=2,
            des=2,
            n_players=(3,),
            difficulties=("NORMAL",),
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
    else:
        res = part_de_chance(
            bots=("B1_DEBUTANT", "B2_FAMILIAL", "B3_ATTENTIF", "B4_EXPERT"),
            tables=_par_taille(taille, 0, 32, 160),
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
    return res, render_chance(res)


def _synergies(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = synergies(
            tuiles=("#01",),
            blocs=16,
            confirmer=1,
            blocs_confirmation=8,
            n_players=(3,),
            difficulties=("NORMAL",),
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
        return {"B3_ATTENTIF": res}, render_synergies(res)
    plan = _par_taille(
        taille,
        (),
        (("B3_ATTENTIF", 288, 4, 96),),
        (("B3_ATTENTIF", 1728, 12, 192), ("B4_EXPERT", 576, 6, 96)),
    )
    out: dict[str, Any] = {}
    textes: list[str] = []
    for bot, blocs, confirmer, blocs_confirmation in plan:
        res = synergies(
            bot=bot,
            blocs=blocs,
            confirmer=confirmer,
            blocs_confirmation=blocs_confirmation,
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
        out[bot] = res
        textes.append(render_synergies(res))
    return out, "\n\n".join(textes)


def _apport(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = apport_des_peuples(blocs=16, n_players=(3,), difficulties=("NORMAL",), budget_s=_SANS_LIMITE, workers=workers)
        return {"B3_ATTENTIF/B1_DEBUTANT": res}, render_apport(res)
    plan = _par_taille(
        taille,
        (),
        (("B3_ATTENTIF", "B1_DEBUTANT", 96), ("B3_ATTENTIF", "B2_FAMILIAL", 96), ("B3_ATTENTIF", "B0_UNIFORME", 96), ("B4_EXPERT", "B1_DEBUTANT", 48)),
        (("B3_ATTENTIF", "B1_DEBUTANT", 384), ("B3_ATTENTIF", "B2_FAMILIAL", 384), ("B3_ATTENTIF", "B0_UNIFORME", 384), ("B4_EXPERT", "B1_DEBUTANT", 192)),
    )
    out: dict[str, Any] = {}
    textes: list[str] = []
    for fort, neutre, blocs in plan:
        res = apport_des_peuples(fort=fort, neutre=neutre, blocs=blocs, budget_s=_SANS_LIMITE, workers=workers)
        out[f"{fort}/{neutre}"] = res
        textes.append(render_apport(res))
    return out, "\n\n".join(textes)


def _enjeux(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = enjeux_des_decisions(blocs=16, n_players=(3,), difficulties=("NORMAL",), budget_s=_SANS_LIMITE, workers=workers)
        return {"B3_ATTENTIF": res}, render_enjeux(res)
    plan = _par_taille(taille, (), (("B3_ATTENTIF", 96), ("B4_EXPERT", 48)), (("B3_ATTENTIF", 384), ("B4_EXPERT", 192)))
    out: dict[str, Any] = {}
    textes: list[str] = []
    for bot, blocs in plan:
        res = enjeux_des_decisions(bot=bot, blocs=blocs, budget_s=_SANS_LIMITE, workers=workers)
        out[bot] = res
        textes.append(render_enjeux(res))
    return out, "\n\n".join(textes)


def _usages(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = usages_des_poses(
            blocs=16,
            usages=("construction", "entraide", "tambour"),
            n_players=(3,),
            difficulties=("NORMAL",),
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
        return {"B3_ATTENTIF": res}, render_usages(res)
    plan = _par_taille(taille, (), (("B3_ATTENTIF", 96), ("B4_EXPERT", 48)), (("B3_ATTENTIF", 384), ("B4_EXPERT", 192)))
    out: dict[str, Any] = {}
    textes: list[str] = []
    for bot, blocs in plan:
        res = usages_des_poses(bot=bot, blocs=blocs, budget_s=_SANS_LIMITE, workers=workers)
        out[bot] = res
        textes.append(render_usages(res))
    return out, "\n\n".join(textes)


def _causes(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    if taille == "smoke":
        res = causes_des_defaites(
            bots=("B1_DEBUTANT", "B3_ATTENTIF"),
            parties=24,
            n_players=(3,),
            difficulties=("NORMAL",),
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
    else:
        res = causes_des_defaites(
            bots=("B1_DEBUTANT", "B2_FAMILIAL", "B3_ATTENTIF", "B4_EXPERT"),
            parties=_par_taille(taille, 0, 192, 768),
            budget_s=_SANS_LIMITE,
            workers=workers,
        )
    return res, render_causes(res)


def _epreuve(taille: str, workers: int) -> tuple[dict[str, Any], str]:
    res = epreuve_premiere_pose(
        candidats=_par_taille(taille, ("B3_ATTENTIF",), ("B0_UNIFORME", "B3_ATTENTIF", "B4_EXPERT"), ("B0_UNIFORME", "B3_ATTENTIF", "B4_EXPERT")),
        positions_par="B3_ATTENTIF",
        positions=_par_taille(taille, 4, 120, 800),
        mondes=_par_taille(taille, 4, 12, 16),
        max_essais=_par_taille(taille, 1500, 6000, 12000),
        budget_s=_SANS_LIMITE,
        workers=workers,
    )
    return res, render_epreuve(res)


ETAPES: tuple[Etape, ...] = (
    Etape("campagne", "Campagne d'origine", _campagne),
    Etape("banc", "Banc commun aux branches", _banc),
    Etape("examen", "État des lieux des 30 tuiles", _examen),
    Etape("appariement", "Avec et sans la convention d'appariement", _appariement),
    Etape("reglages", "Réglages du jeu, un par un", _reglages),
    Etape("chance", "Part de la chance", _chance),
    Etape("synergies", "Synergies entre tuiles", _synergies),
    Etape("apport", "Apport de chaque Peuple", _apport),
    Etape("enjeux", "Enjeu des décisions", _enjeux),
    Etape("usages", "Usage des pions", _usages),
    Etape("causes", "Cause des défaites", _causes),
    Etape("epreuve", "Épreuve de la première pose", _epreuve),
)
NOMS: tuple[str, ...] = tuple(e.nom for e in ETAPES)


def empreinte_de_mesure(racine: Path = ROOT) -> str:
    """Empreinte du code qui produit une mesure : moteur, bots, campagnes et contrat des tuiles.

    C'est la clé de la reprise. L'empreinte du moteur et des bots ne suffit pas : une mesure corrigée
    dans `campaigns/` doit faire rejouer l'étape, sans quoi un ancien résultat passerait pour neuf.
    """
    fichiers = sorted(
        f for dossier, motif in (("engine", "*.py"), ("bots", "*.py"), ("campaigns", "*.py"), ("contracts", "*.json"))
        for f in (racine / dossier).glob(motif)
    )
    h = hashlib.sha256()
    for f in fichiers:
        h.update(f.relative_to(racine).as_posix().encode("utf-8") + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def _lire_etape(fichier: Path, taille: str, empreinte: str) -> dict[str, Any] | None:
    """La fiche d'une étape déjà jouée à cette taille par ce code, sinon None (fichier absent, tronqué ou périmé)."""
    try:
        lue = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(lue, dict) or lue.get("taille") != taille or lue.get("empreinte") != empreinte:
        return None
    return lue


def pre_tir(
    *,
    taille: str = "smoke",
    workers: int = 2,
    etapes: Sequence[str] = (),
    dossier: Path | None = None,
    etiquette: str = "",
    reprendre: bool = False,
    journal: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Joue les étapes demandées (toutes par défaut) et écrit le rapport dans `dossier`.

    Le rapport réunit les étapes jouées cette fois et celles déjà écrites dans le dossier à la même
    taille par le même code : rejouer une seule étape ne fait pas perdre les autres.
    """
    if taille not in TAILLES:
        raise ValueError(f"Taille inconnue : {taille!r}. Tailles : {', '.join(TAILLES)}")
    inconnues = [e for e in etapes if e not in NOMS]
    if inconnues:
        raise ValueError(f"Étapes inconnues : {inconnues}. Étapes : {', '.join(NOMS)}")
    choisies = [e for e in ETAPES if not etapes or e.nom in etapes]
    nom = etiquette or _git_head_sha()
    base = dossier if dossier is not None else ROOT / (".tmp_runs/pre_tir" if taille == "smoke" else "data/digests/pre_tir")
    etapes_dir = base / f"etapes_{taille}"
    etapes_dir.mkdir(parents=True, exist_ok=True)
    empreinte = empreinte_de_mesure()[:16]
    dire = journal if journal is not None else (lambda _ligne: None)
    t0 = time.perf_counter()
    fiches: dict[str, Any] = {}
    echecs: list[str] = []
    for rang, etape in enumerate(choisies, start=1):
        fichier = etapes_dir / f"{etape.nom}.json"
        deja = _lire_etape(fichier, taille, empreinte) if reprendre else None
        if deja is not None:
            fiche: dict[str, Any] = deja
            dire(f"[{rang}/{len(choisies)}] {etape.titre} : déjà jouée ({fiche['secondes']} s), reprise")
        else:
            dire(f"[{rang}/{len(choisies)}] {etape.titre} : en cours")
            t1 = time.perf_counter()
            fiche = {"etape": etape.nom, "titre": etape.titre, "taille": taille, "empreinte": empreinte}
            try:
                resultat, texte = etape.jouer(taille, max(1, int(workers)))
            except _PANNES as exc:
                # Une étape en échec ne doit pas faire perdre les heures de jeu des autres : elle est
                # consignée, n'est pas écrite sur disque, et sera rejouée à la reprise.
                # La fin de la trace dit où chercher ; celle d'un processus de travail y est jointe par Python
                trace = "".join(traceback.format_exception(exc))[-TRACE_MAX:]
                fiche.update(
                    secondes=round(time.perf_counter() - t1, 1),
                    texte=f"Étape en échec : {type(exc).__name__} : {exc}\n{trace}",
                    resultat=None,
                    echec=True,
                )
                echecs.append(etape.nom)
                dire(f"[{rang}/{len(choisies)}] {etape.titre} : ÉCHEC ({type(exc).__name__} : {exc})")
            else:
                fiche.update(secondes=round(time.perf_counter() - t1, 1), texte=texte, resultat=resultat)
                # Écriture en deux temps : une coupure ne laisse jamais une fiche tronquée
                provisoire = fichier.with_suffix(".json.tmp")
                provisoire.write_text(
                    json.dumps(fiche, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n"
                )
                os.replace(provisoire, fichier)
                dire(f"[{rang}/{len(choisies)}] {etape.titre} : finie en {fiche['secondes']} s")
        fiches[etape.nom] = fiche
    # Les étapes non demandées cette fois, mais déjà jouées à cette taille par ce code, restent au rapport
    for etape in ETAPES:
        if etape.nom not in fiches:
            ancienne = _lire_etape(etapes_dir / f"{etape.nom}.json", taille, empreinte)
            if ancienne is not None:
                fiches[etape.nom] = ancienne
    fiches = {e.nom: fiches[e.nom] for e in ETAPES if e.nom in fiches}
    rapport = {
        "schema": SCHEMA,
        "etiquette": nom,
        "taille": taille,
        "etapes": fiches,
        "echecs": echecs,
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "code_de_mesure_sha256": empreinte,
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": max(1, int(workers)),
            "secondes": round(time.perf_counter() - t0, 1),
            "secondes_de_jeu": round(sum(float(f["secondes"]) for f in fiches.values()), 1),
        },
    }
    rapport["fichiers"] = ecrire_rapport(rapport, base)
    return rapport


def ecrire_rapport(rapport: dict[str, Any], dossier: Path) -> list[str]:
    """Écrit le rapport Markdown et le rapport JSON ; rend les fichiers écrits.

    Le rapport complet de la campagne d'origine est écrit dans un fichier à part, pour que le rapport
    JSON du pré-tir reste lisible. Le rapport passé en argument n'est pas modifié.
    """
    dossier.mkdir(parents=True, exist_ok=True)
    suffixe = f"{rapport['etiquette']}_{rapport['taille']}"
    racine = dossier / f"pre_tir_{suffixe}"
    fichiers = [str(racine.with_suffix(".md")), str(racine.with_suffix(".json"))]
    etapes = dict(rapport["etapes"])
    campagne = etapes.get("campagne")
    if campagne is not None and isinstance(campagne.get("resultat"), dict) and "digest" in campagne["resultat"]:
        a_part = dossier / f"campagne_{suffixe}.json"
        a_part.write_text(
            json.dumps(campagne["resultat"]["digest"], ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        resume = {k: v for k, v in campagne["resultat"].items() if k != "digest"}
        etapes["campagne"] = {**campagne, "resultat": {**resume, "rapport_complet": a_part.name}}
        fichiers.append(str(a_part))
    allege = {**rapport, "etapes": etapes}
    racine.with_suffix(".json").write_text(
        json.dumps(allege, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n"
    )
    racine.with_suffix(".md").write_text(rendre_rapport(rapport), encoding="utf-8", newline="\n")
    return fichiers


def assembler(rapports: Sequence[dict[str, Any]], *, etiquette: str = "", dossier: Path | None = None) -> dict[str, Any]:
    """Réunit plusieurs rapports partiels du pré-tir (joués avec `--etapes`) en un seul, et l'écrit.

    Sert au tir complet joué en plusieurs tirs à la demande lancés en même temps. Les rapports
    doivent avoir la même taille et le même code de mesure, et aucune étape en double.
    """
    if not rapports:
        raise ValueError("Aucun rapport à réunir")
    if any(r.get("schema") != SCHEMA for r in rapports):
        raise ValueError(f"Chaque rapport doit être un rapport de pré-tir ({SCHEMA})")
    tailles = sorted({str(r["taille"]) for r in rapports})
    codes = sorted({str(r["tracabilite"].get("code_de_mesure_sha256")) for r in rapports})
    if len(tailles) != 1:
        raise ValueError(f"Les rapports n'ont pas la même taille : {tailles}")
    if len(codes) != 1:
        raise ValueError(f"Les rapports n'ont pas été joués par le même code de mesure : {codes}")
    fiches: dict[str, Any] = {}
    for r in rapports:
        for nom, fiche in r["etapes"].items():
            if nom in fiches:
                raise ValueError(f"L'étape {nom!r} figure dans deux rapports")
            fiches[nom] = fiche
    etapes = {e.nom: fiches[e.nom] for e in ETAPES if e.nom in fiches}
    traces = [r["tracabilite"] for r in rapports]
    rapport: dict[str, Any] = {
        "schema": SCHEMA,
        "etiquette": etiquette or str(rapports[0]["etiquette"]),
        "taille": tailles[0],
        "etapes": etapes,
        "echecs": [nom for nom, fiche in etapes.items() if fiche.get("echec")],
        "etapes_manquantes": [e.nom for e in ETAPES if e.nom not in fiches],
        "tracabilite": {
            "commit": ", ".join(sorted({str(t["commit"]) for t in traces})),
            "engine_bots_sha256": ", ".join(sorted({str(t["engine_bots_sha256"]) for t in traces})),
            "code_de_mesure_sha256": codes[0],
            "python": ", ".join(sorted({str(t["python"]) for t in traces})),
            "workers": max(int(t["workers"]) for t in traces),
            "secondes": round(sum(float(t["secondes"]) for t in traces), 1),
            "secondes_de_jeu": round(sum(float(t["secondes_de_jeu"]) for t in traces), 1),
            "rapports_reunis": len(rapports),
        },
    }
    base = dossier if dossier is not None else ROOT / "data/digests/pre_tir"
    rapport["fichiers"] = ecrire_rapport(rapport, base)
    return rapport


def rendre_rapport(rapport: dict[str, Any]) -> str:
    """Rapport Markdown : une fiche par étape, avec le constat texte de la mesure."""
    tr = rapport["tracabilite"]
    origine = (
        f"Commit {tr['commit']}, code {tr['engine_bots_sha256']}, {tr['python']}, {tr['workers']} processus, "
        f"{tr['secondes_de_jeu']} s de jeu."
    )
    lecture = (
        "Chaque fiche est le constat d'une mesure du labo. Les écarts sont en arbres au score officiel, avec leur "
        "intervalle à 95 %. Mode d'emploi et limites de chaque mesure : `docs/METHODE_LABO.md`."
    )
    lines = [f"# Pré-tir « {rapport['etiquette']} », taille {rapport['taille']}", "", origine, "", lecture, ""]
    if tr.get("rapports_reunis"):
        lines.extend([f"Rapport réuni à partir de {tr['rapports_reunis']} tirs joués en même temps, par le même code de mesure.", ""])
    if rapport.get("etapes_manquantes"):
        lines.extend([f"**Étapes absentes de ce rapport : {', '.join(rapport['etapes_manquantes'])}.**", ""])
    if rapport["echecs"]:
        lines.extend([f"**Étapes en échec, à rejouer avec `--reprendre` : {', '.join(rapport['echecs'])}.**", ""])
    for fiche in rapport["etapes"].values():
        lines.extend([f"## {fiche['titre']}", "", f"Durée : {fiche['secondes']} s.", "", "```text", fiche["texte"], "```", ""])
    return "\n".join(lines)


__all__ = [
    "ETAPES",
    "NOMS",
    "REGLAGES",
    "SCHEMA",
    "TAILLES",
    "Etape",
    "assembler",
    "ecrire_rapport",
    "empreinte_de_mesure",
    "pre_tir",
    "rendre_rapport",
]
