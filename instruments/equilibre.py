"""Instrument 2 (Phase 0 C2) : comparateur recalé à difficulté égale (sans note unique)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from campaigns.metrics_s3 import GameSample, extract_game_sample
from campaigns.stats import cvar20
from engine.assises import UNIVERSAL_ORDER
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameState
from instruments.common import (
    AgentFactory,
    derived_seed,
    make_game_config,
    outcome_key,
    resolve_agent_factory,
    select_starts,
)

OUTCOME_KEYS: tuple[str, ...] = ("tour_7", "eveil", "sommeil", "double")
TABLE_SIZES: tuple[int, ...] = (3, 4, 5, 6)
_EPS_DENOM = 1e-9


def _r4(val: float | None) -> float | None:
    return None if val is None else round(float(val), 4)


def _mean(vals: Sequence[float]) -> float:
    return (sum(vals) / float(len(vals))) if vals else 0.0


def _lerp(a: float | None, b: float | None, alpha: float) -> float | None:
    if a is None or b is None:
        return None
    return (1.0 - alpha) * a + alpha * b


def _diff(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return a - b


def _pair_samples(
    ref_samples: Sequence[GameSample],
    var_samples: Sequence[GameSample],
    label: str,
) -> tuple[list[GameSample], list[GameSample]]:
    ref_map: dict[tuple[int, int, int], GameSample] = {}
    for s in ref_samples:
        key = s.pair_key
        if key in ref_map:
            raise ValueError(f"Doublon témoin ({label}) pour la clé {key}")
        ref_map[key] = s

    refs: list[GameSample] = []
    vars_: list[GameSample] = []
    seen_var: set[tuple[int, int, int]] = set()
    for v in var_samples:
        key = v.pair_key
        if key in seen_var:
            raise ValueError(f"Doublon variante ({label}) pour la clé {key}")
        seen_var.add(key)
        r = ref_map.get(key)
        if r is not None:
            refs.append(r)
            vars_.append(v)

    if not refs:
        raise ValueError(f"Aucune paire commune pour le niveau {label}.")
    return refs, vars_


def _summarize_arm(samples: Sequence[GameSample]) -> dict[str, Any]:
    n = len(samples)
    scores_off = [float(s.official_score_final) for s in samples]
    scores_pct = [100.0 * s.official_ratio_score for s in samples]

    by_peuple: dict[str, list[float]] = {p: [] for p in UNIVERSAL_ORDER}
    by_size_arbres: dict[int, list[float]] = {k: [] for k in TABLE_SIZES}
    by_size_pct: dict[int, list[float]] = {k: [] for k in TABLE_SIZES}
    outcome_counts = {k: 0 for k in OUTCOME_KEYS}

    for s in samples:
        per_ray_init = float(s.total_palets) / float(s.n_players)
        for p_name, trees in zip(s.peuples, s.ray_trees_official, strict=True):
            by_peuple[p_name].append(11.0 * float(trees) / per_ray_init)
        by_size_arbres[s.n_players].append(float(s.official_score_final))
        by_size_pct[s.n_players].append(100.0 * s.official_ratio_score)
        ok = outcome_key(s.official_outcome)
        outcome_counts[ok] = outcome_counts.get(ok, 0) + 1

    survie_peuple: dict[str, float | None] = {
        p: (_mean(by_peuple[p]) if by_peuple[p] else None) for p in UNIVERSAL_ORDER
    }
    present_surv = [v for v in survie_peuple.values() if v is not None]
    ecart_peuples = (
        (max(present_surv) - min(present_surv)) if len(present_surv) >= 2 else None
    )

    score_taille_arbres: dict[str, float | None] = {
        str(k): (_mean(by_size_arbres[k]) if by_size_arbres[k] else None)
        for k in TABLE_SIZES
    }
    score_taille_pct: dict[str, float | None] = {
        str(k): (_mean(by_size_pct[k]) if by_size_pct[k] else None)
        for k in TABLE_SIZES
    }

    s3_a, s6_a = score_taille_arbres["3"], score_taille_arbres["6"]
    s3_p, s6_p = score_taille_pct["3"], score_taille_pct["6"]

    return {
        "n_games": n,
        "score_officiel_arbres": _mean(scores_off),
        "score_officiel_pct": _mean(scores_pct),
        "survie_par_peuple_sur_11": survie_peuple,
        "ecart_max_inter_peuples": ecart_peuples,
        "score_par_taille_arbres": score_taille_arbres,
        "score_par_taille_pct": score_taille_pct,
        "ecart_6j_moins_3j_arbres": _diff(s6_a, s3_a),
        "ecart_6j_moins_3j_pct": _diff(s6_p, s3_p),
        "plancher_20pct_pires_arbres": cvar20(scores_off),
        "plancher_20pct_pires_pct": cvar20(scores_pct),
        "arrets_bga_par_tour": _mean([s.bga_pauses_per_turn for s in samples]),
        "manipulations_par_partie": _mean([float(s.phys_ops) for s in samples]),
        "manipulations_par_tour": _mean([s.phys_ops_per_turn for s in samples]),
        "parts_fins_pct": {
            k: (100.0 * float(outcome_counts[k]) / float(n) if n > 0 else 0.0)
            for k in OUTCOME_KEYS
        },
    }


def _round_summary(summary: dict[str, Any]) -> dict[str, Any]:
    return {
        "n_games": summary["n_games"],
        "score_officiel_arbres": _r4(summary["score_officiel_arbres"]),
        "score_officiel_pct": _r4(summary["score_officiel_pct"]),
        "survie_par_peuple_sur_11": {
            p: _r4(v) for p, v in summary["survie_par_peuple_sur_11"].items()
        },
        "ecart_max_inter_peuples": _r4(summary["ecart_max_inter_peuples"]),
        "score_par_taille_arbres": {
            k: _r4(v) for k, v in summary["score_par_taille_arbres"].items()
        },
        "score_par_taille_pct": {
            k: _r4(v) for k, v in summary["score_par_taille_pct"].items()
        },
        "ecart_6j_moins_3j_arbres": _r4(summary["ecart_6j_moins_3j_arbres"]),
        "ecart_6j_moins_3j_pct": _r4(summary["ecart_6j_moins_3j_pct"]),
        "plancher_20pct_pires_arbres": _r4(summary["plancher_20pct_pires_arbres"]),
        "plancher_20pct_pires_pct": _r4(summary["plancher_20pct_pires_pct"]),
        "arrets_bga_par_tour": _r4(summary["arrets_bga_par_tour"]),
        "manipulations_par_partie": _r4(summary["manipulations_par_partie"]),
        "manipulations_par_tour": _r4(summary["manipulations_par_tour"]),
        "parts_fins_pct": {k: _r4(v) for k, v in summary["parts_fins_pct"].items()},
    }


def _project_arm(
    vn: dict[str, Any],
    vd: dict[str, Any],
    alpha: float,
) -> dict[str, Any]:
    survie_proj: dict[str, float | None] = {
        p: _lerp(vn["survie_par_peuple_sur_11"][p], vd["survie_par_peuple_sur_11"][p], alpha)
        for p in UNIVERSAL_ORDER
    }
    present = [v for v in survie_proj.values() if v is not None]
    ecart_peuples_proj = (max(present) - min(present)) if len(present) >= 2 else None

    taille_arbres_proj: dict[str, float | None] = {
        str(k): _lerp(vn["score_par_taille_arbres"][str(k)], vd["score_par_taille_arbres"][str(k)], alpha)
        for k in TABLE_SIZES
    }
    taille_pct_proj: dict[str, float | None] = {
        str(k): _lerp(vn["score_par_taille_pct"][str(k)], vd["score_par_taille_pct"][str(k)], alpha)
        for k in TABLE_SIZES
    }

    return {
        "n_games": vn["n_games"],
        "score_officiel_arbres": _lerp(vn["score_officiel_arbres"], vd["score_officiel_arbres"], alpha),
        "score_officiel_pct": _lerp(vn["score_officiel_pct"], vd["score_officiel_pct"], alpha),
        "survie_par_peuple_sur_11": survie_proj,
        "ecart_max_inter_peuples": ecart_peuples_proj,
        "score_par_taille_arbres": taille_arbres_proj,
        "score_par_taille_pct": taille_pct_proj,
        "ecart_6j_moins_3j_arbres": _lerp(vn["ecart_6j_moins_3j_arbres"], vd["ecart_6j_moins_3j_arbres"], alpha),
        "ecart_6j_moins_3j_pct": _lerp(vn["ecart_6j_moins_3j_pct"], vd["ecart_6j_moins_3j_pct"], alpha),
        "plancher_20pct_pires_arbres": _lerp(vn["plancher_20pct_pires_arbres"], vd["plancher_20pct_pires_arbres"], alpha),
        "plancher_20pct_pires_pct": _lerp(vn["plancher_20pct_pires_pct"], vd["plancher_20pct_pires_pct"], alpha),
        "arrets_bga_par_tour": _lerp(vn["arrets_bga_par_tour"], vd["arrets_bga_par_tour"], alpha),
        "manipulations_par_partie": _lerp(vn["manipulations_par_partie"], vd["manipulations_par_partie"], alpha),
        "manipulations_par_tour": _lerp(vn["manipulations_par_tour"], vd["manipulations_par_tour"], alpha),
        "parts_fins_pct": {
            k: _lerp(vn["parts_fins_pct"][k], vd["parts_fins_pct"][k], alpha)
            for k in OUTCOME_KEYS
        },
    }


def _side_by_side_row(
    temoin: float | None,
    brut: float | None,
    recale: float | None,
) -> dict[str, float | None]:
    return {
        "temoin": _r4(temoin),
        "variante_brute": _r4(brut),
        "ecart_brut": _r4(_diff(brut, temoin)),
        "variante_recalee": _r4(recale),
        "ecart_recale": _r4(_diff(recale, temoin)),
    }


def _build_rescaled_block(
    target_name: str,
    t_target: dict[str, Any],
    v_same: dict[str, Any],
    vn: dict[str, Any],
    vd: dict[str, Any],
    prog_pair: dict[str, Any] | None,
) -> dict[str, Any]:
    s_vn = float(vn["score_officiel_arbres"])
    s_vd = float(vd["score_officiel_arbres"])
    denom = s_vd - s_vn
    if abs(denom) < _EPS_DENOM:
        return {
            "cible": target_name,
            "alpha": None,
            "EXTRAPOLATION_HORS_PLAGE": False,
            "avertissement": "DENOMINATEUR_NUL",
            "comparaison": None,
        }

    alpha = (float(t_target["score_officiel_arbres"]) - s_vn) / denom
    hors_plage = bool(alpha < 0.0 or alpha > 1.0)
    v_rec = _project_arm(vn, vd, alpha)

    comparaison: dict[str, Any] = {
        "score_officiel_arbres": _side_by_side_row(
            t_target["score_officiel_arbres"], v_same["score_officiel_arbres"], v_rec["score_officiel_arbres"]
        ),
        "score_officiel_pct": _side_by_side_row(
            t_target["score_officiel_pct"], v_same["score_officiel_pct"], v_rec["score_officiel_pct"]
        ),
        "ecart_max_inter_peuples": _side_by_side_row(
            t_target["ecart_max_inter_peuples"], v_same["ecart_max_inter_peuples"], v_rec["ecart_max_inter_peuples"]
        ),
        "ecart_6j_moins_3j_arbres": _side_by_side_row(
            t_target["ecart_6j_moins_3j_arbres"], v_same["ecart_6j_moins_3j_arbres"], v_rec["ecart_6j_moins_3j_arbres"]
        ),
        "ecart_6j_moins_3j_pct": _side_by_side_row(
            t_target["ecart_6j_moins_3j_pct"], v_same["ecart_6j_moins_3j_pct"], v_rec["ecart_6j_moins_3j_pct"]
        ),
        "plancher_20pct_pires_arbres": _side_by_side_row(
            t_target["plancher_20pct_pires_arbres"], v_same["plancher_20pct_pires_arbres"], v_rec["plancher_20pct_pires_arbres"]
        ),
        "plancher_20pct_pires_pct": _side_by_side_row(
            t_target["plancher_20pct_pires_pct"], v_same["plancher_20pct_pires_pct"], v_rec["plancher_20pct_pires_pct"]
        ),
        "arrets_bga_par_tour": _side_by_side_row(
            t_target["arrets_bga_par_tour"], v_same["arrets_bga_par_tour"], v_rec["arrets_bga_par_tour"]
        ),
        "manipulations_par_partie": _side_by_side_row(
            t_target["manipulations_par_partie"], v_same["manipulations_par_partie"], v_rec["manipulations_par_partie"]
        ),
        "manipulations_par_tour": _side_by_side_row(
            t_target["manipulations_par_tour"], v_same["manipulations_par_tour"], v_rec["manipulations_par_tour"]
        ),
        "survie_par_peuple_sur_11": {
            p: _side_by_side_row(
                t_target["survie_par_peuple_sur_11"][p],
                v_same["survie_par_peuple_sur_11"][p],
                v_rec["survie_par_peuple_sur_11"][p],
            )
            for p in UNIVERSAL_ORDER
        },
        "parts_fins_pct": {
            k: _side_by_side_row(
                t_target["parts_fins_pct"][k],
                v_same["parts_fins_pct"][k],
                v_rec["parts_fins_pct"][k],
            )
            for k in OUTCOME_KEYS
        },
    }

    if prog_pair is not None:
        t_prog = prog_pair["T_NORMAL"] if target_name == "T_NORMAL" else prog_pair["T_DIFFICILE"]
        v_prog_same = prog_pair["V_NORMAL"] if target_name == "T_NORMAL" else prog_pair["V_DIFFICILE"]
        v_prog_rec_arbres = _lerp(
            prog_pair["V_NORMAL"]["arbres"], prog_pair["V_DIFFICILE"]["arbres"], alpha
        )
        v_prog_rec_pct = _lerp(
            prog_pair["V_NORMAL"]["pct"], prog_pair["V_DIFFICILE"]["pct"], alpha
        )
        comparaison["progression_debutant_expert_arbres"] = _side_by_side_row(
            t_prog["arbres"], v_prog_same["arbres"], v_prog_rec_arbres
        )
        comparaison["progression_debutant_expert_pct"] = _side_by_side_row(
            t_prog["pct"], v_prog_same["pct"], v_prog_rec_pct
        )

    return {
        "cible": target_name,
        "alpha": _r4(alpha),
        "alpha_exact": alpha,
        "EXTRAPOLATION_HORS_PLAGE": hors_plage,
        "avertissement": (
            f"EXTRAPOLATION_HORS_PLAGE (alpha={alpha:.4f})" if hors_plage else None
        ),
        "comparaison": comparaison,
    }


def _centered_differential(t_sum: dict[str, Any], v_sum: dict[str, Any]) -> dict[str, Any]:
    trans_arbres = float(v_sum["score_officiel_arbres"]) - float(t_sum["score_officiel_arbres"])
    trans_pct = float(v_sum["score_officiel_pct"]) - float(t_sum["score_officiel_pct"])

    raw_peuple_deltas: dict[str, float | None] = {
        p: _diff(v_sum["survie_par_peuple_sur_11"][p], t_sum["survie_par_peuple_sur_11"][p])
        for p in UNIVERSAL_ORDER
    }
    present_pd = [d for d in raw_peuple_deltas.values() if d is not None]
    mean_pd = _mean(present_pd) if present_pd else 0.0
    def_peuple = {
        p: (None if d is None else _r4(d - mean_pd))
        for p, d in raw_peuple_deltas.items()
    }

    def_taille_arbres = {
        str(k): (
            None
            if (v_sum["score_par_taille_arbres"][str(k)] is None or t_sum["score_par_taille_arbres"][str(k)] is None)
            else _r4(
                (v_sum["score_par_taille_arbres"][str(k)] - t_sum["score_par_taille_arbres"][str(k)])
                - trans_arbres
            )
        )
        for k in TABLE_SIZES
    }
    def_taille_pct = {
        str(k): (
            None
            if (v_sum["score_par_taille_pct"][str(k)] is None or t_sum["score_par_taille_pct"][str(k)] is None)
            else _r4(
                (v_sum["score_par_taille_pct"][str(k)] - t_sum["score_par_taille_pct"][str(k)])
                - trans_pct
            )
        )
        for k in TABLE_SIZES
    }

    d_cvar_a = float(v_sum["plancher_20pct_pires_arbres"]) - float(t_sum["plancher_20pct_pires_arbres"])
    d_cvar_p = float(v_sum["plancher_20pct_pires_pct"]) - float(t_sum["plancher_20pct_pires_pct"])

    return {
        "translation_globale_arbres": _r4(trans_arbres),
        "translation_globale_pct": _r4(trans_pct),
        "deformation_centree_peuples_sur_11": def_peuple,
        "deformation_centree_tailles_arbres": def_taille_arbres,
        "deformation_centree_tailles_pct": def_taille_pct,
        "deformation_centree_20pct_pires_arbres": _r4(d_cvar_a - trans_arbres),
        "deformation_centree_20pct_pires_pct": _r4(d_cvar_p - trans_pct),
    }


def _compute_progression_pair(
    prog: Mapping[str, Sequence[GameSample]],
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("T_NORMAL", "T_DIFFICILE", "V_NORMAL", "V_DIFFICILE"):
        deb_s = prog[f"{key}_DEBUTANT"]
        exp_s = prog[f"{key}_EXPERT"]
        deb_a = _mean([float(s.official_score_final) for s in deb_s])
        exp_a = _mean([float(s.official_score_final) for s in exp_s])
        deb_p = _mean([100.0 * s.official_ratio_score for s in deb_s])
        exp_p = _mean([100.0 * s.official_ratio_score for s in exp_s])
        out[key] = {"arbres": exp_a - deb_a, "pct": exp_p - deb_p}
    return out


def compare_rescaled_difficulty(
    t_normal: Sequence[GameSample],
    t_difficile: Sequence[GameSample],
    v_normal: Sequence[GameSample],
    v_difficile: Sequence[GameSample],
    *,
    extra_bots_progression: Mapping[str, Sequence[GameSample]] | None = None,
    label_t: str = "temoin",
    label_v: str = "variante",
) -> dict[str, Any]:
    """Compare un témoin T et une variante V en Brut et en Recalé à difficulté égale (sans note unique)."""
    tn_p, vn_p = _pair_samples(t_normal, v_normal, "NORMAL")
    td_p, vd_p = _pair_samples(t_difficile, v_difficile, "DIFFICILE")

    s_tn = _summarize_arm(tn_p)
    s_td = _summarize_arm(td_p)
    s_vn = _summarize_arm(vn_p)
    s_vd = _summarize_arm(vd_p)

    prog_pair = (
        _compute_progression_pair(extra_bots_progression)
        if extra_bots_progression is not None
        else None
    )

    return {
        "schema": "c2-equilibre-recale-v1",
        "label_t": label_t,
        "label_v": label_v,
        "n_pairs_normal": len(tn_p),
        "n_pairs_difficile": len(td_p),
        "resumes_bruts": {
            "T_NORMAL": _round_summary(s_tn),
            "T_DIFFICILE": _round_summary(s_td),
            "V_NORMAL": _round_summary(s_vn),
            "V_DIFFICILE": _round_summary(s_vd),
        },
        "methode_a_recalage": {
            "aligne_sur_T_NORMAL": _build_rescaled_block(
                "T_NORMAL", s_tn, s_vn, s_vn, s_vd, prog_pair
            ),
            "aligne_sur_T_DIFFICILE": _build_rescaled_block(
                "T_DIFFICILE", s_td, s_vd, s_vn, s_vd, prog_pair
            ),
        },
        "methode_b_differentiel_centre": {
            "NORMAL": _centered_differential(s_tn, s_vn),
            "DIFFICILE": _centered_differential(s_td, s_vd),
        },
    }


def _play_batch(
    starts: Sequence[tuple[Any, str]],
    overrides: Mapping[str, Any] | None,
    factory: AgentFactory,
    *,
    seeds_per_start: int,
    base_seed: int,
) -> list[GameSample]:
    samples: list[GameSample] = []
    for circle, diff in starts:
        for rep_idx in range(seeds_per_start):
            sc_seed = derived_seed("eq_sc", base_seed, circle.circle_id, diff, rep_idx)
            b_seed = derived_seed("eq_bot", base_seed, circle.circle_id, diff, rep_idx)
            sc = GameScenario.generate(sc_seed)
            st = GameState(
                make_game_config(circle, diff, overrides, continue_after_triomphe=True)
            )
            play_game(st, sc, factory(b_seed), check_invariants=False)
            samples.append(
                extract_game_sample(
                    st, circle.circle_id, rep_idx, scenario_seed=sc_seed, bot_seed=b_seed
                )
            )
    return samples


def run_equilibre_rescaled(
    *,
    t_overrides: Mapping[str, Any] | None = None,
    v_overrides: Mapping[str, Any] | None = None,
    bot: str | AgentFactory = "B3_ATTENTIF",
    progression_bots: tuple[str | AgentFactory, str | AgentFactory] | None = None,
    n_tables: int | None = 12,
    n_players: Sequence[int] = (3, 4, 5, 6),
    seeds_per_start: int = 1,
    base_seed: int = 20261227,
    label_t: str = "temoin",
    label_v: str = "variante",
) -> dict[str, Any]:
    """Joue T et V en NORMAL et DIFFICILE sur mêmes tables/graines puis calcule le recalage."""
    if seeds_per_start <= 0:
        raise ValueError(f"seeds_per_start doit être >= 1 (reçu {seeds_per_start})")
    starts_n = select_starts(n_tables=n_tables, difficulties=("NORMAL",), n_players=n_players)
    starts_d = select_starts(n_tables=n_tables, difficulties=("DIFFICILE",), n_players=n_players)
    factory = resolve_agent_factory(bot)

    t_n = _play_batch(starts_n, t_overrides, factory, seeds_per_start=seeds_per_start, base_seed=base_seed)
    t_d = _play_batch(starts_d, t_overrides, factory, seeds_per_start=seeds_per_start, base_seed=base_seed)
    v_n = _play_batch(starts_n, v_overrides, factory, seeds_per_start=seeds_per_start, base_seed=base_seed)
    v_d = _play_batch(starts_d, v_overrides, factory, seeds_per_start=seeds_per_start, base_seed=base_seed)

    extra_prog: dict[str, Sequence[GameSample]] | None = None
    if progression_bots is not None:
        deb_f = resolve_agent_factory(progression_bots[0])
        exp_f = resolve_agent_factory(progression_bots[1])
        extra_prog = {
            "T_NORMAL_DEBUTANT": _play_batch(starts_n, t_overrides, deb_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "T_NORMAL_EXPERT": _play_batch(starts_n, t_overrides, exp_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "T_DIFFICILE_DEBUTANT": _play_batch(starts_d, t_overrides, deb_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "T_DIFFICILE_EXPERT": _play_batch(starts_d, t_overrides, exp_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "V_NORMAL_DEBUTANT": _play_batch(starts_n, v_overrides, deb_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "V_NORMAL_EXPERT": _play_batch(starts_n, v_overrides, exp_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "V_DIFFICILE_DEBUTANT": _play_batch(starts_d, v_overrides, deb_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
            "V_DIFFICILE_EXPERT": _play_batch(starts_d, v_overrides, exp_f, seeds_per_start=seeds_per_start, base_seed=base_seed),
        }

    report = compare_rescaled_difficulty(
        t_n,
        t_d,
        v_n,
        v_d,
        extra_bots_progression=extra_prog,
        label_t=label_t,
        label_v=label_v,
    )
    report["bot"] = bot if isinstance(bot, str) else "custom_agent"
    return report


def _fmt(val: float | None) -> str:
    return "n/d" if val is None else f"{val:+.3f}"


def _fmt_abs(val: float | None) -> str:
    return "n/d" if val is None else f"{val:.3f}"


def render_equilibre_markdown(report: dict[str, Any]) -> str:
    """Rend le comparateur recalé en Markdown côte à côte Brut vs Recalé (aucune note unique)."""
    lines = [
        f"### Comparateur recalé à difficulté égale — `{report['label_t']}` vs `{report['label_v']}`",
        f"Paires : NORMAL={report['n_pairs_normal']}, DIFFICILE={report['n_pairs_difficile']} (sans note scalaire unique).",
        "",
    ]
    for key in ("aligne_sur_T_NORMAL", "aligne_sur_T_DIFFICILE"):
        blk = report["methode_a_recalage"][key]
        warn = f" — **{blk['avertissement']}**" if blk["avertissement"] else ""
        lines.append(f"#### Méthode A — {key} (alpha={blk['alpha']}){warn}")
        comp = blk["comparaison"]
        if comp is None:
            lines.append("Recalage impossible : dénominateur nul.")
            lines.append("")
            continue
        lines.extend(
            [
                "| Métrique | Témoin | Variante brute | Écart brut | Variante recalée | Écart recalé |",
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        rows = [
            ("Score officiel (arbres)", "score_officiel_arbres"),
            ("Score officiel (%)", "score_officiel_pct"),
            ("Écart max inter-Peuples (/11)", "ecart_max_inter_peuples"),
            ("Écart 6J − 3J (arbres)", "ecart_6j_moins_3j_arbres"),
            ("Plancher 20 % pires (arbres)", "plancher_20pct_pires_arbres"),
            ("Arrêts BGA / tour", "arrets_bga_par_tour"),
            ("Manipulations / partie", "manipulations_par_partie"),
            ("Manipulations / tour", "manipulations_par_tour"),
        ]
        for label, field_key in rows:
            r = comp[field_key]
            lines.append(
                f"| {label} | {_fmt_abs(r['temoin'])} | {_fmt_abs(r['variante_brute'])} | "
                f"{_fmt(r['ecart_brut'])} | {_fmt_abs(r['variante_recalee'])} | {_fmt(r['ecart_recale'])} |"
            )
        if "progression_debutant_expert_arbres" in comp:
            r = comp["progression_debutant_expert_arbres"]
            lines.append(
                f"| Progression Déb→Exp (arbres) | {_fmt_abs(r['temoin'])} | {_fmt_abs(r['variante_brute'])} | "
                f"{_fmt(r['ecart_brut'])} | {_fmt_abs(r['variante_recalee'])} | {_fmt(r['ecart_recale'])} |"
            )
        lines.append("")

    lines.append("#### Méthode B — Différentiel centré par départ")
    for diff in ("NORMAL", "DIFFICILE"):
        mb = report["methode_b_differentiel_centre"][diff]
        peuples_txt = ", ".join(
            f"{p}:{_fmt(v)}" for p, v in mb["deformation_centree_peuples_sur_11"].items()
        )
        tailles_txt = ", ".join(
            f"{k}J:{_fmt(v)}" for k, v in mb["deformation_centree_tailles_arbres"].items()
        )
        lines.append(
            f"- **{diff}** : translation `{mb['translation_globale_arbres']:+.3f}` arbres "
            f"(`{mb['translation_globale_pct']:+.2f}` pt) | queue 20 % `{mb['deformation_centree_20pct_pires_arbres']:+.3f}` arbres | "
            f"Peuples `{peuples_txt}` | Tailles `{tailles_txt}`"
        )
    return "\n".join(lines)
