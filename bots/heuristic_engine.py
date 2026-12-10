"""Moteur heuristique B1 (Découverte, k=1), B2 (Cœur de cible, k=2), B_Course et B_Prepa — Cœur V8.0 (100 % stdlib PyPy 3.11)."""

from __future__ import annotations

from typing import Any

from bots.b2_economy import (
    ALL_ACTIVE_RESOURCES,
    COURSE_B2_WEIGHTS,
    DEFAULT_B2_WEIGHTS,
    PREPA_B2_WEIGHTS,
    TREE_SCORE_UNIT,
    B2Weights,
    EconomieNode,
    any_tile_text_active,
    estimate_expected_gardien_triggers,
    get_economie_catalog,
    is_tile_text_active,
    score_target_b2_trees,
    score_tile_construction_trees,
    score_tile_recall_trees,
)
from bots.b2_rollouts import (
    arbitrate_step2_gardien_reve_crn,
    polish_open_step2_allocations,
)
from bots.belief_and_ticks import (
    BeliefSummary,
    DecisionCallback,
    build_belief_summary,
    resolve_step2_full_with_ticks,
    resolve_v8_strike_target_obs,
    select_best_vigie_target,
    select_humain_chaman_2_1,
    softmax_select_index,
)
from engine.core_engine import (
    DEC_ACCALMIE_6_1,
    DEC_CHOIX_CASE_GARDIEN,
    DEC_CHOIX_GARDIEN_DECLENCHEUR,
    DEC_ECLOSION_NID_4_3A,
    DEC_ENVOUTEMENT_4_4,
    DEC_HARCELEMENT_4_3B,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_CHOIX_DE_4_1,
    DEC_OISEAU_VIGIE_1_3,
    DEC_OISEAU_VIGIE_RAYON_RASE,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_ORDRE_NID_4_3A,
    DEC_PATRON_DEMONTAGE_5_8,
    DEC_PLACEMENT_NID_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REVE_ETOUFFER_4_4,
    DEC_REVE_INHALATION_4_4,
    DEC_REVISION_DEFENSEUR_2,
    DEC_SABOTAGE_CIBLE_4_2,
    DEC_SETUP_ALTERATION_FONDATRICE,
    DEC_SETUP_CROC_FONDATEUR,
    DEC_SETUP_ESSAIM_FONDATEUR,
    apply_choice,
    step_until_decision,
)
from engine.primitives import DEC_EFFET_TUILE, DecisionRequest, GameOver
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CARD_PATRON,
    CHAMAN_TAMBOUR,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PEUPLE_DRAW_PRIORITY,
    PIEGE_ACTIF,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    SYNERGY_META,
    TRACK_LEN,
    TRIG_INSECTE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_TO_CASES,
    GameConfig,
    GameState,
    PlayerObservation,
    col_advances_towards_heart,
    unpack_machine_card,
    v9_tactic_advances_towards_heart,
)

__all__ = (
    "ALL_ACTIVE_RESOURCES",
    "COURSE_B2_WEIGHTS",
    "DEFAULT_B2_WEIGHTS",
    "DEFAULT_TAU_B1",
    "PREPA_B2_WEIGHTS",
    "TREE_SCORE_UNIT",
    "B2Weights",
    "BotB1",
    "BotB2",
    "BotBCourse",
    "BotBPrepa",
    "EconomieNode",
    "choose_b1",
    "choose_b2",
    "choose_b2_open",
    "choose_b_course",
    "choose_b_prepa",
    "count_active_laws_from_obs",
    "get_economie_catalog",
    "make_b1_scorer",
    "make_b2_scorer",
    "play_game_b1",
    "play_game_b2",
    "play_game_b2_open",
    "play_game_b_course",
    "play_game_b_prepa",
    "score_decision_options_centitrees",
    "score_target_b1",
    "score_target_b2",
)

# Température softmax calibrée de B1 (65.0 centi-arbres = 0,65 arbre : B0 < B1 < B2)
DEFAULT_TAU_B1: float = 65.0


def count_active_laws_from_obs(obs: PlayerObservation, cfg: GameConfig) -> int:
    """Nombre de Rêves à Loi passive actuellement en piste (0 en V8-C6-Blanc)."""
    if not any_tile_text_active(cfg):
        return 0
    econ = get_economie_catalog()
    cnt = 0
    for c in range(1, TRACK_LEN + 1):
        tid = obs.reve_tile_id_at_case(c)
        if tid is not None and is_tile_text_active(cfg, tid):
            node = econ.get((tid, "A"))
            if node is not None and node.is_law:
                cnt += 1
    return cnt


class _B2HeldAwareScorer:
    """Adaptateur `HeldAwareScorer` exposant `score_target_b2_trees` en centi-arbres."""

    __slots__ = ("retreat_orphans", "softmax_tau", "weights")

    def __init__(
        self,
        weights: B2Weights = DEFAULT_B2_WEIGHTS,
        *,
        softmax_tau: float = 0.0,
        retreat_orphans: bool = True,
    ) -> None:
        self.weights = weights
        self.softmax_tau = softmax_tau
        self.retreat_orphans = retreat_orphans

    def __call__(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        target: tuple[Any, ...],
        is_first_defender: bool,
    ) -> float:
        return (
            score_target_b2_trees(
                obs,
                cfg,
                belief,
                target,
                is_first_defender,
                is_held_spot=False,
                weights=self.weights,
            )
            * TREE_SCORE_UNIT
        )

    def held_score(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        cur_spot: tuple[Any, ...],
    ) -> float:
        return (
            score_target_b2_trees(
                obs,
                cfg,
                belief,
                cur_spot,
                False,
                is_held_spot=True,
                weights=self.weights,
            )
            * TREE_SCORE_UNIT
        )


class _B1SoftmaxScorer:
    """Scorer de découverte B1 (k=1 passe, myopie d'horizon, softmax `tau_b1`)."""

    __slots__ = ("retreat_orphans", "softmax_tau")

    def __init__(self, tau: float = DEFAULT_TAU_B1) -> None:
        self.softmax_tau = tau
        self.retreat_orphans = False

    def __call__(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        target: tuple[Any, ...],
        is_first_defender: bool,
    ) -> float:
        # B1 valorise l'horizon immédiat (1 tour) avec un léger sous-arbitrage des Débordements et Envoûtements
        val = (
            score_target_b2_trees(
                obs,
                cfg,
                belief,
                target,
                is_first_defender,
                is_held_spot=False,
                weights=DEFAULT_B2_WEIGHTS,
            )
            * TREE_SCORE_UNIT
        )
        if target[0] == "FORET" and int(target[1]) == obs.observer_seat:
            val += 22.0
        return val


score_target_b2 = _B2HeldAwareScorer(DEFAULT_B2_WEIGHTS)
score_target_b1 = _B1SoftmaxScorer(DEFAULT_TAU_B1)


def make_b2_scorer(
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    *,
    retreat_orphans: bool = True,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
) -> _B2HeldAwareScorer:
    _ = (infer_ally_signals, emit_private_signals)
    return _B2HeldAwareScorer(weights, retreat_orphans=retreat_orphans)


def make_b1_scorer(tau: float = DEFAULT_TAU_B1) -> _B1SoftmaxScorer:
    return _B1SoftmaxScorer(tau)


def _eval_single_machine_column_centitrees(
    obs: PlayerObservation,
    cfg: GameConfig,
    m_ray: int,
    m_type: int,
    col_1_6: int,
    *,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Utilité pour la forêt (en centi-arbres, plus haut = meilleur) que `(m_ray, m_type)` soit en colonne `col_1_6`."""
    if not (1 <= col_1_6 <= TRACK_LEN):
        return 0.0
    pos_m, st_m = obs.machine_pos_status(m_ray, m_type)
    if st_m == MACHINE_STATUS_RETIRED or pos_m <= 0:
        return 100.0
    no_blank = cfg.is_v81_or_v90
    is_altered = obs.machine_has_alteration(m_ray, m_type)
    if (not no_blank) and is_altered:
        return 150.0

    # Si un Rêve défendu en `col_1_6` dispose encore de capacité d'étouffement libre : annulation complète !
    if obs.reve_at_case(col_1_6) > 0:
        free_choke = obs.reve_choke_capacity(col_1_6) - obs.count_markers_on_column(col_1_6)
        if free_choke >= 1:
            env_bonus = (
                45.0
                if (
                    not is_altered
                    and "E" in cfg.peuples
                    and obs.alteration_reserve > 0
                    and cfg.seat_of_peuple("E") is not None
                    and (
                        obs.player_def1_reve_case(cfg.seat_of_peuple("E") or 0) == col_1_6
                        or obs.player_def2_reve_case(cfg.seat_of_peuple("E") or 0) == col_1_6
                    )
                )
                else 0.0
            )
            return 220.0 + env_bonus

    res = resolve_v8_strike_target_obs(obs, cfg, m_ray, pos_m, col_1_6, m_type=m_type)
    if res is None:
        return 80.0
    t_ray, t_p, seuil, started_dr, t_is_dr = res

    # Mouvement post-frappe attendu : Recul (Marche arrière) ou Avancée
    adv_cost = 0.0
    advances = (
        v9_tactic_advances_towards_heart(obs.v9_active_col_tactic(col_1_6))
        if cfg.is_v90
        else col_advances_towards_heart(col_1_6)
    )
    if no_blank and is_altered:
        if obs.next_non_razed_towards_border(m_ray, pos_m) is not None:
            adv_cost = -38.0
    elif advances and not started_dr:
        dst_p = obs.next_non_razed_towards_heart(m_ray, pos_m)
        duel_p = obs.duel_parcel
        duel_blocks = duel_p is not None and (
            (duel_p == (m_ray, pos_m) and not (cfg.probe_duel_entry_only or cfg.is_v90))
            or (dst_p is not None and duel_p == (m_ray, dst_p))
        )
        if dst_p is not None and not duel_blocks:
            dr_own = obs.dernier_rempart_of_ray(m_ray)
            adv_cost = 68.0 if (dr_own is not None and dst_p == dr_own) else 46.0

    # En V8.0 uniquement : frappe à blanc possible ; zéro frappe à blanc en V8.1/V9.0
    arbres = obs.parcel_arbres(t_ray, t_p)
    souches = obs.parcel_souches(t_ray, t_p)
    if (not no_blank) and m_type == MACHINE_ABATTEUSE and arbres == 0 and not t_is_dr:
        return 130.0 - adv_cost

    # Protection par Piège ou Parade classique
    defs = obs.parcel_defenseurs(t_ray, t_p)
    ins = obs.parcel_insectes(t_ray, t_p)
    if obs.parcel_piege(t_ray, t_p) == PIEGE_ACTIF:
        # Consomme le Piège (~55 centi-arbres), mais évite tout dégât et toute Percée
        return 75.0 - adv_cost
    if defs + ins >= seuil:
        ins_spent = max(0, seuil - defs)
        return 105.0 - 32.0 * float(ins_spent) - adv_cost

    patron_cr_v9 = (
        cfg.is_v90
        and obs.patron_figurine_ray == t_ray
        and arbres >= 1
        and not cfg.v90_patron_no_coupe_rase
    )

    # Percée !
    if t_is_dr or patron_cr_v9:
        breach_cost = (
            100.0 * float(arbres)
            + 30.0 * float(souches)
            + 100.0 * (weights.coupe_rase_extra_trees + weights.route_penalty_trees)
        )
    elif m_type == MACHINE_ABATTEUSE:
        if no_blank:
            stump_c = 30.0 * float(min(1, souches)) if cfg.v81_abatteuse_soft_stump_first else 30.0
            route_c = (
                100.0 * weights.route_penalty_trees
                if (arbres + souches) <= 1 and (not cfg.v81_abatteuse_soft_stump_first or souches >= 1)
                else 0.0
            )
            breach_cost = 75.0 * float(arbres) + stump_c + route_c + 25.0
        else:
            breach_cost = 75.0 * float(arbres) + 25.0
    else:
        breach_cost = (
            100.0 * float(min(1, arbres))
            + 30.0 * float(souches + min(1, arbres))
            + (100.0 * weights.route_penalty_trees if arbres <= 1 else 25.0)
        )

    # Coût supplémentaire si Le Patron inspecte `t_ray` et `arbres >= 1`
    if obs.is_ray_under_patron_inspection(t_ray) and arbres >= 1:
        peuple_t = cfg.peuples[t_ray]
        has_act = any(
            obs.lisiere_tile_info(sl)[1] == LISIERE_CONSTRUCTED
            and SYNERGY_META[obs.lisiere_tile_info(sl)[0]][1] == peuple_t
            for sl in range(len(cfg.lisiere_slots))
        )
        if has_act:
            breach_cost += 110.0

    return -breach_cost - adv_cost


def _parcel_future_trap_value_centitrees(
    obs: PlayerObservation,
    cfg: GameConfig,
    ray: int,
    p: int,
) -> float:
    """Valeur en centi-arbres d'armer un Piège sur `(ray, p)` à l'Accalmie."""
    if obs.is_route(ray, p) or obs.tour >= cfg.max_turns:
        return -50.0
    arbres = obs.parcel_arbres(ray, p)
    souches = obs.parcel_souches(ray, p)
    is_dr = obs.is_dernier_rempart(ray, p)
    val = 38.0 + 18.0 * float(arbres) + 6.0 * float(souches) + (52.0 if is_dr else 10.0 * float(p))

    prev_p = obs.next_non_razed_towards_border(ray, p)
    next_p = obs.next_non_razed_towards_heart(ray, p)
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos_m, st_m = obs.machine_pos_status(ray, mt)
        if st_m == MACHINE_STATUS_RETIRED or pos_m <= 0:
            continue
        if cfg.is_v90 and pos_m == p:
            val += 34.0 + (20.0 if is_dr else 0.0)
        elif prev_p is not None and pos_m == prev_p:
            val += 48.0 + (18.0 if is_dr else 0.0)
        elif next_p is not None and pos_m == next_p:
            val += 24.0

    if cfg.is_v90:
        if obs.patron_figurine_ray == ray and arbres >= 1 and not cfg.v90_patron_no_coupe_rase:
            val += 65.0
        if cfg.nb_animaux_sauvages >= 1 and any(
            obs.piste_gardiens[c - 1].gardien_num > 0 and not obs.piste_gardiens[c - 1].tilted
            for c in V9_TRIG_TO_CASES[V9_TRIG_FURTIVITE]
        ):
            val += 35.0
        return val

    # Sur un Dernier Rempart en V8, une machine voisine déjà sur son propre Dernier Rempart menace par Débordement (col 2 ↻ / col 5 ↺) !
    if is_dr:
        n = obs.n_players
        ccw_n = (ray - 1) % n
        dr_ccw = obs.dernier_rempart_of_ray(ccw_n)
        if dr_ccw is not None:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if obs.machine_pos_status(ccw_n, mt) == (dr_ccw, 0):
                    val += 46.0
        cw_n = (ray + 1) % n
        dr_cw = obs.dernier_rempart_of_ray(cw_n)
        if dr_cw is not None:
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if obs.machine_pos_status(cw_n, mt) == (dr_cw, 0):
                    val += 20.0
    return val


def score_decision_options_centitrees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    decision: DecisionRequest,
    *,
    scorer: Any | None = None,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> list[float]:
    """Évalue toutes les options légales d'une décision V8 en centi-arbres (`100.0` = 1 arbre marginal)."""
    opts = decision.options
    if not opts:
        return []
    eff_weights = getattr(scorer, "weights", weights) if scorer is not None else weights
    eff_scorer = (
        scorer
        if scorer is not None
        else (score_target_b2 if eff_weights is DEFAULT_B2_WEIGHTS else make_b2_scorer(eff_weights))
    )
    dtype = decision.decision_type

    # --- 0. Fondations de Mise en place (§ 2.2.8) ---
    if dtype == DEC_SETUP_CROC_FONDATEUR:
        # p=4 protège l'Incursion immédiate de l'Abatteuse (p=3 -> p=4 en col 2 = 25 %) ; p=5 protège le Dernier Rempart
        pref = {4: 165.0, 5: 155.0, 3: 130.0, 2: 115.0, 1: 90.0}
        return [pref.get(int(p_c), 100.0) for p_c in opts]

    if dtype == DEC_SETUP_ALTERATION_FONDATRICE:
        # Altérer l'Abatteuse (p=3) l'empêche d'avancer en p=4/p=5 au T1 et la recule en p=2 !
        return [145.0 if int(mt) == MACHINE_ABATTEUSE else 135.0 for mt in opts]

    if dtype == DEC_SETUP_ESSAIM_FONDATEUR:
        # Poser 1 Insecte sous le Bulldozer (p=2) et 1 sous l'Abatteuse (p=3) arme le Harcèlement dès le Tour 1 !
        out_ef: list[float] = []
        for comb in opts:
            ps = tuple(int(x) for x in comb)
            sc = 80.0
            if 2 in ps:
                sc += 55.0
            if 3 in ps:
                sc += 65.0
            if len(set(ps)) == len(ps):
                sc += 20.0
            out_ef.append(sc)
        return out_ef

    # --- 1. Étape 1.3 : Orientation de la Vigie ---
    if dtype in (DEC_OISEAU_VIGIE_1_3, DEC_OISEAU_VIGIE_RAYON_RASE):
        best_r = select_best_vigie_target(obs, cfg, belief, allowed_opts=opts)
        out_v: list[float] = []
        for opt in opts:
            r_opt = int(opt)
            sc_v = 160.0 if r_opt == best_r else 95.0
            for p_c in range(1, cfg.p_max + 1):
                if not obs.is_route(r_opt, p_c):
                    sc_v += 18.0 * belief.parcel_strike_prob[r_opt * MAX_P + (p_c - 1)]
            out_v.append(sc_v)
        return out_v

    # --- 2. Étape 2 : Pose muette, Chamanes & Duel ---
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
            if isinstance(opt, tuple) and len(opt) >= 2 and isinstance(opt[1], tuple):
                sc_b = float(eff_scorer(obs, cfg, belief, opt[1], False))
                if opt[0] == "POSER_DEFINITIF" and not cfg.is_v90 and cfg.max_revision_passes > 0:
                    sc_b -= 15.0
                out_2.append(sc_b)
            elif isinstance(opt, tuple) and opt and opt[0] == "PASSER_IMPASSE":
                out_2.append(-250.0)
            else:
                out_2.append(float(eff_scorer(obs, cfg, belief, opt, False)))
        return out_2

    if dtype == DEC_REVISION_DEFENSEUR_2:
        p1, r_cur, p_cur, _ = obs.player_def_loc_public(obs.observer_seat, 1)
        cur_spot: tuple[Any, ...] | None = (
            ("FORET", r_cur, p_cur)
            if p1 == "FORET"
            else (
                ("LISIERE", r_cur)
                if p1 == "LISIERE"
                else (("REVE", r_cur) if p1 == "REVE" else (("DEPOT",) if p1 == "DEPOT" else None))
            )
        )
        held_fn = getattr(eff_scorer, "held_score", None)
        cur_val = (
            float(held_fn(obs, cfg, belief, cur_spot))
            if (held_fn is not None and cur_spot is not None)
            else (
                float(eff_scorer(obs, cfg, belief, cur_spot, False))
                if cur_spot is not None
                else 120.0
            )
        )
        out_rev: list[float] = []
        for opt in opts:
            act = opt[0]
            if act == "VERROUILLER_DEFINITIF":
                out_rev.append(cur_val + 24.0)
            elif act == "GARDER_REFLEXION":
                out_rev.append(cur_val + 18.0)
            elif act in ("DEPLACER_REFLEXION", "DEPLACER_DEFINITIF"):
                out_rev.append(float(eff_scorer(obs, cfg, belief, opt[1], False)))
            else:
                out_rev.append(cur_val)
        return out_rev

    if dtype == DEC_HUMAIN_CHAMAN_2_1:
        # Simuler la meilleure cible 2.1 de H pour choisir l'archétype optimal
        reves_on = [c for c in range(1, TRACK_LEN + 1) if obs.reve_at_case(c) > 0]
        pref_ch = CHAMAN_TAMBOUR
        if reves_on:
            best_c = min(reves_on)
            pref_ch = select_humain_chaman_2_1(obs, cfg, ("REVE", best_c))
        return [155.0 if int(opt) == pref_ch else 115.0 for opt in opts]

    if dtype == DEC_MAMMIFERE_DUEL_2:
        cur_duel = obs.duel_parcel

        def _duel_opt_sc(opt: Any) -> float:
            if not isinstance(opt, tuple) or opt[0] == "PASSER":
                if cur_duel is None:
                    return 60.0
                return 85.0 + _duel_parcel_score(obs, cfg, belief, cur_duel[0], cur_duel[1])
            return 88.0 + _duel_parcel_score(obs, cfg, belief, int(opt[1]), int(opt[2]))

        return [_duel_opt_sc(o) for o in opts]

    # --- 3. Étape 3 : Constructions ---
    if dtype == DEC_ORDRE_CONSTRUCTION_3_1:
        out_ord: list[float] = []
        for pair in opts:
            s_first = int(pair[0])
            tid_first, _, _ = obs.lisiere_tile_info(s_first)
            v_first = score_tile_construction_trees(
                obs, cfg, belief, tid_first, weights=eff_weights
            )
            out_ord.append(100.0 + 35.0 * v_first)
        return out_ord

    if dtype == DEC_CHOIX_GARDIEN_DECLENCHEUR:
        out_gd: list[float] = []
        for c_opt in opts:
            g_slot = obs.piste_gardiens[int(c_opt) - 1]
            if g_slot.tile_id is not None:
                out_gd.append(
                    100.0
                    + 40.0 * score_tile_recall_trees(obs, cfg, belief, g_slot.tile_id, weights=eff_weights)
                )
            else:
                out_gd.append(100.0)
        return out_gd

    if dtype == DEC_CHOIX_CASE_GARDIEN:
        return [
            80.0 + 100.0 * estimate_expected_gardien_triggers(obs, cfg, int(ic)) for ic in opts
        ]

    if dtype == DEC_PLACEMENT_NID_3_1:
        out_nid: list[float] = []
        for rp in opts:
            r_n, p_n = int(rp[0]), int(rp[1])
            idx = r_n * MAX_P + (p_n - 1)
            is_dr = obs.is_dernier_rempart(r_n, p_n)
            adj_reach = (
                (1 if obs.next_non_razed_towards_border(r_n, p_n) is not None else 0)
                + (1 if obs.next_non_razed_towards_heart(r_n, p_n) is not None else 0)
            )
            cr_risk = (
                belief.parcel_coupe_rase_prob[idx]
                if belief.parcel_coupe_rase_prob
                else (belief.parcel_strike_prob[idx] if is_dr else 0.0)
            )
            sc_n = (
                75.0
                + 32.0 * float(adj_reach)
                + 16.0 * float(obs.parcel_arbres(r_n, p_n))
                + (18.0 if p_n in (3, 4) else 0.0)
                - 130.0 * cr_risk
            )
            out_nid.append(sc_n)
        return out_nid

    # --- 4. Étape 4 — Temps 1 : Choix du dé de O (Dilemme 1 : Marche vs Ancrage) ---
    if dtype == DEC_OISEAU_CHOIX_DE_4_1:
        c_o = int(decision.context.get("card", 0))
        machines_o: list[tuple[int, int]] = []
        if 1 <= c_o <= 12:
            machines_o.append(unpack_machine_card(c_o))
        elif c_o == CARD_PATRON:
            revealed_m = {
                unpack_machine_card(obs.hand_of(s).card or 0)
                for s in range(obs.n_players)
                if s != obs.observer_seat and obs.hand_of(s).card is not None and 1 <= (obs.hand_of(s).card or 0) <= 12
            }
            for mt_o in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if (obs.observer_seat, mt_o) not in revealed_m:
                    pos_o, st_o = obs.machine_pos_status(obs.observer_seat, mt_o)
                    if st_o != MACHINE_STATUS_RETIRED and pos_o > 0:
                        machines_o.append((obs.observer_seat, mt_o))
        out_do: list[float] = []
        for d_opt in opts:
            col_d = int(d_opt)
            tot_u = sum(
                _eval_single_machine_column_centitrees(
                    obs, cfg, rm_o, mt_o, col_d, weights=eff_weights
                )
                for rm_o, mt_o in machines_o
            )
            out_do.append(tot_u)
        return out_do

    # --- 5. Étape 4 — Temps 2 : Sabotage / Défenseur saboteur ---
    if dtype == DEC_SABOTAGE_CIBLE_4_2:
        no_blank_sab = cfg.is_v81_or_v90
        out_sab: list[float] = []
        for cand in opts:
            rm, mt = int(cand[0]), int(cand[1])
            pos_cur, _st = obs.machine_pos_status(rm, mt)
            col_eng = obs.machine_engaged_col(rm, mt)
            prev_p = obs.next_non_razed_towards_border(rm, pos_cur)
            if prev_p is None:
                out_sab.append(0.0)
                continue
            patron_save = (
                70.0
                if (cfg.is_v90 and obs.patron_figurine_ray == rm and obs.parcel_arbres(rm, pos_cur) >= 1)
                else 0.0
            )
            if col_eng > 0:
                u_before = _eval_single_machine_column_centitrees(
                    obs, cfg, rm, mt, col_eng, weights=eff_weights
                )
                res_after = resolve_v8_strike_target_obs(obs, cfg, rm, prev_p, col_eng, m_type=mt)
                if res_after is None:
                    u_after = 80.0
                else:
                    tr_a, tp_a, s_a, sdr_a, tdr_a = res_after
                    is_alt_sab = no_blank_sab and obs.machine_has_alteration(rm, mt)
                    adv_sab = (
                        v9_tactic_advances_towards_heart(obs.v9_active_col_tactic(col_eng))
                        if cfg.is_v90
                        else col_advances_towards_heart(col_eng)
                    )
                    if (
                        not no_blank_sab
                        and mt == MACHINE_ABATTEUSE
                        and obs.parcel_arbres(tr_a, tp_a) == 0
                        and not tdr_a
                    ):
                        u_after = 120.0
                    elif (
                        obs.parcel_piege(tr_a, tp_a) == PIEGE_ACTIF
                        or (obs.parcel_defenseurs(tr_a, tp_a) + obs.parcel_insectes(tr_a, tp_a)) >= s_a
                    ):
                        u_after = 95.0
                    else:
                        u_after = -(180.0 if tdr_a else 75.0 * obs.parcel_arbres(tr_a, tp_a))
                    if (not is_alt_sab) and adv_sab and not sdr_a:
                        u_after -= 35.0
                gain_sab = max(15.0, u_after - u_before) + 28.0 * float(pos_cur) + patron_save
            else:
                dr = obs.dernier_rempart_of_ray(rm)
                gain_sab = (
                    42.0 * float(pos_cur)
                    + (35.0 if dr is not None and pos_cur == dr else 0.0)
                    + (16.0 if mt == MACHINE_BULLDOZER else 0.0)
                    + patron_save
                )
            out_sab.append(gain_sab)
        return out_sab

    # --- 6. Étape 4 — Temps 3a & 3b : Éclosion des Nids & Harcèlement ---
    if dtype == DEC_ORDRE_NID_4_3A:
        return [100.0 - float(idx) for idx, _ in enumerate(opts)]

    if dtype == DEC_ECLOSION_NID_4_3A:
        nid_r = int(decision.context.get("ray", 0))
        nid_p = int(decision.context.get("p", 1))
        no_blank_ec = cfg.is_v81_or_v90
        out_ec: list[float] = []
        for opt in opts:
            if opt[0] == "PASSER_RESERVE_VIDE":
                out_ec.append(25.0)
                continue
            dr, dp = int(opt[1]), int(opt[2])
            cur_ins = obs.parcel_insectes(dr, dp)
            cur_defs = obs.parcel_defenseurs(dr, dp)

            # 1) Opportunité de Harcèlement (V8 uniquement ; 0 Harcèlement en V9.0)
            harc_val = 0.0
            if not cfg.is_v90:
                active_m_here = [
                    (mt, obs.machine_engaged_col(dr, mt))
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if obs.machine_pos_status(dr, mt) == (dp, 0)
                    and obs.machine_engaged_col(dr, mt) > 0
                    and not obs.machine_is_harcelee(dr, mt)
                ]
                if active_m_here and cur_ins < len(active_m_here):
                    best_delta = 0.0
                    for mt_h, col_h in active_m_here:
                        u0 = _eval_single_machine_column_centitrees(
                            obs, cfg, dr, mt_h, col_h, weights=eff_weights
                        )
                        for dc in (col_h - 1, col_h + 1):
                            if 1 <= dc <= TRACK_LEN:
                                u1 = _eval_single_machine_column_centitrees(
                                    obs, cfg, dr, mt_h, dc, weights=eff_weights
                                )
                                best_delta = max(best_delta, u1 - u0)
                    harc_val = best_delta

            # 2) Opportunité immédiate de Parade à l'Étape 4.B/5 sur `(dr, dp)`
            parade_val = 0.0
            if obs.parcel_piege(dr, dp) != PIEGE_ACTIF:
                for r_m in range(obs.n_players):
                    for mt_m in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                        col_m = obs.machine_engaged_col(r_m, mt_m)
                        if col_m <= 0:
                            continue
                        if obs.reve_at_case(col_m) > 0 and obs.reve_choke_capacity(col_m) >= obs.count_markers_on_column(col_m):
                            continue
                        pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
                        if st_m == MACHINE_STATUS_RETIRED or pos_m <= 0:
                            continue
                        res_m = resolve_v8_strike_target_obs(obs, cfg, r_m, pos_m, col_m, m_type=mt_m)
                        if res_m is not None and (res_m[0], res_m[1]) == (dr, dp):
                            seuil_m = res_m[2]
                            t_dr_m = res_m[4]
                            if (
                                not no_blank_ec
                                and mt_m == MACHINE_ABATTEUSE
                                and obs.parcel_arbres(dr, dp) == 0
                                and not t_dr_m
                            ):
                                continue
                            if (cur_defs + cur_ins) == (seuil_m - 1):
                                pat_save = (
                                    90.0
                                    if (cfg.is_v90 and obs.patron_figurine_ray == dr and obs.parcel_arbres(dr, dp) >= 1)
                                    else 0.0
                                )
                                ent_b = 25.0 if (cfg.is_v90 and cur_defs >= 1) else 0.0
                                parade_val += (245.0 if t_dr_m else (85.0 * obs.parcel_arbres(dr, dp) + 55.0)) + pat_save + ent_b

            # 3) Valeur de positionnement futur
            has_any_m = any(
                obs.machine_pos_status(dr, mt) == (dp, 0)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            stage_val = (
                48.0
                + (34.0 if has_any_m and cur_ins == 0 else 0.0)
                + (22.0 if obs.is_dernier_rempart(dr, dp) and cur_ins == 0 else 0.0)
                + (8.0 if (dr, dp) == (nid_r, nid_p) else 0.0)
                - 18.0 * float(cur_ins)
            )

            reloc_cost = 0.0
            if opt[0] == "PRELEVER_ET_PONDRE":
                sr, sp = int(opt[3]), int(opt[4])
                reloc_cost = 45.0
                if any(
                    obs.machine_pos_status(sr, mt) == (sp, 0)
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    reloc_cost += 65.0
                if obs.is_dernier_rempart(sr, sp) and obs.parcel_insectes(sr, sp) <= 1:
                    reloc_cost += 50.0

            out_ec.append(max(harc_val, parade_val) + stage_val - reloc_cost)
        return out_ec

    if dtype == DEC_HARCELEMENT_4_3B:
        out_h: list[float] = []
        # Coût d'opportunité de dépenser 1 Insecte : ~42 centi-arbres (+ garde si l'Insecte est requis pour parer sur sa parcelle !)
        for opt in opts:
            if opt[0] == "PASSER":
                out_h.append(42.0)
                continue
            _, rm, mt, dst_col = opt
            rm_i, mt_i, dc_i = int(rm), int(mt), int(dst_col)
            cur_col = obs.machine_engaged_col(rm_i, mt_i)
            u_cur = _eval_single_machine_column_centitrees(
                obs, cfg, rm_i, mt_i, cur_col, weights=eff_weights
            )
            u_dst = _eval_single_machine_column_centitrees(
                obs, cfg, rm_i, mt_i, dc_i, weights=eff_weights
            )
            trig_bonus = 35.0 if obs.gardien_upright_at_case(TRIG_INSECTE) else 4.0
            out_h.append((u_dst - u_cur) + trig_bonus)
        return out_h

    # --- 7. Étape 4 — Temps 4 : Rêves (Étouffement, Envoûtement, Inhalation) ---
    if dtype == DEC_REVE_ETOUFFER_4_4:
        col_c = int(decision.context.get("col", 1))
        out_et: list[float] = []
        for combo in opts:
            saved_c = 0.0
            for rm, mt in combo:
                u_stay = _eval_single_machine_column_centitrees(
                    obs, cfg, int(rm), int(mt), col_c, weights=eff_weights
                )
                # Étouffer retire la machine de la piste (équivalent utilité +135 centi-arbres vs `u_stay`)
                saved_c += max(20.0, 135.0 - u_stay)
            out_et.append(saved_c)
        return out_et

    if dtype == DEC_ENVOUTEMENT_4_4:
        out_env: list[float] = []
        for rm, mt in opts:
            rm_i, mt_i = int(rm), int(mt)
            pos_e, _ = obs.machine_pos_status(rm_i, mt_i)
            dr_e = obs.dernier_rempart_of_ray(rm_i)
            sc_e = (
                80.0
                + 30.0 * float(pos_e)
                + (35.0 if dr_e is not None and pos_e == dr_e else 0.0)
                + (18.0 if mt_i == MACHINE_BULLDOZER else 0.0)
            )
            out_env.append(sc_e)
        return out_env

    if dtype == DEC_REVE_INHALATION_4_4:
        # Dilemme 5 : INHALER (Repousse définitive + Sommeil + immunité Patron) vs MAINTENIR_COL_1
        tid = str(decision.context.get("tile_id", "R1"))
        rep_trees = score_tile_recall_trees(obs, cfg, belief, tid, weights=eff_weights)
        _g_rep, r_rep, n_rep = obs.count_rooted_by_family()
        som_req = cfg.sommeil_required_threshold()
        no_blank_inh = cfg.is_v81_or_v90
        joker = 0 if (no_blank_inh or (cfg.v81_nid_joker_min_threshold_3 and som_req < 3)) else min(1, n_rep)
        closes_sommeil_now = (
            not obs.post_early_victory
            and som_req > 0
            and obs.tour >= cfg.early_end_min_tour()
            and obs.tour <= (6 if cfg.is_v90 else 7)
            and (r_rep + 1 + joker) >= som_req
        )
        active_reves_cnt = sum(1 for c in range(1, TRACK_LEN + 1) if obs.reve_at_case(c) > 0)
        rem_turns_after = max(0, cfg.max_turns - obs.tour)
        gov_p = SYNERGY_META[tid][1]
        gov_seat = cfg.seat_of_peuple(gov_p)
        under_patron_risk = gov_seat is not None and obs.is_ray_under_patron_inspection(gov_seat)

        inhale_sc = 82.0 * rep_trees + (38.0 if under_patron_risk else 0.0)
        if closes_sommeil_now and eff_weights.hoard_active_tiles_bias < 1.0:
            inhale_sc += 650.0 * eff_weights.early_victory_drive
        elif (
            not obs.post_early_victory
            and som_req > 0
            and obs.tour <= (6 if cfg.is_v90 else 7)
            and (r_rep + joker) < som_req
        ):
            inhale_sc += 62.0 * eff_weights.early_victory_drive
        if obs.tour >= cfg.max_turns:
            inhale_sc += 260.0
        elif obs.tour == cfg.max_turns - 1:
            inhale_sc += 95.0

        col1_next_worth = (
            (58.0 if obs.tour < 5 else 38.0) * float(min(3, rem_turns_after))
            + (32.0 if "E" in cfg.peuples and obs.alteration_reserve > 0 and rem_turns_after >= 1 else 0.0)
            + (28.0 if active_reves_cnt == 1 and rem_turns_after >= 2 else 0.0)
            + 90.0 * eff_weights.hoard_active_tiles_bias
        )
        return [inhale_sc if opt == "INHALER" else col1_next_worth for opt in opts]

    # --- 8. Étape 4.B / 5.8 : Démontage par Le Patron ---
    if dtype == DEC_PATRON_DEMONTAGE_5_8:
        out_pat: list[float] = []
        for sl in opts:
            tid_p, _, _ = obs.lisiere_tile_info(int(sl))
            fam_p, _, num_p = SYNERGY_META[tid_p]
            loss = 100.0 * score_tile_construction_trees(
                obs, cfg, belief, tid_p, weights=eff_weights
            )
            if fam_p == FAMILLE_REVE:
                col_p = next((c for c in range(1, 7) if obs.reve_at_case(c) == num_p), 6)
                loss += float(7 - col_p) * 28.0
            elif fam_p == FAMILLE_GARDIEN:
                tilted_p = any(
                    g.gardien_num == num_p and g.tilted for g in obs.piste_gardiens
                )
                if tilted_p and obs.tour <= (6 if cfg.is_v90 else 7):
                    loss += 45.0
            out_pat.append(-loss)
        return out_pat

    # --- 9. Étape 5.1 / 6.1 : Accalmie ---
    if dtype == DEC_ACCALMIE_6_1:
        g_rep, r_rep, n_rep = obs.count_rooted_by_family()
        ev_req = cfg.eveil_required_threshold()
        som_req = cfg.sommeil_required_threshold()
        no_blank_acc = cfg.is_v81_or_v90
        rem_after = max(0, cfg.max_turns - obs.tour)
        cur_croc = obs.croc_parcel
        cur_croc_val = (
            _parcel_future_trap_value_centitrees(obs, cfg, cur_croc[0], cur_croc[1])
            if cur_croc is not None
            else 0.0
        )
        has_gardien_root_opt = any(o[0] == "ENRACINER_GARDIEN" for o in opts)
        own_peuple = cfg.peuples[obs.observer_seat]
        own_prio = PEUPLE_DRAW_PRIORITY[own_peuple]

        def _sab_blocks_downstream_root(r_inf: int, p_inf: int) -> bool:
            n_p = obs.n_players
            if (
                obs.tour >= 6
                and obs.parcel_has_nid(r_inf, p_inf)
                and obs.parcel_defenseurs(r_inf, p_inf) <= 1
                and "I" in cfg.peuples
                and PEUPLE_DRAW_PRIORITY["I"] > own_prio
            ):
                return True
            for sl_i, tid_i in enumerate(cfg.lisiere_slots):
                fam_i, gov_i, num_i = SYNERGY_META[tid_i]
                if fam_i != FAMILLE_GARDIEN or PEUPLE_DRAW_PRIORITY[gov_i] <= own_prio:
                    continue
                if obs.lisiere_tile_info(sl_i)[1] != LISIERE_CONSTRUCTED:
                    continue
                if not any(g.gardien_num == num_i and g.tilted for g in obs.piste_gardiens):
                    continue
                r0 = sl_i // 2
                r1 = (r0 + 1) % n_p
                if r_inf in (r0, r1):
                    defs_pair = sum(
                        obs.parcel_defenseurs(rb, px)
                        for rb in (r0, r1)
                        for px in range(1, cfg.p_max + 1)
                    )
                    if defs_pair <= 1:
                        return True
            return False

        out_acc: list[float] = []
        for opt in opts:
            act = opt[0]
            if act == "PASSER":
                out_acc.append(20.0)
                continue
            if act == "INFILTRER_SABOTAGE":
                r_inf, p_inf = int(opt[1]), int(opt[2])
                if _sab_blocks_downstream_root(r_inf, p_inf):
                    out_acc.append(-120.0)
                    continue
                base_sab_t = {1: 86.0, 2: 78.0, 3: 68.0, 4: 54.0, 5: 18.0, 6: -18.0}.get(obs.tour, -50.0)
                furt_b = (
                    24.0
                    if (
                        obs.tour <= 5
                        and cfg.nb_animaux_sauvages >= 1
                        and any(
                            obs.piste_gardiens[c - 1].gardien_num > 0 and not obs.piste_gardiens[c - 1].tilted
                            for c in V9_TRIG_TO_CASES[V9_TRIG_FURTIVITE]
                        )
                    )
                    else 0.0
                )
                pos_pen = 16.0 if (obs.is_dernier_rempart(r_inf, p_inf) or obs.parcel_has_nid(r_inf, p_inf)) else (-8.0 if p_inf <= 2 else 0.0)
                out_acc.append((base_sab_t + furt_b - pos_pen) * max(0.45, eff_weights.forest_parade_mult))
                continue
            if act == "POSER_PIEGE_R":
                r_a, p_a = int(opt[1]), int(opt[2])
                out_acc.append(
                    (_parcel_future_trap_value_centitrees(obs, cfg, r_a, p_a) + 14.0)
                    * max(0.35, eff_weights.forest_parade_mult)
                )
                continue
            if act == "DEPLACER_PIEGE_R":
                sr_a, sp_a, dr_a, dp_a = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
                old_v = _parcel_future_trap_value_centitrees(obs, cfg, sr_a, sp_a)
                new_v = _parcel_future_trap_value_centitrees(obs, cfg, dr_a, dp_a)
                net_v = (new_v - old_v) if (has_gardien_root_opt and old_v >= 45.0) else (12.0 + new_v - old_v)
                out_acc.append(net_v * max(0.35, eff_weights.forest_parade_mult))
                continue
            if act == "POSER_PIEGE_PERSO":
                r_a, p_a = int(opt[1]), int(opt[2])
                out_acc.append(
                    _parcel_future_trap_value_centitrees(obs, cfg, r_a, p_a)
                    * max(0.35, eff_weights.forest_parade_mult)
                )
                continue
            if act == "POSER_CROC":
                r_c, p_c = int(opt[1]), int(opt[2])
                new_v = _parcel_future_trap_value_centitrees(obs, cfg, r_c, p_c)
                if cfg.is_v81 and has_gardien_root_opt and cur_croc is not None and cur_croc_val >= 45.0:
                    net_v = new_v - cur_croc_val
                else:
                    own_bonus = 16.0 if r_c == obs.observer_seat else 6.0
                    net_v = (
                        (20.0 + (new_v - cur_croc_val) + own_bonus)
                        if cur_croc is not None
                        else (new_v + own_bonus)
                    )
                out_acc.append(net_v * max(0.35, eff_weights.forest_parade_mult))
                continue
            if act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                if eff_weights.hoard_active_tiles_bias >= 1.5:
                    out_acc.append(-80.0)
                    continue
                sl_idx = int(opt[1])
                tid_a, _, _ = obs.lisiere_tile_info(sl_idx)
                rep_g = score_tile_recall_trees(obs, cfg, belief, tid_a, weights=eff_weights)
                is_nid = act == "ENRACINER_NID"

                new_g = g_rep + (0 if is_nid else 1)
                new_n = n_rep + (1 if is_nid else 0)
                jok = (
                    0
                    if (no_blank_acc or (cfg.v81_nid_joker_min_threshold_3 and ev_req < 3))
                    else min(1, new_n)
                )
                jok_s = (
                    0
                    if (no_blank_acc or (cfg.v81_nid_joker_min_threshold_3 and som_req < 3))
                    else min(1, new_n)
                )

                wins_eveil_right_now = (
                    not obs.post_early_victory
                    and ev_req > 0
                    and obs.tour >= cfg.early_end_min_tour()
                    and (not cfg.is_v90 or obs.tour <= 6)
                    and not obs.tour_marker_tilted
                    and (new_g + jok) >= ev_req
                )
                wins_sommeil_right_now = (
                    not no_blank_acc
                    and is_nid
                    and not obs.post_early_victory
                    and som_req > 0
                    and obs.tour >= cfg.early_end_min_tour()
                    and (r_rep + jok_s) >= som_req
                )
                if wins_eveil_right_now or wins_sommeil_right_now:
                    out_acc.append(880.0 * eff_weights.early_victory_drive + 60.0 * rep_g)
                    continue

                last_acc = 58.0 if (cfg.is_v90 and obs.tour == 6) else (42.0 if obs.tour == 7 else 0.0)
                root_sc = 78.0 * rep_g + last_acc
                if not is_nid:
                    cur_jok = 0 if no_blank_acc else min(1, n_rep)
                    if not obs.post_early_victory and ev_req > 0 and (g_rep + cur_jok) < ev_req:
                        root_sc += 58.0 * eff_weights.early_victory_drive
                        if cfg.is_v90 and obs.tour <= 5 and g_rep < ev_req:
                            root_sc += 34.0 + (20.0 if new_g >= ev_req else 0.0)
                    else:
                        root_sc += 18.0
                    if cfg.is_v90:
                        root_sc += 18.0
                    if (cfg.is_v81 and cur_croc is not None and obs.observer_seat == cfg.seat_of_peuple("R")) or (
                        cfg.is_v90 and obs.observer_seat == cfg.seat_of_peuple("R") and obs.r_trap_reserve == 0
                    ):
                        root_sc += 55.0
                else:
                    opp_nid = 38.0 * float(rem_after)
                    joker_val = (
                        0.0
                        if no_blank_acc
                        else (
                            88.0 * eff_weights.early_victory_drive
                            if (not obs.post_early_victory and n_rep == 0)
                            else 0.0
                        )
                    )
                    root_sc += joker_val - opp_nid
                out_acc.append(root_sc)
                continue
            out_acc.append(15.0)
        return out_acc

    if dtype == DEC_EFFET_TUILE:
        return [100.0 - float(i) for i in range(len(opts))]

    return [100.0 for _ in opts]


def _duel_parcel_score(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    r: int,
    p: int,
) -> float:
    if obs.is_route(r, p):
        return -100.0
    dr = obs.dernier_rempart_of_ray(r)
    val = 0.0
    if not (cfg.probe_duel_entry_only or cfg.is_v90) and dr is not None and p < dr:
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos_m, st_m = obs.machine_pos_status(r, mt)
            if st_m != MACHINE_STATUS_RETIRED and pos_m == p and not obs.machine_has_alteration(r, mt):
                val += 55.0 + (22.0 if p == dr - 1 else 0.0)
    prev_p = obs.next_non_razed_towards_border(r, p)
    if prev_p is not None:
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos_m, st_m = obs.machine_pos_status(r, mt)
            if st_m != MACHINE_STATUS_RETIRED and pos_m == prev_p and not obs.machine_has_alteration(r, mt):
                val += 52.0 + (35.0 if dr == p else 0.0)
    idx = r * MAX_P + (p - 1)
    sp = belief.parcel_strike_prob[idx]
    cur_def = obs.parcel_defenseurs(r, p) + obs.parcel_insectes(r, p)
    if obs.parcel_piege(r, p) != PIEGE_ACTIF and cur_def < belief.parcel_expected_seuil[idx] and sp > 0.35:
        val -= 45.0 * sp
    return val


def _pick_argmax_centitrees(
    obs: PlayerObservation,
    cfg: GameConfig,
    opts: tuple[Any, ...],
    scores: list[float],
) -> Any:
    best_idx = 0
    best_sc = scores[0]
    best_tb = -1
    for idx in range(1, len(opts)):
        sc = scores[idx]
        if sc > best_sc + 1e-9:
            best_sc = sc
            best_idx = idx
            best_tb = -1
        elif abs(sc - best_sc) <= 1e-9:
            if best_tb < 0:
                best_tb = rand_u64(
                    cfg.exp_seed,
                    cfg.rep_id,
                    SRC_BOT_TIEBREAK,
                    obs.tour,
                    obs.observer_seat,
                    (obs.step * 64 + best_idx) & 0xFFFFFFFF,
                )
            tb = rand_u64(
                cfg.exp_seed,
                cfg.rep_id,
                SRC_BOT_TIEBREAK,
                obs.tour,
                obs.observer_seat,
                (obs.step * 64 + idx) & 0xFFFFFFFF,
            )
            if tb > best_tb:
                best_tb = tb
                best_idx = idx
    return opts[best_idx]


class BotB1:
    """Agent coopératif de découverte B1 (`k = 1`, softmax `tau_b1`)."""

    @staticmethod
    def choose(
        obs: PlayerObservation,
        decision: DecisionRequest,
        cfg: GameConfig,
        *,
        tau_b1: float = DEFAULT_TAU_B1,
    ) -> Any:
        opts = decision.options
        assert len(opts) >= 1
        if len(opts) == 1:
            return opts[0]
        bel = build_belief_summary(obs, cfg, infer_ally_signals=True)
        sc_b1 = score_target_b1 if tau_b1 == DEFAULT_TAU_B1 else make_b1_scorer(tau_b1)
        scores = score_decision_options_centitrees(obs, cfg, bel, decision, scorer=sc_b1)
        idx = softmax_select_index(scores, tau_b1, cfg, obs, obs.step)
        return opts[idx]


class BotB2:
    """Agent coopératif cœur de cible B2 (`k = 2`, monnaie arbres unifiée)."""

    @staticmethod
    def choose(
        obs: PlayerObservation,
        decision: DecisionRequest,
        cfg: GameConfig,
        *,
        weights: B2Weights = DEFAULT_B2_WEIGHTS,
        infer_ally_signals: bool = True,
        emit_private_signals: bool = True,
    ) -> Any:
        _ = emit_private_signals
        opts = decision.options
        assert len(opts) >= 1
        if len(opts) == 1:
            return opts[0]
        bel = build_belief_summary(obs, cfg, infer_ally_signals=infer_ally_signals)
        scores = score_decision_options_centitrees(
            obs, cfg, bel, decision, weights=weights
        )
        return _pick_argmax_centitrees(obs, cfg, opts, scores)


class BotBCourse:
    """Posture stratégique `B_Course` : course prioritaire aux victoires anticipées Sommeil / Éveil (§ 1.2.1)."""

    @staticmethod
    def choose(obs: PlayerObservation, decision: DecisionRequest, cfg: GameConfig) -> Any:
        return BotB2.choose(obs, decision, cfg, weights=COURSE_B2_WEIGHTS)


class BotBPrepa:
    """Posture stratégique `B_Prepa` : préparation / thésaurisation pure sans parer (§ 1.2.1)."""

    @staticmethod
    def choose(obs: PlayerObservation, decision: DecisionRequest, cfg: GameConfig) -> Any:
        return BotB2.choose(obs, decision, cfg, weights=PREPA_B2_WEIGHTS)


def choose_b1(
    state: GameState, decision: DecisionRequest, *, tau_b1: float = DEFAULT_TAU_B1
) -> Any:
    obs = state.get_observation(decision.decideur)
    return BotB1.choose(obs, decision, state.cfg, tau_b1=tau_b1)


def choose_b2(
    state: GameState,
    decision: DecisionRequest,
    *,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> Any:
    obs = state.get_observation(decision.decideur)
    return BotB2.choose(obs, decision, state.cfg, weights=weights)


def choose_b_course(state: GameState, decision: DecisionRequest) -> Any:
    return choose_b2(state, decision, weights=COURSE_B2_WEIGHTS)


def choose_b_prepa(state: GameState, decision: DecisionRequest) -> Any:
    return choose_b2(state, decision, weights=PREPA_B2_WEIGHTS)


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
    gardien_reve_rollouts: int = 4,
    tau_b1: float = DEFAULT_TAU_B1,
    bot_label: str = "B2",
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    if is_b2:
        scorer: Any = (
            score_target_b2
            if weights is DEFAULT_B2_WEIGHTS
            else make_b2_scorer(
                weights, retreat_orphans=(weights.hoard_active_tiles_bias < 1.0)
            )
        )
    else:
        scorer = score_target_b1 if tau_b1 == DEFAULT_TAU_B1 else make_b1_scorer(tau_b1)

    if is_b2 and counterfactual_open_paravents:
        chooser = choose_b2_open
    elif is_b2 and weights is DEFAULT_B2_WEIGHTS:
        chooser = choose_b2
    elif is_b2:

        def _choose_b2_w(st_in: GameState, dec_in: DecisionRequest) -> Any:
            return choose_b2(st_in, dec_in, weights=weights)

        chooser = _choose_b2_w
    else:

        def _choose_b1_tau(st_in: GameState, dec_in: DecisionRequest) -> Any:
            return choose_b1(st_in, dec_in, tau_b1=tau_b1)

        chooser = choose_b1 if tau_b1 == DEFAULT_TAU_B1 else _choose_b1_tau

    def _post_rev_crn(st_now: GameState) -> int:
        mv = 0
        if counterfactual_open_paravents:
            mv += polish_open_step2_allocations(
                st_now, chooser=chooser, telemetry=telemetry
            )
        elif gardien_reve_rollouts > 0 and weights is DEFAULT_B2_WEIGHTS:
            mv += arbitrate_step2_gardien_reve_crn(
                st_now,
                chooser=chooser,
                n_rollouts=gardien_reve_rollouts,
                telemetry=telemetry,
            )
        return mv

    post_hook = (
        _post_rev_crn
        if (is_b2 and (counterfactual_open_paravents or (gardien_reve_rollouts > 0 and weights is DEFAULT_B2_WEIGHTS)))
        else None
    )
    eff_k_passes = k_max_passes if k_max_passes is not None else (2 if is_b2 else 1)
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
                k_max_passes=eff_k_passes,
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
    k_max_passes: int | None = 1,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    tau_b1: float = DEFAULT_TAU_B1,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Exécute une partie complète pilotée par B1 (Ticks 1..3 + k=1 + softmax `tau_b1`)."""
    return _play_game_cooperative(
        state,
        is_b2=False,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        gardien_reve_rollouts=0,
        tau_b1=tau_b1,
        bot_label="B1",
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
    gardien_reve_rollouts: int = 2,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Exécute une partie complète pilotée par B2 (monnaie arbres V8 + révision coopérative)."""
    return _play_game_cooperative(
        state,
        is_b2=True,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        weights=weights,
        gardien_reve_rollouts=gardien_reve_rollouts,
        bot_label="B2",
        on_decision=on_decision,
    )


def play_game_b_course(
    state: GameState,
    *,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Exécute une partie complète sous la posture `B_Course` (course aux victoires anticipées, § 1.2.1)."""
    return _play_game_cooperative(
        state,
        is_b2=True,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        weights=COURSE_B2_WEIGHTS,
        gardien_reve_rollouts=0,
        bot_label="B_COURSE",
        on_decision=on_decision,
    )


def play_game_b_prepa(
    state: GameState,
    *,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    chassis_id: int = -1,
    telemetry: Any | None = None,
    on_decision: DecisionCallback | None = None,
) -> GameOver:
    """Exécute une partie complète sous la posture `B_Prepa` (thésaurisation pure sans parer, § 1.2.1)."""
    return _play_game_cooperative(
        state,
        is_b2=True,
        k_max_passes=k_max_passes,
        max_steps=max_steps,
        chassis_id=chassis_id,
        telemetry=telemetry,
        weights=PREPA_B2_WEIGHTS,
        gardien_reve_rollouts=0,
        bot_label="B_PREPA",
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
    gardien_reve_rollouts: int = 2,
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
        bot_label="B2_OPEN",
        on_decision=on_decision,
    )
