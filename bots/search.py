"""Famille A : SearchReferenceAgent (faisceau en Concertation + mondes de croyance en Silence)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace as dataclass_replace
from typing import Any

from bots.agents import (
    HeuristicParameterizedAgent,
    _action_tie_key,
    _candidat_confirm_assignments,
    _canonical_choice_key,
    _d2ter_active_reve_score,
    _d2ter_reve_die_cost,
    _derniere_accalmie_dispute_counts,
    _humains_engagement_reve_ready_2places,
    _is_couchee_machine_piece,
    _strip_hidden_ablation,
    _tile_build_eff_turns,
    _visible_machine_col_counts,
    _visible_threat_for_ray,
    _volet3a_forest_parade_bonus,
    candidat_fast_default_choice,
    candidat_fast_finish_turn,
    compute_wave2_confirm_assignments,
    est_sortie_protege,
)
from bots.beliefs import sample_belief_worlds
from bots.valuation import (
    DEFAULT_WEIGHTS,
    ObjectiveMode,
    ValueWeights,
    effective_avance_steps,
    effective_combat_seuil,
    effective_parcel_defense,
    evaluate_state,
    facteur_infiltration_machines_debout,
    frontier_aura_pressure_score,
    pawns_needed_for_parade,
    prime_couche_machine,
    prime_recul_super_parade,
    ray_frontier_auras,
    score_nid_parcel_choice,
    score_reve_glide_target,
)
from bots.veille import lire_la_veillee
from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    UNIVERSAL_RANK,
)
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.core import (
    Action,
    ConcertationDecision,
    _reveal_and_apply_toucan,
    advance_until_decision,
    apply_accalmie_action,
    apply_concertation_choice,
    apply_decision,
    finish_accalmie,
    init_turn_cursor,
    list_legal_wave_actions,
    play_from_cursor,
    query_concertation_decision,
    reconstruct_open_state,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step5b_menage_ou_decompte,
    wave1_tile_allowed,
)
from engine.regles import (
    check_triomphe_outcome,
    max_col_oubli_reve,
    tile_auto_roots_clairiere_on_eclosion,
    tile_coeur_defense_bonus,
    tile_glides_per_defender,
)
from engine.rng import (
    MACHINE_ABATTEUSE,
    PIECE_KIND_MACHINE,
    BagPiece,
    GameScenario,
    _derive_seed,
)
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameState,
    PlayerObservation,
    TurnCursor,
)


class _RolloutPartnerPolicy(HeuristicParameterizedAgent):
    """Politique partenaire rapide (Niveau 1, sans recherche récursive) pour les simulations internes."""

    def __init__(
        self,
        bot_seed: int = 0,
        *,
        objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
        weights: ValueWeights = DEFAULT_WEIGHTS,
        target_ratio: float = 0.65,
        pairing_convention: bool = True,
        convention_entraide: bool | None = None,
        tile_pose_bonus: float | None = None,
        sonde_coeur_atele: bool = False,
        sonde_gardiens_v1: bool = False,
        sonde_clairiere_audace: bool = False,
    ) -> None:
        super().__init__(
            bot_seed=bot_seed,
            horizon=3,
            partner_reasoning=1,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            pairing_convention=pairing_convention,
            convention_entraide=convention_entraide,
            tile_pose_bonus=tile_pose_bonus,
            sonde_coeur_atele=sonde_coeur_atele,
            sonde_gardiens_v1=sonde_gardiens_v1,
            sonde_clairiere_audace=sonde_clairiere_audace,
            _skip_hidden_map=True,
        )

    def _probe_tile_special_value(
        self, obs: PlayerObservation, tile_id: str
    ) -> float:
        """Version O(1) pour éviter la récursion coûteuse dans les rollouts."""
        to = obs.tile(tile_id)
        if to.is_neutralized:
            return 0.0
        cfg = obs.config
        td = CATALOG_30_TILES[tile_id]
        if td.is_voluntary_gardien and to.status == STATUS_ACTIF:
            k_g = tile_glides_per_defender(cfg, tile_id)
            if k_g >= 1:
                t_map = {t.tile_id: t for t in obs.tiles}
                act_reves = [
                    t_r
                    for t_r in obs.tiles
                    if t_r.status == STATUS_ACTIF
                    and CATALOG_30_TILES[t_r.tile_id].famille == FAMILLE_REVE
                    and t_r.reve_col > 0
                ]
                if not act_reves:
                    return 0.0
                v_cols = _visible_machine_col_counts(obs)
                best_g = max(
                    score_reve_glide_target(
                        cfg,
                        obs.tour,
                        obs.col_sombre,
                        obs.patron_ray is not None,
                        obs.rayons,
                        t_map,
                        t_r.tile_id,
                        k_g,
                        visible_machine_cols=v_cols,
                    )
                    for t_r in act_reves
                )
                return max(0.35, best_g / 20.0)
            return 0.9
        if td.is_voluntary_gardien and to.status == STATUS_A_CONSTRUIRE:
            base_v = 0.8 if obs.tour <= 5 else (0.3 if obs.tour == 6 else 0.0)
            if obs.tour <= 5 and tile_glides_per_defender(cfg, tile_id) >= 2:
                base_v += 0.45
            return base_v
        if td.famille == FAMILLE_REVE:
            return 0.65
        if to.status == STATUS_A_CONSTRUIRE and obs.tour <= 5:
            aura_p = frontier_aura_pressure_score(cfg, tile_id, obs.rayons, obs.tour)
            if aura_p > 0.0:
                return max(0.65, 0.70 + 0.95 * aura_p)
            if tile_auto_roots_clairiere_on_eclosion(cfg, tile_id):
                return 1.10
        return 0.5

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        pool = non_pass if non_pass else list(options)
        if context == "STEP3_NID_PARCEL":
            return max(
                pool,
                key=lambda o: (
                    score_nid_parcel_choice(
                        obs.config,
                        tile_id,
                        obs.rayons,
                        obs.reserve_insectes,
                        int(o[1]),
                        int(o[2]),
                        obs.tour,
                    ),
                    int(o[2]),
                    -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                ),
            )
        if pool and pool[0][0] == "GLISSER":
            k_g = tile_glides_per_defender(obs.config, tile_id)
            if k_g >= 1:
                t_map = {t.tile_id: t for t in obs.tiles}
                v_cols = _visible_machine_col_counts(obs)
                return max(
                    pool,
                    key=lambda o: (
                        score_reve_glide_target(
                            obs.config,
                            obs.tour,
                            obs.col_sombre,
                            obs.patron_ray is not None,
                            obs.rayons,
                            t_map,
                            str(o[1]),
                            k_g,
                            visible_machine_cols=v_cols,
                        ),
                        -CATALOG_30_TILES[str(o[1])].num,
                    ),
                )
        if context == "STEP3_SIFFLEUR_COL":
            return max(pool, key=lambda o: int(o[1]))
        if context in ("STEP4A3_INSECTE_1", "STEP4A3_INSECTE_2"):
            for o in pool:
                if o[0] == "SOURCE_RESERVE":
                    return o
            return options[0]
        if context in ("STEP4A3_COLIBRI_1", "STEP4A3_COLIBRI_2"):
            res_opts = [o for o in pool if o[0] == "COLIBRI_RESERVE"]
            if res_opts:
                return max(
                    res_opts,
                    key=lambda o: (
                        int(o[2]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                    ),
                )
            return options[0]
        if context == "STEP4A2_ACTIVISTE":
            res_opts = [o for o in pool if o[0] == "ACTIVISTE_RESERVE"]
            if res_opts:
                return max(
                    res_opts,
                    key=lambda o: (
                        int(o[2]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                    ),
                )
            return options[0]
        return pool[0]

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        _ = (obs, context)
        return tuple(sorted(items))

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if len(legal_actions) <= 1 or not obs.paravents_ouverts:
            return ("PASSER",)
        enr_acts = [a for a in legal_actions if a[0] == "ENRACINER"]
        if not enr_acts:
            return ("PASSER",)
        quorum = lire_la_veillee(obs.config, obs.tiles).joueurs_a_reunir()
        sanc_dispo = 0
        cur_syms = 0
        sym_g, sym_r, sym_n = obs.config.repousse_symbols
        for to in obs.tiles:
            fam = CATALOG_30_TILES[to.tile_id].famille
            if to.status == STATUS_EN_REPOUSSE:
                if fam in (FAMILLE_GARDIEN, FAMILLE_NID):
                    cur_syms += sym_g if fam == FAMILLE_GARDIEN else sym_n
                    if not to.repousse_epuisee:
                        sanc_dispo += 1
                elif fam == FAMILLE_REVE:
                    cur_syms += sym_r
        want_sanctuary = (
            not obs.config.disable_triomphe
            and not obs.post_triomphe
            and self.objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE
            and obs.tour <= 6
            and not all(obs.col_sombre)
            and sanc_dispo < quorum + 1
        )
        tot_souches = sum(r.total_souches for r in obs.rayons)
        seen_tids: set[str] = set()
        for act in enr_acts:
            tid = str(act[1])
            if tid in seen_tids:
                continue
            seen_tids.add(tid)
            to_act = obs.tile(tid)
            if to_act.lent_mini_to_seat is not None:
                continue
            if to_act.is_neutralized and obs.tour < 7:
                return act
            fam = CATALOG_30_TILES[tid].famille
            if want_sanctuary and fam in (FAMILLE_GARDIEN, FAMILLE_NID):
                return act
            if obs.tour >= 7 and tot_souches > cur_syms:
                return act
        return ("PASSER",)


def _hist_canon_key(
    peuples: tuple[str, ...], hist: tuple[tuple[tuple[Any, ...], Any], ...]
) -> tuple[tuple[Any, ...], ...]:
    return tuple(_canonical_choice_key(peuples, ch) for _, ch in hist)


def _dedup_decision_choices(
    state: GameState, dec: ConcertationDecision, max_children: int
) -> list[Any]:
    """Réduit les variantes redondantes et borne le branchement de chaque nœud du faisceau."""
    if dec.callback_kind == "ORDER":
        return [dec.order_items, tuple(reversed(dec.order_items))]

    peuples = state.config.peuples
    choices = sorted(
        dec.choices, key=lambda c: _canonical_choice_key(peuples, c)
    )
    if dec.callback_kind == "ACCALMIE":
        seen: set[tuple[Any, ...]] = set()
        deduped: list[Any] = []
        for act in choices:
            if act[0] == "ENRACINER":
                dk: tuple[Any, ...] = ("ENRACINER", str(act[1]))
            elif act[0] == "INFILTRER":
                dk = ("INFILTRER",)
            elif act[0] == "TENDRE_PIEGE":
                src = act[3]
                src_k = (
                    (-1, -1)
                    if src == "RESERVE"
                    else (UNIVERSAL_RANK[peuples[int(src[0])]], int(src[1]))
                )
                dk = (
                    "TENDRE_PIEGE",
                    src_k,
                    UNIVERSAL_RANK[peuples[int(act[4])]],
                    int(act[5]),
                )
            else:
                dk = (str(act[0]),)
            if dk not in seen:
                seen.add(dk)
                deduped.append(act)
        choices = deduped

    if len(choices) <= max_children:
        return choices

    # Pré-filtrage rapide en gardant toujours PASSER/ARRETER et les choix canoniques depuis la réserve
    keep_first = [c for c in choices if c[0] in ("PASSER", "ARRETER")]
    res_pref = [
        c
        for c in choices
        if c[0] in ("SOURCE_RESERVE", "COLIBRI_RESERVE", "ACTIVISTE_RESERVE")
        or (c[0] == "TENDRE_PIEGE" and c[3] == "RESERVE")
        or (c[0] == "ENRACINER")
    ]
    others = [
        c
        for c in choices
        if c not in keep_first and c not in res_pref
    ]

    def _fast_opt_rank(opt: Any) -> tuple[int, int, int, int, tuple[Any, ...]]:
        kind = str(opt[0])
        if kind == "PARCELLE" and dec.tile_id:
            rs = int(opt[1])
            rg = int(opt[2])
            n_sc = score_nid_parcel_choice(
                state.config,
                dec.tile_id,
                state.rayons,
                state.reserve_insectes,
                rs,
                rg,
                state.tour,
            )
            return (
                0,
                -round(n_sc * 100.0),
                -rg,
                UNIVERSAL_RANK[peuples[rs]],
                _canonical_choice_key(peuples, opt),
            )
        # Favoriser les parcelles avec arbres debout / rangs élevés / ordre universel
        if kind in ("COLIBRI_RESERVE", "ACTIVISTE_RESERVE", "IGUANE_DEPLOYER", "ARA_FORET", "TAMANOIR_POS", "TEJU_POS"):
            rs = int(opt[1])
            rg = int(opt[2])
            p = state.rayons[rs].parcelles[rg - 1]
            return (0, -p.arbres_debout, -rg, UNIVERSAL_RANK[peuples[rs]], _canonical_choice_key(peuples, opt))
        if kind == "TENDRE_PIEGE":
            rs = int(opt[4])
            rg = int(opt[5])
            p = state.rayons[rs].parcelles[rg - 1]
            return (0, -p.arbres_debout, -rg, UNIVERSAL_RANK[peuples[rs]], _canonical_choice_key(peuples, opt))
        return (1, 0, 0, 0, _canonical_choice_key(peuples, opt))

    res_pref.sort(key=_fast_opt_rank)
    others.sort(key=_fast_opt_rank)
    out = keep_first + res_pref + others
    return out[:max_children]


class SearchReferenceAgent:
    """Famille A : juge de paix par recherche en faisceau (Concertation) et mondes pondérés (Silence)."""

    def __init__(
        self,
        bot_seed: int = 0,
        *,
        n_worlds: int = 4,
        max_wave_cands: int = 6,
        beam_width: int = 6,
        n_next_scenarios: int = 1,
        partner_reasoning: int = 1,
        objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
        weights: ValueWeights = DEFAULT_WEIGHTS,
        target_ratio: float = 0.65,
        pairing_convention: bool = True,
        convention_entraide: bool | None = None,
        tile_pose_bonus: float | None = None,
        sonde_coeur_atele: bool = False,
        sonde_gardiens_v1: bool = False,
        sonde_clairiere_audace: bool = False,
    ) -> None:
        self.pairing_convention = (
            bool(pairing_convention)
            if convention_entraide is None
            else bool(convention_entraide)
        )
        self.tile_pose_bonus: float | None = (
            None if tile_pose_bonus is None else float(tile_pose_bonus)
        )
        self.sonde_coeur_atele = bool(sonde_coeur_atele)
        self.sonde_gardiens_v1 = bool(sonde_gardiens_v1)
        self.sonde_clairiere_audace = bool(sonde_clairiere_audace)
        self.bot_seed = int(bot_seed)
        self.n_worlds = max(1, int(n_worlds))
        self.max_wave_cands = max(1, int(max_wave_cands))
        self.beam_width = max(1, int(beam_width))
        self.n_next_scenarios = max(0, int(n_next_scenarios))
        self.partner_reasoning = max(0, min(2, int(partner_reasoning)))
        self.objective = objective
        eff_weights = weights
        if self.sonde_coeur_atele:
            eff_weights = dataclass_replace(
                eff_weights,
                coeur_coupe_rase_penalty=1.40,
                machine_near_coeur_penalty=0.55,
            )
        if self.sonde_gardiens_v1:
            eff_weights = dataclass_replace(
                eff_weights,
                active_gardien_bonus=eff_weights.active_gardien_bonus * 1.35,
                voluntary_gardien_early_keep_bonus=2.2,
            )
        if self.sonde_clairiere_audace:
            eff_weights = dataclass_replace(
                eff_weights,
                triomphe_bonus_base=24.0,
            )
        self.weights = eff_weights
        self.target_ratio = float(target_ratio)
        self._partner = _RolloutPartnerPolicy(
            bot_seed=self.bot_seed,
            objective=self.objective,
            weights=self.weights,
            target_ratio=self.target_ratio,
            pairing_convention=self.pairing_convention,
            convention_entraide=self.pairing_convention,
            tile_pose_bonus=self.tile_pose_bonus,
            sonde_coeur_atele=self.sonde_coeur_atele,
            sonde_gardiens_v1=self.sonde_gardiens_v1,
            sonde_clairiere_audace=self.sonde_clairiere_audace,
        )
        self._plan_tour: int = -1
        self._plans_by_seat: dict[int, dict[tuple[Any, ...], Any]] = {}

    def _eval(self, state: GameState) -> float:
        return evaluate_state(state, self.objective, self.weights, self.target_ratio)

    def _eval_apres_bilan(self, state: GameState) -> float:
        """Valeur au bout d'un tour simulé : une fin anticipée déjà prononcée ne s'y recompte pas.

        Dans le jeu de base, ces simulations passent le Bilan avant d'évaluer : leur valeur est
        celle de la position. Sous la règle de la Clairière, on le demande explicitement.
        """
        return evaluate_state(
            state, self.objective, self.weights, self.target_ratio, compter_la_fin=False
        )

    def _fast_rollout_concertation_and_5a(self, sim: GameState) -> float:
        """Exécute 3 -> 4.A -> 4.B -> 5.A rapide sur un clone _fast_sim sans créer d'observations 5.A."""
        cfg = sim.config
        has_3 = not cfg.build_end_of_turn and any(
            ts.status == STATUS_A_CONSTRUIRE
            and (len(ts.occupants) + (1 if ts.tambour else 0)) == 2
            for ts in sim.tiles.values()
        )
        has_4a = any(
            (
                ts.status == STATUS_ACTIF
                and (
                    len(ts.occupants) > 0
                    or ts.tambour
                    or CATALOG_30_TILES[tid].famille == FAMILLE_NID
                )
            )
            or (ts.in_bag and ts.drawn_by_seat is not None)
            for tid, ts in sim.tiles.items()
        )
        init_turn_cursor(
            sim, "STEP3_INIT" if has_3 else ("STEP4A_INIT" if has_4a else "STEP4B_INIT")
        )
        play_from_cursor(sim, self._partner, stop_at_stage="STEP5A_INIT")

        # 5.A rapide fidèle à _RolloutPartnerPolicy (n'effectue que ENRACINER ou PASSER)
        sim.etape = "5A_ACCALMIE"
        sim.paravents_ouverts = True
        if cfg.clairiere and (sim.result is not None or all(sim.col_sombre)):
            # Clairière aux Racines : le Bilan a eu lieu dans l'Assaut. Partie finie ou Tour 7 :
            # le chantier s'arrête là, il n'y a pas d'Accalmie à simuler.
            return self._eval_apres_bilan(sim)
        quorum = lire_la_veillee(
            cfg, [sim.tiles[tid_v] for tid_v in cfg.active_tiles]
        ).joueurs_a_reunir()
        sanc_dispo = 0
        cur_syms = 0
        sym_g, sym_r, sym_n = cfg.repousse_symbols
        for tid in cfg.active_tiles:
            fam = CATALOG_30_TILES[tid].famille
            ts_c = sim.tiles[tid]
            if ts_c.status == STATUS_EN_REPOUSSE:
                if fam in (FAMILLE_GARDIEN, FAMILLE_NID):
                    cur_syms += sym_g if fam == FAMILLE_GARDIEN else sym_n
                    if not ts_c.repousse_epuisee:
                        sanc_dispo += 1
                elif fam == FAMILLE_REVE:
                    cur_syms += sym_r
        want_sanctuary = (
            not cfg.disable_triomphe
            and sim.triomphe_snapshot is None
            and self.objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE
            and sim.tour <= 6
            and not all(sim.col_sombre)
            and sanc_dispo < quorum + 1
        )
        tot_souches = (
            sum(r.total_souches() for r in sim.rayons) if sim.tour >= 7 else 0
        )
        for seat in cfg.universal_seats:
            peuple = cfg.peuples[seat]
            for tid in cfg.active_tiles:
                td = CATALOG_30_TILES[tid]
                if td.gouverneur != peuple or td.famille == FAMILLE_REVE:
                    continue
                ts = sim.tiles[tid]
                if (
                    ts.status != STATUS_ACTIF
                    or ts.in_bag
                    or ts.lent_mini_to_seat is not None
                ):
                    continue
                should_root = (
                    (cfg.is_tile_neutralized(tid) and sim.tour < 7)
                    or (want_sanctuary and td.famille in (FAMILLE_GARDIEN, FAMILLE_NID))
                    or (sim.tour >= 7 and tot_souches > cur_syms)
                )
                if not should_root:
                    continue
                enr_act: Action | None = None
                if seat in ts.occupants:
                    enr_act = ("ENRACINER", tid, "TUILE", 0, 0)
                else:
                    f0, f1 = cfg.tile_frontier_seats(tid)
                    for rs in sorted(
                        (f0, f1), key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]]
                    ):
                        for p in sim.rayons[rs].parcelles:
                            if p.est_boisee and seat in p.defenseurs:
                                enr_act = ("ENRACINER", tid, "FORET", rs, p.rang)
                                break
                        if enr_act is not None:
                            break
                if enr_act is not None:
                    apply_accalmie_action(sim, seat, enr_act)
                    if td.famille == FAMILLE_GARDIEN:
                        sanc_dispo += 1
                        cur_syms += sym_g
                    elif td.famille == FAMILLE_NID:
                        sanc_dispo += 1
                        cur_syms += sym_n
                    break
        if finish_accalmie(sim) is not None:
            return self._eval_apres_bilan(sim)
        if (
            cfg.build_end_of_turn
            and not all(sim.col_sombre)
            and any(
                ts.status == STATUS_A_CONSTRUIRE
                and (len(ts.occupants) + (1 if ts.tambour else 0)) == 2
                for ts in sim.tiles.values()
            )
        ):
            init_turn_cursor(sim, "STEP5B_BUILD_INIT")
            play_from_cursor(sim, self._partner, stop_at_stage="STEP5B_MENAGE")
        return self._eval_apres_bilan(sim)

    def _fast_partner_oiseaux_die(
        self,
        sim: GameState,
        seat: int,
        piece: BagPiece,
        dice: tuple[int, int],
        *,
        tent_subs: Sequence[tuple[int, Action]] = (),
    ) -> int:
        """Choix analytique direct du dé Oiseaux sans allouer PlayerObservation."""
        if dice[0] == dice[1]:
            return 0
        target_peuple = piece.peuple
        if target_peuple is None:
            return 0
        cfg = sim.config
        t_seat = cfg.seat_of(target_peuple)
        if t_seat is not None and sim.rayons[t_seat].est_rase:
            return 0
        if t_seat is not None:
            ray = sim.rayons[t_seat]
            mach = (
                ray.abatteuse
                if piece.subtype == MACHINE_ABATTEUSE
                else ray.bulldozer
            )
            dr = ray.dernier_rempart() or 0
            parcelles = ray.parcelles
            tot_a = ray.total_arbres()
            patron_here = sim.patron_ray == t_seat
            use_d2ter_die = cfg.oubli_case_entiere or cfg.tambour_appel
            other_frontier_cols: list[tuple[int, int]] = []
            if use_d2ter_die and not cfg.oubli_case_entiere:
                parav_open = sim.paravents_ouverts or cfg.open_paravents_bound
                tisseur = sim.tisseur_actif_debut_tour
                for rs_o in cfg.universal_seats:
                    r_o = sim.rayons[rs_o]
                    if r_o.est_rase:
                        continue
                    for m_o, mt_o in (
                        (r_o.abatteuse, MACHINE_ABATTEUSE),
                        (r_o.bulldozer, "BULLDOZER"),
                    ):
                        if (
                            not m_o.retiree
                            and m_o.track_col > 0
                            and (rs_o, mt_o) != (t_seat, piece.subtype)
                        ):
                            other_frontier_cols.append((rs_o, m_o.track_col))
                for sd_s in cfg.universal_seats:
                    sd_o = sim.seat_draws[sd_s]
                    dp_o = sd_o.drawn_piece
                    if dp_o is None or dp_o.kind != PIECE_KIND_MACHINE or not sd_o.dice:
                        continue
                    can_see = (
                        sd_s == seat
                        or parav_open
                        or (
                            tisseur
                            and cfg.peuples[sd_s] in (PEUPLE_ENTITES, PEUPLE_INSECTES)
                        )
                    )
                    if not can_see:
                        continue
                    ms_o = cfg.seat_of(dp_o.peuple or "")
                    if ms_o is not None and (ms_o, dp_o.subtype) != (t_seat, piece.subtype):
                        other_frontier_cols.append((ms_o, sd_o.dice[0]))

            auras_die = ray_frontier_auras(cfg, sim.tiles, t_seat)
            tent_pawns_die: dict[int, int] = {}
            if tent_subs:
                for _st, t_act in tent_subs:
                    if t_act and t_act[0] == "FORET" and int(t_act[1]) == t_seat:
                        rg_t = int(t_act[2])
                        tent_pawns_die[rg_t] = tent_pawns_die.get(rg_t, 0) + (
                            2 if bool(t_act[3]) else 1
                        )

            def _die_cost(d: int) -> tuple[float, int]:
                if mach.retiree or mach.couchee or mach.anneaux >= 1:
                    return (0.0, -d)
                if use_d2ter_die:
                    ov_cost = _d2ter_reve_die_cost(
                        d,
                        cfg=cfg,
                        t_seat=t_seat,
                        tiles=[sim.tiles[tid_r] for tid_r in cfg.active_tiles],
                        reserve_anneaux=sim.reserve_anneaux,
                        tent_subs=tent_subs,
                        other_frontier_cols=other_frontier_cols,
                    )
                    if ov_cost is not None:
                        return (ov_cost, -d)
                tac = sim.tactic_at(d)
                pos = mach.pos
                av_steps = effective_avance_steps(tac, auras_die)
                for _ in range(av_steps):
                    nxt = 0
                    for r in range(pos + 1, 6):
                        pp = parcelles[r - 1]
                        if (pp.arbres_debout + pp.souches) >= 1 and not pp.matamata_couvre:
                            nxt = r
                            break
                    if nxt == 0 or (dr and nxt > dr):
                        break
                    pos = nxt
                p = parcelles[pos - 1]
                if p.piege:
                    return (-10.0, -d)
                seuil = effective_combat_seuil(p, tac, auras_die)
                cur_def = effective_parcel_defense(
                    p, auras_die, extra_pawns=tent_pawns_die.get(pos, 0)
                )
                if cur_def >= seuil:
                    return (-5.0, -d)
                is_crit = patron_here or (pos == 5)
                is_last = tot_a > 0 and tot_a == p.arbres_debout
                cost = (
                    (100.0 if is_crit else (70.0 if is_last else 20.0))
                    + p.arbres_debout * 4.0
                    + p.souches
                )
                if pos == 5:
                    cost += 20.0
                return (cost, -d)

            c0 = _die_cost(dice[0])
            c1 = _die_cost(dice[1])
            return 0 if c0 <= c1 else 1

        order_pref = {"SUR_PLACE": 3, "DEVANT": 2, "AU_LOIN": 1}
        s0 = (order_pref.get(sim.tactic_at(dice[0]).name, 0), dice[0])
        s1 = (order_pref.get(sim.tactic_at(dice[1]).name, 0), dice[1])
        return 0 if s0 >= s1 else 1

    def _fast_partner_wave_action(
        self,
        sim: GameState,
        seat: int,
        *,
        wave: int,
        forest_only: bool = False,
        is_extra_mini: bool = False,
    ) -> Action:
        """Décision partenaire analytique O(K) sur GameState, strictement cloisonnée à la vue de seat."""
        cfg = sim.config
        peuples = cfg.peuples
        peuple_s = peuples[seat]
        parav_open = sim.paravents_ouverts or cfg.open_paravents_bound
        tisseur = sim.tisseur_actif_debut_tour
        seat_draws = sim.seat_draws
        n = cfg.n_players
        patron_ray = sim.patron_ray
        max_team_add = sum(sim.hands) + (1 if sim.duel_en_reserve else 0)
        rem_f = max(0.0, (7.0 - float(sim.tour)) / 6.0)
        ray_auras = [ray_frontier_auras(cfg, sim.tiles, rs) for rs in range(n)]

        # Menaces visibles uniquement par `seat` (exactement le même filtre que make_observations_for_seats)
        visible_draws: list[tuple[BagPiece, int]] = []
        for sd_s in cfg.universal_seats:
            sd = seat_draws[sd_s]
            dp = sd.drawn_piece
            if dp is None or dp.kind != PIECE_KIND_MACHINE or not sd.dice:
                continue
            can_see = (
                sd_s == seat
                or parav_open
                or (
                    tisseur
                    and (
                        peuples[sd_s] == PEUPLE_ENTITES
                        or peuples[sd_s] == PEUPLE_INSECTES
                    )
                )
            )
            if can_see:
                visible_draws.append((dp, sd.dice[0]))

        ray_threats: list[tuple[float, int, int, bool]] = []
        ray_drs: list[int] = []
        for rs in range(n):
            ray = sim.rayons[rs]
            dr = ray.dernier_rempart() or 0
            ray_drs.append(dr)
            if ray.est_rase:
                ray_threats.append((0.0, 0, 0, False))
                continue
            auras_rs = ray_auras[rs]
            patron_here = patron_ray == rs
            best_sev = 0.0
            best_rang = dr
            best_gap = 0
            best_crit = False
            r_peuple = ray.peuple
            parcelles = ray.parcelles
            tot_a = ray.total_arbres()
            for dp, col in visible_draws:
                if dp.peuple != r_peuple:
                    continue
                mach = (
                    ray.abatteuse
                    if dp.subtype == MACHINE_ABATTEUSE
                    else ray.bulldozer
                )
                if mach.retiree or mach.couchee or mach.anneaux >= 1:
                    continue
                tac = sim.tactic_at(col)
                pos = mach.pos
                av_steps = effective_avance_steps(tac, auras_rs)
                for _ in range(av_steps):
                    nxt = 0
                    for r_idx in range(pos + 1, 6):
                        pp = parcelles[r_idx - 1]
                        if (pp.arbres_debout + pp.souches) >= 1 and not pp.matamata_couvre:
                            nxt = r_idx
                            break
                    if nxt == 0 or (dr and nxt > dr):
                        break
                    pos = nxt
                p = parcelles[pos - 1]
                if p.piege:
                    continue
                seuil = effective_combat_seuil(p, tac, auras_rs)
                gap = pawns_needed_for_parade(p, seuil, auras_rs)
                is_crit = patron_here or (pos == 5)
                is_last = tot_a > 0 and tot_a == p.arbres_debout
                is_crit_hit = is_crit or is_last
                if is_crit:
                    sev = float(
                        108.0 + p.arbres_debout * 8.0 + p.souches * 5.0
                    ) + (10.0 if dp.subtype == MACHINE_ABATTEUSE else 0.0)
                elif is_last:
                    sev = float(78.0 + p.arbres_debout * 7.0 + p.souches * 3.0)
                elif dp.subtype == MACHINE_ABATTEUSE:
                    if p.arbres_debout >= 1:
                        sev = 18.0 + float(p.arbres_debout) * (7.0 - 3.5 * rem_f)
                    else:
                        sev = 22.0 + (
                            14.0 if p.nid_id is not None and p.souches == 1 else 0.0
                        )
                else:
                    if p.souches >= 1:
                        sev = (
                            24.0
                            + float(p.souches) * 7.5
                            + (
                                14.0
                                if p.nid_id is not None and p.arbres_debout == 0
                                else 0.0
                            )
                        )
                    else:
                        sev = 31.5 + (
                            14.0
                            if p.nid_id is not None and p.arbres_debout == 1
                            else 0.0
                        )
                if (
                    auras_rs.protects_souches_with_insect
                    and p.insectes >= 1
                    and pos < 5
                    and not patron_here
                    and p.arbres_debout == 0
                ):
                    sev *= 0.20
                if gap == 0:
                    sev *= 0.18
                if sev > best_sev:
                    best_sev = sev
                    best_rang = pos
                    best_gap = gap
                    best_crit = is_crit_hit
            ray_threats.append((best_sev, best_rang, best_gap, best_crit))

        can_duel = peuple_s == PEUPLE_MAMMIFERES and sim.duel_en_reserve
        can_tamb = peuple_s == PEUPLE_HUMAINS and sim.tambour_en_reserve
        humains_seat = cfg.seat_of(PEUPLE_HUMAINS)
        humains_has_pawn = (
            peuple_s != PEUPLE_HUMAINS
            and sim.tambour_en_reserve
            and humains_seat is not None
            and sim.hands[humains_seat] >= 1
        )
        wave1_own = wave == 1

        use_full_w2 = wave != 1
        v3a_active = (
            cfg.parade_maintien
            or cfg.parade_couche != "aucun"
            or cfg.parade_super_recul
        )
        v3a_inf_ratio = (
            facteur_infiltration_machines_debout(cfg, sim.rayons)
            if v3a_active
            else 1.0
        )

        best_act: Action = ("PASSER",)
        best_sc = -1e18
        best_tk: tuple[Any, ...] = ("PASSER",)

        # 1) Poses en forêt (Vague 1 : son propre rayon ; Vague 2 : toute la table)
        forest_seats: tuple[int, ...] = cfg.universal_seats if use_full_w2 else (seat,)
        for rs in forest_seats:
            ray = sim.rayons[rs]
            if ray.est_rase:
                continue
            auras_rs = ray_auras[rs]
            sev, t_rang, gap, is_crit_hit = ray_threats[rs]
            dr = ray_drs[rs]
            is_pat = patron_ray == rs
            ab = ray.abatteuse
            ab_pos = 0 if ab.retiree else ab.pos
            own_b = 4.0 if (wave1_own and rs == seat) else 0.0
            for p in ray.parcelles:
                if (p.arbres_debout + p.souches) < 1 or p.matamata_couvre:
                    continue
                rg = p.rang
                v3a_b = 0.0
                v3a_cancel = False
                v3a_duel_b = 0.0
                if v3a_active and sev > 0.0 and rg == t_rang and not p.piege:
                    cur_d = effective_parcel_defense(p, auras_rs)
                    new_d1 = effective_parcel_defense(p, auras_rs, extra_pawns=1)
                    new_d_duel = effective_parcel_defense(
                        p, auras_rs, extra_pawns=1, with_duel=True
                    )
                    for dp_v, col_v in visible_draws:
                        if dp_v.peuple != ray.peuple:
                            continue
                        m_v = (
                            ray.abatteuse
                            if dp_v.subtype == MACHINE_ABATTEUSE
                            else ray.bulldozer
                        )
                        if m_v.retiree or m_v.couchee or m_v.anneaux >= 1:
                            continue
                        tac_v = sim.tactic_at(col_v)
                        pos_v = m_v.pos
                        av_v = effective_avance_steps(tac_v, auras_rs)
                        for _ in range(av_v):
                            nxt_v = 0
                            for r_i in range(pos_v + 1, 6):
                                pp_v = ray.parcelles[r_i - 1]
                                if (pp_v.arbres_debout + pp_v.souches) >= 1 and not pp_v.matamata_couvre:
                                    nxt_v = r_i
                                    break
                            if nxt_v == 0 or (dr and nxt_v > dr):
                                break
                            pos_v = nxt_v
                        if pos_v != rg:
                            continue
                        seuil_v = effective_combat_seuil(p, tac_v, auras_rs)
                        if cfg.parade_couche != "aucun" and sim.tour < 7:
                            p_c = prime_couche_machine(
                                cfg, sim.tour, sim.rayons, rs, m_v.mtype
                            )
                            if cfg.parade_couche == "super":
                                if cur_d == seuil_v and new_d1 >= seuil_v + 1:
                                    v3a_b += p_c * 34.0
                                    v3a_cancel = True
                                elif cur_d < seuil_v:
                                    if new_d1 == seuil_v:
                                        v3a_b += p_c * 6.0
                                    if new_d_duel >= seuil_v + 1:
                                        v3a_duel_b += p_c * 34.0
                            elif cfg.parade_couche == "toute" and cur_d < seuil_v <= new_d1:
                                v3a_b += p_c * 22.0
                        if cfg.parade_super_recul and sim.tour < 7:
                            p_rec = prime_recul_super_parade(
                                cfg,
                                sim.tour,
                                ray,
                                rg,
                                recoils_after_combat=auras_rs.recoils_after_combat,
                            )
                            if p_rec > 0.0:
                                if cur_d == seuil_v and new_d1 >= seuil_v + 1:
                                    v3a_b += p_rec * 28.0
                                    v3a_cancel = True
                                elif cur_d < seuil_v:
                                    if new_d1 >= seuil_v + 1:
                                        v3a_b += p_rec * 28.0
                                    elif new_d1 == seuil_v:
                                        v3a_b += p_rec * 4.5
                                    if new_d_duel >= seuil_v + 1:
                                        v3a_duel_b += p_rec * 28.0
                        if cfg.parade_maintien and new_d1 >= seuil_v and (
                            cur_d < seuil_v + 1
                            if cfg.parade_couche == "super"
                            else cur_d <= seuil_v
                        ):
                            keep_5a = 0.0
                            if (
                                sim.tour < 7
                                and not cfg.forbid_infiltrer
                                and not sim.infiltre_in_bag[seat]
                            ):
                                keep_5a += 4.5 * v3a_inf_ratio
                            v3a_b += keep_5a
                if sev > 0.0 and rg == t_rang:
                    if gap > max_team_add:
                        base_s = 4.0
                    else:
                        if gap == 1:
                            hit_b = 36.0 if is_crit_hit else 20.0
                        elif gap == 2:
                            hit_b = 10.0 if is_crit_hit else 6.0
                        elif gap >= 3:
                            hit_b = 4.0
                        else:
                            hit_b = 0.0
                        base_s = sev + hit_b
                        if self.sonde_coeur_atele and rg == 5 and (p.arbres_debout + p.souches) >= 1:
                            base_s *= 1.35
                            if auras_rs.coeur_bonus > 0 and len(p.defenseurs) == 0:
                                base_s += 10.0 * float(auras_rs.coeur_bonus)
                    if wave == 2 and gap == 0 and not v3a_cancel:
                        base_s -= 18.0
                else:
                    base_s = p.arbres_debout * 2.5 + p.souches * 0.5
                    if is_pat:
                        base_s += 22.0
                    if dr == rg:
                        base_s += 12.0
                    if rg == 5:
                        base_s += 16.0
                        if self.sonde_coeur_atele and (p.arbres_debout + p.souches) >= 1:
                            if auras_rs.coeur_bonus > 0 and len(p.defenseurs) == 0:
                                base_s += 8.0 * float(auras_rs.coeur_bonus)
                            max_mpos = max(
                                (
                                    m_c.pos
                                    for m_c in (ray.abatteuse, ray.bulldozer)
                                    if not m_c.retiree and not m_c.couchee and m_c.anneaux == 0
                                ),
                                default=0,
                            )
                            if max_mpos >= 3:
                                base_s += 28.0 if max_mpos >= 4 else 14.0
                    if ab_pos == rg:
                        base_s += 10.0
                base_s += own_b + v3a_b
                # Variante sans Duel
                if base_s > best_sc + 1e-12:
                    best_sc = base_s
                    best_act = ("FORET", rs, rg, False)
                    best_tk = _canonical_choice_key(peuples, best_act)
                elif abs(base_s - best_sc) <= 1e-12:
                    cand_a: Action = ("FORET", rs, rg, False)
                    tk = _canonical_choice_key(peuples, cand_a)
                    if tk < best_tk:
                        best_act = cand_a
                        best_tk = tk
                # Variante avec Duel (MAMMIFERES)
                if can_duel:
                    d_sc = (
                        base_s + (32.0 if is_crit_hit else 20.0) + 6.0 + v3a_duel_b
                        if (sev > 0.0 and rg == t_rang and gap == 2 and gap <= max_team_add)
                        else base_s - 10.0 + v3a_duel_b
                    )
                    if d_sc > best_sc + 1e-12:
                        best_sc = d_sc
                        best_act = ("FORET", rs, rg, True)
                        best_tk = _canonical_choice_key(peuples, best_act)
                    elif abs(d_sc - best_sc) <= 1e-12:
                        cand_d: Action = ("FORET", rs, rg, True)
                        tk = _canonical_choice_key(peuples, cand_d)
                        if tk < best_tk:
                            best_act = cand_d
                            best_tk = tk

        if forest_only and best_act[0] == "FORET":
            return best_act

        # 2) Poses sur tuiles éligibles (exactement les règles de list_legal_wave_actions)
        own_set = set(cfg.own_frontier_tiles(seat)) if not use_full_w2 else set()
        n_other_w2 = sum(1 for s_i in range(n) if s_i != seat and sim.hands[s_i] >= 1)
        veillee_p = lire_la_veillee(cfg, [sim.tiles[tid_v] for tid_v in cfg.active_tiles])
        quorum = veillee_p.joueurs_a_reunir()
        total_sanc = sum(
            1
            for tid_s in cfg.active_tiles
            if sim.tiles[tid_s].status == STATUS_EN_REPOUSSE
            and not sim.tiles[tid_s].repousse_epuisee
            and CATALOG_30_TILES[tid_s].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
        )
        w1_vigil_seats = {
            occ_s
            for tid_s in cfg.active_tiles
            if sim.tiles[tid_s].status == STATUS_EN_REPOUSSE
            and not sim.tiles[tid_s].repousse_epuisee
            and CATALOG_30_TILES[tid_s].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            for occ_s in sim.tiles[tid_s].occupants
        }
        avail_other_v = {
            s_i
            for s_i in range(n)
            if s_i != seat
            and sim.hands[s_i] >= 1
            and s_i not in w1_vigil_seats
            and s_i not in veillee_p.d_office
        }
        free_sanc_v = sum(
            1
            for tid_s in cfg.active_tiles
            if sim.tiles[tid_s].status == STATUS_EN_REPOUSSE
            and not sim.tiles[tid_s].repousse_epuisee
            and CATALOG_30_TILES[tid_s].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            and sim.tile_free_places(tid_s) >= 1
        )
        max_distinct_v = len(
            veillee_p.hors_d_office(w1_vigil_seats | {seat} | avail_other_v)
        )
        already_formed_v = veillee_p.formee_avec(w1_vigil_seats)
        voix_manquantes_after_me_v = max(
            0,
            veillee_p.quorum
            - len((w1_vigil_seats | {seat}) | veillee_p.d_office),
        )
        uncov_vis_v = sum(1 for sv, _rg, gp, _cr in ray_threats if sv > 0.0 and gp > 0)
        cheffe_etat = 0
        has_entame_board = False
        if cfg.cheffe_chantier_entame and wave == 2:
            active_tile_objs = [sim.tiles[t_c] for t_c in cfg.active_tiles]
            cheffe_etat, _ = _humains_engagement_reve_ready_2places(
                cfg, active_tile_objs, (), sim.hands, sim.tambour_en_reserve
            )
            has_entame_board = any(
                t_c.status == STATUS_A_CONSTRUIRE and len(t_c.occupants) >= 1
                for t_c in active_tile_objs
            )
        use_d2ter_r = cfg.oubli_case_entiere or cfg.tambour_appel
        n_secret_r = 0
        if use_d2ter_r:
            for sd_s in cfg.universal_seats:
                if sd_s == seat:
                    continue
                sd_chk = seat_draws[sd_s]
                can_see = parav_open or (
                    tisseur and peuples[sd_s] in (PEUPLE_ENTITES, PEUPLE_INSECTES)
                )
                if (
                    not can_see
                    and sd_chk.drawn_piece is not None
                    and not _is_couchee_machine_piece(
                        cfg, sim.rayons, sd_chk.drawn_piece
                    )
                ):
                    n_secret_r += 1
        vis_col_counts_p: dict[int, int] = {}
        for rs_vc in cfg.universal_seats:
            r_vc = sim.rayons[rs_vc]
            if r_vc.est_rase:
                continue
            for m_vc in (r_vc.abatteuse, r_vc.bulldozer):
                if not m_vc.retiree and not m_vc.couchee and m_vc.anneaux == 0 and m_vc.track_col > 0:
                    vis_col_counts_p[m_vc.track_col] = vis_col_counts_p.get(m_vc.track_col, 0) + 1
        for dp_vc, col_vc in visible_draws:
            ms_vc = cfg.seat_of(dp_vc.peuple or "")
            if ms_vc is None or sim.rayons[ms_vc].est_rase:
                continue
            m_vc = (
                sim.rayons[ms_vc].abatteuse
                if dp_vc.subtype == MACHINE_ABATTEUSE
                else sim.rayons[ms_vc].bulldozer
            )
            if not m_vc.retiree and not m_vc.couchee and m_vc.anneaux == 0 and m_vc.track_col == 0:
                vis_col_counts_p[col_vc] = vis_col_counts_p.get(col_vc, 0) + 1
        for tid in cfg.active_tiles:
            ts = sim.tiles[tid]
            td = CATALOG_30_TILES[tid]
            st_t = ts.status
            fam = td.famille
            if is_extra_mini and st_t == STATUS_EN_REPOUSSE:
                continue
            if wave == 1 and not wave1_tile_allowed(sim, tid, tid in own_set):
                continue
            fp = sim.tile_free_places(tid)
            if fp < 1:
                continue

            is_neut = cfg.is_tile_neutralized(tid)
            sc_t = 8.0
            eff_turns = 1
            if st_t == STATUS_A_CONSTRUIRE:
                if (
                    cfg.tambour_appel
                    and fam == FAMILLE_REVE
                    and len(ts.occupants) == 1
                    and ts.tambour
                ):
                    sc_t = -30.0
                else:
                    eff_turns = _tile_build_eff_turns(
                        sim.tour, sim.col_sombre, cfg.build_end_of_turn, td
                    )
                    if eff_turns <= 0:
                        sc_t = -60.0
                    else:
                        life_f = min(1.0, float(eff_turns) / 5.0)
                        hor_f_p = 0.6
                        if is_neut:
                            spec = 0.0
                        elif td.is_voluntary_gardien:
                            spec = 0.8 if sim.tour <= 5 else (0.3 if sim.tour == 6 else 0.0)
                            if sim.tour <= 5 and tile_glides_per_defender(cfg, tid) >= 2:
                                spec += 0.45
                        elif fam == FAMILLE_REVE:
                            spec = 0.65
                        else:
                            spec = 0.5
                            if sim.tour <= 5:
                                aura_p = frontier_aura_pressure_score(
                                    cfg, tid, sim.rayons, sim.tour
                                )
                                if aura_p > 0.0:
                                    spec = max(spec, 0.70 + 0.95 * aura_p)
                                elif tile_auto_roots_clairiere_on_eclosion(cfg, tid):
                                    spec = 1.10
                            if (
                                self.sonde_coeur_atele
                                and sim.tour <= 5
                                and tile_coeur_defense_bonus(cfg, tid) > 0
                            ):
                                f0_ck, f1_ck = cfg.tile_frontier_seats(tid)
                                ct = sum(
                                    sim.rayons[fs].parcelles[4].arbres_debout
                                    + sim.rayons[fs].parcelles[4].souches
                                    for fs in (f0_ck, f1_ck)
                                    if not sim.rayons[fs].est_rase
                                )
                                if ct >= 1:
                                    spec = spec * 1.35 + 0.12 * float(ct)
                        if len(ts.occupants) == 1:
                            sc_t = (
                                20.0
                                + 30.0 * hor_f_p * (0.35 + 0.65 * life_f)
                                + spec * 5.0
                            )
                            if wave == 2:
                                sc_t += 6.0
                        else:
                            sc_t = (
                                16.0
                                + 20.0 * hor_f_p * (0.30 + 0.70 * life_f)
                                + spec * 5.0
                            )
                            cheffe_open_ok = (
                                cfg.cheffe_chantier_entame
                                and wave == 2
                                and cheffe_etat >= 1
                                and len(ts.occupants) == 0
                                and not ts.tambour
                                and not has_entame_board
                            )
                            if wave == 2:
                                if (not cfg.wave2_confirm_pass or n_other_w2 == 0) and not cheffe_open_ok:
                                    sc_t -= 25.0
                                elif cfg.build_wave2_only:
                                    sc_t += 4.5
                                if cheffe_open_ok:
                                    sc_t += 22.0 if cheffe_etat == 2 else 12.0
            elif (
                st_t == STATUS_EN_REPOUSSE
                and fam in (FAMILLE_GARDIEN, FAMILLE_NID)
                and not ts.repousse_epuisee
            ):
                if (
                    cfg.disable_triomphe
                    or sim.triomphe_snapshot is not None
                    or sim.tour >= 7
                    or all(sim.col_sombre)
                    or total_sanc < quorum
                    or max_distinct_v < quorum
                    or (seat in w1_vigil_seats and total_sanc <= quorum)
                    or seat in veillee_p.d_office
                    # Places communes : un seul Veilleur par joueur et par tour
                    or (veillee_p.places_communes and seat in w1_vigil_seats)
                    or (veillee_p.places_communes and already_formed_v)
                    or (
                        veillee_p.places_communes
                        and (
                            free_sanc_v < 1 + voix_manquantes_after_me_v
                            or len(avail_other_v) < voix_manquantes_after_me_v
                        )
                    )
                ):
                    sc_t = -65.0
                else:
                    max_veilleurs = min(total_sanc, max_distinct_v)
                    marge_p = veillee_p.marge(max_veilleurs)
                    cur_percees_v = sum(len(r.jetons_percee) for r in sim.rayons)
                    if self.sonde_clairiere_audace:
                        percees_p_base = (
                            cur_percees_v + uncov_vis_v
                            if veillee_p.places_communes
                            else uncov_vis_v
                        )
                        percees_p = (
                            max(0, percees_p_base - 1)
                            if (wave == 2 and w1_vigil_seats)
                            else percees_p_base
                        )
                        if wave == 1 or marge_p <= percees_p:
                            sc_t = -35.0
                        else:
                            sc_t = (62.0 if w1_vigil_seats else 46.0) + 8.0 * float(
                                max(0, marge_p - percees_p)
                            )
                            if wave == 2 and veillee_p.places_communes and w1_vigil_seats:
                                sc_t += (
                                    16.0 if voix_manquantes_after_me_v == 0 else 10.0
                                )
                            if peuple_s == td.gouverneur:
                                sc_t += 3.0
                            elif peuple_s == td.voisin:
                                sc_t += 1.5
                    else:
                        percees_p = (
                            cur_percees_v + uncov_vis_v
                            if veillee_p.places_communes
                            else uncov_vis_v
                        )
                        if wave == 1 or marge_p <= percees_p:
                            sc_t = -35.0
                        else:
                            sc_t = 32.0 + 8.0 * float(max(0, marge_p - percees_p))
                            if wave == 2 and veillee_p.places_communes and w1_vigil_seats:
                                sc_t += (
                                    14.0 if voix_manquantes_after_me_v == 0 else 8.0
                                )
                            if peuple_s == td.gouverneur:
                                sc_t += 3.0
                            elif peuple_s == td.voisin:
                                sc_t += 1.5
            elif fam == FAMILLE_REVE and st_t == STATUS_ACTIF:
                if use_d2ter_r:
                    f0_r, f1_r = cfg.tile_frontier_seats(tid)
                    zone_max_r = max_col_oubli_reve(cfg)
                    in_zone_r = 1 <= ts.reve_col <= zone_max_r
                    n_vis_r = 0
                    exp_hid_r = 0.0
                    if cfg.oubli_case_entiere:
                        if in_zone_r:
                            vis_t: set[tuple[int, str]] = set()
                            for rs_v in cfg.universal_seats:
                                r_v = sim.rayons[rs_v]
                                if r_v.est_rase:
                                    continue
                                if (
                                    not r_v.abatteuse.retiree
                                    and not r_v.abatteuse.couchee
                                    and r_v.abatteuse.anneaux == 0
                                    and r_v.abatteuse.track_col == ts.reve_col
                                ):
                                    vis_t.add((rs_v, MACHINE_ABATTEUSE))
                                if (
                                    not r_v.bulldozer.retiree
                                    and not r_v.bulldozer.couchee
                                    and r_v.bulldozer.anneaux == 0
                                    and r_v.bulldozer.track_col == ts.reve_col
                                ):
                                    vis_t.add((rs_v, "BULLDOZER"))
                            for dp_v, col_v in visible_draws:
                                if col_v != ts.reve_col:
                                    continue
                                ms_v = cfg.seat_of(dp_v.peuple or "")
                                if ms_v is None or sim.rayons[ms_v].est_rase:
                                    continue
                                r_chk = sim.rayons[ms_v]
                                m_chk = (
                                    r_chk.abatteuse
                                    if dp_v.subtype == MACHINE_ABATTEUSE
                                    else r_chk.bulldozer
                                )
                                if not m_chk.retiree and not m_chk.couchee and m_chk.anneaux == 0:
                                    vis_t.add((ms_v, dp_v.subtype or ""))
                            n_vis_r = len(vis_t)
                            if n_secret_r > 0:
                                s_op_r = (
                                    ts.occupants[0]
                                    if (len(ts.occupants) == 1 and not ts.tambour)
                                    else None
                                )
                                dp_op_r = (
                                    seat_draws[s_op_r].drawn_piece
                                    if s_op_r is not None
                                    else None
                                )
                                if (
                                    s_op_r is not None
                                    and s_op_r != seat
                                    and not (
                                        parav_open
                                        or (
                                            tisseur
                                            and peuples[s_op_r]
                                            in (PEUPLE_ENTITES, PEUPLE_INSECTES)
                                        )
                                    )
                                    and dp_op_r is not None
                                    and not _is_couchee_machine_piece(
                                        cfg, sim.rayons, dp_op_r
                                    )
                                ):
                                    sig_r = 0.85 * (
                                        1.10 if sim.hands[s_op_r] < 1 else 0.75
                                    )
                                    exp_hid_r = (
                                        float(max(0, n_secret_r - 1)) * 0.85
                                    ) / 6.0 + sig_r
                                else:
                                    exp_hid_r = (float(n_secret_r) * 0.85) / 6.0
                    else:
                        f_mach = False
                        if ts.reve_col > 0:
                            for dp_v, col_v in visible_draws:
                                ms_v = cfg.seat_of(dp_v.peuple or "")
                                if ms_v in (f0_r, f1_r) and col_v >= ts.reve_col:
                                    r_chk = sim.rayons[ms_v]
                                    m_chk = (
                                        r_chk.abatteuse
                                        if dp_v.subtype == MACHINE_ABATTEUSE
                                        else r_chk.bulldozer
                                    )
                                    if (
                                        not r_chk.est_rase
                                        and not m_chk.retiree
                                        and not m_chk.couchee
                                        and m_chk.anneaux == 0
                                    ):
                                        f_mach = True
                                        break
                            if not f_mach:
                                for ms_v in (f0_r, f1_r):
                                    r_v = sim.rayons[ms_v]
                                    if r_v.est_rase:
                                        continue
                                    if (
                                        (
                                            not r_v.abatteuse.retiree
                                            and not r_v.abatteuse.couchee
                                            and r_v.abatteuse.anneaux == 0
                                            and r_v.abatteuse.track_col >= ts.reve_col
                                        )
                                        or (
                                            not r_v.bulldozer.retiree
                                            and not r_v.bulldozer.couchee
                                            and r_v.bulldozer.anneaux == 0
                                            and r_v.bulldozer.track_col >= ts.reve_col
                                        )
                                    ):
                                        f_mach = True
                                        break
                        n_vis_r = 1 if f_mach else 0
                        exp_hid_r = (
                            (float(n_secret_r) / 6.0)
                            * float(max(0, 7 - ts.reve_col))
                            * (2.0 / float(n))
                            if n_secret_r > 0 and ts.reve_col > 0
                            else 0.0
                        )
                    f_threat_r = ray_threats[f0_r][0] > 0.0 or ray_threats[f1_r][0] > 0.0
                    has_bt_r = any(
                        sim.tiles[t_c].status == STATUS_A_CONSTRUIRE
                        and (not cfg.cheffe_chantier_entame or len(sim.tiles[t_c].occupants) >= 1)
                        for t_c in cfg.active_tiles
                    )
                    sc_t = _d2ter_active_reve_score(
                        cfg=cfg,
                        tid=tid,
                        reve_col=ts.reve_col,
                        occupants=ts.occupants,
                        has_tamb=ts.tambour,
                        is_neutralized=is_neut,
                        with_tamb=False,
                        ally_humains_with_tamb=False,
                        observer_peuple=peuple_s,
                        reserve_anneaux=sim.reserve_anneaux,
                        n_vis_on_reve=n_vis_r,
                        exp_hidden_on_reve=exp_hid_r,
                        n_secret=n_secret_r,
                        frontier_threat=f_threat_r,
                        has_build_target=has_bt_r,
                        probe_val=0.0 if is_neut else 0.65,
                        etouffeur_bonus=0.0,
                        tile_knowledge=1.0,
                        sprint_mode=False,
                        patron_ray_set=patron_ray is not None,
                        col_sombre=sim.col_sombre,
                        wave=wave,
                    )
                else:
                    occ_n = len(ts.occupants) + (1 if ts.tambour else 0)
                    span_f = float(max(0, 7 - ts.reve_col)) / 6.0 if ts.reve_col > 0 else 0.0
                    sc_t = 18.0 + 8.0 * span_f + (18.0 if occ_n == 1 else 10.0)
                    if not is_neut:
                        sc_t += 0.65 * 3.0
            elif fam == FAMILLE_GARDIEN and st_t == STATUS_ACTIF:
                if is_neut:
                    sc_t = -15.0
                elif tile_glides_per_defender(cfg, tid) >= 1:
                    k_gp = tile_glides_per_defender(cfg, tid)
                    act_r_p = [
                        r_id
                        for r_id in cfg.active_tiles
                        if CATALOG_30_TILES[r_id].famille == FAMILLE_REVE
                        and sim.tiles[r_id].status == STATUS_ACTIF
                        and sim.tiles[r_id].reve_col > 0
                    ]
                    if not act_r_p:
                        sc_t = -10.0
                    else:
                        best_gp = max(
                            score_reve_glide_target(
                                cfg,
                                sim.tour,
                                sim.col_sombre,
                                patron_ray is not None,
                                sim.rayons,
                                sim.tiles,
                                r_id,
                                k_gp,
                                visible_machine_cols=vis_col_counts_p,
                            )
                            for r_id in act_r_p
                        )
                        sc_t = 14.0 + max(0.35, best_gp / 20.0) * 32.0
                else:
                    sc_t = 14.0 + 0.9 * 32.0
                if (
                    self.sonde_gardiens_v1
                    and wave == 1
                    and td.is_voluntary_gardien
                    and sc_t > 0.0
                ):
                    sc_t *= 1.30

            if humains_has_pawn and fam == FAMILLE_REVE and fp == 2:
                sc_t -= 6.0

            if sc_t > best_sc + 1e-12:
                best_sc = sc_t
                best_act = ("TUILE", tid, False)
                best_tk = _canonical_choice_key(peuples, best_act)
            elif abs(sc_t - best_sc) <= 1e-12:
                cand_t: Action = ("TUILE", tid, False)
                tk = _canonical_choice_key(peuples, cand_t)
                if tk < best_tk:
                    best_act = cand_t
                    best_tk = tk

            if can_tamb and fam == FAMILLE_REVE and fp == 2 and not ts.tambour:
                if st_t == STATUS_A_CONSTRUIRE and eff_turns <= 0:
                    t_sc = -60.0
                elif st_t == STATUS_A_CONSTRUIRE:
                    life_f_tb = min(1.0, float(eff_turns) / 5.0)
                    spec_tb = 0.0 if is_neut else 0.65
                    t_sc = (
                        20.0
                        + 30.0 * 0.6 * (0.35 + 0.65 * life_f_tb)
                        + spec_tb * 5.0
                        + (6.0 if wave == 2 else 0.0)
                        + 2.5
                    )
                else:
                    t_sc = sc_t + (9.0 if sim.tour <= 5 else 2.5)
                if t_sc > best_sc + 1e-12:
                    best_sc = t_sc
                    best_act = ("TUILE", tid, True)
                    best_tk = _canonical_choice_key(peuples, best_act)
                elif abs(t_sc - best_sc) <= 1e-12:
                    cand_tb: Action = ("TUILE", tid, True)
                    tk = _canonical_choice_key(peuples, cand_tb)
                    if tk < best_tk:
                        best_act = cand_tb
                        best_tk = tk

        return best_act

    def _next_turn_projection(self, state_5a: GameState) -> float:
        """Projection rapide d'1 tour après 5.A pour arbitrer maintien actif vs Enracinement."""
        if self.n_next_scenarios <= 0 or state_5a.tour >= 7 or state_5a.result is not None:
            return self._eval(state_5a)
        if (
            state_5a.triomphe_snapshot is None
            and self.objective != ObjectiveMode.CONSERVATION_PURE
            and not state_5a.config.clairiere
            and check_triomphe_outcome(state_5a) is not None
        ):
            return self._eval(state_5a)

        total = 0.0
        for idx in range(self.n_next_scenarios):
            sc_seed = _derive_seed(self.bot_seed, state_5a.tour + 1, 777, idx)
            sc = GameScenario.generate(sc_seed, _max_tour=state_5a.tour + 1)
            sim = state_5a.clone_fast()
            res_5b = run_step5b_menage_ou_decompte(sim)
            if res_5b is not None:
                total += self._eval(sim)
                continue
            run_step1_ecoute(sim, sc)
            cfg = sim.config
            n = cfg.n_players
            sim.etape = "2_POSE"
            sim.wave1_available = [sim.hands[s] >= 1 for s in range(n)]
            sim.wave2_available = [sim.hands[s] >= 2 for s in range(n)]
            sim.wave = 1
            w1_subs = {
                s: self._fast_partner_wave_action(sim, s, wave=1)
                for s in cfg.universal_seats
                if sim.wave1_available[s]
            }
            extra_mini_sub: tuple[str, int, Action] | None = None
            for tid_l in cfg.active_tiles:
                ts_l = sim.tiles[tid_l]
                if ts_l.lent_mini_to_seat is not None and ts_l.lent_mini_in_hand:
                    l_seat = ts_l.lent_mini_to_seat
                    sim_tmp = sim.clone_fast()
                    if l_seat in w1_subs:
                        act1 = w1_subs[l_seat]
                        if act1[0] == "FORET":
                            p_t = sim_tmp.rayons[int(act1[1])].parcel(int(act1[2]))
                            p_t.defenseurs.append(l_seat)
                            if bool(act1[3]):
                                p_t.duel = True
                                sim_tmp.duel_en_reserve = False
                        elif act1[0] == "TUILE":
                            ts_t = sim_tmp.tiles[str(act1[1])]
                            ts_t.occupants.append(l_seat)
                            if bool(act1[2]):
                                ts_t.tambour = True
                                sim_tmp.tambour_en_reserve = False
                    act_e = self._fast_partner_wave_action(
                        sim_tmp, l_seat, wave=1, is_extra_mini=True
                    )
                    extra_mini_sub = (tid_l, l_seat, act_e)
                    break
            resolve_wave_simultaneous(
                sim, w1_subs, wave=1, extra_mini_submission=extra_mini_sub
            )
            sim.wave = 2
            w2_subs = {
                s: self._fast_partner_wave_action(sim, s, wave=2)
                for s in cfg.universal_seats
                if sim.wave2_available[s]
            }
            so = cfg.seat_of(PEUPLE_OISEAUX)
            if so is not None:
                sd_o = sim.seat_draws[so]
                if (
                    sd_o.drawn_piece is not None
                    and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
                    and len(sd_o.dice) == 2
                ):
                    o_i = self._fast_partner_oiseaux_die(
                        sim,
                        so,
                        sd_o.drawn_piece,
                        (sd_o.dice[0], sd_o.dice[1]),
                        tent_subs=(
                            tuple(w2_subs.items())
                            if (
                                (not cfg.oiseaux_prechoix_vague2 or cfg.wave2_confirm_pass)
                                and (cfg.oubli_case_entiere or cfg.tambour_appel)
                            )
                            else ()
                        ),
                    )
                    sd_o.kept_die = sd_o.dice[o_i]
                    sd_o.discarded_die = sd_o.dice[1 - o_i]
            resolve_wave_simultaneous(sim, w2_subs, wave=2)
            sim.wave = 0
            _reveal_and_apply_toucan(sim)
            total += self._fast_rollout_concertation_and_5a(sim)
        return total / float(self.n_next_scenarios)

    def _beam_plan_from_obs(self, obs: PlayerObservation) -> tuple[Any, dict[tuple[Any, ...], Any]]:
        """Planifie par faisceau de obs.concertation_cursor jusqu'à fin de 5.A."""
        sim0 = reconstruct_open_state(obs)
        dec0 = query_concertation_decision(sim0)
        if dec0 is None:
            return (None, {})

        peuples = sim0.config.peuples
        key0 = sim0.fast_board_key()
        max_children = 8 if self.beam_width <= 6 else 14
        beam: list[tuple[GameState, ConcertationDecision | None, tuple[tuple[tuple[Any, ...], Any], ...]]] = [
            (sim0, dec0, ())
        ]
        completed: list[tuple[GameState, tuple[tuple[tuple[Any, ...], Any], ...]]] = []

        max_depth = 20
        for _ in range(max_depth):
            if not beam:
                break
            next_candidates: list[
                tuple[float, GameState, ConcertationDecision | None, tuple[tuple[tuple[Any, ...], Any], ...]]
            ] = []
            seen_keys: set[tuple[Any, ...]] = set()
            for st, dec, hist in beam:
                if dec is None:
                    completed.append((st, hist))
                    continue
                b_key = st.fast_board_key()
                choices = _dedup_decision_choices(st, dec, max_children)
                for ch in choices:
                    nxt_st = st.clone_fast()
                    nxt_dec = apply_concertation_choice(nxt_st, ch)
                    n_key = nxt_st.fast_board_key()
                    if n_key in seen_keys:
                        continue
                    seen_keys.add(n_key)
                    new_hist = (*hist, (b_key, ch))
                    if nxt_dec is None:
                        completed.append((nxt_st, new_hist))
                    else:
                        sc = self._eval(nxt_st)
                        if nxt_st.etape in ("3_CONSTRUCTIONS", "4A_ENGAGEMENT"):
                            # Bonus O(1) favorisant l'oubli / la capture avant 4.B sans cloner 4.B
                            cfg_nx = nxt_st.config
                            armed_oubli_cols: set[int] = set()
                            if (
                                nxt_st.etape == "4A_ENGAGEMENT"
                                and cfg_nx.oubli_case_entiere
                            ):
                                z_max = max_col_oubli_reve(cfg_nx)
                                for tid_r in cfg_nx.active_tiles:
                                    if CATALOG_30_TILES[tid_r].famille != FAMILLE_REVE:
                                        continue
                                    ts_r = nxt_st.tiles[tid_r]
                                    if (
                                        ts_r.status != STATUS_ACTIF
                                        or not (1 <= ts_r.reve_col <= z_max)
                                    ):
                                        continue
                                    n_occ = len(ts_r.occupants) + (
                                        0 if cfg_nx.tambour_appel else (1 if ts_r.tambour else 0)
                                    )
                                    if n_occ >= 2:
                                        armed_oubli_cols.add(ts_r.reve_col)
                            track_pen = 0.0
                            for rs in cfg_nx.universal_seats:
                                r = nxt_st.rayons[rs]
                                for m in (r.abatteuse, r.bulldozer):
                                    if m.track_col > 0:
                                        if m.anneaux == 0 and m.track_col in armed_oubli_cols:
                                            track_pen += 0.1
                                        else:
                                            track_pen += 2.5 if m.anneaux == 0 else 0.2
                            sc -= track_pen
                        next_candidates.append((round(sc, 9), nxt_st, nxt_dec, new_hist))

            if not next_candidates:
                break
            next_candidates.sort(
                key=lambda item: (-item[0], _hist_canon_key(peuples, item[3]))
            )
            beam = [
                (st, dec, hist)
                for _, st, dec, hist in next_candidates[: self.beam_width]
            ]

        # Tout état encore actif au bout de max_depth est complété gloutonnement (ordre canonique)
        for st, dec, hist in beam:
            sim_end = st.clone_fast()
            d_cur = dec
            for _ in range(16):
                if d_cur is None:
                    break
                ch = (
                    d_cur.order_items
                    if d_cur.callback_kind == "ORDER"
                    else min(
                        d_cur.choices,
                        key=lambda c: _canonical_choice_key(peuples, c),
                    )
                )
                d_cur = apply_concertation_choice(sim_end, ch)
            completed.append((sim_end, hist))

        if not completed:
            fallback = (
                dec0.order_items
                if dec0.callback_kind == "ORDER"
                else min(
                    dec0.choices, key=lambda c: _canonical_choice_key(peuples, c)
                )
            )
            return (fallback, {})

        # Scoring final + projection d'1 tour sur les meilleurs finalistes en 5.A (départage canonique)
        prelim = sorted(
            (
                (round(self._eval(st), 9), _hist_canon_key(peuples, hist), st, hist)
                for st, hist in completed
            ),
            key=lambda x: (-x[0], x[1]),
        )
        proj_k = min(len(prelim), 2 if self.beam_width <= 6 else 4)
        best_score = -1e18
        best_hkey: tuple[tuple[Any, ...], ...] = prelim[0][1]
        best_hist: tuple[tuple[tuple[Any, ...], Any], ...] = prelim[0][3]

        def _intertemp_sig(s_ref: GameState) -> tuple[Any, ...]:
            cfg_r = s_ref.config
            return (
                tuple(s_ref.tiles[tid].status for tid in cfg_r.active_tiles),
                tuple(s_ref.infiltre_in_bag[rs] for rs in cfg_r.universal_seats),
                tuple(
                    (UNIVERSAL_RANK[cfg_r.peuples[rs]], p.rang)
                    for rs in cfg_r.universal_seats
                    for p in s_ref.rayons[rs].parcelles
                    if p.piege
                ),
                (
                    (
                        tuple(s_ref.couches[rs] for rs in cfg_r.universal_seats),
                        s_ref._central_key(),
                    )
                    if cfg_r.ruleset_profile == RULESET_PROFILE_CANDIDAT
                    else ()
                ),
            )

        need_proj = (
            obs.tour <= 6
            and self.n_next_scenarios > 0
            and proj_k >= 2
            and len({_intertemp_sig(st) for _, _, st, _ in prelim[:proj_k]}) >= 2
        )
        if need_proj:
            for p_sc, hkey, st, hist in prelim[:proj_k]:
                proj = self._next_turn_projection(st)
                tot_sc = round(0.55 * p_sc + 0.45 * proj, 9)
                if tot_sc > best_score or (
                    tot_sc == best_score and hkey < best_hkey
                ):
                    best_score = tot_sc
                    best_hkey = hkey
                    best_hist = hist
        else:
            best_score, best_hkey, _st, best_hist = prelim[0]

        cache = {bk: ch for bk, ch in best_hist}
        chosen = cache.get(key0)
        if chosen is None:
            chosen = (
                dec0.order_items
                if dec0.callback_kind == "ORDER"
                else min(
                    dec0.choices, key=lambda c: _canonical_choice_key(peuples, c)
                )
            )
        return (chosen, cache)

    def _next_turn_projection_candidat(self, state_end: GameState) -> float:
        """Projection rapide d'1 tour sur `v1_0_candidat` (avec Tenir léger non-branchant)."""
        if (
            self.n_next_scenarios <= 0
            or state_end.tour >= 7
            or state_end.result is not None
            or all(state_end.col_sombre)
        ):
            return self._eval(state_end)
        total = 0.0
        for idx in range(self.n_next_scenarios):
            sc_seed = _derive_seed(self.bot_seed, state_end.tour + 1, 777, idx)
            sc = GameScenario.generate(sc_seed, _max_tour=state_end.tour + 1)
            sim = state_end.clone_fast()
            if sim.turn_cursor is None:
                sim.turn_cursor = TurnCursor(stage="TURN_START")
            for _ in range(96):
                if sim.result is not None:
                    break
                req = advance_until_decision(sim, sc, stop_after_turn=True)
                if req is None:
                    break
                if req.kind in ("WAVE1", "WAVE2", "WAVE2_CONFIRM"):
                    obs_r = sim.make_observation(req.seat)
                    ch: Any = self._partner.choose_wave_action(
                        obs_r, req.options, wave=req.wave
                    )
                elif req.kind == "WAVE2_LOCK":
                    if req.own_wave2_chosen is not None:
                        obs_r = sim.make_observation(req.seat)
                        ch = self._partner.choose_wave2_lock(
                            obs_r, req.own_wave2_chosen, req.options
                        )
                    else:
                        ch = True
                elif req.kind == "OISEAUX_DIE":
                    assert req.piece is not None
                    obs_r = sim.make_observation(req.seat)
                    ch = self._partner.choose_oiseaux_die(
                        obs_r, req.piece, (req.dice[0], req.dice[1])
                    )
                else:
                    ch = candidat_fast_default_choice(sim, req)
                apply_decision(
                    sim, ch, sc, actor_seat=req.seat, request_id=req.request_id
                )
            total += self._eval(sim)
        return total / float(self.n_next_scenarios)

    def _beam_plan_candidat(self, obs: PlayerObservation) -> Any:
        """Évaluation générique TurnCursor sous `v1_0_candidat` (zéro code par carte).

        - À la racine d'un `ASSAUT_CHOICE` (`Tenir coûte que coûte`), compare explicitement
          `("TENIR",)` et `("LAISSER_PERCER",)` avec projection du tour suivant.
        - En `CAND_DERNIERE_ACCALMIE`, préserve les pions sources distincts et départage vers
          le pion le moins disputé.
        """
        clean_obs = _strip_hidden_ablation(obs)
        sim0 = reconstruct_open_state(clean_obs)
        req0 = advance_until_decision(sim0, stop_after_turn=True)
        if req0 is None or req0.seat != obs.observer_seat:
            return None
        opts = (
            (req0.order_items, tuple(reversed(req0.order_items)))
            if req0.kind == "CONCERTATION_ORDER"
            else req0.options
        )
        if len(opts) <= 1:
            return opts[0] if opts else None

        peuples = sim0.config.peuples
        max_opts = 24 if req0.kind == "ASSAUT_CHOICE" else max(12, self.beam_width * 3)
        pool = list(opts)
        if len(pool) > max_opts:
            if req0.context == "CAND_DERNIERE_ACCALMIE":
                disputes = _derniere_accalmie_dispute_counts(pool)
                sym_g, sym_r, sym_n = sim0.config.repousse_symbols
                enr = [a for a in pool if a[0] == "ENRACINER"]
                enr.sort(
                    key=lambda a: (
                        -(
                            sym_n
                            if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_NID
                            else (
                                sym_r
                                if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_REVE
                                else sym_g
                            )
                        ),
                        disputes[(str(a[2]), int(a[3]), int(a[4]))],
                        _canonical_choice_key(peuples, a),
                    )
                )
                keep = enr[: max_opts - 1]
                if ("PASSER",) in pool and ("PASSER",) not in keep:
                    keep.append(("PASSER",))
                pool = keep
            else:
                keep = [o for o in pool if o[0] in ("PASSER", "ARRETER")][:1]
                rest = sorted(
                    (o for o in pool if o not in keep),
                    key=lambda o: _canonical_choice_key(peuples, o),
                )
                step = max(1, len(rest) // max(1, max_opts - len(keep)))
                pool = keep + rest[::step][: max_opts - len(keep)]

        disputes_all = (
            _derniere_accalmie_dispute_counts(opts)
            if req0.context == "CAND_DERNIERE_ACCALMIE"
            else {}
        )
        prelim: list[tuple[float, tuple[Any, ...], GameState, Any]] = []
        for opt in pool:
            sim = sim0.clone_fast()
            apply_decision(sim, opt, actor_seat=req0.seat, request_id=req0.request_id)
            candidat_fast_finish_turn(sim)
            sc = self._eval(sim)
            if req0.context == "CAND_DERNIERE_ACCALMIE" and opt[0] == "ENRACINER":
                sk = (str(opt[2]), int(opt[3]), int(opt[4]))
                sc -= 0.01 * float(disputes_all.get(sk, 1))
            prelim.append((round(sc, 9), _canonical_choice_key(peuples, opt), sim, opt))

        prelim.sort(key=lambda x: (-x[0], x[1]))
        proj_k = min(len(prelim), 2 if self.beam_width <= 6 else 4)

        def _sig_cand(s_ref: GameState) -> tuple[Any, ...]:
            cfg_r = s_ref.config
            return (
                tuple(s_ref.tiles[tid].status for tid in cfg_r.active_tiles),
                tuple(s_ref.infiltre_in_bag[rs] for rs in cfg_r.universal_seats),
                tuple(s_ref.couches[rs] for rs in cfg_r.universal_seats),
                s_ref._central_key(),
                tuple(
                    (UNIVERSAL_RANK[cfg_r.peuples[rs]], p.rang)
                    for rs in cfg_r.universal_seats
                    for p in s_ref.rayons[rs].parcelles
                    if p.piege
                ),
            )

        need_proj = (
            obs.tour <= 6
            and not all(obs.col_sombre)
            and self.n_next_scenarios > 0
            and proj_k >= 2
            and (
                req0.kind == "ASSAUT_CHOICE"
                or len({_sig_cand(st) for _, _, st, _ in prelim[:proj_k]}) >= 2
            )
        )
        if not need_proj:
            return prelim[0][3]
        best_opt = prelim[0][3]
        best_tot = -1e18
        best_key = prelim[0][1]
        for p_sc, ckey, st, opt in prelim[:proj_k]:
            proj = self._next_turn_projection_candidat(st)
            tot_sc = round(0.55 * p_sc + 0.45 * proj, 9)
            if tot_sc > best_tot or (tot_sc == best_tot and ckey < best_key):
                best_tot = tot_sc
                best_key = ckey
                best_opt = opt
        return best_opt

    def _query_plan(self, obs: PlayerObservation) -> Any:
        if obs.tour != self._plan_tour:
            self._plan_tour = obs.tour
            self._plans_by_seat.clear()
        if obs.paravents_ouverts and obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            return self._beam_plan_candidat(obs)
        if obs.paravents_ouverts and obs.concertation_cursor is not None:
            # Anticiper les réactions des partenaires ne leur transmet pas
            # le plan. Chacun recalcule à partir des actions rendues publiques.
            cache = self._plans_by_seat.setdefault(obs.observer_seat, {})
            sim_check = reconstruct_open_state(obs)
            bk = sim_check.fast_board_key()
            if bk in cache:
                return cache[bk]
            chosen, new_cache = self._beam_plan_from_obs(obs)
            cache.update(new_cache)
            return chosen
        return None

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        if len(items) <= 1:
            return items
        planned = self._query_plan(obs)
        if (
            isinstance(planned, tuple)
            and len(planned) == len(items)
            and set(planned) == set(items)
        ):
            return tuple(str(x) for x in planned)
        return self._partner.choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        planned = self._query_plan(obs)
        if planned in options:
            return planned
        return self._partner.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        planned = self._query_plan(obs)
        if planned in legal_actions:
            return planned
        return self._partner.choose_accalmie_action(obs, legal_actions)

    # --- Phase de Silence : pré-sélection diversifiée + moyenne sur mondes pondérés ---

    def _preselect_wave_candidates(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> tuple[Action, ...]:
        """Présélection des poses ; avec `protection_gardien`, ajoute les poses propres à la protection.

        Les poses d'un Défenseur tenu en main suivent la présélection d'origine. S'y ajoutent : chaque mise sous
        protection possible, le choix de laisser son protégé sur sa Carte, et les sorties d'un protégé vers les
        parcelles que la présélection d'origine retient pour une pose en forêt.
        """
        if not obs.config.protection_gardien:
            return self._preselect_wave_candidates_classique(obs, legal_actions, wave=wave)
        classiques = tuple(a for a in legal_actions if a[0] in ("FORET", "TUILE") and not est_sortie_protege(a))
        proteger = tuple(a for a in legal_actions if a[0] == "PROTEGER")
        sorties = tuple(a for a in legal_actions if est_sortie_protege(a))
        if not proteger and not sorties:
            return self._preselect_wave_candidates_classique(obs, legal_actions, wave=wave)
        out: list[Action] = []
        if classiques:
            out.extend(self._preselect_wave_candidates_classique(obs, classiques, wave=wave))
        # Conventions muettes contre les doublons, les mêmes que la table attentive : en 1re vague seul le
        # gouverneur du Gardien se présente ; en confirmation, le Peuple le mieux placé garde l'emplacement.
        cfg_p = obs.config
        moi = obs.observer_seat
        if wave == 1:
            proteger = tuple(a for a in proteger if cfg_p.tile_frontier_seats(str(a[1]))[0] == moi)
        elif obs.tentative_wave2:
            mon_rang = UNIVERSAL_RANK[cfg_p.peuples[moi]]
            pris = {
                str(t_act[1])
                for s_t, t_act in obs.tentative_wave2
                if s_t != moi and t_act and t_act[0] == "PROTEGER" and UNIVERSAL_RANK[cfg_p.peuples[s_t]] < mon_rang
            }
            proteger = tuple(a for a in proteger if str(a[1]) not in pris)
        out.extend(sorted(proteger, key=lambda a: _action_tie_key(obs, a))[:2])
        if sorties:
            # Une sortie par parcelle : le Gardien de plus petit numéro (les protégés d'un même joueur se valent)
            par_parcelle: dict[tuple[int, int], Action] = {}
            for a in sorted(sorties, key=lambda x: _action_tie_key(obs, x)):
                par_parcelle.setdefault((int(a[1]), int(a[2])), a)
            fictives = tuple(("FORET", sec, rang, False) for (sec, rang) in par_parcelle)
            retenues = self._preselect_wave_candidates_classique(obs, fictives, wave=wave)
            if obs.config.marqueur_jusqu_a_parade:
                retenues = retenues[:2]  # variante : les mêmes parcelles sont déjà candidates sans marqueur
            for a in retenues:
                if a[0] == "FORET":
                    out.append(par_parcelle[(int(a[1]), int(a[2]))])
        if ("PASSER",) in legal_actions:
            out.append(("PASSER",))
        if not out:
            return tuple(sorted(legal_actions, key=lambda a: _action_tie_key(obs, a)))
        return tuple(out)

    def _preselect_wave_candidates_classique(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> tuple[Action, ...]:
        tile_map = {t.tile_id: t for t in obs.tiles}
        live_actions = [
            a
            for a in legal_actions
            if not (
                a[0] == "TUILE"
                and tile_map[str(a[1])].status == STATUS_A_CONSTRUIRE
                and _tile_build_eff_turns(
                    obs.tour,
                    obs.col_sombre,
                    obs.config.build_end_of_turn,
                    CATALOG_30_TILES[str(a[1])],
                )
                <= 0
            )
        ]
        pool_actions = tuple(live_actions) if live_actions else legal_actions
        if len(pool_actions) <= self.max_wave_cands:
            return tuple(
                sorted(pool_actions, key=lambda a: _action_tie_key(obs, a))
            )

        ray_threats = tuple(_visible_threat_for_ray(obs, r) for r in obs.rayons)
        ally_tent_tile_cnt: dict[str, int] = {}
        ally_tamb_tiles: set[str] = set()
        confirm_assignments: dict[int, str | None] = {}
        if wave == 2 and obs.tentative_wave2:
            confirm_assignments = compute_wave2_confirm_assignments(
                obs,
                pairing_convention=self.pairing_convention,
                cap_vigil_to_quorum=True,
                clairiere_audace=self.sonde_clairiere_audace,
            )
            for s_t, t_act in obs.tentative_wave2:
                if s_t != obs.observer_seat and t_act and t_act[0] == "TUILE":
                    tid_t = str(t_act[1])
                    ally_tent_tile_cnt[tid_t] = ally_tent_tile_cnt.get(tid_t, 0) + 1
                    if obs.config.peuples[s_t] == PEUPLE_HUMAINS and bool(t_act[2]):
                        ally_tamb_tiles.add(tid_t)
        scored: list[tuple[float, tuple[Any, ...], Action]] = []
        forest_cands: list[tuple[float, tuple[Any, ...], Action]] = []
        coeur_cands: list[tuple[float, tuple[Any, ...], Action]] = []
        build_cands: list[tuple[float, int, str, tuple[Any, ...], Action]] = []
        active_reve_cands: list[tuple[float, tuple[Any, ...], Action]] = []
        active_gard_cands: list[tuple[float, tuple[Any, ...], Action]] = []
        vigil_cands: list[tuple[float, tuple[Any, ...], Action]] = []

        cfg = obs.config
        cheffe_etat = 0
        has_entame_board = False
        if cfg.cheffe_chantier_entame and wave == 2:
            cheffe_etat, _ = _humains_engagement_reve_ready_2places(
                cfg, obs.tiles, obs.tentative_wave2, obs.hands, obs.tambour_en_reserve
            )
            has_entame_board = any(
                t_c.status == STATUS_A_CONSTRUIRE and len(t_c.occupants) >= 1
                for t_c in obs.tiles
            )
        use_d2ter_p = cfg.oubli_case_entiere or cfg.tambour_appel
        n_secret_p = (
            sum(
                1
                for sd_s in obs.seat_draws
                if sd_s.seat != obs.observer_seat
                and not sd_s.is_public
                and sd_s.has_secret_draw
            )
            if use_d2ter_p
            else 0
        )
        n_secret_v = sum(
            1
            for sd_s in obs.seat_draws
            if sd_s.seat != obs.observer_seat
            and not sd_s.is_public
            and sd_s.has_secret_draw
        )
        veillee_o = lire_la_veillee(cfg, obs.tiles)
        quorum = veillee_o.joueurs_a_reunir()
        total_sanc = sum(
            1
            for tv in obs.tiles
            if tv.status == STATUS_EN_REPOUSSE
            and not tv.repousse_epuisee
            and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
        )
        free_sanc_o = sum(
            1
            for tv in obs.tiles
            if tv.status == STATUS_EN_REPOUSSE
            and not tv.repousse_epuisee
            and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            and tv.free_places >= 1
        )
        w1_vigil_seats = {
            occ_s
            for tv in obs.tiles
            if tv.status == STATUS_EN_REPOUSSE
            and not tv.repousse_epuisee
            and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            for occ_s in tv.occupants
        }
        avail_other_v = {
            s_i
            for s_i, h_i in enumerate(obs.hands)
            if s_i != obs.observer_seat
            and h_i >= 1
            and s_i not in w1_vigil_seats
            and s_i not in veillee_o.d_office
        }
        max_distinct_v = len(
            veillee_o.hors_d_office(w1_vigil_seats | {obs.observer_seat} | avail_other_v)
        )
        already_formed_o = veillee_o.formee_avec(w1_vigil_seats)
        voix_manquantes_after_me_o = max(
            0,
            veillee_o.quorum
            - len((w1_vigil_seats | {obs.observer_seat}) | veillee_o.d_office),
        )
        cur_percees_o = sum(len(r.jetons_percee) for r in obs.rayons)
        uncov_vis_v = sum(1 for sv, _rg, gp in ray_threats if sv > 0.0 and gp > 0)
        if self.sonde_clairiere_audace:
            percees_att_raw = cur_percees_o + uncov_vis_v
            percees_att_o = (
                max(0, percees_att_raw - 1)
                if (wave == 1 or bool(w1_vigil_seats))
                else percees_att_raw
            )
        else:
            percees_att_o = cur_percees_o + uncov_vis_v + (1 if n_secret_v >= 3 else 0)

        vis_cols_pre = _visible_machine_col_counts(obs)

        for act in pool_actions:
            tk = _action_tie_key(obs, act)
            if act[0] == "FORET":
                rs, rg, wd = int(act[1]), int(act[2]), bool(act[3])
                ray = obs.rayons[rs]
                p = ray.parcelles[rg - 1]
                sev, t_rg, gap = ray_threats[rs]
                sc = p.arbres_debout * 2.5 + p.souches * 0.5
                if sev > 0.0 and rg == t_rg:
                    add_s = sev + (36.0 if gap == 1 else (42.0 if gap == 2 and wd else 15.0))
                    if self.sonde_coeur_atele and rg == 5 and (p.arbres_debout + p.souches) >= 1:
                        add_s *= 1.35
                    sc += add_s
                if obs.patron_ray == rs:
                    sc += 22.0
                if rg == 5:
                    sc += 16.0
                    if self.sonde_coeur_atele and (p.arbres_debout + p.souches) >= 1:
                        auras_ck = ray_frontier_auras(cfg, tile_map, rs)
                        if auras_ck.coeur_bonus > 0 and len(p.defenseurs) == 0:
                            sc += 10.0 * float(auras_ck.coeur_bonus)
                        max_mpos = max(
                            (
                                m_c.pos
                                for m_c in (ray.abatteuse, ray.bulldozer)
                                if not m_c.retiree and not m_c.couchee and m_c.anneaux == 0
                            ),
                            default=0,
                        )
                        if max_mpos >= 3:
                            sc += 28.0 if max_mpos >= 4 else 14.0
                if ray.dernier_rempart == rg:
                    sc += 12.0
                if ray.abatteuse.pos == rg and not ray.abatteuse.retiree:
                    sc += 10.0
                if wd:
                    sc += 5.0 if (sev > 0.0 and rg == t_rg and gap >= 2) else -10.0
                if wave == 1 and rs == obs.observer_seat:
                    sc += 3.0
                if (
                    cfg.parade_maintien
                    or cfg.parade_couche != "aucun"
                    or cfg.parade_super_recul
                ):
                    sc += _volet3a_forest_parade_bonus(
                        obs, rs, rg, wd, include_hidden=True
                    )[0]
                entry = (sc, tk, act)
                forest_cands.append(entry)
                if (
                    self.sonde_coeur_atele
                    and rg == 5
                    and (p.arbres_debout + p.souches) >= 1
                    and (
                        (sev > 0.0 and t_rg == 5)
                        or max(
                            (
                                m_c.pos
                                for m_c in (ray.abatteuse, ray.bulldozer)
                                if not m_c.retiree and not m_c.couchee and m_c.anneaux == 0
                            ),
                            default=0,
                        )
                        >= 3
                    )
                ):
                    coeur_cands.append(entry)
                scored.append(entry)
            elif act[0] == "TUILE":
                tid = str(act[1])
                wt = bool(act[2])
                to = tile_map[tid]
                td = CATALOG_30_TILES[tid]
                if to.status == STATUS_A_CONSTRUIRE:
                    if (
                        cfg.tambour_appel
                        and td.famille == FAMILLE_REVE
                        and (
                            (len(to.occupants) == 1 and to.tambour)
                            or (len(to.occupants) == 0 and tid in ally_tamb_tiles)
                        )
                    ):
                        scored.append((-30.0, tk, act))
                        continue
                    eff_turns = _tile_build_eff_turns(
                        obs.tour, obs.col_sombre, cfg.build_end_of_turn, td
                    )
                    if eff_turns <= 0:
                        scored.append((-60.0, tk, act))
                        continue
                    is_tamb_combo = (
                        wt and td.famille == FAMILLE_REVE and to.free_places == 2
                    )
                    if wave == 2 and obs.tentative_wave2:
                        if len(to.occupants) == 1 or is_tamb_combo:
                            sc = (
                                34.0
                                if ally_tent_tile_cnt.get(tid, 0) == 0
                                else 16.0
                            )
                        elif len(to.occupants) == 0:
                            sc = (
                                64.0
                                if confirm_assignments.get(obs.observer_seat) == tid
                                else -25.0
                            )
                        else:
                            sc = 16.0
                    else:
                        life_f = min(1.0, float(eff_turns) / 5.0)
                        sc = (
                            (24.0 + 10.0 * life_f)
                            if (len(to.occupants) == 1 or is_tamb_combo)
                            else (14.0 + 6.0 * life_f)
                        )
                        if (
                            wave == 2
                            and not obs.tentative_wave2
                            and cfg.cheffe_chantier_entame
                            and cheffe_etat >= 1
                            and len(to.occupants) == 0
                            and not to.tambour
                            and not has_entame_board
                        ):
                            sc += 24.0 if cheffe_etat == 2 else 12.0
                    if not to.is_neutralized and obs.tour <= 5:
                        aura_p = frontier_aura_pressure_score(
                            cfg, tid, obs.rayons, obs.tour
                        )
                        if aura_p > 0.0:
                            add_a = 5.0 * aura_p
                            if self.sonde_coeur_atele and tile_coeur_defense_bonus(cfg, tid) > 0:
                                f0_ck, f1_ck = cfg.tile_frontier_seats(tid)
                                ct = sum(
                                    obs.rayons[fs].parcelles[4].arbres_debout
                                    + obs.rayons[fs].parcelles[4].souches
                                    for fs in (f0_ck, f1_ck)
                                    if not obs.rayons[fs].est_rase
                                )
                                if ct >= 1:
                                    add_a = add_a * 1.35 + 0.6 * float(ct)
                            sc += add_a
                        elif tile_auto_roots_clairiere_on_eclosion(cfg, tid):
                            f0_e, f1_e = cfg.tile_frontier_seats(tid)
                            ready_e = obs.reserve_insectes >= 1 and any(
                                px.insectes >= 1
                                for fs_e in (f0_e, f1_e)
                                for px in obs.rayons[fs_e].parcelles
                                if px.est_boisee_non_couverte
                            )
                            sc += 4.5 if ready_e else 2.0
                        elif tile_glides_per_defender(cfg, tid) >= 2:
                            sc += 3.0
                    prox_rank = (
                        0
                        if td.gouverneur == obs.observer_peuple
                        else (1 if td.voisin == obs.observer_peuple else 2)
                    )
                    build_cands.append((sc, prox_rank, td.famille, tk, act))
                    scored.append((sc, tk, act))
                elif (
                    to.status == STATUS_EN_REPOUSSE
                    and td.famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                    and not to.repousse_epuisee
                ):
                    if (
                        cfg.disable_triomphe
                        or obs.post_triomphe
                        or obs.tour >= 7
                        or all(obs.col_sombre)
                        or self.objective == ObjectiveMode.CONSERVATION_PURE
                        or total_sanc < quorum
                        or max_distinct_v < quorum
                        or (obs.observer_seat in w1_vigil_seats and total_sanc <= quorum)
                        or obs.observer_seat in veillee_o.d_office
                        or (veillee_o.places_communes and already_formed_o)
                        or (
                            veillee_o.places_communes
                            and (
                                free_sanc_o < 1 + voix_manquantes_after_me_o
                                or len(avail_other_v) < voix_manquantes_after_me_o
                            )
                        )
                    ):
                        sc = -75.0 if (veillee_o.places_communes and already_formed_o) else -65.0
                    elif wave == 2 and obs.tentative_wave2:
                        sc = (
                            64.0
                            if confirm_assignments.get(obs.observer_seat) == tid
                            else -75.0
                        )
                    else:
                        marge_o = veillee_o.marge(min(total_sanc, max_distinct_v))
                        allow_w1_call = (
                            wave == 1
                            and veillee_o.places_communes
                            and marge_o > percees_att_o
                        )
                        if (
                            wave == 1
                            and self.objective != ObjectiveMode.TRIOMPHE_PRIORITAIRE
                            and not allow_w1_call
                        ):
                            sc = -35.0
                        elif (
                            marge_o <= (percees_att_o if veillee_o.places_communes else uncov_vis_v)
                            and self.objective != ObjectiveMode.TRIOMPHE_PRIORITAIRE
                        ):
                            sc = -40.0
                        else:
                            ref_p = percees_att_o if veillee_o.places_communes else uncov_vis_v
                            sc = 30.0 + 8.0 * float(max(0, marge_o - ref_p))
                            if obs.observer_peuple == td.gouverneur:
                                sc += 3.0
                            elif obs.observer_peuple == td.voisin:
                                sc += 1.5
                    entry = (sc, tk, act)
                    if sc > 0.0:
                        vigil_cands.append(entry)
                    scored.append(entry)
                elif td.famille == FAMILLE_REVE and to.status == STATUS_ACTIF:
                    if use_d2ter_p:
                        f0_p, f1_p = cfg.tile_frontier_seats(tid)
                        zone_max_p = max_col_oubli_reve(cfg)
                        in_zone_p = 1 <= to.reve_col <= zone_max_p
                        n_vis_p = 0
                        exp_hid_p = 0.0
                        if cfg.oubli_case_entiere:
                            if in_zone_p:
                                vis_tp: set[tuple[int, str]] = set()
                                for r_obs in obs.rayons:
                                    if r_obs.est_rase:
                                        continue
                                    if (
                                        not r_obs.abatteuse.retiree
                                        and not r_obs.abatteuse.couchee
                                        and r_obs.abatteuse.anneaux == 0
                                        and r_obs.abatteuse.track_col == to.reve_col
                                    ):
                                        vis_tp.add((r_obs.seat, MACHINE_ABATTEUSE))
                                    if (
                                        not r_obs.bulldozer.retiree
                                        and not r_obs.bulldozer.couchee
                                        and r_obs.bulldozer.anneaux == 0
                                        and r_obs.bulldozer.track_col == to.reve_col
                                    ):
                                        vis_tp.add((r_obs.seat, "BULLDOZER"))
                                for sd_obs in obs.seat_draws:
                                    dp_obs = sd_obs.revealed_piece
                                    if (
                                        dp_obs is None
                                        or dp_obs.kind != PIECE_KIND_MACHINE
                                        or not sd_obs.dice
                                        or sd_obs.dice[0] != to.reve_col
                                    ):
                                        continue
                                    ms_obs = cfg.seat_of(dp_obs.peuple or "")
                                    if ms_obs is None or obs.rayons[ms_obs].est_rase:
                                        continue
                                    r_chk = obs.rayons[ms_obs]
                                    m_chk = (
                                        r_chk.abatteuse
                                        if dp_obs.subtype == MACHINE_ABATTEUSE
                                        else r_chk.bulldozer
                                    )
                                    if not m_chk.retiree and not m_chk.couchee and m_chk.anneaux == 0:
                                        vis_tp.add((ms_obs, dp_obs.subtype or ""))
                                n_vis_p = len(vis_tp)
                                if n_secret_p > 0:
                                    s_op_p = (
                                        to.occupants[0]
                                        if (len(to.occupants) == 1 and not to.tambour)
                                        else None
                                    )
                                    if (
                                        s_op_p is not None
                                        and s_op_p != obs.observer_seat
                                        and not obs.seat_draws[s_op_p].is_public
                                        and obs.seat_draws[s_op_p].has_secret_draw
                                    ):
                                        sig_p = 0.85 * (
                                            1.10 if obs.hands[s_op_p] < 1 else 0.75
                                        )
                                        exp_hid_p = (
                                            float(max(0, n_secret_p - 1)) * 0.85
                                        ) / 6.0 + sig_p
                                    else:
                                        exp_hid_p = (float(n_secret_p) * 0.85) / 6.0
                        else:
                            f_mach_p = False
                            if to.reve_col > 0:
                                for sd_obs in obs.seat_draws:
                                    dp_obs = sd_obs.revealed_piece
                                    if (
                                        dp_obs is None
                                        or dp_obs.kind != PIECE_KIND_MACHINE
                                        or not sd_obs.dice
                                    ):
                                        continue
                                    ms_obs = cfg.seat_of(dp_obs.peuple or "")
                                    if ms_obs in (f0_p, f1_p) and sd_obs.dice[0] >= to.reve_col:
                                        r_chk = obs.rayons[ms_obs]
                                        m_chk = (
                                            r_chk.abatteuse
                                            if dp_obs.subtype == MACHINE_ABATTEUSE
                                            else r_chk.bulldozer
                                        )
                                        if (
                                            not r_chk.est_rase
                                            and not m_chk.retiree
                                            and not m_chk.couchee
                                            and m_chk.anneaux == 0
                                        ):
                                            f_mach_p = True
                                            break
                                if not f_mach_p:
                                    for ms_obs in (f0_p, f1_p):
                                        r_obs = obs.rayons[ms_obs]
                                        if r_obs.est_rase:
                                            continue
                                        if (
                                            (
                                                not r_obs.abatteuse.retiree
                                                and not r_obs.abatteuse.couchee
                                                and r_obs.abatteuse.anneaux == 0
                                                and r_obs.abatteuse.track_col >= to.reve_col
                                            )
                                            or (
                                                not r_obs.bulldozer.retiree
                                                and not r_obs.bulldozer.couchee
                                                and r_obs.bulldozer.anneaux == 0
                                                and r_obs.bulldozer.track_col >= to.reve_col
                                            )
                                        ):
                                            f_mach_p = True
                                            break
                            n_vis_p = 1 if f_mach_p else 0
                            exp_hid_p = (
                                (float(n_secret_p) / 6.0)
                                * float(max(0, 7 - to.reve_col))
                                * (2.0 / float(cfg.n_players))
                                if n_secret_p > 0 and to.reve_col > 0
                                else 0.0
                            )
                        f_threat_p = ray_threats[f0_p][0] > 0.0 or ray_threats[f1_p][0] > 0.0
                        has_bt_p = any(
                            t_c.status == STATUS_A_CONSTRUIRE
                            and (not cfg.cheffe_chantier_entame or len(t_c.occupants) >= 1)
                            for t_c in obs.tiles
                        )
                        sc = _d2ter_active_reve_score(
                            cfg=cfg,
                            tid=tid,
                            reve_col=to.reve_col,
                            occupants=to.occupants,
                            has_tamb=to.tambour,
                            is_neutralized=to.is_neutralized,
                            with_tamb=wt,
                            ally_humains_with_tamb=(tid in ally_tamb_tiles),
                            observer_peuple=obs.observer_peuple,
                            reserve_anneaux=obs.reserve_anneaux,
                            n_vis_on_reve=n_vis_p,
                            exp_hidden_on_reve=exp_hid_p,
                            n_secret=n_secret_p,
                            frontier_threat=f_threat_p,
                            has_build_target=has_bt_p,
                            probe_val=0.0 if to.is_neutralized else 0.65,
                            etouffeur_bonus=0.0,
                            tile_knowledge=1.0,
                            sprint_mode=(self.objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE),
                            patron_ray_set=obs.patron_ray is not None,
                            col_sombre=obs.col_sombre,
                            wave=wave,
                            for_preselect=True,
                        )
                        if wt and sc > -20.0:
                            sc += 8.0
                        entry = (sc, tk, act)
                        if sc > -20.0:
                            active_reve_cands.append(entry)
                        scored.append(entry)
                    else:
                        occ = len(to.occupants) + (1 if to.tambour else 0)
                        span_f = float(max(0, 7 - to.reve_col)) / 6.0 if to.reve_col > 0 else 0.0
                        sc = 26.0 + 6.0 * span_f + (12.0 if occ == 1 else 6.0) + (8.0 if wt else 0.0)
                        entry = (sc, tk, act)
                        active_reve_cands.append(entry)
                        scored.append(entry)
                elif td.famille == FAMILLE_GARDIEN and to.status == STATUS_ACTIF:
                    if to.is_neutralized:
                        sc = -5.0
                    elif tile_glides_per_defender(cfg, tid) >= 1:
                        k_gp = tile_glides_per_defender(cfg, tid)
                        act_reves_p = [
                            t_r
                            for t_r in obs.tiles
                            if t_r.status == STATUS_ACTIF
                            and CATALOG_30_TILES[t_r.tile_id].famille == FAMILLE_REVE
                            and t_r.reve_col > 0
                        ]
                        if not act_reves_p:
                            sc = -10.0
                        else:
                            best_gp = max(
                                score_reve_glide_target(
                                    cfg,
                                    obs.tour,
                                    obs.col_sombre,
                                    obs.patron_ray is not None,
                                    obs.rayons,
                                    tile_map,
                                    t_r.tile_id,
                                    k_gp,
                                    visible_machine_cols=vis_cols_pre,
                                )
                                for t_r in act_reves_p
                            )
                            sc = 18.0 + max(0.25, best_gp / 20.0) * 24.0
                    else:
                        sc = 24.0
                    if (
                        self.sonde_gardiens_v1
                        and wave == 1
                        and td.is_voluntary_gardien
                        and not to.is_neutralized
                        and sc > 0.0
                    ):
                        f0_g, f1_g = cfg.tile_frontier_seats(tid)
                        sc = sc * 1.30 + (
                            8.0
                            if (ray_threats[f0_g][0] > 0.0 or ray_threats[f1_g][0] > 0.0)
                            else 0.0
                        )
                    entry = (sc, tk, act)
                    active_gard_cands.append(entry)
                    scored.append(entry)

        forest_cands.sort(key=lambda x: (-x[0], x[1]))
        if coeur_cands:
            coeur_cands.sort(key=lambda x: (-x[0], x[1]))
        build_cands.sort(key=lambda x: (-x[0], x[1], x[3]))
        active_reve_cands.sort(key=lambda x: (-x[0], x[1]))
        active_gard_cands.sort(key=lambda x: (-x[0], x[1]))
        vigil_cands.sort(key=lambda x: (-x[0], x[1]))
        scored.sort(key=lambda x: (-x[0], x[1]))

        picked: list[Action] = []
        seen: set[Action] = set()

        def _take(lst: list[tuple[float, tuple[Any, ...], Action]], count: int) -> None:
            for _, _, a in lst[:count]:
                if len(picked) >= self.max_wave_cands:
                    return
                if a not in seen:
                    seen.add(a)
                    picked.append(a)

        _take(forest_cands, 2)
        if self.sonde_coeur_atele and coeur_cands:
            _take(coeur_cands, 1)
        if self.sonde_gardiens_v1 and wave == 1:
            _take(active_gard_cands, 2)
        if self.sonde_clairiere_audace:
            _take(vigil_cands, 1)
        # Constructions : meilleur représentant de chaque famille présente puis budget 3-4
        build_budget = 3 if self.max_wave_cands <= 6 else 4
        build_taken = 0
        seen_fams: set[str] = set()
        for _, _, fam_b, _, a in build_cands:
            if len(picked) >= self.max_wave_cands or build_taken >= build_budget:
                break
            if fam_b in seen_fams:
                continue
            seen_fams.add(fam_b)
            if a not in seen:
                seen.add(a)
                picked.append(a)
                build_taken += 1
        for _, _, _, _, a in build_cands:
            if len(picked) >= self.max_wave_cands or build_taken >= build_budget:
                break
            if a not in seen:
                seen.add(a)
                picked.append(a)
                build_taken += 1
        _take(vigil_cands, 1)
        _take(active_reve_cands, 1)
        _take(active_gard_cands, 1)
        _take(scored, self.max_wave_cands)
        if active_gard_cands:
            has_vol_gard = any(
                a[0] == "TUILE"
                and tile_map[str(a[1])].status == STATUS_ACTIF
                and CATALOG_30_TILES[str(a[1])].is_voluntary_gardien
                for a in picked
            )
            if not has_vol_gard:
                best_vol_gard = next(
                    (
                        a
                        for _, _, a in active_gard_cands
                        if a[0] == "TUILE"
                        and CATALOG_30_TILES[str(a[1])].is_voluntary_gardien
                        and not tile_map[str(a[1])].is_neutralized
                        and a not in seen
                    ),
                    None,
                )
                if best_vol_gard is not None:
                    if len(picked) < self.max_wave_cands:
                        seen.add(best_vol_gard)
                        picked.append(best_vol_gard)
                    elif len(picked) >= 2:
                        forest_indices = [
                            i for i, a in enumerate(picked) if a[0] == "FORET"
                        ]
                        crit_forest_indices = [
                            i
                            for i in forest_indices
                            if (
                                (
                                    ray_threats[int(picked[i][1])][0] > 0.0
                                    and int(picked[i][2])
                                    == ray_threats[int(picked[i][1])][1]
                                )
                                or int(picked[i][2]) == 5
                            )
                        ]
                        sole_forest = (
                            forest_indices[0] if len(forest_indices) == 1 else -1
                        )
                        sole_crit_forest = (
                            crit_forest_indices[0]
                            if len(crit_forest_indices) == 1
                            else -1
                        )
                        for idx in range(len(picked) - 1, -1, -1):
                            if idx == sole_forest or idx == sole_crit_forest:
                                continue
                            picked[idx] = best_vol_gard
                            break
        return tuple(picked)

    def _simulate_w2_confirm_on_subs(
        self,
        sim: GameState,
        subs: dict[int, Action],
        *,
        protected_seat: int | None = None,
    ) -> None:
        cfg = sim.config
        peuples = cfg.peuples
        parav_open = sim.paravents_ouverts or cfg.open_paravents_bound
        tisseur = sim.tisseur_actif_debut_tour

        def _visible_machine_threats_for_seat(seat_v: int) -> dict[tuple[int, int], int]:
            """Plus grand déficit de défense visible par (r_seat, rang) pour `seat_v`."""
            gaps: dict[tuple[int, int], int] = {}
            for rs_v in cfg.universal_seats:
                ray_v = sim.rayons[rs_v]
                if ray_v.est_rase:
                    continue
                dr_v = ray_v.dernier_rempart() or 0
                auras_c = ray_frontier_auras(cfg, sim.tiles, rs_v)
                for sd_s in cfg.universal_seats:
                    sd = sim.seat_draws[sd_s]
                    dp = sd.drawn_piece
                    if dp is None or dp.kind != PIECE_KIND_MACHINE or not sd.dice:
                        continue
                    if dp.peuple != ray_v.peuple:
                        continue
                    can_see = (
                        sd_s == seat_v
                        or parav_open
                        or (
                            tisseur
                            and (
                                peuples[sd_s] == PEUPLE_ENTITES
                                or peuples[sd_s] == PEUPLE_INSECTES
                            )
                        )
                    )
                    if not can_see:
                        continue
                    mach = (
                        ray_v.abatteuse
                        if dp.subtype == MACHINE_ABATTEUSE
                        else ray_v.bulldozer
                    )
                    if mach.retiree or mach.couchee or mach.anneaux >= 1:
                        continue
                    tac = sim.tactic_at(sd.dice[0])
                    pos = mach.pos
                    av_c = effective_avance_steps(tac, auras_c)
                    for _ in range(av_c):
                        nxt = 0
                        for r_idx in range(pos + 1, 6):
                            pp = ray_v.parcelles[r_idx - 1]
                            if (pp.arbres_debout + pp.souches) >= 1 and not pp.matamata_couvre:
                                nxt = r_idx
                                break
                        if nxt == 0 or (dr_v and nxt > dr_v):
                            break
                        pos = nxt
                    p_v = ray_v.parcelles[pos - 1]
                    if p_v.piege:
                        continue
                    seuil = effective_combat_seuil(p_v, tac, auras_c)
                    cur_def = effective_parcel_defense(p_v, auras_c)
                    if cur_def < seuil:
                        key_g = (rs_v, pos)
                        need_g = seuil - cur_def
                        if need_g > gaps.get(key_g, 0):
                            gaps[key_g] = need_g
            return gaps

        def _has_visible_crit_at(seat_v: int, r_seat: int, rang: int) -> bool:
            if not (rang == 5 or sim.patron_ray == r_seat):
                return False
            ray_v = sim.rayons[r_seat]
            if ray_v.est_rase:
                return False
            return (r_seat, rang) in _visible_machine_threats_for_seat(seat_v)

        by_zero: dict[str, list[tuple[int, bool]]] = {}
        by_vigil: dict[str, list[int]] = {}
        for s_t, act_t in subs.items():
            if act_t and act_t[0] == "TUILE":
                tid_t = str(act_t[1])
                ts_t = sim.tiles.get(tid_t)
                if ts_t is None:
                    continue
                if ts_t.status == STATUS_A_CONSTRUIRE and len(ts_t.occupants) == 0:
                    by_zero.setdefault(tid_t, []).append((s_t, bool(act_t[2])))
                elif (
                    ts_t.status == STATUS_EN_REPOUSSE
                    and not ts_t.repousse_epuisee
                    and not ts_t.occupants
                    and CATALOG_30_TILES[tid_t].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                ):
                    by_vigil.setdefault(tid_t, []).append(s_t)

        # Diagnostic C1 : auparavant, _simulate_w2_confirm_on_subs ne recrutait aucun partenaire
        # manquant sur la Clairière et repliait tout le monde dès qu'un seul Veilleur manquait.
        # Cela bridait structurellement les tables à 4J/5J (seuil 3) et 6J (seuil 4), alors
        # que la Clairière ouvre des places communes pouvant accueillir un 2nd/3e Veilleur.
        vigil_locked_seats: set[int] = set()
        w1_vigil_seats = {
            occ_s
            for ts_v in sim.tiles.values()
            if ts_v.status == STATUS_EN_REPOUSSE
            and not ts_v.repousse_epuisee
            and CATALOG_30_TILES[ts_v.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            for occ_s in ts_v.occupants
        }
        if by_vigil or (cfg.clairiere and w1_vigil_seats):
            veillee_s = lire_la_veillee(cfg, [sim.tiles[tid_v] for tid_v in cfg.active_tiles])
            v_winners: list[int] = []
            v_losers: list[int] = []
            for tid_v in sorted(by_vigil.keys()):
                td_v = CATALOG_30_TILES[tid_v]
                ordered_v = sorted(
                    by_vigil[tid_v],
                    key=lambda s: (
                        0
                        if peuples[s] == td_v.gouverneur
                        else (1 if peuples[s] == td_v.voisin else 2),
                        UNIVERSAL_RANK[peuples[s]],
                    ),
                )
                v_winners.append(ordered_v[0])
                v_losers.extend(ordered_v[1:])
            if veillee_s.places_communes:
                # Places communes : une seule file dans l'ordre universel, un pion par joueur
                cand_s = {
                    s
                    for sieges in by_vigil.values()
                    for s in sieges
                    if s not in w1_vigil_seats
                }
                excluded_office = sorted(
                    cand_s & veillee_s.d_office,
                    key=lambda s: UNIVERSAL_RANK[peuples[s]],
                )
                file_s = sorted(
                    cand_s - veillee_s.d_office,
                    key=lambda s: UNIVERSAL_RANK[peuples[s]],
                )
                libres_tids = sorted(
                    tid_l
                    for tid_l in cfg.active_tiles
                    if sim.tiles[tid_l].status == STATUS_EN_REPOUSSE
                    and not sim.tiles[tid_l].repousse_epuisee
                    and CATALOG_30_TILES[tid_l].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                    and sim.tile_free_places(tid_l) >= 1
                )
                needed = max(
                    0,
                    veillee_s.joueurs_a_reunir()
                    - len(veillee_s.hors_d_office(w1_vigil_seats)),
                )
                recruited: list[int] = []
                if needed == 0 or len(file_s) >= needed:
                    cap_s = min(len(libres_tids), needed)
                    v_winners = file_s[:cap_s]
                    surplus = file_s[cap_s:] + excluded_office
                    # Conserver un Veilleur surnuméraire de l'observateur pour mesurer son coût réel
                    if needed == 0 and protected_seat in surplus:
                        surplus.remove(protected_seat)
                    v_losers = surplus
                elif (
                    cfg.clairiere
                    and self.pairing_convention
                    and not cfg.disable_triomphe
                    and sim.triomphe_snapshot is None
                    and sim.tour <= 6
                    and not all(sim.col_sombre)
                    and sim.clairiere_ouverte()
                    and self.objective != ObjectiveMode.CONSERVATION_PURE
                ):
                    voix_manquantes = needed - len(file_s)
                    if len(libres_tids) >= len(file_s) + voix_manquantes:
                        ref_seat = protected_seat if protected_seat is not None else -1
                        threat_gaps = _visible_machine_threats_for_seat(ref_seat)
                        tent_f_cnt: dict[tuple[int, int], int] = {}
                        for act_f in subs.values():
                            if act_f and act_f[0] == "FORET":
                                kf = (int(act_f[1]), int(act_f[2]))
                                tent_f_cnt[kf] = tent_f_cnt.get(kf, 0) + (
                                    2 if bool(act_f[3]) else 1
                                )
                        percees_base = sum(
                            len(r.jetons_percee) for r in sim.rayons
                        ) + sum(
                            1
                            for key_g, need_g in threat_gaps.items()
                            if need_g > tent_f_cnt.get(key_g, 0)
                        )
                        if not parav_open:
                            n_hid = sum(
                                1
                                for sd_h in cfg.universal_seats
                                if sd_h != ref_seat
                                and sim.seat_draws[sd_h].drawn_piece is not None
                                and not (
                                    tisseur
                                    and peuples[sd_h] in (PEUPLE_ENTITES, PEUPLE_INSECTES)
                                )
                            )
                            if n_hid >= (5 if self.sonde_clairiere_audace else 3):
                                percees_base += 1
                        file_s_set = set(file_s)
                        eligible: list[tuple[int, int, int, int]] = []
                        for s_c in sorted(
                            subs.keys(), key=lambda s: UNIVERSAL_RANK[peuples[s]]
                        ):
                            if (
                                s_c == protected_seat
                                or s_c in w1_vigil_seats
                                or s_c in file_s_set
                                or s_c in veillee_s.d_office
                            ):
                                continue
                            act_c = subs[s_c]
                            breaks_parade = 0
                            is_tile_act = 0
                            if act_c and act_c[0] == "FORET":
                                r_c, rg_c, wd_c = (
                                    int(act_c[1]),
                                    int(act_c[2]),
                                    bool(act_c[3]),
                                )
                                ray_c = sim.rayons[r_c]
                                if not ray_c.est_rase:
                                    p_c = ray_c.parcelles[rg_c - 1]
                                    is_last_c = (
                                        ray_c.total_arbres() > 0
                                        and ray_c.total_arbres() == p_c.arbres_debout
                                    )
                                    need_g = threat_gaps.get((r_c, rg_c), 0)
                                    if need_g > 0:
                                        if (
                                            rg_c == 5
                                            or sim.patron_ray == r_c
                                            or is_last_c
                                        ):
                                            continue
                                        tot_here = tent_f_cnt.get((r_c, rg_c), 0)
                                        drop = 2 if wd_c else 1
                                        if tot_here >= need_g > tot_here - drop:
                                            breaks_parade = 1
                            elif act_c and act_c[0] == "TUILE":
                                is_tile_act = 1
                            eligible.append(
                                (breaks_parade, is_tile_act, UNIVERSAL_RANK[peuples[s_c]], s_c)
                            )
                        eligible.sort()
                        if len(eligible) >= voix_manquantes:
                            picked = eligible[:voix_manquantes]
                            percees_proj = percees_base + sum(x[0] for x in picked)
                            marge_eveil = veillee_s.marge(len(w1_vigil_seats) + needed)
                            if marge_eveil > percees_proj:
                                recruited = [x[3] for x in picked]
                    if recruited:
                        v_winners = list(file_s)
                        for idx_r, s_rec in enumerate(recruited):
                            tid_free = libres_tids[len(file_s) + idx_r]
                            subs[s_rec] = ("TUILE", tid_free, False)
                            v_winners.append(s_rec)
                        v_losers = list(excluded_office)
                    else:
                        v_winners = list(file_s)
                        v_losers = list(excluded_office)
                else:
                    v_winners = list(file_s)
                    v_losers = list(excluded_office)
            distinct_v = w1_vigil_seats | set(v_winners)
            if not veillee_s.formee_avec(distinct_v):
                retreat_seats = v_winners + v_losers
            else:
                retreat_seats = v_losers
                vigil_locked_seats = set(v_winners)
            for s_ret in retreat_seats:
                ray_ret = sim.rayons[s_ret]
                if not ray_ret.est_rase:
                    subs[s_ret] = ("FORET", s_ret, ray_ret.abatteuse.pos, False)

        solo_map: dict[str, int] = {}
        for tid_t, entries in by_zero.items():
            td_t = CATALOG_30_TILES[tid_t]
            kept_entries = [e for e in entries if e[0] not in vigil_locked_seats]
            if len(kept_entries) == 1:
                s_e, wt_e = kept_entries[0]
                if td_t.famille == FAMILLE_REVE and peuples[s_e] == PEUPLE_HUMAINS and wt_e:
                    continue
                solo_map[tid_t] = s_e

        if not solo_map:
            return

        solo_tids = sorted(
            solo_map.keys(),
            key=lambda tid_k: (UNIVERSAL_RANK[peuples[solo_map[tid_k]]], tid_k),
        )
        solo_seats = set(solo_map.values())

        paired_seats: set[int] = set(vigil_locked_seats)
        if cfg.cheffe_chantier_entame:
            active_tile_objs = [sim.tiles[t_c] for t_c in cfg.active_tiles]
            cheffe_etat, cheffe_ready_ids = _humains_engagement_reve_ready_2places(
                cfg,
                active_tile_objs,
                list(subs.items()),
                sim.hands,
                sim.tambour_en_reserve,
            )
            if cheffe_etat == 2 and not any(
                t_c.status == STATUS_A_CONSTRUIRE and len(t_c.occupants) >= 1
                for t_c in active_tile_objs
            ):
                for s_t, t_act in subs.items():
                    if (
                        t_act
                        and t_act[0] == "TUILE"
                        and str(t_act[1]) in cheffe_ready_ids
                    ):
                        paired_seats.add(s_t)
                if solo_tids:
                    paired_seats.add(solo_map[solo_tids[0]])
        for tid_s in solo_tids:
            s_open = solo_map[tid_s]
            # Sans la convention d'appariement, personne n'est désigné pour rejoindre un ouvreur seul
            if s_open in paired_seats or not self.pairing_convention:
                continue
            td_s = CATALOG_30_TILES[tid_s]
            partner_cands: list[int] = []
            for s_c, act_c in subs.items():
                if s_c == s_open or s_c in paired_seats:
                    continue
                if s_c in solo_seats:
                    partner_cands.append(s_c)
                elif act_c and act_c[0] == "FORET":
                    r_c, rg_c = int(act_c[1]), int(act_c[2])
                    if not _has_visible_crit_at(s_c, r_c, rg_c):
                        partner_cands.append(s_c)
            if partner_cands:
                s_partner = min(
                    partner_cands,
                    key=lambda s: (
                        0 if peuples[s] in (td_s.gouverneur, td_s.voisin) else 1,
                        UNIVERSAL_RANK[peuples[s]],
                    ),
                )
                subs[s_partner] = ("TUILE", tid_s, False)
                paired_seats.add(s_open)
                paired_seats.add(s_partner)

        # Replier en forêt tout ouvreur solo 0/2 resté sans partenaire libre
        for tid_s in solo_tids:
            s_orphan = solo_map[tid_s]
            if s_orphan in paired_seats:
                continue
            ray_o = sim.rayons[s_orphan]
            if not ray_o.est_rase:
                subs[s_orphan] = ("FORET", s_orphan, ray_o.abatteuse.pos, False)

    def _rollout_world_with_action(
        self,
        world: GameState,
        observer_seat: int,
        action: Action,
        *,
        wave: int,
        base_subs: dict[int, Action] | None = None,
        oiseaux_idx: int | None = None,
        is_extra_w1: bool = False,
        is_confirm_pass: bool = False,
        w2_cache: dict[tuple[Any, ...], tuple[dict[int, Action], int | None]]
        | None = None,
    ) -> float:
        """Déroule la fin du tour dans un monde unique en isolant la vue de chaque partenaire."""
        sim = world.clone_fast()
        cfg = sim.config
        extra_sub: tuple[str, int, Action] | None = None
        lent_info: tuple[str, int] | None = None
        if wave == 1:
            for tid_l in cfg.active_tiles:
                ts_l = sim.tiles[tid_l]
                if ts_l.lent_mini_to_seat is not None and ts_l.lent_mini_in_hand:
                    lent_info = (tid_l, ts_l.lent_mini_to_seat)
                    break

        if base_subs is not None:
            subs = dict(base_subs)
            if is_extra_w1 and lent_info is not None and lent_info[1] == observer_seat:
                extra_sub = (lent_info[0], observer_seat, action)
            else:
                subs[observer_seat] = action
        else:
            subs = {} if (is_extra_w1 and lent_info is not None and lent_info[1] == observer_seat) else {observer_seat: action}
            if is_extra_w1 and lent_info is not None and lent_info[1] == observer_seat:
                extra_sub = (lent_info[0], observer_seat, action)
            for s in cfg.universal_seats:
                if s == observer_seat or sim.hands[s] < 1:
                    continue
                subs[s] = self._fast_partner_wave_action(sim, s, wave=wave)
            if wave == 2:
                so = cfg.seat_of(PEUPLE_OISEAUX)
                if so is not None:
                    sd_o = sim.seat_draws[so]
                    if (
                        sd_o.drawn_piece is not None
                        and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
                        and len(sd_o.dice) == 2
                    ):
                        oiseaux_idx = self._fast_partner_oiseaux_die(
                            sim,
                            so,
                            sd_o.drawn_piece,
                            (sd_o.dice[0], sd_o.dice[1]),
                            tent_subs=(
                                tuple(subs.items())
                                if (
                                    (not cfg.oiseaux_prechoix_vague2 or cfg.wave2_confirm_pass)
                                    and (cfg.oubli_case_entiere or cfg.tambour_appel)
                                )
                                else ()
                            ),
                        )

        if wave == 1 and extra_sub is None and lent_info is not None:
            tid_l, holder_l = lent_info
            e_act = self._fast_partner_wave_action(
                sim, holder_l, wave=1, is_extra_mini=True
            )
            prev_act = subs.get(holder_l)
            if prev_act is not None and e_act[0] == "FORET" and prev_act[0] == "FORET" and bool(e_act[3]) and bool(prev_act[3]):
                e_act = ("FORET", e_act[1], e_act[2], False)
            if prev_act is not None and e_act[0] == "TUILE" and prev_act[0] == "TUILE" and bool(e_act[2]) and bool(prev_act[2]):
                e_act = ("TUILE", e_act[1], False)
            extra_sub = (tid_l, holder_l, e_act)

        if wave == 2 and oiseaux_idx is not None:
            so = cfg.seat_of(PEUPLE_OISEAUX)
            if so is not None:
                sd_o = sim.seat_draws[so]
                if len(sd_o.dice) == 2:
                    sd_o.kept_die = sd_o.dice[oiseaux_idx]
                    sd_o.discarded_die = sd_o.dice[1 - oiseaux_idx]

        if wave == 2 and not is_confirm_pass and cfg.wave2_confirm_pass:
            self._simulate_w2_confirm_on_subs(
                sim, subs, protected_seat=observer_seat
            )

        resolve_wave_simultaneous(
            sim, subs, wave=wave, extra_mini_submission=extra_sub
        )

        if wave == 1:
            sim.wave = 2
            so = cfg.seat_of(PEUPLE_OISEAUX)
            need_o = False
            if so is not None:
                sd_o = sim.seat_draws[so]
                need_o = (
                    sd_o.drawn_piece is not None
                    and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
                    and len(sd_o.dice) == 2
                )
            active_w2 = [s for s in cfg.universal_seats if sim.hands[s] >= 1 and sim.wave2_available[s]]
            if active_w2 or need_o:
                w2_sig: tuple[Any, ...] | None = None
                cached_w2: tuple[dict[int, Action], int | None] | None = None
                if w2_cache is not None:
                    w2_sig = (
                        tuple(sim.hands),
                        sim.duel_en_reserve,
                        sim.tambour_en_reserve,
                        tuple(
                            tuple((tuple(p.defenseurs), p.duel) for p in r.parcelles)
                            for r in sim.rayons
                        ),
                        tuple(
                            (tuple(sim.tiles[tid].occupants), sim.tiles[tid].tambour)
                            for tid in cfg.active_tiles
                        ),
                    )
                    cached_w2 = w2_cache.get(w2_sig)
                if cached_w2 is not None:
                    w2_subs, o_idx_w2 = cached_w2
                    if need_o and so is not None and o_idx_w2 is not None:
                        sd_o = sim.seat_draws[so]
                        sd_o.kept_die = sd_o.dice[o_idx_w2]
                        sd_o.discarded_die = sd_o.dice[1 - o_idx_w2]
                else:
                    w2_subs = {
                        s: self._fast_partner_wave_action(sim, s, wave=2)
                        for s in active_w2
                    }
                    o_idx_w2 = None
                    if need_o and so is not None:
                        sd_o = sim.seat_draws[so]
                        assert sd_o.drawn_piece is not None
                        o_idx_w2 = self._fast_partner_oiseaux_die(
                            sim,
                            so,
                            sd_o.drawn_piece,
                            (sd_o.dice[0], sd_o.dice[1]),
                            tent_subs=(
                                tuple(w2_subs.items())
                                if (
                                    (not cfg.oiseaux_prechoix_vague2 or cfg.wave2_confirm_pass)
                                    and (cfg.oubli_case_entiere or cfg.tambour_appel)
                                )
                                else ()
                            ),
                        )
                        sd_o.kept_die = sd_o.dice[o_idx_w2]
                        sd_o.discarded_die = sd_o.dice[1 - o_idx_w2]
                    if w2_cache is not None and w2_sig is not None:
                        w2_cache[w2_sig] = (w2_subs, o_idx_w2)
                w2_run = dict(w2_subs)
                if cfg.wave2_confirm_pass:
                    self._simulate_w2_confirm_on_subs(
                        sim, w2_run, protected_seat=observer_seat
                    )
                resolve_wave_simultaneous(sim, w2_run, wave=2)

        sim.wave = 0
        _reveal_and_apply_toucan(sim)
        return self._fast_rollout_concertation_and_5a(sim)

    def choose_wave_action_from_worlds(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        worlds: Sequence[tuple[GameState, float]],
        *,
        wave: int,
    ) -> Action:
        """Choisit argmax_a E_w[V(w, a)] (moyenne AVANT argmax, anti-triche temporelle)."""
        if len(legal_actions) == 1:
            return legal_actions[0]
        cands = self._preselect_wave_candidates(obs, legal_actions, wave=wave)
        tot_alpha = sum(wt for _, wt in worlds) or 1.0
        observer_seat = obs.observer_seat
        is_extra_w1 = (
            wave == 1 and not obs.own_wave1_playable and obs.own_extra_wave1_pawn
        )
        is_confirm_pass = bool(wave == 2 and obs.tentative_wave2)
        confirm_assignments = (
            compute_wave2_confirm_assignments(
                obs,
                pairing_convention=self.pairing_convention,
                cap_vigil_to_quorum=True,
                clairiere_audace=self.sonde_clairiere_audace,
            )
            if is_confirm_pass
            else {}
        )
        locked_set = set(obs.wave2_locked_seats) if is_confirm_pass else set()

        # Précalcul unique par monde des décisions des partenaires (sans allouer PlayerObservation)
        world_prep: list[
            tuple[
                GameState,
                float,
                dict[int, Action],
                int | None,
                dict[tuple[Any, ...], tuple[dict[int, Action], int | None]],
            ]
        ] = []
        for w, alpha in worlds:
            cfg = w.config
            so = cfg.seat_of(PEUPLE_OISEAUX) if wave == 2 else None
            need_o = False
            if so is not None:
                sd_o = w.seat_draws[so]
                need_o = (
                    sd_o.drawn_piece is not None
                    and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
                    and len(sd_o.dice) == 2
                )
            if is_confirm_pass:
                base_subs = {}
                for s_t, act_t in obs.tentative_wave2:
                    if s_t == observer_seat or w.hands[s_t] < 1:
                        continue
                    if s_t in locked_set:
                        base_subs[s_t] = act_t
                    elif (tid_p := confirm_assignments.get(s_t)) is not None:
                        wt_p = (
                            bool(act_t[2])
                            if (act_t and act_t[0] == "TUILE" and str(act_t[1]) == tid_p)
                            else False
                        )
                        base_subs[s_t] = ("TUILE", tid_p, wt_p)
                    elif s_t in confirm_assignments and confirm_assignments[s_t] is None:
                        base_subs[s_t] = self._fast_partner_wave_action(
                            w, s_t, wave=2, forest_only=True
                        )
                    else:
                        base_subs[s_t] = act_t
            else:
                base_subs = {
                    s: self._fast_partner_wave_action(w, s, wave=wave)
                    for s in cfg.universal_seats
                    if s != observer_seat and w.hands[s] >= 1 and (wave == 1 or w.wave2_available[s])
                }
            o_idx: int | None = None
            if need_o and so is not None:
                sd_o = w.seat_draws[so]
                assert sd_o.drawn_piece is not None
                o_idx = self._fast_partner_oiseaux_die(
                    w,
                    so,
                    sd_o.drawn_piece,
                    (sd_o.dice[0], sd_o.dice[1]),
                    tent_subs=(
                        tuple(base_subs.items())
                        if (
                            (not cfg.oiseaux_prechoix_vague2 or cfg.wave2_confirm_pass)
                            and (cfg.oubli_case_entiere or cfg.tambour_appel)
                        )
                        else ()
                    ),
                )
            world_prep.append((w, alpha / tot_alpha, base_subs, o_idx, {}))

        best_act = cands[0]
        best_q = -1e18
        best_tk = _action_tie_key(obs, best_act)

        def _w1_gard_q_bonus(a_cand: Action) -> float:
            if not (self.sonde_gardiens_v1 and wave == 1 and a_cand[0] == "TUILE"):
                return 0.0
            tid_q = str(a_cand[1])
            to_q = obs.tile(tid_q)
            if (
                to_q.status == STATUS_ACTIF
                and not to_q.is_neutralized
                and CATALOG_30_TILES[tid_q].is_voluntary_gardien
            ):
                return 0.45
            return 0.0

        audace_q_val = 0.0
        if self.sonde_clairiere_audace and obs.config.clairiere and not obs.config.disable_triomphe and not obs.post_triomphe and obs.tour <= 6 and not all(obs.col_sombre):
            veillee_q = lire_la_veillee(obs.config, obs.tiles)
            w1_vigil_q = {
                occ_s
                for tv in obs.tiles
                if tv.status == STATUS_EN_REPOUSSE
                and not tv.repousse_epuisee
                and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                for occ_s in tv.occupants
            }
            if (
                not veillee_q.formee_avec(w1_vigil_q)
                and obs.observer_seat not in veillee_q.d_office
                and obs.observer_seat not in w1_vigil_q
            ):
                total_sanc_q = sum(
                    1
                    for tv in obs.tiles
                    if tv.status == STATUS_EN_REPOUSSE
                    and not tv.repousse_epuisee
                    and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                )
                free_sanc_q = sum(
                    1
                    for tv in obs.tiles
                    if tv.status == STATUS_EN_REPOUSSE
                    and not tv.repousse_epuisee
                    and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                    and tv.free_places >= 1
                )
                avail_other_q = {
                    s_i
                    for s_i, h_i in enumerate(obs.hands)
                    if s_i != obs.observer_seat
                    and h_i >= 1
                    and s_i not in w1_vigil_q
                    and s_i not in veillee_q.d_office
                }
                voix_manq_q = max(
                    0,
                    veillee_q.quorum
                    - len((w1_vigil_q | {obs.observer_seat}) | veillee_q.d_office),
                )
                max_dist_q = len(
                    veillee_q.hors_d_office(w1_vigil_q | {obs.observer_seat} | avail_other_q)
                )
                ray_t_q = tuple(_visible_threat_for_ray(obs, r) for r in obs.rayons)
                cur_p_q = sum(len(r.jetons_percee) for r in obs.rayons)
                uncov_q = sum(1 for sv, _rg, gp in ray_t_q if sv > 0.0 and gp > 0)
                percees_att_q = max(0, (cur_p_q + uncov_q) - 1) if (wave == 1 or bool(w1_vigil_q)) else (cur_p_q + uncov_q)
                marge_q = veillee_q.marge(min(total_sanc_q, max_dist_q))
                if (
                    marge_q > percees_att_q
                    and free_sanc_q >= 1 + voix_manq_q
                    and len(avail_other_q) >= voix_manq_q
                ):
                    audace_q_val = 2.0 if (wave == 2 and w1_vigil_q) else 1.4

        def _clairiere_audace_q_bonus(a_cand: Action) -> float:
            if audace_q_val <= 0.0 or a_cand[0] != "TUILE":
                return 0.0
            tid_q = str(a_cand[1])
            to_q = obs.tile(tid_q)
            if (
                to_q.status == STATUS_EN_REPOUSSE
                and not to_q.repousse_epuisee
                and not to_q.is_neutralized
                and CATALOG_30_TILES[tid_q].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            ):
                return audace_q_val
            return 0.0

        if len(world_prep) >= 4 and len(cands) > 3:
            first_k = max(1, len(world_prep) // 3)
            first_slice = world_prep[:first_k]
            rest_slice = world_prep[first_k:]
            partial_entries: list[tuple[float, tuple[Any, ...], Action]] = []
            for act in cands:
                pq = 0.0
                for w, norm_alpha, base_subs, o_idx, w2_c in first_slice:
                    pq += norm_alpha * self._rollout_world_with_action(
                        w,
                        observer_seat,
                        act,
                        wave=wave,
                        base_subs=base_subs,
                        oiseaux_idx=o_idx,
                        is_extra_w1=is_extra_w1,
                        is_confirm_pass=is_confirm_pass,
                        w2_cache=w2_c,
                    )
                partial_entries.append(
                    (
                        round(pq + _w1_gard_q_bonus(act) + _clairiere_audace_q_bonus(act), 9),
                        _action_tie_key(obs, act),
                        act,
                    )
                )
            partial_entries.sort(key=lambda x: (-x[0], x[1]))
            keep_k = (
                2
                if len(partial_entries) >= 3
                and partial_entries[0][0] >= partial_entries[2][0] + 1.5
                else min(len(cands), 3)
            )
            for pq, tk, act in partial_entries[:keep_k]:
                q_val = pq
                for w, norm_alpha, base_subs, o_idx, w2_c in rest_slice:
                    q_val += norm_alpha * self._rollout_world_with_action(
                        w,
                        observer_seat,
                        act,
                        wave=wave,
                        base_subs=base_subs,
                        oiseaux_idx=o_idx,
                        is_extra_w1=is_extra_w1,
                        is_confirm_pass=is_confirm_pass,
                        w2_cache=w2_c,
                    )
                q_r = round(q_val, 9)
                if q_r > best_q or (q_r == best_q and tk < best_tk):
                    best_q = q_r
                    best_act = act
                    best_tk = tk
            return best_act

        for act in cands:
            q_val = 0.0
            for w, norm_alpha, base_subs, o_idx, w2_c in world_prep:
                q_val += norm_alpha * self._rollout_world_with_action(
                    w,
                    observer_seat,
                    act,
                    wave=wave,
                    base_subs=base_subs,
                    oiseaux_idx=o_idx,
                    is_extra_w1=is_extra_w1,
                    is_confirm_pass=is_confirm_pass,
                    w2_cache=w2_c,
                )
            q_val += _w1_gard_q_bonus(act) + _clairiere_audace_q_bonus(act)
            q_r = round(q_val, 9)
            tk = _action_tie_key(obs, act)
            if q_r > best_q or (q_r == best_q and tk < best_tk):
                best_q = q_r
                best_act = act
                best_tk = tk
        return best_act

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        if self.partner_reasoning == 0:
            return True
        return self._partner.choose_wave2_lock(obs, chosen_action, legal_actions)

    def _rollout_candidat_turn(
        self,
        world: GameState,
        moi: int,
        *,
        target_kind: str,
        chosen_action: Any,
        die_idx: int | None = None,
        tentative_wave2: tuple[tuple[int, Any], ...] = (),
        locked_seats: tuple[int, ...] = (),
        legal_actions: tuple[Action, ...] = (),
    ) -> float:
        """Déroule le tour courant via `TurnCursor` avec politique rapide (Tenir léger)."""
        sim = world.clone_fast()
        sim.config = dataclass_replace(sim.config, hidden_neutralized_tiles=frozenset())
        if die_idx is not None:
            sd_o = sim.seat_draws[moi]
            if len(sd_o.dice) == 2:
                sd_o.kept_die = sd_o.dice[die_idx]
                sd_o.discarded_die = sd_o.dice[1 - die_idx]
        if tentative_wave2:
            connues = dict(tentative_wave2)
            locked_set = frozenset(locked_seats)
            w2_act = tuple(sorted(connues))
            refl = tuple(s for s in w2_act if s not in locked_set)
            sim.turn_cursor = TurnCursor(
                stage="CAND_STEP2_CONFIRM" if refl else "CAND_STEP2_FINISH",
                w2_active_seats=w2_act,
                w2_subs=tuple(sorted(connues.items())),
                w2_locked=tuple((s, s in locked_set) for s in w2_act),
                w2_legal=tuple(
                    (
                        s,
                        legal_actions
                        if (s == moi and legal_actions)
                        else list_legal_wave_actions(sim, s, wave=2),
                    )
                    for s in refl
                ),
                w2_final_subs=tuple(sorted(connues.items())),
                refl_seats=refl,
                refl_idx=0,
            )
        elif target_kind == "WAVE1":
            sim.turn_cursor = TurnCursor(stage="CAND_STEP2_INIT")
        else:
            sim.turn_cursor = TurnCursor(stage="CAND_STEP2_V2_INIT")
        injected = target_kind == "OISEAUX_DIE"
        for _ in range(96):
            if sim.result is not None:
                break
            req = advance_until_decision(sim, stop_after_turn=True)
            if req is None:
                break
            if (
                not injected
                and req.seat == moi
                and req.kind == target_kind
                and chosen_action in req.options
            ):
                ch: Any = chosen_action
                injected = True
            elif req.kind in ("WAVE1", "WAVE2", "WAVE2_CONFIRM"):
                obs_r = sim.make_observation(req.seat)
                ch = self._partner.choose_wave_action(obs_r, req.options, wave=req.wave)
            elif req.kind == "WAVE2_LOCK":
                if req.own_wave2_chosen is not None:
                    obs_r = sim.make_observation(req.seat)
                    ch = self._partner.choose_wave2_lock(
                        obs_r, req.own_wave2_chosen, req.options
                    )
                else:
                    ch = True
            elif req.kind == "OISEAUX_DIE":
                assert req.piece is not None
                obs_r = sim.make_observation(req.seat)
                ch = self._partner.choose_oiseaux_die(
                    obs_r, req.piece, (req.dice[0], req.dice[1])
                )
            else:
                ch = candidat_fast_default_choice(sim, req)
            apply_decision(sim, ch, actor_seat=req.seat, request_id=req.request_id)
        return self._eval(sim)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            clean_obs = _strip_hidden_ablation(obs)
            worlds = sample_belief_worlds(
                clean_obs,
                n_worlds=self.n_worlds,
                bot_seed=self.bot_seed,
                partner_reasoning=self.partner_reasoning,
            )
            tile_map = {t.tile_id: t for t in clean_obs.tiles}
            threats_by_ray = tuple(
                self._partner._visible_threat_candidat(clean_obs, r.seat)
                for r in clean_obs.rayons
            )
            ally_tent_f: dict[tuple[int, int], int] | None = None
            ally_tent_t: dict[str, list[tuple[int, bool]]] | None = None
            confirm_assign_c: dict[int, str | None] | None = None
            if wave == 2 and self.partner_reasoning >= 1 and clean_obs.tentative_wave2:
                confirm_assign_c = _candidat_confirm_assignments(
                    clean_obs,
                    bot_seed=self.bot_seed,
                    pairing_convention=self.pairing_convention,
                )
                ally_tent_f = {}
                ally_tent_t = {}
                for s_t, t_act in clean_obs.tentative_wave2:
                    if s_t == clean_obs.observer_seat or not t_act:
                        continue
                    if t_act[0] == "FORET":
                        kf = (int(t_act[1]), int(t_act[2]))
                        ally_tent_f[kf] = ally_tent_f.get(kf, 0) + (
                            2 if bool(t_act[3]) else 1
                        )
                    elif t_act[0] == "TUILE":
                        ally_tent_t.setdefault(str(t_act[1]), []).append(
                            (s_t, bool(t_act[2]))
                        )
            pose_b = 0.0 if self.tile_pose_bonus is None else self.tile_pose_bonus
            ranked = sorted(
                legal_actions,
                key=lambda act: (
                    -self._partner._score_wave_action_candidat(
                        clean_obs,
                        act,
                        wave=wave,
                        threats_by_ray=threats_by_ray,
                        ally_tent_forest=ally_tent_f,
                        ally_tent_tiles=ally_tent_t,
                        tile_map=tile_map,
                        pose_bonus=pose_b,
                        confirm_assignments=confirm_assign_c,
                    ),
                    _action_tie_key(clean_obs, act, bot_seed=self.bot_seed),
                ),
            )
            cands = ranked[: self.max_wave_cands]
            if len(cands) == 1:
                return cands[0]
            tot_alpha = sum(wt for _, wt in worlds) or 1.0
            is_confirm = wave == 2 and bool(clean_obs.tentative_wave2)
            t_kind = "WAVE2_CONFIRM" if is_confirm else ("WAVE1" if wave == 1 else "WAVE2")
            best_act = cands[0]
            best_q = -1e18
            best_tk = _action_tie_key(clean_obs, best_act, bot_seed=self.bot_seed)
            for act in cands:
                q = 0.0
                for w, alpha in worlds:
                    q += (alpha / tot_alpha) * self._rollout_candidat_turn(
                        w,
                        clean_obs.observer_seat,
                        target_kind=t_kind,
                        chosen_action=act,
                        tentative_wave2=clean_obs.tentative_wave2 if is_confirm else (),
                        locked_seats=clean_obs.wave2_locked_seats if is_confirm else (),
                        legal_actions=legal_actions,
                    )
                q_r = round(q, 9)
                tk = _action_tie_key(clean_obs, act, bot_seed=self.bot_seed)
                if q_r > best_q or (q_r == best_q and tk < best_tk):
                    best_q = q_r
                    best_act = act
                    best_tk = tk
            return best_act
        worlds = sample_belief_worlds(
            obs,
            n_worlds=self.n_worlds,
            bot_seed=self.bot_seed,
            partner_reasoning=self.partner_reasoning,
        )
        return self.choose_wave_action_from_worlds(
            obs, legal_actions, worlds, wave=wave
        )

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        if dice[0] == dice[1]:
            return 0
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            clean_obs = _strip_hidden_ablation(obs)
            worlds_c = sample_belief_worlds(
                clean_obs,
                n_worlds=min(4, self.n_worlds),
                bot_seed=self.bot_seed,
                partner_reasoning=self.partner_reasoning,
            )
            tot_a = sum(wt for _, wt in worlds_c) or 1.0
            sc_c = [0.0, 0.0]
            for idx in (0, 1):
                for w, alpha in worlds_c:
                    sc_c[idx] += (alpha / tot_a) * self._rollout_candidat_turn(
                        w,
                        clean_obs.observer_seat,
                        target_kind="OISEAUX_DIE",
                        chosen_action=idx,
                        die_idx=idx,
                        tentative_wave2=clean_obs.tentative_wave2,
                        locked_seats=clean_obs.wave2_locked_seats,
                    )
            if abs(sc_c[0] - sc_c[1]) <= 1e-9:
                return self._partner.choose_oiseaux_die(clean_obs, piece, dice)
            return 0 if sc_c[0] >= sc_c[1] else 1
        worlds = sample_belief_worlds(
            obs,
            n_worlds=min(4, self.n_worlds),
            bot_seed=self.bot_seed,
            partner_reasoning=self.partner_reasoning,
        )
        tot_alpha = sum(wt for _, wt in worlds) or 1.0
        confirm_assignments = (
            compute_wave2_confirm_assignments(
                obs,
                pairing_convention=self.pairing_convention,
                cap_vigil_to_quorum=True,
                clairiere_audace=self.sonde_clairiere_audace,
            )
            if (
                obs.tentative_wave2
                and obs.config.oiseaux_prechoix_vague2
                and obs.config.wave2_confirm_pass
            )
            else {}
        )
        locked_set = set(obs.wave2_locked_seats) if obs.tentative_wave2 else set()
        scores = [0.0, 0.0]
        for idx in (0, 1):
            for w, alpha in worlds:
                sim = w.clone_fast()
                sd_o = sim.seat_draws[obs.observer_seat]
                sd_o.kept_die = dice[idx]
                sd_o.discarded_die = dice[1 - idx]
                if obs.tentative_wave2:
                    t_subs: dict[int, Action] = {}
                    for s_t, act_t in obs.tentative_wave2:
                        if sim.hands[s_t] < 1:
                            continue
                        if (
                            s_t == obs.observer_seat
                            or not obs.config.oiseaux_prechoix_vague2
                            or s_t in locked_set
                        ):
                            t_subs[s_t] = act_t
                        elif (tid_p := confirm_assignments.get(s_t)) is not None:
                            wt_p = (
                                bool(act_t[2])
                                if (act_t and act_t[0] == "TUILE" and str(act_t[1]) == tid_p)
                                else False
                            )
                            t_subs[s_t] = ("TUILE", tid_p, wt_p)
                        elif s_t in confirm_assignments and confirm_assignments[s_t] is None:
                            t_subs[s_t] = self._fast_partner_wave_action(
                                sim, s_t, wave=2, forest_only=True
                            )
                        else:
                            t_subs[s_t] = act_t
                    if t_subs:
                        resolve_wave_simultaneous(sim, t_subs, wave=2)
                elif obs.wave == 2:
                    # Volet 4A : pré-choix simultané de Vague 2 sur état pré-Vague 2
                    orig_dice = sd_o.dice
                    sd_o.dice = (dice[idx],)
                    w2_subs = {
                        s: self._fast_partner_wave_action(sim, s, wave=2)
                        for s in sim.config.universal_seats
                        if sim.hands[s] >= 1 and sim.wave2_available[s]
                    }
                    sd_o.dice = orig_dice
                    if w2_subs:
                        if sim.config.wave2_confirm_pass:
                            self._simulate_w2_confirm_on_subs(sim, w2_subs)
                        resolve_wave_simultaneous(sim, w2_subs, wave=2)
                sim.wave = 0
                _reveal_and_apply_toucan(sim)
                scores[idx] += (alpha / tot_alpha) * self._fast_rollout_concertation_and_5a(sim)
        if (
            obs.config.oubli_case_entiere or obs.config.tambour_appel
        ) and abs(scores[0] - scores[1]) <= 1e-9:
            return self._partner.choose_oiseaux_die(obs, piece, dice)
        return 0 if scores[0] >= scores[1] else 1
