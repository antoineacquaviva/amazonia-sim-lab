"""Banc d'etude modulaire A/B apparie des 30 tuiles et des 15 frontieres (pret pour l'Etape 5)."""

from __future__ import annotations

import argparse
import json
import math
import pathlib
from collections.abc import Mapping, Sequence
from typing import Any

from bots import make_agent
from engine import (
    ALL_394_ORIENTED_ASSISES,
    MATRICE_PAIRES,
    SYNERGY_META,
    CoreConfig,
    CoreState,
    OrientedAssise,
    TileSpec,
    build_catalog,
    play_game,
)


# AUDIT [FACT-08 | DUPLICATION | MINEUR] : emplacements de frontières calculés trois fois (ici,
# CoreConfig.__post_init__ et scripts/build_studio_v9.py). Piste : une fonction publique dans engine/assises.py.
def frontier_slots_of_assise(peuples: tuple[str, ...]) -> tuple[str, ...]:
    n = len(peuples)
    out: list[str] = []
    for i in range(n):
        t0, t1 = MATRICE_PAIRES[f"{peuples[i]}_{peuples[(i + 1) % n]}"]
        out.extend((t0, t1))
    return tuple(out)


def assises_with_tile(tile_id: str) -> list[OrientedAssise]:
    return [
        a
        for a in ALL_394_ORIENTED_ASSISES
        if tile_id in frontier_slots_of_assise(a.peuples)
    ]


def assises_with_pair(peuple_a: str, peuple_b: str) -> list[OrientedAssise]:
    t0, t1 = MATRICE_PAIRES[f"{peuple_a}_{peuple_b}"]
    return [
        a
        for a in ALL_394_ORIENTED_ASSISES
        if t0 in frontier_slots_of_assise(a.peuples)
        and t1 in frontier_slots_of_assise(a.peuples)
    ]


def paired_cluster_ci95(
    diffs_by_pair: Mapping[int, Sequence[float]],
) -> dict[str, float]:
    cluster_means = [
        sum(vals) / float(len(vals)) for vals in diffs_by_pair.values() if vals
    ]
    k = len(cluster_means)
    if k == 0:
        return {
            "n_clusters": 0.0,
            "mean_delta": 0.0,
            "se": 0.0,
            "ci95_low": 0.0,
            "ci95_high": 0.0,
        }
    mean_d = sum(cluster_means) / float(k)
    var_d = sum((x - mean_d) ** 2 for x in cluster_means) / float(max(1, k - 1))
    se_d = math.sqrt(var_d / float(k))
    t_crit = (1.96 + 2.4 / float(max(1, k - 1))) if k > 1 else 0.0
    return {
        "n_clusters": float(k),
        "mean_delta": round(mean_d, 3),
        "se": round(se_d, 3),
        "ci95_low": round(mean_d - t_crit * se_d, 3),
        "ci95_high": round(mean_d + t_crit * se_d, 3),
    }


def _neutralize_tile(spec: TileSpec) -> TileSpec:
    return TileSpec(
        spec.tile_id,
        spec.famille,
        spec.gouverneur,
        spec.voisin,
        spec.repousse_motif,
        spec.triggers,
        "NEUTRE",
    )


def _eval_catalog_on_assises(
    assises: Sequence[OrientedAssise],
    catalog: Mapping[str, TileSpec],
    *,
    tile_id_focus: str | None,
    difficulty: str,
    bot_kind: str,
    reps: int,
    exp_seed: int,
) -> tuple[dict[tuple[int, int], float], dict[str, float]]:
    scores: dict[tuple[int, int], float] = {}
    built_tot = acts_tot = bga_pt_tot = ops_tot = 0.0
    n_games = 0
    for a in assises:
        for rep_l in range(reps):
            rep_id = a.pair_id * 100 + rep_l
            cfg = CoreConfig(
                n_players=a.n_players,
                peuples=a.peuples,
                exp_seed=exp_seed,
                rep_id=rep_id,
                difficulty=difficulty,
                etalon=True,
                custom_catalog=catalog,
            )
            st = CoreState(cfg)
            go = play_game(st, make_agent(bot_kind), check_invariants=(rep_l == 0))
            pct = 100.0 * go.ratio_arbres
            scores[(a.index, rep_l)] = pct
            n_games += 1
            bga_pt_tot += float(st.metrics.bga_pauses) / float(go.tour_fin)
            ops_tot += float(st.metrics.phys_ops)
            if tile_id_focus is not None:
                built_tot += float(st.metrics.tile_built_by_id.get(tile_id_focus, 0))
                acts_tot += float(st.metrics.tile_acts_by_id.get(tile_id_focus, 0))
    denom = float(max(1, n_games))
    mean_pct = sum(scores.values()) / denom
    meta = {
        "n_games": float(n_games),
        "mean_pct": round(mean_pct, 3),
        "built_per_game": round(built_tot / denom, 3),
        "acts_per_game": round(acts_tot / denom, 3),
        "bga_pt": round(bga_pt_tot / denom, 3),
        "ops": round(ops_tot / denom, 1),
    }
    return scores, meta


def run_solo_isolated_study(
    tile_ids: Sequence[str],
    active_catalog: Mapping[str, TileSpec],
    *,
    difficulty: str = "NORMAL",
    bot_kind: str = "B2_BONNE_MUET",
    reps: int = 2,
    exp_seed: int = 20261215,
    max_assises: int | None = None,
) -> dict[str, dict[str, Any]]:
    """Active chaque tuile seule sur le Coeur a blanc, uniquement sur les tables ou elle est en jeu."""
    base_neutre = {tid: _neutralize_tile(sp) for tid, sp in active_catalog.items()}
    out: dict[str, dict[str, Any]] = {}
    for tid in tile_ids:
        assert tid in SYNERGY_META, f"Tuile inconnue : {tid}"
        sub = assises_with_tile(tid)
        if max_assises is not None:
            sub = sub[:max_assises]
        solo_cat = dict(base_neutre)
        solo_cat[tid] = active_catalog[tid]
        sc_ref, meta_ref = _eval_catalog_on_assises(
            sub,
            base_neutre,
            tile_id_focus=tid,
            difficulty=difficulty,
            bot_kind=bot_kind,
            reps=reps,
            exp_seed=exp_seed,
        )
        sc_act, meta_act = _eval_catalog_on_assises(
            sub,
            solo_cat,
            tile_id_focus=tid,
            difficulty=difficulty,
            bot_kind=bot_kind,
            reps=reps,
            exp_seed=exp_seed,
        )
        diffs: dict[int, list[float]] = {}
        for a in sub:
            for rep_l in range(reps):
                d = sc_act[(a.index, rep_l)] - sc_ref[(a.index, rep_l)]
                diffs.setdefault(a.pair_id, []).append(d)
        stat = paired_cluster_ci95(diffs)
        out[tid] = {
            "tile_id": tid,
            "protocol": "SOLO_ISOLATED",
            "n_assises_in_play": len(sub),
            "n_games_per_arm": int(meta_act["n_games"]),
            "ref_blanc_pct": meta_ref["mean_pct"],
            "solo_active_pct": meta_act["mean_pct"],
            "delta_solo_pct": stat["mean_delta"],
            "se": stat["se"],
            "ci95_low": stat["ci95_low"],
            "ci95_high": stat["ci95_high"],
            "built_per_game": meta_act["built_per_game"],
            "acts_per_game": meta_act["acts_per_game"],
            "delta_bga_pt": round(meta_act["bga_pt"] - meta_ref["bga_pt"], 3),
        }
    return out


def run_leave_one_out_study(
    tile_ids: Sequence[str],
    active_catalog: Mapping[str, TileSpec],
    *,
    difficulty: str = "NORMAL",
    bot_kind: str = "B2_BONNE_MUET",
    reps: int = 2,
    exp_seed: int = 20261215,
    max_assises: int | None = None,
) -> dict[str, dict[str, Any]]:
    """Retire chaque tuile d'un lot complet pour mesurer sa valeur dans l'ecosysteme."""
    out: dict[str, dict[str, Any]] = {}
    for tid in tile_ids:
        assert tid in SYNERGY_META, f"Tuile inconnue : {tid}"
        sub = assises_with_tile(tid)
        if max_assises is not None:
            sub = sub[:max_assises]
        loo_cat = dict(active_catalog)
        loo_cat[tid] = _neutralize_tile(active_catalog[tid])
        sc_full, meta_full = _eval_catalog_on_assises(
            sub,
            active_catalog,
            tile_id_focus=tid,
            difficulty=difficulty,
            bot_kind=bot_kind,
            reps=reps,
            exp_seed=exp_seed,
        )
        sc_loo, meta_loo = _eval_catalog_on_assises(
            sub,
            loo_cat,
            tile_id_focus=tid,
            difficulty=difficulty,
            bot_kind=bot_kind,
            reps=reps,
            exp_seed=exp_seed,
        )
        diffs: dict[int, list[float]] = {}
        for a in sub:
            for rep_l in range(reps):
                d = sc_full[(a.index, rep_l)] - sc_loo[(a.index, rep_l)]
                diffs.setdefault(a.pair_id, []).append(d)
        stat = paired_cluster_ci95(diffs)
        out[tid] = {
            "tile_id": tid,
            "protocol": "LEAVE_ONE_OUT",
            "n_assises_in_play": len(sub),
            "n_games_per_arm": int(meta_full["n_games"]),
            "without_tile_pct": meta_loo["mean_pct"],
            "full_eco_pct": meta_full["mean_pct"],
            "delta_eco_pct": stat["mean_delta"],
            "se": stat["se"],
            "ci95_low": stat["ci95_low"],
            "ci95_high": stat["ci95_high"],
            "built_per_game": meta_full["built_per_game"],
            "acts_per_game": meta_full["acts_per_game"],
            "delta_bga_pt": round(meta_full["bga_pt"] - meta_loo["bga_pt"], 3),
        }
    return out


def run_frontier_2x2_study(
    peuple_a: str,
    peuple_b: str,
    active_catalog: Mapping[str, TileSpec],
    *,
    difficulty: str = "NORMAL",
    bot_kind: str = "B2_BONNE_MUET",
    reps: int = 2,
    exp_seed: int = 20261215,
    max_assises: int | None = None,
) -> dict[str, Any]:
    """Plan factoriel 2x2 sur les 2 tuiles partageant la frontiere {peuple_a, peuple_b}."""
    t0, t1 = MATRICE_PAIRES[f"{peuple_a}_{peuple_b}"]
    sub = assises_with_pair(peuple_a, peuple_b)
    if max_assises is not None:
        sub = sub[:max_assises]
    c_00 = {tid: _neutralize_tile(sp) for tid, sp in active_catalog.items()}
    c_10 = dict(c_00)
    c_10[t0] = active_catalog[t0]
    c_01 = dict(c_00)
    c_01[t1] = active_catalog[t1]
    c_11 = dict(c_00)
    c_11[t0] = active_catalog[t0]
    c_11[t1] = active_catalog[t1]

    s00, m00 = _eval_catalog_on_assises(
        sub,
        c_00,
        tile_id_focus=None,
        difficulty=difficulty,
        bot_kind=bot_kind,
        reps=reps,
        exp_seed=exp_seed,
    )
    s10, m10 = _eval_catalog_on_assises(
        sub,
        c_10,
        tile_id_focus=t0,
        difficulty=difficulty,
        bot_kind=bot_kind,
        reps=reps,
        exp_seed=exp_seed,
    )
    s01, m01 = _eval_catalog_on_assises(
        sub,
        c_01,
        tile_id_focus=t1,
        difficulty=difficulty,
        bot_kind=bot_kind,
        reps=reps,
        exp_seed=exp_seed,
    )
    s11, m11 = _eval_catalog_on_assises(
        sub,
        c_11,
        tile_id_focus=None,
        difficulty=difficulty,
        bot_kind=bot_kind,
        reps=reps,
        exp_seed=exp_seed,
    )

    inter_diffs: dict[int, list[float]] = {}
    for a in sub:
        for rep_l in range(reps):
            k = (a.index, rep_l)
            inter = (s11[k] - s00[k]) - (s10[k] - s00[k]) - (s01[k] - s00[k])
            inter_diffs.setdefault(a.pair_id, []).append(inter)
    inter_stat = paired_cluster_ci95(inter_diffs)
    return {
        "pair": f"{peuple_a}_{peuple_b}",
        "tiles": (t0, t1),
        "n_assises_in_play": len(sub),
        "pct_00_neutre": m00["mean_pct"],
        "pct_10_first": m10["mean_pct"],
        "pct_01_second": m01["mean_pct"],
        "pct_11_both": m11["mean_pct"],
        "delta_first": round(m10["mean_pct"] - m00["mean_pct"], 3),
        "delta_second": round(m01["mean_pct"] - m00["mean_pct"], 3),
        "delta_both": round(m11["mean_pct"] - m00["mean_pct"], 3),
        "interaction_2x2": inter_stat["mean_delta"],
        "interaction_se": inter_stat["se"],
        "interaction_ci95": (inter_stat["ci95_low"], inter_stat["ci95_high"]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Banc modulaire A/B des 30 tuiles et 15 frontieres (Etape 5)."
    )
    parser.add_argument(
        "--protocol",
        choices=("SOLO_ISOLATED", "LEAVE_ONE_OUT", "FRONTIER_2X2"),
        default="SOLO_ISOLATED",
    )
    parser.add_argument("--tiles", type=str, default="G1,R1,M1")
    parser.add_argument("--pair", type=str, default="M_R")
    parser.add_argument("--difficulty", type=str, default="NORMAL")
    parser.add_argument("--reps", type=int, default=2)
    args = parser.parse_args()

    # AUDIT [DEAD-12 | CODE-MORT | MINEUR] : la ligne de commande ne charge que l'étalon : elle ne peut tester
    # aucun des 71 profils. Le scanner a repris les protocoles SOLO et 2x2 ; seul LEAVE_ONE_OUT reste utile.
    # Piste : accepter un catalogue candidat, ou fondre ce module dans le scanner.
    cat = build_catalog("ETALON", dual_gardiens=True)
    if args.protocol == "FRONTIER_2X2":
        pa, pb = args.pair.split("_", 1)
        res: Any = run_frontier_2x2_study(
            pa, pb, cat, difficulty=args.difficulty, reps=args.reps
        )
    elif args.protocol == "LEAVE_ONE_OUT":
        t_list = [x.strip() for x in args.tiles.split(",") if x.strip()]
        res = run_leave_one_out_study(
            t_list, cat, difficulty=args.difficulty, reps=args.reps
        )
    else:
        t_list = [x.strip() for x in args.tiles.split(",") if x.strip()]
        res = run_solo_isolated_study(
            t_list, cat, difficulty=args.difficulty, reps=args.reps
        )

    out_dir = pathlib.Path.cwd() / "data" / "digests_executifs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_p = out_dir / "digest_modular_tiles.json"
    txt = json.dumps(res, ensure_ascii=False, indent=2) + "\n"
    out_p.write_text(txt, encoding="utf-8", newline="\n")
    print(txt)


if __name__ == "__main__":
    main()
