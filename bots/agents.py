"""Famille B (HeuristicParameterizedAgent) et bots aléatoires 100 % stdlib (zéro code par tuile)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from bots.beliefs import _build_fast_world_state, deduce_unseen_pieces
from bots.valuation import (
    DEFAULT_WEIGHTS,
    ObjectiveMode,
    ValueWeights,
    evaluate_state,
)
from bots.veille import lire_la_veillee
from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    UNIVERSAL_RANK,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.core import (
    Action,
    apply_accalmie_action,
    apply_concertation_choice,
    reconstruct_open_state,
    run_step4a_engagement,
    run_step4b_assaut,
)
from engine.regles import (
    check_triomphe_outcome,
    pouvoir_achevement_chantier_entame,
)
from engine.rng import (
    MACHINE_ABATTEUSE,
    PIECE_KIND_MACHINE,
    BagPiece,
    BotRng,
)
from engine.state import (
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    PlayerObservation,
    RayonObs,
    TileObs,
)

# --- Helpers canoniques & calcul analytique des menaces ---


def _canonical_choice_key(peuples: tuple[str, ...], choice: Any) -> tuple[Any, ...]:
    """Clé canonique 100 % invariante par permutation/rotation des sièges."""
    if not isinstance(choice, tuple) or not choice:
        return ("RAW", str(choice))
    first = choice[0]
    if isinstance(first, str) and first.startswith("#"):
        return ("ORDER", tuple(str(x) for x in choice))
    kind = str(first)
    if kind == "FORET":
        return (
            "FORET",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            1 if choice[3] else 0,
        )
    if kind == "TUILE":
        return ("TUILE", str(choice[1]), 1 if choice[2] else 0)
    if kind == "PISTE":
        return ("PISTE", int(choice[1]), 1 if choice[2] else 0)
    if kind == "ARA_PISTE":
        return ("ARA_PISTE", int(choice[1]))
    if kind == "SIFFLEUR_PISTE_GARDIEN":
        return (kind, UNIVERSAL_RANK[peuples[int(choice[1])]], str(choice[2]))
    if kind == "SIFFLEUR_PISTE_PISTE":
        return (kind, UNIVERSAL_RANK[peuples[int(choice[1])]], int(choice[2]))
    if kind == "SIFFLEUR_PISTE_FORET":
        return (
            kind,
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            UNIVERSAL_RANK[peuples[int(choice[2])]],
            int(choice[3]),
        )
    if kind == "SIFFLEUR_FORET_GARDIEN":
        return (
            kind,
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            UNIVERSAL_RANK[peuples[int(choice[2])]],
            int(choice[3]),
            str(choice[4]),
        )
    if kind == "SIFFLEUR_FORET_PISTE":
        return (
            kind,
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            UNIVERSAL_RANK[peuples[int(choice[2])]],
            int(choice[3]),
            int(choice[4]),
        )
    if kind == "SIFFLEUR_FORET_FORET":
        return (
            kind,
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            UNIVERSAL_RANK[peuples[int(choice[2])]],
            int(choice[3]),
            UNIVERSAL_RANK[peuples[int(choice[4])]],
            int(choice[5]),
        )
    if kind == "ENRACINER":
        return (
            "ENRACINER",
            str(choice[1]),
            str(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]] if str(choice[2]) == "FORET" else -1,
            int(choice[4]),
        )
    if kind == "INFILTRER":
        return ("INFILTRER", UNIVERSAL_RANK[peuples[int(choice[1])]], int(choice[2]))
    if kind == "TENDRE_PIEGE":
        src = choice[3]
        src_k = (
            (-1, -1)
            if src == "RESERVE"
            else (UNIVERSAL_RANK[peuples[int(src[0])]], int(src[1]))
        )
        return (
            "TENDRE_PIEGE",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            src_k,
            UNIVERSAL_RANK[peuples[int(choice[4])]],
            int(choice[5]),
        )
    if kind in ("PASSER", "ARRETER", "SOURCE_RESERVE"):
        return (kind,)
    if kind == "COL":
        return ("COL", int(choice[1]))
    if kind in ("CHOISIR", "BATIR", "ARA_REVE", "GLISSER"):
        return (kind, str(choice[1]))
    if kind == "TRANSFERER":
        return ("TRANSFERER", UNIVERSAL_RANK[peuples[int(choice[1])]], str(choice[2]))
    if kind in (
        "PARCELLE",
        "ACTIVISTE_RESERVE",
        "IGUANE_DEPLOYER",
        "MATAMATA_COUVRIR",
        "ARA_FORET",
        "TAMANOIR_POS",
        "TEJU_POS",
        "SOURCE_FORET",
        "SOURCE_PARCELLE",
        "COLIBRI_RESERVE",
    ):
        return (kind, UNIVERSAL_RANK[peuples[int(choice[1])]], int(choice[2]))
    if kind in ("ACTIVISTE_DEPLACER", "COLIBRI_DEPLACER"):
        return (
            kind,
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]],
            int(choice[4]),
        )
    if kind in ("ETOUFFER", "ALTERER", "IGUANE_RECULER", "BIVOUAC_ETOUFFER", "JARDINS_ALTERER"):
        return (kind, UNIVERSAL_RANK[peuples[int(choice[1])]], str(choice[2]))
    if kind == "ANACONDA_CAPTURER":
        src = choice[1]
        src_k = (
            (-1, -1)
            if src == "RESERVE"
            else (UNIVERSAL_RANK[peuples[int(src[0])]], int(src[1]))
        )
        return (
            "ANACONDA_CAPTURER",
            src_k,
            UNIVERSAL_RANK[peuples[int(choice[2])]],
            str(choice[3]),
        )
    return (kind, tuple(str(x) for x in choice[1:]))


def _action_tie_key(obs: PlayerObservation, act: Action) -> tuple[Any, ...]:
    return _canonical_choice_key(obs.config.peuples, act)


def _score_piste_action(
    col: int,
    with_tamb: bool,
    *,
    oubli_empilement: bool,
    observer_peuple: str,
    tour: int,
    reserve_anneaux: int,
    patron_ray_set: bool,
    active_reve_cols: dict[int, tuple[str, bool, bool]],
    piste_counts: Sequence[int],
    ally_tent_counts: Sequence[int],
    visible_mach_cols: dict[int, int],
    own_secret_mach_cols: dict[int, int],
    hands_remaining: int,
    ally_has_pawn_on_col: bool,
    n_secret_draws: int,
    col_sombre: Sequence[bool],
    sprint_mode: bool = False,
    etouffeur_bonus: float = 0.0,
    tile_knowledge: float = 1.0,
    cheffe_cible_col: int | None = None,
) -> float:
    """Évaluation générique partagée d'une pose ``("PISTE", col, with_tamb)`` (2bis-A et 2bis-B)."""
    if not (1 <= col <= TRACK_LEN):
        return -60.0
    max_reve_col = max(active_reve_cols.keys(), default=0)
    if max_reve_col == 0 or col > max_reve_col:
        return -60.0

    cur_cnt = piste_counts[col - 1]
    ally_t = ally_tent_counts[col - 1]
    eff_cnt = cur_cnt + ally_t
    reve_info = active_reve_cols.get(col)

    if not oubli_empilement and eff_cnt >= 1:
        return -50.0

    if reve_info is None:
        # Maillon intermédiaire 1 <= col < max_reve_col : jamais besoin d'un 2e pion
        if eff_cnt >= 1:
            return -55.0
        best_link = -15.0
        has_prev_covered = any(
            (piste_counts[c - 1] + ally_tent_counts[c - 1]) >= 1
            for c in range(1, col)
        )
        for n_col in active_reve_cols:
            if n_col <= col:
                continue
            gaps_before = sum(
                1
                for c in range(1, n_col)
                if (piste_counts[c - 1] + ally_tent_counts[c - 1]) == 0
            )
            n_already = (piste_counts[n_col - 1] + ally_tent_counts[n_col - 1]) >= 1
            n_need = 0 if n_already else 1
            feasible = (gaps_before + n_need) <= hands_remaining
            n_threat = visible_mach_cols.get(n_col, 0)
            if not feasible and not n_already and not has_prev_covered:
                continue
            sc = 16.0
            if n_col <= 3:
                sc += 14.0
            elif n_col == 4:
                sc += 8.0
            else:
                sc += 3.0
            if n_threat >= 1:
                sc += 26.0 * float(min(2, n_threat))
                if observer_peuple == PEUPLE_ENTITES and reserve_anneaux >= 1:
                    sc += 6.0
            if n_already:
                sc += 18.0
            if has_prev_covered:
                sc += 10.0
            sc -= 6.0 * float(max(0, gaps_before - 1))
            if not feasible:
                sc -= 18.0
            best_link = max(best_link, sc)
        return best_link

    # Case portant un Rêve actif
    r_tid, is_neut, has_tamb = reve_info
    gaps_before = sum(
        1
        for c in range(1, col)
        if (piste_counts[c - 1] + ally_tent_counts[c - 1]) == 0
    )
    chain_complete = gaps_before == 0
    chain_feasible = gaps_before <= max(0, hands_remaining - 1)
    vis_m = visible_mach_cols.get(col, 0)
    own_m = own_secret_mach_cols.get(col, 0)
    prob_m = min(1.0, float(n_secret_draws) / 6.0) if n_secret_draws > 0 else 0.0

    if oubli_empilement and eff_cnt >= 1:
        # 2bis-B : empiler uniquement si les machines connues dépassent la hauteur actuelle
        if chain_feasible and vis_m > eff_cnt:
            sc = 42.0 + 22.0 * float(vis_m - eff_cnt)
            if own_m >= 1 and ally_has_pawn_on_col:
                sc += 18.0
            if chain_complete:
                sc += 16.0
            else:
                sc -= 6.0 * float(gaps_before)
            if observer_peuple == PEUPLE_ENTITES and reserve_anneaux >= 1:
                sc += 12.0 * float(min(reserve_anneaux, vis_m))
            if with_tamb and not has_tamb:
                sc += 9.0 if tour <= 5 else 3.0
            sc += etouffeur_bonus
            return sc
        return -25.0

    td = CATALOG_30_TILES[r_tid]
    span_f = float(max(0, 7 - col)) / 6.0
    score = 24.0 + 10.0 * span_f
    if not is_neut:
        if td.mode == "ENGAGEMENT":
            score += 12.0 * tile_knowledge
            if cheffe_cible_col == col:
                score += 10.0
        else:
            score += 5.0 * tile_knowledge
    if with_tamb and not has_tamb:
        tb_base = 11.0 if (col >= 2 or (not is_neut and td.mode == "ENGAGEMENT")) else 5.0
        score += tb_base * (1.0 if tour <= 5 else 0.4)

    can_cover_vis = (not oubli_empilement) or (vis_m <= max(1, hands_remaining))
    if vis_m >= 1 and chain_feasible and can_cover_vis:
        oubli_b = 34.0 + 14.0 * float(min(3, vis_m) - 1)
        if chain_complete:
            oubli_b += 18.0
        else:
            oubli_b -= 6.0 * float(gaps_before)
        if observer_peuple == PEUPLE_ENTITES and reserve_anneaux >= 1:
            oubli_b += 14.0 * float(min(reserve_anneaux, vis_m))
        score += oubli_b
    elif prob_m > 0.0 and chain_feasible:
        score += 12.0 * prob_m * (1.2 if chain_complete else 0.7)

    if any(n_c > col for n_c in active_reve_cols):
        score += 10.0
    score += etouffeur_bonus
    if sprint_mode:
        on_light = 1 <= col <= 6 and not col_sombre[col - 1]
        score += 18.0 if (patron_ray_set and on_light) else 12.0
    return score


def _piste_die_adjustment(
    d: int,
    *,
    oubli_empilement: bool,
    active_reve_cols: set[int],
    piste_counts: Sequence[int],
    other_mach_cols: dict[int, int],
) -> tuple[float, float]:
    """Retourne ``(override_cost, add_cost)`` pour le dé ``d`` sous ``oubli_chaine``.

    - Si ``override_cost`` est non-NaN (ici ``-25.0``), la machine sera oubliée : coût très favorable.
    - Sinon ``add_cost`` s'ajoute au coût normal (ex. surcharge 2bis-B d'une pile alliée suffisante).
    """
    if not (1 <= d <= TRACK_LEN) or d not in active_reve_cols:
        return (math.nan, 0.0)
    if not all(piste_counts[c - 1] >= 1 for c in range(1, d + 1)):
        return (math.nan, 0.0)
    pile = piste_counts[d - 1]
    if not oubli_empilement:
        return (-25.0, 0.0)
    other_m = other_mach_cols.get(d, 0)
    if pile >= other_m + 1:
        return (-25.0, 0.0)
    if other_m >= 1 and pile == other_m:
        return (math.nan, 55.0 * float(pile))
    return (math.nan, 0.0)


def _advance_obs_pos(ray: RayonObs, start_pos: int, avance: int) -> int:
    dr = ray.dernier_rempart or 0
    pos = start_pos
    parcelles = ray.parcelles
    for _ in range(max(0, avance)):
        nxt = 0
        for r in range(pos + 1, 6):
            p = parcelles[r - 1]
            if (p.arbres_debout + p.souches) >= 1 and not p.matamata_couvre:
                nxt = r
                break
        if nxt == 0 or (dr and nxt > dr):
            break
        pos = nxt
    return pos


def _tile_build_eff_turns(
    tour: int,
    col_sombre: Sequence[bool],
    build_end_of_turn: bool,
    td: Any,
) -> int:
    is_last_turn = tour >= 7 or all(col_sombre)
    if build_end_of_turn:
        return 0 if is_last_turn else max(0, 7 - tour)
    if is_last_turn:
        if (
            td.famille == FAMILLE_NID
            or td.is_reflex_gardien
            or td.mode == "DECOMPTE"
        ):
            return 1
        return 0
    if td.famille == FAMILLE_NID or td.is_reflex_gardien:
        return 8 - tour
    return 7 - tour


def compute_wave2_confirm_assignments(
    obs: PlayerObservation,
    *,
    pairing_convention: bool = True,
) -> dict[int, str | None]:
    """Appariement canonique sans chassé-croisé des ouvertures en passe 2 de Vague 2.

    Désigner le partenaire d'un ouvreur seul est une convention commune aux bots, pas une règle du
    jeu. Avec `pairing_convention=False`, seules restent les déductions que chacun tire des règles :
    deux ouvreurs sur la même tuile restent, la priorité des collisions désigne ceux qui restent
    au-delà de deux, et un ouvreur seul reçoit la consigne de se replier (None) puisque personne
    n'est désigné pour le rejoindre.

    Ce que les bots font de la consigne. Le bot à recherche la suit toujours. Le bot heuristique
    la traduit en pénalité sur la note de la tuile : s'il est recalé (`tile_calibration`) et que
    la tuile garde une note positive, ce qui arrive surtout aux trois premiers tours, il reste sur
    sa tuile ou en ouvre une autre au dernier moment. Avec ou sans convention, son score est le même.
    """
    if not obs.tentative_wave2:
        return {}
    peuples = obs.config.peuples
    locked_set = set(obs.wave2_locked_seats)
    tile_map = {t.tile_id: t for t in obs.tiles}
    assigned: dict[int, str | None] = {}
    by_zero_tid: dict[str, list[tuple[int, bool]]] = {}
    for s_t, t_act in obs.tentative_wave2:
        if t_act and t_act[0] == "TUILE":
            tid_t = str(t_act[1])
            to_t = tile_map.get(tid_t)
            if (
                to_t is not None
                and to_t.status == STATUS_A_CONSTRUIRE
                and len(to_t.occupants) == 0
            ):
                by_zero_tid.setdefault(tid_t, []).append((s_t, bool(t_act[2])))

    solo_raw: list[tuple[str, int]] = []
    for tid in sorted(by_zero_tid.keys()):
        subs_t = by_zero_tid[tid]
        td_t = CATALOG_30_TILES[tid]
        if (
            len(subs_t) == 1
            and td_t.famille == FAMILLE_REVE
            and peuples[subs_t[0][0]] == PEUPLE_HUMAINS
            and subs_t[0][1]
        ):
            assigned[subs_t[0][0]] = tid
        elif len(subs_t) >= 2:
            ordered_s = sorted(
                (s for s, _ in subs_t),
                key=lambda s: (
                    0
                    if peuples[s] == td_t.gouverneur
                    else (1 if peuples[s] == td_t.voisin else 2),
                    UNIVERSAL_RANK[peuples[s]],
                ),
            )
            assigned[ordered_s[0]] = tid
            assigned[ordered_s[1]] = tid
        elif len(subs_t) == 1:
            solo_raw.append((tid, subs_t[0][0]))

    free_refl: set[int] = {
        s_t
        for s_t, _ in obs.tentative_wave2
        if s_t not in locked_set and s_t not in assigned
    }
    cheffe_etat = 0
    cheffe_excl: int | None = None
    cheffe_cible: str | int | None = None
    if obs.config.cheffe_chantier_entame:
        cheffe_etat, cheffe_excl, cheffe_cible = pouvoir_achevement_chantier_entame(
            obs.config,
            obs.tiles,
            obs.piste_defenseurs,
            obs.tentative_wave2,
            obs.hands,
            obs.tambour_en_reserve,
        )
        if cheffe_etat == 2 and cheffe_cible is not None:
            for s_t, t_act in obs.tentative_wave2:
                if not t_act or s_t not in free_refl:
                    continue
                if isinstance(cheffe_cible, int) and t_act[0] == "PISTE" and int(t_act[1]) == cheffe_cible or isinstance(cheffe_cible, str) and t_act[0] == "TUILE" and str(t_act[1]) == cheffe_cible:
                    free_refl.discard(s_t)
    solo_openers = sorted(
        solo_raw,
        key=lambda item: (
            0 if item[1] in locked_set else 1,
            UNIVERSAL_RANK[peuples[item[1]]],
            item[0],
        ),
    )
    if cheffe_etat == 2:
        has_entame_on_board = any(
            to_c.status == STATUS_A_CONSTRUIRE
            and any(s_occ != cheffe_excl for s_occ in to_c.occupants)
            for to_c in obs.tiles
        )
        if not has_entame_on_board:
            for tid_c, s_open_c in solo_openers:
                if s_open_c != cheffe_excl and s_open_c not in assigned:
                    assigned[s_open_c] = tid_c
                    free_refl.discard(s_open_c)
                    break
    for tid, s_open in solo_openers:
        if s_open in assigned or not pairing_convention:
            continue
        cands = [s_cand for s_cand in free_refl if s_cand != s_open]
        if cands:
            td_t = CATALOG_30_TILES[tid]
            s_partner = min(
                cands,
                key=lambda s: (
                    0 if peuples[s] in (td_t.gouverneur, td_t.voisin) else 1,
                    UNIVERSAL_RANK[peuples[s]],
                ),
            )
            assigned[s_open] = tid
            assigned[s_partner] = tid
            free_refl.discard(s_open)
            free_refl.discard(s_partner)

    for _tid, s_open in solo_openers:
        if s_open not in assigned and s_open not in locked_set:
            assigned[s_open] = None

    # Veillée des Racines (v1.0-rc5) : vérifier le quorum de joueurs distincts en passe 1 de V2
    veillee = lire_la_veillee(obs.config, obs.tiles)
    w1_vigil_seats: set[int] = {
        occ_s
        for to_v in obs.tiles
        if to_v.status == STATUS_EN_REPOUSSE
        and not to_v.repousse_epuisee
        and CATALOG_30_TILES[to_v.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
        for occ_s in to_v.occupants
    }
    by_vigil_tid: dict[str, list[int]] = {}
    for s_t, t_act in obs.tentative_wave2:
        if t_act and t_act[0] == "TUILE":
            tid_t = str(t_act[1])
            to_t = tile_map.get(tid_t)
            if (
                to_t is not None
                and to_t.status == STATUS_EN_REPOUSSE
                and not to_t.repousse_epuisee
                and not to_t.occupants
                and CATALOG_30_TILES[tid_t].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            ):
                by_vigil_tid.setdefault(tid_t, []).append(s_t)

    if by_vigil_tid:
        vigil_winners: list[tuple[str, int]] = []
        vigil_losers: list[int] = []
        for tid_v in sorted(by_vigil_tid.keys()):
            td_v = CATALOG_30_TILES[tid_v]
            ordered_v = sorted(
                by_vigil_tid[tid_v],
                key=lambda s: (
                    0
                    if peuples[s] == td_v.gouverneur
                    else (1 if peuples[s] == td_v.voisin else 2),
                    UNIVERSAL_RANK[peuples[s]],
                ),
            )
            vigil_winners.append((tid_v, ordered_v[0]))
            vigil_losers.extend(ordered_v[1:])
        if veillee.places_communes:
            # Places communes : une seule file dans l'ordre universel, un pion par joueur
            file_v = sorted(
                {s for sieges in by_vigil_tid.values() for s in sieges if s not in w1_vigil_seats},
                key=lambda s: UNIVERSAL_RANK[peuples[s]],
            )
            libres_v = sorted(
                to_l.tile_id
                for to_l in obs.tiles
                if to_l.status == STATUS_EN_REPOUSSE
                and not to_l.repousse_epuisee
                and to_l.free_places >= 1
                and CATALOG_30_TILES[to_l.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            )
            vigil_winners = list(zip(libres_v, file_v, strict=False))
            vigil_losers = file_v[len(libres_v) :]
        distinct_after = w1_vigil_seats | {sw for _, sw in vigil_winners}
        if not veillee.formee_avec(distinct_after):
            for _tid_v, sw in vigil_winners:
                if sw not in locked_set:
                    assigned[sw] = None
            for sl in vigil_losers:
                if sl not in locked_set:
                    assigned[sl] = None
        else:
            for tid_v, sw in vigil_winners:
                assigned[sw] = tid_v
            for sl in vigil_losers:
                if sl not in locked_set:
                    assigned[sl] = None
    return assigned


def _visible_threat_for_ray(
    obs: PlayerObservation,
    ray: RayonObs,
    *,
    blind_own_draw: bool = False,
) -> tuple[float, int, int]:
    """Score (sévérité, parcelle_cible, défaut_defense) basé uniquement sur les tirages visibles."""
    if ray.est_rase:
        return (0.0, 0, 0)
    dr = ray.dernier_rempart or 0
    patron_here = obs.patron_ray == ray.seat
    rem_f = max(0.0, (7.0 - float(obs.tour)) / 6.0)
    best_sev = 0.0
    best_rang = dr
    best_def_gap = 0

    for s_d in obs.config.universal_seats:
        sd = obs.seat_draws[s_d]
        if blind_own_draw and sd.seat == obs.observer_seat and not sd.is_public:
            continue
        piece = sd.revealed_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE:
            continue
        if piece.peuple != ray.peuple or not sd.dice:
            continue
        mach = ray.abatteuse if piece.subtype == MACHINE_ABATTEUSE else ray.bulldozer
        if mach.retiree or mach.anneaux >= 1:
            continue
        # Prendre le dé conservé si connu, ou le plus menaçant sous visibilité publique
        col = sd.dice[0]
        tac = obs.tactic_at(col)
        pos = _advance_obs_pos(ray, mach.pos, tac.avance)
        p = ray.parcelles[pos - 1]
        if p.piege:
            continue
        seuil = max(1, p.chiffre_grave + tac.mod_seuil)
        cur_def = len(p.defenseurs) + p.insectes + (1 if p.duel else 0)
        gap = max(0, seuil - cur_def)
        if patron_here or (pos == 5):
            sev = float(
                108.0 + p.arbres_debout * 8.0 + p.souches * 5.0
            ) + (10.0 if piece.subtype == MACHINE_ABATTEUSE else 0.0)
        elif ray.total_arbres > 0 and ray.total_arbres == p.arbres_debout:
            sev = float(78.0 + p.arbres_debout * 7.0 + p.souches * 3.0)
        elif piece.subtype == MACHINE_ABATTEUSE:
            if p.arbres_debout >= 1:
                sev = 18.0 + float(p.arbres_debout) * (7.0 - 3.5 * rem_f)
            else:
                sev = 22.0 + (
                    14.0 if p.nid_id is not None and p.souches == 1 else 0.0
                )
        else:
            if p.souches >= 1:
                sev = (
                    24.0
                    + float(p.souches) * 7.5
                    + (14.0 if p.nid_id is not None and p.arbres_debout == 0 else 0.0)
                )
            else:
                sev = 31.5 + (
                    14.0 if p.nid_id is not None and p.arbres_debout == 1 else 0.0
                )
        if gap == 0:
            sev *= 0.18
        if sev > best_sev:
            best_sev = sev
            best_rang = pos
            best_def_gap = gap

    return (best_sev, best_rang, best_def_gap)


def _expected_hidden_threat_map(
    obs: PlayerObservation,
    *,
    partner_reasoning: int,
    wave: int,
) -> dict[tuple[int, int], float]:
    """Espérance analytique des menaces adverses cachées sur (seat, rang)."""
    out: dict[tuple[int, int], float] = {}
    cfg = obs.config
    n_secret = sum(
        1
        for sd in obs.seat_draws
        if sd.seat != obs.observer_seat and not sd.is_public and sd.has_secret_draw
    )
    if n_secret == 0:
        return out
    u_secret, _ = deduce_unseen_pieces(obs)
    if not u_secret:
        return out
    p_drawn = min(1.0, float(n_secret) / float(len(u_secret)))
    per_col_w = p_drawn / 6.0
    rem_f = max(0.0, (7.0 - float(obs.tour)) / 6.0)
    tac_counts: dict[tuple[int, int], int] = {}
    for tac in obs.tactics:
        tk = (tac.avance, tac.mod_seuil)
        tac_counts[tk] = tac_counts.get(tk, 0) + 1
    tac_items = tuple(tac_counts.items())

    # En Vague 2 (partner_reasoning >= 1), réduire le poids sur les cibles déjà défendues en Vague 1
    for bp in u_secret:
        if bp.kind != PIECE_KIND_MACHINE or bp.peuple is None or bp.subtype is None:
            continue
        rs = cfg.seat_of(bp.peuple)
        if rs is None:
            continue
        ray = obs.rayons[rs]
        if ray.est_rase:
            continue
        mach = ray.abatteuse if bp.subtype == MACHINE_ABATTEUSE else ray.bulldozer
        if mach.retiree or mach.anneaux >= 1:
            continue
        patron_here = obs.patron_ray == rs
        ab_bonus = 5.0 if bp.subtype == MACHINE_ABATTEUSE else 0.0
        for (avance, mod_seuil), cnt in tac_items:
            pos = _advance_obs_pos(ray, mach.pos, avance)
            p = ray.parcelles[pos - 1]
            if p.piege:
                continue
            seuil = max(1, p.chiffre_grave + mod_seuil)
            cur_def = len(p.defenseurs) + p.insectes + (1 if p.duel else 0)
            gap = max(0, seuil - cur_def)
            if gap == 0:
                continue
            is_crit = patron_here or (pos == 5)
            is_last_tree_alert = (
                ray.total_arbres > 0 and ray.total_arbres == p.arbres_debout
            )
            if is_crit:
                base_sev = 48.0 + p.arbres_debout * 4.0 + p.souches * 1.5 + ab_bonus
            elif is_last_tree_alert:
                base_sev = 34.0 + p.arbres_debout * 4.0 + p.souches * 1.5 + ab_bonus
            else:
                base_sev = (
                    8.0
                    + float(p.arbres_debout) * (3.0 - 1.3 * rem_f)
                    + float(p.souches) * 2.0
                    + (2.5 if bp.subtype == MACHINE_ABATTEUSE else 3.5)
                )
            mult = 1.0
            if wave == 2 and partner_reasoning >= 1 and p.defenseurs:
                # Signal implicite de Vague 1 : un partenaire s'est déjà placé ici
                mult = 1.35 if gap == 1 else 1.15
            elif wave == 2 and partner_reasoning >= 2 and cur_def >= seuil:
                mult = 0.0
            out[(rs, pos)] = out.get((rs, pos), 0.0) + (per_col_w * cnt) * base_sev * mult
    return out


class _FastGreedyConcertation:
    """Mini-politique déterministe rapide utilisée uniquement pour sonder une tuile via le moteur."""

    def choose_wave_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int
    ) -> Action:
        _ = (obs, wave)
        return legal_actions[0]

    def choose_oiseaux_die(
        self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]
    ) -> int:
        _ = (obs, piece, dice)
        return 0

    def choose_order(
        self, obs: PlayerObservation, context: str, items: tuple[str, ...]
    ) -> tuple[str, ...]:
        _ = (obs, context)
        return tuple(sorted(items))

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (obs, context, tile_id)
        if len(options) == 1:
            return options[0]
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        return non_pass[0] if non_pass else options[0]

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = (obs, legal_actions)
        return ("PASSER",)


_PROBE_AGENT = _FastGreedyConcertation()


# --- Bots aléatoires de référence ---


class UniformRandomAgent:
    """Bot aléatoire légal uniforme (flux BotRng indépendant par Peuple)."""

    def __init__(self, bot_seed: int = 0) -> None:
        self.rng = BotRng(bot_seed)

    def _pick(self, obs: PlayerObservation, seq: Sequence[Action]) -> Action:
        return self.rng.choice(obs.observer_peuple, seq)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        _ = wave
        return self._pick(obs, legal_actions)

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        _ = (piece, dice)
        return self.rng.randbelow(obs.observer_peuple, 2)

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        _ = context
        if len(items) <= 1:
            return items
        if self.rng.randbelow(obs.observer_peuple, 2) == 0:
            return items
        return tuple(reversed(items))

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (context, tile_id)
        return self._pick(obs, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self._pick(obs, legal_actions)


class FamilyRandomAgent(UniformRandomAgent):
    """Bot aléatoire légal uniforme par famille d'action, puis uniforme dans la famille."""

    def _pick_by_family(
        self, obs: PlayerObservation, options: Sequence[Action]
    ) -> Action:
        groups: dict[str, list[Action]] = {}
        for act in options:
            fam = str(act[0])
            groups.setdefault(fam, []).append(act)
        fam_keys = tuple(sorted(groups.keys()))
        chosen_fam = self.rng.choice(obs.observer_peuple, fam_keys)
        return self.rng.choice(obs.observer_peuple, groups[chosen_fam])

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        _ = wave
        return self._pick_by_family(obs, legal_actions)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (context, tile_id)
        return self._pick_by_family(obs, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self._pick_by_family(obs, legal_actions)


# --- Famille B : HeuristicParameterizedAgent (4 curseurs continus, 0 code par tuile) ---


class HeuristicParameterizedAgent:
    """Famille B : heuristique analytique paramétrée par 4 curseurs et mode d'objectif."""

    def __init__(
        self,
        bot_seed: int = 0,
        *,
        horizon: int = 5,
        partner_reasoning: int = 2,
        temperature: float = 0.0,
        tile_knowledge: float = 1.0,
        objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
        weights: ValueWeights = DEFAULT_WEIGHTS,
        target_ratio: float = 0.65,
        blind_own_draw: bool = False,
        egoiste_only_local: bool = False,
        forbid_build: bool = False,
        sacrifice_weakest_ray: bool = False,
        tile_build_bonus: float = 0.0,
        forest_bonus: float = 0.0,
        sprint_mode: bool = False,
        sabotage_bonus: float = 0.0,
        control_bonus: float = 0.0,
        etouffeur_bonus: float = 0.0,
        jardinier_bonus: float = 0.0,
        tile_calibration: float = 0.0,
        pairing_convention: bool = True,
        _skip_hidden_map: bool = False,
    ) -> None:
        self.rng = BotRng(bot_seed)
        self.horizon = max(0, min(7, int(horizon)))
        self.partner_reasoning = max(0, min(2, int(partner_reasoning)))
        self.temperature = max(0.0, float(temperature))
        self.tile_knowledge = max(0.0, min(1.0, float(tile_knowledge)))
        self.objective = objective
        self.weights = weights
        self.target_ratio = float(target_ratio)
        self.blind_own_draw = bool(blind_own_draw)
        self.egoiste_only_local = bool(egoiste_only_local)
        self.forbid_build = bool(forbid_build)
        self.sacrifice_weakest_ray = bool(sacrifice_weakest_ray)
        self.tile_build_bonus = float(tile_build_bonus)
        self.forest_bonus = float(forest_bonus)
        self.sprint_mode = bool(sprint_mode)
        self.sabotage_bonus = float(sabotage_bonus)
        self.control_bonus = float(control_bonus)
        self.etouffeur_bonus = float(etouffeur_bonus)
        self.jardinier_bonus = float(jardinier_bonus)
        self.tile_calibration = float(tile_calibration)
        self.pairing_convention = bool(pairing_convention)
        self._skip_hidden_map = bool(_skip_hidden_map)

    def _select_scored(
        self,
        obs: PlayerObservation,
        scored: list[tuple[Action, float]],
    ) -> Action:
        if len(scored) == 1:
            return scored[0][0]
        if self.temperature <= 0.0:
            max_sc = max(sc for _, sc in scored)
            ties = [act for act, sc in scored if abs(sc - max_sc) <= 1e-12]
            if len(ties) == 1:
                return ties[0]
            return min(ties, key=lambda act: _action_tie_key(obs, act))
        # Tri canonique indépendant du numéro de siège (garantit symétrie 0.000)
        ordered = sorted(
            scored,
            key=lambda item: _action_tie_key(obs, item[0]),
        )

        max_s = max(sc for _, sc in ordered)
        inv_t = 1.0 / max(1e-6, self.temperature)
        exps = [math.exp(max(-40.0, (sc - max_s) * inv_t)) for _, sc in ordered]
        tot = sum(exps)
        if tot <= 0.0:
            return ordered[0][0]
        u = self.rng.random(obs.observer_peuple) * tot
        acc = 0.0
        for (act, _), e in zip(ordered, exps, strict=True):
            acc += e
            if u <= acc:
                return act
        return ordered[-1][0]

    def _probe_tile_special_value(
        self, obs: PlayerObservation, tile_id: str
    ) -> float:
        """Sonde marginale générique (sans dictionnaire par carte) du pouvoir spécial d'une tuile."""
        to = obs.tile(tile_id)
        if to.is_neutralized or self.tile_knowledge <= 0.0:
            return 0.0
        # Une même instance peut jouer tous les sièges. Le calcul dépend de
        # la pioche privée et du plateau visible au moment de cette décision.
        td = CATALOG_30_TILES[tile_id]
        val = 0.0
        if td.is_voluntary_gardien and to.status == STATUS_ACTIF:
            f0, f1 = obs.config.tile_frontier_seats(tile_id)
            has_visible_frontier = False
            for sd_obs in obs.seat_draws:
                dp_obs = sd_obs.revealed_piece
                if (
                    dp_obs is None
                    or dp_obs.kind != PIECE_KIND_MACHINE
                    or not sd_obs.dice
                ):
                    continue
                ms_obs = obs.config.seat_of(dp_obs.peuple or "")
                if ms_obs in (f0, f1):
                    has_visible_frontier = True
                    break
            has_any_on_track = any(
                r.abatteuse.track_col > 0 or r.bulldozer.track_col > 0
                for r in obs.rayons
            )
            if not has_visible_frontier and not has_any_on_track:
                if self.horizon >= 1 and obs.tour <= 6:
                    val = 0.55 if td.bag_piece is not None else 0.45
                else:
                    val = 0.0
                return val * self.tile_knowledge

            # Construire un état représentatif rapide à partir des seules infos connues
            u_secret, u_bag = deduce_unseen_pieces(obs)
            base_st = _build_fast_world_state(obs, {}, list(u_secret) + list(u_bag))
            base_st.paravents_ouverts = True
            # S'assurer que la tuile a un effet visible si des machines sont sur sa frontière
            has_threat_on_frontier = False
            for sd in base_st.seat_draws:
                dp = sd.drawn_piece
                if dp is None or dp.kind != PIECE_KIND_MACHINE or not sd.dice:
                    continue
                ms = obs.config.seat_of(dp.peuple or "")
                if ms in (f0, f1):
                    col = sd.dice[0]
                    base_st.machine_of(ms, dp.subtype or "").track_col = col
                    has_threat_on_frontier = True

            # Comparer 4.A -> 4.B avec un occupant sur la tuile vs sans occupant
            st_off = base_st.clone_fast()
            run_step4a_engagement(st_off, _PROBE_AGENT)
            run_step4b_assaut(st_off)
            v_off = evaluate_state(
                st_off, self.objective, self.weights, self.target_ratio
            )

            st_on = base_st.clone_fast()
            st_on.tiles[tile_id].occupants.append(obs.observer_seat)
            run_step4a_engagement(st_on, _PROBE_AGENT)
            run_step4b_assaut(st_on)
            v_on = evaluate_state(
                st_on, self.objective, self.weights, self.target_ratio
            )
            delta = max(0.0, v_on - v_off)
            # Potentiel générique pour un Gardien volontaire non neutralisé même hors menace visible
            if delta > 0.0:
                val = delta
            elif has_threat_on_frontier:
                val = 0.8
            elif self.horizon >= 1 and obs.tour <= 6:
                val = 0.55 if td.bag_piece is not None else 0.4
        elif td.is_voluntary_gardien and to.status == STATUS_A_CONSTRUIRE:
            val = 0.8 if obs.tour <= 5 else (0.3 if obs.tour == 6 else 0.0)
        elif td.famille == FAMILLE_NID:
            # Sonde générique : valeur de pouvoir spécial si non neutralisé
            val = 0.9 if obs.tour <= 5 else 0.35
        elif td.famille == FAMILLE_REVE:
            val = 0.7 if obs.tour <= 5 else 0.3
        elif td.is_reflex_gardien:
            val = 0.65 if obs.tour <= 5 else 0.25

        return val * self.tile_knowledge

    def _weakest_ray_seat(self, obs: PlayerObservation) -> int:
        best_seat = obs.observer_seat
        best_key = (999, 999)
        for r in obs.rayons:
            if r.est_rase:
                continue
            k = (r.total_arbres, UNIVERSAL_RANK[r.peuple])
            if k < best_key:
                best_key = k
                best_seat = r.seat
        return best_seat

    def _score_wave_action(
        self,
        obs: PlayerObservation,
        act: Action,
        *,
        wave: int,
        ray_threats: tuple[tuple[float, int, int], ...],
        hidden_threats: dict[tuple[int, int], float],
        tile_map: dict[str, TileObs],
        humains_seat: int | None,
        weakest_seat: int | None,
        ally_tent_forest: dict[tuple[int, int], int] | None = None,
        ally_tent_tiles: dict[str, list[tuple[int, bool]]] | None = None,
        ally_tent_piste: Sequence[int] | None = None,
        cheffe_info: tuple[int, int | None, str | int | None] = (0, None, None),
        confirm_assignments: dict[int, str | None] | None = None,
    ) -> float:
        if act[0] == "PASSER":
            return -1e9

        hor_f = min(1.0, float(self.horizon) / 5.0)
        has_tent = (
            wave == 2
            and self.partner_reasoning >= 1
            and bool(obs.tentative_wave2)
        )

        if act[0] == "PISTE":
            col = int(act[1])
            with_tamb_p = bool(act[2])
            active_reve_cols: dict[int, tuple[str, bool, bool]] = {}
            for to_r in obs.tiles:
                if (
                    to_r.status == STATUS_ACTIF
                    and CATALOG_30_TILES[to_r.tile_id].famille == FAMILLE_REVE
                    and 1 <= to_r.reve_col <= TRACK_LEN
                ):
                    active_reve_cols[to_r.reve_col] = (
                        to_r.tile_id,
                        to_r.is_neutralized,
                        to_r.tambour,
                    )
            piste_counts = [len(c) for c in obs.piste_defenseurs]
            ally_t_counts = list(ally_tent_piste) if (has_tent and ally_tent_piste is not None) else [0] * TRACK_LEN
            vis_mach_cols: dict[int, int] = {}
            own_sec_cols: dict[int, int] = {}
            for sd_obs in obs.seat_draws:
                if self.blind_own_draw and sd_obs.seat == obs.observer_seat and not sd_obs.is_public:
                    continue
                dp_obs = sd_obs.revealed_piece
                if dp_obs is None or dp_obs.kind != PIECE_KIND_MACHINE or not sd_obs.dice:
                    continue
                ms_obs = obs.config.seat_of(dp_obs.peuple or "")
                if ms_obs is None:
                    continue
                ray_obs = obs.rayons[ms_obs]
                mach_obs = (
                    ray_obs.abatteuse
                    if dp_obs.subtype == MACHINE_ABATTEUSE
                    else ray_obs.bulldozer
                )
                if mach_obs.retiree or mach_obs.anneaux >= 1:
                    continue
                d_col = sd_obs.dice[0]
                vis_mach_cols[d_col] = vis_mach_cols.get(d_col, 0) + 1
                if sd_obs.seat == obs.observer_seat and not sd_obs.is_public:
                    own_sec_cols[d_col] = own_sec_cols.get(d_col, 0) + 1
            for r_obs in obs.rayons:
                for m_obs in (r_obs.abatteuse, r_obs.bulldozer):
                    if not m_obs.retiree and m_obs.anneaux == 0 and m_obs.track_col > 0:
                        vis_mach_cols[m_obs.track_col] = vis_mach_cols.get(m_obs.track_col, 0) + 1
            n_secret_p = sum(
                1
                for sd_obs in obs.seat_draws
                if sd_obs.seat != obs.observer_seat and not sd_obs.is_public and sd_obs.has_secret_draw
            )
            ally_on_col = (
                any(s_o != obs.observer_seat for s_o in obs.piste_defenseurs[col - 1])
                or (ally_t_counts[col - 1] >= 1)
            )
            cheffe_c_col = cheffe_info[2] if isinstance(cheffe_info[2], int) else None
            return _score_piste_action(
                col,
                with_tamb_p,
                oubli_empilement=obs.config.oubli_empilement,
                observer_peuple=obs.observer_peuple,
                tour=obs.tour,
                reserve_anneaux=obs.reserve_anneaux,
                patron_ray_set=obs.patron_ray is not None,
                active_reve_cols=active_reve_cols,
                piste_counts=piste_counts,
                ally_tent_counts=ally_t_counts,
                visible_mach_cols=vis_mach_cols,
                own_secret_mach_cols=own_sec_cols,
                hands_remaining=sum(obs.hands),
                ally_has_pawn_on_col=ally_on_col,
                n_secret_draws=n_secret_p,
                col_sombre=obs.col_sombre,
                sprint_mode=self.sprint_mode,
                etouffeur_bonus=self.etouffeur_bonus,
                tile_knowledge=self.tile_knowledge,
                cheffe_cible_col=cheffe_c_col,
            )

        if act[0] == "FORET":
            _, r_seat_raw, rang_raw, with_duel_raw = act
            r_seat, rang, with_duel = (
                int(r_seat_raw),
                int(rang_raw),
                bool(with_duel_raw),
            )
            ray = obs.rayons[r_seat]
            p = ray.parcelles[rang - 1]
            sev, t_rang, gap = ray_threats[r_seat]
            h_sev = hidden_threats.get((r_seat, rang), 0.0)
            score = self.forest_bonus
            ally_def = (
                ally_tent_forest.get((r_seat, rang), 0)
                if (has_tent and ally_tent_forest is not None)
                else 0
            )
            eff_gap = max(0, gap - ally_def)

            if self.egoiste_only_local and r_seat != obs.observer_seat:
                score -= 25.0
            if self.sacrifice_weakest_ray and r_seat == weakest_seat:
                score -= 60.0

            if sev > 0.0 and rang == t_rang:
                max_team_add = sum(obs.hands) + (1 if obs.duel_en_reserve else 0)
                if eff_gap == 0 and ally_def > 0:
                    score += (sev * 0.18 if gap > 0 else sev) - 18.0
                elif eff_gap > max_team_add:
                    score += 4.0
                else:
                    is_crit_hit = (
                        (obs.patron_ray == r_seat)
                        or (rang == 5)
                        or (
                            ray.total_arbres > 0
                            and ray.total_arbres == p.arbres_debout
                        )
                    )
                    score += sev
                    if eff_gap == 1:
                        score += 36.0 if is_crit_hit else 20.0
                    elif eff_gap == 2 and with_duel:
                        score += 42.0 if is_crit_hit else 26.0
                    elif eff_gap == 2:
                        score += 10.0 if is_crit_hit else 6.0
                    elif eff_gap >= 3:
                        score += 4.0
                    if self.partner_reasoning >= 2 and wave == 2 and gap == 0:
                        score -= 18.0
            else:
                score += h_sev
                if obs.patron_ray == r_seat:
                    score += 22.0
                if ray.dernier_rempart == rang:
                    score += 12.0
                if rang == 5:
                    score += 16.0
                if ray.abatteuse.pos == rang and not ray.abatteuse.retiree:
                    score += 10.0
                score += p.arbres_debout * 2.5 + p.souches * 0.5
                if p.insectes > 0 and self.jardinier_bonus > 0.0:
                    score += self.jardinier_bonus * 0.5
                if has_tent and ally_def > 0:
                    cur_d = len(p.defenseurs) + p.insectes + (1 if p.duel else 0)
                    if cur_d + ally_def >= p.chiffre_grave + 1:
                        score -= 18.0

            if with_duel:
                max_team_add = sum(obs.hands) + (1 if obs.duel_en_reserve else 0)
                score += (
                    6.0
                    if (
                        sev > 0.0
                        and rang == t_rang
                        and eff_gap == 2
                        and eff_gap <= max_team_add
                    )
                    else -10.0
                )
            if wave == 1 and r_seat == obs.observer_seat:
                score += 4.0
            return score

        # Action ("TUILE", tid, with_tambour)
        _, tid_raw, with_tamb_raw = act
        tid = str(tid_raw)
        with_tamb = bool(with_tamb_raw)
        to = tile_map[tid]
        td = CATALOG_30_TILES[tid]
        ally_on_tile = (
            ally_tent_tiles.get(tid, [])
            if (has_tent and ally_tent_tiles is not None)
            else []
        )

        if self.forbid_build and to.status == STATUS_A_CONSTRUIRE:
            return -50.0

        score = 8.0 + self.tile_build_bonus * 0.4
        if to.status == STATUS_A_CONSTRUIRE:
            eff_turns = _tile_build_eff_turns(
                obs.tour, obs.col_sombre, obs.config.build_end_of_turn, td
            )
            if eff_turns <= 0:
                return -60.0
            if self.horizon == 0 and not self.sprint_mode:
                score = 4.0
            else:
                life_f = min(1.0, float(eff_turns) / 5.0)
                spec = 0.0 if to.is_neutralized else self._probe_tile_special_value(obs, tid)
                cheffe_etat, cheffe_excl, _cheffe_cib = cheffe_info
                cheffe_open_ok = (
                    obs.config.cheffe_chantier_entame
                    and cheffe_etat >= 1
                    and obs.observer_seat != cheffe_excl
                    and len(to.occupants) == 0
                    and not any(
                        t_c.status == STATUS_A_CONSTRUIRE
                        and any(s_occ != cheffe_excl for s_occ in t_c.occupants)
                        for t_c in obs.tiles
                    )
                )
                if len(to.occupants) == 1 or (
                    with_tamb and td.famille == FAMILLE_REVE and to.free_places == 2
                ):
                    score = (
                        20.0
                        + 30.0 * hor_f * (0.35 + 0.65 * life_f)
                        + spec * 5.0
                        + self.tile_build_bonus
                    )
                else:
                    score = (
                        16.0
                        + 20.0 * hor_f * (0.30 + 0.70 * life_f)
                        + spec * 5.0
                        + self.tile_build_bonus
                    )
                    if cheffe_open_ok:
                        score += 26.0 if cheffe_etat == 2 else 14.0
                    if wave == 2 and not has_tent:
                        n_other_w2 = sum(
                            1
                            for s_i, h_i in enumerate(obs.hands)
                            if s_i != obs.observer_seat and h_i >= 1
                        )
                        if not obs.config.wave2_confirm_pass or (
                            n_other_w2 == 0 and not (cheffe_open_ok and cheffe_etat == 2)
                        ):
                            score -= 25.0
                        elif obs.config.build_wave2_only:
                            score += 4.5
                if self.sprint_mode and not obs.config.disable_triomphe:
                    quorum_sp = lire_la_veillee(obs.config, obs.tiles).joueurs_a_reunir()
                    sanc_sp = sum(
                        1
                        for tv in obs.tiles
                        if tv.status == STATUS_EN_REPOUSSE
                        and not tv.repousse_epuisee
                        and CATALOG_30_TILES[tv.tile_id].famille
                        in (FAMILLE_GARDIEN, FAMILLE_NID)
                    )
                    if td.famille in (FAMILLE_GARDIEN, FAMILLE_NID):
                        score += 24.0 if sanc_sp < quorum_sp + 1 else 10.0
                    else:
                        score += 26.0 if obs.patron_ray is not None else 20.0
                if self.jardinier_bonus > 0.0 and td.famille == FAMILLE_NID:
                    score += self.jardinier_bonus
                if self.sabotage_bonus > 0.0 and td.bag_piece is not None:
                    score += self.sabotage_bonus
                if self.partner_reasoning >= 1 and wave == 2 and (
                    len(to.occupants) == 1
                    or (with_tamb and td.famille == FAMILLE_REVE and to.free_places == 2)
                ):
                    score += 6.0
                if has_tent:
                    if len(to.occupants) == 1 or (
                        with_tamb and td.famille == FAMILLE_REVE and to.free_places == 2
                    ):
                        if len(ally_on_tile) == 0:
                            score += 18.0
                    elif len(to.occupants) == 0:
                        assignments = (
                            confirm_assignments
                            if confirm_assignments is not None
                            else compute_wave2_confirm_assignments(
                                obs, pairing_convention=self.pairing_convention
                            )
                        )
                        my_target = assignments.get(obs.observer_seat, "")
                        if my_target == tid:
                            score += 48.0
                        else:
                            score -= 35.0
        elif (
            to.status == STATUS_EN_REPOUSSE
            and td.famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            and not to.repousse_epuisee
        ):
            if (
                obs.config.disable_triomphe
                or obs.post_triomphe
                or obs.tour >= 7
                or all(obs.col_sombre)
                or self.objective == ObjectiveMode.CONSERVATION_PURE
            ):
                return -70.0
            veillee = lire_la_veillee(obs.config, obs.tiles)
            if obs.observer_seat in veillee.d_office:
                return -65.0  # il veille déjà d'office : son pion sert mieux ailleurs
            quorum = veillee.joueurs_a_reunir()
            total_sanc = sum(
                1
                for tv in obs.tiles
                if tv.status == STATUS_EN_REPOUSSE
                and not tv.repousse_epuisee
                and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            )
            if total_sanc < quorum:
                return -65.0
            w1_vigil_seats = {
                occ_s
                for tv in obs.tiles
                if tv.status == STATUS_EN_REPOUSSE
                and not tv.repousse_epuisee
                and CATALOG_30_TILES[tv.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                for occ_s in tv.occupants
            }
            if obs.observer_seat in w1_vigil_seats and total_sanc <= quorum:
                return -65.0
            avail_other_seats = {
                s_i
                for s_i, h_i in enumerate(obs.hands)
                if s_i != obs.observer_seat and h_i >= 1 and s_i not in w1_vigil_seats
            }
            max_distinct = len(
                veillee.hors_d_office(w1_vigil_seats | {obs.observer_seat} | avail_other_seats)
            )
            if max_distinct < quorum:
                return -65.0
            if has_tent:
                assignments = (
                    confirm_assignments
                    if confirm_assignments is not None
                    else compute_wave2_confirm_assignments(
                        obs, pairing_convention=self.pairing_convention
                    )
                )
                my_target = assignments.get(obs.observer_seat, "")
                if my_target == tid:
                    score = 72.0 if self.sprint_mode else 58.0
                else:
                    return -75.0
            else:
                # Estimer les percées probables (menaces visibles non couvertes + résiduel léger)
                uncov_vis = sum(
                    1 for sv, _rg, gp in ray_threats if sv > 0.0 and gp > 0
                )
                n_secret = sum(
                    1
                    for sd in obs.seat_draws
                    if sd.seat != obs.observer_seat
                    and not sd.is_public
                    and sd.has_secret_draw
                )
                percees_att = uncov_vis + (1 if n_secret >= 3 else 0)
                max_veilleurs = min(total_sanc, max_distinct)
                if wave == 1 and not self.sprint_mode:
                    score = -35.0
                elif veillee.marge(max_veilleurs) <= percees_att and not self.sprint_mode:
                    score = -40.0
                else:
                    margin_v = veillee.marge(max_veilleurs) - percees_att
                    base_v = 26.0 + 8.0 * float(max(0, margin_v))
                    if self.sprint_mode or self.objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE:
                        base_v += 28.0
                    elif wave == 2:
                        base_v += 10.0
                    if obs.observer_peuple == td.gouverneur:
                        base_v += 3.0
                    elif obs.observer_peuple == td.voisin:
                        base_v += 1.5
                    score = base_v
        elif td.famille == FAMILLE_REVE and to.status == STATUS_ACTIF:
            # Mécanique commune de Rêve (veille frontière col..6 + Glissement) même si neutralisé
            span_f = float(max(0, 7 - to.reve_col)) / 6.0 if to.reve_col > 0 else 0.0
            f0, f1 = obs.config.tile_frontier_seats(tid)
            frontier_mach_in_range = False
            if to.reve_col > 0:
                for sd_obs in obs.seat_draws:
                    dp_obs = sd_obs.revealed_piece
                    if (
                        dp_obs is None
                        or dp_obs.kind != PIECE_KIND_MACHINE
                        or not sd_obs.dice
                    ):
                        continue
                    ms_obs = obs.config.seat_of(dp_obs.peuple or "")
                    if ms_obs in (f0, f1) and sd_obs.dice[0] >= to.reve_col:
                        if obs.config.tambour_appel:
                            r_chk = obs.rayons[ms_obs]
                            m_chk = (
                                r_chk.abatteuse
                                if dp_obs.subtype == MACHINE_ABATTEUSE
                                else r_chk.bulldozer
                            )
                            if m_chk.retiree or m_chk.anneaux >= 1:
                                continue
                        frontier_mach_in_range = True
                        break
                if not frontier_mach_in_range:
                    for ms_obs in (f0, f1):
                        r_obs = obs.rayons[ms_obs]
                        if obs.config.tambour_appel:
                            if (
                                (not r_obs.abatteuse.retiree and r_obs.abatteuse.anneaux == 0 and r_obs.abatteuse.track_col >= to.reve_col)
                                or (not r_obs.bulldozer.retiree and r_obs.bulldozer.anneaux == 0 and r_obs.bulldozer.track_col >= to.reve_col)
                            ):
                                frontier_mach_in_range = True
                                break
                        elif (
                            r_obs.abatteuse.track_col >= to.reve_col
                            or r_obs.bulldozer.track_col >= to.reve_col
                        ):
                            frontier_mach_in_range = True
                            break
            if obs.config.tambour_appel and len(to.occupants) == 1 and to.tambour:
                # Dossier 2 : relève du Tambour par un 2e vrai Défenseur
                if frontier_mach_in_range:
                    score = 26.0 + 10.0 * span_f + 30.0
                    if obs.observer_peuple == PEUPLE_ENTITES and obs.reserve_anneaux >= 1:
                        score += 16.0
                    if self.etouffeur_bonus > 0.0:
                        score += self.etouffeur_bonus
                    if self.sprint_mode:
                        on_light = (
                            1 <= to.reve_col <= 6 and not obs.col_sombre[to.reve_col - 1]
                        )
                        score += 18.0 if (obs.patron_ray is not None and on_light) else 12.0
                else:
                    score = -12.0
            else:
                occ_n = len(to.occupants) if obs.config.tambour_appel else (len(to.occupants) + (1 if to.tambour else 0))
                score = 18.0 + 8.0 * span_f + (18.0 if occ_n == 1 else 10.0)
                if frontier_mach_in_range:
                    if occ_n == 1:
                        score += 18.0
                    elif occ_n == 0 and with_tamb:
                        score += 22.0 if not obs.config.tambour_appel else 10.0
                    elif occ_n == 0:
                        score += 8.0
                if not to.is_neutralized:
                    score += self._probe_tile_special_value(obs, tid) * 3.0
                if self.etouffeur_bonus > 0.0:
                    score += self.etouffeur_bonus
                if self.sprint_mode:
                    on_light = (
                        1 <= to.reve_col <= 6 and not obs.col_sombre[to.reve_col - 1]
                    )
                    score += 18.0 if (obs.patron_ray is not None and on_light) else 12.0
        elif td.famille == FAMILLE_GARDIEN and to.status == STATUS_ACTIF:
            if to.is_neutralized:
                # Support neutre : aucun pouvoir spécial en 4.A.3 -> ne pas y gaspiller de Défenseur
                score = -15.0
            else:
                probe_v = self._probe_tile_special_value(obs, tid)
                score = 14.0 + probe_v * 32.0
                if td.bag_piece is not None and self.sabotage_bonus > 0.0:
                    score += self.sabotage_bonus
                if self.control_bonus > 0.0:
                    score += self.control_bonus * 0.6

        if with_tamb:
            score += 9.0 if (to.status == STATUS_ACTIF and obs.tour <= 5) else 2.5

        if has_tent and ally_on_tile:
            def _prio(seat_i: int) -> tuple[int, int]:
                peup = obs.config.peuples[seat_i]
                if peup == td.gouverneur:
                    return (0, UNIVERSAL_RANK[peup])
                if peup == td.voisin:
                    return (1, UNIVERSAL_RANK[peup])
                return (2, UNIVERSAL_RANK[peup])

            my_prio = _prio(obs.observer_seat)
            higher_prio = sum(1 for a_s, _ in ally_on_tile if _prio(a_s) < my_prio)
            cap_t = 1 if to.status == STATUS_EN_REPOUSSE else 2
            if len(to.occupants) + higher_prio >= cap_t:
                score -= 45.0
            if (
                td.famille == FAMILLE_REVE
                and to.free_places == 2
                and any(
                    obs.config.peuples[a_s] == PEUPLE_HUMAINS and a_wt
                    for a_s, a_wt in ally_on_tile
                )
            ):
                score -= 30.0

        # Coopération Tambour (partner_reasoning >= 1) : ne pas évincer le Tambour des Humains
        if (
            self.partner_reasoning >= 1
            and td.famille == FAMILLE_REVE
            and to.free_places == 2
            and obs.tambour_en_reserve
            and obs.observer_peuple != PEUPLE_HUMAINS
            and humains_seat is not None
            and obs.hands[humains_seat] >= 1
            and not has_tent
        ):
            score -= 6.0

        return score

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        """Choix définitif (True) vs En réflexion (False) lors de la pose initiale de Vague 2."""
        if self.partner_reasoning == 0 or len(legal_actions) <= 1:
            return True
        if not any(
            s != obs.observer_seat and h >= 1 for s, h in enumerate(obs.hands)
        ):
            return True
        if chosen_action[0] == "PASSER":
            return True
        if chosen_action[0] == "TUILE":
            tid = str(chosen_action[1])
            with_tamb = bool(chosen_action[2])
            to = obs.tile(tid)
            if to.status == STATUS_EN_REPOUSSE:
                return False
            td = CATALOG_30_TILES[tid]
            if (
                to.status == STATUS_A_CONSTRUIRE
                and len(to.occupants) == 1
                and td.gouverneur == obs.observer_peuple
            ):
                return True
            return bool(
                td.famille == FAMILLE_REVE and to.free_places == 2 and with_tamb
            )
        if chosen_action[0] == "PISTE":
            return bool(chosen_action[2])
        # Action FORET
        r_seat, rang, with_duel = (
            int(chosen_action[1]),
            int(chosen_action[2]),
            bool(chosen_action[3]),
        )
        ray = obs.rayons[r_seat]
        sev, t_rang, gap = _visible_threat_for_ray(
            obs, ray, blind_own_draw=self.blind_own_draw
        )
        is_crit = (
            obs.patron_ray == r_seat
            or rang == 5
            or (
                ray.total_arbres > 0
                and ray.total_arbres == ray.parcelles[rang - 1].arbres_debout
            )
        )
        return bool(
            sev > 0.0
            and rang == t_rang
            and is_crit
            and (gap == 1 or (gap == 2 and with_duel))
        )

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        ray_threats = tuple(
            _visible_threat_for_ray(obs, r, blind_own_draw=self.blind_own_draw)
            for r in obs.rayons
        )
        hidden_threats = (
            _expected_hidden_threat_map(
                obs, partner_reasoning=self.partner_reasoning, wave=wave
            )
            if (self.horizon >= 1 and not self._skip_hidden_map)
            else {}
        )
        tile_map = {t.tile_id: t for t in obs.tiles}
        humains_seat = obs.config.seat_of(PEUPLE_HUMAINS)
        weakest_seat = (
            self._weakest_ray_seat(obs) if self.sacrifice_weakest_ray else None
        )
        ally_tent_forest: dict[tuple[int, int], int] | None = None
        ally_tent_tiles: dict[str, list[tuple[int, bool]]] | None = None
        ally_tent_piste: list[int] | None = None
        confirm_assignments: dict[int, str | None] | None = None
        cheffe_info: tuple[int, int | None, str | int | None] = (0, None, None)
        if obs.config.cheffe_chantier_entame:
            cheffe_info = pouvoir_achevement_chantier_entame(
                obs.config,
                obs.tiles,
                obs.piste_defenseurs,
                obs.tentative_wave2,
                obs.hands,
                obs.tambour_en_reserve,
            )
        if wave == 2 and self.partner_reasoning >= 1 and obs.tentative_wave2:
            confirm_assignments = compute_wave2_confirm_assignments(
                obs, pairing_convention=self.pairing_convention
            )
            ally_tent_forest = {}
            ally_tent_tiles = {}
            if obs.config.oubli_chaine:
                ally_tent_piste = [0] * TRACK_LEN
            for s_t, t_act in obs.tentative_wave2:
                if s_t == obs.observer_seat or not t_act:
                    continue
                if t_act[0] == "FORET":
                    key_f = (int(t_act[1]), int(t_act[2]))
                    ally_tent_forest[key_f] = ally_tent_forest.get(key_f, 0) + (
                        2 if bool(t_act[3]) else 1
                    )
                elif t_act[0] == "TUILE":
                    ally_tent_tiles.setdefault(str(t_act[1]), []).append(
                        (s_t, bool(t_act[2]))
                    )
                elif t_act[0] == "PISTE" and ally_tent_piste is not None:
                    c_idx = int(t_act[1]) - 1
                    if 0 <= c_idx < TRACK_LEN:
                        ally_tent_piste[c_idx] += 1
        scored = [
            (
                act,
                self._score_wave_action(
                    obs,
                    act,
                    wave=wave,
                    ray_threats=ray_threats,
                    hidden_threats=hidden_threats,
                    tile_map=tile_map,
                    humains_seat=humains_seat,
                    weakest_seat=weakest_seat,
                    ally_tent_forest=ally_tent_forest,
                    ally_tent_tiles=ally_tent_tiles,
                    ally_tent_piste=ally_tent_piste,
                    cheffe_info=cheffe_info,
                    confirm_assignments=confirm_assignments,
                ),
            )
            for act in legal_actions
        ]
        if self.tile_calibration != 0.0:
            # Recalage des poses sur tuile que le barème juge déjà bonnes (note > 0) face aux
            # poses en forêt ; les poses déconseillées (note <= 0) restent sous la forêt.
            if obs.config.oubli_chaine:
                scored = [
                    (
                        act,
                        sc + self.tile_calibration
                        if (act[0] in ("TUILE", "PISTE") and sc > 0.0)
                        else sc,
                    )
                    for act, sc in scored
                ]
            else:
                scored = [
                    (act, sc + self.tile_calibration if (act[0] == "TUILE" and sc > 0.0) else sc)
                    for act, sc in scored
                ]
        return self._select_scored(obs, scored)

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        if dice[0] == dice[1]:
            return 0
        target_peuple = piece.peuple
        if target_peuple is None:
            return 0
        t_seat = obs.config.seat_of(target_peuple)
        if t_seat is not None and obs.rayons[t_seat].est_rase:
            return 0
        if self.blind_own_draw:
            return 0
        # Évaluation analytique directe de la dangerosité de chaque dé
        if t_seat is not None:
            ray = obs.rayons[t_seat]
            mach = (
                ray.abatteuse
                if piece.subtype == MACHINE_ABATTEUSE
                else ray.bulldozer
            )
            tent_bonus: dict[int, int] = {}
            if obs.tentative_wave2:
                for _st, t_act in obs.tentative_wave2:
                    if t_act and t_act[0] == "FORET" and int(t_act[1]) == t_seat:
                        rg_t = int(t_act[2])
                        tent_bonus[rg_t] = tent_bonus.get(rg_t, 0) + (
                            2 if bool(t_act[3]) else 1
                        )
            active_reve_cols_o: set[int] = set()
            piste_counts_o: list[int] = []
            other_mach_cols_o: dict[int, int] = {}
            if obs.config.oubli_chaine:
                active_reve_cols_o = {
                    to_o.reve_col
                    for to_o in obs.tiles
                    if to_o.status == STATUS_ACTIF
                    and CATALOG_30_TILES[to_o.tile_id].famille == FAMILLE_REVE
                    and 1 <= to_o.reve_col <= TRACK_LEN
                }
                piste_counts_o = [len(c) for c in obs.piste_defenseurs]
                if obs.tentative_wave2:
                    for _st, t_act in obs.tentative_wave2:
                        if t_act and t_act[0] == "PISTE":
                            ci = int(t_act[1]) - 1
                            if 0 <= ci < TRACK_LEN:
                                piste_counts_o[ci] += 1
                for sd_o in obs.seat_draws:
                    if sd_o.seat == obs.observer_seat:
                        continue
                    dp_o = sd_o.revealed_piece
                    if dp_o is None or dp_o.kind != PIECE_KIND_MACHINE or not sd_o.dice:
                        continue
                    ms_o = obs.config.seat_of(dp_o.peuple or "")
                    if ms_o is None:
                        continue
                    r_o = obs.rayons[ms_o]
                    m_o = r_o.abatteuse if dp_o.subtype == MACHINE_ABATTEUSE else r_o.bulldozer
                    if not m_o.retiree and m_o.anneaux == 0:
                        other_mach_cols_o[sd_o.dice[0]] = other_mach_cols_o.get(sd_o.dice[0], 0) + 1
                for r_o in obs.rayons:
                    for m_o in (r_o.abatteuse, r_o.bulldozer):
                        if not m_o.retiree and m_o.anneaux == 0 and m_o.track_col > 0:
                            other_mach_cols_o[m_o.track_col] = other_mach_cols_o.get(m_o.track_col, 0) + 1

            def _die_cost(d: int) -> tuple[float, int]:
                if mach.retiree or mach.anneaux >= 1:
                    return (0.0, -d)
                add_c = 0.0
                if obs.config.oubli_chaine:
                    ov_c, add_c = _piste_die_adjustment(
                        d,
                        oubli_empilement=obs.config.oubli_empilement,
                        active_reve_cols=active_reve_cols_o,
                        piste_counts=piste_counts_o,
                        other_mach_cols=other_mach_cols_o,
                    )
                    if not math.isnan(ov_c):
                        return (ov_c, -d)
                tac = obs.tactic_at(d)
                pos = _advance_obs_pos(ray, mach.pos, tac.avance)
                p = ray.parcelles[pos - 1]
                if p.piege:
                    return (-10.0 + add_c, -d)
                seuil = max(1, p.chiffre_grave + tac.mod_seuil)
                cur_def = (
                    len(p.defenseurs)
                    + p.insectes
                    + (1 if p.duel else 0)
                    + tent_bonus.get(pos, 0)
                )
                if cur_def >= seuil:
                    return (-5.0 + add_c, -d)
                is_crit = (obs.patron_ray == t_seat) or (pos == 5)
                is_last = ray.total_arbres > 0 and ray.total_arbres == p.arbres_debout
                cost = (
                    (100.0 if is_crit else (70.0 if is_last else 20.0))
                    + p.arbres_debout * 4.0
                    + p.souches
                )
                if pos == 5:
                    cost += 20.0
                return (cost + add_c, -d)

            c0 = _die_cost(dice[0])
            c1 = _die_cost(dice[1])
            return 0 if c0 <= c1 else 1

        order_pref = {"SUR_PLACE": 3, "DEVANT": 2, "AU_LOIN": 1}
        s0 = (order_pref.get(obs.tactic_at(dice[0]).name, 0), dice[0])
        s1 = (order_pref.get(obs.tactic_at(dice[1]).name, 0), dice[1])
        return 0 if s0 >= s1 else 1

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        if len(items) <= 1:
            return items
        if obs.paravents_ouverts and self.horizon >= 1:
            orders = (tuple(items), tuple(reversed(items)))
            best_ord = orders[0]
            best_val = -1e9
            for ord_cand in orders:
                sim = reconstruct_open_state(obs)
                nxt = apply_concertation_choice(sim, ord_cand)
                for _ in range(12):
                    if nxt is None:
                        break
                    ch = (
                        nxt.order_items
                        if nxt.callback_kind == "ORDER"
                        else nxt.choices[0]
                    )
                    nxt = apply_concertation_choice(sim, ch)
                v = evaluate_state(sim, self.objective, self.weights, self.target_ratio)
                if v > best_val:
                    best_val = v
                    best_ord = ord_cand
            return best_ord
        _ = context
        return tuple(sorted(items))

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        eval_options: Sequence[Action] = options
        if (
            obs.config.oubli_chaine
            and context == "STEP4A2_SIFFLEUR"
            and obs.paravents_ouverts
            and self.horizon >= 1
            and len(options) > 24
        ):
            max_reve_col_s = max(
                (
                    to_s.reve_col
                    for to_s in obs.tiles
                    if to_s.status == STATUS_ACTIF
                    and CATALOG_30_TILES[to_s.tile_id].famille == FAMILLE_REVE
                    and 1 <= to_s.reve_col <= TRACK_LEN
                ),
                default=0,
            )
            pass_opts = [o for o in options if o[0] == "PASSER"]
            gard_opts = sorted(
                (o for o in options if o[0] in ("SIFFLEUR_PISTE_GARDIEN", "SIFFLEUR_FORET_GARDIEN")),
                key=lambda o: _action_tie_key(obs, o),
            )
            piste_opts = sorted(
                (
                    o
                    for o in options
                    if (o[0] == "SIFFLEUR_PISTE_PISTE" and int(o[2]) <= max_reve_col_s)
                    or (o[0] == "SIFFLEUR_FORET_PISTE" and int(o[4]) <= max_reve_col_s)
                ),
                key=lambda o: _action_tie_key(obs, o),
            )
            def _siff_foret_rank(opt: Action) -> tuple[int, int, tuple[Any, ...]]:
                if opt[0] == "SIFFLEUR_PISTE_FORET":
                    rs, rg = int(opt[2]), int(opt[3])
                else:
                    rs, rg = int(opt[4]), int(opt[5])
                p = obs.rayons[rs].parcelles[rg - 1]
                return (-p.arbres_debout, -rg, _action_tie_key(obs, opt))
            foret_opts = sorted(
                (o for o in options if o[0] in ("SIFFLEUR_PISTE_FORET", "SIFFLEUR_FORET_FORET")),
                key=_siff_foret_rank,
            )
            pre: list[Action] = []
            seen_pre: set[Action] = set()
            for bucket in (pass_opts, gard_opts, piste_opts, foret_opts):
                for o in bucket:
                    if len(pre) >= 16:
                        break
                    if o not in seen_pre:
                        seen_pre.add(o)
                        pre.append(o)
                if len(pre) >= 16:
                    break
            eval_options = pre if pre else options[:16]
        if (
            obs.paravents_ouverts
            and self.horizon >= 1
            and len(eval_options) <= 24
            and context
            not in (
                "STEP3_NID_PARCEL",
                "STEP3_SIFFLEUR_COL",
                "STEP4A3_INSECTE_1",
                "STEP4A3_INSECTE_2",
            )
        ):
            scored: list[tuple[Action, float]] = []
            for opt in eval_options:
                sim = reconstruct_open_state(obs)
                nxt = apply_concertation_choice(sim, opt)
                # Compléter rapidement jusqu'à fin 4.B pour mesurer le gain marginal à 1 coup
                for _ in range(14):
                    if nxt is None or sim.etape == "5A_ACCALMIE":
                        break
                    if nxt.callback_kind == "ORDER":
                        nxt = apply_concertation_choice(sim, nxt.order_items)
                    else:
                        non_p = [
                            c for c in nxt.choices if c[0] not in ("PASSER", "ARRETER")
                        ]
                        nxt = apply_concertation_choice(
                            sim, non_p[0] if non_p else nxt.choices[0]
                        )
                v = evaluate_state(sim, self.objective, self.weights, self.target_ratio)
                scored.append((opt, v))
            return self._select_scored(obs, scored)

        _ = tile_id
        if not options:
            raise ValueError(f"Aucune option légale pour {context}")
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        pool = non_pass if non_pass else list(options)
        if context == "STEP3_NID_PARCEL":
            return max(
                pool,
                key=lambda o: (
                    int(o[2]),
                    -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                ),
            )
        if context == "STEP3_SIFFLEUR_COL":
            return max(pool, key=lambda o: int(o[1]))
        if context in ("STEP4A3_INSECTE_1", "STEP4A3_INSECTE_2"):
            for o in pool:
                if o[0] == "SOURCE_RESERVE":
                    return o
            return options[0]
        if context in ("STEP4A3_COLIBRI_1", "STEP4A3_COLIBRI_2"):
            res_opts = [o for o in pool if o[0] == "COLIBRI_RESERVE"]
            if res_opts:
                return max(
                    res_opts,
                    key=lambda o: (
                        int(o[2]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                    ),
                )
            return options[0]
        if context == "STEP4A2_ACTIVISTE":
            res_opts = [o for o in pool if o[0] == "ACTIVISTE_RESERVE"]
            if res_opts:
                return max(
                    res_opts,
                    key=lambda o: (
                        int(o[2]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                    ),
                )
            return options[0]
        return pool[0]

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]

        if not obs.paravents_ouverts:
            return ("PASSER",)

        # Déduplication canonique des variantes de pion équivalentes après Ménage
        seen_keys: set[tuple[Any, ...]] = set()
        candidates: list[Action] = []
        for act in sorted(legal_actions, key=lambda a: _action_tie_key(obs, a)):
            if act[0] == "ENRACINER":
                dk: tuple[Any, ...] = ("ENRACINER", str(act[1]))
            elif act[0] == "INFILTRER":
                dk = ("INFILTRER",)
            elif act[0] == "TENDRE_PIEGE":
                dk = ("TENDRE_PIEGE", act[3], int(act[4]), int(act[5]))
            else:
                dk = (str(act[0]),)
            if dk in seen_keys:
                continue
            seen_keys.add(dk)
            candidates.append(act)

        # Chemin rapide O(1) : aucune tuile à enraciner -> éviter reconstruct_open_state / clone_fast
        if not any(act[0] == "ENRACINER" for act in candidates):
            hor_f = float(self.horizon) / 5.0
            rem_f = max(0.0, (7.0 - float(obs.tour)) / 6.0)
            scored_fast: list[tuple[Action, float]] = []
            for act in candidates:
                kind = act[0]
                if kind == "PASSER":
                    v = 0.0
                elif kind == "INFILTRER":
                    if obs.tour >= 7 or self.horizon == 0:
                        v = -0.1
                    else:
                        v = (
                            self.weights.infiltre_in_bag * rem_f * hor_f
                            - 0.35
                            + self.sabotage_bonus * 0.4
                        )
                elif kind == "TENDRE_PIEGE":
                    if obs.tour >= 7 or self.horizon == 0:
                        v = -0.2
                    else:
                        src = act[3]
                        dr, dp = int(act[4]), int(act[5])
                        d_ray = obs.rayons[dr]
                        d_ab = d_ray.abatteuse
                        d_bu = d_ray.bulldozer
                        ahead = (
                            (not d_ab.retiree and dp > d_ab.pos)
                            or (not d_bu.retiree and dp > d_bu.pos)
                        )
                        gain = (
                            self.weights.piege_ahead_machine
                            if ahead
                            else self.weights.piege_behind_machine
                        )
                        loss = 0.0
                        if src != "RESERVE":
                            sr, sp = int(src[0]), int(src[1])
                            s_ray = obs.rayons[sr]
                            s_ab = s_ray.abatteuse
                            s_bu = s_ray.bulldozer
                            s_ahead = (
                                (not s_ab.retiree and sp > s_ab.pos)
                                or (not s_bu.retiree and sp > s_bu.pos)
                            )
                            loss = (
                                self.weights.piege_ahead_machine
                                if s_ahead
                                else self.weights.piege_behind_machine
                            )
                        v = (gain - loss) * rem_f * hor_f + self.control_bonus * 0.4
                else:
                    v = -0.05
                scored_fast.append((act, v))
            return self._select_scored(obs, scored_fast)

        base_st = reconstruct_open_state(obs)
        rem_turns = max(0, 7 - obs.tour)
        scored: list[tuple[Action, float]] = []
        for act in candidates:
            sim = base_st.clone_fast()
            apply_accalmie_action(sim, obs.observer_seat, act)
            v = evaluate_state(sim, self.objective, self.weights, self.target_ratio)

            if act[0] == "ENRACINER":
                tid = str(act[1])
                to = obs.tile(tid)
                triggers_tri = (
                    not obs.config.disable_triomphe
                    and not obs.post_triomphe
                    and self.objective != ObjectiveMode.CONSERVATION_PURE
                    # Clairière aux Racines : le Bilan a déjà eu lieu, enraciner ne finit pas la partie
                    and not obs.config.clairiere
                    and check_triomphe_outcome(sim) is not None
                )
                if triggers_tri:
                    v += 40.0
                elif obs.tour == 7:
                    # En Tour 7, seul le gain réel de conversion compte (evaluate_state exact)
                    pass
                elif self.sprint_mode and not obs.config.disable_triomphe:
                    quorum_sp = lire_la_veillee(obs.config, obs.tiles).joueurs_a_reunir()
                    sanc_sp = sum(
                        1
                        for tv in obs.tiles
                        if tv.status == STATUS_EN_REPOUSSE
                        and not tv.repousse_epuisee
                        and CATALOG_30_TILES[tv.tile_id].famille
                        in (FAMILLE_GARDIEN, FAMILLE_NID)
                    )
                    v += 18.0 if sanc_sp < quorum_sp + 1 else 6.0
                elif to.is_neutralized:
                    # Support neutre : aucun pouvoir actif perdu -> enraciner dès que possible
                    v += 2.5
                elif self.horizon >= 1 and rem_turns >= 2:
                    # Préserver les tuiles actives productives au lieu d'enraciner aveuglément
                    keep_pen = (0.75 + 0.35 * min(4, rem_turns)) * (
                        float(self.horizon) / 5.0
                    )
                    td_act = CATALOG_30_TILES[tid]
                    if td_act.famille == FAMILLE_NID:
                        keep_pen *= 1.4
                    elif td_act.bag_piece is not None:
                        keep_pen *= 1.5
                    if td_act.is_voluntary_gardien:
                        probe_v = self._probe_tile_special_value(obs, tid)
                        keep_pen *= 0.30 + 0.85 * min(1.2, probe_v)
                    v -= keep_pen
            elif act[0] == "INFILTRER" and obs.tour == 7:
                v -= 0.01
            elif act[0] == "INFILTRER" and self.sabotage_bonus > 0.0 and obs.tour <= 6:
                v += self.sabotage_bonus * 0.4
            elif act[0] == "TENDRE_PIEGE" and self.control_bonus > 0.0 and obs.tour <= 6:
                v += self.control_bonus * 0.4

            scored.append((act, v))

        return self._select_scored(obs, scored)


# Recalage du profil attentif : son barème notait la forêt trop haut face aux tuiles, au point de
# ne presque jamais jouer 22 tuiles sur 30. Mesuré sur les 394 départs à tirages appariés : avec
# un recalage de 90 à 120, le score officiel gagne 9,8 à 10 arbres (IC95 de +9,2 à +10,6), puis
# plafonne. La valeur retenue est au milieu du plateau. Voir docs/PLAN_LABO_MESURE.md.
ATTENTIVE_TILE_CALIBRATION = 100.0


class AttentiveCoreAgent(HeuristicParameterizedAgent):
    """Profil attentif de référence (B3_ATTENTIF, Famille B)."""

    def __init__(self, bot_seed: int = 0) -> None:
        super().__init__(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            tile_calibration=ATTENTIVE_TILE_CALIBRATION,
        )


class MyopicCoreAgent(HeuristicParameterizedAgent):
    """Profil débutant / myope (B1_DEBUTANT)."""

    def __init__(self, bot_seed: int = 0) -> None:
        super().__init__(
            bot_seed=bot_seed,
            horizon=0,
            partner_reasoning=0,
            temperature=0.5,
            tile_knowledge=0.0,
            forest_bonus=18.0,
        )


class OccasionalCoreAgent(HeuristicParameterizedAgent):
    """Profil familial (B2_FAMILIAL)."""

    def __init__(self, bot_seed: int = 0) -> None:
        super().__init__(
            bot_seed=bot_seed,
            horizon=2,
            partner_reasoning=1,
            temperature=1.2,
            tile_knowledge=0.6,
        )
