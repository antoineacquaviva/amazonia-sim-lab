"""Films des zones : ce qui remplit le mini-plateau, tour par tour, pour essayer hors ligne toutes les tailles de zones.

Une partie jouée sept tours pleins (fins coupées) laisse trois suites de nombres : palets sortis d'un secteur, jetons
spéciaux qui ont paré, pions Oubli retirés, à chaque tour. Ces trois suites suffisent à savoir, pour n'importe quelles
tailles de zones A, B, Éveil et Sommeil, si la partie se serait arrêtée, quand, et par quelle fin.

Le calcul est exact pour un joueur qui ne regarde pas les zones (tous les automates et toutes les recettes). C'est une
approximation pour un joueur qui en tient compte : il sert à choisir les réglages à jouer pour de vrai, pas à conclure.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from engine.state import GameConfig

NB_TOURS: int = 7
Film = tuple[int, int, int, tuple[int, ...], tuple[int, ...], tuple[int, ...], float]
# (cercle, nombre de joueurs, fins ouvertes : 1 Éveil + 2 Sommeil, palets, jetons parés, pions retirés, score en %)


def fins_ouvertes(peuples: Sequence[str]) -> int:
    """1 si l'Éveil est ouvert (un Peuple d'animaux), plus 2 si le Sommeil l'est (un Peuple onirique)."""
    p = set(peuples)
    return (1 if p & {"MAMMIFERES", "REPTILES", "OISEAUX"} else 0) + (2 if p & {"HUMAINS", "ENTITES"} else 0)


def film_du_journal(journal: dict[str, Any], circle_id: int) -> Film:
    """Lit le film d'une partie dans son journal (partie jouée avec `sans_arret_presage`)."""
    peuples = tuple(journal["peuples"])
    n = len(peuples)
    total = int(GameConfig(peuples=peuples, difficulty=str(journal["difficulty"])).total_initial_palets)
    palets = [0] * NB_TOURS
    avant = total
    for t in journal["turns"]:
        reste = sum(t["arbres_par_secteur"]) + sum(t["souches_par_secteur"])
        palets[int(t["tour"]) - 1] = avant - reste
        avant = reste
    jetons = [0] * NB_TOURS
    pions = [0] * NB_TOURS
    for op in journal["operations"]:
        if op["action"] == "JETON_PARE":
            jetons[int(op["tour"]) - 1] += 1
        elif op["action"] == "PION_OUBLI":
            pions[int(op["tour"]) - 1] += 1
    return (
        int(circle_id),
        n,
        fins_ouvertes(peuples),
        tuple(palets),
        tuple(jetons),
        tuple(pions),
        round(100.0 * float(journal["result"]["ratio_score"]), 2),
    )


def rejouer_zones(film: Film, a: int | Sequence[int], b: int, e: int, s: int) -> tuple[str, int]:
    """Issue et tour de fin de cette partie avec ces tailles de zones (`("", 7)` : pas de fin anticipée).

    `a` : la limite de la zone A, la même toute la partie, ou une limite par tour (Tours 1 à 6).
    """
    _cid, _n, ouvertes, palets, jetons, pions, _sc = film
    eveil = bool(ouvertes & 1) and e > 0
    sommeil = bool(ouvertes & 2) and s > 0
    limites = (a,) * (NB_TOURS - 1) if isinstance(a, int) else tuple(a)
    zb = ze = zs = 0
    for t in range(NB_TOURS - 1):
        if eveil:
            ze = min(e, ze + jetons[t])
        if sommeil:
            zs = min(s, zs + pions[t])
        if palets[t] < limites[t]:
            if zb < b:
                zb += 1
            else:
                if eveil and ze < e:
                    ze += 1
                if sommeil and zs < s:
                    zs += 1
        if zb >= b:
            if eveil and ze >= e:
                return ("EVEIL", t + 1)
            if sommeil and zs >= s:
                return ("SOMMEIL", t + 1)
    return ("", NB_TOURS)


def rejouer_jauges(
    film: Film, maxi: int | Sequence[int], e: int, s: int, poids_jeton: int = 1, poids_pion: int = 1
) -> tuple[str, int]:
    """Issue et tour de fin de cette partie avec des jauges (`GameConfig.jauge_max`) au lieu des zones A et B."""
    _cid, _n, ouvertes, palets, jetons, pions, _sc = film
    eveil = bool(ouvertes & 1) and e > 0
    sommeil = bool(ouvertes & 2) and s > 0
    limites = (maxi,) * (NB_TOURS - 1) if isinstance(maxi, int) else tuple(maxi)
    je = js = 0
    for t in range(NB_TOURS - 1):
        sauves = max(0, limites[t] - palets[t])
        je += sauves + poids_jeton * jetons[t]
        js += sauves + poids_pion * pions[t]
        if eveil and je >= e:
            return ("EVEIL", t + 1)
        if sommeil and js >= s:
            return ("SOMMEIL", t + 1)
    return ("", NB_TOURS)


def frequences(films: Sequence[Film], za: Sequence[int], zb: Sequence[int], ze: Sequence[int], zs: Sequence[int]) -> dict[str, Any]:
    """Fréquences des fins avec ces grilles de zones (une taille par nombre de joueurs, de 3 à 6)."""
    par_taille: dict[int, list[int]] = {n: [0, 0, 0, 0] for n in (3, 4, 5, 6)}  # parties, Éveil, Sommeil, avant le Tour 5
    for f in films:
        i = f[1] - 3
        issue, tour = rejouer_zones(f, za[i], zb[i], ze[i], zs[i])
        c = par_taille[f[1]]
        c[0] += 1
        c[1] += issue == "EVEIL"
        c[2] += issue == "SOMMEIL"
        c[3] += bool(issue) and tour <= 4
    tot = [sum(c[k] for c in par_taille.values()) for k in range(4)]

    def pct(c: Sequence[int]) -> dict[str, float]:
        n = max(1, c[0])
        return {
            "eveil": round(100.0 * c[1] / n, 1),
            "sommeil": round(100.0 * c[2] / n, 1),
            "fins": round(100.0 * (c[1] + c[2]) / n, 1),
            "avant_t5": round(100.0 * c[3] / n, 1),
        }

    return {**pct(tot), "par_taille": {n: pct(c) for n, c in par_taille.items()}}


def emballer(films: Sequence[Film]) -> list[list[Any]]:
    """Forme compacte pour le fichier de résultat : une ligne par partie, les tours en chaînes de caractères."""
    return [[f[0], f[1], f[2], ",".join(map(str, f[3])), "".join(map(str, f[4])), "".join(map(str, f[5])), f[6]] for f in films]


def deballer(lignes: Sequence[Sequence[Any]]) -> list[Film]:
    return [
        (
            int(x[0]),
            int(x[1]),
            int(x[2]),
            tuple(int(v) for v in str(x[3]).split(",")),
            tuple(int(v) for v in str(x[4])),
            tuple(int(v) for v in str(x[5])),
            float(x[6]),
        )
        for x in lignes
    ]


__all__ = ("Film", "deballer", "emballer", "film_du_journal", "fins_ouvertes", "frequences", "rejouer_jauges", "rejouer_zones")
