"""Fonctions pures utilitaires de règles v1.0-rc1 S1 (trajectoires, horloge, légalité)."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from engine.assises import PEUPLE_MAMMIFERES, PEUPLES_ONIRIQUES
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
    TileDef,
)
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_DOUBLE,
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    PARADE_COUCHE_MODES,
    PROFILS_PISTE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    GameConfig,
    GameResult,
    GameState,
    RayonState,
)

MODE_ECLOSION: str = "ECLOSION"
MODE_PASSIF: str = "PASSIF"

__all__ = (
    "MODE_ECLOSION",
    "MODE_PASSIF",
    "PARADE_COUCHE_MODES",
    "PROFILS_PISTE",
    "build_triomphe_result",
    "check_triomphe_outcome",
    "compute_advance_dest",
    "compute_final_scoring",
    "compute_recul_dest",
    "effective_tile_mode",
    "marge_acquise_de_l_eveil",
    "max_col_oubli_reve",
    "next_wooded_toward_border",
    "next_wooded_toward_heart",
    "sieges_veillant_d_office",
    "tile_auto_roots_clairiere_on_eclosion",
    "tile_cancels_sur_place_seuil",
    "tile_cancels_sur_place_with_insect",
    "tile_caps_avance_to_one",
    "tile_coeur_defense_bonus",
    "tile_def_insect_defense_bonus",
    "tile_etouffes_oiseaux_discarded_die",
    "tile_glides_per_defender",
    "tile_keeps_one_defender_on_parade",
    "tile_keeps_one_insect_on_parade",
    "tile_protects_souches_on_percee",
    "tile_recoils_after_combat",
    "tile_recoils_on_parade_only",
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


def max_col_oubli_reve(config: GameConfig) -> int:
    """Plus haute case (1..6) où un Rêve Actif peut déclencher l'Oubli."""
    if not config.oubli_case_entiere:
        return TRACK_LEN
    if config.oubli_zone_fixe is not None:
        return config.oubli_zone_fixe
    if config.oubli_zone_modulee:
        nb_oniriques = sum(1 for p in config.peuples if p in PEUPLES_ONIRIQUES)
        return 5 if nb_oniriques <= 1 else 4
    return 5


def effective_tile_mode(cfg: GameConfig, td: TileDef) -> str:
    """Mode effectif d'une tuile selon GameConfig (permutation #16 <-> #19 et D1 #16)."""
    if cfg.permutation_16_19:
        if td.tile_id == "#16":
            return MODE_PASSIF
        if td.tile_id == "#19":
            return MODE_ECLOSION
    elif cfg.termitiere_clairiere and td.tile_id == "#16":
        return MODE_ECLOSION
    return td.mode


def tile_auto_roots_clairiere_on_eclosion(cfg: GameConfig, tid: str) -> bool:
    """Indique si ce Nid s'enracine automatiquement à l'Éclosion dès 2 Insectes sur sa parcelle."""
    if cfg.is_tile_neutralized(tid):
        return False
    if cfg.permutation_16_19:
        return tid == "#19"
    return cfg.termitiere_clairiere and tid == "#16"


def tile_glides_per_defender(cfg: GameConfig, tid: str) -> int:
    """Nombre de Glissements sur le Rêve choisi par Défenseur engagé sur cette tuile (#12 L'Ibijau)."""
    if tid != "#12" or cfg.is_tile_neutralized(tid):
        return 0
    return 2 if cfg.ibijau_double_glisse else 1


def tile_coeur_defense_bonus(cfg: GameConfig, tid: str) -> int:
    """Bonus passif de défense (+1) sur tout Cœur défendu de la frontière (#03 sous atele_coeur)."""
    if tid == "#03" and cfg.atele_coeur and not cfg.is_tile_neutralized(tid):
        return 1
    return 0


def tile_def_insect_defense_bonus(cfg: GameConfig, tid: str) -> int:
    """Bonus passif de défense (+1) pour Défenseur + Insecte sur la frontière (#16 sous permutation_16_19)."""
    if tid == "#16" and cfg.permutation_16_19 and not cfg.is_tile_neutralized(tid):
        return 1
    return 0


def tile_cancels_sur_place_seuil(cfg: GameConfig, tid: str) -> bool:
    """Annule la hausse de Seuil de Sur place sur la frontière sans condition d'Insecte (#18 sous guepier_sur_place)."""
    return tid == "#18" and cfg.guepier_sur_place and not cfg.is_tile_neutralized(tid)


def tile_caps_avance_to_one(cfg: GameConfig, tid: str) -> bool:
    """Plafonne l'avance d'une machine à 1 parcelle boisée sur la frontière (#05 sous toucan_frein)."""
    return tid == "#05" and cfg.toucan_frein and not cfg.is_tile_neutralized(tid)


def tile_recoils_after_combat(cfg: GameConfig, tid: str) -> bool:
    """Fait Reculer la machine après tout Combat sur la frontière (#01 sous caiman_recul)."""
    return tid == "#01" and cfg.caiman_recul and not cfg.is_tile_neutralized(tid)


def tile_recoils_on_parade_only(cfg: GameConfig, tid: str) -> bool:
    """Ancien pouvoir réflexe de #01 (Recul sur Parade uniquement), éteint sous caiman_recul."""
    return tid == "#01" and not cfg.caiman_recul and not cfg.is_tile_neutralized(tid)


def tile_keeps_one_defender_on_parade(cfg: GameConfig, tid: str) -> bool:
    """Ancien pouvoir réflexe de #03 (garde 1 Défenseur après Parade), éteint sous atele_coeur."""
    return tid == "#03" and not cfg.atele_coeur and not cfg.is_tile_neutralized(tid)


def tile_etouffes_oiseaux_discarded_die(cfg: GameConfig, tid: str) -> bool:
    """Ancien pouvoir réflexe de #05 (Étouffe sur le dé écarté des Oiseaux), éteint sous toucan_frein."""
    return tid == "#05" and not cfg.toucan_frein and not cfg.is_tile_neutralized(tid)


def tile_keeps_one_insect_on_parade(cfg: GameConfig, tid: str) -> bool:
    """Ancien pouvoir RC5 de #16 (conserve 1 Insecte après Parade), éteint sous termitiere_clairiere ou permutation_16_19."""
    return (
        tid == "#16"
        and not cfg.termitiere_clairiere
        and not cfg.permutation_16_19
        and not cfg.is_tile_neutralized(tid)
    )


def tile_cancels_sur_place_with_insect(cfg: GameConfig, tid: str) -> bool:
    """Ancien pouvoir de #18 (annule Sur place sur toute parcelle portant >= 1 Insecte), éteint sous guepier_sur_place."""
    return (
        tid == "#18"
        and not cfg.guepier_sur_place
        and not cfg.is_tile_neutralized(tid)
    )


def tile_protects_souches_on_percee(cfg: GameConfig, tid: str) -> bool:
    """Ancien pouvoir passif de #19 (protège les Souches sur Percée ordinaire avec >= 1 Insecte), éteint sous permutation_16_19."""
    return (
        tid == "#19"
        and not cfg.permutation_16_19
        and not cfg.is_tile_neutralized(tid)
    )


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
