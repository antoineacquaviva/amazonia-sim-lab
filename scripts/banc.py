r"""Banc commun : mêmes mesures, mêmes parties, sur n'importe quelle branche du dépôt.

    banc.py tirer --taille complet --etiquette ma-branche --sortie banc_ma-branche.json
    banc.py comparer banc_ma-branche.json banc_autre-branche.json

Pour le lancer sur une branche qui ne l'a pas, y copier d'abord les fichiers du banc :
    git checkout origin/main -- campaigns/banc_commun.py campaigns/competence.py \
        campaigns/temoins.py scripts/banc.py tests/temoins_rc5.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.banc_commun import (
    CANDIDATS,
    NIVEAUX,
    TAILLES,
    comparer,
    rendre,
    rendre_comparaison,
    tirer,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Banc commun aux branches du simulateur.")
    subs = parser.add_subparsers(dest="action", required=True)
    p_tir = subs.add_parser("tirer", help="Joue le banc sur la branche courante.")
    p_tir.add_argument(
        "--taille",
        default="essai",
        choices=tuple(TAILLES),
        help="essai : quelques secondes, pour vérifier que tout tourne. court et complet demandent une machine de calcul.",
    )
    p_tir.add_argument("--etiquette", default="", help="Nom de la version mesurée (défaut : le commit).")
    p_tir.add_argument("--niveaux", default=",".join(NIVEAUX), help="Bots de l'échelle, séparés par des virgules.")
    p_tir.add_argument("--candidats", default=",".join(CANDIDATS), help="Bots interrogés par l'épreuve.")
    p_tir.add_argument("--suite", default="B3_ATTENTIF", help="Bot qui joue la suite des parties de l'épreuve.")
    p_tir.add_argument("--workers", type=int, default=2)
    p_tir.add_argument("--graine", type=int, default=20261223)
    p_tir.add_argument("--sortie", type=Path, default=None, help="Fichier JSON du résultat (à garder pour comparer).")
    p_cmp = subs.add_parser("comparer", help="Met deux résultats côte à côte : B moins A.")
    p_cmp.add_argument("a", type=Path)
    p_cmp.add_argument("b", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "comparer":
            a = json.loads(args.a.read_text(encoding="utf-8"))
            b = json.loads(args.b.read_text(encoding="utf-8"))
            try:
                print(rendre_comparaison(comparer(a, b)))
            except (KeyError, TypeError) as exc:
                raise ValueError(f"Un des deux fichiers n'est pas un résultat complet du banc commun ({exc!r})") from exc
            return 0
        result = tirer(
            taille=args.taille,
            niveaux=[k.strip() for k in args.niveaux.split(",") if k.strip()],
            candidats=[k.strip() for k in args.candidats.split(",") if k.strip()],
            suite=args.suite,
            workers=args.workers,
            graine=args.graine,
            etiquette=args.etiquette,
        )
        if args.sortie is not None:
            args.sortie.parent.mkdir(parents=True, exist_ok=True)
            args.sortie.write_text(
                json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n"
            )
        print(rendre(result))
        return 0
    except (ValueError, OSError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
