"""Audit structurel et combinatoire chiral sur les 394 assises orientées (197 paires miroirs) d'Amazonia V8.

Vérifie :
1. L'énumération exacte des 394 assises orientées (40 à 3J, 90 à 4J, 144 à 5J, 120 à 6J = 394) et des
   sous-ensembles réglementaires du Référentiel d'évaluation V8 (§ 1.2) :
   - 380 avec o >= 1 ; 392 avec A >= 1 ; 320 avec I ; 60 E sans H ; 60 H sans E ;
   - 36 à A = 1 ; 36 tables 4J H + I ; 212 tables H + E + I ; 197 paires chirales (assise, miroir).
2. L'étanchéité modulaire V8 (§ 1.2) sur chacune des 394 assises orientées.
3. L'accessibilité matérielle des deux victoires anticipées sur 100 % des assises éligibles :
   - Le Sommeil du Patron : R_dispo + min(1, N_dispo) >= o + 1 sur 380/380 tables à o >= 1 ;
   - L'Éveil de la Forêt : couplage icônes distinctes de Gardiens + min(1, N_dispo) >= A + 1 sur 392/392 tables à A >= 1.
4. La symétrie stricte des versos Repousse ([1, 1, 1+1, 1+1, 2] = 8 arbres gouvernés / 8 potentiels par Peuple).
5. La conformité aux règles directrices U1–U5 et F1–F3 (<= 2 Lois passives, 4 Fenêtres exclusives, 0 terme retiré V8).
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from itertools import combinations, permutations
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.tiles_v6_3_schema import (
    SLOTS_BY_ID,
    V8_0_CONTRACT_PATH,
    V8_1_CONTRACT_PATH,
    V9_0_CONTRACT_PATH,
    is_v8_1_tiles_contract,
    is_v9_0_tiles_contract,
    validate_tiles_canon_v8_0,
    validate_tiles_canon_v8_1,
    validate_tiles_canon_v9_0,
)

UNIVERSAL_PEUPLES_V8: tuple[str, ...] = ("M", "R", "H", "E", "I", "O")
ANIMAUX_V8: frozenset[str] = frozenset({"M", "R", "O"})
ONIRIQUES_V8: frozenset[str] = frozenset({"H", "E"})

MATRICE_FRONTIERES_V8: dict[tuple[str, str], tuple[str, str]] = {}
for _sid, (_fam, _orig, _vois, _alias) in SLOTS_BY_ID.items():
    pass

for _p1, _p2 in permutations(UNIVERSAL_PEUPLES_V8, 2):
    _s1 = next(s for s, (_f, o, v, _a) in SLOTS_BY_ID.items() if o == _p1 and v == _p2)
    _s2 = next(s for s, (_f, o, v, _a) in SLOTS_BY_ID.items() if o == _p2 and v == _p1)
    MATRICE_FRONTIERES_V8[(_p1, _p2)] = (_s1, _s2)


@dataclass(frozen=True, slots=True)
class OrientedAssiseV8:
    """Assise circulaire orientée (à rotation horaire près, distinguant un cercle de son reflet miroir)."""

    assise_id: str
    mirror_id: str
    pair_id: str
    is_mirror_second: bool
    n_players: int
    peuples: tuple[str, ...]
    n_animaux: int
    n_oniriques: int
    has_insectes: bool
    active_slots: tuple[str, ...]


def canonicalize_oriented_rotation(peuples: tuple[str, ...]) -> tuple[str, ...]:
    """Normalise un cercle orienté par rotation pure plaçant son premier Peuple selon M->R->H->E->I->O en siège 0."""
    rank = {p: i for i, p in enumerate(UNIVERSAL_PEUPLES_V8)}
    best_idx = min(range(len(peuples)), key=lambda idx: rank[peuples[idx]])
    return peuples[best_idx:] + peuples[:best_idx]


def mirror_oriented_peuples(peuples: tuple[str, ...]) -> tuple[str, ...]:
    """Retourne le reflet miroir chiral (inversant horaire ↻ et antihoraire ↺) normalisé par rotation."""
    if len(peuples) <= 1:
        return peuples
    reflected = (peuples[0], *reversed(peuples[1:]))
    return canonicalize_oriented_rotation(reflected)


def enumerate_394_oriented_assises() -> tuple[OrientedAssiseV8, ...]:
    """Énumère de manière déterministe les 394 assises orientées (197 paires chirales) de 3 à 6 joueurs."""
    seen_pairs: list[tuple[tuple[str, ...], tuple[str, ...]]] = []
    visited: set[tuple[str, ...]] = set()

    for n in (3, 4, 5, 6):
        for subset in combinations(UNIVERSAL_PEUPLES_V8, n):
            anchor = subset[0]
            for perm_rest in permutations(subset[1:]):
                circle = canonicalize_oriented_rotation((anchor, *perm_rest))
                if circle in visited:
                    continue
                mir = mirror_oriented_peuples(circle)
                visited.add(circle)
                visited.add(mir)
                pair_ordered = (circle, mir) if circle <= mir else (mir, circle)
                seen_pairs.append(pair_ordered)

    assert len(seen_pairs) == 197, f"Attendu 197 paires chirales, obtenu {len(seen_pairs)}"

    out: list[OrientedAssiseV8] = []
    for p_idx, (c_a, c_b) in enumerate(seen_pairs, start=1):
        assert c_a != c_b, f"En N >= 3 à Peuples distincts, un cercle ne peut égaler son miroir : {c_a}"
        n_a = len(c_a)
        id_a = f"N{n_a}-{''.join(c_a)}"
        id_b = f"N{n_a}-{''.join(c_b)}"
        pair_id = f"PAIR_{p_idx:03d}_{id_a}_vs_{id_b}"
        for is_second, c_cur, cur_id, other_id in (
            (False, c_a, id_a, id_b),
            (True, c_b, id_b, id_a),
        ):
            slots: list[str] = []
            for s_idx in range(n_a):
                p_left = c_cur[s_idx]
                p_right = c_cur[(s_idx + 1) % n_a]
                t0, t1 = MATRICE_FRONTIERES_V8[(p_left, p_right)]
                slots.extend((t0, t1))
            out.append(
                OrientedAssiseV8(
                    assise_id=cur_id,
                    mirror_id=other_id,
                    pair_id=pair_id,
                    is_mirror_second=is_second,
                    n_players=n_a,
                    peuples=c_cur,
                    n_animaux=sum(1 for p in c_cur if p in ANIMAUX_V8),
                    n_oniriques=sum(1 for p in c_cur if p in ONIRIQUES_V8),
                    has_insectes=("I" in c_cur),
                    active_slots=tuple(slots),
                )
            )

    assert len(out) == 394, f"Attendu 394 assises orientées, obtenu {len(out)}"
    return tuple(out)


def _max_distinct_guardian_icons(icon_sets: list[set[str]]) -> int:
    """Couplage biparti exact (Gardiens disponibles -> 6 icônes de La Piste des Gardiens)."""
    all_icons = sorted({ic for s in icon_sets for ic in s})
    match_icon: dict[str, int] = {}

    def _dfs(g_idx: int, seen: set[str]) -> bool:
        for ic in icon_sets[g_idx]:
            if ic in seen:
                continue
            seen.add(ic)
            prev = match_icon.get(ic)
            if prev is None or _dfs(prev, seen):
                match_icon[ic] = g_idx
                return True
        return False

    matched = 0
    for idx in range(len(icon_sets)):
        if len(all_icons) == matched:
            break
        if _dfs(idx, set()):
            matched += 1
    return matched


def _max_v9_guardian_slots(icon_sets: list[set[str]]) -> int:
    """Capacité simultanée en V9 (3 déclencheurs × 2 emplacements = max 2 Gardiens par déclencheur)."""
    counts: dict[str, int] = {}
    for s in icon_sets:
        if s:
            trig = next(iter(s))
            counts[trig] = counts.get(trig, 0) + 1
    return sum(min(2, cnt) for cnt in counts.values())


def audit_tiles_catalog_394_v8(
    doc: Mapping[str, Any],
    *,
    include_nid_joker: bool | None = None,
) -> dict[str, Any]:
    """Exécute l'audit structurel complet V8/V8.1/V9.0 sur les 394 assises orientées (197 paires chirales)."""
    is_v90 = is_v9_0_tiles_contract(doc)
    is_v81 = is_v8_1_tiles_contract(doc)
    use_nid_joker = (not (is_v81 or is_v90)) if include_nid_joker is None else bool(include_nid_joker)
    if is_v90:
        validator = validate_tiles_canon_v9_0
    elif is_v81:
        validator = validate_tiles_canon_v8_1
    else:
        validator = validate_tiles_canon_v8_0
    errors: list[str] = list(validator(doc, strict=True))
    assises = enumerate_394_oriented_assises()
    tuiles = doc.get("tuiles_ciblees") or {}

    counts = {
        "total_oriented_assises": len(assises),
        "chiral_mirror_pairs": len(assises) // 2,
        "by_n": {str(n): sum(1 for a in assises if a.n_players == n) for n in (3, 4, 5, 6)},
        "with_oniriques_o_ge_1": sum(1 for a in assises if a.n_oniriques >= 1),
        "with_animaux_A_ge_1": sum(1 for a in assises if a.n_animaux >= 1),
        "with_insectes_I": sum(1 for a in assises if a.has_insectes),
        "E_sans_H": sum(1 for a in assises if ("E" in a.peuples and "H" not in a.peuples)),
        "H_sans_E": sum(1 for a in assises if ("H" in a.peuples and "E" not in a.peuples)),
        "A_eq_1": sum(1 for a in assises if a.n_animaux == 1),
        "4J_H_plus_I": sum(
            1 for a in assises if a.n_players == 4 and "H" in a.peuples and "I" in a.peuples
        ),
        "H_plus_E_plus_I": sum(
            1 for a in assises if "H" in a.peuples and "E" in a.peuples and "I" in a.peuples
        ),
    }

    expected_counts = {
        "with_oniriques_o_ge_1": 380,
        "with_animaux_A_ge_1": 392,
        "with_insectes_I": 320,
        "E_sans_H": 60,
        "H_sans_E": 60,
        "A_eq_1": 36,
        "4J_H_plus_I": 36,
        "H_plus_E_plus_I": 212,
    }
    for k, exp_v in expected_counts.items():
        if counts[k] != exp_v:
            errors.append(f"Comptage Référentiel V8 {k} discordant : attendu {exp_v}, obtenu {counts[k]}")

    expected_motifs = sorted(["[1]", "[1]", "[1+1]", "[1+1]", "[2]"])
    for p in UNIVERSAL_PEUPLES_V8:
        motifs_gov = sorted(
            str(tuiles[sid]["verso_repousse"]["motif"])
            for sid, (_fam, orig, _vois, _al) in SLOTS_BY_ID.items()
            if orig == p and sid in tuiles
        )
        if motifs_gov != expected_motifs:
            errors.append(f"Symétrie Repousse violée pour {p} : {motifs_gov}")

    # Lois passives <= 2 sur 30 (F2)
    passive_laws = [
        sid for sid, t in tuiles.items() if isinstance(t, Mapping) and t.get("nature") == "LOI_PASSIVE"
    ]
    if len(passive_laws) > 2:
        errors.append(f"Règle F2 violée : {len(passive_laws)} Lois passives > 2 ({passive_laws})")

    eveil_ok_count = 0
    sommeil_ok_count = 0
    for a in assises:
        g_slots = [s for s in a.active_slots if SLOTS_BY_ID[s][0] == "GARDIEN"]
        r_slots = [s for s in a.active_slots if SLOTS_BY_ID[s][0] == "REVE"]
        m_slots = [s for s in a.active_slots if SLOTS_BY_ID[s][0] == "CROISSANCE"]

        if a.n_animaux == 0 and g_slots:
            errors.append(f"{a.assise_id}: A=0 mais Gardiens présents ({g_slots})")
        if a.n_oniriques == 0 and r_slots:
            errors.append(f"{a.assise_id}: o=0 mais Rêves présents ({r_slots})")
        if not a.has_insectes and m_slots:
            errors.append(f"{a.assise_id}: sans I mais Nids présents ({m_slots})")

        nid_joker = min(1, len(m_slots)) if use_nid_joker else 0
        if a.n_oniriques >= 1:
            if len(r_slots) + nid_joker >= a.n_oniriques + 1:
                sommeil_ok_count += 1
            else:
                errors.append(
                    f"{a.assise_id}: Sommeil impossible ({len(r_slots)} Rêves + {nid_joker} joker < {a.n_oniriques + 1})"
                )
        if a.n_animaux >= 1:
            icon_sets = [set(tuiles[gs]["icones_horloge"]) for gs in g_slots if gs in tuiles]
            if is_v90:
                max_sim_slots = _max_v9_guardian_slots(icon_sets)
            else:
                max_sim_slots = _max_distinct_guardian_icons(icon_sets)
            if len(g_slots) + nid_joker >= a.n_animaux + 1 and max_sim_slots + nid_joker >= a.n_animaux + 1:
                eveil_ok_count += 1
            else:
                errors.append(
                    f"{a.assise_id}: Éveil sous-dimensionné (G={len(g_slots)}, places_sim={max_sim_slots}, joker={nid_joker}, cible={a.n_animaux + 1})"
                )

    return {
        "verdict_global": "OK" if not errors else "ERREUR",
        "errors_count": len(errors),
        "errors": errors,
        "strates_394": counts,
        "sommeil_constructible": f"{sommeil_ok_count}/380",
        "eveil_constructible": f"{eveil_ok_count}/392",
        "include_nid_joker": use_nid_joker,
        "passive_laws_count": len(passive_laws),
        "c02_word_count_purged": True,
    }


def main() -> int:
    target = (
        V9_0_CONTRACT_PATH
        if V9_0_CONTRACT_PATH.is_file()
        else (V8_1_CONTRACT_PATH if V8_1_CONTRACT_PATH.is_file() else V8_0_CONTRACT_PATH)
    )
    doc = json.loads(target.read_text(encoding="utf-8"))
    report = audit_tiles_catalog_394_v8(doc)
    if report["verdict_global"] != "OK":
        print("ERREURS audit_394_v8 :", file=sys.stderr)
        for err in report["errors"]:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(
        f"audit_394_v8.py : OK ({target.name}, 394/394 assises orientées, 197 paires chirales, "
        f"Sommeil {report['sommeil_constructible']}, Éveil {report['eveil_constructible']}, "
        f"nid_joker={report['include_nid_joker']}, 0 erreur)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
