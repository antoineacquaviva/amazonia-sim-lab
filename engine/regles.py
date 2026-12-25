"""Fonctions pures utilitaires de règles v1.0-rc1 S1 (trajectoires, horloge, légalité)."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

from engine.assises import PEUPLE_HUMAINS, PEUPLE_MAMMIFERES
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    GameConfig,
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


def sieges_veillant_d_office(config: GameConfig, tuiles: Iterable[Any]) -> frozenset[int]:
    """Joueurs comptés parmi ceux qui veillent dès qu'un vrai pion veille (information publique).

    Aujourd'hui : les Mammifères, tant que le nouveau Tapir est Actif. `tuiles` : états ou
    observations de tuiles (il suffit de `tile_id` et `status`).
    """
    if not config.tapir_clairiere or config.is_tile_neutralized("#07"):
        return frozenset()
    seat = config.seat_of(PEUPLE_MAMMIFERES)
    if seat is None or not any(t.tile_id == "#07" and t.status == STATUS_ACTIF for t in tuiles):
        return frozenset()
    return frozenset({seat})


def marge_acquise_de_l_eveil(config: GameConfig, tuiles: Iterable[Any]) -> int | None:
    """Clairière aux Racines : nombre de Gardiens et de Nids Enracinés, à comparer aux Percées.

    None quand la marge de l'Éveil se compte en pions Veilleurs (jeu de base, témoin « Clairière pure »).
    """
    if not config.clairiere or config.eveil_marge_veilleurs:
        return None
    return sum(
        1
        for t in tuiles
        if t.status == STATUS_EN_REPOUSSE
        and CATALOG_30_TILES[t.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
    )


def pouvoir_achevement_chantier_entame(
    config: GameConfig,
    tuiles: Iterable[Any],
    piste_defenseurs: Sequence[Sequence[int]] = (),
    tentatives_v2: Sequence[tuple[int, Any]] = (),
    hands: Sequence[int] = (),
    tambour_en_reserve: bool = False,
) -> tuple[int, int | None, str | int | None]:
    """État d'un pouvoir d'Engagement achevant un chantier déjà entamé (information publique).

    Retourne ``(etat, siege_exclu, cible_reve)`` :
    - ``etat == 0`` : inactif, neutralisé ou inatteignable ;
    - ``etat == 1`` : atteignable en Vague 2 avec les mains restantes ;
    - ``etat == 2`` : prêt (en tenant compte des poses déjà présentes et de ``tentatives_v2``).
    - ``siege_exclu`` : siège ne comptant pas pour entamer un chantier (``cheffe_chantier_allie``).
    - ``cible_reve`` : ``reve_col`` (``int``) sous ``oubli_chaine``, sinon ``tile_id`` (``str``).
    """
    if not config.cheffe_chantier_entame or config.is_tile_neutralized("#23"):
        return (0, None, None)
    t23 = next((t for t in tuiles if t.tile_id == "#23" and t.status == STATUS_ACTIF), None)
    if t23 is None:
        return (0, None, None)
    sh = config.seat_of(PEUPLE_HUMAINS)
    siege_exclu = sh if config.cheffe_chantier_allie else None
    if config.oubli_chaine:
        rc = int(t23.reve_col)
        if not (1 <= rc <= TRACK_LEN):
            return (0, siege_exclu, None)
        base_cnt = len(piste_defenseurs[rc - 1]) if len(piste_defenseurs) >= rc else 0
        tent_cnt = sum(
            1
            for _s, act in tentatives_v2
            if act and act[0] == "PISTE" and int(act[1]) == rc
        )
        if base_cnt + tent_cnt >= 1:
            return (2, siege_exclu, rc)
        if any(h >= 1 for h in hands):
            return (1, siege_exclu, rc)
        return (0, siege_exclu, rc)
    base_occ = len(t23.occupants) + (1 if t23.tambour else 0)
    tent_occ = 0
    tent_tamb = False
    for s_t, act in tentatives_v2:
        if act and act[0] == "TUILE" and str(act[1]) == "#23":
            tent_occ += 1
            if bool(act[2]) and config.peuples[s_t] == PEUPLE_HUMAINS:
                tent_tamb = True
    eff_occ = base_occ + tent_occ + (
        1 if (tent_tamb and not t23.tambour and base_occ + tent_occ == 1) else 0
    )
    if eff_occ >= 2:
        return (2, siege_exclu, "#23")
    avail = sum(1 for h in hands if h >= 1)
    can_tamb = (
        tambour_en_reserve
        and sh is not None
        and len(hands) > sh
        and hands[sh] >= 1
        and base_occ == 0
    )
    if base_occ + avail >= 2 or (base_occ == 0 and can_tamb):
        return (1, siege_exclu, "#23")
    return (0, siege_exclu, "#23")


def check_triomphe_outcome(state: GameState) -> str | None:
    """Vérifie les deux fins anticipées des Tours 1 à 6 : Veillée (ou Éveil de la Forêt) & Sommeil.

    Jeu v1.0-rc5 : en fin de 5.A, après l'Accalmie. Avec la Clairière : juste après l'Assaut.
    """
    if state.config.disable_triomphe or all(state.col_sombre):
        return None
    cfg = state.config
    nb_percees = sum(len(r.jetons_percee) for r in state.rayons)
    veilleurs_pawns = [
        s
        for tid, ts in state.tiles.items()
        if ts.status == STATUS_EN_REPOUSSE
        and CATALOG_30_TILES[tid].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
        for s in ts.occupants
    ]
    nb_veilleurs = len(veilleurs_pawns)
    nb_joueurs_veilleurs = len(set(veilleurs_pawns))
    if cfg.clairiere:
        # La Clairière aux Racines : le Bilan n'a lieu que si la Clairière est ouverte ; l'Éveil demande
        # la Veillée formée et plus de Gardiens et de Nids Enracinés (rangés compris) que de Percées.
        if not state.clairiere_ouverte():
            return None
        g_rep, _r_rep, n_rep = state.count_rooted_by_family()
        marge = nb_veilleurs if cfg.eveil_marge_veilleurs else g_rep + n_rep
        eveil = state.veillee_formee() and marge > nb_percees
    else:
        eveil = (nb_joueurs_veilleurs > cfg.n_players // 2) and (nb_veilleurs > nb_percees)

    nb_reves_devant_nuit = sum(
        1
        for tid, ts in state.tiles.items()
        if CATALOG_30_TILES[tid].famille == FAMILLE_REVE
        and (
            ts.status == STATUS_EN_REPOUSSE
            or (
                ts.status == STATUS_ACTIF
                and 1 <= ts.reve_col <= 6
                and not state.col_sombre[ts.reve_col - 1]
            )
        )
    )
    sommeil = (state.patron_ray is not None) and (nb_reves_devant_nuit > nb_percees)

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
    sym_g, sym_r, sym_n = cfg.repousse_symbols
    symboles = sym_g * g_rep + sym_r * r_rep + sym_n * n_rep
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
        symboles += 2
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
    fin = compute_final_scoring(state)
    return GameResult(
        outcome=outcome,
        tour_fin=state.tour,
        score_final=fin.score_final,
        arbres_debout=fin.arbres_debout,
        souches=fin.souches,
        palets_retires=fin.palets_retires,
        min_arbres_par_rayon=fin.min_arbres_par_rayon,
        symboles=fin.symboles,
        conversions_effectives=fin.conversions_effectives,
        symboles_excedentaires=fin.symboles_excedentaires,
        ratio_score=fin.ratio_score,
    )
