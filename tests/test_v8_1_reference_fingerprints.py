"""Tests de non-régression contre empreintes de référence figées V8.1 et déterminisme PYTHONHASHSEED.

Compare l'exécution courante du Cœur V8.1 scellé (`V8.1-Blanc`, 3..6J, miroirs chiraux,
Double Horizon T8, 3 sondes d'ablation § 5 et leviers de contingence § 6 P3/P4 & Abatteuse douce)
aux empreintes SHA-256 d'octets d'état, scores, causes de fin et compteurs physiques figés dans
`contracts/reference_trajectories_v8_1.json`.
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
REF_V8_1_FILE = ROOT / "contracts" / "reference_trajectories_v8_1.json"
REF_V8_ARCHIVE_FILE = ROOT / "contracts" / "reference_trajectories_v8.json"
REF_V7_ARCHIVE_FILE = ROOT / "contracts" / "reference_trajectories_v7.json"


def test_frozen_reference_trajectories_v8_1() -> None:
    """Vérifie bit-à-bit les 32 parties témoins figées V8.1 (et la préservation des archives V8.0 & V7)."""
    assert REF_V7_ARCHIVE_FILE.is_file(), (
        f"Archive V7 sanctuarisée manquante : {REF_V7_ARCHIVE_FILE}"
    )
    assert REF_V8_ARCHIVE_FILE.is_file(), (
        f"Archive V8.0 sanctuarisée manquante : {REF_V8_ARCHIVE_FILE}"
    )
    assert REF_V8_1_FILE.is_file(), f"Fichier d'empreintes V8.1 manquant : {REF_V8_1_FILE}"
    doc = json.loads(REF_V8_1_FILE.read_text(encoding="utf-8"))
    assert doc.get("schema_version") == "8.1.0"
    cases = doc["cases"]
    assert len(cases) == 32

    probe_count = 0
    lever_count = 0
    dh_count = 0
    for item in cases:
        cid = str(item["case_id"])
        assert str(item["era"]) == "v8.1"
        raw_cfg = item["config"]
        exp = item["expected"]
        if cid.startswith("v81_probe_"):
            probe_count += 1
        if cid.startswith("v81_lever_"):
            lever_count += 1
        if bool(raw_cfg["continue_after_early_victory"]):
            dh_count += 1

        cfg = GameConfig(
            n_players=int(raw_cfg["n_players"]),
            mode=int(raw_cfg["mode"]),
            peuples=tuple(str(p) for p in raw_cfg["peuples"]),
            exp_seed=int(raw_cfg["exp_seed"]),
            rep_id=int(raw_cfg["rep_id"]),
            max_revision_passes=int(raw_cfg["max_revision_passes"]),
            rules_preset=str(raw_cfg["rules_preset"]),
            continue_after_early_victory=bool(raw_cfg["continue_after_early_victory"]),
            probe_duel_entry_only=bool(raw_cfg["probe_duel_entry_only"]),
            probe_croc_2def=bool(raw_cfg["probe_croc_2def"]),
            probe_no_ralliement=bool(raw_cfg["probe_no_ralliement"]),
            v81_min_early_victory_turn=int(raw_cfg["v81_min_early_victory_turn"]),
            v81_machines_start_p3_p4=bool(raw_cfg["v81_machines_start_p3_p4"]),
            v81_abatteuse_soft_stump_first=bool(raw_cfg["v81_abatteuse_soft_stump_first"]),
            v81_croc_neighbors_only=bool(raw_cfg["v81_croc_neighbors_only"]),
            v81_alterations_cap=int(raw_cfg["v81_alterations_cap"]),
            v81_essaim_cap=int(raw_cfg["v81_essaim_cap"]),
            v81_vigie_opens_frontiers=bool(raw_cfg["v81_vigie_opens_frontiers"]),
        )
        st = GameState(cfg)
        trk = TelemetryTracker()
        over = play_game_b0(st, telemetry=trk)
        ed = get_edited_game_over(st, over)
        summary = trk.summary()
        v81_summary = trk.v80_summary()
        actual_sha = hashlib.sha256(st.raw_used_bytes()).hexdigest()

        assert over.tour_fin == int(exp["tour_fin"]), f"{cid}: tour_fin divergent"
        assert over.cause_fin == str(exp["cause_fin"]), f"{cid}: cause_fin divergente"
        assert over.score_arbres == int(exp["score_arbres"]), f"{cid}: score_arbres divergent"
        assert round(over.ratio_arbres * 10000) == int(exp["ratio_arbres_bp"]), (
            f"{cid}: ratio_arbres_bp divergent"
        )
        assert actual_sha == str(exp["final_state_sha256"]), (
            f"{cid}: octets finaux GameState divergents de la référence figée V8.1"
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
        assert v81_summary.m11_1_violations == 0 and int(exp["m11_1_violations"]) == 0, (
            f"{cid}: violation M11.1 détectée"
        )
        assert ed.tour_fin == int(exp["edited_tour_fin"]), f"{cid}: edited_tour_fin divergent"
        assert ed.cause_fin == str(exp["edited_cause_fin"]), (
            f"{cid}: edited_cause_fin divergente"
        )
        assert ed.score_arbres == int(exp["edited_score_arbres"]), (
            f"{cid}: edited_score_arbres divergent"
        )

    assert probe_count == 3
    assert lever_count == 9
    assert dh_count >= 7


def test_pythonhashseed_determinism_across_all_v8_1_bots() -> None:
    """Les trajectoires de B0, B1, B2, B_Course, B_Prepa et B3 en V8.1 sont indépendantes de PYTHONHASHSEED."""
    snippet = (
        "import hashlib, engine.effects\n"
        "from engine.state import RULES_PRESET_V8_1, GameConfig, GameState\n"
        "from bots.bot_b0 import play_game_b0\n"
        "from bots.heuristic_engine import (\n"
        "    play_game_b1, play_game_b2, play_game_b_course, play_game_b_prepa\n"
        ")\n"
        "from bots.bot_b3_rh import play_game_b3\n"
        "cfg = GameConfig(n_players=4, mode=4, peuples=('M','R','H','I'), exp_seed=8891, rep_id=2, "
        "rules_preset=RULES_PRESET_V8_1, continue_after_early_victory=True)\n"
        "dig = hashlib.sha256()\n"
        "for fn in (play_game_b0, play_game_b1, play_game_b2, play_game_b_course, play_game_b_prepa):\n"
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
    assert hashes[0] == hashes[1], f"Dépendance PYTHONHASHSEED V8.1 détectée : {hashes}"
