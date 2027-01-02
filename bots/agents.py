"""Famille B (HeuristicParameterizedAgent) et bots aléatoires 100 % stdlib (zéro code par tuile)."""

from __future__ import annotations

import hashlib
import math
from collections.abc import Sequence
from dataclasses import replace as dataclass_replace
from typing import Any

from bots.beliefs import _build_fast_world_state, deduce_unseen_pieces
from bots.presages import essai_en_jeu, geste_presage
from bots.valuation import (
    DEFAULT_WEIGHTS,
    ObjectiveMode,
    ValueWeights,
    effective_avance_steps,
    effective_combat_seuil,
    effective_parcel_defense,
    evaluate_state,
    evaluate_state_candidat,
    facteur_infiltration_machines_debout,
    frontier_aura_pressure_score,
    pawns_needed_for_parade,
    prime_couche_machine,
    prime_recul_super_parade,
    ray_frontier_auras,
    score_nid_parcel_choice,
    score_reve_glide_target,
)
from bots.veille import lire_la_veillee, tile_grants_auto_vigil
from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    UNIVERSAL_RANK,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.catalog_candidat import (
    candidat_places_en_jeu,
    candidat_ralliement_sans_plafond,
)
from engine.core import (
    Action,
    advance_until_decision,
    apply_accalmie_action,
    apply_concertation_choice,
    apply_decision,
    reconstruct_open_state,
    run_step4a_engagement,
    run_step4b_assaut,
)
from engine.essai import defenseur_de_la_carapace, valeur_jeton
from engine.fin_alternative import (
    FAMILLE_EVEIL,
    FAMILLE_SOMMEIL,
    FIN_ALTERNATIVE_CARDS,
    derived_seed,
    fin_eveil_ouverte,
    taille_zone,
)
from engine.regles import (
    check_triomphe_outcome,
    compute_combat_values,
    max_col_oubli_reve,
    tile_auto_roots_clairiere_on_eclosion,
    tile_coeur_defense_bonus,
    tile_glides_per_defender,
)
from engine.rng import (
    MACHINE_ABATTEUSE,
    PIECE_KIND_MACHINE,
    BagPiece,
    BotRng,
)
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    DecisionRequest,
    GameConfig,
    GameState,
    PlayerObservation,
    RayonObs,
    TileObs,
)

# --- Helpers canoniques & calcul analytique des menaces ---


def est_sortie_protege(act: Any) -> bool:
    """Option `protection_gardien` : pose en forêt d'un Défenseur protégé (cinq éléments, le dernier nomme son Gardien)."""
    return isinstance(act, tuple) and bool(act) and act[0] == "FORET" and len(act) >= 5


def _canonical_choice_key(peuples: tuple[str, ...], choice: Any) -> tuple[Any, ...]:
    """Clé canonique 100 % invariante par permutation/rotation des sièges."""
    if not isinstance(choice, tuple) or not choice:
        return ("RAW", str(choice))
    first = choice[0]
    if isinstance(first, str) and first.startswith("#"):
        return ("ORDER", tuple(str(x) for x in choice))
    kind = str(first)
    if kind == "FORET":
        if est_sortie_protege(choice):
            # Sortie d'un Défenseur protégé : le Gardien quitté départage deux sorties vers la même parcelle
            return (
                "FORET",
                UNIVERSAL_RANK[peuples[int(choice[1])]],
                int(choice[2]),
                1 if choice[3] else 0,
                str(choice[4]),
            )
        return (
            "FORET",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            1 if choice[3] else 0,
        )
    if kind == "PROTEGER":
        return ("PROTEGER", str(choice[1]))
    if kind == "TUILE":
        return ("TUILE", str(choice[1]), 1 if choice[2] else 0)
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
    if kind in ("PASSER", "ARRETER", "SOURCE_RESERVE", "ENTRER_SAC", "TENIR", "LAISSER_PERCER"):
        return (kind,)
    if kind == "COL":
        return ("COL", int(choice[1]))
    if kind == "PERCHER":
        return ("PERCHER", int(choice[1]), str(choice[2]))
    if kind == "MUE":
        return (
            "MUE",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]],
            int(choice[4]),
        )
    if kind == "CONSIGNE":
        return ("CONSIGNE", str(choice[1]))
    if kind == "CONSIGNE_COULEUR":
        return ("CONSIGNE_COULEUR", UNIVERSAL_RANK[str(choice[1])], str(choice[2]))
    if kind in ("CHOISIR", "BATIR", "ARA_REVE", "GLISSER", "METTRE_EN_JEU", "REVE_HUMAINS"):
        return (kind, str(choice[1]))
    if kind == "GARDER_PAIRE":
        return ("GARDER_PAIRE", UNIVERSAL_RANK[str(choice[1])], UNIVERSAL_RANK[str(choice[2])])
    if kind == "PARCELLE_COULEUR":
        return (
            "PARCELLE_COULEUR",
            UNIVERSAL_RANK[str(choice[1])],
            UNIVERSAL_RANK[peuples[int(choice[2])]],
            int(choice[3]),
        )
    if kind == "REVE_HUMAINS_COULEUR":
        return ("REVE_HUMAINS_COULEUR", UNIVERSAL_RANK[str(choice[1])], str(choice[2]))
    if kind == "TRANSFERER":
        return ("TRANSFERER", UNIVERSAL_RANK[peuples[int(choice[1])]], str(choice[2]))
    if kind in (
        "PARCELLE",
        "BERCER",
        "BONDIR",
        "COUCHER",
        "PIQUER",
        "RETIRER",
        "ACTIVISTE_RESERVE",
        "IGUANE_DEPLOYER",
        "MATAMATA_COUVRIR",
        "ARA_FORET",
        "TAMANOIR_POS",
        "TEJU_POS",
        "SOURCE_FORET",
        "SOURCE_PARCELLE",
        "COLIBRI_RESERVE",
        "DEPLOYER_GROUPE",
        "AMENER_DUEL",
        "DUEL",
        "PIEGE",
        "RESERVE",
        "RETIRER_INSECTE",
        "RASSEMBLER_SUR",
        "SRC_1",
    ):
        return (kind, UNIVERSAL_RANK[peuples[int(choice[1])]], int(choice[2]))
    if kind in ("ACTIVISTE_DEPLACER", "COLIBRI_DEPLACER", "DEPLACER", "SRC_2"):
        return (
            kind,
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]],
            int(choice[4]),
        )
    if kind in (
        "ETOUFFER",
        "ALTERER",
        "IGUANE_RECULER",
        "BIVOUAC_ETOUFFER",
        "JARDINS_ALTERER",
        "ANACONDA",
        "ATTIRER",
        "INVERSER",
        "OUBLIER",
        "OUBLI_ANNEAU",
        "POSER_ANNEAU",
        "RECULER",
    ):
        return (kind, UNIVERSAL_RANK[peuples[int(choice[1])]], str(choice[2]))
    if kind == "DECALER":
        return (
            "DECALER",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            str(choice[2]),
            int(choice[3]),
        )
    if kind == "ECHANGER_JETONS":
        return (
            "ECHANGER_JETONS",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            str(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]],
            str(choice[4]),
        )
    if kind == "PIEGE_VERS_ANNEAU":
        return (
            "PIEGE_VERS_ANNEAU",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]],
            str(choice[4]),
        )
    if kind == "ANNEAU_VERS_PIEGE":
        return (
            "ANNEAU_VERS_PIEGE",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            str(choice[2]),
            UNIVERSAL_RANK[peuples[int(choice[3])]],
            int(choice[4]),
        )
    if kind == "ECHANGE":
        return (
            "ECHANGE",
            UNIVERSAL_RANK[peuples[int(choice[1])]],
            int(choice[2]),
            int(choice[3]),
            UNIVERSAL_RANK[peuples[int(choice[4])]],
            int(choice[5]),
        )
    if kind == "ANNEAUX_OUBLI":
        return (
            "ANNEAUX_OUBLI",
            tuple((UNIVERSAL_RANK[peuples[int(it[0])]], str(it[1])) for it in choice[1:]),
        )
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


def _action_tie_key(
    obs: PlayerObservation, act: Action, *, bot_seed: int = 0
) -> tuple[Any, ...]:
    if (
        obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT
        and isinstance(act, tuple)
        and len(act) >= 3
        and act[0] == "TUILE"
    ):
        tid = str(act[1])
        if obs.tile(tid).status == STATUS_A_CONSTRUIRE:
            return (
                "TUILE_CHANTIER",
                derived_seed(f"tie:{bot_seed}:{obs.tour}:{obs.observer_peuple}:{tid}"),
                1 if act[2] else 0,
                tid,
            )
    return _canonical_choice_key(obs.config.peuples, act)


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


def _humains_engagement_reve_ready_2places(
    cfg: GameConfig,
    tiles: Sequence[Any],
    tentative_wave2: Sequence[tuple[int, Action]] = (),
    hands: Sequence[int] = (),
    tambour_en_reserve: bool = False,
) -> tuple[int, set[str]]:
    """Détecte génériquement un Rêve actif gouverné par les Humains de mode ENGAGEMENT.

    Retourne ``(etat, ids_prets)`` :
    - ``0`` : inactif, neutralisé ou inatteignable ;
    - ``1`` : atteignable à 2 places en Vague 2 avec les mains restantes ;
    - ``2`` : au moins un tel Rêve atteint déjà 2 places prises (avec ``tentative_wave2``).
    """
    if not cfg.cheffe_chantier_entame:
        return (0, set())
    sh = cfg.seat_of(PEUPLE_HUMAINS)
    ids_ready: set[str] = set()
    reachable = False
    for t in tiles:
        tid = t.tile_id
        is_neut = cfg.is_tile_neutralized(tid)
        if t.status != STATUS_ACTIF or is_neut:
            continue
        td = CATALOG_30_TILES[tid]
        if (
            td.famille != FAMILLE_REVE
            or td.gouverneur != PEUPLE_HUMAINS
            or td.mode != "ENGAGEMENT"
        ):
            continue
        base_p = len(t.occupants) + (1 if t.tambour else 0)
        subs_on_t = [
            (s_t, bool(act[2]))
            for s_t, act in tentative_wave2
            if act and act[0] == "TUILE" and str(act[1]) == tid
        ]
        add_p = len(subs_on_t)
        if (
            base_p == 0
            and tambour_en_reserve
            and any(
                cfg.peuples[s_t] == PEUPLE_HUMAINS and wt_t for s_t, wt_t in subs_on_t
            )
        ):
            add_p = max(add_p, 2)
        if min(2, base_p + add_p) >= 2:
            ids_ready.add(tid)
            continue
        avail = sum(1 for h in hands if h >= 1)
        can_tamb = (
            base_p == 0
            and tambour_en_reserve
            and sh is not None
            and len(hands) > sh
            and hands[sh] >= 1
        )
        if base_p + avail >= 2 or can_tamb:
            reachable = True
    if ids_ready:
        return (2, ids_ready)
    return (1, set()) if reachable else (0, set())


def _d2ter_active_reve_score(
    *,
    cfg: GameConfig,
    tid: str,
    reve_col: int,
    occupants: Sequence[int],
    has_tamb: bool,
    is_neutralized: bool,
    with_tamb: bool,
    ally_humains_with_tamb: bool,
    observer_peuple: str,
    reserve_anneaux: int,
    n_vis_on_reve: int,
    exp_hidden_on_reve: float,
    n_secret: int,
    frontier_threat: bool,
    has_build_target: bool,
    probe_val: float,
    etouffeur_bonus: float,
    tile_knowledge: float,
    sprint_mode: bool,
    patron_ray_set: bool,
    col_sombre: Sequence[bool],
    wave: int,
    for_preselect: bool = False,
) -> float:
    """Barème générique partagé d'un Rêve ACTIF sous oubli_case_entiere et/ou tambour_appel."""
    td = CATALOG_30_TILES[tid]
    zone_max = max_col_oubli_reve(cfg)
    in_zone = 1 <= reve_col <= zone_max
    occ_real = len(occupants)
    span_f = float(max(0, 7 - reve_col)) / 6.0 if reve_col > 0 else 0.0
    entites_involved = (observer_peuple == PEUPLE_ENTITES) or any(
        cfg.peuples[s_o] == PEUPLE_ENTITES for s_o in occupants
    )
    has_ring_bonus = entites_involved and (reserve_anneaux >= 1)
    on_light = 1 <= reve_col <= 6 and not col_sombre[reve_col - 1]
    sprint_b = (18.0 if (patron_ray_set and on_light) else 12.0) if sprint_mode else 0.0

    # Cas A — Rêve portant déjà 1 Défenseur + Tambour (ou annonce Humains avec Tambour sur vide)
    is_tamb_relief = cfg.tambour_appel and (
        (occ_real == 1 and has_tamb) or (occ_real == 0 and ally_humains_with_tamb)
    )
    if is_tamb_relief:
        continu_useful = (not is_neutralized) and td.mode == "CONTINU" and frontier_threat
        if not in_zone:
            return 22.0 if continu_useful else -25.0
        if n_vis_on_reve >= 1:
            sc = 44.0 + 18.0 * float(min(3, n_vis_on_reve) - 1) + 8.0 * span_f
            if has_ring_bonus:
                sc += 14.0 * float(min(reserve_anneaux, n_vis_on_reve))
            if (not is_neutralized) and td.mode == "ETOUFFEMENT":
                sc += 6.0 * tile_knowledge
            return sc + etouffeur_bonus + sprint_b
        if n_secret == 0:
            return 22.0 if continu_useful else -25.0
        if continu_useful:
            return 22.0 + 10.0 * exp_hidden_on_reve
        if for_preselect:
            return 10.0 + 14.0 * exp_hidden_on_reve
        return -18.0 + 28.0 * exp_hidden_on_reve

    # Cas B — Rêve dans le sas (hors zone d'Oubli)
    if cfg.oubli_case_entiere and not in_zone:
        if occ_real == 0:
            sc = 18.0 + 8.0 * span_f + 10.0
            if not is_neutralized:
                sc += probe_val * 3.0
                if td.mode == "CONTINU" and frontier_threat:
                    sc += 10.0
            return sc + etouffeur_bonus + sprint_b
        # 2e Défenseur sans Tambour dans le sas
        needs_2_for_power = (
            (not is_neutralized)
            and td.mode == "ENGAGEMENT"
            and td.gouverneur == PEUPLE_HUMAINS
            and has_build_target
        ) or ((not is_neutralized) and td.mode == "CONTINU" and frontier_threat)
        if needs_2_for_power:
            return 22.0 + 6.0 * span_f
        if sprint_mode:
            return 22.0
        if reve_col - 1 > zone_max:
            return 16.0 if for_preselect else 12.0
        return 10.0 if for_preselect else -6.0

    # Cas C — Rêve en zone d'Oubli (hors Cas A)
    if cfg.oubli_case_entiere:
        if for_preselect:
            sc = 26.0 + 6.0 * span_f + (12.0 if occ_real == 1 else 6.0)
        else:
            sc = 18.0 + 8.0 * span_f + (18.0 if occ_real == 1 else 10.0)
        if n_vis_on_reve >= 1:
            vis_b = 22.0 + 16.0 * float(min(3, n_vis_on_reve) - 1)
            if occ_real == 1:
                sc += vis_b
            elif with_tamb and not cfg.tambour_appel:
                sc += vis_b + 6.0
            elif with_tamb and cfg.tambour_appel:
                sc += (0.65 if wave == 1 else 0.35) * vis_b
            else:
                sc += 0.55 * vis_b
            if has_ring_bonus:
                ring_b = 12.0 * float(min(reserve_anneaux, n_vis_on_reve))
                if occ_real == 1 or (with_tamb and not cfg.tambour_appel):
                    sc += ring_b
                else:
                    sc += 0.6 * ring_b
        else:
            sc += 12.0 * exp_hidden_on_reve * (1.25 if has_ring_bonus else 1.0)
        if not for_preselect and not is_neutralized:
            sc += probe_val * 3.0
        return sc + etouffeur_bonus + sprint_b

    # Test isolé de tambour_appel (sans oubli_case_entiere)
    if for_preselect:
        sc = 26.0 + 6.0 * span_f + (12.0 if occ_real == 1 else 6.0)
        if n_vis_on_reve >= 1:
            sc += 14.0 if occ_real == 1 else 6.0
        return sc
    sc = 18.0 + 8.0 * span_f + (18.0 if occ_real == 1 else 10.0)
    if n_vis_on_reve >= 1:
        if occ_real == 1:
            sc += 18.0
        elif occ_real == 0 and with_tamb:
            sc += 12.0 if wave == 1 else 6.0
        elif occ_real == 0:
            sc += 8.0
    if not is_neutralized:
        sc += probe_val * 3.0
    return sc + etouffeur_bonus + sprint_b


def _d2ter_reve_die_cost(
    d: int,
    *,
    cfg: GameConfig,
    t_seat: int,
    tiles: Sequence[Any],
    reserve_anneaux: int,
    tent_subs: Sequence[tuple[int, Action]] = (),
    other_frontier_cols: Sequence[tuple[int, int]] = (),
) -> float | None:
    """Retourne un coût négatif si le dé ``d`` tombe sous un Rêve armé en zone d'Oubli, sinon None."""
    zone_max = max_col_oubli_reve(cfg)
    if cfg.oubli_case_entiere and not (1 <= d <= zone_max):
        return None
    for t in tiles:
        tid = t.tile_id
        if (
            t.status != STATUS_ACTIF
            or CATALOG_30_TILES[tid].famille != FAMILLE_REVE
            or not (1 <= t.reve_col <= zone_max)
        ):
            continue
        rc = t.reve_col
        if cfg.oubli_case_entiere:
            if rc != d:
                continue
        else:
            f0, f1 = cfg.tile_frontier_seats(tid)
            if t_seat not in (f0, f1) or rc > d:
                continue
            if any(
                ms in (f0, f1) and rc <= col_m < d for ms, col_m in other_frontier_cols
            ):
                continue
        eff_occ = list(t.occupants)
        eff_tamb = bool(t.tambour)
        for s_t, act_t in tent_subs:
            if act_t and act_t[0] == "TUILE" and str(act_t[1]) == tid:
                eff_occ.append(s_t)
                if bool(act_t[2]) and cfg.peuples[s_t] == PEUPLE_HUMAINS:
                    eff_tamb = True
        armed = (
            (len(eff_occ) >= 2)
            if cfg.tambour_appel
            else (len(eff_occ) + (1 if eff_tamb else 0) >= 2)
        )
        if armed:
            ent_part = any(cfg.peuples[s_o] == PEUPLE_ENTITES for s_o in eff_occ)
            return -24.0 if (ent_part and reserve_anneaux >= 1) else -18.0
    return None


def compute_wave2_confirm_assignments(
    obs: PlayerObservation,
    *,
    pairing_convention: bool = True,
    cap_vigil_to_quorum: bool = False,
    clairiere_audace: bool = False,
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
    if obs.config.oubli_case_entiere:
        zone_max_c = max_col_oubli_reve(obs.config)
        by_active_reve_1: dict[str, list[int]] = {}
        for s_t, t_act in obs.tentative_wave2:
            if t_act and t_act[0] == "TUILE":
                tid_t = str(t_act[1])
                to_t = tile_map.get(tid_t)
                if (
                    to_t is not None
                    and to_t.status == STATUS_ACTIF
                    and CATALOG_30_TILES[tid_t].famille == FAMILLE_REVE
                    and 1 <= to_t.reve_col <= zone_max_c
                    and len(to_t.occupants) == 1
                    and not to_t.tambour
                ):
                    by_active_reve_1.setdefault(tid_t, []).append(s_t)
        for tid_r, cands_r in by_active_reve_1.items():
            td_r = CATALOG_30_TILES[tid_r]
            s_win = min(
                cands_r,
                key=lambda s: (
                    0
                    if peuples[s] == td_r.gouverneur
                    else (1 if peuples[s] == td_r.voisin else 2),
                    UNIVERSAL_RANK[peuples[s]],
                ),
            )
            free_refl.discard(s_win)
    cheffe_etat = 0
    cheffe_ready_ids: set[str] = set()
    if obs.config.cheffe_chantier_entame:
        cheffe_etat, cheffe_ready_ids = _humains_engagement_reve_ready_2places(
            obs.config,
            obs.tiles,
            obs.tentative_wave2,
            obs.hands,
            obs.tambour_en_reserve,
        )
        if cheffe_etat == 2 and cheffe_ready_ids:
            for s_t, t_act in obs.tentative_wave2:
                if (
                    t_act
                    and t_act[0] == "TUILE"
                    and str(t_act[1]) in cheffe_ready_ids
                ):
                    free_refl.discard(s_t)
    solo_openers = sorted(
        solo_raw,
        key=lambda item: (
            0 if item[1] in locked_set else 1,
            UNIVERSAL_RANK[peuples[item[1]]],
            item[0],
        ),
    )
    if cheffe_etat == 2 and not any(
        to_c.status == STATUS_A_CONSTRUIRE and len(to_c.occupants) >= 1
        for to_c in obs.tiles
    ):
        for tid_c, s_open_c in solo_openers:
            if s_open_c not in assigned:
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

    if by_vigil_tid or (cap_vigil_to_quorum and veillee.places_communes and w1_vigil_seats):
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
            cand_v = {
                s
                for sieges in by_vigil_tid.values()
                for s in sieges
                if s not in w1_vigil_seats
            }
            libres_v = sorted(
                to_l.tile_id
                for to_l in obs.tiles
                if to_l.status == STATUS_EN_REPOUSSE
                and not to_l.repousse_epuisee
                and to_l.free_places >= 1
                and CATALOG_30_TILES[to_l.tile_id].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            )
            if veillee.d_office or cap_vigil_to_quorum:
                excluded_office = sorted(
                    cand_v & veillee.d_office,
                    key=lambda s: UNIVERSAL_RANK[peuples[s]],
                )
                file_v = sorted(
                    cand_v - veillee.d_office,
                    key=lambda s: UNIVERSAL_RANK[peuples[s]],
                )
                needed_v = max(
                    0,
                    veillee.joueurs_a_reunir()
                    - len(veillee.hors_d_office(w1_vigil_seats)),
                )
                recruited_v: list[int] = []
                if (
                    cap_vigil_to_quorum
                    and pairing_convention
                    and len(file_v) < needed_v
                    and not obs.config.disable_triomphe
                    and not obs.post_triomphe
                    and obs.tour <= 6
                    and not all(obs.col_sombre)
                ):
                    voix_manquantes = needed_v - len(file_v)
                    if len(libres_v) >= len(file_v) + voix_manquantes:
                        tent_map = {s_t: t_act for s_t, t_act in obs.tentative_wave2}
                        ray_threats_c = tuple(
                            _visible_threat_for_ray(obs, r) for r in obs.rayons
                        )
                        tent_f_cnt: dict[tuple[int, int], int] = {}
                        for _st, t_act in obs.tentative_wave2:
                            if t_act and t_act[0] == "FORET":
                                kf = (int(t_act[1]), int(t_act[2]))
                                tent_f_cnt[kf] = tent_f_cnt.get(kf, 0) + (
                                    2 if bool(t_act[3]) else 1
                                )
                        percees_base = sum(
                            len(r.jetons_percee) for r in obs.rayons
                        ) + sum(
                            1
                            for rs_i, (sv, rg, gp) in enumerate(ray_threats_c)
                            if sv > 0.0 and gp > tent_f_cnt.get((rs_i, rg), 0)
                        )
                        n_sec_c = sum(
                            1
                            for sd in obs.seat_draws
                            if sd.seat != obs.observer_seat
                            and not sd.is_public
                            and sd.has_secret_draw
                        )
                        if n_sec_c >= (5 if clairiere_audace else 3):
                            percees_base += 1
                        eligible_v: list[tuple[int, int, int, int]] = []
                        file_v_set = set(file_v)
                        for s_c in sorted(
                            free_refl, key=lambda s: UNIVERSAL_RANK[peuples[s]]
                        ):
                            if (
                                s_c in w1_vigil_seats
                                or s_c in file_v_set
                                or s_c in veillee.d_office
                                or obs.hands[s_c] < 1
                            ):
                                continue
                            act_c = tent_map.get(s_c)
                            breaks_parade = 0
                            is_tile_act = 0
                            if act_c and act_c[0] == "FORET":
                                r_c, rg_c, wd_c = (
                                    int(act_c[1]),
                                    int(act_c[2]),
                                    bool(act_c[3]),
                                )
                                sv_c, t_rg_c, gp_c = ray_threats_c[r_c]
                                ray_c = obs.rayons[r_c]
                                is_last_c = (
                                    ray_c.total_arbres > 0
                                    and ray_c.total_arbres
                                    == ray_c.parcelles[rg_c - 1].arbres_debout
                                )
                                if sv_c > 0.0 and rg_c == t_rg_c and gp_c > 0:
                                    if (
                                        rg_c == 5
                                        or obs.patron_ray == r_c
                                        or is_last_c
                                    ):
                                        continue
                                    tot_here = tent_f_cnt.get((r_c, rg_c), 0)
                                    drop = 2 if wd_c else 1
                                    if tot_here >= gp_c > tot_here - drop:
                                        breaks_parade = 1
                            elif act_c and act_c[0] == "TUILE":
                                is_tile_act = 1
                            eligible_v.append(
                                (breaks_parade, is_tile_act, UNIVERSAL_RANK[peuples[s_c]], s_c)
                            )
                        eligible_v.sort()
                        if len(eligible_v) >= voix_manquantes:
                            picked_v = eligible_v[:voix_manquantes]
                            percees_proj = percees_base + sum(x[0] for x in picked_v)
                            marge_eveil = veillee.marge(len(w1_vigil_seats) + needed_v)
                            if marge_eveil > percees_proj:
                                recruited_v = [x[3] for x in picked_v]
                if recruited_v:
                    all_v = file_v + recruited_v
                    cap_v = min(len(libres_v), needed_v)
                    vigil_winners = list(
                        zip(libres_v[:cap_v], all_v[:cap_v], strict=False)
                    )
                    vigil_losers = all_v[cap_v:] + excluded_office
                else:
                    cap_v = min(len(libres_v), needed_v)
                    vigil_winners = list(
                        zip(libres_v[:cap_v], file_v[:cap_v], strict=False)
                    )
                    vigil_losers = file_v[cap_v:] + excluded_office
            else:
                file_v = sorted(
                    cand_v,
                    key=lambda s: UNIVERSAL_RANK[peuples[s]],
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


def _is_couchee_machine_piece(
    cfg: GameConfig, rayons: Sequence[Any], piece: BagPiece
) -> bool:
    """True si le jeton appartient à une figurine Machine actuellement couchée."""
    if piece.kind != PIECE_KIND_MACHINE or piece.peuple is None or piece.subtype is None:
        return False
    ms = cfg.seat_of(piece.peuple)
    if ms is None:
        return False
    ray = rayons[ms]
    if ray.est_rase:
        return False
    mach = ray.abatteuse if piece.subtype == MACHINE_ABATTEUSE else ray.bulldozer
    return bool(mach.couchee)


def _visible_machine_col_counts(
    obs: PlayerObservation,
    *,
    blind_own_draw: bool = False,
) -> dict[int, int]:
    """Compte par colonne (1..6) les machines actives non anneautées visibles de l'observateur."""
    counts: dict[int, int] = {}
    seen_machs: set[tuple[int, str]] = set()
    cfg = obs.config
    for rs in cfg.universal_seats:
        r = obs.rayons[rs]
        if r.est_rase:
            continue
        for m in (r.abatteuse, r.bulldozer):
            if not m.retiree and not m.couchee and m.anneaux == 0 and m.track_col > 0:
                counts[m.track_col] = counts.get(m.track_col, 0) + 1
                seen_machs.add((rs, m.mtype))
    for s_d in cfg.universal_seats:
        sd = obs.seat_draws[s_d]
        if blind_own_draw and sd.seat == obs.observer_seat and not sd.is_public:
            continue
        piece = sd.revealed_piece
        dice = sd.dice
        if (
            s_d == obs.observer_seat
            and piece is None
            and obs.own_drawn_piece is not None
            and not blind_own_draw
        ):
            piece = obs.own_drawn_piece
            dice = obs.own_dice
        if piece is None or piece.kind != PIECE_KIND_MACHINE or not dice:
            continue
        ms = cfg.seat_of(piece.peuple or "")
        if ms is None or obs.rayons[ms].est_rase:
            continue
        mtype = piece.subtype or MACHINE_ABATTEUSE
        if (ms, mtype) in seen_machs:
            continue
        mach = obs.rayons[ms].abatteuse if mtype == MACHINE_ABATTEUSE else obs.rayons[ms].bulldozer
        if mach.retiree or mach.couchee or mach.anneaux >= 1:
            continue
        col = dice[0]
        counts[col] = counts.get(col, 0) + 1
        seen_machs.add((ms, mtype))
    return counts


def _volet3a_forest_parade_bonus(
    obs: PlayerObservation,
    r_seat: int,
    rang: int,
    with_duel: bool,
    *,
    ally_def: int = 0,
    blind_own_draw: bool = False,
    include_hidden: bool = True,
) -> tuple[float, bool]:
    """Bonus Volet 3A / 3B (couchage, maintien et recul après Parade) pour une pose FORET.

    Retourne (bonus_score, annuler_penalite_surdefense).
    Strictement (0.0, False) lorsque parade_maintien, parade_couche et parade_super_recul sont éteints.
    """
    cfg = obs.config
    if (
        not cfg.parade_maintien
        and cfg.parade_couche == "aucun"
        and not cfg.parade_super_recul
    ):
        return (0.0, False)
    ray = obs.rayons[r_seat]
    if ray.est_rase:
        return (0.0, False)
    p = ray.parcelles[rang - 1]
    if p.piege:
        return (0.0, False)

    auras = ray_frontier_auras(cfg, {t.tile_id: t for t in obs.tiles}, r_seat)
    cur_def = effective_parcel_defense(p, auras, extra_pawns=ally_def)
    new_def = effective_parcel_defense(
        p, auras, extra_pawns=ally_def + 1, with_duel=with_duel
    )

    threats_here: list[tuple[str, int, float]] = []
    visible_mtypes: set[str] = set()
    for m_obs in (ray.abatteuse, ray.bulldozer):
        if m_obs.retiree or m_obs.couchee or m_obs.anneaux >= 1:
            continue
        if m_obs.track_col > 0:
            visible_mtypes.add(m_obs.mtype)
            tac = obs.tactic_at(m_obs.track_col)
            av_m = effective_avance_steps(tac, auras)
            if _advance_obs_pos(ray, m_obs.pos, av_m) == rang:
                seuil = effective_combat_seuil(p, tac, auras)
                threats_here.append((m_obs.mtype, seuil, 1.0))

    for s_d in cfg.universal_seats:
        sd = obs.seat_draws[s_d]
        if blind_own_draw and sd.seat == obs.observer_seat and not sd.is_public:
            continue
        piece = sd.revealed_piece
        dice = sd.dice
        if s_d == obs.observer_seat and piece is None and obs.own_drawn_piece is not None:
            piece = obs.own_drawn_piece
            dice = obs.own_dice
        if piece is None or piece.kind != PIECE_KIND_MACHINE or piece.peuple != ray.peuple or not dice:
            continue
        mtype = piece.subtype or MACHINE_ABATTEUSE
        mach = ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer
        if mach.retiree or mach.couchee or mach.anneaux >= 1:
            continue
        visible_mtypes.add(mtype)
        w_die = 1.0 / float(len(dice))
        for col in dice:
            tac = obs.tactic_at(col)
            av_m = effective_avance_steps(tac, auras)
            if _advance_obs_pos(ray, mach.pos, av_m) == rang:
                seuil = effective_combat_seuil(p, tac, auras)
                threats_here.append((mtype, seuil, w_die))

    if include_hidden:
        n_secret = sum(
            1
            for sd_s in obs.seat_draws
            if sd_s.seat != obs.observer_seat
            and not sd_s.is_public
            and sd_s.has_secret_draw
        )
        if n_secret > 0:
            u_secret, _ = deduce_unseen_pieces(obs)
            if u_secret:
                p_drawn = min(1.0, float(n_secret) / float(len(u_secret)))
                per_col = p_drawn / 6.0
                for mach in (ray.abatteuse, ray.bulldozer):
                    if (
                        mach.retiree
                        or mach.couchee
                        or mach.anneaux >= 1
                        or mach.track_col > 0
                        or mach.captive_anaconda
                        or mach.jeton_boite
                        or mach.mtype in visible_mtypes
                    ):
                        continue
                    for tac in obs.tactics:
                        av_m = effective_avance_steps(tac, auras)
                        if _advance_obs_pos(ray, mach.pos, av_m) == rang:
                            seuil = effective_combat_seuil(p, tac, auras)
                            threats_here.append((mach.mtype, seuil, per_col))

    if not threats_here:
        return (0.0, False)

    bonus = 0.0
    cancel_overdef_pen = False
    if cfg.parade_couche != "aucun" and obs.tour < 7:
        prime_cache: dict[str, float] = {}
        for mtype, seuil, prob in threats_here:
            p_c = prime_cache.get(mtype)
            if p_c is None:
                p_c = prime_couche_machine(cfg, obs.tour, obs.rayons, r_seat, mtype)
                prime_cache[mtype] = p_c
            if p_c <= 0.0:
                continue
            if cfg.parade_couche == "super":
                if (cur_def == seuil and new_def >= seuil + 1) or (
                    cur_def == seuil - 1 and with_duel and new_def >= seuil + 1
                ):
                    bonus += prob * (p_c * 34.0)
                    if prob >= 0.45:
                        cancel_overdef_pen = True
                elif cur_def < seuil and new_def == seuil:
                    bonus += prob * (p_c * 6.0)
            elif cfg.parade_couche == "toute" and cur_def < seuil <= new_def:
                bonus += prob * (p_c * 22.0)

    if cfg.parade_super_recul and obs.tour < 7:
        p_rec = prime_recul_super_parade(
            cfg,
            obs.tour,
            ray,
            rang,
            recoils_after_combat=auras.recoils_after_combat,
        )
        if p_rec > 0.0:
            for _mtype, seuil, prob in threats_here:
                if (cur_def == seuil and new_def >= seuil + 1) or (
                    cur_def < seuil and with_duel and new_def >= seuil + 1
                ):
                    bonus += prob * (p_rec * 28.0)
                    if prob >= 0.45:
                        cancel_overdef_pen = True
                elif cur_def < seuil and new_def == seuil:
                    bonus += prob * (p_rec * 4.5)

    if cfg.parade_maintien:
        p_parade = max(
            (
                prob
                for _, seuil, prob in threats_here
                if new_def >= seuil
                and (
                    cur_def < seuil + 1
                    if cfg.parade_couche == "super"
                    else cur_def <= seuil
                )
            ),
            default=0.0,
        )
        if p_parade > 0.0:
            p_ab = sum(pr for mt, _, pr in threats_here if mt == MACHINE_ABATTEUSE)
            p_bu = sum(pr for mt, _, pr in threats_here if mt != MACHINE_ABATTEUSE)
            if p_ab > 0.0 and p_bu > 0.0:
                bonus += min(p_ab, p_bu) * 26.0
            keep_5a = 0.0
            me = obs.observer_seat
            if (
                obs.tour < 7
                and not cfg.forbid_infiltrer
                and not obs.infiltre_absent_seats[me]
            ):
                keep_5a += 4.5 * facteur_infiltration_machines_debout(cfg, obs.rayons)
            if obs.observer_peuple == PEUPLE_REPTILES and obs.tour < 7 and not p.piege:
                keep_5a += 4.0
            has_rootable_frontier_tile = any(
                t_o.status == STATUS_ACTIF
                and CATALOG_30_TILES[t_o.tile_id].gouverneur == obs.observer_peuple
                and CATALOG_30_TILES[t_o.tile_id].famille != FAMILLE_REVE
                and ray.peuple
                in (
                    CATALOG_30_TILES[t_o.tile_id].gouverneur,
                    CATALOG_30_TILES[t_o.tile_id].voisin,
                )
                for t_o in obs.tiles
            )
            if has_rootable_frontier_tile:
                keep_5a += 6.5
            bonus += p_parade * keep_5a

    return (bonus, cancel_overdef_pen)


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
    auras = ray_frontier_auras(
        obs.config, {t.tile_id: t for t in obs.tiles}, ray.seat
    )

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
        if mach.retiree or mach.couchee or mach.anneaux >= 1:
            continue
        # Prendre le dé conservé si connu, ou le plus menaçant sous visibilité publique
        col = sd.dice[0]
        tac = obs.tactic_at(col)
        pos = _advance_obs_pos(
            ray,
            mach.pos,
            effective_avance_steps(tac, auras),
        )
        p = ray.parcelles[pos - 1]
        if p.piege:
            continue
        seuil = effective_combat_seuil(p, tac, auras)
        gap = pawns_needed_for_parade(p, seuil, auras)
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
        if (
            auras.protects_souches_with_insect
            and p.insectes >= 1
            and pos < 5
            and not patron_here
            and p.arbres_debout == 0
        ):
            sev *= 0.20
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
    sonde_coeur_atele: bool = False,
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
    t_map = {t.tile_id: t for t in obs.tiles}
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
        if mach.retiree or mach.couchee or mach.anneaux >= 1:
            continue
        auras = ray_frontier_auras(cfg, t_map, rs)
        patron_here = obs.patron_ray == rs
        ab_bonus = 5.0 if bp.subtype == MACHINE_ABATTEUSE else 0.0
        for tac in obs.tactics:
            pos = _advance_obs_pos(
                ray, mach.pos, effective_avance_steps(tac, auras)
            )
            p = ray.parcelles[pos - 1]
            if p.piege:
                continue
            seuil = effective_combat_seuil(p, tac, auras)
            cur_def = effective_parcel_defense(p, auras)
            gap = pawns_needed_for_parade(p, seuil, auras)
            if gap == 0:
                continue
            is_crit = patron_here or (pos == 5)
            is_last_tree_alert = (
                ray.total_arbres > 0 and ray.total_arbres == p.arbres_debout
            )
            if is_crit:
                base_sev = 48.0 + p.arbres_debout * 4.0 + p.souches * 1.5 + ab_bonus
                if sonde_coeur_atele and pos == 5 and (p.arbres_debout + p.souches) >= 1:
                    base_sev *= 1.35
            elif is_last_tree_alert:
                base_sev = 34.0 + p.arbres_debout * 4.0 + p.souches * 1.5 + ab_bonus
            else:
                base_sev = (
                    8.0
                    + float(p.arbres_debout) * (3.0 - 1.3 * rem_f)
                    + float(p.souches) * 2.0
                    + (2.5 if bp.subtype == MACHINE_ABATTEUSE else 3.5)
                )
                if (
                    auras.protects_souches_with_insect
                    and p.insectes >= 1
                    and p.arbres_debout == 0
                ):
                    base_sev *= 0.20
            mult = 1.0
            if wave == 2 and partner_reasoning >= 1 and p.defenseurs:
                mult = 1.35 if gap == 1 else 1.15
            elif wave == 2 and partner_reasoning >= 2 and cur_def >= seuil:
                mult = 0.0
            out[(rs, pos)] = out.get((rs, pos), 0.0) + per_col_w * base_sev * mult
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
        if len(options) == 1:
            return options[0]
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        pool = non_pass if non_pass else list(options)
        if context == "STEP3_NID_PARCEL":
            return max(
                pool,
                key=lambda o: (
                    score_nid_parcel_choice(
                        obs.config,
                        tile_id,
                        obs.rayons,
                        obs.reserve_insectes,
                        int(o[1]),
                        int(o[2]),
                        obs.tour,
                    ),
                    int(o[2]),
                    -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                ),
            )
        if pool and pool[0][0] == "GLISSER":
            k_g = tile_glides_per_defender(obs.config, tile_id)
            if k_g >= 1:
                t_map = {t.tile_id: t for t in obs.tiles}
                v_cols = _visible_machine_col_counts(obs)
                return max(
                    pool,
                    key=lambda o: (
                        score_reve_glide_target(
                            obs.config,
                            obs.tour,
                            obs.col_sombre,
                            obs.patron_ray is not None,
                            obs.rayons,
                            t_map,
                            str(o[1]),
                            k_g,
                            visible_machine_cols=v_cols,
                        ),
                        -CATALOG_30_TILES[str(o[1])].num,
                    ),
                )
        return pool[0]

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = (obs, legal_actions)
        return ("PASSER",)


_PROBE_AGENT = _FastGreedyConcertation()


# --- Bots aléatoires de référence ---


def _semantic_rand_u64(seed: int, obs: PlayerObservation, tag: str) -> int:
    """Aléa déterministe indexé par (seed, tour, peuple, étape, vague, tag) — invariant par siège."""
    payload = f"{seed}:{obs.tour}:{obs.observer_peuple}:{obs.etape}:{obs.wave}:{tag}".encode()
    raw = int.from_bytes(hashlib.sha256(payload).digest()[:8], "big", signed=False)
    z = (raw + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF


def _semantic_rand_01(seed: int, obs: PlayerObservation, tag: str) -> float:
    return float(_semantic_rand_u64(seed, obs, tag) >> 11) / float(1 << 53)


def _strip_hidden_ablation(obs: PlayerObservation) -> PlayerObservation:
    """Retire `hidden_neutralized_tiles` de la vue de planification des bots (`muette_a_l_insu`)."""
    if not obs.config.hidden_neutralized_tiles:
        return obs
    return dataclass_replace(
        obs,
        config=dataclass_replace(obs.config, hidden_neutralized_tiles=frozenset()),
    )


def _candidat_confirm_assignments(
    obs: PlayerObservation,
    *,
    bot_seed: int,
    pairing_convention: bool,
) -> dict[int, str | None]:
    """Appariement neutre en passe de confirmation `v1_0_candidat` (C.1B + bris d'égalité neutre)."""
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
                and (len(to_t.occupants) + (1 if to_t.tambour else 0)) == 0
            ):
                by_zero_tid.setdefault(tid_t, []).append((s_t, bool(t_act[2])))

    solo_raw: list[tuple[str, int]] = []
    # Bris d'égalité neutre (sans biais #01 -> #30 ni numéro de siège brut)
    for tid in sorted(
        by_zero_tid.keys(),
        key=lambda t: (derived_seed(f"tie:{bot_seed}:pair:{obs.tour}:{t}"), t),
    ):
        subs_t = by_zero_tid[tid]
        td_t = CATALOG_30_TILES[tid]
        tot_places = sum(2 if wt else 1 for _, wt in subs_t)
        if tot_places >= 2:
            ordered_s = sorted(
                (s for s, _ in subs_t),
                key=lambda s: (
                    0 if peuples[s] in (td_t.gouverneur, td_t.voisin) else 1,
                    UNIVERSAL_RANK[peuples[s]],
                ),
            )
            kept: list[int] = []
            used_p = 0
            subs_map = dict(subs_t)
            for s in ordered_s:
                cost = 2 if subs_map[s] else 1
                if used_p + cost <= 2 or not kept:
                    kept.append(s)
                    used_p += cost
            for s in kept:
                assigned[s] = tid
            for s in ordered_s:
                if s not in kept and s not in locked_set:
                    assigned[s] = None
        elif len(subs_t) == 1:
            solo_raw.append((tid, subs_t[0][0]))

    free_refl: list[int] = [
        s_t
        for s_t, _ in obs.tentative_wave2
        if s_t not in locked_set and s_t not in assigned
    ]
    solo_openers = sorted(
        solo_raw,
        key=lambda item: (
            0 if item[1] in locked_set else 1,
            derived_seed(f"tie:{bot_seed}:pair:{obs.tour}:{item[0]}"),
            UNIVERSAL_RANK[peuples[item[1]]],
        ),
    )
    if pairing_convention:
        for tid, s_open in solo_openers:
            if s_open in assigned:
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
                free_refl.remove(s_open) if s_open in free_refl else None
                free_refl.remove(s_partner)

    for _tid, s_open in solo_openers:
        if s_open not in assigned and s_open not in locked_set:
            assigned[s_open] = None
    return assigned


def candidat_tenir_fast_policy(state: GameState, req: DecisionRequest) -> Action:
    """Politique légère non-branchante pour `Tenir coûte que coûte` dans les déroulés internes."""
    if ("TENIR",) not in req.options:
        return req.options[0]
    if ("LAISSER_PERCER",) not in req.options:
        return ("TENIR",)
    if all(state.col_sombre):
        return ("TENIR",)
    seat = req.seat
    if state.patron_ray == seat:
        return ("TENIR",)
    p_rang = 0
    for part in req.context.split(":"):
        if part.startswith("p") and part[1:].isdigit():
            p_rang = int(part[1:])
            break
    if p_rang == 5:
        return ("TENIR",)
    if 1 <= p_rang <= 5:
        ray = state.rayons[seat]
        p = ray.parcelles[p_rang - 1]
        if ":ABATTEUSE:" in req.context and p.arbres_debout >= 2:
            return ("TENIR",)
        tot_a = ray.total_arbres()
        if tot_a > 0 and tot_a <= p.arbres_debout:
            return ("TENIR",)
        if p.arbres_debout + p.souches <= 2 and bool(p.nids):
            return ("TENIR",)
    ct = state.central_track
    if ct is not None and ct.famille == "EVEIL" and ct.remaining <= 2:
        return ("TENIR",)
    return ("LAISSER_PERCER",)


def _derniere_accalmie_dispute_counts(options: Sequence[Action]) -> dict[tuple[Any, ...], int]:
    src_tiles: dict[tuple[Any, ...], set[str]] = {}
    for a in options:
        if a and a[0] == "ENRACINER":
            sk = (str(a[2]), int(a[3]), int(a[4]))
            src_tiles.setdefault(sk, set()).add(str(a[1]))
    return {sk: len(tids) for sk, tids in src_tiles.items()}


def candidat_derniere_accalmie_choice(
    state: GameState, options: tuple[Action, ...]
) -> Action:
    """Enracine systématiquement en privilégiant la Repousse puis le pion source le moins disputé."""
    enr = [a for a in options if a[0] == "ENRACINER"]
    if not enr:
        return options[0]
    sym_g, sym_r, sym_n = state.config.repousse_symbols
    disputes = _derniere_accalmie_dispute_counts(enr)
    return max(
        enr,
        key=lambda a: (
            (
                sym_n
                if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_NID
                else (
                    sym_r
                    if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_REVE
                    else sym_g
                )
            ),
            -disputes[(str(a[2]), int(a[3]), int(a[4]))],
            -CATALOG_30_TILES[str(a[1])].num,
        ),
    )


def candidat_fast_default_choice(state: GameState, req: DecisionRequest) -> Any:
    """Réponse rapide générique et déterministe à une `DecisionRequest` dans un clone candidat."""
    options = req.options
    if len(options) == 1:
        return options[0]
    if req.kind == "CONCERTATION_ORDER":
        return req.order_items
    if req.kind == "ASSAUT_CHOICE":
        return candidat_tenir_fast_policy(state, req)
    if req.context == "CAND_DERNIERE_ACCALMIE":
        return candidat_derniere_accalmie_choice(state, options)
    is_nid_placement = req.context == "CAND_PLACEMENT_NID" or (
        req.kind == "CONCERTATION_OPTION"
        and req.tile_id in CATALOG_30_TILES
        and CATALOG_30_TILES[req.tile_id].famille == FAMILLE_NID
        and all(
            isinstance(o, tuple) and len(o) == 3 and o[0] == "PARCELLE"
            for o in options
        )
    )
    if is_nid_placement:
        peuples = state.config.peuples
        return max(
            options,
            key=lambda o: (
                state.rayons[int(o[1])].parcelles[int(o[2]) - 1].arbres_debout,
                int(o[2]),
                -UNIVERSAL_RANK[peuples[int(o[1])]],
            ),
        )
    if req.kind == "CONCERTATION_ACCALMIE":
        enr = [a for a in options if a[0] == "ENRACINER"]
        if enr and all(state.col_sombre):
            return candidat_derniere_accalmie_choice(state, tuple(enr))
        return ("PASSER",) if ("PASSER",) in options else options[0]
    actifs = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
    if not actifs:
        return options[0]
    if essai_en_jeu(state) and req.tile_id in state.config.cartes_remodelees and ("PASSER",) in options:
        # Cartes remodelées : leurs pouvoirs facultatifs ont un prix ; on ne les suppose pas joués au hasard
        return ("PASSER",)
    return min(actifs, key=lambda o: _canonical_choice_key(state.config.peuples, o))


def candidat_fast_finish_turn(state: GameState, *, max_steps: int = 48) -> None:
    """Termine le tour courant (ou atteint le Décompte) sur un clone rapide `v1_0_candidat`."""
    for _ in range(max_steps):
        if state.result is not None:
            return
        req = advance_until_decision(state, stop_after_turn=True)
        if req is None:
            return
        ch = candidat_fast_default_choice(state, req)
        apply_decision(state, ch, actor_seat=req.seat, request_id=req.request_id)


def evaluate_candidat_open_options(
    obs: PlayerObservation,
    options: tuple[Any, ...],
    *,
    objective: ObjectiveMode,
    weights: ValueWeights,
    target_ratio: float,
    max_options: int = 24,
) -> list[tuple[Any, float]] | None:
    """Évalue génériquement toutes les options légales via `clone_fast()` + `TurnCursor`.

    Zéro code spécifique par carte : toute carte réelle ou carte fantôme ajoutée dynamiquement
    au catalogue/registre est jouée automatiquement par cette fonction.
    """
    clean_obs = _strip_hidden_ablation(obs)
    probe = reconstruct_open_state(clean_obs)
    req = advance_until_decision(probe, stop_after_turn=True)
    if req is None or req.seat != obs.observer_seat or req.options != options:
        return None
    pool = list(options)
    if essai_en_jeu(obs):
        max_options = max(max_options, 48)  # règles à l'essai : une Carte peut viser toutes les parcelles de la table
    if len(pool) > max_options:
        peuples = obs.config.peuples
        if req.context == "CAND_DERNIERE_ACCALMIE":
            # Préserver prioritairement les Enracinements de plus forte Repousse et pions les moins disputés
            disputes = _derniere_accalmie_dispute_counts(pool)
            sym_g, sym_r, sym_n = obs.config.repousse_symbols
            enr = [a for a in pool if a[0] == "ENRACINER"]
            enr.sort(
                key=lambda a: (
                    -(
                        sym_n
                        if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_NID
                        else (
                            sym_r
                            if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_REVE
                            else sym_g
                        )
                    ),
                    disputes[(str(a[2]), int(a[3]), int(a[4]))],
                    _canonical_choice_key(peuples, a),
                )
            )
            keep = enr[: max_options - 1]
            if ("PASSER",) in pool and ("PASSER",) not in keep:
                keep.append(("PASSER",))
            pool = keep
        else:
            keep = [o for o in pool if o[0] in ("PASSER", "ARRETER")][:1]
            rest = sorted(
                (o for o in pool if o not in keep),
                key=lambda o: _canonical_choice_key(peuples, o),
            )
            step = max(1, len(rest) // max(1, max_options - len(keep)))
            pool = keep + rest[::step][: max_options - len(keep)]

    disputes_all = (
        _derniere_accalmie_dispute_counts(options)
        if req.context == "CAND_DERNIERE_ACCALMIE"
        else {}
    )
    scored: list[tuple[Any, float]] = []
    for opt in pool:
        sim = probe.clone_fast()
        apply_decision(sim, opt, actor_seat=req.seat, request_id=req.request_id)
        candidat_fast_finish_turn(sim)
        val = evaluate_state_candidat(sim, objective, weights, target_ratio)
        if req.context == "CAND_DERNIERE_ACCALMIE" and opt[0] == "ENRACINER":
            sk = (str(opt[2]), int(opt[3]), int(opt[4]))
            # Bris d'égalité en faveur du pion source le moins disputé
            val -= 0.01 * float(disputes_all.get(sk, 1))
        scored.append((opt, val))
    return scored


class UniformRandomAgent:
    """Bot aléatoire légal uniforme (flux BotRng indépendant par Peuple)."""

    def __init__(self, bot_seed: int = 0) -> None:
        self.bot_seed = int(bot_seed)
        self.rng = BotRng(bot_seed)

    def _pick(self, obs: PlayerObservation, seq: Sequence[Action]) -> Action:
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT and len(seq) > 1:
            ordered = sorted(seq, key=lambda act: _action_tie_key(obs, act))
            idx = _semantic_rand_u64(
                self.bot_seed, obs, f"pick:{len(ordered)}:{obs.etape}"
            ) % len(ordered)
            return ordered[idx]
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
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            return int(_semantic_rand_u64(self.bot_seed, obs, "die") & 1)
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
        coin = (
            int(_semantic_rand_u64(self.bot_seed, obs, f"ord:{len(items)}") & 1)
            if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT
            else self.rng.randbelow(obs.observer_peuple, 2)
        )
        if coin == 0:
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
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            f_idx = _semantic_rand_u64(
                self.bot_seed, obs, f"fam:{len(fam_keys)}"
            ) % len(fam_keys)
            chosen_fam = fam_keys[f_idx]
            bucket = sorted(groups[chosen_fam], key=lambda act: _action_tie_key(obs, act))
            b_idx = _semantic_rand_u64(
                self.bot_seed, obs, f"fam_item:{chosen_fam}:{len(bucket)}"
            ) % len(bucket)
            return bucket[b_idx]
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
        clairiere_bonus: float = 0.0,
        tile_calibration: float = 0.0,
        tile_pose_bonus: float | None = None,
        pairing_convention: bool = True,
        convention_entraide: bool | None = None,
        sonde_coeur_atele: bool = False,
        sonde_gardiens_v1: bool = False,
        sonde_clairiere_audace: bool = False,
        _skip_hidden_map: bool = False,
    ) -> None:
        self.bot_seed = int(bot_seed)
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
        self.clairiere_bonus = float(clairiere_bonus)
        self.tile_calibration = float(tile_calibration)
        self.tile_pose_bonus: float | None = (
            None if tile_pose_bonus is None else float(tile_pose_bonus)
        )
        self.pairing_convention = (
            bool(pairing_convention)
            if convention_entraide is None
            else bool(convention_entraide)
        )
        self.sonde_coeur_atele = bool(sonde_coeur_atele)
        self.sonde_gardiens_v1 = bool(sonde_gardiens_v1)
        self.sonde_clairiere_audace = bool(sonde_clairiere_audace)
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
            return min(
                ties, key=lambda act: _action_tie_key(obs, act, bot_seed=self.bot_seed)
            )
        # Tri canonique indépendant du numéro de siège (garantit symétrie 0.000)
        ordered = sorted(
            scored,
            key=lambda item: _action_tie_key(obs, item[0], bot_seed=self.bot_seed),
        )

        max_s = max(sc for _, sc in ordered)
        inv_t = 1.0 / max(1e-6, self.temperature)
        exps = [math.exp(max(-40.0, (sc - max_s) * inv_t)) for _, sc in ordered]
        tot = sum(exps)
        if tot <= 0.0:
            return ordered[0][0]
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            u = _semantic_rand_01(self.bot_seed, obs, f"sel:{len(ordered)}") * tot
        else:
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
        cfg = obs.config
        td = CATALOG_30_TILES[tile_id]
        if (
            self.horizon >= 5
            and self.tile_knowledge >= 1.0
            and tile_grants_auto_vigil(cfg, tile_id)
        ):
            if to.status == STATUS_ACTIF:
                return 0.0
            if to.status == STATUS_A_CONSTRUIRE:
                rem_clairiere = max(
                    0, (6 if cfg.build_end_of_turn else 7) - obs.tour
                )
                if (
                    rem_clairiere <= 0
                    or cfg.disable_triomphe
                    or obs.post_triomphe
                    or not cfg.clairiere
                    or self.objective == ObjectiveMode.CONSERVATION_PURE
                ):
                    return 0.0
                clairiere_intent = (
                    self.clairiere_bonus > 0.0
                    or self.sprint_mode
                    or self.objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE
                )
                other_style = (
                    self.jardinier_bonus > 0.0
                    or self.sabotage_bonus > 0.0
                    or self.control_bonus > 0.0
                    or self.etouffeur_bonus > 0.0
                )
                size_f_map = {3: 1.35, 4: 1.20, 5: 1.10, 6: 0.85}
                size_f = size_f_map.get(cfg.n_players, 1.0)
                gn_rooted = 0
                avail_sanc = 0
                gn_active = 0
                gn_easy = 0
                for t_o in obs.tiles:
                    if t_o.tile_id == tile_id:
                        continue
                    fam_o = CATALOG_30_TILES[t_o.tile_id].famille
                    if fam_o not in (FAMILLE_GARDIEN, FAMILLE_NID):
                        continue
                    if t_o.status == STATUS_EN_REPOUSSE:
                        gn_rooted += 1
                        if not t_o.repousse_epuisee:
                            avail_sanc += 1
                    elif t_o.status == STATUS_ACTIF:
                        gn_active += 1
                    elif t_o.status == STATUS_A_CONSTRUIRE and (
                        len(t_o.occupants) >= 1
                        or tile_auto_roots_clairiere_on_eclosion(cfg, t_o.tile_id)
                    ):
                        gn_easy += 1
                if not clairiere_intent and not other_style:
                    quorum_with_auto = max(1, (cfg.n_players // 2 + 1) - 1)
                    if not (
                        avail_sanc >= quorum_with_auto
                        and gn_rooted >= max(2, quorum_with_auto)
                    ):
                        return 0.0
                if gn_rooted >= 1:
                    sanc_f = 1.35
                elif gn_active >= 1 or gn_easy >= 1:
                    sanc_f = 1.12
                else:
                    sanc_f = 0.85
                dur_f = 0.45 + 0.55 * min(1.0, float(rem_clairiere) / 4.0)
                return 1.15 * size_f * sanc_f * dur_f * self.tile_knowledge
        val = 0.0
        if td.is_voluntary_gardien and to.status == STATUS_ACTIF:
            k_glides = tile_glides_per_defender(cfg, tile_id)
            glide_probe_val = 0.0
            has_active_reve_on_track = False
            if k_glides >= 1:
                t_map = {t.tile_id: t for t in obs.tiles}
                act_reves = [
                    t_r
                    for t_r in obs.tiles
                    if t_r.status == STATUS_ACTIF
                    and CATALOG_30_TILES[t_r.tile_id].famille == FAMILLE_REVE
                    and t_r.reve_col > 0
                ]
                if not act_reves:
                    return 0.0
                has_active_reve_on_track = True
                v_cols = _visible_machine_col_counts(
                    obs, blind_own_draw=self.blind_own_draw
                )
                best_g = max(
                    score_reve_glide_target(
                        cfg,
                        obs.tour,
                        obs.col_sombre,
                        obs.patron_ray is not None,
                        obs.rayons,
                        t_map,
                        t_r.tile_id,
                        k_glides,
                        visible_machine_cols=v_cols,
                    )
                    for t_r in act_reves
                )
                glide_probe_val = max(0.0, best_g / 20.0)

            f0, f1 = cfg.tile_frontier_seats(tile_id)
            has_visible_frontier = False
            for sd_obs in obs.seat_draws:
                dp_obs = sd_obs.revealed_piece
                if (
                    dp_obs is None
                    or dp_obs.kind != PIECE_KIND_MACHINE
                    or not sd_obs.dice
                ):
                    continue
                ms_obs = cfg.seat_of(dp_obs.peuple or "")
                if ms_obs in (f0, f1):
                    has_visible_frontier = True
                    break
            has_any_on_track = any(
                r.abatteuse.track_col > 0 or r.bulldozer.track_col > 0
                for r in obs.rayons
            )
            if (
                not has_visible_frontier
                and not has_any_on_track
                and not has_active_reve_on_track
            ):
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
                ms = cfg.seat_of(dp.peuple or "")
                if ms in (f0, f1):
                    col = sd.dice[0]
                    base_st.machine_of(ms, dp.subtype or "").track_col = col
                    has_threat_on_frontier = True
                elif k_glides >= 1 and ms is not None:
                    base_st.machine_of(ms, dp.subtype or "").track_col = sd.dice[0]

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
            if k_glides >= 1:
                val = max(val, glide_probe_val)
        elif td.is_voluntary_gardien and to.status == STATUS_A_CONSTRUIRE:
            val = 0.8 if obs.tour <= 5 else (0.3 if obs.tour == 6 else 0.0)
            if (
                obs.tour <= 5
                and tile_glides_per_defender(cfg, tile_id) >= 2
                and any(
                    CATALOG_30_TILES[t_r.tile_id].famille == FAMILLE_REVE
                    and t_r.status in (STATUS_ACTIF, STATUS_A_CONSTRUIRE)
                    for t_r in obs.tiles
                )
            ):
                val += 0.55
        elif td.famille == FAMILLE_NID:
            # Sonde générique : valeur de pouvoir spécial si non neutralisé
            val = 0.9 if obs.tour <= 5 else 0.35
            if to.status == STATUS_A_CONSTRUIRE and obs.tour <= 5:
                aura_p = frontier_aura_pressure_score(cfg, tile_id, obs.rayons, obs.tour)
                if aura_p > 0.0:
                    val = max(val, 0.80 + 0.95 * aura_p)
                elif tile_auto_roots_clairiere_on_eclosion(cfg, tile_id):
                    f0, f1 = cfg.tile_frontier_seats(tile_id)
                    ready_ins = obs.reserve_insectes >= 1 and any(
                        p.insectes >= 1
                        for fs in (f0, f1)
                        for p in obs.rayons[fs].parcelles
                        if p.est_boisee_non_couverte
                    )
                    val += 0.65 if ready_ins else 0.25
        elif td.famille == FAMILLE_REVE:
            val = 0.7 if obs.tour <= 5 else 0.3
        elif td.is_reflex_gardien:
            val = 0.65 if obs.tour <= 5 else 0.25
            if to.status == STATUS_A_CONSTRUIRE and obs.tour <= 5:
                aura_p = frontier_aura_pressure_score(cfg, tile_id, obs.rayons, obs.tour)
                if aura_p > 0.0:
                    val = max(val, 0.70 + 0.95 * aura_p)
                if self.sonde_coeur_atele and tile_coeur_defense_bonus(cfg, tile_id) > 0:
                    f0_c, f1_c = cfg.tile_frontier_seats(tile_id)
                    coeur_trees = sum(
                        obs.rayons[fs].parcelles[4].arbres_debout
                        + obs.rayons[fs].parcelles[4].souches
                        for fs in (f0_c, f1_c)
                        if not obs.rayons[fs].est_rase
                    )
                    if coeur_trees >= 1:
                        val = val * 1.35 + 0.12 * float(coeur_trees)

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
        confirm_assignments: dict[int, str | None] | None = None,
        cheffe_etat: int = 0,
    ) -> float:
        if act[0] == "PASSER":
            return -1e9

        hor_f = min(1.0, float(self.horizon) / 5.0)
        has_tent = (
            wave == 2
            and self.partner_reasoning >= 1
            and bool(obs.tentative_wave2)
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

            v3a_bonus, v3a_cancel_overdef = (
                _volet3a_forest_parade_bonus(
                    obs,
                    r_seat,
                    rang,
                    with_duel,
                    ally_def=ally_def,
                    blind_own_draw=self.blind_own_draw,
                    include_hidden=self.horizon >= 1,
                )
                if (
                    obs.config.parade_maintien
                    or obs.config.parade_couche != "aucun"
                    or obs.config.parade_super_recul
                )
                else (0.0, False)
            )
            if sev > 0.0 and rang == t_rang:
                max_team_add = sum(obs.hands) + (1 if obs.duel_en_reserve else 0)
                if eff_gap == 0 and ally_def > 0:
                    pen_ov = 0.0 if v3a_cancel_overdef else 18.0
                    score += (sev * 0.18 if gap > 0 else sev) - pen_ov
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
                    hit_b = 0.0
                    if eff_gap == 1:
                        hit_b = 36.0 if is_crit_hit else 20.0
                    elif eff_gap == 2 and with_duel:
                        hit_b = 42.0 if is_crit_hit else 26.0
                    elif eff_gap == 2:
                        if self.sonde_coeur_atele and rang == 5:
                            hit_b = 16.0
                        else:
                            hit_b = 10.0 if is_crit_hit else 6.0
                    elif eff_gap >= 3:
                        hit_b = 4.0
                    score += hit_b
                    if (
                        self.sonde_coeur_atele
                        and rang == 5
                        and (p.arbres_debout + p.souches) >= 1
                    ):
                        score += 0.35 * (sev + hit_b)
                        auras_c = ray_frontier_auras(obs.config, tile_map, r_seat)
                        if auras_c.coeur_bonus > 0 and len(p.defenseurs) == 0:
                            score += 10.0 * float(auras_c.coeur_bonus)
                    if (
                        self.partner_reasoning >= 2
                        and wave == 2
                        and gap == 0
                        and not v3a_cancel_overdef
                    ):
                        score -= 18.0
            else:
                score += h_sev
                if obs.patron_ray == r_seat:
                    score += 22.0
                if ray.dernier_rempart == rang:
                    score += 12.0
                if rang == 5:
                    score += 16.0
                    if self.sonde_coeur_atele and (p.arbres_debout + p.souches) >= 1:
                        auras_c2 = ray_frontier_auras(obs.config, tile_map, r_seat)
                        if auras_c2.coeur_bonus > 0 and len(p.defenseurs) == 0:
                            score += 8.0 * float(auras_c2.coeur_bonus)
                if ray.abatteuse.pos == rang and not ray.abatteuse.retiree:
                    score += 10.0
                score += p.arbres_debout * 2.5 + p.souches * 0.5
                if p.insectes > 0 and self.jardinier_bonus > 0.0:
                    score += self.jardinier_bonus * 0.5
                if has_tent and ally_def > 0 and not v3a_cancel_overdef:
                    cur_d_tot = effective_parcel_defense(
                        p,
                        ray_frontier_auras(obs.config, tile_map, r_seat),
                        extra_pawns=ally_def,
                    )
                    if cur_d_tot >= p.chiffre_grave + 1:
                        score -= 18.0
            if v3a_bonus != 0.0:
                score += v3a_bonus

            if (
                self.clairiere_bonus > 0.0
                and obs.config.clairiere
                and not obs.config.disable_triomphe
                and not obs.post_triomphe
                and obs.tour <= 6
                and sev > 0.0
                and rang == t_rang
                and eff_gap in (1, 2)
            ):
                veillee_f = lire_la_veillee(obs.config, obs.tiles)
                w1_vf = {
                    occ_s
                    for tv in obs.tiles
                    if tv.status == STATUS_EN_REPOUSSE
                    and not tv.repousse_epuisee
                    and CATALOG_30_TILES[tv.tile_id].famille
                    in (FAMILLE_GARDIEN, FAMILLE_NID)
                    for occ_s in tv.occupants
                }
                if veillee_f.formee_avec(w1_vf):
                    score += 35.0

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
        ally_humains_with_tamb = any(
            obs.config.peuples[a_s] == PEUPLE_HUMAINS and a_wt
            for a_s, a_wt in ally_on_tile
        )

        if self.forbid_build and to.status == STATUS_A_CONSTRUIRE:
            return -50.0

        score = 8.0 + self.tile_build_bonus * 0.4
        coop_tamb_relief = False
        if to.status == STATUS_A_CONSTRUIRE:
            if (
                obs.config.tambour_appel
                and td.famille == FAMILLE_REVE
                and (
                    (len(to.occupants) == 1 and to.tambour)
                    or (len(to.occupants) == 0 and ally_humains_with_tamb)
                )
            ):
                return -30.0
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
                    cheffe_open_ok = (
                        obs.config.cheffe_chantier_entame
                        and cheffe_etat >= 1
                        and len(to.occupants) == 0
                        and not to.tambour
                        and not any(
                            t_c.status == STATUS_A_CONSTRUIRE and len(t_c.occupants) >= 1
                            for t_c in obs.tiles
                        )
                    )
                    if wave == 2 and not has_tent:
                        n_other_w2 = sum(
                            1
                            for s_i, h_i in enumerate(obs.hands)
                            if s_i != obs.observer_seat and h_i >= 1
                        )
                        if (not obs.config.wave2_confirm_pass or n_other_w2 == 0) and not cheffe_open_ok:
                            score -= 25.0
                        elif obs.config.build_wave2_only:
                            score += 4.5
                        if cheffe_open_ok:
                            score += 22.0 if cheffe_etat == 2 else 12.0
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
                if (
                    self.clairiere_bonus > 0.0
                    and obs.config.clairiere
                    and not obs.config.disable_triomphe
                    and not obs.post_triomphe
                    and obs.tour <= 5
                ):
                    gn_enracines = sum(
                        1
                        for tv in obs.tiles
                        if tv.status == STATUS_EN_REPOUSSE
                        and CATALOG_30_TILES[tv.tile_id].famille
                        in (FAMILLE_GARDIEN, FAMILLE_NID)
                    )
                    quorum_cl = lire_la_veillee(obs.config, obs.tiles).joueurs_a_reunir()
                    sanc_cl = sum(
                        1
                        for tv in obs.tiles
                        if tv.status == STATUS_EN_REPOUSSE
                        and not tv.repousse_epuisee
                        and CATALOG_30_TILES[tv.tile_id].famille
                        in (FAMILLE_GARDIEN, FAMILLE_NID)
                    )
                    if td.famille in (FAMILLE_GARDIEN, FAMILLE_NID):
                        if sanc_cl < quorum_cl + 1 and gn_enracines < 5:
                            score += self.clairiere_bonus * (
                                0.55 if sanc_cl < quorum_cl else 0.30
                            )
                        if not to.is_neutralized and gn_enracines < 5:
                            if tile_grants_auto_vigil(obs.config, tid):
                                score += self.clairiere_bonus * 0.70
                            elif tile_auto_roots_clairiere_on_eclosion(obs.config, tid):
                                score += self.clairiere_bonus * 0.65
                    if len(to.occupants) == 0:
                        veillee_b = lire_la_veillee(obs.config, obs.tiles)
                        w1_vb = {
                            occ_s
                            for tv in obs.tiles
                            if tv.status == STATUS_EN_REPOUSSE
                            and not tv.repousse_epuisee
                            and CATALOG_30_TILES[tv.tile_id].famille
                            in (FAMILLE_GARDIEN, FAMILLE_NID)
                            for occ_s in tv.occupants
                        }
                        if veillee_b.formee_avec(w1_vb):
                            score -= 25.0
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
                                obs,
                                pairing_convention=self.pairing_convention,
                                cap_vigil_to_quorum=(
                                    self.clairiere_bonus > 0.0 or self.sonde_clairiere_audace
                                ),
                                clairiere_audace=(
                                    self.clairiere_bonus > 0.0 or self.sonde_clairiere_audace
                                ),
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
            use_auto_vigil_b3 = (
                self.horizon >= 5
                and self.tile_knowledge >= 1.0
                and bool(veillee.d_office)
            )
            if (
                use_auto_vigil_b3
                or self.clairiere_bonus > 0.0
                or self.sonde_clairiere_audace
            ) and veillee.formee_avec(w1_vigil_seats):
                return -65.0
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
                        obs,
                        pairing_convention=self.pairing_convention,
                        cap_vigil_to_quorum=(
                            self.clairiere_bonus > 0.0 or self.sonde_clairiere_audace
                        ),
                        clairiere_audace=(
                            self.clairiere_bonus > 0.0 or self.sonde_clairiere_audace
                        ),
                    )
                )
                my_target = assignments.get(obs.observer_seat, "")
                if my_target == tid:
                    if self.clairiere_bonus > 0.0:
                        score = 78.0
                    elif self.sprint_mode:
                        score = 72.0
                    elif self.sonde_clairiere_audace:
                        score = 74.0
                    else:
                        score = 58.0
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
                if self.clairiere_bonus > 0.0:
                    cur_percees = sum(len(r.jetons_percee) for r in obs.rayons)
                    voix_manq = max(
                        0,
                        quorum - len(veillee.hors_d_office(w1_vigil_seats | {obs.observer_seat})),
                    )
                    surplus_defs = max(0, len(avail_other_seats) - voix_manq)
                    if wave == 1:
                        percees_cl = max(0, uncov_vis - max(1, surplus_defs)) + (
                            1 if n_secret >= 4 else 0
                        )
                    else:
                        percees_cl = max(0, uncov_vis - surplus_defs) + (
                            1 if n_secret >= 4 else 0
                        )
                    own_sv, own_rg, own_gp = ray_threats[obs.observer_seat]
                    own_crit_uncov = (
                        own_sv > 0.0
                        and own_gp > 0
                        and (own_rg == 5 or obs.patron_ray == obs.observer_seat)
                    )
                    margin_cl = veillee.marge(max_veilleurs) - (cur_percees + percees_cl)
                    if margin_cl <= 0:
                        score = -40.0
                    elif wave == 1:
                        if (
                            margin_cl >= 1
                            and not own_crit_uncov
                            and (
                                veillee.marge(max_veilleurs) >= 2
                                or obs.tour >= 4
                                or bool(w1_vigil_seats)
                            )
                        ):
                            score = 56.0 + 7.0 * float(min(4, margin_cl))
                            if obs.observer_peuple == td.gouverneur:
                                score += 3.0
                            elif obs.observer_peuple == td.voisin:
                                score += 1.5
                        else:
                            score = -35.0
                    else:
                        score = (64.0 if w1_vigil_seats else 52.0) + 7.5 * float(
                            min(4, margin_cl)
                        )
                        if obs.observer_peuple == td.gouverneur:
                            score += 3.0
                        elif obs.observer_peuple == td.voisin:
                            score += 1.5
                elif self.sonde_clairiere_audace:
                    cur_percees_aud = sum(len(r.jetons_percee) for r in obs.rayons)
                    percees_aud = (
                        max(0, (cur_percees_aud + uncov_vis) - 1)
                        if (wave == 1 or bool(w1_vigil_seats))
                        else (cur_percees_aud + uncov_vis)
                    )
                    margin_v = veillee.marge(max_veilleurs) - percees_aud
                    own_sv, own_rg, own_gp = ray_threats[obs.observer_seat]
                    own_crit_uncov = (
                        own_sv > 0.0
                        and own_gp > 0
                        and (own_rg == 5 or obs.patron_ray == obs.observer_seat)
                    )
                    if margin_v <= 0 or (wave == 1 and own_crit_uncov):
                        score = -40.0
                    else:
                        base_v = (
                            58.0
                            if wave == 1
                            else (68.0 if w1_vigil_seats else 54.0)
                        ) + 7.5 * float(min(4, margin_v))
                        if obs.observer_peuple == td.gouverneur:
                            base_v += 3.0
                        elif obs.observer_peuple == td.voisin:
                            base_v += 1.5
                        score = base_v
                else:
                    allow_w1_auto_vigil = False
                    if use_auto_vigil_b3 and quorum == 1 and wave == 1:
                        has_crit_urg = any(
                            sv > 0.0 and gp > 0 and (rg == 5 or obs.patron_ray == r_i)
                            for r_i, (sv, rg, gp) in enumerate(ray_threats)
                        )
                        allow_w1_auto_vigil = (
                            not has_crit_urg
                            and veillee.marge(max_veilleurs) > percees_att
                        )
                    if wave == 1 and not self.sprint_mode and not allow_w1_auto_vigil:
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
                        if (
                            use_auto_vigil_b3
                            and wave == 2
                            and veillee.marge(max_veilleurs) > percees_att
                            and quorum >= 2
                        ):
                            base_v += 6.0
                        if obs.observer_peuple == td.gouverneur:
                            base_v += 3.0
                        elif obs.observer_peuple == td.voisin:
                            base_v += 1.5
                        score = base_v
        elif td.famille == FAMILLE_REVE and to.status == STATUS_ACTIF:
            # Mécanique commune de Rêve (veille frontière col..6 + Glissement) même si neutralisé
            f0, f1 = obs.config.tile_frontier_seats(tid)
            if obs.config.oubli_case_entiere or obs.config.tambour_appel:
                zone_max = max_col_oubli_reve(obs.config)
                in_zone = 1 <= to.reve_col <= zone_max
                n_secret = sum(
                    1
                    for sd_s in obs.seat_draws
                    if sd_s.seat != obs.observer_seat
                    and not sd_s.is_public
                    and sd_s.has_secret_draw
                )
                n_vis_on_reve = 0
                exp_hidden_on_reve = 0.0
                if obs.config.oubli_case_entiere:
                    if in_zone:
                        vis_targets: set[tuple[int, str]] = set()
                        for r_obs in obs.rayons:
                            if r_obs.est_rase:
                                continue
                            if (
                                not r_obs.abatteuse.retiree
                                and not r_obs.abatteuse.couchee
                                and r_obs.abatteuse.anneaux == 0
                                and r_obs.abatteuse.track_col == to.reve_col
                            ):
                                vis_targets.add((r_obs.seat, MACHINE_ABATTEUSE))
                            if (
                                not r_obs.bulldozer.retiree
                                and not r_obs.bulldozer.couchee
                                and r_obs.bulldozer.anneaux == 0
                                and r_obs.bulldozer.track_col == to.reve_col
                            ):
                                vis_targets.add((r_obs.seat, "BULLDOZER"))
                        for sd_obs in obs.seat_draws:
                            if (
                                self.blind_own_draw
                                and sd_obs.seat == obs.observer_seat
                                and not sd_obs.is_public
                            ):
                                continue
                            dp_obs = sd_obs.revealed_piece
                            if (
                                dp_obs is None
                                or dp_obs.kind != PIECE_KIND_MACHINE
                                or not sd_obs.dice
                                or sd_obs.dice[0] != to.reve_col
                            ):
                                continue
                            ms_obs = obs.config.seat_of(dp_obs.peuple or "")
                            if ms_obs is None or obs.rayons[ms_obs].est_rase:
                                continue
                            r_chk = obs.rayons[ms_obs]
                            m_chk = (
                                r_chk.abatteuse
                                if dp_obs.subtype == MACHINE_ABATTEUSE
                                else r_chk.bulldozer
                            )
                            if not m_chk.retiree and not m_chk.couchee and m_chk.anneaux == 0:
                                vis_targets.add((ms_obs, dp_obs.subtype or ""))
                        n_vis_on_reve = len(vis_targets)
                        if n_secret > 0:
                            u_sec, _ = deduce_unseen_pieces(obs)
                            n_sec_mach = sum(
                                1
                                for bp in u_sec
                                if bp.kind == PIECE_KIND_MACHINE
                                and not _is_couchee_machine_piece(
                                    obs.config, obs.rayons, bp
                                )
                            )
                            p_mach = (
                                float(n_sec_mach) / float(len(u_sec))
                                if u_sec
                                else 0.0
                            )
                            s_open = (
                                to.occupants[0]
                                if (len(to.occupants) == 1 and not to.tambour)
                                else None
                            )
                            if (
                                s_open is not None
                                and n_sec_mach > 0
                                and s_open != obs.observer_seat
                                and not obs.seat_draws[s_open].is_public
                                and obs.seat_draws[s_open].has_secret_draw
                            ):
                                sig_p = p_mach * (
                                    1.10 if obs.hands[s_open] < 1 else 0.75
                                )
                                exp_hidden_on_reve = (
                                    float(max(0, n_secret - 1)) * (p_mach / 6.0)
                                    + sig_p
                                )
                            else:
                                exp_hidden_on_reve = (
                                    float(n_secret) * p_mach
                                ) / 6.0
                else:
                    frontier_mach = False
                    if to.reve_col > 0:
                        for sd_obs in obs.seat_draws:
                            if (
                                self.blind_own_draw
                                and sd_obs.seat == obs.observer_seat
                                and not sd_obs.is_public
                            ):
                                continue
                            dp_obs = sd_obs.revealed_piece
                            if (
                                dp_obs is None
                                or dp_obs.kind != PIECE_KIND_MACHINE
                                or not sd_obs.dice
                            ):
                                continue
                            ms_obs = obs.config.seat_of(dp_obs.peuple or "")
                            if ms_obs in (f0, f1) and sd_obs.dice[0] >= to.reve_col:
                                r_chk = obs.rayons[ms_obs]
                                m_chk = (
                                    r_chk.abatteuse
                                    if dp_obs.subtype == MACHINE_ABATTEUSE
                                    else r_chk.bulldozer
                                )
                                if (
                                    not r_chk.est_rase
                                    and not m_chk.retiree
                                    and not m_chk.couchee
                                    and m_chk.anneaux == 0
                                ):
                                    frontier_mach = True
                                    break
                        if not frontier_mach:
                            for ms_obs in (f0, f1):
                                r_obs = obs.rayons[ms_obs]
                                if r_obs.est_rase:
                                    continue
                                if (
                                    (
                                        not r_obs.abatteuse.retiree
                                        and not r_obs.abatteuse.couchee
                                        and r_obs.abatteuse.anneaux == 0
                                        and r_obs.abatteuse.track_col >= to.reve_col
                                    )
                                    or (
                                        not r_obs.bulldozer.retiree
                                        and not r_obs.bulldozer.couchee
                                        and r_obs.bulldozer.anneaux == 0
                                        and r_obs.bulldozer.track_col >= to.reve_col
                                    )
                                ):
                                    frontier_mach = True
                                    break
                    n_vis_on_reve = 1 if frontier_mach else 0
                    exp_hidden_on_reve = (
                        (float(n_secret) / 6.0)
                        * float(max(0, 7 - to.reve_col))
                        * (2.0 / float(obs.config.n_players))
                        if n_secret > 0 and to.reve_col > 0
                        else 0.0
                    )
                frontier_threat = ray_threats[f0][0] > 0.0 or ray_threats[f1][0] > 0.0
                has_build_target = any(
                    t_c.status == STATUS_A_CONSTRUIRE
                    and (not obs.config.cheffe_chantier_entame or len(t_c.occupants) >= 1)
                    for t_c in obs.tiles
                )
                probe_v = 0.0 if to.is_neutralized else self._probe_tile_special_value(obs, tid)
                score = _d2ter_active_reve_score(
                    cfg=obs.config,
                    tid=tid,
                    reve_col=to.reve_col,
                    occupants=to.occupants,
                    has_tamb=to.tambour,
                    is_neutralized=to.is_neutralized,
                    with_tamb=with_tamb,
                    ally_humains_with_tamb=ally_humains_with_tamb,
                    observer_peuple=obs.observer_peuple,
                    reserve_anneaux=obs.reserve_anneaux,
                    n_vis_on_reve=n_vis_on_reve,
                    exp_hidden_on_reve=exp_hidden_on_reve,
                    n_secret=n_secret,
                    frontier_threat=frontier_threat,
                    has_build_target=has_build_target,
                    probe_val=probe_v,
                    etouffeur_bonus=self.etouffeur_bonus,
                    tile_knowledge=self.tile_knowledge,
                    sprint_mode=self.sprint_mode,
                    patron_ray_set=obs.patron_ray is not None,
                    col_sombre=obs.col_sombre,
                    wave=wave,
                )
                if (
                    obs.config.tambour_appel
                    and (
                        (len(to.occupants) == 1 and to.tambour)
                        or (len(to.occupants) == 0 and ally_humains_with_tamb)
                    )
                    and score <= -20.0
                ):
                    return score
                coop_tamb_relief = (
                    obs.config.tambour_appel
                    and len(to.occupants) == 0
                    and ally_humains_with_tamb
                    and in_zone
                    and n_vis_on_reve >= 1
                )
            else:
                coop_tamb_relief = False
                occ_n = len(to.occupants) + (1 if to.tambour else 0)
                span_f = float(max(0, 7 - to.reve_col)) / 6.0 if to.reve_col > 0 else 0.0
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
                            frontier_mach_in_range = True
                            break
                    if not frontier_mach_in_range:
                        for ms_obs in (f0, f1):
                            r_obs = obs.rayons[ms_obs]
                            if (
                                r_obs.abatteuse.track_col >= to.reve_col
                                or r_obs.bulldozer.track_col >= to.reve_col
                            ):
                                frontier_mach_in_range = True
                                break
                score = 18.0 + 8.0 * span_f + (18.0 if occ_n == 1 else 10.0)
                if frontier_mach_in_range:
                    if occ_n == 1:
                        score += 18.0
                    elif occ_n == 0 and with_tamb:
                        score += 22.0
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
            coop_tamb_relief = False
            if to.is_neutralized:
                # Support neutre : aucun pouvoir spécial en 4.A.3 -> ne pas y gaspiller de Défenseur
                score = -15.0
            else:
                probe_v = self._probe_tile_special_value(obs, tid)
                score = 14.0 + probe_v * 32.0
                if (
                    self.sonde_gardiens_v1
                    and wave == 1
                    and td.is_voluntary_gardien
                    and probe_v > 0.0
                ):
                    score = score * 1.30 + (6.0 if probe_v >= 0.45 else 2.5)
                if td.bag_piece is not None and self.sabotage_bonus > 0.0:
                    score += self.sabotage_bonus
                if self.control_bonus > 0.0:
                    score += self.control_bonus * 0.6
        else:
            coop_tamb_relief = False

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
                not coop_tamb_relief
                and td.famille == FAMILLE_REVE
                and to.free_places == 2
                and ally_humains_with_tamb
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

    def _oiseaux_die_costs(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> tuple[tuple[float, int], tuple[float, int]] | None:
        target_peuple = piece.peuple
        if target_peuple is None:
            return None
        t_seat = obs.config.seat_of(target_peuple)
        if t_seat is None or obs.rayons[t_seat].est_rase:
            return None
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
        auras_die = ray_frontier_auras(
            obs.config, {t.tile_id: t for t in obs.tiles}, t_seat
        )
        use_d2ter_die = obs.config.oubli_case_entiere or obs.config.tambour_appel
        other_frontier_cols: list[tuple[int, int]] = []
        if use_d2ter_die and not obs.config.oubli_case_entiere:
            for r_o in obs.rayons:
                if r_o.est_rase:
                    continue
                for m_o, mt_o in (
                    (r_o.abatteuse, MACHINE_ABATTEUSE),
                    (r_o.bulldozer, "BULLDOZER"),
                ):
                    if (
                        not m_o.retiree
                        and not m_o.couchee
                        and m_o.track_col > 0
                        and (r_o.seat, mt_o) != (t_seat, piece.subtype)
                    ):
                        other_frontier_cols.append((r_o.seat, m_o.track_col))
            for sd_o in obs.seat_draws:
                dp_o = sd_o.revealed_piece
                if dp_o is None or dp_o.kind != PIECE_KIND_MACHINE or not sd_o.dice:
                    continue
                ms_o = obs.config.seat_of(dp_o.peuple or "")
                if ms_o is not None and (ms_o, dp_o.subtype) != (t_seat, piece.subtype):
                    other_frontier_cols.append((ms_o, sd_o.dice[0]))

        def _die_cost(d: int) -> tuple[float, int]:
            if mach.retiree or mach.couchee or mach.anneaux >= 1:
                return (0.0, -d)
            if use_d2ter_die:
                ov_cost = _d2ter_reve_die_cost(
                    d,
                    cfg=obs.config,
                    t_seat=t_seat,
                    tiles=obs.tiles,
                    reserve_anneaux=obs.reserve_anneaux,
                    tent_subs=obs.tentative_wave2,
                    other_frontier_cols=other_frontier_cols,
                )
                if ov_cost is not None:
                    return (ov_cost, -d)
            tac = obs.tactic_at(d)
            pos = _advance_obs_pos(
                ray,
                mach.pos,
                effective_avance_steps(tac, auras_die),
            )
            p = ray.parcelles[pos - 1]
            if p.piege:
                return (-10.0, -d)
            seuil = effective_combat_seuil(p, tac, auras_die)
            cur_def = effective_parcel_defense(
                p, auras_die, extra_pawns=tent_bonus.get(pos, 0)
            )
            if cur_def >= seuil:
                return (-5.0, -d)
            is_crit = (obs.patron_ray == t_seat) or (pos == 5)
            is_last = ray.total_arbres > 0 and ray.total_arbres == p.arbres_debout
            cost = (
                (100.0 if is_crit else (70.0 if is_last else 20.0))
                + p.arbres_debout * 4.0
                + p.souches
            )
            if pos == 5:
                cost += 20.0
            return (cost, -d)

        return (_die_cost(dice[0]), _die_cost(dice[1]))

    def _defense_candidat(
        self, obs: PlayerObservation, rs: int, rang: int, *, extra_pawns: int = 0, with_duel: bool = False
    ) -> int:
        p = obs.rayons[rs].parcelles[rang - 1]
        bonus_map = dict(obs.candidat_parcel_bonus) if obs.candidat_parcel_bonus else {}
        bonus = bonus_map.get((rs, rang), 0) + (1 if obs.caiman_pos == (rs, rang) else 0)
        if obs.proteges_foret:
            bonus += min(dict(obs.proteges_foret).get((rs, rang), 0), len(p.defenseurs))
        if obs.fins is not None:
            nb_j = obs.fins.nb_jetons(rs, rang)
            bonus += nb_j * valeur_jeton(obs.config, obs.fins, p) if nb_j else 0  # un jeton déjà posé vaut 2
        nb = len(p.defenseurs) + extra_pawns
        if obs.fins is not None and obs.fins.essai is not None and defenseur_de_la_carapace(
            obs.config, obs.protection, obs.candidat_matamata_pos, rs, rang
        ) is not None:
            nb += 1
        return compute_combat_values(
            p.chiffre_grave,
            rang,
            obs.tactic_at(1),
            nb,
            p.insectes,
            bool((p.duel or with_duel) and nb >= 1),
            bonus_guerriere=bonus,
        ).defense_totale

    def _visible_threat_candidat(self, obs: PlayerObservation, rs: int) -> dict[int, tuple[int, int, str]]:
        """Menace visible connue (propre tirage ou tirages publics Tisseur) sur le secteur `rs`."""
        out: dict[int, tuple[int, int, str]] = {}
        ray = obs.rayons[rs]
        if ray.est_rase:
            return out
        flags_map = dict(obs.candidat_machine_flags) if obs.candidat_machine_flags else {}
        for s_d, sd in enumerate(obs.seat_draws):
            if s_d == obs.observer_seat and self.blind_own_draw:
                continue
            piece = obs.own_drawn_piece if s_d == obs.observer_seat else sd.revealed_piece
            dice = obs.own_dice if s_d == obs.observer_seat else sd.dice
            if piece is None or piece.kind != PIECE_KIND_MACHINE or not dice:
                continue
            if obs.config.seat_of(piece.peuple or "") != rs:
                continue
            mt = piece.subtype or ""
            mach = ray.abatteuse if mt == MACHINE_ABATTEUSE else ray.bulldozer
            if mach.retiree or mach.anneaux >= 1:
                continue
            col = dice[0]
            if len(dice) == 2 and not obs.paravents_ouverts:
                costs = self._oiseaux_die_costs_candidat(obs, piece, (dice[0], dice[1]))
                if costs is not None:
                    col = dice[0] if costs[0] <= costs[1] else dice[1]
            tac = obs.tactic_at(col)
            flags = set(flags_map.get((rs, mt), ()))
            dest = mach.pos
            if "PAS_INVERSES" in flags:
                for _ in range(max(0, tac.avance)):
                    dest = max(1, dest - 1)
            elif "SUB_RECUL" in flags:
                dest = max(1, dest - 1)
            elif "NO_AVANCE" not in flags:
                for _ in range(max(0, tac.avance)):
                    nxt = _advance_obs_pos(ray, dest, 1)
                    if nxt == dest:
                        break
                    dest = nxt
            p = ray.parcelles[dest - 1]
            if p.piege or not p.est_boisee:
                continue
            force = compute_combat_values(p.chiffre_grave, dest, tac, 0, p.insectes, False).force
            if dest == 5 or obs.patron_ray == rs:
                dmg = 2 * p.arbres_debout + p.souches
            elif mt == MACHINE_ABATTEUSE:
                dmg = p.arbres_debout if p.arbres_debout else 1
            else:
                dmg = p.souches if p.souches else 2
            prev = out.get(dest)
            if prev is None or force > prev[0] or (force == prev[0] and dmg > prev[1]):
                out[dest] = (force, dmg, mt)
        return out

    def _oiseaux_die_costs_candidat(
        self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]
    ) -> tuple[float, float] | None:
        t_seat = obs.config.seat_of(piece.peuple or "")
        if t_seat is None:
            return None
        ray = obs.rayons[t_seat]
        if ray.est_rase:
            return (0.0, 0.0)
        mt = piece.subtype or ""
        mach = ray.abatteuse if mt == MACHINE_ABATTEUSE else ray.bulldozer
        if mach.retiree or mach.anneaux >= 1:
            return (0.0, 0.0)
        armed_cols = {
            t.reve_col
            for t in obs.tiles
            if t.status == STATUS_ACTIF
            and CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE
            and 1 <= t.reve_col <= 5
            and len(t.occupants) >= 2
            and not (obs.config.oubli_deux_peuples and t.occupants[0] == t.occupants[1])
        }

        def _cost(d: int) -> float:
            if d in armed_cols:
                return -20.0
            tac = obs.tactic_at(d)
            dest = _advance_obs_pos(ray, mach.pos, max(0, tac.avance))
            p = ray.parcelles[dest - 1]
            if p.piege or not p.est_boisee:
                return 0.0
            force = compute_combat_values(p.chiffre_grave, dest, tac, 0, p.insectes, False).force
            cur_def = self._defense_candidat(obs, t_seat, dest)
            if cur_def >= force:
                return 0.0
            if dest == 5 or obs.patron_ray == t_seat:
                dmg = 2.0 * float(p.arbres_debout) + float(p.souches) + 4.0
            elif mt == MACHINE_ABATTEUSE:
                dmg = float(max(1, p.arbres_debout))
            else:
                dmg = float(max(1, p.souches))
            return dmg + 0.25 * float(dest)

        return (_cost(dice[0]), _cost(dice[1]))

    def _presage_proche(self, obs: PlayerObservation, famille: str, reste_max: int) -> bool:
        """Un Présage de cette famille est-il à `reste_max` crans ou moins de son Seuil ?

        Tant que le remaniement est éteint (un seul Présage, pas de compteur de palets), la lecture d'origine est
        conservée telle quelle : le Présage en jeu, quelle que soit sa famille.
        """
        cfg = obs.config
        if not cfg.deux_presages and cfg.eveil_seuil_palets is None:
            return obs.central_card_id is not None and (obs.central_remaining or 0) <= reste_max
        for cid, rem in (
            (obs.central_card_id, obs.central_remaining),
            (obs.central_bis_card_id, obs.central_bis_remaining),
        ):
            if cid is None or FIN_ALTERNATIVE_CARDS[cid].famille != famille or (rem or 0) > reste_max:
                continue
            # Second compteur : sans assez de palets retirés, la Parade de plus n'arrête rien
            if (
                famille == FAMILLE_EVEIL
                and cfg.eveil_seuil_palets is not None
                and obs.palets_retires < cfg.eveil_seuil_palets[cfg.n_players - 3] - cfg.n_players
            ):
                continue
            return True
        return False

    def _eveil_par_proteges(self, obs: PlayerObservation) -> bool:
        """Option `eveil_compte='PROTEGES'` : un Présage d'Éveil compte-t-il les protégés dans cette partie ?"""
        cfg = obs.config
        if cfg.mini_plateau:
            # Mini-plateau : un jeton qui pare remplit la zone Éveil, tant qu'elle est ouverte et pas pleine
            return bool(
                cfg.jeton_special
                and not cfg.sans_arret_presage
                and obs.fins is not None
                and fin_eveil_ouverte(cfg, obs.fins)
                and obs.fins.zone_eveil < taille_zone(cfg, "zone_eveil")
            )
        if cfg.eveil_compte != "PROTEGES" or cfg.sans_arret_presage:
            return False
        return any(
            cid is not None and FIN_ALTERNATIVE_CARDS[cid].famille == FAMILLE_EVEIL
            for cid in (obs.central_card_id, obs.central_bis_card_id)
        )

    def _score_proteger_candidat(
        self,
        obs: PlayerObservation,
        tid: str,
        *,
        wave: int,
        is_last_turn: bool,
        rem_f: float,
        rivaux: dict[str, list[int]] | None,
    ) -> float:
        """Option `protection_gardien` : mettre un Défenseur sous la protection d'un Gardien bâti.

        Le pion ne vaut rien ce tour-ci et comptera double au suivant : c'est la pose d'un pion qui n'a ni Parade
        à compléter ni menace proche à contenir. En 1re vague, posée à l'aveugle, seul le gouverneur du Gardien se
        présente (convention muette contre les doublons) ; en 2e vague, le Peuple le mieux placé dans l'ordre
        universel garde l'emplacement.
        """
        cfg = obs.config
        me = obs.observer_seat
        if is_last_turn:
            return -25.0
        if wave == 1 and cfg.tile_frontier_seats(tid)[0] != me:
            return -8.0
        if rivaux:
            mon_rang = UNIVERSAL_RANK[cfg.peuples[me]]
            if any(UNIVERSAL_RANK[cfg.peuples[s]] < mon_rang for s in rivaux.get(tid, ())):
                return -25.0
        deja = sum(1 for _t, s, _m in obs.protection if s == me) + (obs.marqueurs[me] if obs.marqueurs else 0)
        if deja >= 2:
            return -25.0  # deux marqueurs au plus par joueur
        sc = PRIME_PROTEGER + 2.2 * rem_f - 1.5 * float(deja)
        if self._eveil_par_proteges(obs):
            sc += 0.4 * PRIME_CRAN_EVEIL + (1.0 if self._presage_proche(obs, FAMILLE_EVEIL, 3) else 0.0)
        return sc

    def _geste_presage(
        self, obs: PlayerObservation, wave: int, threats_by_ray: Sequence[dict[int, tuple[int, int, str]]]
    ) -> Action | None:
        """Présages à l'essai : la pose nouvelle qui rapporte à coup sûr avec ma machine secrète (`bots/presages.py`)."""
        piece = obs.own_drawn_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE or not obs.own_dice or self.blind_own_draw:
            return None
        ms = obs.config.seat_of(piece.peuple or "")
        if ms is None or obs.rayons[ms].est_rase or len(obs.own_dice) != 1:
            return None
        me = obs.observer_seat
        col = obs.own_dice[0]
        mt = piece.subtype or ""
        jetons = [t for t, s, m in obs.protection if s == me and m and t not in (obs.fins.jetons_poses() if obs.fins else ())]
        mach = obs.rayons[ms].abatteuse if mt == MACHINE_ABATTEUSE else obs.rayons[ms].bulldozer
        possibles: list[Action] = [("PERCHER", col, t) for t in jetons]
        if obs.observer_peuple == PEUPLE_HUMAINS and obs.hands[me] >= 1 and obs.tambour_en_reserve and (wave == 2 or ms == me):
            possibles.append(("BERCER", ms, mach.pos))

        def combat(r: int, m: str, _c: int) -> tuple[int, int] | None:
            return next(((rg, f) for rg, (f, _d, m2) in threats_by_ray[r].items() if m2 == m), None)

        return geste_presage(
            obs,
            me,
            (ms, mt, col),
            tuple(possibles),
            vague=wave,
            combat=combat,
            defense=lambda r, rg: self._defense_candidat(obs, r, rg),
        )

    def _prime_appel_piege(self, obs: PlayerObservation, rs: int, rg: int) -> float:
        """Option `piege_sur_demande` : un pion posé chez soi, devant une machine, appelle le Piège des Reptiles."""
        cfg = obs.config
        if rs != obs.observer_seat or obs.tour >= 7 or cfg.seat_of(PEUPLE_REPTILES) is None:
            return 0.0
        ray = obs.rayons[rs]
        p = ray.parcelles[rg - 1]
        if p.piege or not p.est_boisee or rs in p.defenseurs:
            return 0.0
        if obs.reserve_pieges <= 0 and not any(q.piege for r in obs.rayons for q in r.parcelles):
            return 0.0
        prime = 0.0
        for mach in (ray.abatteuse, ray.bulldozer):
            if mach.retiree:
                continue
            if rg in {_advance_obs_pos(ray, mach.pos, k) for k in (0, 1, 2)}:
                prime = max(prime, 1.5 + 0.5 * float(p.arbres_debout) + (2.0 if rg == 5 else 0.0))
        return prime

    def _score_wave_action_candidat(
        self,
        obs: PlayerObservation,
        act: Action,
        *,
        wave: int,
        threats_by_ray: Sequence[dict[int, tuple[int, int, str]]],
        ally_tent_forest: dict[tuple[int, int], int] | None,
        ally_tent_tiles: dict[str, list[tuple[int, bool]]] | None,
        tile_map: dict[str, TileObs],
        pose_bonus: float,
        confirm_assignments: dict[int, str | None] | None = None,
        ally_tent_prot: dict[str, list[int]] | None = None,
    ) -> float:
        cfg = obs.config
        is_last_turn = obs.tour >= 7 or all(obs.col_sombre)
        if act[0] == "PASSER":
            if cfg.protection_gardien and any(s == obs.observer_seat and m for _t, s, m in obs.protection):
                # Mon Défenseur protégé reste sous protection : il garde son marqueur pour un meilleur tour
                return -6.0 if is_last_turn else (0.2 if wave == 1 else 1.0)
            return -50.0
        is_confirm = wave == 2 and bool(obs.tentative_wave2)
        rem_f = 0.0 if is_last_turn else max(0.0, (7.0 - float(obs.tour)) / 6.0)
        if act[0] == "PROTEGER":
            return self._score_proteger_candidat(
                obs, str(act[1]), wave=wave, is_last_turn=is_last_turn, rem_f=rem_f, rivaux=ally_tent_prot
            )
        if est_sortie_protege(act) and cfg.marqueur_jusqu_a_parade:
            # Variante : la même pose, jouée avec un marqueur détenu. Le marqueur revient s'il n'y a pas de Parade :
            # on le joue quand il fait la Parade, ou quand une Parade déjà tenue lui vaut un cran d'Éveil.
            sans = self._score_wave_action_candidat(
                obs,
                act[:4],
                wave=wave,
                threats_by_ray=threats_by_ray,
                ally_tent_forest=ally_tent_forest,
                ally_tent_tiles=ally_tent_tiles,
                tile_map=tile_map,
                pose_bonus=pose_bonus,
                confirm_assignments=confirm_assignments,
                ally_tent_prot=ally_tent_prot,
            )
            rs_m = int(act[1])
            rg_m = int(act[2])
            cran_m = PRIME_CRAN_EVEIL if self._eveil_par_proteges(obs) else 0.0
            t_info_m = threats_by_ray[rs_m].get(rg_m)
            if t_info_m is None:
                return sans + (0.1 if cran_m > 0.0 else -0.5)
            force_m, dmg_m, _mt_m = t_info_m
            ally_m = ally_tent_forest.get((rs_m, rg_m), 0) if ally_tent_forest else 0
            avec_pion = self._defense_candidat(obs, rs_m, rg_m, extra_pawns=ally_m + 1)
            if avec_pion >= force_m:
                return sans + (cran_m if cran_m > 0.0 else -0.5)
            if avec_pion + 1 >= force_m:
                sc_m = 10.5 + 1.8 * float(dmg_m) + (4.5 if rg_m == 5 else 0.0) + (3.0 if obs.patron_ray == rs_m else 0.0)
                return sc_m + cran_m + (0.35 if rs_m == obs.observer_seat else 0.0)
            return sans + 0.05
        if est_sortie_protege(act):
            # Sortie d'un Défenseur protégé : il compte double. Il ne sort que pour une Parade qu'il sait gagnée.
            rs = int(act[1])
            rg = int(act[2])
            t_info_p = threats_by_ray[rs].get(rg)
            if t_info_p is None:
                return -1.0 if not is_last_turn else 0.3 + 0.1 * float(rg)
            force_p, dmg_p, _mt_p = t_info_p
            ally_def_p = ally_tent_forest.get((rs, rg), 0) if ally_tent_forest else 0
            cur_p = self._defense_candidat(obs, rs, rg, extra_pawns=ally_def_p)
            new_p = self._defense_candidat(obs, rs, rg, extra_pawns=ally_def_p + 1) + 1
            if obs.fins is not None and obs.fins.essai is not None:
                new_p = cur_p + valeur_jeton(cfg, obs.fins, obs.rayons[rs].parcelles[rg - 1])
            cran = PRIME_CRAN_EVEIL if self._eveil_par_proteges(obs) else 0.0
            if cur_p < force_p <= new_p:
                sc_p = 10.5 + 1.8 * float(dmg_p) + (4.5 if rg == 5 else 0.0) + (3.0 if obs.patron_ray == rs else 0.0)
                return sc_p + cran + (0.35 if rs == obs.observer_seat else 0.0)
            if cur_p >= force_p:
                return (0.3 + cran) if cran > 0.0 else (-1.0 if not is_last_turn else 0.3)
            if is_last_turn:
                return 2.0 + 0.5 * float(dmg_p)
            return -1.0
        if act[0] in ("PERCHER", "BERCER"):
            return 12.0 if act == self._geste_presage(obs, wave, threats_by_ray) else -12.0
        if act[0] == "FORET":
            rs = int(act[1])
            rg = int(act[2])
            with_duel = bool(act[3])
            ray = obs.rayons[rs]
            p = ray.parcelles[rg - 1]
            if self.egoiste_only_local and rs != obs.observer_seat:
                return -20.0
            if self.sacrifice_weakest_ray and rs == self._weakest_ray_seat(obs):
                return -15.0
            ally_def = ally_tent_forest.get((rs, rg), 0) if ally_tent_forest else 0
            sc = self.forest_bonus
            if cfg.piege_sur_demande:
                sc += self._prime_appel_piege(obs, rs, rg)
            t_info = threats_by_ray[rs].get(rg)
            if t_info is not None:
                force, dmg, _mt = t_info
                cur_d = self._defense_candidat(obs, rs, rg, extra_pawns=ally_def)
                new_d = self._defense_candidat(obs, rs, rg, extra_pawns=ally_def + 1, with_duel=with_duel)
                if cur_d < force <= new_d:
                    sc += 10.0 + 1.8 * float(dmg) + (4.5 if rg == 5 else 0.0) + (3.0 if obs.patron_ray == rs else 0.0)
                    if cfg.eveil_compte == "PARADES" and self._presage_proche(obs, FAMILLE_EVEIL, 3):
                        sc += 2.0
                elif cur_d == force - 1 and new_d == force:
                    sc += 9.0 + 1.5 * float(dmg)
                elif new_d < force:
                    gap = force - new_d
                    if gap == 1 and rs == obs.observer_seat:
                        sc += 4.5 + 1.2 * float(dmg) + (3.0 if rg == 5 else 0.0)
                    else:
                        sc += 2.0 + 0.5 * float(dmg)
                else:
                    sc += 0.3
            else:
                has_mach_here = any(
                    not m.retiree and (m.pos == rg or m.pos == rg - 1)
                    for m in (ray.abatteuse, ray.bulldozer)
                )
                if has_mach_here and p.est_boisee:
                    sc += 3.2 + 0.4 * float(p.arbres_debout) + (2.0 if rg == 5 else 0.0)
                elif rg == 5 and p.est_boisee:
                    sc += 1.6 + 0.3 * float(p.arbres_debout)
                else:
                    sc += 0.4 + 0.25 * float(p.arbres_debout) + 0.1 * float(rg)
            if with_duel and t_info is None:
                sc -= 1.2
            if rs == obs.observer_seat:
                sc += 0.35
            return sc + 0.001 * float(p.arbres_debout)

        if act[0] == "TUILE":
            tid = str(act[1])
            with_tamb = bool(act[2])
            to = tile_map[tid]
            td = CATALOG_30_TILES[tid]
            is_neut = to.is_neutralized
            if self.forbid_build and to.status == STATUS_A_CONSTRUIRE:
                return -30.0
            if to.status == STATUS_A_CONSTRUIRE:
                if is_last_turn:
                    return -25.0
                if self.tile_knowledge <= 0.0:
                    return -5.0
                visible_before = len(to.occupants) + (1 if to.tambour else 0)
                ally_subs = ally_tent_tiles.get(tid, []) if ally_tent_tiles else []
                ally_places = sum(2 if wt else 1 for _s, wt in ally_subs)
                occ = visible_before + (ally_places if self.pairing_convention else 0)
                if visible_before >= 2 or occ >= 2:
                    return -25.0
                if (visible_before >= 1 or ally_places >= 1) and with_tamb:
                    return -25.0
                base_v = 2.0 + 2.5 * rem_f
                if td.famille == FAMILLE_NID:
                    base_v += 2.6 * rem_f if not is_neut else (1.1 * rem_f if not cfg.neutralize_nid_ponte else 0.0)
                elif td.famille == FAMILLE_GARDIEN:
                    base_v += 2.2 * rem_f if not is_neut else 0.4
                    if cfg.protection_gardien:
                        # Un Gardien bâti ouvre un emplacement de protection, même si son pouvoir est neutralisé
                        base_v += (PRIME_BATIR_POUR_PROTEGER + (PRIME_BATIR_POUR_EVEIL if self._eveil_par_proteges(obs) else 0.0)) * rem_f
                else:
                    base_v += 1.6 * rem_f if not is_neut else 0.4
                if tid in (obs.central_card_id, obs.central_bis_card_id):
                    base_v += 1.5
                if is_confirm and not with_tamb:
                    c_target = (
                        confirm_assignments.get(obs.observer_seat)
                        if confirm_assignments is not None
                        else None
                    )
                    if c_target == tid:
                        return base_v + 8.0 + self.tile_build_bonus + pose_bonus
                    if occ == 0:
                        return -12.0
                if occ == 1 and self.pairing_convention:
                    base_v += 4.5 + self.tile_build_bonus
                elif occ == 1:
                    base_v += 1.0 + self.tile_build_bonus
                elif occ == 0 and with_tamb:
                    base_v += 3.0 + self.tile_build_bonus
                else:
                    base_v += self.tile_build_bonus
                return base_v + pose_bonus
            if to.status == STATUS_ACTIF:
                ally_act = (
                    len(ally_tent_tiles.get(tid, []))
                    if (ally_tent_tiles and self.pairing_convention)
                    else 0
                )
                vis_act = len(to.occupants) + (1 if to.tambour else 0) + ally_act
                if not candidat_ralliement_sans_plafond(tid) and (
                    len(to.occupants) >= 2
                    or vis_act >= 2
                    or (len(to.occupants) >= 1 and with_tamb)
                ):
                    return -20.0
                if td.famille == FAMILLE_REVE:
                    rc = to.reve_col
                    sc_r = 2.2 + 0.6 * float(max(0, 7 - rc))
                    occ_r = len(to.occupants)
                    if 1 <= rc <= 5:
                        sc_r += 2.5 if occ_r == 1 else 1.0
                    if with_tamb:
                        sc_r += 1.2 if occ_r == 0 else -1.5
                    if self._presage_proche(obs, FAMILLE_SOMMEIL, 4):
                        sc_r += 1.2
                    return sc_r + pose_bonus
                if td.famille == FAMILLE_GARDIEN and not is_neut and not to.in_bag and candidat_places_en_jeu(tid, cfg) == 2:
                    return (2.8 + 1.8 * rem_f) * self.tile_knowledge + pose_bonus
            return -20.0
        return -10.0

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        """Choix définitif (True) vs En réflexion (False) lors de la pose initiale de Vague 2."""
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            if not self.pairing_convention or self.partner_reasoning == 0 or len(legal_actions) <= 1:
                return True
            if not any(s != obs.observer_seat and h >= 1 for s, h in enumerate(obs.hands)):
                return True
            if chosen_action[0] in ("PASSER", "PERCHER", "BERCER"):
                return True
            if chosen_action[0] == "PROTEGER":
                return False  # En réflexion : la passe de confirmation départage deux Peuples sur un emplacement
            if chosen_action[0] == "TUILE":
                to_c = obs.tile(str(chosen_action[1]))
                if to_c.status == STATUS_A_CONSTRUIRE:
                    if bool(chosen_action[2]):
                        return True
                    return (len(to_c.occupants) + (1 if to_c.tambour else 0)) >= 1
                return True
            # Pose en forêt sur le candidat : définitive seulement si elle pare une menace critique connue
            r_c = int(chosen_action[1])
            rg_c = int(chosen_action[2])
            if self.blind_own_draw:
                return False
            t_map = self._visible_threat_candidat(obs, r_c)
            t_info = t_map.get(rg_c)
            if t_info is None:
                return False
            force, _dmg, _mt = t_info
            ray_c = obs.rayons[r_c]
            is_crit_c = (
                obs.patron_ray == r_c
                or rg_c == 5
                or (
                    ray_c.total_arbres > 0
                    and ray_c.total_arbres == ray_c.parcelles[rg_c - 1].arbres_debout
                )
            )
            new_d = self._defense_candidat(
                obs, r_c, rg_c, extra_pawns=1, with_duel=bool(chosen_action[3])
            ) + (1 if est_sortie_protege(chosen_action) else 0)
            return bool(is_crit_c and new_d >= force)
        if self.partner_reasoning == 0 or len(legal_actions) <= 1:
            return True
        if not any(
            s != obs.observer_seat and h >= 1 for s, h in enumerate(obs.hands)
        ):
            return True
        if chosen_action[0] == "PASSER":
            return True
        if (
            obs.config.oiseaux_prechoix_vague2
            and obs.observer_peuple == PEUPLE_OISEAUX
            and not self.blind_own_draw
        ):
            dp = obs.own_drawn_piece
            if (
                dp is not None
                and dp.kind == PIECE_KIND_MACHINE
                and len(obs.own_dice) == 2
                and obs.own_dice[0] != obs.own_dice[1]
            ):
                d1, d2 = obs.own_dice[0], obs.own_dice[1]
                if any(
                    t_r.status == STATUS_ACTIF
                    and CATALOG_30_TILES[t_r.tile_id].famille == FAMILLE_REVE
                    and t_r.reve_col in (d1, d2)
                    for t_r in obs.tiles
                ):
                    return False
                costs = self._oiseaux_die_costs(obs, dp, (d1, d2))
                if costs is not None:
                    c0_val, c1_val = costs[0][0], costs[1][0]
                    if max(c0_val, c1_val) > 0.0 and abs(c0_val - c1_val) <= 25.0:
                        return False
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
        if (
            (obs.config.parade_couche == "super" or obs.config.parade_super_recul)
            and obs.tour < 7
            and is_crit
            and _volet3a_forest_parade_bonus(
                obs,
                r_seat,
                rang,
                with_duel,
                blind_own_draw=self.blind_own_draw,
                include_hidden=False,
            )[1]
        ):
            return True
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
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            tile_map = {t.tile_id: t for t in obs.tiles}
            threats_by_ray = tuple(
                self._visible_threat_candidat(obs, r.seat) for r in obs.rayons
            )
            ally_tent_forest_c: dict[tuple[int, int], int] | None = None
            ally_tent_tiles_c: dict[str, list[tuple[int, bool]]] | None = None
            ally_tent_prot_c: dict[str, list[int]] | None = None
            confirm_assign_c: dict[int, str | None] | None = None
            if wave == 2 and self.partner_reasoning >= 1 and obs.tentative_wave2:
                confirm_assign_c = _candidat_confirm_assignments(
                    obs,
                    bot_seed=self.bot_seed,
                    pairing_convention=self.pairing_convention,
                )
                ally_tent_forest_c = {}
                ally_tent_tiles_c = {}
                ally_tent_prot_c = {}
                for s_t, t_act in obs.tentative_wave2:
                    if s_t == obs.observer_seat or not t_act:
                        continue
                    if t_act[0] == "FORET":
                        key_f = (int(t_act[1]), int(t_act[2]))
                        ally_tent_forest_c[key_f] = ally_tent_forest_c.get(key_f, 0) + (
                            2 if bool(t_act[3]) else 1
                        ) + (1 if est_sortie_protege(t_act) else 0)
                    elif t_act[0] == "PROTEGER":
                        ally_tent_prot_c.setdefault(str(t_act[1]), []).append(int(s_t))
                    elif t_act[0] == "TUILE":
                        ally_tent_tiles_c.setdefault(str(t_act[1]), []).append(
                            (s_t, bool(t_act[2]))
                        )
            pose_bonus = 0.0 if self.tile_pose_bonus is None else self.tile_pose_bonus
            scored_c = [
                (
                    act,
                    self._score_wave_action_candidat(
                        obs,
                        act,
                        wave=wave,
                        threats_by_ray=threats_by_ray,
                        ally_tent_forest=ally_tent_forest_c,
                        ally_tent_tiles=ally_tent_tiles_c,
                        tile_map=tile_map,
                        pose_bonus=pose_bonus,
                        confirm_assignments=confirm_assign_c,
                        ally_tent_prot=ally_tent_prot_c,
                    ),
                )
                for act in legal_actions
            ]
            return self._select_scored(obs, scored_c)
        ray_threats = tuple(
            _visible_threat_for_ray(obs, r, blind_own_draw=self.blind_own_draw)
            for r in obs.rayons
        )
        hidden_threats = (
            _expected_hidden_threat_map(
                obs,
                partner_reasoning=self.partner_reasoning,
                wave=wave,
                sonde_coeur_atele=self.sonde_coeur_atele,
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
        confirm_assignments: dict[int, str | None] | None = None
        cheffe_etat = 0
        if obs.config.cheffe_chantier_entame and wave == 2:
            cheffe_etat, _ = _humains_engagement_reve_ready_2places(
                obs.config,
                obs.tiles,
                obs.tentative_wave2,
                obs.hands,
                obs.tambour_en_reserve,
            )
        if wave == 2 and self.partner_reasoning >= 1 and obs.tentative_wave2:
            confirm_assignments = compute_wave2_confirm_assignments(
                obs,
                pairing_convention=self.pairing_convention,
                cap_vigil_to_quorum=(
                    self.clairiere_bonus > 0.0 or self.sonde_clairiere_audace
                ),
                clairiere_audace=(
                    self.clairiere_bonus > 0.0 or self.sonde_clairiere_audace
                ),
            )
            ally_tent_forest = {}
            ally_tent_tiles = {}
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
                    confirm_assignments=confirm_assignments,
                    cheffe_etat=cheffe_etat,
                ),
            )
            for act in legal_actions
        ]
        if self.tile_calibration != 0.0:
            # Recalage des poses sur tuile que le barème juge déjà bonnes (note > 0) face aux
            # poses en forêt ; les poses déconseillées (note <= 0) restent sous la forêt.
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
        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            costs_c = self._oiseaux_die_costs_candidat(obs, piece, dice)
            if costs_c is not None:
                return 0 if costs_c[0] <= costs_c[1] else 1
        # Évaluation analytique directe de la dangerosité de chaque dé
        costs = self._oiseaux_die_costs(obs, piece, dice)
        if costs is not None:
            return 0 if costs[0] <= costs[1] else 1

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
            if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
                orders_c = (tuple(items), tuple(reversed(items)))
                scored_c = evaluate_candidat_open_options(
                    obs,
                    orders_c,
                    objective=self.objective,
                    weights=self.weights,
                    target_ratio=self.target_ratio,
                )
                if scored_c is not None:
                    best = max(scored_c, key=lambda it: (it[1], it[0]))[0]
                    return tuple(str(x) for x in best)
                return tuple(sorted(items))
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
        if (
            obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT
            and obs.paravents_ouverts
            and self.horizon >= 1
        ):
            scored_c = evaluate_candidat_open_options(
                obs,
                options,
                objective=self.objective,
                weights=self.weights,
                target_ratio=self.target_ratio,
            )
            if scored_c is not None:
                return self._select_scored(obs, scored_c)
        k_glide_opt = tile_glides_per_defender(obs.config, tile_id)
        if (
            obs.paravents_ouverts
            and obs.config.ruleset_profile != RULESET_PROFILE_CANDIDAT
            and self.horizon >= 1
            and len(options) <= 24
            and context
            not in (
                "STEP3_NID_PARCEL",
                "CAND_PLACEMENT_NID",
                "STEP3_SIFFLEUR_COL",
                "STEP4A3_INSECTE_1",
                "STEP4A3_INSECTE_2",
            )
        ):
            t_map_opt = {t.tile_id: t for t in obs.tiles} if k_glide_opt >= 1 else {}
            v_cols_opt = _visible_machine_col_counts(obs) if k_glide_opt >= 1 else None
            scored: list[tuple[Action, float]] = []
            for opt in options:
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
                        ch_next = non_p[0] if non_p else nxt.choices[0]
                        if non_p and non_p[0][0] == "GLISSER" and nxt.tile_id:
                            k_sub = tile_glides_per_defender(sim.config, nxt.tile_id)
                            if k_sub >= 1:
                                ch_next = max(
                                    non_p,
                                    key=lambda c: (
                                        score_reve_glide_target(
                                            sim.config,
                                            sim.tour,
                                            sim.col_sombre,
                                            sim.patron_ray is not None,
                                            sim.rayons,
                                            sim.tiles,
                                            str(c[1]),
                                            k_sub,
                                        ),
                                        -CATALOG_30_TILES[str(c[1])].num,
                                    ),
                                )
                        nxt = apply_concertation_choice(sim, ch_next)
                v = evaluate_state(sim, self.objective, self.weights, self.target_ratio)
                if k_glide_opt >= 1 and opt[0] == "GLISSER":
                    v += 0.06 * score_reve_glide_target(
                        obs.config,
                        obs.tour,
                        obs.col_sombre,
                        obs.patron_ray is not None,
                        obs.rayons,
                        t_map_opt,
                        str(opt[1]),
                        k_glide_opt,
                        visible_machine_cols=v_cols_opt,
                    )
                scored.append((opt, v))
            return self._select_scored(obs, scored)

        if not options:
            raise ValueError(f"Aucune option légale pour {context}")
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        pool = non_pass if non_pass else list(options)
        if context in ("STEP3_NID_PARCEL", "CAND_PLACEMENT_NID"):
            return max(
                pool,
                key=lambda o: (
                    score_nid_parcel_choice(
                        obs.config,
                        tile_id,
                        obs.rayons,
                        obs.reserve_insectes,
                        int(o[1]),
                        int(o[2]),
                        obs.tour,
                    ),
                    int(o[2]),
                    -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                ),
            )
        if k_glide_opt >= 1 and pool and pool[0][0] == "GLISSER":
            t_map_g = {t.tile_id: t for t in obs.tiles}
            v_cols_g = _visible_machine_col_counts(obs, blind_own_draw=self.blind_own_draw)
            return max(
                pool,
                key=lambda o: (
                    score_reve_glide_target(
                        obs.config,
                        obs.tour,
                        obs.col_sombre,
                        obs.patron_ray is not None,
                        obs.rayons,
                        t_map_g,
                        str(o[1]),
                        k_glide_opt,
                        visible_machine_cols=v_cols_g,
                    ),
                    -CATALOG_30_TILES[str(o[1])].num,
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

    def score_accalmie_actions(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> list[tuple[Action, float]]:
        """Score les actions d'Accalmie dédupliquées de façon canonique."""
        if not obs.paravents_ouverts:
            return [(("PASSER",), 0.0)]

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
                    elif obs.config.parade_couche != "aucun":
                        st_ratio = facteur_infiltration_machines_debout(
                            obs.config, obs.rayons
                        )
                        if st_ratio < 1.0:
                            v = (
                                (
                                    self.weights.infiltre_in_bag * st_ratio
                                    - 0.30 * (1.0 - st_ratio)
                                )
                                * rem_f
                                * hor_f
                                - 0.35
                                + self.sabotage_bonus * 0.4
                            )
                        else:
                            v = (
                                self.weights.infiltre_in_bag * rem_f * hor_f
                                - 0.35
                                + self.sabotage_bonus * 0.4
                            )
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
            return scored_fast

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
                else:
                    handled_auto_vigil_keep = False
                    if (
                        self.horizon >= 5
                        and self.tile_knowledge >= 1.0
                        and tile_grants_auto_vigil(obs.config, tid)
                    ):
                        rem_clairiere = max(0, 6 - obs.tour)
                        cur_percees = sum(len(r.jetons_percee) for r in obs.rayons)
                        other_gn_rooted = 0
                        other_avail_sanc = 0
                        other_gn_pot = 0
                        for t_o in obs.tiles:
                            if t_o.tile_id == tid:
                                continue
                            if CATALOG_30_TILES[t_o.tile_id].famille not in (
                                FAMILLE_GARDIEN,
                                FAMILLE_NID,
                            ):
                                continue
                            if t_o.status == STATUS_EN_REPOUSSE:
                                other_gn_rooted += 1
                                if not t_o.repousse_epuisee:
                                    other_avail_sanc += 1
                            else:
                                other_gn_pot += 1
                        clairiere_intent = (
                            self.clairiere_bonus > 0.0
                            or self.sprint_mode
                            or self.objective == ObjectiveMode.TRIOMPHE_PRIORITAIRE
                        )
                        other_style = (
                            self.jardinier_bonus > 0.0
                            or self.sabotage_bonus > 0.0
                            or self.control_bonus > 0.0
                            or self.etouffeur_bonus > 0.0
                        )
                        quorum_now = lire_la_veillee(obs.config, obs.tiles).joueurs_a_reunir()
                        base_ok = (
                            not obs.config.disable_triomphe
                            and not obs.post_triomphe
                            and obs.config.clairiere
                            and self.objective != ObjectiveMode.CONSERVATION_PURE
                            and rem_clairiere >= 1
                            and not all(obs.col_sombre)
                        )
                        if clairiere_intent or other_style:
                            eveil_credible = base_ok and (
                                (other_gn_rooted + min(other_gn_pot, rem_clairiere))
                                > cur_percees
                            )
                        else:
                            eveil_credible = (
                                base_ok
                                and other_avail_sanc >= quorum_now
                                and other_gn_rooted > cur_percees
                            )
                        if eveil_credible:
                            v -= 8.0 + 2.0 * float(rem_clairiere)
                            handled_auto_vigil_keep = True
                        elif other_style:
                            handled_auto_vigil_keep = True
                    if not handled_auto_vigil_keep and self.horizon >= 1 and rem_turns >= 2:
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
                        aura_p = frontier_aura_pressure_score(
                            obs.config, tid, obs.rayons, obs.tour
                        )
                        if aura_p > 0.0:
                            keep_pen *= 1.0 + 0.95 * aura_p
                        if self.sonde_coeur_atele and tile_coeur_defense_bonus(obs.config, tid) > 0:
                            f0_ck, f1_ck = obs.config.tile_frontier_seats(tid)
                            if any(
                                (not obs.rayons[fs].est_rase)
                                and (
                                    obs.rayons[fs].parcelles[4].arbres_debout
                                    + obs.rayons[fs].parcelles[4].souches
                                )
                                >= 1
                                for fs in (f0_ck, f1_ck)
                            ):
                                keep_pen *= 1.35
                        v -= keep_pen
                        if (
                            self.sonde_gardiens_v1
                            and obs.tour <= 3
                            and td_act.is_voluntary_gardien
                            and not to.is_neutralized
                        ):
                            v -= 2.5 + 0.6 * float(rem_turns)
                        if (
                            self.clairiere_bonus > 0.0
                            and obs.config.clairiere
                            and not obs.config.disable_triomphe
                            and not obs.post_triomphe
                            and obs.tour <= 5
                            and not all(obs.col_sombre)
                            and self.objective != ObjectiveMode.CONSERVATION_PURE
                            and td_act.famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                            and not tile_grants_auto_vigil(obs.config, tid)
                            and to.anaconda_captive_piece is None
                            and not (td_act.bag_piece is not None and obs.tour <= 2)
                        ):
                            f0_a, f1_a = obs.config.tile_frontier_seats(tid)
                            crit_rempart = aura_p >= 0.90 and any(
                                obs.rayons[fs].total_arbres <= 3
                                or (obs.patron_ray == fs and obs.tour <= 4)
                                or (
                                    obs.rayons[fs].total_arbres <= 5
                                    and (
                                        (
                                            not obs.rayons[fs].abatteuse.retiree
                                            and obs.rayons[fs].abatteuse.pos >= 4
                                        )
                                        or (
                                            not obs.rayons[fs].bulldozer.retiree
                                            and obs.rayons[fs].bulldozer.pos >= 4
                                        )
                                    )
                                )
                                for fs in (f0_a, f1_a)
                            )
                            if not crit_rempart:
                                quorum_cl = lire_la_veillee(
                                    obs.config, obs.tiles
                                ).joueurs_a_reunir()
                                sanc_cl = sum(
                                    1
                                    for tv in obs.tiles
                                    if tv.status == STATUS_EN_REPOUSSE
                                    and not tv.repousse_epuisee
                                    and CATALOG_30_TILES[tv.tile_id].famille
                                    in (FAMILLE_GARDIEN, FAMILLE_NID)
                                )
                                gn_enracines = sum(
                                    1
                                    for tv in obs.tiles
                                    if tv.status == STATUS_EN_REPOUSSE
                                    and CATALOG_30_TILES[tv.tile_id].famille
                                    in (FAMILLE_GARDIEN, FAMILLE_NID)
                                )
                                if sanc_cl < quorum_cl and gn_enracines < 5:
                                    v += 13.5 + 0.15 * self.clairiere_bonus
                                elif sanc_cl < quorum_cl + 1 and gn_enracines < 5:
                                    v += 8.5 + 0.10 * self.clairiere_bonus
                        if (
                            self.sonde_clairiere_audace
                            and self.clairiere_bonus == 0.0
                            and obs.config.clairiere
                            and not obs.config.disable_triomphe
                            and not obs.post_triomphe
                            and obs.tour <= 5
                            and not all(obs.col_sombre)
                            and self.objective != ObjectiveMode.CONSERVATION_PURE
                            and td_act.famille in (FAMILLE_GARDIEN, FAMILLE_NID)
                            and not tile_grants_auto_vigil(obs.config, tid)
                            and to.anaconda_captive_piece is None
                            and not (td_act.bag_piece is not None and obs.tour <= 2)
                        ):
                            f0_au, f1_au = obs.config.tile_frontier_seats(tid)
                            crit_rempart_au = aura_p >= 0.90 and any(
                                obs.rayons[fs].total_arbres <= 3
                                or (obs.patron_ray == fs and obs.tour <= 4)
                                or (
                                    obs.rayons[fs].total_arbres <= 5
                                    and (
                                        (
                                            not obs.rayons[fs].abatteuse.retiree
                                            and obs.rayons[fs].abatteuse.pos >= 4
                                        )
                                        or (
                                            not obs.rayons[fs].bulldozer.retiree
                                            and obs.rayons[fs].bulldozer.pos >= 4
                                        )
                                    )
                                )
                                for fs in (f0_au, f1_au)
                            )
                            if not crit_rempart_au:
                                quorum_au = lire_la_veillee(
                                    obs.config, obs.tiles
                                ).joueurs_a_reunir()
                                sanc_au = sum(
                                    1
                                    for tv in obs.tiles
                                    if tv.status == STATUS_EN_REPOUSSE
                                    and not tv.repousse_epuisee
                                    and CATALOG_30_TILES[tv.tile_id].famille
                                    in (FAMILLE_GARDIEN, FAMILLE_NID)
                                )
                                if sanc_au < quorum_au + 1:
                                    v += 2.8
            elif act[0] == "INFILTRER" and obs.tour == 7:
                v -= 0.01
            elif act[0] == "INFILTRER" and self.sabotage_bonus > 0.0 and obs.tour <= 6:
                v += self.sabotage_bonus * 0.4
            elif act[0] == "TENDRE_PIEGE" and self.control_bonus > 0.0 and obs.tour <= 6:
                v += self.control_bonus * 0.4

            scored.append((act, v))

        return scored

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]

        if not obs.paravents_ouverts:
            return ("PASSER",)

        if obs.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            scored_c = evaluate_candidat_open_options(
                obs,
                legal_actions,
                objective=self.objective,
                weights=self.weights,
                target_ratio=self.target_ratio,
            )
            if scored_c is not None:
                return self._select_scored(obs, scored_c)

        return self._select_scored(obs, self.score_accalmie_actions(obs, legal_actions))


# Recalage du profil attentif : son barème notait la forêt trop haut face aux tuiles, au point de
# ne presque jamais jouer 22 tuiles sur 30. Mesuré sur les 394 départs à tirages appariés : avec
# un recalage de 90 à 120, le score officiel gagne 9,8 à 10 arbres (IC95 de +9,2 à +10,6), puis
# plafonne. La valeur retenue est au milieu du plateau. Voir docs/PLAN_LABO_MESURE.md.
ATTENTIVE_TILE_CALIBRATION = 100.0
# Option `protection_gardien` : note de base d'une mise sous protection (réglée sur les graines d'exploration)
PRIME_PROTEGER: float = 8.0
PRIME_BATIR_POUR_PROTEGER: float = 0.0
PRIME_BATIR_POUR_EVEIL: float = 0.0
PRIME_CRAN_EVEIL: float = 4.0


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
