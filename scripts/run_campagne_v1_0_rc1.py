"""CLI runner S5 (smoke / agile / full) exportant un rapport brut JSON compact."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.runner_s5 import run_campaign


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Campagne v1.0-rc1 Lot 3 (Dossiers S3-S4-S5) -> rapport brut JSON."
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--smoke", action="store_true", help="Échantillon rapide Sandbox (< 5 s).")
    mode_group.add_argument("--agile", action="store_true", help="Campagne agile VM (~10-20 min PyPy).")
    mode_group.add_argument("--full", action="store_true", help="Certification complète VM (~35-55 min PyPy).")
    parser.add_argument("--workers", type=int, default=1, help="Nombre de workers multiprocessing.")
    parser.add_argument("--output", type=Path, default=None, help="Chemin explicite du JSON de sortie.")
    args = parser.parse_args(argv)

    mode = "full" if args.full else ("agile" if args.agile else "smoke")
    out_path = args.output
    if out_path is None:
        if mode == "smoke":
            out_path = ROOT / ".tmp_runs" / "s5_smoke" / "digest_v1_0_rc4_amont_duo_smoke.json"
        else:
            out_path = ROOT / "data" / "digests" / f"digest_v1_0_rc4_amont_duo_{mode}.json"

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
