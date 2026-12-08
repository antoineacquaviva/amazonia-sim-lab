"""Catalogue modulaire stateless V8.0 (30 emplacements neutres V8-C6-Blanc sous les 4 Fenêtres V8).

Les 30 emplacements (`G1:A..G15:A`, `R1:A..R10:A`, `M1:A..M5:A`) sont enregistrés de façon
idempotente sur l'unique fenêtre autorisée de leur famille (`Icône`, `Rêve`, `Éclosion`).
En phase Cœur V8 à blanc (`V8-C6-Blanc`), leur exécution n'ajoute aucun effet textuel Recto au Cœur.
Les catalogues historiques restent sanctuarisés dans `archive/effects_v7_0/`, `archive/effects_v6_5/`,
`archive/effects_v6_4/`, `archive/effects_v6_2/`, `archive/effects_v5_5/` et `archive/legacy_tiles_v5_3/`.
"""

from __future__ import annotations

import importlib

from engine.effects.registry import list_registered_tiles

__all__ = (
    "LOADED_LOT_MODULES",
    "load_all_effects",
)

LOADED_LOT_MODULES: tuple[str, ...] = (
    "engine.effects.gardiens_v8_0",
    "engine.effects.reves_v8_0",
    "engine.effects.nids_v8_0",
)


def load_all_effects() -> tuple[tuple[str, str], ...]:
    """Charge de façon idempotente les 30 emplacements V8.0."""
    for mod_name in LOADED_LOT_MODULES:
        mod = importlib.import_module(mod_name)
        importlib.reload(mod)
    return list_registered_tiles()


load_all_effects()
