"""Lecture typée du `FactJournal`, parseur `parse_detail` strict, pondération 197/579 et adaptateurs P1/P2/P3.

Module strictement autonome (100 % stdlib, zéro import de `engine`, `bots` ou `campaigns`).
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, permutations
from typing import Any, TypeGuard

from analysis.lecteurs_v1.common_hygiene import (
    PRESAGES_9,
    PRESAGES_EVEIL,
    PRESAGES_SOMMEIL,
    budget_b6,
    famille_de_bot,
)

# --- Catalogue autonome des 6 Peuples, 30 Tuiles dirigées et 197 cercles ---

UNIVERSAL_ORDER: tuple[str, ...] = (
    "MAMMIFERES",
    "REPTILES",
    "OISEAUX",
    "HUMAINS",
    "ENTITES",
    "INSECTES",
)
UNIVERSAL_RANK: dict[str, int] = {p: i for i, p in enumerate(UNIVERSAL_ORDER)}
SHORT_CODE_BY_PEUPLE: dict[str, str] = {
    "MAMMIFERES": "M",
    "REPTILES": "R",
    "OISEAUX": "O",
    "HUMAINS": "H",
    "ENTITES": "E",
    "INSECTES": "I",
}
PEUPLE_BY_SHORT_CODE: dict[str, str] = {v: k for k, v in SHORT_CODE_BY_PEUPLE.items()}

_LIENS_30_CODES: tuple[str, ...] = (
    "RM", "MR", "MO", "OM", "OR", "RO", "MH", "ME", "RH", "RE",
    "OH", "OE", "MI", "RI", "OI", "IM", "IR", "IO", "IH", "IE",
    "HM", "HR", "HO", "HE", "HI", "EM", "ER", "EO", "EH", "EI",
)
TILE_LINKS_30: dict[str, tuple[str, str]] = {
    f"#{i:02d}": (PEUPLE_BY_SHORT_CODE[code[0]], PEUPLE_BY_SHORT_CODE[code[1]])
    for i, code in enumerate(_LIENS_30_CODES, start=1)
}
ALL_TILE_IDS_30: tuple[str, ...] = tuple(f"#{i:02d}" for i in range(1, 31))
FRONTIER_TO_TILE: dict[tuple[str, str], str] = {
    pair: tid for tid, pair in TILE_LINKS_30.items()
}


def tile_family(tile_id: str) -> str:
    n = int(tile_id[1:])
    if 1 <= n <= 15:
        return "GARDIEN"
    if 16 <= n <= 20:
        return "NID"
    if 21 <= n <= 30:
        return "REVE"
    raise ValueError(f"Tuile hors #01..#30 : {tile_id!r}")


def tile_base_repousse(tile_id: str) -> int:
    return 2 if tile_family(tile_id) == "NID" else 1


def active_tiles_for_peuples(peuples: Sequence[str]) -> tuple[str, ...]:
    n = len(peuples)
    out: list[str] = []
    for i in range(n):
        a = peuples[i]
        b = peuples[(i + 1) % n]
        out.append(FRONTIER_TO_TILE[(a, b)])
        out.append(FRONTIER_TO_TILE[(b, a)])
    return tuple(sorted(out, key=lambda t: int(t[1:])))


def _canon_dihedral_key(peuples: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
    n = len(peuples)
    best_rk: tuple[int, ...] | None = None
    best_seq: tuple[str, ...] | None = None
    for seq in (peuples, tuple(reversed(peuples))):
        for shift in range(n):
            rot = seq[shift:] + seq[:shift]
            rk = tuple(UNIVERSAL_RANK[p] for p in rot)
            if best_rk is None or rk < best_rk:
                best_rk = rk
                best_seq = rot
    assert best_seq is not None
    short = "".join(SHORT_CODE_BY_PEUPLE[p] for p in best_seq)
    return (f"N{n}-{short}", best_seq)


@dataclass(frozen=True, slots=True)
class CercleSpec:
    circle_id: int
    n_players: int
    key: str
    peuples: tuple[str, ...]
    active_tiles: tuple[str, ...]
    eligible_presages: tuple[str, ...]

    @property
    def k_elig(self) -> int:
        return len(self.eligible_presages)


def _build_cercles_197() -> tuple[CercleSpec, ...]:
    out: list[CercleSpec] = []
    cid = 1
    pres_set = set(PRESAGES_9)
    for n in (3, 4, 5, 6):
        seen: set[str] = set()
        for subset in combinations(UNIVERSAL_ORDER, n):
            first = subset[0]
            for tail in permutations(subset[1:]):
                key, seq = _canon_dihedral_key((first, *tail))
                if key in seen:
                    continue
                seen.add(key)
                acts = active_tiles_for_peuples(seq)
                elig = tuple(t for t in acts if t in pres_set)
                out.append(
                    CercleSpec(
                        circle_id=cid,
                        n_players=n,
                        key=key,
                        peuples=seq,
                        active_tiles=acts,
                        eligible_presages=elig,
                    )
                )
                cid += 1
    return tuple(out)


CERCLES_197: tuple[CercleSpec, ...] = _build_cercles_197()
CERCLE_BY_ID: dict[int, CercleSpec] = {c.circle_id: c for c in CERCLES_197}
CERCLE_BY_KEY: dict[str, CercleSpec] = {c.key: c for c in CERCLES_197}


def build_forced_starts_for_difficulty(difficulty: str = "NORMAL") -> tuple[dict[str, Any], ...]:
    """Construit les 579 départs à Présage forcé pour une difficulté donnée."""
    out: list[dict[str, Any]] = []
    for c in CERCLES_197:
        cards: tuple[str | None, ...] = c.eligible_presages if c.eligible_presages else (None,)
        w = 1.0 / max(1, c.k_elig)
        for pid in cards:
            out.append(
                {
                    "circle_id": c.circle_id,
                    "circle_key": c.key,
                    "n_players": c.n_players,
                    "peuples": c.peuples,
                    "active_tiles": c.active_tiles,
                    "difficulty": difficulty,
                    "presage_id": pid,
                    "k_elig": c.k_elig,
                    "weight": w,
                }
            )
    return tuple(out)


# --- Parseur strict `parse_detail` sans devinette ---

_JETON_RE = re.compile(r"^(\d+):([A-Z]+):(ABATTEUSE|BULLDOZER)$")


class DetailParseError(ValueError):
    """Levée sur une chaîne `detail` non conforme au contrat clé=valeur séparé par `;`."""


def parse_detail(detail: str) -> dict[str, str]:
    """Parse strictement une chaîne `k1=v1;k2=v2` sans devinette ni doublon toléré."""
    if not isinstance(detail, str):
        raise DetailParseError(f"detail non textuel : {detail!r}")
    if detail == "":
        return {}
    out: dict[str, str] = {}
    for idx, seg in enumerate(detail.split(";")):
        if seg == "":
            raise DetailParseError(f"Segment vide à l'index {idx} dans detail={detail!r}")
        if "=" not in seg:
            raise DetailParseError(f"Séparateur '=' absent dans {seg!r} (detail={detail!r})")
        key, val = seg.split("=", 1)
        if not key:
            raise DetailParseError(f"Clé vide dans {seg!r} (detail={detail!r})")
        if any(ch.isspace() for ch in key):
            raise DetailParseError(f"Espace interdit dans la clé {key!r} (detail={detail!r})")
        if key in out:
            raise DetailParseError(f"Clé dupliquée {key!r} dans detail={detail!r}")
        out[key] = val
    return out


def parse_detail_safe(detail: str) -> tuple[dict[str, str], tuple[str, ...]]:
    """Variante tolérante pour l'isolation d'anomalies : marque `'ND'` toute clé ambiguë."""
    if not isinstance(detail, str):
        return ({}, ("detail_non_textuel",))
    if detail == "":
        return ({}, ())
    out: dict[str, str] = {}
    dups: set[str] = set()
    errs: list[str] = []
    for idx, seg in enumerate(detail.split(";")):
        if seg == "":
            errs.append(f"segment_vide:{idx}")
            continue
        if "=" not in seg:
            errs.append(f"sans_egal:{seg}")
            continue
        key, val = seg.split("=", 1)
        if not key or any(ch.isspace() for ch in key):
            errs.append(f"cle_invalide:{key!r}")
            continue
        if key in out or key in dups:
            dups.add(key)
            out[key] = "ND"
            errs.append(f"cle_dupliquee:{key}")
            continue
        out[key] = val
    return (out, tuple(errs))


def parse_jeton_id(jeton: str | None, n_players: int | None = None) -> tuple[int, str, str] | None:
    """Valide strictement `<secteur_seat>:<PEUPLE>:<ABATTEUSE|BULLDOZER>`."""
    if not jeton:
        return None
    m = _JETON_RE.match(jeton)
    if m is None:
        return None
    seat = int(m.group(1))
    peuple = m.group(2)
    mtype = m.group(3)
    if peuple not in UNIVERSAL_RANK:
        return None
    if n_players is not None and not (0 <= seat < n_players):
        return None
    return (seat, peuple, mtype)


def _is_strict_int(val: Any) -> TypeGuard[int]:
    return isinstance(val, int) and not isinstance(val, bool)


def _is_strict_num(val: Any) -> TypeGuard[int | float]:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


# --- Pondération canonique ---


def canonical_weight(
    meta: Mapping[str, Any],
    *,
    plan: str = "force",
) -> float:
    """Poids canonique d'une partie dans son plan (`naturel` = 1.0, `force` = 1/max(1, K_elig))."""
    norm = plan.strip().lower()
    if norm in ("naturel", "natural", "natural_394", "natural_197"):
        return 1.0
    active_tiles = meta.get("active_tiles") or ()
    pres_set = set(PRESAGES_9)
    k_elig = sum(1 for tid in active_tiles if tid in pres_set)
    return 1.0 / max(1, k_elig)


def canonical_cell_key(j: Mapping[str, Any], *, plan: str = "force") -> tuple[Any, ...]:
    meta = j.get("meta") or {}
    return (
        plan,
        meta.get("circle_id"),
        tuple(meta.get("peuples") or j.get("peuples") or ()),
        meta.get("n_players"),
        meta.get("difficulty") or j.get("difficulty"),
        tuple(sorted((meta.get("active_tiles") or ()), key=lambda t: int(t[1:]) if t.startswith("#") else 999)),
        meta.get("presage_id"),
        meta.get("presage_famille"),
        meta.get("presage_seuil_initial"),
        meta.get("scenario_seed"),
        meta.get("bot_seed"),
        meta.get("agent_kind"),
        meta.get("convention_entraide"),
        tuple(meta.get("agents_par_siege") or ()),
        tuple(meta.get("conventions_par_siege") or ()),
    )


def depart_key(j: Mapping[str, Any]) -> tuple[Any, ...]:
    meta = j.get("meta") or {}
    return (
        meta.get("circle_id"),
        meta.get("difficulty") or j.get("difficulty"),
        meta.get("presage_id"),
    )


def canonical_json_key(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


# --- Modèle typé & validation comptable d'un FactJournal ---


def palets_init_par_secteur(meta: Mapping[str, Any] | None) -> int:
    """Retourne le stock initial d'Arbres par secteur consigné dans `meta` (11 par défaut)."""
    if isinstance(meta, Mapping):
        val = meta.get("arbres_init_par_secteur")
        if _is_strict_int(val) and 5 <= int(val) <= 20:
            return int(val)
    return 11


@dataclass(frozen=True, slots=True)
class ValidationReport:
    ok_contrat: bool
    ok_comptable: bool
    ok_tours: bool
    ok_fin: bool
    ok_details: bool
    score_certifiable: bool
    tour_fiable: bool
    anomalies: tuple[str, ...] = ()
    detail_errors: tuple[str, ...] = ()
    ratio_exact: float | None = None
    ratio_ecart: float | None = None


@dataclass(frozen=True, slots=True)
class TypedJournal:
    raw: Mapping[str, Any]
    plan: str
    profil: str
    meta: Mapping[str, Any]
    operations: tuple[Mapping[str, Any], ...]
    decisions: tuple[Mapping[str, Any], ...]
    summaries: tuple[Mapping[str, Any], ...]
    turns: tuple[Mapping[str, Any], ...]
    result: Mapping[str, Any] | None
    projected_t7: Mapping[str, Any] | None
    validation: ValidationReport
    weight: float
    parsed_details: tuple[dict[str, str], ...] = field(default_factory=tuple)

    @property
    def palets_par_secteur(self) -> int:
        return palets_init_par_secteur(self.meta)

    @property
    def n_players(self) -> int:
        val = self.meta.get("n_players")
        if _is_strict_int(val):
            return int(val)
        return len(self.meta.get("peuples") or self.raw.get("peuples") or ())

    @property
    def difficulty(self) -> str:
        return str(self.meta.get("difficulty") or self.raw.get("difficulty") or "ND")

    @property
    def circle_id(self) -> int | None:
        val = self.meta.get("circle_id")
        return int(val) if _is_strict_int(val) else None

    @property
    def presage_id(self) -> str | None:
        val = self.meta.get("presage_id")
        return None if val is None else str(val)

    @property
    def presage_famille(self) -> str | None:
        val = self.meta.get("presage_famille")
        return None if val is None else str(val)

    @property
    def scenario_seed(self) -> int | None:
        val = self.meta.get("scenario_seed")
        return int(val) if _is_strict_int(val) else None

    @property
    def bot_seed(self) -> int | None:
        val = self.meta.get("bot_seed")
        return int(val) if _is_strict_int(val) else None

    @property
    def agent_kind(self) -> str:
        val = self.meta.get("agent_kind")
        return str(val) if val else self.profil

    @property
    def famille(self) -> str:
        return famille_de_bot(self.agent_kind)

    @property
    def b6_budget(self) -> str | None:
        return budget_b6(self.agent_kind)

    @property
    def ref_dict(self) -> dict[str, Any]:
        return {
            "circle_id": self.circle_id,
            "circle_key": self.meta.get("circle_key"),
            "n_players": self.n_players,
            "peuples": list(self.meta.get("peuples") or self.raw.get("peuples") or ()),
            "difficulty": self.difficulty,
            "presage_id": self.presage_id,
            "scenario_seed": self.scenario_seed,
            "bot_seed": self.bot_seed,
            "agent_kind": self.agent_kind,
            "convention_entraide": self.meta.get("convention_entraide"),
        }


def validate_fact_journal(
    raw: Mapping[str, Any],
    *,
    strict_details: bool = False,
) -> tuple[ValidationReport, tuple[dict[str, str], ...]]:
    """Contrôle indépendamment contrat, comptabilité, tours, fin et chaînes `detail`."""
    anomalies: list[str] = []
    detail_errors: list[str] = []
    ok_contrat = True
    ok_comptable = True
    ok_tours = True
    ok_fin = True
    ok_details = True

    raw_meta = raw.get("meta")
    meta: Mapping[str, Any] = raw_meta if isinstance(raw_meta, Mapping) else {}
    peuples = tuple(meta.get("peuples") or raw.get("peuples") or ())
    n = len(peuples)
    if not (3 <= n <= 6) or len(set(peuples)) != n:
        ok_contrat = False
        anomalies.append(f"depart_peuples_invalides:n={n}")
    elif any(p not in UNIVERSAL_RANK for p in peuples):
        ok_contrat = False
        anomalies.append("depart_peuple_inconnu")

    active_tiles = tuple(meta.get("active_tiles") or ())
    if active_tiles and len(active_tiles) != 2 * n:
        ok_contrat = False
        anomalies.append(f"active_tiles_longueur:{len(active_tiles)}!={2 * n}")

    res = raw.get("result")
    ratio_exact: float | None = None
    ratio_ecart: float | None = None
    tour_fiable = False
    score_certifiable = False
    t_fin: int | None = None
    p_secteur = palets_init_par_secteur(meta)

    if not isinstance(res, Mapping):
        ok_contrat = False
        ok_comptable = False
        ok_fin = False
        anomalies.append("result_absent")
    else:
        raw_t = res.get("tour_fin")
        if _is_strict_int(raw_t) and 1 <= int(raw_t) <= 7:
            t_fin = int(raw_t)
            tour_fiable = True
        else:
            ok_contrat = False
            ok_fin = False
            anomalies.append(f"tour_fin_invalide:{raw_t!r}")

        a_av = res.get("arbres_avant_repousse_par_secteur")
        s_av = res.get("souches_avant_repousse_par_secteur")
        b_rep = res.get("symboles_repousse")
        c_eff = res.get("conversions_effectives")
        y_fin = res.get("score_final")
        r_fin = res.get("ratio_score")
        m_stock = p_secteur * n

        req_ints = (
            isinstance(a_av, (list, tuple))
            and len(a_av) == n
            and all(_is_strict_int(x) for x in a_av)
            and isinstance(s_av, (list, tuple))
            and len(s_av) == n
            and all(_is_strict_int(x) for x in s_av)
            and _is_strict_int(b_rep)
            and _is_strict_int(c_eff)
            and _is_strict_int(y_fin)
        )
        if not req_ints:
            ok_comptable = False
            anomalies.append("result_champs_non_entiers")
        else:
            assert isinstance(a_av, (list, tuple)) and isinstance(s_av, (list, tuple))
            assert _is_strict_int(b_rep) and _is_strict_int(c_eff) and _is_strict_int(y_fin)
            a_sum = sum(int(x) for x in a_av)
            s_sum = sum(int(x) for x in s_av)
            b_i = b_rep
            c_i = c_eff
            y_i = y_fin
            if any(int(x) < 0 for x in a_av) or any(int(x) < 0 for x in s_av):
                ok_comptable = False
                anomalies.append("palets_negatifs")
            if any(int(a_av[i]) + int(s_av[i]) > p_secteur for i in range(n)):
                ok_comptable = False
                anomalies.append(f"palets_depassent_{p_secteur}")
            if b_i < 0:
                ok_comptable = False
                anomalies.append(f"symboles_negatifs:{b_i}")
            if c_i != min(b_i, s_sum):
                ok_comptable = False
                anomalies.append(f"conversions_discordantes:{c_i}!=min({b_i},{s_sum})")
            if y_i != a_sum + c_i or not (0 <= y_i <= m_stock):
                ok_comptable = False
                anomalies.append(f"score_discordant:{y_i}!={a_sum}+{c_i}")
            else:
                score_certifiable = ok_comptable
            if m_stock > 0:
                ratio_exact = float(Fraction(y_i, m_stock))
                if _is_strict_num(r_fin):
                    ratio_ecart = abs(float(r_fin) - ratio_exact)

        outcome = res.get("outcome")
        proj = raw.get("projected_t7")
        pres_id = meta.get("presage_id")
        pres_fam = meta.get("presage_famille")
        if t_fin is not None:
            if outcome == "DECOMPTE_FINAL" and t_fin != 7:
                ok_fin = False
                anomalies.append(f"decompte_final_avant_t7:T={t_fin}")
            if outcome in ("TRIOMPHE_EVEIL", "TRIOMPHE_SOMMEIL"):
                if t_fin == 7:
                    ok_fin = False
                    anomalies.append("triomphe_etiquete_t7")
                expected_fam = "EVEIL" if outcome == "TRIOMPHE_EVEIL" else "SOMMEIL"
                if meta.get("mini_plateau") is True:
                    # Mini-plateau des fins anticipées : pas de Présage ; la zone B et la zone de la fin sont pleines
                    nom_zone = "zone_eveil" if expected_fam == "EVEIL" else "zone_sommeil"
                    tours_mp = raw.get("turns")
                    fins_mp: Any = None
                    if isinstance(tours_mp, (list, tuple)):
                        for t_mp in reversed(tours_mp):
                            if isinstance(t_mp, Mapping) and isinstance(t_mp.get("fins"), Mapping):
                                fins_mp = t_mp["fins"]
                                break
                    if (
                        not isinstance(fins_mp, Mapping)
                        or not meta.get(nom_zone)
                        or fins_mp.get("zone_b") != meta.get("zone_b")
                        or fins_mp.get(nom_zone) != meta.get(nom_zone)
                    ):
                        ok_fin = False
                        anomalies.append(f"triomphe_incompatible_mini_plateau:{outcome}")
                elif pres_id is None or (pres_fam is not None and pres_fam != expected_fam):
                    ok_fin = False
                    anomalies.append(f"triomphe_incompatible_presage:{outcome}:{pres_fam}")
            if (
                t_fin < 7
                and outcome in ("TRIOMPHE_EVEIL", "TRIOMPHE_SOMMEIL")
                and isinstance(proj, Mapping)
            ):
                yt7 = proj.get("score_final_t7")
                if not _is_strict_int(yt7) or not (0 <= int(yt7) <= m_stock):
                    anomalies.append(f"projection_t7_invalide:{yt7!r}")
                # Note : absence de projection isolée sans rejeter la fin officielle

    # Tours
    turns = raw.get("turns") or []
    if not isinstance(turns, (list, tuple)):
        ok_tours = False
        anomalies.append("turns_non_liste")
    elif t_fin is not None and turns:
        tour_nums = [int(t["tour"]) for t in turns if isinstance(t, Mapping) and _is_strict_int(t.get("tour"))]
        if tour_nums != list(range(1, t_fin + 1)):
            ok_tours = False
            anomalies.append(f"suite_tours_incomplete:{tour_nums}!=1..{t_fin}")
        prev_trees: list[int] | None = None
        for t_obj in turns:
            if not isinstance(t_obj, Mapping):
                ok_tours = False
                anomalies.append("turn_non_dict")
                continue
            a_t = t_obj.get("arbres_par_secteur")
            s_t = t_obj.get("souches_par_secteur")
            r_t = t_obj.get("secteurs_rases")
            if (
                not isinstance(a_t, (list, tuple))
                or not isinstance(s_t, (list, tuple))
                or len(a_t) != n
                or len(s_t) != n
            ):
                ok_tours = False
                anomalies.append("turn_vecteurs_longueur")
                continue
            for i in range(n):
                if not (_is_strict_int(a_t[i]) and _is_strict_int(s_t[i])):
                    ok_tours = False
                    anomalies.append("turn_valeurs_non_entieres")
                    break
                ai, si = int(a_t[i]), int(s_t[i])
                if ai < 0 or si < 0 or ai + si > p_secteur:
                    ok_tours = False
                    anomalies.append(f"turn_palets_hors_bornes:T={t_obj.get('tour')}:s={i}")
                if (
                    isinstance(r_t, (list, tuple))
                    and len(r_t) == n
                    and bool(r_t[i]) != (ai == 0 and si == 0)
                ):
                    ok_tours = False
                    anomalies.append(f"turn_rase_discordant:T={t_obj.get('tour')}:s={i}")
            if prev_trees is not None and any(int(a_t[i]) > prev_trees[i] for i in range(n)):
                ok_tours = False
                anomalies.append(f"arbres_en_hausse:T={t_obj.get('tour')}")
            prev_trees = [int(x) for x in a_t]

        if isinstance(res, Mapping) and ok_tours:
            last_t = turns[-1]
            a_av = res.get("arbres_avant_repousse_par_secteur")
            s_av = res.get("souches_avant_repousse_par_secteur")
            if list(last_t.get("arbres_par_secteur") or ()) != list(a_av or ()):
                ok_tours = False
                anomalies.append("dernier_tour_arbres_different_avant_repousse")
            if list(last_t.get("souches_par_secteur") or ()) != list(s_av or ()):
                ok_tours = False
                anomalies.append("dernier_tour_souches_different_avant_repousse")

    # Décisions
    for d_idx, dec in enumerate(raw.get("decisions") or ()):
        if not isinstance(dec, Mapping):
            ok_contrat = False
            anomalies.append(f"decision_non_dict:{d_idx}")
            continue
        nb_opt = dec.get("nb_options_legales")
        if not _is_strict_int(nb_opt) or int(nb_opt) < 2:
            ok_contrat = False
            anomalies.append(f"decision_nb_options_invalide:{d_idx}:{nb_opt!r}")

    # Opérations & parse_detail strict
    parsed_list: list[dict[str, str]] = []
    for o_idx, op in enumerate(raw.get("operations") or ()):
        if not isinstance(op, Mapping):
            ok_contrat = False
            anomalies.append(f"operation_non_dict:{o_idx}")
            parsed_list.append({})
            continue
        col_val = op.get("col")
        if not _is_strict_int(col_val) or not (0 <= int(col_val) <= 6):
            ok_contrat = False
            anomalies.append(f"operation_col_invalide:{o_idx}:{col_val!r}")
        det_raw = op.get("detail", "")
        if strict_details:
            parsed_list.append(parse_detail(str(det_raw)))
        else:
            p_map, errs = parse_detail_safe(str(det_raw))
            parsed_list.append(p_map)
            if errs:
                ok_details = False
                for e in errs:
                    detail_errors.append(f"op[{o_idx}].{op.get('action')}:{e}")

    report = ValidationReport(
        ok_contrat=ok_contrat,
        ok_comptable=ok_comptable,
        ok_tours=ok_tours,
        ok_fin=ok_fin,
        ok_details=ok_details,
        score_certifiable=score_certifiable,
        tour_fiable=tour_fiable,
        anomalies=tuple(anomalies),
        detail_errors=tuple(detail_errors),
        ratio_exact=ratio_exact,
        ratio_ecart=ratio_ecart,
    )
    return (report, tuple(parsed_list))


def load_typed_journal(
    raw: Mapping[str, Any],
    *,
    plan: str = "force",
    profil: str | None = None,
    strict_details: bool = False,
) -> TypedJournal:
    """Convertit un `FactJournal` JSON en `TypedJournal` validé et pondéré."""
    raw_meta = raw.get("meta")
    meta: Mapping[str, Any] = raw_meta if isinstance(raw_meta, Mapping) else {}
    eff_profil = profil or str(meta.get("agent_kind") or "AUTRE")
    val_rep, parsed = validate_fact_journal(raw, strict_details=strict_details)
    w = canonical_weight(meta, plan=plan)
    return TypedJournal(
        raw=raw,
        plan=plan,
        profil=eff_profil,
        meta=meta,
        operations=tuple(raw.get("operations") or ()),
        decisions=tuple(raw.get("decisions") or ()),
        summaries=tuple(raw.get("summaries") or ()),
        turns=tuple(raw.get("turns") or ()),
        result=raw.get("result") if isinstance(raw.get("result"), Mapping) else None,
        projected_t7=(
            raw.get("projected_t7")
            if isinstance(raw.get("projected_t7"), Mapping)
            else None
        ),
        validation=val_rep,
        weight=w,
        parsed_details=parsed,
    )


def normalize_lots_input(
    journals_or_lots: Iterable[Mapping[str, Any]] | Mapping[tuple[Any, ...], Iterable[Mapping[str, Any]]],
    *,
    default_plan: str = "force",
    strict_details: bool = False,
) -> tuple[list[TypedJournal], list[dict[str, Any]]]:
    """Normalise une liste plate de journaux ou un mapping `lots[(plan, profil)]`, en dédoublonnant."""
    raw_items: list[tuple[str, str | None, Mapping[str, Any]]] = []
    if isinstance(journals_or_lots, Mapping):
        for key, lot in journals_or_lots.items():
            if isinstance(key, tuple) and len(key) >= 2:
                plan_str = str(key[0])
                prof_str = str(key[1])
            else:
                plan_str = default_plan
                prof_str = str(key)
            for j in lot:
                raw_items.append((plan_str, prof_str, j))
    else:
        for j in journals_or_lots:
            raw_items.append((default_plan, None, j))

    by_key: dict[tuple[Any, ...], tuple[str, TypedJournal]] = {}
    out: list[TypedJournal] = []
    anomalies: list[dict[str, Any]] = []
    for plan_str, prof_str, j_raw in raw_items:
        tj = load_typed_journal(
            j_raw, plan=plan_str, profil=prof_str, strict_details=strict_details
        )
        ck = canonical_cell_key(j_raw, plan=plan_str)
        sig = canonical_json_key(dict(j_raw))
        if ck in by_key:
            prev_sig, _ = by_key[ck]
            if prev_sig == sig:
                anomalies.append(
                    {"type": "doublon_identique", "ref": tj.ref_dict}
                )
                continue
            anomalies.append(
                {"type": "conflit_cle_identique", "ref": tj.ref_dict}
            )
        else:
            by_key[ck] = (sig, tj)
        out.append(tj)
    return (out, anomalies)


def two_stage_weighted_mean(
    journals: Sequence[TypedJournal],
    value_fn: Any,
) -> float | None:
    """Agrégation canonique : bot_seed -> scenario_seed -> départ pondéré par `w = 1/max(1, K_elig)`."""
    if not journals:
        return None
    grouped: dict[tuple[Any, ...], tuple[float, dict[int | None, list[float]]]] = {}
    for tj in journals:
        v = value_fn(tj)
        if v is None:
            continue
        dk = (tj.plan, *depart_key(tj.raw))
        if dk not in grouped:
            grouped[dk] = (tj.weight, {})
        w_dep, by_seed = grouped[dk]
        by_seed.setdefault(tj.scenario_seed, []).append(float(v))
        if tj.weight > w_dep:
            grouped[dk] = (tj.weight, by_seed)
    if not grouped:
        return None
    num = 0.0
    den = 0.0
    for w_dep, by_seed in grouped.values():
        seed_means = [sum(vs) / len(vs) for vs in by_seed.values() if vs]
        if not seed_means:
            continue
        dep_mean = sum(seed_means) / len(seed_means)
        num += w_dep * dep_mean
        den += w_dep
    if den <= 0.0:
        return None
    return num / den


def split_normal_and_difficile(
    journals: Sequence[TypedJournal],
) -> tuple[list[TypedJournal], list[TypedJournal]]:
    """Sépare strictement le lot principal `NORMAL` (Départ 1-2) du lot secondaire `DIFFICILE` (Départ 2-3)."""
    normal = [tj for tj in journals if tj.difficulty == "NORMAL"]
    difficile = [tj for tj in journals if tj.difficulty == "DIFFICILE"]
    return (normal, difficile)


# --- Adaptateurs des 3 protocoles de laboratoire (P1, P2, P3) ---


@dataclass(frozen=True, slots=True)
class TrioP1:
    tile_id: str
    active: TypedJournal
    muette_connue: TypedJournal
    muette_a_l_insu: TypedJournal
    first_divergence_tour: int | None
    nid_mode: str
    aligned: bool
    motif_incomplet: str | None = None


@dataclass(frozen=True, slots=True)
class RejeuP2:
    journal_origine: TypedJournal
    decision_idx: int
    decision: Mapping[str, Any]
    branches: Mapping[str, tuple[TypedJournal, ...]]
    k_received: int
    k_retained: int
    aligned: bool
    b1_choice: Any = None
    motif_incomplet: str | None = None


@dataclass(frozen=True, slots=True)
class PaireP3:
    nom_contraste: str
    variante: TypedJournal
    reference: TypedJournal
    aligned: bool
    motif_incomplet: str | None = None


def _p1_align_key(tj: TypedJournal) -> tuple[Any, ...]:
    return (
        tj.circle_id,
        tj.difficulty,
        tj.presage_id,
        tj.scenario_seed,
        tj.bot_seed,
        tj.meta.get("agent_kind"),
    )


def adapt_p1_ablations(
    ablations: Iterable[Any],
    *,
    plan: str = "force",
    strict_details: bool = False,
) -> tuple[list[TrioP1], list[dict[str, Any]]]:
    """Adaptateur P1 : accepte `(tile_id, (j_a, j_k, j_i))` ou dicts `run_sonde_p1_trio`."""
    trios: list[TrioP1] = []
    incomplets: list[dict[str, Any]] = []
    for item in ablations:
        nid_mode = "non_applicable"
        fd_hint: int | None = None
        if isinstance(item, Mapping):
            tile_id = str(item.get("tile_id") or "")
            nid_mode = str(item.get("nid_mode") or "non_applicable")
            fd_raw = item.get("first_divergence_tour")
            fd_hint = int(fd_raw) if _is_strict_int(fd_raw) else None
            jours = item.get("journals")
            if not isinstance(jours, Mapping):
                incomplets.append({"tile_id": tile_id, "motif": "journals_manquant"})
                continue
            ja_r = jours.get("active")
            jk_r = jours.get("muette_connue")
            ji_r = jours.get("muette_a_l_insu")
        elif isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (tuple, list)):
            tile_id = str(item[0])
            if len(item[1]) != 3:
                incomplets.append({"tile_id": tile_id, "motif": "bras_manquant"})
                continue
            ja_r, jk_r, ji_r = item[1]
        else:
            incomplets.append({"tile_id": None, "motif": "format_trio_inconnu"})
            continue

        if not (isinstance(ja_r, Mapping) and isinstance(jk_r, Mapping) and isinstance(ji_r, Mapping)):
            incomplets.append({"tile_id": tile_id, "motif": "bras_manquant"})
            continue
        ja = load_typed_journal(ja_r, plan=plan, strict_details=strict_details)
        jk = load_typed_journal(jk_r, plan=plan, strict_details=strict_details)
        ji = load_typed_journal(ji_r, plan=plan, strict_details=strict_details)
        act_tiles = tuple(ja.meta.get("active_tiles") or ())
        if act_tiles and tile_id not in act_tiles:
            incomplets.append({"tile_id": tile_id, "motif": "tuile_absente_du_cercle", "ref": ja.ref_dict})
            continue
        k_a, k_k, k_i = _p1_align_key(ja), _p1_align_key(jk), _p1_align_key(ji)
        if not (k_a == k_k == k_i):
            incomplets.append(
                {
                    "tile_id": tile_id,
                    "motif": "trio_non_aligne",
                    "cles": [list(k_a), list(k_k), list(k_i)],
                }
            )
            continue
        if fd_hint is None:
            raw_fd = ji.meta.get("first_divergence_tour")
            fd_hint = int(raw_fd) if _is_strict_int(raw_fd) else None
        trios.append(
            TrioP1(
                tile_id=tile_id,
                active=ja,
                muette_connue=jk,
                muette_a_l_insu=ji,
                first_divergence_tour=fd_hint,
                nid_mode=nid_mode,
                aligned=True,
            )
        )
    return (trios, incomplets)


def adapt_p2_rejeux(
    rejeux: Iterable[Any],
    *,
    plan: str = "force",
    strict_details: bool = False,
) -> tuple[list[RejeuP2], list[dict[str, Any]]]:
    """Adaptateur P2 : aligne les `K` avenirs communs à toutes les options légales."""
    out: list[RejeuP2] = []
    incomplets: list[dict[str, Any]] = []
    for item in rejeux:
        b1_choice: Any = None
        if isinstance(item, Mapping):
            j_orig_r = item.get("journal")
            dec_idx = item.get("decision_idx")
            branches_r = item.get("branches")
            b1_choice = item.get("b1_choice")
        elif isinstance(item, tuple) and len(item) >= 3:
            j_orig_r, dec_idx, branches_r = item[0], item[1], item[2]
            if len(item) >= 4:
                b1_choice = item[3]
        else:
            incomplets.append({"motif": "format_rejeu_inconnu"})
            continue

        if not isinstance(j_orig_r, Mapping) or not _is_strict_int(dec_idx) or not isinstance(branches_r, Mapping):
            incomplets.append({"motif": "rejeu_incomplet"})
            continue
        tj_orig = load_typed_journal(j_orig_r, plan=plan, strict_details=strict_details)
        d_i = int(dec_idx)
        if not (0 <= d_i < len(tj_orig.decisions)):
            incomplets.append({"motif": f"decision_idx_hors_bornes:{d_i}", "ref": tj_orig.ref_dict})
            continue
        dec = tj_orig.decisions[d_i]
        nb_opt_expected = int(dec.get("nb_options_legales") or 0)
        if len(branches_r) < 2 or (nb_opt_expected >= 2 and len(branches_r) < nb_opt_expected):
            incomplets.append(
                {
                    "motif": f"options_manquantes:{len(branches_r)}/{nb_opt_expected}",
                    "decision_idx": d_i,
                    "ref": tj_orig.ref_dict,
                }
            )
            continue

        loaded: dict[str, tuple[TypedJournal, ...]] = {}
        k_counts: list[int] = []
        bad_align = False
        seed_lists: list[tuple[int | None, ...]] = []
        for opt_k, seq in branches_r.items():
            if not isinstance(seq, (list, tuple)) or not seq:
                bad_align = True
                break
            tjs = tuple(
                load_typed_journal(jb, plan=plan, strict_details=strict_details)
                for jb in seq
                if isinstance(jb, Mapping)
            )
            if len(tjs) != len(seq):
                bad_align = True
                break
            loaded[str(opt_k)] = tjs
            k_counts.append(len(tjs))
            seed_lists.append(tuple(tj.scenario_seed for tj in tjs))
        if bad_align or len(loaded) < 2:
            incomplets.append({"motif": "branches_invalides", "decision_idx": d_i, "ref": tj_orig.ref_dict})
            continue
        k_rec = max(k_counts)
        k_ret = min(k_counts)
        # Vérifie l'alignement exact des graines sur les k_ret avenirs communs si renseignées
        aligned_seeds = all(sl[:k_ret] == seed_lists[0][:k_ret] for sl in seed_lists)
        if not aligned_seeds:
            incomplets.append(
                {
                    "motif": "graines_avenir_non_alignees",
                    "decision_idx": d_i,
                    "ref": tj_orig.ref_dict,
                }
            )
            continue
        trimmed = {opt_k: seq[:k_ret] for opt_k, seq in loaded.items()}
        out.append(
            RejeuP2(
                journal_origine=tj_orig,
                decision_idx=d_i,
                decision=dec,
                branches=trimmed,
                k_received=k_rec,
                k_retained=k_ret,
                aligned=(k_rec == k_ret and len(loaded) == max(2, nb_opt_expected)),
                b1_choice=b1_choice,
            )
        )
    return (out, incomplets)


def _p3_cell_key(tj: TypedJournal) -> tuple[Any, ...]:
    return (tj.circle_id, tj.difficulty, tj.presage_id, tj.scenario_seed)


def adapt_p3_equipes(
    equipes: Iterable[Any],
    *,
    auto_pair_journals: Sequence[TypedJournal] = (),
    plan: str = "force",
    strict_details: bool = False,
) -> tuple[list[PaireP3], list[dict[str, Any]]]:
    """Adaptateur P3 : paires explicites `(nom, (j_var, j_ref))` + appariement auto convention/muet."""
    paires: list[PaireP3] = []
    incomplets: list[dict[str, Any]] = []
    for item in equipes:
        if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], (tuple, list)):
            nom = str(item[0])
            if len(item[1]) != 2:
                incomplets.append({"contraste": nom, "motif": "paire_incomplete"})
                continue
            jv_r, jr_r = item[1]
        elif isinstance(item, Mapping):
            nom = str(item.get("contraste") or "contraste_p3")
            jv_r, jr_r = item.get("variante"), item.get("reference")
        else:
            incomplets.append({"motif": "format_paire_p3_inconnu"})
            continue
        if not (isinstance(jv_r, Mapping) and isinstance(jr_r, Mapping)):
            incomplets.append({"contraste": nom, "motif": "paire_incomplete"})
            continue
        jv = load_typed_journal(jv_r, plan=plan, strict_details=strict_details)
        jr = load_typed_journal(jr_r, plan=plan, strict_details=strict_details)
        if _p3_cell_key(jv) != _p3_cell_key(jr):
            incomplets.append(
                {
                    "contraste": nom,
                    "motif": "paire_p3_non_alignee",
                    "cles": [list(_p3_cell_key(jv)), list(_p3_cell_key(jr))],
                }
            )
            continue
        paires.append(PaireP3(nom_contraste=nom, variante=jv, reference=jr, aligned=True))

    # Appariement automatique convention_entraide=True vs False sur mêmes cellules et même famille
    if auto_pair_journals:
        with_conv: dict[tuple[Any, ...], TypedJournal] = {}
        without_conv: dict[tuple[Any, ...], TypedJournal] = {}
        for tj in auto_pair_journals:
            conv = tj.meta.get("convention_entraide")
            if not isinstance(conv, bool):
                continue
            _p3_base_kind_map = {
                "B3_SANS_APPARIEMENT": "B3_ATTENTIF",
                "B4_SANS_APPARIEMENT": "B4_EXPERT",
                "B6_SANS_CONVENTION": "B6_ROLLOUT",
            }
            base_kind = _p3_base_kind_map.get(
                tj.agent_kind,
                tj.agent_kind.replace("_SANS_APPARIEMENT", "").replace(
                    "_SANS_CONVENTION", ""
                ),
            )
            key = (tj.plan, *_p3_cell_key(tj), tj.famille, base_kind)
            if conv:
                with_conv.setdefault(key, tj)
            else:
                without_conv.setdefault(key, tj)
        for key in sorted(with_conv.keys() & without_conv.keys(), key=str):
            jv = with_conv[key]
            jr = without_conv[key]
            paires.append(
                PaireP3(
                    nom_contraste=f"convention_vs_muet:{jv.famille}",
                    variante=jv,
                    reference=jr,
                    aligned=True,
                )
            )
    return (paires, incomplets)


def is_presage_eveil(presage_id: str | None) -> bool:
    return presage_id in PRESAGES_EVEIL


def is_presage_sommeil(presage_id: str | None) -> bool:
    return presage_id in PRESAGES_SOMMEIL


__all__ = (
    "ALL_TILE_IDS_30",
    "CERCLES_197",
    "CERCLE_BY_ID",
    "CERCLE_BY_KEY",
    "FRONTIER_TO_TILE",
    "PEUPLE_BY_SHORT_CODE",
    "SHORT_CODE_BY_PEUPLE",
    "TILE_LINKS_30",
    "UNIVERSAL_ORDER",
    "UNIVERSAL_RANK",
    "CercleSpec",
    "DetailParseError",
    "PaireP3",
    "RejeuP2",
    "TrioP1",
    "TypedJournal",
    "ValidationReport",
    "active_tiles_for_peuples",
    "adapt_p1_ablations",
    "adapt_p2_rejeux",
    "adapt_p3_equipes",
    "build_forced_starts_for_difficulty",
    "canonical_cell_key",
    "canonical_json_key",
    "canonical_weight",
    "depart_key",
    "is_presage_eveil",
    "is_presage_sommeil",
    "load_typed_journal",
    "normalize_lots_input",
    "parse_detail",
    "parse_detail_safe",
    "parse_jeton_id",
    "split_normal_and_difficile",
    "tile_base_repousse",
    "tile_family",
    "two_stage_weighted_mean",
    "validate_fact_journal",
)
