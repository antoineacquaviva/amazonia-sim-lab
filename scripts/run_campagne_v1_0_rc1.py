"""CLI runner S5 (smoke / agile / full) exportant un rapport brut JSON compact."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.runner_s5 import run_campaign
from campaigns.study import BOTS, STUDIES, Study, fingerprint, run_study


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Campagne pré-v1.0 (v1.0-rc5, Dossiers S3-S4-S5) -> rapport brut JSON."
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--smoke", action="store_true", help="Échantillon rapide Sandbox (< 5 s)."
    )
    mode_group.add_argument(
        "--agile", action="store_true", help="Campagne agile VM (~10-20 min PyPy)."
    )
    mode_group.add_argument(
        "--full",
        action="store_true",
        help="Certification complète VM (~35-55 min PyPy).",
    )
    mode_group.add_argument(
        "--study", choices=STUDIES, help="Essai court de conception, JSON compact."
    )
    mode_group.add_argument(
        "--replay", help="Recalculer un essai par identifiant, sans lire le cache."
    )
    parser.add_argument("--circle", help="Cercle canonique, par défaut N4-MROH.")
    parser.add_argument("--difficulty", choices=("NORMAL", "DIFFICILE"))
    parser.add_argument("--bot", choices=BOTS)
    parser.add_argument("--pairs", type=int, help="Nombre de paires, 4 par défaut.")
    parser.add_argument("--seed", type=int)
    parser.add_argument(
        "--other-tile", type=int, help="Seconde tuile pour --study synergie."
    )
    parser.add_argument(
        "--tables", type=Path, help="CSV anonyme des parties humaines de référence."
    )
    parser.add_argument(
        "--tile", type=int, help="Pour --study tuile, numéro sans dièse."
    )
    parser.add_argument(
        "--case", type=int, help="Détail d’une paire, numérotation à partir de 1."
    )
    parser.add_argument(
        "--workers", type=int, default=1, help="Nombre de workers multiprocessing."
    )
    parser.add_argument(
        "--output", type=Path, default=None, help="Chemin explicite du JSON de sortie."
    )
    args = parser.parse_args(argv)

    options = {
        key: value
        for key, value in vars(args).items()
        if key in ("circle", "difficulty", "bot", "pairs", "seed", "tile", "other_tile")
        and value is not None
    }
    if args.study or args.replay is not None:
        if args.replay is not None and options:
            parser.error("Le rejeu reprend tous les paramètres de l’identifiant.")
        if args.workers != 1:
            parser.error("Les essais courts s’exécutent en série.")
        try:
            spec = (
                Study.parse(args.replay, fingerprint())
                if args.replay is not None
                else Study(args.study, **options)
            )
            report = run_study(spec, case=args.case, fresh=args.replay is not None)
            if args.tables is not None:
                from campaigns.calibration import compare_tables

                if args.output and args.tables.resolve() == args.output.resolve():
                    parser.error("Le rapport ne peut pas écraser le CSV de référence.")
                report["tables"] = compare_tables(args.tables, report)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        compact = json.dumps(
            report, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        )
        if args.output:
            args.output.parent.mkdir(exist_ok=True, parents=True)
            args.output.write_text(compact + "\n", encoding="utf-8")
        print(compact)
        return 0
    if options or args.case is not None or args.tables is not None:
        parser.error("Préciser --study pour lancer un essai ciblé.")
    mode = "full" if args.full else ("agile" if args.agile else "smoke")
    out_path = args.output
    if out_path is None:
        if mode == "smoke":
            out_path = (
                ROOT / ".tmp_runs" / "s5_smoke" / "digest_v1_0_rc5_pre_v1_smoke.json"
            )
        else:
            out_path = ROOT / "data" / "digests" / f"digest_v1_0_rc5_pre_v1_{mode}.json"

    payload = run_campaign(mode, workers=args.workers, output_path=out_path)
    tr = payload["traceability"]
    size_bytes = out_path.stat().st_size
    print(
        f"[S5:{mode}] games={tr['total_games_simulated']} workers={tr['workers']} "
        f"wall={tr['wall_seconds']:.2f}s size={size_bytes}B out={out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
