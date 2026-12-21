"""Modes d'objectif et fonction de valeur additive en arbres (100 % agnostique des tuiles)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from engine.assises import PEUPLES_ANIMAUX, PEUPLES_ONIRIQUES
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.regles import check_triomphe_outcome, compute_final_scoring
from engine.state import (
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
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


def evaluate_state(
    state: GameState,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    weights: ValueWeights = DEFAULT_WEIGHTS,
    target_ratio: float = 0.65,
) -> float:
    """Évalue un état moteur en équivalent-arbres sans aucune règle spécifique de tuile."""
    cfg = state.config
    final_res = compute_final_scoring(state)
    total_p = float(cfg.total_initial_palets)
    post_combat = state.etape in ("5A_ACCALMIE", "5B_MENAGE") or (
        state.result is not None
    )

    triomphe_now: str | None = None
    if not cfg.disable_triomphe and post_combat and state.triomphe_snapshot is None:
        triomphe_now = check_triomphe_outcome(state)

    # Fin de Tour 7 après combat : valeur exacte de fin de partie (ressources futures = 0)
    if state.tour >= 7 and post_combat:
        if triomphe_now is not None and objective != ObjectiveMode.CONSERVATION_PURE:
            base_trees = float(final_res.score_final)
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

    if triomphe_now is not None and objective != ObjectiveMode.CONSERVATION_PURE:
        base_trees = float(final_res.score_final)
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
            active_syms = sum(
                (2 if CATALOG_30_TILES[tid].famille == FAMILLE_NID else 1)
                for tid in cfg.active_tiles
                if state.tiles[tid].status == STATUS_ACTIF
            )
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
    all_have_tree = True
    for rs in cfg.universal_seats:
        r = state.rayons[rs]
        ta = r.total_arbres()
        if ta == 0:
            val -= weights.zero_tree_ray_penalty
            all_have_tree = False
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
            val += weights.infiltre_in_bag * float(n_inf) * rem_f

    # Tuiles (0 code par carte : uniquement famille, statut, in_bag, is_neutralized, reve_col, vigil/lent_mini)
    g_rep = r_rep = n_rep = 0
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
                val += weights.reve_progress * float(7 - ts.reve_col) * combat_f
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
                g_rep += 1
                val += weights.rooted_gardien_bonus
            elif fam == FAMILLE_REVE:
                r_rep += 1
                val += weights.rooted_reve_bonus
            elif fam == FAMILLE_NID:
                n_rep += 1
                val += weights.rooted_nid_bonus

    # Proximité de Triomphe par famille selon ObjectiveMode (Tours 1 à 6 uniquement)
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

    if (
        tri_mult > 0.0
        and all_have_tree
        and state.tour <= 6
        and not all(state.col_sombre)
    ):
        nb_animaux = sum(1 for p in cfg.peuples if p in PEUPLES_ANIMAUX)
        nb_oniriques = sum(1 for p in cfg.peuples if p in PEUPLES_ONIRIQUES)
        if nb_animaux >= 1:
            frac_g = min(1.0, float(g_rep) / float(nb_animaux + 1))
            val += tri_mult * weights.triomphe_progress_family * (frac_g * frac_g)
        if nb_oniriques >= 1:
            frac_r = min(1.0, float(r_rep) / float(nb_oniriques + 1))
            val += tri_mult * weights.triomphe_progress_family * (frac_r * frac_r)
        if total_percees > 0:
            val -= tri_mult * weights.percee_trace_penalty * float(total_percees)

    if objective == ObjectiveMode.SEUIL:
        margin = final_res.ratio_score - target_ratio
        if margin >= 0.0:
            val += weights.seuil_hit_bonus * 0.25
        else:
            val += 6.0 * margin

    return round(val, 10)


def evaluate_post_turn_state(state: GameState) -> float:
    """Évaluation rapide rétrocompatible S1/S2 via evaluate_state."""
    return evaluate_state(state)
