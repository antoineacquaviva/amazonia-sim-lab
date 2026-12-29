"""Châssis officiel candidat v1_0_candidat : tour en 4 étapes, 6 Fiches-Paravents, Volet 0 & Tenir coûte que coûte.

Ce module est strictement isolé du profil historique `v1_0_rc` : aucune Clairière, aucun Veilleur,
aucun Bilan, aucun Dernier Enracinement automatique, aucune machine couchée, aucun prêt de
Mini-Tuile du Tapir, aucun jeton de Percée.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace as dataclass_replace
from typing import Any

from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    UNIVERSAL_RANK,
)
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.catalog_candidat import candidat_places_en_jeu
from engine.fin_alternative import (
    check_central_stop,
    derived_seed,
    init_central_track,
    record_central_oubli,
    record_central_parade,
)
from engine.regles import (
    compute_advance_dest,
    compute_combat_values,
    compute_recul_dest,
    next_wooded_toward_border,
    next_wooded_toward_heart,
)
from engine.rng import (
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_TYPES,
    PATRON_PIECE,
    PIECE_KIND_INFILTRE,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    PIECE_KIND_PATRON,
    GameScenario,
    infiltre_piece,
    machine_piece,
)
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    DecisionRequest,
    GameConfig,
    GameResult,
    GameState,
    TurnCursor,
    audit_invariants,
)

Action = tuple[Any, ...]

# Étiquettes officielles du registre d'effets (ordre d'exécution strict 01 -> 30)
ETIQ_ECOUTE: str = "ECOUTE"
ETIQ_OUVERTURE: str = "OUVERTURE"
ETIQ_ASSAUT: str = "ASSAUT"
ETIQ_CLOTURE: str = "CLOTURE"
ETIQ_DECOMPTE: str = "DECOMPTE"
ETIQUETTES_EFFETS: tuple[str, ...] = (
    ETIQ_ECOUTE,
    ETIQ_OUVERTURE,
    ETIQ_ASSAUT,
    ETIQ_CLOTURE,
    ETIQ_DECOMPTE,
)

EffectHandler = Callable[[GameState, str], DecisionRequest | None]
EffectApplier = Callable[[GameState, DecisionRequest, Any], None]
_EFFECT_REGISTRY: dict[str, dict[str, EffectHandler]] = {
    et: {} for et in ETIQUETTES_EFFETS
}
_EFFECT_APPLY_REGISTRY: dict[str, EffectApplier] = {}


def register_card_effect(
    etiquette: str, tile_id: str, handler: EffectHandler
) -> None:
    """Enregistre un effet de Grande Carte sous une étiquette du châssis candidat."""
    if etiquette not in _EFFECT_REGISTRY:
        raise ValueError(f"Étiquette inconnue : {etiquette!r}")
    _EFFECT_REGISTRY[etiquette][tile_id] = handler


def register_effect_applier(context: str, applier: EffectApplier) -> None:
    """Enregistre le résolveur d'un `DecisionRequest` émis par un effet de Grande Carte."""
    _EFFECT_APPLY_REGISTRY[context] = applier


def get_registered_effects(etiquette: str) -> tuple[str, ...]:
    """Retourne les tuiles enregistrées pour `etiquette`, triées strictement 01 -> 30."""
    return tuple(sorted(_EFFECT_REGISTRY[etiquette].keys(), key=lambda t: int(t[1:])))


def group_consecutive_protector_effects(
    cfg: GameConfig, tile_ids: tuple[str, ...]
) -> tuple[tuple[int, tuple[str, ...]], ...]:
    """Regroupe les cartes consécutives d'un même Protecteur en préservant l'ordre 01 -> 30."""
    ordered = tuple(sorted(tile_ids, key=lambda t: int(t[1:])))
    groups: list[tuple[int, list[str]]] = []
    for tid in ordered:
        prot, _ = cfg.tile_lien_seats(tid)
        if groups and groups[-1][0] == prot:
            groups[-1][1].append(tid)
        else:
            groups.append((prot, [tid]))
    return tuple((prot, tuple(tids)) for prot, tids in groups)


def _handle_effect_request(
    state: GameState, cur: TurnCursor, req: DecisionRequest
) -> DecisionRequest | None:
    """Auto-résout à 0 arrêt une demande obligatoire à 1 seule cible légale si son applier existe."""
    if (
        req.kind == "CONCERTATION_OPTION"
        and len(req.options) == 1
        and req.context in _EFFECT_APPLY_REGISTRY
    ):
        prev_idx = cur.cand_effect_idx
        _EFFECT_APPLY_REGISTRY[req.context](state, req, req.options[0])
        if cur.cand_effect_idx == prev_idx and not cur.cand_effect_sub:
            cur.cand_effect_idx += 1
        return None
    return _issue_cand_req(state, cur, req)


def _run_effect_step(
    state: GameState, cur: TurnCursor, etiquette: str
) -> DecisionRequest | None:
    """Exécute le gestionnaire courant de `cur.cand_effect_queue` sans jamais sauter de carte."""
    tid = cur.cand_effect_queue[cur.cand_effect_idx]
    cfg = state.config
    if not cur.cand_effect_sub and cfg.is_tile_power_disabled(tid, etiquette=etiquette):
        cur.cand_effect_idx += 1
        return None
    if (
        not cur.cand_effect_sub
        and etiquette == ETIQ_CLOTURE
        and not cfg.neutralize_nid_ponte
        and (tid in cfg.neutralized_tiles or tid in cfg.hidden_neutralized_tiles)
    ):
        td = CATALOG_30_TILES.get(tid)
        if td is not None and td.famille == FAMILLE_NID:
            ts = state.tiles.get(tid)
            if (
                ts is not None
                and ts.status == STATUS_ACTIF
                and ts.nid_pos is not None
                and state.reserve_insectes >= 1
            ):
                nr, np = ts.nid_pos
                parcel = state.rayons[nr].parcel(np)
                if parcel.est_boisee:
                    parcel.insectes += 1
                    state.reserve_insectes -= 1
                    _j_op(
                        state,
                        "P3_CARTE",
                        tid,
                        "rangement_arbitre",
                        "PONTE_NID_BASE",
                        detail=f"ray={nr},parcelle={np}",
                    )
            cur.cand_effect_idx += 1
            return None
    prev_idx = cur.cand_effect_idx
    req = _EFFECT_REGISTRY[etiquette][tid](state, tid)
    if req is None:
        if cur.cand_effect_idx == prev_idx and not cur.cand_effect_sub:
            cur.cand_effect_idx += 1
        return None
    return _handle_effect_request(state, cur, req)


# --- Helpers de journalisation factuelle (no-op si fact_journal is None ou _fast_sim) ---


def _j_op(
    state: GameState,
    porteur: str,
    source: str,
    categorie: str,
    action: str,
    *,
    col: int = 0,
    detail: str = "",
) -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_operation(
            tour=state.tour,
            etape=state.etape,
            col=col,
            porteur=porteur,
            source=source,
            categorie_geste=categorie,
            action=action,
            detail=detail,
        )


def _j_dec(
    state: GameState,
    req: DecisionRequest,
    choice: Any,
    *,
    fenetre_simultanee: bool,
) -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        n_opts = len(req.order_items) if req.kind == "CONCERTATION_ORDER" else len(req.options)
        fj.record_decision(
            tour=state.tour,
            etape=req.etape,
            moment=req.moment or req.context,
            acteur=state.config.peuples[req.seat],
            seat=req.seat,
            source=req.tile_id or req.context,
            nb_options_legales=n_opts,
            option_choisie=choice,
            fenetre_simultanee=fenetre_simultanee,
        )


def _j_summary(state: GameState, kind: str, motif: str = "") -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_summary(state, kind=kind, motif=motif)


# --- Helpers d'invariants & dictionnaires de curseur ---


def _dict_put(
    items: tuple[tuple[int, Any], ...], key: int, value: Any
) -> tuple[tuple[int, Any], ...]:
    d = dict(items)
    d[key] = value
    return tuple(sorted(d.items()))


def _assert_inv(
    state: GameState,
    invariant_hook: Callable[[str, GameState], None] | None,
    label: str,
) -> None:
    if invariant_hook is not None:
        invariant_hook(label, state)


def _issue_cand_req(
    state: GameState, cur: TurnCursor, req: DecisionRequest
) -> DecisionRequest:
    stamped = dataclass_replace(req, request_id=cur.next_request_id)
    cur.next_request_id += 1
    cur.pending_decision = stamped
    return stamped


# --- Installation des 30 Grandes Cartes (engine/candidat_cards.py) ---


def _install_baseline_effects() -> None:
    from engine.candidat_cards import install_all_candidat_card_effects

    install_all_candidat_card_effects()


_install_baseline_effects()


# --- Helpers d'accès aux cartes « Fin alternative » (4A.2D) ---


def _init_central_track_if_available(state: GameState, scenario_seed: int) -> None:
    if state.tour != 1 or state.central_track is not None:
        return
    state.central_track = init_central_track(state.config, scenario_seed)
    if state.central_track is not None:
        _j_op(
            state,
            "P3_CENTRALE",
            state.central_track.card_id,
            "rangement_arbitre",
            "TIRAGE_CENTRALE",
            detail=f"initial={state.central_track.initial_steps}",
        )


def _central_record_parade(
    state: GameState, *, tactic_name: str, parcel_rang: int, mtype: str
) -> None:
    ct = state.central_track
    if ct is None or state.candidat_suppress_central_stop:
        return
    delta = record_central_parade(
        state, tactic_name=tactic_name, parcel_rang=parcel_rang, mtype=mtype
    )
    if delta > 0:
        _j_op(
            state,
            "P3_CENTRALE",
            ct.card_id,
            "rangement_arbitre",
            "AVANCE_PISTE_EVEIL",
            detail=f"delta={delta},reste={ct.remaining}",
        )


def _central_record_oubli(
    state: GameState, *, mtype: str, was_alone_on_col: bool
) -> None:
    ct = state.central_track
    if ct is None or state.candidat_suppress_central_stop:
        return
    delta = record_central_oubli(
        state, mtype=mtype, was_alone_on_col=was_alone_on_col
    )
    if delta > 0:
        _j_op(
            state,
            "P3_CENTRALE",
            ct.card_id,
            "rangement_arbitre",
            "AVANCE_PISTE_SOMMEIL",
            detail=f"delta={delta},reste={ct.remaining}",
        )


def _central_check_stop(state: GameState) -> tuple[bool, str, str]:
    if state.candidat_suppress_central_stop or state.central_track is None:
        return (False, "", "")
    return check_central_stop(state)


# --- Helpers de secteurs, tuiles et collisions (1.4A) ---


def _can_place_defender_on_tile(state: GameState, tile_id: str, wave: int) -> bool:
    ts = state.tiles[tile_id]
    if ts.in_bag:
        return False
    if ts.status == STATUS_ACTIF:
        if candidat_places_en_jeu(tile_id) != 2:
            return False
        return len(ts.occupants) < 2
    if ts.status == STATUS_A_CONSTRUIRE and wave == 2:
        return len(ts.occupants) < 2
    return False


def _collision_rank(
    state: GameState, tile_id: str, seat: int
) -> tuple[int, int]:
    """Loi unique de collision 1.4A : Protecteur -> Voisin -> Ordre universel."""
    prot, vois = state.config.tile_lien_seats(tile_id)
    if seat == prot:
        role = 0
    elif seat == vois:
        role = 1
    else:
        role = 2
    return (role, UNIVERSAL_RANK[state.config.peuples[seat]])


def _fallback_displaced_defender(state: GameState, seat: int) -> None:
    """Repli devant sa propre Abatteuse, ou retour en main si son secteur est entièrement rasé."""
    ray = state.rayons[seat]
    if ray.est_rase:
        state.hands[seat] += 1
        _j_op(
            state,
            "P1_COEUR",
            "LOI_COLLISION_1_4A",
            "rangement_arbitre",
            "REPLI_MAIN_SECTEUR_RASE",
            detail=f"seat={seat}",
        )
        return
    p_ab = ray.parcel(ray.abatteuse.pos)
    p_ab.defenseurs.append(seat)
    p_ab.defenseurs.sort(key=lambda s: UNIVERSAL_RANK[state.config.peuples[s]])
    _j_op(
        state,
        "P1_COEUR",
        "LOI_COLLISION_1_4A",
        "rangement_arbitre",
        "REPLI_ABATTEUSE",
        detail=f"seat={seat},parcelle={p_ab.rang}",
    )


def _place_on_tile_with_collision(
    state: GameState, tile_id: str, seat: int, *, use_tambour: bool
) -> None:
    ts = state.tiles[tile_id]
    if use_tambour:
        # Le Tambour cède toujours devant tout vrai Défenseur (loi d'appel)
        if ts.occupants or ts.tambour or not state.tambour_en_reserve:
            return
        ts.tambour = True
        state.tambour_en_reserve = False
        _j_op(
            state,
            "P2_FICHE",
            PEUPLE_HUMAINS,
            "rituel_joueur",
            "POSE_TAMBOUR",
            detail=f"tile={tile_id}",
        )
        return
    if ts.tambour:
        # Tout vrai Défenseur prime sur le Tambour et le renvoie en réserve
        ts.tambour = False
        state.tambour_en_reserve = True
        _j_op(
            state,
            "P2_FICHE",
            PEUPLE_HUMAINS,
            "rangement_arbitre",
            "RETOUR_TAMBOUR_RESERVE",
            detail=f"tile={tile_id}",
        )
    ts.occupants.append(seat)
    if len(ts.occupants) > 2:
        ts.occupants.sort(key=lambda s: _collision_rank(state, tile_id, s))
        while len(ts.occupants) > 2:
            evicted = ts.occupants.pop()
            _fallback_displaced_defender(state, evicted)


def _apply_wave_submissions_candidat(
    state: GameState, submissions: dict[int, Action], *, wave: int
) -> None:
    cfg = state.config
    # Ordre déterministe canonique ; regroupe les tuiles pour une loi 1.4A exacte
    tile_entries: dict[str, list[tuple[int, bool]]] = {}
    for seat in cfg.universal_seats:
        act = submissions.get(seat)
        if act is None or act[0] == "PASSER":
            continue
        kind = act[0]
        if kind == "FORET":
            r_seat, p_rang = int(act[1]), int(act[2])
            use_duel = bool(act[3]) if len(act) >= 4 else False
            if state.hands[seat] <= 0:
                continue
            p = state.rayons[r_seat].parcel(p_rang)
            if not p.est_boisee:
                continue
            state.hands[seat] -= 1
            p.defenseurs.append(seat)
            p.defenseurs.sort(key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
            if use_duel and state.duel_en_reserve and cfg.peuples[seat] == PEUPLE_MAMMIFERES:
                p.duel = True
                state.duel_en_reserve = False
                _j_op(
                    state,
                    "P2_FICHE",
                    PEUPLE_MAMMIFERES,
                    "rituel_joueur",
                    "POSE_DUEL",
                    detail=f"secteur={r_seat},parcelle={p_rang}",
                )
            _j_op(
                state,
                "P1_COEUR",
                "POSE_MUETTE",
                "rituel_joueur",
                f"POSE_VAGUE{wave}_FORET",
                detail=f"seat={seat},secteur={r_seat},parcelle={p_rang}",
            )
        elif kind == "TUILE":
            tid = str(act[1])
            use_tamb = bool(act[2]) if len(act) >= 3 else False
            state.hands[seat] -= 1
            tile_entries.setdefault(tid, []).append((seat, use_tamb))
            _j_op(
                state,
                "P1_COEUR",
                "POSE_MUETTE",
                "rituel_joueur",
                f"POSE_VAGUE{wave}_TUILE",
                detail=f"seat={seat},tile={tid},tambour={use_tamb}",
            )

    for tid in sorted(tile_entries.keys(), key=lambda t: int(t[1:])):
        entries = tile_entries[tid]
        ts = state.tiles[tid]
        if ts.tambour and len(ts.occupants) + len(entries) >= 2:
            ts.tambour = False
            state.tambour_en_reserve = True
            _j_op(
                state,
                "P2_FICHE",
                PEUPLE_HUMAINS,
                "rangement_arbitre",
                "RETOUR_TAMBOUR_RESERVE",
                detail=f"tile={tid}",
            )
        ts.occupants.extend(s for s, _ in entries)
        if len(ts.occupants) > 2:
            ts.occupants.sort(key=lambda s: _collision_rank(state, tid, s))
            while len(ts.occupants) > 2:
                evicted = ts.occupants.pop()
                _fallback_displaced_defender(state, evicted)
        if (
            any(use_t for _, use_t in entries)
            and len(ts.occupants) == 1
            and not ts.tambour
            and state.tambour_en_reserve
            and CATALOG_30_TILES[tid].famille == FAMILLE_REVE
        ):
            ts.tambour = True
            state.tambour_en_reserve = False
            _j_op(
                state,
                "P2_FICHE",
                PEUPLE_HUMAINS,
                "rituel_joueur",
                "POSE_TAMBOUR",
                detail=f"tile={tid}",
            )


def candidat_list_legal_wave_actions(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Liste canonique des actions légales en Pose muette (v1_0_candidat)."""
    cfg = state.config
    if state.hands[seat] <= 0:
        return (("PASSER",),)
    actions: list[Action] = [("PASSER",)]
    is_mamm = cfg.peuples[seat] == PEUPLE_MAMMIFERES
    is_hum = cfg.peuples[seat] == PEUPLE_HUMAINS

    # 1) Forêt : son propre secteur en V1 ; tous les secteurs boisés en V2
    sector_range = (seat,) if wave == 1 else cfg.universal_seats
    for r_seat in sector_range:
        ray = state.rayons[r_seat]
        if ray.est_rase:
            continue
        for p in ray.parcelles:
            if p.est_boisee:
                actions.append(("FORET", r_seat, p.rang, False))
                if is_mamm and state.duel_en_reserve:
                    actions.append(("FORET", r_seat, p.rang, True))

    # 2) Tuiles : En jeu (2 places) dès V1 ; À construire dès V2
    # Loi du Tambour d'appel (Humains) : (TUILE, tid, True) sur Rêve aux 2 places libres
    for tid in cfg.active_tiles:
        if _can_place_defender_on_tile(state, tid, wave):
            actions.append(("TUILE", tid, False))
            td = CATALOG_30_TILES[tid]
            ts = state.tiles[tid]
            if (
                is_hum
                and state.tambour_en_reserve
                and td.famille == FAMILLE_REVE
                and not ts.occupants
                and not ts.tambour
            ):
                actions.append(("TUILE", tid, True))

    return tuple(actions)


# --- Étape 1 : Écoute (paravents fermés, 0 arrêt joueur) ---


def candidat_run_ecoute(
    state: GameState,
    scenario: GameScenario,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Étape 1 candidat : 1 pièce par siège (0.3A), Patron sans repioche, Infiltré sans Recul."""
    cfg = state.config
    n = cfg.n_players
    tour = state.tour
    state.etape = "1_ECOUTE"
    state.wave = 0
    state.paravents_ouverts = False
    state.seat_draws = [type(state.seat_draws[0])() for _ in range(n)]
    state.candidat_machine_flags = {}
    state.candidat_parcel_bonus = {}

    # Initialisation indépendante de la carte centrale « Fin alternative » au Tour 1
    _init_central_track_if_available(state, scenario.scenario_seed)

    # Vérification #30 (Le Tisseur de Lucioles) si actif au début du tour
    ts30 = state.tiles.get("#30")
    state.tisseur_actif_debut_tour = bool(
        ts30 is not None
        and ts30.status == STATUS_ACTIF
        and not cfg.is_tile_power_disabled("#30", etiquette=ETIQ_ECOUTE)
    )

    prio = scenario.bag_priorities[tour]
    jaguar_key = derived_seed(f"jaguar_bag_key:{tour}", scenario.scenario_seed) / float(
        1 << 64
    )
    seat_order_peuples = scenario.draw_seat_order[tour]
    dice_map = scenario.dice_rolls[tour]
    draw_seats = [
        s for p in seat_order_peuples if (s := cfg.seat_of(p)) is not None
    ]

    for seat in draw_seats:
        sd = state.seat_draws[seat]
        while True:
            if not state.bag:
                break
            bp = min(
                state.bag,
                key=lambda x: jaguar_key if x == JAGUAR_BAG_PIECE else prio[x],
            )
            state.bag.remove(bp)
            if bp.kind == PIECE_KIND_MACHINE:
                assert bp.peuple is not None and bp.subtype is not None
                ms = cfg.seat_of(bp.peuple)
                assert ms is not None
                ray = state.rayons[ms]
                if ray.est_rase:
                    # 0.1A : jeton de secteur rasé rangé définitivement en boîte et repioche immédiate
                    ray.machine(bp.subtype).jeton_boite = True
                    _j_op(
                        state,
                        "P1_COEUR",
                        "ECOUTE_0_1A",
                        "rangement_arbitre",
                        "JETON_SECTEUR_RASE_BOITE_ET_REPIOCHE",
                        detail=bp.label(),
                    )
                    continue
                sd.drawn_piece = bp
                d1, d2 = dice_map[cfg.peuples[seat]]
                if cfg.peuples[seat] == PEUPLE_OISEAUX:
                    sd.dice = (d1, d2)
                else:
                    sd.dice = (d1,)
                    sd.kept_die = d1
                _j_op(
                    state,
                    "P1_COEUR",
                    "ECOUTE_0_3A",
                    "rituel_joueur",
                    "PIOCHE_MACHINE_SECRETE",
                    detail=f"seat={seat}",
                )
                break
            if bp.kind == PIECE_KIND_PATRON:
                # 0.3A : posé publiquement devant le secteur du piocheur SANS repiocher ni dé
                state.patron_ray = seat
                sd.patron_drawn_this_turn = True
                _j_op(
                    state,
                    "P1_COEUR",
                    "ECOUTE_0_3A",
                    "rangement_arbitre",
                    "PATRON_EXPOSE_SANS_REPIOCHE",
                    detail=f"seat={seat}",
                )
                break
            if bp.kind == PIECE_KIND_INFILTRE:
                # 3.3A : rendu publiquement en main de son propriétaire SANS repiocher ni Recul
                assert bp.peuple is not None
                owner = cfg.seat_of(bp.peuple)
                assert owner is not None
                state.infiltre_in_bag[owner] = False
                state.hands[owner] += 1
                sd.infiltre_returned_owner = owner
                _j_op(
                    state,
                    "P1_COEUR",
                    "INFILTRE_3_3A",
                    "rangement_arbitre",
                    "RETOUR_INFILTRE_SANS_REPIOCHE",
                    detail=f"owner={owner}",
                )
                break
            if bp.kind == PIECE_KIND_MINI_TUILE:
                # Mini-tuile (#02 Le Jaguar) : gardée secrète sans dé (publique seulement si #30 actif)
                sd.drawn_piece = bp
                sd.dice = ()
                ts02 = state.tiles.get("#02")
                if ts02 is not None and ts02.in_bag:
                    ts02.drawn_by_seat = seat
                _j_op(
                    state,
                    "P3_CARTE",
                    "#02",
                    "rituel_joueur",
                    "PIOCHE_MINI_TUILE",
                    detail=f"seat={seat},public={state.tisseur_actif_debut_tour}",
                )
                break
            raise RuntimeError(f"Pièce de sac inconnue : {bp!r}")

    # 1.2A : droits de pose figés juste après l'Écoute
    state.wave1_available = [state.hands[s] >= 1 for s in range(n)]
    state.wave2_available = [state.hands[s] >= 2 for s in range(n)]
    _j_op(
        state,
        "P1_COEUR",
        "ECOUTE_0_3A",
        "verification_pure",
        "VERIF_DROITS_POSE",
    )
    _assert_inv(state, invariant_hook, "1")


# --- Étape 3 : Ouverture & Assaut (paravents ouverts, curseur interruptible) ---


def _candidat_ouverture(state: GameState) -> None:
    cfg = state.config
    state.etape = "3_OUVERTURE_ASSAUT"
    state.paravents_ouverts = True
    # 3.2A : redressement et retour immédiat en main de tous les Défenseurs couchés
    for s in range(cfg.n_players):
        if state.couches[s] > 0:
            n_up = state.couches[s]
            state.hands[s] += n_up
            state.couches[s] = 0
            _j_op(
                state,
                "P1_COEUR",
                "TENIR_3_2A",
                "rituel_joueur",
                "REDRESSEMENT_DEFENSEURS_COUCHES",
                detail=f"seat={s},nb={n_up}",
            )
    # Pose des jetons Machine révélés sur les cases 1..6
    for s in cfg.universal_seats:
        sd = state.seat_draws[s]
        bp = sd.drawn_piece
        if bp is not None and bp.kind == PIECE_KIND_MACHINE:
            assert bp.peuple is not None and bp.subtype is not None
            ms = cfg.seat_of(bp.peuple)
            assert ms is not None
            ray = state.rayons[ms]
            mach = ray.machine(bp.subtype)
            if ray.est_rase:
                mach.jeton_boite = True
                sd.drawn_piece = None
                _j_op(
                    state,
                    "P1_COEUR",
                    "OUVERTURE_0_1A",
                    "rangement_arbitre",
                    "JETON_SECTEUR_RASE_BOITE",
                    detail=bp.label(),
                )
            else:
                die = sd.kept_die or (sd.dice[0] if sd.dice else 1)
                mach.track_col = die
                sd.drawn_piece = None
                _j_op(
                    state,
                    "P1_COEUR",
                    "OUVERTURE",
                    "rituel_joueur",
                    "POSE_MACHINE_PISTE",
                    col=die,
                    detail=bp.label(),
                )


def _step3_reve_col(
    state: GameState,
    col: int,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    cfg = state.config
    reve_tid: str | None = None
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        if (
            CATALOG_30_TILES[tid].famille == FAMILLE_REVE
            and ts.status == STATUS_ACTIF
            and ts.reve_col == col
        ):
            reve_tid = tid
            break
    if reve_tid is None:
        return
    ts = state.tiles[reve_tid]
    if not ts.occupants and not ts.tambour:
        return

    # (a) Oubli si 2 vrais Défenseurs sur cases 1..5 (jamais en case 6) ;
    # #29 L'Aïeule d'Écorce : le Tambour compte comme un vrai Défenseur.
    aieule_active = reve_tid == "#29" and not cfg.is_tile_power_disabled(
        "#29", etiquette=ETIQ_ASSAUT
    )
    oubli_power = len(ts.occupants) + (1 if (aieule_active and ts.tambour) else 0)
    if oubli_power == 2 and 1 <= col <= 5:
        machines_here: list[tuple[int, str]] = []
        for ms in cfg.universal_seats:
            ray = state.rayons[ms]
            for mt in MACHINE_TYPES:
                if ray.machine(mt).track_col == col:
                    machines_here.append((ms, mt))
        was_alone = len(machines_here) == 1
        ent_participated = any(
            cfg.peuples[s] == PEUPLE_ENTITES for s in ts.occupants
        )
        for ms, mt in machines_here:
            ray = state.rayons[ms]
            mach = ray.machine(mt)
            mach.track_col = 0
            bp = machine_piece(cfg.peuples[ms], mt)
            state.bag.append(bp)
            if ent_participated and state.reserve_anneaux > 0:
                mach.anneaux += 1
                state.reserve_anneaux -= 1
                _j_op(
                    state,
                    "P2_FICHE",
                    PEUPLE_ENTITES,
                    "rangement_arbitre",
                    "POSE_ANNEAU_OUBLI",
                    col=col,
                    detail=bp.label(),
                )
            _j_op(
                state,
                "P2_FICHE",
                PEUPLE_HUMAINS,
                "rangement_arbitre",
                "OUBLI_MACHINE",
                col=col,
                detail=f"{bp.label()},seul={was_alone}",
            )
            _central_record_oubli(state, mtype=mt, was_alone_on_col=was_alone)

    # (b) Glissement vers la gauche d'1 case sans Rêve par place occupée (ou 1 seule pour #29)
    n_steps = 1 if aieule_active else (len(ts.occupants) + (1 if ts.tambour else 0))
    occupied_cols = {
        other.reve_col
        for oid, other in state.tiles.items()
        if oid != reve_tid
        and CATALOG_30_TILES[oid].famille == FAMILLE_REVE
        and other.status == STATUS_ACTIF
        and other.reve_col > 0
    }
    dest = col
    for _ in range(n_steps):
        nxt = dest - 1
        while nxt >= 1 and nxt in occupied_cols:
            nxt -= 1
        dest = nxt
        if dest < 1:
            break
    if dest < 1:
        ts.status = STATUS_EN_REPOUSSE
        ts.reve_col = 0
        if not state._fast_sim and cfg.track_metrics:
            state.record_tile_rooted(reve_tid, reason="glissement")
        _j_op(
            state,
            "P2_FICHE",
            PEUPLE_HUMAINS,
            "rangement_arbitre",
            "ENRACINEMENT_GLISSEMENT",
            col=col,
            detail=reve_tid,
        )
    else:
        ts.reve_col = dest
        _j_op(
            state,
            "P2_FICHE",
            PEUPLE_HUMAINS,
            "rangement_arbitre",
            "GLISSEMENT_REVE",
            col=col,
            detail=f"{reve_tid}->{dest}",
        )
    # Retour des Défenseurs en main et du Tambour en réserve
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True
    _assert_inv(state, invariant_hook, f"3B.reve.{col}")


def _collect_machines_on_col(state: GameState, col: int) -> tuple[tuple[int, str], ...]:
    out: list[tuple[int, str]] = []
    for ms in state.config.universal_seats:
        ray = state.rayons[ms]
        for mt in MACHINE_TYPES:
            if ray.machine(mt).track_col == col:
                out.append((ms, mt))
    return tuple(out)


def _return_accessories_on_parcel_clear(state: GameState, ms: int, rang: int) -> None:
    p = state.rayons[ms].parcel(rang)
    for owner in p.defenseurs:
        state.hands[owner] += 1
    p.defenseurs.clear()
    if p.duel:
        p.duel = False
        state.duel_en_reserve = True
    if p.piege:
        p.piege = False
        state.reserve_pieges += 1
    if p.insectes > 0:
        state.reserve_insectes += p.insectes
        p.insectes = 0
    if p.nid_id is not None:
        ts_n = state.tiles[p.nid_id]
        ts_n.status = STATUS_A_CONSTRUIRE
        ts_n.nid_pos = None
        p.nid_id = None
        _j_op(
            state,
            "P1_COEUR",
            "VIDAGE_PARCELLE",
            "rangement_arbitre",
            "DEMONTAGE_NID",
            detail=ts_n.tile_id,
        )
    if state.caiman_pos == (ms, rang):
        state.caiman_pos = None
        _j_op(state, "P3_CARTE", "#01", "rangement_arbitre", "RETOUR_CAIMAN_CARTE")
    if state.candidat_matamata_pos == (ms, rang):
        state.candidat_matamata_pos = None
        if "#10" in state.tiles:
            state.tiles["#10"].status = STATUS_A_CONSTRUIRE
        _j_op(state, "P3_CARTE", "#10", "rangement_arbitre", "MATAMATA_A_CONSTRUIRE")


def _box_razed_sector(state: GameState, ms: int) -> None:
    cfg = state.config
    ray = state.rayons[ms]
    ray.est_rase = True
    if state.candidat_anaconda_machine is not None and state.candidat_anaconda_machine[0] == ms:
        state.candidat_anaconda_machine = None
        _j_op(state, "P3_CARTE", "#09", "rangement_arbitre", "ANACONDA_RETOUR_SECTEUR_RASE")
    for mt in MACHINE_TYPES:
        mach = ray.machine(mt)
        mach.retiree = True
        if mach.anneaux > 0:
            state.reserve_anneaux += mach.anneaux
            mach.anneaux = 0
        if mach.track_col > 0:
            mach.track_col = 0
            mach.jeton_boite = True
            _j_op(
                state,
                "P1_COEUR",
                "SECTEUR_RASE_0_1A",
                "rangement_arbitre",
                "JETON_EN_BOITE",
                detail=f"{cfg.peuples[ms]}/{mt}",
            )
    # Les jetons cachés dans le sac (ou sous paravent) ne sont PAS retirés d'avance :
    # la règle 0.1A les rangera en boîte lors d'une Écoute future avec repioche immédiate.


def _apply_percee_damage(
    state: GameState, ms: int, mt: str, parcel_rang: int, *, col: int
) -> None:
    ray = state.rayons[ms]
    p = ray.parcel(parcel_rang)
    coupe_rase = parcel_rang == 5 or state.patron_ray == ms
    if coupe_rase:
        removed = p.arbres_debout + p.souches
        p.arbres_debout = 0
        p.souches = 0
        state.palets_retires += removed
        state.candidat_coupes_rases += 1
        if state.patron_ray == ms:
            state.patron_ray = None
            state.bag.append(PATRON_PIECE)
        _j_op(
            state,
            "P1_COEUR",
            "PERCEE_COUPE_RASE",
            "rangement_arbitre",
            "COUPE_RASE",
            col=col,
            detail=f"secteur={ms},parcelle={parcel_rang},retires={removed}",
        )
    elif mt == MACHINE_ABATTEUSE:
        if p.arbres_debout > 0:
            p.souches += p.arbres_debout
            p.arbres_debout = 0
        elif p.souches > 0:
            p.souches -= 1
            state.palets_retires += 1
    else:
        if p.souches > 0:
            state.palets_retires += p.souches
            p.souches = 0
        elif p.arbres_debout > 0:
            p.arbres_debout -= 1
            state.palets_retires += 1

    # Vidage éventuel de la parcelle
    if not p.est_boisee:
        _return_accessories_on_parcel_clear(state, ms, parcel_rang)
        if all(not px.est_boisee for px in ray.parcelles):
            _box_razed_sector(state, ms)
        else:
            for other_mt in MACHINE_TYPES:
                om = ray.machine(other_mt)
                if not om.retiree and om.pos == parcel_rang:
                    nxt = next_wooded_toward_border(ray, parcel_rang)
                    if nxt is None:
                        nxt = next_wooded_toward_heart(ray, parcel_rang)
                    assert nxt is not None
                    om.pos = nxt


def _step3_process_machine_until_pause(
    state: GameState,
    cur: TurnCursor,
    col: int,
    ms: int,
    mt: str,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> DecisionRequest | None:
    cfg = state.config
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    if mach.track_col != col:
        return None
    if ray.est_rase:
        mach.track_col = 0
        mach.jeton_boite = True
        return None

    bp = machine_piece(cfg.peuples[ms], mt)
    flags = state.candidat_machine_flags.get((ms, mt), set())

    # (a) Anneau avant l'Avance (Fiche Entités)
    if mach.anneaux >= 1 and not cur.assaut_pending_handled:
        mach.anneaux -= 1
        state.reserve_anneaux += 1
        mach.track_col = 0
        state.bag.append(bp)
        _j_op(
            state,
            "P2_FICHE",
            PEUPLE_ENTITES,
            "rangement_arbitre",
            "CONSOMMATION_ANNEAU",
            col=col,
            detail=bp.label(),
        )
        _assert_inv(state, invariant_hook, f"3B.anneau.{col}")
        return None

    # (b) Avance (0.2B) — ne s'exécute qu'une fois (pas au retour de Tenir coûte que coûte)
    tac = state.tactic_at(col)
    if not cur.assaut_pending_handled:
        if "PAS_INVERSES" in flags:
            # #26 L'Esprit aux Pas Inversés : l'Avance devient un Recul d'autant de pas
            for _ in range(max(0, tac.avance)):
                mach.pos = compute_recul_dest(ray, mach.pos)
            _j_op(
                state,
                "P3_CARTE",
                "#26",
                "rangement_arbitre",
                "PAS_INVERSES_RECUL",
                col=col,
                detail=f"{bp.label()},dest={mach.pos}",
            )
        elif "SUB_RECUL" in flags:
            mach.pos = compute_recul_dest(ray, mach.pos)
        elif "NO_AVANCE" in flags:
            pass
        else:
            mach.pos = compute_advance_dest(ray, mach.pos, max(0, tac.avance))
        p = ray.parcel(mach.pos)
        # (c) Piège après l'Avance (même Sur place, Fiche Reptiles)
        if p.piege:
            p.piege = False
            state.reserve_pieges += 1
            mach.pos = compute_recul_dest(ray, mach.pos)
            mach.track_col = 0
            state.bag.append(bp)
            if "PAS_INVERSES" in flags:
                flags.discard("PAS_INVERSES")
            _j_op(
                state,
                "P2_FICHE",
                PEUPLE_REPTILES,
                "rangement_arbitre",
                "DECLENCHEMENT_PIEGE",
                col=col,
                detail=f"{bp.label()},recul->{mach.pos}",
            )
            _assert_inv(state, invariant_hook, f"3B.piege.{col}")
            return None

    p = ray.parcel(mach.pos)
    caiman_here = (
        state.caiman_pos == (ms, p.rang)
        and "#01" in state.tiles
        and state.tiles["#01"].status == STATUS_ACTIF
        and not cfg.is_tile_power_disabled("#01", etiquette=ETIQ_ASSAUT)
    )
    bonus = state.candidat_parcel_bonus.get((ms, p.rang), 0) + (1 if caiman_here else 0)
    ev = compute_combat_values(
        p.chiffre_grave,
        p.rang,
        tac,
        len(p.defenseurs),
        p.insectes,
        p.duel and len(p.defenseurs) >= 1,
        bonus_guerriere=bonus,
    )
    force = ev.force
    defense = ev.defense_totale

    # (d) Interruption « Tenir coûte que coûte » (3.2A + 0.4A)
    if (
        defense > 0
        and defense == force - 1
        and ms in p.defenseurs
        and not cur.assaut_pending_handled
    ):
        req = _issue_cand_req(
            state,
            cur,
            DecisionRequest(
                request_id=0,
                seat=ms,
                kind="ASSAUT_CHOICE",
                etape="3_OUVERTURE_ASSAUT",
                context=f"TENIR_COUTE_QUE_COUTE:{mt}:col{col}:p{p.rang}",
                col=col,
                moment="COMBAT_TENIR",
                options=(("TENIR",), ("LAISSER_PERCER",)),
            ),
        )
        state.record_assaut_pause(req.request_id, req.seat, req.context, 2)
        _j_op(
            state,
            "P1_COEUR",
            "TENIR_3_2A",
            "decision_joueur",
            "QUESTION_TENIR",
            col=col,
            detail=f"seat={ms},parcelle={p.rang},force={force},defense={defense}",
        )
        return req

    # Reprise après décision éventuelle de Tenir
    if (
        cur.assaut_pending_handled
        and cur.assaut_pending_choice == ("TENIR",)
        and ms in p.defenseurs
    ):
        p.defenseurs.remove(ms)
        state.couches[ms] += 1
        defense += 1
        _j_op(
            state,
            "P1_COEUR",
            "TENIR_3_2A",
            "rituel_joueur",
            "DEFENSEUR_COUCHE_TENIR",
            col=col,
            detail=f"seat={ms},parcelle={p.rang}",
        )

    # (e) Résolution de l'issue & suppression du jeton de Percée (0.1A)
    if defense >= force:
        # Parade : les Insectes retournent en réserve (sauf TOUS maintenus si #16 sur sa parcelle)
        ts16 = state.tiles.get("#16")
        keep_all_16 = (
            ts16 is not None
            and ts16.status == STATUS_ACTIF
            and ts16.nid_pos == (ms, p.rang)
            and not cfg.is_tile_power_disabled("#16", etiquette=ETIQ_ASSAUT)
        )
        if keep_all_16 and p.insectes >= 1:
            _j_op(
                state,
                "P3_CARTE",
                "#16",
                "verification_pure",
                "TERMITIERE_MAINTIEN_INSECTES",
                col=col,
                detail=f"nb={p.insectes}",
            )
        elif p.insectes > 0:
            state.reserve_insectes += p.insectes
            p.insectes = 0
        _j_op(
            state,
            "P1_COEUR",
            "COMBAT_0_2B",
            "verification_pure",
            "PARADE",
            col=col,
            detail=f"{bp.label()},parcelle={p.rang},force={force},defense={defense}",
        )
        _central_record_parade(
            state, tactic_name=tac.name, parcel_rang=p.rang, mtype=mt
        )
        if caiman_here:
            old_pos = mach.pos
            mach.pos = compute_recul_dest(ray, compute_recul_dest(ray, mach.pos))
            _j_op(
                state,
                "P3_CARTE",
                "#01",
                "rangement_arbitre",
                "CAIMAN_RECUL_PARADE",
                col=col,
                detail=f"{bp.label()},{old_pos}->{mach.pos}",
            )
    else:
        matamata_here = (
            state.candidat_matamata_pos == (ms, p.rang)
            and "#10" in state.tiles
            and state.tiles["#10"].status == STATUS_ACTIF
            and not cfg.is_tile_power_disabled("#10", etiquette=ETIQ_ASSAUT)
        )
        if matamata_here:
            # #10 La Matamata : 0 dégât, pas une Parade, Patron conservé, retourne À construire
            state.candidat_matamata_pos = None
            state.tiles["#10"].status = STATUS_A_CONSTRUIRE
            if not state._fast_sim and cfg.track_metrics:
                state.metrics.tile_demount_count["#10"] = (
                    state.metrics.tile_demount_count.get("#10", 0) + 1
                )
            _j_op(
                state,
                "P3_CARTE",
                "#10",
                "rangement_arbitre",
                "MATAMATA_ABSORBE_PERCEE",
                col=col,
                detail=f"{bp.label()},parcelle={p.rang}",
            )
        else:
            if "NO_DAMAGE" not in flags:
                _apply_percee_damage(state, ms, mt, p.rang, col=col)
            _j_op(
                state,
                "P1_COEUR",
                "COMBAT_0_2B",
                "rangement_arbitre",
                "PERCEE",
                col=col,
                detail=f"{bp.label()},parcelle={p.rang},force={force},defense={defense}",
            )

    # #26 : la machine est remise droite après son Combat
    if "PAS_INVERSES" in flags:
        flags.discard("PAS_INVERSES")

    # Retour immédiat (0.1A) : si le secteur n'est pas rasé, le jeton retourne au sac
    if not ray.est_rase:
        mach.track_col = 0
        state.bag.append(bp)
    elif mach.track_col > 0:
        mach.track_col = 0
        mach.jeton_boite = True
    _assert_inv(state, invariant_hook, f"3B.combat.{col}")
    return None


# --- Étape 4 : Clôture ordinaire & Dernière Accalmie ---


def candidat_list_accalmie_actions(
    state: GameState, seat: int
) -> tuple[Action, ...]:
    """Actions légales d'Accalmie ordinaire (<= 1 action/siège, pions debout uniquement)."""
    cfg = state.config
    actions: list[Action] = [("PASSER",)]
    # 1) S'infiltrer (0.4A) : propre secteur uniquement, parcelle boisée portant >= 1 machine
    if not state.infiltre_in_bag[seat] and not state.rayons[seat].est_rase:
        ray = state.rayons[seat]
        m_pos = {
            m.pos
            for m in (ray.abatteuse, ray.bulldozer)
            if not m.retiree
        }
        for p in ray.parcelles:
            if p.est_boisee and seat in p.defenseurs and p.rang in m_pos:
                actions.append(("INFILTRER", seat, p.rang))

    # 2) Enraciner un Gardien ou Nid En jeu dont on est le Protecteur
    for tid in cfg.active_tiles:
        td = CATALOG_30_TILES[tid]
        ts = state.tiles[tid]
        if ts.status != STATUS_ACTIF or ts.in_bag:
            continue
        if td.famille not in (FAMILLE_GARDIEN, FAMILLE_NID):
            continue
        prot, vois = cfg.tile_lien_seats(tid)
        if seat != prot:
            continue
        if seat in ts.occupants:
            actions.append(("ENRACINER", tid, "TUILE", 0, 0))
        for r_s in (prot, vois):
            for p in state.rayons[r_s].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    actions.append(("ENRACINER", tid, "FORET", r_s, p.rang))

    # 3) Tendre un Piège (0.4A, Fiche Reptiles uniquement) : pion Reptiles debout en forêt
    if cfg.peuples[seat] == PEUPLE_REPTILES:
        src_parcels: list[tuple[int, int]] = []
        dst_no_trap: list[tuple[int, int]] = []
        existing_traps: list[tuple[int, int]] = []
        for rs in cfg.universal_seats:
            for p in state.rayons[rs].parcelles:
                if not p.est_boisee:
                    continue
                if seat in p.defenseurs:
                    src_parcels.append((rs, p.rang))
                if p.piege:
                    existing_traps.append((rs, p.rang))
                else:
                    dst_no_trap.append((rs, p.rang))
        for sr_s, sr_p in src_parcels:
            if state.reserve_pieges > 0:
                for dr_s, dr_p in dst_no_trap:
                    actions.append(
                        ("TENDRE_PIEGE", sr_s, sr_p, "RESERVE", dr_s, dr_p)
                    )
            for fr_s, fr_p in existing_traps:
                for dr_s, dr_p in dst_no_trap:
                    actions.append(
                        ("TENDRE_PIEGE", sr_s, sr_p, (fr_s, fr_p), dr_s, dr_p)
                    )

    return tuple(actions)


def candidat_list_last_accalmie_enraciner(
    state: GameState, seat: int
) -> tuple[Action, ...]:
    """Actions légales d'Enracinement en Dernière Accalmie (pions debout distincts, jamais couchés)."""
    cfg = state.config
    actions: list[Action] = [("PASSER",)]
    for tid in cfg.active_tiles:
        td = CATALOG_30_TILES[tid]
        ts = state.tiles[tid]
        if ts.status != STATUS_ACTIF or ts.in_bag:
            continue
        if td.famille not in (FAMILLE_GARDIEN, FAMILLE_NID):
            continue
        prot, vois = cfg.tile_lien_seats(tid)
        if seat != prot:
            continue
        if seat in ts.occupants:
            actions.append(("ENRACINER", tid, "TUILE", 0, 0))
        for r_s in (prot, vois):
            for p in state.rayons[r_s].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    actions.append(("ENRACINER", tid, "FORET", r_s, p.rang))
    return tuple(actions)


def _apply_accalmie_action_candidat(
    state: GameState, seat: int, act: Action, *, motif: str
) -> None:
    if act[0] == "PASSER":
        return
    if act[0] == "INFILTRER":
        r_s, p_rang = int(act[1]), int(act[2])
        p = state.rayons[r_s].parcel(p_rang)
        p.defenseurs.remove(seat)
        state.infiltre_in_bag[seat] = True
        state.bag.append(infiltre_piece(state.config.peuples[seat]))
        _j_op(
            state,
            "P1_COEUR",
            "INFILTRER_0_4A",
            "rituel_joueur",
            "INFILTRATION",
            detail=f"seat={seat},parcelle={p_rang}",
        )
        return
    if act[0] == "ENRACINER":
        tid = str(act[1])
        src_kind = str(act[2])
        if src_kind == "TUILE":
            state.tiles[tid].occupants.remove(seat)
        else:
            src_r, src_p = int(act[3]), int(act[4])
            state.rayons[src_r].parcel(src_p).defenseurs.remove(seat)
        state.hands[seat] += 1
        ts = state.tiles[tid]
        ts.status = STATUS_EN_REPOUSSE
        if tid == "#01":
            state.caiman_pos = None
        elif tid == "#09" and state.candidat_anaconda_machine is not None:
            am = state.candidat_anaconda_machine
            state.candidat_anaconda_machine = None
            state.candidat_machine_flags.get(am, set()).discard("NO_AVANCE")
        elif tid == "#10":
            state.candidat_matamata_pos = None
        if ts.occupants:
            for owner in ts.occupants:
                state.hands[owner] += 1
            ts.occupants.clear()
        if ts.nid_pos is not None:
            nr, np = ts.nid_pos
            state.rayons[nr].parcel(np).nid_id = None
            ts.nid_pos = None
        if not state._fast_sim and state.config.track_metrics:
            state.record_tile_rooted(tid, reason=motif)
        _j_op(
            state,
            "P1_COEUR",
            "ACCALMIE",
            "rituel_joueur",
            "ENRACINEMENT",
            detail=f"seat={seat},tile={tid},motif={motif}",
        )
        return
    if act[0] == "TENDRE_PIEGE":
        src_r, src_p = int(act[1]), int(act[2])
        src = act[3]
        dst_r, dst_p = int(act[4]), int(act[5])
        state.rayons[src_r].parcel(src_p).defenseurs.remove(seat)
        state.hands[seat] += 1
        if src == "RESERVE":
            state.reserve_pieges -= 1
            state.rayons[dst_r].parcel(dst_p).piege = True
            _j_op(
                state,
                "P2_FICHE",
                PEUPLE_REPTILES,
                "rituel_joueur",
                "TENDRE_PIEGE_RESERVE",
                detail=f"dst=({dst_r},{dst_p})",
            )
        else:
            fr_r, fr_p = int(src[0]), int(src[1])
            state.rayons[fr_r].parcel(fr_p).piege = False
            state.rayons[dst_r].parcel(dst_p).piege = True
            _j_op(
                state,
                "P2_FICHE",
                PEUPLE_REPTILES,
                "rituel_joueur",
                "TENDRE_PIEGE_DEPLACER",
                detail=f"from=({fr_r},{fr_p}),dst=({dst_r},{dst_p})",
            )
        return
    raise ValueError(f"Action d'Accalmie candidat inconnue : {act!r}")


def _build_ready_tiles(state: GameState) -> tuple[str, ...]:
    out: list[str] = []
    for tid in state.config.active_tiles:
        ts = state.tiles[tid]
        if (
            ts.status == STATUS_A_CONSTRUIRE
            and (len(ts.occupants) + (1 if ts.tambour else 0)) == 2
        ):
            out.append(tid)
    return tuple(sorted(out, key=lambda t: int(t[1:])))


def _return_builders(state: GameState, tid: str) -> None:
    ts = state.tiles[tid]
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True


def _compute_and_apply_final_decompte(
    state: GameState,
    cur: TurnCursor,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult:
    cfg = state.config
    # Symboles de Repousse : +1 Gardien/Rêve Enraciné, +2 Nid Enraciné + bonus de cartes (#07, #25)
    sym_g, sym_r, sym_n = cfg.repousse_symbols
    n_rooted = 0
    total_syms = state.candidat_decompte_bonus
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        if ts.status == STATUS_EN_REPOUSSE:
            n_rooted += 1
            fam = CATALOG_30_TILES[tid].famille
            if fam == FAMILLE_GARDIEN:
                total_syms += sym_g
            elif fam == FAMILLE_REVE:
                total_syms += sym_r
            elif fam == FAMILLE_NID:
                total_syms += sym_n

    # Convertit autant de Souches survivantes en Arbres debout (ordre canonique)
    rem_repousse = total_syms
    conversions_effectives = 0
    for r_s in cfg.universal_seats:
        if rem_repousse <= 0:
            break
        for p in state.rayons[r_s].parcelles:
            if rem_repousse <= 0:
                break
            if p.souches > 0:
                conv = min(p.souches, rem_repousse)
                p.souches -= conv
                p.arbres_debout += conv
                conversions_effectives += conv
                rem_repousse -= conv

    score_final = state.total_arbres()
    souches_fin = state.total_souches()
    min_arbres = min(r.total_arbres() for r in state.rayons)
    ratio = score_final / cfg.total_initial_palets if cfg.total_initial_palets else 0.0
    outcome = cur.cand_stop_outcome or OUTCOME_DECOMPTE_FINAL
    res = GameResult(
        outcome=outcome,
        tour_fin=state.tour,
        score_final=score_final,
        arbres_debout=score_final,
        souches=souches_fin,
        palets_retires=state.palets_retires,
        min_arbres_par_rayon=min_arbres,
        symboles=total_syms,
        conversions_effectives=conversions_effectives,
        symboles_excedentaires=max(0, total_syms - conversions_effectives),
        ratio_score=ratio,
    )
    state.result = res
    if outcome != OUTCOME_DECOMPTE_FINAL:
        state.triomphe_snapshot = res
        state.potential_repousse_score_at_triomphe = score_final
        state.ray_trees_at_triomphe = tuple(r.total_arbres() for r in state.rayons)
        state.ray_razed_at_triomphe = tuple(r.est_rase for r in state.rayons)
        if not state._fast_sim and cfg.track_metrics:
            state.metrics_at_triomphe = state.metrics.clone()
            state.clause_counters_at_triomphe = dict(state.clause_counters)
    _j_summary(state, "ARRET_OFFICIEL", motif=outcome)
    _assert_inv(state, invariant_hook, "4.decompte")
    state.turn_cursor = None
    return res


def _candidat_menage(state: GameState) -> None:
    """Clôture 4.4 : retour en main des pions debout (les couchés restent couchés !)."""
    for s in range(state.config.n_players):
        for p in state.rayons[s].parcelles:
            for owner in p.defenseurs:
                state.hands[owner] += 1
            p.defenseurs.clear()
            if p.duel:
                p.duel = False
                state.duel_en_reserve = True
    for ts in state.tiles.values():
        for owner in ts.occupants:
            state.hands[owner] += 1
        ts.occupants.clear()
        if ts.tambour:
            ts.tambour = False
            state.tambour_en_reserve = True
    if state.patron_ray is not None:
        state.patron_ray = None
        state.bag.append(PATRON_PIECE)
    if state.candidat_anaconda_machine is not None:
        state.candidat_anaconda_machine = None
        _j_op(state, "P3_CARTE", "#09", "rangement_arbitre", "ANACONDA_RETOUR_MENAGE")
    state.candidat_machine_flags.clear()
    state.candidat_parcel_bonus.clear()
    # Retourne sur sa face sombre la case Tactique claire la plus à droite
    for i in range(TRACK_LEN - 1, -1, -1):
        if not state.col_sombre[i]:
            state.col_sombre[i] = True
            break
    _j_summary(state, "FIN_TOUR")
    state.tour += 1
    state.etape = "1_ECOUTE"
    state.wave = 0
    state.paravents_ouverts = False


# --- Machine à états TurnCursor du châssis candidat ---


def candidat_init_turn_cursor(state: GameState, stage: str = "TURN_START") -> None:
    state.turn_cursor = TurnCursor(stage=stage)


def candidat_advance_until_decision(
    state: GameState,
    scenario: GameScenario | None = None,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
    stop_at_stage: str | None = None,
    stop_after_turn: bool = False,
    assaut_hook: Callable[[GameState, int, int, str], DecisionRequest | None]
    | None = None,
) -> DecisionRequest | None:
    cfg = state.config
    if state.result is not None:
        state.turn_cursor = None
        return None
    if state.turn_cursor is None:
        state.turn_cursor = TurnCursor(stage="TURN_START")

    start_tour = state.tour
    while state.result is None:
        cur = state.turn_cursor
        assert cur is not None
        if cur.pending_decision is not None:
            return cur.pending_decision
        st = cur.stage
        if stop_at_stage is not None and st == stop_at_stage:
            return None

        if st == "TURN_START":
            if stop_after_turn and state.tour > start_tour:
                return None
            if scenario is None:
                return None
            candidat_run_ecoute(state, scenario, invariant_hook=invariant_hook)
            # Effets d'Écoute (01 -> 30)
            cur.stage = "CAND_STEP1_EFFECTS"
            cur.cand_effect_queue = get_registered_effects(ETIQ_ECOUTE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            continue

        if st == "CAND_STEP1_EFFECTS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                cur.stage = "CAND_STEP2_INIT"
                continue
            issued = _run_effect_step(state, cur, ETIQ_ECOUTE)
            if issued is not None:
                return issued
            continue

        if st == "CAND_STEP2_INIT":
            state.etape = "2_POSE"
            state.wave = 1
            cur.stage = "CAND_STEP2_V1"
            cur.w1_seats = tuple(
                s for s in cfg.universal_seats if state.wave1_available[s]
            )
            cur.w1_idx = 0
            cur.w1_subs = ()
            cur.w1_has_choice = False
            continue

        if st == "CAND_STEP2_V1":
            if cur.w1_idx < len(cur.w1_seats):
                s = cur.w1_seats[cur.w1_idx]
                legal = candidat_list_legal_wave_actions(state, s, wave=1)
                if len(legal) <= 1:
                    cur.w1_subs = _dict_put(
                        cur.w1_subs, s, legal[0] if legal else ("PASSER",)
                    )
                    cur.w1_idx += 1
                    continue
                cur.w1_has_choice = True
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE1",
                        etape="2_POSE",
                        context="CAND_VAGUE1",
                        moment="VAGUE1",
                        options=legal,
                        wave=1,
                    ),
                )
            _apply_wave_submissions_candidat(state, dict(cur.w1_subs), wave=1)
            if cur.w1_has_choice and not state._fast_sim and cfg.track_metrics:
                state.add_bga_simul_pause(1, 1)
            cur.stage = "CAND_STEP2_V2_INIT"
            continue

        if st == "CAND_STEP2_V2_INIT":
            state.wave = 2
            cur.stage = "CAND_STEP2_V2"
            cur.w2_active_seats = tuple(
                s for s in cfg.universal_seats if state.wave2_available[s]
            )
            cur.w2_idx = 0
            cur.w2_subs = ()
            cur.w2_locked = ()
            cur.w2_legal = ()
            cur.w2_awaiting_lock = False
            cur.w2_has_choice = False
            cur.ois_confirm_pending = False
            continue

        if st == "CAND_STEP2_V2":
            if cur.w2_awaiting_lock:
                s = cur.w2_active_seats[cur.w2_idx]
                chosen = dict(cur.w2_subs)[s]
                legal = dict(cur.w2_legal)[s]
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE2_LOCK",
                        etape="2_POSE",
                        context="CAND_VAGUE2_LOCK",
                        moment="VAGUE2_LOCK",
                        options=legal,
                        wave=2,
                        own_wave2_chosen=chosen,
                    ),
                )
            if cur.w2_idx < len(cur.w2_active_seats):
                s = cur.w2_active_seats[cur.w2_idx]
                legal = candidat_list_legal_wave_actions(state, s, wave=2)
                cur.w2_legal = _dict_put(cur.w2_legal, s, legal)
                if len(legal) <= 1:
                    cur.w2_subs = _dict_put(
                        cur.w2_subs, s, legal[0] if legal else ("PASSER",)
                    )
                    cur.w2_locked = _dict_put(cur.w2_locked, s, True)
                    cur.w2_idx += 1
                    continue
                cur.w2_has_choice = True
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE2",
                        etape="2_POSE",
                        context="CAND_VAGUE2",
                        moment="VAGUE2",
                        options=legal,
                        wave=2,
                    ),
                )
            # Pré-choix du dé des Oiseaux dès la 2e vague
            o_seat = cfg.seat_of(PEUPLE_OISEAUX)
            if (
                o_seat is not None
                and state.seat_draws[o_seat].drawn_piece is not None
                and len(state.seat_draws[o_seat].dice) == 2
                and state.seat_draws[o_seat].kept_die == 0
            ):
                sd_o = state.seat_draws[o_seat]
                assert sd_o.drawn_piece is not None
                cur.stage = "CAND_STEP2_OIS_PRE"
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=o_seat,
                        kind="OISEAUX_DIE",
                        etape="2_POSE",
                        context="CAND_OISEAUX_DIE_V2",
                        moment="OISEAUX_DIE",
                        options=(0, 1),
                        wave=2,
                        tentative_wave2=cur.w2_subs,
                        wave2_locked_seats=tuple(
                            s for s, lk in cur.w2_locked if lk
                        ),
                        piece=sd_o.drawn_piece,
                        dice=sd_o.dice,
                    ),
                )
            cur.stage = "CAND_STEP2_CONFIRM_INIT"
            continue

        if st == "CAND_STEP2_OIS_PRE":
            cur.stage = "CAND_STEP2_CONFIRM_INIT"
            continue

        if st == "CAND_STEP2_CONFIRM_INIT":
            locked_map = dict(cur.w2_locked)
            refl = tuple(
                s for s in cur.w2_active_seats if not locked_map.get(s, True)
            )
            cur.refl_seats = refl
            cur.refl_idx = 0
            cur.w2_final_subs = cur.w2_subs
            cur.stage = "CAND_STEP2_CONFIRM" if refl else "CAND_STEP2_FINISH"
            continue

        if st == "CAND_STEP2_CONFIRM":
            if cur.refl_idx < len(cur.refl_seats):
                s = cur.refl_seats[cur.refl_idx]
                legal = dict(cur.w2_legal)[s]
                locked_seats = tuple(
                    k for k, lk in cur.w2_locked if lk
                )
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE2_CONFIRM",
                        etape="2_POSE",
                        context="CAND_VAGUE2_CONFIRM",
                        moment="VAGUE2_CONFIRM",
                        options=legal,
                        wave=2,
                        tentative_wave2=cur.w2_subs,
                        wave2_locked_seats=locked_seats,
                    ),
                )
            # Ajustement éventuel du dé des Oiseaux si posé En réflexion
            o_seat = cfg.seat_of(PEUPLE_OISEAUX)
            if (
                o_seat is not None
                and o_seat in cur.refl_seats
                and state.seat_draws[o_seat].drawn_piece is not None
                and len(state.seat_draws[o_seat].dice) == 2
                and not cur.ois_confirm_pending
            ):
                sd_o = state.seat_draws[o_seat]
                assert sd_o.drawn_piece is not None
                cur.ois_confirm_pending = True
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=o_seat,
                        kind="OISEAUX_DIE",
                        etape="2_POSE",
                        context="CAND_OISEAUX_DIE_CONFIRM",
                        moment="OISEAUX_DIE_CONFIRM",
                        options=(0, 1),
                        wave=2,
                        tentative_wave2=cur.w2_final_subs,
                        piece=sd_o.drawn_piece,
                        dice=sd_o.dice,
                    ),
                )
            cur.stage = "CAND_STEP2_FINISH"
            continue

        if st == "CAND_STEP2_FINISH":
            _apply_wave_submissions_candidat(state, dict(cur.w2_final_subs), wave=2)
            _assert_inv(state, invariant_hook, "2")
            cur.stage = "CAND_STEP3_OUVERTURE"
            continue

        if st == "CAND_STEP3_OUVERTURE":
            _candidat_ouverture(state)
            cur.stage = "CAND_STEP3_OUVERTURE_EFFECTS"
            cur.cand_effect_queue = get_registered_effects(ETIQ_OUVERTURE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            continue

        if st == "CAND_STEP3_OUVERTURE_EFFECTS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                cur.stage = "CAND_STEP3_ASSAUT"
                cur.assaut_col = 1
                cur.assaut_sub = "T1"
                cur.assaut_remaining = ()
                cur.assaut_machine_idx = 0
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                continue
            issued = _run_effect_step(state, cur, ETIQ_OUVERTURE)
            if issued is not None:
                return issued
            continue

        if st == "CAND_STEP3_ASSAUT":
            if cur.assaut_col > TRACK_LEN:
                _assert_inv(state, invariant_hook, "3.assaut")
                cur.stage = "CAND_STEP4_CHECK_STOP"
                continue
            col = cur.assaut_col
            if cur.assaut_sub == "T1":
                _step3_reve_col(state, col, invariant_hook=invariant_hook)
                cur.assaut_sub = "T2_INIT"
                continue
            if cur.assaut_sub == "T2_INIT":
                cur.assaut_remaining = _collect_machines_on_col(state, col)
                cur.assaut_machine_idx = 0
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                cur.assaut_sub = "T2_MACHINE"
                continue
            if cur.assaut_sub == "T2_MACHINE":
                if cur.assaut_machine_idx >= len(cur.assaut_remaining):
                    cur.assaut_col = col + 1
                    cur.assaut_sub = "T1"
                    cur.assaut_remaining = ()
                    cur.assaut_machine_idx = 0
                    cur.assaut_pending_handled = False
                    cur.assaut_pending_choice = None
                    continue
                ms, mt = cur.assaut_remaining[cur.assaut_machine_idx]
                if assaut_hook is not None and not cur.assaut_pending_handled:
                    hook_req = assaut_hook(state, col, ms, mt)
                    if hook_req is not None:
                        if not (0 <= hook_req.seat < cfg.n_players) or not hook_req.options:
                            raise ValueError(
                                f"Demande d'Assaut invalide : {hook_req!r}"
                            )
                        stamped = _issue_cand_req(
                            state,
                            cur,
                            dataclass_replace(
                                hook_req,
                                kind="ASSAUT_CHOICE",
                                col=col,
                            ),
                        )
                        if len(stamped.options) >= 2:
                            state.record_assaut_pause(
                                stamped.request_id,
                                stamped.seat,
                                stamped.context,
                                len(stamped.options),
                            )
                        return stamped
                req = _step3_process_machine_until_pause(
                    state, cur, col, ms, mt, invariant_hook=invariant_hook
                )
                if req is not None:
                    return req
                cur.assaut_machine_idx += 1
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                continue
            raise RuntimeError(f"Sous-étape 3 Assaut candidat inconnue : {cur.assaut_sub!r}")

        if st == "CAND_STEP4_CHECK_STOP":
            stopped, outcome, _motif = _central_check_stop(state)
            if stopped:
                if (
                    cfg.continue_after_triomphe
                    and not state.candidat_suppress_central_stop
                    and not all(state.col_sombre)
                ):
                    proj = state.clone()
                    proj.candidat_suppress_central_stop = True
                    proj.turn_cursor = TurnCursor(
                        stage="CAND_STEP4_ACCALMIE_INIT",
                        next_request_id=cur.next_request_id,
                    )
                    state.candidat_pending_projection = proj
                cur.cand_stop_outcome = outcome
                cur.stage = "CAND_STEP4_DERNIERE_ACCALMIE_INIT"
                continue
            if all(state.col_sombre):
                cur.cand_stop_outcome = OUTCOME_DECOMPTE_FINAL
                cur.stage = "CAND_STEP4_DERNIERE_ACCALMIE_INIT"
                continue
            cur.stage = "CAND_STEP4_ACCALMIE_INIT"
            continue

        if st == "CAND_STEP4_ACCALMIE_INIT":
            state.etape = "4_CLOTURE"
            cur.cand_acc_seats = cfg.universal_seats
            cur.cand_acc_idx = 0
            cur.cand_acc_subs = ()
            cur.stage = "CAND_STEP4_ACCALMIE"
            continue

        if st == "CAND_STEP4_ACCALMIE":
            if cur.cand_acc_idx < len(cur.cand_acc_seats):
                s = cur.cand_acc_seats[cur.cand_acc_idx]
                legal = candidat_list_accalmie_actions(state, s)
                if len(legal) <= 1:
                    cur.cand_acc_subs = _dict_put(
                        cur.cand_acc_subs, s, legal[0] if legal else ("PASSER",)
                    )
                    cur.cand_acc_idx += 1
                    continue
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="CONCERTATION_ACCALMIE",
                        etape="4_CLOTURE",
                        context="CAND_ACCALMIE",
                        moment="ACCALMIE",
                        options=legal,
                    ),
                )
            for s in cfg.universal_seats:
                act = dict(cur.cand_acc_subs).get(s)
                if act is not None and act[0] != "PASSER":
                    _apply_accalmie_action_candidat(state, s, act, motif="accalmie")
            cur.stage = "CAND_STEP4_CONSTRUCTIONS_INIT"
            continue

        if st == "CAND_STEP4_CONSTRUCTIONS_INIT":
            cur.cand_build_queue = _build_ready_tiles(state)
            cur.cand_build_idx = 0
            cur.stage = "CAND_STEP4_CONSTRUCTIONS"
            continue

        if st == "CAND_STEP4_CONSTRUCTIONS":
            if cur.cand_build_idx >= len(cur.cand_build_queue):
                cur.stage = "CAND_STEP4_EFFETS_CLOTURE_INIT"
                continue
            tid = cur.cand_build_queue[cur.cand_build_idx]
            ts = state.tiles[tid]
            td = CATALOG_30_TILES[tid]
            if ts.status != STATUS_A_CONSTRUIRE or (
                len(ts.occupants) + (1 if ts.tambour else 0)
            ) != 2:
                cur.cand_build_idx += 1
                continue
            if td.famille == FAMILLE_GARDIEN:
                ts.status = STATUS_ACTIF
                _return_builders(state, tid)
                if not state._fast_sim and cfg.track_metrics:
                    state.record_tile_built(tid)
                cur.cand_build_idx += 1
                continue
            if td.famille == FAMILLE_REVE:
                occupied_cols = {
                    other.reve_col
                    for oid, other in state.tiles.items()
                    if CATALOG_30_TILES[oid].famille == FAMILLE_REVE
                    and other.status == STATUS_ACTIF
                }
                col_r = next(
                    (c for c in range(TRACK_LEN, 0, -1) if c not in occupied_cols),
                    None,
                )
                if col_r is not None:
                    ts.status = STATUS_ACTIF
                    ts.reve_col = col_r
                    if not state._fast_sim and cfg.track_metrics:
                        state.record_tile_built(tid)
                _return_builders(state, tid)
                cur.cand_build_idx += 1
                continue
            # FAMILLE_NID : Insectes (Protecteur) choisit une parcelle boisée sans Nid de ce lien
            prot, vois = cfg.tile_lien_seats(tid)
            opts: list[Action] = []
            for r_s in (prot, vois):
                for p in state.rayons[r_s].parcelles:
                    if p.est_boisee and p.nid_id is None:
                        opts.append(("PARCELLE", r_s, p.rang))
            if not opts:
                _return_builders(state, tid)
                cur.cand_build_idx += 1
                continue
            if len(opts) == 1:
                _, nr, np = opts[0]
                ts.status = STATUS_ACTIF
                ts.nid_pos = (nr, np)
                state.rayons[nr].parcel(np).nid_id = tid
                _return_builders(state, tid)
                if not state._fast_sim and cfg.track_metrics:
                    state.record_tile_built(tid)
                cur.cand_build_idx += 1
                continue
            return _issue_cand_req(
                state,
                cur,
                DecisionRequest(
                    request_id=0,
                    seat=prot,
                    kind="CONCERTATION_OPTION",
                    etape="4_CLOTURE",
                    context="CAND_PLACEMENT_NID",
                    tile_id=tid,
                    moment="CONSTRUCTION_NID",
                    options=tuple(opts),
                ),
            )

        if st == "CAND_STEP4_EFFETS_CLOTURE_INIT":
            cur.cand_effect_queue = get_registered_effects(ETIQ_CLOTURE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            cur.stage = "CAND_STEP4_EFFETS_CLOTURE"
            continue

        if st == "CAND_STEP4_EFFETS_CLOTURE":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                cur.stage = "CAND_STEP4_MENAGE"
                continue
            issued = _run_effect_step(state, cur, ETIQ_CLOTURE)
            if issued is not None:
                return issued
            continue

        if st == "CAND_STEP4_MENAGE":
            _candidat_menage(state)
            _assert_inv(state, invariant_hook, "4.menage")
            state.turn_cursor = TurnCursor(
                stage="TURN_START", next_request_id=cur.next_request_id
            )
            if stop_after_turn:
                return None
            continue

        if st == "CAND_STEP4_DERNIERE_ACCALMIE_INIT":
            state.etape = "4_DERNIERE_ACCALMIE"
            cur.cand_last_acc_seats = cfg.universal_seats
            cur.cand_last_acc_idx = 0
            cur.stage = "CAND_STEP4_DERNIERE_ACCALMIE"
            continue

        if st == "CAND_STEP4_DERNIERE_ACCALMIE":
            if cur.cand_last_acc_idx < len(cur.cand_last_acc_seats):
                s = cur.cand_last_acc_seats[cur.cand_last_acc_idx]
                legal = candidat_list_last_accalmie_enraciner(state, s)
                if len(legal) <= 1:
                    cur.cand_last_acc_idx += 1
                    continue
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="CONCERTATION_ACCALMIE",
                        etape="4_DERNIERE_ACCALMIE",
                        context="CAND_DERNIERE_ACCALMIE",
                        moment="DERNIERE_ACCALMIE",
                        options=legal,
                    ),
                )
            state.candidat_decompte_bonus = 0
            cur.cand_effect_queue = get_registered_effects(ETIQ_DECOMPTE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            cur.stage = "CAND_STEP4_DECOMPTE_EFFECTS"
            continue

        if st == "CAND_STEP4_DECOMPTE_EFFECTS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                _compute_and_apply_final_decompte(
                    state, cur, invariant_hook=invariant_hook
                )
                return None
            issued = _run_effect_step(state, cur, ETIQ_DECOMPTE)
            if issued is not None:
                return issued
            continue

        raise RuntimeError(f"Étape TurnCursor candidat inconnue : {st!r}")

    state.turn_cursor = None
    return None


def candidat_apply_decision(
    state: GameState,
    choice: Any,
    *,
    actor_seat: int | None = None,
    request_id: int | None = None,
) -> None:
    cur = state.turn_cursor
    if cur is None or cur.pending_decision is None:
        raise RuntimeError("Aucune demande de décision active sur state.turn_cursor.")
    req = cur.pending_decision
    if actor_seat is not None and actor_seat != req.seat:
        raise ValueError(
            f"Siège décideur invalide : reçu {actor_seat}, attendu {req.seat}"
        )
    if request_id is not None and request_id != req.request_id:
        raise ValueError(
            f"Identifiant de requête invalide : reçu {request_id}, attendu {req.request_id}"
        )
    kind = req.kind
    _j_dec(
        state,
        req,
        choice,
        fenetre_simultanee=kind in ("WAVE1", "WAVE2", "WAVE2_LOCK", "WAVE2_CONFIRM", "OISEAUX_DIE")
        or req.context == "CAND_ACCALMIE",
    )

    if kind == "WAVE1":
        if choice not in req.options:
            raise ValueError(f"Action V1 illégale : {choice!r}")
        cur.w1_subs = _dict_put(cur.w1_subs, req.seat, choice)
        cur.w1_idx += 1
        cur.pending_decision = None
        return
    if kind == "WAVE2":
        if choice not in req.options:
            raise ValueError(f"Action V2 illégale : {choice!r}")
        cur.w2_subs = _dict_put(cur.w2_subs, req.seat, choice)
        if state.config.wave2_confirm_pass and len(req.options) > 1:
            cur.w2_awaiting_lock = True
        else:
            cur.w2_locked = _dict_put(cur.w2_locked, req.seat, True)
            cur.w2_idx += 1
        cur.pending_decision = None
        return
    if kind == "WAVE2_LOCK":
        if not isinstance(choice, bool):
            raise ValueError(f"Verrouillage V2 invalide : {choice!r}")
        cur.w2_locked = _dict_put(cur.w2_locked, req.seat, bool(choice))
        cur.w2_awaiting_lock = False
        cur.w2_idx += 1
        cur.pending_decision = None
        return
    if kind == "WAVE2_CONFIRM":
        if choice not in req.options:
            raise ValueError(f"Confirmation V2 illégale : {choice!r}")
        cur.w2_final_subs = _dict_put(cur.w2_final_subs, req.seat, choice)
        cur.refl_idx += 1
        cur.pending_decision = None
        return
    if kind == "OISEAUX_DIE":
        if choice not in (0, 1):
            raise ValueError(f"Index de dé Oiseaux invalide : {choice!r}")
        sd_o = state.seat_draws[req.seat]
        idx = int(choice)
        sd_o.kept_die = sd_o.dice[idx]
        sd_o.discarded_die = sd_o.dice[1 - idx]
        cur.pending_decision = None
        return
    if kind == "ASSAUT_CHOICE":
        if choice not in req.options:
            raise ValueError(f"Choix d'Assaut illégal : {choice!r}")
        cur.assaut_pending_handled = True
        cur.assaut_pending_choice = choice
        cur.pending_decision = None
        return
    if kind == "CONCERTATION_ACCALMIE":
        if choice not in req.options:
            raise ValueError(f"Action d'Accalmie illégale : {choice!r}")
        if cur.stage == "CAND_STEP4_ACCALMIE":
            cur.cand_acc_subs = _dict_put(cur.cand_acc_subs, req.seat, choice)
            cur.cand_acc_idx += 1
        elif cur.stage == "CAND_STEP4_DERNIERE_ACCALMIE":
            if choice[0] == "PASSER":
                cur.cand_last_acc_idx += 1
            else:
                _apply_accalmie_action_candidat(
                    state, req.seat, choice, motif="dernier"
                )
        else:
            raise RuntimeError(f"Étape Accalmie inattendue : {cur.stage!r}")
        cur.pending_decision = None
        return
    if kind == "CONCERTATION_OPTION":
        if choice not in req.options:
            raise ValueError(f"Option illégale : {choice!r}")
        if req.context == "CAND_PLACEMENT_NID":
            _, nr, np = choice
            tid = req.tile_id
            ts = state.tiles[tid]
            ts.status = STATUS_ACTIF
            ts.nid_pos = (int(nr), int(np))
            state.rayons[int(nr)].parcel(int(np)).nid_id = tid
            _return_builders(state, tid)
            if not state._fast_sim and state.config.track_metrics:
                state.record_tile_built(tid)
            cur.cand_build_idx += 1
        elif req.context in _EFFECT_APPLY_REGISTRY:
            prev_idx = cur.cand_effect_idx
            _EFFECT_APPLY_REGISTRY[req.context](state, req, choice)
            if cur.cand_effect_idx == prev_idx and not cur.cand_effect_sub:
                cur.cand_effect_idx += 1
        cur.pending_decision = None
        return
    raise ValueError(f"Type de décision candidat inconnu : {kind!r}")


def candidat_audit_invariants(state: GameState) -> list[str]:
    """Alias pratique vers `audit_invariants` pour le châssis candidat."""
    return audit_invariants(state)
