"""Économie unifiée de B2 v7.0 en monnaie unique « arbres marginalement sauvés » (100 % stdlib PyPy 3.11).

Toutes les constantes d'équilibrage de B2 sont centralisées dans `B2Weights` (< 100 paramètres nommés),
exprimées en équivalent-arbres (`1.0` = 1 arbre marginalement sauvé).
La conversion vers l'échelle centi-arbres (`TREE_SCORE_UNIT = 100.0`) assure la compatibilité exacte
avec les seuils de révision (`epsilon_base = 24.0` = 0,24 arbre) et le harnais existant.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, ClassVar

from bots.belief_and_ticks import (
    BeliefSummary,
    any_tile_text_active,
    extract_open_pre_reveal_attacks,
    is_r7_active_at_rank_obs,
    is_r8_charge_at_rank_obs,
    is_tile_text_active,
    resolve_tactique_targets_obs,
)
from engine.state import (
    BONUS_DRAW_1D6,
    BONUS_DRAW_NONE,
    BONUS_SEAT,
    CARD_ECAILLE,
    CARD_PATRON,
    CARD_SABOTAGE,
    DEPOT_CAP,
    EARLY_END_V7_3,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    LISIERE_UNCONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PIEGE_ACTIF,
    REPOUSSE_MODE_PAID_2DEF,
    SOMMEIL_CLOSING_ASAP,
    SOMMEIL_CLOSING_MAX_TREES,
    STEP_3_2_REVEAL,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    VIGIE_KIND_RAY,
    GameConfig,
    PlayerObservation,
    ignores_blue_in_charge_mode,
    is_eveil_rooted_mode,
    is_reve_code,
    is_systematic_charge_mode,
    is_tactique_charge,
    is_tactique_code,
    is_v7_4_early_end_mode,
    machine_card_code,
    machine_threat_key_3_2,
    resolve_reve_rank_cancellations,
    unpack_machine_card,
)

__all__ = (
    "ALL_ACTIVE_RESOURCES",
    "DEFAULT_B2_WEIGHTS",
    "TREE_SCORE_UNIT",
    "B2Weights",
    "EconomieNode",
    "ForestMarginalBreakdown",
    "any_tile_text_active",
    "compute_b2_resource_and_trigger_values_trees",
    "estimate_expected_gardien_triggers",
    "evaluate_forest_marginal_breakdown",
    "get_economie_catalog",
    "is_own_hand_covered",
    "is_tile_text_active",
    "score_depot_marginal_trees",
    "score_forest_marginal_trees",
    "score_lisiere_marginal_trees",
    "score_reve_marginal_trees",
    "score_target_b2_trees",
    "score_tile_construction_trees",
    "score_tile_recall_trees",
)

# 1.0 arbre marginalement sauvé == 100.0 centi-arbres sur l'échelle de révision
TREE_SCORE_UNIT: float = 100.0

ALL_ACTIVE_RESOURCES: tuple[str, ...] = (
    "RES_INSECTE",
    "RES_PIEGE",
    "RES_DEFENSEUR",
    "RES_JETON_BLEU",
    "RES_JETON_ROUGE",
    "RES_SEUIL_PARADE",
    "RES_DILUTION_SABOTAGE",
    "RES_SOUCHE",
    "RES_ARBRE",
    "RES_POSITION_MACHINE",
    "RES_POSITION_PISTE",
)

_MIN_2D6_PROBS: tuple[float, ...] = (
    11.0 / 36.0,
    9.0 / 36.0,
    7.0 / 36.0,
    5.0 / 36.0,
    3.0 / 36.0,
    1.0 / 36.0,
)
_UNIFORM_1D6_PROBS: tuple[float, ...] = (1.0 / 6.0,) * 6
_MAX_2D6_PROBS: tuple[float, ...] = (
    1.0 / 36.0,
    3.0 / 36.0,
    5.0 / 36.0,
    7.0 / 36.0,
    9.0 / 36.0,
    11.0 / 36.0,
)

_V7_TOKEN_TO_RES: dict[str, str] = {
    "ARBRE": "RES_ARBRE",
    "ROUTE": "RES_ARBRE",
    "SOUCHE": "RES_SOUCHE",
    "DEFENSEUR": "RES_DEFENSEUR",
    "DEFENSEUR_DEBOUT": "RES_DEFENSEUR",
    "DEFENSEUR_COUCHE": "RES_DEFENSEUR",
    "DEFENSEUR_REDEPLOYE": "RES_DEFENSEUR",
    "DEFENSEUR_ATTENTE": "RES_DEFENSEUR",
    "POSTURE": "RES_DEFENSEUR",
    "PIEGE": "RES_PIEGE",
    "CROC": "RES_PIEGE",
    "INSECTE": "RES_INSECTE",
    "INSECTE_RANG": "RES_INSECTE",
    "NID": "RES_INSECTE",
    "BLEU": "RES_JETON_BLEU",
    "JETON_BLEU": "RES_JETON_BLEU",
    "REFROIDIR": "RES_JETON_BLEU",
    "ROUGE": "RES_JETON_ROUGE",
    "JETON_ROUGE": "RES_JETON_ROUGE",
    "SEUIL": "RES_SEUIL_PARADE",
    "PARADE": "RES_SEUIL_PARADE",
    "TAMBOUR": "RES_SEUIL_PARADE",
    "DUEL": "RES_SEUIL_PARADE",
    "TERRITOIRE": "RES_SEUIL_PARADE",
    "SABOTAGE": "RES_DILUTION_SABOTAGE",
    "ECAILLE": "RES_DILUTION_SABOTAGE",
    "DEPOT": "RES_DILUTION_SABOTAGE",
    "RECUL": "RES_POSITION_MACHINE",
    "RATISSAGE": "RES_POSITION_MACHINE",
    "ALTERATION": "RES_POSITION_MACHINE",
    "ALTEREE": "RES_POSITION_MACHINE",
    "DE_ECARTE": "RES_POSITION_MACHINE",
    "ETOUFFEMENT": "RES_POSITION_PISTE",
    "GLISSEMENT": "RES_POSITION_PISTE",
    "RANG_REVE": "RES_POSITION_PISTE",
    "POSITION_REVE": "RES_POSITION_PISTE",
    "RANG_MACHINE": "RES_POSITION_PISTE",
    "CHANT": "RES_POSITION_PISTE",
    "VIGIE": "RES_POSITION_PISTE",
    "GARDIEN": "RES_POSITION_PISTE",
    "ALERTE": f"TRIG_{TRIG_ALERTE}",
    "ICONE_SABOTAGE": f"TRIG_{TRIG_SABOTAGE}",
    "ICONE_REVE": f"TRIG_{TRIG_REVE}",
    "ICONE_INSECTE": f"TRIG_{TRIG_INSECTE}",
    "ICONE_PIEGEAGE": f"TRIG_{TRIG_PIEGEAGE}",
    "ICONE_PARADE": f"TRIG_{TRIG_PARADE}",
    "ICONE_ALERTE": f"TRIG_{TRIG_ALERTE}",
}


@dataclass(frozen=True, slots=True)
class B2Weights:
    """Jeu unique et centralisé des constantes de B2 v7.0/v7.2 (< 100 paramètres), en équivalent-arbres."""

    # --- 1. Forêt, combat discret, Piège d'accalmie & Éveil (17 paramètres) ---
    forest_base_trees: float = 0.25
    forest_trapped_base_trees: float = 0.15
    route_penalty_trees: float = 1.15
    charge_penalty_early: float = 1.25
    charge_penalty_mid: float = 0.95
    charge_penalty_late: float = 0.45
    insect_saved_trees: float = 0.35
    souche_saved_trees: float = 0.12
    own_ray_trees: float = 0.15
    nid_base_trees: float = 1.65
    coop_gap2_share: float = 0.68
    coop_gap2_held_share: float = 0.50
    coop_gap3_share: float = 0.32
    held_completion_bonus: float = 0.30
    accalmie_complete_trees: float = 0.95
    accalmie_stage_trees: float = 0.20
    eveil_zero_breach_mult: float = 2.35

    # --- 2. Économie des ressources & déclencheurs Piste-horloge (15 paramètres) ---
    res_arbre_w: float = 1.00
    res_souche_w: float = 0.12
    res_defenseur_w: float = 0.48
    res_piege_w: float = 0.72
    res_insecte_w: float = 0.35
    res_seuil_w: float = 0.45
    res_bleu_w: float = 0.48
    res_rouge_w: float = 0.55
    res_pos_mach_w: float = 0.48
    res_pos_piste_w: float = 0.52
    sabotage_turn1_trees: float = 1.85
    sabotage_decay_exp: float = 1.15
    trig_open_trees: float = 0.32
    trig_chain_share: float = 0.28
    econ_output_share: float = 0.22

    # --- 3. Construction & Rappel de Lisières (13 paramètres) ---
    lisiere_complete_base: float = 1.65
    lisiere_complete_mult: float = 0.65
    lisiere_solo_held_base: float = 0.40
    lisiere_open_covered_base: float = 1.25
    lisiere_open_default_base: float = 0.48
    lisiere_reve_struct: float = 0.98
    lisiere_croissance_struct: float = 0.85
    lisiere_gardien_eveil_struct: float = 0.95
    lisiere_gardien_mode4_struct: float = 0.72
    recall_complete_base: float = 0.55
    recall_open_covered_base: float = 0.52
    recall_open_default_base: float = 0.18
    recall_solo_held_base: float = 0.20

    # --- 4. Dépôt de Sabotage (6 paramètres) ---
    depot_complete_base: float = 1.55
    depot_open_covered_base: float = 1.05
    depot_open_default_base: float = 0.38
    depot_solo_held_base: float = 0.32
    depot_3j_bonus: float = 0.72
    depot_insect_partner_bonus: float = 0.35

    # --- 5. Activation de Rêves (9 paramètres) ---
    reve_base_trees: float = 0.85
    reve_advance_trees: float = 0.48
    reve_piege_saved_trees: float = 0.35
    reve_trig_trees: float = 0.42
    reve_flex_21_trees: float = 0.42
    reve_chant_glide_trees: float = 0.55
    reve_speculative_trees: float = 1.45
    reve_ally_decay: float = 0.85
    reve_r7_recul_penalty: float = 0.25

    def charge_penalty_for_tour(self, tour: int) -> float:
        if tour <= 2:
            return self.charge_penalty_early
        if tour <= 4:
            return self.charge_penalty_mid
        if tour <= 6:
            return self.charge_penalty_late
        if tour == 7:
            return 0.25 * self.charge_penalty_late
        return 0.0

    def sabotage_value_for_tour(self, tour: int) -> float:
        if tour >= 8:
            return 0.0
        frac = max(0.0, float(8 - tour) / 7.0)
        return self.sabotage_turn1_trees * (frac**self.sabotage_decay_exp)

    @classmethod
    def param_count(cls) -> int:
        return len(fields(cls))


assert B2Weights.param_count() < 100, f"B2Weights dépasse 100 paramètres : {B2Weights.param_count()}"

DEFAULT_B2_WEIGHTS: B2Weights = B2Weights()


@dataclass(frozen=True, slots=True)
class EconomieNode:
    """Nœud immuable du graphe orienté `economie_bot` extrait de `contracts/tiles_canon_v7_0.json`."""

    slot_id: str
    profile: str
    famille: str
    peuple_origine: str
    role: str
    portee: str
    is_law: bool
    cablage: tuple[int, ...]
    inputs_requis: tuple[str, ...]
    outputs_produits: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ForestMarginalBreakdown:
    """Décomposition transparente en équivalent-arbres d'une pose Forêt sur `(r, p)`."""

    immediate_trees_saved: float
    route_avoided_trees: float
    charge_denied_trees: float
    insect_saved_trees: float
    souche_saved_trees: float
    trigger_trees: float
    coop_staging_trees: float
    nid_trees: float
    total_trees: float


class _EconomieCache:
    catalog: ClassVar[dict[tuple[str, str], EconomieNode] | None] = None
    last_obs: ClassVar[PlayerObservation | None] = None
    last_cfg: ClassVar[GameConfig | None] = None
    last_weights: ClassVar[B2Weights | None] = None
    last_res: ClassVar[dict[str, float]] = {}
    last_trigs: ClassVar[tuple[float, ...]] = ()


def _build_economie_node_from_tile_meta(slot_id: str, t_val: dict[str, Any]) -> EconomieNode:
    fam = str(t_val.get("famille", ""))
    orig = str(t_val.get("origine") or t_val.get("peuple_origine") or "")
    nature = str(t_val.get("nature", "")).upper()
    is_law = nature == "LOI_PASSIVE"
    roles = t_val.get("roles_portes") or t_val.get("role_porte") or []
    role = str(roles[0]) if roles else "ACTION"
    cab = GARDIEN_ALLOWED_ICONS.get(slot_id, ())
    ins_mapped: list[str] = []
    for tok in t_val.get("entrees", ()):
        m = _V7_TOKEN_TO_RES.get(str(tok).upper())
        if m and m not in ins_mapped:
            ins_mapped.append(m)
    outs_mapped: list[str] = []
    for tok in t_val.get("sorties", ()):
        m = _V7_TOKEN_TO_RES.get(str(tok).upper())
        if m and m not in outs_mapped:
            outs_mapped.append(m)
    for trig_tok in t_val.get("declencheurs_amorces", ()):
        tok_s = str(trig_tok).upper().removeprefix("ICONE_")
        m = _V7_TOKEN_TO_RES.get(tok_s)
        if m and m not in outs_mapped:
            outs_mapped.append(m)
    if t_val.get("verso_repousse"):
        if "RES_SOUCHE" not in ins_mapped:
            ins_mapped.append("RES_SOUCHE")
        if "RES_ARBRE" not in outs_mapped:
            outs_mapped.append("RES_ARBRE")
    return EconomieNode(
        slot_id=slot_id,
        profile="A",
        famille=fam,
        peuple_origine=orig,
        role=role,
        portee="TABLE",
        is_law=is_law,
        cablage=cab,
        inputs_requis=tuple(ins_mapped),
        outputs_produits=tuple(outs_mapped),
    )


def load_economie_catalog_from_sources(
    *,
    v7_canon_path: Path | None = None,
    spec_bundle_path: Path | None = None,
) -> dict[tuple[str, str], EconomieNode]:
    """Charge le graphe `economie_bot` depuis `tiles_canon_v7_0.json` ou le repli Docker `spec_bundle_v6_0.json`."""
    root_dir = Path(__file__).resolve().parent.parent
    c_path = v7_canon_path if v7_canon_path is not None else (root_dir / "contracts" / "tiles_canon_v7_0.json")
    b_path = spec_bundle_path if spec_bundle_path is not None else (root_dir / "data" / "spec_bundle_v6_0.json")
    nodes: dict[tuple[str, str], EconomieNode] = {}

    if c_path.is_file():
        raw = json.loads(c_path.read_text(encoding="utf-8"))
        for slot_id, t_val in raw.get("tuiles_ciblees", {}).items():
            if isinstance(t_val, dict):
                nodes[(slot_id, "A")] = _build_economie_node_from_tile_meta(str(slot_id), t_val)
        return nodes

    if b_path.is_file():
        raw_b = json.loads(b_path.read_text(encoding="utf-8"))
        for slot_id, slot_obj in raw_b.get("catalogue_tuiles", {}).items():
            if not isinstance(slot_obj, dict):
                continue
            prof_a = (slot_obj.get("profils") or {}).get("A") or {}
            merged = dict(prof_a)
            merged.setdefault("famille", slot_obj.get("famille", ""))
            merged.setdefault("origine", slot_obj.get("origine") or slot_obj.get("peuple_origine") or "")
            merged.setdefault("verso_repousse", slot_obj.get("verso_repousse"))
            nodes[(str(slot_id), "A")] = _build_economie_node_from_tile_meta(str(slot_id), merged)
    return nodes


def get_economie_catalog() -> dict[tuple[str, str], EconomieNode]:
    """Charge une seule fois le graphe orienté `economie_bot` (local ou worker Docker PyPy)."""
    if _EconomieCache.catalog is not None:
        return _EconomieCache.catalog
    _EconomieCache.catalog = load_economie_catalog_from_sources()
    return _EconomieCache.catalog


def _lookup_econ_node(
    econ: dict[tuple[str, str], EconomieNode], tile_id: str, prof: str | None
) -> EconomieNode | None:
    if prof is None:
        return None
    node = econ.get((tile_id, prof))
    if node is not None:
        return node
    return econ.get((tile_id, "A"))


def _next_non_razed_obs(obs: PlayerObservation, p_max: int, ray: int, from_p: int) -> int | None:
    for p_c in range(from_p + 1, p_max + 1):
        if not obs.is_route(ray, p_c):
            return p_c
    return None


def compute_b2_resource_and_trigger_values_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> tuple[dict[str, float], tuple[float, ...]]:
    """Calcule les valeurs marginales en équivalent-arbres des 11 `RES_*` actifs et de `TRIG_1..6`."""
    _ = belief
    if (
        _EconomieCache.last_obs is obs
        and _EconomieCache.last_cfg is cfg
        and _EconomieCache.last_weights is weights
    ):
        return _EconomieCache.last_res, _EconomieCache.last_trigs

    n = obs.n_players
    p_max = cfg.p_max
    tour = obs.tour
    machines = obs.machines
    gardiens = obs.piste_gardiens

    fragile_parcels = 0
    total_insects = 0
    total_rouges = 0
    for r in range(n):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            m_obs = machines[r * 2 + mt]
            if m_obs.status != MACHINE_STATUS_RETIRED and m_obs.position > 0:
                total_rouges += m_obs.rouges
        for p in range(1, p_max + 1):
            if obs.is_route(r, p):
                continue
            arb = obs.parcel_arbres(r, p)
            total_insects += obs.parcel_insectes(r, p)
            if arb <= 1:
                fragile_parcels += 1

    frag_scale = 0.04 * fragile_parcels
    total_reves_cfg = cfg.total_reves_partie
    active_reves_ranks = [
        r_idx + 1
        for r_idx in range(TRACK_LEN)
        if is_reve_code(obs.tactique_code_bugs(r_idx)[0])
        and is_tile_text_active(cfg, obs.piste_tactiques[r_idx].tile_id)
    ]
    active_reves_in_head = sum(1 for rk in active_reves_ranks if rk <= total_reves_cfg)

    if obs.post_early_victory:
        reve_push_mult = 1.0
    elif total_reves_cfg > 0 and len(active_reves_ranks) >= total_reves_cfg:
        reve_push_mult = 1.65 if active_reves_in_head >= total_reves_cfg - 1 else 1.35
    elif total_reves_cfg > 0 and len(active_reves_ranks) > 0:
        reve_push_mult = 1.20
    else:
        reve_push_mult = 1.0

    sys_chg = is_systematic_charge_mode(cfg.charge_mode)
    ignore_blue_chg = ignores_blue_in_charge_mode(cfg.charge_mode)
    bleu_base = weights.res_bleu_w + (0.18 if tour <= 6 else 0.06)
    if ignore_blue_chg and tour <= 4:
        bleu_base *= 0.78

    res_val: dict[str, float] = {
        "RES_ARBRE": weights.res_arbre_w + frag_scale,
        "RES_SOUCHE": weights.res_souche_w,
        "RES_DEFENSEUR": weights.res_defenseur_w + 0.5 * frag_scale,
        "RES_PIEGE": weights.res_piege_w + 0.04 * total_rouges,
        "RES_INSECTE": weights.res_insecte_w * (1.15 if total_insects < 2 * n else 0.78),
        "RES_SEUIL_PARADE": weights.res_seuil_w + 0.5 * frag_scale,
        "RES_JETON_BLEU": bleu_base,
        "RES_JETON_ROUGE": (
            weights.res_rouge_w
            + 0.06 * max(0, 8 - tour)
            + ((0.16 if tour <= 5 else 0.06) if sys_chg else 0.0)
        ),
        "RES_DILUTION_SABOTAGE": (
            weights.sabotage_value_for_tour(tour)
            + ((0.22 if tour <= 5 else 0.08) if sys_chg else 0.0)
        ),
        "RES_POSITION_MACHINE": weights.res_pos_mach_w + 0.5 * frag_scale,
        "RES_POSITION_PISTE": weights.res_pos_piste_w * reve_push_mult,
    }

    trig_val = [0.08] * (TRACK_LEN + 1)
    if obs.mode >= 2:
        has_any_text = any_tile_text_active(cfg)
        econ = get_economie_catalog() if has_any_text else None
        for c in range(1, TRACK_LEN + 1):
            g_slot = gardiens[c - 1]
            if g_slot.gardien_num > 0 and (not g_slot.tilted) and g_slot.tile_id is not None:
                g_text_active = is_tile_text_active(cfg, g_slot.tile_id)
                v_open = weights.trig_open_trees
                if econ is not None and g_text_active:
                    node = _lookup_econ_node(econ, g_slot.tile_id, cfg.profile_for_slot(g_slot.tile_id))
                    if node is not None:
                        v_open += sum(
                            res_val.get(out_tok, 0.18) * weights.econ_output_share
                            for out_tok in node.outputs_produits
                        )
                        if (
                            sys_chg
                            and c in (TRIG_PARADE, TRIG_PIEGEAGE)
                            and "RES_JETON_BLEU" in node.outputs_produits
                        ):
                            v_open += 0.18
                trig_val[c] = v_open

        if econ is not None:
            for c in range(1, TRACK_LEN + 1):
                g_slot = gardiens[c - 1]
                if g_slot.tile_id is not None and not g_slot.tilted:
                    node = _lookup_econ_node(econ, g_slot.tile_id, cfg.profile_for_slot(g_slot.tile_id))
                    if node is not None:
                        for out_tok in node.outputs_produits:
                            if out_tok.startswith("TRIG_"):
                                t_idx = int(out_tok[5:])
                                if t_idx != c and 1 <= t_idx <= TRACK_LEN:
                                    trig_val[c] += weights.trig_chain_share * trig_val[t_idx]

    trigs_tuple = tuple(trig_val[1:])
    _EconomieCache.last_obs = obs
    _EconomieCache.last_cfg = cfg
    _EconomieCache.last_weights = weights
    _EconomieCache.last_res = res_val
    _EconomieCache.last_trigs = trigs_tuple
    return res_val, trigs_tuple


# ---------------------------------------------------------------------------
# Phase isolée Forêt : évaluateur exact par scénarios discrets de frappes
# ---------------------------------------------------------------------------


def _machine_discrete_strike_dist(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    ray: int,
    m_type: int,
    target_p: int,
    *,
    infer_ally_signals: bool = True,
    ignore_own_hand: bool = False,
) -> tuple[tuple[int, bool, float], ...]:
    """Distribution discrète des frappes `(seuil, is_charge, prob)` de `(ray, m_type)` sur `(ray, target_p)`."""
    pos, st = obs.machine_pos_status(ray, m_type)
    if st == MACHINE_STATUS_RETIRED or pos <= 0 or obs.is_route(ray, target_p):
        return ()

    base_seuil = cfg.seuil_base_parcel(target_p)
    eff_red = obs.machine_effective_rouges(ray, m_type)
    bleus = obs.machines[ray * 2 + m_type].bleus

    if st == MACHINE_STATUS_RATISSAGE:
        if pos != target_p:
            return ()
        s_rat = max(1, base_seuil + eff_red - bleus)
        return ((s_rat, False, 1.0),)

    card_code = machine_card_code(ray, m_type)
    n = obs.n_players
    own_seat = obs.observer_seat

    # Paravents ouverts avant 3.2 (Régime B / B2_OPEN) : loi exacte incluant Altérations, Patron Cas A et BONUS_SEAT
    if obs.paravents_ouverts and obs.step < STEP_3_2_REVEAL:
        if obs.machine_has_alteration(ray, m_type) or obs.machine_is_etouffee(ray, m_type):
            return ()
        open_pre = extract_open_pre_reveal_attacks(obs, cfg)
        for rank_idx in range(TRACK_LEN):
            entries_rk = open_pre.entries_by_rank[rank_idx]
            for s_e, c_e, _r_e, _mt_e, _pos_e, _st_e, _red_e in entries_rk:
                if c_e != card_code:
                    continue
                rk_1_6 = rank_idx + 1
                t_code, _ = obs.tactique_code_bugs(rank_idx)
                eff_t = rk_1_6 if is_reve_code(t_code) else t_code
                if not is_tactique_code(eff_t):
                    return ()
                if target_p not in resolve_tactique_targets_obs(obs, cfg, ray, pos, eff_t):
                    return ()
                if is_reve_code(t_code):
                    n_def_r = obs.reve_activation_defenders(rk_1_6)
                    if n_def_r >= 1:
                        cancelled = resolve_reve_rank_cancellations(
                            [(e[0], e[4], e[5], e[6]) for e in entries_rk],
                            n_def_r,
                        )
                        if s_e in cancelled:
                            return ()
                spec = cfg.tactique_spec(eff_t)
                is_chg = is_tactique_charge(eff_t, obs.tour) or is_r8_charge_at_rank_obs(
                    obs, cfg, eff_t
                )
                eff_bleus = (
                    0 if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode)) else bleus
                )
                seuil = max(1, base_seuil + (0 if is_chg else eff_red) - eff_bleus + spec.mod_seuil)
                return ((seuil, is_chg, 1.0),)

        rem_bag = open_pre.remaining_bag_after_cas_a
        if cfg.bonus_draw_mode == BONUS_DRAW_NONE or not rem_bag or card_code not in rem_bag:
            return ()
        p_bonus_open = 1.0 / float(len(rem_bag))
        bonus_probs_open = (
            _UNIFORM_1D6_PROBS if cfg.bonus_draw_mode == BONUS_DRAW_1D6 else _MAX_2D6_PROBS
        )
        open_outcomes: dict[tuple[int, bool], float] = {}
        for rk in range(1, TRACK_LEN + 1):
            t_code, _ = obs.tactique_code_bugs(rk - 1)
            eff_t = rk if is_reve_code(t_code) else t_code
            if not is_tactique_code(eff_t):
                continue
            if target_p not in resolve_tactique_targets_obs(obs, cfg, ray, pos, eff_t):
                continue
            if is_reve_code(t_code):
                n_def_r = obs.reve_activation_defenders(rk)
                if n_def_r >= 1:
                    entries_rk = open_pre.entries_by_rank[rk - 1]
                    cand_entries = [(e[0], e[4], e[5], e[6]) for e in entries_rk] + [
                        (BONUS_SEAT, pos, st, eff_red)
                    ]
                    if BONUS_SEAT in resolve_reve_rank_cancellations(cand_entries, n_def_r):
                        continue
            p_rk_o = p_bonus_open * bonus_probs_open[rk - 1]
            if p_rk_o <= 1e-6:
                continue
            spec = cfg.tactique_spec(eff_t)
            is_chg = is_tactique_charge(eff_t, obs.tour) or is_r8_charge_at_rank_obs(
                obs, cfg, eff_t
            )
            eff_bleus = 0 if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode)) else bleus
            seuil = max(1, base_seuil + (0 if is_chg else eff_red) - eff_bleus + spec.mod_seuil)
            key_o = (seuil, is_chg)
            open_outcomes[key_o] = open_outcomes.get(key_o, 0.0) + p_rk_o
        return tuple((s, c, p) for (s, c), p in open_outcomes.items())

    # Vérifier rapidement si au moins un rang 1..6 peut atteindre target_p (y compris pré-recul R7)
    can_hit_any = False
    for rk_chk in range(1, TRACK_LEN + 1):
        if target_p in resolve_tactique_targets_obs(obs, cfg, ray, pos, rk_chk):
            can_hit_any = True
            break
    if not can_hit_any:
        return ()

    holder_seat = -1
    holder_lec = 0
    unknown_holders = 0
    known_cards_cnt = 0
    for s in obs.iter_hand_seats():
        h = obs.hand_of(s)
        if not h.has_card:
            continue
        if ignore_own_hand and s == own_seat and not obs.paravents_ouverts:
            if s < n:
                unknown_holders += 1
            continue
        if h.card is None:
            if s < n:
                unknown_holders += 1
        elif 1 <= h.card <= 2 * n:
            known_cards_cnt += 1
            if h.card == card_code:
                holder_seat = s
                holder_lec = h.lecture_m or 0

    bonus_unknown = (
        cfg.bonus_draw_mode != BONUS_DRAW_NONE
        and not obs.paravents_ouverts
        and (
            (obs.bonus_hand.has_card and obs.bonus_hand.card is None)
            or (cfg.patron_enabled and obs.deck_remaining_count > 0)
        )
    )

    by_outcome: dict[tuple[int, bool], float] = {}

    if holder_seat >= 0:
        if not (1 <= holder_lec <= TRACK_LEN):
            return ()
        spec = cfg.tactique_spec(holder_lec)
        if target_p not in resolve_tactique_targets_obs(obs, cfg, ray, pos, holder_lec):
            return ()
        t_code, _ = obs.tactique_code_bugs(holder_lec - 1)
        p_exec = 1.0
        if is_reve_code(t_code):
            n_def_r = obs.reve_activation_defenders(holder_lec)
            if n_def_r >= 1:
                if obs.paravents_ouverts:
                    rank_entries: list[tuple[int, int, int, int]] = []
                    for s_k in obs.iter_hand_seats():
                        hk = obs.hand_of(s_k)
                        if (
                            hk.has_card
                            and hk.card is not None
                            and 1 <= hk.card <= 2 * n
                            and hk.lecture_m == holder_lec
                        ):
                            rk, mtk = unpack_machine_card(hk.card)
                            pk, stk = obs.machine_pos_status(rk, mtk)
                            if stk == MACHINE_STATUS_NORMAL and pk > 0:
                                rank_entries.append(
                                    (s_k, pk, stk, obs.machine_effective_rouges(rk, mtk))
                                )
                    if holder_seat in resolve_reve_rank_cancellations(rank_entries, n_def_r):
                        p_exec = 0.0
                elif holder_seat == own_seat:
                    p_exec = max(0.0, 1.0 - belief.own_machine_cancel_prob)
                else:
                    p_exec = 0.0
        if p_exec <= 1e-6:
            return ()
        is_chg = is_tactique_charge(holder_lec, obs.tour) or is_r8_charge_at_rank_obs(
            obs, cfg, holder_lec
        )
        seuil = max(1, base_seuil + (0 if is_chg else eff_red) - bleus + spec.mod_seuil)
        return ((seuil, is_chg, p_exec),)

    own_h_cur = obs.hand_of(own_seat)
    own_drew_patron = (
        cfg.patron_enabled
        and not obs.paravents_ouverts
        and not ignore_own_hand
        and own_h_cur.card == CARD_PATRON
    )
    patron_claimed_prob = 0.0
    if own_drew_patron and ray == own_seat and not obs.machine_has_alteration(ray, m_type):
        bag_pool_tot = max(1, unknown_holders + obs.deck_remaining_count)
        p_in_bag = min(1.0, float(obs.deck_remaining_count) / float(bag_pool_tot))
        patron_claimed_prob = p_in_bag
        d_hi = max(own_h_cur.d1 or 1, own_h_cur.d2 or 1)
        d_lo = min(own_h_cur.d1 or 1, own_h_cur.d2 or 1)
        ab_norm = (
            obs.machine_pos_status(ray, MACHINE_ABATTEUSE)[1] == MACHINE_STATUS_NORMAL
            and obs.machine_pos_status(ray, MACHINE_ABATTEUSE)[0] > 0
        )
        rk_weights: list[tuple[int, float]] = []
        if m_type == MACHINE_ABATTEUSE or not ab_norm:
            rk_weights.append((d_hi, p_in_bag))
        else:
            p_both = (
                p_in_bag
                * float(max(0, obs.deck_remaining_count - 1))
                / float(max(1, bag_pool_tot - 1))
            )
            rk_weights.append((d_lo, p_both))
            if p_in_bag > p_both:
                rk_weights.append((d_hi, p_in_bag - p_both))
        for rk_p, pr_p in rk_weights:
            if pr_p <= 1e-6 or not (1 <= rk_p <= TRACK_LEN):
                continue
            if target_p not in resolve_tactique_targets_obs(obs, cfg, ray, pos, rk_p):
                continue
            tc_p, _ = obs.tactique_code_bugs(rk_p - 1)
            p_ex_p = pr_p
            if is_reve_code(tc_p):
                nd_p = obs.reve_activation_defenders(rk_p)
                if nd_p >= 2:
                    p_ex_p = 0.0
                elif nd_p == 1:
                    p_ex_p *= 0.25
            if p_ex_p <= 1e-6:
                continue
            spec_p = cfg.tactique_spec(rk_p)
            chg_p = is_tactique_charge(rk_p, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, rk_p)
            eff_bl_p = 0 if (chg_p and ignores_blue_in_charge_mode(cfg.charge_mode)) else bleus
            seuil_p = max(1, base_seuil + (0 if chg_p else eff_red) - eff_bl_p + spec_p.mod_seuil)
            key_p = (seuil_p, chg_p)
            by_outcome[key_p] = by_outcome.get(key_p, 0.0) + p_ex_p

    if obs.paravents_ouverts or (unknown_holders == 0 and not bonus_unknown and not by_outcome):
        tot_o = sum(by_outcome.values())
        if tot_o > 1.0:
            inv_o = 1.0 / tot_o
            return tuple((s, c, p * inv_o) for (s, c), p in by_outcome.items())
        return tuple((s, c, p) for (s, c), p in by_outcome.items())

    total_norm = 0
    for r_d in range(n):
        for mt_d in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mp_d, ms_d = obs.machine_pos_status(r_d, mt_d)
            if ms_d == MACHINE_STATUS_NORMAL and mp_d > 0:
                total_norm += 1
    unseen_norm = max(1, total_norm - known_cards_cnt)
    if ignore_own_hand:
        sab_pub = max(0, obs.sabotage_deck_count + obs.ecaille_deck_count)
        pat_pub = 1 if cfg.patron_enabled else 0
        p_sab_eff = float(sab_pub) / float(max(1, total_norm + sab_pub + pat_pub))
    else:
        p_sab_eff = belief.p_neighbor_sabotage
    exp_active_draws = unknown_holders * (1.0 - p_sab_eff)

    v_act, v_kind, v_idx, _ = obs.vigie_signal
    seat_o = cfg.seat_of_peuple("O")
    vigie_boost = (
        0.40
        if (
            infer_ally_signals
            and v_act
            and v_kind == VIGIE_KIND_RAY
            and v_idx == ray
            and own_seat != seat_o
        )
        else 0.0
    )
    p_card = min(0.95, (exp_active_draws / float(unseen_norm)) * (1.0 + vigie_boost))
    if patron_claimed_prob > 0.0:
        p_card = min(p_card, max(0.0, 1.0 - patron_claimed_prob))
    p_bonus_card = 0.0
    bonus_probs = _UNIFORM_1D6_PROBS
    if bonus_unknown and not obs.machine_has_alteration(ray, m_type) and not (
        own_drew_patron and ray == own_seat
    ):
        patron_extra = 1 if (cfg.patron_enabled and not own_drew_patron) else 0
        p_bonus_card = max(
            0.0,
            min(
                0.95 - p_card - patron_claimed_prob,
                (1.0 - p_sab_eff) / float(unseen_norm + patron_extra),
            ),
        )
        bonus_probs = (
            _UNIFORM_1D6_PROBS if cfg.bonus_draw_mode == BONUS_DRAW_1D6 else _MAX_2D6_PROBS
        )

    for rk in range(1, TRACK_LEN + 1):
        spec = cfg.tactique_spec(rk)
        if target_p not in resolve_tactique_targets_obs(obs, cfg, ray, pos, rk):
            continue
        p_rk = p_card * _MIN_2D6_PROBS[rk - 1]
        if p_bonus_card > 0.0:
            p_rk += p_bonus_card * bonus_probs[rk - 1]
        t_code, _ = obs.tactique_code_bugs(rk - 1)
        if is_reve_code(t_code):
            n_def_r = obs.reve_activation_defenders(rk)
            if n_def_r >= 1:
                eff_unk = unknown_holders + (1 if p_bonus_card > 0.0 else 0)
                p_overload = min(0.35, max(0.0, (eff_unk - n_def_r) * _MIN_2D6_PROBS[rk - 1]))
                p_rk *= p_overload
        if p_rk <= 1e-6:
            continue
        is_chg = is_tactique_charge(rk, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, rk)
        eff_bleus = 0 if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode)) else bleus
        seuil = max(1, base_seuil + (0 if is_chg else eff_red) - eff_bleus + spec.mod_seuil)
        key = (seuil, is_chg)
        by_outcome[key] = by_outcome.get(key, 0.0) + p_rk

    tot_p = sum(by_outcome.values())
    if tot_p > 1.0:
        inv = 1.0 / tot_p
        return tuple((s, c, p * inv) for (s, c), p in by_outcome.items())
    return tuple((s, c, p) for (s, c), p in by_outcome.items())


def _eval_parcel_outcome_with_defs(
    arbres: int,
    souches: int,
    defs: int,
    ins: int,
    has_piege: bool,
    strike_ab: tuple[int, bool] | None,
    strike_bu: tuple[int, bool] | None,
    weights: B2Weights,
    tour: int,
    trig_parade_v: float,
    trig_insecte_v: float,
    *,
    systematic_charge: bool = False,
) -> tuple[float, float, float, float, float, float, float]:
    """Simule l'issue exacte d'un scénario discret `(strike_ab, strike_bu)` avec `defs` Défenseurs.

    Retourne `(trees_left, route_created, charge_gained, ins_left, souches_left, trig_val, breaches)`.
    En v7.0, les Défenseurs couchés par une 1re parade comptent toujours contre une 2e frappe sur place !
    """

    def _run_order(
        seq: tuple[tuple[int, int, bool], ...],
    ) -> tuple[int, int, int, int, int, float, int]:
        a = arbres
        s = souches
        i = ins
        pg = has_piege
        rt = 0
        chg = 0
        tv = 0.0
        breaches = 0
        for mt, seuil, is_c in seq:
            if a == 0 and s == 0:
                break
            if pg:
                pg = False
                if systematic_charge and is_c:
                    chg += 1
                continue
            if defs + i >= seuil:
                manque = max(0, seuil - defs)
                used = min(i, manque)
                i -= used
                tv += trig_insecte_v if used >= 1 else trig_parade_v
                if systematic_charge and is_c:
                    chg += 1
                continue
            breaches += 1
            if mt == MACHINE_ABATTEUSE:
                s += a
                a = 0
            else:
                cut = min(1, a)
                a -= cut
                s = 0
            if a == 0 and s == 0:
                rt = 1
                i = 0
                pg = False
            if is_c:
                chg += 1
        return (a, rt, chg, i, s, tv, breaches)

    if strike_ab is not None and strike_bu is not None:
        o1 = _run_order(
            ((MACHINE_ABATTEUSE, strike_ab[0], strike_ab[1]), (MACHINE_BULLDOZER, strike_bu[0], strike_bu[1]))
        )
        o2 = _run_order(
            ((MACHINE_BULLDOZER, strike_bu[0], strike_bu[1]), (MACHINE_ABATTEUSE, strike_ab[0], strike_ab[1]))
        )
        c_pen = weights.charge_penalty_for_tour(tour)
        v1 = (
            o1[0]
            - o1[1] * weights.route_penalty_trees
            - o1[2] * c_pen
            + o1[3] * weights.insect_saved_trees
            + o1[4] * weights.souche_saved_trees
        )
        v2 = (
            o2[0]
            - o2[1] * weights.route_penalty_trees
            - o2[2] * c_pen
            + o2[3] * weights.insect_saved_trees
            + o2[4] * weights.souche_saved_trees
        )
        chosen = o1 if v1 >= v2 else o2
    elif strike_ab is not None:
        chosen = _run_order(((MACHINE_ABATTEUSE, strike_ab[0], strike_ab[1]),))
    elif strike_bu is not None:
        chosen = _run_order(((MACHINE_BULLDOZER, strike_bu[0], strike_bu[1]),))
    else:
        return (float(arbres), 0.0, 0.0, float(ins), float(souches), 0.0, 0.0)

    return (
        float(chosen[0]),
        float(chosen[1]),
        float(chosen[2]),
        float(chosen[3]),
        float(chosen[4]),
        chosen[5],
        float(chosen[6]),
    )


def _to_strike_opts(
    dist: tuple[tuple[int, bool, float], ...],
) -> list[tuple[tuple[int, bool] | None, float]]:
    p_none = max(0.0, 1.0 - sum(x[2] for x in dist))
    opts: list[tuple[tuple[int, bool] | None, float]] = [(None, p_none)]
    for s, c, pr in dist:
        opts.append(((s, c), pr))
    return opts


def evaluate_forest_marginal_breakdown(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    ray: int,
    p: int,
    *,
    is_held: bool = False,
    is_first_defender: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    trig_vals: tuple[float, ...] | None = None,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
) -> ForestMarginalBreakdown:
    """Évalue en arbres marginalement sauvés l'ajout d'un Défenseur sur `(ray, p)` en v7.0..v7.4."""
    if obs.is_route(ray, p):
        return ForestMarginalBreakdown(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    if trig_vals is None:
        _, trig_vals = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)

    raw_defs = obs.parcel_defenseurs(ray, p)
    defs = max(0, raw_defs - 1) if is_held else raw_defs
    ins = obs.parcel_insectes(ray, p)
    arbres = obs.parcel_arbres(ray, p)
    souches = obs.parcel_souches(ray, p)
    has_piege = obs.parcel_piege(ray, p) == PIEGE_ACTIF
    tour = obs.tour
    c_pen = weights.charge_penalty_for_tour(tour)
    trig_parade_v = trig_vals[TRIG_PARADE - 1]
    trig_insecte_v = trig_vals[TRIG_INSECTE - 1]
    sys_chg = is_systematic_charge_mode(cfg.charge_mode)
    pre_3_2 = not obs.paravents_ouverts or obs.step < STEP_3_2_REVEAL

    # Éveil « La Forêt tient » : 0 percée ce tour-ci = victoire immédiate !
    if is_eveil_rooted_mode(cfg.early_end_mode):
        queued_g_recalls = (
            sum(
                1
                for idx_g in range(2 * obs.n_players)
                if obs.lisiere_tile_info(idx_g)[1] == LISIERE_CONSTRUCTED
                and obs.lisiere_tile_info(idx_g)[2] >= 2
                and SYNERGY_META[cfg.lisiere_slots[idx_g]][0] == FAMILLE_GARDIEN
            )
            if (obs.mode >= 2 and cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF and pre_3_2)
            else 0
        )
        eveil_live = (
            not obs.post_early_victory
            and 1 <= tour <= 7
            and cfg.nb_animaux_sauvages >= 1
            and (obs.count_rooted_gardiens() + queued_g_recalls) >= cfg.nb_animaux_sauvages + 1
            and not obs.tour_marker_tilted
        )
    else:
        eveil_live = (
            not obs.post_early_victory
            and 5 <= tour <= 7
            and cfg.nb_animaux_sauvages >= 1
            and obs.count_gardiens_on_track() >= cfg.nb_animaux_sauvages + 1
            and not obs.tour_marker_tilted
        )
    eveil_mult = weights.eveil_zero_breach_mult if eveil_live else 1.0

    # Enjeu de protection des tuiles actives gouvernées par `ray` sous inspection du Patron (v7.3/v7.4)
    patron_stake = 0.0
    if (
        cfg.patron_enabled
        and obs.mode >= 2
        and arbres >= 1
        and len(belief.ray_inspection_prob) > ray
        and belief.ray_inspection_prob[ray] > 0.01
    ):
        p_insp = belief.ray_inspection_prob[ray]
        ray_peuple = cfg.peuples[ray]
        is_v74_som = is_v7_4_early_end_mode(cfg.early_end_mode)
        som_open = (
            not obs.post_early_victory
            and cfg.nb_peuples_oniriques >= 1
            and (
                (obs.count_rooted_reves() < cfg.sommeil_required_reves())
                if is_v74_som
                else (obs.count_rooted_reves() == 0)
            )
        )
        stake_raw = 0.0
        for sl_i in range(2 * obs.n_players):
            tid_i, st_li, cnt_li = obs.lisiere_tile_info(sl_i)
            if st_li != LISIERE_CONSTRUCTED:
                continue
            if cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF and pre_3_2 and cnt_li >= 2:
                continue
            fam_i, orig_i, num_i = SYNERGY_META[tid_i]
            if orig_i != ray_peuple:
                continue
            if fam_i == FAMILLE_REVE and som_open:
                if is_v74_som and obs.reve_at_case(1) == num_i:
                    stake_raw += 2.75
                elif is_v74_som and obs.reve_at_case(2) == num_i:
                    stake_raw += 2.25
                else:
                    stake_raw += 1.95
            else:
                stake_raw += 1.45 if tour <= 6 else 0.75
        patron_stake = p_insp * stake_raw

    dist_ab = _machine_discrete_strike_dist(
        obs, cfg, belief, ray, MACHINE_ABATTEUSE, p, infer_ally_signals=infer_ally_signals
    )
    dist_bu = _machine_discrete_strike_dist(
        obs, cfg, belief, ray, MACHINE_BULLDOZER, p, infer_ally_signals=infer_ally_signals
    )
    opts_ab = _to_strike_opts(dist_ab)
    opts_bu = _to_strike_opts(dist_bu)

    d_trees = 0.0
    d_route = 0.0
    d_charge = 0.0
    d_ins = 0.0
    d_souches = 0.0
    d_trig = 0.0
    d_coop = 0.0
    any_direct_gain_prob = 0.0

    for st_ab, p_ab in opts_ab:
        if p_ab <= 1e-7:
            continue
        for st_bu, p_bu in opts_bu:
            p_joint = p_ab * p_bu
            if p_joint <= 1e-7 or (st_ab is None and st_bu is None):
                continue

            o0 = _eval_parcel_outcome_with_defs(
                arbres, souches, defs, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
            )
            o1 = _eval_parcel_outcome_with_defs(
                arbres, souches, defs + 1, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
            )

            dt = max(0.0, o1[0] - o0[0])
            dr = max(0.0, o0[1] - o1[1]) * weights.route_penalty_trees
            dc = max(0.0, o0[2] - o1[2]) * c_pen
            di = max(0.0, o1[3] - o0[3]) * weights.insect_saved_trees
            ds = max(0.0, o1[4] - o0[4]) * weights.souche_saved_trees
            dg = max(0.0, o1[5] - o0[5])
            breach_avoided = max(0.0, o0[6] - o1[6])
            eveil_b = (
                (eveil_mult - 1.0) * (dt + dr + dc + 0.65 * breach_avoided)
                if (eveil_live and breach_avoided > 0.0)
                else 0.0
            )
            patron_b1 = (
                patron_stake
                if (patron_stake > 0.0 and o0[0] < float(arbres) and o1[0] >= float(arbres))
                else 0.0
            )

            direct_val = dt + dr + dc + di + ds + dg + eveil_b + patron_b1
            if direct_val > 1e-6:
                d_trees += p_joint * (dt + eveil_b + patron_b1)
                d_route += p_joint * dr
                d_charge += p_joint * dc
                d_ins += p_joint * di
                d_souches += p_joint * ds
                d_trig += p_joint * dg
                any_direct_gain_prob += p_joint
            elif emit_private_signals or is_first_defender:
                o2 = _eval_parcel_outcome_with_defs(
                    arbres, souches, defs + 2, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
                )
                patron_b2 = (
                    patron_stake
                    if (patron_stake > 0.0 and o0[0] < float(arbres) and o2[0] >= float(arbres))
                    else 0.0
                )
                g2 = (
                    max(0.0, o2[0] - o0[0])
                    + max(0.0, o0[1] - o2[1]) * weights.route_penalty_trees
                    + max(0.0, o0[2] - o2[2]) * c_pen
                    + max(0.0, o2[3] - o0[3]) * weights.insect_saved_trees
                    + max(0.0, o2[4] - o0[4]) * weights.souche_saved_trees
                    + max(0.0, o2[5] - o0[5])
                    + (
                        (eveil_mult - 1.0) * 0.55 * max(0.0, o0[6] - o2[6])
                        if eveil_live
                        else 0.0
                    )
                    + patron_b2
                )
                if g2 > 1e-6:
                    share2 = weights.coop_gap2_held_share if is_held else weights.coop_gap2_share
                    d_coop += p_joint * share2 * g2
                elif emit_private_signals and not is_held and arbres >= 1:
                    o3 = _eval_parcel_outcome_with_defs(
                        arbres, souches, defs + 3, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
                    )
                    g3 = (
                        max(0.0, o3[0] - o0[0])
                        + max(0.0, o0[1] - o3[1]) * weights.route_penalty_trees
                        + max(0.0, o0[2] - o3[2]) * c_pen
                    )
                    if g3 > 1e-6:
                        d_coop += p_joint * weights.coop_gap3_share * g3

    # En Régime C1-Public / C1-Silo (`emit_private_signals=False`), un appel nécessitant un tiers
    # (`defs + 2` en 2.2 ou `defs + 3`) est évalué uniquement sur le risque public aveugle (zéro signal privé).
    if not emit_private_signals and not obs.paravents_ouverts:
        pub_ab = _to_strike_opts(
            _machine_discrete_strike_dist(
                obs,
                cfg,
                belief,
                ray,
                MACHINE_ABATTEUSE,
                p,
                infer_ally_signals=False,
                ignore_own_hand=True,
            )
        )
        pub_bu = _to_strike_opts(
            _machine_discrete_strike_dist(
                obs,
                cfg,
                belief,
                ray,
                MACHINE_BULLDOZER,
                p,
                infer_ally_signals=False,
                ignore_own_hand=True,
            )
        )
        for st_ab, p_ab in pub_ab:
            if p_ab <= 1e-7:
                continue
            for st_bu, p_bu in pub_bu:
                p_joint = p_ab * p_bu
                if p_joint <= 1e-7 or (st_ab is None and st_bu is None):
                    continue
                o0 = _eval_parcel_outcome_with_defs(
                    arbres, souches, defs, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
                )
                o1 = _eval_parcel_outcome_with_defs(
                    arbres, souches, defs + 1, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
                )
                dir_pub = (
                    max(0.0, o1[0] - o0[0])
                    + max(0.0, o0[1] - o1[1])
                    + max(0.0, o0[2] - o1[2])
                    + max(0.0, o1[3] - o0[3])
                    + max(0.0, o1[4] - o0[4])
                    + max(0.0, o1[5] - o0[5])
                )
                if dir_pub > 1e-6:
                    continue
                o2 = _eval_parcel_outcome_with_defs(
                    arbres, souches, defs + 2, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
                )
                g2_pub = (
                    max(0.0, o2[0] - o0[0])
                    + max(0.0, o0[1] - o2[1]) * weights.route_penalty_trees
                    + max(0.0, o0[2] - o2[2]) * c_pen
                    + max(0.0, o2[3] - o0[3]) * weights.insect_saved_trees
                    + max(0.0, o2[4] - o0[4]) * weights.souche_saved_trees
                    + max(0.0, o2[5] - o0[5])
                )
                if g2_pub > 1e-6:
                    if not is_first_defender:
                        share2 = weights.coop_gap2_held_share if is_held else weights.coop_gap2_share
                        d_coop += p_joint * share2 * g2_pub
                elif not is_held and arbres >= 1:
                    o3 = _eval_parcel_outcome_with_defs(
                        arbres, souches, defs + 3, ins, has_piege, st_ab, st_bu, weights, tour, trig_parade_v, trig_insecte_v, systematic_charge=sys_chg
                    )
                    g3_pub = (
                        max(0.0, o3[0] - o0[0])
                        + max(0.0, o0[1] - o3[1]) * weights.route_penalty_trees
                        + max(0.0, o0[2] - o3[2]) * c_pen
                    )
                    if g3_pub > 1e-6:
                        d_coop += p_joint * weights.coop_gap3_share * g3_pub

    # Bonus Piège d'accalmie v7.0 (0 machine présente + >= 2 Défenseurs debout en fin d'attaques, M2 inclut Insectes)
    accalmie_v = 0.0
    if tour <= 7 and not obs.ray_has_personal_trap(ray):
        m_here = False
        ray_has_active_m = False
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            mp, ms = obs.machine_pos_status(ray, mt)
            if ms != MACHINE_STATUS_RETIRED and mp > 0:
                ray_has_active_m = True
                if mp == p:
                    m_here = True
        if ray_has_active_m and not m_here:
            idx_p = ray * MAX_P + (p - 1)
            p_stay_standing = max(0.0, 1.0 - min(1.0, belief.parcel_strike_prob[idx_p]))
            # Si G1 Le Jaguar est sur Parade, les défenseurs restent debout même en parant !
            g1_helps = is_tile_text_active(cfg, "G1") and any(
                g.gardien_num == 1 and not g.tilted for g in obs.piste_gardiens
            )
            if g1_helps:
                p_stay_standing = max(p_stay_standing, 0.85)
            m2_ins = (
                ins
                if (is_tile_text_active(cfg, "M2") and obs.parcel_nid_num(ray, p) == 2)
                else 0
            )
            eff_st_before = defs + m2_ins
            rem_scale = 1.0 if tour <= 5 else (0.72 if tour == 6 else 0.42)
            if eff_st_before == 1:
                accalmie_v = (
                    weights.accalmie_complete_trees
                    * p_stay_standing
                    * rem_scale
                    * (1.15 if is_held else 1.0)
                )
                if obs.gardien_upright_at_case(TRIG_PIEGEAGE):
                    accalmie_v += 0.22 * p_stay_standing
            elif eff_st_before == 0 and is_first_defender and p_stay_standing >= 0.70 and arbres >= 2:
                accalmie_v = weights.accalmie_stage_trees * p_stay_standing * rem_scale

    nid_v = 0.0
    if obs.mode >= 2 and defs == 0 and obs.parcel_has_nid(ray, p):
        nid_num = obs.parcel_nid_num(ray, p)
        prod_cnt = 1 if ins <= 1 else 2
        nid_spec_b = 0.0
        if nid_num == 1 and is_tile_text_active(cfg, "M1") and souches == 0:
            prod_cnt += 1
            nid_spec_b += 0.20
        elif nid_num == 2 and is_tile_text_active(cfg, "M2"):
            if obs.croc_parcel is None or not obs.ray_has_personal_trap(ray):
                nid_spec_b += 0.28
        elif nid_num == 4 and is_tile_text_active(cfg, "M4") and (ins + prod_cnt) >= 1:
            # M4 permet de relever des Défenseurs en attente / Rêve (et de glisser le Chant !)
            has_waiting_or_reve = False
            for s_q in range(obs.n_players):
                for d_q in (0, 1):
                    k_q, _, _, _ = obs.player_def_loc_public(s_q, d_q)
                    if k_q in ("WAITING", "REVE_ACTIVATION_CONSUMED"):
                        has_waiting_or_reve = True
                        break
                if has_waiting_or_reve:
                    break
            # Si des chantiers / rappels / Dépôt / Rêves sont prêts ce tour, des pions seront en attente en 4.2 !
            has_pending_build = any(
                obs.lisiere_tile_info(idx_q)[2] >= 2 for idx_q in range(2 * obs.n_players)
            ) or obs.depot_total_occupancy >= 2
            has_active_reve_def = obs.total_reve_activation_defenders() >= 1
            if has_waiting_or_reve or has_pending_build or has_active_reve_def:
                nid_spec_b += 0.36
        elif (
            nid_num == 5
            and is_tile_text_active(cfg, "M5")
            and any(is_reve_code(t_sl.code) for t_sl in obs.piste_tactiques)
        ):
            nid_spec_b += 0.34
        nid_early_4j = 0.14 if (obs.n_players <= 4 and tour <= 5) else 0.0
        nid_v = (
            weights.nid_base_trees
            + prod_cnt * weights.insect_saved_trees
            + nid_spec_b
            + nid_early_4j
            + (0.25 if is_held else 0.0)
        )
        if obs.gardien_upright_at_case(TRIG_INSECTE):
            nid_v += 0.28 * trig_insecte_v

    base_v = weights.forest_trapped_base_trees if has_piege else weights.forest_base_trees
    own_b = (
        weights.own_ray_trees
        if (ray == obs.observer_seat and (any_direct_gain_prob > 0.05 or d_coop > 0.1))
        else 0.0
    )
    held_b = weights.held_completion_bonus if (is_held and any_direct_gain_prob >= 0.45) else 0.0
    duel_b = 0.0
    if any_direct_gain_prob > 0.05 and obs.duel_state in ((1, ray, p), (2, ray, p)):
        duel_b = 0.35 * min(1.0, any_direct_gain_prob)

    total = (
        base_v
        + d_trees
        + d_route
        + d_charge
        + d_ins
        + d_souches
        + d_trig
        + d_coop
        + accalmie_v
        + nid_v
        + own_b
        + held_b
        + duel_b
    )
    return ForestMarginalBreakdown(
        immediate_trees_saved=d_trees,
        route_avoided_trees=d_route,
        charge_denied_trees=d_charge,
        insect_saved_trees=d_ins,
        souche_saved_trees=d_souches,
        trigger_trees=d_trig,
        coop_staging_trees=d_coop + accalmie_v,
        nid_trees=nid_v,
        total_trees=total,
    )


def score_forest_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    ray: int,
    p: int,
    *,
    is_held: bool = False,
    is_first_defender: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    trig_vals: tuple[float, ...] | None = None,
    infer_ally_signals: bool = True,
    emit_private_signals: bool = True,
) -> float:
    """Retourne l'espérance d'arbres marginalement sauvés d'un Défenseur sur `(ray, p)`."""
    return evaluate_forest_marginal_breakdown(
        obs,
        cfg,
        belief,
        ray,
        p,
        is_held=is_held,
        is_first_defender=is_first_defender,
        weights=weights,
        trig_vals=trig_vals,
        infer_ally_signals=infer_ally_signals,
        emit_private_signals=emit_private_signals,
    ).total_trees


# ---------------------------------------------------------------------------
# Utilitaires d'inférence publics (main couverte, déclencheurs Piste-horloge)
# ---------------------------------------------------------------------------


def is_own_hand_covered(obs: PlayerObservation, cfg: GameConfig) -> bool:
    """Vrai si le joueur n'a aucune frappe non parée issue de sa propre carte sous paravent."""
    own_seat = obs.observer_seat
    own_hand = obs.hand_of(own_seat)
    if (not own_hand.has_card) or own_hand.card in (CARD_SABOTAGE, CARD_ECAILLE):
        return True

    def _machine_rank_uncovered(r_m: int, mt_m: int, lec_rk: int) -> bool:
        if not (1 <= lec_rk <= TRACK_LEN):
            return False
        pos_m, st_m = obs.machine_pos_status(r_m, mt_m)
        if st_m != MACHINE_STATUS_NORMAL or pos_m <= 0 or obs.machine_has_alteration(r_m, mt_m):
            return False
        t_code, _ = obs.tactique_code_bugs(lec_rk - 1)
        if is_reve_code(t_code) and obs.reve_activation_defenders(lec_rk) >= 1:
            return False
        eff_t = lec_rk if is_reve_code(t_code) else t_code
        if not is_tactique_code(eff_t):
            return False
        spec = cfg.tactique_spec(eff_t)
        is_chg = is_tactique_charge(eff_t, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, eff_t)
        eff_red = 0 if is_chg else obs.machine_effective_rouges(r_m, mt_m)
        bleus = (
            0
            if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode))
            else obs.machines[r_m * 2 + mt_m].bleus
        )
        for tp in resolve_tactique_targets_obs(obs, cfg, r_m, pos_m, eff_t):
            if obs.parcel_piege(r_m, tp) == PIEGE_ACTIF:
                continue
            tot_d = obs.parcel_defenseurs(r_m, tp) + obs.parcel_insectes(r_m, tp)
            seuil_tp = max(1, cfg.seuil_base_parcel(tp) + eff_red - bleus + spec.mod_seuil)
            can_hurt = is_chg or obs.parcel_arbres(r_m, tp) >= 1 or mt_m == MACHINE_BULLDOZER
            if tot_d < seuil_tp and can_hurt:
                return True
        return False

    if cfg.patron_enabled and own_hand.card == CARD_PATRON:
        d_hi = max(own_hand.d1 or 1, own_hand.d2 or 1)
        d_lo = min(own_hand.d1 or 1, own_hand.d2 or 1)
        norm_mts = [
            mt_p
            for mt_p in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if obs.machine_pos_status(own_seat, mt_p)[1] == MACHINE_STATUS_NORMAL
            and obs.machine_pos_status(own_seat, mt_p)[0] > 0
        ]
        if len(norm_mts) == 2:
            if _machine_rank_uncovered(own_seat, MACHINE_ABATTEUSE, d_hi):
                return False
            if _machine_rank_uncovered(own_seat, MACHINE_BULLDOZER, d_lo):
                return False
        elif len(norm_mts) == 1 and _machine_rank_uncovered(own_seat, norm_mts[0], d_hi):
            return False
        return True

    if own_hand.card is None:
        if not own_hand.has_card:
            return True
        # En Régime A (aveugle sur tous les paravents), le jeton inconnu sous son propre paravent
        # n'est certain d'être sans danger que s'il ne reste aucune mobile normale non altérée.
        for r_chk in range(obs.n_players):
            for mt_chk in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos_chk, st_chk = obs.machine_pos_status(r_chk, mt_chk)
                if (
                    st_chk == MACHINE_STATUS_NORMAL
                    and pos_chk > 0
                    and not obs.machine_has_alteration(r_chk, mt_chk)
                ):
                    return False
        return True
    if not (1 <= own_hand.card <= 2 * obs.n_players):
        return True
    lec = own_hand.lecture_m
    if lec is None or not (1 <= lec <= TRACK_LEN):
        return True
    r_m, mt_m = unpack_machine_card(own_hand.card)
    return not _machine_rank_uncovered(r_m, mt_m, lec)


def _is_free_for_proactive_open(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    *,
    is_first_defender: bool = False,
) -> bool:
    """Vrai si le joueur a les mains libres pour ouvrir un chantier 0/2 (Lisière, Dépôt, Rêve proactif)."""
    if not (obs.paravents_ouverts and obs.step < STEP_3_2_REVEAL):
        return belief.drew_sabotage_or_none or is_own_hand_covered(obs, cfg)
    own_seat = obs.observer_seat
    if is_first_defender:
        if cfg.peuples[own_seat] == "H":
            return belief.drew_sabotage_or_none or is_own_hand_covered(obs, cfg)
        for tp in range(1, cfg.p_max + 1):
            if obs.is_route(own_seat, tp) or obs.parcel_piege(own_seat, tp) == PIEGE_ACTIF:
                continue
            idx_l = own_seat * MAX_P + (tp - 1)
            if belief.parcel_strike_prob[idx_l] < 0.45:
                continue
            cur_d = obs.parcel_defenseurs(own_seat, tp) + obs.parcel_insectes(own_seat, tp)
            can_hurt = (
                obs.parcel_arbres(own_seat, tp) >= 1
                or belief.parcel_bulldo_prob[idx_l] >= 0.45
                or (len(belief.parcel_charge_prob) > idx_l and belief.parcel_charge_prob[idx_l] >= 0.45)
            )
            if can_hurt and float(cur_d) + 1e-6 < belief.parcel_expected_seuil[idx_l]:
                return False
        return True

    # En 2.2 ouvert : vérifier que la table n'est pas à court de pions face aux frappes connues
    rem_unplaced = sum(
        1 for s in range(obs.n_players) if obs.player_def_loc_public(s, 1)[0] == "UNPLACED"
    )
    cur_gap = 0
    for r_t in range(obs.n_players):
        for tp in range(1, cfg.p_max + 1):
            if obs.is_route(r_t, tp) or obs.parcel_piege(r_t, tp) == PIEGE_ACTIF:
                continue
            idx_t = r_t * MAX_P + (tp - 1)
            if belief.parcel_strike_prob[idx_t] < 0.45:
                continue
            can_hurt = (
                obs.parcel_arbres(r_t, tp) >= 1
                or belief.parcel_bulldo_prob[idx_t] >= 0.45
                or (len(belief.parcel_charge_prob) > idx_t and belief.parcel_charge_prob[idx_t] >= 0.45)
            )
            if not can_hurt:
                continue
            cur_d = obs.parcel_defenseurs(r_t, tp) + obs.parcel_insectes(r_t, tp)
            req_d = round(belief.parcel_expected_seuil[idx_t])
            if cur_d < req_d:
                cur_gap += req_d - cur_d
    if cur_gap == 0:
        return True
    return rem_unplaced >= cur_gap + 2


def estimate_expected_gardien_triggers(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
) -> tuple[float, float, float, float, float, float]:
    """Estime le nombre attendu de déclencheurs sur les 6 icônes Piste-horloge v7.0.

    Ordre v7.0 : `(Sabotage, Rêve, Insecte, Piégeage, Parade, Alerte)`.
    """
    n = obs.n_players
    p_max = cfg.p_max

    exp_sabotage = 0.0
    exp_reve = 0.0
    exp_insecte = 0.0
    exp_piege = 0.0
    exp_parade = 0.0
    exp_alerte = 0.0

    for r in range(n):
        for p in range(1, p_max + 1):
            if obs.is_route(r, p):
                continue
            if obs.parcel_has_nid(r, p) and obs.parcel_defenseurs(r, p) >= 1:
                exp_insecte += 1.0
            idx = r * MAX_P + (p - 1)
            s_prob = belief.parcel_strike_prob[idx]
            if s_prob <= 0.08:
                continue
            defs = obs.parcel_defenseurs(r, p)
            ins = obs.parcel_insectes(r, p)
            cur_def = defs + ins
            seuil_e = belief.parcel_expected_seuil[idx]
            if obs.parcel_piege(r, p) == PIEGE_ACTIF:
                exp_piege += min(1.0, s_prob)
            elif defs >= seuil_e:
                exp_parade += min(1.35, s_prob)
            elif cur_def >= seuil_e and ins >= 1:
                exp_insecte += min(1.35, s_prob)
            else:
                exp_alerte += min(1.0, s_prob)

    own_hand = obs.hand_of(obs.observer_seat)
    own_card = own_hand.card
    own_is_sab = own_card in (CARD_SABOTAGE, CARD_ECAILLE)
    if own_is_sab:
        exp_sabotage += 1.0

    # En v7.0, tout Rêve défendu allume TRIG_REVE à sa résolution (même à 0 étouffement) !
    for c_r in range(1, TRACK_LEN + 1):
        if obs.reve_at_case(c_r) > 0 and obs.reve_activation_defenders(c_r) >= 1:
            exp_reve += 1.0

    sab_in_deck = obs.sabotage_deck_count + obs.ecaille_deck_count
    sab_others = max(0, sab_in_deck - (1 if own_is_sab else 0))
    if sab_others >= 1:
        exp_sabotage += 0.55 * min(float(sab_others), float(n - 1))

    return (exp_sabotage, exp_reve, exp_insecte, exp_piege, exp_parade, exp_alerte)


# ---------------------------------------------------------------------------
# Lisières, Dépôt de Sabotage et Rêves dans la même monnaie « arbres »
# ---------------------------------------------------------------------------


def score_tile_construction_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    tile_id: str,
    res_val: dict[str, float],
    trig_vals: tuple[float, ...],
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Valeur en équivalent-arbres de la construction d'une tuile de lisière en v7.0..v7.4."""
    fam, _, _ = SYNERGY_META[tile_id]
    tour = obs.tour
    late_decay = 1.0 if tour <= 5 else (0.65 if tour == 6 else 0.35)
    tile_active = is_tile_text_active(cfg, tile_id)
    is_v74_som = is_v7_4_early_end_mode(cfg.early_end_mode)

    if fam == FAMILLE_REVE:
        sommeil_closed_v73 = cfg.early_end_mode == EARLY_END_V7_3 and obs.count_rooted_reves() >= 1
        if obs.post_early_victory or sommeil_closed_v73:
            struct_v = (0.35 if tile_active else 0.15) * late_decay
        elif is_v74_som:
            reves_on_track = sum(1 for t in obs.piste_tactiques if is_reve_code(t.code))
            req_som = max(1, cfg.sommeil_required_reves())
            prog_reves = obs.count_rooted_reves() + reves_on_track
            if prog_reves < req_som and tour <= 6:
                sat = 1.22 if reves_on_track == 0 else 1.06
                struct_v = weights.lisiere_reve_struct * sat * (0.82 if tour == 6 else 1.0)
            else:
                struct_v = (0.55 if tile_active else 0.22) * late_decay
        else:
            reves_on_track = sum(1 for t in obs.piste_tactiques if is_reve_code(t.code))
            target_reves = max(1, cfg.total_reves_partie)
            if not tile_active:
                sat = 1.0 if reves_on_track == 0 else (0.78 if reves_on_track < target_reves else 0.40)
                struct_v = weights.lisiere_reve_struct * sat * late_decay
            else:
                if cfg.early_end_mode == EARLY_END_V7_3 and reves_on_track == target_reves - 1:
                    sat = 1.08
                else:
                    sat = (
                        1.15
                        if reves_on_track == 0
                        else (0.95 if reves_on_track < target_reves else 0.50)
                    )
                struct_v = weights.lisiere_reve_struct * sat * (0.48 if tour >= 7 else 1.0)
    elif fam == FAMILLE_CROISSANCE:
        early_4j_b = 0.22 if (obs.n_players <= 4 and tour <= 5) else 0.0
        struct_v = (weights.lisiere_croissance_struct + early_4j_b) * late_decay
    else:
        g_on_track = obs.count_gardiens_on_track()
        req_eveil = cfg.nb_animaux_sauvages + 1
        rooted_eveil = is_eveil_rooted_mode(cfg.early_end_mode)
        g_progress = (g_on_track + obs.count_rooted_gardiens()) if rooted_eveil else g_on_track
        max_t_ev = 6 if rooted_eveil else 7
        if (
            not obs.post_early_victory
            and cfg.nb_animaux_sauvages >= 1
            and g_progress < req_eveil
            and tour <= max_t_ev
        ):
            struct_v = weights.lisiere_gardien_eveil_struct * (1.15 if tour >= 4 else 1.0)
        elif tile_active:
            struct_v = weights.lisiere_gardien_mode4_struct * late_decay
        else:
            struct_v = 0.35 * late_decay

    if not tile_active:
        return struct_v

    econ = get_economie_catalog()
    node = _lookup_econ_node(econ, tile_id, cfg.profile_for_slot(tile_id))
    if node is None:
        return struct_v

    econ_bonus = 0.0
    for out_tok in node.outputs_produits:
        if out_tok in res_val:
            econ_bonus += weights.econ_output_share * res_val[out_tok]
        elif out_tok.startswith("TRIG_"):
            t_i = int(out_tok[5:]) - 1
            if 0 <= t_i < TRACK_LEN:
                econ_bonus += weights.econ_output_share * trig_vals[t_i]

    if "RES_INSECTE" in node.inputs_requis and fam != FAMILLE_CROISSANCE and not cfg.has_insectes_peuple:
        econ_bonus -= 0.25

    if node.is_law and tour <= 5:
        econ_bonus += 0.35
    return struct_v + econ_bonus


def _estimate_sommeil_close_now_advantage_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    slot_idx: int,
    unclaimed_sch: list[int],
    imm_orig: int,
    imm_vois: int,
    cap_orig: int,
    cap_vois: int,
    s_orig: int | None,
    s_vois: int | None,
) -> float:
    """Estime `E[Arbres(T)] - E[Arbres(T8)]` pour la politique `MAX_TREES` sur le dernier rappel Sommeil v7.4."""
    rem_future = max(0, 8 - obs.tour)
    if rem_future <= 0:
        return 0.0
    n = obs.n_players
    p_max = cfg.p_max

    # 1. Usure future évitée si on conclut à la fin de ce tour
    active_m = 0
    rat_m = 0
    deep_m = 0
    net_red = 0.0
    for m_obs in obs.machines:
        if m_obs.status == MACHINE_STATUS_RETIRED or m_obs.position <= 0:
            continue
        active_m += 1
        if m_obs.status == MACHINE_STATUS_RATISSAGE:
            rat_m += 1
        elif m_obs.position >= p_max - 1:
            deep_m += 1
        net_red += max(0.0, float(m_obs.rouges) - 0.6 * float(m_obs.bleus))

    sab_tot = (
        obs.sabotage_deck_count
        + obs.sabotage_pending_count
        + obs.ecaille_deck_count
        + obs.ecaille_pending_count
    )
    traps_cnt = sum(1 for r in range(n) if obs.ray_has_personal_trap(r))
    per_turn_wear = max(
        0.30,
        0.16 * float(active_m)
        + 0.42 * float(rat_m)
        + 0.14 * float(deep_m)
        + 0.14 * net_red
        - 0.12 * float(sab_tot)
        - 0.15 * float(traps_cnt),
    )
    est_avoided_wear = per_turn_wear * float(rem_future)

    # 2. Souches encore récupérables si l'on diffère la clôture pour rappeler d'autres tuiles
    rem_sch = list(unclaimed_sch)
    if s_orig is not None:
        rem_sch[s_orig] = max(0, rem_sch[s_orig] - imm_orig)
    if s_vois is not None:
        rem_sch[s_vois] = max(0, rem_sch[s_vois] - imm_vois)

    extra_repousse_cap = 0
    other_constructed = 0
    for idx_o in range(2 * n):
        if idx_o == slot_idx:
            continue
        tid_o, st_o, cnt_o = obs.lisiere_tile_info(idx_o)
        if st_o == LISIERE_CONSTRUCTED and cnt_o < 2:
            # Ne compter que les tuiles rappelables (Gardiens/Nids, ou Rêve si déjà près du rang 1)
            fam_o, _, _ = SYNERGY_META[tid_o]
            if fam_o == FAMILLE_REVE:
                continue
            other_constructed += 1
            m_o, op_o, vp_o = TILE_REPOUSSE_SPEC[tid_o]
            c_oo = 2 if m_o == "[2]" else 1
            c_vo = 1 if m_o == "[1+1]" else 0
            so_i = cfg.seat_of_peuple(op_o)
            sv_i = cfg.seat_of_peuple(vp_o)
            g_o = min(c_oo, rem_sch[so_i]) if so_i is not None else 0
            if so_i is not None:
                rem_sch[so_i] -= g_o
            g_v = min(c_vo, rem_sch[sv_i]) if (c_vo > 0 and sv_i is not None) else 0
            if c_vo > 0 and sv_i is not None:
                rem_sch[sv_i] -= g_v
            extra_repousse_cap += g_o + g_v

    # Plafonner par le nombre réaliste de rappels supplémentaires faisables sur les tours restants
    feasible_extra = min(float(extra_repousse_cap), 1.35 * float(min(other_constructed, rem_future)))
    # Perte d'opportunité mineure si le Rêve clôturant a encore un verso inutilisé (0 souche sur son rayon)
    unspent_self = float((cap_orig - imm_orig) + (cap_vois - imm_vois))
    est_foregone_repousse = 0.85 * feasible_extra + (0.28 * unspent_self if obs.tour <= 5 else 0.0)
    return est_avoided_wear - est_foregone_repousse


def score_tile_recall_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    tile_id: str,
    slot_idx: int,
    res_val: dict[str, float],
    trig_vals: tuple[float, ...],
) -> float:
    """Bilan net en arbres du rappel payant de `tile_id` en Repousse (Souches convertibles - valeur active perdue)."""
    _ = res_val
    if not obs.can_recall_lisiere_slot(slot_idx):
        return -3.0
    n = obs.n_players
    p_max = cfg.p_max
    tour = obs.tour
    fam, _, num = SYNERGY_META[tile_id]
    is_v73_ends = cfg.early_end_mode == EARLY_END_V7_3
    is_v74_som = is_v7_4_early_end_mode(cfg.early_end_mode)
    rooted_eveil = is_eveil_rooted_mode(cfg.early_end_mode)

    # Éviter d'arracher un Rêve sur lequel un Défenseur d'activation vient d'être posé
    # (sauf clôture Sommeil ASAP v7.4 où la victoire est assurée au rang 1)
    reve_has_act_def = False
    if fam == FAMILLE_REVE:
        for rk_i, t_sl in enumerate(obs.piste_tactiques):
            if is_reve_code(t_sl.code) and t_sl.tile_id == tile_id:
                if obs.reve_activation_defenders(rk_i + 1) >= 1:
                    reve_has_act_def = True
                break
        if reve_has_act_def:
            can_override_collision = (
                is_v74_som
                and not obs.post_early_victory
                and tour <= 7
                and cfg.nb_peuples_oniriques >= 1
                and (
                    (
                        obs.count_rooted_reves() + 1 >= cfg.sommeil_required_reves()
                        and cfg.sommeil_closing_policy == SOMMEIL_CLOSING_ASAP
                    )
                    or obs.lisiere_tile_info(slot_idx)[2] >= 1
                )
            )
            if not can_override_collision:
                return -2.5

    # Pré-calcul des souches non réclamées (utile à la fois pour Repousse et MAX_TREES v7.4)
    unclaimed_sch = [0] * n
    standing_arb = [0] * n
    for r in range(n):
        sch_r = 0
        arb_r = 0
        for p_s in range(1, p_max + 1):
            if not obs.is_route(r, p_s):
                sch_r += obs.parcel_souches(r, p_s)
                arb_r += obs.parcel_arbres(r, p_s)
        unclaimed_sch[r] = sch_r
        standing_arb[r] = arb_r

    for idx_l in range(2 * n):
        if idx_l == slot_idx:
            continue
        tid_o, st_o, cnt_o = obs.lisiere_tile_info(idx_l)
        if st_o == LISIERE_ROOTED or (st_o == LISIERE_CONSTRUCTED and cnt_o >= 2):
            m_o, op_o, vp_o = TILE_REPOUSSE_SPEC[tid_o]
            c_oo = 2 if m_o == "[2]" else 1
            c_vo = 1 if m_o == "[1+1]" else 0
            so_i = cfg.seat_of_peuple(op_o)
            sv_i = cfg.seat_of_peuple(vp_o)
            if so_i is not None:
                unclaimed_sch[so_i] = max(0, unclaimed_sch[so_i] - c_oo)
            if c_vo > 0 and sv_i is not None:
                unclaimed_sch[sv_i] = max(0, unclaimed_sch[sv_i] - c_vo)

    motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tile_id]
    cap_orig = 2 if motif == "[2]" else 1
    cap_vois = 1 if motif == "[1+1]" else 0
    s_orig = cfg.seat_of_peuple(orig_p)
    s_vois = cfg.seat_of_peuple(vois_p)

    imm_orig = min(cap_orig, unclaimed_sch[s_orig]) if s_orig is not None else 0
    imm_vois = min(cap_vois, unclaimed_sch[s_vois]) if (cap_vois > 0 and s_vois is not None) else 0
    immediate_trees = float(imm_orig + imm_vois)

    eveil_v73_bonus = 0.0
    sommeil_v74_bonus = 0.0
    allow_zero_stump_early_recall = False
    closing_sommeil_v74_now = False

    if not obs.post_early_victory and tour <= 7:
        if fam == FAMILLE_REVE and cfg.nb_peuples_oniriques >= 1:
            if is_v74_som:
                req_som = cfg.sommeil_required_reves()
                rooted_r = obs.count_rooted_reves()
                if rooted_r + 1 >= req_som:
                    # Dernier rappel déclenchant immédiatement Le Sommeil du Patron à la fin de ce tour !
                    if cfg.sommeil_closing_policy == SOMMEIL_CLOSING_MAX_TREES:
                        adv_now = _estimate_sommeil_close_now_advantage_trees(
                            obs,
                            cfg,
                            slot_idx,
                            unclaimed_sch,
                            imm_orig,
                            imm_vois,
                            cap_orig,
                            cap_vois,
                            s_orig,
                            s_vois,
                        )
                        if adv_now < 0.0:
                            return -0.55
                        sommeil_v74_bonus = 1.85 + min(2.0, adv_now)
                        allow_zero_stump_early_recall = True
                        closing_sommeil_v74_now = True
                    else:
                        # Mode ASAP (joueur humain naturel) : conclure sans temporiser
                        sommeil_v74_bonus = 3.40 - (0.45 if reve_has_act_def else 0.0)
                        allow_zero_stump_early_recall = True
                        closing_sommeil_v74_now = True
                elif tour <= 6:
                    # Étape intermédiaire d'inhalation au rang 1 (libère le rang 1 pour le Rêve suivant)
                    rem_needed_after = req_som - (rooted_r + 1)
                    if (7 - tour) >= rem_needed_after:
                        reves_behind = sum(
                            1 for c_r in range(2, TRACK_LEN + 1) if obs.reve_at_case(c_r) > 0
                        )
                        sommeil_v74_bonus = (
                            1.95
                            + (0.45 if reves_behind >= 1 else 0.0)
                            + (0.40 if rooted_r >= 1 else 0.0)
                            - (0.45 if reve_has_act_def else 0.0)
                        )
                        if tile_id in ("R7", "R8") and tour <= 2 and immediate_trees <= 0.0:
                            sommeil_v74_bonus -= 0.20
                        allow_zero_stump_early_recall = True
            elif is_v73_ends:
                # En v7.3, le Sommeil du Patron exige 100 % des Rêves (2 ou 4) : en rappeler 1 seul le ferme définitivement !
                if obs.count_rooted_reves() == 0:
                    reves_uncon = sum(
                        1
                        for idx_l in range(2 * n)
                        if obs.lisiere_tile_info(idx_l)[1] == LISIERE_UNCONSTRUCTED
                        and SYNERGY_META[cfg.lisiere_slots[idx_l]][0] == FAMILLE_REVE
                    )
                    if tour <= 6 or reves_uncon <= 1:
                        return -2.5
            else:
                req_som = 2 if cfg.nb_peuples_oniriques == 1 else 3
                reves_on_track = 0
                reve_rank_1_6 = 0
                for rk_i, t_sl in enumerate(obs.piste_tactiques):
                    if is_reve_code(t_sl.code):
                        reves_on_track += 1
                        if t_sl.tile_id == tile_id:
                            reve_rank_1_6 = rk_i + 1
                reves_uncon = sum(
                    1
                    for idx_l in range(2 * n)
                    if obs.lisiere_tile_info(idx_l)[1] == LISIERE_UNCONSTRUCTED
                    and SYNERGY_META[cfg.lisiere_slots[idx_l]][0] == FAMILLE_REVE
                )
                if tour >= 5 and (reves_on_track <= req_som or (0 < reve_rank_1_6 <= req_som)):
                    return -2.5
                if reves_on_track + reves_uncon <= req_som:
                    return -1.85

        elif fam == FAMILLE_GARDIEN and cfg.nb_animaux_sauvages >= 1:
            req_ev = cfg.nb_animaux_sauvages + 1
            if rooted_eveil:
                # En v7.3/v7.4, l'Éveil de la Forêt exige >= a + 1 Gardiens déjà retournés en Repousse !
                queued_g = sum(
                    1
                    for idx_l in range(2 * n)
                    if idx_l != slot_idx
                    and obs.lisiere_tile_info(idx_l)[1] == LISIERE_CONSTRUCTED
                    and obs.lisiere_tile_info(idx_l)[2] >= 2
                    and SYNERGY_META[cfg.lisiere_slots[idx_l]][0] == FAMILLE_GARDIEN
                )
                eff_rt_g = obs.count_rooted_gardiens() + queued_g
                if eff_rt_g < req_ev:
                    if eff_rt_g + 1 == req_ev:
                        eveil_v73_bonus = 1.45
                        allow_zero_stump_early_recall = tour >= 2
                    else:
                        eveil_v73_bonus = 0.72
            else:
                g_on_track = obs.count_gardiens_on_track()
                g_uncon = sum(
                    1
                    for idx_l in range(2 * n)
                    if obs.lisiere_tile_info(idx_l)[1] == LISIERE_UNCONSTRUCTED
                    and SYNERGY_META[cfg.lisiere_slots[idx_l]][0] == FAMILLE_GARDIEN
                )
                if tour >= 5 and not obs.tour_marker_tilted and g_on_track <= req_ev:
                    return -2.5
                if g_on_track + g_uncon <= req_ev:
                    return -1.35

    if immediate_trees <= 0.0 and tour <= 5 and not allow_zero_stump_early_recall:
        return -0.60

    future_trees = 0.0
    if tour <= 7:
        rem_cap_o = cap_orig - imm_orig
        if rem_cap_o > 0 and s_orig is not None and standing_arb[s_orig] >= 2:
            future_trees += 0.26 * min(float(rem_cap_o), 0.5 * float(8 - tour))
        rem_cap_v = cap_vois - imm_vois
        if rem_cap_v > 0 and s_vois is not None and standing_arb[s_vois] >= 2:
            future_trees += 0.26 * min(float(rem_cap_v), 0.5 * float(8 - tour))

    # Bonus défensif d'immunisation contre Le Patron si le gouverneur sait son rayon inspecté
    patron_imm_b = 0.0
    if (
        cfg.patron_enabled
        and (immediate_trees >= 1.0 or (is_v74_som and fam == FAMILLE_REVE))
        and s_orig is not None
        and s_orig == obs.observer_seat
        and obs.hand_of(obs.observer_seat).card == CARD_PATRON
    ):
        patron_imm_b = 0.65 if (is_v74_som and fam == FAMILLE_REVE) else 0.45

    gross_repousse = immediate_trees + future_trees + eveil_v73_bonus + sommeil_v74_bonus + patron_imm_b
    if gross_repousse <= 0.15:
        return -0.40

    rem_turns_inc = max(1, 9 - tour)
    imminent_early_win = closing_sommeil_v74_now
    if not imminent_early_win and not obs.post_early_victory and cfg.early_end_min_tour() <= tour <= 7 and (
        obs.is_sommeil_pattern_met()
        or obs.is_eveil_gardiens_pattern_met()
        or (
            rooted_eveil
            and fam == FAMILLE_GARDIEN
            and eveil_v73_bonus >= 1.30
            and not obs.tour_marker_tilted
        )
    ):
        imminent_early_win = True
    eff_rem_turns = 1 if imminent_early_win else rem_turns_inc

    tile_active = is_tile_text_active(cfg, tile_id)
    if fam == FAMILLE_CROISSANCE:
        nid_defended = any(
            obs.parcel_nid_num(r_n, p_n) == num and obs.parcel_defenseurs(r_n, p_n) >= 1
            for r_n in range(n)
            for p_n in range(1, p_max + 1)
        )
        per_turn_loss = (0.52 if tile_active else 0.34) + (0.45 if nid_defended else 0.0)
    elif fam == FAMILLE_REVE:
        if obs.post_early_victory:
            is_passive_law = tile_active and tile_id in ("R7", "R8")
            per_turn_loss = 0.36 if is_passive_law else (0.20 if tile_active else 0.12)
        else:
            per_turn_loss = 0.36 if tile_active else 0.22
    else:
        allowed_ic = GARDIEN_ALLOWED_ICONS.get(tile_id, ())
        ic_bonus = max((trig_vals[c_i - 1] for c_i in allowed_ic), default=0.12)
        per_turn_loss = (0.24 if tile_active else 0.10) + 0.30 * ic_bonus

    return gross_repousse - per_turn_loss * min(3.2, float(eff_rem_turns))


def score_lisiere_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    slot_idx: int,
    *,
    is_held: bool = False,
    is_first_defender: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    res_val: dict[str, float] | None = None,
    trig_vals: tuple[float, ...] | None = None,
) -> float:
    """Valeur en équivalent-arbres d'une pose sur le chantier ou rappel de lisière `slot_idx`."""
    if obs.mode < 2 or slot_idx >= 2 * obs.n_players:
        return 0.0
    tile_id, st_l, raw_constructors = obs.lisiere_tile_info(slot_idx)
    if st_l == LISIERE_CONSTRUCTED:
        if not obs.can_recall_lisiere_slot(slot_idx):
            return 0.0
    elif not cfg.can_place_defender_on_lisiere_status(st_l):
        return 0.0
    if res_val is None or trig_vals is None:
        res_val, trig_vals = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)

    constructors = max(0, raw_constructors - 1) if is_held else raw_constructors
    lib_bonus = 0.45 * res_val["RES_DEFENSEUR"] if obs.n_players == 3 else 0.0
    free_open = _is_free_for_proactive_open(obs, cfg, belief, is_first_defender=is_first_defender)

    if st_l == LISIERE_CONSTRUCTED:
        net_recall = score_tile_recall_trees(obs, cfg, tile_id, slot_idx, res_val, trig_vals)
        waiting_lift_b = 0.0
        for g_sl in obs.piste_gardiens:
            if (
                g_sl.tile_id in ("G4", "G7", "G11")
                and g_sl.tile_id != tile_id
                and not g_sl.tilted
                and is_tile_text_active(cfg, g_sl.tile_id)
            ):
                waiting_lift_b = 0.22
                break
        if constructors == 1:
            if net_recall <= 0.05:
                return 0.02
            return (
                weights.recall_complete_base
                + 1.05 * net_recall
                + lib_bonus
                + waiting_lift_b
                + (0.45 if is_held else 0.0)
            )
        if is_held:
            return max(0.0, weights.recall_solo_held_base + 0.30 * max(0.0, net_recall))
        v73_eveil_push = (
            is_eveil_rooted_mode(cfg.early_end_mode)
            and not obs.post_early_victory
            and SYNERGY_META[tile_id][0] == FAMILLE_GARDIEN
            and cfg.nb_animaux_sauvages >= 1
            and obs.count_rooted_gardiens() < cfg.nb_animaux_sauvages + 1
        )
        v74_sommeil_push = (
            is_v7_4_early_end_mode(cfg.early_end_mode)
            and not obs.post_early_victory
            and SYNERGY_META[tile_id][0] == FAMILLE_REVE
            and cfg.nb_peuples_oniriques >= 1
            and obs.count_rooted_reves() < cfg.sommeil_required_reves()
            and obs.tour <= 7
        )
        early_recall_guard = (
            not obs.post_early_victory
            and not v73_eveil_push
            and not v74_sommeil_push
            and obs.tour <= 4
            and net_recall < 1.30
        )
        if net_recall < 0.35 or early_recall_guard:
            return 0.05
        per_def = 0.55 * (net_recall + lib_bonus + waiting_lift_b)
        late_b = 0.28 if (obs.tour >= 7 or obs.post_early_victory) else 0.0
        if v74_sommeil_push and obs.count_rooted_reves() + 1 >= cfg.sommeil_required_reves() and cfg.sommeil_closing_policy == SOMMEIL_CLOSING_ASAP:
            return weights.recall_open_covered_base + 1.25 * per_def + 0.55
        if v74_sommeil_push and free_open:
            return weights.recall_open_covered_base + 1.15 * per_def + 0.30 + late_b
        if free_open:
            return weights.recall_open_covered_base + 1.05 * per_def + late_b
        return weights.recall_open_default_base + 0.65 * per_def

    tile_v = score_tile_construction_trees(obs, cfg, tile_id, res_val, trig_vals, weights)

    if constructors == 1:
        return (
            weights.lisiere_complete_base
            + tile_v * weights.lisiere_complete_mult
            + lib_bonus
            + (0.45 if is_held else 0.0)
        )
    if is_held:
        return weights.lisiere_solo_held_base + 0.55 * tile_v
    if tile_v >= 1.00 and free_open:
        return weights.lisiere_open_covered_base + 1.15 * tile_v + lib_bonus
    sab_free = (
        free_open
        if (obs.paravents_ouverts and obs.step < STEP_3_2_REVEAL)
        else belief.drew_sabotage_or_none
    )
    if sab_free and tile_v >= 0.65:
        return 0.85 * weights.lisiere_open_covered_base + tile_v + lib_bonus
    return weights.lisiere_open_default_base + 0.85 * tile_v + lib_bonus


def score_depot_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    *,
    is_held: bool = False,
    is_first_defender: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
    res_val: dict[str, float] | None = None,
    trig_vals: tuple[float, ...] | None = None,
) -> float:
    """Valeur en équivalent-arbres d'une pose sur le Dépôt de Sabotage v7.0."""
    if obs.depot_sabotage_stock <= 0:
        return 0.0
    raw_occ = obs.depot_total_occupancy
    occ = max(0, raw_occ - 1) if is_held else raw_occ
    if occ >= DEPOT_CAP:
        return 0.0
    if obs.tour >= 8:
        return 0.05
    if res_val is None or trig_vals is None:
        res_val, trig_vals = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)

    sab_v = res_val["RES_DILUTION_SABOTAGE"]
    if obs.gardien_upright_at_case(TRIG_SABOTAGE):
        sab_v += 0.55 * trig_vals[TRIG_SABOTAGE - 1]

    # À 3J, lorsque 2 Défenseurs remplissent le Dépôt (0 Insecte dedans), le 2e est libéré sur son rayon !
    has_3j_bonus = obs.n_players == 3 and obs.depot_insects == 0
    bonus_3j = weights.depot_3j_bonus if has_3j_bonus else 0.0
    ins_partner_b = weights.depot_insect_partner_bonus if obs.depot_insects >= 1 else 0.0

    if occ == 1:
        return (
            weights.depot_complete_base
            + 0.95 * sab_v
            + bonus_3j
            + ins_partner_b
            + (0.42 if is_held else 0.0)
        )
    if is_held:
        return weights.depot_solo_held_base + 0.35 * sab_v
    if _is_free_for_proactive_open(obs, cfg, belief, is_first_defender=is_first_defender):
        return weights.depot_open_covered_base + 0.85 * sab_v + 0.45 * bonus_3j
    if is_first_defender and obs.tour <= 4:
        return weights.depot_open_default_base + 0.60 * sab_v + 0.35 * bonus_3j
    return weights.depot_open_default_base + 0.45 * sab_v


def score_reve_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    case_c: int,
    *,
    is_held: bool = False,
    is_first_defender: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Valeur en équivalent-arbres d'une pose sur le Rêve en case `case_c` en v7.0..v7.4."""
    r_num_here = obs.reve_at_case(case_c)
    if r_num_here <= 0:
        return 0.0

    is_v74_som = is_v7_4_early_end_mode(cfg.early_end_mode)
    req_som = cfg.sommeil_required_reves()
    v74_som_open = (
        is_v74_som
        and not obs.post_early_victory
        and cfg.nb_peuples_oniriques >= 1
        and obs.count_rooted_reves() < req_som
        and obs.tour <= 7
    )

    # En v7.4, éviter de poser un Défenseur d'activation sur un Rêve au rang 1 déjà en cours de rappel !
    if case_c == 1 and cfg.repousse_mode == REPOUSSE_MODE_PAID_2DEF:
        tid_r1 = f"R{r_num_here}"
        for sl_i in range(2 * obs.n_players):
            t_sl_i, st_sl_i, cnt_sl_i = obs.lisiere_tile_info(sl_i)
            if t_sl_i == tid_r1 and st_sl_i == LISIERE_CONSTRUCTED and cnt_sl_i >= 1:
                return 0.05

    own_seat = obs.observer_seat
    own_hand = obs.hand_of(own_seat)
    own_card = own_hand.card
    own_def1_r = obs.player_def1_reve_case(own_seat)
    own_def2_r = obs.player_def2_reve_case(own_seat)
    already_self_cancelled = (not is_first_defender) and (own_def1_r == case_c)
    own_hits_reve = (
        (not already_self_cancelled)
        and own_card is not None
        and 1 <= own_card <= 2 * obs.n_players
        and own_hand.lecture_m == case_c
    )

    total_on_case = obs.reve_activation_defenders(case_c)
    own_cur = (1 if (is_first_defender and own_def1_r == case_c) else 0) + (
        1 if (not is_first_defender and own_def2_r == case_c) else 0
    )
    allies = max(0, total_on_case - own_cur)

    # Bonus de glissement Chant (H) & pouvoirs de marche vers le rang 1 en v7.4
    sommeil_closed_v73 = cfg.early_end_mode == EARLY_END_V7_3 and obs.count_rooted_reves() >= 1
    chant_bonus = 0.0
    if (
        cfg.accessories_enabled
        and cfg.peuples[own_seat] == "H"
        and case_c > 1
        and obs.reve_at_case(case_c - 1) == 0
        and allies == 0
    ):
        if obs.post_early_victory or sommeil_closed_v73:
            chant_bonus = 0.20
        elif v74_som_open and obs.tour <= 6:
            chant_bonus = weights.reve_chant_glide_trees * (2.05 if case_c == 2 else 1.45)
        else:
            chant_bonus = weights.reve_chant_glide_trees * (1.45 if obs.tour >= 4 else 0.90)

    march_power_bonus = 0.0
    if v74_som_open and obs.tour <= 6 and allies == 0:
        tid_here = obs.piste_tactiques[case_c - 1].tile_id
        if is_tile_text_active(cfg, tid_here):
            can_slide_left = case_c > 1 and obs.reve_at_case(case_c - 1) == 0
            if tid_here == "R4" and case_c <= 2:
                has_other_right = any(
                    obs.reve_at_case(c_q) > 0 for c_q in range(case_c + 1, TRACK_LEN + 1)
                )
                if has_other_right:
                    march_power_bonus = 0.72 if case_c == 1 else 0.50
            elif tid_here in ("R1", "R2", "R3", "R4", "R5", "R8", "R9", "R10") or (
                tid_here == "R7" and cfg.r7_choice_slide_or_alter
            ):
                if can_slide_left:
                    march_power_bonus = 0.62 if case_c == 2 else 0.36
                elif tid_here in ("R5", "R9", "R10") and obs.reve_at_case(1) == 0:
                    march_power_bonus = 0.55

    trig_reve_b = (
        weights.reve_trig_trees
        if (obs.gardien_upright_at_case(TRIG_REVE) and allies == 0)
        else 0.0
    )

    def _eval_stifled_machine_val(
        ray: int,
        m_type: int,
        *,
        include_first_def_bonuses: bool,
        ally_mult: float,
        include_patron_stake: bool = False,
    ) -> float:
        pos, st = obs.machine_pos_status(ray, m_type)
        first_b = (trig_reve_b + chant_bonus + march_power_bonus) if include_first_def_bonuses else 0.0
        if st != MACHINE_STATUS_NORMAL or pos <= 0:
            return 0.35 + first_b

        spec = cfg.tactique_spec(case_c)
        is_chg = is_tactique_charge(case_c, obs.tour) or is_r8_charge_at_rank_obs(obs, cfg, case_c)
        eff_red = 0 if is_chg else obs.machine_effective_rouges(ray, m_type)
        bleus = (
            0
            if (is_chg and ignores_blue_in_charge_mode(cfg.charge_mode))
            else obs.machines[ray * 2 + m_type].bleus
        )

        r7_here = is_r7_active_at_rank_obs(obs, cfg, case_c)
        target_ps = list(resolve_tactique_targets_obs(obs, cfg, ray, pos, case_c))

        saved_trees = 0.0
        any_breach = False
        any_tree_cut = False
        for tp in target_ps:
            defs_tp = obs.parcel_defenseurs(ray, tp)
            ins_tp = obs.parcel_insectes(ray, tp)
            seuil_tp = max(1, cfg.seuil_base_parcel(tp) + eff_red - bleus + spec.mod_seuil)
            if obs.parcel_piege(ray, tp) == PIEGE_ACTIF:
                saved_trees += weights.reve_piege_saved_trees
            elif defs_tp + ins_tp >= seuil_tp:
                manque = max(0, seuil_tp - defs_tp)
                saved_trees += 0.20 + weights.insect_saved_trees * min(ins_tp, manque)
            else:
                arbres = obs.parcel_arbres(ray, tp)
                any_breach = True
                if arbres >= 1:
                    any_tree_cut = True
                if m_type == MACHINE_ABATTEUSE:
                    saved_trees += float(arbres) * 2.15 + (0.65 if seuil_tp >= 2 else 0.20)
                else:
                    saved_trees += (
                        float(min(1, arbres)) * 2.15
                        + (weights.route_penalty_trees if arbres <= 1 else 0.0)
                        + (0.65 if seuil_tp >= 2 else 0.22)
                    )

        if not target_ps:
            return 0.22 + first_b
        if spec.avancee > 0:
            if r7_here:
                saved_trees -= weights.reve_r7_recul_penalty
            else:
                saved_trees += weights.reve_advance_trees
        would_gain_charge = (
            bool(target_ps) if is_systematic_charge_mode(cfg.charge_mode) else any_breach
        )
        if is_chg and would_gain_charge:
            saved_trees += weights.charge_penalty_for_tour(obs.tour)
        if (
            include_patron_stake
            and any_tree_cut
            and cfg.patron_enabled
            and obs.mode >= 2
            and len(belief.ray_inspection_prob) > ray
            and belief.ray_inspection_prob[ray] > 0.01
        ):
            ray_p = cfg.peuples[ray]
            gov_cnt = sum(
                1
                for sl_g in range(2 * obs.n_players)
                if obs.lisiere_tile_info(sl_g)[1] == LISIERE_CONSTRUCTED
                and SYNERGY_META[cfg.lisiere_slots[sl_g]][1] == ray_p
            )
            if gov_cnt > 0:
                saved_trees += belief.ray_inspection_prob[ray] * 1.65 * float(gov_cnt)
        saved_trees += first_b

        if not obs.post_early_victory and any_breach and obs.is_eveil_gardiens_victory():
            saved_trees *= 1.55

        flex = (
            (weights.reve_flex_21_trees if ray != own_seat else 0.45 * weights.reve_flex_21_trees)
            if is_first_defender
            else 0.0
        )
        val = (weights.reve_base_trees + saved_trees + flex) * ally_mult
        if is_held:
            val += 0.45
        return val

    # Paravents ouverts avant 3.2 (Régime B / B2_OPEN) : allocation croisée sur TOUTES les attaques
    # ouvertes touchant ce Rêve (alliés + Patron Cas A) dans l'ordre exact d'annulation 3.2 !
    if obs.paravents_ouverts and obs.step < STEP_3_2_REVEAL:
        cur_defs_before = max(0, total_on_case - 1) if is_held else total_on_case
        open_pre = extract_open_pre_reveal_attacks(obs, cfg)
        entries_c = open_pre.entries_by_rank[case_c - 1]
        if entries_c:
            ranked_entries = sorted(
                entries_c,
                key=lambda e: machine_threat_key_3_2(e[0], e[4], e[5], e[6]),
                reverse=True,
            )
            if cur_defs_before < len(ranked_entries):
                _s_t, _c_t, ray_t, mt_t, _pos_t, _st_t, _red_t = ranked_entries[cur_defs_before]
                return _eval_stifled_machine_val(
                    ray_t,
                    mt_t,
                    include_first_def_bonuses=(cur_defs_before == 0),
                    ally_mult=1.0,
                    include_patron_stake=True,
                )
            return 0.15 - (0.35 if is_held else 0.0)

    if own_hits_reve and own_card is not None:
        ray, m_type = unpack_machine_card(own_card)
        ally_mult = 1.0 if allies == 0 else (weights.reve_ally_decay**allies)
        return _eval_stifled_machine_val(
            ray,
            m_type,
            include_first_def_bonuses=True,
            ally_mult=ally_mult,
            include_patron_stake=False,
        )

    # Pose proactive pour glisser un Rêve via Chant (H) / pouvoir de marche / TRIG_REVE / texte actif
    if (
        allies == 0
        and _is_free_for_proactive_open(obs, cfg, belief, is_first_defender=is_first_defender)
        and (chant_bonus > 0.0 or trig_reve_b > 0.0 or march_power_bonus > 0.0)
    ):
        p_rk = belief.reve_open_prob_by_rank[case_c - 1]
        proactive = 0.65 + chant_bonus + trig_reve_b + march_power_bonus + 0.90 * p_rk
        if is_tile_text_active(cfg, obs.piste_tactiques[case_c - 1].tile_id):
            proactive += 0.40
        return proactive + (0.25 if is_held else 0.0)

    head_cap = max(2, cfg.sommeil_required_reves()) if cfg.early_end_mode == EARLY_END_V7_3 else 2
    if (
        not obs.post_early_victory
        and not sommeil_closed_v73
        and is_first_defender
        and case_c <= head_cap
        and allies == 0
        and obs.tour >= cfg.early_end_min_tour()
        and belief.drew_sabotage_or_none
    ):
        p_rk = belief.reve_open_prob_by_rank[case_c - 1]
        if p_rk >= 0.48:
            return weights.reve_speculative_trees + 1.45 * p_rk

    return 0.25 - (0.30 if is_held else 0.0)


def score_target_b2_trees(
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
    """Évaluateur unifié B2 v7.0 retournant l'espérance en arbres marginalement sauvés."""
    res_val, trig_vals = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)
    kind = target[0]

    if kind == "FORET":
        return score_forest_marginal_trees(
            obs,
            cfg,
            belief,
            int(target[1]),
            int(target[2]),
            is_held=is_held,
            is_first_defender=is_first_defender,
            weights=weights,
            trig_vals=trig_vals,
            infer_ally_signals=infer_ally_signals,
            emit_private_signals=emit_private_signals,
        )
    if kind == "LISIERE":
        return score_lisiere_marginal_trees(
            obs,
            cfg,
            belief,
            int(target[1]),
            is_held=is_held,
            is_first_defender=is_first_defender,
            weights=weights,
            res_val=res_val,
            trig_vals=trig_vals,
        )
    if kind == "DEPOT":
        return score_depot_marginal_trees(
            obs,
            cfg,
            belief,
            is_held=is_held,
            is_first_defender=is_first_defender,
            weights=weights,
            res_val=res_val,
            trig_vals=trig_vals,
        )
    if kind == "REVE_ACTIVATION":
        return score_reve_marginal_trees(
            obs,
            cfg,
            belief,
            int(target[1]),
            is_held=is_held,
            is_first_defender=is_first_defender,
            weights=weights,
        )
    return 0.0
