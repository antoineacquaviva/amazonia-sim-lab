"""Moteur heuristique B1 (Découverte, k=1) et B2 (Cœur de cible, k=2, économie arbres + CRN) v7.0."""

from __future__ import annotations

from typing import Any, ClassVar

from bots.b2_economy import (
    ALL_ACTIVE_RESOURCES,
    DEFAULT_B2_WEIGHTS,
    TREE_SCORE_UNIT,
    B2Weights,
    EconomieNode,
    any_tile_text_active,
    compute_b2_resource_and_trigger_values_trees,
    get_economie_catalog,
    is_tile_text_active,
    score_depot_marginal_trees,
    score_lisiere_marginal_trees,
    score_reve_marginal_trees,
    score_target_b2_trees,
    score_tile_construction_trees,
)
from bots.b2_rollouts import (
    arbitrate_step2_gardien_reve_crn,
    polish_open_step2_allocations,
)
from bots.belief_and_ticks import (
    BeliefSummary,
    DecisionCallback,
    build_belief_summary,
    is_r7_active_at_rank_obs,
    is_r8_charge_at_rank_obs,
    resolve_step2_full_with_ticks,
    resolve_tactique_targets_obs,
    select_best_vigie_target,
    softmax_select_index,
)
from engine.core_engine import (
    DEC_CHOIX_CASE_GARDIEN,
    DEC_CHOIX_CIBLE_REVE_3_2,
    DEC_DEPLOIEMENT_NID_4_2,
    DEC_ENRACINEMENT_6_1,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_LIBERATION_BATISSEUR_3_1,
    DEC_LIBERATION_DEPOT_3_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_CHOIX_DE_1_3,
    DEC_OISEAU_CHOIX_JETON_1_1,
    DEC_OISEAU_VIGIE_2,
    DEC_ORDRE_ATTAQUE_5_1,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_ORDRE_NID_4_2,
    DEC_ORDRE_RATISSAGE_5_2,
    DEC_PIEGE_ACCALMIE_5_2,
    DEC_PLACEMENT_NID_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REPTILE_POSE_CROC_3_2,
    DEC_REVISION_DEFENSEUR_2,
    DEC_SABOTAGE_CIBLE_3_2,
    apply_choice,
    step_until_decision,
)
from engine.primitives import DEC_EFFET_TUILE, DecisionRequest, GameOver
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    BONUS_DRAW_NONE,
    CARD_ECAILLE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    DUEL_DEFI,
    DUEL_TERRITOIRE_TENU,
    EARLY_END_V7_3,
    FAMILLE_CROISSANCE,
    FAMILLE_REVE,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PATRON_CASE_GENERAL,
    PATRON_CASE_TARGETED,
    PIEGE_ACTIF,
    PIEGE_AUCUN,
    RATISSAGE_TACTIQUE_SPEC,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_2_REVEAL,
    SYNERGY_META,
    TACTIQUES_SPEC,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    GameConfig,
    GameState,
    PlayerObservation,
    TactiqueSpec,
    ignores_blue_in_charge_mode,
    is_eveil_rooted_mode,
    is_reve_code,
    is_systematic_charge_mode,
    is_tactique_charge,
    is_tactique_code,
    is_v7_4_early_end_mode,
    machine_card_code,
    machine_threat_key_3_2,
    unpack_machine_card,
)

__all__ = (
    "ALL_ACTIVE_RESOURCES",
    "DEFAULT_B2_WEIGHTS",
    "DEFAULT_TAU_B1",
    "TREE_SCORE_UNIT",
    "B2Weights",
    "BotB1",
    "BotB2",
    "EconomieNode",
    "choose_b1",
    "choose_b2",
    "choose_b2_open",
    "count_active_laws_from_obs",
    "get_economie_catalog",
    "make_b1_scorer",
    "make_b2_scorer",
    "play_game_b1",
    "play_game_b2",
    "play_game_b2_open",
    "score_decision_options_centitrees",
    "score_target_b1",
    "score_target_b2",
)

# Température softmax calibrée de B1 (60.0 centi-arbres = 0,60 arbre, active dès 0 loi : B0 < B1 < B2)
DEFAULT_TAU_B1: float = 60.0


def _tactique_danger(
    rank_1_6: int, tour: int, eff_red: int = 1, cfg: GameConfig | None = None
) -> float:
    """Danger tactique dynamique d'une case 1..6 selon Acte 1/2 (CHARGE vs ASSAUT) et profil Réglette."""
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return 30.0
    spec = cfg.tactique_spec(rank_1_6) if cfg is not None else TACTIQUES_SPEC[rank_1_6]
    is_adv = spec.avancee > 0
    is_der = "DERRIERE" in spec.cibles
    base = 52.0 if is_adv else (18.0 if is_der else 30.0)
    mult = 1.25 if is_adv else (0.75 if is_der else 1.0)
    if is_tactique_charge(rank_1_6, tour):
        rem_turns = max(0, 8 - tour)
        return base + (20.0 + 5.5 * rem_turns) * mult
    return base + 20.0 * max(0, eff_red) * mult


def _atomic_rank_danger(
    obs: PlayerObservation,
    cfg: GameConfig,
    ray: int,
    m_type: int,
    rank_1_6: int,
) -> float:
    """Danger réel (plus bas = meilleur pour la forêt) d'assigner `(ray, m_type)` au rang `rank_1_6` en v7.0."""
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return 60.0
    t_code, _ = obs.tactique_code_bugs(rank_1_6 - 1)
    if is_reve_code(t_code) and obs.reve_activation_defenders(rank_1_6) >= 1:
        return -250.0
    pos, st = obs.machine_pos_status(ray, m_type)
    if st != MACHINE_STATUS_NORMAL or pos <= 0:
        return 0.0
    spec = cfg.tactique_spec(rank_1_6)
    r7_here = is_r7_active_at_rank_obs(obs, cfg, rank_1_6)
    raw_targets = resolve_tactique_targets_obs(obs, cfg, ray, pos, rank_1_6)
    if not raw_targets:
        return -155.0 if r7_here else -145.0

    is_chg = is_tactique_charge(rank_1_6, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, rank_1_6)
    eff_red = 0 if is_chg else obs.machine_effective_rouges(ray, m_type)
    bleus = (
        0
        if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode))
        else obs.machines[ray * 2 + m_type].bleus
    )
    sys_chg = is_systematic_charge_mode(cfg.charge_mode)

    tp = raw_targets[0]
    defs = obs.parcel_defenseurs(ray, tp)
    ins = obs.parcel_insectes(ray, tp)
    seuil = max(1, cfg.seuil_base_parcel(tp) + eff_red - bleus + spec.mod_seuil)
    parried_or_trapped = False
    if obs.parcel_piege(ray, tp) == PIEGE_ACTIF:
        strike_danger = 18.0
        parried_or_trapped = True
    elif defs + ins >= seuil:
        ins_spent = min(ins, max(0, seuil - defs))
        strike_danger = 10.0 + 20.0 * ins_spent
        parried_or_trapped = True
    else:
        arbres = obs.parcel_arbres(ray, tp)
        souches = obs.parcel_souches(ray, tp)
        if m_type == MACHINE_ABATTEUSE:
            strike_danger = 48.0 * arbres + 15.0
        else:
            strike_danger = (
                48.0 * min(1, arbres)
                + (68.0 if arbres <= 1 else 0.0)
                + 10.0 * souches
                + 15.0
            )
        if is_chg and not sys_chg:
            strike_danger += 42.0 if obs.tour <= 4 else 18.0
    if is_chg and sys_chg:
        strike_danger += (38.0 if parried_or_trapped else 42.0) if obs.tour <= 4 else 18.0

    adv_danger = 0.0
    if r7_here:
        # Sous R7, pré-recul d'1 parcelle + 0 avancée
        adv_danger = -75.0
    elif spec.avancee > 0:
        d_st, d_r, d_p = obs.duel_state
        duel_stops = (
            (d_st == DUEL_TERRITOIRE_TENU and d_r == ray and d_p in (pos, tp))
            or (d_st == DUEL_DEFI and d_r == ray and d_p == tp and parried_or_trapped)
        )
        if duel_stops:
            adv_danger = 5.0
        else:
            adv_danger = 65.0 + (40.0 if pos >= cfg.p_max - 1 else 0.0)
    return strike_danger + adv_danger


def _score_oiseau_jeton_1_1(
    obs: PlayerObservation,
    cfg: GameConfig,
    cand_c: int,
    opts: tuple[Any, ...],
) -> float:
    """Évalue en centi-arbres le choix de jeton de l'Oiseau en 1.2 (y compris Le Patron en v7.3)."""
    ci = int(cand_c)
    n = obs.n_players
    has_patron_in_opts = any(int(x) == CARD_PATRON for x in opts)

    if not has_patron_in_opts:
        if ci in (CARD_SABOTAGE, CARD_ECAILLE):
            return 165.0
        if 1 <= ci <= 2 * n:
            rm, mt = unpack_machine_card(ci)
            pos_m, _ = obs.machine_pos_status(rm, mt)
            red_m = obs.machine_effective_rouges(rm, mt)
            arbres_m = obs.parcel_arbres(rm, pos_m) if pos_m > 0 else 0
            return (
                -25.0 * pos_m
                - 20.0 * red_m
                - (15.0 if mt == MACHINE_BULLDOZER else 0.0)
                - 8.0 * arbres_m
            )
        return 50.0

    # Arbitrage rationnel Oiseau face à « Le Patron » (v7.3) :
    # - Garder Le Patron déclenche une Visite ciblée Cas A sur le rayon de O (extrayant 0..2 machines
    #   normales de O du sac + 1 pioche d'ouverture maintenue + risque de démontage des seules tuiles de O).
    # - Remettre Le Patron dans le sac garde l'autre jeton et expose le sac restant (taille `deck_rem + 1`)
    #   à une probabilité `1 / (deck_rem + 1)` d'Inspection générale surprise Cas B sur TOUS les rayons.
    seat_o = obs.observer_seat
    other_c = ci
    for x in opts:
        xi = int(x)
        if xi != CARD_PATRON:
            other_c = xi
            break

    bag_after = max(1, obs.deck_remaining_count + 1)
    p_case_b = (1.0 / float(bag_after)) if cfg.bonus_draw_mode != BONUS_DRAW_NONE else 0.0

    if ci == CARD_PATRON:
        trap_mult = 0.60 if obs.ray_has_personal_trap(seat_o) else 1.0
        p_other_in_bag = float(obs.deck_remaining_count) / float(max(1, obs.deck_remaining_count + n - 1))
        ext_danger = 0.0
        for mt_o in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos_o, st_o = obs.machine_pos_status(seat_o, mt_o)
            if st_o != MACHINE_STATUS_NORMAL or pos_o <= 0 or obs.machine_has_alteration(seat_o, mt_o):
                continue
            c_own = machine_card_code(seat_o, mt_o)
            p_ext = 1.0 if c_own == other_c else p_other_in_bag
            dng_m = (
                28.0 * pos_o
                + 22.0 * obs.machine_effective_rouges(seat_o, mt_o)
                + (15.0 if mt_o == MACHINE_BULLDOZER else 0.0)
                + 8.0 * obs.parcel_arbres(seat_o, pos_o)
            )
            ext_danger += p_ext * dng_m * trap_mult

        o_gov_risk = 0.0
        if obs.mode >= 2:
            p_o = cfg.peuples[seat_o]
            som_open = (
                not obs.post_early_victory
                and cfg.nb_peuples_oniriques >= 1
                and obs.count_rooted_reves() == 0
            )
            for sl_i in range(2 * n):
                tid_i, st_li, _ = obs.lisiere_tile_info(sl_i)
                if st_li == LISIERE_CONSTRUCTED and SYNERGY_META[tid_i][1] == p_o:
                    fam_i = SYNERGY_META[tid_i][0]
                    o_gov_risk += 55.0 if (fam_i == FAMILLE_REVE and som_open) else 35.0
        # +25.0 : information privée sous paravent permettant à O de protéger son rayon en Étape 2
        return 25.0 - ext_danger - 40.0 - o_gov_risk

    # Score de garder `other_c` et de remettre `CARD_PATRON` dans le sac
    if ci in (CARD_SABOTAGE, CARD_ECAILLE):
        hand_val = 165.0
    elif 1 <= ci <= 2 * n:
        rm, mt = unpack_machine_card(ci)
        pos_m, _ = obs.machine_pos_status(rm, mt)
        red_m = obs.machine_effective_rouges(rm, mt)
        arbres_m = obs.parcel_arbres(rm, pos_m) if pos_m > 0 else 0
        # +25.0 : l'Oiseau choisira le dé le moins dangereux en 1.3 sur cette machine
        hand_val = (
            25.0
            - 25.0 * pos_m
            - 20.0 * red_m
            - (15.0 if mt == MACHINE_BULLDOZER else 0.0)
            - 8.0 * arbres_m
        )
    else:
        hand_val = 50.0

    table_tile_stake = 0.0
    if obs.mode >= 2 and p_case_b > 0.0:
        som_open = (
            not obs.post_early_victory
            and cfg.nb_peuples_oniriques >= 1
            and obs.count_rooted_reves() == 0
        )
        for sl_i in range(2 * n):
            tid_i, st_li, _ = obs.lisiere_tile_info(sl_i)
            if st_li == LISIERE_CONSTRUCTED:
                fam_i = SYNERGY_META[tid_i][0]
                table_tile_stake += 72.0 if (fam_i == FAMILLE_REVE and som_open) else 45.0
    # Si Cas B sort à l'ouverture, aucune machine supplémentaire n'est piochée (+50), mais toute la table est inspectée
    case_b_ev = p_case_b * (50.0 - table_tile_stake)
    return hand_val + case_b_ev


class _EconomieStore:
    last_b1_obs: ClassVar[PlayerObservation | None] = None
    last_b1_cfg: ClassVar[GameConfig | None] = None
    last_b1_laws: ClassVar[int] = 0


def _tiebreak(cfg: GameConfig, obs: PlayerObservation, opt_idx: int, salt: int = 0) -> int:
    return rand_u64(
        cfg.exp_seed,
        cfg.rep_id,
        SRC_BOT_TIEBREAK,
        obs.tour,
        obs.observer_seat,
        ((obs.step + salt) * 37 + opt_idx) & 0xFFFFFFFF,
    )


def count_active_laws_from_obs(obs: PlayerObservation, cfg: GameConfig) -> int:
    """Compte les Lois passives (`R7`, `R8`) actives sur le plateau uniquement depuis `obs` et `cfg`."""
    if obs.mode < 3:
        return 0
    if _EconomieStore.last_b1_obs is obs and _EconomieStore.last_b1_cfg is cfg:
        return _EconomieStore.last_b1_laws
    econ = get_economie_catalog()
    count = 0

    for t_obs in obs.piste_tactiques:
        if is_reve_code(t_obs.code) and t_obs.tile_id is not None:
            prof = cfg.profile_for_slot(t_obs.tile_id)
            if prof is not None:
                node = econ.get((t_obs.tile_id, prof)) or econ.get((t_obs.tile_id, "A"))
                if node is not None and node.is_law:
                    count += 1

    _EconomieStore.last_b1_obs = obs
    _EconomieStore.last_b1_cfg = cfg
    _EconomieStore.last_b1_laws = count
    return count


# ---------------------------------------------------------------------------
# Graphe dynamique B2 (`economie_bot` k=2 + Lookahead 5.1 -> 6.2)
# ---------------------------------------------------------------------------


def _compute_b2_resource_and_trigger_values(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> tuple[dict[str, float], tuple[float, ...]]:
    res_t, trig_t = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)
    return (
        {k: v * TREE_SCORE_UNIT for k, v in res_t.items()},
        tuple(v * TREE_SCORE_UNIT for v in trig_t),
    )


def _score_tile_construction_b2(
    obs: PlayerObservation,
    cfg: GameConfig,
    tile_id: str,
    res_val: dict[str, float],
    trig_vals: tuple[float, ...],
) -> float:
    inv = 1.0 / TREE_SCORE_UNIT
    res_t = {k: v * inv for k, v in res_val.items()}
    trig_t = tuple(v * inv for v in trig_vals)
    return score_tile_construction_trees(obs, cfg, tile_id, res_t, trig_t) * TREE_SCORE_UNIT


def _score_reve_activation(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    case_c: int,
    *,
    is_b2: bool,
    is_first_defender: bool = False,
) -> float:
    val_trees = score_reve_marginal_trees(
        obs, cfg, belief, case_c, is_held=False, is_first_defender=is_first_defender
    )
    scale = TREE_SCORE_UNIT if is_b2 else (0.78 * TREE_SCORE_UNIT)
    return val_trees * scale


# ---------------------------------------------------------------------------
# Fonctions de score de cibles Défenseurs pour B1 (k=1) et B2 (k=2)
# ---------------------------------------------------------------------------


def _score_target_b1_core(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    target: tuple[Any, ...],
    is_first_defender: bool,
) -> float:
    """Évaluation tactique 1-coup de B1 v7.0/v7.3 (le bruit novice est porté par le softmax `tau_b1`)."""
    kind = target[0]

    if kind == "FORET":
        _, r, p = target
        r_i, p_i = int(r), int(p)
        idx = r_i * MAX_P + (p_i - 1)
        defs = obs.parcel_defenseurs(r_i, p_i)
        ins = obs.parcel_insectes(r_i, p_i)
        cur_def = defs + ins
        raw_s_prob = belief.parcel_strike_prob[idx]
        if obs.parcel_piege(r_i, p_i) == PIEGE_ACTIF:
            s_prob = max(0.0, raw_s_prob - 0.95)
        else:
            s_prob = raw_s_prob
        c_prob = belief.parcel_charge_prob[idx] if belief.parcel_charge_prob else 0.0
        seuil_e = belief.parcel_expected_seuil[idx]
        arbres = obs.parcel_arbres(r_i, p_i)
        souches = obs.parcel_souches(r_i, p_i)

        score = 95.0
        if obs.mode >= 2 and defs == 0 and obs.parcel_has_nid(r_i, p_i):
            score += 470.0
        if s_prob > 0.08 and cur_def < seuil_e:
            gap = seuil_e - cur_def
            reach_mult = 1.0 if gap <= 1.25 else (0.58 if gap <= 2.25 else 0.25)
            tree_weight = 1.10 if arbres >= 2 else (0.95 if arbres == 1 else 0.35)
            urgency = 600.0 * min(1.6, s_prob) * reach_mult * tree_weight
            if (
                c_prob > 0.08
                and gap <= 1.25
                and not is_systematic_charge_mode(cfg.charge_mode)
            ):
                urgency += min(1.2, c_prob) * (75.0 if obs.tour <= 4 else 30.0)
            if arbres <= 1 and (belief.parcel_bulldo_prob[idx] > 0.15 or souches == 0):
                urgency += 150.0 * min(1.2, s_prob)
            eveil_b1 = (
                not obs.post_early_victory
                and cfg.nb_animaux_sauvages >= 1
                and (
                    (1 <= obs.tour <= 7 and obs.count_rooted_gardiens() >= cfg.nb_animaux_sauvages + 1)
                    if is_eveil_rooted_mode(cfg.early_end_mode)
                    else (
                        5 <= obs.tour <= 7
                        and obs.count_gardiens_on_track() >= cfg.nb_animaux_sauvages + 1
                    )
                )
            )
            if eveil_b1 and gap <= 1.25:
                urgency *= 1.45
            if (
                cfg.patron_enabled
                and obs.mode >= 2
                and arbres >= 1
                and gap <= 1.25
                and len(belief.ray_inspection_prob) > r_i
                and belief.ray_inspection_prob[r_i] >= 0.12
            ):
                p_r_code = cfg.peuples[r_i]
                gov_act = sum(
                    1
                    for sl_q in range(2 * obs.n_players)
                    if obs.lisiere_tile_info(sl_q)[1] == LISIERE_CONSTRUCTED
                    and SYNERGY_META[cfg.lisiere_slots[sl_q]][1] == p_r_code
                )
                if gov_act > 0:
                    urgency += 115.0 * belief.ray_inspection_prob[r_i] * gov_act
            if r_i == obs.observer_seat:
                urgency += 40.0
            score += urgency
        # Bonus Piège d'accalmie B1
        elif (
            obs.tour <= 7
            and not obs.ray_has_personal_trap(r_i)
            and raw_s_prob < 0.12
            and defs == 1
        ):
            m_here = any(
                obs.machine_pos_status(r_i, mt)[0] == p_i
                and obs.machine_pos_status(r_i, mt)[1] != MACHINE_STATUS_RETIRED
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            if not m_here:
                score += 185.0
        return score

    if kind == "LISIERE":
        _, slot_idx = target
        s_idx = int(slot_idx)
        if obs.mode < 2 or s_idx >= 2 * obs.n_players:
            return 0.0
        tile_id, st_l, constructors = obs.lisiere_tile_info(s_idx)
        if st_l == LISIERE_CONSTRUCTED:
            if not obs.can_recall_lisiere_slot(s_idx):
                return 0.0
            return (
                score_lisiere_marginal_trees(obs, cfg, belief, s_idx, is_held=False)
                * 0.90
                * TREE_SCORE_UNIT
            )
        if st_l != LISIERE_UNCONSTRUCTED:
            return 0.0
        fam, _, _ = SYNERGY_META[tile_id]
        reves_built = sum(1 for t in obs.piste_tactiques if is_reve_code(t.code))
        if fam == FAMILLE_REVE:
            som_ok = (
                (obs.count_rooted_reves() < cfg.sommeil_required_reves())
                if is_v7_4_early_end_mode(cfg.early_end_mode)
                else (cfg.early_end_mode != EARLY_END_V7_3 or obs.count_rooted_reves() == 0)
            )
            fam_bonus = (
                95.0
                if (not obs.post_early_victory and som_ok and (is_tile_text_active(cfg, tile_id) or reves_built < max(2, cfg.total_reves_partie)))
                else 35.0
            )
        elif fam == FAMILLE_CROISSANCE:
            fam_bonus = 85.0
        else:
            g_prog = (
                (obs.count_gardiens_on_track() + obs.count_rooted_gardiens())
                if is_eveil_rooted_mode(cfg.early_end_mode)
                else obs.count_gardiens_on_track()
            )
            fam_bonus = 80.0 if (not obs.post_early_victory and g_prog < cfg.nb_animaux_sauvages + 1) else 60.0
        if constructors == 1:
            return 610.0 + fam_bonus
        if belief.drew_sabotage_or_none and obs.tour <= 7:
            return 525.0 + fam_bonus
        return 255.0 + fam_bonus

    if kind == "DEPOT":
        return (
            score_depot_marginal_trees(
                obs, cfg, belief, is_held=False, is_first_defender=is_first_defender
            )
            * 0.85
            * TREE_SCORE_UNIT
        )

    if kind == "REVE_ACTIVATION":
        return _score_reve_activation(
            obs, cfg, belief, int(target[1]), is_b2=False, is_first_defender=is_first_defender
        )

    return 0.0


class _B1TargetScorer:
    """Évaluateur B1 (Découverte) avec sélection softmax déterministe calibrable `softmax_tau`."""

    def __init__(self, softmax_tau: float = DEFAULT_TAU_B1) -> None:
        self.softmax_tau = max(0.0, float(softmax_tau))

    def __call__(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        target: tuple[Any, ...],
        is_first_defender: bool,
    ) -> float:
        return _score_target_b1_core(obs, cfg, belief, target, is_first_defender)


def make_b1_scorer(tau_b1: float = DEFAULT_TAU_B1) -> _B1TargetScorer:
    return _B1TargetScorer(softmax_tau=tau_b1)


score_target_b1 = _B1TargetScorer(softmax_tau=DEFAULT_TAU_B1)


def _score_target_b2_core(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    target: tuple[Any, ...],
    *,
    is_held: bool = False,
    is_first_defender: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
) -> float:
    return (
        score_target_b2_trees(
            obs,
            cfg,
            belief,
            target,
            is_held=is_held,
            is_first_defender=is_first_defender,
            weights=weights,
            infer_ally_signals=infer_ally_signals,
            emit_private_signals=emit_private_signals,
        )
        * TREE_SCORE_UNIT
    )


class _B2TargetScorer:
    """Évaluateur B2 unifié en équivalent-arbres (`B2Weights` < 100 paramètres)."""

    retreat_orphans: bool = True

    def __init__(
        self,
        weights: B2Weights = DEFAULT_B2_WEIGHTS,
        *,
        infer_ally_signals: bool = True,
        emit_private_signals: bool = True,
        retreat_orphans: bool = True,
    ) -> None:
        self.weights = weights
        self.infer_ally_signals = infer_ally_signals
        self.emit_private_signals = emit_private_signals
        self.retreat_orphans = retreat_orphans

    def __call__(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        target: tuple[Any, ...],
        is_first_defender: bool,
    ) -> float:
        return _score_target_b2_core(
            obs,
            cfg,
            belief,
            target,
            is_held=False,
            is_first_defender=is_first_defender,
            weights=self.weights,
            infer_ally_signals=self.infer_ally_signals,
            emit_private_signals=self.emit_private_signals,
        )

    def held_score(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        cur_spot: tuple[Any, ...],
    ) -> float:
        return _score_target_b2_core(
            obs,
            cfg,
            belief,
            cur_spot,
            is_held=True,
            is_first_defender=False,
            weights=self.weights,
            infer_ally_signals=self.infer_ally_signals,
            emit_private_signals=self.emit_private_signals,
        )


def make_b2_scorer(
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    *,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
    retreat_orphans: bool = True,
) -> _B2TargetScorer:
    return _B2TargetScorer(
        weights=weights,
        infer_ally_signals=infer_ally_signals,
        emit_private_signals=emit_private_signals,
        retreat_orphans=retreat_orphans,
    )


score_target_b2 = _B2TargetScorer()


# ---------------------------------------------------------------------------
# Politique complète hors Étape 2 (Étapes 3, 4, 5, 6 et Effets des 30 tuiles v7.0)
# ---------------------------------------------------------------------------


def _parcel_value_for_defense(
    obs: PlayerObservation,
    belief: BeliefSummary,
    r: int,
    p: int,
    *,
    extra_def: int = 0,
    is_trap: bool = False,
) -> float:
    idx = r * MAX_P + (p - 1)
    arbres = obs.parcel_arbres(r, p)
    souches = obs.parcel_souches(r, p)
    defs = obs.parcel_defenseurs(r, p)
    ins = obs.parcel_insectes(r, p)
    seuil = belief.parcel_expected_seuil[idx]
    s_prob = max(0.35, belief.parcel_strike_prob[idx])
    has_trap = obs.parcel_piege(r, p) == PIEGE_ACTIF
    bulldo_p = belief.parcel_bulldo_prob[idx]

    sc = s_prob * (arbres * 55.0 + souches * (30.0 if bulldo_p >= 0.35 else 12.0))
    if obs.parcel_has_nid(r, p):
        sc += 65.0
    duel_st, duel_r, duel_p = obs.duel_state
    if duel_st != 0 and duel_r == r and duel_p == p:
        sc += 110.0 if duel_st == 1 else 60.0
    if is_trap:
        if has_trap:
            sc -= 260.0
        if defs + ins < seuil:
            sc += 240.0 + (95.0 if bulldo_p >= 0.35 and arbres <= 1 else 0.0)
        else:
            ins_saved = min(ins, max(0, int(seuil) - defs))
            sc += 40.0 + ins_saved * 65.0
    else:
        if has_trap:
            sc -= 180.0
        elif defs + ins < seuil:
            if defs + ins + extra_def >= seuil:
                sc += 340.0
            else:
                sc += 140.0
        else:
            sc += 10.0
    return sc


def _machine_danger_score(
    obs: PlayerObservation,
    cfg: GameConfig,
    rm: int,
    mt: int,
    *,
    prefer_assaut_flip: bool = False,
    prefer_near_ratissage: bool = False,
) -> float:
    m_obs = obs.machines[rm * 2 + mt]
    pos = m_obs.position
    st = m_obs.status
    if st == MACHINE_STATUS_RETIRED or pos <= 0:
        return -100.0
    sc = 80.0 + pos * 38.0 + m_obs.rouges * 52.0 - m_obs.bleus * 12.0
    if mt == MACHINE_ABATTEUSE:
        sc += 35.0
    if st == MACHINE_STATUS_RATISSAGE:
        sc += 190.0 if prefer_assaut_flip else 110.0
    if prefer_near_ratissage and st == MACHINE_STATUS_NORMAL and pos >= cfg.p_max - 1:
        sc += 250.0
    if prefer_assaut_flip:
        card_c = machine_card_code(rm, mt)
        for s in obs.iter_hand_seats():
            h = obs.hand_of(s)
            if h.card == card_c:
                rk = (
                    h.bound_tactique
                    if (h.bound_tactique and is_tactique_code(h.bound_tactique))
                    else (h.lecture_m or 0)
                )
                if 1 <= rk <= TRACK_LEN:
                    is_chg = is_tactique_charge(rk, obs.tour) or is_r8_charge_at_rank_obs(
                        obs, cfg, rk
                    )
                    sc += 45.0 if is_chg else 155.0
                    if cfg.tactique_spec(rk).avancee > 0:
                        sc += 35.0
                break
    return sc


def _seat_machine_danger(obs: PlayerObservation, cfg: GameConfig, seat_id: int) -> float:
    h = obs.hand_of(seat_id)
    if h.card is not None and 1 <= h.card <= 2 * obs.n_players:
        rm, mt = unpack_machine_card(h.card)
        return _machine_danger_score(obs, cfg, rm, mt)
    return 50.0


def _is_ray_inspected_open_obs(obs: PlayerObservation, cfg: GameConfig, ray: int) -> bool:
    """Vrai si `ray` est inspecté par Le Patron ce tour-ci (paravents ouverts) et gouverne >= 1 tuile active."""
    if not (cfg.patron_enabled and obs.paravents_ouverts and obs.mode >= 2):
        return False
    p_case = obs.patron_case_this_turn
    inspected = p_case == PATRON_CASE_GENERAL or (
        p_case == PATRON_CASE_TARGETED and obs.patron_drawer_seat == ray
    )
    if not inspected:
        return False
    ray_p = cfg.peuples[ray]
    for sl_i in range(2 * obs.n_players):
        tid_i, st_i, _ = obs.lisiere_tile_info(sl_i)
        if st_i == LISIERE_CONSTRUCTED and SYNERGY_META[tid_i][1] == ray_p:
            return True
    return False


def _exact_open_turn_parcel_need(
    obs: PlayerObservation,
    cfg: GameConfig,
    r: int,
    p: int,
    *,
    extra_add: int = 1,
) -> tuple[bool, int, float]:
    """Évalue à paravents ouverts le besoin exact de renfort sur `(r, p)` pour les attaques de CE tour.

    Retourne `(will_strike, gap_needed, value_if_parried)` où `gap_needed` est le manque minimal
    pour parer au moins une frappe non couverte (`0` si déjà parée/piégée ou 0 frappe).
    """
    if obs.is_route(r, p) or obs.parcel_piege(r, p) == PIEGE_ACTIF:
        return (False, 0, 0.0)
    arbres = obs.parcel_arbres(r, p)
    souches = obs.parcel_souches(r, p)
    cur_def = obs.parcel_defenseurs(r, p) + obs.parcel_insectes(r, p)
    n = obs.n_players
    strikes: list[tuple[int, int]] = []  # (m_type, seuil)

    # 1. Machines en Ratissage sur (r, p)
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos_m, st_m = obs.machine_pos_status(r, mt)
        if st_m == MACHINE_STATUS_RATISSAGE and pos_m == p and not obs.machine_is_etouffee(r, mt):
            eff_red = obs.machine_effective_rouges(r, mt)
            bleus = obs.machines[r * 2 + mt].bleus
            seuil = max(1, cfg.seuil_base_parcel(p) + eff_red - bleus)
            strikes.append((mt, seuil))

    # 2. Machines mobiles actives en main frappant (r, p) ce tour
    if obs.paravents_ouverts:
        seen_m: set[int] = set()
        for s_h in obs.iter_hand_seats():
            hh = obs.hand_of(s_h)
            if hh.card is None or not (1 <= hh.card <= 2 * n):
                continue
            rm, mt = unpack_machine_card(hh.card)
            if rm != r or mt in seen_m:
                continue
            if obs.machine_is_etouffee(rm, mt) or obs.machine_has_alteration(rm, mt):
                continue
            pos_m, st_m = obs.machine_pos_status(rm, mt)
            if st_m != MACHINE_STATUS_NORMAL or pos_m <= 0:
                continue
            rk = (
                hh.bound_tactique
                if (hh.bound_tactique is not None and is_tactique_code(hh.bound_tactique))
                else (hh.lecture_m or 0)
            )
            if not (1 <= rk <= TRACK_LEN):
                continue
            # Si le rang porte un Rêve qui a encore des Défenseurs d'activation en 3.2, la frappe peut être étouffée
            if obs.step <= STEP_3_2_REVEAL and obs.reve_at_case(rk) > 0 and obs.reve_activation_defenders(rk) >= 1:
                continue
            if p not in resolve_tactique_targets_obs(obs, cfg, rm, pos_m, rk):
                continue
            seen_m.add(mt)
            is_chg = is_tactique_charge(rk, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, rk)
            eff_red = 0 if is_chg else obs.machine_effective_rouges(rm, mt)
            bleus = (
                0
                if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode))
                else obs.machines[rm * 2 + mt].bleus
            )
            seuil = max(1, cfg.seuil_base_parcel(p) + eff_red - bleus + cfg.tactique_spec(rk).mod_seuil)
            strikes.append((mt, seuil))

    if not strikes:
        return (False, 0, 0.0)

    best_gap = 99
    best_val = 0.0
    patron_insp = _is_ray_inspected_open_obs(obs, cfg, r) and arbres >= 1
    eveil_live = (
        not obs.post_early_victory
        and not obs.tour_marker_tilted
        and obs.is_eveil_gardiens_victory()
    )
    for mt, seuil in strikes:
        gap = seuil - cur_def
        if gap <= 0:
            continue
        if mt == MACHINE_ABATTEUSE:
            trees_saved = float(arbres)
            route_risk = 0.0
        else:
            trees_saved = float(min(1, arbres))
            route_risk = 240.0 if (arbres <= 1 and (arbres + souches) >= 1) else 0.0
        val = 160.0 + trees_saved * 155.0 + route_risk
        if patron_insp:
            val += 280.0
        if eveil_live:
            val += 240.0
        if obs.parcel_has_nid(r, p):
            val += 75.0
        if gap <= extra_add:
            val += 220.0
        if gap < best_gap or (gap == best_gap and val > best_val):
            best_gap = gap
            best_val = val

    if best_gap >= 99:
        return (True, 0, 0.0)
    return (True, best_gap, best_val)


def _score_effect_option(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    decision: DecisionRequest,
    opt: Any,
    *,
    is_b2: bool,
) -> float:
    """Évalue une option de `DEC_EFFET_TUILE` (Canon v7.0..v7.4 — 30 tuiles + Déviation Bug) sur `obs`."""
    kind_hint = str(decision.context.get("effect_kind", ""))
    n = obs.n_players
    is_v74_som = is_v7_4_early_end_mode(cfg.early_end_mode)
    v74_som_open = (
        is_v74_som
        and not obs.post_early_victory
        and cfg.nb_peuples_oniriques >= 1
        and obs.count_rooted_reves() < cfg.sommeil_required_reves()
        and obs.tour <= 6
    )

    if opt in ("PASSER", "RESTER"):
        if kind_hint == "M4_RELEVER_DEF":
            # Préserver les 2 Insectes sur M4 pour la surproduction si aucun levage utile n'est disponible
            r_m4 = int(decision.context.get("ray", -1))
            p_m4 = int(decision.context.get("p", -1))
            if r_m4 < 0:
                for rq in range(n):
                    for pq in range(1, cfg.p_max + 1):
                        if obs.parcel_nid_num(rq, pq) == 4:
                            r_m4, p_m4 = rq, pq
                            break
            m4_ins = obs.parcel_insectes(r_m4, p_m4) if (r_m4 >= 0 and p_m4 >= 1) else 0
            return 250.0 if (obs.tour <= 6 and m4_ins <= 2) else 95.0
        if kind_hint in ("G3_MOVE_DEF", "G11_PICK_DEF", "G15_PICK_SRC", "M3_MOVE_NID", "R5_JUMP_RANK"):
            return 130.0
        return 30.0

    # --- Déviation Synaptique 3.2 (Essaim v7.0) ---
    if (
        isinstance(opt, str)
        and opt in ("M_MOINS_1", "M_PLUS_1")
        and kind_hint == "BUG_DEVIATION_SYNAPTIQUE_3_2"
    ):
        old_m = int(decision.context.get("case", 1))
        target_s = int(decision.context.get("target_seat", obs.observer_seat))
        d_m = -1 if opt == "M_MOINS_1" else 1
        new_m = max(1, min(6, old_m + d_m))
        old_c, _ = obs.tactique_code_bugs(old_m - 1)
        new_c, _ = obs.tactique_code_bugs(new_m - 1)
        eff_r = 1
        rt_tgt = -1
        mtt_tgt = -1
        h_tgt = obs.hand_of(target_s)
        if h_tgt.card is not None and 1 <= h_tgt.card <= 2 * n:
            rt_tgt, mtt_tgt = unpack_machine_card(h_tgt.card)
            eff_r = obs.machine_effective_rouges(rt_tgt, mtt_tgt)
        trig_ins_b = 140.0 if (is_b2 and obs.gardien_upright_at_case(TRIG_INSECTE)) else 0.0
        if is_reve_code(new_c) and not is_reve_code(old_c):
            has_def_new = obs.reve_activation_defenders(new_m) >= 1
            return (780.0 if has_def_new else 180.0) + trig_ins_b
        if is_reve_code(old_c) and not is_reve_code(new_c):
            return -220.0
        if rt_tgt >= 0:
            d_old = _atomic_rank_danger(obs, cfg, rt_tgt, mtt_tgt, old_m)
            d_new = _atomic_rank_danger(obs, cfg, rt_tgt, mtt_tgt, new_m)
            patron_mult = 1.45 if _is_ray_inspected_open_obs(obs, cfg, rt_tgt) else 1.0
            return 25.0 + (d_old - d_new) * 2.4 * patron_mult + trig_ins_b
        d_old = _tactique_danger(old_m, obs.tour, eff_r, cfg=cfg)
        d_new = _tactique_danger(new_m, obs.tour, eff_r, cfg=cfg)
        return 35.0 + (d_old - d_new) * 4.0 + trig_ins_b

    # --- G1..G15 (Gardiens v7.0) ---
    if kind_hint in ("G1_CROC_RAY", "G5_CROC", "G9_CROC_RAY", "G10_CROC", "M2_POSE_CROC"):
        if isinstance(opt, tuple) and len(opt) == 3 and opt[0] == "CROC":
            return 260.0 + _parcel_value_for_defense(obs, belief, int(opt[1]), int(opt[2]), is_trap=True)
        if isinstance(opt, tuple) and len(opt) == 2:
            r_c, p_c = int(opt[0]), int(opt[1])
            _, gap_c, val_c = _exact_open_turn_parcel_need(obs, cfg, r_c, p_c, extra_add=99)
            open_b = val_c * 0.85 if (obs.paravents_ouverts and gap_c > 0) else 0.0
            return 260.0 + open_b + _parcel_value_for_defense(obs, belief, r_c, p_c, is_trap=True)
        return 220.0

    if kind_hint == "G3_MOVE_DEF" and isinstance(opt, tuple) and len(opt) >= 4:
        s_src, d_src, dst_r, dst_p = int(opt[0]), int(opt[1]), int(opt[2]), int(opt[3])
        src_pen = 0.0
        k_src, r_src, p_src, _ = obs.player_def_loc_public(s_src, d_src)
        if k_src == "FORET":
            src_pen = _parcel_value_for_defense(obs, belief, r_src, p_src, extra_def=0) * 0.55
        return 115.0 + _parcel_value_for_defense(obs, belief, dst_r, dst_p, extra_def=1) - src_pen

    if kind_hint == "G4_CHOOSE_MODE":
        if opt == "FLIP_DUEL_BOTH":
            has_other_tilted = any(
                g_sl.gardien_num not in (0, 4) and g_sl.tilted for g_sl in obs.piste_gardiens
            )
            has_couche = any(
                obs.player_def_loc_public(s_q, d_q)[3]
                and obs.player_def_loc_public(s_q, d_q)[0]
                in ("FORET", "WAITING", "REVE_ACTIVATION", "REVE_ACTIVATION_CONSUMED")
                for s_q in range(n)
                for d_q in (0, 1)
            )
            return 620.0 if (has_other_tilted and has_couche) else 190.0
        if opt == "REDRESSER":
            return 420.0
        if opt == "RELEVER":
            return 340.0
        return 250.0

    if kind_hint == "G4_REDRESSER" and isinstance(opt, int):
        g_sl = obs.piste_gardiens[opt - 1]
        return 350.0 + (120.0 if g_sl.gardien_num in (1, 2, 5, 6, 8, 9, 10) else 40.0)

    if kind_hint == "G4_RELEVER":
        if isinstance(opt, tuple) and len(opt) == 4:
            r_l, p_l = int(opt[2]), int(opt[3])
            _, gap_l, val_l = _exact_open_turn_parcel_need(obs, cfg, r_l, p_l, extra_add=1)
            open_b = val_l * 0.75 if (obs.paravents_ouverts and gap_l > 0) else 0.0
            return 220.0 + open_b + _parcel_value_for_defense(obs, belief, r_l, p_l, extra_def=1)
        return 260.0

    if kind_hint == "M4_RELEVER_DEF":
        if isinstance(opt, tuple) and len(opt) == 4:
            s_d, d_d, dr, dp = int(opt[0]), int(opt[1]), int(opt[2]), int(opt[3])
            # 1. Bonus synergie Humains-Insectes : relever le Chant couché sur un Rêve le fait glisser d'1 rang !
            chant_slide_b = 0.0
            seat_h = cfg.seat_of_peuple("H")
            if seat_h is not None and s_d == seat_h and obs.humain_chaman_archetype(d_d) == CHAMAN_CHANT:
                k_d, rev_c, _, _ = obs.player_def_loc_public(s_d, d_d)
                if k_d == "REVE_ACTIVATION_CONSUMED" and 2 <= rev_c <= TRACK_LEN and obs.reve_at_case(rev_c - 1) == 0:
                    if v74_som_open:
                        chant_slide_b = 560.0 if rev_c == 2 else 360.0
                    elif not obs.post_early_victory:
                        chant_slide_b = 260.0
            # 2. Besoin exact de parade sur (dr, dp) à l'Étape 4.2 (paravents ouverts !)
            will_s, gap_m4, val_m4 = _exact_open_turn_parcel_need(obs, cfg, dr, dp, extra_add=1)
            if will_s and gap_m4 == 1:
                parry_b = 420.0 + val_m4
            elif will_s and gap_m4 == 2:
                parry_b = 260.0 + 0.45 * val_m4
            else:
                # Utilité secondaire : compléter un Piège d'accalmie sur (dr, dp)
                accalmie_b = 0.0
                if (
                    obs.tour <= 7
                    and not obs.ray_has_personal_trap(dr)
                    and obs.parcel_defenseurs(dr, dp) == 1
                    and not any(
                        obs.machine_pos_status(dr, mt)[0] == dp
                        and obs.machine_pos_status(dr, mt)[1] != MACHINE_STATUS_RETIRED
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    )
                ):
                    accalmie_b = 210.0
                parry_b = accalmie_b + 0.15 * obs.parcel_arbres(dr, dp) * 20.0
            return 140.0 + chant_slide_b + parry_b
        return 180.0

    if kind_hint == "G6_COOL_OR_BACK" and isinstance(opt, tuple) and len(opt) >= 3:
        mk = str(opt[0])
        rm, mt = int(opt[1]), int(opt[2])
        if mk in ("REFROIDIR", "COOL"):
            etouffe_bonus = 260.0 if obs.machines[rm * 2 + mt].bleus >= 1 else 0.0
            return 280.0 + etouffe_bonus + _machine_danger_score(obs, cfg, rm, mt, prefer_assaut_flip=True)
        return 260.0 + _machine_danger_score(obs, cfg, rm, mt, prefer_near_ratissage=True)

    if kind_hint == "G7_GUARD_ROUTE" and isinstance(opt, tuple) and len(opt) >= 5:
        d_kind = str(opt[2])
        r_b, p_b = int(opt[3]), int(opt[4])
        if d_kind == "FORET":
            return 160.0 + _parcel_value_for_defense(obs, belief, r_b, p_b, extra_def=1)
        cross_bonus = 0.0
        for s_q in obs.iter_hand_seats():
            h_q = obs.hand_of(s_q)
            if h_q.card is None or not (1 <= h_q.card <= 2 * n):
                continue
            r_q, mt_q = unpack_machine_card(h_q.card)
            if r_q != r_b:
                continue
            pos_q, st_q = obs.machine_pos_status(r_q, mt_q)
            rk_q = (
                h_q.bound_tactique
                if (h_q.bound_tactique and is_tactique_code(h_q.bound_tactique))
                else (h_q.lecture_m or 0)
            )
            if st_q == MACHINE_STATUS_NORMAL and pos_q > 0 and 1 <= rk_q <= TRACK_LEN:
                for tp_q in resolve_tactique_targets_obs(obs, cfg, r_q, pos_q, rk_q):
                    lo_p, hi_p = (pos_q, tp_q) if pos_q < tp_q else (tp_q, pos_q)
                    if lo_p < p_b < hi_p:
                        cross_bonus += 320.0
        return 240.0 + cross_bonus + p_b * 18.0

    if kind_hint == "G7_DUEL_MOVE" and isinstance(opt, tuple) and len(opt) == 2:
        return 250.0 + _parcel_value_for_defense(obs, belief, int(opt[0]), int(opt[1]), extra_def=1)

    if kind_hint in ("G8_SLIDE_REVE", "R2_SLIDE_REVE", "R8_SLIDE_REVE"):
        src_idx = int(opt) if isinstance(opt, int) else 1
        dst_rk_1_6 = max(1, src_idx)
        r1_bonus = 240.0 if (v74_som_open and dst_rk_1_6 == 1) else 0.0
        return 380.0 + r1_bonus + (TRACK_LEN - dst_rk_1_6) * 28.0

    if kind_hint in ("G8_DUEL_ME", "G8_ALTER_RAY", "G9_COOL", "G9_RECUL", "G10_BLUE_OR_ALTER"):
        if isinstance(opt, tuple) and len(opt) >= 3 and isinstance(opt[0], str):
            mk = opt[0]
            if mk == "DUEL":
                return 260.0 + _parcel_value_for_defense(obs, belief, int(opt[1]), int(opt[2]), extra_def=1)
            if mk in ("ALTER", "ALTERER"):
                return 390.0 + _machine_danger_score(obs, cfg, int(opt[1]), int(opt[2]))
            return 320.0 + _machine_danger_score(obs, cfg, int(opt[1]), int(opt[2]), prefer_assaut_flip=True)
        if isinstance(opt, tuple) and len(opt) == 2:
            r_opt = int(opt[0])
            mt_opt = int(opt[1])
            if kind_hint == "G8_DUEL_ME":
                return 260.0 + _parcel_value_for_defense(obs, belief, r_opt, mt_opt, extra_def=1)
            alter_bonus = 0.0
            if (
                kind_hint == "G10_BLUE_OR_ALTER"
                and obs.machines[r_opt * 2 + mt_opt].status == MACHINE_STATUS_NORMAL
                and obs.machines[r_opt * 2 + mt_opt].bleus >= 1
                and not obs.machine_has_alteration(r_opt, mt_opt)
            ):
                alter_bonus = 160.0
            return (
                340.0
                + alter_bonus
                + _machine_danger_score(
                    obs, cfg, r_opt, mt_opt, prefer_assaut_flip=(kind_hint == "G9_COOL")
                )
            )
        return 280.0

    if kind_hint == "G11_PICK_DEF":
        if isinstance(opt, tuple) and len(opt) == 2:
            k_d, r_d, p_d, _ = obs.player_def_loc_public(int(opt[0]), int(opt[1]))
            if k_d == "WAITING":
                return 340.0
            if k_d == "FORET":
                return 235.0 - _parcel_value_for_defense(obs, belief, r_d, p_d, extra_def=0) * 0.6
        return 240.0
    if kind_hint == "G11_PICK_DST" and isinstance(opt, tuple):
        if len(opt) == 3 and opt[0] == "FORET":
            return 220.0 + _parcel_value_for_defense(obs, belief, int(opt[1]), int(opt[2]), extra_def=1)
        if len(opt) == 2 and opt[0] == "REVE":
            return 260.0 + 180.0 * belief.reve_open_prob_by_rank[int(opt[1]) - 1]
        return 200.0

    if kind_hint == "G12_MOVE_TO_DISCARDED":
        if isinstance(opt, int):
            seat_m = opt
            dst_rk = obs.discarded_die_of(seat_m)
        elif isinstance(opt, tuple) and len(opt) >= 2:
            seat_m = int(opt[0])
            dst_rk = int(opt[1])
        else:
            return 10.0
        if dst_rk is None or not (1 <= dst_rk <= TRACK_LEN):
            return 10.0
        h_m = obs.hand_of(seat_m)
        if h_m.card is not None and 1 <= h_m.card <= 2 * n:
            r_m, mt_m = unpack_machine_card(h_m.card)
            old_rk = (
                h_m.bound_tactique
                if (h_m.bound_tactique is not None and is_tactique_code(h_m.bound_tactique))
                else (h_m.lecture_m or 0)
            )
            d_old = _atomic_rank_danger(obs, cfg, r_m, mt_m, old_rk)
            d_new = _atomic_rank_danger(obs, cfg, r_m, mt_m, dst_rk)
            reve_b = 0.0
            if obs.reve_at_case(dst_rk) > 0:
                if obs.reve_activation_defenders(dst_rk) >= 1 and obs.step <= STEP_3_2_REVEAL:
                    reve_b = 260.0
                elif obs.reve_activation_defenders(dst_rk) == 0 and not obs.machine_has_alteration(
                    r_m, mt_m
                ):
                    reve_b = 240.0
            return 30.0 + (d_old - d_new) * 2.5 + reve_b
        return 20.0

    if kind_hint == "G13_DEPOT_OR_PARCEL":
        if opt == "DEPOT" or (isinstance(opt, tuple) and len(opt) >= 1 and opt[0] == "DEPOT"):
            if obs.depot_sabotage_stock <= 0 or obs.tour >= 8:
                return 40.0
            no_reptiles = cfg.seat_of_peuple("R") is None
            sab_tot = (
                obs.sabotage_deck_count
                + obs.sabotage_pending_count
                + obs.ecaille_deck_count
                + obs.ecaille_pending_count
            )
            total_rouges = sum(
                m_o.rouges
                for m_o in obs.machines
                if m_o.status != MACHINE_STATUS_RETIRED and m_o.position > 0
            )
            rem_t = max(0, 8 - obs.tour)
            sc_dep = 530.0 if obs.depot_total_occupancy == 1 else 420.0
            if no_reptiles and obs.tour <= 5:
                sc_dep += 185.0
            elif no_reptiles and obs.tour == 6:
                sc_dep += 95.0
            if sab_tot <= 2 and obs.tour <= 5:
                sc_dep += 105.0
            if obs.tour <= 6:
                sc_dep += 32.0 * min(4, total_rouges) + 28.0 * min(4, rem_t)
            elif obs.tour == 7 and obs.depot_total_occupancy == 0:
                sc_dep -= 150.0
            if is_systematic_charge_mode(cfg.charge_mode) and obs.tour <= 5:
                sc_dep += 65.0
            return sc_dep

        if isinstance(opt, tuple) and len(opt) >= 3 and opt[0] == "PARCEL":
            r_p, p_p = int(opt[1]), int(opt[2])
            carry_d = bool(opt[3]) if len(opt) >= 4 else False
            will_s, gap_p, val_p = _exact_open_turn_parcel_need(obs, cfg, r_p, p_p, extra_add=1)
            if obs.paravents_ouverts and will_s and gap_p == 1:
                sc_p = 440.0 + val_p
            elif obs.paravents_ouverts and will_s and gap_p == 2:
                sc_p = 260.0 + 0.45 * val_p
            else:
                # Pas de parade immédiate critique : utilité de stock / palier Nid / M2 accalmie
                d_ins_p = obs.parcel_insectes(r_p, p_p)
                nid_here = obs.parcel_nid_num(r_p, p_p)
                sc_p = 180.0 + obs.parcel_arbres(r_p, p_p) * 28.0
                if nid_here > 0 and d_ins_p < 2 and obs.tour <= 6:
                    sc_p += 240.0
                elif (
                    nid_here == 2
                    and not obs.ray_has_personal_trap(r_p)
                    and (obs.parcel_defenseurs(r_p, p_p) + d_ins_p) < 2
                ):
                    sc_p += 270.0
                elif d_ins_p < 2 and any(
                    obs.machine_pos_status(r_p, mt)[1] != MACHINE_STATUS_RETIRED
                    and abs(obs.machine_pos_status(r_p, mt)[0] - p_p) <= 1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    sc_p += 155.0
            duel_adj = (
                45.0
                if (carry_d and (will_s or belief.parcel_strike_prob[r_p * MAX_P + (p_p - 1)] >= 0.30))
                else (-15.0 if carry_d else 0.0)
            )
            return sc_p + duel_adj
        if isinstance(opt, tuple) and len(opt) == 2:
            r_p, p_p = int(opt[0]), int(opt[1])
            _, gap_p, val_p = _exact_open_turn_parcel_need(obs, cfg, r_p, p_p, extra_add=1)
            return (440.0 + val_p) if (obs.paravents_ouverts and gap_p == 1) else (220.0 + obs.parcel_arbres(r_p, p_p) * 35.0)
        return 200.0

    if kind_hint == "G14_CROC_NID_INS":
        if isinstance(opt, tuple) and len(opt) == 3 and opt[0] == "CROC":
            r_c, p_c = int(opt[1]), int(opt[2])
            _, gap_c, val_c = _exact_open_turn_parcel_need(obs, cfg, r_c, p_c, extra_add=99)
            open_b = val_c * 0.85 if (obs.paravents_ouverts and gap_c > 0) else 0.0
            return 290.0 + open_b + _parcel_value_for_defense(obs, belief, r_c, p_c, is_trap=True)
        if isinstance(opt, tuple) and len(opt) == 3 and opt[0] == "INS":
            return 250.0 + _parcel_value_for_defense(obs, belief, int(opt[1]), int(opt[2]), extra_def=1)
        if isinstance(opt, tuple) and len(opt) == 2:
            r_c, p_c = int(opt[0]), int(opt[1])
            _, gap_c, val_c = _exact_open_turn_parcel_need(obs, cfg, r_c, p_c, extra_add=99)
            open_b = val_c * 0.85 if (obs.paravents_ouverts and gap_c > 0) else 0.0
            return 270.0 + open_b + _parcel_value_for_defense(obs, belief, r_c, p_c, is_trap=True)
        return 240.0

    if kind_hint == "G15_PICK_SRC":
        if isinstance(opt, tuple) and len(opt) >= 1:
            if opt[0] == "RESERVE":
                return 520.0
            if opt[0] == "BUG" and len(opt) >= 2:
                c_b = int(opt[1])
                _, bugs_c = obs.tactique_code_bugs(c_b - 1)
                total_bugs = sum(obs.tactique_code_bugs(ci)[1] for ci in range(TRACK_LEN))
                if bugs_c >= 2 or obs.tour >= 7:
                    return 410.0
                if total_bugs >= 2:
                    return 330.0
                return 235.0
            if opt[0] == "PARCEL" and len(opt) >= 3:
                rs, ps = int(opt[1]), int(opt[2])
                ins_s = obs.parcel_insectes(rs, ps)
                # Ne jamais casser un palier de surproduction Nid (<= 2) ni dégarnir une parcelle attaquée !
                if obs.parcel_has_nid(rs, ps) and ins_s <= 2 and obs.tour <= 6:
                    return 55.0
                will_s, gap_s, _ = _exact_open_turn_parcel_need(obs, cfg, rs, ps, extra_add=0)
                if will_s and gap_s == 0:
                    # Vérifier si retirer 1 Insecte briserait une parade exacte
                    seuil_est = belief.parcel_expected_seuil[rs * MAX_P + (ps - 1)]
                    if (obs.parcel_defenseurs(rs, ps) + ins_s - 1) < seuil_est:
                        return 35.0
                if ins_s >= 3:
                    return 295.0
                if belief.parcel_strike_prob[rs * MAX_P + (ps - 1)] < 0.15 and not obs.parcel_has_nid(rs, ps):
                    return 225.0
                return 95.0
        return 190.0
    if kind_hint == "G15_PICK_DST" and isinstance(opt, tuple):
        if len(opt) >= 2 and opt[0] == "BUG":
            c_b = int(opt[1])
            t_c, bugs_c = obs.tactique_code_bugs(c_b - 1)
            total_bugs = sum(obs.tactique_code_bugs(ci)[1] for ci in range(TRACK_LEN))
            if obs.tour >= 8 or bugs_c >= 1 or total_bugs >= 2:
                return 45.0
            return 340.0 if is_tactique_code(t_c) else 120.0
        if len(opt) == 2:
            r_g, p_g = int(opt[0]), int(opt[1])
            will_g, gap_g, val_g = _exact_open_turn_parcel_need(obs, cfg, r_g, p_g, extra_add=1)
            parry_b = (420.0 + val_g) if (obs.paravents_ouverts and will_g and gap_g == 1) else (
                (180.0 + 0.35 * val_g) if (obs.paravents_ouverts and will_g and gap_g == 2) else 0.0
            )
            nid_b = (
                250.0
                if (obs.parcel_has_nid(r_g, p_g) and obs.parcel_insectes(r_g, p_g) < 2)
                else (120.0 if obs.parcel_has_nid(r_g, p_g) else 0.0)
            )
            m2_acc_b = (
                210.0
                if (
                    obs.parcel_nid_num(r_g, p_g) == 2
                    and not obs.ray_has_personal_trap(r_g)
                    and (obs.parcel_defenseurs(r_g, p_g) + obs.parcel_insectes(r_g, p_g)) < 2
                )
                else 0.0
            )
            front_b = (
                125.0
                if (
                    obs.parcel_insectes(r_g, p_g) < 2
                    and obs.parcel_arbres(r_g, p_g) >= 1
                    and any(
                        obs.machine_pos_status(r_g, mt)[1] != MACHINE_STATUS_RETIRED
                        and abs(obs.machine_pos_status(r_g, mt)[0] - p_g) <= 1
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    )
                )
                else 0.0
            )
            return 190.0 + parry_b + nid_b + m2_acc_b + front_b + obs.parcel_arbres(r_g, p_g) * 20.0
        if len(opt) >= 3:
            return 230.0 + _parcel_value_for_defense(obs, belief, int(opt[1]), int(opt[2]), extra_def=1)
        return 220.0

    # --- R1..R10 (Rêves v7.0..v7.4) ---
    if kind_hint in (
        "R1_ALTER_MOBILE",
        "R2_ALTER_MOBILE",
        "R7_ALTER_MOBILE",
        "R9_ALTER_MOBILE",
        "R10_ALTER_MOBILE",
        "M5_ALTER_MOBILE",
    ):
        if isinstance(opt, int):
            return 380.0 + _seat_machine_danger(obs, cfg, opt)
        if isinstance(opt, tuple) and len(opt) == 2:
            return 380.0 + _machine_danger_score(obs, cfg, int(opt[0]), int(opt[1]))
        return 350.0

    if kind_hint == "R7_SLIDE_OR_ALTER":
        if isinstance(opt, tuple) and len(opt) >= 1:
            if opt[0] == "GLISSER":
                r7_rk = 0
                for c_r in range(1, TRACK_LEN + 1):
                    if obs.reve_at_case(c_r) == 7:
                        r7_rk = c_r
                        break
                if v74_som_open:
                    if r7_rk == 2:
                        # Atteint directement le rang 1 pour l'inhalation au tour suivant !
                        need_1 = obs.count_rooted_reves() + 1 >= cfg.sommeil_required_reves()
                        return 760.0 if need_1 else 630.0
                    return 510.0 + max(0, TRACK_LEN - r7_rk) * 18.0
                return 260.0
            if opt[0] == "ALTERER" and len(opt) >= 3:
                return 380.0 + _machine_danger_score(obs, cfg, int(opt[1]), int(opt[2]))
        return 320.0

    if kind_hint == "R3_JUMP_DEF" and isinstance(opt, tuple) and len(opt) >= 2:
        r_j, p_j = int(opt[0]), int(opt[1])
        carry_j = bool(opt[2]) if len(opt) >= 3 else False
        duel_b = (
            35.0
            if (carry_j and belief.parcel_strike_prob[r_j * MAX_P + (p_j - 1)] >= 0.30)
            else (-25.0 if carry_j else 0.0)
        )
        return 220.0 + _parcel_value_for_defense(obs, belief, r_j, p_j, extra_def=1) + duel_b

    if kind_hint == "R4_POUSSEE_OR_REMONTEE":
        r4_idx = -1
        for i_r in range(TRACK_LEN):
            if obs.reve_at_case(i_r + 1) == 4:
                r4_idx = i_r
                break
        if opt == "REMONTEE":
            if r4_idx >= 0:
                other_idx = -1
                for j_r in range(r4_idx + 1, TRACK_LEN):
                    if obs.reve_at_case(j_r + 1) > 0:
                        other_idx = j_r
                        break
                if other_idx >= 0:
                    jump_ranks = other_idx - r4_idx
                    if v74_som_open and r4_idx == 0:
                        # R4 au rang 1 téléporte un autre Rêve directement au rang 1 et reste active !
                        return 740.0 + jump_ranks * 35.0
                    if v74_som_open and r4_idx == 1 and obs.reve_at_case(1) > 0:
                        return 590.0 + jump_ranks * 25.0
                    return 390.0 + jump_ranks * 30.0
            return 220.0
        if opt == "POUSSEE":
            # Simuler le nombre de Rêves qui glissent effectivement et si l'un atteint le rang 1
            sim_reves = [obs.reve_at_case(i_r + 1) > 0 for i_r in range(TRACK_LEN)]
            moved = 0
            hit_r1 = False
            for i_r in range(1, TRACK_LEN):
                if sim_reves[i_r] and not sim_reves[i_r - 1]:
                    sim_reves[i_r - 1] = True
                    sim_reves[i_r] = False
                    moved += 1
                    if i_r == 1:
                        hit_r1 = True
            return 340.0 + moved * 110.0 + (220.0 if (v74_som_open and hit_r1) else 0.0)
        return 350.0

    if kind_hint in ("R5_JUMP_RANK", "R9_PRE_SLIDE", "R10_JUMP_BUG_RANK"):
        dst_r = (int(opt) + 1) if isinstance(opt, int) else 1
        has_mob = sum(
            1
            for s_q in obs.iter_hand_seats()
            if obs.hand_of(s_q).card is not None
            and 1 <= (obs.hand_of(s_q).card or 0) <= 2 * n
            and not obs.machine_is_etouffee(*unpack_machine_card(obs.hand_of(s_q).card or 1))
            and obs.hand_of(s_q).lecture_m == dst_r
        )
        r1_jump_b = 260.0 if (v74_som_open and dst_r == 1) else 0.0
        return 280.0 + 180.0 * has_mob + r1_jump_b + (TRACK_LEN - dst_r) * 35.0

    if kind_hint == "R5_CHANT_DEPART_ETOUFFE" and isinstance(opt, int):
        return 480.0 + _seat_machine_danger(obs, cfg, opt)

    if kind_hint == "R6_DISCARD_ETOUFFE" and isinstance(opt, tuple) and len(opt) == 2:
        src_r6, s_m_r6 = opt[0], int(opt[1])
        src_bonus = 0.0
        if isinstance(src_r6, tuple) and len(src_r6) >= 1:
            if src_r6[0] == "RESERVE":
                src_bonus = 160.0
            elif src_r6[0] == "BUG" and len(src_r6) >= 2:
                _, bugs_c = obs.tactique_code_bugs(int(src_r6[1]) - 1)
                src_bonus = 125.0 if bugs_c >= 2 else 90.0
            elif src_r6[0] == "PARCEL" and len(src_r6) >= 3:
                rp, pp = int(src_r6[1]), int(src_r6[2])
                ins_p = obs.parcel_insectes(rp, pp)
                if obs.parcel_has_nid(rp, pp) and ins_p <= 2 and obs.tour <= 6:
                    src_bonus = -140.0
                elif ins_p >= 3:
                    src_bonus = 60.0
                else:
                    src_bonus = -25.0
        return 520.0 + src_bonus + _seat_machine_danger(obs, cfg, s_m_r6)

    if kind_hint == "R8_ECAILLE_OR_ALTER":
        if opt == "ECAILLE" or (isinstance(opt, tuple) and len(opt) == 1 and opt[0] == "SEMER_ECAILLE"):
            return 410.0 if obs.tour <= 6 else 180.0
        sys_b = 35.0 if (is_systematic_charge_mode(cfg.charge_mode) and obs.tour <= 5) else 0.0
        if isinstance(opt, tuple) and len(opt) >= 2:
            if opt[0] in ("ALTER", "ALTERER") and len(opt) == 2:
                return 430.0 + sys_b + _seat_machine_danger(obs, cfg, int(opt[1]))
            if opt[0] in ("ALTER", "ALTERER") and len(opt) == 3:
                return 430.0 + sys_b + _machine_danger_score(obs, cfg, int(opt[1]), int(opt[2]))
        return 340.0

    # --- M1..M5 (Nids v7.0) ---
    if kind_hint == "M1_FLIP_DUEL":
        return 580.0 if opt == "RETOURNER_TERRITOIRE" else 40.0

    if kind_hint == "M3_MOVE_NID" and isinstance(opt, tuple) and len(opt) == 2:
        dr, dp = int(opt[0]), int(opt[1])
        src_r = int(decision.context.get("from_ray", dr))
        src_p = int(decision.context.get("from_p", dp))
        carried_power = obs.parcel_defenseurs(src_r, src_p) + obs.parcel_insectes(src_r, src_p)
        will_d, gap_d, val_d = _exact_open_turn_parcel_need(
            obs, cfg, dr, dp, extra_add=max(1, carried_power)
        )
        # Si M3 peut livrer ses Défenseurs+Insectes pour parer une menace réelle CE tour !
        if obs.paravents_ouverts and will_d and gap_d > 0 and carried_power >= gap_d:
            return 460.0 + val_d
        idx_d = dr * MAX_P + (dp - 1)
        # Sinon préférer une parcelle solide de front (p=4 ou p=5) sans exposition directe
        front_pref = 65.0 if dp == max(1, cfg.p_max - 1) else (55.0 if dp == cfg.p_max else dp * 25.0)
        return 160.0 + front_pref + obs.parcel_arbres(dr, dp) * 20.0 - 150.0 * belief.parcel_strike_prob[idx_d]

    return 100.0


def _choose_piege_accalmie_policy(
    obs: PlayerObservation,
    cfg: GameConfig,
    decision: DecisionRequest,
    *,
    is_b2: bool,
) -> int:
    """Choisit la parcelle où poser le Piège d'accalmie en fin d'attaques (persiste au tour suivant)."""
    opts = tuple(int(p) for p in decision.options)
    if len(opts) == 1:
        return opts[0]

    ray = int(decision.context.get("ray", decision.decideur))
    best_p = opts[0]
    best_sc = -1e9
    best_tb = -1

    for idx_o, cand_p in enumerate(opts):
        arbres = obs.parcel_arbres(ray, cand_p)
        souches = obs.parcel_souches(ray, cand_p)
        sc = 25.0 + arbres * 38.0 + souches * 8.0 + cand_p * 10.0
        if obs.parcel_has_nid(ray, cand_p):
            sc += 95.0 if is_b2 else 55.0

        # Proximité des machines actives du rayon (qui risquent de frapper cand_p au tour suivant)
        for mt_q in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mp_q, ms_q = obs.machine_pos_status(ray, mt_q)
            if ms_q != MACHINE_STATUS_RETIRED and mp_q > 0:
                dist = abs(cand_p - mp_q)
                if dist == 1:
                    sc += 75.0 + 18.0 * obs.machine_effective_rouges(ray, mt_q)
                elif dist == 2:
                    sc += 35.0
                else:
                    sc += 12.0

        tb = _tiebreak(cfg, obs, idx_o, 14)
        if sc > best_sc + 1e-9 or (abs(sc - best_sc) <= 1e-9 and tb > best_tb):
            best_sc, best_p, best_tb = sc, cand_p, tb

    return best_p


def _choose_policy(
    obs: PlayerObservation,
    decision: DecisionRequest,
    cfg: GameConfig,
    *,
    is_b2: bool,
    tau_b1: float = DEFAULT_TAU_B1,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
) -> Any:
    opts = decision.options
    assert len(opts) >= 1
    if len(opts) == 1:
        return opts[0]

    dtype = decision.decision_type
    eff_tau = 0.0 if is_b2 else max(0.0, float(tau_b1))

    if dtype == DEC_PIEGE_ACCALMIE_5_2:
        return _choose_piege_accalmie_policy(obs, cfg, decision, is_b2=is_b2)

    if is_b2:
        scorer: Any = (
            score_target_b2
            if (infer_ally_signals and emit_private_signals)
            else make_b2_scorer(
                infer_ally_signals=infer_ally_signals,
                emit_private_signals=emit_private_signals,
            )
        )
    else:
        scorer = score_target_b1
    belief_box: list[BeliefSummary | None] = [None]

    def _bel() -> BeliefSummary:
        b_cur = belief_box[0]
        if b_cur is None:
            b_cur = build_belief_summary(obs, cfg, infer_ally_signals=infer_ally_signals)
            belief_box[0] = b_cur
        return b_cur

    if dtype == DEC_POSE_DEFENSEUR_1:
        b_now = _bel()
        scores_1 = [scorer(obs, cfg, b_now, opt, True) for opt in opts]
        return opts[softmax_select_index(scores_1, eff_tau, cfg, obs, 1)]

    if dtype == DEC_POSE_DEFENSEUR_2:
        b_now = _bel()
        prefer_kind = "POSER_REFLEXION" if cfg.max_revision_passes > 0 else "POSER_DEFINITIF"
        filtered = [o for o in opts if o[0] == prefer_kind]
        if not filtered:
            filtered = list(opts)
        scores_2 = [scorer(obs, cfg, b_now, opt[1], False) for opt in filtered]
        return filtered[softmax_select_index(scores_2, eff_tau, cfg, obs, 2)]

    if dtype == DEC_REVISION_DEFENSEUR_2:
        pass_idx = int(decision.context.get("pass", 1))
        eps = (24.0 if is_b2 else 32.0) + (pass_idx - 1) * 12.0
        move_opts = [o for o in opts if o[0] in ("DEPLACER_REFLEXION", "DEPLACER_DEFINITIF")]
        keep_opt: Any = None
        for o in opts:
            if o[0] in ("GARDER_REFLEXION", "VERROUILLER_DEFINITIF"):
                keep_opt = o
                break
        if not move_opts:
            return keep_opt if keep_opt is not None else opts[0]
        b_now = _bel()
        scores_rev = [scorer(obs, cfg, b_now, mv[1], False) for mv in move_opts]
        pick_r = softmax_select_index(scores_rev, eff_tau, cfg, obs, 20 + pass_idx)
        if scores_rev[pick_r] > 520.0 + eps:
            return move_opts[pick_r]
        return keep_opt if keep_opt is not None else opts[0]

    if dtype == DEC_OISEAU_CHOIX_JETON_1_1:
        if not any(int(x) == CARD_PATRON for x in opts):
            for cand_c in opts:
                if int(cand_c) in (CARD_SABOTAGE, CARD_ECAILLE):
                    return cand_c

        def _jeton_sc(cand_c: int) -> tuple[float, int]:
            ci = int(cand_c)
            return (_score_oiseau_jeton_1_1(obs, cfg, ci, opts), _tiebreak(cfg, obs, ci, 71))

        return max(opts, key=_jeton_sc)

    if dtype == DEC_OISEAU_CHOIX_DE_1_3:
        own_h = obs.hand_of(obs.observer_seat)
        c_o = own_h.card

        def _oiseau_die_sc(rk: int) -> tuple[float, int]:
            ri = int(rk)
            t_c, t_bugs = obs.tactique_code_bugs(ri - 1)
            if c_o is not None and 1 <= c_o <= 2 * obs.n_players:
                rm, mt_o = unpack_machine_card(c_o)
                pos_m, st_m = obs.machine_pos_status(rm, mt_o)
                raw_t = (
                    resolve_tactique_targets_obs(obs, cfg, rm, pos_m, ri)
                    if (st_m == MACHINE_STATUS_NORMAL and pos_m > 0)
                    else ()
                )
                if is_reve_code(t_c):
                    if obs.reve_activation_defenders(ri) >= 1:
                        return (340.0, _tiebreak(cfg, obs, ri, 72))
                    if is_r7_active_at_rank_obs(obs, cfg, ri):
                        sc_r7 = max(195.0, -_atomic_rank_danger(obs, cfg, rm, mt_o, ri) + 35.0)
                        return (sc_r7, _tiebreak(cfg, obs, ri, 72))
                    return (195.0, _tiebreak(cfg, obs, ri, 72))
                if st_m == MACHINE_STATUS_NORMAL and pos_m > 0 and not raw_t:
                    return (225.0, _tiebreak(cfg, obs, ri, 72))
                sc_v7 = -_atomic_rank_danger(obs, cfg, rm, mt_o, ri)
                if t_bugs >= 1:
                    sc_v7 += 20.0
                return (sc_v7, _tiebreak(cfg, obs, ri, 72))
            if is_reve_code(t_c):
                return (195.0, _tiebreak(cfg, obs, ri, 72))
            return (-_tactique_danger(ri, obs.tour, 1, cfg=cfg), _tiebreak(cfg, obs, ri, 72))

        return max(opts, key=_oiseau_die_sc)

    if dtype == DEC_SABOTAGE_CIBLE_3_2:
        r7_active = is_tile_text_active(cfg, "R7") and ("R7" in cfg.lisiere_slots)

        def _sab_cible_sc(cand: tuple[int, int]) -> tuple[float, int]:
            r_m, mt_m = int(cand[0]), int(cand[1])
            pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
            r_tok = obs.machines[r_m * 2 + mt_m].rouges
            card_c = machine_card_code(r_m, mt_m)
            active_rk = 0
            for s_h in obs.iter_hand_seats():
                hh = obs.hand_of(s_h)
                if hh.card == card_c:
                    rk_h = (
                        hh.bound_tactique
                        if (hh.bound_tactique is not None and is_tactique_code(hh.bound_tactique))
                        else (hh.lecture_m or 0)
                    )
                    if 1 <= rk_h <= TRACK_LEN:
                        active_rk = rk_h
                    break
            if r_tok >= 1:
                sc_s = 180.0 + _machine_danger_score(obs, cfg, r_m, mt_m, prefer_assaut_flip=True)
                if st_m == MACHINE_STATUS_RATISSAGE:
                    sc_s += 140.0
                elif active_rk > 0 and not (
                    is_tactique_charge(active_rk, obs.tour)
                    or is_r8_charge_at_rank_obs(obs, cfg, active_rk)
                ):
                    sc_s += 95.0
                elif active_rk > 0:
                    sc_s += 20.0
                else:
                    sc_s -= 40.0
            else:
                sc_s = 175.0 + _machine_danger_score(obs, cfg, r_m, mt_m) + pos_m * 35.0
                if pos_m == cfg.p_max:
                    sc_s += 145.0
                elif pos_m == cfg.p_max - 1:
                    sc_s += 80.0
                if active_rk > 0:
                    spec_a = cfg.tactique_spec(active_rk)
                    if spec_a.avancee > 0 and pos_m >= cfg.p_max - 1:
                        sc_s += 95.0
                    p_back_1 = None
                    for pq in range(pos_m - 1, 0, -1):
                        if not obs.is_route(r_m, pq):
                            p_back_1 = pq
                            break
                    if p_back_1 is not None and not resolve_tactique_targets_obs(
                        obs, cfg, r_m, p_back_1, active_rk
                    ):
                        sc_s += 165.0
                if obs.duel_state == (DUEL_DEFI, r_m, pos_m) and r7_active:
                    sc_s += 160.0
            return (sc_s, _tiebreak(cfg, obs, r_m * 2 + mt_m, 75))

        return max(opts, key=_sab_cible_sc)

    if dtype == DEC_HUMAIN_CHAMAN_2_1:
        own_h = obs.hand_of(obs.observer_seat)
        own_hits_reve = (
            own_h.card is not None
            and 1 <= own_h.card <= 2 * obs.n_players
            and own_h.lecture_m is not None
            and obs.reve_at_case(own_h.lecture_m) > 0
        )
        if own_hits_reve and CHAMAN_CHANT in opts:
            return CHAMAN_CHANT
        if (
            is_v7_4_early_end_mode(cfg.early_end_mode)
            and not obs.post_early_victory
            and obs.tour <= 6
            and obs.count_rooted_reves() < cfg.sommeil_required_reves()
            and CHAMAN_CHANT in opts
        ):
            has_glidable_reve = any(
                obs.reve_at_case(c_q) > 0 and obs.reve_at_case(c_q - 1) == 0
                for c_q in range(2, TRACK_LEN + 1)
            )
            rank2_ready = obs.reve_at_case(2) > 0 and obs.reve_at_case(1) == 0
            if has_glidable_reve and (rank2_ready or _bel().drew_sabotage_or_none):
                return CHAMAN_CHANT
        if CHAMAN_TAMBOUR in opts:
            return CHAMAN_TAMBOUR
        return opts[0]

    if dtype == DEC_MAMMIFERE_DUEL_2:
        r_d = int(decision.context.get("ray", obs.observer_seat))
        p_d = int(decision.context.get("p", 1))
        idx_d = r_d * MAX_P + (p_d - 1)
        duel_st = obs.duel_state[0]
        if (
            duel_st != DUEL_TERRITOIRE_TENU
            and "POSER_DUEL_DEFI" in opts
            and (duel_st == 0 or _bel().parcel_strike_prob[idx_d] >= 0.15)
        ):
            return "POSER_DUEL_DEFI"
        return "PASSER" if "PASSER" in opts else opts[0]

    if dtype == DEC_OISEAU_VIGIE_2:
        cand_v = select_best_vigie_target(obs, cfg, _bel(), allowed_opts=opts)
        if cand_v in opts:
            return cand_v
        return "PASSER" if "PASSER" in opts else opts[0]

    if dtype == DEC_REPTILE_POSE_CROC_3_2:
        b_now = _bel()

        def _croc_sc(rp: tuple[int, int]) -> tuple[float, int]:
            r_c, p_c = int(rp[0]), int(rp[1])
            idx_c = r_c * MAX_P + (p_c - 1)
            defs_c = obs.parcel_defenseurs(r_c, p_c) + obs.parcel_insectes(r_c, p_c)
            seuil_c = b_now.parcel_expected_seuil[idx_c]
            uncovered = 140.0 if defs_c < seuil_c else 15.0
            no_trap = 80.0 if obs.parcel_piege(r_c, p_c) == PIEGE_AUCUN else 10.0
            arbres_c = obs.parcel_arbres(r_c, p_c) * 45.0
            bulldo_b = 75.0 * b_now.parcel_bulldo_prob[idx_c]
            nid_b = 55.0 if obs.parcel_has_nid(r_c, p_c) else 0.0
            return (
                uncovered + no_trap + arbres_c + bulldo_b + nid_b,
                _tiebreak(cfg, obs, idx_c, 73),
            )

        return max(opts, key=_croc_sc)

    if dtype == DEC_CHOIX_CIBLE_REVE_3_2:

        def _seat_threat_h(s_id: int) -> tuple[int, int, int, int, int]:
            h_s = obs.hand_of(s_id)
            if h_s.card is not None and 1 <= h_s.card <= 2 * obs.n_players:
                rm, mt = unpack_machine_card(h_s.card)
                pos_m, st_m = obs.machine_pos_status(rm, mt)
                return machine_threat_key_3_2(
                    s_id, pos_m, st_m, obs.machine_effective_rouges(rm, mt)
                )
            return (0, 0, 0, 0, -s_id)

        return max(
            opts,
            key=lambda combo: (
                len(combo),
                tuple(sorted((_seat_threat_h(int(s_i)) for s_i in combo), reverse=True)),
                _tiebreak(cfg, obs, opts.index(combo), 74),
            ),
        )

    if dtype == DEC_ENRACINEMENT_6_1:
        # Repousse en frontière v7.0 (Tours 1..7) : verso visuel [1]/[2]/[1+1] sans bloquer Sommeil (INV-12)
        if not obs.post_early_victory and obs.tour < 5:
            return "PASSER" if "PASSER" in opts else opts[0]
        reves_on = sum(1 for c_r in range(1, TRACK_LEN + 1) if obs.reve_at_case(c_r) > 0)
        g_cnt = obs.count_gardiens_on_track()
        req_eveil = cfg.nb_animaux_sauvages + 1
        rem_turns_after = max(0, 8 - obs.tour)
        best_rt: Any = "PASSER" if "PASSER" in opts else opts[0]
        best_sc_rt = 0.0

        for opt in opts:
            if opt == "PASSER":
                continue
            sl_idx = int(opt)
            tid_rt, _, _ = obs.lisiere_tile_info(sl_idx)
            fam_rt, orig_p, _ = SYNERGY_META[tid_rt]

            # Ne pas casser une condition de Sommeil ou d'Éveil imminente avant le Tour 7
            # (Au ménage du Tour 7, le Tour 8 ne peut plus déclencher ni Sommeil ni Éveil !)
            if not obs.post_early_victory:
                if (
                    fam_rt == FAMILLE_REVE
                    and obs.tour <= 6
                    and reves_on <= max(2, cfg.total_reves_partie)
                ):
                    continue
                if (
                    not is_eveil_rooted_mode(cfg.early_end_mode)
                    and tid_rt.startswith("G")
                    and cfg.nb_animaux_sauvages >= 1
                    and obs.tour <= 6
                    and g_cnt <= req_eveil
                ):
                    continue

            motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid_rt]
            a_orig = 2 if motif == "[2]" else 1
            a_vois = 1 if motif == "[1+1]" else 0
            s_orig = cfg.seat_of_peuple(orig_p)
            s_vois = cfg.seat_of_peuple(vois_p)

            sch_o = (
                sum(
                    obs.parcel_souches(s_orig, p_s)
                    for p_s in range(1, cfg.p_max + 1)
                    if not obs.is_route(s_orig, p_s)
                )
                if s_orig is not None
                else 0
            )
            sch_v = (
                sum(
                    obs.parcel_souches(s_vois, p_s)
                    for p_s in range(1, cfg.p_max + 1)
                    if not obs.is_route(s_vois, p_s)
                )
                if s_vois is not None
                else 0
            )
            effective_gain = min(sch_o, a_orig) + min(sch_v, a_vois)
            if effective_gain <= 0:
                continue

            # Coût d'opportunité de retirer une tuile active de sa piste sur les tours restants
            opp_cost = (65.0 if is_tile_text_active(cfg, tid_rt) else 30.0) * float(rem_turns_after)
            if fam_rt == FAMILLE_CROISSANCE and rem_turns_after >= 2:
                opp_cost += 60.0
            sc_rt = 120.0 * float(effective_gain) - opp_cost + (45.0 if obs.tour == 7 else 0.0)
            if sc_rt > best_sc_rt:
                best_sc_rt = sc_rt
                best_rt = opt
        return best_rt

    if dtype == DEC_EFFET_TUILE:
        b_now = _bel()
        scores_e = [_score_effect_option(obs, cfg, b_now, decision, opt, is_b2=is_b2) for opt in opts]
        return opts[softmax_select_index(scores_e, eff_tau, cfg, obs, 7)]

    if dtype == DEC_ORDRE_CONSTRUCTION_3_1:
        res_val, trig_vals = (
            _compute_b2_resource_and_trigger_values(obs, cfg, _bel())
            if is_b2
            else ({}, (20.0,) * 6)
        )
        scores_c: list[float] = []
        for slot_idx in opts:
            tid, st_l, _ = obs.lisiere_tile_info(int(slot_idx))
            if st_l == LISIERE_CONSTRUCTED:
                # Résoudre un rappel avant une construction jumelle libère immédiatement
                # l'icône d'horloge (Gardien) ou le rang de Réglette (Rêve).
                sc = 500.0
            elif is_b2:
                sc = _score_tile_construction_b2(obs, cfg, tid, res_val, trig_vals)
            else:
                fam, _, _ = SYNERGY_META[tid]
                sc = 300.0 if fam == FAMILLE_REVE else (200.0 if fam == FAMILLE_CROISSANCE else 100.0)
            scores_c.append(sc)
        return opts[softmax_select_index(scores_c, eff_tau, cfg, obs, 31)]

    if dtype == DEC_CHOIX_CASE_GARDIEN:
        has_ins_peuple = cfg.has_insectes_peuple
        sab_tot = (
            obs.sabotage_deck_count
            + obs.sabotage_pending_count
            + obs.ecaille_deck_count
            + obs.ecaille_pending_count
        )
        reves_on = sum(1 for c2 in range(1, TRACK_LEN + 1) if obs.reve_at_case(c2) > 0)
        w_ins = 92.0 if has_ins_peuple else 20.0
        w_sab = 88.0 if (is_b2 and sab_tot >= 2) else (78.0 if sab_tot >= 1 else 58.0)
        w_rev = (
            20.0
            if cfg.total_reves_partie == 0
            else (86.0 if (is_b2 and reves_on >= 1) else 70.0)
        )
        case_weights = {
            TRIG_SABOTAGE: w_sab,
            TRIG_REVE: w_rev,
            TRIG_INSECTE: w_ins,
            TRIG_PIEGEAGE: 84.0,
            TRIG_PARADE: 96.0,
            TRIG_ALERTE: 72.0,
        }
        tid = str(decision.context.get("tile_id", ""))
        allowed = GARDIEN_ALLOWED_ICONS.get(tid, ())
        if allowed and is_tile_text_active(cfg, tid):
            # L'icône conseillée (1re de GARDIEN_ALLOWED_ICONS) reçoit un bonus cohérent
            case_weights[allowed[0]] = case_weights.get(allowed[0], 50.0) + (28.0 if is_b2 else 14.0)
        return max(opts, key=lambda c: (case_weights.get(int(c), 50.0), _tiebreak(cfg, obs, int(c), 3)))

    if dtype == DEC_PLACEMENT_NID_3_1:
        place_tid = str(decision.context.get("tile_id", ""))
        p_max_n = cfg.p_max
        has_deep_nid_already = any(
            obs.parcel_has_nid(rq, p_max_n) for rq in range(obs.n_players)
        )
        b_now = _bel()

        def _nid_parcel_sc(rp: tuple[int, int]) -> tuple[float, int]:
            r_n, p_n = int(rp[0]), int(rp[1])
            idx = r_n * MAX_P + (p_n - 1)
            safety = -155.0 * b_now.parcel_strike_prob[idx]
            intact_b = (125.0 if place_tid == "M1" else 45.0) if obs.parcel_souches(r_n, p_n) == 0 else 0.0
            # Alimenter le front (p=4 atteint p=3, 4, 5 !) au lieu de tout empiler sur p=5
            if p_n == p_max_n - 1:
                if place_tid in ("M2", "M4", "M5") or has_deep_nid_already:
                    pos_v = 335.0
                else:
                    pos_v = 305.0
            elif p_n == p_max_n:
                # Garder 1 Nid en fond de rayon utile pour l'accès aux rangs 1..6 (sauf M5 qui y accède partout !)
                if place_tid == "M5":
                    pos_v = 270.0
                elif place_tid == "M1" and obs.parcel_souches(r_n, p_n) == 0:
                    pos_v = 315.0
                elif not has_deep_nid_already:
                    pos_v = 310.0
                else:
                    pos_v = 265.0
            else:
                pos_v = p_n * 62.0
            # Bonus de proximité d'un Défenseur déjà posé pour produire dès ce tour en 4.2 !
            def_here_b = 95.0 if obs.parcel_defenseurs(r_n, p_n) >= 1 else 0.0
            arbres_v = obs.parcel_arbres(r_n, p_n) * 16.0
            return (pos_v + arbres_v + intact_b + def_here_b + safety, _tiebreak(cfg, obs, idx, 4))

        return max(opts, key=_nid_parcel_sc)

    if dtype == DEC_LIBERATION_BATISSEUR_3_1:
        b_now = _bel()

        def _lib_sc(opt: tuple[int, int, int, int]) -> tuple[float, int]:
            _, _, r_l, p_l = opt
            sc = scorer(obs, cfg, b_now, ("FORET", int(r_l), int(p_l)), False)
            return (sc, _tiebreak(cfg, obs, int(r_l) * 10 + int(p_l), 5))

        return max(opts, key=_lib_sc)

    if dtype == DEC_LIBERATION_DEPOT_3_1:
        b_now = _bel()

        def _lib_dep_sc(opt: tuple[int, int]) -> tuple[float, int]:
            r_l, p_l = int(opt[0]), int(opt[1])
            sc = scorer(obs, cfg, b_now, ("FORET", r_l, p_l), False)
            return (sc, _tiebreak(cfg, obs, r_l * 10 + p_l, 6))

        return max(opts, key=_lib_dep_sc)

    if dtype == DEC_DEPLOIEMENT_NID_4_2:
        nid_r = int(decision.context.get("ray", 0))
        nid_p = int(decision.context.get("p", 1))
        nid_tid = str(decision.context.get("tile_id", ""))
        rem_deploy = int(decision.context.get("remaining", 1))
        m5_rank_avail = bool(decision.context.get("m5_rank_avail", False))
        n_pl = obs.n_players
        p_max = cfg.p_max
        total_forest_ins = sum(
            obs.parcel_insectes(r_f, p_f)
            for r_f in range(n_pl)
            for p_f in range(1, p_max + 1)
        )
        total_bugs = sum(obs.tactique_code_bugs(c_b)[1] for c_b in range(TRACK_LEN))
        g_ins_up = obs.gardien_upright_at_case(TRIG_INSECTE)
        tour_now = obs.tour

        # Vérifier si M4 a des Défenseurs en attente / Rêve à relever juste après ce déploiement
        m4_has_lift_target = False
        if nid_tid == "M4" and is_tile_text_active(cfg, "M4"):
            for s_q in range(n_pl):
                for d_q in (0, 1):
                    kq, _, _, _ = obs.player_def_loc_public(s_q, d_q)
                    if kq in ("WAITING", "REVE_ACTIVATION_CONSUMED"):
                        m4_has_lift_target = True
                        break
                if m4_has_lift_target:
                    break

        # Vérifier si M5 sur un Rêve peut Altérer une machine mobile encore active ce tour
        m5_has_alter_target = False
        if nid_tid == "M5" and m5_rank_avail and is_tile_text_active(cfg, "M5"):
            for rm_q in range(n_pl):
                for mt_q in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    pm_q, sm_q = obs.machine_pos_status(rm_q, mt_q)
                    if (
                        sm_q == MACHINE_STATUS_NORMAL
                        and pm_q > 0
                        and not obs.machine_has_alteration(rm_q, mt_q)
                        and not obs.machine_is_etouffee(rm_q, mt_q)
                    ):
                        m5_has_alter_target = True
                        break
                if m5_has_alter_target:
                    break

        def _is_frontline_parcel(r_q: int, p_q: int) -> bool:
            for mt_q in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                mp_q, ms_q = obs.machine_pos_status(r_q, mt_q)
                if ms_q != MACHINE_STATUS_RETIRED and mp_q > 0 and abs(mp_q - p_q) <= 1:
                    return True
            return False

        def _dep_sc(mv: tuple[Any, ...]) -> float:
            mk = mv[0]
            if mk == "BUG":
                c_num = int(mv[1])
                t_code, t_bugs = obs.tactique_code_bugs(c_num - 1)
                # M5 sur rang d'un Rêve -> déclenche immédiatement Altérer 1 machine mobile !
                if nid_tid == "M5" and m5_has_alter_target and is_reve_code(t_code):
                    return 790.0 if t_bugs == 0 else 740.0
                # Au Tour 8, aucun tour suivant ne permettra d'utiliser un Bug en 3.2 -> valeur quasi nulle !
                if tour_now >= 8:
                    return 5.0
                # Anti-gaspillage : ne jamais empiler 2+ Bugs sur le même rang ni dépasser 2 Bugs sur la piste
                if t_bugs >= 1:
                    return 35.0
                if not is_tactique_code(t_code):
                    return 40.0
                if total_bugs >= 2:
                    return 115.0 if total_bugs == 2 else 45.0
                if is_b2:
                    base_bug = 470.0 if total_bugs == 0 else 335.0
                else:
                    base_bug = 410.0 if total_bugs == 0 else 290.0
                adj_reve = (
                    (c_num >= 2 and is_reve_code(obs.tactique_code_bugs(c_num - 2)[0]))
                    or (c_num <= TRACK_LEN - 1 and is_reve_code(obs.tactique_code_bugs(c_num)[0]))
                )
                danger_b = 55.0 if cfg.tactique_spec(t_code).avancee > 0 else 20.0
                chg_b = 30.0 if is_tactique_charge(c_num, tour_now + 1) else 0.0
                g_ins_b = 35.0 if (is_b2 and g_ins_up and total_bugs == 0) else 0.0
                return base_bug + danger_b + chg_b + (55.0 if (is_b2 and adj_reve) else 0.0) + g_ins_b

            if mk == "FORET":
                dr, dp = int(mv[1]), int(mv[2])
                d_defs = obs.parcel_defenseurs(dr, dp)
                d_ins = obs.parcel_insectes(dr, dp)
                has_p_dst = obs.parcel_piege(dr, dp) == PIEGE_ACTIF

                # 1. Parade immédiate exacte CE tour (paravents ouverts en Étape 4.2 !)
                will_s, gap_now, val_now = _exact_open_turn_parcel_need(
                    obs, cfg, dr, dp, extra_add=max(1, rem_deploy)
                )
                if will_s and gap_now > 0:
                    if gap_now == 1:
                        return 720.0 + val_now + (55.0 if g_ins_up else 0.0)
                    if gap_now <= rem_deploy:
                        return 650.0 + 0.85 * val_now + (35.0 if g_ins_up else 0.0)

                # 2. M2 : Insectes comptés pour déclencher le Piège d'accalmie à la fin de ce tour !
                if (
                    nid_tid == "M2"
                    and tour_now <= 7
                    and dr == nid_r
                    and dp == nid_p
                    and not obs.ray_has_personal_trap(nid_r)
                    and not any(
                        obs.machine_pos_status(nid_r, mt_q)[0] == nid_p
                        and obs.machine_pos_status(nid_r, mt_q)[1] != MACHINE_STATUS_RETIRED
                        for mt_q in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    )
                    and (d_defs + d_ins) < 2
                ):
                    return 665.0 if is_b2 else 510.0

                # 3. Palier de surproduction Nid (>= 2 Insectes) + carburant M4 pour relever un Défenseur
                if dr == nid_r and dp == nid_p and tour_now <= 6:
                    if d_ins < 2:
                        m1_intact_b = 50.0 if (nid_tid == "M1" and obs.parcel_souches(dr, dp) == 0) else 0.0
                        m4_fuel_b = 55.0 if m4_has_lift_target else 0.0
                        return (585.0 if is_b2 else 440.0) + m1_intact_b + m4_fuel_b
                    if m4_has_lift_target and d_ins == 2:
                        # Permet à M4 de dépenser 1 Insecte pour relever tout en conservant 2 pour la surproduction !
                        return 555.0 if is_b2 else 420.0

                # 4. Provisionnement stratégique du front forêt pour les parades Charge / anti-Patron suivantes
                if tour_now <= 7 and not has_p_dst and obs.parcel_arbres(dr, dp) >= 1:
                    frontline = _is_frontline_parcel(dr, dp)
                    seuil_cap = max(2, cfg.seuil_base_parcel(dp))
                    if frontline:
                        if d_ins == 0:
                            return 525.0 if is_b2 else 435.0
                        if d_ins == 1:
                            return (490.0 if total_forest_ins <= 2 * n_pl else 445.0) if is_b2 else 390.0
                        if d_ins < seuil_cap:
                            return 365.0 if is_b2 else 310.0
                        return 190.0
                    # Parcelle intérieure proche du front (hors ligne immédiate)
                    if d_ins < 2:
                        return 310.0 + obs.parcel_arbres(dr, dp) * 25.0
                    if d_ins == 2:
                        return 185.0
                    return 95.0
                return 80.0
            return 70.0

        dep_scores = [_dep_sc(opt) for opt in opts]
        return opts[softmax_select_index(dep_scores, eff_tau, cfg, obs, 42)]

    if dtype == DEC_ORDRE_ATTAQUE_5_1:
        rank_ctx = int(decision.context.get("rank", 1))
        return _choose_best_attack_order(obs, cfg, opts, rank_1_6=rank_ctx, is_ratissage=False)

    if dtype == DEC_ORDRE_RATISSAGE_5_2:
        return _choose_best_attack_order(obs, cfg, opts, rank_1_6=None, is_ratissage=True)

    if dtype == DEC_ORDRE_NID_4_2:
        return _choose_best_nid_order_4_2(obs, opts)

    best_idx = max(range(len(opts)), key=lambda i: _tiebreak(cfg, obs, i, 11))
    return opts[best_idx]


def _simulate_ray_machine_seq_loss(
    obs: PlayerObservation,
    cfg: GameConfig,
    ray: int,
    seq: tuple[int, ...],
    tactique: TactiqueSpec,
    *,
    is_ratissage: bool,
) -> tuple[int, int, int, int, int, int]:
    """Simule localement l'ordre de frappe d'une séquence de machines sur un même rayon depuis `obs`."""
    p_max = cfg.p_max
    r7_here = (
        (not is_ratissage)
        and 1 <= tactique.code <= TRACK_LEN
        and is_r7_active_at_rank_obs(obs, cfg, tactique.code)
    )
    r8_here = (
        (not is_ratissage)
        and 1 <= tactique.code <= TRACK_LEN
        and is_r8_charge_at_rank_obs(obs, cfg, tactique.code)
    )
    arbres = [0] * (p_max + 1)
    souches = [0] * (p_max + 1)
    defs = [0] * (p_max + 1)
    ins = [0] * (p_max + 1)
    piege = [PIEGE_AUCUN] * (p_max + 1)
    is_route = [True] * (p_max + 1)
    for p in range(1, p_max + 1):
        arbres[p] = obs.parcel_arbres(ray, p)
        souches[p] = obs.parcel_souches(ray, p)
        defs[p] = obs.parcel_defenseurs(ray, p)
        ins[p] = obs.parcel_insectes(ray, p)
        piege[p] = obs.parcel_piege(ray, p)
        is_route[p] = obs.is_route(ray, p)

    duel_st, duel_r, duel_p = obs.duel_state

    init_trees = sum(arbres[1:])
    init_souches = sum(souches[1:])

    m_pos = [0, 0]
    m_st = [MACHINE_STATUS_RETIRED, MACHINE_STATUS_RETIRED]
    m_red = [0, 0]
    m_blue = [0, 0]
    machines_obs = obs.machines
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, st = obs.machine_pos_status(ray, mt)
        m_pos[mt] = pos
        m_st[mt] = st
        m_red[mt] = obs.machine_effective_rouges(ray, mt)
        m_blue[mt] = machines_obs[ray * 2 + mt].bleus

    def _next_fwd(from_p: int) -> int | None:
        for p_i in range(from_p + 1, p_max + 1):
            if not is_route[p_i]:
                return p_i
        return None

    def _next_back(from_p: int) -> int | None:
        for p_i in range(from_p - 1, 0, -1):
            if not is_route[p_i]:
                return p_i
        return None

    routes_created = 0
    charge_red_gains = 0
    insects_spent = 0
    traps_used = 0

    for mt in seq:
        pos = m_pos[mt]
        st = m_st[mt]
        if st == MACHINE_STATUS_RETIRED or pos <= 0:
            continue
        eff_rat = is_ratissage or st == MACHINE_STATUS_RATISSAGE
        is_charge = (not eff_rat) and (is_tactique_charge(tactique.code, obs.tour) or r8_here)

        # R7 v7.0 : pré-recul d'1 parcelle AVANT la frappe + 0 avancée
        if r7_here:
            p_prev = _next_back(pos)
            if p_prev is not None:
                m_pos[mt] = p_prev
                pos = p_prev

        targets: list[tuple[str, int]] = []
        for c_type in tactique.cibles:
            if c_type == "SUR_PLACE":
                if not is_route[pos]:
                    targets.append(("SUR_PLACE", pos))
            elif c_type == "DEVANT":
                p_dev = _next_fwd(pos)
                if p_dev is not None:
                    targets.append(("DEVANT", p_dev))
            elif c_type == "DERRIERE":
                p_b = _next_back(pos)
                if p_b is not None:
                    targets.append(("DERRIERE", p_b))

        executed = 0
        unparried = 0
        for _c_kind, tp in targets:
            if is_route[tp]:
                continue
            executed += 1
            if piege[tp] == PIEGE_ACTIF:
                piege[tp] = PIEGE_AUCUN
                traps_used += 1
                if duel_st == DUEL_DEFI and duel_r == ray and duel_p == tp:
                    duel_st = DUEL_TERRITOIRE_TENU
                continue
            base_s = cfg.seuil_base_parcel(tp)
            eff_blue_sim = (
                0
                if (is_charge and ignores_blue_in_charge_mode(cfg.charge_mode))
                else m_blue[mt]
            )
            seuil = max(
                1,
                base_s + (0 if is_charge else m_red[mt]) - eff_blue_sim + tactique.mod_seuil,
            )
            if defs[tp] + ins[tp] >= seuil:
                manque = max(0, seuil - defs[tp])
                used = min(ins[tp], manque)
                ins[tp] -= used
                insects_spent += used
                if duel_st == DUEL_DEFI and duel_r == ray and duel_p == tp:
                    duel_st = DUEL_TERRITOIRE_TENU
                continue
            unparried += 1
            if duel_st != 0 and duel_r == ray and duel_p == tp:
                duel_st = 0
            if mt == MACHINE_ABATTEUSE:
                cut = arbres[tp]
                arbres[tp] = 0
                souches[tp] += cut
            else:
                cut = min(1, arbres[tp])
                arbres[tp] -= cut
                souches[tp] = 0
            if arbres[tp] == 0 and souches[tp] == 0:
                is_route[tp] = True
                defs[tp] = 0
                ins[tp] = 0
                piege[tp] = PIEGE_AUCUN
                routes_created += 1
                for m_other in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if m_st[m_other] != MACHINE_STATUS_RETIRED and m_pos[m_other] == tp:
                        p_b = _next_back(tp)
                        if p_b is not None:
                            m_pos[m_other] = p_b
                        else:
                            p_f = _next_fwd(tp)
                            if p_f is not None:
                                m_pos[m_other] = p_f
                            else:
                                m_pos[m_other] = 0
                                m_st[m_other] = MACHINE_STATUS_RETIRED

        gained_red_sim = (
            (executed >= 1) if is_systematic_charge_mode(cfg.charge_mode) else (unparried >= 1)
        )
        if is_charge and gained_red_sim and m_st[mt] != MACHINE_STATUS_RETIRED and m_pos[mt] > 0:
            charge_red_gains += 1
            m_red[mt] = min(15, m_red[mt] + 1)

        if (
            (not eff_rat)
            and (not r7_here)
            and executed > 0
            and m_st[mt] == MACHINE_STATUS_NORMAL
            and m_pos[mt] > 0
            and tactique.avancee > 0
        ):
            for _ in range(tactique.avancee):
                if duel_st == DUEL_TERRITOIRE_TENU and duel_r == ray and duel_p == m_pos[mt]:
                    break
                p_nxt = _next_fwd(m_pos[mt])
                if p_nxt is not None and duel_st == DUEL_TERRITOIRE_TENU and duel_r == ray and duel_p == p_nxt:
                    break
                if p_nxt is not None:
                    m_pos[mt] = p_nxt

    trees_lost = init_trees - sum(arbres[1:])
    souches_lost = max(0, init_souches - sum(souches[1:]))
    return (trees_lost, routes_created, charge_red_gains, insects_spent, traps_used, souches_lost)


def _attack_lights_available_gardien_trigger(
    obs: PlayerObservation,
    cfg: GameConfig,
    ray: int,
    m_type: int,
    tactique: TactiqueSpec,
    *,
    is_ratissage: bool,
) -> int:
    """Retourne 1 si résoudre `(ray, m_type)` en premier allume un Gardien droit sur la Piste-horloge."""
    if obs.mode < 2:
        return 0
    pos, st = obs.machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos <= 0:
        return 0
    eff_rat = is_ratissage or st == MACHINE_STATUS_RATISSAGE
    is_charge = (not eff_rat) and (
        is_tactique_charge(tactique.code, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, tactique.code)
    )
    eff_red = obs.machine_effective_rouges(ray, m_type)
    bleus = obs.machines[ray * 2 + m_type].bleus
    eff_blue = 0 if (is_charge and ignores_blue_in_charge_mode(cfg.charge_mode)) else bleus

    if not eff_rat and 1 <= tactique.code <= TRACK_LEN:
        targets = list(resolve_tactique_targets_obs(obs, cfg, ray, pos, tactique.code))
    else:
        targets = [pos] if not obs.is_route(ray, pos) else []

    for tp in targets:
        if obs.parcel_piege(ray, tp) == PIEGE_ACTIF:
            if obs.gardien_upright_at_case(TRIG_PIEGEAGE):
                return 1
            continue
        seuil = max(
            1,
            cfg.seuil_base_parcel(tp) + (0 if is_charge else eff_red) - eff_blue + tactique.mod_seuil,
        )
        d_cnt = obs.parcel_defenseurs(ray, tp)
        i_cnt = obs.parcel_insectes(ray, tp)
        if d_cnt + i_cnt >= seuil:
            trig = TRIG_INSECTE if (seuil > d_cnt and i_cnt > 0) else TRIG_PARADE
            if obs.gardien_upright_at_case(trig):
                return 1
    return 0


def _choose_best_attack_order(
    obs: PlayerObservation,
    cfg: GameConfig,
    opts: tuple[Any, ...],
    *,
    rank_1_6: int | None,
    is_ratissage: bool,
) -> Any:
    tactique = (
        RATISSAGE_TACTIQUE_SPEC
        if (is_ratissage or rank_1_6 is None or not (1 <= rank_1_6 <= TRACK_LEN))
        else cfg.tactique_spec(rank_1_6)
    )

    by_ray: dict[int, list[int]] = {}
    for opt in opts:
        r_i, mt_i = int(opt[0]), int(opt[1])
        by_ray.setdefault(r_i, []).append(mt_i)

    deferred_losers: set[tuple[int, int]] = set()
    pair_gain: dict[tuple[int, int], tuple[int, int, int, int, int, int]] = {}
    zero_gain = (0, 0, 0, 0, 0, 0)

    for r_i, mts in by_ray.items():
        if len(mts) == 2:
            m0, m1 = mts[0], mts[1]
            loss_01 = _simulate_ray_machine_seq_loss(
                obs, cfg, r_i, (m0, m1), tactique, is_ratissage=is_ratissage
            )
            loss_10 = _simulate_ray_machine_seq_loss(
                obs, cfg, r_i, (m1, m0), tactique, is_ratissage=is_ratissage
            )
            if loss_01 < loss_10:
                deferred_losers.add((r_i, m1))
                pair_gain[(r_i, m0)] = tuple(loss_10[k] - loss_01[k] for k in range(6))  # type: ignore[assignment]
            elif loss_10 < loss_01:
                deferred_losers.add((r_i, m0))
                pair_gain[(r_i, m1)] = tuple(loss_01[k] - loss_10[k] for k in range(6))  # type: ignore[assignment]

    def _priority_key(opt: Any) -> tuple[Any, ...]:
        r_i, mt_i = int(opt[0]), int(opt[1])
        is_allowed_first = 0 if (r_i, mt_i) in deferred_losers else 1
        gain = pair_gain.get((r_i, mt_i), zero_gain)
        lights_g = _attack_lights_available_gardien_trigger(
            obs, cfg, r_i, mt_i, tactique, is_ratissage=is_ratissage
        )
        return (is_allowed_first, gain, lights_g, -r_i, -mt_i)

    return max(opts, key=_priority_key)


def _choose_best_nid_order_4_2(
    obs: PlayerObservation,
    opts: tuple[Any, ...],
) -> Any:
    nid_loc: dict[int, tuple[int, int]] = {}
    for r_i, row in enumerate(obs.foret):
        for p_off, parcel in enumerate(row):
            if parcel.nid_id > 0:
                nid_loc[parcel.nid_id] = (r_i, p_off + 1)

    def _nid_key(opt: Any) -> tuple[int, int, int, int]:
        m_num = int(opt)
        loc = nid_loc.get(m_num)
        if loc is None:
            return (0, 0, 0, -m_num)
        r_i, p_i = loc
        threat = 0
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            m_pos, m_st = obs.machine_pos_status(r_i, mt)
            if m_st != MACHINE_STATUS_RETIRED and m_pos in (p_i, p_i - 1):
                threat += 1
        arbres = obs.parcel_arbres(r_i, p_i)
        cur_ins = obs.parcel_insectes(r_i, p_i)
        prod_bonus = 2 if cur_ins >= 2 else 1
        return (threat, arbres, prod_bonus, -m_num)

    return max(opts, key=_nid_key)


class BotB1:
    """Bot Découverte B1 (`k = 1`, bruit novice calibrable par softmax déterministe `tau_b1`)."""

    @staticmethod
    def choose(
        obs: PlayerObservation,
        decision: DecisionRequest,
        cfg: GameConfig,
        *,
        tau_b1: float = DEFAULT_TAU_B1,
    ) -> Any:
        return _choose_policy(obs, decision, cfg, is_b2=False, tau_b1=tau_b1)


class BotB2:
    """Bot Cœur de cible B2 (`k = 2`, économie unifiée arbres < 100 params + CRN)."""

    @staticmethod
    def choose(
        obs: PlayerObservation,
        decision: DecisionRequest,
        cfg: GameConfig,
        *,
        infer_ally_signals: bool = True,
        emit_private_signals: bool = True,
    ) -> Any:
        return _choose_policy(
            obs,
            decision,
            cfg,
            is_b2=True,
            infer_ally_signals=infer_ally_signals,
            emit_private_signals=emit_private_signals,
        )


def choose_b1(
    state: GameState,
    decision: DecisionRequest,
    *,
    tau_b1: float = DEFAULT_TAU_B1,
) -> Any:
    obs = state.get_observation(decision.decideur)
    return BotB1.choose(obs, decision, state.cfg, tau_b1=tau_b1)


def choose_b2(state: GameState, decision: DecisionRequest) -> Any:
    obs = state.get_observation(decision.decideur)
    return BotB2.choose(obs, decision, state.cfg)


def choose_b2_open(state: GameState, decision: DecisionRequest) -> Any:
    if state.paravents_ouverts:
        obs = state.get_observation(decision.decideur)
    else:
        saved = state.paravents_ouverts
        state.paravents_ouverts = True
        try:
            obs = state.get_observation(decision.decideur)
        finally:
            state.paravents_ouverts = saved
    return BotB2.choose(obs, decision, state.cfg)


def score_decision_options_centitrees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    decision: DecisionRequest,
    *,
    scorer: Any | None = None,
) -> list[float]:
    """Évalue toutes les options légales d'une décision en centi-arbres (`100.0` = 1 arbre marginal)."""
    opts = decision.options
    if not opts:
        return []
    eff_scorer = score_target_b2 if scorer is None else scorer
    dtype = decision.decision_type

    if dtype == DEC_POSE_DEFENSEUR_1:
        return [
            -250.0
            if (isinstance(opt, tuple) and opt and opt[0] == "PASSER_IMPASSE")
            else float(eff_scorer(obs, cfg, belief, opt, True))
            for opt in opts
        ]

    if dtype == DEC_POSE_DEFENSEUR_2:
        out_2: list[float] = []
        for opt in opts:
            if isinstance(opt, tuple) and len(opt) >= 2 and opt[1] is not None:
                sc_b = float(eff_scorer(obs, cfg, belief, opt[1], False))
                if opt[0] == "POSER_DEFINITIF" and cfg.max_revision_passes > 0:
                    sc_b -= 15.0
                out_2.append(sc_b)
            elif isinstance(opt, tuple) and opt and opt[0] in ("GARDER_REFLEXION", "VERROUILLER_DEFINITIF"):
                out_2.append(300.0)
            else:
                out_2.append(float(eff_scorer(obs, cfg, belief, opt, False)))
        return out_2

    if dtype == DEC_REVISION_DEFENSEUR_2:
        out_r: list[float] = []
        for opt in opts:
            if isinstance(opt, tuple) and opt[0] in ("DEPLACER_REFLEXION", "DEPLACER_DEFINITIF"):
                out_r.append(float(eff_scorer(obs, cfg, belief, opt[1], False)))
            else:
                out_r.append(520.0)
        return out_r

    if dtype == DEC_OISEAU_CHOIX_JETON_1_1:
        return [_score_oiseau_jeton_1_1(obs, cfg, int(cand_c), opts) for cand_c in opts]

    if dtype == DEC_OISEAU_CHOIX_DE_1_3:
        own_h = obs.hand_of(obs.observer_seat)
        c_o = own_h.card
        out_d: list[float] = []
        for rk in opts:
            ri = int(rk)
            t_c, t_bugs = obs.tactique_code_bugs(ri - 1)
            if c_o is not None and 1 <= c_o <= 2 * obs.n_players:
                rm, mt_o = unpack_machine_card(c_o)
                pos_m, st_m = obs.machine_pos_status(rm, mt_o)
                raw_t = (
                    resolve_tactique_targets_obs(obs, cfg, rm, pos_m, ri)
                    if (st_m == MACHINE_STATUS_NORMAL and pos_m > 0)
                    else ()
                )
                if is_reve_code(t_c):
                    if obs.reve_activation_defenders(ri) >= 1:
                        out_d.append(340.0)
                    elif is_r7_active_at_rank_obs(obs, cfg, ri):
                        out_d.append(max(195.0, -_atomic_rank_danger(obs, cfg, rm, mt_o, ri) + 35.0))
                    else:
                        out_d.append(195.0)
                elif st_m == MACHINE_STATUS_NORMAL and pos_m > 0 and not raw_t:
                    out_d.append(225.0)
                else:
                    out_d.append(-_atomic_rank_danger(obs, cfg, rm, mt_o, ri) + (20.0 if t_bugs >= 1 else 0.0))
            elif is_reve_code(t_c):
                out_d.append(195.0)
            else:
                out_d.append(-_tactique_danger(ri, obs.tour, 1, cfg=cfg))
        return out_d

    if dtype == DEC_SABOTAGE_CIBLE_3_2:
        r7_active = is_tile_text_active(cfg, "R7") and ("R7" in cfg.lisiere_slots)
        out_s: list[float] = []
        for cand in opts:
            r_m, mt_m = int(cand[0]), int(cand[1])
            pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
            r_tok = obs.machines[r_m * 2 + mt_m].rouges
            card_c = machine_card_code(r_m, mt_m)
            active_rk = 0
            for s_h in obs.iter_hand_seats():
                hh = obs.hand_of(s_h)
                if hh.card == card_c:
                    rk_h = (
                        hh.bound_tactique
                        if (hh.bound_tactique is not None and is_tactique_code(hh.bound_tactique))
                        else (hh.lecture_m or 0)
                    )
                    if 1 <= rk_h <= TRACK_LEN:
                        active_rk = rk_h
                    break
            if r_tok >= 1:
                sc_s = 180.0 + _machine_danger_score(obs, cfg, r_m, mt_m, prefer_assaut_flip=True)
                if st_m == MACHINE_STATUS_RATISSAGE:
                    sc_s += 140.0
                elif active_rk > 0 and not (
                    is_tactique_charge(active_rk, obs.tour)
                    or is_r8_charge_at_rank_obs(obs, cfg, active_rk)
                ):
                    sc_s += 95.0
                elif active_rk > 0:
                    sc_s += 20.0
                else:
                    sc_s -= 40.0
            else:
                sc_s = 175.0 + _machine_danger_score(obs, cfg, r_m, mt_m) + pos_m * 35.0
                if pos_m == cfg.p_max:
                    sc_s += 145.0
                elif pos_m == cfg.p_max - 1:
                    sc_s += 80.0
                if active_rk > 0:
                    spec_a = cfg.tactique_spec(active_rk)
                    if spec_a.avancee > 0 and pos_m >= cfg.p_max - 1:
                        sc_s += 95.0
                if obs.duel_state == (DUEL_DEFI, r_m, pos_m) and r7_active:
                    sc_s += 160.0
            out_s.append(sc_s * 0.45)
        return out_s

    if dtype == DEC_HUMAIN_CHAMAN_2_1:
        own_h = obs.hand_of(obs.observer_seat)
        own_hits_reve = (
            own_h.card is not None
            and 1 <= own_h.card <= 2 * obs.n_players
            and own_h.lecture_m is not None
            and obs.reve_at_case(own_h.lecture_m) > 0
        )
        reves_on = sum(1 for c_r in range(1, TRACK_LEN + 1) if obs.reve_at_case(c_r) > 0)
        out_ch: list[float] = []
        for opt in opts:
            if opt == CHAMAN_CHANT:
                out_ch.append(165.0 if own_hits_reve else (120.0 if reves_on >= 1 else 75.0))
            elif opt == CHAMAN_TAMBOUR:
                out_ch.append(135.0)
            else:
                out_ch.append(80.0)
        return out_ch

    if dtype == DEC_MAMMIFERE_DUEL_2:
        r_d = int(decision.context.get("ray", obs.observer_seat))
        p_d = int(decision.context.get("p", 1))
        idx_d = r_d * MAX_P + (p_d - 1)
        duel_st = obs.duel_state[0]
        s_pr = belief.parcel_strike_prob[idx_d]
        out_du: list[float] = []
        for opt in opts:
            if opt == "POSER_DUEL_DEFI":
                if duel_st == DUEL_TERRITOIRE_TENU:
                    out_du.append(45.0)
                else:
                    out_du.append(105.0 + 95.0 * s_pr + (25.0 if duel_st == 0 else 0.0))
            else:
                out_du.append(115.0 if duel_st == DUEL_TERRITOIRE_TENU else 95.0)
        return out_du

    if dtype == DEC_OISEAU_VIGIE_2:
        best_v = select_best_vigie_target(obs, cfg, belief, allowed_opts=opts)
        out_v: list[float] = []
        for opt in opts:
            if opt == best_v and opt != "PASSER":
                out_v.append(155.0)
            elif opt == "PASSER":
                out_v.append(125.0 if best_v == "PASSER" else 95.0)
            elif isinstance(opt, tuple) and len(opt) >= 2:
                out_v.append(122.0)
            else:
                out_v.append(90.0)
        return out_v

    if dtype == DEC_REPTILE_POSE_CROC_3_2:
        out_cr: list[float] = []
        for rp in opts:
            r_c, p_c = int(rp[0]), int(rp[1])
            idx_c = r_c * MAX_P + (p_c - 1)
            defs_c = obs.parcel_defenseurs(r_c, p_c) + obs.parcel_insectes(r_c, p_c)
            seuil_c = belief.parcel_expected_seuil[idx_c]
            uncovered = 90.0 if defs_c < seuil_c else 15.0
            no_trap = 55.0 if obs.parcel_piege(r_c, p_c) == PIEGE_AUCUN else 10.0
            arbres_c = obs.parcel_arbres(r_c, p_c) * 32.0
            bulldo_b = 50.0 * belief.parcel_bulldo_prob[idx_c]
            nid_b = 40.0 if obs.parcel_has_nid(r_c, p_c) else 0.0
            out_cr.append(uncovered + no_trap + arbres_c + bulldo_b + nid_b)
        return out_cr

    if dtype == DEC_PIEGE_ACCALMIE_5_2:
        ray = int(decision.context.get("ray", decision.decideur))
        out_pa: list[float] = []
        for cand_raw in opts:
            cand_p = int(cand_raw)
            arbres = obs.parcel_arbres(ray, cand_p)
            souches = obs.parcel_souches(ray, cand_p)
            sc = 25.0 + arbres * 38.0 + souches * 8.0 + cand_p * 10.0
            if obs.parcel_has_nid(ray, cand_p):
                sc += 95.0
            for mt_q in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                mp_q, ms_q = obs.machine_pos_status(ray, mt_q)
                if ms_q != MACHINE_STATUS_RETIRED and mp_q > 0:
                    dist = abs(cand_p - mp_q)
                    if dist == 1:
                        sc += 75.0 + 18.0 * obs.machine_effective_rouges(ray, mt_q)
                    elif dist == 2:
                        sc += 35.0
                    else:
                        sc += 12.0
            out_pa.append(sc)
        return out_pa

    if dtype == DEC_CHOIX_CIBLE_REVE_3_2:
        max_len = max((len(c) for c in opts if isinstance(c, tuple)), default=0)
        out_rv: list[float] = []
        for combo in opts:
            if not isinstance(combo, tuple):
                out_rv.append(0.0)
                continue
            sc_c = float(len(combo)) * 120.0 - float(max_len - len(combo)) * 90.0
            for s_i in combo:
                sc_c += _seat_machine_danger(obs, cfg, int(s_i)) * 0.25
            out_rv.append(sc_c)
        return out_rv

    if dtype == DEC_ENRACINEMENT_6_1:
        reves_on = sum(1 for c_r in range(1, TRACK_LEN + 1) if obs.reve_at_case(c_r) > 0)
        g_cnt = obs.count_gardiens_on_track()
        req_eveil = cfg.nb_animaux_sauvages + 1
        rem_turns_after = max(0, 8 - obs.tour)
        out_en: list[float] = []
        for opt in opts:
            if opt == "PASSER":
                out_en.append(0.0)
                continue
            sl_idx = int(opt)
            tid_rt, _, _ = obs.lisiere_tile_info(sl_idx)
            fam_rt, orig_p, vois_p = SYNERGY_META[tid_rt]
            if not obs.post_early_victory and obs.tour < 5:
                out_en.append(-85.0)
                continue
            if not obs.post_early_victory:
                if fam_rt == FAMILLE_REVE and obs.tour <= 6 and reves_on <= max(2, cfg.total_reves_partie):
                    out_en.append(-120.0)
                    continue
                if (
                    cfg.early_end_mode != EARLY_END_V7_3
                    and tid_rt.startswith("G")
                    and cfg.nb_animaux_sauvages >= 1
                    and obs.tour <= 6
                    and g_cnt <= req_eveil
                ):
                    out_en.append(-120.0)
                    continue
            motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid_rt]
            a_orig = 2 if motif == "[2]" else 1
            a_vois = 1 if motif == "[1+1]" else 0
            s_orig = cfg.seat_of_peuple(orig_p)
            s_vois = cfg.seat_of_peuple(vois_p)
            sch_o = (
                sum(
                    obs.parcel_souches(s_orig, p_s)
                    for p_s in range(1, cfg.p_max + 1)
                    if not obs.is_route(s_orig, p_s)
                )
                if s_orig is not None
                else 0
            )
            sch_v = (
                sum(
                    obs.parcel_souches(s_vois, p_s)
                    for p_s in range(1, cfg.p_max + 1)
                    if not obs.is_route(s_vois, p_s)
                )
                if s_vois is not None
                else 0
            )
            eff_g = min(sch_o, a_orig) + min(sch_v, a_vois)
            if eff_g <= 0:
                out_en.append(-140.0)
                continue
            opp_cost = (65.0 if is_tile_text_active(cfg, tid_rt) else 30.0) * float(rem_turns_after)
            if fam_rt == FAMILLE_CROISSANCE and rem_turns_after >= 2:
                opp_cost += 60.0
            out_en.append(100.0 * float(eff_g) - opp_cost + (35.0 if obs.tour == 7 else 0.0))
        return out_en

    if dtype == DEC_EFFET_TUILE:
        return [
            _score_effect_option(obs, cfg, belief, decision, opt, is_b2=True) * 0.42
            for opt in opts
        ]

    if dtype == DEC_ORDRE_CONSTRUCTION_3_1:
        res_val, trig_vals = _compute_b2_resource_and_trigger_values(obs, cfg, belief)
        return [
            500.0
            if obs.lisiere_tile_info(int(sl))[1] == LISIERE_CONSTRUCTED
            else _score_tile_construction_b2(obs, cfg, obs.lisiere_tile_info(int(sl))[0], res_val, trig_vals)
            for sl in opts
        ]

    if dtype == DEC_CHOIX_CASE_GARDIEN:
        has_ins_peuple = cfg.has_insectes_peuple
        sab_tot = (
            obs.sabotage_deck_count
            + obs.sabotage_pending_count
            + obs.ecaille_deck_count
            + obs.ecaille_pending_count
        )
        reves_on = sum(1 for c2 in range(1, TRACK_LEN + 1) if obs.reve_at_case(c2) > 0)
        case_weights = {
            TRIG_SABOTAGE: 88.0 if sab_tot >= 2 else (78.0 if sab_tot >= 1 else 58.0),
            TRIG_REVE: 20.0 if cfg.total_reves_partie == 0 else (86.0 if reves_on >= 1 else 70.0),
            TRIG_INSECTE: 92.0 if has_ins_peuple else 20.0,
            TRIG_PIEGEAGE: 84.0,
            TRIG_PARADE: 96.0,
            TRIG_ALERTE: 72.0,
        }
        tid = str(decision.context.get("tile_id", ""))
        allowed = GARDIEN_ALLOWED_ICONS.get(tid, ())
        if allowed and is_tile_text_active(cfg, tid):
            case_weights[allowed[0]] = case_weights.get(allowed[0], 50.0) + 28.0
        return [case_weights.get(int(c), 50.0) for c in opts]

    if dtype == DEC_PLACEMENT_NID_3_1:
        out_pn: list[float] = []
        for rp in opts:
            r_n, p_n = int(rp[0]), int(rp[1])
            idx = r_n * MAX_P + (p_n - 1)
            safety = -120.0 * belief.parcel_strike_prob[idx]
            intact_b = 35.0 if obs.parcel_souches(r_n, p_n) == 0 else 0.0
            out_pn.append(p_n * 42.0 + obs.parcel_arbres(r_n, p_n) * 14.0 + intact_b + safety)
        return out_pn

    if dtype == DEC_LIBERATION_BATISSEUR_3_1:
        return [
            float(eff_scorer(obs, cfg, belief, ("FORET", int(opt[2]), int(opt[3])), False))
            for opt in opts
        ]

    if dtype == DEC_LIBERATION_DEPOT_3_1:
        return [
            float(eff_scorer(obs, cfg, belief, ("FORET", int(opt[0]), int(opt[1])), False))
            for opt in opts
        ]

    if dtype == DEC_DEPLOIEMENT_NID_4_2:
        nid_r = int(decision.context.get("ray", 0))
        nid_p = int(decision.context.get("p", 1))
        nid_tid = str(decision.context.get("tile_id", ""))
        total_bugs = sum(obs.tactique_code_bugs(c_b)[1] for c_b in range(TRACK_LEN))
        g_ins_up = obs.gardien_upright_at_case(TRIG_INSECTE)
        out_dn: list[float] = []
        for mv in opts:
            mk = mv[0]
            if mk == "BUG":
                c_num = int(mv[1])
                t_code, t_bugs = obs.tactique_code_bugs(c_num - 1)
                if nid_tid == "M5" and is_reve_code(t_code) and is_tile_text_active(cfg, "M5"):
                    out_dn.append(240.0)
                elif is_tactique_code(t_code) and t_bugs == 0:
                    base_b = 175.0 if total_bugs == 0 else (145.0 if total_bugs == 1 else 95.0)
                    out_dn.append(base_b + (25.0 if cfg.tactique_spec(t_code).avancee > 0 else 10.0))
                else:
                    out_dn.append(55.0)
            elif mk == "FORET":
                dr, dp = int(mv[1]), int(mv[2])
                d_idx = dr * MAX_P + (dp - 1)
                d_defs = obs.parcel_defenseurs(dr, dp)
                d_ins = obs.parcel_insectes(dr, dp)
                d_seuil = belief.parcel_expected_seuil[d_idx]
                has_p_dst = obs.parcel_piege(dr, dp) == PIEGE_ACTIF
                if not has_p_dst and belief.parcel_strike_prob[d_idx] >= 0.50 and (d_defs + d_ins) < d_seuil:
                    out_dn.append(255.0 + (25.0 if g_ins_up else 0.0) if (d_defs + d_ins + 1) >= d_seuil else 175.0)
                elif nid_tid == "M2" and dr == nid_r and dp == nid_p and not obs.ray_has_personal_trap(nid_r) and (d_defs + d_ins) < 2:
                    out_dn.append(215.0)
                elif dr == nid_r and dp == nid_p and d_ins < 2:
                    out_dn.append(195.0)
                else:
                    out_dn.append(135.0 if dp >= nid_p else 75.0)
            else:
                out_dn.append(50.0)
        return out_dn

    return [100.0 for _ in opts]


def _play_game_cooperative(
    state: GameState,
    *,
    is_b2: bool,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    counterfactual_open_paravents: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    gardien_reve_rollouts: int = 8,
    tau_b1: float = DEFAULT_TAU_B1,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    if is_b2:
        scorer: Any = score_target_b2 if weights is DEFAULT_B2_WEIGHTS else make_b2_scorer(weights)
    else:
        scorer = score_target_b1 if tau_b1 == DEFAULT_TAU_B1 else make_b1_scorer(tau_b1)

    if is_b2 and counterfactual_open_paravents:
        chooser = choose_b2_open
        bot_label = "B2_OPEN"
    elif is_b2:
        chooser = choose_b2
        bot_label = "B2"
    else:

        def _choose_b1_tau(st_in: GameState, dec_in: DecisionRequest) -> Any:
            return choose_b1(st_in, dec_in, tau_b1=tau_b1)

        chooser = choose_b1 if tau_b1 == DEFAULT_TAU_B1 else _choose_b1_tau
        bot_label = "B1"

    def _post_rev_crn(st_now: GameState) -> int:
        mv = 0
        if gardien_reve_rollouts > 0 and any_tile_text_active(st_now.cfg):
            mv += arbitrate_step2_gardien_reve_crn(
                st_now,
                chooser=chooser,
                counterfactual_open_paravents=counterfactual_open_paravents,
                n_rollouts=gardien_reve_rollouts,
                telemetry=telemetry,
            )
        if counterfactual_open_paravents:
            mv += polish_open_step2_allocations(
                st_now,
                chooser=chooser,
                n_rollouts=max(4, min(6, gardien_reve_rollouts or 6)),
                telemetry=telemetry,
            )
        return mv

    post_hook = (
        _post_rev_crn
        if (
            is_b2
            and (
                counterfactual_open_paravents
                or (gardien_reve_rollouts > 0 and any_tile_text_active(state.cfg))
            )
        )
        else None
    )
    steps = 0

    while True:
        steps += 1
        if steps > max_steps:
            cfg = state.cfg
            raise RuntimeError(
                f"Garde-fou max_steps={max_steps} dépassé ({bot_label}) : "
                f"mode={cfg.mode}, chassis_id={chassis_id}, n_players={cfg.n_players}, "
                f"exp_seed={cfg.exp_seed}, rep_id={cfg.rep_id}, tour={state.tour}, "
                f"step={state.step}, continuation={state._continuation!r}"
            )
        out = step_until_decision(
            state, max_internal_steps=max(2000, max_steps), telemetry=telemetry
        )
        if isinstance(out, GameOver):
            return out

        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            resolve_step2_full_with_ticks(
                state,
                scorer,
                k_max_passes=k_max_passes,
                epsilon_base=24.0 if is_b2 else 32.0,
                epsilon_step=12.0,
                telemetry=telemetry,
                counterfactual_open_paravents=counterfactual_open_paravents,
                post_revision_hook=post_hook,
                on_decision=on_decision,
            )
            continue

        choice = chooser(state, out)
        if on_decision is not None:
            on_decision(state, out, choice)
        apply_choice(state, choice, telemetry=telemetry)


def play_game_b1(
    state: GameState,
    *,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    tau_b1: float = DEFAULT_TAU_B1,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Exécute une partie complète pilotée par B1 (Ticks 1..3 + softmax calibrable `tau_b1`)."""
    return _play_game_cooperative(
        state,
        is_b2=False,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        gardien_reve_rollouts=0,
        tau_b1=tau_b1,
        on_decision=on_decision,
    )


def play_game_b2(
    state: GameState,
    *,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    gardien_reve_rollouts: int = 8,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Exécute une partie complète pilotée par B2 (économie arbres unifiée + CRN)."""
    return _play_game_cooperative(
        state,
        is_b2=True,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        weights=weights,
        gardien_reve_rollouts=gardien_reve_rollouts,
        on_decision=on_decision,
    )


def play_game_b2_open(
    state: GameState,
    *,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    gardien_reve_rollouts: int = 8,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Plafond d'équipe omnisciente à paravents ouverts (`counterfactual_open_paravents=True`)."""
    return _play_game_cooperative(
        state,
        is_b2=True,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        counterfactual_open_paravents=True,
        weights=weights,
        gardien_reve_rollouts=gardien_reve_rollouts,
        on_decision=on_decision,
    )
