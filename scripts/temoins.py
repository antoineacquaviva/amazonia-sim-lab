"""Parties témoins : vérifie (défaut) ou régénère (--update) tests/temoins_rc5.json."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.temoins import (
    TEMOINS_PATH,
    compute_temoins,
    diff_temoins,
    load_temoins,
    write_temoins,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Rejoue les parties témoins et les compare au fichier de référence."
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="Réécrit le fichier de référence (à justifier dans le message de commit).",
    )
    args = parser.parse_args(argv)

    actual = compute_temoins()
    n_tot = len(actual["moteur"]) + len(actual["bots"])
    expected = load_temoins() if TEMOINS_PATH.is_file() else {"moteur": {}, "bots": {}}
    diffs = diff_temoins(expected, actual)
    n_diff = sum(len(v) for v in diffs.values())

    if args.update:
        write_temoins(actual)
        print(f"[temoins] {n_tot} parties, {n_diff} empreintes mises à jour -> {TEMOINS_PATH}")
        return 0
    if not diffs:
        print(f"[temoins] {n_tot} parties identiques à la référence : OK")
        return 0
    for fam, lines in diffs.items():
        print(f"[temoins] famille « {fam} » : {len(lines)} écart(s)")
        for line in lines[:10]:
            print(f"    {line}")
        if len(lines) > 10:
            print(f"    … et {len(lines) - 10} autre(s)")
    print("[temoins] Si le changement est voulu : scripts/temoins.py --update")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
