"""Statistiques communes des campagnes Amazonia v1.0-rc5 (100 % Python stdlib, PyPy 3.11)."""

from __future__ import annotations

import hashlib
import math
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path

ROOT_DEFAULT = Path(__file__).resolve().parent.parent


def cvar20(values: Sequence[float]) -> float:
    """Moyenne des 20 % pires valeurs (plafonne par math.ceil(0.20 * n))."""
    n = len(values)
    if n == 0:
        return 0.0
    s = sorted(float(v) for v in values)
    k = max(1, math.ceil(0.20 * n))
    return sum(s[:k]) / k


def percentile(values: Sequence[float], q: float) -> float:
    """Centile q (0 <= q <= 100) par interpolation lineaire."""
    n = len(values)
    if n == 0:
        return 0.0
    if n == 1:
        return float(values[0])
    s = sorted(float(v) for v in values)
    qc = max(0.0, min(100.0, float(q)))
    pos = (n - 1) * (qc / 100.0)
    lo = math.floor(pos)
    hi = min(n - 1, lo + 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def _betacf(a: float, b: float, x: float) -> float:
    """Fraction continue de Lentz modifiee pour la fonction beta incomplete."""
    max_iter = 200
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    """Fonction beta incomplete regularisee I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_two_sided_p(t_abs: float, df: int) -> float:
    """P-value bilaterale exacte d'une loi de Student a df degres de liberte."""
    if df <= 0:
        return 1.0
    ta = abs(float(t_abs))
    if ta <= 0.0:
        return 1.0
    x = float(df) / (float(df) + ta * ta)
    p = _betainc(0.5 * float(df), 0.5, x)
    return max(0.0, min(1.0, p))


@lru_cache(maxsize=512)
def t_crit_975(df: int) -> float:
    """Quantile t_{0.975, df} exact (IC a 95 % bilateral) par dichotomie."""
    if df <= 0:
        return 0.0
    if df == 1:
        return math.tan(math.pi * 0.475)
    lo = 1.959963984540054
    hi = 13.0 if df <= 2 else 4.5
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if student_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


@lru_cache(maxsize=1024)
def t_crit_two_sided(df: int, alpha: float) -> float:
    """Quantile bilatéral de Student : t tel que P(|T| > t) = alpha, par dichotomie."""
    if df <= 0 or not (0.0 < alpha < 1.0):
        return 0.0
    lo, hi = 0.0, 1.0
    while student_two_sided_p(hi, df) > alpha and hi < 1e6:
        hi *= 2.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if student_two_sided_p(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def cluster_stats(cluster_vals: Sequence[float]) -> tuple[float, float, float, float, float]:
    """Retourne (moyenne, SE, ci95_low, ci95_high, p_value) sur grappes independantes."""
    k = len(cluster_vals)
    if k == 0:
        return (0.0, 0.0, 0.0, 0.0, 1.0)
    vals = [float(v) for v in cluster_vals]
    # math.fsum arrondit la somme exacte : même résultat sous CPython 3.12, dont le sum() est
    # compensé, et sous PyPy 3.11, dont le sum() ne l'est pas (relecture du lot 4).
    mean = math.fsum(vals) / k
    if k == 1:
        return (mean, 0.0, mean, mean, 1.0)
    var = math.fsum((x - mean) ** 2 for x in vals) / (k - 1)
    se = math.sqrt(max(0.0, var) / k)
    df = k - 1
    half = t_crit_975(df) * se
    if se <= 1e-15:
        p_val = 0.0 if abs(mean) > 1e-15 else 1.0
    else:
        p_val = student_two_sided_p(abs(mean) / se, df)
    return (mean, se, mean - half, mean + half, p_val)


Estimate = tuple[float, float | None, float | None, float | None, float | None]


def _mean(values: Sequence[float]) -> float:
    return math.fsum(values) / len(values)


def stratified_estimate(strata: Sequence[Sequence[Sequence[float]]]) -> Estimate:
    """Poids égaux par strate puis cercle, intervalle t de Welch approximatif.

    Si chaque cercle est répliqué, le panel est fixe et la variance vient des
    scénarios indépendants de chaque cellule. Sinon, utiliser les moyennes des
    cercles indépendants par strate. Une strate isolée sans répétition ne permet
    aucune inférence. Une variance empirique totale nulle reste indéterminée.
    """
    if not strata or any(not group or any(not cell for cell in group) for group in strata):
        return 0.0, None, None, None, None
    means = [[_mean(cell) for cell in group] for group in strata]
    mean = _mean([_mean(group) for group in means])
    components: list[tuple[Sequence[float], float]] = []
    if all(len(cell) > 1 for group in strata for cell in group):
        for group in strata:
            weight = 1.0 / (len(strata) * len(group))
            components.extend((cell, weight) for cell in group)
    else:
        components = [(group, 1.0 / len(strata)) for group in means]
    variance = denominator = 0.0
    for values, weight in components:
        n = len(values)
        if n < 2:
            return mean, None, None, None, None
        m = _mean(values)
        v = weight**2 * math.fsum((x - m) ** 2 for x in values) / (n * (n - 1))
        variance += v
        denominator += v**2 / (n - 1)
    if variance <= 1e-30 or denominator == 0:
        return mean, None, None, None, None
    se = math.sqrt(variance)
    df = max(1, math.floor(variance**2 / denominator))
    half = t_crit_975(df) * se
    return mean, se, mean - half, mean + half, student_two_sided_p(abs(mean) / se, df)


def cluster_estimate(cluster_vals: Sequence[float]) -> Estimate:
    """Moyenne, erreur-type, bornes à 95 % et p bilatéral (None si non estimable)."""
    return stratified_estimate([[cluster_vals]])


def paired_delta_stats(
    deltas: Sequence[float],
) -> dict[str, float | int | list[float] | None]:
    """Écart apparié (variante - référence) sur tirages identiques : moyenne, IC 95 %, p et supériorité.

    `prob_superiority_pct` est la part des paires où la variante fait mieux (les égalités comptent 1/2).
    Avec moins de 2 paires, aucun intervalle n'est calculable : `ci95` vaut None.
    """
    n = len(deltas)
    if n == 0:
        return {
            "n_pairs": 0,
            "delta": None,
            "ci95": None,
            "p_value": None,
            "prob_superiority_pct": None,
        }
    vals = [float(d) for d in deltas]
    mean, _se, lo, hi, p_val = cluster_stats(vals)
    wins = sum(1.0 if d > 0.0 else (0.5 if d == 0.0 else 0.0) for d in vals)
    return {
        "n_pairs": n,
        "delta": mean,
        "ci95": [lo, hi] if n >= 2 else None,
        "p_value": p_val if n >= 2 else None,
        "prob_superiority_pct": 100.0 * wins / float(n),
    }


def benjamini_hochberg(p_values: Sequence[float]) -> list[float]:
    """Ajustement FDR de Benjamini-Hochberg conservant l'ordre initial."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(float(p) for p in p_values), key=lambda kv: kv[1])
    adj = [1.0] * m
    prev = 1.0
    for rank_0 in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_0]
        rank = rank_0 + 1
        q = min(prev, (p * m) / rank)
        q = max(0.0, min(1.0, q))
        adj[orig_idx] = q
        prev = q
    return adj


def empirical_bayes_shrink(
    raw_estimates: Sequence[float],
    variances: Sequence[float],
    *,
    prior_mean: float = 0.0,
) -> list[float]:
    """Reduction bayesienne empirique (James-Stein / DerSimonian-Laird) vers prior_mean."""
    m = len(raw_estimates)
    if m == 0:
        return []
    if len(variances) != m:
        raise ValueError("raw_estimates et variances doivent avoir la meme longueur.")
    ests = [float(x) for x in raw_estimates]
    vars_ = [float(v) for v in variances]
    valid_vars = [v for v in vars_ if v >= 0.0]
    mean_v = (sum(valid_vars) / len(valid_vars)) if valid_vars else 0.0
    mean_sq = sum((x - prior_mean) ** 2 for x in ests) / max(1, m)
    tau2 = max(0.0, mean_sq - mean_v)
    out: list[float] = []
    for x, v in zip(ests, vars_, strict=True):
        if v <= 0.0:
            w = 1.0 if tau2 > 0.0 and v == 0.0 else 0.0
        else:
            w = tau2 / (tau2 + v) if (tau2 + v) > 0.0 else 0.0
        out.append(prior_mean + w * (x - prior_mean))
    return out


def compute_engine_bots_sha256(root: Path | None = None) -> str:
    """Empreinte SHA-256 determinee de engine/*.py + bots/*.py + contracts/tiles_v1_0_rc1.json."""
    base = ROOT_DEFAULT if root is None else Path(root)
    rel_paths: list[Path] = []
    for sub in ("engine", "bots"):
        sub_dir = base / sub
        if sub_dir.is_dir():
            rel_paths.extend(sorted(p for p in sub_dir.glob("*.py") if p.is_file()))
    ssot = base / "contracts" / "tiles_v1_0_rc1.json"
    if ssot.is_file():
        rel_paths.append(ssot)
    h = hashlib.sha256()
    for p in rel_paths:
        rel = p.relative_to(base).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


__all__ = [
    "Estimate",
    "benjamini_hochberg",
    "cluster_estimate",
    "cluster_stats",
    "compute_engine_bots_sha256",
    "cvar20",
    "empirical_bayes_shrink",
    "paired_delta_stats",
    "percentile",
    "stratified_estimate",
    "student_two_sided_p",
    "t_crit_975",
    "t_crit_two_sided",
]
