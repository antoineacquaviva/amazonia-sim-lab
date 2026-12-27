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

from bots import ObjectiveMode, make_agent
from campaigns.comparisons import paired_effects
from campaigns.metrics_s3 import GameSample, _round_ci, simulate_game_sample
from campaigns.stats import cluster_estimate, compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, CircleSpec

ROOT = Path(__file__).resolve().parents[1]
CIRCLES = {c.key: c for c in ALL_197_CIRCLES}
BOTS = {
    "B3": "B3_ATTENTIF",
    "B3_PRUDENT": "B3_PRUDENT",
    "B3_SANS_APPARIEMENT": "B3_SANS_APPARIEMENT",
    "B4": "B4_EXPERT",
    "B4_SANS_APPARIEMENT": "B4_SANS_APPARIEMENT",
    "B5": "B5_QUASI_OPTIMAL",
}
NEXT_BOT = {"B3_PRUDENT": "B3", "B3": "B4", "B4": "B5"}
STUDIES = {
    "progression": "Profil de recherche suivant, B3 vers B4 ou B4 vers B5",
    "conservation": "Priorité à la conservation avec le même profil",
    "priorite-triomphe": "Priorité au triomphe avec le même profil",
    "synergie": "Deux textes neutralisés, interaction calculée sur les quatre combinaisons",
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
SCHEMA = "sr2"


# Modules de campaigns/ dont dépend le résultat d'une étude (un test vérifie que la liste suit les imports)
MODULES_DE_L_ETUDE = ("comparisons", "metrics_s3", "stats", "study")


def fingerprint(root: Path = ROOT) -> str:
    """Empreinte du code qui joue une étude : moteur, bots et modules de mesure de l'étude.

    Ni la version de Python ni les autres fichiers de campaigns/ n'y entrent : les parties sont
    identiques d'un interpréteur à l'autre, et un code de rejeu passe ainsi d'une IA à l'autre.
    """
    h = hashlib.sha256(compute_engine_bots_sha256(root).encode())
    for nom in MODULES_DE_L_ETUDE:
        path = root / "campaigns" / f"{nom}.py"
        h.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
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
    other_tile: int = 0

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
        if (
            self.study == "information-sans-tisseur"
            and "#30" not in circle.active_tiles
        ):
            raise ValueError("Choisir un cercle avec le Tisseur")
        if self.study == "progression" and self.bot not in NEXT_BOT:
            raise ValueError("Choisir B3 ou B4 comme profil initial")
        if self.study == "synergie":
            if (
                self.other_tile == self.tile
                or f"#{self.other_tile:02}" not in circle.active_tiles
            ):
                raise ValueError(
                    f"Choisir deux tuiles distinctes parmi {circle.active_tiles}"
                )
        elif self.other_tile:
            raise ValueError("--other-tile est réservé aux synergies")
        if self.study in ("tuile", "synergie"):
            if f"#{self.tile:02}" not in circle.active_tiles:
                raise ValueError(
                    f"Choisir une tuile du cercle parmi {circle.active_tiles}"
                )
        elif self.tile:
            raise ValueError("--tile est réservé aux tuiles et synergies")
        return circle

    def token(self, version: str) -> str:
        self.validate()
        return ".".join([SCHEMA, version, *(str(v) for v in asdict(self).values())])

    @classmethod
    def parse(cls, token: str, version: str) -> Study:
        fields = token.split(".")
        if len(fields) != 10 or fields[0] != SCHEMA:
            raise ValueError("Identifiant de rejeu invalide")
        if fields[1] != version:
            raise ValueError(
                "Version différente du moteur, des bots ou de l’étude : retrouver la révision de l’essai"
            )
        spec = cls(
            fields[2],
            fields[3],
            fields[4],
            fields[5],
            int(fields[6]),
            int(fields[7]),
            int(fields[8]),
            int(fields[9]),
        )
        if token != spec.token(version):
            raise ValueError("Identifiant non canonique")
        return spec


def _play(
    spec: Study, circle: CircleSpec, index: int, variant: bool, *, mute: int = 0
) -> GameSample:
    change = spec.study if variant else ""
    information = spec.study.startswith("information")
    dice = spec.study.startswith("de-oiseaux")
    neutral = {f"#{mute:02}"} if mute else set()
    if change in ("tuile", "synergie"):
        neutral.add(f"#{spec.tile:02}")
    if change == "synergie":
        neutral.add(f"#{spec.other_tile:02}")
    objective = {
        "conservation": ObjectiveMode.CONSERVATION_PURE,
        "priorite-triomphe": ObjectiveMode.TRIOMPHE_PRIORITAIRE,
    }.get(change, ObjectiveMode.EQUILIBRE)
    bot = NEXT_BOT[spec.bot] if change == "progression" else spec.bot
    if spec.study == "information-sans-tisseur":
        neutral.add("#30")
    return simulate_game_sample(
        circle,
        spec.difficulty,
        lambda seed: make_agent(BOTS[bot], bot_seed=seed, objective=objective),
        scenario_seed=spec.seed + index,
        bot_seed=spec.seed + 100000 + index,
        rep_idx=index,
        wave2_confirm_pass=not (information or dice or change == "confirmation"),
        preplan_wave2=(information and variant) or spec.study == "de-oiseaux-prepare",
        early_oiseaux_die=dice and variant,
        oiseaux_prechoix_vague2=not dice,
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
        "stops": {
            key: sum(r.official_outcome == key for r in rows)
            for key in sorted({r.official_outcome for r in rows})
        },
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


def _interactions(
    both: list[GameSample],
    only_a: list[GameSample],
    only_b: list[GameSample],
    neither: list[GameSample],
) -> dict[str, Any]:
    """Interaction à quatre bras, calculée avant agrégation sur chaque scénario."""
    for rows in (only_a, only_b, neither):
        if [(s.circle_id, s.difficulty, s.scenario_seed, s.bot_seed) for s in rows] != [
            (s.circle_id, s.difficulty, s.scenario_seed, s.bot_seed) for s in both
        ]:
            raise ValueError("Les quatre bras doivent partager leurs tirages")
    official = []
    t7 = []
    for ab, a, b, none in zip(both, only_a, only_b, neither, strict=True):
        official.append(
            ab.strict_trees_saved_pct
            - a.strict_trees_saved_pct
            - b.strict_trees_saved_pct
            + none.strict_trees_saved_pct
        )
        t7.append(ab.t7_score_pct - a.t7_score_pct - b.t7_score_pct + none.t7_score_pct)
    return {
        "formula": "AB - A - B + 0",
        "official_score_pt": _round_ci(*cluster_estimate(official)),
        "t7_score_pt": _round_ci(*cluster_estimate(t7)),
        "only_a_official_pct": _summary(only_a)["official_score_pct"],
        "only_b_official_pct": _summary(only_b)["official_score_pct"],
        "strongest_case": both[
            max(range(len(official)), key=lambda i: abs(official[i]))
        ].rep_idx
        + 1,
    }


def _exposure(rows: list[GameSample], tid: str) -> dict[str, int]:
    return {
        "offered_games": len(rows),
        "invested_games": sum(tid in dict(r.tile_first_invest_turn) for r in rows),
        "built_games": sum(tid in dict(r.tile_built_turn) for r in rows),
        "activated_games": sum(dict(r.tile_activations).get(tid, 0) > 0 for r in rows),
        "activations": sum(dict(r.tile_activations).get(tid, 0) for r in rows),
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
    }
    if spec.tile:
        data["reference_exposure_t7"] = {
            f"#{tid:02}": _exposure(left, f"#{tid:02}")
            for tid in (spec.tile, spec.other_tile)
            if tid
        }
    if spec.study == "synergie":
        only_a = [_play(spec, circle, i, False, mute=spec.other_tile) for i in indices]
        only_b = [_play(spec, circle, i, False, mute=spec.tile) for i in indices]
        data["interaction"] = _interactions(left, only_a, only_b, right)
    data["compute_ms"] = round((perf_counter() - start) * 1000, 2)
    if case is not None:
        data["detail"] = {"reference": _detail(left[0]), "variant": _detail(right[0])}
    else:
        cache_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=cache_dir, delete=False
        ) as f:
            json.dump(data, f, allow_nan=False, ensure_ascii=False)
        Path(f.name).replace(path)
    return {
        **data,
        "cache_hit": False,
        "games_run": (4 if spec.study == "synergie" else 2) * len(indices),
    }
