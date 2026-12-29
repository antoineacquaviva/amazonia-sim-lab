"""Génère ou vérifie les parties témoins du profil candidat `v1_0_candidat` (`tests/temoins_v1_candidat.json`)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.temoins_candidat import (
    TEMOINS_CANDIDAT_PATH,
    save_temoins_candidat,
    verify_temoins_candidat,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Témoins v1_0_candidat (séparés de temoins_rc5.json)")
    parser.add_argument(
        "--update",
        action="store_true",
        help="Régénère tests/temoins_v1_candidat.json",
    )
    args = parser.parse_args()
    if args.update:
        data = save_temoins_candidat(TEMOINS_CANDIDAT_PATH)
        print(f"[temoins_candidat] {len(data)} parties enregistrées -> {TEMOINS_CANDIDAT_PATH}")
        return 0
    ok, diffs = verify_temoins_candidat(TEMOINS_CANDIDAT_PATH)
    if not ok:
        print(f"[temoins_candidat] ÉCHEC : {len(diffs)} écart(s)", file=sys.stderr)
        for d in diffs:
            print(f"  - {d}", file=sys.stderr)
        return 1
    from campaigns.temoins_candidat import load_temoins_candidat

    n = len(load_temoins_candidat(TEMOINS_CANDIDAT_PATH))
    print(f"[temoins_candidat] {n} parties identiques à la référence : OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
