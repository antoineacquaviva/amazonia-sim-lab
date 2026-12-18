"""Equipes simulees optimisees et sans fuite d'information pour le Coeur V9 scelle et l'Etape 5."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import engine.tiles as _tiles_mod
from engine import (
    ANIMAUX_SAUVAGES,
    CARD_NONE,
    CARD_PATRON,
    CARD_TILE_G1,
    CARD_TILE_G8,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    SOCLE_GARDE,
    SOCLE_RENFORT,
    SOCLE_RIPOSTE,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    SYNERGY_META,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    TRACK_LEN,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
    WINDOW_REVE_ETOUFFE,
    WINDOW_REVE_GLISSE,
    CoreAgent,
    CoreConfig,
    CoreState,
    PlayerObs,
    RandomCoreAgent,
    apply_final_repousse,
    apply_tile_option,
    close_silence_and_open_paravents,
    get_tile_effect,
    is_saboteur_card,
    machine_card_code,
    make_obs,
    own_frontier_slots,
    place_wave_pawn,
    run_accalmie,
    run_step2_wave,
    run_step3_constructions,
    run_step4_assaut,
    run_ultimate_accalmie_t7,
    saboteur_card_code,
    tile_verso_trees_95a,
    unpack_machine_card,
    unpack_saboteur_card,
    verb_demonter,
)
from engine.assises import PEUPLE_TO_ID
from engine.regles import (
    PASSIVE_NID_EFFECTS,
    EffetsContinus,
    destination_avance,
    destination_recul,
    est_verrouillee_m1a,
    lire_effets_continus,
    quotas_repousse,
    trajectoire_machine,
)
from engine.rng import (
    SRC_BOT_TIEBREAK,
    SRC_DICE,
    SRC_MACHINE_SHUFFLE,
    rand_below,
    roll_d6,
    shuffle_deterministic,
)
from engine.state import STATUS_REPOUSSE, CoreMetrics, cle_jeton

AGENT_KINDS: tuple[str, ...] = (
    "B0_HASARD",
    "B1_MYOPE",
    "B1_5_OCCASIONNEL",
    "B2_BONNE_MUET",
    "B3_EXCELLENTE_MUET",
    "B4_EXCELLENTE_OUVERT",
    "C1_SILO_AVEUGLE",
    "C2_SILO_PRIVE",
    "C4_ATTENTIF_OUVERT",
    "S0_EQUILIBRE",
    "S1_FORET_PURE",
    "S2_RUSH_EVEIL",
    "S3_RUSH_SOMMEIL",
    "S4_CROISSANCE_ESSAIM",
    "S5_SABOTAGE_INTENSIF",
    "S6_CONTROLE_PIEGES_ALT",
)


@dataclass(slots=True)
class _StrikeEst:
    prob: float
    seuil: int
    severity: float
    col_1_6: int


_NO_TRACK_BUG: tuple[bool, ...] = (False,) * (TRACK_LEN + 1)

_EMPTY_CONTINUS = EffetsContinus(
    m1_effect="",
    m1_pos=None,
    m1_rays=(),
    m2a_rays=frozenset(),
    m3a_pos=None,
    m3c_active=False,
    m5c_active=False,
    r7a_cols=frozenset(),
    r4b_rays=frozenset(),
    r2b_active=False,
    r2c_active=False,
    r1c_active=False,
    r10c_active=False,
    r8a_mirrors_by_ray={},
)


class _ThreatCtx:
    __slots__ = (
        "active_tacs",
        "continus",
        "g_rep_sev_bonus",
        "m1b_defs",
        "m1b_ins",
        "m1b_neighbors",
        "m1b_pos",
        "m2a_rays",
        "m3a_enabled",
        "patron_ray",
        "patron_sev_bonus",
        "r8a_mirrors",
        "track_bug",
    )

    def __init__(self) -> None:
        self.continus: EffetsContinus = _EMPTY_CONTINUS
        self.m1b_pos: tuple[int, int] | None = None
        self.m1b_defs: int = 0
        self.m1b_ins: int = 0
        self.m1b_neighbors: set[tuple[int, int]] = set()
        self.m2a_rays: frozenset[int] = frozenset()
        self.m3a_enabled: bool = False
        self.r8a_mirrors: dict[int, tuple[int, ...]] = {}
        self.track_bug: tuple[bool, ...] = _NO_TRACK_BUG
        self.active_tacs: tuple[str, ...] = ()
        self.g_rep_sev_bonus: float = 0.0
        self.patron_ray: int | None = None
        self.patron_sev_bonus: float = 0.0


def _populate_m1b_ctx(
    ctx: _ThreatCtx, obs: PlayerObs, c_eff: EffetsContinus
) -> None:
    if c_eff.m1_effect != "M1_B_LA_TOUR_DE_GUET" or c_eff.m1_pos is None:
        return
    mr, mp = c_eff.m1_pos
    n_pl = obs.cfg.n_players
    ctx.m1b_pos = c_eff.m1_pos
    ctx.m1b_defs = obs.defenders_on_cell_count(mr, mp) + (
        1 if obs.duel_pos == c_eff.m1_pos else 0
    )
    ctx.m1b_ins = obs.insectes(mr, mp)
    vc = obs.next_boisee_vers_coeur(mr, mp)
    if vc is not None:
        ctx.m1b_neighbors.add((mr, vc))
    vb = obs.next_boisee_vers_bordure(mr, mp)
    if vb is not None:
        ctx.m1b_neighbors.add((mr, vb))
    ctx.m1b_neighbors.add(((mr - 1) % n_pl, mp))
    ctx.m1b_neighbors.add(((mr + 1) % n_pl, mp))
    ctx.m1b_neighbors.discard(c_eff.m1_pos)


def _build_threat_ctx(obs: PlayerObs) -> _ThreatCtx:
    ctx = _ThreatCtx()
    c_eff = lire_effets_continus(obs)
    ctx.continus = c_eff
    _populate_m1b_ctx(ctx, obs, c_eff)
    ctx.m2a_rays = c_eff.m2a_rays
    ctx.m3a_enabled = c_eff.m3a_pos is not None
    ctx.r8a_mirrors = {r: (ro,) for r, ro in c_eff.r8a_mirrors_by_ray.items()}

    if any(obs.track_bug_teju(ci) > 0 for ci in range(1, TRACK_LEN + 1)):
        ctx.track_bug = tuple(
            [False] + [obs.track_bug_teju(ci) > 0 for ci in range(1, TRACK_LEN + 1)]
        )
    ctx.active_tacs = tuple(
        [""] + [obs.active_col_tactic(ci) for ci in range(1, TRACK_LEN + 1)]
    )

    if obs.cfg.nb_animaux >= 1 and not obs.temoin_eveil_couche:
        g_rep = obs.count_rooted_by_family()[0]
        ctx.g_rep_sev_bonus = 0.55 + 0.65 * g_rep

    p_ray = obs.patron_ray
    ctx.patron_ray = p_ray
    if p_ray is not None:
        p_code = obs.cfg.peuples[p_ray]
        act_t = sum(
            1
            for sl, tid in enumerate(obs.cfg.frontier_slots)
            if SYNERGY_META[tid][1] == p_code and obs.slot_status(sl) == STATUS_ACTIVE
        )
        ctx.patron_sev_bonus = 2.7 + 2.2 * min(1, act_t)
    return ctx


_EMPTY_THREAT_CTX: _ThreatCtx = _ThreatCtx()


def _build_m1b_only_ctx(obs: PlayerObs) -> _ThreatCtx:
    c_eff = lire_effets_continus(obs)
    if (
        c_eff.m1_effect
        not in ("M1_B_LA_TOUR_DE_GUET", "M1_C_REMPART_D_ARGILE_ROUGE")
        and not c_eff.m5c_active
    ):
        return _EMPTY_THREAT_CTX
    ctx = _ThreatCtx()
    ctx.continus = c_eff
    _populate_m1b_ctx(ctx, obs, c_eff)
    return ctx


def _has_r8a_mirror_trap_ctx(
    obs: PlayerObs, rm: int, p_cur: int, tctx: _ThreatCtx
) -> bool:
    oths = tctx.r8a_mirrors.get(rm)
    if not oths:
        return False
    return any(obs.est_boisee(ro, p_cur) and obs.pieges(ro, p_cur) > 0 for ro in oths)


def _is_m2a_fosse_ctx(obs: PlayerObs, rm: int, p_cur: int, tctx: _ThreatCtx) -> bool:
    return rm in tctx.m2a_rays and obs.insectes(rm, p_cur) >= 2


def _effective_cell_defense_obs(
    obs: PlayerObs, rm: int, p_cur: int, tctx: _ThreatCtx | None = None
) -> tuple[int, int]:
    """Retourne (defenses + duel + bonus_continu, insectes_utilisables) incluant M1:B."""
    b_duel = (
        1
        if (
            obs.duel_pos == (rm, p_cur)
            or (obs.cfg.is_95a and obs.duel_cuirasse_pos == (rm, p_cur))
        )
        else 0
    )
    defs = obs.defenders_on_cell_count(rm, p_cur) + b_duel + obs.continuous_defense_bonus(rm, p_cur)
    ins = obs.insectes(rm, p_cur)
    if tctx is not None:
        if tctx.m1b_pos is not None and (rm, p_cur) in tctx.m1b_neighbors:
            defs += tctx.m1b_defs
            ins += tctx.m1b_ins
        return defs, ins
    c_eff = lire_effets_continus(obs)
    if c_eff.m1_effect == "M1_B_LA_TOUR_DE_GUET" and c_eff.m1_pos is not None:
        mr, mp = c_eff.m1_pos
        n_pl = obs.cfg.n_players
        if (rm, p_cur) != (mr, mp) and (
            (rm == mr and p_cur in (obs.next_boisee_vers_coeur(mr, mp), obs.next_boisee_vers_bordure(mr, mp)))
            or (p_cur == mp and rm in ((mr - 1) % n_pl, (mr + 1) % n_pl))
        ):
            defs += obs.defenders_on_cell_count(mr, mp) + (1 if obs.duel_pos == (mr, mp) else 0)
            ins += obs.insectes(mr, mp)
    return defs, ins


def _landing_on_tactic(
    obs: PlayerObs,
    r: int,
    pos: int,
    tac: str,
    col_1_6: int = 0,
    mt: int = -1,
    tctx: _ThreatCtx | None = None,
) -> tuple[int, int]:
    dot = obs.cfg.dotation
    if pos <= 0:
        return 1, max(1, dot[0])
    c_eff = tctx.continus if tctx is not None else lire_effets_continus(obs)
    if (
        col_1_6 > 0
        and mt >= 0
        and not obs.mach_state(r, mt)[1]
        and obs.mach_state(r, mt)[0] == pos
    ):
        p_hit, seuil_b, _ = trajectoire_machine(
            obs, r, mt, col_1_6, tac=tac, continus=c_eff
        )
        delta = obs.continuous_seuil_delta(col_1_6, r, p_hit, tac)
        return p_hit, max(1, seuil_b + delta)
    is_r7a = col_1_6 > 0 and col_1_6 in c_eff.r7a_cols
    steps = 2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
    mt_eff = mt if mt >= 0 else MACHINE_ABATTEUSE
    if is_r7a:
        p_hit, _ = destination_recul(obs, r, mt_eff, steps, continus=c_eff)
    else:
        p_hit, _ = destination_avance(obs, r, mt_eff, steps, continus=c_eff)
    if tac == TAC_SUR_PLACE:
        raw_s = dot[p_hit - 1] + 1
    elif tac == TAC_DEVANT:
        raw_s = dot[p_hit - 1]
    else:
        assert tac == TAC_AU_LOIN
        raw_s = max(1, dot[p_hit - 1] - 1)
    if col_1_6 > 0:
        teju_d = (
            -1
            if (
                (tctx is not None and tctx.track_bug[col_1_6])
                or (tctx is None and obs.track_bug_teju(col_1_6) > 0)
            )
            else 0
        )
        delta = obs.continuous_seuil_delta(col_1_6, r, p_hit, tac) + teju_d
    else:
        delta = 0
    return p_hit, max(1, raw_s + delta)


def _landing_and_seuil(
    obs: PlayerObs,
    r: int,
    pos: int,
    col_1_6: int,
    mt: int = -1,
    tctx: _ThreatCtx | None = None,
) -> tuple[int, int]:
    tac = tctx.active_tacs[col_1_6] if tctx is not None else obs.active_col_tactic(col_1_6)
    return _landing_on_tactic(obs, r, pos, tac, col_1_6, mt=mt, tctx=tctx)


def _breakthrough_severity(
    obs: PlayerObs,
    r: int,
    p_hit: int,
    mt: int,
    dr: int,
    tctx: _ThreatCtx | None = None,
) -> float:
    a, s = obs.arbres(r, p_hit), obs.souches(r, p_hit)
    patron_hit = (tctx.patron_ray if tctx is not None else obs.patron_ray) == r
    is_dr = p_hit == dr
    if obs.cfg.is_95a:
        cuir_here = obs.duel_cuirasse_pos == (r, p_hit)
        s_vuln = 0 if cuir_here else s
        if is_dr or patron_hit:
            if obs.cfg.stumps_count_as_points:
                trees_cost = float(a)
                stumps_cost = float(s_vuln)
                sev = 2.35 * (trees_cost + stumps_cost)
            else:
                trees_cost = float(a)
                stumps_cost = float(s_vuln)
                sev = 2.35 * trees_cost + 0.55 * stumps_cost
            empties = not cuir_here or a == 0
        elif mt == MACHINE_ABATTEUSE:
            if obs.cfg.stumps_count_as_points:
                # L'Abatteuse couche des arbres en souches (0 palet perdu net immediatement, exposition accrue).
                trees_cost = (0.45 + 0.25 * max(0, a - 1)) if a >= 1 else 0.0
                stumps_cost = 0.0
                sev = 2.25 * trees_cost
            else:
                trees_cost = (1.0 + 0.65 * max(0, a - 1)) if a >= 1 else 0.0
                stumps_cost = 0.0
                sev = 2.25 * trees_cost
            empties = a == 0 and s_vuln == 0
        else:
            if obs.cfg.stumps_count_as_points:
                # Le Bulldozer couche 1 arbre (souche si a>=1) et deblaie 1 souche non protegee.
                trees_cost = 0.35 if a >= 1 else 0.0
                stumps_cost = 1.0 if s_vuln >= 1 else 0.0
                sev = 2.30 * (trees_cost + stumps_cost)
            else:
                trees_cost = 1.0 if a >= 1 else 0.0
                stumps_cost = float(s_vuln)
                sev = 2.25 * trees_cost + 0.55 * stumps_cost
            empties = a <= 1 and s_vuln == 0
        if is_dr:
            sev += 2.2 + (2.8 if obs.next_boisee_vers_bordure(r, dr) is None else 0.0)
        if patron_hit:
            if tctx is not None:
                sev += tctx.patron_sev_bonus
            else:
                p_code = obs.cfg.peuples[r]
                act_t = sum(
                    1
                    for sl, tid in enumerate(obs.cfg.frontier_slots)
                    if SYNERGY_META[tid][1] == p_code
                    and obs.slot_status(sl) == STATUS_ACTIVE
                )
                sev += 2.7 + 2.2 * min(1, act_t)
        if empties and obs.nid(r, p_hit) > 0:
            sev += 2.8
        if obs.cfg.peuples[r] in ANIMAUX_SAUVAGES:
            if tctx is not None:
                if tctx.g_rep_sev_bonus > 0.0:
                    sev += tctx.g_rep_sev_bonus
            elif obs.cfg.nb_animaux >= 1 and not obs.temoin_eveil_couche:
                g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
                sev += 0.55 + 0.65 * g_rep
        return sev
    if is_dr or patron_hit:
        trees_cost, stumps_cost, empties = float(a), float(s), True
    elif mt == MACHINE_ABATTEUSE:
        trees_cost = (1.0 + 0.65 * max(0, a - 1)) if a >= 1 else 0.0
        stumps_cost = 1.0 if (a == 0 and s >= 1) else 0.0
        empties = (a + s) <= 1
    else:
        trees_cost = 1.0 if a >= 1 else 0.0
        stumps_cost = float(s)
        empties = a <= 1

    sev = 2.25 * trees_cost + 0.55 * stumps_cost
    if is_dr:
        sev += 2.1 + (2.6 if obs.next_boisee_vers_bordure(r, dr) is None else 0.0)
    if patron_hit:
        if tctx is not None:
            sev += tctx.patron_sev_bonus
        else:
            p_code = obs.cfg.peuples[r]
            act_t = sum(
                1
                for sl, tid in enumerate(obs.cfg.frontier_slots)
                if SYNERGY_META[tid][1] == p_code and obs.slot_status(sl) == STATUS_ACTIVE
            )
            sev += 2.7 + 2.2 * min(1, act_t)
    if empties and obs.nid(r, p_hit) > 0:
        sev += 2.8
    if tctx is not None:
        if tctx.g_rep_sev_bonus > 0.0:
            sev += tctx.g_rep_sev_bonus
    elif obs.cfg.nb_animaux >= 1 and not obs.temoin_eveil_couche:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        sev += 0.55 + 0.65 * g_rep
    return sev


def _collect_board_threats(
    obs: PlayerObs, *, ignore_mach: tuple[int, int] | None = None
) -> tuple[dict[tuple[int, int], list[_StrikeEst]], list[float]]:
    step2_cache: dict[tuple[Any, ...], Any] | None = None
    cache_key: tuple[Any, ...] | None = None
    if obs.etape == 2 and not _tiles_mod._HAS_SEUIL_DELTA_FN:
        step2_cache = obs.step2_threat_cache()
        if step2_cache is not None:
            cache_key = (
                obs.tour,
                obs.paravents_ouverts,
                obs.observer_seat,
                obs.blind_all_paravents,
                ignore_mach,
            )
            cached_res = step2_cache.get(cache_key)
            if cached_res is not None:
                return cached_res
    n = obs.cfg.n_players
    tctx = _build_threat_ctx(obs)
    known_cols: dict[tuple[int, int], tuple[int, ...]] = {}
    n_hidden = 0
    for s in range(n):
        c, d1, d2 = obs.hand_of(s)
        if c == -1:
            n_hidden += 1
        elif c is not None and 1 <= c <= 12:
            rm, mt = unpack_machine_card(c)
            if d1 > 0 and d2 > 0 and d1 != d2:
                known_cols[(rm, mt)] = (d1, d2)
            elif d1 > 0:
                known_cols[(rm, mt)] = (d1,)
            else:
                known_cols[(rm, mt)] = (1, 2, 3, 4, 5, 6)

    tiles_bag_cycle = obs.tiles_in_bag_cycle()
    extra_bag_cycle = sum(
        1
        for tid_b, card_b in (("G1", CARD_TILE_G1), ("G8", CARD_TILE_G8))
        if tid_b in tiles_bag_cycle
        and not (tid_b == "G8" and obs.boto_track_col > 0)
        and all(obs.hand_of(s)[0] != card_b and obs.announced_card(s) != card_b for s in range(n))
    )
    pool = max(
        1,
        obs.bag_count
        + n_hidden
        + extra_bag_cycle
        - (1 if (obs.cfg.patron_in_game and tctx.patron_ray is None) else 0),
    )
    p_unk = min(1.0, n_hidden / float(pool)) if n_hidden > 0 else 0.0

    cell_map: dict[tuple[int, int], list[_StrikeEst]] = {}
    col_pressure = [0.0] * (TRACK_LEN + 1)
    captives = set(obs.captive_by_slot().values())
    prisoners = set(obs.caiman_prisoner_by_slot().values())
    trap_cache: dict[tuple[int, int], float] = {}
    sev_cache: dict[tuple[int, int, int], float] = {}

    for r in obs.cfg.ordered_seats():
        if obs.is_ray_empty(r):
            continue
        dr = obs.dernier_rempart_machine(r)
        if dr is None:
            continue
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if ignore_mach == (r, mt):
                continue
            if (
                (r, mt) in captives
                or (r, mt) in prisoners
                or obs.is_mach_trapped_anaconda(r, mt)
                or obs.mach_activated_this_turn(r, mt)
            ):
                continue
            pos, ret, alt_cnt, col_p, _box = obs.mach_state(r, mt)
            if ret or alt_cnt > 0:
                continue
            if col_p > 0:
                if obs.current_assaut_col > 0 and col_p < obs.current_assaut_col:
                    continue
                c_list: list[tuple[int, float]] = [(col_p, 1.0)]
            elif (r, mt) in known_cols:
                dt = known_cols[(r, mt)]
                if len(dt) == 6:
                    c_list = [(ci, 1.0 / 6.0) for ci in dt]
                else:
                    c_list = (
                        [(dt[0], 1.0)]
                        if len(dt) == 1
                        else [(dt[0], 0.52), (dt[1], 0.52)]
                    )
            elif p_unk > 0.0:
                w6 = p_unk / float(TRACK_LEN)
                c_list = [(ci, w6) for ci in range(1, TRACK_LEN + 1)]
            else:
                c_list = []

            land_cache: dict[tuple[str, bool], tuple[int, int]] = {}
            for col_c, prob in c_list:
                if pos <= 0:
                    p_hit, raw_s = 1, max(1, obs.cfg.dotation[0])
                    tac = tctx.active_tacs[col_c]
                else:
                    tac = tctx.active_tacs[col_c]
                    is_r7a = col_c in tctx.continus.r7a_cols
                    l_key = (tac, is_r7a)
                    cached_l = land_cache.get(l_key)
                    if cached_l is None:
                        steps = (
                            2
                            if tac == TAC_AU_LOIN
                            else (1 if tac == TAC_DEVANT else 0)
                        )
                        if is_r7a:
                            p_hit_c, _ = destination_recul(
                                obs, r, mt, steps, continus=tctx.continus
                            )
                        else:
                            p_hit_c, _ = destination_avance(
                                obs, r, mt, steps, continus=tctx.continus
                            )
                        base_s = obs.cfg.dotation[p_hit_c - 1]
                        raw_s_c = (
                            base_s + 1
                            if tac == TAC_SUR_PLACE
                            else (max(1, base_s - 1) if tac == TAC_AU_LOIN else base_s)
                        )
                        cached_l = (p_hit_c, raw_s_c)
                        land_cache[l_key] = cached_l
                    p_hit, raw_s = cached_l
                teju_d = -1 if tctx.track_bug[col_c] else 0
                delta = obs.continuous_seuil_delta(col_c, r, p_hit, tac) + teju_d
                seuil = max(1, raw_s + delta)

                tr_mult = trap_cache.get((r, p_hit))
                if tr_mult is None:
                    if obs.ground_alt(r, p_hit) > 0 or (
                        tctx.m3a_enabled and obs.nid(r, p_hit) == 3
                    ):
                        tr_mult = 0.04
                    else:
                        tr_cnt = obs.pieges(r, p_hit) + (
                            1 if _has_r8a_mirror_trap_ctx(obs, r, p_hit, tctx) else 0
                        )
                        if tr_cnt >= 2:
                            tr_mult = 0.06
                        elif tr_cnt == 1 or _is_m2a_fosse_ctx(obs, r, p_hit, tctx):
                            tr_mult = 0.14
                        else:
                            tr_mult = 1.0
                    trap_cache[(r, p_hit)] = tr_mult

                eff_p = prob * tr_mult
                s_key = (r, p_hit, mt)
                sev = sev_cache.get(s_key)
                if sev is None:
                    sev = _breakthrough_severity(obs, r, p_hit, mt, dr, tctx=tctx)
                    sev_cache[s_key] = sev

                cell_map.setdefault((r, p_hit), []).append(
                    _StrikeEst(eff_p, seuil, sev, col_c)
                )
                col_pressure[col_c] += eff_p * sev
    if (
        step2_cache is not None
        and cache_key is not None
        and not tctx.continus.r4b_rays
    ):
        step2_cache[cache_key] = (cell_map, col_pressure)
    return cell_map, col_pressure


_LOCAL_GARDIEN_BONUS: dict[str, float] = {
    "G10_A_ANNEAU_SOUS_LES_FEUILLES": 1.20,
    "G6_B_LE_CRI_QUI_DETOURNE": 1.15,
    "G9_A_L_ETREINTE_LENTE": 1.15,
    "G7_A_JARDINIER_DES_CENDRES": 1.10,
    "G8_A_LA_FORCE_EN_TROP": 1.05,
    "G14_A_FOUISSEUR_DE_GALERIES": 1.05,
    "G4_B_SERRES_GRANDS_ARBRES": 1.00,
    "G3_C_CRI_ALERTE_CANOPEE": 0.95,
    "G11_A_VOIX_AUX_CENT_VISAGES": 0.95,
    "G4_C_PLUME_SUR_LA_PLAIE": 0.95,
    "G15_A_LE_POLLEN": 0.95,
    "G1_A_MORSURE_DU_DUEL": 0.90,
    "G15_B_VOL_STATIONNAIRE": 0.90,
    "G6_A_LE_CRI_QUI_REVELE": 0.85,
    "G14_B_PONTE_DU_TEJU": 0.85,
    "G2_A_LE_PRISONNIER_DES_EAUX": 0.85,
    "G3_A_LE_SAUT_DE_LIANE": 0.85,
    "G11_C_L_ENVOL_VERS_LE_REVE": 0.85,
    "G5_B_BRINDILLE_EN_TRAVERS": 0.80,
    "G9_B_ENCRES_SILENCIEUSES": 0.80,
    "G11_B_DANS_L_OMBRE_DU_PATRON": 0.80,
    "G13_A_LA_LANGUE_QUI_GLISSE": 0.80,
    "G13_C_BON_EN_ARRIERE": 0.80,
    "G7_C_MURMURE_AUX_SONGES": 0.75,
    "G12_C_AILES_SANS_BRUIT": 0.75,
    "G3_B_LE_GARDIEN_SILENCIEUX": 0.70,
    "G7_B_LE_GRAND_REPOS": 0.65,
    "G12_A_UN_SEUL_CRI_DANS_LA_NUIT": 0.55,
    "G13_B_EVENTRER_LE_NID": 0.45,
    # Retouches 9.5a
    "G7_A_CUIRASSE": 1.15,
    "R8_A_RACINES": 1.00,
    "G12_A_CRI": 0.85,
    "R2_A_SEVE": 0.95,
    "G13_A_LOCAL": 1.10,
}
_RECOIL_GARDIEN_EFFECTS: frozenset[str] = frozenset(
    {
        "ETALON",
        "G1_B_RODEUR_INVISIBLE",
        "G2_B_PIEGE_A_MACHOIRES",
        "G8_B_LE_FAUX_JETON",
        "G12_B_L_OEIL_ENTROUVERT",
        "G14_C_LE_TERRIER_SOUS_LE_NID",
    }
)


def _local_gardien_trigger_bonus(obs: PlayerObs, trig_1_3: int, ray: int) -> float:
    """Valeur locale des Gardiens actifs du bandeau trig_1_3 couvrant le rayon ray."""
    if obs.cfg.nb_animaux <= 0:
        return 0.0
    bon = 0.0
    has_recoil: bool | None = None
    for g_num in obs.gardiens_on_trig(trig_1_3):
        tid = f"G{g_num}"
        sl = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == tid), None)
        if sl is None:
            continue
        r0, r1 = obs.cfg.frontier_rays(sl)
        if ray not in (r0, r1):
            continue
        eff_k = obs.cfg.tile_spec(tid).effect_kind
        if eff_k == "NEUTRE":
            continue
        if eff_k in _RECOIL_GARDIEN_EFFECTS:
            if has_recoil is None:
                has_recoil = any(
                    not obs.mach_state(rm, mt)[1]
                    and obs.next_boisee_vers_bordure(rm, obs.mach_state(rm, mt)[0])
                    is not None
                    for rm in (r0, r1)
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                )
            bon += 0.95 if has_recoil else 0.30
        else:
            bon += _LOCAL_GARDIEN_BONUS.get(eff_k, 0.80)
    return bon


def _expected_socle_cadence_95a(obs: PlayerObs, slot_idx: int, trig_1_3: int) -> float:
    """Estime la cadence et l'affinite d'un socle libre GARDE/RIPOSTE/RENFORT en 9.5a."""
    cfg = obs.cfg
    r0, r1 = cfg.frontier_rays(slot_idx)
    p0, p1 = cfg.peuples[r0], cfg.peuples[r1]
    tid = cfg.frontier_slots[slot_idx]
    eff_k = cfg.tile_spec(tid).effect_kind
    crowd_pen = 0.24 * len(obs.gardiens_on_trig(trig_1_3))
    c_eff = lire_effets_continus(obs)
    souches_here = sum(
        obs.souches(rm, p) for rm in (r0, r1) for p in range(1, cfg.p_max + 1)
    )
    traps_here = sum(
        obs.pieges(rm, p) for rm in (r0, r1) for p in range(1, cfg.p_max + 1)
    )
    mach_in_forest = any(
        not obs.mach_state(rm, mt)[1] and obs.mach_state(rm, mt)[0] > 0
        for rm in (r0, r1)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
    )
    active_m = sum(
        1
        for rm in (r0, r1)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if not obs.mach_state(rm, mt)[1] and obs.mach_state(rm, mt)[2] == 0
    )

    if trig_1_3 == SOCLE_GARDE:
        # Declenche sur Alteration (Pas 1), Piege/Fosse (Pas 3), Parade (Pas 4), Etouffement (Reve Cloture).
        def_here = sum(
            obs.defenders_on_cell_count(rm, p)
            for rm in (r0, r1)
            for p in range(1, cfg.p_max + 1)
        )
        alt_sig = 0.22 if ("E" in cfg.peuples or c_eff.r2a_seve_active or c_eff.r1c_active) else 0.0
        etouf_sig = 0.16 * sum(
            1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0
        )
        if eff_k == "G8_A_LA_FORCE_EN_TROP":
            aff = 0.85
        elif eff_k in ("G2_A_MACHOIRE_EAUX_NOIRES", "G4_B_SERRES_GRANDS_ARBRES"):
            aff = 0.45
        elif eff_k == "G13_A_LOCAL":
            aff = 0.40 if mach_in_forest else 0.15
        elif eff_k == "G12_B_L_OEIL_ENTROUVERT":
            aff = 0.35
        else:
            aff = 0.0
        cad = (
            0.42
            + 0.12 * active_m
            + 0.08 * min(3, traps_here)
            + 0.06 * min(3, def_here)
            + (0.08 if "R" in (p0, p1) else 0.0)
            + alt_sig
            + etouf_sig
            + aff
        )
        return cad - crowd_pen

    if trig_1_3 == SOCLE_RIPOSTE:
        # Declenche sur Percee (Pas 4, apres vidage) et demontage Patron (4.B).
        low_def_rays = sum(
            1
            for rm in (r0, r1)
            if sum(obs.defenders_on_cell_count(rm, p) for p in range(1, cfg.p_max + 1))
            == 0
        )
        patron_b = (
            0.55
            if (cfg.patron_in_game and obs.patron_ray in (r0, r1))
            else (0.12 if cfg.patron_in_game else 0.0)
        )
        if eff_k in ("G13_A_LOCAL", "G12_B_L_OEIL_ENTROUVERT", "G2_B_TRAINE_JUSQU_A_L_ANTRE"):
            aff = 0.40 if mach_in_forest else 0.15
        elif eff_k in ("G5_B_GUETTEUR_PLONGE_PIEGE_RESTE", "G14_B_NIDIFICATION_TERRIERS"):
            aff = 0.30
        elif eff_k == "G8_A_LA_FORCE_EN_TROP":
            aff = -0.85
        else:
            aff = 0.0
        cad = (
            0.22
            + 0.14 * active_m
            + 0.16 * low_def_rays
            + patron_b
            + aff
        )
        return cad - crowd_pen

    # SOCLE_RENFORT: declenche immediatement a sa propre construction + chaque construction touchant r0/r1.
    unbuilt_adj = sum(
        1
        for sl in range(2 * cfg.n_players)
        if sl != slot_idx
        and obs.slot_status(sl) == STATUS_A_CONSTRUIRE
        and (
            cfg.frontier_rays(sl)[0] in (r0, r1)
            or cfg.frontier_rays(sl)[1] in (r0, r1)
        )
    )
    time_mult = 1.0 if obs.tour <= 3 else (0.85 if obs.tour == 4 else 0.65)
    # Valeur de la premiere salve gratuite a la construction (Etape 3).
    if eff_k in (
        "G12_A_CRI",
        "G6_A_LA_MENACE_ANNONCEE",
        "G1_B_RODEUR_INVISIBLE",
        "G8_B_LE_FAUX_JETON",
        "G10_B_TAS_DE_FEUILLES_MORTES",
        "G15_A_LE_POLLEN",
        "G14_A_FOUISSEUR_DE_GALERIES",
    ):
        self_fire = 0.90
    elif eff_k == "G7_A_CUIRASSE":
        self_fire = 0.85 if (souches_here > 0 and not obs.has_duel_deployed()) else -0.20
    elif eff_k in ("G13_A_LOCAL", "ETALON"):
        self_fire = 0.70 if mach_in_forest else -0.15
    elif eff_k == "G4_A_SERRE_DU_SECOND_DE":
        self_fire = 0.75 if obs.harpie_die > 0 else -0.45
    elif eff_k == "G5_A_LE_PERCHOIR":
        self_fire = 0.55 if obs.defenders_on_frontier(slot_idx) else -0.45
    elif eff_k == "G2_B_TRAINE_JUSQU_A_L_ANTRE":
        self_fire = 0.65 if (mach_in_forest and traps_here > 0) else -0.45
    elif eff_k == "G8_A_LA_FORCE_EN_TROP":
        self_fire = -1.10
    else:
        self_fire = 0.35
    cad = time_mult * (0.45 + 0.24 * unbuilt_adj) + self_fire
    return cad - crowd_pen


def _expected_bandeau_cadence(obs: PlayerObs, slot_idx: int, trig_1_3: int) -> float:
    """Estime la cadence locale d'allumage d'un bandeau sur les taux reels et affinites."""
    if obs.cfg.is_95a:
        return _expected_socle_cadence_95a(obs, slot_idx, trig_1_3)
    r0, r1 = obs.cfg.frontier_rays(slot_idx)
    p0, p1 = obs.cfg.peuples[r0], obs.cfg.peuples[r1]
    tid = obs.cfg.frontier_slots[slot_idx]
    gov = SYNERGY_META[tid][1]
    eff_k = obs.cfg.tile_spec(tid).effect_kind
    s_gov = obs.cfg.seat_of(gov)
    if s_gov is None:
        s_gov = obs.observer_seat
    crowd_pen = 0.22 * len(obs.gardiens_on_trig(trig_1_3))

    if trig_1_3 == TRIG_PARADE:
        active_m = sum(
            1
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not obs.mach_state(rm, mt)[1] and obs.mach_state(rm, mt)[2] == 0
        )
        aff = (
            0.55
            if eff_k in ("G4_B_SERRES_GRANDS_ARBRES", "G8_A_LA_FORCE_EN_TROP")
            else 0.0
        )
        cad = (
            0.34
            + 0.08 * active_m
            + (0.06 if "M" in (p0, p1) else 0.0)
            + (0.05 if "I" in obs.cfg.peuples else 0.0)
            + aff
        )
        return cad - crowd_pen

    if trig_1_3 == TRIG_FURTIVITE:
        alt_here = sum(
            obs.mach_state(rm, mt)[2]
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not obs.mach_state(rm, mt)[1]
        )
        traps_here = sum(
            obs.pieges(rm, p) for rm in (r0, r1) for p in range(1, obs.cfg.p_max + 1)
        )
        if eff_k == "G12_B_L_OEIL_ENTROUVERT":
            aff = 0.45
        elif eff_k in (
            "G2_A_LE_PRISONNIER_DES_EAUX",
            "G2_B_PIEGE_A_MACHOIRES",
            "G14_B_PONTE_DU_TEJU",
        ) and (alt_here > 0 or traps_here > 0 or "R" in (p0, p1)):
            aff = 0.25
        else:
            aff = 0.0
        cad = (
            0.36
            + 0.14 * obs.public_infiltrations_count()
            + (0.14 if "R" in obs.cfg.peuples else 0.0)
            + (0.08 if "R" in (p0, p1) else 0.0)
            + (0.10 if "E" in obs.cfg.peuples else 0.0)
            + 0.10 * min(3, alt_here + traps_here)
            + aff
        )
        return cad - crowd_pen

    unbuilt_gov = sum(
        1
        for sl in own_frontier_slots(s_gov, obs.cfg.n_players)
        if obs.slot_status(sl) == STATUS_A_CONSTRUIRE
    )
    act_reves = sum(1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0)
    time_mult = 1.0 if obs.tour <= 3 else (0.85 if obs.tour == 4 else 0.65)
    prep_aff = (
        0.35
        if eff_k
        in (
            "G3_A_LE_SAUT_DE_LIANE",
            "G6_B_LE_CRI_QUI_DETOURNE",
            "G9_A_L_ETREINTE_LENTE",
            "G9_B_ENCRES_SILENCIEUSES",
            "G10_A_ANNEAU_SOUS_LES_FEUILLES",
            "G13_A_LA_LANGUE_QUI_GLISSE",
            "G14_B_PONTE_DU_TEJU",
        )
        else 0.0
    )
    cad = (
        time_mult
        * (
            0.88
            + 0.16 * unbuilt_gov
            + 0.16 * act_reves
            + (0.15 if gov == "O" else 0.0)
            + (0.10 if obs.cfg.nb_oniriques >= 1 else 0.0)
        )
        + prep_aff
    )
    return cad - crowd_pen


def _free_glide_reach(
    obs: PlayerObs, start_col: int, steps: int, *, saut_steps: int = 0
) -> int:
    """Retourne la case atteinte (0 = Repousse) apres glissements normaux, sauts et Mycelium."""
    if start_col <= 0:
        return 0
    if obs.cfg.is_95a:
        saut_steps = steps + saut_steps
        steps = 0
    cols = [obs.reve_at(ci + 1) for ci in range(TRACK_LEN)]
    myc = [obs.track_mycelium(ci + 1) for ci in range(TRACK_LEN)]
    cur = start_col
    if cur <= TRACK_LEN:
        cols[cur - 1] = 0
    norm_rem = steps
    while norm_rem > 0:
        norm_rem -= 1
        if cur <= 1:
            return 0
        if cols[cur - 2] == 0:
            cur -= 1
            if myc[cur - 1] > 0:
                myc[cur - 1] -= 1
                norm_rem += 1
        else:
            break
    saut_rem = saut_steps
    while saut_rem > 0:
        saut_rem -= 1
        if cur <= 1:
            return 0
        dst = next((ci for ci in range(cur - 1, 0, -1) if cols[ci - 1] == 0), 0)
        if dst == 0:
            return 0
        cur = dst
        if myc[cur - 1] > 0:
            myc[cur - 1] -= 1
            saut_rem += 1
    return cur


def _next_turn_trap_value(
    obs: PlayerObs, r: int, p: int, traps_here_before: int
) -> float:
    if obs.is_ray_empty(r):
        return 0.0
    dr = obs.dernier_rempart(r)
    if dr is None:
        return 0.0
    next_tacs = [
        obs.cfg.col_tactic(ci, ci <= obs.tour) for ci in range(1, TRACK_LEN + 1)
    ]
    draw_p = min(
        0.88, obs.cfg.n_players / float(max(obs.cfg.n_players, obs.bag_count + 3))
    )

    tctx = _build_threat_ctx(obs)
    g2b_rays: set[int] = set()
    sl_g2 = obs.cfg.slot_of_tile("G2")
    if (
        sl_g2 is not None
        and obs.slot_status(sl_g2) == STATUS_ACTIVE
        and obs.cfg.tile_spec("G2").effect_kind == "G2_B_PIEGE_A_MACHOIRES"
    ):
        g2b_rays.update(obs.cfg.frontier_rays(sl_g2))

    rays_eval = [r]
    for ro in tctx.r8a_mirrors.get(r, ()):
        if obs.est_boisee(ro, p) and obs.pieges(ro, p) == 0 and not obs.is_ray_empty(ro):
            rays_eval.append(ro)

    hit_probs: list[tuple[float, float]] = []
    for rx in rays_eval:
        dr_x = obs.dernier_rempart(rx)
        if dr_x is None:
            continue
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, ret, alt_cnt, _cp, _bx = obs.mach_state(rx, mt)
            if ret or alt_cnt >= 2:
                continue
            act_mult = (0.28 if alt_cnt == 1 else 1.0) * (1.0 if rx == r else 0.85)
            cols_hitting = sum(
                1
                for ci, tac in enumerate(next_tacs, 1)
                if _landing_on_tactic(obs, rx, pos, tac, ci, mt=mt, tctx=tctx)[0] == p
            )
            if cols_hitting > 0:
                p_m = draw_p * act_mult * (cols_hitting / 6.0)
                trap_trig = SOCLE_GARDE if obs.cfg.is_95a else TRIG_FURTIVITE
                recul_b = 0.9 + 0.5 * _local_gardien_trigger_bonus(
                    obs, trap_trig, rx
                )
                if obs.next_boisee_vers_bordure(rx, p) is None:
                    recul_b = 0.2
                sev = _breakthrough_severity(obs, rx, p, mt, dr_x, tctx=tctx)
                hit_probs.append((p_m, 0.55 * sev + recul_b))

    g2b_bonus = 0.0
    if (
        r in g2b_rays
        and p >= 3
        and obs.pieges(r, p) == 0
        and any(
            not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] <= p
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        )
    ):
        g2b_bonus = 0.35

    if not hit_probs:
        return g2b_bonus
    if traps_here_before == 0:
        if len(hit_probs) == 1:
            return hit_probs[0][0] * hit_probs[0][1] + g2b_bonus
        p0, v0 = hit_probs[0]
        p1, v1 = hit_probs[1]
        return p0 * v0 + (1.0 - p0) * p1 * v1 + g2b_bonus
    if traps_here_before == 1 and len(hit_probs) == 2:
        p0, v0 = hit_probs[0]
        p1, v1 = hit_probs[1]
        return (p0 * p1) * min(v0, v1)
    return -1.5


@dataclass
class _LookaheadSubAgent:
    """Sous-agent deterministe a profondeur bornee (0 -> 1) pour evaluer les options imbriquees."""

    open_paravents: bool = True
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    depth: int = 0

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = (obs, is_wave1)
        return legal[0] if legal else ("PASSER_IMPASSE",)

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        _ = (obs, r, p)
        return True

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        _ = (obs, r_num)
        return True

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = obs
        return pairs[0]

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        _ = slot_idx
        return min(triggers, key=lambda t: (len(obs.gardiens_on_trig(t)), t))

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        return max(
            cells,
            key=lambda rc: (
                obs.arbres(rc[0], rc[1]) + obs.souches(rc[0], rc[1]),
                -obs.cfg.peuple_prio(obs.cfg.peuples[rc[0]]),
                -rc[1],
            ),
        )

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = (tile_id, window)
        if len(options) == 0:
            return ("PASSER",)
        if len(options) == 1 or self.depth >= 1:
            if len(options) >= 2 and options[0][0] == "PASSER":
                return options[1]
            return options[0]
        base_sim = reconstruct_belief_state(obs, 773)
        best_opt, best_val = options[0], -1e9
        for opt in options:
            if opt[0] == "PASSER":
                val = evaluate_mid_turn_state(base_sim) - 0.01
                if val > best_val:
                    best_val, best_opt = val, opt
                continue
            sim_o = base_sim.clone(clone_metrics=False)
            if apply_tile_option(sim_o, _LOOKAHEAD_LEAF, opt, track=False):
                val = evaluate_mid_turn_state(sim_o)
                if val > best_val:
                    best_val, best_opt = val, opt
        return best_opt

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = (obs, card)
        return dice[0]

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = obs
        return targets[0]

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = (obs, m_num)
        return cells[0]

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = (obs, col_1_6)
        return machines[0]

    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = (obs, ray)
        return slots[0]

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = obs
        return options[0]


_LOOKAHEAD_LEAF = _LookaheadSubAgent(depth=1)
_LOOKAHEAD_SUBAGENT = _LookaheadSubAgent(depth=0)

_BUILD_PRIORITY_BY_EFFECT: dict[str, float] = {
    "R7_A_LA_FORET_A_L_ENVERS": 1.35,
    "R1_C_RESONANCE_TROIS_ANNEAUX": 1.30,
    "R9_C_BRUME_HAUTES_BRANCHES": 1.25,
    "R1_A_LA_TRANSE": 1.20,
    "M3_C_SENTINELLES_DES_CIMES": 1.20,
    "R9_A_IL_SIFFLE_GARDIEN_REPOND": 1.15,
    "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE": 1.15,
    "R8_B_SOMNOLENCE_EAUX_STAGNANTES": 1.10,
    "R1_B_LE_TAMBOUR_LOINTAIN": 1.05,
    "M5_C_SPORES_D_ENVOUTEMENT": 1.05,
    "G10_A_ANNEAU_SOUS_LES_FEUILLES": 1.05,
    "R3_B_LES_ECLAIREUSES": 1.00,
    "M1_B_LA_TOUR_DE_GUET": 1.00,
    "M2_A_LA_FOSSE_GROUILLANTE": 1.00,
    "M1_C_REMPART_D_ARGILE_ROUGE": 0.95,
    "R9_B_MERE_DES_REMOUS": 0.95,
    "R10_B_BOULEVERSEMENT": 0.95,
    "M3_A_LE_NID_TOMBE": 0.95,
    "G6_B_LE_CRI_QUI_DETOURNE": 0.95,
    "M1_A_LE_VERROU_D_ARGILE": 0.90,
    "G9_A_L_ETREINTE_LENTE": 0.90,
    "G7_A_JARDINIER_DES_CENDRES": 0.85,
    "G4_A_SERRE_DU_SECOND_DE": 0.70,
    "G8_A_LA_FORCE_EN_TROP": 0.70,
    "G4_B_SERRES_GRANDS_ARBRES": 0.65,
    "G14_A_FOUISSEUR_DE_GALERIES": 0.65,
    "R6_B_ENCORE_UNE_MINUTE": -0.35,
    "R5_A_LE_GRAND_CONSEIL": -0.35,
    "M4_B_MIEL_DES_SONGES_PROFONDS": -0.45,
    "G13_B_EVENTRER_LE_NID": -0.50,
    # Retouches 9.5a
    "G7_A_CUIRASSE": 1.15,
    "R8_A_RACINES": 1.10,
    "G12_A_CRI": 0.90,
    "R2_A_SEVE": 1.05,
    "G13_A_LOCAL": 1.05,
}


@dataclass
class AttentiveCoreAgent:
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salts: list[int] = field(default_factory=lambda: [0] * 6)

    def _jitter(self, obs: PlayerObs, scale: float = 1e-7) -> float:
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        self._salts[pid] = (self._salts[pid] + 1) & 0xFFFF
        val = rand_below(
            1000,
            obs.cfg.exp_seed,
            obs.cfg.rep_id,
            SRC_BOT_TIEBREAK,
            obs.tour,
            pid,
            self._salts[pid],
        )
        return val * scale

    def _p_bonus(self, cfg: CoreConfig, p_code: str) -> float:
        return (6 - cfg.peuple_prio(p_code)) * 1e-5

    def _frontier_can_enter(self, obs: PlayerObs, sl: int) -> bool:
        if obs.is_active_perchoir_slot(sl):
            return len(obs.defenders_on_frontier(sl)) < 1
        tid = obs.cfg.frontier_slots[sl]
        fam = SYNERGY_META[tid][0]
        if fam == FAMILLE_GARDIEN:
            if obs.cfg.is_95a:
                return (
                    obs.cfg.nb_animaux >= 1
                    and sum(len(obs.gardiens_on_trig(t)) for t in (1, 2, 3)) < 6
                )
            return obs.cfg.nb_animaux >= 1 and any(
                len(obs.gardiens_on_trig(t)) < 2 for t in obs.cfg.allowed_triggers(tid)
            )
        if fam == FAMILLE_REVE:
            if obs.cfg.nb_oniriques <= 0:
                return False
            free_track_cnt = sum(
                1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) == 0
            )
            if obs.cfg.is_95a:
                return free_track_cnt >= 1
            is_r9a = obs.cfg.tile_spec(tid).effect_kind == "R9_A_IL_SIFFLE_GARDIEN_REPOND"
            if is_r9a:
                return free_track_cnt >= 1
            if obs.reve_at(TRACK_LEN) != 0:
                return False
            my_gov_p = obs.cfg.peuple_prio(SYNERGY_META[tid][1])
            for sl2, tid2 in enumerate(obs.cfg.frontier_slots):
                if (
                    sl2 != sl
                    and SYNERGY_META[tid2][0] == FAMILLE_REVE
                    and len(obs.defenders_on_frontier(sl2)) >= 2
                    and obs.cfg.peuple_prio(SYNERGY_META[tid2][1]) <= my_gov_p
                ):
                    if (
                        obs.cfg.tile_spec(tid2).effect_kind
                        == "R9_A_IL_SIFFLE_GARDIEN_REPOND"
                        and free_track_cnt >= 2
                    ):
                        continue
                    return False
            return True
        if fam == FAMILLE_CROISSANCE:
            if "I" not in obs.cfg.peuples:
                return False
            r0, r1 = obs.cfg.frontier_rays(sl)
            return any(
                obs.est_boisee(r, p) and obs.nid(r, p) == 0
                for r in (r0, r1)
                for p in range(1, obs.cfg.p_max + 1)
            )
        return False

    def _score_forest(
        self,
        obs: PlayerObs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEst]],
        *,
        is_wave1: bool,
        other_main: int,
        tctx: _ThreatCtx | None = None,
        parade_b_cache: dict[int, float] | None = None,
    ) -> float:
        peuple = obs.cfg.peuples[obs.observer_seat]
        can_duel = peuple == "M" and not obs.has_duel_deployed()
        defs_here, eff_ins = _effective_cell_defense_obs(obs, r, p, tctx=tctx)
        cur_f = defs_here + eff_ins
        bring = 2 if can_duel else 1
        strikes = cell_map.get((r, p), [])
        sl_r6 = obs.cfg.slot_of_tile("R6")
        r6a_b = 0.0
        if (
            obs.tour >= 6
            and sl_r6 is not None
            and obs.slot_status(sl_r6) in (STATUS_ACTIVE, STATUS_REPOUSSE)
            and obs.cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
        ):
            r_souches = sum(obs.souches(r, px) for px in range(1, obs.cfg.p_max + 1))
            r_ins = sum(obs.insectes(r, px) for px in range(1, obs.cfg.p_max + 1))
            if min(r_souches, r_ins) > 0 and (
                obs.souches(r, p) > 0 or obs.insectes(r, p) > 0
            ):
                r6a_b = 0.25
        r6b_t7_b = 0.0
        if (
            obs.tour == 7
            and sl_r6 is not None
            and obs.cfg.tile_spec("R6").effect_kind == "R6_B_ENCORE_UNE_MINUTE"
            and obs.reve_col(6) is not None
        ):
            r6b_t7_b = 0.65
        m5c_b = 0.0
        if (
            tctx is not None
            and tctx.continus.m5c_active
            and obs.insectes(r, p) == 0
            and any(
                not obs.mach_state(r, mt)[1]
                and obs.mach_state(r, mt)[2] > 0
                and obs.mach_state(r, mt)[0] == p
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
        ):
            m5c_b = 0.35
        if not strikes:
            base = 0.35 + (0.25 if obs.tour <= 5 else 0.15)
            if "R" in obs.cfg.peuples and obs.tour <= 6:
                dr = obs.dernier_rempart(r)
                if p == dr and any(
                    not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] == p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    base += 0.45
            return (
                base
                + 0.05 * p
                + r6a_b
                + r6b_t7_b
                + m5c_b
                + self._p_bonus(obs.cfg, obs.cfg.peuples[r])
            )

        if parade_b_cache is not None:
            local_parade_b = parade_b_cache.get(r)
            if local_parade_b is None:
                local_parade_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, r)
                parade_b_cache[r] = local_parade_b
        else:
            local_parade_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, r)
        g8_parade = 8 in obs.gardiens_on_trig(TRIG_PARADE)
        g8a_active = (
            g8_parade
            and obs.cfg.slot_of_tile("G8") is not None
            and obs.cfg.tile_spec("G8").effect_kind == "G8_A_LA_FORCE_EN_TROP"
        )
        if g8a_active:
            sl_g8 = obs.cfg.slot_of_tile("G8")
            g8a_covers = sl_g8 is not None and r in obs.cfg.frontier_rays(sl_g8)
        else:
            g8a_covers = False
        sl_m4 = obs.cfg.slot_of_tile("M4")
        m4b_preserve = (
            obs.tour >= 4
            and sl_m4 is not None
            and obs.cfg.tile_spec("M4").effect_kind == "M4_B_MIEL_DES_SONGES_PROFONDS"
        )
        m1c_free_here = (
            tctx is not None
            and tctx.continus.m1_effect == "M1_C_REMPART_D_ARGILE_ROUGE"
            and r in tctx.continus.m1_rays
        )
        jaguar_guard = (
            obs.duel_guard_slot is not None
            and r in obs.cfg.frontier_rays(obs.duel_guard_slot)
            and obs.defenders_on_cell_count(r, p) == 0
        )
        gain = 0.0
        for st_e in strikes:
            val = st_e.severity + local_parade_b
            if cur_f >= st_e.seuil:
                if defs_here < st_e.seuil and not m1c_free_here:
                    gain += st_e.prob * (1.25 if m4b_preserve else 0.85)
                elif g8a_covers:
                    gain += st_e.prob * 0.45
                else:
                    gain += st_e.prob * 0.12
            elif cur_f + bring >= st_e.seuil:
                surplus_b = 0.45 if (g8a_covers and cur_f + bring > st_e.seuil) else 0.0
                m1c_b = 0.35 * min(2, eff_ins) if (m1c_free_here and eff_ins > 0) else 0.0
                gain += st_e.prob * (val + surplus_b + m1c_b)
            elif jaguar_guard:
                gain += st_e.prob * (st_e.severity + 0.4)
            elif (is_wave1 or other_main >= 1) and (cur_f + bring + 1 >= st_e.seuil):
                gain += 0.56 * st_e.prob * val
            else:
                gain -= 0.25 * st_e.prob
        return (
            max(0.05, gain)
            + r6a_b
            + r6b_t7_b
            + m5c_b
            + self._p_bonus(obs.cfg, obs.cfg.peuples[r])
        )

    def _score_frontier(
        self,
        obs: PlayerObs,
        sl: int,
        *,
        is_wave1: bool,
        other_main: int,
        half_front: int,
        own_fire: float,
    ) -> float:
        _ = own_fire
        if not self._frontier_can_enter(obs, sl):
            return -12.0
        tid = obs.cfg.frontier_slots[sl]
        fam, gov, _num = SYNERGY_META[tid]
        eff_kind = obs.cfg.tile_spec(tid).effect_kind
        if obs.is_active_perchoir_slot(sl):
            r0, r1 = obs.cfg.frontier_rays(sl)
            machs = sum(
                1
                for rm in (r0, r1)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if not obs.mach_state(rm, mt)[1]
            )
            bandeau_g5 = obs.gardien_bandeau_of(5) or 1
            cad_g5 = max(0.0, _expected_bandeau_cadence(obs, sl, bandeau_g5))
            act_prob = min(0.95, max(0.08, cad_g5))
            ray_th = 0.0
            for rm in (r0, r1):
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    pos, ret, alt_c, _col_m, _bx = obs.mach_state(rm, mt)
                    if not ret and alt_c == 0 and pos > 0:
                        ray_th += 0.9 if obs.dernier_rempart(rm) == pos else 0.5
            return (
                act_prob * (2.6 + 0.35 * min(3.2, ray_th) + 0.25 * machs)
                + self._p_bonus(obs.cfg, gov)
            )
        defs_f = obs.defenders_on_frontier(sl)
        motif_b = 0.18 if obs.cfg.tile_spec(tid).repousse_motif in ("[2]", "[1+1]") else 0.08
        has_eff = eff_kind != "NEUTRE"
        rem_t = max(1, 7 - obs.tour)
        build_prio = _BUILD_PRIORITY_BY_EFFECT.get(eff_kind, 0.0) * (rem_t / 6.0)

        if fam == FAMILLE_CROISSANCE:
            fam_v = (4.6 if has_eff else 3.9) if obs.tour <= 4 else 2.6
        elif fam == FAMILLE_GARDIEN:
            best_cad = max(
                (
                    _expected_bandeau_cadence(obs, sl, t)
                    for t in obs.cfg.allowed_triggers(tid)
                ),
                default=0.8,
            )
            fam_v = (4.15 + 0.22 * best_cad) if has_eff else 3.35
            if not obs.temoin_eveil_couche:
                fam_v += 0.45
        else:
            _g_rep, r_rep, _n_rep = obs.count_rooted_by_family()
            som_b = 0.55 if (obs.cfg.nb_oniriques >= 1 and r_rep >= 1) else 0.0
            fam_v = (
                (4.25 if has_eff else 3.55)
                + (0.50 if "H" in obs.cfg.peuples else 0.0)
                + (0.35 if "E" in obs.cfg.peuples else 0.0)
                + som_b
            )
        fam_v += build_prio

        early_b = 0.55 if obs.tour <= 3 else (0.15 if obs.tour <= 5 else -0.6)
        if len(defs_f) == 1:
            p_other = defs_f[0][0]
            is_distinct = p_other != obs.observer_seat
            entraide_b = 0.0
            if obs.cfg.is_95a:
                r0_s, r1_s = obs.cfg.frontier_rays(sl)
                for g_num in obs.gardiens_on_trig(SOCLE_RENFORT):
                    sl_g = obs.cfg.slot_of_tile(f"G{g_num}")
                    if sl_g is None:
                        continue
                    gr0, gr1 = obs.cfg.frontier_rays(sl_g)
                    if r0_s in (gr0, gr1) or r1_s in (gr0, gr1):
                        entraide_b += 0.65
            elif is_distinct:
                for g_num in obs.gardiens_on_trig(TRIG_ENTRAIDE):
                    g_gov = SYNERGY_META[f"G{g_num}"][1]
                    if g_gov in (
                        obs.cfg.peuples[obs.observer_seat],
                        obs.cfg.peuples[p_other],
                    ):
                        entraide_b += 0.55
            dist_b = (0.75 + entraide_b) if is_distinct else (0.15 + entraide_b)
            return (
                2.1 + fam_v + early_b + dist_b + motif_b + self._p_bonus(obs.cfg, gov)
            )

        if not is_wave1:
            min_other = 1 if obs.cfg.n_players <= 3 else 2
            if other_main < min_other or half_front > 0:
                return -5.0

        envol_b = (
            0.35
            if (
                is_wave1
                and obs.cfg.peuples[obs.observer_seat] == "O"
                and sl not in own_frontier_slots(obs.observer_seat, obs.cfg.n_players)
            )
            else 0.0
        )
        return (
            fam_v
            + early_b
            + envol_b
            + motif_b
            - 0.35 * half_front
            + self._p_bonus(obs.cfg, gov)
        )

    def _score_reve(
        self,
        obs: PlayerObs,
        r_num: int,
        press: float,
        *,
        is_wave1: bool,
        other_main: int,
    ) -> float:
        col_c = obs.reve_col(r_num)
        if col_c is None:
            return -10.0
        defs_r = obs.defenders_on_reve_tile(r_num)
        tot_occ = obs.reve_total_occupants(r_num)
        tid = f"R{r_num}"
        gov = SYNERGY_META[tid][1]
        peuple = obs.cfg.peuples[obs.observer_seat]
        eff_r = obs.effective_reve_effect(r_num)
        if not obs.reve_can_accept_peuple(r_num, peuple):
            return -12.0
        eff_def = get_tile_effect(eff_r)
        has_glisse_eff = WINDOW_REVE_GLISSE in eff_def.windows
        has_etouf_eff = WINDOW_REVE_ETOUFFE in eff_def.windows
        som_th = obs.cfg.sommeil_threshold if obs.cfg.is_95a else (obs.cfg.nb_oniriques + 1)
        som_enabled = som_th > 0
        tamb_already = obs.tambour_reve == r_num
        if obs.cfg.is_95a:
            can_bring_tamb = (
                peuple == "H" and obs.tambour_reve == 0 and tot_occ == 0
            )
            c_eff_r = lire_effets_continus(obs)
            r2a_seve_b = (
                0.85
                if (c_eff_r.r2a_seve_active and obs.alt_reserve > 0 and press >= 1.2)
                else 0.0
            )
            if can_bring_tamb:
                tamb_b = 0.90 if press >= 1.2 else 0.70
                if c_eff_r.r1c_active and obs.alt_reserve > 0:
                    tamb_b += 0.95
                if r2a_seve_b > 0.0:
                    tamb_b += 0.55
            else:
                tamb_b = 0.0
            # En 9.5a, sans etouffement un Reve glisse de 1 saut par occupant (Tambour = 1 place).
            if tot_occ == 0:
                if eff_r == "R3_A_ELLE_FAIT_FACE":
                    duel_b = (
                        1.35 if (peuple == "M" and not obs.has_duel_deployed()) else 0.0
                    )
                    return 2.6 + 1.15 * press + duel_b + tamb_b + self._p_bonus(obs.cfg, gov)
                r_som = obs.effective_sommeil_reves_count()
                steps_no_etouf = 2 if can_bring_tamb else 1
                dst_no_etouf = _free_glide_reach(obs, col_c, steps_no_etouf)
                wins_som = (
                    not obs.post_early_victory
                    and obs.tour <= 6
                    and som_enabled
                    and dst_no_etouf == 0
                    and (r_som + 1) >= som_th
                )
                if (
                    eff_r == "R6_B_ENCORE_UNE_MINUTE"
                    and dst_no_etouf == 0
                    and not wins_som
                    and obs.tour <= 6
                ):
                    return -3.5
                if wins_som:
                    return 24.0 + tamb_b + self._p_bonus(obs.cfg, gov)
                if can_bring_tamb and press >= 1.2:
                    ent_b = (
                        1.15
                        if (
                            "E" in obs.cfg.peuples
                            and obs.alt_reserve > 0
                            and peuple == "E"
                        )
                        else 0.0
                    )
                    return (
                        3.1
                        + 1.0 * press
                        + ent_b
                        + r2a_seve_b
                        + tamb_b
                        + self._p_bonus(obs.cfg, gov)
                    )
                if eff_r == "R4_A_L_ALERTE_PUBLIQUE" and is_wave1 and not obs.paravents_ouverts:
                    extra_alert = 2.45
                else:
                    extra_alert = 0.0
                if eff_r == "R9_C_BRUME_HAUTES_BRANCHES":
                    alt_b = 1.15 if (peuple in ("E", "O") and obs.alt_reserve > 0) else 0.0
                    return 3.2 + 1.05 * press + alt_b + tamb_b + self._p_bonus(obs.cfg, gov)
                roots_b = 2.1 if dst_no_etouf == 0 else (7 - dst_no_etouf) * 0.34
                som_prog = 0.65 if (som_enabled and r_som >= 1) else 0.25
                etouf_pot = (
                    0.50 * press
                    if (press >= 1.8 and (is_wave1 or other_main >= 1))
                    else 0.0
                )
                return (
                    3.15
                    + roots_b
                    + som_prog
                    + tamb_b
                    + etouf_pot
                    + extra_alert
                    + self._p_bonus(obs.cfg, gov)
                )
            # tot_occ >= 1: le 2e occupant debloque l'etouffement ou un glissement de 2 sauts.
            if eff_r == "R3_A_ELLE_FAIT_FACE":
                duel_b = 1.35 if (peuple == "M" and not obs.has_duel_deployed()) else 0.0
                return 2.4 + 1.1 * press + duel_b + self._p_bonus(obs.cfg, gov)
            r_som = obs.effective_sommeil_reves_count()
            existing_dst = _free_glide_reach(obs, col_c, 1)
            existing_wins_som = (
                not obs.post_early_victory
                and obs.tour <= 6
                and som_enabled
                and existing_dst == 0
                and (r_som + 1) >= som_th
            )
            dst_2 = _free_glide_reach(obs, col_c, 2)
            wins_2 = (
                not obs.post_early_victory
                and obs.tour <= 6
                and som_enabled
                and dst_2 == 0
                and (r_som + 1) >= som_th
            )
            if existing_wins_som and press >= 0.35:
                return -6.0
            occ_seats = obs.reve_all_occupant_seats(r_num)
            is_distinct = bool(occ_seats) and any(s != obs.observer_seat for s in occ_seats)
            dist_b = 0.65 if is_distinct else 0.1
            ent_b = (
                1.15
                if (
                    "E" in obs.cfg.peuples
                    and obs.alt_reserve > 0
                    and (peuple == "E" or any(obs.cfg.peuples[s] == "E" for s in occ_seats))
                )
                else 0.0
            )
            if wins_2 and press < 0.35:
                return 20.0 + dist_b + self._p_bonus(obs.cfg, gov)
            if press >= 1.2:
                return (
                    2.5
                    + 0.96 * press
                    + ent_b
                    + r2a_seve_b
                    + dist_b
                    + self._p_bonus(obs.cfg, gov)
                )
            if dst_2 == 0 and existing_dst > 0 and not (eff_r == "R6_B_ENCORE_UNE_MINUTE" and not wins_2):
                return 3.5 + dist_b + self._p_bonus(obs.cfg, gov)
            return 1.05 + dist_b + self._p_bonus(obs.cfg, gov)
        can_bring_tamb = peuple == "H" and obs.tambour_reve == 0
        tamb_b = 0.95 if can_bring_tamb else 0.0

        if eff_r.startswith(
            ("R1_", "R2_", "R3_", "R4_", "R5_", "R6_", "R7_", "R8_", "R9_", "R10_")
        ):
            if eff_r == "R1_A_LA_TRANSE" and can_bring_tamb:
                n_act_rev = sum(
                    1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0
                )
                tamb_b += 0.95 * max(0, n_act_rev - 1)
            if (
                eff_r == "R1_C_RESONANCE_TROIS_ANNEAUX"
                and can_bring_tamb
                and obs.alt_reserve > 0
            ):
                he_rays = (obs.cfg.seat_of("H"), obs.cfg.seat_of("E"))
                if any(
                    ry is not None
                    and not obs.mach_state(ry, mt)[1]
                    and obs.mach_state(ry, mt)[0] > 0
                    for ry in he_rays
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    tamb_b += 1.15
            if eff_r == "R3_A_ELLE_FAIT_FACE":
                duel_b = (
                    1.35 if (peuple == "M" and not obs.has_duel_deployed()) else 0.0
                )
                base_r3 = 2.6 + 1.15 * press + duel_b + tamb_b
                if tot_occ == 0 and is_wave1 and not obs.paravents_ouverts:
                    base_r3 += 0.25
                return base_r3 + self._p_bonus(obs.cfg, gov)
            r_som = obs.effective_sommeil_reves_count()
            if eff_r == "R5_A_LE_GRAND_CONSEIL":
                new_defs = tot_occ + 1
                tamb_extra = 1 if (tamb_already or can_bring_tamb) else 0
                dst_r5 = _free_glide_reach(obs, col_c, new_defs + tamb_extra)
                wins_r5 = (
                    not obs.post_early_victory
                    and obs.tour <= 6
                    and som_enabled
                    and dst_r5 == 0
                    and (r_som + 1) >= som_th
                )
                if wins_r5:
                    return 24.0 + tamb_b + self._p_bonus(obs.cfg, gov)
                occ_seats = obs.reve_all_occupant_seats(r_num)
                is_distinct = bool(occ_seats) and any(
                    s != obs.observer_seat for s in occ_seats
                )
                dist_b = 0.35 if is_distinct else 0.1
                step_gain = (7 - dst_r5) * 0.36 + (1.05 if dst_r5 == 0 else 0.0)
                base_r5 = 1.35 if tot_occ == 0 else (0.95 + dist_b)
                return base_r5 + step_gain + 0.55 * tamb_b + self._p_bonus(obs.cfg, gov)
            if (
                eff_r == "R4_A_L_ALERTE_PUBLIQUE"
                and tot_occ == 0
                and is_wave1
                and not obs.paravents_ouverts
            ):
                extra_alert = 2.45
            else:
                extra_alert = 0.0
            if eff_r == "R9_C_BRUME_HAUTES_BRANCHES" and tot_occ == 0:
                alt_b = 1.15 if (peuple in ("E", "O") and obs.alt_reserve > 0) else 0.0
                brume_v = 3.2 + 1.05 * press + alt_b + tamb_b
                return brume_v + self._p_bonus(obs.cfg, gov)

            tamb_saut_with = (
                2
                if (
                    (tamb_already or can_bring_tamb)
                    and eff_r == "R2_C_DOUBLE_ECHO_DU_TAMBOUR"
                )
                else 0
            )
            tamb_norm_with = (
                1
                if (
                    (tamb_already or can_bring_tamb)
                    and eff_r not in ("R1_A_LA_TRANSE", "R2_C_DOUBLE_ECHO_DU_TAMBOUR")
                )
                else 0
            )
            r10a_saut = 0
            if eff_r == "R10_A_FIL_DE_FEUX_FOLLETS":
                tot_f_ins = sum(
                    obs.insectes(rx, px)
                    for rx in range(obs.cfg.n_players)
                    for px in range(1, obs.cfg.p_max + 1)
                )
                r10a_saut = min(2, tot_f_ins)
            dst_1p = _free_glide_reach(
                obs,
                col_c,
                1 + tamb_norm_with,
                saut_steps=tamb_saut_with + r10a_saut,
            )
            wins_som = (
                not obs.post_early_victory
                and obs.tour <= 6
                and som_enabled
                and dst_1p == 0
                and (r_som + 1) >= som_th
            )
            if tot_occ == 0:
                if (
                    eff_r == "R6_B_ENCORE_UNE_MINUTE"
                    and dst_1p == 0
                    and not wins_som
                    and obs.tour <= 6
                ):
                    return -3.5
                if wins_som:
                    return 24.0 + tamb_b + extra_alert + self._p_bonus(obs.cfg, gov)
                roots_b = 2.1 if dst_1p == 0 else (7 - dst_1p) * 0.32
                som_prog = (
                    0.65 if (som_enabled and r_som >= 1) else 0.25
                )
                etouf = (
                    0.50 * press
                    if (press >= 1.8 and (is_wave1 or other_main >= 1))
                    else 0.0
                )
                return (
                    3.15
                    + roots_b
                    + som_prog
                    + tamb_b
                    + etouf
                    + extra_alert
                    + self._p_bonus(obs.cfg, gov)
                )

            tamb_saut_existing = (
                2
                if (tamb_already and eff_r == "R2_C_DOUBLE_ECHO_DU_TAMBOUR")
                else 0
            )
            tamb_norm_existing = (
                1
                if (
                    tamb_already
                    and eff_r not in ("R1_A_LA_TRANSE", "R2_C_DOUBLE_ECHO_DU_TAMBOUR")
                )
                else 0
            )
            existing_1p_dst = _free_glide_reach(
                obs,
                col_c,
                1 + tamb_norm_existing,
                saut_steps=tamb_saut_existing + r10a_saut,
            )
            etouf_saut = (
                (1 if eff_r == "R7_C_SILLAGE_MACHINES_ENVOUTEES" else 0)
                + tamb_saut_with
            )
            dst_etouf = _free_glide_reach(
                obs,
                col_c,
                tamb_norm_with,
                saut_steps=etouf_saut,
            )
            existing_wins_sommeil = (
                not obs.post_early_victory
                and obs.tour <= 6
                and som_enabled
                and existing_1p_dst == 0
                and (r_som + 1) >= som_th
            )
            if existing_wins_sommeil and dst_etouf > 0 and press >= 0.35:
                return -6.0

            occ_seats = obs.reve_all_occupant_seats(r_num)
            is_distinct = bool(occ_seats) and any(s != obs.observer_seat for s in occ_seats)
            entraide_b = 0.0
            if is_distinct:
                for g_num in obs.gardiens_on_trig(TRIG_ENTRAIDE):
                    g_gov = SYNERGY_META[f"G{g_num}"][1]
                    if g_gov == peuple or any(obs.cfg.peuples[s] == g_gov for s in occ_seats):
                        entraide_b += 0.55
            dist_b = (0.65 + entraide_b) if is_distinct else 0.1
            ent_b = (
                1.15
                if (
                    "E" in obs.cfg.peuples
                    and obs.alt_reserve > 0
                    and (peuple == "E" or any(obs.cfg.peuples[s] == "E" for s in occ_seats))
                )
                else 0.0
            )
            if wins_som and can_bring_tamb and (press < 0.35 or dst_etouf == 0):
                return 20.0 + dist_b + self._p_bonus(obs.cfg, gov)
            if press >= 1.2:
                return (
                    2.45
                    + 0.92 * press
                    + ent_b
                    + tamb_b
                    + dist_b
                    + self._p_bonus(obs.cfg, gov)
                )
            if (
                can_bring_tamb
                and dst_1p == 0
                and existing_1p_dst > 0
                and not (eff_r == "R6_B_ENCORE_UNE_MINUTE" and not wins_som)
            ):
                return 3.4 + dist_b + self._p_bonus(obs.cfg, gov)
            return 1.05 + tamb_b + dist_b + self._p_bonus(obs.cfg, gov)

        steps_1p = (
            1
            + (1 if has_glisse_eff else 0)
            + (1 if (tamb_already or can_bring_tamb) else 0)
        )
        dst_1p = _free_glide_reach(obs, col_c, steps_1p)
        _g_rep, r_rep, _n_rep = obs.count_rooted_by_family()
        wins_sommeil = (
            not obs.post_early_victory
            and obs.tour <= 6
            and som_enabled
            and dst_1p == 0
            and (r_rep + 1) >= som_th
        )

        if len(defs_r) == 0:
            if wins_sommeil:
                return 24.0 + tamb_b + self._p_bonus(obs.cfg, gov)
            roots_b = 2.1 if dst_1p == 0 else (7 - dst_1p) * 0.32
            som_prog = 0.65 if (som_enabled and r_rep >= 1) else 0.25
            etouf = (
                0.42 * press
                if (press >= 2.2 and (is_wave1 or other_main >= 1))
                else 0.0
            )
            return (
                3.15 + roots_b + som_prog + tamb_b + etouf + self._p_bonus(obs.cfg, gov)
            )

        steps_if_etouf = (1 if (has_etouf_eff and obs.cfg.etalon) else 0) + (
            1 if (tamb_already or can_bring_tamb) else 0
        )
        dst_etouf = _free_glide_reach(obs, col_c, steps_if_etouf)
        existing_1p_dst = _free_glide_reach(
            obs, col_c, 1 + (1 if has_glisse_eff else 0) + (1 if tamb_already else 0)
        )
        existing_wins_sommeil = (
            not obs.post_early_victory
            and obs.tour <= 6
            and som_enabled
            and existing_1p_dst == 0
            and (r_rep + 1) >= som_th
        )
        if existing_wins_sommeil and dst_etouf > 0 and press >= 0.35:
            return -6.0

        p_other = defs_r[0][0]
        is_distinct = p_other != obs.observer_seat
        entraide_b = 0.0
        if is_distinct:
            for g_num in obs.gardiens_on_trig(TRIG_ENTRAIDE):
                g_gov = SYNERGY_META[f"G{g_num}"][1]
                if g_gov in (peuple, obs.cfg.peuples[p_other]):
                    entraide_b += 0.55
        dist_b = (0.65 + entraide_b) if is_distinct else 0.1
        ent_b = (
            1.15
            if (
                "E" in obs.cfg.peuples
                and obs.alt_reserve > 0
                and ("E" in (peuple, obs.cfg.peuples[p_other]))
            )
            else 0.0
        )
        if wins_sommeil and can_bring_tamb and (press < 0.35 or dst_etouf == 0):
            return 20.0 + dist_b + self._p_bonus(obs.cfg, gov)
        if press >= 1.2:
            return (
                2.4
                + 0.92 * press
                + ent_b
                + tamb_b
                + dist_b
                + self._p_bonus(obs.cfg, gov)
            )
        if can_bring_tamb and dst_1p == 0 and existing_1p_dst > 0:
            return 3.4 + dist_b + self._p_bonus(obs.cfg, gov)
        return 0.95 + tamb_b + dist_b + self._p_bonus(obs.cfg, gov)

    def _eval_wave(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        if not legal:
            return (("PASSER_IMPASSE",), -9.0, False)
        cell_map, col_pressure = _collect_board_threats(obs)
        tctx = _build_m1b_only_ctx(obs)
        parade_b_cache: dict[int, float] = {}
        seat, n = obs.observer_seat, obs.cfg.n_players
        other_main = sum(
            1
            for s in range(n)
            if s != seat
            for di in (0, 1)
            if obs.def_public_loc(s, di)[0] == "MAIN"
        )
        front_counts = obs.frontier_occupant_counts()
        half_front = sum(1 for c_f in front_counts if c_f == 1)
        own_fire = sum(
            st_e.prob * st_e.severity
            for (ry, _p), lst in cell_map.items()
            if ry == seat
            for st_e in lst
        )

        best_t, best_sc, comp, best_tie = legal[0], -1e9, False, -1.0
        for tgt in legal:
            kind = tgt[0]
            is_c = False
            if kind == "FORET":
                sc = self._score_forest(
                    obs,
                    int(tgt[1]),
                    int(tgt[2]),
                    cell_map,
                    is_wave1=is_wave1,
                    other_main=other_main,
                    tctx=tctx,
                    parade_b_cache=parade_b_cache,
                )
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                is_c = front_counts[sl] == 1
                sc = self._score_frontier(
                    obs,
                    sl,
                    is_wave1=is_wave1,
                    other_main=other_main,
                    half_front=half_front,
                    own_fire=own_fire,
                )
            elif kind == "REVE":
                rn = int(tgt[1])
                is_c = len(obs.defenders_on_reve_tile(rn)) == 1
                col_c = obs.reve_col(rn)
                sc = self._score_reve(
                    obs,
                    rn,
                    col_pressure[col_c] if col_c is not None else 0.0,
                    is_wave1=is_wave1,
                    other_main=other_main,
                )
            else:
                sc = -9.0
            if sc > best_sc + 1e-9:
                best_sc, best_t, comp, best_tie = sc, tgt, is_c, -1.0
            elif abs(sc - best_sc) <= 1e-9:
                if best_tie < 0.0:
                    best_tie = self._jitter(obs, scale=1.0)
                cand_tie = self._jitter(obs, scale=1.0)
                if cand_tie > best_tie:
                    best_sc, best_t, comp, best_tie = sc, tgt, is_c, cand_tie
        return best_t, best_sc, comp

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        return self._eval_wave(obs, legal, is_wave1=is_wave1)[0]

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        cell_map, col_pressure = _collect_board_threats(obs)
        if p == 0:
            r3_col = next(
                (
                    ci
                    for ci in range(1, TRACK_LEN + 1)
                    if (rn := obs.reve_at(ci)) > 0
                    and obs.effective_reve_effect(rn) == "R3_A_ELLE_FAIT_FACE"
                ),
                None,
            )
            if r3_col is not None:
                return col_pressure[r3_col] > 0.65
            return True
        has_other_main = any(
            obs.def_public_loc(obs.observer_seat, di)[0] == "MAIN" for di in (0, 1)
        )
        thresh = 0.9 if has_other_main else 0.05
        defs_here, eff_ins = _effective_cell_defense_obs(obs, r, p)
        cur_f = defs_here + eff_ins
        sc = 0.0
        for st_e in cell_map.get((r, p), []):
            if cur_f < st_e.seuil <= cur_f + 1:
                sc += st_e.prob * (st_e.severity + 0.6)
            elif defs_here < st_e.seuil <= cur_f:
                sc += st_e.prob * 0.75
            elif cur_f < st_e.seuil:
                sc += 0.35 * st_e.prob * st_e.severity
        return sc > thresh

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        if not obs.cfg.is_95a:
            return True
        col_c = obs.reve_col(r_num)
        if col_c is None:
            return False
        # En 9.5a, Tambour occupe la 2e place du Reve (donc Reve vide uniquement).
        if obs.reve_total_occupants(r_num) > 0:
            return False
        eff_r = obs.effective_reve_effect(r_num)
        c_eff = lire_effets_continus(obs)
        if c_eff.r1c_active and obs.alt_reserve > 0:
            return True
        # Ne pas precipiter R6:B hors T7/Sommeil si 1 saut s'arrete avant et 2 sauts renversent.
        if eff_r == "R6_B_ENCORE_UNE_MINUTE" and obs.tour <= 6:
            dst1 = _free_glide_reach(obs, col_c, 1)
            dst2 = _free_glide_reach(obs, col_c, 2)
            r_som = obs.effective_sommeil_reves_count()
            wins = (
                not obs.post_early_victory
                and obs.cfg.sommeil_threshold > 0
                and (r_som + 1) >= obs.cfg.sommeil_threshold
            )
            if dst2 == 0 and dst1 > 0 and not wins:
                return False
        # Si 1 saut gagne deja le Sommeil sans pression machine, garder le Tambour.
        dst1 = _free_glide_reach(obs, col_c, 1)
        r_som = obs.effective_sommeil_reves_count()
        wins_1 = (
            not obs.post_early_victory
            and obs.tour <= 6
            and obs.cfg.sommeil_threshold > 0
            and dst1 == 0
            and (r_som + 1) >= obs.cfg.sommeil_threshold
        )
        if wins_1:
            _cm, col_p = _collect_board_threats(obs)
            if col_p[col_c] < 1.0:
                return False
        return True

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        s0, s1 = pairs[0]
        t0, t1 = obs.cfg.frontier_slots[s0], obs.cfg.frontier_slots[s1]
        f0, f1 = SYNERGY_META[t0][0], SYNERGY_META[t1][0]
        if f1 == FAMILLE_GARDIEN and f0 != FAMILLE_GARDIEN:
            return pairs[1]
        if obs.cfg.is_95a:
            return pairs[0]
        if (
            f0 == FAMILLE_GARDIEN
            and f1 == FAMILLE_GARDIEN
            and TRIG_ENTRAIDE in obs.cfg.allowed_triggers(t1)
            and TRIG_ENTRAIDE not in obs.cfg.allowed_triggers(t0)
        ):
            return pairs[1]
        if (
            f0 == FAMILLE_REVE
            and f1 == FAMILLE_REVE
            and obs.cfg.tile_spec(t0).effect_kind == "R9_A_IL_SIFFLE_GARDIEN_REPOND"
            and obs.cfg.tile_spec(t1).effect_kind != "R9_A_IL_SIFFLE_GARDIEN_REPOND"
        ):
            return pairs[1]
        return pairs[0]

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        return max(
            triggers,
            key=lambda t: (_expected_bandeau_cadence(obs, slot_idx, t), -t),
        )

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        tid = obs.cfg.frontier_slots[slot_idx]
        eff_nid = obs.cfg.tile_spec(tid).effect_kind
        n = obs.cfg.n_players
        cell_map, _cp = _collect_board_threats(obs)
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            dr = obs.dernier_rempart(r)
            vital = obs.arbres(r, p) + obs.souches(r, p)
            risk = sum(st_e.prob * st_e.severity for st_e in cell_map.get((r, p), []))
            near = 0.0
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, ret, alt_cnt, _col_m, _bx = obs.mach_state(r, mt)
                if ret:
                    continue
                w_alt = (
                    1.0
                    if alt_cnt == 0
                    else (0.75 if eff_nid == "M5_C_SPORES_D_ENVOUTEMENT" else 0.25)
                )
                if pos == p:
                    near += 1.2 * w_alt
                elif pos == p + 1:
                    near += 1.1 * w_alt
                elif pos == p + 2:
                    near += 0.65 * w_alt
            nb_bonus = 0.0
            if eff_nid in ("M1_B_LA_TOUR_DE_GUET", "M1_C_REMPART_D_ARGILE_ROUGE"):
                nb_risk = sum(
                    st_e.prob * st_e.severity
                    for nb in ((r - 1) % n, (r + 1) % n)
                    for st_e in cell_map.get((nb, p), [])
                )
                nb_bonus = 0.45 * nb_risk
            m5c_bonus = (
                0.45 * min(2, obs.insectes(r, p))
                if eff_nid == "M5_C_SPORES_D_ENVOUTEMENT" and obs.insectes(r, p) > 0
                else 0.0
            )
            sc = (
                0.4 * vital
                + 0.9 * risk
                + 1.2 * near
                + nb_bonus
                + m5c_bonus
                + (0.6 if p == dr else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[r])
            )
            if sc > best_sc:
                best_sc, best_c = sc, (r, p)
        return best_c

    def _choose_etalon_recul(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        best_opt, best_sc = options[0], 0.0
        for opt in options:
            if opt[0] != "RECULER":
                continue
            rm, mt = int(opt[1]), int(opt[2])
            pos, _ret, _alt, col_m, _bx = obs.mach_state(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            sc = (
                1.5
                + 0.8 * pos
                + (1.2 if pos == dr else 0.0)
                + (0.45 if mt == MACHINE_ABATTEUSE else 0.0)
                + (1.1 if obs.patron_ray == rm else 0.0)
                - (2.5 if (col_m > 0 and obs.pieges(rm, pos) > 0) else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc, best_opt = sc, opt
        return best_opt

    @staticmethod
    def _opt_domain_tiebreak(
        obs: PlayerObs, base_sim: CoreState, sim_o: CoreState, opt: tuple[Any, ...]
    ) -> float:
        """Micro-departage deterministe metier (~1e-2) entre options d'effet a score egal."""
        if opt[0] == "PASSER":
            return -0.02
        cfg = obs.cfg
        n = cfg.n_players
        tb = 0.0
        for r in range(n):
            dr = obs.dernier_rempart(r) or cfg.p_max
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if (
                    sim_o.mach_pos[r][mt] != base_sim.mach_pos[r][mt]
                    or sim_o.mach_col[r][mt] != base_sim.mach_col[r][mt]
                    or sim_o.mach_alt[r][mt] != base_sim.mach_alt[r][mt]
                    or sim_o.mach_trapped_anaconda[r][mt]
                    != base_sim.mach_trapped_anaconda[r][mt]
                ):
                    p_new = sim_o.mach_pos[r][mt]
                    tb += 0.008 if p_new == dr else 0.002 * p_new
                    if obs.patron_ray == r:
                        tb += 0.004
                    if mt == MACHINE_ABATTEUSE:
                        tb += 0.001
                    tb += 1e-5 * (6 - cfg.peuple_prio(cfg.peuples[r]))
            for p_idx in range(cfg.p_max):
                p = p_idx + 1
                if (
                    sim_o.pieges[r][p_idx] > base_sim.pieges[r][p_idx]
                    or sim_o.insectes[r][p_idx] > base_sim.insectes[r][p_idx]
                    or sim_o.souches[r][p_idx] < base_sim.souches[r][p_idx]
                ):
                    threat = any(
                        not obs.mach_state(r, mt)[1]
                        and obs.mach_state(r, mt)[2] == 0
                        and obs.mach_state(r, mt)[0] >= p
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    )
                    tb += 0.007 if threat else 0.002
                    if p == dr:
                        tb += 0.003
                    tb += 1e-5 * (6 - cfg.peuple_prio(cfg.peuples[r]))
        for s in range(n):
            for di in (0, 1):
                if sim_o.def_loc[s][di] != base_sim.def_loc[s][di]:
                    loc = sim_o.def_loc[s][di]
                    if loc[0] == "FORET":
                        ry = int(loc[1])
                        px = int(loc[2])
                        tb += (
                            0.003 * px
                            + (0.002 if obs.patron_ray == ry else 0.0)
                            + 1e-5 * (6 - cfg.peuple_prio(cfg.peuples[ry]))
                        )
                    elif loc[0] == "FRONTIERE":
                        sl_f = int(loc[1])
                        tb += 0.003 + (
                            0.002 if obs.patron_ray in cfg.frontier_rays(sl_f) else 0.0
                        )
                    elif loc[0] == "REVE":
                        col_r = obs.reve_col(int(loc[1])) or 6
                        tb += 0.003 * (7 - col_r)
        if (
            opt[0]
            in ("G4A_DEPLACER", "G6B_DETOURNER", "G14A_BUG_PISTE", "M5B_MYCELIUM")
            and len(opt) >= 2
            and isinstance(opt[-1], int)
        ):
            tb += 0.0005 * (7 - min(6, max(1, int(opt[-1]))))
        if sim_o.duel_cuirasse_pos != base_sim.duel_cuirasse_pos:
            tb += 0.008
        if sim_o.hand_d1 != base_sim.hand_d1:
            tb += 0.004
        if len(opt) >= 3 and opt[0] == "R9A_POSER_CASE":
            col_r9 = int(opt[2])
            tb += 0.004 * (7 - col_r9) + (
                0.006 if obs.track_mycelium(col_r9) > 0 else 0.0
            )
        return tb

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        if all(o[0] in ("PASSER", "RECULER") for o in options):
            return self._choose_etalon_recul(obs, tile_id, options)
        if window == "NID_ECLOSION" and all(
            o[0] == "PONDRE" and len(o) == 3 for o in options
        ):
            cells = tuple((int(o[1]), int(o[2])) for o in options)
            rc, pc = self.choose_eclosion_cell(obs, int(tile_id[1:]), cells)
            return ("PONDRE", rc, pc)
        if len(options) == 0:
            return ("PASSER",)
        if len(options) == 1:
            return options[0]
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        eff_kind = obs.cfg.tile_spec(tile_id).effect_kind
        n_beliefs = (
            1
            if (obs.paravents_ouverts and eff_kind != "G6_A_LE_CRI_QUI_REVELE")
            else 4
        )
        salts = [700 + ((self._salts[pid] + b * 31) & 0x3F) for b in range(n_beliefs)]
        beliefs = [reconstruct_belief_state(obs, salt) for salt in salts]
        totals = [0.0] * len(options)
        tiebreaks = [0.0] * len(options)
        valid = [False] * len(options)
        for b_idx, base_sim in enumerate(beliefs):
            for o_idx, opt in enumerate(options):
                sim_o = base_sim.clone(clone_metrics=False)
                ok = apply_tile_option(sim_o, _LOOKAHEAD_SUBAGENT, opt, track=False)
                if ok:
                    valid[o_idx] = True
                    totals[o_idx] += evaluate_mid_turn_state(sim_o)
                    if b_idx == 0:
                        tiebreaks[o_idx] = self._opt_domain_tiebreak(
                            obs, base_sim, sim_o, opt
                        )
        best_opt, best_val = options[0], -1e9
        inv_b = 1.0 / float(n_beliefs)
        for o_idx, opt in enumerate(options):
            if not valid[o_idx]:
                continue
            v = totals[o_idx] * inv_b + tiebreaks[o_idx]
            if v > best_val + 1e-9 or (
                abs(v - best_val) <= 1e-9 and self._jitter(obs, scale=1e-7) > 5e-8
            ):
                best_val, best_opt = v, opt
        return best_opt

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        if card == CARD_TILE_G8:
            cell_map, col_pressure = _collect_board_threats(obs)
            has_unalt = any(
                not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[2] == 0
                for r in range(obs.cfg.n_players)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            best_d, best_sc = dice[0], -1e9
            for d in dice:
                fut_unalt = 0.0
                for lst in cell_map.values():
                    for st_e in lst:
                        if st_e.col_1_6 >= d:
                            fut_unalt += st_e.prob * st_e.severity
                sc = (
                    (0.55 * fut_unalt - 0.12 * d)
                    if (obs.alt_reserve > 0 and has_unalt)
                    else (-col_pressure[d] - 0.05 * d)
                )
                if sc > best_sc:
                    best_sc, best_d = sc, d
            return best_d
        rm, mt = unpack_machine_card(card)
        pos, ret, alt_cnt, _cp, _bx = obs.mach_state(rm, mt)
        g4a_active = any(
            tid == "G4"
            and obs.slot_status(sl) == STATUS_ACTIVE
            and obs.cfg.tile_spec("G4").effect_kind == "G4_A_SERRE_DU_SECOND_DE"
            for sl, tid in enumerate(obs.cfg.frontier_slots)
        )
        if ret or alt_cnt > 0:
            if g4a_active and dice[0] != dice[1]:
                _cm, col_p = _collect_board_threats(obs, ignore_mach=(rm, mt))
                return dice[0] if col_p[dice[1]] >= col_p[dice[0]] else dice[1]
            return dice[0]
        dr = obs.dernier_rempart_machine(rm) or obs.cfg.p_max
        cell_map_oth, _cp_oth = _collect_board_threats(obs, ignore_mach=(rm, mt))
        tctx = _build_threat_ctx(obs)

        best_d, best_sc = dice[0], -1e9
        for d in dice:
            p_hit, seuil = _landing_and_seuil(obs, rm, pos, d, mt=mt, tctx=tctx)
            our_sev = _breakthrough_severity(obs, rm, p_hit, mt, dr, tctx=tctx)
            traps = obs.pieges(rm, p_hit) + (
                1 if _has_r8a_mirror_trap_ctx(obs, rm, p_hit, tctx) else 0
            )
            auto_stop = (
                obs.ground_alt(rm, p_hit) > 0
                or (tctx.m3a_enabled and obs.nid(rm, p_hit) == 3)
                or _is_m2a_fosse_ctx(obs, rm, p_hit, tctx)
            )
            defs, ins = _effective_cell_defense_obs(obs, rm, p_hit, tctx=tctx)

            same_cell_oth = cell_map_oth.get((rm, p_hit), [])
            same_col_unprot_loss = 0.0
            other_d = dice[1] if d == dice[0] else dice[0]
            other_col_threat = 0.0
            for (ry, py), lst in cell_map_oth.items():
                for e in lst:
                    if e.col_1_6 == other_d:
                        other_col_threat += e.prob * e.severity
                    if e.col_1_6 == d:
                        d_o, i_o = _effective_cell_defense_obs(obs, ry, py, tctx=tctx)
                        if (
                            obs.pieges(ry, py) == 0
                            and not _has_r8a_mirror_trap_ctx(obs, ry, py, tctx)
                            and obs.ground_alt(ry, py) == 0
                            and not (tctx.m3a_enabled and obs.nid(ry, py) == 3)
                            and (d_o + i_o) < e.seuil
                        ):
                            same_col_unprot_loss = max(
                                same_col_unprot_loss, e.prob * e.severity
                            )

            r_here = obs.reve_at(d)
            r_eff_here = obs.effective_reve_effect(r_here) if r_here > 0 else ""
            r_stops = (
                r_here > 0
                and (
                    obs.reve_total_occupants(r_here) >= 2
                    or r_eff_here == "R9_C_BRUME_HAUTES_BRANCHES"
                )
                and r_eff_here not in ("R5_A_LE_GRAND_CONSEIL", "R3_A_ELLE_FAIT_FACE")
            )
            if r_stops:
                safety = (
                    15.0
                    + (2.0 if "E" in obs.cfg.peuples else 0.0)
                    - same_col_unprot_loss
                )
            elif auto_stop or traps >= 2:
                safety = 11.5
            elif traps == 1:
                oth_p = min(1.0, sum(e.prob for e in same_cell_oth))
                safety = 11.0 - oth_p * our_sev
            elif defs + ins >= seuil:
                m1c_here = (
                    tctx.continus.m1_effect == "M1_C_REMPART_D_ARGILE_ROUGE"
                    and rm in tctx.continus.m1_rays
                )
                ins_used = 0 if m1c_here else max(0, seuil - defs)
                rem_ins = ins - ins_used
                oth_loss = sum(
                    e.prob * e.severity for e in same_cell_oth if rem_ins < e.seuil
                )
                par_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, rm)
                safety = 8.0 + par_b - 0.7 * ins_used - oth_loss
            else:
                safety = -our_sev

            if g4a_active and dice[0] != dice[1]:
                safety += 0.65 * other_col_threat

            if safety > best_sc:
                best_sc, best_d = safety, d
        return best_d

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        best_t, best_sc = targets[0], -1e9
        for rm, mt in targets:
            pos, _ret, alt_cnt, col_m, _bx = obs.mach_state(rm, mt)
            dr = obs.dernier_rempart(rm) or obs.cfg.p_max
            active_b = (
                1.4 if (col_m > 0 and alt_cnt == 0) else (-0.8 if alt_cnt > 0 else 0.0)
            )
            furt_b = (
                0.0
                if obs.cfg.is_95a
                else _local_gardien_trigger_bonus(obs, TRIG_FURTIVITE, rm)
            )
            sc = (
                1.0 * pos
                + active_b
                + furt_b
                + (1.5 if pos == dr else 0.0)
                + (1.2 if obs.patron_ray == rm else 0.0)
                + (0.5 if mt == MACHINE_ABATTEUSE else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            )
            if sc > best_sc:
                best_sc, best_t = sc, (rm, mt)
        return best_t

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        continus = lire_effets_continus(obs)
        has_m2a = bool(continus.m2a_rays)
        has_m3c = continus.m3c_active
        has_m5c = continus.m5c_active
        has_m1c = continus.m1_effect == "M1_C_REMPART_D_ARGILE_ROUGE"
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            ins = obs.insectes(r, p)
            near = 0.0
            alt_on_cell = False
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, ret, alt_cnt, col_m, _bx = obs.mach_state(r, mt)
                if ret:
                    continue
                if alt_cnt > 0:
                    if pos == p:
                        alt_on_cell = True
                    continue
                if col_m > 0:
                    if _landing_and_seuil(obs, r, pos, col_m, mt=mt)[0] == p:
                        near += 3.5
                elif pos in (p, p + 1):
                    near += 1.6
            if has_m2a and near > 0.0 and ins == 1:
                stack_term = 0.9
            elif has_m2a and ins >= 2:
                stack_term = -1.4 * (ins - 1)
            elif has_m1c and r in continus.m1_rays:
                stack_term = 0.45 - 0.25 * ins
            else:
                stack_term = -1.1 * ins
            m5c_b = 2.4 if (has_m5c and alt_on_cell and ins == 0) else 0.0
            m3c_b = (
                0.55
                if (has_m3c and ins == 0 and obs.tour <= 4 and obs.arbres(r, p) > 0)
                else 0.0
            )
            sc = near + 0.35 * p + stack_term + m5c_b + m3c_b
            if sc > best_sc:
                best_sc, best_c = sc, (r, p)
        return best_c

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        r_num = obs.reve_at(col_1_6)
        se = obs.cfg.seat_of("E")
        ent_on_reve = (
            se is not None
            and r_num > 0
            and se in {sr for sr, _ in obs.defenders_on_reve_tile(r_num)}
            and obs.alt_reserve > 0
        )
        best_m, best_sc = machines[0], -1e9
        for rm, mt in machines:
            pos, _ret, alt_cnt, _cp, _bx = obs.mach_state(rm, mt)
            if alt_cnt > 0:
                sc = 0.95 if (ent_on_reve and obs.tour <= 5) else 0.1
            else:
                dr = obs.dernier_rempart(rm) or obs.cfg.p_max
                p_hit, seuil = _landing_and_seuil(obs, rm, pos, col_1_6, mt=mt)
                force = (
                    obs.defenders_on_cell_count(rm, p_hit)
                    + (1 if obs.duel_pos == (rm, p_hit) else 0)
                    + (
                        1
                        if (obs.cfg.is_95a and obs.duel_cuirasse_pos == (rm, p_hit))
                        else 0
                    )
                    + obs.continuous_defense_bonus(rm, p_hit)
                    + obs.insectes(rm, p_hit)
                )
                sev = _breakthrough_severity(obs, rm, p_hit, mt, dr)
                sc = (
                    (0.3 * sev)
                    if (obs.pieges(rm, p_hit) > 0 or force >= seuil)
                    else (2.0 + sev)
                )
            sc += self._p_bonus(obs.cfg, obs.cfg.peuples[rm])
            if sc > best_sc:
                best_sc, best_m = sc, (rm, mt)
        return best_m

    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int:
        _ = ray
        if len(slots) == 0:
            return 0
        if len(slots) == 1:
            return slots[0]
        base_sim = reconstruct_belief_state(obs, 913)
        base_val = evaluate_post_turn_state(base_sim)
        best_sl, best_loss = slots[0], 1e9
        for sl in slots:
            sim_d = base_sim.clone(clone_metrics=False)
            verb_demonter(sim_d, sl)
            loss = base_val - evaluate_post_turn_state(sim_d)
            if loss < best_loss:
                best_loss, best_sl = loss, sl
        return best_sl

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        cfg = obs.cfg
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        quotas = quotas_repousse(obs)
        rem_t = max(0, 7 - obs.tour)
        best_opt, best_sc = options[0], 0.25

        sl_r6 = cfg.slot_of_tile("R6")
        has_r6a_acc = (
            cfg.is_95a
            and sl_r6 is not None
            and obs.slot_status(sl_r6) in (STATUS_ACTIVE, STATUS_REPOUSSE)
            and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
        )

        def _r6a_bonus_ray(rx: int) -> int:
            if not has_r6a_acc or obs.is_ray_empty(rx):
                return 0
            return (
                1
                if sum(obs.insectes(rx, px) for px in range(1, cfg.p_max + 1)) >= 1
                else 0
            )

        def _useful_arrows_value(sl_u: int) -> float:
            r_o, r_v = cfg.frontier_rays(sl_u)
            if cfg.is_95a:
                qx = tile_verso_trees_95a(cfg, cfg.frontier_slots[sl_u])
                if qx <= 0 or obs.is_ray_empty(r_o):
                    return 0.0
                a_cur = sum(obs.arbres(r_o, px) for px in range(1, cfg.p_max + 1))
                s_cur = sum(obs.souches(r_o, px) for px in range(1, cfg.p_max + 1))
                base_cur = a_cur + (s_cur if cfg.stumps_count_as_points else 0)
                lost_cur = max(
                    0, cfg.trees_per_ray - base_cur - _r6a_bonus_ray(r_o)
                )
                q_cur = quotas[r_o]
                imm = min(qx, max(0, lost_cur - q_cur))
                unalt_m = sum(
                    1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_state(r_o, mt)[1] and obs.mach_state(r_o, mt)[2] == 0
                )
                rate_fut = 0.25 if cfg.stumps_count_as_points else 0.42
                fut_est = rate_fut * rem_t * (1.0 if unalt_m > 0 else 0.2)
                fut_fill = min(qx - imm, max(0.0, lost_cur + fut_est - q_cur - imm))
                return (imm + 0.65 * fut_fill) * (
                    1.0 + 0.15 * float(obs.post_early_victory)
                )
            motif = cfg.tile_spec(cfg.frontier_slots[sl_u]).repousse_motif
            targets_r = ((r_o, 2),) if motif == "[2]" else (((r_o, 1), (r_v, 1)) if motif == "[1+1]" else ((r_o, 1),))
            gain = 0.0
            for rx, qx in targets_r:
                s_cur = sum(obs.souches(rx, px) for px in range(1, cfg.p_max + 1))
                q_cur = quotas[rx]
                imm = min(qx, max(0, s_cur - q_cur))
                unalt_m = sum(
                    1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_state(rx, mt)[1] and obs.mach_state(rx, mt)[2] == 0
                )
                fut_est = 0.42 * rem_t * (1.0 if unalt_m > 0 else 0.2)
                fut_fill = min(qx - imm, max(0.0, s_cur + fut_est - q_cur - imm))
                gain += imm + 0.65 * fut_fill
            return gain * (1.0 + 0.15 * float(obs.post_early_victory))

        for opt in options:
            act = opt[0]
            sc = 0.0
            if act == "PASSER":
                sc = 0.25
            elif act == "ENRACINER_T7":
                sl_t = int(opt[1])
                tid_t = cfg.frontier_slots[sl_t]
                r_o, r_v = cfg.frontier_rays(sl_t)
                if cfg.is_95a:
                    qx_t = tile_verso_trees_95a(cfg, tid_t)
                    if qx_t <= 0 or obs.is_ray_empty(r_o):
                        extra_t = 0
                    else:
                        a_o = sum(obs.arbres(r_o, px) for px in range(1, cfg.p_max + 1))
                        s_o = sum(obs.souches(r_o, px) for px in range(1, cfg.p_max + 1))
                        base_o = a_o + (s_o if cfg.stumps_count_as_points else 0)
                        lost_o = max(
                            0, cfg.trees_per_ray - base_o - _r6a_bonus_ray(r_o)
                        )
                        extra_t = min(qx_t, max(0, lost_o - quotas[r_o]))
                else:
                    s_tot_o = sum(obs.souches(r_o, px) for px in range(1, cfg.p_max + 1))
                    s_tot_v = sum(obs.souches(r_v, px) for px in range(1, cfg.p_max + 1))
                    rem_o = max(0, s_tot_o - quotas[r_o])
                    rem_v = max(0, s_tot_v - quotas[r_v])
                    m_t = cfg.tile_spec(tid_t).repousse_motif
                    q_o = 2 if m_t == "[2]" else 1
                    q_v = 1 if m_t == "[1+1]" else 0
                    extra_t = min(q_o, rem_o) + min(q_v, rem_v)
                sc = (
                    (
                        2.0
                        + 3.0 * extra_t
                        + self._p_bonus(cfg, SYNERGY_META[tid_t][1])
                    )
                    if extra_t > 0
                    else -0.5
                )
            elif act == "ENRACINER_GARDIEN":
                sl_g = int(opt[1])
                tid_g = cfg.frontier_slots[sl_g]
                g_num = SYNERGY_META[tid_g][2]
                eff_g = cfg.tile_spec(tid_g).effect_kind
                bandeau = obs.gardien_bandeau_of(g_num) or 1
                cad = _expected_bandeau_cadence(obs, sl_g, bandeau)
                b_g, s_g = ACTIVE_VALUE_BY_EFFECT.get(eff_g, (0.30, 0.05))
                cad_factor = min(1.5, max(0.35, 0.55 + 0.45 * cad))
                eveil_ready = (
                    not obs.post_early_victory
                    and cfg.nb_animaux >= 1
                    and not obs.temoin_eveil_couche
                    and (g_rep + 1) >= (cfg.nb_animaux + 1)
                )
                near_eveil = (
                    not obs.post_early_victory
                    and cfg.nb_animaux >= 1
                    and not obs.temoin_eveil_couche
                    and (g_rep + 2) >= (cfg.nb_animaux + 1)
                )
                early_vic_gain = 40.0 if eveil_ready else (0.55 if near_eveil else 0.0)
                if eff_g == "G12_B_L_OEIL_ENTROUVERT":
                    if bandeau == TRIG_FURTIVITE or eveil_ready or near_eveil:
                        val_act = 0.05
                    else:
                        val_act = 0.45 * b_g + s_g * rem_t * cad_factor
                else:
                    val_act = 0.45 * b_g + s_g * rem_t * cad_factor
                keep_protect = (
                    (tid_g == "G1" and obs.duel_guard_slot == sl_g)
                    or (tid_g == "G2" and sl_g in obs.caiman_prisoner_by_slot())
                    or (tid_g == "G10" and obs.matamata_pos is not None)
                )
                if keep_protect and not eveil_ready:
                    val_act += 1.4 if obs.tour < 6 else 0.3
                arrows_gain = _useful_arrows_value(sl_g)
                patron_disc = 0.14 if obs.patron_ray in cfg.frontier_rays(sl_g) else 0.0
                net = arrows_gain + early_vic_gain + patron_disc - val_act
                sc = 0.25 + 1.4 * net + self._p_bonus(cfg, SYNERGY_META[tid_g][1])
            elif act == "ENRACINER_NID":
                sl_n = int(opt[1])
                tid_n = cfg.frontier_slots[sl_n]
                eff_n = cfg.tile_spec(tid_n).effect_kind
                b_m, s_m = ACTIVE_VALUE_BY_EFFECT.get(eff_n, (0.28, 0.06))
                arrows_gain = _useful_arrows_value(sl_n)
                early_vic_gain = 0.0
                som_th = cfg.sommeil_threshold if cfg.is_95a else (cfg.nb_oniriques + 1)
                if eff_n == "M4_B_MIEL_DES_SONGES_PROFONDS":
                    tot_ins = sum(
                        obs.insectes(rx, px)
                        for rx in range(cfg.n_players)
                        for px in range(1, cfg.p_max + 1)
                    )
                    if (
                        not obs.post_early_victory
                        and som_th > 0
                        and tot_ins >= 3
                        and (obs.effective_sommeil_reves_count() + 1) >= som_th
                    ):
                        early_vic_gain = 40.0
                    elif som_th > 0 and tot_ins >= 3:
                        early_vic_gain = 1.8
                    val_act = (
                        (0.45 * b_m + s_m * rem_t)
                        if (obs.essaim_reserve > 0 or tot_ins >= 3)
                        else 0.08
                    )
                elif eff_n in PASSIVE_NID_EFFECTS:
                    nid_loc = next(
                        (
                            (rx, px)
                            for rx in range(cfg.n_players)
                            for px in range(1, cfg.p_max + 1)
                            if obs.nid(rx, px) == SYNERGY_META[tid_n][2]
                        ),
                        None,
                    )
                    ray_alive = True
                    if nid_loc is not None:
                        rx_n, px_n = nid_loc
                        ray_alive = any(
                            not obs.mach_state(rx_n, mt)[1]
                            and obs.mach_state(rx_n, mt)[0] >= px_n
                            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                        )
                    val_act = (0.45 * b_m + s_m * rem_t) * (1.0 if ray_alive else 0.35)
                else:
                    rem_uses = min(rem_t, obs.essaim_reserve)
                    val_act = (
                        (0.45 * b_m + s_m * rem_uses)
                        if obs.essaim_reserve > 0
                        else 0.05
                    )
                patron_disc = 0.14 if obs.patron_ray in cfg.frontier_rays(sl_n) else 0.0
                net = arrows_gain + early_vic_gain + patron_disc - val_act
                sc = 0.25 + 1.4 * net + self._p_bonus(cfg, SYNERGY_META[tid_n][1])
            elif act == "POSER_PIEGE_R":
                dr_r, dp = int(opt[1]), int(opt[2])
                fut = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                sc = (
                    (0.9 + 1.35 * fut + self._p_bonus(cfg, cfg.peuples[dr_r]))
                    if fut > 0.25
                    else -1.0
                )
            elif act == "DEPLACER_PIEGE_R":
                sr, sp, dr_r, dp = int(opt[1]), int(opt[2]), int(opt[3]), int(opt[4])
                old_v = _next_turn_trap_value(
                    obs, sr, sp, max(0, obs.pieges(sr, sp) - 1)
                )
                new_v = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                gain = new_v - old_v
                sc = (
                    (0.8 + 1.35 * gain + self._p_bonus(cfg, cfg.peuples[dr_r]))
                    if gain > 0.85
                    else -1.0
                )
            elif act == "INFILTRER_SABOTAGE":
                infs = obs.public_infiltrations_count()
                cap = 1 if cfg.n_players == 3 else (cfg.n_players // 2)
                own_t = sum(
                    obs.arbres(obs.observer_seat, p)
                    for p in range(1, cfg.p_max + 1)
                )
                if obs.tour <= 4 and infs < cap and own_t >= 4:
                    sc = 2.6 - 0.3 * infs
                elif (
                    obs.tour == 5
                    and infs == 0
                    and obs.bag_count <= cfg.n_players + 1
                    and own_t >= 5
                ):
                    sc = 1.9
                else:
                    sc = -0.5

            if sc > best_sc:
                best_sc, best_opt = sc, opt
        return best_opt


@dataclass
class MyopicCoreAgent(AttentiveCoreAgent):
    """Equipe debutante « pompier » reactive sans lecture des deplacements ni constructions."""

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        if not legal:
            return ("PASSER_IMPASSE",)
        best_t, best_sc = legal[0], -1e9
        for tgt in legal:
            kind = tgt[0]
            if kind == "FORET":
                r, p = int(tgt[1]), int(tgt[2])
                m_here = sum(
                    1
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    if not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] == p
                )
                defs = obs.defenders_on_cell_count(r, p) + obs.insectes(r, p)
                sc = (
                    3.4 if (m_here > 0 and defs < obs.cfg.dotation[p - 1]) else 0.4
                ) + 0.12 * p
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                if not self._frontier_can_enter(obs, sl):
                    sc = -8.0
                else:
                    defs_f = len(obs.defenders_on_frontier(sl))
                    sc = 3.0 if defs_f == 1 else (1.7 if obs.tour <= 2 else 0.6)
            else:
                rn = int(tgt[1])
                sc = 2.5 if len(obs.defenders_on_reve_tile(rn)) == 0 else 1.2
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc, best_t = sc, tgt
        return best_t

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = (obs, card)
        return dice[0]

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        for opt in options:
            if opt[0] == "ENRACINER_T7":
                return opt
        if obs.tour >= 5:
            for opt in options:
                if opt[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                    return opt
        for opt in options:
            if opt[0] == "POSER_PIEGE_R":
                return opt
        return options[0]


@dataclass
class OccasionalCoreAgent(AttentiveCoreAgent):
    """Joueurs occasionnels : batissent quelques alliances et anticipent avec imprecisions humaines."""

    silo_wave_snapshot: bool = True

    def _eval_wave(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[tuple[Any, ...], float, bool]:
        if not legal:
            return (("PASSER_IMPASSE",), -9.0, False)
        cell_map, col_pressure = _collect_board_threats(obs)
        tctx = _build_m1b_only_ctx(obs)
        parade_b_cache: dict[int, float] = {}
        seat, n = obs.observer_seat, obs.cfg.n_players
        other_main = sum(
            1
            for s in range(n)
            if s != seat
            for di in (0, 1)
            if obs.def_public_loc(s, di)[0] == "MAIN"
        )
        front_counts = obs.frontier_occupant_counts()
        half_front = sum(1 for c_f in front_counts if c_f == 1)
        own_fire = sum(
            st_e.prob * st_e.severity
            for (ry, _p), lst in cell_map.items()
            if ry == seat
            for st_e in lst
        )
        best_t, best_sc, comp = legal[0], -1e9, False
        for tgt in legal:
            kind = tgt[0]
            is_c = False
            if kind == "FORET":
                sc = self._score_forest(
                    obs,
                    int(tgt[1]),
                    int(tgt[2]),
                    cell_map,
                    is_wave1=is_wave1,
                    other_main=other_main,
                    tctx=tctx,
                    parade_b_cache=parade_b_cache,
                )
            elif kind == "FRONTIERE":
                sl = int(tgt[1])
                is_c = front_counts[sl] == 1
                sc = 0.85 * self._score_frontier(
                    obs,
                    sl,
                    is_wave1=is_wave1,
                    other_main=other_main,
                    half_front=half_front,
                    own_fire=own_fire,
                )
            else:
                rn = int(tgt[1])
                is_c = len(obs.defenders_on_reve_tile(rn)) == 1
                col_c = obs.reve_col(rn)
                sc = 0.85 * self._score_reve(
                    obs,
                    rn,
                    col_pressure[col_c] if col_c is not None else 0.0,
                    is_wave1=is_wave1,
                    other_main=other_main,
                )
            # Bruit de jugement humain (~0 a 4.2 points) simulant des lectures approximatives
            sc += self._jitter(obs, scale=4.2e-3)
            if sc > best_sc:
                best_sc, best_t, comp = sc, tgt, is_c
        return best_t, best_sc, comp


@dataclass
class DoctrineCoreAgent(AttentiveCoreAgent):
    """Doctrines strategiques S0..S6 pour l'audit de pluralite et d'anti-hegemonie."""

    doctrine: str = "S0_EQUILIBRE"

    def _score_forest(
        self,
        obs: PlayerObs,
        r: int,
        p: int,
        cell_map: dict[tuple[int, int], list[_StrikeEst]],
        *,
        is_wave1: bool,
        other_main: int,
        tctx: _ThreatCtx | None = None,
        parade_b_cache: dict[int, float] | None = None,
    ) -> float:
        base = super()._score_forest(
            obs,
            r,
            p,
            cell_map,
            is_wave1=is_wave1,
            other_main=other_main,
            tctx=tctx,
            parade_b_cache=parade_b_cache,
        )
        if self.doctrine == "S1_FORET_PURE":
            return base + 1.5
        if (
            self.doctrine == "S2_RUSH_EVEIL"
            and not obs.temoin_eveil_couche
            and (r, p) in cell_map
            and (not obs.cfg.is_95a or obs.cfg.peuples[r] in ANIMAUX_SAUVAGES)
        ):
            return base + 2.2
        return base

    def _score_frontier(
        self,
        obs: PlayerObs,
        sl: int,
        *,
        is_wave1: bool,
        other_main: int,
        half_front: int,
        own_fire: float,
    ) -> float:
        if self.doctrine == "S1_FORET_PURE":
            return -15.0
        base = super()._score_frontier(
            obs,
            sl,
            is_wave1=is_wave1,
            other_main=other_main,
            half_front=half_front,
            own_fire=own_fire,
        )
        if base < -2.0:
            return base
        fam = SYNERGY_META[obs.cfg.frontier_slots[sl]][0]
        if self.doctrine == "S2_RUSH_EVEIL":
            return base + (3.4 if fam == FAMILLE_GARDIEN else -0.9)
        if self.doctrine == "S3_RUSH_SOMMEIL":
            return base + (3.8 if fam == FAMILLE_REVE else -0.8)
        if self.doctrine == "S4_CROISSANCE_ESSAIM":
            return base + (3.8 if fam == FAMILLE_CROISSANCE else -0.6)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and fam == FAMILLE_REVE:
            return base + 1.6
        return base

    def _score_reve(
        self,
        obs: PlayerObs,
        r_num: int,
        press: float,
        *,
        is_wave1: bool,
        other_main: int,
    ) -> float:
        base = super()._score_reve(
            obs, r_num, press, is_wave1=is_wave1, other_main=other_main
        )
        if base < -5.0:
            return base
        if self.doctrine == "S1_FORET_PURE":
            return -12.0
        n_defs = (
            obs.reve_total_occupants(r_num)
            if obs.cfg.is_95a
            else len(obs.defenders_on_reve_tile(r_num))
        )
        if self.doctrine == "S3_RUSH_SOMMEIL":
            if obs.cfg.is_95a:
                return (
                    (base + 3.6)
                    if n_defs == 0
                    else ((base + 1.6) if press < 0.35 else (base - 3.2))
                )
            return (base + 3.6) if n_defs == 0 else (base - 3.2)
        if self.doctrine == "S6_CONTROLE_PIEGES_ALT" and n_defs == 1:
            return base + 2.8
        return base

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        if self.doctrine == "S5_SABOTAGE_INTENSIF" and obs.tour <= 5:
            for opt in options:
                if opt[0] == "INFILTRER_SABOTAGE":
                    return opt
        if self.doctrine == "S2_RUSH_EVEIL" and (
            not obs.temoin_eveil_couche or obs.tour >= 4
        ):
            for opt in options:
                if opt[0] == "ENRACINER_GARDIEN":
                    return opt
        return super().choose_accalmie(obs, options)


def reconstruct_belief_state(obs: PlayerObs, sample_salt: int) -> CoreState:
    """Reconstruit un etat CoreState honnete depuis les seules methodes publiques de PlayerObs."""
    cfg = obs.cfg
    n = cfg.n_players
    p_m = cfg.p_max
    sim = CoreState(cfg, _empty=True)
    seed_b = cfg.exp_seed ^ (
        0x5A170 + PEUPLE_TO_ID[cfg.peuples[obs.observer_seat]] * 97
    )
    sim._bag_seed = (
        seed_b ^ ((sample_salt * 1315423911) & 0x3FFFFFFFFFFFFFFF)
    ) & 0x3FFFFFFFFFFFFFFF
    sim.tour = obs.tour
    sim.etape = obs.etape
    sim.paravents_ouverts = obs.paravents_ouverts
    sim.post_early_victory = obs.post_early_victory
    sim.repousse_applied = False
    sim.patron_ray = obs.patron_ray
    sim.duel_pos = obs.duel_pos
    sim.duel_cuirasse_pos = obs.duel_cuirasse_pos
    sim._secret_oiseau_discard = 0
    sim.tambour_reve = obs.tambour_reve
    sim.temoin_eveil_couche = obs.temoin_eveil_couche
    sim.r_trap_reserve = obs.r_trap_reserve
    sim.alt_reserve = obs.alt_reserve
    sim.essaim_reserve = obs.essaim_reserve

    sim.tile_in_bag_cycle = set(obs.tiles_in_bag_cycle())
    sim.g1_last_bandeau = obs.g1_last_bandeau
    sim.boto_track_col = obs.boto_track_col
    sim.duel_guard_slot = obs.duel_guard_slot
    sim.duel_bridged = obs.duel_bridged
    sim.duel_bridged_slot = obs.duel_bridged_slot
    sim.duel_on_reve = obs.duel_on_reve
    sim.matamata_pos = obs.matamata_pos
    sim.teju_under_nid = obs.teju_under_nid
    sim.harpie_die = obs.harpie_die
    sim.aieule_memory_reve = obs.aieule_memory_reve
    sim.current_assaut_col = obs.current_assaut_col
    sim.reve_resolved_this_turn = set(obs.reve_resolved_this_turn())
    sim.caiman_prisoner_by_slot = obs.caiman_prisoner_by_slot()
    sim.captive_by_slot = obs.captive_by_slot()
    sim.tapir_stumps_by_slot = list(obs.tapir_stumps_by_slot())

    sim.gardiens_by_trig = [list(obs.gardiens_on_trig(ti + 1)) for ti in range(3)]
    sim.col_flipped = [obs.col_flipped(ci + 1) for ci in range(TRACK_LEN)]
    sim.reve_by_col = [obs.reve_at(ci + 1) for ci in range(TRACK_LEN)]
    sim.track_bug_teju = [obs.track_bug_teju(ci + 1) for ci in range(TRACK_LEN)]
    sim.track_mycelium = [obs.track_mycelium(ci + 1) for ci in range(TRACK_LEN)]
    sim.reve_trap_defs = [0] + [obs.reve_trap_defs(rn_i) for rn_i in range(1, 11)]
    sim.reve_insect_defs = [0] + [obs.reve_insect_defs(rn_i) for rn_i in range(1, 11)]
    sim.gardien_pollen = [0] + [obs.gardien_pollen(gn_i) for gn_i in range(1, 16)]
    sim.slot_status = [obs.slot_status(sl) for sl in range(2 * n)]

    sim.arbres = [[obs.arbres(r, p) for p in range(1, p_m + 1)] for r in range(n)]
    sim.souches = [[obs.souches(r, p) for p in range(1, p_m + 1)] for r in range(n)]
    sim.insectes = [[obs.insectes(r, p) for p in range(1, p_m + 1)] for r in range(n)]
    sim.pieges = [[obs.pieges(r, p) for p in range(1, p_m + 1)] for r in range(n)]
    sim.nids = [[obs.nid(r, p) for p in range(1, p_m + 1)] for r in range(n)]
    sim.ground_alt = [[obs.ground_alt(r, p) for p in range(1, p_m + 1)] for r in range(n)]
    sim.ground_alt_host_slot = [
        [obs.ground_alt_host_slot(r, p) for p in range(1, p_m + 1)] for r in range(n)
    ]

    sim.mach_pos = [[0, 0] for _ in range(n)]
    sim.mach_retired = [[False, False] for _ in range(n)]
    sim.mach_alt = [[0, 0] for _ in range(n)]
    sim.mach_col = [[0, 0] for _ in range(n)]
    sim.mach_boxed = [[False, False] for _ in range(n)]
    sim.mach_trapped_anaconda = [[0, 0] for _ in range(n)]
    sim.mach_g9_released = [[False, False] for _ in range(n)]
    sim.anaconda_host_slot = [[-1, -1] for _ in range(n)]
    sim.mach_activated_this_turn = [[False, False] for _ in range(n)]

    sim.def_loc = [[("MAIN", 0, 0), ("MAIN", 0, 0)] for _ in range(n)]
    sim.announced_card = [CARD_NONE] * n
    sim.hand_card = [CARD_NONE] * n
    sim.hand_d1 = [0] * n
    sim.hand_d2 = [0] * n
    sim.hand_card_public = [False] * n
    sim.metrics = CoreMetrics()
    sim._step2_cache_active = False
    sim._step2_threat_cache = {}

    seats_ord = cfg.ordered_seats()
    accounted_machines: set[int] = set()
    for crm, cmt in sim.caiman_prisoner_by_slot.values():
        accounted_machines.add(machine_card_code(crm, cmt))
    bag_only_cards: list[int] = []
    for r in seats_ord:
        ray_empty = obs.is_ray_empty(r)
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, ret, alt_c, col_p, box = obs.mach_state(r, mt)
            sim.mach_pos[r][mt] = pos
            sim.mach_retired[r][mt] = ret
            sim.mach_alt[r][mt] = alt_c
            sim.mach_col[r][mt] = col_p
            sim.mach_boxed[r][mt] = box
            sim.mach_trapped_anaconda[r][mt] = obs.mach_trapped_anaconda(r, mt)
            sim.mach_g9_released[r][mt] = obs.is_mach_g9_released(r, mt)
            sim.anaconda_host_slot[r][mt] = obs.anaconda_host_slot(r, mt)
            sim.mach_activated_this_turn[r][mt] = obs.mach_activated_this_turn(r, mt)
            mc = machine_card_code(r, mt)
            if col_p > 0 or box:
                accounted_machines.add(mc)
            elif ray_empty and mc not in accounted_machines:
                accounted_machines.add(mc)
                bag_only_cards.append(mc)

    infil_pawns: list[tuple[int, int]] = []
    for s in seats_ord:
        for di in (0, 1):
            loc = obs.def_public_loc(s, di)
            if loc[0] == "EN_INFILTRATION":
                infil_pawns.append((s, di))
                sim.def_loc[s][di] = ("SAC", 0, 0)
            else:
                sim.def_loc[s][di] = loc

    accounted_sabs: set[int] = set()
    for s in seats_ord:
        ac = obs.announced_card(s)
        sim.announced_card[s] = ac
        if 1 <= ac <= 12:
            accounted_machines.add(ac)
        elif is_saboteur_card(ac):
            accounted_sabs.add(ac)
            os_i, od_i = unpack_saboteur_card(ac)
            sim.def_loc[os_i][od_i] = ("ANNONCE", s, 0)

    hidden_seats: list[int] = []
    for s in seats_ord:
        c_h, d1_h, d2_h = obs.hand_of(s)
        sim.hand_card_public[s] = obs.is_hand_card_public(s)
        if c_h == -1:
            hidden_seats.append(s)
            sim.hand_card[s] = CARD_NONE
            sim.hand_d1[s] = sim.hand_d2[s] = 0
        else:
            c_val = CARD_NONE if c_h is None else c_h
            sim.hand_card[s] = c_val
            if (
                sim.hand_card_public[s]
                and c_val != CARD_NONE
                and d1_h == 0
                and (1 <= c_val <= 12 or c_val == CARD_TILE_G8)
            ):
                p_code = cfg.peuples[s]
                kj = cle_jeton(cfg, c_val)
                sim.hand_d1[s] = roll_d6(
                    seed_b, cfg.rep_id, SRC_DICE, obs.tour, kj, 20 + sample_salt * 2
                )
                sim.hand_d2[s] = (
                    roll_d6(
                        seed_b,
                        cfg.rep_id,
                        SRC_DICE,
                        obs.tour,
                        kj,
                        21 + sample_salt * 2,
                    )
                    if (p_code == "O" and not obs.paravents_ouverts)
                    else 0
                )
            else:
                sim.hand_d1[s] = d1_h
                sim.hand_d2[s] = d2_h
            if 1 <= c_val <= 12:
                accounted_machines.add(c_val)
            elif is_saboteur_card(c_val):
                accounted_sabs.add(c_val)
                os_i, od_i = unpack_saboteur_card(c_val)
                sim.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)

    hand_unseen: list[int] = [
        machine_card_code(r, mt)
        for r in seats_ord
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if machine_card_code(r, mt) not in accounted_machines
    ]
    for os_i, od_i in infil_pawns:
        sc_code = saboteur_card_code(os_i, od_i)
        if sc_code not in accounted_sabs:
            hand_unseen.append(sc_code)
    for tid_b, card_b in (("G1", CARD_TILE_G1), ("G8", CARD_TILE_G8)):
        if (
            tid_b in sim.tile_in_bag_cycle
            and not (tid_b == "G8" and sim.boto_track_col > 0)
            and card_b not in sim.hand_card
            and card_b not in sim.announced_card
        ):
            hand_unseen.append(card_b)

    shuf_unseen = shuffle_deterministic(
        hand_unseen, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 80 + sample_salt
    )
    for idx_h, s_h in enumerate(hidden_seats):
        dealt = shuf_unseen[idx_h]
        sim.hand_card[s_h] = dealt
        if is_saboteur_card(dealt):
            os_i, od_i = unpack_saboteur_card(dealt)
            sim.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
            sim.hand_d1[s_h] = sim.hand_d2[s_h] = 0
        elif dealt == CARD_TILE_G1:
            sim.hand_d1[s_h] = sim.hand_d2[s_h] = 0
        else:
            p_code = cfg.peuples[s_h]
            kj_u = cle_jeton(cfg, dealt)
            sim.hand_d1[s_h] = roll_d6(
                seed_b, cfg.rep_id, SRC_DICE, obs.tour, kj_u, 20 + sample_salt * 2
            )
            sim.hand_d2[s_h] = (
                roll_d6(
                    seed_b, cfg.rep_id, SRC_DICE, obs.tour, kj_u, 21 + sample_salt * 2
                )
                if (p_code == "O" and not obs.paravents_ouverts)
                else 0
            )

    rem_bag = list(shuf_unseen[len(hidden_seats) :]) + bag_only_cards
    if (
        cfg.patron_in_game
        and obs.patron_ray is None
        and CARD_PATRON not in sim.announced_card
    ):
        rem_bag.append(CARD_PATRON)
    sim.bag = shuffle_deterministic(
        rem_bag, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 140 + sample_salt
    )
    return sim


ACTIVE_VALUE_BY_EFFECT: dict[str, tuple[float, float]] = {
    "NEUTRE": (0.16, 0.02),
    "ETALON": (0.30, 0.05),
    "G10_A_ANNEAU_SOUS_LES_FEUILLES": (0.50, 0.08),
    "G6_B_LE_CRI_QUI_DETOURNE": (0.48, 0.08),
    "G9_A_L_ETREINTE_LENTE": (0.46, 0.07),
    "G7_A_JARDINIER_DES_CENDRES": (0.45, 0.07),
    "G8_A_LA_FORCE_EN_TROP": (0.44, 0.07),
    "G14_A_FOUISSEUR_DE_GALERIES": (0.42, 0.07),
    "G4_A_SERRE_DU_SECOND_DE": (0.40, 0.06),
    "G4_B_SERRES_GRANDS_ARBRES": (0.40, 0.06),
    "G15_A_LE_POLLEN": (0.38, 0.06),
    "G15_B_VOL_STATIONNAIRE": (0.38, 0.06),
    "G1_B_RODEUR_INVISIBLE": (0.34, 0.05),
    "G8_B_LE_FAUX_JETON": (0.34, 0.05),
    "G12_B_L_OEIL_ENTROUVERT": (0.34, 0.05),
    "G12_A_UN_SEUL_CRI_DANS_LA_NUIT": (0.24, 0.03),
    "G13_B_EVENTRER_LE_NID": (0.22, 0.04),
    # Retouches 9.5a
    "G7_A_CUIRASSE": (0.48, 0.07),
    "G13_A_LOCAL": (0.46, 0.07),
    "G12_A_CRI": (0.30, 0.04),
    "R8_A_RACINES": (0.72, 0.07),
    "R2_A_SEVE": (0.70, 0.07),
    "M2_A_LA_FOSSE_GROUILLANTE": (0.42, 0.07),
    "M3_A_LE_NID_TOMBE": (0.40, 0.07),
    "M1_A_LE_VERROU_D_ARGILE": (0.38, 0.07),
    "M5_C_SPORES_D_ENVOUTEMENT": (0.38, 0.07),
    "M1_B_LA_TOUR_DE_GUET": (0.34, 0.06),
    "M1_C_REMPART_D_ARGILE_ROUGE": (0.32, 0.06),
    "M3_C_SENTINELLES_DES_CIMES": (0.32, 0.06),
    "M4_B_MIEL_DES_SONGES_PROFONDS": (0.28, 0.05),
    "R1_C_RESONANCE_TROIS_ANNEAUX": (0.72, 0.07),
    "R7_A_LA_FORET_A_L_ENVERS": (0.72, 0.07),
    "R9_C_BRUME_HAUTES_BRANCHES": (0.72, 0.07),
    "R1_A_LA_TRANSE": (0.70, 0.07),
    "R3_A_ELLE_FAIT_FACE": (0.68, 0.07),
    "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE": (0.68, 0.07),
    "R2_C_DOUBLE_ECHO_DU_TAMBOUR": (0.66, 0.06),
    "R5_A_LE_GRAND_CONSEIL": (0.48, 0.05),
}


def _patron_ray_penalty_trees(st: CoreState) -> float:
    """Penalite en arbres de la presence du Patron sur st.patron_ray."""
    pr = st.patron_ray
    if pr is None or st.is_ray_empty(pr):
        return 0.0
    cfg = st.cfg
    active_m = sum(1 for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER) if not st.mach_retired[pr][mt])
    if active_m == 0:
        return 0.04
    continus = lire_effets_continus(st)
    locked_m = sum(
        1
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if not st.mach_retired[pr][mt] and est_verrouillee_m1a(pr, st.mach_pos[pr][mt], continus)
    )
    if locked_m == active_m:
        return 0.06
    p_code = cfg.peuples[pr]
    act_gov = sum(
        1
        for sl, tid in enumerate(cfg.frontier_slots)
        if SYNERGY_META[tid][1] == p_code
        and st.slot_status[sl] == STATUS_ACTIVE
        and tid not in st.tile_in_bag_cycle
    )
    trees_pr = sum(st.arbres[pr])
    return 0.14 + 0.22 * min(2, act_gov) + 0.03 * min(6, trees_pr)


def evaluate_post_turn_state(st: CoreState) -> float:
    cfg = st.cfg
    tree_pct = 100.0 / float(cfg.total_init_trees)
    g_rep, r_rep, _n_rep = st.count_rooted_by_family()
    eff_r_rep = st.effective_sommeil_reves_count()
    ev_ok = (
        not st.post_early_victory
        and not st.temoin_eveil_couche
        and g_rep >= cfg.nb_animaux + 1
    )
    som_th = cfg.sommeil_threshold if cfg.is_95a else (cfg.nb_oniriques + 1)
    som_ok = not st.post_early_victory and som_th > 0 and eff_r_rep >= som_th
    if ev_ok or som_ok or st.tour >= 7 or all(st.col_flipped):
        snap = st.clone(clone_metrics=False)
        go = apply_final_repousse(snap, track=False)
        early_b = (2.2 * (7 - st.tour) + 2.5) if (ev_ok or som_ok) else 0.0
        return 100.0 * go.ratio_arbres + early_b

    sl_r6 = st.slot_of_tile("R6")
    has_r6a = (
        sl_r6 is not None
        and st.slot_status[sl_r6] in (STATUS_ACTIVE, STATUS_REPOUSSE)
        and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
    )
    quotas = quotas_repousse(st)
    rem_t = 7 - st.tour
    if cfg.is_95a:
        eff_palets = 0
        stump_adj = 0.0
        for r in range(cfg.n_players):
            if st.is_ray_empty(r):
                continue
            a_r = sum(st.arbres[r])
            s_r = sum(st.souches[r])
            base_r = a_r + (s_r if cfg.stumps_count_as_points else 0)
            r6a_r = 1 if (has_r6a and sum(st.insectes[r]) >= 1) else 0
            restored_r = min(max(0, cfg.trees_per_ray - base_r), r6a_r + quotas[r])
            eff_palets += base_r + restored_r
            if cfg.stumps_count_as_points:
                stump_adj -= 0.08 * s_r
            else:
                stump_adj += 0.10 * s_r
        eff_pct = eff_palets * tree_pct
        val = eff_pct - 1.65 * rem_t + stump_adj * tree_pct
    else:
        proj_rep = extra_stumps = petites_m = 0
        for r in range(cfg.n_players):
            rem_q = quotas[r]
            rem_ins = sum(st.insectes[r]) if has_r6a else 0
            for p in range(cfg.p_max, 0, -1):
                s_here = st.souches[r][p - 1]
                if has_r6a and s_here > 0 and rem_ins > 0:
                    pm = min(s_here, rem_ins)
                    petites_m += pm
                    rem_ins -= pm
                    s_here -= pm
                if s_here > 0:
                    used = min(rem_q, s_here)
                    proj_rep += used
                    rem_q -= used
                    extra_stumps += s_here - used

        tapir_s = st.active_or_rooted_tapir_stumps()
        eff_pct = (st.total_arbres() + proj_rep + petites_m + tapir_s) * tree_pct
        val = eff_pct - 1.65 * rem_t + 0.14 * extra_stumps * tree_pct

    act_g_cnt = 0
    g_trees = 0.0
    for gl in st.gardiens_by_trig:
        for gn in gl:
            act_g_cnt += 1
            eff_g = cfg.tile_spec(f"G{gn}").effect_kind
            b_g, s_g = ACTIVE_VALUE_BY_EFFECT.get(eff_g, (0.30, 0.05))
            g_trees += b_g + s_g * rem_t
    val += g_trees * tree_pct

    tot_forest_ins = sum(sum(row) for row in st.insectes)
    nid_trees = 0.0
    for r in range(cfg.n_players):
        for pi in range(cfg.p_max):
            m_num = st.nids[r][pi]
            if m_num > 0:
                eff_m = cfg.tile_spec(f"M{m_num}").effect_kind
                b_m, s_m = ACTIVE_VALUE_BY_EFFECT.get(eff_m, (0.28, 0.06))
                if eff_m in PASSIVE_NID_EFFECTS:
                    nid_trees += b_m + s_m * rem_t
                elif eff_m == "M4_B_MIEL_DES_SONGES_PROFONDS":
                    nid_trees += (
                        (b_m + s_m * rem_t)
                        if (st.essaim_reserve > 0 or tot_forest_ins >= 3)
                        else 0.10
                    )
                elif st.essaim_reserve > 0:
                    nid_trees += b_m + s_m * min(rem_t, st.essaim_reserve)
                else:
                    nid_trees += 0.08
    val += nid_trees * tree_pct

    act_r_cnt = 0
    reve_trees = 0.0
    for ci, rn in enumerate(st.reve_by_col):
        if rn > 0:
            act_r_cnt += 1
            eff_r = st.effective_reve_effect(rn)
            b_r, s_r = ACTIVE_VALUE_BY_EFFECT.get(eff_r, (0.60, 0.06))
            reve_trees += b_r + s_r * rem_t + 0.07 * (TRACK_LEN - 1 - ci)
    val += reve_trees * tree_pct

    # Cout de reconstruction d'une tuile non batie (retour STATUS_A_CONSTRUIRE = -0.85 arbre)
    unbuilt_cnt = sum(1 for sc in st.slot_status if sc == STATUS_A_CONSTRUIRE)
    val -= 0.85 * unbuilt_cnt * tree_pct

    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
        unbuilt_g = sum(
            1
            for sl, sc in enumerate(st.slot_status)
            if sc == STATUS_A_CONSTRUIRE
            and SYNERGY_META[cfg.frontier_slots[sl]][0] == FAMILLE_GARDIEN
        )
        if g_rep + act_g_cnt + unbuilt_g >= cfg.nb_animaux + 1:
            val += (0.75 * g_rep + 0.14 * act_g_cnt) * tree_pct

    if som_th > 0:
        unbuilt_r = sum(
            1
            for sl, sc in enumerate(st.slot_status)
            if sc == STATUS_A_CONSTRUIRE
            and SYNERGY_META[cfg.frontier_slots[sl]][0] == FAMILLE_REVE
        )
        if r_rep + act_r_cnt + unbuilt_r >= som_th:
            val += (
                0.65 * eff_r_rep + (1.20 if eff_r_rep >= som_th - 1 else 0.0)
            ) * tree_pct

    val += 0.45 * tot_forest_ins * tree_pct
    if cfg.nb_oniriques >= 1 and tot_forest_ins >= 3:
        sl_m4 = st.slot_of_tile("M4")
        if (
            sl_m4 is not None
            and cfg.tile_spec("M4").effect_kind == "M4_B_MIEL_DES_SONGES_PROFONDS"
        ):
            if st.slot_status[sl_m4] == STATUS_ACTIVE:
                val += 0.90 * tree_pct
            elif st.slot_status[sl_m4] == STATUS_REPOUSSE:
                val += 0.70 * tree_pct

    for r in cfg.ordered_seats():
        if st.is_ray_empty(r):
            val -= 1.2 * tree_pct
            continue
        dr = st.dernier_rempart_machine(r) or cfg.p_max
        for p in range(1, cfg.p_max + 1):
            tr = st.pieges[r][p - 1]
            if tr > 0:
                has_m = any(
                    not st.mach_retired[r][mt] and st.mach_pos[r][mt] <= p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                )
                val += (0.78 if has_m else 0.30) * min(2, tr) * tree_pct
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.mach_retired[r][mt]:
                val += 0.72 * st.mach_alt[r][mt] * tree_pct
                pos = st.mach_pos[r][mt]
                val += (0.24 * (dr - pos) - (0.50 if pos == dr else 0.0)) * tree_pct

    sabs_bag = sum(1 for c in st.bag if is_saboteur_card(c))
    val += 0.22 * min(rem_t, 3) * sabs_bag * tree_pct
    if cfg.n_players == 3 and sabs_bag >= 2:
        val -= 0.7 * tree_pct

    val -= _patron_ray_penalty_trees(st) * tree_pct

    extra_v9 = 0.0
    ga_sum = sum(sum(row) for row in st.ground_alt)
    if ga_sum > 0:
        extra_v9 += 0.22 * ga_sum
    track_tok = sum(st.track_mycelium) + sum(st.track_bug_teju) + sum(st.gardien_pollen)
    if track_tok > 0:
        extra_v9 += 0.35 * track_tok
    if st.caiman_prisoner_by_slot:
        extra_v9 += 0.15 * len(st.caiman_prisoner_by_slot)
    if st.captive_by_slot:
        extra_v9 += 0.85 * len(st.captive_by_slot)
    if st.duel_guard_slot is not None:
        extra_v9 += 0.22
    if st.duel_bridged is not None:
        extra_v9 += 0.35
    if st.duel_cuirasse_pos is not None:
        extra_v9 += 0.65
    if st.matamata_pos is not None:
        extra_v9 += 0.50
    if st.teju_under_nid > 0:
        extra_v9 += 0.60
    if st.tile_in_bag_cycle:
        extra_v9 += 1.85 * len(st.tile_in_bag_cycle)
    if st.boto_track_col > 0:
        extra_v9 += 0.95
    if st.harpie_die > 0:
        extra_v9 += 0.35
    ana_cnt = sum(sum(row) for row in st.mach_trapped_anaconda)
    if ana_cnt > 0:
        extra_v9 += 0.55 * ana_cnt
    for r in range(cfg.n_players):
        for di in (0, 1):
            loc = st.def_loc[r][di]
            if loc[0] == "SOUCHE_TAPIR":
                tr, tp = int(loc[1]), int(loc[2])
                threatened = any(
                    not st.mach_retired[tr][mt] and st.mach_pos[tr][mt] <= tp
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                )
                extra_v9 += 0.45 if threatened else -0.20
    if st.duel_on_reve > 0:
        extra_v9 += 0.30
    ann_cnt = sum(1 for ac in st.announced_card if ac != CARD_NONE)
    if ann_cnt > 0:
        extra_v9 += 0.28 * ann_cnt
    if st.aieule_memory_reve > 0 and st.reve_col(2) is not None:
        extra_v9 += 0.35
    if extra_v9 != 0.0:
        val += extra_v9 * tree_pct
    return val


def evaluate_mid_turn_state(st: CoreState) -> float:
    """Evalue un clone en cours de tour en combinant l'issue attendue des machines encore en attente."""
    val = evaluate_post_turn_state(st)
    cfg = st.cfg
    obs = make_obs(st, 0, _LOOKAHEAD_SUBAGENT)
    tree_pct = 100.0 / float(cfg.total_init_trees)
    captives = set(st.captive_by_slot.values())
    prisoners = set(st.caiman_prisoner_by_slot.values())

    col_etouffe_budget: dict[int, int] = {}
    start_col = max(1, st.current_assaut_col)
    for col_c in range(start_col, TRACK_LEN + 1):
        rn = st.reve_by_col[col_c - 1]
        if rn > 0 and rn not in st.reve_resolved_this_turn:
            eff_r = st.effective_reve_effect(rn)
            tot_occ = st.reve_total_occupants(rn)
            if eff_r not in ("R5_A_LE_GRAND_CONSEIL", "R3_A_ELLE_FAIT_FACE") and (
                tot_occ >= 2
                or (tot_occ >= 1 and eff_r == "R9_C_BRUME_HAUTES_BRANCHES")
            ):
                col_etouffe_budget[col_c] = 1

    pending: list[tuple[int, int, int]] = []
    for r in cfg.ordered_seats():
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if (
                st.mach_retired[r][mt]
                or st.mach_activated_this_turn[r][mt]
                or st.mach_trapped_anaconda[r][mt] > 0
                or (r, mt) in captives
                or (r, mt) in prisoners
            ):
                continue
            col_c = st.mach_col[r][mt]
            if col_c == 0 and st.etape == 3:
                for sh in range(cfg.n_players):
                    if st.hand_card[sh] == machine_card_code(r, mt) and st.hand_d1[sh] > 0:
                        col_c = st.hand_d1[sh]
                        break
            if col_c >= start_col:
                pending.append((col_c, r, mt))
    pending.sort(key=lambda it: (it[0], cfg.peuple_prio(cfg.peuples[it[1]]), it[2]))

    tctx = _build_threat_ctx(obs)
    used_ground_alt: set[tuple[int, int]] = set()
    used_duel_guard = False
    for col_c, r, mt in pending:
        if col_etouffe_budget.get(col_c, 0) > 0:
            col_etouffe_budget[col_c] -= 1
            continue
        if st.mach_alt[r][mt] > 0:
            continue
        pos = st.mach_pos[r][mt]
        dr = st.dernier_rempart_machine(r) or cfg.p_max
        p_hit, seuil = _landing_and_seuil(obs, r, pos, col_c, mt=mt, tctx=tctx)
        if st.ground_alt[r][p_hit - 1] > 0 and (r, p_hit) not in used_ground_alt:
            used_ground_alt.add((r, p_hit))
            continue
        if (
            st.pieges[r][p_hit - 1] > 0
            or (r in tctx.r8a_mirrors and any(obs.est_boisee(ro, p_hit) and obs.pieges(ro, p_hit) > 0 for ro in tctx.r8a_mirrors[r]))
            or (r in tctx.m2a_rays and obs.insectes(r, p_hit) >= 2)
            or (tctx.m3a_enabled and obs.nid(r, p_hit) == 3)
        ):
            continue
        defs, eff_ins = _effective_cell_defense_obs(obs, r, p_hit, tctx=tctx)
        if defs + eff_ins >= seuil:
            m1c_free = (
                tctx.continus.m1_effect == "M1_C_REMPART_D_ARGILE_ROUGE"
                and r in tctx.continus.m1_rays
            )
            ins_dep = 0 if m1c_free else max(0, seuil - defs)
            val -= 0.18 * ins_dep * tree_pct
            continue
        if (
            not used_duel_guard
            and st.duel_guard_slot is not None
            and r in cfg.frontier_rays(st.duel_guard_slot)
            and st.defenders_on_cell(r, p_hit)
        ):
            used_duel_guard = True
            continue
        sev = _breakthrough_severity(obs, r, p_hit, mt, dr, tctx=tctx)
        val -= 0.72 * sev * tree_pct
    return val


def simulate_turn_to_step5(
    st: CoreState, bot: CoreAgent, *, currently_in_wave1: bool
) -> float:
    if st.etape == 2 and not st.paravents_ouverts:
        waves: tuple[bool, ...] = (True, False) if currently_in_wave1 else (False,)
        run_step2_wave(
            st,
            bot,
            waves=waves,
            skip_w1_already_moved=currently_in_wave1,
            track=False,
        )

    if st.etape <= 3:
        run_step3_constructions(st, bot, track=False)
    if st.etape <= 4:
        run_step4_assaut(st, bot, track=False)
    st.etape = 5
    if st.tour < 7 and not all(st.col_flipped):
        run_accalmie(st, bot, track=False)
    elif (
        st.tour >= 7 or all(st.col_flipped)
    ) and any(
        rn > 0 and st.effective_reve_effect(rn) == "R6_B_ENCORE_UNE_MINUTE"
        for rn in st.reve_by_col
    ):
        run_ultimate_accalmie_t7(st, bot, track=False)
    return evaluate_post_turn_state(st)


@dataclass
class ExpertRolloutCoreAgent(AttentiveCoreAgent):
    """Excellente equipe (B3/B4) avec anticipation honnete d'1 tour sans fuite d'information."""

    n_samples: int = 3
    max_cands: int = 3
    cand_margin: float = 2.4
    _roll_steps: list[int] = field(default_factory=lambda: [0] * 6)

    def _fast_partner(self) -> AttentiveCoreAgent:
        return AttentiveCoreAgent(open_paravents=self.open_paravents)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        if not legal:
            return ("PASSER_IMPASSE",)
        if len(legal) == 1:
            return legal[0]

        scored: list[tuple[float, tuple[Any, ...]]] = []
        for tgt in legal:
            _, sc_1, _ = self._eval_wave(obs, (tgt,), is_wave1=is_wave1)
            scored.append((sc_1, tgt))
        scored.sort(key=lambda it: it[0], reverse=True)

        top_prior = scored[0][0]
        cands = [
            tgt
            for sc_v, tgt in scored[: self.max_cands]
            if (top_prior - sc_v) <= self.cand_margin
        ]
        if len(cands) <= 1:
            return scored[0][1]

        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        self._roll_steps[pid] = (self._roll_steps[pid] + 1) & 0x7FFF
        step_p = self._roll_steps[pid]
        f_bot = self._fast_partner()
        k_eff = 1 if self.open_paravents else self.n_samples
        totals = [0.0] * len(cands)
        for k_i in range(k_eff):
            base_sim = reconstruct_belief_state(obs, step_p * 4 + k_i)
            for c_idx, cand in enumerate(cands):
                sim_c = base_sim.clone(clone_metrics=False)
                place_wave_pawn(
                    sim_c,
                    obs.observer_seat,
                    cand,
                    f_bot,
                    is_wave1=is_wave1,
                    track=False,
                )
                totals[c_idx] += simulate_turn_to_step5(
                    sim_c, f_bot, currently_in_wave1=is_wave1
                )

        prior_map = {tgt: sc_v for sc_v, tgt in scored[: self.max_cands]}
        best_idx, best_val = 0, -1e9
        for c_idx, cand in enumerate(cands):
            v = (totals[c_idx] / float(k_eff)) + 0.45 * prior_map[cand]
            if v > best_val:
                best_val, best_idx = v, c_idx
        return cands[best_idx]

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        f_bot = self._fast_partner()
        k_eff = 1 if self.open_paravents else self.n_samples
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        totals = [0.0, 0.0]
        for k_i in range(k_eff):
            base_sim = reconstruct_belief_state(
                obs, 500 + self._roll_steps[pid] * 2 + k_i
            )
            for d_idx, d in enumerate(dice):
                sim_d = base_sim.clone(clone_metrics=False)
                sim_d.hand_card[obs.observer_seat] = card
                sim_d.hand_d1[obs.observer_seat] = d
                sim_d.hand_d2[obs.observer_seat] = 0
                if obs.cfg.is_95a:
                    other_d = dice[1] if d == dice[0] else dice[0]
                    sim_d._secret_oiseau_discard = other_d
                    any_main = any(
                        sim_d.def_loc[s][i][0] == "MAIN"
                        for s in range(obs.cfg.n_players)
                        for i in (0, 1)
                    )
                    close_silence_and_open_paravents(
                        sim_d, f_bot, end_of_step2=not any_main, track=False
                    )
                    if any_main:
                        run_step2_wave(sim_d, f_bot, waves=(False,), track=False)
                    else:
                        sim_d.etape = 3
                else:
                    sim_d.paravents_ouverts = True
                    sim_d.etape = 3
                totals[d_idx] += simulate_turn_to_step5(
                    sim_d, f_bot, currently_in_wave1=False
                )
        return dice[0] if totals[0] >= totals[1] else dice[1]


def make_agent(kind: str) -> CoreAgent:
    if kind not in AGENT_KINDS:
        raise ValueError(f"Agent inconnu: {kind}")
    if kind == "B0_HASARD":
        return RandomCoreAgent()
    if kind == "B1_MYOPE":
        return MyopicCoreAgent()
    if kind == "B1_5_OCCASIONNEL":
        return OccasionalCoreAgent()
    if kind == "B2_BONNE_MUET":
        return AttentiveCoreAgent()
    if kind == "B3_EXCELLENTE_MUET":
        return ExpertRolloutCoreAgent(open_paravents=False, n_samples=3, max_cands=3)
    if kind == "B4_EXCELLENTE_OUVERT":
        return ExpertRolloutCoreAgent(open_paravents=True, n_samples=1, max_cands=3)
    if kind == "C1_SILO_AVEUGLE":
        return AttentiveCoreAgent(blind_all_paravents=True, silo_wave_snapshot=True)
    if kind == "C2_SILO_PRIVE":
        return AttentiveCoreAgent(blind_all_paravents=False, silo_wave_snapshot=True)
    if kind == "C4_ATTENTIF_OUVERT":
        return AttentiveCoreAgent(open_paravents=True)
    return DoctrineCoreAgent(doctrine=kind)
