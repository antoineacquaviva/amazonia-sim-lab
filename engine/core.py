"""Moteur v1.0-rc1 consolidé S1 en 5 étapes (Assaut 4.B 100 % automatique sans agent)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from dataclasses import replace as dataclass_replace
from typing import Any, Protocol

from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    PEUPLES_ANIMAUX,
    PEUPLES_ONIRIQUES,
    UNIVERSAL_RANK,
)
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.regles import (
    build_triomphe_result,
    check_triomphe_outcome,
    compute_advance_dest,
    compute_final_scoring,
    compute_recul_dest,
    evaluate_combat,
    max_col_oubli_reve,
    next_wooded_toward_border,
    next_wooded_toward_heart,
    tile_auto_roots_clairiere_on_eclosion,
    tile_caps_avance_to_one,
    tile_etouffes_oiseaux_discarded_die,
    tile_glides_per_defender,
    tile_keeps_one_defender_on_parade,
    tile_keeps_one_insect_on_parade,
    tile_protects_souches_on_percee,
    tile_recoils_after_combat,
    tile_recoils_on_parade_only,
)
from engine.rng import (
    BOTO_BAG_PIECE,
    CANONICAL_21_BAG_PIECES,
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_TYPES,
    PATRON_PIECE,
    PIECE_KIND_INFILTRE,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    BagPiece,
    GameScenario,
    infiltre_piece,
    machine_piece,
)
from engine.state import (
    OUTCOME_TRIOMPHE_EVEIL,
    RULESET_PROFILE_CANDIDAT,
    RULESET_PROFILE_RC,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    ConcertationCursor,
    DecisionRequest,
    FinsState,
    GameMetrics,
    GameResult,
    GameState,
    MachineState,
    ParcelState,
    PlayerObservation,
    RayonState,
    SeatDrawState,
    TileState,
    TurnCursor,
    audit_invariants,
    config_de_simulation,
)

Action = tuple[Any, ...]


@dataclass(frozen=True, slots=True)
class ConcertationDecision:
    """Décision interactive non forcée exposée par le stepper de Concertation."""

    seat: int
    callback_kind: str  # "ORDER" | "OPTION" | "ACCALMIE"
    context: str
    tile_id: str
    choices: tuple[Any, ...]
    order_items: tuple[str, ...] = ()


class Agent(Protocol):
    """Interface stricte d'un agent v1.0-rc1 : ne reçoit jamais GameState ni GameScenario."""

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action: ...

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int: ...

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]: ...

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action: ...

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action: ...


def _default_invariant_hook(label: str, state: GameState) -> None:
    errs = audit_invariants(state)
    if errs:
        raise AssertionError(f"Invariant violé ({label}) : {errs}")


def _assert_invariants(
    state: GameState, hook: Callable[[str, GameState], None] | None, label: str
) -> None:
    if hook is not None:
        hook(label, state)


# --- Verbes fondamentaux & procédure parcelle vide (§1.4) ---


def reculer_machine(state: GameState, seat: int, mtype: str) -> bool:
    """Recule une machine vers la parcelle boisée non couverte inférieure la plus proche."""
    ray = state.rayons[seat]
    mach = ray.machine(mtype)
    if mach.retiree or mach.pos <= 0:
        return False
    dst = compute_recul_dest(ray, mach.pos)
    if dst == mach.pos:
        return False
    mach.pos = dst
    return True


def avancer_machine(state: GameState, seat: int, mtype: str, pas: int) -> int:
    """Avance une machine de `pas` parcelles boisées non couvertes sans dépasser le Dernier Rempart."""
    ray = state.rayons[seat]
    mach = ray.machine(mtype)
    if mach.retiree or mach.pos <= 0:
        return 0
    dst = compute_advance_dest(ray, mach.pos, pas)
    mach.pos = dst
    return dst


def _return_pawn_from_loc(
    state: GameState, owner: int, loc: tuple[Any, ...]
) -> None:
    """Rend un pion à la main de son propriétaire, ou ramène la Mini-Tuile active sur sa frontière."""
    for ts_lent in state.tiles.values():
        if (
            ts_lent.status == STATUS_ACTIF
            and ts_lent.lent_mini_to_seat == owner
            and not ts_lent.lent_mini_in_hand
            and ts_lent.lent_mini_loc == loc
        ):
            ts_lent.lent_mini_to_seat = None
            ts_lent.lent_mini_in_hand = False
            ts_lent.lent_mini_loc = None
            return
    state.hands[owner] += 1


def _transfer_pawn_loc(
    state: GameState,
    owner: int,
    src_loc: tuple[Any, ...],
    dst_loc: tuple[Any, ...],
    *,
    remaining_same_owner_at_src: int,
) -> None:
    """Met à jour lent_mini_loc lorsque la Mini-Tuile quitte src_loc vers dst_loc."""
    if remaining_same_owner_at_src != 0:
        return
    for ts_lent in state.tiles.values():
        if (
            ts_lent.status == STATUS_ACTIF
            and ts_lent.lent_mini_to_seat == owner
            and not ts_lent.lent_mini_in_hand
            and ts_lent.lent_mini_loc == src_loc
        ):
            ts_lent.lent_mini_loc = dst_loc
            return


def demonter_tuile(
    state: GameState, tile_id: str, *, for_rooting: bool = False
) -> None:
    """Démonte une tuile active (retour à A_CONSTRUIRE, libération de ses occupants/effets)."""
    ts = state.tiles[tile_id]
    td = CATALOG_30_TILES[tile_id]
    was_active = ts.status == STATUS_ACTIF
    if ts.occupants:
        for s in ts.occupants:
            _return_pawn_from_loc(state, s, ("TUILE", tile_id))
        ts.occupants.clear()
    ts.vigil_pawn = False
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True
    if td.famille == FAMILLE_NID and ts.nid_pos is not None:
        nr, np = ts.nid_pos
        state.rayons[nr].parcel(np).nid_id = None
        ts.nid_pos = None
    if tile_id == "#10" and ts.matamata_pos is not None:
        mr, mp = ts.matamata_pos
        state.rayons[mr].parcel(mp).matamata_couvre = False
        ts.matamata_pos = None
    if td.famille == FAMILLE_REVE:
        ts.reve_col = 0
    if tile_id == "#09" and ts.anaconda_captive_piece is not None:
        cap = ts.anaconda_captive_piece
        cs = state.config.seat_of(cap.peuple or "")
        if cs is not None:
            cm = state.machine_of(cs, cap.subtype or "")
            cm.captive_anaconda = False
            if state.rayons[cs].est_rase:
                cm.jeton_boite = True
            else:
                state.bag.append(cap)
        else:
            state.bag.append(cap)
        ts.anaconda_captive_piece = None
        if ts.anaconda_has_piege:
            state.reserve_pieges += 1
            ts.anaconda_has_piege = False
    ts.status = STATUS_A_CONSTRUIRE
    if (
        not for_rooting
        and was_active
        and not state._fast_sim
        and state.config.track_metrics
    ):
        d = state.metrics.tile_demount_count
        d[tile_id] = d.get(tile_id, 0) + 1


def enraciner_tuile(state: GameState, tile_id: str, *, reason: str = "") -> None:
    """Passe définitivement une tuile active (hors sac) à l'état EN_REPOUSSE."""
    ts = state.tiles[tile_id]
    if tile_id == "#09" and ts.anaconda_captive_piece is not None:
        state.inc_clause("anaconda_liberation_enracinement")
    demonter_tuile(state, tile_id, for_rooting=True)
    ts.status = STATUS_EN_REPOUSSE
    state.record_tile_rooted(tile_id, reason=reason)


def glisser_reve(state: GameState, tile_id: str) -> bool:
    """Glisse un Rêve actif d'1 case vers la gauche (saute les Rêves actifs ; sinon EN_REPOUSSE)."""
    ts = state.tiles[tile_id]
    if ts.status != STATUS_ACTIF or ts.reve_col <= 0:
        return False
    cur_col = ts.reve_col
    dst_col = next(
        (c for c in range(cur_col - 1, 0, -1) if state.reve_at(c) is None),
        None,
    )
    if dst_col is None:
        enraciner_tuile(state, tile_id, reason="glissement")
        return True
    ts.reve_col = dst_col
    return True


def _vider_parcelle(state: GameState, seat: int, rang: int) -> None:
    """Procédure immédiate §1.4 lorsqu'une parcelle passe à 0 palet."""
    ray = state.rayons[seat]
    p = ray.parcel(rang)
    if p.est_boisee:
        return

    # 1) Défenseurs -> main de leur propriétaire (ou Mini-Tuile active sur sa frontière)
    if p.defenseurs:
        for owner in p.defenseurs:
            _return_pawn_from_loc(state, owner, ("FORET", seat, rang))
        p.defenseurs.clear()

    # 2) Accessoires -> réserves respectives
    if p.duel:
        p.duel = False
        state.duel_en_reserve = True
    if p.piege:
        p.piege = False
        state.reserve_pieges += 1
    if p.insectes > 0:
        state.reserve_insectes += p.insectes
        p.insectes = 0

    # 3) Nid actif sur cette parcelle -> immédiatement Démonté
    if p.nid_id is not None:
        nid_tid = p.nid_id
        demonter_tuile(state, nid_tid)
        state.inc_clause("nid_demonte_vidage")

    # 4) Matamata couvrant une autre parcelle désormais seule parcelle boisée restante du rayon
    ts_mat = state.tiles.get("#10")
    if ts_mat is not None and ts_mat.status == STATUS_ACTIF and ts_mat.matamata_pos is not None:
        mr, mp = ts_mat.matamata_pos
        if mr == seat:
            wooded = [pp.rang for pp in ray.parcelles if pp.est_boisee]
            if wooded == [mp]:
                demonter_tuile(state, "#10")
                state.inc_clause("matamata_demontee_derniere_parcelle")

    # 5) ou 6) Repositionnement des machines / Coupe rase du rayon
    non_covered = [pp.rang for pp in ray.parcelles if pp.est_boisee_non_couverte]
    if non_covered:
        dst = next_wooded_toward_border(ray, rang)
        if dst is None:
            dst = next_wooded_toward_heart(ray, rang)
        assert dst is not None
        for mach in (ray.abatteuse, ray.bulldozer):
            if not mach.retiree and mach.pos == rang:
                mach.pos = dst
                state.inc_clause("glissement_repositionnement_machine")
    else:
        ray.est_rase = True
        state.inc_clause("rayon_rase")
        for mach in (ray.abatteuse, ray.bulldozer):
            if not mach.retiree:
                mach.retiree = True
                mach.couchee = False
                mach.pos = 0
                if mach.anneaux > 0:
                    state.inc_clause("machine_retiree_avec_anneau")
            if mach.track_col > 0:
                mach.track_col = 0
                mach.jeton_boite = True
                state.inc_clause("jeton_rayon_rase_remis_sac")
                state.add_phys_op(3, 1)
                if not state._fast_sim and state.config.track_metrics:
                    state.metrics.m_fate_rayon_rase += 1


def _extract_from_bag_by_priority(
    bag: list[BagPiece], priorities: Mapping[BagPiece, float]
) -> BagPiece:
    best_idx = 0
    best_val = priorities[bag[0]]
    for idx in range(1, len(bag)):
        val = priorities[bag[idx]]
        if val < best_val:
            best_val = val
            best_idx = idx
    return bag.pop(best_idx)


# --- Étape 1 — L'Écoute ---


def run_step1_ecoute(state: GameState, scenario: GameScenario) -> None:
    """Exécute l'Étape 1 via GameScenario (tirages communs couplés CRN)."""
    cfg = state.config
    n = cfg.n_players
    tour = state.tour
    state.etape = "1_ECOUTE"
    state.wave = 0
    state.paravents_ouverts = False
    state.seat_draws = [sd.__class__() for sd in state.seat_draws]
    state.wave1_available = [False] * n
    state.wave2_available = [False] * n

    # Visibilité #30 Le Tisseur de Lucioles au début du tour
    state.tisseur_actif_debut_tour = state.is_tile_power_active("#30")
    if state.tisseur_actif_debut_tour:
        state.inc_clause("tisseur_visibilite_active")
        state.record_tile_activation("#30")

    track_m = not state._fast_sim and cfg.track_metrics
    if track_m:
        ts9 = state.tiles.get("#09")
        if ts9 is not None and ts9.anaconda_captive_piece is not None:
            state.metrics.anaconda_captive_turns += 1

    priorities = scenario.bag_priorities[tour]
    present_set = set(cfg.peuples)
    seat_order_peuples = [
        p for p in scenario.draw_seat_order[tour] if p in present_set
    ]
    dice_tour = scenario.dice_rolls[tour]

    for peuple in seat_order_peuples:
        seat = cfg.seat_of(peuple)
        assert seat is not None
        sd = state.seat_draws[seat]
        while state.bag:
            piece = _extract_from_bag_by_priority(state.bag, priorities)
            state.add_phys_op(0, 1)
            if piece == PATRON_PIECE:
                if track_m:
                    state.metrics.draws_patron += 1
                state.patron_ray = seat
                sd.patron_drawn_this_turn = True
                state.inc_clause("patron_pioche_repioche")
                state.add_phys_op(0, 1)
                state.record_event(f"T{tour} PATRON -> {peuple}", public=True)
                continue
            if piece.kind == PIECE_KIND_INFILTRE:
                if track_m:
                    state.metrics.draws_infiltre += 1
                assert piece.peuple is not None
                owner = cfg.seat_of(piece.peuple)
                assert owner is not None
                state.infiltre_in_bag[owner] = False
                state.hands[owner] += 1
                sd.infiltre_returned_owner = owner
                sd.drawn_piece = None
                sd.dice = ()
                state.inc_clause("infiltre_retour_public")
                state.add_phys_op(0, 1)
                state.record_event(
                    f"T{tour} INFILTRE rendu à {piece.peuple} par {peuple}",
                    public=True,
                )
                break
            if piece.kind == PIECE_KIND_MINI_TUILE:
                if track_m:
                    state.metrics.draws_mini_tuile += 1
                sd.drawn_piece = piece
                sd.dice = ()
                tid = "#02" if piece == JAGUAR_BAG_PIECE else "#08"
                state.tiles[tid].drawn_by_seat = seat
                break
            # Jeton Machine
            assert piece.kind == PIECE_KIND_MACHINE
            m_seat = cfg.seat_of(piece.peuple or "")
            if m_seat is not None and state.rayons[m_seat].est_rase:
                state.rayons[m_seat].machine(piece.subtype or "").jeton_boite = True
                state.inc_clause("jeton_rayon_rase_remis_sac")
                state.add_phys_op(0, 1)
                continue
            if (
                m_seat is not None
                and state.rayons[m_seat].machine(piece.subtype or "").couchee
            ):
                sd.drawn_piece = piece
                sd.dice = ()
                break
            if track_m:
                state.metrics.draws_machine += 1
            sd.drawn_piece = piece
            d1, d2 = dice_tour[peuple]
            sd.dice = (d1, d2) if peuple == PEUPLE_OISEAUX else (d1,)
            state.add_phys_op(0, 1)
            break


# --- Étape 2 — Pose des Défenseurs (2 vagues simultanées muettes) & Révélation ---


def wave1_tile_allowed(state: GameState, tid: str, on_frontier: bool) -> bool:
    """Droit de pose hors capacité. Un Rêve actif est commun à toute la table."""
    ts = state.tiles[tid]
    td = CATALOG_30_TILES[tid]
    if td.famille == FAMILLE_REVE and ts.status == STATUS_ACTIF:
        return True
    if (
        state.config.gardiens_vague1
        and td.is_voluntary_gardien
        and ts.status == STATUS_ACTIF
    ):
        return True
    if (
        state.config.clairiere
        and ts.status == STATUS_EN_REPOUSSE
        and not ts.repousse_epuisee
        and td.famille in (FAMILLE_GARDIEN, FAMILLE_NID)
    ):
        # La Clairière aux Racines : ses places sont communes, dès la 1re vague
        return True
    return on_frontier and (
        (not state.config.build_wave2_only and ts.status == STATUS_A_CONSTRUIRE)
        or (td.is_voluntary_gardien and ts.status == STATUS_ACTIF)
        or (
            ts.status == STATUS_EN_REPOUSSE
            and not ts.repousse_epuisee
            and td.famille in (FAMILLE_GARDIEN, FAMILLE_NID)
        )
    )


def list_legal_wave_actions(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Liste exacte des poses légales (obligation S1-4 : PASSER uniquement si aucune pose légale)."""
    cfg = state.config
    if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT:
        from engine.candidat import candidat_list_legal_wave_actions

        return candidat_list_legal_wave_actions(state, seat, wave=wave)
    peuple = cfg.peuples[seat]
    actions: list[Action] = []

    if wave == 1:
        # 1) Parcelle boisée non couverte sur son propre rayon
        ray = state.rayons[seat]
        if not ray.est_rase:
            for p in ray.parcelles:
                if p.est_boisee_non_couverte:
                    actions.append(("FORET", seat, p.rang, False))
                    if peuple == PEUPLE_MAMMIFERES and state.duel_en_reserve:
                        actions.append(("FORET", seat, p.rang, True))
        # 2) Tuiles autorisées (frontières adjacentes + tout Rêve ACTIF) dans l'ordre canonique
        own_set = set(cfg.own_frontier_tiles(seat))
        for tid in cfg.active_tiles:
            td = CATALOG_30_TILES[tid]
            if wave1_tile_allowed(state, tid, tid in own_set) and state.tile_free_places(tid) >= 1:
                actions.append(("TUILE", tid, False))
                if (
                    peuple == PEUPLE_HUMAINS
                    and state.tambour_en_reserve
                    and td.famille == FAMILLE_REVE
                    and state.tile_free_places(tid) == 2
                    and not state.tiles[tid].tambour
                ):
                    actions.append(("TUILE", tid, True))
    else:
        # Domaine complet (Vague 2)
        for r_seat in cfg.universal_seats:
            ray = state.rayons[r_seat]
            if ray.est_rase:
                continue
            for p in ray.parcelles:
                if p.est_boisee_non_couverte:
                    actions.append(("FORET", r_seat, p.rang, False))
                    if peuple == PEUPLE_MAMMIFERES and state.duel_en_reserve:
                        actions.append(("FORET", r_seat, p.rang, True))
        # Toute tuile éligible (A_CONSTRUIRE, Gardien volontaire ACTIF éligible, Rêve ACTIF, sanctuaire Repousse)
        for tid in cfg.active_tiles:
            if state.is_tile_eligible_for_defender(tid):
                td = CATALOG_30_TILES[tid]
                actions.append(("TUILE", tid, False))
                if (
                    peuple == PEUPLE_HUMAINS
                    and state.tambour_en_reserve
                    and td.famille == FAMILLE_REVE
                    and state.tile_free_places(tid) == 2
                    and not state.tiles[tid].tambour
                ):
                    actions.append(("TUILE", tid, True))

    if cfg.clairiere and seat in state.veilleurs():
        # La Clairière aux Racines : au plus un Veilleur par joueur et par tour
        actions = [a for a in actions if not (a[0] == "TUILE" and _est_place_de_clairiere(state, str(a[1])))]

    if not actions:
        return (("PASSER",),)
    return tuple(actions)


def _est_place_de_clairiere(state: GameState, tile_id: str) -> bool:
    """Mini-Tuile de Gardien ou de Nid Enracinée : une place de Veilleur."""
    return state.tiles[tile_id].status == STATUS_EN_REPOUSSE and CATALOG_30_TILES[tile_id].famille in (
        FAMILLE_GARDIEN,
        FAMILLE_NID,
    )


def _tile_priority_key(state: GameState, tile_id: str, seat: int) -> tuple[int, int]:
    td = CATALOG_30_TILES[tile_id]
    peuple = state.config.peuples[seat]
    if peuple == td.gouverneur:
        return (0, UNIVERSAL_RANK[peuple])
    if peuple == td.voisin:
        return (1, UNIVERSAL_RANK[peuple])
    return (2, UNIVERSAL_RANK[peuple])


def resolve_wave_simultaneous(
    state: GameState,
    submissions: Mapping[int, Action],
    *,
    wave: int,
    extra_mini_submission: tuple[str, int, Action] | None = None,
) -> None:
    """Résout simultanément une vague de poses indépendamment de l'ordre des soumissions."""
    if state.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
        from engine.candidat import _apply_wave_submissions_candidat

        _apply_wave_submissions_candidat(state, dict(submissions), wave=wave)
        return
    # 1) Poses directes sur parcelles boisées (vrais Défenseurs)
    for seat in sorted(submissions.keys()):
        act = submissions[seat]
        if act[0] == "PASSER":
            if wave == 1:
                state.inc_clause("abstention_forcee_vague1")
            continue
        if act[0] == "FORET":
            _, r_seat, rang, with_duel = act
            state.hands[seat] -= 1
            p = state.rayons[int(r_seat)].parcel(int(rang))
            p.defenseurs.append(seat)
            state.add_phys_op(1, 1)
            if with_duel:
                assert state.duel_en_reserve
                p.duel = True
                state.duel_en_reserve = False
                state.add_phys_op(1, 1)

    # 1bis) Mini-Tuile supplémentaire (#07 Le Tapir) si posée en forêt ou PASSER
    extra_tile_entry: tuple[str, int, bool] | None = None
    extra_tid_lent: str | None = None
    if extra_mini_submission is not None:
        tid_lent, lent_seat, act_extra = extra_mini_submission
        ts_lent = state.tiles[tid_lent]
        ts_lent.lent_mini_in_hand = False
        extra_tid_lent = tid_lent
        if act_extra[0] == "PASSER":
            state.inc_clause("abstention_forcee_vague1")
            ts_lent.lent_mini_to_seat = None
            ts_lent.lent_mini_loc = None
        elif act_extra[0] == "FORET":
            _, r_seat, rang, with_duel = act_extra
            r_i, rg_i = int(r_seat), int(rang)
            p = state.rayons[r_i].parcel(rg_i)
            p.defenseurs.append(lent_seat)
            ts_lent.lent_mini_loc = ("FORET", r_i, rg_i)
            state.add_phys_op(1, 1)
            if with_duel:
                assert state.duel_en_reserve
                p.duel = True
                state.duel_en_reserve = False
                state.add_phys_op(1, 1)
        elif act_extra[0] == "TUILE":
            _, tid_e, with_tamb_e = act_extra
            extra_tile_entry = (str(tid_e), lent_seat, bool(with_tamb_e))

    # 2) Collisions sur tuiles : groupement canonique indépendant de l'ordre d'itération
    # Tuple (seat, with_tambour, is_mini)
    by_tile: dict[str, list[tuple[int, bool, bool]]] = {}
    for seat, act in submissions.items():
        if act[0] == "TUILE":
            _, tid, with_tambour = act
            by_tile.setdefault(str(tid), []).append((seat, bool(with_tambour), False))
    if extra_tile_entry is not None:
        e_tid, e_seat, e_tamb = extra_tile_entry
        by_tile.setdefault(e_tid, []).append((e_seat, e_tamb, True))

    track_m = not state._fast_sim and state.config.track_metrics
    w_idx = 0 if wave == 1 else 1
    clairiere = _repartir_la_clairiere(state, by_tile) if state.config.clairiere else {}
    for tid in sorted({*by_tile, *clairiere}):
        ts = state.tiles[tid]
        free = state.tile_free_places(tid)
        if tid in clairiere:
            # Place de la Clairière : gagnants et perdants sont déjà désignés pour toute la table
            winners, losers = clairiere[tid]
            cands = [*winners, *losers]
        else:
            cands = sorted(
                by_tile[tid],
                key=lambda item: (
                    *_tile_priority_key(state, tid, item[0]),
                    1 if item[2] else 0,
                ),
            )
            winners = cands[:free]
            losers = cands[free:]
        if track_m:
            if len(cands) > free:
                state.metrics.wave_tile_collisions[w_idx] += 1
            if losers:
                state.metrics.wave_evicted_pawns[w_idx] += len(losers)
        tambour_req = any(wt for _, wt, _ in cands)
        if tambour_req and free == 2 and len(cands) == 1:
            # Seuls les Humains ont visé ce Rêve à 2 places libres : le Tambour prend la 2e place
            ws, _, is_mini = winners[0]
            if is_mini:
                assert extra_tid_lent is not None
                state.tiles[extra_tid_lent].lent_mini_loc = ("TUILE", tid)
            else:
                state.hands[ws] -= 1
            ts.occupants.append(ws)
            ts.tambour = True
            state.tambour_en_reserve = False
            if track_m:
                state.metrics.tambour_placed += 1
            state.add_phys_op(1, 2)
        else:
            if tambour_req and len(cands) >= 2:
                state.inc_clause("tambour_evince_simultane")
                if track_m:
                    state.metrics.wave_tambour_evictions[w_idx] += 1
            for ws, _, is_mini in winners:
                if is_mini:
                    assert extra_tid_lent is not None
                    state.tiles[extra_tid_lent].lent_mini_loc = ("TUILE", tid)
                else:
                    state.hands[ws] -= 1
                ts.occupants.append(ws)
                state.add_phys_op(1, 1)
            if state.config.tambour_appel and ts.tambour and len(ts.occupants) >= 2:
                ts.tambour = False
                state.tambour_en_reserve = True
                state.add_phys_op(1, 1)
        for ls, _, is_mini in losers:
            ray_l = state.rayons[ls]
            if ray_l.est_rase:
                if is_mini:
                    assert extra_tid_lent is not None
                    ts_lent = state.tiles[extra_tid_lent]
                    ts_lent.lent_mini_to_seat = None
                    ts_lent.lent_mini_in_hand = False
                    ts_lent.lent_mini_loc = None
                # Reste en main (ou Mini-Tuile active sur sa frontière)
                state.inc_clause("repli_main_rayon_rase")
            else:
                ab_pos = ray_l.abatteuse.pos
                if is_mini:
                    assert extra_tid_lent is not None
                    state.tiles[extra_tid_lent].lent_mini_loc = ("FORET", ls, ab_pos)
                else:
                    state.hands[ls] -= 1
                ray_l.parcel(ab_pos).defenseurs.append(ls)
                state.inc_clause("repli_abatteuse")
                state.add_phys_op(1, 1)


def _repartir_la_clairiere(
    state: GameState, by_tile: dict[str, list[tuple[int, bool, bool]]]
) -> dict[str, tuple[list[tuple[int, bool, bool]], list[tuple[int, bool, bool]]]]:
    """La Clairière aux Racines : les places de Veilleur sont communes.

    Tous les volontaires de la vague forment une seule file, dans l'ordre universel des Peuples.
    Chacun prend la Mini-Tuile qu'il visait si elle est encore libre, sinon la première libre.
    Ceux qui restent sans place sont repliés devant leur Abatteuse, comme tout pion en surnombre.
    Un joueur n'a jamais deux Veilleurs dans le même tour.

    Rend, pour chaque Mini-Tuile concernée, ses gagnants et ses perdants.
    """
    cfg = state.config
    visees = sorted(tid for tid in by_tile if _est_place_de_clairiere(state, tid))
    if not visees:
        return {}
    file_d_attente = sorted(
        ((item, tid) for tid in visees for item in by_tile[tid]),
        key=lambda paire: (UNIVERSAL_RANK[cfg.peuples[paire[0][0]]], 1 if paire[0][2] else 0, paire[1]),
    )
    libres = [
        tid
        for tid in cfg.active_tiles
        if _est_place_de_clairiere(state, tid) and state.tile_free_places(tid) >= 1
    ]
    deja = set(state.veilleurs())
    out: dict[str, tuple[list[tuple[int, bool, bool]], list[tuple[int, bool, bool]]]] = {
        tid: ([], []) for tid in visees
    }
    for item, vise in file_d_attente:
        seat = item[0]
        if seat not in deja and libres:
            tid = vise if vise in libres else libres[0]
            libres.remove(tid)
            deja.add(seat)
            out.setdefault(tid, ([], []))[0].append(item)
        else:
            out[vise][1].append(item)
    return out


def _dernier_enracinement(state: GameState, *, une_tuile_par_gouverneur: bool) -> None:
    """La Clairière aux Racines : Dernier Enracinement, juste avant le Décompte final.

    Chaque Gouverneur enracine ses Gardiens et Nids encore Actifs tant qu'il a un Défenseur
    éligible (sur la tuile, ou sur une parcelle boisée d'un rayon de sa frontière) et qu'il reste
    des Souches non couvertes par un symbole de Repousse. Un pion ne sert qu'une fois ; ceux qui
    ne peuvent servir qu'une tuile passent d'abord. Arrêt anticipé : une seule tuile par Gouverneur.
    """
    cfg = state.config
    for seat in cfg.universal_seats:
        peuple = cfg.peuples[seat]
        faites = 0
        while state.total_souches() > compute_final_scoring(state).symboles:
            if une_tuile_par_gouverneur and faites >= 1:
                break
            # Pour chaque tuile encore Active de ce Gouverneur, les pions qui peuvent la servir
            pions_par_tuile: dict[str, list[Action]] = {}
            for tid in cfg.active_tiles:
                td = CATALOG_30_TILES[tid]
                ts = state.tiles[tid]
                if td.gouverneur != peuple or td.famille == FAMILLE_REVE:
                    continue
                if ts.status != STATUS_ACTIF or ts.in_bag or ts.lent_mini_to_seat is not None:
                    continue
                pions: list[Action] = []
                if seat in ts.occupants:
                    pions.append(("ENRACINER", tid, "TUILE", 0, 0))
                f0, f1 = cfg.tile_frontier_seats(tid)
                for rs in sorted((f0, f1), key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]]):
                    for parc in state.rayons[rs].parcelles:
                        if not (parc.est_boisee and seat in parc.defenseurs):
                            continue
                        mini_ici = sum(
                            1
                            for t in state.tiles.values()
                            if t.status == STATUS_ACTIF
                            and t.lent_mini_to_seat == seat
                            and not t.lent_mini_in_hand
                            and t.lent_mini_loc == ("FORET", rs, parc.rang)
                        )
                        if parc.defenseurs.count(seat) > mini_ici:
                            pions.append(("ENRACINER", tid, "FORET", rs, parc.rang))
                if pions:
                    pions_par_tuile[tid] = pions
            if not pions_par_tuile:
                break
            # Combien de tuiles chaque pion peut-il servir ? Un pion posé sur une tuile n'en sert qu'une.
            portee: dict[tuple[Any, ...], int] = {}
            for pions in pions_par_tuile.values():
                for act in pions:
                    lieu = (act[1],) if act[2] == "TUILE" else (act[2], act[3], act[4])
                    portee[lieu] = portee.get(lieu, 0) + 1

            def cle(act: Action, portee: dict[tuple[Any, ...], int] = portee) -> tuple[int, int]:
                lieu = (act[1],) if act[2] == "TUILE" else (act[2], act[3], act[4])
                return (portee[lieu], 0 if act[2] == "TUILE" else 1)

            # La tuile qui rapporte le plus de symboles d'abord (un Nid avant un Gardien), puis par numéro
            sym_g, _sym_r, sym_n = cfg.repousse_symbols
            tid = min(
                pions_par_tuile,
                key=lambda t: (-(sym_n if CATALOG_30_TILES[t].famille == FAMILLE_NID else sym_g), t),
            )
            apply_accalmie_action(state, seat, min(pions_par_tuile[tid], key=cle), automatic=True)
            state.add_phys_op(4, 1)
            faites += 1


def _bilan_apres_assaut(state: GameState) -> None:
    """La Clairière aux Racines : Bilan juste après l'Assaut, avant toute Accalmie.

    Tour 7 : le chantier s'arrête, Dernier Enracinement sans limite. Tours 1 à 6 : si l'Éveil de
    la Forêt ou le Sommeil du Patron est atteint, Dernier Enracinement (une tuile par Gouverneur)
    puis Décompte. En mode « la partie continue après un triomphe », le Décompte de l'arrêt est
    calculé sur une copie et la partie réelle se poursuit.
    """
    # Le verdict du Bilan fait foi pour ranger les Mini-Tuiles au Ménage (décision de l'auteur) :
    # ce qui change ensuite, comme un Tapir enraciné pendant l'Accalmie, n'y touche plus.
    state.veillee_au_bilan = state.veillee_formee()
    # Compteur d'usage du nouveau Tapir : un Bilan où il fait compter les Mammifères sans leur pion.
    if len(state.joueurs_qui_veillent()) > len(set(state.veilleurs())):
        state.record_tile_activation("#07")
    if all(state.col_sombre):
        _dernier_enracinement(state, une_tuile_par_gouverneur=False)
        return
    triomphe = check_triomphe_outcome(state)
    if triomphe is None or state.triomphe_snapshot is not None:
        return
    arret = state.clone() if state.config.continue_after_triomphe else state
    _dernier_enracinement(arret, une_tuile_par_gouverneur=True)
    tri_res = build_triomphe_result(arret, triomphe)
    state.triomphe_snapshot = tri_res
    state.potential_repousse_score_at_triomphe = tri_res.score_final
    state.ray_trees_at_triomphe = tuple(r.total_arbres() for r in arret.rayons)
    state.ray_razed_at_triomphe = tuple(r.est_rase for r in arret.rayons)
    if state.config.track_metrics and not state._fast_sim:
        state.metrics_at_triomphe = arret.metrics.clone()
        state.clause_counters_at_triomphe = dict(arret.clause_counters)
    if not state.config.continue_after_triomphe:
        state.result = tri_res


def _reveal_and_apply_toucan(state: GameState) -> None:
    """Étape 2.D : ouverture des paravents, pose des jetons Machine et écho du Toucan toco."""
    cfg = state.config
    track_m = not state._fast_sim and cfg.track_metrics
    state.paravents_ouverts = True

    # Mémoriser si OISEAUX a pioché un jeton Machine avant effacement des paravents
    so = cfg.seat_of(PEUPLE_OISEAUX)
    oiseaux_drew_machine = False
    oiseaux_disc_die = 0
    if so is not None:
        sd_o = state.seat_draws[so]
        if (
            sd_o.drawn_piece is not None
            and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
            and sd_o.dice
        ):
            m_seat_o = cfg.seat_of(sd_o.drawn_piece.peuple or "")
            is_couchee_o = (
                m_seat_o is not None
                and not state.rayons[m_seat_o].est_rase
                and state.rayons[m_seat_o].machine(sd_o.drawn_piece.subtype or "").couchee
            )
            if not is_couchee_o:
                if sd_o.kept_die == 0 or sd_o.kept_die not in sd_o.dice:
                    raise ValueError("Révélation sans dé des Oiseaux valide")
                oiseaux_drew_machine = True
                oiseaux_disc_die = sd_o.discarded_die

    # Pose des jetons Machine révélés sur la Piste des Tactiques
    for seat in cfg.universal_seats:
        sd = state.seat_draws[seat]
        piece = sd.drawn_piece
        if piece is not None and piece.kind == PIECE_KIND_MACHINE:
            m_seat = cfg.seat_of(piece.peuple or "")
            assert m_seat is not None
            ray_m = state.rayons[m_seat]
            mach_m = ray_m.machine(piece.subtype or "")
            if ray_m.est_rase:
                mach_m.track_col = 0
                mach_m.couchee = False
                mach_m.jeton_boite = True
                state.inc_clause("jeton_rayon_rase_remis_sac")
                if track_m and sd.dice:
                    state.metrics.m_fate_rayon_rase += 1
                state.add_phys_op(1, 1)
            elif mach_m.couchee or not sd.dice:
                mach_m.couchee = False
                mach_m.track_col = 0
                state.bag.append(piece)
                state.add_phys_op(2, 2)
                if track_m:
                    state.metrics.m_redressement_ouverture += 1
            else:
                kept = sd.kept_die if cfg.peuples[seat] == PEUPLE_OISEAUX else sd.dice[0]
                mach_m.track_col = kept
                state.add_phys_op(1, 1)
            sd.drawn_piece = None

    # Vérification #05 Le Toucan toco historique (éteinte sous toucan_frein=True)
    if (
        so is not None
        and state.is_tile_active("#05")
        and tile_etouffes_oiseaux_discarded_die(cfg, "#05")
        and oiseaux_drew_machine
    ):
        disc = oiseaux_disc_die
        if 1 <= disc <= TRACK_LEN:
            # Ordre universel : REPTILES avant OISEAUX, ABATTEUSE avant BULLDOZER
            sr = cfg.seat_of(PEUPLE_REPTILES)
            check_seats = [s for s in (sr, so) if s is not None]
            etouffed = False
            for cs in check_seats:
                for mt in MACHINE_TYPES:
                    mach = state.machine_of(cs, mt)
                    if mach.track_col == disc:
                        mach.track_col = 0
                        state.bag.append(machine_piece(mach.peuple, mt))
                        state.inc_clause("toucan_etouffement")
                        if track_m:
                            state.metrics.m_fate_etouffe_toucan += 1
                        state.record_tile_activation("#05")
                        state.add_phys_op(1, 1)
                        etouffed = True
                        break
                if etouffed:
                    break

    # Effacement/rangement des dés
    for sd in state.seat_draws:
        sd.dice = ()
        sd.kept_die = 0
        sd.discarded_die = 0


def _build_obs_after_own_act1(
    obs: PlayerObservation,
    act_1: Action,
    legal_w1: tuple[Action, ...],
) -> tuple[PlayerObservation, tuple[Action, ...]]:
    """Construit l'observation locale après la 1re pose V1 d'un siège détenant la Mini-Tuile."""
    me = obs.observer_seat
    new_hands = list(obs.hands)
    if new_hands[me] > 0:
        new_hands[me] -= 1
    new_rayons = obs.rayons
    new_tiles = obs.tiles
    new_duel = obs.duel_en_reserve
    new_tamb = obs.tambour_en_reserve

    used_duel = False
    used_tamb = False
    used_tid: str | None = None
    rem_fp_used_tid: int | None = None

    if act_1[0] == "FORET":
        r_seat, rang, with_duel = int(act_1[1]), int(act_1[2]), bool(act_1[3])
        r_old = obs.rayons[r_seat]
        p_old = r_old.parcelles[rang - 1]
        p_new = dataclass_replace(
            p_old,
            defenseurs=(*p_old.defenseurs, me),
            duel=(True if with_duel else p_old.duel),
        )
        new_parcs = tuple(
            p_new if idx == rang - 1 else pp for idx, pp in enumerate(r_old.parcelles)
        )
        r_new = dataclass_replace(r_old, parcelles=new_parcs)
        new_rayons = tuple(
            r_new if idx == r_seat else rr for idx, rr in enumerate(obs.rayons)
        )
        if with_duel:
            new_duel = False
            used_duel = True
    elif act_1[0] == "TUILE":
        tid_1 = str(act_1[1])
        with_tamb_1 = bool(act_1[2])
        used_tid = tid_1
        keep_tamb_slot = (
            obs.config.tambour_appel
            and CATALOG_30_TILES[tid_1].famille == FAMILLE_REVE
        )
        tiles_l = []
        for to in obs.tiles:
            if to.tile_id == tid_1:
                used_spaces = (
                    1 if (with_tamb_1 and keep_tamb_slot) else (2 if with_tamb_1 else 1)
                )
                new_fp = max(0, to.free_places - used_spaces)
                rem_fp_used_tid = new_fp
                tiles_l.append(
                    dataclass_replace(
                        to,
                        occupants=(*to.occupants, me),
                        tambour=(True if with_tamb_1 else to.tambour),
                        free_places=new_fp,
                        eligible_for_defender=(new_fp >= 1),
                    )
                )
            else:
                tiles_l.append(to)
        new_tiles = tuple(tiles_l)
        if with_tamb_1:
            new_tamb = False
            used_tamb = True

    tile_by_id = {to.tile_id: to for to in obs.tiles}
    filtered: list[Action] = []
    for a in legal_w1:
        if a[0] == "PASSER":
            continue
        if a[0] == "FORET":
            if used_duel and bool(a[3]):
                continue
            filtered.append(a)
        elif a[0] == "TUILE":
            tid_a = str(a[1])
            with_tamb_a = bool(a[2])
            if tile_by_id[tid_a].status == STATUS_EN_REPOUSSE:
                continue
            if used_tamb and with_tamb_a:
                continue
            if with_tamb_a and (
                len(tile_by_id[tid_a].occupants) > 0 or tile_by_id[tid_a].tambour
            ):
                continue
            if used_tid is not None and tid_a == used_tid:
                if with_tamb_a:
                    continue
                assert rem_fp_used_tid is not None
                if rem_fp_used_tid < 1:
                    continue
            filtered.append(a)

    legal_extra: tuple[Action, ...] = tuple(filtered) if filtered else (("PASSER",),)
    obs_after = dataclass_replace(
        obs,
        rayons=new_rayons,
        tiles=new_tiles,
        hands=tuple(new_hands),
        duel_en_reserve=new_duel,
        tambour_en_reserve=new_tamb,
        own_wave1_playable=False,
        own_extra_wave1_pawn=True,
    )
    return obs_after, legal_extra


def _prepare_wave2(
    state: GameState,
    agent: Agent,
    first: Mapping[int, Action],
    mini: tuple[str, int, Action] | None,
) -> dict[int, tuple[Action, ...]]:
    """P3. Geler choix et replis avant toute résolution collective de V1."""
    plans: dict[int, tuple[Action, ...]] = {}
    for seat in state.config.universal_seats:
        if not state.wave2_available[seat]:
            continue
        # Le pilote connaît uniquement ses propres intentions. Le moteur vérifie
        # ensuite la disponibilité réelle, sans redemander une décision au bot.
        sim = state.clone_fast()
        resolve_wave_simultaneous(
            sim, {seat: first[seat]}, wave=1,
            extra_mini_submission=mini if mini and mini[1] == seat else None,
        )
        sim.wave = 2
        legal = list_legal_wave_actions(sim, seat, wave=2)
        choice = agent.choose_wave_action(sim.make_observation(seat), legal, wave=2)
        if choice not in legal:
            raise ValueError("Intention anticipée illégale")
        # Même cible sans Tambour, puis poses canoniques. Inclure les possibilités
        # d’avant sa pose si une collision restitue son accessoire.
        same = (("TUILE", choice[1], False),) if choice[0] == "TUILE" and choice[2] else ()
        initial = list_legal_wave_actions(state, seat, wave=2)
        plans[seat] = tuple(dict.fromkeys((choice, *same, *legal, *initial, ("PASSER",))))
    return plans


def run_step2_pose_et_revelation(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Exécute l'Étape 2 complète (Vague 1, Vague 2 + choix dé Oiseaux, Révélation)."""
    cfg = state.config
    n = cfg.n_players
    state.etape = "2_POSE"

    # Allocation figée à l'entrée de l'Étape 2 (zéro rattrapage V1 -> V2)
    state.wave1_available = [state.hands[s] >= 1 for s in range(n)]
    state.wave2_available = [state.hands[s] >= 2 for s in range(n)]

    # Repérer une éventuelle Mini-Tuile supplémentaire en main (#07 Le Tapir)
    lent_info: tuple[str, int] | None = None
    for tid_l in cfg.active_tiles:
        ts_l = state.tiles[tid_l]
        if ts_l.lent_mini_to_seat is not None and ts_l.lent_mini_in_hand:
            lent_info = (tid_l, ts_l.lent_mini_to_seat)
            break

    # --- Vague 1 muette simultanée ---
    state.wave = 1
    w1_seats = [seat for seat in cfg.universal_seats if state.wave1_available[seat]]
    if lent_info is not None and lent_info[1] not in w1_seats:
        w1_obs_seats = sorted(
            (*w1_seats, lent_info[1]),
            key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]],
        )
    else:
        w1_obs_seats = w1_seats
    w1_obs_by_seat = state.make_observations_for_seats(w1_obs_seats)
    w1_subs: dict[int, Action] = {}
    extra_mini_sub: tuple[str, int, Action] | None = None
    w1_has_choice = False
    for seat in w1_seats:
        legal = list_legal_wave_actions(state, seat, wave=1)
        if len(legal) >= 2:
            w1_has_choice = True
        act = agent.choose_wave_action(w1_obs_by_seat[seat], legal, wave=1)
        if act not in legal:
            raise ValueError(f"Action Vague 1 illégale pour siège {seat} : {act!r}")
        w1_subs[seat] = act
        if lent_info is not None and lent_info[1] == seat:
            obs_after, legal_extra = _build_obs_after_own_act1(
                w1_obs_by_seat[seat], act, legal
            )
            if len(legal_extra) >= 2:
                w1_has_choice = True
            act_extra = agent.choose_wave_action(obs_after, legal_extra, wave=1)
            if act_extra not in legal_extra:
                raise ValueError(
                    f"Action Vague 1 Mini-Tuile illégale pour siège {seat} : {act_extra!r}"
                )
            extra_mini_sub = (lent_info[0], seat, act_extra)

    if lent_info is not None and extra_mini_sub is None:
        # Cas limite : le détenteur de la Mini-Tuile n'avait aucun vrai Défenseur en main
        tid_l, l_seat = lent_info
        raw_extra = list_legal_wave_actions(state, l_seat, wave=1)
        filtered_extra = tuple(
            a
            for a in raw_extra
            if a[0] != "PASSER"
            and not (
                a[0] == "TUILE"
                and state.tiles[str(a[1])].status == STATUS_EN_REPOUSSE
            )
        )
        legal_extra_only: tuple[Action, ...] = (
            filtered_extra if filtered_extra else (("PASSER",),)
        )
        if len(legal_extra_only) >= 2:
            w1_has_choice = True
        act_extra = agent.choose_wave_action(
            w1_obs_by_seat[l_seat], legal_extra_only, wave=1
        )
        if act_extra not in legal_extra_only:
            raise ValueError(
                f"Action Vague 1 Mini-Tuile illégale pour siège {l_seat} : {act_extra!r}"
            )
        extra_mini_sub = (tid_l, l_seat, act_extra)

    if w1_has_choice:
        state.add_bga_simul_pause(1, 1)

    plans = _prepare_wave2(state, agent, w1_subs, extra_mini_sub) if cfg.preplan_wave2 else None
    early_die = None
    if cfg.early_oiseaux_die:
        so = cfg.seat_of(PEUPLE_OISEAUX)
        if so is not None:
            draw = state.seat_draws[so]
            if draw.drawn_piece is not None and len(draw.dice) == 2:
                early_die = agent.choose_oiseaux_die(
                    state.make_observation(so), draw.drawn_piece, (draw.dice[0], draw.dice[1])
                )
                if not state._fast_sim and cfg.track_metrics and draw.dice[0] != draw.dice[1]:
                    state.metrics.early_dice += 1
    resolve_wave_simultaneous(
        state, w1_subs, wave=1, extra_mini_submission=extra_mini_sub
    )
    _assert_invariants(state, invariant_hook, "2.V1")

    run_wave2_and_reveal(
        state, agent, invariant_hook=invariant_hook, plans=plans, early_die=early_die
    )


def run_wave2_and_reveal(
    state: GameState,
    agent: Agent,
    *,
    plans: Mapping[int, tuple[Action, ...]] | None = None,
    early_die: int | None = None,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Reprise après la première vague, en conservant les droits initiaux."""
    cfg = state.config
    track_m = not state._fast_sim and cfg.track_metrics
    # --- Vague 2 muette simultanée (+ au plus 1 passe de confirmation + choix secret dé Oiseaux) ---
    state.wave = 2
    w2_active_seats = [
        seat for seat in cfg.universal_seats if state.wave2_available[seat]
    ]
    w2_obs_seats = list(w2_active_seats)
    so = cfg.seat_of(PEUPLE_OISEAUX)
    need_ois_obs = False
    if so is not None:
        sd_o = state.seat_draws[so]
        if (
            sd_o.drawn_piece is not None
            and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
            and len(sd_o.dice) == 2
        ):
            m_seat_o = cfg.seat_of(sd_o.drawn_piece.peuple or "")
            is_inactive_o = m_seat_o is not None and (
                state.rayons[m_seat_o].est_rase
                or state.rayons[m_seat_o].machine(sd_o.drawn_piece.subtype or "").couchee
            )
            if not is_inactive_o:
                need_ois_obs = True
                if so not in w2_obs_seats:
                    w2_obs_seats.append(so)
    # Snapshot d'observations gelées APRÈS résolution de la Vague 1
    w2_obs_by_seat = (
        state.make_observations_for_seats(w2_obs_seats) if w2_obs_seats else {}
    )
    w2_legal: dict[int, tuple[Action, ...]] = {}
    w2_subs: dict[int, Action] = {}
    w2_locked: dict[int, bool] = {}
    w2_has_choice = False
    lock_fn = getattr(agent, "choose_wave2_lock", None)

    for seat in w2_active_seats:
        legal = list_legal_wave_actions(state, seat, wave=2)
        w2_legal[seat] = legal
        if len(legal) >= 2:
            w2_has_choice = True
        obs_s = w2_obs_by_seat[seat]
        if plans is None:
            act = agent.choose_wave_action(obs_s, legal, wave=2)
        else:
            plan = plans[seat]
            act = next((candidate for candidate in plan if candidate in legal), ())
            if track_m:
                state.metrics.preplanned_moves += 1
                state.metrics.fallback_moves += int(act != plan[0])
        if act not in legal:
            raise ValueError(f"Action Vague 2 illégale pour siège {seat} : {act!r}")
        w2_subs[seat] = act
        if not cfg.wave2_confirm_pass or len(legal) <= 1:
            w2_locked[seat] = True
        elif lock_fn is not None:
            w2_locked[seat] = bool(lock_fn(obs_s, act, legal))
        else:
            w2_locked[seat] = True

    ois_has_choice = False
    if need_ois_obs and so is not None:
        sd_o = state.seat_draws[so]
        if sd_o.dice[0] != sd_o.dice[1]:
            ois_has_choice = True

    refl_seats = [s for s in w2_active_seats if not w2_locked[s]]
    w2_final_subs = dict(w2_subs)
    locked_tup = tuple(s for s in cfg.universal_seats if w2_locked.get(s, False))

    if cfg.oiseaux_prechoix_vague2:
        # Volet 4A : pré-choix simultané du dé des Oiseaux dès la Vague 2 (sans fuite Vague 2)
        if need_ois_obs and so is not None:
            sd_o = state.seat_draws[so]
            assert sd_o.drawn_piece is not None
            if not ois_has_choice:
                sd_o.kept_die = sd_o.dice[0]
                sd_o.discarded_die = sd_o.dice[1]
            else:
                pre_idx = (
                    early_die
                    if early_die is not None
                    else agent.choose_oiseaux_die(
                        w2_obs_by_seat[so],
                        sd_o.drawn_piece,
                        (sd_o.dice[0], sd_o.dice[1]),
                    )
                )
                if pre_idx not in (0, 1):
                    raise ValueError(f"Index de dé Oiseaux invalide : {pre_idx!r}")
                sd_o.kept_die = sd_o.dice[pre_idx]
                sd_o.discarded_die = sd_o.dice[1 - pre_idx]

        if w2_has_choice or (ois_has_choice and early_die is None):
            state.add_bga_simul_pause(1, 1)

        if cfg.wave2_confirm_pass and refl_seats:
            # Cas B : passe simultanée unique (1 seul arrêt simultané BGA) combinant
            # confirmation des pions En réflexion et ajustement éventuel du dé des Oiseaux
            tent_tup = tuple(
                (s, w2_subs[s]) for s in cfg.universal_seats if s in w2_subs
            )
            changed = 0
            for seat in refl_seats:
                obs_rev = dataclass_replace(
                    w2_obs_by_seat[seat],
                    tentative_wave2=tent_tup,
                    wave2_locked_seats=locked_tup,
                )
                final_act = agent.choose_wave_action(obs_rev, w2_legal[seat], wave=2)
                if final_act not in w2_legal[seat]:
                    raise ValueError(
                        f"Action confirmée Vague 2 illégale pour siège {seat} : {final_act!r}"
                    )
                w2_final_subs[seat] = final_act
                if final_act != w2_subs[seat]:
                    changed += 1
            if ois_has_choice and so is not None and early_die is None:
                sd_o = state.seat_draws[so]
                assert sd_o.drawn_piece is not None
                ois_tent_tup = tuple(
                    (s, w2_final_subs[so] if s == so else w2_subs[s])
                    for s in cfg.universal_seats
                    if s in w2_subs
                )
                ois_confirm_obs = (
                    dataclass_replace(
                        w2_obs_by_seat[so],
                        tentative_wave2=ois_tent_tup,
                        wave2_locked_seats=locked_tup,
                    )
                    if ois_tent_tup
                    else w2_obs_by_seat[so]
                )
                adj_idx = agent.choose_oiseaux_die(
                    ois_confirm_obs,
                    sd_o.drawn_piece,
                    (sd_o.dice[0], sd_o.dice[1]),
                )
                if adj_idx not in (0, 1):
                    raise ValueError(f"Index de dé Oiseaux invalide : {adj_idx!r}")
                sd_o.kept_die = sd_o.dice[adj_idx]
                sd_o.discarded_die = sd_o.dice[1 - adj_idx]
            if track_m:
                state.metrics.w2_revision_rounds += 1
                state.metrics.w2_revised_moves += changed
            state.add_phys_op(1, len(refl_seats))
            state.add_bga_simul_pause(1, 1)
    else:
        if w2_has_choice:
            state.add_bga_simul_pause(1, 1)

        if cfg.wave2_confirm_pass and refl_seats:
            # Une seule passe simultanée de confirmation sur les observations gelées de fin de passe 1
            tent_tup = tuple(
                (s, w2_subs[s]) for s in cfg.universal_seats if s in w2_subs
            )
            changed = 0
            for seat in refl_seats:
                obs_rev = dataclass_replace(
                    w2_obs_by_seat[seat],
                    tentative_wave2=tent_tup,
                    wave2_locked_seats=locked_tup,
                )
                final_act = agent.choose_wave_action(obs_rev, w2_legal[seat], wave=2)
                if final_act not in w2_legal[seat]:
                    raise ValueError(
                        f"Action confirmée Vague 2 illégale pour siège {seat} : {final_act!r}"
                    )
                w2_final_subs[seat] = final_act
                if final_act != w2_subs[seat]:
                    changed += 1
            if track_m:
                state.metrics.w2_revision_rounds += 1
                state.metrics.w2_revised_moves += changed
            state.add_phys_op(1, len(refl_seats))
            state.add_bga_simul_pause(1, 1)
        elif (not w2_has_choice and ois_has_choice) or (
            w2_has_choice and ois_has_choice and any(s != so for s in w2_subs)
        ):
            state.add_bga_simul_pause(1, 1)

        # Choix secret historique séquentiel du dé Oiseaux après Vague 2
        if need_ois_obs and so is not None:
            sd_o = state.seat_draws[so]
            assert sd_o.drawn_piece is not None
            final_tent_tup = tuple(
                (s, w2_final_subs[s]) for s in cfg.universal_seats if s in w2_final_subs
            )
            ois_obs = (
                dataclass_replace(
                    w2_obs_by_seat[so],
                    tentative_wave2=final_tent_tup,
                    wave2_locked_seats=locked_tup,
                )
                if final_tent_tup
                else w2_obs_by_seat[so]
            )
            idx = early_die if early_die is not None else agent.choose_oiseaux_die(
                ois_obs, sd_o.drawn_piece, (sd_o.dice[0], sd_o.dice[1])
            )
            if idx not in (0, 1):
                raise ValueError(f"Index de dé Oiseaux invalide : {idx!r}")
            sd_o.kept_die = sd_o.dice[idx]
            sd_o.discarded_die = sd_o.dice[1 - idx]

    finish_wave2(state, w2_final_subs, invariant_hook=invariant_hook)


def finish_wave2(
    state: GameState,
    w2_final_subs: dict[int, Action],
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Résoudre les intentions gelées une fois le dé des Oiseaux choisi."""
    cfg = state.config
    track_m = not state._fast_sim and cfg.track_metrics
    resolve_wave_simultaneous(state, w2_final_subs, wave=2)
    if track_m:
        m = state.metrics
        for tid in cfg.active_tiles:
            ts = state.tiles[tid]
            if ts.status == STATUS_A_CONSTRUIRE:
                occ = len(ts.occupants) + (1 if ts.tambour else 0)
                if occ >= 1:
                    m.tile_first_invest_turn.setdefault(tid, state.tour)
                    m.tile_invest_pawns_total[tid] = (
                        m.tile_invest_pawns_total.get(tid, 0) + occ
                    )
    _assert_invariants(state, invariant_hook, "2.V2")

    # --- Ouverture des paravents & Révélation ---
    state.wave = 0
    _reveal_and_apply_toucan(state)
    _assert_invariants(state, invariant_hook, "2.Rev")


# --- Étape 3 — Les Constructions ---


def _run_stepper_segment(
    state: GameState,
    agent: Agent,
    *,
    step_idx: int,
    stop_at_4a_sub: str | None,
) -> None:
    while True:
        dec = _advance_stepper(
            state, stop_at_4a_sub=stop_at_4a_sub, auto_run_4b=False
        )
        if dec is None:
            return
        if dec.callback_kind == "ORDER":
            state.add_bga_seq_pause(step_idx, dec.seat, 2, dec.tile_id)
            order = agent.choose_order(
                state.make_observation(dec.seat), dec.context, dec.order_items
            )
            if set(order) != set(dec.order_items) or len(order) != len(dec.order_items):
                raise ValueError(f"Ordre invalide pour {dec.context} : {order!r}")
            _apply_stepper_choice_raw(state, dec, order)
        else:
            state.add_bga_seq_pause(step_idx, dec.seat, len(dec.choices), dec.tile_id)
            ch = agent.choose_option(
                state.make_observation(dec.seat),
                dec.context,
                dec.tile_id,
                dec.choices,
            )
            if ch not in dec.choices:
                raise ValueError(f"Option invalide pour {dec.context} : {ch!r}")
            _apply_stepper_choice_raw(state, dec, ch)


def run_step3_constructions(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    if state.config.build_end_of_turn:
        state.etape = "3_CONSTRUCTIONS"
        state.paravents_ouverts = True
        state.concertation_cursor = None
        _assert_invariants(state, invariant_hook, "3")
        return
    state.etape = "3_CONSTRUCTIONS"
    state.paravents_ouverts = True
    state.reset_bga_seq_actor()
    state.concertation_cursor = ConcertationCursor(phase="3_GOV", idx=0)
    _run_stepper_segment(state, agent, step_idx=2, stop_at_4a_sub="4A1_INIT")
    state.concertation_cursor = None
    if not state._fast_sim and state.config.track_metrics:
        orphan = 0
        for ts in state.tiles.values():
            if ts.status == STATUS_A_CONSTRUIRE:
                orphan += len(ts.occupants) + (1 if ts.tambour else 0)
        state.metrics.orphan_build_pawns += orphan
    _assert_invariants(state, invariant_hook, "3")


# --- Étape 4.A — L'Engagement ---


def _cheffe_eligible_targets(state: GameState) -> list[str]:
    entame = state.config.cheffe_chantier_entame
    return sorted(
        t_id
        for t_id, t_st in state.tiles.items()
        if t_st.status == STATUS_A_CONSTRUIRE
        and (not entame or len(t_st.occupants) >= 1)
    )


def _is_reve_4a2_ready(state: GameState, tid: str) -> bool:
    if not state.is_tile_power_active(tid):
        return False
    ts = state.tiles[tid]
    occ = len(ts.occupants) + (1 if ts.tambour else 0)
    if tid == "#22":
        eff_occ22 = len(ts.occupants) if state.config.tambour_appel else occ
        if eff_occ22 < 1:
            return False
        has_src = state.reserve_pieges >= 1 or state.total_pieges_en_foret() >= 1
        f0, f1 = state.config.tile_frontier_seats("#22")
        has_dst = any(
            p.est_boisee_non_couverte and not p.piege
            for rs in (f0, f1)
            for p in state.rayons[rs].parcelles
        )
        return has_src and has_dst
    if tid == "#23":
        return occ == 2 and bool(_cheffe_eligible_targets(state))
    if tid == "#24":
        return ts.tambour
    return False


def run_step4a_engagement(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    state.etape = "4A_ENGAGEMENT"
    state.paravents_ouverts = True
    state.reset_bga_seq_actor()
    state.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
    _run_stepper_segment(state, agent, step_idx=3, stop_at_4a_sub="4A2_SIFFLEUR")
    _assert_invariants(state, invariant_hook, "4A.1")
    _run_stepper_segment(state, agent, step_idx=3, stop_at_4a_sub="4A3_GOV")
    _assert_invariants(state, invariant_hook, "4A.2")
    _run_stepper_segment(state, agent, step_idx=3, stop_at_4a_sub="4A4_LOOP")
    _assert_invariants(state, invariant_hook, "4A.3")
    _run_stepper_segment(state, agent, step_idx=3, stop_at_4a_sub="4A_DONE")
    state.concertation_cursor = None
    _assert_invariants(state, invariant_hook, "4A.4")


# --- Étape 4.B — L'Assaut (100 % automatique et déterministe sous v1_0_rc) ---


def _step4b_reve_col(
    state: GameState,
    col: int,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Temps 1 d'une case de l'Assaut : Rêve actif présent sur `col`."""
    cfg = state.config
    track_m = not state._fast_sim and cfg.track_metrics
    se = cfg.seat_of(PEUPLE_ENTITES)
    r_tid = state.reve_at(col)
    if r_tid is None:
        return
    ts = state.tiles[r_tid]
    places_prises = len(ts.occupants) + (1 if ts.tambour else 0)
    peut_oublier = (
        (len(ts.occupants) == 2)
        if cfg.tambour_appel
        else (places_prises == 2)
    )
    if places_prises >= 1:
        if cfg.oubli_case_entiere:
            zone_max = max_col_oubli_reve(cfg)
            if peut_oublier and col <= zone_max:
                # 1) Nettoyage préalable sur `col` des jetons dont le rayon est déjà rasé
                for ms in cfg.universal_seats:
                    ray_m = state.rayons[ms]
                    for mt in MACHINE_TYPES:
                        mach = ray_m.machine(mt)
                        if mach.track_col == col and ray_m.est_rase:
                            mach.track_col = 0
                            mach.jeton_boite = True
                            state.inc_clause("jeton_rayon_rase_remis_sac")
                            if track_m:
                                state.metrics.m_fate_rayon_rase += 1
                            state.add_phys_op(3, 1)

                # 2) Oubli collectif : toutes les machines présentes sur `col` (toute la table)
                targets = [
                    (ms, mt)
                    for ms in cfg.universal_seats
                    for mt in MACHINE_TYPES
                    if state.machine_of(ms, mt).track_col == col
                ]
                if targets:
                    entites_participent = se is not None and se in ts.occupants
                    esprit_actif = r_tid == "#26" and not cfg.is_tile_neutralized("#26")
                    for tm_s, tm_t in targets:
                        t_mach = state.machine_of(tm_s, tm_t)
                        t_mach.track_col = 0
                        state.bag.append(machine_piece(t_mach.peuple, tm_t))
                        if track_m:
                            state.metrics.m_fate_etouffe_reve += 1
                        state.add_phys_op(3, 1)
                        # Bonus Entités
                        if (
                            entites_participent
                            and state.reserve_anneaux >= 1
                            and not t_mach.retiree
                        ):
                            t_mach.anneaux += 1
                            state.reserve_anneaux -= 1
                            state.add_phys_op(3, 1)
                        # #26 L'Esprit aux Pas Inversés
                        if (
                            esprit_actif
                            and not t_mach.retiree
                            and reculer_machine(state, tm_s, tm_t)
                        ):
                            state.add_phys_op(3, 1)
                    if esprit_actif:
                        state.record_tile_activation("#26")
        elif peut_oublier:
            # Nettoyage préalable sur col..6 des jetons dont le rayon est déjà rasé
            for c in range(col, TRACK_LEN + 1):
                for ms in cfg.universal_seats:
                    ray_m = state.rayons[ms]
                    for mt in MACHINE_TYPES:
                        mach = ray_m.machine(mt)
                        if mach.track_col == c and ray_m.est_rase:
                            mach.track_col = 0
                            mach.jeton_boite = True
                            state.inc_clause("jeton_rayon_rase_remis_sac")
                            if track_m:
                                state.metrics.m_fate_rayon_rase += 1
                            state.add_phys_op(3, 1)

            # Veille de frontière : première machine de la frontière sur col..6
            f0, f1 = cfg.tile_frontier_seats(r_tid)
            f_seats = sorted(
                (f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]]
            )
            target: tuple[int, str] | None = None
            for c in range(col, TRACK_LEN + 1):
                for ms in f_seats:
                    for mt in MACHINE_TYPES:
                        if state.machine_of(ms, mt).track_col == c:
                            target = (ms, mt)
                            break
                    if target is not None:
                        break
                if target is not None:
                    break
            if target is not None:
                tm_s, tm_t = target
                t_mach = state.machine_of(tm_s, tm_t)
                t_mach.track_col = 0
                state.bag.append(machine_piece(t_mach.peuple, tm_t))
                if track_m:
                    state.metrics.m_fate_etouffe_reve += 1
                state.add_phys_op(3, 1)
                # Bonus Entités
                if (
                    se is not None
                    and se in ts.occupants
                    and state.reserve_anneaux >= 1
                    and not t_mach.retiree
                ):
                    t_mach.anneaux += 1
                    state.reserve_anneaux -= 1
                    state.add_phys_op(3, 1)
                # #26 L'Esprit aux Pas Inversés
                if (
                    r_tid == "#26"
                    and not cfg.is_tile_neutralized("#26")
                    and not t_mach.retiree
                ):
                    if reculer_machine(state, tm_s, tm_t):
                        state.add_phys_op(3, 1)
                    state.record_tile_activation("#26")

        # Glissement systématique : `places_prises` fois (1 si 1 place prise, 2 si 2 places prises)
        for _ in range(places_prises):
            if ts.status == STATUS_ACTIF:
                glisser_reve(state, r_tid)
                state.add_phys_op(3, 1)

        # Retour des éventuels occupants restants AVANT le Temps 2 de la même case
        for s in ts.occupants:
            _return_pawn_from_loc(state, s, ("TUILE", r_tid))
            state.add_phys_op(3, 1)
        ts.occupants.clear()
        if ts.tambour:
            ts.tambour = False
            state.tambour_en_reserve = True
            state.add_phys_op(3, 1)
    _assert_invariants(state, invariant_hook, f"4B.c{col}.T1")


def _step4b_collect_remaining(state: GameState, col: int) -> tuple[tuple[int, str], ...]:
    cfg = state.config
    return tuple(
        (ms, mt)
        for ms in cfg.universal_seats
        for mt in MACHINE_TYPES
        if state.machine_of(ms, mt).track_col == col
    )


def _step4b_resolve_machine(
    state: GameState,
    col: int,
    ms: int,
    mt: str,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Temps 2 pour un unique jeton Machine sur la case `col`."""
    cfg = state.config
    track_m = not state._fast_sim and cfg.track_metrics
    tac = state.tactic_at(col)
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    if mach.track_col != col:
        return
    if ray.est_rase:
        mach.track_col = 0
        mach.jeton_boite = True
        state.inc_clause("jeton_rayon_rase_remis_sac")
        if track_m:
            state.metrics.m_fate_rayon_rase += 1
        state.add_phys_op(3, 1)
        _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.rase")
        return

    # Pas 1 — Altérée ?
    if mach.anneaux >= 1:
        if ray.parcel(mach.pos).piege:
            state.inc_clause("alteration_prioritaire_sur_piege")
        mach.anneaux -= 1
        state.reserve_anneaux += 1
        reculer_machine(state, ms, mt)
        mach.track_col = 0
        state.bag.append(machine_piece(mach.peuple, mt))
        if track_m:
            state.metrics.m_fate_alteree += 1
        state.add_phys_op(3, 2)
        _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.alt")
        return

    # Pas 2 — Déplacement
    prev_pos = mach.pos
    avance_steps = tac.avance
    if (
        avance_steps > 1
        and state.is_tile_active_on_ray("#05", ms)
        and tile_caps_avance_to_one(cfg, "#05")
    ):
        avance_steps = 1
        state.record_tile_activation("#05")
    avancer_machine(state, ms, mt, avance_steps)
    if mach.pos != prev_pos:
        state.add_phys_op(3, 1)
    p = ray.parcel(mach.pos)

    # Pas 3 — Piégée ?
    if p.piege:
        p.piege = False
        state.reserve_pieges += 1
        state.inc_clause("piege_declenche")
        reculer_machine(state, ms, mt)
        mach.track_col = 0
        state.bag.append(machine_piece(mach.peuple, mt))
        if track_m:
            state.metrics.m_fate_piegee += 1
        state.add_phys_op(3, 2)
        _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.piege")
        return

    # Pas 4 — Combat (formule unique unifiée engine.regles.evaluate_combat)
    ev = evaluate_combat(state, ms, p.rang, tac)
    if ev.mod_seuil_annule:
        state.record_tile_activation("#18")
    if ev.bonus_guerriere > 0:
        state.record_tile_activation("#21")
    if ev.bonus_coeur > 0:
        state.record_tile_activation("#03")
    if ev.bonus_def_insecte > 0:
        state.record_tile_activation("#16")
    seuil = ev.seuil
    defense = ev.defense_totale

    if defense >= seuil:
        # PARADE
        if track_m:
            state.metrics.m_fate_parade += 1
        if not cfg.parade_maintien:
            atele_active = state.is_tile_active_on_ray(
                "#03", ms
            ) and tile_keeps_one_defender_on_parade(cfg, "#03")
            if atele_active and p.defenseurs:
                kept_owner = min(
                    p.defenseurs, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
                )
                kept_one = False
                for owner in p.defenseurs:
                    if owner == kept_owner and not kept_one:
                        kept_one = True
                    else:
                        _return_pawn_from_loc(state, owner, ("FORET", ms, p.rang))
                        state.add_phys_op(3, 1)
                p.defenseurs = [kept_owner]
                if p.duel and cfg.peuples[kept_owner] != PEUPLE_MAMMIFERES:
                    p.duel = False
                    state.duel_en_reserve = True
                    state.add_phys_op(3, 1)
                state.record_tile_activation("#03")
            else:
                for owner in p.defenseurs:
                    _return_pawn_from_loc(state, owner, ("FORET", ms, p.rang))
                    state.add_phys_op(3, 1)
                p.defenseurs.clear()
                if p.duel:
                    p.duel = False
                    state.duel_en_reserve = True
                    state.add_phys_op(3, 1)

        term_active = state.is_tile_active_on_ray(
            "#16", ms
        ) and tile_keeps_one_insect_on_parade(cfg, "#16")
        if p.insectes >= 1:
            if term_active:
                if p.insectes > 1:
                    state.add_phys_op(3, 1)
                state.reserve_insectes += p.insectes - 1
                p.insectes = 1
                state.record_tile_activation("#16")
            else:
                state.reserve_insectes += p.insectes
                p.insectes = 0
                state.add_phys_op(3, 1)

        if state.is_tile_active_on_ray(
            "#01", ms
        ) and tile_recoils_on_parade_only(cfg, "#01"):
            if reculer_machine(state, ms, mt):
                state.add_phys_op(3, 1)
            state.record_tile_activation("#01")

        mach.track_col = 0
        state.bag.append(machine_piece(mach.peuple, mt))
        state.add_phys_op(3, 1)
        doit_coucher = (cfg.parade_couche == "toute") or (
            cfg.parade_couche == "super" and defense > seuil
        )
        if doit_coucher and not mach.retiree and not mach.couchee:
            mach.couchee = True
            state.add_phys_op(3, 1)
            if track_m:
                state.metrics.m_parade_couche += 1
        if (
            cfg.parade_super_recul
            and defense > seuil
            and not mach.retiree
            and reculer_machine(state, ms, mt)
        ):
            state.add_phys_op(3, 1)
            if track_m:
                state.metrics.m_parade_recul += 1
        _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.parade")
    else:
        # PERCÉE
        mach.track_col = 0
        prot_ruche = (
            state.is_tile_active_on_ray("#19", ms)
            and tile_protects_souches_on_percee(cfg, "#19")
            and (p.insectes >= 1)
        )
        is_coeur = p.rang == 5
        has_patron = state.patron_ray == ms

        if is_coeur or has_patron:
            # Cas A — Coupe rase (fixe sur la 5e parcelle « Le Cœur » ou devant Le Patron)
            if track_m:
                state.metrics.m_fate_percee_coupe_rase += 1
                state.metrics.arbres_retires_coupe_rase += p.arbres_debout
                state.metrics.souches_retirees_coupe_rase += p.souches
            if is_coeur:
                state.inc_clause("coupe_rase_coeur")
            if has_patron:
                state.inc_clause("coupe_rase_patron")
            lost = p.arbres_debout + p.souches
            p.arbres_debout = 0
            p.souches = 0
            state.palets_retires += lost
            state.add_phys_op(3, max(1, lost))
            _vider_parcelle(state, ms, p.rang)
            if has_patron:
                state.patron_ray = None
                state.bag.append(PATRON_PIECE)
                state.add_phys_op(3, 1)
        else:
            # Cas B — Percée ordinaire
            if track_m:
                state.metrics.m_fate_percee_ordinaire += 1
            if mt == MACHINE_ABATTEUSE or cfg.undifferentiated_machines_probe:
                if p.arbres_debout >= 1:
                    if track_m:
                        state.metrics.arbres_couches_en_souches += p.arbres_debout
                    p.souches += p.arbres_debout
                    p.arbres_debout = 0
                    state.add_phys_op(3, 1)
                elif p.souches >= 1:
                    if not prot_ruche:
                        p.souches -= 1
                        state.palets_retires += 1
                        if track_m:
                            state.metrics.souches_retirees_ordinaire += 1
                        state.add_phys_op(3, 1)
                        if p.souches == 0:
                            _vider_parcelle(state, ms, p.rang)
                    else:
                        state.inc_clause("ruche_protection_souches_percee_zero")
                        state.record_tile_activation("#19")
            else:
                if p.souches >= 1:
                    if not prot_ruche:
                        if track_m:
                            state.metrics.souches_retirees_ordinaire += p.souches
                        state.palets_retires += p.souches
                        p.souches = 0
                        state.add_phys_op(3, 1)
                        if p.arbres_debout == 0:
                            _vider_parcelle(state, ms, p.rang)
                    else:
                        state.inc_clause("ruche_protection_souches_percee_zero")
                        state.record_tile_activation("#19")
                elif p.arbres_debout >= 1:
                    p.arbres_debout -= 1
                    state.palets_retires += 1
                    if track_m:
                        state.metrics.arbres_retires_ordinaire += 1
                    state.add_phys_op(3, 1)
                    if p.arbres_debout == 0:
                        _vider_parcelle(state, ms, p.rang)

            # #27 La Mère des Eaux Noires
            if (
                state.is_tile_power_active_on_ray("#27", ms)
                and not ray.est_rase
                and p.souches >= 1
                and state.reserve_anneaux >= 1
            ):
                mach.anneaux += 1
                state.reserve_anneaux -= 1
                state.record_tile_activation("#27")
                state.add_phys_op(3, 1)

        # Trace publique de Percée (toujours posée jusqu'au Ménage)
        mach.track_col = 0
        ray.jetons_percee.append(machine_piece(mach.peuple, mt))
        state.add_phys_op(3, 1)
        _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.percee")

    # #01 Le Caïman noir (Volet 3B : Recul après tout Combat sur sa frontière)
    if (
        not ray.est_rase
        and not mach.retiree
        and state.is_tile_active_on_ray("#01", ms)
        and tile_recoils_after_combat(cfg, "#01")
    ):
        if reculer_machine(state, ms, mt):
            state.add_phys_op(3, 1)
            state.record_tile_activation("#01")
        _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.caiman")


def _step4b_finalize_bilan(
    state: GameState,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    cfg = state.config
    if cfg.clairiere:
        _bilan_apres_assaut(state)
        _assert_invariants(state, invariant_hook, "4B.bilan")



def run_step4b_assaut(
    state: GameState,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Résout intégralement l'Étape 4.B sans jamais solliciter d'agent."""
    state.etape = "4B_ASSAUT"
    for col in range(1, TRACK_LEN + 1):
        _step4b_reve_col(state, col, invariant_hook=invariant_hook)
        for ms, mt in _step4b_collect_remaining(state, col):
            _step4b_resolve_machine(state, col, ms, mt, invariant_hook=invariant_hook)
    _step4b_finalize_bilan(state, invariant_hook=invariant_hook)


# --- Étape 5 — L'Accalmie, Victoires anticipées & Ménage / Décompte final ---


def list_accalmie_actions(state: GameState, seat: int) -> tuple[Action, ...]:
    """Liste exacte des actions d'Accalmie légales pour `seat`."""
    cfg = state.config
    peuple = cfg.peuples[seat]
    actions: list[Action] = [("PASSER",)]

    # 1) ENRACINER(tile_id, pawn_loc_type, pawn_seat_or_tile, pawn_rang)
    for tid in cfg.active_tiles:
        td = CATALOG_30_TILES[tid]
        ts = state.tiles[tid]
        if td.gouverneur != peuple or ts.status != STATUS_ACTIF:
            continue
        if td.famille == FAMILLE_REVE:
            continue
        if ts.in_bag or ts.lent_mini_to_seat is not None:
            continue
        # Chercher un Défenseur propre sur la tuile ou sur un rayon de sa frontière
        if seat in ts.occupants:
            actions.append(("ENRACINER", tid, "TUILE", 0, 0))
        f0, f1 = cfg.tile_frontier_seats(tid)
        for rs in sorted((f0, f1), key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]]):
            for p in state.rayons[rs].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    actions.append(("ENRACINER", tid, "FORET", rs, p.rang))

    # 2) INFILTRER(seat_ray, rang) — interdit pour une Mini-Tuile seule
    if not cfg.forbid_infiltrer and not state.infiltre_in_bag[seat]:
        for rs in cfg.universal_seats:
            for p in state.rayons[rs].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    mini_here = (
                        1
                        if any(
                            t.status == STATUS_ACTIF
                            and t.lent_mini_to_seat == seat
                            and not t.lent_mini_in_hand
                            and t.lent_mini_loc == ("FORET", rs, p.rang)
                            for t in state.tiles.values()
                        )
                        else 0
                    )
                    if p.defenseurs.count(seat) > mini_here:
                        actions.append(("INFILTRER", rs, p.rang))

    # 3) TENDRE_PIEGE(pawn_r, pawn_p, src_piege, dst_r, dst_p) (REPTILES uniquement)
    if peuple == PEUPLE_REPTILES:
        pawn_locs = [
            (rs, p.rang)
            for rs in cfg.universal_seats
            for p in state.rayons[rs].parcelles
            if p.est_boisee and seat in p.defenseurs
        ]
        if pawn_locs:
            sources: list[Any] = []
            if state.reserve_pieges >= 1:
                sources.append("RESERVE")
            for sr in cfg.universal_seats:
                for sp in state.rayons[sr].parcelles:
                    if sp.piege:
                        sources.append((sr, sp.rang))
            dsts = [
                (dr, dp.rang)
                for dr in cfg.universal_seats
                for dp in state.rayons[dr].parcelles
                if dp.est_boisee_non_couverte and not dp.piege
            ]
            for pr, pp in pawn_locs:
                for src in sources:
                    for dr, dp in dsts:
                        actions.append(("TENDRE_PIEGE", pr, pp, src, dr, dp))

    return tuple(actions)


def apply_accalmie_action(
    state: GameState, seat: int, act: Action, *, automatic: bool = False
) -> None:
    track_m = not state._fast_sim and state.config.track_metrics
    kind = str(act[0])
    if kind == "PASSER":
        if track_m:
            ac = state.metrics.accalmie_counts
            ac["PASSER"] = ac.get("PASSER", 0) + 1
        return
    if kind == "ENRACINER":
        _, tid, loc_type, rs, rang = act
        if loc_type == "TUILE":
            ts_src = state.tiles[str(tid)]
            ts_src.occupants.remove(seat)
            if not ts_src.occupants:
                ts_src.vigil_pawn = False
            _return_pawn_from_loc(state, seat, ("TUILE", str(tid)))
        else:
            state.rayons[int(rs)].parcel(int(rang)).defenseurs.remove(seat)
            _return_pawn_from_loc(state, seat, ("FORET", int(rs), int(rang)))
        enraciner_tuile(state, str(tid), reason="dernier" if automatic else "accalmie")
        if track_m and automatic:
            state.metrics.automatic_roots += 1
        elif track_m:
            ac = state.metrics.accalmie_counts
            ac["ENRACINER"] = ac.get("ENRACINER", 0) + 1
        return
    if kind == "INFILTRER":
        _, rs, rang = act
        state.rayons[int(rs)].parcel(int(rang)).defenseurs.remove(seat)
        state.infiltre_in_bag[seat] = True
        state.bag.append(infiltre_piece(state.config.peuples[seat]))
        if track_m:
            ac = state.metrics.accalmie_counts
            ac["INFILTRER"] = ac.get("INFILTRER", 0) + 1
        return
    if kind == "TENDRE_PIEGE":
        _, pr, pp, src, dr, dp = act
        state.rayons[int(pr)].parcel(int(pp)).defenseurs.remove(seat)
        _return_pawn_from_loc(state, seat, ("FORET", int(pr), int(pp)))
        if src == "RESERVE":
            state.reserve_pieges -= 1
        else:
            sr, sp = src
            state.rayons[int(sr)].parcel(int(sp)).piege = False
        state.rayons[int(dr)].parcel(int(dp)).piege = True
        if track_m:
            ac = state.metrics.accalmie_counts
            ac["TENDRE_PIEGE"] = ac.get("TENDRE_PIEGE", 0) + 1
        return
    raise ValueError(f"Action d'Accalmie inconnue : {act!r}")


def _finalize_5a_triomphe(state: GameState) -> GameResult | None:
    triomphe = check_triomphe_outcome(state)
    if triomphe is not None and state.triomphe_snapshot is None:
        if state.tour == 7:
            state.inc_clause("triomphe_tour_7")
        tri_res = build_triomphe_result(state, triomphe)
        state.triomphe_snapshot = tri_res
        state.potential_repousse_score_at_triomphe = compute_final_scoring(
            state
        ).score_final
        state.ray_trees_at_triomphe = tuple(r.total_arbres() for r in state.rayons)
        state.ray_razed_at_triomphe = tuple(r.est_rase for r in state.rayons)
        if state.config.track_metrics and not state._fast_sim:
            state.metrics_at_triomphe = state.metrics.clone()
            state.clause_counters_at_triomphe = dict(state.clause_counters)
        if not state.config.continue_after_triomphe:
            state.result = tri_res
            return tri_res
    return None


def run_step5b_end_of_turn_constructions(state: GameState, agent: Agent) -> None:
    """Exécute les constructions de fin de tour (Piste 1, Tours 1 à 6 uniquement)."""
    if not state.config.build_end_of_turn:
        return
    if all(state.col_sombre):
        if not state._fast_sim and state.config.track_metrics:
            orphan = 0
            for ts in state.tiles.values():
                if ts.status == STATUS_A_CONSTRUIRE:
                    orphan += len(ts.occupants) + (1 if ts.tambour else 0)
            state.metrics.orphan_build_pawns += orphan
        return
    state.etape = "5B_MENAGE"
    state.paravents_ouverts = True
    state.reset_bga_seq_actor()
    state.concertation_cursor = ConcertationCursor(phase="5B_BUILD_GOV", idx=0)
    _run_stepper_segment(state, agent, step_idx=2, stop_at_4a_sub=None)
    state.concertation_cursor = None
    if not state._fast_sim and state.config.track_metrics:
        orphan = 0
        for ts in state.tiles.values():
            if ts.status == STATUS_A_CONSTRUIRE:
                orphan += len(ts.occupants) + (1 if ts.tambour else 0)
        state.metrics.orphan_build_pawns += orphan


def _capture_turn_snapshot(state: GameState, defs_before_5a: int) -> tuple[float, ...]:
    """Photographie neutre de 34 grandeurs physiques du plateau en fin de tour."""
    cfg = state.config
    n = cfg.n_players
    rayons = state.rayons
    tot_init = float(cfg.total_initial_palets)
    tot_arbres = state.total_arbres()
    pot_score = compute_final_scoring(state).score_final
    tot_souches = state.total_souches()
    empty_parcels = sum(
        1
        for r in rayons
        for p in r.parcelles
        if (p.arbres_debout + p.souches) == 0
    )
    ray_trees = [r.total_arbres() for r in rayons]
    min_trees = min(ray_trees)
    all_ge1 = 1.0 if all(t >= 1 for t in ray_trees) else 0.0
    all_ge3 = 1.0 if all(t >= 3 for t in ray_trees) else 0.0

    non_razed = [r for r in rayons if not r.est_rase]
    if non_razed:
        inv_nr = 1.0 / float(len(non_razed))
        mean_ab = sum(r.abatteuse.pos for r in non_razed) * inv_nr
        mean_bu = sum(r.bulldozer.pos for r in non_razed) * inv_nr
    else:
        mean_ab = 0.0
        mean_bu = 0.0

    m_p4_p5 = 0
    m_at_p5 = 0
    altered_cnt = 0
    anneaux_board = 0
    for r in rayons:
        for m in (r.abatteuse, r.bulldozer):
            if not m.retiree:
                if m.pos >= 4:
                    m_p4_p5 += 1
                if m.pos == 5:
                    m_at_p5 += 1
                if m.anneaux >= 1:
                    altered_cnt += 1
                    anneaux_board += m.anneaux

    percees_tot = sum(len(r.jetons_percee) for r in rayons)
    zero_percee_table = 1.0 if percees_tot == 0 else 0.0
    zero_percee_animal = (
        1.0
        if all(len(r.jetons_percee) == 0 for r in rayons if r.peuple in PEUPLES_ANIMAUX)
        else 0.0
    )
    zero_percee_onirique = (
        1.0
        if all(len(r.jetons_percee) == 0 for r in rayons if r.peuple in PEUPLES_ONIRIQUES)
        else 0.0
    )
    pat_r = state.patron_ray
    pat_unb = (
        1.0 if (pat_r is not None and len(rayons[pat_r].jetons_percee) == 0) else 0.0
    )
    pat_neigh_unb = (
        1.0
        if (
            pat_r is not None
            and len(rayons[pat_r].jetons_percee) == 0
            and len(rayons[(pat_r - 1) % n].jetons_percee) == 0
            and len(rayons[(pat_r + 1) % n].jetons_percee) == 0
        )
        else 0.0
    )

    g_act = g_rep = r_act = r_rep = n_act = n_rep = 0
    reves_prog = 0
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        st_t = ts.status
        if st_t not in (STATUS_ACTIF, STATUS_EN_REPOUSSE):
            continue
        fam = CATALOG_30_TILES[tid].famille
        if fam == FAMILLE_GARDIEN:
            if st_t == STATUS_ACTIF:
                g_act += 1
            else:
                g_rep += 1
        elif fam == FAMILLE_REVE:
            if st_t == STATUS_ACTIF:
                r_act += 1
                if ts.reve_col > 0:
                    reves_prog += 7 - ts.reve_col
            else:
                r_rep += 1
        else:
            if st_t == STATUS_ACTIF:
                n_act += 1
            else:
                n_rep += 1
    built_cum = g_act + g_rep + r_act + r_rep + n_act + n_rep

    return (
        float(state.tour),
        100.0 * float(tot_arbres) / tot_init,
        100.0 * float(pot_score) / tot_init,
        float(tot_souches),
        float(empty_parcels),
        float(min_trees),
        all_ge1,
        all_ge3,
        mean_ab,
        mean_bu,
        float(m_p4_p5),
        1.0 if m_at_p5 == 0 else 0.0,
        1.0 if m_p4_p5 == 0 else 0.0,
        float(altered_cnt),
        float(anneaux_board),
        float(percees_tot),
        zero_percee_table,
        zero_percee_animal,
        zero_percee_onirique,
        pat_unb,
        pat_neigh_unb,
        float(state.total_pieges_en_foret()),
        float(state.total_insectes_en_foret()),
        float(defs_before_5a),
        float(len(state.bag)),
        float(sum(1 for x in state.infiltre_in_bag if x)),
        100.0 * float(built_cum) / float(2 * n),
        float(g_act),
        float(g_rep),
        float(r_act),
        float(r_rep),
        float(reves_prog),
        float(n_act),
        float(n_rep),
    )


def _auto_enraciner_end_of_tour7(state: GameState) -> None:
    """Enracinement automatique de formalité en fin de Tour 7 (0 pause BGA)."""
    cfg = state.config
    while state.total_souches() > compute_final_scoring(state).symboles:
        did_any = False
        for seat in cfg.universal_seats:
            if state.total_souches() <= compute_final_scoring(state).symboles:
                return
            peuple = cfg.peuples[seat]
            for tid in cfg.active_tiles:
                td = CATALOG_30_TILES[tid]
                if td.gouverneur != peuple or td.famille == FAMILLE_REVE:
                    continue
                ts = state.tiles[tid]
                if (
                    ts.status != STATUS_ACTIF
                    or ts.in_bag
                    or ts.lent_mini_to_seat is not None
                ):
                    continue
                enr_act: Action | None = None
                if seat in ts.occupants:
                    enr_act = ("ENRACINER", tid, "TUILE", 0, 0)
                else:
                    f0, f1 = cfg.tile_frontier_seats(tid)
                    for rs in sorted(
                        (f0, f1), key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]]
                    ):
                        for p in state.rayons[rs].parcelles:
                            if p.est_boisee and seat in p.defenseurs:
                                mini_here = (
                                    1
                                    if any(
                                        t.status == STATUS_ACTIF
                                        and t.lent_mini_to_seat == seat
                                        and not t.lent_mini_in_hand
                                        and t.lent_mini_loc == ("FORET", rs, p.rang)
                                        for t in state.tiles.values()
                                    )
                                    else 0
                                )
                                if p.defenseurs.count(seat) > mini_here:
                                    enr_act = ("ENRACINER", tid, "FORET", rs, p.rang)
                                    break
                        if enr_act is not None:
                            break
                if enr_act is not None:
                    apply_accalmie_action(state, seat, enr_act, automatic=True)
                    state.add_phys_op(4, 1)
                    did_any = True
                    if state.total_souches() <= compute_final_scoring(state).symboles:
                        return
        if not did_any:
            return


def finish_accalmie(
    state: GameState,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult | None:
    """Point de passage commun avant la construction tardive ou le décompte."""
    if state.config.clairiere:
        # La Clairière aux Racines : le Bilan et le Dernier Enracinement ont eu lieu après l'Assaut
        _assert_invariants(state, invariant_hook, "5A")
        return state.result
    if all(state.col_sombre):
        _auto_enraciner_end_of_tour7(state)
    _assert_invariants(state, invariant_hook, "5A")
    return _finalize_5a_triomphe(state)


def run_step5a_accalmie(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult | None:
    """Exécute 5.A (concertation ouverte) et vérifie les Victoires anticipées (Tours 1 à 6)."""
    track_m = not state._fast_sim and state.config.track_metrics
    defs_before_5a = 0
    if track_m:
        defs_before_5a = sum(
            len(p.defenseurs) for r in state.rayons for p in r.parcelles
        ) + sum(
            len(ts.occupants)
            for tid, ts in state.tiles.items()
            if ts.status == STATUS_ACTIF
            and CATALOG_30_TILES[tid].famille == FAMILLE_GARDIEN
        )
    state.etape = "5A_ACCALMIE"
    state.paravents_ouverts = True
    if state.config.clairiere and (state.result is not None or all(state.col_sombre)):
        # La Clairière aux Racines : le chantier s'est arrêté après l'Assaut (fin anticipée ou
        # Tour 7). Ni Accalmie, ni Constructions de fin de tour.
        state.concertation_cursor = None
        _assert_invariants(state, invariant_hook, "5A")
        if track_m:
            state.metrics.turn_snapshots.append(_capture_turn_snapshot(state, defs_before_5a))
        return state.result
    state.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
    had_choice = False
    while True:
        dec = _advance_stepper(
            state, stop_at_4a_sub="5B_BUILD_INIT", auto_run_4b=False
        )
        if dec is None:
            break
        had_choice = True
        act = agent.choose_accalmie_action(
            state.make_observation(dec.seat), dec.choices
        )
        if act not in dec.choices:
            raise ValueError(
                f"Action d'Accalmie illégale pour siège {dec.seat} : {act!r}"
            )
        _apply_stepper_choice_raw(state, dec, act)

    if had_choice:
        state.add_bga_simul_pause(4, 1)
    state.concertation_cursor = None
    tri_res = finish_accalmie(state, invariant_hook=invariant_hook)
    if tri_res is not None:
        if track_m:
            state.metrics.turn_snapshots.append(
                _capture_turn_snapshot(state, defs_before_5a)
            )
        return tri_res
    if state.config.build_end_of_turn:
        run_step5b_end_of_turn_constructions(state, agent)
        _assert_invariants(state, invariant_hook, "5B_BUILD")
    if track_m:
        state.metrics.turn_snapshots.append(
            _capture_turn_snapshot(state, defs_before_5a)
        )
    return None


def run_step5b_menage_ou_decompte(
    state: GameState,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult | None:
    """Exécute 5.B : Décompte final si fin Tour 7 sans Triomphe, sinon Ménage complet."""
    state.etape = "5B_MENAGE"
    if all(state.col_sombre):
        res = compute_final_scoring(state)
        if state.config.track_metrics and not state._fast_sim:
            ts25 = state.tiles.get("#25")
            if (
                ts25 is not None
                and not state.config.is_tile_neutralized("#25")
                and ts25.status in (STATUS_ACTIF, STATUS_EN_REPOUSSE)
                and state.total_insectes_en_foret() > 0
            ):
                state.record_tile_activation("#25")
            ts29 = state.tiles.get("#29")
            if (
                ts29 is not None
                and not state.config.is_tile_neutralized("#29")
                and ts29.status in (STATUS_ACTIF, STATUS_EN_REPOUSSE)
            ):
                state.record_tile_activation("#29")
        state.result = res
        _assert_invariants(state, invariant_hook, "5B_FINAL")
        return res

    # 1) Retour de tous les Défenseurs en forêt (toute Mini-Tuile encore déployée revient Active sur sa frontière)
    for r in state.rayons:
        for p in r.parcelles:
            for owner in p.defenseurs:
                _return_pawn_from_loc(state, owner, ("FORET", r.seat, p.rang))
                state.add_phys_op(4, 1)
            p.defenseurs.clear()
            if p.duel:
                p.duel = False
                state.duel_en_reserve = True
                state.add_phys_op(4, 1)
    # 1bis) Retour des occupants sur les tuiles non en veille, puis prêt de la Mini-Tuile en veille (#07 Le Tapir)
    # La Clairière aux Racines : une Mini-Tuile occupée n'est rangée que si la Veillée était formée
    # au Bilan de ce tour
    ranger_les_places = not state.config.clairiere or state.veillee_au_bilan
    state.veillee_au_bilan = False
    vigil_tiles: list[TileState] = []
    for tid, ts in state.tiles.items():
        if ts.status == STATUS_ACTIF and ts.vigil_pawn and len(ts.occupants) == 1:
            vigil_tiles.append(ts)
            continue
        if ts.status == STATUS_EN_REPOUSSE and ts.occupants:
            for owner in ts.occupants:
                _return_pawn_from_loc(state, owner, ("TUILE", tid))
                state.add_phys_op(4, 1)
            ts.occupants.clear()
            if ranger_les_places:
                ts.repousse_epuisee = True
                if not state._fast_sim and state.config.track_metrics:
                    state.metrics.exhausted_sanctuaries += 1
        else:
            for owner in ts.occupants:
                _return_pawn_from_loc(state, owner, ("TUILE", tid))
                state.add_phys_op(4, 1)
            ts.occupants.clear()
        ts.vigil_pawn = False
        if ts.tambour:
            ts.tambour = False
            state.tambour_en_reserve = True
            state.add_phys_op(4, 1)
    for ts in vigil_tiles:
        holder = ts.occupants.pop()
        state.hands[holder] += 1
        ts.vigil_pawn = False
        ts.lent_mini_to_seat = holder
        ts.lent_mini_in_hand = True
        ts.lent_mini_loc = None
        state.add_phys_op(4, 2)

    # 2) Retour au sac (ou boîte si rayon rasé) des jetons de Percée et du Patron
    for r in state.rayons:
        if r.jetons_percee:
            state.add_phys_op(4, len(r.jetons_percee))
            if r.est_rase:
                for jp in r.jetons_percee:
                    r.machine(jp.subtype or "").jeton_boite = True
            else:
                state.bag.extend(r.jetons_percee)
            r.jetons_percee.clear()
    if state.patron_ray is not None:
        state.patron_ray = None
        state.bag.append(PATRON_PIECE)
        state.add_phys_op(4, 1)

    # 3) Horloge : retourner sur face sombre la case claire la plus à droite
    for idx in range(TRACK_LEN - 1, -1, -1):
        if not state.col_sombre[idx]:
            state.col_sombre[idx] = True
            state.add_phys_op(4, 1)
            break

    state.paravents_ouverts = False
    state.tisseur_actif_debut_tour = False
    state.concertation_cursor = None
    state.tour += 1
    _assert_invariants(state, invariant_hook, "5B")
    return None


def reconstruct_open_state(obs: PlayerObservation) -> GameState:
    """Reconstruit un GameState rapide exact à partir d'une PlayerObservation à paravents ouverts."""
    if not obs.paravents_ouverts:
        raise ValueError(
            "reconstruct_open_state exige une observation à paravents ouverts"
        )
    cfg = config_de_simulation(obs.config)
    st = GameState(cfg, _empty=True)
    st._fast_sim = True
    st.tour = obs.tour
    st.etape = obs.etape
    st.wave = obs.wave
    st.paravents_ouverts = True
    st.tisseur_actif_debut_tour = obs.tisseur_actif_debut_tour
    st.col_sombre = list(obs.col_sombre)

    rayons: list[RayonState] = []
    for ro in obs.rayons:
        parcelles = [
            ParcelState(
                rang=po.rang,
                chiffre_grave=po.chiffre_grave,
                arbres_debout=po.arbres_debout,
                souches=po.souches,
                defenseurs=list(po.defenseurs),
                duel=po.duel,
                piege=po.piege,
                insectes=po.insectes,
                nids=(
                    list(po.nids)
                    if po.nids
                    else ([po.nid_id] if po.nid_id is not None else [])
                ),
                matamata_couvre=po.matamata_couvre,
            )
            for po in ro.parcelles
        ]
        ab = ro.abatteuse
        bu = ro.bulldozer
        rayons.append(
            RayonState(
                seat=ro.seat,
                peuple=ro.peuple,
                parcelles=parcelles,
                abatteuse=MachineState(
                    peuple=ab.peuple,
                    mtype=ab.mtype,
                    pos=ab.pos,
                    retiree=ab.retiree,
                    anneaux=ab.anneaux,
                    track_col=ab.track_col,
                    captive_anaconda=ab.captive_anaconda,
                    jeton_boite=ab.jeton_boite,
                    couchee=ab.couchee,
                ),
                bulldozer=MachineState(
                    peuple=bu.peuple,
                    mtype=bu.mtype,
                    pos=bu.pos,
                    retiree=bu.retiree,
                    anneaux=bu.anneaux,
                    track_col=bu.track_col,
                    captive_anaconda=bu.captive_anaconda,
                    jeton_boite=bu.jeton_boite,
                    couchee=bu.couchee,
                ),
                est_rase=ro.est_rase,
                jetons_percee=list(ro.jetons_percee),
            )
        )
    st.rayons = rayons

    tiles: dict[str, TileState] = {}
    for to in obs.tiles:
        tiles[to.tile_id] = TileState(
            tile_id=to.tile_id,
            status=to.status,
            occupants=list(to.occupants),
            tambour=to.tambour,
            reve_col=to.reve_col,
            nid_pos=to.nid_pos,
            matamata_pos=to.matamata_pos,
            in_bag=to.in_bag,
            drawn_by_seat=to.drawn_by_seat,
            anaconda_captive_piece=to.anaconda_captive_piece,
            anaconda_has_piege=to.anaconda_has_piege,
            vigil_pawn=to.vigil_pawn,
            lent_mini_to_seat=to.lent_mini_to_seat,
            lent_mini_in_hand=to.lent_mini_in_hand,
            lent_mini_loc=to.lent_mini_loc,
            repousse_epuisee=to.repousse_epuisee,
        )
    st.tiles = tiles

    seat_draws: list[SeatDrawState] = []
    for sd_obs in obs.seat_draws:
        seat_draws.append(
            SeatDrawState(
                drawn_piece=sd_obs.revealed_piece,
                dice=sd_obs.dice,
                infiltre_returned_owner=sd_obs.infiltre_returned_owner,
                patron_drawn_this_turn=sd_obs.patron_drawn_this_turn,
            )
        )
        dp = sd_obs.revealed_piece
        if dp is not None and dp.kind == PIECE_KIND_MINI_TUILE:
            for tid, ts in tiles.items():
                if CATALOG_30_TILES[tid].bag_piece == dp.subtype:
                    ts.drawn_by_seat = sd_obs.seat
                    break
    st.seat_draws = seat_draws

    st.hands = list(obs.hands)
    st.infiltre_in_bag = list(obs.infiltre_absent_seats)
    st.wave1_available = [False] * cfg.n_players
    st.wave2_available = [False] * cfg.n_players
    st.patron_ray = obs.patron_ray
    st.duel_en_reserve = obs.duel_en_reserve
    st.tambour_en_reserve = obs.tambour_en_reserve
    st.reserve_pieges = obs.reserve_pieges
    st.reserve_anneaux = obs.reserve_anneaux
    st.reserve_insectes = obs.reserve_insectes
    st.palets_retires = (
        cfg.total_initial_palets - st.total_arbres() - st.total_souches()
    )
    st.result = None
    # Après une fin anticipée, l'état reconstruit ne porte qu'un rappel de cette fin antérieure,
    # sans son décompte : `fin_prononcee_ici()` le distingue d'une fin prononcée en simulation.
    st.triomphe_snapshot = (
        build_triomphe_result(st, OUTCOME_TRIOMPHE_EVEIL)
        if obs.post_triomphe
        else None
    )
    st.potential_repousse_score_at_triomphe = None
    st.veillee_au_bilan = obs.veillee_au_bilan
    st.ray_trees_at_triomphe = None
    st.ray_razed_at_triomphe = None
    st.concertation_cursor = obs.concertation_cursor
    st.turn_cursor = (
        obs.candidat_turn_cursor.clone()
        if (
            cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
            and obs.candidat_turn_cursor is not None
        )
        else None
    )
    st.couches = (
        list(obs.couches_par_secteur)
        if obs.couches_par_secteur
        else [0] * len(cfg.peuples)
    )
    st.surplus_debout = (
        list(obs.surplus_debout)
        if obs.surplus_debout
        else [0] * len(cfg.peuples)
    )
    if (
        cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
        and obs.central_card_id is not None
        and obs.central_remaining is not None
        and obs.central_initial_steps is not None
    ):
        from engine.fin_alternative import FIN_ALTERNATIVE_CARDS, CentralTrackState

        _cdef = FIN_ALTERNATIVE_CARDS[obs.central_card_id]
        st.central_track = CentralTrackState(
            card_id=_cdef.card_id,
            famille=_cdef.famille,
            jumelle_id=_cdef.jumelle_id,
            initial_steps=int(obs.central_initial_steps),
            remaining=int(obs.central_remaining),
        )
    else:
        st.central_track = None
    if (
        obs.central_bis_card_id is not None
        and obs.central_bis_remaining is not None
        and obs.central_bis_initial_steps is not None
    ):
        from engine.fin_alternative import FIN_ALTERNATIVE_CARDS as _FAC
        from engine.fin_alternative import CentralTrackState as _CTS

        _bdef = _FAC[obs.central_bis_card_id]
        st.central_track_bis = _CTS(
            card_id=_bdef.card_id,
            famille=_bdef.famille,
            jumelle_id=_bdef.jumelle_id,
            initial_steps=int(obs.central_bis_initial_steps),
            remaining=int(obs.central_bis_remaining),
        )
    else:
        st.central_track_bis = None
    st.palets_retires = int(obs.palets_retires)
    st.protection = {t: (int(s), bool(m)) for t, s, m in obs.protection}
    st.proteges_foret = dict(obs.proteges_foret)
    st.marqueurs = list(obs.marqueurs) if obs.marqueurs else [0] * cfg.n_players
    st.proteges_sieges = {k: list(v) for k, v in obs.proteges_sieges}
    st.fins = None if obs.fins is None else FinsState.from_obs(obs.fins)
    st.fact_journal = None
    st.candidat_machine_flags = (
        {k: set(v) for k, v in obs.candidat_machine_flags}
        if (
            cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
            and obs.candidat_machine_flags
        )
        else {}
    )
    st.candidat_parcel_bonus = (
        dict(obs.candidat_parcel_bonus)
        if (
            cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
            and obs.candidat_parcel_bonus
        )
        else {}
    )
    st.candidat_coupes_rases = 0
    st.caiman_pos = obs.caiman_pos
    st.candidat_matamata_pos = obs.candidat_matamata_pos
    st.candidat_anaconda_machine = obs.candidat_anaconda_machine
    st.candidat_decompte_bonus = 0
    st.candidat_suppress_central_stop = False
    st.candidat_pending_projection = None
    st.projected_t7_result = None
    st.projected_t7_metrics = None
    st.projected_t7_ray_trees = None
    st.projected_t7_ray_razed = None
    st.metrics = GameMetrics()
    st.metrics_at_triomphe = None
    st.clause_counters_at_triomphe = None
    st.clause_counters = {}
    st.public_history = []
    st.log = []

    # Reconstitution exacte du sac (aucune pioche entre 2.D et 5.B)
    present_set = set(cfg.peuples)
    active_bag_subtypes = {
        CATALOG_30_TILES[tid].bag_piece
        for tid, ts in tiles.items()
        if ts.in_bag and CATALOG_30_TILES[tid].bag_piece is not None
    }
    in_bag_inf_peuples = {
        cfg.peuples[s] for s, absent in enumerate(st.infiltre_in_bag) if absent
    }
    used_ids: set[int] = set()
    for ro in obs.rayons:
        for jp in ro.jetons_percee:
            used_ids.add(jp.piece_id)
        for m in (ro.abatteuse, ro.bulldozer):
            if m.track_col > 0 or m.captive_anaconda or m.jeton_boite:
                used_ids.add(machine_piece(m.peuple, m.mtype).piece_id)
    for sd in seat_draws:
        if sd.drawn_piece is not None:
            used_ids.add(sd.drawn_piece.piece_id)

    bag: list[BagPiece] = []
    for bp in CANONICAL_21_BAG_PIECES:
        if bp.piece_id in used_ids:
            continue
        if bp.kind == PIECE_KIND_MACHINE:
            if bp.peuple in present_set:
                bag.append(bp)
        elif bp == PATRON_PIECE:
            if st.patron_ray is None:
                bag.append(bp)
        elif bp.kind == PIECE_KIND_INFILTRE:
            if bp.peuple in in_bag_inf_peuples:
                bag.append(bp)
        elif (
            bp.kind == PIECE_KIND_MINI_TUILE
            and bp.subtype in active_bag_subtypes
        ):
            bag.append(bp)
    st.bag = bag
    return st


# --- Stepper déterministe de Concertation (3 -> 4.A -> 4.B auto -> 5.A) ---


def _build_init_or_auto(
    state: GameState,
    tile_id: str,
    pending: tuple[str, ...],
    return_phase: str,
    idx: int,
) -> ConcertationDecision | None:
    cfg = state.config
    ts = state.tiles[tile_id]
    td = CATALOG_30_TILES[tile_id]
    if ts.status != STATUS_A_CONSTRUIRE:
        return _finish_build_tile(state, pending, return_phase, idx, did_build=False)

    for s in ts.occupants:
        _return_pawn_from_loc(state, s, ("TUILE", tile_id))
        state.add_phys_op(2, 1)
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True
        state.add_phys_op(2, 1)

    gov_seat = cfg.seat_of(td.gouverneur)
    assert gov_seat is not None

    if td.famille == FAMILLE_GARDIEN:
        ts.status = STATUS_ACTIF
        state.record_tile_built(tile_id)
        state.add_phys_op(2, 1)
        return _finish_build_tile(state, pending, return_phase, idx, did_build=True)

    if td.famille == FAMILLE_REVE:
        free_cols = [c for c in range(1, TRACK_LEN + 1) if state.reve_at(c) is None]
        if not free_cols:
            ts.status = STATUS_EN_REPOUSSE
            ts.reve_col = 0
            state.inc_clause("piste_reves_pleine_repousse_directe")
            state.record_tile_built(tile_id)
            state.record_tile_rooted(tile_id, reason="piste_pleine")
            state.add_phys_op(2, 1)
            return _finish_build_tile(state, pending, return_phase, idx, did_build=True)
        if (
            tile_id == "#28"
            and not cfg.is_tile_neutralized("#28")
            and len(free_cols) > 1
        ):
            opts = tuple(("COL", c) for c in free_cols)
            state.concertation_cursor = ConcertationCursor(
                phase="BUILD_TILE",
                idx=idx,
                pending_tiles=pending,
                active_tile=tile_id,
                sub_step=1,
                return_phase=return_phase,
            )
            return ConcertationDecision(
                seat=gov_seat,
                callback_kind="OPTION",
                context="STEP3_SIFFLEUR_COL",
                tile_id="#28",
                choices=opts,
            )
        ts.status = STATUS_ACTIF
        ts.reve_col = max(free_cols)
        state.record_tile_built(tile_id)
        state.add_phys_op(2, 1)
        return _finish_build_tile(state, pending, return_phase, idx, did_build=True)

    # FAMILLE_NID
    f0, f1 = cfg.tile_frontier_seats(tile_id)
    eligible = [
        (r_seat, p.rang)
        for r_seat in sorted((f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]])
        for p in state.rayons[r_seat].parcelles
        if p.est_boisee_non_couverte and p.nid_id is None
    ]
    if not eligible:
        ts.status = STATUS_A_CONSTRUIRE
        state.inc_clause("nid_non_posable_faute_parcelle")
        return _finish_build_tile(state, pending, return_phase, idx, did_build=False)
    if len(eligible) == 1:
        nr, np = eligible[0]
        ts.status = STATUS_ACTIF
        ts.nid_pos = (nr, np)
        state.rayons[nr].parcel(np).nid_id = tile_id
        state.record_tile_built(tile_id)
        state.add_phys_op(2, 1)
        return _finish_build_tile(state, pending, return_phase, idx, did_build=True)
    opts = tuple(("PARCELLE", r, p) for r, p in eligible)
    state.concertation_cursor = ConcertationCursor(
        phase="BUILD_TILE",
        idx=idx,
        pending_tiles=pending,
        active_tile=tile_id,
        sub_step=1,
        return_phase=return_phase,
    )
    return ConcertationDecision(
        seat=gov_seat,
        callback_kind="OPTION",
        context="STEP3_NID_PARCEL",
        tile_id=tile_id,
        choices=opts,
    )


def _finish_build_tile(
    state: GameState,
    pending: tuple[str, ...],
    return_phase: str,
    idx: int,
    *,
    did_build: bool,
) -> ConcertationDecision | None:
    if return_phase == "4A2_HUM_LOOP":
        if did_build:
            state.inc_clause("cheffe_construction_forcee")
        # Conserver resolved_tiles via le champ pending_tiles? On passe via return_phase encodé ou resolved
        resolved = tuple(t for t in pending if t.startswith("RES:"))
        clean_res = tuple(t[4:] for t in resolved)
        state.concertation_cursor = ConcertationCursor(
            phase="4A2_HUM_LOOP", resolved_tiles=clean_res
        )
        return None
    if pending:
        state.concertation_cursor = ConcertationCursor(
            phase="BUILD_TILE",
            idx=idx,
            pending_tiles=pending[1:],
            active_tile=pending[0],
            sub_step=0,
            return_phase=return_phase,
        )
        return None
    if return_phase == "5B_BUILD_GOV":
        state.concertation_cursor = ConcertationCursor(
            phase="5B_BUILD_GOV", idx=idx + 1
        )
        return None
    state.concertation_cursor = ConcertationCursor(phase="3_GOV", idx=idx + 1)
    return None


def _gather_opts(state: GameState, dst_seat: int, dst_rang: int) -> tuple[Action, ...]:
    opts: list[Action] = [("ARRETER",)]
    if state.reserve_insectes >= 1:
        opts.append(("SOURCE_RESERVE",))
    for r_seat in state.config.universal_seats:
        for p in state.rayons[r_seat].parcelles:
            if (
                (r_seat, p.rang) != (dst_seat, dst_rang)
                and p.est_boisee_non_couverte
                and p.insectes >= 1
            ):
                opts.append(("SOURCE_PARCELLE", r_seat, p.rang))
    return tuple(opts)


def _colibri_opts(state: GameState) -> tuple[Action, ...]:
    dsts = [
        (r_seat, p.rang)
        for r_seat in state.config.universal_seats
        for p in state.rayons[r_seat].parcelles
        if p.est_boisee_non_couverte
    ]
    if not dsts:
        return (("ARRETER",),)
    opts: list[Action] = [("ARRETER",)]
    for dr, dp in dsts:
        if state.reserve_insectes >= 1:
            opts.append(("COLIBRI_RESERVE", dr, dp))
        for sr in state.config.universal_seats:
            for sp in state.rayons[sr].parcelles:
                if (
                    (sr, sp.rang) != (dr, dp)
                    and sp.est_boisee_non_couverte
                    and sp.insectes >= 1
                ):
                    opts.append(("COLIBRI_DEPLACER", sr, sp.rang, dr, dp))
    return tuple(opts)


def _apply_4a1_effect(state: GameState, tid: str, ch: Action) -> None:
    ts = state.tiles[tid]
    drawer = ts.drawn_by_seat
    assert drawer is not None
    if tid == "#02":
        ms, mt = int(ch[1]), str(ch[2])
        mach = state.machine_of(ms, mt)
        mach.track_col = 0
        state.bag.append(machine_piece(mach.peuple, mt))
        if not state._fast_sim and state.config.track_metrics:
            state.metrics.m_fate_etouffe_engagement += 1
        state.record_tile_activation("#02")
        state.add_phys_op(3, 1)
    else:
        ms, mt = int(ch[1]), str(ch[2])
        state.machine_of(ms, mt).anneaux += 1
        state.reserve_anneaux -= 1
        state.record_tile_activation("#08")
        state.add_phys_op(3, 1)
    ts.in_bag = False
    ts.drawn_by_seat = None
    state.seat_draws[drawer].drawn_piece = None


def _finish_4a1_tile(state: GameState, pending: tuple[str, ...]) -> None:
    if pending:
        state.concertation_cursor = ConcertationCursor(
            phase="4A1_TILE", active_tile=pending[0], pending_tiles=pending[1:]
        )
    else:
        state.concertation_cursor = ConcertationCursor(phase="4A2_SIFFLEUR")


def _finish_4a3_tile(state: GameState, idx: int, pending: tuple[str, ...]) -> None:
    if pending:
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=idx,
            active_tile=pending[0],
            pending_tiles=pending[1:],
            sub_step=0,
        )
    else:
        state.concertation_cursor = ConcertationCursor(phase="4A3_GOV", idx=idx + 1)


def _apply_stepper_choice_raw(
    state: GameState, dec: ConcertationDecision, choice: Any
) -> None:
    cfg = state.config
    cur = state.concertation_cursor
    assert cur is not None
    ctx = dec.context

    if ctx in ("STEP3_CONSTRUCTIONS", "STEP5B_CONSTRUCTIONS"):
        order = tuple(str(x) for x in choice)
        ret_ph = "5B_BUILD_GOV" if ctx == "STEP5B_CONSTRUCTIONS" else "3_GOV"
        state.concertation_cursor = ConcertationCursor(
            phase="BUILD_TILE",
            idx=cur.idx,
            pending_tiles=order[1:],
            active_tile=order[0],
            sub_step=0,
            return_phase=ret_ph,
        )
        return

    if ctx == "STEP3_SIFFLEUR_COL":
        assert cur.active_tile == "#28"
        ts = state.tiles["#28"]
        ts.status = STATUS_ACTIF
        ts.reve_col = int(choice[1])
        state.record_tile_built("#28")
        state.record_tile_activation("#28")
        state.add_phys_op(2, 1)
        _finish_build_tile(
            state, cur.pending_tiles, cur.return_phase, cur.idx, did_build=True
        )
        return

    if ctx == "STEP3_NID_PARCEL":
        tid = cur.active_tile
        assert tid is not None
        nr, np = int(choice[1]), int(choice[2])
        ts = state.tiles[tid]
        ts.status = STATUS_ACTIF
        ts.nid_pos = (nr, np)
        state.rayons[nr].parcel(np).nid_id = tid
        state.record_tile_built(tid)
        state.add_phys_op(2, 1)
        _finish_build_tile(
            state, cur.pending_tiles, cur.return_phase, cur.idx, did_build=True
        )
        return

    if ctx in ("STEP4A1_JAGUAR", "STEP4A1_BOTO"):
        assert cur.active_tile is not None
        _apply_4a1_effect(state, cur.active_tile, choice)
        _finish_4a1_tile(state, cur.pending_tiles)
        return

    if ctx == "STEP4A2_SIFFLEUR":
        if choice[0] == "TRANSFERER":
            ts28 = state.tiles["#28"]
            _, os_i, g_tid = choice
            os_seat = int(os_i)
            ts28.occupants.remove(os_seat)
            state.tiles[str(g_tid)].occupants.append(os_seat)
            _transfer_pawn_loc(
                state,
                os_seat,
                ("TUILE", "#28"),
                ("TUILE", str(g_tid)),
                remaining_same_owner_at_src=ts28.occupants.count(os_seat),
            )
            state.record_tile_activation("#28")
            state.add_phys_op(3, 1)
            if not ts28.occupants and ts28.tambour:
                state.inc_clause("siffleur_transfert_tambour_seul")
        state.concertation_cursor = ConcertationCursor(
            phase="4A2_HUM_LOOP", resolved_tiles=()
        )
        return

    if ctx == "STEP4A2_REVE_ORDER":
        tid = str(choice[1])
        state.concertation_cursor = ConcertationCursor(
            phase="4A2_TILE",
            active_tile=tid,
            resolved_tiles=(*cur.resolved_tiles, tid),
        )
        return

    if ctx == "STEP4A2_ACTIVISTE":
        if choice[0] == "ACTIVISTE_RESERVE":
            _, dr, dp = choice
            state.reserve_pieges -= 1
            state.rayons[int(dr)].parcel(int(dp)).piege = True
            state.record_tile_activation("#22")
            state.add_phys_op(3, 1)
        elif choice[0] == "ACTIVISTE_DEPLACER":
            _, sr, sp, dr, dp = choice
            state.rayons[int(sr)].parcel(int(sp)).piege = False
            state.rayons[int(dr)].parcel(int(dp)).piege = True
            state.record_tile_activation("#22")
            state.add_phys_op(3, 1)
        state.concertation_cursor = ConcertationCursor(
            phase="4A2_HUM_LOOP", resolved_tiles=cur.resolved_tiles
        )
        return

    if ctx == "STEP4A2_CHEFFE":
        bt = str(choice[1])
        state.record_tile_activation("#23")
        res_tags = tuple(f"RES:{t}" for t in cur.resolved_tiles)
        state.concertation_cursor = ConcertationCursor(
            phase="BUILD_TILE",
            idx=0,
            pending_tiles=res_tags,
            active_tile=bt,
            sub_step=0,
            return_phase="4A2_HUM_LOOP",
        )
        return

    if ctx == "STEP4A3_GARDIEN_ORDER":
        order = tuple(str(x) for x in choice)
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=cur.idx,
            active_tile=order[0],
            pending_tiles=order[1:],
            sub_step=0,
        )
        return

    if ctx == "STEP4A3_HARPIE":
        ms, mt = int(choice[1]), str(choice[2])
        mach = state.machine_of(ms, mt)
        mach.track_col = 0
        state.bag.append(machine_piece(mach.peuple, mt))
        if not state._fast_sim and state.config.track_metrics:
            state.metrics.m_fate_etouffe_engagement += 1
        state.record_tile_activation("#04")
        state.add_phys_op(3, 1)
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=cur.idx,
            active_tile="#04",
            pending_tiles=cur.pending_tiles,
            rem_k=cur.rem_k - 1,
            sub_step=1,
        )
        return

    if ctx == "STEP4A3_IGUANE_MACH":
        ms, mt = int(choice[1]), str(choice[2])
        reculer_machine(state, ms, mt)
        state.record_tile_activation("#06")
        state.add_phys_op(3, 1)
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=cur.idx,
            active_tile="#06",
            pending_tiles=cur.pending_tiles,
            pending_occ=cur.pending_occ,
            sub_step=2,
            target_seat=ms,
        )
        return

    if ctx == "STEP4A3_IGUANE_POS":
        def_owner = cur.pending_occ[0]
        ms = cur.target_seat
        dst_rang = int(choice[2])
        state.tiles["#06"].occupants.remove(def_owner)
        state.rayons[ms].parcel(dst_rang).defenseurs.append(def_owner)
        _transfer_pawn_loc(
            state,
            def_owner,
            ("TUILE", "#06"),
            ("FORET", ms, dst_rang),
            remaining_same_owner_at_src=state.tiles["#06"].occupants.count(def_owner),
        )
        state.add_phys_op(3, 1)
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=cur.idx,
            active_tile="#06",
            pending_tiles=cur.pending_tiles,
            pending_occ=cur.pending_occ[1:],
            sub_step=1,
        )
        return

    if ctx == "STEP4A3_ANACONDA":
        ts = state.tiles["#09"]
        _, src, ms, mt = choice
        if src == "RESERVE":
            state.reserve_pieges -= 1
        else:
            sr, sp = src
            state.rayons[int(sr)].parcel(int(sp)).piege = False
        mach = state.machine_of(int(ms), str(mt))
        mach.track_col = 0
        mach.captive_anaconda = True
        ts.anaconda_captive_piece = machine_piece(mach.peuple, str(mt))
        ts.anaconda_has_piege = True
        state.inc_clause("anaconda_capture")
        if not state._fast_sim and state.config.track_metrics:
            state.metrics.m_fate_captif_anaconda += 1
        state.record_tile_activation("#09")
        state.add_phys_op(3, 1)
        _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
        return

    if ctx == "STEP4A3_MATAMATA":
        ts = state.tiles["#10"]
        mr, mp = int(choice[1]), int(choice[2])
        for s in ts.occupants:
            _return_pawn_from_loc(state, s, ("TUILE", "#10"))
            state.add_phys_op(3, 1)
        ts.occupants.clear()
        target_p = state.rayons[mr].parcel(mp)
        for s in target_p.defenseurs:
            _return_pawn_from_loc(state, s, ("FORET", mr, mp))
            state.add_phys_op(3, 1)
        target_p.defenseurs.clear()
        if target_p.duel:
            target_p.duel = False
            state.duel_en_reserve = True
            state.add_phys_op(3, 1)
        if target_p.insectes > 0:
            state.reserve_insectes += target_p.insectes
            target_p.insectes = 0
            state.add_phys_op(3, 1)
        target_p.matamata_couvre = True
        ts.matamata_pos = (mr, mp)
        state.record_tile_activation("#10")
        state.add_phys_op(3, 1)
        _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
        return

    if ctx == "STEP4A3_ARA":
        def_owner = cur.pending_occ[0]
        state.tiles["#11"].occupants.remove(def_owner)
        if choice[0] == "ARA_REVE":
            dst_tid = str(choice[1])
            dst_ts = state.tiles[dst_tid]
            dst_ts.occupants.append(def_owner)
            if (
                state.config.tambour_appel
                and dst_ts.tambour
                and len(dst_ts.occupants) >= 2
            ):
                dst_ts.tambour = False
                state.tambour_en_reserve = True
                state.add_phys_op(3, 1)
            dst_loc: tuple[Any, ...] = ("TUILE", dst_tid)
        else:
            dst_r, dst_p = int(choice[1]), int(choice[2])
            state.rayons[dst_r].parcel(dst_p).defenseurs.append(def_owner)
            dst_loc = ("FORET", dst_r, dst_p)
        _transfer_pawn_loc(
            state,
            def_owner,
            ("TUILE", "#11"),
            dst_loc,
            remaining_same_owner_at_src=state.tiles["#11"].occupants.count(def_owner),
        )
        state.record_tile_activation("#11")
        state.add_phys_op(3, 1)
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=cur.idx,
            active_tile="#11",
            pending_tiles=cur.pending_tiles,
            pending_occ=cur.pending_occ[1:],
            sub_step=1,
        )
        return

    if ctx == "STEP4A3_IBIJAU":
        r_tid = str(choice[1])
        for _ in range(tile_glides_per_defender(state.config, "#12")):
            if state.tiles[r_tid].status == STATUS_ACTIF:
                glisser_reve(state, r_tid)
                state.add_phys_op(3, 1)
        state.record_tile_activation("#12")
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_TILE",
            idx=cur.idx,
            active_tile="#12",
            pending_tiles=cur.pending_tiles,
            rem_k=cur.rem_k - 1,
            sub_step=1,
        )
        return

    if ctx == "STEP4A3_TAMANOIR_POS":
        def_owner = cur.pending_occ[0]
        dr, dp = int(choice[1]), int(choice[2])
        state.tiles["#13"].occupants.remove(def_owner)
        state.rayons[dr].parcel(dp).defenseurs.append(def_owner)
        _transfer_pawn_loc(
            state,
            def_owner,
            ("TUILE", "#13"),
            ("FORET", dr, dp),
            remaining_same_owner_at_src=state.tiles["#13"].occupants.count(def_owner),
        )
        state.record_tile_activation("#13")
        state.add_phys_op(3, 1)
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_GATHER",
            idx=cur.idx,
            active_tile="#13",
            pending_tiles=cur.pending_tiles,
            pending_occ=cur.pending_occ[1:],
            rem_k=0,
            sub_step=0,
            target_seat=dr,
            target_rang=dp,
        )
        return

    if ctx == "STEP4A3_TEJU_POS":
        dr, dp = int(choice[1]), int(choice[2])
        state.record_tile_activation("#14")
        state.concertation_cursor = ConcertationCursor(
            phase="4A3_GATHER",
            idx=cur.idx,
            active_tile="#14",
            pending_tiles=cur.pending_tiles,
            rem_k=cur.rem_k - 1,
            sub_step=0,
            target_seat=dr,
            target_rang=dp,
        )
        return

    if ctx in ("STEP4A3_INSECTE_1", "STEP4A3_INSECTE_2"):
        if choice[0] == "ARRETER":
            state.concertation_cursor = ConcertationCursor(
                phase="4A3_TILE",
                idx=cur.idx,
                active_tile=cur.active_tile,
                pending_tiles=cur.pending_tiles,
                pending_occ=cur.pending_occ,
                rem_k=cur.rem_k,
                sub_step=1,
            )
            return
        if choice[0] == "SOURCE_RESERVE":
            state.reserve_insectes -= 1
            state.rayons[cur.target_seat].parcel(cur.target_rang).insectes += 1
            state.add_phys_op(3, 1)
        else:
            _, sr, sp = choice
            state.rayons[int(sr)].parcel(int(sp)).insectes -= 1
            state.rayons[cur.target_seat].parcel(cur.target_rang).insectes += 1
            state.add_phys_op(3, 1)
        nxt_sub = cur.sub_step + 1
        if nxt_sub >= 2:
            state.concertation_cursor = ConcertationCursor(
                phase="4A3_TILE",
                idx=cur.idx,
                active_tile=cur.active_tile,
                pending_tiles=cur.pending_tiles,
                pending_occ=cur.pending_occ,
                rem_k=cur.rem_k,
                sub_step=1,
            )
        else:
            state.concertation_cursor = ConcertationCursor(
                phase="4A3_GATHER",
                idx=cur.idx,
                active_tile=cur.active_tile,
                pending_tiles=cur.pending_tiles,
                pending_occ=cur.pending_occ,
                rem_k=cur.rem_k,
                sub_step=nxt_sub,
                target_seat=cur.target_seat,
                target_rang=cur.target_rang,
            )
        return

    if ctx in ("STEP4A3_COLIBRI_1", "STEP4A3_COLIBRI_2"):
        if choice[0] == "ARRETER":
            state.concertation_cursor = ConcertationCursor(
                phase="4A3_TILE",
                idx=cur.idx,
                active_tile="#15",
                pending_tiles=cur.pending_tiles,
                rem_k=cur.rem_k,
                sub_step=1,
            )
            return
        state.record_tile_activation("#15")
        if choice[0] == "COLIBRI_RESERVE":
            _, dr, dp = choice
            state.reserve_insectes -= 1
            state.rayons[int(dr)].parcel(int(dp)).insectes += 1
            state.add_phys_op(3, 1)
        else:
            _, sr, sp, dr, dp = choice
            state.rayons[int(sr)].parcel(int(sp)).insectes -= 1
            state.rayons[int(dr)].parcel(int(dp)).insectes += 1
            state.add_phys_op(3, 1)
        nxt_sub = cur.sub_step + 1
        if nxt_sub >= 2:
            state.concertation_cursor = ConcertationCursor(
                phase="4A3_TILE",
                idx=cur.idx,
                active_tile="#15",
                pending_tiles=cur.pending_tiles,
                rem_k=cur.rem_k,
                sub_step=1,
            )
        else:
            state.concertation_cursor = ConcertationCursor(
                phase="4A3_COLIBRI",
                idx=cur.idx,
                active_tile="#15",
                pending_tiles=cur.pending_tiles,
                rem_k=cur.rem_k,
                sub_step=nxt_sub,
            )
        return

    if ctx == "STEP4A4_NID_ORDER":
        tid = str(choice[1])
        state.concertation_cursor = ConcertationCursor(
            phase="4A4_ECLOSION",
            active_tile=tid,
            resolved_tiles=(*cur.resolved_tiles, tid),
            sub_step=0,
            recycled_when_zero=cur.recycled_when_zero,
        )
        return

    if ctx == "STEP4A4_BIVOUAC":
        recycled = cur.recycled_when_zero
        if choice[0] == "BIVOUAC_ETOUFFER":
            ts = state.tiles["#17"]
            assert ts.nid_pos is not None
            nr, np = ts.nid_pos
            parcel = state.rayons[nr].parcel(np)
            was_zero = state.reserve_insectes == 0
            parcel.insectes -= 2
            state.reserve_insectes += 2
            if was_zero:
                recycled = True
            ms, mt = int(choice[1]), str(choice[2])
            mach = state.machine_of(ms, mt)
            mach.track_col = 0
            state.bag.append(machine_piece(mach.peuple, mt))
            if not state._fast_sim and state.config.track_metrics:
                state.metrics.m_fate_etouffe_engagement += 1
            state.record_tile_activation("#17")
            state.add_phys_op(3, 2)
            if not mach.retiree:
                dst_p = mach.pos
                if (ms, dst_p) != (nr, np):
                    if state.rayons[ms].parcel(dst_p).nid_id is None:
                        parcel.nid_id = None
                        state.rayons[ms].parcel(dst_p).nid_id = "#17"
                        ts.nid_pos = (ms, dst_p)
                        state.inc_clause("bivouac_deplacement_auto")
                        state.add_phys_op(3, 1)
                    else:
                        state.inc_clause("bivouac_bloque_autre_nid")
        state.concertation_cursor = ConcertationCursor(
            phase="4A4_LOOP",
            resolved_tiles=cur.resolved_tiles,
            recycled_when_zero=recycled,
        )
        return

    if ctx == "STEP4A4_JARDINS":
        recycled = cur.recycled_when_zero
        if choice[0] == "JARDINS_ALTERER":
            ts = state.tiles["#20"]
            assert ts.nid_pos is not None
            nr, np = ts.nid_pos
            parcel = state.rayons[nr].parcel(np)
            was_zero = state.reserve_insectes == 0
            parcel.insectes -= 2
            state.reserve_insectes += 2
            if was_zero:
                recycled = True
            ms, mt = int(choice[1]), str(choice[2])
            state.machine_of(ms, mt).anneaux += 1
            state.reserve_anneaux -= 1
            state.record_tile_activation("#20")
            state.add_phys_op(3, 2)
        state.concertation_cursor = ConcertationCursor(
            phase="4A4_LOOP",
            resolved_tiles=cur.resolved_tiles,
            recycled_when_zero=recycled,
        )
        return

    if ctx == "STEP5A_ACCALMIE":
        apply_accalmie_action(state, dec.seat, choice)
        state.add_phys_op(4, 0 if choice[0] == "PASSER" else 1)
        state.concertation_cursor = ConcertationCursor(
            phase="5A_SEAT", idx=cur.idx + 1
        )
        return

    raise ValueError(f"Contexte de Concertation inconnu : {ctx!r} (cfg={cfg.peuples})")


def _advance_stepper(
    state: GameState,
    *,
    stop_at_4a_sub: str | None,
    auto_run_4b: bool,
) -> ConcertationDecision | None:
    cfg = state.config
    if state.concertation_cursor is None:
        init_concertation_stepper(state)
    while True:
        cur = state.concertation_cursor
        assert cur is not None
        ph = cur.phase

        if ph == "5A_DONE":
            return None

        if stop_at_4a_sub is not None and ph == stop_at_4a_sub:
            return None

        if ph == "3_GOV":
            state.etape = "3_CONSTRUCTIONS"
            if cfg.build_end_of_turn or cur.idx >= cfg.n_players:
                state.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
                if stop_at_4a_sub == "4A1_INIT":
                    return None
                continue
            s_gov = cfg.universal_seats[cur.idx]
            peuple = cfg.peuples[s_gov]
            ready = sorted(
                tid
                for tid in cfg.active_tiles
                if CATALOG_30_TILES[tid].gouverneur == peuple
                and state.tiles[tid].status == STATUS_A_CONSTRUIRE
                and (
                    len(state.tiles[tid].occupants)
                    + (1 if state.tiles[tid].tambour else 0)
                )
                == 2
            )
            if not ready:
                state.concertation_cursor = ConcertationCursor(
                    phase="3_GOV", idx=cur.idx + 1
                )
                continue
            if len(ready) == 1 or cfg.auto_order_same_player:
                state.concertation_cursor = ConcertationCursor(
                    phase="BUILD_TILE",
                    idx=cur.idx,
                    pending_tiles=tuple(ready[1:]),
                    active_tile=ready[0],
                    sub_step=0,
                    return_phase="3_GOV",
                )
                continue
            pair = (ready[0], ready[1])
            return ConcertationDecision(
                seat=s_gov,
                callback_kind="ORDER",
                context="STEP3_CONSTRUCTIONS",
                tile_id="",
                choices=(pair, (pair[1], pair[0])),
                order_items=pair,
            )

        if ph == "BUILD_TILE":
            assert cur.active_tile is not None
            if cur.sub_step == 0:
                dec = _build_init_or_auto(
                    state,
                    cur.active_tile,
                    cur.pending_tiles,
                    cur.return_phase,
                    cur.idx,
                )
                if dec is not None:
                    return dec
                continue
            # sub_step == 1 (resume from mid-build cursor)
            tid = cur.active_tile
            td = CATALOG_30_TILES[tid]
            gov_seat = cfg.seat_of(td.gouverneur)
            assert gov_seat is not None
            if td.famille == FAMILLE_REVE:
                free_cols = [
                    c for c in range(1, TRACK_LEN + 1) if state.reve_at(c) is None
                ]
                return ConcertationDecision(
                    seat=gov_seat,
                    callback_kind="OPTION",
                    context="STEP3_SIFFLEUR_COL",
                    tile_id="#28",
                    choices=tuple(("COL", c) for c in free_cols),
                )
            f0, f1 = cfg.tile_frontier_seats(tid)
            eligible = [
                (r_seat, p.rang)
                for r_seat in sorted(
                    (f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]]
                )
                for p in state.rayons[r_seat].parcelles
                if p.est_boisee_non_couverte and p.nid_id is None
            ]
            return ConcertationDecision(
                seat=gov_seat,
                callback_kind="OPTION",
                context="STEP3_NID_PARCEL",
                tile_id=tid,
                choices=tuple(("PARCELLE", r, p) for r, p in eligible),
            )

        if ph == "4A1_INIT":
            state.etape = "4A_ENGAGEMENT"
            returning: list[str] = []
            for tid in ("#02", "#08"):
                if (
                    tid in state.tiles
                    and state.tiles[tid].in_bag
                    and state.tiles[tid].drawn_by_seat is not None
                ):
                    if cfg.is_tile_neutralized(tid):
                        ts_n = state.tiles[tid]
                        dr_n = ts_n.drawn_by_seat
                        assert dr_n is not None
                        ts_n.in_bag = False
                        ts_n.drawn_by_seat = None
                        state.seat_draws[dr_n].drawn_piece = None
                    else:
                        returning.append(tid)
            if not returning:
                state.concertation_cursor = ConcertationCursor(phase="4A2_SIFFLEUR")
                continue
            state.concertation_cursor = ConcertationCursor(
                phase="4A1_TILE",
                active_tile=returning[0],
                pending_tiles=tuple(returning[1:]),
            )
            continue

        if ph == "4A1_TILE":
            tid = cur.active_tile
            assert tid is not None
            ts = state.tiles[tid]
            drawer = ts.drawn_by_seat
            assert drawer is not None
            if tid == "#02":
                targets = [
                    (ms, mt)
                    for ms in cfg.universal_seats
                    for mt in MACHINE_TYPES
                    if state.machine_of(ms, mt).track_col > 0
                ]
                if not targets:
                    ts.in_bag = False
                    ts.drawn_by_seat = None
                    state.seat_draws[drawer].drawn_piece = None
                    _finish_4a1_tile(state, cur.pending_tiles)
                    continue
                opts = tuple(("ETOUFFER", ms, mt) for ms, mt in targets)
                if len(opts) == 1:
                    _apply_4a1_effect(state, "#02", opts[0])
                    _finish_4a1_tile(state, cur.pending_tiles)
                    continue
                return ConcertationDecision(
                    seat=drawer,
                    callback_kind="OPTION",
                    context="STEP4A1_JAGUAR",
                    tile_id="#02",
                    choices=opts,
                )
            # #08 Boto
            if state.reserve_anneaux >= 1:
                targets = [
                    (ms, mt)
                    for ms in cfg.universal_seats
                    for mt in MACHINE_TYPES
                    if not state.machine_of(ms, mt).retiree
                ]
                if targets:
                    opts = tuple(("ALTERER", ms, mt) for ms, mt in targets)
                    if len(opts) == 1:
                        _apply_4a1_effect(state, "#08", opts[0])
                        _finish_4a1_tile(state, cur.pending_tiles)
                        continue
                    return ConcertationDecision(
                        seat=drawer,
                        callback_kind="OPTION",
                        context="STEP4A1_BOTO",
                        tile_id="#08",
                        choices=opts,
                    )
            ts.in_bag = False
            ts.drawn_by_seat = None
            state.seat_draws[drawer].drawn_piece = None
            _finish_4a1_tile(state, cur.pending_tiles)
            continue

        if ph == "4A2_SIFFLEUR":
            if (
                state.is_tile_power_active("#28")
                and len(state.tiles["#28"].occupants) >= 1
            ):
                ts28 = state.tiles["#28"]
                se = cfg.seat_of(PEUPLE_ENTITES)
                assert se is not None
                elig_g = [
                    tid
                    for tid in cfg.active_tiles
                    if CATALOG_30_TILES[tid].is_voluntary_gardien
                    and state.tiles[tid].status == STATUS_ACTIF
                    and state.tile_free_places(tid) >= 1
                ]
                if elig_g:
                    distinct_owners = sorted(
                        set(ts28.occupants),
                        key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]],
                    )
                    opts_s: list[Action] = [("PASSER",)]
                    for os_i in distinct_owners:
                        for g_tid in elig_g:
                            opts_s.append(("TRANSFERER", os_i, g_tid))
                    return ConcertationDecision(
                        seat=se,
                        callback_kind="OPTION",
                        context="STEP4A2_SIFFLEUR",
                        tile_id="#28",
                        choices=tuple(opts_s),
                    )
            state.concertation_cursor = ConcertationCursor(
                phase="4A2_HUM_LOOP", resolved_tiles=()
            )
            continue

        if ph == "4A2_HUM_LOOP":
            sh = cfg.seat_of(PEUPLE_HUMAINS)
            if sh is None:
                state.concertation_cursor = ConcertationCursor(phase="4A3_GOV", idx=0)
                continue
            ready_r = [
                tid
                for tid in ("#22", "#23", "#24")
                if tid not in cur.resolved_tiles and _is_reve_4a2_ready(state, tid)
            ]
            if not ready_r:
                state.concertation_cursor = ConcertationCursor(phase="4A3_GOV", idx=0)
                continue
            if len(ready_r) == 1 or cfg.auto_order_same_player:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A2_TILE",
                    active_tile=ready_r[0],
                    resolved_tiles=(*cur.resolved_tiles, ready_r[0]),
                )
                continue
            return ConcertationDecision(
                seat=sh,
                callback_kind="OPTION",
                context="STEP4A2_REVE_ORDER",
                tile_id=ready_r[0],
                choices=tuple(("CHOISIR", t) for t in ready_r),
            )

        if ph == "4A2_TILE":
            tid = cur.active_tile
            assert tid is not None
            sh = cfg.seat_of(PEUPLE_HUMAINS)
            assert sh is not None
            if tid == "#22":
                f0, f1 = cfg.tile_frontier_seats("#22")
                dsts = [
                    (rs, p.rang)
                    for rs in sorted((f0, f1), key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]])
                    for p in state.rayons[rs].parcelles
                    if p.est_boisee_non_couverte and not p.piege
                ]
                opts22: list[Action] = [("PASSER",)]
                for dr, dp in dsts:
                    if state.reserve_pieges >= 1:
                        opts22.append(("ACTIVISTE_RESERVE", dr, dp))
                    for sr in cfg.universal_seats:
                        for sp in state.rayons[sr].parcelles:
                            if sp.piege:
                                opts22.append(("ACTIVISTE_DEPLACER", sr, sp.rang, dr, dp))
                if len(opts22) > 1:
                    return ConcertationDecision(
                        seat=sh,
                        callback_kind="OPTION",
                        context="STEP4A2_ACTIVISTE",
                        tile_id="#22",
                        choices=tuple(opts22),
                    )
                state.concertation_cursor = ConcertationCursor(
                    phase="4A2_HUM_LOOP", resolved_tiles=cur.resolved_tiles
                )
                continue
            if tid == "#23":
                to_build = _cheffe_eligible_targets(state)
                if not to_build:
                    state.concertation_cursor = ConcertationCursor(
                        phase="4A2_HUM_LOOP", resolved_tiles=cur.resolved_tiles
                    )
                    continue
                if len(to_build) == 1:
                    state.record_tile_activation("#23")
                    res_tags = tuple(f"RES:{t}" for t in cur.resolved_tiles)
                    state.concertation_cursor = ConcertationCursor(
                        phase="BUILD_TILE",
                        idx=0,
                        pending_tiles=res_tags,
                        active_tile=to_build[0],
                        sub_step=0,
                        return_phase="4A2_HUM_LOOP",
                    )
                    continue
                return ConcertationDecision(
                    seat=sh,
                    callback_kind="OPTION",
                    context="STEP4A2_CHEFFE",
                    tile_id="#23",
                    choices=tuple(("BATIR", bt) for bt in to_build),
                )
            # #24 Chamane : fait Glisser uniquement l'autre Rêve actif le plus à droite
            moved_any = False
            for col in range(TRACK_LEN, 0, -1):
                other_tid = state.reve_at(col)
                if other_tid is not None and other_tid != "#24":
                    glisser_reve(state, other_tid)
                    moved_any = True
                    state.add_phys_op(3, 1)
                    break
            if moved_any:
                state.inc_clause("chamane_glissement_cascade")
                state.record_tile_activation("#24")
            state.concertation_cursor = ConcertationCursor(
                phase="4A2_HUM_LOOP", resolved_tiles=cur.resolved_tiles
            )
            continue

        if ph == "4A3_GOV":
            animal_order = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
            if cur.idx >= 3:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A4_LOOP", resolved_tiles=(), recycled_when_zero=False
                )
                continue
            peuple = animal_order[cur.idx]
            s_gov = cfg.seat_of(peuple)
            if s_gov is None:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_GOV", idx=cur.idx + 1
                )
                continue
            ready_g = sorted(
                tid
                for tid in cfg.active_tiles
                if CATALOG_30_TILES[tid].gouverneur == peuple
                and CATALOG_30_TILES[tid].is_voluntary_gardien
                and not cfg.is_tile_neutralized(tid)
                and state.tiles[tid].status == STATUS_ACTIF
                and not state.tiles[tid].in_bag
                and not state.tiles[tid].vigil_pawn
                and len(state.tiles[tid].occupants) >= 1
            )
            if not ready_g:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_GOV", idx=cur.idx + 1
                )
                continue
            if len(ready_g) == 1 or cfg.auto_order_same_player:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_TILE",
                    idx=cur.idx,
                    active_tile=ready_g[0],
                    pending_tiles=tuple(ready_g[1:]),
                    sub_step=0,
                )
                continue
            pair = (ready_g[0], ready_g[1])
            return ConcertationDecision(
                seat=s_gov,
                callback_kind="ORDER",
                context="STEP4A3_GARDIEN_ORDER",
                tile_id="",
                choices=(pair, (pair[1], pair[0])),
                order_items=pair,
            )

        if ph == "4A3_TILE":
            tid = cur.active_tile
            assert tid is not None
            ts = state.tiles[tid]
            td = CATALOG_30_TILES[tid]
            gov_seat = cfg.seat_of(td.gouverneur)
            assert gov_seat is not None
            if cur.sub_step == 0:
                k = len(ts.occupants)
                if k <= 0 or cfg.is_tile_neutralized(tid):
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                if tid in ("#02", "#08"):
                    for s in ts.occupants:
                        _return_pawn_from_loc(state, s, ("TUILE", tid))
                        state.add_phys_op(3, 1)
                    ts.occupants.clear()
                    ts.in_bag = True
                    ts.drawn_by_seat = None
                    state.bag.append(
                        JAGUAR_BAG_PIECE if tid == "#02" else BOTO_BAG_PIECE
                    )
                    state.record_tile_bag_entry(tid)
                    state.add_phys_op(3, 1)
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                if tid == "#07":
                    # #07 Le Tapir : 0 clic BGA — le 1er selon priorité reste en veille, un 2e rentre en main
                    ord_occ7 = sorted(
                        ts.occupants, key=lambda s: _tile_priority_key(state, "#07", s)
                    )
                    w_seat = ord_occ7[0]
                    for l_seat in ord_occ7[1:]:
                        _return_pawn_from_loc(state, l_seat, ("TUILE", "#07"))
                        state.add_phys_op(3, 1)
                    ts.occupants = [w_seat]
                    ts.vigil_pawn = True
                    state.record_tile_activation("#07")
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                ord_occ = tuple(
                    sorted(ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
                )
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_TILE",
                    idx=cur.idx,
                    active_tile=tid,
                    pending_tiles=cur.pending_tiles,
                    rem_k=k,
                    pending_occ=ord_occ,
                    sub_step=1,
                )
                continue

            f0, f1 = cfg.tile_frontier_seats(tid)
            frontier_rays = sorted(
                (f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]]
            )

            if tid == "#04":
                if cur.rem_k <= 0:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                col_counts: dict[int, int] = {}
                for r in state.rayons:
                    for m in (r.abatteuse, r.bulldozer):
                        if m.track_col > 0:
                            col_counts[m.track_col] = col_counts.get(m.track_col, 0) + 1
                opts4 = tuple(
                    ("ETOUFFER", ms, mt)
                    for ms in frontier_rays
                    for mt in MACHINE_TYPES
                    if state.machine_of(ms, mt).track_col > 0
                    and col_counts.get(state.machine_of(ms, mt).track_col, 0) == 1
                )
                if not opts4:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                if len(opts4) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_HARPIE", "#04", opts4
                        ),
                        opts4[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_HARPIE", "#04", opts4
                )

            if tid == "#06":
                if not cur.pending_occ:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                if cur.sub_step == 1:
                    m_opts = tuple(
                        ("IGUANE_RECULER", ms, mt)
                        for ms in frontier_rays
                        for mt in MACHINE_TYPES
                        if not state.machine_of(ms, mt).retiree
                    )
                    if not m_opts:
                        _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                        continue
                    if len(m_opts) == 1:
                        _apply_stepper_choice_raw(
                            state,
                            ConcertationDecision(
                                gov_seat, "OPTION", "STEP4A3_IGUANE_MACH", "#06", m_opts
                            ),
                            m_opts[0],
                        )
                        continue
                    return ConcertationDecision(
                        gov_seat, "OPTION", "STEP4A3_IGUANE_MACH", "#06", m_opts
                    )
                ms = cur.target_seat
                p_opts = tuple(
                    ("IGUANE_DEPLOYER", ms, p.rang)
                    for p in state.rayons[ms].parcelles
                    if p.est_boisee_non_couverte
                )
                if len(p_opts) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_IGUANE_POS", "#06", p_opts
                        ),
                        p_opts[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_IGUANE_POS", "#06", p_opts
                )

            if tid == "#09":
                if ts.anaconda_captive_piece is not None:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                m_list = [
                    (ms, mt)
                    for ms in frontier_rays
                    for mt in MACHINE_TYPES
                    if state.machine_of(ms, mt).track_col > 0
                ]
                sources: list[Any] = []
                if state.reserve_pieges >= 1:
                    sources.append("RESERVE")
                for sr in cfg.universal_seats:
                    for sp in state.rayons[sr].parcelles:
                        if sp.piege:
                            sources.append((sr, sp.rang))
                if not m_list or not sources:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                opts9 = tuple(
                    ("ANACONDA_CAPTURER", src, ms, mt)
                    for src in sources
                    for ms, mt in m_list
                )
                if len(opts9) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_ANACONDA", "#09", opts9
                        ),
                        opts9[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_ANACONDA", "#09", opts9
                )

            if tid == "#10":
                elig_m = [
                    (ms, p.rang)
                    for ms in frontier_rays
                    for p in state.rayons[ms].parcelles
                    if p.est_boisee_non_couverte
                    and p.nid_id is None
                    and not p.piege
                    and state.rayons[ms].abatteuse.pos != p.rang
                    and state.rayons[ms].bulldozer.pos != p.rang
                ]
                if not elig_m:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                opts10 = tuple(("MATAMATA_COUVRIR", ms, mp) for ms, mp in elig_m)
                if len(opts10) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_MATAMATA", "#10", opts10
                        ),
                        opts10[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_MATAMATA", "#10", opts10
                )

            if tid == "#11":
                if not cur.pending_occ:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                opts11_l: list[Action] = []
                for r_tid in cfg.active_tiles:
                    if (
                        CATALOG_30_TILES[r_tid].famille == FAMILLE_REVE
                        and state.tiles[r_tid].status == STATUS_ACTIF
                        and state.tile_free_places(r_tid) >= 1
                    ):
                        opts11_l.append(("ARA_REVE", r_tid))
                for ms in frontier_rays:
                    for p in state.rayons[ms].parcelles:
                        if p.est_boisee_non_couverte:
                            opts11_l.append(("ARA_FORET", ms, p.rang))
                if not opts11_l:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                opts11 = tuple(opts11_l)
                if len(opts11) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_ARA", "#11", opts11
                        ),
                        opts11[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_ARA", "#11", opts11
                )

            if tid == "#12":
                if cur.rem_k <= 0:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                act_reves = [
                    r_tid
                    for r_tid in cfg.active_tiles
                    if CATALOG_30_TILES[r_tid].famille == FAMILLE_REVE
                    and state.tiles[r_tid].status == STATUS_ACTIF
                ]
                if not act_reves:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                opts12 = tuple(("GLISSER", r_tid) for r_tid in act_reves)
                if len(opts12) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_IBIJAU", "#12", opts12
                        ),
                        opts12[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_IBIJAU", "#12", opts12
                )

            if tid == "#13":
                if not cur.pending_occ:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                p_opts = tuple(
                    ("TAMANOIR_POS", ms, p.rang)
                    for ms in frontier_rays
                    for p in state.rayons[ms].parcelles
                    if p.est_boisee_non_couverte
                )
                if not p_opts:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                if len(p_opts) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_TAMANOIR_POS", "#13", p_opts
                        ),
                        p_opts[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_TAMANOIR_POS", "#13", p_opts
                )

            if tid == "#14":
                if cur.rem_k <= 0:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                p_opts = tuple(
                    ("TEJU_POS", ms, p.rang)
                    for ms in frontier_rays
                    for p in state.rayons[ms].parcelles
                    if p.est_boisee_non_couverte
                )
                if not p_opts:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                if len(p_opts) == 1:
                    _apply_stepper_choice_raw(
                        state,
                        ConcertationDecision(
                            gov_seat, "OPTION", "STEP4A3_TEJU_POS", "#14", p_opts
                        ),
                        p_opts[0],
                    )
                    continue
                return ConcertationDecision(
                    gov_seat, "OPTION", "STEP4A3_TEJU_POS", "#14", p_opts
                )

            if tid == "#15":
                if cur.rem_k <= 0:
                    _finish_4a3_tile(state, cur.idx, cur.pending_tiles)
                    continue
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_COLIBRI",
                    idx=cur.idx,
                    active_tile="#15",
                    pending_tiles=cur.pending_tiles,
                    rem_k=cur.rem_k - 1,
                    sub_step=0,
                )
                continue

        if ph == "4A3_GATHER":
            assert cur.active_tile is not None
            gov_seat = cfg.seat_of(CATALOG_30_TILES[cur.active_tile].gouverneur)
            assert gov_seat is not None
            opts_g = _gather_opts(state, cur.target_seat, cur.target_rang)
            if len(opts_g) <= 1:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_TILE",
                    idx=cur.idx,
                    active_tile=cur.active_tile,
                    pending_tiles=cur.pending_tiles,
                    pending_occ=cur.pending_occ,
                    rem_k=cur.rem_k,
                    sub_step=1,
                )
                continue
            return ConcertationDecision(
                gov_seat,
                "OPTION",
                f"STEP4A3_INSECTE_{cur.sub_step + 1}",
                cur.active_tile,
                opts_g,
            )

        if ph == "4A3_COLIBRI":
            gov_seat = cfg.seat_of(PEUPLE_OISEAUX)
            assert gov_seat is not None
            opts_c = _colibri_opts(state)
            if len(opts_c) <= 1:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A3_TILE",
                    idx=cur.idx,
                    active_tile="#15",
                    pending_tiles=cur.pending_tiles,
                    rem_k=cur.rem_k,
                    sub_step=1,
                )
                continue
            return ConcertationDecision(
                gov_seat,
                "OPTION",
                f"STEP4A3_COLIBRI_{cur.sub_step + 1}",
                "#15",
                opts_c,
            )

        if ph == "4A4_LOOP":
            si = cfg.seat_of(PEUPLE_INSECTES)
            if si is None:
                state.concertation_cursor = ConcertationCursor(phase="4A_DONE")
                continue
            ready_n = sorted(
                tid
                for tid in cfg.active_tiles
                if CATALOG_30_TILES[tid].famille == FAMILLE_NID
                and state.tiles[tid].status == STATUS_ACTIF
                and tid not in cur.resolved_tiles
            )
            if not ready_n:
                state.concertation_cursor = ConcertationCursor(phase="4A_DONE")
                continue
            if len(ready_n) == 1 or cfg.auto_order_same_player:
                state.concertation_cursor = ConcertationCursor(
                    phase="4A4_ECLOSION",
                    active_tile=ready_n[0],
                    resolved_tiles=(*cur.resolved_tiles, ready_n[0]),
                    sub_step=0,
                    recycled_when_zero=cur.recycled_when_zero,
                )
                continue
            return ConcertationDecision(
                si,
                "OPTION",
                "STEP4A4_NID_ORDER",
                ready_n[0],
                tuple(("CHOISIR", t) for t in ready_n),
            )

        if ph == "4A4_ECLOSION":
            tid = cur.active_tile
            assert tid is not None
            si = cfg.seat_of(PEUPLE_INSECTES)
            assert si is not None
            ts = state.tiles[tid]
            assert ts.nid_pos is not None
            nr, np = ts.nid_pos
            parcel = state.rayons[nr].parcel(np)
            recycled = cur.recycled_when_zero
            if cur.sub_step == 0 and state.reserve_insectes >= 1:
                state.reserve_insectes -= 1
                parcel.insectes += 1
                state.add_phys_op(3, 1)
                if recycled:
                    state.inc_clause("eclosion_recyclage_chaine")
                    recycled = False
            if (
                tile_auto_roots_clairiere_on_eclosion(cfg, tid)
                and parcel.insectes >= 2
            ):
                # Auto-enracinement Clairière (#16 sous D1 par défaut, ou #19 sous permutation_16_19) :
                # dès 2 Insectes sur sa parcelle après la ponte, s'enracine en laissant les Insectes.
                enraciner_tuile(state, tid, reason="pouvoir")
                state.record_tile_activation(tid)
                state.add_phys_op(3, 1)
                state.concertation_cursor = ConcertationCursor(
                    phase="4A4_LOOP",
                    resolved_tiles=cur.resolved_tiles,
                    recycled_when_zero=recycled,
                )
                continue
            if not cfg.is_tile_neutralized(tid):
                f0, f1 = cfg.tile_frontier_seats(tid)
                frontier_rays = sorted(
                    (f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]]
                )
                if tid == "#17" and parcel.insectes >= 2:
                    m_opts = [
                        ("BIVOUAC_ETOUFFER", ms, mt)
                        for ms in frontier_rays
                        for mt in MACHINE_TYPES
                        if state.machine_of(ms, mt).track_col > 0
                    ]
                    if m_opts:
                        state.concertation_cursor = ConcertationCursor(
                            phase="4A4_ECLOSION",
                            active_tile="#17",
                            resolved_tiles=cur.resolved_tiles,
                            sub_step=1,
                            recycled_when_zero=recycled,
                        )
                        return ConcertationDecision(
                            si,
                            "OPTION",
                            "STEP4A4_BIVOUAC",
                            "#17",
                            (("PASSER",), *m_opts),
                        )
                elif (
                    tid == "#20"
                    and parcel.insectes >= 2
                    and state.reserve_anneaux >= 1
                ):
                    m_opts = [
                        ("JARDINS_ALTERER", ms, mt)
                        for ms in frontier_rays
                        for mt in MACHINE_TYPES
                        if not state.machine_of(ms, mt).retiree
                    ]
                    if m_opts:
                        state.concertation_cursor = ConcertationCursor(
                            phase="4A4_ECLOSION",
                            active_tile="#20",
                            resolved_tiles=cur.resolved_tiles,
                            sub_step=1,
                            recycled_when_zero=recycled,
                        )
                        return ConcertationDecision(
                            si,
                            "OPTION",
                            "STEP4A4_JARDINS",
                            "#20",
                            (("PASSER",), *m_opts),
                        )
            state.concertation_cursor = ConcertationCursor(
                phase="4A4_LOOP",
                resolved_tiles=cur.resolved_tiles,
                recycled_when_zero=recycled,
            )
            continue

        if ph == "4A_DONE":
            if not auto_run_4b:
                return None
            run_step4b_assaut(state)
            state.etape = "5A_ACCALMIE"
            if cfg.clairiere and (state.result is not None or all(state.col_sombre)):
                # La Clairière aux Racines : chantier arrêté après l'Assaut, pas d'Accalmie
                state.concertation_cursor = ConcertationCursor(phase="5A_DONE")
                return None
            state.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
            continue

        if ph == "5A_SEAT":
            state.etape = "5A_ACCALMIE"
            if cur.idx >= cfg.n_players:
                # Le parcours segmenté clôt lui-même 5.A après sa dernière pause.
                if auto_run_4b and finish_accalmie(state) is not None:
                    state.concertation_cursor = ConcertationCursor(phase="5A_DONE")
                    return None
                if cfg.build_end_of_turn and not all(state.col_sombre):
                    state.concertation_cursor = ConcertationCursor(
                        phase="5B_BUILD_GOV", idx=0
                    )
                    if stop_at_4a_sub == "5B_BUILD_INIT":
                        return None
                    continue
                state.concertation_cursor = ConcertationCursor(phase="5A_DONE")
                continue
            seat = cfg.universal_seats[cur.idx]
            legal = list_accalmie_actions(state, seat)
            if len(legal) <= 1:
                if not state._fast_sim and cfg.track_metrics:
                    ac = state.metrics.accalmie_counts
                    ac["PASSER"] = ac.get("PASSER", 0) + 1
                state.concertation_cursor = ConcertationCursor(
                    phase="5A_SEAT", idx=cur.idx + 1
                )
                continue
            return ConcertationDecision(
                seat=seat,
                callback_kind="ACCALMIE",
                context="STEP5A_ACCALMIE",
                tile_id="",
                choices=legal,
            )

        if ph == "5B_BUILD_GOV":
            state.etape = "5B_MENAGE"
            if cur.idx >= cfg.n_players:
                state.concertation_cursor = ConcertationCursor(phase="5A_DONE")
                continue
            s_gov = cfg.universal_seats[cur.idx]
            peuple = cfg.peuples[s_gov]
            ready = sorted(
                tid
                for tid in cfg.active_tiles
                if CATALOG_30_TILES[tid].gouverneur == peuple
                and state.tiles[tid].status == STATUS_A_CONSTRUIRE
                and (
                    len(state.tiles[tid].occupants)
                    + (1 if state.tiles[tid].tambour else 0)
                )
                == 2
            )
            if not ready:
                state.concertation_cursor = ConcertationCursor(
                    phase="5B_BUILD_GOV", idx=cur.idx + 1
                )
                continue
            if len(ready) == 1 or cfg.auto_order_same_player:
                state.concertation_cursor = ConcertationCursor(
                    phase="BUILD_TILE",
                    idx=cur.idx,
                    pending_tiles=tuple(ready[1:]),
                    active_tile=ready[0],
                    sub_step=0,
                    return_phase="5B_BUILD_GOV",
                )
                continue
            pair = (ready[0], ready[1])
            return ConcertationDecision(
                seat=s_gov,
                callback_kind="ORDER",
                context="STEP5B_CONSTRUCTIONS",
                tile_id="",
                choices=(pair, (pair[1], pair[0])),
                order_items=pair,
            )

        raise RuntimeError(f"Phase de Concertation inconnue : {ph!r}")


def init_concertation_stepper(state: GameState, start_etape: str | None = None) -> None:
    """Initialise le curseur déterministe de Concertation sur l'étape demandée (ou state.etape)."""
    et = state.etape if start_etape is None else start_etape
    state.paravents_ouverts = True
    if et == "3_CONSTRUCTIONS":
        state.concertation_cursor = ConcertationCursor(phase="3_GOV", idx=0)
    elif et == "4A_ENGAGEMENT":
        state.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
    elif et == "5A_ACCALMIE":
        state.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
    elif (
        et == "5B_MENAGE"
        and state.config.build_end_of_turn
        and not all(state.col_sombre)
    ):
        state.concertation_cursor = ConcertationCursor(phase="5B_BUILD_GOV", idx=0)
    else:
        state.concertation_cursor = ConcertationCursor(phase="3_GOV", idx=0)


def query_concertation_decision(state: GameState) -> ConcertationDecision | None:
    """Avance automatiquement jusqu'à la prochaine décision non forcée (traverse 4.B automatiquement)."""
    return _advance_stepper(state, stop_at_4a_sub=None, auto_run_4b=True)


def apply_concertation_choice(
    state: GameState, choice: Any
) -> ConcertationDecision | None:
    """Applique `choice` à la décision courante puis avance jusqu'à la suivante (ou fin de 5.A)."""
    dec = query_concertation_decision(state)
    if dec is None:
        return None
    if dec.callback_kind == "ORDER":
        ch_t = tuple(str(x) for x in choice)
        if set(ch_t) != set(dec.order_items) or len(ch_t) != len(dec.order_items):
            raise ValueError(f"Ordre invalide pour {dec.context} : {choice!r}")
        _apply_stepper_choice_raw(state, dec, ch_t)
    else:
        if choice not in dec.choices:
            raise ValueError(f"Choix invalide pour {dec.context} : {choice!r}")
        _apply_stepper_choice_raw(state, dec, choice)
    return _advance_stepper(state, stop_at_4a_sub=None, auto_run_4b=True)


_STEP4A_SUB_STOPS: tuple[tuple[str, str], ...] = (
    ("4A2_SIFFLEUR", "4A.1"),
    ("4A3_GOV", "4A.2"),
    ("4A4_LOOP", "4A.3"),
    ("4A_DONE", "4A.4"),
)

AssautHook = Callable[[GameState, int, int, str], DecisionRequest | None]


def _dict_put(
    items: tuple[tuple[int, Any], ...], key: int, value: Any
) -> tuple[tuple[int, Any], ...]:
    d = dict(items)
    d[key] = value
    return tuple(sorted(d.items()))


def _defs_on_gardiens(state: GameState) -> int:
    return sum(
        len(p.defenseurs) for r in state.rayons for p in r.parcelles
    ) + sum(
        len(ts.occupants)
        for tid, ts in state.tiles.items()
        if ts.status == STATUS_ACTIF
        and CATALOG_30_TILES[tid].famille == FAMILLE_GARDIEN
    )


def _infer_turn_cursor_from_concertation(state: GameState) -> TurnCursor:
    cc = state.concertation_cursor
    if cc is None:
        return TurnCursor(stage="TURN_START")
    eff = cc.return_phase if cc.phase == "BUILD_TILE" else cc.phase
    if eff == "3_GOV":
        return TurnCursor(stage="STEP3")
    if eff.startswith("4A"):
        if eff.startswith("4A1"):
            sub_idx = 0
        elif eff.startswith("4A2"):
            sub_idx = 1
        elif eff.startswith("4A3"):
            sub_idx = 2
        else:
            sub_idx = 3
        return TurnCursor(stage="STEP4A", step4a_sub_idx=sub_idx)
    if eff == "5A_SEAT":
        return TurnCursor(stage="STEP5A")
    if eff == "5B_BUILD_GOV":
        return TurnCursor(stage="STEP5B_BUILD")
    if eff == "5A_DONE":
        return TurnCursor(stage="STEP5A_FINISH")
    return TurnCursor(stage="STEP3")


def init_turn_cursor(state: GameState, stage: str = "TURN_START") -> None:
    """Initialise le curseur clonable de tour sur l'étape demandée."""
    if state.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
        from engine.candidat import candidat_init_turn_cursor

        candidat_init_turn_cursor(state, stage)
        return
    if stage == "STEP3_INIT" or stage == "STEP3":
        state.etape = "3_CONSTRUCTIONS"
        state.paravents_ouverts = True
        if stage == "STEP3" and state.concertation_cursor is None:
            state.concertation_cursor = ConcertationCursor(phase="3_GOV", idx=0)
    elif stage == "STEP4A_INIT" or stage == "STEP4A":
        state.etape = "4A_ENGAGEMENT"
        state.paravents_ouverts = True
        if stage == "STEP4A" and state.concertation_cursor is None:
            state.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
    elif stage == "STEP5A_INIT" or stage == "STEP5A":
        state.etape = "5A_ACCALMIE"
        state.paravents_ouverts = True
        if stage == "STEP5A" and state.concertation_cursor is None:
            state.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
    state.turn_cursor = TurnCursor(stage=stage)


def _issue_request(
    state: GameState, cur: TurnCursor, req: DecisionRequest
) -> DecisionRequest:
    stamped = dataclass_replace(req, request_id=cur.next_request_id)
    cur.next_request_id = cur.next_request_id + 1
    cur.pending_decision = stamped
    return stamped


def current_decision_request(state: GameState) -> DecisionRequest | None:
    """Lecture pure et idempotente de la demande de décision active (None si aucune)."""
    cur = state.turn_cursor
    return None if cur is None else cur.pending_decision


def make_decision_observation(
    state: GameState, req: DecisionRequest
) -> PlayerObservation:
    """Construit l'observation immuable et strictement cloisonnée pour `req.seat`."""
    kind = req.kind
    if kind == "WAVE1_EXTRA_MINI" and req.own_wave1_action is not None:
        base_obs = state.make_observation(req.seat)
        obs_after, _legal = _build_obs_after_own_act1(
            base_obs, req.own_wave1_action, req.own_wave1_legal
        )
        return obs_after
    if kind == "PREPLAN_WAVE2" and req.own_wave1_action is not None:
        cur = state.turn_cursor
        mini_for_seat = (
            cur.extra_mini_sub
            if (cur is not None and cur.extra_mini_sub is not None and cur.extra_mini_sub[1] == req.seat)
            else None
        )
        sim = state.clone_fast()
        resolve_wave_simultaneous(
            sim,
            {req.seat: req.own_wave1_action},
            wave=1,
            extra_mini_submission=mini_for_seat,
        )
        sim.wave = 2
        return sim.make_observation(req.seat)
    obs = state.make_observation(req.seat)
    if kind in ("WAVE2_CONFIRM", "OISEAUX_DIE") and (
        req.tentative_wave2 or req.wave2_locked_seats
    ):
        return dataclass_replace(
            obs,
            tentative_wave2=req.tentative_wave2,
            wave2_locked_seats=req.wave2_locked_seats,
        )
    return obs


def _step2_ois_needed(state: GameState) -> tuple[int | None, bool, bool]:
    cfg = state.config
    so = cfg.seat_of(PEUPLE_OISEAUX)
    if so is None:
        return (None, False, False)
    sd_o = state.seat_draws[so]
    if (
        sd_o.drawn_piece is None
        or sd_o.drawn_piece.kind != PIECE_KIND_MACHINE
        or len(sd_o.dice) != 2
    ):
        return (so, False, False)
    m_seat_o = cfg.seat_of(sd_o.drawn_piece.peuple or "")
    is_inactive_o = m_seat_o is not None and (
        state.rayons[m_seat_o].est_rase
        or state.rayons[m_seat_o].machine(sd_o.drawn_piece.subtype or "").couchee
    )
    if is_inactive_o:
        return (so, False, False)
    return (so, True, sd_o.dice[0] != sd_o.dice[1])


def _concertation_to_request(
    state: GameState, cur: TurnCursor, dec: ConcertationDecision
) -> DecisionRequest:
    if dec.callback_kind == "ORDER":
        return _issue_request(
            state,
            cur,
            DecisionRequest(
                request_id=0,
                seat=dec.seat,
                kind="CONCERTATION_ORDER",
                etape=state.etape,
                context=dec.context,
                tile_id=dec.tile_id,
                options=dec.choices,
                order_items=dec.order_items,
            ),
        )
    if dec.callback_kind == "ACCALMIE":
        return _issue_request(
            state,
            cur,
            DecisionRequest(
                request_id=0,
                seat=dec.seat,
                kind="CONCERTATION_ACCALMIE",
                etape=state.etape,
                context=dec.context,
                tile_id=dec.tile_id,
                options=dec.choices,
            ),
        )
    return _issue_request(
        state,
        cur,
        DecisionRequest(
            request_id=0,
            seat=dec.seat,
            kind="CONCERTATION_OPTION",
            etape=state.etape,
            context=dec.context,
            tile_id=dec.tile_id,
            options=dec.choices,
        ),
    )


def _request_to_concertation(req: DecisionRequest) -> ConcertationDecision:
    if req.kind == "CONCERTATION_ORDER":
        cb = "ORDER"
    elif req.kind == "CONCERTATION_ACCALMIE":
        cb = "ACCALMIE"
    else:
        cb = "OPTION"
    return ConcertationDecision(
        seat=req.seat,
        callback_kind=cb,
        context=req.context,
        tile_id=req.tile_id,
        choices=req.options,
        order_items=req.order_items,
    )


def advance_until_decision(
    state: GameState,
    scenario: GameScenario | None = None,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
    stop_at_stage: str | None = None,
    stop_after_turn: bool = False,
    assaut_hook: AssautHook | None = None,
) -> DecisionRequest | None:
    """Avance tous les automatismes jusqu'au prochain choix légal requis ou à la fin de partie."""
    cfg = state.config
    if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT:
        from engine.candidat import candidat_advance_until_decision

        return candidat_advance_until_decision(
            state,
            scenario,
            invariant_hook=invariant_hook,
            stop_at_stage=stop_at_stage,
            stop_after_turn=stop_after_turn,
            assaut_hook=assaut_hook,
        )
    if state.result is not None and not (
        cfg.clairiere
        and state.turn_cursor is not None
        and state.turn_cursor.stage == "STEP5A_INIT"
    ):
        state.turn_cursor = None
        return None
    if state.turn_cursor is None:
        state.turn_cursor = _infer_turn_cursor_from_concertation(state)

    track_m = not state._fast_sim and cfg.track_metrics
    start_tour = state.tour

    while state.result is None or (
        cfg.clairiere
        and state.turn_cursor is not None
        and state.turn_cursor.stage == "STEP5A_INIT"
    ):
        cur = state.turn_cursor
        assert cur is not None
        if cur.pending_decision is not None:
            return cur.pending_decision
        st = cur.stage
        if stop_at_stage is not None and st == stop_at_stage:
            return None
        if st == "GAME_OVER":
            state.turn_cursor = None
            return None

        if st == "TURN_START":
            if stop_after_turn and state.tour > start_tour:
                return None
            if scenario is None:
                return None
            run_step1_ecoute(state, scenario)
            _assert_invariants(state, invariant_hook, "1")
            state.turn_cursor = TurnCursor(
                stage="STEP2_INIT", next_request_id=cur.next_request_id
            )
            continue

        if st == "STEP2_INIT":
            n = cfg.n_players
            state.etape = "2_POSE"
            state.wave1_available = [state.hands[s] >= 1 for s in range(n)]
            state.wave2_available = [state.hands[s] >= 2 for s in range(n)]
            lent_info: tuple[str, int] | None = None
            for tid_l in cfg.active_tiles:
                ts_l = state.tiles[tid_l]
                if ts_l.lent_mini_to_seat is not None and ts_l.lent_mini_in_hand:
                    lent_info = (tid_l, ts_l.lent_mini_to_seat)
                    break
            state.wave = 1
            w1_seats = tuple(
                seat for seat in cfg.universal_seats if state.wave1_available[seat]
            )
            state.turn_cursor = TurnCursor(
                stage="STEP2_V1",
                next_request_id=cur.next_request_id,
                w1_seats=w1_seats,
                lent_info=lent_info,
            )
            continue

        if st == "STEP2_V1":
            if cur.w1_awaiting_extra_mini:
                assert cur.lent_info is not None
                _tid_l, l_seat = cur.lent_info
                base_obs = state.make_observation(l_seat)
                _obs_after, legal_extra = _build_obs_after_own_act1(
                    base_obs, cur.w1_last_action, cur.w1_last_legal
                )
                has_c = cur.w1_has_choice or len(legal_extra) >= 2
                cur.w1_has_choice = has_c
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=l_seat,
                        kind="WAVE1_EXTRA_MINI",
                        etape="2_POSE",
                        context="STEP2_WAVE1_EXTRA_MINI",
                        options=legal_extra,
                        wave=1,
                        own_wave1_action=cur.w1_last_action,
                        own_wave1_legal=cur.w1_last_legal,
                    ),
                )
            if cur.w1_idx < len(cur.w1_seats):
                seat = cur.w1_seats[cur.w1_idx]
                legal = list_legal_wave_actions(state, seat, wave=1)
                has_c = cur.w1_has_choice or len(legal) >= 2
                cur.w1_has_choice = has_c
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=seat,
                        kind="WAVE1",
                        etape="2_POSE",
                        context="STEP2_WAVE1",
                        options=legal,
                        wave=1,
                    ),
                )
            if cur.lent_info is not None and cur.extra_mini_sub is None:
                _tid_l, l_seat = cur.lent_info
                raw_extra = list_legal_wave_actions(state, l_seat, wave=1)
                filtered_extra = tuple(
                    a
                    for a in raw_extra
                    if a[0] != "PASSER"
                    and not (
                        a[0] == "TUILE"
                        and state.tiles[str(a[1])].status == STATUS_EN_REPOUSSE
                    )
                )
                legal_extra_only: tuple[Action, ...] = (
                    filtered_extra if filtered_extra else (("PASSER",),)
                )
                has_c = cur.w1_has_choice or len(legal_extra_only) >= 2
                cur.w1_has_choice = has_c
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=l_seat,
                        kind="WAVE1_EXTRA_MINI",
                        etape="2_POSE",
                        context="STEP2_WAVE1_EXTRA_MINI",
                        options=legal_extra_only,
                        wave=1,
                    ),
                )
            if cur.w1_has_choice:
                state.add_bga_simul_pause(1, 1)
            if cfg.preplan_wave2:
                pp_seats = tuple(
                    s for s in cfg.universal_seats if state.wave2_available[s]
                )
                cur.stage = 'STEP2_PREPLAN'
                cur.preplan_seats = pp_seats
                cur.preplan_idx = 0
            elif cfg.early_oiseaux_die:
                cur.stage = 'STEP2_EARLY_DIE'
            else:
                cur.stage = 'STEP2_V1_RESOLVE'
            continue

        if st == "STEP2_PREPLAN":
            if cur.preplan_idx < len(cur.preplan_seats):
                seat = cur.preplan_seats[cur.preplan_idx]
                w1_dict = dict(cur.w1_subs)
                mini_for_seat = (
                    cur.extra_mini_sub
                    if (cur.extra_mini_sub is not None and cur.extra_mini_sub[1] == seat)
                    else None
                )
                sim = state.clone_fast()
                resolve_wave_simultaneous(
                    sim,
                    {seat: w1_dict[seat]},
                    wave=1,
                    extra_mini_submission=mini_for_seat,
                )
                sim.wave = 2
                legal_pp = list_legal_wave_actions(sim, seat, wave=2)
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=seat,
                        kind="PREPLAN_WAVE2",
                        etape="2_POSE",
                        context="STEP2_PREPLAN_WAVE2",
                        options=legal_pp,
                        wave=2,
                        own_wave1_action=w1_dict[seat],
                    ),
                )
            next_st = "STEP2_EARLY_DIE" if cfg.early_oiseaux_die else "STEP2_V1_RESOLVE"
            cur.stage = next_st
            continue

        if st == "STEP2_EARLY_DIE":
            so = cfg.seat_of(PEUPLE_OISEAUX)
            if so is not None:
                draw = state.seat_draws[so]
                if draw.drawn_piece is not None and len(draw.dice) == 2:
                    return _issue_request(
                        state,
                        cur,
                        DecisionRequest(
                            request_id=0,
                            seat=so,
                            kind="EARLY_DIE",
                            etape="2_POSE",
                            context="STEP2_EARLY_OISEAUX_DIE",
                            options=(0, 1),
                            wave=1,
                            piece=draw.drawn_piece,
                            dice=(draw.dice[0], draw.dice[1]),
                        ),
                    )
            cur.stage = 'STEP2_V1_RESOLVE'
            continue

        if st == "STEP2_V1_RESOLVE":
            resolve_wave_simultaneous(
                state,
                dict(cur.w1_subs),
                wave=1,
                extra_mini_submission=cur.extra_mini_sub,
            )
            _assert_invariants(state, invariant_hook, "2.V1")
            cur.stage = 'STEP2_V2_INIT'
            continue

        if st == "STEP2_V2_INIT":
            state.wave = 2
            w2_active_seats = tuple(
                seat for seat in cfg.universal_seats if state.wave2_available[seat]
            )
            _so, need_ois_obs, ois_has_choice = _step2_ois_needed(state)
            cur.stage = 'STEP2_V2'
            cur.w2_active_seats = w2_active_seats
            cur.w2_idx = 0
            cur.w2_awaiting_lock = False
            cur.w2_subs = ()
            cur.w2_locked = ()
            cur.w2_legal = ()
            cur.w2_has_choice = False
            cur.need_ois_obs = need_ois_obs
            cur.ois_has_choice = ois_has_choice
            cur.refl_seats = ()
            cur.refl_idx = 0
            cur.w2_final_subs = ()
            cur.w2_changed = 0
            cur.ois_confirm_pending = False
            continue

        if st == "STEP2_V2":
            if cur.w2_idx < len(cur.w2_active_seats):
                seat = cur.w2_active_seats[cur.w2_idx]
                w2_legal_d = dict(cur.w2_legal)
                if cur.w2_awaiting_lock:
                    legal = w2_legal_d[seat]
                    chosen = dict(cur.w2_subs)[seat]
                    return _issue_request(
                        state,
                        cur,
                        DecisionRequest(
                            request_id=0,
                            seat=seat,
                            kind="WAVE2_LOCK",
                            etape="2_POSE",
                            context="STEP2_WAVE2_LOCK",
                            options=legal,
                            wave=2,
                            own_wave2_chosen=chosen,
                        ),
                    )
                legal = list_legal_wave_actions(state, seat, wave=2)
                new_legal = _dict_put(cur.w2_legal, seat, legal)
                has_c = cur.w2_has_choice or len(legal) >= 2
                pp_d = dict(cur.preplan_plans)
                if pp_d:
                    plan = pp_d[seat]
                    act = next((candidate for candidate in plan if candidate in legal), ())
                    if track_m:
                        state.metrics.preplanned_moves += 1
                        state.metrics.fallback_moves += int(act != plan[0])
                    if act not in legal:
                        raise ValueError(
                            f"Action Vague 2 illégale pour siège {seat} : {act!r}"
                        )
                    new_subs = _dict_put(cur.w2_subs, seat, act)
                    new_locked = _dict_put(cur.w2_locked, seat, True)
                    cur.w2_idx = cur.w2_idx + 1
                    cur.w2_subs = new_subs
                    cur.w2_locked = new_locked
                    cur.w2_legal = new_legal
                    cur.w2_has_choice = has_c
                    continue
                cur.w2_legal = new_legal
                cur.w2_has_choice = has_c
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=seat,
                        kind="WAVE2",
                        etape="2_POSE",
                        context="STEP2_WAVE2",
                        options=legal,
                        wave=2,
                    ),
                )

            locked_d = dict(cur.w2_locked)
            refl_seats = tuple(s for s in cur.w2_active_seats if not locked_d[s])
            cur.refl_seats = refl_seats
            cur.refl_idx = 0
            cur.w2_final_subs = cur.w2_subs
            cur.w2_changed = 0
            cur.ois_confirm_pending = False
            if cfg.oiseaux_prechoix_vague2:
                cur.stage = 'STEP2_V2_OIS_PRE'
            else:
                if cur.w2_has_choice:
                    state.add_bga_simul_pause(1, 1)
                if cfg.wave2_confirm_pass and refl_seats:
                    cur.stage = 'STEP2_V2_CONFIRM'
                else:
                    so = cfg.seat_of(PEUPLE_OISEAUX)
                    w2_subs_d = dict(cur.w2_subs)
                    if (not cur.w2_has_choice and cur.ois_has_choice) or (
                        cur.w2_has_choice
                        and cur.ois_has_choice
                        and any(s != so for s in w2_subs_d)
                    ):
                        state.add_bga_simul_pause(1, 1)
                    cur.stage = 'STEP2_V2_OIS_POST'
            continue

        if st == "STEP2_V2_OIS_PRE":
            so = cfg.seat_of(PEUPLE_OISEAUX)
            if cur.need_ois_obs and so is not None:
                sd_o = state.seat_draws[so]
                assert sd_o.drawn_piece is not None
                if not cur.ois_has_choice:
                    sd_o.kept_die = sd_o.dice[0]
                    sd_o.discarded_die = sd_o.dice[1]
                elif cur.early_die is not None:
                    sd_o.kept_die = sd_o.dice[cur.early_die]
                    sd_o.discarded_die = sd_o.dice[1 - cur.early_die]
                elif not cur.ois_confirm_pending:
                    return _issue_request(
                        state,
                        cur,
                        DecisionRequest(
                            request_id=0,
                            seat=so,
                            kind="OISEAUX_DIE",
                            etape="2_POSE",
                            context="STEP2_OISEAUX_DIE_PRE",
                            options=(0, 1),
                            wave=2,
                            piece=sd_o.drawn_piece,
                            dice=(sd_o.dice[0], sd_o.dice[1]),
                        ),
                    )
            if cur.w2_has_choice or (cur.ois_has_choice and cur.early_die is None):
                state.add_bga_simul_pause(1, 1)
            next_st = (
                "STEP2_V2_CONFIRM"
                if (cfg.wave2_confirm_pass and cur.refl_seats)
                else "STEP2_V2_FINISH"
            )
            cur.stage = next_st
            cur.ois_confirm_pending = False
            continue

        if st == "STEP2_V2_CONFIRM":
            w2_subs_d = dict(cur.w2_subs)
            locked_d = dict(cur.w2_locked)
            locked_tup = tuple(s for s in cfg.universal_seats if locked_d.get(s, False))
            if cur.refl_idx < len(cur.refl_seats):
                seat = cur.refl_seats[cur.refl_idx]
                tent_tup = tuple(
                    (s, w2_subs_d[s]) for s in cfg.universal_seats if s in w2_subs_d
                )
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=seat,
                        kind="WAVE2_CONFIRM",
                        etape="2_POSE",
                        context="STEP2_WAVE2_CONFIRM",
                        options=dict(cur.w2_legal)[seat],
                        wave=2,
                        tentative_wave2=tent_tup,
                        wave2_locked_seats=locked_tup,
                    ),
                )
            so = cfg.seat_of(PEUPLE_OISEAUX)
            if (
                cfg.oiseaux_prechoix_vague2
                and cur.ois_has_choice
                and so is not None
                and cur.early_die is None
                and not cur.ois_confirm_pending
            ):
                sd_o = state.seat_draws[so]
                assert sd_o.drawn_piece is not None
                w2_fin_d = dict(cur.w2_final_subs)
                ois_tent_tup = tuple(
                    (s, w2_fin_d[so] if s == so else w2_subs_d[s])
                    for s in cfg.universal_seats
                    if s in w2_subs_d
                )
                return _issue_request(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=so,
                        kind="OISEAUX_DIE",
                        etape="2_POSE",
                        context="STEP2_OISEAUX_DIE_CONFIRM",
                        options=(0, 1),
                        wave=2,
                        tentative_wave2=ois_tent_tup,
                        wave2_locked_seats=locked_tup,
                        piece=sd_o.drawn_piece,
                        dice=(sd_o.dice[0], sd_o.dice[1]),
                    ),
                )
            if track_m:
                state.metrics.w2_revision_rounds += 1
                state.metrics.w2_revised_moves += cur.w2_changed
            state.add_phys_op(1, len(cur.refl_seats))
            state.add_bga_simul_pause(1, 1)
            next_st = (
                "STEP2_V2_FINISH" if cfg.oiseaux_prechoix_vague2 else "STEP2_V2_OIS_POST"
            )
            cur.stage = next_st
            cur.ois_confirm_pending = False
            continue

        if st == "STEP2_V2_OIS_POST":
            so = cfg.seat_of(PEUPLE_OISEAUX)
            if cur.need_ois_obs and so is not None:
                sd_o = state.seat_draws[so]
                assert sd_o.drawn_piece is not None
                if cur.early_die is not None:
                    sd_o.kept_die = sd_o.dice[cur.early_die]
                    sd_o.discarded_die = sd_o.dice[1 - cur.early_die]
                else:
                    w2_fin_d = dict(cur.w2_final_subs)
                    locked_d = dict(cur.w2_locked)
                    locked_tup = tuple(
                        s for s in cfg.universal_seats if locked_d.get(s, False)
                    )
                    final_tent_tup = tuple(
                        (s, w2_fin_d[s]) for s in cfg.universal_seats if s in w2_fin_d
                    )
                    return _issue_request(
                        state,
                        cur,
                        DecisionRequest(
                            request_id=0,
                            seat=so,
                            kind="OISEAUX_DIE",
                            etape="2_POSE",
                            context="STEP2_OISEAUX_DIE_POST",
                            options=(0, 1),
                            wave=2,
                            tentative_wave2=final_tent_tup,
                            wave2_locked_seats=locked_tup,
                            piece=sd_o.drawn_piece,
                            dice=(sd_o.dice[0], sd_o.dice[1]),
                        ),
                    )
            cur.stage = 'STEP2_V2_FINISH'
            continue

        if st == "STEP2_V2_FINISH":
            resolve_wave_simultaneous(state, dict(cur.w2_final_subs), wave=2)
            if track_m:
                m = state.metrics
                for tid in cfg.active_tiles:
                    ts = state.tiles[tid]
                    if ts.status == STATUS_A_CONSTRUIRE:
                        occ = len(ts.occupants) + (1 if ts.tambour else 0)
                        if occ >= 1:
                            m.tile_first_invest_turn.setdefault(tid, state.tour)
                            m.tile_invest_pawns_total[tid] = (
                                m.tile_invest_pawns_total.get(tid, 0) + occ
                            )
            _assert_invariants(state, invariant_hook, "2.V2")
            cur.stage = 'STEP2_REVEAL'
            continue

        if st == "STEP2_REVEAL":
            state.wave = 0
            _reveal_and_apply_toucan(state)
            _assert_invariants(state, invariant_hook, "2.Rev")
            cur.stage = 'STEP3_INIT'
            continue

        if st == "STEP3_INIT":
            state.etape = "3_CONSTRUCTIONS"
            state.paravents_ouverts = True
            if cfg.build_end_of_turn:
                state.concertation_cursor = None
                _assert_invariants(state, invariant_hook, "3")
                state.turn_cursor = TurnCursor(
                    stage="STEP4A_INIT", next_request_id=cur.next_request_id
                )
                continue
            state.reset_bga_seq_actor()
            state.concertation_cursor = ConcertationCursor(phase="3_GOV", idx=0)
            state.turn_cursor = TurnCursor(
                stage="STEP3", next_request_id=cur.next_request_id
            )
            continue

        if st == "STEP3":
            dec = _advance_stepper(
                state, stop_at_4a_sub="4A1_INIT", auto_run_4b=False
            )
            if dec is not None:
                n_opts = 2 if dec.callback_kind == "ORDER" else len(dec.choices)
                state.add_bga_seq_pause(2, dec.seat, n_opts, dec.tile_id)
                return _concertation_to_request(state, cur, dec)
            state.concertation_cursor = None
            if track_m:
                orphan = 0
                for ts in state.tiles.values():
                    if ts.status == STATUS_A_CONSTRUIRE:
                        orphan += len(ts.occupants) + (1 if ts.tambour else 0)
                state.metrics.orphan_build_pawns += orphan
            _assert_invariants(state, invariant_hook, "3")
            state.turn_cursor = TurnCursor(
                stage="STEP4A_INIT", next_request_id=cur.next_request_id
            )
            continue

        if st == "STEP4A_INIT":
            state.etape = "4A_ENGAGEMENT"
            state.paravents_ouverts = True
            state.reset_bga_seq_actor()
            state.concertation_cursor = ConcertationCursor(phase="4A1_INIT")
            state.turn_cursor = TurnCursor(
                stage="STEP4A",
                next_request_id=cur.next_request_id,
                step4a_sub_idx=0,
            )
            continue

        if st == "STEP4A":
            if cur.step4a_sub_idx >= len(_STEP4A_SUB_STOPS):
                state.concertation_cursor = None
                state.turn_cursor = TurnCursor(
                    stage="STEP4B_INIT", next_request_id=cur.next_request_id
                )
                continue
            stop_sub, hook_lbl = _STEP4A_SUB_STOPS[cur.step4a_sub_idx]
            dec = _advance_stepper(
                state, stop_at_4a_sub=stop_sub, auto_run_4b=False
            )
            if dec is not None:
                n_opts = 2 if dec.callback_kind == "ORDER" else len(dec.choices)
                state.add_bga_seq_pause(3, dec.seat, n_opts, dec.tile_id)
                return _concertation_to_request(state, cur, dec)
            _assert_invariants(state, invariant_hook, hook_lbl)
            next_sub = cur.step4a_sub_idx + 1
            if next_sub >= len(_STEP4A_SUB_STOPS):
                state.concertation_cursor = None
                state.turn_cursor = TurnCursor(
                    stage="STEP4B_INIT", next_request_id=cur.next_request_id
                )
            else:
                cur.step4a_sub_idx = next_sub
            continue

        if st == "STEP4B_INIT":
            if assaut_hook is None and cfg.ruleset_profile == RULESET_PROFILE_RC:
                run_step4b_assaut(state, invariant_hook=invariant_hook)
                cur.stage = "STEP5A_INIT"
                continue
            state.etape = "4B_ASSAUT"
            state.turn_cursor = TurnCursor(
                stage="STEP4B",
                next_request_id=cur.next_request_id,
                assaut_col=1,
                assaut_sub="T1",
            )
            continue

        if st == "STEP4B":
            if cur.assaut_col > TRACK_LEN:
                cur.stage = 'STEP4B_BILAN'
                continue
            col = cur.assaut_col
            if cur.assaut_sub == "T1":
                _step4b_reve_col(state, col, invariant_hook=invariant_hook)
                cur.assaut_sub = 'T2_INIT'
                continue
            if cur.assaut_sub == "T2_INIT":
                remaining = _step4b_collect_remaining(state, col)
                cur.assaut_sub = 'T2_MACHINE'
                cur.assaut_remaining = remaining
                cur.assaut_machine_idx = 0
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                continue
            if cur.assaut_sub == "T2_MACHINE":
                if cur.assaut_machine_idx >= len(cur.assaut_remaining):
                    cur.assaut_col = col + 1
                    cur.assaut_sub = 'T1'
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
                        stamped = _issue_request(
                            state,
                            cur,
                            dataclass_replace(
                                hook_req,
                                kind="ASSAUT_CHOICE",
                                etape="4B_ASSAUT",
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
                _step4b_resolve_machine(
                    state, col, ms, mt, invariant_hook=invariant_hook
                )
                cur.assaut_machine_idx = cur.assaut_machine_idx + 1
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                continue
            raise RuntimeError(f"Sous-étape 4.B inconnue : {cur.assaut_sub!r}")

        if st == "STEP4B_BILAN":
            _step4b_finalize_bilan(state, invariant_hook=invariant_hook)
            state.turn_cursor = TurnCursor(
                stage="STEP5A_INIT", next_request_id=cur.next_request_id
            )
            continue

        if st == "STEP5A_INIT":
            defs_before = _defs_on_gardiens(state) if track_m else 0
            state.etape = "5A_ACCALMIE"
            state.paravents_ouverts = True
            if cfg.clairiere and (state.result is not None or all(state.col_sombre)):
                state.concertation_cursor = None
                _assert_invariants(state, invariant_hook, "5A")
                if track_m:
                    state.metrics.turn_snapshots.append(
                        _capture_turn_snapshot(state, defs_before)
                    )
                if state.result is not None:
                    state.turn_cursor = None
                    return None
                state.turn_cursor = TurnCursor(
                    stage="STEP5B_MENAGE", next_request_id=cur.next_request_id
                )
                continue
            state.concertation_cursor = ConcertationCursor(phase="5A_SEAT", idx=0)
            state.turn_cursor = TurnCursor(
                stage="STEP5A",
                next_request_id=cur.next_request_id,
                accalmie_had_choice=False,
                defs_before_5a=defs_before,
            )
            continue

        if st == "STEP5A":
            dec = _advance_stepper(
                state, stop_at_4a_sub="5B_BUILD_INIT", auto_run_4b=False
            )
            if dec is not None:
                cur.accalmie_had_choice = True
                return _concertation_to_request(state, cur, dec)
            cur.stage = 'STEP5A_FINISH'
            continue

        if st == "STEP5A_FINISH":
            if cur.accalmie_had_choice:
                state.add_bga_simul_pause(4, 1)
            state.concertation_cursor = None
            tri_res = finish_accalmie(state, invariant_hook=invariant_hook)
            if tri_res is not None:
                if track_m:
                    state.metrics.turn_snapshots.append(
                        _capture_turn_snapshot(state, cur.defs_before_5a)
                    )
                state.turn_cursor = None
                return None
            if cfg.build_end_of_turn:
                cur.stage = 'STEP5B_BUILD_INIT'
                continue
            if track_m:
                state.metrics.turn_snapshots.append(
                    _capture_turn_snapshot(state, cur.defs_before_5a)
                )
            state.turn_cursor = TurnCursor(
                stage="STEP5B_MENAGE", next_request_id=cur.next_request_id
            )
            continue

        if st == "STEP5B_BUILD_INIT":
            if all(state.col_sombre):
                if track_m:
                    orphan = 0
                    for ts in state.tiles.values():
                        if ts.status == STATUS_A_CONSTRUIRE:
                            orphan += len(ts.occupants) + (1 if ts.tambour else 0)
                    state.metrics.orphan_build_pawns += orphan
                _assert_invariants(state, invariant_hook, "5B_BUILD")
                if track_m:
                    state.metrics.turn_snapshots.append(
                        _capture_turn_snapshot(state, cur.defs_before_5a)
                    )
                state.turn_cursor = TurnCursor(
                    stage="STEP5B_MENAGE", next_request_id=cur.next_request_id
                )
                continue
            state.etape = "5B_MENAGE"
            state.paravents_ouverts = True
            state.reset_bga_seq_actor()
            state.concertation_cursor = ConcertationCursor(phase="5B_BUILD_GOV", idx=0)
            cur.stage = 'STEP5B_BUILD'
            continue

        if st == "STEP5B_BUILD":
            dec = _advance_stepper(state, stop_at_4a_sub=None, auto_run_4b=False)
            if dec is not None:
                n_opts = 2 if dec.callback_kind == "ORDER" else len(dec.choices)
                state.add_bga_seq_pause(2, dec.seat, n_opts, dec.tile_id)
                return _concertation_to_request(state, cur, dec)
            state.concertation_cursor = None
            if track_m:
                orphan = 0
                for ts in state.tiles.values():
                    if ts.status == STATUS_A_CONSTRUIRE:
                        orphan += len(ts.occupants) + (1 if ts.tambour else 0)
                state.metrics.orphan_build_pawns += orphan
            _assert_invariants(state, invariant_hook, "5B_BUILD")
            if track_m:
                state.metrics.turn_snapshots.append(
                    _capture_turn_snapshot(state, cur.defs_before_5a)
                )
            state.turn_cursor = TurnCursor(
                stage="STEP5B_MENAGE", next_request_id=cur.next_request_id
            )
            continue

        if st == "STEP5B_MENAGE":
            res_5b = run_step5b_menage_ou_decompte(state, invariant_hook=invariant_hook)
            if res_5b is not None:
                state.turn_cursor = None
                return None
            state.turn_cursor = TurnCursor(
                stage="TURN_START", next_request_id=cur.next_request_id
            )
            if stop_after_turn:
                return None
            continue

        raise RuntimeError(f"Étape TurnCursor inconnue : {st!r}")

    state.turn_cursor = None
    return None


def apply_decision(
    state: GameState,
    choice: Any,
    scenario: GameScenario | None = None,
    *,
    actor_seat: int | None = None,
    request_id: int | None = None,
) -> None:
    """Valide et applique exactement une fois la décision active, puis efface `pending_decision`."""
    del scenario
    if state.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
        from engine.candidat import candidat_apply_decision

        candidat_apply_decision(
            state,
            choice,
            actor_seat=actor_seat,
            request_id=request_id,
        )
        return
    cur = state.turn_cursor
    if cur is None or cur.pending_decision is None:
        raise RuntimeError("Aucune demande de décision active sur state.turn_cursor.")
    req = cur.pending_decision
    if actor_seat is not None and actor_seat != req.seat:
        raise ValueError(
            f"Siège décideur invalide : reçu {actor_seat}, attendu {req.seat} (requête {req.request_id})"
        )
    if request_id is not None and request_id != req.request_id:
        raise ValueError(
            f"Identifiant de requête invalide : reçu {request_id}, attendu {req.request_id}"
        )
    kind = req.kind
    cfg = state.config
    if kind == "WAVE1":
        if choice not in req.options:
            raise ValueError(
                f"Action Vague 1 illégale pour siège {req.seat} : {choice!r}"
            )
        new_subs = _dict_put(cur.w1_subs, req.seat, choice)
        if cur.lent_info is not None and cur.lent_info[1] == req.seat:
            cur.pending_decision = None
            cur.w1_subs = new_subs
            cur.w1_awaiting_extra_mini = True
            cur.w1_last_action = choice
            cur.w1_last_legal = req.options
        else:
            cur.pending_decision = None
            cur.w1_subs = new_subs
            cur.w1_idx = cur.w1_idx + 1
        return
    if kind == "WAVE1_EXTRA_MINI":
        if choice not in req.options:
            raise ValueError(
                f"Action Vague 1 Mini-Tuile illégale pour siège {req.seat} : {choice!r}"
            )
        assert cur.lent_info is not None
        tid_l, l_seat = cur.lent_info
        if cur.w1_awaiting_extra_mini:
            cur.pending_decision = None
            cur.extra_mini_sub = (tid_l, l_seat, choice)
            cur.w1_awaiting_extra_mini = False
            cur.w1_last_action = None
            cur.w1_last_legal = ()
            cur.w1_idx = cur.w1_idx + 1
        else:
            cur.pending_decision = None
            cur.extra_mini_sub = (tid_l, l_seat, choice)
        return
    if kind == "PREPLAN_WAVE2":
        if choice not in req.options:
            raise ValueError("Intention anticipée illégale")
        same = (
            (("TUILE", choice[1], False),)
            if choice[0] == "TUILE" and choice[2]
            else ()
        )
        initial = list_legal_wave_actions(state, req.seat, wave=2)
        plan = tuple(dict.fromkeys((choice, *same, *req.options, *initial, ("PASSER",))))
        cur.pending_decision = None
        cur.preplan_plans = _dict_put(cur.preplan_plans, req.seat, plan)
        cur.preplan_idx = cur.preplan_idx + 1
        return
    if kind == "EARLY_DIE":
        if choice not in (0, 1):
            raise ValueError(f"Index de dé Oiseaux invalide : {choice!r}")
        if (
            not state._fast_sim
            and cfg.track_metrics
            and len(req.dice) == 2
            and req.dice[0] != req.dice[1]
        ):
            state.metrics.early_dice += 1
        cur.pending_decision = None
        cur.early_die = int(choice)
        cur.stage = 'STEP2_V1_RESOLVE'
        return
    if kind == "WAVE2":
        if choice not in req.options:
            raise ValueError(
                f"Action Vague 2 illégale pour siège {req.seat} : {choice!r}"
            )
        new_subs = _dict_put(cur.w2_subs, req.seat, choice)
        if not cfg.wave2_confirm_pass or len(req.options) <= 1:
            cur.pending_decision = None
            cur.w2_subs = new_subs
            cur.w2_locked = _dict_put(cur.w2_locked, req.seat, True)
            cur.w2_idx = cur.w2_idx + 1
        else:
            cur.pending_decision = None
            cur.w2_subs = new_subs
            cur.w2_awaiting_lock = True
        return
    if kind == "WAVE2_LOCK":
        if not isinstance(choice, bool):
            raise ValueError(f"Verrouillage Vague 2 invalide : {choice!r}")
        cur.pending_decision = None
        cur.w2_locked = _dict_put(cur.w2_locked, req.seat, bool(choice))
        cur.w2_awaiting_lock = False
        cur.w2_idx = cur.w2_idx + 1
        return
    if kind == "WAVE2_CONFIRM":
        if choice not in req.options:
            raise ValueError(
                f"Action confirmée Vague 2 illégale pour siège {req.seat} : {choice!r}"
            )
        orig = dict(cur.w2_subs)[req.seat]
        changed = cur.w2_changed + (1 if choice != orig else 0)
        cur.pending_decision = None
        cur.w2_final_subs = _dict_put(cur.w2_final_subs, req.seat, choice)
        cur.w2_changed = changed
        cur.refl_idx = cur.refl_idx + 1
        return
    if kind == "OISEAUX_DIE":
        if choice not in (0, 1):
            raise ValueError(f"Index de dé Oiseaux invalide : {choice!r}")
        sd_o = state.seat_draws[req.seat]
        idx = int(choice)
        sd_o.kept_die = sd_o.dice[idx]
        sd_o.discarded_die = sd_o.dice[1 - idx]
        if cur.stage == "STEP2_V2_OIS_PRE" or cur.stage == "STEP2_V2_CONFIRM":
            cur.pending_decision = None
            cur.ois_confirm_pending = True
        else:
            cur.pending_decision = None
            cur.stage = 'STEP2_V2_FINISH'
        return
    if kind == "CONCERTATION_ORDER":
        ch_t = tuple(str(x) for x in choice)
        if set(ch_t) != set(req.order_items) or len(ch_t) != len(req.order_items):
            raise ValueError(f"Ordre invalide pour {req.context} : {choice!r}")
        _apply_stepper_choice_raw(state, _request_to_concertation(req), ch_t)
        cur.pending_decision = None
        return
    if kind == "CONCERTATION_OPTION":
        if choice not in req.options:
            raise ValueError(f"Option invalide pour {req.context} : {choice!r}")
        _apply_stepper_choice_raw(state, _request_to_concertation(req), choice)
        cur.pending_decision = None
        return
    if kind == "CONCERTATION_ACCALMIE":
        if choice not in req.options:
            raise ValueError(
                f"Action d'Accalmie illégale pour siège {req.seat} : {choice!r}"
            )
        _apply_stepper_choice_raw(state, _request_to_concertation(req), choice)
        cur.pending_decision = None
        return
    if kind == "ASSAUT_CHOICE":
        if choice not in req.options:
            raise ValueError(
                f"Choix d'Assaut illégal pour siège {req.seat} : {choice!r}"
            )
        cur.pending_decision = None
        cur.assaut_pending_handled = True
        cur.assaut_pending_choice = choice
        return
    raise ValueError(f"Type de DecisionRequest inconnu : {kind!r}")


def dispatch_agent_decision(
    state: GameState, req: DecisionRequest, agent: Agent
) -> Any:
    """Interroge `agent` avec une observation strictement cloisonnée pour `req`."""
    kind = req.kind
    if kind == "WAVE2_LOCK":
        lock_fn = getattr(agent, "choose_wave2_lock", None)
        if lock_fn is None:
            return True
        obs = make_decision_observation(state, req)
        return bool(lock_fn(obs, req.own_wave2_chosen, req.options))
    obs = make_decision_observation(state, req)
    if kind in ("WAVE1", "WAVE1_EXTRA_MINI", "WAVE2", "WAVE2_CONFIRM", "PREPLAN_WAVE2"):
        return agent.choose_wave_action(obs, req.options, wave=req.wave)
    if kind in ("EARLY_DIE", "OISEAUX_DIE"):
        assert req.piece is not None
        return agent.choose_oiseaux_die(obs, req.piece, (req.dice[0], req.dice[1]))
    if kind == "CONCERTATION_ORDER":
        return agent.choose_order(obs, req.context, req.order_items)
    if kind == "CONCERTATION_OPTION" or kind == "ASSAUT_CHOICE":
        return agent.choose_option(obs, req.context, req.tile_id, req.options)
    if kind == "CONCERTATION_ACCALMIE":
        return agent.choose_accalmie_action(obs, req.options)
    raise ValueError(f"Type de décision non géré par dispatch_agent_decision : {kind!r}")


def play_from_cursor(
    state: GameState,
    agent: Agent,
    scenario: GameScenario | None = None,
    *,
    check_invariants: bool = False,
    invariant_hook: Callable[[str, GameState], None] | None = None,
    stop_at_stage: str | None = None,
    stop_after_turn: bool = False,
    assaut_hook: AssautHook | None = None,
) -> GameResult | None:
    """Pilote commun : exécute depuis `state.turn_cursor` via advance/dispatch/apply."""
    if check_invariants:
        if invariant_hook is None:
            hook: Callable[[str, GameState], None] | None = _default_invariant_hook
        else:

            def _combined_hook(label: str, st: GameState) -> None:
                _default_invariant_hook(label, st)
                invariant_hook(label, st)

            hook = _combined_hook
    else:
        hook = invariant_hook
    while True:
        req = advance_until_decision(
            state,
            scenario,
            invariant_hook=hook,
            stop_at_stage=stop_at_stage,
            stop_after_turn=stop_after_turn,
            assaut_hook=assaut_hook,
        )
        if req is None:
            if (
                state.fact_journal is not None
                and not state._fast_sim
                and scenario is not None
            ):
                state.fact_journal.sync_state_meta(
                    state, scenario_seed=scenario.scenario_seed
                )
            if (
                state.result is not None
                and state.candidat_pending_projection is not None
                and scenario is not None
            ):
                proj = state.candidat_pending_projection
                state.candidat_pending_projection = None
                proj_res = play_from_cursor(
                    proj,
                    agent,
                    scenario,
                    check_invariants=check_invariants,
                )
                if proj_res is not None:
                    state.projected_t7_result = proj_res
                    state.projected_t7_metrics = (
                        proj.metrics.clone() if not proj._fast_sim else None
                    )
                    state.projected_t7_ray_trees = tuple(
                        r.total_arbres() for r in proj.rayons
                    )
                    state.projected_t7_ray_razed = tuple(
                        r.est_rase for r in proj.rayons
                    )
                    if state.fact_journal is not None and not state._fast_sim:
                        state.fact_journal.record_projected_t7(proj, proj_res)
            return state.result
        choice = dispatch_agent_decision(state, req, agent)
        apply_decision(
            state,
            choice,
            scenario,
            actor_seat=req.seat,
            request_id=req.request_id,
        )


def play_game(
    state: GameState,
    scenario: GameScenario,
    agent: Agent,
    *,
    check_invariants: bool = True,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult:
    """Exécute une partie complète v1.0-rc1 S1/S2 du Tour 1 jusqu'au Triomphe ou Décompte final."""
    res = play_from_cursor(
        state,
        agent,
        scenario,
        check_invariants=check_invariants,
        invariant_hook=invariant_hook,
    )
    assert res is not None
    return res


# Re-exports utiles pour les appelants
__all__ = (
    "PIECE_KIND_INFILTRE",
    "PIECE_KIND_MACHINE",
    "PIECE_KIND_MINI_TUILE",
    "Action",
    "Agent",
    "AssautHook",
    "ConcertationDecision",
    "Sequence",
    "advance_until_decision",
    "apply_concertation_choice",
    "apply_decision",
    "avancer_machine",
    "current_decision_request",
    "demonter_tuile",
    "dispatch_agent_decision",
    "enraciner_tuile",
    "glisser_reve",
    "init_concertation_stepper",
    "init_turn_cursor",
    "list_accalmie_actions",
    "list_legal_wave_actions",
    "make_decision_observation",
    "play_from_cursor",
    "play_game",
    "query_concertation_decision",
    "reconstruct_open_state",
    "reculer_machine",
    "resolve_wave_simultaneous",
    "run_step1_ecoute",
    "run_step2_pose_et_revelation",
    "run_step3_constructions",
    "run_step4a_engagement",
    "run_step4b_assaut",
    "run_step5a_accalmie",
    "run_step5b_end_of_turn_constructions",
    "run_step5b_menage_ou_decompte",
)
