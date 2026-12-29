"""Plans d'expérience (`394` / `1 158` départs) et sonde d'ablation à 3 bras (`5.3A`) pour `v1_0_candidat`.

100 % bibliothèque standard Python, compatible CPython 3.12+ et PyPy 3.11.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from bots import MixedTeamAgent, ObjectiveMode, make_agent, make_game_setup
from engine.assises import ALL_197_CIRCLES, ALL_394_STARTS, DIFFICULTIES, CircleSpec
from engine.catalog import ALL_TILE_IDS, CATALOG_30_TILES, FAMILLE_NID
from engine.core import Agent, play_game
from engine.fin_alternative import derived_seed, eligible_central_cards
from engine.rng import GameScenario
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    GameConfig,
    GameState,
)

SCHEMA_SONDE_3_BRAS: str = "sonde-3-bras-v1"
NID_MODE_PONTE_SEULE: str = "ponte_seule_conservee"
NID_MODE_TEXTE_ENTIER: str = "texte_entier_coupe"
NID_MODES: tuple[str, ...] = (NID_MODE_PONTE_SEULE, NID_MODE_TEXTE_ENTIER)

BRAS_SONDE: tuple[str, ...] = ("active", "muette_connue", "muette_a_l_insu")

PairingKey = tuple[int, str, str | None, int]
SeatAgentConfig = tuple[str, bool | None]


@dataclass(frozen=True, slots=True)
class NaturalStartSpec:
    """Un des 394 départs à tirage naturel de la carte centrale (`AUTO` ou pur)."""

    start_id: int
    circle_id: int
    circle_key: str
    peuples: tuple[str, ...]
    difficulty: str
    k_eligible: int
    central_card_override: str | None


@dataclass(frozen=True, slots=True)
class ForcedStartSpec:
    """Un des 1 158 départs à carte centrale forcée (`576 × 2 + 3 × 2`) et poids `1/k`."""

    start_id: int
    circle_id: int
    circle_key: str
    peuples: tuple[str, ...]
    difficulty: str
    centrale_id: str | None
    k_eligible: int
    weight: float


def circle_reweight(k_eligible: int) -> float:
    """Poids de repondération d'un couple cercle-centrale : `1/k`, ou `1.0` sur les 3 cercles purs."""
    if k_eligible <= 0:
        return 1.0
    return 1.0 / float(k_eligible)


def make_pairing_key(
    circle_id: int,
    difficulty: str,
    centrale_id: str | None,
    seed_idx: int,
) -> PairingKey:
    """Clé canonique complète d'appariement `(circle_id, difficulty, centrale_id, seed_idx)`."""
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"Difficulté invalide : {difficulty!r}")
    return (int(circle_id), str(difficulty), None if centrale_id is None else str(centrale_id), int(seed_idx))


def derive_start_seeds(base_seed: int, pairing_key: PairingKey) -> tuple[int, int]:
    """Dérive `(scenario_seed, bot_seed)` déterministes depuis la clé d'appariement."""
    cid, diff, cent, sidx = pairing_key
    tag = f"{cid}|{diff}|{cent or 'PURE'}|{sidx}"
    sc_seed = derived_seed(f"sc:{base_seed}:{tag}", base_seed) & 0xFFFFFFFFFFFFFFFF
    bot_seed = derived_seed(f"bot:{base_seed}:{tag}", base_seed) & 0xFFFFFFFFFFFFFFFF
    return (int(sc_seed), int(bot_seed))


def enumerate_394_natural_starts() -> tuple[NaturalStartSpec, ...]:
    """Énumère les 394 départs à tirage central naturel (`AUTO`, ou `None` sur les 3 cercles purs)."""
    out: list[NaturalStartSpec] = []
    for cell in ALL_394_STARTS:
        c = cell.circle
        k = len(eligible_central_cards(c.active_tiles))
        out.append(
            NaturalStartSpec(
                start_id=cell.cell_id,
                circle_id=c.circle_id,
                circle_key=c.key,
                peuples=c.peuples,
                difficulty=cell.difficulty,
                k_eligible=k,
                central_card_override="AUTO" if k > 0 else None,
            )
        )
    return tuple(out)


def enumerate_1158_forced_starts() -> tuple[ForcedStartSpec, ...]:
    """Énumère les 1 158 départs forcés (576 couples cercle-centrale × 2 + 3 cercles purs × 2)."""
    out: list[ForcedStartSpec] = []
    idx = 0
    for c in ALL_197_CIRCLES:
        elig = eligible_central_cards(c.active_tiles)
        k = len(elig)
        w = circle_reweight(k)
        cards: tuple[str | None, ...] = elig if elig else (None,)
        for cent_id in cards:
            for diff in DIFFICULTIES:
                out.append(
                    ForcedStartSpec(
                        start_id=idx,
                        circle_id=c.circle_id,
                        circle_key=c.key,
                        peuples=c.peuples,
                        difficulty=diff,
                        centrale_id=cent_id,
                        k_eligible=k,
                        weight=w,
                    )
                )
                idx += 1
    return tuple(out)


def _weighted_mean(values: Sequence[float], weights: Sequence[float]) -> float:
    tot_w = sum(weights)
    if tot_w <= 0.0:
        return 0.0
    return sum(v * w for v, w in zip(values, weights, strict=True)) / tot_w


def _effective_convention(ag: Agent, requested: bool | None) -> bool:
    ce = getattr(ag, "convention_entraide", None)
    if ce is not None:
        return bool(ce)
    pc = getattr(ag, "pairing_convention", None)
    if pc is not None:
        return bool(pc)
    return False if requested is None else bool(requested)


def build_candidat_team(
    peuples: tuple[str, ...],
    *,
    kind: str = "B3_ATTENTIF",
    bot_seed: int = 0,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    convention_entraide: bool | None = None,
    seat_configs: Sequence[SeatAgentConfig] | None = None,
    tile_pose_bonus: float | None = None,
    prime_equilibre_pct: int | None = None,
) -> tuple[Agent, list[str], list[bool]]:
    """Construit l'agent de table (homogène ou équipe mixte P3 par siège)."""
    n_seats = len(peuples)
    if seat_configs is not None:
        if len(seat_configs) != n_seats:
            raise ValueError(
                f"seat_configs invalide : attendu {n_seats} sièges, reçu {len(seat_configs)}"
            )
        resolved_cfgs: list[SeatAgentConfig] = [
            (str(sk), None if sc is None else bool(sc)) for sk, sc in seat_configs
        ]
    else:
        resolved_cfgs = [
            (str(kind), None if convention_entraide is None else bool(convention_entraide))
            for _ in range(n_seats)
        ]

    cache: dict[SeatAgentConfig, Agent] = {}
    seat_agents: list[Agent] = []
    agents_par_siege: list[str] = []
    conventions_par_siege: list[bool] = []
    for s_kind, s_conv in resolved_cfgs:
        key = (s_kind, s_conv)
        ag_inst = cache.get(key)
        if ag_inst is None:
            ag_inst = make_agent(
                s_kind,
                bot_seed=bot_seed,
                objective=objective,
                convention_entraide=s_conv,
                tile_pose_bonus=tile_pose_bonus,
                prime_equilibre_pct=prime_equilibre_pct,
            )
            cache[key] = ag_inst
        seat_agents.append(ag_inst)
        agents_par_siege.append(s_kind)
        conventions_par_siege.append(_effective_convention(ag_inst, s_conv))

    if len(cache) == 1:
        team_agent: Agent = seat_agents[0]
    else:
        team_agent = MixedTeamAgent(
            agents_by_seat={i: ag for i, ag in enumerate(seat_agents)}
        )
    return (team_agent, agents_par_siege, conventions_par_siege)


def run_candidat_journal_game(
    peuples: tuple[str, ...],
    difficulty: str = "NORMAL",
    *,
    kind: str = "B3_ATTENTIF",
    seat_configs: Sequence[SeatAgentConfig] | None = None,
    centrale_id: str | None = "AUTO",
    scenario_seed: int = 0,
    bot_seed: int = 0,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    convention_entraide: bool | None = None,
    neutralized_tiles: frozenset[str] = frozenset(),
    hidden_neutralized_tiles: frozenset[str] = frozenset(),
    neutralize_nid_ponte: bool = True,
    continue_after_triomphe: bool = True,
    tile_pose_bonus: float | None = None,
    prime_equilibre_pct: int | None = None,
    check_invariants: bool = False,
) -> dict[str, Any]:
    """Joue une partie `v1_0_candidat` avec journal brut complet (équipes homogènes ou mixtes P3)."""
    ag, agents_par_siege, conventions_par_siege = build_candidat_team(
        peuples,
        kind=kind,
        bot_seed=bot_seed,
        objective=objective,
        convention_entraide=convention_entraide,
        seat_configs=seat_configs,
        tile_pose_bonus=tile_pose_bonus,
        prime_equilibre_pct=prime_equilibre_pct,
    )
    no_def = len(set(agents_par_siege)) == 1 and agents_par_siege[0] == "B0_FORET_SANS_DEFENSE"
    open_parav = len(set(agents_par_siege)) == 1 and agents_par_siege[0] == "H1_PARAVENTS_OUVERTS"
    cfg = GameConfig(
        peuples=peuples,
        difficulty=difficulty,
        neutralized_tiles=neutralized_tiles,
        hidden_neutralized_tiles=hidden_neutralized_tiles,
        neutralize_nid_ponte=neutralize_nid_ponte,
        continue_after_triomphe=continue_after_triomphe,
        no_defenders_mode=no_def,
        open_paravents_bound=open_parav,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=centrale_id,
    )
    st = GameState(cfg, record_journal=True)
    assert st.fact_journal is not None
    st.fact_journal.configure_team(
        agents_par_siege=agents_par_siege,
        conventions_par_siege=conventions_par_siege,
        bot_seed=bot_seed,
        scenario_seed=scenario_seed,
    )
    play_game(
        st,
        GameScenario.generate(scenario_seed),
        ag,
        check_invariants=check_invariants,
    )
    return st.fact_journal.to_dict()


def compute_first_divergence_tour(
    j_active: dict[str, Any], j_insu: dict[str, Any]
) -> int | None:
    """Retourne le premier tour où `active` et `muette_a_l_insu` divergent, ou `None`."""
    ops_a = j_active.get("operations") or []
    ops_i = j_insu.get("operations") or []
    decs_a = j_active.get("decisions") or []
    decs_i = j_insu.get("decisions") or []
    turns_a = {int(t["tour"]): t for t in (j_active.get("turns") or [])}
    turns_i = {int(t["tour"]): t for t in (j_insu.get("turns") or [])}
    all_tours = sorted(
        set(turns_a)
        | set(turns_i)
        | {int(op["tour"]) for op in ops_a}
        | {int(op["tour"]) for op in ops_i}
        | {int(d["tour"]) for d in decs_a}
        | {int(d["tour"]) for d in decs_i}
    )
    if not all_tours:
        return None
    for t in all_tours:
        oa = [op for op in ops_a if int(op["tour"]) == t]
        oi = [op for op in ops_i if int(op["tour"]) == t]
        if oa != oi:
            return t
        da = [d for d in decs_a if int(d["tour"]) == t]
        di = [d for d in decs_i if int(d["tour"]) == t]
        if da != di:
            return t
        if turns_a.get(t) != turns_i.get(t):
            return t
    if j_active.get("result") != j_insu.get("result"):
        return all_tours[-1]
    return None


def _run_one_arm(
    circle: CircleSpec,
    difficulty: str,
    centrale_id: str | None,
    tile_id: str,
    arm: str,
    *,
    kind: str,
    objective: ObjectiveMode,
    scenario_seed: int,
    bot_seed: int,
    nid_mode: str,
    convention_entraide: bool | None,
    seat_configs: Sequence[SeatAgentConfig] | None,
    tile_pose_bonus: float | None,
    prime_equilibre_pct: int | None,
    continue_after_triomphe: bool,
    check_invariants: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    if arm == "active":
        neut: frozenset[str] = frozenset()
        h_neut: frozenset[str] = frozenset()
    elif arm == "muette_connue":
        neut = frozenset({tile_id})
        h_neut = frozenset()
    elif arm == "muette_a_l_insu":
        neut = frozenset()
        h_neut = frozenset({tile_id})
    else:
        raise ValueError(f"Bras de sonde inconnu : {arm!r} (attendu dans {BRAS_SONDE!r})")

    neut_ponte = nid_mode == NID_MODE_TEXTE_ENTIER
    if seat_configs is None:
        st, ag = make_game_setup(
            circle.peuples,
            difficulty,
            kind,
            bot_seed=bot_seed,
            neutralized_tiles=neut,
            hidden_neutralized_tiles=h_neut,
            neutralize_nid_ponte=neut_ponte,
            continue_after_triomphe=continue_after_triomphe,
            objective=objective,
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=centrale_id,
            convention_entraide=convention_entraide,
            tile_pose_bonus=tile_pose_bonus,
            prime_equilibre_pct=prime_equilibre_pct,
            record_journal=True,
        )
        agents_par_siege = [str(kind)] * len(circle.peuples)
        eff_conv = _effective_convention(ag, convention_entraide)
        conventions_par_siege = [eff_conv] * len(circle.peuples)
    else:
        ag, agents_par_siege, conventions_par_siege = build_candidat_team(
            circle.peuples,
            kind=kind,
            bot_seed=bot_seed,
            objective=objective,
            convention_entraide=convention_entraide,
            seat_configs=seat_configs,
            tile_pose_bonus=tile_pose_bonus,
            prime_equilibre_pct=prime_equilibre_pct,
        )
        no_def = (
            len(set(agents_par_siege)) == 1
            and agents_par_siege[0] == "B0_FORET_SANS_DEFENSE"
        )
        open_parav = (
            len(set(agents_par_siege)) == 1
            and agents_par_siege[0] == "H1_PARAVENTS_OUVERTS"
        )
        cfg = GameConfig(
            peuples=circle.peuples,
            difficulty=difficulty,
            neutralized_tiles=neut,
            hidden_neutralized_tiles=h_neut,
            neutralize_nid_ponte=neut_ponte,
            continue_after_triomphe=continue_after_triomphe,
            no_defenders_mode=no_def,
            open_paravents_bound=open_parav,
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=centrale_id,
        )
        st = GameState(cfg, record_journal=True)

    assert st.fact_journal is not None
    st.fact_journal.configure_team(
        agents_par_siege=agents_par_siege,
        conventions_par_siege=conventions_par_siege,
        bot_seed=bot_seed,
        scenario_seed=scenario_seed,
    )
    res = play_game(
        st,
        GameScenario.generate(scenario_seed),
        ag,
        check_invariants=check_invariants,
    )
    journal = st.fact_journal.to_dict()
    ts = st.tiles.get(tile_id)
    built = (
        ts is not None and ts.status != STATUS_A_CONSTRUIRE
    ) or (tile_id in st.metrics.tile_built_turn)
    summary = {
        "arm": arm,
        "score_final": int(res.score_final),
        "ratio_score": round(float(res.ratio_score), 6),
        "tour_fin": int(res.tour_fin),
        "outcome": str(res.outcome),
        "built": bool(built),
        "built_turn": st.metrics.tile_built_turn.get(tile_id),
        "activations": int(st.metrics.tile_activations.get(tile_id, 0)),
    }
    return (summary, journal)


def run_sonde_p1_trio(
    circle: CircleSpec,
    difficulty: str,
    centrale_id: str | None,
    tile_id: str,
    *,
    kind: str = "B3_ATTENTIF",
    seat_configs: Sequence[SeatAgentConfig] | None = None,
    scenario_seed: int = 0,
    bot_seed: int = 0,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    nid_mode: str = NID_MODE_TEXTE_ENTIER,
    convention_entraide: bool | None = None,
    tile_pose_bonus: float | None = None,
    prime_equilibre_pct: int | None = None,
    continue_after_triomphe: bool = True,
    check_invariants: bool = False,
) -> dict[str, Any]:
    """Exécute un trio P1 complet (`active`, `muette_connue`, `muette_a_l_insu`) avec `first_divergence_tour`."""
    if tile_id not in ALL_TILE_IDS:
        raise ValueError(f"Identifiant de tuile inconnu : {tile_id!r}")
    if nid_mode not in NID_MODES:
        raise ValueError(f"nid_mode invalide : {nid_mode!r} (attendu dans {NID_MODES!r})")

    arm_summaries: dict[str, dict[str, Any]] = {}
    journals: dict[str, dict[str, Any]] = {}
    for arm in BRAS_SONDE:
        summ, jour = _run_one_arm(
            circle,
            difficulty,
            centrale_id,
            tile_id,
            arm,
            kind=kind,
            objective=objective,
            scenario_seed=scenario_seed,
            bot_seed=bot_seed,
            nid_mode=nid_mode,
            convention_entraide=convention_entraide,
            seat_configs=seat_configs,
            tile_pose_bonus=tile_pose_bonus,
            prime_equilibre_pct=prime_equilibre_pct,
            continue_after_triomphe=continue_after_triomphe,
            check_invariants=check_invariants,
        )
        arm_summaries[arm] = summ
        journals[arm] = jour

    first_div = compute_first_divergence_tour(
        journals["active"], journals["muette_a_l_insu"]
    )
    journals["muette_a_l_insu"]["meta"]["first_divergence_tour"] = first_div
    trio_meta = dict(journals["active"]["meta"])
    trio_meta["tile_id"] = tile_id
    trio_meta["nid_mode"] = nid_mode if CATALOG_30_TILES[tile_id].famille == FAMILLE_NID else "non_applicable"
    trio_meta["first_divergence_tour"] = first_div
    return {
        "tile_id": tile_id,
        "nid_mode": trio_meta["nid_mode"],
        "meta": trio_meta,
        "first_divergence_tour": first_div,
        "bras": arm_summaries,
        "journals": journals,
    }


def sonde_ablation_3_bras(
    tile_id: str,
    *,
    kind: str = "B3_ATTENTIF",
    seat_configs: Sequence[SeatAgentConfig] | None = None,
    starts: Sequence[ForcedStartSpec] | None = None,
    n_starts: int = 8,
    seed_idx: int = 0,
    base_seed: int = 20261229,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    nid_mode: str = NID_MODE_TEXTE_ENTIER,
    convention_entraide: bool | None = None,
    tile_pose_bonus: float | None = None,
    prime_equilibre_pct: int | None = None,
    continue_after_triomphe: bool = True,
    include_journals: bool = False,
    check_invariants: bool = False,
) -> dict[str, Any]:
    """Exécute la sonde d'ablation à 3 bras (`active`, `muette_connue`, `muette_a_l_insu`).

    Les 3 bras partagent exactement la même clé d'appariement `(circle_id, difficulty, centrale_id, seed_idx)`
    et les mêmes graines `(scenario_seed, bot_seed)`.
    """
    if tile_id not in ALL_TILE_IDS:
        raise ValueError(f"Identifiant de tuile inconnu : {tile_id!r}")
    if nid_mode not in NID_MODES:
        raise ValueError(f"nid_mode invalide : {nid_mode!r} (attendu dans {NID_MODES!r})")

    circles_by_id = {c.circle_id: c for c in ALL_197_CIRCLES}
    if starts is None:
        all_forced = enumerate_1158_forced_starts()
        eligible_forced = [
            fs
            for fs in all_forced
            if tile_id in circles_by_id[fs.circle_id].active_tiles
        ]
        chosen = eligible_forced[: max(1, int(n_starts))]
    else:
        chosen = list(starts)
    if not chosen:
        raise ValueError(f"Aucun départ éligible fourni pour la carte {tile_id!r}")

    records: list[dict[str, Any]] = []
    weights: list[float] = []
    scores: dict[str, list[float]] = {b: [] for b in BRAS_SONDE}
    built_flags: dict[str, list[float]] = {b: [] for b in BRAS_SONDE}
    act_counts: dict[str, list[float]] = {b: [] for b in BRAS_SONDE}
    d_active_connue: list[float] = []
    d_active_insu: list[float] = []
    d_connue_insu: list[float] = []

    for fs in chosen:
        circle = circles_by_id[fs.circle_id]
        pkey = make_pairing_key(fs.circle_id, fs.difficulty, fs.centrale_id, seed_idx)
        sc_seed, bot_seed = derive_start_seeds(base_seed, pkey)
        arm_res: dict[str, dict[str, Any]] = {}
        arm_journals: dict[str, dict[str, Any]] = {}
        for arm in BRAS_SONDE:
            summ, jour = _run_one_arm(
                circle,
                fs.difficulty,
                fs.centrale_id,
                tile_id,
                arm,
                kind=kind,
                objective=objective,
                scenario_seed=sc_seed,
                bot_seed=bot_seed,
                nid_mode=nid_mode,
                convention_entraide=convention_entraide,
                seat_configs=seat_configs,
                tile_pose_bonus=tile_pose_bonus,
                prime_equilibre_pct=prime_equilibre_pct,
                continue_after_triomphe=continue_after_triomphe,
                check_invariants=check_invariants,
            )
            arm_res[arm] = summ
            arm_journals[arm] = jour
        first_div = compute_first_divergence_tour(
            arm_journals["active"], arm_journals["muette_a_l_insu"]
        )
        arm_journals["muette_a_l_insu"]["meta"]["first_divergence_tour"] = first_div
        rec_meta = dict(arm_journals["active"]["meta"])
        rec_meta["first_divergence_tour"] = first_div

        w = float(fs.weight)
        weights.append(w)
        for b in BRAS_SONDE:
            scores[b].append(float(arm_res[b]["score_final"]))
            built_flags[b].append(1.0 if arm_res[b]["built"] else 0.0)
            act_counts[b].append(float(arm_res[b]["activations"]))
        d_ac = float(arm_res["active"]["score_final"] - arm_res["muette_connue"]["score_final"])
        d_ai = float(arm_res["active"]["score_final"] - arm_res["muette_a_l_insu"]["score_final"])
        d_ci = float(arm_res["muette_connue"]["score_final"] - arm_res["muette_a_l_insu"]["score_final"])
        d_active_connue.append(d_ac)
        d_active_insu.append(d_ai)
        d_connue_insu.append(d_ci)
        rec: dict[str, Any] = {
            "pairing_key": list(pkey),
            "circle_key": fs.circle_key,
            "weight": w,
            "scenario_seed": sc_seed,
            "bot_seed": bot_seed,
            "first_divergence_tour": first_div,
            "meta": rec_meta,
            "bras": arm_res,
            "deltas": {
                "active_moins_muette_connue": d_ac,
                "active_moins_muette_a_l_insu": d_ai,
                "muette_connue_moins_muette_a_l_insu": d_ci,
            },
        }
        if include_journals:
            rec["journals"] = arm_journals
        records.append(rec)

    fam = CATALOG_30_TILES[tile_id].famille
    return {
        "schema": SCHEMA_SONDE_3_BRAS,
        "tile_id": tile_id,
        "famille": fam,
        "nid_mode": nid_mode if fam == FAMILLE_NID else "non_applicable",
        "bot": kind if seat_configs is None else "MIXTE",
        "objective": objective.value,
        "n_starts": len(chosen),
        "moyennes_ponderees": {
            b: {
                "score_final": round(_weighted_mean(scores[b], weights), 4),
                "taux_construction": round(_weighted_mean(built_flags[b], weights), 4),
                "activations_moy": round(_weighted_mean(act_counts[b], weights), 4),
            }
            for b in BRAS_SONDE
        },
        "ecarts_ponderes": {
            "active_moins_muette_connue": round(_weighted_mean(d_active_connue, weights), 4),
            "active_moins_muette_a_l_insu": round(_weighted_mean(d_active_insu, weights), 4),
            "muette_connue_moins_muette_a_l_insu": round(_weighted_mean(d_connue_insu, weights), 4),
        },
        "details": records,
    }


__all__ = (
    "BRAS_SONDE",
    "NID_MODES",
    "NID_MODE_PONTE_SEULE",
    "NID_MODE_TEXTE_ENTIER",
    "SCHEMA_SONDE_3_BRAS",
    "ForcedStartSpec",
    "NaturalStartSpec",
    "PairingKey",
    "SeatAgentConfig",
    "build_candidat_team",
    "circle_reweight",
    "compute_first_divergence_tour",
    "derive_start_seeds",
    "enumerate_394_natural_starts",
    "enumerate_1158_forced_starts",
    "make_pairing_key",
    "run_candidat_journal_game",
    "run_sonde_p1_trio",
    "sonde_ablation_3_bras",
)
