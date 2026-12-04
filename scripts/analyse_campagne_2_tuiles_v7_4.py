"""Analyse croisée de la campagne 2/3 « Radiographie des 30 tuiles v7.0 face au Cœur v7.4 ».

Runtime local CPython 3.12 + DuckDB (`uv run python scripts/analyse_campagne_2_tuiles_v7_4.py`).
Lit les archives `cells.parquet` des 5 étapes de la suite `campagne_2_tuiles_v7_4` et calcule,
pour chacune des 30 tuiles, avec IC95 groupés par assise (CR1) et corrections multiples
(Holm-Bonferroni pour les effets principaux, Benjamini-Hochberg pour les indicateurs secondaires) :

- `delta_solo` (SOLO:<t> - ALL_NEUTRE), `delta_eco` (ALL_ACTIVE - LOO:<t>), levier synergique
  `L_syn = delta_eco - delta_solo` apparié partie à partie (CRN) ;
- effets sur la CVaR 20 % (bootstrap par assise) et sur la part de chaque fin (Tour 8 / Sommeil / Éveil) ;
- interaction `I_2x2` de chaque duo de lisière sur fond neutre et sur fond actif ;
- moteurs (seuls / retirés) et surplus de synergie vs somme des apports individuels ;
- cycle de vie (constructions, activations, Repousse, tremplins, Tuiles à blanc) et choix internes
  des effets (faux dilemmes > 90 % / branches jamais choisies).

Sorties : `docs/rapports/annexe_campagne_2_tuiles_v7_4.json` et
`docs/rapports/annexe_campagne_2_tuiles_v7_4.md`. Zéro API LLM.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import duckdb

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.modular_studies import (
    CANONICAL_15_EDGES,
    CANONICAL_30_TILES,
    get_disjoint_motors,
    get_pivot_motors,
    get_role_motors,
    load_tile_canon_metadata,
)
from campaigns.stats_tools import (
    benjamini_hochberg_fdr,
    cvar_exact_values,
    holm_bonferroni_adjust,
    paired_cluster_delta_ci95,
    paired_diff_cluster_ci95,
)

SUITE = "campagne_2_tuiles_v7_4"
STAGES = (
    "01_solo_loo_30_tuiles",
    "02_carres_2x2_fond_neutre",
    "03_carres_2x2_fond_actif",
    "04_moteurs",
    "05_cycle_de_vie_tuiles",
)
END_KEYS = ("t8", "sommeil", "eveil")
N_BOOT = 400

Cell = dict[str, Any]


def _find_parquet(stage: str, run_id: str | None) -> Path:
    base = ROOT / ".tmp_runs" / "campaigns" / f"{SUITE}__{stage}"
    cands = sorted(base.glob("*/cells.parquet"))
    if run_id:
        cands = [c for c in cands if c.parent.name.startswith(run_id)]
    if not cands:
        raise FileNotFoundError(f"cells.parquet introuvable pour l'étape {stage} sous {base}")
    return cands[-1]


def load_cells(path: Path) -> list[Cell]:
    con = duckdb.connect()
    cols = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{path.as_posix()}'").fetchall()}
    wanted = [
        "variant_id",
        "assise_key",
        "n_players",
        "peuples",
        "n_games",
        "rep_start",
        "rep_ratios_bp_json",
        "count_tour_8",
        "count_reve_rang_1",
        "count_reveil_gardiens",
        "tile_activations_json",
        "v64_dilemmas_json",
        "referentiel_v74_json",
        "sum_patron_rank1_reves_dismantled",
    ]
    sel = [c for c in wanted if c in cols]
    rows = con.execute(f"SELECT {', '.join(sel)} FROM '{path.as_posix()}'").fetchall()
    out: list[Cell] = []
    for r in rows:
        d = dict(zip(sel, r, strict=True))
        out.append(d)
    return out


class StageData:
    """Indexe les ratios par (variante, assise) en respectant l'ordre CRN des répétitions."""

    def __init__(self, cells: Sequence[Cell]) -> None:
        tmp: dict[str, dict[str, list[tuple[int, list[float]]]]] = {}
        ends: dict[str, dict[str, list[int]]] = {}
        self.cells = list(cells)
        for c in cells:
            v = str(c["variant_id"])
            a = str(c["assise_key"])
            reps = [int(x) / 10000.0 for x in json.loads(c["rep_ratios_bp_json"] or "[]")]
            tmp.setdefault(v, {}).setdefault(a, []).append((int(c.get("rep_start") or 0), reps))
            e = ends.setdefault(v, {}).setdefault(a, [0, 0, 0, 0])
            e[0] += int(c.get("count_tour_8") or 0)
            e[1] += int(c.get("count_reve_rang_1") or 0)
            e[2] += int(c.get("count_reveil_gardiens") or 0)
            e[3] += int(c.get("n_games") or len(reps))
        self.ratios: dict[str, dict[str, list[float]]] = {}
        for v, by_a in tmp.items():
            self.ratios[v] = {}
            for a, chunks in by_a.items():
                chunks.sort(key=lambda t: t[0])
                self.ratios[v][a] = [x for _, xs in chunks for x in xs]
        self.ends = ends

    def has(self, v: str) -> bool:
        return v in self.ratios

    def common(self, *variants: str) -> list[str]:
        sets = [set(self.ratios.get(v, {})) for v in variants]
        if not sets:
            return []
        inter = set.intersection(*sets)
        return sorted(inter)


def _r(x: float | None, nd: int = 5) -> float | None:
    return None if x is None else round(float(x), nd)


def paired_delta(sd: StageData, a: str, b: str) -> dict[str, Any]:
    assises = sd.common(a, b)
    paired = {k: (sd.ratios[a][k], sd.ratios[b][k]) for k in assises}
    st = paired_cluster_delta_ci95(paired)
    return {
        "delta": _r(st["delta_mean"]),
        "ci95": [_r(st["ci95_low"]), _r(st["ci95_high"])],
        "p": _r(st["p_value"], 6),
        "n_assises": len(assises),
        "n_pairs": sum(min(len(x), len(y)) for x, y in paired.values()),
    }


def contrast4(sd: StageData, plus: Sequence[str], minus: Sequence[str]) -> dict[str, Any]:
    """Contraste apparié à 4 bras `sum(plus) - sum(minus)` partie à partie (CRN), groupé par assise."""
    allv = list(plus) + list(minus)
    assises = sd.common(*allv)
    diffs: dict[str, list[float]] = {}
    for k in assises:
        n = min(len(sd.ratios[v][k]) for v in allv)
        diffs[k] = [
            sum(sd.ratios[v][k][i] for v in plus) - sum(sd.ratios[v][k][i] for v in minus)
            for i in range(n)
        ]
    st = paired_diff_cluster_ci95(diffs)
    return {
        "delta": _r(st.get("mean_delta")),
        "ci95": [_r(st.get("ci95_low")), _r(st.get("ci95_high"))],
        "p": _r(st.get("p_value"), 6),
        "n_assises": len(assises),
    }


def cvar_delta(sd: StageData, a: str, b: str, seed: int) -> dict[str, Any]:
    assises = sd.common(a, b)
    if not assises:
        return {"delta": None, "ci95": [None, None], "p_boot": None}

    def _cv(v: str, keys: Sequence[str]) -> float:
        pool = [x for k in keys for x in sd.ratios[v][k]]
        return cvar_exact_values(pool, alpha=0.20)

    point = _cv(a, assises) - _cv(b, assises)
    rng = random.Random(seed)
    boots: list[float] = []
    for _ in range(N_BOOT):
        ks = [assises[rng.randrange(len(assises))] for _ in assises]
        boots.append(_cv(a, ks) - _cv(b, ks))
    boots.sort()
    lo = boots[int(0.025 * (N_BOOT - 1))]
    hi = boots[int(0.975 * (N_BOOT - 1))]
    frac_le0 = sum(1 for x in boots if x <= 0.0) / N_BOOT
    p_boot = min(1.0, 2.0 * min(frac_le0, 1.0 - frac_le0 + 1.0 / N_BOOT))
    return {"delta": _r(point), "ci95": [_r(lo), _r(hi)], "p_boot": _r(p_boot, 4)}


def ends_delta(sd: StageData, a: str, b: str) -> dict[str, Any]:
    assises = sd.common(a, b)
    out: dict[str, Any] = {}
    for idx, key in enumerate(END_KEYS):
        diffs: dict[str, list[float]] = {}
        for k in assises:
            ea = sd.ends[a][k]
            eb = sd.ends[b][k]
            if ea[3] <= 0 or eb[3] <= 0:
                continue
            d = ea[idx] / ea[3] - eb[idx] / eb[3]
            diffs[k] = [d] * min(ea[3], eb[3])
        st = paired_diff_cluster_ci95(diffs)
        out[key] = {
            "delta_pts": _r((st.get("mean_delta") or 0.0) * 100.0, 3),
            "ci95_pts": [
                _r((st.get("ci95_low") or 0.0) * 100.0, 3),
                _r((st.get("ci95_high") or 0.0) * 100.0, 3),
            ],
            "p": _r(st.get("p_value"), 6),
        }
    return out


def variant_profile(sd: StageData, v: str) -> dict[str, Any]:
    pool = [x for xs in sd.ratios.get(v, {}).values() for x in xs]
    tot = [0, 0, 0, 0]
    for e in sd.ends.get(v, {}).values():
        for i in range(4):
            tot[i] += e[i]
    n = max(1, tot[3])
    return {
        "n_games": len(pool),
        "mean_ratio": _r(sum(pool) / len(pool)) if pool else None,
        "cvar20": _r(cvar_exact_values(pool, alpha=0.20)) if pool else None,
        "pct_t8": round(100.0 * tot[0] / n, 2),
        "pct_sommeil": round(100.0 * tot[1] / n, 2),
        "pct_eveil": round(100.0 * tot[2] / n, 2),
    }


# ---------------------------------------------------------------------------
# Étapes
# ---------------------------------------------------------------------------


def analyse_stage01(sd: StageData) -> dict[str, Any]:
    tiles: dict[str, dict[str, Any]] = {}
    for i, t in enumerate(CANONICAL_30_TILES):
        solo_v, loo_v = f"SOLO:{t}", f"LOO:{t}"
        if not (sd.has(solo_v) and sd.has(loo_v)):
            continue
        rec: dict[str, Any] = {
            "solo": paired_delta(sd, solo_v, "ALL_NEUTRE"),
            "eco": paired_delta(sd, "ALL_ACTIVE", loo_v),
            "l_syn": contrast4(sd, ["ALL_ACTIVE", "ALL_NEUTRE"], [loo_v, solo_v]),
            "cvar_solo": cvar_delta(sd, solo_v, "ALL_NEUTRE", 1000 + i),
            "cvar_eco": cvar_delta(sd, "ALL_ACTIVE", loo_v, 2000 + i),
            "ends_solo": ends_delta(sd, solo_v, "ALL_NEUTRE"),
            "ends_eco": ends_delta(sd, "ALL_ACTIVE", loo_v),
        }
        tiles[t] = rec
    for metric in ("solo", "eco", "l_syn"):
        adj = holm_bonferroni_adjust([(t, r[metric]["p"]) for t, r in tiles.items()])
        for t, r in tiles.items():
            r[metric]["p_holm"] = adj.get(t, {}).get("holm_adjusted_p")
    for metric in ("cvar_solo", "cvar_eco"):
        adj = benjamini_hochberg_fdr([(t, r[metric]["p_boot"]) for t, r in tiles.items()])
        for t, r in tiles.items():
            r[metric]["q_bh"] = adj.get(t, {}).get("bh_q_value")
    for scope in ("ends_solo", "ends_eco"):
        items = [(f"{t}|{k}", r[scope][k]["p"]) for t, r in tiles.items() for k in END_KEYS]
        adj = benjamini_hochberg_fdr(items)
        for t, r in tiles.items():
            for k in END_KEYS:
                r[scope][k]["q_bh"] = adj.get(f"{t}|{k}", {}).get("bh_q_value")
    return {
        "baselines": {
            "ALL_NEUTRE": variant_profile(sd, "ALL_NEUTRE"),
            "ALL_ACTIVE": variant_profile(sd, "ALL_ACTIVE"),
        },
        "tiles": tiles,
    }


def analyse_edges(sd: StageData, background: str) -> dict[str, Any]:
    edges: dict[str, dict[str, Any]] = {}
    for ek, (sa, sb) in CANONICAL_15_EDGES.items():
        v = {c: f"EDGE:{ek}:{c}" for c in ("00", "10", "01", "11")}
        # Les cellules dédupliquées portent l'identifiant de la première variante enregistrée.
        if background == "ALL_NEUTRE":
            alias = {"00": "ALL_NEUTRE", "10": f"SOLO:{sa}", "01": f"SOLO:{sb}"}
        else:
            alias = {"00": f"EDGE:{ek}:00", "10": f"EDGE:{ek}:10", "01": f"EDGE:{ek}:01", "11": "ALL_ACTIVE"}
        for c, vid in list(v.items()):
            if not sd.has(vid):
                for cand in (alias.get(c), "ALL_NEUTRE" if c == "00" else None, "ALL_ACTIVE" if c == "11" else None):
                    if cand and sd.has(cand):
                        v[c] = cand
                        break
        if not all(sd.has(x) for x in v.values()):
            edges[ek] = {"slot_a": sa, "slot_b": sb, "missing": [c for c, x in v.items() if not sd.has(x)]}
            continue
        edges[ek] = {
            "slot_a": sa,
            "slot_b": sb,
            "cells": v,
            "i_2x2": contrast4(sd, [v["11"], v["00"]], [v["10"], v["01"]]),
            "effect_a": contrast4(sd, [v["10"], v["11"]], [v["00"], v["01"]]),
            "effect_b": contrast4(sd, [v["01"], v["11"]], [v["00"], v["10"]]),
            "duo_vs_none": paired_delta(sd, v["11"], v["00"]),
        }
    adj = holm_bonferroni_adjust([(k, e["i_2x2"]["p"]) for k, e in edges.items() if "i_2x2" in e])
    for k, e in edges.items():
        if "i_2x2" in e:
            e["i_2x2"]["p_holm"] = adj.get(k, {}).get("holm_adjusted_p")
    return {"background": background, "edges": edges}


def analyse_motors(sd: StageData, s01: dict[str, Any]) -> dict[str, Any]:
    cat: dict[str, tuple[str, ...]] = {}
    families: dict[str, str] = {}
    for fam, d in (("DISJOINT", get_disjoint_motors()), ("PIVOTS", get_pivot_motors()), ("ROLES", get_role_motors())):
        for k, v in d.items():
            cat[k] = v
            families[k] = fam
    tiles01 = s01.get("tiles", {})
    out: dict[str, dict[str, Any]] = {}
    for i, (m, slots) in enumerate(cat.items()):
        sv, av = f"MOTOR_SOLO:{m}", f"MOTOR_ABLATION:{m}"
        rec: dict[str, Any] = {"family": families[m], "slots": list(slots)}
        if sd.has(sv):
            rec["solo"] = paired_delta(sd, sv, "ALL_NEUTRE")
            rec["cvar_solo"] = cvar_delta(sd, sv, "ALL_NEUTRE", 3000 + i)
            rec["ends_solo"] = ends_delta(sd, sv, "ALL_NEUTRE")
        if sd.has(av):
            rec["ablation"] = paired_delta(sd, "ALL_ACTIVE", av)
            rec["cvar_ablation"] = cvar_delta(sd, "ALL_ACTIVE", av, 4000 + i)
            rec["ends_ablation"] = ends_delta(sd, "ALL_ACTIVE", av)
        sum_solo = sum((tiles01.get(s, {}).get("solo", {}).get("delta") or 0.0) for s in slots)
        sum_eco = sum((tiles01.get(s, {}).get("eco", {}).get("delta") or 0.0) for s in slots)
        rec["sum_tile_solo"] = _r(sum_solo)
        rec["sum_tile_eco"] = _r(sum_eco)
        if "solo" in rec and rec["solo"]["delta"] is not None:
            rec["surplus_solo"] = _r(rec["solo"]["delta"] - sum_solo)
        if "ablation" in rec and rec["ablation"]["delta"] is not None:
            rec["surplus_ablation"] = _r(rec["ablation"]["delta"] - sum_eco)
        out[m] = rec
    for metric in ("solo", "ablation"):
        adj = holm_bonferroni_adjust([(m, r[metric]["p"]) for m, r in out.items() if metric in r])
        for m, r in out.items():
            if metric in r:
                r[metric]["p_holm"] = adj.get(m, {}).get("holm_adjusted_p")
    return {
        "baselines": {
            "ALL_NEUTRE": variant_profile(sd, "ALL_NEUTRE"),
            "ALL_ACTIVE": variant_profile(sd, "ALL_ACTIVE"),
        },
        "motors": out,
    }


def _tile_of_effect(kind: str) -> str | None:
    head = kind.split("_", 1)[0]
    return head if head in CANONICAL_30_TILES else None


def analyse_lifecycle(cells: Sequence[Cell], sd: StageData) -> dict[str, Any]:
    present: dict[str, int] = {}
    built: dict[str, int] = {}
    act_ref: dict[str, int] = {}
    rooted: dict[str, int] = {}
    spring: dict[str, int] = {}
    blank = 0
    n_ref_games = 0
    tile_eff: dict[str, dict[str, int]] = {}
    internal: dict[str, dict[str, int]] = {}
    patron_r1 = 0
    for c in cells:
        ref_raw = c.get("referentiel_v74_json")
        if ref_raw:
            ref = json.loads(ref_raw)
            tl = ref.get("tiles", {})
            n_ref_games += int(ref.get("n_games", 0))
            for src, dst in (
                (tl.get("present", {}), present),
                (tl.get("built", {}), built),
                (tl.get("act", {}), act_ref),
                (tl.get("rooted", {}), rooted),
                (tl.get("springboard", {}), spring),
            ):
                for t, v in src.items():
                    dst[t] = dst.get(t, 0) + int(v)
            blank += int(tl.get("blank_acts", 0))
        dil_raw = c.get("v64_dilemmas_json")
        if dil_raw:
            dil = json.loads(dil_raw)
            for bucket, dst in (("tile_effects", tile_eff), ("internal", internal)):
                for k, br in dil.get(bucket, {}).items():
                    sub = dst.setdefault(k, {})
                    for b, v in br.items():
                        sub[b] = sub.get(b, 0) + int(v)
        patron_r1 += int(c.get("sum_patron_rank1_reves_dismantled") or 0)
    tiles: dict[str, dict[str, Any]] = {}
    for t in CANONICAL_30_TILES:
        p = present.get(t, 0)
        if p <= 0:
            continue
        r_t = rooted.get(t, 0)
        tiles[t] = {
            "present_games": p,
            "constructions_per_game": round(built.get(t, 0) / p, 4),
            "activations_per_game": round(act_ref.get(t, 0) / p, 4),
            "activations_per_construction": round(act_ref.get(t, 0) / built[t], 4) if built.get(t) else None,
            "repousse_rate": round(r_t / p, 4),
            "springboard_share_of_repousse": round(spring.get(t, 0) / r_t, 4) if r_t else None,
            "springboard_per_game": round(spring.get(t, 0) / p, 4),
        }
    effects: dict[str, dict[str, Any]] = {}
    for k, br in tile_eff.items():
        tot = sum(br.values())
        if tot <= 0:
            continue
        top_b, top_n = max(br.items(), key=lambda kv: kv[1])
        effects[k] = {
            "tile": _tile_of_effect(k),
            "n": tot,
            "branches": {b: round(v / tot, 4) for b, v in sorted(br.items(), key=lambda kv: -kv[1])},
            "top_branch": top_b,
            "top_share": round(top_n / tot, 4),
            "false_dilemma_gt90": bool(top_n / tot > 0.90 and tot >= 50),
        }
    internal_out: dict[str, dict[str, Any]] = {}
    for k, br in internal.items():
        tot = sum(br.values())
        if tot <= 0:
            continue
        top_b, top_n = max(br.items(), key=lambda kv: kv[1])
        internal_out[k] = {
            "n": tot,
            "branches": {b: round(v / tot, 4) for b, v in sorted(br.items(), key=lambda kv: -kv[1])},
            "top_share": round(top_n / tot, 4),
        }
    return {
        "n_reference_games": n_ref_games,
        "blank_tile_activations": blank,
        "patron_rank1_reves_dismantled": patron_r1,
        "reference_profile": variant_profile(sd, next(iter(sd.ratios), "")),
        "tiles": tiles,
        "tile_effect_choices": effects,
        "internal_choices": internal_out,
    }


# ---------------------------------------------------------------------------
# Synthèse par tuile
# ---------------------------------------------------------------------------


def tile_cards(
    s01: Mapping[str, Any],
    e_neu: Mapping[str, Any],
    e_act: Mapping[str, Any],
    mot: Mapping[str, Any],
    life: Mapping[str, Any],
    v70: Mapping[str, Any] | None,
) -> dict[str, dict[str, Any]]:
    canon = load_tile_canon_metadata()["tuiles_ciblees"]
    cards: dict[str, dict[str, Any]] = {}
    for t in CANONICAL_30_TILES:
        meta = canon[t]
        partner: dict[str, Any] = {}
        for bg, ed in (("neutre", e_neu), ("actif", e_act)):
            for ek, e in ed.get("edges", {}).items():
                if t in (e.get("slot_a"), e.get("slot_b")) and "i_2x2" in e:
                    other = e["slot_b"] if t == e["slot_a"] else e["slot_a"]
                    partner[bg] = {"edge": ek, "partner": other, **e["i_2x2"]}
        motors = [m for m, r in mot.get("motors", {}).items() if t in r.get("slots", [])]
        v70_rec = (v70 or {}).get(t)
        cards[t] = {
            "nom": meta.get("tuile_plateau", {}).get("nom_court", t),
            "peuple": meta.get("origine"),
            "voisin": meta.get("voisin"),
            "roles": meta.get("roles_portes", []),
            "twist": meta.get("twist_niveau"),
            "nature": meta.get("nature"),
            "s01": s01.get("tiles", {}).get(t),
            "lisiere": partner,
            "moteurs": motors,
            "cycle": life.get("tiles", {}).get(t),
            "v70_ref": v70_rec,
        }
    return cards


def load_v70_reference() -> dict[str, Any] | None:
    p = ROOT / "docs" / "digests" / "digest_audit_equilibrage_local_v7_0__02_solo_et_loo_30_tuiles.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    sve = d.get("modular_study", {}).get("solo_vs_ecosystem", {})
    return {
        t: {"delta_solo": r.get("delta_solo"), "delta_eco": r.get("delta_eco"), "l_syn": r.get("levier_synergique")}
        for t, r in sve.items()
    }


def _pts(x: float | None) -> str:
    return "—" if x is None else f"{x * 100:+.2f}"


def _ci(ci: Sequence[float | None]) -> str:
    lo, hi = ci
    if lo is None or hi is None:
        return "—"
    return f"[{lo * 100:+.1f} ; {hi * 100:+.1f}]"


def render_markdown(res: Mapping[str, Any]) -> str:
    L: list[str] = []
    L.append("# Annexe chiffrée — Campagne 2/3 « Radiographie des 30 tuiles v7.0 face au Cœur v7.4 »")
    L.append("")
    L.append(
        "Généré par `scripts/analyse_campagne_2_tuiles_v7_4.py` à partir des archives `cells.parquet` des 5 étapes. "
        "Unités : points de pourcentage de forêt survivante (ratio d'arbres × 100). IC95 groupés par assise (CR1), "
        "parties appariées CRN. `p-Holm` : Holm-Bonferroni sur 30 tuiles (ou 15 lisières / moteurs). "
        "`q-BH` : Benjamini-Hochberg (indicateurs secondaires)."
    )
    s01 = res["stage01"]
    L.append("")
    L.append("## 1. Apport individuel des 30 tuiles (étape 01)")
    b = s01["baselines"]
    L.append("")
    L.append(
        f"Références : tout à blanc = {b['ALL_NEUTRE']['mean_ratio']} (CVaR20 {b['ALL_NEUTRE']['cvar20']}, "
        f"T8 {b['ALL_NEUTRE']['pct_t8']} % / Sommeil {b['ALL_NEUTRE']['pct_sommeil']} % / Éveil {b['ALL_NEUTRE']['pct_eveil']} %) ; "
        f"tout actif = {b['ALL_ACTIVE']['mean_ratio']} (CVaR20 {b['ALL_ACTIVE']['cvar20']}, "
        f"T8 {b['ALL_ACTIVE']['pct_t8']} % / Sommeil {b['ALL_ACTIVE']['pct_sommeil']} % / Éveil {b['ALL_ACTIVE']['pct_eveil']} %)."
    )
    L.append("")
    L.append("| Tuile | Δ solo | IC95 | p-Holm | Δ éco | IC95 | p-Holm | L_syn | IC95 | p-Holm | n assises |")
    L.append("|---|---:|---|---:|---:|---|---:|---:|---|---:|---:|")
    tiles = s01["tiles"]
    for t in sorted(tiles, key=lambda k: -(tiles[k]["eco"]["delta"] or 0.0)):
        r = tiles[t]
        L.append(
            f"| `{t}` | {_pts(r['solo']['delta'])} | {_ci(r['solo']['ci95'])} | {r['solo'].get('p_holm')} | "
            f"{_pts(r['eco']['delta'])} | {_ci(r['eco']['ci95'])} | {r['eco'].get('p_holm')} | "
            f"{_pts(r['l_syn']['delta'])} | {_ci(r['l_syn']['ci95'])} | {r['l_syn'].get('p_holm')} | {r['solo']['n_assises']} |"
        )
    L.append("")
    L.append("### 1.b Effets sur la CVaR 20 % et sur la part des fins (retrait écosystème : tout actif − LOO)")
    L.append("")
    L.append("| Tuile | Δ CVaR20 solo | Δ CVaR20 éco | IC95 éco | q-BH | Δ T8 (pts) | Δ Sommeil (pts) | Δ Éveil (pts) |")
    L.append("|---|---:|---:|---|---:|---:|---:|---:|")
    for t in CANONICAL_30_TILES:
        if t not in tiles:
            continue
        r = tiles[t]
        ee = r["ends_eco"]

        def _e(k: str, ee: Mapping[str, Any] = ee) -> str:
            star = " *" if (ee[k].get("q_bh") is not None and ee[k]["q_bh"] < 0.05) else ""
            return f"{ee[k]['delta_pts']:+.2f}{star}"

        L.append(
            f"| `{t}` | {_pts(r['cvar_solo']['delta'])} | {_pts(r['cvar_eco']['delta'])} | {_ci(r['cvar_eco']['ci95'])} | "
            f"{r['cvar_eco'].get('q_bh')} | {_e('t8')} | {_e('sommeil')} | {_e('eveil')} |"
        )
    L.append("")
    L.append("`*` : q-BH < 0,05 sur les 90 tests de parts de fin.")
    for key, title in (("edges_neutre", "fond neutre (étape 02)"), ("edges_actif", "fond tout actif (étape 03)")):
        L.append("")
        L.append(f"## 2. Duos de lisière 2×2 — {title}")
        L.append("")
        L.append("| Lisière | Duo | I_2x2 | IC95 | p-Holm | effet A | effet B | duo vs aucun |")
        L.append("|---|---|---:|---|---:|---:|---:|---:|")
        for ek, e in res[key]["edges"].items():
            if "i_2x2" not in e:
                L.append(f"| `{ek}` | {e['slot_a']}+{e['slot_b']} | manquant {e.get('missing')} | | | | | |")
                continue
            L.append(
                f"| `{ek}` | `{e['slot_a']}`+`{e['slot_b']}` | {_pts(e['i_2x2']['delta'])} | {_ci(e['i_2x2']['ci95'])} | "
                f"{e['i_2x2'].get('p_holm')} | {_pts(e['effect_a']['delta'])} | {_pts(e['effect_b']['delta'])} | "
                f"{_pts(e['duo_vs_none']['delta'])} |"
            )
    L.append("")
    L.append("## 3. Moteurs (étape 04)")
    L.append("")
    L.append("| Moteur | Famille | Tuiles | Δ seul | p-Holm | Σ solos | surplus | Δ retrait | p-Holm | Σ éco | surplus | Δ CVaR retrait |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for m, r in res["motors"]["motors"].items():
        so = r.get("solo", {})
        ab = r.get("ablation", {})
        L.append(
            f"| `{m}` | {r['family']} | {' '.join(r['slots'])} | {_pts(so.get('delta'))} | {so.get('p_holm')} | "
            f"{_pts(r.get('sum_tile_solo'))} | {_pts(r.get('surplus_solo'))} | {_pts(ab.get('delta'))} | {ab.get('p_holm')} | "
            f"{_pts(r.get('sum_tile_eco'))} | {_pts(r.get('surplus_ablation'))} | {_pts(r.get('cvar_ablation', {}).get('delta'))} |"
        )
    life = res["lifecycle"]
    L.append("")
    L.append("## 4. Cycle de vie des tuiles (étape 05, B2 tout actif, double horizon)")
    L.append("")
    L.append(
        f"Parties de référence instrumentées : {life['n_reference_games']} · activations de Tuiles à blanc : "
        f"{life['blank_tile_activations']} · Rêves de rang 1 démontés par Le Patron : {life['patron_rank1_reves_dismantled']}."
    )
    L.append("")
    L.append("| Tuile | parties présente | constructions / partie | activations / partie | activations / construction | taux Repousse | part tremplin (Repousse sans activation) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for t, r in life["tiles"].items():
        L.append(
            f"| `{t}` | {r['present_games']} | {r['constructions_per_game']} | {r['activations_per_game']} | "
            f"{r['activations_per_construction']} | {r['repousse_rate']} | {r['springboard_share_of_repousse']} |"
        )
    L.append("")
    L.append("### 4.b Choix internes des effets de tuiles (B2, ≥ 2 branches distinctes proposées)")
    L.append("")
    L.append("| Effet | Tuile | n | branche dominante | part | faux dilemme (> 90 %) | répartition |")
    L.append("|---|---|---:|---|---:|---|---|")
    for k, e in sorted(life["tile_effect_choices"].items()):
        rep = ", ".join(f"{b} {v:.0%}" for b, v in list(e["branches"].items())[:4])
        L.append(
            f"| `{k}` | {e['tile']} | {e['n']} | {e['top_branch']} | {e['top_share']:.0%} | "
            f"{'OUI' if e['false_dilemma_gt90'] else ''} | {rep} |"
        )
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-id", default=None, help="Préfixe du run_id de suite (défaut : le plus récent).")
    args = ap.parse_args(argv)
    sds: dict[str, StageData] = {}
    cells_by_stage: dict[str, list[Cell]] = {}
    for st in STAGES:
        p = _find_parquet(st, args.run_id)
        print(f"[analyse] {st} <- {p.relative_to(ROOT)}")
        cells = load_cells(p)
        cells_by_stage[st] = cells
        sds[st] = StageData(cells)
    s01 = analyse_stage01(sds[STAGES[0]])
    e_neu = analyse_edges(sds[STAGES[1]], "ALL_NEUTRE")
    e_act = analyse_edges(sds[STAGES[2]], "ALL_ACTIVE")
    mot = analyse_motors(sds[STAGES[3]], s01)
    life = analyse_lifecycle(cells_by_stage[STAGES[4]], sds[STAGES[4]])
    v70 = load_v70_reference()
    res: dict[str, Any] = {
        "suite": SUITE,
        "stage01": s01,
        "edges_neutre": e_neu,
        "edges_actif": e_act,
        "motors": mot,
        "lifecycle": life,
        "v70_reference": v70,
    }
    res["cards"] = tile_cards(s01, e_neu, e_act, mot, life, v70)
    out_json = ROOT / "docs" / "rapports" / "annexe_campagne_2_tuiles_v7_4.json"
    out_md = ROOT / "docs" / "rapports" / "annexe_campagne_2_tuiles_v7_4.md"
    out_json.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    out_md.write_text(render_markdown(res), encoding="utf-8", newline="\n")
    print(f"[analyse] écrit {out_json.relative_to(ROOT)} et {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
