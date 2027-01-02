"""Ce que les joueurs simulés savent des Présages et des Cartes à l'essai (2 janvier 2027, `engine/essai.py`).

Trois savoirs, communs à toutes les familles de joueurs, et inactifs tant que ces règles sont éteintes :

- `geste_presage` : les deux poses nouvelles. Percher un jeton spécial sur la case où ira ma machine secrète, quand sa
  Parade est acquise, ou à un pion près en 1re vague. Poser le Tambour au pied de ma machine, quand un Rêve servi va
  l'Oublier, ou quand un Nid à Oublis a de quoi le faire.
- `classer_parcelles` : ranger les parcelles où une Carte peut déployer des forces, celles qui changent une Percée en
  Parade d'abord.
- `gain_des_jauges` : ce que vaut, en Arbres, l'avance prise sur les jauges ouvertes.

Loyauté : tout se lit dans l'observation du siège (ou dans un état simulé construit à partir d'elle).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from engine.catalog import CATALOG_30_TILES, FAMILLE_NID, FAMILLE_REVE
from engine.essai import PRESAGE_BERCEUSE, PRESAGE_PERCHOIR, presage_joue, remodelee
from engine.fin_alternative import fin_eveil_ouverte, fin_sommeil_ouverte, taille_zone
from engine.rng import MACHINE_ABATTEUSE, MACHINE_TYPES
from engine.state import STATUS_ACTIF

Action = tuple[Any, ...]
Combat = Callable[[int, str, int], tuple[int, int] | None]
Defense = Callable[[int, int], int]

# Le Nid à Oublis du lien entre Insectes et Humains, désigné par son lien
_NID_DES_HUMAINS: str | None = next(
    (
        tid
        for tid, td in CATALOG_30_TILES.items()
        if td.famille == FAMILLE_NID and td.gouverneur == "INSECTES" and td.voisin == "HUMAINS"
    ),
    None,
)


def essai_en_jeu(vue: Any) -> bool:
    return vue.fins is not None and vue.fins.essai is not None


def _tuiles(vue: Any) -> list[tuple[str, Any]]:
    return list(vue.tiles.items()) if isinstance(vue.tiles, dict) else [(t.tile_id, t) for t in vue.tiles]


def _machine(vue: Any, secteur: int, mtype: str) -> Any:
    ray = vue.rayons[secteur]
    return ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer


def _pion(vue: Any, col: int) -> bool:
    return 1 <= col <= len(vue.fins.pions_oubli) and vue.fins.pions_oubli[col - 1] > 0


def geste_presage(
    vue: Any,
    siege: int,
    ma_machine: tuple[int, str, int] | None,
    legal: tuple[Action, ...],
    *,
    vague: int,
    combat: Combat,
    defense: Defense,
) -> Action | None:
    """La pose nouvelle qui rapporte à coup sûr, ou presque. `ma_machine` : secteur, type, case de mon jeton secret."""
    if ma_machine is None or not essai_en_jeu(vue):
        return None
    ms, mt, col = ma_machine
    cfg = vue.config
    essai = vue.fins.essai
    if presage_joue(cfg, essai, PRESAGE_PERCHOIR):
        perches = sorted(a for a in legal if a[0] == "PERCHER" and a[1] == col)
        c = combat(ms, mt, col) if perches else None
        if c is not None:
            manque = c[1] - defense(ms, c[0])
            if manque <= 0 or (vague == 1 and manque == 1 and vue.hands[siege] >= 1):
                return perches[0]
    if presage_joue(cfg, essai, PRESAGE_BERCEUSE) and _pion(vue, col):
        pos = _machine(vue, ms, mt).pos
        a: Action = ("BERCER", ms, pos)
        if a in legal:
            for tid, t in _tuiles(vue):
                if t.status != STATUS_ACTIF:
                    continue
                if CATALOG_30_TILES[tid].famille == FAMILLE_REVE and t.reve_col == col and len(t.occupants) >= 2:
                    return a
                if tid == _NID_DES_HUMAINS and t.nid_pos is not None and ms in cfg.tile_lien_seats(tid):
                    prix = 2 if remodelee(cfg, tid) else 1
                    if vue.rayons[t.nid_pos[0]].parcelles[t.nid_pos[1] - 1].insectes >= prix:
                        return a
    return None


def valeur_parcelle(vue: Any, secteur: int, rang: int, apport: int, combat: Combat, defense: Defense, degat: Any) -> int:
    """Ce que rapporte `apport` en Défense sur cette parcelle, d'après les jetons déjà posés sur la Piste."""
    total = 0
    tenu = defense(secteur, rang)
    for mt in MACHINE_TYPES:
        mach = _machine(vue, secteur, mt)
        if mach.track_col <= 0:
            continue
        c = combat(secteur, mt, mach.track_col)
        if c is None or c[0] != rang:
            continue
        manque = c[1] - tenu
        if 0 < manque <= apport:
            total += 100 + 10 * int(degat(secteur, mt, rang))
        elif manque > apport:
            total += 1
    return total


_VERS_UNE_PARCELLE: frozenset[str] = frozenset({"PARCELLE", "DEPLOYER_GROUPE", "BONDIR", "PIQUER"})


def classer_parcelles(
    vue: Any, options: tuple[Action, ...], porteurs: int, combat: Combat, defense: Defense, degat: Any
) -> list[Action]:
    """Options qui posent des forces sur une parcelle, de la plus utile à la moins utile (les inutiles sont omises)."""
    notes: list[tuple[int, int, Action]] = []
    for i, o in enumerate(options):
        if o[0] in _VERS_UNE_PARCELLE:
            r, rg = int(o[1]), int(o[2])
        elif o[0] == "PARCELLE_COULEUR":
            r, rg = int(o[2]), int(o[3])
        else:
            continue
        apport = 2 if o[0] == "BONDIR" else 1 if o[0] == "PARCELLE_COULEUR" else max(1, porteurs)
        note = valeur_parcelle(vue, r, rg, apport, combat, defense, degat)
        if note >= 100:
            notes.append((-note, i, o))
    notes.sort(key=lambda x: (x[0], x[1]))
    return [o for _n, _i, o in notes]


def gain_des_jauges(vue: Any, tours_restants: int, secteurs: int) -> float:
    """Arbres que promet l'avance prise sur les jauges : la plus avancée, et un quart de l'autre."""
    if not essai_en_jeu(vue) or not vue.config.mini_plateau:
        return 0.0
    cfg = vue.config
    fins = vue.fins
    promesse = 0.55 * float(max(0, tours_restants)) * float(max(1, secteurs))
    parts = []
    if fin_eveil_ouverte(cfg, fins):
        parts.append(float(fins.zone_eveil) / float(taille_zone(cfg, "zone_eveil")))
    if fin_sommeil_ouverte(cfg, fins):
        parts.append(float(fins.zone_sommeil) / float(taille_zone(cfg, "zone_sommeil")))
    if not parts:
        return 0.0
    parts.sort(reverse=True)
    val = promesse * min(1.0, parts[0]) ** 1.5
    return val + (0.25 * promesse * min(1.0, parts[1]) ** 1.5 if len(parts) > 1 else 0.0)
