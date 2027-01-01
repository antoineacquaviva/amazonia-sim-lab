"""Labo de mesure : compare deux variantes du jeu sur tirages identiques (voir campaigns/labo.py).

Exemples :
    labo.py comparer --variante forbid_infiltrer=true
    labo.py comparer --variante 'chiffres_graves=[1,2,2,3,3]' --robuste --budget-s 180
    labo.py comparer --reference-bot B3_ATTENTIF --variante-bot B4_EXPERT
    labo.py tuile "#17"
    labo.py examen --bots B3_ATTENTIF
    labo.py epreuve --candidats B3_ATTENTIF,B4_EXPERT --positions 24
    labo.py chance --bots B2_FAMILIAL,B3_ATTENTIF
    labo.py synergies --paire "#02,#06"
    labo.py apport
    labo.py enjeux
    labo.py usages --usages construction,entraide,tambour
    labo.py causes --bots B1_DEBUTANT,B3_ATTENTIF
    labo.py options
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bots import AGENT_KINDS
from campaigns.labo import (
    OBJECTIFS_TROIS,
    Bras,
    compare,
    config_defaults,
    examen_tuiles,
    parse_overrides,
    render_examen,
    render_text,
)
from engine.assises import DIFFICULTIES

BUDGET_LOCAL_MAX_S = 180.0
_CHANCE_PARTIES_PAR_TABLE_MAX = 64  # pioches × dés × répliques, hors VM (32 par défaut)
_SUITES_LENTES: frozenset[str] = frozenset(
    ("B4_EXPERT", "B4_SANS_APPARIEMENT", "B5_QUASI_OPTIMAL", "H1_PARAVENTS_OUVERTS")
)


def _add_common(sub: argparse.ArgumentParser) -> None:
    sub.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    sub.add_argument(
        "--bots", default=None, help="Bots des cellules, séparés par des virgules (défaut : B4_EXPERT)."
    )
    sub.add_argument(
        "--objectifs",
        default=None,
        help="Objectifs des bots, séparés par des virgules, ou « trois » (défaut : EQUILIBRE).",
    )
    sub.add_argument(
        "--robuste",
        action="store_true",
        help="Deux familles de bots (B4_EXPERT, B3_ATTENTIF) et les trois objectifs (décision 13).",
    )
    sub.add_argument("--seuil", type=float, default=1.0, help="Plus petit écart qui compte, en arbres.")
    sub.add_argument("--precision", type=float, default=None, help="Demi-largeur d'IC à 95 %% visée, en arbres (défaut : la moitié du seuil).")
    sub.add_argument("--max-paires", type=int, default=768, help="Plafond de paires par cellule.")
    sub.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (le premier regard de 24 paires est toujours joué).")
    sub.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    sub.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    sub.add_argument(
        "--avec-tuiles",
        default="",
        help="Ne garder que les tables où ces tuiles siègent (numéros séparés par des virgules, ex. 07).",
    )
    sub.add_argument(
        "--sans-tuiles",
        default="",
        help="Ne garder que les tables où aucune de ces tuiles ne siège (ex. 07,16).",
    )
    sub.add_argument("--workers", type=int, default=2)
    sub.add_argument("--graine", type=int, default=20261223)
    sub.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    sub.add_argument("--json", action="store_true", help="Affiche le constat complet en JSON.")
    sub.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le constat JSON dans ce fichier.")


def _run(args: argparse.Namespace, reference: Bras, variante: Bras) -> int:
    if _budget_refuse(args):
        return 2
    if args.robuste and (args.bots is not None or args.objectifs is not None):
        raise ValueError("--robuste fixe déjà les bots et les objectifs : retire --bots et --objectifs")
    if args.robuste:
        bots = ["B4_EXPERT", "B3_ATTENTIF"]
        objectifs = list(OBJECTIFS_TROIS)
    else:
        raw_bots = "B4_EXPERT" if args.bots is None else args.bots
        bots = [b.strip() for b in raw_bots.split(",") if b.strip()]
        raw_obj = "EQUILIBRE" if args.objectifs is None else args.objectifs
        objectifs = (
            list(OBJECTIFS_TROIS)
            if raw_obj == "trois"
            else [o.strip() for o in raw_obj.split(",") if o.strip()]
        )
    result = compare(
        reference,
        variante,
        bots=bots,
        objectifs=objectifs,
        seuil_arbres=args.seuil,
        precision_arbres=args.precision,
        max_pairs=args.max_paires,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
        avec_tuiles=_tuiles(args.avec_tuiles),
        sans_tuiles=_tuiles(args.sans_tuiles),
    )
    _emit(args, result, render_text(result))
    return 0


def _tuiles(texte: str) -> list[str]:
    """« 07,16 » ou « #07,#16 » -> identifiants du catalogue."""
    return ["#" + m.strip().lstrip("#").zfill(2) for m in texte.split(",") if m.strip()]


def _budget_refuse(args: argparse.Namespace) -> bool:
    if not math.isfinite(args.budget_s) or args.budget_s < 0.0:
        print(f"Budget invalide : {args.budget_s}. Donne un nombre de secondes, zéro ou plus.", file=sys.stderr)
        return True
    if args.budget_s > BUDGET_LOCAL_MAX_S and not args.vm:
        print(
            f"Budget de {args.budget_s:.0f} s refusé hors VM (plafond {BUDGET_LOCAL_MAX_S:.0f} s). "
            "Sur la VM de campagne, ajoute --vm.",
            file=sys.stderr,
        )
        return True
    return False


_ARGV: list[str] = []


def _emit(args: argparse.Namespace, result: dict[str, Any], text: str) -> None:
    raw = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    if args.sortie is not None:
        args.sortie.parent.mkdir(parents=True, exist_ok=True)
        args.sortie.write_text(raw + "\n", encoding="utf-8", newline="\n")
    if args.json:
        print(raw)
    else:
        from scripts import verbes

        print(verbes.constat(args, result, text, _ARGV))


def _run_examen(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from engine.catalog import ALL_TILE_IDS

    tiles = (
        list(ALL_TILE_IDS)
        if args.tuiles == "toutes"
        else [t.strip() for t in args.tuiles.split(",") if t.strip()]
    )
    result = examen_tuiles(
        bots=[b.strip() for b in args.bots.split(",") if b.strip()],
        tiles=tiles,
        pairs=args.paires,
        seuil_arbres=args.seuil,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        workers=args.workers,
        base_seed=args.graine,
    )
    _emit(args, result, render_examen(result))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Labo de mesure : écart apparié entre deux variantes, avec intervalle et verdict."
    )
    subs = parser.add_subparsers(dest="commande", required=True)

    p_cmp = subs.add_parser("comparer", help="Compare une variante à une référence.")
    p_cmp.add_argument("--reference", nargs="*", default=[], metavar="CLE=VALEUR")
    p_cmp.add_argument("--variante", nargs="*", default=[], metavar="CLE=VALEUR")
    p_cmp.add_argument("--reference-bot", default=None, choices=AGENT_KINDS)
    p_cmp.add_argument("--variante-bot", default=None, choices=AGENT_KINDS)
    _add_common(p_cmp)

    p_tile = subs.add_parser(
        "tuile", help="Valeur du pouvoir d'une tuile : jeu normal moins tuile neutralisée."
    )
    p_tile.add_argument("tuile", help="Identifiant de la tuile, par exemple \"#17\".")
    _add_common(p_tile)

    p_exam = subs.add_parser(
        "examen", help="État des lieux : chaque tuile est-elle bâtie, et que vaut son pouvoir ?"
    )
    p_exam.add_argument("--bots", default="B3_ATTENTIF", help="Bots, séparés par des virgules.")
    p_exam.add_argument("--tuiles", default="toutes", help="« toutes », ou des identifiants séparés par des virgules.")
    p_exam.add_argument("--paires", type=int, default=96, help="Paires par tuile (fixe, sans arrêt anticipé).")
    p_exam.add_argument("--seuil", type=float, default=1.0, help="Plus petit écart qui compte, en arbres.")
    p_exam.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes.")
    p_exam.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_exam.add_argument("--workers", type=int, default=2)
    p_exam.add_argument("--graine", type=int, default=20261223)
    p_exam.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_exam.add_argument("--json", action="store_true", help="Affiche l'état des lieux complet en JSON.")
    p_exam.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_epr = subs.add_parser(
        "epreuve", help="Épreuve de la première pose : quelle pose rapporte le plus, et le bot la choisit-il ?"
    )
    p_epr.add_argument("--candidats", default="B3_ATTENTIF", help="Bots interrogés, séparés par des virgules.")
    p_epr.add_argument("--suite", default="B3_ATTENTIF", help="Bot qui joue la suite de la partie.")
    p_epr.add_argument(
        "--positions-par",
        default="TEMOIN_BATISSEUR",
        help="Qui produit les positions : le bot témoin (identique sur toute branche) ou un bot du panel.",
    )
    p_epr.add_argument("--tuiles", default="toutes", help="« toutes », ou des identifiants séparés par des virgules.")
    p_epr.add_argument("--positions", type=int, default=24, help="Positions de jeu étudiées.")
    p_epr.add_argument("--mondes", type=int, default=12, help="Tirages cachés rejoués par cas (nombre pair).")
    p_epr.add_argument("--max-essais", type=int, default=6000, help="Tirages essayés par position pour retrouver la vue du joueur.")
    p_epr.add_argument("--tours", default="2,3,4,5,6,7", help="Tours étudiés, séparés par des virgules.")
    p_epr.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes.")
    p_epr.add_argument("--workers", type=int, default=2)
    p_epr.add_argument("--graine", type=int, default=20261223)
    p_epr.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_epr.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_epr.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_banc = subs.add_parser(
        "banc", help="Banc commun aux branches (voir scripts/banc.py) : échelle, tuiles bâties, épreuve, témoins."
    )
    p_banc.add_argument("--taille", default="court", choices=("essai", "court", "complet"))
    p_banc.add_argument("--etiquette", default="", help="Nom de la version mesurée (défaut : le commit).")
    p_banc.add_argument("--workers", type=int, default=2)
    p_banc.add_argument("--graine", type=int, default=20261223)
    p_banc.add_argument("--vm", action="store_true", help="Autorise les tailles court et complet (VM ou tir à la demande).")
    p_banc.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_banc.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_ch = subs.add_parser(
        "chance",
        help="Part de la chance : d'où vient la variance du score, et ce qu'elle laisse voir du niveau des joueurs.",
    )
    p_ch.add_argument(
        "--bots",
        default="B2_FAMILIAL,B3_ATTENTIF",
        help="Niveaux de joueurs, du plus faible au plus fort, séparés par des virgules.",
    )
    p_ch.add_argument("--jeu", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu mesuré (voir « options »).")
    p_ch.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_ch.add_argument("--tables", type=int, default=48, help="Tables jouées (un cercle de Peuples et une difficulté).")
    p_ch.add_argument("--pioches", type=int, default=4, help="Pioches croisées avec les dés, par table.")
    p_ch.add_argument("--des", type=int, default=4, help="Lancers de dés croisés avec les pioches, par table.")
    p_ch.add_argument("--repliques", type=int, default=2, help="Parties par rencontre, graines de bot différentes.")
    p_ch.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (les 16 premières tables sont toujours jouées).")
    p_ch.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_ch.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_ch.add_argument("--workers", type=int, default=2)
    p_ch.add_argument("--graine", type=int, default=20261223)
    p_ch.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_ch.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_ch.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_sy = subs.add_parser(
        "synergies",
        help="Synergies entre tuiles : deux pouvoirs valent-ils plus, ou moins, ensemble que séparément ?",
    )
    p_sy.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot qui joue toutes les parties.")
    p_sy.add_argument("--paire", default="", help="Deux tuiles, « #02,#06 » : mesure directe en plan 2 × 2, sans dépistage.")
    p_sy.add_argument(
        "--tuiles",
        default="",
        help="Tuiles imposées, « #17 » : seules les tables qui les contiennent sont jouées, et seules leurs paires sont mesurées.",
    )
    p_sy.add_argument("--jeu", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu mesuré (voir « options »).")
    p_sy.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_sy.add_argument("--blocs", type=int, default=96, help="Blocs du dépistage (une table, un tirage), ou blocs du plan 2 × 2 avec --paire.")
    p_sy.add_argument("--confirmer", type=int, default=3, help="Paires les plus fortes rejouées en plan 2 × 2 sur des tirages neufs.")
    p_sy.add_argument("--blocs-confirmation", type=int, default=96, help="Blocs du plan 2 × 2 de chaque paire confirmée.")
    p_sy.add_argument("--seuil", type=float, default=1.0, help="Plus petit indice qui compte, en arbres.")
    p_sy.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (les 16 premiers blocs sont toujours joués).")
    p_sy.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_sy.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_sy.add_argument("--workers", type=int, default=2)
    p_sy.add_argument("--graine", type=int, default=20261223)
    p_sy.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_sy.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_sy.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_ap = subs.add_parser(
        "apport",
        help="Apport de chaque Peuple : ce que la table perd quand son siège joue de façon neutre.",
    )
    p_ap.add_argument("--fort", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot du jeu fort.")
    p_ap.add_argument("--neutre", default="B1_DEBUTANT", choices=AGENT_KINDS, help="Bot du jeu neutre.")
    p_ap.add_argument("--jeu", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu mesuré (voir « options »).")
    p_ap.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_ap.add_argument("--blocs", type=int, default=96, help="Blocs joués (une table, un tirage, toutes les équipes mixtes).")
    p_ap.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (les 16 premiers blocs sont toujours joués).")
    p_ap.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_ap.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_ap.add_argument("--workers", type=int, default=2)
    p_ap.add_argument("--graine", type=int, default=20261223)
    p_ap.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_ap.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_ap.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_en = subs.add_parser(
        "enjeux",
        help="Enjeu des décisions : ce que coûte de jouer au hasard chaque type de décision, puis chaque tour.",
    )
    p_en.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot qui joue la partie de base.")
    p_en.add_argument("--jeu", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu mesuré (voir « options »).")
    p_en.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_en.add_argument("--blocs", type=int, default=96, help="Blocs joués (une table, un tirage, 15 parties).")
    p_en.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (les 16 premiers blocs sont toujours joués).")
    p_en.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_en.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_en.add_argument("--workers", type=int, default=2)
    p_en.add_argument("--graine", type=int, default=20261223)
    p_en.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_en.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_en.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_ca = subs.add_parser(
        "causes",
        help="Cause des défaites : où passent les arbres, et ce que devient chaque machine piochée.",
    )
    p_ca.add_argument(
        "--bots",
        default="B1_DEBUTANT,B3_ATTENTIF",
        help="Bots comparés, séparés par des virgules (écarts entre voisins ; avec --variante, écart variante moins base pour chacun).",
    )
    p_ca.add_argument("--jeu", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu de base (voir « options »).")
    p_ca.add_argument("--variante", nargs="*", default=[], metavar="CLE=VALEUR", help="Options ajoutées au jeu de base pour le second bras.")
    p_ca.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_ca.add_argument("--parties", type=int, default=192, help="Parties par bras.")
    p_ca.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (les 24 premières parties sont toujours jouées).")
    p_ca.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_ca.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_ca.add_argument("--workers", type=int, default=2)
    p_ca.add_argument("--graine", type=int, default=20261223)
    p_ca.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_ca.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_ca.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_us = subs.add_parser(
        "usages",
        help="Usage des pions : où vont les poses, et ce que perd la table privée de chaque usage.",
    )
    p_us.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot qui joue la partie de base.")
    p_us.add_argument("--usages", default="", help="Privations à jouer, séparées par des virgules (défaut : toutes).")
    p_us.add_argument("--peuple", default="", help="Ne priver que ce Peuple, sur les tables où il siège.")
    p_us.add_argument("--jeu", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu mesuré (voir « options »).")
    p_us.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_us.add_argument("--blocs", type=int, default=96, help="Blocs joués (une table, un tirage, une partie par privation).")
    p_us.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes (les 16 premiers blocs sont toujours joués).")
    p_us.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_us.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_us.add_argument("--workers", type=int, default=2)
    p_us.add_argument("--graine", type=int, default=20261223)
    p_us.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_us.add_argument("--json", action="store_true", help="Affiche le résultat complet en JSON.")
    p_us.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_d3a = subs.add_parser(
        "banc-d3a",
        help="Banc Volet 3A : maintien après Parade, machine couchée et profils de piste.",
    )
    p_d3a.add_argument("--pistes", default="toutes", help="Profils de piste CSV, ou « toutes ».")
    p_d3a.add_argument("--maintien", default="tous", help="true, false, CSV, ou « tous ».")
    p_d3a.add_argument("--couche", default="tous", help="aucun, super, toute, CSV, ou « tous ».")
    p_d3a.add_argument(
        "--bots",
        default="B1_DEBUTANT,B3_ATTENTIF,B4_EXPERT",
        help="Bots évalués, séparés par des virgules.",
    )
    p_d3a.add_argument("--paires", type=int, default=192, help="Paires CRN stratifiées (8 strates égales).")
    p_d3a.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes.")
    p_d3a.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_d3a.add_argument("--workers", type=int, default=2)
    p_d3a.add_argument("--graine", type=int, default=20261223)
    p_d3a.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_d3a.add_argument("--json", action="store_true", help="Affiche le constat complet en JSON.")
    p_d3a.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_d3b = subs.add_parser(
        "banc-d3b",
        help="Banc Volet 3B : remparts des trois peuples, permutation #16/#19 et recul sur Parade.",
    )
    p_d3b.add_argument(
        "--presets",
        default="tous",
        help="Profils CSV parmi socle,recul_seul,noyau,noyau_recul,noyau_ibijau,noyau_ins2,complet_epure,complet_recul ou « tous ».",
    )
    p_d3b.add_argument(
        "--bots",
        default="B1_DEBUTANT,B3_ATTENTIF,B4_EXPERT",
        help="Bots évalués, séparés par des virgules.",
    )
    p_d3b.add_argument("--paires", type=int, default=192, help="Paires CRN stratifiées (8 strates égales).")
    p_d3b.add_argument("--budget-s", type=float, default=120.0, help="Budget de temps, en secondes.")
    p_d3b.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_d3b.add_argument("--workers", type=int, default=2)
    p_d3b.add_argument("--graine", type=int, default=20261223)
    p_d3b.add_argument("--vm", action="store_true", help="Lève le plafond de budget local (VM de campagne).")
    p_d3b.add_argument("--json", action="store_true", help="Affiche le constat complet en JSON.")
    p_d3b.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_ep = subs.add_parser(
        "etalonnage-presages",
        help="Marche 1 : étalonnage des seuils 3J/4J/5J/6J des 9 Présages (débits T1..T7 + vérification active).",
    )
    p_ep.add_argument(
        "--profils",
        default="B6_ROLLOUT,B4_EXPERT,B3_ATTENTIF",
        help="Profils bots vérifiés en arrêt actif, séparés par des virgules.",
    )
    p_ep.add_argument(
        "--profil-debit",
        default="",
        help="Profil juge utilisé pour le Volet A (débit naturel sur 7 tours). Défaut : premier de --profils.",
    )
    p_ep.add_argument("--graines-debit", type=int, default=1, help="Graines par départ forcé pour le débit.")
    p_ep.add_argument("--graines-verif", type=int, default=1, help="Graines par départ pour la vérification active.")
    p_ep.add_argument("--grille", default="", help="Chemin ou JSON d'une grille fixe {id: [s3,s4,s5,s6]}.")
    p_ep.add_argument("--skip-debit", action="store_true", help="Ignore le Volet A (utile avec --grille).")
    p_ep.add_argument("--mode-debit-seulement", action="store_true", help="Exécute uniquement les Volets A et B.")
    p_ep.add_argument("--limite-cercles", type=int, default=0, help="Sous-ensemble stratifié pour smoke test.")
    p_ep.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_ep.add_argument("--workers", type=int, default=2)
    p_ep.add_argument("--graine", type=int, default=20261229)
    p_ep.add_argument("--budget-s", type=float, default=120.0)
    p_ep.add_argument("--vm", action="store_true")
    p_ep.add_argument("--json", action="store_true")
    p_ep.add_argument("--sortie", type=Path, default=None)

    p_m2 = subs.add_parser(
        "marche2-candidat",
        help="Marche 2 : exécution des volets v1a/p1/p2/p3/v2 sous FactJournal (hors réserve M4).",
    )
    p_m2.add_argument(
        "--volet",
        required=True,
        choices=(
            "v1a-socle",
            "p1-ablation",
            "p2-rejeux",
            "p3-cooperation",
            "p3-clandestin",
            "v2-difficile",
            "menace-piste",
            "films-zones",
        ),
    )
    p_m2.add_argument("--profils", default="B3_ATTENTIF", help="Profils bots séparés par des virgules.")
    p_m2.add_argument(
        "--partenaire",
        default="B6_ROLLOUT",
        help="Profil partenaire pour p3-clandestin (défaut : B6_ROLLOUT).",
    )
    p_m2.add_argument(
        "--profils-graines",
        default="",
        help="Profils et nombres de graines par profil (ex. B1_DEBUTANT:2,B6_ROLLOUT_X4:1).",
    )
    p_m2.add_argument("--plans", default="naturel,force", help="Plans pour v1a-socle (naturel,force).")
    p_m2.add_argument("--tuiles", default="toutes", help="Tuiles pour p1-ablation (toutes, 01-15, #01,#02).")
    p_m2.add_argument("--graines", type=int, default=1, help="Répétitions par départ.")
    p_m2.add_argument("--decisions-par-profil", type=int, default=36, help="Décisions P2 par profil.")
    p_m2.add_argument("--k-avenirs", type=int, default=6, help="Avenirs communs P2.")
    p_m2.add_argument("--max-options-p2", type=int, default=24, help="Plafond d'options légales pour P2.")
    p_m2.add_argument("--limite-cercles", type=int, default=0, help="Sous-ensemble stratifié pour essai local.")
    p_m2.add_argument("--tailles", default="", help="Ne joue que ces nombres de joueurs (ex. 3 ou 3,6) ; vide : toutes.")
    p_m2.add_argument("--reglage", default="", help="Réglage Marche 3 optionnel (C0..C9 ou nom complet).")
    p_m2.add_argument(
        "--sans-arret-presage",
        action="store_true",
        help="Joue 7 tours pleins sans arrêt anticipé par Présage (trace fin d'Assaut t=1..7).",
    )
    p_m2.add_argument(
        "--presage-seuils-json",
        default="",
        help="Grille optionnelle JSON {id: [s3,s4,s5,s6]} passée à presage_seuils_override.",
    )
    p_m2.add_argument(
        "--config-json",
        default="",
        help="Objet JSON d'options supplémentaires passées à GameConfig.",
    )
    p_m2.add_argument("--journals-gz", type=Path, default=None, help="Chemin du fichier .journals.jsonl.gz.")
    p_m2.add_argument("--question", default="", help="Question de conception, recopiée dans le constat.")
    p_m2.add_argument("--workers", type=int, default=2)
    p_m2.add_argument("--graine", type=int, default=20261229)
    p_m2.add_argument("--budget-s", type=float, default=120.0)
    p_m2.add_argument("--vm", action="store_true")
    p_m2.add_argument("--json", action="store_true")
    p_m2.add_argument("--sortie", type=Path, default=None)

    p_pt = subs.add_parser(
        "pretir",
        help="Pré-tir : la campagne d'origine et toutes les mesures du labo, en un seul rapport (voir scripts/pre_tir.py).",
    )
    p_pt.add_argument("--taille", default="smoke", choices=("smoke", "agile", "full"), help="smoke partout ; agile et full sur la VM.")
    p_pt.add_argument("--etapes", default="", help="Étapes à jouer, séparées par des virgules (défaut : toutes).")
    p_pt.add_argument("--etiquette", default="", help="Nom de la version mesurée (défaut : le commit).")
    p_pt.add_argument("--workers", type=int, default=2)
    p_pt.add_argument("--vm", action="store_true", help="Autorise les tailles agile et full (VM, ou tir à la demande).")
    p_pt.add_argument("--json", action="store_true", help="Affiche le rapport complet en JSON.")
    p_pt.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le rapport JSON dans ce fichier.")

    from campaigns.study import BOTS as STUDY_BOTS
    from campaigns.study import STUDIES as STUDY_NAMES

    for verbe, aide in (
        ("explorer", "Explore une idée sur une table : rapide, rejouable, jamais une conclusion."),
        ("etude", "Ancien nom de « explorer » : même commande."),
    ):
        p_et = subs.add_parser(verbe, help=aide)
        p_et.add_argument("etude", choices=STUDY_NAMES, help="Nom de l'étude ciblée.")
        p_et.add_argument("--circle", "--cercle", dest="circle", default=None, help="Cercle canonique (défaut : N4-MROH).")
        p_et.add_argument("--difficulty", "--difficulte", dest="difficulty", default=None, choices=("NORMAL", "DIFFICILE"))
        p_et.add_argument("--bot", "--bots", dest="bot", default=None, choices=(*STUDY_BOTS, *STUDY_BOTS.values()))
        p_et.add_argument("--pairs", "--paires", "--max-paires", dest="pairs", type=int, default=None, help="Nombre de paires (1 à 32, défaut : 4).")
        p_et.add_argument("--seed", "--graine", dest="seed", type=int, default=None, help="Graine de départ.")
        p_et.add_argument("--tile", "--tuile", dest="tile", type=str, default=None, help="Numéro de tuile (avec ou sans #).")
        p_et.add_argument("--other-tile", "--autre-tuile", dest="other_tile", type=str, default=None, help="Seconde tuile pour synergie (avec ou sans #).")
        p_et.add_argument("--case", "--cas", dest="case", type=int, default=None, help="Détail d'une paire (à partir de 1).")
        p_et.add_argument("--tables", type=Path, default=None, help="CSV anonyme des parties humaines.")
        p_et.add_argument("--json", action="store_true", help="Affiche la synthèse compacte en JSON.")
        p_et.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    p_rj = subs.add_parser(
        "rejouer",
        help="Recalcule une étude à partir de son identifiant de rejeu, sans lire le cache.",
    )
    p_rj.add_argument("token", help="Identifiant sr2.<empreinte>... produit par etude ou --study.")
    p_rj.add_argument("--case", type=int, default=None, help="Détail d'une paire (à partir de 1).")
    p_rj.add_argument("--tables", type=Path, default=None, help="CSV anonyme des parties humaines.")
    p_rj.add_argument("--json", action="store_true", help="Affiche la synthèse compacte en JSON.")
    p_rj.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le JSON dans ce fichier.")

    subs.add_parser("options", help="Liste les options réglables et leur valeur par défaut.")

    p_co = subs.add_parser(
        "consulter",
        help="Cherche dans le registre ce qui a déjà été mesuré, sans rien jouer.",
    )
    p_co.add_argument("mots", nargs="*", help="Mots du jeu : Tambour, « Au loin », #23, un bot, une option…")
    p_co.add_argument("--fiche", default=None, help="Affiche une fiche en entier, par son identifiant.")
    p_co.add_argument("--tout", action="store_true", help="Toutes les mesures trouvées, sans limite de lignes.")
    p_co.add_argument("--hors-ligne", action="store_true", help="Lit la copie locale du registre, sans le rapatrier.")
    p_co.add_argument(
        "--detail",
        default=None,
        metavar="SOURCE",
        help="Chiffres d'un fichier complet (source du registre, ou fichier local) qui contiennent les mots.",
    )
    p_ab = subs.add_parser(
        "ablation",
        help="Registre comparatif d'ablation « Poids / Intérêt » (Phase 0 C2, inactif par défaut).",
    )
    p_ab.add_argument("--reference", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu de référence.")
    p_ab.add_argument("--ablation", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du jeu ablaté.")
    p_ab.add_argument("--tuile", default=None, help="Tuile neutralisée dans le bras ablaté (ex. \"#07\").")
    p_ab.add_argument("--nom", default=None, help="Nom court de la brique évaluée.")
    p_ab.add_argument("--regle-dediee", action="store_true", help="Signale que la brique repose sur une règle dédiée.")
    p_ab.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot utilisé pour les paires.")
    p_ab.add_argument("--tables", type=int, default=12, help="Nombre de tables équilibrées (défaut : 12).")
    p_ab.add_argument("--graines", type=int, default=1, help="Graines appariées par départ.")
    p_ab.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_ab.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_ab.add_argument("--graine", type=int, default=20261227)
    p_ab.add_argument("--json", action="store_true", help="Affiche le rapport complet en JSON.")
    p_ab.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le rapport JSON dans ce fichier.")

    p_se = subs.add_parser(
        "sonde-enjeux",
        help="Sonde d'enjeu décisionnel « Vrai choix vs Hasard » (< 0.25 arbre, Phase 0 C2).",
    )
    p_se.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot sondé.")
    p_se.add_argument("--tables", type=int, default=8, help="Nombre de tables équilibrées (défaut : 8).")
    p_se.add_argument("--graines", type=int, default=1, help="Graines par départ.")
    p_se.add_argument("--taux-echantillonnage", type=float, default=0.25, help="Fraction de décisions sondées dans ]0, 1].")
    p_se.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_se.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_se.add_argument("--graine", type=int, default=20261227)
    p_se.add_argument("--json", action="store_true", help="Affiche le rapport complet en JSON.")
    p_se.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le rapport JSON dans ce fichier.")

    p_eq = subs.add_parser(
        "equilibre-recale",
        help="Comparateur recalé à difficulté égale (Brut vs Recalé, sans note unique, Phase 0 C2).",
    )
    p_eq.add_argument("--temoin", nargs="*", default=[], metavar="CLE=VALEUR", help="Options du témoin T.")
    p_eq.add_argument("--variante", nargs="*", default=[], metavar="CLE=VALEUR", help="Options de la variante V.")
    p_eq.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot principal comparé.")
    p_eq.add_argument(
        "--bots-progression",
        default="",
        help="Couple Débutant,Expert pour projeter la progression (ex. B1_DEBUTANT,B4_EXPERT).",
    )
    p_eq.add_argument("--tables", type=int, default=12, help="Nombre de tables équilibrées (défaut : 12).")
    p_eq.add_argument("--graines", type=int, default=1, help="Graines appariées par départ.")
    p_eq.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_eq.add_argument("--graine", type=int, default=20261227)
    p_eq.add_argument("--json", action="store_true", help="Affiche le rapport complet en JSON.")
    p_eq.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le rapport JSON dans ce fichier.")

    p_dr = subs.add_parser(
        "dramaturgie",
        help="Sonde de tension par étape et rejeu contrefactuel du Tour 3 (Phase 0 C2, inactifs par défaut).",
    )
    p_dr.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot principal.")
    p_dr.add_argument("--bot-alternatif", default="B4_EXPERT", choices=AGENT_KINDS, help="Bot de référence pour le Rejeu B du Tour 3.")
    p_dr.add_argument("--tables", type=int, default=8, help="Nombre de tables équilibrées (défaut : 8).")
    p_dr.add_argument("--graines", type=int, default=1, help="Graines par départ.")
    p_dr.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_dr.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_dr.add_argument("--graine", type=int, default=20261227)
    p_dr.add_argument("--sonde-tension", action="store_true", help="Active la sonde de tension tour par tour et étape par étape.")
    p_dr.add_argument("--rollouts-tension", type=int, default=0, help="Nombre K de rollouts rapides par jalon (défaut : 0).")
    p_dr.add_argument("--rejeu-tour3", action="store_true", help="Active le rejeu contrefactuel du Tour 3 (Coupes rases de Cœur).")
    p_dr.add_argument("--rejeu-a-graines", type=int, default=8, help="Nombre R de graines futures rebrassées pour le Rejeu A (défaut : 8).")
    p_dr.add_argument("--filtre-score-max", type=float, default=None, help="Déclenche aussi le Rejeu Tour 3 si ratio de score <= seuil.")
    p_dr.add_argument("--json", action="store_true", help="Affiche le rapport complet en JSON.")
    p_dr.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le rapport JSON dans ce fichier.")

    p_ct = subs.add_parser(
        "charge-table",
        help="Capteur cognitif B1–B4 & B6 en lecture seule et relevé des 30 CLAUSE_KEYS (inactif par défaut).",
    )
    p_ct.add_argument("--bot", default="B3_ATTENTIF", choices=AGENT_KINDS, help="Bot mesuré.")
    p_ct.add_argument("--tables", type=int, default=8, help="Nombre de tables équilibrées (défaut : 8).")
    p_ct.add_argument("--graines", type=int, default=1, help="Graines par départ.")
    p_ct.add_argument("--difficulte", default="deux", choices=("deux", *DIFFICULTIES))
    p_ct.add_argument("--joueurs", default="3,4,5,6", help="Tailles de table, séparées par des virgules.")
    p_ct.add_argument("--graine", type=int, default=20261227)
    p_ct.add_argument("--json", action="store_true", help="Affiche le rapport complet en JSON.")
    p_ct.add_argument("--sortie", type=Path, default=None, help="Écrit aussi le rapport JSON dans ce fichier.")

    from scripts import verbes

    verbes.ajouter_parseurs(subs)
    return parser


def _avancement(ligne: str) -> None:
    """Écrit sur la vraie sortie d'erreur : l'avancement se lit en direct, hors du constat qu'un tir capture."""
    flux = sys.__stderr__
    if flux is not None:
        print(ligne, file=flux, flush=True)


def _parse_bool_csv(raw: str) -> list[bool]:
    val = raw.strip().lower()
    if val in ("tous", "toutes"):
        return [False, True]
    out: list[bool] = []
    for tok in val.split(","):
        t = tok.strip()
        if not t:
            continue
        if t == "true":
            out.append(True)
        elif t == "false":
            out.append(False)
        else:
            raise ValueError(f"Valeur booléenne invalide pour --maintien : {t!r} (attendu true, false ou tous)")
    return out


def _run_banc_d3a(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.labo import banc_d3a, render_banc_d3a
    from engine.regles import PARADE_COUCHE_MODES, PROFILS_PISTE

    raw_pistes = args.pistes.strip()
    pistes = (
        list(PROFILS_PISTE)
        if raw_pistes in ("toutes", "tous")
        else [p.strip() for p in raw_pistes.split(",") if p.strip()]
    )
    maintiens = _parse_bool_csv(args.maintien)
    raw_couches = args.couche.strip()
    couches = (
        list(PARADE_COUCHE_MODES)
        if raw_couches in ("tous", "toutes")
        else [c.strip() for c in raw_couches.split(",") if c.strip()]
    )
    bots = [b.strip() for b in args.bots.split(",") if b.strip()]
    result = banc_d3a(
        pistes=pistes,
        maintiens=maintiens,
        couches=couches,
        bots=bots,
        paires=args.paires,
        budget_s=args.budget_s,
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_banc_d3a(result))
    return 0


def _run_banc_d3b(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.labo import BANC_D3B_PRESETS, banc_d3b, render_banc_d3b

    raw_presets = args.presets.strip()
    presets = (
        list(BANC_D3B_PRESETS)
        if raw_presets in ("tous", "toutes")
        else [p.strip() for p in raw_presets.split(",") if p.strip()]
    )
    bots = [b.strip() for b in args.bots.split(",") if b.strip()]
    result = banc_d3b(
        presets=presets,
        bots=bots,
        paires=args.paires,
        budget_s=args.budget_s,
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_banc_d3b(result))
    return 0


def _run_pretir(args: argparse.Namespace) -> int:
    if args.taille != "smoke" and not args.vm:
        print(
            f"Pré-tir {args.taille} refusé hors VM : il dure de une à plusieurs heures. "
            "Lance-le en tir à la demande, ou ajoute --vm sur la VM de campagne.",
            file=sys.stderr,
        )
        return 2
    from campaigns.programme import pre_tir, rendre_rapport

    rapport = pre_tir(
        taille=args.taille,
        workers=args.workers,
        etapes=[e.strip() for e in args.etapes.split(",") if e.strip()],
        etiquette=args.etiquette,
        journal=_avancement,
    )
    rapport.pop("fichiers", None)
    _emit(args, rapport, rendre_rapport(rapport))
    return 1 if rapport["echecs"] else 0


def _run_causes(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.causes import causes_des_defaites, render_causes

    result = causes_des_defaites(
        bots=[b.strip() for b in args.bots.split(",") if b.strip()],
        options=parse_overrides(args.jeu),
        variante=parse_overrides(args.variante),
        parties=args.parties,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_causes(result))
    return 0


def _run_enjeux(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.enjeux import enjeux_des_decisions, render_enjeux

    result = enjeux_des_decisions(
        bot=args.bot,
        options=parse_overrides(args.jeu),
        blocs=args.blocs,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_enjeux(result))
    return 0


def _run_usages(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.usages import render_usages, usages_des_poses

    result = usages_des_poses(
        bot=args.bot,
        options=parse_overrides(args.jeu),
        usages=[u.strip() for u in args.usages.split(",") if u.strip()],
        peuple=args.peuple.strip().upper(),
        blocs=args.blocs,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_usages(result))
    return 0


def _run_apport(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.apport import apport_des_peuples, render_apport

    result = apport_des_peuples(
        fort=args.fort,
        neutre=args.neutre,
        options=parse_overrides(args.jeu),
        blocs=args.blocs,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_apport(result))
    return 0


def _run_synergies(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    from campaigns.synergies import render_synergies, synergies

    result = synergies(
        bot=args.bot,
        options=parse_overrides(args.jeu),
        tuiles=[t.strip() for t in args.tuiles.split(",") if t.strip()],
        paire=[t.strip() for t in args.paire.split(",") if t.strip()],
        blocs=args.blocs,
        confirmer=args.confirmer,
        blocs_confirmation=args.blocs_confirmation,
        seuil_arbres=args.seuil,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_synergies(result))
    return 0


def _run_chance(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    par_table = args.pioches * args.des * args.repliques
    if not args.vm and par_table > _CHANCE_PARTIES_PAR_TABLE_MAX:
        # Le premier regard joue 16 tables quel que soit le budget : il faut borner la taille d'une table
        print(
            f"{par_table} parties par table et par bot refusées hors VM (plafond {_CHANCE_PARTIES_PAR_TABLE_MAX} : "
            "le premier regard de 16 tables est joué quel que soit le budget). Sur la VM de campagne, ajoute --vm.",
            file=sys.stderr,
        )
        return 2
    from campaigns.chance import part_de_chance, render_chance

    result = part_de_chance(
        bots=[b.strip() for b in args.bots.split(",") if b.strip()],
        options=parse_overrides(args.jeu),
        tables=args.tables,
        pioches=args.pioches,
        des=args.des,
        repliques=args.repliques,
        budget_s=args.budget_s,
        difficulties=DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,),
        n_players=tuple(int(x) for x in args.joueurs.split(",")),
        workers=args.workers,
        base_seed=args.graine,
        question=args.question,
    )
    _emit(args, result, render_chance(result))
    return 0


def _run_epreuve(args: argparse.Namespace) -> int:
    if _budget_refuse(args):
        return 2
    if not args.vm and args.suite in _SUITES_LENTES:
        # Une seule position, suite jouée par un bot à recherche, dépasse déjà le plafond local
        print(
            f"Épreuve refusée hors VM avec la suite {args.suite} : une position dure plusieurs minutes. "
            "Lance-la en tir à la demande, ou ajoute --vm sur la VM de campagne.",
            file=sys.stderr,
        )
        return 2
    from campaigns.competence import epreuve_premiere_pose, render_epreuve

    result = epreuve_premiere_pose(
        candidats=[b.strip() for b in args.candidats.split(",") if b.strip()],
        suite=args.suite,
        positions_par=args.positions_par,
        tuiles=[] if args.tuiles == "toutes" else [t.strip() for t in args.tuiles.split(",") if t.strip()],
        positions=args.positions,
        mondes=args.mondes,
        max_essais=args.max_essais,
        tours=[int(t) for t in args.tours.split(",") if t.strip()],
        budget_s=args.budget_s,
        workers=args.workers,
        base_seed=args.graine,
    )
    _emit(args, result, render_epreuve(result))
    return 0


def _run_banc(args: argparse.Namespace) -> int:
    if args.taille != "essai" and not args.vm:
        print(
            f"Banc de taille {args.taille} refusé hors VM : il dépasse {BUDGET_LOCAL_MAX_S:.0f} s. "
            "Lance-le en tir à la demande, ou ajoute --vm sur la VM de campagne.",
            file=sys.stderr,
        )
        return 2
    from campaigns.banc_commun import rendre, tirer

    result = tirer(taille=args.taille, workers=args.workers, graine=args.graine, etiquette=args.etiquette)
    _emit(args, result, rendre(result))
    return 0


def _render_study(report: dict[str, Any]) -> str:
    params = report["parameters"]
    eff = report["effects"]
    off = eff["official_score_pt"]
    t7 = eff["t7_score_pt"]
    tri = eff["triomphe_pt"]

    def _ic(entry: dict[str, Any]) -> str:
        lo, hi = entry.get("ci95_low"), entry.get("ci95_high")
        if lo is None or hi is None:
            return "IC95 n.d."
        return f"IC95 [{lo:+.2f} ; {hi:+.2f}]"

    lines = [
        f"Étude « {params['study']} » ({report['variant_name']}) — {params['circle']} {params['difficulty']}, {params['bot']}, {eff['n_pairs']} paire(s)",
        f"Écarts (variante - référence) : score officiel {off['mean']:+.2f} pt ({_ic(off)}) | T7 {t7['mean']:+.2f} pt ({_ic(t7)}) | triomphes {tri['mean']:+.2f} pt",
        f"Référence : officiel {report['reference']['official_score_pct']:.2f} %, T7 {report['reference']['t7_score_pct']:.2f} % | Variante : officiel {report['variant']['official_score_pct']:.2f} %, T7 {report['variant']['t7_score_pct']:.2f} %",
        f"Paires (officiel) : {report['official_score_pairs']['better']} mieux, {report['official_score_pairs']['equal']} égal, {report['official_score_pairs']['worse']} moins bien | cache={'oui' if report.get('cache_hit') else 'non'}",
        f"Rejeu : {report['replay']} (cas marquant : #{report['example']['case']})",
    ]
    if "interaction" in report:
        inter = report["interaction"]["official_score_pt"]
        lines.append(f"Interaction 2x2 (officiel) : {inter['mean']:+.2f} pt ({_ic(inter)})")
    if "tables" in report:
        tb = report["tables"]
        lines.append(f"Tables humaines ({tb['n_human']}) : officiel {tb['human_official_score_pct']:.2f} % (écart bot-table {tb['score_gap_pt']:+.2f} pt)")
    return "\n".join(lines)


def _run_etude_or_rejouer(args: argparse.Namespace, *, replay: bool) -> int:
    from campaigns.study import BOTS as STUDY_BOTS
    from campaigns.study import Study, fingerprint, run_study

    if replay:
        spec = Study.parse(args.token, fingerprint())
    else:
        inverses = {long_nom: court for court, long_nom in STUDY_BOTS.items()}
        options: dict[str, Any] = {}
        for key in ("circle", "difficulty", "bot", "pairs", "seed", "tile", "other_tile"):
            val = getattr(args, key)
            if val is None:
                continue
            if key == "bot":
                val = inverses.get(val, val)
            elif key in ("tile", "other_tile"):
                val = int(str(val).lstrip("#"))
            options[key] = val
        spec = Study(args.etude, **options)
    report = run_study(spec, case=args.case, fresh=replay)
    if args.tables is not None:
        from campaigns.calibration import compare_tables

        if args.sortie is not None and args.tables.resolve() == args.sortie.resolve():
            raise ValueError("Le rapport ne peut pas écraser le CSV de référence.")
        report["tables"] = compare_tables(args.tables, report)
    _emit(args, report, _render_study(report))
    return 0


def _emit_instrument(args: argparse.Namespace, result: dict[str, Any], markdown: str) -> None:
    raw = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    if args.sortie is not None:
        args.sortie.parent.mkdir(parents=True, exist_ok=True)
        args.sortie.write_text(raw + "\n", encoding="utf-8", newline="\n")
    if args.json:
        print(raw)
    else:
        print(markdown)


def _run_ablation(args: argparse.Namespace) -> int:
    from instruments.poids_interet import (
        render_ablation_markdown,
        run_ablation_registry,
    )

    ref_ov = dict(parse_overrides(args.reference))
    abl_ov = dict(parse_overrides(args.ablation))
    diffs = DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,)
    n_players = tuple(int(x) for x in args.joueurs.split(",") if x.strip())
    report = run_ablation_registry(
        ref_overrides=ref_ov,
        ablation_overrides=abl_ov,
        tile_id=args.tuile,
        bot=args.bot,
        n_tables=args.tables,
        difficulties=diffs,
        n_players=n_players,
        seeds_per_start=args.graines,
        base_seed=args.graine,
        brick_name=args.nom,
        dedicated_rule=bool(args.regle_dediee),
    )
    _emit_instrument(args, report, render_ablation_markdown(report))
    return 0


def _run_sonde_enjeux(args: argparse.Namespace) -> int:
    from instruments.poids_interet import (
        render_decision_stakes_markdown,
        run_decision_stakes_probe,
    )

    diffs = DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,)
    n_players = tuple(int(x) for x in args.joueurs.split(",") if x.strip())
    report = run_decision_stakes_probe(
        bot=args.bot,
        n_tables=args.tables,
        difficulties=diffs,
        n_players=n_players,
        seeds_per_start=args.graines,
        sampling_rate=args.taux_echantillonnage,
        base_seed=args.graine,
    )
    _emit_instrument(args, report, render_decision_stakes_markdown(report))
    return 0


def _run_equilibre_recale(args: argparse.Namespace) -> int:
    from instruments.equilibre import (
        render_equilibre_markdown,
        run_equilibre_rescaled,
    )

    t_ov = dict(parse_overrides(args.temoin))
    v_ov = dict(parse_overrides(args.variante))
    n_players = tuple(int(x) for x in args.joueurs.split(",") if x.strip())
    prog_bots: tuple[str, str] | None = None
    if args.bots_progression.strip():
        parts = [p.strip() for p in args.bots_progression.split(",") if p.strip()]
        if len(parts) != 2:
            raise ValueError("--bots-progression attend exactement deux bots séparés par une virgule.")
        for p in parts:
            if p not in AGENT_KINDS:
                raise ValueError(f"Bot inconnu dans --bots-progression : {p!r}")
        prog_bots = (parts[0], parts[1])
    report = run_equilibre_rescaled(
        t_overrides=t_ov,
        v_overrides=v_ov,
        bot=args.bot,
        progression_bots=prog_bots,
        n_tables=args.tables,
        n_players=n_players,
        seeds_per_start=args.graines,
        base_seed=args.graine,
    )
    _emit_instrument(args, report, render_equilibre_markdown(report))
    return 0


def _run_dramaturgie(args: argparse.Namespace) -> int:
    from instruments.dramaturgie import (
        render_dramaturgie_markdown,
        run_dramaturgie_analysis,
    )

    diffs = DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,)
    n_players = tuple(int(x) for x in args.joueurs.split(",") if x.strip())
    report = run_dramaturgie_analysis(
        bot=args.bot,
        alt_bot=args.bot_alternatif,
        n_tables=args.tables,
        difficulties=diffs,
        n_players=n_players,
        seeds_per_start=args.graines,
        base_seed=args.graine,
        enable_tension=bool(args.sonde_tension),
        rollouts_tension=int(args.rollouts_tension),
        enable_turn3_replay=bool(args.rejeu_tour3),
        rejeu_a_seeds=int(args.rejeu_a_graines),
        max_score_ratio=args.filtre_score_max,
    )
    _emit_instrument(args, report, render_dramaturgie_markdown(report))
    return 0


def _run_charge_table(args: argparse.Namespace) -> int:
    from instruments.charge_table import (
        render_charge_table_markdown,
        run_charge_table_analysis,
    )

    diffs = DIFFICULTIES if args.difficulte == "deux" else (args.difficulte,)
    n_players = tuple(int(x) for x in args.joueurs.split(",") if x.strip())
    report = run_charge_table_analysis(
        bot=args.bot,
        n_tables=args.tables,
        difficulties=diffs,
        n_players=n_players,
        seeds_per_start=args.graines,
        base_seed=args.graine,
    )
    _emit_instrument(args, report, render_charge_table_markdown(report))
    return 0


def _run_etalonnage_presages(args: argparse.Namespace) -> int:
    from campaigns.etalonnage_presages import (
        executer_etalonnage_presages,
        formater_constat_etalonnage,
    )

    profils = tuple(p.strip() for p in args.profils.split(",") if p.strip())
    for p in profils:
        if p not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu dans --profils : {p!r}")
    pd = args.profil_debit.strip() or None
    if pd is not None and pd not in AGENT_KINDS:
        raise ValueError(f"Bot inconnu dans --profil-debit : {pd!r}")
    limite = int(args.limite_cercles) if int(args.limite_cercles) > 0 else None
    report = executer_etalonnage_presages(
        profils=profils,
        profil_debit=pd,
        graines_debit=max(1, int(args.graines_debit)),
        graines_verif=max(1, int(args.graines_verif)),
        grille_fixe=args.grille.strip() or None,
        skip_debit=bool(args.skip_debit),
        mode_debit_seulement=bool(args.mode_debit_seulement),
        limite_cercles=limite,
        workers=max(1, int(args.workers)),
        graine=int(args.graine),
        question=str(args.question),
    )
    _emit_instrument(args, report, formater_constat_etalonnage(report))
    return 0


def _run_marche2_candidat(args: argparse.Namespace) -> int:
    from campaigns.marche2_candidat import (
        executer_marche2,
        formater_constat_marche2,
    )

    profils = tuple(p.strip() for p in args.profils.split(",") if p.strip())
    plans = tuple(p.strip() for p in args.plans.split(",") if p.strip())
    limite = int(args.limite_cercles) if int(args.limite_cercles) > 0 else None
    journals_gz = args.journals_gz
    if journals_gz is None and args.sortie is not None:
        journals_gz = args.sortie.with_suffix(".journals.jsonl.gz")
    report = executer_marche2(
        volet=str(args.volet),
        profils=profils,
        plans=plans,
        tuiles=str(args.tuiles),
        graines=max(1, int(args.graines)),
        decisions_par_profil=max(1, int(args.decisions_par_profil)),
        k_avenirs=max(1, int(k_avenirs := args.k_avenirs)),
        max_options_p2=max(2, int(args.max_options_p2)),
        limite_cercles=limite,
        journals_gz=journals_gz,
        workers=max(1, int(args.workers)),
        graine=int(args.graine),
        question=str(args.question),
        reglage=str(args.reglage) if args.reglage else None,
        sans_arret_presage=bool(args.sans_arret_presage),
        presage_seuils_json=str(args.presage_seuils_json) if args.presage_seuils_json else None,
        config_json=str(args.config_json) if args.config_json else None,
        profils_graines=str(args.profils_graines) if args.profils_graines else None,
        partenaire=str(args.partenaire),
        tailles=tuple(int(t) for t in str(args.tailles).split(",") if t.strip()) or None,
    )
    del k_avenirs
    _emit_instrument(args, report, formater_constat_marche2(report))
    return 0


def main(argv: list[str] | None = None) -> int:
    from scripts import verbes

    _ARGV[:] = list(sys.argv[1:] if argv is None else argv)
    args = build_parser().parse_args(argv)
    if args.commande == "options":
        for key, default in config_defaults().items():
            print(f"{key} = {json.dumps(default, ensure_ascii=False)}")
        return 0
    try:
        if args.commande in verbes.VERBES:
            return verbes.VERBES[args.commande](args)
        if args.commande in ("etude", "explorer"):
            return _run_etude_or_rejouer(args, replay=False)
        if args.commande == "rejouer":
            return _run_etude_or_rejouer(args, replay=True)
        if args.commande == "examen":
            return _run_examen(args)
        if args.commande == "epreuve":
            return _run_epreuve(args)
        if args.commande == "banc":
            return _run_banc(args)
        if args.commande == "chance":
            return _run_chance(args)
        if args.commande == "synergies":
            return _run_synergies(args)
        if args.commande == "apport":
            return _run_apport(args)
        if args.commande == "enjeux":
            return _run_enjeux(args)
        if args.commande == "usages":
            return _run_usages(args)
        if args.commande == "causes":
            return _run_causes(args)
        if args.commande == "banc-d3a":
            return _run_banc_d3a(args)
        if args.commande == "banc-d3b":
            return _run_banc_d3b(args)
        if args.commande == "etalonnage-presages":
            return _run_etalonnage_presages(args)
        if args.commande == "marche2-candidat":
            return _run_marche2_candidat(args)
        if args.commande == "pretir":
            return _run_pretir(args)
        if args.commande == "ablation":
            return _run_ablation(args)
        if args.commande == "sonde-enjeux":
            return _run_sonde_enjeux(args)
        if args.commande == "equilibre-recale":
            return _run_equilibre_recale(args)
        if args.commande == "dramaturgie":
            return _run_dramaturgie(args)
        if args.commande == "charge-table":
            return _run_charge_table(args)
        if args.commande == "tuile":
            reference = Bras(config=parse_overrides([f"neutralized_tiles={json.dumps([args.tuile])}"]))
            return _run(args, reference, Bras())
        reference = Bras(config=parse_overrides(args.reference), bot=args.reference_bot)
        variante = Bras(config=parse_overrides(args.variante), bot=args.variante_bot)
        return _run(args, reference, variante)
    except (ValueError, OSError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
