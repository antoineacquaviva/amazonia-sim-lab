"""Modes d'objectif et fonction de valeur additive en arbres (100 % agnostique des tuiles)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Any

from bots.veille import lire_la_veillee
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.regles import check_triomphe_outcome, compute_final_scoring
from engine.rng import MACHINE_ABATTEUSE
from engine.state import (
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameResult,
    GameState,
    ParcelState,
)


class ObjectiveMode(str, Enum):
    """Mode d'objectif stratégique partagé par les deux familles d'agents."""

    EQUILIBRE = "EQUILIBRE"
    SEUIL = "SEUIL"
    CONSERVATION_PURE = "CONSERVATION_PURE"
    TRIOMPHE_PRIORITAIRE = "TRIOMPHE_PRIORITAIRE"


@dataclass(frozen=True, slots=True)
class ValueWeights:
    """Poids additifs exprimés en équivalent-arbres (zéro identifiant de tuile)."""

    machine_dist_weight: float = 0.25
    machine_on_dr_penalty: float = 1.6
    last_tree_ray_bonus: float = 0.8
    zero_tree_ray_penalty: float = 7.5
    single_tree_ray_penalty: float = 1.2
    anneau_on_active_machine: float = 1.35
    piege_ahead_machine: float = 1.1
    piege_behind_machine: float = 0.35
    captif_out_of_bag: float = 1.4
    insecte_en_foret: float = 0.45
    infiltre_in_bag: float = 0.55
    mini_tuile_in_bag: float = 1.0
    covered_palet_bonus: float = 0.3
    reve_progress: float = 0.35
    active_gardien_bonus: float = 1.25
    active_nid_bonus: float = 1.45
    active_reve_bonus: float = 0.5
    rooted_gardien_bonus: float = 0.35
    rooted_reve_bonus: float = 0.35
    rooted_nid_bonus: float = 0.35
    percee_trace_penalty: float = 0.25
    triomphe_progress_family: float = 2.2
    triomphe_bonus_base: float = 18.0
    seuil_hit_bonus: float = 20.0
    excess_symbol_bonus: float = 0.05
    vigil_extra_pawn_bonus: float = 1.15
    active_backed_souche_weight: float = 0.65
    early_souche_buffer_weight: float = 0.45
    residual_souche_weight: float = 0.12
    sanctuary_ready_bonus: float = 0.55
    reve_ahead_of_night_bonus: float = 0.45


DEFAULT_WEIGHTS: ValueWeights = ValueWeights()


def _wooded_distance_to_dr(ray_parcelles: list[ParcelState], pos: int, dr: int) -> int:
    if pos >= dr:
        return 0
    dist = 0
    for r in range(pos + 1, dr + 1):
        p = ray_parcelles[r - 1]
        if (p.arbres_debout + p.souches) >= 1 and not p.matamata_couvre:
            dist += 1
    return dist


_MAX_TOURS = 7


def facteur_infiltration_machines_debout(
    cfg: GameConfig, rayons: Sequence[Any]
) -> float:
    """Proportion des machines actives encore debout (1.0 si aucune machine couchée ou option inactive)."""
    if cfg.parade_couche == "aucun":
        return 1.0
    n_actives = 0
    n_couchees = 0
    for r in rayons:
        if r.est_rase:
            continue
        for m in (r.abatteuse, r.bulldozer):
            if m.retiree:
                continue
            n_actives += 1
            if m.couchee:
                n_couchees += 1
    if n_actives <= 0 or n_couchees <= 0:
        return 1.0
    return float(n_actives - n_couchees) / float(n_actives)


def prime_couche_machine(
    cfg: GameConfig,
    tour: int,
    rayons: Sequence[Any],
    r_seat: int,
    mtype: str,
    *,
    deja_couchee_ok: bool = False,
) -> float:
    """Valeur en équivalent-arbres d'une machine couchée (0.0 au Tour 7 ou option inactive)."""
    if cfg.parade_couche == "aucun" or tour >= _MAX_TOURS:
        return 0.0
    ray = rayons[r_seat]
    if ray.est_rase:
        return 0.0
    mach = ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer
    if mach.retiree:
        return 0.0
    if not deja_couchee_ok and mach.couchee:
        return 0.0
    tours_restants = _MAX_TOURS - tour
    n_mach_sac = sum(
        1
        for r in rayons
        if not r.est_rase
        for m in (r.abatteuse, r.bulldozer)
        if not m.retiree and not m.captive_anaconda and not m.jeton_boite
    )
    b_est = max(cfg.n_players, n_mach_sac + 2)
    p_1 = min(0.92, float(cfg.n_players) / float(b_est))
    p_repiocher = 1.0 - (1.0 - p_1) ** tours_restants

    pos_cible = max(1, int(mach.pos))
    for r_idx in range(pos_cible, 6):
        if ray.parcelles[r_idx - 1].est_boisee_non_couverte:
            pos_cible = r_idx
            break
    p_cible = ray.parcelles[pos_cible - 1]
    if pos_cible == 5:
        perte_esp = 1.35 + 0.45 * float(max(1, p_cible.arbres_debout + p_cible.souches))
    else:
        raw_loss = (
            1.0
            if mtype == MACHINE_ABATTEUSE
            else float(min(2, max(1, p_cible.arbres_debout)))
        )
        perte_esp = 0.95 + 0.35 * raw_loss + 0.12 * float(pos_cible)
    ta_ray = sum(px.arbres_debout for px in ray.parcelles)
    if ta_ray <= 2:
        perte_esp += 0.45
    if mach.anneaux > 0:
        perte_esp *= 0.55
    return p_repiocher * perte_esp


def evaluate_state(
    state: GameState,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    weights: ValueWeights = DEFAULT_WEIGHTS,
    target_ratio: float = 0.65,
    *,
    compter_la_fin: bool = True,
) -> float:
    """Évalue un état moteur en équivalent-arbres sans aucune règle spécifique de tuile.

    `compter_la_fin=False` (règle de la Clairière seulement) : juge la position comme si la partie
    continuait, même si le Bilan de ce tour vient de prononcer une fin anticipée. C'est ce que font
    déjà, dans le jeu de base, les simulations qui vont jusqu'au bout de l'Accalmie.
    """
    cfg = state.config
    final_res = compute_final_scoring(state)
    total_p = float(cfg.total_initial_palets)
    post_combat = state.etape in ("5A_ACCALMIE", "5B_MENAGE") or (
        state.result is not None
    )

    triomphe_now: str | None = None
    arret: GameResult | None = None
    if not cfg.disable_triomphe and post_combat:
        if cfg.clairiere:
            # Clairière aux Racines : le Bilan a lieu dans l'Assaut. Une fin qu'il vient de
            # prononcer dans la simulation y a laissé son décompte, Dernier Enracinement compris.
            # Elle se compte dans les mêmes cas que dans le jeu de base, ni plus ni moins :
            # - pas une fin antérieure, déjà acquise quand le bot réfléchit ;
            # - pas une simulation qui a dépassé la fin de l'Accalmie (dans le jeu de base, le
            #   Bilan y est passé et la position se juge alors comme une position ordinaire).
            snap = state.triomphe_snapshot
            cur = state.concertation_cursor
            accalmie_passee = state.etape == "5B_MENAGE" or (
                cur is not None and cur.phase in ("5A_DONE", "5B_BUILD_GOV")
            )
            if (
                compter_la_fin
                and snap is not None
                and snap.tour_fin == state.tour
                and state.fin_prononcee_ici()
                and not accalmie_passee
            ):
                arret, triomphe_now = snap, snap.outcome
        elif state.triomphe_snapshot is None:
            triomphe_now = check_triomphe_outcome(state)
    score_d_arret = float(final_res.score_final if arret is None else arret.score_final)

    # Fin de Tour 7 après combat : valeur exacte de fin de partie (ressources futures = 0)
    if state.tour >= 7 and post_combat:
        if triomphe_now is not None and objective != ObjectiveMode.CONSERVATION_PURE:
            base_trees = score_d_arret
            if objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE:
                return base_trees + weights.triomphe_bonus_base * 3.0
            if objective == ObjectiveMode.SEUIL:
                hit = (base_trees / total_p) >= target_ratio
                return base_trees + (
                    weights.seuil_hit_bonus
                    if hit
                    else weights.triomphe_bonus_base * 0.25
                )
            return base_trees + weights.triomphe_bonus_base * 0.35

        score = float(final_res.score_final)
        if objective == ObjectiveMode.SEUIL and final_res.ratio_score >= target_ratio:
            score += weights.seuil_hit_bonus
        return score

    rem_f = max(0.0, (7.0 - float(state.tour)) / 6.0)
    combat_f = 0.0 if (state.tour >= 7 and post_combat) else (0.35 + 0.65 * rem_f)
    assauts_restants = max(0, (7 - state.tour) if post_combat else (8 - state.tour))
    reve_cols_occ = {
        ts.reve_col
        for ts in state.tiles.values()
        if ts.status == STATUS_ACTIF and ts.reve_col > 0
    }

    if triomphe_now is not None and objective != ObjectiveMode.CONSERVATION_PURE:
        base_trees = score_d_arret
        if objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE:
            return base_trees + weights.triomphe_bonus_base * 3.0 + 8.0 * rem_f
        if objective == ObjectiveMode.SEUIL:
            hit = (base_trees / total_p) >= target_ratio
            return (
                base_trees
                + (weights.seuil_hit_bonus if hit else 0.0)
                + weights.triomphe_bonus_base * (0.4 + 0.6 * rem_f)
            )
        return base_trees + weights.triomphe_bonus_base * (0.35 + 0.65 * rem_f)

    val = float(final_res.score_final)
    if rem_f > 0.0:
        rem_souches = max(0, final_res.souches - final_res.conversions_effectives)
        if rem_souches > 0:
            sym_g, sym_r, sym_n = cfg.repousse_symbols
            active_syms = 0
            for tid in cfg.active_tiles:
                ts_a = state.tiles[tid]
                if ts_a.status != STATUS_ACTIF:
                    continue
                fam_a = CATALOG_30_TILES[tid].famille
                if fam_a == FAMILLE_NID:
                    active_syms += sym_n
                elif fam_a == FAMILLE_REVE and ts_a.reve_col > 0:
                    dist_s = (
                        sum(1 for c in range(1, ts_a.reve_col) if c not in reve_cols_occ)
                        + 1
                    )
                    if dist_s <= 2 * assauts_restants:
                        active_syms += sym_r
                else:
                    active_syms += sym_g
            backed = min(rem_souches, active_syms)
            early_cap = round(float(cfg.n_players) * rem_f)
            early_unbacked = min(rem_souches - backed, early_cap)
            residual = max(0, rem_souches - backed - early_unbacked)
            val += (
                weights.active_backed_souche_weight
                * float(backed)
                * (0.4 + 0.6 * rem_f)
                + weights.early_souche_buffer_weight * float(early_unbacked) * rem_f
                + weights.residual_souche_weight * float(residual) * combat_f
            )
    if final_res.symboles_excedentaires > 0 and rem_f > 0.0:
        val += weights.excess_symbol_bonus * float(final_res.symboles_excedentaires) * rem_f

    # Sécurité des rayons, machines, pièges, insectes et parcelles couvertes
    # Somme dans l'ordre universel des Peuples (invariance IEEE 754 rotation/miroir)
    total_percees = 0
    for rs in cfg.universal_seats:
        r = state.rayons[rs]
        ta = r.total_arbres()
        if ta == 0:
            val -= weights.zero_tree_ray_penalty
        elif ta == 1:
            val -= weights.single_tree_ray_penalty
        else:
            val += weights.last_tree_ray_bonus
        total_percees += len(r.jetons_percee)

        dr = r.dernier_rempart()
        active_mach_positions: list[int] = []
        for m in (r.abatteuse, r.bulldozer):
            if m.retiree:
                continue
            if cfg.parade_couche != "aucun" and state.tour < _MAX_TOURS and m.couchee:
                val += prime_couche_machine(
                    cfg,
                    state.tour,
                    state.rayons,
                    rs,
                    m.mtype,
                    deja_couchee_ok=True,
                )
            active_mach_positions.append(m.pos)
            if m.anneaux > 0:
                val += weights.anneau_on_active_machine * float(m.anneaux) * combat_f
            if dr is not None:
                p_here = r.parcelles[m.pos - 1]
                if (m.pos == 5 and p_here.est_boisee_non_couverte) or (
                    ta > 0 and ta <= p_here.arbres_debout
                ):
                    val -= weights.machine_on_dr_penalty * combat_f
                else:
                    dist = _wooded_distance_to_dr(r.parcelles, m.pos, dr)
                    val += weights.machine_dist_weight * float(dist) * combat_f

        for p in r.parcelles:
            if p.matamata_couvre:
                val += (
                    weights.covered_palet_bonus
                    * float(p.arbres_debout + p.souches)
                    * rem_f
                )
            if p.insectes > 0:
                val += weights.insecte_en_foret * float(p.insectes) * combat_f
            if p.piege:
                ahead = any(mp < p.rang for mp in active_mach_positions)
                val += (
                    weights.piege_ahead_machine
                    if ahead
                    else weights.piege_behind_machine
                ) * combat_f

    # Ressources futures (infiltrés dans le sac)
    if rem_f > 0.0:
        n_inf = sum(1 for x in state.infiltre_in_bag if x)
        if n_inf > 0:
            if cfg.parade_couche != "aucun":
                st_ratio = facteur_infiltration_machines_debout(cfg, state.rayons)
                if st_ratio < 1.0:
                    val += (
                        weights.infiltre_in_bag * st_ratio - 0.30 * (1.0 - st_ratio)
                    ) * float(n_inf) * rem_f
                else:
                    val += weights.infiltre_in_bag * float(n_inf) * rem_f
            else:
                val += weights.infiltre_in_bag * float(n_inf) * rem_f

    # Tuiles (0 code par carte : uniquement famille, statut, in_bag, is_neutralized, reve_col, repousse_epuisee)
    sanctuaires_dispo = 0
    veilleurs_seats: list[int] = []
    reves_devant_nuit = 0
    clock_open = (not cfg.disable_triomphe) and (state.tour <= 6) and (not all(state.col_sombre))
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        td = CATALOG_30_TILES[tid]
        fam = td.famille

        if ts.anaconda_captive_piece is not None:
            val += weights.captif_out_of_bag * rem_f
        if ts.in_bag:
            val += weights.mini_tuile_in_bag * rem_f

        is_neut = cfg.is_tile_neutralized(tid)
        if ts.status == STATUS_ACTIF:
            if (ts.vigil_pawn or ts.lent_mini_in_hand) and rem_f > 0.0:
                val += weights.vigil_extra_pawn_bonus * (0.45 + 0.55 * rem_f)
            if fam == FAMILLE_REVE and ts.reve_col > 0:
                rc = ts.reve_col
                dist_s = sum(1 for c in range(1, rc) if c not in reve_cols_occ) + 1
                if dist_s <= 2 * assauts_restants:
                    val += weights.reve_progress * float(7 - rc) * combat_f
                if clock_open and 1 <= rc <= 6 and not state.col_sombre[rc - 1]:
                    reves_devant_nuit += 1
                    val += weights.reve_ahead_of_night_bonus * (
                        1.0 if state.patron_ray is not None else 0.35
                    )
                if not is_neut:
                    val += weights.active_reve_bonus * rem_f
            elif fam == FAMILLE_GARDIEN:
                if not is_neut and not ts.in_bag:
                    val += weights.active_gardien_bonus * rem_f
            elif fam == FAMILLE_NID:
                # Même neutralisé, un Nid conserve sa ponte automatique de base
                val += (
                    weights.active_nid_bonus * (0.45 if is_neut else 1.0) * rem_f
                )
        elif ts.status == STATUS_EN_REPOUSSE:
            if fam == FAMILLE_GARDIEN:
                val += weights.rooted_gardien_bonus
                if not ts.repousse_epuisee:
                    sanctuaires_dispo += 1
                    veilleurs_seats.extend(ts.occupants)
            elif fam == FAMILLE_REVE:
                val += weights.rooted_reve_bonus
                reves_devant_nuit += 1
            elif fam == FAMILLE_NID:
                val += weights.rooted_nid_bonus
                if not ts.repousse_epuisee:
                    sanctuaires_dispo += 1
                    veilleurs_seats.extend(ts.occupants)

    # Proximité des deux fins anticipées (La Veillée des Racines & Le Sommeil du Patron)
    tri_mult = (
        0.0
        if cfg.disable_triomphe
        else {
            ObjectiveMode.CONSERVATION_PURE: 0.0,
            ObjectiveMode.SEUIL: 0.5,
            ObjectiveMode.EQUILIBRE: 1.0,
            ObjectiveMode.TRIOMPHE_PRIORITAIRE: 2.8,
        }[objective]
    )

    if tri_mult > 0.0 and clock_open:
        # La règle en vigueur dit qui veille d'office et comment se compte la marge de l'Éveil
        veillee = lire_la_veillee(cfg, [state.tiles[tid] for tid in cfg.active_tiles])
        quorum = veillee.joueurs_a_reunir()
        nb_veilleurs = len(veilleurs_seats)
        nb_distinct_veilleurs = len(veillee.hors_d_office(veilleurs_seats))

        # Éveil : sanctuaires disponibles (cartouche non épuisée) + Veilleurs vs quorum & Percées
        frac_sanc = min(1.0, float(sanctuaires_dispo) / float(quorum))
        val += tri_mult * weights.sanctuary_ready_bonus * float(min(sanctuaires_dispo, quorum + 1))
        if sanctuaires_dispo >= quorum:
            frac_dist = min(1.0, float(nb_distinct_veilleurs) / float(quorum))
            val += tri_mult * weights.triomphe_progress_family * (0.45 * frac_sanc + 0.55 * frac_dist * frac_dist)
            if nb_distinct_veilleurs >= quorum:
                marge_eveil = veillee.marge(nb_veilleurs) - total_percees
                if marge_eveil > 0:
                    val += tri_mult * (2.6 + 0.6 * float(marge_eveil))
                else:
                    val -= tri_mult * 0.45 * float(1 - marge_eveil)
        else:
            val += tri_mult * 0.85 * weights.triomphe_progress_family * (frac_sanc * frac_sanc)

        # Sommeil : Rêves devant la Nuit vs Percées (fortement amplifié si Le Patron est sorti)
        if reves_devant_nuit > 0:
            if state.patron_ray is not None:
                marge_sommeil = reves_devant_nuit - total_percees
                if marge_sommeil > 0:
                    val += tri_mult * (2.4 + 0.7 * float(marge_sommeil))
                else:
                    val += tri_mult * 0.6 * float(reves_devant_nuit)
            else:
                val += tri_mult * 0.35 * float(min(reves_devant_nuit, 4))

        if total_percees > 0:
            val -= tri_mult * weights.percee_trace_penalty * float(total_percees)

    if objective == ObjectiveMode.SEUIL:
        margin = final_res.ratio_score - target_ratio
        if margin >= 0.0:
            val += weights.seuil_hit_bonus * 0.25
        else:
            val += 6.0 * margin

    return round(val, 10)
