"""Pré-tir : toutes les mesures de la branche en une commande (voir campaigns/programme.py).

Exemples :
    pre_tir.py --smoke                                  vérifie que tout tourne (une minute)
    pre_tir.py --agile --vm --workers 8                 répétition, sur la VM de campagne
    pre_tir.py --full --vm --workers 8 --reprendre      tir complet ; reprend les étapes déjà jouées
    pre_tir.py --smoke --etapes chance,causes           quelques étapes seulement
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.programme import NOMS, pre_tir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pré-tir : campagne d'origine et mesures du labo, un seul rapport.")
    taille = parser.add_mutually_exclusive_group()
    taille.add_argument("--smoke", action="store_true", help="Vérification rapide, partout (une minute).")
    taille.add_argument("--agile", action="store_true", help="Répétition, sur la VM de campagne.")
    taille.add_argument("--full", action="store_true", help="Tir complet, sur la VM de campagne.")
    parser.add_argument("--vm", action="store_true", help="Confirme que la commande tourne sur la VM de campagne.")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--etapes", default="", help=f"Étapes à jouer, séparées par des virgules (défaut : toutes). Étapes : {', '.join(NOMS)}.")
    parser.add_argument("--reprendre", action="store_true", help="Ne rejoue pas les étapes déjà écrites pour cette taille et ce code.")
    parser.add_argument("--etiquette", default="", help="Nom de la version mesurée (défaut : le commit).")
    parser.add_argument("--sortie", type=Path, default=None, help="Dossier du rapport (défaut : data/digests/pre_tir, ou .tmp_runs en smoke).")
    args = parser.parse_args(argv)
    mode = "full" if args.full else ("agile" if args.agile else "smoke")
    if mode != "smoke" and not args.vm:
        print(
            f"Pré-tir {mode} refusé hors VM : il dure de quelques dizaines de minutes à plusieurs heures. "
            "Sur la VM de campagne, ajoute --vm.",
            file=sys.stderr,
        )
        return 2
    try:
        rapport = pre_tir(
            taille=mode,
            workers=args.workers,
            etapes=[e.strip() for e in args.etapes.split(",") if e.strip()],
            dossier=args.sortie,
            etiquette=args.etiquette,
            reprendre=args.reprendre,
            journal=lambda ligne: print(ligne, flush=True),
        )
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2
    tr = rapport["tracabilite"]
    print(f"[pré-tir:{mode}] {len(rapport['etapes'])} étapes, {tr['secondes_de_jeu']} s de jeu, {tr['workers']} processus")
    for fichier in rapport["fichiers"]:
        print(f"Rapport : {fichier}")
    if rapport["echecs"]:
        print(f"Étapes en échec, à rejouer avec --reprendre : {', '.join(rapport['echecs'])}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
