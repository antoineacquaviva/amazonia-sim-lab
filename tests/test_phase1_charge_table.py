"""Tests de P1.2 : capteur cognitif charge_table en lecture seule et audit des 30 CLAUSE_KEYS."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path

from bots import make_agent
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import CLAUSE_KEYS, GameState
from instruments.charge_table import (
    CLAUSE_STATIC_AUDIT,
    ChargeTableObserver,
    audit_clause_keys_static,
    measure_game_charge,
)
from instruments.common import (
    canonical_game_fingerprint,
    make_game_config,
    select_starts,
)

ROOT = Path(__file__).resolve().parent.parent


def test_socle_gele_et_etancheite_ast() -> None:
    ref = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", "archive/v1.0-rc"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    base_ref = "archive/v1.0-rc" if ref.returncode == 0 else "6faf3d1"
    diff = subprocess.run(
        ["git", "diff", base_ref, "--", "docs/sources_v9/"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert diff.stdout == "", f"Documents scellés modifiés :\n{diff.stdout[:500]}"

    src = (ROOT / "instruments" / "charge_table.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    forbidden = ("bots.valuation", "bots.agents", "bots.search", "bots.beliefs")
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            assert not any(node.module.startswith(f) for f in forbidden), node.module
        elif isinstance(node, ast.Import):
            for alias in node.names:
                assert not any(alias.name.startswith(f) for f in forbidden), alias.name

    assert set(CLAUSE_STATIC_AUDIT.keys()) == set(CLAUSE_KEYS)
    assert len(CLAUSE_KEYS) == 30
    audit = audit_clause_keys_static()
    assert audit["n_keys"] == 30
    assert audit["counts"]["HERITE_OBSOLETE"] == 3
    assert audit["counts"]["GARDE_STRUCTURELLE"] == 1
    assert audit["counts"]["ACTIF"] == 26


def test_non_contamination_bit_a_bit_15_parties() -> None:
    starts = select_starts(n_tables=8, difficulties=("NORMAL", "DIFFICILE"))
    cases: list[tuple[int, str, str]] = [
        (i, s[1], "B3_ATTENTIF") for i, s in enumerate(starts[:10])
    ] + [(10 + i, s[1], "B6_ROLLOUT") for i, s in enumerate(starts[:5])]
    assert len(cases) == 15

    for idx, (_i, _d, bot_name) in enumerate(cases):
        circle, diff = starts[idx % len(starts)]
        cfg = make_game_config(circle, diff, continue_after_triomphe=True)
        sc = GameScenario.generate(7000 + idx)
        b_seed = 8000 + idx

        st_ref = GameState(cfg)
        play_game(st_ref, sc, make_agent(bot_name, bot_seed=b_seed), check_invariants=False)
        fp_ref = canonical_game_fingerprint(st_ref)

        st_obs = GameState(cfg)
        obs = ChargeTableObserver()
        play_game(
            st_obs,
            sc,
            make_agent(bot_name, bot_seed=b_seed),
            check_invariants=False,
            invariant_hook=obs.on_hook,
        )
        assert canonical_game_fingerprint(st_obs) == fp_ref

        rec = obs.finalize(st_obs)
        assert set(rec["b1"]["clauses_30"].keys()) == set(CLAUSE_KEYS)
        assert rec["b3"]["n_ouvertures"] == rec["off_turns"]
        assert rec["b4"]["n_assauts"] == rec["off_turns"]
        assert rec["b4"]["conditions_assaut_total"] >= 0
        assert 0.0 <= rec["b6"]["pct_gestes_sans_decision"] <= 100.0

        # Même résultat via measure_game_charge
        st_m = GameState(cfg)
        rec_m = measure_game_charge(
            st_m, sc, lambda s, bn=bot_name: make_agent(bn, bot_seed=s), bot_seed=b_seed
        )
        assert rec_m == rec


def test_inertie_labo_comparer_et_cli_charge_table() -> None:
    code = (
        "import sys; "
        "from scripts.labo import main; "
        "rc = main(['comparer', '--bots', 'B3_ATTENTIF', '--max-paires', '8', '--workers', '1', '--budget-s', '20', '--json']); "
        "assert rc == 0; "
        "assert 'instruments.charge_table' not in sys.modules, 'charge_table importé à tort'"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    cell = data["cellules"][0]
    assert cell["verdict"] == "IDENTIQUE"

    cli = subprocess.run(
        [
            sys.executable,
            "scripts/labo.py",
            "charge-table",
            "--tables",
            "2",
            "--graines",
            "1",
            "--json",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    rep = json.loads(cli.stdout)
    assert rep["schema"] == "charge-table-v1"
    assert rep["global"]["n_games"] == 4
    assert len(rep["global"]["b1"]["clauses_30"]) == 30
