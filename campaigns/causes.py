"""Cause des défaites : où passent les arbres, et ce que devient chaque machine piochée.

Trois comptabilités exactes, à la fin officielle de la partie :

- le grand livre des arbres, pour 100 arbres au départ : debout, repoussés au Décompte (ces deux
  lignes font le score), restés souches, retirés par une Percée ordinaire, retirés par une Coupe rase ;
- l'entonnoir des menaces, pour 100 machines piochées : parée, piégée, altérée, étouffée (à
  l'Engagement, par un Rêve, par le Toucan), captive de l'Anaconda, arrivée sur un rayon rasé,
  Percée ordinaire, Coupe rase ;
- la géographie des pertes, pour 100 arbres au départ : le bois retiré par cause (Coupe rase au
  cœur, Coupe rase devant Le Patron, Bulldozer, Abatteuse), par rang et par tour, la part des cœurs
  tombés, et la défense présente au moment de chaque Percée.

Les deux premières viennent des compteurs du moteur. La troisième vient d'un observateur branché
sur le crochet d'invariants du moteur (`Geographe`) : il compare la forêt avant et après chaque
Percée, sans rien changer au moteur. Ses totaux retrouvent ceux des compteurs.

Chaque ligne des deux premières comptabilités somme à 100. Plusieurs « bras » jouent les mêmes
tables et les mêmes tirages : des niveaux de joueurs, ou le même bot sur le jeu de base et sur une
variante. Les écarts entre bras sont mesurés partie par partie : ils disent par où une bonne équipe,
ou une règle, gagne ses arbres.
"""

from __future__ import annotations

import itertools
import json
import multiprocessing as mp
import platform
import re
import time
from collections.abc import Sequence
from typing import Any

from bots import AGENT_KINDS, make_agent
from campaigns.labo import ConfigItems, _jsonable, pair_table, table_pools
from campaigns.runner_s5 import _git_head_sha
from campaigns.stats import (
    benjamini_hochberg,
    cluster_stats,
    compute_engine_bots_sha256,
)
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, CircleSpec
from engine.core import play_game
from engine.rng import MACHINE_ABATTEUSE, GameScenario
from engine.state import TAC_AU_LOIN, TAC_SUR_PLACE, GameConfig, GameState

SCHEMA = "causes-v2"
FDR = 0.10  # part tolérée de fausses découvertes parmi les écarts dits « établis » d'un contraste
LIGNES_MAX = 14  # écarts établis affichés dans le constat texte, du plus grand au plus petit
PARTIES_MIN = 24  # premier regard, toujours joué

ARBRES: tuple[tuple[str, str], ...] = (
    ("debout", "debout"),
    ("repousses", "repoussés au Décompte"),
    ("restes_souches", "restés souches"),
    ("retires_percee", "retirés par une Percée"),
    ("retires_coupe_rase", "retirés par une Coupe rase"),
)
MACHINES: tuple[tuple[str, str], ...] = (
    ("paree", "parées"),
    ("piegee", "piégées"),
    ("alteree", "altérées"),
    ("etouffee_engagement", "étouffées à l'Engagement"),
    ("etouffee_reve", "étouffées par un Rêve"),
    ("etouffee_toucan", "étouffées par le Toucan"),
    ("captive", "captives de l'Anaconda"),
    ("rayon_rase", "arrivées sur un rayon rasé"),
    ("percee", "Percées ordinaires"),
    ("coupe_rase", "Coupes rases"),
)
AUTRES: tuple[tuple[str, str], ...] = (
    ("score", "score en % de forêt"),
    ("machines", "machines piochées par partie"),
    ("infiltres", "Infiltrés piochés par partie"),
    ("tuiles", "tuiles bâties par partie"),
    ("fin_anticipee", "fins anticipées en %"),
)
CAUSES: tuple[tuple[str, str], ...] = (
    ("cr_coeur", "retirés par une Coupe rase au cœur"),
    ("cr_patron", "retirés par une Coupe rase devant Le Patron, hors du cœur"),
    ("retires_bulldozer", "retirés par le Bulldozer"),
    ("retires_abatteuse", "retirés par l'Abatteuse"),
)
RANGS: tuple[tuple[str, str], ...] = tuple((f"retires_rang{r}", f"retirés au rang {r}") for r in range(1, 6))
TOURS: tuple[tuple[str, str], ...] = tuple((f"retires_t{t}", f"retirés au Tour {t}") for t in range(1, 8))
DEFENSE: tuple[tuple[str, str], ...] = (
    ("couches", "arbres couchés en souches par l'Abatteuse"),
    ("coeurs_tombes", "cœurs tombés, en % des rayons"),
    ("n_coeur", "Coupes rases au cœur par partie"),
    ("n_coeur_sans_defense", "Coupes rases au cœur sans aucune défense, par partie"),
    ("n_coeur_a_un_point", "Coupes rases au cœur à un point de défense près, par partie"),
    ("n_coeur_au_loin", "Coupes rases au cœur sous la Tactique Au loin, par partie"),
    ("n_ordinaires", "Percées hors du cœur par partie"),
    ("n_ordinaires_sans_defense", "Percées hors du cœur sans aucune défense, par partie"),
)
GEOGRAPHIE: tuple[tuple[str, str], ...] = (*CAUSES, *RANGS, *TOURS, *DEFENSE)
CLES: tuple[str, ...] = tuple(k for k, _ in (*ARBRES, *MACHINES, *AUTRES, *GEOGRAPHIE))
_LIBELLES: dict[str, str] = dict((*ARBRES, *MACHINES, *AUTRES, *GEOGRAPHIE))
_PERCEE = re.compile(r"4B\.c(\d)\.(\d+)\.(\w+)\.percee")
# Par rayon et par parcelle : (arbres debout, souches, pions de défense, dont Insectes), puis le rayon du Patron
_Photo = tuple[tuple[tuple[tuple[int, int, int, int], ...], ...], int | None]

_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}

# Tâche picklable : (cercle, difficulté, graine de tirage, graine de bot, bot, options)
_Tache = tuple[int, str, int, int, str, ConfigItems]


class Geographe:
    """Observe chaque Percée par le crochet d'invariants du moteur : où, quand, sous quelle défense.

    Le moteur appelle le crochet après chaque machine résolue à l'Assaut. L'observateur garde la
    photo de la forêt prise à l'appel précédent : la parcelle qui a changé est celle de la Percée,
    et ce qu'elle portait avant dit la défense présente. Le Seuil est recalculé comme le moteur le
    fait (chiffre gravé, Tactique, Guêpier #18, Guerrière #21) ; `desaccords` compte les Percées
    où cette reconstitution aurait dû parer : il doit rester à zéro, et un test le vérifie.
    """

    def __init__(self) -> None:
        self._avant: _Photo | None = None
        self.retires: dict[str, int] = dict.fromkeys((k for k, _ in (*CAUSES, *RANGS, *TOURS)), 0)
        self.couches = 0
        self.n_coeur = 0
        self.n_coeur_sans_defense = 0
        self.n_coeur_a_un_point = 0
        self.n_coeur_au_loin = 0
        self.n_ordinaires = 0
        self.n_ordinaires_sans_defense = 0
        self.desaccords = 0

    @staticmethod
    def _photo(etat: GameState) -> _Photo:
        return (
            tuple(
                tuple(
                    (p.arbres_debout, p.souches, len(p.defenseurs) + p.insectes + (1 if p.duel else 0), p.insectes)
                    for p in r.parcelles
                )
                for r in etat.rayons
            ),
            etat.patron_ray,
        )

    def __call__(self, label: str, etat: GameState) -> None:
        if not label.startswith("4"):
            return
        trouve = _PERCEE.fullmatch(label)
        if trouve is not None and self._avant is not None:
            self._percee(int(trouve.group(1)), int(trouve.group(2)), trouve.group(3), etat)
        self._avant = self._photo(etat)

    def _percee(self, case: int, siege: int, machine: str, etat: GameState) -> None:
        assert self._avant is not None
        avant, patron = self._avant
        rayon = etat.rayons[siege]
        rang = next(
            (
                p.rang
                for p in rayon.parcelles
                if avant[siege][p.rang - 1][:2] != (p.arbres_debout, p.souches)
            ),
            rayon.machine(machine).pos,
        )
        if not 1 <= rang <= 5:
            return
        arbres, souches, pions, insectes = avant[siege][rang - 1]
        parcelle = rayon.parcel(rang)
        perdus = (arbres + souches) - (parcelle.arbres_debout + parcelle.souches)
        tactique = etat.tactic_at(case)
        correction = tactique.mod_seuil
        if correction > 0 and tactique.name == TAC_SUR_PLACE and etat.is_tile_power_active("#18") and insectes >= 1:
            correction = 0
        seuil = max(1, parcelle.chiffre_grave + correction)
        defense = pions
        if etat.is_tile_power_active_on_ray("#21", siege):
            guerriere = etat.tiles["#21"]
            defense += len(guerriere.occupants) + (1 if guerriere.tambour else 0)
        if defense >= seuil:
            self.desaccords += 1
        au_coeur = rang == 5
        if au_coeur:
            cause = "cr_coeur"
            self.n_coeur += 1
            self.n_coeur_sans_defense += defense == 0
            self.n_coeur_a_un_point += seuil - defense == 1
            self.n_coeur_au_loin += tactique.name == TAC_AU_LOIN
        else:
            cause = "cr_patron" if patron == siege else ("retires_abatteuse" if machine == MACHINE_ABATTEUSE else "retires_bulldozer")
            self.n_ordinaires += 1
            self.n_ordinaires_sans_defense += defense == 0
            if perdus == 0:
                self.couches += max(0, parcelle.souches - souches)
        self.retires[cause] += perdus
        self.retires[f"retires_rang{rang}"] += perdus
        self.retires[f"retires_t{etat.tour}"] += perdus

    def fiche(self, n_joueurs: int) -> dict[str, float]:
        """Les lignes de géographie d'une partie. Le bois est en % des arbres du départ."""
        foret = 11.0 * n_joueurs
        return {
            **{k: 100.0 * v / foret for k, v in self.retires.items()},
            "couches": 100.0 * self.couches / foret,
            "coeurs_tombes": 100.0 * self.n_coeur / n_joueurs,
            "n_coeur": float(self.n_coeur),
            "n_coeur_sans_defense": float(self.n_coeur_sans_defense),
            "n_coeur_a_un_point": float(self.n_coeur_a_un_point),
            "n_coeur_au_loin": float(self.n_coeur_au_loin),
            "n_ordinaires": float(self.n_ordinaires),
            "n_ordinaires_sans_defense": float(self.n_ordinaires_sans_defense),
        }


def fiche_de_partie(etat: GameState, fin: Any, geographe: Geographe | None = None) -> dict[str, float]:
    """Les comptabilités d'une partie finie. Les arbres sont en % des arbres du départ.

    Sans observateur, les lignes de géographie valent zéro.
    """
    m = etat.metrics
    foret = 11.0 * etat.config.n_players
    machines = float(m.draws_machine)

    def part(n: int) -> float:
        return 100.0 * n / machines if machines > 0.0 else 0.0

    return {
        **(geographe or Geographe()).fiche(etat.config.n_players),
        "debout": 100.0 * fin.arbres_debout / foret,
        "repousses": 100.0 * fin.conversions_effectives / foret,
        "restes_souches": 100.0 * (fin.souches - fin.conversions_effectives) / foret,
        "retires_percee": 100.0 * (m.souches_retirees_ordinaire + m.arbres_retires_ordinaire) / foret,
        "retires_coupe_rase": 100.0 * (m.arbres_retires_coupe_rase + m.souches_retirees_coupe_rase) / foret,
        "paree": part(m.m_fate_parade),
        "piegee": part(m.m_fate_piegee),
        "alteree": part(m.m_fate_alteree),
        "etouffee_engagement": part(m.m_fate_etouffe_engagement),
        "etouffee_reve": part(m.m_fate_etouffe_reve),
        "etouffee_toucan": part(m.m_fate_etouffe_toucan),
        "captive": part(m.m_fate_captif_anaconda),
        "rayon_rase": part(m.m_fate_rayon_rase),
        "percee": part(m.m_fate_percee_ordinaire),
        "coupe_rase": part(m.m_fate_percee_coupe_rase),
        "score": 100.0 * fin.score_final / foret,
        "machines": machines,
        "infiltres": float(m.draws_infiltre),
        "tuiles": float(len(m.tile_built_turn)),
        "fin_anticipee": 100.0 if fin.tour_fin < 7 else 0.0,
    }


def _jouer(tache: _Tache) -> tuple[float, ...]:
    cid, difficulte, g_tirage, g_bot, kind, options = tache
    cercle = _CIRCLES_BY_ID[cid]
    kw: dict[str, Any] = dict(options)
    neutralisees = frozenset(kw.pop("neutralized_tiles", ()))
    if kind == "B0_FORET_SANS_DEFENSE":
        kw.setdefault("no_defenders_mode", True)
    if kind == "H1_PARAVENTS_OUVERTS":
        kw.setdefault("open_paravents_bound", True)
    etat = GameState(
        GameConfig(peuples=cercle.peuples, difficulty=difficulte, neutralized_tiles=neutralisees, **kw)
    )
    geographe = Geographe()
    fin = play_game(
        etat, GameScenario.generate(g_tirage), make_agent(kind, bot_seed=g_bot), check_invariants=False, invariant_hook=geographe
    )
    fiche = fiche_de_partie(etat, fin, geographe)
    return tuple(fiche[k] for k in CLES)


def valeurs_q(deltas: dict[str, list[float]]) -> dict[str, float]:
    """Valeur q de Benjamini-Hochberg de chaque ligne d'un contraste ; une ligne sans aucun écart n'en a pas."""
    vivantes = [cle for cle, d in deltas.items() if len(d) >= 2 and any(x != 0.0 for x in d)]
    return dict(zip(vivantes, benjamini_hochberg([cluster_stats(deltas[cle])[4] for cle in vivantes]), strict=True))


def _defense(bras: dict[str, Any]) -> dict[str, float | None]:
    """Parts tirées des comptes par partie : un rapport de moyennes, sans intervalle."""

    def part(haut: str, bas: str) -> float | None:
        n = bras[bas]["valeur"]
        return round(100.0 * bras[haut]["valeur"] / n, 0) if n > 0.0 else None

    return {
        "coeur_sans_defense_pct": part("n_coeur_sans_defense", "n_coeur"),
        "coeur_a_un_point_pct": part("n_coeur_a_un_point", "n_coeur"),
        "coeur_au_loin_pct": part("n_coeur_au_loin", "n_coeur"),
        "ordinaires_sans_defense_pct": part("n_ordinaires_sans_defense", "n_ordinaires"),
    }


def _mesure(valeurs: Sequence[float], nd: int = 1) -> dict[str, Any]:
    moy, _se, bas, haut, _p = cluster_stats(valeurs)
    if len(valeurs) < 2:
        return {"valeur": round(moy, nd), "ic95": [None, None]}
    return {"valeur": round(moy, nd), "ic95": [round(bas, nd), round(haut, nd)]}


def causes_des_defaites(
    *,
    bots: Sequence[str] = ("B3_ATTENTIF",),
    options: ConfigItems = (),
    variante: ConfigItems = (),
    parties: int = 192,
    budget_s: float = 120.0,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    workers: int = 2,
    base_seed: int = 20261223,
    question: str = "",
) -> dict[str, Any]:
    """Joue les bras sur les mêmes parties et rend les deux comptabilités (schéma causes-v1).

    Sans variante, les bras sont les bots, et les écarts sont donnés entre bots voisins. Avec une
    variante, chaque bot joue le jeu de base puis la variante, et l'écart est variante moins base.
    """
    kinds = list(bots)
    if not kinds or len(set(kinds)) != len(kinds):
        raise ValueError("Donne un à plusieurs bots distincts")
    for kind in kinds:
        if kind not in AGENT_KINDS:
            raise ValueError(f"Bot inconnu : {kind!r}. Bots : {', '.join(AGENT_KINDS)}")
    if "difficulty" in dict(options) or "difficulty" in dict(variante):
        raise ValueError("La difficulté se choisit avec --difficulte, pas dans les options")
    if parties < 2:
        raise ValueError("Il faut au moins 2 parties par bras")
    diffs = tuple(difficulties)
    pools = table_pools(n_players=n_players)
    pas = len(pools) * len(diffs)
    n_parties = max(pas, (int(parties) // pas) * pas)
    minimum = min(n_parties, max(pas, (PARTIES_MIN // pas) * pas))
    jeu_variante = tuple(sorted({**dict(options), **dict(variante)}.items()))
    if variante:
        bras = [(f"{k} / jeu de base", k, options) for k in kinds] + [(f"{k} / variante", k, jeu_variante) for k in kinds]
        ecarts = [(f"{k} / jeu de base", f"{k} / variante") for k in kinds]
    else:
        bras = [(k, k, options) for k in kinds]
        ecarts = list(itertools.pairwise(kinds))

    t0 = time.perf_counter()
    n_workers = max(1, int(workers))
    pool = mp.Pool(processes=n_workers) if n_workers > 1 else None
    fiches: dict[str, list[tuple[float, ...]]] = {nom: [] for nom, _, _ in bras}
    joues = 0
    arret = "PARTIES_DEMANDEES"
    try:
        for debut in range(0, n_parties, pas):
            if debut >= minimum and time.perf_counter() - t0 >= budget_s:
                arret = "BUDGET_DE_TEMPS"
                break
            taches: list[_Tache] = []
            for i in range(debut, debut + pas):
                cercle, difficulte = pair_table(pools, diffs, i)
                g_tirage = base_seed * 1_000_003 + i * 7919 + 101
                g_bot = base_seed * 1_000_033 + i * 104_729 + 103
                taches.extend((cercle.circle_id, difficulte, g_tirage, g_bot, kind, opts) for _, kind, opts in bras)
            if pool is None:
                issues = [_jouer(t) for t in taches]
            else:
                issues = pool.map(_jouer, taches, chunksize=max(1, len(taches) // (n_workers * 8)))
            for q, issue in enumerate(issues):
                fiches[bras[q % len(bras)][0]].append(issue)
            joues += pas
    finally:
        if pool is not None:
            pool.close()
            pool.join()

    def colonne(nom: str, cle: str) -> list[float]:
        k = CLES.index(cle)
        return [f[k] for f in fiches[nom]]

    par_bras = {nom: {cle: _mesure(colonne(nom, cle)) for cle in CLES} for nom, _, _ in bras}
    for nom, _, _ in bras:
        par_bras[nom]["defense"] = _defense(par_bras[nom])
    entre: dict[str, Any] = {}
    for a, b in ecarts:
        # Un contraste compare une quarantaine de lignes : « établi » demande que l'intervalle exclue
        # zéro et que la ligne passe le contrôle de Benjamini-Hochberg sur l'ensemble du contraste.
        deltas = {cle: [y - x for x, y in zip(colonne(a, cle), colonne(b, cle), strict=True)] for cle in CLES}
        q_de = valeurs_q(deltas)
        lignes: dict[str, Any] = {}
        for cle in CLES:
            m = _mesure(deltas[cle])
            bas, haut = m["ic95"]
            q = q_de.get(cle)
            lignes[cle] = {
                **m,
                "q": None if q is None else round(q, 4),
                "etabli": bas is not None and haut is not None and (bas > 0.0 or haut < 0.0) and q is not None and q <= FDR,
            }
        entre[f"{a} -> {b}"] = lignes
    return {
        "schema": SCHEMA,
        "question": question,
        "jeu": {k: _jsonable(v) for k, v in options} or {"jeu": "v1.0-rc5 par défaut"},
        "variante": {k: _jsonable(v) for k, v in variante} or None,
        "plan": {
            "parties_par_bras": joues,
            "parties_demandees": n_parties,
            "arret": arret,
            "tailles_de_table": [pl[0].n_players for pl in pools],
            "difficultes": list(diffs),
        },
        "bras": par_bras,
        "ecarts": entre,
        "tracabilite": {
            "commit": _git_head_sha(),
            "engine_bots_sha256": compute_engine_bots_sha256()[:16],
            "python": f"{platform.python_implementation()} {platform.python_version()}",
            "workers": n_workers,
            "graine": base_seed,
            "parties": joues * len(bras),
            "secondes": round(time.perf_counter() - t0, 1),
        },
    }


def render_causes(result: dict[str, Any]) -> str:
    """Constat texte : deux lignes par bras, puis les écarts établis."""
    plan = result["plan"]
    lines: list[str] = []
    if result["question"]:
        lines.append(f"Question : {result['question']}")
    lines.append(
        f"Cause des défaites : {plan['parties_par_bras']} parties par bras, mêmes tables et mêmes tirages"
        + (f" — arrêté par le budget de temps avant les {plan['parties_demandees']} parties demandées" if plan["arret"] == "BUDGET_DE_TEMPS" else "")
    )

    def jeu(d: dict[str, Any]) -> str:
        return ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if k != "jeu" else str(v) for k, v in d.items())

    lines.append("Jeu : " + jeu(result["jeu"]) + (f" ; variante : {jeu(result['variante'])}" if result["variante"] else ""))
    for nom, b in result["bras"].items():
        lines.append(
            f"{nom} — sur 100 arbres au départ : "
            + ", ".join(f"{b[k]['valeur']} {lib}" for k, lib in ARBRES)
            + f" (score {b['score']['valeur']} % ; fins anticipées {b['fin_anticipee']['valeur']} % ; {b['tuiles']['valeur']} tuiles bâties)"
        )
        lines.append(
            f"{nom} — sur 100 machines piochées ({b['machines']['valeur']} par partie) : "
            + ", ".join(f"{b[k]['valeur']} {lib}" for k, lib in MACHINES if b[k]["valeur"] >= 0.05)
        )
        d = b["defense"]
        lines.append(
            f"{nom} — bois retiré, sur 100 arbres au départ : Coupe rase au cœur {b['cr_coeur']['valeur']}, devant Le Patron "
            f"{b['cr_patron']['valeur']}, Bulldozer {b['retires_bulldozer']['valeur']}, Abatteuse {b['retires_abatteuse']['valeur']} ; "
            "rangs 1 à 5 : " + " / ".join(str(b[k]["valeur"]) for k, _ in RANGS) + " ; "
            "Tours 1 à 7 : " + " / ".join(str(b[k]["valeur"]) for k, _ in TOURS)
        )
        lines.append(
            f"{nom} — cœurs tombés : {b['coeurs_tombes']['valeur']} % des rayons"
            + (
                ""
                if d["coeur_sans_defense_pct"] is None
                else f", dont {d['coeur_sans_defense_pct']:.0f} % sans aucune défense, {d['coeur_a_un_point_pct']:.0f} % à un point de défense près, "
                f"et {d['coeur_au_loin_pct']:.0f} % sous la Tactique Au loin"
            )
            + (
                ""
                if d["ordinaires_sans_defense_pct"] is None
                else f" ; hors du cœur, {d['ordinaires_sans_defense_pct']:.0f} % des Percées frappent une parcelle sans défense"
            )
        )
    for titre, e in result["ecarts"].items():
        etablis = sorted((k for k in CLES if e[k]["etabli"]), key=lambda k: -abs(e[k]["valeur"]))
        if etablis:
            lines.append(f"Écarts établis, {titre} (au plus {FDR:.0%} de fausses découvertes) :")
            lines.extend(
                f"- {_LIBELLES[k]} : {e[k]['valeur']:+} [{e[k]['ic95'][0]:+} ; {e[k]['ic95'][1]:+}]"
                for k in etablis[:LIGNES_MAX]
            )
            if len(etablis) > LIGNES_MAX:
                lines.append(f"- et {len(etablis) - LIGNES_MAX} autres lignes établies, plus petites (JSON complet)")
        else:
            lines.append(f"Écarts établis, {titre} : aucun")
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, {tr['python']}, {tr['parties']} parties, {tr['secondes']} s")
    return "\n".join(lines)


__all__ = [
    "ARBRES",
    "CAUSES",
    "CLES",
    "FDR",
    "GEOGRAPHIE",
    "MACHINES",
    "RANGS",
    "SCHEMA",
    "TOURS",
    "Geographe",
    "causes_des_defaites",
    "fiche_de_partie",
    "render_causes",
    "valeurs_q",
]
