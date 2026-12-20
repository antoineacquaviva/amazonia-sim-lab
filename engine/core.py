"""Moteur v1.0-rc1 consolidé S1 en 5 étapes (Assaut 4.B 100 % automatique sans agent)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any, Protocol

from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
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
from engine.regles import (
    build_triomphe_result,
    check_triomphe_outcome,
    compute_advance_dest,
    compute_final_scoring,
    compute_recul_dest,
    next_wooded_toward_border,
    next_wooded_toward_heart,
)
from engine.rng import (
    BOTO_BAG_PIECE,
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
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    GameResult,
    GameState,
    PlayerObservation,
    audit_invariants,
)

Action = tuple[Any, ...]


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


def demonter_tuile(state: GameState, tile_id: str) -> None:
    """Démonte une tuile active (retour à A_CONSTRUIRE, libération de ses occupants/effets)."""
    ts = state.tiles[tile_id]
    td = CATALOG_30_TILES[tile_id]
    if ts.occupants:
        for s in ts.occupants:
            state.hands[s] += 1
        ts.occupants.clear()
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
        state.bag.append(cap)
        ts.anaconda_captive_piece = None
        if ts.anaconda_has_piege:
            state.reserve_pieges += 1
            ts.anaconda_has_piege = False
    ts.status = STATUS_A_CONSTRUIRE


def enraciner_tuile(state: GameState, tile_id: str) -> None:
    """Passe définitivement une tuile active (hors sac) à l'état EN_REPOUSSE."""
    ts = state.tiles[tile_id]
    if tile_id == "#09" and ts.anaconda_captive_piece is not None:
        state.inc_clause("anaconda_liberation_enracinement")
    demonter_tuile(state, tile_id)
    ts.status = STATUS_EN_REPOUSSE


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
        enraciner_tuile(state, tile_id)
        return True
    ts.reve_col = dst_col
    return True


def _vider_parcelle(state: GameState, seat: int, rang: int) -> None:
    """Procédure immédiate §1.4 lorsqu'une parcelle passe à 0 palet."""
    ray = state.rayons[seat]
    p = ray.parcel(rang)
    if p.est_boisee:
        return

    # 1) Défenseurs -> main de leur propriétaire
    if p.defenseurs:
        for owner in p.defenseurs:
            state.hands[owner] += 1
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
                mach.pos = 0
                if mach.anneaux > 0:
                    state.inc_clause("machine_retiree_avec_anneau")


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
    state.tisseur_actif_debut_tour = state.is_tile_active("#30")
    if state.tisseur_actif_debut_tour:
        state.inc_clause("tisseur_visibilite_active")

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
            if piece == PATRON_PIECE:
                state.patron_ray = seat
                sd.patron_drawn_this_turn = True
                state.inc_clause("patron_pioche_repioche")
                state.record_event(f"T{tour} PATRON -> {peuple}", public=True)
                continue
            if piece.kind == PIECE_KIND_INFILTRE:
                assert piece.peuple is not None
                owner = cfg.seat_of(piece.peuple)
                assert owner is not None
                state.infiltre_in_bag[owner] = False
                state.hands[owner] += 1
                sd.infiltre_returned_owner = owner
                sd.drawn_piece = None
                sd.dice = ()
                state.inc_clause("infiltre_retour_public")
                state.record_event(
                    f"T{tour} INFILTRE rendu à {piece.peuple} par {peuple}",
                    public=True,
                )
                break
            if piece.kind == PIECE_KIND_MINI_TUILE:
                sd.drawn_piece = piece
                sd.dice = ()
                tid = "#02" if piece == JAGUAR_BAG_PIECE else "#08"
                state.tiles[tid].drawn_by_seat = seat
                break
            # Jeton Machine
            assert piece.kind == PIECE_KIND_MACHINE
            sd.drawn_piece = piece
            d1, d2 = dice_tour[peuple]
            sd.dice = (d1, d2) if peuple == PEUPLE_OISEAUX else (d1,)
            break


# --- Étape 2 — Pose des Défenseurs (2 vagues simultanées muettes) & Révélation ---


def list_legal_wave_actions(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Liste exacte des poses légales (obligation S1-4 : PASSER uniquement si aucune pose légale)."""
    cfg = state.config
    peuple = cfg.peuples[seat]
    actions: list[Action] = []

    if wave == 1:
        # 1) Parcelle boisée non couverte de SON PROPRE rayon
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
            ts = state.tiles[tid]
            td = CATALOG_30_TILES[tid]
            if tid in own_set:
                allowed = ts.status == STATUS_A_CONSTRUIRE or (
                    td.is_voluntary_gardien and ts.status == STATUS_ACTIF
                )
            else:
                allowed = td.famille == FAMILLE_REVE and ts.status == STATUS_ACTIF
            if allowed and state.tile_free_places(tid) >= 1:
                actions.append(("TUILE", tid, False))
                if (
                    peuple == PEUPLE_HUMAINS
                    and state.tambour_en_reserve
                    and td.famille == FAMILLE_REVE
                    and state.tile_free_places(tid) == 2
                ):
                    actions.append(("TUILE", tid, True))
    else:
        # Vague 2 : toute parcelle boisée non couverte de la table
        for r_seat in cfg.universal_seats:
            ray = state.rayons[r_seat]
            if ray.est_rase:
                continue
            for p in ray.parcelles:
                if p.est_boisee_non_couverte:
                    actions.append(("FORET", r_seat, p.rang, False))
                    if peuple == PEUPLE_MAMMIFERES and state.duel_en_reserve:
                        actions.append(("FORET", r_seat, p.rang, True))
        # Toute tuile éligible (A_CONSTRUIRE, Gardien volontaire ACTIF éligible, Rêve ACTIF)
        for tid in cfg.active_tiles:
            if state.is_tile_eligible_for_defender(tid):
                td = CATALOG_30_TILES[tid]
                actions.append(("TUILE", tid, False))
                if (
                    peuple == PEUPLE_HUMAINS
                    and state.tambour_en_reserve
                    and td.famille == FAMILLE_REVE
                    and state.tile_free_places(tid) == 2
                ):
                    actions.append(("TUILE", tid, True))

    if not actions:
        return (("PASSER",),)
    return tuple(actions)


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
) -> None:
    """Résout simultanément une vague de poses indépendamment de l'ordre des soumissions."""
    # 1) Poses directes sur parcelles boisées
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
            if with_duel:
                assert state.duel_en_reserve
                p.duel = True
                state.duel_en_reserve = False

    # 2) Collisions sur tuiles : groupement canonique indépendant de l'ordre d'itération
    by_tile: dict[str, list[tuple[int, bool]]] = {}
    for seat, act in submissions.items():
        if act[0] == "TUILE":
            _, tid, with_tambour = act
            by_tile.setdefault(str(tid), []).append((seat, bool(with_tambour)))

    for tid in sorted(by_tile.keys()):
        ts = state.tiles[tid]
        free = state.tile_free_places(tid)
        cands = sorted(
            by_tile[tid],
            key=lambda item: _tile_priority_key(state, tid, item[0]),
        )
        winners = cands[:free]
        losers = cands[free:]
        tambour_req = any(wt for _, wt in cands)
        if tambour_req and free == 2 and len(cands) == 1:
            # Seuls les Humains ont visé ce Rêve à 2 places libres : le Tambour prend la 2e place
            ws, _ = winners[0]
            state.hands[ws] -= 1
            ts.occupants.append(ws)
            ts.tambour = True
            state.tambour_en_reserve = False
        else:
            if tambour_req and len(cands) >= 2:
                state.inc_clause("tambour_evince_simultane")
            for ws, _ in winners:
                state.hands[ws] -= 1
                ts.occupants.append(ws)
        for ls, _ in losers:
            ray_l = state.rayons[ls]
            if ray_l.est_rase:
                # Reste en main
                state.inc_clause("repli_main_rayon_rase")
            else:
                state.hands[ls] -= 1
                ray_l.parcel(ray_l.abatteuse.pos).defenseurs.append(ls)
                state.inc_clause("repli_abatteuse")


def _reveal_and_apply_toucan(state: GameState) -> None:
    """Étape 2.D : ouverture des paravents, pose des jetons Machine et écho du Toucan toco."""
    cfg = state.config
    state.paravents_ouverts = True

    # Mémoriser si OISEAUX a pioché un jeton Machine avant effacement des paravents
    so = cfg.seat_of(PEUPLE_OISEAUX)
    oiseaux_drew_machine = False
    oiseaux_disc_die = 0
    if so is not None:
        sd_o = state.seat_draws[so]
        if sd_o.drawn_piece is not None and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE:
            oiseaux_drew_machine = True
            oiseaux_disc_die = sd_o.discarded_die

    # Pose des jetons Machine révélés sur la Piste des Tactiques
    for seat in cfg.universal_seats:
        sd = state.seat_draws[seat]
        piece = sd.drawn_piece
        if piece is not None and piece.kind == PIECE_KIND_MACHINE:
            kept = sd.kept_die if cfg.peuples[seat] == PEUPLE_OISEAUX else sd.dice[0]
            m_seat = cfg.seat_of(piece.peuple or "")
            assert m_seat is not None
            ray_m = state.rayons[m_seat]
            if ray_m.est_rase:
                state.bag.append(piece)
                state.inc_clause("jeton_rayon_rase_remis_sac")
            else:
                ray_m.machine(piece.subtype or "").track_col = kept
            sd.drawn_piece = None

    # Vérification #05 Le Toucan toco (doit déjà être ACTIF avant l'Étape 3)
    if so is not None and state.is_tile_active("#05") and oiseaux_drew_machine:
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
                        etouffed = True
                        break
                if etouffed:
                    break

    # Effacement/rangement des dés
    for sd in state.seat_draws:
        sd.dice = ()
        sd.kept_die = 0
        sd.discarded_die = 0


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

    # --- Vague 1 muette simultanée ---
    state.wave = 1
    w1_seats = [seat for seat in cfg.universal_seats if state.wave1_available[seat]]
    w1_obs_by_seat = state.make_observations_for_seats(w1_seats)
    w1_subs: dict[int, Action] = {}
    for seat in w1_seats:
        legal = list_legal_wave_actions(state, seat, wave=1)
        act = agent.choose_wave_action(w1_obs_by_seat[seat], legal, wave=1)
        if act not in legal:
            raise ValueError(f"Action Vague 1 illégale pour siège {seat} : {act!r}")
        w1_subs[seat] = act

    resolve_wave_simultaneous(state, w1_subs, wave=1)
    _assert_invariants(state, invariant_hook, "2.V1")

    # --- Vague 2 muette simultanée (+ choix secret dé Oiseaux) ---
    state.wave = 2
    # Snapshot d'observations gelées APRÈS résolution de la Vague 1
    w2_obs_by_seat = state.make_observations_for_seats(range(n))
    w2_subs: dict[int, Action] = {}
    for seat in cfg.universal_seats:
        if not state.wave2_available[seat]:
            continue
        legal = list_legal_wave_actions(state, seat, wave=2)
        act = agent.choose_wave_action(w2_obs_by_seat[seat], legal, wave=2)
        if act not in legal:
            raise ValueError(f"Action Vague 2 illégale pour siège {seat} : {act!r}")
        w2_subs[seat] = act

    # Choix secret du dé Oiseaux même si Oiseaux n'a pas de 2e Défenseur
    so = cfg.seat_of(PEUPLE_OISEAUX)
    if so is not None:
        sd_o = state.seat_draws[so]
        if (
            sd_o.drawn_piece is not None
            and sd_o.drawn_piece.kind == PIECE_KIND_MACHINE
            and len(sd_o.dice) == 2
        ):
            idx = agent.choose_oiseaux_die(
                w2_obs_by_seat[so], sd_o.drawn_piece, (sd_o.dice[0], sd_o.dice[1])
            )
            if idx not in (0, 1):
                raise ValueError(f"Index de dé Oiseaux invalide : {idx!r}")
            sd_o.kept_die = sd_o.dice[idx]
            sd_o.discarded_die = sd_o.dice[1 - idx]

    resolve_wave_simultaneous(state, w2_subs, wave=2)
    _assert_invariants(state, invariant_hook, "2.V2")

    # --- Ouverture des paravents & Révélation ---
    state.wave = 0
    _reveal_and_apply_toucan(state)
    _assert_invariants(state, invariant_hook, "2.Rev")


# --- Étape 3 — Les Constructions ---


def _construct_tile(state: GameState, agent: Agent, tile_id: str) -> bool:
    """Construit une tuile A_CONSTRUIRE (rend ses bâtisseurs puis la passe ACTIF)."""
    ts = state.tiles[tile_id]
    td = CATALOG_30_TILES[tile_id]
    if ts.status != STATUS_A_CONSTRUIRE:
        return False
    # 1) Rend les bâtisseurs en main (et Tambour en réserve)
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True

    gov_seat = state.config.seat_of(td.gouverneur)
    assert gov_seat is not None

    if td.famille == FAMILLE_GARDIEN:
        ts.status = STATUS_ACTIF
        return True

    if td.famille == FAMILLE_REVE:
        free_cols = [c for c in range(1, TRACK_LEN + 1) if state.reve_at(c) is None]
        if not free_cols:
            ts.status = STATUS_EN_REPOUSSE
            ts.reve_col = 0
            state.inc_clause("piste_reves_pleine_repousse_directe")
            return True
        if tile_id == "#28" and len(free_cols) > 1:
            opts = tuple(("COL", c) for c in free_cols)
            ch = agent.choose_option(
                state.make_observation(gov_seat), "STEP3_SIFFLEUR_COL", "#28", opts
            )
            if ch not in opts:
                raise ValueError(f"Case invalide pour #28 : {ch!r}")
            dst_col = int(ch[1])
        else:
            dst_col = max(free_cols)
        ts.status = STATUS_ACTIF
        ts.reve_col = dst_col
        return True

    # FAMILLE_NID
    f0, f1 = state.config.tile_frontier_seats(tile_id)
    eligible: list[tuple[int, int]] = []
    for r_seat in sorted((f0, f1), key=lambda rs: UNIVERSAL_RANK[state.config.peuples[rs]]):
        ray = state.rayons[r_seat]
        for p in ray.parcelles:
            if p.est_boisee_non_couverte and p.nid_id is None:
                eligible.append((r_seat, p.rang))
    if not eligible:
        ts.status = STATUS_A_CONSTRUIRE
        state.inc_clause("nid_non_posable_faute_parcelle")
        return False
    if len(eligible) == 1:
        nr, np = eligible[0]
    else:
        opts = tuple(("PARCELLE", r, p) for r, p in eligible)
        ch = agent.choose_option(
            state.make_observation(gov_seat), "STEP3_NID_PARCEL", tile_id, opts
        )
        if ch not in opts:
            raise ValueError(f"Parcelle invalide pour {tile_id} : {ch!r}")
        nr, np = int(ch[1]), int(ch[2])
    ts.status = STATUS_ACTIF
    ts.nid_pos = (nr, np)
    state.rayons[nr].parcel(np).nid_id = tile_id
    return True


def run_step3_constructions(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    cfg = state.config
    state.etape = "3_CONSTRUCTIONS"
    for s_gov in cfg.universal_seats:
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
        if len(ready) == 2:
            order = agent.choose_order(
                state.make_observation(s_gov),
                "STEP3_CONSTRUCTIONS",
                (ready[0], ready[1]),
            )
            if set(order) != set(ready) or len(order) != 2:
                raise ValueError(f"Ordre de construction invalide : {order!r}")
            ready = list(order)
        for tid in ready:
            _construct_tile(state, agent, tid)
    _assert_invariants(state, invariant_hook, "3")


# --- Étape 4.A — L'Engagement ---


def _gather_insectes_to_parcel(
    state: GameState,
    agent: Agent,
    actor_seat: int,
    tile_id: str,
    dst_seat: int,
    dst_rang: int,
) -> None:
    """Rassemble 0, 1 ou 2 Insectes (réserve ou autre parcelle boisée non couverte) sur (dst_seat, dst_rang)."""
    for step_idx in range(2):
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
        if len(opts) == 1:
            break
        ch = agent.choose_option(
            state.make_observation(actor_seat),
            f"STEP4A3_INSECTE_{step_idx + 1}",
            tile_id,
            tuple(opts),
        )
        if ch not in opts:
            raise ValueError(f"Option Insecte invalide pour {tile_id} : {ch!r}")
        if ch[0] == "ARRETER":
            break
        if ch[0] == "SOURCE_RESERVE":
            state.reserve_insectes -= 1
            state.rayons[dst_seat].parcel(dst_rang).insectes += 1
        else:
            _, sr, sp = ch
            state.rayons[int(sr)].parcel(int(sp)).insectes -= 1
            state.rayons[dst_seat].parcel(dst_rang).insectes += 1


def _resolve_colibri(
    state: GameState, agent: Agent, actor_seat: int
) -> None:
    """#15 Le Colibri : pose 0, 1 ou 2 Insectes sur des parcelles boisées non couvertes au choix."""
    for step_idx in range(2):
        dsts = [
            (r_seat, p.rang)
            for r_seat in state.config.universal_seats
            for p in state.rayons[r_seat].parcelles
            if p.est_boisee_non_couverte
        ]
        if not dsts:
            break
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
        if len(opts) == 1:
            break
        ch = agent.choose_option(
            state.make_observation(actor_seat),
            f"STEP4A3_COLIBRI_{step_idx + 1}",
            "#15",
            tuple(opts),
        )
        if ch not in opts:
            raise ValueError(f"Option Colibri invalide : {ch!r}")
        if ch[0] == "ARRETER":
            break
        if ch[0] == "COLIBRI_RESERVE":
            _, dr, dp = ch
            state.reserve_insectes -= 1
            state.rayons[int(dr)].parcel(int(dp)).insectes += 1
        else:
            _, sr, sp, dr, dp = ch
            state.rayons[int(sr)].parcel(int(sp)).insectes -= 1
            state.rayons[int(dr)].parcel(int(dp)).insectes += 1


def _resolve_4a1_bag_returns(state: GameState, agent: Agent) -> None:
    cfg = state.config
    returning = [
        tid
        for tid in ("#02", "#08")
        if tid in state.tiles
        and state.tiles[tid].in_bag
        and state.tiles[tid].drawn_by_seat is not None
    ]
    if len(returning) == 2:
        sm = cfg.seat_of(PEUPLE_MAMMIFERES)
        assert sm is not None
        order = agent.choose_order(
            state.make_observation(sm), "STEP4A1_SAC_ORDER", ("#02", "#08")
        )
        if set(order) != {"#02", "#08"}:
            raise ValueError(f"Ordre retour sac invalide : {order!r}")
        returning = list(order)

    for tid in returning:
        ts = state.tiles[tid]
        drawer = ts.drawn_by_seat
        assert drawer is not None
        if tid == "#02":
            l_nb, r_nb = cfg.neighbor_seats(drawer)
            adj = {drawer, l_nb, r_nb}
            targets = [
                (ms, mt)
                for ms in cfg.universal_seats
                if ms in adj
                for mt in MACHINE_TYPES
                if state.machine_of(ms, mt).track_col > 0
            ]
            if targets:
                opts = tuple(("ETOUFFER", ms, mt) for ms, mt in targets)
                ch = (
                    opts[0]
                    if len(opts) == 1
                    else agent.choose_option(
                        state.make_observation(drawer), "STEP4A1_JAGUAR", "#02", opts
                    )
                )
                if ch not in opts:
                    raise ValueError(f"Option Jaguar invalide : {ch!r}")
                ms, mt = int(ch[1]), str(ch[2])
                mach = state.machine_of(ms, mt)
                mach.track_col = 0
                state.bag.append(machine_piece(mach.peuple, mt))
            ts.in_bag = False
            ts.drawn_by_seat = None
            state.seat_draws[drawer].drawn_piece = None
        else:
            # #08 Le Boto
            if state.reserve_anneaux >= 1:
                targets = [
                    (ms, mt)
                    for ms in cfg.universal_seats
                    for mt in MACHINE_TYPES
                    if not state.machine_of(ms, mt).retiree
                ]
                if targets:
                    opts = tuple(("ALTERER", ms, mt) for ms, mt in targets)
                    ch = (
                        opts[0]
                        if len(opts) == 1
                        else agent.choose_option(
                            state.make_observation(drawer), "STEP4A1_BOTO", "#08", opts
                        )
                    )
                    if ch not in opts:
                        raise ValueError(f"Option Boto invalide : {ch!r}")
                    ms, mt = int(ch[1]), str(ch[2])
                    state.machine_of(ms, mt).anneaux += 1
                    state.reserve_anneaux -= 1
            ts.in_bag = False
            ts.drawn_by_seat = None
            state.seat_draws[drawer].drawn_piece = None


def _is_reve_4a2_ready(state: GameState, tid: str) -> bool:
    if not state.is_tile_active(tid):
        return False
    ts = state.tiles[tid]
    occ = len(ts.occupants) + (1 if ts.tambour else 0)
    if tid == "#22":
        if occ < 1:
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
        return occ == 2 and any(
            t.status == STATUS_A_CONSTRUIRE for t in state.tiles.values()
        )
    if tid == "#24":
        return ts.tambour
    return False


def _resolve_4a2_reves(state: GameState, agent: Agent) -> None:
    cfg = state.config
    # 1) En premier : #28 Le Siffleur des Brumes
    if state.is_tile_active("#28") and len(state.tiles["#28"].occupants) >= 1:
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
                set(ts28.occupants), key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
            )
            opts: list[Action] = [("PASSER",)]
            for os_i in distinct_owners:
                for g_tid in elig_g:
                    opts.append(("TRANSFERER", os_i, g_tid))
            ch = agent.choose_option(
                state.make_observation(se), "STEP4A2_SIFFLEUR", "#28", tuple(opts)
            )
            if ch not in opts:
                raise ValueError(f"Option Siffleur invalide : {ch!r}")
            if ch[0] == "TRANSFERER":
                _, os_i, g_tid = ch
                ts28.occupants.remove(int(os_i))
                state.tiles[str(g_tid)].occupants.append(int(os_i))
                if not ts28.occupants and ts28.tambour:
                    state.inc_clause("siffleur_transfert_tambour_seul")

    # 2) #22, #23, #24 (ordre choisi par HUMAINS)
    sh = cfg.seat_of(PEUPLE_HUMAINS)
    if sh is None:
        return
    resolved: set[str] = set()
    while True:
        ready = [
            tid
            for tid in ("#22", "#23", "#24")
            if tid not in resolved and _is_reve_4a2_ready(state, tid)
        ]
        if not ready:
            break
        if len(ready) == 1:
            tid = ready[0]
        else:
            ord_opts = tuple(("CHOISIR", t) for t in ready)
            ch_o = agent.choose_option(
                state.make_observation(sh), "STEP4A2_REVE_ORDER", ready[0], ord_opts
            )
            if ch_o not in ord_opts:
                raise ValueError(f"Ordre Rêve 4.A.2 invalide : {ch_o!r}")
            tid = str(ch_o[1])
        resolved.add(tid)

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
                ch22 = agent.choose_option(
                    state.make_observation(sh), "STEP4A2_ACTIVISTE", "#22", tuple(opts22)
                )
                if ch22 not in opts22:
                    raise ValueError(f"Option Activiste invalide : {ch22!r}")
                if ch22[0] == "ACTIVISTE_RESERVE":
                    _, dr, dp = ch22
                    state.reserve_pieges -= 1
                    state.rayons[int(dr)].parcel(int(dp)).piege = True
                elif ch22[0] == "ACTIVISTE_DEPLACER":
                    _, sr, sp, dr, dp = ch22
                    state.rayons[int(sr)].parcel(int(sp)).piege = False
                    state.rayons[int(dr)].parcel(int(dp)).piege = True
        elif tid == "#23":
            to_build = sorted(
                t_id
                for t_id, t_st in state.tiles.items()
                if t_st.status == STATUS_A_CONSTRUIRE
            )
            if to_build:
                opts23 = tuple(("BATIR", bt) for bt in to_build)
                ch23 = (
                    opts23[0]
                    if len(opts23) == 1
                    else agent.choose_option(
                        state.make_observation(sh), "STEP4A2_CHEFFE", "#23", opts23
                    )
                )
                if ch23 not in opts23:
                    raise ValueError(f"Option Cheffe invalide : {ch23!r}")
                _construct_tile(state, agent, str(ch23[1]))
                state.inc_clause("cheffe_construction_forcee")
        elif tid == "#24":
            # Arbitrage S1-1 Cham-A : parcours croissant des cases 1 -> 6
            moved_any = False
            for col in range(1, TRACK_LEN + 1):
                other_tid = state.reve_at(col)
                if other_tid is not None and other_tid != "#24":
                    glisser_reve(state, other_tid)
                    moved_any = True
            if moved_any:
                state.inc_clause("chamane_glissement_cascade")


def _resolve_single_gardien_4a3(
    state: GameState, agent: Agent, tid: str, gov_seat: int
) -> None:
    cfg = state.config
    ts = state.tiles[tid]
    k = len(ts.occupants)
    if k <= 0:
        return

    if tid == "#02":
        for s in ts.occupants:
            state.hands[s] += 1
        ts.occupants.clear()
        ts.in_bag = True
        ts.drawn_by_seat = None
        state.bag.append(JAGUAR_BAG_PIECE)
        return

    if tid == "#08":
        for s in ts.occupants:
            state.hands[s] += 1
        ts.occupants.clear()
        ts.in_bag = True
        ts.drawn_by_seat = None
        state.bag.append(BOTO_BAG_PIECE)
        return

    f0, f1 = cfg.tile_frontier_seats(tid)
    frontier_rays = sorted((f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]])

    if tid == "#04":
        # Harpie féroce : k fois, Étouffer 1 jeton frontière seul sur sa case
        for _ in range(k):
            col_counts: dict[int, int] = {}
            for r in state.rayons:
                for m in (r.abatteuse, r.bulldozer):
                    if m.track_col > 0:
                        col_counts[m.track_col] = col_counts.get(m.track_col, 0) + 1
            opts: list[Action] = []
            for ms in frontier_rays:
                for mt in MACHINE_TYPES:
                    mc = state.machine_of(ms, mt).track_col
                    if mc > 0 and col_counts.get(mc, 0) == 1:
                        opts.append(("ETOUFFER", ms, mt))
            if not opts:
                break
            ch = (
                opts[0]
                if len(opts) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat), "STEP4A3_HARPIE", "#04", tuple(opts)
                )
            )
            if ch not in opts:
                raise ValueError(f"Option Harpie invalide : {ch!r}")
            ms, mt = int(ch[1]), str(ch[2])
            mach = state.machine_of(ms, mt)
            mach.track_col = 0
            state.bag.append(machine_piece(mach.peuple, mt))
        return

    if tid == "#06":
        # Iguane vert : pour chacun des k Défenseurs, Reculer 1 machine frontière et déployer sur ce même rayon
        ordered_occ = sorted(
            ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
        )
        for def_owner in ordered_occ:
            m_opts = [
                ("IGUANE_RECULER", ms, mt)
                for ms in frontier_rays
                for mt in MACHINE_TYPES
                if not state.machine_of(ms, mt).retiree
            ]
            if not m_opts:
                break
            ch_m = (
                m_opts[0]
                if len(m_opts) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat),
                    "STEP4A3_IGUANE_MACH",
                    "#06",
                    tuple(m_opts),
                )
            )
            if ch_m not in m_opts:
                raise ValueError(f"Option Iguane invalide : {ch_m!r}")
            ms, mt = int(ch_m[1]), str(ch_m[2])
            reculer_machine(state, ms, mt)
            p_opts = [
                ("IGUANE_DEPLOYER", ms, p.rang)
                for p in state.rayons[ms].parcelles
                if p.est_boisee_non_couverte
            ]
            ch_p = (
                p_opts[0]
                if len(p_opts) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat),
                    "STEP4A3_IGUANE_POS",
                    "#06",
                    tuple(p_opts),
                )
            )
            if ch_p not in p_opts:
                raise ValueError(f"Position Iguane invalide : {ch_p!r}")
            ts.occupants.remove(def_owner)
            state.rayons[ms].parcel(int(ch_p[2])).defenseurs.append(def_owner)
        return

    if tid == "#07":
        # Tapir : k fois, Étouffer 1 jeton frontière visant un rayon ayant >= 2 Souches
        for _ in range(k):
            opts = [
                ("ETOUFFER", ms, mt)
                for ms in frontier_rays
                if state.rayons[ms].total_souches() >= 2
                for mt in MACHINE_TYPES
                if state.machine_of(ms, mt).track_col > 0
            ]
            if not opts:
                break
            ch = (
                opts[0]
                if len(opts) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat), "STEP4A3_TAPIR", "#07", tuple(opts)
                )
            )
            if ch not in opts:
                raise ValueError(f"Option Tapir invalide : {ch!r}")
            ms, mt = int(ch[1]), str(ch[2])
            mach = state.machine_of(ms, mt)
            mach.track_col = 0
            state.bag.append(machine_piece(mach.peuple, mt))
        return

    if tid == "#09":
        # Anaconda vert : 1 fois s'il ne retient aucun captif
        if ts.anaconda_captive_piece is not None:
            return
        m_list = [
            (ms, mt)
            for ms in frontier_rays
            for mt in MACHINE_TYPES
            if state.machine_of(ms, mt).track_col > 0
        ]
        if not m_list:
            return
        sources: list[Any] = []
        if state.reserve_pieges >= 1:
            sources.append("RESERVE")
        for sr in cfg.universal_seats:
            for sp in state.rayons[sr].parcelles:
                if sp.piege:
                    sources.append((sr, sp.rang))
        if not sources:
            return
        opts9 = tuple(
            ("ANACONDA_CAPTURER", src, ms, mt) for src in sources for ms, mt in m_list
        )
        ch9 = (
            opts9[0]
            if len(opts9) == 1
            else agent.choose_option(
                state.make_observation(gov_seat), "STEP4A3_ANACONDA", "#09", opts9
            )
        )
        if ch9 not in opts9:
            raise ValueError(f"Option Anaconda invalide : {ch9!r}")
        _, src, ms, mt = ch9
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
        return

    if tid == "#10":
        # Matamata (Arbitrage S1-2 Mat-A)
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
            return
        opts10 = tuple(("MATAMATA_COUVRIR", ms, mp) for ms, mp in elig_m)
        ch10 = (
            opts10[0]
            if len(opts10) == 1
            else agent.choose_option(
                state.make_observation(gov_seat), "STEP4A3_MATAMATA", "#10", opts10
            )
        )
        if ch10 not in opts10:
            raise ValueError(f"Option Matamata invalide : {ch10!r}")
        mr, mp = int(ch10[1]), int(ch10[2])
        # 1) Défenseurs sur la Matamata -> main
        for s in ts.occupants:
            state.hands[s] += 1
        ts.occupants.clear()
        # 2) Défenseurs, Duel, Insectes déjà présents sur la parcelle -> main / réserve
        target_p = state.rayons[mr].parcel(mp)
        for s in target_p.defenseurs:
            state.hands[s] += 1
        target_p.defenseurs.clear()
        if target_p.duel:
            target_p.duel = False
            state.duel_en_reserve = True
        if target_p.insectes > 0:
            state.reserve_insectes += target_p.insectes
            target_p.insectes = 0
        # 3) Couvrir la parcelle
        target_p.matamata_couvre = True
        ts.matamata_pos = (mr, mp)
        return

    if tid == "#11":
        # Ara rouge : pour chaque Défenseur, vers Rêve ACTIF libre OU parcelle boisée non couverte frontière
        ordered_occ = sorted(
            ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
        )
        for def_owner in ordered_occ:
            opts11: list[Action] = []
            for r_tid in cfg.active_tiles:
                if (
                    CATALOG_30_TILES[r_tid].famille == FAMILLE_REVE
                    and state.tiles[r_tid].status == STATUS_ACTIF
                    and state.tile_free_places(r_tid) >= 1
                ):
                    opts11.append(("ARA_REVE", r_tid))
            for ms in frontier_rays:
                for p in state.rayons[ms].parcelles:
                    if p.est_boisee_non_couverte:
                        opts11.append(("ARA_FORET", ms, p.rang))
            if not opts11:
                break
            ch11 = (
                opts11[0]
                if len(opts11) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat),
                    "STEP4A3_ARA",
                    "#11",
                    tuple(opts11),
                )
            )
            if ch11 not in opts11:
                raise ValueError(f"Option Ara invalide : {ch11!r}")
            ts.occupants.remove(def_owner)
            if ch11[0] == "ARA_REVE":
                state.tiles[str(ch11[1])].occupants.append(def_owner)
            else:
                state.rayons[int(ch11[1])].parcel(int(ch11[2])).defenseurs.append(
                    def_owner
                )
        return

    if tid == "#12":
        # Ibijau : k fois, Glisser 1 Rêve ACTIF d'1 case vers la gauche
        for _ in range(k):
            act_reves = [
                r_tid
                for r_tid in cfg.active_tiles
                if CATALOG_30_TILES[r_tid].famille == FAMILLE_REVE
                and state.tiles[r_tid].status == STATUS_ACTIF
            ]
            if not act_reves:
                break
            opts12 = tuple(("GLISSER", r_tid) for r_tid in act_reves)
            ch12 = (
                opts12[0]
                if len(opts12) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat), "STEP4A3_IBIJAU", "#12", opts12
                )
            )
            if ch12 not in opts12:
                raise ValueError(f"Option Ibijau invalide : {ch12!r}")
            glisser_reve(state, str(ch12[1]))
        return

    if tid == "#13":
        # Tamanoir : pour chaque Défenseur, déploie sur parcelle frontière et y rassemble 0, 1 ou 2 Insectes
        ordered_occ = sorted(
            ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
        )
        for def_owner in ordered_occ:
            p_opts = [
                ("TAMANOIR_POS", ms, p.rang)
                for ms in frontier_rays
                for p in state.rayons[ms].parcelles
                if p.est_boisee_non_couverte
            ]
            if not p_opts:
                break
            ch_p = (
                p_opts[0]
                if len(p_opts) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat),
                    "STEP4A3_TAMANOIR_POS",
                    "#13",
                    tuple(p_opts),
                )
            )
            if ch_p not in p_opts:
                raise ValueError(f"Option Tamanoir invalide : {ch_p!r}")
            dr, dp = int(ch_p[1]), int(ch_p[2])
            ts.occupants.remove(def_owner)
            state.rayons[dr].parcel(dp).defenseurs.append(def_owner)
            _gather_insectes_to_parcel(state, agent, gov_seat, "#13", dr, dp)
        return

    if tid == "#14":
        # Téju : k fois, choisit 1 parcelle frontière et y pose 0, 1 ou 2 Insectes
        for _ in range(k):
            p_opts = [
                ("TEJU_POS", ms, p.rang)
                for ms in frontier_rays
                for p in state.rayons[ms].parcelles
                if p.est_boisee_non_couverte
            ]
            if not p_opts:
                break
            ch_p = (
                p_opts[0]
                if len(p_opts) == 1
                else agent.choose_option(
                    state.make_observation(gov_seat),
                    "STEP4A3_TEJU_POS",
                    "#14",
                    tuple(p_opts),
                )
            )
            if ch_p not in p_opts:
                raise ValueError(f"Option Téju invalide : {ch_p!r}")
            dr, dp = int(ch_p[1]), int(ch_p[2])
            _gather_insectes_to_parcel(state, agent, gov_seat, "#14", dr, dp)
        return

    if tid == "#15":
        # Colibri : k fois, pose 0, 1 ou 2 Insectes n'importe où sur la table
        for _ in range(k):
            _resolve_colibri(state, agent, gov_seat)


def _resolve_4a3_gardiens(state: GameState, agent: Agent) -> None:
    cfg = state.config
    for peuple in (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX):
        s_gov = cfg.seat_of(peuple)
        if s_gov is None:
            continue
        ready = sorted(
            tid
            for tid in cfg.active_tiles
            if CATALOG_30_TILES[tid].gouverneur == peuple
            and CATALOG_30_TILES[tid].is_voluntary_gardien
            and state.tiles[tid].status == STATUS_ACTIF
            and not state.tiles[tid].in_bag
            and len(state.tiles[tid].occupants) >= 1
        )
        if len(ready) == 2:
            order = agent.choose_order(
                state.make_observation(s_gov),
                "STEP4A3_GARDIEN_ORDER",
                (ready[0], ready[1]),
            )
            if set(order) != set(ready) or len(order) != 2:
                raise ValueError(f"Ordre Gardiens 4.A.3 invalide : {order!r}")
            ready = list(order)
        for tid in ready:
            _resolve_single_gardien_4a3(state, agent, tid, s_gov)


def _resolve_4a4_nids(state: GameState, agent: Agent) -> None:
    cfg = state.config
    si = cfg.seat_of(PEUPLE_INSECTES)
    if si is None:
        return
    resolved: set[str] = set()
    recycled_when_zero = False
    while True:
        ready = sorted(
            tid
            for tid in cfg.active_tiles
            if CATALOG_30_TILES[tid].famille == FAMILLE_NID
            and state.tiles[tid].status == STATUS_ACTIF
            and tid not in resolved
        )
        if not ready:
            break
        if len(ready) == 1:
            tid = ready[0]
        else:
            opts_o = tuple(("CHOISIR", t) for t in ready)
            ch_o = agent.choose_option(
                state.make_observation(si), "STEP4A4_NID_ORDER", ready[0], opts_o
            )
            if ch_o not in opts_o:
                raise ValueError(f"Ordre Nids 4.A.4 invalide : {ch_o!r}")
            tid = str(ch_o[1])
        resolved.add(tid)

        ts = state.tiles[tid]
        assert ts.nid_pos is not None
        nr, np = ts.nid_pos
        parcel = state.rayons[nr].parcel(np)

        # 1) Ponte automatique
        if state.reserve_insectes >= 1:
            state.reserve_insectes -= 1
            parcel.insectes += 1
            if recycled_when_zero:
                state.inc_clause("eclosion_recyclage_chaine")
                recycled_when_zero = False

        # 2) Effet « À l'Éclosion » immédiat avant le Nid suivant
        f0, f1 = cfg.tile_frontier_seats(tid)
        frontier_rays = sorted((f0, f1), key=lambda rs: UNIVERSAL_RANK[cfg.peuples[rs]])
        if tid == "#17" and parcel.insectes >= 2:
            # Bivouac des Légionnaires (Arbitrage S1-3 Biv-A)
            m_opts = [
                ("BIVOUAC_ETOUFFER", ms, mt)
                for ms in frontier_rays
                for mt in MACHINE_TYPES
                if state.machine_of(ms, mt).track_col > 0
            ]
            if m_opts:
                opts17: list[Action] = [("PASSER",), *m_opts]
                ch17 = agent.choose_option(
                    state.make_observation(si), "STEP4A4_BIVOUAC", "#17", tuple(opts17)
                )
                if ch17 not in opts17:
                    raise ValueError(f"Option Bivouac invalide : {ch17!r}")
                if ch17[0] == "BIVOUAC_ETOUFFER":
                    was_zero = state.reserve_insectes == 0
                    parcel.insectes -= 2
                    state.reserve_insectes += 2
                    if was_zero:
                        recycled_when_zero = True
                    ms, mt = int(ch17[1]), str(ch17[2])
                    mach = state.machine_of(ms, mt)
                    mach.track_col = 0
                    state.bag.append(machine_piece(mach.peuple, mt))
                    if not mach.retiree:
                        dst_p = mach.pos
                        if (ms, dst_p) != (nr, np):
                            if state.rayons[ms].parcel(dst_p).nid_id is None:
                                parcel.nid_id = None
                                state.rayons[ms].parcel(dst_p).nid_id = "#17"
                                ts.nid_pos = (ms, dst_p)
                                state.inc_clause("bivouac_deplacement_auto")
                            else:
                                state.inc_clause("bivouac_bloque_autre_nid")
        elif tid == "#20" and parcel.insectes >= 2 and state.reserve_anneaux >= 1:
            # Jardins des Coupe-Feuilles
            m_opts = [
                ("JARDINS_ALTERER", ms, mt)
                for ms in frontier_rays
                for mt in MACHINE_TYPES
                if not state.machine_of(ms, mt).retiree
            ]
            if m_opts:
                opts20: list[Action] = [("PASSER",), *m_opts]
                ch20 = agent.choose_option(
                    state.make_observation(si), "STEP4A4_JARDINS", "#20", tuple(opts20)
                )
                if ch20 not in opts20:
                    raise ValueError(f"Option Jardins invalide : {ch20!r}")
                if ch20[0] == "JARDINS_ALTERER":
                    was_zero = state.reserve_insectes == 0
                    parcel.insectes -= 2
                    state.reserve_insectes += 2
                    if was_zero:
                        recycled_when_zero = True
                    ms, mt = int(ch20[1]), str(ch20[2])
                    state.machine_of(ms, mt).anneaux += 1
                    state.reserve_anneaux -= 1


def run_step4a_engagement(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    state.etape = "4A_ENGAGEMENT"
    _resolve_4a1_bag_returns(state, agent)
    _assert_invariants(state, invariant_hook, "4A.1")
    _resolve_4a2_reves(state, agent)
    _assert_invariants(state, invariant_hook, "4A.2")
    _resolve_4a3_gardiens(state, agent)
    _assert_invariants(state, invariant_hook, "4A.3")
    _resolve_4a4_nids(state, agent)
    _assert_invariants(state, invariant_hook, "4A.4")


# --- Étape 4.B — L'Assaut (100 % automatique et déterministe, ZÉRO agent) ---


def run_step4b_assaut(
    state: GameState,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Résout intégralement l'Étape 4.B sans jamais solliciter d'agent."""
    cfg = state.config
    state.etape = "4B_ASSAUT"
    se = cfg.seat_of(PEUPLE_ENTITES)

    for col in range(1, TRACK_LEN + 1):
        # Temps 1 — Rêve actif présent sur `col`
        r_tid = state.reve_at(col)
        if r_tid is not None:
            ts = state.tiles[r_tid]
            occ = len(ts.occupants) + (1 if ts.tambour else 0)
            if occ == 1:
                glisser_reve(state, r_tid)
                for s in ts.occupants:
                    state.hands[s] += 1
                ts.occupants.clear()
                if ts.tambour:
                    ts.tambour = False
                    state.tambour_en_reserve = True
            elif occ == 2:
                # Nettoyage préalable des jetons dont le rayon a été rasé
                for ms in cfg.universal_seats:
                    ray_m = state.rayons[ms]
                    for mt in MACHINE_TYPES:
                        mach = ray_m.machine(mt)
                        if mach.track_col == col and ray_m.est_rase:
                            mach.track_col = 0
                            state.bag.append(machine_piece(mach.peuple, mt))
                            state.inc_clause("jeton_rayon_rase_remis_sac")

                tokens = [
                    (ms, mt)
                    for ms in cfg.universal_seats
                    for mt in MACHINE_TYPES
                    if state.machine_of(ms, mt).track_col == col
                ]
                if tokens:
                    tm_s, tm_t = tokens[0]
                    t_mach = state.machine_of(tm_s, tm_t)
                    t_mach.track_col = 0
                    state.bag.append(machine_piece(t_mach.peuple, tm_t))
                    # Bonus Entités
                    if (
                        se is not None
                        and se in ts.occupants
                        and state.reserve_anneaux >= 1
                        and not t_mach.retiree
                    ):
                        t_mach.anneaux += 1
                        state.reserve_anneaux -= 1
                    # #26 L'Esprit aux Pas Inversés
                    if r_tid == "#26" and not t_mach.retiree:
                        reculer_machine(state, tm_s, tm_t)
                else:
                    glisser_reve(state, r_tid)

                # Retour des 2 occupants AVANT le Temps 2 de la même case
                for s in ts.occupants:
                    state.hands[s] += 1
                ts.occupants.clear()
                if ts.tambour:
                    ts.tambour = False
                    state.tambour_en_reserve = True
            _assert_invariants(state, invariant_hook, f"4B.c{col}.T1")

        # Temps 2 — Jetons Machine restants sur `col`
        remaining = [
            (ms, mt)
            for ms in cfg.universal_seats
            for mt in MACHINE_TYPES
            if state.machine_of(ms, mt).track_col == col
        ]
        tac = state.tactic_at(col)
        for ms, mt in remaining:
            ray = state.rayons[ms]
            mach = ray.machine(mt)
            if mach.track_col != col:
                continue
            if ray.est_rase:
                mach.track_col = 0
                state.bag.append(machine_piece(mach.peuple, mt))
                state.inc_clause("jeton_rayon_rase_remis_sac")
                _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.rase")
                continue

            # Pas 1 — Altérée ?
            if mach.anneaux >= 1:
                if ray.parcel(mach.pos).piege:
                    state.inc_clause("alteration_prioritaire_sur_piege")
                mach.anneaux -= 1
                state.reserve_anneaux += 1
                reculer_machine(state, ms, mt)
                mach.track_col = 0
                state.bag.append(machine_piece(mach.peuple, mt))
                _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.alt")
                continue

            # Pas 2 — Déplacement
            avancer_machine(state, ms, mt, tac.avance)
            p = ray.parcel(mach.pos)

            # Pas 3 — Piégée ?
            if p.piege:
                p.piege = False
                state.reserve_pieges += 1
                state.inc_clause("piege_declenche")
                reculer_machine(state, ms, mt)
                mach.track_col = 0
                state.bag.append(machine_piece(mach.peuple, mt))
                _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.piege")
                continue

            # Pas 4 — Combat
            mod = tac.mod_seuil
            if mod == 1 and state.is_tile_active("#18") and p.insectes >= 1:
                mod = 0
            seuil = max(1, p.chiffre_grave + mod)

            bonus_guerriere = 0
            if state.is_tile_active_on_ray("#21", ms):
                ts21 = state.tiles["#21"]
                bonus_guerriere = len(ts21.occupants) + (1 if ts21.tambour else 0)

            defense = (
                len(p.defenseurs) + p.insectes + (1 if p.duel else 0) + bonus_guerriere
            )

            if defense >= seuil:
                # PARADE
                atele_active = state.is_tile_active_on_ray("#03", ms)
                if atele_active and p.defenseurs:
                    kept_owner = min(
                        p.defenseurs, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
                    )
                    returned_all = False
                    for owner in p.defenseurs:
                        if owner == kept_owner and not returned_all:
                            returned_all = True
                        else:
                            state.hands[owner] += 1
                    p.defenseurs = [kept_owner]
                    if p.duel and cfg.peuples[kept_owner] != PEUPLE_MAMMIFERES:
                        p.duel = False
                        state.duel_en_reserve = True
                else:
                    for owner in p.defenseurs:
                        state.hands[owner] += 1
                    p.defenseurs.clear()
                    if p.duel:
                        p.duel = False
                        state.duel_en_reserve = True

                term_active = state.is_tile_active_on_ray("#16", ms)
                if p.insectes >= 1:
                    if term_active:
                        state.reserve_insectes += p.insectes - 1
                        p.insectes = 1
                    else:
                        state.reserve_insectes += p.insectes
                        p.insectes = 0

                if state.is_tile_active_on_ray("#01", ms):
                    reculer_machine(state, ms, mt)

                mach.track_col = 0
                state.bag.append(machine_piece(mach.peuple, mt))
                _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.parade")
            else:
                # PERCÉE
                prot_ruche = state.is_tile_active_on_ray("#19", ms) and (p.insectes >= 1)
                is_dr = ray.dernier_rempart() == p.rang
                has_patron = state.patron_ray == ms

                if is_dr or has_patron:
                    # Cas A — Coupe rase
                    if is_dr:
                        state.inc_clause("coupe_rase_dernier_rempart")
                    if has_patron:
                        state.inc_clause("coupe_rase_patron")
                    lost = p.arbres_debout + p.souches
                    p.arbres_debout = 0
                    p.souches = 0
                    state.palets_retires += lost
                    _vider_parcelle(state, ms, p.rang)
                    if has_patron:
                        state.patron_ray = None
                        state.bag.append(PATRON_PIECE)
                else:
                    # Cas B — Percée ordinaire
                    if mt == MACHINE_ABATTEUSE:
                        if p.arbres_debout >= 1:
                            p.souches += p.arbres_debout
                            p.arbres_debout = 0
                        elif p.souches >= 1:
                            if not prot_ruche:
                                p.souches -= 1
                                state.palets_retires += 1
                                if p.souches == 0:
                                    _vider_parcelle(state, ms, p.rang)
                            else:
                                state.inc_clause("ruche_protection_souches_percee_zero")
                    else:
                        if p.souches >= 1:
                            if not prot_ruche:
                                state.palets_retires += p.souches
                                p.souches = 0
                                if p.arbres_debout == 0:
                                    _vider_parcelle(state, ms, p.rang)
                            else:
                                state.inc_clause("ruche_protection_souches_percee_zero")
                        elif p.arbres_debout >= 1:
                            p.arbres_debout -= 1
                            state.palets_retires += 1
                            if p.arbres_debout == 0:
                                _vider_parcelle(state, ms, p.rang)

                    # #27 La Mère des Eaux Noires
                    if (
                        state.is_tile_active_on_ray("#27", ms)
                        and not ray.est_rase
                        and p.souches >= 1
                        and state.reserve_anneaux >= 1
                    ):
                        mach.anneaux += 1
                        state.reserve_anneaux -= 1

                # Trace publique de Percée (toujours posée jusqu'au Ménage)
                mach.track_col = 0
                ray.jetons_percee.append(machine_piece(mach.peuple, mt))
                _assert_invariants(state, invariant_hook, f"4B.c{col}.{ms}.{mt}.percee")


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
        if tid in ("#02", "#08") and ts.in_bag:
            continue
        # Chercher un Défenseur propre sur la tuile ou sur un rayon de sa frontière
        if seat in ts.occupants:
            actions.append(("ENRACINER", tid, "TUILE", 0, 0))
        f0, f1 = cfg.tile_frontier_seats(tid)
        for rs in sorted((f0, f1), key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]]):
            for p in state.rayons[rs].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    actions.append(("ENRACINER", tid, "FORET", rs, p.rang))

    # 2) INFILTRER(seat_ray, rang)
    if not state.infiltre_in_bag[seat]:
        for rs in cfg.universal_seats:
            for p in state.rayons[rs].parcelles:
                if p.est_boisee and seat in p.defenseurs:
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


def apply_accalmie_action(state: GameState, seat: int, act: Action) -> None:
    if act[0] == "PASSER":
        return
    if act[0] == "ENRACINER":
        _, tid, loc_type, rs, rang = act
        if loc_type == "TUILE":
            state.tiles[str(tid)].occupants.remove(seat)
            state.hands[seat] += 1
        else:
            state.rayons[int(rs)].parcel(int(rang)).defenseurs.remove(seat)
            state.hands[seat] += 1
        enraciner_tuile(state, str(tid))
        return
    if act[0] == "INFILTRER":
        _, rs, rang = act
        state.rayons[int(rs)].parcel(int(rang)).defenseurs.remove(seat)
        state.infiltre_in_bag[seat] = True
        state.bag.append(infiltre_piece(state.config.peuples[seat]))
        return
    if act[0] == "TENDRE_PIEGE":
        _, pr, pp, src, dr, dp = act
        state.rayons[int(pr)].parcel(int(pp)).defenseurs.remove(seat)
        state.hands[seat] += 1
        if src == "RESERVE":
            state.reserve_pieges -= 1
        else:
            sr, sp = src
            state.rayons[int(sr)].parcel(int(sp)).piege = False
        state.rayons[int(dr)].parcel(int(dp)).piege = True
        return
    raise ValueError(f"Action d'Accalmie inconnue : {act!r}")


def run_step5a_accalmie(
    state: GameState,
    agent: Agent,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult | None:
    """Exécute 5.A (concertation ouverte) et vérifie les Victoires anticipées (Tours 1 à 7)."""
    state.etape = "5A_ACCALMIE"
    for seat in state.config.universal_seats:
        legal = list_accalmie_actions(state, seat)
        if len(legal) <= 1:
            continue
        act = agent.choose_accalmie_action(state.make_observation(seat), legal)
        if act not in legal:
            raise ValueError(f"Action d'Accalmie illégale pour siège {seat} : {act!r}")
        apply_accalmie_action(state, seat, act)

    _assert_invariants(state, invariant_hook, "5A")
    triomphe = check_triomphe_outcome(state)
    if triomphe is not None:
        if state.tour == 7:
            state.inc_clause("triomphe_tour_7")
        res = build_triomphe_result(state, triomphe)
        state.result = res
        return res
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
        state.result = res
        _assert_invariants(state, invariant_hook, "5B_FINAL")
        return res

    # 1) Retour de tous les Défenseurs (parcelles et tuiles), Duel et Tambour
    for r in state.rayons:
        for p in r.parcelles:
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

    # 2) Retour au sac des jetons de Percée et du Patron (s'il est devant un rayon)
    for r in state.rayons:
        if r.jetons_percee:
            state.bag.extend(r.jetons_percee)
            r.jetons_percee.clear()
    if state.patron_ray is not None:
        state.patron_ray = None
        state.bag.append(PATRON_PIECE)

    # 3) Horloge : retourner sur face sombre la case claire la plus à droite
    for idx in range(TRACK_LEN - 1, -1, -1):
        if not state.col_sombre[idx]:
            state.col_sombre[idx] = True
            break

    state.paravents_ouverts = False
    state.tisseur_actif_debut_tour = False
    state.tour += 1
    _assert_invariants(state, invariant_hook, "5B")
    return None


def play_game(
    state: GameState,
    scenario: GameScenario,
    agent: Agent,
    *,
    check_invariants: bool = True,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult:
    """Exécute une partie complète v1.0-rc1 S1 du Tour 1 jusqu'au Triomphe ou Décompte final."""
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
    while state.result is None:
        run_step1_ecoute(state, scenario)
        _assert_invariants(state, hook, "1")

        run_step2_pose_et_revelation(state, agent, invariant_hook=hook)
        run_step3_constructions(state, agent, invariant_hook=hook)
        run_step4a_engagement(state, agent, invariant_hook=hook)

        # Étape 4.B : ZERO agent passé en argument !
        run_step4b_assaut(state, invariant_hook=hook)

        res_5a = run_step5a_accalmie(state, agent, invariant_hook=hook)
        if res_5a is not None:
            return res_5a

        res_5b = run_step5b_menage_ou_decompte(state, invariant_hook=hook)
        if res_5b is not None:
            return res_5b

    return state.result


# Re-exports utiles pour les appelants
__all__ = (
    "PIECE_KIND_INFILTRE",
    "PIECE_KIND_MACHINE",
    "PIECE_KIND_MINI_TUILE",
    "Action",
    "Agent",
    "Sequence",
    "avancer_machine",
    "demonter_tuile",
    "enraciner_tuile",
    "glisser_reve",
    "list_accalmie_actions",
    "list_legal_wave_actions",
    "play_game",
    "reculer_machine",
    "resolve_wave_simultaneous",
    "run_step1_ecoute",
    "run_step2_pose_et_revelation",
    "run_step3_constructions",
    "run_step4a_engagement",
    "run_step4b_assaut",
    "run_step5a_accalmie",
    "run_step5b_menage_ou_decompte",
)
