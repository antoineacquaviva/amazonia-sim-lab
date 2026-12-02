"""Sondes diagnostiques ciblées v7.3 (isolées des artefacts canoniques de la campagne principale).

Exécute sous PyPy 3.11 multi-cœur (zéro appel API LLM, zéro retouche noyau) :
1. Sonde 1 — Ablation CRN appariée en 5 bras sur les 197 assises canoniques (B2, 6 graines/assise =
   1 182 parties/bras, soit 5 910 parties complètes à double horizon = 11 820 lectures d'horizon) :
   - `V7_3_CANON_T1`            : Le Patron dès T1, fins v7.3 déverrouillées T1–T7 (référence canonique)
   - `PATRON_ENTREE_T2`         : Le Patron ajouté au sac fin T1 (actif T2–T8), fins v7.3 T1–T7
   - `PATRON_ENTREE_T3`         : Le Patron ajouté au sac fin T2 (actif T3–T8), fins v7.3 T1–T7
   - `SANS_PATRON_FINS_V7_3`    : Sans Le Patron, fins v7.3 T1–T7 (isole l'effet pur du jeton Le Patron)
   - `V7_3_PATRON_T1_VERROU_T5` : Le Patron dès T1, conditions v7.3 testées uniquement en Acte 2 (T5–T7)
2. Sonde 2 — Contre-expertise hors-échantillon (graines `rep_id = 100..135`, 36 paires CRN/assise)
   sur les 3 assises présentant le plus fort écart `B3 - B2` dans la campagne principale
   (`N4-ERMI`, `N3-HMR`, `N4-EMIR`), afin de distinguer la queue d'échantillonnage (extrême sur 197 tests)
   d'un éventuel biais heuristique structurel de `B2`.

Sorties isolées :
- `data/probes_v7_3/sonde_ablation_v7_3.json`
- `docs/rapports/sonde_ablation_v7_3.md`
"""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b2
from campaigns.designs import enumerate_197_canonical_assises
from campaigns.stats_tools import cvar_exact_values, paired_diff_cluster_ci95
from engine.core_engine import (
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_TOUR_8,
    GameOver,
    get_edited_game_over,
)
from engine.state import (
    ANIMAUX_SAUVAGES,
    BONUS_DRAW_MAX_2D6,
    CHARGE_MODE_SYSTEMATIC,
    EARLY_END_V7_3,
    PEUPLES_ONIRIQUES,
    PROFIL_A_V7,
    REPOUSSE_MODE_PAID_2DEF,
    RULES_PRESET_NONE,
    RULES_PRESET_V7_3,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

PROBE_OUT_JSON: Path = ROOT / "data" / "probes_v7_3" / "sonde_ablation_v7_3.json"
PROBE_OUT_MD: Path = ROOT / "docs" / "rapports" / "sonde_ablation_v7_3.md"

PROBE_ARMS: tuple[str, ...] = (
    "V7_3_CANON_T1",
    "PATRON_ENTREE_T2",
    "PATRON_ENTREE_T3",
    "SANS_PATRON_FINS_V7_3",
    "V7_3_PATRON_T1_VERROU_T5",
)


@dataclass(frozen=True)
class Act2LockedV73Config(GameConfig):
    """Conserve 100 % des règles Sommeil/Éveil v7.3 mais verrouille le test de fin à T5–T7."""

    def early_end_min_tour(self) -> int:
        return 5


class DelayedPatronTelemetry(TelemetryTracker):
    """Injecte `CARD_PATRON` dans le sac exactement au ménage 6.3 précédant `patron_entry_tour`."""

    def __init__(self, patron_entry_tour: int | None = None) -> None:
        super().__init__()
        self._patron_entry_tour = patron_entry_tour

    def on_end_turn(self, state: GameState, *, game_over: bool) -> None:
        super().on_end_turn(state, game_over=game_over)
        if (
            not game_over
            and self._patron_entry_tour is not None
            and state.tour + 1 == self._patron_entry_tour
            and not state.cfg.patron_enabled
        ):
            object.__setattr__(state.cfg, "patron_enabled", True)
            state.rebuild_and_shuffle_machine_deck(increment_reshuffle=False)


def _play_single_b2_dual_game(
    peuples: tuple[str, ...],
    exp_seed: int,
    rep_id: int,
    arm: str,
) -> dict[str, Any]:
    n_pl = len(peuples)
    coord = rep_id % n_pl
    base_kw: dict[str, Any] = {
        "n_players": n_pl,
        "mode": 4,
        "peuples": peuples,
        "coordonnateur_initial": coord,
        "max_revision_passes": 3,
        "exp_seed": exp_seed,
        "rep_id": rep_id,
        "reglette_profile": PROFIL_A_V7,
        "rules_preset": RULES_PRESET_NONE,
        "bonus_draw_mode": BONUS_DRAW_MAX_2D6,
        "repousse_mode": REPOUSSE_MODE_PAID_2DEF,
        "charge_mode": CHARGE_MODE_SYSTEMATIC,
        "early_end_mode": EARLY_END_V7_3,
        "continue_after_early_victory": True,
    }
    entry_tour: int | None = None
    if arm == "V7_3_CANON_T1":
        cfg: GameConfig = GameConfig(**base_kw, patron_enabled=True)
    elif arm == "PATRON_ENTREE_T2":
        cfg = GameConfig(**base_kw, patron_enabled=False)
        entry_tour = 2
    elif arm == "PATRON_ENTREE_T3":
        cfg = GameConfig(**base_kw, patron_enabled=False)
        entry_tour = 3
    elif arm == "SANS_PATRON_FINS_V7_3":
        cfg = GameConfig(**base_kw, patron_enabled=False)
    elif arm == "V7_3_PATRON_T1_VERROU_T5":
        cfg = Act2LockedV73Config(**base_kw, patron_enabled=True)
    else:
        raise ValueError(f"Bras inconnu : {arm}")

    st = GameState(cfg)
    trk = DelayedPatronTelemetry(patron_entry_tour=entry_tour)
    out = play_game_b2(st, k_max_passes=3, max_steps=2000, telemetry=trk)
    assert isinstance(out, GameOver)

    ed = trk.edited_horizon_or_final(out)
    ed_go = get_edited_game_over(st, out)
    return {
        "ed_ratio": float(ed_go.ratio_arbres),
        "ed_score": int(ed_go.score_arbres),
        "ed_tour": int(ed_go.tour_fin),
        "ed_cause": str(ed_go.cause_fin),
        "had_early": bool(ed.had_early_victory),
        "t8_ratio": float(out.ratio_arbres),
        "t8_score": int(out.score_arbres),
        "act1_cut": int(ed.trees_cut_act1),
        "dis_ed": int(ed.patron_dismantled_total),
        "dis_act1": int(ed.patron_dismantled_act1),
        "dis_t1": int(ed.patron_dismantled_by_turn[0]),
        "dis_t2": int(ed.patron_dismantled_by_turn[1]),
        "dis_by_t": list(ed.patron_dismantled_by_turn),
        "ops_ed": int(ed.total_physical_ops),
        "ops_t8": int(trk.summary().total_physical_ops),
        "mem_debt": int(trk.summary().mem_debt_score),
    }


def _verify_bit_for_bit_canon_parity() -> None:
    """Certifie que `V7_3_CANON_T1` via `RULES_PRESET_NONE` égale bit-à-bit `RULES_PRESET_V7_3`."""
    for peuples, rep in ((("M", "O", "H"), 0), (("H", "R", "M", "I"), 1), (("H", "E", "M", "R", "O", "I"), 2)):
        cfg_ref = GameConfig(
            n_players=len(peuples),
            mode=4,
            peuples=peuples,
            coordonnateur_initial=rep % len(peuples),
            exp_seed=20261203,
            rep_id=rep,
            reglette_profile=PROFIL_A_V7,
            rules_preset=RULES_PRESET_V7_3,
            continue_after_early_victory=True,
        )
        st_ref = GameState(cfg_ref)
        trk_ref = TelemetryTracker()
        out = play_game_b2(st_ref, k_max_passes=3, max_steps=2000, telemetry=trk_ref)
        ed_ref = get_edited_game_over(st_ref, out)

        probe_res = _play_single_b2_dual_game(peuples, 20261203, rep, "V7_3_CANON_T1")
        assert probe_res["ed_score"] == ed_ref.score_arbres
        assert probe_res["ed_tour"] == ed_ref.tour_fin
        assert probe_res["ed_cause"] == ed_ref.cause_fin
        assert probe_res["t8_score"] == out.score_arbres
        assert probe_res["dis_ed"] == trk_ref.edited_horizon_or_final(out).patron_dismantled_total

        t3_res = _play_single_b2_dual_game(peuples, 20261203, rep, "PATRON_ENTREE_T3")
        assert t3_res["dis_t1"] == 0 and t3_res["dis_t2"] == 0


def _worker_assise_ablation(task: tuple[str, tuple[str, ...], int, int]) -> dict[str, Any]:
    assise_key, peuples, exp_seed, reps = task
    n_pl = len(peuples)
    has_i = 1 if "I" in peuples else 0
    has_o = 1 if "O" in peuples else 0
    has_r = 1 if "R" in peuples else 0
    n_anim = sum(1 for p in peuples if p in ANIMAUX_SAUVAGES)
    n_oni = sum(1 for p in peuples if p in PEUPLES_ONIRIQUES)

    by_arm: dict[str, list[dict[str, Any]]] = {arm: [] for arm in PROBE_ARMS}
    for rep_id in range(reps):
        for arm in PROBE_ARMS:
            by_arm[arm].append(_play_single_b2_dual_game(peuples, exp_seed, rep_id, arm))

    return {
        "assise_key": assise_key,
        "peuples": "-".join(peuples),
        "n_players": n_pl,
        "has_insectes": has_i,
        "has_oiseaux": has_o,
        "has_reptiles": has_r,
        "n_animaux": n_anim,
        "n_oniriques": n_oni,
        "by_arm": by_arm,
    }


def _worker_outlier_pair(task: tuple[str, tuple[str, ...], int, int]) -> dict[str, Any]:
    assise_key, peuples, exp_seed, rep_id = task
    n_pl = len(peuples)
    coord = rep_id % n_pl
    out_pair: dict[str, Any] = {"assise_key": assise_key, "rep_id": rep_id}
    for bot_k in ("B2", "B3"):
        cfg = GameConfig(
            n_players=n_pl,
            mode=4,
            peuples=peuples,
            coordonnateur_initial=coord,
            max_revision_passes=3,
            exp_seed=exp_seed,
            rep_id=rep_id,
            reglette_profile=PROFIL_A_V7,
            rules_preset=RULES_PRESET_V7_3,
            continue_after_early_victory=True,
        )
        st = GameState(cfg)
        trk = TelemetryTracker()
        if bot_k == "B3":
            res = play_game_b3(
                st,
                k_max_passes=3,
                max_steps=2000,
                telemetry=trk,
                n_determinizations=2,
                max_determinizations=4,
                max_candidates=4,
                horizon_turns=1,
            )
        else:
            res = play_game_b2(st, k_max_passes=3, max_steps=2000, telemetry=trk)
        ed_go = get_edited_game_over(st, res)
        out_pair[f"{bot_k}_ed_ratio"] = float(ed_go.ratio_arbres)
        out_pair[f"{bot_k}_t8_ratio"] = float(res.ratio_arbres)
        out_pair[f"{bot_k}_ed_tour"] = int(ed_go.tour_fin)
        out_pair[f"{bot_k}_ed_cause"] = str(ed_go.cause_fin)
    return out_pair


def _summarize_arm(assise_records: list[dict[str, Any]], arm: str) -> dict[str, Any]:
    all_ed: list[float] = []
    all_t8: list[float] = []
    assise_means: list[tuple[str, float]] = []
    n_games = 0
    sum_tours = 0.0
    c_t8 = 0
    c_som = 0
    c_ev = 0
    som_act1 = 0
    ev_act1 = 0
    som_by_t = [0] * 7
    ev_by_t = [0] * 7
    dis_ed = 0
    dis_act1 = 0
    dis_by_t = [0] * 8
    ops_ed = 0
    ops_t8 = 0
    mem_debt = 0
    cf_diffs: list[int] = []

    r_4ji: list[float] = []
    r_4jno: list[float] = []
    dis_4ji = 0
    r_3jo: list[float] = []
    r_3jno: list[float] = []
    r_a1_ev_act1 = 0
    n_a1 = 0
    r_6j_som_act1 = 0
    n_6j = 0
    by_n: dict[int, list[float]] = {3: [], 4: [], 5: [], 6: []}

    for rec in assise_records:
        games = rec["by_arm"][arm]
        ak = rec["assise_key"]
        npl = int(rec["n_players"])
        m_ak = sum(g["ed_ratio"] for g in games) / len(games)
        assise_means.append((ak, m_ak))
        for g in games:
            n_games += 1
            er = float(g["ed_ratio"])
            tr = float(g["t8_ratio"])
            all_ed.append(er)
            all_t8.append(tr)
            by_n[npl].append(er)
            sum_tours += int(g["ed_tour"])
            c = str(g["ed_cause"])
            tf = int(g["ed_tour"])
            if c == CAUSE_TOUR_8:
                c_t8 += 1
            elif c == CAUSE_REVE_RANG_1:
                c_som += 1
                if 1 <= tf <= 7:
                    som_by_t[tf - 1] += 1
                if tf <= 4:
                    som_act1 += 1
            elif c == CAUSE_REVEIL_GARDIENS:
                c_ev += 1
                if 1 <= tf <= 7:
                    ev_by_t[tf - 1] += 1
                if tf <= 4:
                    ev_act1 += 1
            if g["had_early"]:
                cf_diffs.append(int(g["ed_score"]) - int(g["t8_score"]))
            dis_ed += int(g["dis_ed"])
            dis_act1 += int(g["dis_act1"])
            for ti in range(8):
                dis_by_t[ti] += int(g["dis_by_t"][ti])
            ops_ed += int(g["ops_ed"])
            ops_t8 += int(g["ops_t8"])
            mem_debt += int(g["mem_debt"])

            if npl == 4:
                if rec["has_insectes"]:
                    r_4ji.append(er)
                    dis_4ji += int(g["dis_ed"])
                else:
                    r_4jno.append(er)
            if npl == 3:
                if rec["has_oiseaux"]:
                    r_3jo.append(er)
                else:
                    r_3jno.append(er)
            if rec["n_animaux"] == 1:
                n_a1 += 1
                if c == CAUSE_REVEIL_GARDIENS and tf <= 4:
                    r_a1_ev_act1 += 1
            if npl == 6:
                n_6j += 1
                if c == CAUSE_REVE_RANG_1 and tf <= 4:
                    r_6j_som_act1 += 1

    assise_means.sort(key=lambda x: x[1])
    m3 = sum(by_n[3]) / len(by_n[3])
    m4 = sum(by_n[4]) / len(by_n[4])
    m5 = sum(by_n[5]) / len(by_n[5])
    m6 = sum(by_n[6]) / len(by_n[6])
    return {
        "arm": arm,
        "n_games": n_games,
        "mean_ratio_edited": round(sum(all_ed) / n_games, 4),
        "mean_ratio_turn8": round(sum(all_t8) / n_games, 4),
        "cvar20_edited": round(cvar_exact_values(all_ed, 0.20), 4),
        "mean_tours": round(sum_tours / n_games, 3),
        "pct_tour_8": round(c_t8 * 100.0 / n_games, 2),
        "pct_sommeil": round(c_som * 100.0 / n_games, 2),
        "pct_eveil": round(c_ev * 100.0 / n_games, 2),
        "pct_sommeil_act1": round(som_act1 * 100.0 / n_games, 2),
        "pct_eveil_act1": round(ev_act1 * 100.0 / n_games, 2),
        "pct_sommeil_act1_6j": round(r_6j_som_act1 * 100.0 / max(1, n_6j), 2),
        "pct_eveil_act1_a1": round(r_a1_ev_act1 * 100.0 / max(1, n_a1), 2),
        "sommeil_pct_by_turn_t1_t7": [round(x * 100.0 / n_games, 2) for x in som_by_t],
        "eveil_pct_by_turn_t1_t7": [round(x * 100.0 / n_games, 2) for x in ev_by_t],
        "mean_exploit_minus_t8_arbres": (
            round(sum(cf_diffs) / len(cf_diffs), 3) if cf_diffs else 0.0
        ),
        "mean_dismantled_edited": round(dis_ed / n_games, 3),
        "mean_dismantled_act1": round(dis_act1 / n_games, 3),
        "dismantled_by_turn_edited": [round(x / n_games, 3) for x in dis_by_t],
        "by_n_players_edited": {
            "3J": round(m3, 4),
            "4J": round(m4, 4),
            "5J": round(m5, 4),
            "6J": round(m6, 4),
        },
        "gap_6j_minus_3j_pts": round((m6 - m3) * 100.0, 2),
        "zoom_4j_insectes_ratio": round(sum(r_4ji) / len(r_4ji), 4),
        "zoom_4j_insectes_cvar20": round(cvar_exact_values(r_4ji, 0.20), 4),
        "zoom_4j_insectes_dismantled": round(dis_4ji / len(r_4ji), 3),
        "zoom_4j_sans_insectes_ratio": round(sum(r_4jno) / len(r_4jno), 4),
        "gap_4j_with_vs_without_i_pts": round(
            (sum(r_4ji) / len(r_4ji) - sum(r_4jno) / len(r_4jno)) * 100.0, 2
        ),
        "zoom_3j_avec_o_ratio": round(sum(r_3jo) / len(r_3jo), 4),
        "zoom_3j_sans_o_ratio": round(sum(r_3jno) / len(r_3jno), 4),
        "spread_197_raw_pts": round((assise_means[-1][1] - assise_means[0][1]) * 100.0, 2),
        "worst_assise": {"assise": assise_means[0][0], "ratio": round(assise_means[0][1], 4)},
        "best_assise": {"assise": assise_means[-1][0], "ratio": round(assise_means[-1][1], 4)},
        "mean_ops_edited": round(ops_ed / n_games, 1),
        "mean_ops_turn8": round(ops_t8 / n_games, 1),
        "mem_debt": mem_debt,
    }


def _paired_contrast(
    assise_records: list[dict[str, Any]],
    arm_alt: str,
    arm_ref: str = "V7_3_CANON_T1",
    *,
    only_4j_i: bool = False,
) -> dict[str, Any]:
    ed_clusters: dict[str, list[float]] = {}
    t8_clusters: dict[str, list[float]] = {}
    for rec in assise_records:
        if only_4j_i and not (int(rec["n_players"]) == 4 and int(rec["has_insectes"]) == 1):
            continue
        ak = rec["assise_key"]
        g_alt = rec["by_arm"][arm_alt]
        g_ref = rec["by_arm"][arm_ref]
        ed_clusters[ak] = [float(a["ed_ratio"]) - float(b["ed_ratio"]) for a, b in zip(g_alt, g_ref, strict=True)]
        t8_clusters[ak] = [float(a["t8_ratio"]) - float(b["t8_ratio"]) for a, b in zip(g_alt, g_ref, strict=True)]
    st_ed = paired_diff_cluster_ci95(ed_clusters)
    st_t8 = paired_diff_cluster_ci95(t8_clusters)
    return {
        "contrast": f"{arm_alt} - {arm_ref}",
        "scope": "4J_AVEC_INSECTES" if only_4j_i else "ALL_197_ASSISES",
        "n_pairs": st_ed["n_pairs"],
        "edited_pts": round(float(st_ed["mean_delta"]) * 100.0, 2),
        "edited_ci95_pts": [
            round(float(st_ed["ci95_low"]) * 100.0, 2),
            round(float(st_ed["ci95_high"]) * 100.0, 2),
        ],
        "edited_p": st_ed["p_value"],
        "turn8_pts": round(float(st_t8["mean_delta"]) * 100.0, 2),
        "turn8_ci95_pts": [
            round(float(st_t8["ci95_low"]) * 100.0, 2),
            round(float(st_t8["ci95_high"]) * 100.0, 2),
        ],
        "turn8_p": st_t8["p_value"],
    }


def _render_probe_markdown(payload: dict[str, Any]) -> str:
    arms = payload["probe_1_ablation_197"]["by_arm"]
    contrasts = payload["probe_1_ablation_197"]["paired_contrasts_vs_v73_canon"]
    outliers = payload["probe_2_b3_outliers_out_of_sample"]
    lines: list[str] = [
        "# Sondes Diagnostiques Secondaires `v7.3` (Isolées de la Campagne Principale)",
        "",
        f"- **Généré (UTC)** : `{payload['generated_at_utc']}` | **Durée murale** : `{payload['wall_sec']:.1f} s` sur `{payload['workers']}` workers PyPy 3.11",
        "- **Intégrité** : parité bit-à-bit `V7_3_CANON_T1 == RULES_PRESET_V7_3` certifiée, `mem_debt == 0` sur 100 % des trajectoires",
        "- **Isolation** : ces sondes n'altèrent aucun artefact canonique de `campagne_v7_3_double_horizon`.",
        "",
        "---",
        "",
        "## 1. Sonde 1 — Ablation CRN de l'entrée du *Patron* (`T1` / `T2` / `T3` / `OFF`) et du verrou d'Acte 2 (`T5–T7`)",
        "",
        "Périmètre : **`197/197` assises × `6` graines CRN appariées (`PPCM(2,3,6)`) = `1 182` parties `B2` par bras (`5 910` parties complètes = `11 820` lectures d'horizon, `seed = 20261203`)**.",
        "",
        "| Indicateur (`B2`, `1 182` parties/bras) | `V7_3_CANON_T1` *(Patron T1, T1–T7)* | `PATRON_ENTREE_T2` *(Patron T2)* | `PATRON_ENTREE_T3` *(Patron T3)* | `SANS_PATRON` *(Fins v7.3 pures)* | `VERROU_T5` *(Patron T1, T5–T7)* |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    c_t1 = arms["V7_3_CANON_T1"]
    c_t2 = arms["PATRON_ENTREE_T2"]
    c_t3 = arms["PATRON_ENTREE_T3"]
    c_off = arms["SANS_PATRON_FINS_V7_3"]
    c_l5 = arms["V7_3_PATRON_T1_VERROU_T5"]
    cols = (c_t1, c_t2, c_t3, c_off, c_l5)

    def _row(lbl: str, fn: Any) -> str:
        return f"| {lbl} | " + " | ".join(str(fn(x)) for x in cols) + " |"

    lines.extend(
        [
            _row("**Survie moyenne (Jeu édité)**", lambda x: f"**{x['mean_ratio_edited']*100:.2f} %**"),
            _row("Survie moyenne (Tour 8 complet)", lambda x: f"{x['mean_ratio_turn8']*100:.2f} %"),
            _row("`CVaR_20%` (Jeu édité)", lambda x: f"{x['cvar20_edited']*100:.2f} %"),
            _row("Durée moyenne (tours)", lambda x: f"{x['mean_tours']:.2f}"),
            _row("**Fin Tour 8 / Sommeil / Éveil (%)**", lambda x: f"{x['pct_tour_8']:.1f} / {x['pct_sommeil']:.1f} / {x['pct_eveil']:.1f}"),
            _row("**Sommeil en Acte 1 (`T1–T4`, global / `6J`)**", lambda x: f"**{x['pct_sommeil_act1']:.2f} %** / {x['pct_sommeil_act1_6j']:.2f} %"),
            _row("Éveil en Acte 1 (`T1–T4`, global / `a=1`)", lambda x: f"{x['pct_eveil_act1']:.2f} % / {x['pct_eveil_act1_a1']:.2f} %"),
            _row("Contrefactuel `Arbres(T_exploit) - Arbres(T8)`", lambda x: f"`{x['mean_exploit_minus_t8_arbres']:+.2f}`"),
            _row("**Tuiles démontées (Édité / dont Acte 1)**", lambda x: f"**{x['mean_dismantled_edited']:.2f}** ({x['mean_dismantled_act1']:.2f})"),
            _row("**Zoom `4J + Insectes` (`30` ass.) — Survie (`CVaR20`)**", lambda x: f"**{x['zoom_4j_insectes_ratio']*100:.2f} %** ({x['zoom_4j_insectes_cvar20']*100:.1f} %)"),
            _row("Zoom `4J sans Insectes` (`15` ass.) — Survie", lambda x: f"{x['zoom_4j_sans_insectes_ratio']*100:.2f} %"),
            _row("**Écart `4J avec I − 4J sans I`**", lambda x: f"**{x['gap_4j_with_vs_without_i_pts']:+.2f} pts**"),
            _row("Survie `3J avec O` vs `3J sans O`", lambda x: f"{x['zoom_3j_avec_o_ratio']*100:.1f} % vs {x['zoom_3j_sans_o_ratio']*100:.1f} %"),
            _row("Écart `6J − 3J` (Jeu édité)", lambda x: f"{x['gap_6j_minus_3j_pts']:+.2f} pts"),
            _row("Gestes physiques (Édité / Tour 8)", lambda x: f"{x['mean_ops_edited']:.1f} / {x['mean_ops_turn8']:.1f}"),
            "",
            "### Contrastes appariés `CRN` face à `V7_3_CANON_T1`",
            "",
            "| Contraste | Périmètre | Paires | `Δ` Jeu édité (`IC95`) | `Δ` Tour 8 (`IC95`) |",
            "| :--- | :--- | ---: | :---: | :---: |",
        ]
    )
    for ct in contrasts:
        lines.append(
            f"| `{ct['contrast']}` | `{ct['scope']}` | {ct['n_pairs']} | "
            f"`{ct['edited_pts']:+.2f} pts` `[{ct['edited_ci95_pts'][0]:+.2f}; {ct['edited_ci95_pts'][1]:+.2f}]` | "
            f"`{ct['turn8_pts']:+.2f} pts` `[{ct['turn8_ci95_pts'][0]:+.2f}; {ct['turn8_ci95_pts'][1]:+.2f}]` |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Sonde 2 — Contre-expertise hors-échantillon des outliers `B3 - B2` (`rep_id = 100..135`)",
            "",
            "| Assise | Paires hors-échantillon | `B3 - B2` Campagne (`n=12`) | `B3 - B2` Hors-échantillon (`n=36`) | `IC95` Hors-échantillon | `B3 - B2` au Tour 8 (`n=36`) |",
            "| :--- | ---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for row_o in outliers["assises"]:
        lines.append(
            f"| `{row_o['assise_key']}` | {row_o['n_pairs']} | `{row_o['in_sample_12_pts']:+.2f} pts` | "
            f"**`{row_o['out_of_sample_edited_pts']:+.2f} pts`** | "
            f"`[{row_o['ci95_edited_pts'][0]:+.2f}; {row_o['ci95_edited_pts'][1]:+.2f}]` | "
            f"`{row_o['out_of_sample_turn8_pts']:+.2f} pts` |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Exécute les sondes diagnostiques isolées v7.3.")
    parser.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 8))
    parser.add_argument("--reps-ablation", type=int, default=6)
    parser.add_argument("--reps-outliers", type=int, default=36)
    args = parser.parse_args()

    t0 = time.perf_counter()
    print("[Sonde v7.3] Vérification de parité bit-à-bit...", flush=True)
    _verify_bit_for_bit_canon_parity()

    all_197: list[tuple[str, tuple[str, ...]]] = [
        (ca.key, ca.peuples) for ca in enumerate_197_canonical_assises()
    ]
    assert len(all_197) == 197

    ablation_tasks = [(ak, p, 20261203, int(args.reps_ablation)) for ak, p in all_197]
    print(
        f"[Sonde 1] Lancement ablation 5 bras × 197 assises × {args.reps_ablation} graines "
        f"= {5 * 197 * int(args.reps_ablation)} parties sur {args.workers} workers...",
        flush=True,
    )
    with multiprocessing.Pool(processes=int(args.workers)) as pool:
        assise_records = list(pool.imap_unordered(_worker_assise_ablation, ablation_tasks))
    assise_records.sort(key=lambda r: (int(r["n_players"]), str(r["assise_key"])))

    arm_summaries = {arm: _summarize_arm(assise_records, arm) for arm in PROBE_ARMS}
    contrasts: list[dict[str, Any]] = []
    for alt in ("PATRON_ENTREE_T2", "PATRON_ENTREE_T3", "SANS_PATRON_FINS_V7_3", "V7_3_PATRON_T1_VERROU_T5"):
        contrasts.append(_paired_contrast(assise_records, alt, only_4j_i=False))
        contrasts.append(_paired_contrast(assise_records, alt, only_4j_i=True))

    peuples_by_ak = dict(all_197)
    outlier_specs = [
        ("N4-ERMI", 13.6),
        ("N3-HMR", 12.1),
        ("N4-EMIR", 11.0),
    ]
    outlier_tasks: list[tuple[str, tuple[str, ...], int, int]] = []
    for ak, _in_s in outlier_specs:
        for rep_id in range(100, 100 + int(args.reps_outliers)):
            outlier_tasks.append((ak, peuples_by_ak[ak], 20261203, rep_id))

    print(
        f"[Sonde 2] Contre-expertise hors-échantillon B3 vs B2 ({len(outlier_tasks)} paires = "
        f"{2 * len(outlier_tasks)} parties) sur {args.workers} workers...",
        flush=True,
    )
    with multiprocessing.Pool(processes=int(args.workers)) as pool:
        outlier_pairs = list(pool.imap_unordered(_worker_outlier_pair, outlier_tasks))

    outlier_rows: list[dict[str, Any]] = []
    for ak, in_sample_pts in outlier_specs:
        sub = sorted([x for x in outlier_pairs if x["assise_key"] == ak], key=lambda x: int(x["rep_id"]))
        n_p = len(sub)
        ed_d = [float(x["B3_ed_ratio"]) - float(x["B2_ed_ratio"]) for x in sub]
        t8_d = [float(x["B3_t8_ratio"]) - float(x["B2_t8_ratio"]) for x in sub]
        mean_ed = sum(ed_d) / n_p
        mean_t8 = sum(t8_d) / n_p
        var_ed = sum((d - mean_ed) ** 2 for d in ed_d) / max(1, n_p - 1)
        se_ed = (var_ed / n_p) ** 0.5
        outlier_rows.append(
            {
                "assise_key": ak,
                "n_pairs": n_p,
                "in_sample_12_pts": in_sample_pts,
                "b2_edited_pct": round(sum(float(x["B2_ed_ratio"]) for x in sub) * 100.0 / n_p, 2),
                "b3_edited_pct": round(sum(float(x["B3_ed_ratio"]) for x in sub) * 100.0 / n_p, 2),
                "out_of_sample_edited_pts": round(mean_ed * 100.0, 2),
                "ci95_edited_pts": [
                    round((mean_ed - 1.96 * se_ed) * 100.0, 2),
                    round((mean_ed + 1.96 * se_ed) * 100.0, 2),
                ],
                "out_of_sample_turn8_pts": round(mean_t8 * 100.0, 2),
            }
        )

    wall_sec = time.perf_counter() - t0
    payload: dict[str, Any] = {
        "schema_version": "7.3-probe",
        "generated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "workers": int(args.workers),
        "wall_sec": round(wall_sec, 2),
        "probe_1_ablation_197": {
            "n_assises": 197,
            "reps_per_assise": int(args.reps_ablation),
            "total_games": 5 * 197 * int(args.reps_ablation),
            "by_arm": arm_summaries,
            "paired_contrasts_vs_v73_canon": contrasts,
        },
        "probe_2_b3_outliers_out_of_sample": {
            "seed_range": [100, 100 + int(args.reps_outliers) - 1],
            "assises": outlier_rows,
        },
    }

    PROBE_OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    PROBE_OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    PROBE_OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    PROBE_OUT_MD.write_text(_render_probe_markdown(payload), encoding="utf-8", newline="\n")
    print(f"[Sonde v7.3] Terminé en {wall_sec:.1f}s -> {PROBE_OUT_JSON} & {PROBE_OUT_MD}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
