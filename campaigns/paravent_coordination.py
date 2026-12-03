"""Instrumentation pure du défi de coordination sous paravent (Règles v7.4 — 5 régimes appariés).

100 % Python 3.11 stdlib pure (compatible PyPy 3.11 et CPython 3.12), zéro dépendance tierce,
zéro accès direct à `_buf`, zéro modification des règles v7.4.

Compare à maîtrise tactique strictement constante (`B2` aguerri de référence v7.4) et sur tirages
aléatoires strictement appariés (`CRN` : même `assise`, même `exp_seed`, même `rep_id`, même sac
à l'entrée de l'Étape `2.1`) les 5 régimes expérimentaux :
  - `A`         : Aveugle complet sur tous les paravents (y compris le sien) avant `3.2`.
  - `C1_SILO`   : Chacun son paravent, zéro coordination (bulle fermée en `2.1`/`2.2`, `0` révision).
  - `C1_PUBLIC` : Chacun son paravent, déconfliction publique seule, étanchéité totale sur les paravents.
  - `C2`        : Mode réel muet bien coordonné (référence `B2` v7.4, bit-à-bit identique à `play_game_b2`).
  - `B`         : Paravents ouverts à toute la table dès l'ouverture du tour (plafond `B2_OPEN` audité).
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import engine.effects  # noqa: F401 — enregistre les 30 tuiles Mode 4 v7.0..v7.4
from bots.b2_economy import DEFAULT_B2_WEIGHTS, B2Weights
from bots.b2_rollouts import (
    arbitrate_step2_gardien_reve_crn,
    polish_open_step2_allocations,
)
from bots.belief_and_ticks import (
    DecisionCallback,
    any_tile_text_active,
    build_belief_summary,
    compute_private_urgency,
    is_r8_charge_at_rank_obs,
    make_blind_observation,
    order_seats_by_tick_and_urgency,
    resolve_step2_full_with_ticks,
    resolve_tactique_targets_obs,
    select_best_vigie_target,
    select_humain_chaman_2_1,
)
from bots.heuristic_engine import (
    BotB2,
    choose_b2,
    choose_b2_open,
    make_b2_scorer,
    score_target_b2,
)
from bots.human_eval import (
    HumanDecisionRecord,
    load_human_traces_jsonl,
    record_human_decision_from_state,
    write_human_traces_jsonl,
)
from campaigns.stats_tools import (
    cvar_exact_values,
    paired_diff_cluster_ci95,
    student_t_two_sided_p,
    t_critical_95,
)
from engine.core_engine import (
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_VIGIE_2,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REPTILE_POSE_CROC_3_2,
    DEC_SABOTAGE_CIBLE_3_2,
    advance_step2_to_2_2,
    apply_choice,
    apply_mammifere_duel_choice,
    apply_oiseau_vigie_choice,
    apply_step2_def1,
    apply_step2_def2,
    clear_step2_pending_wait,
    finish_step2_to_3_1,
    get_edited_game_over,
    list_legal_targets,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
    DEC_EFFET_TUILE,
    DecisionRequest,
    GameOver,
)
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CARD_ECAILLE,
    CARD_NONE,
    CARD_PATRON,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_NONE,
    CHAMAN_TAMBOUR,
    DUEL_DEFI,
    DUEL_NONE,
    DUEL_TERRITOIRE_TENU,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MAX_P,
    PIEGE_ACTIF,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_3_2_REVEAL,
    TRACK_LEN,
    VIGIE_KIND_RANK,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    PlayerObservation,
    ignores_blue_in_charge_mode,
    is_reve_code,
    is_tactique_charge,
    is_tactique_code,
    machine_card_code,
    unpack_machine_card,
)
from engine.telemetry import TelemetryTracker

__all__ = (
    "COORDINATION_CONTRAST_SPECS",
    "COORDINATION_REGIMES",
    "COORDINATION_REGIME_LABELS",
    "DENOM_GUARD_MIN_SURVIVAL",
    "REGIME_A",
    "REGIME_B",
    "REGIME_C1_PUBLIC",
    "REGIME_C1_SILO",
    "REGIME_C2",
    "TWIN_TRACE_REGIMES",
    "CoordinationBookmark",
    "CoordinationStudyConfig",
    "compact_coordination_for_executive_digest",
    "extract_twin_coordination_traces_jsonl",
    "parse_coordination_study_config",
    "play_regime_game",
    "render_paravent_coordination_markdown_sections",
    "run_coordination_unit_pass",
    "run_paired_coordination_bundle",
    "summarize_coordination_study_from_db_rows",
    "summarize_coordination_study_from_rows",
)

REGIME_A: str = "A"
REGIME_C1_SILO: str = "C1_SILO"
REGIME_C1_PUBLIC: str = "C1_PUBLIC"
REGIME_C2: str = "C2"
REGIME_B: str = "B"

COORDINATION_REGIMES: tuple[str, ...] = (
    REGIME_A,
    REGIME_C1_SILO,
    REGIME_C1_PUBLIC,
    REGIME_C2,
    REGIME_B,
)

TWIN_TRACE_REGIMES: tuple[str, ...] = (
    REGIME_A,
    REGIME_C1_PUBLIC,
    REGIME_C2,
    REGIME_B,
)

COORDINATION_REGIME_LABELS: dict[str, str] = {
    REGIME_A: "A — Aveugle complet sur les paravents (plancher d'information)",
    REGIME_C1_SILO: "C1-Silo — Chacun son paravent, zéro coordination (bulle fermée)",
    REGIME_C1_PUBLIC: "C1-Public — Chacun son paravent, déconfliction publique seule",
    REGIME_C2: "C2 — Mode réel muet bien coordonné (Référence v7.4)",
    REGIME_B: "B — Paravents ouverts à toute la table (plafond d'information du tour)",
}

COORDINATION_REGIME_SHORT: dict[str, str] = {
    REGIME_A: "A",
    REGIME_C1_SILO: "C1-Silo",
    REGIME_C1_PUBLIC: "C1-Public",
    REGIME_C2: "C2",
    REGIME_B: "B",
}

# Garde-fou explicite sur le dénominateur des taux de résolution silencieuse (0,50 pt de survie)
DENOM_GUARD_MIN_SURVIVAL: float = 0.005
_SRC_RATIO_BOOT: int = 9277

COORDINATION_CONTRAST_SPECS: tuple[tuple[str, str, str, str], ...] = (
    (
        "B_minus_A",
        REGIME_B,
        REGIME_A,
        "Poids total de l'information cachée sous paravent (B - A)",
    ),
    (
        "C1_PUBLIC_minus_A",
        REGIME_C1_PUBLIC,
        REGIME_A,
        "Part résolue par simple autosuffisance individuelle (C1-Public - A)",
    ),
    (
        "C1_PUBLIC_minus_C1_SILO",
        REGIME_C1_PUBLIC,
        REGIME_C1_SILO,
        "Gain lié uniquement à l'évitement des collisions publiques (C1-Public - C1-Silo)",
    ),
    (
        "C2_minus_C1_PUBLIC",
        REGIME_C2,
        REGIME_C1_PUBLIC,
        "Valeur pure de la coordination silencieuse autour des paravents (C2 - C1-Public)",
    ),
    (
        "C2_minus_C1_SILO",
        REGIME_C2,
        REGIME_C1_SILO,
        "Gain global de coordination autour de la table (C2 - C1-Silo)",
    ),
    (
        "B_minus_C2",
        REGIME_B,
        REGIME_C2,
        "Friction résiduelle incompressible liée au silence (B - C2)",
    ),
)


# ---------------------------------------------------------------------------
# Utilitaires d'inspection causale non mutante (zéro altération du flux RNG)
# ---------------------------------------------------------------------------


def _decode_def_target_any(state: GameState, seat: int, def_idx: int) -> tuple[Any, ...] | None:
    raw = state.get_player_def_loc_raw(seat, def_idx)
    if raw == 0:
        return None
    kind, a, b, _c = state.decode_def_loc(raw)
    if kind == "FORET":
        return ("FORET", int(a), int(b))
    if kind == "LISIERE":
        return ("LISIERE", int(a))
    if kind == "DEPOT":
        return ("DEPOT",)
    if kind in ("REVE_ACTIVATION", "REVE_ACTIVATION_CONSUMED"):
        return ("REVE_ACTIVATION", int(a))
    return (str(kind), int(a), int(b))


def _format_target_fr(tgt: tuple[Any, ...] | None, cfg: GameConfig) -> str:
    if tgt is None:
        return "—"
    k = str(tgt[0])
    if k == "FORET":
        r_i, p_i = int(tgt[1]), int(tgt[2])
        return f"Forêt({cfg.peuples[r_i]}:r{r_i + 1}.p{p_i})"
    if k == "LISIERE":
        sl_i = int(tgt[1])
        tid = cfg.lisiere_slots[sl_i] if sl_i < len(cfg.lisiere_slots) else f"L{sl_i}"
        return f"Lisière({tid}#{sl_i})"
    if k == "DEPOT":
        return "Dépôt"
    if k == "REVE_ACTIVATION":
        return f"Rêve(case {int(tgt[1])})"
    return repr(tgt)


def _describe_paravent_hand_fr(state: GameState, seat: int) -> str:
    cfg = state.cfg
    card, d1, d2, lec, _ = state.get_player_hand(seat)
    p_code = cfg.peuples[seat]
    if card == CARD_NONE:
        return f"J{seat + 1}({p_code}): vide"
    if card == CARD_SABOTAGE:
        return f"J{seat + 1}({p_code}): Sabotage ({d1},{d2})"
    if card == CARD_ECAILLE:
        return f"J{seat + 1}({p_code}): Écaille Sabotage ({d1},{d2})"
    if card == CARD_PATRON:
        return f"J{seat + 1}({p_code}): Le Patron ({d1},{d2})"
    if 1 <= card <= 2 * cfg.n_players:
        r_m, mt_m = unpack_machine_card(card)
        m_lbl = "Abatteuse" if mt_m == MACHINE_ABATTEUSE else "Bulldozer"
        pos_m, st_m, _ = state.get_machine_pos_status(r_m, mt_m)
        alt_s = " [Altérée]" if state.has_machine_alteration(r_m, mt_m) else ""
        if st_m != MACHINE_STATUS_NORMAL or pos_m <= 0:
            return f"J{seat + 1}({p_code}): {m_lbl}({cfg.peuples[r_m]}) inactive"
        return (
            f"J{seat + 1}({p_code}): {m_lbl}({cfg.peuples[r_m]}:r{r_m + 1}.p{pos_m}) "
            f"dés=({d1},{d2})->rang {lec}{alt_s}"
        )
    return f"J{seat + 1}({p_code}): carte={card}"


def _extract_turn_paravent_threats(
    state: GameState,
) -> list[dict[str, Any]]:
    """Extrait à l'entrée de `2.1` toutes les menaces réelles logées sous les paravents `0..N-1`."""
    cfg = state.cfg
    n = cfg.n_players
    obs_pub = make_blind_observation(state, 0)

    # Cartes encore présentes dans le sac (pour savoir ce que Le Patron Cas A extraira en 3.2)
    held_cards = {state.get_player_hand(s)[0] for s in range(n)}
    threats: list[dict[str, Any]] = []

    for s in range(n):
        card, d1, d2, lec, _ = state.get_player_hand(s)
        entries_s: list[tuple[int, int, int]] = []
        is_patron_cas_a = False
        if 1 <= card <= 2 * n:
            r_m, mt_m = unpack_machine_card(card)
            entries_s.append((r_m, mt_m, lec))
        elif cfg.patron_enabled and card == CARD_PATRON:
            is_patron_cas_a = True
            d_hi = max(d1 or 1, d2 or 1)
            d_lo = min(d1 or 1, d2 or 1)
            c_ab = machine_card_code(s, MACHINE_ABATTEUSE)
            c_bu = machine_card_code(s, MACHINE_BULLDOZER)
            ab_in_bag = (
                state.get_machine_pos_status(s, MACHINE_ABATTEUSE)[1] == MACHINE_STATUS_NORMAL
                and c_ab not in held_cards
            )
            bu_in_bag = (
                state.get_machine_pos_status(s, MACHINE_BULLDOZER)[1] == MACHINE_STATUS_NORMAL
                and c_bu not in held_cards
            )
            if ab_in_bag and bu_in_bag:
                entries_s.append((s, MACHINE_ABATTEUSE, d_hi))
                entries_s.append((s, MACHINE_BULLDOZER, d_lo))
            elif ab_in_bag:
                entries_s.append((s, MACHINE_ABATTEUSE, d_hi))
            elif bu_in_bag:
                entries_s.append((s, MACHINE_BULLDOZER, d_hi))

        for r_m, mt_m, rk in entries_s:
            if not (1 <= rk <= TRACK_LEN):
                continue
            pos_m, st_m, _ = state.get_machine_pos_status(r_m, mt_m)
            if st_m != MACHINE_STATUS_NORMAL or pos_m <= 0 or state.has_machine_alteration(r_m, mt_m):
                continue
            t_code, _ = obs_pub.tactique_code_bugs(rk - 1)
            on_reve = is_reve_code(t_code)
            eff_t = rk if on_reve else t_code
            if not is_tactique_code(eff_t):
                continue
            spec = cfg.tactique_spec(eff_t)
            is_chg = is_tactique_charge(eff_t, state.tour) or is_r8_charge_at_rank_obs(
                obs_pub, cfg, eff_t
            )
            eff_red = 0 if is_chg else state.get_machine_effective_rouges(r_m, mt_m)
            raw_red, bleus_raw = state.get_machine_tokens(r_m, mt_m)
            bleus = 0 if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode)) else bleus_raw
            targets_info: list[tuple[int, int, int, bool]] = []
            for tp in resolve_tactique_targets_obs(obs_pub, cfg, r_m, pos_m, eff_t):
                if state.is_route_forestiere(r_m, tp):
                    continue
                trapped = state.get_parcel_piege(r_m, tp) == PIEGE_ACTIF
                cur_d_i = state.get_parcel_defenseurs(r_m, tp) + state.get_parcel_insectes(r_m, tp)
                seuil_tp = max(1, cfg.seuil_base_parcel(tp) + eff_red - bleus + spec.mod_seuil)
                arbres_tp = state.get_parcel_arbres(r_m, tp)
                can_hurt = is_chg or arbres_tp >= 1 or mt_m == MACHINE_BULLDOZER
                if not trapped and can_hurt:
                    gap = max(0, seuil_tp - cur_d_i)
                    targets_info.append((tp, seuil_tp, gap, arbres_tp >= 1))
            threats.append(
                {
                    "owner_seat": s,
                    "ray": r_m,
                    "m_type": mt_m,
                    "pos": pos_m,
                    "rank": rk,
                    "on_reve": on_reve,
                    "avancee": spec.avancee,
                    "is_charge": is_chg,
                    "raw_rouges": raw_red,
                    "is_patron_cas_a": is_patron_cas_a,
                    "targets": targets_info,
                }
            )
    return threats


def _analyze_turn_asymmetric_interdependence(
    state: GameState,
    threats: list[dict[str, Any]],
) -> dict[str, int]:
    """Détecte si `>= 1` joueur découvre sous son paravent une menace qu'il ne peut pas gérer
    optimalement seul avec ses ressources du tour, tandis qu'au moins un partenaire a un levier."""
    cfg = state.cfg
    n = cfg.n_players
    any_partner_sabotage_in_hands = {
        s
        for s in range(n)
        if state.get_player_hand(s)[0] == CARD_SABOTAGE
    }
    seat_r = cfg.seat_of_peuple("R")
    croc_avail = cfg.accessories_enabled and seat_r is not None and state.get_croc_parcel() is None

    by_owner: dict[int, list[dict[str, Any]]] = {}
    for th in threats:
        by_owner.setdefault(int(th["owner_seat"]), []).append(th)

    strict_seats = 0
    extended_seats = 0
    c_cross_seuil2 = 0
    c_seuil3 = 0
    c_overload = 0
    c_spec_lever = 0

    for owner_s, owner_threats in by_owner.items():
        peuple_o = cfg.peuples[owner_s]
        # Capacité maximale de pions Défenseurs que `owner_s` peut poser SEUL sur un rayon `r` :
        # `2` sur `r == owner_s` (ou si `owner_s` est Humain Tambour), `1` sinon (seulement en 2.2) !
        req_defs_total = 0
        seat_strict = False
        seat_cross_s2 = False
        seat_s3 = False
        seat_over = False
        seat_lever = False

        # Ratissage public déjà présent sur le propre rayon de `owner_s` ?
        own_rat_gap = 0
        for mt_rat in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            p_r, st_r, _ = state.get_machine_pos_status(owner_s, mt_rat)
            if st_r == 2 and p_r > 0 and state.get_parcel_piege(owner_s, p_r) != PIEGE_ACTIF:
                s_rat = max(
                    1,
                    cfg.seuil_base_parcel(p_r)
                    + state.get_machine_effective_rouges(owner_s, mt_rat)
                    - state.get_machine_tokens(owner_s, mt_rat)[1],
                )
                cur_r = state.get_parcel_defenseurs(owner_s, p_r) + state.get_parcel_insectes(
                    owner_s, p_r
                )
                own_rat_gap += max(0, s_rat - cur_r)

        for th in owner_threats:
            targets = th["targets"]
            if not targets and th["avancee"] <= 0:
                continue
            r_m = int(th["ray"])
            on_reve = bool(th["on_reve"])
            if on_reve:
                # Sur un Rêve non saturé, 1 Défenseur suffit à étouffer sa propre machine
                req_defs_total += 1
                continue

            sum_gap = sum(g for (_tp, _s, g, _tr) in targets)
            max_gap = max((g for (_tp, _s, g, _tr) in targets), default=0)
            req_defs_total += sum_gap
            solo_reach_on_ray = 2 if (r_m == owner_s or peuple_o == "H") else 1

            # Levier partenaire existant (autre joueur pouvant poser en 2.1/2.2, Sabotage allié, Croc R)
            partner_has_lever = (n >= 2) and (
                sum_gap <= 2 * n
                or bool(any_partner_sabotage_in_hands - {owner_s})
                or (croc_avail and seat_r != owner_s)
            )
            if not partner_has_lever:
                continue

            if max_gap >= 3:
                seat_strict = True
                seat_s3 = True
            elif r_m != owner_s and peuple_o != "H" and max_gap >= 2:
                seat_strict = True
                seat_cross_s2 = True
            elif sum_gap > solo_reach_on_ray:
                seat_strict = True
                seat_over = True
            else:
                # Cas d'atténuation sous-optimale seul vs levier spécialisé partenaire :
                # ex. machine qui avance / possède un Rouge (Sabotage allié ou Croc allié disponible)
                # ou frappe croisée r_m != owner_s absorbable en 2.1 par le gardien local `r_m`.
                ally_sab = bool(any_partner_sabotage_in_hands - {owner_s}) and (
                    int(th["raw_rouges"]) >= 1 or int(th["avancee"]) > 0
                )
                ally_croc = croc_avail and seat_r != owner_s and sum_gap >= 2
                ally_ray_21 = r_m != owner_s and sum_gap >= 1 and int(th["avancee"]) > 0
                if ally_sab or ally_croc or ally_ray_21:
                    seat_lever = True

        if not seat_strict and (req_defs_total + own_rat_gap) > 2 and sum(
            len(t["targets"]) for t in owner_threats
        ) >= 1:
            seat_strict = True
            seat_over = True

        if seat_strict:
            strict_seats += 1
            extended_seats += 1
            if seat_cross_s2:
                c_cross_seuil2 += 1
            if seat_s3:
                c_seuil3 += 1
            if seat_over:
                c_overload += 1
        elif seat_lever:
            extended_seats += 1
            c_spec_lever += 1

    return {
        "player_turns_evaluated": n,
        "active_paravent_threats": sum(
            1 for th in threats if th["targets"] or int(th["avancee"]) > 0
        ),
        "strict_incapacity_seats": strict_seats,
        "strict_incapacity_turn": 1 if strict_seats >= 1 else 0,
        "extended_asymmetric_seats": extended_seats,
        "extended_asymmetric_turn": 1 if extended_seats >= 1 else 0,
        "cause_cross_ray_seuil2": c_cross_seuil2,
        "cause_seuil3_plus": c_seuil3,
        "cause_overload_multi": c_overload,
        "cause_specialized_partner_lever": c_spec_lever,
    }


# ---------------------------------------------------------------------------
# Exécution de l'Étape 2 en bulle fermée pour C1-Silo (zéro observation d'autrui)
# ---------------------------------------------------------------------------


def _resolve_step2_c1_silo(
    state: GameState,
    *,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    telemetry: Any | None = None,
    on_decision: DecisionCallback | None = None,
    on_after_def2_init: Callable[[GameState], None] | None = None,
) -> dict[str, int]:
    """En `C1-Silo`, chaque joueur choisit ses 2 Défenseurs dans une bulle fermée gelée à l'entrée
    de `2.1` (ne voit aucune pose des partenaires et n'émet aucun signal privé)."""
    cfg = state.cfg
    n = cfg.n_players
    clear_step2_pending_wait(state)
    silo_scorer = make_b2_scorer(
        weights=weights,
        infer_ally_signals=False,
        emit_private_signals=False,
        retreat_orphans=False,
    )

    entry_snapshot = state.clone()
    bubble_sims: list[GameState] = [entry_snapshot.clone() for _ in range(n)]
    planned_def1: list[tuple[Any, ...] | None] = [None] * n
    planned_chaman: list[int] = [CHAMAN_TAMBOUR] * n
    planned_duel_21: list[tuple[bool, int, int] | None] = [None] * n
    planned_vigie_21: list[Any] = ["PASSER"] * n
    planned_def2: list[tuple[Any, ...] | None] = [None] * n
    planned_duel_22: list[tuple[bool, int, int] | None] = [None] * n
    planned_vigie_22: list[Any] = ["PASSER"] * n

    def _pick_on_bubble(
        obs_b: PlayerObservation,
        bel_b: Any,
        legal_b: tuple[tuple[Any, ...], ...],
        *,
        is_first: bool,
        salt: int,
    ) -> tuple[Any, ...]:
        best_t = legal_b[0]
        best_sc = silo_scorer(obs_b, cfg, bel_b, best_t, is_first)
        best_tb = -1
        best_idx = 0
        for idx in range(1, len(legal_b)):
            cand = legal_b[idx]
            sc = silo_scorer(obs_b, cfg, bel_b, cand, is_first)
            if sc > best_sc + 1e-9:
                best_sc = sc
                best_tb = -1
                best_idx = idx
                best_t = cand
            elif abs(sc - best_sc) <= 1e-9:
                if best_tb < 0:
                    best_tb = rand_u64(
                        cfg.exp_seed,
                        cfg.rep_id,
                        SRC_BOT_TIEBREAK,
                        obs_b.tour,
                        obs_b.observer_seat,
                        (salt * 64 + best_idx) & 0xFFFFFFFF,
                    )
                tb = rand_u64(
                    cfg.exp_seed,
                    cfg.rep_id,
                    SRC_BOT_TIEBREAK,
                    obs_b.tour,
                    obs_b.observer_seat,
                    (salt * 64 + idx) & 0xFFFFFFFF,
                )
                if tb > best_tb:
                    best_tb = tb
                    best_idx = idx
                    best_t = cand
        return best_t

    # Planification individuelle complète (2.1 puis 2.2) de chaque siège dans sa bulle isolée
    for s in range(n):
        sim_s = bubble_sims[s]
        obs_1 = sim_s.get_observation(s)
        bel_1 = build_belief_summary(obs_1, cfg, infer_ally_signals=False)
        leg_1 = list_legal_targets(sim_s, s, is_first_defender=True)
        if leg_1:
            t1 = _pick_on_bubble(obs_1, bel_1, leg_1, is_first=True, salt=211)
            planned_def1[s] = t1
            if cfg.accessories_enabled and cfg.peuples[s] == "H":
                ch = select_humain_chaman_2_1(obs_1, cfg, t1)
                planned_chaman[s] = ch
                sim_s.set_humain_chaman_archetype(0, ch)
            apply_step2_def1(sim_s, s, t1, check_legal=False)
            if cfg.accessories_enabled and cfg.peuples[s] == "M" and t1[0] == "FORET":
                rm, pm = int(t1[1]), int(t1[2])
                idx_m = rm * MAX_P + (pm - 1)
                ch_d = obs_1.duel_state[0] != DUEL_TERRITOIRE_TENU and (
                    bel_1.parcel_strike_prob[idx_m] >= 0.15 or obs_1.duel_state[0] == DUEL_NONE
                )
                planned_duel_21[s] = (ch_d, rm, pm)
                apply_mammifere_duel_choice(sim_s, ch_d, rm, pm)
            elif cfg.accessories_enabled and cfg.peuples[s] == "O":
                vg1 = select_best_vigie_target(obs_1, cfg, bel_1, emit_private_signals=False)
                planned_vigie_21[s] = vg1
                apply_oiseau_vigie_choice(sim_s, vg1)
        else:
            apply_step2_def1(sim_s, s, ("PASSER_IMPASSE",), check_legal=False)

        sim_s.step = STEP_2_2_DEF2
        obs_2 = sim_s.get_observation(s)
        bel_2 = build_belief_summary(obs_2, cfg, infer_ally_signals=False)
        leg_2 = list_legal_targets(sim_s, s, is_first_defender=False)
        if leg_2:
            t2 = _pick_on_bubble(obs_2, bel_2, leg_2, is_first=False, salt=221)
            planned_def2[s] = t2
            if cfg.accessories_enabled and cfg.peuples[s] == "M" and t2[0] == "FORET":
                rm2, pm2 = int(t2[1]), int(t2[2])
                idx_m2 = rm2 * MAX_P + (pm2 - 1)
                ch_d2 = obs_2.duel_state[0] != DUEL_TERRITOIRE_TENU and (
                    bel_2.parcel_strike_prob[idx_m2] >= 0.15 or obs_2.duel_state[0] == DUEL_NONE
                )
                planned_duel_22[s] = (ch_d2, rm2, pm2)
            elif cfg.accessories_enabled and cfg.peuples[s] == "O" and not sim_s.get_vigie_signal()[3]:
                planned_vigie_22[s] = select_best_vigie_target(
                    obs_2, cfg, bel_2, emit_private_signals=False
                )

    # Ordre physique neutre (urgence aveugle publique uniquement) et repli légal si case 2/2 déjà saturée
    pub_items_21 = [
        (
            s,
            *compute_private_urgency(
                make_blind_observation(entry_snapshot, s),
                cfg,
                build_belief_summary(
                    make_blind_observation(entry_snapshot, s), cfg, infer_ally_signals=False
                ),
                is_first_defender=True,
            ),
        )
        for s in range(n)
    ]
    order_21 = order_seats_by_tick_and_urgency(pub_items_21, cfg, state.tour, 211)
    cap_collisions = 0

    if state.step == STEP_2_1_DEF1:
        for s in order_21:
            real_leg_1 = list_legal_targets(state, s, is_first_defender=True)
            if not real_leg_1:
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_1,
                            (("PASSER_IMPASSE",),),
                            {"tour": state.tour, "step": "2.1"},
                        ),
                        ("PASSER_IMPASSE",),
                    )
                apply_step2_def1(state, s, ("PASSER_IMPASSE",), check_legal=False, telemetry=telemetry)
                continue
            chosen_1 = planned_def1[s]
            if chosen_1 is None or chosen_1 not in real_leg_1:
                cap_collisions += 1
                obs_fb1 = entry_snapshot.get_observation(s)
                bel_fb1 = build_belief_summary(obs_fb1, cfg, infer_ally_signals=False)
                chosen_1 = _pick_on_bubble(obs_fb1, bel_fb1, real_leg_1, is_first=True, salt=211)
            if (
                cfg.accessories_enabled
                and cfg.peuples[s] == "H"
                and state.get_humain_chaman_archetype(0) == CHAMAN_NONE
            ):
                ch_1 = planned_chaman[s]
                state.set_humain_chaman_archetype(0, ch_1)
                if telemetry is not None:
                    telemetry.record_player_decision(state, s)
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_HUMAIN_CHAMAN_2_1,
                            (CHAMAN_TAMBOUR, CHAMAN_CHANT),
                            {"tour": state.tour, "step": "2.1"},
                        ),
                        ch_1,
                    )
            if on_decision is not None:
                on_decision(
                    state,
                    DecisionRequest(
                        s, DEC_POSE_DEFENSEUR_1, real_leg_1, {"tour": state.tour, "step": "2.1"}
                    ),
                    chosen_1,
                )
            apply_step2_def1(state, s, chosen_1, check_legal=False, telemetry=telemetry)
            if cfg.accessories_enabled and cfg.peuples[s] == "M" and chosen_1[0] == "FORET":
                rm, pm = int(chosen_1[1]), int(chosen_1[2])
                if not state.is_route_forestiere(rm, pm) and state.get_duel_state() != (DUEL_DEFI, rm, pm):
                    d21 = planned_duel_21[s]
                    ch_d = d21[0] if d21 is not None else False
                    if on_decision is not None:
                        on_decision(
                            state,
                            DecisionRequest(
                                s,
                                DEC_MAMMIFERE_DUEL_2,
                                ("POSER_DUEL_DEFI", "PASSER"),
                                {"tour": state.tour, "ray": rm, "p": pm},
                            ),
                            "POSER_DUEL_DEFI" if ch_d else "PASSER",
                        )
                    apply_mammifere_duel_choice(state, ch_d, rm, pm, telemetry=telemetry)
            elif cfg.accessories_enabled and cfg.peuples[s] == "O" and not state.get_vigie_signal()[3]:
                vg1 = planned_vigie_21[s]
                v_opts = tuple(
                    ["PASSER"]
                    + [(VIGIE_KIND_RAY, r_i) for r_i in range(n)]
                    + [(VIGIE_KIND_RANK, k_i) for k_i in range(TRACK_LEN)]
                )
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(s, DEC_OISEAU_VIGIE_2, v_opts, {"tour": state.tour}),
                        vg1,
                    )
                apply_oiseau_vigie_choice(state, vg1, telemetry=telemetry)
        advance_step2_to_2_2(state, telemetry=telemetry)

    if state.step == STEP_2_2_DEF2:
        pub_items_22 = [
            (
                s,
                *compute_private_urgency(
                    make_blind_observation(entry_snapshot, s),
                    cfg,
                    build_belief_summary(
                        make_blind_observation(entry_snapshot, s), cfg, infer_ally_signals=False
                    ),
                    is_first_defender=False,
                ),
            )
            for s in range(n)
        ]
        order_22 = order_seats_by_tick_and_urgency(pub_items_22, cfg, state.tour, 221)
        for s in order_22:
            real_leg_2 = list_legal_targets(state, s, is_first_defender=False)
            if not real_leg_2:
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(
                            s,
                            DEC_POSE_DEFENSEUR_2,
                            (("POSER_DEFINITIF", ("PASSER_IMPASSE",)),),
                            {"tour": state.tour, "step": "2.2", "phase": "init"},
                        ),
                        ("POSER_DEFINITIF", ("PASSER_IMPASSE",)),
                    )
                apply_step2_def2(
                    state, s, ("POSER_DEFINITIF", ("PASSER_IMPASSE",)), check_legal=False, telemetry=telemetry
                )
                continue
            chosen_2 = planned_def2[s]
            if chosen_2 is None or chosen_2 not in real_leg_2:
                cap_collisions += 1
                obs_fb2 = bubble_sims[s].get_observation(s)
                bel_fb2 = build_belief_summary(obs_fb2, cfg, infer_ally_signals=False)
                chosen_2 = _pick_on_bubble(obs_fb2, bel_fb2, real_leg_2, is_first=False, salt=221)
            if on_decision is not None:
                on_decision(
                    state,
                    DecisionRequest(
                        s,
                        DEC_POSE_DEFENSEUR_2,
                        tuple(("POSER_DEFINITIF", t) for t in real_leg_2),
                        {"tour": state.tour, "step": "2.2", "phase": "init"},
                    ),
                    ("POSER_DEFINITIF", chosen_2),
                )
            apply_step2_def2(
                state, s, ("POSER_DEFINITIF", chosen_2), check_legal=False, telemetry=telemetry
            )
            if cfg.accessories_enabled and cfg.peuples[s] == "M" and chosen_2[0] == "FORET":
                rm2, pm2 = int(chosen_2[1]), int(chosen_2[2])
                if not state.is_route_forestiere(rm2, pm2) and state.get_duel_state() != (DUEL_DEFI, rm2, pm2):
                    d22 = planned_duel_22[s]
                    ch_d2 = d22[0] if d22 is not None else False
                    if on_decision is not None:
                        on_decision(
                            state,
                            DecisionRequest(
                                s,
                                DEC_MAMMIFERE_DUEL_2,
                                ("POSER_DUEL_DEFI", "PASSER"),
                                {"tour": state.tour, "ray": rm2, "p": pm2},
                            ),
                            "POSER_DUEL_DEFI" if ch_d2 else "PASSER",
                        )
                    apply_mammifere_duel_choice(state, ch_d2, rm2, pm2, telemetry=telemetry)
            elif cfg.accessories_enabled and cfg.peuples[s] == "O" and not state.get_vigie_signal()[3]:
                vg2 = planned_vigie_22[s]
                v_opts2 = tuple(
                    ["PASSER"]
                    + [(VIGIE_KIND_RAY, r_i) for r_i in range(n)]
                    + [(VIGIE_KIND_RANK, k_i) for k_i in range(TRACK_LEN)]
                )
                if on_decision is not None:
                    on_decision(
                        state,
                        DecisionRequest(s, DEC_OISEAU_VIGIE_2, v_opts2, {"tour": state.tour}),
                        vg2,
                    )
                apply_oiseau_vigie_choice(state, vg2, telemetry=telemetry)
        if on_after_def2_init is not None:
            on_after_def2_init(state)
        finish_step2_to_3_1(state, telemetry=telemetry)

    return {"passes_executed": 0, "revision_moves": 0, "cap_collisions": cap_collisions}


# ---------------------------------------------------------------------------
# Exécuteur unifié d'une partie sous l'un des 5 régimes + capteurs causaux
# ---------------------------------------------------------------------------


def _make_regime_chooser(
    regime: str,
) -> Callable[[GameState, DecisionRequest], Any]:
    if regime == REGIME_C2:
        return choose_b2
    if regime == REGIME_B:
        return choose_b2_open
    if regime == REGIME_A:

        def _choose_a(st: GameState, dec: DecisionRequest) -> Any:
            if STEP_2_1_DEF1 <= st.step < STEP_3_2_REVEAL and not st.paravents_ouverts:
                obs_b = make_blind_observation(st, dec.decideur)
                return BotB2.choose(obs_b, dec, st.cfg)
            return choose_b2(st, dec)

        return _choose_a

    if regime in (REGIME_C1_PUBLIC, REGIME_C1_SILO):

        def _choose_c1(st: GameState, dec: DecisionRequest) -> Any:
            if STEP_2_1_DEF1 <= st.step < STEP_3_2_REVEAL and not st.paravents_ouverts:
                obs_c = st.get_observation(dec.decideur)
                return BotB2.choose(
                    obs_c,
                    dec,
                    st.cfg,
                    infer_ally_signals=False,
                    emit_private_signals=False,
                )
            return choose_b2(st, dec)

        return _choose_c1

    raise ValueError(f"Régime de coordination inconnu : {regime!r}")


def _simulate_single_turn_from_3_1(
    sim_state: GameState,
    chooser: Callable[[GameState, DecisionRequest], Any],
    *,
    max_steps: int = 800,
) -> tuple[int, int]:
    """Déroule uniquement la fin du tour courant (`3.1 -> 6.3`) sur un clone pour mesurer l'impact
    contrefactuel exact du réajustement `Réflexion -> Définitif` (arbres coupés & démontages Patron)."""
    start_tour = sim_state.tour
    trees_before = sim_state.total_arbres_plateau()
    trk_cf = TelemetryTracker()
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            break
        out = step_until_decision(sim_state, max_internal_steps=max_steps, telemetry=trk_cf)
        if isinstance(out, GameOver):
            break
        if sim_state.tour > start_tour and sim_state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2):
            break
        ch = chooser(sim_state, out)
        apply_choice(sim_state, ch, telemetry=trk_cf)
    # Note : si Ménage 6.1 a repoussé des arbres, `trk_cf.patron_dismantled_total` reste exact ;
    # pour isoler les arbres coupés à la révélation/attaque, on lit les arbres perdus via `trk_cf` ou
    # la variation avant repousse. Mesurons directement les arbres abattus durant le tour via le plateau
    # juste avant 6.1 si possible, ou via un hook simple. Encore plus propre : suivons le minimum d'arbres
    # atteint pendant le tour (avant toute repousse de l'étape 6) !
    return max(0, trees_before - sim_state.total_arbres_plateau()), int(trk_cf.patron_dismantled_total)


def _simulate_turn_cuts_and_dismantles_from_3_1(
    sim_state: GameState,
    chooser: Callable[[GameState, DecisionRequest], Any],
    *,
    max_steps: int = 800,
) -> tuple[int, int]:
    """Mesure exactement `(trees_cut_in_step5, patron_dismantled_in_step5_3)` sur le tour courant."""
    start_tour = sim_state.tour
    min_trees = sim_state.total_arbres_plateau()
    start_trees = min_trees
    trk_cf = TelemetryTracker()
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            break
        out = step_until_decision(sim_state, max_internal_steps=max_steps, telemetry=trk_cf)
        cur_t = sim_state.total_arbres_plateau()
        if sim_state.tour == start_tour and cur_t < min_trees:
            min_trees = cur_t
        if isinstance(out, GameOver):
            cur_t2 = sim_state.total_arbres_plateau()
            min_trees = min(min_trees, cur_t2)
            break
        if sim_state.tour > start_tour and sim_state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2):
            break
        ch = chooser(sim_state, out)
        apply_choice(sim_state, ch, telemetry=trk_cf)
        if sim_state.tour == start_tour:
            cur_t3 = sim_state.total_arbres_plateau()
            min_trees = min(min_trees, cur_t3)
    return max(0, start_trees - min_trees), int(trk_cf.patron_dismantled_total)


def play_regime_game(
    state: GameState,
    regime: str,
    *,
    k_max_passes: int | None = None,
    max_steps: int = 2000,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    gardien_reve_rollouts: int = 8,
    telemetry: TelemetryTracker | None = None,
    on_decision: DecisionCallback | None = None,
    collect_turn_Logs: bool = False,
    compute_revision_counterfactual: bool = True,
) -> tuple[GameOver, dict[str, Any]]:
    """Joue une partie complète sous `regime` (`A`, `C1_SILO`, `C1_PUBLIC`, `C2`, `B`) et retourne
    `(game_over, causal_metrics)`.

    Garantie stricte de non-régression : lorsque `regime == "C2"`, la séquence d'appels RNG et
    d'états de `state` est bit-à-bit identique à `play_game_b2(state)`.
    """
    if regime not in COORDINATION_REGIMES:
        raise ValueError(f"Régime inconnu : {regime!r}")

    cfg = state.cfg
    n = cfg.n_players
    trk = telemetry if telemetry is not None else TelemetryTracker()
    chooser = _make_regime_chooser(regime)

    if regime in (REGIME_C2, REGIME_B, REGIME_A):
        scorer: Any = score_target_b2 if weights is DEFAULT_B2_WEIGHTS else make_b2_scorer(weights)
    else:
        scorer = make_b2_scorer(
            weights=weights,
            infer_ally_signals=False,
            emit_private_signals=False,
            retreat_orphans=(regime == REGIME_C1_PUBLIC),
        )

    open_flag = regime == REGIME_B
    obs_prov = make_blind_observation if regime == REGIME_A else None
    urg_prov = make_blind_observation if regime in (REGIME_A, REGIME_C1_PUBLIC) else None
    infer_sig = regime in (REGIME_C2, REGIME_B, REGIME_A)
    emit_sig = regime in (REGIME_C2, REGIME_B, REGIME_A)

    def _post_rev_hook(st_now: GameState) -> int:
        mv = 0
        if gardien_reve_rollouts > 0 and any_tile_text_active(st_now.cfg):
            mv += arbitrate_step2_gardien_reve_crn(
                st_now,
                chooser=chooser,
                counterfactual_open_paravents=open_flag,
                obs_provider=obs_prov,
                infer_ally_signals=infer_sig,
                emit_private_signals=emit_sig,
                n_rollouts=gardien_reve_rollouts,
                telemetry=trk,
            )
        if open_flag:
            mv += polish_open_step2_allocations(
                st_now,
                chooser=chooser,
                n_rollouts=max(4, min(6, gardien_reve_rollouts or 6)),
                telemetry=trk,
            )
        return mv

    has_post_hook = open_flag or (
        regime in (REGIME_A, REGIME_C1_PUBLIC, REGIME_C2)
        and gardien_reve_rollouts > 0
        and any_tile_text_active(cfg)
    )
    post_hook = _post_rev_hook if has_post_hook else None

    # Accumulateurs causaux sur la partie
    turns_played = 0
    asym_player_turns = 0
    asym_active_threats = 0
    asym_strict_seats = 0
    asym_strict_turns = 0
    asym_ext_seats = 0
    asym_ext_turns = 0
    asym_c_cross_s2 = 0
    asym_c_s3 = 0
    asym_c_over = 0
    asym_c_lever = 0

    cross_threats_total = 0
    cross_threats_pre_reveal_helped = 0
    cross_threats_pre_reveal_pivotal = 0
    cross_threats_post_reveal_helped = 0
    cross_threats_any_helped = 0
    cross_turns_any = 0
    cross_by_kind_forest_parade = 0
    cross_by_kind_reve_stifle = 0
    cross_by_kind_sabotage = 0
    cross_by_kind_croc_duel_trap = 0
    cross_by_kind_tile_or_bug = 0

    refl_def2_seats_total = 0
    refl_def2_seats_readjusted = 0
    refl_turns_any_readjusted = 0
    cf_trees_cut_saved_sum = 0
    cf_patron_dismantled_saved_sum = 0
    realized_trees_cut_sum = 0

    turn_logs: list[dict[str, Any]] = []

    # État courant du tour observé
    cur_turn_num = 0
    cur_turn_threats: list[dict[str, Any]] = []
    cur_owner_by_machine: dict[tuple[int, int], int] = {}
    cur_post_reveal_helped_machines: set[tuple[int, int]] = set()
    cur_sab_helped_machines: set[tuple[int, int]] = set()
    cur_croc_helped_machines: set[tuple[int, int]] = set()
    cur_tile_helped_machines: set[tuple[int, int]] = set()
    cur_pre_reveal_helped: set[tuple[int, int]] = set()
    cur_pre_reveal_pivotal: set[tuple[int, int]] = set()
    cur_forest_helped: set[tuple[int, int]] = set()
    cur_reve_helped: set[tuple[int, int]] = set()
    cur_turn_start_trees = state.total_arbres_plateau()
    cur_turn_min_trees = cur_turn_start_trees
    cur_turn_start_dismantles = 0
    cur_turn_cf_cuts_frozen: int | None = None
    cur_turn_cf_dism_frozen: int | None = None
    cur_turn_hands_desc: list[str] = []
    cur_turn_def1_desc: list[str] = []
    cur_turn_refl_desc: list[str] = []
    cur_turn_def2_desc: list[str] = []

    def _finalize_turn_record() -> None:
        nonlocal cross_turns_any, cross_threats_post_reveal_helped, cross_threats_any_helped
        nonlocal cross_by_kind_sabotage, cross_by_kind_croc_duel_trap, cross_by_kind_tile_or_bug
        nonlocal cf_trees_cut_saved_sum, cf_patron_dismantled_saved_sum, realized_trees_cut_sum
        if cur_turn_num <= 0:
            return
        turn_cuts = max(0, cur_turn_start_trees - cur_turn_min_trees)
        turn_dism = max(0, int(trk.patron_dismantled_total) - cur_turn_start_dismantles)
        realized_trees_cut_sum += turn_cuts
        if cur_turn_cf_cuts_frozen is not None and cur_turn_cf_dism_frozen is not None:
            cf_trees_cut_saved_sum += cur_turn_cf_cuts_frozen - turn_cuts
            cf_patron_dismantled_saved_sum += cur_turn_cf_dism_frozen - turn_dism

        any_cross_this_turn = False
        for th in cur_turn_threats:
            if not th["targets"] and int(th["avancee"]) <= 0:
                continue
            key_m = (int(th["ray"]), int(th["m_type"]))
            pre_h = key_m in cur_pre_reveal_helped
            post_h = key_m in cur_post_reveal_helped_machines
            if post_h:
                cross_threats_post_reveal_helped += 1
            if key_m in cur_sab_helped_machines:
                cross_by_kind_sabotage += 1
            if key_m in cur_croc_helped_machines:
                cross_by_kind_croc_duel_trap += 1
            if key_m in cur_tile_helped_machines:
                cross_by_kind_tile_or_bug += 1
            if pre_h or post_h:
                cross_threats_any_helped += 1
                any_cross_this_turn = True
        if any_cross_this_turn:
            cross_turns_any += 1

        if collect_turn_Logs:
            turn_logs.append(
                {
                    "tour": cur_turn_num,
                    "paravents": list(cur_turn_hands_desc),
                    "def1": list(cur_turn_def1_desc),
                    "def2_reflexion": list(cur_turn_refl_desc),
                    "def2_definitif": list(cur_turn_def2_desc),
                    "trees_cut": turn_cuts,
                    "patron_dismantled": turn_dism,
                    "trees_remaining_end_step5": cur_turn_min_trees,
                }
            )

    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError(
                f"Garde-fou max_steps={max_steps} dépassé (regime={regime}, tour={state.tour}, step={state.step})"
            )
        out = step_until_decision(state, max_internal_steps=max(2000, max_steps), telemetry=trk)
        if cur_turn_num > 0 and state.tour == cur_turn_num:
            t_now = state.total_arbres_plateau()
            cur_turn_min_trees = min(cur_turn_min_trees, t_now)

        if isinstance(out, GameOver):
            if cur_turn_num > 0:
                t_end = state.total_arbres_plateau()
                cur_turn_min_trees = min(cur_turn_min_trees, t_end)
                _finalize_turn_record()
            break

        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            if cur_turn_num > 0 and cur_turn_num != state.tour:
                _finalize_turn_record()

            in_edited_game = not state.post_early_victory
            cur_turn_num = state.tour if in_edited_game else 0
            if in_edited_game:
                turns_played += 1
            cur_turn_start_trees = state.total_arbres_plateau()
            cur_turn_min_trees = cur_turn_start_trees
            cur_turn_start_dismantles = int(trk.patron_dismantled_total)
            cur_turn_cf_cuts_frozen = None
            cur_turn_cf_dism_frozen = None
            cur_post_reveal_helped_machines = set()
            cur_sab_helped_machines = set()
            cur_croc_helped_machines = set()
            cur_tile_helped_machines = set()
            cur_pre_reveal_helped = set()
            cur_pre_reveal_pivotal = set()
            cur_forest_helped = set()
            cur_reve_helped = set()

            cur_turn_threats = _extract_turn_paravent_threats(state) if in_edited_game else []
            cur_owner_by_machine = {
                (int(th["ray"]), int(th["m_type"])): int(th["owner_seat"])
                for th in cur_turn_threats
            }
            if in_edited_game:
                asym = _analyze_turn_asymmetric_interdependence(state, cur_turn_threats)
                asym_player_turns += asym["player_turns_evaluated"]
                asym_active_threats += asym["active_paravent_threats"]
                asym_strict_seats += asym["strict_incapacity_seats"]
                asym_strict_turns += asym["strict_incapacity_turn"]
                asym_ext_seats += asym["extended_asymmetric_seats"]
                asym_ext_turns += asym["extended_asymmetric_turn"]
                asym_c_cross_s2 += asym["cause_cross_ray_seuil2"]
                asym_c_s3 += asym["cause_seuil3_plus"]
                asym_c_over += asym["cause_overload_multi"]
                asym_c_lever += asym["cause_specialized_partner_lever"]

            if collect_turn_Logs and in_edited_game:
                cur_turn_hands_desc = [_describe_paravent_hand_fr(state, s_i) for s_i in range(n)]

            refl_snapshot_holder: list[GameState | None] = [None]
            refl_targets_holder: list[tuple[tuple[Any, ...] | None, ...]] = [()]

            def _capture_after_def2_init(
                st_refl: GameState,
                _in_ed: bool = in_edited_game,
                _t_holder: list[tuple[tuple[Any, ...] | None, ...]] = refl_targets_holder,
                _s_holder: list[GameState | None] = refl_snapshot_holder,
            ) -> None:
                if not _in_ed:
                    return
                _t_holder[0] = tuple(
                    _decode_def_target_any(st_refl, s_i, 1) for s_i in range(n)
                )
                if compute_revision_counterfactual:
                    _s_holder[0] = st_refl.clone()

            if regime == REGIME_C1_SILO:
                _resolve_step2_c1_silo(
                    state,
                    weights=weights,
                    telemetry=trk,
                    on_decision=on_decision,
                    on_after_def2_init=_capture_after_def2_init,
                )
            else:
                resolve_step2_full_with_ticks(
                    state,
                    scorer,
                    k_max_passes=k_max_passes,
                    epsilon_base=24.0,
                    epsilon_step=12.0,
                    counterfactual_open_paravents=open_flag,
                    obs_provider=obs_prov,
                    urgency_obs_provider=urg_prov,
                    infer_ally_signals=infer_sig,
                    emit_private_signals=emit_sig,
                    on_after_def2_init=_capture_after_def2_init,
                    post_revision_hook=post_hook,
                    telemetry=trk,
                    on_decision=on_decision,
                )

            if not in_edited_game:
                continue

            # Analyse immédiate fin d'Étape 2 (avant résolution 3.1) :
            # 1. Réajustement Réflexion -> Définitif
            init_t2 = refl_targets_holder[0]
            final_t2 = tuple(_decode_def_target_any(state, s_i, 1) for s_i in range(n))
            final_t1 = tuple(_decode_def_target_any(state, s_i, 0) for s_i in range(n))
            if collect_turn_Logs:
                cur_turn_def1_desc = [
                    f"J{s_i + 1}({cfg.peuples[s_i]}): {_format_target_fr(final_t1[s_i], cfg)}"
                    for s_i in range(n)
                ]
                cur_turn_refl_desc = [
                    f"J{s_i + 1}({cfg.peuples[s_i]}): {_format_target_fr(init_t2[s_i], cfg)}"
                    for s_i in range(n)
                ]
                cur_turn_def2_desc = [
                    f"J{s_i + 1}({cfg.peuples[s_i]}): {_format_target_fr(final_t2[s_i], cfg)}"
                    for s_i in range(n)
                ]

            if init_t2:
                refl_def2_seats_total += n
                changed_cnt = sum(1 for s_i in range(n) if init_t2[s_i] != final_t2[s_i])
                refl_def2_seats_readjusted += changed_cnt
                if changed_cnt >= 1:
                    refl_turns_any_readjusted += 1
                    if compute_revision_counterfactual and refl_snapshot_holder[0] is not None:
                        cf_st = refl_snapshot_holder[0].clone()
                        finish_step2_to_3_1(cf_st)
                        cur_turn_cf_cuts_frozen, cur_turn_cf_dism_frozen = (
                            _simulate_turn_cuts_and_dismantles_from_3_1(cf_st, chooser)
                        )

            # 2. Entraide croisée pré-révélation (poses Défenseurs en Forêt / Rêve / Duel / Piège d'autrui)
            duel_st, duel_r, duel_p = state.get_duel_state()
            seat_m = cfg.seat_of_peuple("M")
            for th in cur_turn_threats:
                if not th["targets"] and int(th["avancee"]) <= 0:
                    continue
                cross_threats_total += 1
                owner_s = int(th["owner_seat"])
                r_m = int(th["ray"])
                mt_m = int(th["m_type"])
                rk_m = int(th["rank"])
                key_m = (r_m, mt_m)

                # Étouffement sur Rêve par un autre joueur `j != owner_s`
                if bool(th["on_reve"]):
                    ally_reve_defs = 0
                    own_reve_defs = 0
                    for s_j in range(n):
                        for d_j in (final_t1[s_j], final_t2[s_j]):
                            if d_j == ("REVE_ACTIVATION", rk_m):
                                if s_j == owner_s:
                                    own_reve_defs += 1
                                else:
                                    ally_reve_defs += 1
                    if ally_reve_defs >= 1:
                        cur_pre_reveal_helped.add(key_m)
                        cur_reve_helped.add(key_m)
                        cross_by_kind_reve_stifle += 1
                        if own_reve_defs == 0:
                            cur_pre_reveal_pivotal.add(key_m)

                # Parade / soutien en Forêt par un autre joueur `j != owner_s`
                for tp, seuil_tp, _gap_init, _has_t in th["targets"]:
                    ally_f_defs = 0
                    own_f_defs = 0
                    for s_j in range(n):
                        for d_j in (final_t1[s_j], final_t2[s_j]):
                            if d_j == ("FORET", r_m, tp):
                                if s_j == owner_s:
                                    own_f_defs += 1
                                else:
                                    ally_f_defs += 1
                    ins_tp = state.get_parcel_insectes(r_m, tp)
                    if ally_f_defs >= 1:
                        cur_pre_reveal_helped.add(key_m)
                        if key_m not in cur_forest_helped:
                            cur_forest_helped.add(key_m)
                            cross_by_kind_forest_parade += 1
                        if (own_f_defs + ins_tp) < seuil_tp <= (own_f_defs + ally_f_defs + ins_tp):
                            cur_pre_reveal_pivotal.add(key_m)
                    if (
                        duel_st in (DUEL_DEFI, DUEL_TERRITOIRE_TENU)
                        and duel_r == r_m
                        and duel_p == tp
                        and seat_m is not None
                        and seat_m != owner_s
                    ):
                        cur_post_reveal_helped_machines.add(key_m)
                        cur_croc_helped_machines.add(key_m)

            cross_threats_pre_reveal_helped += len(cur_pre_reveal_helped)
            cross_threats_pre_reveal_pivotal += len(cur_pre_reveal_pivotal)
            continue

        choice = chooser(state, out)
        # Traçage des interventions croisées post-ouverture (Sabotage 3.2, Croc R 3.2, effets de tuiles)
        if cur_turn_num == state.tour and state.step >= STEP_3_1_CONSTRUCT and not state.post_early_victory:
            actor = out.decideur
            dtype = out.decision_type
            if dtype == DEC_SABOTAGE_CIBLE_3_2 and isinstance(choice, tuple) and len(choice) >= 2:
                tgt_m = (int(choice[0]), int(choice[1]))
                owner_m = cur_owner_by_machine.get(tgt_m)
                if owner_m is not None and actor != owner_m:
                    cur_post_reveal_helped_machines.add(tgt_m)
                    cur_sab_helped_machines.add(tgt_m)
            elif dtype == DEC_REPTILE_POSE_CROC_3_2 and isinstance(choice, tuple) and len(choice) >= 2:
                cr_r, cr_p = int(choice[0]), int(choice[1])
                for th in cur_turn_threats:
                    if (
                        int(th["ray"]) == cr_r
                        and int(th["owner_seat"]) != actor
                        and any(tp == cr_p for (tp, _s, _g, _tr) in th["targets"])
                    ):
                        key_cr = (cr_r, int(th["m_type"]))
                        cur_post_reveal_helped_machines.add(key_cr)
                        cur_croc_helped_machines.add(key_cr)
            elif (
                dtype == DEC_EFFET_TUILE
                and isinstance(choice, tuple)
                and len(choice) == 2
                and isinstance(choice[0], int)
                and isinstance(choice[1], int)
                and 0 <= choice[0] < n
                and choice[1] in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            ):
                tgt_tm = (int(choice[0]), int(choice[1]))
                owner_tm = cur_owner_by_machine.get(tgt_tm)
                if owner_tm is not None and actor != owner_tm:
                    cur_post_reveal_helped_machines.add(tgt_tm)
                    cur_tile_helped_machines.add(tgt_tm)

        if on_decision is not None:
            on_decision(state, out, choice)
        was_pre_ev = not state.post_early_victory
        apply_choice(state, choice, telemetry=trk)
        if cur_turn_num > 0 and state.tour == cur_turn_num:
            t_after = state.total_arbres_plateau()
            cur_turn_min_trees = min(cur_turn_min_trees, t_after)
        if was_pre_ev and state.post_early_victory and cur_turn_num > 0:
            _finalize_turn_record()
            cur_turn_num = 0

    edited_res = get_edited_game_over(state, out)
    metrics: dict[str, Any] = {
        "regime": regime,
        "tour8_score_arbres": int(out.score_arbres),
        "tour8_ratio_arbres": float(out.ratio_arbres),
        "early_victory_achieved": edited_res.cause_fin in (CAUSE_REVE_RANG_1, CAUSE_REVEIL_GARDIENS),
        "turns_played": turns_played,
        "asym_player_turns": asym_player_turns,
        "asym_active_threats": asym_active_threats,
        "asym_strict_seats": asym_strict_seats,
        "asym_strict_turns": asym_strict_turns,
        "asym_ext_seats": asym_ext_seats,
        "asym_ext_turns": asym_ext_turns,
        "asym_c_cross_s2": asym_c_cross_s2,
        "asym_c_s3": asym_c_s3,
        "asym_c_over": asym_c_over,
        "asym_c_lever": asym_c_lever,
        "cross_threats_total": cross_threats_total,
        "cross_threats_pre_reveal_helped": cross_threats_pre_reveal_helped,
        "cross_threats_pre_reveal_pivotal": cross_threats_pre_reveal_pivotal,
        "cross_threats_post_reveal_helped": cross_threats_post_reveal_helped,
        "cross_threats_any_helped": cross_threats_any_helped,
        "cross_turns_any": cross_turns_any,
        "cross_kind_forest_parade": cross_by_kind_forest_parade,
        "cross_kind_reve_stifle": cross_by_kind_reve_stifle,
        "cross_kind_sabotage": cross_by_kind_sabotage,
        "cross_kind_croc_duel_trap": cross_by_kind_croc_duel_trap,
        "cross_kind_tile_or_bug": cross_by_kind_tile_or_bug,
        "refl_def2_seats_total": refl_def2_seats_total,
        "refl_def2_seats_readjusted": refl_def2_seats_readjusted,
        "refl_turns_any_readjusted": refl_turns_any_readjusted,
        "cf_trees_cut_saved_sum": cf_trees_cut_saved_sum,
        "cf_patron_dismantled_saved_sum": cf_patron_dismantled_saved_sum,
        "realized_trees_cut_sum": realized_trees_cut_sum,
        "patron_dismantled_total": int(
            getattr(trk, "patron_dismantled_edited_total", None) or trk.patron_dismantled_total
        ),
    }
    if collect_turn_Logs:
        metrics["turn_logs"] = turn_logs
    return edited_res, metrics


def run_paired_coordination_bundle(
    base_cfg: GameConfig,
    *,
    regimes: Sequence[str] = COORDINATION_REGIMES,
    gardien_reve_rollouts: int = 8,
    compute_revision_counterfactual: bool = True,
) -> dict[str, tuple[GameOver, dict[str, Any]]]:
    """Exécute un quintuplé strictement apparié (`A`, `C1_SILO`, `C1_PUBLIC`, `C2`, `B`) sur `base_cfg`."""
    out: dict[str, tuple[GameOver, dict[str, Any]]] = {}
    for reg in regimes:
        st = GameState(base_cfg)
        out[reg] = play_regime_game(
            st,
            reg,
            gardien_reve_rollouts=gardien_reve_rollouts,
            compute_revision_counterfactual=compute_revision_counterfactual,
        )
    return out


# ---------------------------------------------------------------------------
# Inférence statistique : séparation stricte inter-cercles (CR1) vs intra-cercle
# ---------------------------------------------------------------------------


def _intra_circle_paired_ci95(
    diffs_by_circle: Mapping[Any, Sequence[float]],
) -> dict[str, Any]:
    """Calcule l'IC 95 % intra-cercle sur les tirages appariés (variance groupée intra-cercle
    `df = N_pairs - K_circles`, exacte même lorsqu'une strate ne compte qu'un seul cercle `K = 1`)."""
    n_circles = 0
    n_pairs = 0
    total_sum = 0.0
    within_ss = 0.0

    for seq in diffs_by_circle.values():
        vals = [float(v) for v in seq]
        m_c = len(vals)
        if m_c == 0:
            continue
        n_circles += 1
        n_pairs += m_c
        s_c = sum(vals)
        total_sum += s_c
        mean_c = s_c / float(m_c)
        for v in vals:
            d = v - mean_c
            within_ss += d * d

    if n_pairs == 0:
        return {
            "n_circles": 0,
            "n_pairs": 0,
            "df_within": 0,
            "mean": None,
            "se_intra": None,
            "ci95_low": None,
            "ci95_high": None,
            "p_value": None,
            "estimable": False,
            "status": "empty",
        }

    mean_val = total_sum / float(n_pairs)
    df_w = n_pairs - n_circles
    if df_w <= 0:
        return {
            "n_circles": n_circles,
            "n_pairs": n_pairs,
            "df_within": 0,
            "mean": round(mean_val, 5),
            "se_intra": None,
            "ci95_low": None,
            "ci95_high": None,
            "p_value": None,
            "estimable": False,
            "status": "single_rep_per_circle",
        }

    s2_within = within_ss / float(df_w)
    se_intra = math.sqrt(max(0.0, s2_within / float(n_pairs)))
    crit = t_critical_95(df_w)
    half = crit * se_intra
    if se_intra > 1e-12:
        t_st = mean_val / se_intra
        p_val = student_t_two_sided_p(t_st, df_w)
    else:
        p_val = 1.0 if abs(mean_val) <= 1e-12 else 0.0
    return {
        "n_circles": n_circles,
        "n_pairs": n_pairs,
        "df_within": df_w,
        "mean": round(mean_val, 5),
        "se_intra": round(se_intra, 5),
        "ci95_low": round(mean_val - half, 5),
        "ci95_high": round(mean_val + half, 5),
        "p_value": round(p_val, 6),
        "estimable": True,
        "status": "estimable",
    }


def _dual_scope_estimate(
    vals_by_circle: Mapping[Any, Sequence[float]],
) -> dict[str, Any]:
    """Retourne un estimateur complet séparant explicitement l'incertitude inter-cercles (`CR1`)
    et l'incertitude intra-cercle (tirages appariés), sans confusion de variance sur `1` cercle."""
    inter = paired_diff_cluster_ci95(vals_by_circle)
    intra = _intra_circle_paired_ci95(vals_by_circle)
    n_circles = int(inter["n_tables"] or 0)
    n_pairs = int(inter["n_pairs"] or 0)
    mean_v = inter["mean_delta"]

    if n_circles >= 2 and inter["estimable"]:
        primary_scope = "INTER_CIRCLE_CR1"
        ci_lo = inter["ci95_low"]
        ci_hi = inter["ci95_high"]
        se_p = inter["se_clustered"]
        p_p = inter["p_value"]
    elif n_circles == 1 and intra["estimable"]:
        primary_scope = "INTRA_CIRCLE_PAIRED_SEEDS_SINGLE_CIRCLE"
        ci_lo = intra["ci95_low"]
        ci_hi = intra["ci95_high"]
        se_p = intra["se_intra"]
        p_p = intra["p_value"]
    else:
        primary_scope = "POINT_ONLY_INSUFFICIENT_DF"
        ci_lo = None
        ci_hi = None
        se_p = None
        p_p = None

    return {
        "n_circles": n_circles,
        "n_paired_games": n_pairs,
        "mean": mean_v,
        "primary_uncertainty_scope": primary_scope,
        "ci95_low": ci_lo,
        "ci95_high": ci_hi,
        "se": se_p,
        "p_value": p_p,
        "inter_circle": {
            "estimable": bool(inter["estimable"]),
            "status": inter["status"],
            "df": max(0, n_circles - 1),
            "se": inter["se_clustered"],
            "ci95_low": inter["ci95_low"],
            "ci95_high": inter["ci95_high"],
            "p_value": inter["p_value"],
        },
        "intra_circle_paired_seeds": {
            "estimable": bool(intra["estimable"]),
            "status": intra["status"],
            "df": intra["df_within"],
            "se": intra["se_intra"],
            "ci95_low": intra["ci95_low"],
            "ci95_high": intra["ci95_high"],
            "p_value": intra["p_value"],
        },
    }


def _silent_resolution_ratio_with_guard(
    num_by_circle: Mapping[Any, Sequence[float]],
    den_by_circle: Mapping[Any, Sequence[float]],
    *,
    label: str,
    min_denom: float = DENOM_GUARD_MIN_SURVIVAL,
    n_boot: int = 400,
    seed_salt: int = 1,
) -> dict[str, Any]:
    """Calcule un taux de résolution silencieuse `E[num] / E[den]` avec garde-fou explicite lorsque
    le dénominateur est proche de zéro (`|E[den]| < min_denom`) et IC 95 % bootstrap par grappe/graine."""
    num_est = _dual_scope_estimate(num_by_circle)
    den_est = _dual_scope_estimate(den_by_circle)
    num_m = num_est["mean"]
    den_m = den_est["mean"]
    if num_m is None or den_m is None:
        return {
            "label": label,
            "value": None,
            "value_pct": None,
            "ci95_low": None,
            "ci95_high": None,
            "guard_triggered": True,
            "guard_threshold": min_denom,
            "status": "EMPTY_STRATUM",
            "numerator_mean": num_m,
            "denominator_mean": den_m,
            "uncertainty_scope": "NONE",
        }

    if abs(float(den_m)) < min_denom:
        return {
            "label": label,
            "value": None,
            "value_pct": None,
            "ci95_low": None,
            "ci95_high": None,
            "guard_triggered": True,
            "guard_threshold": min_denom,
            "status": (
                "INDETERMINATE_NEAR_ZERO_DENOMINATOR"
                if den_m >= -min_denom
                else "NEGATIVE_DENOMINATOR_ANOMALY"
            ),
            "numerator_mean": round(float(num_m), 5),
            "denominator_mean": round(float(den_m), 5),
            "denominator_ci95_low": den_est["ci95_low"],
            "denominator_ci95_high": den_est["ci95_high"],
            "uncertainty_scope": den_est["primary_uncertainty_scope"],
        }

    if float(den_m) < 0.0:
        return {
            "label": label,
            "value": None,
            "value_pct": None,
            "ci95_low": None,
            "ci95_high": None,
            "guard_triggered": True,
            "guard_threshold": min_denom,
            "status": "NEGATIVE_DENOMINATOR_CEILING_INVERSION",
            "numerator_mean": round(float(num_m), 5),
            "denominator_mean": round(float(den_m), 5),
            "denominator_ci95_low": den_est["ci95_low"],
            "denominator_ci95_high": den_est["ci95_high"],
            "uncertainty_scope": den_est["primary_uncertainty_scope"],
        }

    point_ratio = float(num_m) / float(den_m)
    keys = sorted(num_by_circle.keys(), key=str)
    n_c = len(keys)
    boot_ratios: list[float] = []
    near_zero_boots = 0

    if n_c >= 2:
        scope = "INTER_CIRCLE_CLUSTER_BOOTSTRAP"
        cluster_totals = [
            (sum(float(x) for x in num_by_circle[k]), sum(float(y) for y in den_by_circle[k]))
            for k in keys
        ]
        for b_i in range(n_boot):
            s_num = 0.0
            s_den = 0.0
            for j in range(n_c):
                idx = int(
                    rand_u64(20260704, seed_salt, _SRC_RATIO_BOOT, b_i, j, 0) % n_c
                )
                s_num += cluster_totals[idx][0]
                s_den += cluster_totals[idx][1]
            m_den_b = s_den / max(1, den_est["n_paired_games"])
            if m_den_b < min_denom * 0.5:
                near_zero_boots += 1
                continue
            boot_ratios.append(s_num / s_den)
    else:
        scope = "INTRA_CIRCLE_PAIRED_SEED_BOOTSTRAP"
        only_k = keys[0]
        pairs = list(
            zip(
                [float(x) for x in num_by_circle[only_k]],
                [float(y) for y in den_by_circle[only_k]],
            )
        )
        m_p = len(pairs)
        if m_p >= 2:
            for b_i in range(n_boot):
                s_num = 0.0
                s_den = 0.0
                for j in range(m_p):
                    idx = int(
                        rand_u64(20260704, seed_salt, _SRC_RATIO_BOOT, b_i, j, 1) % m_p
                    )
                    s_num += pairs[idx][0]
                    s_den += pairs[idx][1]
                if (s_den / float(m_p)) < min_denom * 0.5:
                    near_zero_boots += 1
                    continue
                boot_ratios.append(s_num / s_den)

    ci_lo: float | None = None
    ci_hi: float | None = None
    status = "ESTIMABLE"
    if near_zero_boots > int(0.15 * n_boot) or len(boot_ratios) < 20:
        status = "POINT_ESTIMATE_UNSTABLE_DENOMINATOR_CI"
    else:
        boot_ratios.sort()
        lo_idx = max(0, min(len(boot_ratios) - 1, int(0.025 * (len(boot_ratios) - 1))))
        hi_idx = max(0, min(len(boot_ratios) - 1, int(0.975 * (len(boot_ratios) - 1))))
        ci_lo = round(boot_ratios[lo_idx], 4)
        ci_hi = round(boot_ratios[hi_idx], 4)

    return {
        "label": label,
        "value": round(point_ratio, 4),
        "value_pct": round(100.0 * point_ratio, 2),
        "ci95_low": ci_lo,
        "ci95_high": ci_hi,
        "guard_triggered": False,
        "guard_threshold": min_denom,
        "status": status,
        "numerator_mean": round(float(num_m), 5),
        "denominator_mean": round(float(den_m), 5),
        "denominator_ci95_low": den_est["ci95_low"],
        "denominator_ci95_high": den_est["ci95_high"],
        "uncertainty_scope": scope,
    }


def _summarize_stratum_paired_records(
    paired_by_circle: Mapping[str, list[dict[str, dict[str, Any]]]],
    *,
    stratum_id: str,
    stratum_label: str,
) -> dict[str, Any]:
    """Produit l'entonnoir complet des 5 régimes, les 6 écarts appariés, les 2 taux de résolution
    silencieuse et les observables causaux sur une strate donnée."""
    circle_keys = sorted(k for k, v in paired_by_circle.items() if v)
    n_circles = len(circle_keys)
    n_paired = sum(len(paired_by_circle[k]) for k in circle_keys)

    regimes_out: dict[str, Any] = {}
    surv_by_reg_circle: dict[str, dict[str, list[float]]] = {r: {} for r in COORDINATION_REGIMES}

    for reg in COORDINATION_REGIMES:
        all_surv: list[float] = []
        collapse_by_c: dict[str, list[float]] = {}
        t8_cnt = 0
        eveil_cnt = 0
        sommeil_cnt = 0
        effond_cnt = 0
        early_ach_cnt = 0

        turns_sum = 0
        asym_pt_sum = 0
        asym_th_sum = 0
        asym_str_s_sum = 0
        asym_str_t_sum = 0
        asym_ext_s_sum = 0
        asym_ext_t_sum = 0
        asym_c_cs2 = 0
        asym_c_s3 = 0
        asym_c_ov = 0
        asym_c_lv = 0

        cr_th_tot = 0
        cr_pre_h = 0
        cr_pre_piv = 0
        cr_post_h = 0
        cr_any_h = 0
        cr_turns_any = 0
        cr_k_for = 0
        cr_k_rev = 0
        cr_k_sab = 0
        cr_k_croc = 0
        cr_k_tile = 0

        rf_seats_tot = 0
        rf_seats_adj = 0
        rf_turns_adj = 0
        cf_cuts_saved = 0
        cf_dism_saved = 0
        real_cuts = 0
        pat_dism_tot = 0

        for ck in circle_keys:
            s_list: list[float] = []
            col_list: list[float] = []
            for bundle in paired_by_circle[ck]:
                row = bundle[reg]
                sv = float(row["ratio_arbres"])
                s_list.append(sv)
                all_surv.append(sv)
                is_col = 1.0 if int(row["score_arbres"]) <= 0 else 0.0
                col_list.append(is_col)
                if is_col > 0.5:
                    effond_cnt += 1
                cf_str = str(row["cause_fin"])
                if cf_str == CAUSE_TOUR_8:
                    t8_cnt += 1
                elif cf_str == CAUSE_REVEIL_GARDIENS:
                    eveil_cnt += 1
                elif cf_str == CAUSE_REVE_RANG_1:
                    sommeil_cnt += 1
                if bool(row.get("early_victory_achieved", False)) or cf_str in (
                    CAUSE_REVEIL_GARDIENS,
                    CAUSE_REVE_RANG_1,
                ):
                    early_ach_cnt += 1

                turns_sum += int(row.get("turns_played", 0))
                asym_pt_sum += int(row.get("asym_player_turns", 0))
                asym_th_sum += int(row.get("asym_active_threats", 0))
                asym_str_s_sum += int(row.get("asym_strict_seats", 0))
                asym_str_t_sum += int(row.get("asym_strict_turns", 0))
                asym_ext_s_sum += int(row.get("asym_ext_seats", 0))
                asym_ext_t_sum += int(row.get("asym_ext_turns", 0))
                asym_c_cs2 += int(row.get("asym_c_cross_s2", 0))
                asym_c_s3 += int(row.get("asym_c_s3", 0))
                asym_c_ov += int(row.get("asym_c_over", 0))
                asym_c_lv += int(row.get("asym_c_lever", 0))

                cr_th_tot += int(row.get("cross_threats_total", 0))
                cr_pre_h += int(row.get("cross_threats_pre_reveal_helped", 0))
                cr_pre_piv += int(row.get("cross_threats_pre_reveal_pivotal", 0))
                cr_post_h += int(row.get("cross_threats_post_reveal_helped", 0))
                cr_any_h += int(row.get("cross_threats_any_helped", 0))
                cr_turns_any += int(row.get("cross_turns_any", 0))
                cr_k_for += int(row.get("cross_kind_forest_parade", 0))
                cr_k_rev += int(row.get("cross_kind_reve_stifle", 0))
                cr_k_sab += int(row.get("cross_kind_sabotage", 0))
                cr_k_croc += int(row.get("cross_kind_croc_duel_trap", 0))
                cr_k_tile += int(row.get("cross_kind_tile_or_bug", 0))

                rf_seats_tot += int(row.get("refl_def2_seats_total", 0))
                rf_seats_adj += int(row.get("refl_def2_seats_readjusted", 0))
                rf_turns_adj += int(row.get("refl_turns_any_readjusted", 0))
                cf_cuts_saved += int(row.get("cf_trees_cut_saved_sum", 0))
                cf_dism_saved += int(row.get("cf_patron_dismantled_saved_sum", 0))
                real_cuts += int(row.get("realized_trees_cut_sum", 0))
                pat_dism_tot += int(row.get("patron_dismantled_total", 0))

            surv_by_reg_circle[reg][ck] = s_list
            collapse_by_c[ck] = col_list

        surv_est = _dual_scope_estimate(surv_by_reg_circle[reg])
        col_est = _dual_scope_estimate(collapse_by_c)
        cvar20 = round(cvar_exact_values(all_surv, alpha=0.20), 5) if all_surv else None
        denom_g = float(max(1, n_paired))
        denom_t = float(max(1, turns_sum))
        denom_th = float(max(1, cr_th_tot))

        regimes_out[reg] = {
            "regime": reg,
            "short_label": COORDINATION_REGIME_SHORT[reg],
            "label": COORDINATION_REGIME_LABELS[reg],
            "survival": surv_est,
            "cvar20_survival": cvar20,
            "collapse_rate": col_est["mean"],
            "collapse_ci95_low": col_est["ci95_low"],
            "collapse_ci95_high": col_est["ci95_high"],
            "endings": {
                "tour_8_rate": round(t8_cnt / denom_g, 5),
                "eveil_rate": round(eveil_cnt / denom_g, 5),
                "sommeil_rate": round(sommeil_cnt / denom_g, 5),
                "effondrement_rate": round(effond_cnt / denom_g, 5),
                "early_victory_achieved_rate": round(early_ach_cnt / denom_g, 5),
            },
            "causal": {
                "turns_played": turns_sum,
                "asymmetric_interdependence": {
                    "strict_turn_rate": round(asym_str_t_sum / denom_t, 5),
                    "extended_turn_rate": round(asym_ext_t_sum / denom_t, 5),
                    "strict_player_turn_rate": round(asym_str_s_sum / float(max(1, asym_pt_sum)), 5),
                    "extended_player_turn_rate": round(asym_ext_s_sum / float(max(1, asym_pt_sum)), 5),
                    "causes_per_player_turn": {
                        "cross_ray_seuil2": round(asym_c_cs2 / float(max(1, asym_pt_sum)), 5),
                        "seuil3_plus": round(asym_c_s3 / float(max(1, asym_pt_sum)), 5),
                        "multi_target_or_patron_overload": round(
                            asym_c_ov / float(max(1, asym_pt_sum)), 5
                        ),
                        "specialized_partner_lever": round(
                            asym_c_lv / float(max(1, asym_pt_sum)), 5
                        ),
                    },
                },
                "cross_help": {
                    "threats_evaluated": cr_th_tot,
                    "pre_reveal_cross_cover_per_threat": round(cr_pre_h / denom_th, 5),
                    "pre_reveal_pivotal_per_threat": round(cr_pre_piv / denom_th, 5),
                    "post_reveal_mitigation_per_threat": round(cr_post_h / denom_th, 5),
                    "total_cross_help_per_threat": round(cr_any_h / denom_th, 5),
                    "turn_with_cross_help_rate": round(cr_turns_any / denom_t, 5),
                    "by_mechanism_per_threat": {
                        "forest_parade_support": round(cr_k_for / denom_th, 5),
                        "reve_cross_stifle": round(cr_k_rev / denom_th, 5),
                        "sabotage_cooling_alter": round(cr_k_sab / denom_th, 5),
                        "croc_duel_trap": round(cr_k_croc / denom_th, 5),
                        "tile_or_bug_effect": round(cr_k_tile / denom_th, 5),
                    },
                },
                "reflexion_to_definitif": {
                    "seat_readjustment_rate": (
                        round(rf_seats_adj / float(rf_seats_tot), 5) if rf_seats_tot > 0 else 0.0
                    ),
                    "turn_any_readjustment_rate": round(rf_turns_adj / denom_t, 5),
                    "mean_trees_cut_per_turn": round(real_cuts / denom_t, 5),
                    "mean_trees_cut_per_game": round(real_cuts / denom_g, 4),
                    "mean_patron_dismantled_per_game": round(pat_dism_tot / denom_g, 4),
                    "counterfactual_trees_saved_per_revised_turn": (
                        round(cf_cuts_saved / float(rf_turns_adj), 4) if rf_turns_adj > 0 else 0.0
                    ),
                    "counterfactual_trees_saved_per_game": round(cf_cuts_saved / denom_g, 4),
                    "counterfactual_patron_dismantles_avoided_per_revised_turn": (
                        round(cf_dism_saved / float(rf_turns_adj), 4) if rf_turns_adj > 0 else 0.0
                    ),
                    "counterfactual_patron_dismantles_avoided_per_game": round(
                        cf_dism_saved / denom_g, 4
                    ),
                },
            },
        }

    # 6 écarts appariés exacts jeu-par-jeu
    contrasts_out: dict[str, Any] = {}
    diffs_cache: dict[str, dict[str, list[float]]] = {}
    for c_key, reg_hi, reg_lo, c_desc in COORDINATION_CONTRAST_SPECS:
        d_by_c: dict[str, list[float]] = {}
        cvar_hi_all: list[float] = []
        cvar_lo_all: list[float] = []
        for ck in circle_keys:
            hi_seq = surv_by_reg_circle[reg_hi][ck]
            lo_seq = surv_by_reg_circle[reg_lo][ck]
            d_by_c[ck] = [h - l for h, l in zip(hi_seq, lo_seq)]
            cvar_hi_all.extend(hi_seq)
            cvar_lo_all.extend(lo_seq)
        diffs_cache[c_key] = d_by_c
        est_c = _dual_scope_estimate(d_by_c)
        cvar_diff = (
            round(
                cvar_exact_values(cvar_hi_all, alpha=0.20)
                - cvar_exact_values(cvar_lo_all, alpha=0.20),
                5,
            )
            if cvar_hi_all
            else None
        )
        contrasts_out[c_key] = {
            "contrast_id": c_key,
            "formula": f"{COORDINATION_REGIME_SHORT[reg_hi]} - {COORDINATION_REGIME_SHORT[reg_lo]}",
            "description": c_desc,
            "delta_survival": est_c,
            "delta_survival_pts": (
                round(100.0 * float(est_c["mean"]), 3) if est_c["mean"] is not None else None
            ),
            "delta_cvar20_survival": cvar_diff,
        }

    # 2 taux de résolution silencieuse avec garde-fou dénominateur
    b_minus_c1pub: dict[str, list[float]] = {}
    c2_minus_a: dict[str, list[float]] = {}
    for ck in circle_keys:
        b_seq = surv_by_reg_circle[REGIME_B][ck]
        c2_seq = surv_by_reg_circle[REGIME_C2][ck]
        c1p_seq = surv_by_reg_circle[REGIME_C1_PUBLIC][ck]
        a_seq = surv_by_reg_circle[REGIME_A][ck]
        b_minus_c1pub[ck] = [b - p for b, p in zip(b_seq, c1p_seq)]
        c2_minus_a[ck] = [c - a for c, a in zip(c2_seq, a_seq)]

    silent_rates = {
        "vs_c1_public_gap": _silent_resolution_ratio_with_guard(
            diffs_cache["C2_minus_C1_PUBLIC"],
            b_minus_c1pub,
            label="(C2 - C1-Public) / (B - C1-Public) : part du défi pur de coordination sous paravent résolue sans parler",
            seed_salt=11 + len(stratum_id),
        ),
        "vs_total_paravent_gap": _silent_resolution_ratio_with_guard(
            c2_minus_a,
            diffs_cache["B_minus_A"],
            label="(C2 - A) / (B - A) : part du poids total des paravents récupérée en mode muet",
            seed_salt=29 + len(stratum_id),
        ),
    }

    # Vérification de monotonie de l'échelle A <= C1-Public <= C2 <= B (aux marges d'IC 95 % près)
    monotonic_checks: list[dict[str, Any]] = []
    for step_id, c_key in (
        ("A <= C1-Public", "C1_PUBLIC_minus_A"),
        ("C1-Silo <= C1-Public", "C1_PUBLIC_minus_C1_SILO"),
        ("C1-Public <= C2", "C2_minus_C1_PUBLIC"),
        ("C2 <= B", "B_minus_C2"),
    ):
        d_est = contrasts_out[c_key]["delta_survival"]
        m_v = d_est["mean"]
        hi_v = d_est["ci95_high"]
        significant_inversion = (
            m_v is not None and hi_v is not None and float(hi_v) < -0.001
        )
        monotonic_checks.append(
            {
                "relation": step_id,
                "mean_delta": m_v,
                "ci95_low": d_est["ci95_low"],
                "ci95_high": hi_v,
                "holds_within_ci95": not significant_inversion,
                "significant_inversion": significant_inversion,
            }
        )

    return {
        "stratum_id": stratum_id,
        "stratum_label": stratum_label,
        "n_circles": n_circles,
        "n_paired_games": n_paired,
        "variance_methodology": (
            "SINGLE_CIRCLE_INTRA_SEED_T"
            if n_circles == 1
            else ("MULTI_CIRCLE_CLUSTER_CR1_AND_INTRA_SEED" if n_circles >= 2 else "EMPTY")
        ),
        "regimes": regimes_out,
        "paired_contrasts": contrasts_out,
        "silent_resolution_rates": silent_rates,
        "monotonicity_audit": {
            "all_hold_within_ci95": all(x["holds_within_ci95"] for x in monotonic_checks),
            "checks": monotonic_checks,
        },
    }


def summarize_coordination_study_from_rows(
    rows: Sequence[Mapping[str, Any]],
    *,
    top_k_circles: int = 10,
) -> dict[str, Any]:
    """Agrège l'ensemble des lignes d'une campagne `PARAVENT_COORDINATION` en un bilan complet
    sans confusion de variance inter-cercles / intra-cercle."""
    # Regroupement par (assise_key, rep_id) -> dict[regime, row]
    by_draw: dict[tuple[str, int], dict[str, dict[str, Any]]] = {}
    circle_meta: dict[str, dict[str, Any]] = {}

    for raw in rows:
        reg = str(raw.get("coordination_regime") or raw.get("bot") or "")
        if reg not in COORDINATION_REGIMES:
            continue
        a_key = str(raw.get("assise_key") or f"N{raw['n_players']}-{''.join(raw['peuples'])}")
        rep_id = int(raw["rep_id"])
        p_tup = tuple(str(x) for x in raw["peuples"])
        circle_meta.setdefault(
            a_key,
            {
                "assise_key": a_key,
                "assise_id": int(raw.get("assise_id", -1)),
                "n_players": int(raw["n_players"]),
                "peuples": list(p_tup),
            },
        )
        by_draw.setdefault((a_key, rep_id), {})[reg] = dict(raw)

    complete_by_circle: dict[str, list[dict[str, dict[str, Any]]]] = {}
    incomplete_draws = 0
    for (a_key, _rep), bundle in sorted(by_draw.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if all(r in bundle for r in COORDINATION_REGIMES):
            complete_by_circle.setdefault(a_key, []).append(bundle)
        else:
            incomplete_draws += 1

    global_summary = _summarize_stratum_paired_records(
        complete_by_circle,
        stratum_id="GLOBAL",
        stratum_label=f"Global ({len(complete_by_circle)} cercles)",
    )

    # Ventilation par nombre de joueurs (3, 4, 5, 6 — dont 6J = 1 seul cercle !)
    by_n_players: dict[str, Any] = {}
    for np_val in (3, 4, 5, 6):
        sub_np = {
            ck: bundles
            for ck, bundles in complete_by_circle.items()
            if circle_meta[ck]["n_players"] == np_val
        }
        if sub_np:
            by_n_players[f"{np_val}J"] = _summarize_stratum_paired_records(
                sub_np,
                stratum_id=f"N_{np_val}J",
                stratum_label=f"Tables à {np_val} joueurs ({len(sub_np)} cercle{'s' if len(sub_np) > 1 else ''})",
            )

    # Ventilation par présence de chaque Peuple (brute sur tous cercles + standardisée 3J..5J hors 6J)
    by_peuple: dict[str, Any] = {}
    for p_code in ("M", "R", "H", "E", "I", "O"):
        sub_pres = {
            ck: bundles
            for ck, bundles in complete_by_circle.items()
            if p_code in circle_meta[ck]["peuples"]
        }
        sub_abs = {
            ck: bundles
            for ck, bundles in complete_by_circle.items()
            if p_code not in circle_meta[ck]["peuples"]
        }
        if not sub_pres:
            continue
        pres_sum = _summarize_stratum_paired_records(
            sub_pres,
            stratum_id=f"PEUPLE_{p_code}_PRESENT",
            stratum_label=f"Peuple {p_code} présent ({len(sub_pres)} cercles)",
        )
        abs_sum = (
            _summarize_stratum_paired_records(
                sub_abs,
                stratum_id=f"PEUPLE_{p_code}_ABSENT",
                stratum_label=f"Peuple {p_code} absent ({len(sub_abs)} cercles)",
            )
            if sub_abs
            else None
        )
        # Contraste standardisé à taille égale sur 3J..5J (où chaque Peuple peut être présent ou absent)
        std_diffs_coord: list[float] = []
        std_diffs_self: list[float] = []
        for np_s in (3, 4, 5):
            p_in = [
                b[REGIME_C2]["ratio_arbres"] - b[REGIME_C1_PUBLIC]["ratio_arbres"]
                for ck, blist in sub_pres.items()
                if circle_meta[ck]["n_players"] == np_s
                for b in blist
            ]
            p_out = [
                b[REGIME_C2]["ratio_arbres"] - b[REGIME_C1_PUBLIC]["ratio_arbres"]
                for ck, blist in sub_abs.items()
                if circle_meta[ck]["n_players"] == np_s
                for b in blist
            ]
            s_in = [
                b[REGIME_C1_PUBLIC]["ratio_arbres"] - b[REGIME_A]["ratio_arbres"]
                for ck, blist in sub_pres.items()
                if circle_meta[ck]["n_players"] == np_s
                for b in blist
            ]
            s_out = [
                b[REGIME_C1_PUBLIC]["ratio_arbres"] - b[REGIME_A]["ratio_arbres"]
                for ck, blist in sub_abs.items()
                if circle_meta[ck]["n_players"] == np_s
                for b in blist
            ]
            if p_in and p_out:
                std_diffs_coord.append((sum(p_in) / len(p_in)) - (sum(p_out) / len(p_out)))
            if s_in and s_out:
                std_diffs_self.append((sum(s_in) / len(s_in)) - (sum(s_out) / len(s_out)))

        by_peuple[p_code] = {
            "peuple": p_code,
            "present": pres_sum,
            "absent": abs_sum,
            "size_standardized_3_5j_effect": {
                "delta_pure_coordination_present_minus_absent": (
                    round(sum(std_diffs_coord) / len(std_diffs_coord), 5)
                    if std_diffs_coord
                    else None
                ),
                "delta_self_sufficiency_present_minus_absent": (
                    round(sum(std_diffs_self) / len(std_diffs_self), 5)
                    if std_diffs_self
                    else None
                ),
            },
        }

    # Classement des cercles par gain pur de coordination sous paravent (C2 - C1-Public)
    circle_rows: list[dict[str, Any]] = []
    for ck, bundles in complete_by_circle.items():
        meta = circle_meta[ck]
        d_coord = {
            ck: [
                float(b[REGIME_C2]["ratio_arbres"]) - float(b[REGIME_C1_PUBLIC]["ratio_arbres"])
                for b in bundles
            ]
        }
        d_self = {
            ck: [
                float(b[REGIME_C1_PUBLIC]["ratio_arbres"]) - float(b[REGIME_A]["ratio_arbres"])
                for b in bundles
            ]
        }
        d_tot = {
            ck: [
                float(b[REGIME_B]["ratio_arbres"]) - float(b[REGIME_A]["ratio_arbres"])
                for b in bundles
            ]
        }
        d_fric = {
            ck: [
                float(b[REGIME_B]["ratio_arbres"]) - float(b[REGIME_C2]["ratio_arbres"])
                for b in bundles
            ]
        }
        intra_coord = _intra_circle_paired_ci95(d_coord)
        intra_self = _intra_circle_paired_ci95(d_self)
        intra_tot = _intra_circle_paired_ci95(d_tot)
        intra_fric = _intra_circle_paired_ci95(d_fric)
        m_a = sum(float(b[REGIME_A]["ratio_arbres"]) for b in bundles) / len(bundles)
        m_silo = sum(float(b[REGIME_C1_SILO]["ratio_arbres"]) for b in bundles) / len(bundles)
        m_c1p = sum(float(b[REGIME_C1_PUBLIC]["ratio_arbres"]) for b in bundles) / len(bundles)
        m_c2 = sum(float(b[REGIME_C2]["ratio_arbres"]) for b in bundles) / len(bundles)
        m_b = sum(float(b[REGIME_B]["ratio_arbres"]) for b in bundles) / len(bundles)
        circle_rows.append(
            {
                "assise_key": ck,
                "assise_id": meta["assise_id"],
                "n_players": meta["n_players"],
                "peuples": meta["peuples"],
                "n_paired_games": len(bundles),
                "mean_A": round(m_a, 5),
                "mean_C1_SILO": round(m_silo, 5),
                "mean_C1_PUBLIC": round(m_c1p, 5),
                "mean_C2": round(m_c2, 5),
                "mean_B": round(m_b, 5),
                "C2_minus_C1_PUBLIC": intra_coord["mean"],
                "C2_minus_C1_PUBLIC_intra_ci95": [
                    intra_coord["ci95_low"],
                    intra_coord["ci95_high"],
                ],
                "C1_PUBLIC_minus_A": intra_self["mean"],
                "B_minus_A": intra_tot["mean"],
                "B_minus_C2": intra_fric["mean"],
            }
        )

    circle_rows.sort(
        key=lambda r: (
            -(float(r["C2_minus_C1_PUBLIC"]) if r["C2_minus_C1_PUBLIC"] is not None else -999.0),
            r["assise_key"],
        )
    )
    top_circles = circle_rows[:top_k_circles]
    bottom_circles = list(reversed(circle_rows[-top_k_circles:])) if circle_rows else []

    # Diagnostic synthétique des 4 hypothèses d'auteur
    g_con = global_summary["paired_contrasts"]
    b_a = g_con["B_minus_A"]["delta_survival"]["mean"] or 0.0
    c1p_a = g_con["C1_PUBLIC_minus_A"]["delta_survival"]["mean"] or 0.0
    c2_c1p = g_con["C2_minus_C1_PUBLIC"]["delta_survival"]["mean"] or 0.0
    b_c2 = g_con["B_minus_C2"]["delta_survival"]["mean"] or 0.0
    sr_pure = global_summary["silent_resolution_rates"]["vs_c1_public_gap"]["value"]
    sr_tot = global_summary["silent_resolution_rates"]["vs_total_paravent_gap"]["value"]

    return {
        "schema_version": "paravent_coordination_1.0",
        "regimes_order": list(COORDINATION_REGIMES),
        "pairing_protocol": {
            "crn_paired_keys": ["assise_id", "peuples", "exp_seed", "rep_id"],
            "step1_bag_pairing_identical": True,
            "c2_bit_identical_to_b2_v74": True,
            "denominator_guard_min_survival": DENOM_GUARD_MIN_SURVIVAL,
        },
        "completeness": {
            "n_circles_complete": len(complete_by_circle),
            "n_paired_quintuplets": global_summary["n_paired_games"],
            "incomplete_draws_dropped": incomplete_draws,
        },
        "author_hypotheses_decomp": {
            "total_paravent_weight_B_minus_A": round(float(b_a), 5),
            "self_sufficiency_share_C1Pub_minus_A": round(float(c1p_a), 5),
            "pure_silent_coordination_C2_minus_C1Pub": round(float(c2_c1p), 5),
            "residual_silence_friction_B_minus_C2": round(float(b_c2), 5),
            "silent_resolution_rate_pure_gap": sr_pure,
            "silent_resolution_rate_total_gap": sr_tot,
        },
        "global": global_summary,
        "by_n_players": by_n_players,
        "by_peuple_presence": by_peuple,
        "circle_ranking_c2_minus_c1_public": {
            "uncertainty_scope": "INTRA_CIRCLE_PAIRED_SEEDS",
            "top_highest_coordination_gain": top_circles,
            "bottom_lowest_coordination_gain": bottom_circles,
            "all_circles_count": len(circle_rows),
        },
    }


# ---------------------------------------------------------------------------
# Sélection et rejeu comparatif de parties-témoins jumelles (A, C1-Public, C2, B)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CoordinationBookmark:
    """Signet léger d'un tirage initial remarquable à rejouer sous A, C1-Public, C2 et B."""

    category: str
    priority_score: float
    assise_id: int
    assise_key: str
    n_players: int
    mode: int
    peuples: tuple[str, ...]
    exp_seed: int
    rep_id: int
    reglette_profile: str
    profil_piste: str
    bonus_draw_mode: str
    repousse_mode: str
    charge_mode: str
    patron_enabled: bool
    early_end_mode: str
    rules_preset: str
    continue_after_early_victory: bool
    reve_recall_rank1_only: bool
    r7_choice_slide_or_alter: bool
    sommeil_closing_policy: str
    ratio_a: float
    ratio_c1_public: float
    ratio_c2: float
    ratio_b: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "priority_score": round(self.priority_score, 5),
            "assise_id": self.assise_id,
            "assise_key": self.assise_key,
            "n_players": self.n_players,
            "mode": self.mode,
            "peuples": list(self.peuples),
            "exp_seed": self.exp_seed,
            "rep_id": self.rep_id,
            "reglette_profile": self.reglette_profile,
            "profil_piste": self.profil_piste,
            "bonus_draw_mode": self.bonus_draw_mode,
            "repousse_mode": self.repousse_mode,
            "charge_mode": self.charge_mode,
            "patron_enabled": self.patron_enabled,
            "early_end_mode": self.early_end_mode,
            "rules_preset": self.rules_preset,
            "continue_after_early_victory": self.continue_after_early_victory,
            "reve_recall_rank1_only": self.reve_recall_rank1_only,
            "r7_choice_slide_or_alter": self.r7_choice_slide_or_alter,
            "sommeil_closing_policy": self.sommeil_closing_policy,
            "ratio_a": round(self.ratio_a, 5),
            "ratio_c1_public": round(self.ratio_c1_public, 5),
            "ratio_c2": round(self.ratio_c2, 5),
            "ratio_b": round(self.ratio_b, 5),
        }

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any]) -> CoordinationBookmark:
        return cls(
            category=str(raw["category"]),
            priority_score=float(raw["priority_score"]),
            assise_id=int(raw["assise_id"]),
            assise_key=str(raw["assise_key"]),
            n_players=int(raw["n_players"]),
            mode=int(raw["mode"]),
            peuples=tuple(str(x) for x in raw["peuples"]),
            exp_seed=int(raw["exp_seed"]),
            rep_id=int(raw["rep_id"]),
            reglette_profile=str(raw["reglette_profile"]),
            profil_piste=str(raw["profil_piste"]),
            bonus_draw_mode=str(raw["bonus_draw_mode"]),
            repousse_mode=str(raw["repousse_mode"]),
            charge_mode=str(raw["charge_mode"]),
            patron_enabled=bool(raw["patron_enabled"]),
            early_end_mode=str(raw["early_end_mode"]),
            rules_preset=str(raw["rules_preset"]),
            continue_after_early_victory=bool(raw["continue_after_early_victory"]),
            reve_recall_rank1_only=bool(raw["reve_recall_rank1_only"]),
            r7_choice_slide_or_alter=bool(raw["r7_choice_slide_or_alter"]),
            sommeil_closing_policy=str(raw["sommeil_closing_policy"]),
            ratio_a=float(raw["ratio_a"]),
            ratio_c1_public=float(raw["ratio_c1_public"]),
            ratio_c2=float(raw["ratio_c2"]),
            ratio_b=float(raw["ratio_b"]),
        )


def select_top_coordination_bookmarks(
    bookmarks: Sequence[Mapping[str, Any] | CoordinationBookmark],
    *,
    max_groups: int = 4,
) -> list[CoordinationBookmark]:
    """Sélectionne jusqu'à `max_groups` tirages témoins diversifiés (sauvetage muet `C2 > C1-Public`,
    friction résiduelle `B > C2`, échelle monotone complète `A < C1-Public < C2 <= B`)."""
    parsed = [
        b if isinstance(b, CoordinationBookmark) else CoordinationBookmark.from_dict(b)
        for b in bookmarks
    ]
    by_cat: dict[str, list[CoordinationBookmark]] = {}
    for b in parsed:
        by_cat.setdefault(b.category, []).append(b)
    for lst in by_cat.values():
        lst.sort(key=lambda x: (-x.priority_score, x.assise_key, x.rep_id))

    chosen: list[CoordinationBookmark] = []
    seen_draws: set[tuple[str, int, int]] = set()
    for cat in (
        "silent_rescue_c2_over_c1pub",
        "full_ladder_a_lt_c1pub_lt_c2_le_b",
        "silence_friction_b_over_c2",
        "self_sufficiency_c1pub_over_a",
    ):
        for cand in by_cat.get(cat, ()):
            d_id = (cand.assise_key, cand.exp_seed, cand.rep_id)
            if d_id in seen_draws:
                continue
            seen_draws.add(d_id)
            chosen.append(cand)
            break
        if len(chosen) >= max_groups:
            break

    if len(chosen) < max_groups:
        all_sorted = sorted(parsed, key=lambda x: (-x.priority_score, x.assise_key, x.rep_id))
        for cand in all_sorted:
            d_id = (cand.assise_key, cand.exp_seed, cand.rep_id)
            if d_id in seen_draws:
                continue
            seen_draws.add(d_id)
            chosen.append(cand)
            if len(chosen) >= max_groups:
                break
    return chosen


def extract_twin_coordination_traces_jsonl(
    bookmarks: Sequence[Mapping[str, Any] | CoordinationBookmark],
    output_path: Path,
    *,
    campaign_name: str = "coordination_v7_4",
    max_groups: int = 4,
    gardien_reve_rollouts: int = 8,
    max_decisions_per_game: int = 200,
) -> dict[str, Any]:
    """Rejoue exactement les mêmes tirages initiaux sous `A`, `C1-Public`, `C2` et `B`, exporte un
    fichier JSONL `human_trace_1.0` validé et construit les vignettes comparatives du 1er tour divergent."""
    selected = select_top_coordination_bookmarks(bookmarks, max_groups=max_groups)
    all_records: list[HumanDecisionRecord] = []
    twin_vignettes: list[dict[str, Any]] = []

    for g_idx, bm in enumerate(selected, start=1):
        cfg = GameConfig(
            n_players=bm.n_players,
            mode=bm.mode,
            peuples=bm.peuples,
            exp_seed=bm.exp_seed,
            rep_id=bm.rep_id,
            reglette_profile=bm.reglette_profile,
            profil_piste=bm.profil_piste,
            bonus_draw_mode=bm.bonus_draw_mode,
            repousse_mode=bm.repousse_mode,
            charge_mode=bm.charge_mode,
            patron_enabled=bm.patron_enabled,
            early_end_mode=bm.early_end_mode,
            rules_preset=bm.rules_preset,
            continue_after_early_victory=bm.continue_after_early_victory,
            reve_recall_rank1_only=bm.reve_recall_rank1_only,
            r7_choice_slide_or_alter=bm.r7_choice_slide_or_alter,
            sommeil_closing_policy=bm.sommeil_closing_policy,
        )
        twin_id = f"{campaign_name}__twin{g_idx:02d}_{bm.assise_key}_r{bm.rep_id}"
        reg_runs: dict[str, dict[str, Any]] = {}

        for reg in TWIN_TRACE_REGIMES:
            game_id = f"{twin_id}__{reg}"
            game_recs: list[HumanDecisionRecord] = []

            def _make_cap(
                reg_lbl: str,
                g_id: str,
                dst: list[HumanDecisionRecord],
                twin_lbl: str,
                cat_lbl: str,
            ) -> DecisionCallback:
                def _cap(st: GameState, dec: DecisionRequest, choice: Any) -> None:
                    if len(dst) >= max_decisions_per_game:
                        return
                    dt = dec.decision_type
                    if dt not in (DEC_POSE_DEFENSEUR_1, DEC_POSE_DEFENSEUR_2):
                        return
                    is_first = dt == DEC_POSE_DEFENSEUR_1
                    tgt = choice if is_first else (choice[1] if isinstance(choice, tuple) and len(choice) >= 2 else None)
                    if not isinstance(tgt, tuple) or not tgt or tgt[0] == "PASSER_IMPASSE":
                        return
                    ph = str(dec.context.get("phase", "2.1" if is_first else "2.2"))
                    note_s = f"[twin={twin_lbl}] regime={reg_lbl} cat={cat_lbl} phase={ph}"
                    try:
                        rec = record_human_decision_from_state(
                            st,
                            dec.decideur,
                            tgt,
                            game_id=g_id,
                            decision_id=len(dst) + 1,
                            is_first_defender=is_first,
                            player_level=f"B2_{reg_lbl}",
                            notes=note_s,
                        )
                    except ValueError:
                        return
                    dst.append(rec)

                return _cap

            st_run = GameState(cfg)
            res_r, met_r = play_regime_game(
                st_run,
                reg,
                gardien_reve_rollouts=gardien_reve_rollouts,
                on_decision=_make_cap(reg, game_id, game_recs, twin_id, bm.category),
                collect_turn_Logs=True,
                compute_revision_counterfactual=False,
            )
            all_records.extend(game_recs)
            reg_runs[reg] = {
                "game_id": game_id,
                "score_arbres": res_r.score_arbres,
                "ratio_arbres": round(res_r.ratio_arbres, 4),
                "cause_fin": res_r.cause_fin,
                "tour_fin": res_r.tour_fin,
                "n_decisions_exported": len(game_recs),
                "turn_logs": met_r.get("turn_logs", []),
            }

        # Identifier le premier tour critique où les poses ou les dégâts divergent entre C1-Public et C2/B
        logs_c2 = reg_runs[REGIME_C2]["turn_logs"]
        logs_c1p = reg_runs[REGIME_C1_PUBLIC]["turn_logs"]
        logs_a = reg_runs[REGIME_A]["turn_logs"]
        logs_b = reg_runs[REGIME_B]["turn_logs"]
        min_len = min(len(logs_a), len(logs_c1p), len(logs_c2), len(logs_b))
        crit_idx = 0
        for idx_t in range(min_len):
            # Privilégier un tour où les paravents sont encore identiques et où les dégâts / poses divergent
            same_hands = logs_c1p[idx_t]["paravents"] == logs_c2[idx_t]["paravents"]
            diff_cuts = (
                logs_c1p[idx_t]["trees_cut"] != logs_c2[idx_t]["trees_cut"]
                or logs_a[idx_t]["trees_cut"] != logs_b[idx_t]["trees_cut"]
            )
            diff_poses = (
                logs_c1p[idx_t]["def2_definitif"] != logs_c2[idx_t]["def2_definitif"]
                or logs_c1p[idx_t]["def1"] != logs_c2[idx_t]["def1"]
            )
            if same_hands and diff_cuts:
                crit_idx = idx_t
                break
            if same_hands and diff_poses and crit_idx == 0:
                crit_idx = idx_t

        crit_turn: dict[str, Any] = {}
        if min_len > 0:
            crit_turn = {
                "tour": logs_c2[crit_idx]["tour"],
                "shared_paravents_at_2_1": logs_c2[crit_idx]["paravents"],
                "by_regime": {
                    reg: {
                        "def1": reg_runs[reg]["turn_logs"][crit_idx]["def1"],
                        "def2_reflexion": reg_runs[reg]["turn_logs"][crit_idx]["def2_reflexion"],
                        "def2_definitif": reg_runs[reg]["turn_logs"][crit_idx]["def2_definitif"],
                        "trees_cut": reg_runs[reg]["turn_logs"][crit_idx]["trees_cut"],
                        "patron_dismantled": reg_runs[reg]["turn_logs"][crit_idx][
                            "patron_dismantled"
                        ],
                    }
                    for reg in TWIN_TRACE_REGIMES
                },
            }

        twin_vignettes.append(
            {
                "twin_group_id": twin_id,
                "category": bm.category,
                "assise_key": bm.assise_key,
                "n_players": bm.n_players,
                "peuples": list(bm.peuples),
                "exp_seed": bm.exp_seed,
                "rep_id": bm.rep_id,
                "outcomes": {
                    reg: {
                        "game_id": reg_runs[reg]["game_id"],
                        "score_arbres": reg_runs[reg]["score_arbres"],
                        "ratio_arbres": reg_runs[reg]["ratio_arbres"],
                        "cause_fin": reg_runs[reg]["cause_fin"],
                        "tour_fin": reg_runs[reg]["tour_fin"],
                        "n_decisions_exported": reg_runs[reg]["n_decisions_exported"],
                    }
                    for reg in TWIN_TRACE_REGIMES
                },
                "critical_turn_comparison": crit_turn,
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_human_traces_jsonl(output_path, all_records)
    validated = load_human_traces_jsonl(output_path)
    assert len(validated) == len(all_records), "Divergence de relecture sur les traces jumelles human_trace_1.0"
    return {
        "schema_version": "human_trace_1.0",
        "path": str(output_path),
        "n_twin_groups": len(twin_vignettes),
        "regimes_replayed": list(TWIN_TRACE_REGIMES),
        "n_games": len(twin_vignettes) * len(TWIN_TRACE_REGIMES),
        "n_decisions": len(validated),
        "twin_vignettes": twin_vignettes,
    }


def compact_coordination_for_executive_digest(
    study: Mapping[str, Any],
    *,
    twin_traces: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Version compacte (< 18 Ko) pour `docs/digests/digest_*.json` (budget strict < 35 Ko),
    préservant intégralement l'entonnoir, les IC 95 %, les séparations de variance, les observables
    causaux et les vignettes jumelles."""

    def _slim_causal(c: Mapping[str, Any]) -> dict[str, Any]:
        ai = c.get("asymmetric_interdependence") or {}
        ch = c.get("cross_help") or {}
        rf = c.get("reflexion_to_definitif") or {}
        return {
            "strict_turn_rate": ai.get("strict_turn_rate"),
            "extended_turn_rate": ai.get("extended_turn_rate"),
            "pre_reveal_cross_cover_per_threat": ch.get("pre_reveal_cross_cover_per_threat"),
            "pre_reveal_pivotal_per_threat": ch.get("pre_reveal_pivotal_per_threat"),
            "total_cross_help_per_threat": ch.get("total_cross_help_per_threat"),
            "seat_readjustment_rate": rf.get("seat_readjustment_rate"),
            "turn_any_readjustment_rate": rf.get("turn_any_readjustment_rate"),
            "mean_trees_cut_per_game": rf.get("mean_trees_cut_per_game"),
            "mean_patron_dismantled_per_game": rf.get("mean_patron_dismantled_per_game"),
            "counterfactual_trees_saved_per_game": rf.get("counterfactual_trees_saved_per_game"),
        }

    def _slim_silent(sr: Mapping[str, Any]) -> dict[str, Any]:
        out_s: dict[str, Any] = {}
        for sk in ("vs_c1_public_gap", "vs_total_paravent_gap"):
            sv = sr.get(sk)
            if isinstance(sv, Mapping):
                out_s[sk] = {
                    "label": sv.get("label"),
                    "value": sv.get("value"),
                    "value_pct": sv.get("value_pct"),
                    "ci95_low": sv.get("ci95_low"),
                    "ci95_high": sv.get("ci95_high"),
                    "status": sv.get("status"),
                    "guard_triggered": sv.get("guard_triggered"),
                    "guard_threshold": sv.get("guard_threshold"),
                    "denominator_mean": sv.get("denominator_mean"),
                }
        return out_s

    def _slim_stratum(st: Mapping[str, Any], *, is_global: bool) -> dict[str, Any]:
        regs_slim: dict[str, Any] = {}
        for rk, rv in (st.get("regimes") or {}).items():
            sv = rv["survival"]
            regs_slim[rk] = {
                "mean_survival": sv["mean"],
                "ci95": [sv["ci95_low"], sv["ci95_high"]],
                "scope": sv["primary_uncertainty_scope"],
                "inter_ci95": [
                    sv["inter_circle"]["ci95_low"],
                    sv["inter_circle"]["ci95_high"],
                ],
                "intra_ci95": [
                    sv["intra_circle_paired_seeds"]["ci95_low"],
                    sv["intra_circle_paired_seeds"]["ci95_high"],
                ],
                "cvar20": rv["cvar20_survival"],
                "collapse_rate": rv["collapse_rate"],
                "endings": rv["endings"],
                "causal": rv["causal"] if is_global else _slim_causal(rv["causal"]),
            }
        cons_slim: dict[str, Any] = {}
        for ck, cv in (st.get("paired_contrasts") or {}).items():
            if not is_global and ck not in (
                "B_minus_A",
                "C1_PUBLIC_minus_A",
                "C2_minus_C1_PUBLIC",
                "B_minus_C2",
            ):
                continue
            dv = cv["delta_survival"]
            cons_slim[ck] = {
                "mean_delta": dv["mean"],
                "delta_pts": cv["delta_survival_pts"],
                "ci95": [dv["ci95_low"], dv["ci95_high"]],
                "scope": dv["primary_uncertainty_scope"],
                "inter_ci95": [
                    dv["inter_circle"]["ci95_low"],
                    dv["inter_circle"]["ci95_high"],
                ],
                "intra_ci95": [
                    dv["intra_circle_paired_seeds"]["ci95_low"],
                    dv["intra_circle_paired_seeds"]["ci95_high"],
                ],
                "p_value": dv["p_value"],
                "delta_cvar20": cv["delta_cvar20_survival"],
            }
        vm = st.get("variance_methodology")
        ma = st.get("monotonicity_audit") or {}
        ma_slim = (
            {
                "all_hold_within_ci95": ma.get("all_hold_within_ci95"),
                "status": ma.get("status"),
            }
            if isinstance(ma, Mapping)
            else ma
        )
        return {
            "n_circles": st["n_circles"],
            "n_paired_games": st["n_paired_games"],
            "variance_methodology": vm.get("primary_scope") if isinstance(vm, Mapping) else vm,
            "regimes": regs_slim,
            "paired_contrasts": cons_slim,
            "silent_resolution_rates": _slim_silent(st.get("silent_resolution_rates") or {}),
            "monotonicity_audit": ma_slim,
        }

    peuples_slim: dict[str, Any] = {}
    for pk, pv in (study.get("by_peuple_presence") or {}).items():
        pres_st = pv["present"]
        c2_p = pres_st["paired_contrasts"]["C2_minus_C1_PUBLIC"]["delta_survival"]
        sf_p = pres_st["paired_contrasts"]["C1_PUBLIC_minus_A"]["delta_survival"]
        ba_p = pres_st["paired_contrasts"]["B_minus_A"]["delta_survival"]
        peuples_slim[pk] = {
            "n_circles_present": pres_st["n_circles"],
            "mean_C2": pres_st["regimes"][REGIME_C2]["survival"]["mean"],
            "B_minus_A": ba_p["mean"],
            "C1_PUBLIC_minus_A": sf_p["mean"],
            "C2_minus_C1_PUBLIC": c2_p["mean"],
            "C2_minus_C1_PUBLIC_ci95": [c2_p["ci95_low"], c2_p["ci95_high"]],
            "silent_resolution_vs_c1_public": pres_st["silent_resolution_rates"][
                "vs_c1_public_gap"
            ]["value"],
            "asym_strict_turn_rate_C2": pres_st["regimes"][REGIME_C2]["causal"][
                "asymmetric_interdependence"
            ]["strict_turn_rate"],
            "pre_reveal_cross_cover_C2": pres_st["regimes"][REGIME_C2]["causal"]["cross_help"][
                "pre_reveal_cross_cover_per_threat"
            ],
            "size_standardized_3_5j_effect": pv["size_standardized_3_5j_effect"],
        }

    rk_sec = study.get("circle_ranking_c2_minus_c1_public") or {}
    out_compact: dict[str, Any] = {
        "schema_version": study.get("schema_version", "paravent_coordination_1.0"),
        "pairing_protocol": study.get("pairing_protocol"),
        "completeness": study.get("completeness"),
        "author_hypotheses_decomp": study.get("author_hypotheses_decomp"),
        "global": _slim_stratum(study["global"], is_global=True),
        "by_n_players": {
            np_k: _slim_stratum(np_v, is_global=False)
            for np_k, np_v in (study.get("by_n_players") or {}).items()
        },
        "by_peuple_presence": peuples_slim,
        "circle_ranking_c2_minus_c1_public": {
            "uncertainty_scope": rk_sec.get("uncertainty_scope"),
            "top_highest_coordination_gain": (rk_sec.get("top_highest_coordination_gain") or [])[:5],
            "bottom_lowest_coordination_gain": (
                rk_sec.get("bottom_lowest_coordination_gain") or []
            )[:5],
        },
    }
    if twin_traces:
        out_compact["twin_comparative_replays"] = {
            "path": twin_traces.get("path"),
            "n_twin_groups": twin_traces.get("n_twin_groups"),
            "n_decisions": twin_traces.get("n_decisions"),
            "vignettes": list(twin_traces.get("twin_vignettes") or [])[:1],
        }
    return out_compact


# ---------------------------------------------------------------------------
# Intégration Worker PyPy (`worker_main.py`) <-> Agrégateur DuckDB (`run_campaign.py`)
# ---------------------------------------------------------------------------

_CAUSE_TO_INT: dict[str, int] = {
    CAUSE_TOUR_8: 0,
    CAUSE_REVE_RANG_1: 1,
    CAUSE_REVEIL_GARDIENS: 2,
}
_INT_TO_CAUSE: dict[int, str] = {
    0: CAUSE_TOUR_8,
    1: CAUSE_REVE_RANG_1,
    2: CAUSE_REVEIL_GARDIENS,
}

_COMPACT_METRIC_KEYS: tuple[str, ...] = (
    "turns_played",
    "asym_player_turns",
    "asym_active_threats",
    "asym_strict_seats",
    "asym_strict_turns",
    "asym_ext_seats",
    "asym_ext_turns",
    "asym_c_cross_s2",
    "asym_c_s3",
    "asym_c_over",
    "asym_c_lever",
    "cross_threats_total",
    "cross_threats_pre_reveal_helped",
    "cross_threats_pre_reveal_pivotal",
    "cross_threats_post_reveal_helped",
    "cross_threats_any_helped",
    "cross_turns_any",
    "cross_kind_forest_parade",
    "cross_kind_reve_stifle",
    "cross_kind_sabotage",
    "cross_kind_croc_duel_trap",
    "cross_kind_tile_or_bug",
    "refl_def2_seats_total",
    "refl_def2_seats_readjusted",
    "refl_turns_any_readjusted",
    "cf_trees_cut_saved_sum",
    "cf_patron_dismantled_saved_sum",
    "realized_trees_cut_sum",
    "patron_dismantled_total",
)


@dataclass(frozen=True, slots=True)
class CoordinationStudyConfig:
    """Configuration déclarative d'une étude de coordination sous paravent."""

    enabled: bool = False
    gardien_reve_rollouts: int = 8
    compute_revision_counterfactual: bool = True
    max_bookmarks_per_unit: int = 2
    max_twin_groups: int = 4

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "gardien_reve_rollouts": self.gardien_reve_rollouts,
            "compute_revision_counterfactual": self.compute_revision_counterfactual,
            "max_bookmarks_per_unit": self.max_bookmarks_per_unit,
            "max_twin_groups": self.max_twin_groups,
        }


def parse_coordination_study_config(raw: Any) -> CoordinationStudyConfig:
    if raw is None or raw is False:
        return CoordinationStudyConfig(enabled=False)
    if raw is True:
        return CoordinationStudyConfig(enabled=True)
    if not isinstance(raw, Mapping):
        raise TypeError(f"coordination_study doit être un objet JSON ou booléen, reçu {type(raw).__name__}")
    allowed = {
        "enabled",
        "gardien_reve_rollouts",
        "compute_revision_counterfactual",
        "max_bookmarks_per_unit",
        "max_twin_groups",
    }
    unk = sorted(str(k) for k in raw if str(k) not in allowed)
    if unk:
        raise ValueError(f"Clé(s) inconnue(s) dans coordination_study : {unk}")
    return CoordinationStudyConfig(
        enabled=bool(raw.get("enabled", True)),
        gardien_reve_rollouts=max(0, int(raw.get("gardien_reve_rollouts", 8))),
        compute_revision_counterfactual=bool(raw.get("compute_revision_counterfactual", True)),
        max_bookmarks_per_unit=max(1, int(raw.get("max_bookmarks_per_unit", 2))),
        max_twin_groups=max(1, int(raw.get("max_twin_groups", 4))),
    )


def _pack_regime_outcome(go: GameOver, met: Mapping[str, Any]) -> list[Any]:
    return [
        int(go.score_arbres),
        round(float(go.ratio_arbres), 6),
        _CAUSE_TO_INT.get(str(go.cause_fin), 0),
        int(go.tour_fin),
        1 if bool(met.get("early_victory_achieved", False)) else 0,
        *[int(met.get(k, 0)) for k in _COMPACT_METRIC_KEYS],
    ]


def _unpack_regime_outcome(
    vec: Sequence[Any],
    *,
    regime: str,
    assise_key: str,
    assise_id: int,
    n_players: int,
    peuples: Sequence[str],
    rep_id: int,
) -> dict[str, Any]:
    d: dict[str, Any] = {
        "coordination_regime": regime,
        "assise_key": assise_key,
        "assise_id": assise_id,
        "n_players": n_players,
        "peuples": list(peuples),
        "rep_id": rep_id,
        "score_arbres": int(vec[0]),
        "ratio_arbres": float(vec[1]),
        "cause_fin": _INT_TO_CAUSE.get(int(vec[2]), CAUSE_TOUR_8),
        "tour_fin": int(vec[3]),
        "early_victory_achieved": bool(vec[4]),
    }
    for idx_k, k_name in enumerate(_COMPACT_METRIC_KEYS):
        d[k_name] = int(vec[5 + idx_k])
    return d


def run_coordination_unit_pass(
    *,
    peuples: tuple[str, ...],
    mode: int,
    reglette_profile: str,
    tile_profiles: tuple[tuple[str, str], ...],
    k_max: int,
    exp_seed: int,
    rep_start: int,
    n_games: int,
    assise_key: str,
    assise_id: int,
    coord_cfg: CoordinationStudyConfig,
    profil_piste: str,
    bonus_draw_mode: str,
    repousse_mode: str,
    charge_mode: str,
    patron_enabled: bool,
    early_end_mode: str,
    rules_preset: str,
    continue_after_early_victory: bool,
    reve_recall_rank1_only: bool,
    r7_choice_slide_or_alter: bool,
    sommeil_closing_policy: str,
) -> dict[str, Any]:
    """Exécute les quintuplés appariés (`A`, `C1_SILO`, `C1_PUBLIC`, `C2`, `B`) sur une unité Worker."""
    paired_reps: list[dict[str, Any]] = []
    cand_bookmarks: list[CoordinationBookmark] = []

    for i in range(n_games):
        rep_id = rep_start + i
        cfg = GameConfig(
            n_players=len(peuples),
            mode=mode,
            peuples=peuples,
            reglette_profile=reglette_profile,
            exp_seed=exp_seed,
            rep_id=rep_id,
            max_revision_passes=k_max,
            tile_profiles=tile_profiles,
            profil_piste=profil_piste,
            bonus_draw_mode=bonus_draw_mode,
            repousse_mode=repousse_mode,
            charge_mode=charge_mode,
            patron_enabled=patron_enabled,
            early_end_mode=early_end_mode,
            rules_preset=rules_preset,
            continue_after_early_victory=continue_after_early_victory,
            reve_recall_rank1_only=reve_recall_rank1_only,
            r7_choice_slide_or_alter=r7_choice_slide_or_alter,
            sommeil_closing_policy=sommeil_closing_policy,
        )
        bundle = run_paired_coordination_bundle(
            cfg,
            gardien_reve_rollouts=coord_cfg.gardien_reve_rollouts,
            compute_revision_counterfactual=coord_cfg.compute_revision_counterfactual,
        )
        paired_reps.append(
            {
                "rep_id": rep_id,
                **{
                    reg: _pack_regime_outcome(bundle[reg][0], bundle[reg][1])
                    for reg in COORDINATION_REGIMES
                },
            }
        )

        r_a = float(bundle[REGIME_A][0].ratio_arbres)
        r_c1p = float(bundle[REGIME_C1_PUBLIC][0].ratio_arbres)
        r_c2 = float(bundle[REGIME_C2][0].ratio_arbres)
        r_b = float(bundle[REGIME_B][0].ratio_arbres)

        def _mk_bm(
            cat: str,
            prio: float,
            _rep: int = rep_id,
            _ra: float = r_a,
            _rc1p: float = r_c1p,
            _rc2: float = r_c2,
            _rb: float = r_b,
        ) -> CoordinationBookmark:
            return CoordinationBookmark(
                category=cat,
                priority_score=prio,
                assise_id=assise_id,
                assise_key=assise_key,
                n_players=len(peuples),
                mode=mode,
                peuples=peuples,
                exp_seed=exp_seed,
                rep_id=_rep,
                reglette_profile=reglette_profile,
                profil_piste=profil_piste,
                bonus_draw_mode=bonus_draw_mode,
                repousse_mode=repousse_mode,
                charge_mode=charge_mode,
                patron_enabled=patron_enabled,
                early_end_mode=early_end_mode,
                rules_preset=rules_preset,
                continue_after_early_victory=continue_after_early_victory,
                reve_recall_rank1_only=reve_recall_rank1_only,
                r7_choice_slide_or_alter=r7_choice_slide_or_alter,
                sommeil_closing_policy=sommeil_closing_policy,
                ratio_a=_ra,
                ratio_c1_public=_rc1p,
                ratio_c2=_rc2,
                ratio_b=_rb,
            )

        if r_c2 - r_c1p >= 0.04 and r_b >= r_c2 - 0.02:
            cand_bookmarks.append(
                _mk_bm("silent_rescue_c2_over_c1pub", (r_c2 - r_c1p) + 0.25 * (r_b - r_a))
            )
        if r_a < r_c1p < r_c2 <= r_b + 1e-6:
            cand_bookmarks.append(
                _mk_bm(
                    "full_ladder_a_lt_c1pub_lt_c2_le_b",
                    (r_c2 - r_c1p) + 0.5 * (r_c1p - r_a) + 0.25 * max(0.0, r_b - r_c2),
                )
            )
        if r_b - r_c2 >= 0.05:
            cand_bookmarks.append(_mk_bm("silence_friction_b_over_c2", r_b - r_c2))
        if r_c1p - r_a >= 0.08:
            cand_bookmarks.append(_mk_bm("self_sufficiency_c1pub_over_a", r_c1p - r_a))

    top_bms = select_top_coordination_bookmarks(
        cand_bookmarks, max_groups=coord_cfg.max_bookmarks_per_unit
    )
    return {
        "config": coord_cfg.to_dict(),
        "assise_key": assise_key,
        "assise_id": assise_id,
        "n_players": len(peuples),
        "peuples": list(peuples),
        "paired_reps": paired_reps,
        "bookmarks": [b.to_dict() for b in top_bms],
    }


def summarize_coordination_study_from_db_rows(
    rows: Sequence[Mapping[str, Any]],
    *,
    top_k_circles: int = 10,
) -> dict[str, Any] | None:
    """Désérialise `coordination_study_json` depuis les lignes DuckDB `cell_table_rows` et produit
    le bilan complet `paravent_coordination_1.0` + les signets de parties-témoins jumelles."""
    flat_rows: list[dict[str, Any]] = []
    all_bookmarks: list[dict[str, Any]] = []
    cfg_dict: dict[str, Any] = {}

    for row in rows:
        raw_j = row.get("coordination_study_json")
        if not raw_j:
            continue
        payload = json.loads(raw_j) if isinstance(raw_j, str) else raw_j
        if not isinstance(payload, Mapping) or not payload.get("paired_reps"):
            continue
        if not cfg_dict and isinstance(payload.get("config"), Mapping):
            cfg_dict = dict(payload["config"])
        a_key = str(payload.get("assise_key") or row.get("assise_key") or row.get("table_id") or "")
        a_id = int(payload.get("assise_id", -1))
        n_pl = int(payload.get("n_players") or row.get("n_players") or 0)
        peuples = list(payload.get("peuples") or ())
        for pr in payload["paired_reps"]:
            rep_i = int(pr["rep_id"])
            for reg in COORDINATION_REGIMES:
                if reg in pr:
                    flat_rows.append(
                        _unpack_regime_outcome(
                            pr[reg],
                            regime=reg,
                            assise_key=a_key,
                            assise_id=a_id,
                            n_players=n_pl,
                            peuples=peuples,
                            rep_id=rep_i,
                        )
                    )
        for bm in payload.get("bookmarks") or ():
            if isinstance(bm, Mapping):
                all_bookmarks.append(dict(bm))

    if not flat_rows:
        return None

    summary = summarize_coordination_study_from_rows(flat_rows, top_k_circles=top_k_circles)
    summary["study_config"] = cfg_dict
    summary["remarkable_twin_bookmarks"] = [
        b.to_dict()
        for b in select_top_coordination_bookmarks(
            all_bookmarks, max_groups=int(cfg_dict.get("max_twin_groups", 4))
        )
    ]
    return summary


def _fmt_p(val: Any, *, signed: bool = False, digits: int = 2) -> str:
    if not isinstance(val, (int, float)) or math.isnan(val):
        return "—"
    v = float(val) * 100.0
    return f"{v:+.{digits}f} pts" if signed else f"{v:.{digits}f} %"


def _fmt_ci(lo: Any, hi: Any, *, signed: bool = False) -> str:
    if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
        return "—"
    if signed:
        return f"[{float(lo) * 100.0:+.2f}, {float(hi) * 100.0:+.2f}] pts"
    return f"[{float(lo) * 100.0:.2f}, {float(hi) * 100.0:.2f}] %"


def render_paravent_coordination_markdown_sections(digest: Mapping[str, Any]) -> list[str]:
    """Rend la section Markdown complète de l'étude de coordination sous paravent v7.4."""
    pc = digest.get("paravent_coordination")
    if not isinstance(pc, Mapping) or "global" not in pc:
        return []

    g = pc["global"]
    lines: list[str] = [
        "## 13. Défi de Coordination sous Paravent (`v7.4` — 5 régimes appariés CRN)",
        "",
        f"- **Cercles couverts** : `{g.get('n_circles', 0)}` | **Quintuplés appariés (`CRN`)** : `{g.get('n_paired_games', 0)}` (`{int(g.get('n_paired_games', 0)) * 5}` parties dédiées)",
        f"- **Audit de monotonie (`A <= C1-Public <= C2 <= B` aux marges d'IC 95 %)** : `{'CONFORME' if (g.get('monotonicity_audit') or {}).get('all_hold_within_ci95') else 'ALERTE_INVERSION'}`",
        "",
        "### A. Entonnoir global des 5 régimes (à maîtrise tactique `B2` v7.4 constante)",
        "",
        "| Régime | Survie moyenne | IC 95 % principal | Portée IC | `CVaR 20 %` | Effondrement | Fin Tour 8 | Fin Éveil | Fin Sommeil |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|",
    ]

    for reg in COORDINATION_REGIMES:
        rv = (g.get("regimes") or {}).get(reg)
        if not isinstance(rv, Mapping):
            continue
        if "survival" in rv and isinstance(rv["survival"], Mapping):
            sv = rv["survival"]
            m_s = sv.get("mean")
            ci_s = _fmt_ci(sv.get("ci95_low"), sv.get("ci95_high"))
            sc_s = str(sv.get("primary_uncertainty_scope", ""))
            cv20 = rv.get("cvar20_survival")
        else:
            m_s = rv.get("mean_survival")
            ci_pair = rv.get("ci95") or [None, None]
            ci_s = _fmt_ci(ci_pair[0], ci_pair[1])
            sc_s = str(rv.get("scope", ""))
            cv20 = rv.get("cvar20")
        ends = rv.get("endings") or {}
        lines.append(
            f"| `{COORDINATION_REGIME_SHORT[reg]}` | {_fmt_p(m_s)} | {ci_s} | `{sc_s}` | "
            f"{_fmt_p(cv20)} | {_fmt_p(rv.get('collapse_rate'))} | "
            f"{_fmt_p(ends.get('tour_8_rate'), digits=1)} | {_fmt_p(ends.get('eveil_rate'), digits=1)} | "
            f"{_fmt_p(ends.get('sommeil_rate'), digits=1)} |"
        )
    lines.append("")

    lines.extend(
        [
            "### B. Écarts appariés clés & Taux de résolution silencieuse",
            "",
            "| Contraste | Écart moyen | IC 95 % Inter-cercles (`CR1`) | IC 95 % Intra-cercle (graines) | `Δ CVaR 20 %` |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for c_key, _r_hi, _r_lo, c_desc in COORDINATION_CONTRAST_SPECS:
        cv = (g.get("paired_contrasts") or {}).get(c_key)
        if not isinstance(cv, Mapping):
            continue
        if "delta_survival" in cv and isinstance(cv["delta_survival"], Mapping):
            ds = cv["delta_survival"]
            m_d = ds.get("mean")
            ic_inter = _fmt_ci(
                (ds.get("inter_circle") or {}).get("ci95_low"),
                (ds.get("inter_circle") or {}).get("ci95_high"),
                signed=True,
            )
            ic_intra = _fmt_ci(
                (ds.get("intra_circle_paired_seeds") or {}).get("ci95_low"),
                (ds.get("intra_circle_paired_seeds") or {}).get("ci95_high"),
                signed=True,
            )
            d_cvar = cv.get("delta_cvar20_survival")
        else:
            m_d = cv.get("mean_delta")
            i_p = cv.get("inter_ci95") or [None, None]
            w_p = cv.get("intra_ci95") or [None, None]
            ic_inter = _fmt_ci(i_p[0], i_p[1], signed=True)
            ic_intra = _fmt_ci(w_p[0], w_p[1], signed=True)
            d_cvar = cv.get("delta_cvar20")
        lines.append(
            f"| {c_desc} | **{_fmt_p(m_d, signed=True)}** | {ic_inter} | {ic_intra} | {_fmt_p(d_cvar, signed=True)} |"
        )
    lines.append("")

    sr = g.get("silent_resolution_rates") or {}
    for sr_k in ("vs_c1_public_gap", "vs_total_paravent_gap"):
        s_obj = sr.get(sr_k)
        if not isinstance(s_obj, Mapping):
            continue
        if s_obj.get("guard_triggered"):
            lines.append(
                f"- **{s_obj.get('label')}** : `NON_INTERPRÉTABLE` (`{s_obj.get('status')}`, dénominateur = `{_fmt_p(s_obj.get('denominator_mean'), signed=True)}` < seuil `{_fmt_p(s_obj.get('guard_threshold'))}`)."
            )
        else:
            ci_sr = (
                f" (`IC 95 % [{float(s_obj['ci95_low']) * 100.0:.1f} %, {float(s_obj['ci95_high']) * 100.0:.1f} %]`)"
                if isinstance(s_obj.get("ci95_low"), (int, float))
                and isinstance(s_obj.get("ci95_high"), (int, float))
                else ""
            )
            lines.append(
                f"- **{s_obj.get('label')}** : **`{s_obj.get('value_pct'):.1f} %`**{ci_sr} (`statut = {s_obj.get('status')}`)."
            )
    lines.append("")

    # C. Ventilation par nombre de joueurs (séparation explicite inter vs intra sur 6J = 1 cercle)
    by_np = pc.get("by_n_players") or {}
    if by_np:
        lines.extend(
            [
                "### C. Ventilation par nombre de joueurs (`3J` à `6J` — séparation Inter-cercles vs Intra-cercle)",
                "",
                "| Taille | Cercles | Quintuplés | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % Inter (`CR1`) | IC 95 % Intra (graines) | Résol. silencieuse pure |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for np_k in ("3J", "4J", "5J", "6J"):
            st_n = by_np.get(np_k)
            if not isinstance(st_n, Mapping):
                continue
            regs_n = st_n.get("regimes") or {}

            def _get_m(r_code: str, rmap: Mapping[str, Any] = regs_n) -> Any:
                ro = rmap.get(r_code) or {}
                return (ro.get("survival") or {}).get("mean") if "survival" in ro else ro.get("mean_survival")

            c_pure = (st_n.get("paired_contrasts") or {}).get("C2_minus_C1_PUBLIC") or {}
            if "delta_survival" in c_pure:
                ds_n = c_pure["delta_survival"]
                m_pure = ds_n.get("mean")
                ic_in_n = _fmt_ci(
                    (ds_n.get("inter_circle") or {}).get("ci95_low"),
                    (ds_n.get("inter_circle") or {}).get("ci95_high"),
                    signed=True,
                )
                ic_wi_n = _fmt_ci(
                    (ds_n.get("intra_circle_paired_seeds") or {}).get("ci95_low"),
                    (ds_n.get("intra_circle_paired_seeds") or {}).get("ci95_high"),
                    signed=True,
                )
            else:
                m_pure = c_pure.get("mean_delta")
                ip = c_pure.get("inter_ci95") or [None, None]
                wp = c_pure.get("intra_ci95") or [None, None]
                ic_in_n = _fmt_ci(ip[0], ip[1], signed=True)
                ic_wi_n = _fmt_ci(wp[0], wp[1], signed=True)
            sr_n = ((st_n.get("silent_resolution_rates") or {}).get("vs_c1_public_gap") or {})
            sr_txt = (
                "Garde-fou (~0)"
                if sr_n.get("guard_triggered")
                else (f"{float(sr_n['value_pct']):.1f} %" if sr_n.get("value_pct") is not None else "—")
            )
            lines.append(
                f"| `{np_k}` | {st_n.get('n_circles', 0)} | {st_n.get('n_paired_games', 0)} | "
                f"{_fmt_p(_get_m(REGIME_A))} | {_fmt_p(_get_m(REGIME_C1_PUBLIC))} | "
                f"{_fmt_p(_get_m(REGIME_C2))} | {_fmt_p(_get_m(REGIME_B))} | "
                f"**{_fmt_p(m_pure, signed=True)}** | {ic_in_n} | {ic_wi_n} | {sr_txt} |"
            )
        lines.append("")

    # D. Ventilation par présence de Peuple & Top/Flop cercles
    by_p = pc.get("by_peuple_presence") or {}
    if by_p:
        lines.extend(
            [
                "### D. Ventilation par présence de chaque Peuple (`M, R, H, E, I, O`)",
                "",
                "| Peuple | Cercles présents | Survie `C2` | Poids total `B - A` | Autosuffisance `C1-Pub - A` | Coord. pure `C2 - C1-Pub` | Effet `3J-5J` (Présent − Absent) sur `C2 - C1-Pub` |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for pk in ("M", "R", "H", "E", "I", "O"):
            pv = by_p.get(pk)
            if not isinstance(pv, Mapping):
                continue
            if "present" in pv and isinstance(pv["present"], Mapping):
                pr = pv["present"]
                nc_p = pr.get("n_circles", 0)
                m_c2 = ((pr["regimes"][REGIME_C2].get("survival") or {}).get("mean"))
                ba_m = pr["paired_contrasts"]["B_minus_A"]["delta_survival"]["mean"]
                sf_m = pr["paired_contrasts"]["C1_PUBLIC_minus_A"]["delta_survival"]["mean"]
                cp_m = pr["paired_contrasts"]["C2_minus_C1_PUBLIC"]["delta_survival"]["mean"]
            else:
                nc_p = pv.get("n_circles_present", 0)
                m_c2 = pv.get("mean_C2")
                ba_m = pv.get("B_minus_A")
                sf_m = pv.get("C1_PUBLIC_minus_A")
                cp_m = pv.get("C2_minus_C1_PUBLIC")
            std_eff = (pv.get("size_standardized_3_5j_effect") or {}).get(
                "delta_pure_coordination_present_minus_absent"
            )
            lines.append(
                f"| `{pk}` | {nc_p} | {_fmt_p(m_c2)} | {_fmt_p(ba_m, signed=True)} | "
                f"{_fmt_p(sf_m, signed=True)} | **{_fmt_p(cp_m, signed=True)}** | {_fmt_p(std_eff, signed=True)} |"
            )
        lines.append("")

    rk = pc.get("circle_ranking_c2_minus_c1_public") or {}
    top_c = rk.get("top_highest_coordination_gain") or []
    bot_c = rk.get("bottom_lowest_coordination_gain") or []
    if top_c:
        lines.extend(
            [
                "### E. Cercles aux plus forts et plus faibles gains de coordination (`C2 - C1-Public`, IC 95 % intra-cercle)",
                "",
                "| Rang | Assise | `N` | `A` | `C1-Public` | `C2` | `B` | `C2 - C1-Public` | IC 95 % intra-cercle |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for tag, seq_c in (("TOP", top_c[:5]), ("FLOP", bot_c[:5])):
            for idx_c, cr in enumerate(seq_c, start=1):
                ci_c = cr.get("C2_minus_C1_PUBLIC_intra_ci95") or [None, None]
                lines.append(
                    f"| `{tag} #{idx_c}` | `{cr['assise_key']}` | {cr['n_players']} | "
                    f"{_fmt_p(cr['mean_A'])} | {_fmt_p(cr['mean_C1_PUBLIC'])} | "
                    f"{_fmt_p(cr['mean_C2'])} | {_fmt_p(cr['mean_B'])} | "
                    f"**{_fmt_p(cr['C2_minus_C1_PUBLIC'], signed=True)}** | {_fmt_ci(ci_c[0], ci_c[1], signed=True)} |"
                )
        lines.append("")

    # F. Observables causaux sur le plateau
    lines.extend(
        [
            "### F. Observables causaux sur le plateau (expliquer le *pourquoi* des scores)",
            "",
            "| Régime | Interdép. asym. stricte (/tour) | Entraide pré-3.2 (/menace) | Entraide pré-3.2 pivotale | Entraide totale (/menace) | Réajustement `2.2` (/pion) | Arbres coupés / partie | Démontages Patron / partie | Gain contrefactuel révision (arbres / partie) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for reg in COORDINATION_REGIMES:
        rv = (g.get("regimes") or {}).get(reg) or {}
        caus = rv.get("causal") or {}
        asym_o = caus.get("asymmetric_interdependence") or {}
        ch_o = caus.get("cross_help") or {}
        rf_o = caus.get("reflexion_to_definitif") or {}
        lines.append(
            f"| `{COORDINATION_REGIME_SHORT[reg]}` | "
            f"{_fmt_p(asym_o.get('strict_turn_rate'), digits=1)} | "
            f"**{_fmt_p(ch_o.get('pre_reveal_cross_cover_per_threat'), digits=1)}** | "
            f"{_fmt_p(ch_o.get('pre_reveal_pivotal_per_threat'), digits=1)} | "
            f"{_fmt_p(ch_o.get('total_cross_help_per_threat'), digits=1)} | "
            f"{_fmt_p(rf_o.get('seat_readjustment_rate'), digits=1)} | "
            f"{float(rf_o.get('mean_trees_cut_per_game', 0.0)):.2f} | "
            f"{float(rf_o.get('mean_patron_dismantled_per_game', 0.0)):.2f} | "
            f"{float(rf_o.get('counterfactual_trees_saved_per_game', 0.0)):+.2f} |"
        )
    lines.append("")

    # G. Vignettes de parties-témoins jumelles
    tw = digest.get("twin_coordination_traces") or pc.get("twin_comparative_replays") or {}
    vigs = tw.get("twin_vignettes") or tw.get("vignettes") or []
    if vigs:
        lines.extend(
            [
                "### G. Rejeu comparatif de parties-témoins jumelles (`A`, `C1-Public`, `C2`, `B`)",
                "",
                f"- **Fichier JSONL `human_trace_1.0`** : `{tw.get('path', '')}` (`{tw.get('n_decisions', 0)}` décisions exportées)",
                "",
            ]
        )
        for vig in vigs[:3]:
            outs = vig.get("outcomes") or {}
            ct = vig.get("critical_turn_comparison") or {}
            lines.append(
                f"#### Tirage jumeau `{vig.get('twin_group_id')}` (`{vig.get('assise_key')}`, `rep={vig.get('rep_id')}`, catégorie `{vig.get('category')}`)"
            )
            lines.append(
                "- **Survie finale sur ce même tirage** : "
                + " · ".join(
                    f"`{COORDINATION_REGIME_SHORT[r]}` = {_fmt_p((outs.get(r) or {}).get('ratio_arbres'))} (`{(outs.get(r) or {}).get('score_arbres')} arbres`)"
                    for r in TWIN_TRACE_REGIMES
                    if r in outs
                )
            )
            if ct:
                lines.append(
                    f"- **Tour critique divergent `T{ct.get('tour')}` — Paravents cachés identiques à l'entrée de `2.1`** : "
                    + " ; ".join(str(x) for x in (ct.get("shared_paravents_at_2_1") or ()))
                )
                lines.append("")
                lines.append("| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif | Arbres coupés `T` | Démontages Patron `T` |")
                lines.append("|---|---|---|---|---:|---:|")
                by_r = ct.get("by_regime") or {}
                for r in TWIN_TRACE_REGIMES:
                    rr = by_r.get(r) or {}
                    lines.append(
                        f"| `{COORDINATION_REGIME_SHORT[r]}` | {', '.join(rr.get('def1') or ())} | "
                        f"{', '.join(rr.get('def2_reflexion') or ())} | "
                        f"{', '.join(rr.get('def2_definitif') or ())} | "
                        f"{rr.get('trees_cut', 0)} | {rr.get('patron_dismantled', 0)} |"
                    )
                lines.append("")

    return lines


