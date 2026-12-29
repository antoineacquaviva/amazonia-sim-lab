"""Réserve déterministe de graines pour la Marche 4 (`holdout_v1`).

Hache chaque `scenario_seed` par `sha256("holdout_v1:" + str(scenario_seed))` afin de mettre
sous scellés environ 1/3 des graines en mode `EXPLORATION_M2_M3`, et de ne les déverrouiller
qu'en mode `CONFIRMATION_M4`.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

MODE_EXPLORATION_M2_M3: str = "EXPLORATION_M2_M3"
MODE_CONFIRMATION_M4: str = "CONFIRMATION_M4"
VALID_HOLDOUT_MODES: tuple[str, ...] = (
    MODE_EXPLORATION_M2_M3,
    MODE_CONFIRMATION_M4,
)
VALID_HOLDOUT_POLICIES: tuple[str, ...] = ("block", "filter")


class HoldoutBlockedError(ValueError):
    """Levée lorsqu'une graine scellée Marche 4 est soumise en exploration avec policy='block'."""


def is_holdout_seed(scenario_seed: int) -> bool:
    """Retourne True si `scenario_seed` appartient au tiers scellé Marche 4."""
    digest = hashlib.sha256(f"holdout_v1:{int(scenario_seed)}".encode()).digest()
    return (int.from_bytes(digest, "big") % 3) == 0


def partition_seeds(seeds: Iterable[int]) -> tuple[list[int], list[int]]:
    """Sépare les graines en `(exploration_seeds, holdout_m4_seeds)` sans doublons."""
    explo: list[int] = []
    sealed: list[int] = []
    seen: set[int] = set()
    for s in seeds:
        si = int(s)
        if si in seen:
            continue
        seen.add(si)
        if is_holdout_seed(si):
            sealed.append(si)
        else:
            explo.append(si)
    return (explo, sealed)


@dataclass(frozen=True, slots=True)
class HoldoutAudit:
    """Trace d'audit de l'application de la barrière de réserve de graines."""

    mode: str
    policy: str
    n_received: int
    n_retained: int
    n_sealed_detected: int
    sealed_seeds: tuple[int, ...]
    unsealed_m4: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "policy": self.policy,
            "n_received": self.n_received,
            "n_retained": self.n_retained,
            "n_sealed_detected": self.n_sealed_detected,
            "sealed_seeds": list(self.sealed_seeds),
            "unsealed_m4": self.unsealed_m4,
        }


def _validate_mode_policy(mode: str, policy: str) -> None:
    if mode not in VALID_HOLDOUT_MODES:
        raise ValueError(
            f"Mode de réserve invalide : {mode!r} (attendu dans {VALID_HOLDOUT_MODES!r})"
        )
    if policy not in VALID_HOLDOUT_POLICIES:
        raise ValueError(
            f"Politique de réserve invalide : {policy!r} (attendu dans {VALID_HOLDOUT_POLICIES!r})"
        )


def _extract_seed(journal: Mapping[str, Any]) -> int | None:
    meta = journal.get("meta")
    if isinstance(meta, Mapping):
        val = meta.get("scenario_seed")
        if isinstance(val, int) and not isinstance(val, bool):
            return val
    return None


def enforce_seed_holdout(
    journals: Iterable[Mapping[str, Any]],
    *,
    mode: str = MODE_EXPLORATION_M2_M3,
    policy: str = "block",
) -> tuple[list[Mapping[str, Any]], HoldoutAudit]:
    """Applique la barrière de réserve sur une séquence de journaux bruts."""
    _validate_mode_policy(mode, policy)
    items = list(journals)
    retained: list[Mapping[str, Any]] = []
    sealed_seen: set[int] = set()
    n_sealed = 0
    for j in items:
        seed = _extract_seed(j)
        if seed is not None and is_holdout_seed(seed):
            n_sealed += 1
            sealed_seen.add(seed)
            if mode == MODE_EXPLORATION_M2_M3:
                if policy == "block":
                    raise HoldoutBlockedError(
                        f"Graine scellée Marche 4 interdite en {mode} : scenario_seed={seed}"
                    )
                continue
        retained.append(j)
    audit = HoldoutAudit(
        mode=mode,
        policy=policy,
        n_received=len(items),
        n_retained=len(retained),
        n_sealed_detected=n_sealed,
        sealed_seeds=tuple(sorted(sealed_seen)),
        unsealed_m4=(mode == MODE_CONFIRMATION_M4),
    )
    return (retained, audit)


def enforce_holdout_on_groups(
    items: Iterable[Any],
    seeds_getter: Any,
    *,
    mode: str = MODE_EXPLORATION_M2_M3,
    policy: str = "block",
) -> tuple[list[Any], HoldoutAudit]:
    """Applique la barrière de réserve sur des structures groupées (P1 trios, P2 rejeux, P3 paires)."""
    _validate_mode_policy(mode, policy)
    seq = list(items)
    retained: list[Any] = []
    sealed_seen: set[int] = set()
    n_sealed = 0
    for item in seq:
        raw_seeds: Sequence[int | None] = tuple(seeds_getter(item))
        item_sealed = [
            int(s)
            for s in raw_seeds
            if isinstance(s, int) and not isinstance(s, bool) and is_holdout_seed(s)
        ]
        if item_sealed:
            n_sealed += 1
            sealed_seen.update(item_sealed)
            if mode == MODE_EXPLORATION_M2_M3:
                if policy == "block":
                    raise HoldoutBlockedError(
                        f"Graine(s) scellée(s) Marche 4 interdite(s) en {mode} : {sorted(set(item_sealed))}"
                    )
                continue
        retained.append(item)
    audit = HoldoutAudit(
        mode=mode,
        policy=policy,
        n_received=len(seq),
        n_retained=len(retained),
        n_sealed_detected=n_sealed,
        sealed_seeds=tuple(sorted(sealed_seen)),
        unsealed_m4=(mode == MODE_CONFIRMATION_M4),
    )
    return (retained, audit)


def enforce_p1_holdout(
    ablations: Iterable[Any],
    *,
    mode: str = MODE_EXPLORATION_M2_M3,
    policy: str = "block",
) -> tuple[list[Any], HoldoutAudit]:
    """Barrière Marche 4 pour les trios P1 (`(tile_id, (j_a, j_k, j_i))` ou dicts `run_sonde_p1_trio`)."""

    def _seeds(item: Any) -> list[int | None]:
        if isinstance(item, Mapping):
            meta = item.get("meta")
            s0 = meta.get("scenario_seed") if isinstance(meta, Mapping) else None
            jours = item.get("journals")
            out: list[int | None] = [s0 if isinstance(s0, int) and not isinstance(s0, bool) else None]
            if isinstance(jours, Mapping):
                for j in jours.values():
                    if isinstance(j, Mapping):
                        out.append(_extract_seed(j))
            return out
        if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (tuple, list)):
            return [_extract_seed(j) for j in item[1] if isinstance(j, Mapping)]
        return []

    return enforce_holdout_on_groups(ablations, _seeds, mode=mode, policy=policy)


def enforce_p2_holdout(
    rejeux: Iterable[Any],
    *,
    mode: str = MODE_EXPLORATION_M2_M3,
    policy: str = "block",
) -> tuple[list[Any], HoldoutAudit]:
    """Barrière Marche 4 pour les rejeux P2 (`(j_orig, idx, branches)` ou dicts enrichis)."""

    def _seeds(item: Any) -> list[int | None]:
        out: list[int | None] = []
        if isinstance(item, Mapping):
            j_orig = item.get("journal")
            branches = item.get("branches")
            if isinstance(j_orig, Mapping):
                out.append(_extract_seed(j_orig))
            if isinstance(branches, Mapping):
                for seq in branches.values():
                    if isinstance(seq, (list, tuple)):
                        for jb in seq:
                            if isinstance(jb, Mapping):
                                out.append(_extract_seed(jb))
            return out
        if isinstance(item, tuple) and len(item) >= 3:
            j_orig, _, branches = item[0], item[1], item[2]
            if isinstance(j_orig, Mapping):
                out.append(_extract_seed(j_orig))
            if isinstance(branches, Mapping):
                for seq in branches.values():
                    if isinstance(seq, (list, tuple)):
                        for jb in seq:
                            if isinstance(jb, Mapping):
                                out.append(_extract_seed(jb))
        return out

    return enforce_holdout_on_groups(rejeux, _seeds, mode=mode, policy=policy)


def enforce_p3_holdout(
    equipes: Iterable[Any],
    *,
    mode: str = MODE_EXPLORATION_M2_M3,
    policy: str = "block",
) -> tuple[list[Any], HoldoutAudit]:
    """Barrière Marche 4 pour les paires P3 (`(nom_contraste, (j_var, j_ref))`)."""

    def _seeds(item: Any) -> list[int | None]:
        if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (tuple, list)):
            return [_extract_seed(j) for j in item[1] if isinstance(j, Mapping)]
        if isinstance(item, Mapping):
            ja = item.get("variante")
            jb = item.get("reference")
            out: list[int | None] = []
            if isinstance(ja, Mapping):
                out.append(_extract_seed(ja))
            if isinstance(jb, Mapping):
                out.append(_extract_seed(jb))
            return out
        return []

    return enforce_holdout_on_groups(equipes, _seeds, mode=mode, policy=policy)


__all__ = (
    "MODE_CONFIRMATION_M4",
    "MODE_EXPLORATION_M2_M3",
    "VALID_HOLDOUT_MODES",
    "VALID_HOLDOUT_POLICIES",
    "HoldoutAudit",
    "HoldoutBlockedError",
    "enforce_holdout_on_groups",
    "enforce_p1_holdout",
    "enforce_p2_holdout",
    "enforce_p3_holdout",
    "enforce_seed_holdout",
    "is_holdout_seed",
    "partition_seeds",
)
