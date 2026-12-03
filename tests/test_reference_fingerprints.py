"""Tests de non-régression contre empreintes de référence figées (v7.0 & v7.4) et déterminisme PYTHONHASHSEED.

Corrige le constat d'audit « les non-régressions comparent le code à lui-même » :
compare l'exécution courante du moteur scellé aux empreintes SHA-256 d'octets d'état,
scores, causes de fin et compteurs physiques figés dans `contracts/reference_trajectories_v7.json`.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import engine.effects  # noqa: F401
from bots.bot_b0 import play_game_b0
from engine.core_engine import get_edited_game_over
from engine.state import GameConfig, GameState
from engine.telemetry import TelemetryTracker

ROOT = Path(__file__).resolve().parents[1]
REF_FILE = ROOT / "contracts" / "reference_trajectories_v7.json"


def test_frozen_reference_trajectories_v7_0_and_v7_4() -> None:
    """Vérifie bit-à-bit les 40 parties témoins figées (24 v7.0 + 16 v7.3/v7.4)."""
    assert REF_FILE.is_file(), f"Fichier d'empreintes de référence manquant : {REF_FILE}"
    doc = json.loads(REF_FILE.read_text(encoding="utf-8"))
    cases = doc["cases"]
    assert len(cases) >= 40

    v70_count = 0
    v74_count = 0
    for item in cases:
        cid = str(item["case_id"])
        era = str(item["era"])
        raw_cfg = item["config"]
        exp = item["expected"]
        if era == "v7.0":
            v70_count += 1
        elif era == "v7.4":
            v74_count += 1

        cfg = GameConfig(
            n_players=int(raw_cfg["n_players"]),
            mode=int(raw_cfg["mode"]),
            peuples=tuple(str(p) for p in raw_cfg["peuples"]),
            reglette_profile=str(raw_cfg["reglette_profile"]),
            exp_seed=int(raw_cfg["exp_seed"]),
            rep_id=int(raw_cfg["rep_id"]),
            max_revision_passes=int(raw_cfg["max_revision_passes"]),
            rules_preset=str(raw_cfg["rules_preset"]),
            r7_choice_slide_or_alter=bool(raw_cfg["r7_choice_slide_or_alter"]),
            continue_after_early_victory=bool(raw_cfg["continue_after_early_victory"]),
        )
        st = GameState(cfg)
        trk = TelemetryTracker()
        over = play_game_b0(st, telemetry=trk)
        ed = get_edited_game_over(st, over)
        summary = trk.summary()
        actual_sha = hashlib.sha256(st.raw_used_bytes()).hexdigest()

        assert over.tour_fin == int(exp["tour_fin"]), f"{cid}: tour_fin divergent"
        assert over.cause_fin == str(exp["cause_fin"]), f"{cid}: cause_fin divergente"
        assert over.score_arbres == int(exp["score_arbres"]), f"{cid}: score_arbres divergent"
        assert round(over.ratio_arbres * 10000) == int(exp["ratio_arbres_bp"]), (
            f"{cid}: ratio_arbres_bp divergent"
        )
        assert actual_sha == str(exp["final_state_sha256"]), (
            f"{cid}: octets finaux GameState divergents de la référence figée"
        )
        assert summary.total_physical_ops == int(exp["total_physical_ops"]), (
            f"{cid}: total_physical_ops divergent"
        )
        assert summary.total_player_decisions == int(exp["total_player_decisions"]), (
            f"{cid}: total_player_decisions divergent"
        )
        assert summary.mem_debt_score == 0 and int(exp["mem_debt_score"]) == 0, (
            f"{cid}: mem_debt != 0"
        )
        if "edited_score_arbres" in exp:
            assert ed.tour_fin == int(exp["edited_tour_fin"]), f"{cid}: edited_tour_fin divergent"
            assert ed.cause_fin == str(exp["edited_cause_fin"]), (
                f"{cid}: edited_cause_fin divergente"
            )
            assert ed.score_arbres == int(exp["edited_score_arbres"]), (
                f"{cid}: edited_score_arbres divergent"
            )

    assert v70_count >= 20
    assert v74_count >= 12


def test_pythonhashseed_determinism_across_all_bots() -> None:
    """Les trajectoires complètes de B0, B1, B2 et B3 sont indépendantes de PYTHONHASHSEED."""
    snippet = (
        "import hashlib, engine.effects\n"
        "from engine.state import GameConfig, GameState\n"
        "from bots.bot_b0 import play_game_b0\n"
        "from bots.heuristic_engine import play_game_b1, play_game_b2\n"
        "from bots.bot_b3_rh import play_game_b3\n"
        "cfg = GameConfig(n_players=4, mode=4, peuples=('M','R','H','I'), exp_seed=7771, rep_id=2, "
        "rules_preset='V7_4_UNIFIED', r7_choice_slide_or_alter=True)\n"
        "dig = hashlib.sha256()\n"
        "for fn in (play_game_b0, play_game_b1, play_game_b2):\n"
        "    st = GameState(cfg)\n"
        "    res = fn(st)\n"
        "    dig.update(st.raw_used_bytes())\n"
        "    dig.update(f'{res.tour_fin}:{res.cause_fin}:{res.score_arbres}'.encode())\n"
        "st3 = GameState(cfg)\n"
        "res3 = play_game_b3(st3, n_determinizations=2, max_determinizations=3, max_candidates=2)\n"
        "dig.update(st3.raw_used_bytes())\n"
        "dig.update(f'{res3.tour_fin}:{res3.cause_fin}:{res3.score_arbres}'.encode())\n"
        "print(dig.hexdigest())\n"
    )
    hashes: list[str] = []
    for hseed in ("0", "4242"):
        env = os.environ.copy()
        env["PYTHONHASHSEED"] = hseed
        proc = subprocess.run(
            [sys.executable, "-c", snippet],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        hashes.append(proc.stdout.strip())
    assert len(hashes[0]) == 64
    assert hashes[0] == hashes[1], f"Dépendance PYTHONHASHSEED détectée : {hashes}"
