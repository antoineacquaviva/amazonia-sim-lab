"""Part de la chance : d'où vient la variance du score, et ce qu'elle laisse voir du niveau des joueurs.

Plan d'expérience. Une « table » est un cercle de Peuples et une difficulté. Sur chaque table, P
pioches et D lancers de dés sont croisés, et chaque rencontre est jouée R fois avec des graines de
bot différentes. La « pioche » est l'ordre du sac et l'ordre des mains dans le sac ; les « dés » sont
les lancers de Tactique. Le moteur lit ces deux aléas séparément : la même pioche peut donc être
rejouée avec d'autres dés, sans rien changer au moteur.

Ce plan croisé donne, par la méthode des moments, quatre composantes de la variance du score à table
fixée : la pioche, les dés, leur rencontre, et le bruit propre au bot (deux parties qui ne diffèrent
que par la graine du bot). Les moyennes de table donnent l'écart entre compositions, corrigé du
bruit de tirage. Plusieurs niveaux de bots joués sur les mêmes tables et les mêmes tirages donnent
l'étendue de compétence, la probabilité qu'une équipe fasse mieux que l'autre, et le nombre de
parties qu'il faut pour le voir.

Chaque taille de table et chaque difficulté pèsent autant. Les intervalles viennent d'un
rééchantillonnage des tables, strate par strate (taille et difficulté).
"""

from __future__ import annotations

import itertools
import json
import math
import multiprocessing as mp
import platform
import time
from collections.abc import Sequence
from typing import Any

from bots import AGENT_KINDS, make_agent
from campaigns.labo import ConfigItems, _jsonable, pair_table, table_pools
from campaigns.runner_s5 import _git_head_sha
from campaigns.stats import compute_engine_bots_sha256, t_crit_975
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, UNIVERSAL_ORDER, CircleSpec
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState

SCHEMA = "chance-v1"
# Le premier regard est toujours joué : deux tables par strate quand les quatre tailles et les deux
# difficultés sont demandées.
TABLES_MIN = 16
REECHANTILLONNAGES = 400
# (z à 5 % bilatéral + z à 80 % de puissance)² : parties par équipe = ce facteur × somme des variances / écart²
_FACTEUR_PUISSANCE = (1.959964 + 0.841621) ** 2
_MASK64 = (1 << 64) - 1

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Tâche picklable : (cercle, difficulté, graine de pioche, graine de dés, graine de bot, bot, options)
_Tache = tuple[int, str, int, int, int, str, ConfigItems]
# Résultat : (score officiel en arbres, score si la partie va jusqu'au Tour 7, fin anticipée)
_Issue = tuple[int, int, bool]


def tirage_mixte(graine_pioche: int, graine_des: int) -> GameScenario:
    """La pioche (ordre du sac et des mains) d'une graine, avec les dés d'une autre."""
    pioche = GameScenario.generate(graine_pioche)
    if graine_des == graine_pioche:
        return pioche
    des = GameScenario.generate(graine_des)
    return GameScenario(
        scenario_seed=int(graine_pioche),
        bag_priorities=pioche.bag_priorities,
        draw_seat_order=pioche.draw_seat_order,
        dice_rolls=des.dice_rolls,
    )


def graines(base: int, table: int, pioche: int, de: int, replique: int) -> tuple[int, int, int]:
    """Graines (pioche, dés, bot) d'une partie du plan, toutes distinctes d'une case à l'autre."""
    racine = int(base) * 4096 + int(table)
    return (
        (racine * 64 + pioche) * 4 + 1,
        (racine * 64 + de) * 4 + 2,
        (((racine * 64 + pioche) * 64 + de) * 8 + replique) * 4 + 3,
    )


def _jouer(tache: _Tache) -> _Issue:
    cid, difficulte, g_pioche, g_des, g_bot, kind, options = tache
    cercle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(options)
    neutralisees = frozenset(kw.pop("neutralized_tiles", ()))
    if kind == "B0_FORET_SANS_DEFENSE":
        kw.setdefault("no_defenders_mode", True)
    if kind == "H1_PARAVENTS_OUVERTS":
        kw.setdefault("open_paravents_bound", True)
    # Comme au labo : la partie continue après une fin anticipée, ce qui donne les deux scores.
    etat = GameState(
        GameConfig(
            peuples=cercle.peuples,
            difficulty=difficulte,
            neutralized_tiles=neutralisees,
            continue_after_triomphe=True,
            **kw,
        )
    )
    tour7 = play_game(
        etat, tirage_mixte(g_pioche, g_des), make_agent(kind, bot_seed=g_bot), check_invariants=False
    )
    officiel = etat.triomphe_snapshot or tour7
    return (int(officiel.score_final), int(tour7.score_final), etat.triomphe_snapshot is not None)


def composantes(y: Sequence[Sequence[Sequence[float]]]) -> dict[str, float | None]:
    """Composantes de variance d'un plan croisé pioches × dés à répliques (méthode des moments).

    `y[p][d][r]` est le score de la réplique r pour la pioche p et les dés d. Les estimations sont
    sans biais : sur une seule table elles peuvent être négatives, et c'est leur moyenne sur
    beaucoup de tables qui se lit. `chance` réunit la pioche, les dés et leur rencontre : c'est
    l'aléa du jeu. `bot` est ce qui change entre deux parties de même tirage : ce n'est pas de la
    chance, c'est un joueur simulé qui ne rejoue pas deux fois pareil. Sans réplique (R = 1), ce
    bruit ne se sépare pas de la rencontre pioche × dés : il y est compté, et `bot` vaut None.
    """
    n_p, n_d, n_r = len(y), len(y[0]), len(y[0][0])
    if n_p < 2 or n_d < 2 or n_r < 1:
        raise ValueError("Il faut au moins 2 pioches, 2 lancers de dés et 1 réplique")
    case = [[sum(y[p][d]) / n_r for d in range(n_d)] for p in range(n_p)]
    ligne = [sum(case[p]) / n_d for p in range(n_p)]
    colonne = [sum(case[p][d] for p in range(n_p)) / n_p for d in range(n_d)]
    moyenne = sum(ligne) / n_p
    cm_p = n_d * n_r * sum((m - moyenne) ** 2 for m in ligne) / (n_p - 1)
    cm_d = n_p * n_r * sum((m - moyenne) ** 2 for m in colonne) / (n_d - 1)
    cm_pd = (
        n_r
        * sum((case[p][d] - ligne[p] - colonne[d] + moyenne) ** 2 for p in range(n_p) for d in range(n_d))
        / ((n_p - 1) * (n_d - 1))
    )
    if n_r > 1:
        cm_e = sum(
            (v - case[p][d]) ** 2 for p in range(n_p) for d in range(n_d) for v in y[p][d]
        ) / (n_p * n_d * (n_r - 1))
        bot: float | None = cm_e
        rencontre = (cm_pd - cm_e) / n_r
    else:
        bot = None
        rencontre = cm_pd
    pioche = (cm_p - cm_pd) / (n_d * n_r)
    des = (cm_d - cm_pd) / (n_p * n_r)
    chance = pioche + des + rencontre
    total = chance + (bot or 0.0)
    # Variance d'échantillonnage de la moyenne de cette table, connaissant la table
    var_moyenne = pioche / n_p + des / n_d + rencontre / (n_p * n_d) + (bot or 0.0) / (n_p * n_d * n_r)
    return {
        "moyenne": moyenne,
        "pioche": pioche,
        "des": des,
        "rencontre": rencontre,
        "bot": bot,
        "chance": chance,
        "total": total,
        "var_moyenne": var_moyenne,
    }


def superiorite(
    haut: Sequence[Sequence[Sequence[float]]], bas: Sequence[Sequence[Sequence[float]]]
) -> tuple[float, float]:
    """Probabilité que `haut` fasse mieux que `bas` sur une partie (une égalité compte pour moitié).

    Rend (parties séparées, même tirage). « Séparées » : toutes les rencontres où ni la pioche ni les
    dés ne sont communs. « Même tirage » : même pioche, mêmes dés, même graine de bot.
    """
    n_p, n_d, n_r = len(haut), len(haut[0]), len(haut[0][0])
    gagne = 0.0
    paires = 0
    for p in range(n_p):
        for d in range(n_d):
            for a in haut[p][d]:
                for p2 in range(n_p):
                    if p2 == p:
                        continue
                    for d2 in range(n_d):
                        if d2 == d:
                            continue
                        for b in bas[p2][d2]:
                            gagne += 1.0 if a > b else (0.5 if a == b else 0.0)
                            paires += 1
    meme = 0.0
    for p in range(n_p):
        for d in range(n_d):
            for r in range(n_r):
                a, b = haut[p][d][r], bas[p][d][r]
                meme += 1.0 if a > b else (0.5 if a == b else 0.0)
    return (gagne / paires, meme / (n_p * n_d * n_r))


def _moyenne_strates(valeurs: Sequence[float], strates: Sequence[Any]) -> float:
    """Moyenne des moyennes de strate : chaque strate pèse autant."""
    par: dict[Any, list[float]] = {}
    for v, s in zip(valeurs, strates, strict=True):
        par.setdefault(s, []).append(v)
    return sum(sum(vs) / len(vs) for vs in par.values()) / len(par)


def _racine(x: float) -> float:
    return math.sqrt(x) if x > 0.0 else 0.0


def khi2_quantile(p: float, ddl: int) -> float:
    """Quantile du khi-deux (approximation de Wilson-Hilferty, bonne dès 3 degrés de liberté)."""
    z = _Z[p]
    a = 2.0 / (9.0 * ddl)
    return ddl * max(0.0, 1.0 - a + z * math.sqrt(a)) ** 3


_Z: dict[float, float] = {0.025: -1.959964, 0.975: 1.959964}


def resumer(tables: Sequence[dict[str, Any]], kinds: Sequence[str]) -> dict[str, float]:
    """Toutes les statistiques ponctuelles, à plat, à partir des fiches de table."""
    strates = [(t["n"], t["difficulte"]) for t in tables]
    tailles = sorted({t["n"] for t in tables})
    difficultes = sorted({t["difficulte"] for t in tables})
    out: dict[str, float] = {}
    chances: dict[str, float] = {}
    totaux: dict[str, float] = {}
    moyennes: dict[str, float] = {}
    for k in kinds:
        fiches = [t["niveaux"][k] for t in tables]
        comp = {
            c: _moyenne_strates([f[c] for f in fiches], strates)
            for c in ("pioche", "des", "rencontre", "bot", "chance", "total")
        }
        chance = comp["chance"]
        chances[k], totaux[k] = chance, comp["total"]
        moyennes[k] = _moyenne_strates([f["moyenne"] for f in fiches], strates)
        out[f"{k}|moyenne_pct"] = moyennes[k]
        out[f"{k}|moyenne_arbres"] = _moyenne_strates([f["moyenne_arbres"] for f in fiches], strates)
        out[f"{k}|fins_pct"] = 100.0 * _moyenne_strates([f["fins"] for f in fiches], strates)
        out[f"{k}|chance_pct"] = _racine(chance)
        out[f"{k}|chance_tour7_pct"] = _racine(_moyenne_strates([f["chance_tour7"] for f in fiches], strates))
        out[f"{k}|bruit_bot_pct"] = _racine(comp["bot"])
        for c in ("pioche", "des", "rencontre"):
            out[f"{k}|part_{c}_pct"] = 100.0 * comp[c] / chance if chance > 0.0 else 0.0
        for n in tailles:
            idx = [i for i, t in enumerate(tables) if t["n"] == n]
            var_n = _moyenne_strates([fiches[i]["chance"] for i in idx], [strates[i] for i in idx])
            out[f"{k}|chance_arbres_N{n}"] = _racine(var_n) * 11.0 * n / 100.0
            out[f"{k}|moyenne_pct_N{n}"] = _moyenne_strates(
                [fiches[i]["moyenne"] for i in idx], [strates[i] for i in idx]
            )
        for diff in difficultes:
            idx = [i for i, t in enumerate(tables) if t["difficulte"] == diff]
            out[f"{k}|moyenne_pct_{diff}"] = _moyenne_strates(
                [fiches[i]["moyenne"] for i in idx], [strates[i] for i in idx]
            )
        # Écart entre compositions, à taille et difficulté égales : variance des moyennes de table
        # dans chaque strate (réunies), et ce que le tirage seul y met.
        somme, bruit, ddl = 0.0, 0.0, 0
        for s in sorted(set(strates)):
            idx = [i for i, st in enumerate(strates) if st == s]
            if len(idx) < 2:
                continue
            ms = [fiches[i]["moyenne"] for i in idx]
            m = sum(ms) / len(ms)
            somme += sum((v - m) ** 2 for v in ms)
            bruit += (len(idx) - 1) * sum(fiches[i]["var_moyenne"] for i in idx) / len(idx)
            ddl += len(idx) - 1
        out[f"{k}|var_moyennes_de_table"] = somme / ddl if ddl else 0.0
        out[f"{k}|bruit_moyennes_de_table"] = bruit / ddl if ddl else 0.0
        # Présence d'un Peuple : score des tables où il siège moins celui des autres, à taille et
        # difficulté égales. Les strates sans les deux groupes (6 joueurs, par exemple) ne comptent pas.
        for peuple in UNIVERSAL_ORDER:
            ecarts: list[float] = []
            for s in sorted(set(strates)):
                idx = [i for i, st in enumerate(strates) if st == s and "peuples" in tables[i]]
                avec = [fiches[i]["moyenne"] for i in idx if peuple in tables[i]["peuples"]]
                sans = [fiches[i]["moyenne"] for i in idx if peuple not in tables[i]["peuples"]]
                if avec and sans:
                    ecarts.append(sum(avec) / len(avec) - sum(sans) / len(sans))
            if ecarts:
                out[f"{k}|presence_{peuple}_pct"] = sum(ecarts) / len(ecarts)
    out["ddl_tables"] = float(
        sum(n - 1 for n in (sum(1 for st in strates if st == s) for s in set(strates)) if n >= 2)
    )
    for bas, haut in itertools.pairwise(kinds):
        cle = f"{bas}>{haut}"
        paires = [t["paires"][cle] for t in tables]
        d_pct = _moyenne_strates([p["ecart_pct"] for p in paires], strates)
        chance2 = (chances[bas] + chances[haut]) / 2.0
        somme_var = totaux[bas] + totaux[haut]
        out[f"{cle}|ecart_pct"] = d_pct
        out[f"{cle}|ecart_arbres"] = _moyenne_strates([p["ecart_arbres"] for p in paires], strates)
        out[f"{cle}|ecart_en_ecarts_types"] = d_pct / _racine(chance2) if chance2 > 0.0 else 0.0
        out[f"{cle}|superiorite_separees_pct"] = 100.0 * _moyenne_strates([p["sup_separees"] for p in paires], strates)
        out[f"{cle}|superiorite_meme_tirage_pct"] = 100.0 * _moyenne_strates([p["sup_meme"] for p in paires], strates)
        out[f"{cle}|parties_pour_voir"] = (
            _FACTEUR_PUISSANCE * somme_var / (d_pct * d_pct) if abs(d_pct) > 1e-9 else math.inf
        )
    if len(kinds) >= 2:
        chance_moy = sum(chances.values()) / len(kinds)
        centre = sum(moyennes.values()) / len(kinds)
        niveau = sum((m - centre) ** 2 for m in moyennes.values()) / len(kinds)
        out["echelle|part_chance_pct"] = (
            100.0 * chance_moy / (chance_moy + niveau) if chance_moy + niveau > 0.0 else 0.0
        )
    return out


def ecart_entre_compositions(brut: float, bruit: float, ddl: int) -> dict[str, Any]:
    """Écart-type entre compositions, à taille et difficulté égales.

    `brut` est la variance des moyennes de table ; `bruit` est ce que le tirage seul y met, et il en
    est retiré. L'intervalle est celui du khi-deux sur `brut`, dont le même bruit est retiré : il
    suppose des écarts entre compositions à peu près normaux (avec des queues lourdes, il couvre
    moins de 95 % : 88 % pour une loi de Laplace dans l'essai de la relecture du lot 4).
    """
    if ddl < 3:
        return {"valeur": round(_racine(brut - bruit), 1), "ic95": [None, None]}
    return {
        "valeur": round(_racine(brut - bruit), 1),
        "ic95": [
            round(_racine(ddl * brut / khi2_quantile(0.975, ddl) - bruit), 1),
            round(_racine(ddl * brut / khi2_quantile(0.025, ddl) - bruit), 1),
        ],
    }


class _SplitMix:
    """Générateur déterministe et identique sous CPython et PyPy, pour le rééchantillonnage."""

    def __init__(self, graine: int) -> None:
        self.etat = int(graine) & _MASK64

    def sous(self, borne: int) -> int:
        self.etat = (self.etat + 0x9E3779B97F4A7C15) & _MASK64
        z = self.etat
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
        return ((z ^ (z >> 31)) & _MASK64) % borne


# Grandeurs qui ne peuvent pas être négatives, et celles qui ne dépassent pas 100
_POSITIVES: tuple[str, ...] = ("chance", "bruit", "part_", "superiorite", "fins_pct", "moyenne", "parties_pour_voir")
_SUR_CENT: tuple[str, ...] = ("part_", "superiorite", "fins_pct", "moyenne_pct")


def intervalles(
    tables: Sequence[dict[str, Any]], kinds: Sequence[str], *, graine: int, tirages: int = REECHANTILLONNAGES
) -> dict[str, tuple[float, float]]:
    """Intervalles à 95 % par rééchantillonnage des tables dans chaque strate (taille, difficulté).

    Deux corrections pour les petits plans (relecture du lot 4 : sans elles, l'intervalle « à 95 % »
    d'un plan de 16 tables ne couvrait la vraie valeur que trois fois sur quatre) :

    - chaque strate de m tables est rééchantillonnée à m − 1 tables (Rao et Wu) : tirer m tables
      parmi m sous-estime la variance d'un facteur (m − 1) / m ;
    - l'intervalle des centiles est élargi autour de l'estimation du rapport entre le quantile de
      Student et celui de la loi normale. Les degrés de liberté sont ceux des strates dont la
      grandeur dépend (tables − strates) : tout le plan, ou une seule taille, ou une seule difficulté.

    Vérifié sur des tables de synthèse à vérité connue : de 94 à 96 % de couverture dès 16 tables
    pour les moyennes et les écarts entre niveaux ; pour l'écart-type de la chance, 88 % à 16
    tables, 93 % à 48 et 94 % à 96 (une variance s'estime moins bien qu'une moyenne).
    """
    par_strate: dict[Any, list[int]] = {}
    for i, t in enumerate(tables):
        par_strate.setdefault((t["n"], t["difficulte"]), []).append(i)
    rng = _SplitMix(graine)
    echantillons: dict[str, list[float]] = {}
    for _ in range(tirages):
        choisies: list[dict[str, Any]] = []
        for s in sorted(par_strate):
            idx = par_strate[s]
            choisies.extend(tables[idx[rng.sous(len(idx))]] for _ in range(max(1, len(idx) - 1)))
        for cle, v in resumer(choisies, kinds).items():
            echantillons.setdefault(cle, []).append(v)

    def elargir(cle: str) -> float:
        """Student sur normale, aux degrés de liberté des strates dont la grandeur dépend."""
        fin = cle.rsplit("_", 1)[-1]
        ddl = sum(
            len(idx) - 1
            for (n, difficulte), idx in par_strate.items()
            if fin not in {f"N{m}" for m, _ in par_strate} | {d for _, d in par_strate} or fin in (f"N{n}", difficulte)
        )
        return t_crit_975(ddl) / 1.959964 if ddl >= 1 else 1.0

    centre = resumer(tables, kinds)
    out: dict[str, tuple[float, float]] = {}
    for cle, vs in echantillons.items():
        vs.sort()
        bas = vs[math.floor(0.025 * (len(vs) - 1))]
        haut = vs[math.ceil(0.975 * (len(vs) - 1))]
        if cle not in centre:
            continue  # grandeur absente du plan entier (un Peuple toujours présent, par exemple)
        c = centre[cle]
        if math.isfinite(c) and math.isfinite(bas) and math.isfinite(haut):
            facteur = elargir(cle)
            bas, haut = c - facteur * (c - bas), c + facteur * (haut - c)
        nature = cle.split("|", 1)[-1]
        if any(p in nature for p in _POSITIVES):
            bas = max(0.0, bas)
        if any(p in nature for p in _SUR_CENT):
            haut = min(100.0, haut)
        out[cle] = (bas, haut)
    return out


def _fiche_de_table(
    cercle: CircleSpec,
    difficulte: str,
    issues: dict[str, list[_Issue]],
    kinds: Sequence[str],
    n_p: int,
    n_d: int,
    n_r: int,
) -> dict[str, Any]:
    palets = 11.0 * cercle.n_players
    grilles: dict[str, list[list[list[float]]]] = {}
    niveaux: dict[str, dict[str, float]] = {}
    for k in kinds:
        it = iter(issues[k])
        arbres = [[[float(next(it)[0]) for _ in range(n_r)] for _ in range(n_d)] for _ in range(n_p)]
        pct = [[[100.0 * v / palets for v in case] for case in ligne] for ligne in arbres]
        it7 = iter(issues[k])
        pct7 = [[[100.0 * next(it7)[1] / palets for _ in range(n_r)] for _ in range(n_d)] for _ in range(n_p)]
        grilles[k] = arbres
        comp = composantes(pct)
        niveaux[k] = {
            "moyenne": float(comp["moyenne"] or 0.0),
            "moyenne_arbres": sum(v for ligne in arbres for case in ligne for v in case) / (n_p * n_d * n_r),
            "pioche": float(comp["pioche"] or 0.0),
            "des": float(comp["des"] or 0.0),
            "rencontre": float(comp["rencontre"] or 0.0),
            "bot": float(comp["bot"] or 0.0),
            "chance": float(comp["chance"] or 0.0),
            "total": float(comp["total"] or 0.0),
            "var_moyenne": float(comp["var_moyenne"] or 0.0),
            "chance_tour7": float(composantes(pct7)["chance"] or 0.0),
            "fins": sum(1.0 for i in issues[k] if i[2]) / len(issues[k]),
        }
    paires: dict[str, dict[str, float]] = {}
    for bas, haut in itertools.pairwise(kinds):
        separees, meme = superiorite(grilles[haut], grilles[bas])
        paires[f"{bas}>{haut}"] = {
            "ecart_pct": niveaux[haut]["moyenne"] - niveaux[bas]["moyenne"],
            "ecart_arbres": niveaux[haut]["moyenne_arbres"] - niveaux[bas]["moyenne_arbres"],
            "sup_separees": separees,
            "sup_meme": meme,
        }
    return {
        "n": cercle.n_players,
        "difficulte": difficulte,
        "peuples": list(cercle.peuples),
        "niveaux": niveaux,
        "paires": paires,
    }


def part_de_chance(
    *,
    bots: Sequence[str] = ("B3_ATTENTIF",),
    options: ConfigItems = (),
    tables: int = 48,
    pioches: int = 4,
    des: int = 4,
    repliques: int = 2,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Joue le plan croisé et rend un constat compact (schéma chance-v1).

    `bots` va du niveau le plus faible au plus fort : les écarts sont donnés entre voisins.
    """
    kinds = list(bots)
    if not kinds or len(set(kinds)) != len(kinds):
        raise ValueError("Donne un à plusieurs bots distincts, du plus faible au plus fort")
    for kind in kinds:
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    if pioches < 2 or des < 2 or not 1 <= repliques <= 8 or pioches > 64 or des > 64:
        raise ValueError("Il faut 2 à 64 pioches, 2 à 64 lancers de dés et 1 à 8 répliques")
    if "difficulty" in dict(options):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    diffs = tuple(difficulties)
    pools = table_pools(n_players=n_players)
    pas = len(pools) * len(diffs)
    plafond = len(diffs) * len(pools) * min(len(pool) for pool in pools)
    n_tables = (min(int(tables), plafond) // pas) * pas
    if n_tables < pas * 2:
        raise ValueError(f"Il faut au moins {pas * 2} tables (deux par taille et par difficulté)")
    minimum = min(n_tables, max(TABLES_MIN, pas * 2))

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    fiches: list[dict[str, Any]] = []
    arret = "TABLES_DEMANDEES"
    try:
        for debut in range(0, n_tables, pas):
            if debut >= minimum and time.perf_counter() - t0 >= budget_s:
                arret = "BUDGET_DE_TEMPS"
                break
            bloc = [pair_table(pools, diffs, i) for i in range(debut, debut + pas)]
            taches: list[_Tache] = []
            for j, (cercle, difficulte) in enumerate(bloc):
                for kind in kinds:
                    for p in range(pioches):
                        for d in range(des):
                            for r in range(repliques):
                                g_p, g_d, g_b = graines(base_seed, debut + j, p, d, r)
                                taches.append((cercle.circle_id, difficulte, g_p, g_d, g_b, kind, options))
            if pool is None:
                issues = [_jouer(t) for t in taches]
            else:
                issues = pool.map(_jouer, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
            par_table = pioches * des * repliques
            for j, (cercle, difficulte) in enumerate(bloc):
                base = j * len(kinds) * par_table
                fiches.append(
                    _fiche_de_table(
                        cercle,
                        difficulte,
                        {
                            kind: issues[base + q * par_table : base + (q + 1) * par_table]
                            for q, kind in enumerate(kinds)
                        },
                        kinds,
                        pioches,
                        des,
                        repliques,
                    )
                )
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    points = resumer(fiches, kinds)
    ic = intervalles(fiches, kinds, graine=base_seed)

    def mesure(cle: str, nd: int = 1) -> dict[str, Any]:
        bas, haut = ic[cle]
        v = points[cle]
        return {
            "valeur": None if math.isinf(v) else round(v, nd),
            "ic95": [None if math.isinf(bas) else round(bas, nd), None if math.isinf(haut) else round(haut, nd)],
        }

    def compositions(k: str) -> dict[str, Any]:
        return ecart_entre_compositions(
            points[f"{k}|var_moyennes_de_table"], points[f"{k}|bruit_moyennes_de_table"], int(points["ddl_tables"])
        )

    tailles = sorted({f["n"] for f in fiches})
    niveaux: dict[str, Any] = {}
    for k in kinds:
        niveaux[k] = {
            "score_pct_foret": mesure(f"{k}|moyenne_pct"),
            "score_arbres": mesure(f"{k}|moyenne_arbres", 2),
            "fins_anticipees_pct": mesure(f"{k}|fins_pct"),
            "chance_a_table_fixee_pct": mesure(f"{k}|chance_pct"),
            "chance_sans_fin_anticipee_pct": mesure(f"{k}|chance_tour7_pct"),
            "chance_a_table_fixee_arbres": {str(n): mesure(f"{k}|chance_arbres_N{n}") for n in tailles},
            "origine_de_la_chance_pct": {
                "pioche": mesure(f"{k}|part_pioche_pct"),
                "des": mesure(f"{k}|part_des_pct"),
                "rencontre_pioche_des": mesure(f"{k}|part_rencontre_pct"),
            },
            "bruit_propre_au_bot_pct": mesure(f"{k}|bruit_bot_pct") if repliques > 1 else None,
            "entre_tables": {
                "score_pct_par_taille": {str(n): mesure(f"{k}|moyenne_pct_N{n}") for n in tailles},
                "score_pct_par_difficulte": {d: mesure(f"{k}|moyenne_pct_{d}") for d in diffs},
                "ecart_type_entre_compositions_pct": compositions(k),
                # Sans marge, pas de mesure : avec deux tables par taille et difficulté, le
                # rééchantillonnage n'en garde qu'une et ne peut plus opposer « avec » et « sans » le Peuple.
                "presence_d_un_peuple_pct": {
                    p: mesure(f"{k}|presence_{p}_pct") for p in UNIVERSAL_ORDER if f"{k}|presence_{p}_pct" in ic
                },
            },
        }
    entre: dict[str, Any] = {}
    for bas, haut in itertools.pairwise(kinds):
        cle = f"{bas}>{haut}"
        entre[cle] = {
            "ecart_pct_foret": mesure(f"{cle}|ecart_pct"),
            "ecart_arbres": mesure(f"{cle}|ecart_arbres", 2),
            "ecart_en_ecarts_types_de_chance": mesure(f"{cle}|ecart_en_ecarts_types", 2),
            "superiorite_parties_separees_pct": mesure(f"{cle}|superiorite_separees_pct"),
            "superiorite_meme_tirage_pct": mesure(f"{cle}|superiorite_meme_tirage_pct"),
            "parties_par_equipe_pour_voir_l_ecart": mesure(f"{cle}|parties_pour_voir"),
        }
    return {
        "schema": SCHEMA,
        "question": question,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "plan": {
            "tables": len(fiches),
            "tables_demandees": n_tables,
            "arret": arret,
            "pioches": pioches,
            "des": des,
            "repliques": repliques,
            "tailles_de_table": [p[0].n_players for p in pools],
            "difficultes": list(diffs),
        },
        "niveaux": niveaux,
        "entre_niveaux": entre,
        "part_de_chance_sur_l_echelle_pct": mesure("echelle|part_chance_pct") if len(kinds) >= 2 else None,
        "paliers": sum(1 for e in entre.values() if (e["ecart_en_ecarts_types_de_chance"]["valeur"] or 0.0) >= 1.0),
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": len(fiches) * len(kinds) * pioches * des * repliques,
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def _txt_signe(m: dict[str, Any]) -> str:
    v, (bas, haut) = m["valeur"], m["ic95"]
    return f"{v:+.1f}" if bas is None or haut is None else f"{v:+.1f} [{bas:+.1f} ; {haut:+.1f}]"


def _txt(m: dict[str, Any], unite: str = "", nd: int = 0) -> str:
    v, (bas, haut) = m["valeur"], m["ic95"]
    if v is None:
        return "non mesurable"

    def f(x: float | None) -> str:
        return "?" if x is None else f"{x:.{nd}f}"

    return f"{f(v)}{unite} [{f(bas)} ; {f(haut)}]"


def render_chance(result: dict[str, Any]) -> str:
    """Constat texte, quelques lignes par niveau."""
    plan = result["plan"]
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Part de la chance : {plan['tables']} tables ({', '.join(str(n) for n in plan['tailles_de_table'])} joueurs ; "
        f"{', '.join(plan['difficultes'])}) × {plan['pioches']} pioches × {plan['des']} lancers de dés × "
        f"{plan['repliques']} répliques"
        + (
            f" — arrêté par le budget de temps avant les {plan['tables_demandees']} tables demandées"
            if plan["arret"] == "BUDGET_DE_TEMPS"
            else ""
        )
    )
    lines.append("Jeu : " + ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in result["jeu"].items()))
    for k, niv in result["niveaux"].items():
        arbres = niv["chance_a_table_fixee_arbres"]
        ori = niv["origine_de_la_chance_pct"]
        et = niv["entre_tables"]
        bruit = niv["bruit_propre_au_bot_pct"]
        lines.append(
            f"{k} : {niv['score_pct_foret']['valeur']} % de forêt en moyenne "
            f"({niv['score_arbres']['valeur']} arbres), fins anticipées {niv['fins_anticipees_pct']['valeur']} %"
        )
        lines.append(
            f"- Chance, à table fixée : ±{_txt(niv['chance_a_table_fixee_pct'], nd=1)} points de forêt d'une partie à l'autre, soit "
            + ", ".join(f"±{arbres[n]['valeur']} arbres à {n} joueurs" for n in arbres)
        )
        lines.append(
            f"- D'où elle vient : pioche {_txt(ori['pioche'], ' %')}, dés {_txt(ori['des'], ' %')}, "
            f"rencontre des deux {_txt(ori['rencontre_pioche_des'], ' %')}"
            + (" (bruit du bot compris, faute de répliques)" if bruit is None else "")
            + f" ; si toute partie allait au Tour 7 : ±{_txt(niv['chance_sans_fin_anticipee_pct'], nd=1)} points"
        )
        if bruit is not None:
            lines.append(
                f"- Bruit propre au bot (même tirage rejoué) : ±{_txt(bruit, nd=1)} points ; ce n'est pas de la chance"
            )
        lines.append(
            "- Entre tables : "
            + ", ".join(f"{n} j. {m['valeur']} %" for n, m in et["score_pct_par_taille"].items())
            + " ; "
            + ", ".join(f"{d} {m['valeur']} %" for d, m in et["score_pct_par_difficulte"].items())
            + f" ; à taille et difficulté égales, les compositions s'écartent de ±{_txt(et['ecart_type_entre_compositions_pct'], nd=1)} points"
        )
        if et["presence_d_un_peuple_pct"]:
            lines.append(
                "- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : "
                + ", ".join(f"{p} {_txt_signe(m)}" for p, m in et["presence_d_un_peuple_pct"].items())
            )
        else:
            lines.append(
                "- Présence d'un Peuple : non donnée, ce plan ne permet pas de lui calculer une marge"
                " (il faut au moins trois tables par taille et difficulté, et des tables sans ce Peuple)"
            )
    if result["entre_niveaux"]:
        lines.append("Entre niveaux, sur les mêmes tables et les mêmes tirages :")
        for cle, e in result["entre_niveaux"].items():
            bas, haut = cle.split(">")
            n = e["parties_par_equipe_pour_voir_l_ecart"]
            voir = (
                "aucun écart à voir"
                if n["valeur"] is None
                else f"{max(1, math.ceil(n['valeur']))} partie(s) par équipe pour voir l'écart 4 fois sur 5"
            )
            lines.append(
                f"- {bas} -> {haut} : {e['ecart_pct_foret']['valeur']:+} points de forêt "
                f"[{e['ecart_pct_foret']['ic95'][0]:+} ; {e['ecart_pct_foret']['ic95'][1]:+}] "
                f"({e['ecart_arbres']['valeur']:+} arbres), soit {e['ecart_en_ecarts_types_de_chance']['valeur']} fois la chance d'une partie ; "
                f"{haut} fait mieux dans {_txt(e['superiorite_parties_separees_pct'], ' %')} des parties séparées "
                f"({e['superiorite_meme_tirage_pct']['valeur']} % sur le même tirage) ; {voir}"
            )
        part = result["part_de_chance_sur_l_echelle_pct"]
        lines.append(
            f"- Part de chance sur cette échelle : {_txt(part, ' %')} de la variance du score "
            f"(le reste est le niveau des joueurs) ; {result['paliers']} palier(s) d'au moins une fois la chance"
        )
    tr = result["tracabilite"]
    lines.append(
        f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s"
    )
    return "\n".join(lines)


__all__ = [
    "SCHEMA",
    "TABLES_MIN",
    "composantes",
    "ecart_entre_compositions",
    "graines",
    "intervalles",
    "khi2_quantile",
    "part_de_chance",
    "render_chance",
    "resumer",
    "superiorite",
    "tirage_mixte",
]
