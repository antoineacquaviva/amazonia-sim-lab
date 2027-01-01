"""Déduction exacte du sac, échantillonnage invariant des mondes de croyance et Score de Brier."""

from __future__ import annotations

import math
from collections.abc import Mapping

from engine.assises import PEUPLE_OISEAUX, UNIVERSAL_RANK
from engine.catalog import CATALOG_30_TILES, FAMILLE_REVE
from engine.regles import max_col_oubli_reve, tile_caps_avance_to_one
from engine.rng import (
    CANONICAL_21_BAG_PIECES,
    MACHINE_ABATTEUSE,
    MACHINE_TYPES,
    PATRON_PIECE,
    PIECE_KIND_INFILTRE,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    BagPiece,
    _derive_seed,
    _SplitMix64,
    machine_piece,
)
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_ACTIF,
    FinsState,
    GameMetrics,
    GameState,
    MachineState,
    ParcelState,
    PlayerObservation,
    RayonState,
    SeatDrawState,
    TileState,
    config_de_simulation,
)


def deduce_unseen_pieces(
    obs: PlayerObservation,
) -> tuple[tuple[BagPiece, ...], tuple[BagPiece, ...]]:
    """Retourne (U_secret, U_bag_only) triés par piece_id, déduits strictement de obs."""
    cfg = obs.config
    present_set = set(cfg.peuples)
    active_bag_subtypes = {
        CATALOG_30_TILES[t.tile_id].bag_piece
        for t in obs.tiles
        if t.in_bag and CATALOG_30_TILES[t.tile_id].bag_piece is not None
    }
    in_bag_inf_peuples = {
        cfg.peuples[s] for s, absent in enumerate(obs.infiltre_absent_seats) if absent
    }

    visible_ids: set[int] = set()
    for ro in obs.rayons:
        for jp in ro.jetons_percee:
            visible_ids.add(jp.piece_id)
        for m in (ro.abatteuse, ro.bulldozer):
            if m.track_col > 0 or m.captive_anaconda or m.jeton_boite:
                visible_ids.add(machine_piece(m.peuple, m.mtype).piece_id)
    for sd in obs.seat_draws:
        if sd.is_public and sd.revealed_piece is not None:
            visible_ids.add(sd.revealed_piece.piece_id)
        elif sd.seat == obs.observer_seat and obs.own_drawn_piece is not None:
            visible_ids.add(obs.own_drawn_piece.piece_id)

    u_secret: list[BagPiece] = []
    u_bag_only: list[BagPiece] = []
    for bp in CANONICAL_21_BAG_PIECES:
        if bp.piece_id in visible_ids:
            continue
        if bp.kind == PIECE_KIND_MACHINE:
            if bp.peuple in present_set:
                ms_chk = cfg.seat_of(bp.peuple or "")
                if (
                    cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
                    and ms_chk is not None
                    and obs.rayons[ms_chk].est_rase
                ):
                    u_bag_only.append(bp)
                else:
                    u_secret.append(bp)
        elif bp.kind == PIECE_KIND_MINI_TUILE:
            if bp.subtype in active_bag_subtypes:
                u_secret.append(bp)
        elif bp == PATRON_PIECE:
            if obs.patron_ray is None:
                u_bag_only.append(bp)
        elif bp.kind == PIECE_KIND_INFILTRE and bp.peuple in in_bag_inf_peuples:
            u_bag_only.append(bp)

    u_secret.sort(key=lambda p: p.piece_id)
    u_bag_only.sort(key=lambda p: p.piece_id)
    return (tuple(u_secret), tuple(u_bag_only))


def _threatened_parcel_for_machine(
    obs: PlayerObservation, seat: int, mtype: str, col: int
) -> tuple[int, bool]:
    ray = obs.rayons[seat]
    if ray.est_rase:
        return (0, False)
    mach = ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer
    if mach.retiree or mach.couchee or mach.anneaux >= 1:
        return (0, False)
    dr = ray.dernier_rempart or 0
    tac = obs.tactic_at(col)
    av_steps = max(0, tac.avance)
    if av_steps > 1:
        f_tids = set(obs.config.own_frontier_tiles(seat))
        if any(
            t.tile_id in f_tids
            and t.status == STATUS_ACTIF
            and tile_caps_avance_to_one(obs.config, t.tile_id)
            for t in obs.tiles
        ):
            av_steps = 1
    pos = mach.pos
    for _ in range(av_steps):
        nxt = next(
            (
                r
                for r in range(pos + 1, 6)
                if ray.parcelles[r - 1].est_boisee_non_couverte
            ),
            None,
        )
        if nxt is None or (dr and nxt > dr):
            break
        pos = nxt
    p = ray.parcelles[pos - 1]
    if p.piege:
        return (0, False)
    is_crit = (
        (obs.patron_ray == seat)
        or (pos == 5)
        or (ray.total_arbres > 0 and ray.total_arbres == p.arbres_debout)
    )
    return (pos, is_crit)


def _compute_world_likelihood_w2(
    obs: PlayerObservation,
    assignment: Mapping[int, tuple[BagPiece, tuple[int, ...]]],
    *,
    partner_reasoning: int,
) -> float:
    """Repondération Niveau 1 en Vague 2 selon les poses observées en Vague 1 des partenaires."""
    if obs.wave != 2 or partner_reasoning < 1:
        return 1.0
    cfg = obs.config
    zone_max = max_col_oubli_reve(cfg) if cfg.oubli_case_entiere else 0
    # Recenser toutes les défenses actuellement sur le plateau par propriétaire
    parcel_defs_by_seat: dict[int, set[tuple[int, int]]] = {}
    w1_reve_defs_by_seat: dict[int, set[int]] = {}
    tent_reve_defs_by_seat: dict[int, set[int]] = {}
    public_mach_cols: set[int] = set()
    for r in obs.rayons:
        if cfg.oubli_case_entiere and not r.est_rase:
            for m_obs in (r.abatteuse, r.bulldozer):
                if (
                    not m_obs.retiree
                    and not m_obs.couchee
                    and m_obs.anneaux == 0
                    and 1 <= m_obs.track_col <= zone_max
                ):
                    public_mach_cols.add(m_obs.track_col)
        for p in r.parcelles:
            for owner in p.defenseurs:
                parcel_defs_by_seat.setdefault(owner, set()).add((r.seat, p.rang))
    if cfg.oubli_case_entiere:
        for sd_obs in obs.seat_draws:
            if not sd_obs.is_public:
                continue
            dp_obs = sd_obs.revealed_piece
            if (
                dp_obs is None
                or dp_obs.kind != PIECE_KIND_MACHINE
                or not sd_obs.dice
            ):
                continue
            ms_obs = cfg.seat_of(dp_obs.peuple or "")
            if ms_obs is None or obs.rayons[ms_obs].est_rase:
                continue
            r_chk = obs.rayons[ms_obs]
            m_chk = (
                r_chk.abatteuse
                if dp_obs.subtype == MACHINE_ABATTEUSE
                else r_chk.bulldozer
            )
            if not m_chk.retiree and not m_chk.couchee and m_chk.anneaux == 0:
                for d_pub in sd_obs.dice:
                    if 1 <= d_pub <= zone_max:
                        public_mach_cols.add(d_pub)
    for to in obs.tiles:
        if (
            to.status == STATUS_ACTIF
            and CATALOG_30_TILES[to.tile_id].famille == FAMILLE_REVE
            and (
                (1 <= to.reve_col <= zone_max)
                if cfg.oubli_case_entiere
                else (to.reve_col > 0)
            )
        ):
            for owner in to.occupants:
                w1_reve_defs_by_seat.setdefault(owner, set()).add(to.reve_col)
    if obs.tentative_wave2:
        tile_by_id = {t.tile_id: t for t in obs.tiles}
        for s_t, t_act in obs.tentative_wave2:
            if s_t == obs.observer_seat or not t_act:
                continue
            if t_act[0] == "FORET":
                parcel_defs_by_seat.setdefault(s_t, set()).add(
                    (int(t_act[1]), int(t_act[2]))
                )
            elif t_act[0] == "TUILE":
                tid_t = str(t_act[1])
                to_t = tile_by_id.get(tid_t)
                if (
                    to_t is not None
                    and to_t.status == STATUS_ACTIF
                    and CATALOG_30_TILES[tid_t].famille == FAMILLE_REVE
                    and (
                        (1 <= to_t.reve_col <= zone_max)
                        if cfg.oubli_case_entiere
                        else (to_t.reve_col > 0)
                    )
                ):
                    tent_reve_defs_by_seat.setdefault(s_t, set()).add(to_t.reve_col)

    log_w = 0.0
    for s, (piece, dice) in assignment.items():
        w1_rcols = w1_reve_defs_by_seat.get(s, set()) if cfg.oubli_case_entiere else set()
        if w1_rcols:
            has_hidden_w1_col = any(c not in public_mach_cols for c in w1_rcols)
            if piece.kind != PIECE_KIND_MACHINE or not dice:
                if has_hidden_w1_col:
                    log_w -= 0.35
                continue
            if any(d in w1_rcols for d in dice):
                if any(d in w1_rcols and d not in public_mach_cols for d in dice):
                    log_w += 1.75
                else:
                    log_w += 0.85
            elif has_hidden_w1_col:
                log_w -= 0.35

        if piece.kind != PIECE_KIND_MACHINE or not dice:
            continue
        m_seat = cfg.seat_of(piece.peuple or "")
        if m_seat is None:
            continue
        own_pdefs = parcel_defs_by_seat.get(s, set())
        own_rdefs = (
            tent_reve_defs_by_seat.get(s, set())
            if cfg.oubli_case_entiere
            else (w1_reve_defs_by_seat.get(s, set()) | tent_reve_defs_by_seat.get(s, set()))
        )
        if not own_pdefs and not own_rdefs:
            continue
        matched_threat = False
        matched_crit = False
        matched_reve = False
        for d in dice:
            if d in own_rdefs:
                matched_reve = True
            t_pos, is_crit = _threatened_parcel_for_machine(
                obs, m_seat, piece.subtype or "", d
            )
            if t_pos > 0 and (m_seat, t_pos) in own_pdefs:
                matched_threat = True
                if is_crit:
                    matched_crit = True
        if matched_crit:
            log_w += 1.45
        elif matched_threat:
            log_w += 0.95
        if matched_reve:
            log_w += 0.65
        if (
            m_seat == s
            and not matched_threat
            and not matched_reve
            and not (w1_rcols and any(d in w1_rcols for d in dice))
            and any(rs == s for rs, _ in own_pdefs)
        ):
            # Si le partenaire n'a pas défendu la cible de sa propre machine alors qu'il a posé sur son rayon
            log_w -= 0.45

    return math.exp(max(-6.0, min(6.0, log_w)))


def _build_fast_world_state(
    obs: PlayerObservation,
    assignment: Mapping[int, tuple[BagPiece, tuple[int, ...]]],
    bag_pieces: list[BagPiece],
) -> GameState:
    cfg = config_de_simulation(obs.config)
    st = GameState(cfg, _empty=True)
    st._fast_sim = True
    st.tour = obs.tour
    st.etape = obs.etape
    st.wave = obs.wave
    st.paravents_ouverts = obs.paravents_ouverts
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
                matamata_couvre=po.matamata_couvre,
                nids=list(po.nids),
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

    tiles: dict[str, TileState] = {
        to.tile_id: TileState(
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
        for to in obs.tiles
    }
    st.tiles = tiles

    seat_draws: list[SeatDrawState] = []
    for s, sd_obs in enumerate(obs.seat_draws):
        if s in assignment:
            piece, dice = assignment[s]
            sd = SeatDrawState(
                drawn_piece=piece,
                dice=dice,
                infiltre_returned_owner=sd_obs.infiltre_returned_owner,
                patron_drawn_this_turn=sd_obs.patron_drawn_this_turn,
            )
        elif sd_obs.is_public:
            sd = SeatDrawState(
                drawn_piece=sd_obs.revealed_piece,
                dice=sd_obs.dice,
                infiltre_returned_owner=sd_obs.infiltre_returned_owner,
                patron_drawn_this_turn=sd_obs.patron_drawn_this_turn,
            )
        elif s == obs.observer_seat:
            sd = SeatDrawState(
                drawn_piece=obs.own_drawn_piece,
                dice=obs.own_dice,
                infiltre_returned_owner=sd_obs.infiltre_returned_owner,
                patron_drawn_this_turn=sd_obs.patron_drawn_this_turn,
            )
        else:
            sd = SeatDrawState(
                infiltre_returned_owner=sd_obs.infiltre_returned_owner,
                patron_drawn_this_turn=sd_obs.patron_drawn_this_turn,
            )
        if sd.drawn_piece is not None and sd.drawn_piece.kind == PIECE_KIND_MINI_TUILE:
            for tid, ts in tiles.items():
                if CATALOG_30_TILES[tid].bag_piece == sd.drawn_piece.subtype:
                    ts.drawn_by_seat = s
                    break
        seat_draws.append(sd)
    st.seat_draws = seat_draws

    st.bag = list(bag_pieces)
    st.hands = list(obs.hands)
    st.infiltre_in_bag = list(obs.infiltre_absent_seats)
    st.wave1_available = [h >= 1 for h in obs.hands]
    st.wave2_available = list(obs.wave2_rights) or [h >= 1 for h in obs.hands]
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
    st.triomphe_snapshot = None
    st.veillee_au_bilan = obs.veillee_au_bilan
    st.potential_repousse_score_at_triomphe = None
    st.ray_trees_at_triomphe = None
    st.ray_razed_at_triomphe = None
    st.concertation_cursor = obs.concertation_cursor
    st.turn_cursor = None
    st.couches = (
        list(obs.couches_par_secteur)
        if obs.couches_par_secteur
        else [0] * len(obs.config.peuples)
    )
    st.surplus_debout = (
        list(obs.surplus_debout)
        if obs.surplus_debout
        else [0] * len(obs.config.peuples)
    )
    if (
        obs.central_card_id is not None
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
        if obs.candidat_machine_flags
        else {}
    )
    st.candidat_parcel_bonus = (
        dict(obs.candidat_parcel_bonus) if obs.candidat_parcel_bonus else {}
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
    return st


def sample_belief_worlds(
    obs: PlayerObservation,
    *,
    n_worlds: int = 8,
    bot_seed: int = 0,
    partner_reasoning: int = 1,
) -> list[tuple[GameState, float]]:
    """Échantillonne des mondes de croyance invariants par Peuple et repondérés en Vague 2."""
    cfg = obs.config
    u_secret, u_bag_only = deduce_unseen_pieces(obs)
    secret_seats = sorted(
        (
            s
            for s, sd in enumerate(obs.seat_draws)
            if s != obs.observer_seat and not sd.is_public and sd.has_secret_draw
        ),
        key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]],
    )

    if not secret_seats:
        w = _build_fast_world_state(obs, {}, list(u_secret) + list(u_bag_only))
        return [(w, 1.0)]

    n_w = max(1, int(n_worlds))
    stream_seed = _derive_seed(
        bot_seed,
        obs.tour,
        1000 + obs.wave * 17,
        UNIVERSAL_RANK[obs.observer_peuple],
    )
    prng = _SplitMix64(stream_seed)

    w1_sig_cols: dict[int, tuple[int, ...]] = {}
    if obs.wave == 2 and partner_reasoning >= 1 and cfg.oubli_case_entiere:
        zone_max = max_col_oubli_reve(cfg)
        secret_set = set(secret_seats)
        sig_sets: dict[int, set[int]] = {}
        for to in obs.tiles:
            if (
                to.status == STATUS_ACTIF
                and CATALOG_30_TILES[to.tile_id].famille == FAMILLE_REVE
                and 1 <= to.reve_col <= zone_max
            ):
                for owner in to.occupants:
                    if owner in secret_set:
                        sig_sets.setdefault(owner, set()).add(to.reve_col)
        for s_sig, cols_set in sig_sets.items():
            w1_sig_cols[s_sig] = tuple(sorted(cols_set))

    raw_worlds: list[tuple[GameState, float]] = []
    for _ in range(n_w):
        pool = prng.shuffle(u_secret)
        assignment: dict[int, tuple[BagPiece, tuple[int, ...]]] = {}
        assigned_cnt = 0
        proposal_corr = 1.0
        for s in secret_seats:
            if assigned_cnt >= len(pool):
                break
            piece = pool[assigned_cnt]
            assigned_cnt += 1
            if piece.kind == PIECE_KIND_MACHINE:
                ms_c = cfg.seat_of(piece.peuple or "")
                is_couchee = False
                if ms_c is not None and not obs.rayons[ms_c].est_rase:
                    r_c = obs.rayons[ms_c]
                    m_c = (
                        r_c.abatteuse
                        if piece.subtype == MACHINE_ABATTEUSE
                        else r_c.bulldozer
                    )
                    is_couchee = bool(m_c.couchee)
                if is_couchee:
                    dice = ()
                else:
                    n_dice = 2 if cfg.peuples[s] == PEUPLE_OISEAUX else 1
                    cols_s = w1_sig_cols.get(s)
                    if cols_s:
                        k_sig = len(cols_s)
                        corr_hit = 2.0 / (6.0 / float(k_sig) + 1.0)
                        drawn_dice: list[int] = []
                        for _ in range(n_dice):
                            if 6 % k_sig == 0:
                                u = prng.randbelow(12)
                                d = cols_s[u % k_sig] if u < 6 else (u - 6) + 1
                            elif prng.randbelow(2) == 0:
                                d = cols_s[prng.randbelow(k_sig)]
                            else:
                                d = prng.randbelow(6) + 1
                            proposal_corr *= corr_hit if d in cols_s else 2.0
                            drawn_dice.append(d)
                        dice: tuple[int, ...] = tuple(drawn_dice)
                    elif n_dice == 2:
                        dice = (
                            prng.randbelow(6) + 1,
                            prng.randbelow(6) + 1,
                        )
                    else:
                        dice = (prng.randbelow(6) + 1,)
            else:
                dice = ()
            assignment[s] = (piece, dice)

        bag_rem = pool[assigned_cnt:] + list(u_bag_only)
        weight = (
            _compute_world_likelihood_w2(
                obs, assignment, partner_reasoning=partner_reasoning
            )
            * proposal_corr
        )
        raw_worlds.append((_build_fast_world_state(obs, assignment, bag_rem), weight))

    tot_w = sum(wt for _, wt in raw_worlds)
    if tot_w <= 0.0:
        inv = 1.0 / float(len(raw_worlds))
        return [(w, inv) for w, _ in raw_worlds]
    return [(w, wt / tot_w) for w, wt in raw_worlds]


def predict_machine_column_probs(
    obs: PlayerObservation,
    *,
    partner_reasoning: int = 1,
    n_worlds: int = 16,
    seed: int = 0,
) -> dict[tuple[str, str, int], float]:
    """Estime la probabilité p((peuple, mtype, col)) que la machine soit posée sur `col`."""
    worlds = sample_belief_worlds(
        obs, n_worlds=n_worlds, bot_seed=seed, partner_reasoning=partner_reasoning
    )
    probs: dict[tuple[str, str, int], float] = {}
    for p in obs.config.peuples:
        for mt in MACHINE_TYPES:
            for col in range(1, 7):
                probs[(p, mt, col)] = 0.0

    for w, alpha in worlds:
        for s, sd in enumerate(w.seat_draws):
            dp = sd.drawn_piece
            if dp is None or dp.kind != PIECE_KIND_MACHINE or not sd.dice:
                continue
            assert dp.peuple is not None and dp.subtype is not None
            if len(sd.dice) == 2:
                # Distribution uniforme sur les 2 dés tant que le choix Oiseaux est inconnu
                if s == obs.observer_seat and w.config.peuples[s] == PEUPLE_OISEAUX:
                    probs[(dp.peuple, dp.subtype, sd.dice[0])] += 0.5 * alpha
                    probs[(dp.peuple, dp.subtype, sd.dice[1])] += 0.5 * alpha
                else:
                    probs[(dp.peuple, dp.subtype, sd.dice[0])] += 0.5 * alpha
                    probs[(dp.peuple, dp.subtype, sd.dice[1])] += 0.5 * alpha
            else:
                probs[(dp.peuple, dp.subtype, sd.dice[0])] += alpha

    return probs


def brier_score(
    predicted: Mapping[tuple[str, str, int], float], actual_state: GameState
) -> float:
    """Calcule le score de Brier moyen sum((p - y)^2) / K sur toutes les entrées prédites."""
    if not predicted:
        return 0.0
    actual_set: set[tuple[str, str, int]] = set()
    for r in actual_state.rayons:
        for m in (r.abatteuse, r.bulldozer):
            if m.track_col > 0:
                actual_set.add((r.peuple, m.mtype, m.track_col))
    for sd in actual_state.seat_draws:
        dp = sd.drawn_piece
        if dp is not None and dp.kind == PIECE_KIND_MACHINE and sd.dice:
            col = sd.kept_die if sd.kept_die > 0 else sd.dice[0]
            assert dp.peuple is not None and dp.subtype is not None
            actual_set.add((dp.peuple, dp.subtype, col))

    total = 0.0
    for key, p in predicted.items():
        y = 1.0 if key in actual_set else 0.0
        diff = float(p) - y
        total += diff * diff
    return total / float(len(predicted))
