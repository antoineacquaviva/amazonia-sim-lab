"""Equipes simulees optimisees et sans fuite d'information pour le Coeur V9 scelle et l'Etape 5."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import engine.tiles as _tiles_mod
from engine import (
    CARD_NONE,
    CARD_PATRON,
    CARD_TILE_G1,
    CARD_TILE_G8,
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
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
    list_legal_wave_targets,
    machine_card_code,
    make_obs,
    own_frontier_slots,
    place_wave_pawn,
    run_accalmie,
    run_step3_constructions,
    run_step4_assaut,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
    verb_alterer,
    verb_avancer,
    verb_demonter,
    verb_enraciner,
    verb_etouffer,
    verb_glisser,
    verb_pieger,
    verb_pondre,
    verb_reculer,
    verb_regenerer,
)
from engine.assises import PEUPLE_TO_ID
from engine.rng import (
    SRC_BOT_TIEBREAK,
    SRC_DICE,
    SRC_MACHINE_SHUFFLE,
    rand_below,
    roll_d6,
    shuffle_deterministic,
)

# AUDIT [DEAD-07 | CODE-MORT | MINEUR] : liste exportée mais lue par personne ; make_agent accepte même tout nom
# commençant par « S ». Piste : en faire la source unique de make_agent et refuser les noms inconnus.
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


# AUDIT [FACT-02 | DUPLICATION | MAJEUR] : détection de M1, M2:A, M3:A, R4:B, R2:B et R8:A réécrite trois à
# quatre fois (moteur, fonctions *_obs, _build_threat_ctx, _build_m1b_only_ctx). Piste : un seul module de
# lecture des effets continus, construit sur un protocole commun à CoreState et PlayerObs.
def _has_active_m1_verrou_obs(obs: PlayerObs, r: int, p: int) -> bool:
    if obs.nid(r, p) != 1:
        return False
    sl1 = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == "M1"), None)
    return (
        sl1 is not None
        and obs.slot_status(sl1) == STATUS_ACTIVE
        and obs.cfg.tile_spec("M1").effect_kind == "M1_A_LE_VERROU_D_ARGILE"
    )


def _active_reve_rays_with_eff_obs(obs: PlayerObs, eff: str) -> set[int]:
    rays: set[int] = set()
    for ci in range(1, TRACK_LEN + 1):
        rn = obs.reve_at(ci)
        if rn > 0 and obs.effective_reve_effect(rn) == eff:
            sl = next(
                (i for i, t in enumerate(obs.cfg.frontier_slots) if t == f"R{rn}"),
                None,
            )
            if sl is not None:
                rays.update(obs.cfg.frontier_rays(sl))
    return rays


def _has_active_reve_eff_obs(obs: PlayerObs, eff: str) -> bool:
    return any(
        (rn := obs.reve_at(ci)) > 0 and obs.effective_reve_effect(rn) == eff
        for ci in range(1, TRACK_LEN + 1)
    )


def _m1_active_info_obs(obs: PlayerObs) -> tuple[int, int, str, int] | None:
    sl1 = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == "M1"), None)
    if sl1 is None or obs.slot_status(sl1) != STATUS_ACTIVE:
        return None
    eff1 = obs.cfg.tile_spec("M1").effect_kind
    if eff1 not in ("M1_B_LA_TOUR_DE_GUET", "M1_C_REMPART_D_ARGILE_ROUGE"):
        return None
    for r in range(obs.cfg.n_players):
        for p in range(1, obs.cfg.p_max + 1):
            if obs.nid(r, p) == 1:
                return r, p, eff1, sl1
    return None


def _is_m1b_neighbor_obs(
    obs: PlayerObs, m1_r: int, m1_p: int, rm: int, p_cur: int
) -> bool:
    if (rm, p_cur) == (m1_r, m1_p):
        return False
    n = obs.cfg.n_players
    if rm == m1_r:
        return p_cur in (
            obs.next_boisee_vers_coeur(m1_r, m1_p),
            obs.next_boisee_vers_bordure(m1_r, m1_p),
        )
    return p_cur == m1_p and rm in ((m1_r - 1) % n, (m1_r + 1) % n)


# AUDIT [DEAD-08 | CODE-MORT | MINEUR] : fonction jamais appelée, comme _is_m2a_fosse_obs et _is_m3a_nid_obs
# juste après : les versions _ctx les ont remplacées. Piste : supprimer les trois.
def _has_r8a_mirror_trap_obs(obs: PlayerObs, rm: int, p_cur: int) -> bool:
    for ci in range(1, TRACK_LEN + 1):
        rn = obs.reve_at(ci)
        if rn > 0 and obs.effective_reve_effect(rn) == "R8_A_LE_REFLET_DES_PIEGES":
            sl = next(
                (i for i, t in enumerate(obs.cfg.frontier_slots) if t == f"R{rn}"),
                None,
            )
            if sl is not None:
                r0, r1 = obs.cfg.frontier_rays(sl)
                if rm in (r0, r1):
                    r_oth = r1 if rm == r0 else r0
                    if obs.est_boisee(r_oth, p_cur) and obs.pieges(r_oth, p_cur) > 0:
                        return True
    return False


def _is_m2a_fosse_obs(obs: PlayerObs, rm: int, p_cur: int) -> bool:
    sl2 = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == "M2"), None)
    return (
        sl2 is not None
        and obs.slot_status(sl2) == STATUS_ACTIVE
        and obs.cfg.tile_spec("M2").effect_kind == "M2_A_LA_FOSSE_GROUILLANTE"
        and rm in obs.cfg.frontier_rays(sl2)
        and obs.insectes(rm, p_cur) >= 2
    )


def _is_m3a_nid_obs(obs: PlayerObs, rm: int, p_cur: int) -> bool:
    return (
        obs.nid(rm, p_cur) == 3
        and obs.cfg.tile_spec("M3").effect_kind == "M3_A_LE_NID_TOMBE"
    )


_NO_TRACK_BUG: tuple[bool, ...] = (False,) * (TRACK_LEN + 1)


class _ThreatCtx:
    __slots__ = (
        "active_tacs",
        "g_rep_sev_bonus",
        "m1_verrou_pos",
        "m1b_defs",
        "m1b_ins",
        "m1b_neighbors",
        "m1b_pos",
        "m2a_rays",
        "m3a_enabled",
        "patron_ray",
        "patron_sev_bonus",
        "r2b_active",
        "r4b_rays",
        "r7a_cols",
        "r8a_partners",
        "track_bug",
    )

    def __init__(self) -> None:
        self.m1_verrou_pos: tuple[int, int] | None = None
        self.m1b_pos: tuple[int, int] | None = None
        self.m1b_defs: int = 0
        self.m1b_ins: int = 0
        self.m1b_neighbors: set[tuple[int, int]] = set()
        self.m2a_rays: tuple[int, ...] = ()
        self.m3a_enabled: bool = False
        self.r7a_cols: list[bool] = [False] * (TRACK_LEN + 1)
        self.r4b_rays: set[int] = set()
        self.r2b_active: bool = False
        self.r8a_partners: dict[int, list[int]] = {}
        self.track_bug: tuple[bool, ...] = _NO_TRACK_BUG
        self.active_tacs: tuple[str, ...] = ()
        self.g_rep_sev_bonus: float = 0.0
        self.patron_ray: int | None = None
        self.patron_sev_bonus: float = 0.0


def _build_threat_ctx(obs: PlayerObs) -> _ThreatCtx:
    ctx = _ThreatCtx()
    frontier_slots = obs.cfg.frontier_slots
    slot_of = {tid: i for i, tid in enumerate(frontier_slots)}

    m1_sl = slot_of.get("M1")
    if m1_sl is not None and obs.slot_status(m1_sl) == STATUS_ACTIVE:
        eff1 = obs.cfg.tile_spec("M1").effect_kind
        if eff1 in ("M1_A_LE_VERROU_D_ARGILE", "M1_B_LA_TOUR_DE_GUET"):
            n_pl = obs.cfg.n_players
            p_max = obs.cfg.p_max
            found_m1: tuple[int, int] | None = None
            for r in range(n_pl):
                for p in range(1, p_max + 1):
                    if obs.nid(r, p) == 1:
                        found_m1 = (r, p)
                        break
                if found_m1 is not None:
                    break
            if found_m1 is not None:
                if eff1 == "M1_A_LE_VERROU_D_ARGILE":
                    ctx.m1_verrou_pos = found_m1
                else:
                    mr, mp = found_m1
                    ctx.m1b_pos = found_m1
                    ctx.m1b_defs = obs.defenders_on_cell_count(mr, mp) + (
                        1 if obs.duel_pos == found_m1 else 0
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
                    ctx.m1b_neighbors.discard(found_m1)

    m2_sl = slot_of.get("M2")
    if (
        m2_sl is not None
        and obs.slot_status(m2_sl) == STATUS_ACTIVE
        and obs.cfg.tile_spec("M2").effect_kind == "M2_A_LA_FOSSE_GROUILLANTE"
    ):
        ctx.m2a_rays = obs.cfg.frontier_rays(m2_sl)

    if "M3" in slot_of and obs.cfg.tile_spec("M3").effect_kind == "M3_A_LE_NID_TOMBE":
        ctx.m3a_enabled = True

    for ci in range(1, TRACK_LEN + 1):
        rn = obs.reve_at(ci)
        if rn <= 0:
            continue
        eff = obs.effective_reve_effect(rn)
        if eff == "R7_A_LA_FORET_A_L_ENVERS":
            ctx.r7a_cols[ci] = True
        elif eff == "R4_B_LA_CHAINE_HUMAINE":
            sl = slot_of.get(f"R{rn}")
            if sl is not None:
                ctx.r4b_rays.update(obs.cfg.frontier_rays(sl))
        elif eff == "R2_B_CARCASSES_ENVOUTEES":
            ctx.r2b_active = True
        elif eff == "R8_A_LE_REFLET_DES_PIEGES":
            sl = slot_of.get(f"R{rn}")
            if sl is not None:
                r0, r1 = obs.cfg.frontier_rays(sl)
                ctx.r8a_partners.setdefault(r0, []).append(r1)
                ctx.r8a_partners.setdefault(r1, []).append(r0)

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
            for sl, tid in enumerate(frontier_slots)
            if SYNERGY_META[tid][1] == p_code and obs.slot_status(sl) == STATUS_ACTIVE
        )
        ctx.patron_sev_bonus = 2.7 + 2.2 * min(1, act_t)
    return ctx


_EMPTY_THREAT_CTX: _ThreatCtx = _ThreatCtx()


def _build_m1b_only_ctx(obs: PlayerObs) -> _ThreatCtx:
    if (
        "I" not in obs.cfg.peuples
        or obs.cfg.tile_spec("M1").effect_kind != "M1_B_LA_TOUR_DE_GUET"
    ):
        return _EMPTY_THREAT_CTX
    sl1 = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == "M1"), None)
    if sl1 is None or obs.slot_status(sl1) != STATUS_ACTIVE:
        return _EMPTY_THREAT_CTX
    n_pl = obs.cfg.n_players
    p_max = obs.cfg.p_max
    for r in range(n_pl):
        for p in range(1, p_max + 1):
            if obs.nid(r, p) == 1:
                ctx = _ThreatCtx()
                ctx.m1b_pos = (r, p)
                ctx.m1b_defs = obs.defenders_on_cell_count(r, p) + (
                    1 if obs.duel_pos == (r, p) else 0
                )
                ctx.m1b_ins = obs.insectes(r, p)
                vc = obs.next_boisee_vers_coeur(r, p)
                if vc is not None:
                    ctx.m1b_neighbors.add((r, vc))
                vb = obs.next_boisee_vers_bordure(r, p)
                if vb is not None:
                    ctx.m1b_neighbors.add((r, vb))
                ctx.m1b_neighbors.add(((r - 1) % n_pl, p))
                ctx.m1b_neighbors.add(((r + 1) % n_pl, p))
                ctx.m1b_neighbors.discard((r, p))
                return ctx
    return _EMPTY_THREAT_CTX


def _has_r8a_mirror_trap_ctx(
    obs: PlayerObs, rm: int, p_cur: int, tctx: _ThreatCtx
) -> bool:
    oths = tctx.r8a_partners.get(rm)
    if not oths:
        return False
    return any(obs.est_boisee(ro, p_cur) and obs.pieges(ro, p_cur) > 0 for ro in oths)


def _is_m2a_fosse_ctx(obs: PlayerObs, rm: int, p_cur: int, tctx: _ThreatCtx) -> bool:
    return rm in tctx.m2a_rays and obs.insectes(rm, p_cur) >= 2


def _effective_cell_defense_obs(
    obs: PlayerObs, rm: int, p_cur: int, tctx: _ThreatCtx | None = None
) -> tuple[int, int]:
    """Retourne (defenses + duel + bonus_continu, insectes_utilisables) incluant M1:B."""
    b_duel = 1 if obs.duel_pos == (rm, p_cur) else 0
    defs = obs.defenders_on_cell_count(rm, p_cur) + b_duel + obs.continuous_defense_bonus(rm, p_cur)
    ins = obs.insectes(rm, p_cur)
    if tctx is not None:
        if tctx.m1b_pos is not None and (rm, p_cur) in tctx.m1b_neighbors:
            defs += tctx.m1b_defs
            ins += tctx.m1b_ins
        return defs, ins
    m1_info = _m1_active_info_obs(obs)
    if (
        m1_info is not None
        and m1_info[2] == "M1_B_LA_TOUR_DE_GUET"
        and _is_m1b_neighbor_obs(obs, m1_info[0], m1_info[1], rm, p_cur)
    ):
        mr, mp = m1_info[0], m1_info[1]
        defs += obs.defenders_on_cell_count(mr, mp) + (1 if obs.duel_pos == (mr, mp) else 0)
        ins += obs.insectes(mr, mp)
    return defs, ins


# AUDIT [FACT-01 | DUPLICATION | MAJEUR] : deuxième écriture de verb_avancer et _reverse_pas2_r7a (la troisième
# est _landing_on_tactic, plus bas). Piste : fusionner avec la fonction du moteur.
def _landing_raw_pos_ctx(
    obs: PlayerObs,
    r: int,
    pos: int,
    tac: str,
    is_r7a: bool,
    mt: int,
    verrou_pos: tuple[int, int] | None,
    r4b_rays: set[int],
    r2b_active: bool,
) -> tuple[int, int]:
    dot = obs.cfg.dotation
    if verrou_pos == (r, pos):
        p_hit = pos
    elif is_r7a:
        steps = 2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
        cur = pos
        for _ in range(steps):
            nxt = obs.next_machine_vers_bordure(r, cur)
            if nxt is None:
                break
            cur = nxt
            if verrou_pos == (r, cur):
                break
        p_hit = cur
    else:
        steps = 2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
        cur = pos
        if steps > 0:
            for _ in range(steps):
                nxt = obs.next_machine_vers_coeur(r, cur)
                if nxt is None:
                    break
                if r in r4b_rays and obs.defenders_on_cell_count(r, nxt) > 0:
                    break
                if r2b_active:
                    blocked_r2b = any(
                        not obs.mach_state(r, om)[1]
                        and obs.mach_state(r, om)[0] == nxt
                        and obs.mach_state(r, om)[2] > 0
                        for om in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                        if om != mt
                    )
                    if blocked_r2b:
                        break
                cur = nxt
                if verrou_pos == (r, cur):
                    break
        p_hit = cur

    if tac == TAC_SUR_PLACE:
        raw_s = dot[p_hit - 1] + 1
    elif tac == TAC_DEVANT:
        raw_s = dot[p_hit - 1]
    else:
        assert tac == TAC_AU_LOIN
        raw_s = max(1, dot[p_hit - 1] - 1)
    return p_hit, raw_s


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
    if tctx is not None:
        is_r7a = col_1_6 > 0 and tctx.r7a_cols[col_1_6]
        p_hit, raw_s = _landing_raw_pos_ctx(
            obs,
            r,
            pos,
            tac,
            is_r7a,
            mt,
            tctx.m1_verrou_pos,
            tctx.r4b_rays,
            tctx.r2b_active,
        )
        teju_d = -1 if (col_1_6 > 0 and tctx.track_bug[col_1_6]) else 0
    else:
        is_r7a = (
            col_1_6 > 0
            and (rn_c := obs.reve_at(col_1_6)) > 0
            and obs.effective_reve_effect(rn_c) == "R7_A_LA_FORET_A_L_ENVERS"
        )
        if _has_active_m1_verrou_obs(obs, r, pos):
            p_hit = pos
        elif is_r7a:
            steps = 2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
            cur = pos
            for _ in range(steps):
                nxt = obs.next_machine_vers_bordure(r, cur)
                if nxt is None:
                    break
                cur = nxt
                if _has_active_m1_verrou_obs(obs, r, cur):
                    break
            p_hit = cur
        else:
            steps = 2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
            cur = pos
            if steps > 0:
                r4b_rays = _active_reve_rays_with_eff_obs(obs, "R4_B_LA_CHAINE_HUMAINE")
                r2b_active = _has_active_reve_eff_obs(obs, "R2_B_CARCASSES_ENVOUTEES")
                for _ in range(steps):
                    nxt = obs.next_machine_vers_coeur(r, cur)
                    if nxt is None:
                        break
                    if r in r4b_rays and obs.defenders_on_cell_count(r, nxt) > 0:
                        break
                    if r2b_active:
                        blocked_r2b = any(
                            not obs.mach_state(r, om)[1]
                            and obs.mach_state(r, om)[0] == nxt
                            and obs.mach_state(r, om)[2] > 0
                            for om in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                            if om != mt
                        )
                        if blocked_r2b:
                            break
                    cur = nxt
                    if _has_active_m1_verrou_obs(obs, r, cur):
                        break
            p_hit = cur

        if tac == TAC_SUR_PLACE:
            raw_s = dot[p_hit - 1] + 1
        elif tac == TAC_DEVANT:
            raw_s = dot[p_hit - 1]
        else:
            assert tac == TAC_AU_LOIN
            raw_s = max(1, dot[p_hit - 1] - 1)
        teju_d = -1 if (col_1_6 > 0 and obs.track_bug_teju(col_1_6) > 0) else 0
    delta = (
        obs.continuous_seuil_delta(col_1_6, r, p_hit, tac) if col_1_6 > 0 else 0
    ) + teju_d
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
        - (1 if tctx.patron_ray is None else 0),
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
                    is_r7a = tctx.r7a_cols[col_c]
                    l_key = (tac, is_r7a)
                    cached_l = land_cache.get(l_key)
                    if cached_l is None:
                        cached_l = _landing_raw_pos_ctx(
                            obs,
                            r,
                            pos,
                            tac,
                            is_r7a,
                            mt,
                            tctx.m1_verrou_pos,
                            tctx.r4b_rays,
                            tctx.r2b_active,
                        )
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
    if step2_cache is not None and cache_key is not None and not tctx.r4b_rays:
        step2_cache[cache_key] = (cell_map, col_pressure)
    return cell_map, col_pressure


def _local_gardien_trigger_bonus(obs: PlayerObs, trig_1_3: int, ray: int) -> float:
    """Valeur locale exacte des Gardiens actifs du bandeau trig_1_3 couvrant le rayon ray."""
    if obs.cfg.nb_animaux <= 0:
        return 0.0
    bon = 0.0
    for g_num in obs.gardiens_on_trig(trig_1_3):
        tid = f"G{g_num}"
        sl = next((i for i, t in enumerate(obs.cfg.frontier_slots) if t == tid), None)
        if sl is None:
            continue
        r0, r1 = obs.cfg.frontier_rays(sl)
        if ray not in (r0, r1):
            continue
        if obs.cfg.tile_spec(tid).effect_kind == "NEUTRE":
            continue
        has_target = any(
            not obs.mach_state(rm, mt)[1]
            and obs.next_boisee_vers_bordure(rm, obs.mach_state(rm, mt)[0]) is not None
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        )
        # AUDIT [BOT-14 | BIAIS-BOT | MINEUR] : valeur unique par Gardien actif, quel que soit son texte, et
        # « cible » définie comme une machine pouvant Reculer : sans objet pour G1:A, G6:A, G7:A, G14:A,
        # G15:A... Piste : table de valeurs par effect_kind, calée par bifurcation.
        bon += 0.95 if has_target else 0.25
    return bon


def _expected_bandeau_cadence(obs: PlayerObs, slot_idx: int, trig_1_3: int) -> float:
    """Estime la cadence locale d'allumage d'un bandeau pour choisir un double declencheur."""
    r0, r1 = obs.cfg.frontier_rays(slot_idx)
    p0, p1 = obs.cfg.peuples[r0], obs.cfg.peuples[r1]
    tid = obs.cfg.frontier_slots[slot_idx]
    gov = SYNERGY_META[tid][1]
    # AUDIT [BUG-08 | BOGUE | MAJEUR] : « 0 or x » : quand le Gouverneur occupe le siège 0, la cadence est lue
    # sur le siège de l'observateur. Faire tourner la même table change le résultat de 129 parties sur 788
    # (jusqu'à 16,7 pt), 0 après correction. 14 des 394 tables sont concernées (siège 0 = M ou R) ; moyenne
    # inchangée. Piste : tester « is None ».
    s_gov = obs.cfg.seat_of(gov) or obs.observer_seat
    crowd_pen = 0.28 * len(obs.gardiens_on_trig(trig_1_3))

    # AUDIT [BOT-05 | BIAIS-BOT | MAJEUR] : cadences inversées : le bot annonce en moyenne 1,99 (Parade), 1,96
    # (Furtivité) et 1,72 (Entraide), alors qu'un Gardien s'active 0,37, 0,43 et 1,10 fois par tour. Il fuit
    # donc le bandeau le plus actif (G3 et G13 sur Parade dans 100 % des cas). Piste : recaler sur les taux
    # observés ; une prime de +1 à Entraide rapporte +0,65 ± 0,54 pt sur fond étalon.
    if trig_1_3 == TRIG_PARADE:
        active_m = sum(
            1
            for rm in (r0, r1)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if not obs.mach_state(rm, mt)[1] and obs.mach_state(rm, mt)[2] == 0
        )
        cad = (
            1.05
            + 0.16 * active_m
            + (0.35 if "M" in (p0, p1) else 0.0)
            + (0.28 if "I" in obs.cfg.peuples else 0.0)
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
        cad = (
            0.55
            + 0.24 * obs.public_infiltrations_count()
            + (0.65 if "R" in obs.cfg.peuples else 0.0)
            + (0.25 if "R" in (p0, p1) else 0.0)
            + (0.45 if "E" in obs.cfg.peuples else 0.0)
            + 0.25 * (alt_here + traps_here)
        )
        return cad - crowd_pen

    unbuilt_gov = sum(
        1
        for sl in own_frontier_slots(s_gov, obs.cfg.n_players)
        if obs.slot_status(sl) == STATUS_A_CONSTRUIRE
    )
    act_reves = sum(1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0)
    time_mult = 1.0 if obs.tour <= 3 else (0.8 if obs.tour == 4 else 0.55)
    cad = time_mult * (
        0.45
        + 0.30 * unbuilt_gov
        + 0.34 * act_reves
        + (0.35 if gov == "O" else 0.0)
        + (0.22 if obs.cfg.nb_oniriques >= 1 else 0.0)
    )
    return cad - crowd_pen


def _free_glide_reach(obs: PlayerObs, start_col: int, steps: int) -> int:
    """Retourne la case atteinte (0 = Repousse) par un Reve glissant de steps crans depuis start_col."""
    cur = start_col
    for _ in range(steps):
        if cur <= 0:
            return 0
        if cur == 1:
            return 0
        if obs.reve_at(cur - 1) == 0:
            cur -= 1
        else:
            break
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
    hit_probs: list[tuple[float, float]] = []
    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        pos, ret, alt_cnt, _cp, _bx = obs.mach_state(r, mt)
        if ret or alt_cnt >= 2:
            continue
        act_mult = 0.28 if alt_cnt == 1 else 1.0
        cols_hitting = sum(
            1
            for ci, tac in enumerate(next_tacs, 1)
            if _landing_on_tactic(obs, r, pos, tac, ci, tctx=tctx)[0] == p
        )
        if cols_hitting > 0:
            p_m = draw_p * act_mult * (cols_hitting / 6.0)
            recul_b = 0.9 + 0.5 * _local_gardien_trigger_bonus(obs, TRIG_FURTIVITE, r)
            if obs.next_boisee_vers_bordure(r, p) is None:
                recul_b = 0.2
            sev = _breakthrough_severity(obs, r, p, mt, dr, tctx=tctx)
            hit_probs.append((p_m, 0.55 * sev + recul_b))

    if not hit_probs:
        return 0.0
    if traps_here_before == 0:
        if len(hit_probs) == 1:
            return hit_probs[0][0] * hit_probs[0][1]
        p0, v0 = hit_probs[0]
        p1, v1 = hit_probs[1]
        return p0 * v0 + (1.0 - p0) * p1 * v1
    if traps_here_before == 1 and len(hit_probs) == 2:
        p0, v0 = hit_probs[0]
        p1, v1 = hit_probs[1]
        return (p0 * p1) * min(v0, v1)
    return -1.5


# AUDIT [DEAD-08 | CODE-MORT | MINEUR] : jamais exécutée : choose_tile_effect traite les options étalon avant
# d'arriver à la branche is_etalon. Piste : supprimer la fonction, la branche et les imports de verbes devenus
# inutiles.
def _apply_standard_tile_option(
    st: CoreState, bot: CoreAgent, opt: tuple[Any, ...]
) -> bool:
    """Applique une option atomique standard sur un clone pour evaluation universelle Etape 5."""
    kind = opt[0]
    if kind == "PASSER":
        return True
    if kind == "RECULER" and len(opt) >= 3:
        verb_reculer(st, bot, int(opt[1]), int(opt[2]), from_gardien=True, track=False)
        return True
    if kind == "AVANCER" and len(opt) >= 4:
        verb_avancer(st, int(opt[1]), int(opt[2]), int(opt[3]), track=False)
        return True
    if kind == "ETOUFFER" and len(opt) >= 3:
        verb_etouffer(st, int(opt[1]), int(opt[2]), track=False)
        return True
    if kind == "ALTERER" and len(opt) >= 3:
        verb_alterer(st, int(opt[1]), int(opt[2]), track=False)
        return True
    if kind == "GLISSER" and len(opt) >= 2:
        verb_glisser(st, int(opt[1]), track=False)
        return True
    if kind == "PONDRE" and len(opt) >= 3:
        k = int(opt[3]) if len(opt) >= 4 else 1
        verb_pondre(st, int(opt[1]), int(opt[2]), k, track=False)
        return True
    if kind == "REGENERER" and len(opt) >= 3:
        k = int(opt[3]) if len(opt) >= 4 else 1
        verb_regenerer(st, int(opt[1]), int(opt[2]), k, track=False)
        return True
    if kind == "PIEGER" and len(opt) >= 3:
        verb_pieger(st, int(opt[1]), int(opt[2]), track=False)
        return True
    if kind == "ENRACINER" and len(opt) >= 2:
        verb_enraciner(st, int(opt[1]), track=False)
        return True
    if kind == "DEMONTER" and len(opt) >= 2:
        verb_demonter(st, int(opt[1]), track=False)
        return True
    return False


@dataclass
class _LookaheadSubAgent:
    """Sous-agent deterministe O(1) et sans recursion pour simuler les sous-choix d'options."""

    open_paravents: bool = True
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False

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

    # AUDIT [BOT-08 | BIAIS-BOT | MAJEUR] : le sous-agent prend la première option (ou la première après
    # PASSER) : tout effet à deux étages est évalué sur un coup arbitraire. Profils touchés : G3:C, G11:A, R9:A,
    # R2:A, R5:B. Piste : déléguer au choix glouton à un niveau (evaluate_mid_turn_state), avec profondeur
    # bornée à 1.
    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = (obs, tile_id, window)
        if len(options) >= 2 and options[0][0] == "PASSER":
            return options[1]
        return options[0] if options else ("PASSER",)

    def choose_gardien_effect(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = (obs, tile_id)
        if len(options) >= 2 and options[0][0] == "PASSER":
            return options[1]
        return options[0] if options else ("PASSER",)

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


_LOOKAHEAD_SUBAGENT = _LookaheadSubAgent()


@dataclass
class AttentiveCoreAgent:
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salts: list[int] = field(default_factory=lambda: [0] * 6)

    # AUDIT [PERF-03 | PERFORMANCE | MAJEUR] : un tirage 64 bits par option évaluée : 8 % du temps de B2. Le
    # départage ne sert qu'aux égalités. Piste : ne tirer qu'en cas d'égalité stricte.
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
            return obs.cfg.nb_animaux >= 1 and any(
                len(obs.gardiens_on_trig(t)) < 2 for t in obs.cfg.allowed_triggers(tid)
            )
        if fam == FAMILLE_REVE:
            if obs.cfg.nb_oniriques <= 0 or obs.reve_at(TRACK_LEN) != 0:
                return False
            my_gov_p = obs.cfg.peuple_prio(SYNERGY_META[tid][1])
            for sl2, tid2 in enumerate(obs.cfg.frontier_slots):
                if (
                    sl2 != sl
                    and SYNERGY_META[tid2][0] == FAMILLE_REVE
                    and len(obs.defenders_on_frontier(sl2)) >= 2
                    and obs.cfg.peuple_prio(SYNERGY_META[tid2][1]) <= my_gov_p
                ):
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
        if not strikes:
            base = 0.35 + (0.25 if obs.tour <= 5 else 0.15)
            if "R" in obs.cfg.peuples and obs.tour <= 6:
                dr = obs.dernier_rempart(r)
                if p == dr and any(
                    not obs.mach_state(r, mt)[1] and obs.mach_state(r, mt)[0] == p
                    for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                ):
                    base += 0.45
            return base + 0.05 * p + self._p_bonus(obs.cfg, obs.cfg.peuples[r])

        if parade_b_cache is not None:
            local_parade_b = parade_b_cache.get(r)
            if local_parade_b is None:
                local_parade_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, r)
                parade_b_cache[r] = local_parade_b
        else:
            local_parade_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, r)
        jaguar_guard = (
            obs.duel_guard_slot is not None
            and r in obs.cfg.frontier_rays(obs.duel_guard_slot)
            and obs.defenders_on_cell_count(r, p) == 0
        )
        gain = 0.0
        for st_e in strikes:
            val = st_e.severity + local_parade_b
            if cur_f >= st_e.seuil:
                gain += st_e.prob * (
                    0.85 if (defs_here < st_e.seuil) else 0.12
                )
            elif cur_f + bring >= st_e.seuil:
                gain += st_e.prob * val
            elif jaguar_guard:
                gain += st_e.prob * (st_e.severity + 0.4)
            elif (is_wave1 or other_main >= 1) and (cur_f + bring + 1 >= st_e.seuil):
                gain += 0.56 * st_e.prob * val
            else:
                gain -= 0.25 * st_e.prob
        return max(0.05, gain) + self._p_bonus(obs.cfg, obs.cfg.peuples[r])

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
        if not self._frontier_can_enter(obs, sl):
            return -12.0
        tid = obs.cfg.frontier_slots[sl]
        fam, gov, _num = SYNERGY_META[tid]
        # AUDIT [BOT-12 | BIAIS-BOT | MINEUR] : G5:A : valeur fixe de 3,85 sans regarder si l'Iguane a une
        # chance de s'activer ; le pion est perdu pour le tour sinon. Profil sur-joué (-1,2 ± 0,6 pt). Piste :
        # probabilité d'activation du bandeau x gain d'une parcelle défendue.
        if obs.is_active_perchoir_slot(sl):
            r0, r1 = obs.cfg.frontier_rays(sl)
            machs = sum(
                1
                for rm in (r0, r1)
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if not obs.mach_state(rm, mt)[1]
            )
            return 3.85 + 0.18 * machs + self._p_bonus(obs.cfg, gov)
        defs_f = obs.defenders_on_frontier(sl)
        motif_b = 0.18 if obs.cfg.tile_spec(tid).repousse_motif in ("[2]", "[1+1]") else 0.08
        has_eff = obs.cfg.tile_spec(tid).effect_kind != "NEUTRE"

        # AUDIT [BOT-04 | BIAIS-BOT | MAJEUR] : la valeur de construction dépend de la famille et du tour,
        # jamais du profil : les textes d'une même tuile sont bâtis au même tour (G4 : T2,70 trois fois). Le
        # bonus « témoin debout » est toujours vrai à l'Étape 2. Les tuiles tardives (R1 T4,65, R7 T5,55, R9
        # T6,14) paraissent donc neutres. Piste : ajouter une valeur par effect_kind x tours restants.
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

        early_b = 0.55 if obs.tour <= 3 else (0.15 if obs.tour <= 5 else -0.6)
        if len(defs_f) == 1:
            p_other = defs_f[0][0]
            is_distinct = p_other != obs.observer_seat
            entraide_b = 0.0
            if is_distinct:
                for g_num in obs.gardiens_on_trig(TRIG_ENTRAIDE):
                    g_gov = SYNERGY_META[f"G{g_num}"][1]
                    if g_gov in (
                        obs.cfg.peuples[obs.observer_seat],
                        obs.cfg.peuples[p_other],
                    ):
                        entraide_b += 0.55
            dist_b = (0.75 + entraide_b) if is_distinct else 0.15
            return (
                2.1 + fam_v + early_b + dist_b + motif_b + self._p_bonus(obs.cfg, gov)
            )

        # AUDIT [BOT-06 | BIAIS-BOT | MAJEUR] : freins propres aux 3 joueurs : une seule frontière ouverte par
        # vague et aucune en vague 2. Les retirer ne coûte rien (+0,5 ± 0,8 pt), rend 1,4 tuile de plus aux
        # Tours 1 à 3 (3,5 -> 4,9) et porte le twist vécu à temps de 25 à 33 % des tables à 3 joueurs (52 % avec
        # BOT-01, 02, 05 et 07). Piste : supprimer ces gardes.
        if not is_wave1:
            if (
                other_main < 2
                or half_front > 0
                or (obs.cfg.n_players == 3 and not obs.paravents_ouverts)
            ):
                return -5.0
        elif obs.cfg.n_players == 3:
            infs = obs.public_infiltrations_count()
            if half_front >= 1 or infs >= 2 or (infs >= 1 and own_fire >= 5.2):
                return -5.0
            r0, r1 = obs.cfg.frontier_rays(sl)
            partners = {r0, r1}
            so = obs.cfg.seat_of("O")
            if so is not None:
                partners.add(so)
            partners.discard(obs.observer_seat)
            if not any(
                obs.def_public_loc(sp, di)[0] == "MAIN"
                for sp in partners
                for di in (0, 1)
            ):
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

        if eff_r.startswith(
            ("R1_", "R2_", "R3_", "R4_", "R5_", "R6_", "R7_", "R8_", "R9_", "R10_")
        ):
            tamb_already = obs.tambour_reve == r_num
            can_bring_tamb = peuple == "H" and obs.tambour_reve == 0
            tamb_b = 0.95 if can_bring_tamb else 0.0
            if eff_r == "R1_A_LA_TRANSE" and can_bring_tamb:
                n_act_rev = sum(
                    1 for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0
                )
                tamb_b += 0.95 * max(0, n_act_rev - 1)
            if eff_r == "R3_A_ELLE_FAIT_FACE":
                duel_b = (
                    1.35 if (peuple == "M" and not obs.has_duel_deployed()) else 0.0
                )
                base_r3 = 2.6 + 1.15 * press + duel_b + tamb_b
                if tot_occ == 0 and is_wave1 and not obs.paravents_ouverts:
                    base_r3 += 0.25
                return base_r3 + self._p_bonus(obs.cfg, gov)
            # AUDIT [BOT-11 | BIAIS-BOT | MINEUR] : R5:A attire les pions (jusqu'à 2,8 + 1,65 + 0,55 par
            # Gardien) alors qu'il n'Étouffe jamais et ne glisse que d'une case par Défenseur : -3,6 pt face à
            # l'étalon, -5,8 pt si on le bâtit plus tôt. Piste : compter le Glissement réel par pion ajouté et
            # retirer la prime fixe.
            if eff_r == "R5_A_LE_GRAND_CONSEIL":
                extra_s = len(set(obs.reve_all_occupant_seats(r_num)))
                if tot_occ == 0:
                    return 3.3 + tamb_b + 0.45 * (7 - col_c) + self._p_bonus(obs.cfg, gov)
                ent_r5 = 0.0
                if extra_s >= 1:
                    ent_r5 = 1.65 + 0.55 * sum(
                        1 for _g in obs.gardiens_on_trig(TRIG_ENTRAIDE)
                    )
                return 2.8 + ent_r5 + tamb_b + self._p_bonus(obs.cfg, gov)
            if eff_r == "R4_A_L_ALERTE_PUBLIQUE" and tot_occ == 0 and is_wave1 and not obs.paravents_ouverts:
                extra_alert = 2.45
            else:
                extra_alert = 0.0
            if eff_r == "R9_C_BRUME_HAUTES_BRANCHES" and tot_occ == 0:
                alt_b = 1.15 if (peuple in ("E", "O") and obs.alt_reserve > 0) else 0.0
                brume_v = 3.2 + 1.05 * press + alt_b + tamb_b
                return brume_v + self._p_bonus(obs.cfg, gov)

            # AUDIT [BOT-10 | BIAIS-BOT | MAJEUR] : horizon de Glissement incomplet : R8:B compte +1 pas au lieu
            # de +2, R2:C (Tambour x2 avec saut), R10:A et M5:B sont ignorés, et _free_glide_reach ne sait pas
            # sauter. Une sortie gagnante (score 24) peut donc être manquée. Piste : simuler le Glissement sur
            # un clone avec les verbes du moteur.
            steps_1p = (
                1
                + (1 if eff_r == "R8_B_SOMNOLENCE_EAUX_STAGNANTES" and obs.patron_ray is not None else 0)
                + (1 if (tamb_already or can_bring_tamb) and eff_r != "R1_A_LA_TRANSE" else 0)
            )
            dst_1p = _free_glide_reach(obs, col_c, steps_1p)
            r_som = obs.effective_sommeil_reves_count()
            wins_som = (
                not obs.post_early_victory
                and obs.tour <= 6
                and obs.cfg.nb_oniriques >= 1
                and dst_1p == 0
                and (r_som + 1) >= (obs.cfg.nb_oniriques + 1)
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
                    0.65 if (obs.cfg.nb_oniriques >= 1 and r_som >= 1) else 0.25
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

            existing_steps_1p = (
                1
                + (
                    1
                    if eff_r == "R8_B_SOMNOLENCE_EAUX_STAGNANTES"
                    and obs.patron_ray is not None
                    else 0
                )
                + (1 if tamb_already and eff_r != "R1_A_LA_TRANSE" else 0)
            )
            existing_1p_dst = _free_glide_reach(obs, col_c, existing_steps_1p)
            steps_if_etouf = (
                1 if eff_r == "R7_C_SILLAGE_MACHINES_ENVOUTEES" else 0
            ) + (1 if (tamb_already or can_bring_tamb) and eff_r != "R1_A_LA_TRANSE" else 0)
            dst_etouf = _free_glide_reach(obs, col_c, steps_if_etouf)
            existing_wins_sommeil = (
                not obs.post_early_victory
                and obs.tour <= 6
                and obs.cfg.nb_oniriques >= 1
                and existing_1p_dst == 0
                and (r_som + 1) >= (obs.cfg.nb_oniriques + 1)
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

        tamb_already = obs.tambour_reve == r_num
        can_bring_tamb = peuple == "H" and obs.tambour_reve == 0
        tamb_b = 0.95 if can_bring_tamb else 0.0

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
            and obs.cfg.nb_oniriques >= 1
            and dst_1p == 0
            and (r_rep + 1) >= (obs.cfg.nb_oniriques + 1)
        )

        if len(defs_r) == 0:
            if wins_sommeil:
                return 24.0 + tamb_b + self._p_bonus(obs.cfg, gov)
            roots_b = 2.1 if dst_1p == 0 else (7 - dst_1p) * 0.32
            som_prog = 0.65 if (obs.cfg.nb_oniriques >= 1 and r_rep >= 1) else 0.25
            etouf = (
                0.42 * press
                if (press >= 2.2 and (is_wave1 or other_main >= 1))
                else 0.0
            )
            return (
                3.15 + roots_b + som_prog + tamb_b + etouf + self._p_bonus(obs.cfg, gov)
            )

        # Le Reve porte deja 1 Defenseur : attention a ne pas bloquer une sortie gagnante en Repousse !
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
            and obs.cfg.nb_oniriques >= 1
            and existing_1p_dst == 0
            and (r_rep + 1) >= (obs.cfg.nb_oniriques + 1)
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
            sc += self._jitter(obs)
            if sc > best_sc:
                best_sc, best_t, comp = sc, tgt, is_c
        return best_t, best_sc, comp

    # AUDIT [PERF-02 | PERFORMANCE | MAJEUR] : refait _eval_wave en entier pour estimer une urgence, puis
    # choose_wave_target recommence. Le gain de coordination vient de la lecture des pions déjà posés, pas de
    # cet ordre. Piste : renvoyer (2, 0.5), ou mémoriser l'évaluation pour la réutiliser au choix.
    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        seat, n = obs.observer_seat, obs.cfg.n_players
        c, _d1, _d2 = obs.hand_of(seat)
        has_info = False
        if c is not None and 1 <= c <= 12:
            rm, _mt = unpack_machine_card(c)
            has_info = (not is_wave1) or (rm == seat)
        elif c is not None and is_saboteur_card(c):
            has_info = True

        probe: list[tuple[Any, ...]] = [
            ("FORET", seat, p)
            for p in range(1, obs.cfg.p_max + 1)
            if obs.est_boisee(seat, p)
        ]
        raw_slots = tuple(range(2 * n)) if not is_wave1 else own_frontier_slots(seat, n)
        for sl in sorted(raw_slots, key=lambda sl_i: obs.cfg.frontier_slots[sl_i]):
            if (
                obs.slot_status(sl) == STATUS_A_CONSTRUIRE
                and len(obs.defenders_on_frontier(sl)) < 2
            ) or (
                obs.is_active_perchoir_slot(sl)
                and len(obs.defenders_on_frontier(sl)) < 1
            ):
                probe.append(("FRONTIERE", sl))
        for rn in sorted(
            obs.reve_at(ci) for ci in range(1, TRACK_LEN + 1) if obs.reve_at(ci) > 0
        ):
            if obs.reve_can_accept_peuple(rn, obs.cfg.peuples[seat]):
                probe.append(("REVE", rn))
        if not probe:
            return (3, 0.1)
        best_t, best_sc, completes = self._eval_wave(
            obs, tuple(probe), is_wave1=is_wave1
        )
        if completes:
            return (2, max(0.1, best_sc))
        if has_info or (best_t[0] in ("FRONTIERE", "REVE") and best_sc >= 3.8):
            return (1, max(0.1, best_sc))
        return (2, best_sc) if best_sc >= 4.2 else (3, max(0.05, best_sc))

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
        _ = (obs, r_num)
        return True

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        s0, s1 = pairs[0]
        t0, t1 = obs.cfg.frontier_slots[s0], obs.cfg.frontier_slots[s1]
        f0, f1 = SYNERGY_META[t0][0], SYNERGY_META[t1][0]
        if f1 == FAMILLE_GARDIEN and f0 != FAMILLE_GARDIEN:
            return pairs[1]
        if (
            f0 == FAMILLE_GARDIEN
            and f1 == FAMILLE_GARDIEN
            and TRIG_ENTRAIDE in obs.cfg.allowed_triggers(t1)
            and TRIG_ENTRAIDE not in obs.cfg.allowed_triggers(t0)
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
        _ = slot_idx
        cell_map, _cp = _collect_board_threats(obs)
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            dr = obs.dernier_rempart(r)
            vital = obs.arbres(r, p) + obs.souches(r, p)
            risk = sum(st_e.prob * st_e.severity for st_e in cell_map.get((r, p), []))
            # AUDIT [BOT-07 | BIAIS-BOT | MAJEUR] : signe inversé : le Nid fuit les machines, alors que son
            # Éclosion défend autour de lui et que M3:A ou M1:A exigent qu'une machine s'y arrête. Viser la
            # parcelle menacée rapporte +0,7 ± 0,2 pt en moyenne sur les 5 Nids étalons et +1,4 ± 0,3 pt pour
            # M3:A. Piste : +0.9 * risk, bonus si une machine est à 0 ou 1 parcelle, plus de malus Dernier
            # Rempart.
            sc = (
                1.2 * vital
                - 0.9 * risk
                + (-1.8 if p == dr else 0.0)
                + self._p_bonus(obs.cfg, obs.cfg.peuples[r])
            )
            if sc > best_sc:
                best_sc, best_c = sc, (r, p)
        return best_c

    def choose_gardien_effect(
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

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        if all(o[0] in ("PASSER", "RECULER") for o in options):
            return self.choose_gardien_effect(obs, tile_id, options)
        if window == "NID_ECLOSION" and all(
            o[0] == "PONDRE" and len(o) == 3 for o in options
        ):
            cells = tuple((int(o[1]), int(o[2])) for o in options)
            rc, pc = self.choose_eclosion_cell(obs, int(tile_id[1:]), cells)
            return ("PONDRE", rc, pc)
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        # AUDIT [BOT-09 | BIAIS-BOT | MAJEUR] : une seule croyance tirée au sort, puis départage par bruit :
        # 90 % et plus des décisions de G15:A, G6:A, R2:A, G3:B, G9:B, M4:A, G5:A, R3:B, G4:B, M2:B, G4:C,
        # G15:B, G11:B et G3:A ont au moins deux options à égalité parfaite. Piste : 4 à 8 croyances, et un
        # évaluateur qui distingue les cibles (BOT-01 à BOT-03).
        base_sim = reconstruct_belief_state(obs, 700 + (self._salts[pid] & 0x3F))
        eff_kind = obs.cfg.tile_spec(tile_id).effect_kind
        is_etalon = eff_kind == "ETALON"
        best_opt, best_val = options[0], -1e9
        for opt in options:
            sim_o = base_sim.clone()
            # AUDIT [DEAD-08 | CODE-MORT | MINEUR] : branche jamais prise (voir _apply_standard_tile_option).
            if is_etalon:
                ok = _apply_standard_tile_option(sim_o, self, opt)
                score_fn = evaluate_post_turn_state
            else:
                ok = apply_tile_option(sim_o, _LOOKAHEAD_SUBAGENT, opt, track=False)
                score_fn = evaluate_mid_turn_state
            if ok:
                v = score_fn(sim_o) + self._jitter(obs)
                if v > best_val:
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
        # AUDIT [BOT-16 | BIAIS-BOT | MINEUR] : G4:A : le dé écarté part sur la Harpie, mais sa valeur n'entre
        # pas dans le choix. Piste : ajouter l'intérêt du dé écarté quand G4:A est actif.
        rm, mt = unpack_machine_card(card)
        pos, ret, alt_cnt, _cp, _bx = obs.mach_state(rm, mt)
        if ret or alt_cnt > 0:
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
            for (ry, py), lst in cell_map_oth.items():
                for e in lst:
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
            r_stops = r_here > 0 and (
                obs.reve_total_occupants(r_here) >= 2
                or r_eff_here == "R9_C_BRUME_HAUTES_BRANCHES"
            ) and r_eff_here not in ("R5_A_LE_GRAND_CONSEIL", "R3_A_ELLE_FAIT_FACE")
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
                ins_used = max(0, seuil - defs)
                rem_ins = ins - ins_used
                oth_loss = sum(
                    e.prob * e.severity for e in same_cell_oth if rem_ins < e.seuil
                )
                par_b = _local_gardien_trigger_bonus(obs, TRIG_PARADE, rm)
                safety = 8.0 + par_b - 0.7 * ins_used - oth_loss
            else:
                safety = -our_sev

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
            furt_b = _local_gardien_trigger_bonus(obs, TRIG_FURTIVITE, rm)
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
        best_c, best_sc = cells[0], -1e9
        for r, p in cells:
            ins = obs.insectes(r, p)
            near = 0.0
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, ret, alt_cnt, col_m, _bx = obs.mach_state(r, mt)
                if ret or alt_cnt > 0:
                    continue
                if col_m > 0:
                    if _landing_and_seuil(obs, r, pos, col_m)[0] == p:
                        near += 3.5
                elif pos in (p, p - 1):
                    near += 1.6
            # AUDIT [BOT-15 | BIAIS-BOT | MINEUR] : empiler est toujours puni (-1,1 par Insecte), alors que M2:A
            # exige 2 Insectes réunis et que M1:C ne les dépense pas. La correction locale testée sur M2:A ne
            # change rien (+0,01 ± 0,08) : à reprendre après BOT-07.
            sc = near + 0.35 * p - 1.1 * ins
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
                p_hit, seuil = _landing_and_seuil(obs, rm, pos, col_1_6)
                force = (
                    obs.defenders_on_cell_count(rm, p_hit)
                    + (1 if obs.duel_pos == (rm, p_hit) else 0)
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
        best_sl, best_loss = slots[0], 1e9
        for sl in slots:
            tid = obs.cfg.frontier_slots[sl]
            fam, _gov, num = SYNERGY_META[tid]
            if fam == FAMILLE_REVE:
                loss = float(7 - (obs.reve_col(num) or 6)) * 1.4
            elif fam == FAMILLE_CROISSANCE:
                loss = 4.5 if obs.essaim_reserve > 0 else 2.2
            else:
                # AUDIT [BOT-13 | BIAIS-BOT | MINEUR] : la sanction du Patron ignore ce que le Gardien porte :
                # Souches à l'abri de G7:A, jeton prisonnier de G2:A, Duel armé de G1:A. Piste : différence
                # d'evaluate_post_turn_state avant et après le Démontage.
                loss = 3.6 if obs.cfg.tile_spec(tid).effect_kind != "NEUTRE" else 2.0
            if loss < best_loss:
                best_loss, best_sl = loss, sl
        return best_sl

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        g_rep, _r_rep, _n_rep = obs.count_rooted_by_family()
        best_opt, best_sc = options[0], 0.25

        for opt in options:
            act = opt[0]
            sc = 0.0
            if act == "PASSER":
                sc = 0.25
            elif act == "ENRACINER_T7":
                sl_t = int(opt[1])
                tid_t = obs.cfg.frontier_slots[sl_t]
                eff_t = obs.cfg.tile_spec(tid_t).effect_kind
                r_o, r_v = obs.cfg.frontier_rays(sl_t)
                quotas = [0] * obs.cfg.n_players
                for sl_e, tid_e in enumerate(obs.cfg.frontier_slots):
                    if obs.slot_status(sl_e) == STATUS_REPOUSSE:
                        ro_e, rv_e = obs.cfg.frontier_rays(sl_e)
                        m_e = obs.cfg.tile_spec(tid_e).repousse_motif
                        quotas[ro_e] += 2 if m_e == "[2]" else 1
                        if m_e == "[1+1]":
                            quotas[rv_e] += 1
                s_tot_o = sum(obs.souches(r_o, px) for px in range(1, obs.cfg.p_max + 1))
                s_tot_v = sum(obs.souches(r_v, px) for px in range(1, obs.cfg.p_max + 1))
                rem_o = max(0, s_tot_o - quotas[r_o])
                rem_v = max(0, s_tot_v - quotas[r_v])
                m_t = obs.cfg.tile_spec(tid_t).repousse_motif
                q_o = 2 if m_t == "[2]" else 1
                q_v = 1 if m_t == "[1+1]" else 0
                extra_t = min(q_o, rem_o) + min(q_v, rem_v)
                # AUDIT [DEAD-08 | CODE-MORT | MINEUR] : inatteignable : l'ultime Accalmie n'existe qu'avec
                # R6:B, donc R6:A ne peut pas être en jeu. Piste : supprimer.
                if eff_t == "R6_A_LES_PETITES_MAINS":
                    extra_t += sum(
                        min(obs.insectes(rx, px), obs.souches(rx, px))
                        for rx in range(obs.cfg.n_players)
                        for px in range(1, obs.cfg.p_max + 1)
                    )
                sc = (
                    (
                        2.0
                        + 3.0 * extra_t
                        + self._p_bonus(obs.cfg, SYNERGY_META[tid_t][1])
                    )
                    if extra_t > 0
                    else -0.5
                )
            elif act == "ENRACINER_GARDIEN":
                sl_g = int(opt[1])
                tid_g = obs.cfg.frontier_slots[sl_g]
                g_num = SYNERGY_META[tid_g][2]
                eff_g = obs.cfg.tile_spec(tid_g).effect_kind
                has_eff = eff_g != "NEUTRE"
                arrows = (
                    2
                    if obs.cfg.tile_spec(tid_g).repousse_motif in ("[2]", "[1+1]")
                    else 1
                )
                keep_protect = (
                    (tid_g == "G1" and obs.duel_on_jaguar)
                    or (tid_g == "G2" and sl_g in obs.caiman_prisoner_by_slot())
                    or (tid_g == "G10" and obs.matamata_pos is not None)
                )
                if (
                    not obs.post_early_victory
                    and obs.cfg.nb_animaux >= 1
                    and not obs.temoin_eveil_couche
                    and (g_rep + 1) >= (obs.cfg.nb_animaux + 1)
                ):
                    sc = 50.0
                elif eff_g == "G12_B_L_OEIL_ENTROUVERT" and obs.tour >= 3:
                    sc = 4.9 + 0.3 * arrows
                elif keep_protect:
                    sc = -1.5 if obs.tour < 6 else 1.2
                # AUDIT [BOT-03 | BIAIS-BOT | MAJEUR] : réflexe d'horloge : 5,3 dès le Tour 5 (et 3,7 au Tour 4)
                # écrase toute autre action, sans lire la valeur restante du pouvoir. Dès T4, les bots
                # Enracinent dans 93 à 100 % des cas possibles. Or les deux choix se valent en moyenne (écart de
                # -0,14 à +0,15 pt) et le meilleur dépend du plateau (écart-type 0,9 à 1,1 pt sur les profils).
                # Piste : Enraciner si flèches utiles > valeur du pouvoir x tours restants, avec valeur par
                # profil (à garder surtout : G10:A, G14:C et G7:A).
                elif not has_eff or obs.tour >= 5:
                    sc = 5.3 + 0.3 * arrows
                elif obs.tour == 4:
                    bandeau = obs.gardien_bandeau_of(g_num) or 1
                    cad = _expected_bandeau_cadence(obs, sl_g, bandeau)
                    if (
                        obs.active_gardiens_count() >= 2
                        or cad < 0.85
                        or not obs.temoin_eveil_couche
                    ):
                        sc = 3.7 + 0.3 * arrows - 0.35 * cad
                    else:
                        sc = 1.4
                else:
                    sc = (
                        1.8
                        if (
                            not obs.temoin_eveil_couche
                            and (g_rep + 2) >= (obs.cfg.nb_animaux + 1)
                        )
                        else 0.1
                    )
            elif act == "ENRACINER_NID":
                sl_n = int(opt[1])
                tid_n = obs.cfg.frontier_slots[sl_n]
                eff_n = obs.cfg.tile_spec(tid_n).effect_kind
                arrows_n = (
                    2
                    if obs.cfg.tile_spec(tid_n).repousse_motif in ("[2]", "[1+1]")
                    else 1
                )
                if eff_n == "M4_B_MIEL_DES_SONGES_PROFONDS":
                    tot_ins = sum(
                        obs.insectes(rx, px)
                        for rx in range(obs.cfg.n_players)
                        for px in range(1, obs.cfg.p_max + 1)
                    )
                    if (
                        not obs.post_early_victory
                        and obs.cfg.nb_oniriques >= 1
                        and tot_ins >= 3
                        and (obs.effective_sommeil_reves_count() + 1)
                        >= (obs.cfg.nb_oniriques + 1)
                    ):
                        sc = 50.0
                    elif obs.cfg.nb_oniriques >= 1 and tot_ins >= 3:
                        sc = 6.2 + 0.5 * arrows_n
                    elif obs.tour >= 6 or obs.essaim_reserve == 0:
                        sc = 4.8 + 0.5 * arrows_n
                    else:
                        sc = 0.2
                # AUDIT [BOT-03 | BIAIS-BOT | MAJEUR] : même horloge pour les Nids, déclenchée en plus par une
                # réserve vide : M1:A, M1:B, M1:C et M2:A, dont l'effet continu ne dépense aucun Insecte, sont
                # Enracinés sans que cet effet soit regardé. Coût moyen non mesurable, mais le choix disparaît.
                # Piste : ne lire la réserve que pour les Nids d'Éclosion.
                elif obs.tour >= 6 or obs.essaim_reserve == 0:
                    sc = 4.8 + 0.5 * arrows_n
                elif obs.tour == 5 and obs.essaim_reserve <= 1:
                    sc = 3.4 + 0.4 * arrows_n
                else:
                    sc = 0.1
            elif act == "POSER_PIEGE_R":
                dr_r, dp = int(opt[1]), int(opt[2])
                fut = _next_turn_trap_value(obs, dr_r, dp, obs.pieges(dr_r, dp))
                sc = (
                    (0.9 + 1.35 * fut + self._p_bonus(obs.cfg, obs.cfg.peuples[dr_r]))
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
                    (0.8 + 1.35 * gain + self._p_bonus(obs.cfg, obs.cfg.peuples[dr_r]))
                    if gain > 0.85
                    else -1.0
                )
            elif act == "INFILTRER_SABOTAGE":
                infs = obs.public_infiltrations_count()
                cap = 1 if obs.cfg.n_players == 3 else (obs.cfg.n_players // 2)
                own_t = sum(
                    obs.arbres(obs.observer_seat, p)
                    for p in range(1, obs.cfg.p_max + 1)
                )
                if obs.tour <= 4 and infs < cap and own_t >= 4:
                    sc = 2.6 - 0.3 * infs
                elif (
                    obs.tour == 5
                    and infs == 0
                    and obs.bag_count <= obs.cfg.n_players + 1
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
        n_defs = len(obs.defenders_on_reve_tile(r_num))
        if self.doctrine == "S3_RUSH_SOMMEIL":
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
    # AUDIT [PERF-06 | PERFORMANCE | MINEUR] : constructeur complet (mélange du sac compris) dont chaque champ
    # est aussitôt écrasé. Coût réel faible : environ 1 % du temps. Piste : CoreState(cfg, _empty=True) puis
    # copie directe.
    sim = CoreState(cfg)
    sim.tour = obs.tour
    sim.etape = obs.etape
    sim.paravents_ouverts = obs.paravents_ouverts
    sim.post_early_victory = obs.post_early_victory
    sim.patron_ray = obs.patron_ray
    sim.duel_pos = obs.duel_pos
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

    for ti in range(3):
        sim.gardiens_by_trig[ti] = list(obs.gardiens_on_trig(ti + 1))
    for ci in range(TRACK_LEN):
        sim.col_flipped[ci] = obs.col_flipped(ci + 1)
        sim.reve_by_col[ci] = obs.reve_at(ci + 1)
        sim.track_bug_teju[ci] = obs.track_bug_teju(ci + 1)
        sim.track_mycelium[ci] = obs.track_mycelium(ci + 1)
    for rn_i in range(1, 11):
        sim.reve_trap_defs[rn_i] = obs.reve_trap_defs(rn_i)
        sim.reve_insect_defs[rn_i] = obs.reve_insect_defs(rn_i)
    for gn_i in range(1, 16):
        sim.gardien_pollen[gn_i] = obs.gardien_pollen(gn_i)
    for sl in range(2 * n):
        sim.slot_status[sl] = obs.slot_status(sl)

    for r in range(n):
        for p in range(1, cfg.p_max + 1):
            sim.arbres[r][p - 1] = obs.arbres(r, p)
            sim.souches[r][p - 1] = obs.souches(r, p)
            sim.insectes[r][p - 1] = obs.insectes(r, p)
            sim.pieges[r][p - 1] = obs.pieges(r, p)
            sim.nids[r][p - 1] = obs.nid(r, p)
            sim.ground_alt[r][p - 1] = obs.ground_alt(r, p)
            sim.ground_alt_host_slot[r][p - 1] = obs.ground_alt_host_slot(r, p)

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

    seed_b = cfg.exp_seed ^ (
        0x5A170 + PEUPLE_TO_ID[cfg.peuples[obs.observer_seat]] * 97
    )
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
                p_id = PEUPLE_TO_ID[p_code]
                sim.hand_d1[s] = roll_d6(
                    seed_b, cfg.rep_id, SRC_DICE, obs.tour, p_id, 20 + sample_salt * 2
                )
                sim.hand_d2[s] = (
                    roll_d6(
                        seed_b,
                        cfg.rep_id,
                        SRC_DICE,
                        obs.tour,
                        p_id,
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
            p_id = PEUPLE_TO_ID[p_code]
            sim.hand_d1[s_h] = roll_d6(
                seed_b, cfg.rep_id, SRC_DICE, obs.tour, p_id, 20 + sample_salt * 2
            )
            sim.hand_d2[s_h] = (
                roll_d6(
                    seed_b, cfg.rep_id, SRC_DICE, obs.tour, p_id, 21 + sample_salt * 2
                )
                if (p_code == "O" and not obs.paravents_ouverts)
                else 0
            )

    rem_bag = list(shuf_unseen[len(hidden_seats) :]) + bag_only_cards
    if obs.patron_ray is None and CARD_PATRON not in sim.announced_card:
        rem_bag.append(CARD_PATRON)
    sim.bag = shuffle_deterministic(
        rem_bag, seed_b, cfg.rep_id, SRC_MACHINE_SHUFFLE, obs.tour, 140 + sample_salt
    )
    return sim


def evaluate_post_turn_state(st: CoreState) -> float:
    cfg = st.cfg
    tree_pct = 100.0 / float(cfg.total_init_trees)
    g_rep, _r_rep, _n_rep = st.count_rooted_by_family()
    eff_r_rep = st.effective_sommeil_reves_count()
    ev_ok = (
        not st.post_early_victory
        and not st.temoin_eveil_couche
        and g_rep >= cfg.nb_animaux + 1
    )
    som_ok = not st.post_early_victory and eff_r_rep >= cfg.nb_oniriques + 1
    if ev_ok or som_ok or st.tour >= 7 or all(st.col_flipped):
        snap = st.clone()
        go = apply_final_repousse(snap)
        early_b = (2.2 * (7 - st.tour) + 2.5) if (ev_ok or som_ok) else 0.0
        return 100.0 * go.ratio_arbres + early_b

    sl_r6 = st.slot_of_tile("R6")
    has_r6a_rep = (
        sl_r6 is not None
        and st.slot_status[sl_r6] == STATUS_REPOUSSE
        and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
    )
    quotas = [0] * cfg.n_players
    for sl, st_code in enumerate(st.slot_status):
        if st_code == STATUS_REPOUSSE:
            motif = cfg.tile_spec(cfg.frontier_slots[sl]).repousse_motif
            r_o, r_v = cfg.frontier_rays(sl)
            quotas[r_o] += 2 if motif == "[2]" else 1
            if motif == "[1+1]":
                quotas[r_v] += 1

    proj_rep = extra_stumps = petites_m = 0
    for r in range(cfg.n_players):
        rem_q = quotas[r]
        for p in range(cfg.p_max, 0, -1):
            s_here = st.souches[r][p - 1]
            if has_r6a_rep and s_here > 0 and st.insectes[r][p - 1] > 0:
                pm = min(s_here, st.insectes[r][p - 1])
                petites_m += pm
                s_here -= pm
            if s_here > 0:
                used = min(rem_q, s_here)
                proj_rep += used
                rem_q -= used
                extra_stumps += s_here - used

    rem_t = 7 - st.tour
    tapir_s = st.active_or_rooted_tapir_stumps()
    eff_pct = (st.total_arbres() + proj_rep + petites_m + tapir_s) * tree_pct
    val = eff_pct - 2.0 * rem_t + 0.14 * extra_stumps * tree_pct

    act_g_with_eff = sum(
        1
        for gl in st.gardiens_by_trig
        for gn in gl
        if cfg.tile_spec(f"G{gn}").effect_kind != "NEUTRE"
    )
    act_g_neutre = sum(len(x) for x in st.gardiens_by_trig) - act_g_with_eff
    # AUDIT [BOT-01 | BIAIS-BOT | CRITIQUE] : valeurs des tuiles en jeu 2 à 5 fois trop hautes. Mesuré par
    # bifurcation (en arbres) : Gardien actif 0,45 au lieu de 2,15 ; l'Enraciner vaut +0,19 au lieu de -1,89 ;
    # Rêve 0,6 à 1,0 au lieu de 1,2 à 3,2 ; un Glissement 0,00 au lieu de +0,45 ; Nid 0,40 au lieu de 1,04. Les
    # bots refusent donc tout effet qui retire une tuile de la piste (G1:B, G8:B, G10:B, G14:C). Piste : 0.30 +
    # 0.05 * rem_t par Gardien, 0.25 + 0.06 * rem_t par Nid, 0.60 + 0.06 * rem_t par Rêve, plus le coût des 2
    # poses à refaire après un Démontage (sans lui, G13:B devient sur-joué).
    val += (
        act_g_with_eff * (0.48 * rem_t + 0.65) + act_g_neutre * (0.18 * rem_t + 0.55)
    ) * tree_pct

    act_nids = sum(
        1 for r in range(cfg.n_players) for pi in range(cfg.p_max) if st.nids[r][pi] > 0
    )
    val += (
        act_nids
        * ((0.55 if cfg.etalon else 0.38) * min(rem_t, st.essaim_reserve) + 0.55)
        * tree_pct
    )

    for ci, rn in enumerate(st.reve_by_col):
        if rn > 0:
            val += (0.45 * (6 - ci) + 0.25 * rem_t) * tree_pct

    if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
        val += 1.6 * g_rep + 0.6 * (act_g_with_eff + act_g_neutre)
    if cfg.nb_oniriques >= 1:
        val += 1.8 * eff_r_rep + (2.6 if eff_r_rep >= cfg.nb_oniriques else 0.0)

    tot_forest_ins = sum(sum(row) for row in st.insectes)
    val += 0.50 * tot_forest_ins * tree_pct
    if cfg.nb_oniriques >= 1 and tot_forest_ins >= 3:
        sl_m4 = st.slot_of_tile("M4")
        if (
            sl_m4 is not None
            and cfg.tile_spec("M4").effect_kind == "M4_B_MIEL_DES_SONGES_PROFONDS"
        ):
            if st.slot_status[sl_m4] == STATUS_ACTIVE:
                val += 1.15
            elif st.slot_status[sl_m4] == STATUS_REPOUSSE:
                val += 0.85

    for r in cfg.ordered_seats():
        if st.is_ray_empty(r):
            val -= 1.4 * tree_pct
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
        val -= 1.1 * tree_pct

    # Extensions d'etat Passe 3B (nulles sur BLANC / ETALON)
    # AUDIT [BOT-02 | BIAIS-BOT | CRITIQUE] : bonus de profil à recaler (annoncé -> mesuré, en arbres) : G1:B au
    # sac -1,65 -> +1,44 ; G8:B -1,73 -> +1,32 ; G14:C -1,93 -> +0,16 ; G2:A +1,85 -> +0,06 ; R1:B
    # +2,08 -> +0,13 ; G1:A +1,05 -> +0,19 ; G10:A +0,92 -> +0,16 ; G7:B +0,35 -> négatif. Une fois BOT-01 et
    # BOT-02 recalés, G1:B passe de -0,2 à +3,0 pt et G8:B de -0,6 à +2,7 pt face à l'étalon. Piste : table par
    # effect_kind, calée par bifurcation.
    extra_v9 = 0.0
    ga_sum = sum(sum(row) for row in st.ground_alt)
    if ga_sum > 0:
        extra_v9 += 0.92 * ga_sum
    track_tok = sum(st.track_mycelium) + sum(st.track_bug_teju) + sum(st.gardien_pollen)
    if track_tok > 0:
        extra_v9 += 0.45 * track_tok
    if st.caiman_prisoner_by_slot:
        extra_v9 += 1.85 * len(st.caiman_prisoner_by_slot)
    if st.captive_by_slot:
        extra_v9 += 1.65 * len(st.captive_by_slot)
    if st.duel_guard_slot is not None:
        extra_v9 += 1.05
    if st.duel_bridged is not None:
        extra_v9 += 0.85
    if st.matamata_pos is not None:
        extra_v9 += 0.65 * min(rem_t, 3)
    if st.teju_under_nid > 0:
        extra_v9 += 0.50
    if st.tile_in_bag_cycle:
        extra_v9 += 0.75 * len(st.tile_in_bag_cycle)
    if st.boto_track_col > 0:
        extra_v9 += 0.65
    if st.harpie_die > 0:
        extra_v9 += 0.45
    ana_cnt = sum(sum(row) for row in st.mach_trapped_anaconda)
    if ana_cnt > 0:
        extra_v9 += 0.70 * ana_cnt
    souche_defs = sum(
        1
        for r in range(cfg.n_players)
        for di in (0, 1)
        if st.def_loc[r][di][0] == "SOUCHE_TAPIR"
    )
    if souche_defs > 0:
        extra_v9 += 0.35 * souche_defs
    if st.duel_on_reve > 0:
        extra_v9 += 0.40
    if extra_v9 > 0.0:
        val += extra_v9 * tree_pct
    return val


def evaluate_mid_turn_state(st: CoreState) -> float:
    # AUDIT [BOT-02 | BIAIS-BOT | CRITIQUE] : termes absents : position du Patron (vaut 0,43 arbre, donc G11:B
    # et R8:B jugés au hasard), palet annoncé (G6:A), texte mémorisé par R2:A. Piste : ajouter ces trois termes
    # à evaluate_post_turn_state.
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
                tot_occ >= 2 or (tot_occ >= 1 and eff_r == "R9_C_BRUME_HAUTES_BRANCHES")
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
            or _has_r8a_mirror_trap_ctx(obs, r, p_hit, tctx)
            or _is_m2a_fosse_ctx(obs, r, p_hit, tctx)
            or (tctx.m3a_enabled and obs.nid(r, p_hit) == 3)
        ):
            continue
        defs, eff_ins = _effective_cell_defense_obs(obs, r, p_hit, tctx=tctx)
        if defs + eff_ins >= seuil:
            ins_dep = max(0, seuil - defs)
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
    seats_ord = st.cfg.ordered_seats()
    if st.etape == 2 and not st.paravents_ouverts:
        st._step2_cache_active = True
        st._step2_threat_cache.clear()
        waves = (True, False) if currently_in_wave1 else (False,)
        for is_w1 in waves:
            if is_w1:
                rem = [
                    s
                    for s in seats_ord
                    if not any(
                        st.def_loc[s][i][0] in ("FORET", "FRONTIERE", "REVE")
                        for i in (0, 1)
                    )
                    and any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
                ]
            else:
                rem = [
                    s
                    for s in seats_ord
                    if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
                ]
            # AUDIT [FACT-04 | DUPLICATION | MAJEUR] : copie de l'ordonnanceur de vague de play_game ;
            # l'ouverture anticipée R4:A y est aussi réécrite. Piste : appeler la même fonction que le moteur.
            for tick in (1, 2, 3):
                if not rem:
                    break
                ready: list[tuple[int, int, int, int]] = []
                for s in rem:
                    tk, urg = bot.seat_wave_priority(
                        make_obs(st, s, bot), is_wave1=is_w1
                    )
                    if tk <= tick or tick == 3:
                        ready.append(
                            (
                                tick,
                                -round(urg * 1_000_000),
                                st.cfg.peuple_prio(st.cfg.peuples[s]),
                                s,
                            )
                        )
                ready.sort()
                for _tk, _nu, _pr, s in ready:
                    leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                    if leg:
                        tgt = bot.choose_wave_target(
                            make_obs(st, s, bot), leg, is_wave1=is_w1
                        )
                        place_wave_pawn(st, s, tgt, bot, is_wave1=is_w1, track=False)
                    rem.remove(s)
            if (
                is_w1
                and not st.paravents_ouverts
                and any(
                    rn > 0
                    and st.effective_reve_effect(rn) == "R4_A_L_ALERTE_PUBLIQUE"
                    and st.reve_total_occupants(rn) >= 1
                    for rn in st.reve_by_col
                )
            ):
                close_silence_and_open_paravents(st, bot, track=False)
        close_silence_and_open_paravents(st, bot, track=False)
        st._step2_cache_active = False
        st._step2_threat_cache.clear()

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
        from engine import run_ultimate_accalmie_t7

        run_ultimate_accalmie_t7(st, bot, track=False)
    return evaluate_post_turn_state(st)


@dataclass
class ExpertRolloutCoreAgent(AttentiveCoreAgent):
    """Excellente equipe (B3/B4) avec anticipation honnete d'1 tour sans fuite d'information."""

    # AUDIT [BOT-17 | BIAIS-BOT | MINEUR] : B3 ne compare que 2 candidats sur 2 croyances, avec l'évaluateur
    # faussé de BOT-01. Il gagne +1,3 à +2,2 pt sur B2 pour environ 16 fois plus de calcul ; les constantes
    # recalées en rapportent autant (+2,4) sans calcul supplémentaire. Piste : recaler d'abord, élargir ensuite.
    n_samples: int = 2
    max_cands: int = 2
    cand_margin: float = 2.2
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
                sim_c = base_sim.clone()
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
                sim_d = base_sim.clone()
                sim_d.hand_card[obs.observer_seat] = card
                sim_d.hand_d1[obs.observer_seat] = d
                sim_d.hand_d2[obs.observer_seat] = 0
                sim_d.paravents_ouverts = True
                sim_d.etape = 3
                totals[d_idx] += simulate_turn_to_step5(
                    sim_d, f_bot, currently_in_wave1=False
                )
        return dice[0] if totals[0] >= totals[1] else dice[1]


def make_agent(kind: str) -> CoreAgent:
    if kind == "B0_HASARD":
        return RandomCoreAgent()
    if kind == "B1_MYOPE":
        return MyopicCoreAgent()
    if kind == "B1_5_OCCASIONNEL":
        return OccasionalCoreAgent()
    if kind == "B2_BONNE_MUET":
        return AttentiveCoreAgent()
    if kind == "B3_EXCELLENTE_MUET":
        return ExpertRolloutCoreAgent(open_paravents=False, n_samples=2)
    if kind == "B4_EXCELLENTE_OUVERT":
        return ExpertRolloutCoreAgent(open_paravents=True, n_samples=1)
    if kind == "C1_SILO_AVEUGLE":
        return AttentiveCoreAgent(blind_all_paravents=True, silo_wave_snapshot=True)
    if kind == "C2_SILO_PRIVE":
        return AttentiveCoreAgent(blind_all_paravents=False, silo_wave_snapshot=True)
    if kind == "C4_ATTENTIF_OUVERT":
        return AttentiveCoreAgent(open_paravents=True)
    if kind.startswith("S"):
        return DoctrineCoreAgent(doctrine=kind)
    raise ValueError(f"Agent inconnu: {kind}")
