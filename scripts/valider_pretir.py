"""Contrôle du rapport de recherche rc5 avant archivage. Ne lance aucune partie."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.stats import compute_engine_bots_sha256

# Attendus du plan du 24 décembre, indépendants du compteur de l'orchestrateur.
# Tâches principales, témoins B3 et B4, taille de l'échelle, cercles P1-P6, dont Humains.
PLANS = {
    "smoke": (98, 4, 1, 1, 1, 1),
    "agile": (25337, 2364, 288, 48, 32, 23),
    "full": (66754, 4728, 788, 96, 64, 49),
}


def check(got: Any, expected: Any, label: str) -> None:
    if got != expected:
        raise ValueError(f"{label} : obtenu {got!r}, attendu {expected!r}")


def validate(report: dict[str, Any], mode: str, commit: str, workers: int) -> None:
    total, b3, b4, ladder, probes, humans = PLANS[mode]
    check(report["schema_version"], "1.0-rc5-pre-v1-validation-json-v2", "schéma")
    tr = report["traceability"]
    check(tr["commit_sha"], commit, "révision")
    check(tr["mode"], mode, "mode")
    check(tr["workers"], workers, "processus")
    check(tr["engine_bots_sha256"], compute_engine_bots_sha256(ROOT), "empreinte")
    check(tr["total_games_simulated"], total, "parties principales")
    check(report["sampling"]["seed"], 20261223, "graine du panel")
    check(len(report["sampling"]["ladder"]), ladder, "départs de l'échelle")
    check(len(report["sampling"]["probe_seeds"]), probes, "cercles des sondes")
    profile = tr.get("ruleset_profile", "v1_0_rc")
    for bot, count in (("B3_ATTENTIF", b3), ("B4_EXPERT", b4)):
        base = report["baseline_double_horizon"][bot]
        check(base["n_games"], count, bot)
        if profile == "v1_0_rc":
            check(base["bga_assaut_pauses_total"], 0, "pauses pendant l'assaut")
        else:
            check(
                base.get("bga_assaut_invalid_pauses_total", 0),
                0,
                "pauses invalides pendant l'assaut",
            )
        if mode != "smoke":
            check(base["n_strata"], 8, f"strates {bot}")
        for key in ("triomphe_rate_pct", "t7_score_pct"):
            value = base[key]["mean"]
            if not 0 <= value <= 100:
                raise ValueError(f"{bot} {key} hors limites")
    tiles = report["portraits_30_tuiles"]
    fronts = report["matrices_15_frontieres_2x2"]
    check(set(tiles), {f"#{i:02}" for i in range(1, 31)}, "tuiles")
    check(len(fronts), 15, "frontières")
    check(len(report["sondes_arbitrage_p1_p6"]), 6, "familles de sondes")
    effects = report["paired_contrasts"]
    check(len(effects), 14 if mode == "smoke" else 17, "contrastes")
    for key, row in effects.items():
        check(row["n_pairs"], humans if key.startswith("P5_") else probes, key)
    flex = report["s4_decisions_pluritours_et_silence"]["flexibility_probe"]
    if flex["n_events"] <= 0 or flex["total_concertation_decisions"] <= 0:
        raise ValueError("Sonde de flexibilité vide")
    if mode == "smoke":
        return
    profiles = report["echelle_bots_et_equipes_mixtes"]
    check(len(profiles), 22, "profils")
    for profile, summary in profiles.items():
        check(summary["n_games"], ladder, profile)
    for tile, portrait in tiles.items():
        check(portrait["n_paired"], 192 if mode == "agile" else 512, tile)
        check(portrait["b4_n_paired"], 32 if mode == "agile" else 128, f"B4 {tile}")
    for name, matrix in fronts.items():
        check(matrix["n_paired"], 128 if mode == "agile" else 384, name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=PLANS)
    parser.add_argument("path", type=Path)
    parser.add_argument("--workers", type=int, required=True)
    args = parser.parse_args()
    data = args.path.read_bytes()
    report = json.loads(data)
    json.dumps(report, allow_nan=False)
    commit = subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True
    ).strip()
    runtime = f"{platform.python_implementation()} {platform.python_version()}"
    check(report["traceability"]["python_runtime"], runtime, "interpréteur")
    validate(report, args.mode, commit, args.workers)
    print(f"{args.mode} validé sur {commit}, {runtime}, SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
