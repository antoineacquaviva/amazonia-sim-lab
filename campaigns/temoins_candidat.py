"""Parties témoins dédiées au profil candidat `v1_0_candidat` (`tests/temoins_v1_candidat.json`).

Totalement séparé du fichier historique `tests/temoins_rc5.json` (653 témoins v1.0-rc préservés).
Couvre : 3J–6J, Normal/Difficile, les 3 tables pures 4J sans centrale, les 9 cartes centrales
et les 3 familles de bots (`B3_ATTENTIF`, `B4_EXPERT`, `B6_ROLLOUT`) + témoins de base.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from bots import make_game_setup
from engine.assises import ALL_197_CIRCLES, CircleSpec
from engine.core import play_game
from engine.fin_alternative import FIN_ALTERNATIVE_JUMELLES, eligible_central_cards
from engine.rng import GameScenario
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    RULESET_PROFILE_CANDIDAT,
    GameState,
)

ROOT = Path(__file__).resolve().parent.parent
TEMOINS_CANDIDAT_PATH = ROOT / "tests" / "temoins_v1_candidat.json"
SCHEMA_CANDIDAT = "temoins-v1-candidat-v1"

_ISSUE_CODES: dict[str, str] = {
    OUTCOME_DECOMPTE_FINAL: "D",
    OUTCOME_TRIOMPHE_EVEIL: "V",
    OUTCOME_TRIOMPHE_SOMMEIL: "S",
    OUTCOME_TRIOMPHE_DOUBLE: "X",
}

_PURE_KEYS: tuple[str, ...] = ("N4-MHRE", "N4-MHOE", "N4-RHOE")


def _circle_by_key(key: str) -> CircleSpec:
    for c in ALL_197_CIRCLES:
        if c.key == key:
            return c
    raise KeyError(f"Cercle introuvable : {key!r}")


def _circle_for_central(card_id: str, n_players: int) -> CircleSpec:
    for c in ALL_197_CIRCLES:
        if c.n_players == n_players and card_id in eligible_central_cards(c.active_tiles):
            return c
    raise RuntimeError(f"Aucun cercle {n_players}J éligible pour la centrale {card_id!r}")


def build_candidat_witness_plan() -> list[tuple[str, CircleSpec, str, str | None]]:
    """Construit un plan compact couvrant 3J–6J, 2 difficultés, 3 pures, 9 centrales et 3 familles."""
    plan: list[tuple[str, CircleSpec, str, str | None]] = []

    # 1) Les 3 tables pures 4J sans centrale
    for idx, pkey in enumerate(_PURE_KEYS):
        c = _circle_by_key(pkey)
        diff = "NORMAL" if idx % 2 == 0 else "DIFFICILE"
        kind = ("B0_UNIFORME", "B3_ATTENTIF", "B6_ROLLOUT")[idx]
        plan.append((kind, c, diff, None))

    # 2) Les 9 cartes centrales réparties sur 3J, 4J, 5J, 6J × NORMAL/DIFFICILE × 3 familles
    sizes = (3, 4, 5, 6)
    families = ("B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT")
    for idx, card_id in enumerate(FIN_ALTERNATIVE_JUMELLES):
        n = sizes[idx % 4]
        diff = "NORMAL" if idx % 2 == 0 else "DIFFICILE"
        kind = families[idx % 3]
        c = _circle_for_central(card_id, n)
        plan.append((kind, c, diff, card_id))

    # 3) Complément tailles/difficultés/base (B0, B1, B3, B4, B6)
    extras: tuple[tuple[str, int, str, str], ...] = (
        ("B0_UNIFORME", 3, "NORMAL", "#01"),
        ("B0_UNIFORME", 6, "DIFFICILE", "#29"),
        ("B1_DEBUTANT", 3, "DIFFICILE", "#03"),
        ("B1_DEBUTANT", 5, "NORMAL", "#15"),
        ("B3_ATTENTIF", 6, "NORMAL", "#19"),
        ("B4_EXPERT", 3, "DIFFICILE", "#13"),
        ("B4_EXPERT", 6, "NORMAL", "#20"),
        ("B6_ROLLOUT", 4, "NORMAL", "#14"),
        ("B6_ROLLOUT", 5, "DIFFICILE", "#05"),
    )
    for kind, n, diff, card_id in extras:
        plan.append((kind, _circle_for_central(card_id, n), diff, card_id))

    return plan


def play_temoin_candidat(
    circle: CircleSpec,
    difficulty: str,
    kind: str,
    centrale_id: str | None,
    *,
    scenario_seed: int,
    bot_seed: int,
) -> str:
    """Joue une partie candidate officielle et retourne « score issue+tour centrale empreinte »."""
    st, ag = make_game_setup(
        circle.peuples,
        difficulty,
        kind,
        bot_seed=bot_seed,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=centrale_id,
    )
    chain = hashlib.sha256()

    def _absorb(state: GameState) -> None:
        chain.update(repr(state.canonical_snapshot()[:-1]).encode("utf-8"))

    res = play_game(
        st,
        GameScenario.generate(scenario_seed),
        ag,
        check_invariants=True,
    )
    _absorb(st)
    ct_lbl = "PURE" if st.central_track is None else st.central_track.card_id
    return (
        f"{res.score_final} {_ISSUE_CODES[res.outcome]}{res.tour_fin} "
        f"{ct_lbl} {chain.hexdigest()[:12]}"
    )


def compute_temoins_candidat() -> dict[str, str]:
    """Rejoue les témoins `v1_0_candidat` et retourne `{cle: empreinte}`."""
    plan = build_candidat_witness_plan()
    out: dict[str, str] = {}
    for idx, (kind, c, diff, cent) in enumerate(plan):
        cent_lbl = "PURE" if cent is None else cent
        key = f"{kind}|{c.key}|{diff}|{cent_lbl}"
        out[key] = play_temoin_candidat(
            c,
            diff,
            kind,
            cent,
            scenario_seed=970_000_000 + idx * 7919,
            bot_seed=980_000_000 + idx * 104_729,
        )
    return out


def save_temoins_candidat(path: Path = TEMOINS_CANDIDAT_PATH) -> dict[str, str]:
    data = compute_temoins_candidat()
    payload = {"schema": SCHEMA_CANDIDAT, "temoins": data}
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return data


def load_temoins_candidat(path: Path = TEMOINS_CANDIDAT_PATH) -> dict[str, str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema") != SCHEMA_CANDIDAT:
        raise ValueError(f"Schéma témoins candidat invalide : {raw.get('schema')!r}")
    return dict(raw["temoins"])


def verify_temoins_candidat(path: Path = TEMOINS_CANDIDAT_PATH) -> tuple[bool, list[str]]:
    expected = load_temoins_candidat(path)
    actual = compute_temoins_candidat()
    diffs: list[str] = []
    for k in sorted(set(expected) | set(actual)):
        if expected.get(k) != actual.get(k):
            diffs.append(f"{k}: attendu={expected.get(k)!r}, obtenu={actual.get(k)!r}")
    return (not diffs, diffs)


__all__ = (
    "SCHEMA_CANDIDAT",
    "TEMOINS_CANDIDAT_PATH",
    "build_candidat_witness_plan",
    "compute_temoins_candidat",
    "load_temoins_candidat",
    "play_temoin_candidat",
    "save_temoins_candidat",
    "verify_temoins_candidat",
)
