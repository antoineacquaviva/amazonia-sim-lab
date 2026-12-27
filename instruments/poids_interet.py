"""Instrument 1 (Phase 0 C2) : registre d'ablation « Poids / Intérêt » et sonde d'enjeu décisionnel."""

from __future__ import annotations

import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from campaigns.metrics_s3 import GameSample, extract_game_sample
from campaigns.stats import cvar20
from engine.assises import DIFFICULTIES
from engine.core import Action, Agent, play_game
from engine.rng import BagPiece, GameScenario
from engine.state import (
    GameConfig,
    GameState,
    PlayerObservation,
)
from instruments.common import (
    AgentFactory,
    derived_seed,
    make_game_config,
    official_result_of,
    outcome_key,
    resolve_agent_factory,
    run_game_with_hooks,
    select_starts,
)

STOP_FAMILIES: tuple[str, ...] = (
    "VAGUE_1",
    "VAGUE_2",
    "CONFIRMATION_REFLEXION",
    "TAMBOUR_APPEL",
    "DE_OISEAUX",
    "ENGAGEMENT_TUILE",
    "ACCALMIE_5A",
)

OUTCOME_KEYS: tuple[str, ...] = ("tour_7", "eveil", "sommeil", "double")
FAUX_CHOIX_SEUIL_ARBRES = 0.25
POIDS_MORT_SEUIL_BGA_TOUR = 0.02
POIDS_MORT_SEUIL_ARBRES = 0.50


def _r4(val: float) -> float:
    return round(float(val), 4)


def _mean(vals: Sequence[float]) -> float:
    return (sum(vals) / float(len(vals))) if vals else 0.0


def _outcome_shares_pct(samples: Sequence[GameSample]) -> dict[str, float]:
    n = len(samples)
    if n == 0:
        return {k: 0.0 for k in OUTCOME_KEYS}
    counts = {k: 0 for k in OUTCOME_KEYS}
    for s in samples:
        key = outcome_key(s.official_outcome)
        counts[key] = counts.get(key, 0) + 1
    return {k: _r4(100.0 * float(counts.get(k, 0)) / float(n)) for k in OUTCOME_KEYS}


def compute_ablation_report(
    ref_samples: Sequence[GameSample],
    abl_samples: Sequence[GameSample],
    *,
    label_ref: str = "reference",
    label_ablation: str = "ablation",
    brick_name: str = "brique",
    dedicated_rule: bool = False,
) -> dict[str, Any]:
    """Compare deux lots jumelés (reference vs ablation) et lève ALERTE_POIDS_MORT si besoin.

    Convention des deltas : `reference - ablation` (apport et coût net de la brique présente dans
    `reference` face à son retrait/neutralisation dans `ablation`).
    """
    ref_map: dict[tuple[int, str, int, int], GameSample] = {}
    for s in ref_samples:
        key = (s.circle_id, s.difficulty, s.scenario_seed, s.bot_seed)
        if key in ref_map:
            raise ValueError(f"Doublon dans le lot reference pour la clé {key}")
        ref_map[key] = s

    pairs: list[tuple[GameSample, GameSample]] = []
    seen_abl: set[tuple[int, str, int, int]] = set()
    for a in abl_samples:
        key = (a.circle_id, a.difficulty, a.scenario_seed, a.bot_seed)
        if key in seen_abl:
            raise ValueError(f"Doublon dans le lot ablation pour la clé {key}")
        seen_abl.add(key)
        r = ref_map.get(key)
        if r is not None:
            pairs.append((r, a))

    if not pairs:
        raise ValueError("Aucune paire commune entre les lots reference et ablation.")

    refs = [p[0] for p in pairs]
    abls = [p[1] for p in pairs]

    d_bga_tour = [r.bga_pauses_per_turn - a.bga_pauses_per_turn for r, a in pairs]
    pairs_6j = [(r, a) for r, a in pairs if r.n_players == 6]
    d_bga_tour_6j = [r.bga_pauses_per_turn - a.bga_pauses_per_turn for r, a in pairs_6j]
    d_manip_partie = [float(r.phys_ops - a.phys_ops) for r, a in pairs]
    d_manip_tour = [r.phys_ops_per_turn - a.phys_ops_per_turn for r, a in pairs]

    d_score_off_arbres = [
        float(r.official_score_final - a.official_score_final) for r, a in pairs
    ]
    d_score_off_pct = [
        100.0 * (r.official_ratio_score - a.official_ratio_score) for r, a in pairs
    ]
    d_proj_t7_arbres = [float(r.t7_score_final - a.t7_score_final) for r, a in pairs]

    cvar_ref = cvar20([float(r.official_score_final) for r in refs])
    cvar_abl = cvar20([float(a.official_score_final) for a in abls])
    delta_cvar20 = cvar_ref - cvar_abl

    delta_bga = _mean(d_bga_tour)
    delta_bga_6j = _mean(d_bga_tour_6j) if pairs_6j else None
    delta_manip_partie = _mean(d_manip_partie)
    delta_manip_tour = _mean(d_manip_tour)
    delta_score_arbres = _mean(d_score_off_arbres)
    delta_score_pct = _mean(d_score_off_pct)
    delta_proj_t7 = _mean(d_proj_t7_arbres)

    fins_ref = _outcome_shares_pct(refs)
    fins_abl = _outcome_shares_pct(abls)
    delta_fins = {k: _r4(fins_ref[k] - fins_abl[k]) for k in OUTCOME_KEYS}

    cost_reasons: list[str] = []
    if delta_bga > POIDS_MORT_SEUIL_BGA_TOUR:
        cost_reasons.append(f"arrêts BGA/tour {delta_bga:+.4f} > +{POIDS_MORT_SEUIL_BGA_TOUR:.2f}")
    if delta_manip_partie > 0.0:
        cost_reasons.append(f"manipulations/partie {delta_manip_partie:+.4f} > 0")
    if delta_manip_tour > 0.0:
        cost_reasons.append(f"manipulations/tour {delta_manip_tour:+.4f} > 0")
    if dedicated_rule:
        cost_reasons.append("règle dédiée déclarée")

    low_impact = (
        abs(delta_score_arbres) < POIDS_MORT_SEUIL_ARBRES
        and abs(delta_cvar20) < POIDS_MORT_SEUIL_ARBRES
    )
    alerte = bool(cost_reasons and low_impact)
    if alerte:
        motif = (
            f"Coût ({', '.join(cost_reasons)}) pour impact absolu faible "
            f"(|Δscore|={abs(delta_score_arbres):.3f} < {POIDS_MORT_SEUIL_ARBRES:.2f}, "
            f"|Δ20%_pires|={abs(delta_cvar20):.3f} < {POIDS_MORT_SEUIL_ARBRES:.2f})"
        )
    elif cost_reasons:
        motif = "Coût procédural présent, mais impact ludique >= 0.50 arbre."
    else:
        motif = "Aucun surcoût procédural détecté."

    return {
        "schema": "c2-ablation-v1",
        "brick_name": brick_name,
        "label_ref": label_ref,
        "label_ablation": label_ablation,
        "dedicated_rule": bool(dedicated_rule),
        "n_pairs": len(pairs),
        "n_pairs_6j": len(pairs_6j),
        "cout_procedural": {
            "delta_arrets_bga_par_tour": _r4(delta_bga),
            "delta_arrets_bga_par_tour_6j": (
                None if delta_bga_6j is None else _r4(delta_bga_6j)
            ),
            "delta_manipulations_par_partie": _r4(delta_manip_partie),
            "delta_manipulations_par_tour": _r4(delta_manip_tour),
        },
        "interet_ludique": {
            "delta_score_officiel_arbres": _r4(delta_score_arbres),
            "delta_score_officiel_pct": _r4(delta_score_pct),
            "delta_proj_tour7_arbres": _r4(delta_proj_t7),
            "delta_20pct_pires_arbres": _r4(delta_cvar20),
            "score_officiel_ref_arbres": _r4(_mean([float(r.official_score_final) for r in refs])),
            "score_officiel_abl_arbres": _r4(_mean([float(a.official_score_final) for a in abls])),
            "cvar20_ref_arbres": _r4(cvar_ref),
            "cvar20_abl_arbres": _r4(cvar_abl),
        },
        "repartition_fins_pct": {
            "reference": fins_ref,
            "ablation": fins_abl,
            "delta_fins_pct": delta_fins,
        },
        "ALERTE_POIDS_MORT": alerte,
        "alerte_motif": motif,
    }


def run_ablation_registry(
    *,
    ref_overrides: Mapping[str, Any] | None = None,
    ablation_overrides: Mapping[str, Any] | None = None,
    tile_id: str | None = None,
    bot: str | AgentFactory = "B3_ATTENTIF",
    n_tables: int | None = 12,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    seeds_per_start: int = 1,
    base_seed: int = 20261227,
    brick_name: str | None = None,
    dedicated_rule: bool = False,
) -> dict[str, Any]:
    """Joue un lot jumelé (reference vs ablation) et produit le rapport Poids / Intérêt."""
    if seeds_per_start <= 0:
        raise ValueError(f"seeds_per_start doit être >= 1 (reçu {seeds_per_start})")
    factory = resolve_agent_factory(bot)
    ref_ov = dict(ref_overrides) if ref_overrides else {}
    abl_ov = dict(ablation_overrides) if ablation_overrides else {}
    req_tiles: frozenset[str] = frozenset()
    if tile_id is not None:
        tid = "#" + str(tile_id).strip().lstrip("#").zfill(2)
        req_tiles = frozenset({tid})
        existing_neut = {str(t) for t in abl_ov.get("neutralized_tiles", ())}
        existing_neut.add(tid)
        abl_ov["neutralized_tiles"] = tuple(sorted(existing_neut))
        if brick_name is None:
            brick_name = f"tuile {tid}"
    if brick_name is None:
        brick_name = "variante"

    starts = select_starts(
        n_tables=n_tables,
        difficulties=difficulties,
        n_players=n_players,
        required_tiles=req_tiles,
    )
    ref_samples: list[GameSample] = []
    abl_samples: list[GameSample] = []
    for circle, diff in starts:
        for rep_idx in range(seeds_per_start):
            sc_seed = derived_seed("ablation_sc", base_seed, circle.circle_id, diff, rep_idx)
            b_seed = derived_seed("ablation_bot", base_seed, circle.circle_id, diff, rep_idx)
            sc = GameScenario.generate(sc_seed)

            st_ref = GameState(
                make_game_config(circle, diff, ref_ov, continue_after_triomphe=True)
            )
            play_game(st_ref, sc, factory(b_seed), check_invariants=False)
            ref_samples.append(
                extract_game_sample(
                    st_ref, circle.circle_id, rep_idx, scenario_seed=sc_seed, bot_seed=b_seed
                )
            )

            st_abl = GameState(
                make_game_config(circle, diff, abl_ov, continue_after_triomphe=True)
            )
            play_game(st_abl, sc, factory(b_seed), check_invariants=False)
            abl_samples.append(
                extract_game_sample(
                    st_abl, circle.circle_id, rep_idx, scenario_seed=sc_seed, bot_seed=b_seed
                )
            )

    report = compute_ablation_report(
        ref_samples,
        abl_samples,
        label_ref="reference",
        label_ablation="ablation",
        brick_name=brick_name,
        dedicated_rule=dedicated_rule,
    )
    report["bot"] = bot if isinstance(bot, str) else "custom_agent"
    return report


def render_ablation_markdown(report: dict[str, Any]) -> str:
    """Rend le rapport Poids / Intérêt en tableau Markdown compact."""
    cp = report["cout_procedural"]
    il = report["interet_ludique"]
    rf = report["repartition_fins_pct"]
    d6 = (
        "n/d"
        if cp["delta_arrets_bga_par_tour_6j"] is None
        else f"{cp['delta_arrets_bga_par_tour_6j']:+.4f}"
    )
    verdict = "ALERTE_POIDS_MORT=True" if report["ALERTE_POIDS_MORT"] else "ALERTE_POIDS_MORT=False"
    lines = [
        f"### Registre d'ablation « Poids / Intérêt » — {report['brick_name']} ({report['n_pairs']} paires)",
        "",
        "| Dimension | Indicateur | Valeur (réf − ablation) |",
        "|---|---|---|",
        f"| Coût procédural | Δ arrêts BGA / tour (global) | `{cp['delta_arrets_bga_par_tour']:+.4f}` |",
        f"| Coût procédural | Δ arrêts BGA / tour (6J, n={report['n_pairs_6j']}) | `{d6}` |",
        f"| Coût procédural | Δ manipulations / partie | `{cp['delta_manipulations_par_partie']:+.4f}` |",
        f"| Coût procédural | Δ manipulations / tour | `{cp['delta_manipulations_par_tour']:+.4f}` |",
        f"| Intérêt ludique | Δ score officiel (arbres) | `{il['delta_score_officiel_arbres']:+.4f}` |",
        f"| Intérêt ludique | Δ score officiel (%) | `{il['delta_score_officiel_pct']:+.4f}` |",
        f"| Intérêt ludique | Δ projection Tour 7 (arbres) | `{il['delta_proj_tour7_arbres']:+.4f}` |",
        f"| Intérêt ludique | Δ 20 % pires parties (arbres) | `{il['delta_20pct_pires_arbres']:+.4f}` |",
        f"| Fins (pts de %) | Tour 7 / Éveil / Sommeil / Double | `{rf['delta_fins_pct']['tour_7']:+.2f}` / `{rf['delta_fins_pct']['eveil']:+.2f}` / `{rf['delta_fins_pct']['sommeil']:+.2f}` / `{rf['delta_fins_pct']['double']:+.2f}` |",
        "",
        f"**Verdict :** `{verdict}` — {report['alerte_motif']}",
    ]
    return "\n".join(lines)


# --- Sonde d'enjeu décisionnel (« Vrai choix vs Hasard ») ---


@dataclass(frozen=True, slots=True)
class _RecordedCall:
    call_idx: int
    method_kind: str  # "WAVE" | "WAVE2_LOCK" | "OISEAUX" | "ORDER" | "OPTION" | "ACCALMIE"
    choice: Any


@dataclass(frozen=True, slots=True)
class _DecisionPoint:
    turn: int
    call_idx: int
    family: str
    tile_id: str
    legal_choices: tuple[Any, ...]
    bot_choice: Any


class _RecordingAgent:
    """Relais strictement transparent enregistrant chaque appel sans modifier l'agent ni son RNG."""

    def __init__(self, inner: Agent) -> None:
        self._inner = inner
        self._inner_lock = getattr(inner, "choose_wave2_lock", None)
        self.turn_calls: list[_RecordedCall] = []
        self.decisions: list[_DecisionPoint] = []
        self._current_turn: int = 1
        self._record_decisions: bool = True

    def start_turn(self, turn: int, *, record_decisions: bool) -> None:
        self._current_turn = turn
        self._record_decisions = record_decisions
        self.turn_calls = []

    def _rec(self, method_kind: str, choice: Any) -> int:
        idx = len(self.turn_calls)
        self.turn_calls.append(_RecordedCall(idx, method_kind, choice))
        return idx

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        act = self._inner.choose_wave_action(obs, legal_actions, wave=wave)
        idx = self._rec("WAVE", act)
        if self._record_decisions and len(legal_actions) >= 2:
            if wave == 1:
                fam = "VAGUE_1"
            elif obs.tentative_wave2:
                fam = "CONFIRMATION_REFLEXION"
            else:
                fam = "VAGUE_2"
            self.decisions.append(
                _DecisionPoint(self._current_turn, idx, fam, "", legal_actions, act)
            )
            if len(act) == 3 and act[0] == "TUILE" and isinstance(act[2], bool):
                toggled: Action = ("TUILE", act[1], not act[2])
                if toggled in legal_actions:
                    self.decisions.append(
                        _DecisionPoint(
                            self._current_turn,
                            idx,
                            "TAMBOUR_APPEL",
                            str(act[1]),
                            (act, toggled),
                            act,
                        )
                    )
        return act

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        if self._inner_lock is not None:
            locked = bool(self._inner_lock(obs, action, legal_actions))
        else:
            locked = True
        self._rec("WAVE2_LOCK", locked)
        return locked

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        ch = self._inner.choose_oiseaux_die(obs, piece, dice)
        idx = self._rec("OISEAUX", ch)
        if self._record_decisions and dice[0] != dice[1]:
            self.decisions.append(
                _DecisionPoint(self._current_turn, idx, "DE_OISEAUX", "", (0, 1), ch)
            )
        return ch

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        ch = self._inner.choose_order(obs, context, items)
        idx = self._rec("ORDER", ch)
        if self._record_decisions and len(items) >= 2:
            # Les ordres portent en général sur 2 éléments ; si 2 éléments, deux permutations légales.
            if len(items) == 2:
                perms: tuple[Any, ...] = ((items[0], items[1]), (items[1], items[0]))
            else:
                alt = tuple(reversed(items))
                perms = (ch, alt) if alt != ch else (ch,)
            if len(perms) >= 2:
                self.decisions.append(
                    _DecisionPoint(
                        self._current_turn,
                        idx,
                        "ENGAGEMENT_TUILE",
                        f"ORDRE:{context}",
                        perms,
                        ch,
                    )
                )
        return ch

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        ch = self._inner.choose_option(obs, context, tile_id, options)
        idx = self._rec("OPTION", ch)
        if self._record_decisions and len(options) >= 2:
            self.decisions.append(
                _DecisionPoint(
                    self._current_turn,
                    idx,
                    "ENGAGEMENT_TUILE",
                    tile_id or f"OPTION:{context}",
                    options,
                    ch,
                )
            )
        return ch

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        ch = self._inner.choose_accalmie_action(obs, legal_actions)
        idx = self._rec("ACCALMIE", ch)
        if self._record_decisions and len(legal_actions) >= 2:
            self.decisions.append(
                _DecisionPoint(
                    self._current_turn, idx, "ACCALMIE_5A", "", legal_actions, ch
                )
            )
        return ch


class _ReplayThenBranchAgent:
    """Rejoue le préfixe exact du tour, injecte 1 coup ponctuel, puis délègue à un bot neuf isolé."""

    def __init__(
        self,
        prefix_calls: Sequence[_RecordedCall],
        target_call_idx: int,
        override_choice: Any,
        continuation_agent: Agent,
    ) -> None:
        self._prefix = prefix_calls
        self._target = target_call_idx
        self._override = override_choice
        self._cont = continuation_agent
        self._cont_lock = getattr(continuation_agent, "choose_wave2_lock", None)
        self._cursor = 0

    def _next(self, method_kind: str) -> tuple[bool, Any]:
        idx = self._cursor
        self._cursor += 1
        if idx < self._target:
            rec = self._prefix[idx]
            if rec.method_kind == method_kind:
                return (True, rec.choice)
            # En cas improbable de désalignement (ne doit jamais arriver sur un clone exact)
            return (False, None)
        if idx == self._target:
            return (True, self._override)
        return (False, None)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        hit, val = self._next("WAVE")
        if hit and val in legal_actions:
            return val
        return self._cont.choose_wave_action(obs, legal_actions, wave=wave)

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        hit, val = self._next("WAVE2_LOCK")
        if hit:
            return bool(val)
        if self._cont_lock is not None:
            return bool(self._cont_lock(obs, action, legal_actions))
        return True

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        hit, val = self._next("OISEAUX")
        if hit and val in (0, 1):
            return int(val)
        return self._cont.choose_oiseaux_die(obs, piece, dice)

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        hit, val = self._next("ORDER")
        if hit and set(val) == set(items) and len(val) == len(items):
            return tuple(val)
        return self._cont.choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        hit, val = self._next("OPTION")
        if hit and val in options:
            return val
        return self._cont.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        hit, val = self._next("ACCALMIE")
        if hit and val in legal_actions:
            return val
        return self._cont.choose_accalmie_action(obs, legal_actions)


def _aggregate_decision_records(
    all_decisions: Sequence[_DecisionPoint],
    sampled_evals: Sequence[dict[str, Any]],
    n_games: int,
) -> dict[str, Any]:
    fam_dec: dict[str, list[_DecisionPoint]] = {f: [] for f in STOP_FAMILIES}
    tile_dec: dict[str, list[_DecisionPoint]] = {}
    for d in all_decisions:
        fam_dec.setdefault(d.family, []).append(d)
        if d.family == "ENGAGEMENT_TUILE" and d.tile_id:
            tile_dec.setdefault(d.tile_id, []).append(d)

    fam_eval: dict[str, list[dict[str, Any]]] = {f: [] for f in STOP_FAMILIES}
    tile_eval: dict[str, list[dict[str, Any]]] = {}
    for ev in sampled_evals:
        fam_eval.setdefault(ev["family"], []).append(ev)
        if ev["family"] == "ENGAGEMENT_TUILE" and ev["tile_id"]:
            tile_eval.setdefault(ev["tile_id"], []).append(ev)

    def _build_entry(
        decs: Sequence[_DecisionPoint], evs: Sequence[dict[str, Any]]
    ) -> dict[str, Any]:
        n_dec = len(decs)
        n_ev = len(evs)
        freq = (float(n_dec) / float(n_games)) if n_games > 0 else 0.0
        mean_legal = _mean([float(len(d.legal_choices)) for d in decs])
        pct_bin = (
            100.0 * sum(1 for d in decs if len(d.legal_choices) == 2) / float(n_dec)
            if n_dec > 0
            else 0.0
        )
        perte_unif = _mean([float(e["perte_unif"]) for e in evs])
        perte_alt = _mean([float(e["perte_alt"]) for e in evs])
        return {
            "n_decisions": n_dec,
            "frequence_par_partie": _r4(freq),
            "n_echantillons": n_ev,
            "nb_coups_legaux_moyen": _r4(mean_legal),
            "pct_binaires": _r4(pct_bin),
            "perte_hasard_uniforme_arbres": _r4(perte_unif),
            "perte_alternative_arbres": _r4(perte_alt),
            "ALERTE_FAUX_CHOIX": bool(n_ev > 0 and perte_unif < FAUX_CHOIX_SEUIL_ARBRES),
        }

    par_famille = {
        fam: _build_entry(fam_dec.get(fam, ()), fam_eval.get(fam, ()))
        for fam in STOP_FAMILIES
    }
    par_tuile = {
        tid: _build_entry(tile_dec[tid], tile_eval.get(tid, ()))
        for tid in sorted(tile_dec)
    }
    return {
        "par_famille": par_famille,
        "par_tuile_engagement": par_tuile,
    }


def probe_game_decision_stakes(
    state: GameState,
    scenario: GameScenario,
    agent_factory: AgentFactory,
    *,
    bot_seed: int,
    sampling_rate: float = 1.0,
    probe_seed: int = 0,
    check_invariants: bool = False,
) -> tuple[GameState, dict[str, Any]]:
    """Exécute la partie principale puis évalue à part les enjeux décisionnels sans contaminer son RNG."""
    if not (0.0 < sampling_rate <= 1.0):
        raise ValueError(f"sampling_rate doit être dans ]0, 1] (reçu {sampling_rate})")

    recorder = _RecordingAgent(agent_factory(bot_seed))
    turn_snapshots: dict[int, GameState] = {}
    turn_calls_by_turn: dict[int, list[_RecordedCall]] = {}

    def _on_turn_start(st: GameState) -> None:
        t = st.tour
        active = st.triomphe_snapshot is None
        recorder.start_turn(t, record_decisions=active)
        if active:
            turn_snapshots[t] = st.clone()

    def _on_turn_end(st: GameState, finished_turn: int) -> None:
        if finished_turn in turn_snapshots:
            turn_calls_by_turn[finished_turn] = list(recorder.turn_calls)

    run_game_with_hooks(
        state,
        scenario,
        recorder,  # type: ignore[arg-type]
        on_turn_start=_on_turn_start,
        on_turn_end=_on_turn_end,
        check_invariants=check_invariants,
    )

    sample_rng = random.Random(
        derived_seed("enjeu_sample", probe_seed, bot_seed, scenario.scenario_seed)
    )
    sampled_evals: list[dict[str, Any]] = []
    for dec in recorder.decisions:
        if dec.turn not in turn_snapshots or dec.turn not in turn_calls_by_turn:
            continue
        if sampling_rate < 1.0 and sample_rng.random() >= sampling_rate:
            continue
        branch_rng = random.Random(
            derived_seed(
                "enjeu_branch",
                probe_seed,
                bot_seed,
                scenario.scenario_seed,
                dec.turn,
                dec.call_idx,
                dec.family,
                dec.tile_id,
            )
        )
        u_choice = branch_rng.choice(dec.legal_choices)
        if u_choice != dec.bot_choice:
            alt_choice = u_choice
        else:
            others = [c for c in dec.legal_choices if c != dec.bot_choice]
            alt_choice = branch_rng.choice(others) if others else dec.bot_choice

        cont_seed = derived_seed(
            "enjeu_cont", probe_seed, bot_seed, scenario.scenario_seed, dec.turn, dec.call_idx
        )
        prefix = turn_calls_by_turn[dec.turn]
        snap = turn_snapshots[dec.turn]

        st_base = snap.clone()
        ag_base = _ReplayThenBranchAgent(
            prefix, dec.call_idx, dec.bot_choice, agent_factory(cont_seed)
        )
        play_game(st_base, scenario, ag_base, check_invariants=False)  # type: ignore[arg-type]
        score_base = official_result_of(st_base).score_final

        st_alt = snap.clone()
        ag_alt = _ReplayThenBranchAgent(
            prefix, dec.call_idx, alt_choice, agent_factory(cont_seed)
        )
        play_game(st_alt, scenario, ag_alt, check_invariants=False)  # type: ignore[arg-type]
        score_alt = official_result_of(st_alt).score_final

        perte_alt = float(score_base - score_alt)
        perte_unif = 0.0 if u_choice == dec.bot_choice else perte_alt
        sampled_evals.append(
            {
                "turn": dec.turn,
                "call_idx": dec.call_idx,
                "family": dec.family,
                "tile_id": dec.tile_id,
                "nb_coups_legaux": len(dec.legal_choices),
                "perte_unif": perte_unif,
                "perte_alt": perte_alt,
            }
        )

    return state, {
        "decisions": recorder.decisions,
        "sampled_evals": sampled_evals,
    }


def run_decision_stakes_probe(
    *,
    bot: str | AgentFactory = "B3_ATTENTIF",
    n_tables: int | None = 8,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    seeds_per_start: int = 1,
    sampling_rate: float = 0.25,
    base_seed: int = 20261227,
    config_overrides: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Lance la sonde d'enjeu décisionnel (« Vrai choix vs Hasard ») sur un lot de tables."""
    if seeds_per_start <= 0:
        raise ValueError(f"seeds_per_start doit être >= 1 (reçu {seeds_per_start})")
    factory = resolve_agent_factory(bot)
    starts = select_starts(
        n_tables=n_tables,
        difficulties=difficulties,
        n_players=n_players,
    )
    all_decisions: list[_DecisionPoint] = []
    all_evals: list[dict[str, Any]] = []
    n_games = 0
    for circle, diff in starts:
        for rep_idx in range(seeds_per_start):
            sc_seed = derived_seed("enjeu_sc", base_seed, circle.circle_id, diff, rep_idx)
            b_seed = derived_seed("enjeu_bot", base_seed, circle.circle_id, diff, rep_idx)
            sc = GameScenario.generate(sc_seed)
            cfg: GameConfig = make_game_config(
                circle, diff, config_overrides, continue_after_triomphe=True
            )
            st = GameState(cfg)
            _, data = probe_game_decision_stakes(
                st,
                sc,
                factory,
                bot_seed=b_seed,
                sampling_rate=sampling_rate,
                probe_seed=base_seed,
            )
            all_decisions.extend(data["decisions"])
            all_evals.extend(data["sampled_evals"])
            n_games += 1

    agg = _aggregate_decision_records(all_decisions, all_evals, n_games)
    return {
        "schema": "c2-sonde-enjeux-v1",
        "bot": bot if isinstance(bot, str) else "custom_agent",
        "n_games": n_games,
        "sampling_rate": sampling_rate,
        "seuil_faux_choix_arbres": FAUX_CHOIX_SEUIL_ARBRES,
        **agg,
    }


def render_decision_stakes_markdown(report: dict[str, Any]) -> str:
    """Rend le rapport de la sonde d'enjeu décisionnel en tableau Markdown."""
    lines = [
        f"### Sonde d'enjeu décisionnel (« Vrai choix vs Hasard ») — {report['bot']} ({report['n_games']} parties, taux={report['sampling_rate']})",
        "",
        "| Famille d'arrêt | Fréq/partie | Échant. | Coups légaux moy. | % binaires | Perte hasard unif. | Perte alternative | Alerte |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for fam in STOP_FAMILIES:
        row = report["par_famille"][fam]
        flag = "`ALERTE_FAUX_CHOIX`" if row["ALERTE_FAUX_CHOIX"] else "OK"
        lines.append(
            f"| `{fam}` | {row['frequence_par_partie']:.2f} | {row['n_echantillons']} | "
            f"{row['nb_coups_legaux_moyen']:.2f} | {row['pct_binaires']:.1f}% | "
            f"{row['perte_hasard_uniforme_arbres']:+.3f} | {row['perte_alternative_arbres']:+.3f} | {flag} |"
        )
    by_tile = report.get("par_tuile_engagement") or {}
    if by_tile:
        lines.extend(
            [
                "",
                "| Tuile (`ENGAGEMENT_TUILE`) | Fréq/partie | Échant. | Coups légaux moy. | Perte hasard unif. | Perte alternative | Alerte |",
                "|---|---:|---:|---:|---:|---:|---|",
            ]
        )
        for tid, row in by_tile.items():
            flag = "`ALERTE_FAUX_CHOIX`" if row["ALERTE_FAUX_CHOIX"] else "OK"
            lines.append(
                f"| `{tid}` | {row['frequence_par_partie']:.2f} | {row['n_echantillons']} | "
                f"{row['nb_coups_legaux_moyen']:.2f} | {row['perte_hasard_uniforme_arbres']:+.3f} | "
                f"{row['perte_alternative_arbres']:+.3f} | {flag} |"
            )
    return "\n".join(lines)
