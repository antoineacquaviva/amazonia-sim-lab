"""Essais appariés courts et rejouables, sans service externe."""

from __future__ import annotations

import hashlib
import json
import platform
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter
from typing import Any

from bots import make_agent
from campaigns.comparisons import paired_effects
from campaigns.metrics_s3 import GameSample, simulate_game_sample
from campaigns.stats import compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, CircleSpec

ROOT = Path(__file__).resolve().parents[1]
CIRCLES = {c.key: c for c in ALL_197_CIRCLES}
BOTS = {"B3": "B3_ATTENTIF", "B4": "B4_EXPERT", "B5": "B5_QUASI_OPTIMAL"}
STUDIES = {
    "information": "Pose 2 préparée avant résolution de V1, sans confirmation dans les deux bras",
    "information-sans-tisseur": "Même comparaison avec Tisseur neutralisé dans les deux bras",
    "de-oiseaux": "Dé choisi avant V1, poses informées sans confirmation dans les deux bras",
    "de-oiseaux-prepare": "Dé choisi avant V1, poses préparées sans confirmation dans les deux bras",
    "confirmation": "Sans confirmation de la deuxième vague",
    "infiltration": "Infiltration interdite",
    "triomphe": "Sans arrêt anticipé",
    "machines": "Machines indifférenciées",
    "tuile": "Texte neutralisé, support conservé",
}
SCHEMA = "sr1"


def fingerprint(root: Path = ROOT) -> str:
    h = hashlib.sha256(compute_engine_bots_sha256(root).encode())
    for path in [
        *sorted((root / "campaigns").glob("*.py")),
        root / "scripts/run_campagne_v1_0_rc1.py",
    ]:
        h.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    h.update(f"{platform.python_implementation()} {platform.python_version()}".encode())
    return h.hexdigest()[:24]


@dataclass(frozen=True)
class Study:
    study: str
    circle: str = "N4-MROH"
    difficulty: str = "NORMAL"
    bot: str = "B3"
    pairs: int = 4
    seed: int = 100000
    tile: int = 0

    def validate(self) -> CircleSpec:
        if self.study not in STUDIES or self.circle not in CIRCLES:
            raise ValueError("Expérience ou cercle canonique inconnu")
        if self.difficulty not in DIFFICULTIES or self.bot not in BOTS:
            raise ValueError("Difficulté ou profil inconnu")
        if not (1 <= self.pairs <= 32 and 0 <= self.seed < 2**63):
            raise ValueError(
                "Essai court de 1 à 32 paires, graine positive ou nulle sur 63 bits"
            )
        circle = CIRCLES[self.circle]
        if self.study.startswith("de-oiseaux") and "OISEAUX" not in circle.peuples:
            raise ValueError("Choisir un cercle avec les Oiseaux")
        if self.study == "information-sans-tisseur" and "#30" not in circle.active_tiles:
            raise ValueError("Choisir un cercle avec le Tisseur")
        if self.study == "tuile":
            if f"#{self.tile:02}" not in circle.active_tiles:
                raise ValueError(
                    f"Choisir une tuile du cercle parmi {circle.active_tiles}"
                )
        elif self.tile:
            raise ValueError("--tile est réservé à l’étude tuile")
        return circle

    def token(self, version: str) -> str:
        self.validate()
        return ".".join([SCHEMA, version, *(str(v) for v in asdict(self).values())])

    @classmethod
    def parse(cls, token: str, version: str) -> Study:
        fields = token.split(".")
        if len(fields) != 9 or fields[0] != SCHEMA:
            raise ValueError("Identifiant de rejeu invalide")
        if fields[1] != version:
            raise ValueError(
                "Version différente, retrouver la révision et le Python de l’essai"
            )
        spec = cls(
            fields[2],
            fields[3],
            fields[4],
            fields[5],
            int(fields[6]),
            int(fields[7]),
            int(fields[8]),
        )
        if token != spec.token(version):
            raise ValueError("Identifiant non canonique")
        return spec


def _play(spec: Study, circle: CircleSpec, index: int, variant: bool) -> GameSample:
    change = spec.study if variant else ""
    information = spec.study.startswith("information")
    dice = spec.study.startswith("de-oiseaux")
    neutral = set()
    if change == "tuile":
        neutral.add(f"#{spec.tile:02}")
    if spec.study == "information-sans-tisseur":
        neutral.add("#30")
    return simulate_game_sample(
        circle,
        spec.difficulty,
        lambda seed: make_agent(BOTS[spec.bot], bot_seed=seed),
        scenario_seed=spec.seed + index,
        bot_seed=spec.seed + 100000 + index,
        rep_idx=index,
        wave2_confirm_pass=not (information or dice or change == "confirmation"),
        preplan_wave2=(information and variant) or spec.study == "de-oiseaux-prepare",
        early_oiseaux_die=dice and variant,
        forbid_infiltrer=change == "infiltration",
        disable_triomphe=change == "triomphe",
        undifferentiated_machines_probe=change == "machines",
        neutralized_tiles=frozenset(neutral),
    )


def _summary(rows: list[GameSample]) -> dict[str, Any]:
    n = len(rows)
    return {
        "official_score_pct": round(sum(r.strict_trees_saved_pct for r in rows) / n, 4),
        "t7_score_pct": round(sum(r.t7_score_pct for r in rows) / n, 4),
        "triomphes": sum(r.is_triomphe for r in rows),
        "prepared": sum(r.preplanned_moves for r in rows),
        "fallbacks": sum(r.fallback_moves for r in rows),
        "early_dice": sum(r.early_dice for r in rows),
        "tisseur_turns": sum(dict(r.tile_activations).get("#30", 0) for r in rows),
        "w2_revisions": sum(r.w2_revised_moves for r in rows),
        "w2_collisions": sum(r.wave_tile_collisions[1] for r in rows),
        "tiles_built": sum(r.tiles_built for r in rows),
        "infiltrations": sum(r.accalmie_counts[2] for r in rows),
    }


def _detail(row: GameSample) -> dict[str, Any]:
    return {
        "outcome": row.official_outcome,
        "stop": row.official_tour_fin,
        "official_trees": row.official_score_final,
        "t7_trees": row.t7_score_final,
        "t7_by_ray": list(row.ray_trees_t7),
        "builds": dict(row.tile_built_turn),
        "roots": dict(row.tile_rooted_turn),
        "automatic_roots": row.automatic_roots,
        "activations": dict(row.tile_activations),
        "standing_by_turn_pct": [round(turn[1], 2) for turn in row.turn_snapshots],
    }


def run_study(
    spec: Study,
    *,
    case: int | None = None,
    fresh: bool = False,
    cache_dir: Path = ROOT / ".tmp_runs" / "studies",
) -> dict[str, Any]:
    """Le rejeu indépendant du cache fonctionne aussi sur une autre copie identique."""
    start = perf_counter()
    circle = spec.validate()
    version = fingerprint()
    token = spec.token(version)
    if case is not None and not 1 <= case <= spec.pairs:
        raise ValueError("Numéro de paire hors de l’essai")
    path = cache_dir / f"{token}.json"
    if not fresh and case is None and path.is_file():
        try:
            stored = json.loads(path.read_text(encoding="utf-8"))
            if (
                isinstance(stored, dict)
                and stored.get("replay") == token
                and "effects" in stored
            ):
                return {**stored, "cache_hit": True, "games_run": 0}
        except (OSError, ValueError):
            pass  # L’écriture interrompue d’un ancien cache ne bloque pas la simulation.
    indices = range(spec.pairs) if case is None else range(case - 1, case)
    left = [_play(spec, circle, i, False) for i in indices]
    right = [_play(spec, circle, i, True) for i in indices]
    effects = paired_effects(left, right)
    delta = [
        v.strict_trees_saved_pct - r.strict_trees_saved_pct
        for r, v in zip(left, right, strict=True)
    ]
    best = max(range(len(delta)), key=lambda i: abs(delta[i]))
    example = left[best]
    data: dict[str, Any] = {
        "schema": SCHEMA,
        "replay": token,
        "parameters": asdict(spec),
        "runtime": f"{platform.python_implementation()} {platform.python_version()}",
        "scope": "Exploratoire, un cercle. Écarts variante moins référence. Précision inconnue si null.",
        "variant_name": STUDIES[spec.study],
        "reference": _summary(left),
        "variant": _summary(right),
        "effects": effects,
        "official_score_pairs": {
            "better": sum(d > 0 for d in delta),
            "equal": delta.count(0.0),
            "worse": sum(d < 0 for d in delta),
        },
        "example": {
            "case": example.rep_idx + 1,
            "scenario_seed": example.scenario_seed,
            "bot_seed": example.bot_seed,
            "official_delta_pt": round(delta[best], 4),
        },
        "compute_ms": round((perf_counter() - start) * 1000, 2),
    }
    if case is not None:
        data["detail"] = {"reference": _detail(left[0]), "variant": _detail(right[0])}
    else:
        cache_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=cache_dir, delete=False
        ) as f:
            json.dump(data, f, allow_nan=False, ensure_ascii=False)
        Path(f.name).replace(path)
    return {**data, "cache_hit": False, "games_run": 2 * len(indices)}
