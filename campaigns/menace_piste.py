"""Menace de la Piste des Tactiques : ce que coûte chaque case, et ce que rapporte un Oubli, tour par tour.

Deux mesures, sur les mêmes parties :

1. **Le constat.** Pour chaque case et chaque tour : jetons Machine résolus, part de Percées, Arbres perdus.
2. **La valeur d'un Oubli.** Juste avant l'Assaut, la partie est copiée une fois par case occupée ; dans la copie,
   toutes les machines de cette case sont Oubliées d'office (retour au sac, sans pion ni Rêve), puis la partie est
   jouée jusqu'au bout par les mêmes joueurs, avec les mêmes tirages. L'écart avec la vraie partie dit ce que cet
   Oubli aurait rapporté : en Arbres debout à la fin de l'Assaut, et au score final.

L'Oubli d'essai est offert : il ne mesure pas ce qu'il coûte de l'obtenir, seulement ce qu'il vaut à cet endroit et à
ce moment. La case d'un Rêve déjà servi par deux Défenseurs rend donc un écart nul : l'Oubli y a lieu de toute façon.
"""

from __future__ import annotations

from collections.abc import Sequence
from copy import deepcopy
from typing import Any

from bots import ObjectiveMode
from bots.famille3 import RolloutAgent
from campaigns.marche2_candidat import build_candidat_team, is_holdout_seed_m4
from engine import (
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    play_game,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_REVE
from engine.core import play_from_cursor
from engine.rng import MACHINE_TYPES, machine_piece
from engine.state import STATUS_ACTIF, TRACK_LEN

ETAPE_AVANT_ASSAUT: str = "CAND_STEP3_ASSAUT"
ETAPE_APRES_ASSAUT: str = "CAND_STEP4_CHECK_STOP"
NB_TOURS: int = 7
CHAMPS: tuple[str, ...] = (
    "tours",  # tours joués
    "jetons",  # jetons Machine sur la case au début de l'Assaut
    "occupee",  # la case porte au moins un jeton
    "reve",  # un Rêve En jeu se tient sur la case
    "percees",  # Percées subies depuis la case
    "arbres_perdus",  # Arbres debout perdus depuis la case
    "oublis",  # Oublis d'essai joués
    "gain_tour",  # Arbres debout gagnés à la fin de l'Assaut par l'Oubli d'essai
    "gain_final",  # points de score gagnés en fin de partie par l'Oubli d'essai
    "gain_final_carre",  # pour l'erreur type
    "gain_pct",  # le même gain, en points de pourcentage du score
)


def _copie_agent(agent: Any) -> Any:
    """Copie du joueur : ses tirages à venir et sa mémoire du tour. Le joueur par anticipation n'en a pas besoin."""
    return agent if isinstance(agent, RolloutAgent) else deepcopy(agent)


def machines_de_la_case(state: GameState, case: int) -> list[tuple[int, str]]:
    return [
        (ms, mt)
        for ms in state.config.universal_seats
        for mt in MACHINE_TYPES
        if state.rayons[ms].machine(mt).track_col == case
    ]


def oublier_d_office(state: GameState, case: int) -> int:
    """Renvoie au sac toutes les machines de la case, comme le ferait un Rêve, sans pion ni glissement."""
    n = 0
    for ms, mt in machines_de_la_case(state, case):
        state.rayons[ms].machine(mt).track_col = 0
        state.bag.append(machine_piece(state.config.peuples[ms], mt))
        n += 1
    return n


def _pertes_par_case(operations: Sequence[dict[str, Any]]) -> dict[int, tuple[int, int]]:
    """Percées et Arbres perdus par case, lus dans les opérations d'un Assaut."""
    out: dict[int, tuple[int, int]] = {}
    for op in operations:
        detail = str(op.get("detail") or "")
        i = detail.find("arbres_perdus=")
        if i < 0 or str(op.get("action")) == "PARADE":
            continue
        perdus = int(detail[i + len("arbres_perdus=") :].split(";", 1)[0])
        case = int(op.get("col") or 0)
        n, a = out.get(case, (0, 0))
        out[case] = (n + 1, a + perdus)
    return out


def releve_d_une_partie(task: tuple[Any, ...]) -> dict[str, Any]:
    """Joue une partie et rend, pour chaque (case, tour), les champs de `CHAMPS` sommés."""
    label, kind, circle_id, peuples, sc_seed, bot_seed, cfg_ov = task
    if is_holdout_seed_m4(sc_seed):
        raise ValueError(f"Graine scellée M4 interdite : {sc_seed}")
    agent, _a, _c = build_candidat_team(
        peuples,
        kind=kind,
        bot_seed=bot_seed,
        objective=ObjectiveMode.EQUILIBRE,
        convention_entraide=None,
        seat_configs=None,
    )
    extra = dict(cfg_ov or {})
    extra["sans_arret_presage"] = True  # sept tours pleins : une fin anticipée couperait la mesure
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        continue_after_triomphe=False,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
        **extra,
    )
    st = GameState(cfg, record_journal=True)
    assert st.fact_journal is not None
    scenario = GameScenario.generate(sc_seed)
    cellules: dict[tuple[int, int], dict[str, float]] = {}
    essais: list[tuple[int, int, int]] = []  # (case, tour, score final de la copie)
    parties = 1
    while True:
        play_from_cursor(st, agent, scenario, stop_at_stage=ETAPE_AVANT_ASSAUT)
        if st.result is not None:
            break
        tour = int(st.tour)
        cases_reve = {
            ts.reve_col
            for tid, ts in st.tiles.items()
            if CATALOG_30_TILES[tid].famille == FAMILLE_REVE and ts.status == STATUS_ACTIF
        }
        apres_essai: dict[int, int] = {}
        for case in range(1, TRACK_LEN + 1):
            c = cellules.setdefault((case, tour), dict.fromkeys(CHAMPS, 0.0))
            c["tours"] += 1
            c["reve"] += case in cases_reve
            nb = len(machines_de_la_case(st, case))
            c["jetons"] += nb
            if nb == 0:
                continue
            c["occupee"] += 1
            copie = st.clone_fast()
            joueur = _copie_agent(agent)
            oublier_d_office(copie, case)
            play_from_cursor(copie, joueur, scenario, stop_at_stage=ETAPE_APRES_ASSAUT)
            apres_essai[case] = copie.total_arbres()
            res = play_from_cursor(copie, joueur, scenario)
            assert res is not None
            essais.append((case, tour, int(res.score_final)))
            parties += 1
        avant_ops = len(st.fact_journal.operations)
        play_from_cursor(st, agent, scenario, stop_at_stage=ETAPE_APRES_ASSAUT)
        arbres = st.total_arbres()
        ops = [o if isinstance(o, dict) else o.to_dict() for o in st.fact_journal.operations[avant_ops:]]
        for case, (n, a) in _pertes_par_case(ops).items():
            if case >= 1:
                cellules[(case, tour)]["percees"] += n
                cellules[(case, tour)]["arbres_perdus"] += a
        for case, apres in apres_essai.items():
            cellules[(case, tour)]["gain_tour"] += apres - arbres
    assert st.result is not None
    score = int(st.result.score_final)
    palets = int(cfg.total_initial_palets)
    for case, tour, final in essais:
        c = cellules[(case, tour)]
        d = final - score
        c["oublis"] += 1
        c["gain_final"] += d
        c["gain_final_carre"] += d * d
        c["gain_pct"] += 100.0 * d / palets
    return {
        "profil": label,
        "circle_id": int(circle_id),
        "n_players": len(peuples),
        "score_pct": 100.0 * score / palets,
        "parties": parties,
        "cellules": {f"{case}|{tour}": c for (case, tour), c in cellules.items()},
    }


def verifier_copie_fidele(peuples: tuple[str, ...], kind: str, sc_seed: int, bot_seed: int, cfg_ov: dict[str, Any]) -> bool:
    """Contrôle : une copie prise avant chaque Assaut et jouée sans Oubli finit comme la vraie partie."""
    extra = {**cfg_ov, "sans_arret_presage": True}
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        continue_after_triomphe=False,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
        **extra,
    )
    scenario = GameScenario.generate(sc_seed)
    equipe = build_candidat_team(
        peuples, kind=kind, bot_seed=bot_seed, objective=ObjectiveMode.EQUILIBRE, convention_entraide=None, seat_configs=None
    )[0]
    st = GameState(cfg)
    finals: list[int] = []
    while True:
        play_from_cursor(st, equipe, scenario, stop_at_stage=ETAPE_AVANT_ASSAUT)
        if st.result is not None:
            break
        copie = st.clone_fast()
        res = play_game(copie, scenario, _copie_agent(equipe), check_invariants=False)
        finals.append(int(res.score_final))
        play_from_cursor(st, equipe, scenario, stop_at_stage=ETAPE_APRES_ASSAUT)
    return all(f == int(st.result.score_final) for f in finals)


def _arrondir(c: dict[str, float]) -> dict[str, float]:
    """Une cellule lisible : moyennes par partie, par jeton et par Oubli d'essai."""
    n_t, n_j, n_o = c["tours"], c["jetons"], c["oublis"]
    moy = c["gain_final"] / n_o if n_o else 0.0
    var = max(0.0, c["gain_final_carre"] / n_o - moy * moy) if n_o else 0.0
    return {
        "jetons_par_partie": round(n_j / n_t, 3) if n_t else 0.0,
        "occupee_pct": round(100.0 * c["occupee"] / n_t, 1) if n_t else 0.0,
        "reve_pct": round(100.0 * c["reve"] / n_t, 1) if n_t else 0.0,
        "percees_pct": round(100.0 * c["percees"] / n_j, 1) if n_j else 0.0,
        "arbres_perdus_par_jeton": round(c["arbres_perdus"] / n_j, 3) if n_j else 0.0,
        "arbres_perdus_par_partie": round(c["arbres_perdus"] / n_t, 3) if n_t else 0.0,
        "oublis": int(n_o),
        "gain_tour_par_oubli": round(c["gain_tour"] / n_o, 3) if n_o else 0.0,
        "gain_final_par_oubli": round(moy, 3),
        "erreur_type": round((var / n_o) ** 0.5, 3) if n_o else 0.0,
        "gain_pct_par_oubli": round(c["gain_pct"] / n_o, 3) if n_o else 0.0,
    }


def synthese_menace(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Par profil : chaque (case, tour), puis les totaux par case et par tour."""
    par_profil: dict[str, dict[str, Any]] = {}
    for prof in sorted({str(r["profil"]) for r in rows}):
        sel = [r for r in rows if r["profil"] == prof]
        cumul: dict[tuple[int, int], dict[str, float]] = {}
        for r in sel:
            for cle, c in r["cellules"].items():
                case, tour = (int(x) for x in cle.split("|"))
                for groupe in ((case, tour), (case, 0), (0, tour)):
                    acc = cumul.setdefault(groupe, dict.fromkeys(CHAMPS, 0.0))
                    for k in CHAMPS:
                        acc[k] += c[k]
        par_profil[prof] = {
            "n": len(sel),
            "score_pct_moy": round(sum(float(r["score_pct"]) for r in sel) / len(sel), 3),
            "par_case_et_tour": {f"{c}|{t}": _arrondir(v) for (c, t), v in sorted(cumul.items()) if c and t},
            "par_case": {str(c): _arrondir(v) for (c, t), v in sorted(cumul.items()) if c and not t},
            "par_tour": {str(t): _arrondir(v) for (c, t), v in sorted(cumul.items()) if t and not c},
        }
    return {"menace": par_profil}


def _grille(p: dict[str, Any], champ: str, fmt: str) -> list[str]:
    lignes = ["      case      " + "".join(f"  T{t}   " for t in range(1, NB_TOURS + 1)) + " tous tours"]
    for case in range(1, TRACK_LEN + 1):
        vals = [p["par_case_et_tour"].get(f"{case}|{t}", {}).get(champ) for t in range(1, NB_TOURS + 1)]
        ligne = "".join(" " * 7 if v is None else f"{format(v, fmt):>6} " for v in vals)
        lignes.append(f"        {case}       {ligne} {format(p['par_case'][str(case)][champ], fmt):>6}")
    return lignes


def constat_menace(syn: dict[str, Any]) -> list[str]:
    """Le constat en texte : deux grilles par profil, cases en lignes, tours en colonnes."""
    lignes: list[str] = []
    for prof, p in sorted(syn["menace"].items()):
        lignes.append(f"  {prof} (n={p['n']}, sept tours pleins) : score={p['score_pct_moy']:.2f}%")
        lignes.append("    Arbres perdus par jeton Machine")
        lignes += _grille(p, "arbres_perdus_par_jeton", ".2f")
        lignes.append("    Points de score gagnés par un Oubli offert sur la case")
        lignes += _grille(p, "gain_final_par_oubli", ".2f")
        lignes.append("    Part des tours où un Rêve En jeu se tient sur la case (%)")
        lignes += _grille(p, "reve_pct", ".0f")
    return lignes


__all__ = (
    "CHAMPS",
    "constat_menace",
    "machines_de_la_case",
    "oublier_d_office",
    "releve_d_une_partie",
    "synthese_menace",
    "verifier_copie_fidele",
)
