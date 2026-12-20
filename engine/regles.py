"""Fonctions pures utilitaires de règles v1.0-rc1 S1 (trajectoires, horloge, légalité)."""

from __future__ import annotations

from engine.assises import PEUPLES_ANIMAUX, PEUPLES_ONIRIQUES
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_REVE
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameResult,
    GameState,
    RayonState,
)


def next_wooded_toward_border(ray: RayonState, from_rang: int) -> int | None:
    for rang in range(from_rang - 1, 0, -1):
        if ray.parcelles[rang - 1].est_boisee_non_couverte:
            return rang
    return None


def next_wooded_toward_heart(ray: RayonState, from_rang: int) -> int | None:
    for rang in range(from_rang + 1, 6):
        if ray.parcelles[rang - 1].est_boisee_non_couverte:
            return rang
    return None


def compute_advance_dest(ray: RayonState, from_rang: int, steps: int) -> int:
    dr = ray.dernier_rempart()
    if dr is None:
        return 0
    cur = from_rang
    for _ in range(max(0, steps)):
        nxt = next_wooded_toward_heart(ray, cur)
        if nxt is None or nxt > dr:
            break
        cur = nxt
    return min(cur, dr)


def compute_recul_dest(ray: RayonState, from_rang: int) -> int:
    nxt = next_wooded_toward_border(ray, from_rang)
    return from_rang if nxt is None else nxt


def check_triomphe_outcome(state: GameState) -> str | None:
    """Vérifie la condition unique de victoire anticipée en fin de 5.A (Tours 1 à 7)."""
    cfg = state.config
    g_rep, r_rep, _n_rep = state.count_rooted_by_family()
    g_tot = sum(
        1 for tid in cfg.active_tiles if CATALOG_30_TILES[tid].famille == FAMILLE_GARDIEN
    )
    r_tot = sum(
        1 for tid in cfg.active_tiles if CATALOG_30_TILES[tid].famille == FAMILLE_REVE
    )
    has_animal = any(p in PEUPLES_ANIMAUX for p in cfg.peuples)
    has_onirique = any(p in PEUPLES_ONIRIQUES for p in cfg.peuples)
    if cfg.triomphe_family_rays_only:
        animal_ok = all(
            r.total_arbres() >= 1 and len(r.jetons_percee) == 0
            for r in state.rayons
            if r.peuple in PEUPLES_ANIMAUX
        )
        onirique_ok = all(
            r.total_arbres() >= 1 and len(r.jetons_percee) == 0
            for r in state.rayons
            if r.peuple in PEUPLES_ONIRIQUES
        )
        eveil = has_animal and animal_ok and (g_rep == g_tot)
        sommeil = has_onirique and onirique_ok and (r_rep == r_tot)
    else:
        if any(r.total_arbres() < 1 for r in state.rayons):
            return None
        if any(len(r.jetons_percee) > 0 for r in state.rayons):
            return None
        eveil = has_animal and (g_rep == g_tot)
        sommeil = has_onirique and (r_rep == r_tot)
    if eveil and sommeil:
        return OUTCOME_TRIOMPHE_DOUBLE
    if eveil:
        return OUTCOME_TRIOMPHE_EVEIL
    if sommeil:
        return OUTCOME_TRIOMPHE_SOMMEIL
    return None


def compute_final_scoring(state: GameState) -> GameResult:
    """Calcule le Décompte final v1.0-rc1 sans Ménage préalable (fin du Tour 7 sans Triomphe)."""
    cfg = state.config
    g_rep, r_rep, n_rep = state.count_rooted_by_family()
    symboles = g_rep + 2 * n_rep
    ts25 = state.tiles.get("#25")
    if (
        ts25 is not None
        and not cfg.is_tile_neutralized("#25")
        and ts25.status in (STATUS_ACTIF, STATUS_EN_REPOUSSE)
    ):
        symboles += state.total_insectes_en_foret()
    ts29 = state.tiles.get("#29")
    if (
        ts29 is not None
        and not cfg.is_tile_neutralized("#29")
        and ts29.status in (STATUS_ACTIF, STATUS_EN_REPOUSSE)
    ):
        symboles += r_rep
    arbres_avant = state.total_arbres()
    souches = state.total_souches()
    retraits = cfg.total_initial_palets - arbres_avant - souches
    conversions = min(souches, symboles)
    excedent = max(0, symboles - souches)
    score = arbres_avant + conversions
    min_a = min(r.total_arbres() for r in state.rayons)
    return GameResult(
        outcome=OUTCOME_DECOMPTE_FINAL,
        tour_fin=state.tour,
        score_final=score,
        arbres_debout=arbres_avant,
        souches=souches,
        palets_retires=retraits,
        min_arbres_par_rayon=min_a,
        symboles=symboles,
        conversions_effectives=conversions,
        symboles_excedentaires=excedent,
        ratio_score=score / float(cfg.total_initial_palets),
    )


def build_triomphe_result(state: GameState, outcome: str) -> GameResult:
    cfg = state.config
    arbres = state.total_arbres()
    souches = state.total_souches()
    retraits = cfg.total_initial_palets - arbres - souches
    min_a = min(r.total_arbres() for r in state.rayons)
    return GameResult(
        outcome=outcome,
        tour_fin=state.tour,
        score_final=arbres,
        arbres_debout=arbres,
        souches=souches,
        palets_retires=retraits,
        min_arbres_par_rayon=min_a,
        symboles=0,
        conversions_effectives=0,
        symboles_excedentaires=0,
        ratio_score=arbres / float(cfg.total_initial_palets),
    )
