"""Instrument Marche 1 : étalonnage des seuils 3J/4J/5J/6J des 9 Présages (`v1_0_candidat`).

Mesure en trois volets :
- Volet A (débit naturel sur 7 tours) : à seuil neutralisé (99), relève tour par tour
  (T1..T7) les avances cumulées (+1 / +2) et le tour d'Enracinement de la Tuile jumelle
  pour chacun des 9 Présages et chaque taille de table (3J, 4J, 5J, 6J).
- Volet B (calibrage) : synthétise une grille candidate monotone [S_3J, S_4J, S_5J, S_6J]
  respectant LR-O1 (T1..T4 ~ 0 % d'arrêts, y compris en Normal) et TOU-3 (> 50 % au T7,
  15 % à 35 % d'arrêts Présage en T5-T6 équilibrés entre 3J..6J).
- Volet C (vérification active) : rejoue en arrêt réel actif les 394 départs naturels
  et les 1 158 départs forcés (avec repondération 1/k) avec la grille candidate injectée
  en mémoire via `central_track_overrides`, sans modifier `contracts/fin_alternative_v1.json`.

100 % bibliothèque standard Python, compatible CPython 3.12+ et PyPy 3.11.
N'importe jamais `campaigns.registre`.
"""

from __future__ import annotations

import json
import math
import platform
import subprocess
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from bots import ObjectiveMode, make_agent
from campaigns.sonde_candidat import (
    derive_start_seeds,
    enumerate_394_natural_starts,
    enumerate_1158_forced_starts,
    make_pairing_key,
)
from campaigns.stats import compute_engine_bots_sha256
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES
from engine.core import play_game
from engine.fin_alternative import FIN_ALTERNATIVE_CARDS
from engine.rng import GameScenario
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameState,
)

SCHEMA_ETALONNAGE: str = "etalonnage-presages-v1"
DEBIT_OVERRIDE_MAX: int = 99
SIZES: tuple[int, ...] = (3, 4, 5, 6)
TOURS: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7)

PRESAGE_IDS: tuple[str, ...] = (
    "#01",
    "#03",
    "#05",
    "#13",
    "#14",
    "#15",
    "#19",
    "#20",
    "#29",
)

# Cibles de l'auteur (LR-O1 et TOU-3)
LR_O1_MAX_T1_T4: float = 0.015
TOU3_TARGET_EARLY_MIN: float = 0.15
TOU3_TARGET_EARLY_MAX: float = 0.35
TOU3_TARGET_EARLY_MID: float = 0.25


def _grille_actuelle() -> dict[str, list[int]]:
    return {
        cid: [int(x) for x in FIN_ALTERNATIVE_CARDS[cid].piste_initiale]
        for cid in PRESAGE_IDS
        if cid in FIN_ALTERNATIVE_CARDS
    }


def _overrides_tuple(grille: dict[str, list[int]]) -> tuple[tuple[str, tuple[int, int, int, int]], ...]:
    out: list[tuple[str, tuple[int, int, int, int]]] = []
    for cid in sorted(grille.keys(), key=lambda t: int(t[1:])):
        vals = grille[cid]
        out.append((cid, (int(vals[0]), int(vals[1]), int(vals[2]), int(vals[3]))))
    return tuple(out)


def _overrides_debit() -> tuple[tuple[str, tuple[int, int, int, int]], ...]:
    return tuple(
        (cid, (DEBIT_OVERRIDE_MAX, DEBIT_OVERRIDE_MAX, DEBIT_OVERRIDE_MAX, DEBIT_OVERRIDE_MAX))
        for cid in PRESAGE_IDS
    )


def _parse_delta(detail: str) -> int:
    for part in detail.replace(";", ",").split(","):
        if part.startswith("delta="):
            try:
                return int(part.split("=", 1)[1])
            except ValueError:
                return 0
    return 0


def _worker_debit_task(task: tuple[Any, ...]) -> dict[str, Any]:
    (
        circle_id,
        peuples,
        difficulty,
        centrale_id,
        weight,
        bot_profile,
        sc_seed,
        bot_seed,
    ) = task
    override = _overrides_debit()
    cfg = GameConfig(
        peuples=peuples,
        difficulty=difficulty,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=centrale_id,
        central_track_overrides=override,
        continue_after_triomphe=False,
        track_metrics=True,
    )
    st = GameState(cfg, record_journal=True)
    ag = make_agent(bot_profile, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
    sc = GameScenario.generate(sc_seed)
    play_game(st, sc, ag)
    plus1 = [0] * 7
    plus2 = [0] * 7
    tot = [0] * 7
    fj = st.fact_journal
    if fj is not None:
        for op in fj.operations:
            if op["porteur"] == "P3_PRESAGE" and op["action"] in (
                "AVANCE_PISTE_EVEIL",
                "AVANCE_PISTE_SOMMEIL",
            ):
                t_idx = int(op["tour"]) - 1
                if 0 <= t_idx < 7:
                    d = _parse_delta(str(op.get("detail", "")))
                    if d == 1:
                        plus1[t_idx] += 1
                    elif d >= 2:
                        plus2[t_idx] += 1
                    tot[t_idx] += d
    cum_tot: list[int] = []
    cum_p1: list[int] = []
    cum_p2: list[int] = []
    s_t = 0
    s_1 = 0
    s_2 = 0
    for i in range(7):
        s_t += tot[i]
        s_1 += plus1[i]
        s_2 += plus2[i]
        cum_tot.append(s_t)
        cum_p1.append(s_1)
        cum_p2.append(s_2)
    j_turn = st.metrics.tile_rooted_turn.get(centrale_id)
    if j_turn is None and st.tiles[centrale_id].status == STATUS_EN_REPOUSSE:
        j_turn = st.tour
    dnr = int(getattr(ag, "decisions_non_retrouvees", 0))
    return {
        "circle_id": int(circle_id),
        "n_players": len(peuples),
        "difficulty": str(difficulty),
        "centrale_id": str(centrale_id),
        "weight": float(weight),
        "bot_profile": str(bot_profile),
        "cum_tot": cum_tot,
        "cum_p1": cum_p1,
        "cum_p2": cum_p2,
        "jumelle_rooted_turn": int(j_turn) if j_turn is not None else 0,
        "decisions_non_retrouvees": dnr,
    }


def _worker_verif_task(task: tuple[Any, ...]) -> dict[str, Any]:
    (
        plan_name,
        circle_id,
        peuples,
        difficulty,
        centrale_override,
        weight,
        bot_profile,
        sc_seed,
        bot_seed,
        grille,
    ) = task
    cfg = GameConfig(
        peuples=peuples,
        difficulty=difficulty,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=centrale_override,
        central_track_overrides=_overrides_tuple(grille),
        continue_after_triomphe=False,
        track_metrics=True,
    )
    st = GameState(cfg)
    ag = make_agent(bot_profile, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE)
    sc = GameScenario.generate(sc_seed)
    res = play_game(st, sc, ag)
    actual_cid = (
        st.central_track.card_id if st.central_track is not None else None
    )
    dnr = int(getattr(ag, "decisions_non_retrouvees", 0))
    return {
        "plan": str(plan_name),
        "circle_id": int(circle_id),
        "n_players": len(peuples),
        "difficulty": str(difficulty),
        "centrale_id": actual_cid,
        "weight": float(weight),
        "bot_profile": str(bot_profile),
        "outcome": str(res.outcome),
        "tour_fin": int(res.tour_fin),
        "score_final": int(res.score_final),
        "ratio_score": float(res.ratio_score),
        "decisions_non_retrouvees": dnr,
    }


def _select_circle_subset(limite_cercles: int | None) -> set[int] | None:
    if limite_cercles is None or limite_cercles <= 0:
        return None
    by_size: dict[int, list[int]] = {s: [] for s in SIZES}
    for c in ALL_197_CIRCLES:
        by_size[c.n_players].append(c.circle_id)
    chosen: set[int] = set()
    per_size = max(1, (limite_cercles + 3) // 4)
    for s in SIZES:
        chosen.update(by_size[s][:per_size])
    return chosen


def _aggregate_debit(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Agrège les débits naturels tour par tour par Présage × taille."""
    out: dict[str, dict[str, Any]] = {}
    for cid in PRESAGE_IDS:
        out[cid] = {}
        for sz in SIZES:
            sub = [r for r in rows if r["centrale_id"] == cid and r["n_players"] == sz]
            if not sub:
                continue
            n = len(sub)
            mean_cum = [
                round(sum(r["cum_tot"][i] for r in sub) / n, 3) for i in range(7)
            ]
            mean_p1 = [
                round(sum(r["cum_p1"][i] for r in sub) / n, 3) for i in range(7)
            ]
            mean_p2 = [
                round(sum(r["cum_p2"][i] for r in sub) / n, 3) for i in range(7)
            ]
            p90_t4 = _quantile([float(r["cum_tot"][3]) for r in sub], 0.90)
            p50_t6 = _quantile([float(r["cum_tot"][5]) for r in sub], 0.50)
            rooted_dist = {
                str(t): sum(1 for r in sub if r["jumelle_rooted_turn"] == t)
                for t in range(1, 8)
            }
            rooted_dist["non"] = sum(1 for r in sub if r["jumelle_rooted_turn"] == 0)
            by_diff: dict[str, dict[str, Any]] = {}
            for diff in DIFFICULTIES:
                sd = [r for r in sub if r["difficulty"] == diff]
                if sd:
                    nd = len(sd)
                    by_diff[diff] = {
                        "n": nd,
                        "mean_cum": [
                            round(sum(r["cum_tot"][i] for r in sd) / nd, 3)
                            for i in range(7)
                        ],
                    }
            out[cid][str(sz)] = {
                "n": n,
                "mean_cum": mean_cum,
                "mean_p1": mean_p1,
                "mean_p2": mean_p2,
                "p90_t4": round(p90_t4, 2),
                "p50_t6": round(p50_t6, 2),
                "jumelle_rooted_dist": rooted_dist,
                "by_difficulty": by_diff,
            }
    return out


def _quantile(vals: Sequence[float], q: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    pos = max(0.0, min(1.0, q)) * (len(s) - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return float(s[lo])
    frac = pos - lo
    return float(s[lo]) * (1.0 - frac) + float(s[hi]) * frac


def _predict_stops(sub: list[dict[str, Any]], threshold: int) -> dict[str, float]:
    if not sub:
        return {"t1_t4": 0.0, "t5_t6": 0.0, "t7": 1.0, "t1_t4_normal": 0.0}
    n = len(sub)
    t1_t4 = 0
    t5_t6 = 0
    norm_n = 0
    norm_t1_t4 = 0
    for r in sub:
        jt = int(r["jumelle_rooted_turn"])
        stop_t = 0
        if jt > 0:
            for t in range(jt, 7):
                if r["cum_tot"][t - 1] >= threshold:
                    stop_t = t
                    break
        if 1 <= stop_t <= 4:
            t1_t4 += 1
        elif 5 <= stop_t <= 6:
            t5_t6 += 1
        if r["difficulty"] == "NORMAL":
            norm_n += 1
            if 1 <= stop_t <= 4:
                norm_t1_t4 += 1
    p_early = t1_t4 / n
    p_56 = t5_t6 / n
    return {
        "t1_t4": p_early,
        "t5_t6": p_56,
        "t7": 1.0 - p_early - p_56,
        "t1_t4_normal": (norm_t1_t4 / norm_n) if norm_n > 0 else 0.0,
    }


def calibrer_grille_depuis_debit(
    debit_rows: list[dict[str, Any]],
    fallback_grille: dict[str, list[int]],
) -> tuple[dict[str, list[int]], dict[str, dict[str, dict[str, float]]]]:
    """Calibre un seuil entier monotone [3J, 4J, 5J, 6J] par Présage depuis les débits naturels."""
    grille: dict[str, list[int]] = {}
    pred: dict[str, dict[str, dict[str, float]]] = {}
    for cid in PRESAGE_IDS:
        fb = fallback_grille.get(cid, [7, 8, 9, 10])
        vals: list[int] = []
        pred[cid] = {}
        prev_s = 1
        for i, sz in enumerate(SIZES):
            sub = [
                r
                for r in debit_rows
                if r["centrale_id"] == cid and r["n_players"] == sz
            ]
            if not sub:
                s_best = max(prev_s, int(fb[i]))
                vals.append(s_best)
                pred[cid][str(sz)] = {"t1_t4": 0.0, "t5_t6": 0.0, "t7": 1.0, "t1_t4_normal": 0.0}
                prev_s = s_best
                continue
            max_obs = max(r["cum_tot"][5] for r in sub)
            hi = max(prev_s + 1, int(max_obs) + 2, 16)
            best_s = prev_s
            best_key = (999.0, 999.0, 999.0)
            best_p: dict[str, float] = {}
            for s_cand in range(prev_s, hi + 1):
                pr = _predict_stops(sub, s_cand)
                # Pénalité forte si violation LR-O1 (T1..T4 global ou Normal)
                pen_lr = max(0.0, pr["t1_t4"] - LR_O1_MAX_T1_T4) * 50.0 + max(
                    0.0, pr["t1_t4_normal"] - LR_O1_MAX_T1_T4
                ) * 60.0
                # Pénalité si hors bande TOU-3 (15 % à 35 % en T5..T6)
                if pr["t5_t6"] < TOU3_TARGET_EARLY_MIN:
                    pen_band = (TOU3_TARGET_EARLY_MIN - pr["t5_t6"]) * 12.0
                elif pr["t5_t6"] > TOU3_TARGET_EARLY_MAX:
                    pen_band = (pr["t5_t6"] - TOU3_TARGET_EARLY_MAX) * 12.0
                else:
                    pen_band = 0.0
                dist_mid = abs(pr["t5_t6"] - TOU3_TARGET_EARLY_MID)
                key = (pen_lr + pen_band, dist_mid, float(s_cand) * 0.001)
                if key < best_key:
                    best_key = key
                    best_s = s_cand
                    best_p = pr
            vals.append(best_s)
            pred[cid][str(sz)] = {k: round(v, 4) for k, v in best_p.items()}
            prev_s = best_s
        grille[cid] = vals
    return grille, pred


def _summarize_verif(rows: list[dict[str, Any]], *, weighted: bool) -> dict[str, Any]:
    if not rows:
        return {"n": 0, "tour_fin": {}, "presage_pct": 0.0, "t1_t4_pct": 0.0, "t5_t6_pct": 0.0, "t7_pct": 0.0}
    w_tot = sum(r["weight"] if weighted else 1.0 for r in rows)
    t_hist: dict[int, float] = {t: 0.0 for t in TOURS}
    w_presage = 0.0
    w_t1_4 = 0.0
    w_t5_6 = 0.0
    w_t7 = 0.0
    w_score = 0.0
    dnr_tot = 0
    for r in rows:
        w = r["weight"] if weighted else 1.0
        tf = int(r["tour_fin"])
        t_hist[tf] = t_hist.get(tf, 0.0) + w
        is_presage = r["outcome"] != "DECOMPTE_FINAL"
        if is_presage:
            w_presage += w
        if 1 <= tf <= 4 and is_presage:
            w_t1_4 += w
        elif 5 <= tf <= 6 and is_presage:
            w_t5_6 += w
        else:
            w_t7 += w
        w_score += w * float(r["ratio_score"]) * 100.0
        dnr_tot += int(r["decisions_non_retrouvees"])
    inv = 100.0 / w_tot if w_tot > 0 else 0.0
    return {
        "n": len(rows),
        "poids_total": round(w_tot, 2),
        "tour_fin_pct": {str(t): round(t_hist[t] * inv, 2) for t in TOURS},
        "presage_pct": round(w_presage * inv, 2),
        "t1_t4_pct": round(w_t1_4 * inv, 2),
        "t5_t6_pct": round(w_t5_6 * inv, 2),
        "t7_pct": round(w_t7 * inv, 2),
        "score_pct_moy": round(w_score / w_tot, 2) if w_tot > 0 else 0.0,
        "decisions_non_retrouvees": dnr_tot,
    }


def _aggregate_verif(rows: list[dict[str, Any]], profils: Sequence[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for prof in profils:
        rp = [r for r in rows if r["bot_profile"] == prof]
        nat = [r for r in rp if r["plan"] == "naturel_394"]
        frc = [r for r in rp if r["plan"] == "force_1158"]
        by_size: dict[str, Any] = {}
        for sz in SIZES:
            by_size[str(sz)] = {
                "naturel_394": _summarize_verif(
                    [r for r in nat if r["n_players"] == sz], weighted=False
                ),
                "force_1158": _summarize_verif(
                    [r for r in frc if r["n_players"] == sz], weighted=True
                ),
            }
        by_diff: dict[str, Any] = {}
        for diff in DIFFICULTIES:
            by_diff[diff] = {
                "naturel_394": _summarize_verif(
                    [r for r in nat if r["difficulty"] == diff], weighted=False
                ),
                "force_1158": _summarize_verif(
                    [r for r in frc if r["difficulty"] == diff], weighted=True
                ),
            }
        by_presage: dict[str, Any] = {}
        for cid in PRESAGE_IDS:
            sub_c = [r for r in frc if r["centrale_id"] == cid]
            by_presage[cid] = {
                "global": _summarize_verif(sub_c, weighted=False),
                "par_taille": {
                    str(sz): _summarize_verif(
                        [r for r in sub_c if r["n_players"] == sz], weighted=False
                    )
                    for sz in SIZES
                },
            }
        out[prof] = {
            "naturel_394": _summarize_verif(nat, weighted=False),
            "force_1158": _summarize_verif(frc, weighted=True),
            "par_taille": by_size,
            "par_difficulte": by_diff,
            "par_presage": by_presage,
        }
    return out


def _run_pool(fn: Any, tasks: list[tuple[Any, ...]], workers: int) -> list[dict[str, Any]]:
    if not tasks:
        return []
    if workers <= 1 or len(tasks) <= 2:
        return [fn(t) for t in tasks]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, tasks, chunksize=max(1, len(tasks) // (workers * 4))))


def _load_grille(spec: str | None) -> dict[str, list[int]] | None:
    if not spec:
        return None
    p = Path(spec)
    raw = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else json.loads(spec)
    out: dict[str, list[int]] = {}
    for cid in PRESAGE_IDS:
        if cid not in raw:
            raise ValueError(f"Grille incomplète : manque {cid}")
        vals = [int(x) for x in raw[cid]]
        if len(vals) != 4 or any(x < 1 for x in vals):
            raise ValueError(f"Seuil invalide pour {cid} : {vals!r}")
        out[cid] = vals
    return out


def executer_etalonnage_presages(
    *,
    profils: Sequence[str] = ("B6_ROLLOUT", "B4_EXPERT", "B3_ATTENTIF"),
    profil_debit: str | None = None,
    graines_debit: int = 1,
    graines_verif: int = 1,
    grille_fixe: str | None = None,
    skip_debit: bool = False,
    mode_debit_seulement: bool = False,
    limite_cercles: int | None = None,
    workers: int = 2,
    graine: int = 20261229,
    question: str = "",
) -> dict[str, Any]:
    """Lance l'étalonnage complet Marche 1 des 9 Présages et retourne le résultat JSON."""
    t0 = time.monotonic()
    profils_t = tuple(p.strip() for p in profils if p.strip())
    if not profils_t:
        raise ValueError("Aucun profil fourni.")
    juge_debit = profil_debit.strip() if profil_debit else profils_t[0]
    grille_ref = _grille_actuelle()
    grille_user = _load_grille(grille_fixe)
    circle_filter = _select_circle_subset(limite_cercles)

    forced_all = enumerate_1158_forced_starts()
    natural_all = enumerate_394_natural_starts()
    if circle_filter is not None:
        forced_all = tuple(f for f in forced_all if f.circle_id in circle_filter)
        natural_all = tuple(n for n in natural_all if n.circle_id in circle_filter)

    # Volet A : Débits naturels sur 7 tours
    debit_rows: list[dict[str, Any]] = []
    if not skip_debit:
        debit_tasks: list[tuple[Any, ...]] = []
        for sidx in range(graines_debit):
            for f in forced_all:
                if f.centrale_id is None:
                    continue
                pk = make_pairing_key(f.circle_id, f.difficulty, f.centrale_id, sidx)
                sc_s, bt_s = derive_start_seeds(graine + 101, pk)
                debit_tasks.append(
                    (
                        f.circle_id,
                        f.peuples,
                        f.difficulty,
                        f.centrale_id,
                        f.weight,
                        juge_debit,
                        sc_s,
                        bt_s,
                    )
                )
        debit_rows = _run_pool(_worker_debit_task, debit_tasks, workers)

    debit_agg = _aggregate_debit(debit_rows) if debit_rows else {}

    # Volet B : Synthèse de la grille candidate
    if grille_user is not None:
        grille_prop = grille_user
        pred_agg = {}
        source_grille = "fournie"
    elif debit_rows:
        grille_prop, pred_agg = calibrer_grille_depuis_debit(debit_rows, grille_ref)
        source_grille = "calibree_debit"
    else:
        grille_prop = grille_ref
        pred_agg = {}
        source_grille = "actuelle"

    # Volet C : Vérification active (394 naturels + 1 158 forcés)
    verif_rows: list[dict[str, Any]] = []
    if not mode_debit_seulement:
        verif_tasks: list[tuple[Any, ...]] = []
        for prof in profils_t:
            for sidx in range(graines_verif):
                for nat in natural_all:
                    pk = make_pairing_key(nat.circle_id, nat.difficulty, nat.central_card_override, sidx)
                    sc_s, bt_s = derive_start_seeds(graine + 202, pk)
                    verif_tasks.append(
                        (
                            "naturel_394",
                            nat.circle_id,
                            nat.peuples,
                            nat.difficulty,
                            nat.central_card_override,
                            1.0,
                            prof,
                            sc_s,
                            bt_s,
                            grille_prop,
                        )
                    )
                for f in forced_all:
                    pk = make_pairing_key(f.circle_id, f.difficulty, f.centrale_id, sidx)
                    sc_s, bt_s = derive_start_seeds(graine + 303, pk)
                    verif_tasks.append(
                        (
                            "force_1158",
                            f.circle_id,
                            f.peuples,
                            f.difficulty,
                            f.centrale_id,
                            f.weight,
                            prof,
                            sc_s,
                            bt_s,
                            grille_prop,
                        )
                    )
        verif_rows = _run_pool(_worker_verif_task, verif_tasks, workers)

    verif_agg = _aggregate_verif(verif_rows, profils_t) if verif_rows else {}
    dnr_debit = sum(r["decisions_non_retrouvees"] for r in debit_rows)
    dnr_verif = sum(r["decisions_non_retrouvees"] for r in verif_rows)
    duree_s = round(time.monotonic() - t0, 2)

    try:
        commit_sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            cwd=Path(__file__).resolve().parent.parent,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        commit_sha = "inconnu"

    return {
        "schema": SCHEMA_ETALONNAGE,
        "instrument": "etalonnage-presages",
        "question": question,
        "duree_s": duree_s,
        "parametres": {
            "profils": list(profils_t),
            "profil_debit": juge_debit,
            "graines_debit": graines_debit,
            "graines_verif": graines_verif,
            "limite_cercles": limite_cercles,
            "graine": graine,
            "skip_debit": skip_debit,
            "mode_debit_seulement": mode_debit_seulement,
            "source_grille": source_grille,
        },
        "grille_actuelle": grille_ref,
        "grille_proposee": grille_prop,
        "predictions_analytiques": pred_agg,
        "debit_naturel_t1_t7": debit_agg,
        "verification_active": verif_agg,
        "decisions_non_retrouvees_total": dnr_debit + dnr_verif,
        "tracabilite": {
            "commit": commit_sha,
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": workers,
            "graine": graine,
            "parties": len(debit_rows) + len(verif_rows),
            "secondes": duree_s,
        },
    }


def formater_constat_etalonnage(res: dict[str, Any]) -> str:
    """Constat texte compact pour `scripts/tir.py lire` et le registre."""
    p = res["parametres"]
    lines: list[str] = [
        f"Étalonnage Marche 1 — 9 Présages (durée={res['duree_s']}s, source_grille={p['source_grille']}, dnr={res['decisions_non_retrouvees_total']})",
        "Grille actuelle vs proposée (3J / 4J / 5J / 6J) :",
    ]
    g_act = res["grille_actuelle"]
    g_prop = res["grille_proposee"]
    for cid in PRESAGE_IDS:
        a = g_act.get(cid, [])
        b = g_prop.get(cid, [])
        lines.append(f"  {cid} : actuel={a} -> proposé={b}")
    debit = res.get("debit_naturel_t1_t7") or {}
    if debit:
        lines.append(f"Débit moyen cumulé T4 / T6 ({p['profil_debit']}) :")
        for cid in PRESAGE_IDS:
            row = debit.get(cid, {})
            parts = []
            for sz in SIZES:
                d = row.get(str(sz))
                if d:
                    parts.append(f"{sz}J:{d['mean_cum'][3]:.1f}/{d['mean_cum'][5]:.1f}")
            if parts:
                lines.append(f"  {cid} : " + "  ".join(parts))
    verif = res.get("verification_active") or {}
    if verif:
        lines.append("Vérification active (T1-T4 / T5-T6 / T7 / Présage %) :")
        for prof, vp in verif.items():
            for plan in ("naturel_394", "force_1158"):
                s = vp[plan]
                lines.append(
                    f"  {prof} [{plan}, n={s['n']}] : T1-T4={s['t1_t4_pct']:.2f}% "
                    f"| T5-T6={s['t5_t6_pct']:.2f}% | T7={s['t7_pct']:.2f}% "
                    f"| Présage={s['presage_pct']:.2f}% | score={s['score_pct_moy']:.1f}% | dnr={s['decisions_non_retrouvees']}"
                )
    return "\n".join(lines)
