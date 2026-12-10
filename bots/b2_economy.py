"""Économie unifiée de B2 V8.0 en monnaie unique « arbres marginalement sauvés » (100 % stdlib PyPy 3.11).

Centralise toutes les constantes d'équilibrage de B2 dans `B2Weights` (< 100 paramètres nommés),
exprimées en équivalent-arbres (`1.0` = 1 arbre marginalement sauvé, `TREE_SCORE_UNIT = 100.0`),
ainsi que les deux postures contrastées du Référentiel d'Évaluation V8 (§ 1.2.1 & § 4.2) :
- `COURSE_B2_WEIGHTS` (`B_Course` : course prioritaire aux victoires anticipées Sommeil / Éveil) ;
- `PREPA_B2_WEIGHTS` (`B_Prepa` : préparation / thésaurisation pure sans parer les percées).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Any, ClassVar

from bots.belief_and_ticks import (
    BeliefSummary,
    any_tile_text_active,
    is_tile_text_active,
    resolve_v8_strike_target_obs,
)
from engine.state import (
    CAMPEMENT_CAP,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    GARDIEN_ALLOWED_ICONS,
    LISIERE_CONSTRUCTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PIEGE_ACTIF,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    V9_TRIG_ENTRAIDE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_PARADE,
    V9_TRIG_TO_CASES,
    GameConfig,
    PlayerObservation,
    col_advances_towards_heart,
    unpack_machine_card,
    v9_gardien_trigger_of_tile,
    v9_tactic_advances_towards_heart,
)

__all__ = (
    "ALL_ACTIVE_RESOURCES",
    "COURSE_B2_WEIGHTS",
    "DEFAULT_B2_WEIGHTS",
    "PREPA_B2_WEIGHTS",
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
    "load_economie_catalog_from_sources",
    "score_depot_marginal_trees",
    "score_forest_marginal_trees",
    "score_lisiere_marginal_trees",
    "score_reve_marginal_trees",
    "score_target_b2_trees",
    "score_tile_construction_trees",
    "score_tile_recall_trees",
)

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


@dataclass(frozen=True, slots=True)
class B2Weights:
    """Constantes économiques de B2 V8.0 (< 100 paramètres nommés), en équivalent-arbres."""

    # --- 1. Forêt, Dernier Rempart (Coupe rase), Patron & Accalmie (18 paramètres) ---
    forest_base_trees: float = 0.34
    forest_trapped_base_trees: float = 0.14
    route_penalty_trees: float = 1.35
    coupe_rase_extra_trees: float = 1.55
    charge_penalty_early: float = 0.78
    charge_penalty_mid: float = 0.58
    charge_penalty_late: float = 0.28
    insect_saved_trees: float = 0.44
    souche_saved_trees: float = 0.30
    own_ray_trees: float = 0.14
    nid_base_trees: float = 0.65
    coop_gap2_share: float = 0.72
    coop_gap2_held_share: float = 0.55
    coop_gap3_share: float = 0.36
    held_completion_bonus: float = 0.32
    accalmie_complete_trees: float = 0.92
    accalmie_stage_trees: float = 0.22
    eveil_zero_breach_mult: float = 2.15

    # --- 2. Ressources & Piste des Gardiens (15 paramètres) ---
    res_arbre_w: float = 1.00
    res_souche_w: float = 0.28
    res_defenseur_w: float = 0.50
    res_piege_w: float = 0.80
    res_insecte_w: float = 0.44
    res_seuil_w: float = 0.45
    res_bleu_w: float = 0.00
    res_rouge_w: float = 0.00
    res_pos_mach_w: float = 0.55
    res_pos_piste_w: float = 0.58
    sabotage_turn1_trees: float = 1.75
    sabotage_decay_exp: float = 1.15
    trig_open_trees: float = 0.32
    trig_chain_share: float = 0.24
    econ_output_share: float = 0.22

    # --- 3. Construction de Tuiles (Frontières V8) & Repousse (15 paramètres) ---
    lisiere_complete_base: float = 1.18
    lisiere_complete_mult: float = 0.60
    lisiere_solo_held_base: float = 0.30
    lisiere_open_covered_base: float = 0.88
    lisiere_open_default_base: float = 0.32
    lisiere_reve_struct: float = 0.88
    lisiere_croissance_struct: float = 1.02
    lisiere_gardien_eveil_struct: float = 0.52
    lisiere_gardien_mode4_struct: float = 0.36
    recall_complete_base: float = 0.50
    recall_open_covered_base: float = 0.45
    recall_open_default_base: float = 0.15
    recall_solo_held_base: float = 0.18
    early_victory_drive: float = 0.30
    patron_shield_trees: float = 0.95

    # --- 4. Le Campement (6 paramètres) ---
    depot_complete_base: float = 1.48
    depot_open_covered_base: float = 1.02
    depot_open_default_base: float = 0.36
    depot_solo_held_base: float = 0.30
    depot_3j_bonus: float = 0.35
    depot_insect_partner_bonus: float = 0.25

    # --- 5. Défense des Rêves, Tambour/Chant & Envoûtement (10 paramètres) ---
    reve_base_trees: float = 0.92
    reve_advance_trees: float = 0.48
    reve_piege_saved_trees: float = 0.35
    reve_trig_trees: float = 0.35
    reve_flex_21_trees: float = 0.38
    reve_chant_glide_trees: float = 0.52
    reve_speculative_trees: float = 1.25
    reve_ally_decay: float = 0.85
    reve_r7_recul_penalty: float = 0.00
    reve_envoutement_trees: float = 0.88

    # --- 6. Posture globale de parade vs thésaurisation (2 paramètres) ---
    forest_parade_mult: float = 1.00
    hoard_active_tiles_bias: float = 0.00

    def charge_penalty_for_tour(self, tour: int) -> float:
        if tour <= 2:
            return self.charge_penalty_early
        if tour <= 5:
            return self.charge_penalty_mid
        if tour <= 7:
            return self.charge_penalty_late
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

# Posture B_Course (§ 1.2.1 & § 4.2) : course agressive aux victoires anticipées Sommeil / Éveil
COURSE_B2_WEIGHTS: B2Weights = replace(
    DEFAULT_B2_WEIGHTS,
    forest_parade_mult=0.78,
    early_victory_drive=2.85,
    eveil_zero_breach_mult=3.20,
    lisiere_complete_base=2.05,
    lisiere_complete_mult=0.75,
    lisiere_open_covered_base=1.65,
    lisiere_open_default_base=0.82,
    lisiere_reve_struct=1.50,
    lisiere_croissance_struct=1.55,
    lisiere_gardien_eveil_struct=1.45,
    lisiere_gardien_mode4_struct=0.75,
    reve_chant_glide_trees=1.20,
    reve_base_trees=1.28,
)

# Posture B_Prepa (§ 1.2.1 & § 4.2) : préparation / thésaurisation pure sans parer les percées en forêt
PREPA_B2_WEIGHTS: B2Weights = replace(
    DEFAULT_B2_WEIGHTS,
    forest_parade_mult=0.04,
    forest_base_trees=0.02,
    coupe_rase_extra_trees=0.05,
    route_penalty_trees=0.05,
    eveil_zero_breach_mult=1.0,
    early_victory_drive=0.15,
    hoard_active_tiles_bias=2.50,
    lisiere_complete_base=2.60,
    lisiere_open_covered_base=2.10,
    lisiere_open_default_base=1.60,
    depot_complete_base=2.40,
    depot_open_covered_base=1.90,
    depot_open_default_base=1.45,
)


@dataclass(frozen=True, slots=True)
class EconomieNode:
    """Nœud immuable du catalogue de tuiles V8 (`tiles_canon_v8_0.json` ou fallback embarqué)."""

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


def _build_neutral_v8_nodes() -> dict[tuple[str, str], EconomieNode]:
    nodes: dict[tuple[str, str], EconomieNode] = {}
    for slot_id, (fam, gov, _num) in SYNERGY_META.items():
        cab = GARDIEN_ALLOWED_ICONS.get(slot_id, ())
        nodes[(slot_id, "A")] = EconomieNode(
            slot_id=slot_id,
            profile="A",
            famille=fam,
            peuple_origine=gov,
            role="SOCLE_NEUTRE_V8",
            portee="FRONTIERE",
            is_law=False,
            cablage=cab,
            inputs_requis=("RES_SOUCHE",),
            outputs_produits=("RES_ARBRE",),
        )
    return nodes


def load_economie_catalog_from_sources(
    *,
    v8_canon_path: Path | None = None,
    v7_canon_path: Path | None = None,
    spec_bundle_path: Path | None = None,
) -> dict[tuple[str, str], EconomieNode]:
    """Charge le catalogue `EconomieNode` depuis `tiles_canon_v8_0.json` (ou repli embarqué sans fichier)."""
    _ = (v7_canon_path, spec_bundle_path)
    root_dir = Path(__file__).resolve().parent.parent
    c_path = (
        v8_canon_path
        if v8_canon_path is not None
        else (root_dir / "contracts" / "tiles_canon_v8_0.json")
    )
    if c_path.is_file():
        raw = json.loads(c_path.read_text(encoding="utf-8"))
        nodes: dict[tuple[str, str], EconomieNode] = {}
        for slot_id, t_val in raw.get("tuiles_ciblees", {}).items():
            if isinstance(t_val, dict):
                sid = str(slot_id)
                fam, gov, _ = SYNERGY_META.get(sid, ("GARDIEN", "M", 1))
                nodes[(sid, "A")] = EconomieNode(
                    slot_id=sid,
                    profile="A",
                    famille=str(t_val.get("famille", fam)),
                    peuple_origine=str(t_val.get("gouverneur") or t_val.get("origine") or gov),
                    role="SOCLE_NEUTRE_V8",
                    portee="FRONTIERE",
                    is_law=str(t_val.get("fenetre_autorisee", "")) == "LOI_PASSIVE",
                    cablage=GARDIEN_ALLOWED_ICONS.get(sid, ()),
                    inputs_requis=("RES_SOUCHE",),
                    outputs_produits=("RES_ARBRE",),
                )
        if nodes:
            return nodes
    return _build_neutral_v8_nodes()


def get_economie_catalog() -> dict[tuple[str, str], EconomieNode]:
    if _EconomieCache.catalog is not None:
        return _EconomieCache.catalog
    _EconomieCache.catalog = load_economie_catalog_from_sources()
    return _EconomieCache.catalog


def estimate_expected_gardien_triggers(
    obs: PlayerObservation,
    cfg: GameConfig,
    icon_code: int,
) -> float:
    """Probabilité estimée par tour que l'icône/déclencheur `icon_code` s'allume sur La Piste des Gardiens."""
    if cfg.nb_animaux_sauvages <= 0:
        return 0.0
    if cfg.is_v90:
        if icon_code == V9_TRIG_PARADE:
            return 0.88
        if icon_code == V9_TRIG_FURTIVITE:
            traps_on_board = obs.count_r_traps_on_board()
            sab_in_cycle = obs.public_saboteurs_in_cycle_count()
            return min(
                0.88,
                0.22
                + 0.22 * float(traps_on_board)
                + 0.20 * float(sab_in_cycle)
                + (0.18 if "R" in cfg.peuples else 0.0),
            )
        if icon_code == V9_TRIG_ENTRAIDE:
            return 0.84
        return 0.0
    if icon_code == TRIG_PARADE:
        return 0.88
    if icon_code == TRIG_ALERTE:
        return 0.62
    if icon_code == TRIG_PIEGEAGE:
        traps_on_board = sum(
            1
            for r in range(obs.n_players)
            for p in range(1, cfg.p_max + 1)
            if not obs.is_route(r, p) and obs.parcel_piege(r, p) == PIEGE_ACTIF
        )
        return min(0.82, 0.25 + 0.18 * traps_on_board + (0.18 if "R" in cfg.peuples else 0.0))
    if icon_code == TRIG_SABOTAGE:
        return min(0.75, 0.18 * obs.sabotage_in_circulation)
    if icon_code == TRIG_REVE:
        active_reves = sum(1 for c in range(1, TRACK_LEN + 1) if obs.reve_at_case(c) > 0)
        return min(0.85, 0.42 * active_reves) if cfg.nb_peuples_oniriques > 0 else 0.0
    if icon_code == TRIG_INSECTE:
        if not cfg.has_insectes_peuple:
            return 0.0
        nids_on = sum(
            1
            for r in range(obs.n_players)
            for p in range(1, cfg.p_max + 1)
            if obs.parcel_has_nid(r, p)
        )
        ins_board = sum(
            obs.parcel_insectes(r, p)
            for r in range(obs.n_players)
            for p in range(1, cfg.p_max + 1)
        )
        return min(0.95, 0.90 if nids_on >= 1 else (0.30 * min(2, ins_board)))
    return 0.25


def compute_b2_resource_and_trigger_values_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> tuple[dict[str, float], tuple[float, ...]]:
    """Calcule les valeurs marginales en équivalent-arbres des ressources et déclencheurs Gardiens."""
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

    fragile_parcels = 0
    total_insects = 0
    for r in range(n):
        for p in range(1, p_max + 1):
            if obs.is_route(r, p):
                continue
            total_insects += obs.parcel_insectes(r, p)
            if obs.parcel_arbres(r, p) <= 1 or obs.is_dernier_rempart(r, p):
                fragile_parcels += 1

    frag_scale = 0.03 * fragile_parcels
    res_val: dict[str, float] = {
        "RES_ARBRE": weights.res_arbre_w + frag_scale,
        "RES_SOUCHE": weights.res_souche_w,
        "RES_DEFENSEUR": weights.res_defenseur_w + 0.5 * frag_scale,
        "RES_PIEGE": weights.res_piege_w,
        "RES_INSECTE": weights.res_insecte_w * (1.20 if total_insects < 3 else 0.85),
        "RES_SEUIL_PARADE": weights.res_seuil_w + 0.4 * frag_scale,
        "RES_JETON_BLEU": 0.0,
        "RES_JETON_ROUGE": 0.0,
        "RES_DILUTION_SABOTAGE": weights.sabotage_value_for_tour(tour),
        "RES_POSITION_MACHINE": weights.res_pos_mach_w + 0.4 * frag_scale,
        "RES_POSITION_PISTE": weights.res_pos_piste_w * weights.early_victory_drive,
    }

    # Valeur d'inclinaison d'un Gardien droit : ouvre son Enracinement à l'Accalmie !
    trig_val = [0.04] * (TRACK_LEN + 1)
    if obs.mode >= 2 and cfg.nb_animaux_sauvages >= 1:
        g_rep, _r_rep, n_rep = obs.count_rooted_by_family()
        if cfg.is_v90:
            need_eveil = (
                not obs.post_early_victory
                and obs.tour <= 6
                and g_rep < cfg.eveil_required_threshold()
            )
            eveil_bonus = 0.42 * weights.early_victory_drive if need_eveil else 0.0
            for t in (V9_TRIG_PARADE, V9_TRIG_FURTIVITE, V9_TRIG_ENTRAIDE):
                c1, c2 = V9_TRIG_TO_CASES[t]
                has_up = any(
                    obs.piste_gardiens[c - 1].gardien_num > 0 and not obs.piste_gardiens[c - 1].tilted
                    for c in (c1, c2)
                )
                if has_up:
                    trig_val[t] = weights.trig_open_trees + eveil_bonus
        else:
            need_eveil = (
                not obs.post_early_victory
                and obs.tour <= 7
                and (g_rep + min(1, n_rep)) < cfg.eveil_required_threshold()
            )
            eveil_bonus = 0.42 * weights.early_victory_drive if need_eveil else 0.0
            for c in range(1, TRACK_LEN + 1):
                g_slot = obs.piste_gardiens[c - 1]
                if g_slot.gardien_num > 0 and not g_slot.tilted:
                    trig_val[c] = weights.trig_open_trees + eveil_bonus

    trigs_tuple = tuple(trig_val[1:])
    _EconomieCache.last_obs = obs
    _EconomieCache.last_cfg = cfg
    _EconomieCache.last_weights = weights
    _EconomieCache.last_res = res_val
    _EconomieCache.last_trigs = trigs_tuple
    return res_val, trigs_tuple


def is_own_hand_covered(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
) -> bool:
    """Vrai si la pioche privée du joueur n'engendre aucune frappe non couverte ce tour."""
    if belief.drew_sabotage_or_none or belief.own_machine_cancelled_by_reve:
        return True
    h = obs.hand_of(obs.observer_seat)
    if h.card is None:
        return True
    no_blank = cfg.is_v81_or_v90
    if 1 <= h.card <= 12:
        rm, mt = unpack_machine_card(h.card)
        pos, st = obs.machine_pos_status(rm, mt)
        if st == MACHINE_STATUS_RETIRED or pos <= 0 or (
            (not no_blank) and obs.machine_has_alteration(rm, mt)
        ):
            return True
        col = h.lecture_m or (h.d1 or 0)
        if not (1 <= col <= 6):
            return True
        if obs.reve_at_case(col) > 0 and obs.reve_choke_capacity(col) >= 1:
            return True
        res = resolve_v8_strike_target_obs(obs, cfg, rm, pos, col, m_type=mt)
        if res is None:
            return True
        tr, tp, seuil, _sdr, t_is_dr = res
        if (not no_blank) and mt == MACHINE_ABATTEUSE and obs.parcel_arbres(tr, tp) == 0 and not t_is_dr:
            return True
        if obs.parcel_piege(tr, tp) == PIEGE_ACTIF:
            return True
        return (obs.parcel_defenseurs(tr, tp) + obs.parcel_insectes(tr, tp)) >= seuil
    return False


def _repousse_expected_stump_gain(
    obs: PlayerObservation,
    cfg: GameConfig,
    tile_id: str,
) -> float:
    """Gain attendu de conversion de Souches du verso Repousse `[2]`, `[1+1]` ou `[1]` de `tile_id`."""
    motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tile_id]
    a_orig = 2 if motif == "[2]" else 1
    a_vois = 1 if motif == "[1+1]" else 0
    s_orig = cfg.seat_of_peuple(orig_p)
    s_vois = cfg.seat_of_peuple(vois_p)

    def _ray_potential_stumps(ray: int | None, cap_q: int) -> float:
        if ray is None or cap_q <= 0 or obs.is_ray_razed(ray):
            return 0.0
        cur_stumps = sum(
            obs.parcel_souches(ray, p)
            for p in range(1, cfg.p_max + 1)
            if not obs.is_route(ray, p)
        )
        cur_trees = sum(
            obs.parcel_arbres(ray, p)
            for p in range(1, cfg.p_max + 1)
            if not obs.is_route(ray, p)
        )
        # Même si peu de Souches existent au Tour t, les Abatteuses en créeront d'ici la fin de partie
        future_stumps = min(float(cur_trees), 0.32 * max(0, cfg.max_turns - obs.tour))
        return min(float(cap_q), float(cur_stumps) + future_stumps)

    return _ray_potential_stumps(s_orig, a_orig) + _ray_potential_stumps(s_vois, a_vois)


def evaluate_forest_marginal_breakdown(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    ray: int,
    p: int,
    *,
    is_first_defender: bool = False,
    is_held_spot: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> ForestMarginalBreakdown:
    """Évalue en équivalent-arbres le gain marginal d'un Défenseur sur la parcelle `(ray, p)`."""
    _ = is_first_defender
    if obs.is_route(ray, p):
        return ForestMarginalBreakdown(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -5.0)

    idx = ray * MAX_P + (p - 1)
    arbres = obs.parcel_arbres(ray, p)
    souches = obs.parcel_souches(ray, p)
    cur_defs = obs.parcel_defenseurs(ray, p)
    cur_ins = obs.parcel_insectes(ray, p)
    # Si on évalue le poste déjà occupé par Def2, comparer `cur_defs` vs `cur_defs - 1`
    defs_before = max(0, cur_defs - 1) if is_held_spot else cur_defs
    defs_after = cur_defs if is_held_spot else (cur_defs + 1)

    has_trap = obs.parcel_piege(ray, p) == PIEGE_ACTIF
    is_dr = obs.is_dernier_rempart(ray, p)
    s_prob = belief.parcel_strike_prob[idx]
    b_prob = belief.parcel_bulldo_prob[idx]
    seuil_exp = belief.parcel_expected_seuil[idx]
    _, trigs_val = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)
    no_blank = cfg.is_v81_or_v90
    is_v90 = cfg.is_v90

    if has_trap and s_prob < 1.15:
        # Un Piège couvre déjà une 1re frappe : l'utilité marginale immédiate est faible sauf double frappe probable
        base_tr = weights.forest_trapped_base_trees * weights.forest_parade_mult
        return ForestMarginalBreakdown(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, base_tr, 0.0, base_tr)

    eff_strike_p = max(0.0, s_prob - (0.90 if has_trap else 0.0))
    seuil_int = max(1, round(seuil_exp))
    tot_before = defs_before + cur_ins

    patron_cr_active = (
        is_v90
        and obs.patron_figurine_ray == ray
        and arbres >= 1
        and not cfg.v90_patron_no_coupe_rase
    )

    if is_dr or patron_cr_active:
        breach_trees_cost = (
            float(arbres)
            + weights.souche_saved_trees * float(souches)
            + weights.coupe_rase_extra_trees
            + weights.route_penalty_trees
        )
    else:
        p_bull_cond = min(1.0, b_prob / max(1e-6, s_prob)) if s_prob > 1e-6 else 0.45
        if no_blank:
            stump_loss = (
                weights.souche_saved_trees * float(min(1, souches))
                if cfg.v81_abatteuse_soft_stump_first
                else weights.souche_saved_trees
            )
            route_loss = (
                weights.route_penalty_trees
                if (arbres + souches) <= 1 and (not cfg.v81_abatteuse_soft_stump_first or souches >= 1)
                else 0.0
            )
            abatt_cost = 0.72 * float(arbres) + stump_loss + route_loss
        else:
            abatt_cost = 0.72 * float(arbres)
        bulldo_cost = (
            float(min(1, arbres))
            + weights.souche_saved_trees * float(souches + min(1, arbres))
            + (weights.route_penalty_trees if arbres <= 1 else 0.0)
        )
        breach_trees_cost = p_bull_cond * bulldo_cost + (1.0 - p_bull_cond) * abatt_cost

    # Protection contre le démontage par Le Patron sur `ray` (si percée abat >= 1 Arbre debout)
    insp_p = belief.ray_inspection_prob[ray] if belief.ray_inspection_prob else 0.0
    if insp_p > 0.05 and arbres >= 1:
        peuple_r = cfg.peuples[ray]
        has_active_gov_tile = any(
            obs.lisiere_tile_info(sl_i)[1] == LISIERE_CONSTRUCTED
            and SYNERGY_META[obs.lisiere_tile_info(sl_i)[0]][1] == peuple_r
            for sl_i in range(len(cfg.lisiere_slots))
        )
        if has_active_gov_tile:
            breach_trees_cost += insp_p * weights.patron_shield_trees

    # Multiplicateur d'Éveil imminent (zéro joker Nid en V8.1/V9.0)
    g_rep, _r_rep, n_rep = obs.count_rooted_by_family()
    eveil_req = cfg.eveil_required_threshold()
    eveil_jok = 0 if no_blank else min(1, n_rep)
    eveil_imminent = (
        not obs.post_early_victory
        and eveil_req > 0
        and obs.tour >= cfg.early_end_min_tour()
        and obs.tour <= (6 if is_v90 else 7)
        and not obs.tour_marker_tilted
        and (g_rep + eveil_jok) >= eveil_req
    )
    if eveil_imminent:
        breach_trees_cost *= weights.eveil_zero_breach_mult

    imm_saved = 0.0
    route_saved = 0.0
    cr_saved = 0.0
    ins_saved = 0.0
    souche_saved = 0.0
    trig_trees = 0.0
    coop_trees = weights.forest_base_trees + (weights.own_ray_trees if ray == obs.observer_seat else 0.0)

    gap = seuil_int - tot_before
    # Détecter l'appel muet d'un allié posant 1 Défenseur en forêt sur une parcelle à Seuil >= 2
    own_seat = obs.observer_seat
    p0_info = obs.player_def_loc_public(own_seat, 0)
    p1_info = obs.player_def_loc_public(own_seat, 1)
    own_here = (
        (p0_info[0] == "FORET" and int(p0_info[1]) == ray and int(p0_info[2]) == p)
        or (
            (not is_held_spot)
            and p1_info[0] == "FORET"
            and int(p1_info[1]) == ray
            and int(p1_info[2]) == p
        )
    )
    if (
        no_blank
        and belief.infer_ally_signals
        and not has_trap
        and defs_before >= 1
        and gap == 1
        and p >= 3
        and not own_here
    ):
        eff_strike_p = max(eff_strike_p, min(1.0, 0.45 + 0.55 * eff_strike_p))

    sweep_mult = 1.0
    if no_blank and s_prob >= 1.15:
        if has_trap:
            # Piège protège les Défenseurs en place pour bloquer la 2e frappe !
            coop_trees += 0.22
        elif cur_ins < seuil_int:
            # Sans Piège ni buffer d'Insectes, tous les Défenseurs rentrent en main dès la 1re frappe !
            sweep_mult = 0.76

    if eff_strike_p > 0.02:
        if gap == 1:
            # Ce Défenseur complète exactement le Seuil de parade !
            imm_saved = eff_strike_p * breach_trees_cost * sweep_mult
            if is_dr:
                route_saved = eff_strike_p * weights.route_penalty_trees * 0.25 * sweep_mult
                cr_saved = eff_strike_p * 0.35 * sweep_mult
            if is_v90:
                trig_trees = eff_strike_p * trigs_val[V9_TRIG_PARADE - 1]
                # Cumul Parade + Entraide si >= 2 Peuples distincts contribuent
                ally_present = (defs_before >= 1 and not own_here) or (
                    cur_ins > 0 and cfg.peuples[own_seat] != "I"
                )
                if ally_present:
                    trig_trees += eff_strike_p * trigs_val[V9_TRIG_ENTRAIDE - 1]
            else:
                trig_trees = eff_strike_p * trigs_val[TRIG_PARADE - 1]
            if is_held_spot:
                coop_trees += weights.held_completion_bonus
        elif gap <= 0 and cur_ins > 0 and defs_before < seuil_int:
            # La parade tenait déjà grâce à un Insecte, mais ce Défenseur économise 1 Insecte de l'Essaim !
            ins_saved = eff_strike_p * weights.insect_saved_trees
        elif gap == 2:
            # Appel coopératif 1/2 pour parer un Seuil 2, 3 ou 4 avec un allié !
            share = weights.coop_gap2_held_share if is_held_spot else weights.coop_gap2_share
            coop_trees += eff_strike_p * breach_trees_cost * share * sweep_mult
        elif gap == 3 and obs.n_players >= 4:
            coop_trees += eff_strike_p * breach_trees_cost * weights.coop_gap3_share * sweep_mult

    # Préparation d'Accalmie
    nid_trees = 0.0
    if obs.tour <= (6 if is_v90 else 7):
        has_machine_here = any(
            obs.machine_pos_status(ray, mt)[1] != MACHINE_STATUS_RETIRED
            and obs.machine_pos_status(ray, mt)[0] == p
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        )
        if is_v90:
            # 1. Pose / déplacement Piège R à l'Accalmie (1 Défenseur présent de tout Peuple sur parcelle sans machine ni Piège)
            if (
                "R" in cfg.peuples
                and cfg.accessories_enabled
                and not has_machine_here
                and not has_trap
                and defs_before == 0
                and p >= 3
                and (obs.r_trap_reserve >= 1 or obs.tour <= 5)
            ):
                coop_trees += 0.34
            # 2. Enracinement d'un Nid actif en Accalmie (T5..T6, max T6 avant décompte T7)
            if obs.parcel_has_nid(ray, p) and defs_before == 0 and obs.tour >= 5:
                nid_mult = 1.15 if obs.tour == 6 else 0.72
                nid_trees += weights.nid_base_trees * nid_mult
            # 3. Staging sans machine pour infiltration en Sabotage (T1..T4)
            if (
                not cfg.v90_disable_sabotage_sac
                and obs.tour <= 4
                and not obs.player_has_defender_in_sabotage_cycle(own_seat)
                and not has_machine_here
                and eff_strike_p < 0.20
                and defs_before == 0
            ):
                coop_trees += 0.22
        else:
            # 1. Piège personnel d'Accalmie (2 Défenseurs présents sur parcelle sans machine ni Piège)
            if (
                not has_machine_here
                and not has_trap
                and obs.ray_has_personal_trap_in_reserve(ray)
                and eff_strike_p < 0.25
            ):
                if defs_before == 1 and defs_after == 2:
                    coop_trees += weights.accalmie_complete_trees * (1.15 if p >= 3 else 0.75)
                elif defs_before == 0 and p >= 3:
                    coop_trees += weights.accalmie_stage_trees
            # 2. Croc agile à l'Accalmie (1 Défenseur présent suffit en V8 scellé !)
            if (
                "R" in cfg.peuples
                and not cfg.probe_croc_2def
                and not has_machine_here
                and not has_trap
                and defs_before == 0
                and p >= 4
                and obs.croc_parcel != (ray, p)
            ):
                coop_trees += 0.30
            # 3. Enracinement d'un Nid actif sur sa propre parcelle (besoin d'1 Défenseur à l'Accalmie)
            if obs.parcel_has_nid(ray, p) and defs_before == 0:
                want_nid_root = (
                    obs.tour >= 6
                    if cfg.is_v81
                    else (
                        (n_rep == 0 and not obs.post_early_victory and weights.early_victory_drive >= 1.0)
                        or obs.tour >= 6
                    )
                )
                if want_nid_root:
                    nid_mult = 0.75 if cfg.is_v81 else (1.35 if n_rep == 0 else 0.80)
                    nid_trees += weights.nid_base_trees * nid_mult
        # 4. Protection d'un Nid contre une Coupe rase / Route Forestière (qui le renverrait Recto sur sa frontière)
        if obs.parcel_has_nid(ray, p) and is_dr and eff_strike_p > 0.10 and gap in (1, 2):
            nid_trees += 0.75 * eff_strike_p

    raw_total = (
        imm_saved
        + route_saved
        + cr_saved
        + ins_saved
        + souche_saved
        + trig_trees
        + coop_trees
        + nid_trees
    ) * weights.forest_parade_mult

    return ForestMarginalBreakdown(
        immediate_trees_saved=imm_saved * weights.forest_parade_mult,
        route_avoided_trees=route_saved * weights.forest_parade_mult,
        charge_denied_trees=cr_saved * weights.forest_parade_mult,
        insect_saved_trees=ins_saved * weights.forest_parade_mult,
        souche_saved_trees=souche_saved * weights.forest_parade_mult,
        trigger_trees=trig_trees * weights.forest_parade_mult,
        coop_staging_trees=coop_trees * weights.forest_parade_mult,
        nid_trees=nid_trees * weights.forest_parade_mult,
        total_trees=raw_total,
    )


def score_forest_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    ray: int,
    p: int,
    *,
    is_first_defender: bool = False,
    is_held_spot: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    return evaluate_forest_marginal_breakdown(
        obs,
        cfg,
        belief,
        ray,
        p,
        is_first_defender=is_first_defender,
        is_held_spot=is_held_spot,
        weights=weights,
    ).total_trees


def score_tile_construction_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    tile_id: str,
    *,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Valeur intrinsèque en équivalent-arbres de construire `tile_id` (100 % physique sur tuiles neutres)."""
    fam, _gov, _num = SYNERGY_META[tile_id]
    rem_turns = max(1, cfg.max_turns - obs.tour + 1)
    rep_stumps = _repousse_expected_stump_gain(obs, cfg, tile_id)
    g_rep, r_rep, n_rep = obs.count_rooted_by_family()
    active_nids = sum(
        1
        for r in range(obs.n_players)
        for p in range(1, cfg.p_max + 1)
        if obs.parcel_has_nid(r, p)
    )
    active_reves = sum(1 for c in range(1, TRACK_LEN + 1) if obs.reve_at_case(c) > 0)

    if cfg.is_v90:
        if fam == FAMILLE_REVE:
            if obs.tour >= 7 and not is_tile_text_active(cfg, tile_id):
                return 0.02
            turns_active = max(0, 7 - obs.tour)
            choke_horizon = min(2.4, 0.52 * float(turns_active)) * (
                1.22 if "E" in cfg.peuples else 1.0
            )
            can_reach_rep = (obs.tour == 1) or any_tile_text_active(cfg)
            sommeil_need = (
                not obs.post_early_victory
                and cfg.nb_peuples_oniriques > 0
                and obs.tour <= 5
                and any_tile_text_active(cfg)
                and (r_rep + active_reves) < cfg.sommeil_required_threshold()
            )
            som_bonus = 1.15 * weights.early_victory_drive if sommeil_need else 0.12
            return (
                weights.lisiere_reve_struct
                + 0.48 * choke_horizon
                + (0.45 * rep_stumps if can_reach_rep else 0.0)
                + som_bonus
                + weights.hoard_active_tiles_bias
            )

        if fam == FAMILLE_CROISSANCE:
            spawn_val = 0.46 * min(5, rem_turns) * (1.15 if active_nids == 0 else 0.82)
            rep_val = 0.42 * rep_stumps if obs.tour <= 6 else 0.0
            return (
                weights.lisiere_croissance_struct
                + spawn_val
                + rep_val
                + 0.08
                + weights.hoard_active_tiles_bias
            )

        # FAMILLE_GARDIEN V9 : 1 déclencheur unique (Parade / Furtivité / Entraide) × 2 places
        if obs.tour >= 7 and not is_tile_text_active(cfg, tile_id):
            return 0.02
        v9_trig = v9_gardien_trigger_of_tile(tile_id)
        c1, c2 = V9_TRIG_TO_CASES[v9_trig]
        has_free_slot = (
            obs.piste_gardiens[c1 - 1].gardien_num == 0
            or obs.piste_gardiens[c2 - 1].gardien_num == 0
        )
        if not has_free_slot:
            return 0.02
        best_p_fire = estimate_expected_gardien_triggers(obs, cfg, v9_trig)
        if best_p_fire <= 0.01:
            return 0.05
        gap_ev = cfg.eveil_required_threshold() - (g_rep + obs.count_gardiens_on_track())
        eveil_need = (
            not obs.post_early_victory
            and cfg.nb_animaux_sauvages > 0
            and obs.tour <= 5
            and gap_ev > 0
        )
        ev_bonus = (
            0.58
            + weights.lisiere_gardien_eveil_struct * (0.65 + weights.early_victory_drive)
            + (0.28 if gap_ev == 1 else 0.0)
            if eveil_need
            else 0.25
        )
        return (
            weights.lisiere_gardien_mode4_struct
            + best_p_fire * (0.68 * rep_stumps + ev_bonus)
            + 0.20
            + weights.hoard_active_tiles_bias
        )

    _ = belief
    if fam == FAMILLE_REVE:
        if cfg.is_v81:
            choke_horizon = min(2.4, 0.50 * rem_turns) * (1.20 if "E" in cfg.peuples else 1.0)
            sommeil_need = (
                not obs.post_early_victory
                and cfg.nb_peuples_oniriques > 0
                and obs.tour <= 7
                and any_tile_text_active(cfg)
                and (r_rep + active_reves) < cfg.sommeil_required_threshold()
            )
            som_bonus = 1.15 * weights.early_victory_drive if sommeil_need else 0.20
        else:
            choke_horizon = min(3.2, 0.72 * rem_turns) * (1.20 if "E" in cfg.peuples else 1.0)
            if "H" in cfg.peuples:
                choke_horizon += 0.35
            sommeil_need = (
                not obs.post_early_victory
                and cfg.nb_peuples_oniriques > 0
                and obs.tour <= 7
                and (r_rep + active_reves + min(1, n_rep)) < cfg.sommeil_required_threshold()
            )
            som_bonus = 1.15 * weights.early_victory_drive if sommeil_need else 0.25
        return (
            weights.lisiere_reve_struct
            + 0.48 * choke_horizon
            + 0.42 * rep_stumps
            + som_bonus
            + weights.hoard_active_tiles_bias
        )

    if fam == FAMILLE_CROISSANCE:
        spawn_val = 0.46 * min(5, rem_turns) * (1.15 if active_nids == 0 else 0.82)
        if cfg.is_v81:
            joker_bonus = 0.10
        else:
            joker_need = (
                not obs.post_early_victory
                and obs.tour <= 7
                and n_rep == 0
                and active_nids == 0
            )
            joker_bonus = 1.10 * weights.early_victory_drive if joker_need else 0.20
        return (
            weights.lisiere_croissance_struct
            + spawn_val
            + 0.42 * rep_stumps
            + joker_bonus
            + weights.hoard_active_tiles_bias
        )

    # FAMILLE_GARDIEN : s'incline sur son icône puis s'enracine à l'Accalmie (+1 vers L'Éveil A + 1 + Repousse + bouclier Patron)
    icons = GARDIEN_ALLOWED_ICONS.get(tile_id, ())
    best_p_fire = max(
        (
            estimate_expected_gardien_triggers(obs, cfg, ic)
            for ic in icons
            if obs.piste_gardiens[ic - 1].gardien_num == 0
        ),
        default=0.0,
    )
    if best_p_fire <= 0.01:
        return 0.05
    eveil_jok_c = 0 if cfg.is_v81 else min(1, n_rep)
    eveil_need = (
        not obs.post_early_victory
        and cfg.nb_animaux_sauvages > 0
        and obs.tour <= 7
        and (g_rep + obs.count_gardiens_on_track() + eveil_jok_c) < cfg.eveil_required_threshold()
    )
    ev_bonus = weights.lisiere_gardien_eveil_struct * weights.early_victory_drive if eveil_need else 0.25
    return (
        weights.lisiere_gardien_mode4_struct
        + best_p_fire * (0.65 * rep_stumps + ev_bonus)
        + 0.20
        + weights.hoard_active_tiles_bias
    )


def score_tile_recall_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    _belief: BeliefSummary,
    tile_id: str,
    *,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """En V8/V9, utilisé uniquement comme utilitaire de Repousse potentielle à l'Accalmie/Dérive."""
    return _repousse_expected_stump_gain(obs, cfg, tile_id) * weights.res_arbre_w


def score_lisiere_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    slot_idx: int,
    *,
    is_first_defender: bool = False,
    is_held_spot: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Valeur marginale en équivalent-arbres d'un Défenseur posé sur la tuile Recto `slot_idx` à l'Étape 2."""
    _ = is_first_defender
    if obs.mode < 2 or slot_idx < 0 or slot_idx >= len(cfg.lisiere_slots):
        return 0.0
    tile_id, st_l, constructors = obs.lisiere_tile_info(slot_idx)
    if not cfg.can_place_defender_on_lisiere_status(st_l):
        return 0.0
    tile_val = score_tile_construction_trees(obs, cfg, belief, tile_id, weights=weights)
    if obs.tour >= cfg.max_turns:
        fam = SYNERGY_META[tile_id][0]
        if fam == FAMILLE_GARDIEN:
            return 0.02 if cfg.is_v90 else 0.08
        if cfg.is_v81_or_v90 and fam == FAMILLE_REVE and not is_tile_text_active(cfg, tile_id):
            return 0.02 if cfg.is_v90 else 0.05
        if fam == FAMILLE_CROISSANCE:
            tile_val *= 0.35 if cfg.is_v90 else 0.45

    eff_before = max(0, constructors - 1) if is_held_spot else constructors
    if eff_before >= 2:
        return 0.0
    if eff_before == 1:
        # Complétion 2/2 certaine à l'Étape 3 !
        entraide_b = 0.0
        if cfg.is_v90:
            own_s = obs.observer_seat
            own_on_slot = (1 if obs.player_def1_lisiere_slot(own_s) == slot_idx else 0) + (
                1 if obs.player_def2_lisiere_slot(own_s) == slot_idx else 0
            )
            if own_on_slot == 0:
                _, trigs_val = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)
                entraide_b = 0.55 * trigs_val[V9_TRIG_ENTRAIDE - 1]
        return weights.lisiere_complete_base + weights.lisiere_complete_mult * tile_val + entraide_b

    # Ouverture 0/2 -> 1/2 (appel à un co-bâtisseur ou auto-complétion en 2.2)
    if is_held_spot:
        return weights.lisiere_solo_held_base * 0.55
    covered = is_own_hand_covered(obs, cfg, belief)
    base_open = weights.lisiere_open_covered_base if covered else weights.lisiere_open_default_base
    # Ajuster par la disponibilité de partenaires ayant tiré Sabotage/Saboteur
    coop_boost = 1.0 + 0.35 * belief.p_neighbor_sabotage
    return (base_open + 0.34 * tile_val) * coop_boost


def score_depot_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    *,
    is_first_defender: bool = False,
    is_held_spot: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Valeur marginale en équivalent-arbres d'un Défenseur posé sur Le Campement (`Semer 1 Sabotage au sac`)."""
    _ = is_first_defender
    if cfg.is_v90:
        return 0.0
    if obs.campement_sabotage_stock <= 0 or obs.tour >= 8:
        return 0.02
    occ = obs.depot_total_occupancy
    eff_before = max(0, occ - 1) if is_held_spot else occ
    if eff_before >= CAMPEMENT_CAP:
        return 0.0

    sab_val = weights.sabotage_value_for_tour(obs.tour)
    if obs.n_players == 3:
        sab_val += weights.depot_3j_bonus * (float(8 - obs.tour) / 7.0)
    if cfg.is_v81 and obs.tour <= 3 and obs.sabotage_in_circulation <= 1:
        sab_val += 0.38 * (float(4 - obs.tour) / 3.0)

    if eff_before == 1:
        return 0.55 * weights.depot_complete_base + 0.72 * sab_val
    if is_held_spot:
        return weights.depot_solo_held_base * 0.50
    covered = is_own_hand_covered(obs, cfg, belief)
    base_open = weights.depot_open_covered_base if covered else weights.depot_open_default_base
    if cfg.is_v81 and obs.tour <= 3 and obs.sabotage_in_circulation == 0:
        return 0.45 * base_open + 0.48 * sab_val
    return 0.45 * base_open + 0.48 * sab_val * (0.75 + 0.45 * belief.p_neighbor_sabotage)


def score_reve_marginal_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    col_1_6: int,
    *,
    is_first_defender: bool = False,
    is_held_spot: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Valeur marginale en équivalent-arbres d'un Défenseur posé sur le Rêve actif en colonne `col_1_6`."""
    r_num = obs.reve_at_case(col_1_6)
    if r_num <= 0:
        return 0.0

    seat = obs.observer_seat
    peuple = cfg.peuples[seat]
    cur_defs = obs.reve_activation_defenders(col_1_6)
    cur_cap = obs.reve_choke_capacity(col_1_6)

    exp_machines = (
        belief.column_expected_machines[col_1_6 - 1]
        if belief.column_expected_machines
        else belief.reve_open_prob_by_rank[col_1_6 - 1]
    )
    advances = (
        v9_tactic_advances_towards_heart(obs.v9_active_col_tactic(col_1_6))
        if cfg.is_v90
        else col_advances_towards_heart(col_1_6)
    )
    per_choke_val = weights.reve_base_trees + (
        weights.reve_advance_trees if advances else 0.20
    )
    if obs.tour >= (5 if cfg.is_v90 else 6):
        per_choke_val += 0.35

    if cfg.is_v81_or_v90:
        defs_before = max(0, cur_defs - 1) if is_held_spot else cur_defs
        if defs_before >= 2:
            return 0.0
        _, trigs_val = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)
        rep_gain = _repousse_expected_stump_gain(obs, cfg, f"R{r_num}")
        waiting_recto_reve = any(
            cfg.can_place_defender_on_lisiere_status(obs.lisiere_tile_info(sl_i)[1])
            and SYNERGY_META[obs.lisiere_tile_info(sl_i)[0]][0] == FAMILLE_REVE
            for sl_i in range(len(cfg.lisiere_slots))
        )
        can_drift_to_rep = (
            (not cfg.is_v90)
            or (col_1_6 <= (7 - obs.tour + 1))
            or any_tile_text_active(cfg)
        )
        if col_1_6 == 1:
            drift_gain = 0.88 * rep_gain + 0.36
        elif obs.reve_at_case(col_1_6 - 1) == 0:
            if can_drift_to_rep:
                drift_gain = (
                    0.46
                    + (0.48 * rep_gain if col_1_6 == 2 else 0.16)
                    + (0.48 if (col_1_6 == 6 and waiting_recto_reve and obs.tour <= 5) else 0.0)
                )
            else:
                drift_gain = 0.45 if (col_1_6 == 6 and waiting_recto_reve and obs.tour <= 5) else 0.06
        else:
            drift_gain = 0.0

        seat_e = cfg.seat_of_peuple("E") if "E" in cfg.peuples else None
        e_already_here = (
            seat_e is not None
            and (
                obs.player_def1_reve_case(seat_e) == col_1_6
                or (not is_held_spot and obs.player_def2_reve_case(seat_e) == col_1_6)
            )
        )
        if defs_before == 0:
            # 1er pion -> Mode Dérive + option d'appel 2/2 si forte menace sur la colonne
            opt_choke = 0.40 * min(1.0, exp_machines) * per_choke_val
            if peuple == "E" and obs.alteration_reserve > 0 and exp_machines >= 0.45:
                opt_choke += 0.35 * weights.reve_envoutement_trees
            trig_b = 0.0 if cfg.is_v90 else trigs_val[TRIG_REVE - 1]
            return drift_gain + trig_b + opt_choke

        # defs_before == 1 : complétion 1/2 -> 2/2 (bascule Mode Dérive -> Mode Étouffement de 1 machine)
        ally_on_reve = (
            obs.player_def1_reve_case(seat) != col_1_6
            and (is_held_spot or obs.player_def2_reve_case(seat) != col_1_6)
        )
        eff_exp_m = exp_machines
        if (
            ally_on_reve
            and belief.infer_ally_signals
            and col_1_6 > 1
            and not (col_1_6 == 6 and waiting_recto_reve and exp_machines < 0.35)
        ):
            eff_exp_m = max(eff_exp_m, min(1.35, 0.78 + 0.45 * exp_machines))
        p_has_m = min(1.0, eff_exp_m)
        envout_val = (
            weights.reve_envoutement_trees
            if (obs.alteration_reserve > 0 and (peuple == "E" or e_already_here))
            else 0.0
        )
        entraide_b = (
            trigs_val[V9_TRIG_ENTRAIDE - 1]
            if (cfg.is_v90 and ally_on_reve)
            else 0.0
        )
        return p_has_m * (per_choke_val + envout_val - drift_gain) + entraide_b

    # --- Branche V8.0 conservée intacte (Tambour/Chant & k places) ---
    is_tambour = False
    is_chant = False
    if peuple == "H" and cfg.accessories_enabled:
        if is_first_defender:
            # En 2.1, H choisira librement Tambour ou Chant selon ce qui rapporte le plus sur cette colonne !
            has_blocker_left = any(obs.reve_at_case(c) > 0 for c in range(1, col_1_6))
            exp_m_here = (
                belief.column_expected_machines[col_1_6 - 1]
                if belief.column_expected_machines
                else 0.0
            )
            if exp_m_here >= 1.35 or (obs.tour >= 6 and exp_m_here >= 0.95):
                is_tambour = True
            else:
                is_chant = has_blocker_left or col_1_6 >= 2
                is_tambour = not is_chant
        else:
            ch_def2 = obs.humain_chaman_archetype(1)
            is_tambour = ch_def2 == CHAMAN_TAMBOUR
            is_chant = ch_def2 == CHAMAN_CHANT

    added_cap = 2 if is_tambour else 1
    cap_before = max(0, cur_cap - added_cap) if is_held_spot else cur_cap
    defs_before = max(0, cur_defs - 1) if is_held_spot else cur_defs

    # Combien de machines supplémentaires cette capacité marginale `added_cap` va-t-elle étouffer ?
    expected_new_chokes = max(
        0.0,
        min(float(added_cap), exp_machines - float(cap_before)),
    )

    choke_val = expected_new_chokes * per_choke_val

    # Valeur d'Envoûtement (`E` présent sur un Rêve qui étouffe >= 1 machine, avec Réserve d'Altération >= 1)
    envout_val = 0.0
    if "E" in cfg.peuples and obs.alteration_reserve > 0:
        seat_e = cfg.seat_of_peuple("E")
        e_already_here = (
            seat_e is not None
            and (
                obs.player_def1_reve_case(seat_e) == col_1_6
                or (not is_held_spot and obs.player_def2_reve_case(seat_e) == col_1_6)
            )
        )
        if peuple == "E" and not e_already_here:
            p_any_choke = min(1.0, exp_machines)
            envout_val = p_any_choke * weights.reve_envoutement_trees
        elif e_already_here and cap_before == 0 and exp_machines > 0.1:
            envout_val = 0.35 * weights.reve_envoutement_trees

    # Valeur de Dérive vers la colonne 1 (et Inhalation -> Sommeil + Repousse !)
    drift_val = 0.0
    _g_rep, r_rep, n_rep = obs.count_rooted_by_family()
    sommeil_open = (
        not obs.post_early_victory
        and cfg.nb_peuples_oniriques > 0
        and obs.tour <= 7
        and (r_rep + min(1, n_rep)) < cfg.sommeil_required_threshold()
    )
    rep_gain = _repousse_expected_stump_gain(obs, cfg, f"R{r_num}")
    inhal_worth = 0.45 * rep_gain + (0.95 * weights.early_victory_drive if sommeil_open else 0.15)

    if defs_before == 0:
        # Le 1er Défenseur sur ce Rêve est indispensable pour déclencher les 5 points (dont Dérive & Inhalation !)
        if col_1_6 == 1:
            drift_val += inhal_worth
        elif is_chant:
            # Passe-Muraille : dérive garantie même si colonne non dégagée et saute les Rêves bloqueurs !
            dst_pm = next((c for c in range(col_1_6 - 1, 0, -1) if obs.reve_at_case(c) == 0), None)
            if dst_pm is not None:
                steps_jumped = col_1_6 - dst_pm
                drift_val += weights.reve_chant_glide_trees * (0.65 + 0.35 * steps_jumped)
                if dst_pm == 1:
                    drift_val += 0.85 * inhal_worth
        elif obs.reve_at_case(col_1_6 - 1) == 0:
            # Dérive ordinaire si la colonne est dégagée après étouffement !
            p_cleared = max(0.15, min(1.0, 1.15 - max(0.0, exp_machines - float(added_cap))))
            drift_val += p_cleared * (0.42 + (0.80 * inhal_worth if col_1_6 == 2 else 0.18))
    elif is_chant:
        # Même en 2e Défenseur, le Chant débloque le Passe-Muraille par-dessus un Rêve bloqueur ou une colonne saturée !
        has_blocker = obs.reve_at_case(col_1_6 - 1) > 0 or exp_machines > float(cap_before) + 0.35
        if has_blocker:
            dst_pm = next((c for c in range(col_1_6 - 1, 0, -1) if obs.reve_at_case(c) == 0), None)
            if dst_pm is not None:
                drift_val += weights.reve_chant_glide_trees * (1.15 if dst_pm == 1 else 0.75)

    # Allumage de l'icône Rêve (point 5) si premier Défenseur sur ce Rêve
    _, trigs_val = compute_b2_resource_and_trigger_values_trees(obs, cfg, belief, weights)
    trig_r_val = trigs_val[TRIG_REVE - 1] if defs_before == 0 else 0.0

    return choke_val + envout_val + drift_val + trig_r_val


def score_target_b2_trees(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    target: tuple[Any, ...],
    is_first_defender: bool,
    *,
    is_held_spot: bool = False,
    weights: B2Weights = DEFAULT_B2_WEIGHTS,
) -> float:
    """Évalue toute cible légale d'Étape 2 en équivalent-arbres V8."""
    kind = target[0]
    if kind == "FORET":
        return score_forest_marginal_trees(
            obs,
            cfg,
            belief,
            int(target[1]),
            int(target[2]),
            is_first_defender=is_first_defender,
            is_held_spot=is_held_spot,
            weights=weights,
        )
    if kind == "LISIERE":
        return score_lisiere_marginal_trees(
            obs,
            cfg,
            belief,
            int(target[1]),
            is_first_defender=is_first_defender,
            is_held_spot=is_held_spot,
            weights=weights,
        )
    if kind == "DEPOT":
        return score_depot_marginal_trees(
            obs,
            cfg,
            belief,
            is_first_defender=is_first_defender,
            is_held_spot=is_held_spot,
            weights=weights,
        )
    if kind in ("REVE", "REVE_ACTIVATION"):
        return score_reve_marginal_trees(
            obs,
            cfg,
            belief,
            int(target[1]),
            is_first_defender=is_first_defender,
            is_held_spot=is_held_spot,
            weights=weights,
        )
    return 0.0
