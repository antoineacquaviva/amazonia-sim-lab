"""Études modulaires par « Tuiles à blanc » (`NEUTRE`) et carrés factoriels 2×2 sur les 15 frontières V9.0.

100 % stdlib PyPy 3.11 / CPython 3.12 (zéro dépendance tierce).
Fournit l'infrastructure combinatoire générique pour le Chantier des 30 Tuiles V9.0 :
`SUBSET`, `SOLO_ISOLATED`, `LEAVE_ONE_OUT`, `SOLO_AND_ECOSYSTEM`, `EDGE_2X2` et `CUSTOM_VARIANTS`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from engine.state import MATRICE_PAIRES

__all__ = (
    "CANONICAL_15_EDGES",
    "CANONICAL_30_TILES",
    "CANONICAL_30_TILES_SET",
    "ModularVariantSpec",
    "build_all_neutre_tile_profiles",
    "build_tile_profiles_from_active_subset",
    "build_tile_profiles_from_neutral_subset",
    "resolve_modular_study_variants",
    "resolve_slot_selection",
)

CANONICAL_30_TILES: tuple[str, ...] = (
    "G1",
    "G2",
    "G3",
    "G4",
    "G5",
    "G6",
    "G7",
    "G8",
    "G9",
    "G10",
    "G11",
    "G12",
    "G13",
    "G14",
    "G15",
    "R1",
    "R2",
    "R3",
    "R4",
    "R5",
    "R6",
    "R7",
    "R8",
    "R9",
    "R10",
    "M1",
    "M2",
    "M3",
    "M4",
    "M5",
)
CANONICAL_30_TILES_SET: frozenset[str] = frozenset(CANONICAL_30_TILES)

# 15 lisières canoniques (ordre stable conforme à MATRICE_PAIRES)
_ORDERED_EDGE_KEYS: tuple[str, ...] = (
    "M_R",
    "M_O",
    "R_O",
    "M_H",
    "M_E",
    "R_H",
    "R_E",
    "O_H",
    "O_E",
    "M_I",
    "R_I",
    "O_I",
    "H_E",
    "H_I",
    "E_I",
)
CANONICAL_15_EDGES: dict[str, tuple[str, str]] = {
    edge_key: MATRICE_PAIRES[edge_key] for edge_key in _ORDERED_EDGE_KEYS
}


def _sort_slots_canon(slots: set[str] | list[str] | tuple[str, ...]) -> tuple[str, ...]:
    s_set = set(slots)
    unknown = s_set - CANONICAL_30_TILES_SET
    if unknown:
        raise ValueError(f"Emplacements de tuiles inconnus : {sorted(unknown)}")
    return tuple(s for s in CANONICAL_30_TILES if s in s_set)



def build_all_neutre_tile_profiles() -> tuple[tuple[str, str], ...]:
    """Retourne `tile_profiles` mettant les 30 emplacements canoniques à `NEUTRE`."""
    return tuple((s, "NEUTRE") for s in CANONICAL_30_TILES)


def build_tile_profiles_from_active_subset(
    active_slots: set[str] | list[str] | tuple[str, ...],
    *,
    active_profile: str = "A",
    extra_overrides: tuple[tuple[str, str], ...] = (),
) -> tuple[tuple[str, str], ...]:
    """Construit `tile_profiles` en activant uniquement `active_slots` et mettant les autres à `NEUTRE`."""
    active_canon = set(_sort_slots_canon(active_slots))
    profs: dict[str, str] = {}
    for s in CANONICAL_30_TILES:
        if s in active_canon:
            if active_profile != "A":
                profs[s] = active_profile
        else:
            profs[s] = "NEUTRE"
    for k, v in extra_overrides:
        profs[str(k)] = str(v)
    return tuple(sorted(profs.items()))


def build_tile_profiles_from_neutral_subset(
    neutral_slots: set[str] | list[str] | tuple[str, ...],
    *,
    extra_overrides: tuple[tuple[str, str], ...] = (),
) -> tuple[tuple[str, str], ...]:
    """Construit `tile_profiles` en gardant toutes les tuiles actives sauf `neutral_slots` mis à `NEUTRE`."""
    neutral_canon = set(_sort_slots_canon(neutral_slots))
    active = [s for s in CANONICAL_30_TILES if s not in neutral_canon]
    return build_tile_profiles_from_active_subset(active, extra_overrides=extra_overrides)


def resolve_slot_selection(spec: Any) -> tuple[str, ...]:
    """Résout une sélection flexible d'emplacements : liste, `ALL`, `NONE`, `G`/`R`/`M`, `EDGE:<k>`."""
    if spec is None:
        return ()
    if isinstance(spec, str):
        tok = spec.strip().upper()
        if tok in ("", "NONE", "EMPTY", "ALL_NEUTRE"):
            return ()
        if tok in ("ALL", "ALL_30", "ALL_ACTIVE", "STANDARD_A"):
            return CANONICAL_30_TILES
        if tok in ("GARDIENS", "G"):
            return tuple(s for s in CANONICAL_30_TILES if s.startswith("G"))
        if tok in ("REVES", "R"):
            return tuple(s for s in CANONICAL_30_TILES if s.startswith("R"))
        if tok in ("NIDS", "M", "CROISSANCE"):
            return tuple(s for s in CANONICAL_30_TILES if s.startswith("M"))
        if tok.startswith("EDGE:"):
            ek = tok.split(":", 1)[1]
            if ek not in MATRICE_PAIRES:
                raise ValueError(f"Lisière inconnue : {ek!r}")
            return _sort_slots_canon(MATRICE_PAIRES[ek])
        if tok in CANONICAL_30_TILES_SET:
            return (tok,)
        if tok in MATRICE_PAIRES:
            return _sort_slots_canon(MATRICE_PAIRES[tok])
        raise ValueError(f"Sélection d'emplacements inconnue : {spec!r}")
    if isinstance(spec, (list, tuple, set)):
        collected: set[str] = set()
        for item in spec:
            collected.update(resolve_slot_selection(item))
        return _sort_slots_canon(collected)
    raise ValueError(f"Format de sélection d'emplacements invalide : {spec!r}")


@dataclass(frozen=True, slots=True)
class ModularVariantSpec:
    """Spécification exécutable d'une variante dans une étude modulaire à « Tuiles à blanc »."""

    variant_id: str
    study_role: str
    active_slots: tuple[str, ...]
    tile_profiles: tuple[tuple[str, str], ...]
    target_slots: tuple[str, ...] = ()
    group_id: str = ""
    required_any_slots: tuple[str, ...] = ()
    extra_meta: dict[str, Any] = field(default_factory=dict)



def _resolve_edge_list(edges_spec: Any) -> tuple[str, ...]:
    if edges_spec is None or str(edges_spec).upper() == "ALL":
        return _ORDERED_EDGE_KEYS
    if isinstance(edges_spec, str):
        ek = edges_spec.strip().upper()
        if ek not in MATRICE_PAIRES:
            raise ValueError(f"Lisière inconnue : {ek!r}")
        # Normaliser sur la clé canonique si l'utilisateur a écrit R_M au lieu de M_R
        pair_set = frozenset(MATRICE_PAIRES[ek])
        for canon_k, canon_pair in CANONICAL_15_EDGES.items():
            if frozenset(canon_pair) == pair_set:
                return (canon_k,)
        return (ek,)
    if isinstance(edges_spec, list):
        out: list[str] = []
        for item in edges_spec:
            for k in _resolve_edge_list(item):
                if k not in out:
                    out.append(k)
        return tuple(out)
    raise ValueError(f"Format de `edges` invalide : {edges_spec!r}")


def resolve_modular_study_variants(tile_study: dict[str, Any]) -> tuple[ModularVariantSpec, ...]:
    """Résout un bloc manifeste `tile_study` en variantes CRN dédupliquées.

    Types supportés :
    - `SUBSET` : sous-ensemble arbitraire (`active_slots`, `neutral_slots` ou `edge`)
    - `SOLO_ISOLATED` : plancher solo (`ALL_NEUTRE` vs `SOLO:<slot>`)
    - `LEAVE_ONE_OUT` : ablation écosystème (`ALL_ACTIVE` vs `LOO:<slot>`)
    - `SOLO_AND_ECOSYSTEM` : plancher solo + ablation écosystème + levier synergique L_syn
    - `EDGE_2X2` : carrés factoriels 2×2 sur les 15 frontières (`ALL_NEUTRE` ou `STANDARD_A` en fond)
    - `CUSTOM_VARIANTS` : liste libre de variantes nommées
    """
    study_type = str(tile_study.get("study_type", "SUBSET")).strip().upper()
    filter_by_presence = bool(tile_study.get("filter_tables_by_presence", False))

    variants_by_active: dict[tuple[str, ...], ModularVariantSpec] = {}
    ordered_keys: list[tuple[str, ...]] = []
    aliases: dict[str, str] = {}

    def _register(
        variant_id: str,
        study_role: str,
        active_slots: tuple[str, ...],
        *,
        target_slots: tuple[str, ...] = (),
        group_id: str = "",
        extra_meta: dict[str, Any] | None = None,
    ) -> str:
        canon_active = _sort_slots_canon(active_slots)
        if canon_active in variants_by_active:
            existing = variants_by_active[canon_active]
            aliases[variant_id] = existing.variant_id
            # Enrichir les métadonnées d'alias si plusieurs rôles partagent la même config (ex: EDGE_2X2 + SOLO)
            existing.extra_meta.setdefault("shared_aliases", []).append(
                {
                    "variant_id": variant_id,
                    "study_role": study_role,
                    "group_id": group_id,
                    "target_slots": list(target_slots),
                    **(extra_meta or {}),
                }
            )
            return existing.variant_id
        req_slots = target_slots if (filter_by_presence and target_slots) else ()
        spec = ModularVariantSpec(
            variant_id=variant_id,
            study_role=study_role,
            active_slots=canon_active,
            tile_profiles=build_tile_profiles_from_active_subset(canon_active),
            target_slots=target_slots,
            group_id=group_id,
            required_any_slots=req_slots,
            extra_meta=dict(extra_meta or {}),
        )
        variants_by_active[canon_active] = spec
        ordered_keys.append(canon_active)
        return variant_id

    if study_type == "SUBSET":
        if "active_slots" in tile_study:
            active_sub = resolve_slot_selection(tile_study["active_slots"])
        elif "slots" in tile_study:
            active_sub = resolve_slot_selection(tile_study["slots"])
        elif "neutral_slots" in tile_study:
            neut_sub = set(resolve_slot_selection(tile_study["neutral_slots"]))
            active_sub = tuple(s for s in CANONICAL_30_TILES if s not in neut_sub)
        elif "edge" in tile_study:
            active_sub = resolve_slot_selection(f"EDGE:{tile_study['edge']}")
        else:
            active_sub = ()
        baselines = tile_study.get("include_baselines", ["ALL_NEUTRE"])
        if isinstance(baselines, str):
            baselines = [baselines]
        for b_name in baselines:
            bu = str(b_name).upper()
            if bu == "ALL_NEUTRE":
                _register("ALL_NEUTRE", "baseline_neutre", (), group_id="BASELINE")
            elif bu in ("ALL_ACTIVE", "STANDARD_A"):
                _register("ALL_ACTIVE", "baseline_active", CANONICAL_30_TILES, group_id="BASELINE")
        sub_name = str(tile_study.get("subset_name", "SUBSET_CUSTOM"))
        _register(sub_name, "subset", active_sub, target_slots=active_sub, group_id=sub_name)

    elif study_type == "SOLO_ISOLATED":
        slots = resolve_slot_selection(tile_study.get("slots", "ALL"))
        _register("ALL_NEUTRE", "baseline_neutre", (), group_id="BASELINE")
        for s in slots:
            _register(f"SOLO:{s}", "solo", (s,), target_slots=(s,), group_id=s)

    elif study_type == "LEAVE_ONE_OUT":
        slots = resolve_slot_selection(tile_study.get("slots", "ALL"))
        _register("ALL_ACTIVE", "baseline_active", CANONICAL_30_TILES, group_id="BASELINE")
        for s in slots:
            rem = tuple(x for x in CANONICAL_30_TILES if x != s)
            _register(f"LOO:{s}", "loo", rem, target_slots=(s,), group_id=s)

    elif study_type == "SOLO_AND_ECOSYSTEM":
        slots = resolve_slot_selection(tile_study.get("slots", "ALL"))
        _register("ALL_NEUTRE", "baseline_neutre", (), group_id="BASELINE")
        _register("ALL_ACTIVE", "baseline_active", CANONICAL_30_TILES, group_id="BASELINE")
        for s in slots:
            _register(f"SOLO:{s}", "solo", (s,), target_slots=(s,), group_id=s)
        for s in slots:
            rem = tuple(x for x in CANONICAL_30_TILES if x != s)
            _register(f"LOO:{s}", "loo", rem, target_slots=(s,), group_id=s)

    elif study_type == "EDGE_2X2":
        edges = _resolve_edge_list(tile_study.get("edges", "ALL"))
        bg = str(tile_study.get("background", "ALL_NEUTRE")).strip().upper()
        if bg not in ("ALL_NEUTRE", "STANDARD_A", "ALL_ACTIVE"):
            raise ValueError(f"background EDGE_2X2 invalide : {bg!r} (ALL_NEUTRE ou STANDARD_A)")
        is_blank_bg = bg == "ALL_NEUTRE"
        if is_blank_bg:
            _register("ALL_NEUTRE", "baseline_neutre", (), group_id="BASELINE")
        else:
            _register("ALL_ACTIVE", "baseline_active", CANONICAL_30_TILES, group_id="BASELINE")
        for ek in edges:
            sa, sb = CANONICAL_15_EDGES[ek]
            if is_blank_bg:
                c00: tuple[str, ...] = ()
                c10: tuple[str, ...] = (sa,)
                c01: tuple[str, ...] = (sb,)
                c11: tuple[str, ...] = _sort_slots_canon((sa, sb))
            else:
                c00 = tuple(x for x in CANONICAL_30_TILES if x not in (sa, sb))
                c10 = tuple(x for x in CANONICAL_30_TILES if x != sb)
                c01 = tuple(x for x in CANONICAL_30_TILES if x != sa)
                c11 = CANONICAL_30_TILES
            edge_meta = {"edge": ek, "slot_a": sa, "slot_b": sb, "background": bg}
            _register(f"EDGE:{ek}:00", "edge_2x2", c00, target_slots=(sa, sb), group_id=ek, extra_meta={**edge_meta, "cell": "00"})
            _register(f"EDGE:{ek}:10", "edge_2x2", c10, target_slots=(sa, sb), group_id=ek, extra_meta={**edge_meta, "cell": "10"})
            _register(f"EDGE:{ek}:01", "edge_2x2", c01, target_slots=(sa, sb), group_id=ek, extra_meta={**edge_meta, "cell": "01"})
            _register(f"EDGE:{ek}:11", "edge_2x2", c11, target_slots=(sa, sb), group_id=ek, extra_meta={**edge_meta, "cell": "11"})

    elif study_type == "CUSTOM_VARIANTS":
        raw_variants = tile_study.get("variants")
        if not isinstance(raw_variants, list) or not raw_variants:
            raise ValueError("CUSTOM_VARIANTS exige une liste non vide `variants`.")
        for idx, v_raw in enumerate(raw_variants):
            if not isinstance(v_raw, dict):
                raise TypeError(f"Variante {idx} invalide : {v_raw!r}")
            vid = str(v_raw.get("id", f"CUSTOM_{idx}"))
            if "active_slots" in v_raw:
                act = resolve_slot_selection(v_raw["active_slots"])
            elif "neutral_slots" in v_raw:
                neut = set(resolve_slot_selection(v_raw["neutral_slots"]))
                act = tuple(s for s in CANONICAL_30_TILES if s not in neut)
            elif "edge" in v_raw:
                act = resolve_slot_selection(f"EDGE:{v_raw['edge']}")
            else:
                raise ValueError(f"Variante {vid} sans `active_slots`/`neutral_slots`/`edge`.")
            role = str(v_raw.get("study_role", "custom"))
            grp = str(v_raw.get("group_id", vid))
            _register(vid, role, act, target_slots=act, group_id=grp)
    else:
        raise ValueError(
            f"study_type inconnu : {study_type!r}. "
            "Valeurs supportées : SUBSET, SOLO_ISOLATED, LEAVE_ONE_OUT, "
            "SOLO_AND_ECOSYSTEM, EDGE_2X2, CUSTOM_VARIANTS."
        )

    return tuple(variants_by_active[k] for k in ordered_keys)
