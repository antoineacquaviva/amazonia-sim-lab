"""Modes d'objectif et fonction de valeur additive en arbres (100 % agnostique des tuiles)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Any

from bots.presages import essai_en_jeu, gain_des_jauges
from bots.veille import lire_la_veillee
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.catalog_candidat import candidat_places_en_jeu
from engine.fin_alternative import check_central_stop
from engine.regles import (
    check_triomphe_outcome,
    compute_combat_values,
    compute_final_scoring,
    max_col_oubli_reve,
    tile_auto_roots_clairiere_on_eclosion,
    tile_cancels_sur_place_seuil,
    tile_cancels_sur_place_with_insect,
    tile_caps_avance_to_one,
    tile_coeur_defense_bonus,
    tile_def_insect_defense_bonus,
    tile_protects_souches_on_percee,
    tile_recoils_after_combat,
)
from engine.rng import MACHINE_ABATTEUSE
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameResult,
    GameState,
    ParcelState,
    TacticFace,
)


class ObjectiveMode(str, Enum):
    """Mode d'objectif stratégique partagé par les deux familles d'agents."""

    EQUILIBRE = "EQUILIBRE"
    SEUIL = "SEUIL"
    CONSERVATION_PURE = "CONSERVATION_PURE"
    TRIOMPHE_PRIORITAIRE = "TRIOMPHE_PRIORITAIRE"


# Option `protection_gardien` : valeur d'un Défenseur sous protection, en part du coût d'un Défenseur couché
PRIME_PROTEGE_BAREME: float = 1.0
PRIME_EVEIL_PROTEGE: float = 0.5
PRIME_EVEIL_GARDIEN: float = 0.2
PUISSANCE_EVEIL_PROTEGES: float = 1.5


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
    coeur_coupe_rase_penalty: float = 0.0
    machine_near_coeur_penalty: float = 0.0
    voluntary_gardien_early_keep_bonus: float = 0.0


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


@dataclass(frozen=True, slots=True)
class RayFrontierAuras:
    """Effets continus actifs sur les 2 frontières d'un rayon (0 identifiant de tuile)."""

    caps_avance_1: bool = False
    cancels_sur_place: bool = False
    table_cancels_sur_place_insect: bool = False
    coeur_bonus: int = 0
    def_ins_bonus: int = 0
    recoils_after_combat: bool = False
    protects_souches_with_insect: bool = False


def ray_frontier_auras(
    cfg: GameConfig,
    tiles_by_id: Mapping[str, Any],
    r_seat: int,
) -> RayFrontierAuras:
    """Lit les auras continues actives couvrant `r_seat` sur la table courante."""
    caps_av = False
    canc_sp = False
    coeur_b = 0
    def_ins_b = 0
    rec_after = False
    prot_souches = False
    for tid in cfg.own_frontier_tiles(r_seat):
        t = tiles_by_id.get(tid)
        if t is None or t.status != STATUS_ACTIF:
            continue
        if tile_caps_avance_to_one(cfg, tid):
            caps_av = True
        if tile_cancels_sur_place_seuil(cfg, tid):
            canc_sp = True
        coeur_b += tile_coeur_defense_bonus(cfg, tid)
        def_ins_b += tile_def_insect_defense_bonus(cfg, tid)
        if tile_recoils_after_combat(cfg, tid):
            rec_after = True
        if tile_protects_souches_on_percee(cfg, tid):
            prot_souches = True
    tbl_sp_ins = False
    for tid in cfg.active_tiles:
        t = tiles_by_id.get(tid)
        if (
            t is not None
            and t.status == STATUS_ACTIF
            and tile_cancels_sur_place_with_insect(cfg, tid)
        ):
            tbl_sp_ins = True
            break
    return RayFrontierAuras(
        caps_avance_1=caps_av,
        cancels_sur_place=canc_sp,
        table_cancels_sur_place_insect=tbl_sp_ins,
        coeur_bonus=coeur_b,
        def_ins_bonus=def_ins_b,
        recoils_after_combat=rec_after,
        protects_souches_with_insect=prot_souches,
    )


def effective_avance_steps(tac: TacticFace, auras: RayFrontierAuras) -> int:
    """Nombre de pas d'Avance effectifs sous les auras actives du rayon."""
    av = max(0, tac.avance)
    if auras.caps_avance_1 and av > 1:
        return 1
    return av


def effective_combat_seuil(
    p: Any,
    tac: TacticFace,
    auras: RayFrontierAuras,
) -> int:
    """Seuil de combat effectif sur la parcelle `p` sous la tactique `tac` et les auras du rayon."""
    return compute_combat_values(
        int(p.chiffre_grave),
        int(p.rang),
        tac,
        0,
        int(p.insectes),
        False,
        cancels_sur_place=auras.cancels_sur_place,
        table_cancels_sur_place_insect=auras.table_cancels_sur_place_insect,
    ).seuil


def effective_parcel_defense(
    p: Any,
    auras: RayFrontierAuras,
    *,
    extra_pawns: int = 0,
    with_duel: bool = False,
) -> int:
    """Défense effective sur `p` (incluant bonus de Cœur défendu et Défenseur+Insecte)."""
    return compute_combat_values(
        int(p.chiffre_grave),
        int(p.rang),
        TacticFace("", 0, 0),
        len(p.defenseurs) + extra_pawns,
        int(p.insectes),
        bool(p.duel or with_duel),
        bonus_coeur=auras.coeur_bonus,
        bonus_def_insecte=auras.def_ins_bonus,
    ).defense_totale


def pawns_needed_for_parade(
    p: Any,
    seuil: int,
    auras: RayFrontierAuras,
    *,
    ally_def: int = 0,
) -> int:
    """Nombre minimal de vrais Défenseurs supplémentaires requis pour atteindre `seuil` sur `p`."""
    d0 = effective_parcel_defense(p, auras, extra_pawns=ally_def)
    if d0 >= seuil:
        return 0
    d1 = effective_parcel_defense(p, auras, extra_pawns=ally_def + 1)
    if d1 >= seuil:
        return 1
    return 1 + (seuil - d1)


def _prev_uncovered_wooded_rang(ray: Any, from_rang: int) -> int:
    for r_i in range(from_rang - 1, 0, -1):
        pp = ray.parcelles[r_i - 1]
        if (pp.arbres_debout + pp.souches) >= 1 and not pp.matamata_couvre:
            return r_i
    return 0


def _single_recoil_step_value(
    tour: int,
    ray: Any,
    from_rang: int,
    dst_rang: int,
) -> float:
    if tour >= _MAX_TOURS or dst_rang <= 0 or dst_rang >= from_rang:
        return 0.0
    rem_f = max(0.0, float(_MAX_TOURS - tour) / 6.0)
    time_f = 0.55 + 0.45 * rem_f
    p_src = ray.parcelles[from_rang - 1]
    if from_rang == 5:
        # Quitter le Cœur retire la menace directe de Coupe rase au tour suivant
        base = 1.45 + 0.25 * float(max(1, p_src.arbres_debout + p_src.souches))
    elif from_rang == 4:
        p5 = ray.parcelles[4]
        coeur_alive = (p5.arbres_debout + p5.souches) >= 1 and not p5.matamata_couvre
        base = 1.15 if coeur_alive else 0.85
    elif from_rang == 3:
        base = 0.50
    else:
        base = 0.30
    # Si le recul replace la machine derrière un Piège actif, gain tactique additionnel
    trap_between = any(
        ray.parcelles[r_i - 1].piege for r_i in range(dst_rang + 1, from_rang + 1)
    )
    if trap_between:
        base += 0.50
    return base * time_f


def prime_recul_super_parade(
    cfg: GameConfig,
    tour: int,
    ray: Any,
    combat_rang: int,
    *,
    recoils_after_combat: bool = False,
) -> float:
    """Gain marginal en équivalent-arbres du passage à `defense > seuil` sous `parade_super_recul`."""
    if not cfg.parade_super_recul or tour >= _MAX_TOURS or ray.est_rase:
        return 0.0
    dst1 = _prev_uncovered_wooded_rang(ray, combat_rang)
    if dst1 <= 0:
        return 0.0
    v1 = _single_recoil_step_value(tour, ray, combat_rang, dst1)
    if not recoils_after_combat:
        return v1
    # Cumul franc avec une tuile active faisant déjà reculer après tout Combat :
    # le recul supplémentaire de Super-Parade exige au moins 2 parcelles boisées derrière `combat_rang`.
    dst2 = _prev_uncovered_wooded_rang(ray, dst1)
    if dst2 <= 0:
        return 0.0
    v2 = _single_recoil_step_value(tour, ray, dst1, dst2)
    return v2 + 0.35 * v1


def frontier_aura_pressure_score(
    cfg: GameConfig,
    tid: str,
    rayons: Sequence[Any],
    tour: int,
) -> float:
    """Valeur de moteur actif (en arbres) d'une tuile à effet continu de frontière Volet 3B."""
    if tour >= _MAX_TOURS or cfg.is_tile_neutralized(tid):
        return 0.0
    is_rec = tile_recoils_after_combat(cfg, tid)
    c_bon = tile_coeur_defense_bonus(cfg, tid)
    di_bon = tile_def_insect_defense_bonus(cfg, tid)
    sp_canc = tile_cancels_sur_place_seuil(cfg, tid)
    av_cap = tile_caps_avance_to_one(cfg, tid)
    if not (is_rec or c_bon > 0 or di_bon > 0 or sp_canc or av_cap):
        return 0.0
    f0, f1 = cfg.tile_frontier_seats(tid)
    pressure = 0.0
    has_insects_on_frontier = False
    for fs in (f0, f1):
        r = rayons[fs]
        if r.est_rase:
            continue
        if any(p.insectes >= 1 for p in r.parcelles):
            has_insects_on_frontier = True
        for m in (r.abatteuse, r.bulldozer):
            if m.retiree:
                continue
            depth = float(max(1, m.pos)) / 5.0
            m_w = 0.32 + 0.48 * depth
            if m.anneaux > 0:
                m_w *= 0.65
            if c_bon > 0 and m.pos >= 3:
                m_w += 0.22 * float(m.pos - 2)
            if is_rec and m.pos >= 2:
                m_w += 0.25 if m.pos >= 4 else 0.14
            if av_cap and m.pos <= 3:
                m_w += 0.22
            if sp_canc:
                m_w += 0.18
            pressure += m_w
    if di_bon > 0:
        pressure *= 1.25 if has_insects_on_frontier else 0.90
    rem_f = max(0.0, float(_MAX_TOURS - tour) / 6.0)
    return min(1.65, pressure * 0.55) * (0.35 + 0.65 * rem_f)


def score_nid_parcel_choice(
    cfg: GameConfig,
    tid: str,
    rayons: Sequence[Any],
    reserve_insectes: int,
    r_seat: int,
    rang: int,
    tour: int,
) -> float:
    """Score générique de placement d'un Nid à la construction / Éclosion (invariance canonique)."""
    ray = rayons[r_seat]
    p = ray.parcelles[rang - 1]
    if tile_auto_roots_clairiere_on_eclosion(cfg, tid):
        # Priorité absolue à une parcelle portant déjà >= 1 Insecte pour essaimer dans la Clairière
        # (+2 symboles de Repousse + 1 place Clairière dès 4.A.4 tout en laissant les >= 2 Insectes)
        sc = 0.0
        if p.insectes >= 1 and reserve_insectes >= 1:
            sc += 18.0 + 1.5 * float(min(2, p.insectes))
        elif p.insectes >= 2:
            sc += 16.0
        # Préférer une parcelle solide (arbres + rang profond) afin que le Nid ne soit pas démonté avant 4.A.4
        sc += float(p.arbres_debout) * 1.2 + float(p.souches) * 0.5 + float(rang) * 0.4
        return sc

    if tile_def_insect_defense_bonus(cfg, tid) > 0:
        # Nid continu bastion Défenseur + Insecte : ensemencer une parcelle menacée / défendue sans Insecte
        sc = float(rang) * 0.9 + float(p.arbres_debout) * 0.8 + float(p.souches) * 0.3
        if p.insectes == 0:
            sc += 6.0
        else:
            sc -= 2.5 * float(p.insectes)
        if len(p.defenseurs) >= 1:
            sc += 4.5
        for m in (ray.abatteuse, ray.bulldozer):
            if m.retiree:
                continue
            if rang == m.pos or rang == m.pos + 1:
                sc += 5.0 if m.anneaux == 0 else 2.0
            elif rang > m.pos:
                sc += 2.0
        return sc

    # Autres Nids : comportement canonique proportionnel à la profondeur
    return float(rang)


def project_reve_after_glides(
    reve_col: int,
    occupied_cols: set[int] | frozenset[int],
    k: int,
) -> int:
    """Case finale (1..6, ou 0 si EN_REPOUSSE) après `k` appels successifs à `glisser_reve`."""
    cur = reve_col
    if cur <= 0 or k <= 0:
        return max(0, cur)
    for _ in range(k):
        dst = 0
        for c in range(cur - 1, 0, -1):
            # `reve_col` initial est libéré dès que `cur` l'a quitté
            if c != cur and (c not in occupied_cols or c == reve_col):
                dst = c
                break
        if dst == 0:
            return 0
        cur = dst
    return cur


def score_reve_glide_target(
    cfg: GameConfig,
    tour: int,
    col_sombre: Sequence[bool],
    patron_ray_set: bool,
    rayons: Sequence[Any],
    tiles_by_id: Mapping[str, Any],
    r_tid: str,
    k: int,
    *,
    visible_machine_cols: Mapping[int, int] | None = None,
) -> float:
    """Gain tactique d'un Glissement de `k` pas sur le Rêve actif `r_tid` avant l'Assaut."""
    tr = tiles_by_id.get(r_tid)
    if tr is None or tr.status != STATUS_ACTIF or tr.reve_col <= 0 or k <= 0:
        return -1e6
    c0 = int(tr.reve_col)
    occ_cols = {
        int(t.reve_col)
        for t in tiles_by_id.values()
        if CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE
        and t.status == STATUS_ACTIF
        and int(t.reve_col) > 0
    }
    c1 = project_reve_after_glides(c0, occ_cols, k)
    td_r = CATALOG_30_TILES[r_tid]

    # Compter les machines visibles menaçantes par colonne (piste ouverte ou tirages révélés fournis)
    col_machs: dict[int, int] = dict(visible_machine_cols) if visible_machine_cols else {}
    if visible_machine_cols is None:
        for r in rayons:
            if r.est_rase:
                continue
            for m in (r.abatteuse, r.bulldozer):
                if not m.retiree and not m.couchee and m.anneaux == 0 and m.track_col > 0:
                    col_machs[m.track_col] = col_machs.get(m.track_col, 0) + 1

    zone_max = max_col_oubli_reve(cfg)
    n_true = len(tr.occupants)
    n_tot = n_true + (1 if tr.tambour else 0)
    armed_oubli = (n_true >= 2) if cfg.tambour_appel else (n_tot >= 2)

    m_c0 = col_machs.get(c0, 0) if (1 <= c0 <= zone_max) else 0
    m_c1 = col_machs.get(c1, 0) if (1 <= c1 <= zone_max) else 0

    gain = 0.0
    if armed_oubli and cfg.oubli_case_entiere:
        # Amener un Rêve armé (notamment depuis le sas case 6 !) sur une colonne menacée de 1..5
        gain += 22.0 * float(m_c1 - m_c0)
    elif n_true == 1 and cfg.oubli_case_entiere and c1 > 0:
        gain += 5.0 * float(m_c1 - m_c0)

    # Ne pas rétrécir inutilement la portée gauche (< reve_col) d'un Rêve CONTINU occupé sauf enracinement
    if td_r.mode == "CONTINU" and n_true >= 1 and c1 > 0:
        gain -= 3.5 * float(c0 - c1)

    was_dark = 1 <= c0 <= len(col_sombre) and bool(col_sombre[c0 - 1])
    now_light = (c1 == 0) or (1 <= c1 <= len(col_sombre) and not bool(col_sombre[c1 - 1]))
    if was_dark and now_light and not cfg.disable_triomphe and tour <= 6:
        gain += 9.0 if patron_ray_set else 3.0

    if c1 == 0:
        # Enracinement immédiat : +1 Repousse et Rêve définitivement devant la Nuit
        if not (armed_oubli and m_c0 > 0):
            gain += 6.5 + (3.5 if patron_ray_set and not cfg.disable_triomphe else 0.0)
    else:
        steps_moved = max(0, c0 - c1)
        gain += 1.8 * float(steps_moved)
        # Sortir un Rêve du sas (case 6) vers la zone d'Oubli (1..5) pour ce tour ou les suivants
        if c0 > zone_max >= c1:
            gain += 4.5 if m_c1 > 0 else 2.2

    return gain


def evaluate_state_candidat(
    state: GameState,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    weights: ValueWeights = DEFAULT_WEIGHTS,
    target_ratio: float = 0.65,
) -> float:
    """Évaluation loyale et générique pour `v1_0_candidat` (zéro Clairière, zéro code par carte).

    Intègre explicitement :
    - le coût d'un Défenseur couché (`0.0` au Tour 7 ou en fin de partie) ;
    - la défense d'un Cœur menacé (angle mort historique corrigé) ;
    - une estimation générique des pertes attendues évitées selon la proximité de `★`
      sur la piste centrale (`0.0` sur les cercles purs sans carte centrale).
    """
    cfg = state.config
    total_p = float(cfg.total_initial_palets)
    post_combat = state.etape in ("4_CLOTURE", "4_DERNIERE_ACCALMIE") or (
        state.result is not None
    )
    sym_g, sym_r, sym_n = cfg.repousse_symbols
    rooted_syms = 0
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        if ts.status == STATUS_EN_REPOUSSE:
            fam = CATALOG_30_TILES[tid].famille
            rooted_syms += sym_n if fam == FAMILLE_NID else (sym_r if fam == FAMILLE_REVE else sym_g)
    total_syms = rooted_syms + max(0, state.candidat_decompte_bonus)

    if state.result is not None:
        score = float(state.result.score_final)
        if objective == ObjectiveMode.SEUIL and state.result.ratio_score >= target_ratio:
            score += weights.seuil_hit_bonus
        if state.result.outcome != OUTCOME_DECOMPTE_FINAL and state.central_track is not None:
            rem_t = max(0, 7 - state.result.tour_fin)
            n_act = sum(1 for r in state.rayons if not r.est_rase)
            avoided = float(rem_t) * 0.55 * float(n_act)
            obj_m = {
                ObjectiveMode.CONSERVATION_PURE: 0.6,
                ObjectiveMode.SEUIL: 0.8,
                ObjectiveMode.EQUILIBRE: 1.0,
                ObjectiveMode.TRIOMPHE_PRIORITAIRE: 1.8,
            }[objective]
            score += avoided * obj_m
        if state.result.outcome != OUTCOME_DECOMPTE_FINAL and essai_en_jeu(state):
            # Jauge pleine : les Arbres que les tours non joués auraient coûtés
            score += 0.55 * float(max(0, 7 - state.result.tour_fin)) * float(sum(1 for r in state.rayons if not r.est_rase))
        return round(score, 10)

    arbres = state.total_arbres()
    souches = state.total_souches()
    conversions = min(souches, total_syms)
    base_score = float(arbres + conversions)

    is_last_turn = state.tour >= 7 or all(state.col_sombre)
    if is_last_turn and post_combat:
        if objective == ObjectiveMode.SEUIL and (base_score / max(1.0, total_p)) >= target_ratio:
            base_score += weights.seuil_hit_bonus
        return round(base_score, 10)

    rem_f = 0.0 if is_last_turn else max(0.0, (7.0 - float(state.tour)) / 6.0)
    combat_f = 0.0 if (is_last_turn and post_combat) else (0.35 + 0.65 * rem_f)
    rem_turns = max(0, (7 - state.tour) if post_combat else (8 - state.tour))
    assauts_restants = rem_turns
    reve_cols_occ = {
        ts.reve_col
        for ts in state.tiles.values()
        if ts.status == STATUS_ACTIF and ts.reve_col > 0
    }

    val = base_score
    rem_souches = max(0, souches - conversions)
    if rem_souches > 0 and rem_f > 0.0:
        active_syms = 0
        for tid in cfg.active_tiles:
            ts_a = state.tiles[tid]
            if ts_a.status != STATUS_ACTIF:
                continue
            fam_a = CATALOG_30_TILES[tid].famille
            if fam_a == FAMILLE_NID:
                active_syms += sym_n
            elif fam_a == FAMILLE_REVE and ts_a.reve_col > 0:
                dist_s = sum(1 for c in range(1, ts_a.reve_col) if c not in reve_cols_occ) + 1
                if dist_s <= 2 * assauts_restants:
                    active_syms += sym_r
            else:
                active_syms += sym_g
        backed = min(rem_souches, active_syms)
        early_cap = round(float(cfg.n_players) * rem_f)
        early_unbacked = min(rem_souches - backed, early_cap)
        residual = max(0, rem_souches - backed - early_unbacked)
        val += (
            weights.active_backed_souche_weight * float(backed) * (0.4 + 0.6 * rem_f)
            + weights.early_souche_buffer_weight * float(early_unbacked) * rem_f
            + weights.residual_souche_weight * float(residual) * combat_f
        )
    if total_syms > souches and rem_f > 0.0:
        val += weights.excess_symbol_bonus * float(total_syms - souches) * rem_f

    # Coût explicite d'un Défenseur couché (strictement nul au Tour 7)
    if not is_last_turn:
        n_couches = sum(state.couches)
        if n_couches > 0:
            unit_cost = 1.35 if state.tour >= 6 else 1.65
            val -= unit_cost * float(n_couches)
        if cfg.protection_gardien and (state.protection or any(state.marqueurs)):
            # Un Défenseur sous protection comptera double à sa sortie : l'inverse d'un Défenseur couché.
            # Variante : un marqueur détenu vaut autant.
            val += (
                PRIME_PROTEGE_BAREME
                * (1.35 if state.tour >= 6 else 1.65)
                * float(len(state.protection) + sum(state.marqueurs))
            )

    # Secteurs, défense explicite du Cœur menacé, machines, pièges, insectes
    n_active_sectors = 0
    for rs in cfg.universal_seats:
        r = state.rayons[rs]
        if not r.est_rase:
            n_active_sectors += 1
        ta = r.total_arbres()
        if ta == 0:
            val -= weights.zero_tree_ray_penalty
        elif ta == 1:
            val -= weights.single_tree_ray_penalty
        else:
            val += weights.last_tree_ray_bonus

        p5 = r.parcelles[4]
        coeur_palets = p5.arbres_debout + p5.souches
        if not r.est_rase:
            if coeur_palets == 0:
                val -= 3.5
            if state.patron_ray == rs:
                val -= 1.2 * combat_f

        dr = r.dernier_rempart()
        active_mach_positions: list[int] = []
        for m in (r.abatteuse, r.bulldozer):
            if m.retiree:
                continue
            active_mach_positions.append(m.pos)
            ann_mult = 0.55 if m.anneaux > 0 else 1.0
            if m.anneaux > 0:
                val += weights.anneau_on_active_machine * float(m.anneaux) * combat_f
            # Terme explicite de menace sur le Cœur
            if coeur_palets > 0 and combat_f > 0.0:
                coeur_frac = float(coeur_palets) / 4.0
                if m.pos == 5:
                    val -= 2.6 * coeur_frac * ann_mult * combat_f
                elif m.pos == 4:
                    val -= 1.4 * coeur_frac * ann_mult * combat_f
                elif m.pos == 3:
                    val -= 0.55 * coeur_frac * ann_mult * combat_f
            if dr is not None:
                p_here = r.parcelles[m.pos - 1]
                if (m.pos == 5 and p_here.est_boisee) or (ta > 0 and ta <= p_here.arbres_debout):
                    val -= weights.machine_on_dr_penalty * combat_f
                else:
                    dist = _wooded_distance_to_dr(r.parcelles, m.pos, dr)
                    val += weights.machine_dist_weight * float(dist) * combat_f

        for p in r.parcelles:
            if p.insectes > 0:
                val += weights.insecte_en_foret * float(p.insectes) * combat_f
            if p.piege:
                ahead = any(mp < p.rang for mp in active_mach_positions)
                val += (
                    weights.piege_ahead_machine if ahead else weights.piege_behind_machine
                ) * combat_f

    # Pièces de Gardiens posées en forêt (états publics génériques)
    if combat_f > 0.0:
        if state.caiman_pos is not None:
            val += 0.55 * combat_f
        if state.candidat_matamata_pos is not None:
            val += 0.90 * combat_f
        if state.candidat_anaconda_machine is not None:
            val += 0.80 * combat_f

    if rem_f > 0.0:
        n_inf = sum(1 for x in state.infiltre_in_bag if x)
        if n_inf > 0:
            val += weights.infiltre_in_bag * float(n_inf) * rem_f

    # Tuiles (0 identifiant de carte : uniquement famille, statut, in_bag, reve_col, is_neutralized)
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        fam = CATALOG_30_TILES[tid].famille
        if ts.in_bag:
            val += weights.mini_tuile_in_bag * rem_f
        is_neut = cfg.is_tile_neutralized(tid)
        if ts.status == STATUS_ACTIF:
            if fam == FAMILLE_REVE and ts.reve_col > 0:
                rc = ts.reve_col
                dist_s = sum(1 for c in range(1, rc) if c not in reve_cols_occ) + 1
                if dist_s <= 2 * assauts_restants:
                    val += weights.reve_progress * float(7 - rc) * combat_f
                if not is_neut:
                    val += weights.active_reve_bonus * rem_f
            elif fam == FAMILLE_GARDIEN:
                if not is_neut and not ts.in_bag:
                    places_ej = candidat_places_en_jeu(tid, cfg)
                    val += weights.active_gardien_bonus * (1.0 if places_ej == 2 else 0.9) * rem_f
            elif fam == FAMILLE_NID:
                if not is_neut:
                    val += weights.active_nid_bonus * rem_f
                elif not cfg.neutralize_nid_ponte:
                    val += weights.active_nid_bonus * 0.45 * rem_f
        elif ts.status == STATUS_EN_REPOUSSE:
            if fam == FAMILLE_GARDIEN:
                val += weights.rooted_gardien_bonus
            elif fam == FAMILLE_REVE:
                val += weights.rooted_reve_bonus
            elif fam == FAMILLE_NID:
                val += weights.rooted_nid_bonus

    if state.fins is not None and not state.candidat_suppress_central_stop:
        val += gain_des_jauges(state, rem_turns, n_active_sectors)

    # Estimation générique des pertes attendues évitées selon la proximité de ★ (0 si cercle pur)
    ct = state.central_track
    remanie = state.central_track_bis is not None or state.config.eveil_seuil_palets is not None
    if ct is not None and remanie and not state.candidat_suppress_central_stop:
        # Remaniement : deux Présages possibles, et un second compteur (palets retirés) pour l'Éveil.
        # On retient le Présage le plus avancé ; l'avancée d'un Éveil est bridée par la part de palets acquise.
        obj_mult_r = {
            ObjectiveMode.CONSERVATION_PURE: 0.6,
            ObjectiveMode.SEUIL: 0.8,
            ObjectiveMode.EQUILIBRE: 1.0,
            ObjectiveMode.TRIOMPHE_PRIORITAIRE: 1.8,
        }[objective]
        avoided_r = float(rem_turns) * 0.55 * float(max(1, n_active_sectors))
        if check_central_stop(state)[0]:
            val += avoided_r * obj_mult_r
        else:
            best_r = 0.0
            seuils_p = state.config.eveil_seuil_palets
            for ct_r in (state.central_track, state.central_track_bis):
                if ct_r is None:
                    continue
                init_r = max(1, ct_r.initial_steps)
                prog_r = max(0.0, min(1.0, float(init_r - ct_r.remaining) / float(init_r)))
                if ct_r.famille == "EVEIL" and seuils_p is not None:
                    seuil_p = max(1, seuils_p[state.config.n_players - 3])
                    prog_r *= max(0.0, min(1.0, float(state.palets_retires) / float(seuil_p)))
                if ct_r.famille == "EVEIL" and state.config.eveil_compte == "PROTEGES":
                    # L'Éveil se prépare sur plusieurs tours : un Défenseur sous protection vaut un demi-cran
                    # d'avance, un Gardien bâti dont l'emplacement est libre un cinquième (dans la limite du reste).
                    libres = sum(
                        1
                        for tid_g, ts_g in state.tiles.items()
                        if ts_g.status != STATUS_A_CONSTRUIRE
                        and not ts_g.in_bag
                        and tid_g not in state.protection
                        and CATALOG_30_TILES[tid_g].famille == FAMILLE_GARDIEN
                    )
                    prepa = PRIME_EVEIL_PROTEGE * float(len(state.protection) + sum(state.marqueurs)) + PRIME_EVEIL_GARDIEN * float(
                        libres
                    )
                    prog_r = max(
                        0.0,
                        min(1.0, (float(init_r - ct_r.remaining) + min(prepa, float(max(0, ct_r.remaining)))) / float(init_r)),
                    )
                puissance_r = (
                    PUISSANCE_EVEIL_PROTEGES
                    if (ct_r.famille == "EVEIL" and state.config.eveil_compte == "PROTEGES")
                    else 1.5
                )
                contrib_r = avoided_r * (prog_r ** puissance_r) * obj_mult_r
                if (
                    ct_r.remaining <= 3
                    and state.config.jumelle_cran
                    and (jr_ts := state.tiles.get(ct_r.jumelle_id)) is not None
                    and jr_ts.status == STATUS_EN_REPOUSSE
                ):
                    contrib_r += 0.45 * obj_mult_r
                best_r = max(best_r, contrib_r)
            val += best_r
    elif ct is not None and not state.candidat_suppress_central_stop:
        obj_mult = {
            ObjectiveMode.CONSERVATION_PURE: 0.6,
            ObjectiveMode.SEUIL: 0.8,
            ObjectiveMode.EQUILIBRE: 1.0,
            ObjectiveMode.TRIOMPHE_PRIORITAIRE: 1.8,
        }[objective]
        avoided_loss = float(rem_turns) * 0.55 * float(max(1, n_active_sectors))
        stopped, _out, _motif = check_central_stop(state)
        if stopped:
            val += avoided_loss * obj_mult
        else:
            init_s = max(1, ct.initial_steps)
            prog = max(0.0, min(1.0, float(init_s - ct.remaining) / float(init_s)))
            val += avoided_loss * (prog ** 1.5) * obj_mult
            if (
                ct.remaining <= 3
                and (j_ts := state.tiles.get(ct.jumelle_id)) is not None
                and j_ts.status == STATUS_EN_REPOUSSE
            ):
                val += 0.45 * obj_mult

    if objective == ObjectiveMode.SEUIL:
        margin = (base_score / max(1.0, total_p)) - target_ratio
        if margin >= 0.0:
            val += weights.seuil_hit_bonus * 0.25
        else:
            val += 6.0 * margin

    return round(val, 10)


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
    if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT:
        return evaluate_state_candidat(state, objective, weights, target_ratio)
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
        if not r.est_rase and (
            weights.coeur_coupe_rase_penalty > 0.0
            or weights.machine_near_coeur_penalty > 0.0
        ):
            p5 = r.parcelles[4]
            if (p5.arbres_debout + p5.souches) == 0:
                val -= weights.coeur_coupe_rase_penalty
            elif weights.machine_near_coeur_penalty > 0.0 and rem_f > 0.0:
                for m_c in (r.abatteuse, r.bulldozer):
                    if m_c.retiree:
                        continue
                    if m_c.pos >= 4:
                        val -= weights.machine_near_coeur_penalty * combat_f
                    elif m_c.pos == 3:
                        val -= (weights.machine_near_coeur_penalty * 0.45) * combat_f
        total_percees += len(r.jetons_percee)

        dr = r.dernier_rempart()
        ray_has_recoil = cfg.parade_super_recul or any(
            state.tiles[tid_f].status == STATUS_ACTIF
            and tile_recoils_after_combat(cfg, tid_f)
            for tid_f in cfg.own_frontier_tiles(rs)
        )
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
                    if ray_has_recoil and m.anneaux == 0:
                        val -= 0.35 * combat_f
                else:
                    dist = _wooded_distance_to_dr(r.parcelles, m.pos, dr)
                    val += weights.machine_dist_weight * float(dist) * combat_f
                    if ray_has_recoil and dist >= 1 and m.anneaux == 0:
                        val += (0.55 if dist >= 2 else 0.35) * combat_f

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

    # Tuiles (0 code par carte : uniquement famille, statut, in_bag, is_neutralized, reve_col, repousse_epuisee et helpers regles)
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
                    if (
                        weights.voluntary_gardien_early_keep_bonus > 0.0
                        and state.tour <= 3
                        and td.is_voluntary_gardien
                    ):
                        val += weights.voluntary_gardien_early_keep_bonus
                    if rem_f > 0.0:
                        val += frontier_aura_pressure_score(
                            cfg, tid, state.rayons, state.tour
                        )
            elif fam == FAMILLE_NID:
                # Même neutralisé, un Nid conserve sa ponte automatique de base
                val += (
                    weights.active_nid_bonus * (0.45 if is_neut else 1.0) * rem_f
                )
                if not is_neut and rem_f > 0.0:
                    val += frontier_aura_pressure_score(
                        cfg, tid, state.rayons, state.tour
                    )
                    if ts.nid_pos is not None:
                        nr, np = ts.nid_pos
                        val += 0.04 * score_nid_parcel_choice(
                            cfg,
                            tid,
                            state.rayons,
                            state.reserve_insectes,
                            nr,
                            np,
                            state.tour,
                        ) * rem_f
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
