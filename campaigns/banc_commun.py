"""Banc commun : les mêmes mesures, sur les mêmes tables et les mêmes tirages, pour toute branche.

Ce module ne dépend que du moteur (`engine/`), des bots (`bots/`) et de `campaigns/temoins.py`.
Il ne lit aucun module de campagne : copié tel quel sur une autre branche du dépôt, il y mesure les
bots de cette branche exactement comme ici. Fichiers du banc :
`campaigns/banc_commun.py`, `campaigns/competence.py`, `campaigns/temoins.py`, `scripts/banc.py`
et `tests/temoins_rc5.json`.

Il n'a pas de budget de temps : les tailles sont fixes, pour que deux branches jouent exactement
les mêmes parties. Les chiffres ne dépendent ni de la machine ni du nombre de processus.
"""

from __future__ import annotations

import hashlib
import multiprocessing as mp
import platform
import subprocess
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bots import AGENT_KINDS, make_agent
from engine import GameConfig, GameScenario, GameState, play_game
from engine.assises import ALL_197_CIRCLES, DIFFICULTIES, CircleSpec
from engine.catalog import ALL_TILE_IDS

# v2 : l'épreuve relaie la confirmation de 2e vague et prend autant de positions par taille de
# table ; l'échelle compte B5. v3 : l'épreuve joue toutes ses positions (les versions 1 et 2
# l'arrêtaient au bout de 120 s, donc plus ou moins tôt selon la machine).
# v4, après relecture indépendante : chaque taille de table alterne les deux difficultés dans tout
# début de la liste des départs ; l'épreuve interroge les bots avec la vue exacte du moment de la
# pose, écarte les positions situées après une fin anticipée, donne un plancher et un plafond, et
# dit combien de sièges elle a retenus ; l'empreinte couvre le catalogue ; les deux bornes
# (forêt sans défense, paravents ouverts) jouent avec leur réglage.
# Deux bancs de versions différentes ne se comparent pas.
SCHEMA = "banc-commun-v4"
ROOT = Path(__file__).resolve().parent.parent
NIVEAUX: tuple[str, ...] = (
    "B0_UNIFORME",
    "B1_DEBUTANT",
    "B2_FAMILIAL",
    "B3_ATTENTIF",
    "B4_EXPERT",
    "B5_QUASI_OPTIMAL",
)
CANDIDATS: tuple[str, ...] = ("B0_UNIFORME", "B3_ATTENTIF", "B4_EXPERT")
# (parties par niveau, positions de l'épreuve, mondes par cas, tirages essayés par position)
TAILLES: dict[str, tuple[int, int, int, int]] = {
    "essai": (24, 8, 4, 1500),
    "court": (96, 120, 12, 6000),
    "complet": (394, 800, 16, 12000),
}
_CIRCLES_BY_ID: dict[int, CircleSpec] = {c.circle_id: c for c in ALL_197_CIRCLES}
_T975_PETITS: dict[int, float] = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776}


def t975(df: int) -> float:
    """Quantile de Student à 97,5 % (développement de Cornish-Fisher ; exact à 0,01 près dès 5)."""
    if df <= 0:
        return 0.0
    if df in _T975_PETITS:
        return _T975_PETITS[df]
    z, d = 1.959964, float(df)
    return (
        z
        + (z**3 + z) / (4.0 * d)
        + (5.0 * z**5 + 16.0 * z**3 + 3.0 * z) / (96.0 * d * d)
        + (3.0 * z**7 + 19.0 * z**5 + 17.0 * z**3 - 15.0 * z) / (384.0 * d**3)
    )


def moyenne_ic(values: Sequence[float]) -> dict[str, Any]:
    """Moyenne et intervalle à 95 % ; l'intervalle vaut None avec moins de 2 valeurs."""
    n = len(values)
    mean = sum(values) / float(n)
    if n < 2:
        return {"moyenne": round(mean, 3), "ic95": None}
    var = sum((v - mean) ** 2 for v in values) / float(n - 1)
    half = t975(n - 1) * (var / float(n)) ** 0.5
    return {"moyenne": round(mean, 3), "ic95": [round(mean - half, 3), round(mean + half, 3)]}


def departs(tuiles: Sequence[str] = ()) -> list[tuple[CircleSpec, str]]:
    """Les 394 départs (table, difficulté), dans un ordre dont tout début est équilibré.

    Les tailles de table alternent et, dans chaque taille, les tables sont prises à pas régulier.
    La difficulté alterne d'une table à la suivante dans chaque taille, avec un décalage d'une
    taille à l'autre : tout début de la liste mêle les deux difficultés à chaque taille. Le second
    passage reprend chaque table avec l'autre difficulté. Avec `tuiles`, seules les tables qui
    contiennent au moins une de ces tuiles sont gardées.
    """
    par_taille: list[list[CircleSpec]] = []
    for n in sorted({c.n_players for c in ALL_197_CIRCLES}):
        pool = sorted((c for c in ALL_197_CIRCLES if c.n_players == n), key=lambda c: c.circle_id)
        pas = next(p for p in range(max(1, round(len(pool) * 0.618)), len(pool) + 1) if _premiers(p, len(pool)))
        par_taille.append([pool[(i * pas) % len(pool)] for i in range(len(pool))])
    if tuiles:
        par_taille = [[c for c in p if set(tuiles) & set(c.active_tiles)] for p in par_taille]
        par_taille = [p for p in par_taille if p]
    n_diff = len(DIFFICULTIES)
    out: list[tuple[CircleSpec, str]] = []
    for passe in range(n_diff):
        for rang in range(max((len(p) for p in par_taille), default=0)):
            out.extend(
                (p[rang], DIFFICULTIES[(rang + slot + passe) % n_diff])
                for slot, p in enumerate(par_taille)
                if rang < len(p)
            )
    return out


def _premiers(a: int, b: int) -> bool:
    while b:
        a, b = b, a % b
    return a == 1


def empreinte_du_code(root: Path = ROOT) -> str:
    """Empreinte du moteur, des bots et du catalogue de la branche mesurée."""
    h = hashlib.sha256()
    for path in [
        *sorted((root / "engine").glob("*.py")),
        *sorted((root / "bots").glob("*.py")),
        *sorted((root / "contracts").glob("*.json")),
    ]:
        h.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()[:16]


def commit_courant(root: Path = ROOT) -> str:
    try:
        done = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=root, check=True, capture_output=True, text=True
        )
    except (OSError, subprocess.CalledProcessError):
        return "inconnu"
    return done.stdout.strip()


_Partie = tuple[int, str, str, int, int]


def _jouer(task: _Partie) -> tuple[int, bool, tuple[str, ...], float]:
    cid, difficulty, kind, sc_seed, bot_seed = task
    circle = _CIRCLES_BY_ID[cid]
    # Les deux bornes du panel sont des réglages de la table, pas seulement des bots
    state = GameState(
        GameConfig(
            peuples=circle.peuples,
            difficulty=difficulty,
            no_defenders_mode=kind == "B0_FORET_SANS_DEFENSE",
            open_paravents_bound=kind == "H1_PARAVENTS_OUVERTS",
        )
    )
    t0 = time.perf_counter()
    res = play_game(state, GameScenario.generate(sc_seed), make_agent(kind, bot_seed=bot_seed), check_invariants=False)
    return (
        res.score_final,
        res.tour_fin < 7,
        tuple(sorted(state.metrics.tile_built_turn)),
        time.perf_counter() - t0,
    )


def echelle(niveaux: Sequence[str], parties: int, *, workers: int, graine: int) -> dict[str, Any]:
    """Score officiel de chaque niveau, sur les mêmes départs et les mêmes tirages."""
    starts = departs()
    plan = [starts[i % len(starts)] for i in range(parties)]
    out: dict[str, Any] = {}
    pool = mp.Pool(processes=workers) if workers > 1 else None
    try:
        for kind in niveaux:
            if kind not in AGENT_KINDS:
                out[kind] = {"absent": True}
                continue
            tasks: list[_Partie] = [
                (c.circle_id, d, kind, graine * 1_000_003 + i * 7919, graine * 1_000_033 + i * 104_729 + 17)
                for i, (c, d) in enumerate(plan)
            ]
            res = [_jouer(t) for t in tasks] if pool is None else pool.map(_jouer, tasks, chunksize=4)
            scores = [r[0] for r in res]
            pct = [100.0 * r[0] / float(11 * c.n_players) for r, (c, _) in zip(res, plan, strict=True)]
            offertes = {t: sum(t in c.active_tiles for c, _ in plan) for t in ALL_TILE_IDS}
            baties = {t: sum(t in r[2] for r in res) for t in ALL_TILE_IDS}
            out[kind] = {
                "parties": parties,
                "score_arbres": moyenne_ic([float(s) for s in scores]),
                "score_pct_foret": moyenne_ic(pct),
                "fins_anticipees_pct": round(100.0 * sum(r[1] for r in res) / float(parties), 1),
                "tuiles_baties_par_partie": round(sum(len(r[2]) for r in res) / float(parties), 2),
                "parties_par_seconde_et_par_coeur": round(parties / max(1e-9, sum(r[3] for r in res)), 2),
                "tuile_batie_pct": {
                    t: round(100.0 * baties[t] / float(offertes[t]), 1) for t in ALL_TILE_IDS if offertes[t]
                },
                "scores": scores,
            }
    finally:
        if pool is not None:
            pool.close()
            pool.join()
    return out


def temoins() -> dict[str, Any]:
    """Les parties témoins de la référence sont-elles rejouées à l'identique sur cette branche ?"""
    from campaigns.temoins import TEMOINS_PATH, compute_temoins, load_temoins

    if not TEMOINS_PATH.exists():
        return {"reference_absente": True}
    attendu, obtenu = load_temoins(), compute_temoins()
    out: dict[str, Any] = {}
    for famille in ("moteur", "bots"):
        ref, cur = attendu.get(famille, {}), obtenu.get(famille, {})
        # Une partie de la référence jouée par un bot que cette branche n'a pas est « absente » :
        # elle ne dit rien de ce que les bots communs décident, et ne compte pas comme différente.
        communes = [k for k in ref if k in cur]
        out[famille] = {
            "parties": len(ref),
            "differentes": sum(1 for k in communes if cur[k] != ref[k]),
            "absentes": len(ref) - len(communes),
        }
    out["meme_jeu"] = out["moteur"]["differentes"] == 0 and out["moteur"]["absentes"] == 0
    return out


def tirer(
    *,
    taille: str = "court",
    niveaux: Sequence[str] = NIVEAUX,
    candidats: Sequence[str] = CANDIDATS,
    suite: str = "B3_ATTENTIF",
    workers: int = 2,
    graine: int = 20261223,
    etiquette: str = "",
) -> dict[str, Any]:
    """Joue tout le banc et rend un résultat comparable d'une branche à l'autre."""
    from campaigns.competence import epreuve_premiere_pose

    if taille not in TAILLES:
        raise ValueError(f"Taille inconnue : {taille!r}. Tailles : {', '.join(TAILLES)}")
    if suite not in AGENT_KINDS:
        raise ValueError(f"Bot inconnu pour la suite de l'épreuve : {suite!r}")
    parties, positions, mondes, max_essais = TAILLES[taille]
    n_workers = max(1, int(workers))
    t0 = time.perf_counter()
    presents = [k for k in candidats if k in AGENT_KINDS]
    result: dict[str, Any] = {
        "schema": SCHEMA,
        "etiquette": etiquette or commit_courant(),
        "taille": taille,
        "graine": graine,
        "temoins": temoins(),
        "echelle": echelle(niveaux, parties, workers=n_workers, graine=graine),
        "epreuve": epreuve_premiere_pose(
            candidats=presents,
            suite=suite,
            positions=positions,
            mondes=mondes,
            max_essais=max_essais,
            # Pas de budget de temps : toutes les positions sont jouées, sur toute machine
            budget_s=float("inf"),
            workers=n_workers,
            base_seed=graine,
        ),
    }
    result["tracabilite"] = {
        "commit": commit_courant(),
        "empreinte_moteur_et_bots": empreinte_du_code(),
        "python": f"{platform.python_implementation()} {platform.python_version()}",
        "workers": n_workers,
        "secondes": round(time.perf_counter() - t0, 1),
    }
    return result


def _fmt(stat: dict[str, Any], fmt: str = "+.2f") -> str:
    ic = "" if stat["ic95"] is None else f" [{stat['ic95'][0]:{fmt}} ; {stat['ic95'][1]:{fmt}}]"
    return f"{stat['moyenne']:{fmt}}{ic}"


def rendre(result: dict[str, Any]) -> str:
    """Constat texte d'un banc."""
    tm = result["temoins"]
    lines = [f"Banc commun « {result['etiquette']} », taille {result['taille']}"]
    if tm.get("reference_absente"):
        lines.append("Parties témoins : référence absente (tests/temoins_rc5.json)")
    else:
        absentes = int(tm["bots"].get("absentes", 0))
        lines.append(
            f"Parties témoins : moteur {tm['moteur']['differentes']} différente(s) sur {tm['moteur']['parties']}"
            f" ({'même jeu' if tm['meme_jeu'] else 'JEU DIFFÉRENT'}) ; bots {tm['bots']['differentes']}"
            f" différente(s) sur {tm['bots']['parties'] - absentes}"
            + (f", {absentes} non rejouée(s) (bot absent de cette branche)" if absentes else "")
        )
    lines.append("niveau | score officiel en arbres [IC95] | % de forêt | fins anticipées % | tuiles bâties | parties/s/cœur")
    for kind, e in result["echelle"].items():
        if e.get("absent"):
            lines.append(f"{kind} | absent de cette branche")
            continue
        lines.append(
            f"{kind} | {_fmt(e['score_arbres'], '.2f')} | {e['score_pct_foret']['moyenne']:.1f} | "
            f"{e['fins_anticipees_pct']} | {e['tuiles_baties_par_partie']} | {e['parties_par_seconde_et_par_coeur']}"
        )
    ep = result["epreuve"]
    lines.append(
        f"Épreuve de la première pose : {ep['cas']} cas sur {ep['positions_jouees']} positions, "
        f"suite jouée par {ep['suite_jouee_par']}"
    )
    for kind, b in ep["bots"].items():
        lines.append(
            f"  regret de {kind} : entre {_fmt(b['regret_arbres'])} et {b['regret_plafond_arbres']['moyenne']:+.2f} "
            "arbre par pose (plancher et plafond)"
        )
    if ep["sieges_a_etudier"]:
        lines.append(
            f"  cas retenus : {ep['cas']} sur {ep['sieges_a_etudier']} sièges à étudier ("
            + ", ".join(f"{n} joueurs {v['retenus']} sur {v['a_etudier']}" for n, v in ep["sieges_retenus_par_taille"].items())
            + ")"
        )
    tr = result["tracabilite"]
    lines.append(f"Traçabilité : commit {tr['commit']}, code {tr['empreinte_moteur_et_bots']}, {tr['python']}, {tr['secondes']} s")
    return "\n".join(lines)


def comparer(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Met deux bancs côte à côte. Les écarts valent B moins A, sur les mêmes parties."""
    for r in (a, b):
        if r.get("schema") != SCHEMA:
            raise ValueError("Ce fichier n'est pas un résultat du banc commun")
    if (a["taille"], a["graine"]) != (b["taille"], b["graine"]):
        raise ValueError("Les deux bancs n'ont pas la même taille ou la même graine : parties différentes")
    reglages = ("suite_jouee_par", "positions_produites_par", "mondes_par_cas", "positions_jouees")
    if any(a["epreuve"][k] != b["epreuve"][k] for k in reglages):
        raise ValueError("Les deux bancs n'ont pas joué l'épreuve avec les mêmes réglages")
    echelle_cmp: dict[str, Any] = {}
    manquants: list[str] = []
    for kind in dict.fromkeys((*a["echelle"], *b["echelle"])):
        ea, eb = a["echelle"].get(kind), b["echelle"].get(kind)
        if ea is None or eb is None or ea.get("absent") or eb.get("absent"):
            manquants.append(kind)
            continue
        deltas = [float(y - x) for x, y in zip(ea["scores"], eb["scores"], strict=True)]
        echelle_cmp[kind] = {
            "a": ea["score_arbres"]["moyenne"],
            "b": eb["score_arbres"]["moyenne"],
            "ecart_arbres": moyenne_ic(deltas),
            "parties_au_score_change_pct": round(100.0 * sum(d != 0.0 for d in deltas) / float(len(deltas)), 1),
            "tuiles_baties_par_partie": [ea["tuiles_baties_par_partie"], eb["tuiles_baties_par_partie"]],
            "parties_par_seconde_et_par_coeur": [
                ea["parties_par_seconde_et_par_coeur"],
                eb["parties_par_seconde_et_par_coeur"],
            ],
            "tuiles_au_bati_different": {
                t: [ea["tuile_batie_pct"][t], eb["tuile_batie_pct"][t]]
                for t in ea["tuile_batie_pct"]
                if t in eb["tuile_batie_pct"] and abs(ea["tuile_batie_pct"][t] - eb["tuile_batie_pct"][t]) >= 15.0
            },
        }
    regrets = {
        kind: [ba["regret_arbres"], b["epreuve"]["bots"][kind]["regret_arbres"]]
        for kind, ba in a["epreuve"]["bots"].items()
        if kind in b["epreuve"]["bots"]
    }
    return {
        "schema": SCHEMA + "-comparaison",
        "a": a["etiquette"],
        "b": b["etiquette"],
        "meme_jeu": [a["temoins"].get("meme_jeu"), b["temoins"].get("meme_jeu")],
        "echelle": echelle_cmp,
        "niveaux_absents_d_un_cote": manquants,
        "cas_de_l_epreuve": [a["epreuve"]["cas"], b["epreuve"]["cas"]],
        "regret_premiere_pose": regrets,
    }


def rendre_comparaison(cmp: dict[str, Any]) -> str:
    lines = [
        f"A = {cmp['a']} ; B = {cmp['b']}. Écarts = B moins A, sur les mêmes parties.",
        f"Même jeu que la référence : A {cmp['meme_jeu'][0]}, B {cmp['meme_jeu'][1]}",
        "niveau | score A | score B | écart en arbres [IC95] | parties au score changé % | tuiles bâties A/B | débit A/B",
    ]
    for kind, e in cmp["echelle"].items():
        tb, dv = e["tuiles_baties_par_partie"], e["parties_par_seconde_et_par_coeur"]
        lines.append(
            f"{kind} | {e['a']:.2f} | {e['b']:.2f} | {_fmt(e['ecart_arbres'])} | {e['parties_au_score_change_pct']} | "
            f"{tb[0]}/{tb[1]} | {dv[0]}/{dv[1]}"
        )
        for t, (pa, pb) in e["tuiles_au_bati_different"].items():
            lines.append(f"    {t} bâtie dans {pa} % des parties chez A, {pb} % chez B")
    if cmp["niveaux_absents_d_un_cote"]:
        lines.append("Niveaux absents d'un côté, non comparés : " + ", ".join(cmp["niveaux_absents_d_un_cote"]))
    ca, cb = cmp["cas_de_l_epreuve"]
    lines.append(
        f"Regret à la première pose, plancher en arbre par pose (plus bas = mieux ; {ca} cas chez A, {cb} chez B) :"
    )
    for kind, (ra, rb) in cmp["regret_premiere_pose"].items():
        lines.append(f"  {kind} : A {_fmt(ra)} ; B {_fmt(rb)}")
    if ca != cb:
        lines.append("  Les deux côtés n'ont pas retenu les mêmes cas : ces regrets ne se comparent pas un à un.")
    return "\n".join(lines)


__all__ = [
    "CANDIDATS",
    "NIVEAUX",
    "SCHEMA",
    "TAILLES",
    "comparer",
    "departs",
    "echelle",
    "moyenne_ic",
    "rendre",
    "rendre_comparaison",
    "t975",
    "temoins",
    "tirer",
]
