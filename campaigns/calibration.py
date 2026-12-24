"""Confrontation descriptive aux parties humaines, hors cache des simulations."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from campaigns.study import CIRCLES

FIELDS = ["profil", "cercle", "difficulte", "tour", "score"]


def compare_tables(path: Path, report: dict[str, Any]) -> dict[str, Any]:
    """Limiter la comparaison au même cercle, avec le profil de jeu standard."""
    params = report["parameters"]
    if params["study"].startswith(("information", "de-oiseaux")):
        raise ValueError(
            "Le témoin doit suivre les règles de référence avec confirmation"
        )
    circle = CIRCLES[params["circle"]]
    total = 11 * circle.n_players
    scores: list[int] = []
    victories = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != FIELDS:
            raise ValueError(f"Colonnes attendues {','.join(FIELDS)}")
        for i, row in enumerate(reader, 2):
            if len(row) != 5 or row[:3] != [
                "rc5-reves",
                circle.key,
                params["difficulty"],
            ]:
                raise ValueError(f"Ligne {i} incompatible avec le témoin demandé")
            try:
                turn, score = int(row[3]), int(row[4])
            except ValueError:
                raise ValueError(f"Ligne {i}, tour et score entiers requis") from None
            if not (1 <= turn <= 7 and 0 <= score <= total):
                raise ValueError(f"Ligne {i}, tour ou score impossible")
            scores.append(score)
            victories += int(turn < 7)
    if not scores:
        raise ValueError("Aucune partie humaine dans le fichier")
    human_score = 100.0 * sum(scores) / (len(scores) * total)
    ref = report["reference"]
    n_sim = report["effects"]["n_pairs"]
    return {
        "scope": "Descriptif, parties humaines non appariées. Écart bot moins table.",
        "n_human": len(scores),
        "n_bot": n_sim,
        "human_official_score_pct": round(human_score, 4),
        "human_triomphe_pct": round(100 * victories / len(scores), 4),
        "score_gap_pt": round(ref["official_score_pct"] - human_score, 4),
        "triomphe_gap_pt": round(
            100 * (ref["triomphes"] / n_sim - victories / len(scores)), 4
        ),
    }
